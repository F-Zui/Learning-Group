# -*- coding: utf-8 -*-
"""第 149 节 · 几何扫描线：三角形/圆面积并与平面最近点对进阶（三卡联动精简版）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("本节覆盖计算几何中的两大扫描/分治利器：前半部分把矩形扫描线推广到<b>带斜边的几何扫描线</b>（通过事件点切片与梯形中位线求三角形面积并，并在挑战题拓展到矩形加权扫描线与圆的异或并）；后半部分把<b>平面最近点对</b>推向 <code>n = 4×10⁵</code> 规模，讲清 6 点邻域上界与边分治边归并的严格 <code>O(n log n)</code> 实现。"))
SEC.append(Q("几何扫描线靠「事件点切片」把复杂交叠切成彼此无交叉的线性梯形带；平面最近点对靠「中线 6 点上界 + 按 y 归并」把二维距离搜索压到严格 O(n log n)。"))

# ================================================================ 主题 1：几何扫描线与三角形面积并
SEC.append(INTRO(
    "几何扫描线（梯形切片法）：解决斜边多边形面积并",
    what=[
        P("对于边平行于坐标轴的矩形面积并，只需把所有矩形的左右边界横坐标排序，再用线段树维护 <code>y</code> 轴覆盖长度即可。但对于<b>三角形或一般多边形</b>，斜边的纵坐标随 <code>x</code> 连续线性变化，无法把 <code>y</code> 轴做静态离散化。"),
        P("<b>几何扫描线</b>的做法是：把所有多边形的<b>顶点横坐标</b>与<b>所有边对的交点横坐标</b>收集起来并排序去重，记为 <code>x₀ &lt; x₁ &lt; … &lt; xₖ</code>。在任意相邻切片带 <code>[xᵢ, xᵢ₊₁]</code> 内部，没有任何两条边发生交叉，因此并集截面长度随 <code>x</code> 呈纯线性变化。"),
    ],
    can=[L([
        "精确求解 <code>n ≤ 100</code> 个三角形的面积并（无积分近似误差）：交点数 <code>M = O(n²)</code>，总时间 <code>O(M · n log n)</code>；",
        "推广到任意简单多边形面积并、梯形面积并；若图形为不相交的圆，则可用 <code>std::set</code> 动态维护扫描线上的弧段偏序做到 <code>O(n log n)</code>；",
        "适用边界：若三角形数量 <code>n</code> 达到上千且交点密集（<code>M ~ 10⁶</code>），切片法会超时，此时需改用格林公式分段或第 150 节的自适应辛普森积分。",
    ])],
    frame=[
        C(r'''// 1) 收集事件点：全部顶点 x + 全部异三角形边对交点 x，排序去重
// 2) 对每段 [x[i], x[i+1]] 取中位线 xm = (x[i] + x[i+1]) / 2
// 3) 求出每个三角形与竖线 x = xm 的纵坐标交区间 [lo, hi]
// 4) 对区间按左端点排序合并得总覆盖长 L，累加 L * (x[i+1] - x[i])''', "几何扫描线四步骨架"),
        T(["核心组件", "作用与复杂度"], [
            ["事件点集 <code>xs</code>", "所有三角形顶点与边对规范交点的横坐标，大小 <code>O(n²)</code>"],
            ["中位线截面 <code>x = xm</code>", "避开所有顶点与交点，与每个覆盖它的三角形恰交于两条非竖直边，单带 <code>O(n)</code>"],
            ["区间合并 <code>merge</code>", "排序合并全部 <code>[lo, hi]</code> 计算截面并总长 <code>L</code>，单带 <code>O(n log n)</code>"],
            ["梯形面积公式", "单带精确面积 <code>= (xᵢ₊₁ - xᵢ) · L</code>，无需计算左右两端点截面"],
        ]),
        DIAG("rangebars", cap="某切片中位线 x = xm 上 3 个三角形截得的 y 区间与合并覆盖（总长 = (6-1) + (8-7) = 6）",
             n=8, hi_label="截断 y 区间",
             items=[
                 ("△1 截段", 1, 4, "[1, 4]"),
                 ("△2 截段", 3, 6, "[3, 6]"),
                 ("△3 截段", 7, 8, "[7, 8]"),
                 ("并集覆盖", 1, 6, "段1: [1,6] 长5"),
             ],
             note="实际坐标为连续实数；按左端点升序扫描即可 O(k) 合并所有重叠区间"),
        DIAG("compare", cap="矩形线段树扫描线 vs 几何梯形扫描线",
             left=("矩形扫描线（轴对齐）", [
                 "事件点只有 2n 条竖边",
                 "相邻事件间 y 区间恒定不变",
                 "离散化 + 线段树维护 O(n log n)",
             ]),
             right=("几何梯形扫描线（含斜边）", [
                 "事件点含顶点与全部边对交点 O(n²)",
                 "带内 y 区间端点随 x 线性变化",
                 "取中位线区间合并，单带精准求梯形面积",
             ])),
    ],
    cover="覆盖：几何扫描线定义 / 中位线切片 / 与矩形扫描线对比",
    think=[
        ("在几何扫描线里，为什么不能像矩形面积并那样只把三角形顶点的横坐标作为事件点，而必须把「边与边的交点」也放进事件点集？",
         "结论：漏掉边与边的交点会导致切片内部出现轮廓交叉，截面长度不再是关于 x 的单一线性函数，梯形公式立刻失效。理由：若两条斜边在切片 (xᵢ, xᵢ₊₁) 内部交叉，截面并的上下轮廓在交点处发生斜率折拐，是分段线性而非线性函数，中位线高度乘以宽度不再等于真实面积。常见错路：只加入 3n 个顶点横坐标，在两三角形十字交叉样例上直接 WA。"),
    ],
))

SEC.append(DERIVE(
    "梯形中位线定理：为什么只需计算中位线截面就能得到精确面积",
    [P("问题：在相邻两个事件点 <code>[xL, xR]</code> 之间，多个三角形可能部分重叠形成凹凸不平的并集，为什么直接取中点 <code>xm = (xL + xR) / 2</code> 算一次区间并长度再乘 <code>(xR - xL)</code> 就能保证绝对精确？")],
    [("① 无交叉保证并集连通块退化为纯梯形",
      [P("因为全部顶点与边对交点的横坐标都已经作为事件点切开，所以在开区间 <code>(xL, xR)</code> 内，任何一条三角形边都不会中途开始、结束或与另一条边相交。于是所有穿过该带的边在 <code>(xL, xR)</code> 内保持严格的上下全序关系：并集被分解为若干互不相交的连通带，每一块的上边界与下边界都是<b>单一线段</b>，也就是一个标准直角梯形（含退化为三角形的情形）。")],
      [P("验证：两三角形 △A={(0,0),(4,0),(2,4)} 与 △B={(2,0),(6,0),(4,4)} 的斜边交于 (3,2)。把 x=3 加入事件点后，带 [2,3] 内并集上轮廓为一条直线段，带 [3,4] 内为另一条直线段，各自都是标准梯形。")]),
     ("② 中位线面积恒等式消除左右端点边界特判",
      [P("对单个左右平行边长为 <code>hL</code>、<code>hR</code>，宽为 <code>Δx = xR - xL</code> 的梯形，其面积为 <code>S = (hL + hR) / 2 · Δx</code>。因为上、下边界都是 <code>x</code> 的一次函数，中位线 <code>xm = (xL + xR) / 2</code> 处的高度恰好满足 <code>h_mid = (hL + hR) / 2</code>，所以 <code>S = h_mid · Δx</code>。进一步对所有互不相交的梯形求和，<code>∑ Sⱼ = (∑ h_mid,j) · Δx</code>，恰好等于中位线上的区间并总长度乘以带宽！")],
      [P("验证：不仅公式更短，而且 <code>xm</code> 严格位于 <code>(xL, xR)</code> 内部，绝不踩在任何顶点或交点上，省去了端点处「一条竖边或一个尖角同时被多条边接触」的全部特判。")])],
    [P("结论：收集全部顶点与边交点的横坐标切分平面后，每带仅需在中位线 <code>xm</code> 上做一次 <code>O(n log n)</code> 区间并即可精确求得三角形面积并。")],
    cover="覆盖：无交叉梯形分解 / 中位线精确面积证明",
    think=[
        ("如果三角形有一条边恰好是竖直的（a.x == b.x），在求中位线 x = xm 与该三角形的交区间时，跳过这条竖直边会漏掉它的面积贡献吗？",
         "结论：完全不会漏掉，而且必须跳过竖直边。理由：竖直边所在横坐标已经作为顶点事件点把平面切开，因此任何带的中位线 xm 都严格不等于该竖直边的 x 坐标；若该三角形覆盖 xm，那么竖线 x = xm 必然严格穿过该三角形的另外两条非竖直边，恰得到一上一下两个交点构成完整纵区间。常见错路：没判断 fabs(a.x - b.x) < EPS 就强行套斜率公式，导致除零产生 NaN。"),
    ],
))

SEC.append(WALK(
    "几何扫描线落地：三角形面积并",
    [P('例题 · [CQOI2005] 三角形面积并 · <a href="https://www.luogu.com.cn/problem/P4406" target="_blank" rel="noopener">洛谷 P4406</a> <span class="badge diff">省选/NOI-</span> —— 给出 <code>n ≤ 100</code> 个三角形的三个顶点坐标（绝对值 <code>≤ 10⁶</code>），求它们的面积并，保留 2 位小数。')],
    [("① 线段求交收集全部事件横坐标",
      [C(r'''bool seg_inter_x(P a, P b, P c, P d, double &ix) {
    // 快速排斥 + 跨立实验（仅需非平行规范/端点交点）
    if (max(a.x, b.x) < min(c.x, d.x) - EPS || max(c.x, d.x) < min(a.x, b.x) - EPS) return false;
    if (max(a.y, b.y) < min(c.y, d.y) - EPS || max(c.y, d.y) < min(a.y, b.y) - EPS) return false;
    P u = b - a, v = d - c;
    double den = cross(u, v);
    if (fabs(den) < EPS) return false; // 平行或共线，端点已作为顶点加入 xs
    double t = cross(c - a, v) / den;
    double s = cross(c - a, u) / den;
    if (t >= -EPS && t <= 1.0 + EPS && s >= -EPS && s <= 1.0 + EPS) {
        ix = a.x + u.x * t;
        return true;
    }
    return false;
}''', "求两线段交点横坐标")],
      [P("用参数方程 <code>t, s ∈ [0, 1]</code> 一次性完成相交判定与交点横坐标计算；平行共线时两线段重合端点已在顶点集合里，直接返回 <code>false</code> 避免除零。")]),
     ("② 中位线截面区间并累加面积",
      [C(r'''double slice_len(double xm) {
    vector<pair<double, double>> segs;
    for (int i = 0; i < n; i++) {
        if (xm <= tri[i].minx + EPS || xm >= tri[i].maxx - EPS) continue;
        double lo = 1e100, hi = -1e100;
        for (int e = 0; e < 3; e++) {
            P a = tri[i].p[e], b = tri[i].p[(e + 1) % 3];
            if (fabs(a.x - b.x) < EPS) continue;
            if ((a.x <= xm && xm <= b.x) || (b.x <= xm && xm <= a.x)) {
                double y = a.y + (b.y - a.y) * (xm - a.x) / (b.x - a.x);
                lo = min(lo, y);
                hi = max(hi, y);
            }
        }
        if (lo < hi - EPS) segs.push_back({lo, hi});
    }
    sort(segs.begin(), segs.end());
    double total = 0, curL = -1e100, curR = -1e100;
    for (auto &[l, r] : segs) {
        if (l > curR) { total += max(0.0, curR - curL); curL = l; curR = r; }
        else curR = max(curR, r);
    }
    return total + max(0.0, curR - curL);
}''', "中位线截面并长度计算"),
       DIAG("flow", cap="三角形面积并几何扫描线执行流程", items=[
           "读入 n 个三角形，记录各自 minx / maxx 并过滤退化三角形",
           {"c": "收集 3n 个顶点 x 与全部边对交点 x", "t": "构建事件点集并排序去重"},
           {"c": "xm = (xs[i] + xs[i+1]) * 0.5", "t": "遍历每个切片带求中位线"},
           {"c": "slice_len(xm) * (xs[i+1] - xs[i])", "t": "区间合并求并长并累加梯形面积"},
           "输出保留两位小数的总面积",
       ])],
      [P("先用 <code>tri[i].minx / maxx</code> 快速过滤不跨过 <code>xm</code> 的三角形，常数极小。")]),
     ("③ 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-9;

struct P {
    double x, y;
    P operator-(const P &o) const { return {x - o.x, y - o.y}; }
};

double cross(P a, P b) { return a.x * b.y - a.y * b.x; }

struct Tri {
    P p[3];
    double minx, maxx;
};

bool seg_inter_x(P a, P b, P c, P d, double &ix) {
    if (max(a.x, b.x) < min(c.x, d.x) - EPS || max(c.x, d.x) < min(a.x, b.x) - EPS) return false;
    if (max(a.y, b.y) < min(c.y, d.y) - EPS || max(c.y, d.y) < min(a.y, b.y) - EPS) return false;
    P u = b - a, v = d - c;
    double den = cross(u, v);
    if (fabs(den) < EPS) return false;
    double t = cross(c - a, v) / den;
    double s = cross(c - a, u) / den;
    if (t >= -EPS && t <= 1.0 + EPS && s >= -EPS && s <= 1.0 + EPS) {
        ix = a.x + u.x * t;
        return true;
    }
    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<Tri> tris;
    vector<double> xs;
    for (int i = 0; i < n; i++) {
        Tri t;
        for (int j = 0; j < 3; j++) cin >> t.p[j].x >> t.p[j].y;
        if (fabs(cross(t.p[1] - t.p[0], t.p[2] - t.p[0])) < EPS) continue;
        t.minx = min({t.p[0].x, t.p[1].x, t.p[2].x});
        t.maxx = max({t.p[0].x, t.p[1].x, t.p[2].x});
        for (int j = 0; j < 3; j++) xs.push_back(t.p[j].x);
        tris.push_back(t);
    }
    int m = (int)tris.size();
    for (int i = 0; i < m; i++) {
        for (int j = i + 1; j < m; j++) {
            if (tris[i].maxx < tris[j].minx - EPS || tris[j].maxx < tris[i].minx - EPS) continue;
            for (int e1 = 0; e1 < 3; e1++) {
                for (int e2 = 0; e2 < 3; e2++) {
                    double ix;
                    if (seg_inter_x(tris[i].p[e1], tris[i].p[(e1 + 1) % 3],
                                    tris[j].p[e2], tris[j].p[(e2 + 1) % 3], ix)) {
                        xs.push_back(ix);
                    }
                }
            }
        }
    }
    sort(xs.begin(), xs.end());
    vector<double> ux;
    for (double x : xs) {
        if (ux.empty() || x - ux.back() > EPS) ux.push_back(x);
    }
    double ans = 0;
    vector<pair<double, double>> segs;
    for (int k = 0; k + 1 < (int)ux.size(); k++) {
        double dx = ux[k + 1] - ux[k];
        if (dx <= EPS) continue;
        double xm = (ux[k] + ux[k + 1]) * 0.5;
        segs.clear();
        for (const auto &t : tris) {
            if (xm <= t.minx + EPS || xm >= t.maxx - EPS) continue;
            double lo = 1e100, hi = -1e100;
            for (int e = 0; e < 3; e++) {
                P a = t.p[e], b = t.p[(e + 1) % 3];
                if (fabs(a.x - b.x) < EPS) continue;
                if ((a.x <= xm && xm <= b.x) || (b.x <= xm && xm <= a.x)) {
                    double y = a.y + (b.y - a.y) * (xm - a.x) / (b.x - a.x);
                    lo = min(lo, y);
                    hi = max(hi, y);
                }
            }
            if (lo < hi - EPS) segs.push_back({lo, hi});
        }
        sort(segs.begin(), segs.end());
        double len = 0, curL = -1e100, curR = -1e100;
        for (const auto &s : segs) {
            if (s.first > curR) {
                len += max(0.0, curR - curL);
                curL = s.first;
                curR = s.second;
            } else {
                curR = max(curR, s.second);
            }
        }
        len += max(0.0, curR - curL);
        ans += len * dx;
    }
    cout << fixed << setprecision(2) << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("对 <code>n ≤ 100</code>，去重后事件点至多约几万个，但每对三角形交点先用 <code>minx/maxx</code> 外包围盒剪枝，实测几十毫秒内即可精确通过。")])],
    [P("竞赛用法：<code>n ≤ 100~200</code> 的三角形/梯形面积并首选本模板（解析精确，不担心辛普森积分漏尖角）；注意去重 <code>xs</code> 时不能用精确 <code>==</code> 而要用 <code>x - ux.back() &gt; EPS</code>。")],
    cover="覆盖：洛谷 P4406 / 三角形面积并模板",
    tags=["模型：几何扫描线", "O(n³ log n)", "坑：事件点浮点去重"],
    think=[
        ("在排序去重事件点 xs 时，如果直接调用 STL 的 std::unique(xs.begin(), xs.end()) 会有什么隐患？",
         "结论：会产生大量宽度约 1e-15 的伪切片带，既拖慢速度又可能因 xm 落在数值误差区产生错误截断。理由：同一交点由不同浮点运算算出时可能相差 1e-13，std::unique 按严格相等判定不会把它们合并，从而制造极窄缝隙。常见错路：套用整数离散化习惯直接 unique，导致极端重叠数据常数翻倍甚至 WA。"),
    ],
))

# ================================================================ 主题 2：平面最近点对进阶
SEC.append(INTRO(
    "平面最近点对进阶：边分治边按 y 归并达到严格 O(n log n)",
    what=[
        P("给定平面上 <code>n ≤ 4×10⁵</code> 个整点，求距离最近的两点距离平方 <code>D²</code>。朴素暴力 <code>O(n²)</code> 无法通过；标准分治法按 <code>x</code> 坐标二分为左右两半递归求解，再合并跨中线带状区域的点对。"),
        P("进阶考点在于：很多教材写法在每层合并时对带内点重新 <code>std::sort</code> 按 <code>y</code> 排序，导致总复杂度变成 <code>O(n log² n)</code>，在 <code>n = 4×10⁵</code> 且全共线/极密数据时容易卡常超时；必须在分治回溯时<b>顺手做线性归并排序（按 y 升序）</b>，把复杂度严格压到 <code>O(n log n)</code>。"),
    ],
    can=[L([
        "求 <code>n ≤ 4×10⁵</code> 个平面整点的最近点对距离平方：严格时间 <code>O(n log n)</code>，空间 <code>O(n)</code>；",
        "全程使用 <code>long long</code> 平方距离比较，零浮点精度误差；",
        "适用边界：若需要支持动态插点求最近邻或高维空间最近点，需改用第 110 节的 KD-Tree 或网格哈希。",
    ])],
    frame=[
        C(r'''// 递归契约：solve(l, r) 返回 [l, r] 内最小距离平方，并使 p[l..r] 按 y 升序排列
long long solve(int l, int r) {
    if (r - l <= 1) { /* 1~2 点直接特判并按 y 排好序 */ }
    int mid = (l + r) >> 1;
    long long mid_x = p[mid].x; // 务必在递归打乱顺序前记下中线 x！
    long long d2 = min(solve(l, mid), solve(mid + 1, r));
    // 1) 双指针线性归并 p[l..mid] 与 p[mid+1..r] 按 y 升序 -> 严格 O(r - l)
    // 2) 筛出满足 (p[i].x - mid_x)^2 < d2 的带状点集 strip
    // 3) 对 strip[i] 向后扫描 strip[j]，当 (dy)^2 >= d2 立即 break（至多检查 6 个点）
}''', "严格 O(n log n) 边分治边归并骨架"),
        T(["关键细节", "作用与注意事项"], [
            ["<code>mid_x = p[mid].x</code>", "必须在左右递归调用<b>之前</b>保存，因为递归后会把区间改成按 <code>y</code> 排序"],
            ["线性归并 <code>tmp[]</code>", "用全局复用缓冲区按 <code>y</code> 归并，取代 <code>std::sort</code> 消除一个 <code>log n</code>"],
            ["<code>dy * dy &gt;= d2</code> 剪枝", "带内点已按 <code>y</code> 有序，纵距平方一超标立刻 <code>break</code>，内层均摊 <code>O(1)</code>"],
        ]),
    ],
    cover="覆盖：平面最近点对 / 边分治边归并骨架",
))

SEC.append(DERIVE(
    "平面最近点对两个核心证明：6 点上界与归并去 log",
    [P("问题：合并阶段为什么只看横距小于 <code>d</code> 的带状点、对每个点向后枚举至多 6 个点就必然终止，且为什么把 <code>sort</code> 换成归并能省掉一个 <code>log n</code>？")],
    [("① 6 点上界（抽屉原理）",
      [P("设左右两半求得的最小距离为 <code>d = √d2</code>。跨中线的更优解两端点必满足 <code>|x - mid_x| &lt; d</code> 且 <code>|y₁ - y₂| &lt; d</code>。固定带中一点 <code>P = (x₀, y₀)</code>，只看 <code>y ∈ [y₀, y₀ + d)</code> 且 <code>x ∈ (mid_x - d, mid_x + d)</code> 的 <code>2d × d</code> 矩形区域。将其按列 4 等分（或左右各分 3 格共 6 个 <code>(2d/3) × (d/2)</code> 矩形，更好记的是左右各划为 4 个 <code>(d/2) × (d/2)</code> 正方形共 8 格——其实每侧 3 个 <code>(d/2) × (2d/3)</code> 格对角线长 <code>√((d/2)² + (2d/3)²) = (5/6)d &lt; d</code>）。由于同侧任意两点距离 <code>≥ d</code>，每个小格内至多落入 <b>1 个点</b>！去掉 <code>P</code> 自身，上方满足 <code>dy &lt; d</code> 的点绝对不超过 6 个（宽估也不超过 7 个）。")],
      [P("验证：无论总点数 <code>n</code> 是 100 还是 4×10⁵，内层循环对每个 <code>strip[i]</code> 执行次数都被常数 6 死死封顶。")]),
     ("② 主定理收口严格 O(n log n)",
      [P("递归前先按 <code>x</code> 排一次序耗时 <code>O(n log n)</code>。进入 <code>solve(l, r)</code> 后，归并排序左右子数组耗时 <code>O(len)</code>，提取带状点集 <code>O(len)</code>，每点向后最多看 6 次仍为 <code>O(len)</code>。递推式满足 <code>T(n) = 2T(n/2) + O(n)</code>，由主定理得严格 <code>T(n) = O(n log n)</code>。")],
      [P("验证：对比在每层对 <code>strip</code> 调用 <code>sort</code> 的 <code>T(n) = 2T(n/2) + O(n log n) = O(n log² n)</code>，<code>n = 4×10⁵</code> 时归并版减少约 18 倍比较次数。")])],
    [P("结论：先按 <code>x</code> 排序，分治回溯时线性按 <code>y</code> 归并，再在 <code>2d</code> 宽带状区域内利用 <code>dy² &lt; d2</code> 提前 <code>break</code>，严格 <code>O(n log n)</code> 零精度误差。")],
    cover="覆盖：抽屉原理 6 点上界 / 严格 O(n log n) 证明",
))

SEC.append(WALK(
    "用法 · 平面最近点对（加强加强版）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P7883" target="_blank" rel="noopener">洛谷 P7883 平面最近点对（加强加强版）</a> <span class="badge diff">提高+/省选-</span> —— 给出平面上 <code>n ≤ 4×10⁵</code> 个整点（<code>|xᵢ|, |yᵢ| ≤ 10⁷</code>），输出最近两点的欧氏距离的平方 <code>D²</code>（精确整数）。')],
    [("① 边分治边归并核心函数",
      [C(r'''long long solve(int l, int r) {
    if (l >= r) return INF;
    int mid = (l + r) >> 1;
    long long mid_x = p[mid].x; // 必须在递归修改 p[l..r] 的顺序前保存！
    long long d2 = min(solve(l, mid), solve(mid + 1, r));
    // 按 y 线性归并 p[l..mid] 与 p[mid+1..r]
    int i = l, j = mid + 1, k = l;
    while (i <= mid && j <= r) tmp[k++] = (p[i].y < p[j].y) ? p[i++] : p[j++];
    while (i <= mid) tmp[k++] = p[i++];
    while (j <= r) tmp[k++] = p[j++];
    for (int t = l; t <= r; t++) p[t] = tmp[t];

    int cnt = 0;
    for (int t = l; t <= r; t++) {
        long long dx = p[t].x - mid_x;
        if (dx * dx < d2) strip[cnt++] = p[t];
    }
    for (int a = 0; a < cnt; a++) {
        for (int b = a + 1; b < cnt; b++) {
            long long dy = strip[b].y - strip[a].y;
            if (dy * dy >= d2) break;
            d2 = min(d2, dist2(strip[a], strip[b]));
        }
    }
    return d2;
}''', "严格 O(n log n) 归并分治")],
      [P("注意判定 <code>dx * dx &lt; d2</code> 与 <code>dy * dy &gt;= d2</code> 全程用 <code>long long</code> 平方比较，不需要开根号，既快又无精度问题；若出现重合点，<code>d2</code> 变成 0 后所有 <code>dx * dx &lt; 0</code> 恒假，立即秒退。")]),
     ("② 完整程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long INF = (1LL << 62);

struct P { long long x, y; };

inline long long dist2(const P &a, const P &b) {
    long long dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

vector<P> p, tmp, strip;

long long solve(int l, int r) {
    if (l >= r) return INF;
    int mid = (l + r) >> 1;
    long long mid_x = p[mid].x;
    long long d2 = min(solve(l, mid), solve(mid + 1, r));

    int i = l, j = mid + 1, k = l;
    while (i <= mid && j <= r) tmp[k++] = (p[i].y < p[j].y) ? p[i++] : p[j++];
    while (i <= mid) tmp[k++] = p[i++];
    while (j <= r) tmp[k++] = p[j++];
    for (int t = l; t <= r; t++) p[t] = tmp[t];

    int cnt = 0;
    for (int t = l; t <= r; t++) {
        long long dx = p[t].x - mid_x;
        if (dx * dx < d2) strip[cnt++] = p[t];
    }
    for (int a = 0; a < cnt; a++) {
        for (int b = a + 1; b < cnt; b++) {
            long long dy = strip[b].y - strip[a].y;
            if (dy * dy >= d2) break;
            d2 = min(d2, dist2(strip[a], strip[b]));
        }
    }
    return d2;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    p.resize(n);
    tmp.resize(n);
    strip.resize(n);
    for (int i = 0; i < n; i++) cin >> p[i].x >> p[i].y;
    sort(p.begin(), p.end(), [](const P &a, const P &b) {
        return a.x != b.x ? a.x < b.x : a.y < b.y;
    });
    cout << solve(0, n - 1) << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("全局预分配 <code>tmp</code> 和 <code>strip</code> 避免递归内反复堆内存申请；总时间 <code>O(n log n)</code>，<code>4×10⁵</code> 点约 0.15 秒即可通过。")])],
    [P("竞赛用法：求平面最近点对一律用「归并保 y 有序 + 全局缓冲数组 + 平方距离比较」三件套，抗卡常且避免浮点误差。")],
    cover="覆盖：平面最近点对 / 洛谷 P7883",
    tags=["模型：分治最近点对", "O(n log n)", "坑：递归前记 mid_x"],
    think=[
        ("如果把 long long mid_x = p[mid].x 错写到两次递归调用 solve(l, mid) 和 solve(mid + 1, r) 的后面，会发生什么？",
         "结论：答案会随机 WA 或在特定数据上漏掉跨中线的最近点对。理由：solve(l, mid) 会把 p[l..mid] 从按 x 升序重排成按 y 升序，递归回来后 p[mid] 已经变成左半区纵坐标最大的点，它的横坐标不再是左右分界线，导致带状区域选错位置。常见错路：只检查合并逻辑没注意到递归已经就地修改了 p[mid]。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("几何扫描线与最近点对最容易犯的 4 个错", [
    "<b>错 1（几何扫描线漏加边交点）：</b>只放顶点横坐标，两斜边在带内交叉导致中位线公式失真；必须枚举所有异三角形边对求规范交点。",
    "<b>错 2（最近点对把 mid_x 放在递归之后取）：</b>递归把子数组改成按 <code>y</code> 排序，之后取的 <code>p[mid].x</code> 已不是分界线。",
    "<b>错 3（最近点对在每层递归内 new vector 或 sort）：</b><code>n = 4×10⁵</code> 时既增加 <code>log n</code> 复杂度又触发大量堆分配，极易 TLE。",
    "<b>错 4（矩形扫描线同 x 事件顺序颠倒）：</b>开区间边界的矩形覆盖（如 P1502 边界不算），同横坐标处必须先处理减量事件（移出）再处理增量事件（进入）。",
]))

SEC.append(REPRO(
    "独立默写三角形面积并（事件点 + 中位线区间合并）与平面最近点对（边分治边归并），分别用 2D 网格采样 / O(n²) 暴力对拍 500 组。",
    "在 P7883 中把全部点放在同一竖直线上（x 全相同，y 随机），检验你的分治归并是否依然保持 O(n log n) 不退化。",
))

M = MATH("数学补给：事件点上界与 6 点抽屉证明细节", [
    P("<b>三角形面积并复杂度</b>：<code>n</code> 个三角形共 <code>3n</code> 条边，两两相交最多产生 <code>C(3n, 2) = O(n²)</code> 个事件点；实际上若任意两个三角形最多产生 6 个交点，<code>n = 100</code> 时交点上限不超过 <code>3×10⁴</code>，配合外包围盒剪枝往往只有数千切片带。"),
    P("<b>最近点对抽屉覆盖验证</b>：矩形 <code>[mid_x - d, mid_x + d] × [y₀, y₀ + d]</code> 沿中线分为左右两块 <code>d × d</code>，每块纵切 2 等分、横切 3 等分得 6 个 <code>(d/2) × (d/3)</code> 小格（或直接 2×2 共 4 格，对角线 <code>(√2/2)d ≈ 0.707d &lt; d</code>）。因此左右两块合计至多容纳 <code>4 + 4 = 8</code> 个点，扣除点 <code>P</code> 本身至多 7 个，更精细的圆堆积界为 6 个。"),
])

CHECK = [
    "能解释为何几何扫描线要加入全部边对交点，并推导出中位线高度乘带宽等于梯形面积。",
    "能独立写出边分治边按 y 归并的严格 O(n log n) 平面最近点对代码，且记得在递归前保存 mid_x。",
    "能区分矩形轴对齐扫描线（线段树）、三角形几何扫描线（中位线切片）与圆扫描线（set 维护上下弧偏序）的适用场景。",
]

CH1 = CH(
    "窗口的星星", "P1502", "提高+/省选-", "https://www.luogu.com.cn/problem/P1502",
    [P("多组数据（<code>T ≤ 10</code>）：平面上有 <code>n ≤ 10⁴</code> 颗星星 <code>(xᵢ, yᵢ)</code> 亮度为 <code>lᵢ</code>。有一个边平行于坐标轴的 <code>W × H</code> 矩形窗口（<b>窗口边界上的星星不算</b>），求窗口内星星亮度总和的最大值。")],
    sample="输入：\n1\n3 5 4\n1 2 3\n2 3 2\n6 3 1\n\n输出：\n5",
    hint=[
        "反过来想：固定一颗星星 (x, y)，把窗口右上角 (X, Y) 放在什么矩形区域内，这颗星星会严格落在窗口内部？",
        "把每颗星星转化成一个带权矩形，问题就变成了经典的「矩形加权扫描线 + 线段树求全局最大值」！",
    ],
    idea=[
        "若窗口表示为 (X - W, X) × (Y - H, Y)（边界不算），则整点 (x, y) 严格在窗口内等价于 x < X < x + W 且 y < Y < y + H；因为可微调 0.5，对所有整点这等价于闭矩形 [x, x + W - 1] × [y, y + H - 1]（当 W=0 或 H=0 时答案为 0）。",
        "对每颗星星生成两条竖直扫描事件：在 x 处对 y 区间 [y, y + H - 1] 加 +l，在 x + W 处减 -l；将所有 y 与 y + H - 1 离散化。",
        "按事件 x 升序排序（同 x 时先处理减量 -l 再处理增量 +l），用带懒标记的线段树维护区间加与全局最大值，每处理完一个事件更新答案。总时间 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Event {
    long long x, y1, y2, w;
    bool operator<(const Event &o) const {
        if (x != o.x) return x < o.x;
        return w < o.w; // 同 x 先减后加，保证开边界不相交
    }
};

struct SegTree {
    int n;
    vector<long long> mx, tag;
    SegTree(int n) : n(n), mx(4 * n + 5, 0), tag(4 * n + 5, 0) {}
    void apply(int p, long long v) { mx[p] += v; tag[p] += v; }
    void push(int p) {
        if (tag[p]) {
            apply(p << 1, tag[p]);
            apply(p << 1 | 1, tag[p]);
            tag[p] = 0;
        }
    }
    void update(int p, int l, int r, int ql, int qr, long long v) {
        if (ql <= l && r <= qr) { apply(p, v); return; }
        push(p);
        int mid = (l + r) >> 1;
        if (ql <= mid) update(p << 1, l, mid, ql, qr, v);
        if (qr > mid) update(p << 1 | 1, mid + 1, r, ql, qr, v);
        mx[p] = max(mx[p << 1], mx[p << 1 | 1]);
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n;
        long long W, H;
        cin >> n >> W >> H;
        vector<Event> ev;
        vector<long long> ys;
        for (int i = 0; i < n; i++) {
            long long x, y, l;
            cin >> x >> y >> l;
            if (W <= 0 || H <= 0) continue;
            ev.push_back({x, y, y + H - 1, l});
            ev.push_back({x + W, y, y + H - 1, -l});
            ys.push_back(y);
            ys.push_back(y + H - 1);
        }
        if (ev.empty()) { cout << 0 << "\n"; continue; }
        sort(ys.begin(), ys.end());
        ys.erase(unique(ys.begin(), ys.end()), ys.end());
        sort(ev.begin(), ev.end());
        int m = (int)ys.size();
        SegTree st(m);
        long long ans = 0;
        for (const auto &e : ev) {
            int l = (int)(lower_bound(ys.begin(), ys.end(), e.y1) - ys.begin()) + 1;
            int r = (int)(lower_bound(ys.begin(), ys.end(), e.y2) - ys.begin()) + 1;
            st.update(1, 1, m, l, r, e.w);
            ans = max(ans, st.mx[1]);
        }
        cout << ans << "\n";
    }
    return 0;
}''',
    explain=[
        ("ev.push_back({x, y, y + H - 1, l});", "整点边界不计入，等价于闭区间 [y, y + H - 1] 与半开区间 [x, x + W)"),
        ("return w < o.w;", "同一横坐标 x 处先执行 -l 再执行 +l，防止相距恰为 W 的两颗星被误算在同一个窗口内"),
        ("st.update(1, 1, m, l, r, e.w);", "线段树维护离散化后的 y 轴区间加与全局最大亮度"),
    ],
    pitfalls=[
        "忘记使用 long long 存坐标（x + W 可能超过 32 位 int 上限）与亮度总和。",
        "把区间写成 [y, y + H] 或把同 x 事件排序写成先加后减，导致边界上的星星被错算进去。",
    ],
)

CH2 = CH(
    "[JLOI2016] 圆的异或并", "P3268", "省选/NOI-", "https://www.luogu.com.cn/problem/P3268",
    [P("平面上有 <code>n ≤ 2×10⁵</code> 个圆（整点圆心、整半径），保证任意两圆<b>互不相交</b>（只可能相离或严格包含）。定义「异或并」为被奇数个圆覆盖的区域，求异或并总面积除以 <code>π</code> 的精确整数值。")],
    sample="输入：\n2\n0 0 2\n0 0 1\n\n输出：\n3",
    hint=[
        "两圆不相交意味着所有圆按包含关系构成一棵森林：奇数层圆加 +r²，偶数层圆减 -r²！",
        "用扫描线从左到右扫描每个圆的左右端点，在 std::set 里动态维护当前被扫描线切到的上下半圆弧，查询新圆紧邻上方的那条弧就能 O(log n) 确定它的嵌套奇偶层！",
    ],
    idea=[
        "把每个圆 i 拆成上下两段半圆弧 (i, +1) 与 (i, -1)，分别在左端点 xᵢ - rᵢ 触发插入事件、右端点 xᵢ + rᵢ 触发删除事件。",
        "用全局变量 cur_x 记录当前扫描线横坐标，在 std::set 中按当前 y(cur_x) 排序维护所有活跃半圆弧（因为圆两两不相交，任意两段活跃弧的相对上下顺序在共存期间永不反转！）。",
        "插入圆 i 时，查找 set 中在 (i, +1) 紧邻上方的弧 it：若 it 不存在则 i 在第 1 层（奇，符号 +1）；若 it 是某圆 p 的上半弧，则 i 直接被 p 包含，sign[i] = -sign[p]；若 it 是某圆 q 的下半弧，则 i 与 q 同父同层，sign[i] = sign[q]。总时间 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-9;

struct Cir { long long x, y, r; };
vector<Cir> c;
double cur_x;

struct Arc {
    int id, dir; // dir = +1 上半弧, -1 下半弧
    double eval_y() const {
        double dx = cur_x - (double)c[id].x;
        double rad = (double)c[id].r;
        double dy = sqrt(max(0.0, rad * rad - dx * dx));
        return (double)c[id].y + dir * dy;
    }
    bool operator<(const Arc &o) const {
        double y1 = eval_y(), y2 = o.eval_y();
        if (fabs(y1 - y2) > EPS) return y1 < y2;
        if (id != o.id) return id < o.id;
        return dir < o.dir;
    }
};

struct Event {
    long long x;
    int id, type; // +1 插入, -1 删除
    bool operator<(const Event &o) const {
        if (x != o.x) return x < o.x;
        return type < o.type; // 若有极近端点先删后插
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    c.resize(n);
    vector<Event> ev;
    ev.reserve(2 * n);
    for (int i = 0; i < n; i++) {
        cin >> c[i].x >> c[i].y >> c[i].r;
        ev.push_back({c[i].x - c[i].r, i, 1});
        ev.push_back({c[i].x + c[i].r, i, -1});
    }
    sort(ev.begin(), ev.end());

    set<Arc> s;
    vector<int> sgn(n, 0);
    long long ans = 0;
    for (const auto &e : ev) {
        cur_x = (double)e.x;
        if (e.type == 1) {
            auto it = s.upper_bound({e.id, 1});
            if (it == s.end()) sgn[e.id] = 1;
            else if (it->dir == 1) sgn[e.id] = -sgn[it->id]; // 紧邻上方是外层圆的上半弧
            else sgn[e.id] = sgn[it->id];                    // 紧邻上方是兄弟圆的下半弧
            ans += 1LL * sgn[e.id] * c[e.id].r * c[e.id].r;
            s.insert({e.id, -1});
            s.insert({e.id, 1});
        } else {
            s.erase({e.id, -1});
            s.erase({e.id, 1});
        }
    }
    cout << ans << "\n";
    return 0;
}''',
    explain=[
        ("double dy = sqrt(max(0.0, rad * rad - dx * dx));", "在端点处 rad² - dx² 可能因浮点误差出现 -1e-12，必须与 0 取 max 防止 NaN"),
        ("if (it->dir == 1) sgn[e.id] = -sgn[it->id];", "上方紧邻弧为上半弧说明位于该圆内部，奇偶性取反；为下半弧说明是同层兄弟，奇偶性相同"),
        ("ans += 1LL * sgn[e.id] * c[e.id].r * c[e.id].r;", "面积除以 π 恰好等于 ±r²，全程 64 位整数累加零精度误差"),
    ],
    pitfalls=[
        "忘记保证 rad² - dx² >= 0，在圆的左右切点处 sqrt(-0.0) 出现 NaN 导致 std::set 破坏红黑树有序性而 RE/WA。",
        "Arc::operator< 在 y1 与 y2 相等时必须继续比较 (id, dir)，否则同一个圆的上下两半弧在左端点重合会被 set 误判为相等元素而插入失败！",
    ],
)

LESSONS = [LESSON(
    149, "几何扫描线：三角形/圆面积并与平面最近点对进阶",
    "掌握斜边三角形面积并的几何扫描线（事件点 + 中位线切片）、不相交圆扫描线建树，以及严格 O(n log n) 边分治边归并的平面最近点对。",
    80, ["几何扫描线", "面积并", "平面最近点对"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：扫描线与平面最近点对", "《算法竞赛进阶指南》扫描线章节"],
)]
