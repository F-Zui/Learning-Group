# -*- coding: utf-8 -*-
"""第 101 节 · zkw 线段树、李超线段树与扫描线"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P(
    "掌握普通懒标记线段树（第 96 节）和权值动态开点线段树（第 100 节）之后，本节按主题攻克线段树家族三大高频进阶变形："
    "用于矩形面积/周长并的<b>扫描线（无 pushdown 永久计数线段树）</b>、追求极致常数与位运算非递归的<b>zkw 线段树</b>，"
    "以及维护平面一次函数与线段最值的<b>李超线段树</b>。"
))
SEC.append(P(
    "三者的共同突破口在于<b>打破「区间修改必须写懒标记下传」的定式</b>：扫描线借成对加减免去 <code>pushdown</code>，"
    "zkw 线段树把递归压成自底向上位运算循环，李超线段树则用「标记永久化 + 中点胜负分流」把几何极值直接编码进静态区间树。"
))
SEC.append(Q("真正理解线段树的分界线，是知道什么时候不需要 pushdown，以及如何把几何或位运算结构直接编码进树节点。"))

# ==================================================================
# 主题一：扫描线（无 pushdown 永久计数线段树）
# ==================================================================
SEC.append(INTRO(
    "扫描线线段树：离散化基本段与永久覆盖计数",
    what=[P("将平面矩形沿横坐标拆为左入边（<code>+1</code>）与右出边（<code>-1</code>）两类竖边事件，把离散化后的纵坐标区间切成 <code>m - 1</code> 条互不重叠的<b>基本段</b>（第 i 号叶子代表 <code>[ys[i - 1], ys[i])</code>），在线段树节点上维护完整覆盖次数 <code>cnt[u]</code> 与有效覆盖总长 <code>len[u]</code>。")],
    can=[L([
        "O(n log n) 求解矩形面积并、矩形周长并、至少被覆盖 k 次的面积并；",
        "无需编写 <code>pushdown</code>，全局覆盖长度直接读根节点 <code>len[1]</code>；",
        "配合区间最值维护可转化解决「固定窗口内最大点权和」等问题。",
    ])],
    frame=[
        C("struct Event {\n"
          "    long long x, y1, y2;\n"
          "    int delta; // 左入边 +1，右出边 -1\n"
          "    bool operator<(const Event &o) const { return x < o.x; }\n"
          "};\n"
          "void pushup(int u, int l, int r) {\n"
          "    if (cnt[u] > 0) len[u] = ys[r] - ys[l - 1];\n"
          "    else if (l == r) len[u] = 0;\n"
          "    else len[u] = len[u << 1] + len[u << 1 | 1];\n"
          "}", "扫描线事件与无 pushdown 的 pushup 骨架"),
        T(["关键项", "规范与说明"], [
            ["离散化映射（0-based ys）", "区间 [y1, y2] 对应基本段 [lower_bound(y1) + 1, lower_bound(y2)]"],
            ["数组空间", "n 个矩形有 2n 个纵坐标、2n - 1 个叶子，树数组须开 8 * MAXN"],
            ["数值类型", "坐标达 10^9，面积达 10^18，len 与 ans 必须全开 long long"],
        ]),
    ],
    cover="覆盖：扫描线基本段定义 / 节点语义 / 空间规范",
    think=[
        ("如果扫描线要支持「在任意时刻查询子区间 [ql, qr] 内的被覆盖长度」（而不只是查根节点 len[1]），还能不写 pushdown 吗？",
         "结论：不能直接沿用只读 len[u] 的写法，但依然可以通过「标记永久化」免去 pushdown。理由：若某祖先节点 cnt[anc] > 0，则其整个管辖区间被完全覆盖，查询落入其内部的子区间 [ql, qr] 时，即使子节点的 cnt 为 0，实际覆盖长度也等于区间交集长度。因此查询函数只需把路径上是否遇到过 cnt > 0 作为参数传递，一旦为真直接返回交集长度即可。常见错路：查子区间时直接返回子树 len 之和，漏掉了祖先节点尚未下传的整段覆盖。"),
    ],
))

SEC.append(DERIVE(
    "扫描线为何彻底免去 pushdown",
    [P("问题：普通懒标记线段树无法直接通过一次区间加减反推出「区间内大于 0 的位置总长度」；扫描线凭什么只靠 <code>cnt[u]</code> 和 <code>pushup</code> 就能正确维护有效覆盖总长？")],
    [("第一步：节点管辖基本段，且 +1 与 -1 严格成对落在同一组节点",
      [P("纵坐标排序去重得到 <code>ys[0..m-1]</code> 后，每个矩形的左右竖边对应<b>完全相同的离散化段区间</b> <code>[ql, qr]</code>。线段树拆分 <code>[ql, qr]</code> 的路径只取决于区间端点，因此左边界加在节点 u 上的 <code>+1</code>，必然由同一矩形右边界在同一个节点 u 上的 <code>-1</code> 精确抵消。")],
      [P("验证：任意时刻对任意节点 u 恒有 <code>cnt[u] &gt;= 0</code>，不会出现需要从祖先借 <code>cnt</code> 来抵消负数的情形，故彻底无需 <code>pushdown</code>。")]),
     ("第二步：cnt 归零时的自底向上还原",
      [P("当 <code>cnt[u] &gt; 0</code> 时，整段 <code>[ys[l - 1], ys[r]]</code> 被完整覆盖，直接赋值 <code>len[u] = ys[r] - ys[l - 1]</code>；当 <code>cnt[u]</code> 降回 0 时，子树内部可能仍有更窄的矩形覆盖着，因此非叶节点令 <code>len[u] = len[u &lt;&lt; 1] + len[u &lt;&lt; 1 | 1]</code>，叶节点（<code>l == r</code>）直接置 0。")],
      [P("验证：全局只需读取根节点 <code>len[1]</code>，不存在未下传标记对子树查询的遮蔽，单次事件修改 O(log n)。")])],
    [P("结论：扫描线以「基本段建树 + 成对抵消 + 只问根长」三个性质为前提，用 4 行 <code>pushup</code> 替代了全部懒标记下传逻辑。")],
    cover="覆盖：基本段映射 / 成对抵消 / 无 pushdown 证明",
))

SEC.append(WALK(
    "扫描线标准落地：离散化基本段求矩形面积并",
    [P('例题 · 【模板】扫描线 &amp; 矩形面积并 · <a href="https://www.luogu.com.cn/problem/P5490" target="_blank" rel="noopener">洛谷 P5490</a> <span class="badge diff">提高+/省选-</span> —— 给 n ≤ 10<sup>5</sup> 个坐标在 [0, 10<sup>9</sup>] 的矩形 (x<sub>1</sub>, y<sub>1</sub>, x<sub>2</sub>, y<sub>2</sub>)，求面积并。'),
     C("输入：\n2\n100 100 200 200\n150 150 250 255\n\n输出：\n18000", "样例")],
    [("① 离散化纵坐标并按 x 排序扫描",
      [P("收集全部 2n 个纵坐标去重得 <code>ys[0..m-1]</code>，将每个矩形拆为 <code>+1/-1</code> 事件按 x 升序扫描，累加 <code>len[1] * (ev[i + 1].x - ev[i].x)</code>。"),
       C("int ql = (int)(lower_bound(ys, ys + m, ev[i].y1) - ys) + 1;\n"
         "int qr = (int)(lower_bound(ys, ys + m, ev[i].y2) - ys);\n"
         "if (ql <= qr) update(1, 1, m - 1, ql, qr, ev[i].delta);\n"
         "ans += len[1] * (ev[i + 1].x - ev[i].x);", "离散化映射与面积累加"),
       DIAG("flow", cap="扫描线计算矩形面积并完整执行流程", items=[
           "读入 n 个矩形，收集全部 y1, y2 到 ys 并排序去重得到 m 个点",
           {"c": "ev.push_back({x1, y1, y2, +1}); ev.push_back({x2, y1, y2, -1});", "t": "拆分每个矩形为左右竖边事件并按 x 升序排序"},
           {"c": "ql = lower_bound(y1) + 1; qr = lower_bound(y2);", "t": "把纵坐标区间 [y1, y2] 映射到基本段下标 [ql, qr]（注意右端不加 1）"},
           {"c": "update(1, 1, m - 1, ql, qr, ev[i].delta);", "t": "更新线段树 cnt 与有效覆盖长度 len[1]"},
           {"c": "ans += len[1] * (ev[i + 1].x - ev[i].x);", "t": "把当前纵轴有效长度乘以到下一条竖边的水平跨度，累加面积"},
       ])],
      [P("为什么 <code>qr = lower_bound(y2)</code> 不再加 1？因为第 k 条基本段是 <code>[ys[k - 1], ys[k]]</code>；若 <code>y1 = ys[a], y2 = ys[b]</code>，覆盖的段编号恰好是 <code>a + 1</code> 到 <code>b</code>。")]),
     ("② 无 pushdown 区间更新",
      [P("命中完全覆盖区间后更新 <code>cnt[u] += d</code>，必须紧接着调用 <code>pushup(u, l, r)</code>；叶节点用 <code>else if (l == r) len[u] = 0</code> 拦截，避免越界访问 <code>u &lt;&lt; 1</code>。"),
       C("void update(int u, int l, int r, int ql, int qr, int d) {\n"
         "    if (ql <= l && r <= qr) {\n"
         "        cnt[u] += d;\n"
         "        pushup(u, l, r);\n"
         "        return;\n"
         "    }\n"
         "    int mid = (l + r) >> 1;\n"
         "    if (ql <= mid) update(u << 1, l, mid, ql, qr, d);\n"
         "    if (qr > mid)  update(u << 1 | 1, mid + 1, r, ql, qr, d);\n"
         "    pushup(u, l, r);\n"
         "}", "扫描线核心更新")],
      [P("当 <code>cnt[u]</code> 从 1 减回 0 时，<code>len[u]</code> 必须由左右儿子重新汇总，绝不能直接清零。")]),
     ("③ 完整程序",
      [P("可直接提交通过洛谷 P5490 的完整 C++17 代码："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXT = 800005; // 4 * (2 * MAXN)

struct Event {
    long long x, y1, y2;
    int delta;
    bool operator<(const Event &o) const { return x < o.x; }
};

long long ys[MAXN * 2];
int cnt[MAXT];
long long len[MAXT];

void pushup(int u, int l, int r) {
    if (cnt[u] > 0) len[u] = ys[r] - ys[l - 1];
    else if (l == r) len[u] = 0;
    else len[u] = len[u << 1] + len[u << 1 | 1];
}

void update(int u, int l, int r, int ql, int qr, int d) {
    if (ql <= l && r <= qr) {
        cnt[u] += d;
        pushup(u, l, r);
        return;
    }
    int mid = (l + r) >> 1;
    if (ql <= mid) update(u << 1, l, mid, ql, qr, d);
    if (qr > mid)  update(u << 1 | 1, mid + 1, r, ql, qr, d);
    pushup(u, l, r);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<Event> ev;
    ev.reserve(2 * n);
    int yc = 0;
    for (int i = 0; i < n; ++i) {
        long long x1, y1, x2, y2;
        cin >> x1 >> y1 >> x2 >> y2;
        ys[yc++] = y1;
        ys[yc++] = y2;
        ev.push_back({x1, y1, y2, 1});
        ev.push_back({x2, y1, y2, -1});
    }
    sort(ys, ys + yc);
    int m = (int)(unique(ys, ys + yc) - ys);
    sort(ev.begin(), ev.end());

    long long ans = 0;
    for (int i = 0; i + 1 < (int)ev.size(); ++i) {
        int ql = (int)(lower_bound(ys, ys + m, ev[i].y1) - ys) + 1;
        int qr = (int)(lower_bound(ys, ys + m, ev[i].y2) - ys);
        if (ql <= qr) update(1, 1, m - 1, ql, qr, ev[i].delta);
        ans += len[1] * (ev[i + 1].x - ev[i].x);
    }
    cout << ans << '\n';
    return 0;
}''', "洛谷 P5490 扫描线矩形面积并完整代码")],
      [P("总时间 O(n log n)，空间 O(n)。样例核对：ys = [100, 150, 200, 255]，三段水平跨度面积分别为 5000 + 7750 + 5250 = 18000。")])],
    [P("竞赛用法：平面矩形面积并、至少覆盖 k 次的面积并（多开 len[u][0..k]）、窗口内最大点权和（矩形交点加减转全局最值）均是扫描线标准题型。")],
    cover="覆盖：洛谷 P5490 / 扫描线 + 无 pushdown 线段树",
    tags=["模型：扫描线", "O(n log n)", "坑：8N空间与左闭右开段"],
    think=[
        ("在 P5490 中，如果遇到多条事件横坐标 x 相等，按任意顺序处理会不会影响最终面积？",
         "结论：求矩形面积并时不影响正确性；但求矩形周长并（如 P1856）时必须严格按「入边 +1 在前，出边 -1 在后」排序！理由：面积并中相邻两条同 x 事件之间的跨度 ev[i+1].x - ev[i].x == 0，中间过程 len[1] 无论怎么抖动乘以 0 贡献都是 0，等该 x 处所有事件都处理完毕后，len[1] 的净结果与顺序无关；而周长并要累加每次 |len[1] - prev_len|，同 x 先出后入会凭空产生抖动多算重合边。常见错路：把面积并的排序直接搬到周长并里，遇到相邻紧贴矩形直接 WA。"),
    ],
))

# ==================================================================
# 主题二：zkw 线段树（自底向上非递归）
# ==================================================================
SEC.append(INTRO(
    "zkw 线段树：满二叉树布局与位运算非递归",
    what=[P("将原数组 <code>1..n</code> 补齐到满二叉树底层：取最小的 2 的幂 <code>M &gt;= n + 2</code>，叶子直接落在 <code>tr[M + 1 .. M + n]</code>，两端保留 <code>tr[M]</code> 与 <code>tr[M + n + 1]</code> 作为开区间哨兵，全操作改成自底向上位运算循环。")],
    can=[L([
        "O(n) 倒序循环建树，无需任何递归；",
        "O(log n) 单点修改与区间查询，常数比递归线段树快 3~5 倍，空间仅需 2M；",
        "适合卡常严苛的单点改+区间查（及可标记永久化的区间加+区间和）。",
    ])],
    frame=[
        DIAG("btree", cap="zkw 线段树满二叉树布局（n=4, M=8：叶子落在 9..12，查 [2,4] 时开区间为 9 与 13）", root={
            "t": "1", "kids": [
                {"t": "2", "kids": [
                    {"t": "4", "kids": [{"t": "8(哨)"}, {"t": "9(a1)"}]},
                    {"t": "5", "kids": [{"t": "10(a2)"}, {"t": "11(a3)"}]},
                ]},
                {"t": "3", "kids": [
                    {"t": "6", "kids": [{"t": "12(a4)"}, {"t": "13(哨)"}]},
                    {"t": "7", "kids": [{"t": "14"}, {"t": "15"}]},
                ]},
            ]}, note="查 [2,4]：初值 s=9(a1), t=13(哨)。9 是右儿子不取，13 是右儿子取左兄弟 12；上跳 s=4, t=6，4 是左儿子取右兄弟 5([a2,a3])，6 是左儿子不取；上跳 s=2, t=3 为兄弟停止！"),
        T(["位运算写法", "等价语义与作用"], [
            ["while (M <= n + 1) M <<= 1;", "确保 M >= n + 2，给开区间端点 0 和 n+1 留出同层哨兵"],
            ["s ^ t ^ 1", "只要 s 与 t 还不是亲兄弟（同父），循环继续上跳"],
            ["~s & 1 / s ^ 1", "s 为左儿子时，其右兄弟 s ^ 1 完全落在查询区间内"],
            ["t & 1 / t ^ 1", "t 为右儿子时，其左兄弟 t ^ 1 完全落在查询区间内"],
        ]),
    ],
    cover="覆盖：满二叉树偏移 M / 开区间哨兵 / 位运算语义",
    think=[
        ("zkw 线段树为什么要求 M >= n + 2 而不是 M >= n？",
         "结论：必须为开区间端点 l - 1 = 0 和 r + 1 = n + 1 预留哨兵位置，防止上跳越界或 s、t 永远不相遇。理由：当查询整个序列 [1, n] 时，s = 0 + M = M，t = n + 1 + M；如果 M == n，则 t = 2n + 1 已经越出底层 [M, 2M - 1] 进入下一层，导致 s 和 t 深度不同步，s ^ t ^ 1 永不为 0 而死循环！M >= n + 2 保证 M 与 M + n + 1 同处最底层。常见错路：习惯性写成 while (M < n) M <<= 1，查 [1, n] 时直接卡死 TLE。"),
    ],
))

SEC.append(DERIVE(
    "zkw 线段树如何用 4 行位运算精准拆分闭区间 [l, r]",
    [P("问题：不写递归、不传区间左右边界 <code>[L, R]</code>，仅凭底层节点编号，怎样让左右两个指针自底向上恰好扫遍闭区间 <code>[l, r]</code> 的全部极大覆盖节点？")],
    [("第一步：把闭区间 [l, r] 转为开区间 (s, t) 同步上跳",
      [P("令 <code>s = l + M - 1</code>、<code>t = r + M + 1</code>。因为 <code>s</code> 和 <code>t</code> 分别严格位于目标区间左右外侧 1 格且处于同一层，同步执行 <code>s &gt;&gt;= 1, t &gt;&gt;= 1</code> 始终保持二者同深度。")],
      [P("验证：若 <code>s</code> 是左儿子（偶数），它和右兄弟 <code>s ^ 1</code> 共享父亲，且右兄弟必然全在 <code>(s, t)</code> 内部（否则 <code>s</code> 与 <code>t</code> 已经是亲兄弟，循环已终止）；对 <code>t</code> 为右儿子对称成立。")]),
     ("第二步：s ^ t ^ 1 终止时恰好不重不漏",
      [P("每上跳一层，未被吸收的内部节点始终严格夹在新的 <code>s</code> 与 <code>t</code> 之间。当 <code>s</code> 与 <code>t</code> 首次成为亲兄弟（<code>s ^ t == 1</code>，即 <code>s ^ t ^ 1 == 0</code>）时，两者之间已无任何未覆盖节点，循环立刻结束。")],
      [P("验证：如上图中查 <code>[2, 4]</code>，初值 <code>s=9, t=13</code>，依次吸收 <code>tr[12](a4)</code> 与 <code>tr[5]([a2,a3])</code> 后在 <code>(2, 3)</code> 停下，精准无重叠。")])],
    [P("结论：借满二叉树固定偏移与开区间哨兵，zkw 线段树用 <code>for (l += M - 1, r += M + 1; l ^ r ^ 1; l &gt;&gt;= 1, r &gt;&gt;= 1)</code> 把区间查询彻底压成 4 行位运算。")],
    cover="覆盖：开区间同步上跳 / s^t^1 终止证明",
))

SEC.append(WALK(
    "用法 · zkw 线段树（自底向上非递归区间最值）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1531" target="_blank" rel="noopener">洛谷 P1531 I Hate It</a> <span class="badge diff">普及+/提高</span> —— 维护长为 n ≤ 2×10<sup>5</sup> 的数组，m 次操作支持区间查最大值（<code>Q a b</code>）与单点取较大值更新（<code>U a b</code>）。'),
     C("输入：\n5 6\n1 2 3 4 5\nQ 1 5\nU 3 6\nQ 3 4\nQ 4 5\nU 2 9\nQ 1 5\n\n输出：\n5\n6\n5\n9", "样例")],
    [("① 满二叉树偏移 M 与倒序线性建树",
      [P("求出满足 <code>M &gt;= n + 2</code> 的最小 2 的幂，将初始值读入 <code>tr[M + 1 .. M + n]</code>，再从 <code>M - 1</code> 倒序到 1 一趟向上汇总。"),
       C("int M = 1;\n"
         "while (M <= n + 1) M <<= 1;\n"
         "for (int i = 1; i <= n; ++i) cin >> tr[M + i];\n"
         "for (int i = M - 1; i >= 1; --i)\n"
         "    tr[i] = max(tr[i << 1], tr[i << 1 | 1]);", "zkw 线段树线性建树")],
      [P("节点 i 的左右儿子编号 <code>2i, 2i + 1</code> 严格大于 i，倒序循环时子节点均已就绪，建树严格 O(n)。")]),
     ("② 单点上浮更新与开区间位运算查询",
      [P("单点修改定位叶子 <code>p = pos + M</code> 后沿 <code>p &gt;&gt;= 1</code> 上浮至根；区间查询以开区间 <code>(l + M - 1, r + M + 1)</code> 同步上跳合并最大值。"),
       C("void update_max(int pos, int v) {\n"
         "    int p = pos + M;\n"
         "    if (tr[p] >= v) return;\n"
         "    tr[p] = v;\n"
         "    for (p >>= 1; p; p >>= 1)\n"
         "        tr[p] = max(tr[p << 1], tr[p << 1 | 1]);\n"
         "}\n\n"
         "int query_max(int l, int r) {\n"
         "    int res = INT_MIN;\n"
         "    for (l += M - 1, r += M + 1; l ^ r ^ 1; l >>= 1, r >>= 1) {\n"
         "        if (~l & 1) res = max(res, tr[l ^ 1]);\n"
         "        if (r & 1)  res = max(res, tr[r ^ 1]);\n"
         "    }\n"
         "    return res;\n"
         "}", "zkw 线段树修改与查询")],
      [P("<code>~l &amp; 1</code> 等价于 <code>(l &amp; 1) == 0</code>（l 为左儿子），此时右兄弟 <code>l ^ 1</code> 严格落在开区间内。")]),
     ("③ 完整程序",
      [P("通过洛谷 P1531 的完整 C++17 zkw 线段树代码："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXT = 524300; // >= 2 * 262144
int tr[MAXT], M = 1;

void update_max(int pos, int v) {
    int p = pos + M;
    if (tr[p] >= v) return;
    tr[p] = v;
    for (p >>= 1; p; p >>= 1) {
        tr[p] = max(tr[p << 1], tr[p << 1 | 1]);
    }
}

int query_max(int l, int r) {
    int res = INT_MIN;
    for (l += M - 1, r += M + 1; l ^ r ^ 1; l >>= 1, r >>= 1) {
        if (~l & 1) res = max(res, tr[l ^ 1]);
        if (r & 1)  res = max(res, tr[r ^ 1]);
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    if (!(cin >> n >> m)) return 0;
    while (M <= n + 1) M <<= 1;
    fill(tr, tr + 2 * M, INT_MIN);
    for (int i = 1; i <= n; ++i) cin >> tr[M + i];
    for (int i = M - 1; i >= 1; --i) {
        tr[i] = max(tr[i << 1], tr[i << 1 | 1]);
    }

    while (m--) {
        char op;
        int a, b;
        cin >> op >> a >> b;
        if (op == 'Q') {
            if (a > b) swap(a, b);
            cout << query_max(a, b) << '\n';
        } else {
            update_max(a, b);
        }
    }
    return 0;
}''', "洛谷 P1531 zkw 线段树完整代码")],
      [P("建树 O(n)，单次改/查最多 log<sub>2</sub> M ≤ 18 次位运算循环，缓存命中极高；空间仅 2M。")])],
    [P("竞赛用法：卡常严苛的单点改+区间查（如 10<sup>6</sup> 操作或树剖内层）首选 zkw 线段树；若信息不满足交换律（如矩阵乘法、最大子段和），须拆成 <code>resL</code> 与 <code>resR</code> 分别拼接最后合并。")],
    cover="覆盖：zkw 线段树 / 洛谷 P1531",
    tags=["模型：zkw线段树", "非递归 O(log n)", "坑：M >= n+2 哨兵"],
    think=[
        ("如果用 zkw 线段树维护「区间矩阵乘法」或「区间最大子段和」（不满足交换律），能直接用一个 res 变量同时吸收 l^1 和 r^1 吗？",
         "结论：绝对不行，必须拆成左右两个累加器 resL 和 resR，循环结束后再合并 resL 与 resR。理由：s 指针从左边界往右扫，吸收的兄弟节点 s^1 是按从左到右顺序排列的，应做 resL = merge(resL, tr[s^1])；而 t 指针从右边界往左扫，吸收的兄弟节点 t^1 是按从右到左倒序出现的，必须头插到右侧结果前面，即 resR = merge(tr[t^1], resR)，循环结束后返回 merge(resL, resR)。常见错路：只维护一个 res 导致左右片段拼反顺序，维护加法/最大值凑巧没错，一换最大子段和全 WA。"),
    ],
))

# ==================================================================
# 主题三：李超线段树（平面一次函数 / 线段最值）
# ==================================================================
SEC.append(INTRO(
    "李超线段树：标记永久化维护一次函数与线段最值",
    what=[P("在整数横坐标值域 <code>[1, V]</code> 上建线段树，每个节点 <code>[l, r]</code> 仅存一条<b>区间优势线段</b> <code>tr[u]</code>（在区间中点 <code>mid</code> 处最优的线段，标记永久化绝不下传合并），用于在线维护若干一次函数或线段的纵坐标最值。")],
    can=[L([
        "在线插入全局直线 <code>y = kx + b</code>（O(log V)）或有限线段（O(log² V)）；",
        "O(log V) 查询任意整数横坐标 x 处的最大/最小纵坐标及对应编号；",
        "完全不要求斜率单调或询问横坐标单调，是斜率优化 DP 的免脑力替代方案。",
    ])],
    frame=[
        T(["操作类型", "插入复杂度", "单点查询复杂度", "典型应用"], [
            ["全局直线插入（无区间限制）", "O(log V)", "O(log V)", "斜率优化 DP、P4254 Blue Mary 开公司"],
            ["有限线段插入（定义域 [ql, qr]）", "O(log^2 V)", "O(log V)", "P4097 李超线段树模板、树链剖分维护一次函数"],
        ]),
        C("struct Seg { double k, b; } seg[MAXN];\n"
          "double eval(int id, int x) { return seg[id].k * x + seg[id].b; }\n"
          "// 查询沿根到叶 x 的路径，对沿途所有 tr[u] 取最优值", "李超线段树基本表示"),
    ],
    cover="覆盖：优势线段语义 / 复杂度表 / 适用场景",
    think=[
        ("斜率优化 DP 中，李超线段树相比单调队列或平衡树维护凸包有什么优势和局限？",
         "结论：优势是完全不要求插入直线的斜率单调、也不要求询问横坐标单调，代码短且极难写挂；局限是横坐标需要是整数（或离散化后的有限集合）且带一个 log V 因子。理由：单调队列要求斜率和询问双单调才能 O(n)，CDQ/平衡树维护动态凸包细节极多；李超线段树只要对询问横坐标离散化（或值域 <= 10^6），十几行就能无脑过题。常见错路：询问横坐标是 10^9 级且没做离散化也不动态开点，直接开 4e9 数组 MLE。"),
    ],
))

SEC.append(DERIVE(
    "李超线段树为何只需单侧下放：中点胜负分流与复杂度",
    [P("问题：两条一次函数线段可能在区间中途相交反超，普通线段树无法合并区间最优线段；李超线段树如何用单侧递归在 O(log V) / O(log² V) 内不漏掉任何反超区间？")],
    [("第一步：两直线至多一交点 → 中点定胜负、败者单侧下放",
      [P("新线段 <code>f</code> 完全覆盖节点 <code>[l, r]</code> 时，先比较 <code>f(mid)</code> 与原优势线段 <code>g(mid)</code>，胜者留在 <code>tr[u]</code>，败者继续下放。由于两直线至多有一个交点，在 <code>mid</code> 处落败的线段<b>最多只能在左端点 l 或右端点 r 的其中一侧反超胜者</b>——哪侧反超就只往哪半区间递归，两端都不优则立即剪枝。"),
       DIAG("rangebars", cap="李超线段树在区间 [1, 8] 插入新线段 f 与原优势线段 g 的中点分流示意", n=8, items=[
           ("根 [1,8] mid=4", 1, 8, "g(4) >= f(4): g 留在根，比较两端"),
           ("左半 [1,4]", 1, 4, "f(1) > g(1): f 仅向左子树下放"),
           ("右半 [5,8]", 5, 8, "f(8) <= g(8): 右侧不可能反超，剪枝"),
       ], hi_label="分流决策", note="交点落在 (1, 4) 内，败者 f 只往左侧递归一层，绝不同时递归左右两棵子树。")],
      [P("验证：全局直线插入只走根到叶的一条单链，严格 O(log V)；叶节点 <code>l == r</code> 处直接终止，垂直线段 <code>x0 == x1</code> 令 <code>k = 0, b = max(y0, y1)</code> 插单点区间即可。")]),
     ("第二步：有限线段拆段与单点沿链查询",
      [P("定义域为 <code>[ql, qr]</code> 的有限线段先按常规线段树拆成 O(log V) 个完全覆盖节点，每个节点再执行单侧下放，总耗时 O(log² V)。查询横坐标 <code>x</code> 时，覆盖 <code>x</code> 的最优线段必留在根到叶 <code>x</code> 路径上某个节点的 <code>tr[u]</code> 中，沿链取最大值即得答案（O(log V)）。")],
      [P("验证：凡被丢弃的线段在其整个覆盖子区间两端都不优于已保留线段，由线性性知区间内任意点都不可能反超，查询严格无漏。")])],
    [P("结论：依托「两直线至多一交点」的几何性质，李超线段树通过「中点比胜负 + 败者单侧下放」实现在线维护一次函数最值。")],
    cover="覆盖：中点分流证明 / 拆段 O(log^2 V) / 单点沿链查询",
    think=[
        ("在李超线段树中，为什么败者线段在 mid 处已经输了，就不可能同时在左端点 l 和右端点 r 都反超胜者？",
         "结论：由一次函数的线性性（凹凸性），差函数 h(x) = f(x) - g(x) 仍是单调一次函数，在区间 [l, r] 上至多变号一次。理由：若 h(l) > 0 且 h(r) > 0，则对任意中点 mid 必有 h(mid) = (h(l) + h(r)) / 2 > 0，与「在 mid 处 f 败于 g（h(mid) <= 0）」矛盾！因此 h(l) > 0 和 h(r) > 0 至多成立一个，保证了每次下放严格只走单侧。常见错路：误以为需要两条分支都递归，写成了 O(n) 暴力。"),
    ],
))

SEC.append(WALK(
    "用法 · 李超线段树（强制在线平面线段最高交点）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4097" target="_blank" rel="noopener">洛谷 P4097 【模板】李超线段树 / [HEOI2013] Segment</a> <span class="badge diff">省选/NOI-</span> —— n ≤ 10<sup>5</sup> 次强制在线操作（x 模 39989，y 模 10<sup>9</sup>），支持插入编号递增的平面线段与查询直线 x = k 上最高交点对应线段编号（纵坐标相等取编号最小）。'),
     C("输入：\n6\n1 8 5 10 8\n1 6 7 2 6\n0 2\n0 9\n1 4 7 6 7\n0 5\n\n输出：\n2\n0\n3", "样例")],
    [("① 垂直线段特判与带 EPS 的全序比较 better",
      [P("浮点差值在 <code>EPS = 1e-9</code> 以内视作相等，相等时编号小者胜；垂直线段 <code>x0 == x1</code> 设为 <code>k = 0, b = max(y0, y1)</code> 插单点区间。"),
       C("const double EPS = 1e-9;\n"
         "struct Seg { double k, b; } seg[MAXN];\n\n"
         "double eval(int id, int x) { return seg[id].k * x + seg[id].b; }\n\n"
         "bool better(int a, int b, int x) {\n"
         "    if (!b) return a != 0;\n"
         "    if (!a) return false;\n"
         "    double ya = eval(a, x), yb = eval(b, x);\n"
         "    if (ya - yb > EPS) return true;\n"
         "    if (yb - ya > EPS) return false;\n"
         "    return a < b;\n"
         "}", "线段求值与高精度全序比较")],
      [P("两条直线在整数点理论相等时，<code>double</code> 除法可能引入 10<sup>-12</sup> 舍入误差，引入 <code>EPS</code> 才能正确按最小编号打破平局。")]),
     ("② 中点分流单侧下放与区间拆段插入",
      [P("外层 <code>insert_seg</code> 将 <code>[ql, qr]</code> 拆到完全覆盖节点，内层 <code>insert_dom</code> 用统一比较器 <code>better</code> 在中点定胜负、败者单侧下放。"),
       C("void insert_dom(int u, int l, int r, int id) {\n"
         "    if (!tr[u]) { tr[u] = id; return; }\n"
         "    int mid = (l + r) >> 1;\n"
         "    if (better(id, tr[u], mid)) swap(tr[u], id);\n"
         "    if (l == r) return;\n"
         "    if (better(id, tr[u], l))      insert_dom(u << 1, l, mid, id);\n"
         "    else if (better(id, tr[u], r)) insert_dom(u << 1 | 1, mid + 1, r, id);\n"
         "}", "中点分流单侧下放")],
      [P("败者绝不可能在 <code>l</code> 与 <code>r</code> 两端同时优于胜者，用 <code>else if</code> 严谨且避免冗余分支。")]),
     ("③ 完整程序",
      [P("包含强制在线解码、垂直线段特判并通过洛谷 P4097 的完整 C++17 代码："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MODX = 39989;
const int MODY = 1000000000;
const int MAXN = 100005;
const double EPS = 1e-9;

struct Seg { double k, b; } seg[MAXN];
int tr[MODX * 4 + 10], seg_cnt = 0;

double eval(int id, int x) {
    return seg[id].k * x + seg[id].b;
}

bool better(int a, int b, int x) {
    if (!b) return a != 0;
    if (!a) return false;
    double ya = eval(a, x), yb = eval(b, x);
    if (ya - yb > EPS) return true;
    if (yb - ya > EPS) return false;
    return a < b;
}

void insert_dom(int u, int l, int r, int id) {
    if (!tr[u]) { tr[u] = id; return; }
    int mid = (l + r) >> 1;
    if (better(id, tr[u], mid)) swap(tr[u], id);
    if (l == r) return;
    if (better(id, tr[u], l))      insert_dom(u << 1, l, mid, id);
    else if (better(id, tr[u], r)) insert_dom(u << 1 | 1, mid + 1, r, id);
}

void insert_seg(int u, int l, int r, int ql, int qr, int id) {
    if (ql <= l && r <= qr) {
        insert_dom(u, l, r, id);
        return;
    }
    int mid = (l + r) >> 1;
    if (ql <= mid) insert_seg(u << 1, l, mid, ql, qr, id);
    if (qr > mid)  insert_seg(u << 1 | 1, mid + 1, r, ql, qr, id);
}

int query(int u, int l, int r, int x) {
    int res = tr[u];
    if (l == r) return res;
    int mid = (l + r) >> 1;
    int sub = (x <= mid) ? query(u << 1, l, mid, x)
                         : query(u << 1 | 1, mid + 1, r, x);
    return better(sub, res, x) ? sub : res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    int lastans = 0;
    while (n--) {
        int op;
        cin >> op;
        if (op == 0) {
            int k;
            cin >> k;
            k = (k + lastans - 1) % MODX + 1;
            lastans = query(1, 1, MODX, k);
            cout << lastans << '\n';
        } else {
            int x0, y0, x1, y1;
            cin >> x0 >> y0 >> x1 >> y1;
            x0 = (x0 + lastans - 1) % MODX + 1;
            x1 = (x1 + lastans - 1) % MODX + 1;
            y0 = (y0 + lastans - 1) % MODY + 1;
            y1 = (y1 + lastans - 1) % MODY + 1;
            if (x0 > x1) {
                swap(x0, x1);
                swap(y0, y1);
            }
            ++seg_cnt;
            if (x0 == x1) {
                seg[seg_cnt] = {0.0, (double)max(y0, y1)};
            } else {
                double k = (double)(y1 - y0) / (double)(x1 - x0);
                double b = (double)y0 - k * x0;
                seg[seg_cnt] = {k, b};
            }
            insert_seg(1, 1, MODX, x0, x1, seg_cnt);
        }
    }
    return 0;
}''', "洛谷 P4097 李超线段树完整代码")],
      [P("单次插入线段 O(log² V)，单次询问 O(log V)，其中 V = 39989，log<sub>2</sub> V ≈ 16，常数极轻。")])],
    [P("竞赛用法：李超线段树结合动态开点与线段树合并，还可直接解决「树上斜率优化 DP」问题。")],
    cover="覆盖：李超线段树 / 洛谷 P4097",
    tags=["模型：李超线段树", "插 O(log^2 V) / 查 O(log V)", "坑：垂直线段与 eps"],
    think=[
        ("在 P4097 中，如果两条线段在某个端点处纵坐标相等，但没有用 better(id, tr[u], l) 而是只用 eval(id, l) > eval(tr[u], l) + EPS 决定是否下放，会出什么错？",
         "结论：可能会漏掉编号更小的平局优胜线段，导致 WA。理由：假设原线段 tr[u] 编号为 5，新线段 id 编号为 2，两者在 mid 处相等（编号 2 留在根，编号 5 下放），或者在 mid 处 5 略胜 2 但在左端点 l 处两者恰好纵坐标相等——此时在左端点 l 上编号 2 是优于编号 5 的！若只判断严格大于而不调用统一全序比较 better，就会把编号 2 丢弃，查询 x = l 时误输出编号 5。常见错路：只在 mid 处判编号小优先，两端点下放忘了用同一个 better 函数。"),
    ],
))

# 对比图
SEC.append(DIAG("compare", cap="普通懒标记线段树 vs 扫描线无 pushdown 线段树",
                left=("普通懒标记线段树", [
                    "区间修改后必须维护 tag 并向下 pushdown",
                    "无法直接从单层标记反推出「非零元素个数/长度」",
                    "支持任意独立子区间查询与覆盖修改",
                ]),
                right=("扫描线永久计数线段树", [
                    "成对 +1 / -1 落在相同区间，cnt 永不为负，无需 pushdown",
                    "cnt > 0 直接整段计长，cnt == 0 取左右儿子之和",
                    "空间需按 2n 个离散点开 8N，且只适合全局汇总或永久标记查询",
                ])))

# 易错与动手复现
SEC.append(WARN("这三种进阶线段树最容易犯的 4 个错", [
    "<b>错 1（扫描线数组只开 4N）：</b>n 个矩形有 2n 个纵坐标，线段树最大叶子数为 2n - 1，数组大小必须开到 <code>8 * MAXN</code>（4 &times; 2n），且 <code>pushup</code> 在 <code>l == r</code> 时不可访问 <code>u &lt;&lt; 1</code>。",
    "<b>错 2（扫描线左右端点错位 1）：</b>离散化数组 <code>ys[0..m-1]</code> 时，区间 <code>[y1, y2]</code> 映射为基本段 <code>[lower_bound(y1) + 1, lower_bound(y2)]</code>，切勿把右端点也加 1 导致多算一段。",
    "<b>错 3（zkw 线段树 M &lt; n + 2）：</b>写成 <code>while (M &lt; n) M &lt;&lt;= 1;</code> 会让查 <code>[1, n]</code> 时右哨兵越层死循环；必须用 <code>while (M &lt;= n + 1) M &lt;&lt;= 1;</code>。",
    "<b>错 4（李超线段树漏特判垂直线段或未交换 x0 &gt; x1）：</b>当 <code>x0 == x1</code> 时直接算斜率会除以 0 产生 <code>NaN/inf</code>；当 <code>x0 &gt; x1</code> 时不先交换会导致 <code>[ql, qr]</code> 为空区间漏插线段。",
]))

SEC.append(REPRO(
    "关闭本页，独立编写扫描线矩形面积并和李超线段树，分别与 O(n&sup2;) 暴力网格染色 / 暴力枚举线段对拍 500 组（含重合边、垂直线段、同纵坐标平局编号）。",
    "用 zkw 线段树与普通递归线段树在 n = 2 &times; 10<sup>5</sup>, q = 5 &times; 10<sup>5</sup> 随机最值测试中对比运行耗时。",
))

# 数学补给
M = MATH("复杂度上界与李超线段树正确性证明", [
    P("<b>扫描线离散化段数界：</b>n 个矩形最多产生 2n 个不同纵坐标，将其升序排成 Y<sub>0</sub> &lt; Y<sub>1</sub> &lt; ... &lt; Y<sub>m-1</sub> 后，恰好切出 m - 1 &lt;= 2n - 1 条基本段。每条竖边触发 1 次线段树区间加减，访问至多 4 log<sub>2</sub>(2n) 个节点，故总时间严格 O(n log n)。"),
    P("<b>李超线段树插入复杂度证明：</b>对于定义域为 [ql, qr] 的线段，第一阶段 <code>insert_seg</code> 在值域 [1, V] 上将其分解为至多 2 log<sub>2</sub> V 个互不相交的树节点区间；"
      "第二阶段 <code>insert_dom</code> 对每个节点至多向下递归一条单链（长度不超过该节点高度 &lt;= log<sub>2</sub> V），故单次有限线段插入最坏复杂度为 O(log&sup2; V)；若每次插入的是覆盖全区间 [1, V] 的直线，第一阶段只命中根节点 1 次，复杂度立即降为 O(log V)。"),
])

# 自测清单
CHECK = [
    "能讲清扫描线中「点坐标」与「基本段」的下标对应关系，以及为何成对 +1/-1 可免去 pushdown。",
    "能不看代码写出 zkw 线段树的建树、单点改和开区间位运算查询，并说明 M >= n + 2 的理由。",
    "能证明李超线段树败者线段至多只在一侧端点反超胜者，并写出含垂直线段特判和 EPS 的完整插入与查询。",
    "能区分矩形面积并与矩形周长并在同 x 事件排序上的本质差异。",
]

# 挑战题 1：P1856 [IOI 1998 / USACO5.5] 矩形周长 Picture
CH1 = CH(
    "[IOI 1998 / USACO5.5] 矩形周长 Picture", "P1856", "提高+/省选-", "https://www.luogu.com.cn/problem/P1856",
    [P("平面上有 N（1 &lt;= N &lt; 5000）个边平行于坐标轴的矩形，坐标范围 [-10<sup>4</sup>, 10<sup>4</sup>]，求这些矩形并集图形的<b>总周长</b>（外轮廓与内部空洞边界均计入）。")],
    sample="输入：\n7\n-15 0 5 10\n-5 8 20 25\n15 -4 24 14\n0 -6 16 4\n2 15 10 22\n30 10 36 20\n34 0 40 16\n\n输出：\n228",
    hint=[
        "周长 = 所有竖向边界总长 + 所有横向边界总长。沿 x 轴做一次扫描线：每处理一条竖边，len[1] 的变化量 |len[1] - prev_len| 就是该处新增或减少的竖向边界长度！",
        "横向边界怎么算？若当前扫描线截出 seg[1] 条互不相连的被覆盖连续纵段，每条纵段的上下两端各有一条横边随扫描线向右延伸，所以跨度 dx 贡献 2 * seg[1] * dx！",
    ],
    idea=[
        "在线段树每个节点除 cnt、len 外，额外维护 3 个值：seg[u]（当前区间被覆盖的连续段数）、lc[u]（左端点是否被覆盖）、rc[u]（右端点是否被覆盖）。",
        "当 cnt[u] > 0 时，整段连成 1 条，seg[u] = 1, lc[u] = rc[u] = 1；当 cnt[u] == 0 且非叶时，若左儿子右端点和右儿子左端点同时被覆盖（rc[ls] && lc[rs]），说明中间接上了，seg[u] = seg[ls] + seg[rs] - 1。",
        "极其关键的排序规则：当两条事件横坐标 x 相同时，必须让入边（delta = +1）排在出边（delta = -1）之前！否则两个紧贴矩形在共用竖边处会先减成 0 再加回，凭空多算 2 倍共用边长。",
        "遍历排序后的事件：先按与上一事件的横坐标差累加横向边 2 * seg[1] * dx，再更新当前事件，最后累加竖向边 |len[1] - prev_len|。时间 O(N log N)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 5005;
const int MAXT = 40005;

struct Event {
    int x, y1, y2, delta;
    bool operator<(const Event &o) const {
        if (x != o.x) return x < o.x;
        return delta > o.delta; // 同 x 时入边(+1)必须在出边(-1)之前
    }
};

int ys[MAXN * 2];
int cnt[MAXT], len[MAXT], seg[MAXT], lc[MAXT], rc[MAXT];

void pushup(int u, int l, int r) {
    if (cnt[u] > 0) {
        len[u] = ys[r] - ys[l - 1];
        seg[u] = 1;
        lc[u] = rc[u] = 1;
    } else if (l == r) {
        len[u] = seg[u] = lc[u] = rc[u] = 0;
    } else {
        int ls = u << 1, rs = u << 1 | 1;
        len[u] = len[ls] + len[rs];
        lc[u] = lc[ls];
        rc[u] = rc[rs];
        seg[u] = seg[ls] + seg[rs] - (rc[ls] && lc[rs]);
    }
}

void update(int u, int l, int r, int ql, int qr, int d) {
    if (ql <= l && r <= qr) {
        cnt[u] += d;
        pushup(u, l, r);
        return;
    }
    int mid = (l + r) >> 1;
    if (ql <= mid) update(u << 1, l, mid, ql, qr, d);
    if (qr > mid)  update(u << 1 | 1, mid + 1, r, ql, qr, d);
    pushup(u, l, r);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<Event> ev;
    ev.reserve(2 * n);
    int yc = 0;
    for (int i = 0; i < n; ++i) {
        int x1, y1, x2, y2;
        cin >> x1 >> y1 >> x2 >> y2;
        ys[yc++] = y1;
        ys[yc++] = y2;
        ev.push_back({x1, y1, y2, 1});
        ev.push_back({x2, y1, y2, -1});
    }
    sort(ys, ys + yc);
    int m = (int)(unique(ys, ys + yc) - ys);
    sort(ev.begin(), ev.end());

    long long ans = 0;
    int prev_len = 0;
    for (int i = 0; i < (int)ev.size(); ++i) {
        if (i > 0) {
            ans += 2LL * seg[1] * (ev[i].x - ev[i - 1].x);
        }
        int ql = (int)(lower_bound(ys, ys + m, ev[i].y1) - ys) + 1;
        int qr = (int)(lower_bound(ys, ys + m, ev[i].y2) - ys);
        if (ql <= qr) update(1, 1, m - 1, ql, qr, ev[i].delta);
        ans += abs(len[1] - prev_len);
        prev_len = len[1];
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("return delta > o.delta;", "同 x 坐标先做入边 +1 再做出边 -1，消除相邻矩形共享边处的伪抖动。"),
        ("seg[u] = seg[ls] + seg[rs] - (rc[ls] && lc[rs]);", "左右半区在接缝处都覆盖时，两段合成一段，连续段数减 1。"),
        ("ans += 2LL * seg[1] * (ev[i].x - ev[i - 1].x);", "每段连续覆盖的纵区间上下各拖出 1 条水平边界，共 2 * seg[1] 条。"),
    ],
    pitfalls=[
        "同 x 排序漏写 delta > o.delta，当两个矩形无缝拼接时共用竖边会被误计两次。",
        "循环写成 i + 1 < ev.size() 漏掉最后一条出边，导致最右侧矩形的右边界长度没算进答案！",
    ],
)

# 挑战题 2：P4254 [JSOI2008] Blue Mary 开公司
CH2 = CH(
    "[JSOI2008] Blue Mary 开公司", "P4254", "省选/NOI-", "https://www.luogu.com.cn/problem/P4254",
    [P("共 N（N &lt;= 10<sup>5</sup>）次操作：<code>Project S P</code> 加入一个从第 1 天开始收益为 S（|S| &lt;= 10<sup>5</sup>）、每天增加 P（0 &lt; P &lt; 100）的方案（即第 x 天收益为 y = P(x - 1) + S）；"
       "<code>Query T</code> 查询第 T 天（1 &lt;= T &lt;= 5 &times; 10<sup>4</sup>）所有方案的最大收益，输出该收益除以 100 向下取整的整数（无方案或最大收益为负时输出 0）。")],
    sample="输入：\n10\nProject 5.10200 0.65000\nProject 2.76200 1.43000\nQuery 4\nQuery 2\nProject 3.80200 0.11700\nQuery 2\nQuery 3\nQuery 1\nProject 4.20200 1.44000\nQuery 5\n\n输出：\n0\n0\n0\n0\n0\n0",
    hint=[
        "每个方案都是一条覆盖整个定义域 [1, 50000] 的全局直线 y = P * x + (S - P)！",
        "无需拆分线段，直接调用李超线段树的单侧下放 insert_dom 即可在 O(log V) 内完成插入，代码比模板题还要短一半！",
    ],
    idea=[
        "定义域 V = 50000，把方案 (S, P) 转为一次函数 k = P, b = S - P（注意第 1 天 x = 1 时 k*1 + b = S）。",
        "预先放一条 0 号保底直线 y = 0（k = 0, b = 0），既自动处理了「当前没有方案」输出 0，也处理了最大收益为负时取 0。",
        "每次 Project 直接从根节点调用 insert_line(1, 1, 50000, id)，中点比大小、败者单侧下放，单次 O(log V)；每次 Query 沿根到叶 T 取最大值，输出 (long long)(ans / 100.0)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXV = 50000;
const int MAXN = 100005;

struct Line { double k, b; } ln[MAXN];
int tr[MAXV * 4 + 10], cnt = 0;

double eval(int id, int x) {
    return ln[id].k * x + ln[id].b;
}

void insert_line(int u, int l, int r, int id) {
    int mid = (l + r) >> 1;
    if (eval(id, mid) > eval(tr[u], mid)) swap(tr[u], id);
    if (l == r) return;
    if (eval(id, l) > eval(tr[u], l))      insert_line(u << 1, l, mid, id);
    else if (eval(id, r) > eval(tr[u], r)) insert_line(u << 1 | 1, mid + 1, r, id);
}

double query(int u, int l, int r, int x) {
    double res = eval(tr[u], x);
    if (l == r) return res;
    int mid = (l + r) >> 1;
    if (x <= mid) return max(res, query(u << 1, l, mid, x));
    return max(res, query(u << 1 | 1, mid + 1, r, x));
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    ln[0] = {0.0, 0.0}; // 0 号保底直线 y = 0
    int n;
    if (!(cin >> n)) return 0;
    while (n--) {
        string op;
        cin >> op;
        if (op[0] == 'P') {
            double s, p;
            cin >> s >> p;
            ln[++cnt] = {p, s - p};
            insert_line(1, 1, MAXV, cnt);
        } else {
            int t;
            cin >> t;
            double ans = query(1, 1, MAXV, t);
            cout << (long long)(ans / 100.0) << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("ln[++cnt] = {p, s - p};", "题目定义第 1 天收益为 S，即 x = 1 时 y = S，所以截距是 S - P 而不是 S！"),
        ("ln[0] = {0.0, 0.0};", "所有未写入节点默认存 0 号直线 y = 0，天然覆盖无方案与负收益归零的边界。"),
    ],
    pitfalls=[
        "误把直线写成 y = P * x + S，导致每一天的收益都整体多算了一个 P。",
        "没有预置 y = 0 保底直线，在无任何 Project 前收到 Query 或所有直线在 T 处为负时输出负数或垃圾值。",
    ],
)

LESSONS = [LESSON(
    101, "zkw 线段树、李超线段树与扫描线",
    "攻克线段树三大高频进阶变体：无 pushdown 扫描线求矩形面积与周长并、位运算非递归 zkw 线段树，以及标记永久化维护一次函数最值的李超线段树。",
    80, ["zkw线段树", "李超线段树", "扫描线"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 扫描线 / 李超线段树", "张昆玮《统计的力量——线段树全接触》"],
)]
