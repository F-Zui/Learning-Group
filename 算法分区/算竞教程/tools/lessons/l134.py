# -*- coding: utf-8 -*-
"""第 134 节 · DP 优化（二）：矩阵快速幂加速递推与 DP"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("当动态规划的阶段数 <code>n</code> 高达 <code>10<sup>9</sup></code> 乃至 <code>10<sup>18</sup></code>，但每一阶段的状态个数 <code>k</code> 很小（通常 <code>k &le; 100</code>）且相邻阶段的线性转移规则完全固定时，线性递推 <code>O(nk)</code> 已无法在时限内完成。本节先掌握矩阵乘法封装与 <code>O(k<sup>3</sup> log n)</code> 矩阵快速幂，再系统拆解如何把高阶线性递推与图上定长路径 DP 翻译为转移矩阵。"))
SEC.append(Q("只要每一步转移是同构的线性变换，就可以把 n 步串行推进改写为转移矩阵的 n 次幂，借助结合律把 O(n) 压缩到 O(log n)。"))

# ================================================================ 主题 1：矩阵快速幂与运算封装
SEC.append(INTRO(
    "矩阵快速幂：利用结合律在 O(k^3 log n) 内求 A^n",
    what=[P("两个 <code>k &times; k</code> 矩阵相乘满足<b>结合律</b> <code>(AB)C = A(BC)</code>（但不满足交换律），且存在乘法单位元——主对角线为 <code>1</code>、其余为 <code>0</code> 的<b>单位矩阵 <code>I</code></b>。将指数 <code>n</code> 按二进制拆位，即可把 <code>A<sup>n</sup></code> 拆成不超过 <code>&lfloor;log<sub>2</sub> n&rfloor; + 1</code> 次矩阵乘法。")],
    can=[L([
        "<b>直接加速</b>：计算 <code>k &times; k</code> 矩阵的 <code>n</code> 次幂，时间 <code>O(k<sup>3</sup> log n)</code>，空间 <code>O(k<sup>2</sup>)</code>；",
        "<b>常见范围</b>：1 秒时限下 <code>k &le; 100</code>、<code>n &le; 10<sup>18</sup></code> 轻松通过（约 <code>100<sup>3</sup> &times; 60 / 2 &approx; 3 &times; 10<sup>7</sup></code> 次乘加）；",
        "<b>扩展半环</b>：除常规 <code>(+, &times;)</code> 外，把乘法改为 <code>(min, +)</code> 或 <code>(max, +)</code> 同样满足结合律，可加速定长最短路与最长路 DP。",
    ])],
    frame=[
        C(r'''// 矩阵快速幂最小通用封装
struct Mat {
    int n;
    vector<vector<long long>> a;
    Mat(int n = 0, bool ident = false) : n(n), a(n, vector<long long>(n, 0)) {
        if (ident) for (int i = 0; i < n; ++i) a[i][i] = 1;
    }
    Mat operator*(const Mat& o) const {
        Mat c(n);
        for (int i = 0; i < n; ++i)
            for (int k = 0; k < n; ++k) if (a[i][k]) {
                long long v = a[i][k];
                for (int j = 0; j < n; ++j)
                    c.a[i][j] = (c.a[i][j] + v * o.a[k][j]) % MOD;
            }
        return c;
    }
};
Mat qpow(Mat base, long long e) {
    Mat res(base.n, true);
    while (e > 0) {
        if (e & 1) res = res * base;
        base = base * base;
        e >>= 1;
    }
    return res;
}''', "基本框架：Mat 结构体 + 缓存友好乘法 + 快速幂"),
        T(["核心要素", "写法规范", "易错点"], [
            ["单位矩阵 <code>I</code>", "对角线 <code>a[i][i] = 1</code>，其余 <code>0</code>", "误初始化为全 1 或全 0 矩阵导致结果全错"],
            ["循环顺序", "<code>i &rarr; k &rarr; j</code> 并加 <code>if (a[i][k])</code>", "<code>i &rarr; j &rarr; k</code> 缓存不连续且无法剪枝零元"],
            ["指数类型", "<code>long long e</code>，特判 <code>e == 0</code> 返回 <code>I</code>", "<code>e &gt; 2<sup>31</sup> - 1</code> 时用 <code>int</code> 溢出"],
        ]),
        DIAG("flow", cap="矩阵快速幂 qpow(base, e) 的二进制拆分执行流程", items=[
            {"c": "Mat res(n, true);", "t": "初始化为单位矩阵 I（处理 e = 0）"},
            {"q": "e > 0 ?", "yes": "进入当前二进制位判定", "no": "返回 res"},
            {"q": "e & 1 为真（当前位是 1）？", "yes": "res = res * base", "no": "跳过累加"},
            {"c": "base = base * base; e >>= 1;", "t": "底数平方并右移指数，回到循环条件"},
        ]),
    ],
    cover="覆盖：矩阵快速幂原理、Mat 封装与流程图",
    think=[
        ("在矩阵快速幂中，为什么一定要把 res 初始化为单位矩阵 I，并且注意乘法左右顺序 res = res * base？",
         "结论：因为单位矩阵 I 是矩阵乘法的唯一恒等元，且矩阵乘法不满足交换律。理由：任何矩阵乘 I 都保持不变，当指数 e = 0 时循环不执行也恰好返回正确结果 A^0 = I；虽然同底数幂次 A^a 与 A^b 可交换，但在把初始向量乘上多个不同转移矩阵时，左乘和右乘含义完全相反，养成固定左乘列向量或右乘行向量的习惯可杜绝乘反。常见错路：初始化全 1 矩阵或混用行列向量方向。"),
    ],
))

SEC.append(DERIVE(
    "矩阵快速幂的复杂度与缓存优化推导",
    [P("问题：朴素连乘求 <code>A<sup>n</sup></code> 需要 <code>n - 1</code> 次矩阵乘法，复杂度 <code>O(nk<sup>3</sup>)</code>；即使改用快速幂，若在 <code>k = 100</code> 时使用朴素 <code>i-j-k</code> 顺序加每次取模，常数也可能相差数倍。")],
    [("① 二进制幂拆分与结合律保证正确性",
      [P("把指数写为二进制 <code>n = &sum; b<sub>p</sub> 2<sup>p</sup></code>（<code>b<sub>p</sub> &isin; {0, 1}</code>），由矩阵乘法结合律得 <code>A<sup>n</sup> = &prod;<sub>b<sub>p</sub>=1</sub> A<sup>2<sup>p</sup></sup></code>。其中 <code>A<sup>2<sup>p</sup></sup></code> 可由前一项自乘一次得到，总计最多做 <code>2 &lfloor;log<sub>2</sub> n&rfloor;</code> 次矩阵乘法，总复杂度严格 <code>O(k<sup>3</sup> log n)</code>。")],
      [P("验证：计算 <code>A<sup>13</sup></code>，<code>13 = (1101)<sub>2</sub> = 8 + 4 + 1</code>，仅需算 <code>A<sup>2</sup>, A<sup>4</sup>, A<sup>8</sup></code>（3 次平方）再乘入 <code>res</code>（3 次乘积），共 6 次乘法替代 12 次。")]),
     ("② i-k-j 顺序与零元剪枝降低常数",
      [P("C++ 二维数组按行优先存储，<code>i-k-j</code> 顺序下内层 <code>j</code> 循环对 <code>c.a[i][j]</code> 和 <code>o.a[k][j]</code> 均为连续内存访问，缓存命中率极高；同时先判 <code>if (!a[i][k]) continue;</code>，在图论稀疏转移矩阵中能跳过大量零行元，实际耗时常压缩至 1/3 以下。")],
      [P("验证：若 <code>k = 100</code> 且平均每行只有 10 个非零元素，加 <code>if (a[i][k])</code> 后内层循环实际执行次数从 <code>10<sup>6</sup></code> 降至 <code>10<sup>5</sup></code>。")])],
    [P("结论：<code>i-k-j</code> 顺序配合零元跳过与 <code>long long</code> 取模，是在 <code>k &le; 120</code> 时稳定通过矩阵快速幂题目的标准写法。"),
     DIAG("compare", cap="O(nk) 线性递推 vs O(k^3 log n) 矩阵快速幂适用边界",
          left=("线性递推：O(nk)", ["k 较大、n <= 10^7 时占优", "支持转移系数随步数 i 动态变化", "n = 10^9 以上直接超时"]),
          right=("矩阵快速幂：O(k^3 log n)", ["k <= 100、n 高达 10^18 时占优", "要求每步转移矩阵固定不变（或周期重复）", "多组询问还可预处理 A^(2^p) 把单次降到 O(k^2 log n)"]))],
    cover="覆盖：二进制拆分 / 缓存优化与方法选型",
    think=[
        ("矩阵元素都在 [0, 10^9 + 6] 范围内，如果把内层取模移到 j 循环外面做延迟取模，直接用 long long 累加会溢出吗？",
         "结论：会立刻溢出！理由：两数相乘最大接近 (10^9)^2 = 10^18，单次乘积尚在 signed long long 上限 9.22 × 10^18 内，但只要累加超过 9 项就会突破 9.22 × 10^18 发生有符号溢出。若想延迟取模，必须用 unsigned __int128 累加或在模数 <= 10^9 且 k <= 100 时改用 unsigned long long 每累计 16 次取一次模。常见错路：盲目照搬延迟取模导致大模数 WA。"),
    ],
))

SEC.append(WALK(
    "用法 · 矩阵快速幂模板：计算 A^k mod (10^9 + 7)",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3390" target="_blank" rel="noopener">洛谷 P3390 【模板】矩阵快速幂</a> <span class="badge diff">普及+/提高</span> —— 给定 <code>n &times; n</code> 矩阵 <code>A</code> 与非负整数 <code>k</code>，求 <code>A<sup>k</sup></code> 每个元素对 <code>10<sup>9</sup> + 7</code> 取模的结果（<code>1 &le; n &le; 100</code>，<code>0 &le; k &le; 10<sup>12</sup></code>）。')],
    [("① 缓存友好乘法与取模",
      [C(r'''Mat mul(const Mat& x, const Mat& y) {
    Mat z(x.n);
    for (int i = 0; i < x.n; ++i)
        for (int k = 0; k < x.n; ++k) if (x.a[i][k]) {
            long long v = x.a[i][k];
            for (int j = 0; j < x.n; ++j)
                z.a[i][j] = (z.a[i][j] + v * y.a[k][j]) % MOD;
        }
    return z;
}''', "核心乘法实现")],
      [P("读入矩阵元素后先取模，乘积用 <code>long long</code> 并在内层即时取模，兼顾安全性与缓存命中率。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

static constexpr long long MOD = 1000000007LL;

struct Mat {
    int n;
    vector<vector<long long>> a;
    Mat(int n = 0, bool ident = false) : n(n), a(n, vector<long long>(n, 0)) {
        if (ident) for (int i = 0; i < n; ++i) a[i][i] = 1;
    }
    Mat operator*(const Mat& o) const {
        Mat c(n);
        for (int i = 0; i < n; ++i)
            for (int k = 0; k < n; ++k) if (a[i][k]) {
                long long v = a[i][k];
                for (int j = 0; j < n; ++j)
                    c.a[i][j] = (c.a[i][j] + v * o.a[k][j]) % MOD;
            }
        return c;
    }
};

Mat qpow(Mat base, long long e) {
    Mat res(base.n, true);
    while (e > 0) {
        if (e & 1) res = res * base;
        base = base * base;
        e >>= 1;
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long k;
    if (!(cin >> n >> k)) return 0;
    Mat A(n);
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j) {
            cin >> A.a[i][j];
            A.a[i][j] %= MOD;
        }
    Mat ans = qpow(A, k);
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            if (j) cout << ' ';
            cout << ans.a[i][j];
        }
        cout << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("指数 <code>k = 0</code> 时循环不执行直接输出单位矩阵，读入时预先 <code>% MOD</code> 可防止初始值本身超过 <code>MOD</code> 引起 <code>k = 1</code> 时未取模的坑。")])],
    [P("竞赛用法：把 <code>Mat</code> 当作固定基础设施封装好；注意 <code>k</code> 必须开 <code>long long</code>，且输入元素在 <code>k = 1</code> 时若不先取模会直接原样输出导致 WA。")],
    cover="覆盖：矩阵快速幂模板 / 洛谷 P3390",
    tags=["模型：矩阵快速幂模板", "O(n^3 log k)", "坑：k=0 与输入未取模"],
))

# ================================================================ 主题 2：构造转移矩阵加速递推与 DP
SEC.append(INTRO(
    "构造转移矩阵：把递推式与图上定长路径写成 v_n = A^(n-t) v_t",
    what=[P("将某一阶段的所有 DP 状态打包为列向量 <code>v<sub>t</sub></code>（维度 <code>k</code>），把一步转移写为矩阵乘向量 <code>v<sub>t</sub> = A &middot; v<sub>t - 1</sub></code>：转移矩阵 <code>A</code> 的第 <code>r</code> 行第 <code>c</code> 列元素 <code>A[r][c]</code>，即表示「旧状态 <code>c</code> 对新状态 <code>r</code> 的贡献系数」。")],
    can=[L([
        "<b>高阶常系数递推</b>：如 <code>a<sub>n</sub> = c<sub>1</sub> a<sub>n-1</sub> + &hellip; + c<sub>k</sub> a<sub>n-k</sub></code>，维护最近 <code>k</code> 项构成列向量；",
        "<b>含常数项 / 多项式项递推</b>：如 <code>a<sub>n</sub> = 2 a<sub>n-1</sub> + 3</code> 或带前缀和 <code>S<sub>n</sub></code>，在状态向量里额外增补常数维 <code>1</code> 或前缀和维 <code>S<sub>n</sub></code>；",
        "<b>图上定长路径计数</b>：邻接矩阵 <code>G</code> 的 <code>t</code> 次幂中，<code>G<sup>t</sup>[u][v]</code> 恰好等于从 <code>u</code> 走 <code>t</code> 条边到 <code>v</code> 的路径条数。",
    ])],
    frame=[
        C(r'''// 构造转移矩阵三步法：
// 1. 选定状态列向量 v_x = [a_x, a_{x-1}, a_{x-2}]^T
// 2. 把新向量每一行写成旧向量的线性组合：
//      a_x     = 1*a_{x-1} + 0*a_{x-2} + 1*a_{x-3}
//      a_{x-1} = 1*a_{x-1} + 0*a_{x-2} + 0*a_{x-3}
//      a_{x-2} = 0*a_{x-1} + 1*a_{x-2} + 0*a_{x-3}
// 3. 把每行系数原样抄进 3x3 转移矩阵 A，求 A^(n-3) * v_3''', "基本框架：转移矩阵构造三步法"),
        DIAG("matrix", cap="递推 a_x = a_{x-1} + a_{x-3} 对应的 3×3 转移矩阵 A（行 = 新状态，列 = 旧状态）",
             head_row=["a_{x-1}", "a_{x-2}", "a_{x-3}"],
             head_col=["a_x", "a_{x-1}", "a_{x-2}"],
             rows=[["1", "0", "1"], ["1", "0", "0"], ["0", "1", "0"]],
             hl=[(0, 0), (0, 2)],
             note="第 0 行两个高亮 1 分别表示 a_x 累加旧状态 a_{x-1} 与 a_{x-3}；下两行负责把历史项整体下移一位"),
    ],
    cover="覆盖：转移矩阵构造三步法与常见加维套路",
    think=[
        ("如果递推式带有常数项或线性项，例如 a_n = 2 a_{n-1} + n + 3，还能用矩阵快速幂优化吗？",
         "结论：完全可以，只需在状态向量中增加辅助维。理由：把 n 视作每步加 1 的状态，构造 3 维列向量 v_n = [a_n, n + 1, 1]^T，那么 a_{n+1} = 2 a_n + 1*(n+1) + 3*1、(n+2) = 1*(n+1) + 1*1、1 = 1*1，全部都是常系数线性组合，写成 3 × 3 矩阵即可 O(log n) 求解。常见错路：以为出现非齐次项或变量 n 就不能矩阵加速。"),
    ],
))

SEC.append(DERIVE(
    "三阶递推的矩阵化与幂次对齐推导",
    [P("问题：数列满足 <code>a<sub>1</sub> = a<sub>2</sub> = a<sub>3</sub> = 1</code>，<code>a<sub>x</sub> = a<sub>x - 1</sub> + a<sub>x - 3</sub></code>（<code>x &ge; 4</code>），有 <code>T &le; 100</code> 组询问，每次求 <code>a<sub>n</sub> mod (10<sup>9</sup> + 7)</code>（<code>n &le; 2 &times; 10<sup>9</sup></code>）。")],
    [("① 确定初始向量与转移矩阵",
      [P("取列向量 <code>v<sub>x</sub> = (a<sub>x</sub>, a<sub>x - 1</sub>, a<sub>x - 2</sub>)<sup>T</sup></code>，初始向量 <code>v<sub>3</sub> = (a<sub>3</sub>, a<sub>2</sub>, a<sub>1</sub>)<sup>T</sup> = (1, 1, 1)<sup>T</sup></code>。根据一步递推关系得到 <code>3 &times; 3</code> 转移矩阵 <code>A = [[1, 0, 1], [1, 0, 0], [0, 1, 0]]</code>，于是对任意 <code>n &ge; 3</code> 有 <code>v<sub>n</sub> = A<sup>n - 3</sup> v<sub>3</sub></code>。")],
      [P("验证：手算 <code>n = 4</code>：<code>A<sup>1</sup> v<sub>3</sub> = (1+0+1, 1, 1)<sup>T</sup> = (2, 1, 1)<sup>T</sup></code>，得 <code>a<sub>4</sub> = 2</code>；<code>n = 5</code>：<code>A v<sub>4</sub> = (2+0+1, 2, 1)<sup>T</sup> = (3, 2, 1)<sup>T</sup></code>，得 <code>a<sub>5</sub> = 3</code>；<code>n = 6</code> 得 <code>a<sub>6</sub> = 4</code>，与原递推逐项吻合。")]),
     ("② 幂次对齐与边界特判",
      [P("当 <code>n &le; 3</code> 时，指数 <code>n - 3 &le; 0</code>，直接输出 <code>1</code>；当 <code>n &gt; 3</code> 时，计算 <code>M = A<sup>n - 3</sup></code>，因为 <code>v<sub>3</sub></code> 全为 <code>1</code>，答案 <code>a<sub>n</sub></code> 就是 <code>M</code> 第 0 行三个元素之和 <code>(M[0][0] + M[0][1] + M[0][2]) % MOD</code>。")],
      [P("验证：当 <code>n = 4</code> 时 <code>M = A<sup>1</sup></code>，第 0 行和为 <code>1 + 0 + 1 = 2 = a<sub>4</sub></code>，无需再多做一次向量乘法。")])],
    [P("结论：单组询问复杂度 <code>O(3<sup>3</sup> log n)</code>，100 组询问总运算量不到 <code>10<sup>5</sup></code>，轻松通过。")],
    cover="覆盖：三阶递推矩阵构造与指数对齐",
))

SEC.append(WALK(
    "矩阵加速递推落地：数列第 n 项快速求解",
    [P('例题 · 【模板】矩阵加速（数列）· <a href="https://www.luogu.com.cn/problem/P1939" target="_blank" rel="noopener">洛谷 P1939</a> <span class="badge diff">普及+/提高</span> —— 已知 <code>a<sub>1</sub> = a<sub>2</sub> = a<sub>3</sub> = 1</code>，<code>a<sub>x</sub> = a<sub>x - 1</sub> + a<sub>x - 3</sub></code>（<code>x &ge; 4</code>），多组询问（<code>T &le; 100</code>）求 <code>a<sub>n</sub> mod (10<sup>9</sup> + 7)</code>（<code>1 &le; n &le; 2 &times; 10<sup>9</sup></code>）。')],
    [("① 构造 3×3 转移矩阵与特判边界",
      [C(r'''Mat base;
base.a[0][0] = 1; base.a[0][2] = 1;
base.a[1][0] = 1;
base.a[2][1] = 1;
if (n <= 3) { cout << 1 << '\n'; continue; }
Mat M = qpow(base, n - 3);
long long ans = (M.a[0][0] + M.a[0][1] + M.a[0][2]) % MOD;''', "核心构造与答案提取")],
      [P("固定大小 <code>3 &times; 3</code> 用原生静态数组代替 <code>vector</code>，零堆内存分配，速度更快；<code>n &le; 3</code> 必须先特判以免传入负指数。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

static constexpr long long MOD = 1000000007LL;

struct Mat {
    long long a[3][3]{};
    static Mat ident() {
        Mat I;
        for (int i = 0; i < 3; ++i) I.a[i][i] = 1;
        return I;
    }
    Mat operator*(const Mat& o) const {
        Mat c;
        for (int i = 0; i < 3; ++i)
            for (int k = 0; k < 3; ++k) if (a[i][k])
                for (int j = 0; j < 3; ++j)
                    c.a[i][j] = (c.a[i][j] + a[i][k] * o.a[k][j]) % MOD;
        return c;
    }
};

Mat qpow(Mat b, long long e) {
    Mat r = Mat::ident();
    while (e > 0) {
        if (e & 1) r = r * b;
        b = b * b;
        e >>= 1;
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    Mat base;
    base.a[0][0] = 1; base.a[0][2] = 1;
    base.a[1][0] = 1;
    base.a[2][1] = 1;
    while (T--) {
        long long n;
        cin >> n;
        if (n <= 3) {
            cout << 1 << '\n';
            continue;
        }
        Mat M = qpow(base, n - 3);
        long long ans = (M.a[0][0] + M.a[0][1] + M.a[0][2]) % MOD;
        cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单次查询 <code>O(27 log n)</code>，<code>T = 100</code> 时总耗时不足 2 毫秒。")])],
    [P("竞赛用法：遇到 <code>n &le; 10<sup>18</sup></code> 且状态维数 <code>k &le; 100</code> 的常系数递推或定长图路径计数，按「列状态向量 &rarr; 写转移方程 &rarr; 填系数矩阵 &rarr; 用最小非平凡项验指数」四步稳拿满分。")],
    cover="覆盖：洛谷 P1939 / 矩阵加速递推落地",
    tags=["模型：线性递推矩阵加速", "O(k^3 log n)", "坑：指数差 1"],
    think=[
        ("写完矩阵快速幂代码后，如何用 10 秒钟快速排查「指数差 1（比如写了 n - 2 或 n - 4）」或「矩阵转置写反」的 Bug？",
         "结论：代入最小的非平凡项手算对照即可当场抓出错误。理由：若递推边界是 n <= 3，立刻令 n = 4 与 n = 5（最好选一项使初始向量各分量互不相等的递推，如 a_1 = 1, a_2 = 2, a_3 = 5），分别手算 A^1 v_3 和 A^2 v_3；指数差 1 会立刻在 n = 4 暴露，行列写反会在非对称转移的 n = 5 暴露。常见错路：只测对称初值 (1, 1, 1) 的 n = 4 而漏掉矩阵转置错误。"),
    ],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（指数偏移差 1）：</b>初始向量是 <code>v<sub>3</sub></code> 却算了 <code>A<sup>n</sup></code> 或 <code>A<sup>n - 1</sup></code>，或者未特判 <code>n &le; 3</code> 把负数传给 <code>qpow</code>。",
    "<b>错 2（左右乘方向与行列含义搞反）：</b>按列向量 <code>v<sub>new</sub> = A v<sub>old</sub></code> 推导时，第 <code>r</code> 行第 <code>c</code> 列是「旧 <code>c</code> 到新 <code>r</code>」；若按行向量 <code>v<sub>new</sub> = v<sub>old</sub> A</code> 则恰好转置，两者混用必 WA。",
    "<b>错 3（多组查询重复做矩阵乘矩阵导致 TLE）：</b>当询问数 <code>Q &le; 10<sup>4</sup></code>、矩阵阶数 <code>k = 100</code> 时，每次都算 <code>A<sup>n</sup></code> 会超时，必须预处理 <code>P[p] = A<sup>2<sup>p</sup></sup></code>，每次查询只做<b>向量乘矩阵</b>把复杂度从 <code>O(Q k<sup>3</sup> log n)</code> 压到 <code>O(k<sup>3</sup> log n + Q k<sup>2</sup> log n)</code>。",
    "<b>错 4（图论建矩阵忽略重边与自环）：</b>邻接矩阵建边写 <code>G[u][v] = 1</code> 会丢掉重边，正确写法应为 <code>G[u][v] += 1</code>。",
]))

SEC.append(REPRO(
    "脱离模板默写定长 Mat 结构体与 qpow，并把斐波那契前缀和 S_n = F_1 + ... + F_n 写成 3×3 转移矩阵，用暴力前 20 项核对无误。",
    "实现预处理 2^p 次幂 + 向量乘矩阵的版本，对比 Q = 5000, k = 60 时与直接快速幂的运行时间差异。",
))

M = MATH("数学补给：半环结合律与多查询向量乘优化", [
    P("矩阵快速幂成立的唯一代数前提是运算 <code>(&oplus;, &otimes;)</code> 构成<b>半环</b>：<code>&oplus;</code> 满足交换律与结合律，<code>&otimes;</code> 满足结合律且对 <code>&oplus;</code> 满足分配律。常规计数使用 <code>(+, &times;)</code>，图上定长最短路使用 <code>(min, +)</code>（此时乘法单位矩阵对角线为 <code>0</code>、非对角线为 <code>+&infin;</code>），可达性传递闭包使用 <code>(OR, AND)</code>。"),
    P("多查询加速估算：若 <code>k = 100</code>、<code>n &le; 10<sup>9</sup></code>（<code>log<sub>2</sub> n &approx; 30</code>）、查询 <code>Q = 1000</code> 次，直接跑 <code>Q</code> 次快速幂需 <code>1000 &times; 30 &times; 100<sup>3</sup> = 3 &times; 10<sup>10</sup></code> 次运算（必 TLE）；而预处理 <code>A<sup>2<sup>0</sup></sup>..A<sup>2<sup>29</sup></sup></code> 仅需 <code>30 &times; 100<sup>3</sup> = 3 &times; 10<sup>7</sup></code>，随后每次查询做 30 次 <code>1 &times; k</code> 向量乘 <code>k &times; k</code> 矩阵仅需 <code>30 &times; 100<sup>2</sup> = 3 &times; 10<sup>5</sup></code>，总计 <code>3.3 &times; 10<sup>8</sup></code> 即可轻松过关。"),
])

CHECK = [
    "能手写缓存友好的 i-k-j 矩阵乘法与快速幂，并准确处理 e = 0、k = 1 读入取模等边界。",
    "能把任意常系数递推、带常数/前缀和递推、以及图上定长路径计数在 2 分钟内准确翻译为转移矩阵。",
    "知道何时用「以边为点」消除不能立刻折返限制、何时用「拆点」消除 1..9 小边权限制。",
]

CH1 = CH(
    "[SDOI2009] HH 去散步", "P2151", "提高+/省选-", "https://www.luogu.com.cn/problem/P2151",
    [P("给定 <code>N</code> 个路口（编号 <code>0..N - 1</code>）、<code>M</code> 条无向边，求从起点 <code>A</code> 出发走恰好 <code>t</code> 条边到达终点 <code>B</code>，且<b>不能立刻沿刚走过的那条无向边原路折返</b>的路径总数，模 <code>45989</code>（<code>N &le; 50</code>，<code>M &le; 60</code>，<code>t &le; 2<sup>30</sup></code>）。")],
    sample="输入：\n4 4 2 0 3\n0 1\n0 2\n1 3\n2 3\n\n输出：\n2",
    hint=[
        "如果状态只记当前所在点 u，无法判断上一条走的是哪条边，也就没法禁止立刻原路返回。",
        "无向边数 M 只有 60，把每条无向边拆成两条有向边（编号 2e 与 2e + 1，互为反边），把『刚走完的有向边』作为 DP 状态！",
    ],
    idea=[
        "<b>边转点建模</b>：将 M 条无向边拆成 2M 条有向边（编号 0..2M - 1），其中第 i 条有向边与 i ^ 1 互为同一无向边的正反两个方向，总状态数 K = 2M <= 120。",
        "<b>构造转移矩阵</b>：若边 e1 = (u1 -> v1) 与边 e2 = (u2 -> v2) 满足 v1 == u2 且 e2 != (e1 ^ 1)，则在转移矩阵中令 G[e1][e2] = 1（重边拆出的不同编号边互不冲突，允许走平行边）。",
        "<b>初始与收尾</b>：若 t = 0，特判 A == B 输出 1 否则 0；若 t >= 1，构造初始行向量 vec，令所有起点为 A 的有向边 e 处 vec[e] = 1，右乘 G^(t - 1) 后，把所有终点为 B 的有向边对应分量累加取模即可。时间 O((2M)^3 log t)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

static constexpr int MOD = 45989;

struct Mat {
    int n;
    vector<vector<int>> a;
    Mat(int n = 0, bool ident = false) : n(n), a(n, vector<int>(n, 0)) {
        if (ident) for (int i = 0; i < n; ++i) a[i][i] = 1;
    }
    Mat operator*(const Mat& o) const {
        Mat c(n);
        for (int i = 0; i < n; ++i)
            for (int k = 0; k < n; ++k) if (a[i][k]) {
                int v = a[i][k];
                for (int j = 0; j < n; ++j)
                    c.a[i][j] = (c.a[i][j] + v * o.a[k][j]) % MOD;
            }
        return c;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, A, B;
    long long t;
    if (!(cin >> n >> m >> t >> A >> B)) return 0;
    if (t == 0) {
        cout << (A == B ? 1 : 0) << '\n';
        return 0;
    }
    int K = 2 * m;
    vector<int> from(K), to(K);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        from[2 * i] = u;     to[2 * i] = v;
        from[2 * i + 1] = v; to[2 * i + 1] = u;
    }
    Mat G(K);
    for (int i = 0; i < K; ++i)
        for (int j = 0; j < K; ++j)
            if (to[i] == from[j] && j != (i ^ 1))
                G.a[i][j] = 1;

    vector<int> vec(K, 0);
    for (int i = 0; i < K; ++i)
        if (from[i] == A) vec[i] = 1;

    long long e = t - 1;
    while (e > 0) {
        if (e & 1) {
            vector<int> nxt(K, 0);
            for (int i = 0; i < K; ++i) if (vec[i])
                for (int j = 0; j < K; ++j)
                    nxt[j] = (nxt[j] + vec[i] * G.a[i][j]) % MOD;
            vec.swap(nxt);
        }
        G = G * G;
        e >>= 1;
    }
    int ans = 0;
    for (int i = 0; i < K; ++i)
        if (to[i] == B) ans = (ans + vec[i]) % MOD;
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("j != (i ^ 1)", "成对存储无向边的两个方向 2*i 与 2*i + 1，异或 1 即得同一条路的反方向，且不影响两点间的另一条重边。"),
        ("long long e = t - 1; 向量右乘 G", "第一步已经由初始向量 vec 选出起点为 A 的第一条边，因此只需再走 t - 1 步；用向量乘矩阵省去一次大矩阵累加。"),
    ],
    pitfalls=[
        "忘记题目路口编号是 0-indexed（0..N - 1），错误当成 1..N 读入。",
        "用『不能回到 u1』代替『不能走反边 i ^ 1』，导致两点间存在重边时错误禁止了走另一条平行边返回。",
    ],
)

CH2 = CH(
    "[SCOI2009] 迷路", "P4159", "提高+/省选-", "https://www.luogu.com.cn/problem/P4159",
    [P("给定 <code>N</code> 个点的有向图（<code>N &times; N</code> 数字字符矩阵，<code>0</code> 表示无边，<code>1..9</code> 表示边权），求从 <code>1</code> 号点出发恰好在时刻 <code>T</code> 到达 <code>N</code> 号点的路径总数，模 <code>2009</code>（<code>2 &le; N &le; 10</code>，<code>1 &le; T &le; 10<sup>9</sup></code>）。")],
    sample="输入：\n2 2\n11\n00\n\n输出：\n1",
    hint=[
        "矩阵乘法一次只能推进 1 个单位时间，而边权最大只有 9，点数 N 只有 10。",
        "把每个点 u 拆成 9 个时间层节点 (u, 0)..(u, 8)，用一条长度为 8 的单向延迟链把边权 w 拆成 w 条权值为 1 的边！",
    ],
    idea=[
        "<b>拆点化边权为 1</b>：为每个原图节点 u（0 <= u < N）建立 9 个节点 (u, 0)..(u, 8)，编号为 u * 9 + d，总点数 S = 9N <= 90。",
        "<b>连延迟链与原边</b>：对每个 u 连单向边 (u, d) -> (u, d - 1)（1 <= d <= 8），表示等待 1 时刻向实点 (u, 0) 靠近一格；若原图有边 u -> v 权值 w in [1, 9]，则连边 (u, 0) -> (v, w - 1)，于是从 (u, 0) 走到 (v, 0) 恰好耗费 1 + (w - 1) = w 时刻。",
        "<b>矩阵快速幂求答</b>：构造 S × S 邻接矩阵 G，计算 G^T，答案即为 G^T[(0, 0)][(N - 1, 0)] mod 2009。时间 O((9N)^3 log T)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

static constexpr int MOD = 2009;

struct Mat {
    int n;
    vector<vector<int>> a;
    Mat(int n = 0, bool ident = false) : n(n), a(n, vector<int>(n, 0)) {
        if (ident) for (int i = 0; i < n; ++i) a[i][i] = 1;
    }
    Mat operator*(const Mat& o) const {
        Mat c(n);
        for (int i = 0; i < n; ++i)
            for (int k = 0; k < n; ++k) if (a[i][k]) {
                int v = a[i][k];
                for (int j = 0; j < n; ++j)
                    c.a[i][j] = (c.a[i][j] + v * o.a[k][j]) % MOD;
            }
        return c;
    }
};

Mat qpow(Mat b, long long e) {
    Mat r(b.n, true);
    while (e > 0) {
        if (e & 1) r = r * b;
        b = b * b;
        e >>= 1;
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long T;
    if (!(cin >> n >> T)) return 0;
    int S = 9 * n;
    auto id = [](int u, int d) { return u * 9 + d; };
    Mat G(S);
    for (int u = 0; u < n; ++u) {
        for (int d = 1; d < 9; ++d)
            G.a[id(u, d)][id(u, d - 1)] = 1;
        string s;
        cin >> s;
        for (int v = 0; v < n; ++v) {
            int w = s[v] - '0';
            if (w > 0) G.a[id(u, 0)][id(v, w - 1)] = 1;
        }
    }
    Mat ans = qpow(G, T);
    cout << ans.a[id(0, 0)][id(n - 1, 0)] << '\n';
    return 0;
}''',
    explain=[
        ("G.a[id(u, d)][id(u, d - 1)] = 1", "在每个点内部建倒计时链，共享入边延迟节点，总点数仅 9N 而非给每条边单独拆点。"),
        ("G.a[id(u, 0)][id(v, w - 1)] = 1", "走这条边耗时 1，随后沿链走 w - 1 步到达 (v, 0)，总耗时恰好等于原边权 w。"),
    ],
    pitfalls=[
        "给每条边单独拆中间点而非按点拆 9 层，导致总点数膨胀到 9N^2 = 900 直接 TLE。",
        "延迟链方向建反（连成 d - 1 -> d），导致无法从 (v, w - 1) 走到实点 (v, 0)。",
    ],
)

LESSONS = [LESSON(
    134, "DP 优化（二）：矩阵快速幂加速递推与 DP",
    "掌握矩阵快速幂的封装与常数优化，学会把高阶线性递推、边转点限制路径与小边权拆点图 DP 统一化为转移矩阵快速求解。",
    75, ["矩阵快速幂", "线性递推", "转移矩阵"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 矩阵加速递推", "《算法竞赛进阶指南》0x34 矩阵乘法"],
)]
