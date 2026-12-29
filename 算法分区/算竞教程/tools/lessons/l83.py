# -*- coding: utf-8 -*-
"""第 83 节 · 平面图与对偶图、弦图与区间图"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "一般无向图上的许多经典问题（如最大团、最小染色、最大独立集）都是 NP-hard，大规模网络最小割也往往受限于最大流复杂度；"
    "但在<b>特殊图类</b>上，几何嵌入或结构约束会让算法复杂度发生断崖式下降。本节聚焦竞赛最常考的两大特殊图类："
    "<b>平面图与对偶图</b>把网格与平面图的 s-t 最小割直接转化为对偶图最短路；"
    "<b>弦图与区间图</b>通过最大势算法（MCS）在 O(n + m) 线性时间内构造完美消除序列（PEO），一举攻克弦图判定、最大团、最小染色与最大独立集。"
))
SEC.append(Q("平面图借对偶变换把最小割降维成最短路，弦图借完美消除序列把 NP-hard 降维成线性贪心。"))

# ================================================================ 主题 1：平面图与对偶图
SEC.append(INTRO(
    "平面图与对偶图：欧拉公式与最小割转最短路",
    what=[P(
        "能画在二维平面上且任意两条边仅在端点处相交的图称为<b>平面图（Planar Graph）</b>。平面图的边把平面分割为若干连通区域，称为<b>面</b>（含最外侧的无界外表面）。"
        "把平面图的每个面变成一个新顶点，原图中每条分隔面 A 与面 B 的边变成一条连接 A、B 的等权新边，所得的新图称为原图的<b>对偶图（Dual Graph）</b>。"
    )],
    can=[L([
        "<b>欧拉公式与稀疏性</b>：连通平面图满足 <code>V - E + F = 2</code>（若有 k 个连通块则 <code>V - E + F = 1 + k</code>）；无重边无自环的简单平面图必满足 <code>E &le; 3V - 6</code>（无三角形平面图 <code>E &le; 2V - 4</code>），点数 V 的平面图边数始终为 O(V)；",
        "<b>s-t 平面图最小割转最短路</b>：若源点 s 与汇点 t 均位于外表面边界上，用辅助边 (s, t) 将外表面劈成 S<sup>*</sup> 与 T<sup>*</sup> 两个面，则原图 s-t 最小割严格等于对偶图 S<sup>*</sup> 到 T<sup>*</sup> 的最短路（O(V log V)）。"
    ])],
    frame=[
        C(r'''// N x M 网格（含左上-右下对角线）的面编号映射骨架
// 共 (N-1)*(M-1) 个单位方格，每个方格被对角线劈成左下 L 与右上 U 两个三角面
auto L = [&](int i, int j) { return 2 * (i * (m - 1) + j) + 1; };
auto U = [&](int i, int j) { return 2 * (i * (m - 1) + j) + 2; };
int S = 0, T = 2 * (n - 1) * (m - 1) + 1; // S 为左下外表面，T 为右上外表面''', "网格对偶图面编号骨架"),
        DIAG("steps", cap="平面图 s-t 最小割转对偶图最短路四步法", items=[
            "平面嵌入并给每个面编号",
            "沿 (s,t) 劈分外表面为 S* 与 T*",
            "每条原边连接其左右两侧面",
            "对偶图跑 Dijkstra(S*, T*)",
        ]),
        DIAG("compare", cap="大规模网格图最小割：最大流（Dinic）vs 对偶图最短路（Dijkstra）",
             left=("直接原图跑最大流（Dinic）", [
                 "点数 V = NM 可达 10^6，边数 E 达 3×10^6",
                 "Dinic 最坏复杂度高，大网格上极易超时（TLE）",
                 "需建反向边与分层图，内存与常数均较大",
             ]),
             right=("转对偶图跑堆优化 Dijkstra", [
                 "面数 F ≈ 2NM，边数与原图同阶",
                 "非负边权稳定 O(F log F)，10^6 级别一秒内出解",
                 "有向平面图最小割同样适用（只需将原边逆时针旋 90° 定向）",
             ])),
    ],
    cover="覆盖：平面图欧拉公式 / 对偶图构造 / 复杂度对比",
    think=[
        ("如果无向平面图中有两个指定点 s 和 t 不在同一个面上（比如 s 在网格正中心，t 在最外圈），还能直接加一条 (s, t) 辅助边转成对偶图最短路吗？",
         "结论：不能直接加辅助边转单次最短路。理由：只有当 s 与 t 位于同一个面（通常是无穷外表面）的边界上时，添加辅助边 (s, t) 才不会破坏平面性，从而干净地把该面一分为二成 S* 与 T*。若 s 在内部而 t 在外部，连接 (s, t) 必然穿插其他边破坏平面嵌入；此时一般平面图 s-t 最小割仍存在多项式算法（如沿 s 到 t 的一条路径切开图做多源最短路 / Reif 分治算法，O(V log^2 V)），但在网格题中 s、t 通常天然在左上角与右下角（同处外表面）。常见错路：忽略「s, t 同面」的前提强行套用对偶图最短路。"),
    ],
))

SEC.append(DERIVE(
    "对偶等价定理：为什么平面图 s-t 最小割严格等于对偶图 S*-T* 最短路",
    [P("问题：割是边集，最短路是路径，两者在图论定义上完全不同，为什么在平面图及其对偶图之间能够建立严格的权值等价？")],
    [("① 极小割集的对偶边构成环",
      [P("把平面图嵌入平面后，任意一个极小 s-t 割集 C 会把顶点集分成连通的含 s 部分与含 t 部分，因此 C 中每条边恰好横跨这两个区域的分界线。在对偶图中，横跨分界线的边首尾相接，恰好形成一条把区域 s 完整包围在内部、把 t 留在外部的<b>对偶简单环</b>。")],
      [P("验证：在一个 2&times;2 单方格（顶点 (0,0),(0,1),(1,0),(1,1) 加主对角线）中，割去顶边、对角线、左边这 3 条边把 (0,0) 与 (1,1) 隔开；它们在对偶图中恰好串联成「右上外表面 T<sup>*</sup> &ndash; 上三角 U &ndash; 下三角 L &ndash; 左下外表面 S<sup>*</sup>」。")]),
     ("② 劈开外表面：对偶环断成 S*-T* 路径",
      [P("因为 s 和 t 同处无穷外表面，在无穷远处补一条连接 s 与 t 的虚边，将无穷外表面沿 s-t 分割为两个独立顶点 <code>S<sup>*</sup></code>（左下侧外表面）与 <code>T<sup>*</sup></code>（右上侧外表面）。于是任意包围 s 且分离 t 的对偶简单环都必然穿过该虚边一次；删去该虚边后，每个极小 s-t 割恰好一一对应对偶图中一条从 <code>S<sup>*</sup></code> 到 <code>T<sup>*</sup></code> 的简单路径，且路径总长等于割的容量和。")],
      [P("验证：如果是有向平面图最小割（只统计从 s 侧指向 t 侧的边），只要让路径从 S<sup>*</sup> 走向 T<sup>*</sup> 时保持 s 侧在路径左侧、t 侧在路径右侧，每条原图有向边只需逆时针旋转 90&deg; 作为对偶有向边，即可实现有向割与有向最短路的严格对应。")])],
    [P("结论：当 s, t 同处外表面时，平面图 s-t 最小割（无论无向还是有向）严格等价于对偶图从 S<sup>*</sup> 到 T<sup>*</sup> 的最短路。")],
    cover="覆盖：极小割与对偶环对应 / 有向对偶边旋转法则",
    think=[
        ("在网格图中，为什么无向对偶图连双向等权边就能直接求无向最小割，而有向网格图（如 NOI2010 海拔）必须严格区分对偶边的方向？",
         "结论：因为无向割双向对称，而有向割只对「从 S 集指向 T 集」的边收费、对反向边免费。理由：无向图中无论边的哪一端在 S 集、哪一端在 T 集，只要跨越分界线就会被割掉，因此对偶路径从左穿右或从右穿左代价相同，对偶边是无向（双向等权）的。但有向图中分界线两侧身份不同（设左侧是 0 集、右侧是 1 集）：原图边若从左指向右会贡献代价 w，从右指向左则贡献 0；因此对偶路径穿过该边时，只有当原边从路径左侧指向右侧才走这条权为 w 的对偶有向边（即把原边方向逆时针旋转 90 度）。常见错路：做有向平面图最小割时把对偶边当无向边双向连权导致 WA。"),
    ],
))

SEC.append(WALK(
    "平面图对偶落地：网格最小割转对偶图 Dijkstra",
    [P('例题 · [ICPC 2006 Beijing R] 狼抓兔子 · <a href="https://www.luogu.com.cn/problem/P4001" target="_blank" rel="noopener">洛谷 P4001</a> <span class="badge diff">提高+</span> —— 给定 N &times; M 网格图（3 &le; N, M &le; 1000），依次给出横向边、纵向边与左上-右下斜向边的正整数通行容量（&le; 10<sup>6</sup>），求最少截断总容量使左上角 (1, 1) 与右下角 (N, M) 不连通。')],
    [("① 三类原边到对偶图无向边的精确映射",
      [C(r'''auto L = [&](int i, int j) { return 2 * (i * (m - 1) + j) + 1; };
auto U = [&](int i, int j) { return 2 * (i * (m - 1) + j) + 2; };
int S = 0, T = 2 * (n - 1) * (m - 1) + 1;

// 1. 横向边 (i, j)-(i, j+1)：上侧为 L(i-1,j) 或 T，下侧为 U(i,j) 或 S
for (int i = 0; i < n; ++i)
    for (int j = 0; j < m - 1; ++j) {
        int w; cin >> w;
        int up = (i == 0 ? T : L(i - 1, j));
        int dn = (i == n - 1 ? S : U(i, j));
        addEdge(up, dn, w);
    }
// 2. 纵向边 (i, j)-(i+1, j)：左侧为 U(i,j-1) 或 S，右侧为 L(i,j) 或 T
for (int i = 0; i < n - 1; ++i)
    for (int j = 0; j < m; ++j) {
        int w; cin >> w;
        int lf = (j == 0 ? S : U(i, j - 1));
        int rg = (j == m - 1 ? T : L(i, j));
        addEdge(lf, rg, w);
    }
// 3. 斜向边 (i, j)-(i+1, j+1)：直接分隔同格内的 L(i,j) 与 U(i,j)
for (int i = 0; i < n - 1; ++i)
    for (int j = 0; j < m - 1; ++j) {
        int w; cin >> w;
        addEdge(L(i, j), U(i, j), w);
    }''', "三类网格边转对偶图连边")],
      [P("每个单位方格的左上-右下对角线把方格劈成左下三角 <code>L(i,j)</code> 和右上三角 <code>U(i,j)</code>：顶边紧贴 <code>U</code>、底边紧贴 <code>L</code>、左边紧贴 <code>L</code>、右边紧贴 <code>U</code>，四个边界分别对接外表面 <code>S</code>（左/下）与 <code>T</code>（上/右）。")]) ,
     ("② 完整程序（P4001，含 N=1/M=1 边界防护与链式前向星 Dijkstra）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXV = 2000005;
const int MAXE = 6000010;
const long long INF = (1LL << 60);

int head[MAXV], to[MAXE], nxt[MAXE], ecnt = 0;
int val[MAXE];
long long distArr[MAXV];

void addEdge(int u, int v, int w) {
    to[++ecnt] = v; val[ecnt] = w; nxt[ecnt] = head[u]; head[u] = ecnt;
    to[++ecnt] = u; val[ecnt] = w; nxt[ecnt] = head[v]; head[v] = ecnt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    if (n == 1 || m == 1) {
        int ans = INT_MAX, cnt = max(n, m) - 1;
        for (int i = 0; i < cnt; ++i) {
            int w; cin >> w;
            ans = min(ans, w);
        }
        cout << (cnt == 0 ? 0 : ans) << '\n';
        return 0;
    }
    auto L = [&](int i, int j) { return 2 * (i * (m - 1) + j) + 1; };
    auto U = [&](int i, int j) { return 2 * (i * (m - 1) + j) + 2; };
    int S = 0, T = 2 * (n - 1) * (m - 1) + 1;

    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m - 1; ++j) {
            int w; cin >> w;
            int up = (i == 0 ? T : L(i - 1, j));
            int dn = (i == n - 1 ? S : U(i, j));
            addEdge(up, dn, w);
        }
    for (int i = 0; i < n - 1; ++i)
        for (int j = 0; j < m; ++j) {
            int w; cin >> w;
            int lf = (j == 0 ? S : U(i, j - 1));
            int rg = (j == m - 1 ? T : L(i, j));
            addEdge(lf, rg, w);
        }
    for (int i = 0; i < n - 1; ++i)
        for (int j = 0; j < m - 1; ++j) {
            int w; cin >> w;
            addEdge(L(i, j), U(i, j), w);
        }

    fill(distArr, distArr + T + 1, INF);
    using P = pair<long long, int>;
    priority_queue<P, vector<P>, greater<P>> pq;
    distArr[S] = 0;
    pq.push({0, S});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d != distArr[u]) continue;
        if (u == T) break;
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (distArr[v] > d + val[e]) {
                distArr[v] = d + val[e];
                pq.push({distArr[v], v});
            }
        }
    }
    cout << distArr[T] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("对偶图点数 V<sup>*</sup> &le; 2&times;10<sup>6</sup>、无向边数 &le; 3&times;10<sup>6</sup>（有向存 6&times;10<sup>6</sup> 条），采用链式前向星避免 200 万个 <code>vector</code> 的堆碎片开销，时间复杂度 O(NM log(NM))。")])],
    [P("竞赛用法：见到「大尺寸 N &times; M 网格图最小割 / 拦路 / 划分 0-1 区域最小代价」，立刻放弃最大流，用链式前向星建对偶图跑 Dijkstra。")],
    cover="覆盖：洛谷 P4001 / 网格对偶图最短路",
    tags=["模型：平面图最小割转最短路", "O(NM log(NM))", "坑：链式前向星与三角面相邻关系"],
))

# ================================================================ 主题 2：弦图与区间图
SEC.append(INTRO(
    "弦图、完美消除序列（PEO）与区间图",
    what=[P(
        "若无向图中任意长度 &ge; 4 的简单环都至少有一条连接环上不相邻两点的边（称为<b>弦</b>），则该图称为<b>弦图（Chordal Graph）</b>。"
        "若一个顶点 <code>v</code> 的所有邻点两两之间都有边（即 <code>N(v)</code> 构成一个团），称 <code>v</code> 为<b>单纯点</b>。"
        "如果把图的所有顶点排成一个序列 <code>v<sub>1</sub>, v<sub>2</sub>, ..., v<sub>n</sub></code>，使得每个 <code>v<sub>i</sub></code> 在导出子图 <code>G[{v<sub>i</sub>, ..., v<sub>n</sub>}]</code> 中都是单纯点，则称该序列为<b>完美消除序列（PEO）</b>。"
        "<b>区间图</b>（以直线上的闭区间为顶点、区间相交连边）是弦图的重要特例：把所有区间按<b>右端点从小到大</b>排序，天然就是一条 PEO。"
    )],
    can=[L([
        "<b>充要刻画</b>：一个无向图是弦图，当且仅当它存在完美消除序列（Dirac 定理）；",
        "<b>最大势算法（MCS）O(n + m)</b>：用桶链表在线性时间内求出候选 PEO，并可 O(n + m) 校验任意图是否为弦图；",
        "<b>四大经典 NP-hard 问题全部 O(n + m) 线性求解</b>：一旦拿到 PEO，弦图的最大团 &omega;(G)、最小染色 &chi;(G)、最大独立集 &alpha;(G) 与最小团覆盖 &theta;(G) 均可一遍扫描线性出解，且恒有 <code>&omega;(G) = &chi;(G)</code>、<code>&alpha;(G) = &theta;(G)</code>（完美图性质）。"
    ])],
    frame=[
        C(r'''// 最大势算法（MCS）求候选完美消除序列的核心骨架（O(n + m)）
vector<int> bucket[N];
int label[N], vis[N], seq[N], pos[N], best = 0;
// 初始把 1..n 放入 bucket[0]；从 k = n 倒序填到 1：
// 每次从 bucket[best] 取出未访问点 u，令 seq[k] = u, pos[u] = k，
// 将 u 所有未访问邻点 v 的 label[v] 加 1 并压入 bucket[label[v]]，更新 best。''', "MCS 最大势算法骨架"),
        T(["弦图经典问题", "基于 PEO 的线性算法", "复杂度"], [
            ["弦图判定", "对每个 v 找排在其后的首个邻点 u，检查 v 的其余后继邻点是否全与 u 相邻", "O(n + m)"],
            ["最大团 &omega;(G) / 最小色数 &chi;(G)", "对每个 u 统计排在其后的邻点数 |N<sup>+</sup>(u)|，答案为 max(1 + |N<sup>+</sup>(u)|)", "O(n + m)"],
            ["构造最小染色", "按 PEO 从后往前（n &rarr; 1）贪心选未在后继邻点中出现的最小颜色", "O(n + m)"],
            ["最大独立集 &alpha;(G) / 最小团覆盖", "按 PEO 从前往后（1 &rarr; n）贪心：若当前点未被标记则选入并标记其全部邻点", "O(n + m)"],
        ]),
        DIAG("flow", cap="MCS 最大势算法求 PEO 与弦图四大问题求解流程", items=[
            "初始化 label[1..n] = 0，所有点压入 bucket[0]，best = 0",
            {"c": "for (k = n; k >= 1; --k) 取 bucket[best] 中首个未访问点 u;", "t": "倒序确定 PEO 第 k 位 seq[k] = u, pos[u] = k"},
            {"c": "for (v : g[u]) if (!vis[v]) bucket[++label[v]].push_back(v);", "t": "已选邻点计数（势）加 1 并同步更新 best"},
            {"q": "需要判定原图是否真是弦图？", "yes": "对每个 u 验证其后继首邻点 w 与其余后继邻点均相连", "no": "已保证弦图则直接用 PEO 线性求团/染色/独立集"},
            "输出最大团 max(1 + |N+(u)|) 或从前往后贪心最大独立集",
        ]),
    ],
    cover="覆盖：弦图 / PEO / 区间图 / MCS 流程与四大线性解",
    think=[
        ("为什么区间图按区间的右端点从小到大排序后，一定是一条合法的完美消除序列（PEO）？",
         "结论：设区间按右端点升序排为 I_1, ..., I_n，任意点 I_i 排在后面的所有邻接区间都必然同时包含点 r_i（I_i 的右端点），因此它们两两相交构成一个团。理由：若 j > i 且区间 I_j 与 I_i 相交，由于 r_j >= r_i 且两区间相交必有 l_j <= r_i，于是 l_j <= r_i <= r_j，即实数点 r_i 同时落在所有满足 j > i 且与 I_i 相邻的区间 I_j 内部。既然它们全包含同一个点 r_i，任意两个这样的区间必在 r_i 处相交、两两有边，故 I_i 在后继导出子图中必为单纯点。常见错路：错按左端点排序或按区间长度排序，结果后继邻点不一定共享同一点而破坏单纯性。"),
    ],
))

SEC.append(DERIVE(
    "弦图完美性推导：为什么最大团等于最小色数，且前向贪心必得最大独立集",
    [P("问题：一般图求最小染色和最大独立集都是 NP-hard，为什么拥有完美消除序列 PEO 后，仅仅靠「倒序贪心染色」和「正序贪心选点」就一定能拿到全局最优解？")],
    [("① 倒序贪心染色：证明 &chi;(G) = &omega;(G)",
      [P("对任意图显然有色数下界 <code>&chi;(G) &ge; &omega;(G)</code>（一个团内的点必须两两不同色）。现在按 PEO 倒序 <code>v<sub>n</sub>, v<sub>n-1</sub>, ..., v<sub>1</sub></code> 为每个点分配未被已染色邻点用过的最小正整数颜色。当轮到 <code>v<sub>i</sub></code> 时，它已经染过色的邻点恰好就是它在 PEO 中排在后面的邻点集合 <code>N<sup>+</sup>(v<sub>i</sub>)</code>。由 PEO 定义，<code>{v<sub>i</sub>} &cup; N<sup>+</sup>(v<sub>i</sub>)</code> 是一个团，因此 <code>|N<sup>+</sup>(v<sub>i</sub>)| &le; &omega;(G) - 1</code>，可用颜色中必有至少一个属于 <code>1..&omega;(G)</code>。于是整张图至多用 <code>&omega;(G)</code> 种颜色染完，故 <code>&chi;(G) = &omega;(G) = max<sub>i</sub> (1 + |N<sup>+</sup>(v<sub>i</sub>)|)</code>。")],
      [P("验证：对两三角形共一点 <code>{1,2,3}</code> 与 <code>{3,4,5}</code>，一条 PEO 为 <code>1, 2, 4, 5, 3</code>：<code>|N<sup>+</sup>(1)|=2</code>（后继邻点 2,3 构成 3 团），其余均 &le; 2，立即得 <code>&omega; = &chi; = 3</code>。")]),
     ("② 正序贪心选独立集：证明 &alpha;(G) = &theta;(G)",
      [P("按 PEO 正序 <code>v<sub>1</sub>, v<sub>2</sub>, ..., v<sub>n</sub></code> 扫描：每当遇到一个尚未被删除的点 <code>v<sub>i</sub></code>，将它加入独立集 <code>I</code>，并把 <code>C<sub>i</sub> = {v<sub>i</sub>} &cup; N<sup>+</sup>(v<sub>i</sub>)</code> 中的剩余点全部标记删除。因为每个 <code>C<sub>i</sub></code> 都是一个团，算法结束时所有 <code>|I|</code> 个团 <code>C<sub>i</sub></code> 恰好覆盖全图顶点，给出一个大小为 <code>|I|</code> 的团覆盖（故最小团覆盖数 <code>&theta;(G) &le; |I|</code>）。而任意独立集在每个团中至多取 1 点，必有 <code>|I| &le; &alpha;(G) &le; &theta;(G) &le; |I|</code>，两头夹逼直接证得 <code>|I|</code> 就是严格最大独立集！")],
      [P("验证：在 <code>1, 2, 4, 5, 3</code> 上正序选点：先选 <code>1</code> 删去团 <code>{1,2,3}</code>，再选 <code>4</code> 删去团 <code>{4,5}</code>，得到独立集 <code>{1, 4}</code> 与 2 个覆盖团，大小均为 2，严格最优。")])],
    [P("结论：拿到 PEO 后，<code>&omega;(G) = &chi;(G) = max<sub>u</sub> (1 + |N<sup>+</sup>(u)|)</code>，正序贪心选点同时给出最大独立集与最小团覆盖，全部严格 O(n + m)。")],
    cover="覆盖：完美图等式 χ=ω 与 α=θ 的构造性证明",
    think=[
        ("在 MCS 算法中，每个节点 v 每次 label[v] 加 1 都会把 v 再次压入更高的 bucket[label[v]]，却没有从旧桶里删掉它，这样会不会导致空间或时间退化到 O(n^2)？",
         "结论：不会，总压桶次数与总弹桶次数严格不超过 n + m，时空复杂度保持严格的 O(n + m)。理由：每条无向边 (u, v) 只会在两端点中先被选出的那一个访问时触发一次 ++label，因此全过程所有节点 label 增大的总次数不超过 m。加上初始化压入 bucket[0] 的 n 次，所有桶合计最多只进出 n + m 个元素；best 指针每增大一次必伴随某点 label 增大（总增幅 <= m），故总减小次数也 <= m。当从旧桶弹出一个已访问节点时用 if (vis[u]) continue 直接 O(1) 丢弃即可，无需维护复杂的双向链表删除。常见错路：为了求最大势每轮都 O(n) 暴力扫一遍 label 数组，导致 M = 10^6、N = 10^4 时退化成 O(n^2) 超时。"),
    ],
))

SEC.append(WALK(
    "用法 · 弦图最小染色与最大团：O(n + m) 桶链表 MCS 算法",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3196" target="_blank" rel="noopener">洛谷 P3196 [HNOI2008] 神奇的国度</a> <span class="badge diff">省选-</span> —— 给定一张 N &le; 10<sup>4</sup> 个点、M &le; 10<sup>6</sup> 条边的无向弦图，求将该图相邻点染不同颜色所需的最少颜色数（最小染色数 &chi;(G)）。')],
    [("① 线性桶实现 MCS 构造 PEO",
      [C(r'''vector<vector<int>> bucket(n + 1);
vector<int> label(n + 1, 0), vis(n + 1, 0), seq(n + 1, 0), pos(n + 1, 0);
for (int i = 1; i <= n; ++i) bucket[0].push_back(i);
int best = 0;
for (int k = n; k >= 1; --k) {
    int u = 0;
    while (true) {
        while (bucket[best].empty()) --best;
        u = bucket[best].back();
        bucket[best].pop_back();
        if (!vis[u]) break;
    }
    vis[u] = 1;
    seq[k] = u;
    pos[u] = k;
    for (int v : g[u]) {
        if (!vis[v]) {
            ++label[v];
            bucket[label[v]].push_back(v);
            if (label[v] > best) best = label[v];
        }
    }
}''', "O(n + m) 桶实现 MCS 算法")],
      [P("注意 <code>k</code> 从 <code>n</code> 递减到 <code>1</code> 填充 <code>seq[k]</code>，这样得到的 <code>seq[1..n]</code> 才是正序 PEO（<code>seq[1]</code> 是原图单纯点）。")]),
     ("② 统计后继邻点数求最小染色数与完整程序（P3196）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<int>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    vector<vector<int>> bucket(n + 1);
    vector<int> label(n + 1, 0), vis(n + 1, 0), seq(n + 1, 0), pos(n + 1, 0);
    for (int i = 1; i <= n; ++i) bucket[0].push_back(i);

    int best = 0;
    for (int k = n; k >= 1; --k) {
        int u = 0;
        while (true) {
            while (bucket[best].empty()) --best;
            u = bucket[best].back();
            bucket[best].pop_back();
            if (!vis[u]) break;
        }
        vis[u] = 1;
        seq[k] = u;
        pos[u] = k;
        for (int v : g[u]) {
            if (!vis[v]) {
                ++label[v];
                bucket[label[v]].push_back(v);
                if (label[v] > best) best = label[v];
            }
        }
    }

    int ans = 0;
    for (int u = 1; u <= n; ++u) {
        int cnt = 1;
        for (int v : g[u]) {
            if (pos[v] > pos[u]) ++cnt;
        }
        ans = max(ans, cnt);
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("因为弦图满足 <code>&chi;(G) = &omega;(G) = max<sub>u</sub>(1 + |N<sup>+</sup>(u)|)</code>，只求最小色数甚至不需要模拟染色数组，一遍遍历邻接表即可在 O(n + m) 内得出答案。")])],
    [P("竞赛用法：见到题面明确说明「不存在长度 &ge; 4 的无弦环」「任意两个团交错关系满足弦性」「区间相交模型」且要求最大团、最小染色、最大独立集或判定弦图时，直接上桶链表 MCS。")],
    cover="覆盖：弦图 MCS 与最小染色 / 洛谷 P3196",
    tags=["模型：弦图 MCS + PEO", "O(n+m)", "坑：k 倒序填入与懒删除桶"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（网格对偶图三角面边界对错）：</b>方格内斜边从左上到右下时，顶边和右边贴着右上三角 <code>U</code>，底边和左边贴着左下三角 <code>L</code>；若斜边方向相反（右上到左下），相邻面对应关系也会整体变化，写前务必画一个 2&times;2 单方格核对。",
    "<b>错 2（有向平面图最小割忘记旋转对偶边方向）：</b>有向最小割只对 S 侧指向 T 侧的原边收费，把对偶边当无向边建会直接 WA；必须牢记「S 侧在路径左侧、T 侧在路径右侧」并统一逆时针旋 90&deg; 定向。",
    "<b>错 3（MCS 顺序写正了导致 PEO 倒置）：</b>MCS 选出的第一个点是 PEO 的<b>最后一个</b>点（<code>seq[n]</code>），若错写成正序 <code>seq[1..n]</code>，后续算 <code>pos[v] &gt; pos[u]</code> 或正序贪心最大独立集都会全错。",
    "<b>错 4（用普通数组暴力找最大 label）：</b>当 n = 10<sup>4</sup>、m = 10<sup>6</sup> 时 O(n<sup>2</sup>) 找最大 label 容易卡常或超时；必须用桶数组 <code>bucket[label]</code> + 惰性删除做到严格 O(n + m)。",
]))

SEC.append(REPRO(
    "手画一个 3&times;3 网格（含斜边），标出所有 8 个三角面与外表面 S/T，对照代码核验每一条横/纵/斜边的对偶端点编号。",
    "随机生成若干区间图（保证是弦图），同时跑桶链表 MCS 和指数级暴力枚举最大团/最大独立集对拍 500 组，并手写一段弦图判定函数检验非弦图（如四元环 C_4）能否被准确拒识。",
))

M = MATH("数学补给：平面图欧拉公式推论与 MCS 线性势能分析", [
    P("<b>1. 平面图边数上界 E &le; 3V - 6</b>：在无重边无自环的连通简单平面图（V &ge; 3）中，每个面至少由 3 条边围成，而每条边至多属于 2 个面的边界，因此 <code>3F &le; 2E</code>，即 <code>F &le; 2E / 3</code>。代入欧拉公式 <code>V - E + F = 2</code> 得 <code>2 = V - E + F &le; V - E / 3</code>，整理即得 <code>E &le; 3V - 6</code>。这一结论保证了任何简单平面图必定稀疏，对偶图 Dijkstra 始终是 O(V log V)。"),
    P("<b>2. 弦图判定的 O(n + m) 校验方法</b>：拿到 MCS 输出的候选 PEO <code>seq[1..n]</code> 后，无需暴力 O(deg<sup>2</sup>) 检查每个点 <code>u</code> 的后继邻点两两是否有边。只需找出 <code>N<sup>+</sup>(u)</code> 中在 PEO 里排得最靠前的那个点 <code>w</code>，把检查任务「<code>N<sup>+</sup>(u) \\ {w}</code> 是否全在 <code>N<sup>+</sup>(w)</code> 内」挂载到点 <code>w</code> 的检查清单上。最后按 PEO 扫描每个点 <code>w</code>，先用时间戳数组标记 <code>w</code> 的所有邻点，再核对挂在 <code>w</code> 上的所有点是否全部被标记，每条后继边恰好被检查 1 次，总时间严格 O(n + m)。"),
])

CHECK = [
    "能从欧拉公式推出 E <= 3V - 6，并画出网格图到对偶图的面编号与边对应关系。",
    "能推导有向平面图最小割中对偶边的定向法则，并独立写出 P4001 与 P2046 的对偶 Dijkstra。",
    "能写出 O(n + m) 桶链表 MCS 算法，并说明如何用 PEO 线性求解弦图判定、最大团、最小染色与最大独立集。",
]

CH1 = CH(
    "[TJOI2007] 小朋友", "P3852", "省选-", "https://www.luogu.com.cn/problem/P3852",
    [P("幼儿园有 N &le; 200 个小朋友，存在 M 对无向矛盾关系，且保证矛盾图中不存在长度超过 3 的无弦环（即该图是弦图）。选出尽量多互不矛盾的小朋友做游戏，求最大人数（弦图最大独立集）。")],
    sample="输入：\n5 6\n1 2\n3 2\n1 3\n3 5\n3 4\n4 5\n\n输出：\n2",
    hint=["题目保证图是弦图，先用 MCS 最大势算法求出完美消除序列 seq[1..n]。",
          "按 PEO 从前往后（k = 1 到 n）贪心：若 seq[k] 未被禁用，就选入独立集并把它的所有邻点全部禁用！"],
    idea=["利用桶链表 MCS 在 O(n + m) 时间内求出弦图的完美消除序列 seq[1..n]。",
          "维护布尔数组 banned[1..n] 初始全 0。按 k = 1..n 依次考察 u = seq[k]：若 !banned[u]，则 ans++ 并把 u 及其所有邻点标记为 banned。",
          "每选出一个 u，被新禁用的点恰好是 u 与其剩余后继邻点构成的团，因此同步构造出大小为 ans 的团覆盖，严格证明 ans = alpha(G)。总复杂度 O(n + m)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<int>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    vector<vector<int>> bucket(n + 1);
    vector<int> label(n + 1, 0), vis(n + 1, 0), seq(n + 1, 0);
    for (int i = 1; i <= n; ++i) bucket[0].push_back(i);

    int best = 0;
    for (int k = n; k >= 1; --k) {
        int u = 0;
        while (true) {
            while (bucket[best].empty()) --best;
            u = bucket[best].back();
            bucket[best].pop_back();
            if (!vis[u]) break;
        }
        vis[u] = 1;
        seq[k] = u;
        for (int v : g[u]) {
            if (!vis[v]) {
                ++label[v];
                bucket[label[v]].push_back(v);
                if (label[v] > best) best = label[v];
            }
        }
    }

    vector<int> banned(n + 1, 0);
    int ans = 0;
    for (int k = 1; k <= n; ++k) {
        int u = seq[k];
        if (!banned[u]) {
            ++ans;
            banned[u] = 1;
            for (int v : g[u]) banned[v] = 1;
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("for (int k = 1; k <= n; ++k)", "最大独立集必须按 PEO 正序从前向后贪心（与最小染色倒序相反）"),
             ("for (int v : g[u]) banned[v] = 1", "选中单纯点 u 后禁用其所有邻点，每次删去的恰是剩余子图中的一个团")],
    pitfalls=["切勿把正序贪心写反成倒序（n -> 1），倒序会先选中心大度割点（如样例中的点 3）导致只选出 1 个点 WA。",
              "若输入存在重边，本算法依然完全正确不受影响。"],
)

CH2 = CH(
    "[NOI2010] 海拔", "P2046", "省选", "https://www.luogu.com.cn/problem/P2046",
    [P("给定 (n + 1) &times; (n + 1) 的有向网格图（1 &le; n &le; 500），左上角 (0, 0) 海拔固定为 0，右下角 (n, n) 海拔固定为 1。输入依次给出西&rarr;东、北&rarr;南、东&rarr;西、南&rarr;北四类相邻有向边的人流量 w，人从海拔 u 走到海拔 v 需消耗 w &middot; max(0, h<sub>v</sub> - h<sub>u</sub>) 体力。为每个节点分配海拔使总消耗最小。")],
    sample="输入：\n1\n7\n10\n6\n5\n8\n4\n3\n9\n\n输出：\n10",
    hint=["由线性规划极值性质，必存在一组最优解使所有节点海拔只取 0 或 1，问题直接转化为有向网格图从 (0, 0) 到 (n, n) 的最小割！",
          "把 n x n 个格子编为对偶节点，左下外表面为 S*、右上外表面为 T*；沿 S* -> T* 路径保持 0 集在左、1 集在右，每条原图有向边逆时针旋转 90° 即为对应的有向对偶边。"],
    idea=["可以证明最优解中海拔只需取 {0, 1}（若存在介于 0 和 1 之间的海拔层级，把该层级整体推向 0 或 1 总有一个方向不增代价）。于是海拔为 0 的点构成 S 集、海拔为 1 的点构成 T 集，从 0 指向 1 的边贡献其人流量 w，即标准有向 s-t 最小割。",
          "建立有向对偶图：格子 (i, j)（0 <= i, j < n）编号为 i * n + j + 1，左下外表面为 S = 0，右上外表面为 T = n * n + 1。",
          "统一按「原边逆时针旋转 90°」添加单向对偶边：西->东边对应南->北对偶边，北->南边对应西->东对偶边，东->西边对应北->南对偶边，南->北边对应东->西对偶边。最后跑一遍堆优化 Dijkstra(S, T)，复杂度 O(n^2 log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXV = 250010;
const int MAXE = 1100010;
const long long INF = (1LL << 60);

int head[MAXV], to[MAXE], nxt[MAXE], val[MAXE], ecnt = 0;
long long distArr[MAXV];

void addEdge(int u, int v, int w) {
    to[++ecnt] = v;
    val[ecnt] = w;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    int S = 0, T = n * n + 1;
    auto cell = [&](int r, int c) { return r * n + c + 1; };

    // 1. 西 -> 东 (r, c) -> (r, c+1) ：对偶边 南 -> 北
    for (int r = 0; r <= n; ++r) {
        for (int c = 0; c < n; ++c) {
            int w; cin >> w;
            int south = (r == n ? S : cell(r, c));
            int north = (r == 0 ? T : cell(r - 1, c));
            addEdge(south, north, w);
        }
    }
    // 2. 北 -> 南 (r, c) -> (r+1, c) ：对偶边 西 -> 东
    for (int r = 0; r < n; ++r) {
        for (int c = 0; c <= n; ++c) {
            int w; cin >> w;
            int west = (c == 0 ? S : cell(r, c - 1));
            int east = (c == n ? T : cell(r, c));
            addEdge(west, east, w);
        }
    }
    // 3. 东 -> 西 (r, c+1) -> (r, c) ：对偶边 北 -> 南
    for (int r = 0; r <= n; ++r) {
        for (int c = 0; c < n; ++c) {
            int w; cin >> w;
            int north = (r == 0 ? T : cell(r - 1, c));
            int south = (r == n ? S : cell(r, c));
            addEdge(north, south, w);
        }
    }
    // 4. 南 -> 北 (r+1, c) -> (r, c) ：对偶边 东 -> 西
    for (int r = 0; r < n; ++r) {
        for (int c = 0; c <= n; ++c) {
            int w; cin >> w;
            int east = (c == n ? T : cell(r, c));
            int west = (c == 0 ? S : cell(r, c - 1));
            addEdge(east, west, w);
        }
    }

    fill(distArr, distArr + T + 1, INF);
    using P = pair<long long, int>;
    priority_queue<P, vector<P>, greater<P>> pq;
    distArr[S] = 0;
    pq.push({0, S});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d != distArr[u]) continue;
        if (u == T) break;
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (distArr[v] > d + val[e]) {
                distArr[v] = d + val[e];
                pq.push({distArr[v], v});
            }
        }
    }
    cout << distArr[T] << '\n';
    return 0;
}''',
    explain=[("西->东对应南->北，北->南对应西->东", "S 集 (0,0) 在路径左侧、T 集 (n,n) 在路径右侧，四类方向均严格遵循原边逆时针旋转 90°"),
             ("addEdge 为单向有向边", "与无向最小割不同，有向对偶边不能双向建边，否则会把 1->0 的免费下坡边错当成收费上坡边")],
    pitfalls=["输入四块边权顺序为：西->东、北->南、东->西、南->北，每块恰好 n*(n+1) 个数，行数列数不可写反。",
              "若方向全部取反（顺时针旋 90°），实际求的是从 (n,n) 到 (0,0) 的反向最小割，必然 WA。"],
)

LESSONS = [LESSON(
    83, "平面图与对偶图、弦图与区间图",
    "掌握平面图 s-t 最小割转对偶图最短路（含无向与有向定向法则），以及弦图 MCS 算法与 PEO 四大线性应用。",
    85, ["平面图", "对偶图", "弦图", "MCS"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki - 平面图 / 弦图", "陈丹琦《弦图与区间图》集训队论文"],
)]
