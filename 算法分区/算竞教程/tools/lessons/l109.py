# -*- coding: utf-8 -*-
"""第 109 节 · 树套树与动态区间第 k 小"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P("静态主席树无法高效应对单点修改，因为改一个位置会使后续 <code>O(n)</code> 棵前缀树失效。<b>树套树（Tree in Tree）</b>通过「外层按一维划分、每个外层节点挂一棵内层树」把修改范围压到 <code>O(log n)</code>。本节按三类核心嵌套架构依次展开：① <b>线段树套平衡树</b>（全功能二逼平衡树）；② <b>树状数组套动态开点权值线段树</b>（<code>O(log² n)</code> 动态第 k 小）；③ <b>替罪羊树套权值线段树</b>（支持任意位置动态插入）。"))
SEC.append(Q("树套树的本质是二维分治嵌套：外层把区间拆成 O(log n) 个块，内层在每个块里用平衡树或权值线段树回答 O(log n) 级查询，把单次时空控制在 O(log² n) 到 O(log³ n)。"))
SEC.append(DIAG("steps", cap="按题目操作选择四类主流树套树的决策链", items=[
    "查区间排名/前驱/后继 + 单点改 → 线段树套平衡树",
    "纯动态区间第 k 小 / 逆序对 → 树状数组套权值线段树",
    "支持任意位置插入改变下标 → 替罪羊树套权值线段树",
    "区间整体加一个数 + 查第 k 大 → 权值线段树套区间线段树",
]))

# 2. 主题一：树套树 & 线段树套平衡树 · 基础说明卡 INTRO 1
SEC.append(INTRO(
    "树套树与线段树套平衡树：二维嵌套动态结构",
    what=[P("外层建一棵维护序列下标 <code>[1, n]</code> 的普通线段树，每个线段树节点 <code>p</code> 仅保存一个整数根指针 <code>rt[p]</code>，指向一棵维护 <code>a[l..r]</code> 权值集合的内层平衡树（推荐 FHQ-Treap）；所有内层树共享同一套静态节点池。")],
    can=[L([
        "单点修改 <code>a[pos]</code>：沿根到叶删除旧值、插入新值各 <code>⌈log₂n⌉ + 1</code> 次，耗时 <code>O(log² n)</code>；",
        "查询区间 <code>[l, r]</code> 的排名、前驱、后继：汇总 <code>O(log n)</code> 棵内层平衡树答案，单次 <code>O(log² n)</code>；",
        "查询区间第 <code>k</code> 小：外层二分答案 + 调用查排名，单次 <code>O(log³ n)</code>；活跃总节点数守恒为 <code>O(n log n)</code>。",
    ])],
    frame=[
        C(r'''// 外层线段树单点修改骨架：每层内层平衡树删旧插新
void seg_modify(int p, int l, int r, int pos, int old_v, int new_v) {
    treap_del(rt[p], old_v);
    treap_ins(rt[p], new_v);
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (pos <= mid) seg_modify(p << 1, l, mid, pos, old_v, new_v);
    else            seg_modify(p << 1 | 1, mid + 1, r, pos, old_v, new_v);
}''', "外层线段树联动内层平衡树骨架"),
        DIAG("btree", cap="外层区间线段树 [1,4] 的每个节点内部各挂一棵平衡树（或权值线段树）",
             root={
                 "t": "[1,4]→T1",
                 "kids": [
                     {
                         "t": "[1,2]→T2",
                         "kids": [
                             {"t": "[1,1]→{5}"},
                             {"t": "[2,2]→{2}"},
                         ],
                     },
                     {
                         "t": "[3,4]→T3",
                         "kids": [
                             {"t": "[3,3]→{8}"},
                             {"t": "[4,4]→{3}"},
                         ],
                     },
                 ],
             },
             note="每个元素仅在从根到叶子的 ⌈log₂n⌉+1 棵内层树中各出现 1 次，总空间严格 O(n log n)。"),
    ],
    cover="覆盖：线段树套平衡树结构 / 外层嵌套原理图",
    think=[
        ("在「线段树套平衡树」中，为什么单点修改的空间复杂度是 <code>O(n log n)</code>，而「树状数组套动态开点权值线段树」的空间复杂度却是 <code>O((n + m) log² n)</code>？",
         "结论：因为平衡树删除旧值时可以回收或仅维护当前活跃的 <code>n</code> 个元素，而动态开点权值线段树每次修改会在 <code>O(log n)</code> 棵树里各自新开一条 <code>O(log V)</code> 的链。理由：线段树套平衡树中每个数组位置永远只在根到叶子的 <code>O(log n)</code> 棵平衡树里各占 1 个节点，删旧插新后活跃节点总数守恒为 <code>O(n log n)</code>（若加内存回收池，<code>m</code> 次修改零净增空间）；而树状数组套权值线段树每次修改要给 <code>O(log n)</code> 棵权值树各加减 1，若该权值路径未开过点就必须新开 <code>O(log V)</code> 个节点，累积 <code>m</code> 次修改最坏达到 <code>O((n + m) log n log V)</code>。常见错路：按主席树的 25 倍去开树状数组套权值线段树的节点池，结果直接越界 RE。"),
    ],
))

# 3. 主题一：推导卡 DERIVE 1（精简为 2 步）
SEC.append(DERIVE(
    "静态主席树为何改不动单点？不同「外层 × 内层」如何权衡？",
    [P("问题：静态前缀主席树改 1 个位置要改后面 <code>O(n)</code> 棵前缀树。怎样把单点修改波及的树个数压到 <code>O(log n)</code>，并针对不同查询选出最优内层结构？")],
    [("第一步：用树状数组 / 线段树替代朴素前缀和",
      [P("朴素前缀和改 1 点波及 <code>O(n)</code> 项，而树状数组（<code>lowbit</code> 拆解）与线段树把单点修改压缩到 <code>O(log n)</code> 个节点，且仍能用 <code>O(log n)</code> 个节点拼出任意区间。把外层前缀换成树状数组或线段树，每个节点挂内层权值结构，单点修改立刻降为 <code>O(log² n)</code>。")],
      [P("验证：对 <code>n = 5×10⁴</code>，每个元素最多进入 17 棵内层平衡树，总节点仅 <code>8.5×10⁵</code>（不到 25 MB）。")]),
     ("第二步：内层平衡树 vs 内层权值线段树 vs 整体二分",
      [P("内层用平衡树可 O(log² n) 查排名/前驱/后继，但因各平衡树拓扑不同，查第 k 小只能外层二分答案（<code>O(log³ n)</code>）；内层改用共享值域划分的<b>动态开点权值线段树</b>后，可把 <code>O(log n)</code> 棵加树与减树同步向下二分，把动态第 k 小压回严格 <code>O(log² n)</code>。"),
       DIAG("compare", cap="三种动态区间第 k 小主流方案横向对比",
            left=("树套树（在线，O(log²n) ~ O(log³n)）", [
                "线段树套平衡树：全功能（排名/k小/前驱后继），空间 O(n log n)",
                "树状数组套权值线段树：动态第 k 小严格 O(log² n)，空间 O((n+m) log² n)",
                "替罪羊树套权值线段树：额外支持任意位置插入元素",
            ]),
            right=("整体二分（离线，O((n+m) log²n)）", [
                "把所有修改与询问按值域一起分治，只需 1 棵一维树状数组",
                "空间仅 O(n + m)，常数极小，代码极短",
                "致命限制：不支持强制在线加密，且不便直接求前驱后继",
            ]))],
      [P("验证：离线纯动态第 k 小优先整体二分；强制在线或需前驱/后继/动态插点时，树套树是通解。")])],
    [P("结论：树套树选型口诀——查前驱后继选「线段树套平衡树」；在线动态第 k 小选「树状数组套权值线段树」；动态插点选「替罪羊树套权值线段树」；区间加集合选「权值线段树套区间线段树」。")],
    cover="覆盖：树套树设计推导 / 四类嵌套与整体二分选型",
    think=[
        ("线段树套平衡树查第 <code>k</code> 小时，二分的边界 <code>[lo, hi]</code> 应该如何选取？为什么不能用「排名 == k」直接结束二分？",
         "结论：二分边界应取题目值域 <code>[0, 10⁸]</code>（或所有出现值的最小到最大值），且必须求「严格小于 <code>mid</code> 的个数 ≤ <code>k - 1</code> 的最大 <code>mid</code>」，不能见到 <code>rank == k</code> 就返回。理由：区间内可能存在重复元素，也可能某个试探值 <code>mid</code> 根本不在区间内；例如区间 <code>{2, 2, 7}</code> 查第 2 小，值为 <code>2</code>、<code>3</code>、<code>4</code> 时「小于它的个数」分别对应 <code>0</code>、<code>2</code>、<code>2</code>，其中 <code>2</code> 的排名是 1（小于它的有 0 个），而 <code>3</code> 并不在序列里。只有找满足 <code>count(&lt; mid) &lt; k</code> 的最大整数 <code>mid</code>，才能精确锁定第 <code>k</code> 小的实际值 2。常见错路：找到 <code>rank(mid) == k</code> 就直接返回 <code>mid</code>，结果输出了根本不存在于序列里的空档数。"),
    ],
))

# 4. 主题一：主例题 WALK 1（P3380，精简题面与 3 步）
SEC.append(WALK(
    "线段树套平衡树（二逼平衡树）：全功能动态区间维护",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3380" target="_blank" rel="noopener">洛谷 P3380 【模板】树套树（二逼平衡树）</a> <span class="badge diff">省选/NOI-</span> —— 维护长 <code>n ≤ 5×10⁴</code> 序列（值 <code>[0, 10⁸]</code>），在线支持 <code>m ≤ 5×10⁴</code> 次操作：区间查排名、区间第 k 小、单点修改、区间严格前驱与后继（不存在输出 <code>±2147483647</code>）。')],
    [("① 内层 FHQ-Treap 只读查询函数",
      [P("内层 <code>treap_less</code>、<code>treap_pre</code>、<code>treap_nxt</code> 全用非递归 <code>while</code> 循环实现，外层线段树分别求累加和、<code>max</code> 与 <code>min</code>。"),
       C(r'''int treap_less(int u, int k) {
    int res = 0;
    while (u) {
        if (val[u] < k) { res += sz[ls[u]] + 1; u = rs[u]; }
        else u = ls[u];
    }
    return res;
}
int treap_pre(int u, int k) {
    int ans = -INF_VAL;
    while (u) {
        if (val[u] < k) { ans = val[u]; u = rs[u]; }
        else u = ls[u];
    }
    return ans;
}''', "内层只读统计与前驱")],
      [P("只读查询不触发 <code>split/merge</code>，常数比分裂写法快 3 倍以上。")]),
     ("② 二分答案查区间第 k 小与单点改边界",
      [P("第 <code>k</code> 小等价于满足 <code>seg_less(1, 1, n, l, r, mid) &lt; k</code> 的最大整数 <code>mid ∈ [0, 10⁸]</code>；修改时严格只删 1 个 <code>old_v</code> 并同步更新 <code>a[pos] = new_v</code>。"),
       C(r'''int lo = 0, hi = 100000000, ans = 0;
while (lo <= hi) {
    int mid = lo + ((hi - lo) >> 1);
    if (seg_less(1, 1, n, l, r, mid) < k) { ans = mid; lo = mid + 1; }
    else hi = mid - 1;
}''', "二分查找区间第 k 小")],
      [P("用 <code>lo + ((hi - lo) &gt;&gt; 1)</code> 防大边界相加溢出；若允许负数只需下调 <code>lo</code>。")]),
     ("③ 完整可编译程序（P3380）",
      [P("汇总建树、单点修改与五类查询，<code>n, m = 5×10⁴</code> 开 <code>2×10⁶</code> 节点约占 40 MB。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 50005;
const int MAXNODE = 2000005;
const int INF_VAL = 2147483647;

int n, m, tot;
int a[MAXN], rt[MAXN << 2];
int ls[MAXNODE], rs[MAXNODE], val[MAXNODE], sz[MAXNODE];
unsigned int pri[MAXNODE];
mt19937 rng(2026075);

inline void pushup(int u) { sz[u] = sz[ls[u]] + sz[rs[u]] + 1; }

int new_node(int v) {
    int u = ++tot;
    val[u] = v; pri[u] = rng(); sz[u] = 1;
    ls[u] = rs[u] = 0;
    return u;
}

void split(int u, int k, int &x, int &y) {
    if (!u) { x = y = 0; return; }
    if (val[u] <= k) {
        x = u;
        split(rs[u], k, rs[u], y);
        pushup(x);
    } else {
        y = u;
        split(ls[u], k, x, ls[u]);
        pushup(y);
    }
}

int merge_tree(int x, int y) {
    if (!x || !y) return x | y;
    if (pri[x] < pri[y]) {
        rs[x] = merge_tree(rs[x], y);
        pushup(x);
        return x;
    } else {
        ls[y] = merge_tree(x, ls[y]);
        pushup(y);
        return y;
    }
}

void treap_ins(int &root, int v) {
    int x, y;
    split(root, v, x, y);
    root = merge_tree(merge_tree(x, new_node(v)), y);
}

void treap_del(int &root, int v) {
    int x, y, z;
    split(root, v, x, z);
    split(x, v - 1, x, y);
    if (y) y = merge_tree(ls[y], rs[y]);
    root = merge_tree(merge_tree(x, y), z);
}

int treap_less(int u, int k) {
    int res = 0;
    while (u) {
        if (val[u] < k) { res += sz[ls[u]] + 1; u = rs[u]; }
        else u = ls[u];
    }
    return res;
}

int treap_pre(int u, int k) {
    int ans = -INF_VAL;
    while (u) {
        if (val[u] < k) { ans = val[u]; u = rs[u]; }
        else u = ls[u];
    }
    return ans;
}

int treap_nxt(int u, int k) {
    int ans = INF_VAL;
    while (u) {
        if (val[u] > k) { ans = val[u]; u = ls[u]; }
        else u = rs[u];
    }
    return ans;
}

void build(int p, int l, int r) {
    for (int i = l; i <= r; ++i) treap_ins(rt[p], a[i]);
    if (l == r) return;
    int mid = (l + r) >> 1;
    build(p << 1, l, mid);
    build(p << 1 | 1, mid + 1, r);
}

void seg_modify(int p, int l, int r, int pos, int old_v, int new_v) {
    treap_del(rt[p], old_v);
    treap_ins(rt[p], new_v);
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (pos <= mid) seg_modify(p << 1, l, mid, pos, old_v, new_v);
    else seg_modify(p << 1 | 1, mid + 1, r, pos, old_v, new_v);
}

int seg_less(int p, int l, int r, int ql, int qr, int k) {
    if (ql <= l && r <= qr) return treap_less(rt[p], k);
    int mid = (l + r) >> 1, res = 0;
    if (ql <= mid) res += seg_less(p << 1, l, mid, ql, qr, k);
    if (qr > mid) res += seg_less(p << 1 | 1, mid + 1, r, ql, qr, k);
    return res;
}

int seg_pre(int p, int l, int r, int ql, int qr, int k) {
    if (ql <= l && r <= qr) return treap_pre(rt[p], k);
    int mid = (l + r) >> 1, res = -INF_VAL;
    if (ql <= mid) res = max(res, seg_pre(p << 1, l, mid, ql, qr, k));
    if (qr > mid) res = max(res, seg_pre(p << 1 | 1, mid + 1, r, ql, qr, k));
    return res;
}

int seg_nxt(int p, int l, int r, int ql, int qr, int k) {
    if (ql <= l && r <= qr) return treap_nxt(rt[p], k);
    int mid = (l + r) >> 1, res = INF_VAL;
    if (ql <= mid) res = min(res, seg_nxt(p << 1, l, mid, ql, qr, k));
    if (qr > mid) res = min(res, seg_nxt(p << 1 | 1, mid + 1, r, ql, qr, k));
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    build(1, 1, n);
    while (m--) {
        int op;
        cin >> op;
        if (op == 1) {
            int l, r, k;
            cin >> l >> r >> k;
            cout << seg_less(1, 1, n, l, r, k) + 1 << '\n';
        } else if (op == 2) {
            int l, r, k;
            cin >> l >> r >> k;
            int lo = 0, hi = 100000000, ans = 0;
            while (lo <= hi) {
                int mid = lo + ((hi - lo) >> 1);
                if (seg_less(1, 1, n, l, r, mid) < k) {
                    ans = mid;
                    lo = mid + 1;
                } else {
                    hi = mid - 1;
                }
            }
            cout << ans << '\n';
        } else if (op == 3) {
            int pos, k;
            cin >> pos >> k;
            if (a[pos] != k) {
                seg_modify(1, 1, n, pos, a[pos], k);
                a[pos] = k;
            }
        } else if (op == 4) {
            int l, r, k;
            cin >> l >> r >> k;
            cout << seg_pre(1, 1, n, l, r, k) << '\n';
        } else {
            int l, r, k;
            cin >> l >> r >> k;
            cout << seg_nxt(1, 1, n, l, r, k) << '\n';
        }
    }
    return 0;
}''', "洛谷 P3380 完整代码")],
      [P("单点修改前若 <code>a[pos] == k</code> 可直接跳过，减少无效删插。")])],
    [P("竞赛用法：动态区间同时要求前驱、后继、排名、第 k 小，首选线段树套 FHQ-Treap（易加回收栈锁定空间）。")],
    cover="覆盖：线段树套平衡树 / 洛谷 P3380",
    tags=["模型：线段树套平衡树", "O(m log³ n)", "坑：二分第k小边界"],
    think=[
        ("在 P3380 的操作 2 中，如果每次修改节点不断 <code>++tot</code> 而不回收已删除的节点，当 <code>n = 5×10⁴, m = 5×10⁴</code> 时需要多少节点？什么时候必须加回收栈？",
         "结论：建树需约 <code>n × 17 ≈ 8.5×10⁵</code> 个节点，<code>m</code> 次全为修改最多再增 <code>5×10⁴ × 17 ≈ 8.5×10⁵</code> 个节点，合计约 <code>1.7×10⁶</code>，开 <code>2×10⁶</code> 节点完全足够；但若 <code>m</code> 达到 <code>2×10⁵</code> 以上或空间卡 64MB，就必须加垃圾回收栈。理由：<code>treap_del</code> 每次弹出的孤立节点编号 <code>y</code> 只要顺手压进 <code>rubbish[++rtop] = y</code>，<code>new_node</code> 优先从 <code>rubbish</code> 取编号，就能让总节点数永远锁定在建树时的 <code>O(n log n)</code>。常见错路：既不回收又把 <code>MAXNODE</code> 按 <code>n × 4</code> 乱开，修改几千次就 RE。"),
    ],
))

# 5. 主题二：树状数组套动态开点权值线段树 · 基础说明卡 INTRO 2 + 落地卡 WALK 2
SEC.append(INTRO(
    "树状数组套权值线段树（带修主席树）：O(log² n) 动态第 k 小",
    what=[P("外层用树状数组按 <code>lowbit</code> 维护前缀分块，每个树状数组节点 <code>rt[i]</code> 是一棵动态开点权值线段树的根，维护管辖区间 <code>(i - lowbit(i), i]</code> 内的权值频次，各棵内层树彼此独立、原地修改。")],
    can=[L([
        "单点修改与在线动态区间第 <code>k</code> 小均严格 <code>O(log n log V)</code>，比线段树套平衡树少一个 log；",
        "树状数组平均只访问 <code>(log₂n)/2</code> 个节点，常数极低；同样适用于动态逆序对与树上带修路径第 <code>k</code> 小；",
        "空间最坏 <code>O((n + m) log n log V)</code>（静态初值若单独建主席树可省一半空间）。",
    ])],
    frame=[
        C(r'''void bit_add(int idx, int val_id, int delta) {
    for (int i = idx; i <= n; i += i & -i)
        seg_add(rt[i], 1, len, val_id, delta);
}''', "外层树状数组驱动内层原地修改 O(log² n)"),
    ],
    cover="覆盖：带修主席树原理 / bit_add 骨架",
    think=[
        ("既然叫「树状数组套主席树」，为什么实际代码里 <code>seg_add</code> 是原地修改 <code>cnt[u] += delta</code> 而不是路径复制？",
         "结论：因为动态第 k 小不需要查询历史版本，树状数组每个下标 <code>i</code> 只需要维护当前时刻 <code>(i - lowbit(i), i]</code> 的最新权值树，原地修改既正确又省空间。理由：这里借用的是主席树的「动态开点权值线段树 + 多根同步二分」思想，而非可持久化版本共享；树状数组各节点 <code>rt[i]</code> 之间完全独立、没有共享子树，因此可以直接原地增减 <code>cnt[u]</code>。常见错路：照搬主席树的路径复制写法给每次 <code>bit_add</code> 都强行新开节点，导致内存凭空暴涨数倍。"),
    ],
))

SEC.append(WALK(
    "用法 · 树状数组套权值线段树：O(log² n) 动态区间第 k 小",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2617" target="_blank" rel="noopener">洛谷 P2617 Dynamic Rankings</a> <span class="badge diff">省选/NOI-</span> —— 长 <code>n ≤ 10⁵</code> 的序列与 <code>m ≤ 10⁵</code> 次操作：<code>Q l r k</code> 查区间第 <code>k</code> 小，<code>C x y</code> 将 <code>a[x]</code> 改为 <code>y</code>。')],
    [("① 收集加树与减树根组，同步向下二分",
      [P("把初始值与全部修改值离线离散化到 <code>[1, len]</code>（若强制在线则直接在 <code>[0, 10⁹]</code> 动态开点）。查询时分别沿 <code>r</code> 与 <code>l - 1</code> 收集 <code>add_p[]</code>、<code>sub_p[]</code> 两组根指针，每层汇总左儿子差分决定整体跳左或跳右。"),
       C(r'''int query_kth(int l, int r, int k) {
    int c1 = 0, c2 = 0;
    for (int i = r; i > 0; i -= i & -i) add_p[c1++] = rt[i];
    for (int i = l - 1; i > 0; i -= i & -i) sub_p[c2++] = rt[i];
    int L = 1, R = len;
    while (L < R) {
        int mid = (L + R) >> 1, left_cnt = 0;
        for (int i = 0; i < c1; ++i) left_cnt += cnt[ls[add_p[i]]];
        for (int i = 0; i < c2; ++i) left_cnt -= cnt[ls[sub_p[i]]];
        if (k <= left_cnt) {
            for (int i = 0; i < c1; ++i) add_p[i] = ls[add_p[i]];
            for (int i = 0; i < c2; ++i) sub_p[i] = ls[sub_p[i]];
            R = mid;
        } else {
            k -= left_cnt;
            for (int i = 0; i < c1; ++i) add_p[i] = rs[add_p[i]];
            for (int i = 0; i < c2; ++i) sub_p[i] = rs[sub_p[i]];
            L = mid + 1;
        }
    }
    return L;
}''', "多根同步二分 O(log² n)"),
       DIAG("flow", cap="树状数组套权值线段树同步跳指针查询流程", items=[
           "沿 r 与 l-1 反复减去 lowbit，收集加树组 add_p[] 与减树组 sub_p[]",
           {"c": "left_cnt = sum(cnt[ls[add_p]]) - sum(cnt[ls[sub_p]]);", "t": "汇总区间 [l, r] 左半值域元素总数"},
           {"q": "k <= left_cnt ？", "yes": "全部指针同步跳左儿子，R = mid", "no": "k -= left_cnt，全部指针同步跳右儿子，L = mid + 1"},
           "重复直到 L == R，还原输出离散化原值 b[L]",
       ])],
      [P("每层仅遍历 ≤ <code>2 log₂n</code> 个指针，严格省去外层二分答案的一个 log。")]),
     ("② 完整可编译程序（P2617）",
      [P("节点池开 <code>2.8×10⁷</code>（约 336 MB，满足 512 MB 限制）；若把初始数组先建成 1 套静态主席树，空间还能再压一半。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXM = 28000005;

struct Op {
    char type;
    int l, r, k;
} ops[MAXN];

int n, m, len, tot;
int a[MAXN], b[MAXN * 2], rt[MAXN];
int ls[MAXM], rs[MAXM], cnt[MAXM];
int add_p[30], sub_p[30];

void seg_add(int &u, int l, int r, int pos, int delta) {
    if (!u) u = ++tot;
    cnt[u] += delta;
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (pos <= mid) seg_add(ls[u], l, mid, pos, delta);
    else seg_add(rs[u], mid + 1, r, pos, delta);
}

void bit_add(int idx, int val_id, int delta) {
    for (int i = idx; i <= n; i += i & -i) {
        seg_add(rt[i], 1, len, val_id, delta);
    }
}

int query_kth(int l, int r, int k) {
    int c1 = 0, c2 = 0;
    for (int i = r; i > 0; i -= i & -i) add_p[c1++] = rt[i];
    for (int i = l - 1; i > 0; i -= i & -i) sub_p[c2++] = rt[i];
    int L = 1, R = len;
    while (L < R) {
        int mid = (L + R) >> 1;
        int left_cnt = 0;
        for (int i = 0; i < c1; ++i) left_cnt += cnt[ls[add_p[i]]];
        for (int i = 0; i < c2; ++i) left_cnt -= cnt[ls[sub_p[i]]];
        if (k <= left_cnt) {
            for (int i = 0; i < c1; ++i) add_p[i] = ls[add_p[i]];
            for (int i = 0; i < c2; ++i) sub_p[i] = ls[sub_p[i]];
            R = mid;
        } else {
            k -= left_cnt;
            for (int i = 0; i < c1; ++i) add_p[i] = rs[add_p[i]];
            for (int i = 0; i < c2; ++i) sub_p[i] = rs[sub_p[i]];
            L = mid + 1;
        }
    }
    return L;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    int bcnt = 0;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        b[++bcnt] = a[i];
    }
    for (int i = 1; i <= m; ++i) {
        cin >> ops[i].type;
        if (ops[i].type == 'Q') {
            cin >> ops[i].l >> ops[i].r >> ops[i].k;
        } else {
            cin >> ops[i].l >> ops[i].r;
            b[++bcnt] = ops[i].r;
        }
    }
    sort(b + 1, b + bcnt + 1);
    len = (int)(unique(b + 1, b + bcnt + 1) - (b + 1));
    for (int i = 1; i <= n; ++i) {
        int id = (int)(lower_bound(b + 1, b + len + 1, a[i]) - b);
        bit_add(i, id, 1);
    }
    for (int i = 1; i <= m; ++i) {
        if (ops[i].type == 'Q') {
            int id = query_kth(ops[i].l, ops[i].r, ops[i].k);
            cout << b[id] << '\n';
        } else {
            int pos = ops[i].l, new_v = ops[i].r;
            int old_id = (int)(lower_bound(b + 1, b + len + 1, a[pos]) - b);
            int new_id = (int)(lower_bound(b + 1, b + len + 1, new_v) - b);
            if (old_id != new_id) {
                bit_add(pos, old_id, -1);
                bit_add(pos, new_id, 1);
                a[pos] = new_v;
            }
        }
    }
    return 0;
}''', "洛谷 P2617 完整代码")],
      [P("单点修改严格调用先 <code>-1</code> 再 <code>+1</code>，并同步更新 <code>a[pos] = new_v</code>。")])],
    [P("竞赛用法：「在线带修二维偏序 / 动态第 k 小 / 树上带修路径第 k 小（DFS 序区间加单点查）」的黄金模板。")],
    cover="覆盖：树状数组套权值线段树 / 洛谷 P2617",
    tags=["模型：带修主席树", "O((n+m) log² n)", "坑：千万级节点池"],
))

# 6. 主题三：替罪羊树套权值线段树 · 基础说明卡 INTRO 3 + 落地卡 WALK 3
SEC.append(INTRO(
    "替罪羊树套权值线段树：支持任意位置插入的动态第 k 小",
    what=[P("当序列支持「在任意下标前插入新元素」时，固定下标的线段树与树状数组失效；把外层换成按子树大小索引的<b>替罪羊树（无旋转）</b>，每个外层节点挂一棵覆盖其整棵子树的动态开点权值线段树。")],
    can=[L([
        "外层绝不旋转：避免 Splay/Treap 一次旋转导致两棵重型内层树 <code>O(n log V)</code> 重构的灾难；",
        "插入、修改与区间第 <code>k</code> 小均摊 <code>O(log n log V)</code>；",
        "拍扁失衡子树前通过 <code>recycle_seg</code> 回收内层节点进垃圾栈 <code>pool[]</code>，防止反复重构 MLE。",
    ])],
    frame=[
        C(r'''void recycle_seg(int &u) {
    if (!u) return;
    recycle_seg(sls[u]); recycle_seg(srs[u]);
    scnt[u] = 0; pool[++ptop] = u; u = 0;
}''', "重构前回收内层权值线段树节点"),
    ],
    cover="覆盖：平衡树套重型结构选型 / 内存回收骨架",
))

SEC.append(WALK(
    "用法 · 平衡树套线段树（替罪羊树套权值线段树）：支持任意位置插入的动态第 k 小",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4278" target="_blank" rel="noopener">洛谷 P4278 带插入区间 K 小值</a> <span class="badge diff">省选/NOI-</span> —— 初始序列（值域 <code>[0, 70000]</code>），强制在线异或解密支持任意位置插入 <code>I x v</code>、单点修改 <code>M x v</code> 与查询区间第 <code>k</code> 小 <code>Q x y k</code>。')],
    [("① 拆分 [l, r] 为完整权值子树根 + 散点数组",
      [P("沿外层替罪羊树按子树大小拆解 <code>[l, r]</code>：完全包含的子树直接收集 <code>sgt[u]</code> 到 <code>trees[]</code>，路径上落入区间的单点值收集到 <code>pts[]</code>；随后在值域 <code>[0, 70000]</code> 同步二分，合并统计两类计数。"),
       C(r'''void collect(int u, int l, int r) {
    if (!u) return;
    if (l == 1 && r == sz[u]) { trees[tcnt++] = sgt[u]; return; }
    int lsz = sz[ls[u]];
    if (l <= lsz + 1 && lsz + 1 <= r) pts[pcnt++] = val[u];
    if (l <= lsz) collect(ls[u], l, min(r, lsz));
    if (r > lsz + 1) collect(rs[u], max(1, l - lsz - 1), r - lsz - 1);
}''', "拆解 O(log n) 棵权值树与散点")],
      [P("二分中统计散点时必须写 <code>pts[i] &gt;= L &amp;&amp; pts[i] &lt;= mid</code>，把已被排除在左边界 <code>L</code> 外的散点过滤掉。")]),
     ("② 完整可编译程序（P4278）",
      [P("插入时回溯记录最高失衡点 <code>bad_ptr</code>，拍扁前逐一调用 <code>recycle_seg</code> 回收内存池，再二分重建。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 70005;
const int MAXV = 70000;
const int MAXS = 14000005;
const double ALPHA = 0.75;

int n, q, root, ttot;
int ls[MAXN], rs[MAXN], sz[MAXN], val[MAXN], sgt[MAXN];

int stot, ptop;
int sls[MAXS], srs[MAXS], scnt[MAXS], pool[MAXS];

int flat_nodes[MAXN], fcnt;
int trees[200], tcnt, pts[200], pcnt;
int *bad_ptr;

inline int new_seg() {
    if (ptop) return pool[ptop--];
    return ++stot;
}

void recycle_seg(int &u) {
    if (!u) return;
    recycle_seg(sls[u]);
    recycle_seg(srs[u]);
    scnt[u] = 0;
    pool[++ptop] = u;
    u = 0;
}

void seg_add(int &u, int l, int r, int pos, int delta) {
    if (!u) u = new_seg();
    scnt[u] += delta;
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (pos <= mid) seg_add(sls[u], l, mid, pos, delta);
    else seg_add(srs[u], mid + 1, r, pos, delta);
}

void flatten(int u) {
    if (!u) return;
    flatten(ls[u]);
    recycle_seg(sgt[u]);
    flat_nodes[++fcnt] = u;
    flatten(rs[u]);
}

int rebuild(int l, int r) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = flat_nodes[mid];
    sgt[u] = 0;
    for (int i = l; i <= r; ++i) {
        seg_add(sgt[u], 0, MAXV, val[flat_nodes[i]], 1);
    }
    ls[u] = rebuild(l, mid - 1);
    rs[u] = rebuild(mid + 1, r);
    sz[u] = r - l + 1;
    return u;
}

void insert_node(int &u, int k, int v) {
    if (!u) {
        u = ++ttot;
        val[u] = v; sz[u] = 1;
        ls[u] = rs[u] = sgt[u] = 0;
        seg_add(sgt[u], 0, MAXV, v, 1);
        return;
    }
    seg_add(sgt[u], 0, MAXV, v, 1);
    int lsz = sz[ls[u]];
    if (k <= lsz + 1) insert_node(ls[u], k, v);
    else insert_node(rs[u], k - lsz - 1, v);
    sz[u] = sz[ls[u]] + sz[rs[u]] + 1;
    if (max(sz[ls[u]], sz[rs[u]]) > ALPHA * sz[u] + 3) {
        bad_ptr = &u;
    }
}

int modify_node(int u, int k, int new_v) {
    int lsz = sz[ls[u]], old_v;
    if (k == lsz + 1) {
        old_v = val[u];
        val[u] = new_v;
    } else if (k <= lsz) {
        old_v = modify_node(ls[u], k, new_v);
    } else {
        old_v = modify_node(rs[u], k - lsz - 1, new_v);
    }
    if (old_v != new_v) {
        seg_add(sgt[u], 0, MAXV, old_v, -1);
        seg_add(sgt[u], 0, MAXV, new_v, 1);
    }
    return old_v;
}

void collect(int u, int l, int r) {
    if (!u) return;
    if (l == 1 && r == sz[u]) {
        trees[tcnt++] = sgt[u];
        return;
    }
    int lsz = sz[ls[u]];
    if (l <= lsz + 1 && lsz + 1 <= r) pts[pcnt++] = val[u];
    if (l <= lsz) collect(ls[u], l, min(r, lsz));
    if (r > lsz + 1) collect(rs[u], max(1, l - lsz - 1), r - lsz - 1);
}

int query_kth(int l, int r, int k) {
    tcnt = pcnt = 0;
    collect(root, l, r);
    int L = 0, R = MAXV;
    while (L < R) {
        int mid = (L + R) >> 1, left_cnt = 0;
        for (int i = 0; i < tcnt; ++i) left_cnt += scnt[sls[trees[i]]];
        for (int i = 0; i < pcnt; ++i)
            if (pts[i] >= L && pts[i] <= mid) ++left_cnt;
        if (k <= left_cnt) {
            for (int i = 0; i < tcnt; ++i) trees[i] = sls[trees[i]];
            R = mid;
        } else {
            k -= left_cnt;
            for (int i = 0; i < tcnt; ++i) trees[i] = srs[trees[i]];
            L = mid + 1;
        }
    }
    return L;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) {
        ++ttot;
        cin >> val[ttot];
        flat_nodes[i] = ttot;
    }
    fcnt = n;
    root = rebuild(1, n);
    cin >> q;
    int last_ans = 0;
    while (q--) {
        char op;
        cin >> op;
        if (op == 'Q') {
            int x, y, k;
            cin >> x >> y >> k;
            x ^= last_ans; y ^= last_ans; k ^= last_ans;
            last_ans = query_kth(x, y, k);
            cout << last_ans << '\n';
        } else if (op == 'M') {
            int x, v;
            cin >> x >> v;
            x ^= last_ans; v ^= last_ans;
            modify_node(root, x, v);
        } else if (op == 'I') {
            int x, v;
            cin >> x >> v;
            x ^= last_ans; v ^= last_ans;
            bad_ptr = nullptr;
            insert_node(root, x, v);
            if (bad_ptr) {
                fcnt = 0;
                flatten(*bad_ptr);
                *bad_ptr = rebuild(1, fcnt);
            }
        }
    }
    return 0;
}''', "洛谷 P4278 完整代码")],
      [P("外层替罪羊树 + 内层回收池保证在多次强制在线动态插入后依然时空双稳。")])],
    [P("竞赛用法：凡需在平衡树节点挂重型内层结构（权值线段树、01-Trie、凸包、KD-Tree），外层一律选无旋转的替罪羊树。")],
    cover="覆盖：平衡树套线段树 / 洛谷 P4278",
    tags=["模型：替罪羊树套线段树", "O(q log² n)", "坑：重构必须回收内存"],
    think=[
        ("在 P4278 的 <code>query_kth</code> 中，判断散点 <code>pts[i]</code> 是否落入左半值域时，如果只写 <code>if (pts[i] &lt;= mid)</code> 而漏掉 <code>pts[i] &gt;= L</code>，会发生什么？",
         "结论：一旦查询向右半值域走过一步，之后所有本已被排除在更小值域里的散点都会被重复统计进 <code>left_cnt</code>，导致答案严重偏小。理由：内层权值线段树指针 <code>trees[i]</code> 跳向右儿子后自然只统计 <code>[L, mid]</code> 内的频次，但散点数组 <code>pts[]</code> 并没有随每次跳转删除元素；所以当 <code>L</code> 变大后，原本小于 <code>L</code> 的散点依然满足 <code>pts[i] &lt;= mid</code>，必须同时约束 <code>L &lt;= pts[i] &lt;= mid</code>。常见错路：只测单调向左走的样例完全通过，遇到右走几层的查询立即 WA。"),
    ],
))

# 6. 易错与动手复现
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（空间倍数照抄单层线段树）：</b>树状数组套权值线段树与权值线段树套区间线段树的空间都是 <code>O(m log² n)</code>，必须按操作次数乘 <code>log² n</code> 精算字节数，必要时使用垃圾回收栈或 32 位整型。",
    "<b>错 2（修改操作忘记同步更新原数组 a[pos]）：</b>线段树套平衡树和带修主席树在删旧值、插新值后，若忘了写 <code>a[pos] = new_v</code>，第二次修改同一位置时就会删错旧值，导致内部计数永久错乱。",
    "<b>错 3（二分第 k 小的判据与重复值混淆）：</b>必须求「严格小于 <code>mid</code> 的个数 <code>&lt; k</code>」的最大 <code>mid</code>；若写成「小于等于 <code>mid</code> 的个数 <code>&gt;= k</code>」则要反过来找最小 <code>mid</code>，二者绝不能混写。",
    "<b>错 4（权值套区间或区间套权值分不清维度）：</b>遇到「给区间 <code>[l, r]</code> 每个位置集合都加入一个数 <code>c</code>」时，区间更新必须放内层（区间线段树支持区间加），权值查询放外层（外层直接按值域二分，单次 <code>O(log² n)</code>）。",
]))

SEC.append(REPRO(
    "独立实现 P2617（树状数组套权值线段树）并写一份 <code>O(mn log n)</code> 暴力排序程序对拍 500 组，刻意包含同一位置连续修改多次、全部元素相等、<code>k = 1</code> 与 <code>k = r - l + 1</code> 等极端场景。",
    "对比 P3380（<code>O(log³ n)</code> 二分答案）与 P2617（<code>O(log² n)</code> 多根同步跳）在 <code>n = m = 5×10⁴</code> 随机数据下的运行时间差距，体会少一个 log 的实际加速效果。",
))

# 7. 数学补给
M = MATH("树套树时间与空间的精算模型", [
    T(["树套树类型", "修改时间", "查询时间", "空间复杂度"], [
        ["线段树套平衡树（P3380）", "O(log² n)", "排名/前驱 O(log² n)，第 k 小 O(log³ n)", "O(n log n)（带回收）"],
        ["树状数组套权值线段树（P2617）", "O(log n log V)", "O(log n log V)", "O((n + m) log n log V)"],
        ["替罪羊树套权值线段树（P4278）", "均摊 O(log n log V)", "O(log n log V)", "O(n log n log V)（带回收）"],
        ["权值线段树套区间线段树（P3332）", "O(log V log n)", "O(log V log n)", "O(m log V log n)"],
    ]),
    P("注意树状数组外层的常数极低：虽然树状数组上界是 <code>⌊log₂n⌋ + 1</code> 个节点，但在均匀随机下标下，每次 <code>i -= lowbit(i)</code> 平均只经过 <code>(log₂n) / 2</code> 个节点（<code>n = 10⁵</code> 时平均仅 8~9 棵内层树），这就是为什么树状数组套权值线段树在实际评测中远比线段树套线段树快得多。"),
])

# 8. 自测清单
CHECK = [
    "能根据题目是否需要前驱/后继、区间加集合、任意位置插入，在四类树套树中选出最优架构。",
    "能独立写出线段树套 FHQ-Treap（P3380）与树状数组套动态开点权值线段树（P2617）。",
    "能讲清为何「平衡树套重型结构」外层必须使用无旋转的替罪羊树，以及内存回收的必要性。",
    "能用「标记永久化」编写权值线段树套区间线段树，避免动态开点下传标记带来的双倍节点开销。",
]

# 9. 挑战题 1：P3157 [CQOI2011] 动态逆序对
CH1 = CH(
    "[CQOI2011] 动态逆序对", "P3157", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P3157",
    [P("给定 <code>1..n</code> 的一个排列 <code>a[1..n]</code>（<code>n ≤ 10⁵, m ≤ 5×10⁴</code>），接下来依次删除 <code>m</code> 个给定的元素。请在每次删除操作<b>之前</b>，输出当前序列的逆序对总数。")],
    sample="输入：\n5 4\n1\n5\n3\n4\n2\n5\n1\n4\n2\n\n输出：\n5\n2\n2\n1",
    hint=[
        "删除位置 <code>p</code> 上值为 <code>v</code> 的元素时，全局逆序对总数恰好减少多少？",
        "减少量 = 「下标在 <code>[1, p-1]</code> 中值 <code>&gt; v</code> 的存活元素个数」+「下标在 <code>[p+1, n]</code> 中值 <code>&lt; v</code> 的存活元素个数」，这正是典型的二维动态数点！",
    ],
    idea=[
        "先用普通树状数组在 <code>O(n log n)</code> 内算出初始排列的逆序对总数 <code>ans</code>，同时把所有元素插入「树状数组套动态开点权值线段树」（值域 <code>[1, n]</code>）。",
        "每次要求删除数值 <code>v</code>（通过 <code>pos[v]</code> 立刻定位下标 <code>p</code>）：先输出当前 <code>ans</code>，再查询：① 下标 <code>[1, p-1]</code> 内值域 <code>[v+1, n]</code> 的个数；② 下标 <code>[p+1, n]</code> 内值域 <code>[1, v-1]</code> 的个数。",
        "将 <code>ans</code> 减去上述两者之和，然后调用 <code>bit_add(p, v, -1)</code> 将该元素从树套树中彻底删除。",
        "单次查询与删除均 <code>O(log² n)</code>，总时间 <code>O((n + m) log² n)</code>（注意逆序对总数可达 <code>n(n-1)/2 ≈ 5×10⁹</code>，必须开 <code>long long</code>！）。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXM = 20000005;

int n, m, tot;
int a[MAXN], pos[MAXN], rt[MAXN];
int ls[MAXM], rs[MAXM], cnt[MAXM];
int init_bit[MAXN];

void init_add(int i) {
    for (; i <= n; i += i & -i) ++init_bit[i];
}
int init_sum(int i) {
    int s = 0;
    for (; i > 0; i -= i & -i) s += init_bit[i];
    return s;
}

void seg_add(int &u, int l, int r, int p, int d) {
    if (!u) u = ++tot;
    cnt[u] += d;
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (p <= mid) seg_add(ls[u], l, mid, p, d);
    else seg_add(rs[u], mid + 1, r, p, d);
}

int seg_query(int u, int l, int r, int ql, int qr) {
    if (!u || ql > qr) return 0;
    if (ql <= l && r <= qr) return cnt[u];
    int mid = (l + r) >> 1, res = 0;
    if (ql <= mid) res += seg_query(ls[u], l, mid, ql, qr);
    if (qr > mid) res += seg_query(rs[u], mid + 1, r, ql, qr);
    return res;
}

void bit_add(int idx, int v, int d) {
    for (int i = idx; i <= n; i += i & -i) seg_add(rt[i], 1, n, v, d);
}

int bit_query(int l, int r, int vl, int vr) {
    if (l > r || vl > vr) return 0;
    int res = 0;
    for (int i = r; i > 0; i -= i & -i) res += seg_query(rt[i], 1, n, vl, vr);
    for (int i = l - 1; i > 0; i -= i & -i) res -= seg_query(rt[i], 1, n, vl, vr);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    long long ans = 0;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        pos[a[i]] = i;
        ans += (i - 1) - init_sum(a[i]);
        init_add(a[i]);
        bit_add(i, a[i], 1);
    }
    for (int i = 1; i <= m; ++i) {
        int v;
        cin >> v;
        cout << ans << '\n';
        int p = pos[v];
        ans -= bit_query(1, p - 1, v + 1, n);
        ans -= bit_query(p + 1, n, 1, v - 1);
        bit_add(p, v, -1);
    }
    return 0;
}''',
    explain=[
        ("ans += (i - 1) - init_sum(a[i]);", "用一维树状数组快速求初始逆序对总数，顺便完成树套树初始化"),
        ("bit_query(1, p - 1, v + 1, n)", "统计位置 p 左侧仍然存活且数值大于 v 的元素个数"),
        ("bit_query(p + 1, n, 1, v - 1)", "统计位置 p 右侧仍然存活且数值小于 v 的元素个数"),
    ],
    pitfalls=[
        "题目要求输出每次删除<b>之前</b>的逆序对数，如果先减再输出会整体错位 1 行。",
        "逆序对总数最高约 <code>5×10⁹</code>，<code>ans</code> 必须用 <code>long long</code>；此外 <code>bit_query</code> 里一定要判 <code>l &gt; r || vl &gt; vr</code> 防止空区间越界。",
    ],
)

# 10. 挑战题 2：P3332 [ZJOI2013] K大数查询（权值线段树套区间线段树 + 标记永久化）
CH2 = CH(
    "[ZJOI2013] K大数查询（权值线段树套区间线段树）", "P3332", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P3332",
    [P("有 <code>n</code> 个初始为空的可重集（编号 <code>1..n</code>，<code>n, m ≤ 5×10⁴</code>），执行 <code>m</code> 次操作：① <code>1 l r c</code> 向编号在 <code>[l, r]</code> 内的每个集合各加入一个整数 <code>c</code>（<code>|c| ≤ n</code>）；② <code>2 l r c</code> 查询编号在 <code>[l, r]</code> 内所有集合的并集中，第 <code>c</code> <b>大</b>的数（<code>1 ≤ c ≤ 2⁶³ - 1</code>）。")],
    sample="输入：\n2 5\n1 1 2 1\n1 1 2 2\n2 1 1 2\n2 1 1 1\n2 1 2 3\n\n输出：\n1\n2\n1",
    hint=[
        "如果外层按位置 <code>[1, n]</code> 建树，操作 1 要给一整段区间加入同一个数 <code>c</code>，没办法打懒标记！把内外层颠倒一下：外层按<b>权值</b>建线段树，内层按<b>位置区间</b>建动态开点线段树会怎样？",
        "外层权值线段树每个节点只需支持「位置区间 <code>[l, r]</code> 整体 +1」和「查询位置区间 <code>[l, r]</code> 的和」——用<b>标记永久化</b>可以不写 <code>pushdown</code>，直接省一半节点！",
    ],
    idea=[
        "把值域 <code>[-n, n]</code> 整体平移 <code>+ n + 1</code> 映射到 <code>[1, 2n + 1]</code>，以此为范围建立一棵普通的静态<b>外层权值线段树</b>（共 <code>4 × (2n + 1)</code> 个节点）。",
        "每个外层节点 <code>p</code> 挂一棵<b>内层动态开点位置线段树</b> <code>rt[p]</code>，维护区间 <code>[1, n]</code> 内各集合拥有「属于 <code>p</code> 所辖值域的数」的个数。",
        "操作 1（<code>1 l r c</code>）：沿外层权值线段树从根走到叶子 <code>c' = c + n + 1</code>，对路径上经过的 <code>O(log n)</code> 个节点，在各自内层树 <code>rt[p]</code> 上执行位置区间 <code>[l, r]</code> 整体 +1（使用标记永久化：沿路更新 <code>sum[u] += overlap</code>，完全覆盖时 <code>tag[u] += 1</code>）。",
        "操作 2（<code>2 l r k</code>，求第 <code>k</code> <b>大</b>）：从外层权值根向下二分！先查右儿子（较大值域）的内层位置区间 <code>[l, r]</code> 之和 <code>rcnt</code>：若 <code>k ≤ rcnt</code> 则进入右儿子；否则令 <code>k -= rcnt</code> 并进入左儿子。单次修改与查询均严格 <code>O(log² n)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 50005;
const int MAXV = MAXN * 2 + 5;
const int MAXM = 20000005;

int n, m, V, tot;
int rt[MAXV << 2];
int ls[MAXM], rs[MAXM];
unsigned int tag[MAXM];
long long sum_v[MAXM];

void inner_add(int &u, int l, int r, int ql, int qr) {
    if (!u) u = ++tot;
    sum_v[u] += (long long)(min(r, qr) - max(l, ql) + 1);
    if (ql <= l && r <= qr) {
        ++tag[u];
        return;
    }
    int mid = (l + r) >> 1;
    if (ql <= mid) inner_add(ls[u], l, mid, ql, qr);
    if (qr > mid) inner_add(rs[u], mid + 1, r, ql, qr);
}

long long inner_query(int u, int l, int r, int ql, int qr, long long acc) {
    if (!u) return acc * (min(r, qr) - max(l, ql) + 1);
    if (ql <= l && r <= qr) return sum_v[u] + acc * (r - l + 1);
    acc += tag[u];
    int mid = (l + r) >> 1;
    long long res = 0;
    if (ql <= mid) res += inner_query(ls[u], l, mid, ql, qr, acc);
    if (qr > mid) res += inner_query(rs[u], mid + 1, r, ql, qr, acc);
    return res;
}

void outer_add(int p, int l, int r, int val_pos, int ql, int qr) {
    inner_add(rt[p], 1, n, ql, qr);
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (val_pos <= mid) outer_add(p << 1, l, mid, val_pos, ql, qr);
    else outer_add(p << 1 | 1, mid + 1, r, val_pos, ql, qr);
}

int outer_query(int p, int l, int r, int ql, int qr, long long k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    long long rcnt = inner_query(rt[p << 1 | 1], 1, n, ql, qr, 0);
    if (k <= rcnt) return outer_query(p << 1 | 1, mid + 1, r, ql, qr, k);
    return outer_query(p << 1, l, mid, ql, qr, k - rcnt);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    V = 2 * n + 1;
    while (m--) {
        int op, l, r;
        long long c;
        cin >> op >> l >> r >> c;
        if (op == 1) {
            outer_add(1, 1, V, (int)c + n + 1, l, r);
        } else {
            int ans = outer_query(1, 1, V, l, r, c);
            cout << ans - (n + 1) << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("sum_v[u] += (long long)(min(r, qr) - max(l, ql) + 1);", "标记永久化修改：沿途每个被部分或完全覆盖的节点直接加上交集长度"),
        ("if (!u) return acc * (min(r, qr) - max(l, ql) + 1);", "即使当前节点为空，祖先累积下来的永久化标记 acc 依然对交集区间生效"),
        ("long long rcnt = inner_query(rt[p << 1 | 1], ...);", "本题求第 k 大（不是第 k 小），因此先查右半较大值域的总数 rcnt"),
    ],
    pitfalls=[
        "本题求的是<b>第 c 大</b>，且 <code>c</code> 可达 <code>n × m = 2.5×10⁹</code>，必须用 <code>long long</code> 接收 <code>c</code> 与 <code>sum_v</code>；若按第 k 小去先查左儿子会彻底反过来。",
        "标记永久化最容易忘的是空节点 <code>!u</code> 的返回值：千万不能直接 <code>return 0</code>，而要返回 <code>acc × 交集长度</code>，否则祖先的整段加标记会丢失！",
    ],
)

LESSONS = [LESSON(
    109, "树套树与动态区间第 k 小",
    "掌握线段树套平衡树、树状数组套权值线段树、替罪羊树套权值线段树与权值线段树套区间线段树四类核心嵌套架构。",
    85, ["树套树", "动态第k小", "线段树套平衡树"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 树套树", "《算法竞赛进阶指南》· 高级数据结构"],
)]
