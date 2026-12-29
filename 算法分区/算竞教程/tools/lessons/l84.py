# -*- coding: utf-8 -*-
"""第 84 节 · 网络流（一）：最大流与最小割（Dinic / ISAP）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "本节正式进入图论最核心的建模工具——<b>网络流</b>。我们将按「基本定义与 Dinic 最大流 → 最大流最小割定理与 ISAP 优化」两条主线，"
    "打通残量网络、成对反向边 <code>e ^ 1</code>、分层图多路增广、当前弧优化、最小割与拆点点割，以及 ISAP 间隙优化的完整实现。"
))
SEC.append(Q(
    "反向边给算法提供了反悔能力，分层图把增广约束在最短步数上，当前弧让每次 DFS 绝不重复扫描已经榨干的边。"
))

# ================================================================ 主题 1：最大流、残量网络与 Dinic
SEC.append(INTRO(
    "最大流与 Dinic 算法：残量网络、分层图与当前弧优化",
    what=[P(
        "给定有向图 <code>G = (V, E)</code>、源点 <code>S</code>、汇点 <code>T</code>，每条边 <code>(u, v)</code> 有非负容量 <code>c(u, v)</code>。"
        "合法的<b>流（Flow）</b>满足三条约束：<b>容量限制</b>（<code>0 &le; f(u, v) &le; c(u, v)</code>）、"
        "<b>斜对称性</b>（<code>f(u, v) = -f(v, u)</code>）与<b>流量守恒</b>（除 <code>S, T</code> 外每个点的净流入等于净流出）。"
        "<b>最大流</b>即最大化从 <code>S</code> 流出的净流量 <code>|f|</code>。"
        "把每条有向边按剩余容量 <code>c(u, v) - f(u, v)</code> 保留，同时建一条容量初始为 <code>0</code>、推送 <code>d</code> 流量后容量增加 <code>d</code> 的<b>反向边</b>，构成<b>残量网络</b>。"
    )],
    can=[L([
        "<b>Dinic 算法</b>：每轮先 BFS 建分层图（只走残量 &gt; 0 的边），再在分层图上 DFS <b>多路增广</b>并配<b>当前弧优化</b>，一般图上界 <code>O(n<sup>2</sup>m)</code>，单位容量二分图仅 <code>O(m&radic;n)</code>；",
        "<b>适用范围与边界</b>：支持重边与非负容量，实际竞赛中 <code>n &le; 10<sup>4</sup></code>、<code>m &le; 10<sup>5</sup></code> 往往只需几毫秒；注意总流量可能超过 <code>int</code> 上界，容量与返回值统一开 <code>long long</code>。",
    ])],
    frame=[
        C(r'''struct Edge { int to, nxt; long long cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1; // 边下标从 2 开始，2^1=3 成对

void addEdge(int u, int v, long long w) {
    e[++tot] = {v, head[u], w}; head[u] = tot; // 正向边
    e[++tot] = {u, head[v], 0}; head[v] = tot; // 反向边初始容量 0
}''', "Dinic 链式前向星与成对反向边骨架"),
        T(["数组 / 变量", "含义与关键要求"], [
            ["<code>tot = 1</code>", "边从编号 2 起存，使 <code>(2, 3), (4, 5)...</code> 满足 <code>i ^ 1</code> 互为反向边"],
            ["<code>dep[u]</code>", "BFS 求出的源点 <code>S</code> 到 <code>u</code> 的残量最短边数（分层图层次）"],
            ["<code>cur[u]</code>", "当前弧指针，每轮 BFS 重置为 <code>head[u]</code>，DFS 时引用推进避免重复扫死边"],
            ["<code>e[i].cap</code>", "该边在残量网络中的剩余容量，建议开 <code>long long</code> 防爆 <code>int</code>"],
        ]),
        DIAG("steps", cap="Dinic 单轮增广的四个核心阶段", items=[
            "残量网络：保留 cap &gt; 0 的正反向边",
            "BFS 分层：求 S 到各点最短边数 dep[u]",
            "DFS 多路增广：仅沿 dep[v] = dep[u] + 1 推流",
            "更新残量：e[i].cap -= f，e[i^1].cap += f",
        ]),
    ],
    cover="覆盖：最大流定义 / 残量网络 / Dinic 骨架",
    think=[
        ("为什么要让边编号从 2 开始（tot 初始化为 1），而不是从 0 或 1 开始？",
         "结论：编号从 2 开始是为了让邻接表哨兵 0 与异或配对同时成立。理由：链式前向星通常用 0 表示空指针（遍历终止条件为 i != 0），若边从 2 开始存入，则每条正向边 2k 与反向边 2k+1 恰好满足 (2k)^1 = 2k+1 且永不等于 0。常见错路：把 tot 初始化为 0 后写 i^1，会导致 1^1 = 0 误撞空哨兵，引发死循环或吞边。"),
    ],
))

SEC.append(DERIVE(
    "Dinic 的关键推导：为什么反向边与分层图能保证正确性与 O(n²m) 上界",
    [P("问题：若只沿原图正向边贪心找路径推流，在 4 点菱形图 <code>S→1(1), S→2(1), 1→2(1), 1→T(1), 2→T(1)</code> 中，先选 <code>S→1→2→T</code> 推流 <code>1</code> 后就无正路可走，却错失了总流量 <code>2</code>；而朴素 Ford-Fulkerson 每次只推 1 单位，容量为 <code>10<sup>9</sup></code> 时会直接 TLE。")],
    [("① 反向边的反悔机制",
      [P("给已推送 <code>d</code> 单位流量的边 <code>(u, v)</code> 的反向边 <code>(v, u)</code> 增加 <code>d</code> 容量。后续增广路经过 <code>(v, u)</code> 推回 <code>d'</code> 流量，在原图中等价于撤销 <code>(u, v)</code> 上的 <code>d'</code> 流量并改道分流，从而消除前期贪心选路的历史包袱。")],
      [P("验证：上述菱形图推完 <code>S→1→2→T(1)</code> 后出现反向边 <code>2→1(1)</code>；下一轮沿 <code>S→2→1→T(1)</code> 增广，边 <code>1→2</code> 上一正一反抵消为 0，等价于两条不相交路径 <code>S→1→T</code> 与 <code>S→2→T</code>，总流量变为 2。")]),
     ("② 阻塞流与层数严格递增",
      [P("每轮 BFS 建立分层图后，DFS 一直增广到分层图中不再存在 <code>S → T</code> 路径（称为<b>阻塞流</b>）。"
         "本轮结束后，任何新出现的残量边都是反向边 <code>(v, u)</code>，满足 <code>dep[v] = dep[u] + 1</code>，只会让路径变长而不会缩短到 <code>T</code> 的距离；同时旧分层图里每条到 <code>T</code> 的最短路径至少有一条边被榨干。因此下一轮 BFS 的 <code>dep[T]</code> <b>严格递增</b>，全过程最多 <code>n - 1</code> 轮 BFS。")],
      [P("验证：配合当前弧优化 <code>int &amp;i = cur[u]</code>，单轮 DFS 中每条边最多因为被榨干或后继无路而推进一次指针，回退路径长度最多 <code>n</code>，故单轮阻塞流上界为 <code>O(nm)</code>，乘以最多 <code>n - 1</code> 轮 BFS，总上界 <code>O(n<sup>2</sup>m)</code>。")])],
    [P("结论：当且仅当残量网络中 <code>S</code> 无法到达 <code>T</code> 时，当前流为最大流；Dinic 通过「BFS 分层 + 当前弧多路增广」将最坏复杂度压至 <code>O(n<sup>2</sup>m)</code>，在单位容量网络中进一步收敛到 <code>O(m&radic;n)</code>。")],
    cover="覆盖：反向边反悔 / 分层严格递增 / O(n²m) 证明",
    think=[
        ("如果忘记写当前弧优化（把 for 循环里的 int &amp;i = cur[u] 改成 int i = head[u]），对正确性和时间复杂度各有什么影响？",
         "结论：答案仍然正确，但最坏时间复杂度会从 O(n²m) 退化到指数级或被构造数据卡成 TLE。理由：多路增广时同一节点 u 可能在单轮 BFS 中被不同前驱反复访问，若每次都从 head[u] 重扫已经榨干或通向死胡同的边，单轮阻塞流的代价会突破 O(nm)。常见错路：只声明了 cur 数组却在 DFS 里写成 int i = cur[u]（漏掉引用符号 &amp;），导致指针从未前进，优化完全失效。"),
    ],
))

SEC.append(WALK(
    "最大流落地：Dinic 标准模板与当前弧实现",
    [P('例题 · 【模板】网络最大流 · <a href="https://www.luogu.com.cn/problem/P3376" target="_blank" rel="noopener">洛谷 P3376</a> <span class="badge diff">提高+/省选-</span> —— 给定 <code>n</code> 个点、<code>m</code> 条带容量的有向边（可能有重边）以及源点 <code>s</code>、汇点 <code>t</code>，求 <code>s</code> 到 <code>t</code> 的最大流。<code>1 &le; n &le; 200</code>，<code>1 &le; m &le; 5000</code>，边容量 <code>0 &le; w &lt; 2<sup>31</sup></code>。')],
    [("① BFS 建分层图并重置当前弧",
      [C(r'''bool bfs() {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[S] = 1; cur[S] = head[S];
    q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && !dep[v]) {
                dep[v] = dep[u] + 1;
                cur[v] = head[v]; // 入队即重置当前弧
                if (v == T) return true;
                q.push(v);
            }
        }
    }
    return dep[T] != 0;
}''', "BFS 分层与当前弧重置"),
       DIAG("flow", cap="Dinic 主循环与成对反向边更新流程", items=[
           "读入 n, m, S, T，初始化 tot = 1 并建正反向边",
           {"c": "while (bfs())", "t": "重建分层图 dep[] 并重置 cur[]"},
           {"q": "S 能否到达 T？", "yes": "执行 dfs(S, INF) 多路增广并累加 ans", "no": "残量网无增广路，跳出循环"},
           {"c": "e[i].cap -= f; e[i ^ 1].cap += f;", "t": "回溯时同步更新正反向边残量"},
           "输出最大流 ans",
       ])],
      [P("只有 <code>e[i].cap &gt; 0</code> 的边才允许进入分层图；在发现 <code>v == T</code> 时提前返回不会破坏本轮正确性，因为所有与 <code>T</code> 同层或更深的点在分层图上都不可能再连向 <code>T</code>。")]),
     ("② DFS 多路增广与死点剪枝",
      [C(r'''long long dfs(int u, long long lim) {
    if (u == T || lim == 0) return lim;
    long long used = 0;
    for (int &i = cur[u]; i; i = e[i].nxt) {
        int v = e[i].to;
        if (dep[v] == dep[u] + 1 && e[i].cap > 0) {
            long long f = dfs(v, min(lim - used, e[i].cap));
            if (f > 0) {
                e[i].cap -= f;
                e[i ^ 1].cap += f;
                used += f;
                if (used == lim) break; // 限额用完，保留 cur[u]
            } else {
                dep[v] = 0; // 炸点优化：v 在本轮无法再到达 T
            }
        }
    }
    return used;
}''', "多路增广 + 当前弧 + 炸点优化")],
      [P("当 <code>used == lim</code> 必须立刻 <code>break</code> 而不能再执行 <code>i = e[i].nxt</code>，因为当前边可能还有剩余容量；当子调用返回 <code>0</code> 时把 <code>dep[v] = 0</code>，避免本轮其他路径再次进入死胡同 <code>v</code>。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 205;
const int MAXM = 5005;
const long long INF = (1LL << 60);

struct Edge { int to, nxt; long long cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1;
int n, m, S, T;

void addEdge(int u, int v, long long w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

bool bfs() {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[S] = 1; cur[S] = head[S];
    q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && !dep[v]) {
                dep[v] = dep[u] + 1;
                cur[v] = head[v];
                if (v == T) return true;
                q.push(v);
            }
        }
    }
    return dep[T] != 0;
}

long long dfs(int u, long long lim) {
    if (u == T || lim == 0) return lim;
    long long used = 0;
    for (int &i = cur[u]; i; i = e[i].nxt) {
        int v = e[i].to;
        if (dep[v] == dep[u] + 1 && e[i].cap > 0) {
            long long f = dfs(v, min(lim - used, e[i].cap));
            if (f > 0) {
                e[i].cap -= f;
                e[i ^ 1].cap += f;
                used += f;
                if (used == lim) break;
            } else {
                dep[v] = 0;
            }
        }
    }
    return used;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> S >> T;
    for (int i = 0; i < m; i++) {
        int u, v; long long w;
        cin >> u >> v >> w;
        addEdge(u, v, w);
    }
    long long ans = 0;
    while (bfs()) ans += dfs(S, INF);
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P3376）")],
      [P("时间复杂度最坏 <code>O(n<sup>2</sup>m)</code>，空间 <code>O(n + m)</code>；实测重边无需手动合并，链式前向星天然支持多条平行边。")])],
    [P("竞赛用法：凡是题目出现容量限制、多对多匹配、资源分配且无费用要求，直接套 Dinic；关键盯紧 <code>tot = 1</code>、边数组开两倍、容量与总流用 <code>long long</code>。")],
    cover="覆盖：洛谷 P3376 / Dinic 标准实现",
    tags=["模型：最大流 Dinic", "O(n²m)", "坑：tot=1 / 边开2倍"],
    think=[
        ("如果在 bfs() 中发现 v == T 时立刻 return true，此时尚未出队的同层节点还没把 cur[] 重置，会不会导致后续 DFS 访问到旧的 cur[]？",
         "结论：不会出错。理由：只有 dep[x] &lt; dep[T] 的节点才可能出现在当前分层图的 S 到 T 路径上，而 BFS 按层扩展，当第一次访问到 T 时，所有层数严格小于 dep[T] - 1 的节点已全部出队，且所有第 dep[T] - 1 层的节点也已经入队并完成了 cur[v] = head[v] 的重置。常见错路：只重置已出队节点的 cur[] 而不重置入队节点的 cur[]，那样提前 return 就会漏掉最后一层节点的 cur[] 初始化。"),
    ],
))

# ================================================================ 主题 2：最小割定理与 ISAP 优化
SEC.append(INTRO(
    "最小割定理与 ISAP 算法：从最大流到割集、点割与免重建分层图",
    what=[P(
        "<b>割（S-T Cut）</b>是把点集 <code>V</code> 划分成两个不相交子集 <code>(A, B)</code>，满足 <code>S &isin; A, T &isin; B</code>；"
        "<b>割容量</b> <code>c(A, B)</code> 定义为所有从 <code>A</code> 指向 <code>B</code> 的有向边容量之和（不计 <code>B → A</code>）。"
        "<b>最大流最小割定理</b>指出：任意网络中，<code>max |f| = min c(A, B)</code>。"
        "<b>ISAP（Improved Shortest Augmenting Path）</b>则是 Dinic 的免重建 BFS 变体：只在开局从汇点 <code>T</code> 反向 BFS 标定一次距离 <code>dep[]</code>，增广过程中动态抬升死点层号，并配合 <b>gap 断层优化</b>提前终止。"
    )],
    can=[L([
        "<b>最小割建模</b>：最小边割（删边使 S、T 不连通）、最小点割（把点 <code>u</code> 拆成入点 <code>u</code> 与出点 <code>u + n</code>，连容量为点权的边，原边连 <code>INF</code>）、割集还原（残量网上 <code>S</code> 可达点集即为 <code>A</code>）；",
        "<b>ISAP 提速</b>：最坏上界同为 <code>O(n<sup>2</sup>m)</code>，但无需反复 BFS，在分层较深的长链或稠密随机图上常数常优于 Dinic。",
    ])],
    frame=[
        C(r'''// ISAP 核心：反向标号 + 动态抬升 + gap 断层剪枝
if (--gap[dep[u]] == 0) dep[S] = totV + 1; // 出现断层，立即结束全算法
++gap[++dep[u]];                           // 抬高 u 的层号
cur[u] = head[u];                          // 层号变化后才重置当前弧''', "ISAP 重标号与 gap 剪枝核心"),
        DIAG("compare", cap="三种经典最大流算法复杂度与工程特点对比",
             left=("EK 与 Dinic", [
                 "EK：每次 BFS 仅增广 1 条最短路，O(nm²)",
                 "Dinic：每轮 BFS 建分层图 + 多路增广，O(n²m)",
                 "Dinic 在二分图/单位容量图稳定 O(m√n)",
                 "Dinic 代码短、易调试，赛场首选模板",
             ]),
             right=("ISAP（反向分层 + gap 剪枝）", [
                 "开局从 T 反向 BFS 一次，后续免重建分层图",
                 "增广遇死点自动 ++dep[u] 并维护 gap[d]",
                 "某层 gap[d] 归零即断层，立刻终止",
                 "最坏同为 O(n²m)，长链稠密图常数更优",
             ])),
    ],
    cover="覆盖：最小割定义 / 拆点点割 / ISAP 原理与对比",
    think=[
        ("最小割要求删去权值和最小的边使 S 与 T 不连通，那么原图中一条满流边是否一定属于某个最小割？",
         "结论：不一定。理由：满流只是边进入最小割的必要条件而非充分条件，最小割边必须同时满足两个条件——残量网络中正向满流，且其起点属于 S 可达集 A、终点属于不可达集 B。例如串联的两条容量均为 5 的边都会满流，但只需删去其中一条即可形成割。常见错路：直接统计所有 cap == 0 的正向边作为最小割方案，导致割边重复计数。"),
    ],
))

SEC.append(DERIVE(
    "最大流最小割定理与 ISAP 断层剪枝的证明",
    [P("问题：为什么跑完最大流就一定等于最小割？又为什么 ISAP 只要看到某层节点数 <code>gap[d] == 0</code> 就可以立刻停机？")],
    [("① 任意流 ≤ 任意割，且残量网构造取等",
      [P("对任意合法流 <code>f</code> 和任意割 <code>(A, B)</code>，从 <code>A</code> 跨向 <code>B</code> 的净流量恒等于 <code>|f|</code>，而正向流量不超过 <code>c(A, B)</code>、反向流量非负，故恒有 <code>|f| &le; c(A, B)</code>。"
         "当最大流算法终止时，令 <code>A</code> 为残量网络中 <code>S</code> 仍可到达的点集，<code>B = V \\ A</code>（必有 <code>T &isin; B</code>）。"
         "此时所有 <code>A → B</code> 的原图边必已满流（否则终点可达），所有 <code>B → A</code> 的原图边流量必为 <code>0</code>（否则反向边残量 &gt; 0 使终点可达），于是 <code>|f| = c(A, B)</code>，上下界同时取等。")],
      [P("验证：在边 <code>S→1(3), 1→T(2), S→2(2), 2→T(4)</code> 中，最大流为 4；残量网中 <code>S</code> 可达 <code>{S, 1}</code>，跨割边为 <code>1→T(2)</code> 与 <code>S→2(2)</code>，割容量恰好为 2 + 2 = 4。")]),
     ("② ISAP 距离标号合法性与 gap 断层",
      [P("ISAP 维护每个点到 <code>T</code> 的距离下界 <code>dep[u]</code>，满足任意残量边 <code>(u, v)</code> 均有 <code>dep[u] &le; dep[v] + 1</code>。"
         "由于只沿 <code>dep[u] == dep[v] + 1</code> 走，任何残量路径相邻两点的 <code>dep</code> 每次最多降 1；一旦某个层号 <code>d</code>（<code>1 &le; d &lt; dep[S]</code>）的节点数 <code>gap[d]</code> 降为 <code>0</code>，所有从 <code>S</code> 到 <code>T</code> 的路径都不可能跨越第 <code>d</code> 层，残量网络中必无增广路。")],
      [P("验证：开局从 <code>T</code> 反向 BFS 使 <code>dep[T] = 1</code>，所有残量边满足 <code>dep[u] &le; dep[v] + 1</code>；仅当 <code>u</code> 的所有允许出边都推不出流时才把 <code>dep[u]</code> 加 1，仍保持标号合法。")])],
    [P("结论：最大流 = 最小割，且残量网 <code>S</code> 可达集直接给出一个最小割方案；ISAP 通过维护合法距离下界与 <code>gap</code> 计数，在保证 <code>O(n<sup>2</sup>m)</code> 的同时省去反复 BFS。")],
    cover="覆盖：最大流最小割定理证明 / ISAP 断层原理",
    think=[
        ("若题目要求「删去最少的边使 S 与 T 不连通，且在边数最少的前提下总权值最小」（双目标最小割），网络流应该如何修改边权？",
         "结论：把每条边原本的权值 w 替换为 w * M + 1（或者若优先最小权值再最少边数则替换为 w * M + 1，反之优先最少边数则替换为 M + w），其中常数 M 大于次目标所有边权之和。理由：跑完最小割得到总割值 ans 后，主目标与次目标分别落在 ans / M 与 ans % M 中，互不干扰（注意乘法后必须开 long long 或 __int128 防溢出）。常见错路：只把 M 设为边数 m 而忽略次目标边权本身可以很大，导致低位向高位进位污染主目标。"),
    ],
))

SEC.append(WALK(
    "用法 · 网络流分配与 ISAP 方案还原",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2763" target="_blank" rel="noopener">洛谷 P2763 试题库问题</a> <span class="badge diff">提高+/省选-</span> —— 共有 <code>k</code> 种题型、<code>n</code> 道试题，第 <code>i</code> 种题型需选出 <code>a<sub>i</sub></code> 道题，每道题可归属多种题型但至多被选一次；判断能否凑出总计 <code>m = &sum;a<sub>i</sub></code> 道题的合法方案，若能则输出每种题型选中的题号，否则输出 <code>No Solution!</code>。<code>2 &le; k &le; 20</code>，<code>k &le; n &le; 1000</code>。')],
    [("① 建模构图与 ISAP 反向初始化",
      [C(r'''// 节点编号：S = 0，题型 1..k，试题 k+1..k+n，T = k+n+1
for (int i = 1; i <= k; i++) { cin >> a[i]; need += a[i]; addEdge(S, i, a[i]); }
for (int j = 1; j <= n; j++) {
    int p; cin >> p;
    while (p--) { int tp; cin >> tp; addEdge(tp, k + j, 1); }
    addEdge(k + j, T, 1);
}''', "多对一分配模型建图")],
      [P("<code>S → 题型 i</code> 容量 <code>a<sub>i</sub></code> 限制需求量，<code>题型 i → 试题 j</code> 容量 <code>1</code> 表示归属关系，<code>试题 j → T</code> 容量 <code>1</code> 保证每道题至多使用一次；满流即表示全部题型需求恰好满足。")]),
     ("② ISAP 主流程与满流边方案还原",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1050;
const int MAXM = 30005;
const long long INF = (1LL << 60);

struct Edge { int to, nxt; long long cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], gap[MAXN], tot = 1;
int k, n, S, T, totV;

void addEdge(int u, int v, long long w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

void bfs() {
    memset(dep, 0, sizeof(dep));
    memset(gap, 0, sizeof(gap));
    queue<int> q;
    dep[T] = 1; gap[1] = 1;
    q.push(T);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (!dep[v] && e[i ^ 1].cap > 0) {
                dep[v] = dep[u] + 1;
                gap[dep[v]]++;
                q.push(v);
            }
        }
    }
}

long long dfs(int u, long long lim) {
    if (u == T) return lim;
    long long used = 0;
    for (int &i = cur[u]; i; i = e[i].nxt) {
        int v = e[i].to;
        if (e[i].cap > 0 && dep[u] == dep[v] + 1) {
            long long f = dfs(v, min(lim - used, e[i].cap));
            if (f > 0) {
                e[i].cap -= f;
                e[i ^ 1].cap += f;
                used += f;
                if (used == lim) return used;
            }
        }
    }
    if (--gap[dep[u]] == 0) dep[S] = totV + 1;
    ++gap[++dep[u]];
    cur[u] = head[u];
    return used;
}

long long isap() {
    bfs();
    if (!dep[S]) return 0;
    for (int i = 0; i <= T; i++) cur[i] = head[i];
    long long ans = 0;
    while (dep[S] <= totV) ans += dfs(S, INF);
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> k >> n;
    S = 0; T = k + n + 1; totV = T + 1;
    long long need = 0;
    for (int i = 1; i <= k; i++) {
        int x; cin >> x;
        need += x;
        addEdge(S, i, x);
    }
    for (int j = 1; j <= n; j++) {
        int p; cin >> p;
        while (p--) {
            int tp; cin >> tp;
            addEdge(tp, k + j, 1);
        }
        addEdge(k + j, T, 1);
    }
    if (isap() < need) {
        cout << "No Solution!\n";
        return 0;
    }
    for (int i = 1; i <= k; i++) {
        cout << i << ":";
        for (int idx = head[i]; idx; idx = e[idx].nxt) {
            int v = e[idx].to;
            if (v > k && v <= k + n && e[idx].cap == 0) {
                cout << " " << (v - k);
            }
        }
        cout << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P2763 · ISAP 版）")],
      [P("输出方案时只检查从题型点 <code>i</code> 出发、终点落在 <code>[k+1, k+n]</code> 且残量 <code>e[idx].cap == 0</code> 的正向边，自然排除了指向源点 <code>S = 0</code> 的反向边。")])],
    [P("竞赛用法：一对多/多对多受限匹配与方案输出属于最大流最经典套路；还原方案时务必通过点编号区间或边编号奇偶区分正反向边。")],
    cover="覆盖：ISAP 模板 / 满流方案输出 / 洛谷 P2763",
    tags=["模型：受限二分图匹配", "ISAP O(n²m)", "坑：区分正反向边"],
    think=[
        ("ISAP 的 dfs 中为什么在 used == lim 时必须直接 return used，而不能落下去执行 --gap[dep[u]] 与 ++dep[u]？",
         "结论：used == lim 仅说明上游给 u 的流量配额用完了，不代表 u 已经无路可走。理由：如果此时强行抬升 dep[u]，就会错误减少原层 gap[dep[u]] 计数，甚至提前触发虚假断层导致最大流算少（WA）。只有在整条邻接表扫完后仍有 used &lt; lim，才证明 u 在当前层号下已彻底榨干，必须抬高 dep[u]。常见错路：把 if (used == lim) break; 写成跳出循环后继续往下执行重标号代码，导致答案偏小。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（边数组只开 1 倍或 tot 初值写错）：</b>每条有向边要配 1 条反向边，边数组至少开 <code>2 * M + 5</code>；无向图要加 2 条正向边和 2 条反向边（或正向双向均设容量 <code>w</code>），同时 <code>tot = 1</code> 绝不能写成 <code>0</code>。",
    "<b>错 2（当前弧漏写引用 <code>&amp;</code> 或提前推进）：</b><code>for (int &amp;i = cur[u]; ...)</code> 漏掉 <code>&amp;</code> 会退化回无优化版导致 TLE；<code>if (used == lim) break;</code> 写到循环头部或未及时跳出则可能漏流。",
    "<b>错 3（容量与答案爆 <code>int</code>）：</b>单边容量达 <code>2<sup>31</sup> - 1</code> 时，总最大流及 <code>INF</code> 常量必须全部用 <code>long long</code>（如 <code>1LL &lt;&lt; 60</code>）。",
    "<b>错 4（ISAP 漏判初始不可达或 gap 越界）：</b>若开局 <code>S</code> 不可达 <code>T</code>（<code>dep[S] == 0</code>），必须直接返回 <code>0</code>；同时 <code>gap</code> 数组大小要开到 <code>totV + 5</code> 防止层号抬升越界。",
]))

SEC.append(REPRO(
    "合上代码独立默写 Dinic（BFS 分层 + 当前弧 + 炸点）与 ISAP（反向 BFS + gap 剪枝），在随机 15 点稠密图上互相对拍 1000 组，确认最大流完全一致。",
    "故意删掉 Dinic 的 <code>&amp;</code> 引用符号或把 <code>tot</code> 改成 <code>0</code>，观察在特殊链状网格图上的运行时间变化与错误现象。",
))

M = MATH("数学补给：Dinic 在二分图与一般图上的复杂度边界", [
    P("在一般容量网络中，单轮阻塞流最多推进 <code>O(m)</code> 次当前弧指针，每次回溯增广消耗 <code>O(n)</code> 步，故单轮 <code>O(nm)</code>；由层数 <code>dep[T]</code> 每轮严格递增且不超过 <code>n - 1</code>，总时间上界为 <code>O(n<sup>2</sup>m)</code>。"),
    P("在二分图匹配等<b>单位容量且每点入度或出度为 1</b> 的网络中：跑完前 <code>&radic;n</code> 轮 BFS 后，剩余任意一条增广路长度均大于 <code>&radic;n</code>，且点不相交路径最多 <code>n / &radic;n = &radic;n</code> 条，因此最多再跑 <code>&radic;n</code> 轮即结束；每轮每条边只被访问常数次 <code>O(m)</code>，总复杂度降至 <code>O(m&radic;n)</code>。"),
    P("内存估算：链式前向星单条边结构体占 <code>16</code> 字节（对齐后），当 <code>m = 10<sup>5</sup></code> 建正反向边共 <code>2 &times; 10<sup>5</sup></code> 条，仅需约 <code>3.2 MB</code>，远低于 <code>128 MB</code> 限制。"),
])

CHECK = [
    "能不看代码讲清残量网络、成对反向边 <code>i ^ 1</code>、分层图与当前弧优化的作用。",
    "能独立写出 Dinic 完整模板（含 <code>long long</code> 与死点剪枝）和 ISAP 核心重标号逻辑。",
    "能证明最大流最小割定理，并把最小点割拆点、受限二分图匹配转化为标准最大流模型。",
]

CH1 = CH(
    "[USACO5.4] 奶牛的电信 Telecowmunication", "P1345", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P1345",
    [P("给定 <code>N</code> 台电脑与 <code>M</code> 条无向线路，以及两台不直接相连的电脑 <code>c<sub>1</sub>, c<sub>2</sub></code>。求最少破坏多少台除 <code>c<sub>1</sub>, c<sub>2</sub></code> 之外的电脑，能使 <code>c<sub>1</sub></code> 与 <code>c<sub>2</sub></code> 不连通。<code>1 &le; N &le; 100</code>，<code>1 &le; M &le; 600</code>。")],
    sample="输入：\n3 2 1 2\n1 3\n2 3\n\n输出：\n1",
    hint=["题目要求删去的是「点」而不是「边」，如何把删点的代价放到某条边上？",
          "把每个点 u 拆成入点 u 和出点 u + N，中间连一条容量为 1 的有向边；原图无向边应该怎么连且容量设多少？"],
    idea=["最小点割经典拆点：对每个点 <code>u &isin; [1, N]</code> 拆为入点 <code>u</code> 与出点 <code>u + N</code>。",
          "若 <code>u &ne; c<sub>1</sub></code> 且 <code>u &ne; c<sub>2</sub></code>，连有向边 <code>u → u + N</code>，容量为 <code>1</code>（割断此边等价于删点 <code>u</code>）。原图每条无向边 <code>(u, v)</code> 对应连两条容量为 <code>INF</code> 的边 <code>u + N → v</code> 与 <code>v + N → u</code>，表示线路不可直接割断。",
          "取源点 <code>S = c<sub>1</sub> + N</code>、汇点 <code>T = c<sub>2</sub></code>，跑一次 Dinic 最大流即为最小点割数；点数 <code>200</code>、边数 <code>&le; 2600</code>，复杂度极低。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 205;
const int MAXM = 3005;
const int INF = 1e9;

struct Edge { int to, nxt, cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1;
int N, M, c1, c2, S, T;

void addEdge(int u, int v, int w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

bool bfs() {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[S] = 1; cur[S] = head[S];
    q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && !dep[v]) {
                dep[v] = dep[u] + 1;
                cur[v] = head[v];
                if (v == T) return true;
                q.push(v);
            }
        }
    }
    return dep[T] != 0;
}

int dfs(int u, int lim) {
    if (u == T || lim == 0) return lim;
    int used = 0;
    for (int &i = cur[u]; i; i = e[i].nxt) {
        int v = e[i].to;
        if (dep[v] == dep[u] + 1 && e[i].cap > 0) {
            int f = dfs(v, min(lim - used, e[i].cap));
            if (f > 0) {
                e[i].cap -= f;
                e[i ^ 1].cap += f;
                used += f;
                if (used == lim) break;
            } else {
                dep[v] = 0;
            }
        }
    }
    return used;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> N >> M >> c1 >> c2;
    S = c1 + N; T = c2;
    for (int i = 1; i <= N; i++) {
        if (i != c1 && i != c2) addEdge(i, i + N, 1);
    }
    for (int i = 0; i < M; i++) {
        int u, v; cin >> u >> v;
        addEdge(u + N, v, INF);
        addEdge(v + N, u, INF);
    }
    int ans = 0;
    while (bfs()) ans += dfs(S, INF);
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("S = c1 + N; T = c2;", "直接从 c1 的出点出发到达 c2 的入点，天然禁止割掉 c1 和 c2 自身"),
        ("addEdge(i, i + N, 1);", "将删去点 i 的代价 1 转化为割断其内部边的容量 1"),
        ("addEdge(u + N, v, INF);", "原图线路不可破坏，设为 INF 迫使最小割只割点内部边"),
    ],
    pitfalls=[
        "把原无向边连成 u → v 而不是 u + N → v，会绕过点内部边导致拆点完全失效。",
        "若源汇错设为 c1 和 c2 + N 且忘记给 c1, c2 内部边设 INF，最小割会直接割掉源汇本身输出 1。",
    ],
)

CH2 = CH(
    "飞行员配对方案问题", "P2756", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P2756",
    [P("共有 <code>n</code> 名飞行员，编号 <code>1..m</code> 为外籍飞行员，<code>m+1..n</code> 为英国飞行员。给定若干对可配合的 <code>(u, v)</code>（输入以 <code>-1 -1</code> 结束），求最多可同时派出多少架双人飞机并输出具体配对方案。<code>1 &le; m &le; n &le; 100</code>。")],
    sample="输入：\n5 10\n1 7\n1 8\n2 6\n2 9\n2 10\n3 7\n3 8\n4 7\n4 8\n5 10\n-1 -1\n\n输出：\n4\n1 7\n2 6\n3 8\n5 10",
    hint=["外籍飞行员与英国飞行员天然构成二分图两部，最大配对数即最大匹配。",
          "建立超级源点 S 连向外籍飞行员、英国飞行员连向超级汇点 T，所有边容量均为 1；跑完 Dinic 后如何从残量网络读出具体配对？"],
    idea=["标准二分图最大匹配转最大流：<code>S = 0, T = n + 1</code>，连 <code>S → u (1 &le; u &le; m)</code> 容量 <code>1</code>，<code>v → T (m &lt; v &le; n)</code> 容量 <code>1</code>，可搭档对连 <code>u → v</code> 容量 <code>1</code>。",
          "Dinic 在单位容量二分图上时间复杂度为 <code>O(m'&radic;n)</code>，远优于匈牙利算法最坏 <code>O(nm')</code>。",
          "配对还原：枚举外籍飞行员 <code>u = 1..m</code> 的出边，若终点 <code>v &isin; [m+1, n]</code> 且残量 <code>cap == 0</code>，说明 <code>(u, v)</code> 被选中配对。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 105;
const int MAXM = 10505;
const int INF = 1e9;

struct Edge { int to, nxt, cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1;
int m, n, S, T;

void addEdge(int u, int v, int w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

bool bfs() {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[S] = 1; cur[S] = head[S];
    q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && !dep[v]) {
                dep[v] = dep[u] + 1;
                cur[v] = head[v];
                if (v == T) return true;
                q.push(v);
            }
        }
    }
    return dep[T] != 0;
}

int dfs(int u, int lim) {
    if (u == T || lim == 0) return lim;
    int used = 0;
    for (int &i = cur[u]; i; i = e[i].nxt) {
        int v = e[i].to;
        if (dep[v] == dep[u] + 1 && e[i].cap > 0) {
            int f = dfs(v, min(lim - used, e[i].cap));
            if (f > 0) {
                e[i].cap -= f;
                e[i ^ 1].cap += f;
                used += f;
                if (used == lim) break;
            } else {
                dep[v] = 0;
            }
        }
    }
    return used;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> m >> n;
    S = 0; T = n + 1;
    for (int i = 1; i <= m; i++) addEdge(S, i, 1);
    for (int j = m + 1; j <= n; j++) addEdge(j, T, 1);
    int u, v;
    while (cin >> u >> v && !(u == -1 && v == -1)) {
        addEdge(u, v, 1);
    }
    int ans = 0;
    while (bfs()) ans += dfs(S, INF);
    cout << ans << '\n';
    for (int i = 1; i <= m; i++) {
        for (int idx = head[i]; idx; idx = e[idx].nxt) {
            int to = e[idx].to;
            if (to > m && to <= n && e[idx].cap == 0) {
                cout << i << ' ' << to << '\n';
            }
        }
    }
    return 0;
}''',
    explain=[
        ("while (cin >> u >> v && !(u == -1 && v == -1))", "按题目约定读到 -1 -1 停止建边"),
        ("if (to > m && to <= n && e[idx].cap == 0)", "过滤指向源点 0 的反向边，只输出满流的跨部匹配边"),
    ],
    pitfalls=[
        "输入第一行顺序是先 m（外籍人数）后 n（总人数），写反会导致建边范围全错。",
        "无解时只需输出 0（不要输出多余空行或 No Solution）。",
    ],
)

LESSONS = [LESSON(
    84, "网络流（一）：最大流与最小割（Dinic / ISAP）",
    "打通残量网络、成对反向边、Dinic 分层多路增广、最大流最小割定理、最小点割拆点与 ISAP 间隙优化。",
    80, ["最大流", "最小割", "Dinic", "ISAP"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：最大流 / 最小割", "《算法竞赛进阶指南》网络流初步章节"],
)]
