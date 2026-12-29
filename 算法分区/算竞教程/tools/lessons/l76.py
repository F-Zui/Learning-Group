# -*- coding: utf-8 -*-
"""第 76 节 · 树链剖分：重链剖分与长链剖分"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "树上路径与子树带修改询问若每次暴力沿父指针爬树，单次就是 <code>O(n)</code>；求树上 <code>k</code> 级祖先用倍增也要 <code>O(log n)</code>。"
    "本节介绍两种核心的<b>树链剖分</b>技术：<b>重链剖分</b>（按子树大小选儿子，将树上任意路径拆成 <code>O(log n)</code> 段连续区间，配合线段树完成路径与子树修改/查询）"
    "与<b>长链剖分</b>（按子树最大深度选儿子，实现 <code>O(1)</code> 在线求 <code>k</code> 级祖先与 <code>O(n)</code> 优化深度相关树形 DP）。"
    "注：重链剖分维护区间需用到线段树（前置可参阅第 96 节《线段树》），长链剖分预处理跳表需用到倍增思想（参阅第 94 节）。"
))
SEC.append(Q(
    "核心跃迁：选重儿子让轻边每次使规模减半，路径拆段压到 O(log n)；选长儿子让总链长和等于 n，倍增跳半步后一步 O(1) 定位 k 级祖先。"
))

# ================================================================ 主题 1：重链剖分
SEC.append(INTRO(
    "重链剖分：把树拍平成若干连续重链",
    what=[
        P("对有根树中每个非叶节点 <code>u</code>，选取子树节点数 <code>sz[v]</code> 最大的儿子作为<b>重儿子</b> <code>son[u]</code>（并列任选其一），其余儿子称为<b>轻儿子</b>。"),
        P("连接 <code>u</code> 与 <code>son[u]</code> 的边叫<b>重边</b>，连向轻儿子的边叫<b>轻边</b>。相邻重边连成的极长路径称为<b>重链</b>（单独的轻儿子自成一条长为 1 的重链），每条重链最浅的节点称为该链的<b>链顶</b> <code>top[u]</code>。"),
    ],
    can=[L([
        "<b>路径修改 / 查询</b>：将树上任意路径 <code>u → v</code> 拆为 <code>O(log n)</code> 段 DFS 序连续区间，套线段树单次 <code>O(log<sup>2</sup> n)</code>；",
        "<b>子树修改 / 查询</b>：子树 <code>u</code> 恰好对应单段连续区间 <code>[dfn[u], dfn[u] + sz[u] - 1]</code>，线段树单次 <code>O(log n)</code>；",
        "<b>树剖求 LCA</b>：沿链顶交替上跳，预处理 <code>O(n)</code>、单次 <code>O(log n)</code>，空间仅为 <code>O(n)</code> 且常数极小；",
        "<b>失效边界</b>：仅适用于静态树形态（不增删边）；若树结构动态变化需改用 LCT（见第 80 节）。",
    ])],
    frame=[
        C(r'''void dfs1(int u, int f) {
    fa[u] = f; dep[u] = dep[f] + 1; sz[u] = 1;
    for (int v : g[u]) if (v != f) {
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}
void dfs2(int u, int t) {
    top[u] = t; dfn[u] = ++timer; rnk[timer] = u;
    if (son[u]) dfs2(son[u], t);              // 必须优先遍历重儿子
    for (int v : g[u])
        if (v != fa[u] && v != son[u]) dfs2(v, v);
}''', "重链剖分两遍 DFS 核心骨架"),
        T(["关键数组", "含义与空间复杂度"], [
            ["<code>fa[u], dep[u], sz[u]</code>", "父节点、深度、子树大小，<code>dfs1</code> 求出，均 <code>O(n)</code>"],
            ["<code>son[u]</code>", "重儿子编号（无重儿子为 <code>0</code>），<code>dfs1</code> 求出"],
            ["<code>top[u]</code>", "所在重链的链顶节点，<code>dfs2</code> 求出"],
            ["<code>dfn[u], rnk[id]</code>", "重儿子优先 DFS 序及其逆映射，线段树下标基于 <code>dfn[u]</code>"],
        ]),
        DIAG("mtree", cap="8 点树的重链剖分与重儿子优先 DFS 序（边标 H 为重边，L 为轻边）", root={
            "t": "1 (top=1,dfn=1)", "kids": [
                {"t": "2 (top=1,dfn=2)", "e": "H", "kids": [
                    {"t": "4 (top=1,dfn=3)", "e": "H", "kids": [
                        {"t": "7 (top=1,dfn=4)", "e": "H"},
                    ]},
                    {"t": "5 (top=5,dfn=5)", "e": "L"},
                ]},
                {"t": "3 (top=3,dfn=6)", "e": "L", "kids": [
                    {"t": "6 (top=3,dfn=7)", "e": "H"},
                    {"t": "8 (top=8,dfn=8)", "e": "L"},
                ]},
            ]
        }, note="重链 1-2-4-7 的 dfn 为连续的 1..4，重链 3-6 的 dfn 为连续的 6..7"),
    ],
    cover="覆盖：重链剖分概念 / 能力 / 两遍 DFS 框架",
    think=[
        ("为什么 dfs2 必须先递归重儿子 son[u]，再遍历其余轻儿子？",
         "结论：只有先走重儿子，同一条重链上所有节点的 DFS 序 dfn 才会严格连续递增。理由：dfs2 沿重边一路向下分配连续时间戳，直到链底才回溯处理挂在链上的轻子树，从而保证任意一段重链前缀 [dfn[top[u]], dfn[u]] 都是连续闭区间，可直接丢给线段树维护。常见错路：把 son[u] 和轻儿子放在同一个循环里按邻接表顺序递归，导致同一条重链的 dfn 支离破碎，线段树查询全部错位。"),
    ],
))

SEC.append(DERIVE(
    "重链剖分的关键推导：为什么路径一定只拆成 O(log n) 段",
    [P("问题：一棵有 <code>n</code> 个点的树链条可能退化成各种不规则形态，凭什么断言任意两点 <code>u, v</code> 之间只跨过 <code>O(log n)</code> 条重链？")],
    [("① 轻边性质：每走一条轻边，子树大小至少减半",
      [P("设 <code>v</code> 是 <code>u</code> 的轻儿子，根据重儿子定义必有 <code>sz[v] ≤ sz[son[u]]</code>，又因为两棵子树不相交，所以 <code>sz[u] ≥ 1 + sz[son[u]] + sz[v] &gt; 2 × sz[v]</code>，即 <code>sz[v] &lt; sz[u] / 2</code>。")],
      [P("验证：在上图中，<code>sz[1] = 8</code>，轻儿子 <code>3</code> 满足 <code>sz[3] = 3 &lt; 8 / 2</code>；<code>sz[2] = 4</code>，轻儿子 <code>5</code> 满足 <code>sz[5] = 1 &lt; 4 / 2</code>。")]),
     ("② 链数上界与区间连续性",
      [P("从任意节点向上走到根，每跨过一条轻边，所在子树规模至少翻倍，因此最多经过 <code>⌊log<sub>2</sub> n⌋</code> 条轻边；重链被轻边隔开，故至多经过 <code>⌊log<sub>2</sub> n⌋ + 1</code> 条重链。同理，任意子树 <code>u</code> 在 DFS 序中占据完整连续区间 <code>[dfn[u], dfn[u] + sz[u] - 1]</code>。")],
      [P("验证：当 <code>n = 10<sup>5</sup></code> 时，<code>⌊log<sub>2</sub> n⌋ = 16</code>，任意两点路径最多拆成约 33 段重链区间。")]),
     ("③ 跳链规则：每次让链顶更深的一侧上跳",
      [P("当 <code>top[u] != top[v]</code> 时，若 <code>dep[top[u]] &lt; dep[top[v]]</code> 则交换 <code>u, v</code>，处理区间 <code>[dfn[top[u]], dfn[u]]</code> 后令 <code>u = fa[top[u]]</code>。跳完后 <code>u, v</code> 落在同一重链，再处理 <code>[min(dfn[u], dfn[v]), max(dfn[u], dfn[v])]</code>。")],
      [P("验证：不能按 <code>dep[u]</code> 较大上跳。例如 <code>u</code> 在浅链顶下方的深处、<code>v</code> 在一条链顶更深的短链上，若先跳 <code>u</code> 会直接跳过 <code>LCA(u, v)</code>。")])],
    [P("结论：重链剖分把静态树上任意路径拆解为 <code>O(log n)</code> 段连续区间，配合线段树实现路径修改/查询 <code>O(log<sup>2</sup> n)</code>、子树修改/查询 <code>O(log n)</code>。")],
    cover="覆盖：轻边减半定理 / 跳链正确性",
    think=[
        ("如果题目把权值放在树边上而不是节点上，树剖路径维护最后一步该如何调整？",
         "结论：把每条边 (u, v) 的权值下放到深度更深的端点作为点权（根节点点权无意义），最后 u、v 落在同一条重链上且 dep[u] <= dep[v] 时，只操作区间 [dfn[u] + 1, dfn[v]] 而排除 LCA u 本身。理由：u 的点权代表的是 u 到 fa[u] 的边权，它位于 u 到 v 的路径之外，若包含 dfn[u] 就会多算一条无关父边。常见错路：忘记判断 u == v 时 [dfn[u] + 1, dfn[v]] 为空区间，直接传入线段树导致越界或死循环。"),
    ],
))

SEC.append(WALK(
    "重链剖分落地：路径与子树的区间加与区间和",
    [P('例题 · 【模板】重链剖分/树链剖分 · <a href="https://www.luogu.com.cn/problem/P3384" target="_blank" rel="noopener">洛谷 P3384</a> <span class="badge diff">提高+/省选-</span> —— 给定 <code>n</code> 点有根树（根为 <code>R</code>）及初始点权，<code>m</code> 次操作支持：路径点权加 <code>z</code>、路径点权和、子树点权加 <code>z</code>、子树点权和，结果对 <code>P</code> 取模（<code>n, m ≤ 10<sup>5</sup></code>）。')],
    [("① 跳链封装与执行流程",
      [C(r'''void addPath(int u, int v, long long val) {
    val %= MOD;
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        seg.update(1, 1, n, dfn[top[u]], dfn[u], val);
        u = fa[top[u]];
    }
    if (dep[u] > dep[v]) swap(u, v);
    seg.update(1, 1, n, dfn[u], dfn[v], val);
}''', "跳链路径修改核心函数"),
       DIAG("flow", cap="重链剖分处理路径查询/修改的执行流程", items=[
           "dfs1(R, 0) 求 fa, dep, sz, son",
           "dfs2(R, R) 求 top, dfn, rnk 并按 rnk[i] 建线段树",
           {"q": "top[u] != top[v] ？", "yes": "令链顶更深者 u 上跳：操作 [dfn[top[u]], dfn[u]]，u = fa[top[u]]", "no": "已同链，退出循环"},
           {"c": "if (dep[u] > dep[v]) swap(u, v);", "t": "操作最后一段 [dfn[u], dfn[v]]"},
       ])],
      [P("同链收尾时 <code>dep[u] ≤ dep[v]</code> 等价于 <code>dfn[u] ≤ dfn[v]</code>，因此直接取 <code>[dfn[u], dfn[v]]</code> 即可保证左端点不大于右端点。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

int n, m, root;
long long MOD;
long long initW[MAXN];
vector<int> g[MAXN];
int fa[MAXN], dep[MAXN], sz[MAXN], son[MAXN];
int top[MAXN], dfn[MAXN], rnk[MAXN], timer;

void dfs1(int u, int f) {
    fa[u] = f;
    dep[u] = dep[f] + 1;
    sz[u] = 1;
    for (int v : g[u]) {
        if (v == f) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void dfs2(int u, int t) {
    top[u] = t;
    dfn[u] = ++timer;
    rnk[timer] = u;
    if (son[u]) dfs2(son[u], t);
    for (int v : g[u]) {
        if (v == fa[u] || v == son[u]) continue;
        dfs2(v, v);
    }
}

struct SegTree {
    long long sum[MAXN << 2], tag[MAXN << 2];

    void build(int p, int l, int r) {
        tag[p] = 0;
        if (l == r) {
            sum[p] = initW[rnk[l]] % MOD;
            return;
        }
        int mid = (l + r) >> 1;
        build(p << 1, l, mid);
        build(p << 1 | 1, mid + 1, r);
        sum[p] = (sum[p << 1] + sum[p << 1 | 1]) % MOD;
    }

    void apply(int p, int l, int r, long long v) {
        sum[p] = (sum[p] + v * (r - l + 1)) % MOD;
        tag[p] = (tag[p] + v) % MOD;
    }

    void pushDown(int p, int l, int r) {
        if (!tag[p]) return;
        int mid = (l + r) >> 1;
        apply(p << 1, l, mid, tag[p]);
        apply(p << 1 | 1, mid + 1, r, tag[p]);
        tag[p] = 0;
    }

    void update(int p, int l, int r, int ql, int qr, long long v) {
        if (ql <= l && r <= qr) {
            apply(p, l, r, v);
            return;
        }
        pushDown(p, l, r);
        int mid = (l + r) >> 1;
        if (ql <= mid) update(p << 1, l, mid, ql, qr, v);
        if (qr > mid) update(p << 1 | 1, mid + 1, r, ql, qr, v);
        sum[p] = (sum[p << 1] + sum[p << 1 | 1]) % MOD;
    }

    long long query(int p, int l, int r, int ql, int qr) {
        if (ql <= l && r <= qr) return sum[p];
        pushDown(p, l, r);
        int mid = (l + r) >> 1;
        long long res = 0;
        if (ql <= mid) res = (res + query(p << 1, l, mid, ql, qr)) % MOD;
        if (qr > mid) res = (res + query(p << 1 | 1, mid + 1, r, ql, qr)) % MOD;
        return res;
    }
} seg;

void addPath(int u, int v, long long val) {
    val %= MOD;
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        seg.update(1, 1, n, dfn[top[u]], dfn[u], val);
        u = fa[top[u]];
    }
    if (dep[u] > dep[v]) swap(u, v);
    seg.update(1, 1, n, dfn[u], dfn[v], val);
}

long long askPath(int u, int v) {
    long long res = 0;
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        res = (res + seg.query(1, 1, n, dfn[top[u]], dfn[u])) % MOD;
        u = fa[top[u]];
    }
    if (dep[u] > dep[v]) swap(u, v);
    res = (res + seg.query(1, 1, n, dfn[u], dfn[v])) % MOD;
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> root >> MOD;
    for (int i = 1; i <= n; ++i) cin >> initW[i];
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    dfs1(root, 0);
    dfs2(root, root);
    seg.build(1, 1, n);
    while (m--) {
        int op, x, y;
        long long z;
        cin >> op;
        if (op == 1) {
            cin >> x >> y >> z;
            addPath(x, y, z);
        } else if (op == 2) {
            cin >> x >> y;
            cout << askPath(x, y) << '\n';
        } else if (op == 3) {
            cin >> x >> z;
            seg.update(1, 1, n, dfn[x], dfn[x] + sz[x] - 1, z % MOD);
        } else {
            cin >> x;
            cout << seg.query(1, 1, n, dfn[x], dfn[x] + sz[x] - 1) << '\n';
        }
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P3384）")],
      [P("总时间复杂度 <code>O(n + m log<sup>2</sup> n)</code>，空间 <code>O(n)</code>；注意建树叶子处读取的是 <code>initW[rnk[l]]</code> 而不是 <code>initW[l]</code>。")])],
    [P("竞赛用法：凡看到静态树上的「路径改/查 + 子树改/查」，第一时间上重链剖分 + 线段树；若涉及区间翻转或区间合并（如颜色段数），注意跳链两侧合并的方向顺序。")],
    cover="覆盖：洛谷 P3384 / 重链剖分 + 线段树",
    tags=["模型：路径与子树维护", "O(m log² n)", "坑：rnk 映射与取模溢出"],
    think=[
        ("在 P3384 中，建线段树时叶子节点为什么必须写 initW[rnk[l]] 而不是 initW[l]？",
         "结论：线段树下标对应的是重儿子优先的 DFS 序编号，而非原树节点编号。理由：后续所有路径和子树查询传入的都是 [dfn[u], dfn[v]]，因此线段树位置 l 存的必须是满足 dfn[x] == l 的原节点 x 的点权，即 x = rnk[l]。常见错路：直接写 initW[l] 建树，在树呈链状且编号恰好等于 dfn 的小样例里能蒙混过关，一旦换根 R != 1 或出现分叉立即全盘 WA。"),
    ],
))

# ================================================================ 主题 2：长链剖分与 O(1) k 级祖先
SEC.append(INTRO(
    "长链剖分：按深度剖分，解锁 O(1) k 级祖先与线性深度 DP",
    what=[
        P("把重链剖分中「选子树大小最大的儿子」改为「选子树<b>最大深度</b> <code>mxdep[v]</code> 最大的儿子」，该儿子称为<b>长儿子</b>，由长儿子串起的极长路径称为<b>长链</b>，链长记为 <code>len[u] = mxdep[u] - dep[u] + 1</code>。"),
    ],
    can=[L([
        "<b>在线 O(1) 求树上 k 级祖先</b>：<code>O(n log n)</code> 预处理倍增表与链顶上下延伸表，单次询问严格 <code>O(1)</code>；",
        "<b>优化与深度下标相关的树形 DP</b>：长儿子通过指针平移 <code>O(1)</code> 继承 DP 数组，轻儿子暴力按链长合并，整棵树总时间由 <code>O(n<sup>2</sup>)</code> 降至 <code>O(n)</code>。",
    ])],
    frame=[
        C(r'''// 预处理：每条长链链顶 t 向上存 len[t] 个祖先到 up[t]，向下存 len[t] 个链节点到 dn[t]
int kth(int x, int k) {
    if (!k) return x;
    int h = lg[k];                   // 2^h <= k < 2^(h+1)
    x = anc[h][x]; k -= (1 << h);
    int d = dep[x] - dep[top[x]];
    return k <= d ? dn[top[x]][d - k] : up[top[x]][k - d];
}''', "长链剖分 O(1) 求 k 级祖先核心框架"),
        DIAG("compare", cap="重链剖分 vs 长链剖分核心特性对比",
             left=("重链剖分（按子树大小 sz）", [
                 "任意点到根最多 O(log n) 条轻边",
                 "擅长路径拆段维护 + 线段树",
                 "不保证某节点所在链长 ≥ 子树深度",
                 "经典应用：路径改查、树剖 LCA、DDP",
             ]),
             right=("长链剖分（按子树最大深度 mxdep）", [
                 "所有长链长度之和 = n，但到根最多 O(√n) 条轻边",
                 "任意点向上跳 k 步后，所在长链长度 > k",
                 "擅长 O(1) k 级祖先与深度下标树形 DP",
                 "不能用来做 O(log n) 路径拆段",
             ])),
    ],
    cover="覆盖：长链剖分概念 / 对比 / O(1) 查询框架",
))

SEC.append(DERIVE(
    "长链剖分的关键推导：为什么跳一步 2^h 后必在链顶数组范围内",
    [P("问题：倍增求 <code>k</code> 级祖先需要按二进制位最多跳 <code>log<sub>2</sub> k</code> 次，如何把剩余跳跃压成 <code>O(1)</code>？")],
    [("① 关键引理：任意点的 k 级祖先所在长链长度严格大于 k",
      [P("设 <code>y</code> 是 <code>x</code> 的 <code>k</code> 级祖先。因为 <code>y</code> 的子树里至少包含深出 <code>k</code> 层的 <code>x</code>，所以 <code>y</code> 向下最深可达至少 <code>k</code> 条边，即 <code>y</code> 所在长链的总点数 <code>len[top[y]] ≥ k + 1 &gt; k</code>。")],
      [P("验证：若 <code>x</code> 深度为 10、跳 <code>k = 4</code> 步到 <code>y</code>（深度 6），<code>y</code> 往下至少能走到深度 10，长链至少含 5 个点。")]),
     ("② 二进制最高位折半跳一步",
      [P("取 <code>h = ⌊log<sub>2</sub> k⌋</code>，则 <code>2<sup>h</sup> ≤ k &lt; 2<sup>h+1</sup></code>，剩余步数 <code>r = k - 2<sup>h</sup> &lt; 2<sup>h</sup></code>。令 <code>x' = anc[h][x]</code>，由引理 ① 知 <code>x'</code> 所在长链长度 <code>len[top[x']] &gt; 2<sup>h</sup> &gt; r</code>。")],
      [P("验证：令 <code>d = dep[x'] - dep[top[x']]</code>。若 <code>r ≤ d</code>，目标在链顶下方第 <code>d - r</code> 步（必在 <code>dn[top[x']]</code> 内）；若 <code>r &gt; d</code>，目标在链顶上方第 <code>r - d</code> 步，而 <code>r - d ≤ r &lt; len[top[x']]</code>，必在 <code>up[top[x']]</code> 内。")]),
     ("③ 空间与深度 DP 均摊结论",
      [P("所有长链互不相交，故 <code>Σ len[t] = n</code>，所有 <code>up[t]</code> 与 <code>dn[t]</code> 预存总长度为 <code>2n</code>。同理，在按深度转移的树形 DP 中，长儿子直接指针偏移继承，每个轻儿子暴力合并的代价等于其链长，每条长链仅在链顶被合并一次，总耗时 <code>O(n)</code>。")],
      [P("验证：预处理耗时瓶颈仅在倍增表 <code>O(n log n)</code>，空间 <code>O(n log n)</code>。")])],
    [P("结论：长链剖分 + 倍增最高位一步跳实现 <code>O(n log n)</code> 预处理、<code>O(1)</code> 在线回答树上 <code>k</code> 级祖先；指针继承实现 <code>O(n)</code> 深度树形 DP。")],
    cover="覆盖：长链长度引理 / 线性势能分析",
    think=[
        ("为什么长链剖分不能替代重链剖分去做树上路径线段树维护？",
         "结论：长链剖分下，一个节点到根最多可能经过 O(√n) 条轻边，路径拆段数量会退化到根号级别。理由：构造一棵主链不断挂出长度依次为 1, 2, 3, ..., m 的侧枝的树，总点数约为 m(m+1)/2 = O(m^2)，从最深短枝爬到根必须跨越 O(m) = O(√n) 条轻边，套线段树单次操作退化为 O(√n log n)。常见错路：以为重链和长链只是换个排序关键字，误把长链剖分拿去做路径区间修改导致 TLE。"),
    ],
))

SEC.append(WALK(
    "用法 · 长链剖分 O(1) 树上 k 级祖先",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5903" target="_blank" rel="noopener">洛谷 P5903 【模板】树上 K 级祖先</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n ≤ 5×10<sup>5</sup></code> 点的有根树与 <code>q ≤ 5×10<sup>6</sup></code> 次强制在线随机生成的 <code>k</code> 级祖先询问，要求 <code>O(1)</code> 单次回答并输出校验异或和。')],
    [("① 长链预处理与链顶上下表构建",
      [C(r'''void dfs1(int u) {
    mxdep[u] = dep[u];
    for (int j = 1; j < 20; ++j) anc[j][u] = anc[j - 1][anc[j - 1][u]];
    for (int v : g[u]) {
        dep[v] = dep[u] + 1;
        anc[0][v] = u;
        dfs1(v);
        if (mxdep[v] > mxdep[son[u]]) son[u] = v;
    }
    if (son[u]) mxdep[u] = mxdep[son[u]];
}
void dfs2(int u, int t) {
    top[u] = t;
    if (u == t) {
        int len = mxdep[u] - dep[u] + 1;
        up[u].reserve(len); dn[u].reserve(len);
        for (int i = 0, x = u; i < len && x; ++i, x = anc[0][x]) up[u].push_back(x);
        for (int i = 0, x = u; i < len && x; ++i, x = son[x]) dn[u].push_back(x);
    }
    if (son[u]) dfs2(son[u], t);
    for (int v : g[u]) if (v != son[u]) dfs2(v, v);
}''', "长链剖分与 up/dn 预存表")],
      [P("只在链顶 <code>u == t</code> 时向祖先存 <code>len</code> 个点、沿长儿子存 <code>len</code> 个点，总内存严格 <code>≤ 2n</code>。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;

int n, q, root;
unsigned int s;
inline unsigned int get(unsigned int x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return s = x;
}

vector<int> g[MAXN], up[MAXN], dn[MAXN];
int dep[MAXN], mxdep[MAXN], son[MAXN], top[MAXN], lg[MAXN];
int anc[20][MAXN];

void dfs1(int u) {
    mxdep[u] = dep[u];
    for (int j = 1; j < 20; ++j) anc[j][u] = anc[j - 1][anc[j - 1][u]];
    for (int v : g[u]) {
        dep[v] = dep[u] + 1;
        anc[0][v] = u;
        dfs1(v);
        if (mxdep[v] > mxdep[son[u]]) son[u] = v;
    }
    if (son[u]) mxdep[u] = mxdep[son[u]];
}

void dfs2(int u, int t) {
    top[u] = t;
    if (u == t) {
        int len = mxdep[u] - dep[u] + 1;
        up[u].reserve(len);
        dn[u].reserve(len);
        for (int i = 0, x = u; i < len && x; ++i, x = anc[0][x]) up[u].push_back(x);
        for (int i = 0, x = u; i < len && x; ++i, x = son[x]) dn[u].push_back(x);
    }
    if (son[u]) dfs2(son[u], t);
    for (int v : g[u]) {
        if (v != son[u]) dfs2(v, v);
    }
}

inline int kth(int x, int k) {
    if (!k) return x;
    int h = lg[k];
    x = anc[h][x];
    k -= (1 << h);
    int d = dep[x] - dep[top[x]];
    return k <= d ? dn[top[x]][d - k] : up[top[x]][k - d];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> q >> s;
    for (int i = 2; i <= n; ++i) lg[i] = lg[i >> 1] + 1;
    for (int i = 1; i <= n; ++i) {
        int f;
        cin >> f;
        if (f == 0) root = i;
        else g[f].push_back(i);
    }
    dep[root] = 1;
    dfs1(root);
    dfs2(root, root);
    long long ans = 0;
    int last = 0;
    for (int i = 1; i <= q; ++i) {
        int x = (int)((get(s) ^ last) % n) + 1;
        int k = (int)((get(s) ^ last) % dep[x]);
        last = kth(x, k);
        ans ^= 1LL * i * last;
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P5903）")],
      [P("预处理 <code>O(n log n)</code>，<code>5×10<sup>6</sup></code> 次询问总耗时仅约 <code>0.2s</code>；注意 <code>k == 0</code> 需直接返回 <code>x</code>，否则 <code>lg[0]</code> 无意义。")])],
    [P("竞赛用法：询问次数达到 <code>10<sup>6</sup>~5×10<sup>6</sup></code> 级且需在线求 <code>k</code> 级祖先时，普通倍增会 TLE，必须使用长链剖分 <code>O(1)</code> 查询。")],
    cover="覆盖：长链剖分 O(1) k 级祖先 / 洛谷 P5903",
    tags=["模型：O(1) k 级祖先", "O(n log n + q)", "坑：k=0 特判与 lg 预处理"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：线段树建树漏掉 rnk 反转映射。</b> 写 <code>sum[p] = initW[l]</code> 会直接按原编号建树，正确写法必须是 <code>initW[rnk[l]]</code>。",
    "<b>错 2：跳链比 dep[u] 而不是 dep[top[u]]。</b> 必须比较链顶深度 <code>dep[top[u]] &lt; dep[top[v]]</code>，否则可能跳过最近公共祖先导致死循环或越界。",
    "<b>错 3：带负权路径最大值查询把初值设成 0。</b> <code>askMax</code> 初值必须设为 <code>-INF</code>（如 <code>-1e18</code>），否则全负权路径会错输出 0。",
    "<b>错 4：长链剖分忘判 k == 0 或数组空间越界。</b> <code>k == 0</code> 时 <code>lg[0]</code> 未定义必须直接返回 <code>x</code>；长链 DP 用指针池分配内存时，总池大小只需开 <code>MAXN</code>（每个点至多占用 1 格）。",
]))

SEC.append(REPRO(
    "关掉页面独立默写重链剖分两遍 DFS（dfs1 + dfs2）与跳链函数，并用随机 20 点树与暴力跳父亲对拍 1000 组路径加、路径和、子树加操作。",
    "尝试把 dfs2 中先递归 son[u] 的语句移到轻儿子循环后面，观察对拍立刻找出的最小反例，验证重链 DFS 序为何不再连续。",
))

M = MATH("数学补给：重链剖分势能与空间估算", [
    P("<b>1. 重链条数精确上界</b>：设以 <code>u</code> 为根的子树大小为 <code>S</code>。若经过 <code>k</code> 条轻边到达叶子，则每条轻边下方子树大小严格小于父子树的一半，即 <code>1 ≤ S / 2<sup>k</sup></code>，解得 <code>k ≤ ⌊log<sub>2</sub> S⌋</code>。因此路径 <code>u → v</code> 跨过轻边至多 <code>2⌊log<sub>2</sub> n⌋</code> 条，拆成的连续区间数不超过 <code>2⌊log<sub>2</sub> n⌋ + 1</code>。"),
    P("<b>2. 常数与空间估算</b>：<code>n = 10<sup>5</sup></code> 时，重链剖分 7 个 <code>int</code> 数组仅占约 2.8 MB，4 倍空间 <code>long long</code> 线段树（<code>sum + tag</code>）约占 6.4 MB；虽然路径查询理论复杂度为 <code>O(log<sup>2</sup> n)</code>，但树剖链数常数远小于上界，实测 <code>10<sup>5</sup></code> 规模下往往只需不到 100 ms。长链剖分 <code>n = 5×10<sup>5</sup></code> 时，20 层倍增表 <code>anc[20][5×10<sup>5</sup>]</code> 占约 40 MB，链顶数组总计约 4 MB，均稳在 128 MB 限制内。"),
])

CHECK = [
    "能不看代码默写出重链剖分的 dfs1、dfs2 与跳链路径修改/查询模板。",
    "能清楚说明边权转点权时为什么最后一段要写成 [dfn[u] + 1, dfn[v]] 并特判 u == v。",
    "能解释长链剖分 O(1) 求 k 级祖先的两步原理，并区分重链剖分与长链剖分的适用边界。",
]

CH1 = CH(
    "[ZJOI2008] 树的统计", "P2590", "提高+/省选-", "https://www.luogu.com.cn/problem/P2590",
    [P("给定一棵 <code>n ≤ 3×10<sup>4</sup></code> 个节点的树及初始点权（权值绝对值 ≤ 30000，<b>可为负数</b>），共 <code>q ≤ 2×10<sup>5</sup></code> 次操作：<code>CHANGE u t</code> 将节点 <code>u</code> 权值改为 <code>t</code>；<code>QMAX u v</code> 查询路径 <code>u–v</code> 最大点权；<code>QSUM u v</code> 查询路径 <code>u–v</code> 点权和。")],
    sample="输入：\n4\n1 2\n2 3\n4 1\n4 2 1 3\n12\nQMAX 3 4\nQMAX 3 3\nQMAX 3 2\nQMAX 2 3\nQSUM 3 4\nQSUM 2 1\nCHANGE 1 5\nQMAX 3 4\nCHANGE 3 6\nQMAX 3 4\nQMAX 2 4\nQSUM 3 4\n\n输出：\n4\n1\n2\n2\n10\n6\n5\n6\n5\n16",
    hint=[
        "这是单点修改 + 路径区间最大值/区间和的标准重链剖分模型，线段树甚至不需要懒标记。",
        "注意题目点权可能是负数，查询路径最大值的初始变量千万不能设为 0！",
    ],
    idea=[
        "两遍 DFS 完成重链剖分，线段树同时维护区间和 sum 与区间最大值 mx，支持单点修改与区间查询。",
        "QMAX 跳链时，把结果初值设为 -INF（例如 -10^9），每次用线段树返回的区间最大值更新 ans。",
        "总时间复杂度 O(n + q log^2 n)，空间复杂度 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 30005;
const int NEG_INF = -1000000000;

int n, q, w[MAXN];
vector<int> g[MAXN];
int fa[MAXN], dep[MAXN], sz[MAXN], son[MAXN];
int top[MAXN], dfn[MAXN], rnk[MAXN], timer;

void dfs1(int u, int f) {
    fa[u] = f; dep[u] = dep[f] + 1; sz[u] = 1;
    for (int v : g[u]) if (v != f) {
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void dfs2(int u, int t) {
    top[u] = t; dfn[u] = ++timer; rnk[timer] = u;
    if (son[u]) dfs2(son[u], t);
    for (int v : g[u]) if (v != fa[u] && v != son[u]) dfs2(v, v);
}

int sum[MAXN << 2], mx[MAXN << 2];

void build(int p, int l, int r) {
    if (l == r) {
        sum[p] = mx[p] = w[rnk[l]];
        return;
    }
    int mid = (l + r) >> 1;
    build(p << 1, l, mid);
    build(p << 1 | 1, mid + 1, r);
    sum[p] = sum[p << 1] + sum[p << 1 | 1];
    mx[p] = max(mx[p << 1], mx[p << 1 | 1]);
}

void modify(int p, int l, int r, int pos, int val) {
    if (l == r) {
        sum[p] = mx[p] = val;
        return;
    }
    int mid = (l + r) >> 1;
    if (pos <= mid) modify(p << 1, l, mid, pos, val);
    else modify(p << 1 | 1, mid + 1, r, pos, val);
    sum[p] = sum[p << 1] + sum[p << 1 | 1];
    mx[p] = max(mx[p << 1], mx[p << 1 | 1]);
}

int queryMax(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return mx[p];
    int mid = (l + r) >> 1, res = NEG_INF;
    if (ql <= mid) res = max(res, queryMax(p << 1, l, mid, ql, qr));
    if (qr > mid) res = max(res, queryMax(p << 1 | 1, mid + 1, r, ql, qr));
    return res;
}

int querySum(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return sum[p];
    int mid = (l + r) >> 1, res = 0;
    if (ql <= mid) res += querySum(p << 1, l, mid, ql, qr);
    if (qr > mid) res += querySum(p << 1 | 1, mid + 1, r, ql, qr);
    return res;
}

int pathMax(int u, int v) {
    int res = NEG_INF;
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        res = max(res, queryMax(1, 1, n, dfn[top[u]], dfn[u]));
        u = fa[top[u]];
    }
    if (dep[u] > dep[v]) swap(u, v);
    return max(res, queryMax(1, 1, n, dfn[u], dfn[v]));
}

int pathSum(int u, int v) {
    int res = 0;
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        res += querySum(1, 1, n, dfn[top[u]], dfn[u]);
        u = fa[top[u]];
    }
    if (dep[u] > dep[v]) swap(u, v);
    return res + querySum(1, 1, n, dfn[u], dfn[v]);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v; cin >> u >> v;
        g[u].push_back(v); g[v].push_back(u);
    }
    for (int i = 1; i <= n; ++i) cin >> w[i];
    dfs1(1, 0);
    dfs2(1, 1);
    build(1, 1, n);
    cin >> q;
    while (q--) {
        string op; int u, v;
        cin >> op >> u >> v;
        if (op == "CHANGE") modify(1, 1, n, dfn[u], v);
        else if (op == "QMAX") cout << pathMax(u, v) << '\n';
        else cout << pathSum(u, v) << '\n';
    }
    return 0;
}''',
    explain=[
        ("const int NEG_INF = -1000000000;", "保证全负权路径上的最大值查询不会被 0 覆盖"),
        ("modify(1, 1, n, dfn[u], v);", "单点修改传入的是 dfn[u] 而非原编号 u"),
    ],
    pitfalls=[
        "忘记负数权值导致 queryMax 或 pathMax 初值写 0 而 WA。",
        "modify 时误传原节点编号 u 而非 dfn[u]。",
    ],
)

CH2 = CH(
    "Dominant Indices（长链剖分优化树形 DP）", "CF1009F", "省选/NOI-", "https://www.luogu.com.cn/problem/CF1009F",
    [P("【英文题简明中文题意】给定一棵 <code>n ≤ 10<sup>6</sup></code> 个节点的有根树（根为 1）。对每个节点 <code>u</code>，定义数组 <code>d(u, k)</code> 为 <code>u</code> 的子树中到 <code>u</code> 距离恰好为 <code>k</code> 的节点数（<code>k ≥ 0</code>）。对每个 <code>u = 1..n</code>，输出使 <code>d(u, k)</code> 最大的最小非负整数 <code>k</code>。")],
    sample="输入：\n4\n1 2\n2 3\n3 4\n\n输出：\n0\n0\n0\n0",
    hint=[
        "设 f[u][k] 表示 u 子树内距离 u 为 k 的点数，转移方程为 f[u][k] = Σ f[v][k - 1]，只与深度下标有关！",
        "对长儿子 son[u] 直接令指针 f[son[u]] = f[u] + 1 实现 O(1) 整体右移继承，其余轻儿子按各自链长暴力累加即可压到严格 O(n)。",
    ],
    idea=[
        "第一遍 DFS 求出每个节点的长链长度 len[u]（叶子为 1）与长儿子 son[u]。",
        "开一个大小为 n 的全局内存池 buf 与当前分配指针 cur；每条长链只在链顶分配 len[top] 长度的连续空间，长儿子直接复用 f[son[u]] = f[u] + 1。",
        "先递归长儿子继承答案 ans[u] = ans[son[u]] + 1（若该处出现次数仅为 1，则距离 0 的 1 个点下标更小，应改置 ans[u] = 0），再暴力合并各轻儿子的 DP 数组并同步更新 ans[u]。",
        "每条长链仅在其链顶被暴力合并一次，总时间与空间复杂度均为严格的 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;

int n;
int head[MAXN], to[MAXN << 1], nxt[MAXN << 1], ecnt;
int len[MAXN], son[MAXN], ans[MAXN];
int buf[MAXN], *cur = buf, *f[MAXN];

inline void addEdge(int u, int v) {
    to[++ecnt] = v; nxt[ecnt] = head[u]; head[u] = ecnt;
}

void dfs1(int u, int fa) {
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (v == fa) continue;
        dfs1(v, u);
        if (len[v] > len[son[u]]) son[u] = v;
    }
    len[u] = len[son[u]] + 1;
}

void dfs2(int u, int fa) {
    f[u][0] = 1;
    ans[u] = 0;
    if (son[u]) {
        f[son[u]] = f[u] + 1;
        dfs2(son[u], u);
        ans[u] = ans[son[u]] + 1;
        if (f[u][ans[u]] == 1) ans[u] = 0;
    }
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (v == fa || v == son[u]) continue;
        f[v] = cur;
        cur += len[v];
        dfs2(v, u);
        for (int i = 0; i < len[v]; ++i) {
            f[u][i + 1] += f[v][i];
            if (f[u][i + 1] > f[u][ans[u]] ||
                (f[u][i + 1] == f[u][ans[u]] && i + 1 < ans[u])) {
                ans[u] = i + 1;
            }
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v; cin >> u >> v;
        addEdge(u, v); addEdge(v, u);
    }
    dfs1(1, 0);
    f[1] = cur;
    cur += len[1];
    dfs2(1, 0);
    for (int i = 1; i <= n; ++i) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("f[son[u]] = f[u] + 1;", "长儿子与父节点共享内存池且下标自然错开一位，实现 O(1) 平移继承"),
        ("if (f[u][ans[u]] == 1) ans[u] = 0;", "继承长儿子后若最大频次仅为 1，与 f[u][0] = 1 并列，必须取更小深度 0"),
    ],
    pitfalls=[
        "忘记 f[u][ans[u]] == 1 时把 ans[u] 重置为 0，链状树会全部输出错误深度。",
        "n = 10^6 时使用 vector 邻接表可能略慢或超内存，链式前向星更稳妥。",
    ],
)

LESSONS = [LESSON(
    76, "树链剖分：重链剖分与长链剖分",
    "掌握重链剖分将树上路径拆为 O(log n) 连续区间配合线段树维护，以及长链剖分实现 O(1) k 级祖先与 O(n) 深度树形 DP。",
    85, ["重链剖分", "长链剖分", "k级祖先"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：树链剖分（重链剖分 / 长链剖分）", "《算法竞赛》树链剖分专题"],
)]
