# -*- coding: utf-8 -*-
"""第 64 节 · 最短路进阶：SPFA 判负环、优化与 Johnson 全源最短路"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "第 61 节的 Dijkstra 依赖“边权非负”才能保证堆顶距离不再被更新，一旦图中出现负权边，Dijkstra 就会失效，Floyd 又受限于 O(n&sup3;) 无法处理上千个点的稀疏图。"
    "本节补齐最短路体系的三块核心拼图：用 SPFA 处理负权边并高效判负环（含 SLF/LLL 优化与防卡意识）、用 Johnson 势能重赋权把负权稀疏图全源最短路降到 O(nm log m)，以及一般有向图最长路与分层图最短路建模。"
))
SEC.append(Q(
    "负权图的破局关键只有两条：要么用队列松弛并追踪路径边数拦截负环（SPFA），要么借一组满足三角不等式的势能 h[u] 把负权边“抬平”成非负权，再放手交给 Dijkstra（Johnson）。"
))

# ================================================================ 主题 1：SPFA 判负环与优化
SEC.append(INTRO(
    "SPFA 判负环与 SLF / LLL 优化：队列加速的 Bellman-Ford",
    what=[P(
        "SPFA（Shortest Path Faster Algorithm）本质上是 Bellman-Ford 的队列优化：只有上一轮 <code>dist[u]</code> 确实变小的点，才可能让它的出边松弛成功。"
        "用 <code>inQ[u]</code> 避免同一点在队列里重复排队，再同步维护当前最短路经过的边数 <code>cnt[v] = cnt[u] + 1</code>，一旦边数达到点数上限就能立刻判定存在负权环。"
    )],
    can=[L([
        "<b>负权单源最短路与判负环</b>：随机稀疏图均摊 O(km)（k 为小常数），但最坏（网格图、菊花挂链等构造数据）仍会退化为 O(nm)；",
        "<b>常数优化（SLF / LLL）与边界</b>：SLF 用 <code>deque</code>，若新入队点满足 <code>dist[v] &lt; dist[q.front()]</code> 则插入队头优先扩展；LLL 维护队内 <code>dist</code> 均值，若队头大于均值则移到队尾。二者仅改善常数，<b>无法改变 O(nm) 最坏复杂度</b>，正权图必须坚持用 Dijkstra。",
    ])],
    frame=[
        C(r'''// SPFA 判负环核心骨架（路径边数法）
queue<int> q;
dist[s] = 0; inQ[s] = 1; q.push(s);
while (!q.empty()) {
    int u = q.front(); q.pop(); inQ[u] = 0;
    for (auto [v, w] : adj[u]) {
        if (dist[u] + w < dist[v]) {
            dist[v] = dist[u] + w;
            cnt[v] = cnt[u] + 1;
            if (cnt[v] >= n) return true; // 存在可达负环
            if (!inQ[v]) { inQ[v] = 1; q.push(v); }
        }
    }
}''', "SPFA 最小骨架（边数法判负环）"),
        T(["关键量 / 容器", "含义与注意事项"], [
            ["dist[u]", "起点到 u 的当前最短距离，初始化为 INF，起点设 0，需防 long long 溢出"],
            ["inQ[u]", "点 u 当前是否在队列中，出队立刻清 0，避免同一时刻重复入队"],
            ["cnt[u]", "当前最优路径包含的边数，松弛时写 cnt[v] = cnt[u] + 1，达点数即判负环"],
            ["deque (SLF)", "若启用 SLF，用双端队列在 dist[v] &lt; dist[q.front()] 时 push_front"],
        ]),
        DIAG("queue", cap="SLF 双端队列：新松弛点 5（dist=2）小于队头 3（dist=6），直接从队头插入优先扩展",
             items=["5 (d=2)", "3 (d=6)", "4 (d=9)", "2 (d=11)"],
             head=0, tail=3, hl=[0], label=("SLF 队头", "队尾"),
             note="若用普通 queue，点 5 会排到点 2 后面，先白松弛一轮较大的 dist"),
        DIAG("compare", cap="SPFA 判负环两种计数方式对比",
             left=("入队次数法 vis[v]++", [
                 "统计点 v 累计入队次数，达 n 次判负环",
                 "遇到稠密负环前可能把各点来回弹很多轮",
                 "多点反复松弛时触发较慢，容易 TLE",
             ]),
             right=("路径边数法 cnt[v] = cnt[u] + 1", [
                 "直接记录当前最短路经过的边数",
                 "每绕一圈负环边数严格增加环长，迅速撞到 n",
                 "逻辑与抽屉原理一一对应，竞赛首选",
             ])),
    ],
    cover="覆盖：SPFA 原理 / SLF·LLL / 判负环骨架",
    think=[
        ("既然加了 SLF 和 LLL 在随机图上跑得很快，遇到正权稀疏图能不能直接全用 SPFA 代替 Dijkstra？",
         "结论：绝对不能，正权图必须使用堆优化 Dijkstra。理由：SLF 与 LLL 只是启发式调整出队顺序，出题人可以针对队列策略构造网格图、外挂菊花链等卡 SPFA 数据，使松弛次数达到 O(nm) 量级直接 TLE；而堆优化 Dijkstra 在非负权图上有严格最坏 O((n+m) log n) 上界。常见错路：只看模板题随机数据跑得快就误以为 SPFA 永远是线性。"),
    ],
))

SEC.append(DERIVE(
    "SPFA 判负环的核心推导：边数上限与源点初始化差异",
    [P("问题：图中有 n 个点时，为什么 <code>cnt[v] &gt;= n</code> 一定意味着存在负环？如果题目问“全图是否有负环”而不是“从 1 出发是否能到负环”，只把 1 入队为什么会漏判？")],
    [("① 抽屉原理锁死无负环最短路的边数上界",
      [P("若图中从源点可达的部分不存在负权环，任意两点间的最短路必定可以取成<b>简单路径</b>（若经过某点两次，形成的环权和必 &ge; 0，删去该环不会让路径变长）。n 个点的简单路径最多经过 n 个顶点，因此最多包含 <code>n - 1</code> 条边。一旦某次严格松弛产生 <code>cnt[v] &gt;= n</code>，路径上必有顶点重复出现，且因为松弛是严格变小，这个重复形成的环权和必严格小于 0。")],
      [P("验证：3 个点构成负环 1 &rarr; 2(-1) &rarr; 3(-1) &rarr; 1(-1)，从 1 出发依次得 cnt[2]=1、cnt[3]=2、cnt[1]=3 &ge; 3，立刻检出负环；若把 3 &rarr; 1 改成 +2 使环权和为 0，松弛 <code>dist[1]=0</code> 不会小于 0，<code>cnt</code> 停在 2 不会误报。")]),
     ("② 可达负环 vs 全图负环：源点集合决定覆盖范围",
      [P("SPFA 只能访问到从初始队列中节点出发能够到达的子图。因此：① 若题目只问“从 1 号点出发能否到达负环”，只能把 <code>dist[1] = 0</code> 单独入队；② 若题目问“整张图任意连通块是否存在负环”，必须建超级源 0 向 1..n 连 0 权边（此时共 n+1 个点，上限为 <code>cnt[v] &gt;= n + 1</code>），或等价地令所有 <code>dist[i] = 0</code> 且全部点初始入队（上限仍为 <code>cnt[v] &gt;= n</code>）。")],
      [P("验证：若图由点 1（孤立）与负环 2 &harr; 3(-1) 组成，只从 1 入队时 2、3 永远不入队，返回无可达负环；全点入队时 2、3 立刻互相松弛并在边数达 n 时报告全图存在负环。")])],
    [P("结论：严格松弛下 <code>cnt[v] = cnt[u] + 1</code> 达到当前图有效点数（单源为 n，含超级源为 n+1）是存在可达负环的充要条件；做题第一步先看清题面问的是“从 s 可达”还是“全图存在”。")],
    cover="覆盖：负环边数判定 / 单源与全图初始化",
    think=[
        ("如果题目要求判断“从 1 号点出发能否到达负环”（如洛谷 P3385），把所有点一开始全塞进队列并设 dist[i]=0 会错在哪？",
         "结论：会误把 1 号点根本走不到的其他连通块里的负环判成 YES，导致 WA。理由：全点入队等价于引入超级源点连通全图，检测的是“全图是否存在负环”；当 1 号点与负环所在连通块之间没有有向路径时，1 号点实际无法到达负环，按题意应输出 NO。常见错路：背模板时不区分单源可达负环和全图负环，一律全点入队。"),
    ],
))

SEC.append(WALK(
    "SPFA 判负环落地：带条件建边的单源可达负环检测",
    [P('例题 · 【模板】负环 · <a href="https://www.luogu.com.cn/problem/P3385" target="_blank" rel="noopener">洛谷 P3385</a> <span class="badge diff">普及/提高-</span> —— T &le; 10 组数据，每组给定 n &le; 2000 点、m &le; 3000 条边 (u, v, w)：若 w &ge; 0 连双向边，若 w &lt; 0 只连单向边 u &rarr; v。判断是否存在从 1 号点出发可达的负环，输出 YES 或 NO。')],
    [("① 按边权符号分情况建图与多测清空",
      [C(r'''vector<vector<pair<int, int>>> adj(n + 1);
for (int i = 0; i < m; ++i) {
    int u, v, w;
    cin >> u >> v >> w;
    adj[u].push_back({v, w});
    if (w >= 0) adj[v].push_back({u, w});
}''', "分边权建图")],
      [P("局部创建 <code>adj(n + 1)</code> 自动完成多测清空；务必注意 <code>w &gt;= 0</code> 才是双向边，漏写反向边或把负权边也建成双向都会直接 WA。")]),
     ("② SLF 队列松弛与边数法拦截负环",
      [C(r'''const long long INF = 4e18;
vector<long long> dist(n + 1, INF);
vector<int> cnt(n + 1, 0), inQ(n + 1, 0);
deque<int> q;
dist[1] = 0; inQ[1] = 1; q.push_back(1);
bool neg = false;
while (!q.empty()) {
    int u = q.front(); q.pop_front(); inQ[u] = 0;
    for (auto [v, w] : adj[u]) {
        if (dist[u] + w < dist[v]) {
            dist[v] = dist[u] + w;
            cnt[v] = cnt[u] + 1;
            if (cnt[v] >= n) { neg = true; break; }
            if (!inQ[v]) {
                inQ[v] = 1;
                if (!q.empty() && dist[v] < dist[q.front()]) q.push_front(v);
                else q.push_back(v);
            }
        }
    }
    if (neg) break;
}''', "SPFA + SLF 判负环")],
      [P("只将 1 号点入队以保证只检“从 1 可达”的负环；松弛条件严格使用 <code>&lt;</code>，避免 0 权环导致死循环误报。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

void solve() {
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
        if (w >= 0) adj[v].push_back({u, w});
    }
    const long long INF = 4e18;
    vector<long long> dist(n + 1, INF);
    vector<int> cnt(n + 1, 0), inQ(n + 1, 0);
    deque<int> q;
    dist[1] = 0;
    inQ[1] = 1;
    q.push_back(1);

    bool has_neg = false;
    while (!q.empty()) {
        int u = q.front();
        q.pop_front();
        inQ[u] = 0;
        for (auto [v, w] : adj[u]) {
            if (dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                cnt[v] = cnt[u] + 1;
                if (cnt[v] >= n) {
                    has_neg = true;
                    break;
                }
                if (!inQ[v]) {
                    inQ[v] = 1;
                    if (!q.empty() && dist[v] < dist[q.front()])
                        q.push_front(v);
                    else
                        q.push_back(v);
                }
            }
        }
        if (has_neg) break;
    }
    cout << (has_neg ? "YES\n" : "NO\n");
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) solve();
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单组最坏时间 O(nm) &le; 6 &times; 10&sup6;，空间 O(n + m)，10 组数据轻松通过。")])],
    [P("竞赛用法：凡看到“负权边”“判负环”“无限赚钱/无限缩短时间”，先建有向图确认是否要求从指定起点可达，再用边数法 SPFA 判环。")],
    cover="覆盖：洛谷 P3385 / SPFA 判负环",
    tags=["模型：SPFA 判负环", "O(nm)", "坑：单源可达 vs 全图"],
    think=[
        ("如果把上面松弛条件里的 dist[u] + w &lt; dist[v] 误写成 &lt;=，图中存在 0 权环时会发生什么？",
         "结论：0 权环也会不断满足松弛条件并把 cnt[v] 一直加到 n，导致程序错误输出 YES（把 0 权环误判为负环）。理由：0 权环并不会让最短路变短，简单路径长度依然合法有界，只有严格小于才能保证每次触发 cnt 递增确实来自负权总和的环。常见错路：随手写成 &lt;= 或者松弛失败后依然增加 cnt。"),
    ],
))

# ================================================================ 主题 2：Johnson 全源最短路
SEC.append(INTRO(
    "Johnson 全源最短路：势能重赋权把负权图转交给 Dijkstra",
    what=[P(
        "Johnson 算法用于求<b>带负权边的稀疏有向图</b>任意两点间最短路。"
        "核心做法是引入超级源点 0 向每个点 1..n 连一条权为 0 的边，先跑一遍 SPFA 算出势能数组 <code>h[u] = dist(0, u)</code>（同时检出全图负环）；"
        "再把每条边权改写为 <code>w'(u, v) = w(u, v) + h[u] - h[v]</code>，此时所有新边权必然 &ge; 0，最后以每个点为起点跑 n 遍堆优化 Dijkstra 并还原真实距离。"
    )],
    can=[L([
        "<b>负权稀疏图全源最短路</b>：时间复杂度 O(nm + nm log m)，当 n = 3000, m = 6000 时操作数约 2 &times; 10&sup8; 以内，远胜 Floyd 的 O(n&sup3;) = 2.7 &times; 10&sup1;&sup0;；",
        "<b>思想延续性极强</b>：同一套“势能重赋权消负权”的技巧也是第 85 节 Primal-Dual 原始对偶费用流把 SPFA 升级为 Dijkstra 的核心手段。",
    ])],
    frame=[
        C(r'''// Johnson 三步骨架
// 1. 建超级源 0 -> i (权 0)，跑 SPFA 求势能 h[] 并判负环
// 2. 重赋权：对每条边 (u -> v, w) 令 w' = w + h[u] - h[v] >= 0
// 3. 枚举起点 s = 1..n 跑 Dijkstra 得 d'[t]，真实距离 d[t] = d'[t] - h[s] + h[t]''', "Johnson 核心三步"),
        T(["数组 / 公式", "含义与边界"], [
            ["h[u]", "超级源 0 到 u 的最短路（势能），全图共 n + 1 个点，判负环阈值为 cnt[v] &ge; n + 1"],
            ["w'(u, v)", "w(u, v) + h[u] - h[v]，由三角不等式保证非负"],
            ["real_dist(s, t)", "仅当 t 可达（d'[t] &lt; INF）时还原为 d'[t] - h[s] + h[t]；不可达必须保留 INF"],
        ]),
        DIAG("flow", cap="Johnson 全源最短路完整执行流程", items=[
            "建超级源 0 向 1..n 连权 0 的有向边",
            {"c": "spfa(0) -> h[1..n]", "t": "求各点势能，同时检测全图是否存在负环"},
            {"q": "存在 cnt[v] >= n + 1？", "yes": "全图含负环，直接输出 -1 结束", "no": "无负环，进入重赋权阶段"},
            {"c": "e.w += h[u] - h[v];", "t": "所有边权抬平为非负值"},
            {"c": "for s = 1..n: dijkstra(s)", "t": "n 遍堆优化 Dijkstra 求新图最短路 d'"},
            "对可达点还原 real = d'[t] - h[s] + h[t]，不可达点按题面特判",
        ]),
    ],
    cover="覆盖：Johnson 原理 / 势能重赋权 / 流程图",
))

SEC.append(DERIVE(
    "Johnson 势能重赋权的正确性推导：非负性与路径不变性",
    [P("问题：直接给所有边权统一加一个大常数 C 来消负权为什么是错的？为什么写成 <code>w'(u, v) = w(u, v) + h[u] - h[v]</code> 就既非负又不改变最短路径？")],
    [("① 为什么统一加常数 C 会错，而势能差能做到精确非负",
      [P("若每条边统一加 C，一条包含 k 条边的路径总权会增加 kC，导致算法偏向“边数少”而不是“原权和小”的路径。改用势能差 <code>w'(u, v) = w(u, v) + h[u] - h[v]</code> 后，因为 <code>h[]</code> 是超级源 0 的最短路结果，对任意有向边 (u, v, w) 必满足三角不等式 <code>h[v] &le; h[u] + w(u, v)</code>，移项立得 <code>w'(u, v) &ge; 0</code>。")],
      [P("验证：边 1 &rarr; 2 权 -5，超级源 0 连 1、2 权 0，则 h[1]=0, h[2]=-5，重赋权后 w'(1, 2) = -5 + 0 - (-5) = 0 &ge; 0。")]),
     ("② 望远镜裂项相消：路径相对大小完全守恒",
      [P("任取一条从 s 到 t 的路径 p<sub>0</sub> &rarr; p<sub>1</sub> &rarr; ... &rarr; p<sub>k</sub>（p<sub>0</sub>=s, p<sub>k</sub>=t），其新边权总和为 &sum;(w(p<sub>i</sub>, p<sub>i+1</sub>) + h[p<sub>i</sub>] - h[p<sub>i+1</sub>]) = 原路径长 + h[s] - h[t]。中间所有点的势能正负抵消，总偏移量 <code>h[s] - h[t]</code> 只与起终点有关、与经过多少条边无关。因此新图的最短路径与原图完全一致，还原真实距离只需计算 <code>d'(s, t) - h[s] + h[t]</code>。")],
      [P("验证：若 s=1 到 t=3 有两条路：1&rarr;3(权 2) 与 1&rarr;2(-5)&rarr;3(权 6，总长 1)。取 h=[0, 0, -5, -5]，新权分别为 2+0-(-5)=7 与 0+(6-5+5)=6，仍然第二条更短且差值恰好保持 1，还原后 6 - 0 + (-5) = 1。")])],
    [P("结论：势能函数 h[] 只要满足所有边 <code>h[v] &le; h[u] + w</code> 就能保证重赋权非负且最短路集合不变；用超级源 SPFA 既能一次算出合法 h[] 又能顺带判负环，总时间 O(nm log m)。")],
    cover="覆盖：势能三角不等式 / 望远镜相消证明",
    think=[
        ("既然势能 h[] 只需要满足 h[v] &le; h[u] + w(u, v)，能不能省去超级源 0，直接从 1 号点跑一遍 SPFA 求 h[]？",
         "结论：不行，只要图中存在 1 号点无法到达的点或负环，算法就会立刻出错。理由：若点 u 从 1 不可达，h[u] 仍为 INF，那么 u 的出边 w + h[u] - h[v] 会出现 INF - INF 的未定义结果，且不可达连通块内的负环也无法被检出；加入超级源 0 向所有 1..n 连 0 权边后，保证每个点都从 0 可达且全图任意负环都会被拦截。常见错路：图省事直接从 1 跑 SPFA，遇到非强连通图立刻 WA。"),
    ],
))

SEC.append(WALK(
    "Johnson 全源最短路落地：稀疏带负权图全源最短路",
    [P('例题 · 【模板】全源最短路（Johnson） · <a href="https://www.luogu.com.cn/problem/P5905" target="_blank" rel="noopener">洛谷 P5905</a> <span class="badge diff">提高+/省选-</span> —— 给定 n &le; 3000 点、m &le; 6000 边的有向图（边权 |w| &le; 3 &times; 10&sup5;，可能有重边自环负权）。有负环输出 -1；否则对每个起点 i 输出 &sum;<sub>j=1..n</sub> j &times; dis(i, j)，不可达时按 10&sup9; 计。')],
    [("① 建超级源 0 跑 SPFA 求势能并重赋边权",
      [C(r'''for (int i = 1; i <= n; ++i) adj[0].push_back({i, 0});
// SPFA(0) 判负环阈值必须用 cnt[v] >= n + 1（含点 0 共 n+1 个点）
if (spfa(0)) { cout << -1 << '\n'; return 0; }
for (int u = 1; u <= n; ++u)
    for (auto &e : adj[u])
        e.w += h[u] - h[e.to];''', "势能求解与重赋权")],
      [P("加入点 0 后图上有 n + 1 个点，最长简单路径可达 n 条边（如 0 &rarr; 1 &rarr; ... &rarr; n），所以判负环必须写 <code>cnt[v] &gt;= n + 1</code>，写成 <code>&gt;= n</code> 会把长链误判为负环。")]),
     ("② n 遍堆优化 Dijkstra 与不可达特判",
      [C(r'''auto dijkstra = [&](int s) {
    fill(d.begin(), d.end(), INF);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
    d[s] = 0; pq.push({0, s});
    while (!pq.empty()) {
        auto [du, u] = pq.top(); pq.pop();
        if (du != d[u]) continue;
        for (auto &e : adj[u]) {
            if (d[u] + e.w < d[e.to]) {
                d[e.to] = d[u] + e.w;
                pq.push({d[e.to], e.to});
            }
        }
    }
    long long ans = 0;
    for (int j = 1; j <= n; ++j) {
        if (d[j] == INF) ans += 1LL * j * 1000000000LL;
        else ans += 1LL * j * (d[j] - h[s] + h[j]);
    }
    return ans;
};''', "单源 Dijkstra 与还原")],
      [P("不可达点（<code>d[j] == INF</code>）必须直接代入 10&sup9;，绝不能再减 <code>h[s]</code> 加 <code>h[j]</code>；答案累加项达 3000 &times; 3000 &times; 10&sup9; &approx; 10&sup1;&sup6;，必须开 <code>long long</code>。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Edge { int to; long long w; };
const long long INF = 4e18;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<vector<Edge>> adj(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v; long long w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
    }
    for (int i = 1; i <= n; ++i) adj[0].push_back({i, 0});

    vector<long long> h(n + 1, INF);
    vector<int> cnt(n + 1, 0), inQ(n + 1, 0);
    queue<int> q;
    h[0] = 0; inQ[0] = 1; q.push(0);
    while (!q.empty()) {
        int u = q.front(); q.pop(); inQ[u] = 0;
        for (auto &e : adj[u]) {
            if (h[u] + e.w < h[e.to]) {
                h[e.to] = h[u] + e.w;
                cnt[e.to] = cnt[u] + 1;
                if (cnt[e.to] >= n + 1) {
                    cout << -1 << '\n';
                    return 0;
                }
                if (!inQ[e.to]) { inQ[e.to] = 1; q.push(e.to); }
            }
        }
    }

    for (int u = 1; u <= n; ++u)
        for (auto &e : adj[u])
            e.w += h[u] - h[e.to];

    vector<long long> d(n + 1);
    for (int s = 1; s <= n; ++s) {
        fill(d.begin(), d.end(), INF);
        priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
        d[s] = 0; pq.push({0, s});
        while (!pq.empty()) {
            auto [du, u] = pq.top(); pq.pop();
            if (du != d[u]) continue;
            for (auto &e : adj[u]) {
                if (d[u] + e.w < d[e.to]) {
                    d[e.to] = d[u] + e.w;
                    pq.push({d[e.to], e.to});
                }
            }
        }
        long long ans = 0;
        for (int j = 1; j <= n; ++j) {
            if (d[j] == INF) ans += 1LL * j * 1000000000LL;
            else ans += 1LL * j * (d[j] - h[s] + h[j]);
        }
        cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("SPFA 部分最坏 O(nm)，n 遍 Dijkstra 为 O(nm log m)，空间 O(n + m)，轻松在 1 秒内通过 n=3000, m=6000。")])],
    [P("竞赛用法：全源最短路选型表——n &le; 400 无脑 Floyd；n &gt; 400 且边权非负直接 n 遍 Dijkstra；n &gt; 400 且有负权边上 Johnson。")],
    cover="覆盖：洛谷 P5905 / Johnson 全源最短路",
    tags=["模型：Johnson 全源最短路", "O(nm log m)", "坑：n+1 个点判负环"],
))

# ================================================================ 主题 3：一般图最长路（轻量变体：INTRO → WALK）
SEC.append(INTRO(
    "最长路问题：DAG 拓扑 DP 与 SPFA 最长路的适用分界",
    what=[P(
        "求从 s 到 t 的最大权路径分两种情况：若要求“不能重复经过点（简单最长路）”，一般图是 NP-Hard 问题；若允许重复走点（或图本身无正权环），则等价于把所有边权取相反数求最短路，或直接把松弛方向改为 <code>dist[u] + w &gt; dist[v]</code>。"
    )],
    can=[L([
        "<b>有向无环图（DAG）最长路</b>：按拓扑序线性 DP，严格 O(n + m)，注意只有从起点 s 可达的点才允许向外转移；",
        "<b>一般有向图最长路 / 判正环</b>：直接用 SPFA 把 <code>dist</code> 初始化为 <code>-INF</code>，遇到 <code>dist[u] + w &gt; dist[v]</code> 松弛，<code>cnt[v] &gt;= n</code> 判定可达正环。",
    ])],
    frame=[
        C(r'''// SPFA 求一般有向图单源最长路骨架
fill(dist.begin(), dist.end(), -INF);
dist[s] = 0; q.push(s); inQ[s] = 1;
while (!q.empty()) {
    int u = q.front(); q.pop(); inQ[u] = 0;
    for (auto [v, w] : adj[u])
        if (dist[u] + w > dist[v]) {
            dist[v] = dist[u] + w;
            if (!inQ[v]) { inQ[v] = 1; q.push(v); }
        }
}''', "SPFA 最长路骨架"),
        T(["图类型", "推荐算法与常见陷阱"], [
            ["DAG（无环）", "拓扑排序 O(n+m) 或 SPFA；拓扑法切忌把非起点的 0 入度点也设 dist=0"],
            ["有环但无正环", "SPFA 最长路（或边权取负求最短路），严禁使用 Dijkstra（即便原权全正，取负后也是负权）"],
            ["可能有正环", "SPFA 同步维护 cnt[v] = cnt[u] + 1 &ge; n 拦截无限增大"],
        ]),
    ],
    cover="覆盖：最长路模型 / DAG 与一般图选型",
))

SEC.append(WALK(
    "用法 · 最长路落地：带负权边的 1 到 n 最长路",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1807" target="_blank" rel="noopener">洛谷 P1807 最长路</a> <span class="badge diff">普及/提高-</span> —— 给定 n &le; 1500 点、m &le; 5 &times; 10&sup4; 边的有向无环图（边权 |w| &le; 10&sup5; 可为负，可能有重边），求 1 到 n 的最长路长度，不可达输出 -1。')],
    [("① 避开“非 1 号 0 入度点污染”的两种写法",
      [C(r'''const long long NEG_INF = -4e18;
vector<long long> dist(n + 1, NEG_INF);
vector<int> inQ(n + 1, 0);
queue<int> q;
dist[1] = 0; inQ[1] = 1; q.push(1);
while (!q.empty()) {
    int u = q.front(); q.pop(); inQ[u] = 0;
    for (auto [v, w] : adj[u]) {
        if (dist[u] + w > dist[v]) {
            dist[v] = dist[u] + w;
            if (!inQ[v]) { inQ[v] = 1; q.push(v); }
        }
    }
}''', "仅从 1 扩散的 SPFA 最长路")],
      [P("本题边权可为负，所以不可达标记必须设极小值 <code>-4e18</code> 而非 0（因为合法最长路本身可能是负数）；从 1 出发扩散天然不会把其他 0 入度连通块混入答案。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, long long>>> adj(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v; long long w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
    }
    const long long NEG_INF = -4e18;
    vector<long long> dist(n + 1, NEG_INF);
    vector<int> inQ(n + 1, 0);
    queue<int> q;
    dist[1] = 0; inQ[1] = 1; q.push(1);
    while (!q.empty()) {
        int u = q.front(); q.pop(); inQ[u] = 0;
        for (auto [v, w] : adj[u]) {
            if (dist[u] + w > dist[v]) {
                dist[v] = dist[u] + w;
                if (!inQ[v]) { inQ[v] = 1; q.push(v); }
            }
        }
    }
    if (dist[n] == NEG_INF) cout << -1 << '\n';
    else cout << dist[n] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("注意若最终 <code>dist[n] == NEG_INF</code> 输出 -1，即使实际最长路恰好等于 -1 也仍输出 -1；DAG 上该写法同样极稳，若换拓扑排序必须加 <code>if (dist[u] != NEG_INF)</code> 判断。")])],
    [P("竞赛用法：求最长路绝对不要用大根堆 Dijkstra！哪怕所有边权都是正数，大根堆也会在存在环或长短边交替时提前锁定次优值。")],
    cover="覆盖：最长路 / 洛谷 P1807",
    tags=["模型：最长路", "O(nm) / DAG O(n+m)", "坑：不可达不能设 0"],
    think=[
        ("如果一张全正权无环图求最长路，把堆优化 Dijkstra 的小根堆改成大根堆，能否保证算出正确最长路？",
         "结论：不能，即使是无环全正权图，大根堆 Dijkstra 也会算错！理由：设 1&rarr;2 权 10、1&rarr;3 权 1、3&rarr;2 权 100，大根堆先弹出 dist[2]=10 并把 2 标记为已确定，之后才处理 3&rarr;2 使 2 的真实最长路达到 101，但 2 已被锁定或需反复重入队导致失去多项式界。常见错路：把最短路和最长路当成对称问题直接把 priority_queue 反向。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（Johnson 判负环阈值差 1）：</b>加入超级源 0 后图上共有 n + 1 个点，最长简单路径可达 n 条边，判负环条件必须写 <code>cnt[v] &gt;= n + 1</code>，写成 <code>&gt;= n</code> 会在长链数据上误报 -1。",
    "<b>错 2（不可达点误做势能还原）：</b>Johnson 中对 <code>d[j] == INF</code> 的不可达点若照样计算 <code>d[j] - h[s] + h[j]</code>，不但数值错误，还可能让 <code>INF + h[j]</code> 直接溢出 <code>long long</code>。",
    "<b>错 3（最长路把不可达初始化为 0）：</b>当图里存在负权边时，1 到 n 的合法最长路完全可能是负数，若把 <code>dist</code> 初始化为 0，所有负权转移都会被 <code>0</code> 挡住导致 WA，必须初始化为 <code>-4e18</code>。",
    "<b>错 4（正权图偷懒用 SPFA）：</b>正权最短路与分层图最短路（如挑战 2）只要边权非负，一律优先堆优化 Dijkstra；SPFA 仅在出现负权边、判负环或差分约束时登场。",
]))

SEC.append(REPRO(
    "合上页面，分别默写“路径边数法 SPFA 判负环”和“Johnson 势能重赋权全源最短路”，造一张 n=8 的含负边有向图，用 Floyd 暴力跑出答案与 Johnson 对拍 500 组。",
    "刻意把 Johnson 的 <code>cnt[v] &gt;= n + 1</code> 改成 <code>&gt;= n</code>，构造一条 1 &rarr; 2 &rarr; ... &rarr; n 权全为 -1 的无环链，观察误判负环的触发过程。",
))

M = MATH("数学补给：势能函数与 SPFA 最坏复杂度构造", [
    P("Johnson 的势能函数 h 实际上是线性规划的对偶可行解：只要存在向量 h 满足对所有边 (u, v) 有 <code>h[v] - h[u] &le; w(u, v)</code>，重赋权 <code>w' = w + h[u] - h[v]</code> 就处处非负；而由第 65 节的差分约束定理可知，这样的势能 h 存在当且仅当原图不含负环。"),
    P("内存与操作量估算：在 P5905 中 n = 3000, m = 6000，邻接表仅占约 200 KB；n 遍堆优化 Dijkstra 总操作量约 n(n + m) log m &approx; 3000 &times; 9000 &times; 13 &approx; 3.5 &times; 10&sup8; 次轻量堆操作（实际常因提前跳过陈旧堆元素更快），而 Floyd 的 n&sup3; = 2.7 &times; 10&sup1;&sup0; 会超时百倍。"),
])

CHECK = [
    "能口述 SPFA 路径边数法判负环的原理，并准确区分“单源可达负环”与“全图存在负环”的初始化差异。",
    "能独立写出 Johnson 的三段流程（超级源 SPFA &rarr; 重赋权 &rarr; n 遍 Dijkstra 还原）并用望远镜相消解释正确性。",
    "能识别一般图最长路不能用大根堆 Dijkstra 的反例，并会在正权图上果断切换回 Dijkstra 或分层图 Dijkstra。",
]

CH1 = CH(
    "拉近距离", "P2136", "提高+/省选-", "https://www.luogu.com.cn/problem/P2136",
    [P("给定 n &le; 1000 个点、m &le; 10&sup4; 条有向边 (s, t, w)，经过该边会让总距离减少 w（即等价于有向边权为 -w）。"
       "允许从 1 号点走到 n 号点，也允许从 n 号点走到 1 号点，求最小总距离；若能通过负环让距离无限减小，输出 <code>Forever love</code>。")],
    sample="输入：\n3 3\n1 2 3\n2 3 4\n3 1 -8\n\n输出：\n-7",
    hint=[
        "把“距离减少 w”转化为边权 -w 后，本质是带负权边的单源最短路与判负环问题。",
        "题目同时允许 1 &rarr; n 和 n &rarr; 1 两个方向，需要分别以 1 和 n 为起点各跑一遍 SPFA。",
    ],
    idea=[
        "每条输入 (s, t, w) 建有向边 s &rarr; t，权值为 -w。",
        "分别从起点 1 和起点 n 各执行一次边数法 SPFA：若任一次检测到可达负环，直接输出 Forever love；否则输出 min(dist_1[n], dist_n[1])。",
        "时间复杂度 O(nm)，空间复杂度 O(n + m)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long INF = 4e18;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, long long>>> adj(n + 1);
    for (int i = 0; i < m; ++i) {
        int s, t; long long w;
        cin >> s >> t >> w;
        adj[s].push_back({t, -w});
    }

    auto spfa = [&](int src, int dst, long long &ans) -> bool {
        vector<long long> dist(n + 1, INF);
        vector<int> cnt(n + 1, 0), inQ(n + 1, 0);
        queue<int> q;
        dist[src] = 0; inQ[src] = 1; q.push(src);
        while (!q.empty()) {
            int u = q.front(); q.pop(); inQ[u] = 0;
            for (auto [v, w] : adj[u]) {
                if (dist[u] + w < dist[v]) {
                    dist[v] = dist[u] + w;
                    cnt[v] = cnt[u] + 1;
                    if (cnt[v] >= n) return true; // 发现可达负环
                    if (!inQ[v]) { inQ[v] = 1; q.push(v); }
                }
            }
        }
        ans = dist[dst];
        return false;
    };

    long long d1 = INF, d2 = INF;
    if (spfa(1, n, d1) || spfa(n, 1, d2)) {
        cout << "Forever love\n";
    } else {
        cout << min(d1, d2) << '\n';
    }
    return 0;
}''',
    explain=[
        ("adj[s].push_back({t, -w});", "距离减少 w 即边权取 -w，注意题中 w 本身也可为负数，取反后正负自动翻转"),
        ("spfa(1, n, d1) || spfa(n, 1, d2)", "双向任选其一，两次调用分别检测 1 出发与 n 出发的负环与最短路"),
    ],
    pitfalls=[
        "漏掉从 n 到 1 的方向，只跑了一遍 SPFA(1)。",
        "忘记把边权取相反数，或在更严谨的题目中需额外确认负环确实能到达终点（本题数据保证单源可达负环即输出 Forever love）。",
    ],
)

CH2 = CH(
    "[JLOI2011] 飞行路线", "P4568", "提高+/省选-", "https://www.luogu.com.cn/problem/P4568",
    [P("给定 n &le; 10&sup4; 个城市（编号 0 ~ n-1）、m &le; 5 &times; 10&sup4; 条无向航线及花费 c &ge; 0，起点 s、终点 t。"
       "最多可将 k &le; 10 次航线花费免费变为 0，求从 s 到 t 的最小总花费。")],
    sample="输入：\n5 6 1\n0 4\n0 1 5\n1 2 5\n2 3 5\n3 4 5\n2 3 3\n0 2 100\n\n输出：\n8",
    hint=[
        "把“当前所在城市 u”和“已经用掉的免费次数 j”合在一起看成一个图上状态 (u, j)。",
        "原图边权全非负，在扩展后的分层图上边权依然全非负，应该选哪种最短路算法？",
    ],
    idea=[
        "建 k + 1 层图，状态 (u, j)（0 &le; j &le; k）表示到达城市 u 且恰用了 j 次免费机会。",
        "对每条无向边 (u, v, w)：同层连权 w 的边 (u, j) &harr; (v, j)；相邻层连权 0 的免费单向边 (u, j) &rarr; (v, j+1) 与 (v, j) &rarr; (u, j+1)。实际编码无需显式复制邻接表，在 Dijkstra 转移时直接讨论“不用免费”和“用一次免费”即可。",
        "在总点数 n(k+1) &le; 1.1 &times; 10&sup5; 上跑堆优化 Dijkstra，答案为 min<sub>0 &le; j &le; k</sub> dist[t][j]，复杂度 O(mk log(nk))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct State {
    int d, u, used;
    bool operator>(const State &o) const { return d > o.d; }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, k, s, t;
    cin >> n >> m >> k >> s >> t;
    vector<vector<pair<int, int>>> adj(n);
    for (int i = 0; i < m; ++i) {
        int a, b, c;
        cin >> a >> b >> c;
        adj[a].push_back({b, c});
        adj[b].push_back({a, c});
    }

    const int INF = 1e9;
    vector<vector<int>> dist(n, vector<int>(k + 1, INF));
    priority_queue<State, vector<State>, greater<State>> pq;
    dist[s][0] = 0;
    pq.push({0, s, 0});

    while (!pq.empty()) {
        auto [d, u, j] = pq.top();
        pq.pop();
        if (d != dist[u][j]) continue;
        for (auto [v, w] : adj[u]) {
            if (d + w < dist[v][j]) {
                dist[v][j] = d + w;
                pq.push({dist[v][j], v, j});
            }
            if (j < k && d < dist[v][j + 1]) {
                dist[v][j + 1] = d;
                pq.push({dist[v][j + 1], v, j + 1});
            }
        }
    }

    int ans = INF;
    for (int j = 0; j <= k; ++j) ans = min(ans, dist[t][j]);
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("if (j < k && d < dist[v][j + 1])", "隐式分层转移：使用 1 次免费机会跨入第 j+1 层，边权为 0，省去 k 倍建图内存"),
        ("for (int j = 0; j <= k; ++j) ans = min(ans, dist[t][j]);", "当最短路径边数少于 k 时，答案落在 j &lt; k 的某层，不能只输出 dist[t][k]"),
    ],
    pitfalls=[
        "只输出 dist[t][k]：当 s 到 t 的边数本身小于 k（甚至 s == t）时，dist[t][k] 仍为 INF 会 WA。",
        "本题城市编号从 0 到 n - 1，数组初始化或读入边界别按 1-based 写越界。",
    ],
)

LESSONS = [LESSON(
    64, "最短路进阶：SPFA 判负环、优化与 Johnson 全源最短路",
    "掌握 SPFA 边数法判负环与 SLF/LLL 边界、Johnson 势能重赋权全源最短路，以及一般图最长路与分层图最短路建模。",
    75, ["SPFA", "负环", "Johnson", "最长路"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 最短路 / SPFA / Johnson", "《算法竞赛进阶指南》图论 · 最短路扩展"],
)]
