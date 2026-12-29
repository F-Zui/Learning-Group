# -*- coding: utf-8 -*-
"""第 67 节 · 欧拉图：欧拉路径与欧拉回路（Hierholzer）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "“一笔画”问题在图论中对应欧拉路径与欧拉回路：要求经过图中<b>每一条边恰好一次</b>（顶点可重复经过）。"
    "与遍历顶点的普通 DFS 不同，欧拉路径的核心难点在于既要快速判定存在性与起点，又要在遇到分支环时不走死胡同且在线性时间内完成删边与拼接。"
    "本节掌握有向图与无向图的度数充要判据、当前弧优化的 Hierholzer 算法，以及含重边和字典序最小要求下的完整工程写法。"
))
SEC.append(Q(
    "Hierholzer 的全部精髓只有两步：用当前弧边走边删确保每条边只扫一次，在无路可走回溯退栈时压入答案，最后逆序即得完整欧拉序。"
))

# ================================================================ 主题 1：有向图欧拉路径与 Hierholzer
SEC.append(INTRO(
    "欧拉图与 Hierholzer 算法：度数判据、当前弧删边与退栈逆序",
    what=[P(
        "通过图中每条边恰好一次的通路称为<b>欧拉路径</b>，若起点与终点重合则称为<b>欧拉回路</b>（含欧拉回路的图称欧拉图，仅含欧拉路径的图称半欧拉图）。"
        "<b>Hierholzer 算法</b>从合法起点出发做 DFS，每次沿当前弧指针 <code>cur[u]</code> 取走并删除一条出边；当某点所有出边均已走完、准备回溯退栈时，才将该点压入结果数组，最终将结果整体反转即为欧拉路径。"
    )],
    can=[L([
        "<b>线性求欧拉路径 / 回路</b>：配合当前弧指针 <code>cur[u]</code>，不排序时严格 O(n + m)；若要求字典序最小，先把各点邻接表升序排序，总时间 O(m log m)；",
        "<b>支持字符串/状态转移重构</b>：把转移规则建为有向边，即可 O(m log m) 还原合法词链、德布鲁因序列或一笔画方案。",
    ])],
    frame=[
        C(r'''// 有向图 Hierholzer 最小骨架（非递归显式栈，绝不爆栈）
vector<int> stk = {start}, ans;
while (!stk.empty()) {
    int u = stk.back();
    if (cur[u] < (int)adj[u].size()) {
        stk.push_back(adj[u][cur[u]++]); // 走边并移动当前弧（逻辑删边）
    } else {
        ans.push_back(u);                // 无出边可走，退栈时记录
        stk.pop_back();
    }
}
reverse(ans.begin(), ans.end());''', "有向图 Hierholzer 显式栈骨架"),
        DIAG("compare", cap="有向图 vs 无向图欧拉路径/回路充要条件（前提：所有有边点连通）",
             left=("有向图（比较入度 in 与出度 out）", [
                 "欧拉回路：所有点均满足 in[u] == out[u]",
                 "欧拉路径：恰有 1 点 out - in == 1（起点），恰有 1 点 in - out == 1（终点），其余 in == out",
                 "有回路求最小字典序：从最小非孤立点（常为 1）起",
             ]),
             right=("无向图（统计度数 deg 奇偶性）", [
                 "欧拉回路：所有点度数均为偶数（奇度点数 = 0）",
                 "欧拉路径：恰有 2 个奇度点（必为起终点），其余全偶度",
                 "有回路求最小字典序：从最小非孤立点起；有 2 奇点则从较小奇点起",
             ])),
        DIAG("stack", cap="Hierholzer 退栈压出欧拉序示意（图：1->2->3->1 环 + 1->4，从 1 先走 1->4 死胡同）",
             items=["1 (尚有 1->2)", "2 (尚有 2->3)", "3 (尚有 3->1)", "1 (退栈压入)", "4 (最先无路退栈)"],
             top=4, hl=[4], label="最先退栈",
             note="4 最先压入 ans=[4]，回溯到 1 后绕完环 1->2->3->1 依次压入 [4, 1, 3, 2, 1]，反转得正确路径 1->2->3->1->4"),
    ],
    cover="覆盖：欧拉图判据 / Hierholzer 骨架 / 退栈图解",
    think=[
        ("Hierholzer 算法为什么必须在无出边回溯退栈时才把点写入答案并最后反转，而不能在刚进入点 u 时就直接输出？",
         "结论：若刚进入点 u 就立刻输出，一旦先走到终点死胡同，剩下的分支环就会被接在终点后面导致路径断裂。理由：假设起点 1 有分支 1&rarr;4（终点）和环 1&rarr;2&rarr;3&rarr;1，先走 1&rarr;4 会立刻卡死在 4；在退栈时记录，4 会被压在结果最底部（反转后排在最后），回溯到 1 后继续把环 1&rarr;2&rarr;3&rarr;1 完整压在上面，反转后环自然插在 1 到 4 的前面形成连续欧拉序 1&rarr;2&rarr;3&rarr;1&rarr;4。常见错路：按普通 DFS 习惯在前序位置记录节点，样例带分叉环直接 WA。"),
    ],
))

SEC.append(DERIVE(
    "Hierholzer 的正确性与复杂度推导：为何绝不会漏边且严格线性",
    [P("问题：为什么退栈时一定能把所有分支环无缝嵌回主路？为什么只检查度数还不够、必须再核对一次连通性？")],
    [("① 残图度数守恒保证回溯点必能闭合剩余环",
      [P("从合法起点 S 出发不断沿未走边前进，只会停在终点 T（若为回路则 T = S），因为除 S、T 外每个点每消耗 1 条入边必还有至少 1 条未走出的出边。删去这条 S &leadsto; T 的初始路径后，残余子图中<b>每个点的入度都精确等于出度</b>（无向图则全为偶度），因此只要图连通，残余边必分解为若干闭合环且与已走路径相交。退栈经过交点时，算法会递归走完该闭合环并把其节点紧贴在交点之前写入，反转后正好嵌回主路。")],
      [P("验证：对上图 1&rarr;4 与环 1&rarr;2&rarr;3&rarr;1，走完 1&rarr;4 后残图恰剩 1&rarr;2&rarr;3&rarr;1（全点入度=出度=1），回退到交点 1 立刻闭合该环并拼出 1-2-3-1-4。")]),
     ("② 当前弧指针消除 O(m^2) 退化 + 边数校验一招判连通",
      [P("如果每次从头扫描 <code>adj[u]</code> 找未删除边，当某点挂有大量重边或自环时每次重扫都会耗费 O(deg(u))，总时间退化为 O(m&sup2;)。维护单调递增指针 <code>cur[u]</code> 后，每条边只被访问与删除各 1 次，DFS 阶段严格 O(n + m)。此外，如果图由两个不连通的欧拉回路组成，度数条件会全部通过，但从起点出发只能走完其中一个连通块——只需在结束时检查 <code>ans.size() == m + 1</code>，就能 O(1) 捕获所有非连通无解情况！")],
      [P("验证：若图是两个分离三元环 1-2-3-1 与 4-5-6-4（m=6），从 1 出发得 ans 长度仅 4 &ne; 7，立刻判定无解。")])],
    [P("结论：度数判据 + 当前弧删边 + <code>ans.size() == m + 1</code> 校验构成完整的欧拉路径求解闭环；总时间由邻接表排序主导为 O(m log m)（无需字典序时 O(n + m)）。")],
    cover="覆盖：残图守恒证明 / 当前弧 O(m) / 边数判连通",
    think=[
        ("只判断有向图“所有点的入度都等于出度”，能直接断定该图存在欧拉回路吗？请给出最小反例。",
         "结论：不能，必须额外满足所有有边的点属于同一个弱连通块（注意允许存在度为 0 的孤立点）。理由：最小反例是两个互不相连的二元环 1&harr;2 和 3&harr;4，4 个点的入度与出度全部等于 1，度数条件完美满足，但根本无法从环 {1,2} 跳到环 {3,4}，因此不存在欧拉回路。常见错路：只写完度数检查就直接输出 ans，忘了检查最终 ans.size() == m + 1，遇到多连通块数据直接 WA。"),
    ],
))

SEC.append(WALK(
    "有向图欧拉路径落地：字典序最小欧拉路径模板",
    [P('例题 · 【模板】欧拉路径 · <a href="https://www.luogu.com.cn/problem/P7771" target="_blank" rel="noopener">洛谷 P7771</a> <span class="badge diff">普及+/提高</span> —— 给定 n &le; 10&sup5; 点、m &le; 2 &times; 10&sup5; 边的有向图，求字典序最小的欧拉路径（若为欧拉回路则从 1 出发），不存在输出 <code>No</code>。')],
    [("① 度数判定起终点 + 邻接表升序排序",
      [C(r'''int start = 1, cnt_s = 0, cnt_t = 0;
for (int i = 1; i <= n; ++i) {
    if (out[i] - in[i] == 1) { start = i; ++cnt_s; }
    else if (in[i] - out[i] == 1) ++cnt_t;
    else if (in[i] != out[i]) { cout << "No\n"; return 0; }
}
if (!((cnt_s == 0 && cnt_t == 0) || (cnt_s == 1 && cnt_t == 1))) {
    cout << "No\n"; return 0;
}
for (int i = 1; i <= n; ++i) sort(adj[i].begin(), adj[i].end());''', "度数判定与排序"),
       DIAG("flow", cap="字典序最小欧拉路径标准执行流程", items=[
           "读入 m 条边，统计每个点的 in[u] 与 out[u]",
           {"q": "度数满足回路(0,0)或路径(1,1)？", "yes": "确定唯一合法起点 start", "no": "直接输出 No 结束"},
           {"c": "sort(adj[i].begin(), adj[i].end());", "t": "按目标编号升序排邻接表以保字典序最小"},
           {"c": "Hierholzer(start) + cur[u]++", "t": "显式栈当前弧遍历，退栈压入 ans"},
           {"q": "ans.size() == m + 1？", "yes": "反转 ans 并输出欧拉路径", "no": "有边不连通，输出 No"},
       ])],
      [P("只有 (cnt_s, cnt_t) 为 (0, 0) 或 (1, 1) 才合法；若全图是欧拉回路，应从编号最小的非孤立点（本题保证 1 有边故 start=1）出发。")]),
     ("② 显式栈当前弧 Hierholzer 与完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<vector<int>> adj(n + 1);
    vector<int> in(n + 1, 0), out(n + 1, 0);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        out[u]++;
        in[v]++;
    }

    int start = -1, cnt_s = 0, cnt_t = 0;
    for (int i = 1; i <= n; ++i) {
        if (out[i] - in[i] == 1) { start = i; ++cnt_s; }
        else if (in[i] - out[i] == 1) ++cnt_t;
        else if (in[i] != out[i]) { cout << "No\n"; return 0; }
    }
    if (!((cnt_s == 0 && cnt_t == 0) || (cnt_s == 1 && cnt_t == 1))) {
        cout << "No\n";
        return 0;
    }
    if (start == -1) {
        for (int i = 1; i <= n; ++i)
            if (out[i] > 0) { start = i; break; }
    }
    for (int i = 1; i <= n; ++i) sort(adj[i].begin(), adj[i].end());

    vector<int> cur(n + 1, 0), stk = {start}, ans;
    ans.reserve(m + 1);
    while (!stk.empty()) {
        int u = stk.back();
        if (cur[u] < (int)adj[u].size()) {
            stk.push_back(adj[u][cur[u]++]);
        } else {
            ans.push_back(u);
            stk.pop_back();
        }
    }
    if ((int)ans.size() != m + 1) {
        cout << "No\n";
        return 0;
    }
    reverse(ans.begin(), ans.end());
    for (int i = 0; i <= m; ++i)
        cout << ans[i] << (i == m ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("显式栈彻底避免 m = 2 &times; 10&sup5; 长链图在 Windows/局部环境下递归爆栈；总时间 O(m log m)，空间 O(n + m)。")])],
    [P("竞赛用法：求最小字典序欧拉路径只需两件事——① 邻接表按目标升序排；② 退栈压答案后反转。千万不要错排成降序。")],
    cover="覆盖：洛谷 P7771 / 有向图欧拉路径",
    tags=["模型：有向图 Hierholzer", "O(m log m)", "坑：递归爆栈与连通性"],
    think=[
        ("在最小字典序欧拉路径中，如果邻接表按升序排好后，某点 u 同时能走向终点 t 和一个环 c，且 t &lt; c，算法先访问了 t 会不会导致最终字典序不是最小？",
         "结论：不会，最终反转后的结果依然严格是字典序最小！理由：走往终点 t 的路径最终只能被放在整条欧拉路径的末尾（因为走向 t 后无路可回，必须先走完 u 上的所有环再离开 u 去 t）；在 Hierholzer 里先探出 u&rarr;t 会让 t 最先退栈压进 ans 底部，反转后恰落在末尾，而接下来从 u 走的环按升序选取了最小的 c 放在前面，因此这正是唯一的字典序最优合法安排。常见错路：误以为先探出较小的 t 就会让 t 排在最终序列最前面，于是错把邻接表改成降序排序。"),
    ],
))

# ================================================================ 主题 2：无向图欧拉路径与成对删边
SEC.append(INTRO(
    "无向图欧拉路径：双向边成对删除与重边处理",
    what=[P(
        "无向图中一条边 (u, v) 会同时存放在 u 和 v 的邻接表里。走过 u &rarr; v 后，必须把反向的 v &rarr; u 一并标记为已使用，否则从 v 出发会原路踩回同一条边。"
        "给每条输入的无向边分配唯一编号 <code>id</code>，配合全局数组 <code>used[id]</code> 和当前弧 <code>cur[u]</code>，即可在含重边、自环的任意无向图上保持 O(m log m) 复杂度。"
    )],
    can=[L([
        "<b>支持重边与自环的无向图欧拉路径</b>：每条无向边独立编号，重边拥有不同 <code>id</code> 互不干扰；",
        "<b>自动兼容离散编号与非连续端点</b>：统计度数时记录出现过的最小编号点与奇度点，起点选择无遗漏。",
    ])],
    frame=[
        C(r'''// 无向图成对删边 + 当前弧骨架
while (!stk.empty()) {
    int u = stk.back();
    int &i = cur[u];
    while (i < (int)adj[u].size() && used[adj[u][i].second]) ++i;
    if (i < (int)adj[u].size()) {
        auto [v, id] = adj[u][i++];
        used[id] = 1;
        stk.push_back(v);
    } else {
        ans.push_back(u);
        stk.pop_back();
    }
}''', "无向图 Hierholzer 骨架"),
        T(["无向图删边方式", "时间复杂度与适用范围"], [
            ["邻接矩阵 g[u][v]--", "O(n&sup2;)，仅适合点数极小（n &le; 500）且方便按编号从小到大枚举的题"],
            ["邻接表 + used[id] + cur[u]", "O(m log m)，通吃 n, m &le; 2 &times; 10&sup5; 且天然支持重边与自环，竞赛通用模板"],
        ]),
    ],
    cover="覆盖：无向图成对删边 / 重边处理",
    think=[
        ("无向图求欧拉路径时，为什么不能像有向图那样只靠 cur[u]++ 而省掉 used[edge_id] 数组？",
         "结论：省掉 used[edge_id] 会导致同一条无向边被从 u&rarr;v 和 v&rarr;u 正反各走一次，直接破坏“每条边恰好走一次”的约束。理由：有向边只存在于起点 u 的邻接表中，cur[u]++ 就把这条边彻底消费掉了；而无向边在 u 和 v 的邻接表里各存了一份副本，移动 cur[u] 只能跳过 u 侧的副本，v 侧的副本依然停留在 adj[v] 中，必须借助共享的 used[id] 标记让 v 侧在扫到该边时跳过。常见错路：直接套用有向图模板跑无向图导致输出长度翻倍或死循环。"),
    ],
))

SEC.append(WALK(
    "用法 · 无向图含重边欧拉路径落地：骑马修栅栏",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2731" target="_blank" rel="noopener">洛谷 P2731 [USACO3.3] 骑马修栅栏 Riding the Fences</a> <span class="badge diff">普及+/提高</span> —— （英文原题简明题意）给定 F &le; 1024 条无向边（端点编号 1 ~ 500，<b>允许重边</b>，保证存在欧拉路径），求节点编号字典序最小的欧拉路径，按行输出 F + 1 个点。')],
    [("① 边编号建图与选定字典序最小起点",
      [C(r'''for (int i = 0; i < F; ++i) {
    int u, v;
    cin >> u >> v;
    adj[u].push_back({v, i});
    adj[v].push_back({u, i});
    deg[u]++; deg[v]++;
}
int start = 0;
for (int i = 1; i <= 500; ++i)
    if (deg[i] & 1) { start = i; break; }
if (start == 0) {
    for (int i = 1; i <= 500; ++i)
        if (deg[i] > 0) { start = i; break; }
}''', "边编号与起点选择")],
      [P("注意本题点编号未必包含 1！无奇度点时必须找“度数大于 0 的最小编号点”作为起点，直接硬写 <code>start = 1</code> 会在 1 号点孤立的数据上 WA。")]),
     ("② 无向图当前弧 Hierholzer 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int F;
    cin >> F;
    const int MAXN = 505;
    vector<vector<pair<int, int>>> adj(MAXN);
    vector<int> deg(MAXN, 0);
    for (int i = 0; i < F; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back({v, i});
        adj[v].push_back({u, i});
        deg[u]++;
        deg[v]++;
    }

    int start = 0;
    for (int i = 1; i < MAXN; ++i)
        if (deg[i] & 1) { start = i; break; }
    if (start == 0) {
        for (int i = 1; i < MAXN; ++i)
            if (deg[i] > 0) { start = i; break; }
    }
    for (int i = 1; i < MAXN; ++i) sort(adj[i].begin(), adj[i].end());

    vector<int> cur(MAXN, 0), used(F, 0), stk = {start}, ans;
    while (!stk.empty()) {
        int u = stk.back();
        int &i = cur[u];
        while (i < (int)adj[u].size() && used[adj[u][i].second]) ++i;
        if (i < (int)adj[u].size()) {
            auto [v, id] = adj[u][i++];
            used[id] = 1;
            stk.push_back(v);
        } else {
            ans.push_back(u);
            stk.pop_back();
        }
    }
    reverse(ans.begin(), ans.end());
    for (int x : ans) cout << x << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("即使两点间有多条重边，不同重边拥有各自独立的 <code>id</code>，<code>used[id]</code> 会精准消费每一条边。")])],
    [P("竞赛用法：无向图一律用 <code>pair&lt;int, int&gt; = {to, edge_id}</code> + <code>used[edge_id]</code> + 当前弧 <code>cur[u]</code>，一套代码通吃简单图、重边图和自环图。")],
    cover="覆盖：无向图欧拉路径 / 洛谷 P2731",
    tags=["模型：无向图 Hierholzer", "O(F log F)", "坑：最小非孤立起点与重边"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（忘了跳过孤立点选起点）：</b>全偶度（或全点 in==out）求最小字典序欧拉回路时，起点必须是<b>度数大于 0 的最小编号点</b>，绝不能默认 1 号点一定有边。",
    "<b>错 2（不写当前弧指针导致 TLE）：</b>无向图若每次从头遍历 <code>adj[u]</code> 找 <code>!used[id]</code>，重边或大度数点直接把复杂度拖成 O(m&sup2;)；务必加 <code>int &amp;i = cur[u]</code>。",
    "<b>错 3（只判度数不判连通性）：</b>两个分离的欧拉回路完美满足度数条件但无解，结束时必须核对 <code>ans.size() == m + 1</code>（边序版本则核对 <code>ans.size() == m</code>）。",
    "<b>错 4（大数据用递归爆栈）：</b>当 m &le; 2 &times; 10&sup5; 且图退化成单链时，递归深度达到 2 &times; 10&sup5; 极易在默认栈小的平台上 RE，直接背显式栈版本一劳永逸。",
]))

SEC.append(REPRO(
    "分别默写“有向图显式栈 Hierholzer”和“无向图 used[id] + 当前弧 Hierholzer”，构造一张含重边、自环和 1 个孤立点的混合图验证输出。",
    "把一条边改成边序记录（如挑战 2 的单词边），练习在退栈时压入“进入当前点的那条边编号”而非点编号。",
))

M = MATH("数学补给：握手定理与奇度点必为偶数个", [
    P("无向图中所有顶点的度数之和等于边数的两倍：<code>&sum; deg(u) = 2m</code>（握手定理）。因为总和是偶数，所以任意无向图中<b>奇度顶点的个数必为偶数</b>，绝不可能出现恰有 1 个或 3 个奇度点的图。"),
    P("若一个连通无向图有 2k（k &ge; 1）个奇度顶点，最少需要 k 笔（即 k 条边不重复路径）才能画完所有边：等价于在任意 k - 1 对奇度点之间补 k - 1 条虚边后跑出欧拉路径，再删去这 k - 1 条虚边即可裂成 k 段。"),
])

CHECK = [
    "能准确说出有向图和无向图存在欧拉路径、欧拉回路的全部充要条件（含连通性）。",
    "能独立写出带当前弧指针的显式栈 Hierholzer（有向图与无向图双版本），并解释为什么退栈逆序后字典序依然最小。",
    "遇到“把字符串/字母对首尾拼接且每项恰用一次”的模型时，能立刻把对象建模成边、端点字符建模成点。",
]

CH1 = CH(
    "无序字母对", "P1341", "普及+/提高", "https://www.luogu.com.cn/problem/P1341",
    [P("给定 n 个互不相同的无序字母对（字符为大小写英文字母 A-Z、a-z），构造一个长为 n + 1 的字符串，使每个无序字母对都作为相邻字符恰出现一次，要求字典序最小（按 ASCII 比较，大写字母小于小写字母）；无解输出 <code>No Solution</code>。")],
    sample="输入：\n4\naZ\ntZ\nXt\naX\n\n输出：\nXaZtX",
    hint=[
        "把 52 个字母看作点（直接用 ASCII 码 0..127 省去映射），每个字母对看作一条无向边。",
        "求无向图最小字典序欧拉路径，最后务必检验 ans.size() == n + 1 防止字母分成两个不连通块。",
    ],
    idea=[
        "每个字母对 (c1, c2) 在 ASCII 编号图上连无向边 (c1, c2) 并分配边编号 i，统计每个字符的度数 deg[c]。",
        "统计奇度字符数 odd：若 odd != 0 且 odd != 2 直接输出 No Solution；起点取最小奇度字符（odd==2）或最小非孤立字符（odd==0）。",
        "邻接表按目标 ASCII 升序排序，跑无向图 Hierholzer；若最终点数 != n + 1 输出 No Solution，否则反转输出字符串。复杂度 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<vector<pair<int, int>>> adj(128);
    vector<int> deg(128, 0);
    for (int i = 0; i < n; ++i) {
        string s;
        cin >> s;
        int u = (unsigned char)s[0], v = (unsigned char)s[1];
        adj[u].push_back({v, i});
        adj[v].push_back({u, i});
        deg[u]++;
        deg[v]++;
    }

    int odd = 0, start = -1;
    for (int c = 0; c < 128; ++c) {
        if (deg[c] & 1) {
            ++odd;
            if (start == -1) start = c;
        }
    }
    if (odd != 0 && odd != 2) {
        cout << "No Solution\n";
        return 0;
    }
    if (start == -1) {
        for (int c = 0; c < 128; ++c)
            if (deg[c] > 0) { start = c; break; }
    }
    for (int c = 0; c < 128; ++c) sort(adj[c].begin(), adj[c].end());

    vector<int> cur(128, 0), used(n, 0), stk = {start};
    string ans;
    while (!stk.empty()) {
        int u = stk.back();
        int &i = cur[u];
        while (i < (int)adj[u].size() && used[adj[u][i].second]) ++i;
        if (i < (int)adj[u].size()) {
            auto [v, id] = adj[u][i++];
            used[id] = 1;
            stk.push_back(v);
        } else {
            ans.push_back((char)u);
            stk.pop_back();
        }
    }
    if ((int)ans.size() != n + 1) {
        cout << "No Solution\n";
        return 0;
    }
    reverse(ans.begin(), ans.end());
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("int u = (unsigned char)s[0], v = (unsigned char)s[1];", "直接拿 ASCII 码作点号，自然满足 'A'..'Z' &lt; 'a'..'z' 的字典序"),
        ("if ((int)ans.size() != n + 1)", "处理两个分离字母圈的不连通无解数据，不能省略"),
    ],
    pitfalls=[
        "忘记字母对中可能出现相同字符（如 aa，即自环），使用 used[id] 仍需保证自环只加一次到 used 但 deg 加 2（上述写法中 adj[u] 存入两次同一 id，走一次标记 used[id]=1 后另一副本自动跳过，完全正确！）。",
        "漏掉奇度点数既非 0 也非 2 或图不连通时的 No Solution 判定。",
    ],
)

CH2 = CH(
    "词链", "P1127", "提高+/省选-", "https://www.luogu.com.cn/problem/P1127",
    [P("给定 n &le; 1000 个小写英文单词（可能存在重复单词），要求用全部 n 个单词首尾相接（前词尾字母等于后词首字母）拼成词链，词间用 <code>.</code> 连接。输出字典序最小的合法词链，无解输出 <code>***</code>。")],
    sample="输入：\n6\naloha\narachnid\ndog\ngopher\nrat\ntiger\n\n输出：\naloha.arachnid.dog.gopher.rat.tiger",
    hint=[
        "把 26 个小写字母看作顶点，每个单词 w 看作一条从首字母指向尾字母的有向边。",
        "为了拼出整体字典序最小的词链，把所有单词按字符串字典序排好序再建图，Hierholzer 退栈时记录的是“经过的边（单词）”而不是点！",
    ],
    idea=[
        "先将全部 n 个单词按字典序升序排序；第 i 个单词建为从 u = w[i].front() - 'a' 到 v = w[i].back() - 'a' 的有向边，记录 (v, i)，同时维护各字母的 in[v] 和 out[u]。",
        "检查 26 个字母的有向图欧拉路径度数条件：若存在唯一 out[c] - in[c] == 1 则起点固定为 c；若全为回路，则起点取字典序最小单词的首字母（即 w[0][0] - 'a'）。",
        "在栈中同时保存 (当前字母 u, 进入 u 所用的单词编号 edge_id)，当 u 无出边退栈时把 edge_id（非 -1）压入答案；若最终边数 != n 输出 ***，否则反转答案用 '.' 连接输出。时间 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<string> words(n);
    for (int i = 0; i < n; ++i) cin >> words[i];
    sort(words.begin(), words.end());

    vector<vector<pair<int, int>>> adj(26);
    vector<int> in(26, 0), out(26, 0);
    for (int i = 0; i < n; ++i) {
        int u = words[i].front() - 'a';
        int v = words[i].back() - 'a';
        adj[u].push_back({v, i});
        out[u]++;
        in[v]++;
    }

    int start = -1, cnt_s = 0, cnt_t = 0;
    for (int c = 0; c < 26; ++c) {
        if (out[c] - in[c] == 1) { start = c; ++cnt_s; }
        else if (in[c] - out[c] == 1) ++cnt_t;
        else if (in[c] != out[c]) { cout << "***\n"; return 0; }
    }
    if (!((cnt_s == 0 && cnt_t == 0) || (cnt_s == 1 && cnt_t == 1))) {
        cout << "***\n";
        return 0;
    }
    if (start == -1) start = words[0].front() - 'a';

    vector<int> cur(26, 0), ans;
    vector<pair<int, int>> stk = {{start, -1}};
    while (!stk.empty()) {
        int u = stk.back().first;
        if (cur[u] < (int)adj[u].size()) {
            auto [v, id] = adj[u][cur[u]++];
            stk.push_back({v, id});
        } else {
            int id = stk.back().second;
            stk.pop_back();
            if (id != -1) ans.push_back(id);
        }
    }
    if ((int)ans.size() != n) {
        cout << "***\n";
        return 0;
    }
    reverse(ans.begin(), ans.end());
    for (int i = 0; i < n; ++i) {
        if (i) cout << '.';
        cout << words[ans[i]];
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("sort(words.begin(), words.end());", "先对单词排序再顺次插边，每个字母的出边天然按完整单词字典序升序排列"),
        ("vector<pair<int, int>> stk = {{start, -1}};", "显式栈同时记录点 u 与入边单词 id，退栈时收集边序列即可直接还原词链"),
    ],
    pitfalls=[
        "只按尾字母排序而不是按完整单词字符串排序，当两个单词首尾字母相同时会选错字典序（如 ab 和 az 都是 a&rarr;b/z，或 aba 与 aca 都是 a&rarr;a）。",
        "存在欧拉回路时起点必须是字典序最小单词的首字母（也就是最小的有出边字母），别错写成 0（'a' 未必出现）。",
    ],
)

LESSONS = [LESSON(
    67, "欧拉图：欧拉路径与欧拉回路（Hierholzer）",
    "掌握有向图与无向图欧拉路径/回路的充要条件、当前弧显式栈 Hierholzer，以及无向图成对删边与边序重构建模。",
    70, ["欧拉路径", "欧拉回路", "Hierholzer"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 欧拉图", "《算法竞赛进阶指南》欧拉路与 Hierholzer 算法"],
)]
