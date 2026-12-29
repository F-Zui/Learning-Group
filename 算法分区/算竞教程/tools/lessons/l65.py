# -*- coding: utf-8 -*-
"""第 65 节 · 差分约束系统"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "许多看似纯粹的不等式求解、区间选点或相对大小约束问题，一旦把每条二元一次不等式改写成 <code>x_v &le; x_u + w</code>，就与最短路松弛结束后的三角不等式 <code>dist[v] &le; dist[u] + w</code> 完全重合。"
    "本节系统建立差分约束系统的图论转换表，讲清“超级源点判可行性、最短路求最大值、最长路求最小值”的对偶规律，以及区间前缀和建模与零权环防卡策略。"
))
SEC.append(Q(
    "差分约束的本质只有一句话：每一条不等式都是一条有向松弛边，负环（或正环）就是不等式组里的代数矛盾。"
))

# ================================================================ 主题 1：差分约束与最短路建模
SEC.append(INTRO(
    "差分约束系统：把不等式组翻译成有向图最短路",
    what=[P(
        "差分约束系统是由 n 个变量 x<sub>1</sub>, ..., x<sub>n</sub> 与 m 条形如 <code>x_v - x_u &le; w</code> 的不等式组成的系统。"
        "将不等式移项为 <code>x_v &le; x_u + w</code> 后，从点 u 向点 v 连一条权为 w 的有向边；再引入超级源点 0 向每个变量点连权为 0 的边（等价于附加约束 <code>x_i &le; x_0 + 0</code>），求一次单源最短路即可同时完成判解与构造。"
    )],
    can=[L([
        "<b>判定可行性与构造特解</b>：用 SPFA 跑单源最短路（最坏 O(nm)），无负环则 <code>x_i = dist[i]</code> 为合法解，有负环则无解；",
        "<b>求解变量差值的极值</b>：固定 <code>x_s = 0</code> 跑最短路给出 <code>x_t - x_s</code> 的最大可能值，跑最长路给出最小可能值。",
    ])],
    frame=[
        C(r'''// 最短路模型：所有约束统一整理为 x_v - x_u <= w，连边 u -> v 权 w
void add_le(int u, int v, int w) { adj[u].push_back({v, w}); } // x_v <= x_u + w
// 超级源 0 -> i (权 0)，保证所有连通块都能被 SPFA 覆盖
for (int i = 1; i <= n; ++i) add_le(0, i, 0);''', "差分约束最短路建边骨架"),
        T(["常见约束（默认整数变量）", "等价转化为 x_v &le; x_u + w", "最短路模型连边"], [
            ["x_v - x_u &le; w", "x_v &le; x_u + w", "u &rarr; v，权 w"],
            ["x_v - x_u &lt; w", "x_v &le; x_u + (w - 1)", "u &rarr; v，权 w - 1"],
            ["x_v - x_u &ge; w", "x_u &le; x_v + (-w)", "v &rarr; u，权 -w"],
            ["x_v - x_u &gt; w", "x_u &le; x_v + (-w - 1)", "v &rarr; u，权 -w - 1"],
            ["x_v = x_u", "x_v &le; x_u + 0 且 x_u &le; x_v + 0", "u &harr; v，双向权 0"],
            ["x_v &le; c（绝对界）", "x_v &le; x_0 + c", "0 &rarr; v，权 c"],
        ]),
        DIAG("steps", cap="差分约束系统标准求解四步法", items=[
            "统一改写为 x_v <= x_u + w（或 >=）",
            "每条不等式建有向边 u -> v (权 w)",
            "加超级源 0 连边 0 -> i (权 0)",
            "跑 SPFA 判负环并输出 dist[1..n]",
        ]),
    ],
    cover="覆盖：不等式转边表 / 超级源点 / 求解框架",
    think=[
        ("求一组可行解时，为什么必须引入超级源点 0 向每个点连权 0 的边，而不能直接从 1 号点跑 SPFA？",
         "结论：若不引入超级源点，1 号点无法到达的连通块里的不等式与负环都会被完全忽略，导致把无解误判为有解。理由：差分约束对应的有向图通常不连通，且可能存在入度为 0 的强连通分量或独立矛盾子组；超级源点 0 连向所有点相当于人为加上合法约束 x_i &le; 0，既不缩小原解空间的存在性（因为原解全体平移仍是解），又保证整张图全部落入 SPFA 的搜索范围。常见错路：只从 1 号点入队，漏掉孤立负环。"),
    ],
))

SEC.append(DERIVE(
    "差分约束定理推导：为什么“无负环”充要于“有解”且最短路给最大值",
    [P("问题：图上的“负权环”和代数上的“不等式无解”为什么是完全同一件事？为什么求最大值要跑最短路而不是最长路？")],
    [("① 必要性（存在负环必无解）",
      [P("假设图中存在负环 v<sub>0</sub> &rarr; v<sub>1</sub> &rarr; ... &rarr; v<sub>k</sub> = v<sub>0</sub>，其边权和 W &lt; 0。把环上 k 条边对应的不等式 <code>x_{v_{i+1}} - x_{v_i} &le; w_i</code> 全部相加，左侧变量首尾相消恰好为 0，右侧为 W &lt; 0，推出 <code>0 &le; W &lt; 0</code> 这一不可能成立的矛盾。")],
      [P("验证：若 x_2 - x_1 &le; 1、x_3 - x_2 &le; 1、x_1 - x_3 &le; -3，三式相加得 0 &le; -1，无解；对应图上 1 &rarr; 2(1) &rarr; 3(1) &rarr; 1(-3) 恰好是总权 -1 的负环。")]),
     ("② 充分性（无负环必有解）",
      [P("加超级源 0 后若无负环，则每个点都有有限最短路 <code>dist[i]</code>。SPFA 结束时任何一条边 (u, v, w) 都已无法继续松弛，即必满足 <code>dist[v] &le; dist[u] + w</code>，令 <code>x_i = dist[i]</code> 就同时满足全部 m 条不等式。")],
      [P("验证：上面的环把最后一条改成 x_1 - x_3 &le; -2（环权 0），超级源跑出 dist = [0, -2, -1, 0]，代入三条约束分别得 1 &le; 1、1 &le; 1、-2 &le; -2，全部成立。")]),
     ("③ 极值方向（为什么求最大跑最短路）",
      [P("对任意从 s 到 t 的路径，把沿途不等式相加得 <code>x_t - x_s &le; 路径总权</code>。这个上界对<b>所有</b> s 到 t 的路径同时成立，因此 <code>x_t - x_s</code> 必须小于等于所有路径权和的<b>最小值</b>，也就是 <code>dist_min(s, t)</code>。由于最短路本身给出合法解并能取到等号，最大值恰好等于最短路长度。")],
      [P("验证：若 x_t - x_s &le; 5 且 x_t - x_s &le; 3，两条路同时约束下最大只能取 min(5, 3) = 3，正是两条路径中的较短者。")])],
    [P("结论：差分约束系统有解 &hArr; 对应图无负环；若问 <code>x_t - x_s</code> 的最大值，用 &le; 建图跑最短路；若问最小值，用 &ge; 建图跑最长路。")],
    cover="覆盖：无解充要证明 / 极值方向推导",
    think=[
        ("如果 (x_1, x_2, ..., x_n) 是差分约束系统的一组解，把每个变量同时加上任意常数 C 得到 (x_1 + C, ..., x_n + C)，它一定还是合法解吗？",
         "结论：当且仅当系统只包含相对差分约束 x_v - x_u &le; w 时，全体平移 C 一定仍是合法解；若包含绝对约束如 x_i &ge; 1，则平移受限于常数边界。理由：相对约束里 (x_v + C) - (x_u + C) = x_v - x_u，常数 C 精确抵消；这也是为什么添加超级源 0 并人为强制 x_i &le; 0 不会破坏纯差分约束的可行性——只要原系统有任意一组解，把所有变量减去 max(x_i) 就能平移到满足 x_i &le; 0。常见错路：在有绝对下界 x_i &ge; 1 的题里把 x_0 误当成自由变量乱平移。"),
    ],
))

SEC.append(WALK(
    "差分约束落地：模板判无解与构造一组可行解",
    [P('例题 · 【模板】差分约束 · <a href="https://www.luogu.com.cn/problem/P5960" target="_blank" rel="noopener">洛谷 P5960</a> <span class="badge diff">普及+/提高</span> —— 给定 n, m &le; 5000，包含 m 条不等式 x<sub>c</sub> - x<sub>c&apos;</sub> &le; y（|y| &le; 10&sup4;）。有解输出任意一组 x<sub>1..n</sub>，无解输出 NO。')],
    [("① 不等式转边与等价的“全点初始入队”技巧",
      [C(r'''for (int i = 0; i < m; ++i) {
    int c1, c2, y;
    cin >> c1 >> c2 >> y;
    // x[c1] - x[c2] <= y  ==>  x[c1] <= x[c2] + y  ==>  c2 -> c1 权 y
    adj[c2].push_back({c1, y});
}
// 等价于超级源 0 -> i (权 0) 展开一层：所有点 dist[i]=0 全部入队
vector<int> dist(n + 1, 0), cnt(n + 1, 0), inQ(n + 1, 1);
deque<int> q;
for (int i = 1; i <= n; ++i) q.push_back(i);''', "建边与初始队列")],
      [P("<code>x[c1] &le; x[c2] + y</code> 的起点是减数 <code>c2</code>、终点是被减数 <code>c1</code>，方向一旦建反结果完全错误；全点置 0 入队省去显式 0 号点，判负环阈值直接是 <code>cnt[v] &gt;= n</code>。")]),
     ("② SPFA 判负环流程与解提取",
      [C(r'''while (!q.empty()) {
    int u = q.front(); q.pop_front(); inQ[u] = 0;
    for (auto [v, w] : adj[u]) {
        if (dist[u] + w < dist[v]) {
            dist[v] = dist[u] + w;
            cnt[v] = cnt[u] + 1;
            if (cnt[v] >= n) { cout << "NO\n"; return 0; }
            if (!inQ[v]) {
                inQ[v] = 1;
                if (!q.empty() && dist[v] < dist[q.front()]) q.push_front(v);
                else q.push_back(v);
            }
        }
    }
}''', "SPFA 求解主循环"),
       DIAG("flow", cap="差分约束判无解与求极值执行流程", items=[
           "将全部不等式统一整理为 x_v <= x_u + w",
           {"c": "adj[u].push_back({v, w});", "t": "按“减数 -> 被减数”建有向边"},
           "所有变量 dist[i]=0 全部入队（或单源固定 x_s=0 求极值）",
           {"q": "松弛中出现 cnt[v] >= n？", "yes": "存在负环，不等式组矛盾，输出 NO", "no": "队列清空，输出 dist[1..n]"},
       ])],
      [P("配合 SLF 双端队列在稀疏和稠密不等式图上都能显著减少无效松弛。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n + 1);
    for (int i = 0; i < m; ++i) {
        int c1, c2, y;
        cin >> c1 >> c2 >> y;
        adj[c2].push_back({c1, y});
    }
    vector<int> dist(n + 1, 0), cnt(n + 1, 0), inQ(n + 1, 1);
    deque<int> q;
    for (int i = 1; i <= n; ++i) q.push_back(i);

    while (!q.empty()) {
        int u = q.front();
        q.pop_front();
        inQ[u] = 0;
        for (auto [v, w] : adj[u]) {
            if (dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                cnt[v] = cnt[u] + 1;
                if (cnt[v] >= n) {
                    cout << "NO\n";
                    return 0;
                }
                if (!inQ[v]) {
                    inQ[v] = 1;
                    if (!q.empty() && dist[v] < dist[q.front()]) q.push_front(v);
                    else q.push_back(v);
                }
            }
        }
    }
    for (int i = 1; i <= n; ++i)
        cout << dist[i] << (i == n ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间最坏 O(nm) &le; 2.5 &times; 10&sup7;，空间 O(n + m)，输出满足全部约束且均 &le; 0 的一组整数解。")])],
    [P("竞赛用法：建边口诀“看准松弛式 <code>dist[v] &le; dist[u] + w</code>，移项后右边点指向左边点”。")],
    cover="覆盖：洛谷 P5960 / 差分约束模板",
    tags=["模型：差分约束最短路", "O(nm)", "坑：建边方向搞反"],
    think=[
        ("如果把 x_c1 - x_c2 &le; y 误建成 c1 &rarr; c2 权 y，求出来的 dist[] 实际满足的是哪条不等式？",
         "结论：实际满足的是 x_c2 - x_c1 &le; y，与原约束完全反向，等价于把变量全部取相反数。理由：有向边 u &rarr; v 权 w 在最短路结束时强制成立的是 dist[v] &le; dist[u] + w，因此箭头起点永远在不等号右侧（减数），箭头终点永远在不等号左侧（被减数）。常见错路：按读入顺序顺手写 adj[c1].push_back({c2, y}) 导致全部样例错位。"),
    ],
))

# ================================================================ 主题 2：前缀和建模与最长路求最小值
SEC.append(INTRO(
    "区间选点与前缀和差分约束：用最长路求最小总和",
    what=[P(
        "有一类经典题并不直接给两个变量之差，而是给“区间 [l, r] 内至少（或至多）选 c 个元素”，要求全局选出的总数最小（或最大）。"
        "设前缀和 <code>S[i]</code> 为前 i 个位置选中的总数，则区间和直接化为两个前缀和之差 <code>S[r] - S[l - 1] &ge; c</code>，立刻落入差分约束框架。"
    )],
    can=[L([
        "<b>求最小总和（最长路模型）</b>：全部写成 <code>x_v &ge; x_u + w</code> 连边 u &rarr; v 权 w，初始化 <code>dist = -INF</code>、<code>dist[0] = 0</code>，用 SPFA 求最长路得 <code>S[n]</code> 最小值；",
        "<b>支持带上下界的区间计数</b>：若每个位置最多选 k 个、最少选 0 个，只需补上相邻约束 <code>0 &le; S[i] - S[i - 1] &le; k</code> 即可无遗漏建模。",
    ])],
    frame=[
        C(r'''// 最长路模型：统一整理为 x_v >= x_u + w，连边 u -> v 权 w
// 区间 [l, r] 至少选 c 个：S[r] >= S[l-1] + c
adj[l - 1].push_back({r, c});
// 相邻格 0 <= S[i] - S[i-1] <= 1
adj[i - 1].push_back({i, 0});   // S[i] >= S[i-1] + 0
adj[i].push_back({i - 1, -1});  // S[i-1] >= S[i] - 1''', "区间前缀和最长路建图"),
        DIAG("compare", cap="差分约束两套建模方向对照",
             left=("求最大值：最短路模型", [
                 "统一写成 x_v <= x_u + w，连 u -> v (权 w)",
                 "松弛：if (dist[u] + w < dist[v])",
                 "判无解：检测负权环（cnt[v] >= n）",
             ]),
             right=("求最小值：最长路模型", [
                 "统一写成 x_v >= x_u + w，连 u -> v (权 w)",
                 "松弛：if (dist[u] + w > dist[v])",
                 "判无解：检测正权环（cnt[v] >= n）",
             ])),
    ],
    cover="覆盖：前缀和差分约束 / 最短路与最长路对照",
))

SEC.append(DERIVE(
    "前缀和建模的隐含约束：为什么相邻边 0 &le; S[i] - S[i-1] &le; 1 缺一不可",
    [P("问题：只把题目给的 m 条区间约束 <code>S[r] - S[l-1] &ge; c</code> 连上边，为什么跑出来的 <code>S[n]</code> 常常比真实答案小、甚至根本走不到 n？")],
    [("① 隐含条件 1：每个位置的选数非负且有上限",
      [P("前缀和是由 0/1 变量 a<sub>i</sub> 累加得到的：<code>a_i = S[i] - S[i - 1] &isin; {0, 1}</code>。若缺少 <code>S[i] - S[i - 1] &ge; 0</code>，前缀和可能倒退（相当于允许选负数棵树）；若缺少 <code>S[i] - S[i - 1] &le; 1</code>，同一位置可能被放入多棵树来同时满足多个重叠区间。")],
      [P("验证：区间 [1, 2] 至少种 2 棵、区间 [2, 3] 至少种 2 棵。若漏建 S[i] - S[i-1] &le; 1，算法可令 S=[0, 0, 2, 2]（即在位置 2 种 2 棵）得出假答案 2；补全约束后 S[2] - S[1] &le; 1 迫使位置 1、2、3 各种 1 棵，正确得出 3。")]),
     ("② 隐含条件 2：相邻 0 权链天然保证全图从 0 可达",
      [P("由于对每个 i = 1..n 都有边 <code>i - 1 &rarr; i</code>（权 0），从 0 号点沿这条 0 权链一定能到达 1..n 中的每一个点！因此在区间前缀和问题里，直接以 0 为单源（<code>dist[0] = 0</code>，其余 <code>-INF</code>）跑最长路，就能保证全图连通并准确求出 <code>S[n] - S[0]</code> 的最小值。")],
      [P("验证：即使某个区间完全没有被建议覆盖，0 &rarr; 1 &rarr; ... &rarr; n 的 0 权边也会把之前的最小树数原封不动传递到终点 n。")])],
    [P("结论：凡是用前缀和 S[i] 建模的区间差分约束，永远记得画齐三组边：区间约束边、非负前向边 <code>i-1 &rarr; i</code>、上限回向边 <code>i &rarr; i-1</code>。")],
    cover="覆盖：前缀和隐含边界 / 连通性保证",
    think=[
        ("区间种树问题里，如果只要求“求最小总树数”，把 0 号点作为唯一源点（dist[0]=0，其余 -INF）跑最长路，会不会漏掉某些不在建议里的点？",
         "结论：不会漏掉任何点，因为 0 &rarr; 1 &rarr; 2 &rarr; ... &rarr; n 这条相邻前向链已经让所有 1..n 点都从 0 可达。理由：每条相邻约束 S[i] &ge; S[i-1] + 0 都生成一条权为 0 的有向边 (i-1, i)，所以 0 号点天然充当了整张图的超级源点，且固定 S[0] = 0 后 dist[n] 直接等于 S[n] - S[0] 的最小可能值。常见错路：画蛇添足把所有 dist[i] 都设成 0 或忘了建相邻链导致 dist[n] 停在 -INF。"),
    ],
))

SEC.append(WALK(
    "用法 · 前缀和差分约束落地：区间最少种树数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1250" target="_blank" rel="noopener">洛谷 P1250 种树</a> <span class="badge diff">普及+/提高</span> —— 道路有 n &le; 3 &times; 10&sup4; 个位置（每格最多 1 棵树），给 h &le; 5000 条建议 (b, e, t) 要求闭区间 [b, e] 至少种 t 棵树，求最少种树总数。')],
    [("① 建立前缀和三类边",
      [C(r'''for (int i = 0; i < h; ++i) {
    int b, e, t;
    cin >> b >> e >> t;
    adj[b - 1].push_back({e, t}); // S[e] >= S[b-1] + t
}
for (int i = 1; i <= n; ++i) {
    adj[i - 1].push_back({i, 0});  // S[i] >= S[i-1] + 0
    adj[i].push_back({i - 1, -1}); // S[i-1] >= S[i] - 1
}''', "三类约束边")],
      [P("闭区间 [b, e] 的元素和是 <code>S[e] - S[b - 1]</code>，起点下标必须减 1，因此节点编号范围是 0 到 n 共 n + 1 个点。")]),
     ("② 从 0 号点跑 SPFA 最长路",
      [C(r'''const int NEG_INF = -1e9;
vector<int> dist(n + 1, NEG_INF), inQ(n + 1, 0);
deque<int> q;
dist[0] = 0; inQ[0] = 1; q.push_back(0);
while (!q.empty()) {
    int u = q.front(); q.pop_front(); inQ[u] = 0;
    for (auto [v, w] : adj[u]) {
        if (dist[u] + w > dist[v]) {
            dist[v] = dist[u] + w;
            if (!inQ[v]) {
                inQ[v] = 1;
                if (!q.empty() && dist[v] > dist[q.front()]) q.push_front(v);
                else q.push_back(v);
            }
        }
    }
}''', "最长路 SLF 松弛")],
      [P("最长路版 SLF 把比较符也改成 <code>dist[v] &gt; dist[q.front()]</code>，让更大的前缀和尽早扩散出去；本题保证 t &le; e - b + 1 故一定有解。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, h;
    cin >> n >> h;
    vector<vector<pair<int, int>>> adj(n + 1);
    for (int i = 0; i < h; ++i) {
        int b, e, t;
        cin >> b >> e >> t;
        adj[b - 1].push_back({e, t});
    }
    for (int i = 1; i <= n; ++i) {
        adj[i - 1].push_back({i, 0});
        adj[i].push_back({i - 1, -1});
    }

    const int NEG_INF = -1e9;
    vector<int> dist(n + 1, NEG_INF), inQ(n + 1, 0);
    deque<int> q;
    dist[0] = 0; inQ[0] = 1; q.push_back(0);
    while (!q.empty()) {
        int u = q.front();
        q.pop_front();
        inQ[u] = 0;
        for (auto [v, w] : adj[u]) {
            if (dist[u] + w > dist[v]) {
                dist[v] = dist[u] + w;
                if (!inQ[v]) {
                    inQ[v] = 1;
                    if (!q.empty() && dist[v] > dist[q.front()]) q.push_front(v);
                    else q.push_back(v);
                }
            }
        }
    }
    cout << dist[n] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("空间 O(n + h)，虽然本题也可以用按右端点排序的贪心做，但差分约束写法在遇到“至多/恰好/带权上限”等复杂变形时无需改思路。")])],
    [P("竞赛用法：遇到“区间和 &ge; c / &le; c / = c”多条件混合问题，一律设前缀和 S[i] 转差分约束；若只有单一方向的至少约束，也可结合贪心验证。")],
    cover="覆盖：前缀和差分约束 / 洛谷 P1250",
    tags=["模型：前缀和差分约束", "最长路求最小", "坑：漏建相邻限制"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（不等式转边方向写反）：</b>写每条边前务必默念松弛式——最短路认准 <code>x_v &le; x_u + w</code>（u &rarr; v），最长路认准 <code>x_v &ge; x_u + w</code>（u &rarr; v），切忌直接凭感觉按输入顺序连边。",
    "<b>错 2（严格不等式忘记 &plusmn;1）：</b>在整数域上 <code>x_a &lt; x_b</code> 必须转成 <code>x_b &ge; x_a + 1</code>（或 <code>x_a &le; x_b - 1</code>），若在 <code>a == b</code> 时还会直接触发自环矛盾。",
    "<b>错 3（把求最小和求最大搞混）：</b>最短路求的是变量差的上界（最大值），最长路求的是下界（最小值）；若题目问“最少总和”，务必跑最长路（或全员取负跑最短路再取负）。",
    "<b>错 4（大图全非负权被卡 SPFA）：</b>当点数达 10&sup5; 且所有差分边权都 &ge; 0（如挑战 2 的 0/1 边权），SPFA 容易被 0 权长链卡超时，必须结合第 69 节 Tarjan 强连通分量缩点转 DAG 线性求最长路。",
]))

SEC.append(REPRO(
    "遮住转换表，自己从头默写 6 种不等式（&le;, &lt;, &ge;, &gt;, =, 绝对上界）在最短路和最长路两套模型下的连边方式，并与表格逐行核对。",
    "手造 4 个变量的不等式组（一组有解、一组含隐蔽 3 元矛盾环），分别用最短路模型和最长路模型跑一遍，对比输出解的差值关系。",
))

M = MATH("数学补给：差分约束的矩阵结构与 0/1 边权线性化", [
    P("把差分约束写成矩阵形式 A<b>x</b> &le; <b>b</b> 时，矩阵 A 的每一行恰好只有一个 +1 和一个 -1，其余全为 0——这正是图论中<b>关联矩阵</b>的转置，具有全幺模性（Totally Unimodular），因此只要右端常数 <b>b</b> 全为整数且有实数解，就必然存在整数解。"),
    P("时间与防卡分析：一般差分约束规模多在 n, m &le; 5000，SPFA 在 O(nm) &le; 2.5 &times; 10&sup7; 内表现稳定；当 n, m 放大到 10&sup5; 时，若所有不等式都能整理成非负权边（如 x_v &ge; x_u + w 且 w &ge; 0），那么任意正权环必包含在某个强连通分量内，缩点后图变为 DAG，总时间严格降为 O(n + m)。"),
])

CHECK = [
    "能在 30 秒内把任意包含 &lt;、&le;、&gt;、&ge;、= 的混合约束准确翻译成有向边，不出错方向。",
    "能讲清“超级源点判全图可行性”与“单源求变量差极值”的区别，以及最短路求最大、最长路求最小的原因。",
    "能用前缀和 S[i] 把区间选点问题转成差分约束，并记得补齐相邻约束 0 &le; S[i] - S[i-1] &le; 1。",
]

CH1 = CH(
    "小 K 的农场", "P1993", "提高+/省选-", "https://www.luogu.com.cn/problem/P1993",
    [P("给定 n, m &le; 5000，有 n 个农场和 m 条信息：① <code>1 a b c</code> 表示农场 a 比 b 至少多种 c；② <code>2 a b c</code> 表示农场 a 比 b 至多多种 c；③ <code>3 a b</code> 表示 a 与 b 一样多。判断是否存在合法种植方案，输出 <code>Yes</code> 或 <code>No</code>。")],
    sample="输入：\n3 3\n3 1 2\n1 1 3 1\n2 2 3 2\n\n输出：\nYes",
    hint=[
        "把三种信息全部统一整理成最短路形式 x_v &le; x_u + w。",
        "“a 比 b 至少多种 c”即 x_a - x_b &ge; c，两边同乘 -1 得 x_b &le; x_a - c。",
    ],
    idea=[
        "操作 1（x_a - x_b &ge; c）：等价于 x_b &le; x_a + (-c)，连边 a &rarr; b 权 -c；",
        "操作 2（x_a - x_b &le; c）：等价于 x_a &le; x_b + c，连边 b &rarr; a 权 c；",
        "操作 3（x_a == x_b）：连双向 0 权边 a &harr; b；",
        "全点 dist[i]=0 入队跑边数法 SPFA，出现 cnt[v] &ge; n 输出 No，否则输出 Yes，复杂度 O(nm)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n + 1);
    for (int i = 0; i < m; ++i) {
        int op, a, b, c;
        cin >> op >> a >> b;
        if (op == 1) {
            cin >> c;
            adj[a].push_back({b, -c}); // x[b] <= x[a] - c
        } else if (op == 2) {
            cin >> c;
            adj[b].push_back({a, c});  // x[a] <= x[b] + c
        } else {
            adj[a].push_back({b, 0});
            adj[b].push_back({a, 0});
        }
    }

    vector<int> dist(n + 1, 0), cnt(n + 1, 0), inQ(n + 1, 1);
    deque<int> q;
    for (int i = 1; i <= n; ++i) q.push_back(i);
    while (!q.empty()) {
        int u = q.front();
        q.pop_front();
        inQ[u] = 0;
        for (auto [v, w] : adj[u]) {
            if (dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                cnt[v] = cnt[u] + 1;
                if (cnt[v] >= n) {
                    cout << "No\n";
                    return 0;
                }
                if (!inQ[v]) {
                    inQ[v] = 1;
                    if (!q.empty() && dist[v] < dist[q.front()]) q.push_front(v);
                    else q.push_back(v);
                }
            }
        }
    }
    cout << "Yes\n";
    return 0;
}''',
    explain=[
        ("adj[a].push_back({b, -c});", "操作 1 是 x_a - x_b &ge; c，取反得 x_b &le; x_a - c，由 a 指向 b"),
        ("adj[b].push_back({a, c});", "操作 2 是 x_a - x_b &le; c，即 x_a &le; x_b + c，由 b 指向 a"),
    ],
    pitfalls=[
        "输出大小写注意是 Yes / No，不要写成 YES / NO。",
        "操作 1 和操作 2 的连边方向相反，写完务必代入具体数字（如 c=10）验算。",
    ],
)

CH2 = CH(
    "[SCOI2011] 糖果", "P3275", "提高+/省选-", "https://www.luogu.com.cn/problem/P3275",
    [P("有 N &le; 10&sup5; 个小朋友每人至少分 1 颗糖，给定 K &le; 10&sup5; 条约束 (X, A, B)：X=1 表示 A=B，X=2 表示 A&lt;B，X=3 表示 A&ge;B，X=4 表示 A&gt;B，X=5 表示 A&le;B。求最少需要准备的总糖果数，无解输出 -1。")],
    sample="输入：\n5 7\n1 1 2\n2 3 2\n4 4 1\n3 4 5\n5 4 5\n2 3 5\n4 5 1\n\n输出：\n11",
    hint=[
        "求最少总糖果数应使用最长路模型：x_v &ge; x_u + w，且所有边权恰好都是 0 或 1（全非负！）。",
        "N, K 达到 10&sup5;，洛谷加强数据会卡掉普通 SPFA；因为所有边权均非负，思考如何把同一 0 权强连通块缩成一个点后在 DAG 上求最长路（可先预习第 69 节 Tarjan 缩点思想）。",
    ],
    idea=[
        "建立最长路差分约束图（所有边权均为 0 或 1）：X=1 连双向 0 权边；X=2 连 A&rarr;B 权 1；X=3 连 B&rarr;A 权 0；X=4 连 B&rarr;A 权 1；X=5 连 A&rarr;B 权 0（X=2 或 4 且 A==B 时直接输出 -1）。",
        "因为每条边权 &ge; 0，图中存在正环当且仅当某个强连通分量（SCC）内部存在一条权为 1 的边！用第 69 节的 Tarjan 算法 O(N+K) 求出所有 SCC：若发现同 SCC 内的 1 权边直接无解输出 -1。",
        "否则缩点得到 DAG，每个 SCC 初始糖果数 f[c] = 1（满足每人至少 1 颗），按拓扑序转移 f[v] = max(f[v], f[u] + w)，总答案 sum(f[c] * sz[c]) 严格 O(N + K) 通过全部加强数据（答案需开 long long）。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    cin >> n >> k;
    vector<vector<pair<int, int>>> adj(n + 1);
    for (int i = 0; i < k; ++i) {
        int x, a, b;
        cin >> x >> a >> b;
        if (x == 1) {
            adj[a].push_back({b, 0});
            adj[b].push_back({a, 0});
        } else if (x == 2) {
            if (a == b) { cout << -1 << '\n'; return 0; }
            adj[a].push_back({b, 1}); // x[b] >= x[a] + 1
        } else if (x == 3) {
            adj[b].push_back({a, 0}); // x[a] >= x[b]
        } else if (x == 4) {
            if (a == b) { cout << -1 << '\n'; return 0; }
            adj[b].push_back({a, 1}); // x[a] >= x[b] + 1
        } else {
            adj[a].push_back({b, 0}); // x[b] >= x[a]
        }
    }

    // 预告第 69 节 Tarjan 缩点：将 0/1 边权差分约束图线性化为 DAG
    vector<int> dfn(n + 1, 0), low(n + 1, 0), scc(n + 1, 0), sz(n + 1, 0), inStk(n + 1, 0);
    vector<int> stk;
    int timer = 0, scc_cnt = 0;

    function<void(int)> tarjan = [&](int u) {
        dfn[u] = low[u] = ++timer;
        stk.push_back(u);
        inStk[u] = 1;
        for (auto [v, w] : adj[u]) {
            if (!dfn[v]) {
                tarjan(v);
                low[u] = min(low[u], low[v]);
            } else if (inStk[v]) {
                low[u] = min(low[u], dfn[v]);
            }
        }
        if (low[u] == dfn[u]) {
            ++scc_cnt;
            while (true) {
                int x = stk.back(); stk.pop_back();
                inStk[x] = 0;
                scc[x] = scc_cnt;
                sz[scc_cnt]++;
                if (x == u) break;
            }
        }
    };
    for (int i = 1; i <= n; ++i)
        if (!dfn[i]) tarjan(i);

    vector<vector<pair<int, int>>> dag(scc_cnt + 1);
    vector<int> indeg(scc_cnt + 1, 0);
    for (int u = 1; u <= n; ++u) {
        for (auto [v, w] : adj[u]) {
            int cu = scc[u], cv = scc[v];
            if (cu == cv) {
                if (w > 0) { cout << -1 << '\n'; return 0; }
            } else {
                dag[cu].push_back({cv, w});
                indeg[cv]++;
            }
        }
    }

    vector<int> f(scc_cnt + 1, 1);
    queue<int> q;
    for (int c = 1; c <= scc_cnt; ++c)
        if (indeg[c] == 0) q.push(c);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (auto [v, w] : dag[u]) {
            f[v] = max(f[v], f[u] + w);
            if (--indeg[v] == 0) q.push(v);
        }
    }

    long long ans = 0;
    for (int c = 1; c <= scc_cnt; ++c) ans += 1LL * f[c] * sz[c];
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("if (cu == cv) { if (w > 0) ... }", "所有边权非负时，同一 SCC 内只要含权 1 的边，绕环一周总权必 &ge; 1（正环无解）"),
        ("ans += 1LL * f[c] * sz[c];", "同一 SCC 内全为 0 权边故糖果数相等，总和最大可达 N(N+1)/2 约 5e9，必须用 long long"),
    ],
    pitfalls=[
        "最坏情况下答案形如 1 + 2 + ... + 100000 约 5 &times; 10&sup9;，用 int 会溢出。",
        "直接用普通队列 SPFA 跑 P3275 会在洛谷加强的 0 权长链数据上 TLE，0/1 非负边权差分约束应直接走 Tarjan 缩点 + DAG 最长路。",
    ],
)

LESSONS = [LESSON(
    65, "差分约束系统",
    "掌握不等式组与最短路/最长路的严格对偶关系、超级源点判可行性、区间前缀和建模，以及非负权差分约束缩点防卡技巧。",
    70, ["差分约束", "超级源点", "不等式转边"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 差分约束", "《算法竞赛进阶指南》差分约束系统"],
)]
