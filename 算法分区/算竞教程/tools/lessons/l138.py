# -*- coding: utf-8 -*-
"""第 138 节 · DP 优化（六）：WQS 二分（带权二分处理个数限制）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("许多最优化问题在去掉「恰好选 K 个 / 恰好分 K 段」的数量限制后，原本二维的 O(nK) DP 或受限图论问题会瞬间退化为极易求解的无限制模型。WQS 二分（带权二分 / Aliens Trick）利用最优答案关于个数 K 的凹凸性，通过二分每次选择的附加惩罚权把数量维度直接消掉。本节按「几何原理与共线边界处理 → WQS 二分嵌套斜率优化」两大主题展开。"))
SEC.append(Q("把「恰好选 K 个」放进拉格朗日惩罚项 mid 后，只需做无限制最优化并统计所选个数；还原答案时永远乘以目标 K，而不是本次切到的实际个数 cnt。"))

# ================================================================ 主题 1：WQS 二分原理与共线处理
SEC.append(INTRO(
    "WQS 二分（带权二分）：用切线斜率消掉「恰好选 K 个」的维度",
    what=[P("设 f(k) 表示「恰好选 k 个元素（或恰好分 k 段）」时的最优值。若点集 (k, f(k)) 构成凸壳（求最小为下凸，斜率 f(k+1) - f(k) 单调不减；求最大为上凸，斜率单调不增），则给每次选择附加一个统一的惩罚权 <code>mid</code>，去求解<b>无个数限制</b>的新问题 g(mid) = min<sub>x</sub>(f(x) + mid · x)（或求最大时 g(mid) = max<sub>x</sub>(f(x) - mid · x)），同时顺带记录取到最优时的选择个数 cnt。通过二分斜率 mid，使切点落到目标 K 所在的切线上，即可反推出 f(K)。")],
    can=[L(["<b>直接降维</b>：把 O(nK) 的分段 / 背包 / 树形 DP 降至 O(n log V)，或把受限生成树降至 O(m log m + m α(n) log V)，其中 V 为单步边际收益的最大值域；",
            "<b>严格前提与边界</b>：只有当 f(k) 关于 k 满足全局凸性（边际收益单调递减或边际代价单调递增）时才能使用 WQS 二分，否则切线无法触及凹陷处的点 (K, f(K))。"])],
    frame=[C(r'''// 下凸求最小 f(K) 的 WQS 二分标准骨架（给每次选择加权 +mid）
// check(mid) 返回 {最优带权总值 val, 达到最优时的最大选择数 cnt}
long long l = -V, r = V, ans = 0;
while (l <= r) {
    long long mid = l + ((r - l) >> 1);
    auto [val, cnt] = check(mid);
    if (cnt >= K) {            // mid 偏小（惩罚不够），导致选得太多或刚好够
        ans = val - mid * K;   // 必须减去 mid * K，而非 mid * cnt！
        l = mid + 1;
    } else {
        r = mid - 1;
    }
}''', "WQS 二分基本框架"),
           T(["问题类型", "附加权与还原公式（令 cnt 为平局时取最大个数）"], [
               ["下凸求最小 f(K)", "每次选择 +mid，cnt ≥ K 时记 ans = val - mid·K，l = mid + 1"],
               ["上凸求最大 f(K)", "每次选择 -mid，cnt ≥ K 时记 ans = val + mid·K，l = mid + 1"],
               ["下凸求最小（平局取最小 cnt）", "每次选择 +mid，cnt ≤ K 时记 ans = val - mid·K，r = mid - 1"],
               ["整数值域二分步数", "范围 [-V, V] 仅需约 log₂(2V) 次 check"],
           ]),
           DIAG("array", cap="下凸函数 f(k) 各点值与斜率 mid = 4 的切线截距示意（k = 2, 3 共线）",
                cells=["f(0)=20", "f(1)=12", "f(2)=8", "f(3)=4", "f(4)=6", "f(5)=13"],
                idx=True, hl=[2, 3], marks={2: "切点左端", 3: "切点右端"},
                note="加权 +4 后 f(k)+4k 依次为 20, 16, 16, 16, 22, 33；k=1,2,3 同取截距 16，故还原 f(2)=16-4×2=8 依然精确")],
    cover="覆盖：WQS 二分定义 / 适用前提 / 切线框架",
    think=[
        ("为什么在 WQS 二分还原最终答案时，必须写 val - mid * K，而不能写成 val - mid * cnt？",
         "结论：因为当凸壳上存在多点共线时，切点可能落在与目标 K 同一条切线上的端点 cnt ≠ K，只有减 mid * K 才能得到横坐标 K 处的真实纵坐标。理由：设斜率为 -mid 的切线同时经过 (K, f(K)) 与 (cnt, f(cnt))，那么两点在该斜率下拥有完全相同的截距 val = f(K) + mid·K = f(cnt) + mid·cnt；若错误减去 mid·cnt，算出来的是 f(cnt) 而非题目要求的 f(K)。常见错路：只判 cnt == K 就直接 break，在共线数据上会导致二分找不到任何命中点而输出初值 0。"),
    ],
))

SEC.append(DERIVE(
    "几何推导与三点共线处理：为什么 cnt 可能永远跳不过目标 K",
    [P("问题：假设离散点 (1, 12)、(2, 8)、(3, 4) 共线（相邻斜率都是 -4）。如果目标 K = 2，二分整数斜率 mid 时可能出现 mid = 3 时 cnt = 3、mid = 5 时 cnt = 1、mid = 4 时又取决于平局规则——如何保证二分必能精准命中目标切线？")],
    [("① 截距与单调性的几何意义",
      [P("对下凸函数 f(x)，给每次选择加上权值 mid，等价于用一条斜率为 -mid 的直线 y = -mid · x + b 自下而上平移，直到首次碰触凸壳。最低碰触点的截距即为 b = min<sub>x</sub>(f(x) + mid · x) = g(mid)。由于下凸壳的相邻边斜率单调递增，随着 mid 增大，直线斜率 -mid 变得更陡峭（更负），切点横坐标 x(mid) 必然单调不增。")],
      [P("验证：在上图 f = [20, 12, 8, 4, 6, 13] 中，斜率依次为 -8, -4, -4, +2, +7；当 mid = 1 时切点为 x = 3，mid = 4 时切点为区间 [1, 3]，mid = 6 时切点为 x = 1，单调不增。")]),
     ("② 统一平局方向锁死共线段端点",
      [P("当 mid 恰好等于某条共线段的负斜率时，整段 [x<sub>L</sub>, x<sub>R</sub>] 上的点都能取到相同的最小截距 g(mid)。此时必须人为规定平局规则：要么在权值相等时<b>尽量多选</b>（返回右端点 x<sub>R</sub>），要么<b>尽量少选</b>（返回左端点 x<sub>L</sub>）。若规定尽量多选，则对一切 mid ≤ -slope(K) 均有 cnt(mid) ≥ K，对一切 mid &gt; -slope(K) 均有 cnt(mid) &lt; K。")],
      [P("验证：目标 K = 2，规定平局多选时：mid = 4 返回 cnt = 3 ≥ 2，mid = 5 返回 cnt = 1 &lt; 2；二分找到满足 cnt ≥ 2 的最大 mid = 4，此时切线必穿过 (2, f(2))，还原得 16 - 4 × 2 = 8。")])],
    [P("结论：只要「平局偏置方向」与「二分收缩方向」严格配对（平局多选配 cnt ≥ K 抬高 mid；平局少选配 cnt ≤ K 压低 mid），整数二分总能唯一锁定过点 (K, f(K)) 的切线，完全免疫共线问题。")],
    cover="覆盖：切线截距 / 单调性证明 / 共线偏置定理",
    think=[
        ("如果题目把条件从「恰好选 K 个」改成「至多选 K 个」，WQS 二分的二分范围和边界需要怎么调整？",
         "结论：下凸求最小时只需把惩罚权 mid 的二分下界限制为 0（而非负值），上凸求最大同理把惩罚下界卡到 0。理由：当 mid = 0 时跑出来的无限制最优解就是全局极值点 x₀；若 x₀ ≤ K，说明不施加任何惩罚就已经合法且全局最优，无需强行多选或少选，此时二分停在 mid = 0 直接输出 g(0)；只有当 x₀ &gt; K 时才需要施加正惩罚 mid &gt; 0 把选择数压回 K。常见错路：仍把二分下界设为 -V，结果把原本选更少更优的方案强行凑够了 K 个。"),
    ],
))

SEC.append(WALK(
    "WQS 二分落地：恰好选 need 条白边的最小生成树",
    [P('例题 · [国家集训队] Tree I · <a href="https://www.luogu.com.cn/problem/P2619" target="_blank" rel="noopener">洛谷 P2619</a> <span class="badge diff">提高+/省选-</span> —— 给定 V ≤ 5×10⁴ 个点、E ≤ 10⁵ 条边的无向连通带权图，边权 w ∈ [1, 100]，每条边染黑色或白色；求恰好包含 need 条白边的最小生成树权和（保证有解）。')],
    [("① 白边加权与平局优先选白边",
      [C(r'''// 预先把白边 wEdge、黑边 bEdge 分别按原边权升序排好
// check(mid) 时双指针归并，权值相等时优先取白边（对应平局取最大白边数）
pair<long long, int> check(int mid) {
    iota(fa, fa + V, 0);
    int i = 0, j = 0, used = 0, wcnt = 0;
    long long sum = 0;
    while (used < V - 1 && (i < (int)wEdge.size() || j < (int)bEdge.size())) {
        bool pickW;
        if (j == (int)bEdge.size()) pickW = true;
        else if (i == (int)wEdge.size()) pickW = false;
        else pickW = (wEdge[i].w + mid <= bEdge[j].w); // <= 保证平局优先白边
        const Edge &e = pickW ? wEdge[i++] : bEdge[j++];
        int fu = find_fa(e.u), fv = find_fa(e.v);
        if (fu != fv) {
            fa[fu] = fv;
            sum += e.w + (pickW ? mid : 0);
            wcnt += pickW;
            ++used;
        }
    }
    return {sum, wcnt};
}''', "预排序归并 Kruskal 检查函数"),
       DIAG("flow", cap="P2619 WQS 二分 + 归并 Kruskal 执行流程", items=[
           "读入图并将白边、黑边分离后各自排序",
           {"c": "int mid = (l + r) >> 1;", "t": "在 [-105, 105] 内二分白边附加权"},
           {"c": "auto [sum, wcnt] = check(mid);", "t": "双指针归并跑 Kruskal（同权优先白边）"},
           {"q": "wcnt >= need？", "yes": "ans = sum - 1LL * mid * need; l = mid + 1", "no": "r = mid - 1"},
           "二分结束，输出 ans",
       ])],
      [P("把白边与黑边分开预排序，每次给所有白边同加 mid 不会改变白边内部的相对顺序，因此 check(mid) 只需 O(E) 归并而无需重复 O(E log E) 排序；比较符用 <code>&lt;=</code> 严格实现「同权优先选白边」。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Edge { int u, v, w; };

int V, E, need;
int fa[50005];
vector<Edge> wEdge, bEdge;

int find_fa(int x) {
    return fa[x] == x ? x : fa[x] = find_fa(fa[x]);
}

pair<long long, int> check(int mid) {
    iota(fa, fa + V, 0);
    int i = 0, j = 0, used = 0, wcnt = 0;
    long long sum = 0;
    while (used < V - 1 && (i < (int)wEdge.size() || j < (int)bEdge.size())) {
        bool pickW;
        if (j == (int)bEdge.size()) pickW = true;
        else if (i == (int)wEdge.size()) pickW = false;
        else pickW = (wEdge[i].w + mid <= bEdge[j].w);
        const Edge &e = pickW ? wEdge[i++] : bEdge[j++];
        int fu = find_fa(e.u), fv = find_fa(e.v);
        if (fu != fv) {
            fa[fu] = fv;
            sum += e.w + (pickW ? mid : 0);
            wcnt += pickW;
            ++used;
        }
    }
    return {sum, wcnt};
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> V >> E >> need;
    for (int i = 0; i < E; ++i) {
        int u, v, w, col;
        cin >> u >> v >> w >> col;
        if (col == 0) wEdge.push_back({u, v, w});
        else bEdge.push_back({u, v, w});
    }
    auto cmp = [](const Edge &a, const Edge &b) { return a.w < b.w; };
    sort(wEdge.begin(), wEdge.end(), cmp);
    sort(bEdge.begin(), bEdge.end(), cmp);

    int l = -105, r = 105;
    long long ans = 0;
    while (l <= r) {
        int mid = l + ((r - l) >> 1);
        auto [sum, wcnt] = check(mid);
        if (wcnt >= need) {
            ans = sum - 1LL * mid * need;
            l = mid + 1;
        } else {
            r = mid - 1;
        }
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 O(E log E + E α(V) log W)，其中 W = 105 只需 8 次二分；注意本题点编号从 0 到 V - 1。")])],
    [P("竞赛用法：带颜色/度数数量约束的最小生成树是 WQS 二分最直观的图论模板；核心优化是按颜色拆分预排序，在 check 内双指针归并。")],
    cover="覆盖：洛谷 P2619 / WQS 二分 + 归并 Kruskal",
    tags=["模型：带权二分生成树", "O(E log E + E log W)", "坑：负数下界与同权优先"],
    think=[
        ("在 P2619 中，原图边权都是正整数 w ∈ [1, 100]，为什么二分附加权 mid 的区间必须包含负数 [-105, 105] 而不能设为 [0, 105]？",
         "结论：因为题目要求「恰好」选 need 条白边，当原始最小生成树里白边数少于 need 时，必须给白边加上负数奖励（降低白边权）才能诱导 Kruskal 多选白边。理由：每条白边原权最多为 100，黑边原权最少为 1，极限情况下需要加 -100 甚至 -101 才能让所有白边严格排在黑边前面；若只二分 [0, 105]，只能减少白边不能增加白边，一旦无限制 MST 白边不足 need 就会直接错解。常见错路：把加权理解成只能收税不能发补贴，忘了负数 mid 对应奖励。"),
    ],
))

# ================================================================ 主题 2：WQS 二分嵌套斜率优化
SEC.append(INTRO(
    "WQS 二分 + 斜率优化：如何把二维分段 DP 压成 O(n log V)",
    what=[P("对于恰好分 m 段的序列 DP f(m, i) = min<sub>j&lt;i</sub>(f(m-1, j) + w(j, i))，当每段代价 w(j, i) 满足四边形不等式（从而 f(m, n) 关于段数 m 下凸）且可拆为斜率优化形式时，外层套 WQS 二分给每一段加上固定惩罚 <code>mid</code>，内层立即退化为一维无段数限制的斜率优化 DP：g(i) = min<sub>j&lt;i</sub>(g(j) + w(j, i) + mid)。")],
    can=[L(["<b>双层优化联动</b>：外层二分斜率 O(log V)，内层单调队列斜率优化 O(n)，总复杂度 O(n log V)，可轻松通过 n = 10⁵ 甚至 n = 5×10⁵ 的大规模分段题；",
            "<b>共线安全法则</b>：斜率优化内层遇到共线决策点时，必须保证队列的弹头 / 弹尾比较符与外层 WQS 二分的偏置方向完全一致，避免在凸包上误删段数更少（或更多）的平局决策。"])],
    frame=[C(r'''// 兼顾段数平局的斜率优化核心策略（外层：平局取最少段数，cnt <= m 时压低 mid）
// 1. 队尾弹栈用严格 >（保留共线点，防止把段数更小的中间点误弹掉）
// 2. 队头弹出：仅当次优决策的 val 更小，或 val 相等且次优决策段数更小时才弹出
while (hh < tt) {
    long long v1 = eval(q[hh], i), v2 = eval(q[hh + 1], i);
    if (v2 < v1 || (v2 == v1 && cnt[q[hh + 1]] <= cnt[q[hh]])) ++hh;
    else break;
}''', "共线安全的斜率优化弹头骨架"),
           DIAG("compare", cap="WQS 二分内层平局策略的两种自洽配对",
                left=("策略 A：平局取最少段数", [
                    "同 val 时选 cnt 更小的转移点",
                    "若 cnt[n] ≤ m，说明惩罚 mid 偏大或刚好",
                    "记录 ans = dp[n] - mid·m，令 r = mid - 1",
                ]),
                right=("策略 B：平局取最多段数", [
                    "同 val 时选 cnt 更大的转移点",
                    "若 cnt[n] ≥ m，说明惩罚 mid 偏小或刚好",
                    "记录 ans = dp[n] - mid·m，令 l = mid + 1",
                ]))],
    cover="覆盖：WQS 二分嵌套斜率优化 / 共线平局配对",
))

SEC.append(WALK(
    "用法 · WQS 二分 + 斜率优化：序列恰好分 m 段的最小代价",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4983" target="_blank" rel="noopener">洛谷 P4983 忘情</a> <span class="badge diff">省选-</span> —— 给定长度 n ≤ 10⁵ 的正整数序列 a（∑a<sub>i</sub> ≤ 10⁶）和段数 m ≤ n，将序列恰好分为 m 段，每段和为 S 时该段代价为 (S + 1)²，求最小总代价。')],
    [("① 拆解斜率优化点坐标与 __int128 防溢",
      [C(r'''// g[i] = min_{j < i} (g[j] + (s[i] - s[j] + 1)^2 + mid)
// 展开：g[j] + s[j]^2 - 2*s[j] = 2*s[i]*s[j] + (g[i] - (s[i]+1)^2 - mid)
inline long long X(int j) { return s[j]; }
inline long long Y(int j) { return dp[j] + s[j] * s[j] - 2 * s[j]; }
inline long long eval(int j, int i, long long mid) {
    long long d = s[i] - s[j] + 1;
    return dp[j] + d * d + mid;
}
inline bool bad_tail(int a, int b, int c) {
    // 严格 > 才弹 b，保留三点共线的中间点防止丢失更优段数
    return (__int128)(Y(b) - Y(a)) * (X(c) - X(b))
         > (__int128)(Y(c) - Y(b)) * (X(b) - X(a));
}''', "斜率优化坐标与交叉乘")],
      [P("由于 a<sub>i</sub> ≥ 1，横坐标 X(j) = s[j] 与查询斜率 2s[i] 均严格递增；Y(j) 可达 10¹² 级别，交叉乘可达 10¹⁸ 以上，必须转成 __int128 比较。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int n, m, q[MAXN], cnt[MAXN];
long long s[MAXN], dp[MAXN];

inline long long X(int j) { return s[j]; }
inline long long Y(int j) { return dp[j] + s[j] * s[j] - 2 * s[j]; }
inline long long eval(int j, int i, long long mid) {
    long long d = s[i] - s[j] + 1;
    return dp[j] + d * d + mid;
}

inline bool bad_tail(int a, int b, int c) {
    return (__int128)(Y(b) - Y(a)) * (X(c) - X(b))
         > (__int128)(Y(c) - Y(b)) * (X(b) - X(a));
}

void check(long long mid) {
    int hh = 1, tt = 1;
    q[1] = 0;
    dp[0] = 0;
    cnt[0] = 0;
    for (int i = 1; i <= n; ++i) {
        while (hh < tt) {
            long long v1 = eval(q[hh], i, mid);
            long long v2 = eval(q[hh + 1], i, mid);
            if (v2 < v1 || (v2 == v1 && cnt[q[hh + 1]] <= cnt[q[hh]])) ++hh;
            else break;
        }
        int j = q[hh];
        dp[i] = eval(j, i, mid);
        cnt[i] = cnt[j] + 1;
        while (hh < tt && bad_tail(q[tt - 1], q[tt], i)) --tt;
        q[++tt] = i;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i <= n; ++i) {
        long long x;
        cin >> x;
        s[i] = s[i - 1] + x;
    }
    long long l = 0, r = (s[n] + 1) * (s[n] + 1), ans = 0;
    while (l <= r) {
        long long mid = l + ((r - l) >> 1);
        check(mid);
        if (cnt[n] <= m) {
            ans = dp[n] - mid * m;
            r = mid - 1;
        } else {
            l = mid + 1;
        }
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单次 check 耗时 O(n)，二分值域上界为 (∑a<sub>i</sub> + 1)² ≤ 10¹²，约 40 次迭代，总时间复杂度 O(n log V)。")])],
    [P("竞赛用法：分段平方代价 + 恰好分 m 段是「WQS 二分 + 斜率优化」的标准组合拳；注意把每段拆成更多段时总代价单调递减，因此惩罚权 mid 非负，二分区间为 [0, (S+1)²]。")],
    cover="覆盖：洛谷 P4983 / WQS 二分 + 斜率优化",
    tags=["模型：WQS+斜率优化", "O(n log V)", "坑：共线弹尾与__int128"],
    think=[
        ("在 P4983 的斜率优化内层中，如果习惯性地把队尾弹栈条件 bad_tail 写成 >=（把三点共线的中间点弹掉），在某些数据下会引发什么风险？",
         "结论：可能会误删具有更小（或更大）段数的合法最优转移点，导致 cnt[n] 在共线斜率处出现异常跳变。理由：普通无限制斜率优化只关心转移值 val，三点共线时删掉中间点不影响最小值；但 WQS 二分还要求在 val 相等时严格取到最小（或最大）段数，如果共线三点中只有被弹掉的中间点拥有极值段数，弹尾用 >= 就会丢失它。保留共线点（用严格 >）并在队头直接按 (val, cnt) 比较则完全规避此坑。常见错路：直接照搬常规斜率优化模板，忽略了第二关键字 cnt 的平局要求。"),
    ],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（还原答案乘以 cnt 而非 K）：</b>写成 <code>ans = dp[n] - mid * cnt[n]</code>，遇到三点共线导致 <code>cnt[n] != K</code> 时直接算出错误的纵坐标，WA 掉共线测试点。",
    "<b>错 2（平局偏置与二分方向相反）：</b>平局时取了最多段数却在 <code>cnt &lt;= K</code> 时更新答案，或把 <code>l = mid + 1</code> 与 <code>r = mid - 1</code> 写反，造成在共线段处丢失正确切线。",
    "<b>错 3（二分值域开小或漏掉负半轴）：</b>只根据单个元素的范围而不是整条路径 / 整段的边际差来定二分上下界，或者忘了「恰好选 K 个」有时需要负惩罚（奖励）。",
    "<b>错 4（忽略无解判定与防溢出）：</b>图论度限制问题（如最小度限制生成树）可能根本不存在度数恰好为 K 的生成树；分段平方类问题交叉乘与 <code>mid * m</code> 均容易超出 64 位整数范围。",
]))

SEC.append(REPRO(
    "不看代码默写 P2619（带权二分 + 归并 Kruskal）与 P4983（带权二分 + 斜率优化），构造专门包含三点共线（例如所有元素相等的全 1 序列）的小数据与 O(nm) 暴力 DP 对拍。",
    "把 P4983 里的平局策略从「最少段数 + cnt ≤ m 缩右界」改写成「最多段数 + cnt ≥ m 抬左界」，验证两套对称写法输出完全一致。",
))

M = MATH("数学补给：如何判定函数凹凸性与估算二分边界", [
    P("竞赛中遇到「恰好选 K 个」时，判断 f(k) 是否具有凹凸性主要有三条路径：（1）<b>费用流建模法</b>：若原问题可转化为流量为 K 的最小费用流，因每次增广的最短路费用单调不减，f(k) 必然下凸；（2）<b>四边形不等式法</b>：序列分段问题中若区间代价 w(l, r) 满足四边形不等式，则 f(k, n) 关于段数 k 必然下凸；（3）<b>小数据打表验二阶差分</b>：用暴力跑出 k = 1..15 的 f(k)，检查 f(k+1) - f(k) 是否单调。"),
    P("关于二分值域 [-V, V]：最优切线的斜率一定夹在首尾相邻差分之间，即 V = max<sub>k</sub> |f(k) - f(k-1)|。若代价均为整数，则所有凸壳边斜率均为整数，只需整数二分（无需实数二分与 eps 精度折腾），二分次数为 ⌈log₂(2V + 1)⌉，即便 V = 10¹² 也只需约 41 次迭代。"),
])

CHECK = [
    "能从几何切线截距角度解释 WQS 二分的工作原理，以及为什么还原答案永远用 target K。",
    "能正确配对「平局取最少 / 最多」与「二分收右界 / 抬左界」，轻松通过全相等共线数据。",
    "能将 WQS 二分与 Kruskal、斜率优化、树形 DP 灵活组合，并合理确定二分上下界。",
]

CH1 = CH(
    "[八省联考 2018] 林克卡特树", "P4383", "省选", "https://www.luogu.com.cn/problem/P4383",
    [P("给定一棵 n ≤ 3×10⁵ 个节点的无根树，边权 w<sub>i</sub> ∈ [-10⁶, 10⁶]，以及整数 k（0 ≤ k &lt; n）。你可以删去恰好 k 条边并重新连上 k 条权值为 0 的边（仍保持为一棵树），求新树直径的最大值。")],
    sample="输入：\n5 1\n1 2 3\n2 3 5\n2 4 -3\n4 5 6\n\n输出：\n14",
    hint=["把最终直径上的 0 权新边删去，原树上剩下的部分是什么结构？等价于在原树上选多少条点不相交的简单路径？",
          "选出 K = k + 1 条点不相交路径（单个点也算一条 0 权路径）的最大权和关于 K 上凸；给每条选出的路径附加惩罚 -mid 后，用 3 状态树形 DP 求解。"],
    idea=["新树直径上至多经过 k 条新连的 0 权边，等价于在原树中选出恰好 K = k + 1 条点不相交的简单路径（单个孤立点视为权值 0 的路径），使路径边权总和最大。",
          "每多切分一次，边际最大增量单调不增（可由费用流模型证明上凸性），因此可套用 WQS 二分：每形成一条完整路径就扣除惩罚 mid，并统计路径数 cnt，平局时取最大路径数。",
          "树形 DP 设 dp[u][0/1/2] 分别表示 u 未被路径使用、u 向子树伸出 1 条未封口半链、u 作为完整路径最高点（已扣除 mid 并计入 1 条）的最优 (val, cnt)。用迭代 BFS 序自底向上转移防递归爆栈，总复杂度 O(n log(∑|w|))。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 300005;
const long long NEG_INF = -(1LL << 60);

struct Node {
    long long val;
    int cnt;
    bool operator<(const Node &o) const {
        if (val != o.val) return val < o.val;
        return cnt < o.cnt; // 平局优先选路径数更多者
    }
    Node operator+(const Node &o) const {
        return {val + o.val, cnt + o.cnt};
    }
};

struct Edge { int to, w; };
vector<Edge> adj[MAXN];
int n, K, fa[MAXN], fw[MAXN], ord[MAXN];
Node dp[MAXN][3];

Node check(long long mid) {
    for (int idx = n; idx >= 1; --idx) {
        int u = ord[idx];
        dp[u][0] = {0, 0};
        dp[u][1] = {NEG_INF, 0};
        dp[u][2] = {-mid, 1};
        for (const auto &e : adj[u]) {
            int v = e.to;
            if (v == fa[u]) continue;
            Node f0 = max(dp[v][0], dp[v][2]);
            Node up_v = max(dp[v][0], dp[v][1]) + Node{e.w, 0};
            Node n0 = dp[u][0] + f0;
            Node n1 = max(dp[u][1] + f0, dp[u][0] + up_v);
            Node n2 = max(dp[u][2] + f0, dp[u][1] + up_v + Node{-mid, 1});
            dp[u][0] = n0;
            dp[u][1] = n1;
            dp[u][2] = n2;
        }
        dp[u][2] = max(dp[u][2], dp[u][1] + Node{-mid, 1});
    }
    return max(dp[1][0], dp[1][2]);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> K;
    ++K; // 删 k 条边等价于选 k + 1 条点不相交路径
    long long sumW = 0;
    for (int i = 1; i < n; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
        adj[v].push_back({u, w});
        sumW += llabs(w);
    }
    // 迭代生成拓扑序，避免链状树递归爆栈
    int head = 1, tail = 1;
    ord[1] = 1;
    fa[1] = 0;
    while (head <= tail) {
        int u = ord[head++];
        for (const auto &e : adj[u]) {
            if (e.to == fa[u]) continue;
            fa[e.to] = u;
            ord[++tail] = e.to;
        }
    }

    long long l = -sumW, r = sumW, ans = 0;
    while (l <= r) {
        long long mid = l + ((r - l) >> 1);
        Node res = check(mid);
        if (res.cnt >= K) {
            ans = res.val + mid * K;
            l = mid + 1;
        } else {
            r = mid - 1;
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("dp[u][2] = max(dp[u][2], dp[u][1] + Node{-mid, 1})", "从 u 向某棵子树伸出的单条半链也可以直接在 u 处封口，成为一条完整路径并计入惩罚 -mid。"),
             ("ans = res.val + mid * K", "上凸求最大且每条路径扣除了 mid，因此还原真实总权时必须加回 mid * K。")],
    pitfalls=["不要漏掉 ++K：删 k 条边对应的是选 k + 1 条路径。",
              "n = 3×10⁵ 在链状树上递归 DFS 极易爆栈，用数组队列生成 BFS 序倒序转移最稳妥。"],
)

CH2 = CH(
    "最小度限制生成树", "P5633", "省选-", "https://www.luogu.com.cn/problem/P5633",
    [P("给定 n ≤ 5×10⁴ 个点、m ≤ 5×10⁵ 条边的无向带权图（w ≤ 3×10⁴），以及指定节点 s 和整数 k。求节点 s 的度数恰好为 k 的最小生成树边权和；若不存在合法生成树，输出 Impossible。")],
    sample="输入：\n4 5 1 2\n1 2 1\n1 3 2\n1 4 3\n2 3 4\n3 4 5\n\n输出：\n7",
    hint=["把所有与 s 相连的边视为「白边」，其余边视为「黑边」，问题立即化归为哪道经典 WQS 二分题？",
          "本题可能无解！需要检查哪三种无解情形（图不连通、连边总数不足、或者最小可达度数大于 k / 最大可达度数小于 k）？"],
    idea=["将与指定点 s 相连的所有边归入 sEdge，其余边归入 oEdge，分别按边权升序预排序。给每条 sEdge 附加惩罚权 mid 后双指针归并跑 Kruskal，与 P2619 同理。",
          "先做无解特判：若 sEdge 数量不足 k 直接无解；其次在极小附加权（-INF_W，所有 sEdge 优先）下若连通边数不足 n - 1 或最大可达度数小于 k 则无解；在极大附加权（+INF_W，所有 sEdge 靠后）下若最小可达度数大于 k（说明去掉 s 后原图连通块数超过 k）也无解。",
          "有解时在 [-30005, 30005] 内 WQS 二分，平局优先选 sEdge，cnt ≥ k 时记录 ans = sum - mid * k 并令 l = mid + 1，总复杂度 O(m log m + m α(n) log W)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Edge { int u, v, w; };

int n, m, S, K, fa[50005];
vector<Edge> sEdge, oEdge;

int find_fa(int x) {
    return fa[x] == x ? x : fa[x] = find_fa(fa[x]);
}

tuple<long long, int, int> check(int mid, bool preferS) {
    iota(fa + 1, fa + n + 1, 1);
    int i = 0, j = 0, used = 0, scnt = 0;
    long long sum = 0;
    while (used < n - 1 && (i < (int)sEdge.size() || j < (int)oEdge.size())) {
        bool pickS;
        if (j == (int)oEdge.size()) pickS = true;
        else if (i == (int)sEdge.size()) pickS = false;
        else if (preferS) pickS = (sEdge[i].w + mid <= oEdge[j].w);
        else pickS = (sEdge[i].w + mid < oEdge[j].w);
        const Edge &e = pickS ? sEdge[i++] : oEdge[j++];
        int fu = find_fa(e.u), fv = find_fa(e.v);
        if (fu != fv) {
            fa[fu] = fv;
            sum += e.w + (pickS ? mid : 0);
            scnt += pickS;
            ++used;
        }
    }
    return {sum, scnt, used};
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> S >> K;
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        if (u == S || v == S) sEdge.push_back({u, v, w});
        else oEdge.push_back({u, v, w});
    }
    auto cmp = [](const Edge &a, const Edge &b) { return a.w < b.w; };
    sort(sEdge.begin(), sEdge.end(), cmp);
    sort(oEdge.begin(), oEdge.end(), cmp);

    const int LIM = 30005;
    auto [sMax, maxDeg, used1] = check(-LIM, true);
    auto [sMin, minDeg, used2] = check(LIM, false);
    if (used1 < n - 1 || K < minDeg || K > maxDeg) {
        cout << "Impossible\n";
        return 0;
    }

    int l = -LIM, r = LIM;
    long long ans = 0;
    while (l <= r) {
        int mid = l + ((r - l) >> 1);
        auto [sum, deg, used] = check(mid, true);
        if (deg >= K) {
            ans = sum - 1LL * mid * K;
            l = mid + 1;
        } else {
            r = mid - 1;
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("check(-LIM, true) 与 check(LIM, false)", "分别求生成树中点 s 能达到的最大度数 maxDeg 与最小度数 minDeg，一并完成连通性与度数区间合法性校验。"),
             ("const int LIM = 30005", "边权上限为 30000，取 30005 可保证所有 sEdge 在两端点严格领先或落后于任意 oEdge。")],
    pitfalls=["仅判断 sEdge.size() < K 不足以判无解：存在重边/环时最大可达度数可能小于边数，且去掉 s 后若连通块超过 K 个则最小度数大于 K。",
              "m 高达 5×10⁵，若在每次 check 内部重新 std::sort 全部边会直接 TLE，必须提前分拆排序再双指针归并。"],
)

LESSONS = [LESSON(
    138, "DP 优化（六）：WQS 二分（带权二分处理个数限制）",
    "掌握带权二分消除个数/段数限制的几何本质、共线平局处理以及与 Kruskal、斜率优化、树形 DP 的经典联动。",
    85, ["WQS 二分", "带权二分", "凸性"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：WQS 二分", "2016 年 IOI Aliens 题解与国家集训队论文"],
)]
