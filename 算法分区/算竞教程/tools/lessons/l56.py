# -*- coding: utf-8 -*-
"""第 56 节 · 快速傅里叶变换（FFT）与快速数论变换（NTT）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("多项式乘法（离散加法卷积）是生成函数、大整数乘法与字符串匹配的核心运算。朴素逐项相乘需要 O(n<sup>2</sup>) 时间，在 n = 10<sup>5</sup> 甚至 10<sup>6</sup> 时必然超时。本节先讲解基于复数单位根的 <b>快速傅里叶变换（FFT）</b>，利用奇偶分治与蝴蝶变换将卷积降到 O(n log n)；再讲解在质数模意义下用原根替代单位根的 <b>快速数论变换（NTT）</b>，实现零浮点误差的精确模运算卷积。"))
SEC.append(Q("卷积加速的核心路径：系数表示 →（正变换 O(n log n)）→ 点值表示 →（逐点相乘 O(n)）→ 乘积点值 →（逆变换 O(n log n)）→ 乘积系数。"))

# ================================================================ 主题 1：FFT（说明 → 推导 → 落地）
SEC.append(INTRO(
    "快速傅里叶变换（FFT）：用单位根在系数与点值间往返",
    what=[
        P("一个 n - 1 次多项式 A(x) = a<sub>0</sub> + a<sub>1</sub>x + … + a<sub>n-1</sub>x<sup>n-1</sup> 有两种等价表示：<b>系数表示</b>（数组 a[0..n-1]）与 <b>点值表示</b>（n 个互异横坐标处的函数值 (x<sub>k</sub>, A(x<sub>k</sub>))）。两个多项式相乘在点值表示下只需逐点相乘 C(x<sub>k</sub>) = A(x<sub>k</sub>) · B(x<sub>k</sub>)，耗时仅 O(n)。"),
        P("<b>离散傅里叶变换（DFT）</b>选取 n 个复数 <b>n 次单位根</b> &omega;<sub>n</sub><sup>k</sup> = cos(2&pi;k/n) + i·sin(2&pi;k/n)（k = 0, 1, …, n - 1）作为求值横坐标；<b>FFT</b> 则是利用单位根的对称性，在 O(n log n) 时间内完成 DFT 及其逆变换 IDFT 的快速算法。"),
    ],
    can=[L([
        "<b>实数/整数多项式卷积</b>：计算 c<sub>k</sub> = &Sigma;<sub>i+j=k</sub> a<sub>i</sub>b<sub>j</sub>，时间复杂度 O(N log N)，空间 O(N)（N 为大于结果项数的最小 2 的幂）；",
        "<b>支持浮点与负系数</b>：可直接求解系数为实数（如概率、物理公式卷积）的问题；",
        "<b>适用边界</b>：受限于 <code>double</code> 的 53 位有效尾数（约 10<sup>15</sup> 精度），当卷积中间值超过 10<sup>14</sup> 时会产生舍入误差，此时需改用 NTT 或拆系数 FFT（MTT）。",
    ])],
    frame=[
        C(r'''struct Cp {
    double x, y;
    Cp(double x = 0, double y = 0) : x(x), y(y) {}
    Cp operator+(const Cp& o) const { return {x + o.x, y + o.y}; }
    Cp operator-(const Cp& o) const { return {x - o.x, y - o.y}; }
    Cp operator*(const Cp& o) const { return {x * o.x - y * o.y, x * o.y + y * o.x}; }
};
void init_rev(int lim, vector<int>& rev);      // 预处理位逆序下标
void fft(vector<Cp>& a, int lim, int type);    // type=1 正变换(DFT), type=-1 逆变换(IDFT)''', "FFT 最小核心接口"),
        T(["核心要素", "定义与作用"], [
            ["补齐长度 lim", "满足 lim &ge; n + m + 1 的最小 2 的幂（lim = 1 &lt;&lt; bit），保证每次分治都能对半拆分"],
            ["单位根 &omega;<sub>n</sub><sup>k</sup>", "复平面单位圆上的 n 等分点，满足 (&omega;<sub>n</sub><sup>k</sup>)<sup>n</sup> = 1"],
            ["位逆序 rev[i]", "下标 i 的 bit 位二进制翻转结果，用于在迭代 FFT 前把元素一次性排到分治叶子顺序"],
            ["方向标记 type", "type = 1 做 DFT（辐角 +2&pi;/L）；type = -1 做 IDFT（辐角 -2&pi;/L，末了除以 lim）"],
        ]),
        DIAG("btree", cap="长度 4 的多项式按奇偶下标分治与位逆序叶子顺序",
             root={
                 "t": "原序列 [0, 1, 2, 3]", "cells": ["a0", "a1", "a2", "a3"],
                 "kids": [
                     {"t": "偶下标 A0", "e": "偶", "cells": ["a0", "a2"],
                      "kids": [
                          {"t": "rev[0]=0", "e": "偶", "cells": ["a0"]},
                          {"t": "rev[1]=2", "e": "奇", "cells": ["a2"]},
                      ]},
                     {"t": "奇下标 A1", "e": "奇", "cells": ["a1", "a3"],
                      "kids": [
                          {"t": "rev[2]=1", "e": "偶", "cells": ["a1"]},
                          {"t": "rev[3]=3", "e": "奇", "cells": ["a3"]},
                      ]},
                 ],
             },
             note="分治最底层叶子顺序 [a0, a2, a1, a3] 恰为二进制位翻转：00→00, 01→10, 10→01, 11→11"),
    ],
    cover="覆盖：FFT 概念 / 单位根 / 位逆序框架",
    think=[
        ("为什么 FFT 必须把数组长度补齐到大于等于 n + m + 1 的最小 2 的幂 lim，直接补到 max(n, m) + 1 行不行？",
         "结论：不行，至少要大于等于 n + m + 1 且必须是 2 的幂。理由：n 次与 m 次多项式的乘积是 n + m 次，共有 n + m + 1 个系数，点值表示必须至少取 n + m + 1 个点才能唯一还原；否则结果会发生循环卷积混叠（高位系数折叠回低位）。同时迭代蝴蝶变换每层把区间对半合并，需要长度能被 2 整除到底。常见错路：只按 max(n, m) 补齐，或者数组开小只开了 2n 而非 4n（当 n + m 略超 2<sup>k</sup> 时 lim 会跳到 2<sup>k+1</sup>）。"),
    ],
))

SEC.append(DERIVE(
    "FFT 核心推导：奇偶折半、蝴蝶操作与共轭逆变换",
    [P("问题：已知 n 个普通横坐标上的求值（即便用霍纳法则）仍需 O(n<sup>2</sup>) 时间，插值还原系数（拉格朗日插值）同样是 O(n<sup>2</sup>)。为什么换成 n 次单位根就能双双降到 O(n log n)？")],
    [("① 奇偶拆分与蝴蝶公式（折半 + 消去引理）",
      [P("设 n 为 2 的幂，将 A(x) 按下标奇偶拆成两个 n/2 项多项式：A(x) = A<sub>0</sub>(x<sup>2</sup>) + x · A<sub>1</sub>(x<sup>2</sup>)。单位根满足两条关键性质：<b>消去引理</b> &omega;<sub>n</sub><sup>2k</sup> = &omega;<sub>n/2</sub><sup>k</sup> 与 <b>折半引理</b> &omega;<sub>n</sub><sup>k + n/2</sup> = -&omega;<sub>n</sub><sup>k</sup>。"),
       P("对 0 &le; k &lt; n/2，同时代入 &omega;<sub>n</sub><sup>k</sup> 和 &omega;<sub>n</sub><sup>k + n/2</sup>，两处横坐标的平方完全相同，都是 &omega;<sub>n/2</sub><sup>k</sup>！于是得到 <b>蝴蝶变换</b>："),
       L(["A(&omega;<sub>n</sub><sup>k</sup>) = A<sub>0</sub>(&omega;<sub>n/2</sub><sup>k</sup>) + &omega;<sub>n</sub><sup>k</sup> · A<sub>1</sub>(&omega;<sub>n/2</sub><sup>k</sup>)",
          "A(&omega;<sub>n</sub><sup>k+n/2</sup>) = A<sub>0</sub>(&omega;<sub>n/2</sub><sup>k</sup>) - &omega;<sub>n</sub><sup>k</sup> · A<sub>1</sub>(&omega;<sub>n/2</sub><sup>k</sup>)"])],
      [P("验证（n = 4，A(x) = 1 + 2x + 3x<sup>2</sup> + 4x<sup>3</sup>）：A<sub>0</sub>(y) = 1 + 3y，A<sub>1</sub>(y) = 2 + 4y。在 y = &omega;<sub>2</sub><sup>0</sup> = 1 处 A<sub>0</sub>(1) = 4、A<sub>1</sub>(1) = 6，于是 A(1) = 4 + 1·6 = 10，A(-1) = 4 - 1·6 = -2，与直接代入一致。递归规模减半且每层线性合并，T(n) = 2T(n/2) + O(n) = O(n log n)。")]),
     ("② 位逆序置换消除递归",
      [P("递归版 FFT 每次都要开辟临时数组拆分奇偶，常数大且易爆栈。观察上面长度 4 的分治树：每层按当前最低位决定去左子树（偶）还是右子树（奇），因此递归最深处位置 i 存放的元素下标，恰为 i 的二进制位反转 <code>rev[i]</code>。"),
       P("递推求法：把 i 的最低位移走看 <code>i &gt;&gt; 1</code>，其翻转结果右移一位即可得低 bit - 1 位，再把 i 原来的最低位放到最高位：<code>rev[i] = (rev[i &gt;&gt; 1] &gt;&gt; 1) | ((i &amp; 1) ? (lim &gt;&gt; 1) : 0)</code>。先对所有 <code>i &lt; rev[i]</code> 交换 <code>a[i]</code> 与 <code>a[rev[i]]</code>，再自底向上按半长 <code>mid = 1, 2, 4, …, lim/2</code> 迭代合并。")],
      [P("验证（lim = 8，bit = 3）：i = 3 = (011)<sub>2</sub>，<code>rev[3 &gt;&gt; 1] = rev[1] = 4 = (100)<sub>2</sub></code>，右移得 (010)<sub>2</sub> = 2，最低位为 1 补最高位 4，得 <code>rev[3] = 6 = (110)<sub>2</sub></code>，精确翻转。")]),
     ("③ IDFT 逆变换：共轭单位根与正交性",
      [P("设 y<sub>k</sub> = A(&omega;<sub>n</sub><sup>k</sup>) 为点值数组。将 y 当作系数，代入共轭单位根 &omega;<sub>n</sub><sup>-j</sup> 并除以 n，展开求和："),
       P("(1/n) &Sigma;<sub>k=0..n-1</sub> y<sub>k</sub> (&omega;<sub>n</sub><sup>-j</sup>)<sup>k</sup> = (1/n) &Sigma;<sub>p=0..n-1</sub> a<sub>p</sub> &Sigma;<sub>k=0..n-1</sub> (&omega;<sub>n</sub><sup>p-j</sup>)<sup>k</sup>。"),
       P("当 p = j 时内层和为 n；当 p &ne; j 时，设 z = &omega;<sub>n</sub><sup>p-j</sup> &ne; 1，由等比数列求和得 (z<sup>n</sup> - 1) / (z - 1) = 0。因此整个和式精确等于 a<sub>j</sub>。")],
      [P("验证：只需把 DFT 中旋转因子的虚部取反（<code>type = -1</code>，即 sin 项取负号），跑完全相同的蝴蝶循环，最后把所有项实部除以 <code>lim</code>，即可还原全部系数。")])],
    [P("结论：迭代版 FFT 用位逆序预处理 + 自底向上蝴蝶合并，在 O(N log N) 时间、O(N) 原地空间内同时完成 DFT 与 IDFT。")],
    cover="覆盖：奇偶分治 / 位逆序 / IDFT 正交性",
    think=[
        ("蝴蝶变换内层循环中，如果不把 u = a[j + k] 和 t = w * a[j + k + mid] 暂存到局部变量，而是先改写 a[j + k] 再算 a[j + k + mid]，会发生什么？",
         "结论：结果完全错误（WA）。理由：蝴蝶操作的两个输出都需要读取原来的 a[j + k] 和 a[j + k + mid]；若先执行 a[j + k] = a[j + k] + w * a[j + k + mid]，再执行 a[j + k + mid] = a[j + k] - w * a[j + k + mid]，后者读到的已是更新后的 a[j + k]，算出的结果退化成了原来的 a[j + k] 而非 u - t。常见错路：试图省变量直接原地覆写，或忘记把旋转因子 w 更新为 w = w * wn。"),
    ],
))

SEC.append(WALK(
    "FFT 落地：迭代蝴蝶变换与三次变两次优化",
    [P('例题 · 【模板】多项式乘法（FFT）· <a href="https://www.luogu.com.cn/problem/P3803" target="_blank" rel="noopener">洛谷 P3803</a> <span class="badge diff">提高+/省选-</span> —— 给定 n 次与 m 次多项式的系数（n, m &le; 10<sup>6</sup>，系数为 0~9 的整数），求乘积多项式 C(x) = A(x)B(x) 的 n + m + 1 个系数。')],
    [("① 迭代蝴蝶变换主函数",
      [C(r'''void fft(vector<Cp>& a, int lim, int type, const vector<int>& rev) {
    for (int i = 0; i < lim; ++i)
        if (i < rev[i]) swap(a[i], a[rev[i]]);
    for (int mid = 1; mid < lim; mid <<= 1) {
        Cp wn(cos(PI / mid), type * sin(PI / mid));
        for (int j = 0; j < lim; j += (mid << 1)) {
            Cp w(1, 0);
            for (int k = 0; k < mid; ++k, w = w * wn) {
                Cp u = a[j + k], t = w * a[j + k + mid];
                a[j + k] = u + t;
                a[j + k + mid] = u - t;
            }
        }
    }
}''', "迭代 FFT 核心函数"),
       DIAG("flow", cap="多项式乘法 FFT 完整执行流程", items=[
           "读入 A[0..n], B[0..m]，计算最小 2 的幂 lim >= n + m + 1",
           {"c": "rev[i] = (rev[i>>1]>>1) | ((i&1)?lim>>1:0);", "t": "预处理位逆序数组 rev"},
           {"c": "fft(P, lim, 1, rev);", "t": "将系数转为单位根点值表示"},
           {"c": "P[i] = P[i] * P[i];", "t": "点值逐点相乘（三次变两次优化）"},
           {"c": "fft(P, lim, -1, rev);", "t": "逆变换还原系数，取虚部 / (2*lim) 四舍五入"},
       ])],
      [P("注意 <code>i &lt; rev[i]</code> 保证每对互逆下标只交换一次；若写成 <code>i != rev[i]</code> 会交换两次等于白换。当前合并区间长度是 <code>2 * mid</code>，故主单位根辐角为 <code>2&pi; / (2 * mid) = &pi; / mid</code>。")]),
     ("② 三次变两次优化技巧",
      [C(r'''// 构造 P(x) = A(x) + i * B(x)
// 则 P(x)^2 = (A(x)^2 - B(x)^2) + i * (2 * A(x) * B(x))
for (int i = 0; i <= n; ++i) cin >> P[i].x;
for (int i = 0; i <= m; ++i) cin >> P[i].y;
fft(P, lim, 1, rev);
for (int i = 0; i < lim; ++i) P[i] = P[i] * P[i];
fft(P, lim, -1, rev);
for (int i = 0; i <= n + m; ++i)
    cout << (long long)(P[i].y / (2.0 * lim) + 0.5) << (i == n + m ? '\n' : ' ');''', "三次变两次优化")],
      [P("常规做法需对 A、B 各做一次 DFT 再做一次 IDFT（共 3 次 FFT）；当 A、B 均为实系数时，把 B 放入虚部构造复多项式 P，只需 1 次 DFT + 1 次 IDFT，速度直接提升约 1/3，且节省一半内存。")]),
     ("③ 完整可编译程序（洛谷 P3803）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double PI = acos(-1.0);

struct Cp {
    double x, y;
    Cp(double x = 0, double y = 0) : x(x), y(y) {}
    Cp operator+(const Cp& o) const { return {x + o.x, y + o.y}; }
    Cp operator-(const Cp& o) const { return {x - o.x, y - o.y}; }
    Cp operator*(const Cp& o) const { return {x * o.x - y * o.y, x * o.y + y * o.x}; }
};

void fft(vector<Cp>& a, int lim, int type, const vector<int>& rev) {
    for (int i = 0; i < lim; ++i)
        if (i < rev[i]) swap(a[i], a[rev[i]]);
    for (int mid = 1; mid < lim; mid <<= 1) {
        Cp wn(cos(PI / mid), type * sin(PI / mid));
        for (int j = 0; j < lim; j += (mid << 1)) {
            Cp w(1, 0);
            for (int k = 0; k < mid; ++k, w = w * wn) {
                Cp u = a[j + k], t = w * a[j + k + mid];
                a[j + k] = u + t;
                a[j + k + mid] = u - t;
            }
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    int lim = 1, bit = 0;
    while (lim <= n + m) lim <<= 1, ++bit;
    vector<int> rev(lim);
    for (int i = 0; i < lim; ++i)
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) << (bit - 1));
    vector<Cp> P(lim);
    for (int i = 0; i <= n; ++i) cin >> P[i].x;
    for (int i = 0; i <= m; ++i) cin >> P[i].y;
    fft(P, lim, 1, rev);
    for (int i = 0; i < lim; ++i) P[i] = P[i] * P[i];
    fft(P, lim, -1, rev);
    for (int i = 0; i <= n + m; ++i)
        cout << (long long)(P[i].y / (2.0 * lim) + 0.5) << (i == n + m ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("对于 n = m = 10<sup>6</sup>，lim = 2<sup>21</sup> = 2097152，单组测试约耗时 0.35 秒，内存约 40 MB。注意 <code>vector&lt;Cp&gt;</code> 手写复数结构体比 <code>std::complex&lt;double&gt;</code> 快 1.5~2 倍（避开了标准库对 NaN/Inf 的额外判断）。")])],
    [P("竞赛用法：凡看到形如 c<sub>k</sub> = &Sigma; a<sub>i</sub>b<sub>k-i</sub> 的加法卷积或差值卷积（通过翻转一个数组转为和卷积），且涉及实数或非 NTT 友好模数时，首选迭代 FFT。若乘积系数值域不大（&le; 10<sup>14</sup>），三次变两次优化既省时又省内存。")],
    cover="覆盖：洛谷 P3803 / 迭代 FFT 模板",
    tags=["模型：多项式卷积", "O(N log N)", "坑：lim补齐与四舍五入"],
    think=[
        ("逆变换还原非负整数系数时，为什么必须加 0.5 再强转 long long（若系数可能为负应使用 llround），直接强转 (long long) 会出什么问题？",
         "结论：直接强转会因为浮点微弱负偏差导致向下截断少 1（WA）。理由：三角函数与多次浮点乘加会引入 10<sup>-12</sup> 量级的舍入误差，理论值为整数 5 的系数实际算出可能是 4.999999999998，直接强转 (long long) 会截断成 4。加 0.5 后变为 5.499999… 再截断才能准确还原为 5。常见错路：对含负系数的多项式也盲目写 + 0.5，负数的 -4.9999 加 0.5 会截断成 -4 而非 -5，有负数时应统一使用标准库 llround()。")
    ],
))

# ================================================================ 主题 2：NTT（说明 → 推导 → 落地）
SEC.append(INTRO(
    "快速数论变换（NTT）：用质数原根替代单位根实现零误差卷积",
    what=[
        P("在组合计数、生成函数与模意义多项式运算中，题目通常要求答案对特定质数取模，且中间系数可能达到 10<sup>18</sup> 以上，此时 FFT 的浮点精度彻底崩溃。<b>NTT（Number Theoretic Transform）</b>将复平面上的单位根 &omega;<sub>n</sub> 替换为模质数 p 意义下的 <b>原根幂</b> g<sub>n</sub> = g<sup>(p-1)/n</sup> mod p，全程仅使用整数加减乘取模，完全消除精度误差。"),
    ],
    can=[L([
        "<b>零误差精确卷积</b>：模 p = c · 2<sup>k</sup> + 1 下，支持长度不超过 2<sup>k</sup> 的任意多项式乘法，时间 O(N log N)；",
        "<b>多项式全家桶基石</b>：多项式求逆、ln、exp、开根、分治 NTT 等高阶算法全部建立在 NTT 之上；",
        "<b>适用边界</b>：仅直接适用于「NTT 友好质数」（p - 1 含足够大的 2 的幂因子）；若模数任意（如 10<sup>9</sup> + 7），需采用三模数 NTT + CRT 合并或拆系数 FFT（MTT）。",
    ])],
    frame=[
        T(["常用 NTT 质数 p", "分解式 c · 2<sup>k</sup> + 1", "原根 g", "最大支持长度 2<sup>k</sup>"], [
            ["998244353（最常用）", "119 × 2<sup>23</sup> + 1", "3", "2<sup>23</sup> = 8,388,608"],
            ["1004535809", "479 × 2<sup>21</sup> + 1", "3", "2<sup>21</sup> = 2,097,152"],
            ["469762049", "7 × 2<sup>26</sup> + 1", "3", "2<sup>26</sup> = 67,108,864"],
            ["167772161", "5 × 2<sup>25</sup> + 1", "3", "2<sup>25</sup> = 33,554,432"],
        ]),
        C(r'''const int MOD = 998244353, G = 3, Gi = 332748118; // Gi = inv(3) mod MOD
// 只需把 FFT 中的 wn = Cp(cos, sin) 替换为：
long long wn = qpow(type == 1 ? G : Gi, (MOD - 1) / (mid << 1));
// 逆变换末尾乘以 qpow(lim, MOD - 2) 即可还原系数''', "NTT 与 FFT 的核心差异"),
        DIAG("compare", cap="FFT（复数单位根）vs NTT（模 998244353 原根 3）",
             left=("FFT（复数浮点）", [
                 "单位根：cos(2π/L) + i·sin(2π/L)",
                 "适用：实数系数、高精度小值域卷积",
                 "瓶颈：double 仅 53 位尾数，值域 > 10^14 掉精度",
                 "常数：涉及三角函数与浮点乘，可做三次变两次",
             ]),
             right=("NTT（模意义原根）", [
                 "原根幂：3^((p-1)/L) mod 998244353",
                 "适用：组合计数、模 998244353 多项式全家桶",
                 "优势：纯整数运算，零精度误差，支持嵌套倍增",
                 "限制：要求 (p-1) 含足够高的 2 次幂因子",
             ])),
    ],
    cover="覆盖：NTT 概念 / 常用模数表 / FFT vs NTT 对比",
    think=[
        ("如果题目要求对 10^9 + 7 取模，能不能直接把 NTT 模板里的 MOD 改成 1000000007、G 改成 5 来跑？",
         "结论：绝对不能。理由：10^9 + 7 - 1 = 1000000006 = 2 × 500000003，其质因数分解中因子 2 的幂次只有 2^1 = 2，连长度为 4 的 NTT 都无法整除 (p - 1)，导致根本不存在 4 次及以上的模意义单位根。常见错路：只检查了 5 是 10^9 + 7 的原根就套用 NTT，结果 (MOD - 1) / (mid << 1) 发生整数截断，输出全是乱码。正确做法：对 10^9 + 7 卷积需使用三模数 NTT + 中国剩余定理（CRT）合并，或把系数按 2^15 拆成高低两部分做拆系数 FFT（MTT）。"),
    ],
))

SEC.append(DERIVE(
    "NTT 代数依据：为什么原根幂能无缝替代复数单位根",
    [P("问题：FFT 的正确性完全依赖复数单位根的四条引理（互异性、消去引理、折半引理、求和引理）。在模质数 p 的剩余系中，凭什么 g<sub>n</sub> = g<sup>(p-1)/n</sup> mod p 也能满足这四条性质？")],
    [("① 阶与消去、折半引理",
      [P("因为 g 是质数 p 的原根，g 模 p 的最小正周期（阶）恰好为 &varphi;(p) = p - 1。当 n = 2<sup>t</sup> 整除 p - 1 时，记 g<sub>n</sub> = g<sup>(p-1)/n</sup> mod p，其阶恰为 n，从而 g<sub>n</sub><sup>0</sup>, g<sub>n</sub><sup>1</sup>, …, g<sub>n</sub><sup>n-1</sup> 模 p 两两互异。"),
       P("进一步地，g<sub>n</sub><sup>2k</sup> = g<sup>(p-1)/(n/2) · k</sup> = g<sub>n/2</sub><sup>k</sup>（消去引理）；而 (g<sub>n</sub><sup>n/2</sup>)<sup>2</sup> &equiv; g<sup>p-1</sup> &equiv; 1 (mod p)，又因阶为 n 故 g<sub>n</sub><sup>n/2</sup> &ne; 1，质数模下 x<sup>2</sup> &equiv; 1 只有 &plusmn;1 两解，必有 g<sub>n</sub><sup>n/2</sup> &equiv; -1 (mod p)（折半引理）。")],
      [P("验证（p = 17 = 1 × 2<sup>4</sup> + 1，原根 g = 3，n = 4）：g<sub>4</sub> = 3<sup>16/4</sup> = 81 &equiv; 13 (mod 17)。检验 g<sub>4</sub><sup>2</sup> = 169 &equiv; 16 &equiv; -1 (mod 17)，四个幂次为 1, 13, 16, 4 两两互异。")]),
     ("② 求和引理与逆变换缩放",
      [P("对任意 1 &le; k &lt; n，因为 g<sub>n</sub><sup>k</sup> &not;&equiv; 1 (mod p) 且 p 为质数，(g<sub>n</sub><sup>k</sup> - 1) 存在逆元，于是等比数列求和 &Sigma;<sub>j=0..n-1</sub> (g<sub>n</sub><sup>k</sup>)<sup>j</sup> &equiv; ((g<sub>n</sub><sup>n</sup>)<sup>k</sup> - 1) / (g<sub>n</sub><sup>k</sup> - 1) &equiv; 0 (mod p)。"),
       P("在逆变换 INTT 中，将 g 换成其模逆元 g<sup>-1</sup> mod p（对 p = 998244353, g = 3，g<sup>-1</sup> = 332748118），最后每项乘以 n 的模逆元 n<sup>-1</sup> mod p，即可精确还原模 p 下的全部系数。")],
      [P("验证（p = 17, n = 4, k = 1）：1 + 13 + 16 + 4 = 34 &equiv; 0 (mod 17)；逆变换用 g<sup>-1</sup> = 3<sup>-1</sup> &equiv; 6 (mod 17)，最终每项乘 4<sup>-1</sup> &equiv; 13 (mod 17) 精确恢复原多项式。")])],
    [P("结论：只要质数 p = c · 2<sup>k</sup> + 1 满足 lim &le; 2<sup>k</sup>，用 g<sub>L</sub> = g<sup>(p-1)/L</sup> 替代复数单位根即可直接复用迭代蝴蝶框架，达到 O(N log N) 且零精度损失。")],
    cover="覆盖：原根阶 / 折半与求和引理 / INTT",
))

SEC.append(WALK(
    "用法 · NTT 零误差卷积模板：模 998244353 多项式乘法",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3803" target="_blank" rel="noopener">洛谷 P3803【模板】多项式乘法</a> <span class="badge diff">提高+/省选-</span> —— 同样是 n, m &le; 10<sup>6</sup>、系数 0~9 的多项式乘法，乘积系数上限为 9 × 9 × 10<sup>6</sup> &lt; 998244353，可直接用 NTT 零误差求解，并作为后续多项式全家桶的标准底层板子。')],
    [("① 模意义蝴蝶变换与逆变换缩放",
      [C(r'''void ntt(vector<int>& a, int lim, int type, const vector<int>& rev) {
    for (int i = 0; i < lim; ++i)
        if (i < rev[i]) swap(a[i], a[rev[i]]);
    for (int mid = 1; mid < lim; mid <<= 1) {
        long long wn = qpow(type == 1 ? G : Gi, (MOD - 1) / (mid << 1));
        for (int j = 0; j < lim; j += (mid << 1)) {
            long long w = 1;
            for (int k = 0; k < mid; ++k, w = w * wn % MOD) {
                int x = a[j + k], y = (int)(w * a[j + k + mid] % MOD);
                a[j + k] = x + y >= MOD ? x + y - MOD : x + y;
                a[j + k + mid] = x - y < 0 ? x - y + MOD : x - y;
            }
        }
    }
    if (type == -1) {
        long long inv_lim = qpow(lim, MOD - 2);
        for (int i = 0; i < lim; ++i) a[i] = (int)(a[i] * inv_lim % MOD);
    }
}''', "迭代 NTT 核心函数")],
      [P("加减法用条件减/加 <code>MOD</code> 代替取模运算符 <code>%</code>，能显著降低大数组蝴蝶循环的常数；逆变换 <code>type == -1</code> 时直接在函数尾部统一乘 <code>inv_lim</code>，调用方不易遗漏。")]),
     ("② 完整可编译程序（NTT 版 P3803）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 998244353;
const int G = 3;
const int Gi = 332748118;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

void ntt(vector<int>& a, int lim, int type, const vector<int>& rev) {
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

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    int lim = 1, bit = 0;
    while (lim <= n + m) lim <<= 1, ++bit;
    vector<int> rev(lim);
    for (int i = 0; i < lim; ++i)
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) << (bit - 1));
    vector<int> a(lim), b(lim);
    for (int i = 0; i <= n; ++i) cin >> a[i];
    for (int i = 0; i <= m; ++i) cin >> b[i];
    ntt(a, lim, 1, rev);
    ntt(b, lim, 1, rev);
    for (int i = 0; i < lim; ++i) a[i] = (int)(1LL * a[i] * b[i] % MOD);
    ntt(a, lim, -1, rev);
    for (int i = 0; i <= n + m; ++i)
        cout << a[i] << (i == n + m ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("NTT 需要分别对 a、b 做正变换再逆变换（共 3 次 NTT），因为整数模系下没有实部/虚部可复用。当题目未要求取模但结果最大值严格小于 998244353 时，直接用 NTT 也往往比浮点 FFT 更稳妥。")])],
    [P("竞赛用法：凡看到模 998244353 的多项式/组合计数卷积，一律直接上 NTT。若多组数据或多次卷积，可预处理各层的单位根表以把 NTT 常数再砍掉一半。")],
    cover="覆盖：NTT 零误差模板 / 模 998244353",
    tags=["模型：模意义卷积", "O(N log N)", "坑：乘法溢出与原根逆元"],
    think=[
        ("在 NTT 蝴蝶变换中，为什么要在最外层枚举 mid 时只算一次 wn = qpow(...)，而不能在内层循环里每次算 w = qpow(wn, k)？",
         "结论：内层调用快速幂会把时间复杂度从 O(N log N) 劣化到 O(N log^2 N)，且大常数下极易 TLE。理由：最内层循环共执行 (N/2) log N 次，每次只需一次普通乘法 w = w * wn % MOD 即可递推出下一个旋转因子；若改成快速幂，每次增加约 30 次取模乘法，总运算量暴增数十倍。常见错路：担心累乘溢出或精度漂移而在 NTT 中用快速幂——NTT 是精确整数模运算，只要用 64 位整数 1LL * w * wn % MOD 就绝无误差也绝无溢出。"),
    ],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("FFT / NTT 最容易犯的 4 个错", [
    "<b>错 1（数组开小导致 RE）：</b>多项式次数和为 n + m 时，补齐后的 <code>lim</code> 可能是大于 n + m 的最小 2 的幂，最坏接近 <code>2 * (n + m)</code>，因此当 n, m &le; 10<sup>6</sup> 时，<code>lim</code> 可达 2<sup>21</sup> = 2097152，静态数组必须开到 <code>4 * N</code> 级别。",
    "<b>错 2（位逆序交换两次）：</b><code>for (int i = 0; i &lt; lim; ++i) if (i &lt; rev[i]) swap(a[i], a[rev[i]]);</code> 漏写 <code>i &lt; rev[i]</code> 会把每个位置换过去又换回来，结果全错。",
    "<b>错 3（NTT 32 位乘法溢出）：</b><code>w * a[j + k + mid] % MOD</code> 若 <code>w</code> 与数组元素均为 <code>int</code>，乘积可达 10<sup>18</sup> 必然溢出 32 位有符号整数，务必用 <code>long long</code> 或 <code>1LL *</code> 强转后再取模。",
    "<b>错 4（反复调用未清零高位）：</b>多项式倍增或多组测试复用全局数组时，旧数据残留在 <code>[n + 1, lim - 1]</code> 高位会污染点值，每次变换前必须把有效次数之外的位置清零。",
]))

SEC.append(REPRO(
    "关掉页面独立默写迭代 FFT 与 NTT 模板，随机生成 n, m &le; 500 的多项式与 O(nm) 暴力乘法对拍 1000 组，确认每位系数完全一致。",
    "尝试将 FFT 的 <code>lim</code> 故意改成不满足 <code>lim &gt; n + m</code>（例如只补到 <code>n + 1</code>），观察输出系数如何发生高位折叠（循环卷积效应），加深对点值数量下限的理解。",
))

M = MATH("数学补给：FFT/NTT 复杂度主定理与精度/空间上界", [
    P("<b>时间复杂度：</b>设补齐后的长度为 N = 2<sup>k</sup>。迭代蝴蝶变换共有 k = log<sub>2</sub> N 层，每层遍历 N / 2 对蝴蝶操作，单次蝴蝶仅含 1 次乘法与 2 次加减，总操作次数严格为 (N / 2) log<sub>2</sub> N 次复数/模意义乘法。对于 N = 2<sup>21</sup> &approx; 2.1 × 10<sup>6</sup>，单次 FFT/NTT 仅约 2.2 × 10<sup>7</sup> 次基本乘法，完全满足 1 秒时限。"),
    P("<b>精度与内存估算：</b>在 IEEE 754 <code>double</code>（53 位有效尾数，最大精确整数 2<sup>53</sup> &approx; 9 × 10<sup>15</sup>）下，若多项式长度 N = 10<sup>6</sup>、单系数上限 M，卷积结果上限为 N·M<sup>2</sup>；考虑到多轮蝴蝶累计舍入误差约 O(log N) 倍机器精度，一般要求 N·M<sup>2</sup> &le; 10<sup>14</sup>（即 M &le; 10<sup>4</sup>）才可放心直接用 <code>double</code> FFT；超过此值需拆系数或换 NTT。空间方面，一个 <code>Cp</code> 占 16 字节，<code>lim = 2<sup>21</sup></code> 时单数组占 32 MB；NTT 用 <code>int</code> 存系数，同长度仅占 8 MB。"),
])

CHECK = [
    "能口述多项式系数表示与点值表示的转换流程，并解释为何必须补齐到大于等于 n + m + 1 的 2 的幂。",
    "能独立推导出蝴蝶公式 u &plusmn; w · t 以及位逆序递推式 rev[i]，并手写无 bug 的迭代 FFT 与 NTT。",
    "看到大整数乘法、差值卷积（下标差为定值）或模 998244353 计数卷积时，能迅速完成多项式建模并正确选型 FFT / NTT。",
]

CH1 = CH(
    "【模板】高精度乘法 | A*B Problem 升级版", "P1919", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P1919",
    [P("给定两个正整数 A、B（每个数的十进制位数不超过 10<sup>6</sup>），求 A × B 的精确十进制结果。")],
    sample="输入：\n12\n12\n\n输出：\n144",
    hint=[
        "把十进制数从低位到高位看作多项式在 x = 10 处的取值：A = &Sigma; a<sub>i</sub> · 10<sup>i</sup>。",
        "多项式卷积后每位系数最大不超过 9 × 9 × 10<sup>6</sup> = 8.1 × 10<sup>7</sup>，远小于 998244353，选 NTT 还是 FFT 更稳？",
    ],
    idea=[
        "将字符串 A、B 倒序读入系数数组 a[0..n-1]、b[0..m-1]，使下标 i 对应 10<sup>i</sup> 位。",
        "因为未进位时卷积每一位最大不超过 8.1 × 10<sup>7</sup> &lt; 998244353，直接使用模 998244353 的 NTT 做多项式乘法即可获得完全精确的未进位系数 c[k]，零浮点误差。",
        "从低位到高位线性扫描 c[k] 统一处理十进制进位（carry），最后去掉前导零逆序输出。总复杂度 O(L log L)，其中 L 为位数之和。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 998244353;
const int G = 3;
const int Gi = 332748118;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

void ntt(vector<int>& a, int lim, int type, const vector<int>& rev) {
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

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s1, s2;
    if (!(cin >> s1 >> s2)) return 0;
    int n = (int)s1.size(), m = (int)s2.size();
    int lim = 1, bit = 0;
    while (lim < n + m) lim <<= 1, ++bit;
    vector<int> rev(lim);
    for (int i = 0; i < lim; ++i)
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) << (bit - 1));
    vector<int> a(lim), b(lim);
    for (int i = 0; i < n; ++i) a[i] = s1[n - 1 - i] - '0';
    for (int i = 0; i < m; ++i) b[i] = s2[m - 1 - i] - '0';
    ntt(a, lim, 1, rev);
    ntt(b, lim, 1, rev);
    for (int i = 0; i < lim; ++i) a[i] = (int)(1LL * a[i] * b[i] % MOD);
    ntt(a, lim, -1, rev);

    vector<int> ans;
    ans.reserve(n + m + 2);
    long long carry = 0;
    for (int i = 0; i < n + m - 1 || carry; ++i) {
        long long cur = carry + (i < lim ? a[i] : 0);
        ans.push_back((int)(cur % 10));
        carry = cur / 10;
    }
    while (ans.size() > 1 && ans.back() == 0) ans.pop_back();
    for (int i = (int)ans.size() - 1; i >= 0; --i) cout << ans[i];
    cout << '\n';
    return 0;
}''',
    explain=[
        ("a[i] = s1[n - 1 - i] - '0'", "把字符串最低位放到下标 0，使多项式指数与十进制权位 10^i 一一对应。"),
        ("while (lim < n + m)", "两个 n 位与 m 位数相乘的未进位多项式共有 n + m - 1 项，lim 只需严格大于等于 n + m 即可。"),
        ("while (ans.size() > 1 && ans.back() == 0)", "去除结果前导零，同时保证乘积为 0 时至少保留一个 '0'。"),
    ],
    pitfalls=[
        "忘记处理进位超出 n + m - 1 项的情况（例如 99 × 99 = 9801 产生新的最高位），循环条件必须带 <code>|| carry</code>。",
        "若改用压位（如压 4 位万进制），单系数上限达 10<sup>4</sup>，卷积值可达 10<sup>14</sup>，既会超出 998244353 也会逼近 double 精度极限，不压位直接跑 NTT 最安全。",
    ],
)

CH2 = CH(
    "[ZJOI2014] 力", "P3338", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P3338",
    [P("给定 n 个实数 q<sub>1</sub>, q<sub>2</sub>, …, q<sub>n</sub>（n &le; 10<sup>5</sup>），对每个 j = 1..n 计算 E<sub>j</sub> = &Sigma;<sub>i &lt; j</sub> q<sub>i</sub> / (j - i)<sup>2</sup> - &Sigma;<sub>i &gt; j</sub> q<sub>i</sub> / (j - i)<sup>2</sup>，输出每个 E<sub>j</sub>（误差不超过 10<sup>-2</sup>）。")],
    sample="输入：\n5\n4006373.885184\n15375036.435759\n1717456.469144\n8514941.004912\n1410681.345880\n\n输出：\n-16838672.693\n3439.793\n7509018.566\n4595686.886\n10903040.872",
    hint=[
        "设 g<sub>k</sub> = 1 / k<sup>2</sup>（k &ge; 1），g<sub>0</sub> = 0，那么前半部分 &Sigma;<sub>i&lt;j</sub> q<sub>i</sub> g<sub>j-i</sub> 本身就是标准卷积。",
        "后半部分下标是 i - j，把 q 数组整体翻转令 q'<sub>k</sub> = q<sub>n-k+1</sub>，看看下标和变成了什么？",
    ],
    idea=[
        "定义 g[0] = 0，g[k] = 1.0 / (1.0 * k * k)（1 &le; k &lt; n）。令 f[i] = q[i]（1 &le; i &le; n），则前半和式恰好是卷积 (f * g)[j]。",
        "对于后半和式 &Sigma;<sub>i&gt;j</sub> q<sub>i</sub> g<sub>i-j</sub>，将序列 f 翻转定义 rf[k] = q[n - k]（0 &le; k &lt; n，下标 0-based），令 t = n - i，则原和式化为 &Sigma;<sub>t &lt; n-j</sub> rf[t] · g[(n - j) - t] = (rf * g)[n - j]。",
        "因系数是实数，必须使用复数 FFT（可用 <code>long double</code> 进一步保障精度）。分别计算 f * g 与 rf * g，最终 E<sub>j</sub> = (f * g)[j] - (rf * g)[n - j]，复杂度 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double PI = acos(-1.0);

struct Cp {
    double x, y;
    Cp(double x = 0, double y = 0) : x(x), y(y) {}
    Cp operator+(const Cp& o) const { return {x + o.x, y + o.y}; }
    Cp operator-(const Cp& o) const { return {x - o.x, y - o.y}; }
    Cp operator*(const Cp& o) const { return {x * o.x - y * o.y, x * o.y + y * o.x}; }
};

void fft(vector<Cp>& a, int lim, int type, const vector<int>& rev) {
    for (int i = 0; i < lim; ++i)
        if (i < rev[i]) swap(a[i], a[rev[i]]);
    for (int mid = 1; mid < lim; mid <<= 1) {
        Cp wn(cos(PI / mid), type * sin(PI / mid));
        for (int j = 0; j < lim; j += (mid << 1)) {
            Cp w(1, 0);
            for (int k = 0; k < mid; ++k, w = w * wn) {
                Cp u = a[j + k], t = w * a[j + k + mid];
                a[j + k] = u + t;
                a[j + k + mid] = u - t;
            }
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    int lim = 1, bit = 0;
    while (lim <= 2 * n) lim <<= 1, ++bit;
    vector<int> rev(lim);
    for (int i = 0; i < lim; ++i)
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) << (bit - 1));

    vector<Cp> f(lim), rf(lim), g(lim);
    for (int i = 0; i < n; ++i) {
        double q;
        cin >> q;
        f[i].x = q;
        rf[n - 1 - i].x = q;
    }
    for (int i = 1; i < n; ++i) g[i].x = 1.0 / (1.0 * i * i);

    fft(f, lim, 1, rev);
    fft(rf, lim, 1, rev);
    fft(g, lim, 1, rev);
    for (int i = 0; i < lim; ++i) {
        f[i] = f[i] * g[i];
        rf[i] = rf[i] * g[i];
    }
    fft(f, lim, -1, rev);
    fft(rf, lim, -1, rev);

    cout << fixed << setprecision(3);
    for (int i = 0; i < n; ++i) {
        double ans = (f[i].x - rf[n - 1 - i].x) / lim;
        cout << ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("rf[n - 1 - i].x = q", "0-based 下把原序列倒序存进 rf，从而把差值卷积 i - j 转化为标准和卷积。"),
        ("g[i].x = 1.0 / (1.0 * i * i)", "注意 1.0 * i * i 避免 i = 10^5 时 32 位整型平方溢出。"),
        ("(f[i].x - rf[n - 1 - i].x) / lim", "两个卷积共享同一个 g 的正变换，总共只需 5 次 FFT，末尾统一除以 lim。"),
    ],
    pitfalls=[
        "写 <code>1.0 / (i * i)</code> 会导致 <code>i * i</code> 在 <code>int</code> 范围内溢出变成负数或 0（当 i &ge; 46341），必须写成 <code>1.0 * i * i</code>。",
        "0-based 与 1-based 下标翻转极易差 1，建议像上面代码一样统一用 0-based（i 与 n - 1 - i 对应），手代 n = 2 核对即可确保无误。",
    ],
)

LESSONS = [LESSON(
    56, "快速傅里叶变换（FFT）与快速数论变换（NTT）",
    "掌握复数单位根与蝴蝶变换的 O(n log n) 多项式卷积，以及模意义下基于原根的零误差 NTT 与差值卷积翻转建模。",
    90, ["FFT", "NTT", "多项式乘法", "蝴蝶变换"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：快速傅里叶变换 / 快速数论变换", "《算法竞赛进阶指南》多项式与卷积"],
)]
