# -*- coding: utf-8 -*-
"""第 73 节 · 特殊生成树与生成树计数（最优比率生成树与 Matrix-Tree）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("常规最小生成树只优化单一的边权和，但竞赛中常出现两类更高阶的生成树问题：一类是每条边带双属性，要求最大化或最小化<b>两个和的比值</b>（最优比率生成树）；另一类不再问最值，而是问一张图一共有<b>多少棵不同的生成树</b>，甚至所有生成树边权乘积之和（Matrix-Tree 定理）。本节分两块打通「0/1 分数规划 + MST」与「基尔霍夫矩阵 + 模下高斯消元」。"))
SEC.append(Q("最优比率生成树靠 0/1 分数规划把分式目标压成单边权 MST 判定；生成树计数靠 Matrix-Tree 定理把图论组合计数压成一次 O(n<sup>3</sup>) 行列式计算。"))

# ================================================================ 主题 1：最优比率生成树
SEC.append(INTRO(
    "最优比率生成树：0/1 分数规划与 MST 的结合",
    what=[P("给定连通无向图，每条边 e 带有两个权值 (a<sub>e</sub>, b<sub>e</sub>)（通常 b<sub>e</sub> &gt; 0），要求选一棵生成树 T，使比值 <code>∑a<sub>e</sub> / ∑b<sub>e</sub></code> 最小（或使利润率 <code>(F − ∑c<sub>e</sub>) / ∑t<sub>e</sub></code> 最大）。这类在可行结构集合上求线性比值极值的问题称为<b>0/1 分数规划</b>，当可行集合是「所有生成树」时即为最优比率生成树。")],
    can=[L([
        "<b>二分答案 + MST</b>：枚举目标比值 <code>mid</code>，去分母线性化后给每条边赋新权 <code>w(e) = a<sub>e</sub> − mid · b<sub>e</sub></code>（或 <code>c<sub>e</sub> + mid · t<sub>e</sub></code>），跑一次 Kruskal 或 Prim 判断最小生成树权和是否满足阈值；",
        "<b>Dinkelbach 迭代</b>：从初值 <code>mid</code> 出发，每次求出当前边权下的 MST，把该树的真实比值直接赋给下一轮 <code>mid</code>，直到收敛，通常 5~8 轮即可达到高精度；",
        "<b>时间复杂度</b>：稀疏图 <b>O(m log m · log(V / eps))</b>，稠密完全图配朴素 Prim 为 <b>O(n<sup>2</sup> · log(V / eps))</b>。"
    ])],
    frame=[C(r'''// 判定是否存在生成树满足 (F - sum c_i) / sum t_i >= mid
// 等价于 min_T sum (c_i + mid * t_i) <= F
bool check(double mid) {
    for (int i = 1; i <= m; ++i)
        e[i].val = e[i].c + mid * e[i].t;
    // 对 e[1..m] 按 val 升序跑 Kruskal，得到最小生成树权和 sum
    return sum <= F + 1e-12;
}''', "0/1 分数规划二分判定骨架"),
           T(["模型目标", "线性化新边权 w(e)", "check(mid) 判定条件"], [
               ["min (∑a_e / ∑b_e)", "a_e − mid · b_e", "MST 权和 ≤ 0（可行则调小 r = mid）"],
               ["max (∑a_e / ∑b_e)", "a_e − mid · b_e", "最大生成树权和 ≥ 0（可行则调大 l = mid）"],
               ["max (F − ∑c_e) / ∑t_e", "c_e + mid · t_e", "MST 权和 ≤ F（可行则调大 l = mid）"],
           ]),
           DIAG("steps", cap="最优比率生成树二分判定三阶段",
                items=["去分母线性化得新边权 w(e)", "按 w(e) 跑一次 MST（稀疏 Kruskal / 稠密 Prim）", "比较 MST 权和与阈值，折半收缩 [l, r]"])],
    cover="覆盖：0/1 分数规划 / 最优比率生成树框架",
    think=[
        ("求 min(∑a_e / ∑b_e) 时，给每条边赋新权 a_e - mid * b_e 后只看最小生成树权和是否 <= 0，为什么不需要枚举树中选了多少条边？",
         "结论：生成树的边数天然固定为 n - 1，且判定条件只关心「是否存在一棵树使线性权和 <= 0」，等价于最小值 <= 0。理由：存在树 T 满足 ∑a_e / ∑b_e <= mid，因为 ∑b_e > 0，移项等价于存在树 T 满足 ∑(a_e - mid * b_e) <= 0，而「存在某棵树权和 <= 0」与「权和最小的生成树 <= 0」完全充要。常见错路：试图直接按单边比值 a_e / b_e 贪心排序，这是错的，因为分子分母之和的比值不满足局部贪心最优子结构。"),
    ],
))

SEC.append(DERIVE(
    "分式目标的单调性与 Dinkelbach 迭代收敛原理",
    [P("问题：为什么不能直接按单条边的比值 a<sub>e</sub> / b<sub>e</sub> 排序跑 Kruskal，而必须引入参数 mid 做二分或迭代？")],
    [("① 反例破除单边比值贪心 & 线性化单调性",
      [P("构造 3 点 3 边三角形：e<sub>1</sub>=(1,100) 比值 0.01，e<sub>2</sub>=(2,2) 比值 1.0，e<sub>3</sub>=(10,20) 比值 0.5。按单边比值会选 e<sub>1</sub>+e<sub>3</sub> 得 (1+10)/(100+20)=11/120≈0.0917；但改选 e<sub>1</sub>+e<sub>2</sub> 得 (1+2)/(100+2)=3/102≈0.0294 更小！因为不同边的分母权重相差悬殊。")],
      [P("验证：令 g(mid) = min<sub>T</sub> ∑(a<sub>e</sub> − mid · b<sub>e</sub>)。由于每条边的 b<sub>e</sub> &gt; 0，对任意固定生成树 T，线性函数 ∑a<sub>e</sub> − mid · ∑b<sub>e</sub> 严格递减，故有限个严格递减函数的下包络 g(mid) 也严格单调递减，零点唯一，满足实数二分充要条件。")]),
     ("② 实数二分的边界与 Dinkelbach 迭代",
      [P("对于形如 max (F − ∑c<sub>e</sub>) / ∑t<sub>e</sub> 的利润率问题，先用 <code>mid = 0</code> 检验：若即使 <code>mid = 0</code> 也无法满足 <code>min ∑c<sub>e</sub> ≤ F</code>，说明连预算 F 都盖不住最低造价，答案直接为 0。实数二分应固定循环 60~80 次而非用 <code>while (r - l &gt; eps)</code>，彻底杜绝浮点精度导致的死循环。若时间紧，也可用 Dinkelbach 迭代：令 <code>mid' = (F − ∑c<sub>e</sub>) / ∑t<sub>e</sub></code> 直接跳到当前 MST 的真实比值，收敛通常只需个位数轮次。")],
      [P("验证：初始区间宽度 10<sup>9</sup>，二分 70 次后区间缩至 10<sup>9</sup> / 2<sup>70</sup> &lt; 10<sup>−12</sup>，足以保证小数点后 4~6 位完全精确。")])],
    [P("结论：分式目标在 b<sub>e</sub> &gt; 0 下与线性化 MST 判定完全等价且严格单调，固定轮数实数二分 + MST 即可稳定求解最优比率生成树。")],
    cover="覆盖：单边比值反例 / 单调性与精度控制",
))

SEC.append(WALK(
    "最优比率生成树落地：预算约束下最大化单位时间收益",
    [P('例题 · [USACO01OPEN] Earthquake · <a href="https://www.luogu.com.cn/problem/P4951" target="_blank" rel="noopener">洛谷 P4951</a> <span class="badge diff">提高+/省选-</span> —— n ≤ 400 个农场、m ≤ 10<sup>4</sup> 条可选道路，每条路造价 c<sub>i</sub>、耗时 t<sub>i</sub>，总预算 F ≤ 2×10<sup>9</sup>。求修建一棵生成树使 <code>(F − ∑c<sub>i</sub>) / ∑t<sub>i</sub></code> 最大，保留 4 位小数（若无法盈利则输出 <code>0.0000</code>）。')],
    [("① 线性化权值与 Kruskal 判定函数",
      [C(r'''bool check(double mid) {
    for (int i = 1; i <= m; ++i)
        e[i].w = e[i].c + mid * e[i].t;
    sort(e + 1, e + m + 1, [](const Edge& a, const Edge& b) {
        return a.w < b.w;
    });
    for (int i = 1; i <= n; ++i) fa[i] = i;
    double cost = 0.0;
    int cnt = 0;
    for (int i = 1; i <= m; ++i) {
        int ru = find_set(e[i].u), rv = find_set(e[i].v);
        if (ru != rv) {
            fa[ru] = rv;
            cost += e[i].w;
            if (++cnt == n - 1) break;
        }
    }
    return cnt == n - 1 && cost <= F + 1e-12;
}''', "二分判定 check(mid)")],
      [P("注意同时检验 <code>cnt == n - 1</code>（确保图连通）与 <code>cost &lt;= F + 1e-12</code>，并且 <code>c<sub>i</sub> + mid * t<sub>i</sub></code> 的最小生成树越小越容易满足上界 F。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Edge { int u, v; double c, t, w; };
const int N = 405;
const int M = 10005;
int n, m, fa[N];
double F;
Edge e[M];

int find_set(int x) { return fa[x] == x ? x : fa[x] = find_set(fa[x]); }

bool check(double mid) {
    for (int i = 1; i <= m; ++i) e[i].w = e[i].c + mid * e[i].t;
    sort(e + 1, e + m + 1, [](const Edge& a, const Edge& b) {
        return a.w < b.w;
    });
    for (int i = 1; i <= n; ++i) fa[i] = i;
    double cost = 0.0;
    int cnt = 0;
    for (int i = 1; i <= m; ++i) {
        int ru = find_set(e[i].u), rv = find_set(e[i].v);
        if (ru != rv) {
            fa[ru] = rv;
            cost += e[i].w;
            if (++cnt == n - 1) break;
        }
    }
    return cnt == n - 1 && cost <= F + 1e-12;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> F;
    for (int i = 1; i <= m; ++i) cin >> e[i].u >> e[i].v >> e[i].c >> e[i].t;
    if (!check(0.0)) {
        cout << "0.0000\n";
        return 0;
    }
    double l = 0.0, r = F;
    for (int it = 0; it < 70; ++it) {
        double mid = 0.5 * (l + r);
        if (check(mid)) l = mid;
        else r = mid;
    }
    cout << fixed << setprecision(4) << l << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单次排序约 10<sup>4</sup> log 10<sup>4</sup> ≈ 1.3×10<sup>5</sup> 次比较，70 轮二分总操作量不到 10<sup>7</sup>，在 100 ms 内稳定通过。")])],
    [P("竞赛用法：凡是生成树上出现「两和相除」或「预算减去花费再除以时间」，第一步立刻去分母线性化，第二步套实数二分 + MST（稠密图把 Kruskal 换成 O(n<sup>2</sup>) Prim 即可）。")],
    cover="覆盖：洛谷 P4951 / 最优比率生成树模板",
    tags=["模型：0/1分数规划+MST", "O(m log m log V)", "坑：先判 check(0)"],
    think=[
        ("在 P4951 中为什么要先单独调用一次 check(0.0)？如果省去这行直接令 l = 0, r = F 二分会发生什么？",
         "结论：若预算 F 连最小造价生成树都付不起（真实最大比率为负），直接从 l = 0 二分虽然最终也会收敛到 0，但当图本身不连通或题目要求严格区分「无解」与「0 收益」时会混淆语义；更关键的是，若题目允许输出负数而初值设 l = 0 就会截断正确答案。理由：先判 check(0.0) 明确验证了可行域非空且上界合法，再配合固定 70 轮迭代既避免死循环又清晰处理边界。常见错路：把上界 r 盲目设成 1e5，当 F = 2e9、∑t = 1 时真实答案高达 2e9，直接被上界卡死 WA。"),
    ],
))

# ================================================================ 主题 2：Matrix-Tree 定理
SEC.append(INTRO(
    "Matrix-Tree 定理：用行列式计算生成树个数与权积之和",
    what=[P("<b>Matrix-Tree 定理（基尔霍夫定理）</b>把图的生成树计数转化为矩阵行列式计算。对 n 点无向图（允许多重边，忽略自环），定义度数矩阵 D（对角元 D<sub>ii</sub> 为点 i 所有关联边权之和）与邻接矩阵 A（A<sub>ij</sub> 为 i 与 j 之间所有边的权值和），构造<b>基尔霍夫矩阵</b> <code>L = D − A</code>。删去 L 的任意同一行与同一列，剩下 <code>(n − 1) × (n − 1)</code> 矩阵的行列式绝对值，恰好等于所有生成树边权乘积之和（当所有边权为 1 时，就是生成树个数）。")],
    can=[L([
        "<b>无向图生成树计数 / 边权积之和</b>：构造对称矩阵 <code>L = D − A</code>，任删一行一列求行列式，时间 <b>O(n<sup>3</sup>)</b>；",
        "<b>有向图根向树计数</b>：以 r 为根的<b>外向树</b>（边由父指向子，每个非根点入度为 1）用 <code>L<sub>out</sub> = D<sub>in</sub> − A</code> 并删去第 r 行第 r 列；<b>内向树</b>（边由子指向父，每个非根点出度为 1）用 <code>L<sub>in</sub> = D<sub>out</sub> − A</code> 并删去第 r 行第 r 列；",
        "<b>支持任意模数与实数概率</b>：质数模可用费马小定理逆元消元，合数模（如 10<sup>9</sup>）用<b>辗转相除高斯消元</b>，概率生成树用 <code>long double</code> 列主元消元。"
    ])],
    frame=[C(r'''// 建基尔霍夫矩阵（边权 w，重边直接累加，忽略自环 u == v）
if (u == v) continue;
if (type == 0) { // 无向图
    a[u][u] = (a[u][u] + w) % MOD;
    a[v][v] = (a[v][v] + w) % MOD;
    a[u][v] = (a[u][v] - w + MOD) % MOD;
    a[v][u] = (a[v][u] - w + MOD) % MOD;
} else { // 有向图外向树（u -> v，对角加终点入度）
    a[v][v] = (a[v][v] + w) % MOD;
    a[u][v] = (a[u][v] - w + MOD) % MOD;
}''', "基尔霍夫矩阵建表骨架"),
           DIAG("matrix", cap="4 点无向图（三角形 1-2-3 加悬边 3-4，单位权）的基尔霍夫矩阵 L（高亮为删第 1 行第 1 列后的 3×3 主子式，det = 3）",
                head_row=["1", "2", "3", "4"], head_col=["1", "2", "3", "4"],
                rows=[["2", "-1", "-1", "0"],
                      ["-1", "2", "-1", "0"],
                      ["-1", "-1", "3", "-1"],
                      ["0", "0", "-1", "1"]],
                hl=[(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)],
                note="删第 1 行第 1 列得 [[2,-1,0],[-1,3,-1],[0,-1,1]]，行列式 2×(3−1) − (−1)×(−1) = 4 − 1 = 3，恰好对应三角形删任意一条边加悬边的 3 棵生成树。"),
           DIAG("compare", cap="无向图对称矩阵 vs 有向图外向/内向树矩阵对比",
                left=("无向图生成树", [
                    "每条边 (u, v, w) 对称加在 (u, u)、(v, v) 并减在 (u, v)、(v, u)",
                    "每行每列之和均为 0",
                    "任意删去同一个下标 r 的行列，结果相同",
                    "删根无差别，常直接删第 1 行第 1 列"
                ]),
                right=("有向图根向生成树（根为 r）", [
                    "外向树（根发散）：对角累加终点入度 a[v][v] += w，减 a[u][v]",
                    "内向树（汇向根）：对角累加起点出度 a[u][u] += w，减 a[u][v]",
                    "必须精准删去根节点 r 对应的第 r 行与第 r 列",
                    "若求任意根总和，枚举 r 分别求行列式累加"
                ]))],
    cover="覆盖：Matrix-Tree 定义 / 基尔霍夫矩阵 / 无向与有向对比",
    think=[
        ("构造基尔霍夫矩阵时，如果输入含自环 (u, u, w)，不跳过直接执行 a[u][u] += w 和 a[u][u] -= w 会错吗？为什么仍推荐显式跳过自环？",
         "结论：在有向图外向/内向树矩阵里加减同一格恰好抵消，但在无向图写法里会出错！理由：无向图一条边会把两端度数各加一次（a[u][u] += w 执行两次），同时 a[u][v] 和 a[v][u] 各减一次也执行两次，虽然数值仍碰巧抵消，但代码里常写成先取模再累加或带权变换，极易埋下逻辑混淆；更重要的是自环绝不可能出现在任何生成树中，进循环第一句写 if (u == v) continue 是最清晰无隐患的防御。常见错路：无向图只减了一次 a[u][v] 却加了两次 a[u][u]，自环直接破坏行列式。"),
    ],
))

SEC.append(DERIVE(
    "Matrix-Tree 的代数组合本质与任意模数辗转相除消元",
    [P("问题：为什么删去一行一列的行列式就能恰好数出全部生成树？并且当模数不是质数（如 10<sup>9</sup>）时，乘法逆元不存在，怎么求模下行列式？")],
    [("① Cauchy-Binet 视角与边权乘积和扩展",
      [P("给无向图每条边 e = (u, v) 任意定向并构造 n × m 关联矩阵 B（第 e 列在 u 处为 +√w<sub>e</sub>、v 处为 −√w<sub>e</sub>），容易验证 <code>B · B<sup>T</sup> = L</code>。删去 B 的第 r 行得 (n−1) × m 矩阵 B'，由 <b>Cauchy-Binet 公式</b>：<code>det(B' · B'<sup>T</sup>) = ∑<sub>|S|=n−1</sub> det(B'<sub>S</sub>)<sup>2</sup></code>。若边集 S 含环，其列向量线性相关故行列式为 0；若 S 是生成树，则可逐片剥叶消成对角阵，<code>det(B'<sub>S</sub>)<sup>2</sup> = ∏<sub>e∈S</sub> w<sub>e</sub></code>！")],
      [P("验证：于是 <code>det(L') = ∑<sub>T</sub> ∏<sub>e∈T</sub> w<sub>e</sub></code>。当每条边权都置为 1 时退化为纯计数；有向图只需把外向树看作「每个非根点独立挑一条入边再容斥掉所有有向环」，行列式展开的符号恰好抵消所有含环方案。")]),
     ("② 无逆元辗转相除高斯消元（通用合数模与质数模）",
      [P("消元到第 i 列时，对于下方每一行 j &gt; i，若 <code>a[j][i] != 0</code>，不必求逆元：反复令 <code>t = a[i][i] / a[j][i]</code>，用第 i 行减去 t 倍第 j 行（整除向零取整），再交换第 i 行与第 j 行（同时 <code>det = -det</code>），直到其中一行的第 i 列归零。这相当于在 (a[i][i], a[j][i]) 上做欧几里得辗转相除，最终 <code>a[j][i]</code> 必归零且行变换只用倍加和换行，绝对不改变行列式的值！")],
      [P("验证：第 i 列中每次交换都会使 <code>min(a[i][i], a[j][i])</code> 至少减半，因此整列所有行 j &gt; i 合计只会发生 O(n + log P) 次行减操作（而不是 O(n log P) 次），每次行减 O(n)，故总复杂度为 <b>O(n<sup>3</sup> + n<sup>2</sup> log P)</b>，比逆元版仅多一个可忽略的低阶项。")])],
    [P("结论：Matrix-Tree 定理把生成树权积和统一转化为 (n−1) 阶行列式，配合辗转相除高斯消元，一套代码即可无痛通吃质数模与合数模。")],
    cover="覆盖：Cauchy-Binet 原理 / 辗转相除消元复杂度",
    think=[
        ("辗转相除高斯消元在每一对 (i, j) 里都套了 while (a[j][i]) 循环，为什么它的总时间复杂度不是 O(n³ log P)，而是 O(n³ + n² log P)？",
         "结论：因为同一列 i 里，主元 a[i][i] 在处理完 j 后会继续缩小并继承给 j + 1，整个第 i 列累计减半次数不超过 log₂P，而非每行 j 都独立耗费 log₂P 次。理由：每次进入 while 并交换两行，新的 a[i][i] 严格变为余数（至少减半或立即清零），因此固定列 i 时，j 从 i+1 扫到 n 的全部 while 迭代总数至多为 (n - i) + log₂P 次；每次行减需 O(n) 时间，对 n 列求和即得 O(n³ + n² log P)。常见错路：误以为辗转相除会比逆元版慢 log P 倍，在质数模题里不敢写，反而遇到合数模时无从下手。"),
    ],
))

SEC.append(WALK(
    "Matrix-Tree 模板落地：无向图与有向图生成树权积之和",
    [P('例题 · 【模板】Matrix-Tree 定理 · <a href="https://www.luogu.com.cn/problem/P6178" target="_blank" rel="noopener">洛谷 P6178</a> <span class="badge diff">省选/NOI-</span> —— 给定 n ≤ 300 点、m ≤ 10<sup>5</sup> 条带权边及类型 t ∈ {0, 1}：t = 0 求无向图所有生成树边权积之和；t = 1 求有向图以 1 为根的外向树边权积之和，答案对 10<sup>9</sup> + 7 取模。')],
    [("① 辗转相除消元求 (n−1) 阶行列式核心",
      [C(r'''long long det = 1;
for (int i = 2; i <= n; ++i) {
    for (int j = i + 1; j <= n; ++j) {
        while (a[j][i]) {
            long long t = a[i][i] / a[j][i];
            if (t) {
                for (int k = i; k <= n; ++k)
                    a[i][k] = (a[i][k] - t * a[j][k] % MOD + MOD) % MOD;
            }
            swap(a[i], a[j]);
            det = (MOD - det) % MOD;
        }
    }
    if (a[i][i] == 0) return 0;
    det = det * a[i][i] % MOD;
}''', "删去第 1 行第 1 列后的辗转相除消元"),
       DIAG("flow", cap="最优比率二分判定 & 辗转相除高斯消元求模下行列式流程", items=[
           "按图类型建基尔霍夫矩阵 L（忽略自环 u == v，重边直接累加）",
           "直接对子矩阵 [2..n]×[2..n] 消元（等价于删去根 1 的第 1 行第 1 列）",
           {"c": "t = a[i][i] / a[j][i]; 行减并 swap(a[i], a[j]);", "t": "反复辗转相除直到 a[j][i] == 0，每次换行翻转 det 符号"},
           {"q": "消完本列后对角元 a[i][i] == 0？", "yes": "图不连通或无合法根向树，行列式直接为 0", "no": "det = det * a[i][i] % MOD，继续下一列"},
           "输出非负结果 (det % MOD + MOD) % MOD",
       ])],
      [P("注意交换行用 <code>swap(a[i], a[j])</code> 时若 <code>a</code> 是二维静态数组，在 C++ 中 <code>std::swap</code> 整行耗时 O(n)，同样在 O(n<sup>3</sup>) 预算内；且矩阵下标直接从 2 到 n 遍历就天然删去了根 1 的行列。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 305;
const long long MOD = 1000000007LL;
long long a[N][N];

long long gauss_det(int n) {
    long long det = 1;
    for (int i = 2; i <= n; ++i) {
        for (int j = i + 1; j <= n; ++j) {
            while (a[j][i]) {
                long long t = a[i][i] / a[j][i];
                if (t) {
                    for (int k = i; k <= n; ++k)
                        a[i][k] = (a[i][k] - t * a[j][k] % MOD + MOD) % MOD;
                }
                for (int k = i; k <= n; ++k) swap(a[i][k], a[j][k]);
                det = (MOD - det) % MOD;
            }
        }
        if (a[i][i] == 0) return 0;
        det = det * a[i][i] % MOD;
    }
    return (det + MOD) % MOD;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, type;
    cin >> n >> m >> type;
    for (int i = 1; i <= m; ++i) {
        int u, v;
        long long w;
        cin >> u >> v >> w;
        if (u == v) continue;
        w %= MOD;
        if (type == 0) {
            a[u][u] = (a[u][u] + w) % MOD;
            a[v][v] = (a[v][v] + w) % MOD;
            a[u][v] = (a[u][v] - w + MOD) % MOD;
            a[v][u] = (a[v][u] - w + MOD) % MOD;
        } else {
            a[v][v] = (a[v][v] + w) % MOD;
            a[u][v] = (a[u][v] - w + MOD) % MOD;
        }
    }
    cout << gauss_det(n) << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(n<sup>3</sup> + n<sup>2</sup> log MOD + m)，n = 300 时约 2.7×10<sup>7</sup> 次运算，50 ms 内通过。若图不连通，消元途中必出现 <code>a[i][i] == 0</code>，正确返回 0。")])],
    [P("竞赛用法：Matrix-Tree 定理是生成树计数的唯一标配。只要记住「无向对称、外向加终点入度、内向加起点出度、删根行列、辗转相除消元」，就能覆盖绝大多数计数变体。")],
    cover="覆盖：洛谷 P6178 / Matrix-Tree 完整模板",
    tags=["模型：Matrix-Tree 定理", "O(n³ + n² log P)", "坑：换行翻号与删根行列"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（有向图内外向度数写反）：</b>外向树（从根出发）是每个非根点选 1 条<b>入边</b>，对角线必须加 <code>a[v][v] += w</code>；内向树（指向根）是每个非根点选 1 条<b>出边</b>，对角线加 <code>a[u][u] += w</code>。写反会算出完全不同的答案。",
    "<b>错 2（辗转相除忘记换行翻号或负数取模）：</b>每交换两行必须执行 <code>det = (MOD - det) % MOD</code>；矩阵减法 <code>a[i][k] - t * a[j][k] % MOD</code> 必须加 <code>MOD</code> 再取模，保证矩阵内所有元素非负才能正确整除 <code>a[i][i] / a[j][i]</code>。",
    "<b>错 3（实数二分用 while 死循环或上界偏小）：</b>浮点二分受 <code>double</code> 53 位尾数限制，当 <code>r</code> 很大而 <code>eps = 1e-10</code> 时 <code>mid == l</code> 会死循环；务必改为固定迭代 60~80 次。",
    "<b>错 4（概率生成树漏处理 p = 1 除零）：</b>遇到 <code>p<sub>e</sub> / (1 − p<sub>e</sub>)</code> 转化时，直接除以 <code>1 - 1.0</code> 会产生 <code>NaN/Inf</code>，必须对接近 1 的概率做极小微调（如夹到 <code>1 - 1e-8</code>）并全程使用 <code>long double</code>。"
]))

SEC.append(REPRO(
    "独立默写「辗转相除版 Matrix-Tree」模板，用完全图 K<sub>n</sub> 验证凯莱公式（生成树数应严格等于 n<sup>n−2</sup>，如 n = 5 得 125、n = 6 得 1296）。",
    "用 5 个点的随机有向图写一份枚举所有 n−1 条边子集的暴力，与外向树/内向树 Matrix-Tree 输出对拍 200 组，刻意调换 a[u][u] 与 a[v][v] 观察差异。"
))

M = MATH("数学补给：Cayley 公式推论与辗转消元势能证明", [
    P("将 Matrix-Tree 定理应用到 n 阶完全图 K<sub>n</sub>：基尔霍夫矩阵删去一行一列后是 (n−1) 阶方阵，对角元全为 n−1，非对角元全为 −1。把所有行加到第一行得第一行全为 1，再把第一行加到其余各行化为上三角阵，对角线依次为 1, n, n, …, n，乘积恰好为 n<sup>n−2</sup>，即著名的 <b>Cayley（凯莱）公式</b>。"),
    P("势能分析：在辗转相除消元处理第 i 列时，定义势能 Φ = log<sub>2</sub>(max(1, a[i][i]))。每当第 j 行使内层 while 循环多执行一步（即非最后一次把 <code>a[j][i]</code> 变成 0），就有 <code>a[i][i]</code> 替换为 <code>a[i][i] mod a[j][i] &lt; a[i][i] / 2</code>，势能 Φ 至少减 1。整列 Φ 初始至多 log<sub>2</sub> P，故所有行共享的额外迭代不超过 log<sub>2</sub> P 次，总操作数为 O(n<sup>3</sup> + n<sup>2</sup> log P)。")
])

CHECK = [
    "看到生成树上的分式极值目标，能立刻去分母线性化并确定 check(mid) 的单调方向与阈值。",
    "能分清无向图、有向图外向树、有向图内向树三种基尔霍夫矩阵的对角元与删行删列规则。",
    "能不查模板写出合数模可用的辗转相除高斯消元求行列式，并保证矩阵元素全程非负。",
]

CH1 = CH(
    "[HEOI2015] 小 Z 的房间", "P4111", "省选/NOI-", "https://www.luogu.com.cn/problem/P4111",
    [P("给定一个 n × m（n, m ≤ 9）的网格，<code>.</code> 表示房间、<code>*</code> 表示柱子。相邻房间之间有墙，打通一些墙使所有房间连通且任意两个房间之间恰好只有一条简单路径（即构成生成树）。求合法打通方案数对 <b>10<sup>9</sup></b> 取模的结果。")],
    sample="输入：\n3 3\n...\n.*.\n...\n\n输出：\n8",
    hint=["把每个房间 <code>.</code> 编号为图的顶点，四联通相邻的两个房间连一条无向边，问题就是求该无向图的生成树个数。",
          "注意模数是 <b>10<sup>9</sup>（非质数！）</b>，不能用费马小定理求逆元，必须用辗转相除高斯消元。"],
    idea=["给每个房间格子 <code>.</code> 分配连续编号 1..cnt（最多 81 个点）。若两个房间上下或左右相邻，就在它们之间连一条权为 1 的无向边（遍历时只向右和向下连边避免重复）。",
          "若房间总数 <code>cnt &lt;= 1</code>，生成树数为 1（若无房间按题意不可能，可特判 0）。否则构造 cnt × cnt 基尔霍夫矩阵，删去第 1 行第 1 列。",
          "模数 <code>MOD = 1000000000</code> 不是质数，直接套用本节的辗转相除高斯消元求行列式即可。点数 V ≤ 81，O(V<sup>3</sup>) 仅约 5×10<sup>5</sup> 次运算。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int V = 85;
const long long MOD = 1000000000LL;
int id[12][12];
long long a[V][V];

void add_edge(int u, int v) {
    a[u][u] = (a[u][u] + 1) % MOD;
    a[v][v] = (a[v][v] + 1) % MOD;
    a[u][v] = (a[u][v] - 1 + MOD) % MOD;
    a[v][u] = (a[v][u] - 1 + MOD) % MOD;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<string> grid(n);
    int cnt = 0;
    for (int i = 0; i < n; ++i) {
        cin >> grid[i];
        for (int j = 0; j < m; ++j)
            if (grid[i][j] == '.') id[i][j] = ++cnt;
    }
    if (cnt <= 1) {
        cout << (cnt == 1 ? 1 : 0) << '\n';
        return 0;
    }
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            if (!id[i][j]) continue;
            if (i + 1 < n && id[i + 1][j]) add_edge(id[i][j], id[i + 1][j]);
            if (j + 1 < m && id[i][j + 1]) add_edge(id[i][j], id[i][j + 1]);
        }
    }
    long long det = 1;
    for (int i = 2; i <= cnt; ++i) {
        for (int j = i + 1; j <= cnt; ++j) {
            while (a[j][i]) {
                long long t = a[i][i] / a[j][i];
                if (t) {
                    for (int k = i; k <= cnt; ++k)
                        a[i][k] = (a[i][k] - t * a[j][k] % MOD + MOD) % MOD;
                }
                for (int k = i; k <= cnt; ++k) swap(a[i][k], a[j][k]);
                det = (MOD - det) % MOD;
            }
        }
        if (a[i][i] == 0) {
            cout << 0 << '\n';
            return 0;
        }
        det = det * a[i][i] % MOD;
    }
    cout << (det + MOD) % MOD << '\n';
    return 0;
}''',
    explain=[("只向右 (i, j+1) 与向下 (i+1, j) 连边", "避免每条无向墙被重复添加两次导致边权变成 2"),
             ("MOD = 1000000000LL", "合数模必须用辗转相除消元，绝对不能用快速幂求逆元")],
    pitfalls=["习惯性把模数写成 10^9 + 7 会直接 WA，本题模数是 10^9。",
              "若所有房间被柱子隔成多个连通块，消元时出现 a[i][i] == 0 必须输出 0。"],
)

CH2 = CH(
    "[SDOI2014] 重建", "P3317", "省选/NOI-", "https://www.luogu.com.cn/problem/P3317",
    [P("给定 n ≤ 50 座城市，任意两座城市 (i, j) 之间的道路以给定实数概率 p<sub>ij</sub> 独立保留（矩阵对称且对角元为 0）。求所有保留下来的道路恰好构成一棵生成树的概率（允许绝对/相对误差 10<sup>−4</sup>）。")],
    sample="输入：\n3\n0 0.5 0.5\n0.5 0 0.5\n0.5 0.5 0\n\n输出：\n0.37500000",
    hint=["一棵固定生成树 T 恰好出现的概率是 <code>∏<sub>e∈T</sub> p<sub>e</sub> · ∏<sub>e∉T</sub> (1 − p<sub>e</sub>)</code>。",
          "把所有边的公共因子 <code>∏<sub>i&lt;j</sub> (1 − p<sub>ij</sub>)</code> 提到求和外面，里面恰好变成带权 Matrix-Tree 的 <code>∑<sub>T</sub> ∏<sub>e∈T</sub> (p<sub>e</sub> / (1 − p<sub>e</sub>))</code>！"],
    idea=["目标概率为 <code>∑<sub>T</sub> (∏<sub>e∈T</sub> p<sub>e</sub> · ∏<sub>e∉T</sub> (1 − p<sub>e</sub>))</code>。提取全局乘积 <code>P = ∏<sub>1≤i&lt;j≤n</sub> (1 − p<sub>ij</sub>)</code> 后，式子化为 <code>P · ∑<sub>T</sub> ∏<sub>e∈T</sub> w<sub>e</sub></code>，其中每条无向边赋权 <code>w<sub>e</sub> = p<sub>e</sub> / (1 − p<sub>e</sub>)</code>。",
          "对权矩阵 <code>w<sub>e</sub></code> 构造基尔霍夫矩阵，用 <code>long double</code> 列主元高斯消元求出 (n−1) 阶主子式行列式绝对值，再乘以 P 即得答案。",
          "边界处理：当某条边满足 <code>p<sub>ij</sub> = 1</code> 时，分母 <code>1 − p<sub>ij</sub></code> 为 0。将所有 <code>p<sub>ij</sub> &gt; 1 − 10<sup>−8</sup></code> 夹紧为 <code>1 − 10<sup>−8</sup></code>，配合 <code>long double</code> 即可安全消元且满足精度要求。时间 O(n<sup>3</sup>)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 55;
long double a[N][N];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    long double prod = 1.0L;
    const long double EPS = 1e-8L;
    for (int i = 1; i <= n; ++i) {
        for (int j = 1; j <= n; ++j) {
            long double p;
            cin >> p;
            if (i < j) {
                if (p > 1.0L - EPS) p = 1.0L - EPS;
                prod *= (1.0L - p);
                long double w = p / (1.0L - p);
                a[i][i] += w;
                a[j][j] += w;
                a[i][j] -= w;
                a[j][i] -= w;
            }
        }
    }
    long double det = 1.0L;
    for (int i = 2; i <= n; ++i) {
        int piv = i;
        for (int j = i + 1; j <= n; ++j)
            if (fabsl(a[j][i]) > fabsl(a[piv][i])) piv = j;
        if (fabsl(a[piv][i]) < 1e-18L) {
            cout << fixed << setprecision(8) << 0.0 << '\n';
            return 0;
        }
        if (piv != i) {
            for (int k = i; k <= n; ++k) swap(a[i][k], a[piv][k]);
            det = -det;
        }
        det *= a[i][i];
        for (int j = i + 1; j <= n; ++j) {
            long double factor = a[j][i] / a[i][i];
            for (int k = i; k <= n; ++k) a[j][k] -= factor * a[i][k];
        }
    }
    long double ans = fabsl(det) * prod;
    cout << fixed << setprecision(8) << (double)ans << '\n';
    return 0;
}''',
    explain=[("if (i < j)", "对称矩阵只处理上三角，每条无向边只计一次 (1 - p) 与 w"),
             ("piv 列主元选择 + long double", "防止出现极小主元放大浮点误差，同时容忍 p = 1 夹紧后 w ≈ 10^8 的量级")],
    pitfalls=["忘记只枚举 i < j 会把每条边算两遍，导致 prod 平方、矩阵权值翻倍。",
              "遇到 p = 1 不做 1 - eps 夹紧会直接除零得到 NaN；不做列主元选择容易在浮点消元中精度崩坏。"],
)

LESSONS = [LESSON(
    73, "特殊生成树与生成树计数（最优比率生成树与 Matrix-Tree）",
    "掌握 0/1 分数规划求解最优比率生成树，以及基尔霍夫矩阵与辗转相除高斯消元实现无向/有向图生成树计数。",
    85, ["最优比率生成树", "Matrix-Tree", "基尔霍夫矩阵"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 0/1 分数规划 / Matrix-Tree 定理", "《算法竞赛进阶指南》数学与图论拓展"],
)]
