# -*- coding: utf-8 -*-
"""第 135 节 · DP 优化（三）：斜率优化（单调队列与凸包维护）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("单调队列优化要求转移方程中与当前状态 <code>i</code> 和决策点 <code>j</code> 有关的项完全分离；一旦转移式里出现 <code>k<sub>i</sub> &middot; x<sub>j</sub></code> 这样的二次交叉乘积项（例如分段代价含平方 <code>(s<sub>i</sub> - s<sub>j</sub>)<sup>2</sup></code>），单调队列无法直接比较两个决策的静态优劣。本节讲解如何把交叉项转移改写为平面直线截距最值问题，在横坐标与斜率双单调时用单调队列维护凸壳，将 <code>O(n<sup>2</sup>)</code> 降为 <code>O(n)</code>。"))
SEC.append(Q("斜率优化的几何本质：把每个前驱决策 j 变成平面上的点 (x_j, y_j)，当前转移就是用一条斜率为 k_i 的直线去切点集，求最小或最大截距。"))

# ================================================================ 主题 1：下凸壳与最小化斜率优化
SEC.append(INTRO(
    "斜率优化（下凸壳）：把最小化交叉项转移转化为下凸包切线",
    what=[P("将 1D/1D 转移方程整理为标准直线形式 <code>y<sub>j</sub> = k<sub>i</sub> x<sub>j</sub> + b<sub>i</sub></code>，其中 <code>x<sub>j</sub>, y<sub>j</sub></code> 仅依赖旧决策 <code>j</code>，<code>k<sub>i</sub></code> 仅依赖当前状态 <code>i</code>，而截距 <code>b<sub>i</sub></code> 包含待求的 <code>f<sub>i</sub></code>。求 <code>f<sub>i</sub></code> 最小值等价于找一点 <code>(x<sub>j</sub>, y<sub>j</sub>)</code> 使直线截距 <code>b<sub>i</sub> = y<sub>j</sub> - k<sub>i</sub> x<sub>j</sub></code> 最小，最优决策必然落在点集的<b>下凸壳</b>上。")],
    can=[L([
        "<b>均摊线性加速</b>：当决策横坐标 <code>x<sub>j</sub></code> 单调递增、查询斜率 <code>k<sub>i</sub></code> 单调递增时，单调队列维护下凸壳可把 <code>O(n<sup>2</sup>)</code> 压至 <code>O(n)</code>；",
        "<b>消除浮点误差</b>：用 <code>__int128</code> 整数交叉乘替代斜率除法，彻底避开 <code>double</code> 精度丢失与分母为零；",
        "<b>适用边界</b>：要求 <code>x<sub>j</sub></code> 与 <code>k<sub>i</sub></code> 同时单调；若任一不单调，需升级到下一节的二分、CDQ 分治或李超线段树。",
    ])],
    frame=[
        C(r'''// 下凸壳单调队列最小化骨架（x_j 严格增、k_i 递增）
auto X = [&](int j) -> long long { return s[j]; };
auto Y = [&](int j) -> long long { return f[j] + s[j] * s[j]; };
int h = 0, t = 0;
q[0] = 0; // 必须先插入 0 号初始决策
for (int i = 1; i <= n; ++i) {
    long long k = 2 * (s[i] - L);
    while (h < t && (Y(q[h + 1]) - Y(q[h])) <= (__int128)k * (X(q[h + 1]) - X(q[h]))) ++h;
    int j = q[h];
    f[i] = f[j] + (s[i] - s[j] - L) * (s[i] - s[j] - L);
    while (h < t && (__int128)(Y(q[t]) - Y(q[t - 1])) * (X(i) - X(q[t]))
                 >= (__int128)(Y(i) - Y(q[t])) * (X(q[t]) - X(q[t - 1]))) --t;
    q[++t] = i;
}''', "基本框架：下凸壳单调队列 + __int128 交叉乘"),
        T(["核心角色", "符号定义", "队列操作判定（x_j 严格增）"], [
            ["候选点", "<code>P<sub>j</sub> = (x<sub>j</sub>, y<sub>j</sub>)</code>", "下凸壳相邻线段斜率严格递增"],
            ["弹队头（找最优）", "<code>slope(q[h], q[h+1]) &le; k<sub>i</sub></code>", "<code>k<sub>i</sub></code> 递增，<code>q[h]</code> 此后永远劣于 <code>q[h+1]</code>"],
            ["弹队尾（保下凸）", "<code>slope(q[t-1], q[t]) &ge; slope(q[t], i)</code>", "<code>q[t]</code> 凹在弦上方，永不可能成为切点"],
        ]),
        DIAG("queue", cap="下凸壳单调队列维护示意：相邻斜率递增，队头小于 k_i 时弹出，队尾破坏下凸时弹出",
             items=["j=0 (0,0)", "j=2 (5,16)", "j=4 (9,52)", "j=5 (11,88)"],
             head=1, tail=3, hl=[1],
             label=("队头最优", "队尾入点"),
             note="slope(0,2)=3.2 <= k_i=6 故 j=0 已从队头弹出；当前队头 j=2 满足 slope(2,4)=9.0 > 6，即为最优切点"),
    ],
    cover="覆盖：斜率优化几何模型、下凸壳骨架与队列示意",
    think=[
        ("如果点 B 严格位于点 A 和点 C 连线的上方（即 slope(A, B) >= slope(B, C)），为什么在求最小截距时可以永久删除 B？",
         "结论：无论后续查询斜率 k_i 取什么实数，B 的截距都不可能严格优于 A 和 C 中的较小者。理由：若 k_i <= slope(A, B)，则 y_A - k_i x_A <= y_B - k_i x_B，A 更优；若 k_i > slope(A, B) >= slope(B, C)，则 y_C - k_i x_C < y_B - k_i x_B，C 严格更优。因此 B 在任何斜率下都被夹死，永久出队不影响最优性。常见错路：只凭直觉保留所有后缀点而不维护凸性。"),
    ],
))

SEC.append(DERIVE(
    "玩具装箱方程化直线与 __int128 交叉乘推导",
    [P("问题：把 <code>n</code> 个玩具分成若干连续段，第 <code>[j + 1, i]</code> 段长度为 <code>len = (i - j - 1) + &sum;<sub>t=j+1</sub><sup>i</sup> C<sub>t</sub></code>，制作费用 <code>(len - L)<sup>2</sup></code>（<code>n &le; 5 &times; 10<sup>4</sup></code>，<code>C<sub>i</sub>, L &le; 10<sup>7</sup></code>）。朴素 <code>f[i] = min<sub>j &lt; i</sub> { f[j] + (len - L)<sup>2</sup> }</code> 为 <code>O(n<sup>2</sup>)</code> 超时。")],
    [("① 前缀和化简并分离交叉项",
      [P("令 <code>s<sub>i</sub> = i + &sum;<sub>t=1</sub><sup>i</sup> C<sub>t</sub></code>，<code>L' = L + 1</code>，则 <code>len - L = s<sub>i</sub> - s<sub>j</sub> - L'</code>。再令 <code>a<sub>i</sub> = s<sub>i</sub> - L'</code>，展开平方得：<code>f[i] = a<sub>i</sub><sup>2</sup> + (f[j] + s<sub>j</sub><sup>2</sup>) - 2 a<sub>i</sub> s<sub>j</sub></code>。移项写成 <code>y<sub>j</sub> = k<sub>i</sub> x<sub>j</sub> + b<sub>i</sub></code>：取 <code>x<sub>j</sub> = s<sub>j</sub></code>、<code>y<sub>j</sub> = f[j] + s<sub>j</sub><sup>2</sup></code>、<code>k<sub>i</sub> = 2 a<sub>i</sub></code>，最小化 <code>f[i]</code> 即最小化截距 <code>f[i] - a<sub>i</sub><sup>2</sup></code>。")],
      [P("验证：因为 <code>C<sub>i</sub> &ge; 1</code>，故 <code>s<sub>i</sub></code> 严格递增，从而 <code>x<sub>j</sub> = s<sub>j</sub></code> 与 <code>k<sub>i</sub> = 2(s<sub>i</sub> - L')</code> 同步严格递增，满足单调队列维护下凸壳的全部前提。")]),
     ("② 推导弹队头与弹队尾的等价不等式",
      [P("对于任意 <code>j<sub>1</sub> &lt; j<sub>2</sub></code>（<code>x<sub>j1</sub> &lt; x<sub>j2</sub></code>），<code>j<sub>2</sub></code> 不劣于 <code>j<sub>1</sub></code> 当且仅当 <code>y<sub>j2</sub> - k<sub>i</sub> x<sub>j2</sub> &le; y<sub>j1</sub> - k<sub>i</sub> x<sub>j1</sub></code>，化简得 <code>(y<sub>j2</sub> - y<sub>j1</sub>) / (x<sub>j2</sub> - x<sub>j1</sub>) &le; k<sub>i</sub></code>。因为 <code>k<sub>i</sub></code> 递增，队头一旦满足此式就永久劣于次队头，直接 <code>++h</code>；插入 <code>i</code> 前若 <code>slope(q[t-1], q[t]) &ge; slope(q[t], i)</code>，直接 <code>--t</code>。")],
      [P("验证：取 <code>n = 2, L = 2, C = [1, 1]</code>，则 <code>L' = 3</code>，<code>s = [0, 2, 4]</code>。<code>j = 0</code> 对应 <code>(0, 0)</code>；<code>i = 1</code> 时 <code>k<sub>1</sub> = -2</code>，<code>f[1] = (2-3)<sup>2</sup> = 1</code>，点 <code>(2, 5)</code> 入队；<code>i = 2</code> 时 <code>k<sub>2</sub> = 2</code>，<code>slope(0, 1) = 2.5 &gt; 2</code> 不弹队头，选 <code>j = 0</code> 得 <code>f[2] = (4-3)<sup>2</sup> = 1</code>，确优于分两段 <code>1 + 1 = 2</code>。")]),
     ("③ 消除浮点误差：__int128 整数交叉乘",
      [P("本题 <code>s<sub>i</sub></code> 可达 <code>10<sup>9</sup></code>，<code>y<sub>j</sub></code> 可达 <code>10<sup>18</sup></code>，超过 <code>double</code> 53 位有效尾数（约 <code>9 &times; 10<sup>15</sup></code>），用浮点除算斜率会直接丢失末位精度导致 WA。因为分母 <code>x<sub>b</sub> - x<sub>a</sub> &gt; 0</code> 恒正，两边同乘分母不改不等号方向，改写为 <code>(__int128)(Y(b) - Y(a)) * (X(c) - X(b)) &gt;= (__int128)(Y(c) - Y(b)) * (X(b) - X(a))</code>，绝对精确且无除零风险。")],
      [P("验证：<code>y</code> 差值最大 <code>10<sup>18</sup></code>、<code>x</code> 差值最大 <code>10<sup>9</sup></code>，两者乘积最大 <code>10<sup>27</sup></code>，完全落在 <code>__int128</code> 上限 <code>1.7 &times; 10<sup>38</sup></code> 内。")])],
    [P("结论：前缀和吸收常数 <code>+1</code>、单调队列维护下凸壳、<code>__int128</code> 交叉乘比较斜率，可将玩具装箱稳定压到严格 <code>O(n)</code>。"),
     DIAG("compare", cap="浮点斜率除法 vs __int128 整数交叉乘对比",
          left=("double / long double 斜率除法", ["y_j 可达 10^18，double 尾数仅 53 位必丢精度", "当存在 x_a == x_b 时除法直接产生 NaN / inf", "常数受浮点除法拖慢"]),
          right=("__int128 交叉乘（推荐）", ["全整数运算零舍入误差，上限 1.7×10^38 够用", "只要确认分母正负即可安全去分母（负分母记得反向）", "完全规避除零，竞赛稳定性最高"]))],
    cover="覆盖：展开分离交叉项 / 凸壳不等式 / __int128 交叉乘",
    think=[
        ("在交叉乘去分母时，如果某道题的横坐标 x_j 是单调递减的（即 X(b) - X(a) < 0），还能照抄上面的大于等于号吗？",
         "结论：绝不能照抄，必须按分母符号变号！理由：不等式两边同乘负数要反转不等号；更稳妥的做法是统一把 x_j 取负号（令 x'_j = -x_j，同时 k'_i = -k_i）使横坐标变成单调递增，再套用固定正分母的交叉乘模板，避免现场推导时漏翻一次符号。常见错路：分母为负却直接照搬正分母的交叉乘方向导致整条凸包反着弹。"),
    ],
))

SEC.append(WALK(
    "下凸壳斜率优化落地：玩具装箱最小费用",
    [P('例题 · [HNOI2008] 玩具装箱 · <a href="https://www.luogu.com.cn/problem/P3195" target="_blank" rel="noopener">洛谷 P3195</a> <span class="badge diff">提高+/省选-</span> —— <code>n</code> 个玩具顺序分成若干连续段，段 <code>[j + 1, i]</code> 费用为 <code>(i - j - 1 + &sum; C<sub>k</sub> - L)<sup>2</sup></code>，求总费用最小值（<code>n &le; 5 &times; 10<sup>4</sup></code>，<code>C<sub>i</sub>, L &le; 10<sup>7</sup></code>，<code>&sum; C<sub>i</sub> &le; 10<sup>9</sup></code>）。')],
    [("① 预处理偏移前缀和与坐标函数",
      [C(r'''vector<long long> s(n + 1, 0), f(n + 1, 0);
for (int i = 1; i <= n; ++i) {
    long long c; cin >> c;
    s[i] = s[i - 1] + c + 1;
}
long long Lp = L + 1;
auto X = [&](int j) -> long long { return s[j]; };
auto Y = [&](int j) -> long long { return f[j] + s[j] * s[j]; };''', "前缀和吸收 +1 与坐标封装"),
       DIAG("flow", cap="斜率优化单调队列主循环执行流程", items=[
           "预处理 s[i] = s[i-1] + C[i] + 1，队中预放 0 号决策",
           {"c": "k = 2 * (s[i] - Lp);", "t": "计算当前查询斜率 k_i"},
           {"q": "h < t 且 slope(q[h], q[h+1]) <= k ?", "yes": "弹出队头 ++h，继续检查", "no": "队头 q[h] 即最优决策 j"},
           {"c": "f[i] = f[j] + (s[i] - s[j] - Lp)^2;", "t": "O(1) 计算状态 f[i]"},
           {"q": "h < t 且 slope(q[t-1], q[t]) >= slope(q[t], i) ?", "yes": "弹出队尾 --t 维护下凸", "no": "q[++t] = i 入队并进入下一个 i"},
       ])],
      [P("把 <code>+1</code> 提前并入 <code>s[i]</code> 并把 <code>L</code> 改成 <code>L + 1</code>，方程里不再出现杂乱的 <code>i - j - 1</code>，公式更短且不易抄错符号。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long L;
    if (!(cin >> n >> L)) return 0;
    vector<long long> s(n + 1, 0), f(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        long long c;
        cin >> c;
        s[i] = s[i - 1] + c + 1;
    }
    long long Lp = L + 1;
    auto X = [&](int j) -> long long { return s[j]; };
    auto Y = [&](int j) -> long long { return f[j] + s[j] * s[j]; };

    vector<int> q(n + 1);
    int h = 0, t = 0;
    q[0] = 0;
    for (int i = 1; i <= n; ++i) {
        long long k = 2 * (s[i] - Lp);
        while (h < t && (__int128)(Y(q[h + 1]) - Y(q[h]))
                     <= (__int128)k * (X(q[h + 1]) - X(q[h]))) {
            ++h;
        }
        int j = q[h];
        long long d = s[i] - s[j] - Lp;
        f[i] = f[j] + d * d;
        while (h < t && (__int128)(Y(q[t]) - Y(q[t - 1])) * (X(i) - X(q[t]))
                     >= (__int128)(Y(i) - Y(q[t])) * (X(q[t]) - X(q[t - 1]))) {
            --t;
        }
        q[++t] = i;
    }
    cout << f[n] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("每个点最多入队一次、出队一次，时间严格 <code>O(n)</code>，空间 <code>O(n)</code>。计算 <code>f[i]</code> 时直接套回原式 <code>f[j] + d * d</code>，避免从直线截距反推时漏掉常数项。")])],
    [P("竞赛用法：见到含 <code>(s<sub>i</sub> - s<sub>j</sub> - C)<sup>2</sup></code> 的最小化分段 DP，先验证 <code>s<sub>i</sub></code> 是否单调，然后直接套「初始化 0 入队 &rarr; 弹队头 &rarr; 原式算 f[i] &rarr; 弹队尾入队」四步模板。")],
    cover="覆盖：洛谷 P3195 / 下凸壳斜率优化落地",
    tags=["模型：下凸壳斜率优化", "O(n)", "坑：__int128 交叉乘"],
    think=[
        ("为什么在算出最优决策 j = q[h] 后，强烈建议直接代回原 DP 转移式算 f[i]，而不是用 y_j - k_i x_j + a_i^2 反算？",
         "结论：直接代回原式能有效避免化简漏项和中间平方溢出。理由：化直线方程时常把常数项、一次项与交叉项来回移项，容易丢掉负号或遗漏 +c 项；用凸包只负责『选出最优下标 j』，算值阶段直接带入原始题意公式，既清晰可读又减少中间项超出 long long 的风险。常见错路：反推截距时把 -a_i^2 与 +a_i^2 写反导致整题全错。"),
    ],
))

# ================================================================ 主题 2：最大化与上凸壳
SEC.append(INTRO(
    "最大化与上凸壳：求最大截距时如何零死记推出不等号方向",
    what=[P("当转移目标是求<b>最大值</b> <code>f[i] = max { &hellip; }</code>（常见于二次项系数 <code>a &lt; 0</code> 的收益最大化分段 DP），整理成 <code>y<sub>j</sub> - k<sub>i</sub> x<sub>j</sub></code> 最大化时，最优切点位于点集的<b>上凸壳</b>（相邻线段斜率严格递减）。")],
    can=[L([
        "<b>统一推导法</b>：不必背诵四套符号组合，只需固定 <code>x<sub>j2</sub> &gt; x<sub>j1</sub></code>，现场写出「<code>j<sub>2</sub></code> 优于 <code>j<sub>1</sub></code>」的一行不等式即可同时确定弹头与弹尾方向；",
        "<b>覆盖负斜率单调递减场景</b>：当 <code>a &lt; 0</code> 且 <code>s<sub>i</sub></code> 递增时，查询斜率 <code>k<sub>i</sub> = 2a s<sub>i</sub></code> 单调递减，与上凸壳相邻斜率递减完美匹配。",
    ])],
    frame=[
        C(r'''// 上凸壳最大化的统一现场推导法（x_j 严格递增，k_i 递减）：
// 目标：最大化 b = y_j - k_i * x_j
// j2 不劣于 j1  <=>  y_j2 - k_i * x_j2 >= y_j1 - k_i * x_j1
//               <=>  (y_j2 - y_j1) / (x_j2 - x_j1) >= k_i
// 因为 k_i 递减，一旦满足 >= k_i 则永久成立 => 弹队头！
// 队尾需保斜率严格递减，故 slope(t-1, t) <= slope(t, i) 时 => 弹队尾！''', "基本框架：上凸壳方向现场推导"),
        T(["优化目标", "凸壳形态", "斜率要求（x 增）", "弹队头条件", "弹队尾条件"], [
            ["最小化截距", "下凸壳（斜率递增）", "<code>k<sub>i</sub></code> 单调递增", "<code>slope(h, h+1) &le; k<sub>i</sub></code>", "<code>slope(t-1, t) &ge; slope(t, i)</code>"],
            ["最大化截距", "上凸壳（斜率递减）", "<code>k<sub>i</sub></code> 单调递减", "<code>slope(h, h+1) &ge; k<sub>i</sub></code>", "<code>slope(t-1, t) &le; slope(t, i)</code>"],
        ]),
    ],
    cover="覆盖：上凸壳最大化 / 上下凸壳速查表",
    think=[
        ("如果一道最大化题目的转移式展开后，x_j 单调递增，但算出的查询斜率 k_i 也是单调递增（而不是递减）的，还能用单调队列弹队头吗？",
         "结论：不能直接弹队头！理由：求最大截距需要维护上凸壳（队列内相邻斜率递减），当 k_i 递增时，最优切点会沿上凸壳从右往左移动（而不是从左往右），队头弹掉的点以后可能重新变优；此时应改维护单调栈从队尾弹点，或在凸包上二分查找切点。常见错路：看到 x 和 k 都单调就直接套单调队列，忽略了单调方向是否与凸壳开口匹配。"),
    ],
))

SEC.append(WALK(
    "用法 · 上凸壳斜率优化：特别行动队最大修正战斗力",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3628" target="_blank" rel="noopener">洛谷 P3628 [APIO2010] 特别行动队</a> <span class="badge diff">提高+/省选-</span> —— 将 <code>n</code> 名士兵（初始战斗力 <code>x<sub>i</sub> &gt; 0</code>）分成若干连续段，段和为 <code>X</code> 时收益为 <code>aX<sup>2</sup> + bX + c</code>（<code>a &lt; 0</code>），求总收益最大值（<code>n &le; 10<sup>6</sup></code>，<code>-5 &le; a &le; -1</code>）。')],
    [("① 展开方程与上凸壳判定",
      [C(r'''// f[i] = a*s[i]^2 + b*s[i] + c + max_{j<i} { (f[j] + a*s[j]^2 - b*s[j]) - (2*a*s[i]) * s[j] }
auto X = [&](int j) -> long long { return s[j]; };
auto Y = [&](int j) -> long long { return f[j] + a * s[j] * s[j] - b * s[j]; };
long long k = 2 * a * s[i]; // a < 0 且 s[i] 递增 => k 严格递减
while (h < t && (__int128)(Y(q[h + 1]) - Y(q[h]))
             >= (__int128)k * (X(q[h + 1]) - X(q[h]))) ++h;''', "上凸壳弹队头核心")],
      [P("注意 <code>Y(j)</code> 里是 <code>- b * s[j]</code>（源于展开 <code>b(s[i] - s[j])</code>），且 <code>k = 2 * a * s[i]</code> 严格递减，弹队头与弹队尾方向恰好与下凸壳相反。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long a, b, c;
    if (!(cin >> n >> a >> b >> c)) return 0;
    vector<long long> s(n + 1, 0), f(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        long long x;
        cin >> x;
        s[i] = s[i - 1] + x;
    }
    auto X = [&](int j) -> long long { return s[j]; };
    auto Y = [&](int j) -> long long { return f[j] + a * s[j] * s[j] - b * s[j]; };

    vector<int> q(n + 1);
    int h = 0, t = 0;
    q[0] = 0;
    for (int i = 1; i <= n; ++i) {
        long long k = 2 * a * s[i];
        while (h < t && (__int128)(Y(q[h + 1]) - Y(q[h]))
                     >= (__int128)k * (X(q[h + 1]) - X(q[h]))) {
            ++h;
        }
        int j = q[h];
        long long d = s[i] - s[j];
        f[i] = f[j] + a * d * d + b * d + c;
        while (h < t && (__int128)(Y(q[t]) - Y(q[t - 1])) * (X(i) - X(q[t]))
                     <= (__int128)(Y(i) - Y(q[t])) * (X(q[t]) - X(q[t - 1]))) {
            --t;
        }
        q[++t] = i;
    }
    cout << f[n] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("当 <code>n = 10<sup>6</sup></code> 时总时间严格 <code>O(n)</code>，<code>__int128</code> 避免 <code>Y</code> 差值乘 <code>X</code> 差值溢出。")])],
    [P("竞赛用法：二次收益最大化且 <code>a &lt; 0</code> 是最典型的上凸壳斜率优化模型；记住展开 <code>b(s[i] - s[j])</code> 时 <code>-b s[j]</code> 的负号不要漏掉。")],
    cover="覆盖：上凸壳斜率优化 / 洛谷 P3628",
    tags=["模型：上凸壳斜率优化", "O(n)", "坑：一次项符号 -b*s[j]"],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（漏插初始决策 0）：</b>队列初始为空或忘了设 <code>q[0] = 0</code>，导致前段直接成组的情况无法被转移到。",
    "<b>错 2（乘法先在 long long 溢出再转 __int128）：</b>写成 <code>(__int128)((Y(b) - Y(a)) * (X(c) - X(b)))</code> 会先按 64 位相乘溢出再强转，必须把 <code>(__int128)</code> 写在第一个因子前面。",
    "<b>错 3（横坐标允许相等时未去重）：</b>若某些元素权值为 <code>0</code> 使 <code>X(i) == X(q[t])</code>，直接比较交叉乘可能出现 <code>0 == 0</code> 误删更优点；应先单独比较 <code>Y(i)</code> 与 <code>Y(q[t])</code> 保留更优者，维持队列内 <code>X</code> 严格递增。",
    "<b>错 4（单调队列与斜率单调性不匹配）：</b>只检查了 <code>x</code> 和 <code>k</code> 各自单调，未核对「下凸壳配 <code>k</code> 增、上凸壳配 <code>k</code> 减」，导致弹队头方向完全相反。",
]))

SEC.append(REPRO(
    "关闭代码独立推导 P3195 与 P3628 的 X(j), Y(j), k_i 及交叉乘不等式，写出完整代码并用 O(n^2) 暴力对拍 500 组随机数据。",
    "刻意在随机数据里加入 C_i = 0 或 w_i = 0 的退化情形，验证你的去重逻辑能否保证所有测试点与暴力零误差。",
))

M = MATH("数学补给：均摊 O(n) 势能分析与向量叉积视角", [
    P("单调队列的复杂度为什么是严格 <code>O(n)</code>？定义势能函数 <code>&Phi;</code> 为当前队列中的元素个数。每个决策点 <code>i</code> 在整轮算法中至多入队 <code>1</code> 次（<code>&Phi; + 1</code>），且每次 <code>while</code> 循环无论是 <code>++h</code> 还是 <code>--t</code> 都会使 <code>&Phi; - 1</code>；由于 <code>&Phi; &ge; 0</code> 恒成立，两处 <code>while</code> 循环的总迭代次数之和绝不超过 <code>n</code>，故总时间严格 <code>O(n)</code>。"),
    P("几何上，记向量 <code>u = P<sub>b</sub> - P<sub>a</sub> = (x<sub>b</sub> - x<sub>a</sub>, y<sub>b</sub> - y<sub>a</sub>)</code>、<code>v = P<sub>c</sub> - P<sub>b</sub> = (x<sub>c</sub> - x<sub>b</sub>, y<sub>c</sub> - y<sub>b</sub>)</code>，则 <code>slope(a, b) &ge; slope(b, c)</code>（在 <code>x<sub>a</sub> &lt; x<sub>b</sub> &lt; x<sub>c</sub></code> 时）完全等价于二维叉积 <code>u &times; v = u<sub>x</sub> v<sub>y</sub> - u<sub>y</sub> v<sub>x</sub> &le; 0</code>，即折线 <code>a &rarr; b &rarr; c</code> 向右转（或共线），破坏下凸包向左拐的性质。"),
])

CHECK = [
    "能在 2 分钟内把任意含交叉项的 1D/1D 转移式改写为 y_j = k_i x_j + b_i，并判断凸壳方向与斜率单调性。",
    "能无误写出 __int128 交叉乘比较斜率，并知道如何处理 x_j 相等的退化边界。",
    "能独立识别需要先排序去包含再斜率优化的隐藏模型（如矩形分组）。",
]

CH1 = CH(
    "[USACO08MAR] Land Acquisition G", "P2900", "提高+/省选-", "https://www.luogu.com.cn/problem/P2900",
    [P("给定 <code>n</code> 块矩形土地，宽与高分别为 <code>(W<sub>i</sub>, H<sub>i</sub>)</code>。可将土地任意分组购买，每组费用为组内最大宽度乘最大高度，求买下全部土地的最小总费用（<code>1 &le; n &le; 5 &times; 10<sup>4</sup></code>，<code>1 &le; W<sub>i</sub>, H<sub>i</sub> &le; 10<sup>6</sup></code>）。")],
    sample="输入：\n4\n100 1\n15 15\n20 5\n1 100\n\n输出：\n500",
    hint=[
        "如果一块土地的宽和高都小于等于另一块土地，把它们分在同一组不会增加任何费用，这块小土地可以直接删掉！",
        "删掉所有被包含的土地后，按宽升序排列，高度必然严格递减，于是每组最优一定对应一段连续区间！",
    ],
    idea=[
        "<b>去包含预处理</b>：按宽 W 升序（宽相同按高 H 升序）排序，用单调栈弹出所有高 <= 当前高的历史土地；剩下的 m 块土地严格满足 W_1 < W_2 < ... < W_m 且 H_1 > H_2 > ... > H_m。",
        "<b>连续分段 DP</b>：此时把第 j + 1..i 块分作一组的最大宽必为 W_i、最大高必为 H_{j+1}，转移为 f[i] = min_{0 <= j < i} { f[j] + W_i * H_{j+1} }。",
        "<b>下凸壳斜率优化</b>：令 x_j = -H_{j+1}（严格递增）、y_j = f[j]、k_i = W_i（严格递增），则 f[i] = y_j - k_i x_j，直接套用标准下凸壳单调队列即可在 O(n log n) 排序 + O(n) DP 内解决。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Land {
    long long w, h;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<Land> raw(n);
    for (int i = 0; i < n; ++i) cin >> raw[i].w >> raw[i].h;
    sort(raw.begin(), raw.end(), [](const Land& a, const Land& b) {
        return a.w != b.w ? a.w < b.w : a.h < b.h;
    });
    vector<Land> a;
    a.push_back({0, 0}); // 1-indexed 占位
    for (const auto& x : raw) {
        while (a.size() > 1 && a.back().h <= x.h) a.pop_back();
        a.push_back(x);
    }
    int m = int(a.size()) - 1;
    vector<long long> f(m + 1, 0);
    // 决策 j 对应的横坐标为 -a[j + 1].h（0 <= j < m）
    auto X = [&](int j) -> long long { return -a[j + 1].h; };
    auto Y = [&](int j) -> long long { return f[j]; };

    vector<int> q(m + 1);
    int h = 0, t = 0;
    q[0] = 0;
    for (int i = 1; i <= m; ++i) {
        long long k = a[i].w;
        while (h < t && (__int128)(Y(q[h + 1]) - Y(q[h]))
                     <= (__int128)k * (X(q[h + 1]) - X(q[h]))) {
            ++h;
        }
        int j = q[h];
        f[i] = f[j] + a[i].w * a[j + 1].h;
        if (i < m) {
            while (h < t && (__int128)(Y(q[t]) - Y(q[t - 1])) * (X(i) - X(q[t]))
                         >= (__int128)(Y(i) - Y(q[t])) * (X(q[t]) - X(q[t - 1]))) {
                --t;
            }
            q[++t] = i;
        }
    }
    cout << f[m] << '\n';
    return 0;
}''',
    explain=[
        ("while (a.size() > 1 && a.back().h <= x.h) a.pop_back();", "当前矩形宽度已 >= 栈顶，若高度也 >= 栈顶则完全覆盖栈顶，直接弹栈去包含。"),
        ("if (i < m) ... q[++t] = i;", "X(i) 要访问 a[i + 1].h，当 i == m 时已算出最终答案，无需再把 m 入队，防止数组越界。"),
    ],
    pitfalls=[
        "忘记在 i == m 时停止入队导致 X(m) 访问 a[m + 1] 越界。",
        "去包含排序时宽度相同按高度降序排，导致相同宽度里较高的土地先入栈随后被较矮的错误保留。",
    ],
)

CH2 = CH(
    "[CEOI 2004] 锯木厂选址", "P4360", "提高+/省选-", "https://www.luogu.com.cn/problem/P4360",
    [P("山路上自顶向下有 <code>n</code> 棵树，第 <code>i</code> 棵重 <code>w<sub>i</sub></code>、距下一棵树 <code>d<sub>i</sub></code>（第 <code>n</code> 棵距山脚已有锯木厂 <code>d<sub>n</sub></code>）。再新建 2 座锯木厂，每棵树顺山向下运至最近的锯木厂，费用为重量乘距离，求最小总运费（<code>n &le; 2 &times; 10<sup>4</sup></code>，<code>0 &le; w<sub>i</sub> &le; 10<sup>4</sup></code>）。")],
    sample="输入：\n5\n1 2\n2 1\n1 0\n1 4\n1 2\n\n输出：\n4",
    hint=[
        "先算出全部木材都运到山脚的总费用 tot，再分别计算在位置 j 和 i（j < i）建厂能「省下」多少运费！",
        "注意题目允许 w_i = 0，因此重量前缀和 sw[j] 仅单调不减，入队时要处理横坐标相等的退化情况。",
    ],
    idea=[
        "<b>后缀距离与前缀重量</b>：记 s[i] 为第 i 棵树到山脚的距离（后缀和），sw[i] 为前 i 棵树重量前缀和，tot = sum(w_i * s_i) 为全运到山脚的总花费。",
        "<b>费用改写</b>：若两座新厂建在 j < i，1..j 停在 j 省去 sw[j] * s[j]，j+1..i 停在 i 省去 (sw[i] - sw[j]) * s[i]。故总花费 cost(i, j) = tot - sw[i] * s[i] + (-sw[j] * s[j]) - (-s[i]) * sw[j]。",
        "<b>下凸壳 + 相等横坐标保护</b>：令 x_j = sw[j]（非递减）、y_j = -sw[j] * s[j]、k_i = -s[i]（非递减）。入队前若 X(i) == X(q[t])，因为 s 单调不增有 Y(i) >= Y(q[t])，直接跳过即可保证队列横坐标严格递增，总时间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<long long> w(n + 1), d(n + 1), s(n + 2, 0), sw(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        cin >> w[i] >> d[i];
        sw[i] = sw[i - 1] + w[i];
    }
    long long tot = 0;
    for (int i = n; i >= 1; --i) {
        s[i] = s[i + 1] + d[i];
        tot += w[i] * s[i];
    }
    auto X = [&](int j) -> long long { return sw[j]; };
    auto Y = [&](int j) -> long long { return -sw[j] * s[j]; };

    vector<int> q(n + 1);
    int h = 0, t = 0;
    q[0] = 1; // 第一座厂至少建在 1 号树
    long long ans = 4e18;
    for (int i = 2; i <= n; ++i) {
        long long k = -s[i];
        while (h < t && (__int128)(Y(q[h + 1]) - Y(q[h]))
                     <= (__int128)k * (X(q[h + 1]) - X(q[h]))) {
            ++h;
        }
        int j = q[h];
        long long cur = tot - sw[i] * s[i] - sw[j] * (s[j] - s[i]);
        ans = min(ans, cur);
        if (X(i) == X(q[t])) {
            if (Y(i) >= Y(q[t])) continue;
            --t;
        }
        while (h < t && (__int128)(Y(q[t]) - Y(q[t - 1])) * (X(i) - X(q[t]))
                     >= (__int128)(Y(i) - Y(q[t])) * (X(q[t]) - X(q[t - 1]))) {
            --t;
        }
        q[++t] = i;
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("if (X(i) == X(q[t])) { if (Y(i) >= Y(q[t])) continue; --t; }", "防御 w_i = 0 导致的相等横坐标，严格维持队列中 X(q[h]) < ... < X(q[t])，确保交叉乘分母恒正。"),
        ("q[0] = 1; for (int i = 2; i <= n; ++i)", "必须建两座不同位置的新厂（1 <= j < i <= n），故初始点为 1，枚举第二座厂从 2 开始。"),
    ],
    pitfalls=[
        "把 d_i 误读成第 i 棵树到上一棵树的距离而非到下一棵树的距离，导致后缀和整体错位。",
        "忽略 w_i = 0 的边界数据，直接交叉乘出现 0 >= 0 误删最优决策点。",
    ],
)

LESSONS = [LESSON(
    135, "DP 优化（三）：斜率优化（单调队列与凸包维护）",
    "掌握斜率优化的直线截距模型、上下凸壳判定统一推法与 __int128 整数交叉乘，解决横坐标与斜率双单调的 O(n) 二次交叉项 DP。",
    80, ["斜率优化", "单调队列", "凸包"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 斜率优化", "《算法竞赛进阶指南》0x5A 斜率优化"],
)]
