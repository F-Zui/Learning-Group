# -*- coding: utf-8 -*-
"""第 123 节 · 树形 DP 进阶：换根 DP 与树上背包"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "基础树形 DP 固定以 1 号节点为根，只需一次自底向上 DFS 就能算出答案；但在实战中常遇到两类升级需求："
    "一类要求对树上<b>每一个节点都求出以它为根时的全局统计量</b>（<b>换根 DP / 二次扫描</b>），另一类要求在树上选出恰好 <code>k</code> 个节点或在容量限制下做子树合并（<b>树上背包</b>）。"
    "本节分别攻克这两大核心模型，并给出树上背包从 <code>O(n³)</code> 压到严格 <code>O(n²)</code> 的上下界优化证明。"
))
SEC.append(Q(
    "换根 DP 用「第一次 DFS 算子树、第二次 DFS 沿父子边 O(1) 推全局」把 O(n²) 降成 O(n)；树上背包用「实时子树大小卡死上下界」保证任意两点只在 LCA 配对一次，把 O(n³) 降成严格 O(n²)。"
))

# ================================================================ 主题 1：换根 DP
SEC.append(INTRO(
    "换根 DP（二次扫描法）：沿父子边 O(1) 递推全树每个根的答案",
    what=[P(
        "<b>换根 DP（Rerooting DP）</b>用于解决「不定根树形统计」：题目要求对所有 <code>u ∈ [1, n]</code> 求出以 <code>u</code> 为根时的某种全局指标（如深度之和、距离之和、最大路径长、子树方案数等）。"
        "核心做法是两次扫描：<b>第一遍 DFS（自底向上）</b>任选 1 为根算出各子树大小与子树内部贡献 <code>sub[u]</code>，并顺带得出 <code>ans[1]</code>；"
        "<b>第二遍 DFS（自顶向下）</b>当根从父亲 <code>u</code> 挪到相邻儿子 <code>v</code> 时，只计算整棵树被这条边 <code>(u, v)</code> 切分成的两侧变化量，<code>O(1)</code> 由 <code>ans[u]</code> 推出 <code>ans[v]</code>。"
    )],
    can=[L([
        "<b>线性求全树各根答案</b>：把枚举每个点重跑树形 DP 的 <code>O(n²)</code> 直接压成 <code>O(n)</code>；",
        "<b>支持可减与不可减信息</b>：加和类信息（深度和、距离和）可直接做差；最值或模乘类不可减信息（如树上每个点出发的最长路、乘积计数）只需额外维护「最大值 + 次大值」或「儿子前后缀积」同样做到 <code>O(n)</code>。"
    ])],
    frame=[
        C(r'''// 换根 DP（二次扫描）最小骨架
void dfs1(int u, int fa) {            // 第一遍：自底向上统计子树信息
    sz[u] = 1;
    for (int v : g[u]) if (v != fa) {
        dep[v] = dep[u] + 1;
        dfs1(v, u);
        sz[u] += sz[v];
    }
}
void dfs2(int u, int fa) {            // 第二遍：自顶向下沿边 (u -> v) 换根
    for (int v : g[u]) if (v != fa) {
        ans[v] = ans[u] - sz[v] + (n - sz[v]); // 仅依赖已算出的父节点 ans[u]
        dfs2(v, u);
    }
}''', "二次扫描换根基本框架"),
        DIAG("mtree", cap="父子换根 u=1 → v=2 时两侧节点深度变化示意（n = 5, sz[2] = 3）",
             root={
                 "t": "u=1 (外部 2 点: 深度 +1)",
                 "kids": [
                     {"t": "v=2 (子树 3 点: 深度 -1)", "e": "换根边", "kids": [
                         {"t": "4 (深-1)"},
                         {"t": "5 (深-1)"},
                     ]},
                     {"t": "3 (外部: 深+1)"},
                 ]
             },
             note="根从 1 移到 2：2 的子树内 3 个点全靠近 1 步（-3），其余 2 个点全远离 1 步（+2），净变化 Δ = +2 - 3 = -1。")
    ],
    cover="覆盖：换根定义 / 二次扫描骨架 / 贡献图解",
    think=[
        ("如果换根 DP 要统计的是「以每个点 u 为根时，树上离 u 最远节点的距离」（最大值而非总和），还能用 ans[u] 减掉 v 的贡献来推 ans[v] 吗？",
         "结论：不能直接做减法，但仍可在 O(n) 内换根——改为在第一次 DFS 记录每个节点向下的最长链与次长链（且记录最长链来自哪个儿子）。理由：max 运算没有逆元，无法从全局最大值里减去某棵子树；若儿子 v 恰好在 u 的向下最长链上，则 u 传给 v 的外部路径只能改用次长链（或 u 的向上链）加边权，否则直接用最长链加边权。常见错路：只存一个最大深度导致换根到重儿子时自己用到自己。"),
    ],
))

SEC.append(DERIVE(
    "深度之和换根公式推导：一条边切出两个连通块",
    [P(
        "问题：给定 <code>n ≤ 10⁶</code> 个节点的无权无根树，选一个根 <code>r</code> 使所有节点到 <code>r</code> 的深度之和最大。若对每个点跑一遍 BFS 需 <code>O(n²)</code> 必超时，如何由 <code>ans[u]</code> 一步算出相邻点 <code>ans[v]</code>？"
    )],
    [("① 切分全树为「v 子树内」与「v 子树外」",
      [P(
          "以 1 为根定好父子方向，设 <code>sz[v]</code> 为 <code>v</code> 的子树节点数。当树根沿树边从父节点 <code>u</code> 移动到儿子 <code>v</code> 时："
          "所有原本在 <code>v</code> 子树内的 <code>sz[v]</code> 个节点，到新根的距离全部减少 1；"
          "其余 <code>n - sz[v]</code> 个位于子树外的节点，到新根的路径都必须多经过一条 <code>(u, v)</code> 边，距离全部增加 1。"
      )],
      [P(
          "验证：套用上图 <code>n = 5</code>（边 1-2, 1-3, 2-4, 2-5）：以 1 为根时各点深度 <code>0,1,1,2,2</code>，<code>ans[1] = 6</code>。"
          "移到 <code>v = 2</code>（<code>sz[2] = 3</code>），套公式 <code>ans[2] = 6 - 3 + (5 - 3) = 5</code>；手算以 2 为根深度 <code>1,0,2,1,1</code> 之和恰好为 <code>5</code>。"
      )]),
     ("② 推广到带边权与带点权",
      [P(
          "若边 <code>(u, v)</code> 有边权 <code>w</code>、每个点 <code>i</code> 有点权 <code>c<sub>i</sub></code>（总点权 <code>C = ∑ c<sub>i</sub></code>，子树点权和 <code>subC[v]</code>），"
          "则换根一步公式直接推广为：<code>ans[v] = ans[u] + (C - 2 · subC[v]) · w</code>。"
      )],
      [P(
          "验证：令所有 <code>c<sub>i</sub> = 1, w = 1</code>，上式瞬间退化为无权情形 <code>ans[v] = ans[u] + n - 2 · sz[v]</code>；整个过程只需两次 <code>O(n)</code> 扫描。"
      )])],
    [P(
        "结论：任何加性树上距离和问题都满足「跨过边 <code>(u, v)</code> 时子树内减、子树外加」，只需两遍线性遍历即可算出全部 <code>n</code> 个根的精确值。"
    )],
    cover="覆盖：换根增量公式 / 带权推广",
))

SEC.append(WALK(
    "换根 DP 落地：最大深度和的树根（STA-Station）",
    [P(
        '例题 · [POI 2008] STA-Station · '
        '<a href="https://www.luogu.com.cn/problem/P3478" target="_blank" rel="noopener">洛谷 P3478</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '给定一棵 <code>n ≤ 10⁶</code> 个节点的无权无根树，选定一个节点作为根，使所有节点深度之和最大（多解任输出其一）。'
    )],
    [("① 迭代双序遍历（防 n = 10⁶ 链状树爆栈）与换根转移",
      [C(r'''// 按 BFS/栈生成拓扑序 order[0..n-1]，完全避免 10^6 深度递归爆栈
for (int i = n - 1; i >= 0; --i) {    // 逆序 = 自底向上（替代 dfs1）
    int u = order[i];
    sz[u] = 1;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (v == fa[u]) continue;
        sz[u] += sz[v];
    }
}
for (int i = 0; i < n; ++i) {         // 正序 = 自顶向下（替代 dfs2）
    int u = order[i];
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (v == fa[u]) continue;
        ans[v] = ans[u] + n - 2LL * sz[v];
    }
}''', "防爆栈迭代二次扫描"),
       DIAG("flow", cap="洛谷 P3478 二次扫描换根 DP 完整执行流程", items=[
           "链式前向星存树，从 1 号点 BFS 生成访问序列 order 与 dep/fa",
           {"c": "ans[1] = sum(dep[1..n]);", "t": "汇总 1 号根的深度和"},
           {"c": "逆序扫 order: sz[fa[u]] += sz[u];", "t": "第一遍：自底向上累加子树大小"},
           {"c": "正序扫 order: ans[v] = ans[u] + n - 2LL * sz[v];", "t": "第二遍：自顶向下沿边换根递推"},
           "遍历 1..n 找出 ans[u] 最大的节点编号输出",
       ])],
      [P(
          "当 <code>n = 10⁶</code> 且树退化成一条链时，普通递归 DFS 在默认栈空间下极易 RE；用 BFS 序列 <code>order</code> 正反各扫一遍，逻辑与两次 DFS 完全等价且零爆栈风险、缓存极友好。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;
using ll = long long;

const int MAXN = 1000005;
int head[MAXN], to[MAXN * 2], nxt[MAXN * 2], ecnt = 0;
int fa[MAXN], dep[MAXN], sz[MAXN], order[MAXN];
ll ans[MAXN];

inline void addEdge(int u, int v) {
    to[++ecnt] = v; nxt[ecnt] = head[u]; head[u] = ecnt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        addEdge(u, v);
        addEdge(v, u);
    }

    int hh = 0, tt = 0;
    order[tt++] = 1;
    fa[1] = 0; dep[1] = 0;
    while (hh < tt) {
        int u = order[hh++];
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (v == fa[u]) continue;
            fa[v] = u;
            dep[v] = dep[u] + 1;
            order[tt++] = v;
        }
    }

    ll sum1 = 0;
    for (int i = 1; i <= n; ++i) sum1 += dep[i];
    ans[1] = sum1;

    for (int i = n - 1; i >= 0; --i) {
        int u = order[i];
        sz[u] = 1;
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (v != fa[u]) sz[u] += sz[v];
        }
    }
    for (int i = 0; i < n; ++i) {
        int u = order[i];
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (v != fa[u]) ans[v] = ans[u] + n - 2LL * sz[v];
        }
    }

    int bestNode = 1;
    for (int i = 2; i <= n; ++i)
        if (ans[i] > ans[bestNode]) bestNode = i;
    cout << bestNode << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度严格 <code>O(n)</code>，空间约 36MB；<code>n = 10⁶</code> 链状树的深度和最高达 <code>5 × 10¹¹</code>，必须使用 <code>long long</code>（且 <code>2LL * sz[v]</code> 避免 32 位溢出错乱）。"
      )])],
    [P(
        "竞赛用法：<code>n ≥ 3 × 10⁵</code> 的树形 DP 强烈推荐「链式前向星 + BFS 序正反扫描」取代递归 DFS；换根公式中所有与点数相关的乘法务必带 <code>LL</code> 后缀。"
    )],
    cover="覆盖：洛谷 P3478 / 百万级换根 DP 落地",
    tags=["模型：换根 DP", "O(n)", "坑：10^6 爆栈与 long long"],
    think=[
        ("在 P3478 中，如果答案有多个节点并列最大，且某题改成要求输出「编号最小的最优根」，比较符号应该怎么写？",
         "结论：保持 ans[i] > ans[bestNode]（严格大于）且从 i = 2 递增遍历到 n，就能保证并列最大时保留编号最小的根。理由：只有严格更优时才替换 bestNode，相等时自动保留更早出现的小编号；若误写成 >= 则会覆盖成编号最大的最优根。常见错路：倒序遍历或写 >= 却没注意多解输出要求。"),
    ],
))

# ================================================================ 主题 2：树上背包
SEC.append(INTRO(
    "树上背包（Tree Knapsack）：子树合并的分组背包与 O(n²) 上下界优化",
    what=[P(
        "<b>树上背包</b>是指在有根树上以 <code>dp[u][j]</code> 表示「在以 <code>u</code> 为根的子树中，分配容量 / 选出 <code>j</code> 个目标节点时的最优值」。"
        "把 <code>u</code> 的每个儿子 <code>v</code> 视作分组背包中的一组（组内第 <code>k</code> 件方案表示在子树 <code>v</code> 里分配容量 <code>k</code>），逐个把儿子合并进 <code>dp[u]</code>。"
    )],
    can=[L([
        "<b>树上选 k 点 / 树形依赖背包</b>：彻底解决任意树形依赖（附件可嵌套附件）的选点与收益最大化问题；",
        "<b>上下界优化实现 O(n²) / O(nM)</b>：若每次合并都盲目枚举到全局上限 <code>M</code>，总复杂度高达 <code>O(nM²)</code>；用当前已合并子树大小 <code>sz[u]</code> 和儿子大小 <code>sz[v]</code> 卡紧上下界后，总复杂度骤降为严格 <code>O(n²)</code>（带上限 <code>M</code> 时为 <code>O(nM)</code>）。"
    ])],
    frame=[
        C(r'''// 树上背包 O(n^2) / O(nM) 上下界优化标准骨架
void dfs(int u, int fa) {
    sz[u] = init_u(u);                       // 初始仅包含 u 自身（如 1 或叶节点 1/非叶 0）
    for (auto [v, w] : g[u]) if (v != fa) {
        dfs(v, u);
        int limU = min(sz[u], M);
        int limV = min(sz[v], M);
        // 倒序枚举 u 已合并容量 j，内层枚举分配给儿子 v 的容量 k
        for (int j = limU; j >= 0; --j) {
            for (int k = 1; k <= limV && j + k <= M; ++k) {
                dp[u][j + k] = max(dp[u][j + k], dp[u][j] + dp[v][k] - w);
            }
        }
        sz[u] += sz[v];                      // 关键：合并完一个儿子再更新 sz[u]！
    }
}''', "树上背包上下界优化基本框架"),
        DIAG("compare", cap="树上背包：朴素固定上限 O(n³) vs 实时子树大小卡界 O(n²)",
             left=("朴素固定上限写法", [
                 "每次合并都写 j = M..0, k = 1..M",
                 "即便子树只有 2 个点也空转 M² 次",
                 "n = 3000 时操作达 2.7×10¹⁰ 直接 TLE",
                 "且容易在未初始化非法态上转移出错",
             ]),
             right=("实时 sz 卡上下界写法", [
                 "j 仅枚举 [0, min(sz[u], M)]，k 仅 [1, min(sz[v], M-j)]",
                 "合并完儿子 v 后才执行 sz[u] += sz[v]",
                 "任意两点仅在 LCA 处被配对统计 1 次",
                 "总操作严格 ≤ n²/2（n=3000 仅 4.5×10⁶）",
             ]))
    ],
    cover="覆盖：树上背包定义 / 卡界骨架 / 复杂度对比",
    think=[
        ("如果在树上背包合并儿子 v 之前就把 sz[u] += sz[v] 提前加上了，会对时间复杂度和正确性产生什么影响？",
         "结论：既可能把复杂度退化回 O(n^3)，又会读到非法状态或重复合并导致 WA。理由：提前加上 sz[v] 后，j 的上界变成了合并后的新大小，一方面原本只需 sz[u]*sz[v] 的循环膨胀成 (sz[u]+sz[v])*sz[v]，遇菊花图直接退化为 O(n^3)；另一方面若用 j 从大到小枚举且 k 允许取 0 或非法初值，极易把本轮刚合并的值再次参与转移。常见错路：先一口气算完所有儿子的 sz[u] 总和，再回来做背包循环。"),
    ],
))

SEC.append(DERIVE(
    "为什么实时卡上下界就能把树上背包压到严格 O(n²)",
    [P(
        "问题：树上背包外表是「DFS 枚举节点 + 枚举儿子 + 两层容量 <code>j, k</code>」，看起来有足足四层循环，为什么只要卡住 <code>j ≤ sz[u], k ≤ sz[v]</code> 并在合并后更新 <code>sz[u]</code>，总操作次数绝不会超过 <code>O(n²)</code>？"
    )],
    [("① 组合计数视角：把内层一次运算对应到一对树上节点",
      [P(
          "当在节点 <code>u</code> 处把儿子 <code>v</code> 合并进「<code>u</code> 之前已合并的子树集合 <code>S<sub>prev</sub></code>」时，"
          "内层两重循环 <code>(j, k)</code> 的执行次数至多为 <code>|S<sub>prev</sub>| · |Sub(v)|</code>。"
          "这恰好等于「从 <code>S<sub>prev</sub></code> 中任取一点 <code>x</code>，从 <code>Sub(v)</code> 中任取一点 <code>y</code>」的无序点对 <code>(x, y)</code> 个数！"
      )],
      [P(
          "验证：这些点对 <code>(x, y)</code> 满足一个唯一性质——它们的最近公共祖先恰好是当前节点 <code>u</code>，即 <code>LCA(x, y) = u</code>。"
      )]),
     ("② 全局求和与带容量上限 M 的 O(nM) 推广",
      [P(
          "整棵树共有 <code>n(n - 1) / 2</code> 个无序点对，每一对点有且仅有一个 LCA，因此它在全树所有合并过程中<b>至多被计数一次</b>！"
          "故整棵树内层循环总执行次数严格不超过 <code>n(n - 1) / 2 = O(n²)</code>。"
          "若进一步限制容量 <code>j ≤ M, k ≤ M</code>，把合并分为「两个大小都 ≥ M（至多发生 <code>n/M</code> 次，每次 <code>M²</code>）」「一大一小（小树每个点至多配对 M 次）」「两个都 &lt; M（合并后每个点所在小树长大，总配对 <code>O(nM)</code>）」，总复杂度严格为 <code>O(nM)</code>。"
      )],
      [P(
          "验证：对于 <code>n = 3000</code> 的任意形态树（哪怕是满二叉树、长链或星形菊花图），总内层转移数稳稳小于 <code>4.5 × 10⁶</code>，C++ 耗时不足 20ms。"
      )])],
    [P(
        "结论：点对只在唯一 LCA 被配对一次——正是这一定理让树上背包从看似 <code>O(n³)</code> 坍缩到严格 <code>O(n²)</code>（容量限 <code>M</code> 时严格 <code>O(nM)</code>）。"
    )],
    cover="覆盖：LCA 点对计数证明 / O(nM) 严格界",
))

SEC.append(WALK(
    "树上背包落地：有线电视网（反转值域与状态）",
    [P(
        '例题 · 有线电视网 · '
        '<a href="https://www.luogu.com.cn/problem/P1273" target="_blank" rel="noopener">洛谷 P1273</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '一棵 <code>n ≤ 3000</code> 个节点的有根树（根为 1），编号 <code>n - m + 1 .. n</code> 的 <code>m</code> 个叶节点为用户（愿付费 <code>w<sub>i</sub></code>），每条边有传输花费 <code>c</code>。'
        '在不亏本（总收益 − 总边权 ≥ 0）的前提下，求最多能服务多少名用户。'
    )],
    [("① 反转状态定义与上下界树上背包合并",
      [C(r'''// dp[u][j]: 在子树 u 中服务恰好 j 名用户的最大净收益（初值 -INF，dp[u][0] = 0）
int dfs(int u) {
    dp[u][0] = 0;
    if (u > n - m) {                  // 叶节点：用户，服务 1 人净收益 w[u]
        dp[u][1] = w[u];
        return 1;
    }
    int sz = 0;                       // sz 记录当前已合并子树中的用户总数
    for (auto [v, cost] : g[u]) {
        int sv = dfs(v);
        for (int j = sz; j >= 0; --j) {
            for (int k = 1; k <= sv; ++k) {
                dp[u][j + k] = max(dp[u][j + k], dp[u][j] + dp[v][k] - cost);
            }
        }
        sz += sv;
    }
    return sz;
}''', "树上背包核心转移")],
      [P(
          "因为「最多用户数」小（<code>m ≤ 3000</code>）而金额范围大，把用户数作为第二维状态、最大净收益作为 DP 值；"
          "只有当 <code>k ≥ 1</code>（儿子子树至少选 1 名用户）时才需要开通边 <code>(u, v)</code> 并扣除 <code>cost</code>，<code>k = 0</code> 保持原状无需扣费。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 3005;
const int NEG_INF = -1e9;
int n, m, w[MAXN], dp[MAXN][MAXN];
vector<pair<int, int>> g[MAXN];

int dfs(int u) {
    dp[u][0] = 0;
    if (u > n - m) {
        dp[u][1] = w[u];
        return 1;
    }
    int sz = 0;
    for (auto [v, cost] : g[u]) {
        int sv = dfs(v);
        for (int j = sz; j >= 0; --j) {
            if (dp[u][j] <= NEG_INF / 2) continue;
            for (int k = 1; k <= sv; ++k) {
                if (dp[v][k] <= NEG_INF / 2) continue;
                dp[u][j + k] = max(dp[u][j + k], dp[u][j] + dp[v][k] - cost);
            }
        }
        sz += sv;
    }
    return sz;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i <= n - m; ++i) {
        int cnt;
        cin >> cnt;
        while (cnt--) {
            int v, c;
            cin >> v >> c;
            g[i].push_back({v, c});
        }
    }
    for (int i = n - m + 1; i <= n; ++i) cin >> w[i];

    for (int i = 1; i <= n; ++i)
        for (int j = 0; j <= m; ++j)
            dp[i][j] = NEG_INF;

    dfs(1);
    for (int j = m; j >= 0; --j) {
        if (dp[1][j] >= 0) {
            cout << j << '\n';
            return 0;
        }
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度严格 <code>O(m²)</code>（至多约 <code>4.5 × 10⁶</code> 次转移），空间 <code>O(nm)</code>（约 36MB）；最后从 <code>m</code> 倒序找到第一个满足 <code>dp[1][j] ≥ 0</code> 的 <code>j</code> 即为最大可服务用户数。"
      )])],
    [P(
        "竞赛用法：看到「在代价/收益限制下树上最多选多少个点」，立刻考虑把点数放进第二维、收益放进 DP 值；注意非法状态必须初始化为 <code>-INF</code>（切勿用 0，因为净收益可以为负数！）且 <code>k = 0</code> 不扣边权。"
    )],
    cover="覆盖：洛谷 P1273 / 树上背包落地",
    tags=["模型：树上背包 O(n²)", "O(m²)", "坑：初值 -INF 与 sz 更新时机"],
    think=[
        ("在 P1273 中，如果某棵子树的某条边权极大导致选该子树净收益暂时为负数，为什么仍不能在 dfs 过程中把 dp[u][j] < 0 的状态提前剪掉？",
         "结论：局部亏损的分支可能被另一棵高利润兄弟子树补贴回来，提前剪掉负值状态会漏掉全局最优解。理由：题目只要求在整棵树的根节点 1 处最终总净收益 dp[1][j] >= 0，中间节点允许出现负收益；例如某叶节点愿付 2、边费 5（净 -3），但另一分支净赚 +10，两者合并总收益 +7 >= 0 仍可多服务这名用户。常见错路：误以为每棵子树内部都必须不亏本，加了 dp[u][j] >= 0 的中途过滤导致 WA。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（n = 10⁶ 换根直接递归爆栈）：</b>洛谷等评测机栈空间受限时，链状树上百万深度递归直接 RE；大 <code>n</code> 树形 DP 务必用 BFS 序正反迭代替代双 DFS。",
    "<b>错 2（换根公式忘记开 long long）：</b><code>n = 10⁶</code> 时深度之和高达 <code>5 × 10¹¹</code>，带边权时更可达 <code>10¹⁶</code>，不仅 <code>ans[]</code> 要开 <code>long long</code>，公式里的 <code>2LL * sz[v]</code> 也切勿写成 <code>int</code> 乘积。",
    "<b>错 3（树上背包提前把 sz[u] 加上 sz[v]）：</b>合并前更新 <code>sz[u]</code> 会破坏 <code>O(n²)</code> 复杂度保证，在菊花图上直接退化为 <code>O(n³)</code> TLE。",
    "<b>错 4（树上背包 k = 0 与倒序覆盖冲突）：</b>当 <code>k = 0</code> 也要贡献非零边权（如挑战 2 树上染色：子树全白时边仍有白白点对贡献！）时，倒序覆盖 <code>dp[u][j + 0]</code> 必须严格放在 <code>k</code> 的最后更新，或直接写入临时数组 <code>tmp[]</code> 再拷回 <code>dp[u]</code>，彻底杜绝自覆盖。",
]))

SEC.append(REPRO(
    "关掉页面默写 P3478 的迭代二次扫描换根代码，并在 n = 1000 的随机树上与 O(n²) 暴力枚举每个根求深度和的结果逐点对拍。",
    "把 P1273 中的 sz += sv 移到内层循环前、或把 NEG_INF 改成 0，分别构造一棵小树验证为什么会出错或超时。",
))

M = MATH("数学补给：树上背包 O(nM) 精确分析与内存估算", [
    P(
        "<b>1. O(nM) 严格界三类合并：</b>设背包容量上限为 <code>M</code>，将所有节点分为「大子树（<code>sz ≥ M</code>）」与「小子树（<code>sz &lt; M</code>）」。"
        "① 大+大合并：每合并一次就减少一个独立的大子树，全树大子树叶块至多 <code>n / M</code> 个，故至多发生 <code>n / M</code> 次，单次 <code>O(M²)</code>，合计 <code>O(nM)</code>；"
        "② 大+小合并：小子树每个点最多随小子树并入大子树一次，每次与大子树配对 <code>M</code> 次，合计 <code>O(nM)</code>；"
        "③ 小+小合并：每个点在变为大子树前，所在子树大小总不超过 <code>M</code>，其在 LCA 处与其他点配对次数之和不超过 <code>M</code>，合计 <code>O(nM)</code>。"
    ),
    P(
        "<b>2. 二维数组空间估算：</b><code>n = 3000</code> 时，<code>int dp[3005][3005]</code> 占约 <code>36MB</code>，<code>long long dp[2005][2005]</code> 占约 <code>32MB</code>，均稳妥落在常见 128MB/256MB 内存限制内。"
    ),
])

CHECK = [
    "能不看页面写出换根 DP 的二次扫描框架（含百万节点防爆栈的迭代序写法）以及带权换根增量公式。",
    "能用 LCA 点对计数向别人讲清树上背包为什么卡住实时 sz 上下界就是严格 O(n²)。",
    "能区分何时必须把 k = 0 写入临时数组（如边权对 0 个黑点也有贡献），避免倒序自覆盖 bug。",
]

CH1 = CH(
    "[USACO10MAR] Great Cow Gathering G", "P2986", "提高+/省选-", "https://www.luogu.com.cn/problem/P2986",
    [P(
        "给定一棵 <code>n ≤ 10⁵</code> 个节点的带点权、带边权树：第 <code>i</code> 个牧场有 <code>c<sub>i</sub></code> 头奶牛，每条无向道路长 <code>l</code>。"
        "选定一个牧场作为集会地点，使所有奶牛走到该牧场的总路程最小，输出最小总路程。"
    )],
    sample="输入：\n5\n1\n1\n0\n0\n2\n1 3 1\n2 3 2\n3 4 3\n4 5 3\n\n输出：\n15",
    hint=[
        "这是带点权、带边权的换根 DP，把 P3478 中的子树节点数 sz[v] 换成「子树内奶牛总数 subC[v]」即可。",
        "当集会点沿长度为 w 的边从 u 移到儿子 v 时，v 子树里的 subC[v] 头牛少走 w，其余 (totC - subC[v]) 头牛多走 w。",
        "所有距离和、牛数总和都要开 long long，答案极大可达 10^15 量级。",
    ],
    idea=[
        "第一遍遍历以 1 为根算出每棵子树的奶牛总数 <code>subC[u]</code> 以及所有牛走到 1 号点的初始总距离 <code>ans[1] = ∑ c<sub>i</sub> · dist(1, i)</code>。",
        "第二遍遍历沿每条边 <code>(u → v, w)</code> 换根：<code>ans[v] = ans[u] + (totC - 2 · subC[v]) · w</code>。",
        "取 <code>min<sub>1 ≤ i ≤ n</sub> ans[i]</code> 输出，总复杂度 <code>O(n)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<ll> c(n + 1), subC(n + 1), dist1(n + 1), ans(n + 1);
    ll totC = 0;
    for (int i = 1; i <= n; ++i) {
        cin >> c[i];
        totC += c[i];
    }
    vector<vector<pair<int, ll>>> g(n + 1);
    for (int i = 1; i < n; ++i) {
        int u, v;
        ll w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }

    vector<int> fa(n + 1, 0), order;
    vector<ll> fw(n + 1, 0);
    order.reserve(n);
    order.push_back(1);
    for (int i = 0; i < n; ++i) {
        int u = order[i];
        for (auto [v, w] : g[u]) {
            if (v == fa[u]) continue;
            fa[v] = u;
            fw[v] = w;
            dist1[v] = dist1[u] + w;
            order.push_back(v);
        }
    }

    ll sum1 = 0;
    for (int i = 1; i <= n; ++i) sum1 += c[i] * dist1[i];
    ans[1] = sum1;

    for (int i = n - 1; i >= 0; --i) {
        int u = order[i];
        subC[u] = c[u];
        for (auto [v, w] : g[u])
            if (v != fa[u]) subC[u] += subC[v];
    }
    for (int i = 0; i < n; ++i) {
        int u = order[i];
        for (auto [v, w] : g[u])
            if (v != fa[u])
                ans[v] = ans[u] + (totC - 2 * subC[v]) * w;
    }

    ll best = ans[1];
    for (int i = 2; i <= n; ++i) best = min(best, ans[i]);
    cout << best << '\n';
    return 0;
}''',
    explain=[
        ("dist1[v] = dist1[u] + w", "BFS 建序同时累加 1 号点到每个牧场的带权距离。"),
        ("ans[v] = ans[u] + (totC - 2 * subC[v]) * w", "带权换根增量：子树外奶牛多走 w，子树内奶牛少走 w。"),
        ("全用 ll (long long)", "边权与牛数均达 10^5 级，总路程可达 10^15，必须全程 64 位整数。"),
    ],
    pitfalls=[
        "误把子树节点数当成奶牛数，忽略了每个节点的点权 c[i]。",
        "初始化 best = 1e9 太小导致被真实答案覆盖失败，应直接用 ans[1] 初始化。",
    ],
)

CH2 = CH(
    "[HAOI2015] 树上染色", "P3177", "提高+/省选-", "https://www.luogu.com.cn/problem/P3177",
    [P(
        "给定一棵 <code>n ≤ 2000</code> 个节点的带边权无根树，选择恰好 <code>k</code>（<code>0 ≤ k ≤ n</code>）个节点染成黑色，其余 <code>n - k</code> 个点染成白色。"
        "最大化「所有黑点两两之间的距离之和」加上「所有白点两两之间的距离之和」。"
    )],
    sample="输入：\n3 1\n1 2 1\n1 3 2\n\n输出：\n3",
    hint=[
        "直接算两两距离很难在子树内闭合，换成「按边拆贡献」：一条连接儿子 v 的边 (u, v) 会被多少对黑点和多少对白点经过？",
        "只要知道子树 v 内选了 t 个黑点，边 (u, v) 两侧的黑点数（t 与 k - t）和白点数（sz[v] - t 与 n - k - (sz[v] - t)）就全部确定了！",
        "用 dp[u][j] 记子树 u 选 j 个黑点时子树内所有边对全局总答案的最大贡献；注意 t = 0 时这条边也有白白点对贡献，务必用临时数组 tmp 防止原地覆盖！",
    ],
    idea=[
        "对连接儿子 <code>v</code> 的边 <code>(u, v, w)</code>，若子树 <code>v</code> 内染了 <code>t</code> 个黑点，则该边对全局总答案的精确贡献为："
        "<code>val(t) = w · [t · (k - t) + (sz[v] - t) · (n - k - (sz[v] - t))]</code>。",
        "定义 <code>dp[u][j]</code> 为在子树 <code>u</code> 中选恰好 <code>j</code> 个黑点时，子树 <code>u</code> 内部所有边（含已合并儿子的父边）能贡献的最大值。初始 <code>dp[u][0] = dp[u][1] = 0</code>（u 染白或染黑），其余 <code>-1</code>。",
        "合并儿子 <code>v</code> 时，用临时数组 <code>tmp</code> 接收 <code>j ∈ [0, min(sz[u], k)]</code> 与 <code>t ∈ [0, min(sz[v], k - j)]</code> 的转移（注意 <code>t</code> 必须从 <code>0</code> 开始！），再用实时 <code>sz[u] += sz[v]</code> 卡界，总复杂度严格 <code>O(nk)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;
using ll = long long;

const int MAXN = 2005;
int n, K, sz[MAXN];
ll dp[MAXN][MAXN], tmp[MAXN];
vector<pair<int, ll>> g[MAXN];

void dfs(int u, int fa) {
    sz[u] = 1;
    dp[u][0] = 0;
    if (K >= 1) dp[u][1] = 0;
    for (auto [v, w] : g[u]) {
        if (v == fa) continue;
        dfs(v, u);
        int limU = min(sz[u], K);
        int limV = min(sz[v], K);
        int limNew = min(sz[u] + sz[v], K);
        for (int i = 0; i <= limNew; ++i) tmp[i] = -1;

        for (int j = 0; j <= limU; ++j) {
            if (dp[u][j] < 0) continue;
            for (int t = 0; t <= limV && j + t <= K; ++t) {
                if (dp[v][t] < 0) continue;
                ll wIn = sz[v] - t;
                ll wOut = (n - K) - wIn;
                ll edgeVal = w * (1LL * t * (K - t) + wIn * wOut);
                tmp[j + t] = max(tmp[j + t], dp[u][j] + dp[v][t] + edgeVal);
            }
        }
        for (int i = 0; i <= limNew; ++i) dp[u][i] = tmp[i];
        sz[u] += sz[v];
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> K;
    for (int i = 1; i < n; ++i) {
        int u, v;
        ll w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }
    memset(dp, -1, sizeof(dp));
    dfs(1, 0);
    cout << dp[1][K] << '\n';
    return 0;
}''',
    explain=[
        ("edgeVal = w * (1LL * t * (K - t) + wIn * wOut)", "一条边被跨越的黑点对数加上白点对数，乘以边权即为该边对全局的完整贡献。"),
        ("使用临时数组 tmp[0..limNew]", "因为 t = 0 时 edgeVal 往往大于 0（白点对贡献），原地倒序若顺序稍有不慎就会自覆盖；用 tmp 最安全且几乎零额外开销。"),
        ("if (dp[u][j] < 0) continue", "用 -1 标记不可达状态，防止把非法黑点数混进 max 转移。"),
    ],
    pitfalls=[
        "沿用普通树上背包习惯把 t 从 1 开始枚举，漏掉子树 v 全染白（t = 0）时父边的白点对贡献。",
        "原地更新 dp[u][j + t] 且在 t = 0 时先改写了 dp[u][j]，随后同一 j 搭配 t > 0 又读到了改写后的新值导致重复加边权。",
    ],
)

LESSONS = [LESSON(
    123, "树形 DP 进阶：换根 DP 与树上背包",
    "掌握二次扫描换根 DP 与防爆栈迭代写法，理解 LCA 点对计数证明并熟练落地 O(n²)/O(nM) 树上背包与边贡献拆解。",
    75, ["换根 DP", "树上背包", "二次扫描"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 树形 DP / 换根 DP", "《算法竞赛进阶指南》树形 DP 章节"],
)]
