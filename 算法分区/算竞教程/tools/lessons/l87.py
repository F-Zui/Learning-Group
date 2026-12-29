# -*- coding: utf-8 -*-
"""第 87 节 · 网络流（四）：网络流经典建模与 0/1 分数规划"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "网络流在竞赛中真正的分水岭不在背板子，而在<b>建模转化</b>。"
    "本节按「最小割与最大流经典建模体系（最大权闭合子图、黑白染色最小割、DAG 拆点最小路径覆盖） → 0/1 分数规划与网络流判定」两条主线，系统梳理把组合优化与最优化比值问题压进网络流的标准套路。"
))
SEC.append(Q(
    "最大流管「一对一/多对多分配」，最小割管「二选一冲突与依赖」，费用流管「带权线性规划」，0/1 分数规划则用二分把分式极值线性化再交回网络流判定。"
))

# ================================================================ 主题 1：最大权闭合子图与经典最小割建模
SEC.append(INTRO(
    "经典建模（一）：最大权闭合子图、二元最小割与 DAG 路径覆盖",
    what=[P(
        "<b>闭合子图</b>是指有向图 <code>G = (V, E)</code> 的一个点集 <code>V'</code>，满足所有从 <code>V'</code> 出发的有向边终点仍落在 <code>V'</code> 内（即「选了某点就必须选它依赖的全部后继」）。"
        "每个点带实数/整数点权 <code>w(u)</code>，求权值和最大的闭合子图即为<b>最大权闭合子图</b>。"
        "更广义地，凡是每个元素要在「选入 <code>S</code> 集合 / 选入 <code>T</code> 集合」之间做二元决策、且存在选 <code>u</code> 必选 <code>v</code> 或不能同选冲突的题目，都能落进<b>最小割二元选择模型</b>。"
    )],
    can=[L([
        "<b>最大权闭合子图</b>：正权点 <code>u</code> 连 <code>S → u (w(u))</code>，负权点 <code>v</code> 连 <code>v → T (-w(v))</code>，原依赖边 <code>u → v</code> 连 <code>INF</code>；最大点权和 = <code>&sum;<sub>w&gt;0</sub> w(u) - 最小割</code>，方案即残量网 <code>S</code> 可达集；",
        "<b>黑白染色最小割（二分图最大点权独立集）</b>：棋盘相邻不能同选，按 <code>(i + j) &amp; 1</code> 分白黑两部，<code>S → 白 (w)</code>、<code>黑 → T (w)</code>、相邻 <code>白 → 黑 (INF)</code>，答案 = <code>总权和 - 最小割</code>；",
        "<b>DAG 最小点不相交路径覆盖</b>：拆点 <code>u</code> 与 <code>u + n</code>，原边 <code>u → v</code> 连 <code>u → v + n (1)</code>，答案 = <code>n - 最大流</code>。",
    ])],
    frame=[
        C(r'''// 最大权闭合子图标准构图（正收益实验 -> INF依赖 -> 负开销仪器）
for (int u = 1; u <= m; u++) { sumPos += p[u]; addEdge(S, u, p[u]); }
for (int v = 1; v <= n; v++) { addEdge(m + v, T, c[v]); }
for (auto [u, v] : deps)     { addEdge(u, m + v, INF); }
long long ans = sumPos - dinic(S, T);''', "最大权闭合子图最小骨架"),
        T(["经典模型", "建图核心", "答案与方案"], [
            ["最大权闭合子图", "<code>S→正(w)</code>，<code>负→T(-w)</code>，依赖边 <code>INF</code>", "<code>&sum;正权 - 最小割</code>；选 <code>S</code> 可达点"],
            ["二分图最大点权独立集", "<code>S→左(w)</code>，<code>右→T(w)</code>，冲突边 <code>左→右(INF)</code>", "<code>&sum;点权 - 最小割</code>；割边代表放弃的点"],
            ["二选一集合划分（文理分科）", "<code>S→u(选A收益)</code>，<code>u→T(选B收益)</code>，同选奖励加虚点", "<code>总收益 - 最小割</code>"],
            ["DAG 最小路径覆盖", "拆点 <code>S→u(1)</code>，<code>v+n→T(1)</code>，<code>u→v+n(1)</code>", "<code>n - 最大流</code>；满流边即路径后继"],
        ]),
        DIAG("mtree", cap="最大权闭合子图构图示例（实验 1 收益 10 依赖仪器 A、B；实验 2 收益 8 依赖 B）", root={
            "t": "源点 S",
            "kids": [
                {"t": "实验 1 (+10)", "e": "cap=10", "kids": [
                    {"t": "仪器 A (-6) → T", "e": "INF"},
                    {"t": "仪器 B (-5) → T", "e": "INF"},
                ]},
                {"t": "实验 2 (+8)", "e": "cap=8", "kids": [
                    {"t": "仪器 B (-5) → T", "e": "INF"},
                ]},
            ],
        }, note="正权和 18；最小割切掉仪器 A(6) 与仪器 B(5) 共 11，最大净收益 18 - 11 = 7（全选两个实验）"),
    ],
    cover="覆盖：最大权闭合子图 / 二元最小割 / 四大建模总表",
    think=[
        ("在黑白染色求棋盘最大点权独立集时，为什么不能把原图所有相邻格子之间的冲突边直接做成无向边，而是必须先黑白染色再把白格接 S、黑格接 T？",
         "结论：不先二分染色就无法把「相邻两个格子至少放弃一个」对应成「S 到 T 路径被割断」。理由：如果把所有点都同时连向 S，那么相邻两点 u、v 同在 S 侧时即使不删任何点也不存在通向 T 的路径，最小割就无法约束冲突；只有在二分图上把冲突边两端分置于 S 侧与 T 侧后，同时保留白格 u（不割 S→u）与黑格 v（不割 v→T）才会导通 S→u→v→T 这条合法路径，从而迫使最小割至少割掉其中一端。常见错路：在一般非二分图（含奇环）里也照搬这套最小割建图，导致模型完全失效。"),
    ],
))

SEC.append(DERIVE(
    "最大权闭合子图的核心推导：为什么「总正权 − 最小割」严格等于最大净收益",
    [P("问题：把每个正权点连 <code>S</code>、每个负权点连 <code>T</code>、依赖边连 <code>INF</code> 后，为什么一个有限容量的简单割 <code>(A, B)</code> 恰好与一个合法闭合子图一一对应，且 <code>&sum;<sub>w&gt;0</sub> w - c(A, B)</code> 恰好是该闭合子图的点权和？")],
    [("① 简单割与闭合子图一一对应",
      [P("称不包含任何 <code>INF</code> 边的割 <code>(A, B)</code> 为<b>简单割</b>。因为依赖边 <code>u → v</code> 容量为 <code>INF</code>，简单割绝不能让 <code>u &isin; A</code> 且 <code>v &isin; B</code>，这正好等价于「只要 <code>u &isin; A</code>，它的所有依赖后继 <code>v</code> 必在 <code>A</code> 中」，即 <code>A \\ {S}</code> 一定是一个<b>合法闭合子图</b>！")],
      [P("验证：反之，任取一个合法闭合子图 <code>V'</code>，令 <code>A = V' &cup; {S}</code>、<code>B = (V \\ V') &cup; {T}</code>，由于 <code>V'</code> 无指向外部的依赖边，割 <code>(A, B)</code> 不含任何 <code>INF</code> 边，必为简单割。")]),
     ("② 割容量 = 放弃的正权 + 选中的负权绝对值",
      [P("把闭合子图 <code>V'</code> 中的点按权值正负拆成 <code>V'<sup>+</sup></code> 与 <code>V'<sup>-</sup></code>，未选点拆成 <code>U<sup>+</sup></code> 与 <code>U<sup>-</sup></code>。跨简单割 <code>(A, B)</code> 的边只剩两类："
         "从 <code>S</code> 连向未选正权点 <code>U<sup>+</sup></code> 的边（总容量 <code>&sum;<sub>u&isin;U+</sub> w(u)</code>），以及从已选负权点 <code>V'<sup>-</sup></code> 连向 <code>T</code> 的边（总容量 <code>&sum;<sub>v&isin;V'-</sub> (-w(v))</code>）。"
         "因此：<code>&sum;<sub>all +</sub> w - c(A, B) = (&sum;<sub>V'+</sub> w + &sum;<sub>U+</sub> w) - (&sum;<sub>U+</sub> w + &sum;<sub>V'-</sub> (-w)) = &sum;<sub>V'+</sub> w + &sum;<sub>V'-</sub> w = w(V')</code>！")],
      [P("验证：因为 <code>&sum;<sub>all +</sub> w</code> 是常量，最大化 <code>w(V')</code> 严格等价于最小化简单割 <code>c(A, B)</code>；又最小割绝不大于空闭合子图对应的有限割，故最小割必为简单割。")])],
    [P("结论：最大权闭合子图权值和恒等于「所有正点权之和 − 最小割」，且最终残量网络中从 <code>S</code> 可达的非源点集合 <code>{u | dep[u] &gt; 0}</code> 就是一个最优闭合子图方案。")],
    cover="覆盖：简单割双射 / 闭合子图权值恒等式证明",
    think=[
        ("在太空飞行计划问题里，跑完 Dinic 结束后，如果存在多个不同的最优方案，直接取最后一次失败 bfs() 留下的 dep[u] > 0 点集，得到的方案一定是合法闭合子图吗？",
         "结论：一定是合法的最优闭合子图，且是点数最少（最小割最靠 S 侧）的那个最优闭合子图。理由：Dinic 退出循环的唯一条件是最后一次 bfs() 返回 false（即 dep[T] == 0），此时 dep[u] &gt; 0 精准刻画了残量网络中所有 S 可达点集 A；因为残量网中不存在从 A 指向 B 的残量边，当然更不可能存在容量 INF 的依赖边跨向 B，所以 A \\ {S} 必定满足全部依赖关系且割容量等于最大流。常见错路：在 bfs() 中加了提前 return true 的剪枝却在退出后依赖之前的 dep[]，需注意最后一次返回 false 的 bfs() 不会提前返回，因此 dep[] 完整准确。"),
    ],
))

SEC.append(WALK(
    "最大权闭合子图落地：收益、依赖与方案还原",
    [P('例题 · 太空飞行计划问题 · <a href="https://www.luogu.com.cn/problem/P2762" target="_blank" rel="noopener">洛谷 P2762</a> <span class="badge diff">省选/NOI-</span> —— 有 <code>m</code> 个实验与 <code>n</code> 种仪器，选做第 <code>i</code> 个实验获收益 <code>p<sub>i</sub></code> 但必须购买其依赖的若干仪器（仪器可共用，费用 <code>c<sub>j</sub></code>）。求最大净收益，并依次输出选中的实验编号、仪器编号与最大净收益。<code>1 &le; m, n &le; 50</code>。')],
    [("① 行解析建图与闭合子图构图",
      [C(r'''// 用 getline + stringstream 稳妥读入不定长的每行仪器依赖
string line;
getline(cin, line); // 吃掉第一行末尾换行符
for (int i = 1; i <= m; i++) {
    getline(cin, line);
    stringstream ss(line);
    long long p; ss >> p;
    sumPos += p;
    addEdge(S, i, p);
    int tool;
    while (ss >> tool) addEdge(i, m + tool, INF);
}''', "不定长行读入与闭合子图建图")],
      [P("洛谷本题每行实验后面的仪器数量不固定且可能带 Windows 回车符 <code>\\r</code>，使用 <code>getline</code> 配合 <code>stringstream</code> 可自动忽略多余空白与换行，杜绝读串。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 110;
const int MAXM = 3005;
const long long INF = (1LL << 50);

struct Edge { int to, nxt; long long cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1;
int m, n, S, T;

void addEdge(int u, int v, long long w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

bool bfs() {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[S] = 1; cur[S] = head[S]; q.push(S);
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
    if (!(cin >> m >> n)) return 0;
    S = 0; T = m + n + 1;
    string line;
    getline(cin, line);
    long long sumPos = 0;
    for (int i = 1; i <= m; i++) {
        getline(cin, line);
        while (line.empty()) getline(cin, line);
        stringstream ss(line);
        long long p; ss >> p;
        sumPos += p;
        addEdge(S, i, p);
        int tool;
        while (ss >> tool) addEdge(i, m + tool, INF);
    }
    for (int j = 1; j <= n; j++) {
        long long c; cin >> c;
        addEdge(m + j, T, c);
    }
    long long flow = 0;
    while (bfs()) flow += dfs(S, INF);
    bool first = true;
    for (int i = 1; i <= m; i++) {
        if (dep[i] > 0) {
            if (!first) cout << ' ';
            cout << i; first = false;
        }
    }
    cout << '\n';
    first = true;
    for (int j = 1; j <= n; j++) {
        if (dep[m + j] > 0) {
            if (!first) cout << ' ';
            cout << j; first = false;
        }
    }
    cout << '\n' << sumPos - flow << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P2762）")],
      [P("最后一次使循环退出的 <code>bfs()</code> 已把残量网 <code>S</code> 可达集完整标在 <code>dep[u] &gt; 0</code> 中，直接遍历 <code>1..m</code> 与 <code>m+1..m+n</code> 输出即可。")])],
    [P("竞赛用法：凡是题目出现「做某件事有正收益、但它前提依赖若干带负成本的资源，且资源买一次可多任务复用」，立即套最大权闭合子图。")],
    cover="覆盖：最大权闭合子图 / 方案还原 / 洛谷 P2762",
    tags=["模型：最大权闭合子图", "答案=正权和-最小割", "坑：getline 吃换行"],
    think=[
        ("如果在太空飞行计划中，某件仪器同时被多个实验依赖且费用为 0，最小割建图把仪器连向 T 容量设 0 后，它会不会因为无法被流过而被漏选？",
         "结论：不会漏选。理由：如果依赖它的某个实验 u 被选中（即 u 在残量网中 S 可达），由于依赖边 u → 仪器 j 容量为 INF，在最后一次 bfs() 时必然会从 u 经这条 INF 边把仪器 j 标为可达（dep[m + j] &gt; 0），与仪器连向 T 的边容量是否为 0 无关；如果没有任何选中实验依赖它，则是否购买它都不影响净收益。常见错路：误以为需要判断仪器到 T 的边是否满流来决定是否选中，实际上看的是 dep[m + j] &gt; 0。"),
    ],
))

# ================================================================ 主题 2：0/1 分数规划与网络流判定
SEC.append(INTRO(
    "0/1 分数规划与网络流判定：二分线性化与三大建模总览",
    what=[P(
        "<b>0/1 分数规划</b>要在一组可行决策 <code>x<sub>i</sub> &isin; {0, 1}</code>（受匹配、子图、背包、生成树或流守恒等约束）中，最大化或最小化分式目标："
        "<code>R = (&sum; a<sub>i</sub> x<sub>i</sub>) / (&sum; b<sub>i</sub> x<sub>i</sub>)</code>（要求分母 <code>&sum; b<sub>i</sub> x<sub>i</sub> &gt; 0</code>）。"
        "把目标比值与猜测值 <code>mid</code> 比较：<code>(&sum; a<sub>i</sub> x<sub>i</sub>) / (&sum; b<sub>i</sub> x<sub>i</sub>) &ge; mid</code> 等价于线性不等式 <code>&sum; (a<sub>i</sub> - mid &middot; b<sub>i</sub>) x<sub>i</sub> &ge; 0</code>！"
        "从而把非线性分式彻底转化成：<b>二分答案 <code>mid</code> + 用新权值 <code>w<sub>i</sub> = a<sub>i</sub> - mid &middot; b<sub>i</sub></code> 跑最大费用流 / 最小割 / DP / 生成树判定最大和是否 &ge; 0</b>。"
    )],
    can=[L([
        "<b>配合最大费用最大流（二分图最优比率匹配）</b>：把匹配边权设为 <code>a[i][j] - mid * b[i][j]</code>，判定最大费用是否 <code>&ge; 0</code>；",
        "<b>配合最小割（最大密度子图）</b>：求子图 <code>|E'| / |V'|</code> 最大值，二分 <code>mid</code> 后对边赋正权 <code>1</code>、点赋负权 <code>-mid</code> 跑最大权闭合子图判定；",
        "<b>配合背包 DP / 负环（如洛谷 P4377 / P3199）</b>：同一个二分线性化外壳，只换内层 <code>check(mid)</code> 引擎。",
    ])],
    frame=[
        C(r'''// 0/1 分数规划通用二分框架（求最大比值）
double l = 0.0, r = 1e4;
for (int iter = 0; iter < 55; iter++) { // 固定迭代次数比 while(r-l>eps) 更稳
    double mid = 0.5 * (l + r);
    if (check(mid)) l = mid;            // 存在方案使 sum(a - mid * b) >= 0
    else r = mid;
}''', "0/1 分数规划实数二分骨架"),
        DIAG("flow", cap="0/1 分数规划联合网络流判定完整流程", items=[
            "确定比值上下界 [l, r] 与固定二分轮数（如 55 次）",
            {"c": "w(u, v) = a[u][v] - mid * b[u][v];", "t": "按当前 mid 线性化构造新权值网络"},
            {"c": "maxVal = runNetworkFlow(mid);", "t": "跑费用流 / 最小割求线性化最优值"},
            {"q": "maxVal >= 0（带浮点容差 -1e-9）？", "yes": "比值 mid 可行，令 l = mid", "no": "比值过高，令 r = mid"},
            "输出保留指定小数位数的 l",
        ]),
        DIAG("compare", cap="网络流三大建模范式总览与识别信号",
             left=("最大流 / 最小割范式", [
                 "最大流：配对、资源分配、DAG 最小路径覆盖",
                 "最小割：二选一划分、最大权闭合子图、黑白染色独立集",
                 "特征：约束只含容量或非 0 即 1 的冲突/依赖",
                 "答案常形如：最大流值 或 总收益 − 最小割",
             ]),
             right=("费用流 / 分数规划范式", [
                 "费用流：带单价运输、指派、均分、线性规划对偶",
                 "上下界流：边或点有最小经过次数 [low, high]",
                 "0/1 分数规划：目标是 sum(a)/sum(b) 的最值",
                 "解法：外层二分 mid，内层线性化后调用网络流判定",
             ])),
    ],
    cover="覆盖：0/1 分数规划 / 网络流三大范式总览",
    think=[
        ("实数二分 0/1 分数规划时，为什么竞赛中通常写 for (int iter = 0; iter < 55; iter++) 固定迭代次数，而不是 while (r - l > 1e-8)？",
         "结论：固定迭代次数可以彻底避免浮点精度极限导致的死循环（TLE），同时精准控制时间复杂度。理由：当答案数值本身较大（例如达到 1e6）时，double 仅有约 53 位有效二进制尾数，相邻可表示浮点数的间距可能大于 1e-8，此时 while (r - l > 1e-8) 会因 mid == l 或 mid == r 陷入死循环；而迭代 55 次可把区间缩小 2^55 倍（超过 3e16 倍），既保证 1e-6 输出精度又绝对可控。常见错路：把 eps 设为 1e-12 写 while 循环导致在大数据上 TLE。"),
    ],
))

SEC.append(DERIVE(
    "0/1 分数规划单调性与浮点 SPFA 判定的关键细节",
    [P("问题：凭什么 <code>f(mid) = max<sub>x</sub> &sum;(a<sub>i</sub> - mid &middot; b<sub>i</sub>) x<sub>i</sub></code> 一定关于 <code>mid</code> 单调？且当费用流的边权变成 <code>double</code> 浮点数时，SPFA 会遇到什么陷阱？")],
    [("① 线性化函数 f(mid) 的严格单调递减性",
      [P("对任意一个固定合法方案 <code>x</code>，因分母 <code>&sum; b<sub>i</sub> x<sub>i</sub> &gt; 0</code>，函数 <code>g<sub>x</sub>(mid) = &sum; a<sub>i</sub> x<sub>i</sub> - mid &middot; (&sum; b<sub>i</sub> x<sub>i</sub>)</code> 是斜率严格为负的一次函数。"
         "多个严格递减函数的逐点最大值 <code>f(mid) = max<sub>x</sub> g<sub>x</sub>(mid)</code> 必然仍严格单调递减，且 <code>f(mid) &ge; 0 &hArr; max R &ge; mid</code>，因此满足二分的单调性前提！")],
      [P("验证：若某方案有 <code>a = 10, b = 4</code>（比值 2.5），另一方案有 <code>a = 6, b = 2</code>（比值 3.0）。当 <code>mid = 2.8</code> 时 <code>f(2.8) = max(10 - 11.2, 6 - 5.6) = +0.4 &ge; 0</code>，故最优比值 &ge; 2.8。")]),
     ("② 浮点费用流防死循环：必须带 EPS 松弛",
      [P("当费用流边权为 <code>double</code> 时，正反向边权之和 <code>c + (-c)</code> 经过多次浮点加减后可能出现 <code>-1e-16</code> 的微小舍入误差，使原本费用为 0 的双向环被 SPFA 误判为负环，导致无限松弛 TLE！"
         "因此在浮点 SPFA 中，松弛条件必须写成 <code>dis[v] &gt; dis[u] + e[i].cost + 1e-9</code>（最小费用）或 <code>dis[v] &lt; dis[u] + e[i].cost - 1e-9</code>（最大费用）。")],
      [P("验证：在 <code>P3705</code> 中 <code>n &le; 100</code>，把 <code>EPS = 1e-9</code> 放入松弛判断后，任何 <code>10<sup>-15</sup></code> 级浮点噪声都无法触发无效松弛，SPFA 稳定收敛。")])],
    [P("结论：<code>f(mid)</code> 严格单调递减保证了 0/1 分数规划二分的正确性；落地到浮点费用流时，必须在最短路松弛中引入 <code>EPS = 1e-9</code> 屏蔽舍入噪声。")],
    cover="覆盖：分数规划单调性证明 / 浮点费用流 EPS 防死循环",
    think=[
        ("在 0/1 分数规划求最小比值（而非最大比值）时，check(mid) 的判定条件和二分方向应该怎么改？",
         "结论：令 f(mid) = min sum(a_i - mid * b_i) x_i；若 f(mid) <= 0 说明存在比值 <= mid 的方案，此时令 r = mid，否则令 l = mid。理由：不等式 sum(a)/sum(b) <= mid 在分母为正时等价于 sum(a - mid * b) <= 0，只要所有可行方案里的最小值 f(mid) <= 0，就证明最优最小比值不超过 mid，可以继续往左半区间压缩上界 r。常见错路：求最小比值时忘记把内层改成求最小值，或者仍按最大比值去更新 l = mid，导致二分跑向错误一端。"),
    ],
))

SEC.append(WALK(
    "0/1 分数规划 + 费用流落地：最优比率二分图匹配",
    [P('例题 · [SDOI2017] 新生舞会 · <a href="https://www.luogu.com.cn/problem/P3705" target="_blank" rel="noopener">洛谷 P3705</a> <span class="badge diff">省选/NOI-</span> —— <code>n</code> 名男生与 <code>n</code> 名女生两两配对，第 <code>i</code> 男与第 <code>j</code> 女配对贡献喜悦度 <code>a[i][j]</code> 与不协调度 <code>b[i][j]</code>。求最大化的比值 <code>(&sum; a) / (&sum; b)</code>，保留 6 位小数。<code>1 &le; n &le; 100</code>，<code>1 &le; a, b &le; 10<sup>4</sup></code>。')],
    [("① 线性化建图与带 EPS 的浮点费用流判定",
      [C(r'''// 最小费用最大流求最小化 sum(-(a - mid * b))，等价于最大化 sum(a - mid * b)
bool check(double mid) {
    tot = 1;
    memset(head, 0, sizeof(head));
    for (int i = 1; i <= n; i++) {
        addEdge(S, i, 1, 0.0);
        addEdge(n + i, T, 1, 0.0);
        for (int j = 1; j <= n; j++)
            addEdge(i, n + j, 1, mid * b[i][j] - a[i][j]); // 取相反数转最小费用
    }
    double minCost = 0.0;
    while (spfa()) { /* 回溯推流，累加 minCost += f * dis[T] */ }
    return minCost <= EPS; // 即 max sum(a - mid * b) >= 0
}''', "分数规划 check(mid) 建图与判定")],
      [P("把边权设为 <code>mid * b[i][j] - a[i][j]</code>（即 <code>-(a - mid * b)</code>）直接套最小费用最大流；若最终最小总费用 <code>&le; 0</code>，说明存在完美匹配满足 <code>&sum;(a - mid &middot; b) &ge; 0</code>。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 210;
const int MAXM = 11005;
const double INF = 1e18;
const double EPS = 1e-9;

struct Edge { int to, nxt, cap; double cost; } e[MAXM * 2];
int head[MAXN], preV[MAXN], preE[MAXN], incf[MAXN], tot;
double dis[MAXN];
bool inq[MAXN];
int n, S, T, a[105][105], b[105][105];

void addEdge(int u, int v, int cap, double cost) {
    e[++tot] = {v, head[u], cap, cost};  head[u] = tot;
    e[++tot] = {u, head[v], 0,  -cost};  head[v] = tot;
}

bool spfa() {
    fill(dis, dis + T + 1, INF);
    memset(inq, 0, sizeof(inq));
    queue<int> q;
    dis[S] = 0.0; incf[S] = 1e9; inq[S] = true; q.push(S);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        inq[u] = false;
        for (int i = head[u]; i; i = e[i].nxt) {
            int v = e[i].to;
            if (e[i].cap > 0 && dis[v] > dis[u] + e[i].cost + EPS) {
                dis[v] = dis[u] + e[i].cost;
                incf[v] = min(incf[u], e[i].cap);
                preV[v] = u; preE[v] = i;
                if (!inq[v]) { inq[v] = true; q.push(v); }
            }
        }
    }
    return dis[T] < INF / 2;
}

bool check(double mid) {
    tot = 1;
    memset(head, 0, sizeof(head));
    for (int i = 1; i <= n; i++) {
        addEdge(S, i, 1, 0.0);
        addEdge(n + i, T, 1, 0.0);
        for (int j = 1; j <= n; j++) {
            addEdge(i, n + j, 1, mid * b[i][j] - a[i][j]);
        }
    }
    double minCost = 0.0;
    while (spfa()) {
        int f = incf[T];
        minCost += f * dis[T];
        for (int u = T; u != S; u = preV[u]) {
            int id = preE[u];
            e[id].cap -= f;
            e[id ^ 1].cap += f;
        }
    }
    return minCost <= EPS;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    S = 0; T = 2 * n + 1;
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++) cin >> a[i][j];
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++) cin >> b[i][j];
    double l = 0.0, r = 10000.0;
    for (int iter = 0; iter < 50; iter++) {
        double mid = 0.5 * (l + r);
        if (check(mid)) l = mid;
        else r = mid;
    }
    cout << fixed << setprecision(6) << l << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P3705）")],
      [P("二分 50 轮将 <code>[0, 10000]</code> 区间缩至 <code>10<sup>-11</sup></code> 级，远超 6 位小数精度要求；注意实数二分每轮重建图必须重置 <code>tot = 1</code> 与 <code>head[] = 0</code>。")])],
    [P("竞赛用法：见到 <code>(&sum; a) / (&sum; b)</code> 最值，第一时间写二分线性化 <code>a - mid * b</code>，再根据约束结构把内层换成费用流、最小割、KM、生成树或背包（如洛谷 P4377）。")],
    cover="覆盖：0/1 分数规划 + 费用流 / 洛谷 P3705",
    tags=["模型：0/1分数规划+费用流", "二分线性化", "坑：浮点SPFA加EPS"],
    think=[
        ("如果把 P3705 的二分图数据规模放大到 n = 400（边数 1.6e5），外层二分 50 次里每次跑 SPFA 费用流还能过吗？应该怎么优化内层？",
         "结论：n = 400 时 50 次 SPFA 费用流会 TLE，需要换更快的内层判定算法或缩小二分次数。理由：一方面纯 1 对 1 完美匹配可直接用第 68 节 O(n³) BFS 版 KM 算法替代费用流，常数降低一个量级；另一方面可用 Dinkelbach 迭代法（用当前最优方案的真实比值 sum(a)/sum(b) 直接作为下一轮的 mid），通常只需 5~8 次迭代即可精确收敛，比 50 轮二分快 6 倍以上。常见错路：只盯着优化二分常数，却忘了内层换 KM 或改用 Dinkelbach 迭代。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（最大权闭合子图误计入负权点到总和）：</b>公式必须是「<b>所有正权之和</b> − 最小割」，绝不能把负权点也加进 <code>sumPos</code>。",
    "<b>错 2（黑白染色连双向冲突边）：</b>棋盘黑白染色后，冲突边只需从白格单向连向黑格（容量 <code>INF</code>），若错误把白格和黑格都连向 <code>S</code> 或搞反方向会导致割不掉冲突。",
    "<b>错 3（浮点费用流忘加 <code>EPS</code>）：</b><code>dis[v] &gt; dis[u] + e[i].cost</code> 不加 <code>+ 1e-9</code> 容易被浮点舍入误差卡进死循环。",
    "<b>错 4（DAG 路径覆盖未区分「点不相交」与「点可相交」）：</b>直接拆点跑 <code>n - 最大流</code> 只适用于<b>点不相交</b>路径覆盖；若允许路径共用顶点，必须先对 DAG 跑一次 Floyd 传递闭包，再对闭包图跑拆点最大流。",
]))

SEC.append(REPRO(
    "手画一个 3&times;3 带权网格，按黑白染色建图手算最小割并核对最大点权独立集；再手画 5 点 DAG 核对拆点最大流与最小路径覆盖数的对应关系。",
    "将 P3705 的二分改为 Dinkelbach 迭代法（初值 <code>mid = 0</code>，每次把当前最优匹配的真实比值赋给 <code>mid</code> 直到收敛），对比两种做法的迭代次数与耗时。",
))

M = MATH("数学补给：线性规划对偶视角与最大密度子图推导", [
    P("网络流与线性规划存在深刻的强对偶关系：最小费用最大流本质上是求解带全 unimodular（全幺模）约束矩阵的线性规划，因此整数容量必有整数最优解；而最小割的对偶线性规划就是最大流，二元选择变量 <code>x<sub>u</sub> &isin; {0, 1}</code> 对应的截断约束 <code>x<sub>u</sub> - x<sub>v</sub> &le; y<sub>uv</sub></code> 恰好化归为有向边 <code>(u, v)</code> 的割代价。"),
    P("0/1 分数规划与最小割结合的另一代表是<b>最大密度子图</b>（求非空导出子图最大化 <code>|E(V')| / |V'|</code>）：二分密度 <code>g</code>，判定 <code>max(|E'| - g|V'|) &ge; 0</code>。把每条原图边看成点权 <code>+1</code> 的点、原图每个顶点看成点权 <code>-g</code> 的点，边点依赖其两个端点（容量 <code>INF</code>），即直接化归为本节的<b>最大权闭合子图</b>（需排除空集，可用每个点连向 <code>T</code> 容量 <code>U + 2g - deg(u)</code> 的标准小图优化）。"),
])

CHECK = [
    "能不看笔记说出最大权闭合子图、黑白染色独立集、DAG 最小路径覆盖的建图方式与答案公式。",
    "能从残量网络正确还原最大权闭合子图方案（<code>dep[u] &gt; 0</code>）与 DAG 路径覆盖的每条路径。",
    "能熟练把 <code>(&sum; a)/(&sum; b)</code> 分式最值用二分线性化，并避免浮点 SPFA 的精度死循环。",
]

CH1 = CH(
    "方格取数问题", "P2774", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P2774",
    [P("给定 <code>m &times; n</code> 的非负整数权值网格，选出若干两两不相邻（四连通不共边）的格子，使所选格子的权值和最大。<code>1 &le; m, n &le; 100</code>。")],
    sample="输入：\n3 3\n1 2 3\n3 2 3\n2 3 1\n\n输出：\n11",
    hint=["网格图是天然的二分图：按坐标和 (i + j) 的奇偶性把格子分成黑白两部，任意相邻两格必定异色。",
          "要求总权值最大等价于「放弃的格子总权值最小」，怎样用最小割表达「相邻白格与黑格不能同时保留」？"],
    idea=["黑白染色转二分图最小割：设格子 <code>(i, j)</code> 编号 <code>id(i, j) = (i - 1) * n + j</code>，建 <code>S = 0, T = m * n + 1</code>。",
          "若 <code>(i + j) % 2 == 0</code>（白格），连 <code>S → u</code> 容量 <code>a[i][j]</code>，并向四连通相邻的黑格 <code>v</code> 连容量 <code>INF</code> 的有向边；若 <code>(i + j) % 2 == 1</code>（黑格），连 <code>v → T</code> 容量 <code>a[i][j]</code>。",
          "割断 <code>S → u</code> 表示放弃白格 <code>u</code>，割断 <code>v → T</code> 表示放弃黑格 <code>v</code>；由于冲突边容量 <code>INF</code> 不可割，任意有限割都保证没有相邻两格同时保留。最大取数和 = <code>&sum; a[i][j] - Dinic(S, T)</code>。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 10005;
const int MAXM = 60005;
const long long INF = (1LL << 50);

struct Edge { int to, nxt; long long cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1;
int m, n, S, T;

void addEdge(int u, int v, long long w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

bool bfs() {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[S] = 1; cur[S] = head[S]; q.push(S);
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
    cin >> m >> n;
    S = 0; T = m * n + 1;
    long long total = 0;
    const int dx[4] = {-1, 1, 0, 0}, dy[4] = {0, 0, -1, 1};
    auto id = [&](int i, int j) { return (i - 1) * n + j; };
    for (int i = 1; i <= m; i++) {
        for (int j = 1; j <= n; j++) {
            long long w; cin >> w;
            total += w;
            int u = id(i, j);
            if (((i + j) & 1) == 0) {
                addEdge(S, u, w);
                for (int d = 0; d < 4; d++) {
                    int ni = i + dx[d], nj = j + dy[d];
                    if (ni >= 1 && ni <= m && nj >= 1 && nj <= n) {
                        addEdge(u, id(ni, nj), INF);
                    }
                }
            } else {
                addEdge(u, T, w);
            }
        }
    }
    long long flow = 0;
    while (bfs()) flow += dfs(S, INF);
    cout << total - flow << '\n';
    return 0;
}''',
    explain=[
        ("if (((i + j) & 1) == 0)", "按棋盘黑白染色划分二分图两部，白格接源、黑格接汇"),
        ("addEdge(u, id(ni, nj), INF);", "相邻两格冲突边设 INF，禁止同时保留"),
        ("cout << total - flow;", "总点权减去最小放弃代价即为最大点权独立集"),
    ],
    pitfalls=[
        "网格点数可达 100 * 100 = 10000，边数约 30000（含反向边 60000），数组维度必须开够 MAXN = 10005, MAXM = 60005。",
        "m 行 n 列的编号公式是 (i - 1) * n + j，写错成 (i - 1) * m + j 会在非方阵上越界或错连。",
    ],
)

CH2 = CH(
    "最小路径覆盖问题", "P2764", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P2764",
    [P("给定 <code>n</code> 个点、<code>m</code> 条边的有向无环图（DAG），用最少条互不相交（点不交）的有向路径覆盖全部 <code>n</code> 个顶点，输出每条路径经过的点序列以及最少路径数。<code>1 &le; n &le; 150</code>，<code>1 &le; m &le; 6000</code>。")],
    sample="输入：\n11 12\n1 2\n1 3\n1 4\n2 5\n3 6\n4 7\n5 8\n6 9\n7 10\n8 11\n9 11\n10 11\n\n输出：\n1 2 5 8 11\n3 6 9\n4 7 10\n3",
    hint=["初始把每个点看作一条独立路径，共 n 条路径；每选一条边 (u, v) 把 u 所在路径尾部接到 v 所在路径头部，路径总数减少 1。",
          "由于每个点至多连出 1 条后继、至多接入 1 条前驱，且原图是 DAG 不存在环，这正好等价于拆点二分图的最大匹配！"],
    idea=["拆点建二分图：每个点 <code>u &isin; [1, n]</code> 拆为左部出点 <code>u</code> 与右部入点 <code>u + n</code>，建 <code>S = 0, T = 2n + 1</code>。",
          "连 <code>S → u (1)</code>、<code>u + n → T (1)</code>，对原 DAG 每条有向边 <code>u → v</code> 连 <code>u → v + n (1)</code>。每增加 1 单位匹配就合并两条路径使路径数减 1，故最少路径数 = <code>n - 最大流</code>。",
          "路径还原：扫描左部点 <code>u = 1..n</code> 的出边，若连向右部点 <code>v + n</code> 的边满流（<code>cap == 0</code>），记录 <code>nxt[u] = v</code> 并标记 <code>hasPrev[v] = true</code>；最后对所有 <code>!hasPrev[i]</code> 的起点沿 <code>nxt[]</code> 链顺序输出即可。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 310;
const int MAXM = 7005;
const int INF = 1e9;

struct Edge { int to, nxt, cap; } e[MAXM * 2];
int head[MAXN], cur[MAXN], dep[MAXN], tot = 1;
int n, m, S, T, nxtNode[160];
bool hasPrev[160];

void addEdge(int u, int v, int w) {
    e[++tot] = {v, head[u], w}; head[u] = tot;
    e[++tot] = {u, head[v], 0}; head[v] = tot;
}

bool bfs() {
    memset(dep, 0, sizeof(dep));
    queue<int> q;
    dep[S] = 1; cur[S] = head[S]; q.push(S);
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
    cin >> n >> m;
    S = 0; T = 2 * n + 1;
    for (int i = 1; i <= n; i++) {
        addEdge(S, i, 1);
        addEdge(i + n, T, 1);
    }
    for (int i = 0; i < m; i++) {
        int u, v; cin >> u >> v;
        addEdge(u, v + n, 1);
    }
    int flow = 0;
    while (bfs()) flow += dfs(S, INF);
    for (int u = 1; u <= n; u++) {
        for (int idx = head[u]; idx; idx = e[idx].nxt) {
            int v = e[idx].to;
            if (v > n && v <= 2 * n && e[idx].cap == 0) {
                nxtNode[u] = v - n;
                hasPrev[v - n] = true;
            }
        }
    }
    for (int i = 1; i <= n; i++) {
        if (!hasPrev[i]) {
            for (int u = i; u; u = nxtNode[u]) {
                if (u != i) cout << ' ';
                cout << u;
            }
            cout << '\n';
        }
    }
    cout << n - flow << '\n';
    return 0;
}''',
    explain=[
        ("addEdge(u, v + n, 1);", "左部出点连向右部入点，保证每点出度入度各至多 1"),
        ("nxtNode[u] = v - n; hasPrev[v - n] = true;", "由满流匹配边串联出路径链表并标出非起点"),
    ],
    pitfalls=[
        "输出顺序是先输出全部路径，最后一行再输出最少路径数 n - flow，顺序反了会直接 WA。",
        "本模型依赖原图是 DAG（无环）；若原图有环，最大匹配可能选出闭环而非路径。",
    ],
)

LESSONS = [LESSON(
    87, "网络流（四）：网络流经典建模与 0/1 分数规划",
    "掌握最大权闭合子图、黑白染色最小割、DAG 拆点最小路径覆盖以及 0/1 分数规划二分线性化联合网络流判定。",
    85, ["最大权闭合子图", "线性规划建模", "0/1分数规划"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：网络流建模 / 分数规划", "胡伯涛《最小割模型在信息学竞赛中的应用》"],
)]
