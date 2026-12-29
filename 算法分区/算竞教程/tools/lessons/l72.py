# -*- coding: utf-8 -*-
"""第 72 节 · 生成树进阶：Prim、最大生成树与（严格）次小生成树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("第 62 节用 Kruskal 与并查集解决了稀疏无向图的最小生成树（MST）与瓶颈路问题。当题目变成<b>边数高达 n<sup>2</sup> 的稠密/完全图</b>、要求<b>边权和最大的生成树/森林</b>，或进一步要求<b>总权值严格大于最小生成树的次优方案</b>时，仅靠按边排序的 Kruskal 就会遇到内存与建模瓶颈。本节依次展开三个递进主题：按点扩张的 Prim 算法、最大生成树及其 k 边变体、以及基于树上倍增的（严格）次小生成树。"))
SEC.append(Q("稀疏图按边贪心用 Kruskal，稠密完全图按点扩张用 O(n<sup>2</sup>) 不存边 Prim；要求严格次小生成树，只需在 MST 上枚举每条非树边，用倍增查路径上的「最大」与「严格次大」边权做单边替换。"))

# ================================================================ 主题 1：Prim 算法
SEC.append(INTRO(
    "Prim 算法：按点集向外扩张的最小生成树",
    what=[P("<b>Prim 算法</b>从任意一个起点出发，维护当前已纳入生成树的点集 S，以及每个未纳入点 v 到点集 S 的最短连边权值 <code>dis[v]</code>。每一轮从未纳入点中选出 <code>dis[u]</code> 最小的点 u 并入 S，把 <code>dis[u]</code> 累加进答案，再用 u 的出边更新其余未纳入点的 <code>dis</code>。重复 n 轮后，若每个点都成功并入，则得到整张图的一棵最小生成树。")],
    can=[L([
        "<b>朴素版 Prim</b>：每轮 O(n) 扫一遍未访问点找最小值并松弛邻点，总时间 <b>O(n<sup>2</sup>)</b>、空间仅需 <b>O(n)</b>（隐式完全图甚至无需存边），专门克制 n ≤ 5000、m ≈ n<sup>2</sup> 的稠密图；",
        "<b>堆优化 Prim</b>：用小根堆取最小 <code>dis[u]</code>，时间 <b>O((n + m) log n)</b>，稀疏图下渐近复杂度与 Kruskal 同阶，但代码略长且常数稍大，竞赛中稀疏图通常优先 Kruskal，稠密图优先朴素 Prim；",
        "<b>不连通判定</b>：若某轮找不到 <code>dis[u] &lt; INF</code> 的未访问点，说明图不连通，不存在生成树。"
    ])],
    frame=[C(r'''// 朴素 O(n^2) Prim 核心骨架（边权通过 w(u, v) 即时读取或计算）
fill(dis + 1, dis + n + 1, INF);
dis[1] = 0;
long long ans = 0;
for (int i = 1; i <= n; ++i) {
    int u = -1;
    for (int v = 1; v <= n; ++v)
        if (!vis[v] && (u == -1 || dis[v] < dis[u])) u = v;
    if (u == -1 || dis[u] >= INF) { /* 图不连通 */ break; }
    vis[u] = true;
    ans += dis[u];
    for (int v = 1; v <= n; ++v)
        if (!vis[v]) dis[v] = min(dis[v], w(u, v));
}''', "朴素 Prim 最小骨架"),
           T(["关键数组 / 变量", "含义与维护要点"], [
               ["vis[v]", "标记点 v 是否已并入当前生成树点集 S，初始全 false"],
               ["dis[v]", "未访问点 v 连向点集 S 的最小边权，初值 INF，起点 dis[1] = 0"],
               ["w(u, v)", "邻接矩阵 g[u][v] 或坐标即时计算函数，隐式完全图下省去 O(n²) 内存"],
               ["ans", "已选入生成树的边权总和，边权较大时务必用 long long 或 double"],
           ]),
           DIAG("compare", cap="稠密图 O(n²) Prim vs 稀疏图 Kruskal 选型对比",
                left=("朴素 Prim（稠密图首选）", [
                    "时间 O(n²)，与边数 m 无关",
                    "完全图边权可现算，空间仅 O(n)",
                    "n = 5000 时约 2.5×10⁷ 次比较，轻松通过",
                    "无需并查集，代码不足 15 行"
                ]),
                right=("Kruskal（稀疏图首选）", [
                    "时间 O(m log m)，受边数主导",
                    "必须存下全部 m 条边再排序",
                    "n = 5000 的完全图有 1.25×10⁷ 条边，易 MLE/TLE",
                    "天然适合按边权排序的各类变体与重构树"
                ]))],
    cover="覆盖：Prim 定义 / 复杂度 / 稠密图选型对比",
    think=[
        ("Prim 算法与 Dijkstra 算法的结构高度相似，它们最核心的区别落在哪一行松弛代码上？",
         "结论：区别在松弛公式，Prim 写 dis[v] = min(dis[v], w(u, v))，Dijkstra 写 dis[v] = min(dis[v], dis[u] + w(u, v))。理由：Prim 的 dis[v] 表示点 v 到已选点集 S 的单条最小连边，与之前累计路径无关；Dijkstra 的 dis[v] 表示起点到 v 的路径总和，必须加上 dis[u]。常见错路：手写 Prim 时顺手把 dis[u] 加进去，结果算出的既不是最短路也不是最小生成树；此外 Prim 对负边权完全正确，而 Dijkstra 在负边权下会失效。"),
    ],
))

SEC.append(DERIVE(
    "Prim 为什么每轮只看点集 S 的最短出边就一定最优",
    [P("问题：Kruskal 是在全局所有边里挑最轻的，而 Prim 每轮只看「一端在 S、另一端在 V\\S」的割边，会不会因为视角太窄而漏掉更优的全局连接方式？")],
    [("① 切分性质（Cut Property）保证贪心安全",
      [P("把顶点划分为已选集合 S 与未选集合 V\\S，设连接 S 与 V\\S 的所有边中权值最小的一条为 e = (u, v)。任取一棵不包含 e 的最小生成树 T，把 e 加入 T 会形成唯一环 C。由于 u ∈ S 且 v ∉ S，环 C 上除 e 外必定至少还有另一条横跨 S 与 V\\S 的边 e'。由 e 的最小性可知 w(e) ≤ w(e')，用 e 换掉 e' 得到的新生成树 T' 总权值不增，因此必定存在一棵包含 e 的最小生成树。")],
      [P("验证：4 点完全图边权 (1,2)=4, (1,3)=1, (2,3)=2, (2,4)=5, (3,4)=3, (1,4)=6。从 S={1} 出发：割边最小 (1,3)=1 纳点 3；S={1,3} 割边最小 (3,2)=2 纳点 2；S={1,2,3} 割边最小 (3,4)=3 纳点 4，总权 1+2+3=6，与全局 MST 一致。")]),
     ("② 稠密完全图下的时间与空间拐点",
      [P("若输入给定的是 n × n 距离矩阵或 n 个平面坐标点（构成 n(n−1)/2 条边的完全图），Kruskal 必须先花 O(n<sup>2</sup>) 空间存边、再花 O(n<sup>2</sup> log n) 时间排序；而朴素 Prim 在每一轮只用当前新加入的点 u 去扫描所有未访问点 v 并即时计算 w(u, v)，每对点至多计算一次边权，时间稳定 O(n<sup>2</sup>) 且空间压到 O(n)。")],
      [P("验证：n = 5000 时，完全图边数 m ≈ 1.25×10<sup>7</sup>，一条边占 16 字节就要 200 MB 且排序超 1 秒；朴素 Prim 仅需存坐标与 dis/vis 数组，内存不到 1 MB，运行约 50 ms。")])],
    [P("结论：切分性质保证 Prim 每一步纳入的割边都属于某棵最小生成树；当 m 接近 n<sup>2</sup> 或边权可按点对即时计算时，朴素 O(n<sup>2</sup>) Prim 在时间与空间上全面优于 Kruskal。")],
    cover="覆盖：切分性质证明 / 稠密图复杂度拐点",
))

SEC.append(WALK(
    "稠密图 Prim 落地：邻接矩阵直接求最小生成树",
    [P('例题 · [USACO3.1] 最短网络 Agri-Net · <a href="https://www.luogu.com.cn/problem/P1546" target="_blank" rel="noopener">洛谷 P1546</a> <span class="badge diff">普及/提高-</span> —— 给定 n (3 ≤ n ≤ 100) 个农场两两之间的邻接矩阵距离（权值 ≤ 10<sup>5</sup>），求连通所有农场的最小光纤总长度。')],
    [("① 邻接矩阵上的 O(n²) Prim 选点与松弛",
      [C(r'''fill(dis + 1, dis + n + 1, INF);
dis[1] = 0;
long long ans = 0;
for (int i = 1; i <= n; ++i) {
    int u = -1;
    for (int v = 1; v <= n; ++v)
        if (!vis[v] && (u == -1 || dis[v] < dis[u])) u = v;
    vis[u] = true;
    ans += dis[u];
    for (int v = 1; v <= n; ++v)
        if (!vis[v] && g[u][v] < dis[v]) dis[v] = g[u][v];
}''', "核心选点与松弛")],
      [P("先标记 <code>vis[u] = true</code> 再用 <code>g[u][v]</code> 更新其余未访问点；虽然矩阵对角线 <code>g[u][u] = 0</code>，因为只松弛 <code>!vis[v]</code>，自环不会干扰结果。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 105;
const int INF = 1e9;
int g[N][N], dis[N];
bool vis[N];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j)
            cin >> g[i][j];
    fill(dis + 1, dis + n + 1, INF);
    dis[1] = 0;
    long long ans = 0;
    for (int i = 1; i <= n; ++i) {
        int u = -1;
        for (int v = 1; v <= n; ++v)
            if (!vis[v] && (u == -1 || dis[v] < dis[u])) u = v;
        vis[u] = true;
        ans += dis[u];
        for (int v = 1; v <= n; ++v)
            if (!vis[v] && g[u][v] < dis[v]) dis[v] = g[u][v];
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(n<sup>2</sup>)，空间 O(n<sup>2</sup>)（若边权由坐标现算则降至 O(n)）。样例 4 个点直接输出 28。")])],
    [P("竞赛用法：凡是题目直接给邻接矩阵、或给 n ≤ 5000 个坐标点要求全连通最小代价，立即上朴素 O(n<sup>2</sup>) Prim，切忌把 n<sup>2</sup> 条边全塞进数组跑 Kruskal。")],
    cover="覆盖：洛谷 P1546 / 朴素 O(n²) Prim",
    tags=["模型：稠密图 Prim", "O(n²)", "坑：切勿加 dis[u]"],
))

# ================================================================ 主题 2：最大生成树与 k 边森林
SEC.append(INTRO(
    "最大生成树与受限边数最大生成森林",
    what=[P("将最小生成树的目标从「边权和最小」改为「边权和最大」，即得<b>最大生成树</b>。若允许图不连通，只要求选出至多 k 条边、不含环且总权值最大，则构成<b>k 边最大生成森林</b>。两者都属于拟阵（图拟阵）上的最大权独立集问题，直接按边权降序贪心即可保证全局最优。")],
    can=[L([
        "<b>求最大生成树</b>：将边按权值从大到小排序后运行 Kruskal（或将全部边权取相反数后跑标准 MST），时间 <b>O(m log m)</b>；",
        "<b>求最大瓶颈路</b>：无向图中两点间所有路径上「最小边权的最大值」一定落在最大生成树路径上（如货车运输、归程等经典题）；",
        "<b>至多 k 条边无环最大权和</b>：按权降序枚举边，若两端未连通且边权为正（题目若允许负权则跳过负边）就合并，累计选够 k 条立即停止。"
    ])],
    frame=[C(r'''// 按边权降序跑 Kruskal，最多选 k 条无环边
sort(edges.begin(), edges.end(), [](const Edge& a, const Edge& b) {
    return a.w > b.w;
});
long long ans = 0;
int cnt = 0;
for (auto& e : edges) {
    if (find(e.u) != find(e.v)) {
        unite(e.u, e.v);
        ans += e.w;
        if (++cnt == k) break;
    }
}''', "最大生成树 / k 边森林骨架"),
           T(["变体目标", "排序方向", "提前终止条件与注意点"], [
               ["最大生成树", "w 降序", "选满 n - 1 条边；若不足 n - 1 条则原图不连通"],
               ["至多 k 条无环最大权和", "w 降序", "选满 k 条边或遇到负权边即停（若题面允许负边权）"],
               ["恰好连成 c 个连通块", "w 升/降序", "初始 n 块，每成功合并减 1，合并 n - c 条边即停"],
           ])],
    cover="覆盖：最大生成树 / k 边生成森林",
    think=[
        ("把所有边权取相反数跑最小生成树，和把边权直接降序排跑 Kruskal，在求「至多 k 条边无环最大权和」时结果是否一致？",
         "结论：当选满固定条数 k 且边权全正时一致，但遇到非正权边或只要求「至多 k 条」时必须额外判断边权符号。理由：取相反数后原正边变负边、原负边变正边，若不判断直接跑完 n-1 条边会把原负边也选进来拉低答案。常见错路：只把比较函数从 < 改成 >，却忘了在「至多选 k 条」场景下过滤掉 w <= 0 的边。"),
    ],
))

SEC.append(WALK(
    "用法 · 最大生成树落地：至多选 k 条边构成无环最大权和",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2121" target="_blank" rel="noopener">洛谷 P2121 拆地毯</a> <span class="badge diff">普及/提高-</span> —— n ≤ 10<sup>5</sup> 个点、m ≤ 10<sup>5</sup> 条正权无向边，选出不超过 k 条边且不构成任何环，最大化所选边权之和。')],
    [("① 边权降序排序与并查集计满 k 条截断",
      [C(r'''sort(e + 1, e + m + 1, [](const Edge& a, const Edge& b) {
    return a.w > b.w;
});
long long ans = 0;
int picked = 0;
for (int i = 1; i <= m && picked < k; ++i) {
    int ru = find(e[i].u), rv = find(e[i].v);
    if (ru != rv) {
        fa[ru] = rv;
        ans += e[i].w;
        ++picked;
    }
}''', "降序 Kruskal 选前 k 条安全边")],
      [P("无环等价于每条新选边必须连接两个不同连通块；由于所有边权为正，降序枚举并查集判连通，选满 k 条或扫完所有边即得最大无环权和。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Edge { int u, v, w; };
const int N = 100005;
int fa[N];
Edge e[N];

int find(int x) { return fa[x] == x ? x : fa[x] = find(fa[x]); }

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, k;
    cin >> n >> m >> k;
    for (int i = 1; i <= n; ++i) fa[i] = i;
    for (int i = 1; i <= m; ++i) cin >> e[i].u >> e[i].v >> e[i].w;
    sort(e + 1, e + m + 1, [](const Edge& a, const Edge& b) {
        return a.w > b.w;
    });
    long long ans = 0;
    int picked = 0;
    for (int i = 1; i <= m && picked < k; ++i) {
        int ru = find(e[i].u), rv = find(e[i].v);
        if (ru != rv) {
            fa[ru] = rv;
            ans += e[i].w;
            ++picked;
        }
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(m log m + m α(n))，空间 O(n + m)。若 k = 0 或图边数不足，循环条件 <code>picked &lt; k</code> 自动安全退出。")])],
    [P("竞赛用法：见到「不能成环 / 任意两点至多一条路 / 保留最多 k 条边使权和最大」，直接转化为最大生成森林，按权降序 Kruskal 并在 <code>picked == k</code> 处截断。")],
    cover="覆盖：最大生成树 / 洛谷 P2121",
    tags=["模型：最大生成森林", "O(m log m)", "坑：k 截断与 long long"],
))

# ================================================================ 主题 3：（严格）次小生成树
SEC.append(INTRO(
    "（严格）次小生成树：树上倍增维护最大与严格次大边权",
    what=[P("在连通无向带权图 G 中，设最小生成树的总权值为 W<sub>0</sub>。<b>非严格次小生成树</b>是所有边集不同于该 MST 的生成树中权和最小者（权和 ≥ W<sub>0</sub>）；<b>严格次小生成树</b>要求总权值<b>严格大于</b> W<sub>0</sub>（权和 &gt; W<sub>0</sub>）且在此前提下最小。两者都可以先求一棵 MST，再枚举每条未入选的非树边 (u, v, w)，将其加入 MST 形成唯一环，并删去环上原本属于 MST 的一条边。")],
    can=[L([
        "<b>非严格次小生成树</b>：对每条非树边 (u, v, w)，查询 MST 上 u 到 v 路径的最大边权 <code>mx1</code>，用 <code>W0 + w - mx1</code> 更新答案；",
        "<b>严格次小生成树</b>：若 <code>w &gt; mx1</code> 则替换 <code>mx1</code>；若 <code>w == mx1</code> 则替换路径上的<b>严格次大边权</b> <code>mx2</code>（要求 <code>mx2 &lt; mx1</code> 且存在），用 <code>W0 + w - mx2</code> 更新答案；",
        "<b>时间复杂度</b>：Kruskal 建树 O(m log m)，倍增预处理 O(n log n)，枚举 m − n + 1 条非树边查询 O(m log n)，总时间 <b>O((n + m) log n)</b>。"
    ])],
    frame=[C(r'''// 合并两段路径的 (最大值, 严格次大值)，不存在时记为 -1
struct Info { long long m1 = -1, m2 = -1; };

Info merge_info(const Info& a, const Info& b) {
    Info r;
    long long vals[4] = {a.m1, a.m2, b.m1, b.m2};
    for (long long x : vals) {
        if (x > r.m1) { r.m2 = r.m1; r.m1 = x; }
        else if (x < r.m1 && x > r.m2) { r.m2 = x; }
    }
    return r;
}''', "双极值合并骨架"),
           T(["数组 / 结构", "含义与初值"], [
               ["fa[u][k]", "点 u 向上跳 2^k 步到达的祖先（第 94 节倍增 LCA 基础）"],
               ["up[u][k]", "Info{m1, m2}：u 到 fa[u][k] 这段路径上的最大与严格次大边权，初值 {-1, -1}"],
               ["in_mst[i]", "标记第 i 条边是否已被 Kruskal 选入 MST"],
               ["ans", "所有合法单边替换后的最小新树权和，初值 INF = 4e18"],
           ]),
           DIAG("mtree", cap="MST 树干加非树边 (4,5)=8 形成环 4-2-1-3-5-4，替换路径最大/严格次大边权",
                root={"t": "1 (根)", "kids": [
                    {"t": "2", "e": "w=6", "kids": [
                        {"t": "4 [非树边连5,w=8]", "e": "w=8"}
                    ]},
                    {"t": "3", "e": "w=5", "kids": [
                        {"t": "5 [环上mx1=8,mx2=6]", "e": "w=4"}
                    ]},
                ]},
                note="非树边 (4,5) 权 8 恰好等于路径最大值 mx1=8：非严格次小可删 (2,4)=8（增量为 0），严格次小必须改删严格次大边 (1,2)=6（增量为 8-6=2）。")],
    cover="覆盖：次小/严格次小概念 / 倍增双极值框架",
    think=[
        ("倍增维护路径次大边权时，为什么必须是「严格次大」（m2 < m1），而不是允许相等的「第二大」（m2 <= m1）？",
         "结论：若允许 m2 == m1，当路径上有多条权值都等于 w 的最大边时，m2 仍然等于 w，导致漏掉真正严格小于 w 的最大可替换边。理由：严格次小要求替换后增量 w - del > 0，即 del 必须严格小于 w；当 w == m1 时，我们唯一需要的是路径上严格小于 m1 的最大边权。常见错路：合并四元组时把 else if (x < r.m1 && x > r.m2) 错写成 else if (x > r.m2)，一旦路径出现两条相等的最大边，m2 就会被覆盖成 m1，直接 WA。"),
    ],
))

SEC.append(DERIVE(
    "严格次小生成树的单边替换定理与倍增合并正确性",
    [P("问题：两棵生成树之间可能相差很多条边，为什么只需要尝试把 MST 的「恰好 1 条边」换成 1 条非树边，就一定能找到严格次小生成树？")],
    [("① 单边替换定理（反证 / 逐步调整）",
      [P("设 T<sub>0</sub> 为 Kruskal 求出的最小生成树，T<sup>*</sup> 为一棵严格次小生成树（W(T<sup>*</sup>) &gt; W(T<sub>0</sub>)），且在所有严格次小生成树中，T<sup>*</sup> 与 T<sub>0</sub> 的公共边数最多。假设它们相差至少 2 条边：任取一条属于 T<sup>*</sup> 但不属于 T<sub>0</sub> 的边 e = (u, v)，把 e 加入 T<sub>0</sub> 形成环 C。环 C 上必有某条边 f 属于 T<sub>0</sub> 但不属于 T<sup>*</sup>（否则 T<sup>*</sup> 包含整个环 C）。由 MST 环性质必有 w(e) ≥ w(f)。")],
      [P("验证：若 w(e) &gt; w(f)，令 T' = T<sub>0</sub> ∪ {e} \\ {f}，则 W(T<sub>0</sub>) &lt; W(T') ≤ W(T<sup>*</sup>)（因把 T<sup>*</sup> 其余差边逐一调整向 T<sub>0</sub> 权值只减不增），且 T' 与 T<sub>0</sub> 只差 1 条边，矛盾！若所有此类 (e, f) 都满足 w(e) == w(f)，则把 T<sup>*</sup> 里的 f 换成 e 权值不变，最终会变成 T<sub>0</sub>，与 W(T<sup>*</sup>) &gt; W(T<sub>0</sub>) 矛盾。因此必存在与 T<sub>0</sub> 仅差 1 条边的严格次小生成树。")]),
     ("② 枚举非树边 (u, v, w) 的严格增权判定",
      [P("将非树边 (u, v, w) 加入 T<sub>0</sub>，形成的唯一环恰由该边与 T<sub>0</sub> 上 u 到 v 的树路径组成。因 T<sub>0</sub> 是 MST，路径上任意树边权值都 ≤ w。设路径最大边权为 m<sub>1</sub>、严格次大边权为 m<sub>2</sub>：若 w &gt; m<sub>1</sub>，删去权为 m<sub>1</sub> 的边可使增量 w − m<sub>1</sub> &gt; 0 最小；若 w == m<sub>1</sub>，删去 m<sub>1</sub> 增量为 0（不严格），必须退而删去严格次大边 m<sub>2</sub>（前提 m<sub>2</sub> ≠ −1），增量为 w − m<sub>2</sub> &gt; 0。")],
      [P("验证：边权可能为 0，因此「不存在严格次大边」的哨兵值必须设为 <code>-1</code>（或 <code>-INF</code>），绝对不能设为 0，否则无法区分「真有 0 权边」和「不存在次大边」。")])],
    [P("结论：枚举全部非树边，用树上倍增在 O(log n) 内查出路径的 (m<sub>1</sub>, m<sub>2</sub>) 并取最小合法增量，即可在 O((n + m) log n) 内精确求出严格次小生成树。")],
    cover="覆盖：单边替换证明 / 哨兵值与严格增权判定",
    think=[
        ("如果输入图中存在自环 (u, u, w) 或重边，枚举非树边做替换时算法会出错吗？如何处理？",
         "结论：重边不需要特判，天然正确；但自环必须显式跳过，否则可能产生错误查询。理由：对重边，权值较小者若进入 MST，较大者作为非树边查询 u 到 v 路径（就是那条树边），m1 等于树边权、m2 = -1，若重边权更大会合法更新答案，若相等则因 m2 == -1 被安全忽略；而自环 (u, u) 两端点相同，路径为空，若不跳过且把 m1 初始化为 -1 会误以为 w > m1 而拿 w - (-1) 更新答案。常见错路：只判了 !in_mst[i] 却忘了加 if (e[i].u == e[i].v) continue;。"),
    ],
))

SEC.append(WALK(
    "严格次小生成树落地：Kruskal 建树 + 倍增双极值查询",
    [P('例题 · [BJWC2010] 严格次小生成树 · <a href="https://www.luogu.com.cn/problem/P4180" target="_blank" rel="noopener">洛谷 P4180</a> <span class="badge diff">省选/NOI-</span> —— 给定 n ≤ 10<sup>5</sup> 个点、m ≤ 3×10<sup>5</sup> 条无向边（边权 0 ≤ w ≤ 10<sup>9</sup>，可能有重边与自环，保证存在严格次小生成树），求严格次小生成树的边权之和。')],
    [("① 倍增预处理与路径双极值查询",
      [C(r'''void dfs(int u, int p, long long w) {
    dep[u] = dep[p] + 1;
    fa[u][0] = p;
    up[u][0] = {w, -1};
    for (int k = 1; k < LOG; ++k) {
        fa[u][k] = fa[fa[u][k - 1]][k - 1];
        up[u][k] = merge_info(up[u][k - 1], up[fa[u][k - 1]][k - 1]);
    }
    for (auto [v, ew] : adj[u])
        if (v != p) dfs(v, u, ew);
}

Info query_path(int u, int v) {
    Info res;
    if (dep[u] < dep[v]) swap(u, v);
    for (int k = LOG - 1; k >= 0; --k)
        if (dep[fa[u][k]] >= dep[v]) { res = merge_info(res, up[u][k]); u = fa[u][k]; }
    if (u == v) return res;
    for (int k = LOG - 1; k >= 0; --k)
        if (fa[u][k] != fa[v][k]) {
            res = merge_info(res, up[u][k]);
            res = merge_info(res, up[v][k]);
            u = fa[u][k]; v = fa[v][k];
        }
    res = merge_info(res, up[u][0]);
    res = merge_info(res, up[v][0]);
    return res;
}''', "倍增预处理与路径查询"),
       DIAG("flow", cap="严格次小生成树完整执行流程", items=[
           "按边权升序跑 Kruskal，记录 MST 总权 mst_sum 与树边标记 in_mst[]",
           {"c": "dfs(1, 0, -1);", "t": "在 MST 上预处理 dep[u]、fa[u][k] 与路径双极值 up[u][k]"},
           "遍历每条非树边 (u, v, w)，跳过自环 u == v",
           {"c": "Info q = query_path(u, v);", "t": "O(log n) 查出树路径最大 m1 与严格次大 m2"},
           {"q": "w > q.m1 成立？", "yes": "用 mst_sum + w - q.m1 更新 ans", "no": "若 q.m2 != -1，用 mst_sum + w - q.m2 更新 ans"},
           "输出最小严格次小生成树权和 ans",
       ])],
      [P("根节点调用 <code>dfs(1, 0, -1)</code>，使 <code>up[1][0] = {-1, -1}</code>，且 <code>fa[0][k] = 0</code>、<code>up[0][k] = {-1, -1}</code>，越过根的无效跳跃永远不会污染路径极值。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
const int M = 300005;
const int LOG = 18;
const long long INF = 4e18;

struct Edge { int u, v; long long w; bool used; };
struct Info { long long m1 = -1, m2 = -1; };

Edge edges[M];
int dsu[N], dep[N], fa[N][LOG];
Info up[N][LOG];
vector<pair<int, long long>> adj[N];

int find_set(int x) { return dsu[x] == x ? x : dsu[x] = find_set(dsu[x]); }

Info merge_info(const Info& a, const Info& b) {
    Info r;
    long long vals[4] = {a.m1, a.m2, b.m1, b.m2};
    for (long long x : vals) {
        if (x > r.m1) { r.m2 = r.m1; r.m1 = x; }
        else if (x < r.m1 && x > r.m2) { r.m2 = x; }
    }
    return r;
}

void dfs(int u, int p, long long w) {
    dep[u] = dep[p] + 1;
    fa[u][0] = p;
    up[u][0] = {w, -1};
    for (int k = 1; k < LOG; ++k) {
        fa[u][k] = fa[fa[u][k - 1]][k - 1];
        up[u][k] = merge_info(up[u][k - 1], up[fa[u][k - 1]][k - 1]);
    }
    for (auto [v, ew] : adj[u])
        if (v != p) dfs(v, u, ew);
}

Info query_path(int u, int v) {
    Info res;
    if (dep[u] < dep[v]) swap(u, v);
    for (int k = LOG - 1; k >= 0; --k)
        if (dep[fa[u][k]] >= dep[v]) {
            res = merge_info(res, up[u][k]);
            u = fa[u][k];
        }
    if (u == v) return res;
    for (int k = LOG - 1; k >= 0; --k)
        if (fa[u][k] != fa[v][k]) {
            res = merge_info(res, up[u][k]);
            res = merge_info(res, up[v][k]);
            u = fa[u][k];
            v = fa[v][k];
        }
    res = merge_info(res, up[u][0]);
    res = merge_info(res, up[v][0]);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= n; ++i) dsu[i] = i;
    for (int i = 1; i <= m; ++i) {
        cin >> edges[i].u >> edges[i].v >> edges[i].w;
        edges[i].used = false;
    }
    sort(edges + 1, edges + m + 1, [](const Edge& a, const Edge& b) {
        return a.w < b.w;
    });
    long long mst_sum = 0;
    for (int i = 1; i <= m; ++i) {
        int ru = find_set(edges[i].u), rv = find_set(edges[i].v);
        if (ru != rv) {
            dsu[ru] = rv;
            edges[i].used = true;
            mst_sum += edges[i].w;
            adj[edges[i].u].push_back({edges[i].v, edges[i].w});
            adj[edges[i].v].push_back({edges[i].u, edges[i].w});
        }
    }
    dfs(1, 0, -1);
    long long ans = INF;
    for (int i = 1; i <= m; ++i) {
        if (edges[i].used || edges[i].u == edges[i].v) continue;
        Info q = query_path(edges[i].u, edges[i].v);
        if (edges[i].w > q.m1) {
            if (q.m1 != -1) ans = min(ans, mst_sum + edges[i].w - q.m1);
        } else if (q.m2 != -1) {
            ans = min(ans, mst_sum + edges[i].w - q.m2);
        }
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总时间 O((n + m) log n)，空间 O(n log n + m)。对 n = 10<sup>5</sup>, m = 3×10<sup>5</sup>，<code>up[N][18]</code> 约占 28 MB，运行耗时在 200 ms 以内。")])],
    [P("竞赛用法：严格次小生成树的标准模板。若题目只需非严格次小，去掉 <code>m2</code> 只保留 <code>m1</code> 即可；若 n ≤ 1000 还可退化为对每个点做一遍 DFS 直接 O(n<sup>2</sup>) 预处理任意两点路径最大/次大边权。")],
    cover="覆盖：洛谷 P4180 / 严格次小生成树模板",
    tags=["模型：严格次小生成树", "O((n+m) log n)", "坑：m2 哨兵 -1 与自环"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（Prim 与 Dijkstra 松弛混淆）：</b>Prim 更新邻点是 <code>dis[v] = min(dis[v], w(u, v))</code>，不加 <code>dis[u]</code>；且在无边表完全图场景下不要把所有边存进数组导致 MLE。",
    "<b>错 2（严格次大边权哨兵错设为 0）：</b>洛谷 P4180 允许边权为 0，若把「不存在次大边」初始化为 0，就会与真实 0 权边混淆，必须设为 <code>-1</code>（或 <code>-INF</code>）。",
    "<b>错 3（自环未过滤与合并条件漏严格不等）：</b>枚举非树边时漏掉 <code>u == v</code> 会对空路径返回 <code>m1 = -1</code> 导致误更新；合并双极值时漏写 <code>x &lt; r.m1</code> 会把相同最大值填入 <code>m2</code>。",
    "<b>错 4（总权值溢出 int）：</b>n = 10<sup>5</sup>、单边权 10<sup>9</sup> 时 MST 总权值可达 10<sup>14</sup>，<code>mst_sum</code>、<code>ans</code>、<code>INF</code> 必须全用 <code>long long</code>，且 <code>INF</code> 至少取 <code>4e18</code>。"
]))

SEC.append(REPRO(
    "合上页面，分别默写「不存边 O(n²) Prim」与「Kruskal + 倍增严格次小生成树」两份模板，用随机小图（含重边、自环、0 权边、多条等权边）与枚举所有生成树的暴力程序对拍 500 组。",
    "尝试把双极值合并里的 <code>x &lt; r.m1</code> 删去，观察对拍在几秒内抓出的最小等权边反例。"
))

M = MATH("数学补给：Prim / Kruskal 复杂度边界与倍增内存估算", [
    P("设图有 n 个点、m 条边：朴素 Prim 执行 n 轮，每轮 O(n) 寻最小点与 O(n) 松弛，总操作次数严格为 2n<sup>2</sup>，与 m 无关；Kruskal 排序耗时 O(m log m)，并查集按秩合并 + 路径压缩耗时 O(m α(n))。当 m &gt; n<sup>2</sup> / log n（典型如平面坐标完全图 m = n(n−1)/2）时，朴素 Prim 在时间和空间常数上都显著占优。"),
    P("严格次小生成树中，n = 10<sup>5</sup> 时取 <code>LOG = 18</code>（2<sup>17</sup> = 131072 &gt; 10<sup>5</sup>）：<code>fa[N][18]</code> 占 7.2 MB，<code>up[N][18]</code> 每格两个 <code>long long</code>（16 字节）占 28.8 MB，加上边表与邻接表总内存约 50 MB，远低于常规 128 MB / 256 MB 限制。")
])

CHECK = [
    "能一眼分辨什么时候用朴素 O(n²) Prim（稠密/完全图）而不用 Kruskal，并能不存边写出 Prim。",
    "能快速把「无环最多选 k 条边最大权和」「最大瓶颈路」转化为最大生成树/森林模型。",
    "能口述严格次小生成树的单边替换定理，并一次写对 (m1, m2) 双极值合并与 -1 哨兵边界。",
]

CH1 = CH(
    "公路修建", "P1265", "普及+/提高", "https://www.luogu.com.cn/problem/P1265",
    [P("平面上有 n (n ≤ 5000) 座城市，给出每座城市的整数坐标 (x<sub>i</sub>, y<sub>i</sub>)（|x<sub>i</sub>|, |y<sub>i</sub>| ≤ 10<sup>6</sup>），任意两座城市之间均可修路，长度为欧几里得距离。求使所有城市连通的最短公路总长度，保留 2 位小数。")],
    sample="输入：\n3\n0 0\n0 1\n1 0\n\n输出：\n2.00",
    hint=["n = 5000 的完全图共有约 1.25×10<sup>7</sup> 条边，存边排序会超时且爆内存。",
          "考虑不存边，用朴素 O(n<sup>2</sup>) Prim，每轮选点后再按坐标公式实时算距离平方来松弛。"],
    idea=["若建出全部 n(n−1)/2 条边跑 Kruskal，仅存边就需要约 200 MB 内存且排序会 TLE。",
          "使用朴素 O(n<sup>2</sup>) Prim：<code>dis[v]</code> 存点 v 到已选点集的最小<b>距离平方</b>（或直接存 <code>double</code> 距离），每次选出最小点 u 后只对 <code>u</code> 与未访问点现算欧几里得距离，避免开二维数组。",
          "为了减少 <code>sqrt</code> 调用次数，<code>dis[v]</code> 存 <code>double</code> 距离平方，只在把点 u 纳入点集时累加 <code>sqrt(dis[u])</code>，总时间 O(n<sup>2</sup>)，空间 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 5005;
long long x[N], y[N];
double dis[N];
bool vis[N];

inline double dist2(int i, int j) {
    double dx = (double)(x[i] - x[j]);
    double dy = (double)(y[i] - y[j]);
    return dx * dx + dy * dy;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> x[i] >> y[i];
    for (int i = 1; i <= n; ++i) dis[i] = 1e30;
    dis[1] = 0.0;
    double ans = 0.0;
    for (int i = 1; i <= n; ++i) {
        int u = -1;
        for (int v = 1; v <= n; ++v)
            if (!vis[v] && (u == -1 || dis[v] < dis[u])) u = v;
        vis[u] = true;
        ans += sqrt(dis[u]);
        for (int v = 1; v <= n; ++v) {
            if (!vis[v]) {
                double d = dist2(u, v);
                if (d < dis[v]) dis[v] = d;
            }
        }
    }
    cout << fixed << setprecision(2) << ans << '\n';
    return 0;
}''',
    explain=[("dist2(i, j)", "用 double 算坐标差的平方，既避免 int 溢出（(2×10^6)^2 = 4×10^12），又把 O(n²) 次 sqrt 降为 O(n) 次"),
             ("dis[i] = 1e30", "坐标差平方最大约 8×10^12，初值必须远大于此值")],
    pitfalls=["dx * dx + dy * dy 若用 int 相乘会溢出，必须先转 long long 或 double。",
              "若直接存全部边跑 Kruskal，n = 5000 会因边数 1.25×10^7 触发 MLE/TLE。"],
)

CH2 = CH(
    "[SCOI2012] 滑雪", "P2573", "提高+/省选-", "https://www.luogu.com.cn/problem/P2573",
    [P("给定 n ≤ 10<sup>5</sup> 个景点（各有海拔 h<sub>i</sub> ≤ 10<sup>9</sup>）和 m ≤ 10<sup>6</sup> 条无向雪道（长度 k ≤ 10<sup>9</sup>），只能从海拔高处滑向低处或等高处（h<sub>u</sub> ≥ h<sub>v</sub>），且支持在已到过的景点间免费穿梭（即构成以 1 为根的有向生成树）。求从 1 号点出发最多能到达的景点总数，以及到达这些景点的最短雪道总长度。")],
    sample="输入：\n3 3\n3 2 1\n1 2 5\n1 3 1\n2 3 2\n\n输出：\n3 6",
    hint=["先从 1 号点沿合法方向（h<sub>u</sub> ≥ h<sub>v</sub>）BFS/DFS，标出所有可达点与可达边，第一问答案即刻得出。",
          "思考为什么把可达边按「终点海拔 h<sub>v</sub> 降序、再按边权 w 升序」排序后直接跑无向 Kruskal 就是最优有向生成树？"],
    idea=["第一步：每条无向雪道只按高到低连单向边（等高则连双向边），从 1 号点 BFS 找出所有可达点，计数 <code>reach</code> 即第一问答案，同时收集起点可达的全部有向边。",
          "第二步：按海拔从高到低逐层考虑。因为雪道只能由高到低或同层通行，处理到海拔 H 这一层时，所有海拔严格高于 H 的可达点早已与 1 号点连成同一个连通块；而海拔等于 H 的层内边都是双向的，连入这一层的边来自上方连通块或同层点——把上方连通块缩成超级点，连通海拔 H 这一层的最小代价就是一个标准无向 MST！",
          "因此把全部可达有向边按「终点海拔 <code>h[v]</code> 降序，同海拔按边权 <code>w</code> 升序」排序，直接用并查集跑 Kruskal，累加合并边权即得第二问答案。时间 O(m log m)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct DirEdge { int u, v; long long w; };
const int N = 100005;
long long h[N];
vector<pair<int, long long>> g[N];
bool vis[N];
int fa[N];

int find_set(int x) { return fa[x] == x ? x : fa[x] = find_set(fa[x]); }

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= n; ++i) cin >> h[i];
    for (int i = 1; i <= m; ++i) {
        int u, v;
        long long w;
        cin >> u >> v >> w;
        if (h[u] >= h[v]) g[u].push_back({v, w});
        if (h[v] >= h[u]) g[v].push_back({u, w});
    }
    queue<int> q;
    q.push(1);
    vis[1] = true;
    int reach = 0;
    vector<DirEdge> edges;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        ++reach;
        for (auto [v, w] : g[u]) {
            edges.push_back({u, v, w});
            if (!vis[v]) {
                vis[v] = true;
                q.push(v);
            }
        }
    }
    sort(edges.begin(), edges.end(), [](const DirEdge& a, const DirEdge& b) {
        if (h[a.v] != h[b.v]) return h[a.v] > h[b.v];
        return a.w < b.w;
    });
    for (int i = 1; i <= n; ++i) fa[i] = i;
    long long ans = 0;
    for (const auto& e : edges) {
        int ru = find_set(e.u), rv = find_set(e.v);
        if (ru != rv) {
            fa[ru] = rv;
            ans += e.w;
        }
    }
    cout << reach << ' ' << ans << '\n';
    return 0;
}''',
    explain=[("if (h[u] >= h[v]) g[u].push_back({v, w})", "只保留合法下滑方向，等高点两侧均加入邻接表"),
             ("h[a.v] > h[b.v] 优先于 a.w < b.w", "保证按海拔从高到低逐层做最小生成树，不出现由低指向高的非法反向边")],
    pitfalls=["不可忽略第一步的 BFS 可达性筛选：若把 1 不可达的高海拔点混进 Kruskal，会错误消耗并查集合并并多算边权。",
              "两关键字排序中必须按终点海拔 h[v] 降序，若错写成起点 h[u] 会破坏分层缩点正确性。"],
)

LESSONS = [LESSON(
    72, "生成树进阶：Prim、最大生成树与（严格）次小生成树",
    "掌握稠密完全图 O(n²) Prim、最大生成树/森林变体，以及基于树上倍增双极值的严格次小生成树模板。",
    80, ["Prim", "最大生成树", "严格次小生成树"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 最小生成树 / 次小生成树", "《算法竞赛进阶指南》第 0x62 节最小生成树"],
)]
