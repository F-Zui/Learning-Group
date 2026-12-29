# -*- coding: utf-8 -*-
"""第 147 节 · 半平面交（三卡联动精简版）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("本节先建立<b>有向直线表示半平面</b>与<b>极角排序 + 双端队列（S&amp;I 算法）</b>求凸多边形可行域的完整框架，再扩展到<b>线性不等式与上包络转化</b>，解决水平可见直线、凸多边形概率与瞭望塔等省选经典模型。"))
SEC.append(Q("半平面交本质上是把一组二维线性不等式的公共可行域在 O(n log n) 内求出：按极角逆时针扫描，双端队列维护当前有效边界，先弹队尾再弹队头，末了首尾互删收口。"))

# ================================================================ 主题 1：半平面交核心模型
SEC.append(INTRO(
    "半平面交：用有向直线左侧表达可行域，双端队列维护凸壳",
    what=[
        P("一条有向直线 <code>L = (P, v)</code>（过点 <code>P</code>、方向向量为 <code>v</code>）把平面分为左、右两侧。在计算几何中统一约定：<b>半平面取有向直线的左侧（含边界）</b>，即满足叉积 <code>cross(v, Q - P) ≥ 0</code> 的点 <code>Q</code> 构成的集合。"),
        P("多个半平面的交集称为<b>半平面交</b>。由于每个半平面都是凸集，它们的交集必然是一个凸区域（可能是有限凸多边形、无界凸域、线段、单点或空集）。"),
    ],
    can=[L([
        "求 <code>n</code> 个半平面的交多边形（凸多边形求交、多边形的核）：时间 <code>O(n log n)</code>，空间 <code>O(n)</code>；",
        "判定二维线性不等式组 <code>Aᵢx + Bᵢy + Cᵢ ≤ 0</code> 是否有解，或求可行域面积 / 最优极点；",
        "适用边界：仅适用于<b>线性约束</b>；若约束为圆弧或二次曲线，需改用扫描线或数值积分；若交集可能无界，应先加入四条极大外框边界（如 <code>±10⁹</code>）截断。",
    ])],
    frame=[
        C(r'''struct P { double x, y; };
struct L {
    P p, v;     // 过点 p，方向向量 v，左侧为有效半平面
    double ang; // atan2(v.y, v.x)
};
// 判点 q 是否严格在有向直线 l 的右侧（非法区域）
bool on_right(const L &l, P q) {
    return cross(l.v, q - l.p) < -EPS; // 需判空集/严格可行域时改为 <= EPS
}
// 极角排序 + 双端队列：q[hd..tl] 存半平面，pt[hd..tl-1] 存相邻交点''', "核心表示与双端队列骨架"),
        T(["要素 / 接口", "含义与复杂度"], [
            ["<code>L{p, v, ang}</code>", "有向直线与极角 <code>atan2(v.y, v.x) ∈ (-π, π]</code>，排序 <code>O(n log n)</code>"],
            ["<code>on_right(l, q)</code>", "用 <code>cross(l.v, q - l.p)</code> 判定点 <code>q</code> 是否落在新半平面外，<code>O(1)</code>"],
            ["<code>inter(a, b)</code>", "参数方程求两不平行直线交点：<code>a.p + a.v * (cross(b.v, a.p - b.p) / cross(a.v, b.v))</code>，<code>O(1)</code>"],
            ["<code>q[hd..tl]</code>", "双端队列维护有效半平面，每条边至多入队出队各一次，扫描 <code>O(n)</code>"],
        ]),
        DIAG("queue", cap="双端队列维护半平面交（q 存有效边，相邻两边的交点依次构成凸壳顶点）",
             items=["L0 (下底)", "L1 (右壁)", "L2 (右上斜)", "L3 (顶边)"],
             head=0, tail=3, hl=[0, 3],
             note="插入新边 L4 前：先看队尾交点 inter(L2, L3) 是否在 L4 右侧，再看队头交点 inter(L0, L1) 是否在 L4 右侧"),
    ],
    cover="覆盖：半平面定义 / 极角排序 / 双端队列接口",
    think=[
        ("为什么要把多边形的边按逆时针录入半平面交，顺时针录入结果会怎样？",
         "结论：按逆时针录入才能让多边形内部落在每条有向边的左侧；若顺时针录入，左侧指向多边形外部，求交后要么变成外框剩余区域，要么直接空集。理由：右手定则决定向量 v 逆时针转 90 度指向左侧，逆时针绕行时内部恒在左手边。常见错路：读入多边形顶点未确认方向，遇到顺时针输入直接建边导致 WA，保险做法是先算有向面积若为负则 reverse。"),
    ],
))

SEC.append(DERIVE(
    "半平面交双端队列的三个关键拐点：平行去重、弹出顺序与首尾收口",
    [P("问题：把 <code>n</code> 条半平面按极角排好序后逐条加入双端队列，为什么不能保留平行边、不能先去队头再去队尾、且循环结束后还必须首尾互删？")],
    [("① 同极角平行边必须只留最左侧一条",
      [P("若两条半平面方向向量同向平行（极角差 <code>|a.ang - b.ang| &lt; EPS</code>），其中一个半平面完全包含另一个。如果两条都入队，求交点 <code>inter(a, b)</code> 会出现分母 <code>cross(a.v, b.v) = 0</code> 导致 <code>NaN</code>。排序时对极角相等者把<b>更靠左</b>（收紧约束更强）的排在前面：<code>cross(a.v, b.p - a.p) &lt; 0</code> 则 <code>a</code> 在 <code>b</code> 左侧；排序后跳过与上一条极角相同的边。")],
      [P("验证：两条向右的水平半平面 <code>y ≥ 0</code>（过 (0,0)）与 <code>y ≥ 2</code>（过 (0,2)），方向均为 (1,0)。计算 <code>cross((1,0), (0,0)-(0,2)) = -2 &lt; 0</code>，说明 <code>y ≥ 2</code> 在 <code>y ≥ 0</code> 左侧，更严格；保留 <code>y ≥ 2</code> 并舍弃 <code>y ≥ 0</code> 不会丢失任何边界。")]),
     ("② 为什么必须「先弹队尾，再弹队头」？",
      [P("新半平面 <code>L</code> 加入时，按极角递增顺序它紧贴在当前队尾之后。若当前队列中只剩 2 条边（1 个交点 <code>P</code>）且 <code>P</code> 落在 <code>L</code> 右侧，同时该交点其实是被 <code>L</code> 与更早的队尾边共同推翻的：若先弹队头，会把将来收口还需要用到的有效队头边误删，而把本该淘汰的旧队尾边留在队里。"),
       DIAG("compare", cap="先去尾再去头 vs 先去头再去尾的关键差别",
            left=("先弹队尾再弹队头（正确）", [
                "先淘汰被新边覆盖的最近队尾边",
                "仅当队内仍 ≥ 2 条边时检查队头交点",
                "遇到半圆大转角时队头有效边安全保留",
            ]),
            right=("先弹队头再弹队尾（反例 WA）", [
                "队内剩两条边时交点在 L 右侧",
                "先弹队头会误删最初的底边 L0",
                "残留失效的旧队尾边导致交集算错",
            ]))],
      [P("验证：构造 3 条边：底边 <code>y ≥ 0</code>（极角 0）、斜边 <code>x + y ≤ 4</code>（极角 3π/4）、左切边 <code>x ≤ 1</code>（极角 π/2 改为极角 5π/4 的 <code>y - x ≤ -1</code> 覆盖原交点）。新边转角超过 π/2 时，先删队尾才能保证剩余队列与新边形成正确凸角。")]),
     ("③ 循环结束后为什么必须「用队头弹队尾」收口？",
      [P("所有边扫描完毕后，队列是一条按极角递增展开的折链，但队尾边从未拿最初的<b>队头边 <code>q[hd]</code></b>做过合法性校验。最后加入的几条边可能已经绕回第一象限下方，把队尾与倒数第二条边的交点推到了 <code>q[hd]</code> 的右侧。执行 <code>while (hd &lt; tl &amp;&amp; on_right(q[hd], pt[tl - 1])) tl--;</code> 即可清除尾部冗余边，再补上首尾交点 <code>inter(q[tl], q[hd])</code> 封闭成凸多边形。")],
      [P("验证：正方形四边外加一条切掉右上角的极角偏大斜边，扫描结束时旧顶边与斜边的交点落在底边 <code>q[hd]</code> 下方，首尾收口一步将其弹出，否则面积会出现负三角形倒扣。")])],
    [P("结论：S&amp;I 半平面交算法由「极角排序去重 + 先弹队尾再弹队头 + 末了队头弹队尾」三步构成，总时间复杂度 <code>O(n log n)</code>，空间 <code>O(n)</code>；若最终 <code>tl - hd + 1 &lt; 3</code> 则交面积为 0。")],
    cover="覆盖：平行去重 / 弹出顺序反例 / 首尾收口证明",
    think=[
        ("收口阶段已经写了用 q[hd] 弹队尾，还需要再写一次用 q[tl] 弹队头吗？",
         "结论：不需要。理由：每次把新半平面压入队尾之前，都已经执行过 while (hd < tl && on_right(L, pt[hd])) hd++，因此在最后一条合法队尾边 q[tl] 入队时，队头交点已经受过它的检验；此后哪怕再弹出若干队尾边，剩下的新队尾也早已检验过队头。常见错路：只漏写「队头弹队尾」而误写「队尾弹队头」，导致无用边残留在队尾。"),
    ],
))

SEC.append(WALK(
    "半平面交落地：求多个凸多边形的交集面积",
    [P('例题 · 【模板】半平面交 / [CQOI2006] 凸多边形 · <a href="https://www.luogu.com.cn/problem/P4196" target="_blank" rel="noopener">洛谷 P4196</a> <span class="badge diff">省选/NOI-</span> —— 给出 <code>n ≤ 10</code> 个逆时针给出的凸多边形（每个顶点数 <code>mᵢ ≤ 50</code>），求它们公共交集的面积，保留 3 位小数。')],
    [("① 极角排序与平行去重",
      [C(r'''bool cmp(const L &a, const L &b) {
    if (fabs(a.ang - b.ang) > EPS) return a.ang < b.ang;
    return cross(a.v, b.p - a.p) < -EPS; // 同极角时，更靠左（约束更紧）的排前面
}
sort(lines.begin(), lines.end(), cmp);
int m = 0;
for (int i = 0; i < (int)lines.size(); i++) {
    if (i == 0 || fabs(lines[i].ang - lines[i - 1].ang) > EPS)
        lines[m++] = lines[i];
}''', "极角排序并去重同向平行边")],
      [P("注意比较极角不能直接 <code>return a.ang &lt; b.ang</code> 后不管平行边：浮点误差下两条平行边极角可能差 <code>1e-16</code>，必须用 <code>fabs(a.ang - b.ang) &gt; EPS</code> 判等后再把更靠左的一条放前面。")]),
     ("② 双端队列增量维护与收口",
      [C(r'''int hd = 0, tl = 0;
q[0] = lines[0];
for (int i = 1; i < m; i++) {
    while (hd < tl && on_right(lines[i], pt[tl - 1])) tl--;
    while (hd < tl && on_right(lines[i], pt[hd])) hd++;
    q[++tl] = lines[i];
    if (hd < tl) {
        if (fabs(cross(q[tl].v, q[tl - 1].v)) < EPS) return 0.0; // 反向平行且互斥
        pt[tl - 1] = inter(q[tl], q[tl - 1]);
    }
}
while (hd < tl && on_right(q[hd], pt[tl - 1])) tl--;
if (tl - hd + 1 < 3) return 0.0;
pt[tl] = inter(q[tl], q[hd]);''', "S&I 核心循环"),
       DIAG("flow", cap="半平面交 S&I 算法执行流程", items=[
           "录入全部逆时针有向边并计算 atan2 极角",
           {"c": "sort + 平行去重", "t": "同极角仅保留最左侧半平面"},
           {"c": "while (hd < tl && on_right(L, pt[tl-1])) tl--;", "t": "先弹失效队尾"},
           {"c": "while (hd < tl && on_right(L, pt[hd])) hd++;", "t": "再弹失效队头"},
           {"q": "循环结束后用 q[hd] 弹队尾，剩余边数 ≥ 3？", "yes": "补首尾交点，叉积求凸多边形面积", "no": "交集退化，输出 0.000"},
       ])],
      [P("当队内出现反向平行边（夹角 π 且叉积为 0）时，说明两侧半平面互斥或夹出零面积带，直接提前返回 0，避免 <code>inter()</code> 除以 0。")]),
     ("③ 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-10;

struct P {
    double x, y;
    P operator+(const P &o) const { return {x + o.x, y + o.y}; }
    P operator-(const P &o) const { return {x - o.x, y - o.y}; }
    P operator*(double k) const { return {x * k, y * k}; }
};

double cross(P a, P b) { return a.x * b.y - a.y * b.x; }

struct L {
    P p, v;
    double ang;
    L() {}
    L(P a, P b) : p(a), v(b - a), ang(atan2(v.y, v.x)) {}
};

bool on_right(const L &l, P q) { return cross(l.v, q - l.p) < -EPS; }

P inter(const L &a, const L &b) {
    double t = cross(b.v, a.p - b.p) / cross(a.v, b.v);
    return a.p + a.v * t;
}

double half_plane_area(vector<L> &ls) {
    sort(ls.begin(), ls.end(), [](const L &a, const L &b) {
        if (fabs(a.ang - b.ang) > EPS) return a.ang < b.ang;
        return cross(a.v, b.p - a.p) < -EPS;
    });
    int m = 0;
    for (int i = 0; i < (int)ls.size(); i++) {
        if (i == 0 || fabs(ls[i].ang - ls[i - 1].ang) > EPS) ls[m++] = ls[i];
    }
    ls.resize(m);
    if (m < 3) return 0.0;
    vector<L> q(m + 5);
    vector<P> pt(m + 5);
    int hd = 0, tl = 0;
    q[0] = ls[0];
    for (int i = 1; i < m; i++) {
        while (hd < tl && on_right(ls[i], pt[tl - 1])) tl--;
        while (hd < tl && on_right(ls[i], pt[hd])) hd++;
        q[++tl] = ls[i];
        if (hd < tl) {
            if (fabs(cross(q[tl].v, q[tl - 1].v)) < EPS) return 0.0;
            pt[tl - 1] = inter(q[tl], q[tl - 1]);
        }
    }
    while (hd < tl && on_right(q[hd], pt[tl - 1])) tl--;
    if (tl - hd + 1 < 3) return 0.0;
    pt[tl] = inter(q[tl], q[hd]);
    double area = 0;
    for (int i = hd; i <= tl; i++) {
        P a = pt[i], b = pt[i == tl ? hd : i + 1];
        area += cross(a, b);
    }
    return fabs(area) * 0.5;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<L> ls;
    for (int i = 0; i < n; i++) {
        int k;
        cin >> k;
        vector<P> poly(k);
        for (int j = 0; j < k; j++) cin >> poly[j].x >> poly[j].y;
        for (int j = 0; j < k; j++) ls.emplace_back(poly[j], poly[(j + 1) % k]);
    }
    cout << fixed << setprecision(3) << half_plane_area(ls) << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 <code>O(M log M)</code>（<code>M = ∑mᵢ ≤ 500</code>），空间 <code>O(M)</code>。所有凸多边形交集必为有限区域，无需外框。")])],
    [P("竞赛用法：遇到「凸多边形交」「多边形的核」「二维线性不等式组可行域面积」直接套用本模板；核心时间 <code>O(n log n)</code>，高频坑在于 <code>on_right</code> 的 <code>&lt; -EPS</code> 与 <code>&lt;= EPS</code> 取舍以及反向平行除零。")],
    cover="覆盖：洛谷 P4196 / S&I 半平面交模板",
    tags=["模型：半平面交", "O(n log n)", "坑：先去尾再去头"],
    think=[
        ("如果题目只问「是否存在严格内点（面积 &gt; 0）」而不是求面积，on_right 里的 -EPS 和 +EPS 有什么区别？",
         "结论：判定是否存在严格内点（如多边形是否存在面积 &gt; 0 的核或严格不等式是否有解）时，应把 on_right 改为 cross(l.v, q - l.p) <= EPS（或者在交多边形求出后检查面积是否 > EPS），让三线共点也触发弹出。理由：若三条半平面刚好交于一点形成零面积退化点，用 < -EPS 会把三边全保留下来，使 tl - hd + 1 == 3 误判为有解。常见错路：只判边数 >= 3 却未判面积或未收紧 EPS，导致临界相切数据 WA。"),
    ],
))

# ================================================================ 主题 2：线性不等式与上包络特例
SEC.append(INTRO(
    "线性不等式转半平面与上包络单调栈特例",
    what=[
        P("很多题目并不直接给出多边形，而是给出一般式不等式 <code>Ax + By + C ≤ 0</code>（或 <code>y ≥ kᵢx + bᵢ</code>）。只要把不等式写成有向直线，就能无缝套入半平面交；当所有约束全是 <code>y ≥ kᵢx + bᵢ</code>（极角均在 <code>(-π/2, π/2)</code> 内）时，交集成为开口向上的<b>上包络（下凸壳）</b>，甚至可退化为更简单的<b>斜率排序 + 单调栈</b>。"),
    ],
    can=[L([
        "一般式 <code>Ax + By + C ≤ 0</code> 转半平面（保证左侧为 <code>≤ 0</code>）：取方向向量 <code>v = (B, -A)</code>，直线上任一点 <code>P = (-C/A, 0)</code>（<code>|A| &gt; EPS</code>）或 <code>(0, -C/B)</code>（<code>|B| &gt; EPS</code>）；",
        "上包络模型（如可见直线、斜率优化几何版）：斜率升序、同斜率截距降序去重后，只需单调栈弹栈顶，代码量减半且常数更小，时间 <code>O(n log n)</code>。",
    ])],
    frame=[
        C(r'''// 将 Ax + By + C <= 0 转为左侧有效的有向直线 L(p, v)
// 验证：v = (B, -A)，取一点 Q，cross(v, Q - P) = B(y - y0) + A(x - x0) = Ax + By + C
// 所以要让左侧为 <= 0，应取反向 v = (-B, A)！
// 核对：cross((-B, A), (x-x0, y-y0)) = -B(y-y0) - A(x-x0) = -(Ax + By + C) >= 0 <=> Ax + By + C <= 0
L from_ineq(double A, double B, double C) {
    P v = {-B, A};
    P p = (fabs(A) > fabs(B)) ? P{-C / A, 0.0} : P{0.0, -C / B};
    return L(p, p + v);
}''', "一般线性不等式转有向半平面（符号推导防错）"),
        T(["约束形式", "转化方式与注意事项"], [
            ["<code>Ax + By + C ≤ 0</code>", "方向 <code>v = (-B, A)</code>；特判 <code>|A|, |B| &lt; EPS</code> 时的恒成立 / 无解"],
            ["<code>y ≥ kᵢx + bᵢ</code>", "方向 <code>v = (1, kᵢ)</code>，过点 <code>(0, bᵢ)</code>；单侧极角可用单调栈维护上包络"],
            ["无界可行域", "在半平面集里额外加入 <code>x ≥ -M, x ≤ M, y ≥ -M, y ≤ M</code> 四条外框边"],
        ]),
    ],
    cover="覆盖：不等式转半平面 / 上包络单调栈",
))

SEC.append(WALK(
    "用法 · 水平可见直线：半平面交退化为上包络单调栈",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3194" target="_blank" rel="noopener">洛谷 P3194 [HNOI2008] 水平可见直线</a> <span class="badge diff">省选/NOI-</span> —— 给出 <code>n ≤ 5×10⁴</code> 条直线 <code>y = Aᵢx + Bᵢ</code>，从 <code>y = +∞</code> 向下看，求能看到（存在一段非零长度不被其他直线盖住）的所有直线编号，升序输出。')],
    [("① 斜率去重与单调栈维护上包络",
      [C(r'''// 斜率升序；同斜率只保留截距 B 最大的一条（上面的完全盖住下面的）
sort(a.begin(), a.end(), [](const Line &u, const Line &v) {
    if (u.k != v.k) return u.k < v.k;
    return u.b > v.b;
});
// 交点横坐标：k1*x + b1 = k2*x + b2 => x = (b2 - b1) / (k1 - k2)
auto inter_x = [](const Line &u, const Line &v) {
    return (double)(v.b - u.b) / (double)(u.k - v.k);
};
vector<Line> st;
for (auto &ln : a) {
    if (!st.empty() && st.back().k == ln.k) continue; // 同斜率低截距直接忽略
    while (st.size() >= 2 && inter_x(st[st.size() - 2], ln) <= inter_x(st[st.size() - 2], st.back()) + EPS)
        st.pop_back();
    st.push_back(ln);
}''', "单调栈求上包络")],
      [P("等价于求全部半平面 <code>y ≥ Aᵢx + Bᵢ</code> 的交。按斜率升序（即极角升序）扫描，若新直线与次栈顶的交点横坐标 <code>≤</code> 栈顶与次栈顶的交点横坐标，说明栈顶直线被完全遮挡（或仅露一个零长度交点），直接弹出。")]),
     ("② 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-10;

struct Line {
    long long k, b;
    int id;
};

double inter_x(const Line &u, const Line &v) {
    return (double)(v.b - u.b) / (double)(u.k - v.k);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<Line> a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i].k >> a[i].b;
        a[i].id = i + 1;
    }
    sort(a.begin(), a.end(), [](const Line &u, const Line &v) {
        if (u.k != v.k) return u.k < v.k;
        return u.b > v.b;
    });
    vector<Line> st;
    for (const auto &ln : a) {
        if (!st.empty() && st.back().k == ln.k) continue;
        while (st.size() >= 2 &&
               inter_x(st[st.size() - 2], ln) <= inter_x(st[st.size() - 2], st.back()) + EPS) {
            st.pop_back();
        }
        st.push_back(ln);
    }
    vector<int> ans;
    for (const auto &ln : st) ans.push_back(ln.id);
    sort(ans.begin(), ans.end());
    for (int i = 0; i < (int)ans.size(); i++) {
        if (i) cout << ' ';
        cout << ans[i];
    }
    cout << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("用整数斜率 <code>k</code> 和截距 <code>b</code> 排序，只在求交点横坐标时转 <code>double</code>（也可写成交叉乘 <code>__int128</code> 彻底免去浮点误差），时间复杂度 <code>O(n log n)</code>。")])],
    [P("竞赛用法：当所有半平面都朝上（<code>y ≥ kx + b</code>）或都朝下时，直接化简为斜率排序 + 单调栈，避开 <code>atan2</code> 精度与外框设置；注意交点重合（<code>≤ +EPS</code>）也算不可见。")],
    cover="覆盖：上包络单调栈 / 洛谷 P3194",
    tags=["模型：上包络半平面交", "O(n log n)", "坑：三线共点弹出"],
    think=[
        ("在 P3194 中如果把弹出条件里的 <= inter_x(...) + EPS 误写成 < inter_x(...) - EPS，会在什么数据上出错？",
         "结论：在三条不同斜率的直线交于同一点（三线共点）时会多保留中间那条直线导致 WA。理由：题目要求必须能看到一条非零长度的线段才算可见；当三条直线交于同一点时，中间斜率的直线只在单个交点处触及上包络，可见长度为 0，应当弹出。常见错路：忽略「单点不算可见」的边界约定，直接抄常规凸包严格不等号。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("半平面交最容易犯的 4 个错", [
    "<b>错 1（先弹队头再弹队尾）：</b>顺序写反会在大转角反例下误删队头有效边，正确写法永远是先 <code>while (...) tl--</code> 再 <code>while (...) hd++</code>。",
    "<b>错 2（忘写首尾互删）：</b>主循环结束后未执行 <code>while (hd &lt; tl &amp;&amp; on_right(q[hd], pt[tl - 1])) tl--</code>，导致队尾残留失效边，凸多边形交错自交。",
    "<b>错 3（平行边未去重或反向平行除零）：</b>同极角两条平行线不按「更靠左优先」去重，或未特判 <code>fabs(cross(q[tl].v, q[tl-1].v)) &lt; EPS</code>，交点出现 <code>NaN</code>。",
    "<b>错 4（一般式不等式符号写反）：</b>把 <code>Ax + By + C ≤ 0</code> 误取方向 <code>(B, -A)</code> 而非 <code>(-B, A)</code>，导致有效区域全翻到右侧。",
]))

SEC.append(REPRO(
    "不看代码独立默写 S&amp;I 半平面交模板（极角排序去重 + 双端队列 + 首尾收口），用随机凸多边形与网格采样暴力面积对拍 500 组。",
    "刻意把主循环中的「先弹队尾再弹队头」互换，以及删掉循环后的首尾互删，观察对拍在第几组数据报错。",
))

M = MATH("数学补给：半平面交复杂度与一般式方向验证", [
    P("<b>复杂度来源</b>：排序耗时 <code>O(n log n)</code>。进入双端队列阶段后，每条去重后的半平面恰好被压入队尾一次，且至多从队头或队尾被弹出一次，因此双端队列维护阶段总操作次数严格不超过 <code>2n</code>，均摊 <code>O(n)</code>；求交与面积累加均为 <code>O(n)</code>。"),
    P("<b>空间估算</b>：每条直线结构体约 40 字节，<code>n = 10⁵</code> 时 <code>ls / q / pt</code> 三个数组合计约 <code>10⁵ × (40 + 40 + 16) ≈ 9.6 MB</code>，远低于常规 128 MB 限制。"),
    P("<b>方向向量口诀</b>：对有向直线 <code>v = (vₓ, vᵧ)</code>，左侧法向量为 <code>(-vᵧ, vₓ)</code>。若要表示 <code>Ax + By + C ≤ 0</code>，需要 <code>(-vᵧ)(x - x₀) + vₓ(y - y₀) ≥ 0</code> 与 <code>-A(x - x₀) - B(y - y₀) ≥ 0</code> 同号，令 <code>vₓ = -B, vᵧ = A</code> 即可一次写对。"),
])

CHECK = [
    "能口述半平面交 S&amp;I 算法的四个阶段：极角排序去重、先弹队尾、再弹队头、末了队头弹队尾。",
    "能把任意线性不等式 Ax + By + C ≤ 0 准确写成左侧有效的有向直线，不搞反方向。",
    "能判断何时需要加极大外框，以及何时可以直接退化为斜率排序单调栈。",
]

CH1 = CH(
    "[SCOI2015] 小凸想跑步", "P4250", "省选/NOI-", "https://www.luogu.com.cn/problem/P4250",
    [P("逆时针给出一个 <code>n ≤ 10⁵</code> 顶点的凸多边形 <code>P₀, P₁, …, Pₙ₋₁</code>。在多边形内均匀随机选一点 <code>Q</code>，求满足「<code>△QP₀P₁</code> 的面积不超过其他任意 <code>△QPᵢPᵢ₊₁</code> 面积」的概率，保留 4 位小数。")],
    sample="输入：\n4\n0 0\n2 0\n2 2\n0 2\n\n输出：\n0.2500",
    hint=[
        "把 △QP₀P₁ ≤ △QPᵢPᵢ₊₁ 用有向叉积展开，点 Q=(x, y) 只以一次项出现！",
        "所有约束加上原凸多边形本身的 n 条边，共同围出的半平面交面积除以原面积就是答案。",
    ],
    idea=[
        "由于 Q 在逆时针凸多边形内，对每条边 Pᵢ→Pᵢ₊₁，两倍面积等于 cross(Pᵢ₊₁ - Pᵢ, Q - Pᵢ) = (xᵢ₊₁ - xᵢ)y - (yᵢ₊₁ - yᵢ)x + cross(Pᵢ, Pᵢ₊₁)。",
        "要求 △QP₀P₁ ≤ △QPᵢPᵢ₊₁ 即 cross(P₁ - P₀, Q - P₀) - cross(Pᵢ₊₁ - Pᵢ, Q - Pᵢ) ≤ 0，整理为标准线性不等式 Ax + By + C ≤ 0。",
        "将其转为有向半平面，并与原凸多边形的 n 条逆时针有向边一起跑半平面交，输出 S_inter / S_poly，总复杂度 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-10;

struct P {
    double x, y;
    P operator+(const P &o) const { return {x + o.x, y + o.y}; }
    P operator-(const P &o) const { return {x - o.x, y - o.y}; }
    P operator*(double k) const { return {x * k, y * k}; }
};

double cross(P a, P b) { return a.x * b.y - a.y * b.x; }

struct L {
    P p, v;
    double ang;
    L() {}
    L(P a, P b) : p(a), v(b - a), ang(atan2(v.y, v.x)) {}
};

bool on_right(const L &l, P q) { return cross(l.v, q - l.p) < -EPS; }

P inter(const L &a, const L &b) {
    double t = cross(b.v, a.p - b.p) / cross(a.v, b.v);
    return a.p + a.v * t;
}

double half_plane_area(vector<L> &ls) {
    sort(ls.begin(), ls.end(), [](const L &a, const L &b) {
        if (fabs(a.ang - b.ang) > EPS) return a.ang < b.ang;
        return cross(a.v, b.p - a.p) < -EPS;
    });
    int m = 0;
    for (int i = 0; i < (int)ls.size(); i++) {
        if (i == 0 || fabs(ls[i].ang - ls[i - 1].ang) > EPS) ls[m++] = ls[i];
    }
    ls.resize(m);
    if (m < 3) return 0.0;
    vector<L> q(m + 5);
    vector<P> pt(m + 5);
    int hd = 0, tl = 0;
    q[0] = ls[0];
    for (int i = 1; i < m; i++) {
        while (hd < tl && on_right(ls[i], pt[tl - 1])) tl--;
        while (hd < tl && on_right(ls[i], pt[hd])) hd++;
        q[++tl] = ls[i];
        if (hd < tl) {
            if (fabs(cross(q[tl].v, q[tl - 1].v)) < EPS) return 0.0;
            pt[tl - 1] = inter(q[tl], q[tl - 1]);
        }
    }
    while (hd < tl && on_right(q[hd], pt[tl - 1])) tl--;
    if (tl - hd + 1 < 3) return 0.0;
    pt[tl] = inter(q[tl], q[hd]);
    double area = 0;
    for (int i = hd; i <= tl; i++) area += cross(pt[i], pt[i == tl ? hd : i + 1]);
    return fabs(area) * 0.5;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<P> a(n);
    for (int i = 0; i < n; i++) cin >> a[i].x >> a[i].y;
    double total = 0;
    for (int i = 0; i < n; i++) total += cross(a[i], a[(i + 1) % n]);
    total = fabs(total) * 0.5;

    vector<L> ls;
    ls.reserve(2 * n);
    for (int i = 0; i < n; i++) ls.emplace_back(a[i], a[(i + 1) % n]);

    // 边 0 的叉积表达式：-(y1-y0)x + (x1-x0)y + cross(P0, P1)
    double A0 = -(a[1].y - a[0].y), B0 = a[1].x - a[0].x, C0 = cross(a[0], a[1]);
    for (int i = 1; i < n; i++) {
        P u = a[i], v = a[(i + 1) % n];
        double Ai = -(v.y - u.y), Bi = v.x - u.x, Ci = cross(u, v);
        // 需要 (A0 - Ai)x + (B0 - Bi)y + (C0 - Ci) <= 0
        double A = A0 - Ai, B = B0 - Bi, C = C0 - Ci;
        if (fabs(A) < EPS && fabs(B) < EPS) {
            if (C > EPS) { cout << "0.0000\n"; return 0; }
            continue;
        }
        P dir = {-B, A};
        P p = (fabs(A) > fabs(B)) ? P{-C / A, 0.0} : P{0.0, -C / B};
        ls.emplace_back(p, p + dir);
    }
    cout << fixed << setprecision(4) << half_plane_area(ls) / total << "\n";
    return 0;
}''',
    explain=[
        ("double A0 = -(a[1].y - a[0].y), B0 = a[1].x - a[0].x, C0 = cross(a[0], a[1]);", "将 2*Area(Q, P0, P1) 展开成关于 Q=(x,y) 的一次函数 A0*x + B0*y + C0"),
        ("P dir = {-B, A};", "把 Ax + By + C <= 0 映射为左侧有效的有向直线方向"),
        ("fabs(A) < EPS && fabs(B) < EPS", "当两条边向量完全相等时，x、y 系数同时抵消，直接用常数项 C 判恒成立或无解"),
    ],
    pitfalls=[
        "不要漏掉原凸多边形自身的 n 条边界，否则交集可能溢出多边形外部甚至无界。",
        "若两条对边平行且等长，A 与 B 同时为 0，不特判直接求点 P 会发生除零。",
    ],
)

CH2 = CH(
    "[ZJOI2008] 瞭望塔", "P2600", "省选/NOI-", "https://www.luogu.com.cn/problem/P2600",
    [P("给出一条由 <code>n ≤ 300</code> 个横坐标严格递增的拐点 <code>(xᵢ, yᵢ)</code> 组成的地面折线。在区间 <code>[x₁, xₙ]</code> 内选定横坐标 <code>x</code> 建造竖直瞭望塔，要求塔顶能看到整条折线上每一个点（视线不被地面遮挡），求最小塔高（塔顶纵坐标减地面纵坐标），保留 3 位小数。")],
    sample="输入：\n6\n10 20 49 59 79 86\n0 10 10 0 10 0\n\n输出：\n14.500",
    hint=[
        "塔顶 (x, h) 能看到整条折线，等价于 (x, h) 位于每一段折线所在直线的上方（半平面交的上包络）！",
        "下凸函数（上包络）减去分段线性函数（地面折线），在每个无拐点子区间内都是线性的，极小值必取在断点处！",
    ],
    idea=[
        "把每一段地面折线 Pᵢ→Pᵢ₊₁ 视为有向直线（x 递增方向），塔顶必须满足位于所有这些直线的左侧（上方），构成一个下凸的上包络折线 U(x)。",
        "用半平面交（或斜率排序单调栈）求出上包络折线的所有顶点横坐标。",
        "在相邻断点之间，U(x) 与地面折线 G(x) 均是线性函数，故差值 U(x) - G(x) 在子区间内单调，最小值必然在「地面拐点 xᵢ」或「上包络顶点 x'ⱼ」处取得；枚举所有候选横坐标计算 U(x) - G(x) 取最小值即可，复杂度 O(n²)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-10;

struct Line {
    double k, b;
    double eval(double x) const { return k * x + b; }
};

double inter_x(const Line &u, const Line &v) {
    return (v.b - u.b) / (u.k - v.k);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<double> x(n), y(n);
    for (int i = 0; i < n; i++) cin >> x[i];
    for (int i = 0; i < n; i++) cin >> y[i];

    vector<Line> ls;
    for (int i = 0; i + 1 < n; i++) {
        double k = (y[i + 1] - y[i]) / (x[i + 1] - x[i]);
        double b = y[i] - k * x[i];
        ls.push_back({k, b});
    }
    sort(ls.begin(), ls.end(), [](const Line &u, const Line &v) {
        if (fabs(u.k - v.k) > EPS) return u.k < v.k;
        return u.b > v.b;
    });

    vector<Line> st;
    for (const auto &ln : ls) {
        if (!st.empty() && fabs(st.back().k - ln.k) <= EPS) continue;
        while (st.size() >= 2 &&
               inter_x(st[st.size() - 2], ln) <= inter_x(st[st.size() - 2], st.back()) + EPS) {
            st.pop_back();
        }
        st.push_back(ln);
    }

    auto upper_y = [&](double cx) {
        double res = -1e100;
        for (const auto &ln : st) res = max(res, ln.eval(cx));
        return res;
    };
    auto ground_y = [&](double cx) {
        for (int i = 0; i + 1 < n; i++) {
            if (cx >= x[i] - EPS && cx <= x[i + 1] + EPS) {
                return y[i] + (y[i + 1] - y[i]) * (cx - x[i]) / (x[i + 1] - x[i]);
            }
        }
        return y[0];
    };

    vector<double> cand = x;
    for (int i = 0; i + 1 < (int)st.size(); i++) {
        double ix = inter_x(st[i], st[i + 1]);
        if (ix >= x[0] - EPS && ix <= x[n - 1] + EPS) cand.push_back(ix);
    }

    double ans = 1e100;
    for (double cx : cand) ans = min(ans, upper_y(cx) - ground_y(cx));
    cout << fixed << setprecision(3) << max(0.0, ans) << "\n";
    return 0;
}''',
    explain=[
        ("while (st.size() >= 2 && ...)", "因为所有地面段 x 严格递增，半平面交退化为单调栈求上包络"),
        ("vector<double> cand = x;", "收集地面折线所有拐点与上包络所有交点作为最小高度差的候选横坐标"),
        ("upper_y(cx) - ground_y(cx)", "在每个候选横坐标处求上包络高度与地面高度之差，取全局最小"),
    ],
    pitfalls=[
        "漏掉上包络顶点作为候选横坐标，只枚举地面拐点 xᵢ 会错失最优建塔位置。",
        "上包络交点可能落在 [x₁, xₙ] 范围之外，必须做边界过滤，否则塔建到了村庄外面。",
    ],
)

LESSONS = [LESSON(
    147, "半平面交",
    "掌握有向直线表达半平面与 S&I 双端队列核心模板，并学会将线性不等式、上包络与可见性约束转化为半平面交求解。",
    80, ["半平面交", "极角排序", "双端队列"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：半平面交", "《算法竞赛进阶指南》计算几何章节"],
)]
