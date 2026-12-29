# -*- coding: utf-8 -*-
"""第 128 节 · 概率与期望 DP 进阶（含高斯消元解有环期望）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("概率与期望 DP 在竞赛中有两道分水岭：第一道是<b>转移方向的选择</b>——在有向无环图（DAG）上，倒推期望只需一个数组即可直接得出答案，而顺推若不乘到达概率极易出错；第二道是<b>转移图带环</b>——一旦随机过程可以反复走回旧状态（例如无向图随机游走），拓扑序不复存在，必须把期望方程改写为线性方程组，用<b>列主元高斯消元</b>一次性求解。本节按「DAG 倒推与线性性 → 有环期望与高斯消元」两步展开。"))
SEC.append(Q("期望 DP 的第一原则是「能倒推就不顺推」；当状态转移出现环导致无法倒推时，立刻把每个状态的转移方程移项，交给 O(n³) 列主元高斯消元。"))

# ================================================================ 主题 1：DAG 期望 DP（倒推法）
SEC.append(INTRO(
    "DAG 上的期望 DP：为什么倒推比顺推更稳",
    what=[P("在有向无环转移图上求从起点 <code>1</code> 到终点 <code>n</code> 的期望代价（路径长度、步数或得分）时，<b>倒推法</b>定义状态 <code>f[u]</code> 为「<b>已经处在状态 <code>u</code> 时，走到终点的剩余期望代价</b>」。边界条件唯一落在终点 <code>f[n] = 0</code>，最终所求答案直接就是 <code>f[1]</code>。")],
    can=[L(["<b>单数组线性求解</b>：利用全期望公式 <code>f[u] = &Sigma; p(u &rarr; v) &middot; (f[v] + w(u, v))</code>，按反图拓扑序（或记忆化 DFS）在 <code>O(n + m)</code> 内直接算出所有 <code>f[u]</code>；",
            "<b>结合期望线性性</b>：若总代价可拆成若干阶段或边的贡献和 <code>E[X + Y] = E[X] + E[Y]</code>，即便各阶段不独立也能线性拆分；",
            "<b>边界</b>：倒推要求转移图严格无环（DAG）；若存在自环（如停留原地的概率 <code>p</code>），可先移项化成 <code>(1 - p) f[u] = ...</code> 消去自环；若存在多点互指大环，则需主题 2 的高斯消元。"])],
    frame=[C(r'''// DAG 反图拓扑倒推期望最小骨架
queue<int> q;
q.push(n); // 终点 f[n] = 0
while (!q.empty()) {
    int v = q.front(); q.pop();
    for (auto [u, w] : rev_g[v]) {          // 原图有向边 u -> v (权 w)
        f[u] += (f[v] + w) / out_deg[u];   // 等概率选出边
        if (--rem_deg[u] == 0) q.push(u);
    }
}''', "DAG 反图拓扑倒推骨架"),
           DIAG("compare", cap="DAG 期望求解对比：顺推算概率 vs 倒推算期望",
                left=("顺推（起点 → 终点）", ["必须同时维护到达概率 p[u] 与条件/加权期望", "常见致命错：直接写 f[v] += (f[u]+w)/deg 漏乘 p[u]", "若存在不可达终点的死胡同，条件概率难以归一化"]),
                right=("倒推（终点 → 起点）", ["只需维护单一数组 f[u]（从 u 到终点的剩余期望）", "方程直接套全期望公式，天然包含所有后继概率", "边界极简 f[n]=0，答案即 f[1]，时间 O(n+m)"]))],
    cover="覆盖：DAG 倒推期望定义 / 骨架 / 顺推与倒推对比",
    think=[
        ("如果强行用顺推写 DAG 期望，直接按拓扑序更新 f[v] += (f[u] + w) / out_deg[u] 为什么必错？",
         "结论：一定会 WA，因为它默认到达点 u 的概率为 1，把不同路径的概率权重算乱了。理由：假设起点 1 有两条出边分别以 1/2 概率到达点 2 和点 3，点 2 和点 3 又都连向终点 4。走到 4 的期望边权之和应把每条边 (u->v, w) 按「经过该边的概率 p[u]/out_deg[u]」加权累加，即 f[v] += p[u] / out_deg[u] * (e[u] + w) 并非把期望直接平摊。常见错路：把到达概率 p[u] 漏掉导致多条支路汇合时总期望翻倍。"),
    ],
))

SEC.append(DERIVE(
    "全期望公式与自环移项：DAG 倒推方程的严格推导",
    [P("问题：在 DAG 中，从点 <code>u</code> 出发有 <code>d = out_deg[u]</code> 条出边 <code>(u &rarr; v<sub>k</sub>, w<sub>k</sub>)</code>，每步等概率选其中一条。如何证明倒推公式 <code>f[u] = (1/d) &Sigma; (f[v<sub>k</sub>] + w<sub>k</sub>)</code> 严格等于总路径长的数学期望？若点 <code>u</code> 还有概率 <code>p</code> 留在原地怎么办？")],
    [("① 按第一步选择做完备事件划分",
      [P("设随机变量 <code>L<sub>u</sub></code> 为从 <code>u</code> 走到终点 <code>n</code> 的路径总长，记 <code>f[u] = E[L<sub>u</sub>]</code>。事件 <code>A<sub>k</sub></code> 表示第一步选择了第 <code>k</code> 条出边（概率 <code>P(A<sub>k</sub>) = 1/d</code>）。在 <code>A<sub>k</sub></code> 发生后，走过该边获得固定长度 <code>w<sub>k</sub></code>，剩余路程分布与从 <code>v<sub>k</sub></code> 重新出发完全相同，故条件期望 <code>E[L<sub>u</sub> | A<sub>k</sub>] = w<sub>k</sub> + E[L<sub>v<sub>k</sub></sub>] = w<sub>k</sub> + f[v<sub>k</sub>]</code>。由全期望公式直接得：<code>f[u] = &Sigma; P(A<sub>k</sub>) E[L<sub>u</sub> | A<sub>k</sub>] = (1/d) &Sigma; (f[v<sub>k</sub>] + w<sub>k</sub>)</code>。")],
      [P("验证：3 点图 <code>1 &rarr; 2 (w=1)</code>、<code>1 &rarr; 3 (w=2)</code>、<code>2 &rarr; 3 (w=3)</code>。<code>f[3] = 0</code>，<code>f[2] = 3</code>，<code>f[1] = 0.5&times;(3+1) + 0.5&times;(0+2) = 3</code>；与两条路径 <code>1-2-3</code>（长 4，概率 0.5）和 <code>1-3</code>（长 2，概率 0.5）的期望 <code>0.5&times;4 + 0.5&times;2 = 3</code> 完全吻合。")]),
     ("② 反图拓扑序与单点自环的代数消元",
      [P("因为原图是 DAG，把所有边反向后从 <code>n</code> 开始拓扑排序，当 <code>rem_deg[u]</code> 减到 <code>0</code> 时，<code>u</code> 的所有原图后继 <code>v</code> 均已算完并出队，<code>f[u]</code> 完整定型。若允许以概率 <code>p &lt; 1</code> 走自环留在 <code>u</code> 并付出代价 <code>c</code>，方程为 <code>f[u] = p(f[u] + c) + &Sigma; q<sub>k</sub>(f[v<sub>k</sub>] + w<sub>k</sub>)</code>，只需移项除以 <code>1 - p</code> 即可退化为无环递推。")],
      [P("验证：掷均匀骰子直到掷出 6 点（每次步数 +1），<code>f = (5/6)(f + 1) + (1/6)&times;1</code>，移项得 <code>(1/6)f = 1 &rArr; f = 6</code>，无需建方程组。")])],
    [P("结论：DAG 期望一律按「反图拓扑序 + 剩余期望 <code>f[u]</code>」倒推，遇到自环就移项除以 <code>(1 - p)</code>，时间 <code>O(n + m)</code>。")],
    cover="覆盖：全期望公式推导 / 自环移项 / 反图拓扑正确性",
    think=[
        ("如果题目给出的 DAG 中存在某些无法到达终点 n 的旁支节点，只把终点 n 放进反图队列会有什么影响？",
         "结论：不影响主路径计算，反而恰好自动排除了无用节点，但前提是起点 1 走出的任何合法边都不能通向无法到达终点的死胡同。理由：若点 u 有一条出边指向永远到不了 n 的死胡同 v，则从 u 出发存在正概率永远无法停机，期望路径长本身发散为无穷大；在保证 1 可达的所有点最终都能到达 n 的合法题面下，所有从 1 可达的点在反图中均被 n 覆盖，rem_deg 必然归零。常见错路：把所有出度为 0 的无关点都放进队列时忘了区分终点与普通死胡同。"),
    ],
))

SEC.append(WALK(
    "DAG 倒推期望标准落地：洛谷 P4316 绿豆蛙的归宿",
    [P('例题 · 绿豆蛙的归宿 · <a href="https://www.luogu.com.cn/problem/P4316" target="_blank" rel="noopener">洛谷 P4316</a> <span class="badge diff">提高-</span> —— 给定 <code>n</code>（<code>n &le; 10⁵</code>）点 <code>m</code>（<code>m &le; 2&times;10⁵</code>）边的带权 DAG，起点 <code>1</code>、终点 <code>n</code>（保证所有点都能到达 <code>n</code>），在每个点等概率选择一条出边前进，求从 <code>1</code> 到 <code>n</code> 的期望路径总长（保留 2 位小数）。')],
    [("① 建反图并记录原图出度",
      [C(r'''for (int i = 0; i < m; ++i) {
    int u, v, w;
    cin >> u >> v >> w;
    rev_g[v].push_back({u, w}); // 建反图 v -> u
    ++out_deg[u];               // 原图出度（分母固定不变）
    ++rem_deg[u];               // 剩余未完成的后继数（拓扑计数）
}''', "反图建边与双度数数组")],
      [P("必须把固定的 <code>out_deg[u]</code> 和会递减的拓扑计数器 <code>rem_deg[u]</code> 分开存，防止除法时把已经减小的度数当成了总出度。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<pair<int, int>>> rev_g(n + 1);
    vector<int> out_deg(n + 1, 0), rem_deg(n + 1, 0);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        rev_g[v].push_back({u, w});
        ++out_deg[u];
        ++rem_deg[u];
    }

    vector<double> f(n + 1, 0.0);
    queue<int> q;
    q.push(n);
    while (!q.empty()) {
        int v = q.front();
        q.pop();
        for (auto [u, w] : rev_g[v]) {
            f[u] += (f[v] + w) / out_deg[u];
            if (--rem_deg[u] == 0) q.push(u);
        }
    }
    cout << fixed << setprecision(2) << f[1] << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 <code>O(n + m)</code>，空间 <code>O(n + m)</code>。也可以用记忆化 DFS 从 <code>1</code> 出发在原图上直接写倒推，同样线性且无需显式建反图。")])],
    [P("竞赛用法：DAG 期望模板 20 行即可写完；牢记分离 <code>out_deg</code> 与 <code>rem_deg</code>、<code>fixed &lt;&lt; setprecision(2)</code> 控制输出位数。")],
    cover="覆盖：洛谷 P4316 / DAG 反图拓扑倒推期望",
    tags=["模型：DAG 期望倒推", "O(n + m)", "坑：出度与拓扑度数混用"],
    think=[
        ("如果改用原图记忆化 DFS 写 P4316（dfs(u) 返回 f[u]），在 n = 10⁵ 的极端链状图上有什么风险？",
         "结论：在 Windows 或默认栈空间较小的评测机上可能发生递归爆栈（RE）。理由：长度为 10⁵ 的单链会产生深度 10⁵ 的函数调用栈，每帧包含局部变量、返回地址和寄存器保存，可能超过 8 MB 默认栈限。而反图拓扑 BFS 使用堆上 queue，完全不存在爆栈隐患。常见错路：只在本机大栈或小数据测过递归 DFS，交到小栈环境意外 RE。"),
    ],
))

# ================================================================ 主题 2：有环期望与高斯消元
SEC.append(INTRO(
    "有环期望 DP 与列主元高斯消元：破除循环依赖",
    what=[P("当随机游走发生在<b>无向图</b>或<b>有环有向图</b>上时，点 <code>u</code> 的期望依赖邻居 <code>v</code>，<code>v</code> 的期望又反过来依赖 <code>u</code>，所有状态构成相互耦合的线性关系。此时不再按拓扑序逐个递推，而是把每个状态 <code>u</code> 的期望方程整理成标准线性形式 <code>&Sigma; a<sub>u,v</sub> x<sub>v</sub> = b<sub>u</sub></code>，拼成增广矩阵后用<b>列主元高斯消元</b>一次性解出全部未知数。")],
    can=[L(["<b>吸收马尔可夫链 / 无向图随机游走</b>：求每个点的期望访问次数、到达终点的期望步数、落入各吸收态的概率，时间 <code>O(n³)</code>（<code>n &le; 500</code> 轻松通过）；",
            "<b>带状/树形有环期望优化</b>：若图是网格或树，系数矩阵稀疏或呈带状，可用带状消元（<code>O(nm²)</code>）或树形待定系数法（<code>f[u] = k[u] &middot; f[fa] + b[u]</code>，<code>O(n)</code>）进一步提速；",
            "<b>核心注意事项</b>：终止吸收态（到达即停止的点，如游走终点 <code>n</code>）绝不能向外贡献转移边，否则方程组会出现全零相关性导致无解/无穷解。"])],
    frame=[C(r'''// 列主元高斯消元最小骨架（解 N 个方程，矩阵 a[0..N-1][0..N]）
for (int i = 0; i < N; ++i) {
    int piv = i;
    for (int r = i + 1; r < N; ++r)
        if (fabs(a[r][i]) > fabs(a[piv][i])) piv = r;
    swap(a[i], a[piv]);
    double div = a[i][i];
    for (int c = i; c <= N; ++c) a[i][c] /= div;
    for (int r = 0; r < N; ++r) {
        if (r == i || fabs(a[r][i]) < 1e-12) continue;
        double factor = a[r][i];
        for (int c = i; c <= N; ++c) a[r][c] -= factor * a[i][c];
    }
}
// 消元结束后，第 i 个未知数的解直接就是 a[i][N]''', "列主元高斯-约旦消元框架"),
           DIAG("matrix", cap="4 点无向图（1-2, 2-3, 1-3, 3-4，终点 4）点期望次数 f₁..f₃ 的增广矩阵",
                head_row=["f₁", "f₂", "f₃", "常数 b"],
                head_col=["方程 1", "方程 2", "方程 3"],
                rows=[["1", "-1/2", "-1/3", "1"],
                      ["-1/2", "1", "-1/3", "0"],
                      ["-1/2", "-1/2", "1", "0"]],
                hl=[(0, 0), (1, 1), (2, 2)],
                note="点 4 到达即停不向外转移，因此只对点 1, 2, 3 列方程；起点 1 右端为 1（初始必经过一次）"),
           DIAG("flow", cap="期望 DP 选型与有环方程组求解主流程", items=[
               "写出每个状态 u 的期望转移关系式",
               {"q": "转移图是否无环（或仅含单点自环）？", "yes": "自环移项，按反图拓扑序 O(n+m) 倒推", "no": "存在多点环，构造线性方程组 Ax = b"},
               {"c": "exclude_absorbing_out_edges();", "t": "屏蔽终止吸收态的出边，防矩阵奇异"},
               {"c": "gauss_jordan_partial_pivot();", "t": "选列绝对值最大行作主元，O(n³) 求解"},
               "由点期望 f[u] 推算边期望或目标答案",
           ])],
    cover="覆盖：有环期望转线性方程组 / 列主元高斯消元 / 增广矩阵",
    think=[
        ("高斯消元为什么必须选当前列绝对值最大的行做主元（列主元），而不是随便找一个非零行？",
         "结论：不选列主元会引发灾难性的浮点舍入误差甚至除零崩溃。理由：若直接选到绝对值极小（如 1e-13）的对角元做除数，归一化该行会把微小截断误差瞬间放大 10¹³ 倍，彻底淹没正常数量级的有效数字；选当前列绝对值最大者作主元能保证消元因子 |a[r][i] / a[i][i]| <= 1，使浮点误差受控。常见错路：图省事只判断 fabs(a[r][i]) > eps 就直接交换，在 500 阶矩阵上精度崩盘导致 WA。"),
    ],
))

SEC.append(DERIVE(
    "游走问题（P3232）：从点期望到边期望再贪心赋权",
    [P("问题：<code>n</code> 点（<code>n &le; 500</code>）<code>m</code> 边的无向连通图，从点 <code>1</code> 出发等概率走相邻边，首次到达点 <code>n</code> 立刻停止。需给 <code>m</code> 条边分配 <code>1 ~ m</code> 的互异编号，每走过一条边就累加它的编号，求最小期望总分。")],
    [("① 拆成边期望之和，转化为求各点期望经过次数",
      [P("设每条边 <code>e</code> 被经过的期望次数为 <code>g<sub>e</sub></code>，编号为 <code>w<sub>e</sub></code>。由<b>期望的线性性</b>（无需边之间相互独立），期望总分为 <code>E[总分] = &Sigma; w<sub>e</sub> &middot; g<sub>e</sub></code>。根据排序不等式，只要算出所有 <code>g<sub>e</sub></code> 并降序排列，依次赋权 <code>1, 2, ..., m</code> 即可取得最小值。")],
      [P("验证：若两条边期望经过次数分别为 <code>2.5</code> 和 <code>0.5</code>，给前者编号 <code>1</code>、后者编号 <code>2</code> 得 <code>3.5</code>，优于反过来分配的 <code>5.5</code>。")]),
     ("② 点期望方程为什么只列到 n-1 且右端仅点 1 为 1",
      [P("设 <code>f<sub>u</sub></code> 为从 <code>1</code> 出发到在 <code>n</code> 停下前，经过点 <code>u</code> 的<b>期望次数</b>。对于任意非终点 <code>u &in; [1, n-1]</code>，每次到达 <code>u</code> 要么来自初始时刻（仅当 <code>u = 1</code> 时贡献 <code>+1</code>），要么来自某邻点 <code>v &ne; n</code> 以概率 <code>1 / deg[v]</code> 走过来（终点 <code>n</code> 到达即停，绝不走出任何边！）。于是得到 <code>n - 1</code> 个线性方程：<code>f<sub>u</sub> - &Sigma;<sub>v &in; N(u), v &ne; n</sub> (1 / deg[v]) f<sub>v</sub> = [u = 1]</code>。")],
      [P("验证：看 2 点 1 边 <code>1-2</code>（<code>n=2</code>）：方程为 <code>f₁ = 1</code>，边 <code>(1,2)</code> 经过次数 <code>g = f₁ / 1 = 1</code>，恰走 1 次就到终点停下。")]),
     ("③ 由点期望反推每条无向边的期望经过次数",
      [P("每当身处点 <code>u &ne; n</code> 时，下一步走边 <code>e = (u, v)</code> 的概率是 <code>1 / deg[u]</code>；同理在 <code>v &ne; n</code> 时走该边概率是 <code>1 / deg[v]</code>。因此无向边 <code>e = (u, v)</code> 的总期望经过次数为：<code>g<sub>e</sub> = (f<sub>u</sub> / deg[u])[u &ne; n] + (f<sub>v</sub> / deg[v])[v &ne; n]</code>。")],
      [P("验证：对 3 点链 <code>1-2-3</code>（<code>deg=[1,2,1]</code>）：<code>f₁ - 0.5 f₂ = 1</code>，<code>f₂ - f₁ = 0</code>，解得 <code>f₁ = f₂ = 2</code>；于是 <code>g(1,2) = 2/1 + 2/2 = 3</code>，<code>g(2,3) = 2/2 = 1</code>，总步数期望 <code>3 + 1 = 4</code>，与经典随机游走结论一致！")])],
    [P("结论：屏蔽终点 <code>n</code> 的出边，用 <code>O(n³)</code> 高斯消元解出 <code>f₁ .. f<sub>n-1</sub></code>，再按 <code>g<sub>e</sub> = f<sub>u</sub>/d<sub>u</sub> + f<sub>v</sub>/d<sub>v</sub></code>（忽略 <code>n</code>）算出所有边期望并降序贪心赋权，总复杂度 <code>O(n³ + m log m)</code>。")],
    cover="覆盖：洛谷 P3232 点期望方程与边期望贪心推导",
    think=[
        ("在 P3232 里，如果把终点 n 也放进高斯消元里写方程 f_n - sum(f_v / deg[v]) = 0 会出什么问题？",
         "结论：若不让 n 向外转移，额外加这第 n 行只是冗余地算出恒等于 1 的 f_n（到达终点恰好 1 次），不破坏解；但一旦把 n 的出边也写进其他点的方程里，矩阵就会变成奇异矩阵导致无解（除零）！理由：如果允许从 n 继续往外走，游走永不终止，每个点的期望访问次数发散为无穷大，系数矩阵各列之和全为 0，行列式严格等于 0。常见错路：遍历所有邻点列方程时忘了加 if (v == n) continue;。"),
    ],
))

SEC.append(WALK(
    "有环期望高斯消元落地：洛谷 P3232 游走",
    [P('例题 · [HNOI2013] 游走 · <a href="https://www.luogu.com.cn/problem/P3232" target="_blank" rel="noopener">洛谷 P3232</a> <span class="badge diff">省选-</span> —— <code>n</code>（<code>2 &le; n &le; 500</code>）点 <code>m</code> 边简单无向连通图，从 <code>1</code> 随机游走到 <code>n</code> 停止，给每条边赋 <code>1 ~ m</code> 互异编号，求最小期望总分（保留 3 位小数）。')],
    [("① 构造 (n-1) 阶增广矩阵与列主元消元",
      [C(r'''int N = n - 1;
vector<vector<double>> a(N, vector<double>(N + 1, 0.0));
for (int u = 1; u <= N; ++u) {
    a[u - 1][u - 1] = 1.0;
    for (int v : adj[u]) {
        if (v == n) continue; // 终点 n 到达即停，不向外贡献转移
        a[u - 1][v - 1] -= 1.0 / deg[v];
    }
}
a[0][N] = 1.0; // 起点 1 初始必访问一次''', "增广矩阵构造")],
      [P("矩阵第 <code>u-1</code> 行对应点 <code>u</code> 的方程；注意系数是 <code>-1.0 / deg[v]</code>（按来源点 <code>v</code> 的度数分摊，而不是 <code>deg[u]</code>！）。")]),
     ("② 完整程序（含边期望贪心）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<int>> adj(n + 1);
    vector<pair<int, int>> edges(m);
    vector<int> deg(n + 1, 0);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        edges[i] = {u, v};
        adj[u].push_back(v);
        adj[v].push_back(u);
        ++deg[u];
        ++deg[v];
    }

    int N = n - 1;
    vector<vector<double>> a(N, vector<double>(N + 1, 0.0));
    for (int u = 1; u <= N; ++u) {
        a[u - 1][u - 1] = 1.0;
        for (int v : adj[u]) {
            if (v == n) continue;
            a[u - 1][v - 1] -= 1.0 / deg[v];
        }
    }
    a[0][N] = 1.0;

    // 列主元高斯-约旦消元
    for (int i = 0; i < N; ++i) {
        int piv = i;
        for (int r = i + 1; r < N; ++r) {
            if (fabs(a[r][i]) > fabs(a[piv][i])) piv = r;
        }
        swap(a[i], a[piv]);
        double div = a[i][i];
        for (int c = i; c <= N; ++c) a[i][c] /= div;
        for (int r = 0; r < N; ++r) {
            if (r == i || fabs(a[r][i]) < 1e-12) continue;
            double fac = a[r][i];
            for (int c = i; c <= N; ++c) a[r][c] -= fac * a[i][c];
        }
    }

    vector<double> f(n + 1, 0.0);
    for (int u = 1; u <= N; ++u) f[u] = a[u - 1][N];

    vector<double> ge(m, 0.0);
    for (int i = 0; i < m; ++i) {
        auto [u, v] = edges[i];
        if (u != n) ge[i] += f[u] / deg[u];
        if (v != n) ge[i] += f[v] / deg[v];
    }
    sort(ge.begin(), ge.end(), greater<double>());
    double ans = 0.0;
    for (int i = 0; i < m; ++i) ans += ge[i] * (i + 1);
    cout << fixed << setprecision(3) << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("消元复杂度 <code>O(n³)</code>（<code>n = 500</code> 时约 <code>1.25&times;10⁸</code> 次乘加，借助 <code>fabs(a[r][i]) &lt; 1e-12</code> 稀疏跳过与内层连续访存，实测仅约 <code>0.1s</code>），内存约 <code>2 MB</code>。")])],
    [P("竞赛用法：无向图/有环图随机游走只要 <code>n &le; 500</code>，第一时间列「点期望经过次数」方程并用高斯消元求解；切记方程中系数分母是来源点 <code>deg[v]</code>、且屏蔽终止点 <code>n</code> 的出边。")],
    cover="覆盖：洛谷 P3232 / 有环随机游走与列主元高斯消元",
    tags=["模型：有环期望 + 高斯消元", "O(n³ + m log m)", "坑：系数分母 deg[v] 与终点出边"],
    think=[
        ("在 P3232 构造增广矩阵时，把 a[u-1][v-1] -= 1.0 / deg[v] 误写成 -= 1.0 / deg[u]，直观上为什么错了？",
         "结论：把「顺推点访问次数」和「倒推剩余期望步数」的系数矩阵搞反了。理由：我们设的 f[u] 是「从 1 出发经过 u 的期望次数」，它等于所有邻点 v 经过次数 f[v] 乘以「从 v 跳到 u 的概率 1/deg[v]」，因此分母必须是来源点 v 的度数；只有当你设 g[u] 为「从 u 出发走到 n 的剩余期望步数」做倒推方程时，系数才是 1/deg[u]。常见错路：背模板混淆两种定义导致系数转置，在度数不对称的图上立刻 WA。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（顺推访问次数与倒推剩余期望混淆）：</b>求「点期望经过次数」时方程按入边汇聚，系数是 <code>1 / deg[v]</code> 且起点右端 <code>+1</code>；求「从 u 到终点期望步数」时方程按出边发散，系数是 <code>1 / deg[u]</code> 且每步常数 <code>+1</code>，两者互为转置，切勿混写。",
    "<b>错 2（终止点参与向外转移）：</b>凡是到达即停的吸收态（如 P3232 的点 <code>n</code>），绝不能给任何其他状态贡献出边，也不能在算边期望时加 <code>f[n] / deg[n]</code>。",
    "<b>错 3（高斯消元不选列主元或内层循环写错下标）：</b>必须按列绝对值最大选主元，且主元归一化与消元时列循环 <code>c</code> 必须覆盖到增广列 <code>c &lt;= N</code>。",
    "<b>错 4（精度与边界初值）：</b>最短路预处理（如 P1850 换教室）注意重边取 <code>min</code> 与自环 <code>dis[i][i] = 0</code>，期望 DP 的 <code>min</code> 初始化用足够大的 <code>1e18</code> 而非 <code>1e9</code>。",
]))

SEC.append(REPRO(
    "独立默写 DAG 反图拓扑期望（P4316）与列主元高斯消元（P3232），用 3 点链 <code>1-2-3</code> 手算验证 <code>f = [2, 2], g = [3, 1], ans = 5.000</code>。",
    "把 P3232 的边权改成固定全 <code>1</code>（即求从 1 随机游走到 n 的期望总步数），尝试分别用「点期望次数求和 <code>&Sigma; f[u]</code>」与「倒推剩余步数方程」两种矩阵列出并核对结果完全一致。",
))

M = MATH("数学补给：为什么吸收马尔可夫链方程组必然有唯一解", [
    P("<b>不可约对角占优与可逆性：</b>在连通无向图随机游走中，点期望次数方程写成矩阵形式为 <code>(I - Qᵀ) f = e₁</code>，其中 <code>Q</code> 是非终点之间的单步转移概率子矩阵。因为图连通且至少存在一条通往终点 <code>n</code> 的边，从任意非终点出发经过至多 <code>n - 1</code> 步后被终点吸收的概率严格大于 <code>0</code>，从而矩阵谱半径 <code>&rho;(Q) &lt; 1</code>。由 Neumann 级数定理，<code>(I - Qᵀ)⁻¹ = I + Qᵀ + (Qᵀ)² + ...</code> 收敛且唯一存在，因此高斯消元绝不会遇到真正意义上的零主元。"),
    P("<b>运算量与精度控制：</b><code>n = 500</code> 时高斯-约旦消元约执行 <code>n³ &approx; 1.25&times;10⁸</code> 次双精度浮点乘加（使用 <code>double</code> 拥有约 15~17 位有效十进制数字，配合列主元消元，最终误差远小于题目要求的 <code>10⁻³</code> 乃至 <code>10⁻⁹</code>）。"),
])

CHECK = [
    "能说清 DAG 期望为什么优先倒推，并能徒手写出反图拓扑倒推和单点自环移项公式。",
    "能分清「点期望访问次数方程（入边分母 deg[v]）」与「剩余期望步数方程（出边分母 deg[u]）」的区别。",
    "能不查模板默写列主元高斯-约旦消元，并说明为何吸收态不能向外贡献转移。",
]

CH1 = CH(
    "[NOIP2016 提高组] 换教室", "P1850", "提高+", "https://www.luogu.com.cn/problem/P1850",
    [P("共 <code>n</code> 节课（<code>n &le; 2000</code>），第 <code>i</code> 节课原定在教室 <code>c[i]</code>，可申请换到教室 <code>d[i]</code>，申请成功概率为 <code>k[i]</code>。最多提交 <code>m</code>（<code>m &le; 2000</code>）次申请且每次提交结果独立。校园是 <code>v</code>（<code>v &le; 300</code>）点 <code>e</code> 边无向带权图，求所有相邻两节课之间步行最短路长度的<b>期望总和最小值</b>（保留 2 位小数）。")],
    sample="输入：\n3 2 3 3\n2 1 2\n1 2 1\n0.8 0.2 0.5\n1 2 5\n1 3 3\n2 3 1\n\n输出：\n2.80",
    hint=["由期望线性性，总路程期望 = sum(第 i-1 节到第 i 节的期望最短路)，每相邻两节只取决于这两节各自是否申请，与更早的课完全独立！",
          "先用 O(v³) Floyd 求出任意两教室最短路 dis[x][y]（注意重边取 min 和 dis[x][x] = 0），再设 dp[i][j][0/1] 表示前 i 节申请 j 次且第 i 节未申请/申请的最小期望总路程。"],
    idea=["第一步：用 Floyd 在 O(v³) 预处理任意两教室间最短距离 dis[a][b]，初始化 dis[x][x] = 0，读边时取 min 防重边。",
          "第二步：设 dp[i][j][0/1] 为安排完前 i 节课、恰好提交 j 次申请、第 i 节课不申请(0)/申请(1)时的最小期望耗费。由于每段 (i-1 -> i) 期望只和第 i-1 节与第 i 节的申请状态有关，直接按 2×2 种组合展开全期望：",
          "- 0 -> 0：dis[c_{i-1}][c_i]；\n- 1 -> 0：k_{i-1}·dis[d_{i-1}][c_i] + (1-k_{i-1})·dis[c_{i-1}][c_i]；\n- 0 -> 1：k_i·dis[c_{i-1}][d_i] + (1-k_i)·dis[c_{i-1}][c_i]；\n- 1 -> 1：四项联合概率乘对应最短路之和。",
          "滚动压掉第一维 i，总时间 O(v³ + nm)，空间 O(v² + m)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int INF_D = 1e9;
const double INF_F = 1e18;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, v, e;
    if (!(cin >> n >> m >> v >> e)) return 0;
    vector<int> c(n + 1), d(n + 1);
    vector<double> k(n + 1);
    for (int i = 1; i <= n; ++i) cin >> c[i];
    for (int i = 1; i <= n; ++i) cin >> d[i];
    for (int i = 1; i <= n; ++i) cin >> k[i];

    vector<vector<int>> dis(v + 1, vector<int>(v + 1, INF_D));
    for (int i = 1; i <= v; ++i) dis[i][i] = 0;
    for (int i = 0; i < e; ++i) {
        int a, b, w;
        cin >> a >> b >> w;
        dis[a][b] = min(dis[a][b], w);
        dis[b][a] = min(dis[b][a], w);
    }
    for (int mid = 1; mid <= v; ++mid)
        for (int i = 1; i <= v; ++i)
            for (int j = 1; j <= v; ++j)
                if (dis[i][mid] + dis[mid][j] < dis[i][j])
                    dis[i][j] = dis[i][mid] + dis[mid][j];

    vector<array<double, 2>> cur(m + 1, {INF_F, INF_F}), nxt(m + 1, {INF_F, INF_F});
    cur[0][0] = 0.0;
    if (m >= 1) cur[1][1] = 0.0;

    for (int i = 2; i <= n; ++i) {
        for (int j = 0; j <= m; ++j) nxt[j] = {INF_F, INF_F};
        int c1 = c[i - 1], d1 = d[i - 1], c2 = c[i], d2 = d[i];
        double p1 = k[i - 1], p2 = k[i];
        double w00 = dis[c1][c2];
        double w10 = p1 * dis[d1][c2] + (1.0 - p1) * dis[c1][c2];
        double w01 = p2 * dis[c1][d2] + (1.0 - p2) * dis[c1][c2];
        double w11 = p1 * p2 * dis[d1][d2]
                   + p1 * (1.0 - p2) * dis[d1][c2]
                   + (1.0 - p1) * p2 * dis[c1][d2]
                   + (1.0 - p1) * (1.0 - p2) * dis[c1][c2];

        int lim = min(i, m);
        for (int j = 0; j <= lim; ++j) {
            nxt[j][0] = min(cur[j][0] + w00, cur[j][1] + w10);
            if (j >= 1) {
                nxt[j][1] = min(cur[j - 1][0] + w01, cur[j - 1][1] + w11);
            }
        }
        cur.swap(nxt);
    }

    double ans = INF_F;
    for (int j = 0; j <= m; ++j) {
        ans = min({ans, cur[j][0], cur[j][1]});
    }
    cout << fixed << setprecision(2) << ans << "\n";
    return 0;
}''',
    explain=[("dis[a][b] = min(dis[a][b], w);", "题目允许两点间存在多条重边和自环，读入边权时必须取 min 且事先令 dis[i][i] = 0。"),
             ("double w11 = p1 * p2 * dis[d1][d2] + ...", "相邻两节都申请时共有成功/失败 4 种独立组合，由期望线性性直接加权求和。")],
    pitfalls=["注意 m 可能为 0：初始化 cur[1][1] = 0.0 前必须判断 if (m >= 1)，否则数组越界。",
              "不要只输出 cur[m]：题目允许「至多」申请 m 次，答案必须对 j = 0..m 取全局最小值。"],
)

CH2 = CH(
    "[USACO10HOL] Driving Out the Piggies G", "P2973", "省选-", "https://www.luogu.com.cn/problem/P2973",
    [P("无向图含 <code>n</code>（<code>2 &le; n &le; 300</code>）个城市和 <code>m</code> 条无向边（保证每个点至少有 1 条边或连通）。一枚炸弹初始在 <code>1</code> 号城市，每到达一个城市，它有 <code>P / Q</code> 的概率立即在该城市爆炸，否则以 <code>1 - P / Q</code> 的概率等概率随机走向一个相邻城市。求炸弹在每个城市爆炸的概率（共 <code>n</code> 行，保留 9 位小数）。")],
    sample="输入：\n2 1 1 2\n1 2\n\n输出：\n0.666666667\n0.333333333",
    hint=["设 f[u] 为炸弹在爆炸前经过城市 u 的期望次数（包含初始时刻在城市 1 的那 1 次）。",
          "每次经过城市 u 都有 r = P/Q 的概率当场爆炸，因此炸弹在城市 u 爆炸的概率恰为 f[u] * r！对所有 u = 1..n 列线性方程并用高斯消元求解即可。"],
    idea=["记单次爆炸概率 r = (double)P / Q，继续移动概率 stay = 1.0 - r。",
          "设 f[u] 为炸弹在终止前经过城市 u 的期望次数。对于任意城市 u = 1..n，进入 u 要么是初始位于 1 号点（贡献 [u == 1]），要么是从某邻点 v 未爆炸（概率 1 - r）并恰好走向 u（概率 1 / deg[v]）。",
          "于是得到 n 个严格对角占优的线性方程：f[u] - (1 - r) * sum_{v in N(u)} (f[v] / deg[v]) = [u == 1]。",
          "用列主元高斯消元在 O(n³) 内解出所有 f[u]，因为爆炸事件互斥且每次访问 u 触发爆炸概率为 r，故城市 u 的最终爆炸概率直接为 f[u] * r（且所有点之和严格等于 1）。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    double P, Q;
    if (!(cin >> n >> m >> P >> Q)) return 0;
    vector<vector<int>> adj(n + 1);
    vector<int> deg(n + 1, 0);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
        ++deg[u];
        ++deg[v];
    }

    double r = P / Q;
    double move_p = 1.0 - r;
    vector<vector<double>> a(n, vector<double>(n + 1, 0.0));
    for (int u = 1; u <= n; ++u) {
        a[u - 1][u - 1] = 1.0;
        for (int v : adj[u]) {
            a[u - 1][v - 1] -= move_p / deg[v];
        }
    }
    a[0][n] = 1.0;

    for (int i = 0; i < n; ++i) {
        int piv = i;
        for (int row = i + 1; row < n; ++row) {
            if (fabs(a[row][i]) > fabs(a[piv][i])) piv = row;
        }
        swap(a[i], a[piv]);
        double div = a[i][i];
        for (int c = i; c <= n; ++c) a[i][c] /= div;
        for (int row = 0; row < n; ++row) {
            if (row == i || fabs(a[row][i]) < 1e-15) continue;
            double fac = a[row][i];
            for (int c = i; c <= n; ++c) a[row][c] -= fac * a[i][c];
        }
    }

    cout << fixed << setprecision(9);
    for (int u = 0; u < n; ++u) {
        cout << a[u][n] * r << "\n";
    }
    return 0;
}''',
    explain=[("a[u - 1][v - 1] -= move_p / deg[v];", "炸弹在邻点 v 有 move_p = 1 - P/Q 概率不爆炸，再等概率选一条出边走向 u。"),
             ("cout << a[u][n] * r << \"\\n\";", "由于炸弹至多爆炸一次，某点爆炸的期望次数在数值上就等于在该点爆炸的概率，即 f[u] * r。")],
    pitfalls=["本题要求保留 9 位小数，高斯消元跳过零元素的阈值需收紧到 1e-15（避免 1e-12 丢掉末位精度）。",
              "注意若某测试点中点 1 没有邻边且 P = Q，move_p = 0，方程自然退化为单位阵，f[1] = 1，输出 1.000000000 依然正确。"],
)

LESSONS = [LESSON(
    128, "概率与期望 DP 进阶（含高斯消元解有环期望）",
    "掌握 DAG 期望倒推法、期望线性性拆分以及无向/有环随机游走转化为线性方程组并列主元高斯消元求解的完整体系。",
    80, ["期望 DP", "有环转移", "高斯消元"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 概率 DP 与期望 DP", "《算法竞赛进阶指南》概率与数学期望"],
)]
