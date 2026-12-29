# -*- coding: utf-8 -*-
"""第 124 节 · 基环树 DP 与环形 DP 进阶"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("线性 DP 和树形 DP 都依赖一个共同前提：转移图是无环的。一旦序列首尾相连形成<b>环</b>，或者一棵树多出一条边变成<b>基环树</b>，状态之间就会出现循环依赖，直接转移会破坏无后效性。本节按「环形序列 DP 破环 → 基环树（森林）找环断边」的顺序，给出两类把环彻底转化为无环结构的通用框架。"))
SEC.append(Q("一切环形与基环树 DP 的核心都在做同一件事：找出一处断开位置，通过「二倍展开」或「枚举断开处状态」把循环依赖消灭为线性或树形无后效性转移。"))

# ================================================================ 主题 1：环形 DP 进阶
SEC.append(INTRO(
    "环形 DP 进阶：二倍展开与首尾分类讨论",
    what=[P("<b>环形 DP</b>指状态排布在首尾相接的环上（元素 <code>n</code> 与元素 <code>1</code> 相邻）。根据转移是否受「全局资源上限」或「相邻耦合」限制，破环手段分为两类：<b>断环成链</b>（复制一份拼成长度 <code>2n</code> 的序列）和<b>首尾分类讨论</b>（把环上第 <code>n</code> 项与第 <code>1</code> 项的衔接关系固定下来，跑两次普通线性 DP）。")],
    can=[L(["<b>断环成链</b>：适合区间合并、定长滑动窗口最值等「每个答案都落在某段长度 &le; n 的连续子段内」的问题，时空复杂度仍维持线性或区间 DP 级别；",
            "<b>首尾分类讨论</b>：适合带全局个数限制（如总共选 <code>B</code> 个点）且首尾有相邻影响的问题，时间仅乘常数 <code>2</code>，空间不变；",
            "<b>边界</b>：若题目要求从环上总共选恰好 <code>k</code> 个元素且可以跨过边界，单纯把数组复制两倍无法防止同一位置在 <code>i</code> 和 <code>i+n</code> 被重复计数，此时必须改用首尾分类。"])],
    frame=[C(r'''// 首尾分类两次线性 DP 最小骨架
// 第 1 遍：禁止第 n 项与第 1 项衔接（普通链上 DP）
init_case1();
run_linear_dp();
long long ans = collect_case1();

// 第 2 遍：强制第 1 项承接第 n 项的状态，结尾必须留在衔接态
init_case2();
run_linear_dp();
ans = max(ans, collect_case2());''', "首尾分类最小框架"),
           T(["破环方式", "核心操作", "典型场景与复杂度"], [
               ["断环成链", "令 a[i+n] = a[i]，枚举长度 &le; n 的窗口或区间", "石子合并、环上最大子段/直径，O(n) ~ O(n³)"],
               ["首尾分类讨论", "固定 (1, n) 是否同时选/衔接，分别跑线性 DP", "打家劫舍 II、环形休息 Naptime，时间仅 &times;2"],
           ]),
           DIAG("compare", cap="断环成链 vs 首尾分类讨论适用边界对比",
                left=("断环成链（复制两倍）", ["a[1..2n]，枚举起点 l ∈ [1, n]", "适合连续区间或定长窗口最值", "无法直接限制跨边界全局选点去重"]),
                right=("首尾分类讨论（跑两次 DP）", ["拆成「不跨首尾」与「强制跨首尾」", "直接复用线性 DP 转移方程", "天然兼容总个数 B 等全局约束"]))],
    cover="覆盖：环形 DP 定义 / 两种破环方式 / 选型对比",
    think=[
        ("环形问题为什么不能一律把数组复制两倍后跑线性 DP？",
         "结论：当状态需要统计全局选点个数且允许跨段选取时，复制两倍会导致同一元素在下标 i 与 i+n 被同时选中。理由：二倍展开只保证任意连续长度不超过 n 的子区间都能作为链上子区间出现，但像环形选 B 个时段睡觉这类可以选多段的问题，在 2n 的链上做背包无法约束位置 i 与 i+n 互斥。常见错路：硬在 2n 链上枚举起点再跑 O(nb) DP，时间退化为 O(n²b) 直接超时。"),
    ],
))

SEC.append(DERIVE(
    "首尾分类讨论为什么完备：从环形睡眠效用看两次 DP",
    [P("问题：环上有 <code>n</code> 个时段（<code>1</code> 与 <code>n</code> 相邻），共选 <code>B</code> 个时段睡觉，每段连续睡眠的<b>第 1 个时段</b>效用为 <code>0</code>，其余时段获得 <code>u[i]</code>。若第 <code>n</code> 时段和第 <code>1</code> 时段都在睡，则第 <code>1</code> 时段不再是入睡阶段，可以获得 <code>u[1]</code>。直接设 <code>dp[i][j][0/1]</code>（前 <code>i</code> 时段睡 <code>j</code> 小时、第 <code>i</code> 时段醒/睡），第 <code>1</code> 时的效用却依赖还没算到的第 <code>n</code> 时，如何破环？")],
    [("① 按跨边界是否衔接分成两类",
      [P("观察环上唯一的循环依赖：只有边 <code>(n, 1)</code> 会把末尾状态传回开头。把所有合法睡眠方案按「第 <code>n</code> 时与第 <code>1</code> 时是否同时在睡」拆成两类："),
       L(["<b>情况 A（不跨边界）</b>：第 <code>n</code> 时与第 <code>1</code> 时不同时睡觉。此时第 <code>1</code> 时即使睡觉也必是入睡阶段（效用为 <code>0</code>），初值 <code>dp[1][0][0] = 0, dp[1][1][1] = 0</code>，最终答案为 <code>max(dp[n][B][0], dp[n][B][1])</code>。",
          "<b>情况 B（强制跨边界）</b>：第 <code>n</code> 时与第 <code>1</code> 时都在睡觉。此时第 <code>1</code> 时承接第 <code>n</code> 时的睡眠，必得效用 <code>u[1]</code>，初值仅开放 <code>dp[1][1][1] = u[1]</code>，其余为 <code>-&infin;</code>，最终只能从 <code>dp[n][B][1]</code> 取答案。"])],
      [P("验证：取 <code>n=4, B=2, u=[10, 1, 1, 10]</code>。情况 A 选 <code>(3,4)</code> 得 <code>10</code>；情况 B 强制第 1 与第 4 时同时睡，<code>dp[1][1][1]=10</code>，第 4 时入睡得 <code>0</code>，总计 <code>dp[4][2][1]=10</code>；若 <code>B=3</code> 选 <code>(4,1,2)</code>，情况 B 得出 <code>u[1]+u[2]=11</code>，准确覆盖跨边界最优解。")]),
     ("② 合法性与复杂度收口",
      [P("情况 A 的答案中即便不小心出现了 <code>dp[n][B][1]</code> 且第 1 时也睡了，由于情况 A 给第 1 时算的效用是 <code>0 &le; u[1]</code>，它绝不会高估真实值，且真实值会被情况 B 严格算出；因此两类取 <code>max</code> 不重不漏。每遍时间 <code>O(nb)</code>，滚动数组压掉第一维 <code>i</code> 后空间仅 <code>O(b)</code>。")],
      [P("验证：因为 <code>u[i] &ge; 0</code>，情况 A 的任何松弛值都不超过对应合法方案真实效用，而情况 B 严格要求首尾同为状态 <code>1</code>，不会混入非法方案。")])],
    [P("结论：凡是仅有相邻边 <code>(n, 1)</code> 产生循环依赖的环形 DP，只需按「第 <code>1</code> 项是否接收第 <code>n</code> 项的延续状态」改写初值与终态，用同一份线性转移跑两遍即可在 <code>O(线性时间)</code> 内精确求解。")],
    cover="覆盖：环形 DP 两次分类正确性与初值/终态推导",
    think=[
        ("情况 B 的初值里，如果忘记把 dp[1][0][0] 设为负无穷而保留为 0，会发生什么？",
         "结论：会导致 WA，且答案可能偏大或混入非法状态。理由：若 dp[1][0][0]=0，则程序允许第 1 时段不睡觉却依然从 dp[n][B][1] 统计答案，虽然此时第 1 时没拿到 u[1]，但当其他非法初值如 dp[1][1][0]=0 残留时，会在总睡眠数计数或效用累加中产生错误转移。常见错路：两遍 DP 共用数组时只改了 dp[1][1][1] 而忘记先整体重置为 -INF。"),
    ],
))

SEC.append(WALK(
    "环形 DP 进阶落地：首尾衔接限制下的最大效用",
    [P('例题 · Naptime G · <a href="https://www.luogu.com.cn/problem/P6064" target="_blank" rel="noopener">洛谷 P6064</a> <span class="badge diff">提高+</span> —— 环形一天共 <code>N</code> 小时（<code>3 &le; N &le; 3830</code>），选 <code>B</code> 小时（<code>2 &le; B &lt; N</code>）睡觉，每段连续睡眠的首小时效用为 <code>0</code>，其余小时得 <code>U[i]</code>（<code>0 &le; U[i] &le; 2&times;10⁵</code>），求最大总效用。')],
    [("① 滚动数组与内层倒序转移",
      [C(r'''// 滚动数组：j 必须从 min(i, B) 倒序到 1，防止同一小时被累加两次
for (int i = 2; i <= n; ++i) {
    int lim = min(i, b);
    for (int j = lim; j >= 0; --j) {
        int prev0 = dp[j][0], prev1 = dp[j][1];
        dp[j][0] = max(prev0, prev1);
        if (j >= 1) {
            dp[j][1] = max(dp[j - 1][0], dp[j - 1][1] + u[i]);
        } else {
            dp[j][1] = NEG_INF;
        }
    }
}''', "核心滚动转移")],
      [P("状态 <code>dp[j][1]</code> 需要上一小时的 <code>dp[j-1][0/1]</code>，因此 <code>j</code> 必须倒序枚举，否则会读到第 <code>i</code> 小时刚刚覆盖的新值；同时 <code>dp[j][0]</code> 在读完 <code>prev0/prev1</code> 后立即更新，确保本轮不相互污染。")]),
     ("② 完整程序（两次 DP 破环）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int NEG_INF = -1e9;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, b;
    if (!(cin >> n >> b)) return 0;
    vector<int> u(n + 1);
    for (int i = 1; i <= n; ++i) cin >> u[i];

    auto solve = [&](bool wrap) {
        vector<array<int, 2>> dp(b + 1, {NEG_INF, NEG_INF});
        if (!wrap) {
            dp[0][0] = 0;
            if (b >= 1) dp[1][1] = 0;
        } else {
            if (b >= 1) dp[1][1] = u[1];
        }
        for (int i = 2; i <= n; ++i) {
            int lim = min(i, b);
            for (int j = lim; j >= 0; --j) {
                int p0 = dp[j][0], p1 = dp[j][1];
                dp[j][0] = max(p0, p1);
                if (j >= 1) {
                    int v0 = dp[j - 1][0];
                    int v1 = (dp[j - 1][1] == NEG_INF ? NEG_INF : dp[j - 1][1] + u[i]);
                    dp[j][1] = max(v0, v1);
                } else {
                    dp[j][1] = NEG_INF;
                }
            }
        }
        return wrap ? dp[b][1] : max(dp[b][0], dp[b][1]);
    };

    int ans = max(solve(false), solve(true));
    cout << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 <code>O(NB)</code>，空间复杂度 <code>O(B)</code>。最大总效用不超过 <code>3830 &times; 2&times;10⁵ &approx; 7.6&times;10⁸</code>，在 <code>int</code> 范围内且安全远离 <code>NEG_INF = -1e9</code>。")])],
    [P("竞赛用法：看到「环形序列 + 选恰好 k 个 / 首尾相邻互斥或加权」，立刻用 <code>solve(false)</code> 与 <code>solve(true)</code> 两次线性 DP；复杂度与链上版本同阶，高频坑点是 <code>j</code> 正序覆盖以及 <code>NEG_INF + u[i]</code> 在极端负值下的溢出或误转移。")],
    cover="覆盖：洛谷 P6064 / 环形首尾分类两次 DP",
    tags=["模型：环形分类 DP", "O(NB)", "坑：倒序滚动与负无穷初值"],
    think=[
        ("代码里如果写成 j 从 0 递增到 lim，为什么会 WA？",
         "结论：一定会 WA，且答案明显偏大。理由：外层循环进入第 i 小时后，dp[j][1] 的转移依赖第 i-1 小时的 dp[j-1][0] 与 dp[j-1][1]。若 j 正序更新，在算 dp[j][1] 时 dp[j-1] 已被第 i 小时覆盖，等价于同一小时被反复睡了多次并重复累加 u[i]。常见错路：只滚动了一维却忘了按 0/1 背包规则把容量维倒序遍历。"),
    ],
))

# ================================================================ 主题 2：基环树 DP
SEC.append(INTRO(
    "基环树与基环树森林 DP：找环断边两次树形 DP",
    what=[P("<b>基环树</b>是恰有 <code>n</code> 个点、<code>n</code> 条边的连通图：它由<b>唯一一个简单环</b>以及挂在环上各点的<b>若干棵外向子树</b>组成。若全图有 <code>n</code> 个点、<code>n</code> 条边但不保证连通（例如每个点恰有一条出边指向仇敌/父亲），则每个连通块都是一棵基环树，整体称为<b>基环树森林</b>。")],
    can=[L(["<b>基环树最大独立集 / 最小点覆盖</b>：在每个连通块中找出环上一条边 <code>(u, v)</code>，把该边断开后分别强制不选 <code>u</code> 与强制不选 <code>v</code> 跑两次树形 DP，时间 <code>O(n)</code>；",
            "<b>基环树直径 / 最长路</b>：用拓扑排序剥离所有外向子树，求出每个环点的子树最深链 <code>d[i]</code> 与子树内直径，再在环上二倍展开用单调队列 <code>O(n)</code> 求解；",
            "<b>适用边界</b>：仅当每个连通块恰多出 1 条边（边数等于点数）时成立；若多出 <code>k</code> 条边则需仙人掌 DP 或广义圆方树。"])],
    frame=[C(r'''// 基环树森林最大独立集最小骨架（有向功能图 fa[x] 版）
for (int i = 1; i <= n; ++i) {
    if (vis[i]) continue;
    int x = i;
    while (!vis[x]) { vis[x] = 1; x = fa[x]; } // 沿 fa 走必落入环上某点
    int rt1 = x, rt2 = fa[x];                  // 环边 (rt1, rt2)
    ans += max(tree_dp(rt1, rt1), tree_dp(rt2, rt2));
}''', "基环树森林找环断边骨架"),
           T(["模型分支", "找环方式", "处理策略与复杂度"], [
               ["有向功能图（每点出度 1）", "沿 fa[x] 跳跃直到重复访问", "取 (x, fa[x]) 为断边，反向建树跑两次 DP，O(n)"],
               ["无向单环图（n 点 n 边）", "并查集判连通或 DFS 找返祖边", "跳过环边 (U, V) 跑两次树形 DP，O(n)"],
               ["基环树直径 / 环上聚合", "拓扑排序剥离度为 1 的非环点", "子树 DP + 环上断环成链单调队列，O(n)"],
           ]),
           DIAG("mtree", cap="基环树分解：唯一环（点 1-2-3）与挂在环上的外向子树", root={
               "t": "环: 1-2-3", "kids": [
                   {"t": "环点 1", "e": "断边(1,3)", "kids": [{"t": "子树 4"}, {"t": "子树 5"}]},
                   {"t": "环点 2", "kids": [{"t": "子树 6"}]},
                   {"t": "环点 3", "kids": [{"t": "子树 7"}, {"t": "子树 8"}]},
               ]
           }, note="断开环上任意一条边 (1, 3) 后，整张图立刻退化为以 1 或 3 为根的普通有根树")],
    cover="覆盖：基环树结构 / 森林分解 / 三种找环方式",
    think=[
        ("在每个点恰有一条有向边指向 fa[x] 的图里，为什么从任意未访问点沿 fa 一直跳，第一次重复访问到的点一定在环上？",
         "结论：一定在环上，绝不会停在环外树枝上。理由：因为每个点出度恰好为 1，从任意点出发形成的轨迹是一条 ρ 形路径（先沿外向树枝走若干步，进入环后永不离开）。由于我们只在同一连通块第一次遍历时沿着唯一出边前进，环外每个节点最多经过一次，首次撞到已标记节点必然是在环上走完一圈回到入环点。常见错路：把多个连通块的 vis 混在一起，若起点出发撞到之前已处理连通块的点会误判，不过在每个点出度为 1 的森林中，从任意未访问点出发只能进入当前连通块的环，不会跨块。"),
    ],
))

SEC.append(DERIVE(
    "基环树最大独立集：断开一条环边做两次树形 DP 的完备性",
    [P("问题：给定基环树（<code>n</code> 点 <code>n</code> 边），每个点有点权 <code>w[i]</code>，相邻两点不能同时选，求最大权独立集。若直接任选一点做树形 DP，环上的那条回边会把根和某个叶子重新连起来，导致无法约束这对相邻点不同时选。")],
    [("① 找环边 (u, v) 并把解空间拆成两类",
      [P("任取环上一条边 <code>(u, v)</code>。在任意合法独立集中，端点 <code>u</code> 和 <code>v</code> 之间有边相连，因此二者<b>不可能同时被选</b>，只可能出现三种情况：选 <code>u</code> 不选 <code>v</code>、不选 <code>u</code> 选 <code>v</code>、都不选。这三种情况恰好被两个条件完全覆盖：<b>「强制不选 u」</b>与<b>「强制不选 v」</b>。")],
      [P("验证：取三角形环 <code>1-2-3-1</code>，点权 <code>[5, 6, 7]</code>，断开边 <code>(1, 3)</code>。强制不选 1 时树为 <code>1-2-3</code>，选 3 得 <code>7</code>；强制不选 3 时树为 <code>3-2-1</code>，选 2 得 <code>6</code>；取最大得 <code>7</code>。")]),
     ("② 断开 (u, v) 后原图变为无环树",
      [P("删去环边 <code>(u, v)</code> 后，剩余 <code>n-1</code> 条边连通 <code>n</code> 个点，严格构成一棵树。若强制不选 <code>u</code>，则边 <code>(u, v)</code> 的约束已经自动满足（无论 <code>v</code> 选不选都不会与 <code>u</code> 冲突），于是只需以 <code>u</code> 为根在这棵树上做常规树形 DP，取 <code>dp[u][0]</code>；同理以 <code>v</code> 为根取 <code>dp[v][0]</code>，最终取 <code>max(dp[u][0], dp[v][0])</code>。")],
      [P("验证：若 <code>u, v</code> 都不选，它同时落在两次 DP 的搜索空间内，取 <code>max</code> 对最大值问题具有幂等性，不会重复累加答案。")]),
     ("③ 处理森林与有向边建树细节",
      [P("在「每人恰憎恨一人 <code>fa[i]</code>」的模型中，按 <code>fa[i] &rarr; i</code> 建有向边，每棵外向子树天然由环指向叶子，而环本身是一个有向圈。只要找到环上一点 <code>rt</code>，从 <code>rt</code> 沿有向边遍历并在遇到子结点 <code>v == rt</code> 时直接跳过，就等价于精确断开了指向 <code>rt</code> 的那条环边 <code>(pre, rt)</code>！")],
      [P("验证：由于 <code>rt</code> 的唯一入环边被跳过，遍历顺序是一棵以 <code>rt</code> 为根的合法有向树，且连通块内所有点恰好被访问一次。")])],
    [P("结论：对基环树森林的每个连通块，找一条环边 <code>(u, v)</code>，分别以 <code>u</code>、<code>v</code> 为根屏蔽该边跑树形 DP 并取 <code>max(dp[u][0], dp[v][0])</code>，累加各连通块结果即可在 <code>O(n)</code> 时间内求出全局最优解。")],
    cover="覆盖：基环树最大独立集断边两次 DP 证明",
    think=[
        ("既然强制不选 u 和强制不选 v 已经覆盖了所有情况，能不能改成「选 u 且不选 v」和「不选 u」？",
         "结论：完全可以，但在实现上「不选 u」与「不选 v」更对称、更不容易写错。理由：若采用「强制不选 u」，在以 u 为根的树形 DP 中根本不需要对 v 做任何特殊限制，直接读 dp[u][0] 即可；如果改成「强制选 u 且强制不选 v」，就需要在 DP 到 v 时特判禁止 dp[v][1] 转移，代码多出一处分支。常见错路：只跑一次以 u 为根的 DP 取 max(dp[u][0], dp[u][1])，忘记当选 u 时 v 被环边约束不能选，导致 WA。"),
    ],
))

SEC.append(WALK(
    "基环树森林最大独立集：洛谷 P2607 骑士",
    [P('例题 · [ZJOI2008] 骑士 · <a href="https://www.luogu.com.cn/problem/P2607" target="_blank" rel="noopener">洛谷 P2607</a> <span class="badge diff">省选-</span> —— <code>n &le; 10⁶</code> 名骑士，每人有战斗力 <code>w[i] &le; 10⁶</code> 且恰憎恨另一名骑士 <code>fa[i]</code>（不能同时出战），求最大总战斗力。')],
    [("① 沿 fa 寻环与链式前向星建图",
      [C(r'''// 反向建边 fa[i] -> i，使每个连通块成为外向基环树
for (int i = 1; i <= n; ++i) {
    cin >> w[i] >> fa[i];
    add_edge(fa[i], i);
}
// 寻找连通块内的环上两点 rt1 与 rt2 = fa[rt1]
int x = i;
while (!vis[x]) {
    vis[x] = 1;
    x = fa[x];
}
int rt1 = x, rt2 = fa[x];''', "寻环与反向建边"),
       DIAG("flow", cap="基环树森林找环断边与两次树形 DP 执行流程", items=[
           "读入 w[i], fa[i]，按 fa[i] -> i 建有向邻接表",
           {"q": "枚举 i = 1..n，vis[i] 已访问？", "yes": "跳过，已属前面连通块", "no": "沿 fa[x] 跳至首次重复点 rt1"},
           {"c": "rt2 = fa[rt1];", "t": "锁定环边 (rt2 -> rt1)"},
           {"c": "r1 = dfs(rt1, rt1); r2 = dfs(rt2, rt2);", "t": "分别断开指向根的环边跑树形 DP"},
           {"c": "ans += max(r1, r2);", "t": "累加本连通块最大独立集"},
       ])],
      [P("按 <code>fa[i] &rarr; i</code> 建边后，从任意环点 <code>rt</code> 出发，唯一指向 <code>rt</code> 的边必在环上；DFS 中只要遇到 <code>v == rt</code> 就跳过，就能一次把整个连通块全部标记为已访问且精准断开环边。")]),
     ("② 迭代后序 DFS 防爆栈与完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int n, fa[MAXN];
long long w[MAXN], dp0[MAXN], dp1[MAXN];
int head[MAXN], to_e[MAXN], nxt[MAXN], ecnt;
bool vis[MAXN];
int stk[MAXN], ord[MAXN];

inline void add_edge(int u, int v) {
    to_e[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

long long solve_root(int rt) {
    int top = 0, len = 0;
    stk[++top] = rt;
    while (top) {
        int u = stk[top--];
        vis[u] = true;
        ord[++len] = u;
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to_e[e];
            if (v == rt) continue; // 断开指向 rt 的环边
            stk[++top] = v;
        }
    }
    for (int i = len; i >= 1; --i) {
        int u = ord[i];
        long long s0 = 0, s1 = w[u];
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to_e[e];
            if (v == rt) continue;
            s0 += max(dp0[v], dp1[v]);
            s1 += dp0[v];
        }
        dp0[u] = s0;
        dp1[u] = s1;
    }
    return dp0[rt];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> w[i] >> fa[i];
        add_edge(fa[i], i);
    }
    long long ans = 0;
    for (int i = 1; i <= n; ++i) {
        if (vis[i]) continue;
        int x = i;
        while (!vis[x]) {
            vis[x] = true;
            x = fa[x];
        }
        int rt1 = x, rt2 = fa[x];
        long long c1 = solve_root(rt1);
        long long c2 = solve_root(rt2);
        ans += max(c1, c2);
    }
    cout << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17，迭代 DFS 零爆栈）")],
      [P("由于 <code>n &le; 10⁶</code>，退化成一条长链时递归 DFS 在 Windows 或小栈评测环境下容易爆栈，改用显式栈 <code>stk</code> 生成遍历序 <code>ord</code> 再倒序转移，时空均严格 <code>O(n)</code>，总战力用 <code>long long</code> 避免 <code>10¹²</code> 溢出。")])],
    [P("竞赛用法：只要看到「<code>n</code> 个点每人恰连一条依赖/冲突边」，立刻识别为<b>基环树森林</b>；用反向建边 + <code>vis</code> 跳 <code>fa</code> 找环点 + <code>v == rt</code> 断边跑两次树形 DP。高频坑：漏开 <code>long long</code>、只处理了一个连通块、或 <code>10⁶</code> 递归爆栈。")],
    cover="覆盖：洛谷 P2607 / 基环树森林最大独立集",
    tags=["模型：基环树森林独立集", "O(n)", "坑：long long 与 10⁶ 爆栈"],
    think=[
        ("在 P2607 中，如果出现二元环（A 恨 B 且 B 恨 A），按 fa[i] -> i 建有向边并用 v == rt 断边还能正常工作吗？",
         "结论：完全正常工作，不需要任何特判。理由：二元环有两条有向边 A -> B 与 B -> A。以 rt = A 为根遍历时，边 A -> B 被正常走过，到了 B 后扫描其出边 B -> A，因为目标节点 v == rt 恰好被跳过，等价于精准断开了 B -> A 这条环边，剩下以 A 为根的合法树。常见错路：若改建无向图，二元环会变成重边，此时绝不能仅靠「忽略父节点 fa」判重，必须按边编号 (e ^ 1) 屏蔽具体那一条环边。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（无向基环树二元环重边）：</b>在无向图中屏蔽环边时，若只写 <code>if ((u==U &amp;&amp; v==V) || (u==V &amp;&amp; v==U))</code>，遇到两点间有两条重边时会把两条边都删掉导致图不连通；应按<b>边编号</b>精准跳过一条边，或在建图时用并查集直接不加入那条成环边。",
    "<b>错 2（只算一个连通块）：</b>题目常不保证基环树连通（如 P2607、P4381 均为基环树森林），必须在 <code>for (int i = 1; i &lt;= n; ++i)</code> 外层对每个未访问连通块分别求解并累加。",
    "<b>错 3（10⁶ 规模递归爆栈与 int 溢出）：</b>基环树题数据范围常达 <code>10⁶</code>，权值和可达 <code>10¹²</code> 以上，必须使用 <code>long long</code>，且推荐迭代 DFS 或拓扑剥环避免爆栈。",
    "<b>错 4（环形两次 DP 初值污染）：</b>第二遍强制跨首尾的 DP 必须把所有不符合强制条件的初始状态设为 <code>-INF</code>，并防止 <code>-INF + w</code> 参与转移时意外复活或下溢。",
]))

SEC.append(REPRO(
    "合上页面，分别默写「P6064 两次线性 DP」与「P2607 沿 fa 寻环 + 迭代树形 DP」，用 <code>n &le; 15</code> 的随机基环树森林与 <code>O(2ⁿ)</code> 暴力状压对拍 500 组（务必覆盖二元环与多连通块）。",
    "把 P2607 中 <code>max(solve_root(rt1), solve_root(rt2))</code> 故意删成只跑 <code>solve_root(rt1)</code>，观察对拍给出的最小反例（通常是 3 元环且最优解必选 <code>rt1</code>）。",
))

M = MATH("数学补给：基环树边点数性质与线性内存估算", [
    P("<b>边点数恒等式：</b>任意连通图若满足 <code>|E| = |V|</code>，由树恰有 <code>|V|-1</code> 条边可知，它必等于一棵生成树加上恰好 1 条非树边，因此有且仅有 1 个简单环。对于每个点出度恰为 <code>1</code> 的有向图，每个弱连通分量内出度之和等于点数，故每个连通块都严格满足 <code>|E| = |V|</code>，必然是基环树。"),
    P("<b>时间与空间估算（以 <code>n = 10⁶</code> 为例）：</b>每条边在寻环阶段最多经过 1 次，在两次树形 DP 中每个连通块遍历 2 遍，总访问次数严格线性 <code>O(n)</code>。使用链式前向星（<code>head/to_e/nxt/fa/stk/ord</code> 均为 <code>4B</code> 整型，<code>w/dp0/dp1</code> 为 <code>8B</code>），<code>10⁶</code> 规模总内存约 <code>48 MB</code>，远低于常见 <code>128~256 MB</code> 限制。"),
])

CHECK = [
    "能说清「断环成链」与「首尾分类两次 DP」各自适用的场景与边界。",
    "能独立手写有向功能图（沿 fa 跳）与无向基环树（并查集截环边）两种找环断边模板。",
    "能解释为何基环树最大独立集只需取 max(dp[u][0], dp[v][0])，以及基环树直径如何结合拓扑剥子树与单调队列在 O(n) 求解。",
]

CH1 = CH(
    "城市环路", "P1453", "提高+", "https://www.luogu.com.cn/problem/P1453",
    [P("给定一棵 <code>n</code>（<code>n &le; 10⁵</code>）个点、<code>n</code> 条边的<b>无向</b>基环树，节点编号为 <b><code>0 ~ n-1</code></b>，每个点有人流量 <code>p[i]</code>。相邻两点不能同时建站，最终收益为选中点权之和乘以实数系数 <code>k</code>，输出最大收益（保留 1 位小数）。")],
    sample="输入：\n4\n1 2 3 4\n0 1\n1 2\n2 3\n3 0\n0.5\n\n输出：\n3.0",
    hint=["本题是无向图且明确是一棵连通基环树，用并查集边读入边合并：当某条边的两端已经连通时，它就是那条多余的环边 (U, V)，直接不把它加进邻接表即可！",
          "注意节点编号从 0 开始，最终结果乘以 k 并保留 1 位小数。"],
    idea=["用并查集维护连通性：读入 n 条无向边，若 find(u) == find(v)，记录 U = u, V = v 且不将该边加入树中；否则合并并加无向边。",
          "此时邻接表里恰好是一棵包含 n 个点、n-1 条边的普通无向树。",
          "分别以 U 为根、以 V 为根各做一次树形 DP（传入父节点避免走回头路），取 max(dp0[U], dp0[V]) * k，时间 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int n, dsu[MAXN];
long long p[MAXN], dp0[MAXN], dp1[MAXN];
vector<int> g[MAXN];

int find_set(int x) {
    while (dsu[x] != x) x = dsu[x] = dsu[dsu[x]];
    return x;
}

void dfs(int u, int fa) {
    dp0[u] = 0;
    dp1[u] = p[u];
    for (int v : g[u]) {
        if (v == fa) continue;
        dfs(v, u);
        dp0[u] += max(dp0[v], dp1[v]);
        dp1[u] += dp0[v];
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 0; i < n; ++i) {
        cin >> p[i];
        dsu[i] = i;
    }
    int U = -1, V = -1;
    for (int i = 0; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        int ru = find_set(u), rv = find_set(v);
        if (ru == rv) {
            U = u;
            V = v;
        } else {
            dsu[ru] = rv;
            g[u].push_back(v);
            g[v].push_back(u);
        }
    }
    double k;
    cin >> k;
    dfs(U, -1);
    long long ans = dp0[U];
    dfs(V, -1);
    ans = max(ans, dp0[V]);
    cout << fixed << setprecision(1) << ans * k << "\n";
    return 0;
}''',
    explain=[("if (ru == rv) { U = u; V = v; }", "并查集在建图阶段直接截获那条成环边，不把它放进邻接表，省去后续删边与判重边。"),
             ("dfs(U, -1); ... dfs(V, -1);", "分别强制不选 U 与强制不选 V，最终取两者 dp0 的较大值乘 k。")],
    pitfalls=["节点编号是 0 到 n-1，数组与并查集初始化必须从 0 开始。",
              "若数据存在两点间重边，并查集法只拦截其中一条，另一条仍在树里，天然正确。"],
)

CH2 = CH(
    "[IOI2008] Island", "P4381", "省选-", "https://www.luogu.com.cn/problem/P4381",
    [P("给定含 <code>n</code>（<code>n &le; 10⁶</code>）个点的无向基环树森林，第 <code>i</code> 行给出 <code>v, w</code> 表示点 <code>i</code> 与 <code>v</code> 间有一条权值为 <code>w</code> 的桥。要求对每个连通块求出该基环树的<b>最长简单路径（直径）</b>，输出所有连通块直径之和。")],
    sample="输入：\n7\n3 8\n7 2\n4 2\n1 4\n1 9\n3 4\n2 3\n\n输出：\n24",
    hint=["先用拓扑排序（队列剥离所有度为 1 的节点）把所有外向子树一层层剥掉，顺便维护每个节点向下的最长链 d[u] 以及子树内直径 diam。",
          "剥完后，剩下的度 &ge; 2 的节点恰好组成所有环！对每个环按顺序拆成长度为 2k 的链并做前缀和 S，用单调队列在 O(k) 内求 max(d[i] + d[j] + S[i] - S[j])（1 &le; i - j &lt; k）。"],
    idea=["基环树的直径只有两种来源：① 完全落在某个环点的外向子树内；② 经过环上一段路径，两端各接一棵外向子树的最长链。",
          "建无向边并统计度数 deg[u]。拓扑排序剥离 deg[u] == 1 的点时，用 d[v] + d[u] + w 更新所在连通块的局部直径，并用 d[u] + w 更新 d[v]；由于剥离阶段尚不知道每个子树属于哪个环，先记录每个节点 u 处的子树内最佳直径 sub_diam[u] 并向父节点合并。",
          "拓扑结束后剩余 deg[u] >= 2 的点全部在环上。每次沿环走一圈（注意处理二元环需按边编号防回头），得到环长 k、环点最长链 d[0..k-1] 和边权 ew[0..k-1]；二倍展开前缀和 S，单调队列维护窗口长度 &lt; k 内 d[j] - S[j] 的最大值，与环上各点 sub_diam 取 max 即得本连通块直径，总时间 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int n, deg[MAXN];
int head[MAXN], to_e[MAXN * 2], nxt[MAXN * 2], ecnt = 1;
long long val_e[MAXN * 2], d[MAXN], sub_diam[MAXN];
bool in_cyc[MAXN], vis_cyc[MAXN];

inline void add_edge(int u, int v, long long w) {
    to_e[++ecnt] = v;
    val_e[ecnt] = w;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) {
        int v;
        long long w;
        cin >> v >> w;
        add_edge(i, v, w);
        add_edge(v, i, w);
        deg[i]++;
        deg[v]++;
    }

    // 1. 拓扑排序剥离所有外向子树，同时汇总 d[u] 与子树内直径 sub_diam[u]
    vector<int> q;
    q.reserve(n);
    for (int i = 1; i <= n; ++i) {
        in_cyc[i] = true;
        if (deg[i] == 1) q.push_back(i);
    }
    for (size_t qi = 0; qi < q.size(); ++qi) {
        int u = q[qi];
        in_cyc[u] = false;
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to_e[e];
            if (!in_cyc[v]) continue;
            long long w = val_e[e];
            sub_diam[v] = max({sub_diam[v], sub_diam[u], d[v] + d[u] + w});
            d[v] = max(d[v], d[u] + w);
            if (--deg[v] == 1) q.push_back(v);
        }
    }

    // 2. 枚举每个环：提取环序列 + 二倍展开 + 单调队列求跨环最长路径
    long long total_ans = 0;
    vector<long long> cd, cw, S;
    vector<int> dq;
    for (int i = 1; i <= n; ++i) {
        if (!in_cyc[i] || vis_cyc[i]) continue;
        cd.clear();
        cw.clear();
        long long comp_best = 0;
        int cur = i, pre_edge = 0;
        while (!vis_cyc[cur]) {
            vis_cyc[cur] = true;
            cd.push_back(d[cur]);
            comp_best = max(comp_best, sub_diam[cur]);
            int next_node = -1, next_edge = 0;
            long long next_w = 0;
            for (int e = head[cur]; e; e = nxt[e]) {
                int v = to_e[e];
                if (!in_cyc[v]) continue;
                if ((e ^ 1) == pre_edge) continue; // 用反边编号防回头，兼容二元环
                next_node = v;
                next_edge = e;
                next_w = val_e[e];
                break;
            }
            cw.push_back(next_w);
            cur = next_node;
            pre_edge = next_edge;
        }
        int k = (int)cd.size();
        S.assign(2 * k, 0);
        for (int j = 1; j < 2 * k; ++j) {
            S[j] = S[j - 1] + cw[(j - 1) % k];
        }
        dq.clear();
        int hd = 0;
        for (int j = 0; j < 2 * k; ++j) {
            while (hd < (int)dq.size() && j - dq[hd] >= k) ++hd;
            if (hd < (int)dq.size()) {
                int p = dq[hd];
                comp_best = max(comp_best, cd[j % k] + S[j] + cd[p % k] - S[p]);
            }
            long long key = cd[j % k] - S[j];
            while ((int)dq.size() > hd && cd[dq.back() % k] - S[dq.back()] <= key) {
                dq.pop_back();
            }
            dq.push_back(j);
        }
        total_ans += comp_best;
    }
    cout << total_ans << "\n";
    return 0;
}''',
    explain=[("sub_diam[v] = max({sub_diam[v], sub_diam[u], d[v] + d[u] + w});", "剥离非环点时同步维护每棵外向子树内部的直径与最深链，确保最后所有子树直径都汇总到对应环点。"),
             ("if ((e ^ 1) == pre_edge) continue;", "邻接表边号从 2 开始成对存储，用 e ^ 1 屏蔽刚走来的反边，避免在二元环（两条重边）上原地折返。"),
             ("cd[j % k] + S[j] + cd[p % k] - S[p]", "二倍展开后把环上路径拆为 j - p < k 的线性区间，单调队列维护队头最大的 cd[p] - S[p]。")],
    pitfalls=["二元环时两个环点间有两条平行边，若按 v == pre_node 判回头会找不到下一条边，必须按边编号 (e ^ 1) == pre_edge 过滤。",
              "单调队列窗口条件是 j - dq[hd] >= k 时出队（最多走 k - 1 条环边，不能绕回自己）。",
              "边权总和可达 10⁶ × 10⁸ = 10¹⁴，所有距离与答案必须用 long long。"],
)

LESSONS = [LESSON(
    124, "基环树 DP 与环形 DP 进阶",
    "掌握环形 DP 的二倍展开与首尾分类两次 DP，以及基环树（森林）找环断边与拓扑剥环单调队列两大核心模型。",
    75, ["基环树", "环形 DP", "断环成链"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 树形 DP / 基环树", "《算法竞赛进阶指南》0x54~0x55 树形与环形 DP"],
)]
