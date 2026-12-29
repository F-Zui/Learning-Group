# -*- coding: utf-8 -*-
"""第 133 节 · DP 优化（一）：降维、前缀和与数据结构优化 DP"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("写出正确状态转移方程只是动态规划的第一步，竞赛中往往还要把 <code>O(n<sup>2</sup>)</code> 甚至 <code>O(n<sup>3</sup>)</code> 的朴素转移压进 1 秒时限与 128 MB 空间限制。本节按由浅入深的顺序系统梳理三类最基础也最高频的 DP 优化手段：用滚动数组消除多余阶段维、用前缀和把区间累加转移压成 <code>O(1)</code>，以及用树状数组 / 线段树把区间最值转移压成 <code>O(log n)</code>。"))
SEC.append(Q("DP 优化的本质不改变状态含义，而是识别内层转移枚举的代数结构：连续求和交给前缀和，单调最值交给单调队列，任意区间或二维偏序最值交给树状数组与线段树。"))

# ================================================================ 主题 1：降维与前缀和优化 DP
SEC.append(INTRO(
    "降维与前缀和优化：消除多余空间维并把区间求和压到 O(1)",
    what=[P("<b>状态降维（滚动数组）</b>利用「第 <code>i</code> 层只依赖第 <code>i - 1</code> 层」的特性，把第一维压缩为两行 <code>dp[2][...]</code> 或单行倒序复用；<b>前缀和优化 DP</b>则针对 <code>f[i][j] = sum(f[i - 1][l..r])</code> 型转移，在算完第 <code>i - 1</code> 层后先预处理前缀和 <code>pre[j]</code>，使每个状态的转移从线性扫描变为一次减法。")],
    can=[L([
        "<b>空间压缩</b>：把 <code>O(nk)</code> 空间降至 <code>O(k)</code>，避免二维数组超出内存上限（如 <code>n, k &le; 5000</code> 以上）；",
        "<b>时间加速</b>：把 <code>O(nk<sup>2</sup>)</code> 的区间累加转移降至 <code>O(nk)</code>，单状态转移严格 <code>O(1)</code>；",
        "<b>适用边界</b>：要求贡献满足可减性（加法、异或），不能直接用于取 <code>max / min</code> 类的非可逆区间查询。",
    ])],
    frame=[
        C(r'''// 滚动数组 + 前缀和优化 DP 通用骨架
vector<int> f(K + 1, 0), pre(K + 1, 0);
f[0] = 1;
for (int i = 1; i <= n; ++i) {
    pre[0] = f[0];
    for (int j = 1; j <= K; ++j)
        pre[j] = (pre[j - 1] + f[j]) % MOD;
    for (int j = 0; j <= K; ++j) {
        int l = max(0, j - (i - 1));
        int val = pre[j] - (l > 0 ? pre[l - 1] : 0);
        f[j] = (val % MOD + MOD) % MOD;
    }
}''', "基本框架：滚动数组 + 前缀和转移"),
        T(["优化手段", "典型转移形式", "时间 / 空间变化", "核心前提"], [
            ["滚动数组", "<code>f[i][j] &larr; f[i-1][...]</code>", "时间不变 / 空间降一维", "当前层不再回头读取 <code>i - 2</code> 层"],
            ["前缀和优化", "<code>f[i][j] = &sum;<sub>p=L</sub><sup>R</sup> f[i-1][p]</code>", "<code>O(nk<sup>2</sup>) &rarr; O(nk)</code>", "区间运算满足可减性且每层独立预计算"],
            ["滑动递推", "<code>f[i][j] = f[i][j-1] + f[i-1][j] - f[i-1][j-i]</code>", "<code>O(nk<sup>2</sup>) &rarr; O(nk)</code>", "窗口左右端点同步右移 1 格"],
        ]),
        DIAG("array", cap="第 i=4 层计算 f[4][3] 时，利用上一层前缀和 pre[3] - pre[0] 在 O(1) 内求出区间 [0..3] 之和",
             cells=["1", "3", "5", "6", "6"], idx=True, hl=[1, 2, 3],
             marks={0: "l-1", 3: "r=j"},
             note="f[3] = [1, 2, 2, 1, 0]，前缀和 pre = [1, 3, 5, 6, 6]；当 j=3, l=max(0,3-3)=0 时直接取 pre[3]=6"),
    ],
    cover="覆盖：滚动数组 / 前缀和优化定义、骨架与适用边界",
    think=[
        ("如果第 i 层转移既依赖 f[i - 1][j - 1]，又依赖 f[i][j - 1]，还能直接把二维数组压成单行一维吗？",
         "结论：要分清遍历顺序，不能盲目覆写。理由：若只依赖同行左侧 f[i][j - 1] 与上行同列 f[i - 1][j]，正序遍历即可覆盖；但同时需要上行左侧 f[i - 1][j - 1] 时，正序会提前改写它，必须改用两行滚动或单独保存左上方旧值。常见错路：直接复用一维数组正序循环导致读入污染后的新层数据。"),
    ],
))

SEC.append(DERIVE(
    "逆序对数列的前缀和与降维推导：把 O(nk^2) 压到 O(nk)",
    [P("问题：求 <code>1..n</code> 的全排列中恰好包含 <code>k</code> 个逆序对的方案数（模 <code>10000</code>，<code>n, k &le; 1000</code>）。按从小到大插入数字 <code>i</code> 时，将 <code>i</code> 放进已有 <code>i - 1</code> 个数的第 <code>t</code> 个空隙会新增 <code>t</code> 个逆序对（<code>0 &le; t &le; i - 1</code>），朴素转移 <code>f[i][j] = &sum;<sub>t=0</sub><sup>min(i-1, j)</sup> f[i-1][j-t]</code> 需要 <code>O(nk<sup>2</sup>) &approx; 10<sup>9</sup></code> 次运算，直接超时。")],
    [("① 把增量求和重写为上一层的连续区间和",
      [P("令 <code>p = j - t</code>，随着 <code>t</code> 在 <code>[0, min(i - 1, j)]</code> 变化，<code>p</code> 恰好扫过连续闭区间 <code>[max(0, j - i + 1), j]</code>。因此转移等价于 <code>f[i][j] = &sum;<sub>p=max(0, j-i+1)</sub><sup>j</sup> f[i-1][p]</code>。在算第 <code>i</code> 层前先对第 <code>i - 1</code> 层求前缀和 <code>pre[x] = &sum;<sub>p=0</sub><sup>x</sup> f[i-1][p]</code>，则单次转移变成 <code>pre[j] - pre[j - i]</code>（当 <code>j &lt; i</code> 时减项为 <code>0</code>）。")],
      [P("验证：取 <code>n = 4, k = 1</code>。<code>f[1] = [1, 0]</code>；<code>f[2] = [1, 1]</code>；<code>f[3] = [1, 2]</code>（<code>pre = [1, 3]</code>）；第 <code>4</code> 层 <code>j = 1 &lt; 4</code>，故 <code>f[4][1] = pre[1] = 3</code>，对应排列 <code>{1,2,4,3}</code>、<code>{1,3,2,4}</code>、<code>{2,1,3,4}</code>，完全一致。")]),
     ("② 滚动数组消掉第一维与取模防负",
      [P("计算完 <code>pre[0..k]</code> 后，<code>f[i - 1]</code> 已不再需要，直接把新层结果写回原数组 <code>f[0..k]</code>，空间从 <code>O(nk)</code> 降为 <code>O(k)</code>。由于 <code>pre[j]</code> 与 <code>pre[j - i]</code> 均已对 <code>10000</code> 取模，相减可能出现负数，必须写 <code>(pre[j] - pre[j - i] + MOD) % MOD</code>。")],
      [P("验证：若 <code>pre[j] = 12</code>、<code>pre[j - i] = 9998</code>（模 <code>10000</code> 后），直接相减得 <code>-9986</code>，加 <code>10000</code> 再取模得正确余数 <code>14</code>。")])],
    [P("结论：通过前缀和加滚动数组，逆序对数列计数的时间复杂度由 <code>O(nk<sup>2</sup>)</code> 降为 <code>O(nk)</code>，空间由 <code>O(nk)</code> 降为 <code>O(k)</code>。")],
    cover="覆盖：前缀和消求和 / 滚动降维与取模防负",
    think=[
        ("既然可以用滑动递推 f[i][j] = f[i][j - 1] + f[i - 1][j] - f[i - 1][j - i]，它和显式维护 pre[] 数组相比有什么优劣？",
         "结论：两者时间同为 O(nk)，但显式 pre[] 不容易出错且更通用。理由：滑动递推依赖相邻状态窗口左右端点恰好各平移 1 格，若窗口长度或步长随 j 变化（如等差跳跃或分段边界）就会失效；而 pre[] 只需 O(k) 空间即可直接回答任意 [L, R] 区间和。常见错路：在滑动递推中把 f[i - 1] 直接压成一维导致覆盖后减去错误旧值。"),
    ],
))

SEC.append(WALK(
    "用法 · 前缀和优化 DP：逆序对数列计数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2513" target="_blank" rel="noopener">洛谷 P2513 [HAOI2009] 逆序对数列</a> <span class="badge diff">普及+/提高</span> —— 求 <code>1..n</code> 的全排列中恰好含 <code>k</code> 个逆序对的数列个数，对 <code>10000</code> 取模（<code>1 &le; n &le; 1000</code>，<code>0 &le; k &le; 1000</code>）。样例输入 <code>4 1</code> 输出 <code>3</code>。')],
    [("① 滚动层前缀和与 O(1) 转移",
      [C(r'''pre[0] = f[0];
for (int j = 1; j <= k; ++j)
    pre[j] = (pre[j - 1] + f[j]) % MOD;
for (int j = 0; j <= k; ++j) {
    int sub = (j >= i) ? pre[j - i] : 0;
    f[j] = (pre[j] - sub + MOD) % MOD;
}''', "核心转移片段")],
      [P("先把上一层 <code>f</code> 汇总进 <code>pre</code> 再原地覆写 <code>f</code>，既保证读写分离、无后效性，又省下二维数组空间。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

static constexpr int MOD = 10000;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    if (!(cin >> n >> k)) return 0;
    vector<int> f(k + 1, 0), pre(k + 1, 0);
    f[0] = 1;
    for (int i = 2; i <= n; ++i) {
        pre[0] = f[0];
        for (int j = 1; j <= k; ++j) {
            pre[j] = pre[j - 1] + f[j];
            if (pre[j] >= MOD) pre[j] -= MOD;
        }
        for (int j = 0; j <= k; ++j) {
            int val = pre[j] - (j >= i ? pre[j - i] : 0);
            if (val < 0) val += MOD;
            f[j] = val;
        }
    }
    cout << f[k] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("外层从 <code>i = 2</code> 开始（<code>i = 1</code> 时只有 0 个逆序对方案数 1），总时间 <code>O(nk)</code>、空间 <code>O(k)</code>，边界 <code>k = 0</code> 与 <code>n = 1</code> 均直接输出 <code>1</code>。")])],
    [P("竞赛用法：见到「状态第二维是连续区间求和且窗口长度仅与当前阶段有关」的计数 DP，第一时间用滚动前缀和把 <code>O(nk<sup>2</sup>)</code> 降到 <code>O(nk)</code>；唯一高频坑是取模相减出现负数。")],
    cover="覆盖：前缀和优化 DP / 洛谷 P2513",
    tags=["模型：前缀和优化 DP", "O(nk) / O(k)", "坑：取模防负"],
))

# ================================================================ 主题 2：数据结构优化 DP
SEC.append(INTRO(
    "数据结构优化 DP：用线段树 / 树状数组维护非单调决策最值",
    what=[P("当 DP 转移形如 <code>f[i] = min<sub>j &isin; [L<sub>i</sub>, R<sub>i</sub>]</sub> { f[j] } + w<sub>i</sub></code>（或按值域 <code>a<sub>j</sub> &le; a<sub>i</sub></code> 查前缀最值），且询问区间左右端点不再同步单调移动时，单调队列失效。此时将已算出的 <code>f[j]</code> 以决策关键字为下标存入<b>线段树</b>或<b>树状数组</b>，把每次决策枚举替换为一次 <code>O(log V)</code> 区间查询与一次单点更新。")],
    can=[L([
        "<b>区间最值转移</b>：任意静态/动态区间的 <code>min / max</code>、求和，单次转移 <code>O(log V)</code>；",
        "<b>带整体偏移转移</b>：若前驱状态随阶段推进需要统一加上补偿代价（区间加），使用懒标记线段树同时维护区间加与区间最值；",
        "<b>选型分工</b>：前缀最值/前缀和且无区间改时优先树状数组（常数小、代码短）；任意区间最值或需要区间加时必须用线段树。",
    ])],
    frame=[
        C(r'''// 线段树维护区间最小值的 DP 优化最小骨架
struct SegMin {
    int n;
    vector<long long> tr;
    SegMin(int n) : n(n), tr(4 * n + 4, 4e18) {}
    void upd(int p, int l, int r, int pos, long long v) {
        if (l == r) { tr[p] = min(tr[p], v); return; }
        int m = (l + r) >> 1;
        if (pos <= m) upd(p << 1, l, m, pos, v);
        else upd(p << 1 | 1, m + 1, r, pos, v);
        tr[p] = min(tr[p << 1], tr[p << 1 | 1]);
    }
    long long qry(int p, int l, int r, int ql, int qr) {
        if (ql <= l && r <= qr) return tr[p];
        int m = (l + r) >> 1;
        long long res = 4e18;
        if (ql <= m) res = min(res, qry(p << 1, l, m, ql, qr));
        if (qr > m)  res = min(res, qry(p << 1 | 1, m + 1, r, ql, qr));
        return res;
    }
};''', "基本框架：区间最小值线段树"),
        T(["决策查询形态", "推荐数据结构", "单次复杂度", "典型例题"], [
            ["前缀 <code>[1, x]</code> 最值 / 和", "树状数组（BIT）", "<code>O(log V)</code>", "LIS 计数、二维偏序 DP（P3287）"],
            ["任意区间 <code>[L, R]</code> 最值", "单点修改线段树", "<code>O(log V)</code>", "带权区间覆盖 DP（P4644）"],
            ["区间加 + 区间最值", "懒标记线段树", "<code>O(log V)</code>", "分段补偿最优化 DP（P2605）"],
            ["值域过大（如 <code>10<sup>9</sup></code>）", "离散化 + 线段树 / 动态开点", "<code>O(log n)</code>", "大坐标序列 DP"],
        ]),
        DIAG("btree", cap="线段树维护区间 [1, 6] 上 dp[x] 最小值（坐标平移后 1 对应 M-1，取 min 合并左右儿子）", root={
            "t": "[1,6] min=0", "kids": [
                {"t": "[1,3] min=0", "kids": [
                    {"t": "[1,2] min=0", "kids": [{"t": "1:0"}, {"t": "2:1"}]},
                    {"t": "3:3"},
                ]},
                {"t": "[4,6] min=3", "kids": [
                    {"t": "[4,5] min=3", "kids": [{"t": "4:3"}, {"t": "5:∞"}]},
                    {"t": "6:5"},
                ]},
            ]}, note="样例 [0,0](1), [0,2](3), [3,4](2) 平移 +2 存入 [1..6]：dp[1]=0，dp[2]=1，dp[4]=3，查询 [4,6] 得 3 再加 2 更新 dp[6]=5"),
    ],
    cover="覆盖：数据结构优化 DP 定位、骨架与选型表",
    think=[
        ("既然树状数组代码更短、常数更小，为什么区间覆盖 DP 不能用树状数组替代线段树来查 [L - 1, R] 最小值？",
         "结论：不能直接替代，因为最小值运算不具备可减性。理由：树状数组只能高效维护从起点出发的前缀 [1, x] 最值；若要查任意 [L, R] 的 min，无法用 min(1..R) 减去 min(1..L-1) 还原，必须借助线段树把区间拆成 O(log n) 个互不相交的子区间分别取 min。常见错路：误把树状数组套在任意区间最值查询上或写错后缀翻转方向。"),
    ],
))

SEC.append(DERIVE(
    "带权区间覆盖的排序无后效性与线段树转移推导",
    [P("问题：给定目标时段 <code>[M, E]</code> 与 <code>N</code> 头奶牛，每头奶牛覆盖 <code>[T<sub>1</sub>, T<sub>2</sub>]</code> 花费 <code>S</code>，求完全覆盖 <code>[M, E]</code> 的最小总花费。若定义 <code>f[x]</code> 为恰好覆盖 <code>[M, x]</code> 的最小花费，朴素枚举每头奶牛在 <code>[T<sub>1</sub> - 1, T<sub>2</sub>]</code> 中找最小前驱需 <code>O(N &middot; (E - M))</code>，当 <code>N = 10<sup>4</sup>, E - M = 5 &times; 10<sup>5</sup></code> 时高达 <code>5 &times; 10<sup>9</sup></code>。")],
    [("① 按右端点升序保证转移无后效性",
      [P("先把每头奶牛裁剪到目标范围：<code>l = max(T<sub>1</sub>, M)</code>、<code>r = min(T<sub>2</sub>, E)</code>，忽略 <code>l &gt; r</code> 的无效奶牛。将有效奶牛按右端点 <code>r</code> 从小到大排序：处理当前奶牛 <code>[l, r]</code> 时，所有右端点 <code>&lt; r</code> 的奶牛都已更新完毕，因此最优覆盖到 <code>[l - 1, r]</code> 任意位置 <code>x</code> 的方案都已在 <code>f[x]</code> 中就绪，接上当前奶牛即可覆盖到 <code>r</code>：<code>f[r] = min(f[r], min<sub>x &isin; [l - 1, r]</sub> f[x] + S)</code>。")],
      [P("验证：样例 <code>M = 0, E = 4</code>，奶牛按 <code>r</code> 排序为 <code>[0,0](1)</code>、<code>[0,2](3)</code>、<code>[3,4](2)</code>。初始化 <code>f[-1] = 0</code>；第一头查 <code>[-1,0]</code> 得 <code>0</code> 更新 <code>f[0] = 1</code>；第二头查 <code>[-1,2]</code> 得 <code>0</code> 更新 <code>f[2] = 3</code>；第三头查 <code>[2,4]</code> 得 <code>3</code> 更新 <code>f[4] = 5</code>，恰好覆盖 <code>[0,4]</code>。")]),
     ("② 坐标平移与线段树接管区间查询",
      [P("因为 <code>l - 1</code> 最小可到 <code>M - 1</code>，把所有时刻统一加上偏移 <code>2 - M</code>，使 <code>M - 1</code> 映射到下标 <code>1</code>、<code>E</code> 映射到 <code>len = E - M + 2</code>。初始化线段树中位置 <code>1</code> 为 <code>0</code>、其余为 <code>INF</code>，对每头排序后的奶牛做一次 <code>qry(l - 1, r)</code> 再做一次单点取 <code>min</code> 更新 <code>upd(r, best + S)</code>，最终读取单点 <code>qry(len, len)</code> 即可。")],
      [P("验证：当 <code>M = 0, E = 4</code> 时 <code>len = 6</code>，映射后时刻 <code>-1 &rarr; 1</code>、<code>0 &rarr; 2</code>、<code>2 &rarr; 4</code>、<code>4 &rarr; 6</code>，不再出现负下标。")])],
    [P("结论：按右端点排序配合区间最小值线段树，带权区间覆盖的复杂度从 <code>O(N(E - M))</code> 压至 <code>O(N log(E - M))</code>。"),
     DIAG("compare", cap="朴素枚举前驱 vs 线段树维护区间最值",
          left=("朴素 DP：O(N(E - M))", ["每头奶牛线性扫 [l - 1, r] 找最小 f[x]", "N=10^4, E-M=5×10^5 时约 5×10^9 次操作（TLE）", "若不按右端点排序还会漏掉跨牛转移"]),
          right=("线段树优化 DP：O(N log(E - M))", ["按右端点升序确保前缀最优解已就绪", "每次查询与单点更新仅 O(log(E - M)) ≈ 19 步", "总操作约 2×10^5，毫秒级通过"]))],
    cover="覆盖：按右端点排序无后效性 / 坐标平移与线段树优化",
    think=[
        ("如果存在两头奶牛右端点相同但左端点不同，它们之间的相对顺序会影响答案吗？",
         "结论：不影响最终答案。理由：右端点同为 r 的两头奶牛 A 和 B，若在最优解中同时选用两者，其中左端点更靠右的那头区间被另一头完全包含，且花费为正，去掉它总花费严格更小，因此最优解绝不会同时选两头右端点相同的奶牛。常见错路：误以为需要按左端点二次排序甚至对同右端点跑多次松弛。"),
    ],
))

SEC.append(WALK(
    "数据结构优化 DP 落地：带权区间覆盖（清理牛棚）",
    [P('例题 · [USACO05DEC] Cleaning Shifts S · <a href="https://www.luogu.com.cn/problem/P4644" target="_blank" rel="noopener">洛谷 P4644</a> <span class="badge diff">提高+/省选-</span> —— 给出目标时段 <code>[M, E]</code> 与 <code>N</code> 头奶牛的工作区间 <code>[T<sub>1</sub>, T<sub>2</sub>]</code> 及报酬 <code>S</code>，求完全覆盖 <code>[M, E]</code> 的最小总报酬，无解输出 <code>-1</code>（<code>1 &le; N &le; 10<sup>4</sup></code>，<code>0 &le; M &le; E &le; 5 &times; 10<sup>5</sup></code>）。')],
    [("① 裁剪排序与主流程逻辑",
      [C(r'''struct Cow { int l, r; long long s; };
vector<Cow> a;
for (int i = 0; i < n; ++i) {
    int l, r; long long s;
    cin >> l >> r >> s;
    l = max(l, M); r = min(r, E);
    if (l <= r) a.push_back({l - M + 2, r - M + 2, s});
}
sort(a.begin(), a.end(), [](const Cow& x, const Cow& y) {
    return x.r < y.r;
});''', "裁剪、平移坐标并按右端点排序"),
       DIAG("flow", cap="P4644 线段树优化 DP 执行主流程", items=[
           "读入 N, M, E，令 len = E - M + 2",
           {"c": "l = max(T1, M); r = min(T2, E);", "t": "裁剪到目标范围并平移到 [2, len]"},
           {"c": "sort by r asc; seg.upd(1, 0);", "t": "按右端点排序，初始化虚拟起点 f[M-1] = 0"},
           {"q": "cur = seg.qry(l - 1, r) < INF ?", "yes": "seg.upd(r, cur + s)", "no": "当前奶牛无法接续，跳过"},
           "查询 seg.qry(len, len)，若为 INF 输出 -1，否则输出该值",
       ])],
      [P("先把越界端点裁剪进 <code>[M, E]</code> 再整体加 <code>2 - M</code>，既防止负下标和越界，又保证覆盖到 <code>M</code> 时查询左界 <code>l - 1 = 1</code> 恰好读到虚拟起点 <code>f[M - 1] = 0</code>。")]),
     ("② 线段树单点取 min 与区间查 min",
      [C(r'''void upd(int p, int l, int r, int pos, long long v) {
    if (l == r) { tr[p] = min(tr[p], v); return; }
    int m = (l + r) >> 1;
    if (pos <= m) upd(p << 1, l, m, pos, v);
    else upd(p << 1 | 1, m + 1, r, pos, v);
    tr[p] = min(tr[p << 1], tr[p << 1 | 1]);
}''', "单点取 min 更新")],
      [P("叶子节点必须写 <code>tr[p] = min(tr[p], v)</code> 而非直接赋值，否则同一右端点后来的较差奶牛会覆盖掉先前更优的花费。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

static constexpr long long INF = 4e18;

struct Cow {
    int l, r;
    long long s;
};

struct SegTree {
    int n;
    vector<long long> tr;
    SegTree(int n = 0) : n(n), tr(4 * n + 4, INF) {}
    void upd(int p, int l, int r, int pos, long long v) {
        if (l == r) {
            if (v < tr[p]) tr[p] = v;
            return;
        }
        int m = (l + r) >> 1;
        if (pos <= m) upd(p << 1, l, m, pos, v);
        else upd(p << 1 | 1, m + 1, r, pos, v);
        tr[p] = min(tr[p << 1], tr[p << 1 | 1]);
    }
    long long qry(int p, int l, int r, int ql, int qr) const {
        if (ql <= l && r <= qr) return tr[p];
        int m = (l + r) >> 1;
        long long res = INF;
        if (ql <= m) res = min(res, qry(p << 1, l, m, ql, qr));
        if (qr > m)  res = min(res, qry(p << 1 | 1, m + 1, r, ql, qr));
        return res;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, M, E;
    if (!(cin >> n >> M >> E)) return 0;
    int len = E - M + 2;
    vector<Cow> cows;
    cows.reserve(n);
    for (int i = 0; i < n; ++i) {
        int l, r;
        long long s;
        cin >> l >> r >> s;
        l = max(l, M);
        r = min(r, E);
        if (l <= r) cows.push_back({l - M + 2, r - M + 2, s});
    }
    sort(cows.begin(), cows.end(), [](const Cow& a, const Cow& b) {
        return a.r < b.r;
    });
    SegTree seg(len);
    seg.upd(1, 1, len, 1, 0);
    for (const auto& c : cows) {
        long long best = seg.qry(1, 1, len, c.l - 1, c.r);
        if (best < INF) seg.upd(1, 1, len, c.r, best + c.s);
    }
    long long ans = seg.qry(1, 1, len, len, len);
    cout << (ans >= INF ? -1 : ans) << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总时间 <code>O(N log N + N log(E - M))</code>，空间 <code>O(E - M)</code>；若 <code>E - M</code> 达到 <code>10<sup>9</sup></code>，只需把所有 <code>l - 1</code> 和 <code>r</code> 收集离散化即可把值域压回 <code>2N</code>。")])],
    [P("竞赛用法：见到「按区间端点排序后，从一段前驱区间取最优值转移」的 DP，直接上单点取最值 + 区间查最值线段树；高频坑点是起点偏移（<code>M - 1</code> 设 <code>0</code> 而非 <code>M</code> 设 <code>0</code>）以及 <code>INF + s</code> 溢出。")],
    cover="覆盖：洛谷 P4644 / 线段树优化 DP 落地",
    tags=["模型：线段树优化 DP", "O(N log V)", "坑：虚拟起点 M-1"],
    think=[
        ("为什么要把虚拟起点 M - 1 设为 0，而不是把 M 设为 0 并让奶牛查询 [l, r]？",
         "结论：设 f[M] = 0 会把『尚未覆盖时刻 M』误判成已覆盖。理由：若 M = 0 且令 f[0] = 0，此时来一头 [1, 4] 的奶牛去查 [l - 1, r] = [0, 4] 会读到 0 并认为 [0, 4] 已被覆盖，实际上时刻 0 根本没人工作；将起点左移一格设为 f[M - 1] = 0 才严格表示『空前缀覆盖花费为 0』。常见错路：忘记左移起点导致漏覆盖左端点 M。"),
    ],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（前缀和取模漏补正数）：</b>模意义下 <code>pre[r] - pre[l - 1]</code> 可能为负，若忘记 <code>+ MOD</code> 再取模会导致后续状态全部变负而 WA。",
    "<b>错 2（INF 加法溢出）：</b>线段树把不可达状态设为 <code>LLONG_MAX</code>，后续 <code>best + s</code> 直接回绕成极大负数并被 <code>min</code> 选中；务必使用 <code>4e18</code> 并在转移前判断 <code>best &lt; INF</code>。",
    "<b>错 3（离散化漏放转移点）：</b>当值域需要离散化时，除了 <code>r</code>，还必须把查询边界 <code>l - 1</code>（以及起点 <code>M - 1</code>）一并放进离散化数组，否则二分找下标会发生偏移。",
    "<b>错 4（单点更新直接覆盖）：</b>多个不同奶牛或状态可能落到同一个决策位置，线段树叶子必须用 <code>min / max</code> 合并，绝不能直接 <code>tr[p] = v</code>。",
]))

SEC.append(REPRO(
    "合上代码独立默写 P2513 的滚动前缀和转移与 P4644 的区间最小值线段树，各自用暴力 O(n^2) 对拍 500 组随机小数据。",
    "尝试把 P4644 里的坐标平移改为对 {M - 1, l - 1, r, E} 离散化，验证当 M = 0, E = 10^9 时代码依然毫秒通过。",
))

M = MATH("数学补给：DP 转移代数结构与空间估算", [
    P("从代数角度看，内层转移能否被某种数据结构加速，取决于聚合运算 <code>&oplus;</code> 的性质：若 <code>&oplus;</code> 构成<b>阿贝尔群</b>（如模加法、异或，存在逆元），任意区间查询都能由两个前缀相减 <code>O(1)</code> 解决；若 <code>&oplus;</code> 仅构成<b>幺半群</b>（如 <code>min / max</code> 无逆元），前缀查询可用树状数组 <code>O(log V)</code>，任意区间查询则需线段树把区间分解为不超过 <code>2 log<sub>2</sub> V</code> 个节点聚合。"),
    P("空间估算：当线段树值域 <code>V = 5 &times; 10<sup>5</sup></code> 时，4 倍数组长度约 <code>2 &times; 10<sup>6</sup></code>，存放 <code>long long</code>（8 字节）约占 <code>16 MB</code>；二维树状数组在 <code>K = 500, H = 5500</code> 时存放 <code>int</code>（4 字节）约占 <code>505 &times; 5505 &times; 4 B &approx; 11.1 MB</code>，均远低于常规 128 MB 上限。"),
])

CHECK = [
    "能一眼区分什么时候用滚动数组、什么时候用前缀和、什么时候必须上树状数组或线段树。",
    "能在 5 分钟内写出无 Bug 的区间最小值线段树与取模前缀和 DP，不犯负余数与 INF 溢出错误。",
    "做区间覆盖或带补偿代价的分段 DP 时，知道如何构造虚拟起点、按右端点排序并利用懒标记维护前驱增量。",
]

CH1 = CH(
    "[SCOI2014] 方伯伯的玉米田", "P3287", "提高+/省选-", "https://www.luogu.com.cn/problem/P3287",
    [P("给定长度为 <code>N</code> 的序列 <code>a<sub>1..N</sub></code>，最多执行 <code>K</code> 次操作，每次选一段区间 <code>[L, R]</code> 将区间内所有数加 <code>1</code>；之后可任意删除元素，使剩余元素单调不下降。求最多保留多少个元素（<code>2 &le; N &lt; 10<sup>4</sup></code>，<code>2 &le; K &le; 500</code>，<code>1 &le; a<sub>i</sub> &le; 5000</code>）。")],
    sample="输入：\n3 1\n2 1 3\n\n输出：\n3",
    hint=[
        "贪心思考：如果某次拔高操作只作用到下标 R < N，把它的右端点延伸到 N 会让答案变差吗？",
        "确定每次操作右端点必为 N 后，前 i 株玉米被拔高的总次数一定随下标单调不减，可以把 (拔高次数, 最终高度) 看成二维偏序！",
    ],
    idea=[
        "<b>性质压缩</b>：把任意区间操作 [L, R] 延长为后缀 [L, N]，区间内所有相对大小不变，右侧元素整体抬高不会破坏已选不下降子序列，且给右侧留出更大空间，因此最优解中所有操作右端点均可取 N。",
        "<b>状态设计</b>：设 f[i][j] 表示以第 i 株玉米结尾、且该株共被拔高 j 次时的最长不下降子序列长度。因为操作都是后缀加，前驱 p < i 被拔高次数 q 必满足 q <= j，且最终高度满足 a[p] + q <= a[i] + j。",
        "<b>二维树状数组优化</b>：按 i 从 1 到 N 枚举，内层倒序枚举 j = K..0（防同一株玉米自我转移），用二维树状数组维护 (j + 1, a[i] + j) 的前缀最大值，单次转移 O(log K log(A + K))，总时间 O(NK log K log(A + K))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

static constexpr int MAXK = 505;
static constexpr int MAXH = 5505;

int bit[MAXK][MAXH];
int maxK, maxH;

void upd(int x, int y, int val) {
    for (int i = x; i <= maxK; i += i & -i)
        for (int j = y; j <= maxH; j += j & -j)
            if (val > bit[i][j]) bit[i][j] = val;
}

int qry(int x, int y) {
    int res = 0;
    for (int i = x; i > 0; i -= i & -i)
        for (int j = y; j > 0; j -= j & -j)
            if (bit[i][j] > res) res = bit[i][j];
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    if (!(cin >> n >> k)) return 0;
    vector<int> a(n + 1);
    int mxA = 0;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        mxA = max(mxA, a[i]);
    }
    maxK = k + 1;
    maxH = mxA + k;
    int ans = 0;
    for (int i = 1; i <= n; ++i) {
        for (int j = k; j >= 0; --j) {
            int cur = qry(j + 1, a[i] + j) + 1;
            if (cur > ans) ans = cur;
            upd(j + 1, a[i] + j, cur);
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("for (int j = k; j >= 0; --j)", "倒序枚举拔高次数，保证查询到的 (q <= j) 全部来自之前的玉米 p < i，不会把第 i 株自身重复计数。"),
        ("upd(j + 1, a[i] + j, cur)", "第一维偏移 +1 避免 j = 0 时树状数组死循环；第二维范围是 max(a_i) + k <= 5500。"),
    ],
    pitfalls=[
        "忘记把第一维 j 平移为 j + 1，导致树状数组在 x = 0 处死循环。",
        "内层把 j 写成正序 0..k，导致同一株玉米在同一位置被多次累加进子序列。",
    ],
)

CH2 = CH(
    "[ZJOI2010] 基站选址", "P2605", "省选/NOI-", "https://www.luogu.com.cn/problem/P2605",
    [P("直线上有 <code>N</code> 个村庄（位置 <code>D<sub>1..N</sub></code> 递增，<code>D<sub>1</sub> = 0</code>），最多建 <code>K</code> 个基站。第 <code>i</code> 村建站费用 <code>C<sub>i</sub></code>，覆盖半径 <code>S<sub>i</sub></code>（只要有基站落在 <code>[D<sub>i</sub> - S<sub>i</sub>, D<sub>i</sub> + S<sub>i</sub>]</code> 内即被覆盖），未被覆盖需付补偿费 <code>W<sub>i</sub></code>。求最小总费用（<code>K &le; N &le; 2 &times; 10<sup>4</sup></code>，<code>K &le; 100</code>）。")],
    sample="输入：\n3 2\n1 2\n2 3 2\n1 1 0\n10 20 30\n\n输出：\n4",
    hint=[
        "在最右侧加一个距离为 +∞、建站费用 0 的哨兵村庄 N + 1，把「最多建 K 个」统一成「最后一个基站恰好建在 N + 1」。",
        "对每个村庄 v 二分出能覆盖它的最左/最右基站编号 [st_v, ed_v]；当枚举当前基站位置 i 跨过 ed_v 时，哪些前驱决策 j 会从此多付出 W_v 的补偿费？",
    ],
    idea=[
        "<b>分层状态与哨兵</b>：在 N + 1 处放哨兵（D = +∞, C = 0, S = 0, W = 0），枚举建了 p = 1..K + 1 个基站且第 p 个在 i 处：f[p][i] = min_{j < i} { f[p - 1][j] + cost(j, i) } + C[i]，其中 cost(j, i) 是落在 (j, i) 之间且既不被 j 也不被 i 覆盖的村庄补偿费总和。",
        "<b>区间加懒标记线段树</b>：预处理每个村庄 v 被覆盖的基站下标区间 [st_v, ed_v]。在固定层 p 从左到右扫描 i 时，用线段树维护每个前驱 j 的当前值 f[p - 1][j] + cost(j, i)。查询 [1, i - 1] 最小值即可算出 f[p][i]。",
        "<b>增量维护 cost</b>：当 i 即将右移到 i + 1 时，所有满足 ed_v == i 的村庄 v 不再可能被未来位置 > i 的基站覆盖，因此凡是前驱 j < st_v 的决策都必定要支付 W_v；直接对线段树区间 [1, st_v - 1] 加上 W_v。总时间 O(NK log N)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

static constexpr long long INF = 4e18;

struct SegTree {
    int n;
    vector<long long> mn, tag;
    SegTree(int n = 0) : n(n), mn(4 * n + 4, INF), tag(4 * n + 4, 0) {}
    void build(int p, int l, int r, const vector<long long>& a) {
        tag[p] = 0;
        if (l == r) { mn[p] = a[l]; return; }
        int m = (l + r) >> 1;
        build(p << 1, l, m, a);
        build(p << 1 | 1, m + 1, r, a);
        mn[p] = min(mn[p << 1], mn[p << 1 | 1]);
    }
    void push(int p) {
        if (tag[p]) {
            long long t = tag[p];
            mn[p << 1] += t; tag[p << 1] += t;
            mn[p << 1 | 1] += t; tag[p << 1 | 1] += t;
            tag[p] = 0;
        }
    }
    void add(int p, int l, int r, int ql, int qr, long long v) {
        if (ql > qr) return;
        if (ql <= l && r <= qr) { mn[p] += v; tag[p] += v; return; }
        push(p);
        int m = (l + r) >> 1;
        if (ql <= m) add(p << 1, l, m, ql, qr, v);
        if (qr > m)  add(p << 1 | 1, m + 1, r, ql, qr, v);
        mn[p] = min(mn[p << 1], mn[p << 1 | 1]);
    }
    long long qry(int p, int l, int r, int ql, int qr) {
        if (ql > qr) return INF;
        if (ql <= l && r <= qr) return mn[p];
        push(p);
        int m = (l + r) >> 1;
        long long res = INF;
        if (ql <= m) res = min(res, qry(p << 1, l, m, ql, qr));
        if (qr > m)  res = min(res, qry(p << 1 | 1, m + 1, r, ql, qr));
        return res;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    if (!(cin >> n >> k)) return 0;
    vector<long long> d(n + 2, 0), c(n + 2, 0), s(n + 2, 0), w(n + 2, 0);
    for (int i = 2; i <= n; ++i) cin >> d[i];
    for (int i = 1; i <= n; ++i) cin >> c[i];
    for (int i = 1; i <= n; ++i) cin >> s[i];
    for (int i = 1; i <= n; ++i) cin >> w[i];
    int m = n + 1;
    d[m] = (long long)4e9;
    vector<int> st(m + 1), ed(m + 1);
    vector<vector<int>> endAt(m + 1);
    for (int i = 1; i <= n; ++i) {
        st[i] = int(lower_bound(d.begin() + 1, d.begin() + n + 1, d[i] - s[i]) - d.begin());
        ed[i] = int(upper_bound(d.begin() + 1, d.begin() + n + 1, d[i] + s[i]) - d.begin()) - 1;
        endAt[ed[i]].push_back(i);
    }
    vector<long long> f(m + 1, INF), nf(m + 1, INF);
    long long unpaid = 0;
    for (int i = 1; i <= m; ++i) {
        f[i] = unpaid + c[i];
        for (int v : endAt[i]) unpaid += w[v];
    }
    long long ans = f[m];
    SegTree seg(m);
    for (int p = 2; p <= k + 1; ++p) {
        seg.build(1, 1, m, f);
        fill(nf.begin(), nf.end(), INF);
        for (int i = 1; i <= m; ++i) {
            if (i >= p) {
                long long best = seg.qry(1, 1, m, 1, i - 1);
                if (best < INF) nf[i] = best + c[i];
            }
            for (int v : endAt[i]) {
                if (st[v] > 1) seg.add(1, 1, m, 1, st[v] - 1, w[v]);
            }
        }
        f.swap(nf);
        ans = min(ans, f[m]);
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("st[i] / ed[i] 二分边界", "用 lower_bound 找第一个 >= D[i] - S[i] 的基站，upper_bound - 1 找最后一个 <= D[i] + S[i] 的基站，范围严格限定在 1..n。"),
        ("for (int v : endAt[i]) seg.add(..., 1, st[v] - 1, w[v])", "所有在 i 处失效的村庄，其补偿费必须在算完 nf[i] 之后再加到 [1, st[v] - 1]，供后续 i + 1..m 的转移查询。"),
    ],
    pitfalls=[
        "忘记在 n + 1 放哨兵导致右侧未被覆盖的村庄漏算补偿费，或把哨兵距离设得不够大（D_i + S_i 最大 2e9，哨兵距离需 >= 4e9）。",
        "内层循环在 i < p 时跳过 endAt[i] 的区间加，导致前面失效村庄的补偿费漏加给后续状态。",
    ],
)

LESSONS = [LESSON(
    133, "DP 优化（一）：降维、前缀和与数据结构优化 DP",
    "从滚动数组降维、前缀和消去区间求和，进阶到树状数组与线段树维护非单调决策区间最值，建立 DP 优化的第一道方法论底座。",
    75, ["滚动数组", "前缀和优化", "数据结构优化 DP"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 动态规划优化（前缀和 / 数据结构）", "《算法竞赛进阶指南》0x59 单调队列与数据结构优化 DP"],
)]
