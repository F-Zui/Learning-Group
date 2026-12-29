# -*- coding: utf-8 -*-
"""第 45 节 · BSGS 与扩展 BSGS（离散对数）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "前面几节我们已经能用快速幂在 O(log x) 时间内计算 a<sup>x</sup> mod p，"
    "也能用扩展欧几里得和 exCRT 求解线性同余方程。"
    "本节转向它的逆问题——<b>离散对数问题</b>：给定底数 a、目标 b 和模数 p，"
    "求最小非负整数 x 使得 a<sup>x</sup> ≡ b (mod p)。"
    "我们先讲底数与模数互质时的 <b>BSGS（大步小步算法）</b>，"
    "再讲不互质时如何不断提取公因子化归互质的 <b>扩展 BSGS（exBSGS）</b>。"
))
SEC.append(Q(
    "暴力枚举指数要扫 O(p) 次；把指数拆成 x = i·m − j（m = ⌈√p⌉），"
    "两边各走 √p 步并查哈希表，复杂度直接从 O(p) 压到 O(√p)。"
))

# ================================================================ 主题 1：BSGS（a ⊥ p）
SEC.append(INTRO(
    "BSGS（Baby-Step Giant-Step）：互质模数下的根号离散对数",
    what=[
        P("BSGS 专门求解同余方程 <b>a<sup>x</sup> ≡ b (mod p)</b> 的最小非负整数解 x，"
          "前提条件是 <b>gcd(a, p) = 1</b>（最常见的是 p 为质数且 p ∤ a）。"),
        P("本质上是折半搜索（Meet-in-the-Middle）：设步长 m = ⌈√p⌉，把待求指数改写为 "
          "x = i·m − j（1 ≤ i ≤ m，0 ≤ j &lt; m），原方程移项等价于 "
          "<b>(a<sup>m</sup>)<sup>i</sup> ≡ b · a<sup>j</sup> (mod p)</b>。"),
    ],
    can=[L([
        "求解任意互质条件下的最小非负离散对数，时间复杂度 <b>O(√p)</b>（使用哈希表）或 <b>O(√p log p)</b>（使用 <code>std::map</code>），空间复杂度 <b>O(√p)</b>；",
        "支持单次查询 p ≤ 10<sup>11</sup>（配合 <code>__int128</code> 防乘法溢出）或固定底数/模数的多组询问（调大块长 m 平衡预处理与查询）；",
        "<b>失效边界</b>：当 gcd(a, p) &gt; 1 时，a 在模 p 下没有乘法逆元，移项 a<sup>i·m−j</sup> ≡ b ⇔ a<sup>i·m</sup> ≡ b·a<sup>j</sup> 不再等价，必须改用 exBSGS。",
    ])],
    frame=[
        C(r'''long long bsgs(long long a, long long b, long long p) {
    a %= p; b %= p;
    if (b == 1 || p == 1) return 0;          // a^0 = 1 ≡ 1 (mod p)
    if (a == 0) return b == 0 ? 1 : -1;      // a ≡ 0 特判
    long long m = ceil(sqrt(p));
    unordered_map<long long, long long> mp;
    long long cur = b;
    for (long long j = 0; j < m; ++j) {      // Baby Step: 存 b * a^j，保留最大 j
        mp[cur] = j;
        cur = cur * a % p;
    }
    long long am = qpow(a, m, p);            // Giant Step 步长 a^m
    cur = 1;
    for (long long i = 1; i <= m; ++i) {     // Giant Step: 枚举 (a^m)^i
        cur = cur * am % p;
        auto it = mp.find(cur);
        if (it != mp.end()) return i * m - it->second;
    }
    return -1;
}''', "BSGS 最小核心骨架（a ⊥ p）"),
        T(["核心量 / 步骤", "数学含义与复杂度"], [
            ["块长 m = ⌈√p⌉", "使小步 j ∈ [0, m−1] 与大步 i ∈ [1, m] 的乘积覆盖 [1, m²] ⊇ [1, p]"],
            ["Baby Step（小步）", "枚举 j = 0..m−1，把 b·a<sup>j</sup> mod p → j 写入哈希表，O(√p)"],
            ["Giant Step（大步）", "枚举 i = 1..m，计算 a<sup>i·m</sup> mod p 并查表，首次命中即最小解，O(√p)"],
            ["重复键覆盖策略", "小步中若同一余数多次出现，用更大的 j 覆盖，确保 i·m − j 最小"],
        ]),
        DIAG("array",
             cap="BSGS 手算样例：解 3^x ≡ 13 (mod 17)，m = ⌈√17⌉ = 5，Baby Step 存 b·3^j mod 17",
             cells=["13", "5", "15", "11", "16"],
             idx=True, hl=[1], marks={1: "大步 i=1: 3^5≡5 命中!"},
             note="j=0..4 依次算出 13, 5, 15, 11, 16；大步 i=1 时 3^5 = 243 ≡ 5 (mod 17) 命中 j=1，得 x = 1×5 − 1 = 4（验算 3^4 = 81 ≡ 13）"),
    ],
    cover="覆盖：BSGS 定义 / 复杂度 / 骨架 / 样例表",
    think=[
        ("为什么要把指数写成 x = i·m − j，而不是更直观的 x = i·m + j？",
         "结论：写成 x = i·m − j 可以完全省去求逆元。理由：若写成 a<sup>i·m+j</sup> ≡ b，则移项需要算 b·a<sup>−j</sup>，每步或预处理都要多做一次求逆元；改成 a<sup>i·m−j</sup> ≡ b 后，两端同乘 a<sup>j</sup> 直接得 a<sup>i·m</sup> ≡ b·a<sup>j</sup>，只需做普通乘法。常见错路：写成 i·m − j 后把 i 从 0 开始枚举，会算出负数指数或漏判 x = 0。"),
    ],
))

SEC.append(DERIVE(
    "BSGS 的核心推导：为何只需枚举到 m = ⌈√p⌉ 且首次命中即最小解",
    [P("问题：指数 x 理论上可以是任意非负整数，凭什么只搜索 [0, m²] 就能断定无解？若多个 (i, j) 都命中哈希表，如何保证第一次命中就是最小非负解？")],
    [("① 欧拉定理截断搜索上界",
      [P("因为 gcd(a, p) = 1，由欧拉定理有 a<sup>φ(p)</sup> ≡ 1 (mod p)，因此幂序列 "
         "a<sup>0</sup>, a<sup>1</sup>, a<sup>2</sup>, … 模 p 必以 φ(p) 的某个约数为周期循环。"
         "既然 φ(p) &lt; p，任何有解的离散对数方程必在 [0, φ(p) − 1] ⊂ [0, p − 1] 内存在解。")],
      [P("验证：取 p = 17, a = 3，φ(17) = 16，3<sup>16</sup> ≡ 1 (mod 17)，故所有可能余数在 x ∈ [0, 15] 内已全部出现，m = ⌈√17⌉ = 5 时 m² = 25 ≥ 16 完整覆盖。")]),
     ("② 覆盖完整性与最小性保证",
      [P("先特判 x = 0（即 b ≡ 1 (mod p)）。对任意 x ∈ [1, m²]，令 i = ⌈x / m⌉ ∈ [1, m]，"
         "j = i·m − x ∈ [0, m − 1]，则每个 x 都有唯一对应的 (i, j)。"),
       P("大步按 i = 1, 2, …, m 从小到大枚举：当 i 较小时，i·m − j 落在 [(i−1)m + 1, i·m] 区间内，"
         "严格小于后续任意更大的 i' 对应的区间 [(i'−1)m + 1, i'·m]。同一 i 下，要使 i·m − j 最小，只需让 j 尽可能大，"
         "因此小步循环从 j = 0 到 m − 1 直接赋值 <code>mp[cur] = j</code> 覆盖旧值即可。")],
      [P("验证：若 j<sub>1</sub> &lt; j<sub>2</sub> 得到相同余数 b·a<sup>j<sub>1</sub></sup> ≡ b·a<sup>j<sub>2</sub></sup> (mod p)，"
         "用 j<sub>2</sub> 覆盖后，i·m − j<sub>2</sub> &lt; i·m − j<sub>1</sub>，且因为 j<sub>2</sub> ≤ m − 1，仍有 i·m − j<sub>2</sub> ≥ 1，不会越界成负数。")])],
    [P("结论：当 gcd(a, p) = 1 时，取 m = ⌈√p⌉，小步存最大 j、大步从小到大枚举 i ∈ [1, m]，"
       "首次命中即返回全局最小非负整数解，若 i 遍历完仍未命中则方程无解；总时间 O(√p)。")],
    cover="覆盖：欧拉周期截断 / 唯一覆盖与最小性证明",
    think=[
        ("如果小步写成 if (!mp.count(cur)) mp[cur] = j（保留最小 j 而不是最大 j），一定会错吗？",
         "结论：在最小解非唯一或周期小于 m 时会 WA。理由：假设底数 a 的阶 d &lt; m，例如 4<sup>x</sup> ≡ 1 (mod 7)，阶为 3，m = 3，小步 j = 0, 1, 2 还好，但若 p = 13, a = 3（阶为 3）, m = 4，小步 j = 0 与 j = 3 余数相同，保留 j = 0 会把 i = 1 算出的解写成 4 − 0 = 4，错过真最小解 4 − 3 = 1。常见错路：误以为每个余数在小步里只出现一次，忽略了底数阶小于 √p 的情况。"),
    ],
))

SEC.append(WALK(
    "BSGS 落地：质数模数下的标准离散对数",
    [P('例题 · [TJOI2007] 可爱的质数 / 【模板】BSGS · '
       '<a href="https://www.luogu.com.cn/problem/P3846" target="_blank" rel="noopener">洛谷 P3846</a> '
       '<span class="badge diff">提高+/省选-</span> —— '
       '给定质数 p（2 ≤ p &lt; 2<sup>31</sup>）、底数 b 与目标 n（2 ≤ b, n &lt; p），'
       '求最小非负整数 l 满足 b<sup>l</sup> ≡ n (mod p)，无解输出 <code>no solution</code>。')],
    [("① 读清参数顺序并完成 Baby Step 建表",
      [C(r'''long long p, b, n;
cin >> p >> b >> n;              // 注意本题输入顺序是 p, b, n！
b %= p; n %= p;
if (n == 1) { cout << 0 << '\n'; return 0; }
long long m = ceil(sqrt((double)p));
unordered_map<long long, long long> mp;
mp.reserve(m * 2);
long long cur = n;
for (long long j = 0; j < m; ++j) {
    mp[cur] = j;                 // 用较大 j 覆盖，确保 i * m - j 最小
    cur = cur * b % p;
}''', "步骤 1：建小步哈希表")],
      [P("本题 p &lt; 2<sup>31</sup>，两个模数内整数相乘最高达 4.6×10<sup>18</sup>，用 <code>long long</code> 刚好不溢出；"
         "<code>mp.reserve(m * 2)</code> 能大幅减少哈希表 rehash 开销。")]),
     ("② 大步枚举并返回首个命中",
      [C(r'''long long bm = qpow(b, m, p);
cur = 1;
for (long long i = 1; i <= m; ++i) {
    cur = cur * bm % p;
    auto it = mp.find(cur);
    if (it != mp.end()) {
        cout << i * m - it->second << '\n';
        return 0;
    }
}
cout << "no solution\n";''', "步骤 2：大步查表")],
      [P("注意 <code>i</code> 从 1 开始枚举，且先乘 <code>bm</code> 再查表，确保检查的是 b<sup>m</sup>, b<sup>2m</sup>, …, b<sup>m²</sup>。")]),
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

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long p, b, n;
    if (cin >> p >> b >> n) {
        long long ans = bsgs(b, n, p);
        if (ans == -1) cout << "no solution\n";
        else cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P3846）")],
      [P("p &lt; 2<sup>31</sup> 时 m ≤ 46341，小步与大步合计不到 10<sup>5</sup> 次取模，运行时间在 20 ms 以内。")])],
    [P("竞赛用法：见到质数模数下的指数方程 a<sup>x</sup> ≡ b (mod p) 直接套 BSGS；"
       "若底数和模数固定、询问 T 组不同的 b，可把块长调为 m = ⌈√(p / T)⌉ 或预处理大步表把单次查询压到 O(√(p/T))。")],
    cover="覆盖：洛谷 P3846 / 标准 BSGS 模板",
    tags=["模型：质数模离散对数", "O(√p)", "坑：输入顺序 p b n"],
    think=[
        ("在 P3846 中若把 n = 1 的特判删掉，直接跑完 BSGS 会得到什么结果？",
         "结论：会返回底数 b 的阶 ord<sub>p</sub>(b)（通常为 p − 1 或其约数）而不是 0，直接 WA。理由：大步从 i = 1 开始，j &lt; m，所以 i·m − j ≥ 1，绝对不可能返回 0；而 b<sup>0</sup> = 1 ≡ 1 (mod p) 是合法的非负整数解。常见错路：只在题目问「正整数解」和「非负整数解」之间混用模板，忘记按题意决定是否特判 b ≡ 1 返回 0。"),
    ],
))

# ================================================================ 主题 2：扩展 BSGS（exBSGS）
SEC.append(INTRO(
    "扩展 BSGS（exBSGS）：任意模数（a 与 p 不必互质）的离散对数",
    what=[
        P("当 <b>gcd(a, p) &gt; 1</b> 时，不能直接做 BSGS。exBSGS 通过反复把方程两边与模数同时除以公因子 "
          "d = gcd(a, p)，把方程化归为带系数且互质的形式 <b>k · a<sup>x − cnt</sup> ≡ b' (mod p')</b>（此时 gcd(a, p') = 1），再交给 BSGS 求解。"),
    ],
    can=[L([
        "求解任意正整数模数 p 下的 a<sup>x</sup> ≡ b (mod p) 最小非负解，时间复杂度仍为 <b>O(√p)</b>（消因子轮数不超过 log<sub>2</sub> p）；",
        "自动处理 a = 0、b = 1、p = 1、解很小（x ≤ log<sub>2</sub> p）以及无解等全部退化情况。",
    ])],
    frame=[
        C(r'''long long exbsgs(long long a, long long b, long long p) {
    a %= p; b %= p;
    if (b == 1 || p == 1) return 0;
    long long k = 1, cnt = 0, d;
    while ((d = std::gcd(a, p)) > 1) {
        if (b % d != 0) return -1;       // d | a 且 d | p，故 d 必须整除 b
        b /= d; p /= d; ++cnt;
        k = k * (a / d) % p;             // 累积化简后的系数 k
        if (k == b) return cnt;          // 特判小解 x = cnt
    }
    // 此时 gcd(a, p) = 1，解 k * a^y ≡ b (mod p)，令 y = i*m - j
    ...
}''', "exBSGS 核心化归框架"),
        DIAG("compare", cap="BSGS 与 exBSGS 适用条件与处理方式对比",
             left=("BSGS（a ⊥ p）", [
                 "要求 gcd(a, p) = 1",
                 "直接令 a^(i·m) ≡ b·a^j (mod p)",
                 "无需消因子，代码更短",
             ]),
             right=("exBSGS（任意 a, p）", [
                 "允许 gcd(a, p) > 1，模数可为任意合数",
                 "循环提公因子 d = gcd(a, p)，累积系数 k",
                 "边消因子边判 k == b，化互质后带系数 BSGS",
             ])),
    ],
    cover="覆盖：exBSGS 原理 / 框架 / 与 BSGS 对比",
))

SEC.append(DERIVE(
    "exBSGS 核心推导：消因子等价性与小解截断",
    [P("问题：当 gcd(a, p) = d &gt; 1 时，为什么 BSGS 会失效？反复提取公因子后，带系数的方程 k·a<sup>y</sup> ≡ b' (mod p') 为什么能直接融入大步循环？")],
    [("① 为什么 BSGS 失效与单步消因子",
      [P("若 gcd(a, p) = d &gt; 1，则 a<sup>i·m</sup> ≡ b·a<sup>j</sup> (mod p) 两边不能同除以 a<sup>j</sup>，"
         "可能出现伪解（例如 2<sup>x</sup> ≡ 0 (mod 4) 若强行 BSGS 会把 2<sup>2</sup> ≡ 0·2<sup>0</sup> 误判，或把无解方程凑出伪等式）。"),
       P("当 x ≥ 1 时，把一个 a 拆出来写成 a · a<sup>x−1</sup> ≡ b (mod p)。"
         "因为 d = gcd(a, p) 同时整除左端和模数 p，所以若 d ∤ b 则方程在 x ≥ 1 时必无解；"
         "若 d | b，方程两边与模数同除以 d 等价化为：<b>(a / d) · a<sup>x−1</sup> ≡ b / d (mod p / d)</b>。")],
      [P("验证：解 6<sup>x</sup> ≡ 4 (mod 20)。d = gcd(6, 20) = 2，2 | 4，化为 3 · 6<sup>x−1</sup> ≡ 2 (mod 10)。"
         "再取 d = gcd(6, 10) = 2，2 | 2，化为 (3·3) · 6<sup>x−2</sup> ≡ 1 (mod 5)，即 4 · 6<sup>x−2</sup> ≡ 1 (mod 5)。")]),
     ("② 终止条件、系数互质性与小解检验",
      [P("每次消因子模数 p 至少缩小一半，因此至多循环 ⌊log<sub>2</sub> p⌋ 次必有 gcd(a, p') = 1。"
         "记累积系数 k = ∏(a / d<sub>t</sub>) mod p'，因为每个因子 a / d<sub>t</sub> 都整除 a 且最终 gcd(a, p') = 1，"
         "所以必有 <b>gcd(k, p') = 1</b>，说明带系数方程 k·a<sup>y</sup> ≡ b' (mod p') 与 a<sup>y</sup> ≡ b'·k<sup>−1</sup> 完全等价！"),
       P("更巧妙的是不必给 k 求逆元：直接把大步初值 <code>cur</code> 从 1 改成 <code>k</code>，大步枚举 k·a<sup>i·m</sup> 去匹配小步表 b'·a<sup>j</sup> 即可。"
         "唯一需要注意的是：消因子假设了 x ≥ cnt，若真实最小解恰好等于某个中间步的 cnt（即 y = 0），则对应 k ≡ b' (mod p')，因此在每次消因子后必须立即判断 <code>if (k == b) return cnt;</code>。")],
      [P("验证：续上例 4 · 6<sup>y</sup> ≡ 1 (mod 5)，此时 a = 6 ≡ 1 (mod 5)，无论 y 取何值 4·1<sup>y</sup> ≡ 4 ≢ 1，故无解；"
         "若原题为 6<sup>x</sup> ≡ 16 (mod 20)，第一步化为 3·6<sup>x−1</sup> ≡ 8 (mod 10)，第二步化为 4·6<sup>x−2</sup> ≡ 4 (mod 5)，"
         "此时 k = 4 == b，立刻返回 cnt = 2（验算 6² = 36 ≡ 16 (mod 20)）。")])],
    [P("结论：exBSGS 用至多 O(log p) 轮提取公因子把任意模数化归为互质带系数 BSGS，大步初值设为 k 即可零逆元收口，总复杂度 O(√p)。")],
    cover="覆盖：消因子等价性 / 系数互质 / k==b 小解检验",
))

SEC.append(WALK(
    "exBSGS 落地：任意模数离散对数模板",
    [P('例题 · 【模板】扩展 BSGS / exBSGS · '
       '<a href="https://www.luogu.com.cn/problem/P4195" target="_blank" rel="noopener">洛谷 P4195</a> '
       '<span class="badge diff">省选/NOI-</span> —— '
       '多组测试数据，每行给出 a, p, b（1 ≤ a, p, b ≤ 10<sup>9</sup>，以 <code>0 0 0</code> 结束），'
       '求最小非负整数 x 满足 a<sup>x</sup> ≡ b (mod p)，无解输出 <code>No Solution</code>。')],
    [("① 消因子循环与小解特判",
      [C(r'''a %= p; b %= p;
if (b == 1 || p == 1) return 0;
long long k = 1, cnt = 0, d;
while ((d = std::gcd(a, p)) > 1) {
    if (b % d != 0) return -1;
    b /= d; p /= d; ++cnt;
    k = k * (a / d) % p;
    if (k == b) return cnt;          // 命中 x = cnt 的小解，必须立即返回
}''', "步骤 1：反复消因子"),
       DIAG("flow", cap="exBSGS 完整执行流程", items=[
           "a %= p; b %= p；若 b == 1 或 p == 1 直接返回 0",
           {"c": "d = std::gcd(a, p);", "t": "求底数与当前模数的公因子"},
           {"q": "d > 1 ?", "yes": "若 d∤b 返回 -1；否则 b/=d, p/=d, k=k*(a/d)%p, ++cnt；若 k==b 返回 cnt 并继续循环",
            "no": "进入带系数 BSGS（gcd(a, p) = 1）"},
           {"c": "mp[b * a^j % p] = j; cur = k;", "t": "小步建表，大步从 cur = k 起跳"},
           "首次命中返回 i * m - j + cnt，否则返回 -1",
       ])],
      [P("注意必须在 <code>p /= d</code> 之后再对 <code>k</code> 取模 <code>% p</code>，因为新方程的模数已经变成 <code>p / d</code>；"
         "当 a ≡ 0 (mod p) 且 b &gt; 1 时，d = p，<code>b % p != 0</code> 会自动返回 -1。")]),
     ("② 带系数 BSGS（无需逆元）",
      [C(r'''long long m = static_cast<long long>(ceil(sqrt(static_cast<double>(p))));
unordered_map<long long, long long> mp;
mp.reserve(static_cast<size_t>(m) * 2 + 16);
long long cur = b;
for (long long j = 0; j < m; ++j) {
    mp[cur] = j;
    cur = cur * a % p;
}
long long am = qpow(a, m, p);
cur = k;                             // 关键：大步初值设为累积系数 k
for (long long i = 1; i <= m; ++i) {
    cur = cur * am % p;
    auto it = mp.find(cur);
    if (it != mp.end()) return i * m - it->second + cnt;
}
return -1;''', "步骤 2：带系数大步小步")],
      [P("返回答案别忘了加上前面剥离的指数偏移 <code>+ cnt</code>。")]),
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

long long exbsgs(long long a, long long b, long long p) {
    a %= p; b %= p;
    if (b == 1 || p == 1) return 0;
    long long k = 1, cnt = 0, d;
    while ((d = std::gcd(a, p)) > 1) {
        if (b % d != 0) return -1;
        b /= d;
        p /= d;
        ++cnt;
        k = k * (a / d) % p;
        if (k == b) return cnt;
    }
    long long m = static_cast<long long>(ceil(sqrt(static_cast<double>(p))));
    unordered_map<long long, long long> mp;
    mp.reserve(static_cast<size_t>(m) * 2 + 16);
    long long cur = b;
    for (long long j = 0; j < m; ++j) {
        mp[cur] = j;
        cur = cur * a % p;
    }
    long long am = qpow(a, m, p);
    cur = k;
    for (long long i = 1; i <= m; ++i) {
        cur = cur * am % p;
        auto it = mp.find(cur);
        if (it != mp.end()) return i * m - it->second + cnt;
    }
    return -1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long a, p, b;
    while (cin >> a >> p >> b && (a || p || b)) {
        long long ans = exbsgs(a, b, p);
        if (ans == -1) cout << "No Solution\n";
        else cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P4195）")],
      [P("注意本题读入顺序是 <code>a p b</code>，无解字符串首字母大写为 <code>No Solution</code>；多组数据每次局部建表避免残留旧数据。")])],
    [P("竞赛用法：只要题目没保证模数是质数或没保证 gcd(a, p) = 1，一律直接上 exBSGS；"
       "单组 O(√p)，多组若 p ≤ 10<sup>9</sup> 且数据卡常，可把手写开放寻址哈希表替换 <code>unordered_map</code> 提速 3~5 倍。")],
    cover="覆盖：洛谷 P4195 / exBSGS 完整模板",
    tags=["模型：任意模离散对数", "O(√p)", "坑：k==b 小解 / 输入顺序"],
    think=[
        ("在 exBSGS 的消因子循环中，如果忘了写 if (k == b) return cnt; 会发生什么？",
         "结论：当最小解 x 落在 [1, cnt] 之间时会漏解甚至输出更大的周期解导致 WA。理由：进入后面 BSGS 时求解的是 k·a<sup>y</sup> ≡ b (mod p') 的正整数解 y ≥ 1，默认最终答案 x = y + cnt &gt; cnt；如果最小解恰好是 x = cnt（即 y = 0），BSGS 会跳过 y = 0 而返回下一个周期解 cnt + ord<sub>p'</sub>(a)，或者若此时 b 已被除成 0 还会直接返回无解。常见错路：只在函数开头判了 b == 1，以为 x = 0 是唯一需要特判的小解。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（读错输入顺序与输出大小写）：</b>P3846 是 <code>p b n</code> + <code>no solution</code>，P4195 是 <code>a p b</code> + <code>No Solution</code>，P2485 无解是 <code>Orz, I cannot find x!</code>，读题务必逐字符核对。",
    "<b>错 2（乘法溢出）：</b>当 p &gt; 3×10<sup>9</sup>（如 10<sup>11</sup>）时，<code>cur * a % p</code> 会爆 64 位有符号整数，必须强转 <code>(__int128)cur * a % p</code>。",
    "<b>错 3（遗漏 0/1 边界）：</b>不先特判 <code>b == 1 || p == 1</code> 会错过 x = 0；exBSGS 消因子时不判 <code>if (k == b) return cnt;</code> 会错过小解 x = cnt。",
    "<b>错 4（unordered_map 被卡哈希碰撞）：</b>在 Codeforces 或毒瘤多测题中，<code>unordered_map</code> 遇到针对性模数会退化到 O(p) TLE，必要时加自定义 splitmix64 哈希或换手写哈希表。",
]))

SEC.append(REPRO(
    "不看页面，独立默写 <code>bsgs</code> 与 <code>exbsgs</code>，并用 1 ≤ a, b, p ≤ 200 的全量暴力枚举程序对拍 5000 组随机数据（刻意包含 p = 1、b = 1、a = 0、b = 0、gcd(a, p) &gt; 1）。",
    "把 exBSGS 中的 <code>if (k == b) return cnt;</code> 注释掉，运行对拍，观察程序找到的最小反例并手算验证原因。",
))

M = MATH("数学补给：分块平衡与多组询问的复杂度优化", [
    P("设需要求解 T 组同底数同模数（相同 a, p、不同 b）的离散对数方程。如果把块长设为 m，"
      "预处理大步表（存 a<sup>i·m</sup>）耗时 O(p / m)，每次查询枚举小步耗时 O(m)，总时间复杂度为 "
      "<b>O(p / m + T · m)</b>。由均值不等式，取 <b>m = ⌈√(p / T)⌉</b> 时总复杂度达到最优 <b>O(√(T · p))</b>，"
      "比每组单独做 O(T√p) 快了 √T 倍。"),
    P("空间估算：当 p = 10<sup>9</sup> 时 m ≈ 31623，<code>unordered_map&lt;long long, long long&gt;</code> 每个节点约占 32~40 字节，"
      "总内存约 1.5 MB；当 p = 10<sup>11</sup> 时 m ≈ 3.16×10<sup>5</sup>，约占 15 MB，远低于常规 256 MB 限制。"),
])

CHECK = [
    "能不看代码讲清 BSGS 为何写 x = i·m − j、为何小步用较大 j 覆盖、为何大步从 i = 1 开始。",
    "能独立推导出 exBSGS 的消因子步，并说清为何不需要给累积系数 k 求逆元。",
    "能熟练处理 b = 1、p = 1、a = 0、大模数 __int128 以及多组询问调块长 m 等竞赛实战细节。",
]

CH1 = CH(
    "[CQOI2018] 破解 D-H 协议", "P4454", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P4454",
    [P("给定质数 P（2 ≤ P ≤ 2<sup>31</sup> − 1）及其原根 g，接下来有 n（n ≤ 20）组询问，"
       "每组给出公钥 A = g<sup>a</sup> mod P 与 B = g<sup>b</sup> mod P，求共享密钥 K = g<sup>ab</sup> mod P。")],
    sample="输入：\n3 31\n2\n27 16\n21 3\n\n输出：\n4\n9",
    hint=[
        "不需要同时求出 a 和 b，只要算出其中一个指数（比如 a），再算什么幂次就能得到 g<sup>ab</sup> mod P？",
        "g 是质数 P 的原根，保证 gcd(g, P) = 1 且 g<sup>a</sup> ≡ A (mod P) 一定有解。",
    ],
    idea=[
        "用 BSGS 对每组询问解方程 g<sup>a</sup> ≡ A (mod P)，在 O(√P) 时间内求出私钥 a。",
        "求得 a 后，直接用快速幂计算 K = B<sup>a</sup> mod P = (g<sup>b</sup>)<sup>a</sup> mod P = g<sup>ab</sup> mod P。",
        "由于 n ≤ 20 且 P &lt; 2<sup>31</sup>，单次 BSGS 约 4.6×10<sup>4</sup> 次运算，20 组询问总计约 10<sup>6</sup> 次运算，轻松通过（也可预处理小步/大步表进一步提速）。",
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

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long g, P;
    int n;
    if (!(cin >> g >> P >> n)) return 0;

    // 固定 g, P，预处理大步步长与小步基表（也可每次查表，这里反向存大步 g^(i*m) 只需建一次表！）
    long long m = static_cast<long long>(ceil(sqrt(static_cast<double>(P) / max(1, n))));
    if (m < 1) m = 1;
    long long step = (P + m - 1) / m; // 大步个数约 √(nP)
    unordered_map<long long, long long> mp;
    mp.reserve(static_cast<size_t>(step) * 2 + 16);
    long long gm = qpow(g, m, P), cur = 1;
    for (long long i = 1; i <= step; ++i) {
        cur = cur * gm % P;
        if (!mp.count(cur)) mp[cur] = i; // 相同余数保留最小 i
    }

    while (n--) {
        long long A, B;
        cin >> A >> B;
        A %= P; B %= P;
        long long a = -1;
        if (A == 1) {
            a = 0;
        } else {
            long long rhs = A;
            for (long long j = 0; j < m; ++j) {
                auto it = mp.find(rhs);
                if (it != mp.end()) {
                    long long cand = it->second * m - j;
                    if (a == -1 || cand < a) a = cand;
                }
                rhs = rhs * g % P;
            }
        }
        cout << qpow(B, a, P) << '\n';
    }
    return 0;
}''',
    explain=[
        ("m = ceil(sqrt(P / n))", "按多组询问平衡复杂度：一次性建大步哈希表 O(P/m)，每组查询只跑 m 次小步，总复杂度 O(√(nP))"),
        ("if (!mp.count(cur)) mp[cur] = i", "大步表里若余数重复保留最小的 i，查询时扫完 j = 0..m-1 取最小合法 cand"),
        ("qpow(B, a, P)", "利用 B^a ≡ (g^b)^a = g^(ab) (mod P) 直接得到共享密钥"),
    ],
    pitfalls=[
        "把大步表放进哈希表后，查询时不能找到第一个 j 就直接 break，因为更靠后的 j 对应的 i*m - j 可能更小（但对本题由于只需任意满足 g^a ≡ A 的 a 就能算出同一个 B^a，其实取任意合法 a 也对）。",
        "注意输入第一行是 <code>g P</code>，先原根后质数，不要和 P3846 搞反。",
    ],
)

CH2 = CH(
    "[SDOI2011] 计算器", "P2485", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P2485",
    [P("给定 T（T ≤ 10）组询问与操作编号 K ∈ {1, 2, 3}，每组给出三个正整数 y, z, p（p 为质数且 y, z, p ≤ 10<sup>9</sup>）："
       "K = 1 求 y<sup>z</sup> mod p；K = 2 求最小非负整数 x 满足 x·y ≡ z (mod p)；"
       "K = 3 求最小非负整数 x 满足 y<sup>x</sup> ≡ z (mod p)。无解输出 <code>Orz, I cannot find x!</code>。")],
    sample="输入：\n3 3\n2 1 3\n2 2 3\n2 3 3\n\n输出：\n0\n1\nOrz, I cannot find x!",
    hint=[
        "三种操作分别对应：快速幂、费马小定理/exgcd、BSGS；难点全在 y 是 p 的倍数时的特判。",
        "当 y ≡ 0 (mod p) 时，分别核对 K = 2（0·x ≡ z）和 K = 3（0<sup>x</sup> ≡ z）在 z ≡ 0 与 z ≢ 0 时的结果。",
    ],
    idea=[
        "K = 1：直接快速幂 <code>qpow(y, z, p)</code>。",
        "K = 2：记 y' = y mod p，z' = z mod p。若 y' = 0，则当 z' = 0 时最小非负解为 0，否则无解；若 y' ≠ 0，由费马小定理 x = z' · y'<sup>p−2</sup> mod p。",
        "K = 3：记 y' = y mod p，z' = z mod p。先判 z' = 1 返回 0；再判 y' = 0 时若 z' = 0 返回 1，否则无解；其余情况 gcd(y', p) = 1，直接调用 BSGS。",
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

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T, K;
    if (!(cin >> T >> K)) return 0;
    while (T--) {
        long long y, z, p;
        cin >> y >> z >> p;
        if (K == 1) {
            cout << qpow(y, z, p) << '\n';
        } else if (K == 2) {
            y %= p; z %= p;
            if (y == 0) {
                if (z == 0) cout << 0 << '\n';
                else cout << "Orz, I cannot find x!\n";
            } else {
                cout << z * qpow(y, p - 2, p) % p << '\n';
            }
        } else {
            long long ans = bsgs(y, z, p);
            if (ans == -1) cout << "Orz, I cannot find x!\n";
            else cout << ans << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("if (y == 0) ...", "K = 2 时费马小定理要求 p ∤ y，若 y ≡ 0 (mod p) 必须单独判 z ≡ 0 是否成立"),
        ("if (a == 0) return b == 0 ? 1 : -1;", "K = 3 时若 y ≡ 0 (mod p) 且 z ≢ 1，只有 z ≡ 0 时取 x = 1 成立（注意 y ≥ 1 因而 y^0 = 1 ≡ 1 已在上一行处理）"),
    ],
    pitfalls=[
        "无解输出字符串 <code>Orz, I cannot find x!</code> 逗号后有一个空格，且感叹号为英文半角。",
        "K = 2 时如果直接调用 <code>z * qpow(y, p - 2, p) % p</code> 而不判 <code>y % p == 0</code>，会把无解误输出为 0。",
    ],
)

LESSONS = [LESSON(
    45, "BSGS 与扩展 BSGS（离散对数）",
    "用折半查表把离散对数从 O(p) 压到 O(√p)，并用提取公因子把 BSGS 推广到任意合数模数。",
    75, ["BSGS", "exBSGS", "离散对数"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：BSGS", "《算法竞赛进阶指南》数论章节"],
)]
