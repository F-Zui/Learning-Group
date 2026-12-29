# -*- coding: utf-8 -*-
"""第 66 节 · 倍增 Floyd、无向图最小环与 k 短路"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "最短路算法并不局限于“求两点间最小距离”。把 Floyd 的阶段性不变量拆开，可以 O(n&sup3;) 求出无向图最小环；把 Floyd 的松弛改写成 <code>(min, +)</code> 广义矩阵乘法，就能在 O(n&sup3; log K) 内解决“恰好走 K 步”的超长步数最短路；把反向图最短路当作估价函数喂给优先队列，就能系统地枚举前 k 短路径。"
    "本节将这三类高频进阶模型一次打通，并讲清 A* k 短路与可持久化左偏树 k 短路的选型分界。"
))
SEC.append(Q(
    "Floyd 不只是三重循环：它的外层 k 是“允许经过的最大点编号”，它的合并式是满足结合律的 (min, +) 矩阵乘，而反图 Dijkstra 则是 A* k 短路最完美的零误差估价函数。"
))

# ================================================================ 主题 1：无向图最小环
SEC.append(INTRO(
    "无向图最小环：借用 Floyd 外层循环的阶段不变量",
    what=[P(
        "无向正权图的最小环定义为包含<b>至少 3 个顶点</b>且边权和最小的简单环。"
        "在 Floyd 外层循环刚要处理中转点 <code>k</code> 之前，<code>d[i][j]</code> 保存的恰好是“只经过集合 {1, ..., k-1} 的 i 到 j 最短路”；此时任选两个编号小于 k 的不同点 i, j，把原图边 <code>g[i][k]</code>、<code>g[k][j]</code> 与 <code>d[i][j]</code> 首尾相接，就闭合出一个以 k 为最大编号点的简单环。"
    )],
    can=[L([
        "<b>求无向正权图最小环权值与方案</b>：时间 O(n&sup3;)，空间 O(n&sup2;)，适合 n &le; 300；配合 <code>pos[i][j]</code> 记录松弛中转点即可递归还原环上点序；",
        "<b>顺手处理重边与孤立点</b>：邻接矩阵 <code>g[i][j]</code> 读入时取较小边权，不连通对保持 <code>INF</code> 自动跳过。",
    ])],
    frame=[
        C(r'''// Floyd 无向图最小环核心骨架
for (int k = 1; k <= n; ++k) {
    // 1. 先闭合以 k 为最大编号点的环（d[i][j] 尚未包含 k）
    for (int i = 1; i < k; ++i)
        for (int j = i + 1; j < k; ++j)
            ans = min(ans, d[i][j] + g[i][k] + g[k][j]);
    // 2. 再用 k 松弛所有点对最短路
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j)
            d[i][j] = min(d[i][j], d[i][k] + d[k][j]);
}''', "无向图最小环骨架"),
        T(["数组", "含义与防溢出要点"], [
            ["g[i][j]", "原图直接边权（保持不被松弛修改），无边设 INF，重边取 min"],
            ["d[i][j]", "当前只允许经过 1..k-1 的最短路矩阵，初值等于 g[i][j]"],
            ["INF 选取", "需要计算 d[i][j] + g[i][k] + g[k][j] 三个量相加，long long 取 1e15 或 int 取 1e8 防溢出"],
        ]),
        DIAG("flow", cap="Floyd 无向图枚举最大编号点 k 闭合最小环流程", items=[
            "初始化 g[i][j] = d[i][j] = 原图边权（重边取 min，无边设 INF）",
            {"c": "for k = 1..n", "t": "按编号从小到大枚举环上最大编号点 k"},
            {"c": "ans = min(ans, d[i][j] + g[i][k] + g[k][j])", "t": "枚举 1 <= i < j < k，闭合环 i - k - j ~> i"},
            {"c": "d[i][j] = min(d[i][j], d[i][k] + d[k][j])", "t": "把 k 加入允许中转集合，为下一轮做好准备"},
            {"q": "ans == INF？", "yes": "图无环，输出 No solution.", "no": "输出最小环权值 ans"},
        ]),
    ],
    cover="覆盖：无向图最小环 / Floyd 阶段不变量",
    think=[
        ("为什么统计经过 k 的环必须写在 Floyd 第 k 轮松弛之前，而不能写在松弛之后？",
         "结论：如果写在松弛之后，d[i][j] 里可能已经经过了点 k，再拼上 g[i][k] + g[k][j] 会把点 k 重复走两次，退化成非简单环甚至来回踩同一条边。理由：只有松弛前 d[i][j] 严格限制在 {1..k-1} 内，才保证路径 i ~> j 与点 k 完全不相交，拼接后必然是合法简单环（至少含 i, j, k 三点）。常见错路：图省事把统计语句塞进松弛循环里导致答案偏小。"),
    ],
))

SEC.append(DERIVE(
    "无向图最小环的完备性推导：为什么不重不漏且必然是简单环",
    [P("问题：只枚举 <code>1 &le; i &lt; j &lt; k</code> 会不会漏掉某个最小环？<code>d[i][j]</code> 对应的路径会不会经过重复边？")],
    [("① 唯一最大点拆解保证不漏",
      [P("任意包含至少 3 个顶点的简单环 C，其顶点集合必存在唯一的最大编号点 k。在环 C 上与 k 直接相邻的两个点设为 i、j，因为 C 是简单环所以 i &ne; j 且 i, j &lt; k，不妨令 i &lt; j。环 C 去掉边 (i, k) 和 (k, j) 后，剩下的恰是一条只经过 {1..k-1} 的 i 到 j 路径，其长度 &ge; 此时的 <code>d[i][j]</code>。")],
      [P("验证：环 1-4-2-3-1 的最大点是 4，相邻两点是 1 和 2；枚举到 k=4、i=1、j=2 时，d[1][2] 已经包含 1-3-2，闭合 1-4-2-3-1 精确得到该环权值。")]),
     ("② 为什么不必担心 d[i][j] 与边 (i,k)、(k,j) 冲突",
      [P("因为正权图中任意最短路必然是简单路径，且此时 <code>d[i][j]</code> 内部不包含点 k，所以 i &leadsto; j 这段路径既不经过 k，也不会经过任何以 k 为端点的边。因此 <code>d[i][j] + g[i][k] + g[k][j]</code> 对应的必然是一个经过至少 3 个不同点（i, j, k）的合法简单环。")],
      [P("验证：若图是一棵树 1-2-3（边权 5, 5），k=3 时 i=1, j=2，但 g[1][3] = INF，三项和 &ge; INF 不会把 2-3-2 误判为环。")])],
    [P("结论：按 k = 1..n 先闭合 <code>1 &le; i &lt; j &lt; k</code> 再松弛的 Floyd 最小环，严格覆盖全部长度 &ge; 3 的简单环，时间 O(n&sup3;)。")],
    cover="覆盖：最大点唯一性 / 简单环正确性证明",
    think=[
        ("如果无向图里允许两点之间有两条不同重边构成“二元环”，上述 Floyd 最小环能统计到这种二元环吗？",
         "结论：不能，因为上述算法强制要求 i &lt; j &lt; k，环上至少有三个不同顶点，且邻接矩阵 g[i][j] 在读入重边时只保留了最小权那一条。理由：若题目把两条重边也算作合法环，需在读入每条边 (u, v, w) 时额外记录最小边权和次小边权，用“最小 + 次小”单独更新答案；而在 P6175 等标准无向图最小环题中明确要求至少 3 个点，故直接对重边取 min 即可。常见错路：重边覆盖时不取 min 导致直接用后读入的较大边覆盖掉了较小边。"),
    ],
))

SEC.append(WALK(
    "无向图最小环落地：标准 O(n^3) 模板",
    [P('例题 · 无向图的最小环问题 · <a href="https://www.luogu.com.cn/problem/P6175" target="_blank" rel="noopener">洛谷 P6175</a> <span class="badge diff">提高+/省选-</span> —— 给定 n &le; 100 点、m &le; 5000 边的无向正权图（边权 &le; 10&sup5;，可能有重边），求至少含 3 个顶点的最小环权值，无环输出 <code>No solution.</code>。')],
    [("① 矩阵初始化与重边取 min",
      [C(r'''const long long INF = 1e15;
vector<vector<long long>> g(n + 1, vector<long long>(n + 1, INF));
for (int i = 1; i <= n; ++i) g[i][i] = 0;
for (int i = 0; i < m; ++i) {
    int u, v; long long w;
    cin >> u >> v >> w;
    g[u][v] = g[v][u] = min(g[u][v], w);
}
auto d = g;''', "读入与初始化")],
      [P("用 <code>long long</code> 并设 <code>INF = 1e15</code>，三个 <code>INF</code> 相加为 <code>3e15 &lt; 9e18</code> 绝不溢出；无向边两侧同步取 <code>min</code> 防止重边覆盖。")]),
     ("② 先统计环再松弛的完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    const long long INF = 1e15;
    vector<vector<long long>> g(n + 1, vector<long long>(n + 1, INF));
    for (int i = 1; i <= n; ++i) g[i][i] = 0;
    for (int i = 0; i < m; ++i) {
        int u, v; long long w;
        cin >> u >> v >> w;
        g[u][v] = g[v][u] = min(g[u][v], w);
    }
    auto d = g;
    long long ans = INF;
    for (int k = 1; k <= n; ++k) {
        for (int i = 1; i < k; ++i)
            for (int j = i + 1; j < k; ++j)
                ans = min(ans, d[i][j] + g[i][k] + g[k][j]);
        for (int i = 1; i <= n; ++i)
            for (int j = 1; j <= n; ++j)
                d[i][j] = min(d[i][j], d[i][k] + d[k][j]);
    }
    if (ans == INF) cout << "No solution.\n";
    else cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(n&sup3;) &le; 10&sup6;，空间 O(n&sup2;)，注意无解输出句末有英文句点 <code>No solution.</code>。")])],
    [P("竞赛用法：n &le; 300 的无向图最小环首选 Floyd；若是有向图最小环，则无需此技巧，直接 Floyd 跑完取 <code>min(d[i][i])</code>（初始 <code>d[i][i] = INF</code>）或枚举起点跑 Dijkstra。")],
    cover="覆盖：洛谷 P6175 / 无向图最小环",
    tags=["模型：无向图最小环", "O(n^3)", "坑：三项 INF 相加溢出"],
))

# ================================================================ 主题 2：倍增 Floyd 与 (min, +) 矩阵快速幂
SEC.append(INTRO(
    "倍增 Floyd 与 (min, +) 广义矩阵快速幂：恰好 K 步最短路",
    what=[P(
        "若定义两矩阵的 <code>(min, +)</code> 广义乘法为 <code>(A &otimes; B)[i][j] = min_k (A[i][k] + B[k][j])</code>，则邻接矩阵 G 自乘一次得到恰好经过 2 条边的最短路，自乘 K 次 <code>G^K</code> 的 (i, j) 项就是从 i 到 j <b>恰好经过 K 条边</b>的最短路。"
        "由于该运算满足结合律，利用二进制倍增（快速幂）只需 O(n&sup3; log K) 即可跨越 K &le; 10&sup9; 的步数限制。"
    )],
    can=[L([
        "<b>恰好 K 步最短路</b>：时间 O(V&sup3; log K)，若点数大但边数少（如 T &le; 100），先离散化活跃顶点至 V &le; 2T；",
        "<b>2<sup>k</sup> 步倍增可达 / 最短路预处理</b>：递推 <code>f[t] = f[t - 1] &otimes; f[t - 1]</code>，用于“一次能走 2<sup>k</sup> 步”（如挑战 1 跑路）或定长路径倍增查询。",
    ])],
    frame=[
        C(r'''// (min, +) 广义矩阵乘法核心骨架
Mat mul(const Mat &A, const Mat &B, int V) {
    Mat C(V, vector<long long>(V, INF));
    for (int i = 0; i < V; ++i)
        for (int k = 0; k < V; ++k) if (A[i][k] < INF)
            for (int j = 0; j < V; ++j)
                C[i][j] = min(C[i][j], A[i][k] + B[k][j]);
    return C;
}''', "(min, +) 矩阵乘法"),
        DIAG("matrix", cap="(min, +) 矩阵乘法：G(1步) 自乘得 G^2(恰好2步)，如 (1->3) = min(1->2->3: 2+3=5)",
             head_row=["1", "2", "3"], head_col=["1", "2", "3"],
             rows=[["4", "∞", "5"], ["∞", "4", "∞"], ["5", "∞", "6"]],
             hl=[(0, 2), (2, 0)],
             note="原无向边 (1,2)=2, (2,3)=3：G^2[1][1]=2+2=4（往返2步），G^2[1][3]=2+3=5"),
    ],
    cover="覆盖：(min, +) 矩阵乘 / 倍增 Floyd / 离散化",
    think=[
        ("(min, +) 广义矩阵快速幂里的“单位矩阵 I”应该怎么初始化？为什么不能和普通加法一样全填 0？",
         "结论：单位矩阵 I 必须是对角线 I[i][i] = 0、非对角线 I[i][j] = INF（+无穷），绝不能全填 0。理由：单位矩阵必须满足 I ⊗ A = A；在 (min, +) 半环中，min 的幺元是 +∞（任何数与 +∞ 取 min 不变），+ 的幺元是 0（任何数加 0 不变），所以只有对角线为 0、其余为 +∞ 才能让 min_k(I[i][k] + A[k][j]) 唯一剩下 k=i 时的 0 + A[i][j] = A[i][j]。常见错路：照搬普通矩阵快速幂写成非对角线 0、对角线 1 导致答案彻底错乱。"),
    ],
))

SEC.append(DERIVE(
    "(min, +) 广义矩阵快速幂的正确性：结合律与离散化压缩",
    [P("问题：为什么能用快速幂把 K - 1 次顺序乘法折成 O(log K) 次？原图点编号到 1000 时直接开 1000 &times; 1000 矩阵会超时怎么办？")],
    [("① 分配律推出结合律",
      [P("因为实数加法对取最小值满足分配律 <code>a + min(b, c) = min(a + b, a + c)</code>，所以 <code>((A &otimes; B) &otimes; C)[i][j] = min_p min_q (A[i][q] + B[q][p] + C[p][j]) = (A &otimes; (B &otimes; C))[i][j]</code>。满足结合律就允许将 K 拆成二进制位，用 <code>G^(2^t)</code> 拼出 <code>G^K</code>。")],
      [P("验证：恰好 5 步 = G^4 &otimes; G^1，其中 G^2 = G &otimes; G，G^4 = G^2 &otimes; G^2，仅需 3 次矩阵乘代替 4 次，K = 10&sup6; 时只需约 20 次矩阵乘。")]),
     ("② 稀疏端点离散化与快速幂初值",
      [P("若总边数只有 T &le; 100，图中真正连着边的活跃顶点至多 <code>V &le; 2T &le; 200</code> 个，其余孤立点绝不可能在路径上，先把出现过的点编号映射到 <code>0 .. V - 1</code>，单次乘法立即从 10&sup9; 降到 200&sup3; = 8 &times; 10&sup6;。另外循环顺序写成 <code>i-k-j</code> 并加 <code>if (A[i][k] == INF) continue;</code> 可提升缓存命中率并避免加法溢出。")],
      [P("验证：K = 1 时，res 初始化为单位矩阵 I（对角 0 其余 INF），乘一次 G 得 G，G[S][E] 恰为 1 步直连最短边。")])],
    [P("结论：<code>(min, +)</code> 半环矩阵满足结合律，配合顶点离散化与 <code>i-k-j</code> 循环剪枝，可在 O(V&sup3; log K) 内精确求出恰好 K 步最短路。")],
    cover="覆盖：结合律证明 / 端点离散化优化",
))

SEC.append(WALK(
    "用法 · (min, +) 矩阵快速幂落地：恰好经过 N 条边的最短路",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2886" target="_blank" rel="noopener">洛谷 P2886 [USACO07NOV] Cow Relays G</a> <span class="badge diff">提高+/省选-</span> —— （英文原题简明题意）给定 T &le; 100 条无向正权边（端点编号 1 ~ 1000，边权 &le; 1000），求从起点 S 到终点 E <b>恰好经过 N 条边</b>（N &le; 10&sup6;，允许重复经过点与边）的最短路长度。')],
    [("① 端点离散化与邻接矩阵初始化",
      [C(r'''map<int, int> id;
auto get_id = [&](int x) {
    if (!id.count(x)) id[x] = (int)id.size();
    return id[x];
};
// 读入所有边并映射端点，注意基矩阵 G 对角线也要初始化为 INF（不能原地不走凑步数！）''', "端点离散化")],
      [P("必须严格区分：<b>基矩阵 G 的对角线必须是 INF</b>（除非原图有自环），否则相当于允许 0 权自环，把“恰好 N 步”错算成“至多 N 步”；只有结果初值单位矩阵 <code>res</code> 对角线为 0。")]),
     ("② 广义矩阵快速幂完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long INF = 1e18;
using Mat = vector<vector<long long>>;

Mat mul(const Mat &A, const Mat &B, int V) {
    Mat C(V, vector<long long>(V, INF));
    for (int i = 0; i < V; ++i)
        for (int k = 0; k < V; ++k) if (A[i][k] < INF)
            for (int j = 0; j < V; ++j) if (B[k][j] < INF)
                C[i][j] = min(C[i][j], A[i][k] + B[k][j]);
    return C;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int N, T, S, E;
    cin >> N >> T >> S >> E;
    vector<tuple<int, int, int>> edges(T);
    map<int, int> mp;
    auto gid = [&](int x) {
        auto it = mp.find(x);
        if (it != mp.end()) return it->second;
        int idx = (int)mp.size();
        mp[x] = idx;
        return idx;
    };
    for (int i = 0; i < T; ++i) {
        int w, u, v;
        cin >> w >> u >> v;
        edges[i] = {w, gid(u), gid(v)};
    }
    int V = (int)mp.size();
    Mat G(V, vector<long long>(V, INF));
    for (auto [w, u, v] : edges)
        G[u][v] = G[v][u] = min(G[u][v], (long long)w);

    Mat res(V, vector<long long>(V, INF));
    for (int i = 0; i < V; ++i) res[i][i] = 0;
    Mat base = G;
    for (int p = N; p > 0; p >>= 1) {
        if (p & 1) res = mul(res, base, V);
        if (p > 1) base = mul(base, base, V);
    }
    cout << res[gid(S)][gid(E)] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("V &le; 200，log<sub>2</sub>(10&sup6;) &approx; 20，总计算量远小于 1.6 &times; 10&sup8; 次加法比较，轻松通过。")])],
    [P("竞赛用法：若题目改成“至多经过 N 条边”，只需给基矩阵 G 的对角线填 0（加 0 权自环）；若问“恰好 N 步”，基矩阵对角线必须留 INF。")],
    cover="覆盖：倍增 Floyd / 洛谷 P2886",
    tags=["模型：(min,+) 矩阵快速幂", "O(V^3 log N)", "坑：基矩阵对角线留 INF"],
))

# ================================================================ 主题 3：k 短路
SEC.append(INTRO(
    "k 短路问题：反图 Dijkstra 估价 A* 与可持久化左偏树选型",
    what=[P(
        "给定有向正权图与起终点 S、T，按路径总长度非降序求出第 k 短路径（允许重复经过点与边）。"
        "最直观的算法是 <b>A* 搜索</b>：先在反图上以 T 为源跑一遍 Dijkstra 算出每个点到 T 的精确最短路 <code>h[u]</code>，再在原图上用小根堆按估价 <code>f(u) = g(u) + h[u]</code> 扩展，第 k 次从堆顶弹出 T 时的 <code>g</code> 即为第 k 短路。"
    )],
    can=[L([
        "<b>A* 启发式搜索</b>：代码短（约 30 行）、随机图极快，适合一般竞赛 k 较小或无刻意卡常数据；最坏复杂度 O(nk log(nk))；",
        "<b>Eppstein 可持久化左偏树（第 108 节进阶）</b>：先建反图最短路树，把每条非树边的偏离代价 &delta;(e) = w + h[v] - h[u] 组织成可持久化左偏树，稳定 O((n + m) log m + k log k) 无视一切卡 A* 数据。",
    ])],
    frame=[
        C(r'''// A* k 短路核心骨架（先反图 Dijkstra 算 h[]）
pq.push({h[S], 0, S}); // (f = g + h, g, u)
while (!pq.empty()) {
    auto [f, g, u] = pq.top(); pq.pop();
    if (u == T && ++cnt == K) return g;
    if (++vis[u] > K) continue; // 单点最多扩展 K 次
    for (auto [v, w] : adj[u])
        if (h[v] < INF) pq.push({g + w + h[v], g + w, v});
}''', "A* k 短路骨架"),
        DIAG("compare", cap="A* k 短路 vs 可持久化左偏树 k 短路",
             left=("A*（反图 Dijkstra 估价）", [
                 "实现简单，仅需 Dijkstra + 优先队列",
                 "随机图速度很快，适合教学与多数中等题",
                 "最坏 O(nk log(nk))，易被长链+极小权环卡爆",
             ]),
             right=("可持久化左偏树（第 108 节）", [
                 "沿最短路树按偏离值 delta 合并堆",
                 "严格 O((n+m) log m + k log k)",
                 "模板题卡 A* 加强数据必选正解",
             ])),
    ],
    cover="覆盖：A* k 短路 / 可持久化左偏树对比",
    think=[
        ("用 A* 求 k 短路时，为什么第 k 次从优先队列堆顶弹出终点 T，就一定严格等于第 k 短路，不会有更短的路还没被搜到？",
         "结论：因为估价函数 h[u] 是反图到 T 的精确最短路，满足一致性与可采纳性，保证堆顶 f 值单调不降。理由：对于任何一条尚未弹出、实际总长为 L 的完整路径 S ~&gt; T，它当前必有一个前缀节点 u 留在堆中，该前缀的估价 f(u) = g(u) + h[u] &le; L（因为 h[u] 是 u 到 T 的最短可能后缀）；而终点 T 处 h[T] = 0，故 f(T) 等于完整路径长。既然小根堆先弹出了 f(T)，说明堆里所有未展开路径都有 L &ge; f(u) &ge; f(T)，不可能存在比它更短的未弹出路径。常见错路：在终点 T 刚被 push 进堆时就计数，导致还没按全局 f 排序就提前结束。"),
    ],
))

SEC.append(DERIVE(
    "A* k 短路的关键边界：为何单点至多扩展 k 次与为何会被构造数据卡死",
    [P("问题：为什么某个点 u 被弹出超过 k 次后就可以直接剪枝跳过？遇到“总能量上限 E”求最多路径数时又该怎么剪枝？")],
    [("① 单点弹出次数上限剪枝",
      [P("如果从 S 到 u 已经找到了 k 条前缀路径，任何第 k+1 条经过 u 的路径都必然可以替换为这 k 条前缀之一接上同一后缀 u &leadsto; T，因此至少已有 k 条经过 u 且更短（或等长）的完整路径存在，第 k+1 次弹出 u 绝无可能贡献前 k 短路。")],
      [P("验证：若 k=3，点 u 第 4 次出堆时，前 3 次出堆分别接上 u 到 T 的最短路就已给出 3 条更优解，直接 <code>continue</code> 不会漏答案。")]),
     ("② 退化构造与能量上限剪枝",
      [P("在长链 1 &rarr; 2 &rarr; ... &rarr; n 上每个点挂一个极小权自环时，前 k 短路全靠绕自环产生，路径每次都必须经过整条链，导致链上每个点都被弹出 k 次，堆操作量退化到 O(nk log(nk))。在求“路径总长和 &le; E 的最大条数”时，可利用当前剩余能量 <code>rem</code> 与最短路 <code>h[1]</code> 估算剩余最多还能走 <code>floor(rem / h[1])</code> 条，若 <code>f &gt; rem</code> 则直接停止扩展。")],
      [P("验证：只要堆顶 <code>f &gt; rem</code>，后续所有路径长度均 &ge; f &gt; rem，再无一条路径能塞进剩余能量，可直接 <code>break</code>。")])],
    [P("结论：A* 求 k 短路依靠反图精确估价保证出队顺序单调正确，配合 <code>vis[u] &gt; K</code> 与 <code>f &gt; rem</code> 剪枝可在常规数据下飞速出解；遇到专门卡 A* 的省选强数据则切换第 108 节可持久化左偏树。")],
    cover="覆盖：A* 剪枝正确性 / 最坏退化分析",
))

SEC.append(WALK(
    "用法 · A* k 短路落地：固定总能量下的最多到达路径数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2483" target="_blank" rel="noopener">洛谷 P2483 [SDOI2010] 魔法猪学院</a> <span class="badge diff">省选/NOI-</span> —— 给定 n &le; 5000 点、m &le; 2 &times; 10&sup5; 边的有向正实数权图与总能量 E &le; 10&sup7;，每次从 1 走到 n（到达 n 立即停止）消耗路径权和，求最多能走多少条不同路径。')],
    [("① 反图 Dijkstra 求精确估价 h[u]",
      [C(r'''// 反向图从 n 出发跑 Dijkstra，计算每个点到 n 的最短耗能 h[u]
vector<double> h(n + 1, 1e18);
priority_queue<pair<double, int>, vector<pair<double, int>>, greater<>> dq;
h[n] = 0.0; dq.push({0.0, n});
while (!dq.empty()) {
    auto [d, u] = dq.top(); dq.pop();
    if (d > h[u] + 1e-12) continue;
    for (auto [v, w] : radj[u])
        if (d + w < h[v]) { h[v] = d + w; dq.push({h[v], v}); }
}''', "反图精确估价")],
      [P("注意浮点数比较加极小容差 <code>1e-12</code>；同时题目规定一到达 n 就停止，因此正图上从 n 出发的边可以全部忽略，不加入 <code>adj[n]</code>。")]),
     ("② A* 能量上限剪枝与完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Node {
    double f, g;
    int u;
    bool operator>(const Node &o) const { return f > o.f; }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    double E;
    cin >> n >> m >> E;
    vector<vector<pair<int, double>>> adj(n + 1), radj(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v; double w;
        cin >> u >> v >> w;
        if (u == n) continue; // 到达终点 n 即停止，不再从 n 继续出发
        adj[u].push_back({v, w});
        radj[v].push_back({u, w});
    }

    const double INF = 1e18;
    vector<double> h(n + 1, INF);
    priority_queue<pair<double, int>, vector<pair<double, int>>, greater<>> dq;
    h[n] = 0.0; dq.push({0.0, n});
    while (!dq.empty()) {
        auto [d, u] = dq.top(); dq.pop();
        if (d > h[u] + 1e-12) continue;
        for (auto [v, w] : radj[u]) {
            if (d + w < h[v]) {
                h[v] = d + w;
                dq.push({h[v], v});
            }
        }
    }

    if (h[1] > E + 1e-9) { cout << 0 << '\n'; return 0; }
    int max_paths = (int)(E / h[1]) + 1;
    vector<int> vis(n + 1, 0);
    priority_queue<Node, vector<Node>, greater<Node>> pq;
    pq.push({h[1], 0.0, 1});

    int ans = 0;
    double rem = E;
    while (!pq.empty()) {
        auto [f, g, u] = pq.top();
        pq.pop();
        if (f > rem + 1e-9) break;
        if (u == n) {
            rem -= g;
            ++ans;
            continue;
        }
        if (++vis[u] > max_paths) continue;
        for (auto [v, w] : adj[u]) {
            if (h[v] < INF && g + w + h[v] <= rem + 1e-9) {
                pq.push({g + w + h[v], g + w, v});
            }
        }
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("该 A* 实现简洁直观且通过全部常规测试点；注：洛谷 P2483 额外加入了 1 个专门卡 A* 的环链 hack 点，AC 100 分需在第 108 节学完可持久化左偏树后升级为 O((n+m) log m + k log k) 正解。")])],
    [P("竞赛用法：求 k 短路先看图结构与 k 上限——k &le; 10&sup3; 或非刻意卡 A* 题直接写 30 行反图 Dijkstra + A*；若专门卡 k 短路（k 可达 10&sup5; 且存在零/极小权环），立刻上可持久化左偏树。")],
    cover="覆盖：A* k 短路 / 洛谷 P2483",
    tags=["模型：A* k 短路", "反图 Dijkstra 估价", "坑：终点出边与 hack 数据"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（无向图最小环三项 INF 溢出）：</b><code>d[i][j] + g[i][k] + g[k][j]</code> 会把三个 <code>INF</code> 加在一起，若用 <code>int</code> 的 <code>0x3f3f3f3f</code> 约 10&sup9;，三倍直接爆 <code>int</code> 变负数导致答案错成负无穷！",
    "<b>错 2（恰好 K 步把基矩阵对角线填 0）：</b>在 <code>(min, +)</code> 矩阵快速幂中，单位矩阵 <code>res</code> 对角线为 0，但原图基矩阵 <code>G</code> 对角线必须为 <code>INF</code>（无自环时），填 0 会允许原地踏步从而错算成“至多 K 步”。",
    "<b>错 3（A* 在入堆时统计终点）：</b>A* 只有在终点 T 从小根堆<b>弹出</b>时才能确定它是当前最短未输出路径；入堆时顺序未定，提前计数必错。",
    "<b>错 4（S == T 时的 k 短路特判）：</b>若题目不允许 0 条边的空路径，而起点等于终点时第一次弹出 T 是 0 边空路，记得把目标 k 加 1。",
]))

SEC.append(REPRO(
    "独立默写无向图最小环与 <code>(min, +)</code> 矩阵快速幂，分别与“枚举删除每条边跑 Dijkstra 求最小环”和“朴素分层 DP 求恰好 K 步最短路”对拍 300 组。",
    "构造一张 4 个点的图（含一条长度 5 的最短路和一条长度 7 的次短路），手动模拟 A* 优先队列每一步的进出堆状态，验证为什么第 2 次弹出 T 必为 7。",
))

M = MATH("数学补给：热带半环 (min, +) 与最短路树的偏离代价", [
    P("集合 R &cup; {+&infin;} 配上运算 &oplus; = min 与 &otimes; = + 构成代数中的<b>热带半环（Tropical Semiring）</b>：min 满足交换律、结合律且幺元为 +&infin;；+ 满足结合律、幺元为 0 且对 min 满足左右分配律。因此凡是依赖矩阵乘法结合律的算法（快速幂、线段树维护动态 DP 等，见第 132 节），都可以无缝迁移到 (min, +) 矩阵上。"),
    P("在可持久化左偏树求 k 短路中，每条非最短路树边 e = (u, v, w) 的偏离值 &delta;(e) = w + h[v] - h[u] &ge; 0——注意这个表达式与第 64 节 Johnson 势能重赋权公式完全一致！每多走一条非树边，路径就精确多付出 &delta;(e) 的额外代价。"),
])

CHECK = [
    "能不看代码写出 Floyd 无向图最小环，并讲清为何必须“先闭合 i &lt; j &lt; k 再做第 k 轮松弛”。",
    "能准确区分 (min, +) 快速幂中单位矩阵与基矩阵对角线的初始化差异，并能离散化端点求恰好 K 步最短路。",
    "能手写反图 Dijkstra + A* 求 k 短路，并说清它与可持久化左偏树的时间复杂度分界。",
]

CH1 = CH(
    "跑路", "P1613", "普及+/提高", "https://www.luogu.com.cn/problem/P1613",
    [P("给定 n &le; 50 个点、m &le; 10&sup4; 条边的有向图（每条边长 1）。空间跑路器每秒可以沿任意一条长度为 2<sup>k</sup>（k &ge; 0，可重复经过点与边）的路径瞬间到达终点，求从 1 号点到 n 号点最少需要多少秒。")],
    sample="输入：\n4 4\n1 1\n1 2\n2 3\n3 4\n\n输出：\n1",
    hint=[
        "设 bool reach[t][i][j] 表示从 i 到 j 是否存在一条恰好长 2^t 的路径，这和倍增 Floyd 有什么关系？",
        "预处理完所有 2^t 可达点对后，凡是 1 秒可达的点对直接在新图里连权为 1 的边即可。",
    ],
    idea=[
        "倍增 Floyd 预处理布尔可达性：初始每条有向边 (u, v) 置 reach[0][u][v] = true；",
        "枚举 t = 1..63，若存在中转点 k 使得 reach[t-1][i][k] &amp;&amp; reach[t-1][k][j]，则置 reach[t][i][j] = true，并在新最短路矩阵 d[i][j] 置 1；",
        "最后在 d 矩阵上跑一次 Floyd 求 d[1][n]，总时间 O(64 n^3) 约 8 &times; 10&sup6;，空间 O(64 n^2)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

bool reach[65][55][55];
int d[55][55];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    const int INF = 1e9;
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j)
            d[i][j] = (i == j ? 0 : INF);

    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        reach[0][u][v] = true;
        d[u][v] = 1;
    }

    for (int t = 1; t <= 64; ++t) {
        for (int k = 1; k <= n; ++k)
            for (int i = 1; i <= n; ++i) if (reach[t - 1][i][k])
                for (int j = 1; j <= n; ++j)
                    if (reach[t - 1][k][j]) {
                        reach[t][i][j] = true;
                        d[i][j] = 1;
                    }
    }

    for (int k = 1; k <= n; ++k)
        for (int i = 1; i <= n; ++i)
            for (int j = 1; j <= n; ++j)
                d[i][j] = min(d[i][j], d[i][k] + d[k][j]);

    cout << d[1][n] << '\n';
    return 0;
}''',
    explain=[
        ("if (reach[t - 1][i][k]) ... if (reach[t - 1][k][j])", "两条长 2^(t-1) 的路径首尾拼接构成长 2^t 的路径，对应布尔矩阵乘法"),
        ("d[i][j] = 1;", "只要任意 t 使 i 到 j 有长 2^t 路径，即可 1 秒直达，在新图中边权记为 1"),
    ],
    pitfalls=[
        "路径可能反复绕小环拼出高达 2^64 的长度（见样例自环 1&rarr;1 拼出长 4 路径 1&rarr;1&rarr;2&rarr;3&rarr;4），倍增层数应开到 64。",
        "不要把最后求秒数的图和原图混在一起，d[i][j] 存的是“秒数”而不是“边数”。",
    ],
)

CH2 = CH(
    "[USACO06NOV] Roadblocks G", "P2865", "提高+/省选-", "https://www.luogu.com.cn/problem/P2865",
    [P("（英文原题简明题意）给定 N &le; 5000 点、R &le; 10&sup5; 边的无向正权图，求从 1 号点到 N 号点的<b>严格次短路</b>长度（允许重复经过同一条边或同一个点，但总长度必须严格大于最短路长度）。")],
    sample="输入：\n4 4\n1 2 100\n2 4 200\n2 3 250\n3 4 100\n\n输出：\n450",
    hint=[
        "这相当于 k = 2 的严格 k 短路，但比通用 A* 更稳的做法是在 Dijkstra 里为每个点同时维护 d1[u]（最短）与 d2[u]（严格次短）。",
        "当用候选值 nd 更新点 v 时，分两种情况：nd &lt; d1[v]（原 d1 顺位降级成 d2），以及 d1[v] &lt; nd &lt; d2[v]（直接更新 d2）。",
    ],
    idea=[
        "为每个点维护最短路 d1[u] 与严格次短路 d2[u]，初值全为 INF，设 d1[1] = 0 入小根堆。",
        "每次弹出堆顶 (d, u)，若 d &gt; d2[u] 直接跳过（因为比次短路还长的状态不可能更新出更优的最短或次短路）。",
        "枚举邻边 (v, w)，令 nd = d + w：若 nd &lt; d1[v]，先 swap(d1[v], nd) 并把新 d1[v] 入堆，再继续用原 d1（现在的 nd）尝试更新 d2[v]；只要 d1[v] &lt; nd &lt; d2[v]，更新 d2[v] = nd 并入堆。总时间严格 O((N + R) log N)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, r;
    cin >> n >> r;
    vector<vector<pair<int, int>>> adj(n + 1);
    for (int i = 0; i < r; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
        adj[v].push_back({u, w});
    }

    const int INF = 1e9;
    vector<int> d1(n + 1, INF), d2(n + 1, INF);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> pq;
    d1[1] = 0;
    pq.push({0, 1});

    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > d2[u]) continue;
        for (auto [v, w] : adj[u]) {
            int nd = d + w;
            if (nd < d1[v]) {
                swap(d1[v], nd);
                pq.push({d1[v], v});
            }
            if (nd > d1[v] && nd < d2[v]) {
                d2[v] = nd;
                pq.push({d2[v], v});
            }
        }
    }
    cout << d2[n] << '\n';
    return 0;
}''',
    explain=[
        ("if (d > d2[u]) continue;", "只要当前弹出值不超过次短路，就有可能松弛出邻点的最短或次短路，不能写成 d &gt; d1[u]"),
        ("if (nd < d1[v]) { swap(d1[v], nd); ... } if (nd > d1[v] && nd < d2[v])", "用 swap 巧妙把被挤下来的旧 d1[v] 自动流转去竞争 d2[v]，且严格大于 d1[v] 保证了严格次短"),
    ],
    pitfalls=[
        "写成 d != d1[u] 剪枝会直接丢弃所有次短路状态导致输出 INF。",
        "题目要求“严格次短”，第二条判断必须写 nd &gt; d1[v] &amp;&amp; nd &lt; d2[v] 排除与最短路等长的路径。",
    ],
)

LESSONS = [LESSON(
    66, "倍增 Floyd、无向图最小环与 k 短路",
    "掌握 Floyd 无向图最小环、(min, +) 广义矩阵快速幂与倍增可达，以及反图 Dijkstra + A* k 短路与严格次短路。",
    80, ["倍增Floyd", "最小环", "k短路", "A*"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 最短路 / k 短路 / 最小环", "《算法竞赛进阶指南》最短路应用与广义矩阵乘法"],
)]
