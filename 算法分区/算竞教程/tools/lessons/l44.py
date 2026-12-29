# -*- coding: utf-8 -*-
"""第 44 节 · 中国剩余定理（CRT）与扩展中国剩余定理（exCRT）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("求解一元线性同余方程组 <code>x ≡ r_i (mod m_i)</code> 是数论与多项式（如任意模数 NTT、exLucas）的基石。本节先讲解模数两两互质时的<b>中国剩余定理（CRT）</b>显式构造法，再过渡到模数任意、可判无解的<b>扩展中国剩余定理（exCRT）</b>两两合并法，并重点解决 10¹⁸ 级模数下的防溢出（<code>__int128</code>）与带系数同余方程组的归约。"))
SEC.append(Q("CRT 靠「各管一维」的基向量叠加一步构造出通解；exCRT 则把方程组两两合并成单条同余式，用 exgcd 兼具处理不互质模数与判无解的能力。"))

# ================================================================ 主题 1：中国剩余定理（CRT）
SEC.append(INTRO(
    "中国剩余定理（CRT）：模数两两互质时的显式构造",
    what=[P("给定 n 个线性同余方程 <code>x ≡ r_i (mod m_i)</code>（1 ≤ i ≤ n），若模数 <code>m_1, m_2, …, m_n</code> <b>两两互质</b>，则方程组在模 <code>M = ∏ m_i</code> 意义下存在<b>唯一解</b>。记 <code>M_i = M / m_i</code>，求 <code>M_i</code> 在模 <code>m_i</code> 下的逆元 <code>t_i</code>（满足 <code>M_i · t_i ≡ 1 (mod m_i)</code>），则最小非负整数解为 <code>x = (∑ r_i · M_i · t_i) mod M</code>。")],
    can=[L(["O(n log M) 一次性显式构造出同余方程组在模 M 下的唯一解；",
            "反过来常用于「大模数拆解」：把模合数 <code>M = ∏ p_i^{k_i}</code> 的计算拆成多个两两互质的小模数分别求解，最后用 CRT 合并（例如 exLucas 与多模数 NTT）；",
            "适用前提极其严格：任意两个模数必须 <code>gcd(m_i, m_j) = 1</code>，否则 <code>M_i</code> 与 <code>m_i</code> 不互质、逆元 <code>t_i</code> 不存在。"])],
    frame=[C(r'''// 已知 m[1..n] 两两互质，M = prod(m[i]) <= 1e18
long long CRT(int n, long long r[], long long m[]) {
    long long M = 1, ans = 0;
    for (int i = 1; i <= n; ++i) M *= m[i];
    for (int i = 1; i <= n; ++i) {
        long long Mi = M / m[i], x, y;
        exgcd(Mi, m[i], x, y);           // 求 Mi 模 m[i] 的逆元 x
        x = (x % m[i] + m[i]) % m[i];
        long long ri = (r[i] % m[i] + m[i]) % m[i];
        ans = (ans + (__int128)ri * Mi % M * x) % M;
    }
    return ans;
}''', "CRT 显式构造核心骨架"),
           T(["记号", "含义与关键性质"], [
               ["<code>M = ∏ m_i</code>", "所有模数的乘积，也是解的最小正周期"],
               ["<code>M_i = M / m_i</code>", "除第 i 个外的其余模数之积，满足对任意 j ≠ i 有 <code>m_j | M_i</code>"],
               ["<code>t_i = M_i^{-1} mod m_i</code>", "用 <code>exgcd(M_i, m_i)</code> 求出，因为 <code>gcd(M_i, m_i) = 1</code> 必存在"],
               ["基项 <code>c_i = M_i · t_i</code>", "满足 <code>c_i ≡ 1 (mod m_i)</code> 且对一切 j ≠ i 有 <code>c_i ≡ 0 (mod m_j)</code>"],
           ])],
    cover="覆盖：CRT 定义 / 基项构造 / 核心骨架",
    think=[
        ("CRT 求逆元 <code>t_i</code> 时为什么必须用 <code>exgcd</code> 而不是费马小定理 <code>qpow(M_i, m_i - 2, m_i)</code>？",
         "结论：CRT 只要求模数 <code>m_i</code> 两两互质，并不要求每个 <code>m_i</code> 都是质数！理由：例如 <code>m_1 = 4, m_2 = 9</code> 互质但都不是质数，此时 <code>M_i^{m_i - 2} mod m_i</code> 根本不是逆元（因为欧拉函数 <code>φ(m_i) ≠ m_i - 1</code>），必须用 <code>exgcd(M_i, m_i, x, y)</code> 求解。常见错路：把「两两互质」误记成「全是质数」而误用费马小定理。"),
    ],
))

SEC.append(DERIVE(
    "CRT 正确性与唯一性证明：基项正交叠加",
    [P("问题：为什么把 n 个乘积 <code>r_i · M_i · t_i</code> 直接加起来再模 M，就能同时满足全部 n 条同余式，且在 [0, M) 内恰有唯一解？")],
    [("① 存在性：第 i 项只影响第 i 条方程",
      [P("对任意固定下标 k，考察和式 <code>x = ∑_{i=1}^n r_i · M_i · t_i</code> 对 <code>m_k</code> 取模：当 <code>i ≠ k</code> 时，<code>M_i</code> 包含因子 <code>m_k</code>，故 <code>r_i · M_i · t_i ≡ 0 (mod m_k)</code>；当 <code>i = k</code> 时，<code>M_k · t_k ≡ 1 (mod m_k)</code>，故仅剩 <code>r_k · 1 = r_k</code>。因此 <code>x ≡ r_k (mod m_k)</code> 对所有 k 同时成立。")],
      [P("验证：方程组 <code>x ≡ 1 (mod 3), x ≡ 1 (mod 5), x ≡ 2 (mod 7)</code>，M = 105，三组基项依次为 <code>35×2=70</code>、<code>21×1=21</code>、<code>15×1=15</code>；叠加得 <code>1×70 + 1×21 + 2×15 = 121 ≡ 16 (mod 105)</code>。")]),
     ("② 唯一性：任意两解之差被 M 整除",
      [P("若 x_1, x_2 都是方程组的解，则对每个 i 均有 <code>m_i | (x_1 - x_2)</code>。因为 <code>m_1, …, m_n</code> 两两互质，它们的最小公倍数等于乘积 M，所以 <code>M | (x_1 - x_2)</code>，即 <code>x_1 ≡ x_2 (mod M)</code>。")],
      [P("验证：在 [0, 105) 范围内除 16 外不存在第二个解，所有整数解为 <code>16 + 105k</code>。")])],
    [P("结论：当模数两两互质时，同余方程组在模 M 下存在唯一解 <code>(∑ r_i · M_i · t_i) mod M</code>。")],
    cover="覆盖：CRT 存在性与唯一性证明",
))

SEC.append(WALK(
    "CRT 落地：曹冲养猪（两两互质模数同余方程组）",
    [P('例题 · 【模板】中国剩余定理（CRT）/ 曹冲养猪 · <a href="https://www.luogu.com.cn/problem/P1495" target="_blank" rel="noopener">洛谷 P1495</a> <span class="badge diff">提高+</span> —— 给定 n（n ≤ 10）组两两互质的模数 a_i 与余数 b_i（∏a_i ≤ 10¹⁸），求满足 <code>x ≡ b_i (mod a_i)</code> 的最小非负整数解。')],
    [("① 用 <code>__int128</code> 防 <code>b_i · M_i · t_i</code> 乘积溢出",
      [C(r'''long long M = 1, ans = 0;
for (int i = 1; i <= n; ++i) M *= a[i];
for (int i = 1; i <= n; ++i) {
    long long Mi = M / a[i], x, y;
    exgcd(Mi, a[i], x, y);
    x = (x % a[i] + a[i]) % a[i];
    ans = (long long)((ans + (__int128)b[i] * Mi % M * x) % M);
}''', "防溢出的 CRT 累加")],
      [P("当 M 接近 10¹⁸ 时，<code>M_i · x</code> 与 <code>b_i · M_i</code> 均可高达 10²⁴，远超 <code>long long</code>（9.22×10¹⁸），必须强转 <code>__int128</code>（或使用龟速乘）后再对 M 取模。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (!b) { x = 1; y = 0; return a; }
    long long d = exgcd(b, a % b, y, x);
    y -= (a / b) * x;
    return d;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<long long> a(n), b(n);
    long long M = 1;
    for (int i = 0; i < n; ++i) {
        cin >> a[i] >> b[i];
        M *= a[i];
    }
    long long ans = 0;
    for (int i = 0; i < n; ++i) {
        long long Mi = M / a[i], x, y;
        exgcd(Mi, a[i], x, y);
        x = (x % a[i] + a[i]) % a[i];
        long long bi = (b[i] % a[i] + a[i]) % a[i];
        ans = (long long)((ans + (__int128)bi * Mi % M * x) % M);
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P1495）")],
      [P("时间 O(n log M)，空间 O(n)；样例 <code>(3,1),(5,1),(7,2)</code> 输出 16。")])],
    [P("竞赛用法：确认模数两两互质且乘积 ≤ 10¹⁸ 时直接套 CRT，务必用 <code>__int128</code> 保护中间乘法并规范化负数余数。")],
    cover="覆盖：洛谷 P1495 / CRT 实现",
    tags=["模型：CRT 两两互质", "O(n log M)", "坑：中间乘法用 __int128"],
))

# ================================================================ 主题 2：扩展中国剩余定理（exCRT）
SEC.append(INTRO(
    "扩展中国剩余定理（exCRT）：任意模数的两两合并",
    what=[P("当模数 <code>m_1, …, m_n</code> <b>不再两两互质</b>时，CRT 彻底失效（方程组甚至可能无解，如 <code>x ≡ 1 (mod 4)</code> 与 <code>x ≡ 2 (mod 6)</code>）。<b>扩展中国剩余定理（exCRT）</b>放弃一次性构造，改为增量思想：维护前 i - 1 条方程合并出的等价单条方程 <code>x ≡ R (mod M)</code>，每次用 <code>exgcd</code> 把第 i 条方程 <code>x ≡ r_i (mod m_i)</code> 并入其中，新模数为 <code>lcm(M, m_i)</code>。")],
    can=[L(["不限制模数是否互质，且能严格判定方程组是否有解；",
            "时间复杂度 O(n log(lcm))，代码量仅二十余行，在竞赛中甚至可以直接替代普通 CRT；",
            "进一步推广：把 <code>x = k·M + R</code> 直接代入带系数同余方程 <code>a_i · x ≡ b_i (mod m_i)</code>，一步完成消系数与合并（如 NOI2018 屠龙勇士）。"])],
    frame=[C(r'''// 将新方程 x ≡ r (mod m) 合并到当前方程 x ≡ R (mod M)
bool merge(long long &R, long long &M, long long r, long long m) {
    r = (r % m + m) % m;
    long long x, y, g = exgcd(M, m, x, y);
    long long diff = r - R;
    if (diff % g != 0) return false;             // 无解判定
    long long step = m / g;
    long long k = (long long)(((__int128)x * (diff / g) % step + step) % step);
    R += (long long)((__int128)k * M);           // 合并新余数（若 M*k<=1e18 直接用 __int128）
    M = M / g * m;                               // 新模数 lcm(M, m)
    R = (R % M + M) % M;
    return true;
}''', "exCRT 两两合并核心骨架"),
           DIAG("compare", cap="CRT 与 扩展 CRT（exCRT）核心对比",
                left=("中国剩余定理（CRT）", [
                    "要求模数 m_i 两两互质，否则无法求逆元",
                    "必然有解，新周期为乘积 ∏ m_i",
                    "适合理论分解（如把大模数按质数幂拆分）",
                ]),
                right=("扩展中国剩余定理（exCRT）", [
                    "模数任意，允许有公因子且能精准判无解",
                    "逐条用 exgcd 合并，新周期为 lcm(m_1, …, m_n)",
                    "通用性完胜，比赛解同余方程组首选模板",
                ]))],
    cover="覆盖：exCRT 合并框架 / CRT vs exCRT 对比",
    think=[
        ("既然 exCRT 完全兼容互质模数，为什么我们还要学习普通 CRT？",
         "结论：CRT 在理论证明与代数拆分上不可替代，而 exCRT 在编程求解方程组时更通用。理由：证明扩展欧拉定理、推导 exLucas 或多模数 NTT 时，我们需要的是 CRT 提供的「环同构 ℤ/Mℤ ≅ ∏ ℤ/m_iℤ」与显式叠加公式；而在写代码解具体同余方程组时，exCRT 代码简短、无需提前算总乘积且能判无解，实用性更强。常见错路：只背 exCRT 代码却不理解 CRT 的拆解思想，遇到合数模组合数题无从下手。"),
    ],
))

SEC.append(DERIVE(
    "exCRT 两两合并推导：用 exgcd 一次消掉一条同余方程",
    [P("问题：如何把两条模数不一定互质的同余式 <code>x ≡ R (mod M)</code> 与 <code>x ≡ r (mod m)</code> 等价合并为一条同余式？")],
    [("① 参数化代入，化为线性不定方程",
      [P("满足第一条方程的全部整数解可写作 <code>x = k · M + R</code>（k ∈ ℤ）。代入第二条方程得 <code>k · M + R ≡ r (mod m)</code>，即 <code>M · k + m · t = r - R</code>。由裴蜀定理，该方程有整数解的充要条件是 <code>g = gcd(M, m)</code> 整除 <code>r - R</code>。")],
      [P("验证：<code>x ≡ 1 (mod 4)</code> 与 <code>x ≡ 2 (mod 6)</code> 中 g = gcd(4, 6) = 2，而 r - R = 1 不能被 2 整除，立即判定无解。")]),
     ("② 求最小非负整数 k₀ 与新周期 <code>lcm(M, m)</code>",
      [P("先用 <code>exgcd(M, m, x₀, y₀)</code> 求出一组特解 <code>M · x₀ + m · y₀ = g</code>，两边同乘 <code>(r - R) / g</code> 得特解 <code>k* = x₀ · (r - R) / g</code>。因为方程 <code>(M/g) · k ≡ (r - R)/g (mod m/g)</code> 的周期是 <code>step = m / g</code>，取最小非负代表 <code>k₀ = k* mod (m / g)</code>，回代得 <code>R_new = R + k₀ · M</code>，新模数 <code>M_new = M · (m / g) = lcm(M, m)</code>。")],
      [P("验证：合并 <code>x ≡ 259 (mod 275)</code> 与 <code>x ≡ 17 (mod 33)</code>：g = 11，<code>(17 - 259)/11 = -22</code>，<code>step = 3</code>，解得 <code>k₀ = 2</code>，<code>R_new = 259 + 2×275 = 809</code>，<code>M_new = 825</code>，核对 809 mod 33 = 17。")])],
    [P("结论：不断重复上述合并 n 次，即可在 O(n log(lcm)) 时间内解出任意模数同余方程组或判定无解。"),
     DIAG("steps", cap="exCRT 单次合并四步流程", items=[
         "写出 x = k·M + R 代入第二式",
         "exgcd 求 g = gcd(M, m) 并判 g | (r - R)",
         "对 step = m/g 取模得最小非负 k₀",
         "更新 R ← R + k₀·M，M ← M/g · m",
     ])],
    cover="覆盖：exCRT 合并推导与裴蜀无解判定",
    think=[
        ("在计算 <code>k = ((__int128)x * (diff / g) % step + step) % step</code> 时，为什么是对 <code>step = m / g</code> 取模，而不是对 <code>m</code> 取模？",
         "结论：必须对 <code>m / g</code> 取模，若错对 <code>m</code> 取模会导致 <code>R + k · M</code> 超出新模数 <code>lcm(M, m)</code> 甚至溢出。理由：方程 <code>M · k ≡ diff (mod m)</code> 两边同除 g 后模数缩小为 <code>m / g</code>，所以 k 的最小正周期是 <code>m / g</code>，此时 <code>0 ≤ k &lt; m / g</code>，严格保证 <code>0 ≤ R + k · M &lt; M · (m / g) = lcm(M, m)</code>，一步到位就是最小非负解！常见错路：习惯性写成 <code>% m</code>，在 <code>M · m &gt; 10¹⁸</code> 时直接触发 64 位溢出。"),
    ],
))

SEC.append(WALK(
    "用法 · exCRT 落地：大模数任意同余方程组求解",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4777" target="_blank" rel="noopener">洛谷 P4777 【模板】扩展中国剩余定理（EXCRT）</a> <span class="badge diff">省选-</span> —— 给定 n（n ≤ 10⁵）组同余方程 <code>x ≡ b_i (mod a_i)</code>（1 ≤ a_i ≤ 10¹²，保证有解且 <code>lcm(a_i) ≤ 10¹⁸</code>），求最小非负整数解。')],
    [("① 迭代合并与 <code>__int128</code> 防溢出保护",
      [C(r'''long long R = 0, M = 1;
for (int i = 1; i <= n; ++i) {
    long long m = a[i], r = b[i] % m;
    long long x, y, g = exgcd(M, m, x, y);
    long long step = m / g;
    long long diff = ((r - R) % m + m) % m;
    long long k = (long long)((__int128)x * (diff / g) % step);
    k = (k % step + step) % step;
    R = (long long)(((__int128)R + (__int128)k * M) % (M / g * m));
    M = M / g * m;
}''', "exCRT 防溢出迭代合并"),
       DIAG("flow", cap="exCRT 迭代合并与 __int128 防溢出流程", items=[
           "初始化 R = 0, M = 1",
           "读入新方程 (a_i, b_i)，先将 b_i 归约到 [0, a_i)",
           {"c": "g = exgcd(M, a_i, x, y);", "t": "求最大公约数 g 与特解 x"},
           {"q": "(b_i - R) % g == 0 ?", "yes": "用 __int128 算 k mod (a_i / g)", "no": "方程组无解，直接返回 -1"},
           {"c": "R += k * M; M = M / g * a_i;", "t": "更新等价单方程 (R, M)，进入下一条"},
       ])],
      [P("先把 <code>diff</code> 对 <code>m</code> 规整到非负再除 <code>g</code>，配合 <code>__int128</code> 计算 <code>x * (diff / g)</code> 与 <code>k * M</code>，且先除后乘算 <code>M / g * m</code>，全程零溢出风险。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (!b) { x = 1; y = 0; return a; }
    long long d = exgcd(b, a % b, y, x);
    y -= (a / b) * x;
    return d;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    long long R = 0, M = 1;
    for (int i = 0; i < n; ++i) {
        long long a, b;
        cin >> a >> b;
        b = (b % a + a) % a;
        long long x, y;
        long long g = exgcd(M, a, x, y);
        long long diff = ((b - R) % a + a) % a;
        if (diff % g != 0) {
            cout << -1 << '\n';
            return 0;
        }
        long long step = a / g;
        long long k = (long long)((__int128)x * (diff / g) % step);
        if (k < 0) k += step;
        long long newM = M / g * a;
        R = (long long)(((__int128)R + (__int128)k * M) % newM);
        M = newM;
    }
    cout << R << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P4777）")],
      [P("时间 O(n log(lcm))，空间 O(1)；样例 <code>(11,6),(25,9),(33,17)</code> 输出 809。")])],
    [P("竞赛用法：只要涉及多条同余方程合并，无论模数是否互质都可直接用本模板；若评测环境禁 <code>__int128</code>，把乘法替换为 O(log M) 龟速乘或 <code>long double</code> 快速乘即可。")],
    cover="覆盖：exCRT 模板 / 洛谷 P4777",
    tags=["模型：exCRT 合并", "O(n log lcm)", "坑：lcm先除后乘+__int128"],
    think=[
        ("在 P4777 中明明保证了 <code>lcm(a_i) ≤ 10¹⁸</code>，为什么求新模数时写成 <code>M * a / g</code> 仍然可能溢出 <code>long long</code>？",
         "结论：即使最终的 <code>lcm = M / g * a</code> 不超过 10¹⁸，先算 <code>M * a</code> 时中间结果仍可高达 10¹⁸ × 10¹² = 10³⁰，立刻爆出 64 位 <code>long long</code> 上限。理由：先除后乘 <code>M / g * a</code> 利用了 <code>g | M</code> 的整除性，把中间结果严格压回最终 lcm 的量级，避免无谓溢出。常见错路：只记得给 <code>x * (diff / g)</code> 强转 <code>__int128</code>，却在最后一行 <code>M = M * a / g</code> 处栽跟头。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（乘法溢出 <code>long long</code>）：</b>CRT 的 <code>b_i · M_i · x</code> 与 exCRT 的 <code>x · (diff / g)</code>、<code>k · M</code>、<code>M * m / g</code> 极易超 9.22×10¹⁸，必须用 <code>__int128</code> 且算 lcm 时先写 <code>M / g * m</code>。",
    "<b>错 2（负数余数未归正）：</b>当输入 <code>b_i &lt; 0</code>（如 P3868）或 <code>b_i - R &lt; 0</code> 时，C++ 的 <code>%</code> 保留负号，必须统一写成 <code>(v % m + m) % m</code>。",
    "<b>错 3（CRT 误用费马小定理）：</b>两两互质不等于两两为质数，CRT 求逆元必须用 <code>exgcd</code>。",
    "<b>错 4（带下界限制漏平移）：</b>像 NOI2018 屠龙勇士这类题不仅要求满足同余方程组，还要求 <code>x ≥ low</code>；算出最小非负解 R 后，若 <code>R &lt; low</code> 必须补上 <code>⌈(low - R) / M⌉ · M</code>。",
]))

SEC.append(REPRO(
    "关闭页面独立默写 <code>exgcd</code>、CRT 与 exCRT 两两合并三段代码；手算样例 <code>(11,6),(25,9),(33,17)</code> 的每一步 <code>g, step, k, R, M</code>。",
    "构造 3 组边界测试：1) 含负余数；2) 无解方程组；3) <code>lcm</code> 接近 10¹⁸ 的大数，与 Python 大整数对拍验证无溢出。",
))

M = MATH("数学补给：裴蜀定理、周期结构与带系数同余方程归约", [
    P("<b>同余方程合并的周期不变性</b>：合并 <code>x ≡ R (mod M)</code> 与带系数方程 <code>a · x ≡ b (mod m)</code> 时，直接代入 <code>x = k · M + R</code> 得到 <code>(a · M) · k ≡ b - a · R (mod m)</code>。令 <code>A = (a · M) mod m</code>、<code>B = (b - a · R) mod m</code>、<code>g = gcd(A, m)</code>，有解当且仅当 <code>g | B</code>；若有解，k 在模 <code>step = m / g</code> 下唯一确定，从而 x 的新周期精确为 <code>M · step = M · (m / gcd(a · M, m))</code>。"),
    P("<b>为什么不必用龟速乘</b>：在 64 位 GCC/MinGW（含 NOIP / CSP / ICPC 评测环境）下均原生支持 <code>__int128</code>，能精确表示约 ±1.7×10³⁸ 范围内的整数，完全覆盖 10¹⁸ × 10¹⁸ 的单次乘法，既比 O(log M) 龟速乘快一个对数因子，又避免了手写位运算出错。"),
])

CHECK = [
    "能口述 CRT 基项 <code>M_i · t_i</code> 为何只影响第 i 条方程、对其他方程贡献为 0。",
    "能独立推导 exCRT 两两合并的 <code>exgcd</code> 方程，说清为何取模 <code>m / g</code> 而非 <code>m</code>。",
    "能将带系数同余方程 <code>a_i · x ≡ b_i (mod m_i)</code> 直接并入 exCRT，并正确处理下界约束 <code>x ≥ low</code>。",
]

CH1 = CH(
    "[TJOI2009] 猜数字", "P3868", "提高+", "https://www.luogu.com.cn/problem/P3868",
    [P("给定两组各 k（k ≤ 10）个整数 <code>a_1..a_k</code>（|a_i| ≤ 10⁹）与两两互质的正整数 <code>b_1..b_k</code>（∏b_i ≤ 10¹⁸），求最小非负整数 n，使得对所有 i 均满足 <code>b_i | (n - a_i)</code>。")],
    sample="输入：\n3\n1 2 3\n2 3 5\n\n输出：\n23",
    hint=["<code>b_i | (n - a_i)</code> 等价于同余方程 <code>n ≡ a_i (mod b_i)</code>。",
          "注意 <code>a_i</code> 可以是负数，且 <code>∏ b_i</code> 可达 10¹⁸，规范化余数与防溢出缺一不可。"],
    idea=["把整除条件改写为标准 CRT 方程组 <code>n ≡ a_i (mod b_i)</code>，其中 <code>b_i</code> 两两互质。",
          "先将每个 <code>a_i</code> 规范到 <code>[0, b_i)</code>：<code>r_i = (a_i % b_i + b_i) % b_i</code>。",
          "用 CRT（配合 <code>exgcd</code> 与 <code>__int128</code>）求出模 <code>M = ∏ b_i</code> 下的唯一非负解，时间 O(k log M)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (!b) { x = 1; y = 0; return a; }
    long long d = exgcd(b, a % b, y, x);
    y -= (a / b) * x;
    return d;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int k;
    if (!(cin >> k)) return 0;
    vector<long long> a(k), b(k);
    for (int i = 0; i < k; ++i) cin >> a[i];
    long long M = 1;
    for (int i = 0; i < k; ++i) {
        cin >> b[i];
        M *= b[i];
    }
    long long ans = 0;
    for (int i = 0; i < k; ++i) {
        long long Mi = M / b[i], x, y;
        exgcd(Mi, b[i], x, y);
        x = (x % b[i] + b[i]) % b[i];
        long long ri = (a[i] % b[i] + b[i]) % b[i];
        ans = (long long)((ans + (__int128)ri * Mi % M * x) % M);
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("long long ri = (a[i] % b[i] + b[i]) % b[i];", "把可能为负的 a[i] 规范到 [0, b[i])"),
             ("(__int128)ri * Mi % M * x", "防止 10¹⁸ 级中间乘积溢出 long long")],
    pitfalls=["输入顺序是先整行读入全部 <code>a_i</code>、再整行读入全部 <code>b_i</code>，不要按行对读错。",
              "忽略 <code>a_i &lt; 0</code> 导致最终结果为负。"],
)

CH2 = CH(
    "[NOI2018] 屠龙勇士", "P4774", "省选", "https://www.luogu.com.cn/problem/P4774",
    [P("T 组数据：依次面对 n 条巨龙（初血 a_i、每次恢复 p_i、击杀奖励剑攻击力 v_i），初始有 m 把剑。面对第 i 条龙时选当前攻击力 ≤ a_i 的最大剑（若无则选最小剑）砍固定的 x 刀，砍完后血量须 ≤ 0，随后龙每次恢复 p_i 直到血量非负，恰为 0 则死亡。求能杀完所有龙的最小正整数 x（无解输出 -1）。保证 <code>lcm(p_i) ≤ 10¹²</code>。")],
    sample="输入：\n2\n3 3\n3 5 7\n4 6 10\n7 3 9\n1 9 1000\n3 2\n3 5 6\n4 8 7\n1 1 1\n1 1\n\n输出：\n59\n-1",
    hint=["每条龙选用的剑 <code>atk_i</code> 完全确定：用 <code>std::multiset</code> 模拟 <code>upper_bound(a_i)</code> 前移一步即可 O((n + m) log m) 预处理。",
          "第 i 条龙死亡的充要条件是：<code>x ≥ ⌈a_i / atk_i⌉</code> 且 <code>atk_i · x ≡ a_i (mod p_i)</code>；把 <code>x = k·M + R</code> 直接代入并入 exCRT！"],
    idea=["用 <code>multiset&lt;long long&gt;</code> 模拟选剑流程，求出每条龙对应的 <code>atk_i</code> 以及统一下界 <code>low = max ⌈a_i / atk_i⌉</code>。",
          "维护合并后的单方程 <code>x ≡ R (mod M)</code>（初值 R = 0, M = 1）。对第 i 条龙代入 <code>x = k·M + R</code>，化为 <code>((atk_i · M) mod p_i) · k ≡ (a_i - atk_i · R) (mod p_i)</code>，用 <code>exgcd</code> 判解并更新 R 与 M。",
          "全部合并成功后，若 <code>R &lt; low</code>，把 R 按周期 M 向上平移至 <code>R + ⌈(low - R) / M⌉ · M</code>；单组时间 O((n + m) log m + n log(lcm))。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (!b) { x = 1; y = 0; return a; }
    long long d = exgcd(b, a % b, y, x);
    y -= (a / b) * x;
    return d;
}

void solve() {
    int n, m;
    cin >> n >> m;
    vector<long long> a(n), p(n), rew(n), atk(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    for (int i = 0; i < n; ++i) cin >> p[i];
    for (int i = 0; i < n; ++i) cin >> rew[i];
    multiset<long long> swords;
    for (int i = 0; i < m; ++i) {
        long long w; cin >> w;
        swords.insert(w);
    }
    long long low = 0;
    for (int i = 0; i < n; ++i) {
        auto it = swords.upper_bound(a[i]);
        if (it != swords.begin()) --it;
        atk[i] = *it;
        swords.erase(it);
        swords.insert(rew[i]);
        low = max(low, (a[i] + atk[i] - 1) / atk[i]);
    }
    long long R = 0, M = 1;
    for (int i = 0; i < n; ++i) {
        long long A = (long long)((__int128)atk[i] * M % p[i]);
        long long B = (long long)(((a[i] - (__int128)atk[i] * R) % p[i] + p[i]) % p[i]);
        long long x, y;
        long long g = exgcd(A, p[i], x, y);
        if (B % g != 0) {
            cout << -1 << '\n';
            return;
        }
        long long step = p[i] / g;
        long long k = (long long)((__int128)x * (B / g) % step);
        if (k < 0) k += step;
        R = (long long)((__int128)R + (__int128)k * M);
        M *= step;
        R %= M;
    }
    if (R < low) {
        R += ((low - R + M - 1) / M) * M;
    }
    cout << R << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) solve();
    return 0;
}''',
    explain=[("auto it = swords.upper_bound(a[i]); if (it != swords.begin()) --it;", "恰好选到 <= a[i] 的最大剑，若全大于 a[i] 则留在 begin() 取最小剑"),
             ("long long A = (long long)((__int128)atk[i] * M % p[i]);", "直接把 x = k*M + R 代入带系数方程，同步完成消系数与合并"),
             ("if (R < low) R += ((low - R + M - 1) / M) * M;", "满足必须先把每条龙砍到 <= 0 血的下界约束")],
    pitfalls=["忘记 <code>low = max ⌈a_i / atk_i⌉</code> 的下界平移，当最小非负同余解 R 还没把某条龙砍到 ≤ 0 血时会直接 WA。",
              "把 <code>A = atk[i] * M % p[i]</code> 直接用 <code>long long</code> 相乘，<code>atk_i ≤ 10⁶</code> 与 <code>M ≤ 10¹²</code> 相乘虽勉强 10¹⁸ 但 <code>atk_i</code> 更大或 <code>a_i - atk_i * R</code> 极易溢出，全程用 <code>__int128</code> 最稳妥。"],
)

LESSONS = [LESSON(
    44, "中国剩余定理（CRT）与扩展中国剩余定理（exCRT）",
    "掌握两两互质模数的 CRT 构造法、任意模数的 exCRT 两两合并与 __int128 防溢出技巧，并能处理带系数同余方程组。",
    75, ["CRT", "exCRT", "同余方程组"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 中国剩余定理（CRT / exCRT）", "《算法竞赛进阶指南》同余与扩展欧几里得章节"],
)]
