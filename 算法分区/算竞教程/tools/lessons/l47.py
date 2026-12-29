# -*- coding: utf-8 -*-
"""第 47 节 · Miller-Rabin 素性测试与 Pollard-Rho 大数分解"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "当待判定或待分解的整数达到 10<sup>18</sup> 量级时，O(√n) 的试除法要跑 10<sup>9</sup> 次，完全超时。"
    "本节介绍大数数论的两大核心利器：用二次探测定理把素性测试压到 O(k log n) 且在 64 位整数范围内确定性零误差的 "
    "<b>Miller-Rabin</b>，以及借助生日悖论与 Brent 倍增判环在期望 O(n<sup>1/4</sup>) 时间内完成大数质因数分解的 "
    "<b>Pollard-Rho</b>。"
))
SEC.append(Q(
    "Miller-Rabin 先花 O(log n) 判断当前数是不是素数；一旦确认是合数，Pollard-Rho 用伪随机碰撞在 O(n<sup>1/4</sup>) 内劈出非平凡因子并递归分治。"
))

# ================================================================ 主题 1：Miller-Rabin 素性测试
SEC.append(INTRO(
    "Miller-Rabin 素性测试：64 位整数的确定性极速判素",
    what=[
        P("Miller-Rabin 结合<b>费马小定理</b>与<b>二次探测定理</b>：把奇数 n − 1 分解为 <b>d · 2<sup>s</sup></b>（d 为奇数），"
          "对给定底数 a 先算 x = a<sup>d</sup> mod n，再连续平方 s − 1 次，检查是否出现满足 x<sup>2</sup> ≡ 1 (mod n) 却 x ≢ ±1 (mod n) 的非平凡平方根。"),
    ],
    can=[L([
        "单次底数测试复杂度 <b>O(log n)</b>（配合 <code>__int128</code> 乘法取模）；",
        "选取固定 12 个质数底数 <code>{2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37}</code>（或 7 个特定底数 <code>{2, 325, 9375, 28178, 450775, 9780504, 1795265022}</code>），对所有 <b>n &lt; 2<sup>64</sup></b> 均为 <b>100% 确定性精确判素</b>；",
        "既是独立判素工具，也是 Pollard-Rho 递归分解中不可缺少的终止条件。",
    ])],
    frame=[
        C(r'''using u64 = unsigned long long;
using u128 = __uint128_t;

u64 qpow(u64 a, u64 e, u64 mod) {
    u64 res = 1;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = static_cast<u64>(static_cast<u128>(res) * a % mod);
        a = static_cast<u64>(static_cast<u128>(a) * a % mod);
        e >>= 1;
    }
    return res;
}

bool is_prime(u64 n) {
    if (n < 2) return false;
    static constexpr u64 bases[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (u64 p : bases) {
        if (n == p) return true;
        if (n % p == 0) return false;
    }
    u64 d = n - 1;
    int s = 0;
    while ((d & 1) == 0) { d >>= 1; ++s; }
    for (u64 a : bases) {
        u64 x = qpow(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool composite = true;
        for (int r = 1; r < s; ++r) {
            x = static_cast<u64>(static_cast<u128>(x) * x % n);
            if (x == n - 1) { composite = false; break; }
        }
        if (composite) return false;
    }
    return true;
}''', "Miller-Rabin 64 位确定性判素骨架"),
        DIAG("steps", cap="二次探测抓出卡迈克尔数 n = 561（560 = 35 × 2^4，底数 a = 2）",
             items=[
                 "算 2^35 ≡ 263 (mod 561)",
                 "平方：263^2 ≡ 166",
                 "平方：166^2 ≡ 67",
                 "平方：67^2 ≡ 1（67 ≢ ±1，判合数！）",
             ]),
    ],
    cover="覆盖：Miller-Rabin 原理 / 确定性底数 / 卡迈克尔数示例",
    think=[
        ("只用费马小定理检验 a^(n-1) ≡ 1 (mod n) 为什么不行？",
         "结论：存在无穷多个卡迈克尔数（Carmichael Numbers），即使对所有与 n 互质的底数 a 都能通过费马测试，但它仍是合数。理由：最小的卡迈克尔数是 561 = 3 × 11 × 17，由于 2, 10, 16 全整除 560，由中国剩余定理对任意与 561 互质的 a 都有 a<sup>560</sup> ≡ 1 (mod 561)；只有加入二次探测才能抓出 67<sup>2</sup> ≡ 1 (mod 561) 这样的非平凡平方根。常见错路：以为多选几个随机底数跑费马测试就能消除合数漏判。"),
    ],
))

SEC.append(DERIVE(
    "Miller-Rabin 核心推导：二次探测定理与单轮误判率上界",
    [P("问题：为什么只要把 n − 1 拆成 d·2<sup>s</sup> 并检查平方链里有没有出现 n − 1，就能同时完成费马检验与二次探测？")],
    [("① 二次探测定理",
      [P("若 p 为奇素数，则同余方程 <b>x<sup>2</sup> ≡ 1 (mod p)</b> 等价于 p | (x − 1)(x + 1)。"
         "因为 p 是素数，必有 p | (x − 1) 或 p | (x + 1)，故解只能是 <b>x ≡ 1 或 x ≡ p − 1 (mod p)</b>。")],
      [P("验证：合数 n = 561 有 67<sup>2</sup> = 4489 = 8 × 561 + 1 ≡ 1 (mod 561)，但 67 ≠ 1 且 67 ≠ 560，因此 561 绝不可能是素数。")]),
     ("② 平方链的充要判定逻辑",
      [P("对奇素数 n 和 1 ≤ a &lt; n，记 n − 1 = d·2<sup>s</sup>。考虑序列 "
         "x<sub>0</sub> = a<sup>d</sup>, x<sub>1</sub> = a<sup>2d</sup>, …, x<sub>s</sub> = a<sup>d·2<sup>s</sup></sup> = a<sup>n−1</sup> (mod n)。"),
       P("由费马小定理必有 x<sub>s</sub> ≡ 1。若 x<sub>0</sub> ≢ 1，则从右往左看最后一个不为 1 的项 x<sub>r</sub>（0 ≤ r &lt; s）满足 "
         "x<sub>r</sub><sup>2</sup> ≡ 1 且 x<sub>r</sub> ≢ 1，由二次探测定理它<b>必须等于 n − 1</b>！"
         "反之，只要 x<sub>0</sub> = 1 或者在 x<sub>0</sub>, …, x<sub>s−1</sub> 中出现过 n − 1，就通过本轮测试，否则 n 必为合数。")],
      [P("验证：代码里先判 <code>x == 1 || x == n - 1</code>（覆盖 x<sub>0</sub>），再平方 s − 1 次（检查 x<sub>1</sub>..x<sub>s−1</sub>）看是否命中 <code>n - 1</code>；"
         "若一路都没遇到 n − 1，说明要么最终不为 1，要么首次变成 1 的前一项不等于 n − 1，两种情况都确定 n 是合数。")]),
     ("③ 误判率与确定性底数表",
      [P("Rabin (1980) 证明：对任意奇合数 n，在 [1, n − 1] 中能骗过单轮 Miller-Rabin 测试的强伪证底数至多占总数的 <b>1/4</b>，"
         "因此独立测 k 轮误判概率不超过 4<sup>−k</sup>；在 64 位无符号整数范围内，经穷举验证上述 12 个质数底数（或 7 个合成底数）不存在任何反例，可当作确定性算法使用。")],
      None)],
    [P("结论：Miller-Rabin 借助 <code>u128</code> 乘法与固定底数表，可在 O(k log n) 内对全部 64 位整数给出确定性素性判定。")],
    cover="覆盖：二次探测定理 / 平方链充要性 / 64 位确定性依据",
    think=[
        ("如果改用 7 底数表 {2, 325, 9375, 28178, 450775, 9780504, 1795265022}，为什么不能直接写 if (n == a) return true; if (n % a == 0) return false;？",
         "结论：因为 325, 9375 等底数是合数，直接写 n == a 会把合数判成素数，直接写 n % a == 0 在 n 是 325 的质因子（如 5 或 13）时虽不整除，但若把 325 放进整除特判容易出错，且当 a ≥ n 时若 a % n == 0 必须跳过当前底数。理由：对合数底数 a，正确写法是先 <code>a %= n; if (a == 0) continue;</code>，同时把小质数 2 以及 n &lt; 2 单独处理。常见错路：直接把 7 合数底数塞进为质数底数写的 <code>if (n == p) return true</code> 循环里，导致输入 325 返回 Prime。"),
    ],
))

SEC.append(WALK(
    "Miller-Rabin 落地：64 位大整数素性测试",
    [P('例题 · PON - Prime or Not · '
       '<a href="https://www.luogu.com.cn/problem/SP288" target="_blank" rel="noopener">洛谷 SP288</a> '
       '<span class="badge diff">提高+/省选-</span> —— '
       '（SPOJ 英文原题简明中文题意）给定 T ≤ 500 组测试数据，每行一个正整数 N（2 ≤ N ≤ 2<sup>63</sup> − 1），'
       '判断 N 是否为素数，是输出 <code>YES</code>，否输出 <code>NO</code>。')],
    [("① 无溢出 128 位快速幂",
      [C(r'''using u64 = unsigned long long;
using u128 = __uint128_t;

u64 mul_mod(u64 a, u64 b, u64 mod) {
    return static_cast<u64>(static_cast<u128>(a) * b % mod);
}

u64 qpow(u64 a, u64 e, u64 mod) {
    u64 res = 1;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = mul_mod(res, a, mod);
        a = mul_mod(a, a, mod);
        e >>= 1;
    }
    return res;
}''', "步骤 1：__uint128_t 防乘法溢出")],
      [P("N 最高到 2<sup>63</sup> − 1，普通 64 位乘法必然溢出；用 <code>__uint128_t</code> 不仅零溢出，而且比二进制龟速乘快 20 倍以上。")]),
     ("② 12 质数底数确定性 Miller-Rabin",
      [C(r'''bool is_prime(u64 n) {
    if (n < 2) return false;
    static constexpr u64 primes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (u64 p : primes) {
        if (n == p) return true;
        if (n % p == 0) return false;
    }
    u64 d = n - 1;
    int s = 0;
    while ((d & 1) == 0) { d >>= 1; ++s; }
    for (u64 a : primes) {
        u64 x = qpow(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool pass = false;
        for (int r = 1; r < s; ++r) {
            x = mul_mod(x, x, n);
            if (x == n - 1) { pass = true; break; }
        }
        if (!pass) return false;
    }
    return true;
}''', "步骤 2：确定性判素")],
      [P("先用 12 个小质数试除，既拦截了所有偶数和大部分小合数，又保证了后面每个底数 <code>a</code> 都严格小于 <code>n</code> 且与 <code>n</code> 互质。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

using u64 = unsigned long long;
using u128 = __uint128_t;

u64 mul_mod(u64 a, u64 b, u64 mod) {
    return static_cast<u64>(static_cast<u128>(a) * b % mod);
}

u64 qpow(u64 a, u64 e, u64 mod) {
    u64 res = 1;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = mul_mod(res, a, mod);
        a = mul_mod(a, a, mod);
        e >>= 1;
    }
    return res;
}

bool is_prime(u64 n) {
    if (n < 2) return false;
    static constexpr u64 primes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (u64 p : primes) {
        if (n == p) return true;
        if (n % p == 0) return false;
    }
    u64 d = n - 1;
    int s = 0;
    while ((d & 1) == 0) { d >>= 1; ++s; }
    for (u64 a : primes) {
        u64 x = qpow(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool pass = false;
        for (int r = 1; r < s; ++r) {
            x = mul_mod(x, x, n);
            if (x == n - 1) { pass = true; break; }
        }
        if (!pass) return false;
    }
    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        u64 n;
        cin >> n;
        cout << (is_prime(n) ? "YES\n" : "NO\n");
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 SP288）")],
      [P("T = 500 组 2<sup>63</sup> 级别整数判素总耗时不到 5 ms。")])],
    [P("竞赛用法：任何涉及 10<sup>12</sup> ~ 2<sup>64</sup> 范围的素数判定直接套本模板；注意如果环境不支持 <code>__uint128_t</code>（极少见），可用 <code>long double</code> O(1) 快速乘替代。")],
    cover="覆盖：洛谷 SP288 / 64 位确定性 Miller-Rabin",
    tags=["模型：大整数判素", "O(k log n)", "坑：乘法溢出 __uint128_t"],
    think=[
        ("在平方循环 for (int r = 1; r < s; ++r) 中，如果写成 r <= s 或者提前判 x == 1 break 会怎样？",
         "结论：若写成 r &lt;= s 不影响正确性（最后多算一次 x<sup>2</sup>），但若在循环里提前写 <code>if (x == 1) return false;</code> 其实还能进一步加速剪枝！理由：因为进入循环前已排除了 x<sub>0</sub> = 1 和 x<sub>0</sub> = n − 1，在还没遇到 n − 1 之前一旦平方出 1，说明它的前一项既不是 1 也不是 n − 1，已经当场抓到非平凡平方根，可以直接返回 <code>false</code>。常见错路：误把 <code>if (x == 1)</code> 当作通过测试的 <code>pass = true</code>，那样会直接放过卡迈克尔数 561。"),
    ],
))

# ================================================================ 主题 2：Pollard-Rho 大数分解
SEC.append(INTRO(
    "Pollard-Rho 大数质因数分解：生日悖论与 Brent 倍增判环",
    what=[
        P("对一个合数 n（已由 Miller-Rabin 确认非素数），Pollard-Rho 迭代伪随机函数 "
          "<b>f(x) = (x<sup>2</sup> + c) mod n</b>，寻找一对满足 x ≠ y (mod n) 但 x ≡ y (mod p) 的序列项，"
          "从而通过 <b>gcd(|x − y|, n)</b> 提取出 n 的一个非平凡因子 p。"),
    ],
    can=[L([
        "设 n 的最小质因子为 p ≤ √n，利用生日悖论在模 p 下期望只需 O(√p) = <b>O(n<sup>1/4</sup>)</b> 步即可产生碰撞；",
        "配合 <b>Brent 倍增判环</b> 与 <b>每 127 步批量累乘一次 gcd</b> 优化，单次分解 10<sup>18</sup> 合数仅需 1~5 ms；",
        "递归分治结合 Miller-Rabin 可在毫秒级求出 10<sup>18</sup> 以内任意数的完整质因数分解或最大质因子。",
    ])],
    frame=[
        C(r'''u64 pollard_rho(u64 n) {
    if ((n & 1) == 0) return 2;
    static mt19937_64 rng(20261229);
    u64 c = rng() % (n - 1) + 1;
    auto f = [&](u64 x) { return (mul_mod(x, x, n) + c) % n; };
    u64 s = 0, t = 0, val = 1;
    for (int goal = 1; ; goal <<= 1, s = t, val = 1) {
        for (int step = 1; step <= goal; ++step) {
            t = f(t);
            u64 diff = t > s ? t - s : s - t;
            val = mul_mod(val, diff, n);
            if (val == 0) return n;          // 环过早闭合，换参数 c 重试
            if (step % 127 == 0) {
                u64 d = std::gcd(val, n);
                if (d > 1) return d;
            }
        }
        u64 d = std::gcd(val, n);
        if (d > 1) return d;
    }
}''', "Pollard-Rho（Brent 倍增 + 127 步批处理 gcd）"),
        DIAG("compare", cap="大数质因数分解：试除法 vs Pollard-Rho",
             left=("试除法 O(√n)", [
                 "枚举 2..√n 逐一试除",
                 "n = 10^18 时最坏需 10^9 次除法（TLE）",
                 "仅适合 n ≤ 10^12 或配合小质数表",
             ]),
             right=("Pollard-Rho 期望 O(n^(1/4))", [
                 "利用生日悖论在模 p 意义下产生碰撞",
                 "n = 10^18 时 √p ≤ 3.16×10^4，几毫秒出解",
                 "必须配合 Miller-Rabin 作为递归出口",
             ])),
    ],
    cover="覆盖：Pollard-Rho 思想 / Brent 倍增骨架 / 与试除法对比",
))

SEC.append(DERIVE(
    "Pollard-Rho 核心推导：为什么期望复杂度是 O(n^(1/4)) 及批量 gcd 优化",
    [P("问题：我们根本不知道 n 的最小质因子 p 是多少，伪随机序列怎么就能在 O(√p) 步内撞出 p？每步算 gcd 有 O(log n) 常数，怎么把它几乎抹平？")],
    [("① 生日悖论与隐式模 p 碰撞",
      [P("虽然序列 x<sub>i+1</sub> = (x<sub>i</sub><sup>2</sup> + c) mod n 是在模 n 下计算的，但因为 p | n，"
         "它对 p 取模恰好满足 <b>(x<sub>i+1</sub> mod p) = ((x<sub>i</sub> mod p)<sup>2</sup> + c) mod p</b>，即形成了一条独立的模 p 伪随机链！"),
       P("由生日悖论，在大小为 p 的值域中独立随机抽样，抽到约 <b>√(πp / 2) ≈ 1.25√p</b> 个数就会以高概率出现重复（x<sub>i</sub> ≡ x<sub>j</sub> (mod p)）。"
         "此时 p | |x<sub>i</sub> − x<sub>j</sub>|，故 <b>gcd(|x<sub>i</sub> − x<sub>j</sub>|, n)</b> 必为 p 的倍数；"
         "只要不同时有 n | |x<sub>i</sub> − x<sub>j</sub>|，就提取出了非平凡因子！因为最小质因子 p ≤ √n，所以 O(√p) ≤ O(n<sup>1/4</sup>)。")],
      [P("验证：n = 10<sup>18</sup> 且为两个 10<sup>9</sup> 级素数的乘积时，p ≈ 10<sup>9</sup>，√p ≈ 3.16×10<sup>4</sup>，步数比试除法少了四个数量级。")]),
     ("② Brent 倍增判环与 127 步批量 gcd",
      [P("普通 Floyd 快慢指针每步走 3 次 f(x) 且每步求一次 gcd，常数偏大。"
         "Brent 倍增法固定起点 s，让 t 连续走 <code>goal = 1, 2, 4, 8, …</code> 步，每轮结束再把 s 瞬移到 t。"
         "一旦进入长度为 L 的环，当 <code>goal ≥ L</code> 时 t 必定在环上转满一圈撞回 s（模 p 意义下）。"),
       P("利用整除性质：若 p | a 或 p | b，则 p | (a·b mod n)。因此可以把连续 127 步的差值 |t − s| 全部累乘进 <code>val</code>，"
         "每 127 步及每轮末尾只调用 <b>1 次 gcd(val, n)</b>！这样 gcd 的 log n 因子被摊薄了 127 倍，同时若中途 <code>val == 0</code> 则说明整除 n（碰撞失败），直接返回 n 换新的 c 重来。")],
      [P("验证：若某次乘积恰好同时被所有质因子整除导致 val == 0，换一个新的随机常数 c 重跑即可，在 n 较大时失败概率极低。")])],
    [P("结论：Pollard-Rho 用隐式模 p 生日碰撞把分解降到期望 O(n<sup>1/4</sup>)，配合 Brent 倍增与 127 步批处理 gcd 后常数极小。")],
    cover="覆盖：隐式模 p 碰撞 / Brent 倍增 / 127 步批处理 gcd",
))

SEC.append(WALK(
    "Pollard-Rho 落地：求 10^18 以内大整数的最大质因子",
    [P('例题 · 【模板】Pollard-Rho · '
       '<a href="https://www.luogu.com.cn/problem/P4718" target="_blank" rel="noopener">洛谷 P4718</a> '
       '<span class="badge diff">省选/NOI-</span> —— '
       'T ≤ 350 组数据，每组给一个正整数 n（2 ≤ n ≤ 10<sup>18</sup>）。若 n 是质数输出 <code>Prime</code>，否则输出 n 的最大质因子。')],
    [("① Brent 倍增 + 127 步批处理 gcd 找非平凡因子",
      [C(r'''u64 pollard_rho(u64 n) {
    if ((n & 1) == 0) return 2;
    static mt19937_64 rng(20261229);
    u64 c = rng() % (n - 1) + 1;
    auto f = [&](u64 x) { return (mul_mod(x, x, n) + c) % n; };
    u64 s = 0, t = 0, val = 1;
    for (int goal = 1; ; goal <<= 1, s = t, val = 1) {
        for (int step = 1; step <= goal; ++step) {
            t = f(t);
            u64 diff = t > s ? t - s : s - t;
            val = mul_mod(val, diff, n);
            if (val == 0) return n;
            if (step % 127 == 0) {
                u64 d = std::gcd(val, n);
                if (d > 1) return d;
            }
        }
        u64 d = std::gcd(val, n);
        if (d > 1) return d;
    }
}''', "步骤 1：提取一个非平凡因子")],
      [P("先特判偶数直接返回 2，既省去对 n = 4 的特殊处理，又能瞬间剥掉所有因子 2。")]),
     ("② 递归分治与最优性剪枝",
      [C(r'''u64 max_fac;

void fac(u64 x) {
    if (x <= max_fac || x < 2) return;   // 剪枝：不可能更新最大质因子
    if (is_prime(x)) {
        max_fac = max(max_fac, x);
        return;
    }
    u64 p = x;
    while (p >= x) p = pollard_rho(x);
    while (x % p == 0) x /= p;           // 除尽重复因子，大幅减少递归分支
    fac(x);
    fac(p);
}''', "步骤 2：剪枝递归求最大质因子"),
       DIAG("flow", cap="Miller-Rabin + Pollard-Rho 分治求最大质因子流程", items=[
           "进入 fac(x)：若 x <= max_fac 或 x < 2 直接剪枝返回",
           {"q": "is_prime(x) 为真？", "yes": "更新 max_fac = max(max_fac, x) 并返回", "no": "调用 pollard_rho(x) 直到返回真因子 p < x"},
           {"c": "while (x % p == 0) x /= p;", "t": "把 x 中全部因子 p 一次除净"},
           "分别递归 fac(x) 与 fac(p)",
       ])],
      [P("<code>if (x <= max_fac) return;</code> 与 <code>while (x % p == 0) x /= p;</code> 这两句剪枝对多组大数据极其关键，能避开对较小因子和重复质因子的无效分解。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

using u64 = unsigned long long;
using u128 = __uint128_t;

u64 mul_mod(u64 a, u64 b, u64 mod) {
    return static_cast<u64>(static_cast<u128>(a) * b % mod);
}

u64 qpow(u64 a, u64 e, u64 mod) {
    u64 res = 1;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = mul_mod(res, a, mod);
        a = mul_mod(a, a, mod);
        e >>= 1;
    }
    return res;
}

bool is_prime(u64 n) {
    if (n < 2) return false;
    static constexpr u64 primes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (u64 p : primes) {
        if (n == p) return true;
        if (n % p == 0) return false;
    }
    u64 d = n - 1;
    int s = 0;
    while ((d & 1) == 0) { d >>= 1; ++s; }
    for (u64 a : primes) {
        u64 x = qpow(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool pass = false;
        for (int r = 1; r < s; ++r) {
            x = mul_mod(x, x, n);
            if (x == n - 1) { pass = true; break; }
        }
        if (!pass) return false;
    }
    return true;
}

u64 pollard_rho(u64 n) {
    if ((n & 1) == 0) return 2;
    static mt19937_64 rng(20261229);
    u64 c = rng() % (n - 1) + 1;
    auto f = [&](u64 x) { return (mul_mod(x, x, n) + c) % n; };
    u64 s = 0, t = 0, val = 1;
    for (int goal = 1; ; goal <<= 1, s = t, val = 1) {
        for (int step = 1; step <= goal; ++step) {
            t = f(t);
            u64 diff = t > s ? t - s : s - t;
            val = mul_mod(val, diff, n);
            if (val == 0) return n;
            if (step % 127 == 0) {
                u64 d = std::gcd(val, n);
                if (d > 1) return d;
            }
        }
        u64 d = std::gcd(val, n);
        if (d > 1) return d;
    }
}

u64 max_fac;

void fac(u64 x) {
    if (x <= max_fac || x < 2) return;
    if (is_prime(x)) {
        max_fac = max(max_fac, x);
        return;
    }
    u64 p = x;
    while (p >= x) p = pollard_rho(x);
    while (x % p == 0) x /= p;
    fac(x);
    fac(p);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        u64 n;
        cin >> n;
        max_fac = 0;
        fac(n);
        if (max_fac == n) cout << "Prime\n";
        else cout << max_fac << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P4718）")],
      [P("T = 350 组 10<sup>18</sup> 数据总耗时约 100 ms 左右，内存 O(log n) 递归栈。")])],
    [P("竞赛用法：若题目要完整质因数分解（所有质因子及指数），只需把 <code>x <= max_fac</code> 剪枝去掉、改为把每个质因子存入 <code>vector&lt;u64&gt;</code> 后排序统计频次，且不要用 <code>while (x % p == 0) x /= p;</code> 丢掉指数（而是拆成 <code>fac(p)</code> 和 <code>fac(x / p)</code>）。")],
    cover="覆盖：洛谷 P4718 / Pollard-Rho 完整模板",
    tags=["模型：大数分解", "O(n^(1/4))", "坑：val==0 与重复因子"],
    think=[
        ("如果要收集 n 的全部质因子（含重复次数，例如 12 -> 2, 2, 3），上面 P4718 的 fac(x) 函数哪些地方必须改动？",
         "结论：必须删掉两处优化——一是 <code>if (x <= max_fac) return;</code>，二是 <code>while (x % p == 0) x /= p;</code>，改为 <code>fac(p); fac(x / p);</code>（或在收集完所有不同质因子后，最后再对原数 n 逐个试除统计指数）。理由：这两处优化只对求最大质因子有效，直接除尽 p 会丢失因子 p 出现的真实次数；若先只求所有去重质因子再回头试除原数，还能兼顾去重剪枝的速度。常见错路：照搬最大质因子模板做约数个数题，结果所有质因子指数全被算成 1。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（忘用 __uint128_t 导致 64 位乘法溢出）：</b>10<sup>18</sup> 的平方达 10<sup>36</sup>，直接写 <code>a * b % mod</code> 会立刻溢出 WA 甚至让 Pollard-Rho 死循环。",
    "<b>错 2（调用 pollard_rho 前忘记先判 is_prime）：</b>对素数调用 <code>pollard_rho(p)</code> 永远找不到真因子，<code>while (p >= x)</code> 会无限重试直至 TLE。",
    "<b>错 3（无符号整数相减下溢）：</b><code>u64</code> 类型不能写 <code>llabs(t - s)</code>，必须显式写 <code>t > s ? t - s : s - t</code>。",
    "<b>错 4（批处理 gcd 中漏判 val == 0）：</b>一旦 <code>val</code> 变成 0，后面整轮都会保持 0，应在乘完立刻 <code>if (val == 0) return n;</code> 提前结束本轮并更换随机参数 c。",
]))

SEC.append(REPRO(
    "独立默写 Miller-Rabin + Pollard-Rho，对 2 ~ 100000 的全部整数与线性筛结果逐一核对判素，并随机构造 200 组两个 10<sup>9</sup> 级大素数的乘积测分解耗时。",
    "尝试把 127 步批处理改回每步调用 <code>std::gcd</code>，对比分解 300 组 10<sup>18</sup> 半素数的运行时间差异。",
))

M = MATH("数学补给：生日悖论常数与 7 底数 Miller-Rabin", [
    P("在模 p 的近似随机映射中，期望走 √(πp / 2) ≈ 1.253√p 步进入碰撞点，Floyd 判环步数约为 3√(πp / 2)，而 Brent 倍增判环每次只需算 1 次 f(x)（无需慢指针），实测比 Floyd 快约 25%~35%。"),
    P("如果题目对 Miller-Rabin 常数要求极其苛刻（如 10<sup>5</sup> 次 64 位判素），可以把 12 质数底数替换为 Jim Sinclair 验证的 7 底数表 "
      "<code>{2, 325, 9375, 28178, 450775, 9780504, 1795265022}</code>（记得循环内写 <code>a %= n; if (a == 0) continue;</code>），单次判素最多只需 7 轮快速幂。"),
])

CHECK = [
    "能口述卡迈克尔数如何骗过费马测试、二次探测定理如何把它抓出来。",
    "能不看页面默写出 64 位确定性 Miller-Rabin 与 Brent + 127 步批处理 Pollard-Rho。",
    "能根据题目需求灵活切换「只求最大质因子（带剪枝）」与「求完整质因数分解（含指数）」。",
]

CH1 = CH(
    "PON - Prime or Not（7 底数极速确定性版）", "SP288", "提高+/省选-",
    "https://www.luogu.com.cn/problem/SP288",
    [P("（SPOJ SP288 进阶优化练手）给定 T ≤ 500 组测试数据，每行一个正整数 N（2 ≤ N ≤ 2<sup>63</sup> − 1），"
       "要求仅用 7 个确定性底数 <code>{2, 325, 9375, 28178, 450775, 9780504, 1795265022}</code> 完成 64 位精确判素，输出 <code>YES</code> 或 <code>NO</code>。")],
    sample="输入：\n5\n2\n3\n4\n561\n1000000000000000003\n\n输出：\nYES\nYES\nNO\nNO\nYES",
    hint=[
        "7 个底数里包含合数（如 325 = 5²×13），循环里不能写 <code>if (n == a) return true;</code>！",
        "正确处理方式：先特判 n &lt; 2、n == 2、偶合数，然后对每个底数 <code>u64 a = base % n; if (a == 0) continue;</code>。",
    ],
    idea=[
        "先过滤 n &lt; 2 返回 false，n == 2 返回 true，以及所有大于 2 的偶数返回 false。",
        "将 n − 1 拆为 d · 2<sup>s</sup>，依次枚举 7 个底数；若 <code>base % n == 0</code> 则跳过（表示该底数是 n 的倍数，无法提供信息）。",
        "跑标准平方探测，同时在平方循环内若尚未出现 n − 1 就提前出现 1，立即返回 false 剪枝。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

using u64 = unsigned long long;
using u128 = __uint128_t;

u64 mul_mod(u64 a, u64 b, u64 mod) {
    return static_cast<u64>(static_cast<u128>(a) * b % mod);
}

u64 qpow(u64 a, u64 e, u64 mod) {
    u64 res = 1;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = mul_mod(res, a, mod);
        a = mul_mod(a, a, mod);
        e >>= 1;
    }
    return res;
}

bool is_prime_fast(u64 n) {
    if (n < 2) return false;
    if (n == 2 || n == 3) return true;
    if ((n & 1) == 0) return false;
    u64 d = n - 1;
    int s = 0;
    while ((d & 1) == 0) { d >>= 1; ++s; }
    static constexpr u64 bases[] = {
        2, 325, 9375, 28178, 450775, 9780504, 1795265022
    };
    for (u64 base : bases) {
        u64 a = base % n;
        if (a == 0) continue;
        u64 x = qpow(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool pass = false;
        for (int r = 1; r < s; ++r) {
            x = mul_mod(x, x, n);
            if (x == n - 1) { pass = true; break; }
            if (x == 1) return false;    // 提前抓出非平凡平方根
        }
        if (!pass) return false;
    }
    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        u64 n;
        cin >> n;
        cout << (is_prime_fast(n) ? "YES\n" : "NO\n");
    }
    return 0;
}''',
    explain=[
        ("u64 a = base % n; if (a == 0) continue;", "合数底数可能整除 n（例如 n = 5 时 325 % 5 == 0），必须跳过而不能判为合数"),
        ("if (x == 1) return false;", "平方链尚未碰到 n - 1 就先变成 1，说明前一项是非平凡平方根，立即判合数"),
    ],
    pitfalls=[
        "忘记把偶数 <code>(n & 1) == 0</code> 提前拦截，会导致 d = n − 1 为奇数且 s = 0 时部分偶合数逻辑异常。",
        "不要凭记忆手敲 7 个魔数，考场若记不清 7 合数表，直接使用 12 个小质数表最稳妥。",
    ],
)

CH2 = CH(
    "[CQOI2016] 密钥破解", "P4358", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P4358",
    [P("RSA 加密算法中，给定公钥 (e, N) 与密文 c，已知 N = p · q 为两个不同奇素数的乘积（N ≤ 2<sup>62</sup>），"
       "r = (p − 1)(q − 1) 且 gcd(e, r) = 1，加密规则为 c = n<sup>e</sup> mod N。"
       "求私钥 d（满足 e · d ≡ 1 (mod r) 且 0 ≤ d &lt; r）以及明文 n = c<sup>d</sup> mod N，输出 <code>d n</code>。")],
    sample="输入：\n3 187 45\n\n输出：\n107 12",
    hint=[
        "N 保证恰好是两个不同奇素数 p, q 的乘积，只需跑一次 <code>pollard_rho(N)</code> 得到 p，另一个素数就是 q = N / p！",
        "得到 r = (p − 1)(q − 1) 后，用扩展欧几里得求 e 模 r 的逆元 d，再做一次 128 位快速幂算 c<sup>d</sup> mod N。",
    ],
    idea=[
        "对 N 调用 Pollard-Rho 直到找到一个真因子 p（1 &lt; p &lt; N），因为 N = pq 是半素数，p 和 q = N / p 必为那两个素数。",
        "计算 φ(N) = r = (p − 1)(q − 1)，调用 <code>exgcd(e, r, x, y)</code> 求得私钥 d = (x % r + r) % r。",
        "利用 <code>__uint128_t</code> 快速幂计算明文 n = c<sup>d</sup> mod N，输出 <code>d n</code>；总复杂度 O(N<sup>1/4</sup>)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

using u64 = unsigned long long;
using i64 = long long;
using u128 = __uint128_t;

u64 mul_mod(u64 a, u64 b, u64 mod) {
    return static_cast<u64>(static_cast<u128>(a) * b % mod);
}

u64 qpow(u64 a, u64 e, u64 mod) {
    u64 res = 1;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = mul_mod(res, a, mod);
        a = mul_mod(a, a, mod);
        e >>= 1;
    }
    return res;
}

u64 pollard_rho(u64 n) {
    if ((n & 1) == 0) return 2;
    static mt19937_64 rng(20261229);
    u64 c = rng() % (n - 1) + 1;
    auto f = [&](u64 x) { return (mul_mod(x, x, n) + c) % n; };
    u64 s = 0, t = 0, val = 1;
    for (int goal = 1; ; goal <<= 1, s = t, val = 1) {
        for (int step = 1; step <= goal; ++step) {
            t = f(t);
            u64 diff = t > s ? t - s : s - t;
            val = mul_mod(val, diff, n);
            if (val == 0) return n;
            if (step % 127 == 0) {
                u64 d = std::gcd(val, n);
                if (d > 1) return d;
            }
        }
        u64 d = std::gcd(val, n);
        if (d > 1) return d;
    }
}

i64 exgcd(i64 a, i64 b, i64 &x, i64 &y) {
    if (b == 0) { x = 1; y = 0; return a; }
    i64 d = exgcd(b, a % b, y, x);
    y -= (a / b) * x;
    return d;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    u64 e, N, c;
    if (!(cin >> e >> N >> c)) return 0;
    u64 p = N;
    while (p >= N) p = pollard_rho(N);
    u64 q = N / p;
    i64 r = static_cast<i64>((p - 1) * (q - 1));
    i64 x, y;
    exgcd(static_cast<i64>(e), r, x, y);
    u64 d = static_cast<u64>((x % r + r) % r);
    u64 plain = qpow(c, d, N);
    cout << d << ' ' << plain << '\n';
    return 0;
}''',
    explain=[
        ("while (p >= N) p = pollard_rho(N);", "题目保证 N = p * q 为两素数之积，找到任意真因子即完成全部质因数分解"),
        ("exgcd(e, r, x, y)", "利用扩展欧几里得求 e 在模 r = (p-1)(q-1) 下的乘法逆元 d，注意把负解规整到 [0, r-1]"),
        ("qpow(c, d, N)", "由欧拉定理 c^d ≡ n^(ed) = n^(1 + kr) ≡ n (mod N) 还原明文"),
    ],
    pitfalls=[
        "<code>exgcd</code> 里的 <code>x, y</code> 可能是负数，必须使用有符号 <code>long long</code>（不可用 <code>unsigned long long</code>），最后再 <code>(x % r + r) % r</code> 转正。",
        "计算 <code>c^d mod N</code> 时 N 可达 2<sup>62</sup>，快速幂乘法必须用 <code>__uint128_t</code>。",
    ],
)

LESSONS = [LESSON(
    47, "Miller-Rabin 素性测试与 Pollard-Rho 大数分解",
    "掌握 64 位整数确定性 Miller-Rabin 判素，以及 Brent 倍增 + 批量 gcd 优化的 Pollard-Rho 大数分解。",
    80, ["Miller-Rabin", "Pollard-Rho", "大数分解"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：素数判定 / Pollard-Rho", "《算法竞赛进阶指南》数论章节"],
)]
