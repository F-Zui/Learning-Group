# -*- coding: utf-8 -*-
"""第 48 节 · 数论分块、狄利克雷卷积与莫比乌斯反演"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "高阶数论求和题中，最常见的两大障碍是「下取整商式 ∑ ⌊n/i⌋ 枚举太慢」和「带 [gcd(i, j) = 1] 条件的计数没法直接拆开」。"
    "本节把这两块拼图彻底接上：先用<b>数论分块</b>把含 ⌊n/i⌋ 的和式从 O(n) 降到 O(√n)；"
    "再引入<b>狄利克雷卷积</b>与<b>莫比乌斯函数 μ</b>，通过恒等式 [gcd(i, j) = 1] = ∑<sub>d|gcd(i,j)</sub> μ(d) "
    "和交换求和顺序，把整类 GCD 计数题统一化归为数论分块。"
))
SEC.append(Q(
    "莫比乌斯反演把「互质约束」拆成「倍数之和」，交换求和顺序后立刻露出 ⌊n/d⌋·⌊m/d⌋，最后交给数论分块在 O(√n) 内收割。"
))

# ================================================================ 主题 1：数论分块
SEC.append(INTRO(
    "数论分块（整除分块）：O(√n) 计算含 ⌊n/i⌋ 的和式",
    what=[
        P("对正整数 n，当 i 从 1 遍历到 n 时，商 <b>⌊n / i⌋</b> 并非逐个变化，而是呈现出若干段连续的「常数平台」——"
          "把商值相同的连续下标打包成一个区间块 [l, r] 一次性累加，就叫做<b>数论分块</b>。"),
    ],
    can=[L([
        "任意形如 ∑<sub>i=1..n</sub> f(i) · ⌊n / i⌋ 的和式，只要能 O(1) 求出 f 的前缀和 S(r) − S(l − 1)，总计算时间从 O(n) 骤降至 <b>O(√n)</b>；",
        "轻松扩展到二维乃至高维：含 ⌊n / i⌋ 与 ⌊m / i⌋ 时，取右端点 <b>r = min(n / (n / l), m / (m / l))</b>，总块数仍不超过 <b>2(√n + √m)</b>；",
        "是莫比乌斯反演、杜教筛以及各类余数求和题的必备底层引擎。",
    ])],
    frame=[
        C(r'''// 一维数论分块：计算 sum_{i=1..n} f(i) * (n / i)
long long ans = 0;
for (long long l = 1, r; l <= n; l = r + 1) {
    long long v = n / l;
    r = n / v;                               // 使 n / r == v 的最大右端点
    ans += (pre_f(r) - pre_f(l - 1)) * v;
}

// 二维数论分块：计算 sum_{i=1..min(n,m)} g(i) * (n / i) * (m / i)
long long lim = min(n, m);
for (long long l = 1, r; l <= lim; l = r + 1) {
    r = min(n / (n / l), m / (m / l));       // 两个商同时保持不变的最大右端点
    ans += (pre_g(r) - pre_g(l - 1)) * (n / l) * (m / l);
}''', "一维与二维数论分块核心骨架"),
        DIAG("rangebars", cap="n = 12 时 ⌊12 / i⌋ 的全部 6 个常数块（r = 12 / (12 / l)）",
             n=12, hi_label="商值块",
             items=[
                 ("商=12", 1, 1, "12"),
                 ("商=6", 2, 2, "6"),
                 ("商=4", 3, 3, "4"),
                 ("商=3", 4, 4, "3"),
                 ("商=2", 5, 6, "2"),
                 ("商=1", 7, 12, "1"),
             ],
             note="前 4 块各宽 1，后 2 块明显拉宽；n = 12 仅 6 块，远小于 12，且满足 6 ≤ 2√12 ≈ 6.93"),
    ],
    cover="覆盖：数论分块概念 / 一二维骨架 / 块分布图示",
    think=[
        ("在求 ∑_{i=1..n} ⌊k / i⌋ 且可能出现 n > k 时，如果照抄 r = k / (k / l) 会发生什么？",
         "结论：当 l &gt; k 时，<code>k / l == 0</code>，紧接着算 <code>k / (k / l)</code> 会触发除零错误（RE / SIGFPE）！理由：超过 k 之后所有项的商 ⌊k / i⌋ 全为 0，这一段应直接截断循环上界为 <code>lim = min(n, k)</code>（或在循环内判 <code>if (k / l == 0) r = n; else r = min(n, k / (k / l));</code>）。常见错路：没把 r 与上界 n 取 min，导致最后一块越界累加超过 n 的部分。"),
    ],
))

SEC.append(DERIVE(
    "数论分块核心推导：右端点公式 r = ⌊n / ⌊n / l⌋⌋ 与块数上界 2√n",
    [P("问题：已知左端点 l，为什么右端点恰好是 ⌊n / ⌊n / l⌋⌋ 而不是别的数？全区间最多分成多少块？")],
    [("① 右端点的充要证明",
      [P("记 v = ⌊n / l⌋（v ≥ 1）。显然对任意 i ≥ l，⌊n / i⌋ 单调不增，因此 ⌊n / i⌋ = v 等价于 ⌊n / i⌋ ≥ v，"
         "也就是 i · v ≤ n，即 <b>i ≤ ⌊n / v⌋ = ⌊n / ⌊n / l⌋⌋</b>。"
         "所以使商仍等于 v 的最大整数右端点必为 <b>r = ⌊n / ⌊n / l⌋⌋</b>。")],
      [P("验证：n = 12, l = 5 时，v = ⌊12 / 5⌋ = 2，r = ⌊12 / 2⌋ = 6；检查 i = 6 时 ⌊12 / 6⌋ = 2，i = 7 时 ⌊12 / 7⌋ = 1 ≠ 2，严丝合缝。")]),
     ("② 块数上界 2√n",
      [P("按 i 与 √n 的大小把 [1, n] 劈成两半："
         "第一部分 i ≤ ⌊√n⌋，下标本身最多只有 ⌊√n⌋ 个，至多产生 ⌊√n⌋ 种不同的商；"
         "第二部分 i &gt; ⌊√n⌋，此时商 ⌊n / i⌋ &lt; √n，商的取值只落在 [1, ⌊√n⌋] 内，也至多产生 ⌊√n⌋ 种不同的值。"
         "两部分合并，总块数严格不超过 <b>2⌊√n⌋</b>。")],
      [P("验证：n = 10<sup>9</sup> 时 2√n ≈ 63245，哪怕有几万组小规模询问也能毫秒级完成。")])],
    [P("结论：数论分块每块右端点 r = ⌊n / ⌊n / l⌋⌋ 精确无误差，总循环次数 ≤ 2√n；二维同时分块总循环次数 ≤ 2(√n + √m)。")],
    cover="覆盖：右端点证明 / 2√n 块数上界",
))

SEC.append(WALK(
    "数论分块落地：余数求和",
    [P('例题 · [CQOI2007] 余数求和 · '
       '<a href="https://www.luogu.com.cn/problem/P2261" target="_blank" rel="noopener">洛谷 P2261</a> '
       '<span class="badge diff">提高+/省选-</span> —— '
       '给定正整数 n, k（1 ≤ n, k ≤ 10<sup>9</sup>），求 ∑<sub>i=1..n</sub> (k mod i)。')],
    [("① 取模化商与截断上界",
      [C(r'''// k mod i = k - i * floor(k / i)
// 原式 = n * k - sum_{i=1..min(n, k)} i * floor(k / i)
long long ans = n * k;
long long lim = min(n, k);
for (long long l = 1, r; l <= lim; l = r + 1) {
    long long v = k / l;
    r = min(lim, k / v);
    long long sum_i = (l + r) * (r - l + 1) / 2;
    ans -= sum_i * v;
}''', "步骤 1：化模为商 + 等差求和")],
      [P("当 i &gt; k 时 k mod i = k，减去项 i·⌊k/i⌋ = 0，因此直接把循环上界截断在 <code>min(n, k)</code> 既避开了除零又减少了无用分支。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long n, k;
    if (!(cin >> n >> k)) return 0;
    long long ans = n * k;
    long long lim = min(n, k);
    for (long long l = 1, r; l <= lim; l = r + 1) {
        long long v = k / l;
        r = min(lim, k / v);
        long long sum_i = (l + r) * (r - l + 1) / 2;
        ans -= sum_i * v;
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P2261）")],
      [P("n, k ≤ 10<sup>9</sup> 时 n·k ≤ 10<sup>18</sup>，<code>(l + r) * (r - l + 1) / 2</code> 最大不超过 5×10<sup>17</sup>，全程 <code>long long</code> 安全无溢出，时间 O(√k)。")])],
    [P("竞赛用法：凡是见到 ∑ (k mod i) 立刻展开成 n·k − ∑ i·⌊k/i⌋；凡是见到上界 n 与分子 k 不一致，一定给 <code>r</code> 套上 <code>min(lim, ...)</code>。")],
    cover="覆盖：洛谷 P2261 / 一维数论分块实战",
    tags=["模型：余数求和与整除分块", "O(√k)", "坑：n>k 除零与上界截断"],
    think=[
        ("在计算等差数列和 (l + r) * (r - l + 1) / 2 时，如果 n, k 放宽到 10^10，这段代码哪一行会先溢出？",
         "结论：<code>n * k</code> 与 <code>(l + r) * (r - l + 1)</code> 都会超过 64 位有符号整数上限 9.22×10<sup>18</sup> 导致溢出 WA。理由：10<sup>10</sup> × 10<sup>10</sup> = 10<sup>20</sup> &gt; 2<sup>63</sup> − 1；即使结果要取模，除以 2 也不能直接把分子取模后再除 2，而应先判奇偶把偶数项除以 2 再取模（或使用 <code>__int128</code> 中间计算）。常见错路：直接写成 <code>(l + r) % mod * (r - l + 1) % mod / 2</code>，把取模后的奇数除以 2 算错。"),
    ],
))

# ================================================================ 主题 2：狄利克雷卷积与莫比乌斯反演
SEC.append(INTRO(
    "狄利克雷卷积与莫比乌斯反演：把 [gcd = 1] 拆成倍数求和",
    what=[
        P("对两个数论函数 f, g，定义它们的<b>狄利克雷卷积</b>为 <b>(f * g)(n) = ∑<sub>d | n</sub> f(d) g(n / d)</b>。"
          "该运算满足交换律、结合律、分配律，单位元为 <b>ε(n) = [n = 1]</b>，且两个积性函数的卷积仍是积性函数。"),
        P("定义<b>莫比乌斯函数 μ(n)</b>：μ(1) = 1；若 n 含平方质因子（∃ p<sup>2</sup> | n）则 μ(n) = 0；"
          "若 n = p<sub>1</sub>p<sub>2</sub>…p<sub>k</sub> 为 k 个互异质数之积，则 <b>μ(n) = (−1)<sup>k</sup></b>。"),
    ],
    can=[L([
        "最核心恒等式：<b>μ * 1 = ε</b>，展开即 <b>∑<sub>d | n</sub> μ(d) = [n = 1]</b>，据此可把任意 <code>[gcd(i, j) = 1]</code> 直接替换成 ∑<sub>d | gcd(i, j)</sub> μ(d)；",
        "莫比乌斯反演定理：<b>f = g * 1 ⇔ g = f * μ</b>（约数形式），以及倍数形式 F(n) = ∑<sub>n|d</sub> G(d) ⇔ G(n) = ∑<sub>n|d</sub> μ(d/n) F(d)；",
        "μ 是积性函数，线性筛在 <b>O(N)</b> 时间内同时求出 μ(1..N) 及前缀和 sum<sub>μ</sub>，配合二维数论分块单次询问 <b>O(√N)</b>。",
    ])],
    frame=[
        C(r'''// 线性筛求莫比乌斯函数 mu[1..N] 与前缀和 sum_mu[1..N]
mu[1] = 1;
for (int i = 2; i <= N; ++i) {
    if (!vis[i]) { primes.push_back(i); mu[i] = -1; }
    for (int p : primes) {
        if (1LL * i * p > N) break;
        vis[i * p] = true;
        if (i % p == 0) { mu[i * p] = 0; break; } // 含平方因子 p^2
        mu[i * p] = -mu[i];                       // 多一个互异质因子，符号翻转
    }
}
for (int i = 1; i <= N; ++i) sum_mu[i] = sum_mu[i - 1] + mu[i];''', "线性筛 μ 与前缀和骨架"),
        T(["常见数论函数", "定义与性质"], [
            ["ε(n) = [n = 1]", "狄利克雷卷积单位元，完全积性"],
            ["1(n) = 1", "常函数，完全积性"],
            ["id(n) = n", "恒等函数，完全积性"],
            ["φ(n) / μ(n)", "欧拉函数 / 莫比乌斯函数，均为积性函数"],
            ["d(n) / σ(n)", "约数个数 d = 1 * 1 / 约数和 σ = id * 1，均为积性函数"],
        ]),
        DIAG("compare", cap="常用狄利克雷卷积恒等式 vs 两种莫比乌斯反演形式",
             left=("五大高频卷积恒等式", [
                 "μ * 1 = ε  ⇔  ∑_{d|n} μ(d) = [n=1]",
                 "φ * 1 = id ⇔  ∑_{d|n} φ(d) = n",
                 "μ * id = φ ⇔  ∑_{d|n} μ(d)·(n/d) = φ(n)",
                 "1 * 1 = d  （约数个数函数）",
                 "id * 1 = σ （约数和函数）",
             ]),
             right=("莫比乌斯反演两种形态", [
                 "约数形式：f(n)=∑_{d|n} g(d) ⇔ g(n)=∑_{d|n} μ(d) f(n/d)",
                 "倍数形式：F(n)=∑_{n|d} G(d) ⇔ G(n)=∑_{n|d} μ(d/n) F(d)",
                 "实战捷径：直接把 [gcd=1] 换成 ∑_{d|gcd} μ(d) 再交换求和",
             ])),
    ],
    cover="覆盖：狄利克雷卷积 / μ 线性筛 / 五大恒等式与反演形式",
    think=[
        ("既然有公式 f = g * 1 ⇔ g = f * μ，实战中更推荐背反演公式套用，还是直接用 [n = 1] = ∑_{d|n} μ(d) 推式子？",
         "结论：绝大多数题直接代换 <code>[gcd(i, j) = 1] = ∑_{d | gcd(i, j)} μ(d)</code> 再交换求和顺序更直观、更不易出错。理由：直接代换无需绞尽脑汁去构造辅助函数 f 和 g，只需把原条件机械地写成艾弗森括号，再把 d 提到最外层枚举其倍数，整个化简过程纯代数变形；而卷积形式 f * μ 特别适合化简多层嵌套函数（如配合 φ * 1 = id 和杜教筛）。常见错路：硬套倍数反演却搞混了 F(d) 与 G(d) 谁是「恰好等于 d」谁是「d 的倍数」。"),
    ],
))

SEC.append(DERIVE(
    "莫比乌斯核心推导：μ * 1 = ε 的证明与 GCD 计数化简通法",
    [P("问题：为什么 ∑<sub>d|n</sub> μ(d) 只在 n = 1 时为 1、其余全为 0？如何把 ∑<sub>i=1..n</sub> ∑<sub>j=1..m</sub> [gcd(i, j) = k] 一步步化成 O(√n) 可算的式子？")],
    [("① 证明 ∑_{d|n} μ(d) = [n = 1]",
      [P("当 n = 1 时，唯一约数是 1，和为 μ(1) = 1。当 n &gt; 1 时，设 n 有 s ≥ 1 个互异质因子 p<sub>1</sub>, …, p<sub>s</sub>。"
         "任何含平方因子的约数 d 都有 μ(d) = 0，因此只有从 s 个质因子中任选 r 个（0 ≤ r ≤ s）乘出的无平方因子约数贡献 (−1)<sup>r</sup>。"),
       P("由二项式定理，总和为 <b>∑<sub>r=0..s</sub> C(s, r) (−1)<sup>r</sup> = (1 − 1)<sup>s</sup> = 0</b>！由此立刻推出 f = g * 1 ⇒ f * μ = g * (1 * μ) = g * ε = g。")],
      [P("验证：n = 12 = 2<sup>2</sup>×3，所有约数的 μ 值为 μ(1)=1, μ(2)=-1, μ(3)=-1, μ(4)=0, μ(6)=1, μ(12)=0，总和 1 − 1 − 1 + 0 + 1 + 0 = 0。")]),
     ("② 标准化简 ∑_{i=1..n} ∑_{j=1..m} [gcd(i, j) = k]",
      [P("第一步：把 i, j 同除以 k，记 n' = ⌊n / k⌋，m' = ⌊m / k⌋，原式等于 "
         "<b>∑<sub>i=1..n'</sub> ∑<sub>j=1..m'</sub> [gcd(i, j) = 1]</b>。"),
       P("第二步：代换 [gcd(i, j) = 1] = ∑<sub>d | gcd(i, j)</sub> μ(d)，并把 d 交换到最外层——在 [1, n'] 中 d 的倍数恰有 ⌊n' / d⌋ 个，在 [1, m'] 中恰有 ⌊m' / d⌋ 个，于是得："
         "<b>∑<sub>d=1..min(n', m')</sub> μ(d) · ⌊n' / d⌋ · ⌊m' / d⌋</b>。")],
      [P("验证：取 n = 4, m = 4, k = 1。d = 1..4 依次算 μ(1)·4·4 + μ(2)·2·2 + μ(3)·1·1 + μ(4)·1·1 = 16 − 4 − 1 + 0 = 11。"
         "手数 4×4 对中不互质的是 (2,2),(2,4),(4,2),(4,4),(3,3) 共 5 对，16 − 5 = 11，完全吻合！")])],
    [P("结论：任意矩形内 gcd(i, j) = k 的数对计数都能化成 ∑<sub>d</sub> μ(d) ⌊n/(kd)⌋ ⌊m/(kd)⌋，预处理 μ 前缀和后单次询问只需 O(√n) 二维数论分块。")],
    cover="覆盖：μ*1=ε 证明 / GCD 计数标准交换求和推导",
))

SEC.append(WALK(
    "莫比乌斯反演落地：二维矩形内的 GCD 计数",
    [P('例题 · [HAOI2011] Problem b · '
       '<a href="https://www.luogu.com.cn/problem/P2522" target="_blank" rel="noopener">洛谷 P2522</a> '
       '<span class="badge diff">省选/NOI-</span> —— '
       'n ≤ 5×10<sup>4</sup> 组询问，每组给 a, b, c, d, k（1 ≤ a ≤ b ≤ 5×10<sup>4</sup>，1 ≤ c ≤ d ≤ 5×10<sup>4</sup>，1 ≤ k ≤ 5×10<sup>4</sup>），'
       '求满足 a ≤ x ≤ b、c ≤ y ≤ d 且 gcd(x, y) = k 的整数对 (x, y) 个数。')],
    [("① 二维容斥拆前缀矩形 + 二维数论分块",
      [C(r'''long long calc(int n, int m, int k) {
    n /= k; m /= k;
    int lim = min(n, m);
    long long res = 0;
    for (int l = 1, r; l <= lim; l = r + 1) {
        r = min(n / (n / l), m / (m / l));
        res += 1LL * (sum_mu[r] - sum_mu[l - 1]) * (n / l) * (m / l);
    }
    return res;
}
// 答案 = calc(b, d, k) - calc(a - 1, d, k) - calc(b, c - 1, k) + calc(a - 1, c - 1, k)''', "步骤 1：二维分块 + 容斥")],
      [P("注意当 <code>a - 1 &lt; k</code> 时 <code>n /= k</code> 为 0，<code>lim = 0</code>，循环不会执行并安全返回 0，不会触发除零。"),
       DIAG("flow", cap="莫比乌斯反演解题四步标准流水线", items=[
           "二维容斥把 [a,b]×[c,d] 拆成 4 个 [1,n]×[1,m] 前缀查询",
           {"c": "[gcd(i, j) == 1] -> sum_{d | gcd(i, j)} mu[d]", "t": "同除 k 后用 μ*1=ε 展开互质条件"},
           "交换求和顺序：sum_{d=1..lim} mu[d] * (n/d) * (m/d)",
           {"c": "r = min(n / (n / l), m / (m / l));", "t": "配合 sum_mu 前缀和做 O(√n) 二维数论分块"},
       ])]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 50000;
int mu[MAXN + 5], sum_mu[MAXN + 5];
bool vis[MAXN + 5];
vector<int> primes;

void sieve() {
    mu[1] = 1;
    for (int i = 2; i <= MAXN; ++i) {
        if (!vis[i]) {
            primes.push_back(i);
            mu[i] = -1;
        }
        for (int p : primes) {
            if (1LL * i * p > MAXN) break;
            vis[i * p] = true;
            if (i % p == 0) {
                mu[i * p] = 0;
                break;
            }
            mu[i * p] = -mu[i];
        }
    }
    for (int i = 1; i <= MAXN; ++i) sum_mu[i] = sum_mu[i - 1] + mu[i];
}

long long calc(int n, int m, int k) {
    n /= k; m /= k;
    int lim = min(n, m);
    long long res = 0;
    for (int l = 1, r; l <= lim; l = r + 1) {
        r = min(n / (n / l), m / (m / l));
        res += 1LL * (sum_mu[r] - sum_mu[l - 1]) * (n / l) * (m / l);
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    sieve();
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int a, b, c, d, k;
        cin >> a >> b >> c >> d >> k;
        long long ans = calc(b, d, k) - calc(a - 1, d, k)
                      - calc(b, c - 1, k) + calc(a - 1, c - 1, k);
        cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P2522）")],
      [P("线性筛 O(5×10<sup>4</sup>)，5×10<sup>4</sup> 组询问每组 4 次分块（每块至多约 450 步），总运行时间约 200 ms。")])],
    [P("竞赛用法：见到区间 [a, b] × [c, d] 的双变量计数先做二维差分容斥成前缀矩形；见到 <code>[gcd = k]</code> 直接同除以 k 转 <code>[gcd = 1]</code>，再上 μ 展开与二维分块。")],
    cover="覆盖：洛谷 P2522 / 二维容斥 + 莫比乌斯反演",
    tags=["模型：莫比乌斯反演 + 二维分块", "O(N + T√N)", "坑：乘法转 long long"],
    think=[
        ("在 calc 函数里，(sum_mu[r] - sum_mu[l - 1]) * (n / l) * (m / l) 为什么前面必须乘 1LL？",
         "结论：不乘 1LL 时三个 <code>int</code> 相乘会溢出 32 位有符号整数上限 2.14×10<sup>9</sup> 导致 WA。理由：本题 n, m ≤ 5×10<sup>4</sup>，仅 (n / l) * (m / l) 在 l = 1 时就达到 2.5×10<sup>9</sup>，已经超出 <code>int</code> 范围；更何况前面还要乘上可能为负的 μ 区间和。常见错路：只把 <code>res</code> 声明成 <code>long long</code>，却忘记右边三个 <code>int</code> 表达式先按 32 位运算完才隐式转成 64 位。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（线性筛 μ 漏写 mu[1] = 1）：</b>如果不初始化 <code>mu[1] = 1</code>，所有合数递推出来的 μ 都是错误的，整题全挂。",
    "<b>错 2（二维分块右端点忘取 min 或上界除零）：</b>两个商 <code>n / (n / l)</code> 与 <code>m / (m / l)</code> 必须取较小值；若循环上界超过 <code>min(n, m)</code> 会触发 <code>/ 0</code> RE。",
    "<b>错 3（交换求和与枚举 T = p·d 时忘记整除边界）：</b>像 YY 的 GCD 这类双层求和合并为单一变量 T = p·d 后，必须保证每个质数 p 的倍数枚举步长准确且不越界 <code>MAXN</code>。",
    "<b>错 4（三项 int 连乘溢出）：</b><code>(n / l) * (m / l)</code> 在 n, m ≥ 5×10<sup>4</sup> 时必爆 <code>int</code>，必须开头加 <code>1LL *</code>。",
]))

SEC.append(REPRO(
    "关闭页面，从头推一遍 ∑<sub>i=1..n</sub> ∑<sub>j=1..m</sub> [gcd(i, j) = k] 与 ∑<sub>i=1..n</sub> ∑<sub>j=1..m</sub> [gcd(i, j) ∈ Prime] 的莫比乌斯反演式子，再默写线性筛与分块代码。",
    "用 n, m ≤ 50 的双层暴力 <code>std::gcd</code> 对拍验证 P2522 与 P2257 的化简公式。",
))

M = MATH("数学补给：莫比乌斯反演常用二级技巧——枚举积 T = p·d", [
    P("当原式同时出现外层条件（如 gcd 为质数、或带权值 gcd(i, j)）与内层莫比乌斯展开时，常常得到双层和式 "
      "<b>∑<sub>g</sub> f(g) ∑<sub>d</sub> μ(d) ⌊n / (gd)⌋ ⌊m / (gd)⌋</b>。"
      "如果直接对外层 g 暴力枚举再对内层 d 分块，复杂度仍是 O(n√n)。"),
    P("核心破局法是令 <b>T = g · d</b>，把内外两层求和合并为对 T 的单层枚举："
      "<b>∑<sub>T=1..min(n,m)</sub> ⌊n / T⌋ ⌊m / T⌋ · (∑<sub>g | T</sub> f(g) μ(T / g))</b>！"
      "括号里的 <b>(f * μ)(T)</b> 只与 T 有关而与询问 (n, m) 无关，预处理其前缀和后，每组询问立刻降回 <b>O(√n)</b>！这正是下题 CH2（YY 的 GCD）的精髓。"),
])

CHECK = [
    "能手证数论分块右端点 r = ⌊n / ⌊n / l⌋⌋ 与块数上界 2√n，并熟练处理 n > k 时的除零边界。",
    "能默写线性筛 μ、五大狄利克雷卷积恒等式，以及把 [gcd = 1] 展开交换求和的完整步骤。",
    "遇到双层和式 ∑_g ∑_d 能主动想到令 T = g·d 合并卷积并预处理前缀和，把每组查询压回 O(√n)。",
]

CH1 = CH(
    "[POI 2007] ZAP-Queries", "P3455", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P3455",
    [P("n ≤ 5×10<sup>4</sup> 组询问，每组给三个正整数 a, b, d（1 ≤ d ≤ a, b ≤ 5×10<sup>4</sup>），"
       "求满足 1 ≤ x ≤ a、1 ≤ y ≤ b 且 gcd(x, y) = d 的有序整数对 (x, y) 个数。")],
    sample="输入：\n2\n4 5 2\n6 4 3\n\n输出：\n3\n2",
    hint=[
        "本题是 P2522 不需要二维容斥的直接前缀版本：直接令 a' = ⌊a / d⌋，b' = ⌊b / d⌋。",
        "预处理 μ(1..50000) 前缀和后，每组询问做一次二维数论分块即可。",
    ],
    idea=[
        "方程 gcd(x, y) = d 等价于 x = d·x', y = d·y' 且 gcd(x', y') = 1，其中 1 ≤ x' ≤ ⌊a/d⌋，1 ≤ y' ≤ ⌊b/d⌋。",
        "套用本节推导式：ans = ∑<sub>t=1..min(a', b')</sub> μ(t) · ⌊a' / t⌋ · ⌊b' / t⌋。",
        "线性筛预处理 μ 前缀和 O(N)，每组询问二维数论分块 O(√N)，总复杂度 O(N + n√N)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 50000;
int mu[MAXN + 5], sum_mu[MAXN + 5];
bool vis[MAXN + 5];
vector<int> primes;

void sieve() {
    mu[1] = 1;
    for (int i = 2; i <= MAXN; ++i) {
        if (!vis[i]) {
            primes.push_back(i);
            mu[i] = -1;
        }
        for (int p : primes) {
            if (1LL * i * p > MAXN) break;
            vis[i * p] = true;
            if (i % p == 0) {
                mu[i * p] = 0;
                break;
            }
            mu[i * p] = -mu[i];
        }
    }
    for (int i = 1; i <= MAXN; ++i) sum_mu[i] = sum_mu[i - 1] + mu[i];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    sieve();
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int a, b, d;
        cin >> a >> b >> d;
        a /= d; b /= d;
        int lim = min(a, b);
        long long ans = 0;
        for (int l = 1, r; l <= lim; l = r + 1) {
            r = min(a / (a / l), b / (b / l));
            ans += 1LL * (sum_mu[r] - sum_mu[l - 1]) * (a / l) * (b / l);
        }
        cout << ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("a /= d; b /= d;", "把 gcd(x, y) = d 规约到 gcd(x', y') = 1"),
        ("r = min(a / (a / l), b / (b / l));", "保证块内 a / t 与 b / t 同时为常数，每次跳过整段区间"),
    ],
    pitfalls=[
        "<code>(a / l) * (b / l)</code> 同样会超过 32 位 <code>int</code>，必须乘 <code>1LL</code>。",
        "不要把循环变量 <code>l</code> 写成 <code>r</code> 更新顺序错位，固定用 <code>for (int l = 1, r; l <= lim; l = r + 1)</code>。",
    ],
)

CH2 = CH(
    "YY 的 GCD", "P2257", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P2257",
    [P("T ≤ 10<sup>4</sup> 组询问，每组给正整数 N, M（1 ≤ N, M ≤ 10<sup>7</sup>），"
       "求满足 1 ≤ x ≤ N、1 ≤ y ≤ M 且 gcd(x, y) 为质数的数对 (x, y) 个数。")],
    sample="输入：\n2\n10 10\n100 100\n\n输出：\n30\n2791",
    hint=[
        "先枚举质数 p 写出 ∑<sub>p ∈ Prime</sub> ∑<sub>d=1..min(N,M)/p</sub> μ(d) ⌊N / (pd)⌋ ⌊M / (pd)⌋，这还是太慢。",
        "按「数学补给」的方法令 T = p · d，交换求和顺序把括号里只依赖 T 的函数 F(T) = ∑<sub>p|T, p∈Prime</sub> μ(T / p) 预处理成前缀和！",
    ],
    idea=[
        "设 gcd(x, y) = p（p 为质数），展开得 ∑<sub>p</sub> ∑<sub>d</sub> μ(d) ⌊N / (pd)⌋ ⌊M / (pd)⌋。",
        "令 T = p · d 换元得 ∑<sub>T=1..min(N, M)</sub> ⌊N / T⌋ ⌊M / T⌋ · F(T)，其中 F(T) = ∑<sub>p | T, p ∈ Prime</sub> μ(T / p)。",
        "预处理 F(T)：线性筛求出质数表与 μ(1..10<sup>7</sup>) 后，对每个质数 p 枚举其倍数 T = p · d，执行 <code>F[p * d] += mu[d]</code>（调和级数质数和复杂度 O(N log log N)），再对 F 做前缀和；每组询问 O(√N) 二维数论分块。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 10000000;
signed char mu[MAXN + 5];
bool vis[MAXN + 5];
int primes[700000], pcnt = 0;
long long sumF[MAXN + 5];

void init() {
    mu[1] = 1;
    for (int i = 2; i <= MAXN; ++i) {
        if (!vis[i]) {
            primes[pcnt++] = i;
            mu[i] = -1;
        }
        for (int j = 0; j < pcnt; ++j) {
            int p = primes[j];
            if (1LL * i * p > MAXN) break;
            vis[i * p] = true;
            if (i % p == 0) {
                mu[i * p] = 0;
                break;
            }
            mu[i * p] = -mu[i];
        }
    }
    // 枚举质数 p 与倍数 d，直接把 mu[d] 累加到 sumF[p * d]（先存 F 再就地前缀和）
    for (int j = 0; j < pcnt; ++j) {
        int p = primes[j];
        for (int d = 1; 1LL * p * d <= MAXN; ++d) {
            sumF[p * d] += mu[d];
        }
    }
    for (int i = 1; i <= MAXN; ++i) sumF[i] += sumF[i - 1];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    init();
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n, m;
        cin >> n >> m;
        int lim = min(n, m);
        long long ans = 0;
        for (int l = 1, r; l <= lim; l = r + 1) {
            r = min(n / (n / l), m / (m / l));
            ans += (sumF[r] - sumF[l - 1]) * (n / l) * (m / l);
        }
        cout << ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("signed char mu[MAXN + 5]", "10^7 规模下把 μ 压成 1 字节并把 F 就地转前缀和 sumF，内存仅约 100 MB"),
        ("sumF[p * d] += mu[d]", "按质数 p 枚举倍数累加 F(T) = ∑_{p|T} μ(T/p)，时间 O(N log log N) 约 0.25s"),
        ("(sumF[r] - sumF[l - 1]) * (n / l) * (m / l)", "sumF 已是 long long，整段运算自动提升为 64 位无溢出"),
    ],
    pitfalls=[
        "N = 10<sup>7</sup> 时如果同时开 <code>int mu</code>、<code>int F</code>、<code>long long sumF</code>、<code>vector&lt;int&gt; primes</code> 很容易超 128 MB 空间限制；把 <code>mu</code> 改成 <code>signed char</code> 且让 <code>F</code> 原地做前缀和最省内存。",
        "不要在内层循环里写 <code>p * d <= MAXN</code> 的 32 位乘法（当 p ≈ 10<sup>7</sup>, d = 2 时可能接近上限，更大 N 会溢出），写 <code>1LL * p * d <= MAXN</code> 或 <code>d <= MAXN / p</code> 更安全。",
    ],
)

LESSONS = [LESSON(
    48, "数论分块、狄利克雷卷积与莫比乌斯反演",
    "掌握 O(√n) 一维与二维数论分块、狄利克雷卷积恒等式与莫比乌斯反演标准交换求和套路。",
    85, ["数论分块", "狄利克雷卷积", "莫比乌斯反演"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：数论分块 / 莫比乌斯反演", "《算法竞赛进阶指南》数论章节"],
)]
