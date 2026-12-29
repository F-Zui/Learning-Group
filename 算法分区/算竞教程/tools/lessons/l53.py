# -*- coding: utf-8 -*-
"""第 53 节 · 高斯消元、行列式与矩阵求逆（三卡联动精简模板）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "线性代数在算法竞赛中的核心计算引擎是<b>初等行变换</b>。本节围绕同一套消元框架展开三个递进主题："
    "先用<b>高斯-约旦消元</b>在 O(n<sup>3</sup>) 时间内求解实数线性方程组并精确区分唯一解、无解与无穷多解；"
    "再把消元推广到<b>任意模数行列式求值</b>，用辗转相除绕开合数模无逆元的障碍；"
    "最后用增广矩阵 <code>[A | I] → [I | A⁻¹]</code> 完成<b>质数模矩阵求逆</b>，并对比 <code>bitset</code> 异或高斯消元的选型边界。"
))
SEC.append(Q(
    "解方程、算行列式、求逆矩阵本质上是同一次 O(n<sup>3</sup>) 初等行变换：区别只在「选哪个数当主元」「如何消去同列元素」以及「在哪个代数域上做除法」。"
))

# ================================================================ 主题 1：高斯-约旦消元
SEC.append(INTRO(
    "高斯-约旦消元：把增广矩阵直接化为行最简形",
    what=[
        P("给定含 n 个未知数、n 个方程的线性方程组 Ax = b，把系数矩阵 A 与常数列 b 拼成 n × (n+1) 的<b>增广矩阵</b> [A | b]。"
          "通过三类不改变解集的初等行变换（交换两行、某行乘非零常数、某行加上另一行的倍数），把左半边消成上三角再回代称为<b>高斯消元</b>；"
          "消元时把主元所在列上下两方向全部清零、直接化出对角/行最简形并省去回代，称为<b>高斯-约旦消元</b>。")
    ],
    can=[L([
        "<b>求解实数 / 模意义线性方程组</b>：时间复杂度 O(n<sup>3</sup>)，空间 O(n<sup>2</sup>)，可直接处理有环期望 DP、物理平衡方程等联立模型；",
        "<b>完整判别解系结构</b>：区分唯一解、无解（矛盾方程 0 = c）与无穷多解（含自由元），并同步得到矩阵的秩 rank(A)；",
        "<b>适用边界</b>：n 通常不超过 500（实数/模数）；若系数与常数均在模 2 异或域上，可用 <code>bitset</code> 把常数除以字长 w=64，支持 n ≤ 2000。"
    ])],
    frame=[
        C(r'''// 高斯-约旦消元最小骨架（实数域，列主元）
const double EPS = 1e-8;
int r = 0; // 当前主元行号
for (int c = 0; c < n; ++c) {
    int piv = r;
    for (int i = r; i < n; ++i)
        if (fabs(a[i][c]) > fabs(a[piv][c])) piv = i;
    if (fabs(a[piv][c]) < EPS) continue; // 本列无非零主元：自由元列，r 不递增
    swap(a[r], a[piv]);
    double div = a[r][c];
    for (int j = c; j <= n; ++j) a[r][j] /= div;
    for (int i = 0; i < n; ++i) if (i != r && fabs(a[i][c]) > EPS) {
        double f = a[i][c];
        for (int j = c; j <= n; ++j) a[i][j] -= f * a[r][j];
    }
    ++r;
}''', "高斯-约旦消元基本框架"),
        T(["核心量 / 变量", "含义与注意点"], [
            ["<code>a[0..n-1][0..n]</code>", "增广矩阵，第 n 列存放右端常数 b<sub>i</sub>"],
            ["<code>r</code>（当前主元行）", "仅当列 c 找到非零主元时才自增；结束时 r 即为系数矩阵的秩"],
            ["<code>piv</code>（列主元行）", "在 r..n-1 中选 |a[i][c]| 最大者，避免除以接近 0 的小数放大浮点误差"],
            ["<code>EPS = 1e-8</code>", "实数判零阈值；输出答案前还需清洗绝对值极小的 <code>-0.00</code>"],
        ]),
        DIAG("matrix",
             cap="增广矩阵经高斯-约旦消元化为行最简形（方程组 x₁+2x₂-x₃=4, 2x₁-x₂+x₃=1, x₁+x₂+x₃=2）",
             head_row=["x₁", "x₂", "x₃", "b", "→", "x₁", "x₂", "x₃", "解"],
             head_col=["行 0", "行 1", "行 2"],
             rows=[
                 ["1", "2", "-1", "4", "⇒", "1", "0", "0", "1"],
                 ["2", "-1", "1", "1", "⇒", "0", "1", "0", "2"],
                 ["1", "1", "1", "2", "⇒", "0", "0", "1", "-1"],
             ],
             hl=[(0, 5), (1, 6), (2, 7), (0, 8), (1, 8), (2, 8)],
             note="左侧 3×3 化为单位阵后，最右列直接读出唯一解 x₁=1, x₂=2, x₃=-1"),
    ],
    cover="覆盖：增广矩阵 / 初等行变换 / 高斯-约旦骨架",
    think=[
        ("实数高斯消元中，为什么一定要选当前列绝对值最大的行做主元，而不是随便找一个非零行？",
         "结论：列主元选择能显著抑制浮点舍入误差的指数级放大。理由：消元时会计算乘数 f = a[i][c] / a[r][c]，若选绝对值最大者作主元，可保证 |f| ≤ 1，每步运算不会把已有微小数位误差成倍放大。常见错路：只判断 fabs(a[i][c]) > EPS 就直接当主元，一旦主元本身只有 1e-7，除完后其他行误差会瞬间放大 10^7 倍导致 WA。"),
    ],
))

SEC.append(DERIVE(
    "高斯消元的核心推导：列主元稳定性与解系三分判定",
    [P("问题：若遇到某列全为 0，直接把行号 r 和列号 c 同步递增会漏掉后续变量的求解；而且存在自由元时，方程组既可能无穷多解也可能无解，该如何严密判定？")],
    [("① 为什么遇到全零列必须「列进、行不进」",
      [P("假设第 0 列有主元且放到第 0 行，第 1 列在剩余行 [1..n-1] 全为 0。此时 x<sub>1</sub> 是自由元，但第 1 行仍可能是关于 x<sub>2</sub> 的有效主元行。"
         "若贸然令 <code>r++</code>，第 1 行会被闲置，导致第 2 列的非零主元无处安放，甚至把原本可解的变量判成奇异。"
         "正确做法是：仅当第 c 列在 [r..n-1] 中找到非零主元时才交换到行 r 并 <code>++r</code>，否则直接 <code>continue</code> 进入下一列。")],
      [P("验证：2 元方程组 x<sub>1</sub> + 0·x<sub>2</sub> = 3, 0·x<sub>1</sub> + 0·x<sub>2</sub> = 0 中，c=0 命中 r=0 后 r 变 1；c=1 在行 1 为 0，跳过后最终 r=1 &lt; 2，准确识别出 1 个自由元。")]),
     ("② 消元结束后如何严谨区分无解与无穷多解",
      [P("消元完成后，前 r 行对应 r 个主元列，后 n-r 行（下标 r..n-1）的左半边系数全部为 0。"
         "此时必须<b>先检查无解，再判无穷多解</b>：只要存在某一行 i ∈ [r, n-1] 满足 <code>|a[i][n]| &gt; EPS</code>，就出现矛盾等式 <code>0 = 非零常数</code>，整个方程组必无解；"
         "只有当所有剩余行右端都为 0，且 r &lt; n 时，才说明有 n-r 个自由元、方程组有无穷多解；当 r = n 时存在唯一解 <code>x[i] = a[i][n]</code>。")],
      [P("验证：3 个方程 x₁=1、0=0、0=5，矩阵秩 r=1 &lt; 3，既有自由元 x₂、x₃ 又有矛盾行 0=5，先扫描剩余行即可立刻判出无解，不会被 r &lt; n 误导成无穷多解。")])],
    [P("结论：用独立行指针 r 配合列主元做高斯-约旦消元，可在 O(n<sup>3</sup>) 时间内无歧义地完成唯一解求解与「无解 &gt; 无穷多解」的三分判定。")],
    cover="覆盖：主元行推进 / 无解与自由元优先级",
    think=[
        ("如果一个 n 元线性方程组既有自由元（系数矩阵秩 r < n），又存在一条矛盾方程（0 = 5），应该输出无解还是无穷多解？",
         "结论：必须判定为无解。理由：方程组的解集是所有方程解集的交集，只要其中任意一条方程化简为 0 = 非零常数，不存在任何变量取值能满足该等式，交集必然为空。常见错路：代码里一遇到列主元为 0 就立刻 return 无穷多解，没有把剩余行消完并检查常数列是否非零，在洛谷 P2455 等题目上会直接 WA。"),
    ],
))

SEC.append(WALK(
    "高斯-约旦消元落地：求解实数线性方程组",
    [P('例题 · 【模板】高斯消元法 · <a href="https://www.luogu.com.cn/problem/P3389" target="_blank" rel="noopener">洛谷 P3389</a> <span class="badge diff">提高+/省选-</span> —— 给出 n (1 ≤ n ≤ 100) 个实数线性方程的增广矩阵，若有唯一解则按顺序输出每个未知数（保留两位小数），否则输出 <code>No Solution</code>。')],
    [("① 列主元选取与判唯一解",
      [C(r'''for (int c = 0; c < n; ++c) {
    int piv = c;
    for (int i = c + 1; i < n; ++i)
        if (fabs(a[i][c]) > fabs(a[piv][c])) piv = i;
    if (fabs(a[piv][c]) < EPS) {
        cout << "No Solution\n";
        return 0;
    }
    swap(a[c], a[piv]);
    // 归一化当前行并消去其余所有行的第 c 列
}''', "唯一解场景下可直接用 c 充当主元行")],
      [P("本题不区分无解与无穷多解（均输出 No Solution），因此只要任意一列在 [c..n-1] 找不到绝对值大于 EPS 的主元，矩阵就不满秩，可直接提前终止。")]),
     ("② 高斯-约旦双向消元与 -0.00 清洗",
      [C(r'''double div = a[c][c];
for (int j = c; j <= n; ++j) a[c][j] /= div;
for (int i = 0; i < n; ++i) {
    if (i == c || fabs(a[i][c]) < EPS) continue;
    double f = a[i][c];
    for (int j = c; j <= n; ++j) a[i][j] -= f * a[c][j];
}''', "同时消去上方和下方行，省去回代")],
      [P("内层循环从 j = c 开始即可，因为第 c 列左侧已经被消成单位阵结构；输出前把绝对值小于 1e-7 的值归零，防止打印 <code>-0.00</code>。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<vector<double>> a(n, vector<double>(n + 1));
    for (int i = 0; i < n; ++i)
        for (int j = 0; j <= n; ++j) cin >> a[i][j];

    const double EPS = 1e-8;
    for (int c = 0; c < n; ++c) {
        int piv = c;
        for (int i = c + 1; i < n; ++i)
            if (fabs(a[i][c]) > fabs(a[piv][c])) piv = i;
        if (fabs(a[piv][c]) < EPS) {
            cout << "No Solution\n";
            return 0;
        }
        swap(a[c], a[piv]);
        double div = a[c][c];
        for (int j = c; j <= n; ++j) a[c][j] /= div;
        for (int i = 0; i < n; ++i) {
            if (i == c || fabs(a[i][c]) < EPS) continue;
            double f = a[i][c];
            for (int j = c; j <= n; ++j) a[i][j] -= f * a[c][j];
        }
    }
    cout << fixed << setprecision(2);
    for (int i = 0; i < n; ++i) {
        double ans = a[i][n];
        if (fabs(ans) < 1e-7) ans = 0.0;
        cout << ans << '\n';
    }
    return 0;
}''', "洛谷 P3389 完整可编译代码（C++17）")],
      [P("时间复杂度 O(n<sup>3</sup>)，n = 100 时运算量约 10<sup>6</sup>，运行耗时不足 5ms；空间 O(n<sup>2</sup>)。")])],
    [P("竞赛用法：见到多变量线性约束或有环状态转移（期望 DP、电路节点电压），直接列增广矩阵跑高斯-约旦；若题目要求区分无解与无穷多解，则务必改用独立行指针 r（见挑战 1）。")],
    cover="覆盖：洛谷 P3389 / 高斯-约旦消元落地",
    tags=["模型：线性方程组", "O(n³)", "坑：列主元与-0.00"],
    think=[
        ("如果把代码里的判零阈值 EPS 改成 1e-2，或者完全不用 EPS 而直接写 a[piv][c] == 0.0，分别会引发什么错误？",
         "结论：两种改法都会导致 WA。理由：EPS 过大（如 1e-2）会把真实存在的小主元误判为 0，从而把有唯一解的方程组错判为 No Solution；直接用 == 0.0 则会把本应为 0 但因浮点误差残留为 1e-16 的项当成非零主元，导致奇异矩阵被强行除出巨大垃圾数。常见错路：实数题忽略精度量级，一般 double 取 1e-8~1e-9、long double 取 1e-11 较稳妥。"),
    ],
))

# ================================================================ 主题 2：任意模数行列式求值
SEC.append(INTRO(
    "任意模数行列式求值：用辗转相除绕开逆元限制",
    what=[
        P("n 阶方阵 A 的行列式 det(A) 在消成上三角矩阵后等于对角线元素的乘积。当模数 p 为质数时，可用费马小定理求主元逆元把下方行消为 0；"
          "但若题目给定<b>任意正整数模数 p（可能是合数）</b>，元素与 p 未必互质，逆元根本不存在。"
          "此时只需模仿欧几里得算法，在两行之间反复做<b>带余整除消元并交换两行</b>，全程只用整数加减乘与整除，彻底摆脱逆元依赖。")
    ],
    can=[L([
        "<b>任意模数行列式</b>：在 p ≤ 10<sup>9</sup>+7 且不保证质数的条件下，以 O(n<sup>3</sup> + n<sup>2</sup> log p) 精确算出 det(A) mod p；",
        "<b>图论计数核心组件</b>：矩阵树定理（Matrix-Tree）求生成树计数时，若模数为合数（如 10<sup>9</sup>），必须采用辗转相除消元；",
        "<b>行变换不变性</b>：交换两行令符号翻转 <code>sgn = -sgn</code>，某行减去另一行的整数倍 <code>t</code> 保持行列式严格不变。"
    ])],
    frame=[
        C(r'''// 任意模数行列式：第 i 列用行 i 与行 j 辗转相除把 a[j][i] 消成 0
for (int j = i + 1; j < n; ++j) {
    while (a[j][i]) {
        long long t = a[i][i] / a[j][i];
        if (t) {
            for (int k = i; k < n; ++k)
                a[i][k] = (a[i][k] - t * a[j][k]) % p;
        }
        swap(a[i], a[j]);
        sgn = -sgn;
    }
}''', "辗转相除消元核心框架"),
        T(["初等行变换", "对 det(A) 的影响", "辗转相除中是否用到"], [
            ["交换第 i 行与第 j 行", "det(A) 变号（乘 -1）", "用到：每次交换翻转 sgn"],
            ["第 i 行减去 t × 第 j 行", "det(A) 严格不变", "用到：整数倍消去余数"],
            ["某行同乘常数 c", "det(A) 乘 c（需除以 c 还原）", "避免使用，从而无需逆元"],
        ]),
        DIAG("flow", cap="任意模数行列式辗转相除消元流程", items=[
            "读入矩阵并把每个元素归约到 [0, p-1]，置 sgn = 1, ans = 1",
            {"c": "for (int i = 0; i < n; ++i)", "t": "按列从左到右消成上三角"},
            {"c": "for (int j = i + 1; j < n; ++j)", "t": "用行 i 与行 j 辗转相除直到 a[j][i] == 0"},
            {"q": "t = a[i][i] / a[j][i] 非零？",
             "yes": "行 i 减去 t 倍行 j（从列 i 到 n-1 取模）",
             "no": "跳过整行相减（O(1) 仅做下方交换）"},
            {"c": "swap(a[i], a[j]); sgn = -sgn;", "t": "交换两行指针（O(1)）并翻转符号"},
            {"q": "消完第 i 列后 a[i][i] == 0？",
             "yes": "行列式必为 0，直接输出 0 结束",
             "no": "ans = ans * a[i][i] % p，进入下一列"},
            "若 sgn < 0 则 ans = (p - ans) % p，输出 (ans % p + p) % p",
        ]),
    ],
    cover="覆盖：行列式性质 / 辗转相除消元流程",
    think=[
        ("当模数 p 是合数（例如 p = 1000000000）时，既然有扩展欧几里得算法，为什么仍然不能靠求逆元来做普通高斯消元？",
         "结论：因为当 gcd(a[i][i], p) > 1 时，a[i][i] 在模 p 意义下根本不存在乘法逆元，扩展欧几里得也求不出来。理由：ax ≡ 1 (mod p) 有解的充要条件是 gcd(a, p) = 1；例如模 10 下元素 2、4、5、6、8 全都没有逆元，若整列全为偶数就彻底卡死。常见错路：强行把 p 拆成质因数再 CRT 合并，代码量暴涨且 p 很大时难以分解，不如直接辗转相除简洁高效。"),
    ],
))

SEC.append(DERIVE(
    "任意模数行列式的复杂度证明：为什么是 O(n³ + n² log p) 而非 O(n³ log p)",
    [P("问题：外层枚举列 i（n 次），中层枚举行 j（n 次），内层 <code>while (a[j][i])</code> 每次还要扫一整行（n 次）。直觉上看起来像 O(n<sup>3</sup> log p)，当 n = 600 时会达到 600<sup>3</sup> × 30 ≈ 6×10<sup>9</sup>，为什么实际却能在 1 秒内轻松通过？")],
    [("① 固定列 i，观察主元 a[i][i] 的单调下降势能",
      [P("在固定第 i 列的循环中，每当 <code>t = a[i][i] / a[j][i]</code> 非零并执行一次整行相减后，新的 <code>a[i][i]</code> 变成原值对 <code>a[j][i]</code> 的余数，随后与行 j 交换。"
         "根据欧几里得算法的基本不等式，每经过两次连续的非零整除步骤，<code>max(a[i][i], a[j][i])</code> 至少缩小为原来的一半。"
         "更重要的是：处理完第 j 行后，<code>a[i][i]</code> 变成了原 <code>a[i][i]</code> 与 <code>a[j][i]</code> 的最大公约数，<b>只会变小、绝不会变大</b>！")],
      [P("验证：若 a[i][i] = 12，依次与 a[j][i] = 8、6、5 消元：先 gcd(12,8)=4，再 gcd(4,6)=2，再 gcd(2,5)=1，之后遇到任何数都只需 1 次相减就能清零。")]),
     ("② 摊还统计整列的总行操作次数",
      [P("对于固定列 i，每个 j ∈ [i+1, n-1] 至多触发 1 次「使 a[j][i] 直接归零」的收尾相减，共至多 n-i 次；"
         "而其余每一次让 <code>a[i][i]</code> 严格变小的非零整除，都对应一次数值至少折半的阶梯下降，跨过该列<b>全部 n-i 个 j</b> 累计至多发生 2 log<sub>2</sub> p 次！"
         "因此处理完第 i 列的总行操作次数仅为 O(n + log p)，乘上单行长度 O(n) 再对 n 列求和，总时间复杂度为 O(n<sup>3</sup> + n<sup>2</sup> log p)。")],
      [P("验证：n = 600, p = 10<sup>9</sup>+7 时，n<sup>3</sup>/3 ≈ 7.2×10<sup>7</sup>，而 n<sup>2</sup> log p ≈ 1.1×10<sup>7</sup>，两者之和不足 10<sup>8</sup> 次操作，1 秒内游刃有余。")])],
    [P("结论：利用 <code>if (t)</code> 跳过零商相减并用 <code>swap(a[i], a[j])</code> O(1) 交换行指针，任意模数行列式的总时间复杂度严格锁定在 O(n<sup>3</sup> + n<sup>2</sup> log p)。")],
    cover="覆盖：辗转相除势能分析 / 复杂度证明",
))

SEC.append(WALK(
    "用法 · 任意模数行列式求值落地",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P7112" target="_blank" rel="noopener">洛谷 P7112 【模板】行列式求值</a> <span class="badge diff">提高+/省选-</span> —— 给定 n × n 整数矩阵（1 ≤ n ≤ 600）与任意模数 p（1 ≤ p ≤ 10<sup>9</sup>+7，不保证为质数），求 det(A) mod p。')],
    [("① 预处理取模与辗转相除消元",
      [C(r'''for (int i = 0; i < n; ++i) {
    for (int j = i + 1; j < n; ++j) {
        while (a[j][i]) {
            long long t = a[i][i] / a[j][i];
            if (t) {
                for (int k = i; k < n; ++k)
                    a[i][k] = (a[i][k] - t * a[j][k]) % p;
            }
            swap(a[i], a[j]);
            sgn = -sgn;
        }
    }
    if (a[i][i] == 0) { ans = 0; break; }
    ans = ans * a[i][i] % p;
}''', "核心消元与对角线累乘")],
      [P("<code>if (t)</code> 不可省略：当 a[i][i] &lt; a[j][i]（含 a[i][i] == 0）时直接 O(1) 交换两行，既保证正确性又省去整行遍历；取模后允许中间值出现负数，最后统一调整到 [0, p-1] 可减少一半常数。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long p;
    if (!(cin >> n >> p)) return 0;
    vector<vector<long long>> a(n, vector<long long>(n));
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            cin >> a[i][j];
            a[i][j] %= p;
        }
    }
    if (p == 1) {
        cout << 0 << '\n';
        return 0;
    }

    long long ans = 1;
    int sgn = 1;
    for (int i = 0; i < n; ++i) {
        for (int j = i + 1; j < n; ++j) {
            while (a[j][i]) {
                long long t = a[i][i] / a[j][i];
                if (t) {
                    for (int k = i; k < n; ++k)
                        a[i][k] = (a[i][k] - t * a[j][k]) % p;
                }
                swap(a[i], a[j]);
                sgn = -sgn;
            }
        }
        if (a[i][i] == 0) {
            ans = 0;
            break;
        }
        ans = ans * a[i][i] % p;
    }
    if (sgn < 0) ans = -ans;
    ans = (ans % p + p) % p;
    cout << ans << '\n';
    return 0;
}''', "洛谷 P7112 完整可编译代码（C++17）")],
      [P("注意单比特边界 p = 1 需特判输出 0；<code>t * a[j][k]</code> 最大约 p<sup>2</sup> ≈ 10<sup>18</sup>，使用 <code>long long</code> 恰好不溢出（若 p 可达 2×10<sup>9</sup> 则改用 <code>__int128</code>）。")])],
    [P("竞赛用法：无论模数是不是质数，求行列式都可以统一背这一套辗转相除板子——代码短、零逆元、常数小，在 Matrix-Tree 定理题中可直接套用。")],
    cover="覆盖：任意模数行列式 / 洛谷 P7112",
    tags=["模型：行列式求值", "O(n³+n²logp)", "坑：p=1与溢出"],
)
)

# ================================================================ 主题 3：矩阵求逆与异或高斯消元选型
SEC.append(INTRO(
    "矩阵求逆与异或高斯消元：同一骨架在不同代数域的扩展",
    what=[
        P("若方阵 A 满足 AB = I，则 B = A<sup>-1</sup> 为 A 的逆矩阵。把 A 与单位阵 I 横向拼成 n × 2n 增广矩阵 <code>[A | I]</code>，"
          "同步做高斯-约旦行变换把左半边消成 I 时，右半边自然变成 A<sup>-1</sup>。"
          "另一方面，当线性方程组定义在模 2 异或域 F<sub>2</sub> 上时，每行是一串 0/1 比特，用 <code>std::bitset</code> 按位异或消元即可把复杂度压到 O(n<sup>3</sup> / 64)。")
    ],
    can=[L([
        "<b>质数模矩阵求逆</b>：时间 O(n<sup>3</sup>)，空间 O(n<sup>2</sup>)，可一次性算出完整逆矩阵，用于多组右端向量快速求解 x = A<sup>-1</sup>b 或线性递推/图论矩阵公式；",
        "<b>异或高斯消元（bitset 优化）</b>：时间 O(n<sup>3</sup> / 64)，轻松解决 n ≤ 2000 的开关翻转、奇偶方程与自由元计数问题；",
        "<b>精确选型</b>：按数值域（实数 / 质数模 / 任意模 / 模 2 异或）选择对应消元变体，避免精度丢失或 TLE。"
    ])],
    frame=[
        DIAG("matrix",
             cap="增广矩阵 [A | I] 同步行变换求逆示例（实数 2×2 矩阵）",
             head_row=["c0", "c1", "|", "I0", "I1", "→", "I0", "I1", "|", "A⁻¹0", "A⁻¹1"],
             head_col=["行 0", "行 1"],
             rows=[
                 ["1", "2", "|", "1", "0", "⇒", "1", "0", "|", "5", "-2"],
                 ["2", "5", "|", "0", "1", "⇒", "0", "1", "|", "-2", "1"],
             ],
             hl=[(0, 9), (0, 10), (1, 9), (1, 10)],
             note="验证：A · A⁻¹ = [[1×5+2×(-2), 1×(-2)+2×1], [2×5+5×(-2), 2×(-2)+5×1]] = [[1,0],[0,1]]"),
        DIAG("compare",
             cap="高斯消元四大场景选型对比",
             left=("实数域 / 质数模域（O(n³)）", [
                 "实数域：必须选列绝对值最大主元 + EPS 判零 + 清洗 -0.00",
                 "质数模域：无精度误差，任选首个非零主元 + 费马小定理求逆",
                 "适用：方程求解、有环期望 DP、矩阵求逆 [A | I]",
             ]),
             right=("任意模数 / F₂ 异或域", [
                 "任意模数行列式：无逆元，用辗转相除消元 O(n³ + n² log p)",
                 "F₂ 异或方程组：用 bitset 整行异或，复杂度降至 O(n³ / 64)",
                 "适用：合数模 Matrix-Tree、开关灯谜、奇偶线性约束",
             ])),
    ],
    cover="覆盖：矩阵求逆 / bitset 异或消元 / 选型对比",
    think=[
        ("在质数模意义下做矩阵求逆时，为什么不需要像实数高斯消元那样遍历整列找「最大值」当主元，只要找到第一个非零行即可？",
         "结论：因为模质数有限域上的加减乘除是完全精确的整数运算，不存在浮点舍入误差。理由：实数选最大主元纯粹是为了让消元乘数绝对值不超过 1 以控制精度损失；在模 p 域中，任何非零元素 1..p-1 都有精确的唯一逆元，选哪一行作主元算出的逆矩阵都逐位完全一致。常见错路：在模意义消元中多写一遍取最大值的无用比较，或误用 fabs 与 EPS。"),
    ],
))

SEC.append(DERIVE(
    "增广矩阵 [A | I] 求逆的代数证明",
    [P("问题：为什么只要把 <code>[A | I]</code> 的左半边用初等行变换化成单位阵 I，右半边就一定是 A 的逆矩阵，且左半边化不成 I 时一定不存在逆矩阵？")],
    [("① 初等行变换等价于左乘初等矩阵",
      [P("每一次交换两行、行乘非零常数或行倍加，都等价于在矩阵左侧乘上一个可逆的初等矩阵 E<sub>k</sub>。"
         "对拼接矩阵 <code>[A | I]</code> 依次施加 m 次行变换，记 P = E<sub>m</sub> ··· E<sub>2</sub> E<sub>1</sub>，则结果恒为 <code>[PA | P·I] = [PA | P]</code>。")],
      [P("验证：2×2 示例中，行 1 减 2 倍行 0 得 [[1,2|1,0],[0,1|-2,1]]，再行 0 减 2 倍行 1 得 [[1,0|5,-2],[0,1|-2,1]]，右侧恰好是两步初等矩阵的乘积。")]),
     ("② 唯一性与不可逆判据",
      [P("若左半边成功化为 I，则 PA = I，由于 A 是方阵，左逆必等于双边逆，故右侧的 P 必等于 A<sup>-1</sup>。"
         "反之，若处理第 i 列时在行 i..n-1 中找不到任何非零元素，说明前 i+1 列线性相关、rank(A) &lt; n，det(A) ≡ 0 (mod p)，A 不可逆。")],
      [P("验证：若矩阵某两行模 p 完全成比例，消元到后者时整行归零，找不到非零主元，立刻返回 No Solution。")])],
    [P("结论：对 n × 2n 增广矩阵 <code>[A | I]</code> 跑质数模高斯-约旦消元，可在 O(n<sup>3</sup>) 时间内判定可逆性并直接产出 A<sup>-1</sup> mod p。")],
    cover="覆盖：矩阵求逆代数证明 / 不可逆判据",
))

SEC.append(WALK(
    "用法 · 质数模矩阵求逆落地",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4783" target="_blank" rel="noopener">洛谷 P4783 【模板】矩阵求逆</a> <span class="badge diff">提高+/省选-</span> —— 给出 n × n 矩阵（1 ≤ n ≤ 400），求其在模 10<sup>9</sup>+7 意义下的逆矩阵；若不可逆则输出 <code>No Solution</code>。')],
    [("① 拼接增广矩阵与主元归一",
      [C(r'''for (int i = 0; i < n; ++i) a[i][i + n] = 1; // 右半边置为单位阵
for (int i = 0; i < n; ++i) {
    int piv = -1;
    for (int j = i; j < n; ++j)
        if (a[j][i] != 0) { piv = j; break; }
    if (piv == -1) { cout << "No Solution\n"; return 0; }
    if (piv != i) swap(a[i], a[piv]);
    long long inv = qpow(a[i][i], MOD - 2);
    for (int k = i; k < 2 * n; ++k) a[i][k] = a[i][k] * inv % MOD;
    // 消去其余所有行的第 i 列
}''', "找首个非零主元并整行乘逆元")],
      [P("列 k 从 i 遍历到 2n-1 即可，因为主元行在列 0..i-1 已经全是 0；每次仅需对主元做一次快速幂求逆，总逆元耗时仅 O(n log MOD)。")]),
     ("② 消去其他行与完整程序",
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
    int n;
    if (!(cin >> n)) return 0;
    vector<vector<long long>> a(n, vector<long long>(2 * n, 0));
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            cin >> a[i][j];
            a[i][j] = (a[i][j] % MOD + MOD) % MOD;
        }
        a[i][i + n] = 1;
    }

    for (int i = 0; i < n; ++i) {
        int piv = -1;
        for (int j = i; j < n; ++j) {
            if (a[j][i] != 0) { piv = j; break; }
        }
        if (piv == -1) {
            cout << "No Solution\n";
            return 0;
        }
        if (piv != i) swap(a[i], a[piv]);
        long long inv = qpow(a[i][i], MOD - 2);
        for (int k = i; k < 2 * n; ++k) a[i][k] = a[i][k] * inv % MOD;
        for (int j = 0; j < n; ++j) {
            if (j == i || a[j][i] == 0) continue;
            long long f = a[j][i];
            for (int k = i; k < 2 * n; ++k) {
                a[j][k] = (a[j][k] - f * a[i][k]) % MOD;
                if (a[j][k] < 0) a[j][k] += MOD;
            }
        }
    }

    for (int i = 0; i < n; ++i) {
        for (int j = n; j < 2 * n; ++j) {
            if (j > n) cout << ' ';
            cout << a[i][j];
        }
        cout << '\n';
    }
    return 0;
}''', "洛谷 P4783 完整可编译代码（C++17）")],
      [P("消元循环中先判 <code>a[j][i] == 0</code> 跳过零行可显著减小稀疏矩阵常数；n = 400 时总乘加约 400<sup>3</sup> × 1.5 ≈ 9.6×10<sup>7</sup> 次，稳过 1 秒时限。")])],
    [P("竞赛用法：需要重复求解同一系数矩阵的线性方程组、或矩阵快速幂需要除以转移矩阵时，直接用本板求 A<sup>-1</sup>；若矩阵规模更大且具稀疏/带状结构，需利用带状消元把列循环范围缩小到带宽内。")],
    cover="覆盖：矩阵求逆 / 洛谷 P4783",
    tags=["模型：矩阵求逆", "O(n³)", "坑：增广列宽2n与负数取模"],
    think=[
        ("在矩阵求逆的内层消元循环 <code>for (int k = i; k &lt; 2 * n; ++k)</code> 中，如果有人顺手写成了 <code>k &lt; n</code> 会发生什么？",
         "结论：左半边依然会正确消成单位阵，但右半边完全没有跟着做同步行变换，最终输出的仍是原单位阵 I（或残缺结果），必然 WA。理由：增广求逆成立的前提是左半边 A 和右半边 I 承受完全相同的左乘初等矩阵序列，任何一步行缩放或行倍加都必须覆盖到列 2n-1。常见错路：从普通方程组板子复制代码时忘记把循环上界 n 改成 2n-1。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（实数精度与 -0.00）：</b>不选列主元导致除数极小放大误差，或直接用 <code>== 0</code> 判零，或输出时未清洗 <code>-1e-12</code> 导致打印 <code>-0.00</code>。",
    "<b>错 2（无解与无穷多解优先级搞反）：</b>遇到某列无主元就立刻输出无穷多解，未等消元完毕检查剩余行是否出现 <code>0 = 非零</code> 矛盾方程。",
    "<b>错 3（合数模行列式硬求逆元 / 漏判 p = 1）：</b>在模数不保证质数时用费马小定理求逆导致错误；或未特判 <code>p = 1</code> 导致模 1 下逻辑异常。",
    "<b>错 4（矩阵求逆循环边界写错）：</b>归一化或行倍加的内层循环只写到 <code>n</code> 而非 <code>2 * n</code>，或减法取模后忘记补加 <code>MOD</code> 产生负数答案。",
]))

SEC.append(REPRO(
    "关掉页面独立默写三套模板：实数三分判定高斯-约旦消元、任意模数辗转相除行列式、模 10^9+7 矩阵求逆，并用随机小矩阵检验 A × A⁻¹ == I。",
    "刻意构造三组边界测试：1）含自由元同时含矛盾行的方程组；2）模数 p = 12 且矩阵全为偶数的行列式；3）两行成比例的不可逆矩阵，验证代码全部命中预期分支。",
))

M = MATH("数学补给：行变换复杂度、带宽压缩与溢出估算", [
    P("<b>1. 运算量精确系数：</b>高斯消元只消下方三角，乘加次数为 ∑<sub>i=1..n</sub> (n-i)<sup>2</sup> ≈ n<sup>3</sup>/3；"
      "高斯-约旦同时消上下方，乘加次数约 n<sup>3</sup>/2；矩阵求逆因宽为 2n 且前半列逐步归零，总乘加约 n<sup>3</sup>。因此 n ≤ 500 在 1 秒内均非常安全。"),
    P("<b>2. 任意模数行列式的溢出边界：</b>在 <code>a[i][k] - t * a[j][k]</code> 中，因所有元素维持在 (-p, p) 内且 |t| &lt; p，单次乘积绝对值小于 p<sup>2</sup>。"
      "当 p ≤ 10<sup>9</sup>+7 时 p<sup>2</sup> ≈ 10<sup>18</sup> &lt; 2<sup>63</sup>-1，<code>long long</code> 安全；若 p 达到 3×10<sup>9</sup> 则必须用 <code>__int128</code> 中转。"),
    P("<b>3. 空间估算：</b>600 × 600 的 <code>long long</code> 矩阵占 600 × 600 × 8 ≈ 2.88 MB；<code>bitset&lt;1005&gt; eq[2005]</code> 仅占 2005 × 128 ≈ 0.25 MB。"),
])

CHECK = [
    "能不看页面口述高斯-约旦消元「列进、行按需进」的规则，以及「先判无解、再判无穷多解」的判定顺序。",
    "能解释任意模数行列式用辗转相除绕开逆元的原理，并说清为何复杂度是 O(n³ + n² log p) 而非 O(n³ log p)。",
    "能独立写出 [A | I] 模意义矩阵求逆，并能针对实数、质数模、任意模与模 2 异或域快速选出正确消元实现。",
]

CH1 = CH(
    "[SDOI2006] 线性方程组", "P2455", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P2455",
    [P("给定 n (1 ≤ n ≤ 50) 个未知数的线性方程组。若有唯一解，按 <code>x1=...</code> 格式保留两位小数输出；若无解输出 <code>-1</code>；若有无穷多解输出 <code>0</code>。")],
    sample="输入：\n3\n2 -1 1 1\n4 1 -1 5\n1 1 1 0\n\n输出：\nx1=1.00\nx2=0.00\nx3=-1.00",
    hint=[
        "不能一看到某列主元为 0 就立刻输出 0（无穷多解），因为后面可能隐藏着矛盾方程 0 = 5。",
        "用独立行号 r 记录当前已确定的主元行，只有本列找到非零主元时才让 r 自增，消完后先扫描行 r..n-1 判无解。",
    ],
    idea=[
        "按列 c = 0..n-1 做列主元高斯-约旦消元：若 [r..n-1] 中最大绝对值小于 EPS，则跳过本列（r 不变）；否则交换到行 r、归一化并消去其余所有行，再令 r++。",
        "消元完成后：先检查所有 i ∈ [r, n-1]，若存在 |a[i][n]| > EPS 则无解，输出 -1。",
        "若无矛盾行但 r < n，说明存在自由元，输出 0；否则 r == n，按格式输出唯一解并把绝对值极小的数置 0 避免 -0.00。",
        "时间复杂度 O(n³)，空间复杂度 O(n²)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<vector<double>> a(n, vector<double>(n + 1));
    for (int i = 0; i < n; ++i)
        for (int j = 0; j <= n; ++j) cin >> a[i][j];

    const double EPS = 1e-8;
    int r = 0;
    for (int c = 0; c < n; ++c) {
        int piv = r;
        for (int i = r; i < n; ++i)
            if (fabs(a[i][c]) > fabs(a[piv][c])) piv = i;
        if (fabs(a[piv][c]) < EPS) continue;
        swap(a[r], a[piv]);
        double div = a[r][c];
        for (int j = c; j <= n; ++j) a[r][j] /= div;
        for (int i = 0; i < n; ++i) {
            if (i == r || fabs(a[i][c]) < EPS) continue;
            double f = a[i][c];
            for (int j = c; j <= n; ++j) a[i][j] -= f * a[r][j];
        }
        ++r;
    }

    for (int i = r; i < n; ++i) {
        if (fabs(a[i][n]) > EPS) {
            cout << -1 << '\n';
            return 0;
        }
    }
    if (r < n) {
        cout << 0 << '\n';
        return 0;
    }
    cout << fixed << setprecision(2);
    for (int i = 0; i < n; ++i) {
        double val = a[i][n];
        if (fabs(val) < 1e-7) val = 0.0;
        cout << 'x' << (i + 1) << '=' << val << '\n';
    }
    return 0;
}''',
    explain=[
        ("int r = 0; ... if (fabs(a[piv][c]) < EPS) continue;", "列推进而主元行不推进，保留自由元列并继续消后续列"),
        ("for (int i = r; i < n; ++i) if (fabs(a[i][n]) > EPS)", "优先检测矛盾方程 0 = 非零常数，确保无解优先于无穷多解"),
        ("if (fabs(val) < 1e-7) val = 0.0;", "消除浮点负零 -0.00，符合评测输出格式"),
    ],
    pitfalls=[
        "忘记把内层行消元范围设为 0..n-1，导致上方行的自由列没消干净而无法直接读解。",
        "先判断 r < n 输出 0、后判无解，遇到「既有自由元又有矛盾行」的数据直接 WA。",
    ],
)

CH2 = CH(
    "[SDOI2010] 外星千足虫", "P2447", "省选-",
    "https://www.luogu.com.cn/problem/P2447",
    [P("有 N (1 ≤ N ≤ 1000) 只虫子，每只虫子腿数奇偶性未知（0 表示偶数/Earth，1 表示奇数/?y7M#）。"
       "依次给出 M (N ≤ M ≤ 2000) 条记录，每条给出一个长度 N 的 01 串表示参与统计的虫子集合及总腿数奇偶性。"
       "求最少只需要前 K 条记录就能唯一确定全部 N 只虫子的奇偶性，并输出 K 与每只虫子身份；若全部记录仍无法唯一确定则输出 <code>Cannot Determine</code>。")],
    sample="输入：\n3 5\n011 1\n110 1\n101 0\n111 1\n010 1\n\n输出：\n4\nEarth\n?y7M#\nEarth",
    hint=[
        "每条记录就是一个模 2 异或线性方程，用 bitset<1005> 压缩整行系数与右端常数，异或消元耗时 O(NM·N/64)。",
        "处理第 c 列时，从下标 r = c 开始顺序找第一个满足 eq[r][c] == 1 的行并记录 max_used = max(max_used, r)，思考为什么 max_used + 1 就是最小前缀长度 K。",
    ],
    idea=[
        "将每条记录存为 bitset<1005> eq[i]（第 0..N-1 位存系数，第 N 位存右端奇偶性）。",
        "按列 c = 0..N-1 做异或高斯-约旦消元：从 r = c 向上扫描到 M-1，寻找首个满足 eq[r][c] == 1 的行；若找不到说明全部 M 条方程仍不满秩，输出 Cannot Determine。",
        "由于每次只用前 max_used 条记录张成的空间消元，首次找到的最小行号 r 更新 max_used = max(max_used, r)，能精确刻画满秩所需的最短前缀长度 K = max_used + 1。",
        "交换 eq[c] 与 eq[r] 后，对所有 i ≠ c 且 eq[i][c] == 1 执行 eq[i] ^= eq[c]，最终 eq[c][N] 即为第 c 只虫子的奇偶性；时间复杂度 O(N²M / 64)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<bitset<1005>> eq(m);
    for (int i = 0; i < m; ++i) {
        string s;
        int rhs;
        cin >> s >> rhs;
        for (int j = 0; j < n; ++j)
            if (s[j] == '1') eq[i].set(j);
        if (rhs) eq[i].set(n);
    }

    int max_used = 0;
    for (int c = 0; c < n; ++c) {
        int r = c;
        while (r < m && !eq[r][c]) ++r;
        if (r == m) {
            cout << "Cannot Determine\n";
            return 0;
        }
        max_used = max(max_used, r);
        if (r != c) swap(eq[c], eq[r]);
        for (int i = 0; i < m; ++i) {
            if (i != c && eq[i][c]) eq[i] ^= eq[c];
        }
    }

    cout << (max_used + 1) << '\n';
    for (int c = 0; c < n; ++c) {
        cout << (eq[c][n] ? "?y7M#" : "Earth") << '\n';
    }
    return 0;
}''',
    explain=[
        ("while (r < m && !eq[r][c]) ++r;", "按编号从小到大找首个可用主元行，保证不引入多余的后方记录"),
        ("max_used = max(max_used, r);", "维护使前 c+1 列线性无关所需的最大原始记录下标"),
        ("if (i != c && eq[i][c]) eq[i] ^= eq[c];", "bitset 整行按位异或，将单步消元常数压缩 64 倍"),
    ],
    pitfalls=[
        "把 bitset 大小开成 1000 而漏掉存放右端常数的第 N 位（需要至少 1001 位）。",
        "输出 1 对应的字符串 <code>?y7M#</code> 或 0 对应的 <code>Earth</code> 拼写错误，或忘记将 0-indexed 的 max_used 加 1。",
    ],
)

LESSONS = [LESSON(
    53, "高斯消元、行列式与矩阵求逆",
    "以初等行变换为主线，打通实数高斯-约旦消元、任意模数辗转相除行列式、质数模矩阵求逆与 bitset 异或消元。",
    80, ["高斯消元", "行列式", "矩阵求逆"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 高斯消元 / 矩阵求逆 / 行列式", "《算法竞赛进阶指南》线性代数章节"],
)]
