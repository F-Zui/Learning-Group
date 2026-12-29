# -*- coding: utf-8 -*-
"""第 43 节 · 欧拉函数、线性求逆元与扩展欧拉定理"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("从本节起进入数论核心进阶。围绕模运算的三个高频刚需——<b>统计互质个数</b>、<b>批量求模意义下的乘法逆元</b>、<b>对超大指数降幂</b>——我们依次展开三个紧密衔接的工具：欧拉函数 φ(n) 及其线性筛、1..n 线性递推与离线前缀积逆元、以及不要求底数与模数互质的扩展欧拉定理。"))
SEC.append(Q("欧拉函数是积性函数可 O(n) 线性筛出；批量逆元可用递推或前缀积压到 O(n)；扩展欧拉定理彻底消除了底数与模数互质的前提，把 10²⁰⁰⁰⁰⁰⁰⁰ 级指数瞬间降到 2φ(m) 以内。"))

# ================================================================ 主题 1：欧拉函数与线性筛
SEC.append(INTRO(
    "欧拉函数 φ(n)：定义、计算公式与线性筛",
    what=[P("对正整数 n，<b>欧拉函数 φ(n)</b> 定义为 1 到 n 中与 n 互质的正整数个数。若 n 的唯一分解为 n = p_1^{k_1} p_2^{k_2} … p_r^{k_r}，则由容斥可得 <code>φ(n) = n · ∏(1 - 1/p_i)</code>。欧拉函数是典型的<b>积性函数</b>：当 gcd(a, b) = 1 时，恒有 <code>φ(a · b) = φ(a) · φ(b)</code>。")],
    can=[L(["单点求解：试除分解质因数，O(√n) 计算任意 n ≤ 10¹² 的 φ(n)；",
            "批量求解：在欧拉筛（线性筛）中顺带维护 <code>phi[1..n]</code>，时间严格 O(n)，用于求互质对数、GCD 计数或预处理降幂模数；",
            "常用性质：若 p 为质数则 <code>φ(p) = p - 1</code>，<code>φ(p^k) = p^k - p^{k-1}</code>；且对任意正整数 n 有 <code>∑_{d|n} φ(d) = n</code>。"])],
    frame=[C(r'''// 1) 单点 O(sqrt(n)) 求 phi(n)
long long get_phi(long long n) {
    long long res = n;
    for (long long i = 2; i * i <= n; ++i) {
        if (n % i == 0) {
            res = res / i * (i - 1);
            while (n % i == 0) n /= i;
        }
    }
    if (n > 1) res = res / n * (n - 1);
    return res;
}

// 2) 线性筛 O(n) 求 phi[1..n]
phi[1] = 1;
for (int i = 2; i <= n; ++i) {
    if (!vis[i]) { primes.push_back(i); phi[i] = i - 1; }
    for (int p : primes) {
        if (1LL * i * p > n) break;
        vis[i * p] = true;
        if (i % p == 0) { phi[i * p] = phi[i] * p; break; }
        phi[i * p] = phi[i] * (p - 1);
    }
}''', "单点与线性筛求欧拉函数骨架"),
           DIAG("array", cap="前 10 个正整数的欧拉函数值 phi[1..10]（高亮处为质数 phi[p] = p - 1）",
                cells=["1", "1", "2", "2", "4", "2", "6", "4", "6", "4"],
                idx=False, hl=[1, 2, 4, 6],
                marks={0: "1", 1: "2", 2: "3", 3: "4", 4: "5", 5: "6", 6: "7", 7: "8", 8: "9", 9: "10"},
                note="例如 phi[6] = phi[2]×phi[3] = 1×2 = 2（互质数 1, 5）；phi[8] = phi[4]×2 = 4（互质数 1, 3, 5, 7）")],
    cover="覆盖：欧拉函数公式 / 积性性质 / 线性筛骨架",
    think=[
        ("在单点求 φ(n) 时，为什么写成 <code>res = res / i * (i - 1)</code> 而不是 <code>res = res * (i - 1) / i</code>？",
         "结论：先除后乘既保证整除无误差，又能彻底防止中间乘积溢出。理由：因为 i 是当前 n 的质因子，且之前除掉的质因子全部与 i 互质，所以 <code>res</code> 一定仍包含因子 i（严格整除）；若写成 <code>res * (i - 1) / i</code>，当 n 接近 10¹² 或 10¹⁸ 且 i 较大时，乘法极易溢出 <code>long long</code>。常见错路：习惯性先乘后除导致大数测试点 WA。"),
    ],
))

SEC.append(DERIVE(
    "线性筛中两条 φ 转移式的证明",
    [P("问题：线性筛每次用最小质因子 p 筛掉合数 <code>i · p</code>，为什么当 <code>i % p == 0</code> 时是 <code>phi[i] * p</code>，而 <code>i % p != 0</code> 时是 <code>phi[i] * (p - 1)</code>？")],
    [("① <code>i % p != 0</code>：互质直接用积性",
      [P("若 p 不整除 i，因为 p 是质数，必然有 gcd(i, p) = 1。由欧拉函数的积性直接得 <code>φ(i · p) = φ(i) · φ(p) = φ(i) · (p - 1)</code>。")],
      [P("验证：i = 3, p = 2 时 3 % 2 ≠ 0，<code>φ(6) = φ(3) × (2 - 1) = 2 × 1 = 2</code>，吻合。")]),
     ("② <code>i % p == 0</code>：质因子集合没有新增",
      [P("若 p 整除 i，则 <code>i · p</code> 与 <code>i</code> 拥有完全相同的质因子集合。代入乘积公式：<code>φ(i · p) = (i · p) · ∏(1 - 1/q) = p · [i · ∏(1 - 1/q)] = p · φ(i)</code>，因子 <code>(1 - 1/p)</code> 已经在 <code>φ(i)</code> 里乘过一次，绝不能重复乘！")],
      [P("验证：i = 6, p = 2 时 6 % 2 == 0，<code>φ(12) = φ(6) × 2 = 4</code>（与 12 互质的数是 1, 5, 7, 11，共 4 个）。")])],
    [P("结论：线性筛中每个合数只被最小质因子筛到一次，两条转移式严格覆盖全部正整数，总时间复杂度 O(n)。")],
    cover="覆盖：线性筛 φ 转移推导",
))

SEC.append(WALK(
    "欧拉函数落地：方阵中从角落能看到的可见格点数",
    [P('例题 · [SDOI2008] 仪仗队 · <a href="https://www.luogu.com.cn/problem/P2158" target="_blank" rel="noopener">洛谷 P2158</a> <span class="badge diff">提高+</span> —— 给定 N × N（1 ≤ N ≤ 40000）的方阵，观察者站在左下角 (0, 0)，求视线不被遮挡所能看到的格点 (x, y)（0 ≤ x, y &lt; N）总数。')],
    [("① 视线遮挡等价于 gcd(x, y) &gt; 1",
      [C(r'''// 除 (0,1), (1,0), (1,1) 这 3 个点外，其余可见点关于 y=x 对称
// 只数 1 <= y < x <= N - 1 且 gcd(x, y) == 1 的点数，即 sum_{x=2}^{N-1} phi[x]
if (n == 1) { cout << 0 << '\n'; return 0; }
long long ans = 3;
for (int i = 2; i <= n - 1; ++i) ans += 2LL * phi[i];''', "对称化简与 φ 求和")],
      [P("当 N = 1 时方阵只有观察者自己，可见人数为 0；当 N ≥ 2 时，坐标轴上各可见 1 人、对角线可见 (1, 1)，其余上下三角各贡献 ∑_{i=2}^{N-1} φ(i)。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 40005;

int phi[MAXN];
bool vis[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    if (n == 1) {
        cout << 0 << '\n';
        return 0;
    }
    vector<int> primes;
    phi[1] = 1;
    for (int i = 2; i < n; ++i) {
        if (!vis[i]) {
            primes.push_back(i);
            phi[i] = i - 1;
        }
        for (int p : primes) {
            if (1LL * i * p >= n) break;
            vis[i * p] = true;
            if (i % p == 0) {
                phi[i * p] = phi[i] * p;
                break;
            }
            phi[i * p] = phi[i] * (p - 1);
        }
    }
    long long ans = 3;
    for (int i = 2; i < n; ++i) ans += 2LL * phi[i];
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P2158）")],
      [P("时间 O(N)，空间 O(N)；样例 N = 4 时输出 <code>3 + 2×(φ(2)+φ(3)) = 3 + 2×(1+2) = 9</code>，精准吻合。")])],
    [P("竞赛用法：凡是出现「网格斜率互质」「统计 1 ≤ x, y ≤ n 且 gcd(x, y) = 1 的有序对数」，直接转化为 <code>2 ∑_{i=1}^n φ(i) - 1</code>，O(n) 解决。")],
    cover="覆盖：洛谷 P2158 / 欧拉函数求和",
    tags=["模型：欧拉函数线性筛", "O(n)", "坑：特判 N=1"],
))

# ================================================================ 主题 2：线性求逆元（1..n 与任意 n 个数）
SEC.append(INTRO(
    "线性求逆元：1..n 递推法与任意 n 个数的离线前缀积法",
    what=[P("逐个用费马小定理或 <code>exgcd</code> 求 n 个数的模逆元需要 O(n log p)，在 n = 5×10⁶ 时会直接超时。针对批量求逆元，有两种经典 O(n) 做法：求连续整数 <code>1..n</code> 模质数 p 的逆元用<b>线性递推公式</b>；求任意给定数组 <code>a_1..a_n</code> 模质数 p 的逆元用<b>前缀积逆推法</b>（全局只需做 1 次快速幂）。")],
    can=[L(["1..n 连续逆元：<code>inv[i] = (p - p / i) * inv[p % i] % p</code>，严格 O(n) 时间与空间；",
            "任意 n 个数离线逆元：先算前缀积 <code>s[i] = ∏_{j=1}^i a_j</code>，仅求一次 <code>sv[n] = s[n]^{-1}</code>，倒推 <code>sv[i-1] = sv[i] * a_i</code>，即得 <code>a_i^{-1} = sv[i] * s[i-1]</code>，总时间 O(n + log p)；",
            "若模数 p 非质数，前缀积法只要把单次快速幂换成 <code>exgcd(s[n], p)</code>（要求所有 a_i 与 p 互质）依然有效！"])],
    frame=[C(r'''// 1) 1..n 线性递推求逆元（p 为质数）
inv[1] = 1;
for (int i = 2; i <= n; ++i)
    inv[i] = 1LL * (p - p / i) * inv[p % i] % p;

// 2) 任意 n 个数离线前缀积求逆元（总计 1 次快速幂 / exgcd）
s[0] = 1;
for (int i = 1; i <= n; ++i) s[i] = 1LL * s[i - 1] * a[i] % p;
sv[n] = qpow(s[n], p - 2, p);
for (int i = n; i >= 1; --i) sv[i - 1] = 1LL * sv[i] * a[i] % p;
// 则 a[i] 的逆元就是 1LL * sv[i] * s[i - 1] % p''', "两种 O(n) 批量求逆元核心骨架"),
           DIAG("compare", cap="三种求逆元方法的复杂度与适用场景对比",
                left=("单点逆元 & 1..n 线性递推", [
                    "费马/exgcd 单点：O(log p)/次，适合稀疏查询",
                    "1..n 递推：O(n)，仅适用于连续 1..n 且 p 为质数",
                    "递推时必须用 (p - p/i) 避免负数余数",
                ]),
                right=("任意 n 个数前缀积法", [
                    "总复杂度 O(n + log p)，只需 1 次求逆",
                    "支持任意离散正整数 a_1..a_n（如 n = 5×10⁶）",
                    "配合 exgcd 甚至可推广到非质数模（只要 a_i ⊥ p）",
                ]))],
    cover="覆盖：1..n 递推 / 前缀积逆元 / 选型对比",
    think=[
        ("1..n 线性递推公式 <code>inv[i] = (p - p / i) * inv[p % i] % p</code> 为什么要求模数 p 必须是质数（或至少保证前面所有余数都有逆元）？",
         "结论：若 p 为合数，对某些 i 可能出现 <code>p % i</code> 与 p 不互质（甚至 i 本身就不与 p 互质），导致 <code>inv[p % i]</code> 根本不存在，递推链立刻断裂。理由：递推依赖于每次带余除法产生的更小余数 <code>r = p % i</code> 均有合法逆元，只有质数 p 才保证 1..p-1 全部与 p 互质。常见错路：在模数为合数（如 10⁹）的题里硬套线性递推。"),
    ],
))

SEC.append(DERIVE(
    "线性递推与前缀积逆元的代数推导",
    [P("问题：如何从带余除法直接推出 <code>1..n</code> 的逆元递推式？前缀积反推为什么只需要 1 次快速幂就能还原全部 n 个数的逆元？")],
    [("① 1..n 递推式：带余除法两边同乘逆元",
      [P("令 <code>k = ⌊p / i⌋</code>，<code>r = p mod i</code>，则恒有 <code>k · i + r = p ≡ 0 (mod p)</code>。因为 <code>0 &lt; r &lt; i &lt; p</code> 且 p 为质数，i 与 r 均有逆元，两边同乘 <code>i^{-1} · r^{-1}</code> 得 <code>k · r^{-1} + i^{-1} ≡ 0 (mod p)</code>，移项即 <code>i^{-1} ≡ -k · r^{-1} ≡ (p - ⌊p/i⌋) · inv[p mod i] (mod p)</code>。")],
      [P("验证：p = 7, i = 3 时，k = 2, r = 1，<code>inv[3] = (7 - 2) × inv[1] mod 7 = 5</code>，核对 <code>3 × 5 = 15 ≡ 1 (mod 7)</code>。")]),
     ("② 前缀积恒等式：相邻逆积消去前 i - 1 项",
      [P("记 <code>s_i = a_1 a_2 … a_i</code>，<code>sv_i = s_i^{-1}</code>。由 <code>s_{i-1} · a_i = s_i</code> 两边取逆再乘 <code>a_i</code> 得 <code>sv_{i-1} = sv_i · a_i</code>，可从 <code>sv_n</code> 一路 O(1) 倒推到 <code>sv_0</code>；而 <code>sv_i · s_{i-1} = (a_1…a_i)^{-1} · (a_1…a_{i-1}) = a_i^{-1}</code>。")],
      [P("验证：p = 7，数组 <code>[2, 3]</code>，<code>s = [1, 2, 6]</code>，<code>sv[2] = 6^{-1} = 6</code>，<code>sv[1] = 6×3 mod 7 = 4</code>；得 <code>2^{-1} = sv[1]×s[0] = 4</code>，<code>3^{-1} = sv[2]×s[1] = 6×2 mod 7 = 5</code>，全对。")])],
    [P("结论：连续整数批量求逆用递推 O(n)，任意数列批量求逆用前缀积 O(n + log p)。")],
    cover="覆盖：逆元递推与前缀积证明",
))

SEC.append(WALK(
    "用法 · 离线前缀积求任意 n 个数的逆元",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5431" target="_blank" rel="noopener">洛谷 P5431 【模板】模意义下的乘法逆元 2</a> <span class="badge diff">提高+</span> —— 给定 n（n ≤ 5×10⁶）个正整数 a_i、质数 p（p ≤ 10⁹）与常数 k，求 <code>∑_{i=1}^n (k^i / a_i) mod p</code>。')],
    [("① 一次快速幂 + 倒序反推（同时省去 <code>sv</code> 数组）",
      [C(r'''s[0] = 1;
for (int i = 1; i <= n; ++i) s[i] = 1LL * s[i - 1] * a[i] % p;
long long sv = qpow(s[n], p - 2, p); // 滚动维护当前 sv[i]，省 20 MB 内存
long long ans = 0, kp = qpow(k, n, p), invk = qpow(k, p - 2, p);
// 或者先存 sv，正序累乘 kp = kp * k % p，避免多求两次快速幂''', "滚动逆前缀积与常数优化")],
      [P("只需在 <code>s[n]</code> 处调用 1 次快速幂，倒序遍历时单变量 <code>sv</code> 滚动更新，边算 <code>inv_i = sv * s[i-1] % p</code> 边合并到答案。")]),
     ("② 完整程序（含快读，稳过 n = 5×10⁶ 严格时限）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 5000005;

int a[MAXN], s[MAXN];

inline int read_int() {
    int x = 0;
    char ch = (char)getchar();
    while (ch < '0' || ch > '9') ch = (char)getchar();
    while (ch >= '0' && ch <= '9') { x = x * 10 + (ch - '0'); ch = (char)getchar(); }
    return x;
}

long long qpow(long long base, long long exp, long long mod) {
    long long res = 1;
    base %= mod;
    while (exp > 0) {
        if (exp & 1) res = res * base % mod;
        base = base * base % mod;
        exp >>= 1;
    }
    return res;
}

int main() {
    int n = read_int(), p = read_int(), k = read_int();
    s[0] = 1;
    for (int i = 1; i <= n; ++i) {
        a[i] = read_int();
        s[i] = (int)(1LL * s[i - 1] * a[i] % p);
    }
    long long sv = qpow(s[n], p - 2, p);
    // 秦九韶算法倒序求 sum_{i=1}^n (k^i * inv(a_i))，无需逆元 inv(k)
    long long ans = 0;
    for (int i = n; i >= 1; --i) {
        long long inv_i = sv * s[i - 1] % p;
        ans = (ans + inv_i) * k % p;
        sv = sv * a[i] % p;
    }
    printf("%lld\n", ans);
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P5431）")],
      [P("用秦九韶递推 <code>ans = (ans + inv_i) * k % p</code> 从 n 倒推到 1，恰好给第 i 项乘了 i 次 k（即 k^i），既省去 <code>sv</code> 数组又省去额外快速幂。")])],
    [P("竞赛用法：当需要求大批量离散数的逆元（或阶乘逆元 <code>inv_fac[i]</code>）时，一律用前缀积反推，总时间 O(n + log p)；注意本题 n = 5×10⁶，必须用快读。")],
    cover="覆盖：离线前缀积逆元 / 洛谷 P5431",
    tags=["模型：前缀积批量逆元", "O(n + log p)", "坑：n=5e6 需快读"],
    think=[
        ("如果数组中存在某个 <code>a_i</code> 是 p 的倍数（即 <code>a_i % p == 0</code>），前缀积求逆元还能直接用吗？",
         "结论：不能直接把该项乘进前缀积，否则从第 i 项起后续所有 <code>s[j]</code> 全变成 0，整段逆元全部报废。理由：0 在模 p 意义下没有乘法逆元，一旦混入前缀积会污染后续所有乘积。常见错路：组合数或多项式题中把值为 0 的因子直接乘进前缀积；正确做法是先跳过 0（只对非零项求前缀积）或单独记录因子 p 的幂次。"),
    ],
))

# ================================================================ 主题 3：扩展欧拉定理（欧拉降幂）
SEC.append(INTRO(
    "扩展欧拉定理（欧拉降幂）：不要求 gcd(a, m) = 1 的通用降幂公式",
    what=[P("基础的欧拉定理说：当 <code>gcd(a, m) = 1</code> 时，<code>a^{φ(m)} ≡ 1 (mod m)</code>，从而 <code>a^b ≡ a^{b mod φ(m)} (mod m)</code>。但竞赛中底数 a 与模数 m 往往<b>不互质</b>（例如 <code>2^b mod 4</code>）。<b>扩展欧拉定理</b>补全了任意整数 a, m, b 的通用降幂公式：当 <code>b &lt; φ(m)</code> 时直接算 <code>a^b mod m</code>；当 <code>b ≥ φ(m)</code> 时，恒有 <code>a^b ≡ a^{(b mod φ(m)) + φ(m)} (mod m)</code>。")],
    can=[L(["处理指数高达 10²⁰⁰⁰⁰⁰⁰⁰ 的字符串输入幂次，边读入十进制位边对 φ(m) 取模，时间 O(|b| + √m)；",
            "处理指数塔问题（如 <code>a^{a^{a^{...}}} mod m</code>）：由于 <code>φ(φ(...φ(m)...))</code> 每做两步至少折半，至多 O(log m) 层就降到 1，可递归在 O(log² m) 内求解；",
            "完全替代普通欧拉定理：无需再分类讨论 a 与 m 是否互质，只需判定指数是否 ≥ φ(m)。"])],
    frame=[C(r'''// 边读大指数字符串 b 边降幂：只需记录是否出现过 >= phi(m)
long long exp_val = 0;
bool ge_phi = false;
for (char ch : b_str) {
    exp_val = exp_val * 10 + (ch - '0');
    if (exp_val >= phi_m) {
        exp_val %= phi_m;
        ge_phi = true;
    }
}
if (ge_phi) exp_val += phi_m;
long long ans = qpow(a % m, exp_val, m);''', "扩展欧拉定理边读边降幂骨架"),
           T(["条件", "降幂公式（对任意正整数 a, m 均成立）"], [
               ["<code>b &lt; φ(m)</code>", "<code>a^b mod m</code>（不能强行加 <code>φ(m)</code>！）"],
               ["<code>b ≥ φ(m)</code>", "<code>a^{(b mod φ(m)) + φ(m)} mod m</code>"],
               ["特别当 <code>gcd(a, m) = 1</code>", "<code>a^{b mod φ(m)} mod m</code>（此时加不加 <code>φ(m)</code> 等价）"],
           ])],
    cover="覆盖：扩展欧拉定理公式 / 边读边降幂骨架",
    think=[
        ("当 <code>b &lt; φ(m)</code> 时，如果偷懒统一加上 <code>φ(m)</code> 写成 <code>a^{(b mod φ(m)) + φ(m)} mod m</code>，一定会错吗？",
         "结论：在 a 与 m 不互质时一定会 WA！理由：给一个最小反例：取 <code>a = 2, m = 4, b = 1</code>，此时 <code>φ(4) = 2 &gt; b</code>，真实答案 <code>2¹ mod 4 = 2</code>；若错误地加上 φ(4) 变成 <code>2^{1+2} mod 4 = 8 mod 4 = 0</code>，结果完全错误。原因是模序列进入循环节之前有一段长度为 ≤ φ(m) 的「前导非周期尾巴」，只有跨过 φ(m) 后才稳定进入周期。常见错路：忘记用布尔标记 <code>ge_phi</code> 区分是否越过 φ(m)。"),
    ],
))

SEC.append(DERIVE(
    "扩展欧拉定理证明：质数幂拆解与进入循环节的门槛",
    [P("问题：当 gcd(a, m) &gt; 1 时，<code>a^k mod m</code> 并不从 k = 0 就开始循环，为什么只要指数 <code>b ≥ φ(m)</code> 就一定已经进入长度为 φ(m) 的循环节？")],
    [("① 按质数幂分解归约（由 CRT 只需对每个 p^r 证明）",
      [P("把 m 唯一分解为 <code>m = ∏ p_i^{r_i}</code>。只要对每个质数幂 <code>p^r</code> 均成立 <code>a^b ≡ a^{b + φ(m)} (mod p^r)</code>（当 b ≥ φ(m)），由中国剩余定理合并即对模 m 成立。若 <code>p ∤ a</code>，因 <code>φ(p^r) | φ(m)</code>，直接由普通欧拉定理得 <code>a^{φ(m)} ≡ 1 (mod p^r)</code>，显然成立。")],
      [P("验证：m = 12 = 2² × 3，<code>φ(12) = 4</code>，其中 <code>φ(4) = 2 | 4</code> 且 <code>φ(3) = 2 | 4</code>。")]),
     ("② 当 <code>p | a</code> 时：证明 <code>r ≤ φ(m)</code>",
      [P("若 p 整除 a，只要指数满足 <code>b ≥ r</code>，就有 <code>p^r | a^b</code>，从而 <code>a^b ≡ 0 ≡ a^{b + φ(m)} (mod p^r)</code>！剩下只需确认 <code>r ≤ φ(p^r) ≤ φ(m)</code>：因 p ≥ 2，<code>φ(p^r) = p^{r-1}(p - 1) ≥ 2^{r-1} ≥ r</code> 对一切正整数 r ≥ 1 恒成立。")],
      [P("验证：p = 2, r = 1,2,3,4 时，<code>φ(2^r)</code> 依次为 1, 2, 4, 8，处处满足 <code>φ(2^r) ≥ r</code>；故只要 b ≥ φ(m) 就必然满足 b ≥ r，两边同余于 0！")])],
    [P("结论：对任意正整数 a, m，一旦 <code>b ≥ φ(m)</code>，便恒有 <code>a^b ≡ a^{(b mod φ(m)) + φ(m)} (mod m)</code>。")],
    cover="覆盖：扩展欧拉定理质数幂证明",
))

SEC.append(WALK(
    "扩展欧拉定理落地：2000 万位大指数快速幂",
    [P('例题 · 【模板】扩展欧拉定理 · <a href="https://www.luogu.com.cn/problem/P5091" target="_blank" rel="noopener">洛谷 P5091</a> <span class="badge diff">提高+</span> —— 给定正整数 a（≤ 10⁹）、m（≤ 10⁶）与极大正整数 b（b ≤ 10^{2×10⁷}），求 <code>a^b mod m</code>。')],
    [("① 边读字符流边对 φ(m) 取模并维护越界标志",
      [C(r'''long long b = 0;
bool flag = false;
char ch = (char)getchar();
while (ch < '0' || ch > '9') ch = (char)getchar();
while (ch >= '0' && ch <= '9') {
    b = b * 10 + (ch - '0');
    if (b >= phi_m) { b %= phi_m; flag = true; }
    ch = (char)getchar();
}
if (flag) b += phi_m;''', "流式读入极大指数并降幂"),
       DIAG("flow", cap="扩展欧拉定理 P5091 流式降幂执行流程", items=[
           "读入 a, m，O(√m) 算出 phi_m = φ(m)",
           "逐位读入大整数 b 的十进制数字 ch",
           {"c": "b = b * 10 + (ch - '0');", "t": "累加当前指数"},
           {"q": "b >= phi_m ?", "yes": "b %= phi_m; flag = true;", "no": "保持原值继续读下一位"},
           {"c": "if (flag) b += phi_m; ans = qpow(a % m, b, m);", "t": "按是否越界决定是否补加 φ(m)，快速幂输出"},
       ])],
      [P("b 长达 2×10⁷ 位，流式逐字符读入只需 O(1) 额外内存，且每步 <code>b * 10 + d</code> 至多约 10⁷，绝不会溢出。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

long long get_phi(long long m) {
    long long res = m;
    for (long long i = 2; i * i <= m; ++i) {
        if (m % i == 0) {
            res = res / i * (i - 1);
            while (m % i == 0) m /= i;
        }
    }
    if (m > 1) res = res / m * (m - 1);
    return res;
}

long long qpow(long long a, long long b, long long m) {
    long long res = 1 % m;
    a %= m;
    while (b > 0) {
        if (b & 1) res = res * a % m;
        a = a * a % m;
        b >>= 1;
    }
    return res;
}

int main() {
    long long a, m;
    if (scanf("%lld%lld", &a, &m) != 2) return 0;
    long long phi_m = get_phi(m);
    long long b = 0;
    bool ge_phi = false;
    int ch = getchar();
    while (ch != EOF && (ch < '0' || ch > '9')) ch = getchar();
    while (ch >= '0' && ch <= '9') {
        b = b * 10 + (ch - '0');
        if (b >= phi_m) {
            b %= phi_m;
            ge_phi = true;
        }
        ch = getchar();
    }
    if (ge_phi) b += phi_m;
    printf("%lld\n", qpow(a, b, m));
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P5091）")],
      [P("注意 <code>res = 1 % m</code> 兼容 <code>m = 1</code> 的极端边界（任何数模 1 均为 0）；样例 <code>2 7 4</code> 输出 2，<code>998244353 12345 98765472103312450233333333333</code> 输出 5333。")])],
    [P("竞赛用法：见到超大指数（字符串给出、阶乘指数或指数塔）且模数可能与底数不互质时，立刻套用扩展欧拉定理，务必维护 <code>ge_phi</code> 标志位，并注意 <code>m = 1</code> 时返回 0。")],
    cover="覆盖：洛谷 P5091 / 扩展欧拉定理",
    tags=["模型：扩展欧拉降幂", "O(|b| + sqrt(m))", "坑：b<φ(m)不能加φ(m)"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（忽略 b &lt; φ(m) 特判）：</b>扩展欧拉定理仅在 <code>b ≥ φ(m)</code> 时才能加 <code>φ(m)</code>；若 <code>b &lt; φ(m)</code> 却强行加 <code>φ(m)</code>，当 <code>gcd(a, m) &gt; 1</code> 时必然 WA。",
    "<b>错 2（m = 1 边界）：</b>快速幂初值写成 <code>res = 1</code> 而不是 <code>1 % m</code>，遇到 <code>m = 1</code> 时输出 1 而非 0。",
    "<b>错 3（线性逆元溢出）：</b><code>(p - p / i) * inv[p % i] % p</code> 漏写 <code>1LL *</code>，当 p 接近 10⁹ 时两个 <code>int</code> 相乘直接溢出变负数。",
    "<b>错 4（线性筛漏写 break）：</b>在 <code>if (i % p == 0)</code> 分支只写了 <code>phi[i * p] = phi[i] * p</code> 却忘记 <code>break</code>，不仅破坏线性复杂度，还会把后续合数用非最小质因子错算。",
]))

SEC.append(REPRO(
    "独立默写：单点 <code>get_phi</code>、线性筛 <code>phi</code>、1..n 递推逆元、离线前缀积逆元、扩展欧拉定理五段核心代码。",
    "对扩展欧拉定理构造反例 <code>a = 2, m = 4, b = 1</code> 与 <code>a = 6, m = 12, b = 1, 2, 3, 4, 5</code>，手动核对 <code>ge_phi</code> 标志位取真与取假时的结果差异。",
))

M = MATH("数学补给：欧拉函数收敛速度与指数塔层数", [
    P("<b>迭代欧拉函数的对数收敛</b>：对任意正整数 m &gt; 1，若 m 为偶数，至少含质因子 2，故 <code>φ(m) ≤ m / 2</code>；若 m ≥ 3 为奇数，至少含一个奇质因子 p，<code>φ(m)</code> 必含偶数因子 <code>p - 1</code>，因此 <code>φ(m)</code> 为偶数，下一步 <code>φ(φ(m)) ≤ φ(m) / 2 &lt; m / 2</code>。由此可知每迭代至多 2 次值就折半，从 m 降到 1 至多需 <code>2 log₂ m</code> 步（m = 10⁹ 时不超过 60 步）。"),
    P("<b>逆元空间的估算</b>：P5431 中 n = 5×10⁶，仅开两个 <code>int</code> 数组 <code>a</code> 和 <code>s</code> 占 40 MB；配合单变量滚动 <code>sv</code> 与秦九韶法，内存远低于 128 MB 上限。"),
])

CHECK = [
    "能解释线性筛中 <code>i % p == 0</code> 与 <code>i % p != 0</code> 两条 φ 转移式的数学依据。",
    "能根据题目是「连续 1..n」还是「任意 n 个数」快速选用线性递推或离线前缀积求逆元。",
    "能准确说出扩展欧拉定理的分段条件，并写出流式读入大指数的降幂代码。",
]

CH1 = CH(
    "【模板】模意义下的乘法逆元", "P3811", "普及/提高-", "https://www.luogu.com.cn/problem/P3811",
    [P("给定正整数 n（n ≤ 3×10⁶）与质数 p（n &lt; p &lt; 20000528），依次输出 1 到 n 中每个整数在模 p 意义下的乘法逆元。")],
    sample="输入：\n10 13\n\n输出：\n1\n7\n9\n10\n8\n11\n2\n5\n3\n4",
    hint=["直接用 1..n 线性递推公式 <code>inv[i] = 1LL * (p - p / i) * inv[p % i] % p</code>。",
          "本题输出多达 3×10⁶ 行，务必使用 <code>printf</code> 或关闭同步的 <code>'\\n'</code>（切忌 <code>endl</code>）。"],
    idea=["初始化 <code>inv[1] = 1</code>。",
          "从 i = 2 到 n 依次计算 <code>inv[i] = 1LL * (p - p / i) * inv[p % i] % p</code>，每步 O(1)。",
          "总时间 O(n)，空间 O(n)（约 12 MB）。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 3000005;

int inv[MAXN];

int main() {
    int n, p;
    if (scanf("%d%d", &n, &p) != 2) return 0;
    inv[1] = 1;
    printf("1\n");
    for (int i = 2; i <= n; ++i) {
        inv[i] = (int)(1LL * (p - p / i) * inv[p % i] % p);
        printf("%d\n", inv[i]);
    }
    return 0;
}''',
    explain=[("1LL * (p - p / i) * inv[p % i] % p", "先转 64 位整型防乘积溢出，且 p - p/i 恒为正数"),
             ("printf(\"%d\\n\", inv[i]);", "300 万行输出必须避免 cin/cout + endl 的缓冲刷新开销")],
    pitfalls=["漏写 <code>1LL *</code> 在 p ≈ 2×10⁷ 时中间乘积可达 4×10¹⁴，32 位 <code>int</code> 必然溢出。",
              "若误用 <code>cout &lt;&lt; inv[i] &lt;&lt; endl;</code> 会触发 300 万次 flush 导致 TLE。"],
)

CH2 = CH(
    "GCD", "P2568", "提高+", "https://www.luogu.com.cn/problem/P2568",
    [P("给定正整数 n（1 ≤ n ≤ 10⁷），求满足 1 ≤ x, y ≤ n 且 <code>gcd(x, y)</code> 为质数的有序数对 (x, y) 的个数。")],
    sample="输入：\n4\n\n输出：\n4",
    hint=["枚举质数 p ≤ n：<code>gcd(x, y) = p</code> 等价于令 <code>x' = x/p, y' = y/p</code>，满足 <code>1 ≤ x', y' ≤ ⌊n/p⌋</code> 且 <code>gcd(x', y') = 1</code>。",
          "1 ≤ x', y' ≤ m 中互质的有序对数恰好等于 <code>2 ∑_{i=1}^m φ(i) - 1</code>，提前对 <code>phi</code> 求前缀和即可 O(1) 回答每个质数。"],
    idea=["用线性筛在 O(n) 时间内筛出 1..n 内的全部质数以及欧拉函数 <code>phi[1..n]</code>。",
          "预处理前缀和 <code>sum_phi[i] = sum_phi[i - 1] + phi[i]</code>（开 <code>long long</code>）。",
          "枚举每个质数 p ≤ n，累加 <code>2 * sum_phi[n / p] - 1</code>，总时间 O(n)，空间约 130 MB（用 <code>vector&lt;int&gt;</code> 存质数并复用 <code>phi</code> 转前缀和可压至 ~90 MB）。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 10000005;

int phi[MAXN];
bitset<MAXN> vis;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> primes;
    primes.reserve(700000);
    phi[1] = 1;
    for (int i = 2; i <= n; ++i) {
        if (!vis[i]) {
            primes.push_back(i);
            phi[i] = i - 1;
        }
        for (int p : primes) {
            if (1LL * i * p > n) break;
            vis[i * p] = 1;
            if (i % p == 0) {
                phi[i * p] = phi[i] * p;
                break;
            }
            phi[i * p] = phi[i] * (p - 1);
        }
    }
    vector<long long> sum_phi(n + 1, 0);
    for (int i = 1; i <= n; ++i) sum_phi[i] = sum_phi[i - 1] + phi[i];
    long long ans = 0;
    for (int p : primes) {
        ans += 2 * sum_phi[n / p] - 1;
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("bitset<MAXN> vis;", "用 bitset 替代 bool 数组把标记内存从 10 MB 压缩到 1.25 MB"),
             ("2 * sum_phi[n / p] - 1", "有序对 (x', y') 互质对数：对称两倍减去重复计数的 (1, 1)")],
    pitfalls=["忘记减去 1，把 <code>(p, p)</code> 即 <code>(1, 1)</code> 对重复算了两次。",
              "当 n = 10⁷ 时 <code>sum_phi[n] ≈ 3×10¹³</code>，前缀和与答案必须开 <code>long long</code>。"],
)

LESSONS = [LESSON(
    43, "欧拉函数、线性求逆元与扩展欧拉定理",
    "掌握欧拉函数线性筛、两种 O(n) 批量求逆元方法，以及不要求互质的扩展欧拉降幂定理。",
    75, ["欧拉函数", "线性逆元", "扩展欧拉降幂", "龟速乘"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 欧拉函数 / 乘法逆元 / 扩展欧拉定理", "《算法竞赛进阶指南》数论基础章节"],
)]
