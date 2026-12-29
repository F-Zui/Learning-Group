# -*- coding: utf-8 -*-
"""第 132 节 · 动态 DP（DDP）：广义矩阵乘法与树链剖分"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "传统动态规划在输入固定时一次性算完答案，一旦题目允许<b>动态单点修改点权并多次询问全局或区间 DP 最值</b>，"
    "每次重跑一遍 O(n) 的 DP 必然超时。"
    "<b>动态 DP（Dynamic DP, DDP）</b>的核心武器是把线性或树形 DP 的转移改写为满足结合律的<b>广义矩阵乘法</b>："
    "在序列上，线段树直接维护区间的矩阵连乘积；在树上，借助<b>轻重链剖分</b>把轻儿子的贡献压进节点自身的转移矩阵，"
    "再用线段树维护每条重链上的矩阵乘积，把单次修改压到 O(log² n)（乃至全局平衡二叉树的 O(log n)）。"
))
SEC.append(Q("动态 DP 的本质只有一句话：把每一步 DP 转移封装成满足结合律的广义矩阵，修改一个点就只重算从它到根路径上的矩阵乘积。"))

# ================================================================ 主题 1：序列动态 DP 与 (max, +) 广义矩阵乘法
SEC.append(INTRO(
    "(max, +) 广义矩阵乘法与序列动态 DP：用线段树维护转移矩阵",
    what=[P(
        "把普通矩阵乘法中的「乘」换成「加（+）」、把「加」换成「取最大值（max）」，即定义"
        " <code>(A ⊗ B)[i][j] = max_k (A[i][k] + B[k][j])</code>，称为 <b>(max, +) 广义矩阵乘法</b>。"
        "由于普通加法对 max 满足分配律 <code>a + max(b, c) = max(a + b, a + c)</code>，"
        "这种广义矩阵乘法严格满足<b>结合律</b> (A ⊗ B) ⊗ C = A ⊗ (B ⊗ C)，因此可以直接放进线段树进行单点修改和区间连乘查询！"
    )],
    can=[L([
        "统一处理「单点修改 + 区间查询」的线性 DP（最大子段和、带跳步约束最大权、最小代价路径等），单次修改/查询 <b>O(k³ log n)</b>（k 为状态维数，常为 2 或 3）；",
        "无需为每种线段树区间合并绞尽脑汁设计 6~8 个维护量，只要写出朴素一步线性 DP 转移矩阵即可直接套板；",
        "注意边界：广义矩阵的「零元」是 -∞（max 的单位元），「单位元」是 0（+ 的单位元），故单位矩阵 I 主对角线为 0、其余全为 -∞。"
    ])],
    frame=[
        C(r'''// 3x3 (max, +) 广义矩阵乘法与最大子段和单点矩阵 A(v)
const int NEG = -0x3f3f3f3f;
struct Mat {
    int a[3][3];
    Mat() { for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) a[i][j] = NEG; }
};
Mat operator*(const Mat &x, const Mat &y) {
    Mat r;
    for (int i = 0; i < 3; ++i)
        for (int k = 0; k < 3; ++k) if (x.a[i][k] > NEG)
            for (int j = 0; j < 3; ++j) if (y.a[k][j] > NEG)
                r.a[i][j] = max(r.a[i][j], x.a[i][k] + y.a[k][j]);
    return r;
}
// 行向量 [cur, ans, 0] 右乘 A(v) -> [max(cur+v, v), max(ans, cur+v, v), 0]
Mat makeMat(int v) {
    Mat m;
    m.a[0][0] = v; m.a[0][1] = v;
    m.a[1][1] = 0;
    m.a[2][0] = v; m.a[2][1] = v; m.a[2][2] = 0;
    return m;
}''', "基本框架"),
        DIAG("matrix",
             cap="最大子段和 (max, +) 转移矩阵 A(v)（行向量 [cur, ans, 0] 右乘 A(v)）",
             head_row=["cur'", "ans'", "0'"],
             head_col=["cur", "ans", "0"],
             rows=[["v", "v", "-∞"], ["-∞", "0", "-∞"], ["v", "v", "0"]],
             hl=[(0, 0), (1, 1), (2, 0), (2, 1)],
             note="区间 [l, r] 从左到右乘得 P = A(a[l]) ⊗ … ⊗ A(a[r])，初态 [-∞, -∞, 0] ⊗ P 恰好等于 P 的第 2 行，答案直接取 P[2][1]"),
    ],
    cover="覆盖：(max, +) 广义矩阵乘法 / 单位元 / 3x3 最大子段和矩阵",
    think=[
        ("如果把 (max, +) 广义矩阵的单位矩阵错写成普通矩阵的对角线 1、其余 0，会导致什么后果？",
         "结论：所有查询结果都会完全错误。理由：在 (max, +) 半环中，加法零元是 -∞（满足 max(x, -∞) = x），乘法单位元是 0（满足 x + 0 = x）；若把非对角线写成 0，max 时会把原本不存在的转移路径按加 0 混进来，把对角线写成 1 则每次乘单位矩阵都会让答案凭空加 1。常见错路：直接复制普通矩阵快速幂的构造函数而忘记把 0/1 替换成 -∞/0。"),
        ("为什么在序列动态 DP 中优先用「行向量右乘 A(a[i])」而不是「列向量左乘」？",
         "结论：行向量右乘使区间连乘顺序与线段树左右儿子自然一致（seg[rt] = seg[ls] * seg[rs]），不容易写反乘法顺序。理由：矩阵乘法不满足交换律，按时间从 l 到 r 依次作用时，行向量右乘写作 V · A[l] · A[l+1] · … · A[r]，正好是左子树乘右子树；若用列向量左乘则必须反过来写 seg[rs] * seg[ls]。常见错路：列向量左乘却在 pushup 里顺手写成 seg[ls] * seg[rs] 导致 WA。"),
    ],
))

SEC.append(DERIVE(
    "序列动态 DP 的结合律验证与最大子段和矩阵推导",
    [P("问题：朴素求最大非空子段和的 DP 是 cur[i] = max(cur[i-1] + a[i], a[i])、ans[i] = max(ans[i-1], cur[i])，单点修改 a[p] 后如何不重算全序列、只在 O(log n) 内回答任意区间 [l, r]？")],
    [("① 补入常数维 0 消除「独立新开一段」的常数项",
      [P("把方程展开为仅依赖上一状态的式子：cur' = max(cur + v, v + 0)，ans' = max(cur + v, ans + 0, v + 0)。注意到单开的 v 等价于 v + 0，只要在状态行向量末尾补一维恒为 0 的常数位，写成 V = [cur, ans, 0]，则三项全是「旧状态分量 + 常数」取 max，完美落入 3 × 3 的 (max, +) 矩阵 A(v) 中。")],
      [P("验证：取初态 V₀ = [-∞, -∞, 0] 依次右乘 A(-3) 与 A(5)：V₁ = [-3, -3, 0]；V₂ = [max(-3+5, 5), max(-3+5, -3+0, 5), 0] = [5, 5, 0]，负数单元素也能正确保底非空。")]),
     ("② 利用结合律把区间询问规约为线段树区间矩阵积",
      [P("由于 (max, +) 满足结合律，对任意区间 [l, r]，V₀ ⊗ A(a[l]) ⊗ … ⊗ A(a[r]) = V₀ ⊗ P，其中 P = A(a[l]) ⊗ … ⊗ A(a[r]) 可由线段树在 O(log n) 内合并得到。又因 V₀ = [-∞, -∞, 0] 只有第 2 分量是 0，V₀ ⊗ P 的第 1 分量严格等于 <b>P[2][1]</b>，连最后一次向量乘法都省了！")],
      [P("验证：手算序列 [-3, 5, -2, 4]：V₂ = [5, 5, 0] → 乘 A(-2) 得 [3, 5, 0] → 乘 A(4) 得 [7, 7, 0]，P[2][1] = 7 恰好是子段 [5, -2, 4] 的和。")])],
    [P("结论：补常数维 0 将带独立项的 (max, +) DP 写成矩阵乘法后，线段树只需维护单点矩阵与区间乘积，即可在 <b>O(m log n)</b> 时间内支持单点修改与任意区间 DP 最值查询。")],
    cover="覆盖：补常数维 0 化矩阵 / 线段树区间连乘推导",
))

SEC.append(WALK(
    "序列动态 DP 落地：单点修改区间最大子段和",
    [P('例题 · 小白逛公园 · <a href="https://www.luogu.com.cn/problem/P4513" target="_blank" rel="noopener">洛谷 P4513</a> <span class="badge diff">提高+/省选-</span> —— 给定长度 n ≤ 5 × 10⁵ 的整数序列（|aᵢ| ≤ 1000）与 m ≤ 10⁵ 次操作：操作 1 查询区间 [x, y]（注意 x 可能大于 y）的最大非空子段和，操作 2 将 a[p] 改为 s。')],
    [("① 线段树单点修改与区间矩阵乘积查询",
      [C(r'''void update(int rt, int l, int r, int pos, int val) {
    if (l == r) { seg[rt] = makeMat(val); return; }
    int mid = (l + r) >> 1;
    if (pos <= mid) update(rt << 1, l, mid, pos, val);
    else update(rt << 1 | 1, mid + 1, r, pos, val);
    seg[rt] = seg[rt << 1] * seg[rt << 1 | 1];
}
Mat query(int rt, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return seg[rt];
    int mid = (l + r) >> 1;
    if (qr <= mid) return query(rt << 1, l, mid, ql, qr);
    if (ql > mid) return query(rt << 1 | 1, mid + 1, r, ql, qr);
    return query(rt << 1, l, mid, ql, qr) * query(rt << 1 | 1, mid + 1, r, ql, qr);
}''', "线段树维护广义矩阵积")],
      [P("查询时遇到完全落在左半或右半直接返回，跨中点时严格保持「左乘右」，避免了构造单位矩阵做无意义的乘法，同时确保矩阵乘积顺序与原序列从左到右一致。")]),
     ("② 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int NEG = -0x3f3f3f3f;

struct Mat {
    int a[3][3];
    Mat() {
        for (int i = 0; i < 3; ++i)
            for (int j = 0; j < 3; ++j) a[i][j] = NEG;
    }
};

inline Mat operator*(const Mat &x, const Mat &y) {
    Mat r;
    for (int i = 0; i < 3; ++i) {
        for (int k = 0; k < 3; ++k) {
            if (x.a[i][k] == NEG) continue;
            for (int j = 0; j < 3; ++j) {
                if (y.a[k][j] == NEG) continue;
                int val = x.a[i][k] + y.a[k][j];
                if (val > r.a[i][j]) r.a[i][j] = val;
            }
        }
    }
    return r;
}

inline Mat makeMat(int v) {
    Mat m;
    m.a[0][0] = v; m.a[0][1] = v;
    m.a[1][1] = 0;
    m.a[2][0] = v; m.a[2][1] = v; m.a[2][2] = 0;
    return m;
}

int n, m;
vector<int> arr;
vector<Mat> seg;

void build(int rt, int l, int r) {
    if (l == r) { seg[rt] = makeMat(arr[l]); return; }
    int mid = (l + r) >> 1;
    build(rt << 1, l, mid);
    build(rt << 1 | 1, mid + 1, r);
    seg[rt] = seg[rt << 1] * seg[rt << 1 | 1];
}

void update(int rt, int l, int r, int pos, int val) {
    if (l == r) { seg[rt] = makeMat(val); return; }
    int mid = (l + r) >> 1;
    if (pos <= mid) update(rt << 1, l, mid, pos, val);
    else update(rt << 1 | 1, mid + 1, r, pos, val);
    seg[rt] = seg[rt << 1] * seg[rt << 1 | 1];
}

Mat query(int rt, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return seg[rt];
    int mid = (l + r) >> 1;
    if (qr <= mid) return query(rt << 1, l, mid, ql, qr);
    if (ql > mid) return query(rt << 1 | 1, mid + 1, r, ql, qr);
    return query(rt << 1, l, mid, ql, qr) * query(rt << 1 | 1, mid + 1, r, ql, qr);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    arr.resize(n + 1);
    for (int i = 1; i <= n; ++i) cin >> arr[i];
    seg.resize(4 * n + 4);
    build(1, 1, n);

    while (m--) {
        int op, x, y;
        cin >> op >> x >> y;
        if (op == 1) {
            if (x > y) swap(x, y); // 本题输入区间可能反向
            cout << query(1, 1, n, x, y).a[2][1] << '\n';
        } else {
            update(1, 1, n, x, y);
        }
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("矩阵元素用 int 并在乘之前跳过 NEG 项，既防 NEG + NEG 溢出又把线段树内存压到约 72 MB（符合 128 MB 限制）；注意本题操作 1 可能给出 x &gt; y，必须先 swap。")])],
    [P("竞赛用法：任何小维数的序列动态 DP，都可以用「(max, +) 矩阵 + 线段树」快速秒杀，代码量极短且不易漏边界。本题两大高频坑：忘记 swap(x, y)、开 long long 导致 4n 个 3x3 矩阵超 128 MB 内存。")],
    cover="覆盖：洛谷 P4513 / 序列动态 DP 落地",
    tags=["模型：序列动态 DP", "O(m log n)", "坑：x>y 交换与空间 128 MB"],
))

# ================================================================ 主题 2：树上动态 DP（树链剖分 + 轻儿子矩阵）
SEC.append(INTRO(
    "树上动态 DP：轻重链剖分 + 轻儿子贡献压进节点矩阵",
    what=[P(
        "树上的节点可能有任意多个儿子，不能直接写固定大小的转移矩阵。"
        "树上 DDP 的核心破局点是<b>重链剖分</b>：把节点 u 的唯一重儿子 h = son[u] 单独留作矩阵乘法链的下一环，"
        "把其余所有<b>轻儿子</b>的 DP 值汇总到节点 u 自身的两个局部量 <code>g[u][0], g[u][1]</code> 里。"
        "这样每个节点 u 就只依赖重儿子 h，整条重链瞬间退化成一条序列，交给线段树维护 2 × 2 广义矩阵乘积！"
    )],
    can=[L([
        "支持对树上任意节点动态修改点权，并在 <b>O(log² n)</b> 时间内维护全树最大权独立集 / 最小点覆盖 / 树上最大路径等树形 DP 答案；",
        "每次修改节点 u 后，沿重链向上跳 top[u] → fa[top[u]] 至多 O(log n) 次，每次只改一个轻儿子对父亲矩阵 g 的增量，并做一次线段树单点修改与重链乘积查询。"
    ])],
    frame=[
        C(r'''// 树上最大权独立集的轻儿子汇总 g[u] 与 2x2 转移矩阵
// g[u][0] = sum_{v != son[u]} max(f[v][0], f[v][1])
// g[u][1] = a[u] + sum_{v != son[u]} f[v][0]
// 于是 [f[u][0], f[u][1]]^T = M[u] * [f[h][0], f[h][1]]^T，其中：
// M[u] = | g[u][0]   g[u][0] |
//        | g[u][1]     -∞    |
// 整条重链 (dfn[top] .. dfn[bot]) 从浅到深连乘得 P，则链顶值：
// f[top][0] = P[0][0],  f[top][1] = P[1][0]''', "基本框架"),
        DIAG("mtree",
             cap="树上 DDP 结构：轻儿子压入节点矩阵 g[u]，重链交给线段树连乘",
             root={
                 "t": "链顶 top (线段树管整条重链)",
                 "kids": [
                     {"t": "重儿子 h₁ (矩阵乘)", "e": "重边", "kids": [
                         {"t": "链底 bot (叶子)", "e": "重边"},
                         {"t": "轻儿子 L₂ → 计入 g[h₁]", "e": "轻边"},
                     ]},
                     {"t": "轻儿子 L₁ → 计入 g[top]", "e": "轻边"},
                 ],
             },
             note="修改链底节点后，本条重链线段树单点更新；只有跨轻边跳到 fa[top] 时，才用新旧链顶值之差更新 g[fa[top]]"),
    ],
    cover="覆盖：树上 DDP 轻重分离 / 2x2 转移矩阵 / 树链结构图",
    think=[
        ("在树上最大权独立集的 DDP 中，为什么修改一个点的点权最多只会触发 O(log n) 次轻边矩阵 g 的修改？",
         "结论：因为轻重链剖分保证了任意点到根路径上至多经过 ⌊log₂ n⌋ 条轻边。理由：每向上走过一条轻边 (top → fa[top])，所在子树的大小至少翻倍，因此最多走 O(log n) 条轻边就能到达根节点 1；而在重链内部，节点值的变化由线段树自动通过 O(log n) 步 pushup 汇总，不会修改其他节点的 g 矩阵。总复杂度就是 O(log n) 条重链 × 每次 O(log n) 线段树操作 = O(log² n)。常见错路：试图暴力遍历父亲的所有轻儿子重新求和，遇到菊花图会直接退化为 O(nm) TLE。"),
    ],
))

SEC.append(DERIVE(
    "重链链底收口与增量更新 g 矩阵的正确性推导",
    [P("问题：重链的链底节点 bot 没有重儿子，如果把链顶到链底的矩阵顺次相乘 P = M[top] ⊗ … ⊗ M[bot]，如何直接从 P 读出链顶的 (f[top][0], f[top][1])？修改点权时又如何做到不扫轻儿子？")],
    [("① 链底边界的「虚拟零向量」收口",
      [P("对重链底端叶子节点 b，它既无重儿子也无轻儿子，因此 g[b][0] = 0, g[b][1] = a[b]，其矩阵 M[b] = [[0, 0], [a[b], -∞]]。给它右乘虚拟零列向量 [0, -∞]^T，立即得到 M[b] ⊗ [0, -∞]^T = [0, a[b]]^T = [f[b][0], f[b][1]]^T！顺着重链一路向左乘到链顶，就有 <b>[f[top][0], f[top][1]]^T = P ⊗ [0, -∞]^T = [P[0][0], P[1][0]]^T</b>，直接取 P 的第 0 列即可，连正负权都无任何特判！")],
      [P("验证：取 2 点重链 1 → 2（a₁ = 3, a₂ = -5）：M[1] = [[0,0],[3,-∞]]，M[2] = [[0,0],[-5,-∞]]，P = M[1] ⊗ M[2] 得 P[0][0] = max(0+0, 0-5) = 0、P[1][0] = max(3+0, -∞-5) = 3，与实际 f[1] = (0, 3) 丝毫不差。")]),
     ("② 跨轻边增量更新：先查旧链顶，再改线段树，再查新链顶",
      [P("当沿重链向上跳、准备更新 u 所在重链时：<b>① 先查询</b>整条重链 [dfn[top[u]], dfn[bot[u]]] 的旧乘积 oldM，记录旧链顶值 (old0, old1)；<b>② 再执行</b>线段树单点修改 dfn[u] 为新矩阵 val[u]；<b>③ 再查询</b>同一重链的新乘积 newM，得到新链顶值 (new0, new1)。若 p = fa[top[u]] ≠ 0，由于 top[u] 是 p 的轻儿子，直接按差值增量更新 val[p]：g[p][0] += max(new0, new1) - max(old0, old1)，g[p][1] += new0 - old0，随后令 u = p 继续上跳！")],
      [P("验证：每次跨轻边只做 O(1) 次加减法，彻底避开了重扫轻儿子列表；即使某节点有 10⁵ 个轻儿子，单次上跳依然严格 O(log n)。")])],
    [P("结论：线段树按 DFS 序从浅到深维护重链 2 × 2 矩阵积，取第 0 列即得链顶 DP 值，配合「查旧→改树→查新→差值更父」循环，即可在 <b>O(m log² n)</b> 内完成树上动态 DP。")],
    cover="覆盖：链底边界收口 / 轻边差值更新推导",
))

SEC.append(WALK(
    "树上动态 DP 落地：动态最大权独立集模板",
    [P('例题 · 【模板】动态 DP · <a href="https://www.luogu.com.cn/problem/P4719" target="_blank" rel="noopener">洛谷 P4719</a> <span class="badge diff">省选/NOI-</span> —— 给定 n ≤ 10⁵ 个节点的带点权树（|aᵢ| ≤ 100）与 m ≤ 10⁵ 次操作，每次将节点 x 的点权改为 y，要求实时输出整棵树的最大权独立集权值。')],
    [("① 单点修改沿重链向上跳核心函数",
      [C(r'''void modify(int u, long long newVal) {
    val[u].a[1][0] += newVal - a[u];
    a[u] = newVal;
    while (u) {
        Mat oldM = query(1, 1, n, dfn[top[u]], dfn[bot[u]]);
        update(1, 1, n, dfn[u], val[u]);
        Mat newM = query(1, 1, n, dfn[top[u]], dfn[bot[u]]);
        u = fa[top[u]];
        if (!u) break;
        long long old0 = oldM.a[0][0], old1 = oldM.a[1][0];
        long long new0 = newM.a[0][0], new1 = newM.a[1][0];
        val[u].a[0][0] += max(new0, new1) - max(old0, old1);
        val[u].a[0][1] = val[u].a[0][0];
        val[u].a[1][0] += new0 - old0;
    }
}''', "重链上跳更新"),
       DIAG("flow", cap="P4719 单点修改沿重链向上跳更新流程", items=[
           "更新叶子/起点节点矩阵 val[u][1][0] += newVal - a[u]",
           {"c": "oldM = query(top[u], bot[u]); update(dfn[u], val[u]); newM = query(top[u], bot[u]);",
            "t": "先查旧链顶乘积，再改线段树，再查新链顶乘积"},
           {"q": "u = fa[top[u]] 非零？",
            "yes": "用新旧链顶值之差增量更新 val[u] 的 g[u][0] 与 g[u][1]，继续循环",
            "no": "到达根链，查询根重链输出 max(rootM[0][0], rootM[1][0])"},
       ])],
      [P("注意 g[u][0] 同时出现在矩阵第 0 行的第 0 列和第 1 列，更新 val[u].a[0][0] 后必须同步赋给 val[u].a[0][1]，否则重儿子选与不选两个分支会脱节。")]),
     ("② 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const long long NEG = -(1LL << 50);

struct Mat {
    long long a[2][2];
    Mat() {
        a[0][0] = a[0][1] = a[1][0] = a[1][1] = NEG;
    }
};

inline Mat operator*(const Mat &x, const Mat &y) {
    Mat r;
    for (int i = 0; i < 2; ++i)
        for (int k = 0; k < 2; ++k) if (x.a[i][k] > NEG)
            for (int j = 0; j < 2; ++j) if (y.a[k][j] > NEG)
                r.a[i][j] = max(r.a[i][j], x.a[i][k] + y.a[k][j]);
    return r;
}

int n, m, timer = 0;
vector<vector<int>> adj;
vector<long long> a;
vector<int> fa, dep, sz, son, top, dfn, id, bot;
vector<array<long long, 2>> f;
vector<Mat> val, seg;

void dfs1(int u, int p) {
    fa[u] = p; dep[u] = dep[p] + 1; sz[u] = 1;
    for (int v : adj[u]) {
        if (v == p) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void dfs2(int u, int t) {
    top[u] = t;
    dfn[u] = ++timer;
    id[timer] = u;
    bot[t] = u;
    f[u][0] = 0;
    f[u][1] = a[u];
    val[u].a[0][0] = val[u].a[0][1] = 0;
    val[u].a[1][0] = a[u];
    val[u].a[1][1] = NEG;

    if (son[u]) {
        dfs2(son[u], t);
        f[u][0] += max(f[son[u]][0], f[son[u]][1]);
        f[u][1] += f[son[u]][0];
    }
    for (int v : adj[u]) {
        if (v == fa[u] || v == son[u]) continue;
        dfs2(v, v);
        long long g0 = max(f[v][0], f[v][1]), g1 = f[v][0];
        f[u][0] += g0;
        f[u][1] += g1;
        val[u].a[0][0] += g0;
        val[u].a[0][1] = val[u].a[0][0];
        val[u].a[1][0] += g1;
    }
}

void build(int rt, int l, int r) {
    if (l == r) { seg[rt] = val[id[l]]; return; }
    int mid = (l + r) >> 1;
    build(rt << 1, l, mid);
    build(rt << 1 | 1, mid + 1, r);
    seg[rt] = seg[rt << 1] * seg[rt << 1 | 1];
}

void update(int rt, int l, int r, int pos, const Mat &mv) {
    if (l == r) { seg[rt] = mv; return; }
    int mid = (l + r) >> 1;
    if (pos <= mid) update(rt << 1, l, mid, pos, mv);
    else update(rt << 1 | 1, mid + 1, r, pos, mv);
    seg[rt] = seg[rt << 1] * seg[rt << 1 | 1];
}

Mat query(int rt, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return seg[rt];
    int mid = (l + r) >> 1;
    if (qr <= mid) return query(rt << 1, l, mid, ql, qr);
    if (ql > mid) return query(rt << 1 | 1, mid + 1, r, ql, qr);
    return query(rt << 1, l, mid, ql, qr) * query(rt << 1 | 1, mid + 1, r, ql, qr);
}

void modify(int u, long long newVal) {
    val[u].a[1][0] += newVal - a[u];
    a[u] = newVal;
    while (u) {
        Mat oldM = query(1, 1, n, dfn[top[u]], dfn[bot[top[u]]]);
        update(1, 1, n, dfn[u], val[u]);
        Mat newM = query(1, 1, n, dfn[top[u]], dfn[bot[top[u]]]);
        u = fa[top[u]];
        if (!u) break;
        long long old0 = oldM.a[0][0], old1 = oldM.a[1][0];
        long long new0 = newM.a[0][0], new1 = newM.a[1][0];
        val[u].a[0][0] += max(new0, new1) - max(old0, old1);
        val[u].a[0][1] = val[u].a[0][0];
        val[u].a[1][0] += new0 - old0;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    adj.resize(n + 1);
    a.resize(n + 1);
    fa.assign(n + 1, 0); dep.assign(n + 1, 0); sz.assign(n + 1, 0);
    son.assign(n + 1, 0); top.assign(n + 1, 0); dfn.assign(n + 1, 0);
    id.assign(n + 1, 0); bot.assign(n + 1, 0);
    f.assign(n + 1, {0, 0});
    val.resize(n + 1);
    seg.resize(4 * n + 4);

    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    dfs1(1, 0);
    dfs2(1, 1);
    build(1, 1, n);

    while (m--) {
        int x;
        long long y;
        cin >> x >> y;
        modify(x, y);
        Mat rootM = query(1, 1, n, dfn[1], dfn[bot[1]]);
        cout << max(rootM.a[0][0], rootM.a[1][0]) << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("注意 bot 数组按链顶 t 记录：dfs2 先走重儿子时每步覆盖 bot[t] = u，由于重儿子最先递归完毕，bot[t] 恰好停在整条重链最深的链底节点；查重链乘积时右端点是 dfn[bot[top[u]]]。")])],
    [P("竞赛用法：树上动态点权修改求树形 DP 答案，直接套「树链剖分 + 2x2 广义矩阵线段树」。务必注意矩阵乘序（浅在左、深在右）、bot[top[u]] 下标写法、以及先查旧再改树再查新的顺序。")],
    cover="覆盖：洛谷 P4719 / 树上动态 DP 落地",
    tags=["模型：树上动态 DP", "O(m log² n)", "坑：bot[top[u]] 与矩阵乘序"],
    think=[
        ("在 dfs2 中，如果先递归轻儿子再递归重儿子，bot[t] = u 和重链连续 DFS 序会发生什么问题？",
         "结论：重链在 DFS 序中会彻底断裂，且 bot[t] 也会被覆盖错乱，导致整套树剖 DDP 崩溃。理由：树链剖分要求每条重链上的节点拥有连续递增的 dfn 编号，因此必须先递归重儿子 son[u]（且沿途把 bot[t] 更新为最深重链节点），再递归各轻儿子（以轻儿子自身作为新链顶 v）。常见错路：随手写成常规遍历顺序先搜轻儿子，导致线段树查询 [dfn[top], dfn[bot]] 混入大量无关子树。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（矩阵乘法左右顺序写反）：</b>广义矩阵乘法不满足交换律！行向量右乘时左段在左、右段在右；树上列向量从链底往链顶推时，浅节点矩阵在左、深节点矩阵在右，与 dfn 从小到大恰好一致，即 <code>seg[rt] = seg[ls] * seg[rs]</code>。",
    "<b>错 2（g[u][0] 只改了一个位置）：</b>在 2x2 矩阵中，g[u][0] 同时占据 a[0][0] 与 a[0][1]，单点上跳时漏同步 val[u].a[0][1] = val[u].a[0][0] 会导致隐蔽 WA。",
    "<b>错 3（bot 下标写成 bot[u] 而非 bot[top[u]]）：</b>若 dfs2 中只按链顶记录 bot[t] = u，查询整条重链时右端点必须写 dfn[bot[top[u]]]，写成 dfn[bot[u]] 会导致非链顶节点的右端点为 0。",
    "<b>错 4（NEG 负无穷溢出或漏过滤）：</b>(max, +) 乘法里两个 NEG 相加会溢出下界（尤其 int 下 -0x3f3f3f3f 多次叠加），必须在乘法内层判断 <code>x.a[i][k] == NEG || y.a[k][j] == NEG</code> 时直接跳过。",
]))

SEC.append(REPRO(
    "关掉页面独立默写 P4719 树剖 DDP 全套代码，写一个 n = 20、m = 50 的暴力每次重跑 O(n) 树形 DP 的程序对拍 500 组（含负点权与链/菊花极端树形态）。",
    "在 P4513 中对比普通线段树四元组写法与 3x3 (max, +) 矩阵写法的运行时间，体会矩阵法的通用性与常数权衡。",
))

M = MATH("数学补给：半环结合律条件与全局平衡二叉树 O(log n) 原理", [
    P("一般而言，若二元运算 (⊕, ⊗) 构成半环——即 ⊕ 满足结合律与交换律（有单位元 0̄）、⊗ 满足结合律（有单位元 1̄），且 ⊗ 对 ⊕ 满足左右分配律 a ⊗ (b ⊕ c) = (a ⊗ b) ⊕ (a ⊗ c)——则由它们诱导的矩阵乘法严格满足结合律。常见合法半环包括 (max, +)、(min, +)、(+, ×) 与 (|, &amp;)。"),
    P("树链剖分 + 线段树每次修改需跳 O(log n) 条重链、每条链内线段树耗时 O(log n)，总计 O(log² n)。当题目规模放大到 n = 10⁶, m = 3 × 10⁶（见挑战 2），可把每条重链的线段树替换为<b>按轻子树大小 lsz[u] = sz[u] - sz[son[u]] 加权找重心建出的静态二叉树（全局平衡二叉树）</b>：向上每走一步轻边或二叉树父边，所在加权子树规模至少翻倍，整棵辅助树高度严格 O(log n)，单次修改直接降为 <b>O(log n)</b>。"),
])

CHECK = [
    "能解释 (max, +) 广义矩阵乘法为何满足结合律，并正确写出单位矩阵与防溢出乘法代码。",
    "能独立把树上最大权独立集按轻重儿子拆成 2x2 矩阵，并说出链顶值为什么等于连乘积的第 0 列。",
    "能说出树剖 DDP 每次修改 O(log² n) 的由来，以及全局平衡二叉树为何能把复杂度进一步压到 O(log n)。",
]

CH1 = CH(
    "[NOIP2018 提高组] 保卫王国（强制选/不选的最小点覆盖 DDP）", "P5024", "提高+/省选-", "https://www.luogu.com.cn/problem/P5024",
    [P("给定 n ≤ 10⁵ 个节点的树，每个节点有正驻扎费用 pᵢ ≤ 10⁵，要求选出点集覆盖所有边（每条边至少一个端点被选）。m ≤ 10⁵ 次相互独立的询问 (a, x, b, y)，强制节点 a 的选择状态为 x ∈ {0, 1}、节点 b 的状态为 y ∈ {0, 1}，求最小总费用（无解输出 -1）。")],
    sample="输入：\n5 3 C3\n2 4 1 3 9\n1 5\n5 2\n5 3\n3 4\n1 0 3 0\n2 1 3 1\n1 0 5 0\n\n输出：\n12\n7\n-1",
    hint=[
        "最小点覆盖权值 = 全树总权值 ∑ pᵢ - 最大权独立集权值！因此可以直接复用 P4719 的 DDP 模板。",
        "如何用修改点权来「强制选 / 强制不选」？给权值加减一个远大于 ∑ pᵢ 的超大常量 INF = 10¹²，回答完询问后立即把 a, b 恢复原权值即可。",
    ],
    idea=[
        "利用经典对偶关系：点集 C 是点覆盖 ⇔ 补集 V \\ C 是独立集，因此最小权点覆盖 = ∑ pᵢ - 最大权独立集。",
        "取偏移常量 INF = 10¹²（远大于最大总权 10¹⁰）。每次询问 (a, x, b, y) 先判无解：仅当 x == 0 且 y == 0 且 a 与 b 直接相邻（fa[a] == b 或 fa[b] == a）时无解，直接输出 -1。",
        "对强制状态执行临时点权修改：① x == 1（点覆盖必选 a ⇔ 独立集禁选 a）：将 a 权值临时改为 p[a] - INF，总权基数不变；② x == 0（点覆盖禁选 a ⇔ 独立集必选 a）：将 a 权值临时改为 p[a] + INF，同时答案基数加上 INF（抵消独立集多拿的 INF）。求完最大权独立集后立即将 a, b 改回原权 p[a], p[b]，总复杂度 O((n + m) log² n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long NEG = -(1LL << 55);
const long long INF = 1000000000000LL; // 1e12 > sum(p_i) <= 1e10

struct Mat {
    long long a[2][2];
    Mat() { a[0][0] = a[0][1] = a[1][0] = a[1][1] = NEG; }
};

inline Mat operator*(const Mat &x, const Mat &y) {
    Mat r;
    for (int i = 0; i < 2; ++i)
        for (int k = 0; k < 2; ++k) if (x.a[i][k] > NEG)
            for (int j = 0; j < 2; ++j) if (y.a[k][j] > NEG)
                r.a[i][j] = max(r.a[i][j], x.a[i][k] + y.a[k][j]);
    return r;
}

int n, m, timer = 0;
vector<vector<int>> adj;
vector<long long> origP, curA;
vector<int> fa, sz, son, top, dfn, id, bot;
vector<array<long long, 2>> f;
vector<Mat> val, seg;

void dfs1(int u, int p) {
    fa[u] = p; sz[u] = 1;
    for (int v : adj[u]) {
        if (v == p) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void dfs2(int u, int t) {
    top[u] = t; dfn[u] = ++timer; id[timer] = u; bot[t] = u;
    f[u][0] = 0; f[u][1] = curA[u];
    val[u].a[0][0] = val[u].a[0][1] = 0;
    val[u].a[1][0] = curA[u]; val[u].a[1][1] = NEG;
    if (son[u]) {
        dfs2(son[u], t);
        f[u][0] += max(f[son[u]][0], f[son[u]][1]);
        f[u][1] += f[son[u]][0];
    }
    for (int v : adj[u]) {
        if (v == fa[u] || v == son[u]) continue;
        dfs2(v, v);
        long long g0 = max(f[v][0], f[v][1]), g1 = f[v][0];
        f[u][0] += g0; f[u][1] += g1;
        val[u].a[0][0] += g0; val[u].a[0][1] = val[u].a[0][0];
        val[u].a[1][0] += g1;
    }
}

void build(int rt, int l, int r) {
    if (l == r) { seg[rt] = val[id[l]]; return; }
    int mid = (l + r) >> 1;
    build(rt << 1, l, mid); build(rt << 1 | 1, mid + 1, r);
    seg[rt] = seg[rt << 1] * seg[rt << 1 | 1];
}

void update(int rt, int l, int r, int pos, const Mat &mv) {
    if (l == r) { seg[rt] = mv; return; }
    int mid = (l + r) >> 1;
    if (pos <= mid) update(rt << 1, l, mid, pos, mv);
    else update(rt << 1 | 1, mid + 1, r, pos, mv);
    seg[rt] = seg[rt << 1] * seg[rt << 1 | 1];
}

Mat query(int rt, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return seg[rt];
    int mid = (l + r) >> 1;
    if (qr <= mid) return query(rt << 1, l, mid, ql, qr);
    if (ql > mid) return query(rt << 1 | 1, mid + 1, r, ql, qr);
    return query(rt << 1, l, mid, ql, qr) * query(rt << 1 | 1, mid + 1, r, ql, qr);
}

void modify(int u, long long nw) {
    val[u].a[1][0] += nw - curA[u];
    curA[u] = nw;
    while (u) {
        Mat oldM = query(1, 1, n, dfn[top[u]], dfn[bot[top[u]]]);
        update(1, 1, n, dfn[u], val[u]);
        Mat newM = query(1, 1, n, dfn[top[u]], dfn[bot[top[u]]]);
        u = fa[top[u]];
        if (!u) break;
        long long o0 = oldM.a[0][0], o1 = oldM.a[1][0];
        long long n0 = newM.a[0][0], n1 = newM.a[1][0];
        val[u].a[0][0] += max(n0, n1) - max(o0, o1);
        val[u].a[0][1] = val[u].a[0][0];
        val[u].a[1][0] += n0 - o0;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string type;
    if (!(cin >> n >> m >> type)) return 0;

    adj.resize(n + 1); origP.resize(n + 1); curA.resize(n + 1);
    fa.assign(n + 1, 0); sz.assign(n + 1, 0); son.assign(n + 1, 0);
    top.assign(n + 1, 0); dfn.assign(n + 1, 0); id.assign(n + 1, 0); bot.assign(n + 1, 0);
    f.assign(n + 1, {0, 0}); val.resize(n + 1); seg.resize(4 * n + 4);

    long long totalP = 0;
    for (int i = 1; i <= n; ++i) {
        cin >> origP[i];
        curA[i] = origP[i];
        totalP += origP[i];
    }
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    dfs1(1, 0);
    dfs2(1, 1);
    build(1, 1, n);

    while (m--) {
        int a, x, b, y;
        cin >> a >> x >> b >> y;
        if (x == 0 && y == 0 && (fa[a] == b || fa[b] == a)) {
            cout << -1 << '\n';
            continue;
        }
        long long base = totalP;
        if (x == 1) modify(a, origP[a] - INF);
        else { modify(a, origP[a] + INF); base += INF; }
        if (y == 1) modify(b, origP[b] - INF);
        else { modify(b, origP[b] + INF); base += INF; }

        Mat rootM = query(1, 1, n, dfn[1], dfn[bot[1]]);
        long long mwis = max(rootM.a[0][0], rootM.a[1][0]);
        cout << base - mwis << '\n';

        // 恢复原权值以保证各询问独立
        modify(a, origP[a]);
        modify(b, origP[b]);
    }
    return 0;
}''',
    explain=[
        ("if (x == 0 && y == 0 && (fa[a] == b || fa[b] == a))", "树上无重边，两点不能同时不选当且仅当它们有边直接相连"),
        ("modify(a, origP[a] + INF); base += INF;", "加 INF 迫使独立集必选 a（即点覆盖禁选 a），最后从答案中扣回多算的 INF"),
        ("modify(a, origP[a]); modify(b, origP[b]);", "询问相互独立，每次输出后必须把临时修改撤销"),
    ],
    pitfalls=[
        "输入第一行有第三个字符串参数 type（如 C3），必须读入丢弃，否则后续读数全部错位。",
        "偏移常量 INF 需满足 ∑ pᵢ ≪ INF ≪ |NEG| / 4（取 INF = 10¹²、NEG = -2⁵⁵），既确保强制生效又不与 NEG 混淆。",
    ],
)

CH2 = CH(
    "【模板】动态 DP（加强版：全局平衡二叉树 O(log n)）", "P4751", "省选/NOI-", "https://www.luogu.com.cn/problem/P4751",
    [P("与 P4719 相同，求动态修改点权后的全树最大权独立集，但数据规模扩大到 n ≤ 10⁶、m ≤ 3 × 10⁶（|aᵢ| ≤ 100），且强制在线：每次输入的节点编号须异或上一次的答案 lastans。")],
    sample="输入：\n3 2\n1 2 3\n1 2\n2 3\n1 10\n6 10\n\n输出：\n13\n13",
    hint=[
        "m = 3 × 10⁶ 时树剖 + 线段树的 O(m log² n) 会超时，必须把整棵树的轻重链剖分改建成高度严格 O(log n) 的全局平衡二叉树。",
        "在每条重链上按节点的轻子树权值 lsz[u] = sz[u] - sz[son[u]] 找带权中点递归建静态 BST，把轻边直接连到对应链的 BST 根上，修改时只需顺着父指针 bfa 向上一路 pushup！",
    ],
    idea=[
        "先一遍 DFS 求出重儿子 son[u] 与轻子树权值 lsz[u] = sz[u] - sz[son[u]]。",
        "对每条重链，先递归建出所有轻儿子的全局平衡二叉树并把它们的根乘积累加进当前链节点的轻矩阵 val[x]；再按 lsz 加权二分中点，将整条重链建成一棵静态平衡二叉树（左儿子对应更浅的节点，右儿子对应更深的节点），节点维护子树矩阵积 prod[u] = prod[lc] * val[u] * prod[rc]，链的 BST 根通过虚父指针 bfa 指向链顶的树上父亲。",
        "单点修改 u 时，只需顺着 bfa 指针向上爬到全局根：若 x 是其父 p 的实儿子（即 lc[p] == x 或 rc[p] == x），仅需 pushup(x)；若 x 是某条重链的 BST 根（虚儿子），在 pushup(x) 前后记录新旧链顶值，差值增量更新 val[p] 即可。单次修改严格 O(log n)，总复杂度 O(n + m log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
const int NEG = -500000000;

struct Mat {
    int a[2][2];
    Mat() { a[0][0] = a[0][1] = a[1][0] = a[1][1] = NEG; }
};

inline Mat operator*(const Mat &x, const Mat &y) {
    Mat r;
    for (int i = 0; i < 2; ++i)
        for (int k = 0; k < 2; ++k) if (x.a[i][k] > NEG)
            for (int j = 0; j < 2; ++j) if (y.a[k][j] > NEG) {
                int v = x.a[i][k] + y.a[k][j];
                if (v > r.a[i][j]) r.a[i][j] = v;
            }
    return r;
}

int n, m, a[MAXN];
int head[MAXN], to[MAXN * 2], nxt[MAXN * 2], ecnt = 0;
int fa[MAXN], sz[MAXN], son[MAXN], lsz[MAXN];
int lc[MAXN], rc[MAXN], bfa[MAXN], stk[MAXN];
Mat val[MAXN], prod[MAXN];

inline void addEdge(int u, int v) {
    to[++ecnt] = v; nxt[ecnt] = head[u]; head[u] = ecnt;
}

inline void pushup(int u) {
    prod[u] = val[u];
    if (lc[u]) prod[u] = prod[lc[u]] * prod[u];
    if (rc[u]) prod[u] = prod[u] * prod[rc[u]];
}

// 非递归求 sz / son / lsz，避免 n = 10^6 爆栈
void initTree() {
    vector<int> ord;
    ord.reserve(n);
    ord.push_back(1);
    fa[1] = 0;
    for (int i = 0; i < (int)ord.size(); ++i) {
        int u = ord[i];
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (v == fa[u]) continue;
            fa[v] = u;
            ord.push_back(v);
        }
    }
    for (int i = n - 1; i >= 0; --i) {
        int u = ord[i];
        sz[u] = 1;
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (v == fa[u]) continue;
            sz[u] += sz[v];
            if (sz[v] > sz[son[u]]) son[u] = v;
        }
        lsz[u] = sz[u] - sz[son[u]];
    }
}

int buildChain(int l, int r) {
    if (l > r) return 0;
    int tot = 0;
    for (int i = l; i <= r; ++i) tot += lsz[stk[i]];
    int cur = 0, mid = l;
    for (int i = l; i <= r; ++i) {
        cur += lsz[stk[i]];
        if (cur * 2 >= tot) { mid = i; break; }
    }
    int u = stk[mid];
    lc[u] = buildChain(l, mid - 1);
    rc[u] = buildChain(mid + 1, r);
    if (lc[u]) bfa[lc[u]] = u;
    if (rc[u]) bfa[rc[u]] = u;
    pushup(u);
    return u;
}

int buildTree(int topU) {
    vector<int> chain;
    for (int x = topU; x; x = son[x]) chain.push_back(x);
    for (int x : chain) {
        int g0 = 0, g1 = a[x];
        for (int e = head[x]; e; e = nxt[e]) {
            int v = to[e];
            if (v == fa[x] || v == son[x]) continue;
            int rt = buildTree(v);
            bfa[rt] = x; // 虚边：rt 不是 x 的 lc/rc
            g0 += max(prod[rt].a[0][0], prod[rt].a[1][0]);
            g1 += prod[rt].a[0][0];
        }
        val[x].a[0][0] = val[x].a[0][1] = g0;
        val[x].a[1][0] = g1;
        val[x].a[1][1] = NEG;
    }
    int len = (int)chain.size();
    for (int i = 0; i < len; ++i) stk[i] = chain[i];
    return buildChain(0, len - 1);
}

inline int readInt() {
    int x = 0, f = 1, ch = getchar();
    while (ch < '0' || ch > '9') { if (ch == '-') f = -1; ch = getchar(); }
    while (ch >= '0' && ch <= '9') { x = x * 10 + (ch - '0'); ch = getchar(); }
    return x * f;
}

int main() {
    n = readInt(); m = readInt();
    for (int i = 1; i <= n; ++i) a[i] = readInt();
    for (int i = 1; i < n; ++i) {
        int u = readInt(), v = readInt();
        addEdge(u, v); addEdge(v, u);
    }
    initTree();
    int root = buildTree(1);

    int lastans = 0;
    while (m--) {
        int u = readInt() ^ lastans;
        int nw = readInt();
        val[u].a[1][0] += nw - a[u];
        a[u] = nw;
        for (int x = u; x; x = bfa[x]) {
            int p = bfa[x];
            if (p && lc[p] != x && rc[p] != x) {
                int o0 = prod[x].a[0][0], o1 = prod[x].a[1][0];
                pushup(x);
                int n0 = prod[x].a[0][0], n1 = prod[x].a[1][0];
                val[p].a[0][0] += max(n0, n1) - max(o0, o1);
                val[p].a[0][1] = val[p].a[0][0];
                val[p].a[1][0] += n0 - o0;
            } else {
                pushup(x);
            }
        }
        lastans = max(prod[root].a[0][0], prod[root].a[1][0]);
        printf("%d\n", lastans);
    }
    return 0;
}''',
    explain=[
        ("if (cur * 2 >= tot) { mid = i; break; }", "按轻子树大小 lsz 加权选重心建 BST，保证全局辅助树树高严格 O(log n)"),
        ("if (p && lc[p] != x && rc[p] != x)", "识别虚边（重链 BST 根指向链顶树父），在 pushup 前后增量更新父节点轻矩阵"),
        ("int u = readInt() ^ lastans;", "强制在线解密并配快读应对 3 × 10⁶ 组询问"),
    ],
    pitfalls=[
        "链式结构 n = 10⁶ 时递归 DFS 极易爆栈，预处理 sz/son 必须改用 BFS 拓扑序迭代实现。",
        "pushup(u) 乘法顺序必须是 prod[lc[u]] * val[u] * prod[rc[u]]，因为左子树是更浅的节点、右子树是更深的节点。",
    ],
)

LESSONS = [LESSON(
    132, "动态 DP（DDP）：广义矩阵乘法与树链剖分",
    "掌握 (max, +) 广义矩阵乘法在序列线段树与重链剖分上的动态 DP 建模，并拓展到强制状态点覆盖与 O(log n) 全局平衡二叉树。",
    85, ["动态 DP", "广义矩阵乘法", "树链剖分"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 动态 DP", "NOIP2018《保卫王国》官方题解与全局平衡二叉树论文"],
)]
