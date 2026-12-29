# -*- coding: utf-8 -*-
"""第 52 节 · 置换群、Burnside 引理与 Pólya 定理"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "当组合计数允许旋转、翻转或顶点重标号等对称变换，把「能通过对称操作互相转化的方案」视作同一种时，"
    "直接除以对称操作总数会出错——因为不同方案的对称程度不同（全同色方案旋转不变，普通方案旋转后变出多个不同外观）。"
    "本节引入群论计数的核心工具：<b>置换群</b>、<b>Burnside 引理</b>（通用不动点平均公式）与 <b>Pólya 定理</b>（无限制染色的循环节闭式）。"
))
SEC.append(Q(
    "核心转换：不去数「有多少个等价类」，改去数「每个对称操作下有多少个不动点」，再对所有对称操作求算术平均。"
))

# ================================================================ 主题 1：置换群、Burnside 引理与 Pólya 定理
SEC.append(INTRO(
    "置换群、Burnside 引理与 Pólya 定理：等价类计数的通用引擎",
    what=[
        L([
            "<b>置换群 G</b>：作用在染色集合 X 上的一组对称操作（如旋转、翻转、洗牌），满足封闭性、结合律、含恒等置换（单位元）及每个操作存在逆操作；",
            "<b>Burnside 引理</b>：本质不同的方案数（轨道数 |X / G|）等于每个置换 g ∈ G 下不动点个数 |X<sup>g</sup>| 的平均值：<b>|X / G| = (1 / |G|) ∑<sub>g ∈ G</sub> |X<sup>g</sup>|</b>；",
            "<b>Pólya 定理</b>：若允许用 m 种颜色无限制给 n 个位置染色，置换 g 的不动点恰好要求同一循环节内颜色相同，即 |X<sup>g</sup>| = m<sup>c(g)</sup>（c(g) 为 g 的循环节个数），从而 <b>|X / G| = (1 / |G|) ∑<sub>g ∈ G</sub> m<sup>c(g)</sup></b>。"
        ])
    ],
    can=[L([
        "旋转项链染色（n 珠 m 色仅旋转同构）：化简为 (1 / n) ∑<sub>d | n</sub> φ(n / d) m<sup>d</sup>，在 O(√n) 内求解 n ≤ 10<sup>9</sup>；",
        "旋转 + 翻转项链（二面体群 |G| = 2n）：按 n 奇偶分类补上 n 个翻转置换即可直接求和；",
        "无标号图同构计数（如完全图边染色 P4128）：按整数拆分合并同循环型点置换，快速统计诱导边循环数。"
    ])],
    frame=[
        T(["常见对称置换群", "群大小 |G|", "各置换的循环节数 c(g)"], [
            ["n 珠旋转群 C<sub>n</sub>", "n", "旋转 k 格（0 ≤ k &lt; n）有 gcd(n, k) 个循环节，每节长 n / gcd(n, k)"],
            ["n 珠翻转部分（n 奇）", "n 个翻转", "n 条过 1 珠的对称轴，每条含 (n + 1) / 2 个循环（1 个单点 + (n-1)/2 对）"],
            ["n 珠翻转部分（n 偶）", "n 个翻转", "n/2 条过 2 珠轴各有 n/2 + 1 个循环；n/2 条过对边中点轴各有 n/2 个循环"],
            ["一般给定置换 p[1..n]", "自定义", "沿 i → p[i] 找所有不相交环，环数即 c(g)，各环长即 L<sub>1..c</sub>"],
        ]),
        DIAG("steps", cap="Pólya 定理计算 4 珠 2 色旋转项链的三步流程",
             items=["列出 4 个旋转置换：转 0, 1, 2, 3 格",
                    "数各置换循环节数 c(g)：分别为 4, 1, 2, 1",
                    "算不动点均值：(2^4 + 2^1 + 2^2 + 2^1) / 4 = 24 / 4 = 6"]),
    ],
    cover="覆盖：置换群 / Burnside / Pólya 公式与常见循环表",
    think=[
        ("在应用 Burnside 引理或 Pólya 定理时，为什么置换集合 G 必须包含恒等置换且满足封闭性？只拿生成元求平均为什么错？",
         "结论：Burnside 引理严格依赖群公理（含单位元、逆元与复合封闭），缺恒等置换或漏掉复合置换都会破坏轨道-稳定子定理，结果必然错误。"
         "理由：恒等置换的循环节数为 n，它把所有合法方案都计为不动点，贡献了均值里的主项 m<sup>n</sup>；"
         "只有当 G 构成群时，每个方案 x 的稳定子群大小 |G<sub>x</sub>| 与其轨道大小 |Orb(x)| 的乘积才恒等于 |G|，从而保证每个等价类在总和里恰好贡献 |G| 次。"
         "常见错路：只把题目里给出的「转 1 格」「翻转 1 次」两个基本操作代进公式求平均，漏掉了其余 2n - 2 个复合置换。"),
    ],
))

SEC.append(DERIVE(
    "Burnside 引理双计数证明与旋转项链 O(√n) 化简",
    [P("问题：为什么「不动点个数的平均值」恰好等于「本质不同的方案数」，以及 n = 10<sup>9</sup> 时如何避免 O(n) 枚举每一个旋转？")],
    [("① 轨道-稳定子定理与双计数证明 Burnside 引理",
      [P("统计所有满足 g(x) = x 的有序对 (g, x) ∈ G × X 总数："),
       P("按 g 枚举，总数是 ∑<sub>g ∈ G</sub> |X<sup>g</sup>|；按 x 枚举，固定 x 时使 g(x) = x 的置换构成稳定子群 G<sub>x</sub>，"
         "由轨道-稳定子定理有 <b>|G<sub>x</sub>| · |Orb(x)| = |G|</b>，即 |G<sub>x</sub>| = |G| / |Orb(x)|。"),
       P("把同一个等价类（轨道 O）内全部 |O| 个方案的 |G<sub>x</sub>| 加起来：∑<sub>x ∈ O</sub> (|G| / |O|) = |G|——每个轨道恰好贡献了整整 |G| 次！"
         "两边同除 |G|，即得 <b>|X / G| = (1 / |G|) ∑<sub>g ∈ G</sub> |X<sup>g</sup>|</b>。")],
      [P("验证：4 珠 2 色旋转项链，全黑轨道大小 1、稳定子大小 4，共贡献 1×4=4；黑白交替轨道大小 2、稳定子大小 2，共贡献 2×2=4；6 个轨道总计 24 = 2<sup>4</sup>+2<sup>1</sup>+2<sup>2</sup>+2<sup>1</sup>。")]),
     ("② 旋转 k 格的循环节数等于 gcd(n, k)，按约数归类压到 O(√n)",
      [P("旋转 k 格把位置 i 映到 (i + k) mod n，从 0 出发首次回到 0 的最小步数 L 满足 n | L·k，即 L = n / gcd(n, k)。"
         "所有循环等长为 L，故循环节个数 c(g<sub>k</sub>) = n / L = <b>gcd(n, k)</b>。"),
       P("于是 ans = (1 / n) ∑<sub>k=0..n-1</sub> m<sup>gcd(n, k)</sup>。按 d = gcd(n, k)（必为 n 的约数）合并同类项："
         "满足 0 ≤ k &lt; n 且 gcd(n, k) = d 的 k 恰有 φ(n / d) 个，换元 d' = n / d 得："),
       P("<b>ans = (1 / n) ∑<sub>d | n</sub> φ(d) · m<sup>n / d</sup></b>。")],
      [P("验证：n = 4, m = 4（P4980 样例）。约数 d ∈ {1, 2, 4}：φ(1)·4<sup>4</sup> + φ(2)·4<sup>2</sup> + φ(4)·4<sup>1</sup> = 1×256 + 1×16 + 2×4 = 280，除以 4 得 70。")])],
    [P("结论：Burnside 引理是群论计数的总纲；旋转项链套 Pólya 后按约数归类，借助欧拉函数从 O(n) 跃迁至 O(√n)。")],
    cover="覆盖：Burnside 证明 / 旋转项链约数化简",
    think=[
        ("如果项链除了允许旋转，还允许翻转（即三维空间中可把项链翻面，构成二面体群 D<sub>n</sub>），公式应该怎么改？",
         "结论：只需把原本旋转部分的分子加上 n 个翻转置换的不动点之和，最后整体除以 2n 即可。"
         "理由：n 为奇数时，每条对称轴穿 1 珠、其余 (n-1)/2 对两两互换，共 n 个翻转各贡献 m<sup>(n+1)/2</sup>；"
         "n 为偶数时，n/2 条对称轴穿 2 珠贡献 m<sup>n/2 + 1</sup>，另 n/2 条不穿珠贡献 m<sup>n/2</sup>。"
         "合起来即 (∑<sub>d|n</sub> φ(d) m<sup>n/d</sup> + 翻转贡献) / (2n)。"
         "常见错路：套二面体群公式时忘了分母从 n 变成 2n，或偶数情况把两种对称轴混为一谈。"),
    ],
))

SEC.append(WALK(
    "Pólya 定理落地：O(√n) 求解大项链旋转染色",
    [P('例题 · 【模板】Pólya 定理 · <a href="https://www.luogu.com.cn/problem/P4980" target="_blank" rel="noopener">洛谷 P4980</a> '
       '<span class="badge diff">省选-</span> —— T 组数据（T ≤ 10<sup>3</sup>），给定 n（1 ≤ n ≤ 10<sup>9</sup>），'
       '求用 n 种颜色给 n 颗珠子项链染色（仅旋转同构）的本质不同方案数，对 10<sup>9</sup> + 7 取模。')],
    [("① 筛 32000 内质数做分解 + DFS 同步维护 (d, φ(d))",
      [C(r'''// 将 n 分解为质因子列表 fac = [(p_1, e_1), ...]
void dfs(int idx, long long d, long long phi_d) {
    if (idx == (int)fac.size()) {
        ans = (ans + phi_d % MOD * qpow(N, N / d)) % MOD;
        return;
    }
    long long p = fac[idx].first;
    int e = fac[idx].second;
    dfs(idx + 1, d, phi_d);                          // 指数取 0
    long long pd = p, ph = p - 1;
    for (int k = 1; k <= e; ++k) {
        dfs(idx + 1, d * pd, phi_d * ph);            // 指数取 k：φ(p^k) = p^(k-1)(p-1)
        pd *= p; ph *= p;
    }
}''', "DFS 枚举约数并同步算 φ(d)"),
       DIAG("flow", cap="Pólya 定理枚举约数求解旋转项链流程", items=[
           "线性筛预处理 ≤ 32000 的全部质数",
           "读入 n，用质数表分解 n = ∏ p_i^{e_i}",
           {"c": "dfs(0, 1, 1);", "t": "DFS 枚举所有约数 d，利用积性同步维护 φ(d)"},
           {"c": "ans = (ans + φ(d) * n^(n/d)) % MOD;", "t": "累加每个约数对应的不动点贡献"},
           "乘上 n 在模 10^9 + 7 下的逆元输出",
       ])],
      [P("先对 n 分解质因数再 DFS 枚举约数，免去了对每个约数重复 O(√d) 试除算 φ(d) 的巨大开销。")]),
     ("② 完整程序（P4980 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007LL;
const int LIM = 32000;

int pri[LIM], pcnt;
bool vis[LIM + 5];
vector<pair<long long, int>> fac;
long long N, ans;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (a %= MOD; b; b >>= 1, a = a * a % MOD)
        if (b & 1) r = r * a % MOD;
    return r;
}

void sieve() {
    for (int i = 2; i <= LIM; ++i) {
        if (!vis[i]) pri[++pcnt] = i;
        for (int j = 1; j <= pcnt && 1LL * i * pri[j] <= LIM; ++j) {
            vis[i * pri[j]] = true;
            if (i % pri[j] == 0) break;
        }
    }
}

void dfs(int idx, long long d, long long phi_d) {
    if (idx == (int)fac.size()) {
        ans = (ans + phi_d % MOD * qpow(N, N / d)) % MOD;
        return;
    }
    long long p = fac[idx].first;
    int e = fac[idx].second;
    dfs(idx + 1, d, phi_d);
    long long pd = p, ph = p - 1;
    for (int k = 1; k <= e; ++k) {
        dfs(idx + 1, d * pd, phi_d * ph);
        pd *= p;
        ph *= p;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    sieve();
    int T;
    cin >> T;
    while (T--) {
        cin >> N;
        fac.clear();
        long long tmp = N;
        for (int i = 1; i <= pcnt && 1LL * pri[i] * pri[i] <= tmp; ++i) {
            if (tmp % pri[i] == 0) {
                int e = 0;
                while (tmp % pri[i] == 0) { tmp /= pri[i]; ++e; }
                fac.push_back({pri[i], e});
            }
        }
        if (tmp > 1) fac.push_back({tmp, 1});
        ans = 0;
        dfs(0, 1, 1);
        cout << ans * qpow(N, MOD - 2) % MOD << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单组时间 O(π(√n) + d(n) log n)（n ≤ 10<sup>9</sup> 时 d(n) ≤ 1344），1000 组数据总耗时不到 50 ms。注意 N ≤ 10<sup>9</sup> &lt; 10<sup>9</sup> + 7，N 与模数必然互质。")])],
    [P("竞赛用法：凡是环形/旋转对称无限制染色，套用 (1/n) ∑<sub>d|n</sub> φ(d) m<sup>n/d</sup> 准没错；若模数可能整除 n（例如模 998244353 但 n 是 998244353 的倍数），需先算对 n·MOD 取模再直接除 n。")],
    cover="覆盖：洛谷 P4980 / Pólya 定理落地",
    tags=["模型：旋转项链染色", "O(√n / log n + d(n) log n)", "坑：逐约数暴力算 φ TLE"],
    think=[
        ("在 P4980 中，为什么不直接写两层循环「O(√n) 枚举约数 d，内层再 O(√d) 求 φ(d)」，而要改成先分解质因数再 DFS 枚举约数？",
         "结论：内层重复试除算 φ(d) 在高约数大合数上会把单组复杂度推高到 O(n<sup>3/4</sup>)，T = 1000 组数据直接面临 TLE 风险；质因数分解 + DFS 则把单组压到毫秒级。"
         "理由：n ≤ 10<sup>9</sup> 最多有 1344 个约数，若每个约数都试除一次 √d，单组试除可达数十万次，乘以 T = 1000 即破亿；"
         "而先用 ≤ 32000 的质数表分解一次 n 只需至多 3432 次试除，随后 DFS 枚举约数时利用 φ(p<sup>k</sup>) = p<sup>k-1</sup>(p - 1) 以 O(1) 乘法同步算出 φ(d)，快出两个数量级。"
         "常见错路：只测小样例看不出差异，交上大合数多组数据直接超时。"),
    ],
))

# ================================================================ 主题 2：带颜色限制的 Burnside + DP
SEC.append(INTRO(
    "带颜色数量限制的等价类计数：退回 Burnside 引理 + 背包 DP",
    what=[
        P("当题目限制「红、蓝、绿各恰好染 s<sub>r</sub>, s<sub>b</sub>, s<sub>g</sub> 个位置」时，各循环节之间互相抢占颜色名额，不再独立，"
          "Pólya 的闭式 m<sup>c(g)</sup> 失效。此时直接退回 <b>Burnside 引理</b>：对每个置换 g 拆出所有循环节长度 L<sub>1..k</sub>，"
          "再把每个循环节看作一件重量为 L<sub>t</sub> 的物品，用<b>背包 DP</b> 精确求出当前置换 g 的不动点总数 |X<sup>g</sup>|。")
    ],
    can=[L([
        "处理任意带颜色配额限制、甚至部分颜色互斥的置换等价类计数；",
        "对单个置换拆环耗时 O(n)，三维背包求不动点耗时 O(k · s<sub>r</sub> · s<sub>b</sub> · s<sub>g</sub>)（甚至可降维到二维 DP）。"
    ])],
    frame=[
        DIAG("compare", cap="无颜色限制（Pólya）vs 带颜色数量限制（Burnside + 背包 DP）",
             left=("无颜色数量限制 → Pólya 定理", [
                 "各循环节独立任选 m 种颜色",
                 "不动点直接写成封闭公式 m^{c(g)}",
                 "只需知道循环节个数 c(g)，不关心各环长度",
             ]),
             right=("有颜色数量限制 → Burnside + 背包 DP", [
                 "循环节消耗颜色配额，彼此耦合",
                 "必须分解出每个循环节的具体长度 L_1..L_k",
                 "把每个环看作体积 L_t 的物品做背包 DP 算 |X^g|",
             ])),
    ],
    cover="覆盖：有数量限制染色 / Burnside + DP 选型",
))

SEC.append(DERIVE(
    "为什么带颜色限制时仍满足 Burnside 引理且可转为背包 DP",
    [P("问题：限制了每种颜色的数量后，合法方案集合 X 缩小了，Burnside 引理还成立吗？如何快速数出单个置换 g 下的合法不动点数？")],
    [("① 颜色总数是置换作用的不变量，X 对群作用封闭",
      [P("任意置换 g 只交换元素位置、不改变每种颜色的出现次数。因此如果染色方案 x 满足颜色配额 (s<sub>r</sub>, s<sub>b</sub>, s<sub>g</sub>)，"
         "那么 g(x) 必然也满足同一配额——即群 G 在受限集合 X 上构成合法群作用，Burnside 引理无条件成立！")],
      [P("验证：3 张牌（2 红 1 蓝）在循环左移置换 (1 2 3) 下，不动点要求 3 张牌全同色，与 2 红 1 蓝矛盾，故 |X<sup>g</sup>| = 0；"
         "在恒等置换下有 C(3, 1) = 3 个不动点，均值 (3 + 0 + 0) / 3 = 1，恰好只有 1 种旋转等价类。")]),
     ("② 单环整体同色 → 多维 0/1 背包求 |X<sup>g</sup>|",
      [P("方案 x 在置换 g 下不变，当且仅当 g 的每一个循环节内所有位置颜色相同。"
         "设 g 分解为 k 个长度分别为 L<sub>1</sub>, L<sub>2</sub>, …, L<sub>k</sub> 的不相交循环，则每个循环必须整体染成红、蓝、绿之一，"
         "对应背包状态 dp[r][b][g] 从 dp[r - L<sub>t</sub>][b][g]、dp[r][b - L<sub>t</sub>][g]、dp[r][b][g - L<sub>t</sub>] 倒序转移，终态 dp[s<sub>r</sub>][s<sub>b</sub>][s<sub>g</sub>] 即为 |X<sup>g</sup>|。")],
      [P("验证：某置换循环长度为 [2, 1]，配额 s<sub>r</sub>=2, s<sub>b</sub>=1, s<sub>g</sub>=0。仅有一种分配：长 2 的环染红、长 1 的环染蓝，dp[2][1][0] = 1。")])],
    [P("结论：遇到「对称等价 + 数量配额」，标准范式永远是「拆循环节长度 → 背包 DP 算单置换不动点 → 求平均（含恒等置换）」。")],
    cover="覆盖：受限 Burnside 合法性 / 背包转化",
))

SEC.append(WALK(
    "用法 · Burnside + 背包 DP 落地：带色数限制的洗牌染色",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1446" target="_blank" rel="noopener">洛谷 P1446 [HNOI2008] Cards</a> '
       '<span class="badge diff">省选-</span> —— 共有 n = s<sub>r</sub> + s<sub>b</sub> + s<sub>g</sub> 张牌（s<sub>r</sub>, s<sub>b</sub>, s<sub>g</sub> ≤ 20），'
       '染成恰 s<sub>r</sub> 红、s<sub>b</sub> 蓝、s<sub>g</sub> 绿；给定 m 种洗牌置换（m ≤ 60，加上恒等置换构成群）及质数模 p，求本质不同染色数 mod p。')],
    [("① 拆循环节 + 三维 0/1 背包算单个置换不动点",
      [C(r'''int calc(const vector<int> &perm) {
    vector<bool> vis(n + 1, false);
    vector<int> cyc;
    for (int i = 1; i <= n; ++i) if (!vis[i]) {
        int len = 0, cur = i;
        while (!vis[cur]) { vis[cur] = true; cur = perm[cur]; ++len; }
        cyc.push_back(len);
    }
    memset(dp, 0, sizeof(dp));
    dp[0][0][0] = 1;
    for (int L : cyc) {
        for (int r = sr; r >= 0; --r)
            for (int b = sb; b >= 0; --b)
                for (int g = sg; g >= 0; --g) {
                    int val = 0;
                    if (r >= L) val = (val + dp[r - L][b][g]) % p;
                    if (b >= L) val = (val + dp[r][b - L][g]) % p;
                    if (g >= L) val = (val + dp[r][b][g - L]) % p;
                    dp[r][b][g] = val;
                }
    }
    return dp[sr][sb][sg];
}''', "拆环与三维 0/1 背包")],
      [P("注意每个循环节必须恰好选一种颜色（不能不选！），因此转移时必须用新值 val 覆盖 dp[r][b][g]，不能写成 += 保留上一轮不选该循环的状态。")]),
     ("② 完整程序（P1446 AC 代码）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int sr, sb, sg, m, p, n;
int dp[22][22][22];

int qpow(int a, int b) {
    int r = 1;
    for (a %= p; b; b >>= 1, a = 1LL * a * a % p)
        if (b & 1) r = 1LL * r * a % p;
    return r;
}

int calc(const vector<int> &perm) {
    vector<bool> vis(n + 1, false);
    vector<int> cyc;
    for (int i = 1; i <= n; ++i) if (!vis[i]) {
        int len = 0, cur = i;
        while (!vis[cur]) { vis[cur] = true; cur = perm[cur]; ++len; }
        cyc.push_back(len);
    }
    memset(dp, 0, sizeof(dp));
    dp[0][0][0] = 1;
    for (int L : cyc) {
        for (int r = sr; r >= 0; --r)
            for (int b = sb; b >= 0; --b)
                for (int g = sg; g >= 0; --g) {
                    int val = 0;
                    if (r >= L) val = (val + dp[r - L][b][g]) % p;
                    if (b >= L) val = (val + dp[r][b - L][g]) % p;
                    if (g >= L) val = (val + dp[r][b][g - L]) % p;
                    dp[r][b][g] = val;
                }
    }
    return dp[sr][sb][sg];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> sr >> sb >> sg >> m >> p;
    n = sr + sb + sg;
    vector<vector<int>> perms;
    bool has_id = false;
    for (int i = 0; i < m; ++i) {
        vector<int> perm(n + 1);
        bool is_id = true;
        for (int j = 1; j <= n; ++j) {
            cin >> perm[j];
            if (perm[j] != j) is_id = false;
        }
        if (is_id) has_id = true;
        perms.push_back(perm);
    }
    if (!has_id) {
        vector<int> id(n + 1);
        iota(id.begin(), id.end(), 0);
        perms.push_back(id);
    }
    int sum = 0;
    for (const auto &perm : perms) sum = (sum + calc(perm)) % p;
    cout << 1LL * sum * qpow((int)perms.size(), p - 2) % p << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(m · n · s<sub>r</sub> s<sub>b</sub> s<sub>g</sub>) ≈ 60 × 60 × 8000 ≈ 2.8×10<sup>7</sup>（实际绝大多数置换环数远小于 60），毫秒级通过。")])],
    [P("竞赛用法：P1446 是「Burnside + 背包 DP」的教科书模板，两大关键点是「每个循环必选一种颜色（覆写而非累加旧态）」与「检查并补齐恒等置换」。")],
    cover="覆盖：Burnside + DP / 洛谷 P1446",
    tags=["模型：受限 Burnside + 背包", "O(m · k · sr·sb·sg)", "坑：漏补恒等置换"],
    think=[
        ("在 P1446 的三维 0/1 背包中，为什么转移必须把结果赋给 dp[r][b][g] = val（覆盖旧值），而不能写成 dp[r][b][g] += ...？同时为什么建议先判输入是否已有恒等置换？",
         "结论：因为每个循环节都必须被染成红、蓝、绿中的某一种颜色（不能留白不染），写成 += 会把「跳过当前循环」的非法状态留下来导致计数暴涨；"
         "检测输入是否含恒等置换则能同时兼容「题面不含恒等置换」与「输入已自带恒等置换」两类数据。"
         "理由：若直接硬补一个恒等置换并除以 m + 1，当输入已包含恒等置换时会把它重复计入两次，破坏群元素互异性；"
         "而用 has_id 标记去重补齐后，无论输入怎么给，群大小 perms.size() 与总和 sum 都绝对准确。"
         "常见错路：按普通 0/1 背包习惯顺手写 dp[r][b][g] += dp[r-L][b][g]，结果多算了未涂色循环节的方案。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（漏掉恒等置换或重复计入恒等置换）：</b>群 G 必须包含且仅包含一个恒等置换，读入自定义置换群时务必检查是否已含恒等置换。",
    "<b>错 2（无限制与有限制公式混用）：</b>颜色数量受限时不能用 Pólya 的 m<sup>c(g)</sup>，必须退回 Burnside 引理用背包 DP 算 |X<sup>g</sup>|。",
    "<b>错 3（背包转移误留「不选」状态）：</b>每个循环节必须且只能染一种颜色，滚动转移必须覆盖旧状态（或开新数组 ndp），切忌沿用普通 0/1 背包的 +=。",
    "<b>错 4（模数与群大小不互质）：</b>最后乘 inv(|G|, MOD) 时必须确认 gcd(|G|, MOD) = 1；若模数可能整除 |G|，需放大模数为 |G|·MOD 并在末尾做真实除法。",
]))

SEC.append(REPRO(
    "合上页面，分别推一遍 Burnside 引理双计数证明、旋转项链约数化简公式，以及无向完全图点置换诱导的边循环公式（⌊b<sub>i</sub>/2⌋ 与 gcd(b<sub>i</sub>, b<sub>j</sub>)）。",
    "用暴力枚举验证 4 珠 2 色旋转项链（6 种）、4 珠 2 色翻转+旋转项链（6 种）以及 4 点 2 色无向图同构数（11 种）。",
))

M = MATH("数学补给：整数拆分数与完全图边置换循环公式", [
    P("在无标号图同构计数（如挑战 2 洛谷 P4128）中，点置换群是全对称群 S<sub>n</sub>（大小 n!），无法逐个枚举置换。"
      "解决办法是按置换的<b>循环型</b>（循环长度有序正整数拆分 b<sub>1</sub> ≤ b<sub>2</sub> ≤ … ≤ b<sub>k</sub>，∑ b<sub>i</sub> = n）合并同类项："),
    L([
        "<b>同循环型置换个数：</b>设长度 v 出现 cnt[v] 次，把 n 个标号填入各环有 n! 种，每个长为 b<sub>i</sub> 的环有 b<sub>i</sub> 种循环移位等价，同长环之间有 cnt[v]! 种重排等价，故置换个数为 <b>W = n! / (∏ b<sub>i</sub> · ∏ cnt[v]!)</b>；除以 |S<sub>n</sub>| = n! 后，权重恰好化简为 <b>1 / (∏ b<sub>i</sub> · ∏ cnt[v]!)</b>！",
        "<b>同环内部边循环数：</b>长为 b 的点环内有 b(b-1)/2 条边，按两顶点沿环的距离 d ∈ {1, …, ⌊b/2⌋} 分类，每个距离恰构成 1 个边循环（b 为偶数时直径 d = b/2 长为 b/2，其余长为 b），共 <b>⌊b / 2⌋</b> 个边循环。",
        "<b>跨环边循环数：</b>长为 b<sub>i</sub> 与 b<sub>j</sub> 的两个点环间共有 b<sub>i</sub> b<sub>j</sub> 条边，每条边绕回自身需 lcm(b<sub>i</sub>, b<sub>j</sub>) 步，故形成 b<sub>i</sub> b<sub>j</sub> / lcm(b<sub>i</sub>, b<sub>j</sub>) = <b>gcd(b<sub>i</sub>, b<sub>j</sub>)</b> 个边循环。",
        "<b>规模估算：</b>n = 53 的整数拆分数仅 p(53) = 329931，DFS 枚举全部拆分可在 20 ms 内算完。"
    ]),
])

CHECK = [
    "能不看笔记写出 Burnside 引理与 Pólya 定理，并能用轨道-稳定子定理双计数证明 Burnside 引理。",
    "能独立把旋转项链化简为 (1/n) ∑<sub>d|n</sub> φ(d) m<sup>n/d</sup>，并写出质因数分解 + DFS 枚举约数的 O(√n) 高效代码。",
    "能一眼区分「无颜色配额（Pólya）」与「带颜色配额（Burnside + 背包 DP）」，避开漏恒等置换与背包 += 坑。",
    "能推导并写出完全图边染色（P4128）的整数拆分 + 边循环计数代码。",
]

CH1 = CH(
    "[HNOI2008] Cards（二维降维优化版）", "P1446", "省选-", "https://www.luogu.com.cn/problem/P1446",
    [P("共有 n = s<sub>r</sub> + s<sub>b</sub> + s<sub>g</sub> 张牌（s<sub>r</sub>, s<sub>b</sub>, s<sub>g</sub> ≤ 20），染成恰 s<sub>r</sub> 红、s<sub>b</sub> 蓝、s<sub>g</sub> 绿，"
       "给定 m 种洗牌置换（m ≤ 60）及质数模 p，求本质不同染色数 mod p。"
       "请把前面三维背包优化为<b>二维 DP</b>，将单次背包复杂度压缩 20 倍。")],
    sample="输入：\n1 1 1 2 7\n2 3 1\n3 1 2\n\n输出：\n2",
    hint=[
        "处理完前若干个循环节后，已经分配出去的总牌数 pref = ∑ L 是完全确定的！",
        "因此只要记录已分配的红牌数 r 和蓝牌数 b，绿牌数必然等于 pref - r - b，完全不需要开第三维 g！",
    ],
    idea=[
        "维护已处理循环节总长度 pref 与二维数组 dp[r][b]（表示前若干循环节染了 r 张红、b 张蓝，隐含染了 pref - r - b 张绿）。",
        "引入新循环节长度 L 时，开临时数组 ndp[22][22] 清零，对每个合法状态 (r, b)（满足 dp[r][b] > 0）向红 (r+L, b)、蓝 (r, b+L)、绿 (r, b)（要求 pref - r - b + L ≤ sg）三个方向转移。",
        "最后读 dp[sr][sb] 即为当前置换的不动点数，复杂度降至 O(m · k · s<sub>r</sub> s<sub>b</sub>)，且用 ndp 刷表天然避免覆盖顺序错误。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int sr, sb, sg, m, p, n;
int dp[22][22], ndp[22][22];

int qpow(int a, int b) {
    int r = 1;
    for (a %= p; b; b >>= 1, a = 1LL * a * a % p)
        if (b & 1) r = 1LL * r * a % p;
    return r;
}

int calc(const vector<int> &perm) {
    vector<bool> vis(n + 1, false);
    vector<int> cyc;
    for (int i = 1; i <= n; ++i) if (!vis[i]) {
        int len = 0, cur = i;
        while (!vis[cur]) { vis[cur] = true; cur = perm[cur]; ++len; }
        cyc.push_back(len);
    }
    memset(dp, 0, sizeof(dp));
    dp[0][0] = 1;
    int pref = 0;
    for (int L : cyc) {
        memset(ndp, 0, sizeof(ndp));
        for (int r = 0; r <= sr; ++r) {
            for (int b = 0; b <= sb; ++b) {
                int v = dp[r][b];
                if (!v) continue;
                int g = pref - r - b;
                if (r + L <= sr) ndp[r + L][b] = (ndp[r + L][b] + v) % p;
                if (b + L <= sb) ndp[r][b + L] = (ndp[r][b + L] + v) % p;
                if (g + L <= sg) ndp[r][b] = (ndp[r][b] + v) % p;
            }
        }
        memcpy(dp, ndp, sizeof(dp));
        pref += L;
    }
    return dp[sr][sb];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> sr >> sb >> sg >> m >> p;
    n = sr + sb + sg;
    vector<vector<int>> perms;
    bool has_id = false;
    for (int i = 0; i < m; ++i) {
        vector<int> perm(n + 1);
        bool is_id = true;
        for (int j = 1; j <= n; ++j) {
            cin >> perm[j];
            if (perm[j] != j) is_id = false;
        }
        if (is_id) has_id = true;
        perms.push_back(perm);
    }
    if (!has_id) {
        vector<int> id(n + 1);
        iota(id.begin(), id.end(), 0);
        perms.push_back(id);
    }
    int sum = 0;
    for (const auto &perm : perms) sum = (sum + calc(perm)) % p;
    cout << 1LL * sum * qpow((int)perms.size(), p - 2) % p << '\n';
    return 0;
}''',
    explain=[
        ("int g = pref - r - b;", "用已处理循环总长度 pref 反推出当前绿牌数，直接消去一维状态，提速 20 倍。"),
        ("memset(ndp, 0, sizeof(ndp))", "用双缓冲刷表法转移，每个循环节必须进入三色之一，天然杜绝漏覆盖旧状态的错误。"),
    ],
    pitfalls=[
        "样例 1 1 1 2 7 中三张不同色牌在 3 个循环旋转下本质不同方案为 6 / 3 = 2（即顺时针红蓝绿与红绿蓝两种），可手算核对。",
        "不要漏写 if (!v) continue;，该剪枝能跳过大量不可达状态进一步提速。",
    ],
)

CH2 = CH(
    "[SHOI2006] 有色图", "P4128", "省选", "https://www.luogu.com.cn/problem/P4128",
    [P("给定 n 个无标号顶点的完全图（1 ≤ n ≤ 53），用 m 种颜色给全部 n(n-1)/2 条边染色（1 ≤ m ≤ 1000），"
       "两个图若能通过重排顶点编号重合则视为同构。求本质不同染色图个数，对质数 p（p &gt; n）取模。")],
    sample="输入：\n3 2 97\n\n输出：\n4",
    hint=[
        "顶点重排构成全对称群 S<sub>n</sub>，大小 n! 无法直接枚举；但循环长度多重集相同的点置换，诱导出的边循环节总数完全一样！",
        "枚举 n 的全部整数拆分 b<sub>1</sub> ≤ b<sub>2</sub> ≤ … ≤ b<sub>k</sub>（p(53) 仅约 33 万），套用同环边循环 ⌊b<sub>i</sub>/2⌋ 与跨环边循环 gcd(b<sub>i</sub>, b<sub>j</sub>) 即可！",
    ],
    idea=[
        "由 Pólya 定理，ans = (1 / n!) ∑<sub>g ∈ S<sub>n</sub></sub> m<sup>E(g)</sup>，其中 E(g) 为点置换 g 诱导的边循环节数。",
        "按点置换的循环型（整数拆分 b<sub>1</sub> + … + b<sub>k</sub> = n，长度 v 出现 cnt[v] 次）归类：该循环型的权重除以 n! 后恰好化简为 inv(∏ b<sub>i</sub> · ∏ cnt[v]!)。",
        "诱导边循环总数为 E = ∑<sub>i</sub> ⌊b<sub>i</sub> / 2⌋ + ∑<sub>i &lt; j</sub> gcd(b<sub>i</sub>, b<sub>j</sub>)。",
        "预先打表 gcd[55][55]、inv[55]、invf[55] 与 powm[1500]，DFS 枚举拆分时按「相同环长打包选择数量 c」顺手累乘 inv(v)<sup>c</sup> · invf[c] 与新增边循环数，总耗时不到 20 ms。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int n, m, P;
int gtab[60][60];
long long inv[60], invf[60], powm[1500];
int parts[60], plen;
long long ans;

long long qpow(long long a, long long b) {
    long long r = 1;
    for (a %= P; b; b >>= 1, a = a * a % P)
        if (b & 1) r = r * a % P;
    return r;
}

void dfs(int rem, int last, long long coef, int edges) {
    if (rem == 0) {
        ans = (ans + coef * powm[edges]) % P;
        return;
    }
    for (int v = last; v <= rem; ++v) {
        long long c_inv = 1;
        int add_e = 0;
        for (int i = 0; i < plen; ++i) add_e += gtab[parts[i]][v];
        int cur_e = edges;
        for (int cnt = 1; cnt * v <= rem; ++cnt) {
            c_inv = c_inv * inv[v] % P;
            // 第 cnt 个长为 v 的环：自身内部 v/2，与前面已有环 add_e，与前面 cnt-1 个同长环 (cnt-1)*v
            cur_e += (v / 2) + add_e + (cnt - 1) * v;
            parts[plen++] = v;
            dfs(rem - cnt * v, v + 1, coef * c_inv % P * invf[cnt] % P, cur_e);
        }
        plen -= rem / v;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> P;
    for (int i = 1; i <= n; ++i) {
        inv[i] = qpow(i, P - 2);
        for (int j = 1; j <= n; ++j) gtab[i][j] = std::gcd(i, j);
    }
    invf[0] = 1;
    for (int i = 1; i <= n; ++i) invf[i] = invf[i - 1] * inv[i] % P;
    int maxE = n * (n - 1) / 2;
    powm[0] = 1 % P;
    for (int i = 1; i <= maxE; ++i) powm[i] = powm[i - 1] * m % P;
    dfs(n, 1, 1, 0);
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("coef * c_inv % P * invf[cnt]", "将长度 v 出现 cnt 次一起打包枚举，直接乘上 (1 / v)^cnt * (1 / cnt!)，把 n! 分子分母提前消干净。"),
        ("cur_e += (v / 2) + add_e + (cnt - 1) * v", "新加入一个长为 v 的环时，环内贡献 v/2、与之前不同长度的环贡献 add_e、与之前已放的 cnt-1 个同长 v 环各贡献 gcd(v, v) = v。"),
        ("powm[maxE]", "预处理 m 的幂次到 n(n-1)/2 ≤ 1378，省去 33 万次快速幂调用。"),
    ],
    pitfalls=[
        "同长度的两个环之间也会产生跨环边循环，每对长为 v 的环贡献 gcd(v, v) = v 个边循环，切勿漏算。",
        "枚举完长度 v 的所有重复次数 cnt 后，别忘了把 parts 栈顶弹回原长度 plen -= rem / v。",
    ],
)

LESSONS = [LESSON(
    52, "置换群、Burnside 引理与 Pólya 定理",
    "掌握对称等价类计数的核心体系：Burnside 引理、Pólya 定理、带数量限制的背包结合与图同构边染色。",
    80, ["置换群", "Burnside引理", "Polya定理"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：置换群、Burnside 引理与 Pólya 定理", "《组合数学》（Richard A. Brualdi）第 14 章 Pólya 计数"],
)]
