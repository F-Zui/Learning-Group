# -*- coding: utf-8 -*-
"""第 50 节 · Lucas 定理与扩展 Lucas 定理（exLucas）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "当组合数 C(n, m) mod P 中的 n、m 高达 10<sup>18</sup> 而模数 P 较小时（如 P ≤ 10<sup>6</sup>），"
    "不仅无法 O(n) 预处理阶乘，更致命的是当 P ≤ n 时分母 m!(n-m)! 可能含有因子 P，直接求逆元会彻底失效。"
    "本节先用 <b>Lucas 定理</b>在质数模下按 p 进制逐位拆解大组合数，再推进到任意合数模下的<b>扩展 Lucas 定理（exLucas）</b>。"
))
SEC.append(Q(
    "核心直觉：质数模靠 (1+x)<sup>p</sup> ≡ 1+x<sup>p</sup> 按 p 进制拆位；任意合数模则分解 P = ∏ p<sub>i</sub><sup>k<sub>i</sub></sup>，把因子 p 剥离计数后再 CRT 合并。"
))

# ================================================================ 主题 1：Lucas 定理
SEC.append(INTRO(
    "Lucas 定理：质数模下的 p 进制组合数拆解",
    what=[
        P("对任意质数 p 与非负整数 n, m，Lucas 定理给出同余恒等式："
          "<b>C(n, m) ≡ C(⌊n / p⌋, ⌊m / p⌋) · C(n mod p, m mod p) (mod p)</b>（约定 a &lt; b 时 C(a, b) = 0）。"
          "反复展开即把 n、m 写成 p 进制后逐位求小组合数再连乘。")
    ],
    can=[L([
        "预处理 0..p-1 的阶乘与阶乘逆元仅需 O(p)，单次查询 C(n, m) mod p 仅需 O(log<sub>p</sub> n)；",
        "支持 n, m 高达 10<sup>18</sup>（只要质数模 p ≤ 10<sup>6</sup> 即可预处理）；",
        "特例推论（p = 2）：C(n, m) 为奇数当且仅当二进制下 (n &amp; m) == m（即 m 是 n 的二进制子集）。"
    ])],
    frame=[
        C(r'''// 前提：p 为质数，已预处理 0..p-1 的阶乘 fac[] 与逆元 invf[]
long long C_small(long long n, long long m, long long p) {
    if (m > n) return 0;
    return fac[n] * invf[m] % p * invf[n - m] % p;
}
long long lucas(long long n, long long m, long long p) {
    if (m == 0) return 1;
    return lucas(n / p, m / p, p) * C_small(n % p, m % p, p) % p;
}''', "Lucas 定理最小骨架"),
        T(["核心量", "取值范围与含义"], [
            ["fac[0..p-1]", "阶乘模 p，只预处理到 p - 1 即可（不含 0 因子）"],
            ["invf[0..p-1]", "由 invf[p-1] = qpow(fac[p-1], p-2, p) 倒推 O(p) 算出"],
            ["C_small(a, b, p)", "处理 0 ≤ a, b &lt; p 的基础组合数，a &lt; b 必须返回 0"],
        ]),
        DIAG("steps", cap="Lucas 定理按 p = 3 进制拆解 C(13, 5) mod 3",
             items=["写成 3 进制：13 = (111)_3，5 = (012)_3",
                    "逐位算小组合数：C(1,0)=1，C(1,1)=1，C(1,2)=0",
                    "连乘取模：1 × 1 × 0 ≡ 0 (mod 3)"]),
    ],
    cover="覆盖：Lucas 定理定义 / 骨架 / p 进制视图",
    think=[
        ("如果题目给定的模数 p 不是质数（例如 p = 4 或 p = 6），直接套用 Lucas 定理会在哪一步出错？",
         "结论：当 p 为合数时，Lucas 定理依赖的核心同余式 (1 + x)<sup>p</sup> ≡ 1 + x<sup>p</sup> (mod p) 不再成立，算出的余数直接错误。"
         "理由：若 p 有真因子 d（1 &lt; d &lt; p），则 C(p, d) 不一定被 p 整除（例如 p = 4 时 C(4, 2) = 6 ≡ 2 ≠ 0 (mod 4)），"
         "二项式展开中的中间交叉项无法消去，拆成 p 进制乘积的结论彻底失效，而且分母逆元也可能根本不存在。"
         "常见错路：没确认题目模数是否为质数就直接套 Lucas，在合数模测试点全部 WA，遇到合数模必须改用 exLucas。"),
    ],
))

SEC.append(DERIVE(
    "Lucas 定理的二项式展开证明",
    [P("问题：为什么大组合数 C(n, m) 在质数模 p 下可以只保留 p 进制各位独立相乘，而不必考虑进位与因子 p 的约分？")],
    [("① 质数模下的关键引理：(1 + x)<sup>p</sup> ≡ 1 + x<sup>p</sup> (mod p)",
      [P("对任意 1 ≤ k ≤ p - 1，组合数 C(p, k) = p! / (k!(p - k)!) 分子含质因子 p，"
         "而分母 k!(p - k)! 中每个因子都严格小于 p，与 p 互质，因此 p 整除 C(p, k)。"
         "于是二项式展开中间项全部归零，仅剩首尾两项：(1 + x)<sup>p</sup> ≡ 1 + x<sup>p</sup> (mod p)。")],
      [P("验证：取 p = 5，(1 + x)<sup>5</sup> = 1 + 5x + 10x<sup>2</sup> + 10x<sup>3</sup> + 5x<sup>4</sup> + x<sup>5</sup> ≡ 1 + x<sup>5</sup> (mod 5)。")]),
     ("② 对比 (1 + x)<sup>n</sup> 两侧 x<sup>m</sup> 的系数",
      [P("设 n = q<sub>n</sub> p + r<sub>n</sub>，m = q<sub>m</sub> p + r<sub>m</sub>（0 ≤ r<sub>n</sub>, r<sub>m</sub> &lt; p）。利用引理得："),
       P("(1 + x)<sup>n</sup> = [(1 + x)<sup>p</sup>]<sup>q<sub>n</sub></sup> (1 + x)<sup>r<sub>n</sub></sup> ≡ (1 + x<sup>p</sup>)<sup>q<sub>n</sub></sup> (1 + x)<sup>r<sub>n</sub></sup> (mod p)。"),
       P("因为 0 ≤ r<sub>n</sub>, r<sub>m</sub> &lt; p，右端要凑出 x<sup>m</sup> = x<sup>q<sub>m</sub> p + r<sub>m</sub></sup> 的方式唯一："
         "左因子取 q<sub>m</sub> 次 x<sup>p</sup>（系数 C(q<sub>n</sub>, q<sub>m</sub>)），右因子取 r<sub>m</sub> 次 x（系数 C(r<sub>n</sub>, r<sub>m</sub>)）。"
         "对比左右两边 x<sup>m</sup> 的系数即证！")],
      [P("验证：n = 7 = 2×3 + 1，m = 4 = 1×3 + 1，p = 3。直接算 C(7, 4) = 35 ≡ 2 (mod 3)；"
         "用定理拆解得 C(2, 1) · C(1, 1) = 2 × 1 = 2 (mod 3)，完全一致。")])],
    [P("结论：对质数 p，C(n, m) ≡ C(⌊n/p⌋, ⌊m/p⌋) · C(n mod p, m mod p) (mod p)，递归 O(log<sub>p</sub> n) 层即可算完。")],
    cover="覆盖：Lucas 定理完整证明",
))

SEC.append(WALK(
    "Lucas 定理落地：大组合数质数取模",
    [P('例题 · 【模板】卢卡斯定理 · <a href="https://www.luogu.com.cn/problem/P3807" target="_blank" rel="noopener">洛谷 P3807</a> '
       '<span class="badge diff">提高+</span> —— T 组数据（T ≤ 10），给定正整数 n, m 与质数 p（1 ≤ n, m, p ≤ 10<sup>5</sup>），求 C(n + m, n) mod p。')],
    [("① 每组按当前 p 预处理 0..p-1 阶乘与逆元",
      [C(r'''void prep(int p) {
    fac[0] = 1;
    for (int i = 1; i < p; ++i) fac[i] = fac[i - 1] * i % p;
    invf[p - 1] = qpow(fac[p - 1], p - 2, p);
    for (int i = p - 1; i >= 1; --i) invf[i - 1] = invf[i] * i % p;
}''', "O(p) 线性预处理阶乘逆元")],
      [P("每组数据的质数 p 可能不同，必须按组重新预处理；同时只需算到 p - 1，用一次快速幂求 invf[p - 1] 后倒推即可把预处理压到 O(p)。")]),
     ("② 完整程序（P3807 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXP = 100005;
long long fac[MAXP], invf[MAXP];

long long qpow(long long a, long long b, long long p) {
    long long r = 1;
    for (a %= p; b; b >>= 1, a = a * a % p)
        if (b & 1) r = r * a % p;
    return r;
}

void prep(int p) {
    fac[0] = 1;
    for (int i = 1; i < p; ++i) fac[i] = fac[i - 1] * i % p;
    invf[p - 1] = qpow(fac[p - 1], p - 2, p);
    for (int i = p - 1; i >= 1; --i) invf[i - 1] = invf[i] * i % p;
}

long long C_small(long long n, long long m, long long p) {
    if (m > n) return 0;
    return fac[n] * invf[m] % p * invf[n - m] % p;
}

long long lucas(long long n, long long m, long long p) {
    if (m == 0) return 1;
    return lucas(n / p, m / p, p) * C_small(n % p, m % p, p) % p;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) {
        long long n, m, p;
        cin >> n >> m >> p;
        prep((int)p);
        cout << lucas(n + m, n, p) << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(T · (p + log<sub>p</sub>(n+m)))，空间 O(p)。注意读入后调用的是 lucas(n + m, n, p)，而非 lucas(n, m, p)。")])],
    [P("竞赛用法：模数是 ≤ 10<sup>6</sup> 的质数、且 n ≥ p 时立刻用 Lucas；若 m &gt; n 忘记在 C_small 返回 0 会触发数组负下标越界 RE。")],
    cover="覆盖：洛谷 P3807 / Lucas 定理落地",
    tags=["模型：质数模大组合数", "O(p + log_p n)", "坑：m > n 判 0"],
    think=[
        ("在 P3807 中，n, m ≤ 10<sup>5</sup>，为什么不能直接预处理到 2×10<sup>5</sup> 的阶乘，而必须用 Lucas？",
         "结论：一旦 p ≤ n + m，直接算 fac[n + m] mod p 会因为包含因子 p 而变成 0，无法求分母逆元，也不能反映分子分母约掉因子 p 后的真实余数。"
         "理由：例如 n = 3, m = 2, p = 5 时，C(5, 3) = 10 ≡ 0 (mod 5) 看似碰巧为 0；但当 n = 5, m = 2, p = 5 时，C(7, 5) = 21 ≡ 1 (mod 5)，"
         "分子 7! 与分母 5! 都恰好含一个因子 5，约分后余数为 1，直接模 5 却会得到 0 / 0。"
         "常见错路：只看到 n + m ≤ 2×10<sup>5</sup> 觉得数组开得下，忽略了 p 可能比 n + m 小，结果在 p ≤ n + m 的测试点全挂。"),
    ],
))

# ================================================================ 主题 2：扩展 Lucas 定理（exLucas）
SEC.append(INTRO(
    "扩展 Lucas 定理（exLucas）：任意合数模下的大组合数求解",
    what=[
        P("扩展 Lucas 并非真正意义上的「Lucas 推广」，而是一套完整的数论组合拳：对任意正整数模数 P，"
          "先质因数分解 <b>P = ∏ p<sub>i</sub><sup>k<sub>i</sub></sup></b>，再对每个质数幂独立计算 <b>C(n, m) mod p<sub>i</sub><sup>k<sub>i</sub></sup></b>，"
          "最后用中国剩余定理（CRT）合并所有同余方程。")
    ],
    can=[L([
        "处理任意合数模 P（允许含平方因子，要求各 p<sub>i</sub><sup>k<sub>i</sub></sup> ≤ 10<sup>6</sup>），支持 n, m ≤ 10<sup>18</sup>；",
        "核心操作是将 n! 拆为「p 的幂次 p<sup>v<sub>p</sub>(n!)</sup>」与「与 p 互质的余数 F(n)」，彻底解决模 p<sup>k</sup> 逆元不存在的问题；",
        "总时间复杂度 O(∑ p<sub>i</sub><sup>k<sub>i</sub></sup> + log<sup>2</sup> n)（预处理单周期前缀积后）。"
    ])],
    frame=[
        C(r'''// 对单个质数幂 pk = p^k 计算 C(n, m) mod pk：
// 1. 勒让德公式算最终剩余的 p 因子次数：cnt = vp(n!) - vp(m!) - vp((n-m)!)
// 2. 若 cnt >= k，说明 C(n, m) 被 p^k 整除，直接返回 0
// 3. 否则计算 F(n) * inv(F(m), pk) * inv(F(n-m), pk) * p^cnt % pk''', "单质数幂求解框架"),
        DIAG("compare", cap="Lucas 定理 vs 扩展 Lucas（exLucas）适用条件对比",
             left=("Lucas 定理", [
                 "严格要求模数 p 是质数",
                 "按 p 进制逐位拆小组合数",
                 "逆元可直接用费马小定理 a^(p-2)",
             ]),
             right=("exLucas 算法", [
                 "任意正整数模数 P 均适用（含平方因子）",
                 "质因数分解 + 剥离因子 p 算 F(n) + CRT 合并",
                 "模 p^k 求逆元必须用 exgcd（不能用费马小定理）",
             ])),
    ],
    cover="覆盖：exLucas 三步架构 / 与 Lucas 对比",
    think=[
        ("在 exLucas 计算 F(m)<sup>-1</sup> mod p<sup>k</sup> 时，为什么不能写成 qpow(x, pk - 2, pk)？",
         "结论：费马小定理要求模数是质数，当 k ≥ 2 时 p<sup>k</sup> 是合数，x<sup>p<sup>k</sup>-2</sup> 并不等于逆元。"
         "理由：由欧拉定理，对与 p<sup>k</sup> 互质的 x，逆元应为 x<sup>φ(p<sup>k</sup>)-1</sup>，其中 φ(p<sup>k</sup>) = p<sup>k-1</sup>(p - 1) ≠ p<sup>k</sup> - 1；"
         "更通用且无需手算欧拉函数的做法是直接调用扩展欧几里得 exgcd(x, pk, inv, y)，保证在 gcd(x, p<sup>k</sup>) = 1 时精确求得最小正逆元。"
         "常见错路：习惯性套用质数模快速幂求逆元，在 P = 4, 8, 9, 12 等含平方因子的模数下全部 WA。"),
    ],
))

SEC.append(DERIVE(
    "剥离因子 p 算阶乘余数 F(n) mod p<sup>k</sup> 的循环节推导",
    [P("问题：如何针对 n ≤ 10<sup>18</sup>，快速算出 n! 除去全部质因子 p 后对 p<sup>k</sup> 取模的值 F(n)？")],
    [("① 将 1..n 按是否为 p 的倍数拆成两部分",
      [P("把 n! 中所有项分成两类："),
       P("1. 是 p 的倍数的项：p, 2p, ..., ⌊n/p⌋·p = p<sup>⌊n/p⌋</sup> · (⌊n/p⌋)!。把 p<sup>⌊n/p⌋</sup> 剥离给指数统计函数后，剩下的 (⌊n/p⌋)! 去除 p 因子部分递归恰好就是 <b>F(⌊n/p⌋)</b>；"),
       P("2. 不被 p 整除的项：在模 p<sup>k</sup> 意义下，每连续 p<sup>k</sup> 个数构成一个完全相同的周期！共包含 ⌊n / p<sup>k</sup>⌋ 个完整周期（周期积记为 P<sub>full</sub>），以及末尾散块 1..(n mod p<sup>k</sup>) 中不被 p 整除的乘积 P<sub>rem</sub>。"),
       P("于是得到递推式：<b>F(n) ≡ P<sub>full</sub><sup>⌊n / p<sup>k</sup>⌋</sup> · P<sub>rem</sub> · F(⌊n / p⌋) (mod p<sup>k</sup>)</b>。")],
      [P("验证：取 n = 19, p = 3, p<sup>k</sup> = 9。3 的倍数 3·6·9·12·15·18 = 3<sup>6</sup>·6!，递归求 F(6)；"
         "非 3 的倍数含 2 个完整周期 [1..9] 与 [10..18]（单周期 1·2·4·5·7·8 = 2240 ≡ 8 (mod 9)）加余项 19 ≡ 1，"
         "得 F(19) ≡ 8<sup>2</sup> · 1 · F(6) ≡ 1 · F(6) (mod 9)。继续展开 F(6)：非 3 倍数 1·2·4·5 = 40 ≡ 4，递归 F(2) = 2，故 F(19) ≡ 8 (mod 9)。")]),
     ("② 统计因子 p 的总次数并合并答案",
      [P("由勒让德公式，n! 中质因子 p 的总次数为 v<sub>p</sub>(n!) = ⌊n/p⌋ + ⌊n/p<sup>2</sup>⌋ + …（循环 n /= p 累加即可，O(log<sub>p</sub> n)）。"),
       P("组合数中剩余的 p 因子次数 cnt = v<sub>p</sub>(n!) - v<sub>p</sub>(m!) - v<sub>p</sub>((n-m)!)。若 cnt ≥ k 则 C(n, m) ≡ 0 (mod p<sup>k</sup>)；"
         "否则输出 F(n) · inv(F(m)) · inv(F(n-m)) · p<sup>cnt</sup> mod p<sup>k</sup>。最后各 p<sub>i</sub><sup>k<sub>i</sub></sup> 两两互质，用 CRT 合并出模 P 唯一解。")],
      [P("验证：计算 C(19, 3) mod 9。v<sub>3</sub>(19!)=8, v<sub>3</sub>(3!)=1, v<sub>3</sub>(16!)=6，故 cnt = 8-1-6 = 1 &lt; 2。"
         "真实值 C(19, 3) = 969 = 9×107 + 6 ≡ 6 (mod 9)，恰好是 3 的倍数而非 9 的倍数。")])],
    [P("结论：预先花 O(p<sup>k</sup>) 算出单周期前缀积数组 prod[0..p<sup>k</sup>]，每层递归只需 O(1) 查表 + 一次快速幂，单质数幂总耗时 O(p<sup>k</sup> + log<sup>2</sup> n)。")],
    cover="覆盖：exLucas 剥离因子 p 推导 / 循环节递归",
))

SEC.append(WALK(
    "用法 · 扩展 Lucas 落地：任意模数大组合数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4720" target="_blank" rel="noopener">洛谷 P4720 【模板】扩展卢卡斯定理</a> '
       '<span class="badge diff">省选-</span> —— 给定整数 n, m, p（1 ≤ m ≤ n ≤ 10<sup>18</sup>，2 ≤ p ≤ 10<sup>6</sup>，p 不一定为质数），求 C(n, m) mod p。')],
    [("① 预处理单周期前缀积 prod 与递归计算 F(n)",
      [C(r'''long long prod[1000005];

long long fac(long long n, long long p, long long pk) {
    if (n == 0) return 1;
    long long res = qpow(prod[pk], n / pk, pk) * prod[n % pk] % pk;
    return res * fac(n / p, p, pk) % pk;
}''', "循环节递归算 F(n)"),
       DIAG("flow", cap="exLucas 计算 F(n) mod p^k 的分段循环节流程", items=[
           "预先 O(pk) 打表 prod[i] = ∏_{1≤t≤i, p∤t} t mod pk",
           {"q": "n == 0？", "yes": "返回 1（递归出口）", "no": "拆出 ⌊n/pk⌋ 个完整周期与余段 n % pk"},
           {"c": "res = qpow(prod[pk], n / pk, pk) * prod[n % pk] % pk;", "t": "处理所有不被 p 整除的项"},
           {"c": "return res * fac(n / p, p, pk) % pk;", "t": "递归处理提出因子 p 后的 (⌊n/p⌋)!"},
       ])],
      [P("把 1..pk 中不被 p 整除的前缀积预先打表进 prod 数组，递归时无需每层重复扫 1..pk，极大提升多组查询效率。")]),
     ("② 完整程序（P4720 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXP = 1000005;
long long prod[MAXP];

long long qpow(long long a, long long b, long long mod) {
    long long r = 1;
    for (a %= mod; b; b >>= 1, a = a * a % mod)
        if (b & 1) r = r * a % mod;
    return r;
}

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (!b) { x = 1; y = 0; return a; }
    long long g = exgcd(b, a % b, y, x);
    y -= (a / b) * x;
    return g;
}

long long inv(long long a, long long mod) {
    long long x, y;
    exgcd(a, mod, x, y);
    return (x % mod + mod) % mod;
}

long long fac(long long n, long long p, long long pk) {
    if (!n) return 1;
    long long res = qpow(prod[pk], n / pk, pk) * prod[n % pk] % pk;
    return res * fac(n / p, p, pk) % pk;
}

long long cnt_p(long long n, long long p) {
    long long res = 0;
    while (n) { n /= p; res += n; }
    return res;
}

long long C_pk(long long n, long long m, long long p, long long pk, int k) {
    if (m > n) return 0;
    long long cnt = cnt_p(n, p) - cnt_p(m, p) - cnt_p(n - m, p);
    if (cnt >= k) return 0;
    prod[0] = 1;
    for (long long i = 1; i <= pk; ++i)
        prod[i] = (i % p == 0) ? prod[i - 1] : prod[i - 1] * i % pk;
    long long a = fac(n, p, pk);
    long long b = fac(m, p, pk);
    long long c = fac(n - m, p, pk);
    return a * inv(b, pk) % pk * inv(c, pk) % pk * qpow(p, cnt, pk) % pk;
}

long long exlucas(long long n, long long m, long long P) {
    long long ans = 0, tmp = P;
    for (long long p = 2; p * p <= tmp; ++p) {
        if (tmp % p == 0) {
            long long pk = 1;
            int k = 0;
            while (tmp % p == 0) { tmp /= p; pk *= p; ++k; }
            long long r = C_pk(n, m, p, pk, k);
            long long M = P / pk;
            ans = (ans + (__int128)r * M % P * inv(M, pk)) % P;
        }
    }
    if (tmp > 1) {
        long long pk = tmp, r = C_pk(n, m, tmp, pk, 1);
        long long M = P / pk;
        ans = (ans + (__int128)r * M % P * inv(M, pk)) % P;
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long n, m, p;
    cin >> n >> m >> p;
    cout << exlucas(n, m, p) << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(∑ p<sub>i</sub><sup>k<sub>i</sub></sup> + log<sup>2</sup> n)，空间 O(max p<sub>i</sub><sup>k<sub>i</sub></sup>)。使用 __int128 防止 CRT 合并时 r × M × inv(M, pk) 中间溢出。")])],
    [P("竞赛用法：凡是模数不保证质数、且单次或多次求大组合数取模的题，直接上 exLucas；若同一模数有多组查询，将质因数分解与每个 p<sub>i</sub><sup>k<sub>i</sub></sup> 的 prod 数组提到全局预处理一次即可。")],
    cover="覆盖：exLucas / 洛谷 P4720",
    tags=["模型：任意模大组合数", "O(∑ p^k + log^2 n)", "坑：exgcd 求逆元"],
    think=[
        ("如果在 exLucas 中不预先打表 prod[]，而是在 fac(n, p, pk) 内部直接用循环从 1 乘到 pk，对单次查询与多组查询分别有什么影响？",
         "结论：单次查询下若 n ≤ 10<sup>18</sup>、p<sup>k</sup> ≤ 10<sup>6</sup>，递归深度约 log<sub>p</sub> n ≤ 60，在内部重扫 1..pk 会把时间放大 60 倍导致卡时或 TLE；多组查询下更是必然超时。"
         "理由：单周期乘积 P<sub>full</sub> 与散块乘积 P<sub>rem</sub> 只依赖于 p 与 p<sup>k</sup>，完全不随递归层变化，"
         "只需在进入 C_pk 时 O(p<sup>k</sup>) 打表一次 prod[0..pk]，后续几十层递归甚至成千上万次查询都能 O(1) 查表完成。"
         "常见错路：直接按教材伪代码把 for (i = 1..pk) 写在递归函数 fac 里面，遇到 p = 2, pk = 2<sup>19</sup> 时递归 60 层直接超时。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（质数模与合数模混用）：</b>模数是合数却套用普通 Lucas，或模 p<sup>k</sup> 求逆元时错用费马小定理 a<sup>pk-2</sup>，正确做法是一律用 exgcd 求模 p<sup>k</sup> 逆元。",
    "<b>错 2（C(n, m) 边界 m &gt; n 未判 0）：</b>Lucas 拆位后极易出现 n % p &lt; m % p，必须在 C_small 开头判断 if (m &gt; n) return 0，否则 fac[n - m] 访问负下标直接 RE。",
    "<b>错 3（CRT 合并中间溢出）：</b>计算 r · (P / pk) · inv(P / pk, pk) mod P 时，三项连乘最大可达 P<sup>3</sup>（P = 10<sup>6</sup> 时为 10<sup>18</sup>），虽勉强贴近 long long 上界但极易超限，务必先取模或用 __int128。",
    "<b>错 4（质因数分解漏掉最后剩余的大质因子）：</b>试除到 p * p &lt;= tmp 结束后，若 tmp &gt; 1 必须再单独处理一次这个剩余质因子，否则大质数模直接输出 0。",
]))

SEC.append(REPRO(
    "独立默写 Lucas 定理与 exLucas（含 prod 前缀积优化与 CRT 合并），用杨辉三角暴力程序对拍 n, m ≤ 50、P ∈ [2, 100] 的全部组合。",
    "刻意去掉 C_pk 中的 if (cnt >= k) return 0; 判断，观察 p = 2, pk = 4 时计算 C(4, 2) 或 C(8, 2) 会出现什么现象（思考 qpow(p, cnt, pk) 是否本身就会变成 0，以及 cnt 极大时为何提前判 0 仍能省去打表开销）。",
))

M = MATH("数学补给：库默尔定理（Kummer's Theorem）与进制进位视角", [
    P("<b>库默尔定理：</b>质数 p 在组合数 C(n, m) 中的最高幂次 v<sub>p</sub>(C(n, m))，"
      "恰好等于在 p 进制下计算 m + (n - m) 时发生的<b>进位次数</b>！"),
    P("由此可以立刻从另一个角度理解 Lucas 定理：C(n, m) 不被质数 p 整除，当且仅当 m + (n - m) 在 p 进制下完全没有进位，"
      "即对每一位都有 m<sub>i</sub> ≤ n<sub>i</sub>；一旦某一位出现 m<sub>i</sub> &gt; n<sub>i</sub>，就必然产生进位，导致 C(n, m) ≡ 0 (mod p)，"
      "恰好对应 Lucas 拆位中该位 C(n<sub>i</sub>, m<sub>i</sub>) = 0！"),
    P("<b>空间与时间估算：</b>exLucas 中每个质数幂的 prod 数组可以复用同一块全局内存，因此总空间仅 O(max p<sub>i</sub><sup>k<sub>i</sub></sup>) ≈ 8 MB（P ≤ 10<sup>6</sup>）；"
      "若 P 无平方因子（所有 k<sub>i</sub> = 1），则退化为对每个质因子直接做普通 Lucas 再 CRT 合并，无需剥离因子 p。"),
])

CHECK = [
    "能不看笔记证明 Lucas 定理，并熟练利用 p = 2 推论判断 C(n, m) 的奇偶性。",
    "能清晰说出 exLucas 的三步框架（分解质数幂 → 剥离因子 p 算 F(n) → CRT 合并），并解释为何必须用 exgcd 求逆元。",
    "能独立默写 prod 前缀积优化版的 fac(n, p, pk)，避开递归内重扫与 CRT 溢出。",
    "遇到大指数取模组合数求和（如 P2480 古代猪文），能想到「欧拉/费马降幂 + 分解 φ(M) + 多质数 Lucas + CRT」。",
]

CH1 = CH(
    "扩展 Lucas（exCRT 增量合并版）", "P4720", "省选-", "https://www.luogu.com.cn/problem/P4720",
    [P("给定整数 n, m, p（1 ≤ m ≤ n ≤ 10<sup>18</sup>，2 ≤ p ≤ 10<sup>6</sup>，p 不一定为质数），求 C(n, m) mod p。"
       "请尝试用 exCRT 增量合并写法替代 CRT 公式，体会任意同余方程组统一合并的工程风格。")],
    sample="输入：\n5 2 6\n\n输出：\n4",
    hint=[
        "维护当前已合并的同余方程 x ≡ ans (mod curM)，初始 ans = 0, curM = 1。",
        "每求出一个新的质数幂同余式 x ≡ r (mod pk)，由于 gcd(curM, pk) = 1，直接用 exgcd 解 curM · k ≡ r - ans (mod pk) 即可更新 ans 与 curM。",
    ],
    idea=[
        "分解 p = ∏ p<sub>i</sub><sup>k<sub>i</sub></sup>，对每个质数幂调用 C_pk(n, m, p<sub>i</sub>, p<sub>i</sub><sup>k<sub>i</sub></sup>, k<sub>i</sub>) 算出余数 r。",
        "用增量合并函数 merge(ans, curM, r, pk) 逐个并入新方程：求 k = (r - ans) · inv(curM, pk) mod pk，更新 ans += k * curM，curM *= pk。",
        "全程无需提前知道最终模数 P / pk，代码模块化更强，时间 O(∑ p<sub>i</sub><sup>k<sub>i</sub></sup> + log<sup>2</sup> n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXP = 1000005;
long long prod[MAXP];

long long qpow(long long a, long long b, long long mod) {
    long long r = 1;
    for (a %= mod; b; b >>= 1, a = a * a % mod)
        if (b & 1) r = r * a % mod;
    return r;
}

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (!b) { x = 1; y = 0; return a; }
    long long g = exgcd(b, a % b, y, x);
    y -= (a / b) * x;
    return g;
}

long long inv(long long a, long long mod) {
    long long x, y;
    exgcd(a, mod, x, y);
    return (x % mod + mod) % mod;
}

long long fac(long long n, long long p, long long pk) {
    if (!n) return 1;
    return qpow(prod[pk], n / pk, pk) * prod[n % pk] % pk * fac(n / p, p, pk) % pk;
}

long long vp(long long n, long long p) {
    long long s = 0;
    while (n) { n /= p; s += n; }
    return s;
}

long long C_pk(long long n, long long m, long long p, long long pk, int k) {
    if (m > n) return 0;
    long long cnt = vp(n, p) - vp(m, p) - vp(n - m, p);
    if (cnt >= k) return 0;
    prod[0] = 1;
    for (long long i = 1; i <= pk; ++i)
        prod[i] = (i % p == 0) ? prod[i - 1] : prod[i - 1] * i % pk;
    long long num = fac(n, p, pk);
    long long den = fac(m, p, pk) * fac(n - m, p, pk) % pk;
    return num * inv(den, pk) % pk * qpow(p, cnt, pk) % pk;
}

void merge_eq(long long &ans, long long &curM, long long r, long long pk) {
    long long diff = (r - ans % pk + pk) % pk;
    long long k = (__int128)diff * inv(curM % pk, pk) % pk;
    ans = ans + k * curM;
    curM *= pk;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long n, m, P;
    cin >> n >> m >> P;
    long long ans = 0, curM = 1, tmp = P;
    for (long long p = 2; p * p <= tmp; ++p) {
        if (tmp % p == 0) {
            long long pk = 1;
            int k = 0;
            while (tmp % p == 0) { tmp /= p; pk *= p; ++k; }
            merge_eq(ans, curM, C_pk(n, m, p, pk, k), pk);
        }
    }
    if (tmp > 1) merge_eq(ans, curM, C_pk(n, m, tmp, tmp, 1), tmp);
    cout << ans % P << '\n';
    return 0;
}''',
    explain=[
        ("den = fac(m) * fac(n-m) % pk", "因为 fac(m) 与 fac(n-m) 均与 p 互质，乘积也与 p^k 互质，合并成一次 inv(den, pk) 即可。"),
        ("merge_eq(ans, curM, r, pk)", "增量合并两个互质模数同余方程，避免一次性构造 P / pk 时出现三数连乘溢出。"),
    ],
    pitfalls=[
        "diff = (r - ans % pk + pk) % pk 必须先对 ans 取模 pk 并补正，防止负数取模出错。",
        "n = 5, m = 2, P = 6 时 C(5,2) = 10 ≡ 4 (mod 6)，可用该样例手算核对 p=2 和 p=3 两个分支。",
    ],
)

CH2 = CH(
    "[SDOI2010] 古代猪文", "P2480", "省选-", "https://www.luogu.com.cn/problem/P2480",
    [P("给定正整数 n, g（1 ≤ n, g ≤ 10<sup>9</sup>），求 g<sup>∑<sub>d | n</sub> C(n, d)</sup> mod 999911659（注意 999911659 为质数）。")],
    sample="输入：\n4 2\n\n输出：\n2048",
    hint=[
        "模数 P = 999911659 是质数！如果 g 是 P 的倍数答案是什么？若不是，由费马小定理，指数可以直接对 P - 1 = 999911658 取模！",
        "把 999911658 做质因数分解，你会发现一个非常惊喜的结构：所有质因子的指数竟然全都是 1，而且最大质因子只有 35617！",
    ],
    idea=[
        "特判 g % 999911659 == 0 时直接输出 0（避免指数取模后变成 0 从而错算 0<sup>0</sup> = 1）。",
        "否则由费马小定理，只需计算指数 E = (∑<sub>d | n</sub> C(n, d)) mod 999911658。分解得 999911658 = 2 × 3 × 4679 × 35617，四个质因子互不相同且全是一次幂！",
        "对每个质数 p<sub>i</sub> ∈ {2, 3, 4679, 35617}，O(p<sub>i</sub>) 预处理阶乘与逆元，O(√n) 枚举 n 的所有约数 d，用普通 Lucas 定理累加 ∑ C(n, d) mod p<sub>i</sub>。",
        "最后用 CRT 合并出 E mod 999911658，再做一次快速幂输出 g<sup>E</sup> mod 999911659。总时间 O(max p<sub>i</sub> + √n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 999911659LL;
const long long PHI = 999911658LL;
const long long PR[4] = {2, 3, 4679, 35617};
long long fac[36000], invf[36000];

long long qpow(long long a, long long b, long long mod) {
    long long r = 1;
    for (a %= mod; b; b >>= 1, a = a * a % mod)
        if (b & 1) r = r * a % mod;
    return r;
}

void prep(int p) {
    fac[0] = 1;
    for (int i = 1; i < p; ++i) fac[i] = fac[i - 1] * i % p;
    invf[p - 1] = qpow(fac[p - 1], p - 2, p);
    for (int i = p - 1; i >= 1; --i) invf[i - 1] = invf[i] * i % p;
}

long long C_small(long long n, long long m, long long p) {
    if (m > n) return 0;
    return fac[n] * invf[m] % p * invf[n - m] % p;
}

long long lucas(long long n, long long m, long long p) {
    if (m == 0) return 1;
    return lucas(n / p, m / p, p) * C_small(n % p, m % p, p) % p;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long n, g;
    cin >> n >> g;
    if (g % MOD == 0) {
        cout << 0 << '\n';
        return 0;
    }
    vector<long long> divs;
    for (long long d = 1; d * d <= n; ++d) {
        if (n % d == 0) {
            divs.push_back(d);
            if (d * d != n) divs.push_back(n / d);
        }
    }
    long long E = 0;
    for (int i = 0; i < 4; ++i) {
        long long p = PR[i];
        prep((int)p);
        long long sum = 0;
        for (long long d : divs) sum = (sum + lucas(n, d, p)) % p;
        long long M = PHI / p;
        long long invM = qpow(M, p - 2, p);
        E = (E + (__int128)sum * M % PHI * invM) % PHI;
    }
    cout << qpow(g, E, MOD) << '\n';
    return 0;
}''',
    explain=[
        ("if (g % MOD == 0) { cout << 0; return 0; }", "关键特判：当 g 是 999911659 的倍数时费马小定理不适用，直接输出 0。"),
        ("PR[4] = {2, 3, 4679, 35617}", "999911658 恰好分解为 4 个互异质数之积，因此无需写完整 exLucas，4 次普通 Lucas + CRT 即可秒杀。"),
        ("invM = qpow(M, p - 2, p)", "因为每个模数 p 都是质数，CRT 合并时的逆元可直接用费马小定理求得。"),
    ],
    pitfalls=[
        "漏掉 g % 999911659 == 0 特判是最经典失分点：当指数 E 恰好被 999911658 整除时，qpow(0, 0, MOD) 会错误输出 1。",
        "枚举约数 d 时注意 d * d == n 的完全平方数不要重复加入两次。",
    ],
)

LESSONS = [LESSON(
    50, "Lucas 定理与扩展 Lucas 定理（exLucas）",
    "掌握大组合数在质数模（Lucas 定理）与任意合数模（exLucas + CRT）下的高效求解框架。",
    80, ["Lucas", "exLucas", "大组合数取模"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：卢卡斯定理（Lucas / exLucas）", "《算法竞赛进阶指南》组合计数章节"],
)]
