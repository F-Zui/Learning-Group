# -*- coding: utf-8 -*-
"""第 49 节 · 杜教筛与 Min_25 筛思想"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "线性筛求积性函数前缀和 S(n) = ∑<sub>i=1..n</sub> f(i) 需要 O(n) 时间与空间，"
    "一旦 n 达到 10<sup>9</sup> ~ 10<sup>10</sup> 便彻底无法承受。"
    "本节介绍两条亚线性求和路线：<b>杜教筛</b>利用狄利克雷卷积配凑伴随函数，在 O(n<sup>2/3</sup>) 时间内完成求值；"
    "<b>Min_25 筛</b>则将质数与合数分两阶段动态规划，解决配不出卷积的更一般积性函数，复杂度 O(n<sup>3/4</sup> / log n)。"
))
SEC.append(Q(
    "核心跃迁：杜教筛靠「选对 g 把难算前缀和包进 O(1) 卷积和」，Min_25 筛靠「先筛质数处多项式和，再按最小质因子拼回全部合数」。"
))

# ================================================================ 主题 1：杜教筛
SEC.append(INTRO(
    "杜教筛：用狄利克雷卷积把前缀和压到 O(n<sup>2/3</sup>)",
    what=[
        P("杜教筛针对积性函数（甚至任意数论函数）f 的前缀和 S(n) = ∑<sub>i=1..n</sub> f(i)，"
          "通过构造合适的伴随函数 g（满足 g(1) ≠ 0），将 S(n) 改写成含 S(⌊n/d⌋) 的递归式，"
          "再结合前 B ≈ n<sup>2/3</sup> 项线性筛预处理、数论分块与记忆化，把时间复杂度从 O(n) 压低到 O(n<sup>2/3</sup>)。")
    ],
    can=[L([
        "快速求解 ∑φ(i)、∑μ(i)、∑i·φ(i)、∑i<sup>2</sup>·φ(i) 等经典数论函数前缀和，时间 O(n<sup>2/3</sup>)、空间 O(n<sup>2/3</sup>)；",
        "支持 n ≤ 2×10<sup>10</sup>（配合取模），多组询问之间若用哈希表缓存则可直接复用已算状态；",
        "适用边界：必须能找到函数 g，使 ∑<sub>i=1..n</sub> (f * g)(i) 与 ∑<sub>i=1..n</sub> g(i) 均可在 O(1)（或更低复杂度）内求出；若配不出 g，则需换用 Min_25 筛。"
    ])],
    frame=[
        C(r'''// 杜教筛核心递推骨架：g(1) * S(n) = sum_{fg}(n) - sum_{d=2..n} g(d) * S(n / d)
long long get_S(long long n) {
    if (n <= B) return pre[n];               // 小状态直接查线性筛前缀和
    if (auto it = memo.find(n); it != memo.end()) return it->second;
    long long res = sum_fg(n);               // O(1) 计算 ∑_{i=1..n} (f * g)(i)
    for (long long l = 2, r; l <= n; l = r + 1) {
        r = n / (n / l);
        res -= (sum_g(r) - sum_g(l - 1)) * get_S(n / l);
    }
    return memo[n] = res / g1;               // 模意义下改为乘 inv(g1)
}''', "杜教筛通用递归框架"),
        T(["目标函数 f(n)", "配凑函数 g(n)", "卷积结果 (f * g)(n)", "∑(f * g) 的 O(1) 表达式"], [
            ["μ(n)", "I(n) = 1", "ε(n) = [n = 1]", "1"],
            ["φ(n)", "I(n) = 1", "id(n) = n", "n(n + 1) / 2"],
            ["n · φ(n)", "id(n) = n", "id<sup>2</sup>(n) = n<sup>2</sup>", "n(n + 1)(2n + 1) / 6"],
            ["n<sup>2</sup> · φ(n)", "id<sup>2</sup>(n) = n<sup>2</sup>", "id<sup>3</sup>(n) = n<sup>3</sup>", "[n(n + 1) / 2]<sup>2</sup>"],
        ]),
        DIAG("steps", cap="杜教筛三阶段执行路线（以 n = 2×10^9 为例）",
             items=["线性筛预处理前 B = 2×10^6 项 f 与前缀和",
                    "配凑 g 写出 g(1)S(n) = ∑(f*g) - ∑_{d≥2} g(d)S(⌊n/d⌋)",
                    "数论分块合并相同 ⌊n/d⌋ 并记忆化大状态"]),
    ],
    cover="覆盖：杜教筛定义 / 常见配凑表 / 通用骨架",
    think=[
        ("预处理阈值 B 为什么取 n<sup>2/3</sup> 而不是 √n？如果只筛到 √n，总复杂度会退化成多少？",
         "结论：取 B = n<sup>2/3</sup> 才能使预处理与递归两部分平衡，达到最优 O(n<sup>2/3</sup>)；若只筛到 B = √n，总复杂度退化为 O(n<sup>3/4</sup>)。"
         "理由：未被预处理的递归状态只有形如 ⌊n/i⌋（i = 1..n/B）的大状态，每个状态做一次数论分块耗时 O(√(n/i))，"
         "求和积分得递归总耗时为 O(∑<sub>i=1..n/B</sub> √(n/i)) = O(n / √B)。令线性筛代价 B 与递归代价 n / √B 相等，解得 B = n<sup>2/3</sup>。"
         "常见错路：盲目把 B 开到 10<sup>7</sup> 导致预处理超时或数组爆内存，实际在 n &lt; 2<sup>31</sup> 时取 B ≈ 2×10<sup>6</sup> 最稳妥。"),
    ],
))

SEC.append(DERIVE(
    "杜教筛核心递推式与 O(n<sup>2/3</sup>) 复杂度证明",
    [P("问题：f(n) 是积性函数但直接求和没有封闭公式，如何在不遍历 1..n 的前提下建立 S(n) 的自相似递推？")],
    [("① 交换求和顺序，把 (f * g) 前缀和拆成 S(⌊n/d⌋) 的线性组合",
      [P("任选函数 g，把狄利克雷卷积 (f * g)(i) = ∑<sub>d|i</sub> g(d) f(i/d) 对 i = 1..n 求和，按除数 d 归类："),
       P("∑<sub>i=1..n</sub> (f * g)(i) = ∑<sub>d=1..n</sub> g(d) ∑<sub>k=1..⌊n/d⌋</sub> f(k) = ∑<sub>d=1..n</sub> g(d) S(⌊n/d⌋)。"),
       P("将 d = 1 单独提出来移项，立即得到：<b>g(1) S(n) = ∑<sub>i=1..n</sub> (f * g)(i) - ∑<sub>d=2..n</sub> g(d) S(⌊n/d⌋)</b>。")],
      [P("验证：取 n = 6, f = φ, g = I。右端 ∑(φ*I) = 6×7/2 = 21；d = 2..6 对应的 ⌊6/d⌋ 为 3, 2, 1, 1, 1，"
         "而 S<sub>φ</sub>(3)=4, S<sub>φ</sub>(2)=2, S<sub>φ</sub>(1)=1，故 S<sub>φ</sub>(6) = 21 - (4+2+1+1+1) = 12，"
         "与直接相加 φ(1..6) = 1+1+2+2+4+2 = 12 完全吻合。")]),
     ("② 状态封闭性：为什么记忆化表里最多只有 n / B 个状态？",
      [P("利用下取整嵌套恒等式 ⌊⌊n / a⌋ / b⌋ = ⌊n / (ab)⌋，无论递归深入多少层，传入的参数始终形如 ⌊n / k⌋。"),
       P("所有大于 B 的商值必满足 k = ⌊n / x⌋ &lt; n / B，因此大状态总数不超过 n / B 个；"
         "每个大状态借助记忆化只展开一次数论分块，且分块区间 [l, r] 内 g 的和用 sum_g(r) - sum_g(l-1) 在 O(1) 内算出。")],
      [P("验证：n = 100 时，先除以 3 得 33，再除以 4 得 8，恰好等于 ⌊100 / 12⌋ = 8，不会产生 ⌊n/k⌋ 集合之外的新参数。")]),
     ("③ 积分估算平衡点：B + n / √B 的最小值",
      [P("对所有大状态 ⌊n/i⌋（i = 1..⌊n/B⌋），第 i 个状态数论分块耗时 O(√(n/i))，叠加线性筛的 O(B)："
         "T(n) = O(B + ∫<sub>1</sub><sup>n/B</sup> √(n/x) dx) = O(B + n / √B)。令 B = n / √B 解得最优阈值 B = n<sup>2/3</sup>，总复杂度 O(n<sup>2/3</sup>)。")],
      [P("验证：当 n = 2×10<sup>9</sup> 时，n<sup>2/3</sup> ≈ 1.59×10<sup>6</sup>，预处理与递归操作量均在百万级，单组数据仅需数十毫秒。")])],
    [P("结论：只要能找到 g 使 ∑(f * g) 与 ∑g 均 O(1) 可求，杜教筛就能在 O(n<sup>2/3</sup>) 时间与空间内算出 S(n)。")],
    cover="覆盖：杜教筛递推推导 / 状态封闭性 / 阈值平衡",
))

SEC.append(WALK(
    "杜教筛落地：同时求 ∑φ(i) 与 ∑μ(i)",
    [P('例题 · 【模板】杜教筛 · <a href="https://www.luogu.com.cn/problem/P4213" target="_blank" rel="noopener">洛谷 P4213</a> '
       '<span class="badge diff">省选</span> —— 多组数据（T ≤ 10），给定正整数 n（n &lt; 2<sup>31</sup>），'
       '分别求 ∑<sub>i=1..n</sub> φ(i) 与 ∑<sub>i=1..n</sub> μ(i)（不取模）。')],
    [("① 线性筛预处理前 B = 2×10<sup>6</sup> 项前缀和",
      [C(r'''const int B = 2000000;
int pri[B / 10], pcnt;
bool vis[B + 5];
long long phi[B + 5], mu[B + 5];

void init() {
    phi[1] = 1; mu[1] = 1;
    for (int i = 2; i <= B; ++i) {
        if (!vis[i]) { pri[++pcnt] = i; phi[i] = i - 1; mu[i] = -1; }
        for (int j = 1; j <= pcnt && 1LL * i * pri[j] <= B; ++j) {
            int p = pri[j];
            vis[i * p] = true;
            if (i % p == 0) { phi[i * p] = phi[i] * p; mu[i * p] = 0; break; }
            phi[i * p] = phi[i] * (p - 1);
            mu[i * p] = -mu[i];
        }
    }
    for (int i = 1; i <= B; ++i) { phi[i] += phi[i - 1]; mu[i] += mu[i - 1]; }
}''', "线性筛预处理")],
      [P("利用每个合数只被最小质因子筛一次的性质，O(B) 同时算出 phi、mu 并原地转成前缀和，供递归出口直接 O(1) 查表。")]),
     ("② 记忆化递归与数论分块（防 32 位边界溢出）",
      [C(r'''unordered_map<long long, long long> mp_phi, mp_mu;

long long get_phi(long long n) {
    if (n <= B) return phi[n];
    if (auto it = mp_phi.find(n); it != mp_phi.end()) return it->second;
    long long res = n * (n + 1) / 2;
    for (long long l = 2, r; l <= n; l = r + 1) {
        r = n / (n / l);
        res -= (r - l + 1) * get_phi(n / l);
    }
    return mp_phi[n] = res;
}''', "杜教筛核心递归"),
       DIAG("flow", cap="杜教筛 get_phi(n) 执行与记忆化流程", items=[
           "传入当前规模 n",
           {"q": "n ≤ B？", "yes": "直接返回前缀和 phi[n]", "no": "查询记忆化表 mp_phi"},
           {"q": "mp_phi 命中？", "yes": "直接返回缓存值", "no": "res = n(n+1)/2，从 l = 2 启动数论分块"},
           {"c": "r = n / (n / l); res -= (r - l + 1) * get_phi(n / l);", "t": "块内 ⌊n/d⌋ 相同，递归累加并推进 l = r + 1"},
           "将 res 写入 mp_phi[n] 并返回",
       ])],
      [P("n 最大可达 2<sup>31</sup> - 1，循环变量 l、r 必须用 long long，否则当 r = n = 2<sup>31</sup> - 1 时，r + 1 在 int 下会溢出变成负数引发死循环。")]),
     ("③ 完整程序（P4213 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int B = 2000000;
int pri[B / 10], pcnt;
bool vis[B + 5];
long long phi[B + 5], mu[B + 5];
unordered_map<long long, long long> mp_phi, mp_mu;

void init() {
    phi[1] = 1; mu[1] = 1;
    for (int i = 2; i <= B; ++i) {
        if (!vis[i]) { pri[++pcnt] = i; phi[i] = i - 1; mu[i] = -1; }
        for (int j = 1; j <= pcnt && 1LL * i * pri[j] <= B; ++j) {
            int p = pri[j];
            vis[i * p] = true;
            if (i % p == 0) {
                phi[i * p] = phi[i] * p;
                mu[i * p] = 0;
                break;
            }
            phi[i * p] = phi[i] * (p - 1);
            mu[i * p] = -mu[i];
        }
    }
    for (int i = 1; i <= B; ++i) {
        phi[i] += phi[i - 1];
        mu[i] += mu[i - 1];
    }
}

long long get_phi(long long n) {
    if (n <= B) return phi[n];
    if (auto it = mp_phi.find(n); it != mp_phi.end()) return it->second;
    long long res = n * (n + 1) / 2;
    for (long long l = 2, r; l <= n; l = r + 1) {
        r = n / (n / l);
        res -= (r - l + 1) * get_phi(n / l);
    }
    return mp_phi[n] = res;
}

long long get_mu(long long n) {
    if (n <= B) return mu[n];
    if (auto it = mp_mu.find(n); it != mp_mu.end()) return it->second;
    long long res = 1;
    for (long long l = 2, r; l <= n; l = r + 1) {
        r = n / (n / l);
        res -= (r - l + 1) * get_mu(n / l);
    }
    return mp_mu[n] = res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    init();
    int T;
    cin >> T;
    while (T--) {
        long long n;
        cin >> n;
        cout << get_phi(n) << ' ' << get_mu(n) << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(B + T·n<sup>2/3</sup>)（缓存跨组复用更优），空间 O(B)。n = 2<sup>31</sup> - 1 时 n(n+1)/2 ≈ 2.3×10<sup>18</sup> &lt; 9.22×10<sup>18</sup>，在 signed 64 位内安全不溢出；若题目允许 n = 2<sup>31</sup> 则应将 n*(n+1) 改用 __int128 或先除 2 再乘。")])],
    [P("竞赛用法：莫比乌斯反演题做到最后一步出现 ∑<sub>d=1..n</sub> μ(d) 或 ∑<sub>d=1..n</sub> d<sup>k</sup> φ(d) 且 n ≥ 10<sup>8</sup> 时，直接挂杜教筛；高频坑为 l = r + 1 爆 int 与模数下未先取模导致平方/立方和溢出。")],
    cover="覆盖：洛谷 P4213 / 杜教筛模板落地",
    tags=["模型：积性函数前缀和", "O(n^(2/3))", "坑：r+1 爆 int"],
    think=[
        ("在 P4213 的多组数据里，能不能保留 mp_phi 和 mp_mu 不清空？如果改用数组下标 vis[N / x] 记忆化还能保留吗？",
         "结论：unordered_map 缓存应该保留不清空，但数组下标 vis[N / x] 写法必须在每组数据间清空。"
         "理由：S<sub>φ</sub>(x) 与 S<sub>μ</sub>(x) 只取决于自变量 x，与外层询问的 N 无关，因此以 x 为键的哈希表可跨组复用；"
         "而数组下标记忆化把大状态 x 映射到下标 N / x，下标与当前询问的 N 绑定，换一组不同的 N 后同一个下标对应的是完全不同的 x。"
         "常见错路：为了卡常改写成数组下标记忆化后忘记每组清空 vis，导致第二组数据全部读错。"),
    ],
))

# ================================================================ 主题 2：Min_25 筛
SEC.append(INTRO(
    "Min_25 筛：无需配凑卷积的通用积性函数前缀和",
    what=[
        P("Min_25 筛用于求解满足以下两个条件的积性函数 f 的前缀和 ∑<sub>i=1..n</sub> f(i)："
          "① 在质数处 f(p) 是关于 p 的低次多项式（或若干完全积性函数的线性组合）；"
          "② 在质数幂处 f(p<sup>k</sup>) 可 O(1) 快速计算。它将求解拆为「求所有质数处的前缀和 g」与「递归拼回所有合数 S」两个阶段。")
    ],
    can=[L([
        "无需构造狄利克雷卷积伴随函数，直接处理 f(p<sup>k</sup>) = p<sup>k</sup>(p<sup>k</sup>-1)、除数函数高次幂、质数计数 π(n) 等问题；",
        "时间复杂度 O(n<sup>3/4</sup> / log n)（空间仅 O(√n)），在 n ≤ 10<sup>10</sup> 时运行稳定在数百毫秒内；",
        "副产品：阶段一结束后，g(n, |P|) 直接给出 1..n 内所有质数的 k 次方和（k = 0 时即为质数个数 π(n)）。"
    ])],
    frame=[
        T(["核心数组 / 函数", "定义与空间复杂度"], [
            ["pri[1..pcnt]", "线性筛出的 ≤ √n 的全部质数，及各次幂前缀和 sp<sub>k</sub>[j] = ∑<sub>i=1..j</sub> p<sub>i</sub><sup>k</sup>"],
            ["w[1..m]", "所有形如 ⌊n/i⌋ 的离散化商值（按降序排列，m ≤ 2√n）"],
            ["id1[x] / id2[n/x]", "O(1) 定位商值 x 在 w 中的下标：x ≤ √n 查 id1[x]，否则查 id2[n/x]"],
            ["g(x, j)", "2..x 中所有「质数」或「最小质因子 &gt; p<sub>j</sub> 的数」的完全积性函数 h 之和"],
            ["S(x, j)", "2..x 中所有「最小质因子 &gt; p<sub>j</sub> 的数」的真实目标函数 f 之和"],
        ]),
        DIAG("compare", cap="杜教筛 vs Min_25 筛适用场景与代价对比",
             left=("杜教筛（卷积配凑）", [
                 "复杂度 O(n^(2/3))，空间 O(n^(2/3))",
                 "强依赖找到 g 使 ∑(f*g) 与 ∑g 易算",
                 "常数极小，适合 φ、μ 及其与 id 的乘积",
             ]),
             right=("Min_25 筛（质合分离 DP）", [
                 "复杂度 O(n^(3/4)/log n)，空间仅 O(√n)",
                 "只需 f(p) 为多项式、f(p^k) 可快速求值",
                 "无需配凑卷积，可顺带求质数前缀和",
             ])),
    ],
    cover="覆盖：Min_25 筛条件 / 核心状态表 / 与杜教筛对比",
    think=[
        ("Min_25 筛为什么用双数组 id1[x] 与 id2[n/x] 映射商值下标，而不是直接套 unordered_map？",
         "结论：双数组映射是严格 O(1) 且连续访存，常数远小于 unordered_map，避免高频查表 TLE。"
         "理由：所有 ⌊n/i⌋ 商值以 √n 为界分成两半——若 x ≤ √n，直接以 x 作为下标存进 id1[x]；"
         "若 x &gt; √n，则 ⌊n/x⌋ ≤ √n 且不同商值对应的 ⌊n/x⌋ 互不相同，故以 ⌊n/x⌋ 作为下标存进 id2[n/x]，两个数组大小都只需开到 √n + 5。"
         "常见错路：图省事用 map/unordered_map 存 g，在百万次转移里产生大量哈希冲突直接超时，或把数组开小导致 x = √n 边界越界。"),
    ],
))

SEC.append(DERIVE(
    "Min_25 筛两阶段转移方程推导",
    [P("问题：f(n) 只是积性函数而非完全积性函数（f(p<sup>k</sup>) ≠ f(p)<sup>k</sup>），如何在只筛出 √n 内质数的条件下精确算出 ∑<sub>i=1..n</sub> f(i)？")],
    [("① 阶段一：用完全积性函数 h 递推筛出质数前缀和 g(x, |P|)",
      [P("先把 f(p) 拆成若干个完全积性单项式 h(x) = x<sup>c</sup> 的线性组合，对每个单项式分别维护 g(x, j)："
         "表示 2..x 中所有「质数」或「最小质因子 &gt; p<sub>j</sub> 的数」的 h 值之和。"),
       P("从 j - 1 过渡到 j，恰好要筛掉「最小质因子等于 p<sub>j</sub> 的合数」。"
         "这类合数可唯一写成 p<sub>j</sub> · t，其中 t ≤ ⌊x / p<sub>j</sub>⌋ 且 t 的最小质因子 ≥ p<sub>j</sub>（即既非 1 也非最小质因子 ≤ p<sub>j-1</sub> 的数）。"
         "因为 h 完全积性，h(p<sub>j</sub> · t) = h(p<sub>j</sub>) h(t)，故转移方程为："),
       P("<b>g(x, j) = g(x, j-1) - h(p<sub>j</sub>) · [g(⌊x / p<sub>j</sub>⌋, j-1) - sp(j-1)]</b>（当 p<sub>j</sub><sup>2</sup> ≤ x 时生效，否则不变）。")],
      [P("验证：取 n = 10, h(x) = 1（统计质数个数）。初始 g(10,0) = 9（2..10 共 9 个数）。"
         "p<sub>1</sub> = 2：g(10,1) = 9 - (g(5,0) - 0) = 9 - 4 = 5（剩 2,3,5,7,9）；"
         "p<sub>2</sub> = 3：g(10,2) = 5 - (g(3,1) - 1) = 5 - (2 - 1) = 4（剩 2,3,5,7），恰好等于 π(10) = 4。")]),
     ("② 阶段二：按最小质因子及其幂次，把合数贡献拼回真实函数 S(x, j)",
      [P("定义 S(x, j) 为 2..x 中所有「最小质因子 &gt; p<sub>j</sub> 的数」的真实函数值 f 之和（不含 1）。把这些数分成两类："),
       P("1. 大于 p<sub>j</sub> 的质数：直接由阶段一结果线性组合减去前 j 个质数前缀和得到，即 g<sub>all</sub>(x) - sp<sub>all</sub>(j)；"),
       P("2. 最小质因子为 p<sub>k</sub>（k &gt; j 且 p<sub>k</sub><sup>2</sup> ≤ x）的合数：枚举 p<sub>k</sub> 的幂次 e ≥ 1（满足 p<sub>k</sub><sup>e+1</sup> ≤ x），"
         "拆成 p<sub>k</sub><sup>e</sup> 乘以最小质因子 &gt; p<sub>k</sub> 的部分（积性相乘得 f(p<sub>k</sub><sup>e</sup>) · S(⌊x/p<sub>k</sub><sup>e</sup>⌋, k)），"
         "再单独加上纯质数幂 f(p<sub>k</sub><sup>e+1</sup>)（因为 S 不含 1）。合起来就是："),
       P("<b>S(x, j) = (g<sub>all</sub>(x) - sp<sub>all</sub>(j)) + ∑<sub>k&gt;j, p<sub>k</sub><sup>2</sup>≤x</sub> ∑<sub>e≥1, p<sub>k</sub><sup>e+1</sup>≤x</sub> [f(p<sub>k</sub><sup>e</sup>)·S(⌊x/p<sub>k</sub><sup>e</sup>⌋, k) + f(p<sub>k</sub><sup>e+1</sup>)]</b>。")],
      [P("验证：取 n = 10, f(x) = x, j = 0。质数和 2+3+5+7 = 17；"
         "p=2 时 e=1 得 f(2)S(5,1)+f(4) = 2×(3+5)+4 = 20，e=2 得 f(4)S(2,1)+f(8) = 0+8 = 8；"
         "p=3 时 e=1 得 f(3)S(3,2)+f(9) = 0+9 = 9。最后补上 f(1) = 1，总和 17+20+8+9+1 = 55 = ∑<sub>1..10</sub> i。")])],
    [P("结论：最终答案为 S(n, 0) + f(1)。阶段一按 w 降序滚动压维，阶段二直接递归即可（甚至无需记忆化），总复杂度 O(n<sup>3/4</sup> / log n)。")],
    cover="覆盖：Min_25 阶段一 g 转移 / 阶段二 S 还原",
))

SEC.append(WALK(
    "用法 · Min_25 筛落地：求解 f(p<sup>k</sup>) = p<sup>k</sup>(p<sup>k</sup> - 1) 前缀和",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5325" target="_blank" rel="noopener">洛谷 P5325 【模板】Min_25 筛</a> '
       '<span class="badge diff">省选</span> —— 定义积性函数 f(p<sup>k</sup>) = p<sup>k</sup>(p<sup>k</sup> - 1)，'
       '给定正整数 n（1 ≤ n ≤ 10<sup>10</sup>），求 ∑<sub>i=1..n</sub> f(i) mod (10<sup>9</sup> + 7)。')],
    [("① 拆分 f(p) = p<sup>2</sup> - p，初始化商值与 g1、g2",
      [C(r'''// 线性筛 <= sqrt(n) 的质数，并记录 sp1[j] = ∑ p, sp2[j] = ∑ p^2
// 枚举数论分块商值 w[1..m]（降序），建立 id1 / id2 映射
for (long long l = 1, r; l <= n; l = r + 1) {
    long long v = n / l;
    r = n / v;
    w[++m] = v;
    if (v <= sq) id1[v] = m;
    else id2[n / v] = m;
    long long t = v % MOD;
    g1[m] = (t * (t + 1) % MOD * INV2 % MOD - 1 + MOD) % MOD;
    g2[m] = (t * (t + 1) % MOD * (2 * t + 1) % MOD * INV6 % MOD - 1 + MOD) % MOD;
}''', "离散化商值与初值")],
      [P("f(p) = p<sup>2</sup> - p 是两个完全积性单项式之差，因此分别维护一次和 g1 与二次和 g2；初值减去 1 是因为 g 只统计 2..v，不含 1。")]),
     ("② 滚动更新 g1、g2 与递归求 S(x, j)",
      [C(r'''for (int j = 1; j <= pcnt; ++j) {
    long long p = pri[j], p2 = p * p;
    for (int i = 1; i <= m && p2 <= w[i]; ++i) {
        int k = get_id(w[i] / p);
        g1[i] = (g1[i] - p * (g1[k] - sp1[j - 1] + MOD) % MOD + MOD) % MOD;
        g2[i] = (g2[i] - (p2 % MOD) * (g2[k] - sp2[j - 1] + MOD) % MOD + MOD) % MOD;
    }
}''', "阶段一滚动 DP")],
      [P("w[1..m] 按降序排列，w[i] / p &lt; w[i] 对应的下标 k 严格大于 i，因此内层按 i = 1..m 正序遍历时 g[k] 尚未被本轮覆盖，恰好是上一轮旧值。")]),
     ("③ 完整程序（P5325 递归版 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007LL;
const long long INV2 = 500000004LL;
const long long INV6 = 166666668LL;
const int MAXS = 200005;

long long n, sq;
int pri[MAXS], pcnt, m;
bool vis[MAXS];
long long sp1[MAXS], sp2[MAXS];
long long w[MAXS], g1[MAXS], g2[MAXS];
int id1[MAXS], id2[MAXS];

inline int get_id(long long x) {
    return x <= sq ? id1[x] : id2[n / x];
}

void sieve(int lim) {
    for (int i = 2; i <= lim; ++i) {
        if (!vis[i]) {
            pri[++pcnt] = i;
            sp1[pcnt] = (sp1[pcnt - 1] + i) % MOD;
            sp2[pcnt] = (sp2[pcnt - 1] + 1LL * i * i) % MOD;
        }
        for (int j = 1; j <= pcnt && 1LL * i * pri[j] <= lim; ++j) {
            vis[i * pri[j]] = true;
            if (i % pri[j] == 0) break;
        }
    }
}

long long S(long long x, int j) {
    if (x <= 1 || pri[j] >= x) return 0;
    int id = get_id(x);
    long long ans = ((g2[id] - g1[id]) - (sp2[j] - sp1[j])) % MOD;
    if (ans < 0) ans += MOD;
    for (int k = j + 1; k <= pcnt && 1LL * pri[k] * pri[k] <= x; ++k) {
        long long pe = pri[k];
        for (int e = 1; pe * pri[k] <= x; ++e, pe *= pri[k]) {
            long long pe_mod = pe % MOD;
            long long f_pe = pe_mod * (pe_mod - 1 + MOD) % MOD;
            long long pe1_mod = pe_mod * pri[k] % MOD;
            long long f_pe1 = pe1_mod * (pe1_mod - 1 + MOD) % MOD;
            ans = (ans + f_pe * S(x / pe, k) + f_pe1) % MOD;
        }
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    sq = (long long)sqrt((long double)n);
    while ((sq + 1) * (sq + 1) <= n) ++sq;
    while (sq * sq > n) --sq;
    sieve((int)sq);
    for (long long l = 1, r; l <= n; l = r + 1) {
        long long v = n / l;
        r = n / v;
        w[++m] = v;
        if (v <= sq) id1[v] = m;
        else id2[n / v] = m;
        long long t = v % MOD;
        g1[m] = (t * (t + 1) % MOD * INV2 % MOD - 1 + MOD) % MOD;
        g2[m] = (t * (t + 1) % MOD * (2 * t + 1) % MOD * INV6 % MOD - 1 + MOD) % MOD;
    }
    for (int j = 1; j <= pcnt; ++j) {
        long long p = pri[j], p2 = p * p;
        long long p2_mod = p2 % MOD;
        for (int i = 1; i <= m && p2 <= w[i]; ++i) {
            int k = get_id(w[i] / p);
            g1[i] = (g1[i] - p * (g1[k] - sp1[j - 1] + MOD) % MOD + MOD) % MOD;
            g2[i] = (g2[i] - p2_mod * (g2[k] - sp2[j - 1] + MOD) % MOD + MOD) % MOD;
        }
    }
    cout << (S(n, 0) + 1) % MOD << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 O(n<sup>3/4</sup> / log n)，空间 O(√n)。取 n = 10 手算验证：f(1..10) = 1, 2, 6, 12, 20, 12, 42, 56, 72, 40，总和 263，程序精确输出 263。")])],
    [P("竞赛用法：遇到 n ≤ 10<sup>10</sup>、只给出 f(p<sup>k</sup>) 表达式的积性函数前缀和，直接按「拆 f(p) → 筛 g → 递归 S + 1」三步套板子；注意 sq 用长双精度开方后再整数微调，防止浮点精度掉 1。")],
    cover="覆盖：Min_25 筛 / 洛谷 P5325",
    tags=["模型：Min_25 筛", "O(n^(3/4)/log n)", "坑：w 降序正序扫"],
    think=[
        ("Min_25 筛阶段一滚动压掉 j 维时，枚举下标 i 为什么必须正序（w[i] 从大到小）？改成倒序会错在哪里？",
         "结论：因为数组 w 按从大到小排列，转移读取的 w[k] = ⌊w[i] / p<sub>j</sub>⌋ 位于更大的下标 k &gt; i，必须正序遍历才能读到第 j - 1 轮的旧值。"
         "理由：正序遍历 i = 1..m 时，计算 g[i] 用到的 g[k]（k &gt; i）还未被第 j 轮修改，严格对应公式里的 g(⌊x/p<sub>j</sub>⌋, j - 1)；"
         "若习惯性写成倒序，g[k] 已经被第 j 轮覆盖，会把最小质因子为 p<sub>j</sub> 且含多个 p<sub>j</sub> 因子的数错误扣减。"
         "常见错路：机械套用 0/1 背包的「倒序更新」直觉，忽略了 w[i] 本身就是降序存储的。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（杜教筛分块溢出）：</b>当 n 接近 2<sup>31</sup> - 1 时，数论分块循环变量 l、r 若开成 int，最后一步 r = n 后执行 l = r + 1 会溢出为负数导致死循环；务必全用 long long。",
    "<b>错 2（Min_25 筛数组上限与开方精度）：</b>w 数组大小最多为 2√n（n = 10<sup>10</sup> 时 √n = 10<sup>5</sup>，2√n = 2×10<sup>5</sup>），数组开成 10<sup>5</sup> 会 RE；同时 sqrt(n) 必须做 ±1 整数校验避免精度误差。",
    "<b>错 3（忘记补加 f(1) 或重复算 f(1)）：</b>Min_25 筛的 g 与 S 均只统计 ≥ 2 的数，最终输出必须加上 f(1) = 1；而在阶段一初值 g(v, 0) 里必须减掉 1（否则把 1 算进质数）。",
    "<b>错 4（带模数计算忘记中途取模）：</b>计算 t(t+1)(2t+1)/6 或 p<sup>2</sup>·g2 时，v ≤ 10<sup>10</sup>，若不先执行 t = v % MOD，三个数相乘会直接爆 long long。",
]))

SEC.append(REPRO(
    "合上页面，分别默写杜教筛通用递推式与 Min_25 筛两阶段转移方程，再用 n = 10000 与线性筛暴力程序对拍核对 ∑φ、∑μ 及 P5325 的函数值。",
    "刻意把 Min_25 筛阶段一的内层循环改成倒序，观察 n = 10 时 g1[1] 在 p = 2 这一轮如何出错，加深对滚动方向的记忆。",
))

M = MATH("数学补给：为什么杜教筛是 O(n<sup>2/3</sup>)，Min_25 筛是 O(n<sup>3/4</sup> / log n)", [
    P("<b>杜教筛积分推导：</b>设预处理前 B 项（B ≥ √n）。大于 B 的商值集合为 {⌊n/1⌋, ⌊n/2⌋, ..., ⌊n/⌊n/B⌋⌋}，"
      "状态 ⌊n/i⌋ 做数论分块耗时 O(√(n/i))，于是总代价为 "
      "T(n) = O(B + ∑<sub>i=1..n/B</sub> √(n/i)) = O(B + √n · ∫<sub>0</sub><sup>n/B</sup> x<sup>-1/2</sup> dx) = O(B + n / √B)。"
      "由均值不等式，当 B = n / √B 即 B = n<sup>2/3</sup> 时取得下界 O(n<sup>2/3</sup>)。"),
    P("<b>Min_25 筛复杂度来源：</b>阶段一中对每个商值 x = ⌊n/i⌋，仅枚举满足 p<sub>j</sub> ≤ √x 的质数，"
      "由素数定理这类质数个数约 √x / ln √x = O(√x / log x)。把所有 2√n 个商值求和："
      "对 x ≤ √n 的部分耗时 O(∑<sub>x=1..√n</sub> √x / log x) = O(n<sup>3/4</sup> / log n)；"
      "对 x = ⌊n/i⌋（i ≤ √n）的部分耗时 O(∑<sub>i=1..√n</sub> √(n/i) / log(n/i)) = O(n<sup>3/4</sup> / log n)。"
      "空间方面，只需保存 2√n 个商值，n = 10<sup>10</sup> 时数组总内存不足 10 MB。"),
])

CHECK = [
    "能不看笔记写出杜教筛核心递推 g(1)S(n) = ∑(f*g) - ∑<sub>d≥2</sub> g(d)S(⌊n/d⌋)，并能配凑 μ、φ、n·φ、n<sup>2</sup>·φ 的伴随函数 g。",
    "能解释杜教筛阈值取 B = n<sup>2/3</sup> 的数学原因，以及多组询问下哈希记忆化与数组下标记忆化的区别。",
    "能口述 Min_25 筛的适用前提、双数组 id1/id2 映射原理，以及阶段一（质数和）与阶段二（合数拼回）的转移方程。",
    "能独立写出 P4213 与 P5325 的完整无误代码，并避开 r+1 溢出、浮点开方误差与忘记加 f(1) 等坑点。",
]

CH1 = CH(
    "简单的数学题", "P3768", "省选", "https://www.luogu.com.cn/problem/P3768",
    [P("给定质数 p（5×10<sup>8</sup> ≤ p ≤ 1.1×10<sup>9</sup>）与正整数 n（1 ≤ n ≤ 10<sup>10</sup>），"
       "求 (∑<sub>i=1..n</sub> ∑<sub>j=1..n</sub> i · j · gcd(i, j)) mod p。")],
    sample="输入：\n998244353 4\n\n输出：\n186",
    hint=[
        "不要急着套莫比乌斯反演拆出两层求和，试试用欧拉反演恒等式 gcd(i, j) = ∑<sub>d | gcd(i, j)</sub> φ(d) 直接降到一层！",
        "化简后需要求 f(d) = d<sup>2</sup> φ(d) 的前缀和：配哪一个函数 g(d) 能把 d<sup>2</sup> 因子正好提出来并消掉 φ(d)？",
    ],
    idea=[
        "由欧拉反演 gcd(i, j) = ∑<sub>d | gcd(i, j)</sub> φ(d)，交换求和顺序得原式 = ∑<sub>d=1..n</sub> d<sup>2</sup> φ(d) · [∑<sub>k=1..⌊n/d⌋</sub> k]<sup>2</sup>。",
        "令 G(x) = [x(x+1)/2]<sup>2</sup> mod p，外层用数论分块处理 G(⌊n/d⌋)，内部需要快速计算 f(d) = d<sup>2</sup> φ(d) 的前缀和 S(x)。",
        "对 f(d) = d<sup>2</sup> φ(d) 做杜教筛：配 g(d) = d<sup>2</sup>，则 (f * g)(n) = ∑<sub>d|n</sub> d<sup>2</sup> φ(d) (n/d)<sup>2</sup> = n<sup>2</sup> ∑<sub>d|n</sub> φ(d) = n<sup>3</sup>，"
        "其前缀和 ∑i<sup>3</sup> = [n(n+1)/2]<sup>2</sup>，而 ∑g = n(n+1)(2n+1)/6，均可 O(1) 计算。预处理前 B = 5×10<sup>6</sup> 项，总时间 O(n<sup>2/3</sup>)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int B = 5000000;
long long MOD, inv2, inv6;
int pri[B / 10], pcnt;
bool vis[B + 5];
int phi[B + 5];
long long pre[B + 5];
unordered_map<long long, long long> memo;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (a %= MOD; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

inline long long sum1(long long x) {
    x %= MOD;
    return x * (x + 1) % MOD * inv2 % MOD;
}

inline long long sum2(long long x) {
    x %= MOD;
    return x * (x + 1) % MOD * (2 * x + 1) % MOD * inv6 % MOD;
}

inline long long sum3(long long x) {
    long long s = sum1(x);
    return s * s % MOD;
}

void init() {
    phi[1] = 1;
    for (int i = 2; i <= B; ++i) {
        if (!vis[i]) { pri[++pcnt] = i; phi[i] = i - 1; }
        for (int j = 1; j <= pcnt && 1LL * i * pri[j] <= B; ++j) {
            int p = pri[j];
            vis[i * p] = true;
            if (i % p == 0) { phi[i * p] = phi[i] * p; break; }
            phi[i * p] = phi[i] * (p - 1);
        }
    }
    for (int i = 1; i <= B; ++i) {
        long long t = 1LL * i * i % MOD * phi[i] % MOD;
        pre[i] = (pre[i - 1] + t) % MOD;
    }
}

long long get_S(long long n) {
    if (n <= B) return pre[n];
    if (auto it = memo.find(n); it != memo.end()) return it->second;
    long long res = sum3(n);
    for (long long l = 2, r; l <= n; l = r + 1) {
        r = n / (n / l);
        long long sg = (sum2(r) - sum2(l - 1) + MOD) % MOD;
        res = (res - sg * get_S(n / l) % MOD + MOD) % MOD;
    }
    return memo[n] = res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long n;
    cin >> MOD >> n;
    inv2 = qpow(2, MOD - 2);
    inv6 = qpow(6, MOD - 2);
    init();
    long long ans = 0;
    for (long long l = 1, r; l <= n; l = r + 1) {
        r = n / (n / l);
        long long sf = (get_S(r) - get_S(l - 1) + MOD) % MOD;
        ans = (ans + sf * sum3(n / l)) % MOD;
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("sum3(x) = sum1(x)^2", "立方和公式 ∑_{k=1..x} k^3 = (x(x+1)/2)^2，恰好既是 (f*g) 的前缀和也是外层数论分块的系数。"),
        ("pre[i] = pre[i-1] + i^2 * phi[i]", "线性筛预处理前 5×10^6 项 f(i) = i^2 φ(i) 的前缀和，适配 n = 10^10 的 n^(2/3) ≈ 4.64×10^6 阈值。"),
        ("inv6 = qpow(6, MOD - 2)", "题目保证 p >= 5×10^8 为质数，2 与 6 的逆元必然存在，避免大数直接做除法。"),
    ],
    pitfalls=[
        "外层数论分块与杜教筛内层各自都可能做减法取模，务必加 MOD 后再 % MOD 防止出现负数。",
        "n ≤ 10^10 时计算 sum1、sum2 必须先执行 x %= MOD，否则 x*(x+1) 直接爆 64 位整数。",
    ],
)

CH2 = CH(
    "Min_25 筛非递归迭代实现", "P5325", "省选", "https://www.luogu.com.cn/problem/P5325",
    [P("同洛谷 P5325：给定积性函数 f(p<sup>k</sup>) = p<sup>k</sup>(p<sup>k</sup> - 1) 与 n（1 ≤ n ≤ 10<sup>10</sup>），"
       "请改用<b>非递归自底向上 DP</b> 完成 Min_25 筛第二阶段，消除递归栈开销并进一步压缩运行常数。")],
    sample="输入：\n10\n\n输出：\n263",
    hint=[
        "观察第二阶段方程 S(x, j) 只依赖 S(⌊x / p<sub>k</sub><sup>e</sup>⌋, k)（其中 k &gt; j），说明按 j 从 pcnt 倒推到 1 即可用滚动数组 F[i] 自底向上转移！",
        "初始化 F[i] = g<sub>all</sub>[i]（所有质数处函数值之和），当处理到第 j 个质数 p<sub>j</sub> 时，需要减去前 j 个质数之和再乘 f(p<sub>j</sub><sup>e</sup>)。",
    ],
    idea=[
        "第一阶段完全相同：线性筛 ≤ √n 质数并滚动求出 g1、g2。",
        "第二阶段设 F[i] 表示当前只保留最小质因子 &gt; p<sub>j</sub> 的数（再加上所有质数？更干净的写法是令 F[i] 初始等于 g2[i] - g1[i]，即仅含全部质数之和），然后令 j 从 pcnt 倒序枚举到 1，对所有满足 p<sub>j</sub><sup>2</sup> ≤ w[i] 的下标 i（正序扫 w[i]），枚举幂次 e ≥ 1 且 p<sub>j</sub><sup>e+1</sup> ≤ w[i]：",
        "令 k = get_id(w[i] / p<sub>j</sub><sup>e</sup>)，把 f(p<sub>j</sub><sup>e</sup>) · (F[k] - sp<sub>all</sub>[j]) + f(p<sub>j</sub><sup>e+1</sup>) 累加进 F[i]。"
        "全部循环结束后，F[1] 恰好就是 S(n, 0)，最终答案 (F[1] + 1) % MOD，且全程零递归！",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007LL;
const long long INV2 = 500000004LL;
const long long INV6 = 166666668LL;
const int MAXS = 200005;

long long n, sq;
int pri[MAXS], pcnt, m;
bool vis[MAXS];
long long sp1[MAXS], sp2[MAXS], sp[MAXS];
long long w[MAXS], g1[MAXS], g2[MAXS], F[MAXS];
int id1[MAXS], id2[MAXS];

inline int get_id(long long x) {
    return x <= sq ? id1[x] : id2[n / x];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    sq = (long long)sqrt((long double)n);
    while ((sq + 1) * (sq + 1) <= n) ++sq;
    while (sq * sq > n) --sq;

    for (int i = 2; i <= sq; ++i) {
        if (!vis[i]) {
            pri[++pcnt] = i;
            sp1[pcnt] = (sp1[pcnt - 1] + i) % MOD;
            sp2[pcnt] = (sp2[pcnt - 1] + 1LL * i * i) % MOD;
            sp[pcnt] = (sp2[pcnt] - sp1[pcnt] + MOD) % MOD;
        }
        for (int j = 1; j <= pcnt && 1LL * i * pri[j] <= sq; ++j) {
            vis[i * pri[j]] = true;
            if (i % pri[j] == 0) break;
        }
    }

    for (long long l = 1, r; l <= n; l = r + 1) {
        long long v = n / l;
        r = n / v;
        w[++m] = v;
        if (v <= sq) id1[v] = m;
        else id2[n / v] = m;
        long long t = v % MOD;
        g1[m] = (t * (t + 1) % MOD * INV2 % MOD - 1 + MOD) % MOD;
        g2[m] = (t * (t + 1) % MOD * (2 * t + 1) % MOD * INV6 % MOD - 1 + MOD) % MOD;
    }

    for (int j = 1; j <= pcnt; ++j) {
        long long p = pri[j], p2 = p * p, p2m = p2 % MOD;
        for (int i = 1; i <= m && p2 <= w[i]; ++i) {
            int k = get_id(w[i] / p);
            g1[i] = (g1[i] - p * (g1[k] - sp1[j - 1] + MOD) % MOD + MOD) % MOD;
            g2[i] = (g2[i] - p2m * (g2[k] - sp2[j - 1] + MOD) % MOD + MOD) % MOD;
        }
    }

    for (int i = 1; i <= m; ++i) F[i] = (g2[i] - g1[i] + MOD) % MOD;

    for (int j = pcnt; j >= 1; --j) {
        long long p = pri[j], p2 = p * p;
        for (int i = 1; i <= m && p2 <= w[i]; ++i) {
            long long pe = p;
            for (int e = 1; pe * p <= w[i]; ++e, pe *= p) {
                long long pem = pe % MOD;
                long long f1 = pem * (pem - 1 + MOD) % MOD;
                long long pe1m = pem * p % MOD;
                long long f2 = pe1m * (pe1m - 1 + MOD) % MOD;
                int k = get_id(w[i] / pe);
                F[i] = (F[i] + f1 * (F[k] - sp[j] + MOD) + f2) % MOD;
            }
        }
    }

    cout << (F[1] + 1) % MOD << '\n';
    return 0;
}''',
    explain=[
        ("for (int j = pcnt; j >= 1; --j)", "第二阶段按质数从大到小倒推，确保读取的 F[k] 已包含所有最小质因子 > p_j 的合数贡献。"),
        ("F[k] - sp[j]", "F[k] 里始终带着全部 ≤ w[k] 的质数之和，因此需减掉前 j 个质数之和 sp[j]，只保留最小质因子 > p_j 的数。"),
        ("F[1] + 1", "w[1] = n，循环结束后 F[1] 即为 2..n 的真实函数和，补上 f(1) = 1 即得全局答案（同时还能一次求得所有 ⌊n/i⌋ 处的前缀和 F[i] + 1！）。"),
    ],
    pitfalls=[
        "倒推第二阶段时内层仍需按 i = 1..m 正序（w[i] 从大到小）遍历，保证 F[k]（k > i）尚未混入最小质因子为 p_j 的合数。",
        "若题目同时询问所有 ⌊n/i⌋ 处的积性函数前缀和（块筛），非递归版 F[i] + 1 一次性全部给出，比递归版优势更大。",
    ],
)

LESSONS = [LESSON(
    49, "杜教筛与 Min_25 筛思想",
    "掌握亚线性求解积性函数前缀和的两大核心工具：O(n^(2/3)) 杜教筛与 O(n^(3/4)/log n) Min_25 筛。",
    85, ["杜教筛", "Min_25筛", "积性函数前缀和"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：杜教筛与 Min_25 筛", "任之洲《积性函数求和的几种方法》（IOI2016 国家集训队论文）"],
)]
