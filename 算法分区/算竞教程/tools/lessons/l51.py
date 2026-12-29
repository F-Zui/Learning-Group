# -*- coding: utf-8 -*-
"""第 51 节 · 经典组合数列与康托展开：卡特兰数、斯特林数与贝尔数"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "基础组合数 C(n, m) 只能处理「无序选子集」问题，而竞赛中的计数模型常涉及三类高频结构："
    "<b>排列的字典序编码（康托展开）</b>、<b>带前缀约束的合法路径/括号序列（卡特兰数）</b>，"
    "以及<b>不同元素分入圆排列或无标号集合（两类斯特林数与贝尔数）</b>。"
    "本节将这四套经典组合工具按「概念框架 → 核心证明 → 真题落地」逐一打通。"
))
SEC.append(Q(
    "核心定位：康托展开用阶乘进制给全排列编号；卡特兰数靠格路反射消去越界路径；斯特林数与贝尔数精确刻画圆排列与集合划分。"
))

# ================================================================ 主题 1：康托展开
SEC.append(INTRO(
    "康托展开与逆康托展开：全排列与字典序排名的双射",
    what=[
        P("康托展开建立 1..n 全排列与字典序排名 1..n! 之间的一一对应："
          "<b>rank(a) = 1 + ∑<sub>i=1..n</sub> c<sub>i</sub> · (n - i)!</b>，"
          "其中 c<sub>i</sub> 表示位置 i 右侧严格小于 a<sub>i</sub> 的元素个数（等价于前 i - 1 位尚未出现且小于 a<sub>i</sub> 的个数）。"
          "逆康托展开则是将 rank - 1 写成变进制（阶乘进制）系数 c<sub>i</sub>，从左到右还原唯一排列。")
    ],
    can=[L([
        "康托展开：配合树状数组维护尚未使用的数，O(n log n) 求出 n ≤ 10<sup>6</sup> 排列的字典序排名（取模）；",
        "逆康托展开：配合树状数组倍增查找剩余第 c<sub>i</sub> + 1 小的元素，O(n log n) 还原排名对应的排列（n ≤ 20 无模或高精度）；",
        "状态压缩：在八数码等搜索题中，用康托展开把 9! = 362880 个排列零冲突映射到连续整数下标 0..362879。"
    ])],
    frame=[
        C(r'''// 树状数组 O(n log n) 康托展开核心骨架（rank 从 1 开始）
long long rank = 1;
for (int i = 1; i <= n; ++i) {
    long long c = bit.ask(a[i] - 1);              // 尚未出现且 < a[i] 的个数
    rank = (rank + c * fac[n - i]) % MOD;
    bit.add(a[i], -1);                            // 标记 a[i] 已使用
}''', "康托展开最小骨架"),
        T(["要素", "含义与复杂度"], [
            ["c<sub>i</sub>", "第 i 位可选的更小剩余元素数，满足 0 ≤ c<sub>i</sub> ≤ n - i"],
            ["fac[n - i]", "确定第 i 位后，后 n - i 位的全排列数 (n - i)!，O(n) 预处理"],
            ["BIT（树状数组）", "初始化 bit[i] = i &amp; -i（全 1），单次查排名 + 删除 O(log n)"],
        ]),
    ],
    cover="覆盖：康托展开定义 / 逆展开 / 树状数组骨架",
    think=[
        ("当排列长度 n = 10<sup>6</sup> 且排名对 998244353 取模时，康托展开需要高精度吗？逆康托展开还能做吗？",
         "结论：求排名（康托展开）完全不需要高精度，直接模 998244353 计算即可；但给定取模后的排名无法还原出原排列（不能做逆康托展开）。"
         "理由：康托展开公式 1 + ∑ c<sub>i</sub> · (n - i)! 只涉及加法与乘法，对模数完全兼容；"
         "而逆康托展开要求从高位到低位用真实整数对 (n - i)! 做带余除法来提取唯一的阶乘进制系数 c<sub>i</sub>，取模后余数信息已经丢失，除法不再唯一。"
         "常见错路：在 n &gt; 20 时试图先用 long long 算完完整排名再最后取模，导致 (n - i)! 瞬间溢出。"),
    ],
))

SEC.append(DERIVE(
    "康托展开按首位分歧分类计数证明",
    [P("问题：为什么只要统计每一位的右侧更小数 c<sub>i</sub> 并乘以 (n - i)! 再求和加 1，就能不重不漏地数出所有比当前排列小的排列？")],
    [("① 按与目标排列 a 的「首个不同位置 i」做互斥划分",
      [P("任意一个字典序严格小于 a 的排列 b，必然存在唯一位置 i（1 ≤ i ≤ n），"
         "满足前 i - 1 位完全相同（b<sub>1..i-1</sub> = a<sub>1..i-1</sub>），且第 i 位满足 b<sub>i</sub> &lt; a<sub>i</sub>。"),
       P("因为 b 是全排列，b<sub>i</sub> 必须从「未在前 i - 1 位出现且严格小于 a<sub>i</sub> 的数」中挑选，恰好有 c<sub>i</sub> 种选法；"
         "选定 b<sub>i</sub> 后，剩下的 n - i 个数在后 n - i 位任意摆放都严格小于 a，贡献 c<sub>i</sub> · (n - i)! 个排列。")],
      [P("验证：对排列 a = [2, 3, 1]：i = 1 时右侧比 2 小的有 {1}（c<sub>1</sub>=1，贡献 1×2!=2：即 123, 132）；"
         "i = 2 时右侧比 3 小的有 {1}（c<sub>2</sub>=1，贡献 1×1!=1：即 213）；i = 3 时 c<sub>3</sub>=0。"
         "比它小的共 2 + 1 = 3 个，故排名为 3 + 1 = 4（第 4 个确为 231）。")]),
     ("② 为什么 bit[i] = i &amp; -i 可 O(n) 初始化全 1 树状数组",
      [P("树状数组节点 i 维护的区间是 (i - lowbit(i), i]，区间长度恰好等于 lowbit(i) = i &amp; -i。"
         "当每个位置初始值均为 1 时，直接令 bit[i] = i &amp; -i 即可在 O(n) 内一步建好全 1 树状数组，比循环调用 n 次 add 少一个 log 因子。")],
      [P("验证：n = 4 时，bit[1..4] = {1, 2, 1, 4}，分别对应区间 [1,1]、[1,2]、[3,3]、[1,4] 的元素个数，完全准确。")])],
    [P("结论：按首个不同位划分互斥且完备，配合树状数组维护剩余集合即可在 O(n log n) 内算出任意大排列的字典序排名。")],
    cover="覆盖：康托展开双射证明 / 树状数组优化",
))

SEC.append(WALK(
    "康托展开落地：O(n log n) 求排列字典序排名",
    [P('例题 · 【模板】康托展开 · <a href="https://www.luogu.com.cn/problem/P5367" target="_blank" rel="noopener">洛谷 P5367</a> '
       '<span class="badge diff">提高</span> —— 给定 1..n 的一个排列（1 ≤ n ≤ 10<sup>6</sup>），'
       '求该排列在所有 1..n 全排列中的字典序排名（从 1 开始），对 998244353 取模。')],
    [("① 预处理阶乘与全 1 树状数组",
      [C(r'''fac[0] = 1;
for (int i = 1; i <= n; ++i) {
    fac[i] = fac[i - 1] * i % MOD;
    bit[i] = i & -i;                      // O(n) 构造全 1 树状数组
}''', "O(n) 初始化"),
       DIAG("flow", cap="树状数组 O(n log n) 康托展开排名计算流程", items=[
           "O(n) 预处理 fac[0..n] 与全 1 树状数组 bit[i] = i & -i，ans = 1",
           "从 i = 1 到 n 顺序扫描排列元素 a[i]",
           {"c": "long long c = ask(a[i] - 1);", "t": "查询尚未出现且严格小于 a[i] 的个数"},
           {"c": "ans = (ans + c * fac[n - i]) % MOD; add(a[i], -1);", "t": "累加本位贡献并将 a[i] 从树状数组删去"},
           "循环结束，输出 ans",
       ])],
      [P("先查 ask(a[i] - 1) 再执行 add(a[i], -1)，确保每次查询统计的都是严格位于 i 右侧的更小元素。")]),
     ("② 完整程序（P5367 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
const long long MOD = 998244353LL;

int n, a[MAXN], bit[MAXN];
long long fac[MAXN];

void add(int x, int v) {
    for (; x <= n; x += x & -x) bit[x] += v;
}

int ask(int x) {
    int s = 0;
    for (; x > 0; x -= x & -x) s += bit[x];
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    fac[0] = 1;
    for (int i = 1; i <= n; ++i) {
        fac[i] = fac[i - 1] * i % MOD;
        bit[i] = i & -i;
    }
    long long ans = 1;
    for (int i = 1; i <= n; ++i) {
        long long c = ask(a[i] - 1);
        ans = (ans + c * fac[n - i]) % MOD;
        add(a[i], -1);
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(n log n)，空间 O(n)。n = 10<sup>6</sup> 时仅需约 16 MB 内存，运行时间在 150 ms 以内。")])],
    [P("竞赛用法：求排列字典序排名直接套「树状数组 + 阶乘」；若从右向左倒序扫描，则初始化全 0，每步先查 ask(a[i] - 1) 再执行 add(a[i], 1)，与本代码完全等价。")],
    cover="覆盖：洛谷 P5367 / 康托展开落地",
    tags=["模型：排列字典序排名", "O(n log n)", "坑：忘记初始 ans=1"],
    think=[
        ("把康托展开改成「从右到左倒序扫，初始全 0 树状数组，每次查 ask(a[i] - 1) 后 add(a[i], +1)」，结果会变吗？两种写法各有什么优势？",
         "结论：结果完全相同，两种写法计算的 c<sub>i</sub> 逐位相等。"
         "理由：因为 a 是 1..n 的全排列，「未在前 i - 1 位出现且小于 a<sub>i</sub> 的数」与「出现在后缀 a[i+1..n] 中且小于 a<sub>i</sub> 的数」严格是同一个集合。"
         "从左到右维护剩余集合的写法能无缝推广到逆康托展开（查找剩余第 k 小）；从右到左则免去了初始化全 1 的步骤，本质就是按位置带权统计逆序对。"
         "常见错路：改成从右到左扫描时，顺手把乘数 fac[n - i] 误写成了 fac[i - 1]，导致低位高位颠倒。"),
    ],
))

# ================================================================ 主题 2：卡特兰数与格路反射
SEC.append(INTRO(
    "卡特兰数：前缀不越界计数与格路反射法",
    what=[
        P("卡特兰数 C<sub>n</sub>（1, 1, 2, 5, 14, 42, 132, …）刻画「由 n 个 +1 与 n 个 -1 组成、且任意前缀和 ≥ 0 的序列总数」。"
          "其等价闭式为 <b>C<sub>n</sub> = C(2n, n) - C(2n, n - 1) = C(2n, n) / (n + 1)</b>。")
    ],
    can=[L([
        "秒杀五大经典同构模型：n 对合法括号串、n 节点不同二叉树形态、n 元素合法出栈序列、凸 (n+2) 边形三角剖分、(0,0) 到 (n,n) 不越过 y = x 的格路数；",
        "质数模 O(n) 预处理阶乘直接套闭式；非质数模 O(n) 分解质因数消去分母；小 n 无模 O(n<sup>2</sup>) 用卷积递推 C<sub>n</sub> = ∑<sub>i=0..n-1</sub> C<sub>i</sub> C<sub>n-1-i</sub>。"
    ])],
    frame=[
        T(["卡特兰数公式", "形式", "最佳适用场景"], [
            ["格路反射式", "C(2n, n) - C(2n, n - 1)", "质数模、或推广到 n ≠ m 的一般前缀约束"],
            ["标准闭式", "C(2n, n) / (n + 1)", "质数模 O(n)，或非质数模分解质因数约分（P3200）"],
            ["线性递推式", "C<sub>n</sub> = C<sub>n-1</sub> · (4n - 2) / (n + 1)", "质数模且不需要组合数表、或高精度单次递推"],
            ["卷积递推式", "C<sub>n</sub> = ∑<sub>i=0..n-1</sub> C<sub>i</sub> C<sub>n-1-i</sub>", "任意合数模小规模 n ≤ 5000（零除法）"],
        ]),
        DIAG("matrix", cap="格路计数 DP 表（从 (0,0) 到 (3,3) 不越过对角线 y = x，最终 C_3 = 5）",
             head_row=["x=0", "x=1", "x=2", "x=3"],
             head_col=["y=3", "y=2", "y=1", "y=0"],
             rows=[
                 ["", "", "", "5"],
                 ["", "", "2", "5"],
                 ["", "1", "2", "3"],
                 ["1", "1", "1", "1"],
             ],
             hl=[(0, 3), (1, 2), (2, 1), (3, 0)],
             note="高亮格位于对角线 y = x，其数值恰好依次为 C_0=1, C_1=1, C_2=2, C_3=5"),
    ],
    cover="覆盖：卡特兰数公式族 / 同构模型 / 格路图",
))

SEC.append(DERIVE(
    "格路反射法证明泛化卡特兰公式 C(n + m, m) - C(n + m, m - 1)",
    [P("问题：用 n 个 1 和 m 个 0（n ≥ m）排成字符串，要求任意前缀中 1 的个数不少于 0 的个数，如何不靠 O(nm) DP 直接推出 O(1) 组合式？")],
    [("① 建模为不碰直线 y = x + 1 的格路",
      [P("把读到 1 视作向右走 1 步（x + 1），读到 0 视作向上走 1 步（y + 1）。"
         "总方案数是从 (0, 0) 走到 (n, m) 的全部格路数 C(n + m, m)；"
         "「某个前缀中 0 比 1 多」等价于路径至少碰触过一次非法直线 <b>y = x + 1</b>。")],
      [P("验证：n = 2, m = 1 时，总路径 C(3, 1) = 3 条（110, 101, 011），其中仅 011 经过点 (0, 1) 碰到了 y = x + 1。")]),
     ("② 沿 y = x + 1 对首次碰触前缀做对称反射，建立精确双射",
      [P("对任意非法路径，取它<b>第一次</b>碰触直线 y = x + 1 的交点 P，把从起点 (0, 0) 到 P 的这一段关于直线 y = x + 1 做轴对称翻折（向右变向上、向上变向右）。"),
       P("起点 (0, 0) 关于 y = x + 1 的对称点恰好是 <b>(-1, 1)</b>！翻折后得到一条从 (-1, 1) 到 (n, m) 的任意格路；"
         "反之，任意从 (-1, 1) 到 (n, m) 的格路因起点在直线上方、终点在直线下方（n ≥ m），必与 y = x + 1 相交，把到首次交点的一段翻折回去就唯一还原非法路径。"),
       P("从 (-1, 1) 到 (n, m) 需向右走 n + 1 步、向上走 m - 1 步，总计 C(n + m, m - 1) 条！故合法路径数为 <b>C(n + m, m) - C(n + m, m - 1)</b>。")],
      [P("验证：令 n = m 得卡特兰数 C(2n, n) - C(2n, n - 1)；取 n = 3, m = 3 得 C(6, 3) - C(6, 2) = 20 - 15 = 5 = C<sub>3</sub>。")])],
    [P("结论：凡是「两类操作前缀差不越过单条斜线 y = x + k」的计数，均可沿该直线翻折起点，一步得到两组合数之差。")],
    cover="覆盖：格路反射双射证明 / 泛化卡特兰数",
))

SEC.append(WALK(
    "用法 · 格路反射法落地：带前缀约束的 0/1 串计数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1641" target="_blank" rel="noopener">洛谷 P1641 [SCOI2010] 生成字符串</a> '
       '<span class="badge diff">提高+</span> —— 把 n 个 1 和 m 个 0 组成字符串（1 ≤ m ≤ n ≤ 10<sup>6</sup>），'
       '要求任意前缀中 1 的个数不少于 0 的个数，求方案数 mod 20100403（质数）。')],
    [("① 预处理 0..n+m 的阶乘与阶乘逆元",
      [C(r'''const long long MOD = 20100403LL;
// 线性预处理 fac[0..n+m] 与 invf[0..n+m]
long long C(int a, int b) {
    if (b < 0 || b > a) return 0;
    return fac[a] * invf[b] % MOD * invf[a - b] % MOD;
}''', "组合数辅助函数")],
      [P("20100403 是质数且严格大于 n + m ≤ 2×10<sup>6</sup>，因此所有 1..(n+m) 均有逆元，可直接套用反射式相减。")]),
     ("② 完整程序（P1641 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 20100403LL;
const int MAXN = 2000005;
long long fac[MAXN], invf[MAXN];

long long qpow(long long a, long long b) {
    long long r = 1;
    for (a %= MOD; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

long long C(int a, int b) {
    if (b < 0 || b > a) return 0;
    return fac[a] * invf[b] % MOD * invf[a - b] % MOD;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    int lim = n + m;
    fac[0] = 1;
    for (int i = 1; i <= lim; ++i) fac[i] = fac[i - 1] * i % MOD;
    invf[lim] = qpow(fac[lim], MOD - 2);
    for (int i = lim; i >= 1; --i) invf[i - 1] = invf[i] * i % MOD;
    long long ans = (C(n + m, m) - C(n + m, m - 1) + MOD) % MOD;
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(n + m)，空间 O(n + m)。若 m = 0，C(n, -1) 返回 0，答案自动正确为 1；减法后必须加 MOD 再取模防止负数。")])],
    [P("竞赛用法：只要看到「前缀 A 数量始终 ≥ B 数量」或「合法出栈 / 括号 / 二叉树计数」，立刻识别为卡特兰数或格路反射模型；若模数非质数，改用质因数分解消分母（见挑战 2）。")],
    cover="覆盖：格路反射法 / 洛谷 P1641",
    tags=["模型：格路反射 / 卡特兰", "O(n + m)", "坑：减法负余数"],
    think=[
        ("如果题目把模数 20100403 换成任意合数 P（例如 P = 10<sup>9</sup> 或任意输入），还能用 C(2n, n) / (n + 1) 乘逆元吗？该如何求解？",
         "结论：模数不是质数时，n + 1 与阶乘分母可能和模数不互质，逆元不存在，不能直接除或乘逆元。"
         "理由：此时应改用算术基本定理，线性筛出 1..2n 的最小质因子，把分子 (2n)! 记 +1、分母 n! 与 (n+1)! 记 -1，"
         "从大到小把合数贡献下传给质因子，得到每个质数 p 的非负净指数 e<sub>p</sub>，最后直接用快速幂连乘 ∏ p<sup>e<sub>p</sub></sup> mod P，全程零除法（详见挑战 2）。"
         "常见错路：没确认模数是否质数就套费马小定理 invf[lim] = qpow(fac[lim], P - 2)，在合数模上全部 WA。"),
    ],
))

# ================================================================ 主题 3：斯特林数与贝尔数
SEC.append(INTRO(
    "第一类/第二类斯特林数与贝尔数：圆排列与集合划分计数",
    what=[
        P("三者均用于刻画「n 个互异元素的分组结构」："),
        L([
            "<b>第一类斯特林数 s(n, k)</b>（记作 [n, k]）：将 n 个不同元素排成 k 个非空圆排列（等价于恰有 k 个循环的置换）的方案数；",
            "<b>第二类斯特林数 S(n, k)</b>（记作 {n, k}）：将 n 个不同元素划分为 k 个非空无标号集合（相同非空盒子）的方案数；",
            "<b>贝尔数 B<sub>n</sub></b>：将 n 个不同元素划分为任意个非空无标号集合的总方案数，满足 B<sub>n</sub> = ∑<sub>k=0..n</sub> S(n, k)。"
        ])
    ],
    can=[L([
        "O(n<sup>2</sup>) 递推预处理整张表：s(n, k) = s(n-1, k-1) + (n - 1)·s(n-1, k)；S(n, k) = S(n-1, k-1) + k·S(n-1, k)；",
        "第二类斯特林数容斥通项：S(n, k) = (1/k!) ∑<sub>i=0..k</sub> (-1)<sup>k-i</sup> C(k, i) i<sup>n</sup>，支持 O(k log n) 单点求值；",
        "通常幂转下降幂恒等式：x<sup>n</sup> = ∑<sub>k=0..n</sub> S(n, k) x<sup><u>k</u></sup>，常用来化简高次幂求和 ∑ i<sup>k</sup> C(n, i)。"
    ])],
    frame=[
        DIAG("compare", cap="第一类斯特林数 vs 第二类斯特林数与贝尔数速查对比",
             left=("第一类 s(n, k)（圆排列 / 置换环）", [
                 "递推：s(n,k) = s(n-1,k-1) + (n-1)·s(n-1,k)",
                 "第 n 个元素可独开新环，或插在已有 n-1 个元素任一左侧",
                 "行和恒等于全排列数：∑_{k=0..n} s(n, k) = n!",
             ]),
             right=("第二类 S(n, k) 与贝尔数 B_n（集合划分）", [
                 "递推：S(n,k) = S(n-1,k-1) + k·S(n-1,k)",
                 "第 n 个元素可独开新盒，或放进已有 k 个非空盒之一",
                 "行和即为贝尔数：B_n = ∑_{k=0..n} S(n, k)",
             ])),
        T(["n", "S(n, 1)", "S(n, 2)", "S(n, 3)", "S(n, 4)", "S(n, 5)", "贝尔数 B<sub>n</sub>"], [
            ["1", "1", "0", "0", "0", "0", "1"],
            ["2", "1", "1", "0", "0", "0", "2"],
            ["3", "1", "3", "1", "0", "0", "5"],
            ["4", "1", "7", "6", "1", "0", "15"],
            ["5", "1", "15", "25", "10", "1", "52"],
        ]),
    ],
    cover="覆盖：两类斯特林数与贝尔数定义 / 递推 / 对照表",
))

SEC.append(DERIVE(
    "第二类斯特林数递推与二项式容斥通项推导",
    [P("问题：为什么「不同球放相同非空盒」既满足简单的二维递推，又能写成不含递推的 O(k log n) 单点容斥通项？")],
    [("① 组合递推 S(n, k) = S(n - 1, k - 1) + k · S(n - 1, k)",
      [P("考察第 n 个球的去向，分两种互斥情形："),
       P("1. 独占一个新盒：前 n - 1 个球需占满其余 k - 1 个相同非空盒，方案数 S(n - 1, k - 1)；"),
       P("2. 并入已有盒子：前 n - 1 个球已分成 k 个非空集合，因为每个集合里已有不同编号的球，这 k 个集合已经彼此互异，第 n 个球有 k 种选择，方案数 k · S(n - 1, k)。")],
      [P("验证：S(4, 2) = S(3, 1) + 2 · S(3, 2) = 1 + 2×3 = 7（4 个元素分 2 组：1+3 型有 4 种，2+2 型有 3 种，合计 7 种）。")]),
     ("② 容斥通项 S(n, k) = (1 / k!) ∑<sub>i=0..k</sub> (-1)<sup>k-i</sup> C(k, i) i<sup>n</sup>",
      [P("先把 k 个相同盒子临时标上号 1..k（最后除以 k! 消去盒子顺序）。"
         "允许空盒时每球有 k 种去向，共 k<sup>n</sup> 种；用容斥扣掉至少有 j 个指定盒为空的方案 C(k, j)(k - j)<sup>n</sup>，"
         "令 i = k - j 即得非空有标号方案数 ∑<sub>i=0..k</sub> (-1)<sup>k-i</sup> C(k, i) i<sup>n</sup>，再除以 k! 即证！")],
      [P("验证：S(4, 2) = (1 / 2!) · [C(2, 2)·2<sup>4</sup> - C(2, 1)·1<sup>4</sup> + 0] = (16 - 2) / 2 = 7，与递推完全一致。")])],
    [P("结论：小规模打全表用 O(n<sup>2</sup>) 递推；大 n 单点求某一个 S(n, k) 用 O(k log n) 容斥通项（若还需一整行则用 NTT 卷积）。")],
    cover="覆盖：第二类斯特林数递推与容斥公式",
))

SEC.append(WALK(
    "用法 · 第二类斯特林数落地：小朋友的球（高精度递推）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1655" target="_blank" rel="noopener">洛谷 P1655 小朋友的球</a> '
       '<span class="badge diff">普及+/提高</span> —— 多组输入（至 EOF），给定 N 个不同球与 M 个相同盒子（1 ≤ N, M ≤ 100），'
       '求每个盒子至少放一个球的方案数 S(N, M)（不取模，需高精度）。')],
    [("① 极简压位高精度算术（支持加与乘单精度）",
      [C(r'''const int BASE = 1000000000;
using Big = vector<int>;

Big add_big(const Big &a, const Big &b) {
    Big c;
    long long carry = 0;
    for (size_t i = 0; i < max(a.size(), b.size()) || carry; ++i) {
        if (i < a.size()) carry += a[i];
        if (i < b.size()) carry += b[i];
        c.push_back((int)(carry % BASE));
        carry /= BASE;
    }
    return c;
}''', "压 9 位高精度加法")],
      [P("S(100, 50) 超过 115 位十进制数，远超 __int128；用 base = 10<sup>9</sup> 的 vector&lt;int&gt; 仅需十余个块就能精确存储。")]),
     ("② 完整程序（P1655 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int BASE = 1000000000;
using Big = vector<int>;

Big add_big(const Big &a, const Big &b) {
    Big c;
    long long carry = 0;
    for (size_t i = 0; i < max(a.size(), b.size()) || carry; ++i) {
        if (i < a.size()) carry += a[i];
        if (i < b.size()) carry += b[i];
        c.push_back((int)(carry % BASE));
        carry /= BASE;
    }
    return c;
}

Big mul_int(const Big &a, int k) {
    if (a.empty() || k == 0) return {};
    Big c;
    long long carry = 0;
    for (size_t i = 0; i < a.size() || carry; ++i) {
        if (i < a.size()) carry += 1LL * a[i] * k;
        c.push_back((int)(carry % BASE));
        carry /= BASE;
    }
    return c;
}

void print_big(const Big &a) {
    if (a.empty()) { cout << 0 << '\n'; return; }
    cout << a.back();
    for (int i = (int)a.size() - 2; i >= 0; --i)
        cout << setw(9) << setfill('0') << a[i];
    cout << '\n';
}

Big S[105][105];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    S[0][0] = {1};
    for (int n = 1; n <= 100; ++n) {
        for (int m = 1; m <= n; ++m) {
            S[n][m] = add_big(S[n - 1][m - 1], mul_int(S[n - 1][m], m));
        }
    }
    int n, m;
    while (cin >> n >> m) {
        if (m > n || m <= 0) cout << 0 << '\n';
        else print_big(S[n][m]);
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("预先一次性 O(N<sup>2</sup> · L) 打出 100×100 全表（L ≤ 14 为高精度块数），之后每组询问 O(L) 直接输出；注意输出中间块必须补足 9 位前导零。")])],
    [P("竞赛用法：识别出「不同球放相同非空盒」即第二类斯特林数；若改问「允许空盒」，只需对 m = 1..min(N, M) 求和（M ≥ N 时即为贝尔数 B<sub>N</sub>）。")],
    cover="覆盖：第二类斯特林数 / 洛谷 P1655",
    tags=["模型：球盒划分 / 斯特林数", "O(N^2)", "坑：压位补前导零"],
    think=[
        ("把「n 个不同球放 k 个相同非空盒」改成「允许空盒」，方案数是什么？能直接算 k<sup>n</sup> / k! 吗？",
         "结论：允许空盒时答案为 ∑<sub>i=1..min(n, k)</sub> S(n, i)（当 k ≥ n 时恰好等于贝尔数 B<sub>n</sub>）；绝对不能算 k<sup>n</sup> / k!。"
         "理由：盒子无标号时，恰好用了 i 个非空盒的任意划分，其余 k - i 个空盒彼此完全等价，不存在挑哪 i 个盒的组合系数 C(k, i)；"
         "而 k<sup>n</sup> 中不同空盒数量的方案在盒子重排下的对称度各不相同（例如全放一盒只对应 k 种，两非空盒对应 k(k-1) 种），因此根本不能统一除以 k!。"
         "常见错路：对无标号盒子随意除以 k! 消序，在允许空盒或存在空集时直接算成小数甚至 WA。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（康托展开漏加 1 或阶乘下标错位）：</b>第 i 位后面还有 n - i 个元素，乘数必须是 fac[n - i] 而非 fac[i]；且若题目规定排名从 1 开始，初始值必须设为 ans = 1。",
    "<b>错 2（第一类与第二类斯特林数系数写反）：</b>第一类是 (n - 1)·s(n - 1, k)（新元素插在已有 n - 1 个元素后），第二类是 k·S(n - 1, k)（新元素选已有 k 个盒子之一），切勿混淆。",
    "<b>错 3（压位高精度输出漏补前导零）：</b>base = 10<sup>9</sup> 时除最高位外，每个低位块必须用 setw(9) &lt;&lt; setfill('0') 补齐 9 位，否则中间块数值小于 10<sup>8</sup> 时会吞掉中间的 0。",
    "<b>错 4（合数模卡特兰数强求逆元）：</b>遇到类似 P3200 模数不保证质数的题，不能用 C(2n, n) · inv(n + 1)，必须用线性筛分解质因数约去分母。",
]))

SEC.append(REPRO(
    "合上页面，分别默写树状数组康托展开、格路反射法公式，以及第一类/第二类斯特林数与贝尔数递推方程。",
    "用暴力全排列枚举 n = 5 验证康托展开，用 BFS 枚举 n = 4 的合法括号串验证卡特兰数，用集合划分 DFS 验证 B<sub>1..5</sub> = 1, 2, 5, 15, 52。",
))

M = MATH("数学补给：通常幂、下降幂与斯特林数的代数桥梁", [
    P("在组合推式与多项式求和里，两类斯特林数承担着<b>普通幂 x<sup>n</sup></b> 与<b>下降幂 x<sup><u>k</u></sup> = x(x-1)…(x-k+1)</b> 之间基变换矩阵的角色："),
    L([
        "<b>普通幂 → 下降幂（第二类斯特林数）：</b>x<sup>n</sup> = ∑<sub>k=0..n</sub> S(n, k) x<sup><u>k</u></sup>。证明：左边表示把 n 个不同球放进 x 个有标号盒（允许空盒）的方案数；右边枚举实际用了 k 个非空盒，先划分成 k 组（S(n, k)）再给这 k 组分配互异盒号（x<sup><u>k</u></sup>）。",
        "<b>下降幂 → 普通幂（带符号第一类斯特林数）：</b>x<sup><u>n</u></sup> = ∑<sub>k=0..n</sub> (-1)<sup>n-k</sup> s(n, k) x<sup>k</sup>；上升幂则全为正号 x<sup><span style='text-decoration:overline'>n</span></sup> = ∑<sub>k=0..n</sub> s(n, k) x<sup>k</sup>。",
        "<b>典型威力：</b>求 ∑<sub>i=0..n</sub> C(n, i) i<sup>k</sup> 时，把 i<sup>k</sup> 展开成 ∑ S(k, j) i<sup><u>j</u></sup>，再利用吸收恒等式 C(n, i) i<sup><u>j</u></sup> = n<sup><u>j</u></sup> C(n - j, i - j)，即可在 O(k<sup>2</sup>) 内干掉高次幂组合求和！"
    ]),
])

CHECK = [
    "能独立写出 O(n log n) 树状数组康托展开，并说明为何取模后无法做逆康托展开。",
    "能手绘并口述格路反射法证明，快速识别卡特兰数的五大同构模型。",
    "能准确区分第一类斯特林数、第二类斯特林数与贝尔数的组合意义和递推系数。",
    "面对非质数模下的卡特兰数（如 P3200），能熟练用线性筛最小质因子分解约分求解。",
]

CH1 = CH(
    "[SCOI2010] 生成字符串（单阶乘化简版）", "P1641", "提高+", "https://www.luogu.com.cn/problem/P1641",
    [P("将 n 个 1 和 m 个 0 组成长度为 n + m 的 01 串（1 ≤ m ≤ n ≤ 10<sup>6</sup>），要求任意前缀中 1 的个数不少于 0 的个数，求方案数 mod 20100403。"
       "请尝试把反射式 C(n+m, m) - C(n+m, m-1) 进一步通分化简为单一乘积式，并验证其对 m = 0 也无需特判。")],
    sample="输入：\n2 1\n\n输出：\n2",
    hint=[
        "把 C(n + m, m) - C(n + m, m - 1) 按阶乘展开通分，提取公因式 (n + m)! / (m! (n + 1)!)。",
        "化简后会发现结果恰好等于 C(n + m, m) · (n - m + 1) / (n + 1)，当 n = m 时正好退化为卡特兰数闭式 C(2n, n) / (n + 1)！",
    ],
    idea=[
        "代数通分：C(n+m, m) - C(n+m, m-1) = (n+m)! / (m! (n+1)!) · [(n + 1) - m] = (n+m)! · (n - m + 1) / (m! · (n + 1)!)。",
        "由于 MOD = 20100403 是大于 n + m 的质数，只需线性算一次阶乘 (n + m)!，再对分母 m! · (n + 1)! 求一次快速幂逆元即可，甚至不需要开 invf 数组，空间 O(1)！",
        "时间 O(n + m)，额外空间 O(1)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 20100403LL;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (a %= MOD; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    long long num = 1, den = 1;
    for (int i = 1; i <= n + m; ++i) {
        num = num * i % MOD;
        if (i == m) den = den * num % MOD;
        if (i == n + 1) den = den * num % MOD;
    }
    if (m == 0) {
        cout << 1 << '\n';
        return 0;
    }
    long long ans = num * (n - m + 1) % MOD * qpow(den, MOD - 2) % MOD;
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("num * (n - m + 1) / (m! * (n + 1)!)", "利用通分把两个组合数之差合并成一个分数，免去全部阶乘数组，实现 O(1) 额外空间。"),
        ("if (m == 0) return 1", "当 m = 0 时 n + 1 > n + m，循环不会触及 i == n + 1，单独返回 1 保证边界完整。"),
    ],
    pitfalls=[
        "若 m > n，不存在任意前缀 1 不少于 0 的串，应直接输出 0（本题数据保证 m ≤ n）。",
        "只用一次循环收集 fac[m] 和 fac[n+1] 时，务必注意 m == n + 1 不会发生（因为 m ≤ n），但 m == 0 会使 n + 1 超过循环上界 n + m。",
    ],
)

CH2 = CH(
    "[HNOI2009] 有趣的数列", "P3200", "省选-", "https://www.luogu.com.cn/problem/P3200",
    [P("将 1..2n 填入长度为 2n 的数列（1 ≤ n ≤ 10<sup>6</sup>），要求所有奇数位严格递增、所有偶数位严格递增，"
       "且对任意 1 ≤ i ≤ n 有 a<sub>2i-1</sub> &lt; a<sub>2i</sub>。求合法数列总数对 P（1 ≤ P ≤ 10<sup>9</sup>，<b>不保证 P 为质数</b>）取模。")],
    sample="输入：\n3 10\n\n输出：\n5",
    hint=[
        "把 1, 2, …, 2n 从小到大依次放进数列里：为了满足奇/偶位各自递增，每个新数只能放到「最靠前的空奇数位」或「最靠前的空偶数位」。",
        "为了满足 a<sub>2i-1</sub> &lt; a<sub>2i</sub>，任意时刻已填奇数位个数必须 ≥ 已填偶数位个数——这正是卡特兰数 C<sub>n</sub>！但 P 不是质数，如何无除法算出 (2n)! / (n! (n+1)!) mod P？",
    ],
    idea=[
        "模型转化为卡特兰数 C<sub>n</sub> = (2n)! / (n! (n + 1)!) = ∏<sub>i=n+2..2n</sub> i / ∏<sub>i=2..n</sub> i。",
        "由于 P 不一定是质数，用线性筛预处理 2..2n 每个数的最小质因子 mp[i]；开指数桶 cnt[1..2n]，给 [n+2, 2n] 记 +1，给 [2, n] 记 -1。",
        "从 i = 2n 倒序枚举到 2：若 i 是合数（mp[i] ≠ i），就把 cnt[i] 累加给 cnt[mp[i]] 和 cnt[i / mp[i]] 并清零 cnt[i]。",
        "倒序下传结束后，所有合数都被拆成质因子且每个质数 p 的净指数 cnt[p] ≥ 0，直接快速幂连乘 ∏ p<sup>cnt[p]</sup> mod P 即可。时间 O(n)，零除法、适用任意模数！",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 2000005;
int mp[MAXN], pri[MAXN / 10], pcnt;
int cnt[MAXN];

long long qpow(long long a, long long b, long long mod) {
    long long r = 1;
    for (a %= mod; b; b >>= 1, a = a * a % mod)
        if (b & 1) r = r * a % mod;
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long P;
    cin >> n >> P;
    int lim = 2 * n;
    for (int i = 2; i <= lim; ++i) {
        if (!mp[i]) { mp[i] = i; pri[++pcnt] = i; }
        for (int j = 1; j <= pcnt && 1LL * i * pri[j] <= lim; ++j) {
            mp[i * pri[j]] = pri[j];
            if (i % pri[j] == 0) break;
        }
    }
    for (int i = n + 2; i <= lim; ++i) cnt[i] = 1;
    for (int i = 2; i <= n; ++i) cnt[i] = -1;
    for (int i = lim; i >= 2; --i) {
        if (mp[i] != i) {
            cnt[mp[i]] += cnt[i];
            cnt[i / mp[i]] += cnt[i];
            cnt[i] = 0;
        }
    }
    long long ans = 1 % P;
    for (int j = 1; j <= pcnt; ++j) {
        int p = pri[j];
        if (cnt[p] > 0) ans = ans * qpow(p, cnt[p], P) % P;
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("mp[i * pri[j]] = pri[j]", "线性筛顺手记录每个数的最小质因子，为 O(n) 批量质因数分解铺路。"),
        ("for (int i = lim; i >= 2; --i)", "倒序把合数的指数一次性拆给 mp[i] 与 i / mp[i]，比对每个数单独试除分解快一个 log 因子。"),
        ("long long ans = 1 % P", "防止极端输入 P = 1 时输出 1 而非 0。"),
    ],
    pitfalls=[
        "分子区间是 [n + 2, 2n]、分母区间是 [2, n]，切勿把 n + 1 漏留在分子里导致算成 C(2n, n) 而非 C_n。",
        "线性筛与 cnt 数组上界必须是 2n = 2×10^6，开成 10^6 会直接数组越界 RE。",
    ],
)

LESSONS = [LESSON(
    51, "经典组合数列与康托展开：卡特兰数、斯特林数与贝尔数",
    "打通竞赛四大高频组合工具：O(n log n) 康托展开、卡特兰数格路反射法、两类斯特林数与贝尔数。",
    80, ["卡特兰数", "斯特林数", "贝尔数", "康托展开"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：康托展开、卡特兰数、斯特林数与贝尔数", "《具体数学》第 6 章特殊数"],
)]
