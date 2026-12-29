# -*- coding: utf-8 -*-
"""第 75 节 · LCA 进阶与 Kruskal 重构树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("倍增 LCA（第 94 节）虽直观，但在 n = 5×10<sup>5</sup> 时仅倍增表就要占 40 MB 内存且跳步常数偏大。本节先补全另外两把 LCA 利器——<b>O(n) 空间极小常数的树剖 LCA</b> 与 <b>O(n + q α(n)) 离线 Tarjan LCA</b>；随后把 Kruskal 过程与 LCA 深度融合，引出省选高频结构<b>Kruskal 重构树</b>，把「只走合法边权可达的连通块」直接压成树上的一棵子树。"))
SEC.append(Q("树剖 LCA 用线性空间换来最快在线查询，Tarjan LCA 用一次 DFS 回溯通吃离线询问；Kruskal 重构树把边化为虚点，让「限权连通块」瞬间等价于「倍增祖先的整棵子树」。"))

# ================================================================ 主题 1：LCA 进阶（树剖 LCA 与离线 Tarjan LCA）
SEC.append(INTRO(
    "树剖 LCA 与离线 Tarjan LCA：突破倍增的时空常数",
    what=[P("<b>重链剖分 LCA（树剖 LCA）</b>为每个非叶节点挑出子树最大的「重儿子」，连成若干互不相交的「重链」，查询 LCA 时每次让链顶更深的一侧直接跳到其链顶的父亲，直到两点落入同一重链后返回较浅点。<b>离线 Tarjan LCA</b>把所有询问先挂到对应点上，在一次 DFS 中借助并查集维护「已回溯子树的合并根」，每扫到已访问的询问另一端，其并查集根即为 LCA。")],
    can=[L([
        "<b>树剖 LCA</b>：在线算法，O(n) 预处理、<b>O(n) 空间</b>（无 log 倍表）、单次查询 O(log n) 且常数极小，实测比倍增快 3~5 倍，同时是第 76 节树链剖分的直接前奏；",
        "<b>离线 Tarjan LCA</b>：离线算法，仅需一遍 DFS 与并查集，总时间 <b>O(n + q α(n))</b>、空间 O(n + q)，当询问全离线且无需维护路径极值时极为轻便。"
    ])],
    frame=[C(r'''// 树剖 LCA 极简查询（预处理 sz/son/fa/dep/top 后仅 6 行）
int lca(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}

// 离线 Tarjan LCA 核心回溯
void tarjan(int u, int p) {
    vis[u] = true;
    dsu[u] = u;
    for (int v : g[u]) {
        if (v == p) continue;
        tarjan(v, u);
        dsu[v] = u; // 子树 v 全部回溯完，并入父节点 u
    }
    for (auto [v, id] : qry[u])
        if (vis[v]) ans[id] = find_set(v);
}''', "树剖 LCA 与离线 Tarjan LCA 最小骨架"),
           DIAG("compare", cap="倍增 / 树剖 / 离线 Tarjan 三种 LCA 算法综合对比",
                left=("在线查询：倍增 vs 树剖", [
                    "倍增：O(n log n) 时空，方便顺手维护路径最值与 k 级祖先",
                    "树剖：O(n) 预处理与空间，在线 O(log n) 但常数极小",
                    "n = 5×10⁵ 模板题中树剖耗时与内存全面碾压倍增",
                    "注：Euler 序 + ST 表还可做到 O(n log n) 预处理、O(1) 查询"
                ]),
                right=("离线批量：Tarjan LCA", [
                    "必须提前读入全部 q 次询问并双向挂在节点上",
                    "单次 DFS + 并查集，时间近线性 O(n + q α(n))",
                    "空间仅 O(n + q)，代码极短",
                    "不支持强制在线询问，也不能顺手查路径边权最值"
                ]))],
    cover="覆盖：树剖 LCA / 离线 Tarjan LCA / 三法选型对比",
    think=[
        ("离线 Tarjan LCA 中，为什么必须把 dsu[v] = u 写在递归 tarjan(v, u) 返回之后，而不是在进入 tarjan(v, u) 之前就提前把 v 合并到 u？",
         "结论：若在递归前就执行 dsu[v] = u，会把子树 v 内部点对的 LCA 全部错算成 u（甚至更上层仍在栈中的祖先）。理由：Tarjan 依赖的关键不变量是「当前仍在递归栈上的节点自身就是所在并查集的根，而已完整回溯的子树才被挂到其栈中父节点上」。只有等子树 v 内所有点的内部询问全部处理完、准备退回 u 时，才把 v 并入 u，这样后续访问 u 的其他子树时查到 v 内部任意点都能准确落到 u。常见错路：把并查集合并提前到遍历邻点之前，导致所有同子树内询问全错。"),
    ],
))

SEC.append(DERIVE(
    "树剖跳链对数上界与 Tarjan 回溯着色不变量",
    [P("问题：树剖每次只跳一条重链，为什么最坏也不会退化成 O(n)？Tarjan 仅凭一个 <code>vis</code> 数组和一个并查集，凭什么对任意询问 (u, v) 恰好只算准一次？")],
    [("① 树剖轻边减半证明 O(log n) 查询",
      [P("称 u 连向非重儿子的边为<b>轻边</b>。设 (p, c) 是一条轻边，因 c 不是 p 的重儿子，p 必有另一个重儿子 s 满足 <code>sz[s] ≥ sz[c]</code>，从而 <code>sz[p] ≥ sz[s] + sz[c] + 1 &gt; 2·sz[c]</code>。因此每跨过一条轻边向上走，子树规模至少翻倍！从任意节点走到根，最多跨过 <code>⌊log<sub>2</sub> n⌋</code> 条轻边，也就最多经过 <code>⌊log<sub>2</sub> n⌋ + 1</code> 条重链，故 <code>while (top[u] != top[v])</code> 迭代次数严格 ≤ 2 log<sub>2</sub> n。")],
      [P("验证：即使整棵树是一条长为 n 的链，整条链只有 1 条重链（无轻边），<code>top[u] == top[v]</code> 一次也不进 while 循环，查询瞬间 O(1) 返回！")]),
     ("② Tarjan 回溯时的状态不变量",
      [P("对询问 (u, v)，不失一般性设 DFS 中 v 比 u 更早访问完或正在 u 的祖先链上。进入 u 处理挂在 u 上的询问时：① 若 v 在 u 的祖先链上，v 仍在栈中尚未回溯，<code>dsu[v] == v</code>，<code>find_set(v) = v = LCA(u, v)</code>；② 若 v 在已回溯的其他子树中，设 w = LCA(u, v)，那么包含 v 的那棵 w 的儿子子树已经完整回溯并合并到了 w，而 w 本身仍在递归栈上尚未合并给父节点，故 <code>find_set(v) = w = LCA(u, v)</code>！")],
      [P("验证：如果把 <code>vis[u] = true</code> 写在进 <code>tarjan(u)</code> 的第一行，那么即使出现自询问 <code>u == v</code> 或先处理儿子后扫询问，也能在 <code>u</code> 处准确命中并得 <code>find_set(u) == u</code>。")])],
    [P("结论：树剖 LCA 以 O(n) 空间实现极快在线 O(log n) 查询；Tarjan LCA 以单遍 DFS 回溯实现 O(n + q α(n)) 离线批量查询。")],
    cover="覆盖：轻边减半证明 / Tarjan 不变量证明",
))

SEC.append(WALK(
    "LCA 进阶落地：O(n) 空间高速在线树剖 LCA（附 Tarjan 对照）",
    [P('例题 · 【模板】最近公共祖先（LCA） · <a href="https://www.luogu.com.cn/problem/P3379" target="_blank" rel="noopener">洛谷 P3379</a> <span class="badge diff">普及+/提高</span> —— 给定 n ≤ 5×10<sup>5</sup> 个节点、以 s 为根的树，在线回答 m ≤ 5×10<sup>5</sup> 次询问两点 (u, v) 的最近公共祖先。')],
    [("① 两次 DFS 剖分重链（dfs1 求重儿子，dfs2 赋链顶 top）",
      [C(r'''void dfs1(int u, int p) {
    fa[u] = p; dep[u] = dep[p] + 1; sz[u] = 1;
    for (int v : g[u]) {
        if (v == p) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}
void dfs2(int u, int tp) {
    top[u] = tp;
    if (!son[u]) return;
    dfs2(son[u], tp); // 重儿子延续当前链顶
    for (int v : g[u])
        if (v != fa[u] && v != son[u]) dfs2(v, v); // 轻儿子新开重链
}''', "树剖 LCA 预处理两遍 DFS")],
      [P("<code>dfs1</code> 求出每个点的子树大小 <code>sz</code> 与重儿子 <code>son</code>；<code>dfs2</code> 让重儿子继承父节点的链顶 <code>tp</code>，轻儿子以自身作为新链顶。整套仅需 5 个一维 int 数组，内存约 10 MB。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;
vector<int> g[N];
int fa[N], dep[N], sz[N], son[N], top[N];

void dfs1(int u, int p) {
    fa[u] = p;
    dep[u] = dep[p] + 1;
    sz[u] = 1;
    for (int v : g[u]) {
        if (v == p) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void dfs2(int u, int tp) {
    top[u] = tp;
    if (!son[u]) return;
    dfs2(son[u], tp);
    for (int v : g[u])
        if (v != fa[u] && v != son[u]) dfs2(v, v);
}

int lca(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, s;
    cin >> n >> m >> s;
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    dfs1(s, 0);
    dfs2(s, s);
    for (int i = 1; i <= m; ++i) {
        int u, v;
        cin >> u >> v;
        cout << lca(u, v) << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("预处理 O(n)，单次询问 O(log n) 且极少缓存未命中。若本题改为离线 Tarjan 写法，只需将查询成对压入 <code>qry[u]</code> 与 <code>qry[v]</code>，跑一遍 <code>tarjan(s, 0)</code> 即可。")])],
    [P("竞赛用法：纯求在线 LCA 首选树剖 LCA（省空间、速度快、代码短）；若还需倍增上跳 k 级祖先或限权跳祖先（如下文的 Kruskal 重构树），再选倍增 LCA。")],
    cover="覆盖：洛谷 P3379 / 树剖 LCA 模板",
    tags=["模型：树剖 LCA", "O(n) 空间 + O(log n)", "坑：判断 dep[top[u]] 而非 dep[u]"],
    think=[
        ("树剖 LCA 的 while 循环里，为什么必须比较 dep[top[u]] 与 dep[top[v]] 来决定谁往上跳，而不能比较 dep[u] 与 dep[v]？",
         "结论：若比较 dep[u] 与 dep[v]，较深点所在的重链链顶反而可能比另一点更浅，一旦向上跳到 fa[top[u]] 就会直接越过真正的 LCA！理由：假设 LCA 是点 1，u 挂在一条从 1 延伸到深度 10 的长重链底端（top[u] = 1, dep[u] = 10），而 v 是一条从深度 3 分叉出去的轻边叶子（top[v] = v, dep[v] = 4）。若按 dep[u] > dep[v] 让 u 跳到 fa[top[u]] = 0，直接跳过根节点 1 死循环或错解；只有让链顶更深的 v 先跳到 fa[top[v]]（深度 3），才能安全汇入 u 所在重链。常见错路：手滑少打了一层 top[] 写成 dep[u] < dep[v]。"),
    ],
))

# ================================================================ 主题 2：Kruskal 重构树
SEC.append(INTRO(
    "Kruskal 重构树：把图上边权门槛变成树上子树",
    what=[P("在执行 Kruskal 算法按边权排序合并两个连通块 r<sub>u</sub>、r<sub>v</sub> 时，<b>不直接连边</b>，而是新建一个编号为 <code>++tot</code> 的虚点，将当前边权 <code>w</code> 赋给虚点点权 <code>val[tot] = w</code>，并把 r<sub>u</sub> 与 r<sub>v</sub> 设为 <code>tot</code> 的左右儿子，同时将并查集两者的根都指向 <code>tot</code>。由此建出的一棵（或一片）最多含 <b>2n − 1 个节点</b>的二叉树，称为<b>Kruskal 重构树</b>。")],
    can=[L([
        "<b>原图节点全是叶子，新虚点全是度 2 内部点</b>：1..n 为原图节点，n+1..tot 为合并虚点；",
        "<b>点权满足二叉堆单调性</b>：按边权升序建树时，父节点点权 ≥ 子节点点权（大根堆）；按边权降序建树时，父节点点权 ≤ 子节点点权（小根堆）；",
        "<b>最小/最大瓶颈路即 LCA 点权</b>：升序重构树中，原图 u 到 v 所有路径最大边权的最小值 = <code>val[LCA(u, v)]</code>；降序重构树中对应最小边权的最大值；",
        "<b>限权连通块即单棵子树</b>：从 u 出发只走权 ≤ x（升序建树）或 &gt; p（降序建树）的边能到达的全部原图点，恰好是从 u 倍增上跳到最高满足条件祖先的<b>子树内所有叶子</b>！"
    ])],
    frame=[C(r'''// Kruskal 重构树建树骨架（升序建大根堆；降序只需改排序方向）
int tot = n;
for (int i = 1; i <= 2 * n; ++i) dsu[i] = i;
sort(e + 1, e + m + 1, [](const Edge& a, const Edge& b) { return a.w < b.w; });
for (int i = 1; i <= m; ++i) {
    int ru = find_set(e[i].u), rv = find_set(e[i].v);
    if (ru != rv) {
        ++tot;
        val[tot] = e[i].w;
        dsu[ru] = dsu[rv] = tot;
        tr[tot].push_back(ru);
        tr[tot].push_back(rv);
    }
}''', "Kruskal 重构树建树最小骨架"),
           T(["关键量", "规模与注意点"], [
               ["节点数 tot", "连通图恰为 2n - 1，所有树上数组（dsu/tr/fa/val/dfn）必须开 2N！"],
               ["val[u]", "虚点存对应合并边权；实点 (1..n) 升序建树常设 0，降序建树常设 +INF"],
               ["森林处理", "若原图不连通，重构结果是森林：遍历所有 dsu[i] == i 的根分别 DFS"],
           ]),
           DIAG("btree", cap="4 点图（边 (1,2)=2, (3,4)=3, (2,3)=5）按升序建出的 Kruskal 重构树（大根堆）",
                root={"t": "7 [val=5]", "kids": [
                    {"t": "5 [val=2]", "kids": [
                        {"t": "1"}, {"t": "2"}
                    ]},
                    {"t": "6 [val=3]", "kids": [
                        {"t": "3"}, {"t": "4"}
                    ]},
                ]},
                note="只走边权 <= 3 的边从点 4 出发：倍增上跳到最高 val <= 3 的祖先 6，其子树叶子 {3, 4} 即全部可达点；1 与 4 最小瓶颈路为 val[LCA(1,4)] = val[7] = 5。")],
    cover="覆盖：Kruskal 重构树定义 / 四大核心性质 / 建树骨架",
    think=[
        ("Kruskal 重构树的数组空间为什么必须开到 2N，且如果原图本身不连通，对重构树跑 DFS 预处理时应该怎么找根？",
         "结论：每合并一次连通块就新增 1 个虚点，n 个点最多合并 n - 1 次，所以总点数最多 2n - 1，所有节点数组必须开 2N；若原图不连通则构成森林，不能只从 tot 一个点开始 DFS，必须枚举所有满足 find_set(i) == i（或尚未访问的根）分别启动 DFS。理由：不连通图的重构树有多个连通分量根，只从 tot 开始会漏掉其余连通块的倍增表和 DFS 序。常见错路：惯性把 fa[N][LOG] 开成 1 倍 N 导致数组越界 RE，或者直接 dfs(tot, 0) 忽略多连通块。"),
    ],
))

SEC.append(DERIVE(
    "重构树为何能把「动态限权连通块」转化为「静态单棵子树」",
    [P("问题：原图随着每次询问的门槛 x 不同，合法边集合在不停变化，为什么一棵预处理好的静态重构树就能应对任意 x 的在线询问？")],
    [("① 并查集合并历史的树化保留",
      [P("考虑按边权升序运行 Kruskal 直到恰好处理完所有权 ≤ x 的边。此刻并查集里的每一个连通块，恰好就是原图只保留权 ≤ x 的边后的连通块！在重构树里，这一时刻每个连通块对应的恰是一棵以某虚点 r 为根的完整子树——且子树内所有虚点都是之前合并的（权 ≤ x），而 r 之后才会被更重的边合并（故 r 的父点权 &gt; x，或 r 为树根）。")],
      [P("验证：因此「从点 u 出发只走权 ≤ x 的边可达的所有原图点」，与「从叶子 u 沿重构树向上走到最高满足 <code>val[anc] ≤ x</code> 的祖先，其整棵子树的叶子集合」严格一一对应。")]),
     ("② 堆单调性支持 O(log n) 倍增定位 + 子树信息维护",
      [P("因为从任意叶子向上到根的路径上，虚点权值单调递增（降序建树则单调递减），所以「<code>val[anc] ≤ x</code>」（或降序时的「<code>val[anc] &gt; p</code>」）在根链上具有严格二分单调性，用倍增表 <code>fa[u][k]</code> 从高位到低位试跳即可在 O(log n) 精准停在最高合法祖先。定位到祖先 <code>anc</code> 后：求子树最小/最大值可直接预处理静态数组 <code>best[anc]</code> O(1) 返回；求子树第 k 大则把叶子按 DFS 序拍平后套主席树（见挑战 2）。")],
      [P("验证：降序建树（如归程只走海拔 &gt; p 的边）中，令虚拟根父 <code>val[0] = -1</code>（小于任何合法水位 p ≥ 0），倍增条件写 <code>fa[v][k] &amp;&amp; val[fa[v][k]] &gt; p</code>，永远不会越过树根。")])],
    [P("结论：Kruskal 重构树把每次询问动态变化的「限权连通块」永久冻结为静态树子树，配合倍增 O(log n) 定位，瞬间嫁接所有树上维护工具（DP、DFS 序、主席树）。")],
    cover="覆盖：连通块与子树双射证明 / 倍增定位原理",
    think=[
        ("如果题目给的限制不是「只能走边权 <= x 的边」，而是「只能经过点权 <= x 的点」，还能套用 Kruskal 重构树吗？怎么转化？",
         "结论：完全可以！把每条无向边 (u, v) 的边权定义为两端点权的最大值 w(u, v) = max(a[u], a[v])（若限制为点权 >= x 则取 min(a[u], a[v])），再按新边权建 Kruskal 重构树即可。理由：一条路径上所有中间点和端点都满足点权 <= x，当且仅当路径上每一条边都满足 max(a[u], a[v]) <= x（前提起点本身满足 a[s] <= x，否则连起点都不合法需单独特判）。常见错路：忘了特判起点自身点权超限的情况，导致把起点当作合法连通块输出。"),
    ],
))

SEC.append(WALK(
    "Kruskal 重构树落地：强制在线「开车 + 步行」最短归程",
    [P('例题 · [NOI2018] 归程 · <a href="https://www.luogu.com.cn/problem/P4768" target="_blank" rel="noopener">洛谷 P4768</a> <span class="badge diff">省选/NOI-</span> —— 多测，n ≤ 2×10<sup>5</sup> 点、m ≤ 4×10<sup>5</sup> 条无向边（含长度 l 与海拔 a），Q ≤ 4×10<sup>5</sup> 次强制在线询问：从 v 出发免费开车经任意多条海拔 &gt; p 的边，下车后步行回 1 号点，求最小步行总长度。')],
    [("① Dijkstra 预处理步行最短路 + 按海拔降序建重构树维护子树最小距离",
      [C(r'''// 1) 从 1 号点跑一次 Dijkstra，得每个点步行回 1 的最短路 dist[u]
// 2) 按海拔 a 降序建 Kruskal 重构树，并自底向上直接维护子树最小 dist
sort(edges.begin(), edges.end(), [](const Edge& x, const Edge& y) {
    return x.a > y.a;
});
int tot = n;
for (int i = 1; i <= 2 * n; ++i) dsu[i] = i;
for (int i = 1; i <= n; ++i) min_d[i] = dist[i], val[i] = INT_MAX;
for (const auto& e : edges) {
    int ru = find_set(e.u), rv = find_set(e.v);
    if (ru != rv) {
        ++tot;
        val[tot] = e.a;
        min_d[tot] = min(min_d[ru], min_d[rv]);
        dsu[ru] = dsu[rv] = tot;
        tr[tot].push_back(ru);
        tr[tot].push_back(rv);
    }
}''', "降序建重构树与子树最值维护"),
       DIAG("flow", cap="离线 Tarjan LCA 回溯 & Kruskal 重构树倍增跳祖先核心流程", items=[
           "先从 1 号点跑堆优化 Dijkstra，预处理所有点步行回家的最短路 dist[1..n]",
           "将所有边按海拔 a 降序排列，建出小根堆性质的 Kruskal 重构树，同时维护 min_d[tot] = min(min_d[ru], min_d[rv])",
           {"c": "dfs(tot, 0);", "t": "在重构树上预处理倍增祖先表 fa[u][k]"},
           "解密强制在线询问 (v, p)，从叶子 v 开始从高位到低位倍增上跳",
           {"q": "fa[v][k] != 0 且 val[fa[v][k]] > p？", "yes": "令 v = fa[v][k] 继续上跳", "no": "尝试更小步长 k - 1"},
           "最终停在最高可达祖先 v，输出 lastans = min_d[v]",
       ])],
      [P("把「开车」与「步行」彻底解耦：下车点就是从 v 只走海拔 &gt; p 的边能到达的连通块里的任意点，因此答案就是该连通块中 <code>dist[u]</code> 的最小值——即重构树最高合法祖先的 <code>min_d[anc]</code>！")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 200005;
const int LOG = 19;
const long long INF = 4e18;

struct Edge { int u, v; long long l; int a; };

int n, m, tot;
vector<pair<int, long long>> g[N];
vector<int> tr[2 * N];
long long dist_arr[N], min_d[2 * N];
int dsu[2 * N], val[2 * N], fa[2 * N][LOG];

int find_set(int x) { return dsu[x] == x ? x : dsu[x] = find_set(dsu[x]); }

void dijkstra() {
    fill(dist_arr + 1, dist_arr + n + 1, INF);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
    dist_arr[1] = 0;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist_arr[u]) continue;
        for (auto [v, w] : g[u]) {
            if (dist_arr[v] > d + w) {
                dist_arr[v] = d + w;
                pq.push({dist_arr[v], v});
            }
        }
    }
}

void dfs_tree(int u, int p) {
    fa[u][0] = p;
    for (int k = 1; k < LOG; ++k)
        fa[u][k] = fa[fa[u][k - 1]][k - 1];
    for (int v : tr[u]) dfs_tree(v, u);
}

void solve() {
    cin >> n >> m;
    for (int i = 1; i <= n; ++i) g[i].clear();
    vector<Edge> edges(m);
    for (int i = 0; i < m; ++i) {
        cin >> edges[i].u >> edges[i].v >> edges[i].l >> edges[i].a;
        g[edges[i].u].push_back({edges[i].v, edges[i].l});
        g[edges[i].v].push_back({edges[i].u, edges[i].l});
    }
    dijkstra();
    sort(edges.begin(), edges.end(), [](const Edge& x, const Edge& y) {
        return x.a > y.a;
    });
    tot = n;
    for (int i = 1; i <= 2 * n; ++i) {
        dsu[i] = i;
        tr[i].clear();
    }
    for (int i = 1; i <= n; ++i) {
        min_d[i] = dist_arr[i];
        val[i] = INT_MAX;
    }
    for (const auto& e : edges) {
        int ru = find_set(e.u), rv = find_set(e.v);
        if (ru != rv) {
            ++tot;
            val[tot] = e.a;
            min_d[tot] = min(min_d[ru], min_d[rv]);
            dsu[ru] = dsu[rv] = tot;
            tr[tot].push_back(ru);
            tr[tot].push_back(rv);
        }
    }
    dfs_tree(tot, 0);
    int Q, K;
    long long S;
    cin >> Q >> K >> S;
    long long lastans = 0;
    while (Q--) {
        long long v0, p0;
        cin >> v0 >> p0;
        int v = (int)((v0 + K * lastans - 1) % n + 1);
        long long p = (p0 + K * lastans) % (S + 1);
        for (int k = LOG - 1; k >= 0; --k) {
            if (fa[v][k] && val[fa[v][k]] > p) v = fa[v][k];
        }
        lastans = min_d[v];
        cout << lastans << '\n';
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) solve();
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单组测试时间 O((m + Q) log n)，空间 O(n log n + m)。注意本题卡 SPFA，第一步求最短路必须写堆优化 Dijkstra，且多组数据务必清空 <code>g[1..n]</code> 与 <code>tr[1..2n]</code>。")])],
    [P("竞赛用法：只要看到「给定门槛值，允许任意免费经过满足权值条件的边，再对可达点集求最值/第 k 大/个数」，立即锁定 Kruskal 重构树 + 倍增跳祖先。")],
    cover="覆盖：洛谷 P4768 / Kruskal 重构树经典模板",
    tags=["模型：Kruskal重构树+Dijkstra", "O((m+Q) log n)", "坑：2N 空间与多测清空"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（重构树节点数组只开 N 导致 RE）：</b>Kruskal 重构树最多有 2n − 1 个节点，<code>dsu</code>、<code>val</code>、<code>tr</code>、<code>fa[2*N][LOG]</code> 以及倍增层数 <code>LOG</code>（2n = 4×10<sup>5</sup> 需 LOG = 19）必须全部按 2N 配置。",
    "<b>错 2（树剖 LCA 比深写成 dep[u] &lt; dep[v]）：</b>跳重链时必须比较链顶深度 <code>dep[top[u]] &lt; dep[top[v]]</code>，写成 <code>dep[u] &lt; dep[v]</code> 会直接跳过正确 LCA。",
    "<b>错 3（重构树倍增条件漏判根节点 0 或方向搞反）：</b>升序建树（大根堆）走边权 ≤ x，条件是 <code>fa[u][k] &amp;&amp; val[fa[u][k]] &lt;= x</code>；降序建树（小根堆）走边权 &gt; p，条件是 <code>fa[u][k] &amp;&amp; val[fa[u][k]] &gt; p</code>。漏写 <code>fa[u][k]</code> 会跳到 0 号虚点。",
    "<b>错 4（P4768 误用 SPFA 或多测清空不彻底）：</b>P4768 明确卡 SPFA，必须写堆优化 Dijkstra；多测时每次要清空 <code>tr[1..2n]</code> 并重置 <code>lastans = 0</code>，且强制在线解密中间乘法 <code>K * lastans</code> 必须用 <code>long long</code>。"
]))

SEC.append(REPRO(
    "独立默写「树剖 LCA」与「Kruskal 重构树建树 + 倍增定位」，用随机无向带权图与暴力 BFS 找限权连通块的程序对拍 500 组（含不连通图与重边）。",
    "刻意把重构树升序排序改成降序或去掉 <code>if (fa[v][k])</code> 判断，观察对拍报错并确认定位逻辑。"
))

M = MATH("数学补给：重链剖分轻边上界与重构树倍增内存估算", [
    P("树剖 LCA 证明补充：从任意节点 u 到根的路径上，经过的轻边条数满足每次子树规模严格翻倍，因此轻边数 ≤ log<sub>2</sub> n，重链切换次数 ≤ log<sub>2</sub> n。由于随机树或绝大多数构造树上重链极长，平均仅需跳 2~4 次即落入同链，常数远小于固定扫描 18 位的倍增 LCA。"),
    P("Kruskal 重构树内存估算：n = 2×10<sup>5</sup> 时 2n = 4×10<sup>5</sup>，取 <code>LOG = 19</code>（2<sup>18</sup> = 262144 &lt; 4×10<sup>5</sup> &lt; 2<sup>19</sup> = 524288），<code>fa[400005][19]</code> 占约 30.4 MB，加上边表与邻接表总内存约 65 MB，在 512 MB 空间内绰绰有余。")
])

CHECK = [
    "能根据在线/离线、内存限制与是否要维护路径信息，在倍增 / 树剖 / Tarjan 三种 LCA 中快速选型。",
    "能一次写对树剖 LCA（记住比较 dep[top[u]] 与 dep[top[v]]）以及 Tarjan LCA 的回溯合并时机。",
    "能清晰区分升序建树（大根堆，限权 ≤ x）与降序建树（小根堆，限权 > p），记住 2N 空间与多连通块森林遍历。",
]

CH1 = CH(
    "星际导航", "P2245", "提高+/省选-", "https://www.luogu.com.cn/problem/P2245",
    [P("给定 n ≤ 10<sup>5</sup> 个星球、m ≤ 3×10<sup>5</sup> 条无向航道（各有危险度 w），以及 q ≤ 10<sup>5</sup> 次询问：求从星球 x 到星球 y 的所有路径中，路径上「最大边权」的最小值；若两星球不连通，输出 <code>impossible</code>。")],
    sample="输入：\n4 4\n1 2 3\n2 3 5\n3 4 2\n1 4 4\n2\n1 3\n2 4\n\n输出：\n4\n4",
    hint=["任意两点路径上最大边权的最小值，就是最小生成树上路径的最大边权，也恰好等于<b>升序 Kruskal 重构树</b>上两点的 LCA 点权！",
          "原图可能不连通，建出来的是重构森林：先用并查集判 <code>find(x) != find(y)</code> 输出 <code>impossible</code>，连通再用树剖 LCA 查 <code>val[lca(x, y)]</code>。"],
    idea=["按边权升序建 Kruskal 重构树，树中任意两原图点 x、y 的最近公共祖先（LCA）正是 Kruskal 合并它们所在连通块的那条关键边，其点权 <code>val[LCA(x, y)]</code> 即为路径最大边权的最小值。",
          "由于原图可能不连通，对所有根节点（<code>find_set(i) == i</code>）分别跑树剖 LCA 的 <code>dfs1</code> 和 <code>dfs2</code>，预处理 O(n) 且空间仅需一维数组（2N 规模）。",
          "回答询问时，先判 <code>find_set(x) != find_set(y)</code> 输出 <code>impossible</code>；否则直接输出 <code>val[lca(x, y)]</code>。总时间 O(m log m + q log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
const int V = 2 * N;

struct Edge { int u, v, w; };
int dsu[V], val[V];
vector<int> tr[V];
int fa[V], dep[V], sz[V], son[V], top[V];

int find_set(int x) { return dsu[x] == x ? x : dsu[x] = find_set(dsu[x]); }

void dfs1(int u, int p) {
    fa[u] = p;
    dep[u] = dep[p] + 1;
    sz[u] = 1;
    for (int v : tr[u]) {
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void dfs2(int u, int tp) {
    top[u] = tp;
    if (!son[u]) return;
    dfs2(son[u], tp);
    for (int v : tr[u])
        if (v != son[u]) dfs2(v, v);
}

int lca(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<Edge> edges(m);
    for (int i = 0; i < m; ++i) cin >> edges[i].u >> edges[i].v >> edges[i].w;
    sort(edges.begin(), edges.end(), [](const Edge& a, const Edge& b) {
        return a.w < b.w;
    });
    int tot = n;
    for (int i = 1; i <= 2 * n; ++i) dsu[i] = i;
    for (const auto& e : edges) {
        int ru = find_set(e.u), rv = find_set(e.v);
        if (ru != rv) {
            ++tot;
            val[tot] = e.w;
            dsu[ru] = dsu[rv] = tot;
            tr[tot].push_back(ru);
            tr[tot].push_back(rv);
        }
    }
    for (int i = 1; i <= tot; ++i) {
        if (find_set(i) == i) {
            dfs1(i, 0);
            dfs2(i, i);
        }
    }
    int q;
    cin >> q;
    while (q--) {
        int x, y;
        cin >> x >> y;
        if (find_set(x) != find_set(y)) cout << "impossible\n";
        else cout << val[lca(x, y)] << '\n';
    }
    return 0;
}''',
    explain=[("find_set(i) == i", "遍历重构森林中每个连通块的根节点分别做树剖预处理"),
             ("val[lca(x, y)]", "树剖 LCA 与 Kruskal 重构树联手，省去了整个倍增二维数组")],
    pitfalls=["切勿忘记判不连通输出 impossible，否则不同连通块的两个点调 lca 会跳到 0 输出错误值。",
              "若询问 x == y，原图点 val[x] 初始为 0，符合题意。"],
)

CH2 = CH(
    "Peaks", "P4197", "省选/NOI-", "https://www.luogu.com.cn/problem/P4197",
    [P("给定 n ≤ 10<sup>5</sup> 座山峰（各有高度 h<sub>i</sub> ≤ 10<sup>9</sup>）和 m ≤ 5×10<sup>5</sup> 条无向路径（各有困难度 w<sub>i</sub> ≤ 10<sup>9</sup>）。回答 q ≤ 5×10<sup>5</sup> 次询问 (v, x, k)：从山峰 v 出发只经过困难度 ≤ x 的路径能到达的山峰中，高度第 k 大的值是多少（不足 k 座输出 −1）。")],
    sample="输入：\n5 4 3\n1 2 3 4 5\n1 2 1\n2 3 2\n3 4 3\n4 5 4\n1 2 2\n1 2 4\n3 3 1\n\n输出：\n2\n-1\n4",
    hint=["用升序 Kruskal 重构树把「从 v 出发只走困难度 ≤ x 可达的山峰集合」转化为某祖先 u 的整棵子树里的全部叶子。",
          "DFS 序把该子树的叶子集合拍平成连续区间 <code>[in[u], out[u]]</code>，问题瞬间化为静态区间第 k 大（用可持久化权值线段树/主席树求解，详见第 107 节，此处给出完整自包含实现）。"],
    idea=["第一步：把所有山峰高度离散化到 <code>1..U</code>；按困难度升序建出 Kruskal 重构树（注意处理不连通森林，数组开 2N）。",
          "第二步：在重构树上 DFS，仅当访问到叶子（1..n）时令 <code>++timer</code> 并把该山峰离散化后的高度插入可持久化权值线段树（主席树）；内部虚点记录子树覆盖的叶子编号区间 <code>[in[u], out[u]]</code>，同时预处理倍增表 <code>fa[u][k]</code>。",
          "第三步：对每次询问 (v, x, k)，从 v 倍增上跳到最高满足 <code>val[anc] ≤ x</code> 的祖先 u。可达山峰总数 <code>cnt = out[u] − in[u] + 1</code>：若 <code>cnt &lt; k</code> 输出 −1，否则在主席树区间 <code>[in[u], out[u]]</code> 上查第 k 大（优先走右子树）还原原高度即可。总时间 O(m log m + (n + q) log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
const int V = 2 * N;
const int LOG = 18;

struct Edge { int u, v, w; };
int n, m, q, U, tot, timer_cnt;
int h[N], dsu[V], val[V], fa[V][LOG], in_id[V], out_id[V];
vector<int> tr[V], vals;

// 可持久化权值线段树（主席树，详见第 107 节）
int rt[N], lc[N * 22], rc[N * 22], sum[N * 22], seg_cnt;

int find_set(int x) { return dsu[x] == x ? x : dsu[x] = find_set(dsu[x]); }

int update(int prev, int l, int r, int pos) {
    int cur = ++seg_cnt;
    lc[cur] = lc[prev];
    rc[cur] = rc[prev];
    sum[cur] = sum[prev] + 1;
    if (l == r) return cur;
    int mid = (l + r) >> 1;
    if (pos <= mid) lc[cur] = update(lc[prev], l, mid, pos);
    else rc[cur] = update(rc[prev], mid + 1, r, pos);
    return cur;
}

int kth_largest(int u, int v, int l, int r, int k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    int rcnt = sum[rc[v]] - sum[rc[u]];
    if (k <= rcnt) return kth_largest(rc[u], rc[v], mid + 1, r, k);
    return kth_largest(lc[u], lc[v], l, mid, k - rcnt);
}

void dfs(int u, int p) {
    fa[u][0] = p;
    for (int k = 1; k < LOG; ++k)
        fa[u][k] = fa[fa[u][k - 1]][k - 1];
    if (u <= n) {
        in_id[u] = out_id[u] = ++timer_cnt;
        int rk = (int)(lower_bound(vals.begin(), vals.end(), h[u]) - vals.begin()) + 1;
        rt[timer_cnt] = update(rt[timer_cnt - 1], 1, U, rk);
        return;
    }
    in_id[u] = timer_cnt + 1;
    for (int v : tr[u]) dfs(v, u);
    out_id[u] = timer_cnt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> q;
    vals.reserve(n);
    for (int i = 1; i <= n; ++i) {
        cin >> h[i];
        vals.push_back(h[i]);
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    U = (int)vals.size();

    vector<Edge> edges(m);
    for (int i = 0; i < m; ++i) cin >> edges[i].u >> edges[i].v >> edges[i].w;
    sort(edges.begin(), edges.end(), [](const Edge& a, const Edge& b) {
        return a.w < b.w;
    });
    tot = n;
    for (int i = 1; i <= 2 * n; ++i) dsu[i] = i;
    for (const auto& e : edges) {
        int ru = find_set(e.u), rv = find_set(e.v);
        if (ru != rv) {
            ++tot;
            val[tot] = e.w;
            dsu[ru] = dsu[rv] = tot;
            tr[tot].push_back(ru);
            tr[tot].push_back(rv);
        }
    }
    for (int i = 1; i <= tot; ++i)
        if (find_set(i) == i) dfs(i, 0);

    while (q--) {
        int v, x, k;
        cin >> v >> x >> k;
        for (int j = LOG - 1; j >= 0; --j)
            if (fa[v][j] && val[fa[v][j]] <= x) v = fa[v][j];
        int cnt = out_id[v] - in_id[v] + 1;
        if (cnt < k) cout << -1 << '\n';
        else cout << vals[kth_largest(rt[in_id[v] - 1], rt[out_id[v]], 1, U, k) - 1] << '\n';
    }
    return 0;
}''',
    explain=[("仅叶子 u <= n 推进 timer_cnt", "只把原图山峰放入主席树序列，避免把无高度的虚点混入区间计数"),
             ("kth_largest 先判右子树 rcnt", "直接求第 k 大，无需再换算第 (cnt - k + 1) 小，语义更直白")],
    pitfalls=["忘记给不连通森林的所有根都跑 DFS，会导致部分山峰的 in_id / fa 保持 0。",
              "主席树节点池大小至少开 N * 20（n = 10^5 时 22*N 约 2.2×10^6 个节点），开太小会越界 RE。"],
)

LESSONS = [LESSON(
    75, "LCA 进阶与 Kruskal 重构树",
    "掌握 O(n) 空间高速树剖 LCA、离线 Tarjan LCA，以及用 Kruskal 重构树将限权连通块转化为树上子树的省选核心套路。",
    75, ["Tarjan LCA", "树剖 LCA", "Kruskal 重构树"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 最近公共祖先 / Kruskal 重构树", "NOI 2018《归程》官方题解"],
)]
