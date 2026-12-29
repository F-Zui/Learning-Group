# -*- coding: utf-8 -*-
"""第 137 节 · DP 优化（五）：决策单调性与四边形不等式优化"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("当动态规划的转移代价函数不拆成一次项与乘积项（因此无法直接套用斜率优化）时，若最优转移点随状态编号单调不降，仍可借助决策单调性将复杂度降一维。本节按「分治优化（离线 / 分层型）→ 二分队列（在线 1D/1D）→ 二维四边形不等式（区间 / 分层压维）」三个主题依次展开。"))
SEC.append(Q("先打表验证最优决策点是否单调，再依据「转移是否依赖本层状态」在分治与二分队列之间二选一；二维区间或分层问题可直接用上下界夹逼压到 O(n²)。"))

# ================================================================ 主题 1：决策单调性、四边形不等式与分治优化
SEC.append(INTRO(
    "决策单调性与四边形不等式：最优转移点为何单调不降",
    what=[P("对转移方程 f(i) = min<sub>j&lt;i</sub>(g(j) + w(j, i))，记使右侧取到最优值的下标为最优决策点 p(i)（有多个最优时统一取最左或最右）。若对任意 i₁ &lt; i₂ 均有 p(i₁) ≤ p(i₂)，则称该 DP 具有<b>决策单调性</b>。判断代价函数 w(j, i) 是否满足决策单调性的经典充分条件是<b>四边形不等式</b>：对任意 a ≤ b ≤ c ≤ d，最小化问题满足 w(a, c) + w(b, d) ≤ w(a, d) + w(b, c)（即「交叉 ≤ 包含」）；最大化问题将不等号反向为「交叉 ≥ 包含」。")],
    can=[L(["<b>离线 / 分层型 2D/1D 分治优化</b>：当转移方程右侧的 g(j) 与当前层待求的 f(i) 无关（如分层 DP 的上一层或静态数组）时，分治函数 <code>solve(l, r, L, R)</code> 可将 O(n²) 的单层转移压缩到 O(n log n)；",
            "<b>适用边界</b>：分治法要求求区间中点 mid 的最优决策时，候选区间 [L, R] 内的所有 g(j) 已全部就绪，因此不能直接处理依赖本层已算状态的在线 1D/1D 转移。"])],
    frame=[C(r'''// 分治优化最小骨架：求 f[l..r]，已知它们的最优决策都在 [L, R] 内
void solve(int l, int r, int L, int R) {
    if (l > r) return;
    int mid = (l + r) >> 1, best = L;
    long long best_val = INF;
    for (int j = L; j <= min(R, mid - 1); ++j) {
        long long v = g[j] + w(j, mid);
        if (v < best_val) best_val = v, best = j;
    }
    f[mid] = best_val;
    solve(l, mid - 1, L, best);
    solve(mid + 1, r, best, R);
}''', "分治优化基本框架"),
           T(["关键概念 / 方法", "判定条件与复杂度"], [
               ["四边形不等式（求最小）", "a ≤ b ≤ c ≤ d 时 w(a,c)+w(b,d) ≤ w(a,d)+w(b,c)"],
               ["四边形不等式（求最大）", "a ≤ b ≤ c ≤ d 时 w(a,c)+w(b,d) ≥ w(a,d)+w(b,c)"],
               ["分治优化 solve(l,r,L,R)", "g(j) 已就绪时单层 O(n log n)，总空间 O(n)"],
               ["打表验单调", "小数据 n=20 暴力输出 p[i]，检查是否单调不降"],
           ]),
           DIAG("matrix", cap="代价矩阵 w(j, i) = (i - j)² 与最优决策点 p(i) 单调表（行 j 为决策，列 i 为状态）",
                head_row=["i=1", "i=2", "i=3", "i=4", "i=5"],
                head_col=["j=0", "j=1", "j=2", "j=3", "j=4"],
                rows=[["1", "4", "9", "16", "25"],
                      ["",  "1", "4", "9",  "16"],
                      ["",  "",  "1", "4",  "9"],
                      ["",  "",  "",  "1",  "4"],
                      ["",  "",  "",  "",   "1"]],
                hl=[(0, 0), (1, 1), (1, 2), (2, 3), (3, 4)],
                note="任意取 a=0, b=1, c=2, d=3：交叉 w(0,2)+w(1,3)=4+4=8 ≤ 包含 w(0,3)+w(1,2)=9+1=10，最优决策随 i 单调右移")],
    cover="覆盖：决策单调性 / 四边形不等式 / 分治框架",
    think=[
        ("赛场上遇到一道转移代价复杂的 DP，如何快速判断它是否满足决策单调性，最大化问题的不等号怎么改？",
         "结论：先写 10 行暴力打表输出每个状态的最优决策点 p(i)，若全部单调不降再做代数验证。理由：不少代价函数（含绝对值、开方或高次幂）直接手推不等式较慢，打表能秒排错路；最大化问题中只需将四边形不等式改为 w(a,c)+w(b,d) ≥ w(a,d)+w(b,c)（即交叉大于等于包含），若代价为上凸函数则通常满足。常见错路：只测一组递增样例就下结论，应随机生成含正负波动的数据反复验证。"),
    ],
))

SEC.append(DERIVE(
    "四边形不等式推导：为何交叉小于包含必然推出决策单调性",
    [P("问题：朴素转移 f(i) = min<sub>j&lt;i</sub>(g(j) + w(j, i)) 枚举所有 j 需要 O(n²)。为什么只要代价函数 w 满足四边形不等式，就能保证 p(i₁) ≤ p(i₂) 从而把枚举区间切半？")],
    [("① 反证法锁死决策顺序",
      [P("以最小化问题为例，设存在 i₁ &lt; i₂ 但其最优决策点满足 p₂ = p(i₂) &lt; p(i₁) = p₁。因 p₁ 是 i₁ 的最优决策，且在平局时统一取最左，有 g(p₁) + w(p₁, i₁) &lt; g(p₂) + w(p₂, i₁)；因 p₂ 是 i₂ 的最优决策，有 g(p₂) + w(p₂, i₂) ≤ g(p₁) + w(p₁, i₂)。两式左右相加并消去 g(p₁) + g(p₂)，得到 w(p₁, i₁) + w(p₂, i₂) &lt; w(p₂, i₁) + w(p₁, i₂)。")],
      [P("验证：注意到 p₂ &lt; p₁ ≤ i₁ &lt; i₂，令 a = p₂, b = p₁, c = i₁, d = i₂，上式恰为「包含 &lt; 交叉」，与四边形不等式 w(a,c)+w(b,d) ≤ w(a,d)+w(b,c) 直接矛盾，故必有 p(i₁) ≤ p(i₂)。")]),
     ("② 差分等价判别法",
      [P("实际证明一个函数 w(j, i) 是否满足四边形不等式，不必枚举四个变量：只需检验对任意 j &lt; i，二阶差分 w(j, i+1) + w(j+1, i) ≤ w(j, i) + w(j+1, i+1) 是否恒成立；将其累加即可还原任意 a ≤ b ≤ c ≤ d 的一般形式。对于连续可导函数 w(j, i) = φ(i - j)，这等价于 φ''(x) ≥ 0（求最小需下凸，求最大需上凸）。")],
      [P("验证：取 φ(x) = √x，φ'(x) = 1/(2√x) &gt; 0，φ''(x) = -1/(4x^(3/2)) &lt; 0 为严格上凸函数，因此满足最大化版本的四边形不等式。")]),
     ("③ 分治树的复杂度收口",
      [P("递归调用 <code>solve(l, mid-1, L, best)</code> 与 <code>solve(mid+1, r, best, R)</code> 时，同一递归深度上的决策区间 [L, best] 与 [best, R] 仅在端点 best 处重叠 1 个位置。深度 d 最多有 2<sup>d</sup> 个节点，每个节点的决策区间长度之和不超过 n + 2<sup>d</sup> = O(n)。")],
      [P("验证：由于区间长度每次折半，树高严格不超过 ⌈log₂ n⌉ + 1，因此单层总枚举次数严格为 O(n log n)。")])],
    [P("结论：凡满足四边形不等式且右侧不依赖本层状态的 DP，分治优化均可在 O(n log n) 内求出整层答案，代码不足 15 行。")],
    cover="覆盖：四边形不等式证明 / 差分判别 / 分治复杂度",
    think=[
        ("为什么分治函数 solve(l, r, L, R) 不能直接用来优化形如 f[i] = min(f[j] + w(j, i)) 的同层在线 1D/1D 转移？",
         "结论：因为递归顺序破坏了状态计算的拓扑依赖。理由：分治法必须先计算区间中点 mid 的 f[mid]，再去计算左半区间 [l, mid-1]；但计算 f[mid] 时可能需要用到来自左半区间（j ∈ [l, mid-1]）的 f[j]，此时那些 f[j] 尚未算出来，导致读到未初始化的旧值。常见错路：强行把分治套在在线 1D/1D 上，应改用本节主题 2 的二分队列法，或用 CDQ 分治结合决策单调性处理。"),
    ],
))

SEC.append(WALK(
    "分治优化落地：正反两遍求解最大高度增量",
    [P('例题 · [POI 2011] Lightning Conductor · <a href="https://www.luogu.com.cn/problem/P3515" target="_blank" rel="noopener">洛谷 P3515</a> <span class="badge diff">省选-</span> —— 给定长度 n ≤ 5×10⁵ 的非负整数序列 a，对每个 i 求最小非负整数 p<sub>i</sub>，使得对任意 1 ≤ j ≤ n 均有 a<sub>j</sub> ≤ a<sub>i</sub> + p<sub>i</sub> - √|i - j|。')],
    [("① 拆绝对值与分治主函数",
      [C(r'''void solve(int l, int r, int L, int R, double *res) {
    if (l > r) return;
    int mid = (l + r) >> 1, best = L;
    double mx = -1e18;
    int hi = min(mid, R);
    for (int j = L; j <= hi; ++j) {
        double v = a[j] + sq[mid - j];
        if (v > mx) mx = v, best = j;
    }
    res[mid] = mx;
    solve(l, mid - 1, L, best, res);
    solve(mid + 1, r, best, R, res);
}''', "核心分治转移"),
       DIAG("flow", cap="P3515 正反两遍分治优化执行流程", items=[
           "读入序列 a[1..n]，预处理 sq[d] = sqrt(d)",
           {"c": "solve(1, n, 1, n, f1);", "t": "第一遍：处理所有 j ≤ i 的贡献"},
           "翻转序列 a[1..n] 为反序，再执行 solve(1, n, 1, n, f2)",
           {"q": "汇总 max(f1[i], f2[n+1-i]) 是否小于 a[i]？", "yes": "p[i] = 0", "no": "p[i] = ceil(mx - 1e-9) - a[i]"},
           "逐行输出 p[1..n]",
       ])],
      [P("将不等式移项得 p<sub>i</sub> = ⌈max<sub>j</sub>(a<sub>j</sub> + √|i - j|)⌉ - a<sub>i</sub>；按 j ≤ i 与 j ≥ i 拆成两遍后，绝对值消失，φ(d) = √d 严格上凸满足最大化决策单调性，且右侧只含静态数组 a[j]，完美契合分治。")]) ,
     ("② 预处理平方根与向上取整精度保护",
      [C(r'''for (int i = 0; i <= n; ++i) sq[i] = sqrt((double)i);
// ... 正反两遍分治完成后：
for (int i = 1; i <= n; ++i) {
    double mx = max(f1[i], f2[n + 1 - i]);
    long long ans = (long long)ceil(mx - 1e-9) - a[i];
    if (ans < 0) ans = 0;
    cout << ans << '\n';
}''', "防浮点误差与常数优化")],
      [P("循环内部直接调用 sqrt 会触发上千万次浮点开方导致卡常；预处理 sq[] 后变为数组寻址，减去 1e-9 再 ceil 可防止整数结果在浮点下变成 x.0000000001 而被多进 1。")]) ,
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
int n;
long long a[MAXN];
double sq[MAXN], f1[MAXN], f2[MAXN];

void solve(int l, int r, int L, int R, double *res) {
    if (l > r) return;
    int mid = (l + r) >> 1, best = L;
    double mx = -1e18;
    int hi = min(mid, R);
    for (int j = L; j <= hi; ++j) {
        double v = a[j] + sq[mid - j];
        if (v > mx) {
            mx = v;
            best = j;
        }
    }
    res[mid] = mx;
    solve(l, mid - 1, L, best, res);
    solve(mid + 1, r, best, R, res);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = 0; i <= n; ++i) sq[i] = sqrt((double)i);
    solve(1, n, 1, n, f1);
    reverse(a + 1, a + n + 1);
    solve(1, n, 1, n, f2);
    reverse(a + 1, a + n + 1);
    for (int i = 1; i <= n; ++i) {
        double mx = max(f1[i], f2[n + 1 - i]);
        long long ans = (long long)ceil(mx - 1e-9) - a[i];
        if (ans < 0) ans = 0;
        cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总时间复杂度 O(n log n)，空间复杂度 O(n)；翻转序列后记得再翻转回来（或单独存原数组），避免最后减 a[i] 减到倒序元素。")])],
    [P("竞赛用法：只要发现状态转移右侧只依赖静态数组或上一层 DP 且代价呈凸性，直接上正反分治；高危坑是忘记把循环上界卡到 min(mid, R) 以及浮点向上取整未处理极小舍入误差。")],
    cover="覆盖：洛谷 P3515 / 分治优化决策单调性",
    tags=["模型：离线分治决策单调性", "O(n log n)", "坑：ceil精度与min(mid,R)"],
    think=[
        ("如果在 P3515 的 solve 函数中把枚举上界 min(mid, R) 漏写、直接循环到 R，会发生什么问题？",
         "结论：既会数组负下标越界导致 RE/WA，还会破坏第一遍仅统计 j ≤ i 的单侧假设。理由：当 j &gt; mid 时，mid - j 为负数，访问 sq[mid - j] 直接越界读取垃圾内存或崩溃；即便改成 sq[abs(mid - j)]，把两侧混在同一遍里也会破坏函数单调性——|i - j| 在 j = i 处折返，不再满足单调的四边形不等式。常见错路：以为绝对值函数整体都满足决策单调性而试图一遍分治做完。"),
    ],
))

# ================================================================ 主题 2：在线 1D/1D 的二分队列法
SEC.append(INTRO(
    "二分队列（单调栈 + 二分拐点）：应对同层依赖的在线 1D/1D 转移",
    what=[P("对于在线 1D/1D 转移 f(i) = min<sub>j&lt;i</sub>(f(j) + w(j, i))，必须按 i = 1, 2, …, n 逐个算出 f(i) 后再将其作为新决策加入候选集合。由于决策单调性保证每个决策点 j 在未来状态 [i+1, n] 上统治一段连续区间，我们可以用队列按顺序维护若干三元组 <code>(p, l, r)</code>，表示状态 x ∈ [l, r] 当前的最优决策点都是 p。")],
    can=[L(["<b>在线 O(n log n) 维护</b>：每算出一个 f(i)，先从队头 O(1) 取出统治 i 的最优决策，再从队尾整段弹出被 i 完全压制的旧三元组，最后在最后一个未弹出的三元组内二分出 i 反超旧决策的分界点 pos；",
            "<b>与分治法的分工</b>：分治法只能处理离线 / 分层转移但代码极短且支持莫队指针维护代价；二分队列可处理同层在线转移，但要求给定任意 (j, i) 能在 O(1) 内算出 w(j, i)。"])],
    frame=[C(r'''struct Seg { int p, l, r; };  // 状态区间 [l, r] 的当前最优决策是 p
Seg q[MAXN];
int hh = 1, tt = 0;
// 1. 队头推进：找到包含 i 的三元组，用 q[hh].p 更新 dp[i]
// 2. 清理队头过期前缀，使队内区间全部满足 l >= i + 1
// 3. 队尾弹区间：若在 q[tt].l 处新决策 i 已不劣于 q[tt].p，则整段弹掉
// 4. 若队列非空，在 [q[tt].l, q[tt].r] 内二分第一个 i 不劣于 q[tt].p 的位置 pos
//    把 q[tt].r 改为 pos - 1，并压入 {i, pos, n}''', "二分队列四步骨架"),
           DIAG("compare", cap="分治法 vs 二分队列法选型对照",
                left=("分治优化 solve(l, r, L, R)", [
                    "要求右侧不依赖本层 dp 值（离线 / 分层）",
                    "允许代价 w(j, i) 无法 O(1) 算，可配莫队指针",
                    "代码约 12 行，常数小、不易写错边界",
                ]),
                right=("二分队列维护 (p, l, r)", [
                    "支持同层在线依赖 f[i] = min(f[j] + w(j, i))",
                    "要求能 O(1) 计算任意一对 (j, i) 的转移值",
                    "需仔细维护队头收缩、队尾弹段与二分边界",
                ]))],
    cover="覆盖：二分队列概念 / 四步框架 / 双法选型",
))

SEC.append(DERIVE(
    "二分队列的正确性与均摊复杂度：为什么三元组区间始终有序不重叠",
    [P("问题：新决策 i 加入后，会不会在队列中间某处胜过旧决策、却在更后面又输回去，导致需要把统治区间拆成很多碎片？")],
    [("① 超越点唯一性（单调交叉）",
      [P("考虑任意两个旧/新决策 j₁ &lt; j₂，定义二者在状态 x ≥ j₂ 处的差值函数 Δ(x) = (f(j₂) + w(j₂, x)) - (f(j₁) + w(j₁, x))。对任意 x₁ &lt; x₂，由四边形不等式 w(j₁, x₁) + w(j₂, x₂) ≤ w(j₁, x₂) + w(j₂, x₁)，移项即得 Δ(x₂) ≤ Δ(x₁)。也就是说 Δ(x) 关于 x 单调不增。")],
      [P("验证：单调不增函数最多只跨过零点一次，因此 j₂ 一旦在某个位置 pos 反超 j₁，它在整个后缀 [pos, n] 上都将一直不劣于 j₁，永远不会退回成碎片区间。")]),
     ("② 均摊 O(n log n) 复杂度证明",
      [P("每个决策 i 只会被压入队尾 1 次，且每个被压入的三元组至多在队头过期 1 次或在队尾被整段弹出 1 次，因此队头推进和队尾 <code>while</code> 弹出的总次数均摊 O(1)。每步只对停止弹出的那一个队尾区间做一次二分查找，耗时 O(log n)。")],
      [P("验证：n 步累加总弹出次数 ≤ n，总二分次数 ≤ n，总时间复杂度严格为 O(n log n)，空间复杂度 O(n)。")])],
    [P("结论：四边形不等式保证后加入的决策只能接管一个后缀区间，因此队列中所有三元组区间始终首尾相接、覆盖完整的剩余后缀 [i+1, n]。")],
    cover="覆盖：超越点唯一性 / 二分队列复杂度证明",
))

SEC.append(WALK(
    "用法 · 二分队列落地：长诗排版与高精度浮点数防溢出",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1912" target="_blank" rel="noopener">洛谷 P1912 [NOI2009] 诗人小G</a> <span class="badge diff">省选-</span> —— 多组数据（T ≤ 5），给定 n ≤ 10⁵ 句诗长度 a<sub>i</sub>、标准行长 L 与幂次 P ≤ 10；将诗分为若干连续行，每行代价为 |行内字符总长 + 空格数 - L|<sup>P</sup>，求最小总代价（超过 10¹⁸ 则输出 Too hard to arrange）并输出一种合法排版方案。')],
    [("① 前缀和化简与 long double 防溢出",
      [C(r'''long double qpow(long double a, int b) {
    long double res = 1;
    while (b) {
        if (b & 1) res *= a;
        a *= a;
        b >>= 1;
    }
    return res;
}
long double calc(int j, int i) {
    long double d = fabsl((long double)(s[i] - s[j] - 1 - L));
    return dp[j] + qpow(d, P);
}''', "转移代价与快速幂")],
      [P("令 s[i] = ∑(len(str[k]) + 1) 把每句末尾的空格打包进长度，则区间 (j, i] 的实际行长为 s[i] - s[j] - 1；由于 P ≤ 10 时单行代价可达 (3×10⁶)¹⁰，用 long long 和 double 均会溢出，必须使用 long double。")]) ,
     ("② 二分队列核心更新与队头收缩",
      [C(r'''int hh = 1, tt = 1;
q[1] = {0, 1, n};
for (int i = 1; i <= n; ++i) {
    while (hh <= tt && q[hh].r < i) ++hh;
    dp[i] = calc(q[hh].p, i);
    pre[i] = q[hh].p;
    if (i == n) break;
    if (q[hh].l <= i) q[hh].l = i + 1;
    if (q[hh].l > q[hh].r) ++hh;
    if (hh > tt) { q[++tt] = {i, i + 1, n}; continue; }
    if (calc(i, n) >= calc(q[tt].p, n)) continue;
    while (hh <= tt && calc(i, q[tt].l) <= calc(q[tt].p, q[tt].l)) --tt;
    if (hh > tt) {
        q[++tt] = {i, i + 1, n};
    } else {
        int lo = q[tt].l, hi = q[tt].r, pos = n + 1;
        while (lo <= hi) {
            int mid = (lo + hi) >> 1;
            if (calc(i, mid) <= calc(q[tt].p, mid)) pos = mid, hi = mid - 1;
            else lo = mid + 1;
        }
        q[tt].r = pos - 1;
        q[++tt] = {i, pos, n};
    }
}''', "二分队列主循环")],
      [P("先将队头左边界推进到 i + 1，保证队列内所有区间都严格位于未来位置；再先判 calc(i, n) 过滤掉完全无用的决策，避免二分越界。")]) ,
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const long double LIMIT = 1e18L;

struct Seg { int p, l, r; } q[MAXN];
int n, P, pre[MAXN];
long long L, s[MAXN];
long double dp[MAXN];
string poem[MAXN];

long double qpow(long double a, int b) {
    long double res = 1;
    while (b) {
        if (b & 1) res *= a;
        a *= a;
        b >>= 1;
    }
    return res;
}

long double calc(int j, int i) {
    long double d = fabsl((long double)(s[i] - s[j] - 1 - L));
    return dp[j] + qpow(d, P);
}

void solve_case() {
    cin >> n >> L >> P;
    s[0] = 0;
    for (int i = 1; i <= n; ++i) {
        cin >> poem[i];
        s[i] = s[i - 1] + (long long)poem[i].size() + 1;
    }
    int hh = 1, tt = 1;
    q[1] = {0, 1, n};
    dp[0] = 0;
    for (int i = 1; i <= n; ++i) {
        while (hh <= tt && q[hh].r < i) ++hh;
        dp[i] = calc(q[hh].p, i);
        pre[i] = q[hh].p;
        if (i == n) break;
        if (q[hh].l <= i) q[hh].l = i + 1;
        if (q[hh].l > q[hh].r) ++hh;
        if (hh > tt) {
            q[++tt] = {i, i + 1, n};
            continue;
        }
        if (calc(i, n) >= calc(q[tt].p, n)) continue;
        while (hh <= tt && calc(i, q[tt].l) <= calc(q[tt].p, q[tt].l)) --tt;
        if (hh > tt) {
            q[++tt] = {i, i + 1, n};
        } else {
            int lo = q[tt].l, hi = q[tt].r, pos = n + 1;
            while (lo <= hi) {
                int mid = (lo + hi) >> 1;
                if (calc(i, mid) <= calc(q[tt].p, mid)) pos = mid, hi = mid - 1;
                else lo = mid + 1;
            }
            q[tt].r = pos - 1;
            q[++tt] = {i, pos, n};
        }
    }
    if (dp[n] > LIMIT) {
        cout << "Too hard to arrange\n";
    } else {
        cout << (long long)(dp[n] + 0.5L) << '\n';
        vector<pair<int, int>> lines;
        for (int cur = n; cur > 0; cur = pre[cur]) {
            lines.push_back({pre[cur] + 1, cur});
        }
        reverse(lines.begin(), lines.end());
        for (auto [l, r] : lines) {
            for (int k = l; k <= r; ++k) {
                if (k > l) cout << ' ';
                cout << poem[k];
            }
            cout << '\n';
        }
    }
    cout << "--------------------\n";
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) solve_case();
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单组复杂度 O(n log n)，空间 O(n)；输出整数结果时加 0.5L 四舍五入转 long long，避免精确整数因浮点微小偏差被截断减 1。")])],
    [P("竞赛用法：凡看到高次幂 |S_i - S_j - C|^P 或无法展开为一次项的在线 1D/1D 分段 DP，直接用二分队列；注意防溢出选 long double，且每组末尾固定输出 20 个短横线。")],
    cover="覆盖：洛谷 P1912 / 二分队列在线 1D/1D",
    tags=["模型：在线1D/1D二分队列", "O(n log n)", "坑：long double防爆与方案还原"],
    think=[
        ("在 P1912 中，题目保证合法答案不超过 10¹⁸，为什么仍然不能用 long long 甚至普通 double 来计算 calc(j, i)？",
         "结论：因为虽然最终最优解可能 ≤ 10¹⁸，但二分队列比较过程中会出现把整首诗硬塞进一行的极端候选状态，中间值会直接爆掉 long long 和 double。理由：n ≤ 10⁵、单句长 30 时总长可达 3×10⁶，当 P = 10 时 (3×10⁶)¹⁰ ≈ 5.9×10⁶⁴，long long 早在 9×10¹⁸ 溢出成负数，而 double 只有 53 位有效数字，在 10¹⁸ 附近精度仅到百位会导致取整 WA；80 位扩展精度的 long double 指数可达 10⁴⁹³² 且有效位达 64 位，足以在 10¹⁸ 内精确到个位。常见错路：用 long long 算快速幂再和 10¹⁸ 取 min，导致大代价全部被截平而破坏决策单调性。"),
    ],
))

# ================================================================ 主题 3：二维四边形不等式（区间 DP 与分层 DP 压到 O(n²)）
SEC.append(INTRO(
    "二维四边形不等式：把 O(n³) 区间 DP 与 O(kn²) 分层 DP 压到 O(n²)",
    what=[P("在二维 DP 中，若代价函数 w(l, r) 同时满足<b>四边形不等式</b>与<b>区间包含单调性</b>（即对任意 a ≤ b ≤ c ≤ d 有 w(b, c) ≤ w(a, d)），则最优转移点具备双向夹逼性质：区间 DP f(l, r) = min<sub>l≤k&lt;r</sub>(f(l, k) + f(k+1, r)) + w(l, r) 满足 <b>p(l, r-1) ≤ p(l, r) ≤ p(l+1, r)</b>；分层 DP f(k, i) = min<sub>j&lt;i</sub>(f(k-1, j) + w(j+1, i)) 满足 <b>p(k-1, i) ≤ p(k, i) ≤ p(k, i+1)</b>。")],
    can=[L(["<b>区间 DP 压维</b>：按区间长度 len 从小到大转移时，p(l, r-1) 与 p(l+1, r) 均已在 len-1 层算好，总复杂度从 O(n³) 降至 O(n²)；",
            "<b>分层 DP 压维</b>：外层按段数 k 从小到大、内层按位置 i <b>从大到小倒序枚举</b>，即可同时读到上一层的 p(k-1, i) 与本层已算好的 p(k, i+1)，复杂度从 O(kn²) 降至 O(n²)，比 O(kn log n) 分治更快且免去递归。"])],
    frame=[C(r'''// 1) 区间 DP 四边形不等式骨架（按 len 递增）
for (int len = 2; len <= n; ++len)
    for (int l = 1; l + len - 1 <= n; ++l) {
        int r = l + len - 1;
        for (int k = p[l][r - 1]; k <= p[l + 1][r]; ++k)
            if (f[l][k] + f[k + 1][r] + w(l, r) < f[l][r])
                f[l][r] = f[l][k] + f[k + 1][r] + w(l, r), p[l][r] = k;
    }

// 2) 分层 DP 四边形不等式骨架（k 正序，i 必须倒序！）
for (int k = 1; k <= K; ++k) {
    p[k][n + 1] = n - 1;
    for (int i = n; i >= k; --i) {
        int L = p[k - 1][i], R = min(i - 1, p[k][i + 1]);
        for (int j = L; j <= R; ++j)
            if (f[k - 1][j] + w(j + 1, i) < f[k][i])
                f[k][i] = f[k - 1][j] + w(j + 1, i), p[k][i] = j;
    }
}''', "两类二维四边形不等式压维模板")],
    cover="覆盖：区间型与分层型四边形不等式 O(n²) 模板",
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（在线 DP 误套分治）：</b>把 f[i] 依赖同层 f[j] 的 1D/1D 转移写进分治函数 solve，导致计算 f[mid] 时左半边 f[j] 还没算完，直接 WA。",
    "<b>错 2（最大化与最小化不等号搞反）：</b>求最大时要求代价上凸（交叉 ≥ 包含），二分队列里判断新决策反超的条件也必须从 ≤ 改成 ≥，漏改一处即整题崩盘。",
    "<b>错 3（分层压维内层写正序）：</b>在分层四边形不等式 <code>p[k-1][i] ≤ p[k][i] ≤ p[k][i+1]</code> 中把 i 写成从 1 到 n 正序枚举，导致读到未赋值的 <code>p[k][i+1] = 0</code>，循环根本不执行。",
    "<b>错 4（平局决策不统一与浮点截断）：</b>打表和推导都假设最优值相等时统一取最左（或最右）决策点；另外如 P1912 的大指数代价若截断取 min(v, 1e18) 会把凸函数削成水平线，破坏单调性。",
]))

SEC.append(REPRO(
    "合上页面，分别默写「分治优化 solve(l, r, L, R)」「二分队列维护 (p, l, r)」「分层四边形不等式倒序循环」三份模板，各用 n = 30 的随机数据与 O(n²) 暴力 DP 对拍 1000 组。",
    "刻意把 P1912 中 <code>calc(i, n) >= calc(q[tt].p, n)</code> 的前置剪枝删掉，或在分层模板中把 i 改为正序，观察对拍报出的最小反例。",
))

M = MATH("数学补给：二维四边形不等式 O(n²) 裂项求和与复杂度对比", [
    P("对于区间 DP，固定区间长度 d = r - l，所有该长度区间的决策枚举次数之和为 ∑<sub>l=1</sub><sup>n-d</sup> (p(l+1, l+d) - p(l, l+d-1) + 1)。将相邻两项展开后会发生完美裂项相消，首尾相减不超过 p(n-d+1, n) - p(1, d) + (n - d) ≤ 2n。对 d = 1, 2, …, n-1 求和，总操作次数严格 ≤ 2n² = O(n²)。"),
    P("对于分层 DP，沿副对角线方向（固定差值 i - k）将 p(k, i+1) - p(k-1, i) + 1 累加，同样裂项相消为 O(n)，总共有 n + K 条斜线，因此总时间复杂度严格为 O(n(n + K)) = O(n²)。在空间上，分层 DP 只需保留当前层与上一层的 dp 与 p 数组，内存占用约 4 × 3000 × 8 B ≈ 0.1 MB（若预处理完整代价矩阵 w[n][n] 则占 3000² × 4 B ≈ 36 MB）。"),
])

CHECK = [
    "能分清分治优化、二分队列和二维四边形不等式各自的适用方程形式与复杂度。",
    "能独立写出四边形不等式推出决策单调性的反证法证明，并会用打表快速验题。",
    "能在不看模板的情况下默写 P3515 分治、P1912 二分队列以及分层 DP 倒序枚举框架。",
]

CH1 = CH(
    "[IOI 2000] 邮局 加强版", "P4767", "提高+/省选-", "https://www.luogu.com.cn/problem/P4767",
    [P("一条直线上有 V ≤ 3000 个村庄（坐标 a<sub>i</sub> ≤ 10⁴），需要在其中建 P ≤ 300 个邮局（P ≤ V），使每个村庄到最近邮局的距离之和最小。输出最小总距离和。")],
    sample="输入：\n10 5\n1 2 3 6 7 9 11 22 44 50\n\n输出：\n9",
    hint=["一个邮局负责一段连续村庄 [l, r] 时，建在哪里总距离最小？怎样在 O(V²) 内预处理出所有区间的最小代价 w(l, r)？",
          "设 f[k][i] 为前 i 个村庄建 k 个邮局的最小代价，验证 w(l, r) 是否满足四边形不等式，利用 p[k-1][i] ≤ p[k][i] ≤ p[k][i+1] 把 O(PV²) 压到 O(V²)。"],
    idea=["首先将村庄坐标升序排序。一段连续村庄 [l, r] 由单个邮局覆盖时，由中位数定理知邮局建在 a[(l+r)/2] 最优，递推式 w[l][r] = w[l][r-1] + a[r] - a[(l+r)/2] 可 O(V²) 预处理全部区间代价。",
          "w[l][r] 满足四边形不等式，故分层 DP f[k][i] = min(f[k-1][j] + w[j+1][i]) 的最优决策满足 p[k-1][i] ≤ p[k][i] ≤ p[k][i+1]。",
          "外层正序枚举 k = 1..P，内层倒序枚举 i = V..k（令边界 p[k][V+1] = V - 1），即可 O(V²) 求解。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXV = 3005;
const int MAXP = 305;
const int INF = 0x3f3f3f3f;

int V, P, a[MAXV];
int w[MAXV][MAXV], dp[MAXP][MAXV], opt[MAXP][MAXV];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> V >> P;
    for (int i = 1; i <= V; ++i) cin >> a[i];
    sort(a + 1, a + V + 1);
    for (int l = 1; l <= V; ++l) {
        w[l][l] = 0;
        for (int r = l + 1; r <= V; ++r) {
            w[l][r] = w[l][r - 1] + a[r] - a[(l + r) >> 1];
        }
    }
    memset(dp, 0x3f, sizeof(dp));
    dp[0][0] = 0;
    for (int k = 1; k <= P; ++k) {
        opt[k][V + 1] = V - 1;
        for (int i = V; i >= k; --i) {
            int L = opt[k - 1][i];
            int R = min(i - 1, opt[k][i + 1]);
            for (int j = L; j <= R; ++j) {
                int val = dp[k - 1][j] + w[j + 1][i];
                if (val < dp[k][i]) {
                    dp[k][i] = val;
                    opt[k][i] = j;
                }
            }
        }
    }
    cout << dp[P][V] << '\n';
    return 0;
}''',
    explain=[("w[l][r] = w[l][r-1] + a[r] - a[(l+r)>>1]", "向区间右端加入 a[r] 时，无论区间奇偶，新增总距离恒等于 a[r] 与新中位数的差。"),
             ("opt[k][V + 1] = V - 1; for (int i = V; i >= k; --i)", "倒序枚举 i 保证查询上界 opt[k][i + 1] 时该值已计算完成。")],
    pitfalls=["输入数据未保证村庄坐标有序，必须先 sort(a + 1, a + V + 1)。",
              "内层 i 必须倒序，且上界要与 i - 1 取 min，防止 j ≥ i 访问非法区间 w[j+1][i]。"],
)

CH2 = CH(
    "Yet Another Minimization Problem", "CF868F", "省选-", "https://www.luogu.com.cn/problem/CF868F",
    [P("给定长度 n ≤ 10⁵ 的正整数序列 a（1 ≤ a<sub>i</sub> ≤ n）和段数 k ≤ 20。把序列恰好划分为 k 个非空连续子段，一个子段的代价定义为段内满足 x &lt; y 且 a<sub>x</sub> = a<sub>y</sub> 的无序对数量。求最小总代价。")],
    sample="输入：\n7 3\n1 1 3 3 3 2 1\n\n输出：\n1",
    hint=["区间相同元素对数 w(l, r) 无法 O(1) 直接套公式算，但在相邻区间移动端点时能否 O(1) 增减维护？",
          "验证 w(l, r) 满足四边形不等式后，考虑把决策单调性分治与全局双指针 [curL, curR] 结合，估算整棵分治树上双指针的总移动次数。"],
    idea=["区间相等元素对数 w(l, r) = ∑ C(cnt[v], 2) 满足四边形不等式（扩大左右端同时加入相同元素产生的交叉增量非负），因此分层 DP dp[t][i] = min(dp[t-1][j] + w(j+1, i)) 具有决策单调性。",
          "虽然 w(j+1, i) 不能 O(1) 公式求值，但可维护全局莫队式双指针 [curL, curR] 与桶数组 cnt[]，支持端点单步 O(1) 扩缩更新 curCost。",
          "在分治函数 solve(l, r, L, R) 的每一层递归中，查询区间 [j+1, mid] 的左右端点均单调平滑移动，单层指针总移动步数为 O(n)，k 层总时间复杂度 O(kn log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const long long INF = (1LL << 60);

int n, K, a[MAXN], cnt[MAXN];
long long dp[MAXN], ndp[MAXN], curCost = 0;
int curL = 1, curR = 0;

inline void add_val(int x) {
    curCost += cnt[x];
    ++cnt[x];
}

inline void del_val(int x) {
    --cnt[x];
    curCost -= cnt[x];
}

void move_to(int L, int R) {
    while (curL > L) add_val(a[--curL]);
    while (curR < R) add_val(a[++curR]);
    while (curL < L) del_val(a[curL++]);
    while (curR > R) del_val(a[curR--]);
}

void solve(int l, int r, int L, int R) {
    if (l > r) return;
    int mid = (l + r) >> 1;
    int hi = min(R, mid - 1);
    int best = L;
    long long best_val = INF;
    for (int j = L; j <= hi; ++j) {
        move_to(j + 1, mid);
        long long v = dp[j] + curCost;
        if (v < best_val) {
            best_val = v;
            best = j;
        }
    }
    ndp[mid] = best_val;
    solve(l, mid - 1, L, best);
    solve(mid + 1, r, best, R);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> K;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = 1; i <= n; ++i) dp[i] = INF;
    dp[0] = 0;
    for (int t = 1; t <= K; ++t) {
        for (int i = 0; i <= n; ++i) ndp[i] = INF;
        solve(t, n, t - 1, n - 1);
        for (int i = 0; i <= n; ++i) dp[i] = ndp[i];
    }
    cout << dp[n] << '\n';
    return 0;
}''',
    explain=[("move_to 先扩后缩", "必须先执行扩张（--curL、++curR）再执行收缩（curL++、curR--），防止 curL > curR 时某元素计数减成负数。"),
             ("solve(t, n, t - 1, n - 1)", "第 t 段至少从下标 t 开始结束，上一层的合法断点 j 至少为 t - 1，避免出现空段。")],
    pitfalls=["区间代价可达 C(10⁵, 2) ≈ 5×10⁹，dp、ndp 与 curCost 必须全部使用 long long。",
              "莫队指针 move_to 若把收缩写在扩张前面，在区间跳到完全不交的位置时会把 cnt 减成负值，导致 curCost 错乱。"],
)

LESSONS = [LESSON(
    137, "DP 优化（五）：决策单调性与四边形不等式优化",
    "系统掌握四边形不等式判定、分治优化、在线 1D/1D 二分队列及二维区间/分层 O(n²) 压维，解决无法直接斜率优化的凸代价 DP。",
    85, ["决策单调性", "四边形不等式", "分治优化"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：四边形不等式优化", "《算法竞赛进阶指南》动态规划优化章节"],
)]
