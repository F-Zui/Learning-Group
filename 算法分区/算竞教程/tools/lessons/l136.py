# -*- coding: utf-8 -*-
"""第 136 节 · DP 优化（四）：斜率优化进阶（二分、CDQ 与李超线段树）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("上一节的单调队列斜率优化依赖一条硬前提：决策点横坐标 <code>x<sub>j</sub></code> 与查询斜率 <code>k<sub>i</sub></code> 必须同时单调。实际省选与 NOI 真题中，只要任务耗时出现负数、汇率上下波动或树高乱序，这两条单调性就会依次崩塌。本节按限制逐步放宽的顺序，依次掌握<b>凸包上二分</b>、<b>CDQ 分治维护凸包</b>与<b>李超线段树</b>三种进阶工具，彻底打通任意斜率优化题的解法选型。"))
SEC.append(Q("斜率不单调就保留整条凸壳做二分；连横坐标也不单调，要么用 CDQ 分治按 x 离线归并建凸壳，要么直接把决策看作一次函数丢进李超线段树。"))

# ================================================================ 主题 1：斜率不单调 → 凸包上二分
SEC.append(INTRO(
    "凸包上二分：横坐标仍单调、查询斜率任意波动时的 O(n log n) 解法",
    what=[P("当 <code>x<sub>j</sub></code> 依然单调递增（如费用系数 <code>C<sub>i</sub> &ge; 0</code> 使前缀和单调），但查询斜率 <code>k<sub>i</sub></code> 不再单调（如任务时间 <code>T<sub>i</sub></code> 可为负）时，队头已不能弹出，必须保留整条下凸壳 <code>q[0..t]</code>，并在相邻斜率单调递增的凸壳上<b>二分查找</b>第一个满足 <code>slope(q[m], q[m + 1]) &gt; k<sub>i</sub></code> 的切点。")],
    can=[L([
        "<b>保留全部凸包顶点</b>：插入新点时仍只需 <code>O(1)</code> 均摊弹队尾，不再弹队头；",
        "<b>单次查询 O(log n)</b>：凸壳上相邻边斜率严格递增，具备二分单调性，总时间 <code>O(n log n)</code>；",
        "<b>防垂直线段</b>：当 <code>x<sub>j</sub></code> 允许相等（非严格单调）时，入队前必须对相等横坐标去重，维持 <code>X(q[0]) &lt; &hellip; &lt; X(q[t])</code>。",
    ])],
    frame=[
        C(r'''// 凸包上二分找最小截距切点（q[0..t] 为严格 x 递增的下凸壳）
auto query = [&](long long k) -> int {
    int l = 0, r = t; // 答案落在 [0, t]
    while (l < r) {
        int m = (l + r) >> 1;
        if ((__int128)(Y(q[m + 1]) - Y(q[m])) <= (__int128)k * (X(q[m + 1]) - X(q[m])))
            l = m + 1;
        else
            r = m;
    }
    return q[l];
};''', "基本框架：下凸壳二分切点"),
        DIAG("flow", cap="斜率不单调时的凸包二分 + 入栈维护流程", items=[
            "读入并计算前缀和 st[i]（可负）与 sc[i]（非减），q[0] = 0",
            {"c": "k = S + st[i];", "t": "当前斜率无单调性，不能弹队头"},
            {"c": "j = binary_search(q[0..t], k);", "t": "在凸壳上二分第一个右邻斜率 > k 的顶点"},
            {"q": "X(i) == X(q[t]) ?", "yes": "仅保留 Y 更小的点（防分母为 0）", "no": "弹队尾保持下凸后入栈 q[++t] = i"},
        ]),
    ],
    cover="覆盖：凸包二分原理、骨架与执行流程",
    think=[
        ("在任务安排 P5785 中，为什么只因为 T_i 可以是负数，就绝对不能继续使用单调队列弹队头？",
         "结论：因为 T_i < 0 会导致前缀和 st[i] 下降，查询斜率 k_i = S + st[i] 不再单调递增。理由：假设前一步斜率 k_{i-1} = 10 弹掉了斜率段为 5 的旧队头 j0，而下一步遇到负数 T_i 使 k_i 跌回 2，此时 j0 重新成为最优切点，但 j0 已被永久删除无法找回。常见错路：只看到 C_i >= 0 便沿用单调队列，在含负 T_i 的数据点 WA。"),
    ],
))

SEC.append(DERIVE(
    "任务安排费用提前计算与等横坐标防除零推导",
    [P("问题：将 <code>n</code> 个任务顺序分批加工，每批启动耗时 <code>S</code>，任务 <code>i</code> 耗时 <code>T<sub>i</sub></code>（可负）、费用系数 <code>C<sub>i</sub> &ge; 0</code>，同批任务在该批结束时刻统一结算费用，求最小总费用（<code>n &le; 3 &times; 10<sup>5</sup></code>）。")],
    [("① 费用提前计算消去「批数」维度",
      [P("若直接记录当前批数，状态会变成 <code>O(n<sup>2</sup>)</code>。改为把每批新增启动时间 <code>S</code> 对<b>该批及之后全部任务</b>的影响提前计入当前批次，记 <code>st[i] = &sum; T</code>、<code>sc[i] = &sum; C</code>，转移立即降为一维：<code>f[i] = min<sub>0 &le; j &lt; i</sub> { f[j] + st[i](sc[i] - sc[j]) + S(sc[n] - sc[j]) }</code>。")],
      [P("验证：整理出交叉项得 <code>f[j] = (S + st[i]) &middot; sc[j] + (f[i] - st[i] sc[i] - S sc[n])</code>，即 <code>x<sub>j</sub> = sc[j]</code>、<code>y<sub>j</sub> = f[j]</code>、<code>k<sub>i</sub> = S + st[i]</code>。")]),
     ("② 严格维持 x 递增解决 C_i = 0 退化",
      [P("由于 <code>C<sub>i</sub></code> 可能为 <code>0</code>，会出现 <code>sc[i] == sc[q[t]]</code>。若两条相邻点横坐标相同，交叉乘会出现 <code>0 &ge; 0</code>，甚至把 <code>y</code> 更小的旧点误弹。只要在入栈前特判：若 <code>X(i) == X(q[t])</code>，若 <code>Y(i) &ge; Y(q[t])</code> 直接忽略 <code>i</code>，否则弹出 <code>q[t]</code> 再继续正常维护下凸壳，即可保证栈内 <code>X</code> 严格递增、一切分母恒正。")],
      [P("验证：当 <code>C<sub>i</sub> = 0</code> 时 <code>X(i) == X(i - 1)</code>，两点横坐标重合，截距最小化永远只可能选纵坐标 <code>Y</code> 更小者，丢弃较大者严格保优。")])],
    [P("结论：费用提前计算 + 严格递增横坐标下凸壳 + <code>__int128</code> 凸包二分，总时间 <code>O(n log n)</code>、空间 <code>O(n)</code>。")],
    cover="覆盖：费用提前计算 / 相等横坐标保护",
    think=[
        ("二分查找切点时，为什么循环范围要设为 [0, t] 且当 slope(m, m + 1) <= k 时移动 l = m + 1？",
         "结论：这样能精确找到最靠右的使左侧边斜率 <= k、右侧边斜率 > k 的切点，同时兼容队尾作为答案。理由：当 l == r == t 时不进入循环不会访问 q[t + 1] 越界；每当 l < r 必有 m < r <= t，访问 q[m + 1] 绝对合法；若斜率相等也右移，等价于选下标更大的同优决策。常见错路：把上界设成 t - 1 导致队尾 q[t] 永远无法被选中。"),
    ],
))

SEC.append(WALK(
    "凸包二分落地：任务安排（含负耗时）",
    [P('例题 · [SDOI2012] 任务安排 · <a href="https://www.luogu.com.cn/problem/P5785" target="_blank" rel="noopener">洛谷 P5785</a> <span class="badge diff">提高+/省选-</span> —— <code>n</code> 个任务分批加工，每批启动耗时 <code>S</code>，费用为各任务完成时刻乘 <code>C<sub>i</sub></code>，求最小总费用（<code>n &le; 3 &times; 10<sup>5</sup></code>，<code>|T<sub>i</sub>| &le; 256</code>，<code>0 &le; C<sub>i</sub> &le; 256</code>）。')],
    [("① 二分查询与等横坐标保护入栈",
      [C(r'''int l = 0, r = t;
while (l < r) {
    int m = (l + r) >> 1;
    if ((__int128)(Y(q[m + 1]) - Y(q[m])) <= (__int128)k * (X(q[m + 1]) - X(q[m])))
        l = m + 1;
    else
        r = m;
}
int j = q[l];
f[i] = f[j] + st[i] * (sc[i] - sc[j]) + S * (sc[n] - sc[j]);''', "二分切点核心片段")],
      [P("仅当 <code>l &lt; r</code> 时取中点 <code>m</code>，确保 <code>m + 1 &le; t</code> 永不越界，并全程使用 <code>__int128</code> 防乘积溢出。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long S;
    if (!(cin >> n >> S)) return 0;
    vector<long long> st(n + 1, 0), sc(n + 1, 0), f(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        long long t, c;
        cin >> t >> c;
        st[i] = st[i - 1] + t;
        sc[i] = sc[i - 1] + c;
    }
    auto X = [&](int j) -> long long { return sc[j]; };
    auto Y = [&](int j) -> long long { return f[j]; };

    vector<int> q(n + 1);
    int t = 0;
    q[0] = 0;
    for (int i = 1; i <= n; ++i) {
        long long k = S + st[i];
        int l = 0, r = t;
        while (l < r) {
            int m = (l + r) >> 1;
            if ((__int128)(Y(q[m + 1]) - Y(q[m]))
                <= (__int128)k * (X(q[m + 1]) - X(q[m]))) {
                l = m + 1;
            } else {
                r = m;
            }
        }
        int j = q[l];
        f[i] = f[j] + st[i] * (sc[i] - sc[j]) + S * (sc[n] - sc[j]);

        if (X(i) == X(q[t])) {
            if (Y(i) >= Y(q[t])) continue;
            --t;
        }
        while (t > 0 && (__int128)(Y(q[t]) - Y(q[t - 1])) * (X(i) - X(q[t]))
                     >= (__int128)(Y(i) - Y(q[t])) * (X(q[t]) - X(q[t - 1]))) {
            --t;
        }
        q[++t] = i;
    }
    cout << f[n] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总时间 <code>O(n log n)</code>，空间 <code>O(n)</code>；在样例 <code>n = 5, S = 1</code> 下精确输出 <code>153</code>。")])],
    [P("竞赛用法：只要发现 <code>x<sub>j</sub></code> 单调而 <code>k<sub>i</sub></code> 不单调，保留单调队列的弹尾逻辑、把弹头换成 6 行二分即可无痛升级。")],
    cover="覆盖：洛谷 P5785 / 凸包二分落地",
    tags=["模型：凸包上二分", "O(n log n)", "坑：C_i=0 等横坐标"],
))

# ================================================================ 主题 2：CDQ 分治维护凸包（双不单调）
SEC.append(INTRO(
    "CDQ 分治维护凸包：当横坐标 x_j 与斜率 k_i 均不单调时",
    what=[P("若连决策点横坐标 <code>x<sub>j</sub></code> 也不单调，新点会随机插到凸包中间，数组栈无法直接维护。<b>CDQ 分治</b>按时间（下标 <code>1..n</code>）中序递归：先算完左半边 <code>[l, mid]</code> 并将其按 <code>x</code> 归并排好序，再把左半边建成静态凸包一次性更新按 <code>k</code> 排好序的右半边 <code>[mid + 1, r]</code>，最后递归右半边。")],
    can=[L([
        "<b>彻底摆脱平衡树</b>：无需手写动态凸包 Splay / set，用纯数组归并实现双不单调斜率优化；",
        "<b>时间复杂度 O(n log n)</b>：每层把查询按斜率排序只需全局预排一次，分治中线性拆分 + 线性归并 <code>x</code>，总复杂度严格 <code>O(n log n)</code>；",
        "<b>必须中序遍历</b>：严格按「左递归 &rarr; 左更新右 &rarr; 右递归」顺序，否则左半边状态未算完时 <code>(x<sub>j</sub>, y<sub>j</sub>)</code> 根本不存在。",
    ])],
    frame=[
        C(r'''// CDQ 分治维护上凸壳标准骨架（按 id 中序递归）
void solve(int l, int r) {
    if (l == r) {
        f[l] = max(f[l], f[l - 1]);
        calcXY(l); // 用最终 f[l] 算出决策点坐标 (x[l], y[l])
        return;
    }
    int mid = (l + r) >> 1;
    // 1. 按 id <= mid / id > mid 稳定拆开，保持两边各自按斜率 K 有序
    partition_by_id(l, mid, r);
    // 2. 先算左半边（返回后 p[l..mid] 已按 x 升序）
    solve(l, mid);
    // 3. 左半边 O(len) 建凸包，单指针扫右半边更新 f[id]
    build_hull_and_update(l, mid, r);
    // 4. 再算右半边
    solve(mid + 1, r);
    // 5. 按 x 升序归并 p[l..mid] 与 p[mid+1..r]
    merge_by_x(l, mid, r);
}''', "基本框架：中序 CDQ 分治维护凸包"),
        DIAG("btree", cap="CDQ 分治按时间下标中序执行：左子树按 x 归并建凸包 → 更新右子树 → 归并 x 返回上层", root={
            "t": "solve(1,4)", "kids": [
                {"t": "1.左 solve(1,2)", "e": "先算并按x排好", "kids": [{"t": "1:算x1,y1"}, {"t": "2:算x2,y2"}]},
                {"t": "2.右 solve(3,4)", "e": "受[1,2]凸包更新后递归", "kids": [{"t": "3:算x3,y3"}, {"t": "4:算x4,y4"}]},
            ]}, note="关键顺序：必须先完成左子树递归，才能用 [1,2] 已知坐标建凸包去更新 [3,4]，最后递归 [3,4] 并归并 x"),
    ],
    cover="覆盖：CDQ 分治斜率优化原理、骨架与分治树",
    think=[
        ("如果把 CDQ 分治里的三步顺序改成普通分治的『先左递归、再右递归、最后左更新右』，为什么会立刻出错？",
         "结论：会导致右半边的 DP 值以及由此计算出的决策点坐标 (x, y) 全部错误。理由：右半边第 i 个点的最终 f[i] 依赖左半边 [l, mid] 的贡献，且 i 的横纵坐标 (x_i, y_i) 又是由 f[i] 决定的；如果不等左半边先更新完右半边就直接递归右半边，右半边内部互相转移时用的都是残缺的 f 值。常见错路：套用普通三维偏序后序 CDQ 模板写进 DP 题。"),
    ],
))

SEC.append(DERIVE(
    "货币兑换模型化直线与 CDQ 线性双指针推导",
    [P("问题：初始有现金 <code>S</code>，第 <code>i</code> 天 A、B 券单价为 <code>A<sub>i</sub>, B<sub>i</sub></code>，买入时数量比固定 <code>A : B = R<sub>i</sub> : 1</code>，每天可任意买入或卖出，求 <code>n</code> 天后最大现金（<code>n &le; 10<sup>5</sup></code>）。")],
    [("① 贪心全买全卖推导出线性交叉项",
      [P("由于最优方案必然存在只用全仓买入与全仓卖出的策略，记 <code>f[j]</code> 为第 <code>j</code> 天最多现金。若在第 <code>j</code> 天把 <code>f[j]</code> 全部换成金券，可买得 B 券 <code>y<sub>j</sub> = f[j] / (A<sub>j</sub> R<sub>j</sub> + B<sub>j</sub>)</code>、A 券 <code>x<sub>j</sub> = R<sub>j</sub> y<sub>j</sub></code>。到第 <code>i</code> 天全部卖出可得 <code>A<sub>i</sub> x<sub>j</sub> + B<sub>i</sub> y<sub>j</sub></code>，故 <code>f[i] = max(f[i - 1], max<sub>j &lt; i</sub> (A<sub>i</sub> x<sub>j</sub> + B<sub>i</sub> y<sub>j</sub>))</code>。")],
      [P("验证：两边同除以 <code>B<sub>i</sub> &gt; 0</code> 得 <code>y<sub>j</sub> = (-A<sub>i</sub> / B<sub>i</sub>) x<sub>j</sub> + f[i] / B<sub>i</sub></code>。此时 <code>x<sub>j</sub></code> 与斜率 <code>K<sub>i</sub> = -A<sub>i</sub> / B<sub>i</sub></code> 均随汇率波动完全无序，且需要最大化截距（维护<b>上凸壳</b>）。")]),
     ("② 全局预排 K + 递归内线性拆分把 O(n log^2 n) 压到 O(n log n)",
      [P("在分治开始前先把全部下标按 <code>K<sub>i</sub> = -A<sub>i</sub> / B<sub>i</sub></code> <b>降序</b>排好（与上凸壳边斜率递减方向一致）。每层 <code>solve(l, r)</code> 只需线性扫描当前区间，把 <code>id &le; mid</code> 放左、<code>id &gt; mid</code> 放右，即可不重新排序就保证右半边保持 <code>K</code> 降序；左半边建完上凸壳后，用一个单调右移指针 <code>ptr</code> 在 <code>O(r - l)</code> 内更新完整个右半边！")],
      [P("验证：样例 <code>n = 3, S = 100</code>，三天参数 <code>(1,1,1)</code>、<code>(1,2,2)</code>、<code>(2,2,3)</code>，算得 <code>f[1] = 100</code>（<code>x=50, y=50</code>）、<code>f[2] = 150</code>（<code>x=75, y=37.5</code>）、<code>f[3] = 225.000</code>。")])],
    [P("结论：全局按查询斜率预排 + 中序 CDQ 归并 <code>x</code>，把双不单调斜率优化从 <code>O(n log<sup>2</sup> n)</code> 压至严格 <code>O(n log n)</code>。")],
    cover="覆盖：货币兑换上凸壳推导与 CDQ 降 log",
))

SEC.append(WALK(
    "用法 · CDQ 分治斜率优化：货币兑换最大收益",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4027" target="_blank" rel="noopener">洛谷 P4027 [NOI2007] 货币兑换</a> <span class="badge diff">省选/NOI-</span> —— 给出 <code>n</code> 天的 A/B 券价格 <code>A<sub>i</sub>, B<sub>i</sub></code>、买入比例 <code>R<sub>i</sub></code> 与初始现金 <code>S</code>，求第 <code>n</code> 天结束时的最大现金，保留 3 位小数（<code>n &le; 10<sup>5</sup></code>）。')],
    [("① CDQ 中序建上凸壳与双指针更新",
      [C(r'''int top = 0;
for (int i = l; i <= mid; ++i) {
    while (top >= 2 && slope(stk[top - 1], stk[top]) <= slope(stk[top], p[i]) + EPS)
        --top;
    stk[++top] = p[i];
}
int ptr = 1;
for (int i = mid + 1; i <= r; ++i) {
    int id = p[i];
    while (ptr < top && slope(stk[ptr], stk[ptr + 1]) >= K[id]) ++ptr;
    int j = stk[ptr];
    f[id] = max(f[id], A[id] * X[j] + B[id] * Y[j]);
}''', "上凸壳单调指针更新核心")],
      [P("左半边 <code>p[l..mid]</code> 已按 <code>X</code> 升序，右半边 <code>p[mid+1..r]</code> 按 <code>K</code> 降序，因此构建上凸壳和单指针更新右半边均只需线性时间。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

static constexpr double EPS = 1e-9;
static constexpr double INF = 1e20;

int n;
vector<double> A, B, R, K, X, Y, f;
vector<int> p, tmp, stk;

inline double slope(int a, int b) {
    if (fabs(X[b] - X[a]) < EPS) return Y[b] > Y[a] ? INF : -INF;
    return (Y[b] - Y[a]) / (X[b] - X[a]);
}

void solve(int l, int r) {
    if (l == r) {
        f[l] = max(f[l], f[l - 1]);
        Y[l] = f[l] / (A[l] * R[l] + B[l]);
        X[l] = Y[l] * R[l];
        return;
    }
    int mid = (l + r) >> 1;
    int p1 = l, p2 = mid + 1;
    for (int i = l; i <= r; ++i) {
        if (p[i] <= mid) tmp[p1++] = p[i];
        else tmp[p2++] = p[i];
    }
    for (int i = l; i <= r; ++i) p[i] = tmp[i];

    solve(l, mid);

    int top = 0;
    for (int i = l; i <= mid; ++i) {
        while (top >= 2 && slope(stk[top - 1], stk[top]) <= slope(stk[top], p[i]) + EPS)
            --top;
        stk[++top] = p[i];
    }
    int ptr = 1;
    for (int i = mid + 1; i <= r; ++i) {
        int id = p[i];
        while (ptr < top && slope(stk[ptr], stk[ptr + 1]) >= K[id]) ++ptr;
        int j = stk[ptr];
        f[id] = max(f[id], A[id] * X[j] + B[id] * Y[j]);
    }

    solve(mid + 1, r);

    int i = l, j = mid + 1, k = l;
    while (i <= mid && j <= r) {
        if (X[p[i]] < X[p[j]] || (fabs(X[p[i]] - X[p[j]]) < EPS && Y[p[i]] < Y[p[j]]))
            tmp[k++] = p[i++];
        else
            tmp[k++] = p[j++];
    }
    while (i <= mid) tmp[k++] = p[i++];
    while (j <= r) tmp[k++] = p[j++];
    for (int t = l; t <= r; ++t) p[t] = tmp[t];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    double S;
    if (!(cin >> n >> S)) return 0;
    A.resize(n + 1); B.resize(n + 1); R.resize(n + 1);
    K.resize(n + 1); X.resize(n + 1); Y.resize(n + 1);
    f.assign(n + 1, 0.0);
    p.resize(n + 1); tmp.resize(n + 1); stk.resize(n + 1);
    f[0] = S;
    for (int i = 1; i <= n; ++i) {
        cin >> A[i] >> B[i] >> R[i];
        K[i] = -A[i] / B[i];
        p[i] = i;
    }
    sort(p.begin() + 1, p.end(), [&](int u, int v) { return K[u] > K[v]; });
    solve(1, n);
    cout << fixed << setprecision(3) << f[n] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("注意归并时若 <code>X</code> 几乎相等需按 <code>Y</code> 升序排列，配合 <code>slope</code> 返回 <code>+INF</code> 可在建上凸壳时把纵坐标更小的旧点自动弹出。")])],
    [P("竞赛用法：当 <code>x<sub>j</sub></code> 与 <code>k<sub>i</sub></code> 皆无单调性且转移方程含浮点数不方便离散化值域时，中序 CDQ 分治是最稳健的 <code>O(n log n)</code> 通用方案。")],
    cover="覆盖：CDQ 分治斜率优化 / 洛谷 P4027",
    tags=["模型：CDQ 分治斜率优化", "O(n log n)", "坑：必须中序递归"],
))

# ================================================================ 主题 3：李超线段树优化斜率 DP
SEC.append(INTRO(
    "李超线段树优化斜率 DP：直接维护一次函数族，零凸包细节",
    what=[P("把含交叉项的转移直接改写为求一组一次函数 <code>L<sub>j</sub>(x) = k<sub>j</sub> x + b<sub>j</sub></code> 在查询点 <code>x = x<sub>i</sub></code> 处的最值：<b>李超线段树</b>把每个节点代表的区间中点处占优的直线永久留在当前节点，只把在左右某一侧可能反超的劣直线继续下传，插入全局直线仅 <code>O(log V)</code>、单点查最值仅 <code>O(log V)</code>。")],
    can=[L([
        "<b>免维护凸包与单调性</b>：完全不在乎斜率 <code>k<sub>j</sub></code> 和查询点 <code>x<sub>i</sub></code> 是否单调，直接在线插入与查询；",
        "<b>代码极短且易与树上合并结合</b>：全长不到 35 行，还支持动态开点与线段树合并解决树形斜率优化 DP；",
        "<b>大坐标通用</b>：若查询点 <code>x<sub>i</sub></code> 范围达 <code>10<sup>12</sup></code> 或为实数，只需离线把全部查询横坐标离散化进数组 <code>xs[1..m]</code>，在下标区间 <code>[1, m]</code> 上建李超树。",
    ])],
    frame=[
        C(r'''// 最小值李超线段树（支持离散化坐标 xs[1..m]）
struct Line { double k, b; };
double eval(const Line& L, int idx) { return L.k * xs[idx] + L.b; }
void insert(int p, int l, int r, Line nw) {
    int m = (l + r) >> 1;
    if (eval(nw, m) < eval(tr[p], m)) swap(tr[p], nw);
    if (l == r) return;
    if (eval(nw, l) < eval(tr[p], l)) insert(p << 1, l, m, nw);
    if (eval(nw, r) < eval(tr[p], r)) insert(p << 1 | 1, m + 1, r, nw);
}
double query(int p, int l, int r, int pos) {
    double res = eval(tr[p], pos);
    if (l == r) return res;
    int m = (l + r) >> 1;
    if (pos <= m) return min(res, query(p << 1, l, m, pos));
    return min(res, query(p << 1 | 1, m + 1, r, pos));
}''', "基本框架：离散化最小值李超线段树"),
        DIAG("compare", cap="四种斜率优化维护手段选型对照（从单调到全无序）",
             left=("单调队列 / 凸包二分", ["单调队列：x、k 双单调，O(n) 常数最小", "凸包二分：x 单调、k 不单调，O(n log n) 代码极短", "两者均无法直接处理 x 不单调情形"]),
             right=("CDQ 分治 / 李超线段树", ["CDQ 分治：x、k 均不单调，离线 O(n log n)，不依赖值域", "李超线段树：x、k 均不单调，在线 O(n log V)，代码最简且可合并", "全局插直线无额外 log，考场容错率最高"])),
    ],
    cover="覆盖：李超线段树优化 DP 与四种手段对比",
    think=[
        ("在李超线段树的 insert 中，为什么只把中点落败的直线向左右两个子区间中『至多一侧』递归，而不会两侧同时递归导致退化为 O(V)？",
         "结论：两条不同直线至多有一个交点，因此在中点落败的一方至多只能在左端点或右端点中的一侧反超。理由：设原直线与新直线在 m 处满足旧优新劣，若在左端点 l 处新直线更优，说明交点必在 [l, m) 内，那么在 m 右侧两条直线已彻底分开，右端点 r 处新直线必定更劣，绝不会进入右子树递归；故每条全局直线至多沿一条根到叶的路径下传 O(log V) 层。常见错路：漏写 l == r 递归出口或对线段区间修改忘记先拆分 O(log V) 个覆盖节点。"),
    ],
))

SEC.append(WALK(
    "用法 · 离散化李超线段树优化 DP：基站建设最小费用",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2497" target="_blank" rel="noopener">洛谷 P2497 [SDOI2012] 基站建设</a> <span class="badge diff">省选/NOI-</span> —— 直线上有 <code>n</code> 个基站按坐标 <code>x<sub>i</sub></code> 升序排列（1 号为移动公司），发射半径 <code>r<sub>i</sub></code>、启动费 <code>v<sub>i</sub></code>；<code>i</code> 从左侧 <code>j</code>（<code>x<sub>j</sub> &lt; x<sub>i</sub></code>）接收信号需令两切地圆外切并支付 <code>&radic;r&prime;<sub>i</sub></code>，求信号传到坐标 <code>m</code> 的最小总费用，保留 3 位小数（<code>n &le; 5 &times; 10<sup>4</sup></code>）。')],
    [("① 两圆外切几何化简与直线构造",
      [C(r'''// 切地两圆外切：(r'_i + r_j)^2 = (r'_i - r_j)^2 + (x_i - x_j)^2
// 化简得 r'_i = (x_i - x_j)^2 / (4 * r_j)，附加费 sqrt(r'_i) = (x_i - x_j) / (2 * sqrt(r_j))
// 故 f[i] = v[i] + min_{j < i} { (1 / (2*sqrt(r_j))) * x_i + (f[j] - x_j / (2*sqrt(r_j))) }
double kj = 1.0 / (2.0 * sqrt((double)r[j]));
double bj = f[j] - kj * (double)x[j];
insert(1, 1, U, {kj, bj});''', "几何化简为一次函数插进李超树")],
      [P("每个已连通基站 <code>j</code> 直接对应一条一次函数 <code>k<sub>j</sub> x + b<sub>j</sub></code>，斜率 <code>k<sub>j</sub></code> 无单调性；对所有 <code>x<sub>i</sub></code> 离散化后插入李超树，查询单点 <code>pos[i]</code> 即得最优前驱。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

static constexpr double INF = 1e30;

struct Line {
    double k, b;
};

vector<double> xs;
vector<Line> tr;

inline double eval(const Line& L, int idx) {
    return L.k * xs[idx] + L.b;
}

void insert(int p, int l, int r, Line nw) {
    int m = (l + r) >> 1;
    if (eval(nw, m) < eval(tr[p], m)) swap(tr[p], nw);
    if (l == r) return;
    if (eval(nw, l) < eval(tr[p], l)) insert(p << 1, l, m, nw);
    else if (eval(nw, r) < eval(tr[p], r)) insert(p << 1 | 1, m + 1, r, nw);
}

double query(int p, int l, int r, int pos) {
    double res = eval(tr[p], pos);
    if (l == r) return res;
    int m = (l + r) >> 1;
    if (pos <= m) return min(res, query(p << 1, l, m, pos));
    return min(res, query(p << 1 | 1, m + 1, r, pos));
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long mPos;
    if (!(cin >> n >> mPos)) return 0;
    vector<long long> x(n + 1), r(n + 1), v(n + 1);
    xs.assign(1, 0.0); // 1-indexed 占位，使下标严格对齐 [1, U]
    xs.reserve(n + 1);
    for (int i = 1; i <= n; ++i) {
        cin >> x[i] >> r[i] >> v[i];
        xs.push_back((double)x[i]);
    }
    sort(xs.begin() + 1, xs.end());
    xs.erase(unique(xs.begin() + 1, xs.end()), xs.end());
    int U = int(xs.size()) - 1;
    tr.assign(4 * U + 4, {0.0, INF});

    vector<double> f(n + 1, INF);
    f[1] = (double)v[1];
    auto add_line = [&](int j) {
        if (f[j] >= INF / 2) return;
        double kj = 1.0 / (2.0 * sqrt((double)r[j]));
        double bj = f[j] - kj * (double)x[j];
        insert(1, 1, U, {kj, bj});
    };
    int cur = 1;
    while (cur <= n) {
        int nxt = cur;
        while (nxt <= n && x[nxt] == x[cur]) ++nxt;
        if (cur > 1) {
            int pos = int(lower_bound(xs.begin() + 1, xs.end(), (double)x[cur]) - xs.begin());
            double best = query(1, 1, U, pos);
            for (int i = cur; i < nxt; ++i)
                f[i] = best + (double)v[i];
        }
        for (int i = cur; i < nxt; ++i) add_line(i);
        cur = nxt;
    }
    double ans = INF;
    for (int i = 1; i <= n; ++i)
        if (x[i] + r[i] >= mPos) ans = min(ans, f[i]);
    cout << fixed << setprecision(3) << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("按相同坐标 <code>x</code> 成批先查后插，严格满足「只能从 <code>x<sub>j</sub> &lt; x<sub>i</sub></code> 接收信号」的题意；<code>xs</code> 在 0 号位占位，确保离散化下标 <code>pos</code> 与李超线段树根区间 <code>[1, U]</code> 严格 1-based 对齐，总时间 <code>O(n log n)</code>。")])],
    [P("竞赛用法：当斜率优化能直接写成 <code>min/max(k<sub>j</sub> x<sub>i</sub> + b<sub>j</sub>)</code> 且 <code>x<sub>i</sub></code> 已知离线时，离散化 + 李超线段树通常比 CDQ 分治更短、更快写出。")],
    cover="覆盖：李超线段树优化 DP / 洛谷 P2497",
    tags=["模型：李超线段树优化 DP", "O(n log n)", "坑：离散化下标对齐"],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（凸包二分漏掉端点或越界）：</b>右边界写成 <code>t - 1</code> 会漏选队尾 <code>q[t]</code>；写成 <code>l &le; r</code> 会在 <code>m == t</code> 时访问 <code>q[t + 1]</code> 越界。",
    "<b>错 2（CDQ 分治未用中序遍历）：</b>先递归完右半边再做左更新右，导致右半边内部转移读取到尚未更新的残缺 DP 值。",
    "<b>错 3（李超树节点初值未设哨兵直线）：</b>最小值李超树节点必须初始化为 <code>{0, +INF}</code>（最大值设为 <code>{0, -INF}</code>），若默认初始化为 <code>{0, 0}</code> 会把所有正截距直线全部挡掉。",
    "<b>错 4（离散化 0-based 与 1-based 混用）：</b>把 <code>lower_bound - xs.begin()</code>（范围 <code>0..U - 1</code>）直接传给建在 <code>[1, U]</code> 上的李超树，会导致所有查询左偏一格甚至越界。",
]))

SEC.append(REPRO(
    "分别用「凸包二分」「CDQ 分治」「李超线段树」三种方式独立实现同一道随机生成的斜率优化 DP，并对拍 1000 组检验结果完全一致。",
    "测一测当数据规模 n = 10^5 时，三种写法在本地开启 -O2 后的运行耗时与内存占用，感受常数差异。",
))

M = MATH("数学补给：CDQ 分治与李超线段树的复杂度精算", [
    P("在 CDQ 分治中，若每层都调用 <code>std::sort</code> 按 <code>x</code> 或 <code>K</code> 排序，递归式为 <code>T(n) = 2 T(n / 2) + O(n log n)</code>，主定理给出 <code>O(n log<sup>2</sup> n)</code>；而采用「入口预排一次 <code>K</code> + 层内线性拆分 + 层尾归并 <code>x</code>」后，递推式变为 <code>T(n) = 2 T(n / 2) + O(n)</code>，直接落回严格 <code>O(n log n)</code>。"),
    P("李超线段树在全局插入直线时，每次调用至多向单侧递归 1 次，单次插线 <code>O(log V)</code>、单点查询 <code>O(log V)</code>；若需树上李超线段树合并（如挑战 2），每次把节点 <code>v</code> 合并进 <code>u</code> 会把 <code>v</code> 节点的直线重新插入 <code>u</code> 所在区间，由于每条直线每下沉一层深度加 1 且总树高 <code>log V</code>，均摊势能保证总插入深度不超过 <code>O(n log V)</code>，全树合并总复杂度仍为 <code>O(n log V)</code>。"),
])

CHECK = [
    "看到任意斜率优化 DP 方程，能在 30 秒内判断该选单调队列、凸包二分、CDQ 分治还是李超线段树。",
    "能独立写出不依赖平衡树的中序 O(n log n) CDQ 分治维护凸包代码。",
    "能默写 30 行值域/离散化李超线段树，以及支持树形斜率优化的动态开点李超树合并。",
]

CH1 = CH(
    "[CEOI 2017] Building Bridges", "P4655", "省选/NOI-", "https://www.luogu.com.cn/problem/P4655",
    [P("有 <code>n</code> 根柱子，高度 <code>h<sub>1..n</sub></code>，拆除代价 <code>w<sub>1..n</sub></code>（<code>w<sub>i</sub></code> 可负）。需建若干座桥把 1 号与 <code>n</code> 号柱连通，在 <code>j</code> 与 <code>i</code> 间建桥费用为 <code>(h<sub>i</sub> - h<sub>j</sub>)<sup>2</sup></code>，未连桥的柱子必须全部拆除，求最小总代价（<code>2 &le; n &le; 10<sup>5</sup></code>，<code>0 &le; h<sub>i</sub> &le; 10<sup>6</sup></code>，<code>|w<sub>i</sub>| &le; 10<sup>7</sup></code>）。")],
    sample="输入：\n6\n3 8 7 1 6 6\n0 -1 9 1 2 0\n\n输出：\n17",
    hint=[
        "设总拆除代价 sw[n] = sum(w_1..w_n)，保留柱子等价于在总拆除代价里减去它的 w_i，从而把拆柱子费用折成前缀和差值。",
        "展开 (h_i - h_j)^2 后 h_j 与 h_i 均不单调，但值域 h_i 在 [0, 10^6] 之间，极其适合直接上值域李超线段树！",
    ],
    idea=[
        "<b>化简方程</b>：记前缀和 sw[i] = sum(w_1..w_i)，f[i] 为连通 1..i 且保留第 i 根柱子时的最小总代价（已计入 1..i 中间所有被拆柱子的代价），初值 f[1] = 0。转移：f[i] = min_{1 <= j < i} { f[j] + (h[i] - h[j])^2 + sw[i - 1] - sw[j] }。",
        "<b>写成一次函数</b>：展开得 f[i] = h[i]^2 + sw[i - 1] + min_{j < i} { (-2 * h[j]) * h[i] + (f[j] + h[j]^2 - sw[j]) }。",
        "<b>值域李超线段树</b>：每个决策 j 对应直线 k_j = -2 * h[j]、b_j = f[j] + h[j]^2 - sw[j]；在值域 [0, 10^6] 上建最小值李超线段树，每次先查 h[i] 处最小值算出 f[i]，再插入直线 j = i。总时间 O(n log H)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

static constexpr int MAXH = 1000000;
static constexpr long long INF = 4e18;

struct Line {
    long long k, b;
    long long eval(long long x) const { return k * x + b; }
};

Line tr[4 * (MAXH + 5)];
bool has[4 * (MAXH + 5)];

void insert(int p, int l, int r, Line nw) {
    if (!has[p]) {
        has[p] = true;
        tr[p] = nw;
        return;
    }
    int m = (l + r) >> 1;
    if (nw.eval(m) < tr[p].eval(m)) swap(tr[p], nw);
    if (l == r) return;
    if (nw.eval(l) < tr[p].eval(l)) insert(p << 1, l, m, nw);
    else if (nw.eval(r) < tr[p].eval(r)) insert(p << 1 | 1, m + 1, r, nw);
}

long long query(int p, int l, int r, int x) {
    long long res = has[p] ? tr[p].eval(x) : INF;
    if (l == r) return res;
    int m = (l + r) >> 1;
    if (x <= m) return min(res, query(p << 1, l, m, x));
    return min(res, query(p << 1 | 1, m + 1, r, x));
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<long long> h(n + 1), w(n + 1), sw(n + 1, 0), f(n + 1, 0);
    for (int i = 1; i <= n; ++i) cin >> h[i];
    for (int i = 1; i <= n; ++i) {
        cin >> w[i];
        sw[i] = sw[i - 1] + w[i];
    }
    f[1] = 0;
    insert(1, 0, MAXH, {-2 * h[1], f[1] + h[1] * h[1] - sw[1]});
    for (int i = 2; i <= n; ++i) {
        long long best = query(1, 0, MAXH, (int)h[i]);
        f[i] = h[i] * h[i] + sw[i - 1] + best;
        insert(1, 0, MAXH, {-2 * h[i], f[i] + h[i] * h[i] - sw[i]});
    }
    cout << f[n] << '\n';
    return 0;
}''',
    explain=[
        ("bool has[...] 标记空节点", "避免给空节点填 {0, INF} 后在 eval 时参与溢出判断，空节点直接接管新直线返回。"),
        ("insert(1, 0, MAXH, ...)", "注意题目允许 h_i = 0，因此值域左端点必须从 0 开始而非 1。"),
    ],
    pitfalls=[
        "值域左端点写成 1 导致 h_i = 0 时越界或漏查。",
        "转移中漏写 f[1] = 0 对应的初始直线插入，或把 sw[i - 1] - sw[j] 错写成 sw[i] - sw[j]（多算了保留柱子 i 的拆除费）。",
    ],
)

CH2 = CH(
    "Escape Through Leaf", "CF932F", "省选/NOI-", "https://www.luogu.com.cn/problem/CF932F",
    [P("（Codeforces 英文真题）给定一棵以 <code>1</code> 为根的 <code>n</code> 个节点有根树，每个节点有权值 <code>a<sub>i</sub>, b<sub>i</sub></code>。每次可从节点 <code>u</code> 跳到其子树内任意不同节点 <code>v</code>，花费为 <code>a<sub>u</sub> &times; b<sub>v</sub></code>。求每个节点跳到任意叶子节点的最小总花费（叶子本身为 <code>0</code>；根节点即使度数为 1 也不算叶子）。数据范围：<code>2 &le; n &le; 10<sup>5</sup></code>，<code>-10<sup>5</sup> &le; a<sub>i</sub>, b<sub>i</sub> &le; 10<sup>5</sup></code>。")],
    sample="输入：\n3\n2 10 -1\n7 -7 5\n2 3\n2 1\n\n输出：\n10 50 0",
    hint=[
        "写出树形 DP 转移：对非叶子 u，dp[u] = min_{v in sub(u), v != u} { b[v] * a[u] + dp[v] }，每个子树节点 v 恰好贡献一条直线 y = b[v] * x + dp[v]。",
        "对每个子树维护一棵动态开点李超线段树（值域 [-10^5, 10^5]），DFS 回溯时把所有儿子的李超树合并到父节点上！",
    ],
    idea=[
        "<b>树上斜率优化</b>：节点 u 的最优跳跃目标 v 分布在 u 的整个子树中，转移式 dp[u] = min(b[v] * a[u] + dp[v]) 本质是在子树直线集合里查询 x = a[u] 的最小值。",
        "<b>动态开点李超线段树合并</b>：为每个节点 u 开一棵动态开点李超树 rt[u]（值域 [-10^5, 10^5]）。DFS 先遍历全部儿子 c，将 rt[c] 合并入 rt[u]：合并两节点 p, q 时若某侧为空直接返回另一侧，否则递归合并左右子树并把 tr[q] 插入 p 节点所在区间。",
        "<b>复杂度</b>：合并完所有儿子后，若 u 非叶子则查询 a[u] 处最小值得到 dp[u]；最后把直线 (b[u], dp[u]) 插入 rt[u]。势能分析保证全树总复杂度 O(n log V)，空间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

static constexpr int LMIN = -100000;
static constexpr int LMAX = 100000;
static constexpr long long INF = 4e18;

struct Line {
    long long k, b;
    long long eval(long long x) const { return k * x + b; }
};

struct Node {
    int ls = 0, rs = 0;
    Line ln{0, INF};
};

vector<Node> tr;
vector<vector<int>> adj;
vector<long long> a, b, dp;
vector<int> rt;

int new_node(const Line& ln) {
    tr.push_back({0, 0, ln});
    return int(tr.size()) - 1;
}

int insert(int p, int l, int r, Line nw) {
    if (!p) return new_node(nw);
    int m = (l + r) >> 1;
    if (nw.eval(m) < tr[p].ln.eval(m)) swap(tr[p].ln, nw);
    if (l == r) return p;
    if (nw.eval(l) < tr[p].ln.eval(l)) {
        int c = insert(tr[p].ls, l, m, nw);
        tr[p].ls = c;
    } else if (nw.eval(r) < tr[p].ln.eval(r)) {
        int c = insert(tr[p].rs, m + 1, r, nw);
        tr[p].rs = c;
    }
    return p;
}

int merge_tree(int p, int q, int l, int r) {
    if (!p || !q) return p | q;
    if (l == r) {
        if (tr[q].ln.eval(l) < tr[p].ln.eval(l)) tr[p].ln = tr[q].ln;
        return p;
    }
    int m = (l + r) >> 1;
    int lc = merge_tree(tr[p].ls, tr[q].ls, l, m);
    int rc = merge_tree(tr[p].rs, tr[q].rs, m + 1, r);
    tr[p].ls = lc;
    tr[p].rs = rc;
    Line qln = tr[q].ln;
    return insert(p, l, r, qln);
}

long long query(int p, int l, int r, int x) {
    if (!p) return INF;
    long long res = tr[p].ln.eval(x);
    if (l == r) return res;
    int m = (l + r) >> 1;
    if (x <= m) return min(res, query(tr[p].ls, l, m, x));
    return min(res, query(tr[p].rs, m + 1, r, x));
}

void dfs(int u, int fa) {
    bool is_leaf = true;
    for (int v : adj[u]) {
        if (v == fa) continue;
        is_leaf = false;
        dfs(v, u);
        rt[u] = merge_tree(rt[u], rt[v], LMIN, LMAX);
    }
    dp[u] = is_leaf ? 0 : query(rt[u], LMIN, LMAX, (int)a[u]);
    rt[u] = insert(rt[u], LMIN, LMAX, {b[u], dp[u]});
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    a.resize(n + 1); b.resize(n + 1); dp.assign(n + 1, 0);
    adj.assign(n + 1, {}); rt.assign(n + 1, 0);
    tr.reserve(n * 4);
    tr.push_back(Node{}); // 0 号空节点占位
    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = 1; i <= n; ++i) cin >> b[i];
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    dfs(1, 0);
    for (int i = 1; i <= n; ++i) {
        if (i > 1) cout << ' ';
        cout << dp[i];
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("int m = (l + r) >> 1;", "算术右移在负区间 [-100000, 100000] 下严格向下取整（如 (-1) >> 1 == -1），保证 [l, m] 与 [m + 1, r] 永不死循环，切忌用 (l + r) / 2。"),
        ("int c = insert(tr[p].ls, ...); tr[p].ls = c;", "先用局部变量接收新节点下标再写回 tr[p]，避免 vector 动态扩容导致对 tr[p].ls 的引用悬空。"),
    ],
    pitfalls=[
        "在含负坐标的值域 [-10^5, 10^5] 中写 (l + r) / 2，C++ 向零取整会使 [-1, 0] 算出 m = 0 导致无限递归栈溢出，必须用 (l + r) >> 1。",
        "用 vector<Node> 存动态开点树且传入 tr[p].ls 的引用，若 push_back 触发扩容会使引用悬空崩溃；要么改为静态数组，要么在 insert 中先用局部 int 接返回值再赋值。",
    ],
)

LESSONS = [LESSON(
    136, "DP 优化（四）：斜率优化进阶（二分、CDQ 与李超线段树）",
    "突破单调队列的双单调限制，系统掌握凸包二分、中序 O(n log n) CDQ 分治与李超线段树（含离散化与树上合并），覆盖全部斜率优化场景。",
    85, ["斜率优化", "CDQ 分治", "李超线段树"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 李超线段树与斜率优化", "OI Wiki · CDQ 分治优化 DP"],
)]
