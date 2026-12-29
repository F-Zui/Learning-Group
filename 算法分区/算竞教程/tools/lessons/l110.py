# -*- coding: utf-8 -*-
"""第 110 节 · KD-Tree 与高维空间检索"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P("在内存严苛（如 20 MB）的二维动态统计，或欧氏距离最近/最远邻、斜半平面统计等几何查询中，树套树要么空间直接 MLE，要么无法处理非轴对齐区域。<b>KD-Tree（k-Dimensional Tree）</b>以严格的 <code>O(n)</code> 线性空间解决高维空间检索。本节按三大主题依次展开：① <b>动态 KD-Tree 与替罪羊式重构</b>（20 MB 矩形求和）；② <b>最远邻估价剪枝与小根堆</b>（第 k 远点）；③ <b>最近邻/最远邻双估价同树查询</b>。"))
SEC.append(Q("KD-Tree 的核心价值不是比树套树更快，而是用严格的 O(n) 空间换取对任意几何区域（矩形、圆形、半平面）的通用包围盒剪枝能力。"))
SEC.append(DIAG("steps", cap="KD-Tree 解决空间检索问题的四大支柱", items=[
    "按维度交替（或方差最大维）nth_element 找中位数划分",
    "pushup 维护子树包围盒 [mnx, mxx] × [mny, mxy] 与点权和",
    "查询时用包围盒做「全包含直接加 / 全相离或估价不如当前解直接剪」",
    "动态插入引入替罪羊树式 α-失衡重构，维持树高 O(log n)",
]))

# 2. 主题一：KD-Tree 划分与动态重构 · 基础说明卡 INTRO 1
SEC.append(INTRO(
    "KD-Tree（k 维二叉树）：O(n) 空间的高维几何划分树",
    what=[P("将 k 维点集组织为一棵二叉树：每层按当前维度（轮换 <code>x / y</code> 或选取方差最大维）用 <code>std::nth_element</code> 找中位数对半切分点集；每个点恰好对应树上 1 个节点，自底向上 <code>pushup</code> 维护子树最小包围盒（Bounding Box）<code>[mnx, mxx] × [mny, mxy]</code> 与点权和 <code>sum</code>。")],
    can=[L([
        "空间严格 <code>O(n)</code>（<code>2×10⁵</code> 个二维点仅占约 10 MB），静态建树 <code>O(n log n)</code>；",
        "二维矩形/半平面统计最坏 <code>O(√n)</code>（<code>k</code> 维为 <code>O(n^(1 - 1/k))</code>）；",
        "配合第 106 节的<b>替罪羊树式 α-失衡重构</b>支持动态插点（均摊 <code>O(log² n)</code>）；配合估价函数支持最近/最远邻剪枝检索。",
    ])],
    frame=[
        T(["核心字段 / 操作", "作用与注意事项"], [
            ["<code>x[u], y[u], val[u], sum[u]</code>", "节点坐标、单点权值与子树权值和"],
            ["<code>mnx/mxx/mny/mxy[u]</code>", "子树最小包围盒 4 个极值，由 <code>pushup</code> 合并左右儿子更新"],
            ["<code>dim[u]</code>", "当前节点切分维度（0 按 x / 1 按 y），建树用方差更大维切分更抗偏斜"],
            ["<code>nth_element</code>", "线性 <code>O(S)</code> 划分中位数，绝不用 <code>sort</code> 凭空多一个 log"],
        ]),
        DIAG("matrix", cap="二维平面按 x(纵线) / y(横线) 交替切分示意（以 5 个点划分为例）",
             head_row=["x=1", "x=2", "x=3", "x=4", "x=5"],
             head_col=["y=4", "y=3", "y=2", "y=1"],
             rows=[
                 ["", "B(2,4)", "|", "", "E(5,4)"],
                 ["---", "---", "A(3,3)", "---", "---"],
                 ["C(1,2)", "", "|", "D(4,2)", ""],
                 ["", "", "|", "", ""],
             ],
             hl=[(1, 2)],
             note="根 A(3,3) 按 x=3 纵切；左半 {B,C} 与右半 {D,E} 在下一层各自按 y 横切。"),
        DIAG("btree", cap="KD-Tree 每个节点存储自身点与整棵子树包围盒 bbox",
             root={
                 "t": "A(3,3)",
                 "cells": ["x:1..5", "y:2..4"],
                 "kids": [
                     {"t": "B(2,4)", "cells": ["x:1..2", "y:2..4"], "e": "x<=3"},
                     {"t": "D(4,2)", "cells": ["x:4..5", "y:2..4"], "e": "x>=3"},
                 ],
             },
             note="查询 [4,5]×[1,5] 时，左子树包围盒 x∈[1,2] 直接相离剪枝，右子树 x∈[4,5] 全包含直接返回 sum。"),
    ],
    cover="覆盖：KD-Tree 划分 / 包围盒结构与双概念图",
))

# 3. 主题一：推导卡 DERIVE 1（精简为 2 步）
SEC.append(DERIVE(
    "KD-Tree 二维矩形查询为何是 O(√n)，且动态插入必须拍扁重构？",
    [P("问题：一维线段树查区间只需 <code>O(log n)</code>，为什么二维 KD-Tree 查矩形变成了 <code>O(√n)</code>？当平面动态插入新点时，为什么不能靠旋转维持平衡？")],
    [("第一步：矩形查询边界与 T(n) = 2T(n/4) + O(1) 主定理推导",
      [P("矩形查询只需三支判断：① 包围盒全含直接返回 <code>sum[u]</code>；② 全相离直接返回 0；③ 仅当边界相交时递归左右儿子。在二维交替切分下，每向下 2 层（1 次 x 切 + 1 次 y 切）把平面分成 4 个子块，查询矩形的任意一条边最多同时穿过其中 2 个子块，故相交节点数满足 <code>T(n) = 2T(n/4) + O(1)</code>。")],
      [P("验证：由主定理 <code>log₄2 = 1/2</code>，解得 <code>T(n) = O(√n)</code>；推广到 <code>k</code> 维时即 <code>O(n^(1 - 1/k))</code>。")]),
     ("第二步：动态插入为何禁用旋转而改用替罪羊式拍扁重构",
      [P("KD-Tree 每层的左右子树由特定坐标维切分决定，旋转会彻底破坏空间划分不变量。因此沿 <code>dim[u]</code> 插入新点后，回溯检查 <code>max(sz[ls], sz[rs]) &gt; α · sz[u]</code>（常取 <code>α = 0.725</code>），记录最高失衡点 <code>bad_ptr</code> 并一次性拍扁用 <code>nth_element</code> 按方差最大维重建。")],
      [P("验证：规模 S 的子树重建耗时 <code>O(S log S)</code>，至少需再插入 Ω(S) 个点才会再次失衡，单次插入均摊 <code>O(log² n)</code>，且每个点仅占 1 个节点，<code>2×10⁵</code> 点仅耗约 10 MB。")])],
    [P("结论：KD-Tree 以严格 <code>O(n)</code> 空间换取二维 <code>O(√n)</code> 通用几何剪枝，并借替罪羊式重构支持在线动态插点。")],
    cover="覆盖：O(√n) 主定理推导 / 替罪羊式动态重构分析",
    think=[
        ("为什么在二维平面上矩形查询的递归式是 <code>T(n) = 2 T(n/4) + O(1)</code>，而不是像普通一维线段树那样 <code>O(log n)</code>？",
         "结论：因为一维线段树的边界只有 2 个点，每层最多只有 2 个节点与边界相交；而二维查询矩形的边界是 4 条线段，一条竖直线在经过「按 x 切 + 按 y 切」两层划分成的 4 个象限中，必然同时穿过上下 2 个象限。理由：每次向下走两层，子树规模缩小为 <code>n / 4</code>，但相交需要继续递归的子问题个数翻倍为 2，展开递归树后叶子数为 <code>2^(log₄n) = √n</code>。常见错路：误以为 KD-Tree 查矩形也是 <code>O(log n)</code>，结果在 <code>n = 5×10⁵, q = 5×10⁵</code> 且不卡空间的纯二维数点题里弃用树状数组/CDQ 反而写了 KD-Tree 导致 TLE。"),
        ("动态插入的 KD-Tree 为什么用替罪羊树式拍扁重构（<code>alpha = 0.725</code>），而不是旋转或建二进制分组（根号重构）？",
         "结论：KD-Tree 的左右子树受特定坐标轴切分约束，旋转会彻底破坏交替切分的几何划分，因此绝不能旋转；替罪羊树重构和二进制分组都是合法方案，其中替罪羊树把所有点维持在同一棵树里，空间查询只需查 1 棵树，常数通常更稳。理由：当某节点满足 <code>max(sz[ls], sz[rs]) &gt; alpha * sz[u]</code> 时，把整棵子树中序拍扁并用 <code>nth_element</code> 重建，因为重建一次耗时 <code>O(S log S)</code> 且至少需新增 <code>(alpha - 0.5) * S</code> 个点才会再次触发，单次插入均摊复杂度仅 <code>O(log² n)</code>。常见错路：忘记在动态插入时记录最高失衡节点指针 <code>bad_ptr</code>，导致每次失衡从底到顶连着重构好几层而 TLE。"),
    ],
))

# 4. 主题一：主例题 WALK 1（P4148，精简题面与 3 步）
SEC.append(WALK(
    "动态 KD-Tree 与替罪羊重构：20MB 空间下的在线二维矩形求和",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4148" target="_blank" rel="noopener">洛谷 P4148 简单题</a> <span class="badge diff">省选/NOI-</span> —— <code>N × N</code>（<code>N ≤ 5×10⁵</code>）初始全 0 网格上最多 <code>2×10⁵</code> 次强制在线异或解密操作：单点加 <code>1 x y A</code> 与闭矩形求和 <code>2 x1 y1 x2 y2</code>，<b>内存限制 20 MB</b>。')],
    [("① 方差选维 + nth_element 线性重建",
      [P("数组按最大插入点数 <code>2×10⁵</code> 开（而非网格边长 <code>5×10⁵</code>），12 个 <code>int</code> 仅占 9.6 MB；重建时计算 <code>x, y</code> 方差，选方差更大维调用 <code>nth_element</code> 切分。"),
       C(r'''int rebuild(int l, int r) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    double ax = 0, ay = 0, vx = 0, vy = 0;
    for (int i = l; i <= r; ++i) { ax += x[seq[i]]; ay += y[seq[i]]; }
    int cnt = r - l + 1;
    ax /= cnt; ay /= cnt;
    for (int i = l; i <= r; ++i) {
        double dx = x[seq[i]] - ax, dy = y[seq[i]] - ay;
        vx += dx * dx; vy += dy * dy;
    }
    int d = (vx >= vy) ? 0 : 1;
    nth_element(seq + l, seq + mid, seq + r + 1, [d](int a, int b) {
        return d == 0 ? x[a] < x[b] : y[a] < y[b];
    });
    int u = seq[mid]; dim[u] = d;
    ls[u] = rebuild(l, mid - 1); rs[u] = rebuild(mid + 1, r);
    pushup(u);
    return u;
}''', "方差选维 + nth_element 重建")],
      [P("<code>nth_element</code> 严格 <code>O(S)</code>，切忌误用 <code>std::sort</code> 让重建平白多出一个 log。")]),
     ("② 失衡定位与包围盒矩形查询",
      [P("插入重合坐标直接累加 <code>val[u]</code> 省节点，回溯记录最高失衡指针 <code>bad_ptr</code>；矩形查询先判相离返回 0，再判全包含返回 <code>sum[u]</code>。"),
       C(r'''int query_rect(int u, int x1, int y1, int x2, int y2) {
    if (!u || mxx[u] < x1 || mnx[u] > x2 || mxy[u] < y1 || mny[u] > y2)
        return 0;
    if (x1 <= mnx[u] && mxx[u] <= x2 && y1 <= mny[u] && mxy[u] <= y2)
        return sum[u];
    int res = 0;
    if (x1 <= x[u] && x[u] <= x2 && y1 <= y[u] && y[u] <= y2) res += val[u];
    return res + query_rect(ls[u], x1, y1, x2, y2)
               + query_rect(rs[u], x1, y1, x2, y2);
}''', "矩形包围盒全含/相离剪枝"),
       DIAG("flow", cap="动态 KD-Tree 插入重构与查询剪枝双轨流程图", items=[
           "操作 1（插入点）：沿 dim[u] 下走，重合则累加 val，空位则新建节点",
           {"c": "pushup(u); if (max(sz[ls[u]], sz[rs[u]]) > 0.725 * sz[u]) bad = &u;", "t": "回溯维护包围盒，记录最靠近根的失衡节点"},
           {"q": "bad != nullptr（触发失衡）？", "yes": "DFS 拍扁 *bad 到 seq[]，按方差最大维 rebuild", "no": "保持平衡，插入完成"},
           "操作 2（矩形查）：相离返 0 / 全含返 sum[u] / 相交则判当前点并递归左右",
       ])],
      [P("相离判断用 4 个严格不等式，全包含判断用 4 个非严格不等式，空节点 <code>!u</code> 必须放在首位。")]),
     ("③ 完整可编译程序（内存 < 12 MB）",
      [P("完整代码实测仅占约 11 MB，满足 20 MB 苛刻空间限制。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
const double ALPHA = 0.725;

int N, root, tot, fcnt;
int x[MAXN], y[MAXN], val[MAXN], sum[MAXN];
int mnx[MAXN], mxx[MAXN], mny[MAXN], mxy[MAXN];
int ls[MAXN], rs[MAXN], sz[MAXN], dim[MAXN], seq[MAXN];
int *bad_ptr;

inline void pushup(int u) {
    sz[u] = sz[ls[u]] + sz[rs[u]] + 1;
    sum[u] = sum[ls[u]] + sum[rs[u]] + val[u];
    mnx[u] = mxx[u] = x[u];
    mny[u] = mxy[u] = y[u];
    if (ls[u]) {
        mnx[u] = min(mnx[u], mnx[ls[u]]);
        mxx[u] = max(mxx[u], mxx[ls[u]]);
        mny[u] = min(mny[u], mny[ls[u]]);
        mxy[u] = max(mxy[u], mxy[ls[u]]);
    }
    if (rs[u]) {
        mnx[u] = min(mnx[u], mnx[rs[u]]);
        mxx[u] = max(mxx[u], mxx[rs[u]]);
        mny[u] = min(mny[u], mny[rs[u]]);
        mxy[u] = max(mxy[u], mxy[rs[u]]);
    }
}

void flatten(int u) {
    if (!u) return;
    flatten(ls[u]);
    seq[++fcnt] = u;
    flatten(rs[u]);
}

int rebuild(int l, int r) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    double ax = 0, ay = 0, vx = 0, vy = 0;
    for (int i = l; i <= r; ++i) { ax += x[seq[i]]; ay += y[seq[i]]; }
    int cnt = r - l + 1;
    ax /= cnt; ay /= cnt;
    for (int i = l; i <= r; ++i) {
        double dx = x[seq[i]] - ax, dy = y[seq[i]] - ay;
        vx += dx * dx; vy += dy * dy;
    }
    int d = (vx >= vy) ? 0 : 1;
    nth_element(seq + l, seq + mid, seq + r + 1, [d](int a, int b) {
        return d == 0 ? x[a] < x[b] : y[a] < y[b];
    });
    int u = seq[mid];
    dim[u] = d;
    ls[u] = rebuild(l, mid - 1);
    rs[u] = rebuild(mid + 1, r);
    pushup(u);
    return u;
}

void insert_pt(int &u, int px, int py, int pv, int cur_d) {
    if (!u) {
        u = ++tot;
        x[u] = px; y[u] = py; val[u] = pv; dim[u] = cur_d;
        ls[u] = rs[u] = 0;
        pushup(u);
        return;
    }
    if (x[u] == px && y[u] == py) {
        val[u] += pv;
        pushup(u);
        return;
    }
    if ((dim[u] == 0 && px < x[u]) || (dim[u] == 1 && py < y[u])) {
        insert_pt(ls[u], px, py, pv, dim[u] ^ 1);
    } else {
        insert_pt(rs[u], px, py, pv, dim[u] ^ 1);
    }
    pushup(u);
    if (max(sz[ls[u]], sz[rs[u]]) > ALPHA * sz[u] + 3) {
        bad_ptr = &u;
    }
}

int query_rect(int u, int x1, int y1, int x2, int y2) {
    if (!u || mxx[u] < x1 || mnx[u] > x2 || mxy[u] < y1 || mny[u] > y2)
        return 0;
    if (x1 <= mnx[u] && mxx[u] <= x2 && y1 <= mny[u] && mxy[u] <= y2)
        return sum[u];
    int res = 0;
    if (x1 <= x[u] && x[u] <= x2 && y1 <= y[u] && y[u] <= y2) res += val[u];
    res += query_rect(ls[u], x1, y1, x2, y2);
    res += query_rect(rs[u], x1, y1, x2, y2);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> N)) return 0;
    int last_ans = 0, op;
    while (cin >> op && op != 3) {
        if (op == 1) {
            int px, py, pv;
            cin >> px >> py >> pv;
            px ^= last_ans; py ^= last_ans; pv ^= last_ans;
            bad_ptr = nullptr;
            insert_pt(root, px, py, pv, 0);
            if (bad_ptr) {
                fcnt = 0;
                flatten(*bad_ptr);
                *bad_ptr = rebuild(1, fcnt);
            }
        } else if (op == 2) {
            int x1, y1, x2, y2;
            cin >> x1 >> y1 >> x2 >> y2;
            x1 ^= last_ans; y1 ^= last_ans; x2 ^= last_ans; y2 ^= last_ans;
            last_ans = query_rect(root, x1, y1, x2, y2);
            cout << last_ans << '\n';
        }
    }
    return 0;
}''', "洛谷 P4148 完整代码")],
      [P("若权值和可能爆 32 位 <code>int</code>，仅需把 <code>sum[]</code> 改为 <code>long long</code>（仅增 0.8 MB）。")])],
    [P("竞赛用法：空间受限（20~64 MB）且强制在线的二维动态矩形求和/最值题，动态 KD-Tree 是唯一正解。")],
    cover="覆盖：动态 KD-Tree 与替罪羊重构 / 洛谷 P4148",
    tags=["模型：动态KD-Tree", "O(q √n)", "坑：20MB精简空间"],
    think=[
        ("在 P4148 中如果把数组大小错开成网格边长 <code>N = 5×10⁵</code> 而不是最大修改次数 <code>2×10⁵</code>，会发生什么？",
         "结论：全局数组体积直接膨胀 2.5 倍达到约 24 MB，超过题目 20 MB 内存限制并直接 MLE。理由：KD-Tree 是按「实际出现的点」动态建树的，空网格位置根本不占节点，全过程最多有 <code>2×10⁵</code> 次操作 1，所以树节点总数绝不会超过 <code>2×10⁵</code>，与网格边长 <code>N = 5×10⁵</code> 无关。常见错路：没看清题面中「网格大小 N」与「修改次数 Q」的区别，习惯性按 <code>MAXN = 500005</code> 开数组导致爆空间。"),
    ],
))

# 5. 主题二：距离估价剪枝 · 基础说明卡 INTRO 2 + 落地卡 WALK 2 + 变体 WALK 3
SEC.append(INTRO(
    "KD-Tree 距离估价剪枝：min_dist_box 与 max_dist_box",
    what=[P("给定查询点 <code>(px, py)</code> 与子树包围盒 <code>[mnx, mxx] × [mny, mxy]</code>，可在 <code>O(1)</code> 内算出该子树任意点到查询点的<b>最小可能距离下界</b> <code>min_dist_box</code>（点在盒内对应维度差为 0）与<b>最大可能距离上界</b> <code>max_dist_box</code>（取两边界中较远端）。")],
    can=[L([
        "配合优先队列（小根堆维护前 <code>k</code> 远、大根堆维护前 <code>k</code> 近）解决平面/高维最近邻、最远邻与第 <code>k</code> 远点对；",
        "<b>启发式优先搜索：</b>先算左右子树估价，优先进入估价更优的一侧以尽快收紧全局阈值，回溯后再拿<b>最新阈值</b>判断是否剪掉另一侧；",
        "去掉平方即直接适配曼哈顿距离，加一项 <code>dz * dz</code> 即适配三维欧氏距离。",
    ])],
    frame=[
        T(["查询类型", "估价函数与空树返回", "剪枝条件（可跳过子树）"], [
            ["最近邻 / 第 k 近", "<code>min_dist_box</code>（空返 <code>+∞</code>）", "<code>dl &gt;= best_min</code>（求第 k 近带 tie-break 用 <code>&gt;</code>）"],
            ["最远邻 / 第 k 远", "<code>max_dist_box</code>（空返 <code>-1</code>）", "<code>dl &lt;= best_max</code>（相等距离比编号时用 <code>&lt;</code>）"],
        ]),
        C(r'''long long max_dist_box(int u, long long px, long long py) {
    if (!u) return -1;
    long long dx = max(llabs(px - mnx[u]), llabs(px - mxx[u]));
    long long dy = max(llabs(py - mny[u]), llabs(py - mxy[u]));
    return dx * dx + dy * dy;
}
double min_dist_box(int u, double px, double py) {
    if (!u) return 1e30;
    double dx = max({0.0, mnx[u] - px, px - mxx[u]});
    double dy = max({0.0, mny[u] - py, py - mxy[u]});
    return dx * dx + dy * dy;
}''', "最远邻上界与最近邻下界双估价骨架"),
    ],
    cover="覆盖：KD-Tree 距离双估价函数 / 剪枝方向表",
))

SEC.append(WALK(
    "用法 · 最远邻估价剪枝与小根堆：平面第 k 远点查询",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2093" target="_blank" rel="noopener">洛谷 P2093 [国家集训队] JZPFAR</a> <span class="badge diff">省选/NOI-</span> —— 平面 <code>n ≤ 10⁵</code> 个点（编号 <code>1..n</code>）与 <code>m ≤ 10⁴</code> 次询问：求距 <code>(px, py)</code> 欧氏距离第 <code>k</code>（<code>≤ 20</code>）远的点编号，距离相等时编号更小优先。')],
    [("① 小根堆维护前 k 远 + 优先递归估价更大子树",
      [P("小根堆顶维护「当前前 <code>k</code> 远中最弱者」（距离最小、同距编号最大）；先算左右子树上界 <code>dl, dr</code>，先搜更大侧，返回后<b>实时读取最新 <code>pq.top().d</code></b> 再决定是否搜另一侧（相等距离需保留 <code>&gt;=</code> 以防漏更小编号）。"),
       C(r'''long long dl = max_dist_box(ls[u], px, py);
long long dr = max_dist_box(rs[u], px, py);
if (dl > dr) {
    if (dl >= pq.top().d) query_kfar(ls[u], px, py);
    if (dr >= pq.top().d) query_kfar(rs[u], px, py);
} else {
    if (dr >= pq.top().d) query_kfar(rs[u], px, py);
    if (dl >= pq.top().d) query_kfar(ls[u], px, py);
}''', "启发式优先搜更优子树")],
      [P("预填 <code>k</code> 个哨兵 <code>(-1, 10⁹)</code> 免去堆未满特判，<code>long long</code> 精确算距离平方防浮点误差。")]),
     ("② 完整可编译程序（P2093）",
      [P("汇总静态中位数建树、上界估价与小根堆维护，完整代码如下。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Pt {
    long long x, y;
    int id;
} p[MAXN];

int n, m, root;
int ls[MAXN], rs[MAXN];
long long mnx[MAXN], mxx[MAXN], mny[MAXN], mxy[MAXN];

void pushup(int u) {
    mnx[u] = mxx[u] = p[u].x;
    mny[u] = mxy[u] = p[u].y;
    if (ls[u]) {
        mnx[u] = min(mnx[u], mnx[ls[u]]);
        mxx[u] = max(mxx[u], mxx[ls[u]]);
        mny[u] = min(mny[u], mny[ls[u]]);
        mxy[u] = max(mxy[u], mxy[ls[u]]);
    }
    if (rs[u]) {
        mnx[u] = min(mnx[u], mnx[rs[u]]);
        mxx[u] = max(mxx[u], mxx[rs[u]]);
        mny[u] = min(mny[u], mny[rs[u]]);
        mxy[u] = max(mxy[u], mxy[rs[u]]);
    }
}

int build(int l, int r, int d) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    nth_element(p + l, p + mid, p + r + 1, [d](const Pt &a, const Pt &b) {
        return d == 0 ? a.x < b.x : a.y < b.y;
    });
    ls[mid] = build(l, mid - 1, d ^ 1);
    rs[mid] = build(mid + 1, r, d ^ 1);
    pushup(mid);
    return mid;
}

struct Cand {
    long long d;
    int id;
    // 堆顶为「最弱元素」：距离越小越先弹；距离相等时编号越大越先弹
    bool operator<(const Cand &o) const {
        if (d != o.d) return d > o.d;
        return id < o.id;
    }
};

priority_queue<Cand> pq;

inline long long sqr(long long v) { return v * v; }

long long max_dist_box(int u, long long px, long long py) {
    if (!u) return -1;
    long long dx = max(llabs(px - mnx[u]), llabs(px - mxx[u]));
    long long dy = max(llabs(py - mny[u]), llabs(py - mxy[u]));
    return dx * dx + dy * dy;
}

void query_kfar(int u, long long px, long long py) {
    if (!u) return;
    long long cur = sqr(px - p[u].x) + sqr(py - p[u].y);
    if (cur > pq.top().d || (cur == pq.top().d && p[u].id < pq.top().id)) {
        pq.pop();
        pq.push({cur, p[u].id});
    }
    long long dl = max_dist_box(ls[u], px, py);
    long long dr = max_dist_box(rs[u], px, py);
    if (dl > dr) {
        if (dl >= pq.top().d) query_kfar(ls[u], px, py);
        if (dr >= pq.top().d) query_kfar(rs[u], px, py);
    } else {
        if (dr >= pq.top().d) query_kfar(rs[u], px, py);
        if (dl >= pq.top().d) query_kfar(ls[u], px, py);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> p[i].x >> p[i].y;
        p[i].id = i;
    }
    root = build(1, n, 0);
    cin >> m;
    while (m--) {
        long long px, py;
        int k;
        cin >> px >> py >> k;
        while (!pq.empty()) pq.pop();
        for (int i = 0; i < k; ++i) pq.push({-1, 1000000000});
        query_kfar(root, px, py);
        cout << pq.top().id << '\n';
    }
    return 0;
}''', "洛谷 P2093 完整代码")],
      [P("<code>priority_queue</code> 默认是大根堆，要让最弱元素居于堆顶被优先淘汰，<code>operator&lt;</code> 需写成 <code>d &gt; o.d</code>、同距时 <code>id &lt; o.id</code>。")])],
    [P("竞赛用法：高维第 k 近 / 第 k 远查询的标准四件套：静态 KD-Tree + 包围盒估价 + 优先搜更优分支 + 小/大根堆。")],
    cover="覆盖：最远邻剪枝与第 k 远点 / 洛谷 P2093",
    tags=["模型：最远邻剪枝", "估价函数+小根堆", "坑：相等距离tie-break"],
    think=[
        ("在 P2093 中，如果把剪枝条件 <code>if (dl &gt;= pq.top().d)</code> 误写成严格大于 <code>if (dl &gt; pq.top().d)</code>，会在什么数据下出错？",
         "结论：当多个点到查询点的距离完全相等时，写成严格大于会把编号更小的正确答案所在子树直接剪掉，导致 WA。理由：假设当前第 <code>k</code> 远候选是距离为 <code>10</code>、编号为 <code>5</code> 的点，而另一棵子树里存在距离同样为 <code>10</code>、但编号为 <code>2</code> 的点；此时该子树的最大可能距离恰好等于 <code>10</code>，若用 <code>&gt;</code> 就会直接跳过，错失编号更小的点 2。常见错路：只考虑距离不考虑题目第二关键字（编号最小），在共圆或网格对称点集上直接 WA。"),
    ],
))

# 6. 主题二变体：最近邻/最远邻双估价同树查询（WALK 3）
SEC.append(WALK(
    "用法 · 最近邻下界剪枝与最远邻上界剪枝：同树双查最近最远点对",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P6247" target="_blank" rel="noopener">洛谷 P6247 [SDOI2012] 最近最远点对</a> <span class="badge diff">提高+/省选-</span> —— 平面 <code>n ≤ 10⁵</code> 个实数坐标点，同树同时求任意两个不同点间的最小与最大欧氏距离（保留两位小数）。')],
    [("① 按节点下标排除自身的最近邻搜索",
      [P("查询点 <code>p[i]</code> 自身也在树中，更新答案前必须用 <code>if (u != cid)</code> 按节点下标排除自身，切忌用坐标判等（否则会漏掉重合点对的距离 0）。"),
       C(r'''void query_min(int u, int cid, double px, double py) {
    if (!u) return;
    if (u != cid) {
        double d = (px - p[u].x) * (px - p[u].x) + (py - p[u].y) * (py - p[u].y);
        if (d < ans_min) ans_min = d;
    }
    double dl = min_dist_box(ls[u], px, py), dr = min_dist_box(rs[u], px, py);
    if (dl < dr) {
        if (dl < ans_min) query_min(ls[u], cid, px, py);
        if (dr < ans_min) query_min(rs[u], cid, px, py);
    } else {
        if (dr < ans_min) query_min(rs[u], cid, px, py);
        if (dl < ans_min) query_min(ls[u], cid, px, py);
    }
}''', "排除自身的最近邻搜索")],
      [P("枚举所有点共享全局 <code>ans_min</code> / <code>ans_max</code>，越往后阈值越紧，剪枝率越高。")]),
     ("② 完整可编译程序（P6247）",
      [P("一棵 KD-Tree 同时跑 <code>query_min</code> 与 <code>query_max</code>，最后开方输出。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Pt { double x, y; } p[MAXN];

int n, root;
int ls[MAXN], rs[MAXN];
double mnx[MAXN], mxx[MAXN], mny[MAXN], mxy[MAXN];
double ans_min = 1e30, ans_max = 0.0;

void pushup(int u) {
    mnx[u] = mxx[u] = p[u].x;
    mny[u] = mxy[u] = p[u].y;
    if (ls[u]) {
        mnx[u] = min(mnx[u], mnx[ls[u]]);
        mxx[u] = max(mxx[u], mxx[ls[u]]);
        mny[u] = min(mny[u], mny[ls[u]]);
        mxy[u] = max(mxy[u], mxy[ls[u]]);
    }
    if (rs[u]) {
        mnx[u] = min(mnx[u], mnx[rs[u]]);
        mxx[u] = max(mxx[u], mxx[rs[u]]);
        mny[u] = min(mny[u], mny[rs[u]]);
        mxy[u] = max(mxy[u], mxy[rs[u]]);
    }
}

int build(int l, int r, int d) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    nth_element(p + l, p + mid, p + r + 1, [d](const Pt &a, const Pt &b) {
        return d == 0 ? a.x < b.x : a.y < b.y;
    });
    ls[mid] = build(l, mid - 1, d ^ 1);
    rs[mid] = build(mid + 1, r, d ^ 1);
    pushup(mid);
    return mid;
}

inline double min_dist_box(int u, double px, double py) {
    if (!u) return 1e30;
    double dx = max({0.0, mnx[u] - px, px - mxx[u]});
    double dy = max({0.0, mny[u] - py, py - mxy[u]});
    return dx * dx + dy * dy;
}

inline double max_dist_box(int u, double px, double py) {
    if (!u) return -1.0;
    double dx = max(fabs(px - mnx[u]), fabs(px - mxx[u]));
    double dy = max(fabs(py - mny[u]), fabs(py - mxy[u]));
    return dx * dx + dy * dy;
}

void query_min(int u, int cid, double px, double py) {
    if (!u) return;
    if (u != cid) {
        double d = (px - p[u].x) * (px - p[u].x) + (py - p[u].y) * (py - p[u].y);
        if (d < ans_min) ans_min = d;
    }
    double dl = min_dist_box(ls[u], px, py);
    double dr = min_dist_box(rs[u], px, py);
    if (dl < dr) {
        if (dl < ans_min) query_min(ls[u], cid, px, py);
        if (dr < ans_min) query_min(rs[u], cid, px, py);
    } else {
        if (dr < ans_min) query_min(rs[u], cid, px, py);
        if (dl < ans_min) query_min(ls[u], cid, px, py);
    }
}

void query_max(int u, int cid, double px, double py) {
    if (!u) return;
    if (u != cid) {
        double d = (px - p[u].x) * (px - p[u].x) + (py - p[u].y) * (py - p[u].y);
        if (d > ans_max) ans_max = d;
    }
    double dl = max_dist_box(ls[u], px, py);
    double dr = max_dist_box(rs[u], px, py);
    if (dl > dr) {
        if (dl > ans_max) query_max(ls[u], cid, px, py);
        if (dr > ans_max) query_max(rs[u], cid, px, py);
    } else {
        if (dr > ans_max) query_max(rs[u], cid, px, py);
        if (dl > ans_max) query_max(ls[u], cid, px, py);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) cin >> p[i].x >> p[i].y;
    root = build(1, n, 0);
    for (int i = 1; i <= n; ++i) {
        query_min(root, i, p[i].x, p[i].y);
        query_max(root, i, p[i].x, p[i].y);
    }
    cout << fixed << setprecision(2) << sqrt(ans_min) << ' ' << sqrt(ans_max) << '\n';
    return 0;
}''', "洛谷 P6247 完整代码")],
      [P("注意对抗性圆周点集可卡退化最近/最远邻剪枝；正式赛纯静态最远点对可用凸包+旋转卡壳保证严格 <code>O(n log n)</code>。")])],
    [P("竞赛用法：<code>min_dist_box</code> 与 <code>max_dist_box</code> 只需改动距离公式即可无缝迁移至曼哈顿距离或高维欧氏距离。")],
    cover="覆盖：最近/最远邻双估价 / 洛谷 P6247",
    tags=["模型：双估价剪枝", "min/max_dist_box", "坑：按编号排除自身"],
    think=[
        ("如果把平面所有点都故意放在同一个以原点为圆心的大圆周上，再询问到原点的最近邻，KD-Tree 的估价剪枝为什么会失效？",
         "结论：因为所有点到原点的真实距离都等于半径 <code>R</code>，几乎每个子树的包围盒都会被圆弧穿过，导致 <code>min_dist_box</code> 严格小于 <code>R</code>，无法剪枝而退化成遍历全树 <code>O(n)</code>。理由：包围盒是轴对齐矩形，圆心到与圆相交的矩形的最小距离总小于圆半径，因此估价下界始终达不到 <code>R</code>。常见错路：把 KD-Tree 最近邻当成最坏 <code>O(log n)</code> 的确定性算法，在卡 KD-Tree 的几何题中盲目套用而 TLE；对静态最近点对/最远点对，分治与旋转卡壳才具有最坏 <code>O(n log n)</code> 保障。"),
    ],
))

# 6. 易错对比图 + WARN + REPRO
SEC.append(DIAG("compare", cap="KD-Tree vs 树套树 / CDQ 分治选型对照",
                left=("优先用 KD-Tree", [
                    "内存卡得很死（如 20MB~64MB），要求严格 O(n) 空间",
                    "查询区域不是轴对齐矩形（如圆、半平面 ax+by<c、最近/最远邻）",
                    "在线二维单点加 + 矩形统计且查询数较小（q ≤ 2e5）",
                ]),
                right=("优先用树套树或 CDQ 分治", [
                    "离线二维/三维数点：CDQ 分治时间严格 O(n log² n) 且常数极小",
                    "要求最坏 O(log² n) 的强制在线静态/动态第 k 小",
                    "对抗性圆周点集最近/最远点对：改用平面分治或旋转卡壳",
                ])))

SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（建树用 std::sort 代替 nth_element）：</b>每层做全排序会让建树退化到 <code>O(n log² n)</code>，且动态替罪羊重构的常数成倍放大；务必使用 <code>nth_element</code> 线性切分。",
    "<b>错 2（坐标差平方溢出 int）：</b>二维坐标范围常见 <code>[0, 10⁹]</code>，差值平方高达 <code>2×10¹⁸</code>，必须把 <code>dx, dy</code> 转为 <code>long long</code> 后再相乘。",
    "<b>错 3（两棵子树剪枝判断未实时读堆顶）：</b>先算完 <code>dl, dr</code> 并按优劣排序后，第二棵子树的剪枝条件一定要拿「第一棵子树递归返回后更新过的最新堆顶 / 最优解」比较，而不是提前把阈值存成局部变量。",
    "<b>错 4（用坐标相等代替编号排除自身）：</b>查平面点对时若存在重合的亮点，按 <code>p[u].x == px &amp;&amp; p[u].y == py</code> 过滤会把合法的重合点对（距离 0）误当成自身排掉。",
]))

SEC.append(REPRO(
    "独立默写静态建树 + <code>min_dist_box</code> + <code>max_dist_box</code>，生成 <code>n = 200</code> 的随机点集（刻意掺入重合点、共线点、共圆点）与 <code>O(n²)</code> 暴力核对 P2093 与 P6247 的全部输出。",
    "把 P4148 中的重构阈值 <code>ALPHA</code> 分别设为 <code>0.6</code>、<code>0.725</code>、<code>0.95</code> 并在递增斜线插入点上计时，观察失衡阈值对重构次数与查询深度的权衡。",
))

# 7. 数学补给
M = MATH("k 维 KD-Tree 区域查询复杂度证明", [
    P("设 <code>k</code> 维空间中有 <code>n</code> 个点，按 <code>0, 1, …, k-1</code> 维度周期性轮换中位数切分。考虑查询超长方体的任意一个 <code>(k - 1)</code> 维边界超平面 <code>H</code>（例如二维中的一条水平或竖直线，三维中的一个平面）："),
    P("每向下经过 <code>k</code> 层，当前超矩形被正交切分成 <code>2^k</code> 个子块，每个子块包含约 <code>n / 2^k</code> 个点。其中垂直于 <code>H</code> 的那 1 次切分把 <code>H</code> 彻底隔离到单侧，其余 <code>k - 1</code> 次切分均可能被 <code>H</code> 穿过，因此 <code>H</code> 最多同时与 <code>2^(k - 1)</code> 个子块相交。"),
    P("于是递归访问边界相交节点的次数满足递推式：<code>T(n) = 2^(k - 1) · T(n / 2^k) + O(1)</code>。根据主定理，<code>log_(2^k)(2^(k - 1)) = (k - 1) / k = 1 - 1 / k</code>，故最坏单次区域查询复杂度严格为 <code>O(n^(1 - 1/k))</code>。当 <code>k = 2</code> 时即 <code>O(√n)</code>；当 <code>k = 3</code> 时为 <code>O(n^(2/3))</code>。维度越高，<code>1 - 1/k</code> 越接近 1，这就是高维空间中的「维数灾难」。"),
])

# 8. 自测清单
CHECK = [
    "能推导二维 KD-Tree 矩形查询复杂度为 O(√n)，并推广到 k 维的 O(n^(1 - 1/k))。",
    "能默写 nth_element 建树、pushup 维护包围盒与替罪羊式动态重构（P4148）。",
    "能准确写出 min_dist_box 与 max_dist_box 两个估价函数，并用优先搜更优分支 + 实时阈值做剪枝。",
    "能把任意线性不等式 ax + by < c 转化为包围盒 4 个角点的全包含 / 全排斥剪枝（挑战 2）。",
]

# 9. 挑战题 1：P4357 [CQOI2016] K 远点对
CH1 = CH(
    "[CQOI2016] K 远点对", "P4357", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P4357",
    [P("已知平面内 <code>n</code> 个整数点（<code>n ≤ 10⁵</code>，<code>0 ≤ x, y &lt; 2³¹</code>），求所有无序点对 <code>(i, j)</code>（<code>1 ≤ i &lt; j ≤ n</code>）之间欧氏距离平方的第 <code>k</code> 大值（<code>1 ≤ k ≤ 100</code>）。")],
    sample="输入：\n5 3\n0 0\n0 1\n1 0\n1 1\n2 0\n\n输出：\n4",
    hint=[
        "如果把每个点都放进 KD-Tree 查询它的最远邻，每对无序点对 <code>(i, j)</code> 会被 <code>i</code> 查 <code>j</code> 和 <code>j</code> 查 <code>i</code> 各算恰好几次？",
        "维护一个容量为 <code>2k</code> 的全局小根堆（初始填 <code>2k</code> 个 0），枚举所有点 <code>1..n</code> 用全局堆做最远邻剪枝，最后堆顶是什么？",
    ],
    idea=[
        "所有无序对 <code>(i &lt; j)</code> 的距离中第 <code>k</code> 大，恰好等于所有有序对 <code>(i != j)</code> 的距离中第 <code>2k</code> 大（每对无序点对恰好对应 <code>(i, j)</code> 和 <code>(j, i)</code> 两个相等的距离；因为 <code>k ≤ 100</code>，<code>2k ≤ 200</code> 极小）。",
        "建立静态 KD-Tree（优先按方差大维划分以抗偏斜数据），初始化一个含 <code>2k</code> 个 <code>0</code> 的小根堆 <code>pq</code>。",
        "枚举每个点 <code>i = 1..n</code> 在 KD-Tree 上做最远邻搜索：每次遇到节点 <code>u != i</code> 计算距离平方 <code>d</code>，若 <code>d &gt; pq.top()</code> 则弹出堆顶并压入 <code>d</code>；递归左右儿子前先算 <code>max_dist_box</code>，优先进大的一侧，只要 <code>dl &gt; pq.top()</code> 才进入（因为只求数值不求编号，相等可以直接剪掉！）。",
        "全部点搜索结束后，小根堆顶 <code>pq.top()</code> 即为答案。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Pt { long long x, y; } p[MAXN];

int n, k, root;
int ls[MAXN], rs[MAXN];
long long mnx[MAXN], mxx[MAXN], mny[MAXN], mxy[MAXN];
priority_queue<long long, vector<long long>, greater<long long>> pq;

void pushup(int u) {
    mnx[u] = mxx[u] = p[u].x;
    mny[u] = mxy[u] = p[u].y;
    if (ls[u]) {
        mnx[u] = min(mnx[u], mnx[ls[u]]);
        mxx[u] = max(mxx[u], mxx[ls[u]]);
        mny[u] = min(mny[u], mny[ls[u]]);
        mxy[u] = max(mxy[u], mxy[ls[u]]);
    }
    if (rs[u]) {
        mnx[u] = min(mnx[u], mnx[rs[u]]);
        mxx[u] = max(mxx[u], mxx[rs[u]]);
        mny[u] = min(mny[u], mny[rs[u]]);
        mxy[u] = max(mxy[u], mxy[rs[u]]);
    }
}

int build(int l, int r) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    double ax = 0, ay = 0, vx = 0, vy = 0;
    for (int i = l; i <= r; ++i) { ax += p[i].x; ay += p[i].y; }
    int cnt = r - l + 1;
    ax /= cnt; ay /= cnt;
    for (int i = l; i <= r; ++i) {
        double dx = p[i].x - ax, dy = p[i].y - ay;
        vx += dx * dx; vy += dy * dy;
    }
    int d = (vx >= vy) ? 0 : 1;
    nth_element(p + l, p + mid, p + r + 1, [d](const Pt &a, const Pt &b) {
        return d == 0 ? a.x < b.x : a.y < b.y;
    });
    ls[mid] = build(l, mid - 1);
    rs[mid] = build(mid + 1, r);
    pushup(mid);
    return mid;
}

inline long long sqr(long long v) { return v * v; }

inline long long max_dist_box(int u, long long px, long long py) {
    if (!u) return -1;
    long long dx = max(llabs(px - mnx[u]), llabs(px - mxx[u]));
    long long dy = max(llabs(py - mny[u]), llabs(py - mxy[u]));
    return dx * dx + dy * dy;
}

void query_far(int u, int cid, long long px, long long py) {
    if (!u) return;
    if (u != cid) {
        long long d = sqr(px - p[u].x) + sqr(py - p[u].y);
        if (d > pq.top()) {
            pq.pop();
            pq.push(d);
        }
    }
    long long dl = max_dist_box(ls[u], px, py);
    long long dr = max_dist_box(rs[u], px, py);
    if (dl > dr) {
        if (dl > pq.top()) query_far(ls[u], cid, px, py);
        if (dr > pq.top()) query_far(rs[u], cid, px, py);
    } else {
        if (dr > pq.top()) query_far(rs[u], cid, px, py);
        if (dl > pq.top()) query_far(ls[u], cid, px, py);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> k)) return 0;
    for (int i = 1; i <= n; ++i) cin >> p[i].x >> p[i].y;
    root = build(1, n);
    for (int i = 0; i < 2 * k; ++i) pq.push(0);
    for (int i = 1; i <= n; ++i) {
        query_far(root, i, p[i].x, p[i].y);
    }
    cout << pq.top() << '\n';
    return 0;
}''',
    explain=[
        ("for (int i = 0; i < 2 * k; ++i) pq.push(0);", "全局小根堆维护前 2k 大有序点对，对应前 k 大无序点对"),
        ("if (dl > pq.top())", "本题只求第 k 大距离值，估价等于堆顶也无法把堆顶变得更大，直接严格大于剪枝"),
        ("int d = (vx >= vy) ? 0 : 1;", "按方差更大维切分，大幅提升退化长条点集上的剪枝效率"),
    ],
    pitfalls=[
        "忘记把小根堆容量设为 <code>2 * k</code>（误设为 <code>k</code>），会把第 <code>⌈k/2⌉</code> 远点对输出成答案。",
        "若所有点都在 <code>[0, 2³¹-1]</code>，单维差平方可达 <code>4.6×10¹⁸</code>，两维相加可达 <code>9.22×10¹⁸</code>，刚好贴着有符号 <code>long long</code> 上限；若数据卡满边界，可改用 <code>unsigned long long</code> 或 <code>__int128</code> 防溢出。",
    ],
)

# 10. 挑战题 2：P4475 巧克力王国（半平面线性约束 KD-Tree 剪枝）
CH2 = CH(
    "巧克力王国（半平面线性约束求和）", "P4475", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P4475",
    [P("有 <code>n</code> 块巧克力（<code>n, m ≤ 5×10⁴</code>），第 <code>i</code> 块有坐标 <code>(x[i], y[i])</code> 与美味度 <code>h[i]</code>（<code>|x|, |y|, h ≤ 10⁹</code>）。接下来有 <code>m</code> 位客人，每人给出参数 <code>a, b, c</code>（<code>|a|, |b|, |c| ≤ 10⁹</code>），求所有满足严格不等式 <code>a · x[i] + b · y[i] &lt; c</code> 的巧克力美味度总和。")],
    sample="输入：\n3 3\n1 2 5\n3 1 4\n2 2 1\n2 1 6\n1 3 5\n1 3 7\n\n输出：\n5\n0\n4",
    hint=[
        "二元线性函数 <code>f(x, y) = a·x + b·y</code> 在一个矩形区域 <code>[mnx, mxx] × [mny, mxy]</code> 内的最大值和最小值一定出现在哪里？",
        "把包围盒的 4 个顶点代入 <code>a·x + b·y &lt; c</code> 统计满足的角点数：如果 4 个角点全满足，整棵子树怎样？如果 0 个角点满足，整棵子树又怎样？",
    ],
    idea=[
        "线性函数 <code>f(x, y) = ax + by</code> 在凸多边形（特别是轴对齐矩形包围盒）上的极值必然在 4 个顶点处取到！",
        "对 KD-Tree 的任意节点 <code>u</code>，把其包围盒的 4 个角点 <code>(mnx, mny), (mnx, mxy), (mxx, mny), (mxx, mxy)</code> 代入判断是否满足 <code>a·x + b·y &lt; c</code>，记满足个数为 <code>ok</code>（注意 <code>a·x + b·y</code> 需用 <code>long long</code>，因为可达 <code>2×10¹⁸</code>）：",
        "① 若 <code>ok == 4</code>：由于矩形内任意点都是 4 个顶点的凸组合，整个包围盒所有点必全满足 <code>ax + by &lt; c</code>，直接 <code>return sum[u]</code>！",
        "② 若 <code>ok == 0</code>：说明 4 个顶点均满足 <code>ax + by ≥ c</code>，整个包围盒内绝无任何点满足严格小于 <code>c</code>，直接 <code>return 0</code> 剪枝！",
        "③ 若 <code>1 ≤ ok ≤ 3</code>：直线 <code>ax + by = c</code> 穿过包围盒，检验当前节点 <code>u</code> 自身并递归左右儿子。单次查询最坏 <code>O(√n)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 50005;

struct Choc {
    long long x, y, h;
} p[MAXN];

int n, m, root;
int ls[MAXN], rs[MAXN];
long long mnx[MAXN], mxx[MAXN], mny[MAXN], mxy[MAXN], sum_h[MAXN];

void pushup(int u) {
    mnx[u] = mxx[u] = p[u].x;
    mny[u] = mxy[u] = p[u].y;
    sum_h[u] = p[u].h;
    if (ls[u]) {
        mnx[u] = min(mnx[u], mnx[ls[u]]);
        mxx[u] = max(mxx[u], mxx[ls[u]]);
        mny[u] = min(mny[u], mny[ls[u]]);
        mxy[u] = max(mxy[u], mxy[ls[u]]);
        sum_h[u] += sum_h[ls[u]];
    }
    if (rs[u]) {
        mnx[u] = min(mnx[u], mnx[rs[u]]);
        mxx[u] = max(mxx[u], mxx[rs[u]]);
        mny[u] = min(mny[u], mny[rs[u]]);
        mxy[u] = max(mxy[u], mxy[rs[u]]);
        sum_h[u] += sum_h[rs[u]];
    }
}

int build(int l, int r, int d) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    nth_element(p + l, p + mid, p + r + 1, [d](const Choc &a, const Choc &b) {
        return d == 0 ? a.x < b.x : a.y < b.y;
    });
    ls[mid] = build(l, mid - 1, d ^ 1);
    rs[mid] = build(mid + 1, r, d ^ 1);
    pushup(mid);
    return mid;
}

inline bool check_pt(long long x, long long y, long long a, long long b, long long c) {
    return a * x + b * y < c;
}

long long query(int u, long long a, long long b, long long c) {
    if (!u) return 0;
    int ok = 0;
    ok += check_pt(mnx[u], mny[u], a, b, c);
    ok += check_pt(mnx[u], mxy[u], a, b, c);
    ok += check_pt(mxx[u], mny[u], a, b, c);
    ok += check_pt(mxx[u], mxy[u], a, b, c);
    if (ok == 4) return sum_h[u];
    if (ok == 0) return 0;
    long long res = check_pt(p[u].x, p[u].y, a, b, c) ? p[u].h : 0;
    res += query(ls[u], a, b, c);
    res += query(rs[u], a, b, c);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) cin >> p[i].x >> p[i].y >> p[i].h;
    root = build(1, n, 0);
    while (m--) {
        long long a, b, c;
        cin >> a >> b >> c;
        cout << query(root, a, b, c) << '\n';
    }
    return 0;
}''',
    explain=[
        ("int ok = 0; ok += check_pt(...);", "利用线性函数在矩形 4 个顶点取极值的凸性，O(1) 判定整棵子树是全包含、全排斥还是被直线穿过"),
        ("if (ok == 4) return sum_h[u];", "4 个角点全在半平面内时，直接打包返回子树美味度总和"),
        ("if (ok == 0) return 0;", "4 个角点均满足 ax + by >= c 时，内部任意点必也 >= c，整棵子树直接剪枝"),
    ],
    pitfalls=[
        "<code>a * x + b * y</code> 与美味度之和 <code>sum_h</code> 均可能超过 32 位 <code>int</code>，全部参数与求和变量必须开 <code>long long</code>。",
        "本题要求严格小于 <code>&lt; c</code>；如果题目改成圆内统计 <code>(x - cx)² + (y - cy)² ≤ R²</code>，则只需用 <code>max_dist_box ≤ R²</code> 判全包含、<code>min_dist_box &gt; R²</code> 判全排斥，与本题思想完全相通！",
    ],
)

LESSONS = [LESSON(
    110, "KD-Tree 与高维空间检索",
    "掌握 KD-Tree 的中位数/方差划分、包围盒剪枝、替罪羊式动态重构，以及最近邻/最远邻与半平面检索。",
    80, ["KD-Tree", "最近邻", "剪枝重构"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · K-D Tree", "《算法竞赛进阶指南》"],
)]
