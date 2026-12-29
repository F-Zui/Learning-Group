# -*- coding: utf-8 -*-
"""第 78 节 · 树分治（一）：点分治与边分治"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "树上路径统计问题（例如询问树上是否存在长为 <code>k</code> 的路径、统计距离 <code>≤ k</code> 的点对数、求长度恰好为 <code>k</code> 的最少边数路径）若暴力枚举点对需要 <code>O(n<sup>2</sup>)</code>。"
    "<b>树分治</b>把序列上的归并分治搬到树上：本节讲解静态树分治的两大支柱——<b>点分治</b>（反复找重心删点，将路径拆成「跨重心」与「落入子树」两类，递归 <code>O(log n)</code> 层）"
    "与<b>边分治</b>（将多叉树三度化为二叉树后反复找中心边删边，把多子树合并化简为纯粹的左右两侧二叉合并）。"
))
SEC.append(Q(
    "核心跃迁：选重心删根保证每个剩余连通块大小严格减半，整棵树只分治 O(log n) 层；三度化后选中心边，把多叉容斥简化成稳定的两侧合并。"
))

# ================================================================ 主题 1：点分治
SEC.append(INTRO(
    "点分治：以重心为枢纽的静态树上路径分治",
    what=[
        P("对当前尚未处理的树连通块，找出其<b>重心</b> <code>rt</code>（删去 <code>rt</code> 后剩余最大连通块点数不超过当前总点数一半的节点）。树上任意路径要么<b>经过 <code>rt</code></b>，要么<b>完全落在删去 <code>rt</code> 后的某棵子树内</b>。"),
        P("点分治在当前层集中统计所有经过 <code>rt</code> 的合法路径，随后将 <code>rt</code> 标记删除（<code>vis[rt] = true</code>），对每个未删除的邻接连通块递归执行相同过程。"),
    ],
    can=[L([
        "<b>静态树路径计数 / 存在性 / 最值</b>：配合桶或双指针，总时间复杂度 <code>O(n log n)</code> 或 <code>O(n log<sup>2</sup> n)</code>；",
        "<b>多查询离线批处理</b>：每层扫描子树距离时同步检查所有离线询问，无需为每个询问重跑分治；",
        "<b>适用边界</b>：点分治默认树权静态；若题目要求动态单点修改权值并在线查询，需升级为点分树（见第 79 节）。",
    ])],
    frame=[
        C(r'''void getRoot(int u, int f, int tot) {
    sz[u] = 1; mxp[u] = 0;
    for (auto [v, w] : g[u]) if (v != f && !vis[v]) {
        getRoot(v, u, tot);
        sz[u] += sz[v];
        mxp[u] = max(mxp[u], sz[v]);
    }
    mxp[u] = max(mxp[u], tot - sz[u]);
    if (mxp[u] < bestMx) bestMx = mxp[u], rt = u;
}
void solve(int u) {
    vis[u] = true;
    calc(u);                          // 统计所有经过 u 的合法路径
    for (auto [v, w] : g[u]) if (!vis[v]) {
        bestMx = INF; rt = 0;
        getRoot(v, 0, sz[v]);         // 下一层先重求准确子树大小再找重心
        getRoot(rt, 0, sz[v]);        // 以新重心为根校准 sz[] 供再下层使用
        solve(rt);
    }
}''', "点分治找重心与递归核心骨架"),
        T(["关键数组 / 变量", "含义与注意事项"], [
            ["<code>vis[u]</code>", "标记节点是否已作为分治重心被删除，DFS 遇 <code>vis[v]</code> 立即跳过"],
            ["<code>sz[u], mxp[u]</code>", "当前连通块子树大小与删去 <code>u</code> 后的最大块大小"],
            ["<code>tot</code>", "当前连通块总点数；找重心前必须确保 <code>sz[v]</code> 已按当前重心校准"],
            ["<code>used</code>", "记录本层在桶里改过哪些下标，用于 <code>O(子树大小)</code> 精准撤销清空"],
        ]),
        DIAG("mtree", cap="7 点树选取重心 1 删去后，各剩余连通块规模均 ≤ 7/2 = 3", root={
            "t": "重心 1 (已删 vis=1)", "kids": [
                {"t": "子块 A: 2 (sz=3)", "e": "w=4", "kids": [
                    {"t": "4", "e": "w=2"},
                    {"t": "5", "e": "w=1"},
                ]},
                {"t": "子块 B: 3 (sz=2)", "e": "w=3", "kids": [
                    {"t": "6", "e": "w=5"},
                ]},
                {"t": "子块 C: 7 (sz=1)", "e": "w=2"},
            ]
        }, note="跨重心路径只需合并不同子块到 1 的距离（以及各点到 1 自身），随后分治 A/B/C"),
    ],
    cover="覆盖：点分治定义 / 能力 / 重心递归框架",
    think=[
        ("在 solve(u) 递归子树 v 时，为什么有人直接传 sz[v] 找重心可能会算错，再调用一次 getRoot(rt, 0, curTot) 有什么作用？",
         "结论：在以旧点为根做完第一次 getRoot 后，sz[] 数组记录的是以旧起点为根的子树大小，而不是以新重心 rt 为根的子树大小，直接把旧 sz[v] 传给下一层会让 tot 失真。理由：虽然按经典势能分析不校准 sz[v] 也能勉强保持 O(n log n)，但某些依赖准确子树大小（例如建点分树分配树状数组长度）的场景会直接越界或错位；在确定 rt 后多跑一遍 getRoot(rt, 0, curTot)（或专门的 getSz(rt, 0)）仅增加线性常数即可保证 sz[v] 永远精确。常见错路：只用第一次找重心残留的 sz[v] 去给数据结构开空间导致 RE。"),
    ],
))

SEC.append(DERIVE(
    "点分治的关键推导：层数上界与跨根路径的两类去重方法",
    [P("问题：如何保证所有层的总访问点数严格为 <code>O(n log n)</code>？统计经过重心的路径时，怎样避免把「起点终点在同一子树内、绕重心走回头路」的非法路径算进去？")],
    [("① 层数上界：每层规模至少折半",
      [P("由重心性质，删去 <code>rt</code> 后每个子连通块大小 <code>≤ tot / 2</code>。递归到第 <code>d</code> 层时，任何连通块大小不超过 <code>n / 2<sup>d</sup></code>，因此递归深度严格 <code>≤ ⌊log<sub>2</sub> n⌋ + 1</code>。同一层各连通块互不相交，每层总点数 <code>≤ n</code>，故全过程遍历的总点数 <code>≤ n (⌊log<sub>2</sub> n⌋ + 1)</code>。")],
      [P("验证：<code>n = 10<sup>5</sup></code> 时最多 17 层，整棵树累计遍历节点不超过 <code>1.7×10<sup>6</sup></code> 次。")]),
     ("② 跨根路径去重的两种范式：逐子树桶合并 vs 容斥减重",
      [P("<b>范式 A（逐子树桶合并）</b>：先令桶中存入重心自身 <code>dist = 0</code>；依次扫描每个儿子子树 <code>v</code>，先用子树 <code>v</code> 的每个距离 <code>d</code> 去查询前面已入桶的集合（保证两端必属不同子树），再把子树 <code>v</code> 全部距离写入桶中，最后用 <code>used</code> 列表逐个撤销清空。"),
       P("<b>范式 B（整体容斥）</b>：把整棵连通块所有点到 <code>rt</code> 的距离放一起统计满足条件的对数 <code>f(rt, 0)</code>，再对每个儿子子树 <code>v</code> 减去以边权 <code>w</code> 为初值在同子树内多算的对数 <code>f(v, w)</code>。")],
      [P("验证：若统计「距离和为 <code>k</code> 的最少边数」，<code>min</code> 运算没有逆运算（不能减法容斥），此时必须采用范式 A 的逐子树桶合并。")]),
     ("③ 清空陷阱：严禁按值域 memset",
      [P("若桶数组按最大询问值 <code>V = 10<sup>7</sup></code> 开辟，在每层重心执行 <code>memset(buc, 0, sizeof buc)</code> 会使复杂度退化到 <code>O(n·V)</code> 直接超时；必须把写入过的位置记入数组 <code>used</code>，本层结束时只还原 <code>used</code> 中的位置。")],
      [P("验证：每层仅还原 <code>O(tot)</code> 个桶位置，全过程桶操作总计仍严格 <code>O(n log n)</code>。")])],
    [P("结论：点分治以重心折半保证 <code>O(log n)</code> 层，用逐子树桶合并（配 <code>used</code> 列表清空）或容斥减重剔除同子树非法路径，将树上路径统计压至 <code>O(n log n)</code>。")],
    cover="覆盖：重心折半 / 逐子树桶合并 vs 容斥",
    think=[
        ("逐子树桶合并和容斥减重都能排除同子树回头路径，什么题目必须选逐子树桶合并而绝对不能用容斥？",
         "结论：凡是答案维护的是不可逆运算（如取 min、取 max、判存在性或维护最远距离）时，必须采用逐子树桶合并，不能使用容斥。理由：容斥的本质是「总和减去非法部分」，只适用于满足加减可逆性的计数或求和问题（如统计距离不超过 k 的点对个数）；对于像「长为 k 的路径最少边数」这类 min 问题，同子树非法路径若取到了更小边数，你无法把它的影响从 min 里减回来。常见错路：在最值类点分治题里套用容斥模板，结果无法消除非法最小值。"),
    ],
))

SEC.append(WALK(
    "点分治落地：离线查询树上是否存在长为 k 的路径",
    [P('例题 · 【模板】点分治 1 · <a href="https://www.luogu.com.cn/problem/P3806" target="_blank" rel="noopener">洛谷 P3806</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n ≤ 10<sup>4</sup></code> 点的带权树与 <code>m ≤ 100</code> 个询问，每个询问给定整数 <code>k ≤ 10<sup>7</sup></code>，判断树上是否存在距离恰好等于 <code>k</code> 的点对。')],
    [("① 逐子树桶合并与精准撤销流程",
      [C(r'''void calc(int u) {
    vector<int> used;
    hasDist[0] = true; used.push_back(0);
    for (auto [v, w] : g[u]) if (!vis[v]) {
        vector<int> sub;
        collectDist(v, u, w, sub);
        for (int d : sub)
            for (int i = 1; i <= m; ++i)
                if (!ok[i] && qs[i] >= d && hasDist[qs[i] - d]) ok[i] = true;
        for (int d : sub) if (!hasDist[d]) {
            hasDist[d] = true; used.push_back(d);
        }
    }
    for (int d : used) hasDist[d] = false;
}''', "逐子树桶合并 + used 列表还原"),
       DIAG("flow", cap="点分治处理离线定长路径询问的执行流程", items=[
           "读入树与全部 m 个询问 qs[1..m]，首次找全树重心 rt",
           {"c": "vis[rt] = true; hasDist[0] = true;", "t": "删除重心并置距离 0 合法"},
           {"q": "还有未扫描的邻接子树 v ？", "yes": "收集子树距离 sub -> 与桶内匹配更新 ok[i] -> 把 sub 写入桶并记入 used", "no": "按 used 逐个清空 hasDist"},
           "对每个未删除邻接点 v 找子连通块重心并递归 solve(nxtRt)",
       ])],
      [P("必须先把整棵子树 <code>v</code> 的距离全部收集进 <code>sub</code> 并完成查询匹配，之后才能把 <code>sub</code> 写入 <code>hasDist</code>，否则子树内部两个点会相互匹配出非法回头路径。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 10005;
const int MAXV = 10000005;
const int INF = 1e9;

int n, m, qs[105];
bool ok[105], vis[MAXN], hasDist[MAXV];
vector<pair<int, int>> g[MAXN];
int sz[MAXN], mxp[MAXN], rt, bestMx;

void getRoot(int u, int f, int tot) {
    sz[u] = 1;
    mxp[u] = 0;
    for (auto [v, w] : g[u]) {
        if (v == f || vis[v]) continue;
        getRoot(v, u, tot);
        sz[u] += sz[v];
        mxp[u] = max(mxp[u], sz[v]);
    }
    mxp[u] = max(mxp[u], tot - sz[u]);
    if (mxp[u] < bestMx) {
        bestMx = mxp[u];
        rt = u;
    }
}

void collectDist(int u, int f, int d, vector<int>& sub) {
    if (d >= MAXV) return;
    sub.push_back(d);
    for (auto [v, w] : g[u]) {
        if (v == f || vis[v]) continue;
        collectDist(v, u, d + w, sub);
    }
}

void calc(int u) {
    vector<int> used;
    hasDist[0] = true;
    used.push_back(0);
    for (auto [v, w] : g[u]) {
        if (vis[v]) continue;
        vector<int> sub;
        collectDist(v, u, w, sub);
        for (int d : sub) {
            for (int i = 1; i <= m; ++i) {
                if (!ok[i] && qs[i] >= d && hasDist[qs[i] - d]) ok[i] = true;
            }
        }
        for (int d : sub) {
            if (!hasDist[d]) {
                hasDist[d] = true;
                used.push_back(d);
            }
        }
    }
    for (int d : used) hasDist[d] = false;
}

void solve(int u, int tot) {
    vis[u] = true;
    calc(u);
    getRoot(u, 0, tot);
    for (auto [v, w] : g[u]) {
        if (vis[v]) continue;
        int subTot = sz[v];
        bestMx = INF;
        rt = 0;
        getRoot(v, u, subTot);
        solve(rt, subTot);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i < n; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }
    for (int i = 1; i <= m; ++i) {
        cin >> qs[i];
        if (qs[i] == 0) ok[i] = true;
    }
    bestMx = INF;
    getRoot(1, 0, n);
    solve(rt, n);
    for (int i = 1; i <= m; ++i) {
        cout << (ok[i] ? "AYE\n" : "NAY\n");
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P3806）")],
      [P("单次收集子树距离若超过 <code>MAXV</code>（<code>10<sup>7</sup></code>）直接剪枝返回，防止数组越界；总时间复杂度 <code>O(mn log n)</code>。")])],
    [P("竞赛用法：离线处理 <code>m</code> 组定长询问时直接在 <code>calc(u)</code> 里顺带遍历 <code>1..m</code>，无需重复做 <code>m</code> 次点分治；若询问 <code>k == 0</code> 需按题意确认单点是否合法。")],
    cover="覆盖：洛谷 P3806 / 点分治 + 桶合并",
    tags=["模型：定长路径判定", "O(mn log n)", "坑：used 还原与剪枝越界"],
    think=[
        ("在 P3806 的 calc(u) 中，为什么一开始要设 hasDist[0] = true，且必须等整棵子树收集并查询完毕后才写入 hasDist？",
         "结论：设 hasDist[0] = true 是为了匹配「一端恰好是重心 u 本身、另一端在某棵子树中」的路径；推迟写入则是为了防止同一棵子树里的两个点互相拼成折返路径。理由：如果不放 0，则从重心 u 出发直达某点 x 的合法路径（长度为 d）查不到 qs[i] - d == 0 会漏判；如果边收集边写入，同子树先访问的点会留在桶里被后访问的点匹配到，把不经过 u 的折返路径误判为合法路径。常见错路：只用子树互相匹配漏掉重心端点，导致链状树全部输出 NAY。"),
    ],
))

# ================================================================ 主题 2：边分治与多叉树三度化
SEC.append(INTRO(
    "边分治与三度化：把多叉合并彻底降维成两侧二叉合并",
    what=[
        P("<b>边分治</b>每层不在树上删点，而是挑选一条<b>中心边</b> <code>(u, v)</code> 删去，将连通块一分为二，集中合并分别落在 <code>u</code> 侧与 <code>v</code> 侧的跨边路径，再分别递归两侧连通块。"),
        P("在菊花图上直接删边每次只能拆下 1 个叶子，层数会退化到 <code>O(n)</code>。解决办法是先做<b>多叉树三度化</b>：当一个点拥有超过 2 个儿子时，引入若干<b>权值为 0 的虚边与虚点</b>，把该点的所有儿子串成二叉树结构，使全树最大度数严格 <code>≤ 3</code>。"),
    ],
    can=[L([
        "<b>两侧二叉合并极度友好</b>：每层只需要合并左、右两个集合，可直接用双指针、FFT/NTT 或两棵虚树合并，无需处理点分治的多子树容斥；",
        "<b>复杂度与规模可控</b>：三度化后总点数 <code>≤ 2n</code>，每层中心边保证两侧规模都在 <code>[N/3, 2N/3]</code> 内，总层数 <code>≤ log<sub>3/2</sub>(2n)</code>。",
    ])],
    frame=[
        C(r'''// 多叉树三度化（串链式）：每个点的儿子用 0 权虚点依次挂成度数 <= 3 的树
void rebuild(int u, int f) {
    vector<pair<int, int>> ch;
    for (auto [v, w] : og[u]) if (v != f) ch.push_back({v, w});
    int cur = u, m = (int)ch.size();
    for (int i = 0; i < m; ++i) {
        addEdge(cur, ch[i].first, ch[i].second);
        if (i + 2 < m) {                 // 后面还剩至少 2 个儿子，新建 0 权虚点承接
            int nv = ++totV;
            addEdge(cur, nv, 0);
            cur = nv;
        }
    }
    for (auto [v, w] : ch) rebuild(v, u);
}''', "多叉树三度化核心代码"),
        DIAG("compare", cap="点分治 vs 边分治（三度化）核心对比",
             left=("点分治（删重心）", [
                 "不改原树结构，点数保持 n",
                 "递归深度 ≤ log₂ n，常数最小",
                 "每层需合并多个子树（逐子树桶或容斥）",
                 "适合桶计数、双指针容斥与建点分树",
             ]),
             right=("边分治（三度化 + 删中心边）", [
                 "加 0 权虚点至最多 2n 个点，需区分实点/虚点",
                 "递归深度 ≤ log₃/₂(2n)，常数略大于点分治",
                 "每层只合并左、右两个集合，零容斥",
                 "适合涉及多棵树联合、凸包合并或复杂两集合合并",
             ])),
    ],
    cover="覆盖：边分治概念 / 三度化骨架 / 点边分治对比",
))

SEC.append(DERIVE(
    "边分治的关键推导：为什么三度化点数 ≤ 2n 且中心边必有 ≤ 2/3 平衡比",
    [P("问题：引入虚点会不会让树规模暴涨？凭什么保证任意最大度数 <code>≤ 3</code> 的树中，一定能找到一条删去后两侧均不超过 <code>2N / 3</code> 的中心边？")],
    [("① 三度化点数上界",
      [P("在串链三度化中，一个拥有 <code>m</code> 个儿子的节点仅在 <code>m ≥ 3</code> 时新建 <code>m - 2</code> 个虚点。把所有非叶节点的 <code>m - 2</code> 求和：由于全树总儿子数为 <code>n - 1</code>，新建虚点总数至多 <code>n - 2</code>，因此新树总点数 <code>totV ≤ 2n - 2 &lt; 2n</code>，且所有节点度数严格 <code>≤ 3</code>。")],
      [P("验证：一棵 <code>1</code> 个中心连着 <code>n - 1</code> 个叶子的菊花图，三度化后新增 <code>n - 3</code> 个虚点，总点数 <code>2n - 3</code>，最大度数恰为 3。")]),
     ("② 中心边 1/3 ~ 2/3 平衡定理",
      [P("设当前连通块有 <code>N ≥ 2</code> 个点，先取该连通块的一个点重心 <code>rt</code>，则 <code>rt</code> 删去后的每个连通块大小均 <code>≤ N / 2</code>。又因为 <code>rt</code> 的度数不超过 3，其余 <code>N - 1</code> 个点最多分到 3 个分支里，由抽屉原理最大分支大小至少为 <code>⌈(N - 1) / 3⌉ ≥ N / 3</code>（当 <code>N ≥ 2</code>）。选 <code>rt</code> 连向这个最大分支的边作为中心边，两侧大小必然落在 <code>[N / 3, 2N / 3]</code> 之间！")],
      [P("验证：即使极端到 <code>N = 4</code> 的星型三叉树，选任意一条边分出 <code>1</code> 与 <code>3</code>，随后一步即终止；一般情形每层规模乘以 <code>2 / 3</code>，分治深度至多 <code>log<sub>3/2</sub>(2n)</code>。")])],
    [P("结论：三度化以至多翻倍的点数换取严格 <code>≤ 3</code> 的度数上界，使边分治稳定在 <code>O(log n)</code> 层，每层仅做一次纯粹的两集合合并。")],
    cover="覆盖：三度化点数上界 / 2/3 平衡定理",
    think=[
        ("边分治三度化加入虚点与 0 权虚边后，统计路径点对时哪两个细节不注意就会立刻 WA？",
         "结论：第一，收集左右两侧距离集合时，只有编号 <= n 的原树实点才能加入集合，虚点仅用于中转遍历绝不能参与点对计数；第二，成对无向边数组空间必须按 2 * totV >= 4n 开辟，且边下标从 2 开始以配合 e ^ 1 同步标记删边。理由：虚点是为了拆度数临时造的占位节点，若把虚点算进点对就会凭空多出大量虚假 0 权路径；而若只删正向边 e 不删反向边 e ^ 1，DFS 会从另一侧倒穿回来引发死循环。常见错路：数组按 2n 开边表导致三度化后越界 RE。"),
    ],
))

SEC.append(WALK(
    "用法 · 边分治三度化统计树上距离 ≤ k 的点对数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4178" target="_blank" rel="noopener">洛谷 P4178 Tree</a> <span class="badge diff">省选/NOI-</span> —— 给定 <code>n ≤ 4×10<sup>4</sup></code> 点的带权树与整数 <code>k ≤ 2×10<sup>4</sup></code>，统计树上距离 <code>≤ k</code> 的无序点对数量。')],
    [("① 找中心边与左右两侧双指针合并",
      [C(r'''void solve(int u, int tot) {
    if (tot <= 1) return;
    bestMx = INF; bestE = -1;
    getEdge(u, 0, tot);
    int eu = bestU, ev = bestV, ew = ewgt[bestE], sv = bestSzV;
    del[bestE] = del[bestE ^ 1] = true;
    vector<int> dL, dR;
    collect(eu, 0, 0, dL);
    collect(ev, 0, 0, dR);
    sort(dL.begin(), dL.end());
    sort(dR.begin(), dR.end());
    int j = (int)dR.size() - 1;
    for (int a : dL) {
        while (j >= 0 && a + dR[j] + ew > K) --j;
        if (j < 0) break;
        ans += j + 1;
    }
    solve(ev, sv);
    solve(eu, tot - sv);
}''', "边分治删中心边 + 两侧排序双指针（零容斥）")],
      [P("由于中心边 <code>(eu, ev)</code> 已把连通块彻底切成互不相交的两半，<code>dL</code> 与 <code>dR</code> 任意配对都是合法简单路径，不需要任何同子树减重容斥。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXV = 80005;
const int MAXE = 160010;
const int INF = 1e9;

int n, K, totV;
vector<pair<int, int>> og[40005];
int head[MAXV], to[MAXE], ewgt[MAXE], nxt[MAXE], ecnt = 1;
bool del[MAXE];
int sz[MAXV], bestMx, bestE, bestU, bestV, bestSzV;
long long ans;

inline void addEdge(int u, int v, int w) {
    to[++ecnt] = v; ewgt[ecnt] = w; nxt[ecnt] = head[u]; head[u] = ecnt;
    to[++ecnt] = u; ewgt[ecnt] = w; nxt[ecnt] = head[v]; head[v] = ecnt;
}

void rebuild(int u, int f) {
    vector<pair<int, int>> ch;
    for (auto [v, w] : og[u]) if (v != f) ch.push_back({v, w});
    int cur = u, m = (int)ch.size();
    for (int i = 0; i < m; ++i) {
        addEdge(cur, ch[i].first, ch[i].second);
        if (i + 2 < m) {
            int nv = ++totV;
            addEdge(cur, nv, 0);
            cur = nv;
        }
    }
    for (auto [v, w] : ch) rebuild(v, u);
}

void getEdge(int u, int f, int tot) {
    sz[u] = 1;
    for (int e = head[u]; e; e = nxt[e]) {
        if (del[e]) continue;
        int v = to[e];
        if (v == f) continue;
        getEdge(v, u, tot);
        sz[u] += sz[v];
        int mx = max(sz[v], tot - sz[v]);
        if (mx < bestMx) {
            bestMx = mx;
            bestE = e;
            bestU = u;
            bestV = v;
            bestSzV = sz[v];
        }
    }
}

void collect(int u, int f, int d, vector<int>& vec) {
    if (d > K) return;
    if (u <= n) vec.push_back(d);
    for (int e = head[u]; e; e = nxt[e]) {
        if (del[e]) continue;
        int v = to[e];
        if (v == f) continue;
        collect(v, u, d + ewgt[e], vec);
    }
}

void solve(int u, int tot) {
    if (tot <= 1) return;
    bestMx = INF;
    bestE = -1;
    getEdge(u, 0, tot);
    int eu = bestU, ev = bestV, ew = ewgt[bestE], sv = bestSzV;
    del[bestE] = del[bestE ^ 1] = true;
    vector<int> dL, dR;
    collect(eu, 0, 0, dL);
    collect(ev, 0, 0, dR);
    sort(dL.begin(), dL.end());
    sort(dR.begin(), dR.end());
    int j = (int)dR.size() - 1;
    for (int a : dL) {
        while (j >= 0 && a + dR[j] + ew > K) --j;
        if (j < 0) break;
        ans += j + 1;
    }
    solve(ev, sv);
    solve(eu, tot - sv);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        og[u].push_back({v, w});
        og[v].push_back({u, w});
    }
    cin >> K;
    totV = n;
    rebuild(1, 0);
    solve(1, totV);
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P4178）")],
      [P("总时间复杂度 <code>O(n log<sup>2</sup> n)</code>（每层排序 + 双指针）；注意 <code>ecnt = 1</code> 使正反边编号为 <code>2k, 2k+1</code>，删边 <code>del[bestE] = del[bestE ^ 1] = true</code> 一步到位。")])],
    [P("竞赛用法：常规距离区间统计用点分治容斥或边分治均可；当合并两个集合本身需要复杂结构（如卷积、凸包、另一棵树的虚树）时，边分治的「纯两侧合并」优势极其明显。")],
    cover="覆盖：边分治三度化 + 双指针 / 洛谷 P4178",
    tags=["模型：边分治两侧合并", "O(n log² n)", "坑：虚点不计数与 4n 边表"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：每层重心用 memset 清空值域桶。</b> 当距离值域 <code>V = 10<sup>7</sup></code> 时，<code>memset</code> 直接变成 <code>O(nV)</code> TLE，必须记录 <code>used</code> 列表逐项清零。",
    "<b>错 2：边收集子树边更新桶。</b> 会让同一子树内的两个节点互相配对，统计出不经过重心的回头路径。",
    "<b>错 3：点分治漏算「重心本身作为路径一端」。</b> 桶合并必须先置 <code>hasDist[0] = true</code>（或 <code>minEdge[0] = 0</code>），否则漏掉所有以重心为端点的路径。",
    "<b>错 4：边分治三度化后数组没翻倍或误计虚点。</b> 点数组需开 <code>2n</code>、无向边表需开 <code>4n</code>，且距离收集仅在 <code>u ≤ n</code> 时计入有效点。",
]))

SEC.append(REPRO(
    "关掉页面分别独立默写「点分治找重心 + 桶合并」与「边分治三度化 + 找中心边」，在随机 100 点树与菊花图上用 O(n^2) 暴力对拍距离 ≤ k 的点对数。",
    "尝试在边分治中去掉三度化直接跑菊花图，打印递归深度，直观感受不三度化为何会退化到 O(n^2)。",
))

M = MATH("数学补给：树分治复杂度主定理与常数估算", [
    P("<b>1. 点分治递归式</b>：设单层扫描与合并耗时 <code>O(N)</code>（桶法）或 <code>O(N log N)</code>（排序双指针），各子块大小满足 <code>Σ N<sub>i</sub> = N - 1</code> 且 <code>N<sub>i</sub> ≤ N / 2</code>。按深度逐层展开，每层点数总和 <code>≤ n</code>，层数 <code>≤ ⌊log<sub>2</sub> n⌋ + 1</code>，总时间严格为 <code>O(n log n)</code> 或 <code>O(n log<sup>2</sup> n)</code>。"),
    P("<b>2. 边分治递归式</b>：三度化后总点数 <code>N<sub>0</sub> ≤ 2n</code>，每次拆分满足 <code>max(N<sub>1</sub>, N<sub>2</sub>) ≤ (2/3) N</code>，层数上界为 <code>log<sub>3/2</sub>(2n) ≈ 1.71 log<sub>2</sub>(2n)</code>。以 <code>n = 4×10<sup>4</sup></code> 计，点数至多 <code>8×10<sup>4</sup></code>，层数约 28 层，空间仅需约 5 MB，实测耗时通常低于 150 ms。"),
])

CHECK = [
    "能不看页面默写出点分治找重心、校准子树大小、逐子树桶合并与 used 还原模板。",
    "能区分什么时候可以用容斥减重、什么时候必须用逐子树桶合并。",
    "能解释边分治为何需要三度化，并手写串链式三度化建图代码。",
]

CH1 = CH(
    "[国家集训队] 聪聪可可", "P2634", "提高+/省选-", "https://www.luogu.com.cn/problem/P2634",
    [P("给定一棵 <code>n ≤ 2×10<sup>4</sup></code> 个节点的带权树，随机选定一个<b>有序</b>点对 <code>(u, v)</code>（允许 <code>u = v</code>），求路径权值和为 <code>3</code> 的倍数的概率，以最简分数 <code>a/b</code> 格式输出。")],
    sample="输入：\n5\n1 2 1\n1 3 2\n1 4 1\n2 5 3\n\n输出：\n13/25",
    hint=[
        "只关心路径长度模 3 的余数（0、1、2），直接用大小为 3 的桶 cnt[0..2] 即可完成每层统计！",
        "注意题目统计的是有序点对：不同两点的合法路径 (u, v) 与 (v, u) 算 2 次，且每个单点自身 (u, u) 路径长为 0 也算 1 次！",
    ],
    idea=[
        "点分治每层删去重心 rt 后，用大小为 3 的数组 buc[0..2] 记录已扫描子树（含重心自身 buc[0] = 1）到 rt 距离模 3 的点数。",
        "扫描当前儿子子树 v，统计该子树内距离模 3 的频次 sub[0..2]，则跨子树无序合法路径增加 sub[0]*buc[0] + sub[1]*buc[2] + sub[2]*buc[1]。",
        "有序合法点对总数 = 2 × 无序合法点对总数 + n（加上 n 个自环 (u, u)），总方案数为 n × n，最后除以 gcd 约分输出。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 20005;
const int INF = 1e9;

int n;
vector<pair<int, int>> g[MAXN];
bool vis[MAXN];
int sz[MAXN], mxp[MAXN], rt, bestMx;
long long pairAns;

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

void collectMod(int u, int f, int rem, long long sub[3]) {
    sub[rem]++;
    for (auto [v, w] : g[u]) {
        if (v == f || vis[v]) continue;
        collectMod(v, u, (rem + w) % 3, sub);
    }
}

void calc(int u) {
    long long buc[3] = {1, 0, 0};
    for (auto [v, w] : g[u]) {
        if (vis[v]) continue;
        long long sub[3] = {0, 0, 0};
        collectMod(v, u, w % 3, sub);
        pairAns += sub[0] * buc[0] + sub[1] * buc[2] + sub[2] * buc[1];
        for (int r = 0; r < 3; ++r) buc[r] += sub[r];
    }
}

void solve(int u, int tot) {
    vis[u] = true;
    calc(u);
    getRoot(u, 0, tot);
    for (auto [v, w] : g[u]) {
        if (vis[v]) continue;
        int subTot = sz[v];
        bestMx = INF; rt = 0;
        getRoot(v, u, subTot);
        solve(rt, subTot);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v, w; cin >> u >> v >> w;
        g[u].push_back({v, w % 3});
        g[v].push_back({u, w % 3});
    }
    bestMx = INF;
    getRoot(1, 0, n);
    solve(rt, n);
    long long num = pairAns * 2 + n;
    long long den = 1LL * n * n;
    long long g0 = std::gcd(num, den);
    cout << num / g0 << '/' << den / g0 << '\n';
    return 0;
}''',
    explain=[
        ("long long buc[3] = {1, 0, 0};", "初值 buc[0] = 1 代表重心 u 自身到自己距离余 0"),
        ("long long num = pairAns * 2 + n;", "把无序对乘 2 转为有序对，并补上 n 个起点等于终点的 (u, u)"),
    ],
    pitfalls=[
        "忘记加 n 个 (u, u) 或忘记乘 2 转成有序点对。",
        "pairAns 和 n * n 在 n = 20000 时可能超过 32 位 int 上限，必须使用 long long。",
    ],
)

CH2 = CH(
    "[IOI2011] Race（点分治桶维护最少边数）", "P4149", "省选/NOI-", "https://www.luogu.com.cn/problem/P4149",
    [P("给定一棵 <code>n ≤ 2×10<sup>5</sup></code> 个节点（编号 <code>0..n-1</code>）的带权树与目标长度 <code>k ≤ 10<sup>6</sup></code>，求树上边权和<b>恰好等于</b> <code>k</code> 的简单路径最少包含多少条边；若不存在输出 <code>-1</code>。")],
    sample="输入：\n4 3\n0 1 1\n1 2 2\n1 3 4\n\n输出：\n2",
    hint=[
        "求「最少边数」是取 min 运算，不具备减法逆运算，不能做容斥，必须用逐子树桶合并！",
        "维护桶 minE[d] 表示当前重心之前已扫描子树中，到重心距离为 d 的最小边数（初始 minE[0] = 0，其余为 INF），每层结束后只还原 used 列表中的位置。",
    ],
    idea=[
        "全局开数组 minE[0..K] 并初始化为 INF；在每个重心 u 处设 minE[0] = 0，逐个处理未删除邻接子树 v。",
        "对子树 v 收集所有满足 dist <= K 的二元组 (dist, edges)：先用 edges + minE[K - dist] 更新全局答案 ans，再把本子树的 (dist, edges) 刷入 minE[] 并记入 used。",
        "所有子树处理完毕后，按 used 列表把改过的 minE[d] 全部重置回 INF，再递归各子连通块。",
        "总时间复杂度 O(n log n)，空间复杂度 O(n + K)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
const int MAXK = 1000005;
const int INF = 1e9;

int n, K;
vector<pair<int, int>> g[MAXN];
bool vis[MAXN];
int sz[MAXN], mxp[MAXN], rt, bestMx;
int minE[MAXK], ans = INF;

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

void collect(int u, int f, int d, int step, vector<pair<int, int>>& sub) {
    if (d > K || step >= ans) return;
    sub.push_back({d, step});
    for (auto [v, w] : g[u]) {
        if (v == f || vis[v]) continue;
        collect(v, u, d + w, step + 1, sub);
    }
}

void calc(int u) {
    vector<int> used;
    minE[0] = 0;
    used.push_back(0);
    for (auto [v, w] : g[u]) {
        if (vis[v]) continue;
        vector<pair<int, int>> sub;
        collect(v, u, w, 1, sub);
        for (auto [d, st] : sub) {
            if (minE[K - d] < INF) ans = min(ans, st + minE[K - d]);
        }
        for (auto [d, st] : sub) {
            if (st < minE[d]) {
                if (minE[d] == INF) used.push_back(d);
                minE[d] = st;
            }
        }
    }
    for (int d : used) minE[d] = INF;
}

void solve(int u, int tot) {
    vis[u] = true;
    calc(u);
    getRoot(u, 0, tot);
    for (auto [v, w] : g[u]) {
        if (vis[v]) continue;
        int subTot = sz[v];
        bestMx = INF; rt = 0;
        getRoot(v, u, subTot);
        solve(rt, subTot);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> K;
    for (int i = 1; i < n; ++i) {
        int u, v, w; cin >> u >> v >> w;
        ++u; ++v;                       // 题目节点编号为 0..n-1，统一转为 1..n
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }
    fill(minE, minE + K + 1, INF);
    bestMx = INF;
    getRoot(1, 0, n);
    solve(rt, n);
    cout << (ans == INF ? -1 : ans) << '\n';
    return 0;
}''',
    explain=[
        ("++u; ++v;", "P4149 原题节点编号从 0 开始，统一加 1 避免与空父节点 0 冲突"),
        ("if (d > K || step >= ans) return;", "超过目标长度 K 或边数已不优于当前最优解时直接剪枝"),
    ],
    pitfalls=[
        "忘记题目输入是 0-indexed，直接以 0 作为无父标记导致 0 号节点被误跳过。",
        "有边权为 0 的边时，若只判 minE[d] == INF 才更新会漏掉更少边数的更优值，应判断 st < minE[d]。",
    ],
)

LESSONS = [LESSON(
    78, "树分治（一）：点分治与边分治",
    "掌握点分治找重心、逐子树桶合并与精准撤销清空，以及边分治的多叉树三度化与两侧二叉合并。",
    85, ["点分治", "边分治", "三度化"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：树分治（点分治 / 边分治）", "《算法竞赛进阶指南》树分治专题"],
)]
