# -*- coding: utf-8 -*-
"""第 55 节 · 拉格朗日插值与生成函数入门（OGF / EGF）（三卡联动精简模板）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "当组合计数或求和问题的答案本身是关于自变量 n 的低次多项式、却不需要求出多项式系数时，<b>拉格朗日插值</b>能直接由少量点值一步跨到超大自变量 f(n)；"
    "而面对带多重数量约束的组合/排列计数，<b>生成函数（OGF 与 EGF）</b>把数列编码进形式幂级数，将复杂的分类讨论化为分式乘除与约分。"
    "本节依次展开三个递进主题：<b>一般点集 O(n<sup>2</sup>) 拉格朗日插值</b>、<b>连续点 O(k) 拉格朗日插值（自然数幂和）</b>，以及<b>普通型与指数型生成函数（OGF / EGF）</b>。"
))
SEC.append(Q(
    "拉格朗日插值用点值绕开系数直接算 f(k)，生成函数把计数规则译成代数分式；两者共同打开了后续 FFT / NTT 与多项式全家桶的大门。"
))

# ================================================================ 主题 1：一般拉格朗日插值
SEC.append(INTRO(
    "一般拉格朗日插值：由 n 个点值 O(n²) 直接求多项式单点值",
    what=[
        P("已知 n 个横坐标两两不同的点 (x<sub>1</sub>, y<sub>1</sub>), …, (x<sub>n</sub>, y<sub>n</sub>)，它们唯一确定一个次数不超过 n-1 的多项式 f(x)。"
          "<b>拉格朗日插值公式</b>直接写出 f(x) 的显式表示："
          "<code>f(k) = ∑<sub>i=1..n</sub> y<sub>i</sub> · ∏<sub>j≠i</sub> (k - x<sub>j</sub>) / (x<sub>i</sub> - x<sub>j</sub>)</code>。")
    ],
    can=[L([
        "<b>一般点集单点求值</b>：无需 O(n<sup>3</sup>) 高斯消元反解系数，直接 O(n<sup>2</sup>) 算出任意点 f(k) mod p；",
        "<b>多项式系数还原</b>：亦可 O(n<sup>2</sup>) 先算总积 ∏(x - x<sub>j</sub>) 再逐项退除一次式，还原全部系数；",
        "<b>典型场景</b>：DP 状态值关于某维参数呈低次多项式（如树上/区间计数、自然数幂和），先算出前 d+1 个点值再插值跳到 n ≤ 10<sup>9</sup>。"
    ])],
    frame=[
        C(r'''// 模意义一般拉格朗日插值 O(n^2) 骨架
long long lagrange(const vector<long long> &x, const vector<long long> &y, long long k) {
    int n = (int)x.size();
    long long ans = 0;
    for (int i = 0; i < n; ++i) {
        long long num = 1, den = 1;
        for (int j = 0; j < n; ++j) {
            if (i == j) continue;
            num = num * ((k - x[j]) % MOD + MOD) % MOD;
            den = den * ((x[i] - x[j]) % MOD + MOD) % MOD;
        }
        ans = (ans + y[i] * num % MOD * qpow(den, MOD - 2)) % MOD;
    }
    return ans;
}''', "一般拉格朗日插值基本框架"),
        T(["核心量 / 公式", "含义与复杂度"], [
            ["基函数 ℓ<sub>i</sub>(x)", "∏<sub>j≠i</sub> (x - x<sub>j</sub>)/(x<sub>i</sub> - x<sub>j</sub>)，满足 ℓ<sub>i</sub>(x<sub>j</sub>) = [i == j]"],
            ["一般点集求单点 f(k)", "外层枚举 i，内层累乘分子分母，外层求一次逆元；总耗时 O(n<sup>2</sup> + n log p)"],
            ["连续点集 x<sub>i</sub> = i", "前缀积 + 后缀积 + 阶乘逆元，耗时骤降至 O(n)"],
        ]),
        DIAG("flow", cap="拉格朗日插值一般式 O(n²) 与连续点 O(n) 双路径流程", items=[
            "给定 n 个横坐标互异的点 (x_i, y_i) 与查询点 k",
            {"q": "横坐标是否为连续整数 1, 2, …, n？",
             "yes": "走 O(n) 路径：预处理 pre[i]=∏(k-j)、suf[i] 与阶乘逆元 invfac",
             "no": "走 O(n²) 路径：外层枚举 i，内层累乘分子 (k-x_j) 与分母 (x_i-x_j)"},
            {"c": "num = pre[i-1] * suf[i+1]; den = invfac[i-1] * invfac[n-i];",
             "t": "连续点时注意补上分母正负号 (-1)^(n-i)"},
            "累加 y_i · num · den⁻¹ mod p，输出 f(k)",
        ]),
    ],
    cover="覆盖：拉格朗日基函数 / 一般式与连续点双路径",
    think=[
        ("如果题目已经直接给出多项式的全部系数 a_0..a_n，只需要求 f(k)，应该用秦九韶算法还是拉格朗日插值？拉格朗日插值真正的不可替代场景是什么？",
         "结论：已知系数求单点值应直接用 O(n) 的秦九韶算法，而非拉格朗日插值。理由：拉格朗日插值的核心价值在于「你并不知道多项式系数，只知道答案是关于 n 的 d 次多项式，且能通过暴力/DP 算出前 d+1 个小规模点值」，此时它能绕开系数直接把答案外推到 n = 10^9 甚至 10^18。常见错路：能直接递推或秦九韶求值时生搬硬套插值。"),
    ],
))

SEC.append(DERIVE(
    "拉格朗日基函数的构造、唯一性与逆元外提优化",
    [P("问题：把 n 个点代入待定系数方程组需要 O(n<sup>3</sup>) 高斯消元，如何直接构造出过这 n 个点的多项式并证明它是唯一的？")],
    [("① 构造指示基函数 ℓᵢ(x)",
      [P("目标是构造 n 个次数为 n-1 的多项式 ℓ<sub>1</sub>(x), …, ℓ<sub>n</sub>(x)，让 ℓ<sub>i</sub>(x) 在 x<sub>i</sub> 处取 1，在其余所有 x<sub>j</sub> (j ≠ i) 处全取 0。"
         "要让它在所有 x<sub>j</sub> (j ≠ i) 处为 0，分子必含因式 ∏<sub>j≠i</sub> (x - x<sub>j</sub>)；再除以它在 x<sub>i</sub> 处的取值 ∏<sub>j≠i</sub> (x<sub>i</sub> - x<sub>j</sub>) 即可把 x<sub>i</sub> 处归一化为 1。"
         "于是 <code>f(x) = ∑ y<sub>i</sub> ℓ<sub>i</sub>(x)</code> 次数不超过 n-1，且在每个采样点都精确等于 y<sub>i</sub>。")],
      [P("验证：3 点 (1,2), (2,5), (3,10) 代入得 ℓ₁(4)=1, ℓ₂(4)=-3, ℓ₃(4)=3，f(4)=2·1 + 5·(-3) + 10·3 = 17，恰好等于 x²+1 在 x=4 的值。")]),
     ("② 唯一性证明与外层求逆优化",
      [P("若另有一个次数 ≤ n-1 的多项式 g(x) 也过这 n 个点，则差多项式 h(x) = f(x) - g(x) 次数 ≤ n-1 却拥有 n 个互异零点，在域（实数域或质数模域 F<sub>p</sub>）上必恒等于 0，故 f(x) 唯一。"
         "实现时把每项的分母 ∏<sub>j≠i</sub> (x<sub>i</sub> - x<sub>j</sub>) 先全部乘进 <code>den</code>，跳出内层循环后再调用一次 <code>qpow(den, MOD-2)</code>，即可把复杂度从 O(n<sup>2</sup> log p) 压到 O(n<sup>2</sup> + n log p)。")],
      [P("验证：n = 2000 时，内层求逆要做 4×10<sup>6</sup> 次快速幂（约 1.2×10<sup>8</sup> 次取模），外提后只做 2000 次快速幂，耗时直降 10 倍以上。")])],
    [P("结论：拉格朗日插值唯一确定不超过 n-1 次的多项式；将分母累乘后外层单次求逆，使模意义插值稳定在 O(n<sup>2</sup>)。")],
    cover="覆盖：基函数构造 / 唯一性证明 / 逆元外提",
    think=[
        ("在模意义拉格朗日插值里，为什么要求模数 p 必须是质数（或至少所有 x_i - x_j 与 p 互质），且代码中为什么必须把减法写成 ((k - x[j]) % MOD + MOD) % MOD？",
         "结论：因为公式中需要除以 (x_i - x_j)，只有当它与模数 p 互质时乘法逆元才存在；且补加 MOD 是为了防止 C++ 负数取模残留负号导致最终答案落到 (-MOD, 0)。理由：当 p 为质数且 x_i 模 p 两两互异时，任意非零差值必与 p 互质，费马小定理一定给出正确逆元。常见错路：忘记处理 x[i] - x[j] < 0 的负余数，直接把负数传给快速幂或最终输出负数。"),
    ],
))

SEC.append(WALK(
    "一般拉格朗日插值落地：任意点集单点求值",
    [P('例题 · 【模板】拉格朗日插值 · <a href="https://www.luogu.com.cn/problem/P4781" target="_blank" rel="noopener">洛谷 P4781</a> <span class="badge diff">提高+/省选-</span> —— 给定 n (1 ≤ n ≤ 2000) 个横坐标两两不同的点 (x<sub>i</sub>, y<sub>i</sub>) 和查询横坐标 k，求过这 n 个点的不超过 n-1 次多项式在 k 处的取值 mod 998244353。')],
    [("① 外层枚举基函数并累乘分子分母",
      [C(r'''for (int i = 0; i < n; ++i) {
    long long num = 1, den = 1;
    for (int j = 0; j < n; ++j) {
        if (i == j) continue;
        num = num * ((k - x[j]) % MOD + MOD) % MOD;
        den = den * ((x[i] - x[j]) % MOD + MOD) % MOD;
    }
    ans = (ans + y[i] % MOD * num % MOD * qpow(den, MOD - 2)) % MOD;
}''', "内层只做乘法，外层只做一次快速幂求逆")],
      [P("即使 k 恰好等于某个采样点 x[p]，当 i ≠ p 时 num 中含因子 (k - x[p]) = 0，只有 i == p 那一项存活且 num == den，结果自动精确等于 y[p]。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 998244353LL;

long long qpow(long long a, long long b) {
    long long res = 1;
    a %= MOD;
    while (b > 0) {
        if (b & 1) res = res * a % MOD;
        a = a * a % MOD;
        b >>= 1;
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long k;
    if (!(cin >> n >> k)) return 0;
    vector<long long> x(n), y(n);
    for (int i = 0; i < n; ++i) {
        cin >> x[i] >> y[i];
        x[i] %= MOD;
        y[i] %= MOD;
    }
    k %= MOD;

    long long ans = 0;
    for (int i = 0; i < n; ++i) {
        long long num = 1, den = 1;
        for (int j = 0; j < n; ++j) {
            if (i == j) continue;
            num = num * ((k - x[j] + MOD) % MOD) % MOD;
            den = den * ((x[i] - x[j] + MOD) % MOD) % MOD;
        }
        ans = (ans + y[i] * num % MOD * qpow(den, MOD - 2)) % MOD;
    }
    cout << ans << '\n';
    return 0;
}''', "洛谷 P4781 完整可编译代码（C++17）")],
      [P("时间复杂度 O(n<sup>2</sup> + n log MOD)，n = 2000 时仅约 4×10<sup>6</sup> 次乘模，运行约 20ms。")])],
    [P("竞赛用法：当采样横坐标不连续、或者 n ≤ 3000 时，直接套用这份 20 行一般式模板，简洁且零特判。")],
    cover="覆盖：洛谷 P4781 / 一般拉格朗日插值落地",
    tags=["模型：多项式插值", "O(n²)", "坑：外层求逆与负数取模"],
))

# ================================================================ 主题 2：连续点 O(k) 拉格朗日插值
SEC.append(INTRO(
    "连续点 O(n) 拉格朗日插值：前后缀积 + 阶乘逆元攻克自然数幂和",
    what=[
        P("在绝大多数计数与求和题中，采样点可以由我们自行选取为连续整数 <code>x<sub>i</sub> = i</code>（i = 1, 2, …, m）。"
          "此时第 i 项的分子 <code>∏<sub>j≠i</sub> (k - j)</code> 恰好等于「前缀积 <code>pre[i-1]</code> × 后缀积 <code>suf[i+1]</code>」，"
          "分母 <code>∏<sub>j≠i</sub> (i - j)</code> 恰好化简为 <code>(-1)<sup>m-i</sup> · (i-1)! · (m-i)!</code>，"
          "从而彻底消除内层循环，把单点插值压到<b>严格线性 O(m)</b>！")
    ],
    can=[L([
        "<b>超大范围自然数幂和</b>：S<sub>k</sub>(n) = ∑<sub>i=1..n</sub> i<sup>k</sup> 是关于 n 的 k+1 次多项式，取 m = k+2 个连续点后可在 O(k) 时间内算出 n ≤ 10<sup>9</sup>（甚至 10<sup>18</sup>）、k ≤ 10<sup>6</sup> 的答案；",
        "<b>多项式 DP 外推</b>：树上计数、区间方案数等能证明答案是 d 次多项式的题目，只要能算出前 d+1 项连续点值，即可 O(d) 直接跳到超大 n。"
    ])],
    frame=[
        C(r'''// 连续点 1..m 的 O(m) 拉格朗日插值核心公式
// pre[i] = (k-1)(k-2)...(k-i), suf[i] = (k-i)(k-i-1)...(k-m)
if (k <= m) return y[k]; // 落在采样区间内直接查表
pre[0] = 1;
for (int i = 1; i <= m; ++i) pre[i] = pre[i - 1] * ((k - i) % MOD + MOD) % MOD;
suf[m + 1] = 1;
for (int i = m; i >= 1; --i) suf[i] = suf[i + 1] * ((k - i) % MOD + MOD) % MOD;
long long ans = 0;
for (int i = 1; i <= m; ++i) {
    long long num = pre[i - 1] * suf[i + 1] % MOD;
    long long term = y[i] * num % MOD * invfac[i - 1] % MOD * invfac[m - i] % MOD;
    if ((m - i) & 1) ans = (ans - term + MOD) % MOD;
    else ans = (ans + term) % MOD;
}''', "连续点 O(m) 拉格朗日插值核心框架"),
        DIAG("array",
             cap="连续点 1..5 查询 k=10 时：前后缀积拆分第 i=3 项的分子",
             cells=["i=1: k-1=9", "i=2: k-2=8", "i=3: 跳过", "i=4: k-4=6", "i=5: k-5=5"],
             hl=[0, 1, 3, 4],
             marks={1: "pre[2]=72", 2: "分母=(-1)²·2!·2!=4", 3: "suf[4]=30"},
             note="第 3 项分子 = pre[2] × suf[4] = 72 × 30 = 2160，无需再扫一遍其他点"),
    ],
    cover="覆盖：连续点前后缀积 / 分母阶乘化简 / 示意",
    think=[
        ("当查询点 k 恰好落在已预处理的连续区间 [1, m] 内（比如 k ≤ m）时，连续点前后缀积做法会不会出错？为什么最好开头直接特判返回 y[k]？",
         "结论：前后缀积本身不会除零（分母是阶乘与 k 无关），依然能算出正确答案，但开头特判 k ≤ m 直接返回 y[k] 更安全且省去 O(m) 运算。理由：当 k = p ∈ [1, m] 时，对所有 i ≠ p，pre[i-1] 或 suf[i+1] 必包含因子 (p - p) = 0 从而整项清零，唯独 i = p 项保留为 y[p]；但若 k 取模前已被改写或边界从 0 开始，直接查表能避免一切下标边界隐患。常见错路：忘记处理 k = 0 的情况或把 n 先对 MOD 取模再和 m 比较大小。"),
    ],
))

SEC.append(DERIVE(
    "自然数幂和的多项式次数证明与 O(k) 线性筛预处理",
    [P("问题：为什么 S<sub>k</sub>(n) = ∑<sub>i=1..n</sub> i<sup>k</sup> 一定是关于 n 的 k+1 次多项式？又如何把预处理 1<sup>k</sup>, …, (k+2)<sup>k</sup> 的时间从 O(k log k) 进一步压到 O(k)？")],
    [("① 差分降次法确定多项式次数为 k+1",
      [P("对任意 d 次多项式 P(n)，其一阶差分 ΔP(n) = P(n) - P(n-1) 的最高次项 n<sup>d</sup> 相消，必为 d-1 次多项式；反之，若 ΔF(n) 是 k 次多项式，则原函数 F(n) 必为 k+1 次多项式。"
         "因为 S<sub>k</sub>(n) - S<sub>k</sub>(n-1) = n<sup>k</sup> 是关于 n 的 k 次多项式，所以 S<sub>k</sub>(n) 必为 k+1 次多项式，只需 <b>m = k + 2</b> 个连续点 (1, S<sub>k</sub>(1)), …, (m, S<sub>k</sub>(m)) 即可唯一确定！")],
      [P("验证：k = 1 时 S₁(n) = n(n+1)/2 为 2 次多项式，需 3 点；k = 2 时 S₂(n) = n(n+1)(2n+1)/6 为 3 次多项式，需 4 点。")]),
     ("② 积性函数线性筛压到严格 O(k)",
      [P("因为 f(x) = x<sup>k</sup> 是完全积性函数（(ab)<sup>k</sup> = a<sup>k</sup> b<sup>k</sup>），在线性筛欧拉筛过程中，仅对质数 p 用快速幂算 <code>pw[p] = qpow(p, k)</code>，对合数直接 <code>pw[i * p] = pw[i] * pw[p] % MOD</code>。"
         "由素数定理，[1, m] 内质数个数约 m / ln m，乘以快速幂 O(log k)，总预处理复杂度严格为 O((k / ln k) · log k) = O(k)。")],
      [P("验证：k = 10<sup>6</sup> 时质数仅约 7.8 万个，快速幂总步数不足 1.6×10<sup>6</sup>，比逐个快速幂快 10 倍以上。")])],
    [P("结论：用线性筛求前 k+2 项幂和 + 连续点前后缀积拉格朗日插值，可在严格 O(k) 时间内算出任意 n ≤ 10<sup>9</sup> 的自然数 k 次幂和。")],
    cover="覆盖：差分降次 / 线性筛 O(k) 预处理",
))

SEC.append(WALK(
    "用法 · 连续点拉格朗日插值落地：自然数幂和",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/CF622F" target="_blank" rel="noopener">洛谷 CF622F The Sum of the k-th Powers</a> <span class="badge diff">提高+/省选-</span> —— 英文题中文题意：给定两个整数 n (1 ≤ n ≤ 10<sup>9</sup>) 与 k (0 ≤ k ≤ 10<sup>6</sup>)，求 ∑<sub>i=1..n</sub> i<sup>k</sup> mod (10<sup>9</sup>+7)。')],
    [("① 线性筛预处理 y[1..m] 与阶乘逆元",
      [C(r'''int m = k + 2;
pw[1] = 1;
for (int i = 2; i <= m; ++i) {
    if (!vis[i]) { primes.push_back(i); pw[i] = qpow(i, k); }
    for (int p : primes) {
        if (1LL * i * p > m) break;
        vis[i * p] = true;
        pw[i * p] = pw[i] * pw[p] % MOD;
        if (i % p == 0) break;
    }
}
for (int i = 1; i <= m; ++i) y[i] = (y[i - 1] + pw[i]) % MOD;''', "严格 O(k) 算出前 k+2 个前缀幂和点值")],
      [P("注意当 k = 0 时 <code>qpow(p, 0) = 1</code>，m = 2 得 y[1] = 1, y[2] = 2，插值公式自动给出精确答案 n，无需额外特判。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007LL;

long long qpow(long long a, long long b) {
    long long res = 1;
    a %= MOD;
    while (b > 0) {
        if (b & 1) res = res * a % MOD;
        a = a * a % MOD;
        b >>= 1;
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long n;
    int k;
    if (!(cin >> n >> k)) return 0;

    int m = k + 2;
    vector<long long> pw(m + 1, 0), y(m + 1, 0);
    vector<char> vis(m + 1, 0);
    vector<int> primes;
    pw[1] = 1;
    for (int i = 2; i <= m; ++i) {
        if (!vis[i]) {
            primes.push_back(i);
            pw[i] = qpow(i, k);
        }
        for (int p : primes) {
            if (1LL * i * p > m) break;
            vis[i * p] = 1;
            pw[i * p] = pw[i] * pw[p] % MOD;
            if (i % p == 0) break;
        }
    }
    for (int i = 1; i <= m; ++i) y[i] = (y[i - 1] + pw[i]) % MOD;
    if (n <= m) {
        cout << y[n] << '\n';
        return 0;
    }

    vector<long long> fac(m + 1, 1), invfac(m + 1, 1);
    for (int i = 1; i <= m; ++i) fac[i] = fac[i - 1] * i % MOD;
    invfac[m] = qpow(fac[m], MOD - 2);
    for (int i = m; i >= 1; --i) invfac[i - 1] = invfac[i] * i % MOD;

    long long nm = n % MOD;
    vector<long long> pre(m + 2, 1), suf(m + 2, 1);
    for (int i = 1; i <= m; ++i)
        pre[i] = pre[i - 1] * ((nm - i + MOD) % MOD) % MOD;
    for (int i = m; i >= 1; --i)
        suf[i] = suf[i + 1] * ((nm - i + MOD) % MOD) % MOD;

    long long ans = 0;
    for (int i = 1; i <= m; ++i) {
        long long num = pre[i - 1] * suf[i + 1] % MOD;
        long long term = y[i] * num % MOD * invfac[i - 1] % MOD * invfac[m - i] % MOD;
        if ((m - i) & 1) ans = (ans - term + MOD) % MOD;
        else ans = (ans + term) % MOD;
    }
    cout << ans << '\n';
    return 0;
}''', "洛谷 CF622F 完整可编译代码（C++17）")],
      [P("先用原始 n 判断 <code>if (n &lt;= m)</code> 再做 <code>nm = n % MOD</code>，防止 n ≥ MOD 时模后落入 [1, m] 引发误判；总时间 O(k)，内存约 40 MB。")])],
    [P("竞赛用法：任何自然数幂和（或前缀和套前缀和构成的多项式），只需记住「k 次幂和取 m = k+2 个点 + 前后缀积 + (-1)<sup>m-i</sup> 符号」，O(k) 通杀。")],
    cover="覆盖：自然数幂和 / 洛谷 CF622F",
    tags=["模型：连续点插值", "O(k)", "坑：先判n<=m再取模"],
))

# ================================================================ 主题 3：生成函数入门（OGF / EGF）
SEC.append(INTRO(
    "生成函数入门（OGF 与 EGF）：把组合计数译成形式幂级数",
    what=[
        P("给定数列 {a<sub>n</sub>}，把它的每一项挂在形式变元 x 的幂次上形成无穷级数，称为<b>生成函数</b>："
          "<b>普通型生成函数（OGF）</b>定义为 <code>A(x) = ∑<sub>n≥0</sub> a<sub>n</sub> x<sup>n</sup></code>，用于无标号组合计数；"
          "<b>指数型生成函数（EGF）</b>定义为 <code>Â(x) = ∑<sub>n≥0</sub> a<sub>n</sub> x<sup>n</sup> / n!</code>，用于有标号排列与分配计数。")
    ],
    can=[L([
        "<b>多约束组合计数化简</b>：把每种物品的选取限制写成 OGF 闭合分式后相乘，往往能大量约去分子分母，直接提取 [x<sup>n</sup>] 通项；",
        "<b>有标号排列与错排推导</b>：EGF 乘法自动附带二项式系数 C(n, i)，一行代数方程即可导出错排数、贝尔数与带奇偶限制的染色排列数；",
        "<b>连接多项式算法</b>：当闭合形式无法直接约分时，对生成函数做 NTT 卷积或多项式求逆/ln/exp（第 56~58 节）即可高效提取系数。"
    ])],
    frame=[
        T(["常见约束 / 数列", "对应生成函数（OGF / EGF）", "闭合形式"], [
            ["物品不限量选取 (1, 1, 1, …)", "OGF: 1 + x + x<sup>2</sup> + …", "1 / (1 - x)"],
            ["只能选 k 的倍数 (1, 0, …, x<sup>k</sup>, …)", "OGF: 1 + x<sup>k</sup> + x<sup>2k</sup> + …", "1 / (1 - x<sup>k</sup>)"],
            ["至多选 c 个 (1 + x + … + x<sup>c</sup>)", "OGF: ∑<sub>i=0..c</sub> x<sup>i</sup>", "(1 - x<sup>c+1</sup>) / (1 - x)"],
            ["m 类不限量选 n 个：C(n+m-1, m-1)", "OGF: (1/(1-x))<sup>m</sup>", "1 / (1 - x)<sup>m</sup>"],
            ["任意有标号全集 (a<sub>n</sub> = 1)", "EGF: ∑<sub>n≥0</sub> x<sup>n</sup> / n!", "e<sup>x</sup>"],
            ["仅允许偶数个 / 奇数个（有标号）", "EGF: ∑ x<sup>2k</sup>/(2k)! 与 ∑ x<sup>2k+1</sup>/(2k+1)!", "(e<sup>x</sup> + e<sup>-x</sup>)/2 与 (e<sup>x</sup> - e<sup>-x</sup>)/2"],
        ]),
        DIAG("compare",
             cap="OGF 无标号组合计数 vs EGF 有标号排列计数对比",
             left=("OGF：普通型生成函数 ∑ a_n x^n", [
                 "适用：无标号物品选法、背包方案数、分拆数",
                 "乘法系数：c_n = ∑ a_i · b_{n-i}（普通卷积）",
                 "常用工具：等比级数约分 + 广义二项式定理",
             ]),
             right=("EGF：指数型生成函数 ∑ a_n x^n / n!", [
                 "适用：有标号排列、字符串涂色、错排、图计数",
                 "乘法系数：c_n = ∑ C(n, i) · a_i · b_{n-i}（二项卷积）",
                 "常用工具：e^x / e^{-x} 展开，提取系数乘 n!",
             ])),
    ],
    cover="覆盖：OGF 与 EGF 定义 / 闭合形式速查表 / 选型对比",
    think=[
        ("什么时候该列 OGF，什么时候必须列 EGF？请以“选出 n 个球（有红蓝两种颜色，红球必须偶数个）”在“球无编号不计顺序”和“排成一列计顺序”两种问法下对比。",
         "结论：不计顺序（无标号）列 OGF，排成一列计顺序（有标号位置）列 EGF。理由：不计顺序时只关心红球和蓝球各自选了几个，OGF 相乘为 [1/(1-x²)]·[1/(1-x)]；排成一列时红球占用哪些位置还要乘组合数 C(n, i)，恰好对应 EGF 相乘 [(e^x+e^{-x})/2]·e^x = (e^{2x}+1)/2，提取 n![x^n] 立刻得 2^{n-1}（n ≥ 1）。常见错路：排列计数误用 OGF 漏掉位置分配的二项式系数。"),
    ],
))

SEC.append(DERIVE(
    "生成函数的三大代数法则：OGF 约分、广义二项式展开与 EGF 乘法",
    [P("问题：生成函数是无穷项级数，为什么可以放心当成普通分式做约分和展开，且 EGF 相乘后系数里怎么会自动冒出组合数 C(n, i)？")],
    [("① OGF 乘法对应普通卷积，分式约分消除约束",
      [P("两类独立物品的 OGF 分别为 A(x) 与 B(x)，乘积中 x<sup>n</sup> 的系数恰好是 ∑<sub>i+j=n</sub> a<sub>i</sub> b<sub>j</sub>，即第一类选 i 个、第二类选 j 个的总方案数。"
         "例如物品甲只能选偶数个（OGF 为 1/(1-x<sup>2</sup>)），物品乙至多选 1 个（OGF 为 1+x = (1-x<sup>2</sup>)/(1-x)），两者相乘立刻约去 (1-x<sup>2</sup>)，化简为 1/(1-x)。")],
      [P("验证：任意非负整数 n 都能唯一写成「偶数 + 0 或 1」，方案数恒为 1，与 [x<sup>n</sup>] 1/(1-x) = 1 完全吻合。")]),
     ("② 广义二项式展开提取 [xⁿ] 系数",
      [P("对任意正整数 m，<code>1 / (1 - x)<sup>m</sup> = ∑<sub>n≥0</sub> C(n + m - 1, m - 1) x<sup>n</sup></code>。"
         "组合证明极为直观：1/(1-x)<sup>m</sup> 是 m 个 (1+x+x<sup>2</sup>+…) 的乘积，[x<sup>n</sup>] 系数就是从 m 个可空盒子里共取 n 个无标号物品的方案数，由隔板法直接得 C(n+m-1, m-1)。")],
      [P("验证：m = 5 时，[x<sup>n</sup>] 1/(1-x)<sup>5</sup> = C(n+4, 4) = (n+1)(n+2)(n+3)(n+4)/24。")]),
     ("③ EGF 乘法自动附带二项式系数 C(n, i)",
      [P("把两个 EGF 相乘：<code>(∑ a<sub>i</sub> x<sup>i</sup>/i!) · (∑ b<sub>j</sub> x<sup>j</sup>/j!)</code> 中 x<sup>n</sup>/n! 的系数为："
         "<code>n! · ∑<sub>i+j=n</sub> (a<sub>i</sub>/i!) · (b<sub>j</sub>/j!) = ∑<sub>i=0..n</sub> C(n, i) a<sub>i</sub> b<sub>n-i</sub></code>。"
         "这恰好对应「从 n 个有标号位置中挑出 i 个分给结构 A，其余 n-i 个分给结构 B」的全部方案。")],
      [P("验证：错排与不动点构成全部排列，故 e<sup>x</sup> · D(x) = ∑ n!·x<sup>n</sup>/n! = 1/(1-x)，立得错排 EGF D(x) = e<sup>-x</sup>/(1-x)。")])],
    [P("结论：形式幂级数运算在代数环中严格成立，掌握 OGF 约分、1/(1-x)<sup>m</sup> 展开与 EGF 二项卷积即可解决一大类计数问题。")],
    cover="覆盖：OGF 约分 / 广义二项式 / EGF 乘法推导",
    think=[
        ("在形式幂级数运算里，写 1/(1-x) = 1 + x + x² + … 时为什么不需要讨论高等数学里的收敛半径 |x| < 1？",
         "结论：因为组合计数使用的是「形式幂级数环」，x 只是一个占位符号而非带入具体数值的实变量。理由：在形式幂级数环中，两个级数相乘只要每项 x^n 的系数都是有限和就完全合法；(1-x)(1+x+x²+…) 的每一项 x^n（n ≥ 1）系数都是 1 - 1 = 0，常数项为 1，因此 1+x+x²+… 是 (1-x) 在该环里的精确代数逆元，与分析学收敛性无关。常见错路：误以为需要限制 x 取值范围而怀疑等式在计数中的合法性。"),
    ],
))

SEC.append(WALK(
    "用法 · OGF 闭合化简落地：能量石选法计数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2000" target="_blank" rel="noopener">洛谷 P2000 拯救世界</a> <span class="badge diff">提高+/省选-</span> —— 10 种能量石各有数量约束（6/4/2/8/10 的倍数，或至多 9/5/7/1/3 块），求总共选出 n (1 ≤ n ≤ 10<sup>100000</sup>) 块能量石的精确方案数（无取模）。')],
    [("① 列出 10 个 OGF 并全部约分为 1 / (1-x)⁵",
      [C(r'''// 10 种能量石的 OGF 乘积：
// 倍数约束：1/(1-x^6) * 1/(1-x^4) * 1/(1-x^2) * 1/(1-x^8) * 1/(1-x^10)
// 上限约束：(1-x^10)/(1-x) * (1-x^6)/(1-x) * (1-x^8)/(1-x) * (1-x^2)/(1-x) * (1-x^4)/(1-x)
// 分子分母中的 (1-x^2)(1-x^4)(1-x^6)(1-x^8)(1-x^10) 全部抵消！
// 化简结果：G(x) = 1 / (1 - x)^5
// 提取 [x^n] G(x) = C(n + 4, 4) = (n+1)(n+2)(n+3)(n+4) / 24''', "OGF 约分推导注释")],
      [P("原本需要 10 重背包的约束经 OGF 相乘约分后化为一个极简闭合公式 <code>(n+1)(n+2)(n+3)(n+4) / 24</code>。")]),
     ("② 用 NTT 大整数乘法处理 10 万位 n 并除以 24",
      [C(r'''// 按十进制单数字存储（每位 0..9），长度 ≤ 4e5 时卷积最大系数
// ≤ 81 * 2e5 = 1.62e7 << 998244353，单次 NTT 无精度误差且 O(L log L)
vector<int> p1 = big_mul(add_small(num, 1), add_small(num, 2));
vector<int> p2 = big_mul(add_small(num, 3), add_small(num, 4));
vector<int> ans = div_small(big_mul(p1, p2), 24);''', "高精度乘法（NTT 详见第 56 节）+ 除以 24")],
      [P("因 n 达 10<sup>5</sup> 位，朴素 O(L<sup>2</sup>) 高精乘会超时；以十进制每位为系数做模 998244353 的 NTT 卷积（第 56 节将系统推导原理），再从高位到低位除以 24 即可精确 AC。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 998244353LL;
const long long G = 3LL;

long long qpow(long long a, long long b) {
    long long res = 1;
    while (b > 0) {
        if (b & 1) res = res * a % MOD;
        a = a * a % MOD;
        b >>= 1;
    }
    return res;
}

void ntt(vector<long long> &a, bool invert) {
    int n = (int)a.size();
    for (int i = 1, j = 0; i < n; ++i) {
        int bit = n >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) swap(a[i], a[j]);
    }
    for (int len = 2; len <= n; len <<= 1) {
        long long wlen = qpow(G, (MOD - 1) / len);
        if (invert) wlen = qpow(wlen, MOD - 2);
        for (int i = 0; i < n; i += len) {
            long long w = 1;
            int half = len >> 1;
            for (int j = 0; j < half; ++j) {
                long long u = a[i + j];
                long long v = a[i + j + half] * w % MOD;
                a[i + j] = (u + v < MOD ? u + v : u + v - MOD);
                a[i + j + half] = (u - v >= 0 ? u - v : u - v + MOD);
                w = w * wlen % MOD;
            }
        }
    }
    if (invert) {
        long long inv_n = qpow(n, MOD - 2);
        for (long long &x : a) x = x * inv_n % MOD;
    }
}

vector<int> add_small(vector<int> a, int v) {
    int carry = v;
    for (size_t i = 0; i < a.size() && carry; ++i) {
        int s = a[i] + carry;
        a[i] = s % 10;
        carry = s / 10;
    }
    while (carry) { a.push_back(carry % 10); carry /= 10; }
    return a;
}

vector<int> big_mul(const vector<int> &a, const vector<int> &b) {
    int need = (int)a.size() + (int)b.size();
    int sz = 1;
    while (sz < need) sz <<= 1;
    vector<long long> fa(sz, 0), fb(sz, 0);
    for (size_t i = 0; i < a.size(); ++i) fa[i] = a[i];
    for (size_t i = 0; i < b.size(); ++i) fb[i] = b[i];
    ntt(fa, false);
    ntt(fb, false);
    for (int i = 0; i < sz; ++i) fa[i] = fa[i] * fb[i] % MOD;
    ntt(fa, true);
    vector<int> res(sz, 0);
    long long carry = 0;
    for (int i = 0; i < sz; ++i) {
        long long cur = fa[i] + carry;
        res[i] = (int)(cur % 10);
        carry = cur / 10;
    }
    while (carry) { res.push_back((int)(carry % 10)); carry /= 10; }
    while (res.size() > 1 && res.back() == 0) res.pop_back();
    return res;
}

vector<int> div_small(vector<int> a, int d) {
    int rem = 0;
    for (int i = (int)a.size() - 1; i >= 0; --i) {
        int cur = rem * 10 + a[i];
        a[i] = cur / d;
        rem = cur % d;
    }
    while (a.size() > 1 && a.back() == 0) a.pop_back();
    return a;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    if (!(cin >> s)) return 0;
    vector<int> num(s.size());
    for (size_t i = 0; i < s.size(); ++i) num[i] = s[s.size() - 1 - i] - '0';
    vector<int> p1 = big_mul(add_small(num, 1), add_small(num, 2));
    vector<int> p2 = big_mul(add_small(num, 3), add_small(num, 4));
    vector<int> ans = div_small(big_mul(p1, p2), 24);
    for (int i = (int)ans.size() - 1; i >= 0; --i) cout << ans[i];
    cout << '\n';
    return 0;
}''', "洛谷 P2000 完整可编译代码（C++17）")],
      [P("十进制单数字 NTT 卷积最大系数仅 1.62×10<sup>7</sup> 远小于 998244353，零浮点精度风险，L = 10<sup>5</sup> 时总耗时约 0.2s。")])],
    [P("竞赛用法：见到多种物品各有倍数/上限限制的组合计数，第一步永远是写出每种物品的 OGF 分式并相乘观察能否约分，约完后剩下的有限分子可容斥展开（见挑战 1）。")],
    cover="覆盖：OGF 约分 / 洛谷 P2000",
    tags=["模型：OGF闭合化简", "O(L log L)", "坑：大数NTT防超时"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（连续点插值漏掉 (-1)<sup>m-i</sup> 符号）：</b>分母 ∏<sub>j≠i</sub> (i - j) 在 j &gt; i 时贡献了 m-i 个负号，忘判 <code>(m - i) &amp; 1</code> 会直接 WA。",
    "<b>错 2（先对 n 取模再判 n ≤ m）：</b>在 CF622F 等题中若先令 <code>n %= MOD</code> 再判断 <code>n &lt;= m</code>，当原 n ≥ MOD 且余数 ≤ m 时会错误地直接返回 y[n%MOD]。",
    "<b>错 3（拉格朗日插值把求逆放在内层循环）：</b>每次除法都调一次 <code>qpow</code> 会让 O(n<sup>2</sup>) 退化为 O(n<sup>2</sup> log p)，n = 2000~5000 时极易 TLE。",
    "<b>错 4（混淆 OGF 与 EGF 或提取 EGF 系数忘乘 n!）：</b>有标号排列计数漏用 EGF，或在 EGF 算出 [x<sup>n</sup>] 系数后忘记乘回 n!。",
]))

SEC.append(REPRO(
    "关掉页面独立默写两份模板：一般点集 O(n²) 拉格朗日插值与连续点 O(k) 自然数幂和插值，用暴力循环求 ∑ i^k 对拍验证 k ∈ [0, 20], n ∈ [1, 500]。",
    "手推一遍三个经典生成函数闭合式：1）洛谷 P2000 的 10 个 OGF 约分；2）错排数 EGF D(x) = e^{-x}/(1-x)；3）偶红任意蓝球的 EGF 与 OGF 差异。",
))

M = MATH("数学补给：多项式次数估计与模合数组合数技巧", [
    P("<b>1. 如何判断答案是几次多项式：</b>若数列 f(n) 满足一阶差分是 k 次多项式，则 f(n) 是 k+1 次多项式；每做一次前缀和，多项式次数恰好加 1。"
      "确认次数上界为 d 后，只需算出 d+1 个连续点值即可无损外推，多取几个点也不会影响正确性（最高次系数自动为 0）。"),
    P("<b>2. 模合数 M 计算小下指标组合数 C(u, n) mod M：</b>当 n 很小（如挑战 1 中 n ≤ 10）且 M 非质数（如 2004）时，n! 与 M 不互质无法求逆。"
      "因为 C(u, n) = u(u-1)···(u-n+1) / n! 必为整数，只需在模 <code>M · n!</code> 下连乘分子得到 P，再做整数除法 <code>(P / n!) % M</code> 即可完全避开逆元！"),
    P("<b>3. 空间估算：</b>CF622F 中 k = 10<sup>6</sup>，5 个 <code>long long</code> 数组（pw, y, fac, invfac, pre, suf）共约 48 MB，轻松满足 256 MB 内存限制。"),
])

CHECK = [
    "能独立写出一般点集 O(n²) 与连续点 O(m) 两套拉格朗日插值，并解释分母 (-1)^(m-i) 与前后缀积的推导。",
    "能用差分降次法判断前缀和类问题的多项式次数，并用线性筛在严格 O(k) 内完成自然数幂和预处理。",
    "能熟练写出倍数、上限、不限量、奇偶限制的 OGF / EGF，区分无标号组合与有标号排列并提取 [x^n] 系数。",
]

CH1 = CH(
    "[CEOI2004] Sweets", "P6078", "省选-",
    "https://www.luogu.com.cn/problem/P6078",
    [P("有 n (1 ≤ n ≤ 10) 罐不同口味的糖果，第 i 罐有 m<sub>i</sub> (0 ≤ m<sub>i</sub> ≤ 10<sup>7</sup>) 颗。"
       "求总共拿取糖果数在闭区间 [a, b] (0 ≤ a ≤ b ≤ 10<sup>7</sup>) 内的不同方案数，答案对 2004 取模。")],
    sample="输入：\n2 1 3\n3\n5\n\n输出：\n9",
    hint=[
        "把每种糖果至多拿 m_i 颗写成 OGF 乘积 ∏ (1 - x^{m_i+1}) / (1 - x)，再乘 1/(1-x) 一次性求前缀和 [0..S]！",
        "分子只有 n ≤ 10 项，2^n ≤ 1024 可直接暴力展开；模数 2004 非质数，用「先模 2004·n! 再整除 n!」精确算 C(u, n) mod 2004。",
    ],
    idea=[
        "选出恰好 s 颗糖果的 OGF 为 F(x) = (1/(1-x)^n) · ∏_{i=1..n} (1 - x^{m_i+1})；要求总和在 [0, S] 内的方案数，只需再乘一个 1/(1-x)，提取 [x^S] (1/(1-x)^{n+1}) · ∏ (1 - x^{m_i+1})。",
        "枚举子集 T ⊆ {1..n} 展开分子（共 2^n ≤ 1024 项），若子集和 sum = ∑_{i∈T} (m_i+1) ≤ S，则该项贡献 (-1)^{|T|} · C(S - sum + n, n)。",
        "因为 2004 不是质数且 n ≤ 10，令 bigM = 2004 × n! ≈ 7.27×10^9，用 __int128 在模 bigM 下连乘 u(u-1)···(u-n+1)，再整除 n! 并对 2004 取模即可精确求出 C(u, n) mod 2004。",
        "答案即为 solve(b) - solve(a - 1)（特判 a = 0 时不减）；时间复杂度 O(n · 2^n)，空间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 2004LL;

int n;
long long m[15], facn = 1, bigM;

long long comb_mod(long long u) {
    if (u < n) return 0;
    __int128 prod = 1;
    for (int i = 0; i < n; ++i) {
        prod = prod * (u - i) % bigM;
    }
    return (long long)(prod / facn) % MOD;
}

long long solve(long long S) {
    if (S < 0) return 0;
    long long ans = 0;
    int total = 1 << n;
    for (int mask = 0; mask < total; ++mask) {
        long long sum = 0;
        int bits = 0;
        for (int i = 0; i < n; ++i) {
            if ((mask >> i) & 1) {
                sum += m[i] + 1;
                ++bits;
            }
        }
        if (sum > S) continue;
        long long c = comb_mod(S - sum + n);
        if (bits & 1) ans = (ans - c + MOD) % MOD;
        else ans = (ans + c) % MOD;
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long a, b;
    if (!(cin >> n >> a >> b)) return 0;
    for (int i = 0; i < n; ++i) cin >> m[i];
    for (int i = 1; i <= n; ++i) facn *= i;
    bigM = MOD * facn;

    long long ans = (solve(b) - solve(a - 1) + MOD) % MOD;
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("bigM = MOD * facn; ... prod = prod * (u - i) % bigM;", "利用模 M·n! 保留整除信息，零逆元精确算出合数模下的组合数"),
        ("comb_mod(S - sum + n)", "提取 [x^{S-sum}] 1/(1-x)^{n+1} = C(S - sum + n, n)，一步涵盖 [0..S] 前缀和"),
        ("solve(b) - solve(a - 1)", "区间前缀和差分，a = 0 时 solve(-1) 自动返回 0"),
    ],
    pitfalls=[
        "忘记把分母次幂从 n 加 1 变成 n+1（乘一个 1/(1-x) 做前缀和），导致只算了恰好等于 S 的方案数。",
        "试图用费马小定理在模 2004 下求 n! 的逆元导致错误，或计算 prod 时忘记用 __int128 导致 10^7 × 7×10^9 溢出 long long。",
    ],
)

CH2 = CH(
    "[SDOI2016] 排列计数", "P4071", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P4071",
    [P("共有 T (1 ≤ T ≤ 5×10<sup>5</sup>) 组询问，每组给出 n, m (1 ≤ n ≤ 10<sup>6</sup>, 0 ≤ m ≤ n)，求 1..n 的所有排列中恰好有 m 个位置满足 a<sub>i</sub> = i（不动点）的排列数，对 10<sup>9</sup>+7 取模。")],
    sample="输入：\n5\n1 0\n1 1\n5 2\n100 50\n10000 5000\n\n输出：\n0\n1\n20\n578028887\n60695423",
    hint=[
        "先选出哪 m 个位置做不动点（共 C(n, m) 种），剩下 n-m 个位置必须全部错排（a_i ≠ i）。",
        "利用 EGF 等式 e^x · D(x) = 1/(1-x) 推出错排数 D_k 的递推式 D_k = (k-1)(D_{k-1} + D_{k-2})，预处理后 O(1) 回答每组询问。",
    ],
    idea=[
        "任意排列唯一分解为「不动点集合（EGF 为 e^x）」与「剩余元素的错排（EGF 为 D(x)）」的有标号合并，故 e^x · D(x) = 1/(1-x)，即 D(x) = e^{-x}/(1-x)。",
        "对 (1-x)D(x) = e^{-x} 两边求导得 (1-x)D'(x) - D(x) = -e^{-x} = -(1-x)D(x)，整理并比较 [x^{k-1}/(k-1)!] 系数立得线性递推 D_k = (k-1)(D_{k-1} + D_{k-2})，初值 D_0 = 1, D_1 = 0。",
        "O(N) 预处理 10^6 以内的阶乘 fac、阶乘逆元 invfac 与错排数组 D。",
        "每组询问 O(1) 输出 C(n, m) · D_{n-m} mod (10^9+7)；总时间 O(N + T)，空间 O(N)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000000;
const long long MOD = 1000000007LL;

long long fac[MAXN + 5], invfac[MAXN + 5], der[MAXN + 5];

long long qpow(long long a, long long b) {
    long long res = 1;
    while (b > 0) {
        if (b & 1) res = res * a % MOD;
        a = a * a % MOD;
        b >>= 1;
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    fac[0] = 1;
    for (int i = 1; i <= MAXN; ++i) fac[i] = fac[i - 1] * i % MOD;
    invfac[MAXN] = qpow(fac[MAXN], MOD - 2);
    for (int i = MAXN; i >= 1; --i) invfac[i - 1] = invfac[i] * i % MOD;

    der[0] = 1;
    der[1] = 0;
    for (int i = 2; i <= MAXN; ++i)
        der[i] = (i - 1LL) * (der[i - 1] + der[i - 2]) % MOD;

    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n, m;
        cin >> n >> m;
        if (m > n) {
            cout << 0 << '\n';
            continue;
        }
        long long comb = fac[n] * invfac[m] % MOD * invfac[n - m] % MOD;
        cout << comb * der[n - m] % MOD << '\n';
    }
    return 0;
}''',
    explain=[
        ("der[0] = 1; der[1] = 0;", "0 个元素的空错排有 1 种（对应 m == n 时答案恒为 1），1 个元素无法错排为 0"),
        ("der[i] = (i - 1LL) * (der[i - 1] + der[i - 2]) % MOD;", "由 EGF D(x) = e^{-x}/(1-x) 求导导出的 O(N) 线性递推"),
        ("long long comb = fac[n] * invfac[m] % MOD * invfac[n - m] % MOD;", "O(1) 计算组合数乘错排数，支撑 5×10^5 组高频询问"),
    ],
    pitfalls=[
        "把 der[0] 误设为 0，导致 m == n 的全部测试点错误输出 0（应为 1）。",
        "在多达 5×10^5 组询问里使用 cin/cout 未关闭同步流，或者每次用 endl 刷新缓冲区导致 TLE。",
    ],
)

LESSONS = [LESSON(
    55, "拉格朗日插值与生成函数入门（OGF / EGF）",
    "掌握一般点集 O(n²) 与连续点 O(k) 拉格朗日插值，并入门 OGF 无标号组合与 EGF 有标号排列的代数化简。",
    80, ["拉格朗日插值", "OGF", "EGF", "生成函数"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 拉格朗日插值 / 普通生成函数 / 指数生成函数", "《具体数学》第 7 章 · 生成函数"],
)]
