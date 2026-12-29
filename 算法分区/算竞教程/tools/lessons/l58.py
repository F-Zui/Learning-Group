# -*- coding: utf-8 -*-
"""第 58 节 · 多项式进阶与线性规划（多项式求逆 / ln·exp 与单纯形法）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("本节覆盖代数与最优化的两大省选核心专题：第一部分以 NTT 为底座，借助<b>倍增牛顿迭代</b>构建<b>多项式求逆、多项式 ln 与多项式 exp</b> 三大基础算子，将生成函数的分式与超越运算全部压到 O(n log n)；第二部分讲解<b>线性规划标准型、强对偶定理与单纯形法（Simplex）</b>，展示如何用转轴消元求解大规模线性不等式最优化问题，并与网络流建模相互印证。"))
SEC.append(Q("多项式进阶靠「倍增把模 x^{n/2} 的解平方拉到模 x^n」维持 O(n log n)；线性规划靠「强对偶化负右端项为非负 + 稀疏转轴沿顶点爬坡」直达全局最优。"))

# ================================================================ 主题 1：多项式求逆与牛顿迭代
SEC.append(INTRO(
    "多项式求逆与牛顿迭代：多项式全家桶的统一底座",
    what=[
        P("在形式幂级数环 F<sub>p</sub>[[x]] / (x<sup>n</sup>) 中，给定多项式 A(x)，若存在 B(x) 使得 A(x) · B(x) &equiv; 1 (mod x<sup>n</sup>)，则称 B(x) 为 A(x) 模 x<sup>n</sup> 的<b>乘法逆元</b>。多项式存在逆元的充要条件是常数项 a<sub>0</sub> &ne; 0。"),
        P("更一般地，若目标多项式 F(x) 满足形式方程 G(F(x)) &equiv; 0 (mod x<sup>n</sup>)，已知模 x<sup>&lceil;n/2&rceil;</sup> 的解 F<sub>0</sub>(x)，将其在 F<sub>0</sub> 处泰勒展开即得<b>多项式牛顿迭代</b>：F(x) &equiv; F<sub>0</sub>(x) - G(F<sub>0</sub>(x)) / G'(F<sub>0</sub>(x)) (mod x<sup>n</sup>)，单步精度直接翻倍。"),
    ],
    can=[L([
        "<b>多项式乘法逆</b>：在 O(n log n) 时间、O(n) 空间内求出 A(x)<sup>-1</sup> mod x<sup>n</sup>；",
        "<b>解锁整套多项式运算</b>：多项式带余除法、ln、exp、开根、快速幂与常系数线性递推全部直接依赖求逆与牛顿迭代。",
    ])],
    frame=[
        DIAG("steps", cap="多项式全家桶 O(n log n) 算子依赖链",
             items=["NTT 卷积", "倍增求逆 B = B0(2 - AB0)", "求导 + 求逆 + 积分 → ln A", "牛顿迭代 B = B0(1 - ln B0 + A) → exp A"]),
        T(["多项式算子", "核心递推 / 构造公式", "常数项前提", "时间复杂度"], [
            ["求逆 A<sup>-1</sup>", "B &equiv; B<sub>0</sub>(2 - A · B<sub>0</sub>) (mod x<sup>n</sup>)", "a<sub>0</sub> &ne; 0", "O(n log n)"],
            ["对数 ln A", "ln A = &int; (A' · A<sup>-1</sup>) dx (mod x<sup>n</sup>)", "a<sub>0</sub> = 1", "O(n log n)"],
            ["指数 exp A", "B &equiv; B<sub>0</sub>(1 - ln B<sub>0</sub> + A) (mod x<sup>n</sup>)", "a<sub>0</sub> = 0", "O(n log n)"],
            ["开根 &radic;A", "B &equiv; (B<sub>0</sub> + A · B<sub>0</sub><sup>-1</sup>) · 2<sup>-1</sup> (mod x<sup>n</sup>)", "a<sub>0</sub> 是二次剩余", "O(n log n)"],
        ]),
        C(r'''using Poly = vector<int>;
Poly poly_inv(const Poly& a, int n); // 求 a(x)^(-1) mod x^n，要求 a[0] != 0''', "多项式求逆标准接口"),
    ],
    cover="覆盖：多项式求逆 / 牛顿迭代 / 依赖链",
    think=[
        ("为什么多项式求逆要求常数项 a_0 != 0？如果 A(x) = x + x^2（常数项为 0），在模 x^n 意义下能找到逆元吗？",
         "结论：绝对找不到，a_0 != 0 是存在模 x^n 逆元的充要条件。理由：任意两个多项式相乘，结果的常数项必等于两者常数项之积 [x^0](AB) = a_0 * b_0。若 a_0 = 0，无论 B(x) 取什么，a_0 * b_0 恒为 0，永远不可能等于 1 (mod p)。常见错路：遇到需要算 A(x) / C(x) 且 C(x) 常数项为 0 时直接调 poly_inv(C) 导致 0 的逆元变成 0 全盘 WA；正确做法是先提取 A(x) 与 C(x) 的最低公共 x^k 因子约分，再对常数项非零的新分母求逆。"),
    ],
))

SEC.append(DERIVE(
    "多项式求逆推导：倍增平方公式与 O(n log n) 主定理",
    [P("问题：逐项递推 b<sub>k</sub> = -a<sub>0</sub><sup>-1</sup> &Sigma;<sub>i=1..k</sub> a<sub>i</sub>b<sub>k-i</sub> 需要 O(n<sup>2</sup>) 时间。如何借助 NTT 倍增出模 x<sup>n</sup> 的逆元，并保证总复杂度不是 O(n log<sup>2</sup> n)？")],
    [("① 差值平方推导出倍增公式",
      [P("设已求出 B<sub>0</sub>(x) 满足 A · B<sub>0</sub> &equiv; 1 (mod x<sup>m</sup>)，其中 m = &lceil;n / 2&rceil;；真实逆元 B(x) 满足 A · B &equiv; 1 (mod x<sup>n</sup>)，自然也在模 x<sup>m</sup> 下成立。两式相减得 A(B - B<sub>0</sub>) &equiv; 0 (mod x<sup>m</sup>)，因 a<sub>0</sub> &ne; 0 可消去 A，得 B - B<sub>0</sub> &equiv; 0 (mod x<sup>m</sup>)。"),
       P("将同余式两边平方：由于 B - B<sub>0</sub> 的前 m 项全为 0，其平方的前 2m &ge; n 项必全为 0，即 B<sup>2</sup> - 2BB<sub>0</sub> + B<sub>0</sub><sup>2</sup> &equiv; 0 (mod x<sup>n</sup>)。两边同乘 A 并代入 AB &equiv; 1 (mod x<sup>n</sup>)，立得："),
       P("<b>B(x) &equiv; B<sub>0</sub>(x) · (2 - A(x) · B<sub>0</sub>(x)) (mod x<sup>n</sup>)</b>。")],
      [P("验证（A(x) = 1 - x）：初始 m = 1，B<sub>0</sub> = 1；m = 2 时 B<sub>1</sub> = 1·(2 - (1-x)·1) = 1 + x；m = 4 时 B<sub>2</sub> = (1+x)(2 - (1-x)(1+x)) = (1+x)(1+x<sup>2</sup>) = 1 + x + x<sup>2</sup> + x<sup>3</sup>，与 1/(1-x) = &Sigma; x<sup>k</sup> 完全吻合。")]),
     ("② 等比收敛总复杂度与 NTT 长度控制",
      [P("迭代时令长度 len 从 1 每次翻倍：len = 2, 4, 8, … 直到覆盖 n。第 k 轮耗时 O(len · log len)，总复杂度 T(n) = &Sigma;<sub>2^k &le; 2n</sub> O(2<sup>k</sup> · k) = O(n log n)（等比级数之和由最大项主导，不会多出一个 log）。"),
       P("进一步优化：将 A 截断到 len 项、B<sub>0</sub> 长度 len/2，开长度 <code>lim = 2 * len</code> 的 NTT 数组，只需做 2 次正 NTT（A 和 B<sub>0</sub>），在点值上直接算 <code>B[i] = B0[i] * (2 - A[i]*B0[i]) % MOD</code>，再做 1 次逆 NTT 截断到 len 项即可。")],
      [P("验证（为何 lim = 2 * len 不混叠）：A(len - 1 次) 与 B<sub>0</sub>(len/2 - 1 次) 的乘积 B<sub>0</sub>(2 - A B<sub>0</sub>) 最高次数为 (len - 1) + 2(len/2 - 1) = 2·len - 3 &lt; 2·len，点值数量恰好严格覆盖乘积次数，不会发生循环卷积高位折叠。")])],
    [P("结论：倍增公式 B &equiv; B<sub>0</sub>(2 - A B<sub>0</sub>) 每轮精度翻倍、仅需 3 次长度为 2·len 的 NTT，总时间严格 O(n log n)。")],
    cover="覆盖：差值平方倍增 / 等比复杂度 / lim=2*len 边界",
    think=[
        ("在倍增求逆的每一轮中，如果把 B_0 的长度设为 len（不把高位清空），直接开 lim = 2 * len 算 B_0(2 - A B_0) 会发生什么？",
         "结论：会发生循环卷积高位溢出混叠，导致结果完全错误（WA）。理由：如果 B_0 在 [len/2, len - 1] 区间内含有非零残留项，则 A * B_0^2 的最高次数会高达 3 * len - 3，超过 NTT 长度 lim = 2 * len，超出的 [2*len, 3*len - 3] 次项会以 mod (x^{2*len} - 1) 的方式折叠回低位 [0, len - 3]，直接污染本轮要提取的前 len 项！常见错路：复用全局临时数组时忘记清空高位或忘记截断 B_0 的有效长度。"),
    ],
))

SEC.append(WALK(
    "多项式求逆落地：倍增迭代模板",
    [P('例题 · 【模板】多项式乘法逆 · <a href="https://www.luogu.com.cn/problem/P4238" target="_blank" rel="noopener">洛谷 P4238</a> <span class="badge diff">省选/NOI-</span> —— 给定 n - 1 次多项式 A(x)（n &le; 10<sup>5</sup>，系数在 [0, 998244353) 且 a<sub>0</sub> &ne; 0），求模 x<sup>n</sup> 意义下的乘法逆元 B(x)。')],
    [("① 倍增迭代求逆核心实现",
      [C(r'''Poly poly_inv(const Poly& a, int n) {
    Poly b(1, (int)qpow(a[0], MOD - 2));
    for (int len = 2; len < (n << 1); len <<= 1) {
        int lim = len << 1;
        Poly f(lim, 0), g(lim, 0);
        int up = min((int)a.size(), len);
        for (int i = 0; i < up; ++i) f[i] = a[i];
        for (int i = 0; i < (int)b.size(); ++i) g[i] = b[i];
        auto rev = make_rev(lim);
        ntt(f, lim, 1, rev);
        ntt(g, lim, 1, rev);
        for (int i = 0; i < lim; ++i) {
            long long t = (2 - 1LL * f[i] * g[i] % MOD + MOD) % MOD;
            g[i] = (int)(1LL * g[i] * t % MOD);
        }
        ntt(g, lim, -1, rev);
        b.assign(g.begin(), g.begin() + len);
    }
    b.resize(n);
    return b;
}''', "迭代版多项式求逆"),
       DIAG("flow", cap="多项式求逆倍增迭代主循环", items=[
           "初值 b = [inv(a[0])]（模 x^1 精确解）",
           {"c": "for (len = 2; len < 2*n; len <<= 1)", "t": "目标精度翻倍至 mod x^len"},
           {"c": "lim = len << 1; ntt(f, 1); ntt(g, 1);", "t": "取 a 前 len 项与 b 前 len/2 项做正 NTT"},
           {"c": "g[i] = g[i] * (2 - f[i] * g[i]) % MOD;", "t": "点值下完成一次牛顿更新"},
           {"c": "ntt(g, -1); b = g[0..len-1];", "t": "逆变换并截断至前 len 项，循环结束截断至 n 项"},
       ])],
      [P("每轮把 <code>f</code> 截到前 <code>len</code> 项、<code>g</code> 只拷入 <code>b</code> 的前 <code>len / 2</code> 项（其余补 0），然后用 <code>lim = 2 * len</code> 做 3 次 NTT，严密避免循环卷积折叠。")]),
     ("② 完整可编译程序（洛谷 P4238）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 998244353;
const int G = 3;
const int Gi = 332748118;
using Poly = vector<int>;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

vector<int> make_rev(int lim) {
    vector<int> rev(lim);
    for (int i = 0; i < lim; ++i)
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) ? (lim >> 1) : 0);
    return rev;
}

void ntt(Poly& a, int lim, int type, const vector<int>& rev) {
    for (int i = 0; i < lim; ++i)
        if (i < rev[i]) swap(a[i], a[rev[i]]);
    for (int mid = 1; mid < lim; mid <<= 1) {
        long long wn = qpow(type == 1 ? G : Gi, (MOD - 1) / (mid << 1));
        for (int j = 0; j < lim; j += (mid << 1)) {
            long long w = 1;
            for (int k = 0; k < mid; ++k, w = w * wn % MOD) {
                int x = a[j + k];
                int y = (int)(w * a[j + k + mid] % MOD);
                a[j + k] = x + y >= MOD ? x + y - MOD : x + y;
                a[j + k + mid] = x - y < 0 ? x - y + MOD : x - y;
            }
        }
    }
    if (type == -1) {
        long long inv_lim = qpow(lim, MOD - 2);
        for (int i = 0; i < lim; ++i) a[i] = (int)(a[i] * inv_lim % MOD);
    }
}

Poly poly_inv(const Poly& a, int n) {
    Poly b(1, (int)qpow(a[0], MOD - 2));
    for (int len = 2; len < (n << 1); len <<= 1) {
        int lim = len << 1;
        Poly f(lim, 0), g(lim, 0);
        int up = min((int)a.size(), len);
        for (int i = 0; i < up; ++i) f[i] = a[i];
        for (int i = 0; i < (int)b.size(); ++i) g[i] = b[i];
        auto rev = make_rev(lim);
        ntt(f, lim, 1, rev);
        ntt(g, lim, 1, rev);
        for (int i = 0; i < lim; ++i) {
            long long t = (2 - 1LL * f[i] * g[i] % MOD + MOD) % MOD;
            g[i] = (int)(1LL * g[i] * t % MOD);
        }
        ntt(g, lim, -1, rev);
        b.assign(g.begin(), g.begin() + len);
    }
    b.resize(n);
    return b;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    Poly a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    Poly b = poly_inv(a, n);
    for (int i = 0; i < n; ++i)
        cout << b[i] << (i + 1 == n ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("对 n = 10<sup>5</sup>，最大倍增长度为 131072，<code>lim = 262144</code>，运行时间约 120 ms。注意 <code>vector&lt;int&gt;</code> 按长度封装后，调用后续 <code>ln</code>、<code>exp</code> 不会相互污染内存。")])],
    [P("竞赛用法：凡涉及有理生成函数 P(x) / Q(x) 展开前 n 项、常系数递推、以及后续所有多项式超越函数，均先封装好 <code>poly_inv</code>。")],
    cover="覆盖：洛谷 P4238 / 多项式倍增求逆模板",
    tags=["模型：多项式求逆", "O(n log n)", "坑：截断高位与a0非零"],
))

# ================================================================ 主题 2：多项式 ln 与 exp
SEC.append(INTRO(
    "多项式对数（ln）与指数（exp）：生成函数组合转化的双翼",
    what=[
        P("在形式幂级数中，对于满足 <b>a<sub>0</sub> = 1</b> 的多项式 A(x)，其对数定义为 ln A(x) = &int; (A'(x) / A(x)) dx (mod x<sup>n</sup>)（常数项取 0）；对于满足 <b>a<sub>0</sub> = 0</b> 的多项式 A(x)，其指数定义为 exp A(x) = &Sigma;<sub>k&ge;0</sub> A(x)<sup>k</sup> / k! (mod x<sup>n</sup>)（常数项为 1）。"),
    ],
    can=[L([
        "<b>组合计数 EGF 互转</b>：若单个连通结构的指数型生成函数（EGF）为 F(x)（无空结构，故 f<sub>0</sub> = 0），则由任意多个连通结构拼成的总结构 EGF 恰好为 <code>exp F(x)</code>；反之已知总方案 G(x)（g<sub>0</sub> = 1），求单个连通结构只需一次 <code>ln G(x)</code>；",
        "<b>多项式快速幂</b>：计算 A(x)<sup>k</sup> mod x<sup>n</sup> 无需 O(n log n log k) 二分快速幂，只需一次 <code>exp(k · ln A(x))</code> 在 O(n log n) 内直接完成。",
    ])],
    frame=[
        C(r'''Poly poly_deriv(const Poly& a);      // 形式求导：b[i] = a[i + 1] * (i + 1) % MOD
Poly poly_integ(const Poly& a);      // 形式积分：b[i] = a[i - 1] * inv[i] % MOD, b[0] = 0
Poly poly_ln(const Poly& a, int n);  // ln A = integ(deriv(A) * inv(A)) mod x^n
Poly poly_exp(const Poly& a, int n); // 牛顿迭代 B = B0 * (1 - ln(B0) + A) mod x^n''', "多项式 ln / exp 标准接口"),
    ],
    cover="覆盖：多项式 ln / exp 概念与接口",
    think=[
        ("为什么求 ln A(x) 必须保证常数项 a_0 = 1，而求 exp A(x) 必须保证常数项 a_0 = 0？如果题目要求算 A(x)^k mod x^n 且 a_0 = c > 1 怎么办？",
         "结论：模 p 剩余系下没有实数意义的 ln(c) 与 e^c，只有 ln(1) = 0 与 exp(0) = 1 在有理数/模 p 域中良定义且级数收敛。理由：ln(1 + P(x)) = P - P^2/2 + ... 只有当 [x^0]P = 0 时每一项 [x^m] 才仅由有限项求和决定；同理 exp(A) = Σ A^k/k! 只有当 [x^0]A = 0 时高次幂 A^k 才会从 x^k 起步而在模 x^n 下截断。常见错路：直接对 a_0 != 1 的多项式调 poly_ln。正确做法：把常数项 c 提出来写为 A(x)^k = c^k * (A(x) / c)^k，对常数项归一化的 A(x)/c 算 exp(k * ln(A/c))，最后整体乘上 qpow(c, k)（若最低次项为 c*x^d 则需同时左移 d*k 位）。"),
    ],
))

SEC.append(DERIVE(
    "多项式 ln 与 exp 推导：微积分恒等式与牛顿迭代",
    [P("问题：如何绕开无穷级数定义，只用前面已经写好的 NTT 与 <code>poly_inv</code> 在 O(n log n) 内分别算出 ln A(x) 与 exp A(x)？")],
    [("① ln A(x) 的求导-求逆-积分三步法",
      [P("设 B(x) = ln A(x)。根据复合函数形式求导法则，B'(x) = A'(x) / A(x) = A'(x) · A(x)<sup>-1</sup> (mod x<sup>n-1</sup>)。"),
       P("求导 A'(x) 耗时 O(n)；求逆 A(x)<sup>-1</sup> mod x<sup>n</sup> 耗时 O(n log n)；一次 NTT 卷积乘出 B'(x) 并截断至 x<sup>n-2</sup> 耗时 O(n log n)；最后逐项积分 b<sub>i</sub> = b'<sub>i-1</sub> · i<sup>-1</sup> mod p（1 &le; i &lt; n，b<sub>0</sub> = 0）耗时 O(n)。总复杂度严格 O(n log n)。")],
      [P("验证（A(x) = 1 - x）：A'(x) = -1，A(x)<sup>-1</sup> = 1 + x + x<sup>2</sup> + …，相乘得 B'(x) = -1 - x - x<sup>2</sup> - …，积分得 B(x) = -x - x<sup>2</sup>/2 - x<sup>3</sup>/3 - …，与麦克劳林级数 ln(1 - x) 完全一致。")]),
     ("② exp A(x) 的牛顿迭代公式",
      [P("欲求 B(x) = exp A(x) mod x<sup>n</sup>，等价于求解关于多项式 B 的方程 G(B) = ln B - A &equiv; 0 (mod x<sup>n</sup>)。这里 A 是给定常量，故关于变元 B 的形式导数为 G'(B) = B<sup>-1</sup>。"),
       P("代入多项式牛顿迭代 F &equiv; F<sub>0</sub> - G(F<sub>0</sub>) / G'(F<sub>0</sub>)："),
       P("<b>B(x) &equiv; B<sub>0</sub>(x) · (1 - ln B<sub>0</sub>(x) + A(x)) (mod x<sup>n</sup>)</b>，初值 B<sub>0</sub>(x) = 1。每轮需调用一次长度为 len 的 <code>poly_ln</code> 与一次乘法，由等比级数 T(n) = T(n/2) + O(n log n) = O(n log n)。")],
      [P("验证（A(x) = x）：初值 B<sub>0</sub> = 1（mod x）；len = 2 时 ln 1 = 0，B<sub>1</sub> = 1·(1 - 0 + x) = 1 + x；len = 4 时 ln(1 + x) &equiv; x - x<sup>2</sup>/2 + x<sup>3</sup>/3，1 - ln B<sub>1</sub> + x &equiv; 1 + x<sup>2</sup>/2 - x<sup>3</sup>/3，再乘 (1 + x) 得 1 + x + x<sup>2</sup>/2 + x<sup>3</sup>/6 (mod x<sup>4</sup>)，精确还原 e<sup>x</sup>！")])],
    [P("结论：<code>poly_ln</code> = 求导 + 求逆 + 卷积 + 积分；<code>poly_exp</code> = 倍增牛顿迭代 B<sub>0</sub>(1 - ln B<sub>0</sub> + A)，均为 O(n log n)。")],
    cover="覆盖：形式求导积分 / ln 三步法 / exp 牛顿迭代",
))

SEC.append(WALK(
    "用法 · 多项式对数函数（ln）完整落地",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4725" target="_blank" rel="noopener">洛谷 P4725【模板】多项式对数函数（多项式 ln）</a> <span class="badge diff">省选/NOI-</span> —— 给定 n - 1 次多项式 A(x)（n &le; 10<sup>5</sup>，保证 a<sub>0</sub> = 1，系数模 998244353），求 B(x) &equiv; ln A(x) (mod x<sup>n</sup>)。')],
    [("① 形式求导、积分与 poly_ln 实现",
      [C(r'''Poly poly_deriv(const Poly& a) {
    if (a.size() <= 1) return {0};
    Poly b(a.size() - 1);
    for (size_t i = 1; i < a.size(); ++i)
        b[i - 1] = (int)(1LL * a[i] * i % MOD);
    return b;
}

Poly poly_integ(const Poly& a) {
    int n = (int)a.size();
    Poly b(n + 1, 0), inv(n + 1, 1);
    for (int i = 2; i <= n; ++i)
        inv[i] = (int)(1LL * (MOD - MOD / i) * inv[MOD % i] % MOD);
    for (int i = 0; i < n; ++i)
        b[i + 1] = (int)(1LL * a[i] * inv[i + 1] % MOD);
    return b;
}

Poly poly_ln(const Poly& a, int n) {
    Poly da = poly_deriv(a);
    Poly ia = poly_inv(a, n);
    Poly prod = poly_mul(da, ia);
    prod.resize(max(0, n - 1));
    Poly res = poly_integ(prod);
    res.resize(n);
    return res;
}''', "求导、积分与多项式 ln 核心函数")],
      [P("积分时用线性递推求 <code>1..n</code> 的逆元（O(n)），比逐个快速幂快一个 log 因子；注意 <code>prod</code> 必须截断到 <code>n - 1</code> 项再积分，积分后恰好得到 <code>n</code> 项（下标 0..n-1）。")]) ,
     ("② 完整可编译程序（洛谷 P4725）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 998244353;
const int G = 3;
const int Gi = 332748118;
using Poly = vector<int>;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

vector<int> make_rev(int lim) {
    vector<int> rev(lim);
    for (int i = 0; i < lim; ++i)
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) ? (lim >> 1) : 0);
    return rev;
}

void ntt(Poly& a, int lim, int type, const vector<int>& rev) {
    for (int i = 0; i < lim; ++i)
        if (i < rev[i]) swap(a[i], a[rev[i]]);
    for (int mid = 1; mid < lim; mid <<= 1) {
        long long wn = qpow(type == 1 ? G : Gi, (MOD - 1) / (mid << 1));
        for (int j = 0; j < lim; j += (mid << 1)) {
            long long w = 1;
            for (int k = 0; k < mid; ++k, w = w * wn % MOD) {
                int x = a[j + k];
                int y = (int)(w * a[j + k + mid] % MOD);
                a[j + k] = x + y >= MOD ? x + y - MOD : x + y;
                a[j + k + mid] = x - y < 0 ? x - y + MOD : x - y;
            }
        }
    }
    if (type == -1) {
        long long inv_lim = qpow(lim, MOD - 2);
        for (int i = 0; i < lim; ++i) a[i] = (int)(a[i] * inv_lim % MOD);
    }
}

Poly poly_mul(Poly a, Poly b) {
    int need = (int)a.size() + (int)b.size() - 1;
    int lim = 1;
    while (lim < need) lim <<= 1;
    a.resize(lim, 0);
    b.resize(lim, 0);
    auto rev = make_rev(lim);
    ntt(a, lim, 1, rev);
    ntt(b, lim, 1, rev);
    for (int i = 0; i < lim; ++i) a[i] = (int)(1LL * a[i] * b[i] % MOD);
    ntt(a, lim, -1, rev);
    a.resize(need);
    return a;
}

Poly poly_inv(const Poly& a, int n) {
    Poly b(1, (int)qpow(a[0], MOD - 2));
    for (int len = 2; len < (n << 1); len <<= 1) {
        int lim = len << 1;
        Poly f(lim, 0), g(lim, 0);
        int up = min((int)a.size(), len);
        for (int i = 0; i < up; ++i) f[i] = a[i];
        for (int i = 0; i < (int)b.size(); ++i) g[i] = b[i];
        auto rev = make_rev(lim);
        ntt(f, lim, 1, rev);
        ntt(g, lim, 1, rev);
        for (int i = 0; i < lim; ++i) {
            long long t = (2 - 1LL * f[i] * g[i] % MOD + MOD) % MOD;
            g[i] = (int)(1LL * g[i] * t % MOD);
        }
        ntt(g, lim, -1, rev);
        b.assign(g.begin(), g.begin() + len);
    }
    b.resize(n);
    return b;
}

Poly poly_deriv(const Poly& a) {
    if (a.size() <= 1) return {0};
    Poly b(a.size() - 1);
    for (size_t i = 1; i < a.size(); ++i)
        b[i - 1] = (int)(1LL * a[i] * i % MOD);
    return b;
}

Poly poly_integ(const Poly& a) {
    int n = (int)a.size();
    Poly b(n + 1, 0), inv(n + 1, 1);
    for (int i = 2; i <= n; ++i)
        inv[i] = (int)(1LL * (MOD - MOD / i) * inv[MOD % i] % MOD);
    for (int i = 0; i < n; ++i)
        b[i + 1] = (int)(1LL * a[i] * inv[i + 1] % MOD);
    return b;
}

Poly poly_ln(const Poly& a, int n) {
    Poly da = poly_deriv(a);
    Poly ia = poly_inv(a, n);
    Poly prod = poly_mul(da, ia);
    prod.resize(max(0, n - 1));
    Poly res = poly_integ(prod);
    res.resize(n);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    Poly a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    Poly res = poly_ln(a, n);
    for (int i = 0; i < n; ++i)
        cout << res[i] << (i + 1 == n ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("对 n = 10<sup>5</sup>，<code>poly_ln</code> 仅在 <code>poly_inv</code> 的基础上多 1 次长度为 2<sup>18</sup> 的卷积，运行时间约 180 ms。")])],
    [P("竞赛用法：<code>poly_ln</code> 既可单独解决「无向连通图计数」（对全图 EGF 取 ln），也是 <code>poly_exp</code>（见节末挑战 1）和多项式快速幂的核心子模块。")],
    cover="覆盖：洛谷 P4725 / 多项式 ln 模板",
    tags=["模型：多项式ln", "O(n log n)", "坑：a0=1与积分长度截断"],
))

# ================================================================ 主题 3：线性规划与单纯形法
SEC.append(INTRO(
    "线性规划与单纯形法（Simplex）：高维凸多面体上的顶点爬坡",
    what=[
        P("<b>线性规划（LP）</b>要求在 m 条线性不等式约束下最大化线性目标函数。其<b>标准型</b>为：最大化 z = c<sup>T</sup>x，满足 Ax &le; b 且 x &ge; 0（x &isin; R<sup>n</sup>，b &isin; R<sup>m</sup>）。"),
        P("<b>单纯形法（Simplex）</b>为每条不等式引入一个非负松弛变量构成基变量组，把可行域看作高维凸多面体。每次选取目标系数为正的替入变量 e 与最紧约束行 l 执行一次<b>转轴消元（pivot）</b>，等价于沿着多面体的一条棱边移动到目标值不减的相邻顶点，直至所有目标系数非正时即达全局最优。"),
    ],
    can=[L([
        "<b>求解一般实数线性规划</b>：当原问题存在显然可行解（b &ge; 0）时，单阶段单纯形法直接从原点出发求解；若存在 b<sub>i</sub> &lt; 0，可加入辅助初始化阶段（或先取对偶转化为右端项全非负）；",
        "<b>配合全幺模性与强对偶解竞赛最优化题</b>：许多区间覆盖、人员调度类最小费用问题取对偶后直接变为 b &ge; 0 的标准最大化型，几行稀疏单纯形即可秒杀。",
    ])],
    frame=[
        DIAG("compare", cap="多项式全家桶（代数卷积）vs 线性规划单纯形法（最优化与对偶）",
             left=("多项式求逆 / ln / exp", [
                 "场景：生成函数计数、递推展开、卷积逆运算",
                 "数域：模 998244353 精确整数运算",
                 "核心机制：NTT + 倍增牛顿迭代",
                 "复杂度：严格确定 O(n log n)",
             ]),
             right=("线性规划单纯形法（Simplex）", [
                 "场景：区间覆盖、资源分配、费用流等价模型",
                 "数域：实数 double（全幺模矩阵最优解必为整数）",
                 "核心机制：强对偶转化 + 稀疏高斯消元转轴 pivot",
                 "复杂度：最坏指数，实际随机/稀疏矩阵接近 O(nm)",
             ])),
        T(["单纯形表区域", "存储内容", "转轴更新规则"], [
            ["a[0][1..n]", "目标函数非基变量系数 c<sub>j</sub>", "找 a[0][e] &gt; EPS 作为替入列 e；全部 &le; EPS 时终止"],
            ["a[0][0]", "当前目标函数值的相反数 -z", "随消元自动更新，结束时最优答案即为 -a[0][0]"],
            ["a[1..m][1..n]", "约束矩阵系数 A<sub>i,j</sub>", "对 a[l][e] 归一化后，用第 l 行消去其余行的第 e 列"],
            ["a[1..m][0]", "约束右端常数 b<sub>i</sub>（须 &ge; 0）", "在 a[i][e] &gt; EPS 中选 b<sub>i</sub> / a[i][e] 最小者作替出行 l"],
        ]),
        C(r'''void pivot(int l, int e);   // 交换基变量 l 与非基变量 e，执行稀疏行消元
double simplex();           // 反复寻找 c[e] > EPS 与最紧行 l，返回 -a[0][0]''', "单纯形法最小骨架"),
    ],
    cover="覆盖：线性规划标准型 / 单纯形表 / 对比",
    think=[
        ("在「志愿者招募」这类最小化费用问题（min c^T y, s.t. A^T y >= b, y >= 0, c >= 0）中，为什么要先取对偶再跑单纯形，而不是直接把约束乘 -1 变成 -A^T y <= -b？",
         "结论：直接乘 -1 会使右端项 -b < 0，原点 y = 0 不可行，必须编写复杂且易出精度问题的两阶段初始化（Phase I）；而取对偶后右端项恰好变成原费用向量 c >= 0，原点 x = 0 天然可行！理由：由强对偶定理，原问题 min{c^T y | A^T y >= b, y >= 0} 与对偶问题 max{b^T x | A x <= c, x >= 0} 具有完全相同的最优目标值。当费用 c_j 均非负时，对偶问题的松弛变量初值就是 c_j >= 0，可直接从全零解启动单阶段单纯形。常见错路：忘记取对偶硬跑单阶段单纯形，结果右端项全负直接输出 0。"),
    ],
))

SEC.append(DERIVE(
    "单纯形法核心推导：转轴代换、强对偶与稀疏消元",
    [P("问题：转轴操作 <code>pivot(l, e)</code> 的代数公式如何导出？为什么只需在表里统一做行减法就能同时更新所有约束和目标值？")],
    [("① 松弛型转轴消元推导",
      [P("将第 i 条约束写为基变量表达式 x<sub>B_i</sub> = b<sub>i</sub> - &Sigma;<sub>j=1..n</sub> A<sub>i,j</sub> x<sub>j</sub>，目标函数写为 z = v + &Sigma;<sub>j=1..n</sub> c<sub>j</sub> x<sub>j</sub>。选定 c<sub>e</sub> &gt; 0 后，增大 x<sub>e</sub> 会使所有满足 A<sub>i,e</sub> &gt; 0 的基变量按速率 A<sub>i,e</sub> 下降；为了维持全员非负，x<sub>e</sub> 最多增大到 min<sub>A_{i,e}&gt;0</sub> (b<sub>i</sub> / A<sub>i,e</sub>)，取到该最小值的行 l 就是最先降到 0 的替出变量。"),
       P("从第 l 行反解 x<sub>e</sub> = (b<sub>l</sub> / A<sub>l,e</sub>) - &Sigma;<sub>j&ne;e</sub> (A<sub>l,j</sub> / A<sub>l,e</sub>) x<sub>j</sub> - (1 / A<sub>l,e</sub>) x<sub>B_l</sub>。在表格中把 <code>a[l][e]</code> 置 1 后整行除以原 <code>t = A_{l,e}</code>，再对每个其他行 i &ne; l（含第 0 行，且第 0 行常数位存 <code>-v</code>）执行 <code>f = a[i][e]; a[i][e] = 0; a[i][j] -= f * a[l][j]</code>，即精确完成代换！")],
      [P("验证（max 3x<sub>1</sub> + 2x<sub>2</sub>，x<sub>1</sub>+x<sub>2</sub>&le;4, 2x<sub>1</sub>+x<sub>2</sub>&le;5）：初始第 0 行 [0, 3, 2]，选 e = 1、l = 2（比值 5/2 = 2.5 最小），转轴后第 0 行变为 [-7.5, -1.5, 0.5]；再选 e = 2、l = 1，转轴后第 0 行变为 [-9, -1, -1]，目标行全非正停止，最优解 -a[0][0] = 9（对应 x<sub>1</sub> = 1, x<sub>2</sub> = 3），严丝合缝。")]),
     ("② 强对偶定理与稀疏非零列加速",
      [P("强对偶定理表明：只要原问题和对偶问题之一有有限最优解，则两者都有有限最优解且最优值严格相等：<b>min{c<sup>T</sup>y | A<sup>T</sup>y &ge; b, y &ge; 0} = max{b<sup>T</sup>x | Ax &le; c, x &ge; 0}</b>。"),
       P("实现提速关键：竞赛 LP 矩阵通常极其稀疏。在 <code>pivot(l, e)</code> 中，先扫描第 l 行收集所有非零列下标存入数组 <code>pos[]</code>，再对每个满足 <code>fabs(a[i][e]) &gt; EPS</code> 的行 i 只遍历 <code>pos[]</code> 中的列执行减法，单次转轴从 O(nm) 降为与非零元个数成正比。")],
      [P("验证（区间覆盖矩阵的全幺模性）：若约束矩阵每行/每列的 1 均连续出现（称为连续 1 性质），该矩阵必为全幺模矩阵（任意子方阵行列式 &isin; {-1, 0, 1}），因此线性规划松弛后的最优实数解天然就是整数解，无需整数规划分支定界！")])],
    [P("结论：将最小费用区间覆盖取对偶转为非负右端项标准型，再用带非零列收集的稀疏 <code>pivot</code> 求解，代码不到 40 行即可高效解决省选级线性规划题。")],
    cover="覆盖：转轴代数公式 / 强对偶 / 稀疏消元与全幺模性",
))

SEC.append(WALK(
    "用法 · 单纯形法与对偶建模实战（志愿者招募）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3980" target="_blank" rel="noopener">洛谷 P3980 [NOI2008] 志愿者招募</a> <span class="badge diff">省选/NOI-</span> —— 共 n 天（n &le; 1000），第 i 天至少需要 a<sub>i</sub> 名志愿者；有 m 类志愿者（m &le; 10000），第 j 类从第 s<sub>j</sub> 天连续工作到第 t<sub>j</sub> 天、每人费用 c<sub>j</sub>，人数不限，求最小总费用。')],
    [("① 对偶建表与稀疏转轴 pivot",
      [C(r'''// 原问题：min sum(c_j * y_j), s.t. 第 i 天 sum_{s_j<=i<=t_j} y_j >= a_i, y_j >= 0
// 取对偶：max sum(a_i * x_i), s.t. 第 j 类 sum_{i=s_j..t_j} x_i <= c_j, x_i >= 0
// 对应单纯形表：n 个变量（列 1..n），m 条约束（行 1..m），右端项 c_j >= 0 天然可行！
void pivot(int l, int e) {
    double inv = 1.0 / a[l][e];
    a[l][e] = 1.0;
    int cnt = 0;
    for (int j = 0; j <= n; ++j) {
        a[l][j] *= inv;
        if (fabs(a[l][j]) > EPS) pos[cnt++] = j;
    }
    for (int i = 0; i <= m; ++i) {
        if (i == l || fabs(a[i][e]) <= EPS) continue;
        double f = a[i][e];
        a[i][e] = 0.0;
        for (int k = 0; k < cnt; ++k) {
            int j = pos[k];
            a[i][j] -= f * a[l][j];
        }
    }
}''', "稀疏加速版 pivot 函数"),
       DIAG("flow", cap="单阶段单纯形法转轴主循环", items=[
           "按对偶问题建表：a[0][1..n] = a_i, a[j][s_j..t_j] = 1, a[j][0] = c_j",
           {"q": "存在列 e 满足 a[0][e] > EPS？", "yes": "选定替入变量列 e", "no": "所有非基变量系数非正，结束并输出 -a[0][0]"},
           {"c": "找 a[i][e] > EPS 且 a[i][0] / a[i][e] 最小的行 l", "t": "确定最紧约束行（替出变量）"},
           {"c": "pivot(l, e);", "t": "收集第 l 行非零列，稀疏消元更新整张单纯形表"},
           "返回循环继续寻找下一个正目标系数列",
       ])],
      [P("注意这里把 <code>m</code> 类志愿者作为行（1..m）、<code>n</code> 天作为列（1..n），每次 <code>pivot</code> 只遍历第 <code>l</code> 行的非零列 <code>pos[0..cnt-1]</code> 且跳过 <code>a[i][e] == 0</code> 的行，即使 10000 × 1000 的大表也只需几十毫秒。")]),
     ("② 完整可编译程序（洛谷 P3980）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-8;
const double INF = 1e18;

static double a[10005][1005];
static int pos[1005];
int n, m; // n 列（天数），m 行（志愿者类别）

void pivot(int l, int e) {
    double inv = 1.0 / a[l][e];
    a[l][e] = 1.0;
    int cnt = 0;
    for (int j = 0; j <= n; ++j) {
        a[l][j] *= inv;
        if (fabs(a[l][j]) > EPS) pos[cnt++] = j;
    }
    for (int i = 0; i <= m; ++i) {
        if (i == l || fabs(a[i][e]) <= EPS) continue;
        double f = a[i][e];
        a[i][e] = 0.0;
        for (int k = 0; k < cnt; ++k) {
            int j = pos[k];
            a[i][j] -= f * a[l][j];
        }
    }
}

double simplex() {
    while (true) {
        int e = 0, l = 0;
        double mn = INF;
        for (int j = 1; j <= n; ++j) {
            if (a[0][j] > EPS) {
                e = j;
                break;
            }
        }
        if (!e) break;
        for (int i = 1; i <= m; ++i) {
            if (a[i][e] > EPS && a[i][0] / a[i][e] < mn - EPS) {
                mn = a[i][0] / a[i][e];
                l = i;
            }
        }
        if (!l) return INF; // 无界
        pivot(l, e);
    }
    return -a[0][0];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) cin >> a[0][i];
    for (int j = 1; j <= m; ++j) {
        int s, t;
        double c;
        cin >> s >> t >> c;
        for (int i = s; i <= t; ++i) a[j][i] = 1.0;
        a[j][0] = c;
    }
    double ans = simplex();
    cout << (long long)(ans + 0.5) << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("静态数组 <code>a[10005][1005]</code> 占约 80 MB；采用最小下标优先选择替入列 <code>e</code> 与替出行 <code>l</code>（Bland 规则）有效避免退化环，由于本题区间连续 1 矩阵具有全幺模性，最优值必为精确整数，加 0.5 强转即可。")])],
    [P("竞赛用法：遇到「变量连续区间覆盖 + 最小费用」问题，除可建流量平衡最小费用最大流（第 85/87 节）外，直接列线性规划并取对偶跑单纯形法往往代码更短、建模最直接；同时要注意判断是否存在负右端项决定是否需要两阶段初始化。")],
    cover="覆盖：洛谷 P3980 / 强对偶与稀疏单纯形法",
    tags=["模型：线性规划与对偶", "稀疏单纯形", "坑：EPS精度与取对偶"],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("多项式进阶与单纯形法最容易犯的 4 个错", [
    "<b>错 1（多项式倍增未截断高位）：</b>在 <code>poly_inv</code> 与 <code>poly_exp</code> 每轮倍增后忘记 <code>resize(len)</code> 或未把超出 <code>len/2</code> 的旧系数清零，导致 NTT 发生循环卷积高位污染。",
    "<b>错 2（ln / exp 常数项不满足前提）：</b>未检验 <code>a[0] == 1</code> 就调 <code>poly_ln</code>，或未检验 <code>a[0] == 0</code> 就调 <code>poly_exp</code>；若遇到一般多项式快速幂，必须先提出最低次项和常数项归一化。",
    "<b>错 3（单纯形法浮点 EPS 设错）：</b>将 <code>EPS</code> 设得过小（如 <code>1e-15</code>）会导致本应为 0 的误差项被当成正数引发死循环，设得过大（如 <code>1e-4</code>）又会漏选正列导致次优解，一般取 <code>1e-8 ~ 1e-9</code> 最稳妥。",
    "<b>错 4（单纯形数组维度写反或爆栈）：</b>对偶后变量数与约束数互换（n 与 m 交换行列），把 10000×1000 矩阵定义在 <code>main</code> 局部变量里会瞬间栈溢出（RE），必须声明为全局或 <code>static</code> 数组。",
]))

SEC.append(REPRO(
    "独立默写 <code>poly_inv</code>、<code>poly_ln</code>、<code>poly_exp</code> 三个函数，生成随机多项式验证 <code>A * poly_inv(A) == 1 (mod x^n)</code> 与 <code>poly_ln(poly_exp(A)) == A (mod x^n)</code>。",
    "使用单纯形法手算并编写对拍程序验证 n &le; 15 的小规模志愿者招募数据，与最小费用最大流的输出逐组比对。",
))

M = MATH("数学补给：牛顿迭代二次收敛与全幺模矩阵", [
    P("<b>牛顿迭代二次收敛与复杂度：</b>若 F(x) &equiv; F<sub>0</sub>(x) (mod x<sup>m</sup>)，将 G(F) 在 F<sub>0</sub> 处泰勒展开：0 &equiv; G(F) = G(F<sub>0</sub>) + G'(F<sub>0</sub>)(F - F<sub>0</sub>) + G''(F<sub>0</sub>)(F - F<sub>0</sub>)<sup>2</sup> / 2! + …。由于 (F - F<sub>0</sub>)<sup>2</sup> &equiv; 0 (mod x<sup>2m</sup>)，二次及以上高阶余项在模 x<sup>2m</sup> 下全部消失！故单步迭代直接把有效项数从 m 翻倍至 2m。复杂度递推 T(n) = T(n/2) + c · n log n 解得 T(n) &le; 2c · n log n = O(n log n)，但不同算子常数差异明显：若记 1 次长度为 n 的 NTT 耗时为 1 单位，则 <code>poly_mul</code> 约 3 单位、<code>poly_inv</code> 约 6 单位、<code>poly_ln</code> 约 9 单位、<code>poly_exp</code> 约 24 单位。"),
    P("<b>单纯形法与全幺模性：</b>单纯形法在 Klee-Minty 构造立方体上最坏访问所有 2<sup>n</sup> 个顶点，但在实际稀疏问题中期望迭代次数为 O(m) ~ O(n + m)。若约束矩阵 A 满足<b>全幺模性</b>（每个子方阵行列式为 0 或 &plusmn;1，例如二分图关联矩阵、有向图网络流关联矩阵、以及每行/每列 1 连续出现的区间覆盖矩阵），则对任意整数右端项 b，可行多面体的所有顶点坐标均为整数，线性规划最优解自动满足整数约束。"),
])

CHECK = [
    "能独立推导多项式求逆 B = B_0(2 - A B_0) 与多项式 exp 的牛顿迭代公式，并说明为何总复杂度是 O(n log n)。",
    "能写出完整的 poly_inv、poly_ln、poly_exp 模板，并清楚每个算子对常数项 a_0 的前提要求。",
    "能将最小化线性规划取对偶化为标准最大化型，写出带稀疏非零列优化的单纯形法转轴代码。",
]

CH1 = CH(
    "【模板】多项式指数函数（多项式 exp）", "P4726", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P4726",
    [P("给定 n - 1 次多项式 A(x)（n &le; 10<sup>5</sup>，保证常数项 a<sub>0</sub> = 0，系数在 [0, 998244353) 内），求 B(x) &equiv; e<sup>A(x)</sup> (mod x<sup>n</sup>) 的各项系数。")],
    sample="输入：\n6\n0 1 2 3 4 5\n\n输出：\n1 1 5 499122191 166374082 291154629",
    hint=[
        "设 G(B) = ln B - A &equiv; 0 (mod x<sup>n</sup>)，套用牛顿迭代公式写出已知 B<sub>0</sub>（模 x<sup>len/2</sup>）推 B（模 x<sup>len</sup>）的递推式。",
        "每轮迭代中，需要计算 <code>ln B<sub>0</sub></code> 到 <code>len</code> 项，再算 <code>B<sub>0</sub> * (1 - ln B<sub>0</sub> + A)</code> 并截断到 <code>len</code> 项。",
    ],
    idea=[
        "初值取 B<sub>0</sub>(x) = 1（满足模 x<sup>1</sup> 意义下 exp(0) = 1）。",
        "倍增目标长度 len = 2, 4, 8, … 直到覆盖 n：先将 B<sub>0</sub> 补零至长度 len 后调用 <code>poly_ln(B<sub>0</sub>, len)</code> 得到 L(x)。",
        "构造 D(x) = (1 - L(x) + A(x)) mod x<sup>len</sup>，利用 NTT 计算 <code>B = poly_mul(B<sub>0</sub>, D)</code> 并截断至前 len 项作为新一轮 B<sub>0</sub>。全部结束后截断至 n 项输出，总时间复杂度 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 998244353;
const int G = 3;
const int Gi = 332748118;
using Poly = vector<int>;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

vector<int> make_rev(int lim) {
    vector<int> rev(lim);
    for (int i = 0; i < lim; ++i)
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) ? (lim >> 1) : 0);
    return rev;
}

void ntt(Poly& a, int lim, int type, const vector<int>& rev) {
    for (int i = 0; i < lim; ++i)
        if (i < rev[i]) swap(a[i], a[rev[i]]);
    for (int mid = 1; mid < lim; mid <<= 1) {
        long long wn = qpow(type == 1 ? G : Gi, (MOD - 1) / (mid << 1));
        for (int j = 0; j < lim; j += (mid << 1)) {
            long long w = 1;
            for (int k = 0; k < mid; ++k, w = w * wn % MOD) {
                int x = a[j + k];
                int y = (int)(w * a[j + k + mid] % MOD);
                a[j + k] = x + y >= MOD ? x + y - MOD : x + y;
                a[j + k + mid] = x - y < 0 ? x - y + MOD : x - y;
            }
        }
    }
    if (type == -1) {
        long long inv_lim = qpow(lim, MOD - 2);
        for (int i = 0; i < lim; ++i) a[i] = (int)(a[i] * inv_lim % MOD);
    }
}

Poly poly_mul(Poly a, Poly b) {
    int need = (int)a.size() + (int)b.size() - 1;
    int lim = 1;
    while (lim < need) lim <<= 1;
    a.resize(lim, 0);
    b.resize(lim, 0);
    auto rev = make_rev(lim);
    ntt(a, lim, 1, rev);
    ntt(b, lim, 1, rev);
    for (int i = 0; i < lim; ++i) a[i] = (int)(1LL * a[i] * b[i] % MOD);
    ntt(a, lim, -1, rev);
    a.resize(need);
    return a;
}

Poly poly_inv(const Poly& a, int n) {
    Poly b(1, (int)qpow(a[0], MOD - 2));
    for (int len = 2; len < (n << 1); len <<= 1) {
        int lim = len << 1;
        Poly f(lim, 0), g(lim, 0);
        int up = min((int)a.size(), len);
        for (int i = 0; i < up; ++i) f[i] = a[i];
        for (int i = 0; i < (int)b.size(); ++i) g[i] = b[i];
        auto rev = make_rev(lim);
        ntt(f, lim, 1, rev);
        ntt(g, lim, 1, rev);
        for (int i = 0; i < lim; ++i) {
            long long t = (2 - 1LL * f[i] * g[i] % MOD + MOD) % MOD;
            g[i] = (int)(1LL * g[i] * t % MOD);
        }
        ntt(g, lim, -1, rev);
        b.assign(g.begin(), g.begin() + len);
    }
    b.resize(n);
    return b;
}

Poly poly_deriv(const Poly& a) {
    if (a.size() <= 1) return {0};
    Poly b(a.size() - 1);
    for (size_t i = 1; i < a.size(); ++i)
        b[i - 1] = (int)(1LL * a[i] * i % MOD);
    return b;
}

Poly poly_integ(const Poly& a) {
    int n = (int)a.size();
    Poly b(n + 1, 0), inv(n + 1, 1);
    for (int i = 2; i <= n; ++i)
        inv[i] = (int)(1LL * (MOD - MOD / i) * inv[MOD % i] % MOD);
    for (int i = 0; i < n; ++i)
        b[i + 1] = (int)(1LL * a[i] * inv[i + 1] % MOD);
    return b;
}

Poly poly_ln(const Poly& a, int n) {
    Poly da = poly_deriv(a);
    Poly ia = poly_inv(a, n);
    Poly prod = poly_mul(da, ia);
    prod.resize(max(0, n - 1));
    Poly res = poly_integ(prod);
    res.resize(n);
    return res;
}

Poly poly_exp(const Poly& a, int n) {
    Poly b(1, 1);
    for (int len = 2; len < (n << 1); len <<= 1) {
        Poly ln_b = poly_ln(b, len);
        Poly d(len, 0);
        int up = min((int)a.size(), len);
        for (int i = 0; i < len; ++i) {
            int ai = (i < up) ? a[i] : 0;
            d[i] = (ai - ln_b[i] + MOD) % MOD;
        }
        d[0] = (d[0] + 1) % MOD;
        b = poly_mul(b, d);
        b.resize(len);
    }
    b.resize(n);
    return b;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    Poly a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    Poly res = poly_exp(a, n);
    for (int i = 0; i < n; ++i)
        cout << res[i] << (i + 1 == n ? '\n' : ' ');
    return 0;
}''',
    explain=[
        ("Poly ln_b = poly_ln(b, len)", "把上一轮长度为 len/2 的 b 视作高次项为 0 的多项式，求模 x^len 的对数。"),
        ("d[0] = (d[0] + 1) % MOD", "对应牛顿迭代公式中的常数项 1 - ln B_0 + A。"),
        ("b = poly_mul(b, d); b.resize(len)", "一次卷积完成更新并立刻截断至 len 项，防止高位增长导致下一轮变慢或越界。"),
    ],
    pitfalls=[
        "忘记在 <code>d[0]</code> 上加 1，会导致整轮 <code>b</code> 全部乘成 0。",
        "<code>poly_exp</code> 的常数是单次 NTT 的 20 倍以上，若题目时限严格（1 秒以内 n = 10<sup>5</sup>），可在 NTT 中预处理单位根数组进一步压缩一半运行时间。",
    ],
)

CH2 = CH(
    "【模板】多项式开根", "P5205", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P5205",
    [P("给定 n - 1 次多项式 A(x)（n &le; 10<sup>5</sup>，保证常数项 a<sub>0</sub> = 1，系数模 998244353），求模 x<sup>n</sup> 意义下的多项式 B(x) 满足 B(x)<sup>2</sup> &equiv; A(x) (mod x<sup>n</sup>) 且常数项 b<sub>0</sub> = 1。")],
    sample="输入：\n3\n1 2 1\n\n输出：\n1 1 0",
    hint=[
        "令方程 G(B) = B<sup>2</sup> - A &equiv; 0 (mod x<sup>n</sup>)，对 B 求导得 G'(B) = 2B，套用牛顿迭代公式化简一下！",
        "也可以写成 exp(2<sup>-1</sup> · ln A)，但直接用牛顿迭代 B &equiv; (B<sub>0</sub> + A · B<sub>0</sub><sup>-1</sup>) · 2<sup>-1</sup> 常数小得多！",
    ],
    idea=[
        "由牛顿迭代 F &equiv; F<sub>0</sub> - (F<sub>0</sub><sup>2</sup> - A) / (2 F<sub>0</sub>) = (F<sub>0</sub> + A · F<sub>0</sub><sup>-1</sup>) · 2<sup>-1</sup> (mod x<sup>n</sup>)。",
        "初值取 B<sub>0</sub>(x) = 1（若一般题目 a<sub>0</sub> &ne; 1，先用 Cipolla 算法求模 998244353 的二次剩余作为 b<sub>0</sub>）。",
        "倍增长度 len = 2, 4, 8, …：对 B<sub>0</sub> 求模 x<sup>len</sup> 的逆元 <code>inv_b = poly_inv(b, len)</code>，与 A 的前 len 项相乘得 <code>A · B<sub>0</sub><sup>-1</sup></code>，逐项与 B<sub>0</sub> 相加再乘 <code>INV2 = 499122177</code> 并截断到 len 项。总复杂度 O(n log n)，常数不到 <code>exp(inv2 * ln A)</code> 的一半。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 998244353;
const int G = 3;
const int Gi = 332748118;
const int INV2 = 499122177;
using Poly = vector<int>;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

vector<int> make_rev(int lim) {
    vector<int> rev(lim);
    for (int i = 0; i < lim; ++i)
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) ? (lim >> 1) : 0);
    return rev;
}

void ntt(Poly& a, int lim, int type, const vector<int>& rev) {
    for (int i = 0; i < lim; ++i)
        if (i < rev[i]) swap(a[i], a[rev[i]]);
    for (int mid = 1; mid < lim; mid <<= 1) {
        long long wn = qpow(type == 1 ? G : Gi, (MOD - 1) / (mid << 1));
        for (int j = 0; j < lim; j += (mid << 1)) {
            long long w = 1;
            for (int k = 0; k < mid; ++k, w = w * wn % MOD) {
                int x = a[j + k];
                int y = (int)(w * a[j + k + mid] % MOD);
                a[j + k] = x + y >= MOD ? x + y - MOD : x + y;
                a[j + k + mid] = x - y < 0 ? x - y + MOD : x - y;
            }
        }
    }
    if (type == -1) {
        long long inv_lim = qpow(lim, MOD - 2);
        for (int i = 0; i < lim; ++i) a[i] = (int)(a[i] * inv_lim % MOD);
    }
}

Poly poly_mul(Poly a, Poly b) {
    int need = (int)a.size() + (int)b.size() - 1;
    int lim = 1;
    while (lim < need) lim <<= 1;
    a.resize(lim, 0);
    b.resize(lim, 0);
    auto rev = make_rev(lim);
    ntt(a, lim, 1, rev);
    ntt(b, lim, 1, rev);
    for (int i = 0; i < lim; ++i) a[i] = (int)(1LL * a[i] * b[i] % MOD);
    ntt(a, lim, -1, rev);
    a.resize(need);
    return a;
}

Poly poly_inv(const Poly& a, int n) {
    Poly b(1, (int)qpow(a[0], MOD - 2));
    for (int len = 2; len < (n << 1); len <<= 1) {
        int lim = len << 1;
        Poly f(lim, 0), g(lim, 0);
        int up = min((int)a.size(), len);
        for (int i = 0; i < up; ++i) f[i] = a[i];
        for (int i = 0; i < (int)b.size(); ++i) g[i] = b[i];
        auto rev = make_rev(lim);
        ntt(f, lim, 1, rev);
        ntt(g, lim, 1, rev);
        for (int i = 0; i < lim; ++i) {
            long long t = (2 - 1LL * f[i] * g[i] % MOD + MOD) % MOD;
            g[i] = (int)(1LL * g[i] * t % MOD);
        }
        ntt(g, lim, -1, rev);
        b.assign(g.begin(), g.begin() + len);
    }
    b.resize(n);
    return b;
}

Poly poly_sqrt(const Poly& a, int n) {
    Poly b(1, 1); // 题目保证 a[0] = 1；一般情况用 Cipolla 求二次剩余
    for (int len = 2; len < (n << 1); len <<= 1) {
        Poly inv_b = poly_inv(b, len);
        Poly sub_a(a.begin(), a.begin() + min((int)a.size(), len));
        Poly prod = poly_mul(sub_a, inv_b);
        b.resize(len, 0);
        for (int i = 0; i < len; ++i) {
            int pi = (i < (int)prod.size()) ? prod[i] : 0;
            b[i] = (int)(1LL * (b[i] + pi) % MOD * INV2 % MOD);
        }
    }
    b.resize(n);
    return b;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    Poly a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    Poly res = poly_sqrt(a, n);
    for (int i = 0; i < n; ++i)
        cout << res[i] << (i + 1 == n ? '\n' : ' ');
    return 0;
}''',
    explain=[
        ("Poly inv_b = poly_inv(b, len)", "牛顿迭代需要的是当前近似解 B_0 的模 x^len 逆元，直接复用 poly_inv。"),
        ("Poly sub_a(a.begin(), a.begin() + min((int)a.size(), len))", "只截断 A 的前 len 项参与卷积，避免把全长 n 的 A 带入小 len 轮次退化为 O(n log^2 n)。"),
        ("(b[i] + pi) % MOD * INV2 % MOD", "对应 (B_0 + A * B_0^{-1}) / 2，逐项精确更新模 x^len 平方根。"),
    ],
    pitfalls=[
        "若在每轮直接用未截断的整条 <code>a</code> 与 <code>inv_b</code> 做 <code>poly_mul</code>，每轮 NTT 长度都会变成 <code>2n</code>，复杂度退化为 O(n log<sup>2</sup> n) 导致 TLE！务必先截取 <code>a</code> 的前 <code>len</code> 项。",
        "若遇到加强版（a<sub>0</sub> &ne; 1），需先调用第 46 节的 Cipolla 算法求出满足 r<sup>2</sup> &equiv; a<sub>0</sub> (mod 998244353) 的较小解作为 <code>b[0]</code>。",
    ],
)

LESSONS = [LESSON(
    58, "多项式进阶与线性规划（多项式求逆 / ln·exp 与单纯形法）",
    "掌握倍增牛顿迭代实现 O(n log n) 多项式求逆、ln、exp 与开根全家桶，以及线性规划强对偶转化与稀疏单纯形法转轴求解。",
    90, ["多项式求逆", "多项式ln/exp", "牛顿迭代", "单纯形法"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：多项式求逆 / 对数指数函数 / 单纯形法", "《算法导论》第 29 章 线性规划"],
)]
