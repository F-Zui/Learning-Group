# -*- coding: utf-8 -*-
"""第 150 节 · 圆与多边形交、三角剖分与自适应辛普森积分（三卡联动精简版）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("本节是计算几何板块的收官课，系统串联<b>解析精确法</b>与<b>数值积分法</b>两条路线：前半部分讲解<b>圆与多边形交的有向三角剖分</b>与<b>多圆交弧区间覆盖</b>；后半部分讲解计算几何万金油——<b>自适应辛普森积分（Adaptive Simpson's Rule）</b>，并攻克月下柠檬树与圆面积并两道经典省选/NOI 真题。"))
SEC.append(Q("能用有向三角剖分或圆弧角覆盖精确拆解的题目首选解析法；遇到边界由圆弧与线段混合围成、解析拆分极其繁琐的面积问题，则用自适应辛普森积分把二维面积化为一维截面长度函数 f(x) 的数值积分。"))

# ================================================================ 主题 1：圆与多边形交的有向三角剖分与圆弧覆盖
SEC.append(INTRO(
    "圆与多边形交的有向三角剖分与圆弧覆盖（解析法）",
    what=[
        P("给定半径为 <code>R</code> 的圆（先将圆心平移至原点 <code>O</code>）和任意简单多边形 <code>P₀P₁…Pₙ₋₁</code>（<b>不要求凸多边形</b>），把多边形按每条有向边 <code>Pᵢ → Pᵢ₊₁</code> 拆成 <code>n</code> 个以原点为顶点的有向三角形 <code>△OPᵢPᵢ₊₁</code>，圆与多边形的交面积严格等于这 <code>n</code> 个有向三角形与圆的交面积的<b>代数和</b>（带叉积正负号）。"),
        P("处理多个圆的边界周长或轮廓交时，类似地将每个圆周按极角 <code>[-π, π]</code> 参数化，求其他圆对当前圆的遮挡弧区间 <code>[θ - α, θ + α]</code> 并排序合并，即可在 <code>O(n² log n)</code> 内精确算出可见总弧长。"),
    ],
    can=[L([
        "求任意简单多边形（含凹多边形）与圆的面积交：时间 <code>O(n)</code>，解析精确无积分误差；",
        "求 <code>n ≤ 1000</code> 个圆盘重叠后的外轮廓周长 / 可见弧长：余弦定理求交角 + 角度区间并，时间 <code>O(n² log n)</code>；",
        "适用边界：单圆与多边形交或两两圆弧覆盖简洁高效；若求 <code>n</code> 个圆交叠的面积并且希望避开格林公式复杂分类，可转用主题 2 的自适应辛普森法。",
    ])],
    frame=[
        C(r'''// 圆心在原点、半径 R：求有向三角形 OAB 与圆的有向交面积
double sector_area(P a, P b, double R) { // 扇形 OAB 有向面积
    double ang = atan2(cross(a, b), dot(a, b));
    return 0.5 * R * R * ang;
}
double tri_circle(P a, P b, double R) {
    // 解 |a + t*(b - a)|^2 = R^2 得参数区间 [t1, t2] 与 [0, 1] 求交
    // 线段落入 [0, tL] 与 [tR, 1] 在圆外 -> 用扇形；落入 [tL, tR] 在圆内 -> 用叉积三角形
    P d = b - a;
    double A = dot(d, d), B = 2.0 * dot(a, d), C = dot(a, a) - R * R;
    double disc = B * B - 4.0 * A * C;
    if (A < EPS || disc <= EPS) return sector_area(a, b, R); // 整段在圆外或退化
    double sq = sqrt(max(0.0, disc));
    double t1 = clamp((-B - sq) / (2.0 * A), 0.0, 1.0);
    double t2 = clamp((-B + sq) / (2.0 * A), 0.0, 1.0);
    P p1 = a + d * t1, p2 = a + d * t2;
    return sector_area(a, p1, R) + 0.5 * cross(p1, p2) + sector_area(p2, b, R);
}''', "圆与多边形交核心函数（三段统一免五路分类）"),
        T(["核心公式", "含义与精度要点"], [
            ["<code>atan2(cross(a, b), dot(a, b))</code>", "有向夹角 <code>∈ (-π, π]</code>，比 <code>acos</code> 更稳且自带正负号，避免 <code>acos(1+1e-12)</code> 出 <code>NaN</code>"],
            ["<code>clamp(t, 0.0, 1.0)</code>", "将直线与圆的两个交点参数夹紧到线段 <code>[0, 1]</code>，把 4 种位置关系合一"],
            ["余弦定理交角 <code>α</code>", "<code>cos α = (rᵢ² + d² - rⱼ²) / (2·rᵢ·d)</code>，求圆 <code>j</code> 遮挡圆 <code>i</code> 的弧半角"],
        ]),
        DIAG("steps", cap="有向三角形剖分求圆与多边形交面积的四步流程", items=[
            "圆心平移至原点 O",
            "枚举有向边 A→B 构造 △OAB",
            "求线段与圆交点参数夹紧 [t1, t2]",
            "累加扇形 + 圆内有向三角形面积",
        ]),
    ],
    cover="覆盖：有向三角剖分 / 参数化统一公式 / 圆弧覆盖",
    think=[
        ("在 tri_circle(a, b, R) 中，如果整条线段 AB 完全在圆内部（|a| < R 且 |b| < R），上面短短三行公式是否依然正确？",
         "结论：完全正确，无需额外特判。理由：当端点 a 和 b 都在圆内时，直线与圆的两个交点分别位于线段两端延长线上，满足 t1 < 0 且 t2 > 1；经过 clamp(..., 0.0, 1.0) 夹紧后，得到 t1 = 0、t2 = 1，于是 p1 = a、p2 = b，前后两项扇形面积 sector_area(a, a, R) 和 sector_area(b, b, R) 均为 0，仅剩中间项 0.5 * cross(a, b) 恰好是有向三角形面积。常见错路：手写 5 种位置分类（全内/全外/一内一外/双交点/相切）导致分支遗漏和符号写反。"),
    ],
))

SEC.append(DERIVE(
    "有向三角剖分正负抵消与圆弧区间拆分原理",
    [P("问题：当多边形是<b>凹多边形</b>、甚至圆心 <code>O</code> 落在多边形外部时，把每个 <code>tri_circle(Pᵢ, Pᵢ₊₁, R)</code> 直接相加，为什么不会多算圆心到多边形之间的空白区域？")],
    [("① 环绕数与正负有向面积抵消定理",
      [P("对任意简单多边形 <code>P</code>（设逆时针定向），平面内任一点 <code>X</code> 被有向三角形 <code>△OPᵢPᵢ₊₁</code> 覆盖的<b>带符号次数之和</b>（逆时针计 <code>+1</code>、顺时针计 <code>-1</code>）等于点 <code>X</code> 相对于多边形的环绕数：<code>X</code> 在多边形内部时净和恒为 <code>+1</code>，在外部（包括凹口和原点附近的外部空白）时净和恒为 <code>0</code>。现在只需把积分区域限制在圆盘 <code>D(O, R)</code> 内，圆内每一点的指示函数同样满足该抵消关系，故 <code>Area(P ∩ D) = |∑ tri_circle(Pᵢ, Pᵢ₊₁, R)|</code>。")],
      [P("验证：取不含原点的正方形 [1,2]×[1,2] 与半径 R=5 的大圆。下边与左边相对原点顺时针（面积负），上边与右边相对原点逆时针（面积正），原点与正方形之间的三角形正负完全抵消，净剩面积 1×1 = 1。")]),
     ("② 多圆可见弧的角度区间拆段（跨 ±π 处理）",
      [P("判断圆 <code>i</code> 被后落下的圆 <code>j</code> 覆盖的弧段：设两圆心距 <code>d = |Oⱼ - Oᵢ|</code>。若 <code>d + rᵢ ≤ rⱼ + EPS</code>，圆 <code>i</code> 被完全吞没（贡献直接为 0）；若相离或圆 <code>j</code> 在圆 <code>i</code> 内部则无遮挡；若两圆相交，由余弦定理算出遮挡半角 <code>α = arccos((rᵢ² + d² - rⱼ²) / (2 rᵢ d))</code>，中心极角 <code>θ = atan2(yⱼ - yᵢ, xⱼ - xᵢ)</code>，则被盖弧为 <code>[θ - α, θ + α]</code>。若区间越过 <code>[-π, π]</code> 边界，把它拆成两段规范化到 <code>[-π, π]</code> 内，最后按左端点排序合并全部被盖区间，总长 <code>2π - ∑ 被盖弧长</code> 乘以 <code>rᵢ</code> 即可。")],
      [P("验证：两等半径圆 <code>r = 1</code> 圆心距 <code>d = 1</code>，<code>cos α = 1/2 ⇒ α = π/3</code>，每个圆被盖住 <code>2π/3</code>，露出 <code>4π/3</code>，总周长合为 <code>8π/3</code>，与手算一致。")])],
    [P("结论：有向三角剖分对任意简单多边形与圆均 <code>O(n)</code> 精确成立；多圆可见轮廓可通过角度区间并 <code>O(n² log n)</code> 精确求解。")],
    cover="覆盖：有向剖分正负抵消 / 圆弧跨 π 拆分",
))

SEC.append(WALK(
    "用法 · 多圆圆弧交角与角度区间覆盖",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2510" target="_blank" rel="noopener">洛谷 P2510 [HAOI2008] 下落的圆盘</a> <span class="badge diff">省选/NOI-</span> —— 依次给出 <code>n ≤ 1000</code> 个圆盘的半径与圆心 <code>(rᵢ, xᵢ, yᵢ)</code>，后落下的圆盘会遮挡先落下的圆盘，求最终可见边界（所有未被后落圆盘盖住的圆弧）总长度，保留 3 位小数。')],
    [("① 单圆被后续圆盘遮挡弧段计算",
      [C(r'''auto add_seg = [&](double l, double r) {
    while (l < -PI) l += 2 * PI, r += 2 * PI;
    while (l >= PI) l -= 2 * PI, r -= 2 * PI;
    if (r <= PI) segs.push_back({l, r});
    else { segs.push_back({l, PI}); segs.push_back({-PI, r - 2 * PI}); }
};
// 仅需检查在圆 i 之后落下的圆 j (j > i)
for (int j = i + 1; j < n; j++) {
    double d = hypot(c[j].x - c[i].x, c[j].y - c[i].y);
    if (d + c[i].r <= c[j].r + EPS) { covered_all = true; break; } // 完全被盖住
    if (d >= c[i].r + c[j].r - EPS || d + c[j].r <= c[i].r + EPS) continue; // 不相交或 j 在 i 内
    double cos_a = clamp((c[i].r * c[i].r + d * d - c[j].r * c[j].r) / (2.0 * c[i].r * d), -1.0, 1.0);
    double ang = atan2(c[j].y - c[i].y, c[j].x - c[i].x);
    double da = acos(cos_a);
    add_seg(ang - da, ang + da);
}''', "余弦定理求被遮挡弧段并跨 π 拆段")],
      [P("一定要把 <code>cos_a</code> 夹紧在 <code>[-1, 1]</code> 再喂给 <code>acos</code>，防止相切临界点因浮点误差算出 <code>1.0000000000000002</code> 导致 <code>NaN</code>。")]),
     ("② 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-10;
const double PI = acos(-1.0);

struct Cir { double r, x, y; };

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<Cir> c(n);
    for (int i = 0; i < n; i++) cin >> c[i].r >> c[i].x >> c[i].y;

    double ans = 0;
    vector<pair<double, double>> segs;
    for (int i = 0; i < n; i++) {
        segs.clear();
        bool covered = false;
        for (int j = i + 1; j < n; j++) {
            double d = hypot(c[j].x - c[i].x, c[j].y - c[i].y);
            if (d + c[i].r <= c[j].r + EPS) { covered = true; break; }
            if (d >= c[i].r + c[j].r - EPS || d + c[j].r <= c[i].r + EPS) continue;
            double cos_a = clamp((c[i].r * c[i].r + d * d - c[j].r * c[j].r) / (2.0 * c[i].r * d), -1.0, 1.0);
            double ang = atan2(c[j].y - c[i].y, c[j].x - c[i].x);
            double da = acos(cos_a);
            double l = ang - da, r = ang + da;
            while (l < -PI) l += 2 * PI, r += 2 * PI;
            while (l >= PI) l -= 2 * PI, r -= 2 * PI;
            if (r <= PI) segs.push_back({l, r});
            else {
                segs.push_back({l, PI});
                segs.push_back({-PI, r - 2 * PI});
            }
        }
        if (covered) continue;
        sort(segs.begin(), segs.end());
        double hid = 0, curL = -10.0, curR = -10.0;
        for (const auto &s : segs) {
            if (s.first > curR) {
                hid += curR - curL;
                curL = s.first;
                curR = s.second;
            } else {
                curR = max(curR, s.second);
            }
        }
        hid += curR - curL;
        ans += c[i].r * max(0.0, 2.0 * PI - hid);
    }
    cout << fixed << setprecision(3) << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("注意输入顺序是 <code>r x y</code>（先半径后圆心），时间复杂度 <code>O(n² log n)</code>，空间 <code>O(n)</code>。")])],
    [P("竞赛用法：多圆求外轮廓周长、可见弧长、圆交面积格林公式都复用这套「余弦定理求交角 + 跨 π 拆段 + 区间合并」框架。")],
    cover="覆盖：圆弧交角区间覆盖 / 洛谷 P2510",
    tags=["模型：圆弧区间覆盖", "O(n² log n)", "坑：acos 域保护与输入顺序"],
    think=[
        ("在 P2510 中，当圆 j 完全位于圆 i 内部（d + r_j <= r_i）时，为什么可以直接 continue 而不把圆 j 计入遮挡区间？",
         "结论：因为圆 j 落在圆 i 内部且未触及圆 i 的边界圆周，所以圆 i 的外轮廓圆周一点也没有被圆 j 遮挡。理由：题目统计的是最后从上方能看到的「各圆盘边界线总长度」而非面积；一个更小的圆盘盖在圆 i 中间，圆 i 的圆周仍在外面完整可见，同时圆 j 自身的圆周也会在遍历到 j 时被独立统计。常见错路：只判了两圆是否内含却未区分谁包含谁，误把 j 在 i 内当成 i 被完全覆盖直接 break。"),
    ],
))

# ================================================================ 主题 2：自适应辛普森积分
SEC.append(INTRO(
    "自适应辛普森积分：把不规则面积化为一维数值积分",
    what=[
        P("在计算几何与数学题中，常遇到无法轻易写出原函数、或由大量圆弧与斜线混合围成的面积（如月下柠檬树、圆的面积并）。<b>辛普森公式（Simpson's Rule）</b>用过左端点、中点、右端点的二次抛物线近似拟合 <code>f(x)</code>，单段积分近似值为 <code>S(l, r) = (r - l) / 6 · (f(l) + 4f(mid) + f(r))</code>。"),
        P("<b>自适应辛普森法</b>通过递归二分，仅在函数曲率大或出现尖点的子区间加密划分，而在平滑区域快速剪枝，在极少函数求值次数下达到 <code>10⁻⁶ ~ 10⁻¹⁰</code> 精度。"),
    ],
    can=[L([
        "计算光滑或分段光滑函数 <code>∫[L, R] f(x) dx</code> 的定积分与收敛广义积分；",
        "计算任意复杂图形（圆并、多边形与圆混合、旋转体投影）的面积：只需写出竖直线 <code>x</code> 上的截面长度函数 <code>f(x)</code>；",
        "适用边界：对存在局部窄尖峰或跳跃断点的函数，若直接对整个大区间跑自适应可能因三点恰好采到 0 而<b>假收敛漏算</b>，必须提前按关键断点分段或设置最小递归深度 <code>step</code>。",
    ])],
    frame=[
        C(r'''double simpson(double l, double r) {
    double mid = (l + r) * 0.5;
    return (r - l) * (f(l) + 4.0 * f(mid) + f(r)) / 6.0;
}
double asr(double l, double r, double eps, double S, int step) {
    double mid = (l + r) * 0.5;
    double L = simpson(l, mid), R = simpson(mid, r);
    if (fabs(L + R - S) <= 15.0 * eps && step <= 0)
        return L + R + (L + R - S) / 15.0; // Richardson 误差修正项
    return asr(l, mid, eps * 0.5, L, step - 1)
         + asr(mid, r, eps * 0.5, R, step - 1);
}''', "自适应辛普森积分标准模板（带最小深度防假收敛）"),
        T(["参数 / 技巧", "作用与推荐取值"], [
            ["<code>15.0 * eps</code>", "四阶精度外推常数，保证子区间误差严格 <code>≤ eps</code>"],
            ["<code>eps * 0.5</code>", "左右两半各自容差减半，使全部叶子区间总误差和不超过顶层 <code>eps</code>"],
            ["<code>step</code>（最小深度）", "强迫至少递归 <code>step</code> 层（如 6~12 层），防止大区间两端与中点同时踩 0 误停"],
        ]),
        DIAG("compare", cap="解析几何剖分 vs 自适应辛普森数值积分选型",
             left=("解析法（三角剖分 / 扫描线）", [
                 "无数值积分误差，适合要求极高精度或整数答案",
                 "多边形交圆、三角形并（n≤100）极稳",
                 "遇到圆与斜线混合交并时分类讨论代码冗长",
             ]),
             right=("自适应辛普森积分（数值法）", [
                 "只需写出截面长度 f(x)，代码统一极短",
                 "通吃圆并、投影面积、复杂函数定积分",
                 "需防假收敛（先按连通块/断点分段或设最小深度）",
             ])),
    ],
    cover="覆盖：辛普森公式 / 自适应模板 / 解析与数值选型",
))

SEC.append(DERIVE(
    "辛普森公式与 15·eps 误差判据的数学推导",
    [P("问题：为什么权值是 <code>1 : 4 : 1</code> 除以 6，且递归终止条件恰好是 <code>|L + R - S| ≤ 15·eps</code>，返回时还要加上 <code>(L + R - S) / 15</code>？")],
    [("① 二次插值导出 1:4:1 权值（意外获得三次精确性）",
      [P("把区间平移缩放为 <code>[-h, h]</code>（总长 <code>2h = r - l</code>），过三点 <code>(-h, f(-h))</code>、<code>(0, f(0))</code>、<code>(h, f(h))</code> 作二次拉格朗日插值多项式 <code>P₂(x)</code> 并积分，解得 <code>∫[-h,h] P₂(x)dx = (h/3)[f(-h) + 4f(0) + f(h)] = (r - l)/6 · [f(l) + 4f(mid) + f(r)]</code>。因为奇函数 <code>x³</code> 在对称区间 <code>[-h, h]</code> 上积分与公式值均为 0，辛普森公式对<b>所有次数 ≤ 3 的多项式绝对精确</b>，截断误差首项由四阶导数决定：<code>E(l, r) = -((r - l)⁵ / 2880) · f⁽⁴⁾(ξ)</code>。")],
      [P("验证：对 <code>f(x) = x³</code> 在 <code>[0, 2]</code> 积分，真值 <code>2⁴/4 = 4</code>；辛普森公式 <code>(2/6)·(0 + 4·1³ + 2³) = (1/3)·12 = 4</code>，分毫不差。")]),
     ("② Richardson 外推导出 1/15 误差界",
      [P("设真值为 <code>I</code>，大区间步长 <code>H = r - l</code> 的近似值为 <code>S</code>，误差 <code>I - S ≈ C · H⁵</code>。对半切分后两子区间步长均为 <code>H/2</code>，设近似和为 <code>L + R</code>，总误差为 <code>I - (L + R) ≈ 2 · C · (H/2)⁵ = (1/16) · C · H⁵</code>。两式相减消去 <code>I</code> 得 <code>(L + R) - S ≈ (15/16) · C · H⁵ = 15 · (I - (L + R))</code>！由此立得：<b><code>|I - (L + R)| ≈ |L + R - S| / 15</code></b>。所以只要 <code>|L + R - S| ≤ 15 · eps</code>，就有 <code>|I - (L + R)| ≤ eps</code>；再补上误差主项 <code>(L + R - S) / 15</code> 还能把精度进一步提升至 <code>O(H⁷)</code>！")],
      [P("验证：若某次划分算出 <code>S = 1.0016</code>、<code>L + R = 1.0001</code>，差值 <code>-0.0015</code>，外推修正 <code>1.0001 - 0.0001 = 1.0000</code>，直接抹掉四阶主误差。")])],
    [P("结论：辛普森公式具有四阶收敛精度，二分外推误差判据 <code>|L + R - S| ≤ 15·eps</code> 与 <code>+ (L + R - S) / 15</code> 修正项均来自精确泰勒展开。")],
    cover="覆盖：辛普森 1:4:1 推导 / 15ε 外推证明",
    think=[
        ("如果在自适应递归调用左右两半时，没有把容差 eps 改成 eps / 2，而是原封不动把 eps 往下传，会有什么后果？",
         "结论：最终总积分误差可能放大到目标精度 eps 的几十甚至上百倍导致 WA。理由：递归树如果裂出 K 个叶子区间，每个叶子都允许 eps 的绝对误差，最坏累加总误差达 K·eps；而每次下传 eps / 2 时，每层所有叶子容差之和严格守恒为顶层初始 eps，总误差受严格保护。常见错路：为了少写两个字符省略 / 2，在小样例上看似正常却在长区间大曲率测试点精度超标。"),
    ],
))

SEC.append(WALK(
    "自适应辛普森落地：分式函数定积分模板",
    [P('例题 · 【模板】自适应辛普森法 1 · <a href="https://www.luogu.com.cn/problem/P4525" target="_blank" rel="noopener">洛谷 P4525</a> <span class="badge diff">提高+/省选-</span> —— 给出实数 <code>a, b, c, d, L, R</code>，计算定积分 <code>∫[L, R] (cx + d) / (ax + b) dx</code>，保留 6 位小数（保证积分收敛）。')],
    [("① 被积函数与带深度保护的自适应递归",
      [C(r'''double f(double x) { return (c * x + d) / (a * x + b); }
double simpson(double l, double r) {
    double mid = (l + r) * 0.5;
    return (r - l) * (f(l) + 4.0 * f(mid) + f(r)) / 6.0;
}
double asr(double l, double r, double eps, double S, int step) {
    double mid = (l + r) * 0.5;
    double L = simpson(l, mid), R = simpson(mid, r);
    if (fabs(L + R - S) <= 15.0 * eps && step <= 0)
        return L + R + (L + R - S) / 15.0;
    return asr(l, mid, eps * 0.5, L, step - 1)
         + asr(mid, r, eps * 0.5, R, step - 1);
}''', "自适应辛普森核心递归"),
       DIAG("flow", cap="自适应辛普森积分递归判定流程", items=[
           "初算整段 S = simpson(L, R)，设定顶层 eps 与最小深度 step",
           {"c": "mid = (l + r) / 2; L = simpson(l, mid); R = simpson(mid, r);", "t": "切分左右半段"},
           {"q": "|L + R - S| ≤ 15·eps 且 step ≤ 0？", "yes": "返回 L + R + (L + R - S) / 15", "no": "递归左半 asr(l, mid, eps/2, L) + 右半 asr(mid, r, eps/2, R)"},
           "汇总返回总积分值",
       ])],
      [P("把已经算好的 <code>L</code> 和 <code>R</code> 作为参数直接传给下一层递归的 <code>S</code>，避免对同一子区间重复调用 <code>simpson()</code>，速度直接快一倍。")]),
     ("② 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

double a, b, c, d;

inline double f(double x) {
    return (c * x + d) / (a * x + b);
}

inline double simpson(double l, double r) {
    double mid = (l + r) * 0.5;
    return (r - l) * (f(l) + 4.0 * f(mid) + f(r)) / 6.0;
}

double asr(double l, double r, double eps, double S, int step) {
    double mid = (l + r) * 0.5;
    double L = simpson(l, mid), R = simpson(mid, r);
    if (fabs(L + R - S) <= 15.0 * eps && step <= 0)
        return L + R + (L + R - S) / 15.0;
    return asr(l, mid, eps * 0.5, L, step - 1)
         + asr(mid, r, eps * 0.5, R, step - 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    double L, R;
    if (!(cin >> a >> b >> c >> d >> L >> R)) return 0;
    cout << fixed << setprecision(6)
         << asr(L, R, 1e-9, simpson(L, R), 8) << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("要求保留 6 位小数时，顶层 <code>eps</code> 取 <code>1e-9</code> 留足三位安全裕度，运行时间仅数毫秒。")])],
    [P("竞赛用法：任何数值积分题直接复用此 15 行 <code>asr</code> 模板，只需替换 <code>f(x)</code> 并根据题目特点设置合理的分段区间与 <code>step</code>。")],
    cover="覆盖：洛谷 P4525 / 自适应辛普森模板",
    tags=["模型：自适应辛普森", "数值积分", "坑：最小深度防假收敛"],
))

SEC.append(WALK(
    "用法 · 广义无穷积分的敛散性判定与截断",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4526" target="_blank" rel="noopener">洛谷 P4526 【模板】自适应辛普森法 2</a> <span class="badge diff">提高+/省选-</span> —— 给出实数 <code>a</code>（<code>|a| ≤ 50</code>），计算广义积分 <code>∫[0, +∞) x^(a/x - x) dx</code>；若发散输出 <code>orz</code>，否则保留 5 位小数。')],
    [("① 敛散性分析与截断区间选取",
      [C(r'''// 1) 当 a < 0 时：x -> 0+ 有 a/x -> -inf，ln(x) -> -inf，乘积 (a/x)*ln(x) -> +inf，
//    被积函数以超多项式速度爆向 +inf，积分严格发散 -> 直接输出 orz！
// 2) 当 a >= 0 时：x -> 0+ 有 x^(a/x - x) -> 0；x >= 15 时 x^(-x) < 10^(-17) 衰减可忽略。
//    为避免在 [eps, 15] 上单峰很窄触发假收敛，可把 [1e-9, 15] 先拆成若干小段分别积分！
double f(double x) { return pow(x, a / x - x); }''', "敛散性判据与尾部截断")],
      [P("当 <code>a</code> 较大（如 <code>a = 50</code>）时，函数峰值位于 <code>x ≈ √a ≈ 7</code> 且峰很窄，其余位置几乎为 0，若直接对 <code>[1e-9, 20]</code> 跑且 <code>step = 0</code> 极易漏峰；强制设 <code>step = 10</code> 或把区间均分成 20 段分别调用 <code>asr</code> 可万无一失。")]),
     ("② 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

double a;

inline double f(double x) {
    return pow(x, a / x - x);
}

inline double simpson(double l, double r) {
    double mid = (l + r) * 0.5;
    return (r - l) * (f(l) + 4.0 * f(mid) + f(r)) / 6.0;
}

double asr(double l, double r, double eps, double S, int step) {
    double mid = (l + r) * 0.5;
    double L = simpson(l, mid), R = simpson(mid, r);
    if (fabs(L + R - S) <= 15.0 * eps && step <= 0)
        return L + R + (L + R - S) / 15.0;
    return asr(l, mid, eps * 0.5, L, step - 1)
         + asr(mid, r, eps * 0.5, R, step - 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> a)) return 0;
    if (a < 0) {
        cout << "orz\n";
        return 0;
    }
    double ans = 0;
    // 将 [1e-9, 16] 拆成 16 段分别自适应积分，彻底杜绝大 a 窄峰漏算
    double prev = 1e-9;
    for (int k = 1; k <= 16; k++) {
        double nxt = (double)k;
        ans += asr(prev, nxt, 1e-9, simpson(prev, nxt), 6);
        prev = nxt;
    }
    cout << fixed << setprecision(5) << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("注意 <code>x = 0</code> 处 <code>a / x</code> 除零，下界取 <code>1e-9</code>；上界取 <code>16</code> 时即使 <code>a = 50</code> 也有 <code>16^(50/16 - 16) &lt; 10⁻¹⁵</code>，远低于 5 位小数精度要求。")])],
    [P("竞赛用法：广义积分务必先用极限分析敛散性与尾部衰减界，再对奇异点留极小偏移并分段调用自适应辛普森。")],
    cover="覆盖：广义积分截断 / 洛谷 P4526",
    tags=["模型：广义积分", "自适应辛普森", "坑：窄峰假收敛"],
    think=[
        ("在 P4526 中，为什么当 a = 0 时积分收敛，而 a = -1e-6 时立刻发散？",
         "结论：因为当 x → 0⁺ 时，被积函数写成 exp((a/x - x) ln x)，其收敛性完全取决于指数主项 (a/x) ln x 的符号。理由：a = 0 时被积函数化为 x^(-x)，在 x → 0⁺ 处极限为 1（有界），在 x → +∞ 处超指数衰减，积分严格收敛；而只要 a < 0，因为 ln x < 0 且 a/x < 0，乘积 (a/x) ln x → +∞ 速度远快于 ln(1/x)，被积函数比 1/x 更快冲向无穷大，积分必然发散。常见错路：未做极限分析直接把 a < 0 也扔进数值积分，靠判断是否 NaN 碰运气，在极小负值 a = -1e-4 上误判为收敛。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("圆交剖分与自适应辛普森最容易犯的 4 个错", [
    "<b>错 1（直接对极宽区间跑辛普森不设最小深度）：</b>如果图形只占区间很小一角，端点与中点恰好都踩到 <code>f(x) = 0</code>，导致 <code>L = R = S = 0</code> 瞬间假收敛返回 0。",
    "<b>错 2（圆与圆面积并不先去重/去内含圆）：</b>当输入有大量相同或被完全包含的圆时，<code>f(x)</code> 每次求值都要白扫一遍冗余圆，容易 TLE；务必先按半径降序剔除所有被包含的圆。",
    "<b>错 3（<code>acos</code> 传入 <code>1 + 1e-12</code>）：</b>圆相切时余弦值因浮点误差略微越界，必须 <code>clamp(val, -1.0, 1.0)</code>，否则返回 <code>NaN</code> 污染总和。",
    "<b>错 4（递归过深卡死）：</b>被积函数存在尖点（如圆的左右切点处导数无穷大）时，<code>eps</code> 设成 <code>1e-14</code> 会把 <code>double</code> 精度耗尽导致无限递归 TLE；通常比要求小数位多 2~3 位（如 <code>1e-8</code>）并限制深度即可。",
]))

SEC.append(REPRO(
    "独立默写圆与多边形交的 tri_circle(a, b, R) 三段统一公式，并用凹多边形与自适应辛普森法互相验证，核对两者结果在小数后 6 位完全一致。",
    "在 P4526 中去掉分段循环且令 step = 0，测试 a = 50 观察假收敛如何发生，再加回分段验证修复效果。",
))

M = MATH("数学补给：自适应辛普森精度控制与圆并优化原理", [
    P("<b>误差阶对比</b>：梯形法则误差阶 <code>O(h²)</code>，辛普森法则误差阶 <code>O(h⁴)</code>（单段 <code>O(h⁵)</code>）。要达到 <code>10⁻⁸</code> 精度，均匀梯形需约 <code>10⁴</code> 份，而自适应辛普森在光滑区间只需数十次函数求值。"),
    P("<b>圆面积并的分块提速</b>：对于 <code>SP8073</code>（<code>n ≤ 1000</code> 个圆），先剔除全部被其他圆包含的圆，再按 <code>x</code> 投影区间 <code>[xᵢ - rᵢ, xᵢ + rᵢ]</code> 合并成若干互不相交的大连通块 <code>[Lₖ, Rₖ]</code>，仅对每块内关联的圆计算 <code>f(x)</code>，既杜绝大片空白区假收敛，又把每块常数压低数倍。"),
])

CHECK = [
    "能写出圆与多边形交的 tri_circle(a, b, R) 参数夹紧三段统一代码，并说明为何对凹多边形依然成立。",
    "能推导辛普森公式与 |L + R - S| <= 15*eps 误差判据，并在代码中加入最小深度与 eps/2 下传。",
    "面对几何面积并难题（月下柠檬树、圆面积并），能准确抽象出一维截面函数 f(x) 并避免假收敛与 TLE。",
]

CH1 = CH(
    "[NOI2005] 月下柠檬树", "P4207", "省选/NOI-", "https://www.luogu.com.cn/problem/P4207",
    [P("一棵由 <code>n ≤ 500</code> 层圆台和顶部圆锥垂直堆叠而成的柠檬树，给定光线与地面夹角 <code>α</code>（弧度）、<code>n + 1</code> 个分段高度 <code>h₀, h₁, …, hₙ</code>（依次为树干高、各圆台高与树顶锥高）及各层底面半径 <code>r₁, …, rₙ</code>，求树木在地面上的影子总面积，保留 2 位小数。")],
    sample="输入：\n2 0.7853981633\n10.0 10.00 10.00\n4.00 5.00\n\n输出：\n171.97",
    hint=[
        "平行光投影下，第 i 个水平圆盘（高度 Hᵢ、半径 rᵢ）在地面上的影子仍是半径为 rᵢ 的圆，圆心在 x 轴上的 (Hᵢ / tan α, 0)！",
        "连接相邻圆台的侧面投影恰好是相邻两投影圆的两条外公切线所夹的梯形；整个影子关于 x 轴上下对称，只需对上半轮廓 y = f(x) 做自适应辛普森积分再乘 2！",
    ],
    idea=[
        "累加高度 Hᵢ = ∑_{k=0}^{i} hₖ（i = 0..n），将每层圆盘投影到地面 x 轴得圆 Cᵢ(xᵢ, 0, rᵢ)，其中 xᵢ = Hᵢ / tan(α)，顶部树尖视为半径 rₙ = 0 的退化圆。",
        "对每对相邻圆 Cᵢ 与 Cᵢ₊₁，若两圆互不包含（|rᵢ - rᵢ₊₁| < xᵢ₊₁ - xᵢ），求上外公切线的切点横纵坐标：sin θ = (rᵢ - rᵢ₊₁) / (xᵢ₊₁ - xᵢ)，切点为 (x + r·sin θ, r·cos θ)，得到一条上轮廓线段。",
        "记 f(x) 为所有覆盖 x 的圆上半弧与所有上公切线段纵坐标的最大值，用自适应辛普森法在 [min(xᵢ - rᵢ), max(xᵢ + rᵢ)] 上积分 f(x) 后乘 2 即可。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-8;

struct Cir { double x, r; };
struct Seg { double x1, y1, x2, y2; };

vector<Cir> cs;
vector<Seg> segs;

inline double f(double x) {
    double res = 0.0;
    for (const auto &c : cs) {
        double dx = fabs(x - c.x);
        if (dx < c.r) res = max(res, sqrt(max(0.0, c.r * c.r - dx * dx)));
    }
    for (const auto &s : segs) {
        if (x >= s.x1 && x <= s.x2) {
            double y = s.y1 + (s.y2 - s.y1) * (x - s.x1) / (s.x2 - s.x1);
            res = max(res, y);
        }
    }
    return res;
}

inline double simpson(double l, double r) {
    double mid = (l + r) * 0.5;
    return (r - l) * (f(l) + 4.0 * f(mid) + f(r)) / 6.0;
}

double asr(double l, double r, double eps, double S, int step) {
    double mid = (l + r) * 0.5;
    double L = simpson(l, mid), R = simpson(mid, r);
    if (fabs(L + R - S) <= 15.0 * eps && step <= 0)
        return L + R + (L + R - S) / 15.0;
    return asr(l, mid, eps * 0.5, L, step - 1)
         + asr(mid, r, eps * 0.5, R, step - 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    double alpha;
    if (!(cin >> n >> alpha)) return 0;
    double cot_a = 1.0 / tan(alpha);
    vector<double> h(n + 1), r(n + 1, 0.0);
    for (int i = 0; i <= n; i++) cin >> h[i];
    for (int i = 0; i < n; i++) cin >> r[i];

    double sum_h = 0;
    double L = 1e100, R = -1e100;
    cs.resize(n + 1);
    for (int i = 0; i <= n; i++) {
        sum_h += h[i];
        cs[i] = {sum_h * cot_a, r[i]};
        L = min(L, cs[i].x - cs[i].r);
        R = max(R, cs[i].x + cs[i].r);
    }
    for (int i = 0; i < n; i++) {
        double dx = cs[i + 1].x - cs[i].x;
        double dr = cs[i].r - cs[i + 1].r;
        if (dx <= fabs(dr) + EPS) continue; // 一圆包含另一圆，无外公切线
        double sn = dr / dx;
        double cn = sqrt(max(0.0, 1.0 - sn * sn));
        double x1 = cs[i].x + cs[i].r * sn, y1 = cs[i].r * cn;
        double x2 = cs[i + 1].x + cs[i + 1].r * sn, y2 = cs[i + 1].r * cn;
        if (x2 > x1 + EPS) segs.push_back({x1, y1, x2, y2});
    }
    cout << fixed << setprecision(2) << 2.0 * asr(L, R, 1e-6, simpson(L, R), 10) << "\n";
    return 0;
}''',
    explain=[
        ("cs[i] = {sum_h * cot_a, r[i]};", "h₀..hₙ 是逐层递增高度，累加后除以 tan(α) 得投影圆心横坐标"),
        ("double sn = dr / dx;", "外公切线半径倾角正弦值 sin θ = (rᵢ - rᵢ₊₁) / (xᵢ₊₁ - xᵢ)，兼容树顶 rₙ = 0 的圆锥切线"),
        ("2.0 * asr(L, R, 1e-6, simpson(L, R), 10)", "利用影子关于 x 轴对称，积分上半轮廓后乘 2，最小深度 10 防止窄层假收敛"),
    ],
    pitfalls=[
        "把输入的 h₀..hₙ 误当成直接离地高度而未做前缀累加，导致各层圆心全部错位。",
        "忘记把树顶圆锥顶点作为半径为 0 的第 n+1 个圆加入，导致最顶层圆锥投影缺失。",
    ],
)

CH2 = CH(
    "CIRU - The area of the union of circles", "SP8073", "省选/NOI-", "https://www.luogu.com.cn/problem/SP8073",
    [P("【英文原题精简题意】给定平面上 <code>n ≤ 1000</code> 个圆，每行给出圆心坐标与半径 <code>(xᵢ, yᵢ, rᵢ)</code>（坐标与半径绝对值 <code>≤ 1000</code>），求这 <code>n</code> 个圆的<b>面积并</b>，保留 3 位小数。")],
    sample="输入：\n3\n0 0 1\n1 0 1\n0 1 1\n\n输出：\n7.055",
    hint=[
        "先把所有被其他圆完全包含的冗余圆和半径为 0 的圆剔除，大幅减少 f(x) 计算量！",
        "按每个圆的横坐标投影区间 [xᵢ - rᵢ, xᵢ + rᵢ] 合并成若干独立连通块，在每块内对截面长度函数 f(x)（所有截出纵区间的并长）跑自适应辛普森积分！",
    ],
    idea=[
        "按半径降序排序，剔除所有半径 ≤ 0 或被之前更大圆完全包含（dist(i, j) + rᵢ ≤ rⱼ + EPS）的圆。",
        "把剩余圆按左端点 lᵢ = xᵢ - rᵢ 升序排序，合并相交的 x 轴投影区间为若干互不重叠的连通块 [BL, BR]，并记录每块内包含的圆下标范围。",
        "对每个连通块，定义 f(x) 为竖线 x 切到该块内所有圆的纵区间并长（排序合并 O(k log k)），调用自适应辛普森积分累加即可；注意将每一块适当切小或设最小深度防止假收敛。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-8;

struct Cir {
    double x, y, r, l, ri;
};

vector<Cir> active;
int blk_l, blk_r;
pair<double, double> segs[1005];

inline double f(double x) {
    int cnt = 0;
    for (int i = blk_l; i <= blk_r; i++) {
        if (x <= active[i].l || x >= active[i].ri) continue;
        double dx = x - active[i].x;
        double dy = sqrt(max(0.0, active[i].r * active[i].r - dx * dx));
        segs[cnt++] = {active[i].y - dy, active[i].y + dy};
    }
    if (cnt == 0) return 0.0;
    sort(segs, segs + cnt);
    double len = 0, curL = segs[0].first, curR = segs[0].second;
    for (int i = 1; i < cnt; i++) {
        if (segs[i].first > curR) {
            len += curR - curL;
            curL = segs[i].first;
            curR = segs[i].second;
        } else {
            curR = max(curR, segs[i].second);
        }
    }
    return len + (curR - curL);
}

inline double simpson(double l, double r, double fl, double fm, double fr) {
    return (r - l) * (fl + 4.0 * fm + fr) / 6.0;
}

double asr(double l, double r, double eps, double S, double fl, double fm, double fr, int step) {
    double mid = (l + r) * 0.5;
    double flm = f((l + mid) * 0.5), frm = f((mid + r) * 0.5);
    double L = simpson(l, mid, fl, flm, fm);
    double R = simpson(mid, r, fm, frm, fr);
    if (fabs(L + R - S) <= 15.0 * eps && step <= 0)
        return L + R + (L + R - S) / 15.0;
    return asr(l, mid, eps * 0.5, L, fl, flm, fm, step - 1)
         + asr(mid, r, eps * 0.5, R, fm, frm, fr, step - 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<Cir> raw(n);
    for (int i = 0; i < n; i++) cin >> raw[i].x >> raw[i].y >> raw[i].r;

    // 1) 按半径降序剔除所有被完全包含或半径为 0 的圆
    sort(raw.begin(), raw.end(), [](const Cir &a, const Cir &b) { return a.r > b.r; });
    for (const auto &c : raw) {
        if (c.r <= EPS) continue;
        bool inside = false;
        for (const auto &o : active) {
            if (hypot(c.x - o.x, c.y - o.y) + c.r <= o.r + EPS) { inside = true; break; }
        }
        if (!inside) {
            Cir t = c;
            t.l = t.x - t.r;
            t.ri = t.x + t.r;
            active.push_back(t);
        }
    }

    // 2) 按左端点排序并划分为互不相交的 x 投影连通块
    sort(active.begin(), active.end(), [](const Cir &a, const Cir &b) { return a.l < b.l; });
    double ans = 0;
    int m = (int)active.size();
    for (int i = 0; i < m; ) {
        int j = i;
        double curL = active[i].l, curR = active[i].ri;
        while (j + 1 < m && active[j + 1].l <= curR + EPS) {
            j++;
            curR = max(curR, active[j].ri);
        }
        blk_l = i;
        blk_r = j;
        double fl = f(curL), fm = f((curL + curR) * 0.5), fr = f(curR);
        ans += asr(curL, curR, 1e-6, simpson(curL, curR, fl, fm, fr), fl, fm, fr, 6);
        i = j + 1;
    }
    cout << fixed << setprecision(3) << ans << "\n";
    return 0;
}''',
    explain=[
        ("asr(..., double fl, double fm, double fr, int step)", "复用端点与中点函数值，把每层递归新增的 f(x) 调用从 6 次压到仅 2 次，提速 3 倍"),
        ("hypot(c.x - o.x, c.y - o.y) + c.r <= o.r + EPS", "先剔除全部内含圆与零半径圆，防止大量重叠同心圆拖垮 f(x)"),
        ("while (j + 1 < m && active[j + 1].l <= curR + EPS)", "按 x 连通块切分独立积分，既消除空白区假收敛又缩小每次 f(x) 的循环范围"),
    ],
    pitfalls=[
        "没有复用 fl / fm / fr 而在每次 simpson() 里重算端点值，会导致 f(x) 调用量翻 3 倍容易 TLE。",
        "没有先剔除完全包含的圆且没有按 x 连通块切分，遇到相距很远的两堆小圆时会把大片空白算进同一区间触发假收敛或超时。",
    ],
)

LESSONS = [LESSON(
    150, "圆与多边形交、三角剖分与自适应辛普森积分",
    "掌握圆与多边形交的有向三角剖分、多圆可见弧区间覆盖，以及自适应辛普森积分推导、防假收敛技巧与几何面积并应用。",
    85, ["圆与多边形交", "三角剖分", "自适应辛普森"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：自适应辛普森法与圆的反演/面积并", "《算法竞赛进阶指南》计算几何章节"],
)]
