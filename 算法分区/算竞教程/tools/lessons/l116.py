# -*- coding: utf-8 -*-
"""第 116 节 · 树上莫队"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "序列莫队依赖连续的一维区间 <code>[l, r]</code>，而树上路径 <code>(u, v)</code> 在普通 DFS 序中往往被拆得支离破碎。"
    "本节按两大主题展开：先讲<b>树上路径莫队</b>——用长度为 <code>2n</code> 的<b>欧拉括号序</b>把树拍平，配合 LCA 特判与奇偶异或开关 <code>toggle(u)</code> 无缝接入序列莫队；"
    "再讲<b>树上带修莫队</b>（欧拉序 + 三维时间指针），并对照仅查子树的普通 DFS 序莫队，建立树上离线统计的完整选型。"
))
SEC.append(Q(
    "欧拉括号序把每棵子树进出各写一次：区间内进出成对的子树节点自动两次抵消，只剩路径上的单次节点（跨分支时再临时补入 LCA）。"
))

# ================================================================ 主题 1：树上路径莫队
SEC.append(INTRO(
    "欧拉括号序与树上路径莫队：把树上路径拍平为一维区间",
    what=[P(
        "<b>欧拉括号序</b>是从根做 DFS 时，在首次进入节点 <code>u</code> 时记录 <code>st[u]</code>、离开 <code>u</code> 的子树回溯时再记录 <code>ed[u]</code> 所形成的长度为 <code>2n</code> 的序列 <code>ord[1..2n]</code>。"
        "<b>树上路径莫队</b>利用欧拉括号序把任意简单路径 <code>(u, v)</code> 映射为一段连续区间内「恰好出现奇数次的节点集合」（跨分支时补入 LCA），再借助奇偶开关 <code>vis[u]</code> 直接套用序列莫队。"
    )],
    can=[L([
        "<b>离线树上路径统计</b>：统计路径不同颜色数、频次平方和、异类配对数等，时间复杂度 <code>O(n √m)</code>，空间 <code>O(n + m)</code>；",
        "<b>点权与边权通用</b>：边权下放给较深儿子节点后，路径对应「不含 LCA 的路径点集」，略微调整区间即可复用；",
        "<b>适用边界</b>：要求询问离线且单点增删能在 <code>O(1)</code>（或极小代价）内维护，不适用于强制在线或无法撤销的运算。"
    ])],
    frame=[
        C(r'''// 1. 生成长度 2n 的欧拉括号序
void dfs(int u, int fa) {
    ord[++timer] = u; st[u] = timer;
    for (int v : g[u]) if (v != fa) dfs(v, u);
    ord[++timer] = u; ed[u] = timer;
}
// 2. 统一的奇偶异或开关：出现奇数次生效，偶数次抵消
inline void toggle(int u) {
    if (vis[u]) del_color(col[u]);
    else add_color(col[u]);
    vis[u] ^= 1;
}''', "欧拉括号序与异或开关骨架"),
        T(["路径情形（先保证 st[u] <= st[v]）", "条件（p = lca(u, v)）", "对应欧拉序区间", "是否临时补入 LCA"], [
            ["祖孙路径", "<code>p == u</code>（u 是 v 的祖先）", "<code>[st[u], st[v]]</code>", "不需要（<code>st[u]</code> 已在区间左端）"],
            ["跨分支路径", "<code>p != u</code>（u、v 分居不同子树）", "<code>[ed[u], st[v]]</code>", "需要：记答案前 <code>toggle(p)</code>，记完立刻撤销"],
        ]),
        DIAG("mtree", cap="示例有根树（根为 1），用于生成下方欧拉括号序", root={
            "t": "1",
            "kids": [
                {"t": "2", "kids": [{"t": "4"}, {"t": "5"}]},
                {"t": "3", "kids": [{"t": "6"}]},
            ],
        }, gap=36, row_h=82, note="DFS 首次进入节点 u 记 st[u]，离开 u 的子树记 ed[u]，每个节点在序列中恰好出现 2 次。"),
        DIAG("array", cap="对应欧拉括号序（长度 2n = 12）：查询路径 (4, 6) 截取 [ed[4], st[6]]",
             cells=["1", "2", "4", "4", "5", "5", "2", "3", "6", "6", "3", "1"],
             idx=True, hl=[3, 4, 5, 6, 7, 8], marks={3: "ed[4]", 8: "st[6]"},
             note="高亮区间 [3, 8] 为 [4, 5, 5, 2, 3, 6]：节点 5 出现 2 次抵消，留下 {4, 2, 3, 6}，再补上未落入区间的 LCA(4, 6) = 1，恰好得到完整路径 {4, 2, 1, 3, 6}！")
    ],
    cover="覆盖：欧拉括号序 / 两类路径映射 / toggle 骨架与图解",
))

SEC.append(DERIVE(
    "为什么「区间内出现 1 次的点 + LCA」恰好是树上路径",
    [P("问题：把树拍平成长度 <code>2n</code> 的欧拉括号序后，凭什么截出 <code>[st[u], st[v]]</code> 或 <code>[ed[u], st[v]]</code> 并按奇偶翻转，就能不多不少正好留下简单路径 <code>(u, v)</code>，不混进旁支子树也不漏掉 LCA？")],
    [("① 分类检查区间内每类节点的出现次数",
      [P("先保证 <code>st[u] &lt;= st[v]</code>，设 <code>p = lca(u, v)</code>。考察区间内任意节点 <code>w</code> 的入栈 <code>st[w]</code> 与出栈 <code>ed[w]</code>："),
       L([
           "<b>旁支子树内的点 w</b>：DFS 必然在区间内部完整进入并离开 w，<code>st[w]</code> 与 <code>ed[w]</code> 同时落入区间，出现 <b>2 次</b>自动抵消。",
           "<b>u 向上到 p 的路径点（不含 p）</b>：区间左端从 <code>ed[u]</code> 起步，已错过 <code>st[w]</code> 但必然经过 <code>ed[w]</code>，出现 <b>1 次</b>。",
           "<b>p 向下到 v 的路径点（不含 p）</b>：区间右端止于 <code>st[v]</code>，必然经过 <code>st[w]</code> 但尚未到 <code>ed[w]</code>，出现 <b>1 次</b>。",
           "<b>跨分支时的 LCA 节点 p</b>：<code>st[p] &lt; ed[u]</code> 且 <code>ed[p] &gt; st[v]</code>，在 <code>[ed[u], st[v]]</code> 中出现 <b>0 次</b>，故回答询问时必须临时补入并在记完答案后立刻移出。",
       ])],
      [P("验证：在上方示例树中核对祖孙路径 <code>(1, 5)</code>：<code>st[1] = 0, st[5] = 4</code>，区间 <code>[0, 4] = [1, 2, 4, 4, 5]</code>，节点 4 出现两次抵消，恰好剩下 <code>{1, 2, 5}</code>。")]),
     ("② 为什么四指针扩张与收缩全部只需一个 toggle(u)",
      [P("莫队移动左右指针时，无论向左/向右扩张还是向内收缩，只要指针跨过欧拉序的一个位置 <code>ord[pos]</code>，对应节点 <code>u = ord[pos]</code> 在当前区间内出现次数的奇偶性就必然翻转一次。因此用 <code>vis[u]</code> 记录当前奇偶状态，即可用同一个 <code>toggle(u)</code> 统一处理全部四条指针循环。")],
      [P("验证：节点 u 第 1 次进入区间时 <code>vis[u]</code> 由 0 变 1（加贡献）；第 2 次进入时由 1 变 0（抵消贡献）；指针缩回移出第 2 次出现时再由 0 变 1（恢复贡献），全程严格维持「<code>vis[u] == 1</code> 当且仅当 u 出现奇数次」的不变式。")])],
    [P("结论：树上莫队 = 长度 <code>2n</code> 的欧拉括号序 + LCA（重链剖分或倍增）+ 异或开关 <code>toggle(u)</code>；序列莫队的奇偶排序与带修时间维都能直接迁移。")],
    cover="覆盖：欧拉序路径充要性 / 异或 toggle 不变式",
    think=[
        ("在树上莫队移动指针时，为什么 `L--`、`R++`、`L++`、`R--` 四个循环体内全部都调用同一个 `toggle(ord[...])`，而不区分 `add` 和 `del`？",
         "结论：因为节点是否在路径上只取决于它在当前欧拉序区间内出现次数的奇偶性，增减一个端点都等价于奇偶性取反。理由：当区间扩张时遇到节点 u 的第二次出现，实际上应该把 u 从路径中「删除」；当区间收缩时移出 u 的第二次出现，反而应该把 u 重新「加入」路径。单靠 `vis[u]` 的当前状态决定调用 `add` 还是 `del`，就能自动应对全部四种情况。常见错路：硬把 `L--`/`R++` 写成 `add`、把 `L++`/`R--` 写成 `del`，遇到出现两次的节点直接算错。"),
        ("为什么在 `p != u` 的跨分支询问中，补入 LCA 后必须记录完答案立刻再 `toggle(p)` 移出，不能留给下一条询问？",
         "结论：因为 `p` 并不在当前指针维护的区间 `[L, R]` 内部，留着它会彻底破坏 `vis[]` 与 `[L, R]` 的一一对应不变式。理由：莫队的核心不变式是「`vis[x] == 1` 当且仅当 x 在 `ord[L..R]` 中出现奇数次」；临时补入区间外的 p 暂时打破了不变式，只有在记录完 `ans[id]` 后马上再调一次 `toggle(p)`，才能让下一条询问的指针移动继续建立在干净的状态上。常见错路：忘记移出 p，导致后续所有询问都多算了一个幽灵节点。"),
    ],
))

SEC.append(WALK(
    "COT2：树上路径不同颜色数（树上莫队模板）",
    [P('例题 · COT2 - Count on a tree II · <a href="https://www.luogu.com.cn/problem/SP10707" target="_blank" rel="noopener">洛谷 SP10707</a> <span class="badge diff">省选/NOI-</span>'),
     P("给定一棵含 <code>n</code> 个节点的无根树（<code>1 ≤ n ≤ 40000</code>），每个节点 <code>i</code> 有一个 32 位整数权值 <code>w_i</code>。进行 <code>m</code> 次询问（<code>1 ≤ m ≤ 10⁵</code>），每次给出 <code>(u, v)</code>，求 <code>u</code> 到 <code>v</code> 简单路径上有多少种不同的权值。"),
     C("输入：\n8 2\n105 2 9 3 8 5 7 7\n1 2\n1 3\n1 4\n3 5\n3 6\n3 7\n4 8\n2 5\n7 8\n\n输出：\n4\n4", "样例")],
    [("① 一次 DFS 同步建欧拉括号序与重链剖分 LCA",
      [C(r'''void dfs1(int u, int f) {
    fa[u] = f; dep[u] = dep[f] + 1; sz[u] = 1;
    ord[++timer] = u; st[u] = timer;
    for (int v : g[u]) {
        if (v == f) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
    ord[++timer] = u; ed[u] = timer;
}
int lca(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}''', "同步预处理欧拉序与重链剖分 LCA"),
       DIAG("flow", cap="树上莫队欧拉序转换与异或计数流程图", items=[
           "权值离散化 + 预处理欧拉括号序 ord[1..2n] 与 LCA",
           {"q": "对询问 (u, v)，先保证 st[u] <= st[v]；p = lca(u, v) 等于 u？", "yes": "区间 [st[u], st[v]]，extra = 0", "no": "区间 [ed[u], st[v]]，extra = p"},
           "按长度 2n 分块（B = 2n / sqrt(m)），对询问做奇偶排序",
           {"c": "while (L > ql) toggle(ord[--L]); ...", "t": "四指针全部调用 toggle(u)，用 vis[u] 决定加色或删色"},
           {"q": "extra != 0（跨分支路径）？", "yes": "toggle(extra) → 记 ans → toggle(extra)", "no": "直接记录 ans = cur"},
       ])],
      [P("重链剖分求 LCA 常数小且空间仅 <code>O(n)</code>；务必先对 32 位权值离散化，且 <code>ord[]</code>、<code>bel[]</code> 必须按欧拉序长度开到 <code>2 * MAXN</code>，否则直接越界 RE。")]),
     ("② 询问转区间、奇偶排序与主循环",
      [C(r'''if (st[u] > st[v]) swap(u, v);
int p = lca(u, v);
if (p == u) qs[i] = {st[u], st[v], 0, i};
else qs[i] = {ed[u], st[v], p, i};

// 主循环：先扩展再收缩，最后特判 LCA
while (L > ql) toggle(ord[--L]);
while (R < qr) toggle(ord[++R]);
while (L < ql) toggle(ord[L++]);
while (R > qr) toggle(ord[R--]);
if (extra) toggle(extra);
ans[id] = cur;
if (extra) toggle(extra);''', "询问转换与 LCA 特判")],
      [P("四指针依然要把扩展（<code>--L</code>、<code>++R</code>）写在收缩（<code>L++</code>、<code>R--</code>）前面：否则初始 <code>L = 1, R = 0</code> 或无重叠区间跳跃时，先收缩会让 <code>L &gt; R</code> 误翻区间外节点，导致计数桶跌成负数。")]),
     ("③ 完整可编译程序（洛谷 SP10707）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 40005;
const int MAXM = 100005;

struct Query {
    int l, r, extra, id;
};

int n, m, timer, B;
int w[MAXN], fa[MAXN], dep[MAXN], sz[MAXN], son[MAXN], top[MAXN];
int st[MAXN], ed[MAXN], ord[MAXN * 2], bel[MAXN * 2];
int cnt[MAXN], ans[MAXM], cur = 0;
bool vis[MAXN];
vector<int> g[MAXN];
Query qs[MAXM];

void dfs1(int u, int f) {
    fa[u] = f;
    dep[u] = dep[f] + 1;
    sz[u] = 1;
    ord[++timer] = u;
    st[u] = timer;
    for (int v : g[u]) {
        if (v == f) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
    ord[++timer] = u;
    ed[u] = timer;
}

void dfs2(int u, int t) {
    top[u] = t;
    if (son[u]) dfs2(son[u], t);
    for (int v : g[u]) {
        if (v == fa[u] || v == son[u]) continue;
        dfs2(v, v);
    }
}

int lca(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}

inline void toggle(int u) {
    int c = w[u];
    if (vis[u]) {
        if (--cnt[c] == 0) --cur;
    } else {
        if (++cnt[c] == 1) ++cur;
    }
    vis[u] ^= 1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    vector<int> vals(n);
    for (int i = 1; i <= n; ++i) {
        cin >> w[i];
        vals[i - 1] = w[i];
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    for (int i = 1; i <= n; ++i) {
        w[i] = (int)(lower_bound(vals.begin(), vals.end(), w[i]) - vals.begin()) + 1;
    }
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    dfs1(1, 0);
    dfs2(1, 1);

    for (int i = 1; i <= m; ++i) {
        int u, v;
        cin >> u >> v;
        if (st[u] > st[v]) swap(u, v);
        int p = lca(u, v);
        if (p == u) qs[i] = {st[u], st[v], 0, i};
        else qs[i] = {ed[u], st[v], p, i};
    }

    B = max(1, (int)(2 * n / max(1.0, sqrt(m))));
    for (int i = 1; i <= 2 * n; ++i) bel[i] = (i - 1) / B + 1;
    sort(qs + 1, qs + m + 1, [](const Query& x, const Query& y) {
        if (bel[x.l] != bel[y.l]) return bel[x.l] < bel[y.l];
        return (bel[x.l] & 1) ? (x.r < y.r) : (x.r > y.r);
    });

    int L = 1, R = 0;
    for (int i = 1; i <= m; ++i) {
        int ql = qs[i].l, qr = qs[i].r;
        while (L > ql) toggle(ord[--L]);
        while (R < qr) toggle(ord[++R]);
        while (L < ql) toggle(ord[L++]);
        while (R > qr) toggle(ord[R--]);
        if (qs[i].extra) toggle(qs[i].extra);
        ans[qs[i].id] = cur;
        if (qs[i].extra) toggle(qs[i].extra);
    }
    for (int i = 1; i <= m; ++i) cout << ans[i] << '\n';
    return 0;
}''', "洛谷 SP10707 树上莫队完整代码")],
      [P("复杂度：预处理 <code>O(n + m log n)</code>，莫队 <code>O(n √m)</code>，空间 <code>O(n + m)</code>。样例路径 <code>(2, 5)</code> 经过 <code>{2, 1, 3, 5}</code> 得 4 种权值；路径 <code>(7, 8)</code> 经过 <code>{7, 3, 1, 4, 8}</code> 去重后亦得 4 种。")]),
    ],
    [P("竞赛用法：树上离线路径统计（不同颜色数、频次平方和、异或配对等）均可直接套用。遇到<b>树上边权</b>时，把每条边权下放到较深儿子节点上，同时查询时<b>不再补入 LCA</b>（祖孙路径则改用 <code>[st[u] + 1, st[v]]</code>），其余代码一字不改！")],
    cover="覆盖：洛谷 SP10707 / 树上路径莫队 / 重链剖分 LCA",
    tags=["模型：树上路径莫队", "O(n sqrt(m))", "坑：2n 空间与边权不补 LCA"],
    think=[
        ("如果题目给的是树上边权，把每条边权下放到较深的儿子节点后，为什么树上莫队在 `p != u` 时一定不能补入 LCA，而且当 `p == u` 时区间也要改？",
         "结论：边权下放后，路径 (u, v) 恰好对应路径上除 LCA 外的所有节点，因此无论 `p == u` 还是 `p != u` 都不能包含 LCA。理由：若 `p != u`，区间 `[ed[u], st[v]]` 原本就恰好排除了 LCA，直接不补 `extra` 即可；若 `p == u`（u 是 v 的祖先），`[st[u], st[v]]` 包含了节点 u，应当改成 `[st[u] + 1, st[v]]` 来跳过挂在 u 头上的父边（当 u == v 时特判答案为 0）。常见错路：只记得跨分支不补 LCA，忘了祖孙路径 `st[u]` 把 u 自身的父边多算了进去。"),
    ],
))

# ================================================================ 主题 2：树上带修莫队与子树莫队选型
SEC.append(INTRO(
    "树上带修莫队与子树莫队：三维时间维与结构选型",
    what=[P(
        "<b>树上带修莫队</b>在欧拉括号序莫队的基础上增加时间指针 <code>T</code>（记录单点修改时刻），把询问扩充为 <code>(l, r, t, extra, id)</code> 并按三维分块排序；"
        "而在只查询<b>整棵子树</b>而非两点路径的题目中，不需要长度 <code>2n</code> 的欧拉括号序，长度 <code>n</code> 的普通 DFS 序即可构成常数减半的<b>子树莫队</b>。"
    )],
    can=[L([
        "<b>树上单点修改 + 路径查询</b>：块长取 <code>B = (2n)^(2/3)</code>，总时间复杂度 <code>O((2n)^(5/3))</code>；",
        "<b>用 vis[u] 精准判定修改是否生效</b>：不必检查 <code>st[u]/ed[u]</code> 坐标，直接看 <code>vis[u]</code> 即可判断被修改节点当前是否在路径内；",
        "<b>按问题形态选序列</b>：查子树用 DFS 序（长 <code>n</code>、无 LCA、无 <code>vis</code>），查路径才用欧拉括号序（长 <code>2n</code>）。"
    ])],
    frame=[
        C(r'''// 树上带修莫队时间指针：直接用 vis[u] 判断节点 u 当前是否在路径上
inline void apply_mod(int t) {
    int u = mods[t].pos;
    if (vis[u]) {
        toggle(u);                 // 撤销旧值贡献
        swap(C[u], mods[t].val);   // 交换新旧值（支持前进与回退）
        toggle(u);                 // 计入新值贡献
    } else {
        swap(C[u], mods[t].val);
    }
}
// 三维块长按欧拉序总长 2n 计算
int B = max(1, (int)pow(2.0 * n, 2.0 / 3.0));''', "树上带修莫队核心骨架"),
        DIAG("compare", cap="树上两类莫队：子树莫队（DFS 序）vs 路径莫队（欧拉括号序）",
             left=("子树莫队（DFS 序）", [
                 "序列长度：n（每点进栈记 1 次）",
                 "区间映射：子树 u 对应 [dfn[u], dfn[u] + sz[u] - 1]",
                 "是否需要 LCA 与 vis：不需要，直接套普通序列莫队",
                 "典型例题：CF375D Tree and Queries",
             ]),
             right=("路径莫队（欧拉括号序）", [
                 "序列长度：2n（每点进出各记 1 次）",
                 "区间映射：[st[u], st[v]] 或 [ed[u], st[v]] + LCA",
                 "是否需要 LCA 与 vis：必须预处理 LCA 并用 vis 异或翻转",
                 "典型例题：SP10707 COT2 / P4074 糖果公园",
             ]),
             note="只问子树统计用长度 n 的 DFS 序（常数减半）；问任意两点路径才需要长度 2n 的欧拉括号序。")
    ],
    cover="覆盖：树上带修莫队 / vis 判修改 / 子树 vs 路径莫队",
))

SEC.append(WALK(
    "用法 · 树上带修莫队：欧拉序 + 三维时间指针",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4074" target="_blank" rel="noopener">洛谷 P4074 [WC2013] 糖果公园</a> <span class="badge diff">省选/NOI-</span> —— 含 <code>n</code> 个节点的树上每个节点有糖果 <code>C_i</code>（<code>n, m, q ≤ 10⁵</code>），第 <code>c</code> 种糖果美味度 <code>V_c</code>、第 <code>k</code> 次品尝新奇度 <code>W_k</code>，每次品尝贡献 <code>V_c × W_k</code>；支持单点修改糖果（<code>0 x y</code>）与查询路径 <code>(x, y)</code> 总愉悦值（<code>1 x y</code>）。')],
    [("① 愉悦值增量公式、vis[u] 修改联动与三维块长",
      [C(r'''inline void toggle(int u) {
    int c = C[u];
    if (vis[u]) cur -= V[c] * W[cnt[c]--];
    else cur += V[c] * W[++cnt[c]];
    vis[u] ^= 1;
}
// 按欧拉序长度 2n 取三维块长，按 (bel[l], bel[r], t) 排序
int B = max(1, (int)pow(2.0 * n, 2.0 / 3.0));
for (int i = 1; i <= 2 * n; ++i) bel[i] = (i - 1) / B + 1;
sort(qs + 1, qs + qcnt + 1, [](const Query& x, const Query& y) {
    if (bel[x.l] != bel[y.l]) return bel[x.l] < bel[y.l];
    if (bel[x.r] != bel[y.r]) return bel[x.r] < bel[y.r];
    return x.t < y.t;
});''', "糖果愉悦值增量与三维排序")],
      [P("为什么不能用 <code>L &lt;= st[u] &amp;&amp; st[u] &lt;= R</code> 判定修改是否生效？因为节点 <code>u</code> 的 <code>st[u]</code> 和 <code>ed[u]</code> 可能同时落在 <code>[L, R]</code> 内（已抵消），只有 <code>vis[u]</code> 准确记录它当前是否在路径上；块长必须基于 <code>2n</code> 才能平衡三维指针移动代价。")]),
     ("② 完整可编译程序（洛谷 P4074）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Query {
    int l, r, t, extra, id;
};

struct Mod {
    int pos, val;
};

int n, m, q, timer, qcnt, mcnt;
long long V[MAXN], W[MAXN], ans[MAXN], cur = 0;
int C[MAXN], fa[MAXN], dep[MAXN], sz[MAXN], son[MAXN], top[MAXN];
int st[MAXN], ed[MAXN], ord[MAXN * 2], bel[MAXN * 2], cnt[MAXN];
bool vis[MAXN];
vector<int> g[MAXN];
Query qs[MAXN];
Mod mods[MAXN];

void dfs1(int u, int f) {
    fa[u] = f;
    dep[u] = dep[f] + 1;
    sz[u] = 1;
    ord[++timer] = u;
    st[u] = timer;
    for (int v : g[u]) {
        if (v == f) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
    ord[++timer] = u;
    ed[u] = timer;
}

void dfs2(int u, int t) {
    top[u] = t;
    if (son[u]) dfs2(son[u], t);
    for (int v : g[u]) {
        if (v == fa[u] || v == son[u]) continue;
        dfs2(v, v);
    }
}

int lca(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}

inline void toggle(int u) {
    int c = C[u];
    if (vis[u]) cur -= V[c] * W[cnt[c]--];
    else cur += V[c] * W[++cnt[c]];
    vis[u] ^= 1;
}

inline void apply_mod(int t) {
    int u = mods[t].pos;
    if (vis[u]) {
        toggle(u);
        swap(C[u], mods[t].val);
        toggle(u);
    } else {
        swap(C[u], mods[t].val);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m >> q)) return 0;
    for (int i = 1; i <= m; ++i) cin >> V[i];
    for (int i = 1; i <= n; ++i) cin >> W[i];
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    for (int i = 1; i <= n; ++i) cin >> C[i];
    dfs1(1, 0);
    dfs2(1, 1);

    for (int i = 1; i <= q; ++i) {
        int op, x, y;
        cin >> op >> x >> y;
        if (op == 0) {
            mods[++mcnt] = {x, y};
        } else {
            if (st[x] > st[y]) swap(x, y);
            int p = lca(x, y);
            ++qcnt;
            if (p == x) qs[qcnt] = {st[x], st[y], mcnt, 0, qcnt};
            else qs[qcnt] = {ed[x], st[y], mcnt, p, qcnt};
        }
    }

    int B = max(1, (int)pow(2.0 * n, 2.0 / 3.0));
    for (int i = 1; i <= 2 * n; ++i) bel[i] = (i - 1) / B + 1;
    sort(qs + 1, qs + qcnt + 1, [](const Query& x, const Query& y) {
        if (bel[x.l] != bel[y.l]) return bel[x.l] < bel[y.l];
        if (bel[x.r] != bel[y.r]) return bel[x.r] < bel[y.r];
        return x.t < y.t;
    });

    int L = 1, R = 0, T = 0;
    for (int i = 1; i <= qcnt; ++i) {
        int ql = qs[i].l, qr = qs[i].r, qt = qs[i].t;
        while (L > ql) toggle(ord[--L]);
        while (R < qr) toggle(ord[++R]);
        while (L < ql) toggle(ord[L++]);
        while (R > qr) toggle(ord[R--]);
        while (T < qt) apply_mod(++T);
        while (T > qt) apply_mod(T--);
        if (qs[i].extra) toggle(qs[i].extra);
        ans[qs[i].id] = cur;
        if (qs[i].extra) toggle(qs[i].extra);
    }
    for (int i = 1; i <= qcnt; ++i) cout << ans[i] << '\n';
    return 0;
}''', "洛谷 P4074 树上带修莫队完整代码")],
      [P("复杂度：时间 <code>O((2n)^(5/3))</code>，空间 <code>O(n + m + q)</code>；<code>V[c] * W[k]</code> 与总愉悦值 <code>cur</code> 可达 <code>10¹⁷</code> 级，必须全程 <code>long long</code>。样例修改节点 2 糖果为 1 后，路径 <code>(1, 2)</code> 糖果由 <code>{1, 3, 2}</code> 变为 <code>{1, 3, 1}</code>，愉悦值由 84 变为 27。")]),
    ],
    [P("竞赛用法：树上莫队与带修莫队完全正交，只需把序列带修莫队的 <code>L &lt;= p &amp;&amp; p &lt;= R</code> 换成 <code>vis[u]</code> 即可无缝组合；注意时间指针 <code>T</code> 必须先于 <code>toggle(extra)</code> 移动到目标时刻 <code>qt</code>。")],
    cover="覆盖：树上带修莫队 / 洛谷 P4074 / vis 判定修改",
    tags=["模型：树上带修莫队", "O((2n)^(5/3))", "坑：必须用 vis 判生效"],
    think=[
        ("在 P4074 中，如果某条修改改的是当前询问的 `extra`（即 LCA 节点），时间指针移动时 `vis[extra]` 是 0，不会更新 `cur`，这会导致最后补入 `extra` 时用到旧糖果吗？",
         "结论：绝对不会用到旧糖果，因为 `apply_mod` 始终会执行 `swap(C[u], mods[t].val)`。理由：在主循环里，时间指针 T 已经先一步移动到 `qt`，即使修改节点恰好是 `extra` 且当下 `vis[extra] == 0`，底层的 `C[extra]` 已经被更新为时刻 `qt` 的最新糖果；随后调用 `toggle(extra)` 时读取的正是更新后的 `C[extra]`。常见错路：把 `toggle(extra)` 放在时间指针移动之前，结果补入的是旧时刻的 LCA 颜色。"),
    ],
))

# ================================================================ 易错与动手复现
SEC.append(WARN("树上莫队最容易犯的 4 个错", [
    "<b>错 1：`ord[]` 和 `bel[]` 数组只开了 `MAXN` 而非 `2 * MAXN`。</b>欧拉括号序长度是 2n，数组开小会直接越界踩坏相邻全局变量导致离奇 WA/RE。",
    "<b>错 2：构造询问区间前忘记保证 `st[u] &lt;= st[v]`。</b>若 `st[u] &gt; st[v]` 却直接取 `[ed[u], st[v]]`，会出现左端点大于右端点的非法区间。",
    "<b>错 3：带修树上莫队用区间坐标判断修改生效而非 `vis[u]`。</b>一个节点的进出位置可能全都在 `[L, R]` 内（已抵消），必须只用 `vis[u]` 判断该节点当前是否在路径中生效。",
    "<b>错 4：补入 LCA 后忘记再次 `toggle(extra)` 撤销，或在边权下放问题里错误地补入了 LCA。</b>前者污染后续所有询问，后者会多算一条 LCA 的父边。",
]))

SEC.append(REPRO(
    "手画一棵 7 个节点的树，手写出它的 14 位欧拉括号序，分别挑一组祖孙点对和一组跨分支点对，肉眼核对区间内出现 1 次的点与 LCA 补点。",
    "独立写出 SP10707，再给它加上单点修改升级为 P4074，用 O(nm) 暴力爬树路径对拍 500 组随机树（含链状树和菊花图）。",
))

# ================================================================ 数学补给
M = MATH("欧拉括号序路径映射的充要性证明与复杂度", [
    P("设树以 1 为根，按先序遍历生成欧拉括号序 `ord[1..2n]`，节点 x 首次出现于 `st[x]`，回溯离开于 `ed[x]`。易知 x 是 y 的真祖先当且仅当 `st[x] &lt; st[y] &lt; ed[y] &lt; ed[x]`；x 与 y 无祖孙关系当且仅当 `[st[x], ed[x]]` 与 `[st[y], ed[y]]` 完全不相交。"),
    P("对于满足 `st[u] &lt;= st[v]` 且 `p = lca(u, v) != u` 的两点，必然有 `st[u] &lt; ed[u] &lt; st[v] &lt; ed[v]`。任取树上节点 w，考察 `st[w]` 与 `ed[w]` 落入闭区间 `I = [ed[u], st[v]]` 的次数："),
    L([
        "若 w 是 p 或 p 的祖先：`st[w] &lt; st[u] &lt; ed[u]` 且 `ed[w] &gt; ed[v] &gt; st[v]`，两端点全在 I 外，出现 0 次。",
        "若 w 在路径 u → p（不含 p）上：w 是 u 的祖先但不是 v 的祖先，故 `st[w] &lt;= st[u] &lt; ed[u] &lt;= ed[w] &lt; st[v]`，仅 `ed[w] ∈ I`，出现 1 次。",
        "若 w 在路径 p → v（不含 p）上：w 是 v 的祖先但不是 u 的祖先，故 `ed[u] &lt; st[w] &lt;= st[v] &lt;= ed[w]`，仅 `st[w] ∈ I`，出现 1 次。",
        "其余任意节点 w：其区间 `[st[w], ed[w]]` 要么完全包含在 I 内（出现 2 次），要么与 I 完全不相交（出现 0 次）。",
    ]),
    P("因此区间 I 内出现奇数次的节点集合加上 `{p}` 精确等于简单路径 (u, v)。算法整体复杂度与长度 2n 的序列莫队完全一致：无修 O(n sqrt(m))，带修 O((2n)^(5/3))。"),
])

# ================================================================ 自测清单
CHECK = [
    "能不看笔记写出欧拉括号序的 DFS，并严格证明祖孙与跨分支两类路径的区间映射公式。",
    "能解释为何树上莫队只需一个 `toggle(u)` 函数就能统一处理四指针移动与 LCA 特判。",
    "能准确区分「子树莫队（DFS 序）」「路径莫队（欧拉括号序）」以及「树上带修莫队（`vis[u]` 判修改）」的适用场景。",
]

# ================================================================ 挑战题 1：CF375D
CH1 = CH(
    "Tree and Queries（子树出现次数 >= k 的颜色种数）", "CF375D", "提高+/省选-",
    "https://www.luogu.com.cn/problem/CF375D",
    [P("给定一棵以 1 为根、含 n 个节点的有根树（1 &lt;= n, m &lt;= 1e5），每个节点 i 有一种颜色 c_i（1 &lt;= c_i &lt;= 1e5）。进行 m 次询问 `(v, k)`，求以 v 为根的子树中，出现次数 &gt;= k 的颜色有多少种。")],
    sample="输入：\n8 5\n1 2 2 3 3 2 3 3\n1 2\n1 5\n2 3\n2 4\n5 6\n5 7\n5 8\n1 2\n1 3\n1 4\n2 3\n5 3\n\n输出：\n2\n2\n1\n0\n1",
    hint=[
        "本题只查询子树而非路径，不需要长度 2n 的欧拉括号序，长度 n 的普通 DFS 序 `[dfn[v], dfn[v] + sz[v] - 1]` 就足够了！",
        "如何 O(1) 维护「出现次数 &gt;= k 的颜色种数」？开一个数组 `ge[x]` 表示当前出现次数 &gt;= x 的颜色个数：当某种颜色频次从 c-1 增至 c 时，只有 `ge[c]` 会加 1！",
    ],
    idea=[
        "从根节点 1 做一次 DFS，记录每个节点的入栈序 `dfn[u]`、子树大小 `sz[u]` 以及序上对应的颜色 `seq[dfn[u]] = c[u]`。于是询问 `(v, k)` 转化为序列区间 `[dfn[v], dfn[v] + sz[v] - 1]` 中频次 &gt;= k 的颜色种数。",
        "维护两个数组：`cnt[col]` 表示颜色 `col` 在当前区间的出现次数，`ge[x]` 表示当前出现次数 &gt;= x 的颜色总种数。",
        "加入颜色 `col`：`++cnt[col]; ++ge[cnt[col]];`（因为只有阈值恰好等于新频次的 `ge` 跨越门槛）；删除颜色 `col`：`--ge[cnt[col]]; --cnt[col];`。回答 `(v, k)` 时直接输出 `k &lt;= n ? ge[k] : 0`！套用普通序列莫队，总复杂度 O((n + m) sqrt(n))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Query {
    int l, r, k, id;
};

int n, m, timer, B;
int col[MAXN], dfn[MAXN], sz[MAXN], seq[MAXN], bel[MAXN];
int cnt[MAXN], ge[MAXN], ans[MAXN];
vector<int> g[MAXN];
Query qs[MAXN];

void dfs(int u, int fa) {
    dfn[u] = ++timer;
    seq[timer] = col[u];
    sz[u] = 1;
    for (int v : g[u]) {
        if (v == fa) continue;
        dfs(v, u);
        sz[u] += sz[v];
    }
}

inline void add(int c) {
    ++cnt[c];
    ++ge[cnt[c]];
}

inline void del(int c) {
    --ge[cnt[c]];
    --cnt[c];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) cin >> col[i];
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    dfs(1, 0);

    for (int i = 1; i <= m; ++i) {
        int v, k;
        cin >> v >> k;
        qs[i] = {dfn[v], dfn[v] + sz[v] - 1, k, i};
    }
    B = max(1, (int)sqrt(n));
    for (int i = 1; i <= n; ++i) bel[i] = (i - 1) / B + 1;
    sort(qs + 1, qs + m + 1, [](const Query& x, const Query& y) {
        if (bel[x.l] != bel[y.l]) return bel[x.l] < bel[y.l];
        return (bel[x.l] & 1) ? (x.r < y.r) : (x.r > y.r);
    });

    int L = 1, R = 0;
    for (int i = 1; i <= m; ++i) {
        int ql = qs[i].l, qr = qs[i].r;
        while (L > ql) add(seq[--L]);
        while (R < qr) add(seq[++R]);
        while (L < ql) del(seq[L++]);
        while (R > qr) del(seq[R--]);
        ans[qs[i].id] = (qs[i].k <= n ? ge[qs[i].k] : 0);
    }
    for (int i = 1; i <= m; ++i) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("++cnt[c]; ++ge[cnt[c]];", "后缀计数技巧：频次单步 +1 时仅在新的频次位置把后缀和 `ge` 加 1，实现 O(1) 维护「出现次数 >= k 的种类数」。"),
        ("--ge[cnt[c]]; --cnt[c];", "删除时顺序必须先减 `ge[cnt[c]]` 再减 `cnt[c]`，与加入顺序严格对称。"),
        ("qs[i].k <= n ? ge[qs[i].k] : 0", "若询问的 k 大于树节点总数 n，直接输出 0，避免下标越界访问 `ge[k]`。"),
    ],
    pitfalls=[
        "题目中询问的 k 可能大于 n（最大可达 1e5），不加 `k &lt;= n` 特判可能越界；若 k = 0 需注意（本题 1 &lt;= k &lt;= 1e5）。",
        "删点时把 `--cnt[c]` 写在 `--ge[cnt[c]]` 之前会导致错位一个下标，整个计数表立刻崩盘。",
    ],
)

# ================================================================ 挑战题 2：CF852I
CH2 = CH(
    "Dating（树上路径不同性别同喜好配对数）", "CF852I", "提高+/省选-",
    "https://www.luogu.com.cn/problem/CF852I",
    [P("给定一棵含 n 个节点的树（1 &lt;= n &lt;= 1e5），每个节点 i 住着一个人，拥有性别 g_i ∈ {0, 1}（0 为女生、1 为男生）与最喜欢的数字 f_i（1 &lt;= f_i &lt;= 1e9）。有 q 次询问（1 &lt;= q &lt;= 1e5），每次给出两个节点 a、b，求 a 到 b 的简单路径上有多少对节点 (u, v) 满足性别不同且最喜欢的数字相同。")],
    sample="输入：\n5\n1 0 1 0 1\n7 7 7 2 7\n1 2\n2 3\n2 4\n4 5\n2\n1 3\n1 5\n\n输出：\n2\n2",
    hint=[
        "标准树上路径莫队（欧拉括号序 + LCA），只是把「不同颜色计数」换成「分性别桶配对计数」。",
        "开两个桶 `cnt[0][f]` 与 `cnt[1][f]`。往路径中加入一个性别为 g、喜好为 f 的人时，他能和当前路径上多少个已存在的人配成新的一对？",
    ],
    idea=[
        "先对所有人的喜好数字 `f[1..n]` 做离散化，压缩到 `1..U`。用重链剖分求 LCA 并生成长度 2n 的欧拉括号序。",
        "维护 `cnt[0][f]`（当前路径中喜好为 f 的女生数）与 `cnt[1][f]`（男生数），以及当前合法配对总数 `cur`（`long long`，最大可达 (n/2)^2 = 2.5e9）。",
        "在 `toggle(u)` 中：若 u 当前不在路径中（加入），先 `cur += cnt[gender[u] ^ 1][fav[u]]`，再 `++cnt[gender[u]][fav[u]]`；若 u 当前在路径中（移出），先 `--cnt[gender[u]][fav[u]]`，再 `cur -= cnt[gender[u] ^ 1][fav[u]]`。回答跨分支询问时照常临时 `toggle(extra)`，记答案再撤销。总复杂度 O(n sqrt(q))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Query {
    int l, r, extra, id;
};

int n, q, timer, B;
int gender[MAXN], fav[MAXN];
int fa[MAXN], dep[MAXN], sz[MAXN], son[MAXN], top[MAXN];
int st[MAXN], ed[MAXN], ord[MAXN * 2], bel[MAXN * 2];
int cnt[2][MAXN];
bool vis[MAXN];
long long cur = 0, ans[MAXN];
vector<int> g[MAXN];
Query qs[MAXN];

void dfs1(int u, int f) {
    fa[u] = f;
    dep[u] = dep[f] + 1;
    sz[u] = 1;
    ord[++timer] = u;
    st[u] = timer;
    for (int v : g[u]) {
        if (v == f) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
    ord[++timer] = u;
    ed[u] = timer;
}

void dfs2(int u, int t) {
    top[u] = t;
    if (son[u]) dfs2(son[u], t);
    for (int v : g[u]) {
        if (v == fa[u] || v == son[u]) continue;
        dfs2(v, v);
    }
}

int lca(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}

inline void toggle(int u) {
    int gd = gender[u], f = fav[u];
    if (vis[u]) {
        --cnt[gd][f];
        cur -= cnt[gd ^ 1][f];
    } else {
        cur += cnt[gd ^ 1][f];
        ++cnt[gd][f];
    }
    vis[u] ^= 1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) cin >> gender[i];
    vector<int> vals(n);
    for (int i = 1; i <= n; ++i) {
        cin >> fav[i];
        vals[i - 1] = fav[i];
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    for (int i = 1; i <= n; ++i) {
        fav[i] = (int)(lower_bound(vals.begin(), vals.end(), fav[i]) - vals.begin()) + 1;
    }
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    dfs1(1, 0);
    dfs2(1, 1);

    cin >> q;
    for (int i = 1; i <= q; ++i) {
        int u, v;
        cin >> u >> v;
        if (st[u] > st[v]) swap(u, v);
        int p = lca(u, v);
        if (p == u) qs[i] = {st[u], st[v], 0, i};
        else qs[i] = {ed[u], st[v], p, i};
    }

    B = max(1, (int)(2 * n / max(1.0, sqrt(q))));
    for (int i = 1; i <= 2 * n; ++i) bel[i] = (i - 1) / B + 1;
    sort(qs + 1, qs + q + 1, [](const Query& x, const Query& y) {
        if (bel[x.l] != bel[y.l]) return bel[x.l] < bel[y.l];
        return (bel[x.l] & 1) ? (x.r < y.r) : (x.r > y.r);
    });

    int L = 1, R = 0;
    for (int i = 1; i <= q; ++i) {
        int ql = qs[i].l, qr = qs[i].r;
        while (L > ql) toggle(ord[--L]);
        while (R < qr) toggle(ord[++R]);
        while (L < ql) toggle(ord[L++]);
        while (R > qr) toggle(ord[R--]);
        if (qs[i].extra) toggle(qs[i].extra);
        ans[qs[i].id] = cur;
        if (qs[i].extra) toggle(qs[i].extra);
    }
    for (int i = 1; i <= q; ++i) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("cur += cnt[gd ^ 1][f]; ++cnt[gd][f];", "异类配对只与异性桶 `gd ^ 1` 相乘，增量维护 O(1) 完成。"),
        ("long long cur = 0, ans[MAXN];", "一条路径上最多 5e4 男生和 5e4 女生喜好相同，配对总数可达 2.5e9，必须使用 64 位整数 `long long`。"),
    ],
    pitfalls=[
        "最容易爆 `int`：答案上限为 (n/2)^2 = 2.5e9，略微超过 32 位有符号整数上限 2.14e9，务必全程用 `long long`。",
        "忘记对 1e9 范围的 `f_i` 离散化会导致开桶直接 MLE/RE。",
    ],
)

LESSONS = [LESSON(
    116, "树上莫队",
    "用长度为 2n 的欧拉括号序将树上任意简单路径映射为连续区间，结合 LCA 特判与 `vis` 异或翻转，统一解决树上路径统计、子树莫队与树上带修莫队问题。",
    80, ["树上莫队", "欧拉序", "LCA"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 树上莫队", "SP10707 COT2 与 WC2013 糖果公园"],
)]
