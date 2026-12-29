# -*- coding: utf-8 -*-
"""第 130 节 · 最小斯坦纳树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "最小生成树要求把全图所有点连通，而现实和竞赛中更常见的是<b>只需连通指定的 k 个关键点</b>（k 通常不超过 10），"
    "其余非关键点可以按需作为中转站选用，这就是经典的<b>最小斯坦纳树（Minimum Steiner Tree）</b>问题。"
    "本节先拆解边权斯坦纳树的「状压子集拆分 + 同层最短路换根」双阶段框架，"
    "再推进到网格点权斯坦纳树的去重转移与方案路径还原，以及带颜色分组的斯坦纳森林拓展。"
))
SEC.append(Q("最小斯坦纳树把全局联通问题拆成两步：固定当前根做子集树合并，再固定当前关键点集合跑最短路把根挪遍全图。"))

# ================================================================ 主题 1：边权最小斯坦纳树
SEC.append(INTRO(
    "边权最小斯坦纳树：子集状压与最短路的双引擎",
    what=[P(
        "给定无向带权图 G = (V, E) 和关键点集合 K ⊆ V（|K| = k ≤ 10），最小斯坦纳树要求找一棵连通子图"
        "（最优解必为一棵树，因为删去环上任意非负权边不会变差），使其包含全部 k 个关键点且总边权最小。"
        "由于非关键点可选可不选，不能直接对 K 跑最小生成树，需要设 <code>dp[S][u]</code> 表示"
        "「以节点 u 为根、且已连通的关键点集合至少包含 S」的最小子图权值。"
    )],
    can=[L([
        "求解无向非负权图上包含 k 个指定关键点的最小连通子图，时间复杂度 <b>O(n · 3ᵏ + m log m · 2ᵏ)</b>，空间复杂度 <b>O(n · 2ᵏ)</b>；",
        "副产品价值：DP 结束后，对全集 full = (1 &lt;&lt; k) - 1 和任意节点 u，dp[full][u] 直接给出了「连通所有关键点且额外包含 u」的最小代价；",
        "适用边界：关键点数 k 必须较小（通常 k ≤ 10 或 12）；若边权存在负权，同层松弛须改用 SPFA 而不能用 Dijkstra。"
    ])],
    frame=[
        C(r'''// 最小斯坦纳树标准骨架（边权版）
// 初值：dp[S][u] = INF，dp[1 << i][key[i]] = 0
for (int S = 1; S < (1 << k); ++S) {
    // 阶段 1：固定根 u，把 S 拆成非空真子集 T 与 S^T 合并
    for (int u = 1; u <= n; ++u)
        for (int T = (S - 1) & S; T > 0; T = (T - 1) & S)
            if (T < (S ^ T))
                dp[S][u] = min(dp[S][u], dp[T][u] + dp[S ^ T][u]);
    // 阶段 2：固定集合 S，以当前所有有限 dp[S][u] 为多源起点跑 Dijkstra 换根松弛
    dijkstra(S);
}''', "基本框架"),
        T(["核心数组 / 阶段", "含义与复杂度"], [
            ["dp[S][u]", "包含关键点子集 S 且当前以 u 为根的最小边权和，规模 2ᵏ × n"],
            ["子集枚举合并", "枚举 T ⊂ S（对称剪枝 T &lt; S^T），对全图总计 O(n · 3ᵏ / 2)"],
            ["同层 Dijkstra 松弛", "把同一层 S 的所有合法 u 一起入堆松弛边 (u, v, w)，总计 O(2ᵏ · m log n)"],
        ]),
        DIAG("mtree",
             cap="以根 u 拆分斯坦纳树（左：度 ≥ 2 拆成子集 T 与 S^T；右：度 = 1 沿边换根到 v）",
             root={
                 "t": "dp[S][u]",
                 "kids": [
                     {"t": "dp[T][u]", "e": "子集合并", "kids": [{"t": "关键点集 T"}]},
                     {"t": "dp[S^T][u]", "e": "子集合并", "kids": [{"t": "关键点集 S^T"}]},
                     {"t": "dp[S][v]+w", "e": "边(v,u)换根", "kids": [{"t": "单儿子 v"}]},
                 ],
             },
             note="任何以 u 为根的最优斯坦纳树，根 u 的度数要么 ≥ 2（可拆为两棵共享根 u 的子树），要么 = 1（由邻接点 v 接一条边到达）"),
    ],
    cover="覆盖：边权最小斯坦纳树定义 / 双阶段框架 / 结构图",
    think=[
        ("在阶段 1 合并 dp[T][u] + dp[S ^ T][u] 时，如果两棵子树在除 u 之外的其他节点也相交形成了环，会不会导致答案算大或算错？",
         "结论：不会影响最终最优解的正确性。理由：两棵子树相交后取并集仍是包含 S 且含 u 的连通子图，而两棵树边权相加大于等于它们并集的边权（因为非负边被多算了），所以这种带环状态只会得到一个更大的上界；真正的最优树在根 u 处拆分时两支边集不交，必然会被准确枚举到并取最小值覆盖掉带环状态。常见错路：试图在状态里额外记录已用非关键点防止相交，完全没有必要。"),
        ("为什么阶段 2 的多源 Dijkstra 必须放在阶段 1 之后，且按 S 从 1 到 2ᵏ - 1 升序推进？",
         "结论：因为阶段 1 依赖所有严格真子集 T ⊂ S 的最终最优值，而阶段 2 依赖本层 S 在合并后的初始根值。理由：按整数 S 递增时，任何真子集 T 都满足 T < S，此时 dp[T][*] 已完成了自己的两阶段松弛；本层先通过子集并算出所有度数 ≥ 2 的根的代价，再用 Dijkstra 沿边向外扩展所有度数为 1 的换根状态，恰好把环状依赖（相邻点互推）一次性按最短路求解完毕。常见错路：先跑 Dijkstra 再合并子集，导致合并出的新根无法向外传播。"),
    ],
))

SEC.append(DERIVE(
    "最小斯坦纳树的两类转移完备性与复杂度推导",
    [P("问题：同层之间 dp[S][u] 与 dp[S][v] 通过无向边互相依赖（存在转移环），普通按拓扑序的树形 DP 失效，如何保证不重不漏且快速收敛？")],
    [("① 按根节点度数把最优树划分为两类",
      [P("考察以 u 为根、包含关键点集合 S 的任意一棵最优斯坦纳树 τ：若 u 在 τ 中的度数 ≥ 2，可以把连向 u 的子树分为非空两部分，记它们覆盖的关键点集合为 T 与 S \\ T（若某部分不含关键点，删去它总权不增且仍合法，故必非空），于是 w(τ) = dp[T][u] + dp[S ^ T][u]；若 u 在 τ 中的度数 = 1，设其唯一邻居为 v，则删去边 (u, v) 后剩下一棵以 v 为根且仍包含全部 S 的最优树（若 u 自身是 S 中关键点，则 S \\ {u} 已在之前被处理，且 u 也可看作合并 {u} 与 S \\ {u}），故 w(τ) = dp[S][v] + w(u, v)。")],
      [P("验证：取 4 点图 1-2(权2), 2-3(权2), 2-4(权2)，关键点 {1, 3, 4}。S = {1,3,4} 时，节点 2 由 T={1,3}(权4) 与 S^T={4}(权2) 合并得 dp[{1,3,4}][2] = 6，再由边 (2,1) 换根得 dp[{1,3,4}][1] = 8。")]),
     ("② 把同层环状转移规约为三角形不等式（最短路）",
      [P("观察第二类转移 dp[S][v] ≤ dp[S][u] + w(u, v)：它与单源最短路中的松弛不等式完全同构！在阶段 1 结束后，把当前所有 dp[S][u] &lt; INF 的点看作从虚拟超级源点连出一条权值为 dp[S][u] 的有向边到 u，则整张图在这一层的最优换根结果，等价于从超级源点出发的多源最短路，只需一次 Dijkstra 即可无环收敛。")],
      [P("验证：在非负权图中，堆顶弹出的最小 dp[S][u] 不可能再被其他未弹出节点经由非负边变得更小，因此每个点最多松弛出边一次，彻底消除环状等待。")]),
     ("③ 子集枚举的 3ᵏ 上界与对称剪枝",
      [P("固定点 u，枚举所有满足 T ⊂ S ⊆ K 的有序对 (S, T)：对每个关键点，它有 3 种归属——不在 S 中、在 T 中、在 S \\ T 中，因此总枚举次数恰好是 3ᵏ。又因为 (T, S ^ T) 与 (S ^ T, T) 加法对称，加上 <code>if (T &lt; (S ^ T))</code> 即可把常数直接减半。")],
      [P("验证：k = 10 时 3¹⁰ = 59049，折半后不到 3 × 10⁴，乘以 n = 100 仅 3 × 10⁶ 次运算，毫秒级完成。")])],
    [P("结论：将最优树按根度数拆分为「子集和转移」与「多源最短路换根」，既完整覆盖所有树形态又自然化解同层转移环，总复杂度 <b>O(n · 3ᵏ + 2ᵏ · m log n)</b>。")],
    cover="覆盖：两类转移完备性 / 最短路化环 / 3ᵏ 复杂度证明",
))

SEC.append(WALK(
    "边权最小斯坦纳树落地：模板标准实现",
    [P('例题 · 【模板】最小斯坦纳树 · <a href="https://www.luogu.com.cn/problem/P6192" target="_blank" rel="noopener">洛谷 P6192</a> <span class="badge diff">提高+/省选-</span> —— 给定 n 个点、m 条边的无向正权连通图与 k 个关键点（n ≤ 100，m ≤ 500，k ≤ 10，边权 ≤ 10⁶），求包含全部 k 个关键点的连通子图的最小边权和。')],
    [("① 状压子集与同层 Dijkstra 双阶段代码",
      [C(r'''for (int S = 1; S < (1 << k); ++S) {
    // 1. 子集拆分合并（对称剪枝 T < (S ^ T)）
    for (int u = 1; u <= n; ++u) {
        for (int T = (S - 1) & S; T > 0; T = (T - 1) & S) {
            if (T < (S ^ T))
                dp[S][u] = min(dp[S][u], dp[T][u] + dp[S ^ T][u]);
        }
        if (dp[S][u] < INF) pq.push({dp[S][u], u});
    }
    // 2. 同层多源 Dijkstra 换根松弛
    while (!pq.empty()) {
        auto [d, u] = pq.top(); pq.pop();
        if (d != dp[S][u]) continue;
        for (auto [v, w] : g[u]) {
            if (dp[S][v] > d + w) {
                dp[S][v] = d + w;
                pq.push({dp[S][v], v});
            }
        }
    }
}''', "核心双阶段循环"),
       DIAG("flow", cap="P6192 最小斯坦纳树主循环执行流程", items=[
           "读图并初始化 dp[1 << i][key[i]] = 0，其余为 INF",
           "枚举掩码 S = 1 .. (1 << k) - 1",
           {"c": "dp[S][u] = min(dp[S][u], dp[T][u] + dp[S^T][u])",
            "t": "枚举真子集 T（T < S^T）更新每个根 u，将有限值压入小根堆"},
           {"q": "堆非空？",
            "yes": "弹出堆顶 u，若 d == dp[S][u] 则松弛邻边 (u, v, w)",
            "no": "进入下一个掩码 S + 1"},
           "输出 dp[(1 << k) - 1][key[0]]",
       ])],
      [P("把压堆操作直接接在每个 u 的子集循环之后，省去再扫一遍全图；Dijkstra 里用 <code>if (d != dp[S][u]) continue;</code> 跳过过时堆元素，无需额外维护 vis 数组。")]),
     ("② 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long INF = (1LL << 60);

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, k;
    if (!(cin >> n >> m >> k)) return 0;

    vector<vector<pair<int, int>>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }
    vector<int> key(k);
    for (int i = 0; i < k; ++i) cin >> key[i];

    int full = 1 << k;
    vector<vector<long long>> dp(full, vector<long long>(n + 1, INF));
    for (int i = 0; i < k; ++i) dp[1 << i][key[i]] = 0;

    using P = pair<long long, int>;
    priority_queue<P, vector<P>, greater<P>> pq;

    for (int S = 1; S < full; ++S) {
        for (int u = 1; u <= n; ++u) {
            for (int T = (S - 1) & S; T > 0; T = (T - 1) & S) {
                if (T < (S ^ T) && dp[T][u] < INF && dp[S ^ T][u] < INF) {
                    dp[S][u] = min(dp[S][u], dp[T][u] + dp[S ^ T][u]);
                }
            }
            if (dp[S][u] < INF) pq.push({dp[S][u], u});
        }
        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (d != dp[S][u]) continue;
            for (auto [v, w] : g[u]) {
                if (dp[S][v] > d + w) {
                    dp[S][v] = d + w;
                    pq.push({dp[S][v], v});
                }
            }
        }
    }
    cout << dp[full - 1][key[0]] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("当所有关键点连通后，任意一个关键点 key[0] 必定在最优树内，所以 dp[full - 1][key[0]] 就是全局最优值（也可对所有 u 取 min）；用 long long 配合 INF = 1LL << 60 防止加法溢出。")])],
    [P("竞赛用法：见到「连通 k ≤ 10 个指定点、最小边权和」，直接上边权最小斯坦纳树模板。时间 O(n · 3ᵏ + 2ᵏ · m log n)，注意判 dp[T][u] < INF 再相加防止 INF + INF 溢出。")],
    cover="覆盖：洛谷 P6192 / 边权最小斯坦纳树落地",
    tags=["模型：边权斯坦纳树", "O(n·3ᵏ + 2ᵏ·m log n)", "坑：INF 加法溢出"],
    think=[
        ("如果输入里两个关键点编号相同（即关键点集合有重复输入），直接写 dp[1 << i][key[i]] = 0 会不会出问题？",
         "结论：逻辑上依然能得出正确答案，但建议读入后先去重再跑斯坦纳树。理由：若两个位指向同一个节点 p，合并这两个位时 dp[1<<i][p] + dp[1<<j][p] = 0 + 0 = 0，不会引入额外代价，但白白让 k 多了 1，把 3ᵏ 放大 3 倍。常见错路：在点权版里遇到重复关键点却没去重，如果该点点权非零，还会涉及重复减权细节。"),
    ],
))

# ================================================================ 主题 2：点权斯坦纳树与方案还原
SEC.append(INTRO(
    "点权斯坦纳树与方案还原：去重扣点权与前驱回溯",
    what=[P(
        "网格建路或节点布站问题中，代价往往定义在<b>顶点（格子）</b>上而非边上：选中顶点 u 需付出代价 a[u]。"
        "此时状态 <code>dp[S][u]</code> 定义为包含关键点集 S 且含根 u 的连通点集最小点权和（<b>包含 u 自身点权 a[u]</b>）。"
        "此外，若题目要求输出具体选中的点集方案，只需在每次成功更新 dp[S][u] 时记录前驱来源 <code>pre[S][u]</code>，最后递归回溯即可。"
    )],
    can=[L([
        "处理网格四连通点权最小斯坦纳树及方案输出，复杂度同为 <b>O(V · 3ᵏ + 2ᵏ · E log V)</b>（网格中 V = nm，E ≈ 4nm）；",
        "支持无损回溯整棵最优树上的全部节点：区分「子集拆分的双分支前驱」与「换根松弛的单分支前驱」。"
    ])],
    frame=[
        C(r'''// 点权版两条转移差异 + 前驱记录
// 1. 子集拆分：u 的点权在 dp[T][u] 和 dp[S^T][u] 里各算了一次，必须减去 a[u]
if (dp[S][u] > dp[T][u] + dp[S ^ T][u] - a[u]) {
    dp[S][u] = dp[T][u] + dp[S ^ T][u] - a[u];
    pre[S][u] = {T, u};           // 同点拆子集，回溯时递归 (T, u) 和 (S^T, u)
}
// 2. 同层换根：从 u 走到邻居 v，新增 v 的点权 a[v]
if (dp[S][v] > dp[S][u] + a[v]) {
    dp[S][v] = dp[S][u] + a[v];
    pre[S][v] = {S, u};           // 同层换根，回溯时递归 (S, u)
}''', "基本框架"),
        DIAG("compare",
             cap="边权斯坦纳树 vs 点权斯坦纳树核心差异对比",
             left=("边权斯坦纳树", [
                 "初值：dp[1<<i][key[i]] = 0",
                 "子集并：dp[T][u] + dp[S^T][u]",
                 "边松弛：dp[S][u] + w(u, v)"
             ]),
             right=("点权斯坦纳树", [
                 "初值：dp[1<<i][key[i]] = a[key[i]]",
                 "子集并：dp[T][u] + dp[S^T][u] - a[u]",
                 "边松弛：dp[S][u] + a[v]"
             ])),
    ],
    cover="覆盖：点权斯坦纳树去重 / 前驱记录 / 边权点权对比",
    think=[
        ("在点权版里，如果阶段 1 子集并忘了减去 a[u]，对景点权值为 0 的点有没有影响？对非景点中转格子有什么后果？",
         "结论：景点权值为 0 时凑巧不报错，但只要最优树在某个权值 > 0 的普通格子处分叉（度数 ≥ 3），漏减 a[u] 就会把该分叉点的代价算重，导致 WA。理由：最优斯坦纳树常常需要在非关键点处汇合（这就是斯坦纳点的核心意义），汇合点 u 在 dp[T][u] 和 dp[S^T][u] 中各被计入一次，必须减一次 a[u]。常见错路：只在景点全为 0 的样例里测试，忽略了非景点分叉时的重复扣费。"),
    ],
))

SEC.append(WALK(
    "用法 · 点权斯坦纳树与方案回溯：网格游览计划",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4294" target="_blank" rel="noopener">洛谷 P4294 [WC2008] 游览计划</a> <span class="badge diff">省选/NOI-</span> —— 给定 n × m 网格（n, m ≤ 10），权值为 0 的格子为景点（总数 k ≤ 10），其余格子有非负安排代价。求四连通覆盖全部景点的最小总代价，并输出对应方案图（景点标 x，选中普通格标 o，未选标 _）。')],
    [("① 网格展平与前驱 DFS 还原方案",
      [C(r'''void trace(int S, int u) {
    if (!S) return;
    chosen[u] = 1;
    auto [ps, pu] = pre[S][u];
    if (pu == -1) return;          // 到达单景点叶子起点
    if (pu == u) {                 // 来自子集拆分：同时还原左右两支
        trace(ps, u);
        trace(S ^ ps, u);
    } else {                       // 来自同层最短路换根：回退到上游节点
        trace(ps, pu);
    }
}''', "前驱回溯还原")],
      [P("用 pre[S][u] 存 (前驱掩码, 前驱节点)：当 pu == u 时说明是阶段 1 拆子集，必须同时递归 (ps, u) 与 (S ^ ps, u)；当 pu != u 时说明是阶段 2 换根，只需递归 (S, pu)。")]),
     ("② 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int INF = 0x3f3f3f3f;
const int DX[4] = {-1, 1, 0, 0};
const int DY[4] = {0, 0, -1, 1};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;

    int V = n * m;
    vector<int> a(V), keys;
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            int id = i * m + j;
            cin >> a[id];
            if (a[id] == 0) keys.push_back(id);
        }
    }

    int k = (int)keys.size();
    if (k == 0) {
        cout << 0 << '\n';
        for (int i = 0; i < n; ++i) cout << string(m, '_') << '\n';
        return 0;
    }

    int full = 1 << k;
    vector<vector<int>> dp(full, vector<int>(V, INF));
    vector<vector<pair<int, int>>> pre(full, vector<pair<int, int>>(V, {0, -1}));
    for (int i = 0; i < k; ++i) dp[1 << i][keys[i]] = a[keys[i]];

    using P = pair<int, int>;
    priority_queue<P, vector<P>, greater<P>> pq;

    for (int S = 1; S < full; ++S) {
        for (int u = 0; u < V; ++u) {
            for (int T = (S - 1) & S; T > 0; T = (T - 1) & S) {
                if (T < (S ^ T) && dp[T][u] < INF && dp[S ^ T][u] < INF) {
                    int val = dp[T][u] + dp[S ^ T][u] - a[u];
                    if (val < dp[S][u]) {
                        dp[S][u] = val;
                        pre[S][u] = {T, u};
                    }
                }
            }
            if (dp[S][u] < INF) pq.push({dp[S][u], u});
        }
        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (d != dp[S][u]) continue;
            int r = u / m, c = u % m;
            for (int dir = 0; dir < 4; ++dir) {
                int nr = r + DX[dir], nc = c + DY[dir];
                if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
                int v = nr * m + nc;
                if (dp[S][v] > d + a[v]) {
                    dp[S][v] = d + a[v];
                    pre[S][v] = {S, u};
                    pq.push({dp[S][v], v});
                }
            }
        }
    }

    int root = keys[0];
    cout << dp[full - 1][root] << '\n';

    vector<int> chosen(V, 0);
    function<void(int, int)> trace = [&](int S, int u) {
        if (!S) return;
        chosen[u] = 1;
        auto [ps, pu] = pre[S][u];
        if (pu == -1) return;
        if (pu == u) {
            trace(ps, u);
            trace(S ^ ps, u);
        } else {
            trace(ps, pu);
        }
    };
    trace(full - 1, root);

    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            int id = i * m + j;
            if (a[id] == 0) cout << 'x';
            else if (chosen[id]) cout << 'o';
            else cout << '_';
        }
        cout << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("网格展平为 0..nm-1 后直接复用斯坦纳树模板，同时特判 k = 0 的边界情形；注意回溯仅从任意景点 keys[0] 出发即可完整标出所有被选节点。")])],
    [P("竞赛用法：网格连通关键格子、要求输出方案时，使用点权版最小斯坦纳树 + pre[S][u] 递归回溯。务必牢记子集并减 a[u]、初值设 a[key[i]]、且特判 k = 0。")],
    cover="覆盖：点权斯坦纳树与方案还原 / 洛谷 P4294",
    tags=["模型：点权斯坦纳树", "方案回溯 pre", "坑：合并减 a[u] 与 k=0"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（INF 相加溢出）：</b>合并 dp[T][u] + dp[S ^ T][u] 时若未判小于 INF 或 INF 取成 LLONG_MAX，加法会溢出成负数，把合法最优解彻底覆盖。",
    "<b>错 2（点权版忘记减去重复根权）：</b>点权模型子集并必须是 dp[T][u] + dp[S ^ T][u] - a[u]，且初值应设为 a[key[i]]（即使本题景点为 0，通用模板也必须这么写）。",
    "<b>错 3（阶段顺序颠倒）：</b>必须先对当前掩码 S 完成全图子集并，再把本层所有有限态一次性入堆跑 Dijkstra；若先跑最短路再并子集，新合并出的更优根无法向四周扩散。",
    "<b>错 4（方案回溯漏掉单分支判断）：</b>P4294 中 pre[S][u] 若未初始化为 {0, -1}，回溯到初始单景点态时可能无限递归或误把 0 号格子标成选中。",
]))

SEC.append(REPRO(
    "关闭页面独立默写 P6192 边权模板与 P4294 点权回溯模板，编写随机 7 点图 + 枚举边子集的暴力程序验证最小斯坦纳树正确性。",
    "给 P4294 构造一张所有非景点权值为正、且最优解必须在某个普通格子处三叉分流的 4 × 4 网格，验证删去「- a[u]」后输出如何偏大。",
))

M = MATH("数学补给：子集枚举的 3ᵏ 组合推导与多源 Dijkstra 复杂度", [
    P("对于大小为 k 的关键点全集 K，枚举所有掩码 S ⊆ K 及 S 的非空真子集 T ⊂ S。对 K 中的每一个元素而言，它恰好落在以下三个互斥区域之一：① 不在 S 中；② 在 T 中；③ 在 S \\ T 中。因此二元组 (S, T) 总数严格等于 3ᵏ，加入对称剪枝 T &lt; (S ^ T) 后，内层有效转移次数上限为 (3ᵏ - 2ᵏ) / 2。"),
    P("按空间估算：n = 1000, k = 10 时，dp[1024][1001] 存 long long 约占 8 MB；若 n = 4000, k = 9（见挑战 1），dp[512][4001] 约占 16 MB，均远小于常见 256 MB 限制。阶段 2 共跑 2ᵏ 次稀疏图 Dijkstra，总复杂度 O(2ᵏ · m log n)。"),
])

CHECK = [
    "能不看代码说出最小斯坦纳树两个阶段的顺序，并解释为什么第二阶段等价于多源最短路。",
    "能准确区分边权版与点权版在初始化、子集并、边松弛三处的不同写法。",
    "能独立写出 pre[S][u] 的两种回溯分支，并在遇到多组颜色连通需求时想到二次子集 DP（斯坦纳森林）。",
]

CH1 = CH(
    "Last Major City（全图多终点斯坦纳树查询）", "AT_abc364_g", "提高+/省选-", "https://www.luogu.com.cn/problem/AT_abc364_g",
    [P("给定一张 n 个点、m 条边的无向正权连通图和整数 k（2 ≤ k ≤ 10，k ≤ n ≤ 4000，n - 1 ≤ m ≤ 4000，边权 ≤ 10⁹）。对每个 i = k, k + 1, …, n，分别求出「包含点 1, 2, …, k - 1 以及点 i」的连通子图的最小边权和。")],
    sample="输入：\n4 5 3\n1 2 2\n1 3 3\n2 3 1\n2 4 4\n3 4 2\n\n输出：\n3\n5",
    hint=[
        "如果对每个 i ∈ [k, n] 都把 {1, …, k - 1, i} 当作 k 个关键点单独跑一次斯坦纳树，时间会 TLE；能否只跑一次？",
        "回忆状态定义：dp[S][u] 是「包含关键点集合 S 且根为 u」的最小连通子图权值。只把 {1, …, k - 1} 设为关键点会发生什么？",
    ],
    idea=[
        "只将固定不变的 k - 1 个点 {1, 2, …, k - 1} 作为关键点集合（大小仅 k - 1 ≤ 9，状态数至多 2⁹ = 512），在整张图上只运行一次边权最小斯坦纳树。",
        "DP 结束后，对于全集 full = (1 << (k - 1)) - 1 和任意节点 i ∈ [k, n]，状态 dp[full][i] 的定义恰好就是「包含 {1, …, k - 1} 且同时包含节点 i 的最小连通子图边权和」，直接 O(1) 输出即可！",
        "时间复杂度 O(n · 3ᵏ⁻¹ / 2 + 2ᵏ⁻¹ · m log n)，当 n = m = 4000, k = 10 时约 4 × 10⁷ 次基本运算，轻松通过。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long INF = (1LL << 60);

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, k;
    if (!(cin >> n >> m >> k)) return 0;

    vector<vector<pair<int, int>>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }

    int t = k - 1; // 仅把 1..k-1 设为关键点
    int full = 1 << t;
    vector<vector<long long>> dp(full, vector<long long>(n + 1, INF));
    for (int i = 0; i < t; ++i) dp[1 << i][i + 1] = 0;

    using P = pair<long long, int>;
    priority_queue<P, vector<P>, greater<P>> pq;

    for (int S = 1; S < full; ++S) {
        for (int u = 1; u <= n; ++u) {
            for (int T = (S - 1) & S; T > 0; T = (T - 1) & S) {
                if (T < (S ^ T) && dp[T][u] < INF && dp[S ^ T][u] < INF) {
                    dp[S][u] = min(dp[S][u], dp[T][u] + dp[S ^ T][u]);
                }
            }
            if (dp[S][u] < INF) pq.push({dp[S][u], u});
        }
        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (d != dp[S][u]) continue;
            for (auto [v, w] : g[u]) {
                if (dp[S][v] > d + w) {
                    dp[S][v] = d + w;
                    pq.push({dp[S][v], v});
                }
            }
        }
    }

    for (int i = k; i <= n; ++i) {
        cout << dp[full - 1][i] << '\n';
    }
    return 0;
}''',
    explain=[
        ("int t = k - 1;", "把固定必选的前 k - 1 个点压入状压集合，第 k 个变化点交给根维度 u"),
        ("if (T < (S ^ T) && ...)", "对称剪枝把 3⁹ · n 的常数减半，是 n = 4000 时跑进时限的关键"),
        ("dp[full - 1][i]", "根维度 u 本身强制包含在子图里，因此一次 DP 同步得到全部 n - k + 1 个答案"),
    ],
    pitfalls=[
        "边权最大 10⁹、总权可达 4 × 10¹²，dp 数组和优先队列距离必须开 long long。",
        "若缺少 T < (S ^ T) 对称剪枝或把 pq 放在最内层重复构造，在 n = 4000, k = 10 时常数会翻倍接近卡时。",
    ],
)

CH2 = CH(
    "[JLOI2015] 管道连接（斯坦纳森林与二次子集 DP）", "P3264", "省选/NOI-", "https://www.luogu.com.cn/problem/P3264",
    [P("给定 n 个点、m 条边的无向正权图和 p 个重要情报站（n ≤ 1000，m ≤ 3000，p ≤ 10），每个情报站有一个频道编号 cᵢ。要求选出总边权最小的子图，使得<b>同一频道</b>的所有情报站互相连通（不同频道之间不要求连通）。")],
    sample="输入：\n5 5 4\n1 2 1\n2 3 1\n3 4 1\n4 5 1\n1 5 10\n1 1\n1 2\n2 4\n2 5\n\n输出：\n2",
    hint=[
        "不同频道可以合并成同一棵树（共享省钱的公共边），也可以各自独立成树（构成森林）。",
        "先不管频道对全部 p 个关键点跑一遍最小斯坦纳树，得到任意子集 S 连通成一棵树的最小代价 f[S]；再在「按完整频道打包」的合法掩码上做一次子集划分 DP。",
    ],
    idea=[
        "第一阶段：把 p 个情报站全部作为关键点跑标准边权最小斯坦纳树，对每个掩码 S 记 f[S] = min_u dp[S][u]，表示把 S 中情报站连成一棵树的最小代价。",
        "第二阶段（斯坦纳森林合并）：将同一频道包含的所有情报站位打包成一个频道掩码 colMask[c]。称一个掩码 S 是「频道完整的」，当且仅当对每个频道 c，S 要么包含 colMask[c] 的全部位、要么一位都不含。",
        "设 g[S] 表示使频道完整掩码 S 内各同频道情报站各自连通的最小总边权（允许拆成多棵树）。初始化 g[S] = f[S]（视作全部连成一棵树），再按 S 升序枚举频道完整的真子集 T ⊂ S，执行 g[S] = min(g[S], g[T] + g[S ^ T])，答案为 g[(1 << p) - 1]。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long INF = (1LL << 60);

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, p;
    if (!(cin >> n >> m >> p)) return 0;

    vector<vector<pair<int, int>>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }

    vector<int> col(p), pos(p);
    map<int, int> colMask;
    for (int i = 0; i < p; ++i) {
        cin >> col[i] >> pos[i];
        colMask[col[i]] |= (1 << i);
    }

    int full = 1 << p;
    vector<vector<long long>> dp(full, vector<long long>(n + 1, INF));
    for (int i = 0; i < p; ++i) dp[1 << i][pos[i]] = 0;

    using P = pair<long long, int>;
    priority_queue<P, vector<P>, greater<P>> pq;

    for (int S = 1; S < full; ++S) {
        for (int u = 1; u <= n; ++u) {
            for (int T = (S - 1) & S; T > 0; T = (T - 1) & S) {
                if (T < (S ^ T) && dp[T][u] < INF && dp[S ^ T][u] < INF) {
                    dp[S][u] = min(dp[S][u], dp[T][u] + dp[S ^ T][u]);
                }
            }
            if (dp[S][u] < INF) pq.push({dp[S][u], u});
        }
        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (d != dp[S][u]) continue;
            for (auto [v, w] : g[u]) {
                if (dp[S][v] > d + w) {
                    dp[S][v] = d + w;
                    pq.push({dp[S][v], v});
                }
            }
        }
    }

    // 标记所有「频道完整」的合法掩码
    vector<int> valid(full, 1);
    for (int S = 0; S < full; ++S) {
        for (auto &[c, mask] : colMask) {
            int inter = S & mask;
            if (inter != 0 && inter != mask) {
                valid[S] = 0;
                break;
            }
        }
    }

    vector<long long> ans(full, INF);
    for (int S = 1; S < full; ++S) {
        if (!valid[S]) continue;
        for (int u = 1; u <= n; ++u) ans[S] = min(ans[S], dp[S][u]);
        for (int T = (S - 1) & S; T > 0; T = (T - 1) & S) {
            if (T < (S ^ T) && valid[T] && valid[S ^ T]) {
                if (ans[T] < INF && ans[S ^ T] < INF) {
                    ans[S] = min(ans[S], ans[T] + ans[S ^ T]);
                }
            }
        }
    }
    cout << ans[full - 1] << '\n';
    return 0;
}''',
    explain=[
        ("colMask[col[i]] |= (1 << i);", "用 map 收集每个频道对应的位掩码，频道编号不必连续"),
        ("if (inter != 0 && inter != mask) valid[S] = 0;", "只允许整频道打包拆分，保证同一频道的情报站一定落在同一棵树里"),
        ("ans[S] = min(ans[S], ans[T] + ans[S ^ T]);", "二次子集 DP 实现斯坦纳树到斯坦纳森林的无缝拓展"),
    ],
    pitfalls=[
        "不同频道允许共享边合为一棵树，因此不能对每个频道单独跑斯坦纳树再简单相加，必须先整体跑一遍求出跨频道合并的 f[S]。",
        "第一阶段求 f[S] 时必须对所有节点 u = 1..n 取 min，不要只看某一个情报站节点（该点可能不在子集 S 内）。",
    ],
)

LESSONS = [LESSON(
    130, "最小斯坦纳树",
    "掌握边权与点权最小斯坦纳树的子集状压 + 多源最短路双阶段框架，以及方案回溯与斯坦纳森林拓展。",
    80, ["斯坦纳树", "状压 DP", "最短路"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 斯坦纳树", "《算法竞赛进阶指南》状态压缩动态规划"],
)]
