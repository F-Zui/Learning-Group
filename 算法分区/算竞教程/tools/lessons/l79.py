# -*- coding: utf-8 -*-
"""第 79 节 · 树分治（二）：动态点分治（点分树）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "上一节的静态点分治只能一次性离线统计整棵树；如果题目加入<b>单点权值修改、节点动态开关状态</b>，或者要求<b>强制在线回答多组距离邻域询问</b>，每次重跑点分治会直接 <code>O(qn log n)</code> 超时。"
    "<b>点分树（动态点分治）</b>把静态点分治的递归重心按父子关系固定下来，构成一棵树高严格 <code>O(log n)</code> 的辅助树，并在每个重心上挂载动态数据结构（树状数组、排序前缀和、可删堆），使单次修改与查询都能通过沿点分树向上跳 <code>O(log n)</code> 层在 <code>O(log<sup>2</sup> n)</code> 内完成。"
    "注：本节主例题使用树状数组维护前缀距离和，树状数组基础可先参阅第 95 节《树状数组》。"
))
SEC.append(Q(
    "核心跃迁：点分树树高严格 O(log n)，且原树任意两点的路径必经它们在点分树上的 LCA；每次跳祖先用「重心总贡献 − 同子树向上冗余贡献」做双结构容斥，即可动态维护全树邻域。"
))

# ================================================================ 主题 1：点分树与双结构容斥
SEC.append(INTRO(
    "点分树：把点分治递归过程固化成树高 O(log n) 的辅助树",
    what=[
        P("在静态点分治过程中，当前连通块重心为 <code>rt</code>，删去 <code>rt</code> 后对每个子连通块再分别找出新重心 <code>nxt</code>。将所有 <code>nxt</code> 的点分树父亲记为 <code>cfa[nxt] = rt</code>，这样得到的有根树称为<b>点分树</b>。"),
        P("点分树彻底打乱了原树的父子形态，但保留了两条黄金性质：第一，点分树树高 <code>≤ ⌊log<sub>2</sub> n⌋ + 1</code>；第二，原树中任意两点 <code>u, v</code> 在点分树上的 LCA <code>w</code> 必然落在原树 <code>u–v</code> 简单路径上，从而 <code>dist(u, v) = dist(u, w) + dist(w, v)</code>。"),
    ],
    can=[L([
        "<b>带修改的树上距离邻域查询</b>：单点改权 + 在线查询与 <code>u</code> 距离 <code>≤ k</code> 的点权和，每次 <code>O(log<sup>2</sup> n)</code>；",
        "<b>动态最远点对 / 动态带权重心</b>：在点分树每个节点挂载可删堆或子树距离和统计量，支持动态加减权与翻转状态；",
        "<b>适用边界</b>：点分树仅支持静态树形态上的点权动态修改或在线查询，不支持动态加删树边。",
    ])],
    frame=[
        C(r'''// 沿点分树向上跳祖先修改 / 容斥查询
void modify(int u, int delta) {
    bitSelf[u].add(0, delta);
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur], d = getDist(u, p);
        bitSelf[p].add(d, delta);      // 贡献给祖先 p 的「子树到 p」结构
        bitFa[cur].add(d, delta);      // 同步记入 cur 的「子树到 cfa[cur]」容斥结构
    }
}
int query(int u, int k) {
    int ans = bitSelf[u].ask(k);
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur], d = getDist(u, p);
        if (k - d >= 0)
            ans += bitSelf[p].ask(k - d) - bitFa[cur].ask(k - d);
    }
    return ans;
}''', "点分树双结构容斥修改与查询骨架"),
        T(["核心结构", "存储内容与下标定义"], [
            ["<code>cfa[u]</code>", "<code>u</code> 在点分树上的父亲（总重心处为 <code>0</code>）"],
            ["<code>bitSelf[p]</code>", "点分树中 <code>p</code> 子树内所有点到 <b><code>p</code></b> 的原树距离权值和"],
            ["<code>bitFa[c]</code>", "点分树中 <code>c</code> 子树内所有点到 <b><code>cfa[c]</code></b> 的原树距离权值和（专用于容斥去重）"],
            ["<code>getDist(u, v)</code>", "原树两点距离，强烈推荐用<b>欧拉序 + ST 表</b>做到 <code>O(1)</code> 查询"],
        ]),
        DIAG("mtree", cap="由静态点分治重心递归关系生成的点分树（树高 ≤ ⌈log₂ n⌉）", root={
            "t": "总重心 4 (cfa=0, sz=7)", "kids": [
                {"t": "重心 2 (cfa=4, sz=3)", "e": "子块1", "kids": [
                    {"t": "1 (cfa=2, sz=1)"},
                    {"t": "3 (cfa=2, sz=1)"},
                ]},
                {"t": "重心 6 (cfa=4, sz=3)", "e": "子块2", "kids": [
                    {"t": "5 (cfa=6, sz=1)"},
                    {"t": "7 (cfa=6, sz=1)"},
                ]},
            ]
        }, note="每个点向上跳 cfa 最多 O(log n) 步；注意点分树中的边不一定是原树中的边"),
    ],
    cover="覆盖：点分树定义 / 黄金性质 / 双结构容斥骨架",
    think=[
        ("点分树中相邻的父子节点 (cfa[u], u) 在原树上不一定有直接连边，因此求两点原树距离为什么不能直接在点分树上算？",
         "结论：点分树只是把各层分治重心连起来，它彻底改变了树的拓扑结构与边权，绝不能拿点分树的深度差当原树距离，必须始终调用原树的 LCA（如欧拉序 ST 表）查询 dist(u, p)。理由：例如一条长为 7 的链 1-2-3-4-5-6-7，点分树中总重心 4 直接连向子重心 2，它们在点分树上距离为 1，在原树上距离却是 2。常见错路：图省事直接记录点分树上的距离或深度，导致所有跨层距离全部错位。"),
    ],
))

SEC.append(DERIVE(
    "点分树的关键推导：为什么双结构容斥不重不漏且总空间仅 O(n log n)",
    [P("问题：原树所有点散布在各个分支里，为什么查询 <code>u</code> 的邻域只需沿点分树向上跳 <code>O(log n)</code> 个祖先？如何防止 <code>u</code> 所在分支里的点在祖先处被重复统计？")],
    [("① 路径分解唯一性：每个点 v 恰好在 w = LCA_点分树(u, v) 处被计入一次",
      [P("对原树任意节点 <code>v</code>，设 <code>w</code> 是 <code>u</code> 和 <code>v</code> 在点分树上的最近公共祖先。在点分治删去 <code>w</code> 之前，<code>u</code> 与 <code>v</code> 仍在同一连通块中；删去 <code>w</code> 后二者落入不同子块，因此原树唯一路径 <code>u–v</code> 必然经过 <code>w</code>，故 <code>dist(u, v) = dist(u, w) + dist(w, v)</code>。")],
      [P("验证：只需枚举 <code>u</code> 在点分树上的所有祖先 <code>p</code>，统计所有满足 <code>LCA_点分树(u, v) = p</code> 且 <code>dist(v, p) ≤ k - dist(u, p)</code> 的点 <code>v</code>，即能覆盖全树每个点且绝无遗漏。")]),
     ("② 双结构精准容斥：为什么 bitFa[c] 必须存到 cfa[c] 的距离",
      [P("设 <code>cur</code> 是 <code>p</code> 在点分树中包含 <code>u</code> 的那个直接儿子。<code>bitSelf[p]</code> 包含了整个 <code>p</code> 子树（含 <code>cur</code> 子树）所有点到 <code>p</code> 的距离；而我们需要扣除的正是 <code>cur</code> 子树中所有点到 <code>p</code> 的距离（即到 <code>cfa[cur]</code> 的距离）！因此 <code>bitSelf[p].ask(k - d) - bitFa[cur].ask(k - d)</code> 恰好只剩下「<code>p</code> 子树中除 <code>cur</code> 分支以外的所有点」。")],
      [P("验证：对于比 <code>w</code> 更浅的祖先 <code>p'</code>，<code>u</code> 与 <code>v</code> 同属 <code>p'</code> 的同一个点分树儿子 <code>c'</code>，<code>v</code> 在 <code>bitSelf[p']</code> 和 <code>bitFa[c']</code> 中以完全相同的距离 <code>dist(v, p')</code> 各出现一次，一加一减精确抵消为 0。")]),
     ("③ 按连通块大小动态开 vector，总空间严格 O(n log n)",
      [P("在连通块重心 <code>p</code> 处，设当前连通块点数为 <code>tot</code>，则块内任意点到 <code>p</code> 的距离不超过 <code>tot - 1</code>，到 <code>cfa[p]</code> 的距离不超过 <code>tot</code>。因此 <code>bitSelf[p]</code> 与 <code>bitFa[p]</code> 只需按 <code>tot + 2</code> 开 <code>vector</code>，全树总长度为 <code>Σ tot = O(n log n)</code>。")],
      [P("验证：<code>n = 10<sup>5</sup></code> 时，<code>Σ tot ≈ 1.7×10<sup>6</sup></code>，两套 <code>int</code> 树状数组合计仅占约 14 MB 内存。")])],
    [P("结论：点分树以 <code>O(n log n)</code> 空间为每个重心维护「到自身」与「到点分树父亲」两套结构，配合 <code>O(1)</code> ST 表求原树距离，单次动态修改与查询严格 <code>O(log<sup>2</sup> n)</code>。")],
    cover="覆盖：点分树 LCA 性质 / 双结构容斥 / 空间证明",
    think=[
        ("第二套树状数组 bitFa[cur] 里存的到底是「cur 子树内的点到 cur 的距离」还是「到 cfa[cur] 的距离」？如果存成到 cur 的距离会怎样？",
         "结论：必须存到父亲 cfa[cur] 的原树距离，绝不能存到 cur 自身的距离。理由：我们在祖先 p = cfa[cur] 处做减法 bitSelf[p].ask(k - d) - bitFa[cur].ask(k - d)，其中 d = dist(u, p)，被减项 bitSelf[p] 统计的是以 p 为中心的距离，减项 bitFa[cur] 必须也以 p 为中心度量同一批点，才能保证在任意阈值 k - d 下精确抵消 cur 子树里的每一个点。常见错路：在 bitFa[cur] 中误存 dist(x, cur)，导致减去的点集与多算的点集完全错位，查询结果严重偏大或变负。"),
    ],
))

SEC.append(WALK(
    "点分树落地：动态单点改权与距离邻域求和（震波）",
    [P('例题 · 【模板】点分树 | 震波 · <a href="https://www.luogu.com.cn/problem/P6329" target="_blank" rel="noopener">洛谷 P6329</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n ≤ 10<sup>5</sup></code> 点的无权树及点权，<code>m ≤ 10<sup>5</sup></code> 次强制在线操作（输入 <code>x, y</code> 需先异或 <code>lastAns</code>）：<code>0 x k</code> 查询与 <code>x</code> 距离 <code>≤ k</code> 的点权和；<code>1 x y</code> 将点 <code>x</code> 权值<b>修改为</b> <code>y</code>。')],
    [("① 欧拉序 O(1) 原树距离 + 点分树建树流程",
      [C(r'''inline int getDist(int u, int v) {
    int l = firstPos[u], r = firstPos[v];
    if (l > r) swap(l, r);
    int k = lg[r - l + 1];
    int lcaDep = min(st[k][l], st[k][r - (1 << k) + 1]);
    return dep[u] + dep[v] - 2 * lcaDep;
}''', "欧拉序 + ST 表 O(1) 计算无权树距离"),
       DIAG("flow", cap="点分树建树与在线修改/查询全流程", items=[
           "DFS 建欧拉序与 ST 表，支持 O(1) getDist(u, v)",
           "静态点分治递归找重心，记录 cfa[nxt] = rt 并按 tot + 2 初始化 bitSelf/bitFa",
           "初始对 1..n 调用 modify(i, val[i]) 载入初始点权",
           {"q": "操作类型？", "yes": "op=0: 沿 cfa 上跳累加 bitSelf[p](k-d) - bitFa[cur](k-d)", "no": "op=1: 算 delta = y - val[x]，沿 cfa 更新 bitSelf[p] 与 bitFa[cur]"},
       ])],
      [P("点分树每次修改和查询都要调用 <code>O(log n)</code> 次 <code>getDist</code>，若用倍增 LCA 会把复杂度放大或常数翻倍，用欧拉序 ST 表求深度最小值可稳定做到 <code>O(1)</code>。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int INF = 1e9;

int n, m, val[MAXN];
vector<int> g[MAXN];

// 欧拉序 + ST 表 O(1) 求原树距离
int dep[MAXN], firstPos[MAXN], eulerCnt;
int st[19][MAXN << 1], lg[MAXN << 1];

void dfsEuler(int u, int f) {
    dep[u] = dep[f] + 1;
    st[0][++eulerCnt] = dep[u];
    firstPos[u] = eulerCnt;
    for (int v : g[u]) {
        if (v == f) continue;
        dfsEuler(v, u);
        st[0][++eulerCnt] = dep[u];
    }
}

void buildST() {
    for (int i = 2; i <= eulerCnt; ++i) lg[i] = lg[i >> 1] + 1;
    for (int j = 1; (1 << j) <= eulerCnt; ++j)
        for (int i = 1; i + (1 << j) - 1 <= eulerCnt; ++i)
            st[j][i] = min(st[j - 1][i], st[j - 1][i + (1 << (j - 1))]);
}

inline int getDist(int u, int v) {
    int l = firstPos[u], r = firstPos[v];
    if (l > r) swap(l, r);
    int k = lg[r - l + 1];
    int lcaDep = min(st[k][l], st[k][r - (1 << k) + 1]);
    return dep[u] + dep[v] - 2 * lcaDep;
}

// 紧凑型动态大小树状数组（支持 0-based 距离下标，内部自动 +1）
struct BIT {
    vector<int> t;
    void init(int maxD) { t.assign(maxD + 2, 0); }
    void add(int d, int v) {
        for (int i = d + 1; i < (int)t.size(); i += i & -i) t[i] += v;
    }
    int ask(int d) const {
        if (d < 0) return 0;
        int i = min(d + 1, (int)t.size() - 1), res = 0;
        for (; i > 0; i -= i & -i) res += t[i];
        return res;
    }
} bitSelf[MAXN], bitFa[MAXN];

bool vis[MAXN];
int sz[MAXN], mxp[MAXN], cfa[MAXN], rt, bestMx;

void getRoot(int u, int f, int tot) {
    sz[u] = 1; mxp[u] = 0;
    for (int v : g[u]) {
        if (v == f || vis[v]) continue;
        getRoot(v, u, tot);
        sz[u] += sz[v];
        mxp[u] = max(mxp[u], sz[v]);
    }
    mxp[u] = max(mxp[u], tot - sz[u]);
    if (mxp[u] < bestMx) bestMx = mxp[u], rt = u;
}

void buildCD(int u, int tot) {
    vis[u] = true;
    bitSelf[u].init(tot);
    bitFa[u].init(tot);
    getRoot(u, 0, tot);
    for (int v : g[u]) {
        if (vis[v]) continue;
        int subTot = sz[v];
        bestMx = INF; rt = 0;
        getRoot(v, u, subTot);
        cfa[rt] = u;
        buildCD(rt, subTot);
    }
}

void modify(int u, int delta) {
    bitSelf[u].add(0, delta);
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur];
        int d = getDist(u, p);
        bitSelf[p].add(d, delta);
        bitFa[cur].add(d, delta);
    }
}

int query(int u, int k) {
    int ans = bitSelf[u].ask(k);
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur];
        int d = getDist(u, p);
        if (k - d >= 0) ans += bitSelf[p].ask(k - d) - bitFa[cur].ask(k - d);
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i <= n; ++i) cin >> val[i];
    for (int i = 1; i < n; ++i) {
        int u, v; cin >> u >> v;
        g[u].push_back(v); g[v].push_back(u);
    }
    dfsEuler(1, 0);
    buildST();
    bestMx = INF;
    getRoot(1, 0, n);
    buildCD(rt, n);
    for (int i = 1; i <= n; ++i) modify(i, val[i]);
    int lastAns = 0;
    while (m--) {
        int op, x, y;
        cin >> op >> x >> y;
        x ^= lastAns;
        y ^= lastAns;
        if (op == 0) {
            lastAns = query(x, y);
            cout << lastAns << '\n';
        } else {
            int delta = y - val[x];
            val[x] = y;
            modify(x, delta);
        }
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P6329）")],
      [P("总时间复杂度 <code>O((n + m) log<sup>2</sup> n)</code>，空间 <code>O(n log n)</code>；注意树状数组内部把距离 <code>d</code> 整体加 1 以支持 <code>d = 0</code>，且查询上限截断为 <code>min(d + 1, t.size() - 1)</code>。")])],
    [P("竞赛用法：<code>P6329</code> 是点分树最标准的双树状数组模板，务必牢记两点：操作 1 是「赋值改权」需先算差值 <code>y - val[x]</code>；查询距离可能大于局部连通块大小，树状数组查询必须对上界取 <code>min</code> 截断。")],
    cover="覆盖：洛谷 P6329 / 点分树双树状数组",
    tags=["模型：动态距离邻域查询", "O((n+m) log² n)", "坑：赋值转增量与下标+1"],
    think=[
        ("在 P6329 查询 bitSelf[p].ask(k - d) 时，如果 k - d 远大于当前重心 p 的连通块大小 tot，直接查树状数组会怎样？",
         "结论：如果不把查询下标截断到树状数组实际长度 t.size() - 1，直接访问 t[k - d + 1] 会立刻数组越界 RE。理由：我们为了控制总空间在 O(n log n)，只给每个重心按其连通块点数 tot 开了大小为 tot + 2 的紧凑 vector；而询问参数 k 可以高达 n（例如 10^5），当 k - d 超过该连通块最大距离时，意味着该连通块内所有点都满足距离条件，只需把上限截断为 min(d + 1, t.size() - 1) 即可安全取到全部前缀和。常见错路：忘记取 min 截断导致 RE，或者给每个点开满大小 n 的数组直接 MLE。"),
    ],
))

# ================================================================ 主题 2：点分树挂有序表（强制在线区间距离和）
SEC.append(INTRO(
    "点分树的灵活挂载：排序前缀和与可删堆",
    what=[
        P("点分树本身只提供「<code>O(log n)</code> 层树高 + <code>O(n log n)</code> 级重心子树拆分」的骨架；具体在每个重心上挂什么数据结构，完全取决于询问维度。"),
        P("遇到<b>静态树 + 按点权区间 <code>[L, R]</code> 强制在线查询距离和</b>时，在每个重心挂两个按点权排序的 <code>vector</code>（分别存到自身和到点分树父亲的前缀距离和），查询时用 <code>lower_bound / upper_bound</code> 二分定位区间即可。"),
    ],
    can=[L([
        "<b>静态带权值限制的在线距离和查询</b>：预处理 <code>O(n log<sup>2</sup> n)</code>，单次在线询问 <code>O(log<sup>2</sup> n)</code>；",
        "<b>动态树上最远黑点对（直径）</b>：在每个重心挂三层懒删除大根堆，实现 <code>O(log<sup>2</sup> n)</code> 单点翻转颜色与 <code>O(1)</code> 查询全局最远距离。",
    ])],
    frame=[
        C(r'''struct Item { int age; long long d, pre; };
// 查询 vector 中 age ∈ [L, R] 的点数 cnt 与距离总和 sum
pair<int, long long> rangeSum(const vector<Item>& v, int L, int R) {
    auto itL = lower_bound(v.begin(), v.end(), L, [](const Item& a, int val){ return a.age < val; });
    auto itR = upper_bound(v.begin(), v.end(), R, [](int val, const Item& a){ return val < a.age; });
    int l = (int)(itL - v.begin()), r = (int)(itR - v.begin());
    if (l >= r) return {0, 0};
    long long s = v[r - 1].pre - (l > 0 ? v[l - 1].pre : 0);
    return {r - l, s};
}''', "点分树挂排序前缀和二分查询接口"),
        DIAG("compare", cap="静态点分治 vs 点分树（动态点分治）适用边界对比",
             left=("静态点分治", [
                 "一次性跑完，无需保存各层分治信息",
                 "空间仅 O(n) 或 O(n + V)",
                 "只能处理离线静态树询问",
                 "遇到强制在线或单点修改立刻失效",
             ]),
             right=("点分树（动态点分治）", [
                 "固化重心树，每层结构长期驻留内存",
                 "空间 O(n log n)，需紧凑动态分配",
                 "支持单点改权、强制在线邻域/区间查询",
                 "需写双结构容斥（self - toFa）消除同子树重复",
             ])),
    ],
    cover="覆盖：点分树挂载有序表 / 动静点分治对比",
))

SEC.append(DERIVE(
    "有序表点分树的关键推导：距离和拆分公式",
    [P("问题：要求强制在线统计所有满足年龄 <code>age[v] ∈ [L, R]</code> 的节点 <code>v</code> 到查询点 <code>u</code> 的原树距离总和 <code>Σ dist(u, v)</code>，如何把 <code>dist(u, v)</code> 拆成可预处理的量？")],
    [("① 路径拆分成两段之和",
      [P("对任意满足条件的点 <code>v</code>，令 <code>p = LCA_点分树(u, v)</code>，则 <code>dist(u, v) = dist(v, p) + dist(u, p)</code>。对所有归属祖先 <code>p</code> 的合法点 <code>v</code> 求和，得到 <code>Σ dist(v, p) + cnt × dist(u, p)</code>。")],
      [P("验证：只需知道在 <code>p</code> 子树中（除去 <code>cur</code> 分支）满足 <code>age ∈ [L, R]</code> 的合法点数 <code>cnt</code> 与它们到 <code>p</code> 的距离总和 <code>sumD</code>，乘以 <code>dist(u, p)</code> 即可一次算出整批点的贡献。")]),
     ("② 双有序表精确容斥",
      [P("预处理建点分树时，在重心 <code>p</code> 处收集整个分治块内的 <code>(age[x], dist(x, p))</code> 存入 <code>selfV[p]</code>，并在 <code>cfa[p] ≠ 0</code> 时收集 <code>(age[x], dist(x, cfa[p]))</code> 存入 <code>faV[p]</code>，分别按 <code>age</code> 排序后做距离前缀和。查询时在 <code>p</code> 处累加 <code>(sSelf - sFa) + (cSelf - cFa) × dist(u, p)</code>。")],
      [P("验证：所有 <code>selfV</code> 与 <code>faV</code> 的总元素数均等于 <code>Σ sz[p] = O(n log n)</code>，排序总耗时 <code>O(n log<sup>2</sup> n)</code>，单次在线询问做 <code>O(log n)</code> 次二分，总计 <code>O(log<sup>2</sup> n)</code>。")])],
    [P("结论：将 <code>dist(u, v)</code> 按点分树祖先拆分为「到祖先距离和 + 点数 × 询问点到祖先距离」，配合双排序前缀和即可 <code>O(log<sup>2</sup> n)</code> 在线回答区间距离和。")],
    cover="覆盖：距离和拆分 / 双有序表容斥",
    think=[
        ("洛谷 P3241（开店）的树完全没有修改操作，为什么不直接做静态点分治，而要用点分树来建有序表？",
         "结论：因为题目强制在线（每次询问的年龄区间 [L, R] 依赖上一次询问的答案 ans 解密），不能先把所有询问读完再跑一遍静态点分治。理由：若每次来一个在线询问就重新跑一次静态点分治，时间会爆炸到 O(Qn log n)；用点分树提前把所有重心的有序表建好留在内存里，每次在线解密出 (u, L, R) 后直接跳 O(log n) 层二分即可稳定在 O(log^2 n) 内作答。常见错路：没注意到输入带强制在线加密而试图把询问离线排序做静态分治。"),
    ],
))

SEC.append(WALK(
    "用法 · 点分树挂排序前缀和回答强制在线区间距离和",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3241" target="_blank" rel="noopener">洛谷 P3241 [HNOI2015] 开店</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n ≤ 1.5×10<sup>5</sup></code> 点的带权树，每个点有年龄 <code>age[i] &lt; A</code>。<code>Q ≤ 2×10<sup>5</sup></code> 次强制在线询问给定 <code>u, a, b</code>，令 <code>L = min((a+ans)%A, (b+ans)%A)</code>、<code>R = max((a+ans)%A, (b+ans)%A)</code>，求所有 <code>age[v] ∈ [L, R]</code> 的节点到 <code>u</code> 的距离总和。')],
    [("① 建点分树时顺带收集两份有序前缀和",
      [C(r'''void collectVec(int u, int f, long long d, vector<Item>& vec) {
    vec.push_back({age[u], d, 0});
    for (auto [v, w] : g[u])
        if (v != f && !vis[v]) collectVec(v, u, d + w, vec);
}
void finishVec(vector<Item>& vec) {
    sort(vec.begin(), vec.end(), [](const Item& a, const Item& b){ return a.age < b.age; });
    long long s = 0;
    for (auto& it : vec) s += it.d, it.pre = s;
}''', "点分树收集并构造排序前缀和")],
      [P("注意在 <code>buildCD(rt, tot)</code> 中给儿子重心 <code>nxt</code> 收集 <code>faV[nxt]</code> 时，此时 <code>rt</code> 已经标了 <code>vis[rt] = true</code>，可直接从邻接点 <code>v</code> 以初始距离边权 <code>w</code> 出发遍历整个 <code>nxt</code> 所在子块，避免调用 LCA 更省时间。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 150005;
const int INF = 1e9;

int n, Q;
long long A;
int age[MAXN];
vector<pair<int, int>> g[MAXN];

// 欧拉序 + ST 表 O(1) 求带权树距离
int dep[MAXN], firstPos[MAXN], eulerCnt;
long long disRoot[MAXN];
int st[19][MAXN << 1], lg[MAXN << 1];

inline int minDepNode(int a, int b) { return dep[a] < dep[b] ? a : b; }

void dfsEuler(int u, int f) {
    dep[u] = dep[f] + 1;
    st[0][++eulerCnt] = u;
    firstPos[u] = eulerCnt;
    for (auto [v, w] : g[u]) {
        if (v == f) continue;
        disRoot[v] = disRoot[u] + w;
        dfsEuler(v, u);
        st[0][++eulerCnt] = u;
    }
}

void buildST() {
    for (int i = 2; i <= eulerCnt; ++i) lg[i] = lg[i >> 1] + 1;
    for (int j = 1; (1 << j) <= eulerCnt; ++j)
        for (int i = 1; i + (1 << j) - 1 <= eulerCnt; ++i)
            st[j][i] = minDepNode(st[j - 1][i], st[j - 1][i + (1 << (j - 1))]);
}

inline long long getDist(int u, int v) {
    int l = firstPos[u], r = firstPos[v];
    if (l > r) swap(l, r);
    int k = lg[r - l + 1];
    int lca = minDepNode(st[k][l], st[k][r - (1 << k) + 1]);
    return disRoot[u] + disRoot[v] - 2 * disRoot[lca];
}

struct Item {
    int age;
    long long d, pre;
};
vector<Item> selfV[MAXN], faV[MAXN];
bool vis[MAXN];
int sz[MAXN], mxp[MAXN], cfa[MAXN], rt, bestMx;

void getRoot(int u, int f, int tot) {
    sz[u] = 1; mxp[u] = 0;
    for (auto [v, w] : g[u]) {
        if (v == f || vis[v]) continue;
        getRoot(v, u, tot);
        sz[u] += sz[v];
        mxp[u] = max(mxp[u], sz[v]);
    }
    mxp[u] = max(mxp[u], tot - sz[u]);
    if (mxp[u] < bestMx) bestMx = mxp[u], rt = u;
}

void collectVec(int u, int f, long long d, vector<Item>& vec) {
    vec.push_back({age[u], d, 0});
    for (auto [v, w] : g[u]) {
        if (v == f || vis[v]) continue;
        collectVec(v, u, d + w, vec);
    }
}

void finishVec(vector<Item>& vec) {
    sort(vec.begin(), vec.end(), [](const Item& a, const Item& b) { return a.age < b.age; });
    long long s = 0;
    for (auto& it : vec) {
        s += it.d;
        it.pre = s;
    }
}

void buildCD(int u, int tot) {
    vis[u] = true;
    collectVec(u, 0, 0, selfV[u]);
    finishVec(selfV[u]);
    getRoot(u, 0, tot);
    for (auto [v, w] : g[u]) {
        if (vis[v]) continue;
        int subTot = sz[v];
        bestMx = INF; rt = 0;
        getRoot(v, u, subTot);
        int nxt = rt;
        cfa[nxt] = u;
        collectVec(v, u, w, faV[nxt]);
        finishVec(faV[nxt]);
        buildCD(nxt, subTot);
    }
}

inline pair<int, long long> rangeSum(const vector<Item>& v, int L, int R) {
    auto itL = lower_bound(v.begin(), v.end(), L, [](const Item& a, int val) { return a.age < val; });
    auto itR = upper_bound(v.begin(), v.end(), R, [](int val, const Item& a) { return val < a.age; });
    int l = (int)(itL - v.begin()), r = (int)(itR - v.begin());
    if (l >= r) return {0, 0};
    long long s = v[r - 1].pre - (l > 0 ? v[l - 1].pre : 0);
    return {r - l, s};
}

long long query(int u, int L, int R) {
    long long ans = rangeSum(selfV[u], L, R).second;
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur];
        long long d = getDist(u, p);
        auto [c1, s1] = rangeSum(selfV[p], L, R);
        auto [c2, s2] = rangeSum(faV[cur], L, R);
        ans += (s1 - s2) + 1LL * (c1 - c2) * d;
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> Q >> A;
    for (int i = 1; i <= n; ++i) cin >> age[i];
    for (int i = 1; i < n; ++i) {
        int u, v, w; cin >> u >> v >> w;
        g[u].push_back({v, w}); g[v].push_back({u, w});
    }
    dfsEuler(1, 0);
    buildST();
    bestMx = INF;
    getRoot(1, 0, n);
    buildCD(rt, n);
    long long ans = 0;
    while (Q--) {
        int u;
        long long a, b;
        cin >> u >> a >> b;
        int L = (int)((a + ans) % A);
        int R = (int)((b + ans) % A);
        if (L > R) swap(L, R);
        ans = query(u, L, R);
        cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P3241）")],
      [P("注意带权树欧拉序 ST 表需要存节点编号以找到 <code>lca</code>，再用 <code>disRoot[u] + disRoot[v] - 2 * disRoot[lca]</code> 计算原树带权距离，避免溢出必须全程 <code>long long</code>。")])],
    [P("竞赛用法：凡看到「静态带权树 + 点权区间限制 + 强制在线距离和」，直接套用点分树 + 双排序前缀和模板；内存卡紧时可把 <code>Item</code> 中的 <code>d</code> 去掉，排序后原地做 <code>pre</code> 累加进一步省去三分之一空间。")],
    cover="覆盖：点分树有序前缀和 / 洛谷 P3241",
    tags=["模型：在线区间距离和", "O((n+Q) log² n)", "坑：带权 ST 表与 long long"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：bitFa[cur] 存成到 cur 的距离。</b> 必须存 <code>cur</code> 子树内所有点到点分树父亲 <code>cfa[cur]</code> 的原树距离，否则在父亲处做容斥减重全部错乱。",
    "<b>错 2：点分树树状数组忘记处理距离 0 或上界截断。</b> 树状数组 <code>lowbit</code> 要求下标 <code>≥ 1</code>，必须整体 <code>+1</code>；查询时必须 <code>min(d + 1, size - 1)</code> 防止大 <code>k</code> 越界 RE。",
    "<b>错 3：误用倍增 LCA 导致 TLE 或爆常数。</b> 动态点分治高频调用 <code>getDist</code>，强烈建议用欧拉序 ST 表 <code>O(1)</code> 查询；欧拉序长度是 <code>2n - 1</code>，ST 表数组第二维必须开 <code>MAXN &lt;&lt; 1</code>。",
    "<b>错 4：忘记在 buildCD 中先校准 sz[v] 就开数组。</b> 找完重心 <code>rt</code> 后必须再跑一遍 <code>getRoot(rt, 0, tot)</code> 校准各儿子连通块准确点数 <code>sz[v]</code>，否则 <code>bitSelf</code> / <code>bitFa</code> 空间开小会 RE。",
]))

SEC.append(REPRO(
    "关掉页面独立默写「欧拉序 O(1) ST 表 + 点分树建树 + 双树状数组容斥修改/查询」，并在随机 50 点树上与暴力 BFS 对拍 2000 次随机改权与距离邻域查询。",
    "尝试把 bitFa[cur].add(d, delta) 注释掉，观察对拍第一组就爆出的重复计数反例，加深对双结构容斥的理解。",
))

M = MATH("数学补给：点分树时空复杂度与欧拉序 ST 表空间核算", [
    P("<b>1. 空间上界证明</b>：设点分树中节点 <code>u</code> 对应的分治连通块点数为 <code>sz<sub>CD</sub>(u)</code>。每个原树节点只出现在它在点分树上的所有祖先（至多 <code>⌊log<sub>2</sub> n⌋ + 1</code> 个）的连通块内，因此 <code>Σ sz<sub>CD</sub>(u) ≤ n(⌊log<sub>2</sub> n⌋ + 1)</code>。无论是双树状数组还是双排序 <code>vector</code>，总元素量严格受此上界约束。"),
    P("<b>2. 内存精确核算（以 n = 1.5×10<sup>5</sup> 计）</b>：欧拉序长度约 <code>3×10<sup>5</sup></code>，19 层 <code>int</code> ST 表约占 22.8 MB；点分树所有 <code>selfV</code> 与 <code>faV</code> 共约 <code>2 × 18 × 1.5×10<sup>5</sup> ≈ 5.4×10<sup>6</sup></code> 个节点，每节点 16~24 字节，约占 100 MB；若内存更紧可将 <code>Item</code> 拆为平行数组或去掉中间字段 <code>d</code>。"),
])

CHECK = [
    "能证明原树任意两点 u, v 的路径必经它们在点分树上的 LCA。",
    "能不看代码默写点分树双结构容斥（bitSelf[p] - bitFa[cur]）并准确说清 bitFa[cur] 存的是到谁的距离。",
    "能按题意在点分树节点上灵活替换数据结构（树状数组 / 排序前缀和 / 懒删除堆）。",
]

CH1 = CH(
    "[ZJOI2007] 捉迷藏（点分树维护动态最远黑点对）", "P2056", "省选/NOI-", "https://www.luogu.com.cn/problem/P2056",
    [P("给定一棵 <code>n ≤ 10<sup>5</sup></code> 个节点的无权树，初始所有节点均为黑点（关灯）。共 <code>q ≤ 5×10<sup>5</sup></code> 次操作：<code>C x</code> 翻转节点 <code>x</code> 的黑白状态；<code>G</code> 询问当前最远的两个黑点之间的距离（若黑点数 <code>&lt; 2</code>：0 个输出 <code>-1</code>，1 个输出 <code>0</code>）。")],
    sample="输入：\n8\n1 2\n2 3\n3 4\n3 5\n3 6\n6 7\n6 8\n7\nG\nC 1\nG\nC 2\nG\nC 1\nG\n\n输出：\n4\n3\n3\n4",
    hint=[
        "最远距离是 max 运算，不能直接减法容斥，但可以用三层懒删除大根堆分别维护每个分支的最大值与全局最大「第一大 + 第二大」！",
        "sub[u] 存 u 子树所有黑点到 cfa[u] 的距离；ch[u] 存每个儿子 v 的 sub[v].top()（若 u 自己是黑点还额外放入一个 0）；全局堆 ansHeap 存所有 ch[u].size() >= 2 处的最大值 + 次大值！",
    ],
    idea=[
        "封装支持插入、懒删除、查最大 top() 与查次大 top2() 的可删大根堆 Heap。",
        "建好点分树并预处理 O(1) 欧拉序 ST 表距离；每个点 u 维护 sub[u]（本子树黑点到 cfa[u] 的距离）与 ch[u]（各点分树儿子的 sub 堆顶 + 自身黑点 0）。",
        "每当 ch[u] 发生变动前，若 ch[u].size() >= 2 先从 ansHeap 删去旧的 top()+top2()，改完 ch[u] 后若 size() >= 2 再把新的 top()+top2() 插回 ansHeap。",
        "翻转节点 x 状态时，先更新 ch[x] 中的 0，再沿 cfa 向上逐层更新 sub[cur] 与父节点 ch[p] 并联动刷新 ansHeap，单次 O(log^2 n)，查询 G 为 O(1)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int INF = 1e9;

struct Heap {
    priority_queue<int> p, q;
    int sz = 0;
    inline void push(int x) { p.push(x); ++sz; }
    inline void erase(int x) { q.push(x); --sz; }
    inline void clean() {
        while (!q.empty() && p.top() == q.top()) { p.pop(); q.pop(); }
    }
    inline int size() const { return sz; }
    inline int top() { clean(); return p.top(); }
    inline int top2() {
        int a = top(); p.pop();
        int b = top(); p.push(a);
        return b;
    }
} sub[MAXN], ch[MAXN], ansHeap;

int n, Q, blackCnt;
bool isBlack[MAXN];
vector<int> g[MAXN];

int dep[MAXN], firstPos[MAXN], eulerCnt;
int st[19][MAXN << 1], lg[MAXN << 1];

void dfsEuler(int u, int f) {
    dep[u] = dep[f] + 1;
    st[0][++eulerCnt] = dep[u];
    firstPos[u] = eulerCnt;
    for (int v : g[u]) if (v != f) {
        dfsEuler(v, u);
        st[0][++eulerCnt] = dep[u];
    }
}

void buildST() {
    for (int i = 2; i <= eulerCnt; ++i) lg[i] = lg[i >> 1] + 1;
    for (int j = 1; (1 << j) <= eulerCnt; ++j)
        for (int i = 1; i + (1 << j) - 1 <= eulerCnt; ++i)
            st[j][i] = min(st[j - 1][i], st[j - 1][i + (1 << (j - 1))]);
}

inline int getDist(int u, int v) {
    int l = firstPos[u], r = firstPos[v];
    if (l > r) swap(l, r);
    int k = lg[r - l + 1];
    return dep[u] + dep[v] - 2 * min(st[k][l], st[k][r - (1 << k) + 1]);
}

bool vis[MAXN];
int sz[MAXN], mxp[MAXN], cfa[MAXN], rt, bestMx;

void getRoot(int u, int f, int tot) {
    sz[u] = 1; mxp[u] = 0;
    for (int v : g[u]) if (v != f && !vis[v]) {
        getRoot(v, u, tot);
        sz[u] += sz[v];
        mxp[u] = max(mxp[u], sz[v]);
    }
    mxp[u] = max(mxp[u], tot - sz[u]);
    if (mxp[u] < bestMx) bestMx = mxp[u], rt = u;
}

void buildCD(int u, int tot) {
    vis[u] = true;
    getRoot(u, 0, tot);
    for (int v : g[u]) if (!vis[v]) {
        int subTot = sz[v];
        bestMx = INF; rt = 0;
        getRoot(v, u, subTot);
        cfa[rt] = u;
        buildCD(rt, subTot);
    }
}

inline void delAns(int u) {
    if (ch[u].size() >= 2) ansHeap.erase(ch[u].top() + ch[u].top2());
}
inline void insAns(int u) {
    if (ch[u].size() >= 2) ansHeap.push(ch[u].top() + ch[u].top2());
}

void turnBlack(int u) {
    ++blackCnt;
    isBlack[u] = true;
    delAns(u);
    ch[u].push(0);
    insAns(u);
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur], d = getDist(u, p);
        delAns(p);
        if (sub[cur].size() > 0) ch[p].erase(sub[cur].top());
        sub[cur].push(d);
        ch[p].push(sub[cur].top());
        insAns(p);
    }
}

void turnWhite(int u) {
    --blackCnt;
    isBlack[u] = false;
    delAns(u);
    ch[u].erase(0);
    insAns(u);
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur], d = getDist(u, p);
        delAns(p);
        ch[p].erase(sub[cur].top());
        sub[cur].erase(d);
        if (sub[cur].size() > 0) ch[p].push(sub[cur].top());
        insAns(p);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v; cin >> u >> v;
        g[u].push_back(v); g[v].push_back(u);
    }
    dfsEuler(1, 0);
    buildST();
    bestMx = INF;
    getRoot(1, 0, n);
    buildCD(rt, n);
    for (int i = 1; i <= n; ++i) turnBlack(i);
    cin >> Q;
    while (Q--) {
        char op; cin >> op;
        if (op == 'G') {
            if (blackCnt == 0) cout << -1 << '\n';
            else if (blackCnt == 1) cout << 0 << '\n';
            else cout << ansHeap.top() << '\n';
        } else {
            int x; cin >> x;
            if (isBlack[x]) turnWhite(x);
            else turnBlack(x);
        }
    }
    return 0;
}''',
    explain=[
        ("ch[u].push(0);", "黑点 u 自身往 ch[u] 放 0，确保一端是重心 u 本身的路径能与子树最大距离拼成合法候选"),
        ("delAns(p); ... insAns(p);", "修改 ch[p] 前必须先从全局 ansHeap 摘除旧值，改完再插回新值"),
    ],
    pitfalls=[
        "忘记维护全局黑点总数 blackCnt，导致黑点 ≤ 1 个时访问空的 ansHeap 触发 RE。",
        "修改 sub[cur] 前没判断 sub[cur].size() > 0 就直接调用 ch[p].erase(sub[cur].top())。",
    ],
)

CH2 = CH(
    "[ZJOI2015] 幻想乡战略游戏（点分树求动态带权重心）", "P3345", "省选/NOI-", "https://www.luogu.com.cn/problem/P3345",
    [P("给定一棵 <code>n ≤ 10<sup>5</sup></code> 个节点的带边权树（每个点度数 <code>≤ 20</code>），初始点权均为 0。共 <code>q ≤ 10<sup>5</sup></code> 次操作，每次将点 <code>u</code> 的点权增加 <code>e</code>（可为负，保证修改后点权非负），并询问选取一个最优补给站 <code>x</code> 使总代价 <code>Σ w[v] × dist(x, v)</code> 最小，输出该最小总代价。")],
    sample="输入：\n10 5\n1 2 1\n2 3 1\n2 4 1\n1 5 1\n2 6 1\n2 7 1\n5 8 1\n7 9 1\n1 10 1\n3 1\n2 1\n8 1\n3 1\n4 1\n\n输出：\n0\n1\n4\n5\n6",
    hint=[
        "对于任意候选点 x，利用点分树维护的三个标量 sumW[u]（子树点权和）、sumD[u]（子树到 u 的带权距离和）、sumF[u]（子树到 cfa[u] 的带权距离和），可在 O(log n) 内精确算出全树到 x 的总代价 calc(x)！",
        "树上带权距离和函数具有单峰凸性：从点分树总重心 root 出发，检查原树与 root 相邻的每个方向 v，若 calc(v) < calc(root)，则全局带权重心必然落在 v 所在子连通块中，直接跳到该子块的点分树重心 nxt 继续找！",
    ],
    idea=[
        "建点分树时，除了记录 cfa[nxt] = u，还把原树邻接点与对应子块重心的配对 (v, nxt) 存入 adjC[u]。",
        "单点增量修改 modify(u, delta) 时，沿点分树向上累加 sumW[p]、sumD[p] += delta * dist(u, p) 与 sumF[cur] += delta * dist(u, p)，单次 O(log n)。",
        "定义 calc(x)：沿点分树向上容斥累加 (sumD[p] - sumF[cur]) + (sumW[p] - sumW[cur]) * dist(x, p)，O(log n) 求出以任意节点 x 为补给站的总代价。",
        "查询时从总重心 root 开始：遍历 (v, nxt) ∈ adjC[cur]，若 calc(v) < calc(cur) 则立刻转向 nxt；因度数 ≤ 20 且点分树深 O(log n)，单次定位全局带权重心耗时 O(20 log^2 n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int INF = 1e9;

int n, Q, rootCD;
vector<pair<int, int>> g[MAXN];
vector<pair<int, int>> adjC[MAXN];   // (原树邻接点 v, 对应子连通块点分树重心 nxt)

int dep[MAXN], firstPos[MAXN], eulerCnt;
long long disRoot[MAXN];
int st[19][MAXN << 1], lg[MAXN << 1];

inline int minDepNode(int a, int b) { return dep[a] < dep[b] ? a : b; }

void dfsEuler(int u, int f) {
    dep[u] = dep[f] + 1;
    st[0][++eulerCnt] = u;
    firstPos[u] = eulerCnt;
    for (auto [v, w] : g[u]) if (v != f) {
        disRoot[v] = disRoot[u] + w;
        dfsEuler(v, u);
        st[0][++eulerCnt] = u;
    }
}

void buildST() {
    for (int i = 2; i <= eulerCnt; ++i) lg[i] = lg[i >> 1] + 1;
    for (int j = 1; (1 << j) <= eulerCnt; ++j)
        for (int i = 1; i + (1 << j) - 1 <= eulerCnt; ++i)
            st[j][i] = minDepNode(st[j - 1][i], st[j - 1][i + (1 << (j - 1))]);
}

inline long long getDist(int u, int v) {
    int l = firstPos[u], r = firstPos[v];
    if (l > r) swap(l, r);
    int k = lg[r - l + 1];
    int lca = minDepNode(st[k][l], st[k][r - (1 << k) + 1]);
    return disRoot[u] + disRoot[v] - 2 * disRoot[lca];
}

bool vis[MAXN];
int sz[MAXN], mxp[MAXN], cfa[MAXN], rt, bestMx;
long long sumW[MAXN], sumD[MAXN], sumF[MAXN];

void getRoot(int u, int f, int tot) {
    sz[u] = 1; mxp[u] = 0;
    for (auto [v, w] : g[u]) if (v != f && !vis[v]) {
        getRoot(v, u, tot);
        sz[u] += sz[v];
        mxp[u] = max(mxp[u], sz[v]);
    }
    mxp[u] = max(mxp[u], tot - sz[u]);
    if (mxp[u] < bestMx) bestMx = mxp[u], rt = u;
}

void buildCD(int u, int tot) {
    vis[u] = true;
    getRoot(u, 0, tot);
    for (auto [v, w] : g[u]) if (!vis[v]) {
        int subTot = sz[v];
        bestMx = INF; rt = 0;
        getRoot(v, u, subTot);
        int nxt = rt;
        cfa[nxt] = u;
        adjC[u].push_back({v, nxt});
        buildCD(nxt, subTot);
    }
}

void modify(int u, long long delta) {
    sumW[u] += delta;
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur];
        long long d = getDist(u, p);
        sumW[p] += delta;
        sumD[p] += delta * d;
        sumF[cur] += delta * d;
    }
}

long long calc(int u) {
    long long res = sumD[u];
    for (int cur = u; cfa[cur]; cur = cfa[cur]) {
        int p = cfa[cur];
        long long d = getDist(u, p);
        res += (sumD[p] - sumF[cur]) + (sumW[p] - sumW[cur]) * d;
    }
    return res;
}

long long findBest(int u) {
    long long curCost = calc(u);
    for (auto [v, nxt] : adjC[u]) {
        if (calc(v) < curCost) return findBest(nxt);
    }
    return curCost;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> Q;
    for (int i = 1; i < n; ++i) {
        int u, v, w; cin >> u >> v >> w;
        g[u].push_back({v, w}); g[v].push_back({u, w});
    }
    dfsEuler(1, 0);
    buildST();
    bestMx = INF;
    getRoot(1, 0, n);
    rootCD = rt;
    buildCD(rootCD, n);
    while (Q--) {
        int u;
        long long e;
        cin >> u >> e;
        modify(u, e);
        cout << findBest(rootCD) << '\n';
    }
    return 0;
}''',
    explain=[
        ("adjC[u].push_back({v, nxt});", "把原树邻接方向 v 与对应子块重心 nxt 绑定，实现探测原树方向、按点分树跳跃"),
        ("if (calc(v) < curCost) return findBest(nxt);", "利用树上带权距离和的严格凸性，一旦相邻方向更优即可锁定目标分支并折半缩小范围"),
    ],
    pitfalls=[
        "错误地比较 calc(nxt) < calc(u) 而不是 calc(v) < calc(u)：若直接测子块重心 nxt，可能因为跨越过最优带权重心而导致 calc(nxt) >= calc(u) 误停。",
        "sumW / sumD / sumF 与总代价必须全程用 long long，否则大边权与多次加权会溢出。",
    ],
)

LESSONS = [LESSON(
    79, "树分治（二）：动态点分治（点分树）",
    "掌握点分树的树高与 LCA 性质、双结构容斥消除同子树重复贡献，并灵活挂载树状数组、排序前缀和与可删堆解决动态树问题。",
    85, ["点分树", "动态点分治", "容斥减重"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：点分树", "《算法竞赛》动态点分治专题"],
)]
