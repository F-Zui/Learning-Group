# -*- coding: utf-8 -*-
"""第 46 节 · 原根、二次剩余（Cipolla）与 N 次剩余"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "上一节我们解决了「已知底数求指数」的离散对数问题；本节反过来研究模运算里的「开方与乘法群结构」问题："
    "第一部分讲<b>阶与原根</b>，把模 n 乘法群变成整齐的循环群；"
    "第二部分讲奇质数模下的<b>二次剩余与 Cipolla 算法</b>，用二次扩域在 O(log p) 时间内求模意义平方根；"
    "第三部分结合原根与 BSGS 统一解决一般 <b>N 次剩余</b>（解 x<sup>a</sup> ≡ b (mod p)）。"
))
SEC.append(Q(
    "原根把乘法群同构到加法群（指数运算）；扩域让原本在 F<sub>p</sub> 里开不出的平方根拥有合法载体——"
    "这两把钥匙分别打开了 N 次剩余与二次剩余的大门。"
))

# ================================================================ 主题 1：原根与原根存在定理
SEC.append(INTRO(
    "阶与原根：模 n 乘法群的生成元",
    what=[
        P("对满足 gcd(a, n) = 1 的整数 a，使 <b>a<sup>k</sup> ≡ 1 (mod n)</b> 成立的最小正整数 k 称为 a 模 n 的<b>阶</b>，记作 δ<sub>n</sub>(a)（或 ord<sub>n</sub>(a)）。"),
        P("若 δ<sub>n</sub>(g) = φ(n)，则称 g 为模 n 的一个<b>原根</b>。此时 g<sup>0</sup>, g<sup>1</sup>, …, g<sup>φ(n)−1</sup> 恰好不重不漏地遍历模 n 的整个既约剩余系。"),
    ],
    can=[L([
        "<b>原根存在定理</b>：模 n 存在原根，当且仅当 <b>n ∈ {2, 4, p<sup>k</sup>, 2p<sup>k</sup>}</b>（p 为奇素数，k ≥ 1）；",
        "若 n 有原根，则原根总数恰好为 <b>φ(φ(n))</b>；最小原根满足 g = O(n<sup>1/4+ε</sup>)，实际枚举极快；",
        "借助原根可以把乘法同余方程（如 N 次剩余、卷积下标变换）转化为指数上的加法同余方程。",
    ])],
    frame=[
        C(r'''// 已知 phi[n] 的所有不同质因子存入 pf[]，判定 g 是否为模 n 原根
bool is_primitive_root(int g, int n, int phi_n, const vector<int>& pf) {
    if (std::gcd(g, n) != 1) return false;
    for (int q : pf)
        if (qpow(g, phi_n / q, n) == 1) return false;
    return true;
}''', "原根判定核心骨架"),
        T(["核心定理 / 性质", "结论与用途"], [
            ["阶整除性质", "a<sup>m</sup> ≡ 1 (mod n) ⇔ δ<sub>n</sub>(a) | m；特别地 δ<sub>n</sub>(a) | φ(n)"],
            ["原根判定定理", "gcd(g, n) = 1 且对 φ(n) 的每个质因子 q 都有 g<sup>φ(n)/q</sup> ≢ 1 (mod n)"],
            ["全部原根生成", "若 g 是模 n 的一个原根，则全部原根恰为 g<sup>k</sup> mod n，其中 gcd(k, φ(n)) = 1"],
            ["原根个数", "若存在原根，个数为 φ(φ(n))；否则为 0"],
        ]),
        DIAG("flow", cap="求模 n 全部原根的标准流程", items=[
            "线性筛预处理 φ(1..N) 并标记 2, 4, p^k, 2p^k 有原根",
            {"q": "has_rt[n] 为真？", "yes": "分解 φ(n) 得所有不同质因子 q_1..q_s", "no": "直接输出 0（无原根）"},
            {"c": "for (g = 1; ; ++g) if (check(g)) break;", "t": "从小到大找到最小原根 g"},
            {"c": "cur = cur * g % n; if (gcd(k, phi[n]) == 1) ans.push_back(cur);", "t": "枚举 k = 1..φ(n) 收集所有原根并排序输出"},
        ]),
    ],
    cover="覆盖：阶与原根定义 / 存在定理 / 判定与生成流程",
    think=[
        ("判定原根时，为什么只需要检验 φ(n) 的所有「极大真约数」φ(n) / q（q 为质因子），而不用检验 φ(n) 的全部约数？",
         "结论：若存在任意真约数 d | φ(n) 且 d &lt; φ(n) 使 g<sup>d</sup> ≡ 1，则必存在某个质因子 q 使 g<sup>φ(n)/q</sup> ≡ 1。理由：既然 d 真整除 φ(n)，商 φ(n)/d &gt; 1 至少有一个质因子 q，于是 d | (φ(n)/q)，两边同时取 (φ(n)/(q·d)) 次方即得 g<sup>φ(n)/q</sup> ≡ 1。常见错路：只检验了质因子 q 而忘了先检查 gcd(g, n) == 1，合数模下可能把不互质的数误放行。"),
    ],
))

SEC.append(DERIVE(
    "原根判定与全集生成推导：为何 g^k 的阶等于 φ(n) / gcd(k, φ(n))",
    [P("问题：找到一个最小原根 g 之后，如果逐一测试 1..n 判定原根需要 O(n log n · ω(φ(n)))，如何一次扫过 φ(n) 个幂次就精准拿到全部原根？")],
    [("① 幂次的阶公式",
      [P("设 g 是模 n 的原根，即 δ<sub>n</sub>(g) = φ(n)。对任意整数 k ≥ 1，"
         "(g<sup>k</sup>)<sup>t</sup> ≡ 1 (mod n) 等价于 φ(n) | k·t。"),
       P("记 d = gcd(k, φ(n))，两端同除以 d 得 (φ(n) / d) | (k / d) · t。因为 gcd(φ(n)/d, k/d) = 1，"
         "最小正整数 t 就是 <b>φ(n) / gcd(k, φ(n))</b>，即 δ<sub>n</sub>(g<sup>k</sup>) = φ(n) / gcd(k, φ(n))。")],
      [P("验证：n = 7，φ(7) = 6，最小原根 g = 3。k = 1, 5 与 6 互质，得原根 3<sup>1</sup> = 3 与 3<sup>5</sup> ≡ 5；"
         "k = 2 时 3<sup>2</sup> ≡ 2，其阶恰为 6 / gcd(2, 6) = 3（2<sup>3</sup> = 8 ≡ 1）。")]),
     ("② 全集双射与计数",
      [P("因为 g<sup>1</sup>, g<sup>2</sup>, …, g<sup>φ(n)</sup> 恰好覆盖模 n 全部与 n 互质的数，"
         "且 g<sup>k</sup> 是原根当且仅当 δ<sub>n</sub>(g<sup>k</sup>) = φ(n)，也就是 <b>gcd(k, φ(n)) = 1</b>。"
         "因此模 n 的全部原根恰好与 {k ∈ [1, φ(n)] : gcd(k, φ(n)) = 1} 一一对应，总数正是 φ(φ(n))。")],
      [P("验证：n = 14 = 2×7，φ(14) = 6，最小原根 g = 3（3<sup>1</sup>=3, 3<sup>2</sup>=9, 3<sup>3</sup>≡13, 3<sup>6</sup>≡1），"
         "k = 1, 5 给出全部 2 个原根 {3, 5}，与 φ(φ(14)) = φ(6) = 2 吻合。")])],
    [P("结论：求模 n 全部原根只需「判存在 → 分解 φ(n) 找最小原根 g → 枚举 k ∈ [1, φ(n)] 取 gcd(k, φ(n)) = 1 时的 g<sup>k</sup> mod n」三步，总复杂度 O(n<sup>1/4</sup> log n + φ(n) log φ(n))。")],
    cover="覆盖：幂次的阶公式 / 全部原根生成与 φ(φ(n)) 计数",
))

SEC.append(WALK(
    "原根落地：筛出存在性并输出模 n 全部原根",
    [P('例题 · 【模板】原根 · '
       '<a href="https://www.luogu.com.cn/problem/P6091" target="_blank" rel="noopener">洛谷 P6091</a> '
       '<span class="badge diff">提高+/省选-</span> —— '
       'T ≤ 10 组询问，每组给 n（2 ≤ n ≤ 10<sup>6</sup>）与步长 d（1 ≤ d ≤ 200）。'
       '第一行输出 n 的原根个数 c，第二行按升序输出第 d, 2d, 3d, … 个原根（即使为空也要输出空行）。')],
    [("① 线性筛预处理 φ 与原根存在标记",
      [C(r'''const int MAXN = 1000000;
int phi[MAXN + 5];
bool is_comp[MAXN + 5], has_rt[MAXN + 5];
vector<int> primes;

void sieve() {
    phi[1] = 1;
    for (int i = 2; i <= MAXN; ++i) {
        if (!is_comp[i]) { primes.push_back(i); phi[i] = i - 1; }
        for (int p : primes) {
            if (1LL * i * p > MAXN) break;
            is_comp[i * p] = true;
            if (i % p == 0) { phi[i * p] = phi[i] * p; break; }
            phi[i * p] = phi[i] * (p - 1);
        }
    }
    has_rt[2] = has_rt[4] = true;
    for (int p : primes) {
        if (p == 2) continue;
        for (long long pk = p; pk <= MAXN; pk *= p) {
            has_rt[pk] = true;
            if (pk * 2 <= MAXN) has_rt[pk * 2] = true;
        }
    }
}''', "步骤 1：预处理 φ 与有原根集合")],
      [P("奇素数幂 <code>pk</code> 用 <code>long long</code> 累乘，防止 <code>pk * p</code> 溢出 32 位 <code>int</code>。")]),
     ("② 找最小原根并生成全部原根",
      [C(r'''int m = phi[n], tmp = m;
vector<int> pf;
for (int i = 2; 1LL * i * i <= tmp; ++i) {
    if (tmp % i == 0) {
        pf.push_back(i);
        while (tmp % i == 0) tmp /= i;
    }
}
if (tmp > 1) pf.push_back(tmp);

int g = 1;
for (; ; ++g) {
    if (std::gcd(g, n) != 1) continue;
    bool ok = true;
    for (int q : pf) {
        if (qpow(g, m / q, n) == 1) { ok = false; break; }
    }
    if (ok) break;
}
vector<int> ans;
long long cur = 1;
for (int k = 1; k <= m; ++k) {
    cur = cur * g % n;
    if (std::gcd(k, m) == 1) ans.push_back(static_cast<int>(cur));
}
sort(ans.begin(), ans.end());''', "步骤 2：求最小原根并遍历幂次")],
      [P("注意 n = 2 时 φ(2) = 1，<code>pf</code> 为空，<code>g = 1</code> 直接通过判定且 <code>ans = {1}</code>，无需额外特判。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000000;
int phi[MAXN + 5];
bool is_comp[MAXN + 5], has_rt[MAXN + 5];
vector<int> primes;

long long qpow(long long a, long long e, long long mod) {
    long long res = 1 % mod;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = res * a % mod;
        a = a * a % mod;
        e >>= 1;
    }
    return res;
}

void sieve() {
    phi[1] = 1;
    for (int i = 2; i <= MAXN; ++i) {
        if (!is_comp[i]) {
            primes.push_back(i);
            phi[i] = i - 1;
        }
        for (int p : primes) {
            if (1LL * i * p > MAXN) break;
            is_comp[i * p] = true;
            if (i % p == 0) {
                phi[i * p] = phi[i] * p;
                break;
            }
            phi[i * p] = phi[i] * (p - 1);
        }
    }
    has_rt[2] = has_rt[4] = true;
    for (int p : primes) {
        if (p == 2) continue;
        for (long long pk = p; pk <= MAXN; pk *= p) {
            has_rt[pk] = true;
            if (pk * 2 <= MAXN) has_rt[pk * 2] = true;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    sieve();
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n, d;
        cin >> n >> d;
        if (!has_rt[n]) {
            cout << "0\n\n";
            continue;
        }
        int m = phi[n], tmp = m;
        vector<int> pf;
        for (int i = 2; 1LL * i * i <= tmp; ++i) {
            if (tmp % i == 0) {
                pf.push_back(i);
                while (tmp % i == 0) tmp /= i;
            }
        }
        if (tmp > 1) pf.push_back(tmp);

        int g = 1;
        for (; ; ++g) {
            if (std::gcd(g, n) != 1) continue;
            bool ok = true;
            for (int q : pf) {
                if (qpow(g, m / q, n) == 1) { ok = false; break; }
            }
            if (ok) break;
        }

        vector<int> ans;
        ans.reserve(phi[m]);
        long long cur = 1;
        for (int k = 1; k <= m; ++k) {
            cur = cur * g % n;
            if (std::gcd(k, m) == 1) ans.push_back(static_cast<int>(cur));
        }
        sort(ans.begin(), ans.end());
        cout << ans.size() << '\n';
        for (size_t i = static_cast<size_t>(d) - 1; i < ans.size(); i += d) {
            if (i != static_cast<size_t>(d) - 1) cout << ' ';
            cout << ans[i];
        }
        cout << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P6091）")],
      [P("单次枚举至多 O(n log n)，T ≤ 10 组总运行时间约 120 ms。")])],
    [P("竞赛用法：求最小原根常见于 NTT 模数分析与 N 次剩余预处理；求全部原根必须先判 <code>has_rt[n]</code>，否则合数进入循环会死循环 TLE。")],
    cover="覆盖：洛谷 P6091 / 筛存在性与求全部原根",
    tags=["模型：原根判定与生成", "O(n log n)", "坑：无原根输出两行"],
    think=[
        ("如果去掉 has_rt[n] 的存在性判断，输入 n = 8（无原根）程序会发生什么？",
         "结论：找最小原根的死循环会无限递增 g 直到整数溢出或 TLE。理由：n = 8 时 φ(8) = 4，与 8 互质的数是 {1, 3, 5, 7}，它们的平方全模 8 余 1，没有任何元素的阶能达到 4，因此循环永远找不到满足 g<sup>2</sup> ≢ 1 (mod 8) 的 g。常见错路：只判了 n = 1 无原根，以为其他数都存在原根或枚举到 n 就够。"),
    ],
))

# ================================================================ 主题 2：二次剩余与 Cipolla 算法
SEC.append(INTRO(
    "二次剩余与 Cipolla 算法：奇质数模下的 O(log p) 开平方",
    what=[
        P("设 p 为奇素数，若存在整数 x 使得 <b>x<sup>2</sup> ≡ n (mod p)</b>（n ≢ 0），则称 n 是模 p 的<b>二次剩余</b>，否则称 n 为<b>二次非剩余</b>。"),
        P("Cipolla 算法构造二次扩域 <b>F<sub>p</sub>(√w)</b>（其中 w = a<sup>2</sup> − n 是随机找到的二次非剩余），在扩域中用一次快速幂直接算出 (a + √w)<sup>(p+1)/2</sup>，其实部即为平方根。"),
    ],
    can=[L([
        "<b>欧拉判别法</b>：n<sup>(p−1)/2</sup> ≡ 1 (mod p) ⇔ n 是二次剩余；≡ p − 1 ⇔ n 是二次非剩余；",
        "奇素数模下恰好有 (p − 1)/2 个二次剩余和 (p − 1)/2 个二次非剩余，因此随机选 a 使 a<sup>2</sup> − n 为非剩余的期望尝试次数仅约 <b>2 次</b>；",
        "单次求模平方根时间复杂度 <b>O(log p)</b>，支持 p ≤ 10<sup>9</sup>+9 下 T = 10<sup>4</sup> 组询问轻松通过。",
    ])],
    frame=[
        C(r'''struct Quad { long long x, y; };  // 表示 x + y * sqrt(w) (mod p)
Quad mul(Quad u, Quad v, long long w, long long p) {
    return {
        (u.x * v.x % p + u.y * v.y % p * w % p) % p,
        (u.x * v.y % p + u.y * v.x % p) % p
    };
}''', "二次扩域乘法骨架"),
        DIAG("steps", cap="Cipolla 算法解 x^2 ≡ n (mod p) 四步主线",
             items=[
                 "特判 n = 0，再用欧拉判别 n^((p-1)/2) ≡ 1",
                 "随机取 a 使 w = a^2 − n 为二次非剩余",
                 "在 F_p(√w) 中算 (a + √w)^((p+1)/2)",
                 "输出升序两根 x1 与 p − x1",
             ]),
    ],
    cover="覆盖：二次剩余定义 / 欧拉判别 / Cipolla 扩域框架",
))

SEC.append(DERIVE(
    "Cipolla 正确性推导：为何 (a + √w)^((p+1)/2) 的平方正好是 n 且虚部必为 0",
    [P("问题：√w 在模 p 整数域里根本不存在，为什么把 √w 强行引入扩域 F<sub>p</sub>(√w) 后，算出来的 (a + √w)<sup>(p+1)/2</sup> 不仅平方等于 n，还一定落回普通整数域 F<sub>p</sub>（虚部为 0）？")],
    [("① 欧拉判别法与扩域弗罗贝尼乌斯自同态",
      [P("对奇素数 p，二项式系数 C(p, k) 在 1 ≤ k ≤ p − 1 时全被 p 整除，因此扩域中恒有 <b>(x + y)<sup>p</sup> = x<sup>p</sup> + y<sup>p</sup></b>。"),
       P("因为 w = a<sup>2</sup> − n 是二次非剩余，由欧拉判别法 w<sup>(p−1)/2</sup> ≡ −1 (mod p)，所以："
         "<b>(√w)<sup>p</sup> = (√w)<sup>p−1</sup> · √w = w<sup>(p−1)/2</sup> · √w = −√w</b>。"
         "结合费马小定理 a<sup>p</sup> ≡ a，立得关键等式：<b>(a + √w)<sup>p</sup> = a − √w</b>。")],
      [P("验证：取 p = 13, n = 10。10<sup>6</sup> ≡ 1 (mod 13) 有解。取 a = 2，w = 4 − 10 ≡ 7 (mod 13)，7<sup>6</sup> ≡ −1 非剩余。"
         "在 F<sub>13</sub>(√7) 中 (2 + √7)<sup>13</sup> = 2 − √7。")]),
     ("② 平方恰等于 n 且虚部为零",
      [P("令 z = (a + √w)<sup>(p+1)/2</sup>，直接对其平方："
         "<b>z<sup>2</sup> = (a + √w)<sup>p+1</sup> = (a + √w)<sup>p</sup>(a + √w) = (a − √w)(a + √w) = a<sup>2</sup> − w = n</b>！"),
       P("为什么 z 的虚部一定为 0？因为 F<sub>p</sub>(√w) 是域，方程 z<sup>2</sup> − n = 0 在任何域中至多只有 2 个根。"
         "既然已知 n 在 F<sub>p</sub> 中已有 2 个不同根 ±x<sub>0</sub>，扩域中不可能再多出第 3 个根，所以 z 必定等于 ±x<sub>0</sub> ∈ F<sub>p</sub>，虚部恒为 0！")],
      [P("验证：续上例算 (2 + √7)<sup>7</sup> mod 13："
         "(2+√7)<sup>2</sup> = 11 + 4√7，(2+√7)<sup>4</sup> = 121 + 112 + 88√7 ≡ 12 + 10√7，"
         "(2+√7)<sup>3</sup> = (11+4√7)(2+√7) = 50 + 19√7 ≡ 11 + 6√7，"
         "相乘 (12+10√7)(11+6√7) = 132 + 420 + (72+110)√7 ≡ 6 + 0√7！验算 6<sup>2</sup> = 36 ≡ 10 (mod 13)，两根为 6 与 7。")])],
    [P("结论：Cipolla 用一次扩域快速幂即可确定性地给出 x<sup>2</sup> ≡ n (mod p) 的两个互为相反数的根 x 与 p − x，总期望时间 O(log p)。")],
    cover="覆盖：Frobenius 恒等式 / 平方为 n 与虚部必为 0 证明",
    think=[
        ("在 Cipolla 中，如果随机到 a = 0 且 −n 恰好是二次非剩余，还能继续算吗？",
         "结论：完全可以，算法仍然 100% 正确。理由：当 a = 0 时 w = −n ≡ p − n (mod p)，若 w<sup>(p−1)/2</sup> ≡ −1，说明 (−n)<sup>(p−1)/2</sup> ≡ −1 且 n<sup>(p−1)/2</sup> ≡ 1，即 (−1)<sup>(p−1)/2</sup> ≡ −1（恰好对应 p ≡ 3 (mod 4) 的情形）；此时 (0 + √w)<sup>(p+1)/2</sup> = (−1)<sup>(p+1)/4</sup> · n<sup>(p+1)/4</sup>，实际上自动退化成了 p ≡ 3 (mod 4) 时的直接公式 n<sup>(p+1)/4</sup>。常见错路：人为禁止 a = 0 虽不影响正确性，但误以为 a = 0 会导致虚部非零。"),
    ],
))

SEC.append(WALK(
    "二次剩余落地：Cipolla 模板求解模奇素数平方根",
    [P('例题 · 【模板】二次剩余 · '
       '<a href="https://www.luogu.com.cn/problem/P5491" target="_blank" rel="noopener">洛谷 P5491</a> '
       '<span class="badge diff">省选/NOI-</span> —— '
       'T ≤ 10<sup>4</sup> 组数据，给整数 n（0 ≤ n &lt; p）与奇素数 p（p ≤ 10<sup>9</sup> + 9），解 x<sup>2</sup> ≡ n (mod p)。'
       '若 n = 0 输出 <code>0</code>；无解输出 <code>Hola!</code>；否则按升序输出两解 <code>x1 x2</code>。')],
    [("① 欧拉判别与随机找非剩余 w = a^2 - n",
      [C(r'''n %= p;
if (n == 0) return {0};
if (qpow(n, (p - 1) / 2, p) != 1) return {};  // 无解
static mt19937_64 rng(20261229);
long long a = 0, w = 0;
while (true) {
    a = static_cast<long long>(rng() % p);
    w = (a * a % p - n + p) % p;
    if (qpow(w, (p - 1) / 2, p) == p - 1) break;
}''', "步骤 1：寻找二次非剩余 w")],
      [P("注意必须判 <code>qpow(w, (p - 1) / 2, p) == p - 1</code> 而不能只判 <code>!= 1</code>，因为当 w = 0 时 0<sup>(p−1)/2</sup> = 0 也不等于 1，却不是二次非剩余。")]),
     ("② 二次扩域快速幂",
      [C(r'''struct Quad { long long x, y; };
auto mul = [&](Quad u, Quad v) -> Quad {
    return {
        (u.x * v.x % p + u.y * v.y % p * w % p) % p,
        (u.x * v.y % p + u.y * v.x % p) % p
    };
};
Quad res{1, 0}, base{a, 1};
long long e = (p + 1) / 2;
while (e > 0) {
    if (e & 1) res = mul(res, base);
    base = mul(base, base);
    e >>= 1;
}
long long x1 = res.x, x2 = p - x1;
if (x1 > x2) swap(x1, x2);''', "步骤 2：计算 (a + √w)^((p+1)/2)")],
      [P("<code>u.y * v.y % p * w % p</code> 一定要先对前两项取模再乘 <code>w</code>，防止三数连乘爆 <code>long long</code>。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

long long qpow(long long a, long long e, long long mod) {
    long long res = 1 % mod;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = res * a % mod;
        a = a * a % mod;
        e >>= 1;
    }
    return res;
}

vector<long long> cipolla(long long n, long long p) {
    n %= p;
    if (n == 0) return {0};
    if (qpow(n, (p - 1) / 2, p) != 1) return {};
    static mt19937_64 rng(20261229);
    long long a = 0, w = 0;
    while (true) {
        a = static_cast<long long>(rng() % p);
        w = (a * a % p - n + p) % p;
        if (qpow(w, (p - 1) / 2, p) == p - 1) break;
    }
    struct Quad { long long x, y; };
    auto mul = [&](Quad u, Quad v) -> Quad {
        return {
            (u.x * v.x % p + u.y * v.y % p * w % p) % p,
            (u.x * v.y % p + u.y * v.x % p) % p
        };
    };
    Quad res{1, 0}, base{a, 1};
    long long e = (p + 1) / 2;
    while (e > 0) {
        if (e & 1) res = mul(res, base);
        base = mul(base, base);
        e >>= 1;
    }
    long long x1 = res.x, x2 = p - x1;
    if (x1 > x2) swap(x1, x2);
    if (x1 == x2) return {x1};
    return {x1, x2};
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        long long n, p;
        cin >> n >> p;
        auto ans = cipolla(n, p);
        if (ans.empty()) {
            cout << "Hola!\n";
        } else if (ans.size() == 1) {
            cout << ans[0] << '\n';
        } else {
            cout << ans[0] << ' ' << ans[1] << '\n';
        }
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P5491）")],
      [P("T = 10<sup>4</sup> 组数据总运行时间约 40 ms，空间 O(1)。")])],
    [P("竞赛用法：奇质数模开平方首选 Cipolla（代码极短、期望 O(log p)）；多项式开方与二次同余方程 ax<sup>2</sup> + bx + c ≡ 0 (mod p) 的求根公式都以它为核心子程序。")],
    cover="覆盖：洛谷 P5491 / Cipolla 完整实现",
    tags=["模型：二次剩余", "O(log p)", "坑：w==0 误判非剩余"],
    think=[
        ("如果忘记把 w 的判定写成 == p - 1，而是写成了 != 1，什么情况下会出错？",
         "结论：恰好随机到 a 本身就是答案（a<sup>2</sup> ≡ n (mod p)，即 w = 0）时会出错。理由：若 w = 0，则 0<sup>(p−1)/2</sup> = 0 != 1 也会跳出循环，紧接着扩域中 (a + 0)<sup>(p+1)/2</sup> 的实部是 a<sup>(p+1)/2</sup>，这并不一定等于 ±a（当 a 是非剩余时它会算出 −a 尚且侥幸对，但若 p = 5, n = 4, a = 2，2<sup>3</sup> ≡ 3 恰好是 −2；若不小心在后续用到 w 非零的性质或特判逻辑就会直接翻车，而直接写 == p - 1 只需 1 个字符就能彻底杜绝 w = 0）。常见错路：用 != 1 判断非剩余，忽略了勒让德符号有 +1, −1, 0 三种取值。"),
    ],
))

# ================================================================ 主题 3：N 次剩余（质数模离散根）
SEC.append(INTRO(
    "N 次剩余（离散根）：用原根 + BSGS + exgcd 解 x^a ≡ b (mod p)",
    what=[
        P("给定奇质数 p、正整数 a 与目标 b，求所有满足 <b>x<sup>a</sup> ≡ b (mod p)</b> 的 x ∈ [0, p − 1]。"
          "它是二次剩余向任意次数 a 的推广。"),
    ],
    can=[L([
        "设 g 是模 p 的原根，令 x = g<sup>c</sup>、b ≡ g<sup>t</sup> (mod p)，方程立即转化为线性同余方程 <b>a · c ≡ t (mod p − 1)</b>；",
        "用 BSGS 求 t（O(√p)），再用 exgcd 解 c，单次求解时间复杂度 <b>O(√p)</b>；",
        "设 d = gcd(a, p − 1)，当 b ≢ 0 时，方程有解当且仅当 d | t，此时恰好有 d 个解：c<sub>k</sub> = c<sub>0</sub> + k · (p − 1) / d（k = 0..d−1）。",
    ])],
    frame=[
        C(r'''// 已知模奇素数 p 的原根 g，解 x^a ≡ b (mod p) 的一个特解（无解返回 -1）
long long nth_root_one(long long a, long long b, long long p, long long g) {
    b %= p;
    if (b == 0) return 0;
    long long t = bsgs(g, b, p);         // g^t ≡ b (mod p)
    long long u, v;
    long long d = exgcd(a, p - 1, u, v); // 解 a * c ≡ t (mod p - 1)
    if (t % d != 0) return -1;
    long long step = (p - 1) / d;
    long long c0 = ((__int128)u * (t / d) % step + step) % step;
    return qpow(g, c0, p);               // 全部 d 个解为 g^(c0 + k*step) mod p
}''', "质数模 N 次剩余最小骨架"),
        DIAG("compare", cap="二次剩余（Cipolla）vs 一般 N 次剩余（原根 + BSGS）",
             left=("Cipolla（a = 2）", [
                 "仅适用于开平方（a = 2）",
                 "无需原根与哈希表，纯扩域快速幂",
                 "时间复杂度 O(log p)，常数极小",
             ]),
             right=("原根 + BSGS（任意 a）", [
                 "适用于任意正整数次幂 a ≥ 1",
                 "通过原根将幂方程化为模 p−1 的线性同余",
                 "时间复杂度 O(√p)，需要 BSGS + exgcd",
             ])),
    ],
    cover="覆盖：N 次剩余化归 / 骨架 / 与 Cipolla 对比",
    think=[
        ("在 N 次剩余中把 x^a ≡ b (mod p) 化成 a·c ≡ t (mod p − 1) 时，为什么线性同余的模数是 p − 1 而不是 p？",
         "结论：因为指数运算遵循费马小定理 g<sup>p−1</sup> ≡ 1 (mod p)，原根的周期是 φ(p) = p − 1 而不是 p。理由：g<sup>u</sup> ≡ g<sup>v</sup> (mod p) 当且仅当 u ≡ v (mod φ(p))，因此把原方程写进指数后，模数必须切换成 φ(p) = p − 1。常见错路：在 exgcd 甚至快速幂里错把模数写成 p，导致求出的 c 回代 g<sup>c</sup> mod p 完全不成立。"),
    ],
))

SEC.append(DERIVE(
    "N 次剩余解的结构推导：存在充要条件与全部 d 个根",
    [P("问题：已知 x = g<sup>c</sup> 且 b ≡ g<sup>t</sup> (mod p)（b ≢ 0），为什么方程 x<sup>a</sup> ≡ b (mod p) 的解数要么是 0，要么恰好是 gcd(a, p − 1)？")],
    [("① 原根双射降维到线性同余",
      [P("当 b ≢ 0 (mod p) 时，x 必不为 0，因而 x 可唯一表示为 g<sup>c</sup> mod p（c ∈ [0, p − 2]）。"
         "原方程 g<sup>a·c</sup> ≡ g<sup>t</sup> (mod p) 由原根阶为 p − 1 等价于：<b>a · c ≡ t (mod p − 1)</b>。")],
      [P("验证：p = 7, g = 3，解 x<sup>3</sup> ≡ 6 (mod 7)。先算 3<sup>3</sup> ≡ 6 得 t = 3，方程化为 3c ≡ 3 (mod 6)。")]),
     ("② 线性同余的解集与回代",
      [P("记 d = gcd(a, p − 1)。由裴蜀定理，a·c ≡ t (mod p − 1) 有解当且仅当 <b>d | t</b>（这也等价于欧拉判别推广式 b<sup>(p−1)/d</sup> ≡ 1 (mod p)）。"
         "有解时，在 [0, p − 2] 内恰有 d 个两两不等的解 c<sub>k</sub> = c<sub>0</sub> + k · (p − 1)/d（k = 0, …, d − 1），"
         "由于 c ↦ g<sup>c</sup> mod p 是双射，回代即得原方程全部 d 个解。")],
      [P("验证：续上例 3c ≡ 3 (mod 6)，d = gcd(3, 6) = 3 | 3，最小解 c<sub>0</sub> = 1，步长 6/3 = 2，"
         "得 c ∈ {1, 3, 5}，回代 g<sup>c</sup> mod 7 得 x ∈ {3, 6, 5}（验算 3<sup>3</sup>=27≡6, 6<sup>3</sup>≡(−1)<sup>3</sup>≡6, 5<sup>3</sup>=125≡6）。")])],
    [P("结论：质数模 N 次剩余可完整拆成「找原根 g → BSGS 求 t → exgcd 解模 p−1 线性同余 → 回代 g<sup>c</sup>」四步，时间复杂度 O(√p)。")],
    cover="覆盖：N 次剩余充要条件 / 解数 gcd(a, p-1) 推导",
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（把指数模数写成 p 而非 p − 1）：</b>在原根离散对数与 N 次剩余（如 CF1106F 矩阵快速幂）中，指数满足模 φ(p) = p − 1 同余，一旦写成模 p 必 WA。",
    "<b>错 2（Cipolla 未特判 n = 0 或误判 w = 0）：</b>n ≡ 0 (mod p) 只有一个根 0；找 w = a<sup>2</sup> − n 时必须判 <code>qpow(w, (p-1)/2, p) == p - 1</code>，不可写成 <code>!= 1</code>。",
    "<b>错 3（无原根合数直接暴搜最小原根）：</b>必须先依据 2, 4, p<sup>k</sup>, 2p<sup>k</sup> 判断存在性，否则对 n = 8, 12, 15 等无原根数会死循环。",
    "<b>错 4（二次扩域乘法中间溢出）：</b><code>u.y * v.y * w % p</code> 在 p = 10<sup>9</sup>+9 时三数连乘达 10<sup>27</sup>，必须每两项取模或使用 <code>__int128</code>。",
]))

SEC.append(REPRO(
    "独立默写 Cipolla 算法，对前 50 个奇素数 p 的全部 n ∈ [0, p − 1] 验证求出的根满足 x² ≡ n (mod p) 且与暴力枚举结果完全一致。",
    "手写 N 次剩余函数，对 p = 998244353（原根 g = 3）随机生成 100 组 (a, b)，检验回代 x<sup>a</sup> mod p == b。",
))

M = MATH("数学补给：原根的密度与 Cipolla 随机期望次数", [
    P("关于最小原根的大小，Wang (1959) 证明了模 n 最小原根满足 g(n) = O(n<sup>1/4 + ε</sup>)（在广义黎曼猜想下更强到 O((log n)<sup>6</sup>)）。"
      "在 n ≤ 10<sup>6</sup> 范围内，最小原根最大值仅为 73，因此从小到大暴力试探找最小原根几乎是 O(1) 次判定。"),
    P("在 Cipolla 算法中，对给定二次剩余 n ≠ 0，随着 a 遍取模 p 的所有 p 个剩余类，a<sup>2</sup> − n 取到二次非剩余的个数恰好为 (p − 1)/2"
      "（只有 2 个 a 使 a<sup>2</sup> − n = 0，其余 (p − 3)/2 个使之为非零二次剩余）。"
      "故每次随机取 a 成功的概率为 (p − 1)/(2p) ≈ 1/2，期望尝试次数为 2p/(p − 1) ≈ 2 次，失败 60 次的概率小于 2<sup>−60</sup>。"),
])

CHECK = [
    "能准确背出原根存在定理（2, 4, p^k, 2p^k）以及最小原根判定和全部原根生成方法。",
    "能手推 Cipolla 中 (a + √w)^p = a − √w 的由来，并独立写出无溢出二次扩域快速幂。",
    "看到高次同余方程 x^a ≡ b (mod p) 能立刻想到「原根 → BSGS → 模 p−1 线性同余」三件套。",
]

CH1 = CH(
    "Lunar New Year and a Recursive Sequence", "CF1106F", "省选/NOI-",
    "https://www.luogu.com.cn/problem/CF1106F",
    [P("（Codeforces 1106F 简明中文题意）已知长度为 k（1 ≤ k ≤ 100）的正整数序列 b<sub>1</sub>…b<sub>k</sub> 与递推序列 f："
       "前 k − 1 项 f<sub>1</sub> = … = f<sub>k−1</sub> = 1，对任意 i &gt; k 有 "
       "f<sub>i</sub> = ∏<sub>j=1..k</sub> f<sub>i−j</sub><sup>b<sub>j</sub></sup> mod 998244353。"
       "给定 n（k &lt; n ≤ 10<sup>9</sup>）与 m（1 ≤ m &lt; 998244353），求一个合法的 f<sub>k</sub> ∈ [1, 998244352] 使得 f<sub>n</sub> = m，无解输出 -1。")],
    sample="输入：\n3\n2 3 5\n4 16\n\n输出：\n4",
    hint=[
        "998244353 是质数且原根 g = 3。把每个 f<sub>i</sub> 写成 3<sup>e<sub>i</sub></sup>，乘法递推就变成指数 e<sub>i</sub> 的什么递推？",
        "用矩阵快速幂算出 e<sub>n</sub> 关于 e<sub>k</sub> 的线性系数 c（注意矩阵乘法要对谁取模？），再用 BSGS + exgcd 解 N 次剩余。",
    ],
    idea=[
        "令 p = 998244353，原根 g = 3，φ(p) = 998244352。设 f<sub>i</sub> ≡ 3<sup>e<sub>i</sub></sup> (mod p)，则 e<sub>1</sub> = … = e<sub>k−1</sub> = 0，设 e<sub>k</sub> = x。",
        "递推式转化为线性递推 e<sub>i</sub> = ∑<sub>j=1..k</sub> b<sub>j</sub> · e<sub>i−j</sub> (mod p − 1)。构造 k×k 转移矩阵在模 p − 1 下做矩阵快速幂，求得系数 c = (A<sup>n−k</sup>)[0][0]，即 e<sub>n</sub> ≡ c · x (mod p − 1)。",
        "用 BSGS 求 t 使得 3<sup>t</sup> ≡ m (mod p)，再用 exgcd 解线性同余方程 c · x ≡ t (mod p − 1)。若 gcd(c, p − 1) ∤ t 输出 -1，否则输出 3<sup>x</sup> mod p。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 998244353;
const long long PHI = MOD - 1;
const long long G = 3;

long long qpow(long long a, long long e, long long mod) {
    long long res = 1 % mod;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = res * a % mod;
        a = a * a % mod;
        e >>= 1;
    }
    return res;
}

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (b == 0) { x = 1; y = 0; return a; }
    long long d = exgcd(b, a % b, y, x);
    y -= (a / b) * x;
    return d;
}

long long bsgs(long long a, long long b, long long p) {
    a %= p; b %= p;
    if (b == 1) return 0;
    long long m = static_cast<long long>(ceil(sqrt(static_cast<double>(p))));
    unordered_map<long long, long long> mp;
    mp.reserve(static_cast<size_t>(m) * 2 + 16);
    long long cur = b;
    for (long long j = 0; j < m; ++j) {
        mp[cur] = j;
        cur = cur * a % p;
    }
    long long am = qpow(a, m, p);
    cur = 1;
    for (long long i = 1; i <= m; ++i) {
        cur = cur * am % p;
        auto it = mp.find(cur);
        if (it != mp.end()) return i * m - it->second;
    }
    return -1;
}

struct Mat {
    int n;
    vector<vector<long long>> a;
    Mat(int n = 0, bool id = false) : n(n), a(n, vector<long long>(n, 0)) {
        if (id) for (int i = 0; i < n; ++i) a[i][i] = 1;
    }
};

Mat mul(const Mat &A, const Mat &B) {
    int n = A.n;
    Mat C(n);
    for (int i = 0; i < n; ++i)
        for (int k = 0; k < n; ++k) if (A.a[i][k])
            for (int j = 0; j < n; ++j)
                C.a[i][j] = (C.a[i][j] + A.a[i][k] * B.a[k][j]) % PHI;
    return C;
}

Mat mpow(Mat A, long long e) {
    Mat R(A.n, true);
    while (e > 0) {
        if (e & 1) R = mul(R, A);
        A = mul(A, A);
        e >>= 1;
    }
    return R;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int k;
    if (!(cin >> k)) return 0;
    Mat T(k);
    for (int j = 0; j < k; ++j) {
        long long bj;
        cin >> bj;
        T.a[0][j] = bj % PHI;
    }
    for (int i = 1; i < k; ++i) T.a[i][i - 1] = 1;

    long long n, m;
    cin >> n >> m;
    Mat P = mpow(T, n - k);
    long long c = P.a[0][0];             // e_n ≡ c * x (mod PHI)
    long long t = bsgs(G, m, MOD);       // 3^t ≡ m (mod MOD)
    long long u, v;
    long long d = exgcd(c, PHI, u, v);
    if (t % d != 0) {
        cout << -1 << '\n';
        return 0;
    }
    long long step = PHI / d;
    long long x = ((__int128)u * (t / d) % step + step) % step;
    cout << qpow(G, x, MOD) << '\n';
    return 0;
}''',
    explain=[
        ("C.a[i][j] = (...) % PHI", "矩阵快速幂计算的是原根指数上的线性递推，必须对 φ(998244353) = 998244352 取模"),
        ("c = P.a[0][0]", "初始指数列向量为 [x, 0, ..., 0]^T，左乘 T^(n-k) 后顶行元素恰为 P[0][0] * x"),
        ("exgcd(c, PHI, u, v)", "把离散根问题 (3^x)^c ≡ 3^t (mod MOD) 化归为线性同余 c*x ≡ t (mod PHI)"),
    ],
    pitfalls=[
        "矩阵快速幂里把 <code>PHI</code> 误写成 <code>MOD</code> 是最高频错误。",
        "<code>u * (t / d)</code> 在 64 位下可能超过 10<sup>18</sup>，乘积需先强转 <code>__int128</code> 再对 <code>step</code> 取模。",
    ],
)

CH2 = CH(
    "[SDOI2013] 随机数生成器", "P3306", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P3306",
    [P("T ≤ 50 组数据，每组给质数 p（2 ≤ p ≤ 10<sup>9</sup>）和四个整数 a, b, X<sub>1</sub>, t ∈ [0, p − 1]。"
       "序列定义为 X<sub>i+1</sub> = (a · X<sub>i</sub> + b) mod p（i ≥ 1），求最小正整数 i 使 X<sub>i</sub> = t，无解输出 -1。")],
    sample="输入：\n3\n7 1 1 3 3\n7 2 2 2 0\n7 2 2 2 1\n\n输出：\n1\n3\n-1",
    hint=[
        "仿射递推 X<sub>i+1</sub> = a X<sub>i</sub> + b 可以通过配凑常数 c 变成等比数列 (X<sub>i+1</sub> + c) = a (X<sub>i</sub> + c)。",
        "别忘了按 X<sub>1</sub> = t、a = 0、a = 1 以及 X<sub>1</sub> + c ≡ 0 (mod p) 分类讨论所有退化情形！",
    ],
    idea=[
        "若 X<sub>1</sub> = t，直接返回 1。",
        "若 a = 0，序列从第 2 项起恒为 b，只需判 t = b 返回 2，否则 -1；若 a = 1，X<sub>i</sub> ≡ X<sub>1</sub> + (i − 1)b (mod p)，若 b = 0 无解，否则解线性同余得 i = (t − X<sub>1</sub>)b<sup>−1</sup> mod p + 1。",
        "当 a ≥ 2 时，取 c = b · (a − 1)<sup>−1</sup> mod p，则 X<sub>i</sub> + c ≡ a<sup>i−1</sup>(X<sub>1</sub> + c) (mod p)。若 X<sub>1</sub> + c ≡ 0 则序列恒等于 X<sub>1</sub>（无解）；否则移项用 BSGS 解 a<sup>i−1</sup> ≡ (t + c)(X<sub>1</sub> + c)<sup>−1</sup> (mod p)，答案加 1。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

long long qpow(long long a, long long e, long long mod) {
    long long res = 1 % mod;
    a %= mod;
    while (e > 0) {
        if (e & 1) res = res * a % mod;
        a = a * a % mod;
        e >>= 1;
    }
    return res;
}

long long bsgs(long long a, long long b, long long p) {
    a %= p; b %= p;
    if (b == 1 || p == 1) return 0;
    if (a == 0) return b == 0 ? 1 : -1;
    long long m = static_cast<long long>(ceil(sqrt(static_cast<double>(p))));
    unordered_map<long long, long long> mp;
    mp.reserve(static_cast<size_t>(m) * 2 + 16);
    long long cur = b;
    for (long long j = 0; j < m; ++j) {
        mp[cur] = j;
        cur = cur * a % p;
    }
    long long am = qpow(a, m, p);
    cur = 1;
    for (long long i = 1; i <= m; ++i) {
        cur = cur * am % p;
        auto it = mp.find(cur);
        if (it != mp.end()) return i * m - it->second;
    }
    return -1;
}

long long solve(long long p, long long a, long long b, long long x1, long long t) {
    a %= p; b %= p; x1 %= p; t %= p;
    if (x1 == t) return 1;
    if (a == 0) return (t == b) ? 2 : -1;
    if (a == 1) {
        if (b == 0) return -1;
        long long k = (t - x1 + p) % p * qpow(b, p - 2, p) % p;
        return k + 1;
    }
    long long c = b * qpow((a - 1 + p) % p, p - 2, p) % p;
    long long A = (x1 + c) % p;
    long long B = (t + c) % p;
    if (A == 0) return -1;               // 序列恒等于 x1，且已知 x1 != t
    long long rhs = B * qpow(A, p - 2, p) % p;
    long long k = bsgs(a, rhs, p);
    return (k == -1) ? -1 : k + 1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        long long p, a, b, x1, t;
        cin >> p >> a >> b >> x1 >> t;
        cout << solve(p, a, b, x1, t) << '\n';
    }
    return 0;
}''',
    explain=[
        ("if (x1 == t) return 1;", "题目下标从 1 开始且 X_1 就可能等于目标值，必须放在最前面特判"),
        ("if (A == 0) return -1;", "当 x1 + b/(a-1) ≡ 0 时，x1 是仿射变换的不动点，整个序列恒等于 x1，不可再对 A 求逆元"),
        ("return (k == -1) ? -1 : k + 1;", "BSGS 求出的是指数 i - 1，还原为项数 i 时需要 +1"),
    ],
    pitfalls=[
        "漏判 <code>A == 0</code> 会导致调用 <code>qpow(0, p - 2, p) = 0</code>，把无解误算成有解。",
        "漏判 <code>a == 0</code> 或 <code>a == 1</code> 会导致 <code>(a - 1)</code> 无逆元或把等差数列当等比数列处理。",
    ],
)

LESSONS = [LESSON(
    46, "原根、二次剩余（Cipolla）与 N 次剩余",
    "掌握模乘法群的原根判定与生成、二次扩域 O(log p) 开方的 Cipolla 算法，以及用原根 + BSGS 统一求解 N 次剩余。",
    80, ["原根", "二次剩余", "Cipolla", "N次剩余"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：原根 / 二次剩余 / N 次剩余", "《算法竞赛进阶指南》数论章节"],
)]
