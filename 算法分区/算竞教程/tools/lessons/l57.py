# -*- coding: utf-8 -*-
"""第 57 节 · 快速沃尔什变换（FWT / FMT）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("上一节的 FFT / NTT 解决的是下标相加的<b>加法卷积</b> c<sub>k</sub> = &Sigma;<sub>i+j=k</sub> a<sub>i</sub>b<sub>j</sub>。在状态压缩与集合计数问题中，下标的合并运算往往不再是加法，而是按位或（OR）、按位与（AND）或按位异或（XOR），即<b>位运算卷积</b> c<sub>k</sub> = &Sigma;<sub>i &oplus; j = k</sub> a<sub>i</sub>b<sub>j</sub>。本节先讲解统一的<b>快速沃尔什/莫比乌斯变换（FWT / FMT）</b>，在 O(n · 2<sup>n</sup>) 内求解全部三种位运算卷积；再引入按 <code>popcount</code> 分层的<b>子集卷积</b>，解决集合不相交（i &amp; j = 0）的并集卷积。"))
SEC.append(Q("位运算卷积与加法卷积共享同一架构：先做可逆线性变换把卷积变为逐点相乘，再做逆变换还原；差别在于二进制位互不进位，每位独立施加一个 2×2 变换矩阵即可。"))

# ================================================================ 主题 1：OR / AND / XOR-FWT（说明 → 推导 → 落地）
SEC.append(INTRO(
    "快速沃尔什 / 莫比乌斯变换（FWT / FMT）：三种位运算卷积的统一引擎",
    what=[
        P("给定长度 N = 2<sup>n</sup> 的两个数组 A、B，称 C[k] = &Sigma;<sub>i op j = k</sub> A[i] · B[j] 为 A 与 B 的位运算卷积（op &isin; {|, &amp;, ^}）。"),
        P("<b>FWT（Fast Walsh-Hadamard Transform）</b>针对二进制的每一位独立做一次 2×2 可逆线性变换，将原数组映为点值数组 FWT(A)、FWT(B)，满足逐点乘积 FWT(C)[s] = FWT(A)[s] · FWT(B)[s]；逐点相乘后再执行逆变换 IFWT 即得 C。对于 OR 与 AND，该变换等价于高维前缀和与高维后缀和，常特称为<b>快速莫比乌斯变换（FMT）</b>。"),
    ],
    can=[L([
        "<b>OR / AND / XOR 位运算卷积</b>：在 O(n · 2<sup>n</sup>) 时间、O(2<sup>n</sup>) 空间内求解长度为 2<sup>n</sup> 的位运算卷积（朴素需 O(4<sup>n</sup>)）；",
        "<b>高维前缀和 / 超集和（SOS DP）</b>：单独执行一次正 OR-FWT 即得每个掩码的所有子集和 &Sigma;<sub>t &sube; s</sub> A[t]，单独执行一次正 AND-FWT 即得所有超集和 &Sigma;<sub>s &sube; t</sub> A[t]；",
        "<b>适用边界</b>：数组长度必须是 2 的幂（通常 n &le; 20）；OR / AND-FWT 对任意模数（含合数与 2<sup>64</sup>）均有效，而 XOR-FWT 逆变换需除以 2，要求模数为奇数（若不取模则最后整体除以 2<sup>n</sup>）。",
    ])],
    frame=[
        DIAG("matrix", cap="OR / AND / XOR 三种位运算的 2×2 正变换矩阵与逆变换矩阵对照",
             head_row=["正变换 (u', v')", "逆变换 (u, v)", "单点点值语义"],
             head_col=["OR (|)", "AND (&)", "XOR (^)"],
             rows=[
                 ["(u, u + v)", "(u, v - u)", "子集和 Σ_{t⊆s} A[t]"],
                 ["(u + v, v)", "(u - v, v)", "超集和 Σ_{s⊆t} A[t]"],
                 ["(u + v, u - v)", "((u+v)/2, (u-v)/2)", "Σ_t (-1)^{pop(s&t)} A[t]"],
             ],
             hl=[(0, 0), (1, 0), (2, 0), (2, 1)],
             note="每一步将当前位为 0 的块内元素记为 u，为 1 的配对元素记为 v；仅 XOR 逆变换涉及乘以 1/2"),
        C(r'''// 通用三层迭代骨架：len 为半块长（对应当前处理的二进制位）
for (int len = 1; len < N; len <<= 1)
    for (int i = 0; i < N; i += (len << 1))
        for (int j = 0; j < len; ++j) {
            int u = a[i + j], v = a[i + j + len];
            // 按 OR / AND / XOR 与正逆方向，更新 a[i + j] 和 a[i + j + len]
        }''', "FWT 通用三层迭代基本框架"),
    ],
    cover="覆盖：FWT/FMT 概念 / 2×2 变换矩阵 / 迭代骨架",
    think=[
        ("为什么 XOR-FWT 的逆变换需要乘以 2 的逆元（1/2），而 OR-FWT 和 AND-FWT 的逆变换只用减法就能还原？",
         "结论：这取决于对应 2×2 变换矩阵的行列式绝对值。理由：OR 变换矩阵 [[1, 0], [1, 1]] 与 AND 变换矩阵 [[1, 1], [0, 1]] 都是单位三角矩阵，行列式为 1，其逆矩阵全是整数（仅把 +1 改成 -1），无需做除法；而 XOR 变换矩阵 [[1, 1], [1, -1]] 的行列式为 -2，其逆矩阵为 (1/2) × [[1, 1], [1, -1]]，每一层合并都会把幅度放大 2 倍，因此逆变换每层必须乘以 1/2（或全部做完后统一除以 N = 2^n）。常见错路：在偶模数下强行套用 mod 下 inv2 导致无逆元。"),
    ],
))

SEC.append(DERIVE(
    "FWT 核心推导：按最高位分治导出三种 2×2 线性变换",
    [P("问题：为什么 OR、AND、XOR 分别对应那三个 2×2 变换矩阵？怎样验证它们的逐点乘法性质一定成立？")],
    [("① 按最高位拆分序列",
      [P("将长度为 2<sup>n</sup> 的序列 A 按最高位是 0 还是 1 拆为前半段 A<sub>0</sub> 和后半段 A<sub>1</sub>（各长 2<sup>n-1</sup>），记作 A = (A<sub>0</sub>, A<sub>1</sub>)。观察三种位运算对最高位的作用："),
       L(["<b>OR</b>：只有 0|0 = 0，其余三种组合最高位都是 1，故 (A | B) = (A<sub>0</sub>|B<sub>0</sub>, A<sub>0</sub>|B<sub>1</sub> + A<sub>1</sub>|B<sub>0</sub> + A<sub>1</sub>|B<sub>1</sub>)；",
          "<b>AND</b>：只有 1&amp;1 = 1，故 (A &amp; B) = (A<sub>0</sub>&amp;B<sub>0</sub> + A<sub>0</sub>&amp;B<sub>1</sub> + A<sub>1</sub>&amp;B<sub>0</sub>, A<sub>1</sub>&amp;B<sub>1</sub>)；",
          "<b>XOR</b>：同号得 0 异号得 1，故 (A ^ B) = (A<sub>0</sub>^B<sub>0</sub> + A<sub>1</sub>^B<sub>1</sub>, A<sub>0</sub>^B<sub>1</sub> + A<sub>1</sub>^B<sub>0</sub>)。"])],
      [P("验证（OR 拆解）：设 FWT<sub>OR</sub>(A) = (FWT(A<sub>0</sub>), FWT(A<sub>0</sub>) + FWT(A<sub>1</sub>))，将两数组变换结果逐点相乘，后半段恰为 (FWT(A<sub>0</sub>) + FWT(A<sub>1</sub>))(FWT(B<sub>0</sub>) + FWT(B<sub>1</sub>)) = FWT(A<sub>0</sub>|B<sub>0</sub>) + FWT(A<sub>0</sub>|B<sub>1</sub>) + FWT(A<sub>1</sub>|B<sub>0</sub>) + FWT(A<sub>1</sub>|B<sub>1</sub>)，与前半段相加完全吻合。")]),
     ("② 推出 XOR 的正交分解与全部逆变换",
      [P("对于 XOR，令 FWT<sub>XOR</sub>(A) = (FWT(A<sub>0</sub>) + FWT(A<sub>1</sub>), FWT(A<sub>0</sub>) - FWT(A<sub>1</sub>))。逐点相乘后："),
       P("前半段 = (A<sub>0</sub> + A<sub>1</sub>)(B<sub>0</sub> + B<sub>1</sub>) = (A<sub>0</sub>B<sub>0</sub> + A<sub>1</sub>B<sub>1</sub>) + (A<sub>0</sub>B<sub>1</sub> + A<sub>1</sub>B<sub>0</sub>) = C<sub>0</sub> + C<sub>1</sub>；"),
       P("后半段 = (A<sub>0</sub> - A<sub>1</sub>)(B<sub>0</sub> - B<sub>1</sub>) = (A<sub>0</sub>B<sub>0</sub> + A<sub>1</sub>B<sub>1</sub>) - (A<sub>0</sub>B<sub>1</sub> + A<sub>1</sub>B<sub>0</sub>) = C<sub>0</sub> - C<sub>1</sub>。"),
       P("反解原块即可得逆变换：OR 为 (u, v - u)；AND 为 (u - v, v)；XOR 由 u' = u + v, v' = u - v 解得 u = (u' + v') / 2，v = (u' - v') / 2。")],
      [P("验证（n = 1，A = [1, 2], B = [3, 4]）：XOR 卷积理论值 C[0] = 1×3 + 2×4 = 11，C[1] = 1×4 + 2×3 = 10。跑变换：FWT(A) = [3, -1]，FWT(B) = [7, -1]，点乘得 [21, 1]，逆变换得 [(21+1)/2, (21-1)/2] = [11, 10]，完全精确。")]),
     ("③ 按位独立性与原地三层循环",
      [P("上述分治对最高位施加的 2×2 线性算子，与其余低位的变换彼此可交换（克罗内克积性质）。因此无需递归，也无需位逆序置换，直接从小到大枚举每个二进制位（步长 <code>len = 1, 2, …, N/2</code>），原地配对更新所有仅在第 k 位不同的下标对 <code>(s, s + len)</code> 即可。共 n = log<sub>2</sub> N 层，每层处理 N/2 对元素，总复杂度严格 O(n · 2<sup>n</sup>)。")],
      [P("验证（n = 2，len = 1 再 len = 2）：OR-FWT 先把第 0 位 0 累加到 1（得到低位子集和），再把第 1 位 0 累加到 1（累加高位子集和），两轮后 a[3] 恰好累计了 a[0] + a[1] + a[2] + a[3]，不重不漏。")])],
    [P("结论：三种位运算卷积皆可用同一个 O(n · 2<sup>n</sup>) 三层迭代框架完成，只需替换最内层 2 行赋值语句。")],
    cover="覆盖：最高位分治 / 逐点乘法验证 / 按位迭代",
    think=[
        ("FWT 为什么不需要像 FFT 那样先做位逆序置换 rev[i]？如果把 FWT 外层循环的 len 从 N/2 倒序枚举到 1，结果会变化吗？",
         "结论：不需要位逆序置换，且外层 len 从小到大还是从大到小结果完全相同。理由：FFT 的不同层之间存在依赖具体下标的旋转因子 ω_L^k，必须把元素重排成自底向上奇偶合并的顺序；而 FWT 实质是 n 个互不耦合的 2×2 矩阵的克罗内克积（张量积），各二进制位之间的线性变换满足交换律，无论先处理哪一位，最终每个状态累加的组合系数完全一致。常见错路：生搬硬套 FFT 模板在 FWT 前加上 rev 交换，反而把掩码的二进制位打乱导致 WA。"),
    ],
))

SEC.append(WALK(
    "FWT 落地：OR / AND / XOR 三合一模板",
    [P('例题 · 【模板】快速莫比乌斯/沃尔什变换 (FMT/FWT) · <a href="https://www.luogu.com.cn/problem/P4717" target="_blank" rel="noopener">洛谷 P4717</a> <span class="badge diff">提高+/省选-</span> —— 给定两个长度为 2<sup>n</sup> 的序列 A、B（n &le; 17，元素在 [0, 998244353) 内），分别输出它们的 OR、AND、XOR 卷积结果（对 998244353 取模）。')],
    [("① 三种变换的核心函数（支持正逆变换）",
      [C(r'''const int MOD = 998244353, INV2 = 499122177;

inline int add(int x, int y) { return x + y >= MOD ? x + y - MOD : x + y; }
inline int sub(int x, int y) { return x - y < 0 ? x - y + MOD : x - y; }

void fwt_or(vector<int>& a, int type) { // type = 1 正变换, -1 逆变换
    int n = (int)a.size();
    for (int len = 1; len < n; len <<= 1)
        for (int i = 0; i < n; i += (len << 1))
            for (int j = 0; j < len; ++j)
                a[i + j + len] = (type == 1) ? add(a[i + j + len], a[i + j])
                                             : sub(a[i + j + len], a[i + j]);
}

void fwt_and(vector<int>& a, int type) {
    int n = (int)a.size();
    for (int len = 1; len < n; len <<= 1)
        for (int i = 0; i < n; i += (len << 1))
            for (int j = 0; j < len; ++j)
                a[i + j] = (type == 1) ? add(a[i + j], a[i + j + len])
                                       : sub(a[i + j], a[i + j + len]);
}

void fwt_xor(vector<int>& a, int type) {
    int n = (int)a.size();
    for (int len = 1; len < n; len <<= 1)
        for (int i = 0; i < n; i += (len << 1))
            for (int j = 0; j < len; ++j) {
                int u = a[i + j], v = a[i + j + len];
                a[i + j] = add(u, v);
                a[i + j + len] = sub(u, v);
                if (type == -1) {
                    a[i + j] = (int)(1LL * a[i + j] * INV2 % MOD);
                    a[i + j + len] = (int)(1LL * a[i + j + len] * INV2 % MOD);
                }
            }
}''', "OR / AND / XOR 三种 FWT 函数"),
       DIAG("flow", cap="FWT 迭代变换、点乘与逆变换完整流程", items=[
           "读入 N = 1 << n 与原数组 A, B，拷贝副本 fa = A, fb = B",
           {"c": "for (len = 1; len < N; len <<= 1)", "t": "按二进制位逐层做正变换 FWT(fa), FWT(fb)"},
           {"c": "fa[i] = 1LL * fa[i] * fb[i] % MOD;", "t": "所有 2^n 个状态逐点相乘"},
           {"c": "fwt_*(fa, -1);", "t": "执行对应逆变换 IFWT 还原卷积结果"},
           "输出 fa[0..N-1]",
       ])],
      [P("注意 <code>fwt_xor</code> 中必须先把 <code>u = a[i + j]</code> 与 <code>v = a[i + j + len]</code> 存成临时变量，再更新两个位置；<code>fwt_or</code> 与 <code>fwt_and</code> 只改写其中一个位置，不会互相覆盖。")]),
     ("② 统一封装求卷积避免破坏原数组",
      [C(r'''template <class F>
vector<int> convolve(vector<int> a, vector<int> b, F fwt) {
    fwt(a, 1);
    fwt(b, 1);
    for (size_t i = 0; i < a.size(); ++i)
        a[i] = (int)(1LL * a[i] * b[i] % MOD);
    fwt(a, -1);
    return a;
}''', "复用卷积辅助函数")],
      [P("同一道题连续求 OR / AND / XOR 三种卷积时，值传递拷贝 <code>a, b</code> 可以防止前一次变换改写原始输入数组。")]),
     ("③ 完整可编译程序（洛谷 P4717）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 998244353;
const int INV2 = 499122177;

inline int add(int x, int y) { return x + y >= MOD ? x + y - MOD : x + y; }
inline int sub(int x, int y) { return x - y < 0 ? x - y + MOD : x - y; }

void fwt_or(vector<int>& a, int type) {
    int n = (int)a.size();
    for (int len = 1; len < n; len <<= 1)
        for (int i = 0; i < n; i += (len << 1))
            for (int j = 0; j < len; ++j)
                a[i + j + len] = (type == 1) ? add(a[i + j + len], a[i + j])
                                             : sub(a[i + j + len], a[i + j]);
}

void fwt_and(vector<int>& a, int type) {
    int n = (int)a.size();
    for (int len = 1; len < n; len <<= 1)
        for (int i = 0; i < n; i += (len << 1))
            for (int j = 0; j < len; ++j)
                a[i + j] = (type == 1) ? add(a[i + j], a[i + j + len])
                                       : sub(a[i + j], a[i + j + len]);
}

void fwt_xor(vector<int>& a, int type) {
    int n = (int)a.size();
    for (int len = 1; len < n; len <<= 1)
        for (int i = 0; i < n; i += (len << 1))
            for (int j = 0; j < len; ++j) {
                int u = a[i + j], v = a[i + j + len];
                a[i + j] = add(u, v);
                a[i + j + len] = sub(u, v);
                if (type == -1) {
                    a[i + j] = (int)(1LL * a[i + j] * INV2 % MOD);
                    a[i + j + len] = (int)(1LL * a[i + j + len] * INV2 % MOD);
                }
            }
}

template <class F>
void solve_and_print(vector<int> a, vector<int> b, F fwt) {
    fwt(a, 1);
    fwt(b, 1);
    for (size_t i = 0; i < a.size(); ++i)
        a[i] = (int)(1LL * a[i] * b[i] % MOD);
    fwt(a, -1);
    for (size_t i = 0; i < a.size(); ++i)
        cout << a[i] << (i + 1 == a.size() ? '\n' : ' ');
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    int N = 1 << n;
    vector<int> a(N), b(N);
    for (int i = 0; i < N; ++i) cin >> a[i];
    for (int i = 0; i < N; ++i) cin >> b[i];
    solve_and_print(a, b, fwt_or);
    solve_and_print(a, b, fwt_and);
    solve_and_print(a, b, fwt_xor);
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("对于 n = 17，N = 131072，单次 FWT 仅执行约 1.1 × 10<sup>6</sup> 次加减法，三组卷积总耗时不到 30 ms。在 XOR 逆变换中也可将每层的 <code>* INV2</code> 省去，改为函数末尾统一乘以 <code>qpow(N, MOD - 2)</code> 以进一步提速。")])],
    [P("竞赛用法：识别信号是下标通过按位或、与、异或合并（常见于状压 DP 转移优化、异或路径/方案数统计、容斥求子集和）。复杂度 O(n · 2<sup>n</sup>)，常用于 n &le; 20 的题目。")],
    cover="覆盖：洛谷 P4717 / OR·AND·XOR 三合一模板",
    tags=["模型：位运算卷积", "O(n 2^n)", "坑：XOR逆变换除2与原数组覆盖"],
    think=[
        ("如果题目要求在模 10^9 + 7 或模 2^64（unsigned long long 自然溢出）下计算 XOR-FWT，哪一种会出问题？该怎么处理？",
         "结论：模 10^9 + 7 完全正常，而模 2^64（或任意偶数模数）下直接套用模板会出错。理由：10^9 + 7 是奇数，2 的逆元 500000004 存在，因此 XOR 逆变换每层乘以 inv2 完全有效；但 2^64 是偶数，2 在模 2^64 下没有乘法逆元，无法做模意义除法。常见错路：在自然溢出题目里试图用 >> 1 代替除以 2——溢出后的高位已被截断，右移会丢掉借位信息。正确做法：模 2^k 下做 XOR 卷积需用更大的类型（如 __uint128_t）在模 2^{k+n} 意义下计算，逆变换结束后再精确右移 n 位。"),
    ],
))

# ================================================================ 主题 2：子集卷积（说明 → 推导 → 落地）
SEC.append(INTRO(
    "子集卷积（Subset Convolution）：按 popcount 分层的精确不相交并卷积",
    what=[
        P("在集合划分、连通子图计数等状压问题中，常常需要计算<b>子集卷积</b>：C[k] = &Sigma;<sub>i | j = k, i &amp; j = 0</sub> A[i] · B[j]。它比普通 OR 卷积多了一个「集合不相交（i &amp; j = 0）」的严格约束。"),
        P("由于纯 OR-FWT 允许 i 与 j 存在公共元素，直接用 OR-FWT 会算重。子集卷积引入<b>占位多项式</b>思想，将原数组按掩码的二进制 1 的个数 <code>popcount(s)</code> 拆成 n + 1 层，对每层分别做 OR-FWT，再在层维做短多项式卷积，最后每层逆变换并只提取 <code>popcount(s)</code> 对应层。"),
    ],
    can=[L([
        "<b>不相交集合并卷积</b>：时间复杂度 O(n<sup>2</sup> · 2<sup>n</sup>)，空间 O(n · 2<sup>n</sup>)，可轻松通过 n &le; 20（朴素枚举子集需 O(3<sup>n</sup>)，n = 20 时 3<sup>20</sup> &approx; 3.5 × 10<sup>9</sup> 超时）；",
        "<b>集合幂级数高阶运算基础</b>：结合该分层框架，可将多项式求逆、ln、exp 迁移到集合幂级数上（如连通子图计数）。",
    ])],
    frame=[
        DIAG("compare", cap="普通 OR-FWT vs 按 popcount 分层的子集卷积",
             left=("普通 OR-FWT（FMT）", [
                 "约束：仅要求 i | j = k（允许 i & j ≠ 0）",
                 "维度：1 维数组 a[0..2^n - 1]",
                 "复杂度：时间 O(n · 2^n)，空间 O(2^n)",
                 "典型应用：高维前缀和、容斥求子集概率和",
             ]),
             right=("子集卷积（分层 FMT）", [
                 "约束：要求 i | j = k 且 i & j = 0（不相交）",
                 "维度：2 维数组 f[0..n][0..2^n - 1]（按 popcount 分层）",
                 "复杂度：时间 O(n^2 · 2^n)，空间 O(n · 2^n)",
                 "典型应用：集合划分计数、连通图/生成子图计数",
             ])),
        C(r'''// 1. 按 popcount 放入对应层：f[pop(s)][s] = a[s], g[pop(s)][s] = b[s]
// 2. 对每一层 k = 0..n 独立做正 OR-FWT：fwt_or(f[k], 1), fwt_or(g[k], 1)
// 3. 对每个状态 s，在层维做卷积：h[p + q][s] += f[p][s] * g[q][s]
// 4. 对每一层 k = 0..n 做逆 OR-FWT：fwt_or(h[k], -1)，答案 ans[s] = h[pop(s)][s]''', "子集卷积四步基本框架"),
    ],
    cover="覆盖：子集卷积概念 / 分层框架 / OR-FWT 对比",
    think=[
        ("子集卷积执行完 IFMT 后，为什么最终答案只取 h[popcount(s)][s]？同一掩码 s 在其他层 h[k][s]（k != popcount(s)）里存的到底是什么？",
         "结论：h[k][s] 存的是所有满足 i | j = s 且 popcount(i) + popcount(j) = k 的数对 (i, j) 的乘积和。理由：当 k < popcount(s) 时，根本不可能凑出大小为 popcount(s) 的并集，所以 h[k][s] 恒为 0；当 k > popcount(s) 时，说明 i 与 j 必然有 k - popcount(s) 个公共元素（相交），这些都是不合法的脏贡献；唯独 k == popcount(s) 精确对应 i & j == 0 的不相交子集对。常见错路：忘记把非 popcount(s) 层的初值清零，或在集合幂级数迭代中把脏层带入下一轮。"),
    ],
))

SEC.append(DERIVE(
    "子集卷积核心推导：从基数等式到 O(n^2 · 2^n) 复杂度",
    [P("问题：朴素枚举子集 <code>for (int i = k; ; i = (i - 1) &amp; k)</code> 计算子集卷积的时间是 &Sigma;<sub>k</sub> 2<sup>pop(k)</sup> = 3<sup>n</sup>，当 n = 20 时高达 3.5 × 10<sup>9</sup>。怎样把不相交条件转化为可用 FMT 加速的形式？")],
    [("① 集合基数充要等价转化",
      [P("对任意两个集合（二进制掩码）i 与 j，由容斥原理恒有 |i &cup; j| = |i| + |j| - |i &cap; j|。因此 |i &cup; j| &le; |i| + |j|，且等号成立的<b>充要条件</b>是 |i &cap; j| = 0，即 i &amp; j = 0。"),
       P("于是原约束「i | j = k 且 i &amp; j = 0」完全等价于「i | j = k 且 <code>popcount(i) + popcount(j) = popcount(k)</code>」。")],
      [P("验证（k = (110)<sub>2</sub>，pop = 2）：i = (100)<sub>2</sub>, j = (010)<sub>2</sub> 满足 i|j = k 且 1 + 1 = 2（合法）；而 i = (110)<sub>2</sub>, j = (010)<sub>2</sub> 虽满足 i|j = k，但 pop 和为 2 + 1 = 3 &ne; 2，会被准确剥离到第 3 层，不污染第 2 层。")]),
     ("② 占位多项式视角与复杂度结算",
      [P("把每个掩码 s 的系数写成关于形式变元 y 的单项式 A[s] · y<sup>pop(s)</sup>，此时原序列成为以多项式为系数的数组。对 y 的各次幂（即 0..n 这 n + 1 层）分别做 OR-FWT，由于 FMT 是线性变换，y<sup>p</sup> 与 y<sup>q</sup> 层之间在 FMT 期间互不干扰。"),
       P("变换完成后，每个掩码 s 上得到两个 n 次多项式，逐点做一次朴素 O(n<sup>2</sup>) 多项式乘法（乘到 n 次截断即可），再对 0..n 各层分别做逆 OR-FWT。总操作数：2(n + 1) 次 FMT 为 O(n<sup>2</sup> · 2<sup>n</sup>)，2<sup>n</sup> 个点上的 n<sup>2</sup> 卷积同样是 O(n<sup>2</sup> · 2<sup>n</sup>)。当 n = 20 时，n<sup>2</sup> · 2<sup>n</sup> / 2 &approx; 2 × 10<sup>8</sup>，配合 <code>unsigned long long</code> 延迟取模在 1 秒内轻松跑完。")],
      [P("验证（内层循环上界）：计算第 k 层 <code>h[k][s]</code> 时只需枚举 p = 0..k，令 q = k - p，共有 (n + 1)(n + 2) / 2 组 (p, q) 配对，比完整的 (n + 1)<sup>2</sup> 少了一半运算量。")])],
    [P("结论：引入 popcount 维度做占位多项式，将 O(3<sup>n</sup>) 的子集卷积降为 O(n<sup>2</sup> · 2<sup>n</sup>)，在 n = 20 时提速超过 15 倍。")],
    cover="覆盖：popcount 等价条件 / 占位多项式 / O(n^2 2^n)",
))

SEC.append(WALK(
    "用法 · 子集卷积模板落地与常数优化",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P6097" target="_blank" rel="noopener">洛谷 P6097【模板】子集卷积</a> <span class="badge diff">省选/NOI-</span> —— 给定 n &le; 20 以及长度 2<sup>n</sup> 的两个整数数组 a, b，计算 c<sub>k</sub> = &Sigma;<sub>i&amp;j=0, i|j=k</sub> a<sub>i</sub>b<sub>j</sub> mod (10<sup>9</sup> + 9)。')],
    [("① 缓存友好布局与延迟取模",
      [C(r'''const int MOD = 1000000009;
// 预先为每个状态 s 存 pop[s]，f[k][s] 采用连续一维数组存储每层
for (int s = 0; s < N; ++s) {
    pop[s] = pop[s >> 1] + (s & 1);
    f[pop[s]][s] = a[s];
    g[pop[s]][s] = b[s];
}
for (int k = 0; k <= n; ++k) {
    fmt_or(f[k], N, 1);
    fmt_or(g[k], N, 1);
}
for (int k = 0; k <= n; ++k) {
    for (int s = 0; s < N; ++s) {
        unsigned long long sum = 0;
        for (int p = 0; p <= k; ++p) {
            sum += 1ULL * f[p][s] * g[k - p][s];
            if (p == 15) sum %= MOD; // 16 次累加 < 16 * 10^18 < ULLONG_MAX
        }
        h[k][s] = (int)(sum % MOD);
    }
    fmt_or(h[k], N, -1);
}''', "子集卷积核心计算与延迟取模")],
      [P("因为 MOD = 10<sup>9</sup> + 9，单次乘积不超过 1.00000002 × 10<sup>18</sup>，<code>unsigned long long</code> 最大值约 1.84 × 10<sup>19</sup>，可以连续累加 16 次而绝不溢出，省去超过 90% 的取模除法指令！注意本题模数是 <b>10<sup>9</sup> + 9</b> 而不是 10<sup>9</sup> + 7 或 998244353。")]),
     ("② 完整可编译程序（洛谷 P6097）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 1000000009;

inline int add(int x, int y) { return x + y >= MOD ? x + y - MOD : x + y; }
inline int sub(int x, int y) { return x - y < 0 ? x - y + MOD : x - y; }

void fmt_or(int* a, int N, int type) {
    for (int len = 1; len < N; len <<= 1)
        for (int i = 0; i < N; i += (len << 1))
            for (int j = 0; j < len; ++j)
                a[i + j + len] = (type == 1) ? add(a[i + j + len], a[i + j])
                                             : sub(a[i + j + len], a[i + j]);
}

static int f[21][1 << 20];
static int g[21][1 << 20];
static int h[21][1 << 20];
static int popc[1 << 20];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    int N = 1 << n;
    for (int s = 1; s < N; ++s) popc[s] = popc[s >> 1] + (s & 1);
    for (int s = 0; s < N; ++s) {
        int x;
        cin >> x;
        f[popc[s]][s] = x;
    }
    for (int s = 0; s < N; ++s) {
        int x;
        cin >> x;
        g[popc[s]][s] = x;
    }
    for (int k = 0; k <= n; ++k) {
        fmt_or(f[k], N, 1);
        fmt_or(g[k], N, 1);
    }
    for (int k = 0; k <= n; ++k) {
        for (int s = 0; s < N; ++s) {
            unsigned long long sum = 0;
            for (int p = 0; p <= k; ++p) {
                sum += 1ULL * f[p][s] * g[k - p][s];
                if (p == 15) sum %= MOD;
            }
            h[k][s] = (int)(sum % MOD);
        }
        fmt_or(h[k], N, -1);
    }
    for (int s = 0; s < N; ++s)
        cout << h[popc[s]][s] << (s + 1 == N ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("静态二维数组 <code>f, g, h</code> 总计 3 × 21 × 2<sup>20</sup> × 4 B &approx; 252 MB（若空间紧缩可滚动复用 <code>h</code> 为一维数组只占 172 MB，逐层算出 <code>h[s]</code> 后立即 <code>fmt_or</code> 并写入 <code>ans[s]</code>）。")])],
    [P("竞赛用法：只要状态转移形如 dp[s] = &Sigma;<sub>t &sube; s</sub> f[t] · g[s \\ t]，且 n 达到 18~20 使 O(3<sup>n</sup>) 枚举子集卡常或超时，即可改用 O(n<sup>2</sup> · 2<sup>n</sup>) 子集卷积；若状态依赖低 popcount 转移到高 popcount，按层 k = 0..n 边算边做 FMT 即可支持在线半在线子集卷积。")],
    cover="覆盖：洛谷 P6097 / 子集卷积模板与卡常",
    tags=["模型：子集卷积", "O(n^2 2^n)", "坑：模数1e9+9与空间估算"],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("FWT / FMT 最容易犯的 4 个错", [
    "<b>错 1（XOR 蝴蝶原地覆盖）：</b>在 <code>fwt_xor</code> 内层循环忘记先把 <code>u = a[i + j], v = a[i + j + len]</code> 存入临时变量，导致 <code>a[i + j + len]</code> 用了新改写的 <code>a[i + j]</code>。",
    "<b>错 2（减法出现负数未加 MOD）：</b>OR / AND / XOR 逆变换都含减法 <code>x - y</code>，在 C++ 中负数取模 <code>% MOD</code> 仍为负，必须写成 <code>(x - y + MOD) % MOD</code> 或手写 <code>sub(x, y)</code>。",
    "<b>错 3（输入值域未先取模或补齐 2 的幂）：</b>当下标最大值为 V 时，FWT 数组长度 N 必须是严格大于 V 的最小 2 的幂（如 V = 10<sup>5</sup> 需取 N = 2<sup>17</sup> = 131072），且若输入系数大于等于 MOD 需先取模，否则 <code>add</code> 的一次减法无法拉回 [0, MOD)。",
    "<b>错 4（子集卷积内存超限）：</b>n = 20 时 <code>int[21][1 &lt;&lt; 20]</code> 单个数组就占 84 MB，开 3 个数组约 252 MB；若题目空间限制为 256 MB 或 128 MB，必须把输出数组 <code>h</code> 降为一维滚动数组 <code>int h[1 &lt;&lt; 20]</code>（单层算完立即逆变换写入 <code>ans[s]</code>）。",
]))

SEC.append(REPRO(
    "独立默写 OR / AND / XOR 三种 FWT 与子集卷积代码，对 n = 8 随机数组用 O(4<sup>n</sup>) 暴力双层循环对拍 500 组。",
    "尝试将子集卷积的二维 <code>h[21][1 &lt;&lt; 20]</code> 改写为一维 <code>h[1 &lt;&lt; 20]</code> 滚动计算，核对内存减少量并确认输出完全一致。",
))

M = MATH("数学补给：沃尔什-哈达玛矩阵与高维前缀和复杂度", [
    P("<b>线性代数视角：</b>设 2×2 变换矩阵为 M，则 n 比特的 FWT 矩阵恰为 n 重克罗内克积 M<sup>&otimes;n</sup>。以 XOR 为例，M = [[1, 1], [1, -1]] 满足 M<sup>2</sup> = 2I，故 (M<sup>&otimes;n</sup>)<sup>2</sup> = 2<sup>n</sup> I，其第 (s, t) 项精确等于 (-1)<sup>popcount(s &amp; t)</sup>。由于 (-1)<sup>pop(s &amp; (i^j))</sup> = (-1)<sup>pop(s &amp; i)</sup> · (-1)<sup>pop(s &amp; j)</sup>，故 XOR 点值乘法严格等价于原数组 XOR 卷积。"),
    P("<b>时间与空间估算：</b>FWT 共 n 层，每层遍历 2<sup>n-1</sup> 对元素，单次变换仅 n · 2<sup>n-1</sup> 次加减。当 n = 20 时，单次 OR-FWT 仅约 1.05 × 10<sup>7</sup> 次加法（约 15 ms）；子集卷积在 n = 20 时总乘加约 2.1 × 10<sup>8</sup> 次，采用延迟取模约耗时 0.3~0.5 s，空间按一维滚动 <code>h</code> 约占 176 MB。"),
])

CHECK = [
    "能不看代码默写出 OR、AND、XOR 三种变换的 2×2 正逆矩阵及对应三层循环实现。",
    "能说明高维前缀和（FMT）与 OR-FWT 的等价关系，以及为何 XOR 逆变换需要模 2 逆元。",
    "能用 popcount 等价条件推导子集卷积，并写出缓存友好、不超内存的 O(n^2 · 2^n) 实现。",
]

CH1 = CH(
    "Binary Table", "CF662C", "提高+/省选-",
    "https://www.luogu.com.cn/problem/CF662C",
    [P("【英文原题简明中文题意】给定一个 n 行 m 列的 01 矩阵（n &le; 20，m &le; 10<sup>5</sup>）。你可以执行任意次操作：每次选择一整行或一整列，将其中的所有 0 变成 1、1 变成 0。求最终整个矩阵中 1 的最少个数。")],
    sample="输入：\n3 4\n0110\n1010\n0111\n\n输出：\n2",
    hint=[
        "n 只有 20，可以把每一列压成一个 n 位二进制数 col[j]；如果固定了要翻转哪些行（记为掩码 r），第 j 列就变成了 col[j] ^ r。",
        "翻转完行之后，每一列独立决定要不要翻列，代价只取决于 popcount(col[j] ^ r) 与 n - popcount(col[j] ^ r) 的较小值——这正是标准 XOR 卷积！",
    ],
    idea=[
        "将矩阵每一列压缩为 0..2<sup>n</sup> - 1 的二进制数，统计每种列形态的出现次数记为数组 cnt[x]。",
        "对任意掩码 s，定义代价数组 cost[s] = min(popcount(s), n - popcount(s))，表示若一列经行翻转后变为 s，再最优选择是否翻该列后最少剩余的 1 的个数。",
        "若选择翻转的行集合为掩码 r，则矩阵总代价为 &Sigma;<sub>x</sub> cnt[x] · cost[x ^ r]。令 k = x ^ r 即 x ^ k = r，上式恰好是 cnt 与 cost 的 XOR 卷积在下标 r 处的值！用一次 XOR-FWT 算出全部 2<sup>n</sup> 种行翻转方案的总代价并取最小值，复杂度 O(n · 2<sup>n</sup> + nm)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

void fwt_xor(vector<long long>& a, int type) {
    int n = (int)a.size();
    for (int len = 1; len < n; len <<= 1)
        for (int i = 0; i < n; i += (len << 1))
            for (int j = 0; j < len; ++j) {
                long long u = a[i + j], v = a[i + j + len];
                a[i + j] = u + v;
                a[i + j + len] = u - v;
                if (type == -1) {
                    a[i + j] >>= 1;
                    a[i + j + len] >>= 1;
                }
            }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<int> col(m, 0);
    for (int i = 0; i < n; ++i) {
        string s;
        cin >> s;
        for (int j = 0; j < m; ++j)
            if (s[j] == '1') col[j] |= (1 << i);
    }
    int N = 1 << n;
    vector<long long> cnt(N, 0), cost(N, 0);
    for (int j = 0; j < m; ++j) cnt[col[j]]++;
    for (int s = 0; s < N; ++s) {
        int pc = __builtin_popcount(s);
        cost[s] = min(pc, n - pc);
    }
    fwt_xor(cnt, 1);
    fwt_xor(cost, 1);
    for (int s = 0; s < N; ++s) cnt[s] *= cost[s];
    fwt_xor(cnt, -1);

    long long ans = (long long)n * m;
    for (int r = 0; r < N; ++r) ans = min(ans, cnt[r]);
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("cnt[col[j]]++", "把 m 列压缩成长度 2^n 的桶数组，消除对列数 m 的依赖。"),
        ("cost[s] = min(pc, n - pc)", "列状态为 s 时，翻或不翻该列能得到的最少 1 个数。"),
        ("a[i + j] >>= 1", "本题不做取模，答案上界 20 × 10^5 = 2 × 10^6，中间乘积不超过 20 × 10^5 × 2^20 ≈ 2 × 10^12 远小于 64 位整型上限，每层右移精确整除无溢出。"),
    ],
    pitfalls=[
        "中间点值相乘时最大可达 <code>m * (n * 2^n)</code> &approx; 2 × 10<sup>12</sup>，数组必须用 <code>long long</code>，用 <code>int</code> 必然溢出。",
        "本题不取模，逆变换可以直接每层 <code>&gt;&gt;= 1</code>（因为每对 (u + v) 与 (u - v) 奇偶性相同必为偶数），注意 C++ 负数右移虽对偶数精确，也可用 <code>/ 2</code> 更稳妥。",
    ],
)

CH2 = CH(
    "[HAOI2015] 按位或", "P3175", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P3175",
    [P("初始有一个数字 0，每秒钟按给定的概率分布 p<sub>0</sub>, p<sub>1</sub>, …, p<sub>2<sup>n</sup>-1</sub> 随机选出一个数 x（n &le; 20，&Sigma; p<sub>i</sub> = 1），将当前数字替换为它与 x 的按位或。求数字首次变为 2<sup>n</sup> - 1 的期望秒数；若永远无法达到则输出 <code>INF</code>。")],
    sample="输入：\n2\n0.25 0.25 0.25 0.25\n\n输出：\n2.6666666667",
    hint=[
        "设 t<sub>k</sub> 为第 k 位首次变成 1 的时刻，题目求的是 E(max(U))，其中 U = {0, 1, …, n - 1}；利用 Min-Max 容斥把它拆成各子集 E(min(S)) 的交替和。",
        "集合 S 中「至少有一位变为 1」的单次成功概率是 1 - &Sigma;<sub>T &sube; U \\ S</sub> p<sub>T</sub>，如何用一次 OR-FWT（高维前缀和）把所有补集的子集和一次性算出来？",
    ],
    idea=[
        "利用 Min-Max 容斥公式：E(max(U)) = &Sigma;<sub>&empty; &ne; S &sube; U</sub> (-1)<sup>|S|-1</sup> E(min(S))，其中 E(min(S)) 是集合 S 中首次有任意一位变为 1 的期望秒数。",
        "单次抽到与 S 无交集的数（即 T &sube; U \\ S）的概率记为 P(U \\ S) = &Sigma;<sub>T &sube; U \\ S</sub> p<sub>T</sub>。于是单次至少命中 S 中一位的概率为 1 - P(U \\ S)，由几何分布得 E(min(S)) = 1 / (1 - P(U \\ S))。",
        "所有掩码的子集和 P(X) = &Sigma;<sub>T &sube; X</sub> p<sub>T</sub> 恰好就是对概率数组 p 做一次正 OR-FWT（高维前缀和 FMT）的结果！若存在某一位在所有 p<sub>i</sub> &gt; 0 的数中均为 0（即对某非空 S 有 1 - P(U \\ S) &le; 10<sup>-10</sup>），则永远无法凑齐所有位，直接输出 <code>INF</code>。复杂度 O(n · 2<sup>n</sup>)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    int N = 1 << n;
    vector<double> p(N);
    int cover = 0;
    for (int i = 0; i < N; ++i) {
        cin >> p[i];
        if (p[i] > 1e-12) cover |= i;
    }
    if (cover != N - 1) {
        cout << "INF\n";
        return 0;
    }
    // 一次正 OR-FWT（高维前缀和 FMT）求出所有掩码的子集概率和
    for (int len = 1; len < N; len <<= 1)
        for (int i = 0; i < N; i += (len << 1))
            for (int j = 0; j < len; ++j)
                p[i + j + len] += p[i + j];

    double ans = 0.0;
    int full = N - 1;
    for (int s = 1; s < N; ++s) {
        double prob = 1.0 - p[full ^ s];
        if (prob < 1e-12) continue;
        if (__builtin_popcount(s) & 1) ans += 1.0 / prob;
        else ans -= 1.0 / prob;
    }
    cout << fixed << setprecision(10) << ans << '\n';
    return 0;
}''',
    explain=[
        ("if (p[i] > 1e-12) cover |= i", "把所有非零概率对应的掩码全部按位或，若不能覆盖全集 N - 1，说明至少有一位永远不会变成 1，直接判 INF。"),
        ("p[i + j + len] += p[i + j]", "原地执行一次正 OR-FWT（FMT），结束后 p[X] 等于所有满足 T ⊆ X 的概率和。"),
        ("double prob = 1.0 - p[full ^ s]", "full ^ s 是集合 s 的补集 U \\ s，1 - p[full ^ s] 即单次操作至少命中 s 中一位的概率，取倒数即 E(min(s))。"),
    ],
    pitfalls=[
        "忘记先特判 <code>INF</code>，当某位永远不可达时 <code>1.0 - p[full ^ s]</code> 为 0，会除零输出 <code>inf</code> 或 <code>nan</code>（注意题目要求大写 <code>INF</code>）。",
        "误把 <code>p[s]</code> 当作补集概率而漏写 <code>full ^ s</code>，或者把 Min-Max 容斥符号 <code>(-1)^(|S|-1)</code> 写反（奇数大小加、偶数大小减）。",
    ],
)

LESSONS = [LESSON(
    57, "快速沃尔什变换（FWT / FMT）",
    "掌握 OR / AND / XOR 三种位运算卷积的 O(n 2^n) 统一迭代 FWT 模板、高维前缀和语义，以及按 popcount 分层的 O(n^2 2^n) 子集卷积。",
    80, ["FWT", "FMT", "位运算卷积", "子集卷积"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：快速沃尔什变换 / 子集卷积", "吕凯风《集合幂级数的性质与应用及其快速算法》"],
)]
