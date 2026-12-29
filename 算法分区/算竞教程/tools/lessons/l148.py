# -*- coding: utf-8 -*-
"""第 148 节 · 随机增量法：最小圆覆盖（三卡联动精简版）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("本节讲解计算几何中以极短代码达到<b>期望 O(n)</b> 的经典算法——<b>随机增量法求最小圆覆盖（Welzl 算法迭代版）</b>，完整推导其向后分析（Backwards Analysis）期望复杂度，并扩展到百万级点集优化、最小椭圆覆盖仿射变换与双圆覆盖问题。"))
SEC.append(Q("三层嵌套循环并不一定意味着 O(n³)：先用 mt19937 随机打乱点序，每层循环只有当新点落在当前圆外时才触发，向后分析保证每层触发概率均不超过 3/i，总期望代价压到 O(n)。"))

# ================================================================ 主题 1：随机增量最小圆覆盖
SEC.append(INTRO(
    "最小覆盖圆与随机增量法：1/2/3 点定圆与三层迭代框架",
    what=[
        P("给定平面上 <code>n</code> 个点，求半径最小的圆（圆心 <code>O</code>、半径 <code>r</code>）覆盖全部点（含边界），称为<b>最小圆覆盖（Minimal Enclosing Circle, MEC）</b>。"),
        P("数学上可以证明：任意有限点集的最小覆盖圆<b>唯一存在</b>，且当点数 <code>n ≥ 2</code> 时，圆周上至少经过 <b>2 个点</b>（直径确定）或 <b>3 个不共线点</b>（三角形外接圆确定）。"),
    ],
    can=[L([
        "求 <code>n ≤ 10⁶</code> 个点的最小覆盖圆圆心与半径：期望时间 <code>O(n)</code>，空间 <code>O(n)</code>；",
        "作为子过程配合仿射变换求解最小椭圆覆盖，或配合旋转二分求解最小双圆覆盖；",
        "适用边界：仅保证<b>随机打乱后</b>的期望 <code>O(n)</code>；若未打乱直接按圆周顺序输入，最坏可退化为 <code>O(n³)</code>。",
    ])],
    frame=[
        C(r'''// 1 点定圆：(p[0], 0)
// 2 点定圆：圆心 = (A + B) / 2，半径 = |A - B| / 2
// 3 点定圆：求 AB、AC 中垂线交点（解 2x2 线性方程组）
Circle circumcircle(P a, P b, P c) {
    double a1 = b.x - a.x, b1 = b.y - a.y, c1 = (a1 * a1 + b1 * b1) * 0.5;
    double a2 = c.x - a.x, b2 = c.y - a.y, c2 = (a2 * a2 + b2 * b2) * 0.5;
    double d = a1 * b2 - a2 * b1; // 叉积，非零保证三点不共线
    P o = {a.x + (c1 * b2 - c2 * b1) / d, a.y + (a1 * c2 - a2 * c1) / d};
    return {o, hypot(o.x - a.x, o.y - a.y)};
}''', "三点定圆（相对坐标防精度损失）"),
        T(["要素 / 子过程", "含义与复杂度"], [
            ["<code>mt19937</code> + <code>shuffle</code>", "算法入口随机打乱点序，破除有序/圆周构造数据，<code>O(n)</code>"],
            ["<code>in_circle(c, p)</code>", "比较 <code>dist2(c.o, p) ≤ c.r² + EPS</code>，避开多余 <code>sqrt</code>，<code>O(1)</code>"],
            ["<code>circumcircle(a, b, c)</code>", "以 <code>a</code> 为原点列中垂线方程解外心，避免大坐标平方爆精度，<code>O(1)</code>"],
            ["三层增量循环", "外层固定 0 点 → 中层固定 1 点 <code>p[i]</code> → 内层固定 2 点 <code>p[i], p[j]</code>，期望 <code>O(n)</code>"],
        ]),
        DIAG("steps", cap="随机增量法四阶段（每层只维护必须落在边界上的点集）", items=[
            "mt19937 洗牌",
            "固定 0 点：枚举 i",
            "若 p[i] 在圆外 → 固定 p[i] 枚举 j",
            "若 p[j] 在圆外 → 固定 p[i], p[j] 枚举 k",
        ]),
    ],
    cover="覆盖：最小圆覆盖定义 / 三点外心公式 / 框架",
    think=[
        ("在 circumcircle(a, b, c) 中为什么把 a 平移到原点，用相对坐标 (b-a)、(c-a) 解方程，而不是直接带入 a.x² + a.y²？",
         "结论：平移相对坐标能显著降低大坐标下的有效数字截断误差。理由：若所有点都集中在 (10⁶, 10⁶) 附近半径 1 的区域内，直接计算 x² + y² 量级达 10¹²，而差值量级仅 10⁰，双精度浮点 15 位有效数字会瞬间损失 12 位导致外心偏移严重；以 a 为原点后差值与平方均处于 10⁰ 量级。常见错路：背诵未平移的行列式公式导致大坐标测试点 WA。"),
    ],
))

SEC.append(DERIVE(
    "向后分析：为什么三层循环的期望复杂度是 O(n) 而非 O(n³)",
    [P("问题：代码表面是 <code>i = 0..n-1</code>、<code>j = 0..i-1</code>、<code>k = 0..j-1</code> 的三层嵌套循环，如何严格证明正确性与期望 <code>O(n)</code> 复杂度？")],
    [("① 边界扩张引理（正确性核心）",
      [P("设 <code>C(S)</code> 为点集 <code>S</code> 的最小覆盖圆。若新点 <code>pᵢ ∉ C(P₁..ᵢ₋₁)</code>，则 <b><code>pᵢ</code> 必然落在 <code>C(P₁..ᵢ)</code> 的圆周边界上</b>。反证：若 <code>pᵢ</code> 严格在 <code>C(P₁..ᵢ)</code> 内部，将 <code>C(P₁..ᵢ₋₁)</code> 与 <code>C(P₁..ᵢ)</code> 做凸组合连续收缩，总能找到同时覆盖 <code>P₁..ᵢ₋₁</code> 且半径严格小于 <code>C(P₁..ᵢ)</code> 的圆，与最小性矛盾。由此归纳：第 2 层循环只需在「强迫 <code>pᵢ</code> 在边界」下求 <code>P₁..ᵢ</code> 的最小圆；第 3 层只需在「强迫 <code>pᵢ, pⱼ</code> 均在边界」下求 <code>P₁..ⱼ</code> 的最小圆。")],
      [P("验证：3 个点 (0,0)、(2,0)、(1,2)，前两点最小圆以 (1,0) 为圆心、半径 1；点 (1,2) 到 (1,0) 距离为 2 &gt; 1，落在圆外，新最小覆盖圆必经 (1,2)，最终恰为三点外接圆。")]),
     ("② 向后分析（Backwards Analysis）求单步触发概率",
      [P("固定前 <code>i</code> 个点的集合 <code>Sᵢ</code>，其最小覆盖圆 <code>C(Sᵢ)</code> 由 <code>Sᵢ</code> 中至多 <b>3 个临界点</b>唯一决定（删去其他任意一点都不会改变 <code>C(Sᵢ)</code>）。因为排列是均匀随机的，<code>Sᵢ</code> 中每个点成为最后加入的 <code>pᵢ</code> 的概率均为 <code>1/i</code>。只有当 <code>pᵢ</code> 恰好是那至多 3 个临界点之一时，<code>pᵢ</code> 才会落在 <code>C(Sᵢ ∖ {pᵢ})</code> 之外并触发第二层循环，故触发概率 <code>Pr[触发第 2 层] ≤ 3 / i</code>。同理，固定 <code>pᵢ</code> 后，第二层中 <code>pⱼ</code> 触发第三层循环的概率 <code>≤ 2 / j</code>（只需再选 2 个点即可定圆）。")],
      [P("验证：当 <code>i = 100</code> 时，即使前 100 个点全在圆周上，随机排列下第 100 个点导致重建最小圆的概率也不超过 <code>3 / 100 = 3%</code>。")]),
     ("③ 期望代价逐层求和",
      [P("第三层一旦触发，扫描 <code>k = 0..j-1</code> 代价 <code>O(j)</code>；因此第二层单步期望代价为 <code>1 + (2/j) · O(j) = O(1)</code>，整个第二层（长度 <code>i</code>）期望代价为 <code>O(i)</code>；再回到第一层，第 <code>i</code> 步期望代价为 <code>1 + (3/i) · O(i) = O(1)</code>，累加 <code>i = 1..n</code> 得总期望时间复杂度 <b><code>O(n)</code></b>！"),
       DIAG("compare", cap="是否随机打乱的复杂度与运行表现对比",
            left=("未打乱直接遍历（退化风险）", [
                "若输入点按凸多边形或圆周递增排布",
                "几乎每个新点都落在旧圆外部",
                "三层循环频繁触发，最坏 O(n³) 直接 TLE",
            ]),
            right=("mt19937 洗牌后运行（标准写法）", [
                "任意输入序列变为均匀随机排列",
                "第 i 步触发概率严格 ≤ 3/i",
                "期望运行时间稳定 O(n)，10⁶ 点约 0.1s",
            ]))],
      [P("验证：即使出题人把 10⁵ 个点全部放在同一圆周上并按极角排序，洗牌后仍期望只重建约 <code>3 ln(10⁵) ≈ 35</code> 次圆。")])],
    [P("结论：随机增量法求最小圆覆盖的期望时间复杂度为 <code>O(n)</code>，空间 <code>O(n)</code>，且常数极小。")],
    cover="覆盖：边界扩张引理 / 向后分析 / 期望 O(n) 证明",
    think=[
        ("既然三点定圆可能遇到三点共线，为什么在第三层循环调用 circumcircle(p[i], p[j], p[k]) 时几乎不会出现共线除零？",
         "结论：逻辑上严格不会出现三点共线。理由：进入第三层之前，当前圆已经是覆盖 p[i] 与 p[j] 的直径圆，若 p[k] 与 p[i]、p[j] 共线且位于线段 p[i]p[j] 内，它已在圆内不会触发更新；若 p[k] 在线段延长线上，则前两步中 p[i]、p[j] 的直径圆其实无法形成有效覆盖，不过实际浮点计算中三点接近共线（钝角接近 180 度）仍可能令叉积 d 极小，工程上加一句 fabs(d) < EPS 时改取三点中最远两点定圆会更稳健。常见错路：不判断 fabs(d) < EPS，在极大坐标共线误差下算出 NaN。"),
    ],
))

SEC.append(WALK(
    "最小圆覆盖落地：模板题与高精度输出",
    [P('例题 · 最小圆覆盖 · <a href="https://www.luogu.com.cn/problem/P1742" target="_blank" rel="noopener">洛谷 P1742</a> <span class="badge diff">提高+/省选-</span> —— 给出平面上 <code>n ≤ 10⁵</code> 个点，求最小覆盖圆的半径（第一行）和圆心坐标 <code>x y</code>（第二行），保留 10 位小数。')],
    [("① 安全的三点定圆（兼容近似共线）",
      [C(r'''Circle make_circle(P a, P b) {
    P o = {(a.x + b.x) * 0.5, (a.y + b.y) * 0.5};
    return {o, dist2(o, a)}; // r2 存半径平方，避免内层循环反复 sqrt
}
Circle make_circle(P a, P b, P c) {
    double a1 = b.x - a.x, b1 = b.y - a.y, c1 = (a1 * a1 + b1 * b1) * 0.5;
    double a2 = c.x - a.x, b2 = c.y - a.y, c2 = (a2 * a2 + b2 * b2) * 0.5;
    double d = a1 * b2 - a2 * b1;
    if (fabs(d) < 1e-12) {
        Circle c12 = make_circle(a, b), c13 = make_circle(a, c), c23 = make_circle(b, c);
        if (c12.r2 >= c13.r2 && c12.r2 >= c23.r2) return c12;
        return c13.r2 >= c23.r2 ? c13 : c23;
    }
    P o = {a.x + (c1 * b2 - c2 * b1) / d, a.y + (a1 * c2 - a2 * c1) / d};
    return {o, dist2(o, a)};
}''', "存半径平方 r2 + 共线兜底")],
      [P("把半径改为存平方 <code>r2</code> 后，点在圆内判定全程只有加减乘，消除内层所有 <code>sqrt</code> 调用；仅在最终输出时做一次 <code>sqrt(c.r2)</code>。")]),
     ("② 三层随机增量主循环",
      [C(r'''mt19937 rng(20261228);
shuffle(p.begin(), p.end(), rng);
Circle cur = {p[0], 0.0};
for (int i = 1; i < n; i++) {
    if (dist2(cur.o, p[i]) <= cur.r2 + EPS) continue;
    cur = {p[i], 0.0};
    for (int j = 0; j < i; j++) {
        if (dist2(cur.o, p[j]) <= cur.r2 + EPS) continue;
        cur = make_circle(p[i], p[j]);
        for (int k = 0; k < j; k++) {
            if (dist2(cur.o, p[k]) <= cur.r2 + EPS) continue;
            cur = make_circle(p[i], p[j], p[k]);
        }
    }
}''', "期望 O(n) 随机增量主循环"),
       DIAG("flow", cap="随机增量法求最小圆覆盖主流程", items=[
           "mt19937 随机打乱点数组 p[0..n-1]",
           {"c": "cur = {p[0], 0};", "t": "初始化单点圆"},
           {"q": "p[i] 在 cur 外部？", "yes": "固定 p[i]，重置 cur={p[i],0}，扫描 j < i", "no": "直接跳过进入 i+1"},
           {"q": "p[j] 在 cur 外部？", "yes": "固定 p[i], p[j]，置直径圆，扫描 k < j 遇圆外点改三点外接圆", "no": "继续下一 j"},
           "结束输出 sqrt(cur.r2) 与 cur.o",
       ])],
      [P("注意每层进入时都要正确重置 <code>cur</code>：第二层重置为 <code>{p[i], 0}</code>，第三层重置为 <code>make_circle(p[i], p[j])</code>，不能沿用上一层的旧圆。")]),
     ("③ 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-12;

struct P { double x, y; };
struct Circle { P o; double r2; };

inline double dist2(P a, P b) {
    double dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

Circle make_circle(P a, P b) {
    P o = {(a.x + b.x) * 0.5, (a.y + b.y) * 0.5};
    return {o, dist2(o, a)};
}

Circle make_circle(P a, P b, P c) {
    double a1 = b.x - a.x, b1 = b.y - a.y, c1 = (a1 * a1 + b1 * b1) * 0.5;
    double a2 = c.x - a.x, b2 = c.y - a.y, c2 = (a2 * a2 + b2 * b2) * 0.5;
    double d = a1 * b2 - a2 * b1;
    if (fabs(d) < 1e-14) {
        Circle c12 = make_circle(a, b), c13 = make_circle(a, c), c23 = make_circle(b, c);
        if (c12.r2 >= c13.r2 && c12.r2 >= c23.r2) return c12;
        return c13.r2 >= c23.r2 ? c13 : c23;
    }
    P o = {a.x + (c1 * b2 - c2 * b1) / d, a.y + (a1 * c2 - a2 * c1) / d};
    return {o, dist2(o, a)};
}

Circle min_enclosing_circle(vector<P> &p) {
    mt19937 rng(20261228);
    shuffle(p.begin(), p.end(), rng);
    int n = (int)p.size();
    Circle cur = {p[0], 0.0};
    for (int i = 1; i < n; i++) {
        if (dist2(cur.o, p[i]) <= cur.r2 + EPS) continue;
        cur = {p[i], 0.0};
        for (int j = 0; j < i; j++) {
            if (dist2(cur.o, p[j]) <= cur.r2 + EPS) continue;
            cur = make_circle(p[i], p[j]);
            for (int k = 0; k < j; k++) {
                if (dist2(cur.o, p[k]) <= cur.r2 + EPS) continue;
                cur = make_circle(p[i], p[j], p[k]);
            }
        }
    }
    return cur;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<P> p(n);
    for (int i = 0; i < n; i++) cin >> p[i].x >> p[i].y;
    Circle ans = min_enclosing_circle(p);
    cout << fixed << setprecision(10) << sqrt(ans.r2) << "\n"
         << ans.o.x << " " << ans.o.y << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("期望时间 <code>O(n)</code>，空间 <code>O(n)</code>。注意 <code>P1742</code> 要求第一行输出半径、第二行输出圆心坐标，保留 10 位小数，使用 <code>EPS = 1e-12</code> 避免容差过宽影响小数后 10 位精度。")])],
    [P("竞赛用法：求最小覆盖圆直接套此 35 行模板；遇到 <code>n ≤ 10⁶</code> 时保持 <code>r2</code> 平方比较与 <code>mt19937</code> 洗牌即可稳过。")],
    cover="覆盖：洛谷 P1742 / 随机增量法模板",
    tags=["模型：最小圆覆盖", "期望 O(n)", "坑：必须洗牌"],
    think=[
        ("在第二层循环里把 cur = {p[i], 0.0} 删掉，直接从 j=0 枚举下去会怎样？",
         "结论：立刻 WA，求出的圆不再是最小覆盖圆。理由：不重置 cur 时，旧圆可能仍覆盖一部分先前的点但未覆盖 p[i]，导致 j 循环中跳过真正决定新边界的点，甚至最后求出的圆虽然偏大却不再满足最小性。常见错路：以为只扩大不缩小就能得到最小圆，忽略了最小圆圆心在加入新点后可能整体大幅平移。"),
    ],
))

# ================================================================ 主题 2：百万级优化与几何变换扩展
SEC.append(INTRO(
    "工程常数优化与几何变换：百万点集与仿射降维",
    what=[
        P("在竞赛实战中，最小圆覆盖常见两种变形：一是<b>超大规模点集</b>（<code>n = 10⁶</code>，卡读入与 <code>rand()</code> 伪随机周期）；二是<b>非圆或双圆覆盖</b>，通过坐标系旋转缩放或旋转划分归约为最小圆覆盖子问题。"),
    ],
    can=[L([
        "应对 <code>n = 10⁶</code>：用 <code>mt19937</code> 替代 Windows 上值域仅 32767 的 <code>rand()</code>，并用平方距离避免 <code>sqrt</code>；",
        "应对<b>最小椭圆覆盖</b>：已知椭圆倾角 <code>α</code> 与长短轴比 <code>p</code>，将所有点顺时针旋转 <code>α</code> 后再令 <code>x /= p</code>，椭圆即变为圆，答案即变换后的最小圆半径；",
        "应对<b>最小双圆覆盖</b>：最优双圆必存在一条分界直线，旋转坐标系枚举分界法向 <code>θ</code>，按新横坐标排序后二分划分位置 <code>mid</code>，分别调用最小圆覆盖。",
    ])],
    frame=[
        C(r'''// 绕原点逆时针旋转 ang 弧度（顺时针旋转则传 -ang）
P rotate(P a, double ang) {
    double c = cos(ang), s = sin(ang);
    return {a.x * c - a.y * s, a.x * s + a.y * c};
}
// 椭圆（长轴倾角 alpha，长/短轴 = p）转正圆：
// 1) 顺时针旋转 alpha 让长轴对齐 x 轴；2) 横坐标除以 p 压成半径为 b 的圆''', "仿射变换化椭圆为圆"),
        T(["变形题型", "归约方式与复杂度"], [
            ["百万点最小圆（P2533）", "<code>r2</code> 平方判距 + <code>mt19937</code> + <code>scanf</code>/关同步，期望 <code>O(n)</code>"],
            ["最小椭圆覆盖（P4288）", "旋转 <code>-α</code> + 横坐标 <code>/ p</code> → 最小圆覆盖，期望 <code>O(n)</code>"],
            ["最小双圆覆盖（P4586）", "旋转 <code>K</code> 个方向 + 按 <code>x</code> 排序 + 二分分割点，<code>O(K · n log n)</code>"],
        ]),
    ],
    cover="覆盖：常数优化 / 椭圆仿射变换 / 双圆划分",
))

SEC.append(WALK(
    "用法 · 百万级点集最小圆覆盖（常数与精度控制）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2533" target="_blank" rel="noopener">洛谷 P2533 [AHOI2012] 信号塔</a> <span class="badge diff">省选/NOI-</span> —— 给出 <code>n ≤ 10⁶</code> 个监测点坐标，求覆盖全部点的最小圆，按「圆心 <code>x y</code> 半径 <code>r</code>」输出，保留 2 位小数。')],
    [("① 防卡常关键改动：预分配 + 禁用旧式 rand()",
      [C(r'''// 切忌使用 C++17 已废弃的 random_shuffle（部分平台依赖 15 位 rand()，10^6 点洗牌极不均匀）
mt19937 rng(chrono::steady_clock::now().time_since_epoch().count());
shuffle(p.begin(), p.end(), rng);
// 若数据存在大量重复点，先微调 EPS 或保留平方比较；单次读入 10^6 个 double 务必关同步''', "百万级点集洗牌与读入优化")],
      [P("在 MinGW / 旧评测机上 <code>RAND_MAX = 32767</code>，对 <code>10⁶</code> 个点用 <code>random_shuffle</code> 会导致绝大部分元素留在原位或周期聚集，触发退化；改用 <code>mt19937</code> + <code>std::shuffle</code> 可彻底消除隐患。")]),
     ("② 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-11;

struct P { double x, y; };
struct Circle { P o; double r2; };

inline double dist2(P a, P b) {
    double dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

inline Circle make2(P a, P b) {
    P o = {(a.x + b.x) * 0.5, (a.y + b.y) * 0.5};
    return {o, dist2(o, a)};
}

inline Circle make3(P a, P b, P c) {
    double a1 = b.x - a.x, b1 = b.y - a.y, c1 = (a1 * a1 + b1 * b1) * 0.5;
    double a2 = c.x - a.x, b2 = c.y - a.y, c2 = (a2 * a2 + b2 * b2) * 0.5;
    double d = a1 * b2 - a2 * b1;
    if (fabs(d) < 1e-14) {
        Circle c12 = make2(a, b), c13 = make2(a, c), c23 = make2(b, c);
        if (c12.r2 >= c13.r2 && c12.r2 >= c23.r2) return c12;
        return c13.r2 >= c23.r2 ? c13 : c23;
    }
    P o = {a.x + (c1 * b2 - c2 * b1) / d, a.y + (a1 * c2 - a2 * c1) / d};
    return {o, dist2(o, a)};
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<P> p(n);
    for (int i = 0; i < n; i++) cin >> p[i].x >> p[i].y;
    mt19937 rng(20261228);
    shuffle(p.begin(), p.end(), rng);

    Circle cur = {p[0], 0.0};
    for (int i = 1; i < n; i++) {
        if (dist2(cur.o, p[i]) <= cur.r2 + EPS) continue;
        cur = {p[i], 0.0};
        for (int j = 0; j < i; j++) {
            if (dist2(cur.o, p[j]) <= cur.r2 + EPS) continue;
            cur = make2(p[i], p[j]);
            for (int k = 0; k < j; k++) {
                if (dist2(cur.o, p[k]) <= cur.r2 + EPS) continue;
                cur = make3(p[i], p[j], p[k]);
            }
        }
    }
    cout << fixed << setprecision(2) << cur.o.x << " " << cur.o.y << " " << sqrt(cur.r2) << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("注意输出顺序与 <code>P1742</code> 相反：<code>P2533</code> 在同一行按 <code>x y r</code> 输出且保留 2 位小数；内存仅一个 <code>vector&lt;P&gt;</code> 约 16 MB，时间约 0.1 秒。")])],
    [P("竞赛用法：面对 <code>n = 10⁶</code> 的点集，随机增量法本身只要几十毫秒，瓶颈常在 I/O 与洗牌质量；切记不要递归写 Welzl 算法（<code>n = 10⁶</code> 必爆栈），一律用三层迭代版。")],
    cover="覆盖：百万级优化 / 洛谷 P2533",
    tags=["模型：随机增量法", "期望 O(n)", "坑：勿用递归版"],
    think=[
        ("教科书上常见的递归版 Welzl(n, R) 算法和本节三层迭代版有什么本质差异，为什么竞赛一律推荐迭代版？",
         "结论：二者数学过程等价，但递归版在 n = 10⁵~10⁶ 时会直接堆栈溢出（RE），而迭代版仅占 O(1) 额外栈空间且缓存命中率更高。理由：递归版每减少一个点就压一层函数栈帧，深度严格等于 n，10⁶ 层递归需要数十 MB 栈空间，超出常规栈限额；迭代版用三层简单循环原地扫描连续数组，无递归开销。常见错路：照抄教材递归版提交 P2533，本地小样例全过而评测机全部 RE。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("随机增量最小圆覆盖最容易犯的 4 个错", [
    "<b>错 1（忘洗牌或用旧版 random_shuffle）：</b>出题人把点排在圆周上就会卡成 <code>O(n³)</code> TLE；C++17 中 <code>random_shuffle</code> 已移除，必须用 <code>mt19937</code> + <code>shuffle</code>。",
    "<b>错 2（写成递归版 Welzl）：</b><code>n = 10⁶</code> 时递归深度达 10⁶，直接栈溢出 RE；务必使用三层循环迭代版。",
    "<b>错 3（把圆的比较写成 r 却用 dist2）：</b>把半径平方 <code>r2</code> 和距离 <code>sqrt(dist2)</code> 混用，或者 <code>EPS</code> 对半径平方设得过大（大坐标时 <code>(r + 1e-6)² - r² = 2r·1e-6</code>，平方容差应与 <code>r2</code> 量级匹配）。",
    "<b>错 4（看错输出顺序）：</b><code>P1742</code> 先输出半径再换行输出圆心，<code>P2533</code> 同行输出圆心再输出半径，提交前务必核对格式。",
]))

SEC.append(REPRO(
    "关掉页面独立默写相对坐标版三点定圆与三层随机增量循环，用 O(n⁴) 暴力枚举 2/3 点组合对拍 1000 组随机点集（含共线、重点、圆周点）。",
    "把所有点放在半径 10⁵ 的圆周上按极角递增排布，对比关闭 shuffle 与开启 mt19937 shuffle 的实际运行时间差距。",
))

M = MATH("数学补给：向后分析期望精确上界与内存估算", [
    P("<b>期望重建次数估算</b>：设 <code>E₃(j)</code> 为第三层耗时，每触发一次扫描 <code>j</code> 步；设 <code>E₂(i)</code> 为第二层耗时，因为第 <code>j</code> 个点成为最后两点之一的概率 <code>≤ 2/j</code>，故 <code>E₂(i) ≤ ∑_{j=1}^{i} (1 + (2/j)·j) = 3i</code>；同理外层第 <code>i</code> 个点成为最后三点之一的概率 <code>≤ 3/i</code>，总期望操作次数 <code>E₁(n) ≤ ∑_{i=1}^{n} (1 + (3/i)·3i) = 10n</code>。常数因子仅约 10，这就是它在 <code>n = 10⁶</code> 下仍快于 <code>O(n log n)</code> 算法的原因。"),
    P("<b>空间估算</b>：<code>struct P { double x, y; }</code> 占 16 字节，<code>n = 10⁶</code> 仅需 <code>16 MB</code>，无需任何辅助数组。"),
])

CHECK = [
    "能不看代码写出平移相对坐标版三点外接圆公式，并解释为何能防大坐标精度丢失。",
    "能用向后分析一步步口述为什么三层循环的期望复杂度是 O(n) 而非 O(n³)。",
    "能将最小椭圆覆盖通过旋转缩放归约到最小圆覆盖，并用迭代版在 n = 10⁶ 下稳定通过。",
]

CH1 = CH(
    "[SHOI2014] 信号增幅仪", "P4288", "省选/NOI-", "https://www.luogu.com.cn/problem/P4288",
    [P("平面上有 <code>n ≤ 5×10⁴</code> 个点，给定椭圆长轴与 <code>x</code> 轴正方向的逆时针夹角 <code>a ∈ [0, 180)</code>（角度制）及长短轴之比 <code>p ∈ [1, 100]</code>，求能覆盖所有点的最小椭圆的<b>半短轴长度</b>（保留 3 位小数）。")],
    sample="输入：\n2\n1 0\n-1 0\n0\n2\n\n输出：\n0.500",
    hint=[
        "如果把整个坐标系绕原点顺时针旋转 a 度，椭圆的长轴就刚好落在 x 轴上！",
        "再把所有点的横坐标除以 p，原来的椭圆方程 x²/(p·b)² + y²/b² ≤ 1 会变成什么？",
    ],
    idea=[
        "设角度转弧度 ang = a * π / 180，将所有点顺时针旋转 ang（即逆时针旋转 -ang），使椭圆长轴与 x 轴平行。",
        "此时椭圆方程为 (x - x₀)² / (p·r)² + (y - y₀)² / r² ≤ 1，令 x' = x / p，方程等价于 (x' - x₀/p)² + (y - y₀)² ≤ r²，即标准圆！",
        "对变换后的点集直接运行期望 O(n) 的随机增量最小圆覆盖，得到的半径 r 就是原椭圆的最小半短轴长度。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-11;
const double PI = acos(-1.0);

struct P { double x, y; };
struct Circle { P o; double r2; };

inline double dist2(P a, P b) {
    double dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

Circle make2(P a, P b) {
    P o = {(a.x + b.x) * 0.5, (a.y + b.y) * 0.5};
    return {o, dist2(o, a)};
}

Circle make3(P a, P b, P c) {
    double a1 = b.x - a.x, b1 = b.y - a.y, c1 = (a1 * a1 + b1 * b1) * 0.5;
    double a2 = c.x - a.x, b2 = c.y - a.y, c2 = (a2 * a2 + b2 * b2) * 0.5;
    double d = a1 * b2 - a2 * b1;
    if (fabs(d) < 1e-14) {
        Circle c12 = make2(a, b), c13 = make2(a, c), c23 = make2(b, c);
        if (c12.r2 >= c13.r2 && c12.r2 >= c23.r2) return c12;
        return c13.r2 >= c23.r2 ? c13 : c23;
    }
    P o = {a.x + (c1 * b2 - c2 * b1) / d, a.y + (a1 * c2 - a2 * c1) / d};
    return {o, dist2(o, a)};
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<P> pts(n);
    for (int i = 0; i < n; i++) cin >> pts[i].x >> pts[i].y;
    double a, ratio;
    cin >> a >> ratio;
    double ang = -a * PI / 180.0;
    double cs = cos(ang), sn = sin(ang);
    for (auto &pt : pts) {
        double nx = pt.x * cs - pt.y * sn;
        double ny = pt.x * sn + pt.y * cs;
        pt = {nx / ratio, ny};
    }
    mt19937 rng(20261228);
    shuffle(pts.begin(), pts.end(), rng);
    Circle cur = {pts[0], 0.0};
    for (int i = 1; i < n; i++) {
        if (dist2(cur.o, pts[i]) <= cur.r2 + EPS) continue;
        cur = {pts[i], 0.0};
        for (int j = 0; j < i; j++) {
            if (dist2(cur.o, pts[j]) <= cur.r2 + EPS) continue;
            cur = make2(pts[i], pts[j]);
            for (int k = 0; k < j; k++) {
                if (dist2(cur.o, pts[k]) <= cur.r2 + EPS) continue;
                cur = make3(pts[i], pts[j], pts[k]);
            }
        }
    }
    cout << fixed << setprecision(3) << sqrt(cur.r2) << "\n";
    return 0;
}''',
    explain=[
        ("double ang = -a * PI / 180.0;", "把角度制转弧度并取负，将椭圆长轴顺时针旋回 x 轴方向"),
        ("pt = {nx / ratio, ny};", "沿长轴方向压缩 ratio 倍，把椭圆仿射变换成标准圆"),
        ("sqrt(cur.r2)", "压缩后圆的半径恰好等于原椭圆的半短轴长度 b"),
    ],
    pitfalls=[
        "忘记把角度制转成弧度制（乘 π/180），或旋转方向取反（应为 -a 而非 +a）。",
        "先缩放再旋转会破坏正交轴关系，必须先旋转对齐坐标轴，再沿 x 轴缩放。",
    ],
)

CH2 = CH(
    "[FJOI2015] 最小覆盖双圆问题", "P4586", "省选/NOI-", "https://www.luogu.com.cn/problem/P4586",
    [P("多组数据（<code>T ≤ 10</code>，以 <code>n = 0</code> 结束）：给出平面上 <code>n ≤ 1000</code> 个点，求用<b>两个半径相同</b>的圆覆盖全部点时，这个共同半径的最小值，保留 2 位小数。")],
    sample="输入：\n4\n0 0\n0 1\n10 0\n10 1\n0\n\n输出：\n0.50",
    hint=[
        "两个半径相同的圆，其圆心连线的中垂线（根轴）一定把点集划分到左右两个半平面！",
        "固定一个分界线法向角度 θ，按投影坐标排序后，左侧前缀的最小圆半径单调不降、右侧后缀的最小圆半径单调不增，可以二分分割点！",
    ],
    idea=[
        "任取两个覆盖全集的等半径圆，把每个点归入圆心更近的那一侧，则两组点严格被某条直线分离。",
        "枚举分界线法向角度 θ ∈ [0, π)（均匀取 K = 90 份，再在最优角度附近精细局部搜索），将所有点绕原点旋转 -θ 并按横坐标排序。",
        "在有序序列上二分分割点 mid ∈ [0, n-2]：分别用随机增量法求 [0..mid] 的最小圆半径 r1 与 [mid+1..n-1] 的最小圆半径 r2，更新 ans = min(ans, max(r1, r2))；若 r1 < r2 则左移右移调整 l = mid + 1，否则 r = mid - 1。总复杂度 O(K · n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-10;
const double PI = acos(-1.0);

struct P { double x, y; };
struct Circle { P o; double r2; };

inline double dist2(P a, P b) {
    double dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

Circle make2(P a, P b) {
    P o = {(a.x + b.x) * 0.5, (a.y + b.y) * 0.5};
    return {o, dist2(o, a)};
}

Circle make3(P a, P b, P c) {
    double a1 = b.x - a.x, b1 = b.y - a.y, c1 = (a1 * a1 + b1 * b1) * 0.5;
    double a2 = c.x - a.x, b2 = c.y - a.y, c2 = (a2 * a2 + b2 * b2) * 0.5;
    double d = a1 * b2 - a2 * b1;
    if (fabs(d) < 1e-13) {
        Circle c12 = make2(a, b), c13 = make2(a, c), c23 = make2(b, c);
        if (c12.r2 >= c13.r2 && c12.r2 >= c23.r2) return c12;
        return c13.r2 >= c23.r2 ? c13 : c23;
    }
    P o = {a.x + (c1 * b2 - c2 * b1) / d, a.y + (a1 * c2 - a2 * c1) / d};
    return {o, dist2(o, a)};
}

mt19937 rng(20261228);

double mec_r2(vector<P> p) {
    if (p.size() <= 1) return 0.0;
    shuffle(p.begin(), p.end(), rng);
    Circle cur = {p[0], 0.0};
    int n = (int)p.size();
    for (int i = 1; i < n; i++) {
        if (dist2(cur.o, p[i]) <= cur.r2 + EPS) continue;
        cur = {p[i], 0.0};
        for (int j = 0; j < i; j++) {
            if (dist2(cur.o, p[j]) <= cur.r2 + EPS) continue;
            cur = make2(p[i], p[j]);
            for (int k = 0; k < j; k++) {
                if (dist2(cur.o, p[k]) <= cur.r2 + EPS) continue;
                cur = make3(p[i], p[j], p[k]);
            }
        }
    }
    return cur.r2;
}

double eval_angle(const vector<P> &pts, double ang) {
    int n = (int)pts.size();
    if (n <= 2) return 0.0;
    double cs = cos(ang), sn = sin(ang);
    vector<P> a(n);
    for (int i = 0; i < n; i++) {
        a[i] = {pts[i].x * cs - pts[i].y * sn, pts[i].x * sn + pts[i].y * cs};
    }
    sort(a.begin(), a.end(), [](const P &u, const P &v) { return u.x < v.x; });
    int l = 0, r = n - 2;
    double best = 1e100;
    while (l <= r) {
        int mid = (l + r) >> 1;
        double r1 = mec_r2(vector<P>(a.begin(), a.begin() + mid + 1));
        double r2 = mec_r2(vector<P>(a.begin() + mid + 1, a.end()));
        best = min(best, max(r1, r2));
        if (r1 < r2) l = mid + 1;
        else r = mid - 1;
    }
    return best;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    while (cin >> n && n > 0) {
        vector<P> pts(n);
        for (int i = 0; i < n; i++) cin >> pts[i].x >> pts[i].y;
        double best = 1e100, best_ang = 0;
        const int K = 90;
        for (int s = 0; s < K; s++) {
            double ang = PI * s / K;
            double v = eval_angle(pts, ang);
            if (v < best) { best = v; best_ang = ang; }
        }
        // 在最优角度附近做局部加密搜索提升精度
        double step = PI / K;
        for (int iter = 0; iter < 8; iter++) {
            double cand1 = eval_angle(pts, best_ang - step * 0.5);
            if (cand1 < best) { best = cand1; best_ang -= step * 0.5; }
            double cand2 = eval_angle(pts, best_ang + step * 0.5);
            if (cand2 < best) { best = cand2; best_ang += step * 0.5; }
            step *= 0.5;
        }
        cout << fixed << setprecision(2) << sqrt(best) << "\n";
    }
    return 0;
}''',
    explain=[
        ("eval_angle(pts, ang)", "按旋转后横坐标排序，利用左圆单增、右圆单减的单调性二分最佳分割点"),
        ("const int K = 90;", "先以 2 度为步长扫描 [0, π) 避开局部极值，再对最优角度局部折半细化"),
        ("if (n <= 2) return 0.0;", "不超过 2 个点时两个半径为 0 的圆即可各自覆盖一点"),
    ],
    pitfalls=[
        "忘记处理 n ≤ 2 的边界情况，导致二分区间 [0, n-2] 为空输出 1e100。",
        "不要直接对整个 [0, π) 做单峰三分——双圆半径随角度可能有多个局部极小值，必须先均匀网格采样再局部细化。",
    ],
)

LESSONS = [LESSON(
    148, "随机增量法：最小圆覆盖",
    "掌握随机增量法求最小圆覆盖的期望 O(n) 原理与三层迭代模板，并扩展至百万点优化、椭圆仿射变换与双圆划分。",
    75, ["随机增量法", "最小圆覆盖", "外接圆"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：最小圆覆盖", "Mark de Berg《计算几何：算法与应用》第 4 章"],
)]
