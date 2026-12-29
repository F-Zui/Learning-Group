# -*- coding: utf-8 -*-
"""第 77 节 · 虚树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "一类树上多组询问问题会给出总点数很大（<code>n ≤ 5×10<sup>5</sup></code>）的树，每次询问只关心其中 <code>k</code> 个<b>关键点</b>，且保证所有询问的 <code>Σ k ≤ 5×10<sup>5</sup></code>。"
    "若每组询问都在整棵原树上跑一次 <code>O(n)</code> 树形 DP，总复杂度会退化为 <code>O(qn)</code> 直接超时。"
    "<b>虚树</b>只提取这 <code>k</code> 个关键点以及它们两两之间的最近公共祖先（LCA），把无关的链与分支全部压缩掉，使单次建树与 DP 复杂度降至 <code>O(k log k)</code>。"
))
SEC.append(Q(
    "核心跃迁：按 DFS 序排序后，所有两两 LCA 全部出现在相邻关键点之间；虚树点数严格不超过 2k - 1，把单次树形 DP 从 O(n) 压缩到 O(k)。"
))

# ================================================================ 主题 1：虚树与单调栈建树
SEC.append(INTRO(
    "虚树：仅保留关键点与分叉 LCA 的浓缩骨架",
    what=[
        P("给定原树与关键点集合 <code>S</code>（<code>|S| = k</code>），<b>虚树</b>是由集合 <code>S ∪ {LCA(u, v) | u, v ∈ S}</code> 构成的极小连通树结构：虚树中若 <code>u</code> 是 <code>v</code> 的父亲，则 <code>u</code> 是 <code>v</code> 在虚树点集中的最近原树真祖先，边 <code>(u, v)</code> 代表原树上的整条路径 <code>u → v</code>。"),
    ],
    can=[L([
        "<b>压缩单次询问规模</b>：点数 <code>≤ 2k - 1</code>，建树耗时 <code>O(k log k)</code>（瓶颈在排序与求 LCA）；",
        "<b>支持原树上各类树形 DP / 贪心</b>：将原树路径的边权和、最小边权、路径点数等汇总到虚树边上，在虚树上直接转移；",
        "<b>适用前提</b>：题目必须保证所有询问的关键点总数 <code>Σ k</code> 在线性对数范围内，且每组询问结束后只能清空虚树涉及到的点（严禁 <code>memset</code> 整棵树）。",
    ])],
    frame=[
        C(r'''// 单调栈维护当前虚树的最右链（栈底固定放原树根 1）
void insertNode(int x) {
    if (top == 1) { stk[++top] = x; return; }
    int lca = getLCA(x, stk[top]);
    if (lca == stk[top]) { stk[++top] = x; return; }
    while (top > 1 && dep[stk[top - 1]] >= dep[lca]) {
        vg[stk[top - 1]].push_back(stk[top]);
        --top;
    }
    if (lca != stk[top]) {
        vg[lca].push_back(stk[top]);
        stk[top] = lca;
    }
    stk[++top] = x;
}''', "单调栈增量插入建虚树骨架"),
        T(["关键量 / 数组", "含义与清空规则"], [
            ["<code>dfn[u], dep[u]</code>", "原树 DFS 序与深度，一次预处理全程复用"],
            ["<code>stk[1..top]</code>", "单调栈，存储当前虚树最右链上的点，按 <code>dep</code> 严格递增"],
            ["<code>isKey[u]</code>", "标记是否为本次询问的关键点，必须在虚树 DFS 回溯时逐点清零"],
            ["<code>vg[u]</code>", "虚树有向邻接表，必须在虚树 DFS 回溯时顺手 <code>vg[u].clear()</code>"],
        ]),
        DIAG("stack", cap="单调栈维护虚树最右链（准备插入 x=7，其与栈顶 6 的 LCA 为 2）",
             items=["1 (根)", "2 (=LCA)", "5 (将被弹出)", "6 (栈顶，先弹出连 5->6)"],
             top=3, hl=[2, 3], note="依次弹出 6、5 并连边 5->6、2->5 后，栈顶落回 2，再把新点 7 压栈"),
    ],
    cover="覆盖：虚树定义 / 能力 / 单调栈框架",
    think=[
        ("多组询问反复建虚树时，为什么绝对不能用 memset 清空 isKey 或邻接表 head？",
         "结论：一旦对大小为 n 的数组执行 memset，每组询问就会付出 O(n) 的固定清空代价，q 组询问总时间直接退化回 O(qn) 导致 TLE。理由：虚树的复杂度优势完全依赖每组询问只碰 O(k) 个点，因此所有在询问中修改过的数组（isKey、vg、dp 等）都必须在本次虚树 DFS 回溯或收集过的节点列表里按点清空。常见错路：只记得清空 vg[u] 却忘了清空 isKey[u]，导致上一组询问的关键点污染下一组询问的答案。"),
    ],
))

SEC.append(DERIVE(
    "虚树的关键推导：为什么点数至多 2k - 1 且单调栈一定正确",
    [P("问题：<code>k</code> 个点两两组合有 <code>k(k-1)/2</code> 对，为什么它们产生的所有 LCA 不会多达 <code>O(k<sup>2</sup>)</code> 个？单调栈弹栈连边为何不会遗漏任何一条虚树边？")],
    [("① 相邻 LCA 定理与点数上界",
      [P("将 <code>k</code> 个关键点按原树 DFS 序排成 <code>a<sub>1</sub>, a<sub>2</sub>, ..., a<sub>k</sub></code>。对任意 <code>i &lt; j</code>，记 <code>w = LCA(a<sub>i</sub>, a<sub>j</sub>)</code>，则在 DFS 序从 <code>a<sub>i</sub></code> 走到 <code>a<sub>j</sub></code> 的过程中，必然存在某个相邻对 <code>(a<sub>p</sub>, a<sub>p+1</sub>)</code> 恰好跨出 <code>w</code> 的两个不同儿子子树，使得 <code>LCA(a<sub>p</sub>, a<sub>p+1</sub>) = w</code>。")],
      [P("验证：全部不同 LCA 都已包含在仅有的 <code>k - 1</code> 个相邻对的 LCA 中，故虚树总点数不超过 <code>k + (k - 1) = 2k - 1</code>。")]),
     ("② 单调栈的不变量：栈中元素构成当前最右链",
      [P("由于按 DFS 序依次插入关键点，新点 <code>x</code> 永远落在已插入部分的最右侧。求出 <code>lca = LCA(stk[top], x)</code> 后，所有深度大于 <code>dep[lca]</code> 的栈顶节点，其整个子树在 DFS 序上都已经完全结束，未来不可能再挂入新点，因此可以在弹栈瞬间确定它们的虚树父边。")],
      [P("验证：当 <code>dep[stk[top - 1]] &lt; dep[lca] &lt; dep[stk[top]]</code> 时，说明 <code>lca</code> 原本不在栈中，需把刚留下的 <code>stk[top]</code> 挂在 <code>lca</code> 下，并用 <code>lca</code> 替换栈顶以继续维护最右链。")]),
     ("③ 收尾清栈",
      [P("全部关键点插入完毕后，栈中仍剩最后一条最右链，从栈底到栈顶（或从栈顶向下）把 <code>stk[i - 1] → stk[i]</code> 全部连完，虚树即构建完成。")],
      [P("验证：若根节点 <code>1</code> 本身就在关键点中，初始化栈底放入 <code>1</code> 后跳过第一个点 <code>a[0] == 1</code>，避免连出 <code>1 → 1</code> 的自环。")])],
    [P("结论：按 DFS 序排序后单调栈建虚树，单次点数 <code>≤ 2k</code>（含根），建树时间 <code>O(k log k)</code>，每条边恰好被连出一次。")],
    cover="覆盖：相邻 LCA 定理 / 单调栈不变量",
    think=[
        ("单调栈建虚树时，如果原树根节点 1 不是关键点，为什么很多题仍习惯先把 1 压入栈底？",
         "结论：把 1 放进栈底能保证整棵虚树永远是一棵以 1 为根的连通树，无需处理栈空或记录虚树实际根节点。理由：对于像消耗战这类问题，需要断开 1 到所有关键点的路径，1 本身就是必须保留的起点；对于不需要 1 的题目，只要不把 1 标为 isKey[1] = true，在 DP 汇总时忽略非关键点的自身贡献即可。常见错路：把 1 放进栈底后又把关键点数组里的 1 再插入一次，导致建出 1 -> 1 自环引发 DFS 无限递归爆栈。"),
    ],
))

SEC.append(WALK(
    "虚树落地：单调栈建树与消耗战 DP",
    [P('例题 · [SDOI2011] 消耗战 · <a href="https://www.luogu.com.cn/problem/P2495" target="_blank" rel="noopener">洛谷 P2495</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n ≤ 2.5×10<sup>5</sup></code> 点的带权树，<code>m</code> 次询问每次给出 <code>k</code> 个资源岛（<code>Σ k ≤ 5×10<sup>5</sup></code>，且 1 号点非资源岛），求切断若干条边使 1 号点与所有资源岛均不连通的最小总代价。')],
    [("① 预处理到根最小边权与单调栈建树流程",
      [C(r'''long long dfsDP(int u) {
    long long sum = 0;
    for (int v : vg[u]) sum += dfsDP(v);
    vg[u].clear();                      // 边回溯边清空虚树邻接表
    long long res = isKey[u] ? minW[u] : min(minW[u], sum);
    isKey[u] = false;                   // 同步清空关键点标记
    return res;
}''', "虚树 DP 与零 memset 清理"),
       DIAG("flow", cap="单调栈建虚树与消耗战 DP 流程", items=[
           "预处理 dep, dfn, 倍增 LCA 与到根路径最小边权 minW[u]",
           "读入 k 个关键点，按 dfn 排序并标记 isKey[x] = true",
           {"c": "stk[top = 1] = 1; for (int x : h) insertNode(x);", "t": "单调栈增量弹栈连边"},
           "连接栈内残余最右链边，执行 dfsDP(1) 并随手清空 vg 与 isKey",
       ])],
      [P("每条虚树边 <code>u → v</code> 对应的原树链只需切其上最便宜的一条边，而 <code>minW[v]</code> 已覆盖从 <code>1</code> 到 <code>v</code> 的最小边权，更进一步地，关键点必切，所以遇到 <code>isKey[u]</code> 直接返回 <code>minW[u]</code>。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 250005;
const long long INF = 1e18;

int n, m;
vector<pair<int, int>> g[MAXN];
vector<int> vg[MAXN];
int dep[MAXN], dfn[MAXN], timer;
int anc[19][MAXN];
long long minW[MAXN];
int h[MAXN], stk[MAXN], top;
bool isKey[MAXN];

void dfsInit(int u, int f) {
    dfn[u] = ++timer;
    anc[0][u] = f;
    for (int j = 1; j < 19; ++j) anc[j][u] = anc[j - 1][anc[j - 1][u]];
    for (auto [v, w] : g[u]) {
        if (v == f) continue;
        dep[v] = dep[u] + 1;
        minW[v] = min(minW[u], (long long)w);
        dfsInit(v, u);
    }
}

int getLCA(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);
    int diff = dep[u] - dep[v];
    for (int j = 0; j < 19; ++j)
        if ((diff >> j) & 1) u = anc[j][u];
    if (u == v) return u;
    for (int j = 18; j >= 0; --j)
        if (anc[j][u] != anc[j][v]) {
            u = anc[j][u];
            v = anc[j][v];
        }
    return anc[0][u];
}

void insertNode(int x) {
    if (top == 1) { stk[++top] = x; return; }
    int lca = getLCA(x, stk[top]);
    if (lca == stk[top]) { stk[++top] = x; return; }
    while (top > 1 && dep[stk[top - 1]] >= dep[lca]) {
        vg[stk[top - 1]].push_back(stk[top]);
        --top;
    }
    if (lca != stk[top]) {
        vg[lca].push_back(stk[top]);
        stk[top] = lca;
    }
    stk[++top] = x;
}

long long dfsDP(int u) {
    long long sum = 0;
    for (int v : vg[u]) sum += dfsDP(v);
    vg[u].clear();
    long long res = isKey[u] ? minW[u] : min(minW[u], sum);
    isKey[u] = false;
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }
    minW[1] = INF;
    dep[1] = 1;
    dfsInit(1, 0);
    cin >> m;
    while (m--) {
        int k;
        cin >> k;
        for (int i = 1; i <= k; ++i) {
            cin >> h[i];
            isKey[h[i]] = true;
        }
        sort(h + 1, h + k + 1, [](int a, int b) { return dfn[a] < dfn[b]; });
        top = 0;
        stk[++top] = 1;
        for (int i = 1; i <= k; ++i) insertNode(h[i]);
        while (top > 1) {
            vg[stk[top - 1]].push_back(stk[top]);
            --top;
        }
        long long ans = 0;
        for (int v : vg[1]) ans += dfsDP(v);
        vg[1].clear();
        cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P2495）")],
      [P("预处理 <code>O(n log n)</code>，总查询时间 <code>O(Σ k log n)</code>；根 <code>1</code> 的 <code>minW[1]</code> 设为 <code>INF</code>，直接累加 <code>vg[1]</code> 所有儿子的 <code>dfsDP(v)</code> 即可。")])],
    [P("竞赛用法：多组询问给出总和受限的关键点集合时，立即考虑虚树；若只需切掉根到关键点的路径，直接维护到根最小边权 <code>minW[u]</code> 即可省去在虚树边上算区间最小值。")],
    cover="覆盖：洛谷 P2495 / 单调栈虚树 + DP",
    tags=["模型：虚树最小割 DP", "O((n + Σk) log n)", "坑：边回溯边清空"],
    think=[
        ("在 P2495 消耗战中，如果关键点 v 是另一个关键点 u 的后代，为什么 dfsDP(u) 直接返回 minW[u] 而无需累加 v 的子树结果？",
         "结论：为了切断 1 到 u 的路径，必须在 1 到 u 的链上至少删一条边，而一旦这条链被切断，u 子树里的所有后代关键点 v 也自动与 1 断开，不再需要额外花费。理由：注意我们在 dfsDP(u) 中依然先循环调用了 dfsDP(v)（用于把 v 子树的 vg 和 isKey 清干净），只是最后取 res 时直接取 minW[u] 忽略 sum。常见错路：遇到 isKey[u] 直接提前 return minW[u] 而跳过了递归子树，导致后代节点的 vg[v] 和 isKey[v] 没有清空，下一组询问立刻 WA。"),
    ],
))

# ================================================================ 主题 2：二次排序法建虚树
SEC.append(INTRO(
    "二次排序法建虚树：10 行零栈逻辑的极简建树模板",
    what=[
        P("不想在考场上记单调栈的各种 <code>if/while</code> 分类边界时，可直接采用<b>二次排序建树法</b>：先把关键点按 <code>dfn</code> 排序，把所有相邻两点的 LCA 塞进数组，再按 <code>dfn</code> 排一次序并去重，最后相邻两点直接连 <code>LCA(p[i-1], p[i]) → p[i]</code>。"),
    ],
    can=[L([
        "<b>代码极简不易写挂</b>：核心建树仅约 10 行，无需任何弹栈或栈顶特判，极适合高压考场快速成型；",
        "<b>复杂度同阶</b>：仅多一次对 <code>2k</code> 个点的排序与 <code>unique</code>，依然是 <code>O(k log k)</code>。",
    ])],
    frame=[
        C(r'''sort(p.begin(), p.end(), cmpDfn);
int sz0 = p.size();
for (int i = 1; i < sz0; ++i) p.push_back(getLCA(p[i - 1], p[i]));
sort(p.begin(), p.end(), cmpDfn);
p.erase(unique(p.begin(), p.end()), p.end());
for (int i = 1; i < (int)p.size(); ++i) {
    int fa = getLCA(p[i - 1], p[i]);
    vg[fa].push_back(p[i]);
}''', "二次排序法建虚树完整骨架"),
        DIAG("compare", cap="单调栈建树 vs 二次排序建树",
             left=("单调栈建虚树", [
                 "只需排序 1 次，求 LCA 约 k 次",
                 "常数略优，点集规模紧贴 2k",
                 "需仔细处理栈顶替换与残余栈清理",
                 "若原树根 1 在关键点中需防自环",
             ]),
             right=("二次排序建虚树", [
                 "排序 2 次，求 LCA 约 3k 次",
                 "常数略大但完全在同一复杂度量级",
                 "无任何分类讨论，10 行零失误",
                 "去重后天然无自环，p[0] 即虚树根",
             ])),
    ],
    cover="覆盖：二次排序法 / 两种建树对比",
))

SEC.append(DERIVE(
    "二次排序法的关键推导：为什么 LCA(p[i-1], p[i]) 恰好就是 p[i] 的虚树父亲",
    [P("问题：去重后得到的虚树点集 <code>p[0..m-1]</code> 已按 <code>dfn</code> 严格递增排列，为什么只看紧邻的前驱 <code>p[i-1]</code> 就能精确找到 <code>p[i]</code> 在虚树中的父亲？")],
    [("① 封闭性保证父亲一定在点集内",
      [P("第一次排序后加入了所有相邻关键点的 LCA，由相邻 LCA 定理知，去重后的点集 <code>p</code> 对 LCA 运算封闭（任意两点 LCA 都在 <code>p</code> 中），且 <code>p[0]</code> 是整个点集的共同祖先（虚树根）。")],
      [P("验证：对任意 <code>i ≥ 1</code>，<code>fa = LCA(p[i-1], p[i])</code> 必定属于 <code>p</code>，且 <code>dfn[fa] &lt; dfn[p[i]]</code>。")]),
     ("② 最近真祖先性质（分两种情况）",
      [P("若 <code>p[i-1]</code> 是 <code>p[i]</code> 的祖先，则 <code>LCA(p[i-1], p[i]) = p[i-1]</code>，因按 DFS 序紧邻，二者之间不可能夹着更深的祖先，故 <code>p[i-1]</code> 就是父亲。若 <code>p[i-1]</code> 不是 <code>p[i]</code> 的祖先，则 <code>p[i-1]</code> 属于 <code>fa</code> 另一棵刚结束的儿子子树，若 <code>fa</code> 下方还存在 <code>p[i]</code> 的真祖先 <code>z ∈ p</code>，则 <code>z</code> 的 DFS 序一定夹在 <code>p[i-1]</code> 与 <code>p[i]</code> 之间，与二者相邻矛盾！")],
      [P("验证：因此在两种情况下，<code>LCA(p[i-1], p[i])</code> 都唯一等于 <code>p[i]</code> 在虚树里的父亲，每个 <code>p[i] (i ≥ 1)</code> 恰好连入一条父边，绝无重边与漏边。")])],
    [P("结论：二次排序法利用 DFS 序相邻性与点集对 LCA 的封闭性，只需 <code>fa = LCA(p[i-1], p[i])</code> 即可一次性连出全部 <code>m - 1</code> 条虚树边。")],
    cover="覆盖：二次排序法正确性证明",
    think=[
        ("二次排序法中，如果忘记做 unique 去重直接执行连边循环，会发生什么？",
         "结论：若不去重，数组中会出现相邻相等元素 p[i-1] == p[i]，进而算出 fa = LCA(x, x) = x 并连出自环边 x -> x，后续 DFS 直接无限递归 RE。理由：第一次加入相邻 LCA 时，多个相邻对可能产生同一个公共祖先，或者 LCA 本身就是已有的关键点，因此第二次排序后必须立刻执行 erase(unique(...)) 消除重复节点。常见错路：只对最初输入的关键点去重，却忘了在加入相邻 LCA 后再去重。"),
    ],
))

SEC.append(WALK(
    "用法 · 二次排序建虚树与三类路径统计（和 / 最短 / 最长）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4103" target="_blank" rel="noopener">洛谷 P4103 [HEOI2014] 大工程</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n ≤ 10<sup>6</sup></code> 点无权树，<code>q</code> 次询问每次给出 <code>k</code> 个关键点（<code>Σ k ≤ 10<sup>6</sup></code>），求这 <code>k</code> 个点两两之间所有路径的：长度总和、最短路径长度、最长路径长度。')],
    [("① 虚树边权与三项同步 DP",
      [C(r'''void dfsDP(int u) {
    subCnt[u] = isKey[u];
    mn[u] = isKey[u] ? 0 : INF;
    mx[u] = isKey[u] ? 0 : -INF;
    for (int v : vg[u]) {
        dfsDP(v);
        int w = dep[v] - dep[u];
        sumAns += 1LL * w * subCnt[v] * (curK - subCnt[v]);
        if (mn[u] < INF && mn[v] < INF) minAns = min(minAns, mn[u] + mn[v] + w);
        if (mx[u] > -INF && mx[v] > -INF) maxAns = max(maxAns, mx[u] + mx[v] + w);
        mn[u] = min(mn[u], mn[v] + w);
        mx[u] = max(mx[u], mx[v] + w);
        subCnt[u] += subCnt[v];
    }
    vg[u].clear();
    isKey[u] = false;
}''', "虚树同步求距离和 / 最小值 / 最大值")],
      [P("边 <code>(u, v)</code> 被经过的次数恰好是两侧关键点数的乘积 <code>subCnt[v] × (curK - subCnt[v])</code>；最短与最长路径则在合并儿子 <code>v</code> 前用当前已扫描子树极值与 <code>v</code> 拼合。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
const int INF = 1e9;

int n, q, curK;
int head[MAXN], to[MAXN << 1], nxt[MAXN << 1], ecnt;
int fa[MAXN], dep[MAXN], sz[MAXN], son[MAXN], top[MAXN], dfn[MAXN], timer;
vector<int> vg[MAXN];
bool isKey[MAXN];
int subCnt[MAXN], mn[MAXN], mx[MAXN];
long long sumAns;
int minAns, maxAns;

inline void addEdge(int u, int v) {
    to[++ecnt] = v; nxt[ecnt] = head[u]; head[u] = ecnt;
}

void dfs1(int u, int f) {
    fa[u] = f; dep[u] = dep[f] + 1; sz[u] = 1;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (v == f) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void dfs2(int u, int t) {
    top[u] = t; dfn[u] = ++timer;
    if (son[u]) dfs2(son[u], t);
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (v != fa[u] && v != son[u]) dfs2(v, v);
    }
}

inline int getLCA(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}

void dfsDP(int u) {
    subCnt[u] = isKey[u];
    mn[u] = isKey[u] ? 0 : INF;
    mx[u] = isKey[u] ? 0 : -INF;
    for (int v : vg[u]) {
        dfsDP(v);
        int w = dep[v] - dep[u];
        sumAns += 1LL * w * subCnt[v] * (curK - subCnt[v]);
        if (mn[u] < INF && mn[v] < INF) minAns = min(minAns, mn[u] + mn[v] + w);
        if (mx[u] > -INF && mx[v] > -INF) maxAns = max(maxAns, mx[u] + mx[v] + w);
        mn[u] = min(mn[u], mn[v] + w);
        mx[u] = max(mx[u], mx[v] + w);
        subCnt[u] += subCnt[v];
    }
    vg[u].clear();
    isKey[u] = false;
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
    dfs2(1, 1);
    cin >> q;
    auto cmp = [](int a, int b) { return dfn[a] < dfn[b]; };
    while (q--) {
        cin >> curK;
        vector<int> p(curK);
        for (int i = 0; i < curK; ++i) {
            cin >> p[i];
            isKey[p[i]] = true;
        }
        sort(p.begin(), p.end(), cmp);
        int sz0 = (int)p.size();
        for (int i = 1; i < sz0; ++i) p.push_back(getLCA(p[i - 1], p[i]));
        sort(p.begin(), p.end(), cmp);
        p.erase(unique(p.begin(), p.end()), p.end());
        for (int i = 1; i < (int)p.size(); ++i) {
            vg[getLCA(p[i - 1], p[i])].push_back(p[i]);
        }
        sumAns = 0;
        minAns = INF;
        maxAns = 0;
        dfsDP(p[0]);
        cout << sumAns << ' ' << minAns << ' ' << maxAns << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P4103）")],
      [P("<code>n = 10<sup>6</sup></code> 时用树剖求 LCA 空间仅 <code>O(n)</code>（约 30 MB），比 20 层倍增表节省超过 80 MB 内存。")])],
    [P("竞赛用法：<code>n</code> 达到 <code>10<sup>6</sup></code> 级时优先选「树剖 LCA + 二次排序建虚树」，内存安全且常数极小。")],
    cover="覆盖：二次排序虚树 + 路径最值与和 / 洛谷 P4103",
    tags=["模型：虚树树形 DP", "O(n + Σk log n)", "坑：树剖 LCA 省空间"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：每组询问用 memset 清空数组。</b> <code>memset(isKey, 0, sizeof isKey)</code> 会让总时间退化到 <code>O(qn)</code> 直接 TLE，必须随虚树回溯逐点还原。",
    "<b>错 2：提前 return 跳过递归清空。</b> 例如消耗战遇到关键点若直接 <code>return minW[u]</code> 而不递归儿子，子树中残留的 <code>vg</code> 和 <code>isKey</code> 会污染后续询问。",
    "<b>错 3：虚树根自环或未去重。</b> 单调栈把 <code>1</code> 放栈底时若 <code>1</code> 也在关键点中未跳过，或二次排序法漏写 <code>unique</code>，都会连出 <code>u → u</code> 自环导致爆栈。",
    "<b>错 4：n = 10<sup>6</sup> 时用 20 层倍增表爆空间。</b> 此时改用重链剖分求 LCA，空间严格 <code>O(n)</code> 且查询速度更快。",
]))

SEC.append(REPRO(
    "关掉页面独立默写「二次排序建虚树」与「单调栈建虚树」两种写法，在同一批随机树与随机关键点集合上对比它们建出的虚树边集是否完全一致。",
    "尝试在单调栈建树中故意放进包含根节点 1 的关键点集合，检查你的代码是否会连出 1 -> 1 自环。",
))

M = MATH("数学补给：虚树规模上界与复杂度估算", [
    P("<b>1. 虚树边数与点数精确上界</b>：将 <code>k</code> 个关键点按 DFS 序排序为 <code>a<sub>1</sub>..a<sub>k</sub></code>。任意两点 <code>a<sub>i</sub>, a<sub>j</sub> (i &lt; j)</code> 的 LCA 等于欧拉序区间 <code>[first[a<sub>i</sub>], first[a<sub>j</sub>]]</code> 上深度最小的点；该区间是 <code>[first[a<sub>p</sub>], first[a<sub>p+1</sub>]]</code>（<code>i ≤ p &lt; j</code>）的并，故全局最小值必在某相邻小区间中取到，即必等于某个 <code>LCA(a<sub>p</sub>, a<sub>p+1</sub>)</code>。因此新增非关键点数至多 <code>k - 1</code> 个，虚树总点数 <code>≤ 2k - 1</code>（若强行加入根 <code>1</code> 则 <code>≤ 2k</code>）。"),
    P("<b>2. 时空开销估算</b>：当 <code>n = 10<sup>6</sup>, Σ k = 10<sup>6</sup></code> 时，使用树剖 LCA（6 个 <code>int</code> 数组 ≈ 24 MB）+ 链式前向星原图（≈ 16 MB）+ 二次排序向量复用，总内存可控制在 60 MB 以内，总耗时约 <code>0.5~0.8s</code>。"),
])

CHECK = [
    "能解释相邻 LCA 定理并证明虚树总点数不超过 2k - 1。",
    "能不看模板默写出二次排序法建虚树，并清楚为什么必须按点清空而严禁 memset。",
    "遇到 Σ k 受限的多组树上询问，能快速判断原树信息如何压缩到虚树边权与点权上。",
]

CH1 = CH(
    "Kingdom and its Cities（虚树贪心）", "CF613D", "省选/NOI-", "https://www.luogu.com.cn/problem/CF613D",
    [P("【英文题简明中文题意】给定一棵 <code>n ≤ 10<sup>5</sup></code> 个节点的无权树，<code>q ≤ 10<sup>5</sup></code> 次询问，每次给出 <code>k</code> 个重要城市（<code>Σ k ≤ 10<sup>5</sup></code>）。你可以选择摧毁若干个<b>非重要</b>城市，使这 <code>k</code> 个重要城市两两互不连通。求最少需要摧毁多少个城市；若无解输出 <code>-1</code>。")],
    sample="输入：\n4\n1 3\n2 3\n4 3\n4\n2 1 2\n3 2 3 4\n3 1 2 4\n4 1 2 3 4\n\n输出：\n1\n-1\n1\n-1",
    hint=[
        "无解的充要条件非常简单：存在某个重要城市 u，它的原树父亲 fa[u] 也是重要城市！",
        "建出虚树后自底向上贪心：若 u 是重要点，则每个子树还有未隔断重要点的儿子都必须在虚树边上切掉 1 个非重要点；若 u 不是重要点且有 ≥ 2 个儿子传来未隔断重要点，直接在 u 处切 1 次即可全部隔开！",
    ],
    idea=[
        "先判断是否存在某关键点 u 满足 isKey[fa[u]] == true，若有则直接输出 -1 并清理标记。",
        "用二次排序法建虚树，在虚树上做自底向上贪心，返回 has[u] 表示 u 子树中是否还有尚未被隔断的关键点上传到 u。",
        "若 isKey[u] 为真：对每个传来 has[v] == 1 的儿子 v，因 u 与 v 不相邻（已判无解），必然存在虚树边中间的非重要点，花费 +1 切断；最终返回 has[u] = 1。",
        "若 isKey[u] 为假：统计传来 has[v] == 1 的儿子数 cnt；若 cnt >= 2 则直接摧毁 u 本身（花费 +1）并返回 0；否则返回 cnt（0 或 1）。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

int n, q;
vector<int> g[MAXN], vg[MAXN];
int fa[MAXN], dep[MAXN], sz[MAXN], son[MAXN], top[MAXN], dfn[MAXN], timer;
bool isKey[MAXN];
int ans;

void dfs1(int u, int f) {
    fa[u] = f; dep[u] = dep[f] + 1; sz[u] = 1;
    for (int v : g[u]) if (v != f) {
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void dfs2(int u, int t) {
    top[u] = t; dfn[u] = ++timer;
    if (son[u]) dfs2(son[u], t);
    for (int v : g[u]) if (v != fa[u] && v != son[u]) dfs2(v, v);
}

int getLCA(int u, int v) {
    while (top[u] != top[v]) {
        if (dep[top[u]] < dep[top[v]]) swap(u, v);
        u = fa[top[u]];
    }
    return dep[u] < dep[v] ? u : v;
}

int dfsDP(int u) {
    int cnt = 0;
    for (int v : vg[u]) cnt += dfsDP(v);
    vg[u].clear();
    int ret = 0;
    if (isKey[u]) {
        ans += cnt;
        ret = 1;
    } else if (cnt >= 2) {
        ans += 1;
        ret = 0;
    } else {
        ret = cnt;
    }
    isKey[u] = false;
    return ret;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v; cin >> u >> v;
        g[u].push_back(v); g[v].push_back(u);
    }
    dfs1(1, 0);
    dfs2(1, 1);
    cin >> q;
    auto cmp = [](int a, int b) { return dfn[a] < dfn[b]; };
    while (q--) {
        int k; cin >> k;
        vector<int> p(k);
        for (int i = 0; i < k; ++i) {
            cin >> p[i];
            isKey[p[i]] = true;
        }
        bool bad = false;
        for (int x : p) if (isKey[fa[x]]) { bad = true; break; }
        if (bad) {
            for (int x : p) isKey[x] = false;
            cout << -1 << '\n';
            continue;
        }
        sort(p.begin(), p.end(), cmp);
        int sz0 = (int)p.size();
        for (int i = 1; i < sz0; ++i) p.push_back(getLCA(p[i - 1], p[i]));
        sort(p.begin(), p.end(), cmp);
        p.erase(unique(p.begin(), p.end()), p.end());
        for (int i = 1; i < (int)p.size(); ++i) {
            vg[getLCA(p[i - 1], p[i])].push_back(p[i]);
        }
        ans = 0;
        dfsDP(p[0]);
        cout << ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("for (int x : p) if (isKey[fa[x]])", "相邻关键点无法用非关键点隔开，O(k) 判无解且别忘清空 isKey"),
        ("else if (cnt >= 2) { ans += 1; ret = 0; }", "在非关键点 u 处删掉自己可一次性阻断所有子树向上的连通"),
    ],
    pitfalls=[
        "判出无解输出 -1 后直接 continue，却忘了把本次置为 true 的 isKey 还原为 false。",
        "isKey[u] 为真时错把 cnt >= 2 合在一起删 1 次（重要城市不能被摧毁，只能拆掉每条下连路径上的非重要城市）。",
    ],
)

CH2 = CH(
    "[HNOI2014] 世界树", "P3233", "省选/NOI-", "https://www.luogu.com.cn/problem/P3233",
    [P("给定一棵 <code>n ≤ 3×10<sup>5</sup></code> 个节点的无权树，<code>q ≤ 3×10<sup>5</sup></code> 次询问，每次给出 <code>m</code> 个议事处（<code>Σ m ≤ 3×10<sup>5</sup></code>）。原树中每个城市归属距离它最近的议事处（距离并列取编号较小者）。按输入顺序输出每个议事处管辖的城市数。")],
    sample="输入：\n10\n2 1\n3 2\n4 3\n5 4\n6 1\n7 3\n8 3\n9 4\n10 1\n5\n2\n6 1\n5\n2 7 3 6 9\n1\n8\n4\n8 7 10 3\n5\n2 9 3 5 8\n\n输出：\n1 9\n3 1 4 1 1\n10\n1 1 3 5\n4 1 3 1 1",
    hint=[
        "建出包含原树根 1 的虚树后，用两遍 DFS（自底向上 + 自顶向下）求出每个虚树节点 u 归属的最近议事处 (bestDist[u], bestKey[u])。",
        "对每条虚树边 u -> v，先倍增找到 u 朝 v 方向的直接儿子 z，扣除 rem[u] -= sz[z]；再倍增二分找到路径 z..v 上归属 bestKey[v] 的最高分界点 mid，即可把 sz[z] - sz[v] 精确拆给两端！",
    ],
    idea=[
        "预处理原树子树大小 sz[u]、深度 dep[u]、DFS 序 dfn[u] 与倍增祖先 up[j][u]。",
        "每组询问把 1 加入关键点集合并用二次排序建虚树（保留原始关键点顺序），两遍换根式 DFS 算出虚树上每个点 u 的最近议事处 (bestD[u], bestK[u])。",
        "每个虚树点先认领全部原树子树 rem[u] = sz[u]；遍历虚树边 u -> v 时，倍增跳到 u 的直接儿子 z（dep[z] = dep[u] + 1），令 rem[u] -= sz[z]。",
        "对链 z..v 上夹着的 sz[z] - sz[v] 个点，倍增向上找归属 bestK[v] 的最高点 mid：将 sz[mid] - sz[v] 计入 ans[bestK[v]]，将 sz[z] - sz[mid] 计入 ans[bestK[u]]；最后所有虚树点把剩余 rem[u] 计入 ans[bestK[u]]。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 300005;
const int INF = 1e9;

int n, q;
vector<int> g[MAXN], vg[MAXN];
int dep[MAXN], sz[MAXN], dfn[MAXN], timer;
int up[19][MAXN];
bool isKey[MAXN];
int bestD[MAXN], bestK[MAXN], rem[MAXN], ans[MAXN];

void dfsInit(int u, int f) {
    dfn[u] = ++timer;
    sz[u] = 1;
    up[0][u] = f;
    for (int j = 1; j < 19; ++j) up[j][u] = up[j - 1][up[j - 1][u]];
    for (int v : g[u]) if (v != f) {
        dep[v] = dep[u] + 1;
        dfsInit(v, u);
        sz[u] += sz[v];
    }
}

int getLCA(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);
    int d = dep[u] - dep[v];
    for (int j = 0; j < 19; ++j) if ((d >> j) & 1) u = up[j][u];
    if (u == v) return u;
    for (int j = 18; j >= 0; --j)
        if (up[j][u] != up[j][v]) { u = up[j][u]; v = up[j][v]; }
    return up[0][u];
}

inline bool better(int d1, int k1, int d2, int k2) {
    return d1 < d2 || (d1 == d2 && k1 < k2);
}

void dfsDown(int u) {
    bestD[u] = isKey[u] ? 0 : INF;
    bestK[u] = isKey[u] ? u : INF;
    rem[u] = sz[u];
    for (int v : vg[u]) {
        dfsDown(v);
        int nd = bestD[v] + dep[v] - dep[u];
        if (better(nd, bestK[v], bestD[u], bestK[u])) {
            bestD[u] = nd;
            bestK[u] = bestK[v];
        }
    }
}

void dfsUp(int u) {
    for (int v : vg[u]) {
        int nd = bestD[u] + dep[v] - dep[u];
        if (better(nd, bestK[u], bestD[v], bestK[v])) {
            bestD[v] = nd;
            bestK[v] = bestK[u];
        }
        dfsUp(v);
    }
}

void dfsCount(int u) {
    for (int v : vg[u]) {
        int z = v;
        for (int j = 18; j >= 0; --j)
            if (dep[up[j][z]] > dep[u]) z = up[j][z];
        rem[u] -= sz[z];
        if (bestK[u] == bestK[v]) {
            ans[bestK[u]] += sz[z] - sz[v];
        } else {
            int mid = v;
            for (int j = 18; j >= 0; --j) {
                int x = up[j][mid];
                if (dep[x] > dep[u]) {
                    int dv = bestD[v] + dep[v] - dep[x];
                    int du = bestD[u] + dep[x] - dep[u];
                    if (better(dv, bestK[v], du, bestK[u])) mid = x;
                }
            }
            ans[bestK[v]] += sz[mid] - sz[v];
            ans[bestK[u]] += sz[z] - sz[mid];
        }
        dfsCount(v);
    }
    ans[bestK[u]] += rem[u];
    vg[u].clear();
    isKey[u] = false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v; cin >> u >> v;
        g[u].push_back(v); g[v].push_back(u);
    }
    dep[1] = 1;
    dfsInit(1, 0);
    cin >> q;
    auto cmp = [](int a, int b) { return dfn[a] < dfn[b]; };
    while (q--) {
        int m; cin >> m;
        vector<int> orig(m), p;
        p.reserve(m * 2 + 2);
        for (int i = 0; i < m; ++i) {
            cin >> orig[i];
            isKey[orig[i]] = true;
            p.push_back(orig[i]);
        }
        p.push_back(1);
        sort(p.begin(), p.end(), cmp);
        p.erase(unique(p.begin(), p.end()), p.end());
        int sz0 = (int)p.size();
        for (int i = 1; i < sz0; ++i) p.push_back(getLCA(p[i - 1], p[i]));
        sort(p.begin(), p.end(), cmp);
        p.erase(unique(p.begin(), p.end()), p.end());
        for (int i = 1; i < (int)p.size(); ++i) {
            vg[getLCA(p[i - 1], p[i])].push_back(p[i]);
        }
        dfsDown(1);
        dfsUp(1);
        dfsCount(1);
        for (int i = 0; i < m; ++i) {
            cout << ans[orig[i]] << (i + 1 == m ? '\n' : ' ');
            ans[orig[i]] = 0;
        }
    }
    return 0;
}''',
    explain=[
        ("if (dep[up[j][z]] > dep[u]) z = up[j][z];", "找到 u 在原树中朝向 v 方向的直接儿子 z，以精确扣除 sz[z]"),
        ("if (better(dv, bestK[v], du, bestK[u])) mid = x;", "沿链倍增定位归属 bestK[v] 的最高节点 mid，顺带处理距离相等取小编号"),
    ],
    pitfalls=[
        "忘记把 1 放进虚树导致根 1 上方未覆盖的连通块统计遗漏。",
        "倍增找 mid 时没处理距离相等比较编号的 tie-breaker，导致边界节点归属错位。",
    ],
)

LESSONS = [LESSON(
    77, "虚树",
    "掌握虚树的核心性质（点数 <= 2k - 1），熟练运用单调栈与二次排序两种方法在 O(k log k) 内建树并完成多组关键点树形 DP。",
    80, ["虚树", "DFS序", "单调栈建树"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：虚树", "《算法竞赛》图论与树论专题"],
)]
