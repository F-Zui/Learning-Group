# -*- coding: utf-8 -*-
"""第 145 节 · 平面几何基础深化：直线、线段相交、多边形与 Pick 定理"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("在向量点积、叉积与凸包的基础上，平面计算几何进一步落实到三类高频基础工具：线段相交判定（快速排斥 + 跨立实验）、任意简单多边形的点包含判定（射线法 / 环绕数），以及整数级精确的多边形面积（鞋带公式）与格点计数（Pick 定理）。本节按这三个主题依次展开，并全部给出零浮点误差的整数实现框架。"))
SEC.append(Q("能用整数点积和叉积解决的判定绝不引入浮点数：线段相交靠「快速排斥 + 双向跨立」，多边形包含靠「下闭上开射线法」，面积与格点靠「鞋带公式 + Pick 定理」。"))

# ================================================================ 主题 1：直线、点线位置与线段相交
SEC.append(INTRO(
    "点线位置与线段相交：快速排斥实验与双向跨立实验",
    what=[P("给定两条线段 AB 与 CD，判断它们是否存在公共点（含端点重合或部分重叠）分为两个阶段：第一步<b>快速排斥实验</b>检查两线段的外接坐标轴矩形是否相交；第二步<b>双向跨立实验</b>利用叉积符号检查 C、D 是否分别位于直线 AB 的异侧（或在线上），同时 A、B 也位于直线 CD 的异侧（或在线上）。此外，点 P 位于线段 AB 上当且仅当 (P - A) × (P - B) = 0 且 (P - A) · (P - B) ≤ 0。")],
    can=[L(["<b>O(1) 精确判交</b>：在整数坐标 |x|, |y| ≤ 10⁹ 下，用 64 位整数计算单次叉积并取符号函数 <code>sgn</code> 相乘，零精度误差且不溢出；",
            "<b>通用几何基元</b>：支撑扫描线判交、多边形交集、射线判包含及线段覆盖等各类计算几何题；注意区分「规范相交」（交点在两线段内部）与「非规范相交」（含端点或共线重叠）。"])],
    frame=[C(r'''struct Pt { long long x, y; };
Pt operator-(const Pt &a, const Pt &b) { return {a.x - b.x, a.y - b.y}; }
long long cross(const Pt &a, const Pt &b) { return a.x * b.y - a.y * b.x; }
long long dot(const Pt &a, const Pt &b) { return a.x * b.x + a.y * b.y; }
int sgn(long long v) { return (v > 0) - (v < 0); }

bool on_seg(const Pt &p, const Pt &a, const Pt &b) {
    return cross(a - p, b - p) == 0 && dot(a - p, b - p) <= 0;
}

bool seg_intersect(const Pt &a, const Pt &b, const Pt &c, const Pt &d) {
    // 1. 快速排斥实验
    if (max(a.x, b.x) < min(c.x, d.x) || max(c.x, d.x) < min(a.x, b.x) ||
        max(a.y, b.y) < min(c.y, d.y) || max(c.y, d.y) < min(a.y, b.y))
        return false;
    // 2. 双向跨立实验（用 sgn 避免两叉积相乘爆 long long）
    int c1 = sgn(cross(b - a, c - a)), c2 = sgn(cross(b - a, d - a));
    int c3 = sgn(cross(d - c, a - c)), c4 = sgn(cross(d - c, b - c));
    return c1 * c2 <= 0 && c3 * c4 <= 0;
}''', "整数版点线关系与线段相交模板"),
           T(["判定任务", "充要条件（全整数无误差）"], [
               ["点 P 在线段 AB 上", "cross(A - P, B - P) == 0 且 dot(A - P, B - P) ≤ 0"],
               ["规范相交（不含端点）", "c1 * c2 &lt; 0 且 c3 * c4 &lt; 0（此时必然通过快速排斥）"],
               ["非规范相交（含端点/共线）", "通过快速排斥实验 且 c1 * c2 ≤ 0 且 c3 * c4 ≤ 0"],
               ["直线 AB 与 CD 交点", "先判 cross(B-A, D-C) ≠ 0，交点 A + t(B-A)，t = ((C-A)×(D-C))/((B-A)×(D-C))"],
           ]),
           DIAG("steps", cap="线段相交判定三阶段流程", items=[
               "外接矩形检查（快速排斥）",
               "双向叉积符号（跨立实验）",
               "依据等号区分规范 / 端点相交",
           ])],
    cover="覆盖：点在线段上 / 快速排斥 / 双向跨立",
    think=[
        ("在判断包含端点和共线情况的线段相交时，为什么不能省略快速排斥实验、只做双向跨立实验？",
         "结论：省略快速排斥实验会把「共线但互不重叠」的两条分离线段误判为相交。理由：当四点 A(0,0)、B(1,0)、C(2,0)、D(3,0) 共线时，四个叉积 c1, c2, c3, c4 全部为 0，双向跨立实验的 c1 * c2 ≤ 0 与 c3 * c4 ≤ 0 全部为真，但两线段实际上相距 1 个单位并无交点；快速排斥实验用 max(0, 1) < min(2, 3) 立刻将其拦截为不相交。常见错路：只记住叉积异号口诀，漏掉共线分离边界。"),
    ],
))

SEC.append(DERIVE(
    "线段相交推导：为什么双向跨立与快速排斥缺一不可",
    [P("问题：两条线段各自确定一条无限延伸的直线，仅靠叉积符号怎样严密区分「真交于线段内」「只交于延长线」「端点接触」和「共线分离」四种几何构型？")],
    [("① 单向跨立为什么不够",
      [P("叉积 (B - A) × (C - A) 与 (B - A) × (D - A) 异号，只能说明点 C、D 分别在无限长直线 AB 的两侧，即<b>直线 AB 穿过了线段 CD</b>，并不能保证交点落在线段 AB 内部。取 A(0,0), B(1,0), C(2,-1), D(2,1)：直线 AB（x 轴）穿过 CD，但线段 AB 与 CD 毫不相干。因此必须对称地再做一次直线 CD 对线段 AB 的跨立实验。")],
      [P("验证：对上述反例，(D - C) × (A - C) = (0, 2) × (-2, 1) = 4 &gt; 0，(D - C) × (B - C) = (0, 2) × (-1, 1) = 2 &gt; 0，同号，第二次跨立立刻将其排除。")]),
     ("② 规范相交与边界特例的完备性",
      [P("若四个叉积均非零且双向严格异号，两线段必交于严格内点（规范相交）。若至少有一个叉积为 0，说明某端点落在另一条直线上：在不共线时，另一侧跨立实验恰好等价于该端点落在线段投影区间内；在四点全共线时，四个叉积均为 0，快速排斥实验检查 x 投影与 y 投影区间是否同时有交，恰为共线线段有公共点的充要条件。")],
      [DIAG("compare", cap="规范相交 vs 非规范相交（含端点与共线）判定对比",
            left=("规范相交（严格内部交点）", [
                "要求 c1 * c2 < 0 且 c3 * c4 < 0",
                "不可能出现四点共线或端点接触",
                "此时快速排斥可作加速，但逻辑上非必需",
            ]),
            right=("非规范相交（允许端点 / 共线重叠）", [
                "要求 c1 * c2 <= 0 且 c3 * c4 <= 0",
                "必须前置快速排斥实验兜底共线分离",
                "交点可以是单个端点或一整段重合区间",
            ]))])],
    [P("结论：「快速排斥 + 双向跨立（含等号）」构成非规范线段相交的充要条件；去掉等号即为规范相交的充要条件。")],
    cover="覆盖：双向跨立必要性 / 规范与非规范充要性",
    think=[
        ("当坐标范围达到 |x|, |y| ≤ 10⁹ 时，为什么必须把叉积先通过 sgn() 转成 -1/0/1 再相乘，而不能直接写 cross(b-a, c-a) * cross(b-a, d-a) <= 0？",
         "结论：直接把两个叉积相乘会严重超出 64 位整数范围导致符号反转 WA。理由：当坐标绝对值为 10⁹ 时，差向量分量可达 2×10⁹，单次叉积可达 4×10¹⁸（仍在 long long 约 9.2×10¹⁸ 范围内，若坐标为 ±10⁹ 则建议用 __int128 或注意最大值为 4×10¹⁸）；但把两个 10¹⁸ 级别的叉积直接相乘会达到 10³⁶，必然发生 64 位有符号整数溢出。先调用 sgn() 压到 {-1, 0, 1} 后相乘，结果只在 {-1, 0, 1} 中，彻底杜绝溢出。常见错路：随手把两个 long long 叉积直接相乘判 <= 0。"),
    ],
))

SEC.append(WALK(
    "线段相交落地：扫描线定位唯一需要删去的相交线段",
    [P('例题 · [USACO19OPEN] Cow Steeplechase II S · <a href="https://www.luogu.com.cn/problem/P5428" target="_blank" rel="noopener">洛谷 P5428</a> <span class="badge diff">提高+</span> —— 给定平面上 N ≤ 10⁵ 条线段（坐标为 [0, 10⁹] 整数），已知删去其中某一条线段后剩余所有线段两两不相交（含端点不重合），求所有可删去线段中的最小编号。')],
    [("① 扫描线 + set 查找第一对相交线段",
      [C(r'''// 活跃线段按当前扫描线 curX 处的纵坐标升序排入 set
long long curX;
double eval_y(const Seg &s) {
    if (s.a.x == s.b.x) return (double)s.a.y;
    return s.a.y + (double)(s.b.y - s.a.y) * (curX - s.a.x) / (s.b.x - s.a.x);
}
struct Cmp {
    bool operator()(int i, int j) const {
        double yi = eval_y(segs[i]), yj = eval_y(segs[j]);
        if (fabs(yi - yj) > 1e-12) return yi < yj;
        return i < j;
    }
};''', "扫描线动态比较器")],
      [P("在发现第一对相交线段之前，所有活跃线段互不相交，它们在扫描线上的上下相对顺序不会改变，因此 set 只需维护相邻前驱与后继并在插入/删除时做 O(1) 次 seg_intersect 检查。")]) ,
     ("② 星型相交图与 O(N) 确定最小可删编号",
      [C(r'''// 找到第一对相交线段 (p1, p2) 且令 p1 < p2
if (p1 > p2) swap(p1, p2);
int cnt2 = 0;
for (int i = 1; i <= n; ++i) {
    if (i != p2 && seg_intersect(segs[p2].a, segs[p2].b, segs[i].a, segs[i].b))
        ++cnt2;
}
cout << (cnt2 > 1 ? p2 : p1) << '\n';''', "O(N) 确定唯一或最小编号")],
      [P("由于删掉一条线段就能消除所有相交，相交关系图必为星型图（或仅有一条边）；若编号较大的 p2 与超过 1 条线段相交，则 p2 必是唯一星心，否则 p1 一定可删且编号更小。")]) ,
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Pt { long long x, y; };
Pt operator-(const Pt &a, const Pt &b) { return {a.x - b.x, a.y - b.y}; }
long long cross(const Pt &a, const Pt &b) { return a.x * b.y - a.y * b.x; }
int sgn(long long v) { return (v > 0) - (v < 0); }

bool seg_intersect(const Pt &a, const Pt &b, const Pt &c, const Pt &d) {
    if (max(a.x, b.x) < min(c.x, d.x) || max(c.x, d.x) < min(a.x, b.x) ||
        max(a.y, b.y) < min(c.y, d.y) || max(c.y, d.y) < min(a.y, b.y))
        return false;
    int c1 = sgn(cross(b - a, c - a)), c2 = sgn(cross(b - a, d - a));
    int c3 = sgn(cross(d - c, a - c)), c4 = sgn(cross(d - c, b - c));
    return c1 * c2 <= 0 && c3 * c4 <= 0;
}

struct Seg { Pt a, b; };
struct Event {
    long long x;
    int type, id; // type = 0 插入，1 删除
    bool operator<(const Event &o) const {
        if (x != o.x) return x < o.x;
        return type < o.type;
    }
};

const int MAXN = 100005;
Seg segs[MAXN];
long long curX;

double eval_y(const Seg &s) {
    if (s.a.x == s.b.x) return (double)s.a.y;
    return s.a.y + (double)(s.b.y - s.a.y) * (double)(curX - s.a.x) / (double)(s.b.x - s.a.x);
}

struct Cmp {
    bool operator()(int i, int j) const {
        double yi = eval_y(segs[i]), yj = eval_y(segs[j]);
        if (fabs(yi - yj) > 1e-12) return yi < yj;
        return i < j;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<Event> ev;
    ev.reserve(2 * n);
    for (int i = 1; i <= n; ++i) {
        cin >> segs[i].a.x >> segs[i].a.y >> segs[i].b.x >> segs[i].b.y;
        if (segs[i].a.x > segs[i].b.x || (segs[i].a.x == segs[i].b.x && segs[i].a.y > segs[i].b.y))
            swap(segs[i].a, segs[i].b);
        ev.push_back({segs[i].a.x, 0, i});
        ev.push_back({segs[i].b.x, 1, i});
    }
    sort(ev.begin(), ev.end());

    set<int, Cmp> active;
    vector<set<int, Cmp>::iterator> pos(n + 1);
    int p1 = -1, p2 = -1;

    for (const auto &e : ev) {
        curX = e.x;
        int id = e.id;
        if (e.type == 0) {
            auto it = active.insert(id).first;
            pos[id] = it;
            if (it != active.begin()) {
                int prv = *prev(it);
                if (seg_intersect(segs[prv].a, segs[prv].b, segs[id].a, segs[id].b)) {
                    p1 = prv; p2 = id; break;
                }
            }
            if (next(it) != active.end()) {
                int nxt = *next(it);
                if (seg_intersect(segs[nxt].a, segs[nxt].b, segs[id].a, segs[id].b)) {
                    p1 = nxt; p2 = id; break;
                }
            }
        } else {
            auto it = pos[id];
            if (it != active.begin() && next(it) != active.end()) {
                int prv = *prev(it), nxt = *next(it);
                if (seg_intersect(segs[prv].a, segs[prv].b, segs[nxt].a, segs[nxt].b)) {
                    p1 = prv; p2 = nxt; break;
                }
            }
            active.erase(it);
        }
    }

    if (p1 > p2) swap(p1, p2);
    int cnt2 = 0;
    for (int i = 1; i <= n; ++i) {
        if (i != p2 && seg_intersect(segs[p2].a, segs[p2].b, segs[i].a, segs[i].b))
            ++cnt2;
    }
    cout << (cnt2 > 1 ? p2 : p1) << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总时间复杂度 O(N log N)，空间复杂度 O(N)；扫描线阶段用 set 迭代器缓存 pos[id]，避免删除时因浮点 y 坐标微小扰动导致 active.find(id) 查找失败。")])],
    [P("竞赛用法：多线段判交标准套路是「扫描线 + 平衡树维护相邻前驱后继 + 迭代器数组 pos[]」，配合纯整数 seg_intersect 精确验证。")],
    cover="覆盖：洛谷 P5428 / 线段相交 + 扫描线",
    tags=["模型：线段判交与扫描线", "O(N log N)", "坑：事件顺序与迭代器删除"],
    think=[
        ("在 P5428 的扫描线事件排序中，为什么同一横坐标 x 处必须把「左端点插入（type = 0）」排在「右端点删除（type = 1）」之前？",
         "结论：为了捕获在横坐标 x 处恰好端点相接的两条线段。理由：若线段 A 的右端点与线段 B 的左端点重合在同一坐标 (x, y) 上，如果先删除了 A 再插入 B，那么 A 与 B 从未同时出现在 active 集合中，扫描线就会完全漏掉这组端点相交；把插入排在删除前面，可确保 B 插入时 A 仍在集合内并紧邻 B，立刻被 seg_intersect 检出。常见错路：只按 x 排序不指定 type 次序，或在删除时用 active.erase(id) 按值查找。"),
    ],
))

# ================================================================ 主题 2：点与多边形位置判定
SEC.append(INTRO(
    "点与多边形位置判定：射线法、环绕数与下闭上开约定",
    what=[P("判断点 P 是否位于任意简单多边形（允许凹多边形）内部，通用标准算法是<b>环绕数 / 水平射线法</b>：首先逐边用 <code>on_seg</code> 检查点 P 是否恰好落在多边形边界上；若不在边界上，则假想从 P 向右（+x 方向）发射一条水平射线，遍历每条有向边 AB，规定每条边在纵坐标上采用<b>下闭上开</b>区间 [min(A.y, B.y), max(A.y, B.y))，统计射线向右穿过该边的有向次数 wn（向上穿过 +1，向下穿过 -1），最终 wn ≠ 0 即在多边形内部。")],
    can=[L(["<b>任意简单多边形 O(n) 精确判定</b>：无需三角剖分，全程可用整数叉积实现（判断射线在边左侧还是右侧），彻底免疫水平边与射线恰好穿过顶点的边界坑；",
            "<b>特例加速</b>：对三角形或凸多边形，若按逆时针给出顶点，可直接检查点 P 对每条有向边的叉积是否均严格大于 0。"])],
    frame=[C(r'''// 返回值：2 = 在边界上，1 = 在内部，0 = 在外部（全整数实现）
int in_polygon(const Pt &p, const vector<Pt> &poly) {
    int n = (int)poly.size(), wn = 0;
    for (int i = 0; i < n; ++i) {
        Pt a = poly[i], b = poly[(i + 1) % n];
        if (on_seg(p, a, b)) return 2;
        long long k = cross(b - a, p - a);
        long long d1 = a.y - p.y, d2 = b.y - p.y;
        if (k > 0 && d1 <= 0 && d2 > 0) ++wn;  // 向上穿过右侧射线（下闭上开）
        if (k < 0 && d2 <= 0 && d1 > 0) --wn;  // 向下穿过右侧射线（下闭上开）
    }
    return wn != 0 ? 1 : 0;
}''', "整数版环绕数 / 射线法通用模板"),
           DIAG("flow", cap="点在多边形内判定（射线法）与格点定理整体流向", items=[
               "逐边检查 on_seg(P, A, B)",
               {"q": "点 P 是否在某顶点或边上？", "yes": "直接判定在边界（或顶点）上", "no": "进入下闭上开射线穿越统计"},
               {"c": "if (k > 0 && d1 <= 0 && d2 > 0) ++wn;", "t": "按边方向累加环绕数 wn"},
               {"q": "wn != 0？", "yes": "点 P 在多边形内部", "no": "点 P 在多边形外部"},
           ])],
    cover="覆盖：射线法 / 环绕数 / 下闭上开约定",
))

SEC.append(WALK(
    "用法 · 点与多边形落地：点与三角形位置四分类精确判定",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1355" target="_blank" rel="noopener">洛谷 P1355 神秘大三角</a> <span class="badge diff">普及/提高-</span> —— 按 <code>(x,y)</code> 格式输入三角形三顶点与查询点 P（坐标为 [0, 100] 整数），判断 P 在三角形内部（1）、外部（2）、边上（3）还是顶点上（4）。')],
    [("① 四分类精确优先级",
      [C(r'''// 优先级：先判顶点(4) → 再判边上(3) → 最后环绕数判内(1)/外(2)
for (int i = 0; i < 3; ++i)
    if (p.x == tri[i].x && p.y == tri[i].y) { cout << 4 << '\n'; return 0; }
int res = in_polygon(p, tri);
if (res == 2) cout << 3 << '\n';
else if (res == 1) cout << 1 << '\n';
else cout << 2 << '\n';''', "调用通用模板完成四分类")],
      [P("由于顶点本身也在边上，必须先特判顶点重合输出 4，再把余下情况直接交给通用的整数环绕数模板，无需关心输入三点是顺时针还是逆时针。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Pt { long long x, y; };
Pt operator-(const Pt &a, const Pt &b) { return {a.x - b.x, a.y - b.y}; }
long long cross(const Pt &a, const Pt &b) { return a.x * b.y - a.y * b.x; }
long long dot(const Pt &a, const Pt &b) { return a.x * b.x + a.y * b.y; }

bool on_seg(const Pt &p, const Pt &a, const Pt &b) {
    return cross(a - p, b - p) == 0 && dot(a - p, b - p) <= 0;
}

int in_polygon(const Pt &p, const vector<Pt> &poly) {
    int n = (int)poly.size(), wn = 0;
    for (int i = 0; i < n; ++i) {
        Pt a = poly[i], b = poly[(i + 1) % n];
        if (on_seg(p, a, b)) return 2;
        long long k = cross(b - a, p - a);
        long long d1 = a.y - p.y, d2 = b.y - p.y;
        if (k > 0 && d1 <= 0 && d2 > 0) ++wn;
        if (k < 0 && d2 <= 0 && d1 > 0) --wn;
    }
    return wn != 0 ? 1 : 0;
}

int main() {
    vector<Pt> tri(3);
    Pt p;
    for (int i = 0; i < 3; ++i) scanf(" (%lld,%lld)", &tri[i].x, &tri[i].y);
    scanf(" (%lld,%lld)", &p.x, &p.y);
    for (int i = 0; i < 3; ++i) {
        if (p.x == tri[i].x && p.y == tri[i].y) {
            printf("4\n");
            return 0;
        }
    }
    int res = in_polygon(p, tri);
    if (res == 2) printf("3\n");
    else if (res == 1) printf("1\n");
    else printf("2\n");
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 O(1)，空间复杂度 O(1)；使用 <code>scanf(\" (%lld,%lld)\", ...)</code> 格式串首部的空格会自动跳过任意换行与空白符。")])],
    [P("竞赛用法：只要涉及点在多边形内判定，直接上「下闭上开整数环绕数模板」，无论凸多边形还是凹多边形、顺时针还是逆时针都能一次过。")],
    cover="覆盖：洛谷 P1355 / 环绕数点在多边形内判定",
    tags=["模型：点在多边形内", "O(n)", "坑：顶点优先与输入格式"],
))

# ================================================================ 主题 3：鞋带公式与 Pick 定理
SEC.append(INTRO(
    "多边形有向面积（鞋带公式）与 Pick 定理",
    what=[P("按逆时针（或顺时针）依次给出简单多边形的 n 个顶点 P₀, P₁, …, P<sub>n-1</sub>，其两倍有向面积满足<b>鞋带公式</b>：2S = ∑<sub>i=0</sub><sup>n-1</sup> (P<sub>i</sub> × P<sub>(i+1) mod n</sub>)，取绝对值再除以 2 即为真实面积。若多边形全部顶点均为整数格点，设其面积为 S、严格位于内部的整点数为 I、落在边界上的整点数为 B，则三者满足 <b>Pick 定理</b>：S = I + B / 2 - 1。")],
    can=[L(["<b>纯整数精确求面积</b>：对任意简单（含凹）整点多边形，2S 恒为整数，无需任何浮点运算即可精确求值与比较；",
            "<b>格点计数秒杀</b>：配合单条格点线段经过 <code>gcd(|dx|, |dy|)</code> 个整点的性质，O(n log V) 求出任意简单格点多边形的边界格点数 B 与内部格点数 I = (2S - B + 2) / 2。"])],
    frame=[C(r'''// 给定简单格点多边形 poly，返回 {两倍面积 2S, 边界格点数 B, 内部格点数 I}
tuple<long long, long long, long long> polygon_stats(const vector<Pt> &poly) {
    int n = (int)poly.size();
    long long area2 = 0, B = 0;
    for (int i = 0; i < n; ++i) {
        Pt a = poly[i], b = poly[(i + 1) % n];
        area2 += cross(a, b);
        B += std::gcd(llabs(b.x - a.x), llabs(b.y - a.y));
    }
    area2 = llabs(area2);
    long long I = (area2 - B + 2) / 2; // Pick 定理整数形式：2S = 2I + B - 2
    return {area2, B, I};
}''', "鞋带公式与 Pick 定理整数实现"),
           T(["几何量", "整数计算公式与说明"], [
               ["两倍面积 2S", "|∑ cross(P[i], P[(i+1)%n])|，防顺时针负数需取绝对值"],
               ["单边格点数（半开）", "gcd(|x₂ - x₁|, |y₂ - y₁|)，各边累加不重复计顶点即得 B"],
               ["内部格点数 I", "(2S - B + 2) / 2，保证 2S - B + 2 恒为偶数"],
           ])],
    cover="覆盖：鞋带公式 / Pick 定理 / 格点计数",
))

SEC.append(DERIVE(
    "鞋带公式与 Pick 定理推导：有向面积正负抵消与格点不变量",
    [P("问题：原点 O 可能在多边形外部，甚至多边形本身是凹的，为什么 ∑ (P<sub>i</sub> × P<sub>i+1</sub>) / 2 依然严格等于多边形面积？又为何格点数与面积满足线性关系 S = I + B/2 - 1？")],
    [("① 有向三角形抵消推导鞋带公式",
      [P("把每条有向边 P<sub>i</sub> → P<sub>i+1</sub> 与原点 O 连成有向三角形 ΔOP<sub>i</sub>P<sub>i+1</sub>，其有向面积为 (P<sub>i</sub> × P<sub>i+1</sub>) / 2。当沿着逆时针绕多边形一周时，从原点出发的射线穿过外部区域必然是一进一出（逆时针扫过 +1 次、顺时针扫过 -1 次），所有位于多边形外部的多余面积正负完全抵消；而多边形内部区域净被逆时针覆盖恰好 +1 次。")],
      [P("验证：取平移到原点的外侧正方形 (1,1)→(3,1)→(3,3)→(1,3)，叉积依次为 1×1-1×3=-2、3×3-1×3=6、3×3-3×1=6、1×1-3×1=-2，和为 8，面积 8 / 2 = 4。")]),
     ("② 边界格点 gcd 与 Pick 定理可加性",
      [P("对整点线段 A(x₁, y₁) → B(x₂, y₂)，令 dx = |x₂ - x₁|, dy = |y₂ - y₁|, g = gcd(dx, dy)，则该线段被等分为 g 段最小整步长向量 (dx/g, dy/g)，故含起点不含终点恰有 g 个格点，累加各边即得边界格点总数 B。将任意格点多边形沿内部格点剖分为面积 1/2 的基本三角形（I = 0, B = 3，满足 1/2 = 0 + 3/2 - 1），每次沿公共边合并两块多边形时，面积、内部点与边界点的变化量保持 S - I - B/2 恒等于 -1。")],
      [P("验证：对上述 2×2 格点正方形，2S = 8，B = 2 + 2 + 2 + 2 = 8，代入 I = (8 - 8 + 2) / 2 = 1，恰好对应唯一的内部整点 (2, 2)。")])],
    [P("结论：鞋带公式适用于任意简单多边形（含凹多边形）；Pick 定理的整数形式 2S = 2I + B - 2 实现了面积、边界点与内部点三者间的无损互推。")],
    cover="覆盖：鞋带公式证明 / Pick 定理不变量",
    think=[
        ("若一个简单格点多边形的面积 S 恰好是整数（即 2S 是偶数），能否直接用 Pick 定理断言其边界格点数 B 必定是偶数？",
         "结论：一定可以，B 必定是偶数。理由：由 Pick 定理的整数恒等式 2S = 2I + B - 2 移项得 B = 2(S - I + 1)；当 S 为整数时，因为内部格点数 I 本身也是整数，右侧 2(S - I + 1) 必然是 2 的倍数，因此边界格点数 B 只能为偶数。反之，只要 B 为奇数，该格点多边形的面积必然带有 .5 的小数部分。常见错路：试图直接对 B / 2 向下取整计算 S 而丢失小数位 0.5。"),
    ],
))

SEC.append(WALK(
    "用法 · 鞋带公式与 Pick 定理落地：多边形面积与格点计算",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1183" target="_blank" rel="noopener">洛谷 P1183 多边形的面积</a> <span class="badge diff">普及-</span> —— 按逆时针顺序给出 n ≤ 100 个整点顶点（|x|, |y| ≤ 200），保证该简单多边形面积为整数，输出其面积。')],
    [("① 鞋带累加与 Pick 定理复用",
      [C(r'''long long area2 = 0, B = 0;
for (int i = 0; i < n; ++i) {
    Pt a = poly[i], b = poly[(i + 1) % n];
    area2 += cross(a, b);
    B += std::gcd(llabs(b.x - a.x), llabs(b.y - a.y));
}
area2 = llabs(area2);
long long I = (area2 - B + 2) / 2; // 若题目同时问内部格点数直接输出 I''', "一次遍历同时算出面积与格点数")],
      [P("把第 n - 1 个点与第 0 个点用取模 (i + 1) % n 闭合，一次 O(n) 循环即可同时算出两倍面积 2S 与 Pick 定理所需的 B、I。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Pt { long long x, y; };
long long cross(const Pt &a, const Pt &b) { return a.x * b.y - a.y * b.x; }

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<Pt> poly(n);
    for (int i = 0; i < n; ++i) cin >> poly[i].x >> poly[i].y;
    long long area2 = 0, B = 0;
    for (int i = 0; i < n; ++i) {
        Pt a = poly[i], b = poly[(i + 1) % n];
        area2 += cross(a, b);
        B += std::gcd(llabs(b.x - a.x), llabs(b.y - a.y));
    }
    area2 = llabs(area2);
    long long I = (area2 - B + 2) / 2;
    (void)I;
    cout << area2 / 2 << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 O(n log V)，空间复杂度 O(n)；全程使用整数，零浮点舍入风险。")])],
    [P("竞赛用法：求多边形面积、判断多边形顶点顺逆时针（area2 &gt; 0 为逆时针）以及格点统计问题，均以鞋带公式和 Pick 定理为首选整数工具。")],
    cover="覆盖：洛谷 P1183 / 鞋带公式与 Pick 定理",
    tags=["模型：鞋带公式与Pick定理", "O(n log V)", "坑：顺逆时针绝对值"],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（叉积直接相乘爆 long long）：</b>在跨立实验中写成 <code>cross(...) * cross(...) &lt;= 0</code>，当坐标达 10⁹ 时两叉积相乘直接溢出反转正负号；务必先 <code>sgn()</code> 再相乘。",
    "<b>错 2（射线法穿过顶点重复计数）：</b>统计射线与边交点时两边端点都用 <code>&lt;=</code> 或都用 <code>&lt;</code>，导致射线擦过凸/凹顶点时交点数奇偶性出错；必须严格使用下闭上开约定（<code>d1 &lt;= 0 &amp;&amp; d2 &gt; 0</code>）。",
    "<b>错 3（忘记对有向面积取绝对值）：</b>题目未保证顶点按逆时针给出时，直接输出 <code>area2 / 2</code> 会输出负面积；且做两倍面积和时若点数多且坐标大，需检查是否会超过 <code>long long</code>（必要时转 <code>__int128</code>）。",
    "<b>错 4（直线求交点漏判平行或重合）：</b>计算两条直线交点时未先判方向向量叉积为 0，直接除零产生 <code>nan / inf</code> 导致运行错乱。",
]))

SEC.append(REPRO(
    "关闭页面独立默写「整数版快速排斥 + 跨立实验」「下闭上开环绕数判定」「鞋带公式 + Pick 定理」三份基元，并针对共线分离、端点相接、凹多边形顶点射线三类边界手工构造测试数据验证。",
    "尝试把环绕数模板中的 d1 <= 0 && d2 > 0 改成 d1 <= 0 && d2 >= 0，构造一个射线恰好穿过顶点的凹多边形观察误判结果。",
))

M = MATH("数学补给：整数防溢出边界与下闭上开射线法严密性", [
    P("设平面整点坐标满足 |x|, |y| ≤ M：单次差向量分量不超过 2M，单次叉积绝对值不超过 4M²。当 M = 10⁹ 时，4M² = 4×10¹⁸ &lt; 9.22×10¹⁸，因此单次叉积仍安全留在 64 位有符号整数内；但两叉积相乘达 16M⁴ ≈ 1.6×10³⁷，且多边形鞋带累加 n 项后可能超过 9×10¹⁸，大坐标多边形求面积时应使用 <code>__int128</code> 累加。"),
    P("关于下闭上开区间 [min(y₁, y₂), max(y₁, y₂)) 的严密性：可将水平射线 y = P.y 想象为向上微扰 ε（0 &lt; ε ≪ 1）后的射线 y = P.y + ε。由于所有顶点纵坐标均为离散值，微扰后射线绝不再经过任何顶点；一条边与微扰射线相交当且仅当其一端纵坐标 ≤ P.y 且另一端严格 &gt; P.y，这在代数上严格等价于下闭上开约定，且完全无需真的引入浮点 ε。"),
])

CHECK = [
    "能不看代码写出零浮点误差的快速排斥 + 双向跨立线段判交函数，并解释每一步的作用。",
    "能讲清环绕数下闭上开约定的原理，并正确处理顶点、边上、内部、外部四类位置。",
    "能推导鞋带公式与 Pick 定理，用纯整数计算任意简单多边形面积及内外格点数。",
]

CH1 = CH(
    "Chords", "AT_abc338_e", "普及/提高-", "https://www.luogu.com.cn/problem/AT_abc338_e",
    [P("圆周上按顺时针依次标号为 1, 2, …, 2N（N ≤ 2×10⁵）共 2N 个点。给定 N 条弦，第 i 条弦连接点 A<sub>i</sub> 与 B<sub>i</sub>，保证所有 2N 个端点互不相同。判断这 N 条弦中是否存在至少一对弦在圆内部相交，存在输出 Yes，否则输出 No。")],
    sample="输入：\n3\n1 3\n4 2\n5 6\n\n输出：\nYes",
    hint=["圆上两条弦 (a, b) 与 (c, d)（设 a < b, c < d）在圆内相交，等价于四个端点在圆周顺序上满足什么交错关系？",
          "把每条弦较小的端点看作左括号、较大的端点看作右括号，按 1 到 2N 顺时针扫描，什么时候会出现合法嵌套、什么时候必然相交？"],
    idea=["两条圆上弦 (a, b) 与 (c, d)（a < b, c < d）在圆内部相交，当且仅当两区间交错重叠（a < c < b < d 或 c < a < d < b），即互不包含也不分离。",
          "顺时针从 1 扫到 2N：遇到某条弦的左端点就将该弦编号压栈；遇到某条弦的右端点时，若它不与任何未闭合的弦交错，那么栈顶必然恰好是该弦自身。若栈顶编号与当前弦编号不同，则当前弦与栈顶弦的端点交替出现，必然相交。",
          "时间复杂度 O(N)，空间复杂度 O(N)，完全避免 O(N²) 暴力线段判交。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int N;
    cin >> N;
    vector<int> id(2 * N + 1), isRight(2 * N + 1, 0);
    for (int i = 1; i <= N; ++i) {
        int a, b;
        cin >> a >> b;
        if (a > b) swap(a, b);
        id[a] = id[b] = i;
        isRight[b] = 1;
    }
    vector<int> st;
    st.reserve(N);
    for (int p = 1; p <= 2 * N; ++p) {
        if (!isRight[p]) {
            st.push_back(id[p]);
        } else {
            if (st.empty() || st.back() != id[p]) {
                cout << "Yes\n";
                return 0;
            }
            st.pop_back();
        }
    }
    cout << "No\n";
    return 0;
}''',
    explain=[("if (a > b) swap(a, b); isRight[b] = 1;", "统一规定较小标号为进入端点、较大标号为离开端点，将圆周弦相交等价转化为括号嵌套合法性检查。"),
             ("if (st.empty() || st.back() != id[p])", "只要离开的弦不是当前最晚进入的未闭合弦，就存在交叉区间，直接输出 Yes。")],
    pitfalls=["输入不保证 A_i < B_i，必须先执行 swap(a, b) 统一左右端点。",
              "数组大小需开到 2 * N + 1（而非 N + 1），因为端点编号最大为 2N。"],
)

CH2 = CH(
    "圆", "P1652", "普及-", "https://www.luogu.com.cn/problem/P1652",
    [P("平面上给出 n ≤ 50 个两两不相交、也不相切的圆（圆心坐标与半径均为绝对值不超过 1000 的整数），再给出两点 A(x₁, y₁) 与 B(x₂, y₂)（保证不在任何圆的边界上）。求从 A 到 B 沿任意连续曲线行进，最少需要穿过多少次圆的边界。")],
    sample="输入：\n7\n1 -3 2 5 -4 12 12\n1 -1 2 5 5 1 1\n8 1 2 1 1 1 2\n-5 1 12 1\n\n输出：\n3",
    hint=["由于任意两个圆都不相交，一个圆把整个平面严格划分成内部和外部两个互不连通的区域。什么情况下从 A 到 B 必须穿过某个圆？",
          "判断点在圆内时，用平方比较代替开根号避免浮点误差；用异或（^）统计恰好包含 A、B 之一的圆的个数。"],
    idea=["任意闭曲线（圆）将平面分成内部与外部两部分。若 A、B 同在某圆内部或同在某圆外部，由于各圆互不相交，总能绕行而不穿过该圆边界；若 A、B 一点在圆内、一点在圆外，则任意连续路径至少穿过该圆边界 1 次。",
          "因此最少穿界次数恰好等于「仅包含 A、B 之一」的圆的数量。",
          "用整数平方比较 (x - cx)² + (y - cy)² < r² 判定点在圆内，两布尔值异或累加即可，总时间复杂度 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

bool inside(long long px, long long py, long long cx, long long cy, long long r) {
    long long dx = px - cx, dy = py - cy;
    return dx * dx + dy * dy < r * r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<long long> x(n), y(n), r(n);
    for (int i = 0; i < n; ++i) cin >> x[i];
    for (int i = 0; i < n; ++i) cin >> y[i];
    for (int i = 0; i < n; ++i) cin >> r[i];
    long long x1, y1, x2, y2;
    cin >> x1 >> y1 >> x2 >> y2;
    int ans = 0;
    for (int i = 0; i < n; ++i) {
        if (inside(x1, y1, x[i], y[i], r[i]) ^ inside(x2, y2, x[i], y[i], r[i])) {
            ++ans;
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("dx * dx + dy * dy < r * r", "全程使用整数平方比较，避免 hypot / sqrt 带来的浮点精度误差。"),
             ("inside(A) ^ inside(B)", "异或为真当且仅当 A、B 分别位于圆边界的两侧，精准对应必须穿过该圆一次。")],
    pitfalls=["注意本题的输入顺序是先读完所有 n 个 x，再读所有 n 个 y，再读所有 n 个 r，而不是逐圆读入 (x, y, r)。",
              "虽然坐标范围在 1000 以内，平方比较统一使用 long long 可养成防止几何距离溢出的好习惯。"],
)

LESSONS = [LESSON(
    145, "平面几何基础深化：直线、线段相交、多边形与 Pick 定理",
    "掌握零浮点误差的线段判交（快速排斥 + 跨立实验）、下闭上开环绕数点包含判定、鞋带公式与 Pick 定理格点计数。",
    75, ["线段相交", "多边形面积", "Pick 定理"], "提高-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：计算几何二维基础 / Pick 定理", "《算法竞赛进阶指南》计算几何章节"],
)]
