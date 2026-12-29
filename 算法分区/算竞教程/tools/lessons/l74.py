# -*- coding: utf-8 -*-
"""第 74 节 · 树论基础：树的遍历、DFS 序、直径、重心与树上差分"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("树是无环连通无向图（n 个点、n − 1 条边），任意两点间存在唯一简单路径，因此许多在一般图上困难的问题在树上都拥有线性或对数级解法。本节搭建后续树剖、虚树与点分治的共同地基：依次讲清<b>树的遍历与 DFS 序</b>（把子树拍平成连续区间）、<b>树的直径与重心</b>（两个最核心的全局结构指标），以及<b>树上点差分与边差分</b>（离线批量修改树路径）。"))
SEC.append(Q("DFS 序把「子树」变成连续区间，直径与重心刻画树的「最远伸展」与「最平衡中心」，树上差分把批量路径加权压成 O(1) 端点打标 + O(n) 回溯求和。"))

# ================================================================ 主题 1：树的遍历与 DFS 序
SEC.append(INTRO(
    "树的遍历、子树大小与 DFS 序",
    what=[P("对有根树做一次深度优先遍历，按首次访问节点的顺序依次赋予时间戳 <code>dfn[u]</code>（1..n），称该序列为<b>DFS 序</b>；同时统计以 u 为根的子树节点总数 <code>sz[u]</code>，并记离开 u 时的最大时间戳 <code>out[u] = dfn[u] + sz[u] − 1</code>。对于二叉树，还常按「根与左右子树的访问顺序」分为先序（根左右）、中序（左根右）与后序（左右根）遍历。")],
    can=[L([
        "<b>子树映射连续区间</b>：任意节点 u 的整棵子树在 DFS 序上严格对应闭区间 <code>[dfn[u], dfn[u] + sz[u] − 1]</code>，可直接对接前缀和、树状数组或线段树；",
        "<b>O(1) 判定祖先关系</b>：u 是 v 的祖先（含 u == v）当且仅当 <code>dfn[u] ≤ dfn[v] &amp;&amp; dfn[v] ≤ out[u]</code>；",
        "<b>二叉树遍历还原</b>：已知「中序 + 先序」或「中序 + 后序」可在 O(n)（或短串 O(n<sup>2</sup>)）内唯一重建原二叉树。"
    ])],
    frame=[C(r'''// 通用有根树 DFS 序与子树大小预处理
int timer = 0;
void dfs(int u, int p) {
    dfn[u] = ++timer;
    sz[u] = 1;
    for (int v : g[u]) {
        if (v == p) continue;
        dfs(v, u);
        sz[u] += sz[v];
    }
    out[u] = timer; // 恒等于 dfn[u] + sz[u] - 1
}''', "DFS 序最小骨架"),
           T(["关键数组", "含义与性质"], [
               ["dfn[u]", "节点 u 首次进入 DFS 的时间戳（1..n）"],
               ["sz[u]", "以 u 为根的子树节点数，叶子 sz[u] = 1"],
               ["out[u]", "离开子树 u 时的时间戳，子树区间即 [dfn[u], out[u]]"],
               ["rnk[t]", "时间戳 t 对应的原节点编号，满足 rnk[dfn[u]] == u"],
           ]),
           DIAG("mtree", cap="有根树 DFS 序：点 2 的子树对应连续区间 [2, 4]，点 3 的子树对应 [5, 6]",
                root={"t": "1 (dfn=1, sz=6)", "kids": [
                    {"t": "2 (dfn=2, sz=3)", "kids": [
                        {"t": "4 (dfn=3, sz=1)"},
                        {"t": "5 (dfn=4, sz=1)"},
                    ]},
                    {"t": "3 (dfn=5, sz=2)", "kids": [
                        {"t": "6 (dfn=6, sz=1)"},
                    ]},
                ]},
                note="判断 2 是否为 5 的祖先：dfn[2]=2 <= dfn[5]=4 <= out[2]=4，立即判定为真。")],
    cover="覆盖：树的遍历 / DFS 序 / 子树连续区间",
    think=[
        ("只给出一棵二叉树的「先序遍历」和「后序遍历」，能否唯一确定这棵二叉树？为什么？",
         "结论：不能唯一确定。理由：先序与后序只能确定整棵树的根节点，但当某个节点只有一个儿子时，无法区分这个儿子是左儿子还是右儿子——例如根 A 只有一个左儿子 B 和根 A 只有一个右儿子 B，两棵树的先序都是 AB、后序都是 BA。常见错路：把「中序 + 先序」与「中序 + 后序」的唯一性直接推广到「先序 + 后序」，只有题目保证所有非叶节点都有两个儿子（满二叉树）时先序加后序才能唯一还原。"),
    ],
))

SEC.append(WALK(
    "用法 · 树遍历还原落地：由中序与后序遍历输出先序遍历",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1030" target="_blank" rel="noopener">洛谷 P1030 [NOIP2001 普及组] 求先序排列</a> <span class="badge diff">普及-</span> —— 给定一棵二叉树的中序遍历与后序遍历字符串（节点用互异大写字母表示，点数 ≤ 8），求该二叉树的先序遍历。')],
    [("① 后序末位定根、中序切分左右子树",
      [C(r'''void solve(const string& in, const string& post) {
    if (in.empty()) return;
    char root = post.back();
    cout << root; // 先序：先输出根
    size_t k = in.find(root); // 左子树长度恰为 k
    solve(in.substr(0, k), post.substr(0, k));
    solve(in.substr(k + 1), post.substr(k, in.size() - k - 1));
}''', "递归还原先序遍历")],
      [P("后序遍历最后一个字符必为当前子树根 <code>root</code>；在中序串中找到 <code>root</code> 下标 <code>k</code>，即可精确知道左子树占前 <code>k</code> 个字符，右子树占后序中紧随其后的 <code>len - k - 1</code> 个字符。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

void solve(const string& in, const string& post) {
    if (in.empty()) return;
    char root = post.back();
    cout << root;
    size_t k = in.find(root);
    solve(in.substr(0, k), post.substr(0, k));
    solve(in.substr(k + 1), post.substr(k, in.size() - k - 1));
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string in, post;
    cin >> in >> post;
    solve(in, post);
    cout << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("对于更大规模的二叉树（n ≤ 10<sup>5</sup>），只需用下标区间 <code>[il, ir]</code>、<code>[pl, pr]</code> 与哈希表/数组 <code>pos[x]</code> 替代 <code>substr</code> 和 <code>find</code>，复杂度即降为严格 O(n)。")])],
    [P("竞赛用法：树遍历还原类问题抓住唯一关键——先/后序确定根，中序划分左右子树规模，两边区间长度严格相等。")],
    cover="覆盖：二叉树遍历还原 / 洛谷 P1030",
    tags=["模型：树遍历递归还原", "O(n) 区间版", "坑：左右子树长度切分"],
))

# ================================================================ 主题 2：树的直径与树的重心
SEC.append(INTRO(
    "树的直径与树的重心：树的两个全局核心指标",
    what=[P("<b>树的直径</b>是树上任意两点之间最长的简单路径（可能不止一条，但长度唯一）。<b>树的重心</b>是满足「删去该点后，剩余所有连通块中点数最大值最小」的节点；在无权或带权树中，树的重心同时具备极强的平衡性质与距离和最优性质。")],
    can=[L([
        "<b>两遍 DFS/BFS 求直径</b>：任选点出发找最远点 u，再从 u 出发找最远点 v，u→v 即一条直径。时间 <b>O(n)</b>，顺便得到两个端点与完整路径，但<b>要求所有边权非负</b>；",
        "<b>树形 DP 求直径</b>：维护每个点 u 向子树延伸的最长链 <code>d1[u]</code>，合并儿子 v 时用 <code>d1[u] + d1[v] + w</code> 更新全局直径，再更新 <code>d1[u]</code>。时间 <b>O(n)</b>，<b>支持负边权</b>；",
        "<b>一遍 DFS 求重心</b>：计算 <code>sz[u]</code> 与删 u 后最大连通块 <code>mx[u] = max(max<sub>v</sub> sz[v], n − sz[u])</code>，取 <code>mx[u]</code> 最小的点（等价于 <code>mx[u] ≤ n / 2</code>），时间 <b>O(n)</b>。"
    ])],
    frame=[C(r'''// 1) 树形 DP 求直径（支持负边权）
void dfs_diam(int u, int p) {
    for (auto [v, w] : g[u]) {
        if (v == p) continue;
        dfs_diam(v, u);
        diam = max(diam, d1[u] + d1[v] + w);
        d1[u] = max(d1[u], d1[v] + w);
    }
}
// 2) 一遍 DFS 求树的重心
void dfs_cent(int u, int p) {
    sz[u] = 1;
    int max_part = 0;
    for (int v : adj[u]) {
        if (v == p) continue;
        dfs_cent(v, u);
        sz[u] += sz[v];
        max_part = max(max_part, sz[v]);
    }
    max_part = max(max_part, n - sz[u]);
    if (max_part < best_part || (max_part == best_part && u < centroid)) {
        best_part = max_part; centroid = u;
    }
}''', "树形 DP 直径与一遍 DFS 重心骨架"),
           T(["核心概念", "推荐求法", "高频竞赛性质"], [
               ["树的直径", "非负权两遍 DFS / 负权树形 DP", "任意点出发的最远点必为某条直径端点；正权树所有直径必交于同一点或同一段中点"],
               ["树的重心", "一遍 DFS 算 max(sz[v], n - sz[u])", "重心至多 2 个且相邻；删重心后每块 ≤ ⌊n/2⌋；所有点到重心的距离之和最小"],
           ])],
    cover="覆盖：树的直径 / 树的重心 / 双求法框架",
    think=[
        ("为什么「两遍 DFS 求树的直径」在存在负边权时会直接失效，而树形 DP 却能正确处理负边权？",
         "结论：存在负边权时，「从任意点出发的最远点必是某条直径端点」这一引理不再成立。理由：构造 4 点树，1-2 权 10、1-3 权 -5、3-4 权 100，真直径是 3-4（长度 100），但从点 1 出发到 2 距离 10、到 4 距离 95 还能碰巧找对，若把 1-3 改成 -1000，从 1 出发最远点是 2（距离 10），再从 2 出发最远仍是 1（距离 10），彻底漏掉 3-4。而树形 DP 枚举了每条路径的最高点（LCA），且 d1[u] 初值为 0（允许空链），因此任何正负边权都能完整覆盖。常见错路：带负边权时仍惯性写两遍 DFS，或写树形 DP 时把 ans 初值设为 0 导致全负权树输出错误。"),
    ],
))

SEC.append(DERIVE(
    "直径两遍 DFS 与重心平衡性质的严格推导",
    [P("问题：凭什么从随便一个点 x 跑一遍最远点 u，u 就一定是直径端点？又凭什么树的重心能让「所有点到它的距离和」最小？")],
    [("① 两遍 DFS 找直径端点的反证（非负边权）",
      [P("设树的某条直径为 A − B，从任意点 x 出发找到的最远点为 u。假设 u 不是任何直径端点，考虑路径 x→u 与直径 A−B 的位置关系：若两者有公共点，设首个交点为 c；由 u 是 x 的最远点得 <code>dist(c, u) ≥ dist(c, A)</code> 且 <code>dist(c, u) ≥ dist(c, B)</code>，从而 <code>dist(A, u) = dist(A, c) + dist(c, u) ≥ dist(A, c) + dist(c, B) = dist(A, B)</code>，说明 u 同样是直径端点！若两条路径不相交，设连接两路径的桥为 p∈(x→u) 到 q∈(A→B)（权值 ≥ 0），类似可得 <code>dist(p, u) ≥ dist(p, q) + dist(q, B)</code>，进而 <code>dist(A, u) ≥ dist(A, B) + 2·dist(p, q) ≥ dist(A, B)</code>，同样推出 u 是直径端点。")],
      [P("验证：上述推导关键一步用到 <code>dist(p, q) ≥ 0</code>；一旦边权可负，<code>2·dist(p, q)</code> 可能为负，不等式立即失效。")]),
     ("② 重心的 ≤ ⌊n/2⌋ 判据与最小距离和性质",
      [P("把当前考察点从 u 沿边 (u, v) 移动到邻居 v 时，位于 v 一侧的 <code>sz[v]</code> 个点距离各减 1，其余 <code>n − sz[v]</code> 个点距离各加 1，总距离和变化量为 <code>Δ = (n − sz[v]) − sz[v] = n − 2·sz[v]</code>。只要存在某个子树满足 <code>sz[v] &gt; n / 2</code>，向该方向移动距离和就严格减小；当且仅当所有方向连通块都满足 <code>≤ n / 2</code> 时，往任意方向移动距离和都不减，此时 u 既是全局最小距离和点，又是删点最大块最小的重心。")],
      [P("验证：因为不可能同时有两个不交连通块大小都大于 n / 2，所以每次向 &gt; n / 2 的方向移动不会回头，最终必停在 1 个重心或相邻的 2 个重心（当 n 为偶数且两侧恰好各 n/2 个点）。")])],
    [P("结论：非负权树两遍 DFS 必得直径；树中使所有连通块大小 ≤ ⌊n/2⌋ 的点恰好就是重心，也是全局距离和最小点。")],
    cover="覆盖：两遍 DFS 证明 / 重心最小距离和推导",
    think=[
        ("如果一棵树所有边权都严格大于 0，并且有多条不同的直径，它们之间一定相交吗？交点有什么规律？",
         "结论：一定相交，而且所有直径不仅相交，还必定共享同一个「中点」（可以是某个节点，也可以是某条边的内部某处）。理由：反证若两条直径 A-B 与 C-D 不相交，设连接两路径的最短桥为 p∈(A-B) 到 q∈(C-D)（长度 > 0），取 p 在 A-B 上较长一侧（长度 ≥ D/2）与 q 在 C-D 上较长一侧（长度 ≥ D/2）通过桥拼接，新路径长度 ≥ D/2 + dist(p,q) + D/2 > D，与直径最大性矛盾！同理若两条直径相交但中点不同，也能拼出严格大于 D 的路径。常见错路：忘记「边权严格为正」前提，若允许 0 权边，两条直径可能不共享同一段而出现多余零权支路。"),
    ],
))

SEC.append(WALK(
    "树的直径落地：两遍 DFS 求无权树最长简单路径",
    [P('例题 · PT07Z - Longest path in a tree · <a href="https://www.luogu.com.cn/problem/SP1437" target="_blank" rel="noopener">洛谷 SP1437</a> <span class="badge diff">普及/提高-</span> —— 英文原题简明中文题意：给定一棵包含 n（1 ≤ n ≤ 10<sup>4</sup>）个节点的无向无权树，节点编号 1..n，接下来给出 n − 1 条边，求树上最长简单路径的边数（即树的直径长度）。')],
    [("① 两遍 DFS 寻找直径端点 u 与 v",
      [C(r'''int far_node = 1, max_d = -1;
void dfs(int u, int p, int d) {
    if (d > max_d) { max_d = d; far_node = u; }
    for (int v : g[u])
        if (v != p) dfs(v, u, d + 1);
}
// 第一遍从 1 找直径一端 u，第二遍从 u 找另一端并得直径 max_d
dfs(1, 0, 0);
int u = far_node;
max_d = -1;
dfs(u, 0, 0);''', "两遍 DFS 核心片段")],
      [P("第二遍调用前必须把 <code>max_d</code> 重置为 <code>-1</code>（否则当 n = 1 或起点恰是最远点时可能无法更新），无需额外 <code>vis</code> 数组，靠 <code>v != p</code> 即可防走回头路。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 10005;
vector<int> g[N];
int far_node, max_d;

void dfs(int u, int p, int d) {
    if (d > max_d) {
        max_d = d;
        far_node = u;
    }
    for (int v : g[u]) {
        if (v != p) dfs(v, u, d + 1);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    max_d = -1;
    dfs(1, 0, 0);
    int u = far_node;
    max_d = -1;
    dfs(u, 0, 0);
    cout << max_d << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O(n)，空间 O(n)。若题目要输出直径上的所有点，在第二遍 DFS 时顺手记下每个点的父节点 <code>pre[v] = u</code>，再从终点 <code>far_node</code> 沿 <code>pre</code> 倒推回 <code>u</code> 即可。")])],
    [P("竞赛用法：非负边权需要直径端点/路径时选两遍 DFS；有负边权或要在树形 DP 中同时维护多棵子树直径时选树形 DP。")],
    cover="覆盖：洛谷 SP1437 / 两遍 DFS 求直径模板",
    tags=["模型：树的直径", "O(n)", "坑：第二遍前重置 max_d"],
))

# ================================================================ 主题 3：树上差分
SEC.append(INTRO(
    "树上差分：批量离线路径加权的 O(1) 打标技术",
    what=[P("在一维序列中，区间 [l, r] 加 k 通过 <code>d[l] += k, d[r+1] -= k</code> 配合前缀和还原；搬到有根树上，给两点 u、v 之间的唯一路径同时加 k，只需在路径两端与 LCA 附近打上 O(1) 个差分标记，待所有修改结束后自底向上统计每棵子树的标记之和，即得每个点（或每条边）的最终权值。")],
    can=[L([
        "<b>树上点差分</b>：给路径 u → v 上所有<b>节点</b>权值 +k，打标 <code>diff[u] += k, diff[v] += k, diff[lca] -= k, diff[fa[lca]] -= k</code>；",
        "<b>树上边差分</b>：将每条无向边下放到深度更大的子节点（即每个非根点 u 对应其父边 (u, fa[u])），给路径 u → v 上所有<b>边</b>权值 +k，打标 <code>diff[u] += k, diff[v] += k, diff[lca] -= 2*k</code>；",
        "<b>复杂度</b>：m 次修改 + 最终全树查询，时间 <b>O((n + m) log n)</b>（求 LCA 为瓶颈），无需树链剖分与线段树。"
    ])],
    frame=[C(r'''// 1) 点差分（路径 u..v 所有节点 +k）
int l = lca(u, v);
diff[u] += k; diff[v] += k;
diff[l] -= k; diff[fa[l][0]] -= k;

// 2) 边差分（路径 u..v 所有边 +k，边权下放到较深端点）
int l = lca(u, v);
diff[u] += k; diff[v] += k;
diff[l] -= 2 * k;

// 3) 所有修改结束后一遍 DFS 回溯求子树和
void collect(int u, int p) {
    for (int v : g[u]) {
        if (v == p) continue;
        collect(v, u);
        diff[u] += diff[v];
    }
}''', "树上点/边差分与回溯骨架"),
           DIAG("compare", cap="树上点差分 vs 树上边差分打标公式对比",
                left=("树上点差分（改节点）", [
                    "u 处 +k，v 处 +k",
                    "lca 处 -k，fa[lca] 处 -k",
                    "lca 自身需被恰好加一次 k",
                    "根节点 fa[root] = 0 设为虚哨兵，避免越界"
                ]),
                right=("树上边差分（改边权）", [
                    "先把每条边挂到较深端点（代表父边）",
                    "u 处 +k，v 处 +k，lca 处 -2k",
                    "lca 的父边不在 u..v 路径上，lca 处直接归零",
                    "最终 diff[u] 即边 (u, fa[u]) 的总权值"
                ]))],
    cover="覆盖：树上点差分 / 边差分 / 对比框架",
    think=[
        ("树上边差分为什么在 LCA 处直接减去 2k，而不像点差分那样在 LCA 减 k、在 fa[LCA] 再减 k？",
         "结论：因为边差分把每条边映射给了它的较深端点，LCA 节点本身代表的是「LCA 与其父亲之间的那条边」，它并不在 u 到 v 的路径上。理由：u 的 +k 会一路累加到 lca（覆盖 u 到 lca 的全部边），v 的 +k 也会一路累加到 lca（覆盖 v 到 lca 的全部边），到了 lca 节点时两股 +k 汇合为 +2k，必须在 lca 当场减掉 2k，才能让 lca 的父边及更上方祖先的净增量严格为 0。常见错路：做边差分时误套点差分公式减在 lca 和 fa[lca]，导致 lca 的父边凭空多加了一个 k。"),
    ],
))

SEC.append(DERIVE(
    "树上差分四点打标的净贡献核对",
    [P("问题：把路径加权拆成 4 个单点增减，自底向上求和真的不会多加或漏加路径外节点吗？")],
    [("① 路径拆链与三类节点贡献验证",
      [P("记 <code>l = lca(u, v)</code>，路径 u ↔ v 拆成从 u 向上到 l 与从 v 向上到 l 的两段。自底向上求子树和时，节点 x 的最终值等于其子树内全部原始差分标记之和：")],
      [P("验证：① 若 x 在路径上且 x ≠ l（比如在 u→l 上），其子树只含 u 不含 v、l、fa[l]，净贡献 +k；② 若 x == l，子树含 u、v、l（不含 fa[l]），净贡献 +k + k − k = +k；③ 若 x 是 l 的真祖先，子树同时包含 u、v、l、fa[l]，净贡献 +k + k − k − k = 0；④ 若 x 不在路径也不在 l 上方，子树不含任何打标点，净贡献 0。")]),
     ("② 退化边界核对（u 是 v 的祖先 / l 是树根）",
      [P("即使 u 就是 lca（即 u 是 v 的祖先），公式照样无缝成立：此时 <code>diff[u] += k</code> 与 <code>diff[l] -= k</code> 直接抵消，剩下 <code>diff[v] += k</code> 和 <code>diff[fa[u]] -= k</code>，刚好只覆盖 v 到 u 整条直链！若 l 是树根 1，令 <code>fa[1][0] = 0</code>，对 0 号虚点减 k 完全合法且不越界。")],
      [P("验证：无论 u == v、u 是 v 的祖先还是 l == 1，四点点差分与三点边差分均无需任何 if 特判。")])],
    [P("结论：树上差分对所有拓扑位置完全统一，配合倍增 LCA（第 94 节）或树剖 LCA（下节）即可在 O((n + m) log n) 内解决所有离线路径加权问题。")],
    cover="覆盖：树上差分正确性验证 / 退化边界",
))

SEC.append(WALK(
    "树上点差分落地：批量路径加一求最大节点压力",
    [P('例题 · [USACO15DEC] Max Flow P · <a href="https://www.luogu.com.cn/problem/P3128" target="_blank" rel="noopener">洛谷 P3128</a> <span class="badge diff">提高+/省选-</span> —— 给定 n ≤ 5×10<sup>4</sup> 个节点的树与 k ≤ 10<sup>5</sup> 条输奶路径 (s<sub>i</sub>, t<sub>i</sub>)，每条路径使经过的所有节点流量 +1，求全树节点最终流量的最大值。')],
    [("① 倍增 LCA + 点差分打标与回溯求和",
      [C(r'''int l = lca(u, v);
++diff[u];
++diff[v];
--diff[l];
--diff[fa[l][0]];''', "单次路径点差分打标"),
       DIAG("flow", cap="树论基础综合流程：直径 / 重心 / 树上差分回溯累加", items=[
           "邻接表建无向树，以 1 为根做一遍 DFS 预处理 dep[u] 与倍增表 fa[u][k]",
           {"c": "int l = lca(u, v);", "t": "对每条修改路径 (u, v) 在 O(log n) 内求 LCA"},
           {"c": "++diff[u]; ++diff[v]; --diff[l]; --diff[fa[l][0]];", "t": "O(1) 完成树上点差分四点打标"},
           "全部 k 次修改完成后，再做一遍 DFS 自底向上累加 diff[u] += diff[v]",
           {"q": "维护全局最大值？", "yes": "在回溯结束后取 ans = max(ans, diff[u])", "no": "按需输出每个节点/每条边的最终权值"},
       ])],
      [P("一定要等全部 k 次打标全部完成后，再统一跑一次 <code>collect(1, 0)</code> 汇总子树和，绝对不要每次修改都回溯。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 50005;
const int LOG = 17;
vector<int> g[N];
int dep[N], fa[N][LOG], diff[N];
int ans = 0;

void dfs_lca(int u, int p) {
    dep[u] = dep[p] + 1;
    fa[u][0] = p;
    for (int k = 1; k < LOG; ++k)
        fa[u][k] = fa[fa[u][k - 1]][k - 1];
    for (int v : g[u])
        if (v != p) dfs_lca(v, u);
}

int lca(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);
    for (int k = LOG - 1; k >= 0; --k)
        if (dep[fa[u][k]] >= dep[v]) u = fa[u][k];
    if (u == v) return u;
    for (int k = LOG - 1; k >= 0; --k)
        if (fa[u][k] != fa[v][k]) {
            u = fa[u][k];
            v = fa[v][k];
        }
    return fa[u][0];
}

void collect(int u, int p) {
    for (int v : g[u]) {
        if (v == p) continue;
        collect(v, u);
        diff[u] += diff[v];
    }
    ans = max(ans, diff[u]);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    cin >> n >> k;
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    dfs_lca(1, 0);
    for (int i = 1; i <= k; ++i) {
        int u, v;
        cin >> u >> v;
        int l = lca(u, v);
        ++diff[u];
        ++diff[v];
        --diff[l];
        --diff[fa[l][0]];
    }
    collect(1, 0);
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间 O((n + k) log n)，空间 O(n log n)，5×10<sup>4</sup> 点 + 10<sup>5</sup> 路径在 60 ms 内轻松通过。")])],
    [P("竞赛用法：见到「离线批量给树路径点/边加权，最后统一求每个点/边的结果」，直接树上差分 + LCA，代码不到 50 行，远比写树链剖分省时不易错。")],
    cover="覆盖：洛谷 P3128 / 树上点差分模板",
    tags=["模型：树上点差分", "O((n+k) log n)", "坑：区分点差分与边差分"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（点差分与边差分公式混用）：</b>点差分是 <code>lca</code> 减 k、<code>fa[lca]</code> 减 k；边差分是 <code>lca</code> 直接减 2k，且读出结果时只能看非根点 <code>2..n</code> 对应的父边，不能把根 1 也当一条边统计。",
    "<b>错 2（求树的重心漏算父方向连通块）：</b>删去节点 u 后，上方还有大小为 <code>n - sz[u]</code> 的一大块，只对子节点 <code>sz[v]</code> 取 max 会把叶子全判成重心。",
    "<b>错 3（有负边权仍用两遍 DFS 求直径）：</b>两遍 DFS 只对非负边权正确；一旦题面出现负边权，必须立刻改用树形 DP 求直径。",
    "<b>错 4（DFS 深度爆栈或倍增数组越界）：</b>链状树（n = 2×10<sup>5</sup>）递归深度可达 2×10<sup>5</sup>，本机 Windows 测试注意开大栈空间（线上评测通常与内存同限）；同时确保 <code>fa[0][k] = 0</code> 且 <code>dep[0] = 0</code>。"
]))

SEC.append(REPRO(
    "关掉页面独立默写「DFS 序 + 树形 DP 直径 + 一遍 DFS 重心 + 树上点/边差分」四小段核心代码，用随机生成的链状树、菊花树与一般随机树对拍验证。",
    "把树上点差分里的 <code>--diff[fa[l][0]]</code> 故意改成 <code>--diff[l]</code>，观察对拍给出的最小反例（一条经过 LCA 的路径上 LCA 本身漏加 1）。"
))

M = MATH("数学补给：树的边数不变量与各算法时空估算", [
    P("一棵 n 个节点的树恰好有 n − 1 条边，因此每遍历一次整棵树仅访问 2(n − 1) 条有向邻接表边，DFS 序、两遍 DFS 直径、树形 DP 直径、重心与树上差分回溯均严格为 O(n) 时间与 O(n) 空间。"),
    P("以 n = 2×10<sup>5</sup> 为例：邻接表 <code>vector&lt;pair&lt;int, long long&gt;&gt;</code> 约占 8 MB；若树上差分采用倍增 LCA（<code>LOG = 18</code>），<code>fa[N][18]</code> 约占 14.4 MB，总内存控制在 25 MB 左右；若边权达 10<sup>9</sup>，直径长度与距离和可达 2×10<sup>14</sup>，务必全部使用 <code>long long</code>。")
])

CHECK = [
    "能不看代码写出 DFS 序，并立刻写出子树区间 [dfn[u], dfn[u]+sz[u]-1] 与 O(1) 祖先判定式。",
    "能根据边权正负与是否需要输出路径，在「两遍 DFS」与「树形 DP」之间快速二选一求直径。",
    "能一次写对重心计算（别漏 n - sz[u]）以及点差分、边差分两套打标公式。",
]

CH1 = CH(
    "会议", "P1395", "普及+/提高", "https://www.luogu.com.cn/problem/P1395",
    [P("给定一棵 n ≤ 5×10<sup>4</sup> 个节点的无权树，每个节点上有一头奶牛。选择其中一个节点作为会议地点，使所有节点到该会议地点的距离之和最小；若存在多个最优节点，输出编号最小的那一个，同时输出最小距离之和。")],
    sample="输入：\n4\n1 2\n2 3\n3 4\n\n输出：\n2 4",
    hint=["回顾本节推导：使树上所有点到它的距离之和最小的点，恰好就是<b>树的重心</b>！",
          "先一遍 DFS 求出编号最小的重心 <code>cent</code>，再以 <code>cent</code> 为根跑一遍 DFS 累加 <code>dep[i]</code> 即得最小距离和。"],
    idea=["由本节重心性质推导：点 u 移向邻居 v 时距离和变化量为 <code>n − 2·sz[v]</code>，因此全局距离和最小点等价于删去后最大连通块大小 <code>max(max_v sz[v], n - sz[u])</code> 最小的重心。",
          "第一遍 DFS 以 1 为根算出每个点的 <code>sz[u]</code> 与 <code>max_part</code>，维护最优重心 <code>cent</code>（最大连通块更小，或相等时编号更小）。",
          "第二遍 DFS 以 <code>cent</code> 为根算出每个点到 <code>cent</code> 的深度 <code>d</code>，全部累加到 <code>long long sum</code> 中输出 <code>cent</code> 与 <code>sum</code>。总时间 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 50005;
vector<int> g[N];
int n, sz[N];
int best_part = 1e9, cent = 0;
long long dist_sum = 0;

void dfs_cent(int u, int p) {
    sz[u] = 1;
    int mx = 0;
    for (int v : g[u]) {
        if (v == p) continue;
        dfs_cent(v, u);
        sz[u] += sz[v];
        mx = max(mx, sz[v]);
    }
    mx = max(mx, n - sz[u]);
    if (mx < best_part || (mx == best_part && u < cent)) {
        best_part = mx;
        cent = u;
    }
}

void dfs_dist(int u, int p, int d) {
    dist_sum += d;
    for (int v : g[u])
        if (v != p) dfs_dist(v, u, d + 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    dfs_cent(1, 0);
    dfs_dist(cent, 0, 0);
    cout << cent << ' ' << dist_sum << '\n';
    return 0;
}''',
    explain=[("mx = max(mx, n - sz[u])", "把节点 u 上方的连通块大小一并计入最大分块"),
             ("mx == best_part && u < cent", "当树有两个重心时，按题意保留编号较小者")],
    pitfalls=["距离和在链状树上可达 n² / 4 ≈ 6.25×10^8（若点数再大即爆 int），习惯性用 long long 存储更安全。",
              "若漏掉编号更小的平局判断，在偶数长度链上会输出较大编号的重心而 WA。"],
)

CH2 = CH(
    "[NOI2003] 逃学的小孩", "P4408", "提高+/省选-", "https://www.luogu.com.cn/problem/P4408",
    [P("给定一棵 n ≤ 2×10<sup>5</sup> 个节点的正权树（边权 ≤ 10<sup>9</sup>）。需要选择三个互不相同的地点 A、B、C：从 C 出发先去 A、B 中较近的一个，再去另一个，总路程为 <code>min(dist(C, A), dist(C, B)) + dist(A, B)</code>。求该总路程可能达到的最大值。")],
    sample="输入：\n4 3\n1 2 1\n2 3 1\n3 4 1\n\n输出：\n4",
    hint=["把固定三点 A、B、C 的路径交汇点设为 X，三支长度 x ≥ y ≥ z，则最优总路程恰好是 (x + y) + (y + z) = dist(A, B) + min(dist(C, A), dist(C, B))。",
          "结合树的直径性质：取 A、B 为树的某条直径的两端点 U、V，再枚举所有点作为 C，答案是否为 <code>dist(U, V) + max<sub>C</sub> min(dist(C, U), dist(C, V))</code>？"],
    idea=["设树的一条直径为 (U, V)，长度为 D = dist(U, V)。由于所有边权为正，总路程拆成 <code>dist(A, B)</code> 与 <code>min(dist(C, A), dist(C, B))</code> 两部分。",
          "核心结论：最优方案一定可以取 A = U, B = V。原因在于直径 (U, V) 使第一项 <code>dist(A, B)</code> 达到全局最大 D；同时对任意三点组合的公共交汇点，把最远两侧延伸到直径端点不会缩短较短支与主干的总和，因此只需枚举每个节点 C 并取 <code>D + min(dist(C, U), dist(C, V))</code> 的最大值即可。",
          "具体实现只需三遍 DFS：第 1 遍从 1 找直径一端 U；第 2 遍从 U 算出全树距离 <code>du[]</code> 并找另一端 V（得直径 D = du[V]）；第 3 遍从 V 算出全树距离 <code>dv[]</code>；最后扫一遍所有点取 <code>max(D + min(du[i], dv[i]))</code>。时间 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 200005;
vector<pair<int, long long>> g[N];
long long du[N], dv[N];
int far_node;
long long max_d;

void dfs(int u, int p, long long d, long long* dist) {
    if (dist) dist[u] = d;
    if (d > max_d) {
        max_d = d;
        far_node = u;
    }
    for (auto [v, w] : g[u])
        if (v != p) dfs(v, u, d + w, dist);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= m; ++i) {
        int u, v;
        long long w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }
    max_d = -1;
    dfs(1, 0, 0, nullptr);
    int U = far_node;
    max_d = -1;
    dfs(U, 0, 0, du);
    int V = far_node;
    long long D = du[V];
    max_d = -1;
    dfs(V, 0, 0, dv);
    long long best_c = 0;
    for (int i = 1; i <= n; ++i)
        best_c = max(best_c, min(du[i], dv[i]));
    cout << D + best_c << '\n';
    return 0;
}''',
    explain=[("dfs(U, 0, 0, du) 与 dfs(V, 0, 0, dv)", "复用同一个 DFS 函数，顺手填好每个点到直径两端的精确距离"),
             ("best_c = max(best_c, min(du[i], dv[i]))", "枚举每个节点作为出发点 C，由于 C=U 或 C=V 时 min 为 0，不影响最大值")],
    pitfalls=["注意题面输入第一行同时给了 n 和 m（尽管 m 恒等于 n - 1），不要漏读 m。",
              "边权高达 10^9、点数 2×10^5，直径与答案可达 3×10^14，全程必须用 long long。"],
)

LESSONS = [LESSON(
    74, "树论基础：树的遍历、DFS 序、直径、重心与树上差分",
    "掌握树的 DFS 序区间映射、两遍 DFS 与树形 DP 求直径、一遍 DFS 求重心，以及树上点/边差分离线修改模板。",
    70, ["DFS序", "树的直径", "树的重心", "树上差分"], "普及/提高-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 树基础 / 树的直径 / 树的重心 / 树上差分", "《算法竞赛进阶指南》树与图论章节"],
)]
