# -*- coding: utf-8 -*-
"""第 62 节 · 最小生成树与并查集"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("给定一张 n 个点、m 条带权边的连通图，从中选 n−1 条边把所有点连起来，使边权和最小——这就是最小生成树（MST）。"
             "先记住一个事实：<b>n 个点、n−1 条边、连通，这三条同时成立时，图一定是树</b>——任意两点之间路径唯一，没有环。"
             "本节按三个主题推进：<b>① 并查集</b>（动态维护连通块与 O(1) 判环）；<b>② Kruskal 最小生成树</b>（按权排序 + 贪心加边）；"
             "<b>③ MST 的唯一性与瓶颈路</b>。"))

SEC.append(Q("Kruskal 的正确性只靠一条性质：当前还未处理过的最轻的那条边，只要它跨了两个连通块，要它一定不吃亏。"))

SEC.append(T(["", "Kruskal", "Prim（堆优化）"], [
    ["套路", "边按权值升序，能加就加，成环就跳", "从一点出发，每次把离生成树最近的点拉进来"],
    ["依赖", "边排序 + 并查集判环", "邻接表 + 优先队列取最近点"],
    ["复杂度", "O(m log m)", "O((n + m) log n)"],
    ["稀疏图 m ≈ n", "快，只跟边数有关", "差不多，但堆操作多"],
    ["稠密图 m ≈ n²", "要排 n² 条边，偏慢", "更快；n 小时用 O(n²) 的邻接矩阵版"],
    ["附带产物", "边权从小到大的合并过程，能直接回答瓶颈路", "每个点被拉进来时的距离，是它到已选点集的最小边"],
    ["本节为什么用 Kruskal", "★ 判环用并查集，只有 5 行，且不用建邻接表", "第 61 节已学，思路是 Dijkstra 的孪生兄弟"],
]))

# ---------------------------------------------------------------- 主题一：并查集
SEC.append(INTRO(
    "并查集（DSU）：动态维护连通块与 O(1) 判环",
    what=[P("用一棵有根树表示一个连通块：<code>fa[x]</code> 存 x 的父指针，满足 <code>fa[x] == x</code> 的点是所在集合的代表（根）；"
            "<code>sz[x]</code> 存以根 x 为代表的集合大小。初始化 <code>fa[i] = i, sz[i] = 1</code>，每个点自成一个集合。")],
    can=[L(["均摊 O(α(n)) ≈ O(1) 判断两点是否在同一连通块（<code>find(u) == find(v)</code>，即判环）；",
            "均摊 O(α(n)) ≈ O(1) 合并两个连通块（<code>merge(u, v)</code>）；",
            "O(1) 读取任意点所在连通块的大小（<code>sz[find(x)]</code>）。"])],
    frame=[C(r'''int fa[N], sz[N];

void init(int n) {
    for (int i = 1; i <= n; ++i) { fa[i] = i; sz[i] = 1; }
}

int find(int x) {                              // 路径压缩：找根顺手挂到根下
    return fa[x] == x ? x : fa[x] = find(fa[x]);
}

void merge(int x, int y) {                     // 按大小合并：小树挂大树
    x = find(x); y = find(y);
    if (x == y) return;
    if (sz[x] < sz[y]) swap(x, y);
    fa[y] = x; sz[x] += sz[y];
}''', "并查集最小骨架（路径压缩 + 按大小合并）"),
           T(["组成部分", "含义 / 避坑要点"], [
               ["init(n)", "读入 n 之后必须执行 <code>fa[i]=i, sz[i]=1</code>；多测每组都要重初始化，否则 <code>fa</code> 全 0 或残留上一组关系。"],
               ["fa[x] = find(fa[x])", "递归返回时把沿途点直接挂到根下。赋值号绝不能省，省掉就只找根不压缩。"],
               ["x = find(x); y = find(y);", "合并的是两棵树的根，直接写 <code>fa[y] = x</code> 会接乱父指针链。"],
               ["if (x == y) return;", "已在同集合时跳过；漏写会导致 <code>sz</code> 重复累加。"],
               ["if (sz[x] &lt; sz[y]) swap(x, y);", "保证小树挂到大树底下，树高上界严格 ≤ log₂n；<code>sz</code> 只在根上有效。"],
           ]),
           DIAG("compare", cap="find(3) 一次调用：返回的路上顺手把整条链压平",
                left=("调用前：3 → 2 → 1", [
                    "fa = {1:1, 2:1, 3:2}，3 挂在 2 上",
                    "find(3) 要沿父指针走 2 步才到根",
                    "链一长，每次 find 都是 O(n)"]),
                right=("调用后：3 → 1、2 → 1", [
                    "返回时执行 fa[x] = find(fa[x])，3 直接挂到根 1 下",
                    "fa = {1:1, 2:1, 3:1}，再问一次就是 O(1)",
                    "省掉赋值号那一半，就只剩递归、没有压缩"]))],
    cover="覆盖：并查集概念 / find·merge 骨架 / 路径压缩与按大小合并",
))

SEC.append(DERIVE(
    "为什么路径压缩 + 按大小合并能把动态判环压到近常数",
    [P("Kruskal 每看一条边都要问“两端是否已连通”，且图还在不断合并。若每次 DFS 判连通，m = 2×10⁵ 乘 n = 5000 达 10⁹ 必超时；"
       "若只写朴素父指针 <code>fa[find(x)] = find(y)</code>，数据可以把树串成长链，单次 <code>find</code> 仍退化到 O(n)。")],
    [("第一步：路径压缩在返回路上把整条链压平",
      [P("单靠递归找根不改变树形；加上赋值 <code>fa[x] = find(fa[x])</code> 后，先递归到底拿到根，"
         "再在返回路上把沿途每个点直接改挂到根下——第一次查询贵，之后整条链都是 O(1)。"),
       C(r'''int fa[10];
int find(int x) { return fa[x] == x ? x : fa[x] = find(fa[x]); }
// 手工造链 3 → 2 → 1 后调 find(3)：
// 返回 1，同时 fa[3] = 1、fa[2] = 1，整条链一次压平''', "路径压缩验证")],
      [P("验证：压缩发生在<b>返回阶段</b>，所以深度不超栈限（按大小合并保证树高 ≤ log₂n，n = 5000 时最多 13 层）。")]),
     ("第二步：按大小合并封死最坏树高",
      [P("合并前先 <code>x = find(x); y = find(y);</code>，同根直接 <code>return</code>；不同根时若 <code>sz[x] &lt; sz[y]</code> 则交换，"
         "永远把小树挂到大树下面。每次树高加 1，新连通块的大小至少翻倍，因此树高恒 ≤ log₂n。"),
       C(r'''// 1-2 合并成 {1,2}，3-4 合并成 {3,4}，再 merge(2, 3) 合成 {1,2,3,4}
// 此时 find(4) == 1 且 sz[find(1)] == 4''', "按大小合并验证")],
      [P("验证：单开路径压缩或单开按大小合并都是 O(log n) 上界；两者同时开均摊 O(α(n))，在 n ≤ 10¹⁹⁷²⁹ 内 α(n) ≤ 4，可当 O(1) 用。")]),
     ("第三步：判环与合并天然合二为一",
      [P("对于一条候选边 (u, v)：先问 <code>find(u) == find(v)</code>，相等说明 u、v 之间已有路径，再加必成环；"
         "不等则调用 <code>merge(u, v)</code> 把两个连通块合二为一，连通块总数恰好减 1。")],
      [P("验证：调用 <code>merge</code> 时传原始点 u、v 即可，函数内部会重新 <code>find</code>；<code>sz</code> 只查根上的 <code>sz[find(x)]</code>。")])],
    [P("<b>并查集双优化</b>：<code>find</code> 一行路径压缩 + <code>merge</code> 五行按大小合并，"
       "把动态连通性查询与判环均摊到 O(α(n)) ≈ O(1)。")],
    cover="覆盖：路径压缩 / 按大小合并 / 均摊 O(α(n))",
    think=[
        ('除了判环，并查集还能维护集合大小、集合内最大边权。把 Kruskal 的每次合并建成一棵新树（合并点作为父亲），为什么就能 O(log n) 回答任意两点的瓶颈路？', '因为重构树把“合并的时刻”记成了一个点：每次 Kruskal 成功合并两块，就新建一个节点、权值 = 这条边的权，作为两块根的父亲；最后得到 2n−1 个点的二叉树，叶子是原来的点。任意两点 u、v 的 LCA 的权值，正好是“让它们第一次连通”的那条边的权，也就是 MST 上路径的最大边权 = 瓶颈路值——合并是按边权从小到大进行的，LCA 就是那一刻。查询用倍增 LCA 是 O(log n)，预处理 O(n log n)；注意树高最坏是 n−1（链状合并），不能想当然按 log n 估。常见错路：把“并查集按大小合并的树高 ≤ log n”套到重构树上——那是两棵不同的树。'),
    ]))

# ---------------------------------------------------------------- 主题二：Kruskal 最小生成树
SEC.append(INTRO(
    "Kruskal 算法：按边权升序的贪心生成树",
    what=[P("把无向图的所有边存成结构体数组，按边权升序排列，再从小到大逐条扫描：用并查集判环，两端未连通就加入生成树并合并，凑满 n−1 条边即止。")],
    can=[L(["O(m log m) 求稀疏图的最小生成树（无需建邻接表，排序占九成以上时间）；",
            "借 <code>cnt == n - 1</code> 判断整张图是否连通（不连通时得到的是最小生成森林）；",
            "把边权降序排（或读入时取负）即可直接求最大生成树。"])],
    frame=[C(r'''struct Edge { int u, v, w; } e[M];
sort(e + 1, e + m + 1, [](const Edge &a, const Edge &b) { return a.w < b.w; });
int cnt = 0; long long ans = 0;
for (int i = 1; i <= m && cnt < n - 1; ++i) {
    if (find(e[i].u) == find(e[i].v)) continue;   // 成环跳过
    merge(e[i].u, e[i].v);
    ans += e[i].w; ++cnt;
}''', "Kruskal 核心骨架"),
           T(["关键细节", "作用 / 避坑要点"], [
               ["struct Edge e[M]", "边数上限 M 与点数上限 N 分开定义（如 N=5005, M=200005），共用 N 会越界 RE。"],
               ["a.w &lt; b.w", "<b>必须严格小于 &lt;</b>；写成 &lt;= 破坏严格弱序，大数据下 GCC <code>sort</code> 越界 RE。"],
               ["e + 1, e + m + 1", "1-indexed 排序区间；写成 <code>e, e + m</code> 会漏排第 m 条边。"],
               ["cnt &lt; n - 1", "既是提前退出条件，也是结束时判断图是否连通的依据（不连通输出 <code>orz</code>）。"],
           ]),
           DIAG("flow", cap="Kruskal 主循环：排序之后逐条试，判环全部交给并查集", items=[
               {"c": "sort(e + 1, e + m + 1, cmp);", "t": "按 w 升序；cmp 写 < 不写 <=，否则大数据下 sort 越界 RE"},
               {"q": "i <= m 且 cnt < n-1 ？", "yes": "取出第 i 条边 (u, v, w)", "no": "退出循环，cnt 决定图连不连通"},
               {"q": "find(u) == find(v) ？", "yes": "两端已连通，加了会成环：continue 跳过，ans 一分不加",
                "no": "merge(u, v)；ans += w；++cnt"},
               {"c": "cnt < n - 1 ?", "t": "是 → 图不连通，输出 orz（此时 ans 只是森林的权值）；否 → 输出 ans"},
               {"c": "样例 4 点 5 边", "t": "加边 1–2（权 2）→ ans=2；加 1–3（权 2）→ 4；加 1–4（权 3）→ 7，cnt=3 停；"
                                          "(3–4) 与 (2–3) 成环被扔"},
           ])],
    cover="覆盖：Kruskal 骨架 / 严格弱序 cmp / cnt 判连通",
    think=[
        ('如果图里有自环和重边，Kruskal 会怎样？自环有可能被加进树里吗？重边会让 cnt 出错吗？', '自环永远进不了树：<code>find(u) == find(v)</code> 在 u == v 时恒成立，第一行就 continue 掉了，树里不可能有自环。重边只会留下第一条能起作用的，其余的在判环时被跳过，cnt 不会出错（它只在真加边时 ++）。重边的实际代价是排序变慢、以及“MST 方案数”会变（那属于生成树计数，不是本节内容）。常见错路：担心自环会把 cnt 撑过 n−1，或者给自环写特判——都不需要。'),
    ],
))

SEC.append(DERIVE(
    "割性质：为什么按边权从小到大“能加就加”一定最优",
    [P("从 m 条边里选 n−1 条的组合数是 C(m, n−1)，暴力完全不可行。直觉是“先挑轻边、成环就扔”，"
       "但凭什么现在要了这条最轻边，后面永远不需要反悔？")],
    [("第一步：割性质（Cut Property）与交换论证",
      [P("把点集任意分成两块（一个割），在所有跨两块的边里取最轻的一条 e，则<b>必存在一棵 MST 包含 e</b>。"),
       P("证明：设 T 是不含 e 的 MST。T 中连接 e 两端的唯一路径必然在某处跨出该割，设为边 f。"
         "删 f 加 e 得到新生成树 T − f + e，且 w(e) ≤ w(f)，总权不增，故它也是含 e 的 MST。∎")],
      [P("验证：交换论证只需比较单条边 w(e) 与 w(f)，无需枚举其余 n−2 条边，这就是贪心不会反悔的根基。")]),
     ("第二步：Kruskal 每选一条边都踩在割性质上",
      [P("设当前考察边 eₖ，其一端 u 在连通块 C、另一端不在。若存在更轻的跨割边 f（一端在 C、另一端在外），"
         "f 一定在 eₖ 之前被处理过：若 f 被加入，C 早已扩出割外；若 f 被跳过，说明 f 两端早连通、另一端也应在 C 内——均矛盾。"
         "故 eₖ 就是跨 (C, 外部) 最轻的边，由割性质可安全加入 MST。")],
      [P("验证：从 n 个孤立点出发，每加入一条跨块边连通块数减 1；凑满 n−1 条时块数降为 1，无环且连通，必为最小生成树。")]),
     ("第三步：4 点 5 边手算核对",
      [C(r'''// 4 点 5 边按权排序：(1,2,2), (1,3,2), (1,4,3), (3,4,3), (2,3,4)
// 加 (1,2,2) ans=2, cnt=1 → 加 (1,3,2) ans=4, cnt=2 → 加 (1,4,3) ans=7, cnt=3 停
// 剩余 (3,4,3) 与 (2,3,4) 均成环被 find 挡掉''', "样例手推")],
      [P("验证：排序 O(m log m) 是唯一大头（m = 2×10⁵ 约 3.5×10⁶ 次比较），并查集仅 2m 次操作，总复杂度 O(m log m)。")])],
    [P("<b>Kruskal 正确性定理</b>：按权升序逐条判环加边，每条选中边都是当前连通块割上的最轻边，由割性质保证总权最小；"
       "总复杂度 O(m log m)。")],
    cover="覆盖：割性质证明 / Kruskal 贪心正确性 / 复杂度瓶颈",
    think=[
        ('把所有权值取负再求“最大生成树”，Kruskal 要改几处？最大生成树能回答“删掉哪些边最省”这类问题吗？', '排序改一处：把 cmp 的 <code>&lt;</code> 换成 <code>&gt;</code>（降序），ans 照常累加就是最大生成树的权和。用“取负”的写法更省心：读入时 <code>w = −w</code>，全段代码一字不改，最后输出 −ans——两者是同一件事。它能回答的是“保留的边权和最大”，也就是“删掉的边权和最小（且剩下的仍连通）”；如果题意是“删掉最少的边让图不连通”，那是最小割，MST 帮不上忙。常见错路：改了排序却忘了最后取反，或者以为最大生成树要换一套判环逻辑——判环与贪心骨架完全不变。'),
        ('如何判断某一条给定的边 e 是否“属于某一棵最小生成树”？又怎么判断它是否“属于所有最小生成树”？提示：想想 e 与 u、v 在 MST 上路径最大边的关系。', '“属于某一棵”用环性质判：先求一棵 MST T，查出 T 上 u→v 路径的最大边权 mx。若 w(e) ≤ mx，把那条最大边换成 e 就得到另一棵 MST（e 本来在 T 里则更显然）；若 w(e) &gt; mx，加进 e 形成的环上 e 严格最重，任何 MST 都不会要它。“属于所有”要更强的条件，路径最大值这一招不够：正确判据是 <code>e</code> 在“只保留权值 ≤ w(e) 的边”那张子图里是不是桥，或者实用做法——把 w(e) 减 1 重跑一次 Kruskal，总权恰好减 1 就说明每一棵都少不了它。常见错路：拿 <code>w(e) &lt; mx</code> 当“属于所有”的判据，边权相等时会把共享边误判成非共享。'),
    ]))

SEC.append(WALK(
    "例题 · 【模板】最小生成树 · Kruskal",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3366" target="_blank" rel="noopener">洛谷 P3366 【模板】最小生成树</a> <span class="badge diff">普及/提高-</span> —— '
       '给定 N 个点、M 条带权无向边（1 ≤ N ≤ 5000，1 ≤ M ≤ 2×10⁵，1 ≤ Zᵢ ≤ 10⁴），求最小生成树边权和；图不连通输出 <code>orz</code>。'),
     C("输入：\n4 5\n1 2 2\n1 3 2\n1 4 3\n2 3 4\n3 4 3\n输出：\n7", "样例")],
    [("① 读入边集并按边权严格升序排序",
      [C(r'''    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= m; ++i) cin >> e[i].u >> e[i].v >> e[i].w;
    sort(e + 1, e + m + 1, [](const Edge &a, const Edge &b) { return a.w < b.w; });''', "读入 + 严格弱序排序")],
      [P("点数与边数相差 40 倍，必须分设 <code>N = 5005, M = 200005</code>；<code>cmp</code> 必须写 <code>&lt;</code>，1-indexed 用 <code>e + 1, e + m + 1</code>。")]),
     ("② 初始化并查集、贪心加边并判连通",
      [C(r'''    for (int i = 1; i <= n; ++i) { fa[i] = i; sz[i] = 1; }
    long long ans = 0; int cnt = 0;
    for (int i = 1; i <= m && cnt < n - 1; ++i) {
        if (find(e[i].u) == find(e[i].v)) continue;
        merge(e[i].u, e[i].v);
        ans += e[i].w; ++cnt;
    }
    if (cnt < n - 1) cout << "orz\n";
    else cout << ans << "\n";''', "初始化 + Kruskal 主循环 + 判连通"),
       DIAG("tree", cap="样例的 4 点 5 边选中的 3 条边：无环、连通、n−1 条，权值和 7",
            root={"t": "点 1", "kids": [
                {"t": "点 2（边权 2）"},
                {"t": "点 3（边权 2）"},
                {"t": "点 4（边权 3）"},
            ]},
            note="被扔掉的两条：2–3（权 4）和 3–4（权 3），加进去都会成环。"
                 "三条边的权和 2 + 2 + 3 = 7，就是样例输出。这棵树不是唯一的，但最小权值和是唯一的。")],
      [P("初始化必须在读入 n 之后；<code>ans += e[i].w; ++cnt;</code> 必须在 <code>continue</code> 之后；加不满 n−1 条说明只是森林，必须输出 <code>orz</code>，且 <code>ans</code> 习惯开 <code>long long</code>。")]),
     ("③ 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 5005, M = 200005;      // 点数与边数差 40 倍，千万别共用一个上界

struct Edge { int u, v, w; } e[M];
int fa[N], sz[N];

int find(int x) {                    // 路径压缩：找到根，顺便把路上的点挂到根上
    return fa[x] == x ? x : fa[x] = find(fa[x]);
}

void merge(int x, int y) {
    x = find(x); y = find(y);
    if (x == y) return;              // 已同集合：不需要改任何东西
    if (sz[x] < sz[y]) swap(x, y);   // 小树挂大树，保证树高只涨 1
    fa[y] = x;
    sz[x] += sz[y];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= m; ++i) cin >> e[i].u >> e[i].v >> e[i].w;

    sort(e + 1, e + m + 1, [](const Edge &a, const Edge &b) { return a.w < b.w; });

    for (int i = 1; i <= n; ++i) { fa[i] = i; sz[i] = 1; }   // 并查集初始化

    long long ans = 0;
    int cnt = 0;                                   // 已加入树的边数
    for (int i = 1; i <= m && cnt < n - 1; ++i) {  // 凑够 n-1 条就停
        if (find(e[i].u) == find(e[i].v)) continue;  // 两端已连通，加了会成环
        merge(e[i].u, e[i].v);
        ans += e[i].w;
        ++cnt;
    }

    if (cnt < n - 1) cout << "orz\n";              // 图不连通
    else cout << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("排序 O(m log m) ≈ 3.5×10⁶ 次比较，并查集至多 4×10⁵ 次查找，实测 20~40 ms 稳过。")]),
    ],
    [P("<b>看到什么想到它</b>：“把所有点连通，总花费最小 / 边权和最小” → MST；“用最小的最大边长连通” → Kruskal 最后加进去的那条边权。"),
     P("<b>复杂度</b>：O(m log m)，空间 O(n + m)。常见坑：cmp 写 <code>&lt;=</code> RE、漏判环、忘初始化 <code>fa</code>、边数组按 N 开、不连通忘输 <code>orz</code>。")],
    cover="覆盖：洛谷 P3366 / Kruskal 最小生成树",
    tags=["模型：最小生成树（Kruskal）", "O(m log m)", "坑：cmp 写 <= 会 RE"],
    think=[
        ('题目问“最早加入第几条边时整张图连通”，用二分答案 + 并查集怎么做？为什么直接跑一遍 Kruskal、看第 n−1 条边是第几轻的，就更快？', '二分边的序号 k，check(k) 用并查集把排序后的前 k 条边合并，看是否只剩一个连通块——k 越大越容易连通，单调性成立；共 O(m log m · α(m))。而直接跑一遍 Kruskal 就够了：第 n−1 条成功加入的边，正是“连通块数第一次降到 1”的那条，它的位置就是答案，省掉了 log m 次从头合并。两者同阶，但常数差 log m 倍，而且不用写 check。常见错路：check 里忘了把 fa 重置成 <code>fa[i] = i</code>；或者把“第几条”当成输入顺序，而答案其实按排序后的位置。'),
        ('n = 10⁶ 但 m 只有 10⁵ 时，Kruskal 和 Prim 哪个更合适？这时内存瓶颈在哪？', 'Kruskal 更合适，而且要先发现一件事：n = 10⁶、m = 10⁵，连 n−1 = 10⁶−1 条边都不到，图<b>不可能连通</b>，Kruskal 跑完 cnt &lt; n−1，得到的只是最小生成森林——题目多半就是要求森林，或者数据本身如此。Kruskal 只跟边数有关：O(m log m) ≈ 10⁵×17 = 1.7×10⁶，边集数组 10⁵ × 12 B ≈ 1.2 MB，再加 fa/sz 十几 MB。Prim 则必须建邻接表：10⁶ 个 <code>vector</code> 对象本身就 24 MB，堆里还要塞 n 个点，O((n+m)log n) ≈ 10⁶×20 = 2×10⁷，内存和时间都更贵。所以稀疏大点集选 Kruskal，稠密小点集才用 Prim。'),
    ]))

# ---------------------------------------------------------------- 主题三：MST 唯一性与瓶颈路
SEC.append(INTRO(
    "MST 的两条高频推论：唯一性与瓶颈路",
    what=[P("① <b>唯一性</b>：最小生成树的权值和永远唯一，但树形不一定唯一——仅当所有边权互不相同时，MST 唯一；"
            "② <b>瓶颈路</b>：u→v 所有路径中“最大边权”的最小值 <code>d(u, v)</code>，恒等于任意一棵 MST 上 u→v 路径的最大边权。")],
    can=[L(["区分“最小总权”（直接输出 Kruskal 结果）与“是否唯一 / 方案数”；",
            "把“最小化最大值”的全局连通题直接交给 Kruskal（答案即最后加进树的那条边权 <code>last</code>）；",
            "单次点对瓶颈路在 MST 上做一次 O(n) DFS，多次询问则用倍增 LCA 或 Kruskal 重构树 O(log n)。"])],
    frame=[C(r'''// 全局连通最小最大边长：Kruskal 最后成功合并的那条边权 last
// 单对点 (u, v) 瓶颈路：只在 MST 的 n-1 条边上做一次 DFS 记路径 max
bool dfs(int u, int fa, int target, int cur) {
    if (u == target) { best = cur; return true; }
    for (auto [v, w] : tr[u]) if (v != fa && dfs(v, u, target, max(cur, w))) return true;
    return false;
}''', "瓶颈路查询最小框架"),
           DIAG("tree", cap="瓶颈路要的是路径上最大的那条边，不是边权和",
                root={"t": "点 1", "kids": [
                    {"t": "点 2（边权 2）", "kids": [
                        {"t": "点 3（边权 5）", "kids": [
                            {"t": "点 4（边权 3）"}]}]}]},
                note="MST 上 1 到 4 的路径是 1–2–3–4，边权 2、5、3：瓶颈值 = max = 5（不是和 10）。"
                     "任何连接 1 与 4 的走法都必须跨过那道 5，所以 d(1,4) = 5——这就是“最小化最大值”交给 MST 的原因。")],
    cover="覆盖：MST 唯一性判据 / 瓶颈路定理",
))

SEC.append(WALK(
    "用法 · MST 的两个理论问题：唯一性与瓶颈路",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2330" target="_blank" rel="noopener">洛谷 P2330 繁忙的都市</a> <span class="badge diff">普及/提高-</span> —— '
       '给定 n 个路口、m 条带拥挤度 c 的道路，选尽量少的道路连通全部路口并最小化最大拥挤度（答案恒选 n−1 条，最大拥挤度即 Kruskal 最后加入的边权）。'),
     C("唯一性对照（3点完全图）：\n边权 1,1,1 → 最小权和 2，共 3 棵 MST\n边权 1,2,4 → 最小权和 3，唯一 1 棵 MST", "手算样例")],
    [("① 唯一性反例与互异边权的对称差证明",
      [P("三条边权均为 1 的三角形任选两条都连通，共 C(3,2)=3 棵 MST；换成互异权值 1,2,4 则仅 1+2 唯一。"),
       C(r'''// 枚举三点完全图选 2 条边：ew={1,1,1} 得 best=2, cnt=3；ew={1,2,4} 得 best=3, cnt=1
int ew[3] = {1, 2, 4}, best = INT_MAX, cnt = 0;
for (int a = 0; a < 3; ++a)
    for (int b = a + 1; b < 3; ++b) {
        int s = ew[a] + ew[b];
        if (s < best) { best = s; cnt = 1; }
        else if (s == best) ++cnt;
    }''', "唯一性验证")],
      [P("<b>互异边权必唯一（对称差证明）</b>：若存在两棵不同 MST T₁、T₂，取对称差中最小边 e ∈ T₁\\T₂ 加入 T₂ 成环，"
         "环上必有 f ∈ T₂\\T₁；由最小性及边权互异得 w(f) &gt; w(e)，故 T₂ − f + e 更轻，矛盾。∎")]),
     ("② 瓶颈路：Kruskal 建树并记录 last，树上 DFS 查点对瓶颈",
      [C(r'''vector<pair<int,int>> tr[N];        // 只存 MST 的 n-1 条边：(邻点, 边权)
int best;
bool dfs(int u, int fa, int target, int cur) {
    if (u == target) { best = cur; return true; }
    for (auto [v, w] : tr[u]) {
        if (v == fa) continue;
        if (dfs(v, u, target, max(cur, w))) return true;
    }
    return false;
}''', "树上一次 DFS 求 d(u, v)")],
      [P("全局连通的最小最大边长直接取 Kruskal 最后加进去的边权 <code>last</code>（即 P2330）；指定点对瓶颈则在 MST 上沿唯一路径取 max，单次 O(n)，多询改倍增（第 94 节）。")]),
     ("③ 完整可编译程序：Kruskal 建树 + 回答瓶颈询问",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 5005, M = 200005;
int n, m, fa[N];
struct Edge { int u, v, w; } e[M];
vector<pair<int,int>> tr[N];        // MST 的邻接表：(邻点, 边权)
int qu, qv, best;

int find(int x) { return fa[x] == x ? x : fa[x] = find(fa[x]); }

bool dfs(int u, int p, int cur) {
    if (u == qv) { best = cur; return true; }
    for (auto [v, w] : tr[u]) {
        if (v == p) continue;
        if (dfs(v, u, max(cur, w))) return true;
    }
    return false;
}

int main() {
    cin >> n >> m;
    for (int i = 0; i < m; ++i) cin >> e[i].u >> e[i].v >> e[i].w;
    sort(e, e + m, [](const Edge &a, const Edge &b) { return a.w < b.w; });
    for (int i = 1; i <= n; ++i) fa[i] = i;

    int cnt = 0, last = 0;
    for (int i = 0; i < m && cnt < n - 1; ++i) {
        int u = e[i].u, v = e[i].v;
        if (find(u) == find(v)) continue;
        fa[find(u)] = find(v);
        tr[u].push_back({v, e[i].w});
        tr[v].push_back({u, e[i].w});
        ++cnt;
        last = e[i].w;                 // 排过序，最后加进去的就是最大边权
    }
    if (cnt < n - 1) { cout << "orz\n"; return 0; }

    cin >> qu >> qv;
    dfs(qu, 0, 0);
    cout << best << "\n";              // 这一对点的瓶颈路
    // 若题目问“把所有点连通的最小最大边长”，答案就是 last
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("样例 <code>4 3 / 1 2 2 / 2 3 5 / 3 4 3 / 1 4</code> 输出 <code>5</code>；同一棵 MST 上不同点对瓶颈值各异，<code>last</code> 仅代表全局连通的瓶颈。")]),
    ],
    [P("<b>看到什么想到它</b>：问“最小化最大边权 / 瓶颈路 / 用最小的最大边长连通全图”，都先跑 Kruskal 建 MST，直接看 <code>last</code> 或树上路径最大值。"),
     P("<b>复杂度</b>：Kruskal O(m log m)；单次瓶颈 DFS O(n)，多组询问倍增 O(log n)。常见坑：混淆瓶颈值（max）与最短路（sum）、不连通直接输出 <code>last</code>。")],
    cover="覆盖：MST 唯一性 / 对称差证明 / 瓶颈路 / 洛谷 P2330",
    tags=["模型：MST 的推论", "O(m log m)", "坑：瓶颈路不是最短路"],
))

SEC.append(WARN("这一节的 6 个坑，按症状记", [
    "cmp 写成 <code>return a.w &lt;= b.w;</code>：违反严格弱序，GCC 的 <code>sort</code> 在数据稍大时越界访问 → <b>RE</b>，"
    "而且报错位置在 sort 里面，看起来跟你的代码无关，最难查。",
    "漏写 <code>if (find(u) == find(v)) continue;</code>：每条边都被 merge、都计入 cnt，边数超过 n−1、ans 多加权值 → <b>WA</b>，"
    "并且程序不崩、不超时，只是答案偏大。",
    "并查集初始化漏写或写错位置：<code>fa</code> 全是 0，所有点被判成同一集合 → 一条边都加不进去，cnt 恒为 0 → "
    "<b>WA</b>（输出 orz，或对 n = 1 才偶然正确）。",
    "find 里省掉 <code>fa[x] = </code>，同时 merge 又不按大小合并：父指针退化成一条长链，每次 find 走 O(n)，"
    "2×10⁵ 条边 × 5000 步 = 10⁹ 次操作 → <b>TLE</b>。两个优化至少要留一个。",
    "边数组按 n 开：n ≤ 5000 但 m ≤ 2×10⁵，只开 <code>e[5005]</code> 读入就写穿 → <b>RE</b>；开小了还能跑完时更可怕，"
    "表现为随机 <b>WA</b>。",
    "不连通时直接输出 ans：题目要 <code>orz</code>，你输出了森林权值 → <b>WA</b>。养成“最后判 cnt == n−1”的习惯。",
]))

SEC.append(DIAG("compare", cap="排序用的比较函数：a.w < b.w 与 a.w <= b.w",
    left=("a.w <= b.w（错）", [
        "相等时两边都返回 true，不是严格弱序",
        "GCC 的 sort 在数据稍大时越界访问 → RE",
        "报错位置在 sort 里面，看起来跟你的代码无关"]),
    right=("a.w < b.w（对）", [
        "严格弱序成立，sort 才有明确的划分依据",
        "想按权值降序就把 < 换成 >，仍然不写 =",
        "等价写法：读入时 w = -w，最后输出 -ans"])))

SEC.append(REPRO("关掉页面，把 P3366 的 45 行从零敲一遍，用样例验证答案是 7。",
                "改一改①：把 cmp 的 <code>&lt;</code> 改成 <code>&lt;=</code>，交一遍。小数据可能过，用 n = 5000、m = 2×10⁵ 的随机数据看 RE。",
                "改一改②：删掉 <code>if (find(...) == find(...)) continue;</code>，只用样例跑一遍。正确答案 7，你会得到 11——"
                "多出来的是那条成环的边 4。",
                "改一改③：把 merge 的两行换成 <code>fa[find(x)] = find(y);</code>（不按大小），同时把 find 里的 "
                "<code>fa[x] = </code> 删掉。用链式数据 (1,2)、(2,3)、…、(4999,5000) 再补 19 万条 (1,i) 边，观察 TLE；"
                "把两处改回来，同样的数据 0.02 s 跑完。"))

# ---------------------------------------------------------------- 数学补给
M = MATH("并查集为什么可以当成 O(1) 用", [
    P("并查集的均摊复杂度既不是 log 也不是常数，而是一个增长极慢的函数：<b>反阿克曼函数 α(n)</b>。"),
    P("阿克曼函数的前几项：A(1) = 2，A(2) = 4，A(3) = 16，A(4) = 65536，A(5) = 2⁶⁵⁵³⁶ ≈ 10¹⁹⁷²⁹。"
      "递推规则是 A(k+1) = 2<sup>A(k)</sup>——每一层把上一层的值整个塞进指数。"),
    P("α(n) 就是“取多少个 A 才盖得住 n”：α(n) = min{ k : A(k) ≥ n }。"),
    T(["n 的上界", "α(n)", "直观"], [
        ["4", "2", "课上演示用的规模"],
        ["16", "3", "再大一点也只多一步"],
        ["65536", "4", "n = 5000 的 Kruskal 落在这一档"],
        ["2⁶⁵⁵³⁶ ≈ 10¹⁹⁷²⁹", "5", "宇宙原子数约 10⁸⁰，离这档上界还差得远"],
    ]),
    P("结论：只要 n 小于 10¹⁹⁷²⁹，单次 find / merge 的均摊代价不超过 5 步，可以直接写成 O(1)。"
      "注意前提是<b>路径压缩与按大小合并同时开</b>：只开一个，上界是 O(log n)；两个都不开，是 O(n)。"),
    P("<b>那 Kruskal 的时间花在哪？排序。</b>m = 2×10⁵ 时 log₂m ≈ 17.6，比较次数约 m·log₂m = 3.5×10⁶；"
      "并查集部分只有约 2m = 4×10⁵ 次操作。排序占了九成以上。"),
    P("这解释了两条实践结论：① 优化 Kruskal 先看排序，别抠 find 的常数；② 边权范围很小时（0/1，或 ≤ 10⁴ 的整数），"
      "把 sort 换成计数排序 / 桶排序，总复杂度压到 O(m + W)，2×10⁵ 条边几乎是线性的。"),
])

CHECK = [
    "能默写 find 的一行路径压缩，并说清 <code>fa[x] = </code> 省掉之后会发生什么。",
    "能说清 merge 里“先 find、再判 x == y、最后按大小挂”这三步各防的是哪个 bug。",
    "能说出 cnt 的两个用途（提前退出、判连通），以及漏写判环那一行时答案会怎么错。",
    "能举出“边权相同导致 MST 不唯一”的例子，并说明为什么权值和仍然唯一。",
    "能说清为什么 MST 上 u→v 路径的最大边权就是 u、v 之间的瓶颈值。",
    "给定 n ≤ 5000、m ≤ 2×10⁵，能估出 Kruskal 大约是 10⁶ 量级操作，并判断不会 TLE。",
]

CH2 = CH(
    "关押罪犯", "P1525", "提高-/提高", "https://www.luogu.com.cn/problem/P1525",
    [P("S 城有两座监狱，关着 N 名罪犯，编号 1..N。有 M 对罪犯之间有仇恨，第 i 对的怨气值是 cᵢ。"
       "如果两名有仇恨的罪犯被关进同一座监狱，就会发生影响力为 cᵢ 的冲突；"
       "一年里所有冲突会按影响力从大到小排成一张表，市长只看最上面那一条。"
       "你要安排每名罪犯进哪座监狱，使这张表的第一条影响力最小。"),
     P("输入格式：第一行两个整数 N、M；接下来 M 行，每行三个整数 aⱼ、bⱼ、cⱼ（1 ≤ aⱼ &lt; bⱼ ≤ N，0 &lt; cⱼ ≤ 10⁹），"
       "表示 aⱼ 与 bⱼ 之间有怨气值为 cⱼ 的仇恨，每对罪犯组合只出现一次。"),
     P("数据范围：N ≤ 2×10⁴，M ≤ 10⁵。"),
     P("输出格式：一行一个整数，表示市长看到的最小影响力；如果一座监狱里都不发生冲突，输出 0。"),
     P("<b>样例输入</b><br><code>4 6<br>1 4 2534<br>2 3 3512<br>1 2 28351<br>1 3 6618<br>2 4 1805<br>3 4 12884</code><br>"
       "<b>样例输出</b><br><code>3512</code><br>"
       "样例解释：把 1、3 关进一座、2、4 关进另一座，剩下唯一同监狱的一对是 2 和 3，怨气 3512。")],
    hint=["题目要最小化的是「同一监狱内怨气值的最大值」。先想一个更简单的判定：如果允许的上界是 x，"
          "能不能把所有冲突都压到 ≤ x？这个判定比原问题好做得多。",
          "判定就是：只保留怨气 &gt; x 的那些仇恨对，它们必须被分到两座不同的监狱——这不就是「这张图能不能二分染色」吗？"
          "一旦判定是单调的，答案就能二分。",
          "还有一条更像 Kruskal 的路：把仇恨按怨气从大到小排序，一条一条处理，"
          "每次把两个人拆到两边（用并查集维护「谁和谁同侧」，另开一个 enemy 数组记住每个人第一个敌人）。"
          "第一次遇到「这两个人已经被逼到同一侧」时，那条边的怨气值就是答案。"],
    idea=["<b>① 换一个问法。</b>答案是「最小的 x，使得把怨气 &gt; x 的仇恨对全部分隔到两座监狱是可行的」。"
          "x 越大越容易做到，单调性成立。",
          "<b>② 并查集 + 贪心（本节做法，与 Kruskal 同一个骨架）。</b>把边按怨气<b>从大到小</b>排序，依次处理。"
          "对边 (u, v, c)：如果 find(u) == find(v)，说明 u、v 已经被前面那些<b>更大的</b>怨气逼到了同一侧，"
          "这条 c 无论怎么分都躲不掉，它就是答案；否则把两人拆开——并查集里「u 与 v 的敌人同侧」、「v 与 u 的敌人同侧」。",
          "<b>③ 为什么贪心对。</b>处理到 (u,v,c) 时，所有怨气更大的边都已经被成功拆开了，"
          "所以存在一种分配把 &gt; c 的冲突全部消掉，答案 ≤ c 是上界；而此刻 find(u) == find(v) 说明"
          "「u、v 不同侧」这个要求与前缀里的约束已经矛盾，任何分配都无法避免这条 c 的冲突，答案 ≥ c。两边合起来就是答案 = c。",
          "<b>④ 输出 0 的情况。</b>整张图（所有仇恨对）本身能被二分，一次冲突都不会发生。"
          "此时循环一次也没 break，ans 保持初值 0。",
          "<b>等价做法：二分 + 二分图染色。</b>二分上界 x，只保留 c &gt; x 的边跑染色判定，O((n+m) log 10⁹)。"
          "两条路都对，选一条写熟即可；并查集版常数更小，且直接复用了本节 Kruskal 的并查集。",
          "<b>复杂度。</b>排序 O(m log m) = 10⁵ × 17 ≈ 1.7×10⁶ 次比较，并查集部分 2m 次 find，几乎不耗时。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 20005, M = 100005;
int n, m;
struct Edge { int a, b, c; } e[M];
int fa[N], enemy[N];

int find(int x) { return fa[x] == x ? x : fa[x] = find(fa[x]); }

void merge(int x, int y) {
    x = find(x); y = find(y);
    if (x != y) fa[x] = y;
}

int main() {
    scanf("%d%d", &n, &m);
    for (int i = 0; i < m; ++i) scanf("%d%d%d", &e[i].a, &e[i].b, &e[i].c);

    // 怨气大的先处理：先保证更严重的冲突被拆开（与 Kruskal 同一个贪心骨架）
    sort(e, e + m, [](const Edge &p, const Edge &q) { return p.c > q.c; });

    for (int i = 1; i <= n; ++i) fa[i] = i;

    int ans = 0;
    for (int i = 0; i < m; ++i) {
        int u = e[i].a, v = e[i].b;
        if (find(u) == find(v)) { ans = e[i].c; break; }   // 只能关进同一间：这条就是答案
        if (enemy[u]) merge(enemy[u], v); else enemy[u] = v;   // u 的敌人和 v 同侧
        if (enemy[v]) merge(enemy[v], u); else enemy[v] = u;
    }

    printf("%d\n", ans);
    return 0;
}''',
    explain=[
        ("sort(e, e + m, [](const Edge &p, const Edge &q) { return p.c > q.c; });",
         "从大到小。和 Kruskal 反着来：先处理最不能容忍的冲突，小的留给后面。"),
        ("if (find(u) == find(v)) { ans = e[i].c; break; }",
         "两个人已经被更大的怨气逼到同一侧，这条必然同监狱。它是第一条躲不掉的，也就是答案。"),
        ("if (enemy[u]) merge(enemy[u], v); else enemy[u] = v;",
         "u 的敌人与 v 同侧。第一次遇到敌人时记下来，以后再遇到别的敌人就都并进这一侧——所以 enemy[u] 只需存一个代表。"),
        ("if (enemy[v]) merge(enemy[v], u); else enemy[v] = u;",
         "对称的另一半，一行都不能省。只写 u 那一边，等于只约束了一半的仇恨。"),
        ("for (int i = 1; i <= n; ++i) fa[i] = i;",
         "并查集初始化。漏了这行所有 find 都返回 0，第一条边就判成「已经同侧」→ 答案直接是第一大的怨气。"),
        ("int ans = 0;",
         "一条冲突都躲不掉时才输出 0——注意是 0，不是 −1，也不是「Impossible」。"),
    ],
    pitfalls=["只写 <code>merge(enemy[u], v)</code>，漏掉对称的 <code>merge(enemy[v], u)</code>：约束少一半，答案偏小。",
              "把排序写成从小到大：先处理的是最轻的冲突，答案会变成「最小怨气」而不是「最小化最大值」。",
              "enemy[u] 每次直接覆盖（写 <code>enemy[u] = v</code> 不判空）：只保留最后一条仇恨，前面的约束全丢 → WA。",
              "答案是 0 的情形当成无解输出 −1：题目要求 0（冲突可以不发生）。"],
    sample="输入：\n4 6\n1 4 2534\n2 3 3512\n1 2 28351\n1 3 6618\n2 4 1805\n3 4 12884\n输出：\n3512",
)

CH = CH(
    "无线通讯网", "P1991", "提高-", "https://www.luogu.com.cn/problem/P1991",
    [P("国防部计划用无线网络连接若干个边防哨所。每台哨所都配一台无线电收发器，收发器的通信距离为 d："
       "两个哨所之间的距离不超过 d 时才能用无线电直接通信。"),
     P("现在有 S 台哨所可以额外加装卫星电话，卫星电话之间的距离不受任何限制（装了卫星电话的两台哨所永远可以通信）。"),
     P("给出 S、P 和 P 个哨所的坐标，求能连通所有哨所的最小的 d。"),
     P("输入格式：第一行两个整数 S、P（1 ≤ S ≤ 100，S ≤ P ≤ 500）。<br>"
       "接下来 P 行，每行两个整数 xᵢ、yᵢ（0 ≤ xᵢ, yᵢ ≤ 10000），表示第 i 个哨所的坐标。"),
     P("输出格式：一行一个实数，表示 d 的最小值，保留两位小数。")],
    hint=["卫星电话的作用不是“传得更远”，而是“允许整张网络断成 S 块”——块内必须靠无线电连起来。",
          "先假想 d 已经确定：只保留长度 ≤ d 的边，你能算出图被分成几块吗？这个判定和 Kruskal 有什么关系？",
          "把边按长度从小到大加，每加一条能连通两块的边，块数就减 1。数一数块数减到 S 时你加到第几条边。"],
    idea=["<b>把卫星电话翻译成连通块数。</b>S 台卫星电话各自装在一个连通块里，块与块之间靠卫星通信，块内部必须靠无线电连通。"
          "所以最终恰好允许剩下 S 个连通块。分成更少块就浪费了电话，分成更多块则有一块没有电话、无法与外界通信。",
          "<b>问题变成：</b>把 P 个点分成 S 块，使每块内部连通所需的无线电距离尽可能小，并对所有块取最大值。"
          "这正是“最小化最大边”的瓶颈问题，交给 MST。",
          "<b>Kruskal 恰好是一个不断减少连通块的过程。</b>初始 P 块，每加入一条不成环的边，块数减 1。"
          "块数从 P 减到 S 需要 P − S 次合并，第 P − S 条被加入的边的长度就是答案——因为它正是“让块数刚好降到 S”的那道坎。",
          "<b>为什么不是第 P − S + 1 条？</b>第 P − S 条加入后块数已经是 S，此时可以收手了；"
          "再加一条就把块数压到 S − 1，等于浪费了一台卫星电话，而那条边只会更长。",
          "<b>边界：</b>S ≥ P 时每台哨所都能装卫星电话，不需要任何无线电，d = 0。不特判会让“凑够 P − S 条”永远不成立，"
          "ans 被更新到最大边。",
          "<b>复杂度。</b>边数 P(P−1)/2 ≤ 124750，排序约 1.2×10⁵ × 17 ≈ 2×10⁶ 次比较，并查集十余万次操作，几十毫秒。",
          "<b>等价写法。</b>也可以二分 d，判定“只用长度 ≤ d 的边能否把图连成 ≤ S 块”，复杂度 O(P² log)，"
          "能过但多一个 log，而 Kruskal 一次就做完了。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXP = 505, MAXE = MAXP * MAXP;   // 完全图最多 P(P-1)/2 条边

struct Edge { int u, v; double w; } e[MAXE];
int fa[MAXP], sz[MAXP];
double x[MAXP], y[MAXP];

int find(int a) { return fa[a] == a ? a : fa[a] = find(fa[a]); }

bool merge(int a, int b) {                  // 返回 true 表示这次真的合并了两块
    a = find(a); b = find(b);
    if (a == b) return false;               // 已连通，这条边会成环
    if (sz[a] < sz[b]) swap(a, b);
    fa[b] = a; sz[a] += sz[b];
    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int S, P;
    cin >> S >> P;
    for (int i = 1; i <= P; ++i) cin >> x[i] >> y[i];

    if (S >= P) {                           // 每台都装卫星电话，不需要无线电
        cout << fixed << setprecision(2) << 0.0 << "\n";
        return 0;
    }

    int m = 0;
    for (int i = 1; i <= P; ++i)            // 建完全图：任意两点都可能用无线电通信
        for (int j = i + 1; j <= P; ++j) {  // 从 i+1 开始，避免自环与重复边
            double dx = x[i] - x[j], dy = y[i] - y[j];
            e[++m] = {i, j, sqrt(dx * dx + dy * dy)};
        }

    sort(e + 1, e + m + 1, [](const Edge &a, const Edge &b) { return a.w < b.w; });

    for (int i = 1; i <= P; ++i) { fa[i] = i; sz[i] = 1; }

    int need = P - S;                       // 从 P 块压到 S 块，需要 P-S 次合并
    int got = 0;
    double ans = 0;
    for (int i = 1; i <= m; ++i) {
        if (!merge(e[i].u, e[i].v)) continue;   // 成环，跳过
        ans = e[i].w;                       // 记下这次合并用的边长
        if (++got == need) break;           // 凑够 P-S 条就停
    }

    cout << fixed << setprecision(2) << ans << "\n";
    return 0;
}''',
    explain=[
        ("const int MAXE = MAXP * MAXP;", "完全图有 P(P−1)/2 条边，P ≤ 500 时是 124750。开 P² 更宽松，也不用算半天。"),
        ("bool merge(...)", "把 merge 改成返回 bool：返回 true 表示“这次真的合并了两块”，Kruskal 的计数就靠它。"
                            "返回值比在外面再判一次 find 更省一次查找。"),
        ("S >= P", "每台哨所一台卫星电话，d 可以取 0。不特判的话 need ≤ 0，<code>++got == need</code> 永远不成立，"
                    "循环会一路加到最后一条边，ans 变成最大边长 → WA。"),
        ("for (int j = i + 1; ...)", "只连 i &lt; j 的点对。写成 j = 1 会多出一倍的重复边和 P 条自环（距离 0，"
                                      "会排在最前面，被 merge 判成同集合跳过，不致命但白排一遍）。"),
        ("sqrt(dx * dx + dy * dy)", "欧氏距离。坐标差最大 10⁴，平方和最大 2×10⁸，double 有 53 位有效位，精度绰绰有余。"),
        ("sort 按 w 升序", "Kruskal 的核心。用 double 排序时 cmp 仍写 &lt;，别写 &lt;=。"),
        ("int need = P - S;", "P 个点最终要剩 S 个连通块，每次成功合并让块数减 1，所以需要 P − S 条边。"),
        ("ans = e[i].w;", "每次真合并都覆盖一次，最后一次覆盖的正是第 need 条边的长度。"),
        ("if (++got == need) break;", "凑够就停。后面的边更长，不可能让答案更小。"),
        ("fixed << setprecision(2)", "固定两位小数。用 cout 而不是 printf，避免和关闭同步的 cin 混用出问题。"),
    ],
    pitfalls=["忘了 S ≥ P 的特判：need ≤ 0 时 break 永远不触发，ans 变成最大边长 → WA。",
              "距离用 int 存或让 sqrt 结果被截断成整数：排序顺序错，答案偏差可达 0.5 以上 → WA。",
              "只统计到 P − S − 1 条（下标差一）：答案取到了第二大的那条，比正确答案小 → WA。",
              "把 <code>++got == need</code> 写成 <code>got++ == need</code>：先比较后自增，会多加一条边 → 答案偏大。",
              "输出不带两位小数，或写成 <code>cout &lt;&lt; ans</code>：评测要求 <code>212.13</code> 这样的格式 → WA。",
              "二分答案的写法里把“连通块数 ≤ S”错写成“&lt; S”：答案偏大 → WA。"],
)

PORTAL = {
    "course": "图论入门",
    "mark": "\u25c8",
    "home": "../../\u6570\u5b66\u5206\u533a/\u56fe\u8bba/index.html",
    "intro": "「n 个点连通用 n-1 条边」「树的每条边都是桥」这些结论在《图论入门》里是定理，不是口诀；"
             "Kruskal 为什么对，那里给了切分性质的证明。",
    "links": [
        ("1.3", "树与生成树",
         "../../\u6570\u5b66\u5206\u533a/\u56fe\u8bba/sections/1-3.html",
         "树的等价刻画、生成树与 Kruskal 的切分性质证明"),
    ],
}

LESSONS = [LESSON(
    62, "最小生成树与并查集",
    "一张图里挑 n−1 条边把所有点连起来，还要最省。Kruskal 的两块拼图：并查集负责判断“会不会成环”，"
    "排序贪心负责“最省”。顺带把 MST 的唯一性与瓶颈路两个理论问题一次讲清。",
    70, ["Kruskal", "并查集", "瓶颈路"], "提高-",
    SEC, math=M, portal=PORTAL, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》最小生成树与并查集两节（割性质、瓶颈路）",
          "《算法竞赛入门笔记》图论篇：并查集的两种优化与均摊复杂度",
          "洛谷 P3366、P2330、P1991 题解区的高赞实现"],
)]
