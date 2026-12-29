# -*- coding: utf-8 -*-
"""第 70 节 · Tarjan（二）：割点、桥与双连通分量（v-DCC / e-DCC）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "上一节用 Tarjan 解决了有向图的强连通分量；转向<b>无向图</b>时，任意连通块内的点本来就两两可达，我们需要关心的是“删掉哪个点或哪条边会让图断开”。"
    "本节分为两条主线：一是<b>割点与点双连通分量（v-DCC）</b>，二是<b>桥（割边）与边双连通分量（e-DCC）</b>。"
    "两者代码极其相似，却在不等号（<code>&gt;=</code> vs <code>&gt;</code>）、根节点特判、重边处理与弹栈方式上存在四个决定成败的关键差异。"
))
SEC.append(Q(
    "无向图 DFS 搜索树没有横叉边，只有树边和返祖边：子树能否绕过当前点回到更浅祖先，直接决定了割点与桥的存在。"
))

# ================================================================ 主题 1：割点与点双连通分量（v-DCC）
SEC.append(INTRO(
    "割点与点双连通分量（v-DCC）基本概念与框架",
    what=[P(
        "在无向图中，若删去节点 <code>u</code> 及其关联的所有边后，图的连通分量数量增加，则称 <code>u</code> 为<b>割点（割顶）</b>。"
        "不存在割点的极大连通子图称为<b>点双连通分量（v-DCC）</b>（特例：单个孤立点自成一个点双；一条边连着的两个点也是一个点双）。"
        "注意：一个割点可以同时属于多个点双，但每条边恰好只属于一个点双。"
    )],
    can=[L([
        "单遍 <b><code>O(n + m)</code></b> DFS 同时找出无向图全部割点并提取所有点双连通分量；",
        "判定网络关键枢纽、搭建冗余逃生出口（HNOI 矿场搭建），以及作为后续第 82 节构建圆方树的直接前置；",
        "适用边界：提取点双时必须忽略自环，并单独把孤立点（无有效出边的根）加入点双列表。",
    ])],
    frame=[
        C(r'''int dfn[N], low[N], timer, stk[N], top;
bool is_cut[N];
vector<vector<int>> vdcc;

void tarjan(int u, int root) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    if (u == root && g[u].empty()) {          // 孤立点自成一个点双
        vdcc.push_back({u});
        return;
    }
    int child = 0;
    for (int v : g[u]) {
        if (v == u) continue;                 // 忽略自环
        if (!dfn[v]) {
            tarjan(v, root);
            low[u] = min(low[u], low[v]);
            if (low[v] >= dfn[u]) {
                child++;
                if (u != root || child >= 2) is_cut[u] = true;
                vector<int> comp;
                while (true) {
                    int x = stk[top--];
                    comp.push_back(x);
                    if (x == v) break;        // 弹到儿子 v 为止，u 留在栈中
                }
                comp.push_back(u);
                vdcc.push_back(move(comp));
            }
        } else {
            low[u] = min(low[u], dfn[v]);     // 返祖边必须用 dfn[v]
        }
    }
}''', "割点与点双（v-DCC）最小核心骨架（O(n + m)）"),
        T(["判定项", "精确条件", "常见误区"], [
            ["非根割点", "存在树儿子 <code>v</code> 满足 <code>low[v] &gt;= dfn[u]</code>", "错写成严格大于 <code>&gt;</code> 会漏掉连着环的割点"],
            ["根割点", "DFS 树中满足条件的子树分支数 <code>child &gt;= 2</code>", "把邻接边数（度数）当成搜索树儿子数"],
            ["点双弹栈", "在 <code>low[v] &gt;= dfn[u]</code> 时弹栈至 <code>v</code>，并把 <code>u</code> 加入但<b>不弹出 <code>u</code></b>", "错写成弹到 <code>u</code> 会导致 <code>u</code> 从上层点双里丢失"],
            ["返祖边更新", "<code>low[u] = min(low[u], dfn[v])</code>", "错用 <code>low[v]</code> 会跨过割点越级拉低 <code>low[u]</code>"],
        ]),
        DIAG("mtree",
             cap="无向图 DFS 树示意（边 1-2, 2-3, 3-4, 4-2, 2-5, 5-6；返祖边 4→2 使 low[3]=low[4]=2）",
             root={
                 "t": "1 (dfn=1, low=1)",
                 "kids": [{
                     "t": "2 (dfn=2, low=2) ★割点",
                     "e": "树边",
                     "kids": [
                         {"t": "3 (dfn=3, low=2)", "e": "low>=2",
                          "kids": [{"t": "4 (dfn=4, low=2)", "e": "返祖→2"}]},
                         {"t": "5 (dfn=5, low=5) ★割点", "e": "low>=2",
                          "kids": [{"t": "6 (dfn=6, low=6)", "e": "low>=5"}]},
                     ],
                 }],
             },
             note="在节点 2 处，儿子 3 满足 low[3]=2>=dfn[2]，儿子 5 满足 low[5]=5>=dfn[2]，故 2 是割点，并分别弹出点双 {3,4,2} 与 {5,2}"),
    ],
    cover="覆盖：割点与点双定义 / 骨架 / DFS 搜索树",
    think=[
        ("在无向图求割点时，为什么更新返祖边绝对不能写成 `low[u] = min(low[u], low[v])`？",
         "结论：写成 low[v] 会让子树信息跨过割点继续往上穿透，导致割点漏判。理由：假设 1-2-3-1 成环、2-4-5-2 成环，2 是割点（dfn[2]=2）。DFS 顺序 1→2→3（返祖到 1 使 low[3]=1, low[2]=1），回溯到 2 后再访 4→5，节点 5 有一条返祖边连回 2。正确写法用 dfn[2]=2 得 low[5]=low[4]=2 >= dfn[2]，正确判 2 为割点；若误用 low[2]=1，则会使 low[5]=low[4]=1 < dfn[2]，错误认为 4、5 能绕过 2 到达 1。常见错路：把有向图 SCC 的随手写法直接照搬到无向图割点。"),
    ],
))

SEC.append(DERIVE(
    "割点与点双出栈条件的严格推导",
    [P(
        "问题：为什么判定割点要区分根节点与非根节点？又为什么点双不能像有向图 SCC 那样等回溯到 <code>dfn[u] == low[u]</code> 时再统一弹栈？"
    )],
    [("① 割点判定：非根看返祖高度，根节点看搜索树子树数",
      [P(
          "在无向图 DFS 树中，不可能存在连接两棵无关子树的横叉边（否则先访问的一侧早就沿该边把另一侧收为儿子了）。"
          "因此对非根节点 <code>u</code>，删去 <code>u</code> 会把其子树 <code>v</code> 与 <code>u</code> 的祖先隔开，当且仅当子树 <code>v</code> 中没有任何点能通过返祖边连到 <code>u</code> 的真祖先，即 <b><code>low[v] &gt;= dfn[u]</code></b>。"
          "而根节点 <code>root</code> 没有真祖先，只要它在 DFS 树中有 <b>至少 2 个儿子</b>，删去 <code>root</code> 后这些子树彼此之间绝无连边，立刻不连通。"
      )],
      [P(
          "验证：对于三角形 <code>1-2-3-1</code>，从 1 出发沿 <code>1→2→3</code> 一次走完所有点，根节点 1 在搜索树里只有 1 个儿子（尽管它在原图度数为 2），所以 1 不是割点。"
      )]),
     ("② 点双弹栈：为什么必须“弹到儿子 v，保留父亲 u”",
      [P(
          "割点 <code>u</code> 可能同时连接多个点双（如点 2 同时属于 <code>{1,2}</code>、<code>{2,3,4}</code>、<code>{2,5}</code>）。"
          "当 <code>u</code> 刚回溯完儿子 <code>v</code> 且触发 <code>low[v] &gt;= dfn[u]</code> 时，子树 <code>v</code> 内部所有尚未归属其他点双的节点都正好压在栈顶，且它们与 <code>u</code> 共同构成一个极大点双。"
          "此时只能把栈中 <code>v</code> 及以上节点全部弹出，再单独把 <code>u</code> 记入该点双，而 <b><code>u</code> 必须留在栈里</b>，以便 <code>u</code> 后续继续参与它与父节点方向的点双。"
      )],
      [P(
          "验证：若等 <code>u</code> 全部儿子扫完再一次性弹栈，会把 <code>{2,3,4}</code> 与 <code>{2,5}</code> 混成同一个集合，破坏点双定义。"
      )])],
    [P(
        "结论：无向图割点满足“非根 <code>low[v] &gt;= dfn[u]</code>，根 <code>child &gt;= 2</code>”；"
        "点双在每次触发 <code>low[v] &gt;= dfn[u]</code> 时弹栈至儿子 <code>v</code> 并附带记录 <code>u</code>。"
    )],
    cover="覆盖：无向图无横叉边 / 根特判 / 点双弹栈机制",
    think=[
        ("如果一个无向图有重边（u 和 v 之间有两条边），会不会影响上面割点与点双的正确性？",
         "结论：不影响割点，但写孤立点特判时必须注意自环而非重边。理由：设 u 到 v 有两条重边，第一条走成树边，第二条回指 u 时只提供 dfn[u]（对 v 而言 low[v] = min(low[v], dfn[u]) 仍满足 low[v] >= dfn[u]），对割点与点双判定结果完全无影响；但若点 u 只有自环 (u, u) 而无其他边，它本质上是孤立点，若只判 g[u].empty() 会漏掉该孤立点双！常见错路：只判 g[u].empty() 而没在加边时过滤 u == v 的自环。"),
    ],
))

SEC.append(WALK(
    "主题 1 落地：无向图全部割点提取",
    [P(
        '例题 · 【模板】割点（割顶） · '
        '<a href="https://www.luogu.com.cn/problem/P3388" target="_blank" rel="noopener">洛谷 P3388</a> '
        '<span class="badge diff">普及+/提高</span> —— '
        '给定 <code>n &lt;= 2 &times; 10<sup>4</sup></code> 个点、<code>m &lt;= 10<sup>5</sup></code> 条边的无向图（可能不连通），求所有割点的总数并按编号升序输出。'
    )],
    [("① 区分根节点与非根节点的割点判定",
      [C(r'''void tarjan(int u, int root) {
    dfn[u] = low[u] = ++timer;
    int child = 0;
    for (int v : g[u]) {
        if (!dfn[v]) {
            tarjan(v, root);
            low[u] = min(low[u], low[v]);
            if (low[v] >= dfn[u]) {
                child++;
                if (u != root || child >= 2) is_cut[u] = true;
            }
        } else {
            low[u] = min(low[u], dfn[v]);
        }
    }
}''', "Tarjan 判割点核心"),
       DIAG("flow", cap="割点判定与根节点特判执行流程", items=[
           "枚举 i = 1..n，若 !dfn[i] 则调用 tarjan(i, i)",
           {"c": "dfn[u] = low[u] = ++timer; child = 0;", "t": "记录时间戳并初始化当前节点树分支计数"},
           {"q": "邻点 v 尚未访问 (!dfn[v])？", "yes": "递归 tarjan(v, root)，更新 low[u] = min(low[u], low[v])", "no": "返祖边，更新 low[u] = min(low[u], dfn[v])"},
           {"q": "树边回溯后 low[v] >= dfn[u]？", "yes": "child++；若 u != root 或 child >= 2 则标记 is_cut[u] = true", "no": "该子树能绕过 u 到达更浅祖先"},
           "收集所有 is_cut[i] == true 的节点输出",
       ])],
      [P(
          "注意 <code>child++</code> 放在 <code>!dfn[v]</code> 内部（根节点每次递归儿子必满足 <code>low[v] &gt;= dfn[root] = 1</code>），统计的是<b>DFS 树上的子树个数</b>，绝非原图度数。"
      )]),
     ("② 完整程序（P3388 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 20005;

int n, m;
vector<int> g[N];
int dfn[N], low[N], timer;
bool is_cut[N];

void tarjan(int u, int root) {
    dfn[u] = low[u] = ++timer;
    int child = 0;
    for (int v : g[u]) {
        if (!dfn[v]) {
            tarjan(v, root);
            low[u] = min(low[u], low[v]);
            if (low[v] >= dfn[u]) {
                child++;
                if (u != root || child >= 2) is_cut[u] = true;
            }
        } else {
            low[u] = min(low[u], dfn[v]);
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        if (u == v) continue;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    for (int i = 1; i <= n; ++i)
        if (!dfn[i]) tarjan(i, i);
    vector<int> ans;
    for (int i = 1; i <= n; ++i)
        if (is_cut[i]) ans.push_back(i);
    cout << ans.size() << '\n';
    for (int i = 0; i < (int)ans.size(); ++i)
        cout << ans[i] << (i + 1 == (int)ans.size() ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度 <code>O(n + m)</code>；用布尔数组 <code>is_cut[u]</code> 去重，避免同一个割点因多个儿子满足条件而被重复加入答案。"
      )])],
    [P(
        "竞赛用法：求割点必用 <code>is_cut[u]</code> 标记去重、必循环所有点处理不连通图、必把 <code>root</code> 传进 DFS 区分 <code>child &gt;= 2</code>。"
    )],
    cover="覆盖：洛谷 P3388 / 割点模板",
    tags=["模型：无向图割点", "O(n+m)", "坑：根特判与重复计入"],
))

SEC.append(WALK(
    "用法 · 提取全部点双连通分量（含孤立点与自环过滤）",
    [P(
        '对应题目：<a href="https://www.luogu.com.cn/problem/P8435" target="_blank" rel="noopener">洛谷 P8435 【模板】点双连通分量</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '给定 <code>n &lt;= 5 &times; 10<sup>5</sup></code> 个点、<code>m &lt;= 2 &times; 10<sup>6</sup></code> 条边的无向图（可能有重边和自环），输出点双数量及每个点双的点集。'
    )],
    [("① 读入时直接过滤自环，并在 low[v] >= dfn[u] 时弹栈至 v",
      [C(r'''// 读入时过滤自环，确保 g[u].empty() 精确等价于孤立点
if (u != v) { add_edge(u, v); add_edge(v, u); }

// 弹栈片段（当 low[v] >= dfn[u] 时）
vdcc.emplace_back();
while (true) {
    int x = stk[top--];
    vdcc.back().push_back(x);
    if (x == v) break;
}
vdcc.back().push_back(u);''', "过滤自环与点双出栈")],
      [P(
          "只有提前在建图时丢掉自环 <code>u == v</code>，才能保证 <code>u == root &amp;&amp; !head[u]</code> 准确捕获带自环的孤立点；每次连通块结束后无需手动清空栈，因为根节点 <code>root</code> 的所有子树已弹空，顶多残留 <code>root</code> 本身，在循环外将 <code>top = 0</code> 即可。"
      )]),
     ("② 完整程序（P8435 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;
const int M = 4000005;

int n, m;
int head[N], to[M], nxt[M], ecnt;
int dfn[N], low[N], timer, stk[N], top;
vector<vector<int>> vdcc;

void add_edge(int u, int v) {
    to[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

void tarjan(int u, int root) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    if (u == root && head[u] == 0) {
        vdcc.push_back({u});
        return;
    }
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) {
            tarjan(v, root);
            low[u] = min(low[u], low[v]);
            if (low[v] >= dfn[u]) {
                vdcc.emplace_back();
                while (true) {
                    int x = stk[top--];
                    vdcc.back().push_back(x);
                    if (x == v) break;
                }
                vdcc.back().push_back(u);
            }
        } else {
            low[u] = min(low[u], dfn[v]);
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        if (u == v) continue;
        add_edge(u, v);
        add_edge(v, u);
    }
    for (int i = 1; i <= n; ++i) {
        if (!dfn[i]) {
            top = 0;
            tarjan(i, i);
        }
    }
    cout << vdcc.size() << '\n';
    for (const auto &comp : vdcc) {
        cout << comp.size();
        for (int x : comp) cout << ' ' << x;
        cout << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度 <code>O(n + m)</code>，<code>m &lt;= 2 &times; 10<sup>6</sup></code> 无向边需开 <code>4 &times; 10<sup>6</sup></code> 的前向星边数组。"
      )])],
    [P(
        "竞赛用法：任何需要提取点双点集（如矿场搭建、圆方树）的题，直接复用本模板并记得在读入边时过滤 <code>u == v</code>。"
    )],
    cover="覆盖：点双连通分量提取 / 洛谷 P8435",
    tags=["模型：点双连通分量", "O(n+m)", "坑：孤立点与自环"],
))

# ================================================================ 主题 2：桥（割边）与边双连通分量（e-DCC）
SEC.append(INTRO(
    "桥（割边）与边双连通分量（e-DCC）",
    what=[P(
        "在无向图中，若删去某条边 <code>(u, v)</code> 后图的连通分量数量增加，则称该边为<b>桥（割边）</b>。"
        "不存在桥的极大连通子图称为<b>边双连通分量（e-DCC）</b>——等价地，把原图所有桥删去后，剩下的每一个连通块恰好就是一个边双连通分量。"
    )],
    can=[L([
        "单遍 <b><code>O(n + m)</code></b> DFS 求出全部桥并直接用栈划分所有 e-DCC（点集两两互斥，天然覆盖全部 <code>n</code> 个点）；",
        "把每个 e-DCC 缩成一个点、只保留桥后，原图变成一棵<b>缩点树（或森林）</b>，树上任意两点间的边恰是原图必经桥；",
        "核心差异：有重边时两条平行边互为备份，<b>绝不是桥</b>，因此必须用成对边编号 <code>in_edge ^ 1</code> 区分刚刚走来的那一条反向边。",
    ])],
    frame=[
        C(r'''// 链式前向星 ecnt 初始化为 1，使第 2/3、4/5 ... 条边互为 e ^ 1
int ecnt = 1;
void tarjan(int u, int in_edge) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) {
            tarjan(v, e);
            low[u] = min(low[u], low[v]);
            if (low[v] > dfn[u]) is_bridge[e] = is_bridge[e ^ 1] = true;
        } else if (e != (in_edge ^ 1)) {      // 仅跳过刚走来的那条反向边，不跳过重边！
            low[u] = min(low[u], dfn[v]);
        }
    }
    if (dfn[u] == low[u]) {                   // 边双点集互斥，回溯到此整块弹出
        edcc.emplace_back();
        while (true) {
            int x = stk[top--];
            edcc.back().push_back(x);
            if (x == u) break;
        }
    }
}''', "桥与边双（e-DCC）最小核心骨架（支持重边）"),
        DIAG("compare",
             cap="点双（v-DCC）vs 边双（e-DCC）四大核心区别",
             left=("割点 / 点双（v-DCC）", [
                 "判定条件：low[v] >= dfn[u]，根需特判 child >= 2",
                 "点集可重叠：割点同时属于多个点双",
                 "弹栈时机：在 low[v] >= dfn[u] 时弹到 v 并附带 u",
                 "重边不影响结果，只需过滤自环",
             ]),
             right=("桥 / 边双（e-DCC）", [
                 "判定条件：low[v] > dfn[u]，无需特判根节点",
                 "点集严格互斥：删去所有桥后的连通块",
                 "弹栈时机：dfn[u] == low[u] 时一次弹到 u",
                 "必须用 e != (in_edge ^ 1) 防重边误判为桥",
             ])),
    ],
    cover="覆盖：桥与边双定义 / 成对边编号 / v-DCC 与 e-DCC 对比",
    think=[
        ("求桥时如果不用边编号 `e != (in_edge ^ 1)`，而是像树 DFS 那样写 `if (v == fa) continue;`，会在什么图上出错？",
         "结论：一旦 u 和 v 之间存在重边，写 v == fa 会把重边全部跳过，错误地把这对重边判成桥。理由：设 u 到 v 有边 e1、e2，从 u 沿 e1 走到 v 后，在 v 处扫到另一条平行边 e2 指向 u，e2 实际上构成了一个二元环，能把 low[v] 更新为 dfn[u] 从而证伪桥；若用 v == fa 一刀切跳过所有指向 u 的边，e2 就被忽略，导致 low[v] 保持 dfn[v] > dfn[u] 而误判为桥。常见错路：只用 vector<int> 存图且忘记记录边编号。"),
    ],
))

SEC.append(DERIVE(
    "桥判定与 e-DCC 直接弹栈的正确性推导",
    [P(
        "问题：为什么桥的判定从 <code>&gt;=</code> 变成了严格大于 <code>&gt;</code> 且不需要特判根节点？为什么 e-DCC 又能重新用 <code>dfn[u] == low[u]</code> 弹栈？"
    )],
    [("① 为什么是 low[v] > dfn[u] 且无需特判根",
      [P(
          "树边 <code>(u, v)</code> 是桥，等价于删掉这条树边后，子树 <code>v</code> 中没有任何点能连回到 <code>u</code> <b>或者</b> <code>u</code> 的祖先。"
          "注意如果子树 <code>v</code> 通过返祖边（或重边）连回到 <code>u</code> 本身，删掉树边 <code>(u, v)</code> 后 <code>v</code> 仍经该边与 <code>u</code> 连通，所以 <code>(u, v)</code> <b>不是桥</b>！"
          "因此必须是严格大于 <b><code>low[v] &gt; dfn[u]</code></b>。这也对根节点同样成立，无需任何特判。"
      )],
      [P(
          "验证：二元环（重边 <code>1=2</code>）中，<code>low[2] = dfn[1] = 1</code>，不满足 <code>low[2] &gt; dfn[1]</code>，正确判为非桥；"
          "单条边 <code>1-2</code> 中，<code>low[2] = 2 &gt; dfn[1] = 1</code>，正确判为桥。"
      )]),
     ("② 为什么 e-DCC 可以在 dfn[u] == low[u] 时一次弹栈",
      [P(
          "当且仅当一条树边 <code>(fa, u)</code> 是桥（或 <code>u</code> 是根）时，子树 <code>u</code> 无法到达任何 <code>dfn &lt; dfn[u]</code> 的祖先，即 <b><code>low[u] == dfn[u]</code></b>。"
          "同时子树 <code>u</code> 下方所有跨桥的更深边双早已在各自桥端点处弹出完毕，因此栈中 <code>u</code> 及以上的全部剩余节点，恰好就是以 <code>u</code> 为最高点的整个边双连通分量。"
      )],
      [P(
          "验证：每当 <code>low[u] == dfn[u]</code> 触发，栈顶到 <code>u</code> 全部出栈且不再保留 <code>u</code>，天然保证所有 e-DCC 两两不相交，且无需额外第二遍 DFS。"
      )])],
    [P(
        "结论：配合成对边编号 <code>ecnt = 1</code> 与 <code>e != (in_edge ^ 1)</code>，单遍 Tarjan 即可同时精准判定所有桥并按 <code>dfn[u] == low[u]</code> 弹出全部 e-DCC。"
    )],
    cover="覆盖：严格大于推导 / e-DCC 单遍弹栈证明",
    think=[
        ("无向图里“两个点在同一个点双里”和“两个点在同一个边双里”有什么包含关系？",
         "结论：只要点数 >= 3，同一（含环）点双内任意两点必在同一边双内，但反之不成立。理由：两个三角形 1-2-3-1 与 3-4-5-3 共用割点 3 拼成“8 字形”时，全图没有桥，因此 1..5 全在同一个边双中；但点 3 是割点，全图分成 {1,2,3} 和 {3,4,5} 两个点双，所以 1 和 4 同边双却不同点双。常见错路：把点双和边双混为一谈，导致圆方树或加边成双连通题建错缩点图。"),
    ],
))

SEC.append(WALK(
    "用法 · 边双连通分量（重边防坑 + 单遍弹栈版）",
    [P(
        '对应题目：<a href="https://www.luogu.com.cn/problem/P8436" target="_blank" rel="noopener">洛谷 P8436 【模板】边双连通分量</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '给定 <code>n &lt;= 5 &times; 10<sup>5</sup></code> 个点、<code>m &lt;= 2 &times; 10<sup>6</sup></code> 条边的无向图（可能有重边和自环），输出边双数量及每个边双包含的所有节点。'
    )],
    [("① 成对建边 ecnt = 1 与 e != (in_edge ^ 1) 防重边",
      [C(r'''int ecnt = 1; // 关键：从 1 开始递增，边编号为 (2,3), (4,5), ...
void add_edge(int u, int v) {
    to[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}
// Tarjan 中调用 tarjan(i, 0)：由于 0 ^ 1 = 1 不等于任何真实边号 >= 2，根节点永不误跳''', "成对建边技巧")],
      [P(
          "<code>ecnt</code> 从 1 开始时，第 1 条无向边的正反双向边编号为 2 和 3（<code>2^1=3, 3^1=2</code>）；根调用传 <code>in_edge = 0</code>，<code>0^1=1</code> 不与任何合法边号冲突。"
      )]),
     ("② 完整程序（P8436 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;
const int M = 4000005;

int n, m;
int head[N], to[M], nxt[M], ecnt = 1;
int dfn[N], low[N], timer, stk[N], top;
vector<vector<int>> edcc;

void add_edge(int u, int v) {
    to[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

void tarjan(int u, int in_edge) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) {
            tarjan(v, e);
            low[u] = min(low[u], low[v]);
        } else if (e != (in_edge ^ 1)) {
            low[u] = min(low[u], dfn[v]);
        }
    }
    if (dfn[u] == low[u]) {
        edcc.emplace_back();
        while (true) {
            int x = stk[top--];
            edcc.back().push_back(x);
            if (x == u) break;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        add_edge(u, v);
        add_edge(v, u);
    }
    for (int i = 1; i <= n; ++i)
        if (!dfn[i]) tarjan(i, 0);
    cout << edcc.size() << '\n';
    for (const auto &comp : edcc) {
        cout << comp.size();
        for (int x : comp) cout << ' ' << x;
        cout << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度严格 <code>O(n + m)</code>，一遍 DFS 直接产出所有边双；即使有自环或孤立点也全部自动正确归类，无需任何特判。"
      )])],
    [P(
        "竞赛用法：凡涉及桥、边双、给无向图加最少边变成边双连通（缩成树后答案 = <code>(叶子数 + 1) / 2</code>），一律使用 <code>ecnt = 1</code> 成对建边模板。"
    )],
    cover="覆盖：边双连通分量 / 洛谷 P8436",
    tags=["模型：边双连通分量", "O(n+m)", "坑：ecnt必须初值为1"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（割点与桥混淆 <code>&gt;=</code> 和 <code>&gt;</code>）：</b>割点是 <code>low[v] &gt;= dfn[u]</code>（且根需 <code>child &gt;= 2</code>），桥是 <code>low[v] &gt; dfn[u]</code>（根无需特判）。",
    "<b>错 2（求桥用 <code>v == fa</code> 跳过父边）：</b>只要无向图含重边，<code>v == fa</code> 会把所有平行边一并跳过，把重边误判为桥；必须使用 <code>ecnt = 1</code> 成对建边并判断 <code>e != (in_edge ^ 1)</code>。",
    "<b>错 3（无向图边数组只开了 M 而没开 2M）：</b>无向图每条输入边要存双向，且成对建边从下标 2 开始，边数组大小至少要开 <code>2 * m + 5</code>。",
    "<b>错 4（点双弹栈把 <code>u</code> 也弹出，或漏掉带自环的孤立点）：</b>点双出栈条件必须是 <code>if (x == v) break;</code> 并把 <code>u</code> 留在栈里；读入建图时过滤 <code>u == v</code> 才能让孤立点特判精准生效。",
]))

SEC.append(REPRO(
    "关闭本页，分别默写“割点 + 点双”与“桥 + 边双”两份模板，并在同一张含重边、自环、孤立点与 8 字形环的小图上比对两者的输出差异。",
    "尝试在边双模板里把 `ecnt = 1` 错改成 `ecnt = 0`，手算第一条无向边（编号 1 和 2）异或 1 的结果，牢记下标从 2 开始的原因。",
))

M = MATH("数学补给：点双/边双缩点后的树形结构与空间估算", [
    P(
        "将每个边双连通分量缩成一个点、仅保留桥后，所得图必然无环（若存在环则环上所有边都不是桥，矛盾），因此是一棵树（不连通时为森林）。"
        "由此立得经典结论：要把一个连通无向图加最少条边变成边双连通图，只需配对连接缩点树的叶子节点，最少加边数为 <code>⌈leaf / 2⌉ = (leaf + 1) / 2</code>（特判仅 1 个边双时为 0）。"
    ),
    P(
        "空间估算：在 <code>n = 5 &times; 10<sup>5</sup>, m = 2 &times; 10<sup>6</sup></code> 的 P8435/P8436 数据下，"
        "前向星数组 <code>to[4e6], nxt[4e6]</code> 共占 <code>32 MB</code>，点数组总计约 <code>10 MB</code>，加上结果 <code>vector</code> 总体控制在 <code>60~80 MB</code> 以内，远低于 512 MB 限制。"
    ),
])

CHECK = [
    "能清晰对比割点/点双与桥/边双在判定符号、根特判、重边处理与弹栈时机上的全部 4 处差异。",
    "能用具体 8 字形反例解释为什么无向图返祖边只能用 dfn[v] 更新 low[u]，不能用 low[v]。",
    "能独立写出支持重边、自环、不连通图的 v-DCC 与 e-DCC 模板，并能应用到矿场搭建等实际建模题。",
]

CH1 = CH(
    "炸铁路", "P1656", "普及+/提高", "https://www.luogu.com.cn/problem/P1656",
    [P(
        "给定 <code>n &lt;= 150</code> 座城市、<code>m &lt;= 5000</code> 条双向铁路（保证图连通），求所有“炸毁后会使某些城市之间不再连通”的铁路（即无向图的所有桥）。"
        "每条桥按 <code>a &lt; b</code> 整理，最终按 <code>a</code> 升序、<code>a</code> 相同按 <code>b</code> 升序输出。"
    )],
    sample="输入：\n6 6\n1 2\n2 3\n2 4\n3 5\n4 5\n5 6\n\n输出：\n1 2\n5 6",
    hint=[
        "“炸毁单条边使图不连通”正是无向图桥（割边）的直接定义。",
        "用成对建边 Tarjan 找出所有满足 low[v] > dfn[u] 的树边 (u, v)，把端点整理成 (min(u,v), max(u,v)) 后排序输出。",
    ],
    idea=[
        "使用 ecnt = 1 的链式前向星存无向图，避免可能存在的重边被误判为桥。",
        "跑一遍 Tarjan，树边回溯时若 low[v] > dfn[u]，将 {min(u, v), max(u, v)} 存入答案列表。",
        "对答案列表排序后输出，时间复杂度 O(n + m log m)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 205;
const int M = 10005;

int n, m;
int head[N], to[M], nxt[M], ecnt = 1;
int dfn[N], low[N], timer;
vector<pair<int, int>> bridges;

void add_edge(int u, int v) {
    to[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

void tarjan(int u, int in_edge) {
    dfn[u] = low[u] = ++timer;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) {
            tarjan(v, e);
            low[u] = min(low[u], low[v]);
            if (low[v] > dfn[u])
                bridges.push_back({min(u, v), max(u, v)});
        } else if (e != (in_edge ^ 1)) {
            low[u] = min(low[u], dfn[v]);
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        add_edge(u, v);
        add_edge(v, u);
    }
    for (int i = 1; i <= n; ++i)
        if (!dfn[i]) tarjan(i, 0);
    sort(bridges.begin(), bridges.end());
    for (auto [u, v] : bridges) cout << u << ' ' << v << '\n';
    return 0;
}''',
    explain=[
        ("if (low[v] > dfn[u])", "桥的严格大于判定，确保二元环与一般环边都不会被误收"),
        ("bridges.push_back({min(u, v), max(u, v)})", "保证每条桥满足 a < b，便于直接用 pair 默认字典序排序"),
    ],
    pitfalls=[
        "输出前必须先保证每对端点 a < b，再整体排序。",
        "即使数据规模小，也建议坚持成对建边习惯，避免遇到含重边的变体直接踩坑。",
    ],
)

CH2 = CH(
    "[HNOI2012] 矿场搭建", "P3225", "提高+/省选-", "https://www.luogu.com.cn/problem/P3225",
    [P(
        "多组测试数据（以 <code>m = 0</code> 结束）。每组给出 <code>m &lt;= 500</code> 条无向隧道连接的矿点网络（编号从 1 开始）。"
        "要在某些矿点建救援出口，使得无论<b>哪一个矿点</b>坍塌，其余所有矿点都能走到至少一个救援出口。"
        "求最少需要修建的救援出口数以及在此前提下的不同选址方案数（<code>unsigned long long</code>）。"
    )],
    sample="输入：\n9\n1 3\n4 1\n3 5\n1 2\n2 6\n1 5\n6 3\n1 6\n3 2\n6\n1 2\n1 3\n2 4\n2 5\n3 6\n3 7\n0\n\n输出：\nCase 1: 2 4\nCase 2: 4 1",
    hint=[
        "一个点坍塌等价于删去一个顶点，于是自然要把图按割点拆分成若干点双连通分量（v-DCC）。",
        "分类讨论每个点双内部包含的割点个数：0 个割点（孤立整块）、1 个割点（“叶子”点双）、>= 2 个割点（“内部”点双）。",
    ],
    idea=[
        "先用 Tarjan 求出所有割点 is_cut[u] 与所有点双连通分量 vdcc。",
        "对每个点双统计其中割点数量 cut_cnt 与点数 sz：",
        "1) cut_cnt == 0：整个连通块没有割点，任意 1 点坍塌后其余点仍连通，但若只建 1 个出口恰好建在坍塌点就会困死，故必须建 2 个出口，方案数乘 C(sz, 2) = sz * (sz - 1) / 2（若 sz == 1 则建 1 个、乘 1）；",
        "2) cut_cnt == 1：若唯一的割点坍塌，该点双与外界断开，必须在其内部非割点中选 1 个建出口，方案数乘 (sz - 1)；",
        "3) cut_cnt >= 2：无论哪个点坍塌，总能从至少一个未坍塌的割点通往其他叶子点双的出口，无需建出口。多测务必清空全部数组！",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 1005;

int m, n;
vector<int> g[N];
int dfn[N], low[N], timer, stk[N], top;
bool is_cut[N], exist_v[N];
vector<vector<int>> vdcc;

void tarjan(int u, int root) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    if (u == root && g[u].empty()) {
        vdcc.push_back({u});
        return;
    }
    int child = 0;
    for (int v : g[u]) {
        if (!dfn[v]) {
            tarjan(v, root);
            low[u] = min(low[u], low[v]);
            if (low[v] >= dfn[u]) {
                child++;
                if (u != root || child >= 2) is_cut[u] = true;
                vdcc.emplace_back();
                while (true) {
                    int x = stk[top--];
                    vdcc.back().push_back(x);
                    if (x == v) break;
                }
                vdcc.back().push_back(u);
            }
        } else {
            low[u] = min(low[u], dfn[v]);
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int tc = 0;
    while (cin >> m && m != 0) {
        n = 0;
        for (int i = 0; i < N; ++i) {
            g[i].clear();
            dfn[i] = low[i] = 0;
            is_cut[i] = exist_v[i] = false;
        }
        timer = 0;
        vdcc.clear();
        for (int i = 0; i < m; ++i) {
            int u, v;
            cin >> u >> v;
            n = max(n, max(u, v));
            exist_v[u] = exist_v[v] = true;
            if (u == v) continue;
            g[u].push_back(v);
            g[v].push_back(u);
        }
        for (int i = 1; i <= n; ++i) {
            if (exist_v[i] && !dfn[i]) {
                top = 0;
                tarjan(i, i);
            }
        }
        int ans_cnt = 0;
        unsigned long long ans_ways = 1;
        for (const auto &comp : vdcc) {
            int cuts = 0;
            for (int x : comp) if (is_cut[x]) cuts++;
            int sz = (int)comp.size();
            if (cuts == 0) {
                if (sz == 1) {
                    ans_cnt += 1;
                } else {
                    ans_cnt += 2;
                    ans_ways *= 1ULL * sz * (sz - 1) / 2;
                }
            } else if (cuts == 1) {
                ans_cnt += 1;
                ans_ways *= 1ULL * (sz - 1);
            }
        }
        cout << "Case " << ++tc << ": " << ans_cnt << ' ' << ans_ways << '\n';
    }
    return 0;
}''',
    explain=[
        ("exist_v[u] = exist_v[v] = true", "记录实际出现的矿点编号，避免输入中跳号导致把未出现的点错算为孤立点"),
        ("if (cuts == 0) ... else if (cuts == 1) ...", "按点双中割点数量分 0 / 1 / >=2 三类直接乘出最少出口数与总方案数"),
    ],
    pitfalls=[
        "方案数可能超过 32 位甚至有符号 64 位上限，必须使用 unsigned long long。",
        "多组测试数据务必清空 g[]、dfn[]、low[]、is_cut[]、exist_v[]、vdcc 与 timer，且输出格式为 Case k: ans1 ans2。",
    ],
)

LESSONS = [LESSON(
    70, "Tarjan（二）：割点、桥与双连通分量（v-DCC / e-DCC）",
    "系统掌握无向图割点、点双（v-DCC）、桥与边双（e-DCC）的 Tarjan 实现、四处核心差异，以及重边自环与连通块防坑技巧。",
    80, ["割点", "桥", "点双", "边双"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki 割点和桥 / 双连通分量", "《算法竞赛进阶指南》无向图双连通分量章节"],
)]
