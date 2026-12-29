# -*- coding: utf-8 -*-
"""第 82 节 · 最小树形图（朱刘算法）与仙人掌 / 圆方树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "当最小生成树走到有向图，以及当树论算法试图延伸到带环的无向图，便引出本节两大高阶图论模型："
    "<b>最小树形图（朱刘 / Edmonds 算法）</b>在有向带权图中求以指定点为根的最小权外向生成树；"
    "<b>仙人掌与广义圆方树</b>则为每个点双连通分量引入「方点」，把仙人掌乃至任意一般无向图的连通与路径问题统一还原到真正的树结构上求解。"
))
SEC.append(Q("有向图消环靠「缩环改权」迭代收敛（朱刘），无向图消环靠「点双建方点」一次成树（圆方树）。"))

# ================================================================ 主题 1：最小树形图（朱刘算法）
SEC.append(INTRO(
    "最小树形图（朱刘算法）：有向图上的最小生成树",
    what=[P(
        "给定带权有向图 G = (V, E) 和指定根节点 r，<b>树形图（外向生成树）</b>是一个含 n - 1 条有向边的子图，使得从根 r 出发能到达所有 n 个节点（等价于：根入度为 0，其余 n - 1 个点入度恰为 1，且不含任何有向环）。"
        "边权和最小的树形图称为<b>最小树形图（DMST）</b>；求解它的经典算法是由朱永津、刘振宏与 Edmonds 分别提出的<b>朱刘算法</b>。"
    )],
    can=[L([
        "<b>固定根最小树形图</b>：O(nm) 求出以 r 为根的最小树形图总权值，若存在不可达点则准确判无解（输出 -1）；",
        "<b>不定根最小树形图</b>：新建虚拟超级源点 0，向原图每个点 i 连一条边权为 M = (&sum; |w| + 1) 的有向边；以 0 为根跑朱刘算法，若结果 &ge; 2M 说明原图不连通，否则答案减 M 即最优不定根树形图（选到的那条出边指向的即最优根）；",
        "<b>适用边界</b>：支持重边与负权边，但在算法实现中必须显式过滤掉自环（<code>u != v</code>）。"
    ])],
    frame=[
        C(r'''// 朱刘算法每轮维护的四个核心数组
struct Edge { int u, v; long long w; };
long long in[N];     // 点 v 当前最小入边权
int pre[N];          // 点 v 当前最小入边的前驱
int vis[N];          // 顺着 pre 回溯判环时的访问标记（记录起点编号）
int id[N];           // 缩点后的新节点编号（0 表示尚未分配）''', "基本框架与核心数组"),
        T(["阶段", "核心动作", "复杂度"], [
            ["1. 找最小入边", "遍历所有非自环边，为每个 v != root 挑最小入边 pre[v]、in[v]", "O(m)"],
            ["2. 判无解与找环", "若有非根点无入边直接返回 -1；沿 pre 指针回溯标记所有有向环", "O(n)"],
            ["3. 缩环与改权", "无环即结束；有环则把每条入边 (u,v,w) 改写为 (id[u], id[v], w - in[v])", "O(m)"],
        ]),
        DIAG("flow", cap="朱刘算法迭代主流程（选最小入边 → 判环 → 缩点改权）", items=[
            "初始化 in[1..n] = INF, pre[1..n] = 0",
            {"c": "for (e : edges) if (e.u != e.v && e.w < in[e.v]) in[e.v]=e.w, pre[e.v]=e.u;", "t": "为除根外的每个点选最小入边"},
            {"q": "存在非根点 in[v] == INF？", "yes": "不可达，直接返回 -1（无解）", "no": "累加 sum(in[v])，沿 pre 扫描全部有向环"},
            {"q": "本轮有向环个数 cnt == 0？", "yes": "所有入边已构成无环外向树，返回总答案", "no": "每个环缩为一个新点，其余点各自编号"},
            {"c": "e.w -= in[e.v]; e.u = id[e.u]; e.v = id[e.v];", "t": "缩点重连边并改写边权，更新 n 与 root 进入下一轮"},
        ]),
    ],
    cover="覆盖：最小树形图定义 / 不定根转化 / 朱刘流程",
    think=[
        ("如果不定根最小树形图新建超级源点 0 连向所有点，边权为什么必须严格大于所有原边权之和（M = sum(w) + 1），而不能随便设为 0？",
         "结论：设边权大于全图正边权和，是为了强制最小树形图从超级源点 0 出发恰好只选一条出边。理由：若从 0 到所有点的边权都设为 0，最小树形图为了省钱会直接从 0 向每个点各连一条 0 权边，得到一朵以 0 为中心的菊花，对应原图里选了多个根的森林而非单根树形图。把边权设为 M = sum(w) + 1 后，每多选一条 0 的出边就多花 M，严格大于原图任意合法树形图的全部代价之和，因此只要原图存在某点能到达全图，算法必定只选一条 0 的出边；若结果 >= 2M，则说明没有任何单点能覆盖全图（无解）。常见错路：把 M 设成 max(w) + 1，导致原图边权和超过 M 时算法宁愿多选一条虚边。"),
    ],
))

SEC.append(DERIVE(
    "朱刘算法核心推导：为什么缩环后把入边权改成 w - in[v] 就等价于原问题",
    [P("问题：为每个非根点贪心选最小入边，权值和一定是任意树形图的理论下界；一旦选出的边集合出现有向环，必须破环换边，如何把「破环选最优替换边」转化为规模更小的同类子问题？")],
    [("① 替换环上入边的净代价增量",
      [P("假设贪心选出的最小入边集合中存在一个有向环 C（显然环 C 不含根 r，因为 r 无入边）。任何合法树形图都必须让环 C 至少有一条外部入边 <code>(u, v, w)</code>（其中 <code>u &notin; C, v &isin; C</code>），才能从根进入环 C。同时节点 <code>v</code> 在树形图中入度只能为 1，因此引入 <code>(u, v, w)</code> 时必须删掉 <code>v</code> 在环上原有的最小入边 <code>in[v]</code>，由此带来的权值净增量恰好为 <b>w - in[v]</b>。")],
      [P("验证：设环 <code>2 &harr; 3</code>（边权均为 1，总计 2），外部边 <code>1 &rarr; 2</code> 权 5、<code>1 &rarr; 3</code> 权 4。引入 <code>1 &rarr; 3</code> 删 <code>2 &rarr; 3</code>，净增 4 - 1 = 3，总权 2 + 3 = 5，与直接手算最小树形图 <code>1&rarr;3&rarr;2</code>（4 + 1 = 5）完全一致。")]),
     ("② 缩环递归与 O(nm) 迭代上界",
      [P("更进一步可以证明，总存在一棵最优树形图恰好只从外部进入环 C 一次（若进入多次，可保留环上路径并替换为更廉价的环内最小入边，不劣于原解）。因此把环 C 缩成一个新点，并将所有指向 <code>v &isin; C</code> 的边权减去 <code>in[v]</code>（环内边变为自环，下一轮自动忽略），新图的最小树形图权值加上本轮所有最小入边之和，严格等于原图的最小树形图权值。每轮只要存在至少一个环（环长 &ge; 2），缩点后点数至少减少 1，故至多迭代 n - 1 轮，总时间 O(nm)。")],
      [P("验证：若图有 2 个互不相交的环，单轮同时把 2 个环各缩成 1 点，点数至少减少 2，且互不影响各自入边权修改（因为每条边仅依据其终点 <code>v</code> 减去 <code>in[v]</code>）。")])],
    [P("结论：朱刘算法通过「选最小入边 &rarr; 缩环并将所有入边权减去 <code>in[v]</code> &rarr; 迭代直至无环」，在 O(nm) 时间与 O(n + m) 空间内严格求得最小树形图。")],
    cover="覆盖：缩环净增量 w - in[v] / O(nm) 迭代收敛",
    think=[
        ("在朱刘算法缩点改权时，对于终点 v 不在任何环里的边 (u, v, w)，为什么代码中可以直接对所有边统一执行 e.w -= in[e.v] 而不必特意区分 v 是否在环里？",
         "结论：统一减去 in[e.v] 同样正确，且代码更简洁不易出错。理由：对不在环里的非根点 v，本轮它的最小入边权 in[v] 也已经被提前累加进总答案 ans 了！如果后续轮次为了打破上层大环而被迫把 v 的入边换成了另一条边 (u, v, w)，净增代价同样是 w - in[v]；如果 v 继续保留原来的最小入边，其新边权恰好是 in[v] - in[v] = 0，在下一轮会被免费选中且不重复计费。唯一要注意的是必须在修改 e.u / e.v 之前用旧的 e.v 取 in[e.v]，且根节点的 in[root] 必须显式设为 0。常见错路：先改了 e.v = id[e.v] 再写 e.w -= in[e.v]，导致减错下标。"),
    ],
))

SEC.append(WALK(
    "朱刘算法模板落地：求指定根的最小树形图",
    [P('例题 · 【模板】最小树形图 · <a href="https://www.luogu.com.cn/problem/P4716" target="_blank" rel="noopener">洛谷 P4716</a> <span class="badge diff">省选-</span> —— 给定 n &le; 100 个点、m &le; 10<sup>4</sup> 条有向带权边（边权 &isin; [0, 10<sup>6</sup>]）及根节点 r，求以 r 为根的最小树形图边权和，不存在则输出 -1。')],
    [("① 最小入边与沿 pre 找有向环",
      [C(r'''fill(in.begin(), in.begin() + n + 1, INF);
fill(pre.begin(), pre.begin() + n + 1, 0);
for (auto &e : edges) {
    if (e.u != e.v && e.w < in[e.v]) {
        in[e.v] = e.w;
        pre[e.v] = e.u;
    }
}
for (int i = 1; i <= n; ++i) {
    if (i != root && in[i] == INF) return -1;   // 存在不可达点
}
in[root] = 0;
int cnt = 0;
fill(id.begin(), id.begin() + n + 1, 0);
fill(vis.begin(), vis.begin() + n + 1, 0);
for (int i = 1; i <= n; ++i) {
    ans += in[i];
    int v = i;
    while (vis[v] != i && id[v] == 0 && v != root) {
        vis[v] = i;
        v = pre[v];
    }
    if (v != root && id[v] == 0) {              // 回到本轮走过的点，发现新环
        ++cnt;
        for (int u = pre[v]; u != v; u = pre[u]) id[u] = cnt;
        id[v] = cnt;
    }
}''', "选最小入边与 O(n) 判环打标")],
      [P("用 <code>vis[v] = i</code> 记录本次回溯起点编号，当顺着 <code>pre</code> 走再次撞到 <code>vis[v] == i</code> 且尚未归入任何环（<code>id[v] == 0</code>）且不是根时，当前停下的点 <code>v</code> 必定在环上，绕环一圈打上新环号 <code>cnt</code>。")]),
     ("② 缩点重编号、改权与完整程序（P4716）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Edge {
    int u, v;
    long long w;
};

const long long INF = (1LL << 60);

long long dmst(int root, int n, vector<Edge> edges) {
    long long ans = 0;
    vector<long long> in(n + 1);
    vector<int> pre(n + 1), id(n + 1), vis(n + 1);
    while (true) {
        fill(in.begin(), in.begin() + n + 1, INF);
        fill(pre.begin(), pre.begin() + n + 1, 0);
        for (const auto &e : edges) {
            if (e.u != e.v && e.w < in[e.v]) {
                in[e.v] = e.w;
                pre[e.v] = e.u;
            }
        }
        for (int i = 1; i <= n; ++i) {
            if (i != root && in[i] == INF) return -1;
        }
        in[root] = 0;
        int cnt = 0;
        fill(id.begin(), id.begin() + n + 1, 0);
        fill(vis.begin(), vis.begin() + n + 1, 0);
        for (int i = 1; i <= n; ++i) {
            ans += in[i];
            int v = i;
            while (vis[v] != i && id[v] == 0 && v != root) {
                vis[v] = i;
                v = pre[v];
            }
            if (v != root && id[v] == 0) {
                ++cnt;
                for (int u = pre[v]; u != v; u = pre[u]) id[u] = cnt;
                id[v] = cnt;
            }
        }
        if (cnt == 0) break;
        for (int i = 1; i <= n; ++i) {
            if (id[i] == 0) id[i] = ++cnt;
        }
        for (auto &e : edges) {
            int oldV = e.v;
            e.u = id[e.u];
            e.v = id[e.v];
            if (e.u != e.v) e.w -= in[oldV];
        }
        n = cnt;
        root = id[root];
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m, r;
    if (!(cin >> n >> m >> r)) return 0;
    vector<Edge> edges(m);
    for (int i = 0; i < m; ++i) {
        cin >> edges[i].u >> edges[i].v >> edges[i].w;
    }
    cout << dmst(r, n, edges) << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 O(nm)，空间复杂度 O(n + m)。注意 <code>int oldV = e.v;</code> 先保存原终点再重映射下标，最后同步更新 <code>n = cnt</code> 和 <code>root = id[root]</code>。")])],
    [P("竞赛用法：点数 n &le; 500、边数 m &le; 10<sup>4</sup> 的有向生成树 / 有向依赖折扣购买（如小店购物）直接上朱刘算法；若 n, m 达 10<sup>5</sup> 级别需用左偏树 + 并查集优化到 O(m log n)。")],
    cover="覆盖：洛谷 P4716 / 朱刘算法模板",
    tags=["模型：有向最小树形图", "O(nm)", "坑：先取 oldV 再改权重映射"],
))

# ================================================================ 主题 2：仙人掌与广义圆方树
SEC.append(INTRO(
    "仙人掌与广义圆方树：把无向图点双统一还原成树",
    what=[P(
        "<b>仙人掌（Cactus）</b>是指任意一条边至多出现在一个简单环中的无向连通图（等价于每个点双连通分量要么是一条桥边，要么是一个简单环）。"
        "<b>广义圆方树（Block-Cut Tree）</b>把这一思想推广到任意无向图：保留原图全部 n 个顶点作为<b>圆点</b>（编号 1..n），"
        "为每个<b>点双连通分量（v-DCC）</b>新建一个<b>方点</b>（编号 n+1..tot），并在每个方点与该点双包含的所有圆点之间连边（原图边全部删除）。"
    )],
    can=[L([
        "<b>一般无向图转树（广义圆方树）</b>：O(n + m) 用 Tarjan 建出节点数不超过 2n 的圆方树，把「简单路径经过点集」「必经割点」「点权路径查询」彻底转化为树上 DP、LCA 或树链剖分；",
        "<b>仙人掌最短路与直径</b>：仙人掌中每个环对应一个方点，记录环总长与环上前缀和，配合倍增 LCA 可 O((n + q) log n) 回答静态仙人掌任意两点最短路，配合单调队列可 O(n) 求仙人掌直径。"
    ])],
    frame=[
        C(r'''// 广义圆方树建树核心（基于第 70 节 Tarjan 点双栈）
void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    for (int v : g[u]) {
        if (!dfn[v]) {
            tarjan(v);
            low[u] = min(low[u], low[v]);
            if (low[v] >= dfn[u]) {          // 发现一个点双连通分量
                int sq = ++tot;              // 新建方点（编号 > n）
                int x;
                do {
                    x = stk[top--];
                    tr[sq].push_back(x); tr[x].push_back(sq);
                } while (x != v);            // 弹到 v 为止，割点 u 留在栈中！
                tr[sq].push_back(u); tr[u].push_back(sq);
            }
        } else {
            low[u] = min(low[u], dfn[v]);
        }
    }
}''', "广义圆方树 Tarjan 建树骨架"),
        DIAG("mtree", cap="无向图点双 {1,2,3} 与 {3,4,5} 对应的广义圆方树（割点 3 连接两个方点）",
             root={
                 "t": "圆3(割点)",
                 "kids": [
                     {"t": "方A{1,2,3}", "e": "点双1", "kids": [
                         {"t": "圆1"},
                         {"t": "圆2"},
                     ]},
                     {"t": "方B{3,4,5}", "e": "点双2", "kids": [
                         {"t": "圆4"},
                         {"t": "圆5"},
                     ]},
                 ],
             },
             note="原图中仅保留圆点与方点之间的边；圆点与方点严格交替，总点数至多 2n - 1"),
        DIAG("compare", cap="直接仙人掌环上讨论 vs 广义圆方树统一建树",
             left=("直接在原图 DFS 上分情况讨论", [
                 "需区分树边、返祖边与环顶多环挂接",
                 "只适用于仙人掌，一般无向图（点双内含复杂交错环）失效",
                 "多组询问最短路时不易直接上树剖 / 倍增",
             ]),
             right=("建立广义圆方树转成真树", [
                 "一套 Tarjan 模板同时覆盖仙人掌与任意一般无向图",
                 "割点、必经点与简单路径并集直接映射为圆方树路径",
                 "天然衔接倍增 LCA、树形 DP、树链剖分与虚树",
             ])),
    ],
    cover="覆盖：仙人掌 / 广义圆方树建树与对比",
    think=[
        ("广义圆方树的数组空间为什么要开到 2N，而不是 N？在 Tarjan 弹栈建方点时，为什么只弹到 v 为止而不能把 u 也弹出来？",
         "结论：无向图至多有 n - 1 个点双连通分量，故圆点加方点总数至多 2n - 1，所有树上数组（邻接表、dfn、dep、倍增表等）都必须按 2N 开空间。理由：每次新建方点至少把栈中一个非割点 v 与 u 绑定，最坏情况整张图本身是一棵树（每条边都是一个 2 点点双），产生 n - 1 个方点，总点数恰为 2n - 1。弹栈时只弹到 v 而不弹 u，是因为 u 可能是割点，还会继续归属于它的其他兄弟分支以及向上连通的父点双，若把 u 提前弹栈会破坏后续点双的成员列表。常见错路：圆方树邻接表或倍增数组只开 N 导致 RE。"),
    ],
))

SEC.append(DERIVE(
    "广义圆方树的两条核心性质：树结构保证与简单路径并集定理",
    [P("问题：把原图所有边删掉、改连每个方点到对应点双内所有圆点后，为什么新图一定无环？又为什么能精准刻画原图任意两点间所有简单路径可能经过的点？")],
    [("① 无环性与圆方交替",
      [P("任意两个不同点双连通分量最多共享 1 个公共顶点（否则它们的并集仍是点双，与点双极大性矛盾）。因此方点与圆点构成的二分图不可能存在长度 &ge; 4 的环（一旦存在环，说明环上所有点双合在一起双连通，矛盾）。从而每个原图连通块对应的圆方树必是一棵树，且所有边都连接一圆一方，路径上圆点与方点严格交替。")],
      [P("验证：原图若是一条边 <code>1-2</code>，它是一个 2 点点双，建出方点 <code>A</code> 连 <code>1-A-2</code>，仍是树；割点 <code>3</code> 属于两个点双 <code>A, B</code>，在圆方树中度数恰好为 2。")]),
     ("② 简单路径并集定理（Menger 定理推论）",
      [P("设 <code>u, v</code> 为原图同一连通块内两圆点。任意从 <code>u</code> 到 <code>v</code> 的简单路径必须按顺序穿过圆方树上 <code>u</code> 到 <code>v</code> 路径上的所有圆点（即所有必经割点）与方点；反过来，对于圆方树路径上经过的任意一个方点 <code>sq</code>，由点双连通性（Menger 定理：点双内任意三点存在经过第三点的简单路径），一定存在一条不重复经过节点的简单路径从入口圆点经 <code>sq</code> 内任意指定圆点到达出口圆点。")],
      [P("验证：在「圆3 居中、方A{1,2,3}、方B{3,4,5}」的图里，从 1 到 4 的简单路径在圆方树上经过 <code>圆1 - 方A - 圆3 - 方B - 圆4</code>，涉及点双并集为 <code>{1,2,3,4,5}</code>——确实原图中 1 到 4 可绕行 2（<code>1-2-3-4</code>）也可绕行 5（<code>1-3-5-4</code>），并集严丝合缝。")])],
    [P("结论：广义圆方树中任意两圆点路径上所有方点对应点双的并集，严格等于原图中这两点之间所有简单路径可能经过的顶点集合。")],
    cover="覆盖：圆方树无环性 / 简单路径并集定理",
    think=[
        ("在「铁人两项（P4630）」中，把每个方点权值设为所属点双大小 |BCC|，把每个圆点权值设为 -1，为什么两圆点 s, f 在圆方树上的路径点权和恰好等于合法中转点 c（c != s, f）的个数？",
         "结论：方点之和把相邻点双交界处的割点各多算了 1 次，且把起点 s 和终点 f 各算了 1 次，恰好被路径上所有圆点的 -1 全部精准抵消。理由：圆方树路径形如 s - sq_1 - c_1 - sq_2 - ... - sq_k - f，共有 k 个方点和 k + 1 个圆点（包括 s、f 以及 k - 1 个中间割点）。k 个方点权值之和把 k - 1 个中间割点各重复计算了 2 次（需各减 1），同时把不可作为中转点的 s 和 f 各算了 1 次（需各减 1），总共恰好需要减去 (k - 1) + 2 = k + 1——这正好等于路径上全部 k + 1 个圆点各自赋权 -1 的总和！常见错路：只给割点赋 -1 而漏给 s、f 赋 -1，导致多算了起点和终点。"),
    ],
))

SEC.append(WALK(
    "用法 · 仙人掌最短路：仙人掌圆方树 + 倍增 LCA",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5236" target="_blank" rel="noopener">洛谷 P5236 【模板】静态仙人掌</a> <span class="badge diff">省选</span> —— 给定 n &le; 10<sup>4</sup> 点、m &le; 2&times;10<sup>4</sup> 边的带权无向仙人掌图（每条边至多属于一个简单环），回答 q &le; 10<sup>4</sup> 次询问：求两点 u, v 之间的最短路径长度。')],
    [("① 找环建仙人掌圆方树（记录环长与环上前缀和）",
      [C(r'''void buildRing(int topNode, int botNode, long long backW) {
    int sq = ++tot;                         // 为当前简单环新建方点
    long long sum = backW;
    for (int x = botNode; x != topNode; x = fa[x]) {
        pref[x] = sum;                      // 记录 x 沿返祖边方向到 topNode 的弧长
        sum += fw[x];
        inRing[x] = 1;                      // 标记树边 (fa[x], x) 属于环，不再直连
    }
    ringLen[sq] = sum;
    addTree(topNode, sq, 0);                // 环顶连方点权 0
    for (int x = botNode; x != topNode; x = fa[x]) {
        long long d = min(pref[x], sum - pref[x]);
        addTree(sq, x, d);                  // 方点连环上各圆点，权为到环顶较短弧
    }
}''', "仙人掌单环建方点与边权赋设")],
      [P("仙人掌中每条非环桥边 <code>!inRing[x]</code> 直接按原边权 <code>fw[x]</code> 连接圆点 <code>fa[x]</code> 与 <code>x</code>；环上边通过方点 <code>sq</code> 挂接，令圆方树上根到任意圆点的距离 <code>dis[x]</code> 严格等于原图从 1 到 x 的最短路。")]),
     ("② 倍增 LCA 分圆/方两类回答最短路与完整程序（P5236）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 20005;
const int LOG = 15;

struct Edge { int to; long long w; };
vector<Edge> g[N], tr[N];
int n, m, q, tot, timer;
int dfn[N], fa[N], inRing[N];
long long fw[N], pref[N], ringLen[N];
int dep[N], up[LOG][N];
long long dis[N];

void addTree(int u, int v, long long w) {
    tr[u].push_back({v, w});
    tr[v].push_back({u, w});
}

void buildRing(int topNode, int botNode, long long backW) {
    int sq = ++tot;
    long long sum = backW;
    for (int x = botNode; x != topNode; x = fa[x]) {
        pref[x] = sum;
        sum += fw[x];
        inRing[x] = 1;
    }
    ringLen[sq] = sum;
    addTree(topNode, sq, 0);
    for (int x = botNode; x != topNode; x = fa[x]) {
        addTree(sq, x, min(pref[x], sum - pref[x]));
    }
}

void dfsGraph(int u) {
    dfn[u] = ++timer;
    for (const auto &e : g[u]) {
        int v = e.to;
        if (!dfn[v]) {
            fa[v] = u;
            fw[v] = e.w;
            dfsGraph(v);
        } else if (fa[v] != u && dfn[v] > dfn[u]) {
            buildRing(u, v, e.w);
        }
    }
}

void dfsTree(int u, int p) {
    up[0][u] = p;
    for (int k = 1; k < LOG; ++k) up[k][u] = up[k - 1][up[k - 1][u]];
    for (const auto &e : tr[u]) {
        int v = e.to;
        if (v == p) continue;
        dep[v] = dep[u] + 1;
        dis[v] = dis[u] + e.w;
        dfsTree(v, u);
    }
}

long long query(int u, int v) {
    int ou = u, ov = v;
    if (dep[u] < dep[v]) swap(u, v), swap(ou, ov);
    for (int k = LOG - 1; k >= 0; --k) {
        if (dep[up[k][u]] >= dep[v]) u = up[k][u];
    }
    if (u == v) return dis[ou] - dis[ov];
    for (int k = LOG - 1; k >= 0; --k) {
        if (up[k][u] != up[k][v]) {
            u = up[k][u];
            v = up[k][v];
        }
    }
    int lca = up[0][u];
    if (lca <= n) return dis[ou] + dis[ov] - 2 * dis[lca];
    long long d = llabs(pref[u] - pref[v]);
    long long ringDist = min(d, ringLen[lca] - d);
    return (dis[ou] - dis[u]) + (dis[ov] - dis[v]) + ringDist;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m >> q)) return 0;
    tot = n;
    for (int i = 0; i < m; ++i) {
        int u, v; long long w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }
    dfsGraph(1);
    for (int i = 2; i <= n; ++i) {
        if (!inRing[i]) addTree(fa[i], i, fw[i]);
    }
    dep[1] = 1;
    dfsTree(1, 0);
    while (q--) {
        int u, v;
        cin >> u >> v;
        cout << query(u, v) << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("预处理 O(n log n)，单次询问 O(log n)。当 LCA 为方点 <code>lca &gt; n</code> 时，停在方点正下方的两个圆点 <code>u, v</code> 恰好是进入该环的两个切入点，在环上取较短弧即可。")])],
    [P("竞赛用法：遇到「静态仙人掌最短路」直接套用本模板（若需要支持修改边权，则在圆方树上再套重链剖分 + 树状数组维护环上前缀和）；遇到「一般无向图必经点 / 简单路径点集统计」则改用标准 Tarjan 广义圆方树。")],
    cover="覆盖：仙人掌最短路 / 洛谷 P5236",
    tags=["模型：仙人掌圆方树 + 倍增LCA", "O((n+q) log n)", "坑：数组开 2N 与方点 LCA 特判"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（朱刘算法未过滤自环或改权下标写错）：</b>缩点后环内边变成自环 <code>e.u == e.v</code>，下一轮找最小入边时必须跳过自环；改写边权时必须先保存 <code>oldV = e.v</code> 再更新 <code>e.v = id[e.v]</code>，避免用新编号去索引旧 <code>in[]</code>。",
    "<b>错 2（朱刘算法忘把 in[root] 清零）：</b>累加 <code>ans += in[i]</code> 前若漏写 <code>in[root] = 0</code>，会把 <code>INF</code> 加进答案导致溢出。",
    "<b>错 3（圆方树数组只开 N）：</b>圆点最多 n 个、方点最多 n - 1 个，圆方树的邻接表、<code>dep</code>、<code>dis</code>、倍增数组全部必须开到 <code>2N</code>。",
    "<b>错 4（Tarjan 建圆方树把割点 u 弹出栈，或图不连通只 dfs(1)）：</b>弹栈只能 <code>while (x != v)</code>，绝不可把 <code>u</code> 弹出；一般无向图（如 P4630）可能不连通，必须对每个 <code>!dfn[i]</code> 分别建圆方树并按各自连通块大小做 DP。",
]))

SEC.append(REPRO(
    "关闭页面，分别独立默写：朱刘算法（并用 5 点手算有向环图验证缩环改权前后总权一致）与 Tarjan 广义圆方树建树。",
    "用随机小图暴力枚举检验朱刘算法与仙人掌最短路（和 Floyd 全源最短路对拍 500 组），确认环顶、多环共点与桥边混合场景全过。",
))

M = MATH("数学补给：复杂度上界与圆方树点数证明", [
    P("<b>1. 朱刘算法复杂度 O(nm)</b>：设当前图有 k 个节点。若本轮发现 c &ge; 1 个互不相交的有向环，环长总和至少为 2c，缩环后点数变为 k - (&sum; L<sub>i</sub> - c) &le; k - c &le; k - 1。因此至多经过 n - 1 轮必然收敛（或中途判无解退出），每轮扫描所有 m 条边与 n 个点耗时 O(n + m)，总时间复杂度 O(nm)。"),
    P("<b>2. 广义圆方树点数 &le; 2n - 1</b>：考虑每次 Tarjan 发现一个大小为 s &ge; 2 的点双连通分量时，新建 1 个方点并从栈中弹出 s - 1 个节点（除最浅割点外）。全图每个节点至多被弹出栈一次（除连通块根节点外），因此最多产生 n - 1 个方点，圆方树总点数严格不超过 2n - 1，边数不超过 2n - 2。"),
])

CHECK = [
    "能手算一步朱刘算法「找最小入边 → 缩环 → 边权减 in[v]」，并写出不定根最小树形图的虚根转化法。",
    "能独立写出 Tarjan 建广义圆方树与仙人掌圆方树，并准确说明为何圆方树数组要开 2N。",
    "能应用「圆方树简单路径并集定理」解释点权赋值（圆 -1、方 |BCC|）的组合意义。",
]

CH1 = CH(
    "[APIO2018] 铁人两项", "P4630", "省选", "https://www.luogu.com.cn/problem/P4630",
    [P("给定一张 n &le; 10<sup>5</sup> 个点、m &le; 2&times;10<sup>5</sup> 条边的无向简单图（图不一定连通），求有序三元组 (s, c, f) 的个数，满足 s, c, f 两两不同，且存在一条从 s 出发经过 c 到达 f 的简单路径。")],
    sample="输入：\n4 3\n1 2\n2 3\n3 4\n\n输出：\n8",
    hint=["固定起点 s 与终点 f 后，由广义圆方树的简单路径并集定理，所有合法中转点 c 的集合恰好是圆方树上 s 到 f 路径经过的所有方点所属点双的并集去掉 {s, f}。",
          "给每个圆点赋权 -1、每个方点赋权对应点双大小 |BCC|，则 s 到 f 路径点权和恰好等于合法 c 的数量；把统计路径拆成统计每个圆方树节点被多少对圆点路径经过！"],
    idea=["对原图每个连通块分别跑 Tarjan 建广义圆方树，同时记录该连通块的圆点总数 curN。圆点点权 w[u] = -1，新建方点 sq 时点权 w[sq] = 点双内圆点数。",
          "对于任意一对同连通块的圆点 (s, f)（s != f），它们在圆方树上路径的点权和恰好等于合法中转点 c 的个数（k 个方点把 k - 1 个中间割点多算 1 次，且多算了 s、f，恰好被 k + 1 个圆点的 -1 抵消）。",
          "把所有无序/有序圆点对的路径点权和反过来按节点统计贡献：对圆方树做一遍树形 DP，设 sz[u] 为 u 子树内圆点个数，节点 u 被路径经过的有序圆点对数 = 2 * (sum_{v in son(u)} sz[v] * (curN - sz[v]) + (curN - sz[u]) * sz[u] ... 更直观地：把去掉 u 后各分支的圆点数两两配对，以及若 u 本身是圆点则 u 与其他 curN - 1 个圆点配对的端点数)。总复杂度 O(n + m)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 200005;
vector<int> g[N], tr[N];
int n, m, tot, timer, top, curN;
int dfn[N], low[N], stk[N], w[N], sz[N];
long long ans = 0;

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    ++curN;
    for (int v : g[u]) {
        if (!dfn[v]) {
            tarjan(v);
            low[u] = min(low[u], low[v]);
            if (low[v] >= dfn[u]) {
                int sq = ++tot;
                w[sq] = 1; // 先计入割点 u
                int x;
                do {
                    x = stk[top--];
                    tr[sq].push_back(x);
                    tr[x].push_back(sq);
                    ++w[sq];
                } while (x != v);
                tr[sq].push_back(u);
                tr[u].push_back(sq);
            }
        } else {
            low[u] = min(low[u], dfn[v]);
        }
    }
}

void dfs(int u, int p) {
    sz[u] = (u <= n ? 1 : 0);
    long long pairs = 0;
    for (int v : tr[u]) {
        if (v == p) continue;
        dfs(v, u);
        pairs += 2LL * sz[u] * sz[v];
        sz[u] += sz[v];
    }
    pairs += 2LL * sz[u] * (curN - sz[u]);
    ans += pairs * w[u];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    tot = n;
    for (int i = 1; i <= n; ++i) w[i] = -1;
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    for (int i = 1; i <= n; ++i) {
        if (!dfn[i]) {
            curN = 0;
            top = 0;
            tarjan(i);
            dfs(i, 0);
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("pairs += 2LL * sz[u] * sz[v]", "累加 u 已合并子树与新子树 v 之间的有序圆点对（含 u 自身作为圆点端点的路径）"),
             ("pairs += 2LL * sz[u] * (curN - sz[u])", "累加 u 整棵子树与连通块外剩余圆点之间的有序对"),
             ("if (!dfn[i]) { curN = 0; top = 0; tarjan(i); dfs(i, 0); }", "原图可能不连通，必须按连通块独立统计 curN 并清空栈")],
    pitfalls=["答案可达 O(n^3) = 10^15 级别，ans 与 pairs 必须使用 long long。",
              "图不一定连通，若用全局 n 替代当前连通块圆点数 curN 会把不同连通块错误配对导致 WA。"],
)

CH2 = CH(
    "[SHOI2008] 仙人掌图 II", "P4244", "省选", "https://www.luogu.com.cn/problem/P4244",
    [P("给定一棵无权仙人掌图（n &le; 5&times;10<sup>4</sup>，以 m &le; 10<sup>4</sup> 条路径形式输入，每行先给点数 k 再给 k 个顶点依次相连），求该仙人掌图的直径——即所有点对最短路径长度的最大值。")],
    sample="输入：\n15 3\n9 1 2 3 4 5 6 7 8 3\n7 2 9 10 11 12 13 10\n5 2 14 9 15 10\n\n输出：\n8",
    hint=["设 f[u] 为从 u 出发向下进入 u 子树的最长最短路；对桥边直接按普通树直径转移 ans = max(ans, f[u] + f[v] + 1)。",
          "遇到简单环（长 L）时把环上点展成两倍长数组 b[0..2L-1]，环上任意两点最短距离不超过 floor(L / 2)，用单调队列在长度为 floor(L / 2) 的滑动窗口内维护 b[j] - j 的最大值！"],
    idea=["用 Tarjan DFS 遍历仙人掌：若树边 (u, v) 满足 low[v] > dfn[u]，说明它是桥边，直接更新 ans = max(ans, f[u] + f[v] + 1) 与 f[u] = max(f[u], f[v] + 1)。",
          "当遇到返祖边对应的环顶 u 与环底 v（dfn[v] > dfn[u] 且 fa[v] != u）时，提取环上节点序列 a[0..L-1]（a[0] = u），复制一倍为长 2L 的数组 b[i] = f[a[i % L]]。",
          "在单调队列中维护满足 i - j <= L / 2 且使 b[j] - j 最大的下标 j，用 b[i] + i + (b[j] - j) 更新全局直径 ans；最后用环上各点到 u 的较短弧更新 f[u] = max(f[u], f[a[k]] + min(k, L - k))。总复杂度 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 50005;
vector<int> g[N];
int dfn[N], low[N], fa[N], f[N], timer = 0, ans = 0;

void solveRing(int u, int v) {
    vector<int> a;
    a.push_back(u);
    for (int x = v; x != u; x = fa[x]) a.push_back(x);
    int L = (int)a.size();
    vector<int> b(2 * L);
    for (int i = 0; i < 2 * L; ++i) b[i] = f[a[i % L]];

    deque<int> dq;
    int lim = L / 2;
    for (int i = 0; i < 2 * L; ++i) {
        while (!dq.empty() && i - dq.front() > lim) dq.pop_front();
        if (!dq.empty()) {
            ans = max(ans, b[i] + i + b[dq.front()] - dq.front());
        }
        while (!dq.empty() && b[dq.back()] - dq.back() <= b[i] - i) dq.pop_back();
        dq.push_back(i);
    }
    for (int k = 1; k < L; ++k) {
        f[u] = max(f[u], f[a[k]] + min(k, L - k));
    }
}

void dfs(int u) {
    dfn[u] = low[u] = ++timer;
    for (int v : g[u]) {
        if (!dfn[v]) {
            fa[v] = u;
            dfs(v);
            low[u] = min(low[u], low[v]);
            if (low[v] > dfn[u]) {
                ans = max(ans, f[u] + f[v] + 1);
                f[u] = max(f[u], f[v] + 1);
            }
        } else if (v != fa[u]) {
            low[u] = min(low[u], dfn[v]);
        }
    }
    for (int v : g[u]) {
        if (fa[v] != u && dfn[v] > dfn[u]) {
            solveRing(u, v);
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    for (int i = 0; i < m; ++i) {
        int k, prev, cur;
        cin >> k >> prev;
        for (int j = 1; j < k; ++j) {
            cin >> cur;
            g[prev].push_back(cur);
            g[cur].push_back(prev);
            prev = cur;
        }
    }
    dfs(1);
    cout << ans << '\n';
    return 0;
}''',
    explain=[("if (low[v] > dfn[u])", "只对真正的桥边做普通树形直径转移，环上边交给 solveRing 统一处理"),
             ("while (!dq.empty() && i - dq.front() > lim)", "最短距离不会超过环长一半 floor(L / 2)，滑窗宽度严格受限于 lim"),
             ("b[i] + i + b[dq.front()] - dq.front()", "拆开 b[i] + b[j] + (i - j) 把 i 与 j 分离，实现 O(L) 单调队列优化")],
    pitfalls=["处理环必须放在第一个邻接表遍历循环完成（所有子节点 dfn/f 算完）之后，否则部分环上点尚未完成 DP。",
              "更新 f[u] 必须在单调队列扫完环之后执行，否则会把同一个环上的路径自己和自己拼成非法重复路径。"],
)

LESSONS = [LESSON(
    82, "最小树形图（朱刘算法）与仙人掌 / 圆方树",
    "掌握有向图最小树形图的朱刘缩环改权算法，以及将仙人掌与一般无向图转化为广义圆方树的统一树论范式。",
    85, ["朱刘算法", "仙人掌", "圆方树"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki - 最小树形图 / 圆方树 / 仙人掌", "APIO2018 讲题与圆方树综述"],
)]
