# -*- coding: utf-8 -*-
"""第 100 节 · 权值线段树、动态开点与线段树合并"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P(
    "把第 96 节线段树的下标从「序列位置」换成「元素值域」，节点存该值域内的元素个数，就得到能查排名、第 <code>k</code> 小与前驱后继的<b>权值线段树</b>。"
    "本节按三个紧密咬合的主题展开：<b>① 动态开点权值线段树</b>（突破 <code>10⁹</code> 值域墙替代基础平衡树），"
    "<b>② 线段树合并</b>（势能 <code>O(m log V)</code> 汇总树上/连通块信息），<b>③ 线段树分裂与节点回收</b>（按值域 <code>O(log V)</code> 拆树）。"
))
SEC.append(Q("动态开点让每棵树的空间与「实际插入点数」挂钩而非「值域大小」，线段树合并则让多棵稀疏树在总计 O(n log V) 时间内融为一体。"))

# ================================================================ 主题 1：权值线段树与动态开点
SEC.append(INTRO(
    "权值线段树与动态开点：值域维度的 O(log V) 平衡树替代",
    what=[
        P("<b>权值线段树</b>把值域 <code>[L, R]</code> 建成线段树，节点维护落在该值域的元素个数 <code>cnt[u]</code>（插入 <code>x</code> 即单点 +1，删除即 -1）。"),
        P("<b>动态开点</b>放弃 <code>2u / 2u+1</code> 堆式编号，改用 <code>ls[u], rs[u]</code> 显式记儿子（0 表示空子树且 <code>cnt[0] = 0</code>），仅在修改路径访问到空节点时通过引用参数 <code>int &amp;u</code> 执行 <code>u = ++tot</code> 按需建点。"),
    ],
    can=[
        L([
            "<code>O(log V)</code> 插入、删除、查排名（前缀和 +1）、树上二分查第 <code>k</code> 小、组合查前驱/后继；",
            "每次单点修改至多新建 <code>ceil(log₂ V) + 1</code> 个节点，轻松承载 <code>10⁹</code> 值域或让 <code>n</code> 个节点各自拥有独立线段树。",
        ]),
    ],
    frame=[
        C(r'''void update(int &u, int l, int r, int pos, int delta) {
    if (!u) u = ++tot;                           // 修改时才按需开点
    cnt[u] += delta;
    if (l == r) return;
    int mid = l + ((r - l) >> 1);                // 向下取整，兼容负数区间
    if (pos <= mid) update(ls[u], l, mid, pos, delta);
    else            update(rs[u], mid + 1, r, pos, delta);
}''', "动态开点权值线段树修改骨架"),
        DIAG("rangebars", cap="权值线段树在值域 [1, 8] 上统计桶计数，查询第 4 小的路线", n=8, items=[
            ("根 [1,8]", 1, 8, "cnt=6"),
            ("左 [1,4]", 1, 4, "cnt=3 (<4, 往右找第1小)"),
            ("右 [5,8]", 5, 8, "cnt=3"),
            ("中左 [5,6]", 5, 6, "cnt=2 (>=1, 往左)"),
            ("叶 [5,5]", 5, 5, "cnt=1 -> 答案=5"),
        ], hi_label="值域节点", note="元素集合为 {1, 3, 3, 5, 6, 8}，第 4 小一次自顶向下二分 O(log V) 定位到 5。"),
        DIAG("btree", cap="动态开点权值线段树（仅插入值 2 与 7，未触及区间不建点）", root={
            "t": "#1 [1,8] c=2", "kids": [
                {"t": "#2 [1,4] c=1", "e": "L", "kids": [
                    {"t": "#3 [1,2] c=1", "e": "L", "kids": [
                        {"t": "#4 [2,2] c=1", "e": "R"},
                    ]},
                ]},
                {"t": "#5 [5,8] c=1", "e": "R", "kids": [
                    {"t": "#6 [7,8] c=1", "e": "R", "kids": [
                        {"t": "#7 [7,7] c=1", "e": "L"},
                    ]},
                ]},
            ]}, note="值域 [1,8] 只分配了 7 个节点，空儿子指针为 0，单次插入至多新建 ceil(log2 V) + 1 个节点。"),
    ],
    cover="覆盖：权值线段树 / 动态开点骨架 / 树上二分示意图",
))

SEC.append(DERIVE(
    "从值域桶到动态开点权值线段树：如何突破 10^9 值域墙",
    [P("维护值域 <code>[-10⁷, 10⁷]</code> 甚至 <code>[1, 10⁹]</code> 的可重整数集，支持插删与排名/第 <code>k</code> 小查询。直接开静态 <code>4V</code> 线段树立即 MLE，如何在 <code>O(log V)</code> 时间与 <code>O(q log V)</code> 空间内拿下？")],
    [("第一步：树上二分省掉一个 log，动态开点压缩空间",
      [P("查第 <code>k</code> 小时不必二分答案套前缀和（<code>O(log² V)</code>）：直接看左儿子 <code>cnt[ls[u]]</code>，若 <code>&gt;= k</code> 往左走，否则扣掉 <code>cnt[ls[u]]</code> 往右走，一步到位 <code>O(log V)</code>。"
         "配合动态开点，<code>q = 10⁵</code> 次插入在 <code>V = 10⁹</code> 下至多开 <code>q × 31 ≈ 3.1 × 10⁶</code> 个节点（约 37 MB），替代原本存不下的 <code>4 × 10⁹</code> 静态数组。")],
      [P("验证：未触及的空子树全指向 0 号节点，查询遇 <code>!u</code> 直接返回 0，绝不额外建点。")]),
     ("第二步：负数中点向零取整防死循环",
      [P("当值域允许为负时，C++ 中 <code>(-1 + 0) / 2 == 0</code> 会导致 <code>[l, mid] = [-1, 0]</code> 无限递归！"
         "解法二选一：① 改用向下取整 <code>mid = l + ((r - l) &gt;&gt; 1)</code>；② 统一加偏移量 <code>OFF</code> 映射到正值域 <code>[1, VMAX]</code>。")],
      [P("验证：对 <code>l = -1, r = 0</code>，<code>l + ((r - l) &gt;&gt; 1) = -1</code>，左右切分为 <code>[-1, -1]</code> 与 <code>[0, 0]</code>，严格缩小。")]),
    ],
    [P("于是得到动态开点权值线段树核心结论：<b>单次修改新建 <code>O(log V)</code> 节点、树上二分 <code>O(log V)</code> 查第 <code>k</code> 小</b>，既抗 <code>10⁹</code> 值域又能支撑森林级多树维护。")],
    cover="覆盖：树上二分 O(log V) / 动态开点空间界 / 负数中点",
    think=[
        ("动态开点线段树在执行查询 query(u, l, r, ql, qr) 时，遇到空节点 u == 0 要不要新建节点？",
         "结论：绝对不能新建节点，必须直接返回 0（或幺元）。理由：查询本身不改变任何数据，若查询时调用 ++tot 会白白消耗大量内存导致 MLE，且后续判断空子树短路失效；动态开点只在修改函数（传引用 int &u）里按需建点，查询函数传值 int u 并在首行写 if (!u) return 0。常见错路：复制修改函数模板改成查询时忘了去掉 if (!u) u = ++tot，结果查询几次就数组越界 RE。"),
        ("权值线段树查数值 x 的前驱（严格小于 x 的最大数）怎样用两次查询组合实现？",
         "结论：先查询值域 [1, x - 1] 内的元素个数 rk，若 rk == 0 则无前驱，否则直接查第 rk 小的数。理由：严格小于 x 的数恰好有 rk 个，排序后其中最大的一个就是全局第 rk 小的数；后继同理，设小于等于 x 的个数为 rk2，则后继就是全局第 rk2 + 1 小的数。常见错路：企图直接手写复杂的左右回溯找前驱，边界情况极多容易漏判全空子树。"),
    ],
))

SEC.append(WALK(
    "用法 · 动态开点权值线段树替代普通平衡树",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3369" target="_blank" rel="noopener">洛谷 P3369 【模板】普通平衡树</a> <span class="badge diff">提高+/省选-</span> —— '
       '对可重整数集（值域 <code>[-10⁷, 10⁷]</code>）执行 <code>n &le; 10⁵</code> 次插、删、查排名、查第 <code>k</code> 小、查前驱/后继，无需旋转 <code>O(n log V)</code> 一把通关。'),
     C("输入：\n10\n1 106465\n4 1\n1 317721\n1 460929\n1 644985\n1 84185\n1 89851\n6 81968\n1 492737\n5 493598\n输出：106465 / 84185 / 492737", "样例")],
    [("① 正值域偏移、区间计数 query_sum 与树上二分 kth",
      [C(r'''const int OFF = 10000001, VMAX = 20000001;

int query_sum(int u, int l, int r, int ql, int qr) {
    if (!u || ql > qr || ql > r || qr < l) return 0;
    if (ql <= l && r <= qr) return cnt[u];
    int mid = (l + r) >> 1;
    return query_sum(ls[u], l, mid, ql, qr)
         + query_sum(rs[u], mid + 1, r, ql, qr);
}

int kth(int u, int l, int r, int k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    if (cnt[ls[u]] >= k) return kth(ls[u], l, mid, k);
    return kth(rs[u], mid + 1, r, k - cnt[ls[u]]);
}''', "区间计数与 O(log V) 第 k 小")],
      [P("入口拦截 <code>ql &gt; qr</code> 确保查极小值前驱（<code>x + OFF - 1 &lt; 1</code>）安全返回 0；前驱 = 查 <code>[1, x-1]</code> 个数 <code>rk</code> 再查 <code>kth(rk)</code>，后继 = 查 <code>[1, x]</code> 个数 <code>rk2</code> 再查 <code>kth(rk2 + 1)</code>。")]),
     ("② 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int OFF = 10000001;
const int VMAX = 20000001;
const int MAXNODE = 3000005;

int ls[MAXNODE], rs[MAXNODE], cnt[MAXNODE], tot = 0, root = 0;

void update(int &u, int l, int r, int p, int delta) {
    if (!u) u = ++tot;
    cnt[u] += delta;
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (p <= mid) update(ls[u], l, mid, p, delta);
    else          update(rs[u], mid + 1, r, p, delta);
}

int query_sum(int u, int l, int r, int ql, int qr) {
    if (!u || ql > qr || ql > r || qr < l) return 0;
    if (ql <= l && r <= qr) return cnt[u];
    int mid = (l + r) >> 1;
    return query_sum(ls[u], l, mid, ql, qr)
         + query_sum(rs[u], mid + 1, r, ql, qr);
}

int kth(int u, int l, int r, int k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    if (cnt[ls[u]] >= k) return kth(ls[u], l, mid, k);
    return kth(rs[u], mid + 1, r, k - cnt[ls[u]]);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    while (n--) {
        int op, x;
        cin >> op >> x;
        if (op == 1) {
            update(root, 1, VMAX, x + OFF, 1);
        } else if (op == 2) {
            update(root, 1, VMAX, x + OFF, -1);
        } else if (op == 3) {
            cout << query_sum(root, 1, VMAX, 1, x + OFF - 1) + 1 << '\n';
        } else if (op == 4) {
            cout << kth(root, 1, VMAX, x) - OFF << '\n';
        } else if (op == 5) {
            int rk = query_sum(root, 1, VMAX, 1, x + OFF - 1);
            cout << kth(root, 1, VMAX, rk) - OFF << '\n';
        } else {
            int rk = query_sum(root, 1, VMAX, 1, x + OFF);
            cout << kth(root, 1, VMAX, rk + 1) - OFF << '\n';
        }
    }
    return 0;
}''', "洛谷 P3369 动态开点权值线段树完整代码")],
      [P("<code>log₂(2×10⁷) ≈ 25</code>，10⁵ 次操作至多新建约 <code>2.5×10⁶</code> 个节点（约 30 MB），时间 <code>O(n log V)</code>，不到 60 行。")]),
    ],
    [P("竞赛用法：不涉及序列区间翻转时，值域平衡树基础操作可用动态开点权值线段树零旋转平替；若值域达 <code>10¹⁸</code> 或需按序列下标分裂，仍需用 FHQ-Treap / Splay。")],
    cover="覆盖：动态开点权值线段树 / 洛谷 P3369",
    tags=["模型：权值线段树", "O(n log V)", "坑：负数偏移与空间"],
    think=[
        ("如果题目不保证「删除的数一定存在于集合中」，直接调用 update(root, 1, VMAX, x + OFF, -1) 会怎样？",
         "结论：会导致该位置计数变成负数，进而彻底破坏 kth 二分和前缀和的正确性。理由：kth 依赖左右子树计数的非负单调性，一旦出现负计数，cnt[ls[u]] >= k 的判定就会选错分支。正确做法是先查询单点 [x+OFF, x+OFF] 计数是否大于 0，或在 update 到达叶子时判定 cnt[u] > 0 才减 1 并用 pushup 回传。常见错路：照搬保证合法的模板去做带无效删除的题，查第 k 小直接 WA。"),
    ],
))

# ================================================================ 主题 2：线段树合并与树上统计
SEC.append(INTRO(
    "线段树合并：多棵稀疏值域树的均摊 O(m log V) 融合",
    what=[
        P("对两棵值域同为 <code>[1, V]</code> 的动态开点线段树同步递归：只要 <code>!u || !v</code> 就直接返回非空的一侧 <code>u | v</code> 短路；仅当两树同一位置均非空时，才合并叶子或递归左右儿子并 <code>pushup</code>。"),
    ],
    can=[
        L([
            "任意多棵由 <code>m</code> 次初始单点修改构成的动态开点树，经任意次两两合并，总时间与空间均严格 <code>O(m log V)</code>；",
            "配合树上差分（P4556）、并查集（P3224 永无乡）或二叉树换儿子逆序对（P3521），常比启发式合并少一个 <code>log</code>。",
        ]),
    ],
    frame=[
        C(r'''int merge(int u, int v, int l, int r) {
    if (!u || !v) return u | v;                  // 一侧为空立刻短路
    if (l == r) { cnt[u] += cnt[v]; return u; }
    int mid = (l + r) >> 1;
    ls[u] = merge(ls[u], ls[v], l, mid);
    rs[u] = merge(rs[u], rs[v], mid + 1, r);
    pushup(u);
    return u;
}''', "原地复用式线段树合并骨架"),
        T(["合并策略", "是否破坏旧版本", "适用场景", "空间开销"], [
            ["原地复用（合并到 u）", "会修改 u 与 v 共享子树", "树上统计离线汇总（P4556）、并查集合并（P3224）", "O(m log V)，最省空间"],
            ["新建节点合并（可持久化）", "完全保留两棵原树独立性", "合并后还要继续在线查询原历史子树", "额外增加重合点数，总计仍 O(m log V)"],
        ]),
        DIAG("compare", cap="线段树合并的两种策略：原地复用 vs 保留历史版本",
             left=("原地复用（直接修改 u）", [
                 "空间严格不增加，甚至可把 v 压入回收栈",
                 "会破坏原树 u、v 的历史形态",
                 "适用于离线树上统计（P4556）、并查集连通块（P3224）",
             ]),
             right=("新建节点合并（可持久化）", [
                 "u、v 均非空时新建 w，不修改原节点",
                 "完全保留合并前的每棵子树原貌",
                 "适用于合并后仍需在线查询历史子树状态的题目",
             ])),
    ],
    cover="覆盖：线段树合并骨架 / 原地复用 vs 可持久化对比",
))

SEC.append(DERIVE(
    "线段树合并为什么不是 O(nV)，而是均摊 O(m log V)",
    [P("<code>merge(u, v, l, r)</code> 看起来像同时遍历两棵树，把 <code>n</code> 棵值域 <code>[1, V]</code> 的树全部合并起来，为什么总时间不是 <code>O(nV)</code> 而是严格 <code>O(m log V)</code>？")],
    [("第一步：空子树短路让不相交部分只花 O(1)",
      [P("只要一侧节点为空，<code>if (!u || !v) return u | v;</code> 直接把整棵非空子树挂接返回，<b>绝不向下递归</b>。若两棵树值域完全不重叠，合并第一层即 O(1) 结束。")],
      [P("验证：真正产生递归开销的只有 <code>u</code> 与 <code>v</code> 同时非空的「重合节点」。")]),
     ("第二步：用活跃节点总数作势能 Φ 封死总递归量",
      [P("记森林中当前活跃线段树节点总数为势能 <code>Φ</code>。每进入一次 <code>u, v</code> 均非空的调用，两个重合节点被合二为一（<code>v</code> 被吸收丢弃），导致全局活跃节点数严格减 1（<code>ΔΦ = -1</code>）。"
         "而 <code>m</code> 次初始单点插入最多只建了 <code>m · (ceil(log₂ V) + 1)</code> 个节点。")],
      [P("验证：每个被消耗的节点永远不会再被合并第二次，因此无论怎么安排合并顺序，全过程总递归次数严格不超过 <code>3 · Φ_init = O(m log V)</code>。")])],
    [P("于是得到线段树合并黄金定理：<b><code>m</code> 次单点修改构成的任意多棵动态开点线段树，经任意次两两合并，总时间与总空间均严格 <code>O(m log V)</code></b>。")],
    cover="覆盖：空子树短路 / 势能法证明 O(m log V)",
    think=[
        ("如果合并完子树 v 到父节点 u 之后，以后还会再次查询节点 v 对应的原线段树，能用原地复用版 merge 吗？",
         "结论：不能直接原地复用，必须在 u、v 均非空时新建节点（或把所有对 v 的询问都在合并到父节点之前离线答完）。理由：原地复用直接把 v 的未重合子树指针挂给 u、并把重合处叠加到 u 上，后续父节点 u 再被修改或与其他兄弟合并时，会顺着共享指针把 v 原来的子树改花。常见错路：在 DFS 中先把儿子合并到父节点，最后统一回过头查每个节点的原线段树，结果答案全部变成根节点的汇总值。"),
    ],
))

SEC.append(WALK(
    "例题 · 雨天的尾巴 · 树上差分 + 线段树合并",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4556" target="_blank" rel="noopener">洛谷 P4556 [Vani有约会] 雨天的尾巴 /【模板】线段树合并</a> <span class="badge diff">提高+/省选-</span> —— '
       '在 <code>n &le; 10⁵</code> 个点的树上做 <code>m &le; 10⁵</code> 次路径 <code>(x, y)</code> 发放种类 <code>z &le; 10⁵</code> 救济粮，结束后求每个点数量最多（同多取编号最小，无粮输出 0）的救济粮编号。'),
     C("输入：\n5 3\n1 2\n3 1\n3 4\n5 3\n2 3 3\n1 5 2\n3 3 3\n输出：2 / 3 / 3 / 0 / 2", "样例")],
    [("① 树上点差分把路径修改转成 4 次单点改",
      [C(r'''int w = lca(x, y);
update(rt[x], 1, MAXZ, z, 1);
update(rt[y], 1, MAXZ, z, 1);
update(rt[w], 1, MAXZ, z, -1);
if (up[w][0]) update(rt[up[w][0]], 1, MAXZ, z, -1);''', "树上点差分 4 次修改"),
       DIAG("flow", cap="P4556 树上差分与自底向上线段树合并执行流程", items=[
           "DFS 预处理深度 dep 与倍增表 up[u][k] 用于求 LCA",
           {"c": "x:+1, y:+1, lca:-1, fa[lca]:-1", "t": "对每条发放路径在 4 棵动态开点权值线段树上单点改"},
           {"c": "for v in child(u): rt[u] = merge(rt[u], rt[v], 1, MAXZ)", "t": "后序遍历 DFS，将全部儿子线段树合并入父节点"},
           {"q": "mx[rt[u]] > 0？", "yes": "ans[u] = pos[rt[u]]（最多且编号最小）", "no": "ans[u] = 0（无救济粮）"},
       ])],
      [P("必须在合并完 <code>u</code> 的所有儿子、<b>把 <code>rt[u]</code> 并入父节点之前</b>立刻记录 <code>ans[u]</code>，因为原地合并随后会改写 <code>rt[u]</code>。")]),
     ("② 维护最大次数 mx 与最小种类编号 pos",
      [C(r'''void pushup(int u) {
    if (mx[ls[u]] >= mx[rs[u]]) { mx[u] = mx[ls[u]]; pos[u] = pos[ls[u]]; }
    else                        { mx[u] = mx[rs[u]]; pos[u] = pos[rs[u]]; }
}''', "严格 >= 偏向左儿子保证最小编号"),
       T(["细节检查", "正确处理方式"], [
           ["叶节点更新", "<code>mx[u] += delta; pos[u] = (mx[u] &gt; 0 ? l : 0);</code>"],
           ["节点池大小", "每路径 4 次改，<code>4m × 18 = 7.2 × 10⁶</code>，数组开 <code>7500005</code> 以上"],
           ["全 0 节点处理", "最终查询若 <code>mx[rt[u]] == 0</code> 则 <code>ans[u] = 0</code>"],
       ])],
      [P("节点池必须按 <code>4m × (ceil(log₂ Z) + 1)</code> 估算，习惯性开 <code>20 * N</code> 在满数据点直接 RE。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXZ = 100000;
const int MAXNODE = 7500005;

vector<int> adj[MAXN];
int dep[MAXN], up[MAXN][18];
int rt[MAXN], ans[MAXN];
int ls[MAXNODE], rs[MAXNODE], mx[MAXNODE], pos[MAXNODE], tot = 0;

void dfs_lca(int u, int p) {
    up[u][0] = p;
    dep[u] = dep[p] + 1;
    for (int k = 1; k < 18; ++k) up[u][k] = up[up[u][k - 1]][k - 1];
    for (int v : adj[u]) {
        if (v != p) dfs_lca(v, u);
    }
}

int lca(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);
    int diff = dep[u] - dep[v];
    for (int k = 0; k < 18; ++k) {
        if (diff & (1 << k)) u = up[u][k];
    }
    if (u == v) return u;
    for (int k = 17; k >= 0; --k) {
        if (up[u][k] != up[v][k]) {
            u = up[u][k];
            v = up[v][k];
        }
    }
    return up[u][0];
}

void pushup(int u) {
    if (mx[ls[u]] >= mx[rs[u]]) {
        mx[u] = mx[ls[u]];
        pos[u] = pos[ls[u]];
    } else {
        mx[u] = mx[rs[u]];
        pos[u] = pos[rs[u]];
    }
}

void update(int &u, int l, int r, int p, int delta) {
    if (!u) u = ++tot;
    if (l == r) {
        mx[u] += delta;
        pos[u] = mx[u] > 0 ? l : 0;
        return;
    }
    int mid = (l + r) >> 1;
    if (p <= mid) update(ls[u], l, mid, p, delta);
    else          update(rs[u], mid + 1, r, p, delta);
    pushup(u);
}

int merge_tree(int u, int v, int l, int r) {
    if (!u || !v) return u | v;
    if (l == r) {
        mx[u] += mx[v];
        pos[u] = mx[u] > 0 ? l : 0;
        return u;
    }
    int mid = (l + r) >> 1;
    ls[u] = merge_tree(ls[u], ls[v], l, mid);
    rs[u] = merge_tree(rs[u], rs[v], mid + 1, r);
    pushup(u);
    return u;
}

void dfs_merge(int u, int p) {
    for (int v : adj[u]) {
        if (v == p) continue;
        dfs_merge(v, u);
        rt[u] = merge_tree(rt[u], rt[v], 1, MAXZ);
    }
    ans[u] = mx[rt[u]] > 0 ? pos[rt[u]] : 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i < n; ++i) {
        int a, b;
        cin >> a >> b;
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    dfs_lca(1, 0);

    for (int i = 0; i < m; ++i) {
        int x, y, z;
        cin >> x >> y >> z;
        int w = lca(x, y);
        update(rt[x], 1, MAXZ, z, 1);
        update(rt[y], 1, MAXZ, z, 1);
        update(rt[w], 1, MAXZ, z, -1);
        if (up[w][0]) update(rt[up[w][0]], 1, MAXZ, z, -1);
    }
    dfs_merge(1, 0);
    for (int i = 1; i <= n; ++i) cout << ans[i] << '\n';
    return 0;
}''', "洛谷 P4556 雨天的尾巴 完整代码")],
      [P("总时间与空间均稳定在 <code>O((n + m) log Z)</code>，峰值约 <code>7.2 × 10⁶</code> 节点（约 120 MB）。")]),
    ],
    [P("竞赛用法：树上子树信息汇总（众数、出现次数第 <code>k</code> 大、按深度统计）用「动态开点权值线段树 + 自底向上合并」只需单 <code>log</code> 且模板极度规整。")],
    cover="覆盖：洛谷 P4556 / 树上差分 + 线段树合并",
    tags=["模型：线段树合并", "O((n+m) log Z)", "坑：节点池 4m log Z"],
    think=[
        ("在 P4556 中，把单点修改的节点池大小按 20 * MAXN 估算（即 2e6）为什么一定会 RE？",
         "结论：每条路径产生 4 次修改而不是 1 次，且值域 log2(10^5) = 17 层，2e6 远远不够。理由：每次单点修改在最坏情况下沿根到叶新建 ceil(log2(10^5)) + 1 = 18 个节点，m = 10^5 条路径共 4m = 4e5 次修改，上限达 4e5 * 18 = 7.2e6 个节点（如果先对 z 离线离散化，可把层数压低一点，仍需按 4m * (log2(m)+1) 估算）。常见错路：习惯性套用单次修改模板开 20 * N，提交后在满数据点触发段错误 RE。"),
    ],
))

# ================================================================ 主题 3：线段树分裂与节点回收
SEC.append(INTRO(
    "线段树分裂与节点垃圾回收：O(log V) 按值域拆树",
    what=[
        P("<b>线段树分裂</b>是合并的逆操作：按值域区间 <code>[ql, qr]</code> 切分原树 <code>u</code>，完全覆盖的子树直接 <code>v = u; u = 0;</code> 整棵转交新树，仅在区间边界部分重叠处分配新节点并两边 <code>pushup</code>。"),
        P("配合<b>垃圾回收栈 <code>rub[]</code></b>，把 <code>merge</code> 弃用的节点压栈清零并在 <code>new_node()</code> 时优先复用，可大幅压低反复拆并下的峰值内存。"),
    ],
    can=[
        L([
            "单次 <code>split</code> 仅在边界新建 <code>O(log V)</code> 节点，与 <code>merge</code> 交替执行仍保持势能均摊 <code>O((n + m) log V)</code>；",
            "常用于动态可重集拆并及「区间排序」（拆出有序段合并/分裂边界树）。",
        ]),
    ],
    frame=[
        C(r'''int new_node() {
    int u = rtop ? rub[rtop--] : ++tot;
    ls[u] = rs[u] = 0; sum[u] = 0;
    return u;
}
void del_node(int u) { ls[u] = rs[u] = 0; sum[u] = 0; rub[++rtop] = u; }''', "节点池垃圾回收骨架"),
    ],
    cover="覆盖：线段树分裂 / 节点垃圾回收栈 / 均摊势能",
))

SEC.append(WALK(
    "用法 · 线段树分裂（按值域切分）与节点回收",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5494" target="_blank" rel="noopener">洛谷 P5494 【模板】线段树分裂</a> <span class="badge diff">提高+/省选-</span> —— '
       '支持 5 种可重集操作：将 <code>p</code> 中值域 <code>[x, y]</code> 拆入新集、合并 <code>t</code> 入 <code>p</code>、加 <code>x</code> 个 <code>q</code>、查 <code>[x, y]</code> 个数、查第 <code>k</code> 小，均摊 <code>O((n+m) log n)</code>。'),
     C("输入：\n5 12\n0 0 0 0 0\n2 1 1 1\n2 1 1 2\n2 1 1 3\n3 1 1 3\n4 1 2\n0 1 2 3\n3 1 1 3\n3 2 1 3\n1 1 2\n3 1 1 3\n4 1 3\n4 1 4\n输出：3 / 2 / 1 / 2 / 3 / 3 / -1", "样例")],
    [("① 按值域区间 [ql, qr] 切分新树 split_range",
      [C(r'''void split_range(int &u, int &v, int l, int r, int ql, int qr) {
    if (!u || ql > r || qr < l) return;
    if (ql <= l && r <= qr) { v = u; u = 0; return; }   // 整棵子树 O(1) 移交
    if (!v) v = new_node();
    int mid = (l + r) >> 1;
    split_range(ls[u], ls[v], l, mid, ql, qr);
    split_range(rs[u], rs[v], mid + 1, r, ql, qr);
    pushup(u);
    pushup(v);
}''', "按值域区间 O(log n) 分裂")],
      [P("单次 <code>split</code> 仅在 <code>[ql, qr]</code> 边界新建 <code>O(log n)</code> 个节点，因此分裂与合并交替进行时，总消耗节点数仍受总新建节点数约束，均摊 <code>O((n + m) log n)</code>。")]),
     ("② 完整可编译程序（含垃圾回收与 long long 计数）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
const int MAXNODE = 5000005;

int rt[MAXN], ls[MAXNODE], rs[MAXNODE], rub[MAXNODE], tot = 0, rtop = 0, seq_cnt = 1;
long long sum[MAXNODE];

int new_node() {
    int u = rtop ? rub[rtop--] : ++tot;
    ls[u] = rs[u] = 0;
    sum[u] = 0;
    return u;
}

void del_node(int u) {
    ls[u] = rs[u] = 0;
    sum[u] = 0;
    rub[++rtop] = u;
}

void pushup(int u) {
    sum[u] = sum[ls[u]] + sum[rs[u]];
}

void update(int &u, int l, int r, int p, long long delta) {
    if (!u) u = new_node();
    sum[u] += delta;
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (p <= mid) update(ls[u], l, mid, p, delta);
    else          update(rs[u], mid + 1, r, p, delta);
}

long long query_sum(int u, int l, int r, int ql, int qr) {
    if (!u || ql > r || qr < l) return 0;
    if (ql <= l && r <= qr) return sum[u];
    int mid = (l + r) >> 1;
    return query_sum(ls[u], l, mid, ql, qr)
         + query_sum(rs[u], mid + 1, r, ql, qr);
}

int kth(int u, int l, int r, long long k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    if (sum[ls[u]] >= k) return kth(ls[u], l, mid, k);
    return kth(rs[u], mid + 1, r, k - sum[ls[u]]);
}

int merge_tree(int u, int v, int l, int r) {
    if (!u || !v) return u | v;
    if (l == r) {
        sum[u] += sum[v];
        del_node(v);
        return u;
    }
    int mid = (l + r) >> 1;
    ls[u] = merge_tree(ls[u], ls[v], l, mid);
    rs[u] = merge_tree(rs[u], rs[v], mid + 1, r);
    pushup(u);
    del_node(v);
    return u;
}

void split_range(int &u, int &v, int l, int r, int ql, int qr) {
    if (!u || ql > r || qr < l) return;
    if (ql <= l && r <= qr) {
        v = u;
        u = 0;
        return;
    }
    if (!v) v = new_node();
    int mid = (l + r) >> 1;
    split_range(ls[u], ls[v], l, mid, ql, qr);
    split_range(rs[u], rs[v], mid + 1, r, ql, qr);
    pushup(u);
    pushup(v);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        long long a;
        cin >> a;
        if (a) update(rt[1], 1, n, i, a);
    }

    while (m--) {
        int op;
        cin >> op;
        if (op == 0) {
            int p, x, y;
            cin >> p >> x >> y;
            ++seq_cnt;
            split_range(rt[p], rt[seq_cnt], 1, n, x, y);
        } else if (op == 1) {
            int p, t;
            cin >> p >> t;
            rt[p] = merge_tree(rt[p], rt[t], 1, n);
            rt[t] = 0;
        } else if (op == 2) {
            int p, q;
            long long x;
            cin >> p >> x >> q;
            update(rt[p], 1, n, q, x);
        } else if (op == 3) {
            int p, x, y;
            cin >> p >> x >> y;
            cout << query_sum(rt[p], 1, n, x, y) << '\n';
        } else {
            int p;
            long long k;
            cin >> p >> k;
            if (sum[rt[p]] < k) cout << -1 << '\n';
            else cout << kth(rt[p], 1, n, k) << '\n';
        }
    }
    return 0;
}''', "洛谷 P5494 线段树分裂完整代码")],
      [P("单点计数经多次追加与合并可能超过 <code>int</code>，<code>sum[]</code> 与 <code>k</code> 均须开 <code>long long</code>。")]),
    ],
    [P("竞赛用法：线段树分裂与「区间排序」（每段有序区间维护一棵权值树，局部排序即拆边界树并合并区间树）结合，可将区间排序压到均摊 <code>O((n + m) log n)</code>。")],
    cover="覆盖：线段树分裂与回收 / 洛谷 P5494",
    tags=["模型：线段树分裂", "均摊 O((n+m) log n)", "坑：long long 计数"],
    think=[
        ("在 P5494 的 split_range 中，如果不小心把 u 全部切空了却没把 u 置 0，会带来什么隐患？",
         "结论：不会立刻算错 sum，但会残留大量 sum == 0 的僵尸节点，既浪费空间又拖慢后续合并。理由：当 ql <= l && r <= qr 时 u 被直接置 0；部分重叠切分后若左右儿子都被切空，u 变成 sum[u] == 0 的空壳节点，后续 merge 碰到空壳不会短路。可以在 pushup(u) 后加一句 if (!ls[u] && !rs[u]) { del_node(u); u = 0; } 顺手回收。常见错路：只回收 merge 节点不清理空壳，反复分裂合并导致内存缓慢泄漏。"),
    ],
))

# ================================================================ 易错、复现、数学补给、自测与挑战
SEC.append(WARN("权值线段树与线段树合并最容易犯的 4 个错", [
    "<b>错 1（节点池开太小）：</b>动态开点节点数是「总修改次数 &times; (ceil(log<sub>2</sub> V) + 1)」，树上差分一次路径是 4 次修改，开 <code>20 * N</code> 必 RE。",
    "<b>错 2（查询时误开点或未判空）：</b><code>query</code> 与 <code>kth</code> 必须按值传 <code>int u</code> 并在首行判 <code>if (!u) return 0;</code>，且 <code>kth</code> 前要检查 <code>cnt[root] &gt;= k</code>。",
    "<b>错 3（负数区间中点向零取整死循环）：</b>值域含负数时用 <code>(l + r) / 2</code> 会在 <code>[-1, 0]</code> 卡死，必须用 <code>l + ((r - l) &gt;&gt; 1)</code> 或整体加偏移量。",
    "<b>错 4（合并后回头查已被破坏的旧子树）：</b>原地复用版 <code>merge</code> 会改写共享子树，树上题目务必在将 <code>rt[u]</code> 并入父节点之前立即统计 <code>u</code> 的答案。",
]))

SEC.append(REPRO(
    "关闭本页，独立手写动态开点权值线段树（<code>update / query_sum / kth</code>）与 <code>merge_tree</code>，对比 <code>std::multiset</code> 对拍 1000 组含负数与重复值的随机操作。",
    "给 P4556 构造一条 10<sup>5</sup> 长度的链并做 10<sup>5</sup> 次不同 z 的路径发放，实测 <code>tot</code> 峰值并与理论公式 <code>4m * 18</code> 对照。",
))

M = MATH("动态开点空间界与线段树合并势能证明", [
    P("<b>空间精确上界：</b>对于值域长度为 V 的线段树，树高 h = ceil(log<sub>2</sub> V) + 1。每次单点修改沿着根到叶仅访问 1 条路径，最多新建 h 个节点。"
      "若有 K 次单点修改，节点总数严格不超过 K &middot; h。每个节点存 <code>ls, rs, val</code> 3 个 int 共 12 字节；当 K = 4 &times; 10<sup>5</sup>, V = 10<sup>5</sup> 时，峰值约 7.2 &times; 10<sup>6</sup> &times; 12 B &approx; 86 MB（含 <code>pos</code> 则 4 个 int 约 115 MB）。"),
    P("<b>势能证明：</b>设每次合并函数 <code>merge(u, v)</code> 的递归调用分为两类：第一类为终止调用（<code>!u || !v</code> 或到达叶节点），第二类为继续向下分叉的内部调用（u, v 均非空且非叶）。"
      "每发生一次 u, v 均非空的调用（含叶节点与内部节点），v 节点就被永久合并进 u，森林中活跃节点数 &Phi; 减少 1；每次终止空短路调用由其父级内部调用产生，数目不超过内部调用数的 2 倍。"
      "因此全过程递归总次数不超过 3 &middot; &Phi;<sub>init</sub> = O(K log V)。"),
])

CHECK = [
    "能独立算出动态开点在不同修改次数与值域下的节点池大小和内存占用（MB）。",
    "能不看笔记写出树上二分 kth，并用两次查询组合算出前驱与后继。",
    "能用势能法讲清为何线段树合并的总时间复杂度是 O(m log V) 而不是 O(nm)。",
    "能写出按值域区间的线段树分裂 split，并说明何时需要节点回收栈。",
]

CH1 = CH(
    "[HNOI2012] 永无乡", "P3224", "省选/NOI-", "https://www.luogu.com.cn/problem/P3224",
    [P("有 n 座岛屿（n &lt;= 10<sup>5</sup>），每座岛有互不相同的重要度排名 p<sub>i</sub>（1..n 的排列）。初始有 m 座无向桥。"
       "接下来 q（q &lt;= 3 &times; 10<sup>5</sup>）次操作：<code>B x y</code> 在 x 与 y 之间修桥合并连通块；"
       "<code>Q x k</code> 询问与 x 连通的所有岛屿中，重要度第 k 小的岛屿原编号（不存在输出 -1）。")],
    sample="输入：\n5 1\n4 3 2 5 1\n1 2\n7\nQ 3 2\nQ 2 1\nB 2 3\nB 1 5\nQ 2 1\nQ 2 4\nQ 2 3\n\n输出：\n-1\n2\n5\n1\n2",
    hint=[
        "连通块的动态合并用并查集；连通块内查第 k 小且支持合并，用动态开点权值线段树合并！",
        "因为重要度排名 1..n 互不相同，只需记录 id_of_rank[p_i] = i，在权值线段树上二分出第 k 小的排名后查表即可得到原岛编号。",
    ],
    idea=[
        "为每座岛 i 建一棵只含 p_i 的动态开点权值线段树 rt[i]，并记录 id_of[p_i] = i，并查集 fa[i] = i。",
        "修桥 B x y 时，先找 rx = find_fa(x), ry = find_fa(y)；若 rx != ry，令 fa[ry] = rx 且 rt[rx] = merge_tree(rt[rx], rt[ry], 1, n)。",
        "查询 Q x k 时，找 rx = find_fa(x)，若 cnt[rt[rx]] < k 输出 -1，否则在 rt[rx] 上树上二分找到第 k 小重要度 rk，输出 id_of[rk]。",
        "总建点数仅 n * log2(n) 约 1.8e6，总时间 O((n + m + q) log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXNODE = 2200005;

int fa[MAXN], rt[MAXN], id_of[MAXN];
int ls[MAXNODE], rs[MAXNODE], cnt[MAXNODE], tot = 0;

int find_fa(int x) {
    return fa[x] == x ? x : fa[x] = find_fa(fa[x]);
}

void update(int &u, int l, int r, int p) {
    if (!u) u = ++tot;
    ++cnt[u];
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (p <= mid) update(ls[u], l, mid, p);
    else          update(rs[u], mid + 1, r, p);
}

int merge_tree(int u, int v, int l, int r) {
    if (!u || !v) return u | v;
    if (l == r) {
        cnt[u] += cnt[v];
        return u;
    }
    int mid = (l + r) >> 1;
    ls[u] = merge_tree(ls[u], ls[v], l, mid);
    rs[u] = merge_tree(rs[u], rs[v], mid + 1, r);
    cnt[u] = cnt[ls[u]] + cnt[rs[u]];
    return u;
}

int kth(int u, int l, int r, int k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    if (cnt[ls[u]] >= k) return kth(ls[u], l, mid, k);
    return kth(rs[u], mid + 1, r, k - cnt[ls[u]]);
}

void unite(int x, int y, int n) {
    int rx = find_fa(x), ry = find_fa(y);
    if (rx == ry) return;
    fa[ry] = rx;
    rt[rx] = merge_tree(rt[rx], rt[ry], 1, n);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        int p;
        cin >> p;
        fa[i] = i;
        id_of[p] = i;
        update(rt[i], 1, n, p);
    }
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        unite(u, v, n);
    }
    int q;
    cin >> q;
    while (q--) {
        char op;
        int x, y;
        cin >> op >> x >> y;
        if (op == 'B') {
            unite(x, y, n);
        } else {
            int rx = find_fa(x);
            if (cnt[rt[rx]] < y) cout << -1 << '\n';
            else cout << id_of[kth(rt[rx], 1, n, y)] << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("if (rx == ry) return;", "修桥两端已在同一连通块时绝不能合并，否则自己合并自己会把计数翻倍！"),
        ("id_of[kth(rt[rx], 1, n, y)]", "题目问的是岛屿原编号而非重要度排名，最后必须通过 id_of 反查。"),
    ],
    pitfalls=[
        "漏判 rx == ry 直接调用 merge_tree(rt[rx], rt[rx])，导致连通块内所有元素计数翻倍，kth 彻底错误。",
        "输出成了重要度排名 p 而不是岛屿编号 id_of[p]。",
    ],
)

CH2 = CH(
    "[POI 2011] ROT-Tree Rotations", "P3521", "省选/NOI-", "https://www.luogu.com.cn/problem/P3521",
    [P("给定一棵有 n（n &lt;= 2 &times; 10<sup>5</sup>）个叶节点的二叉树，叶节点权值为 1..n 的一个排列。按前序递归输入：若读到非零数 x 则是权值为 x 的叶节点，若读到 0 则是非叶节点，紧接着递归输入其左子树和右子树。"
       "你可以任意选择若干非叶节点交换其左右子树，求前序遍历叶节点序列的最小逆序对总数。")],
    sample="输入：\n3\n0\n0\n3\n1\n2\n\n输出：\n1",
    hint=[
        "交换某个非叶节点 u 的左右子树，只会影响「一个在 u 左子树、另一个在 u 右子树」的点对的先后顺序，完全不影响各自子树内部，也不影响 u 子树与外部的相对顺序！",
        "因此每个非叶节点可以独立贪心决策：在合并 u 的左右两棵权值线段树时，顺手算出「不交换产生的跨子树逆序对 c0」和「交换产生的跨子树逆序对 c1」，直接累加 min(c0, c1)！",
    ],
    idea=[
        "考虑权值线段树合并 merge(u, v) 的某层：u 代表原左子树，v 代表原右子树。",
        "不交换时，u 的右半值域（较大值）全部排在 v 的左半值域（较小值）前面，贡献逆序对 1LL * cnt[rs[u]] * cnt[ls[v]]。",
        "交换后 v 在前 u 在后，v 的右半值域全部排在 u 的左半值域前面，贡献逆序对 1LL * cnt[rs[v]] * cnt[ls[u]]。",
        "在一次递归合并中用两个全局变量 c0、c1 累加所有层的跨子树逆序对，合并结束后 ans += min(c0, c1)。全过程仅需 O(n log n) 时间和空间！",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXNODE = 4200005;
int n;
int ls[MAXNODE], rs[MAXNODE], cnt[MAXNODE], tot = 0;
long long ans = 0, c0 = 0, c1 = 0;

void update(int &u, int l, int r, int p) {
    if (!u) u = ++tot;
    ++cnt[u];
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (p <= mid) update(ls[u], l, mid, p);
    else          update(rs[u], mid + 1, r, p);
}

int merge_tree(int u, int v, int l, int r) {
    if (!u || !v) return u | v;
    if (l == r) {
        cnt[u] += cnt[v];
        return u;
    }
    c0 += 1LL * cnt[rs[u]] * cnt[ls[v]];
    c1 += 1LL * cnt[ls[u]] * cnt[rs[v]];
    int mid = (l + r) >> 1;
    ls[u] = merge_tree(ls[u], ls[v], l, mid);
    rs[u] = merge_tree(rs[u], rs[v], mid + 1, r);
    cnt[u] = cnt[ls[u]] + cnt[rs[u]];
    return u;
}

int solve() {
    int x;
    cin >> x;
    if (x != 0) {
        int rt = 0;
        update(rt, 1, n, x);
        return rt;
    }
    int left_rt = solve();
    int right_rt = solve();
    c0 = c1 = 0;
    int rt = merge_tree(left_rt, right_rt, 1, n);
    ans += min(c0, c1);
    return rt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n)) return 0;
    solve();
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("c0 += 1LL * cnt[rs[u]] * cnt[ls[v]];", "必须在递归改写 ls[u]、rs[u] 之前累加跨子树贡献，且强制转 1LL 防溢出。"),
        ("c0 = c1 = 0; ... ans += min(c0, c1);", "因为左右子树交换只影响本层跨子树点对，各非叶节点的决策完全独立，直接取较小值。"),
    ],
    pitfalls=[
        "把 c0/c1 的累加写在了递归 merge 左右儿子之后，此时 ls[u]、rs[u] 已经被合并改写，算出的逆序对完全错乱。",
        "忘记开 long long：最坏逆序对数可达 n*(n-1)/2 约 2 * 10^10，远超 int 范围。",
    ],
)

LESSONS = [LESSON(
    100, "权值线段树、动态开点与线段树合并",
    "把线段树下标从序列切向值域：用动态开点突破 10^9 空间墙，掌握势能 O(m log V) 线段树合并与分裂，并落地树上统计、并查集第 k 小与树上逆序对。",
    80, ["权值线段树", "动态开点", "线段树合并"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 线段树合并 / 分裂", "《算法竞赛进阶指南》· 线段树进阶"],
)]
