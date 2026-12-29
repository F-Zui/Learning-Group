# -*- coding: utf-8 -*-
"""第 86 节 · 网络流（三）：有上下界的网络流"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "经典网络流默认每条边的流量下界都是 <code>0</code>；当题目强制要求每条边（或每个点）的流量必须落在区间 <code>[low, high]</code> 内时，就需要<b>有上下界的网络流</b>。"
    "本节按「无源汇/有源汇上下界可行流、最大流与最小流 → 有上下界的最小费用可行流」两条主线，把看似复杂的五类子问题全部统一为「先满流下界 + 盈亏数组 <code>du[]</code> + 超级源汇 <code>SS / TT</code>」一套骨架。"
))
SEC.append(Q(
    "先把每条边强制流满下界 low，再把破坏掉的流量守恒打包成每个点的盈亏 du[i]，交给超级源汇 SS 与 TT 用普通最大流/费用流补平。"
))

# ================================================================ 主题 1：上下界可行流、最大流与最小流
SEC.append(INTRO(
    "上下界可行流、最大流与最小流：盈亏数组 du[] 与回边 T → S",
    what=[P(
        "在有向图 <code>G = (V, E)</code> 中，每条边 <code>e = (u, v)</code> 要求流量满足 <code>low(e) &le; f(e) &le; high(e)</code>。"
        "拆解方法只有一步：令 <code>f(e) = low(e) + g(e)</code>，其中自由流 <code>g(e) &isin; [0, high(e) - low(e)]</code>。"
        "强制流满 <code>low(e)</code> 后，起点 <code>u</code> 净流出增加 <code>low(e)</code>（记 <code>du[u] -= low(e)</code>），终点 <code>v</code> 净流入增加 <code>low(e)</code>（记 <code>du[v] += low(e)</code>）。"
        "新建超级源汇 <code>SS, TT</code>：<code>du[i] &gt; 0</code> 则连 <code>SS → i</code> 容量 <code>du[i]</code>；<code>du[i] &lt; 0</code> 则连 <code>i → TT</code> 容量 <code>-du[i]</code>。对 <code>SS → TT</code> 跑普通最大流，当且仅当全部出边满流（<code>flow == &sum;<sub>du&gt;0</sub> du[i]</code>）时存在合法循环流！"
    )],
    can=[L([
        "<b>无源汇上下界可行流</b>：直接对 <code>SS → TT</code> 跑 Dinic，满流即有解，每条边真实流量为 <code>low(e) + 反向边残量</code>；",
        "<b>有源汇上下界可行流 / 最大流 / 最小流</b>：加一条回边 <code>T → S</code> 容量 <code>[0, INF]</code> 转为无源汇；判可行后，<b>最大流</b>在残量网直接再跑 <code>Dinic(S, T)</code> 累加，<b>最小流</b>拆掉回边后在残量网跑 <code>Dinic(T, S)</code> 退流相减。",
    ])],
    frame=[
        C(r'''// 统一加边函数：连自由容量 high - low，并累计点盈亏 du[]
void addBounded(int u, int v, long long low, long long high) {
    addEdge(u, v, high - low);
    du[u] -= low;
    du[v] += low;
}
// 汇总盈亏到超级源汇 SS, TT
long long need = 0;
for (int i = 1; i <= T; i++) {
    if (du[i] > 0) { addEdge(SS, i, du[i]); need += du[i]; }
    else if (du[i] < 0) { addEdge(i, TT, -du[i]); }
}''', "上下界网络流统一建图骨架"),
        T(["问题类型", "核心操作与最终答案"], [
            ["无源汇可行流", "直接跑 <code>Dinic(SS, TT)</code>，有解当且仅当 <code>flow == need</code>"],
            ["有源汇可行流", "加回边 <code>T → S (INF)</code>，跑 <code>Dinic(SS, TT)</code>，可行流值 <code>F<sub>0</sub> = 回边反向边残量</code>"],
            ["有源汇最大流", "先求可行流 <code>F<sub>0</sub></code>；删除回边（或不删），在残量网跑 <code>Dinic(S, T)</code>，答案为 <code>F<sub>0</sub> + add</code>（不删回边则直接等于 <code>Dinic(S, T)</code>）"],
            ["有源汇最小流", "先求可行流 <code>F<sub>0</sub></code>；<b>必须删掉回边 <code>T → S</code></b>，在残量网跑 <code>Dinic(T, S)</code> 得 <code>ret</code>，答案为 <code>F<sub>0</sub> - ret</code>"],
        ]),
        DIAG("steps", cap="上下界转普通网络流的四步通用模板", items=[
            "每条边先流满下界 low，图上只连差值 high - low",
            "累加每点盈亏：du[u] -= low，du[v] += low",
            "du[i] &gt; 0 连 SS → i，du[i] &lt; 0 连 i → TT",
            "跑 Dinic(SS, TT) 检验满流（有源汇先加 T → S）",
        ]),
    ],
    cover="覆盖：盈亏数组 du[] / 四类上下界统一建图 / 答案公式",
    think=[
        ("有源汇上下界可行流中，加了回边 T → S 容量 INF 后，为什么可行流大小 F0 恰好等于回边 T → S 对应的反向边残量？",
         "结论：因为回边 T → S 上流过的每一单位流量，都对应原网络中从 S 流向 T 的 1 单位净流量。理由：原网络中除 S 和 T 外其余点均满足流量守恒，加上回边 T → S 后 S 与 T 也被强制满足守恒，因此 S 的净流出必然全部汇总到 T，再经唯一的回边 T → S 流回 S 闭合循环；而正向边 T → S 的实际流量就存在其成对反向边的残量 cap 中。常见错路：把 Dinic(SS, TT) 的返回值 need 误当成 S 到 T 的可行流大小。"),
    ],
))

SEC.append(DERIVE(
    "最大流加跑与最小流退流的推导：为什么残量网不会破坏下界",
    [P("问题：求完 <code>SS → TT</code> 的可行流 <code>F<sub>0</sub></code> 后，我们在残量网络里继续跑 <code>S → T</code>（求最大流）或拆掉回边跑 <code>T → S</code>（求最小流）。为什么二次推流绝不会让任何边的流量跌破下界 <code>low</code> 或跑进 <code>SS / TT</code>？")],
    [("① 残量网络天然锁死 [low, high] 范围",
      [P("每条原边在图上只放入了自由容量 <code>high - low</code>，反向边记录的是当前已推的自由流 <code>g(e) &isin; [0, high - low]</code>。"
         "无论后续怎么增广或退流，<code>g(e)</code> 永远被限制在 <code>[0, high - low]</code> 内，于是真实流量 <code>f(e) = low + g(e)</code> 自动满足 <code>low &le; f(e) &le; high</code>，且所有中间点的流量守恒始终保持。")],
      [P("验证：某边要求 <code>[3, 7]</code>，建图容量为 <code>4</code>。可行流阶段走了 <code>2</code>（真实流量 <code>5</code>），残量正向剩 <code>2</code>、反向剩 <code>2</code>；最小流阶段哪怕沿反向边退满 <code>2</code>，真实流量也只是降回 <code>3</code>，绝不会小于下界。")]),
     ("② 为什么 SS / TT 不会干扰，而回边在最小流中必须删掉",
      [P("<code>SS → TT</code> 满流后，所有 <code>SS → i</code> 正向残量为 <code>0</code>（无法从 <code>SS</code> 出去），所有 <code>i → TT</code> 正向残量为 <code>0</code>（无法进入 <code>TT</code>），因此 <code>SS</code> 和 <code>TT</code> 不可能出现在任何二次增广路上。"
         "但在求<b>最小流</b>跑 <code>T → S</code> 退流时，如果不把容量为 <code>INF</code> 的回边 <code>T → S</code> 置零，<code>T</code> 就会直接沿着回边把 <code>INF</code> 流量推向 <code>S</code>，导致退流量变成无穷大！")],
      [P("验证：求最大流时，删掉回边后跑 <code>Dinic(S, T)</code> 返回增量 <code>add</code>，总最大流 <code>F<sub>0</sub> + add</code>；求最小流时，删掉回边 <code>e[backFwd].cap = e[backRev].cap = 0</code> 后跑 <code>Dinic(T, S)</code> 返回最大可退回流 <code>ret</code>，总最小流 <code>F<sub>0</sub> - ret</code>。")])],
    [P("结论：残量网络自动维护上下界合法性，<code>SS/TT</code> 已成孤立死端点无需显式删除；求最大流与最小流只需拆掉回边 <code>T → S</code> 后分别从 <code>S → T</code> 增广或从 <code>T → S</code> 退流。")],
    cover="覆盖：残量网锁死上下界证明 / 拆回边退流原理",
    think=[
        ("在求「有源汇上下界最大流」时，有人说可以不删回边 T → S，直接把回边留着跑 Dinic(S, T)，此时 Dinic(S, T) 的返回值直接就是最终最大流（不用加 F0），这是真的吗？",
         "结论：是真的，但容易写错，竞赛中更推荐显式删回边后用 F0 + Dinic(S, T)。理由：回边 T → S 上已有流量 F0，因此其反向边 S → T 的残量恰好是 F0；保留回边直接跑 Dinic(S, T) 时，算法会自动把这条 S → T 反向边上的 F0 一起推过去，再加上原图的剩余增量 add，返回值恰为 F0 + add。常见错路：既没有删回边又在返回值上额外加了一次 F0，导致结果多算了一个 F0。"),
    ],
))

SEC.append(WALK(
    "上下界最小流落地：每条边至少经过一次的最小覆盖次数",
    [P('例题 · 清理雪道 · <a href="https://www.luogu.com.cn/problem/P4843" target="_blank" rel="noopener">洛谷 P4843</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n</code> 个地点及若干条有向雪道（DAG），每次可从任意地点出发沿雪道滑行至任意终点，要求每条雪道至少被滑过 1 次，求最少滑行次数。<code>1 &le; n &le; 100</code>。')],
    [("① 建模：每条雪道设下界 1，虚拟源汇接所有点",
      [C(r'''// S = n+1, T = n+2, SS = n+3, TT = n+4
for (int i = 1; i <= n; i++) {
    addEdge(S, i, INF); // 可从任意点出发
    addEdge(i, T, INF); // 可在任意点结束
    int cnt; cin >> cnt;
    while (cnt--) {
        int v; cin >> v;
        addBounded(i, v, 1, INF); // 每条雪道至少经过 1 次
    }
}''', "清理雪道上下界建图"),
       DIAG("flow", cap="有源汇上下界最小流完整执行流程", items=[
           "连 S → i (INF)、i → T (INF)，雪道 u → v 按 [1, INF] 建图并计 du[]",
           "根据 du[] 连超级源汇 SS / TT，并统计总需求 need",
           {"c": "addEdge(T, S, INF); backFwd = tot - 1; backRev = tot;", "t": "加回边 T → S 转为无源汇网络"},
           {"q": "Dinic(SS, TT) == need？", "yes": "记 F0 = e[backRev].cap，置零回边正反向容量", "no": "无可行流（本题必有解）"},
           {"c": "ans = F0 - dinic(T, S);", "t": "在残量网反向退流，输出最小滑行次数"},
       ])],
      [P("每 1 单位从 <code>S</code> 流向 <code>T</code> 的流对应一次完整滑行路线，要求雪道 <code>(u, v)</code> 至少被经过 1 次即等价于边流量下界为 <code>1</code>，求最少路线数即求 <code>S → T</code> 的有源汇上下界最小流。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 115;
const int MAXM = 20005;
const long long INF = (1LL << 50);

struct Edge { int to, nxt; long long cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1;
long long du[MAXN];
int n, S, T, SS, TT;

void addEdge(int u, int v, long long w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

void addBounded(int u, int v, long long low, long long high) {
    addEdge(u, v, high - low);
    du[u] -= low;
    du[v] += low;
}

bool bfs(int src, int dst) {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[src] = 1; cur[src] = head[src];
    q.push(src);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && !dep[v]) {
                dep[v] = dep[u] + 1;
                cur[v] = head[v];
                if (v == dst) return true;
                q.push(v);
            }
        }
    }
    return dep[dst] != 0;
}

long long dfs(int u, int dst, long long lim) {
    if (u == dst || lim == 0) return lim;
    long long used = 0;
    for (int &i = cur[u]; i; i = e[i].nxt) {
        int v = e[i].to;
        if (dep[v] == dep[u] + 1 && e[i].cap > 0) {
            long long f = dfs(v, dst, min(lim - used, e[i].cap));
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

long long dinic(int src, int dst) {
    long long flow = 0;
    while (bfs(src, dst)) flow += dfs(src, dst, INF);
    return flow;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    S = n + 1; T = n + 2; SS = n + 3; TT = n + 4;
    for (int i = 1; i <= n; i++) {
        addEdge(S, i, INF);
        addEdge(i, T, INF);
        int cnt; cin >> cnt;
        while (cnt--) {
            int v; cin >> v;
            addBounded(i, v, 1, INF);
        }
    }
    long long need = 0;
    for (int i = 1; i <= T; i++) {
        if (du[i] > 0) { addEdge(SS, i, du[i]); need += du[i]; }
        else if (du[i] < 0) { addEdge(i, TT, -du[i]); }
    }
    addEdge(T, S, INF);
    int backFwd = tot - 1, backRev = tot;
    dinic(SS, TT); // 本题必有可行流
    long long F0 = e[backRev].cap;
    e[backFwd].cap = e[backRev].cap = 0; // 拆掉回边 T -> S
    long long ret = dinic(T, S);
    cout << F0 - ret << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P4843）")],
      [P("Dinic 函数把源点 <code>src</code> 与汇点 <code>dst</code> 作为参数传入，两次调用分别执行 <code>dinic(SS, TT)</code> 和 <code>dinic(T, S)</code>，结构干净且不易写串全局变量。")])],
    [P("竞赛用法：DAG 边覆盖（每条边至少走一次的最少路径数）或矩阵行列下界最小和，都是有源汇上下界最小流的经典招牌题。")],
    cover="覆盖：有源汇上下界最小流 / 洛谷 P4843",
    tags=["模型：上下界最小流", "拆回边反向退流", "坑：必须置零回边"],
    think=[
        ("清理雪道这题里，能不能不加回边 T → S，直接把原图的 S、T 去掉？如果不加 S 和 T 会出什么问题？",
         "结论：不能直接去掉 S 和 T。理由：如果去掉 S、T 而只保留原 DAG 边，每条雪道强制流满下界 1 后，所有入度为 0 的起点 du &lt; 0、出度为 0 的终点 du &gt; 0，在无源汇模型里根本不存在任何可行循环流（更无法最小化总出发次数）；引入 S、T 及 S → i、i → T 边后，才等价于允许在任意点自由开启和结束一条路径。常见错路：试图直接把每个点连到 SS / TT 而不经过统一的 S 和 T，结果无法对总滑行次数执行反向退流最小化。"),
    ],
))

# ================================================================ 主题 2：有上下界的最小费用可行流
SEC.append(INTRO(
    "有上下界的最小费用可行流：下界必付费用 + 超级源汇费用流",
    what=[P(
        "当带上下界 <code>[low, high]</code> 的每条边还带有单位费用 <code>cost</code>（且图无负费用环）时，求满足所有上下界约束的<b>最小总费用可行流</b>。"
        "拆解公式与最大流完全一致：强制流满下界 <code>low(e)</code> 时直接把必付费用 <code>low(e) &times; cost(e)</code> 累加到基础答案 <code>baseCost</code>，残余容量 <code>high(e) - low(e)</code> 连边费用仍为 <code>cost(e)</code>，超级源汇的盈亏补偿边 <code>SS → i</code> 与 <code>i → TT</code> 费用全部设为 <code>0</code>。"
    )],
    can=[L([
        "<b>无源汇 / 有源汇上下界最小费用可行流</b>：有源汇加回边 <code>T → S</code>（容量 <code>[0, INF]</code>、费用 <code>0</code>；若限制总流量为 <code>[L, R]</code> 则按上下界连），对 <code>SS → TT</code> 跑一次最小费用最大流，最终总费用 = <code>baseCost + minCost</code>；",
        "<b>顺带解决含初始负权环的普通费用流</b>：把负权边 <code>(u, v, cap, -w)</code> 先流满（<code>baseCost -= cap * w</code>，<code>du[u] -= cap, du[v] += cap</code>），再建反向正权边 <code>(v, u, cap, +w)</code>，即可消去所有负权边。",
    ])],
    frame=[
        C(r'''void addBoundedCost(int u, int v, long long low, long long high, long long cost) {
    baseCost += low * cost;            // 必付下界费用
    if (high > low) addEdge(u, v, high - low, cost);
    du[u] -= low;
    du[v] += low;
}''', "上下界费用流建边骨架"),
        DIAG("compare", cap="上下界最大/最小流 vs 上下界最小费用可行流",
             left=("上下界最大流 / 最小流", [
                 "只关心流量极值，边无费用",
                 "先跑 Dinic(SS, TT) 检验可行性",
                 "最大流在残量网加跑 Dinic(S, T)",
                 "最小流拆回边后跑 Dinic(T, S) 退流",
             ]),
             right=("上下界最小费用可行流", [
                 "关心总费用最小，下界先累加 low * cost",
                 "有源汇加回边 T → S（费用 0）转无源汇",
                 "只跑一遍 MCMF(SS, TT) 即可直接出答案",
                 "最终答案 = baseCost + minCost",
             ])),
    ],
    cover="覆盖：上下界费用流 / baseCost 累加 / 与最大最小流对比",
))

SEC.append(DERIVE(
    "上下界费用流的一遍出解原理：为什么不需二次增广",
    [P("问题：在有源汇上下界最小流里我们需要拆回边跑第二次 Dinic；为什么在「有源汇上下界最小费用可行流」（无负环、非负边权）里，只对 <code>SS → TT</code> 跑一遍最小费用最大流就是最终答案？")],
    [("① 任意可行流与 SS → TT 满流一一对应",
      [P("加上费用为 <code>0</code>、容量 <code>[0, INF]</code> 的回边 <code>T → S</code> 后，原网络中任意满足上下界的合法流 <code>f</code> 都对应一条让 <code>SS → TT</code> 满流的流 <code>g</code>，且真实总费用恒等于 <code>baseCost + cost(g)</code>。"
         "由于 <code>baseCost</code> 是常数，最小化原网络总费用严格等价于在 <code>SS → TT</code> 满流的前提下最小化 <code>cost(g)</code>！")],
      [P("验证：若图上有边 <code>1 → 2</code> 要求 <code>[1, INF]</code>、费用 <code>5</code>，且允许从 <code>2</code> 免费回到 <code>1</code>（费用 <code>0</code>）。<code>baseCost = 5</code>，<code>du[1] = -1, du[2] = +1</code>，<code>SS → 2 → 1 → TT</code> 推流 <code>1</code> 费用 <code>0</code>，总费用 <code>5 + 0 = 5</code>。")]),
     ("② 边权全非负保证不会主动走多余绕圈",
      [P("因为 <code>SS → TT</code> 的最大流值固定为 <code>need = &sum;<sub>du&gt;0</sub> du[i]</code>，最小费用最大流算法在找到满足 <code>need</code> 的最小费用路径后即停止；所有边权非负保证了不会为了凑流量而额外产生无意义的负费用绕圈。")],
      [P("验证：若题目还额外要求「同时在满足上下界的基础上让 <code>S → T</code> 流量最大」，则需先跑 <code>MCMF(SS, TT)</code>，再删回边跑 <code>MCMF(S, T)</code>。")])],
    [P("结论：求上下界最小费用可行流（所有边满足上下界且总费用最小）只需加回边 <code>T → S (INF, 0)</code> 后跑一遍 <code>MCMF(SS, TT)</code>，答案为 <code>baseCost + minCost</code>。")],
    cover="覆盖：上下界最小费用可行流一遍出解证明",
    think=[
        ("在上下界最小费用可行流里，如果每条边下界为 1、上界为 INF，写代码时 addEdge(u, v, high - low, cost) 里 high - low 直接写成 INF 会影响正确性吗？",
         "结论：不影响正确性，且是竞赛常见简写。理由：当上界本质上是无限制（无穷大）时，INF - 1 与 INF 在语义上都代表大于任何可能总流量的充足容量，只要 INF 选得足够大（如 1e9 或 1LL &lt;&lt; 50 且不会在求和时溢出）即可；但若某条边上界是有限整数 high（例如 [low, high] = [2, 5]），则必须严格传 high - low = 3，绝不能偷懒。常见错路：在有有限上界的题里也直接传 high 而忘记减 low，导致流量突破上界 WA。"),
    ],
))

SEC.append(WALK(
    "用法 · 上下界最小费用可行流（每条剧情线至少看一次）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4043" target="_blank" rel="noopener">洛谷 P4043 [AHOI2014/JSOI2014] 支线剧情</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n</code> 个剧情点与若干条带耗时 <code>t</code> 的有向剧情边（DAG）。每次从剧情点 <code>1</code> 出发沿剧情边前进，可在任意节点重新开始新一轮游戏，求看完所有剧情边（每条边至少走 1 次）的最小总耗时。<code>n &le; 300</code>，总边数 <code>&le; 5000</code>。')],
    [("① 建模：任意点可免费重开回 1，转为无源汇上下界费用流",
      [C(r'''// 节点 1..n，SS = 0, TT = n + 1
for (int i = 1; i <= n; i++) {
    if (i > 1) addEdge(i, 1, INF, 0); // 任意剧情点可随时重开回到 1，费用 0
    int k; cin >> k;
    while (k--) {
        int b; long long t; cin >> b >> t;
        addBoundedCost(i, b, 1, INF, t); // 每条剧情边流量 [1, INF]，费用 t
    }
}''', "支线剧情建图")],
      [P("把「从任意点 <code>i</code> 结束并重新从 <code>1</code> 开始」直接建成免费回边 <code>i → 1</code>（容量 <code>INF</code>、费用 <code>0</code>），整张图立刻成为无源汇上下界最小费用可行流，一遍 MCMF 出解。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 310;
const int MAXM = 6505;
const long long INF = (1LL << 60);

struct Edge { int to, nxt; long long cap, cost; } e[MAXM * 2];
int head[MAXN], preV[MAXN], preE[MAXN], tot = 1;
long long du[MAXN], dis[MAXN], incf[MAXN], baseCost = 0;
bool inq[MAXN];
int n, SS, TT;

void addEdge(int u, int v, long long cap, long long cost) {
    e[++tot] = {v, head[u], cap, cost};  head[u] = tot;
    e[++tot] = {u, head[v], 0,  -cost};  head[v] = tot;
}

void addBoundedCost(int u, int v, long long low, long long high, long long cost) {
    baseCost += low * cost;
    if (high > low) addEdge(u, v, high - low, cost);
    du[u] -= low;
    du[v] += low;
}

bool spfa() {
    fill(dis, dis + TT + 1, INF);
    memset(inq, 0, sizeof(inq));
    queue<int> q;
    dis[SS] = 0; incf[SS] = INF; inq[SS] = true; q.push(SS);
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
    return dis[TT] < INF;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    SS = 0; TT = n + 1;
    for (int i = 1; i <= n; i++) {
        if (i > 1) addEdge(i, 1, INF, 0);
        int k; cin >> k;
        while (k--) {
            int b; long long t; cin >> b >> t;
            addBoundedCost(i, b, 1, INF, t);
        }
    }
    for (int i = 1; i <= n; i++) {
        if (du[i] > 0) addEdge(SS, i, du[i], 0);
        else if (du[i] < 0) addEdge(i, TT, -du[i], 0);
    }
    long long minCost = 0;
    while (spfa()) {
        long long f = incf[TT];
        minCost += f * dis[TT];
        for (int u = TT; u != SS; u = preV[u]) {
            int id = preE[u];
            e[id].cap -= f;
            e[id ^ 1].cap += f;
        }
    }
    cout << baseCost + minCost << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P4043）")],
      [P("边数不超过 <code>5600</code>，SPFA 费用流轻松通过；务必注意最终输出是 <code>baseCost + minCost</code>，不可漏掉必付的下界耗时。")])],
    [P("竞赛用法：「每条边至少走一次、总耗时最小、可多次从起点重启」就是上下界最小费用可行流的标准信号。")],
    cover="覆盖：上下界费用流落地 / 洛谷 P4043",
    tags=["模型：上下界最小费用可行流", "baseCost + minCost", "坑：漏加下界必付费用"],
    think=[
        ("在 P4043 支线剧情中，如果题目不是每次都从 1 重开，而是只允许「总重开次数不超过 K 次」，应该怎么修改建图？",
         "结论：新建汇点 T，把所有 i → 1 改为 i → T（容量 INF、费用 0），再单独连一条回边 T → 1，容量设为 K、费用 0 即可。理由：所有重开路径都必须先汇聚到 T，再经过总闸门 T → 1 返回起点 1，于是闸门容量 K 就精准限制了总游戏轮数不超过 K（若求不到满流则说明 K 次以内无法看完所有剧情）。常见错路：直接把每条 i → 1 的容量都改成 K，那样限制的是每个点各自重开 K 次而非全局总次数。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（盈亏符号 <code>du[]</code> 写反）：</b>每条边 <code>u → v</code> 强制流满 <code>low</code> 后，<code>u</code> 是流出所以 <code>du[u] -= low</code>，<code>v</code> 是流入所以 <code>du[v] += low</code>；最后 <code>du[i] &gt; 0</code> 表示净流入过多、需要额外流出，所以连 <code>SS → i</code>，反之连 <code>i → TT</code>，正负号不可搞混。",
    "<b>错 2（求最小流忘拆回边）：</b>不把回边 <code>T → S</code> 及其反向边容量置 0 就跑 <code>Dinic(T, S)</code>，会直接沿回边推流 <code>INF</code> 导致答案变负。",
    "<b>错 3（回边记录错下标）：</b>加完回边 <code>addEdge(T, S, INF)</code> 后，正向边是 <code>tot - 1</code>，反向边才是 <code>tot</code>，<code>F<sub>0</sub></code> 应读 <code>e[tot].cap</code> 而非 <code>e[tot - 1].cap</code>。",
    "<b>错 4（漏加 <code>baseCost</code> 或漏判无解）：</b>上下界费用流忘加 <code>low * cost</code> 会少算所有必走边的费用；有可行性判定的题目必须在第一次 <code>Dinic(SS, TT)</code> 后检查 <code>flow == need</code>。",
]))

SEC.append(REPRO(
    "以 4 点小图手推一遍「无源汇可行流 → 有源汇最大流 → 有源汇最小流」的每条边残量变化，核对 <code>F<sub>0</sub> + add</code> 与 <code>F<sub>0</sub> - ret</code> 的数值。",
    "合上代码默写 <code>addBounded</code>、拆回边退流与 <code>addBoundedCost</code> 三段核心逻辑，并独立重做 P4843 与 P4043。",
))

M = MATH("数学补给：上下界可行流与点守恒方程组的等价性", [
    P("设原图每条边 <code>e = (u, v)</code> 的流量为 <code>f(e) = low(e) + g(e)</code>，则点 <code>x</code> 的流量守恒方程 <code>&sum;<sub>in</sub> f - &sum;<sub>out</sub> f = 0</code> 可改写为：<code>&sum;<sub>in</sub> g - &sum;<sub>out</sub> g = &sum;<sub>out</sub> low - &sum;<sub>in</sub> low = -du[x]</code>。"),
    P("当 <code>du[x] &gt; 0</code> 时，需要自由流 <code>g</code> 在点 <code>x</code> 处净流出 <code>du[x]</code>，这等价于从超级源 <code>SS</code> 强制注入 <code>du[x]</code> 的流量给 <code>x</code>；当 <code>du[x] &lt; 0</code> 时，需要自由流在 <code>x</code> 处净流入 <code>-du[x]</code>，等价于向超级汇 <code>TT</code> 强制吸走 <code>-du[x]</code>。注意到所有边的 <code>low(e)</code> 在 <code>du</code> 求和时一加一减相互抵消，故 <code>&sum;<sub>du&gt;0</sub> du[x] = &sum;<sub>du&lt;0</sub> (-du[x])</code> 恒成立，两边总需求天然相等。"),
])

CHECK = [
    "能不看笔记写出 <code>du[u] -= low; du[v] += low</code> 以及 <code>SS / TT</code> 连边方向。",
    "能分清有源汇上下界「可行流 / 最大流 / 最小流」在残量网二次增广时的区别。",
    "能把带点权下界或边权下界的费用题统一建模为上下界最小费用可行流。",
]

CH1 = CH(
    "80人环游世界", "P4553", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P4553",
    [P("有 <code>N</code> 个国家和 <code>M</code> 个人，第 <code>i</code> 个国家必须恰好被 <code>V<sub>i</sub></code> 个人经过；给定所有单向直飞航线 <code>i → j</code>（<code>i &lt; j</code>）的票价（<code>-1</code> 表示无航线）。每人可任选起点国家出发、任选终点国家结束，求总人数不超过 <code>M</code> 且满足各国访问次数要求时的最小总机票费用。<code>1 &le; N &le; 100</code>，<code>1 &le; M &le; 79</code>。")],
    sample="输入：\n3 2\n1 1 1\n1 -1\n1\n\n输出：\n1",
    hint=["「国家 i 恰好被 V_i 个人经过」是点的流量上下界约束 [V_i, V_i]，怎么转成边的上下界？",
          "把每个国家拆成入点 i 与出点 i + N，中间连容量 [V_i, V_i]、费用 0 的边；总人数不超过 M 则由回边 T → S 的容量 M 来限制。"],
    idea=["拆点处理点流量上下界：国家 <code>i</code> 拆成 <code>i</code>（入点）和 <code>i + N</code>（出点），连 <code>i → i + N</code> 流量 <code>[V<sub>i</sub>, V<sub>i</sub>]</code>、费用 <code>0</code>（因 <code>high == low</code>，自由容量为 0，只需更新 <code>du[i] -= V<sub>i</sub>, du[i+N] += V<sub>i</sub></code>）。",
          "建源点 <code>S = 2N + 1</code>、汇点 <code>T = 2N + 2</code>：每人可任选起点和终点，连 <code>S → i</code> 与 <code>i + N → T</code>（容量 <code>INF</code>、费用 <code>0</code>）；航线 <code>i → j</code> 连 <code>i + N → j</code>（容量 <code>INF</code>、费用 <code>w</code>）。",
          "总人数不超过 <code>M</code>，连回边 <code>T → S</code> 容量 <code>M</code>、费用 <code>0</code>；建立超级源汇 <code>SS, TT</code> 跑一遍最小费用最大流即得最小总费用。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 215;
const int MAXM = 12005;
const long long INF = (1LL << 60);

struct Edge { int to, nxt; long long cap, cost; } e[MAXM * 2];
int head[MAXN], preV[MAXN], preE[MAXN], tot = 1;
long long du[MAXN], dis[MAXN], incf[MAXN];
bool inq[MAXN];
int N, M, S, T, SS, TT;

void addEdge(int u, int v, long long cap, long long cost) {
    e[++tot] = {v, head[u], cap, cost};  head[u] = tot;
    e[++tot] = {u, head[v], 0,  -cost};  head[v] = tot;
}

bool spfa() {
    fill(dis, dis + TT + 1, INF);
    memset(inq, 0, sizeof(inq));
    queue<int> q;
    dis[SS] = 0; incf[SS] = INF; inq[SS] = true; q.push(SS);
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
    return dis[TT] < INF;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> N >> M;
    S = 2 * N + 1; T = 2 * N + 2; SS = 2 * N + 3; TT = 2 * N + 4;
    for (int i = 1; i <= N; i++) {
        long long v; cin >> v;
        du[i] -= v;
        du[i + N] += v;
        addEdge(S, i, INF, 0);
        addEdge(i + N, T, INF, 0);
    }
    for (int i = 1; i < N; i++) {
        for (int j = i + 1; j <= N; j++) {
            long long w; cin >> w;
            if (w != -1) addEdge(i + N, j, INF, w);
        }
    }
    addEdge(T, S, M, 0); // 至多 M 人出发
    for (int i = 1; i <= T; i++) {
        if (du[i] > 0) addEdge(SS, i, du[i], 0);
        else if (du[i] < 0) addEdge(i, TT, -du[i], 0);
    }
    long long minCost = 0;
    while (spfa()) {
        long long f = incf[TT];
        minCost += f * dis[TT];
        for (int u = TT; u != SS; u = preV[u]) {
            int id = preE[u];
            e[id].cap -= f;
            e[id ^ 1].cap += f;
        }
    }
    cout << minCost << '\n';
    return 0;
}''',
    explain=[
        ("du[i] -= v; du[i + N] += v;", "流量恰好为 [V_i, V_i] 的内部边自由容量为 0，直接记入盈亏即可"),
        ("addEdge(T, S, M, 0);", "回边容量设为 M，限制全局总出发人数不超过 M"),
    ],
    pitfalls=[
        "航线输入是上三角矩阵（第 i 行只有 N - i 个数，对应 i+1 到 N），循环下标写错会读串数据。",
        "航线必须从出点 i + N 连到入点 j，错连成 i → j 会绕过国家访问次数约束。",
    ],
)

CH2 = CH(
    "士兵占领", "P4311", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P4311",
    [P("有一个 <code>M &times; N</code> 的棋盘，其中 <code>K</code> 个格子有障碍不能放士兵（其余格子至多放 1 个）。要求第 <code>i</code> 行至少放 <code>L<sub>i</sub></code> 个士兵、第 <code>j</code> 列至少放 <code>C<sub>j</sub></code> 个士兵，求最少共需放置多少个士兵；若无解输出 <code>JIONG!</code>。<code>1 &le; M, N &le; 100</code>。")],
    sample="输入：\n4 4 4\n1 1 1 1\n0 1 0 3\n1 4\n2 2\n3 3\n4 3\n\n输出：\n4",
    hint=["每放一个士兵在 (i, j)，就同时给第 i 行贡献 1 个名额、给第 j 列贡献 1 个名额——这恰好对应一条从「行 i」流向「列 j」的 1 单位流。",
          "行下界 L_i 与列下界 C_j 分别写在 S → 行 i 与 列 j → T 的边上，转化为有源汇上下界最小流并检验可行性！"],
    idea=["二分图上下界建模：点 <code>1..M</code> 表示行，<code>M+1..M+N</code> 表示列，再建 <code>S, T, SS, TT</code>。",
          "<code>S → 行 i</code> 连容量 <code>[L<sub>i</sub>, INF]</code>（第 <code>i</code> 行至少 <code>L<sub>i</sub></code> 个士兵）；<code>列 j → T</code> 连容量 <code>[C<sub>j</sub>, INF]</code>（第 <code>j</code> 列至少 <code>C<sub>j</sub></code> 个士兵）；每个非障碍格子 <code>(i, j)</code> 连 <code>行 i → 列 j</code> 容量 <code>[0, 1]</code>（至多放 1 个士兵）。",
          "加回边 <code>T → S (INF)</code>，跑 <code>Dinic(SS, TT)</code>：若流量小于 <code>need</code> 则无解输出 <code>JIONG!</code>；否则记录 <code>F<sub>0</sub></code>，拆掉回边后跑 <code>Dinic(T, S)</code> 退流，输出 <code>F<sub>0</sub> - ret</code>。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 215;
const int MAXM = 12005;
const long long INF = (1LL << 50);

struct Edge { int to, nxt; long long cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1;
long long du[MAXN];
bool ban[105][105];
int M, N, K, S, T, SS, TT, L[105], C[105];

void addEdge(int u, int v, long long w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

void addBounded(int u, int v, long long low, long long high) {
    addEdge(u, v, high - low);
    du[u] -= low;
    du[v] += low;
}

bool bfs(int src, int dst) {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[src] = 1; cur[src] = head[src]; q.push(src);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && !dep[v]) {
                dep[v] = dep[u] + 1;
                cur[v] = head[v];
                if (v == dst) return true;
                q.push(v);
            }
        }
    }
    return dep[dst] != 0;
}

long long dfs(int u, int dst, long long lim) {
    if (u == dst || lim == 0) return lim;
    long long used = 0;
    for (int &i = cur[u]; i; i = e[i].nxt) {
        int v = e[i].to;
        if (dep[v] == dep[u] + 1 && e[i].cap > 0) {
            long long f = dfs(v, dst, min(lim - used, e[i].cap));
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

long long dinic(int src, int dst) {
    long long flow = 0;
    while (bfs(src, dst)) flow += dfs(src, dst, INF);
    return flow;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> M >> N >> K;
    for (int i = 1; i <= M; i++) cin >> L[i];
    for (int j = 1; j <= N; j++) cin >> C[j];
    for (int i = 0; i < K; i++) {
        int x, y; cin >> x >> y;
        ban[x][y] = true;
    }
    S = M + N + 1; T = M + N + 2; SS = M + N + 3; TT = M + N + 4;
    for (int i = 1; i <= M; i++) addBounded(S, i, L[i], INF);
    for (int j = 1; j <= N; j++) addBounded(M + j, T, C[j], INF);
    for (int i = 1; i <= M; i++)
        for (int j = 1; j <= N; j++)
            if (!ban[i][j]) addEdge(i, M + j, 1);
    long long need = 0;
    for (int i = 1; i <= T; i++) {
        if (du[i] > 0) { addEdge(SS, i, du[i]); need += du[i]; }
        else if (du[i] < 0) { addEdge(i, TT, -du[i]); }
    }
    addEdge(T, S, INF);
    int backFwd = tot - 1, backRev = tot;
    if (dinic(SS, TT) < need) {
        cout << "JIONG!\n";
        return 0;
    }
    long long F0 = e[backRev].cap;
    e[backFwd].cap = e[backRev].cap = 0;
    long long ret = dinic(T, S);
    cout << F0 - ret << '\n';
    return 0;
}''',
    explain=[
        ("addBounded(S, i, L[i], INF); addBounded(M + j, T, C[j], INF);", "分别用上下界表达每行至少 L_i、每列至少 C_j 个士兵"),
        ("if (dinic(SS, TT) < need) cout << \"JIONG!\\n\";", "满流检验一次性覆盖所有行列无解情况"),
    ],
    pitfalls=[
        "障碍坐标输入可能存在重复点，务必用布尔数组 ban[x][y] 去重后再建边。",
        "无解输出字符串为 JIONG!（全大写加英文感叹号），拼错会直接 WA。",
    ],
)

LESSONS = [LESSON(
    86, "网络流（三）：有上下界的网络流",
    "用盈亏数组 du[] 与超级源汇 SS/TT 统一无源汇可行流、有源汇最大/最小流以及上下界最小费用可行流。",
    85, ["上下界网络流", "可行流", "最大流/最小流"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：有上下界的网络流", "《算法竞赛进阶指南》网络流进阶专题"],
)]
