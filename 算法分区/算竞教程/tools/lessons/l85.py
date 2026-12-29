# -*- coding: utf-8 -*-
"""第 85 节 · 网络流（二）：最小费用最大流（SPFA / Primal-Dual / zkw）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "当网络中的每条边除了容量 <code>cap</code> 外还附带单位流量费用 <code>cost</code>，我们需要在流量达到最大的前提下最小化总费用，即<b>最小费用最大流（MCMF）</b>。"
    "本节按「SSP 连续最短路与 SPFA 费用流 → Primal-Dual 势能 Dijkstra 与 zkw 多路增广」两条主线，讲透负权反向边、防卡势能重标号以及最大费用与分配运输建模。"
))
SEC.append(Q(
    "反向边费用必须取负才能在退流时退还费用；只要沿当前残量网的最短费用路增广，就不会引入负费用环，从而始终保持当前流量下的费用最优。"
))

# ================================================================ 主题 1：最小费用最大流与 SSP（SPFA 版）
SEC.append(INTRO(
    "最小费用最大流与 SSP 算法：反向边负费用与 SPFA 增广",
    what=[P(
        "在有向网络 <code>G = (V, E)</code> 中，每条边 <code>e = (u, v)</code> 有容量 <code>cap(e)</code> 与单位流量费用 <code>cost(e)</code>，流过 <code>f</code> 单位产生费用 <code>f &times; cost(e)</code>。"
        "<b>最小费用最大流（MCMF）</b>要求在总流量 <code>|f|</code> 最大的所有可行流中，最小化总费用 <code>&sum; f(e) &middot; cost(e)</code>。"
        "<b>连续最短路算法（SSP, Successive Shortest Path）</b>的策略是：每轮把边权视为单位费用，在残量网络中寻找从 <code>S</code> 到 <code>T</code> 的<b>最短费用路</b>并沿该路推流，直到 <code>S</code> 无法到达 <code>T</code>。"
    )],
    can=[L([
        "<b>SSP（SPFA 实现）</b>：直接支持负权反向边（以及无负环的初始负权边），每轮 SPFA 找最短路并推流，时间复杂度 <code>O(F &middot; m)</code>（最坏 <code>O(F &middot; nm)</code>，<code>F</code> 为增广次数）；",
        "<b>支持最大费用最大流</b>：只需将所有原边费用取相反数 <code>-cost</code>（反向边对应 <code>+cost</code>），跑最小费用最大流后对结果取反（前提是原图无正费用环）。",
    ])],
    frame=[
        C(r'''struct Edge { int to, nxt; long long cap, cost; } e[MAXM * 2];
int head[MAXN], preV[MAXN], preE[MAXN], tot = 1;
long long dis[MAXN], incf[MAXN];
bool inq[MAXN];

void addEdge(int u, int v, long long cap, long long cost) {
    e[++tot] = {v, head[u], cap, cost};  head[u] = tot; // 正向边：+cost
    e[++tot] = {u, head[v], 0,  -cost};  head[v] = tot; // 反向边：-cost（退流退费）
}''', "费用流建边与 SSP 核心数组"),
        T(["数组 / 字段", "含义与注意事项"], [
            ["<code>e[i].cost</code>", "正向边存 <code>+c</code>，成对反向边存 <code>-c</code>，使退流时自动扣回多付费用"],
            ["<code>dis[u]</code>", "当前残量网络中 <code>S → u</code> 的最小单位费用和，初始化为 <code>INF</code>"],
            ["<code>preV[u], preE[u]</code>", "SPFA 松弛时记录前驱点与入边编号，用于从 <code>T</code> 回溯整条增广路"],
            ["<code>incf[u]</code>", "沿最短路到达 <code>u</code> 的瓶颈残量，回溯时统一推流 <code>f = incf[T]</code>"],
        ]),
        DIAG("steps", cap="SSP 费用流单轮增广流程", items=[
            "反向边费用取负：addEdge 存 (+c, -c)",
            "SPFA 求残量网最短费用路 dis[T]",
            "沿 preE[] 回溯推流 f = incf[T]",
            "累加 maxFlow += f，minCost += f * dis[T]",
        ]),
    ],
    cover="覆盖：MCMF 定义 / 负费用反向边 / SSP 骨架",
    think=[
        ("如果题目只求「最小费用可行流」（不强制流量最大，允许中途提前停下），SSP 应该在什么条件提前退出？",
         "结论：在每轮找到最短路后，只要发现 dis[T] >= 0 就可以立刻结束增广。理由：SSP 每轮得到的最短路单位费用 dis[T] 单调不降（推流不会使后续最短路变短）；当 dis[T] &lt; 0 时多推 1 单位流可以让总费用继续严格下降，而一旦 dis[T] &gt;= 0，继续推流只会让费用增加或不变。常见错路：跑完最大流才输出费用，把本来可以省掉的正费用流量也强行推了过去。"),
    ],
))

SEC.append(DERIVE(
    "SSP 正确性的核心推导：为什么沿最短路推流一定不会产生负环",
    [P("问题：费用流把反向边权设成 <code>-cost</code>，而带有负权边的图可能出现负费用环。只要残量网络里不存在负环，当前流才是最优的——我们如何保证每轮推流后都不产生新的负环？")],
    [("① 消圈定理（最优性充要条件）",
      [P("一个流量为 <code>k</code> 的可行流是所有同流量可行流中费用最小的，<b>当且仅当</b>其残量网络中不存在总费用为负的有向环（负环）。"
         "因为若存在负环，沿负环循环推流不改变任何点的流量守恒与总流量 <code>k</code>，却能严格降低总费用；反之若两流流量相同，其差必可分解为若干有向环。")],
      [P("验证：若图中有 <code>S→1(cost 1)→T(cost 5)</code> 与 <code>S→2(cost 2)→T(cost 2)</code>，若先推上面的路（费用 6），残量网出现负环 <code>S→2→T→1→S</code>（总费用 2+2-5-1 = -2），说明当前 1 单位流并非最便宜。")]),
     ("② 数学归纳法：最短路增广保持无负环",
      [P("假设增广前残量网络无负环，则最短路 <code>dis[u]</code> 良好定义，且对任意残量边 <code>(u, v)</code> 满足三角不等式 <code>dis[v] &le; dis[u] + cost(u, v)</code>。"
         "对于本轮最短路上的边 <code>(u, v)</code>，必有 <code>dis[v] = dis[u] + cost(u, v)</code>，因此推流新激活的反向边 <code>(v, u)</code> 满足 <code>dis[u] = dis[v] + (-cost(u, v))</code>，仍然满足三角不等式！"
         "把环上所有边的不等式相加，环上势能差全部抵消，即得任意环总费用 <code>&sum; cost &ge; 0</code>，绝不产生负环。")],
      [P("验证：由于始终无负环，每一轮得到的最短路长度 <code>dis[T]</code> 单调不降；总流量达到最大时残量网无负环，由消圈定理必为最小费用最大流。")])],
    [P("结论：只要初始网络无负环，SSP 每轮沿最短路推流都保持残量网络无负环，从而既保证最终答案严格最优，又保证 <code>dis[T]</code> 单调不降。")],
    cover="覆盖：消圈定理 / 最短路增广无负环归纳证明",
    think=[
        ("如果原图初始就包含负费用环（例如上下界费用流或特殊建模），还能直接跑 SSP 吗？",
         "结论：不能直接跑 SSP，SPFA 会陷入死循环或无法正确给出最短路。理由：SSP 的归纳起点要求「初始零流对应的残量网络不含负环」；若原图有负环，必须先通过消圈或把负权边强制满流（类似上下界网络流中对每条负权边先流满容量再连反向正权边，并用超级源汇补齐盈亏）把负权转化为非负权，再跑最小费用最大流。常见错路：直接把带负环的原图扔进 SPFA，结果程序 TLE 或溢出。"),
    ],
))

SEC.append(WALK(
    "费用流落地：SPFA 连续最短路（SSP）模板",
    [P('例题 · 【模板】最小费用最大流 · <a href="https://www.luogu.com.cn/problem/P3381" target="_blank" rel="noopener">洛谷 P3381</a> <span class="badge diff">提高+/省选-</span> —— 给定 <code>n</code> 个点、<code>m</code> 条有向边的网络，源点 <code>s</code>、汇点 <code>t</code>，每条边有容量 <code>w</code> 和非负单位费用 <code>c</code>，求最大流与最小总费用。<code>1 &le; n &le; 5000</code>，<code>1 &le; m &le; 50000</code>。')],
    [("① SPFA 寻找最小费用增广路",
      [C(r'''bool spfa() {
    fill(dis + 1, dis + n + 1, INF);
    memset(inq, 0, sizeof(inq));
    queue<int> q;
    dis[S] = 0; incf[S] = INF; inq[S] = true;
    q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        inq[u] = false;
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && dis[v] > dis[u] + e[i].cost) {
                dis[v] = dis[u] + e[i].cost;
                incf[v] = min(incf[u], e[i].cap);
                preV[v] = u; preE[v] = i;
                if (!inq[v]) { inq[v] = true; q.push(v); }
            }
        }
    }
    return dis[T] < INF;
}''', "SPFA 求最短费用路与瓶颈流量")],
      [P("每次松弛必须同时判断 <code>e[i].cap &gt; 0</code> 与严格小于 <code>dis[v] &gt; dis[u] + e[i].cost</code>，防止 0 费用环引起反复入队死循环。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 5005;
const int MAXM = 50005;
const long long INF = (1LL << 60);

struct Edge { int to, nxt; long long cap, cost; } e[MAXM * 2];
int head[MAXN], preV[MAXN], preE[MAXN], tot = 1;
long long dis[MAXN], incf[MAXN];
bool inq[MAXN];
int n, m, S, T;

void addEdge(int u, int v, long long cap, long long cost) {
    e[++tot] = {v, head[u], cap, cost};  head[u] = tot;
    e[++tot] = {u, head[v], 0,  -cost};  head[v] = tot;
}

bool spfa() {
    fill(dis + 1, dis + n + 1, INF);
    memset(inq, 0, sizeof(inq));
    queue<int> q;
    dis[S] = 0; incf[S] = INF; inq[S] = true;
    q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        inq[u] = false;
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && dis[v] > dis[u] + e[i].cost) {
                dis[v] = dis[u] + e[i].cost;
                incf[v] = min(incf[u], e[i].cap);
                preV[v] = u; preE[v] = i;
                if (!inq[v]) { inq[v] = true; q.push(v); }
            }
        }
    }
    return dis[T] < INF;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> S >> T;
    for (int i = 0; i < m; i++) {
        int u, v; long long w, c;
        cin >> u >> v >> w >> c;
        addEdge(u, v, w, c);
    }
    long long maxFlow = 0, minCost = 0;
    while (spfa()) {
        long long f = incf[T];
        maxFlow += f;
        minCost += f * dis[T];
        for (int u = T; u != S; u = preV[u]) {
            int id = preE[u];
            e[id].cap -= f;
            e[id ^ 1].cap += f;
        }
    }
    cout << maxFlow << ' ' << minCost << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P3381）")],
      [P("单轮回溯沿 <code>preV / preE</code> 更新正反向边残量；时间复杂度 <code>O(F &middot; m)</code>，适合作为费用流快速起手模板。")])],
    [P("竞赛用法：点数边数不大且无专门卡 SPFA 数据时，SSP-SPFA 最短最好写；遇到卡 SPFA 网格图或稠密图时切换下方 Primal-Dual 或 zkw 多路增广。")],
    cover="覆盖：洛谷 P3381 / SPFA 费用流模板",
    tags=["模型：最小费用最大流", "SPFA SSP", "坑：反向边费用取负"],
    think=[
        ("在 SSP 回溯更新流量的循环中，为什么有时把 incf[T] 直接拿来推流在有重边或环时也绝不会出错？",
         "结论：因为 SPFA 记录的 preV / preE 构成的是一棵以 S 为根的最短路树，回溯路径一定是简单路径，不会重复经过同一条边。理由：只要残量网络无负环且松弛采用严格小于（dis[v] &gt; dis[u] + cost），就不可能形成任何前驱环，从而从 T 沿 preV 必能有限步回到 S，且路径上各边残量互不干扰，瓶颈恰为 incf[T]。常见错路：若松弛写成 >=，0 费用环会让 preV 指向自己形成死循环。"),
    ],
))

# ================================================================ 主题 2：Primal-Dual 势能 Dijkstra 与 zkw 费用流
SEC.append(INTRO(
    "Primal-Dual 原始对偶与 zkw 费用流：防卡 Dijkstra 与多路增广",
    what=[P(
        "SPFA 在网格图等专门构造的数据上可能退化到 <code>O(nm)</code> 每轮，因此竞赛中常备两种进阶提速方案："
        "<b>Primal-Dual（原始对偶）费用流</b>借鉴 Johnson 全源最短路思想，给每个点维护势能 <code>h[u]</code>，令重赋权 <code>w'(u, v) = cost(u, v) + h[u] - h[v] &ge; 0</code>，从而每轮都能稳定跑 <code>O(m log n)</code> 的 <b>Dijkstra</b>；"
        "<b>zkw / Dinic 式多路增广费用流</b>则把每次 SPFA 算出的最短路视作分层图（只走满足 <code>dis[v] == dis[u] + cost</code> 的紧边），一轮 DFS 同时推出多条等费用最短路。"
    )],
    can=[L([
        "<b>Primal-Dual 费用流</b>：单轮严格 <code>O(m log n)</code>，总复杂度 <code>O(F &middot; m log n)</code>，彻底免疫卡 SPFA 数据；若原图有初始负权边（如求最大费用取反），仅在开局跑 <b>1 次 SPFA</b> 初始化势能 <code>h[]</code>，后续全部跑 Dijkstra；",
        "<b>zkw / Dinic 多路增广费用流</b>：在等权最短路极多的二分图、网格图与稠密匹配题中减少大量重复最短路计算，常数极小（需维护 <code>vis[]</code> 防止 0 费用环死递归）。",
    ])],
    frame=[
        C(r'''// Primal-Dual 核心：重赋非负边权跑 Dijkstra，增广前累加势能
long long w = e[i].cost + h[u] - h[v]; // 恒 >= 0
if (e[i].cap > 0 && dis[v] > dis[u] + w) { ... }
// 本轮 Dijkstra 结束后更新势能并算真实费用：
for (int i = 0; i <= T; i++) if (dis[i] < INF) h[i] += dis[i];
minCost += f * h[T]; // 因 h[S] 恒为 0，h[T] 即当前真实最短路费用''', "Primal-Dual 势能维护核心"),
        DIAG("flow", cap="Primal-Dual 势能 Dijkstra 费用流完整执行流程", items=[
            {"q": "原图初始存在负权边？", "yes": "先跑 1 次 SPFA 求初始势能 h[]", "no": "直接令 h[0..T] = 0"},
            {"c": "w = e[i].cost + h[u] - h[v];", "t": "按非负重赋权跑堆优化 Dijkstra 求 dis[]"},
            {"q": "dis[T] == INF？", "yes": "无增广路，输出 maxFlow 与 minCost", "no": "对所有可达点更新 h[i] += dis[i]"},
            {"c": "minCost += f * h[T];", "t": "沿 preE[] 回溯推流 f 并更新正反向残量"},
        ]),
        DIAG("compare", cap="三种费用流实现方案选型对比",
             left=("SPFA 费用流（SSP / zkw）", [
                 "单路 SPFA：代码最短，约 35 行，通用入门",
                 "zkw 多路增广：SPFA + DFS 沿紧边同时推多路",
                 "等权路多时 zkw 常数极佳，需 vis[] 防 0 环",
                 "短板：最坏单轮可被构造图卡成 O(nm)",
             ]),
             right=("Primal-Dual（势能 Dijkstra）", [
                 "每轮稳定 O(m log n)，完全不怕卡 SPFA",
                 "原图有负权边时仅需开局 SPFA 一次算 h[]",
                 "增广后 h[i] += dis[i] 自动维持新反向边非负",
                 "短板：代码略长，极稀疏随机图略慢于 zkw",
             ])),
    ],
    cover="覆盖：Primal-Dual 势能重赋权 / zkw 多路增广 / 三方案对比",
    think=[
        ("Primal-Dual 跑完一轮 Dijkstra 后，更新势能 h[i] += dis[i] 时为什么要判断 if (dis[i] < INF)？",
         "结论：如果不加判断直接把 INF 加到 h[i] 上，后续计算 h[u] - h[v] 极易发生 long long 溢出或制造非法负边权。理由：本轮不可达的节点 dis[i] 仍为 INF，连续几轮累加就会超过 LLONG_MAX；并且不可达点不可能连出指向可达点的残量边（否则反向推导矛盾），保持其旧势能或仅更新可达点即可维持所有有效残量边重赋权非负。常见错路：直接无条件写 h[i] += dis[i] 导致几轮之后溢出成负数，触发 Dijkstra 死循环或 WA。"),
    ],
))

SEC.append(DERIVE(
    "Primal-Dual 势能不变量的推导：为什么新激活的反向边重赋权仍 ≥ 0",
    [P("问题：Dijkstra 严禁出现负权边，而每轮增广都会激活费用为 <code>-cost</code> 的反向边。为何每次只做 <code>h[i] += dis[i]</code>，就能让下一轮所有残量边（含新激活的反向边）重赋权统统非负？")],
    [("① 旧残量边在新势能下保持非负",
      [P("设本轮 Dijkstra 求得重赋权下的最短路为 <code>dis[u]</code>，则对任意可达的旧残量边 <code>(u, v)</code>，由最短路三角不等式有 <code>dis[v] &le; dis[u] + cost(u, v) + h[u] - h[v]</code>。"
         "移项得 <code>cost(u, v) + (h[u] + dis[u]) - (h[v] + dis[v]) &ge; 0</code>，即令 <code>h'[x] = h[x] + dis[x]</code> 后，所有旧残量边的新重赋权依然非负！")],
      [P("验证：若 <code>h[u]=0, h[v]=0, cost=5</code>，本轮求得 <code>dis[u]=2, dis[v]=4</code>，更新后 <code>h'[u]=2, h'[v]=4</code>，新边权 <code>5 + 2 - 4 = 3 &ge; 0</code>。")]),
     ("② 新激活的反向边重赋权恰好为 0",
      [P("本轮增广仅沿着最短路上的边 <code>(u, v)</code> 推流，这些边满足等式 <code>dis[v] = dis[u] + cost(u, v) + h[u] - h[v]</code>，移项即 <code>h'[v] - h'[u] = cost(u, v)</code>。"
         "因此新激活的反向边 <code>(v, u)</code>（原费用 <code>-cost(u, v)</code>）的新重赋权为 <code>-cost(u, v) + h'[v] - h'[u] = 0 &ge; 0</code>！")],
      [P("验证：此外因为 <code>h[S]</code> 始终为 <code>0</code>，任何 <code>S → T</code> 路径的重赋权之和加上 <code>h[T] - h[S]</code> 恰等于真实费用之和，所以每轮真实最短路费用就是更新后的 <code>h[T]</code>。")])],
    [P("结论：势能更新 <code>h[i] += dis[i]</code> 同时保证了「所有残量边重赋权非负」与「<code>h[T]</code> 等于当前真实最短路费用」两条不变量，使 Dijkstra 可持续运行到最大流结束。")],
    cover="覆盖：Primal-Dual 重赋权非负归纳证明 / 真实费用公式",
    think=[
        ("如果在一张初始包含负权边（但无负环）的图中直接令 h[] = 0 而不先跑一次 SPFA 初始化，会发生什么？",
         "结论：第一轮 Dijkstra 就会面对负权边，可能提前锁死非最优距离，导致增广出次优路径甚至破坏势能不变量产生死循环或 WA。理由：Primal-Dual 的归纳基础要求初始势能满足对每条残量边都有 cost(u, v) + h[u] - h[v] >= 0；只有所有原边非负时 h[] = 0 才满足条件，存在初始负权边（例如最大费用流取反）时必须先跑一遍 SPFA 计算初始 h[]。常见错路：求最大费用流把边权取负后仍省略初始 SPFA，结果小样例全错。"),
    ],
))

SEC.append(WALK(
    "用法 · Primal-Dual 解决带权二分图最小/最大分配",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4014" target="_blank" rel="noopener">洛谷 P4014 分配问题</a> <span class="badge diff">提高+/省选-</span> —— <code>n</code> 件工作分配给 <code>n</code> 个人（一一对应），第 <code>i</code> 人做第 <code>j</code> 件工作的效益为 <code>c[i][j]</code>，分别求总效益的最小值与最大值。<code>1 &le; n &le; 100</code>，<code>0 &le; c[i][j] &le; 100</code>。')],
    [("① 最小与最大效益共用 Primal-Dual 封装",
      [C(r'''// 建图：S=0，人 1..n，工作 n+1..2n，T=2n+1
// sign = +1 求最小效益；sign = -1 把边权取反求最大效益（需 SPFA 初始势能）
for (int i = 1; i <= n; i++) {
    addEdge(S, i, 1, 0);
    addEdge(n + i, T, 1, 0);
    for (int j = 1; j <= n; j++) addEdge(i, n + j, 1, sign * c[i][j]);
}''', "双目标费用流构图")],
      [P("当 <code>sign = -1</code> 时边权非正（无负环），开局跑 1 次 SPFA 求出初始势能 <code>h[]</code> 后，后续全部增广均由非负权 Dijkstra 完成。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 210;
const int MAXM = 11005;
const long long INF = (1LL << 60);

struct Edge { int to, nxt; long long cap, cost; } e[MAXM * 2];
int head[MAXN], preV[MAXN], preE[MAXN], tot;
long long h[MAXN], dis[MAXN];
bool inq[MAXN];
int n, S, T, c[105][105];

void initGraph() {
    tot = 1;
    memset(head, 0, sizeof(head));
}

void addEdge(int u, int v, long long cap, long long cost) {
    e[++tot] = {v, head[u], cap, cost};  head[u] = tot;
    e[++tot] = {u, head[v], 0,  -cost};  head[v] = tot;
}

void spfaInit() {
    fill(h, h + T + 1, INF);
    memset(inq, 0, sizeof(inq));
    queue<int> q;
    h[S] = 0; inq[S] = true; q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        inq[u] = false;
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && h[v] > h[u] + e[i].cost) {
                h[v] = h[u] + e[i].cost;
                if (!inq[v]) { inq[v] = true; q.push(v); }
            }
        }
    }
}

bool dijkstra() {
    fill(dis, dis + T + 1, INF);
    using P = pair<long long, int>;
    priority_queue<P, vector<P>, greater<P>> pq;
    dis[S] = 0; pq.push({0, S});
    while (!pq.empty()) {
        auto [d, u] = pq.top(); pq.pop();
        if (d > dis[u]) continue;
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            long long w = e[i].cost + h[u] - h[v];
            if (e[i].cap > 0 && dis[v] > d + w) {
                dis[v] = d + w;
                preV[v] = u; preE[v] = i;
                pq.push({dis[v], v});
            }
        }
    }
    return dis[T] < INF;
}

long long solve(int sign) {
    initGraph();
    for (int i = 1; i <= n; i++) {
        addEdge(S, i, 1, 0);
        addEdge(n + i, T, 1, 0);
        for (int j = 1; j <= n; j++) addEdge(i, n + j, 1, 1LL * sign * c[i][j]);
    }
    if (sign < 0) spfaInit();
    else fill(h, h + T + 1, 0);
    long long minCost = 0;
    while (dijkstra()) {
        for (int i = 0; i <= T; i++) if (dis[i] < INF) h[i] += dis[i];
        long long f = INF;
        for (int u = T; u != S; u = preV[u]) f = min(f, e[preE[u]].cap);
        minCost += f * h[T];
        for (int u = T; u != S; u = preV[u]) {
            int id = preE[u];
            e[id].cap -= f;
            e[id ^ 1].cap += f;
        }
    }
    return sign * minCost;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    S = 0; T = 2 * n + 1;
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++) cin >> c[i][j];
    cout << solve(1) << '\n' << solve(-1) << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P4014 · Primal-Dual 版）")],
      [P("单次调用增广 <code>n = 100</code> 轮，总耗时不到 5 毫秒；同时验证了初始负权边配 <code>spfaInit()</code> 的标准写法。")])],
    [P("竞赛用法：二分图带权完美匹配（点数 <code>n &le; 200</code>）或带容量限制的指派/运输题，直接用 Primal-Dual 费用流；只需注意求最大费用时一定要先跑一次 <code>spfaInit()</code>。")],
    cover="覆盖：Primal-Dual 模板 / 最大费用取反 / 洛谷 P4014",
    tags=["模型：带权指派问题", "Primal-Dual O(F·m log n)", "坑：负权边先SPFA初始化"],
    think=[
        ("二分图带权完美匹配既可以用第 68 节的 KM 算法 O(n³)，也可以用本节的费用流，比赛中应该怎么选型？",
         "结论：纯 1 对 1 稠密二分图最大权匹配优先选 BFS 版 KM，而一旦出现容量大于 1、多阶段中转、费用分段或上下界约束时必须选费用流。理由：KM 严格利用了二分图两侧一一配对的结构，稳定 O(n³) 且常数小；费用流把匹配推广到任意容量与多层有向图，通用性强得多，但在 n = 500 的稠密完全二分图上 Primal-Dual 约 O(n³ log n) 会比 KM 慢一截。常见错路：在每个仓库有多件货物的运输问题里硬套 KM，被迫拆点导致点数爆炸超时。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（反向边费用未取反）：</b>建反向边时顺手写成了 <code>+cost</code> 或 <code>0</code>，导致退流时无法退还费用，答案偏大（WA）。",
    "<b>错 2（求最大费用时省略 <code>spfaInit</code>）：</b>把边权取负后直接设 <code>h[] = 0</code> 跑 Primal-Dual Dijkstra，第一轮就遇到负权边导致 WA。",
    "<b>错 3（zkw 多路增广忘加 <code>vis[]</code>）：</b>当网络中存在 0 费用环时，不加递归栈访问标记 <code>vis[u]</code> 会导致 DFS 无限递归爆栈（RE/TLE）。",
    "<b>错 4（多组 / 两次建图未清空）：</b>像 P4014 / P4015 需要先后求最小与最大费用，第二次建图前必须重置 <code>tot = 1</code> 与 <code>head[] = 0</code>。",
]))

SEC.append(REPRO(
    "分别手写 SPFA 费用流、Primal-Dual 费用流与下方挑战 1 的 zkw 多路增广费用流，在随机带权有向图上三份代码互相拍 500 组，校验最大流与最小费用逐项一致。",
    "把 Primal-Dual 里 <code>if (dis[i] &lt; INF) h[i] += dis[i];</code> 的条件去掉，构造含不可达点的测试数据观察溢出后果。",
))

M = MATH("数学补给：费用流的凸性与复杂度估算", [
    P("令 <code>g(k)</code> 表示流量恰好为 <code>k</code> 时的最小总费用。由于 SSP 每轮增广的最短路费用 <code>dis[T]</code> 单调不降，<code>g(k+1) - g(k)</code> 单调递增，即 <b><code>g(k)</code> 是关于流量 <code>k</code> 的下凸函数</b>。这一性质不仅解释了最小费用可行流可在 <code>dis[T] &ge; 0</code> 停机，也是很多带斜率约束或费用随流量二次增长（拆边按 <code>1, 3, 5, ...</code> 设费用）建模的理论依据。"),
    P("复杂度与空间：对于 <code>n = 5000, m = 50000</code> 的图，链式前向星 <code>10<sup>5</sup></code> 条边（每条占 24 字节）仅需约 <code>2.4 MB</code>；Primal-Dual 每轮 Dijkstra 最多 <code>m log n &approx; 6 &times; 10<sup>5</sup></code> 次操作，若流量或增广次数 <code>F &le; 1000</code>，总计算量在 <code>O(10<sup>8</sup>)</code> 内轻松过限。"),
])

CHECK = [
    "能解释反向边费用取负的意义，并用消圈定理与三角不等式证明 SSP 不产生负环。",
    "能独立默写 SPFA 费用流与 Primal-Dual 势能 Dijkstra 费用流（含初始负权边处理）。",
    "能识别最大费用、最小费用可行流、多对多带权运输与环形均分建模。",
]

CH1 = CH(
    "运输问题", "P4015", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P4015",
    [P("共有 <code>m</code> 个仓库与 <code>n</code> 个零售商店，第 <code>i</code> 个仓库存货 <code>a<sub>i</sub></code>，第 <code>j</code> 个商店需货 <code>b<sub>j</sub></code>（保证 <code>&sum;a<sub>i</sub> = &sum;b<sub>j</sub></code>），从仓库 <code>i</code> 运 1 单位货物到商店 <code>j</code> 费用为 <code>c[i][j]</code>。分别求最小总运费和最大总运费。<code>1 &le; m, n &le; 100</code>。")],
    sample="输入：\n2 3\n220 280\n170 120 210\n77 39 105\n150 186 122\n\n输出：\n48500\n69140",
    hint=["对比 P4014 分配问题，这里只是把每个点原本的容量 1 换成了 a[i] 与 b[j]。",
          "尝试用 zkw / Dinic 式多路增广费用流（SPFA 分层 + DFS 沿紧边推流）实现，体会一次 SPFA 推出多条增广路的速度。"],
    idea=["建图：<code>S = 0, T = m + n + 1</code>，<code>S → 仓库 i</code> 容量 <code>a<sub>i</sub></code> 费用 <code>0</code>，<code>商店 j → T</code> 容量 <code>b<sub>j</sub></code> 费用 <code>0</code>，<code>仓库 i → 商店 j</code> 容量 <code>INF</code> 费用 <code>c[i][j]</code>。",
          "求最小总运费直接跑最小费用最大流；求最大总运费把 <code>c[i][j]</code> 取相反数再跑，结果取反即可。",
          "本参考代码展示 <b>zkw 多路增广费用流</b>：每轮 SPFA 算出 <code>dis[]</code> 后，DFS 仅走满足 <code>dis[v] == dis[u] + e[i].cost</code> 的紧边，配当前弧 <code>cur[]</code> 与访问标记 <code>vis[]</code> 防止 0 费用环死循环。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 210;
const int MAXM = 11005;
const long long INF = (1LL << 60);

struct Edge { int to, nxt; long long cap, cost; } e[MAXM * 2];
int head[MAXN], cur[MAXN], tot;
long long dis[MAXN], minCost;
bool inq[MAXN], vis[MAXN];
int m, n, S, T, a[105], b[105], c[105][105];

void addEdge(int u, int v, long long cap, long long cost) {
    e[++tot] = {v, head[u], cap, cost};  head[u] = tot;
    e[++tot] = {u, head[v], 0,  -cost};  head[v] = tot;
}

bool spfa() {
    fill(dis, dis + T + 1, INF);
    memset(inq, 0, sizeof(inq));
    queue<int> q;
    dis[S] = 0; inq[S] = true; q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        inq[u] = false;
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && dis[v] > dis[u] + e[i].cost) {
                dis[v] = dis[u] + e[i].cost;
                if (!inq[v]) { inq[v] = true; q.push(v); }
            }
        }
    }
    return dis[T] < INF;
}

long long dfs(int u, long long lim) {
    if (u == T) return lim;
    vis[u] = true;
    long long used = 0;
    for (int &i = cur[u]; i; i = e[i].nxt) {
        int v = e[i].to;
        if (!vis[v] && e[i].cap > 0 && dis[v] == dis[u] + e[i].cost) {
            long long f = dfs(v, min(lim - used, e[i].cap));
            if (f > 0) {
                e[i].cap -= f;
                e[i ^ 1].cap += f;
                used += f;
                minCost += f * e[i].cost;
                if (used == lim) break;
            }
        }
    }
    vis[u] = false;
    return used;
}

long long solve(int sign) {
    tot = 1;
    memset(head, 0, sizeof(head));
    for (int i = 1; i <= m; i++) addEdge(S, i, a[i], 0);
    for (int j = 1; j <= n; j++) addEdge(m + j, T, b[j], 0);
    for (int i = 1; i <= m; i++)
        for (int j = 1; j <= n; j++)
            addEdge(i, m + j, INF, 1LL * sign * c[i][j]);
    minCost = 0;
    while (spfa()) {
        for (int i = 0; i <= T; i++) cur[i] = head[i];
        dfs(S, INF);
    }
    return sign * minCost;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> m >> n;
    S = 0; T = m + n + 1;
    for (int i = 1; i <= m; i++) cin >> a[i];
    for (int j = 1; j <= n; j++) cin >> b[j];
    for (int i = 1; i <= m; i++)
        for (int j = 1; j <= n; j++) cin >> c[i][j];
    cout << solve(1) << '\n' << solve(-1) << '\n';
    return 0;
}''',
    explain=[
        ("if (!vis[v] && e[i].cap > 0 && dis[v] == dis[u] + e[i].cost)", "只沿最短路紧边增广，且用 vis[] 避免 0 费用环递归"),
        ("minCost += f * e[i].cost;", "每推送 f 单位流量即实时累加边费用"),
        ("solve(1) / solve(-1)", "同一套 zkw 费用流分别求最小运费与最大运费"),
    ],
    pitfalls=[
        "仓库到商店的边容量必须设为 INF（或 min(a[i], b[j])），错写成 1 会大幅限流。",
        "多路增广里 vis[u] = false 必须在函数返回前恢复，否则后续路径无法再次经过仍有余量的节点 u。",
    ],
)

CH2 = CH(
    "负载平衡问题", "P4016", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P4016",
    [P("环形排列着 <code>n</code> 个仓库，第 <code>i</code> 个仓库存有 <code>a<sub>i</sub></code> 件货物（保证总和是 <code>n</code> 的倍数）。每次可在相邻两个仓库间搬运 1 件货物，代价为 1，求使所有仓库货物数量相等的最少总搬运次数。<code>1 &le; n &le; 100</code>。")],
    sample="输入：\n5\n17 9 14 16 4\n\n输出：\n11",
    hint=["设平均值为 avg = sum / n，多出来的货物必须流走，缺少的货物必须流进。",
          "把多出货物的仓库接源点 S、缺少货物的仓库接汇点 T，相邻仓库之间怎样连边表达「搬运 1 件代价 1」？"],
    idea=["计算均值 <code>avg = (&sum;a<sub>i</sub>) / n</code>。对每个仓库 <code>i</code>：若 <code>a<sub>i</sub> &gt; avg</code>，连 <code>S → i</code> 容量 <code>a<sub>i</sub> - avg</code>、费用 <code>0</code>（提供盈余）；若 <code>a<sub>i</sub> &lt; avg</code>，连 <code>i → T</code> 容量 <code>avg - a<sub>i</sub></code>、费用 <code>0</code>（吸收缺口）。",
          "相邻仓库（含 <code>1</code> 与 <code>n</code>）之间互连双向有向边，容量 <code>INF</code>、单位费用 <code>1</code>，表示货物可以按顺时针或逆时针任意次数跨相邻仓库搬运。",
          "由于总盈余恒等于总缺口，最大流必把所有盈余全部运入缺口，最小费用即最少搬运次数。（本题也可通过前缀和转环形中位数在 <code>O(n log n)</code> 求解，而费用流建模可直接推广到带搬运上限或不同边权的图上均分问题。）"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 110;
const int MAXM = 505;
const long long INF = (1LL << 60);

struct Edge { int to, nxt; long long cap, cost; } e[MAXM * 2];
int head[MAXN], preV[MAXN], preE[MAXN], tot = 1;
long long dis[MAXN], incf[MAXN];
bool inq[MAXN];
int n, S, T, a[MAXN];

void addEdge(int u, int v, long long cap, long long cost) {
    e[++tot] = {v, head[u], cap, cost};  head[u] = tot;
    e[++tot] = {u, head[v], 0,  -cost};  head[v] = tot;
}

bool spfa() {
    fill(dis, dis + T + 1, INF);
    memset(inq, 0, sizeof(inq));
    queue<int> q;
    dis[S] = 0; incf[S] = INF; inq[S] = true; q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        inq[u] = false;
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && dis[v] > dis[u] + e[i].cost) {
                dis[v] = dis[u] + e[i].cost;
                incf[v] = min(incf[u], e[i].cap);
                preV[v] = u; preE[v] = i;
                if (!inq[v]) { inq[v] = true; q.push(v); }
            }
        }
    }
    return dis[T] < INF;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    long long sum = 0;
    for (int i = 1; i <= n; i++) { cin >> a[i]; sum += a[i]; }
    long long avg = sum / n;
    S = 0; T = n + 1;
    for (int i = 1; i <= n; i++) {
        if (a[i] > avg) addEdge(S, i, a[i] - avg, 0);
        else if (a[i] < avg) addEdge(i, T, avg - a[i], 0);
        int nxt = (i == n ? 1 : i + 1);
        addEdge(i, nxt, INF, 1);
        addEdge(nxt, i, INF, 1);
    }
    long long minCost = 0;
    while (spfa()) {
        long long f = incf[T];
        minCost += f * dis[T];
        for (int u = T; u != S; u = preV[u]) {
            int id = preE[u];
            e[id].cap -= f;
            e[id ^ 1].cap += f;
        }
    }
    cout << minCost << '\n';
    return 0;
}''',
    explain=[
        ("if (a[i] > avg) addEdge(S, i, a[i] - avg, 0);", "将盈余视为源点供应，缺口视为汇点需求"),
        ("addEdge(i, nxt, INF, 1); addEdge(nxt, i, INF, 1);", "相邻仓库可双向搬运，每搬 1 件产生 1 单位费用"),
    ],
    pitfalls=[
        "忘记环形首尾相连（1 与 n 之间的双向边），会退化成链上均分纸牌导致 WA。",
        "误把相邻边连成一条无向边共享正向容量，而费用流中正向与反向的费用符号相反，必须拆成两条独立的有向边分别 addEdge。",
    ],
)

LESSONS = [LESSON(
    85, "网络流（二）：最小费用最大流（SPFA / Primal-Dual / zkw）",
    "掌握负费用反向边与消圈定理，熟练运用 SSP-SPFA、Primal-Dual 势能 Dijkstra 与 zkw 多路增广三大费用流模板。",
    85, ["费用流", "SPFA费用流", "Primal-Dual", "zkw费用流"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：费用流", "《算法竞赛进阶指南》最小费用最大流章节"],
)]
