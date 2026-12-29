# -*- coding: utf-8 -*-
"""第 26 节 · 启发式搜索：A* 与 IDA*"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "普通 BFS 与 IDDFS 在扩展节点时对所有方向一视同仁，大量算力被消耗在背离目标的状态上。"
    "若我们能为每个状态 x 设计一个「到终点的乐观估计代价」h(x)，就可以用综合估价函数 <code>f(x) = g(x) + h(x)</code> 引导搜索优先朝向终点推进。"
    "把估价函数装进优先队列最短路就是 <b>A* 算法</b>，把估价函数装进迭代加深剪枝就是 <b>IDA* 算法</b>。"
))
SEC.append(Q(
    "估价函数 h(x) 只要绝不高估真实剩余代价 h*(x)，A* 首次弹出终点必为最优，IDA* 剪掉 g(x)+h(x) > maxd 的分支也绝不误删最优解。"
))

# ================================================================ 主题 1：A* 算法
SEC.append(INTRO(
    "A* 算法：用乐观估价 f(x) = g(x) + h(x) 指导优先队列扩展",
    what=[P(
        "A* 算法在状态空间中维护一个小根堆，以 <code>f(x) = g(x) + h(x)</code> 为排序关键字："
        "<code>g(x)</code> 是起点到当前状态 x 的实际已走代价，<code>h(x)</code> 是从 x 到终点的启发式估计代价。"
        "只要对所有状态满足<b>可采纳性（Admissibility）</b>：<code>0 &lt;= h(x) &lt;= h*(x)</code>（其中 h*(x) 为真实最短剩余代价），"
        "终点首次从堆中弹出时对应的 <code>g(T)</code> 就必为全局最优解。"
    )],
    can=[L([
        "<b>最短路与状态搜索加速：</b>h(x) 越贴近 h*(x)，弹出无效状态越少；当 h(x) = 0 时退化为 Dijkstra，当 h(x) = h*(x) 时几乎沿最优路直奔终点；",
        "<b>有向图第 k 短路：</b>先在反图上跑 Dijkstra 算出精确的 <code>h(u) = dist_rev(u, T)</code>，再在原图跑 A*，终点第 k 次出队即第 k 短路；",
        "<b>局限性：</b>A* 需在优先队列中保留全部已生成但未扩展的边界节点，状态数极大时容易 MLE。"
    ])],
    frame=[
        C(r'''struct Node {
    int u, g, f;               // f = g + h[u]
    bool operator>(const Node& o) const { return f > o.f; }
};
priority_queue<Node, vector<Node>, greater<Node>> pq;
pq.push({S, 0, h[S]});
while (!pq.empty()) {
    auto [u, g, f] = pq.top(); pq.pop();
    if (u == T) { /* 第 cnt 次到达终点 */ }
    for (auto [v, w] : adj[u])
        pq.push({v, g + w, g + w + h[v]});
}''', "A* 优先队列核心骨架"),
        T(["符号", "定义与要求"], [
            ["<code>g(x)</code>", "起点到状态 x 的精确已花费代价"],
            ["<code>h(x)</code>", "状态 x 到终点的估计剩余代价，必须满足 0 &lt;= h(x) &lt;= h*(x)"],
            ["<code>f(x)</code>", "综合估价 g(x) + h(x)，决定小根堆弹出优先级"],
            ["<code>h*(x)</code>", "x 到终点的真实最小剩余代价（仅作理论分析与下界对照）"],
        ]),
        DIAG("btree", cap="A* 估价树示意（f = g + h）：低估价分支优先展开，高估价分支被延后甚至永不展开",
             root={
                 "t": "S (g=0,h=4,f=4)",
                 "kids": [
                     {"t": "A (g=1,h=3,f=4)", "e": "展开", "kids": [
                         {"t": "C (g=2,h=2,f=4)", "e": "优"},
                         {"t": "D (g=2,h=5,f=7)", "e": "滞留"},
                     ]},
                     {"t": "B (g=1,h=6,f=7)", "e": "延后"},
                 ],
             },
             note="节点 C 的 f=4 小于 B 和 D 的 f=7，因此堆顶持续聚焦在最优走廊，不会把算力浪费在 B/D 子树上"),
    ],
    cover="覆盖：A* 定义 / 可采纳性 / 骨架 / 估价树",
    think=[
        ("如果设计的估价函数 h(x) 在某些状态上大于真实剩余代价 h*(x)，A* 会出现什么后果？",
         "结论：终点首次出队不再保证是全局最优解，可能输出次优解导致 WA。理由：假设真实最优路径长 10，但路径上某节点 u 被高估为 h(u)=12 导致 f(u)=15，而一条次优路径到达终点时 g(T)=12、f(T)=12，则终点 T 会抢在 u 之前被弹出。常见错路：把每步最多改善 2 个单位的题目直接按 1 单位估价导致高估。"),
    ],
))

SEC.append(DERIVE(
    "A* 最优性反证与 k 短路出队定理",
    [P("问题：A* 并没有把所有 g 值更小的状态都扩完，凭什么敢在终点 T 第一次弹出小根堆时就断定 g(T) 是最短路，又凭什么第 k 次弹出必为第 k 短路？")],
    [("① 反证法证明首次出队最优",
      [P("设全局最短路长度为 d*，反设终点 T 首次出队时满足 <code>g(T) &gt; d*</code>。因为 <code>h(T) = 0</code>，此时队头值 <code>f(T) = g(T) &gt; d*</code>。"
         "考虑一条真正的最优路径 S → ... → u → ... → T，其中 u 是该路径上第一个尚未被扩展（仍在堆中）的节点。"
         "由于 u 的前驱全按最优路径扩展，有 <code>g(u) = d*(S, u)</code>；再由可采纳性 <code>h(u) &lt;= h*(u)</code> 得："
         "<code>f(u) = g(u) + h(u) &lt;= d*(S, u) + h*(u) = d* &lt; f(T)</code>。这与小根堆弹出最小元素 f(T) 矛盾！")],
      [P("验证：只需 <code>0 &lt;= h(x) &lt;= h*(x)</code> 即可推翻假设，甚至不需要 h 满足三角不等式（一致性仅用于避免重复入队）。")]),
     ("② 推广至有向图 k 短路",
      [P("若用反向 Dijkstra 预处理出精确的 <code>h(u) = dist_rev(u, T)</code>，则对任意一条经 u 走完的完整路径 P，其总长必满足 <code>len(P) &gt;= g(u) + h(u) = f(u)</code>。"
         "因此任何比第 i 短路更短的完整路径，在抵达终点前的每一步 f 值都不大于第 i 短路，必定先于第 i 短路抵达并弹出 T。"
         "此外，若某节点 u 已经被弹出超过 k 次，经它走出的路径至少排在第 k+1 名之后，可以直接丢弃不再扩展。")],
      [P("验证：在无环图（如 USACO Cow Jogging 的下坡图）或一般非负权有向图上，该结论均严格成立；若仅求 S≠T 的简单路径则需另行判环。")])],
    [P("结论：可采纳估价保证 A* 首次弹出终点最优；当 <code>h(u) = dist_rev(u, T)</code> 且不做普通 vis 判重时，终点第 k 次出队即第 k 短路。")],
    cover="覆盖：A* 正确性证明 / k 短路推论",
    think=[
        ("把 h(x) 恒设为 0 与设为精确值 h*(x) 时，A* 分别表现为哪种极端行为？",
         "结论：h(x)=0 时 A* 完全退化为朴素 Dijkstra，h(x)=h*(x) 时 A* 几乎不走弯路直接沿最短路到达终点。理由：f(x)=g(x)+0 仅按已走距离排序即 Dijkstra；若 h(x)=h*(x)，所有最优路径上的节点 f(x) 恒等于 d*，而偏离最优路的节点 f(x) 严格大于 d*，堆顶始终紧贴最短路推进。常见错路：认为只要写了 priority_queue 就是 A*，却忽略了 h(x) 的质量决定搜索效率。"),
    ],
))

SEC.append(WALK(
    "A* 落地：反向 Dijkstra 估价求有向图 k 短路",
    [P('例题 · [USACO08MAR] Cow Jogging G · <a href="https://www.luogu.com.cn/problem/P2901" target="_blank" rel="noopener">洛谷 P2901</a> <span class="badge diff">提高+/省选-</span> —— 英文题简明题意：给定 N 个牧场与 M 条单向坡路（1 &lt;= N &lt;= 1000，1 &lt;= M &lt;= 10000，边 X_i -&gt; Y_i 满足 X_i &gt; Y_i，边权 D_i &gt; 0），求从起点 N 到终点 1 的前 K（1 &lt;= K &lt;= 100）条最短路径长度；若不足 K 条则剩余行输出 -1。')],
    [("① 反图 Dijkstra 预处理与 A* 主流程",
      [C(r'''void dijkstra(int T) {
    fill(h + 1, h + n + 1, INF);
    priority_queue<pair<int,int>, vector<pair<int,int>>, greater<>> pq;
    h[T] = 0; pq.push({0, T});
    while (!pq.empty()) {
        auto [d, u] = pq.top(); pq.pop();
        if (d > h[u]) continue;
        for (auto [v, w] : radj[u]) {
            if (h[v] > d + w) {
                h[v] = d + w;
                pq.push({h[v], v});
            }
        }
    }
}''', "反图预处理精确估价 h[u]"),
       DIAG("flow", cap="A* 求 k 短路（P2901）执行流程", items=[
           "读入原图 adj（X->Y）与反图 radj（Y->X）",
           {"c": "dijkstra(1);", "t": "在反图上从终点 1 跑 Dijkstra，得到每个点到 1 的最短路 h[u]"},
           "将起点 (u=N, g=0, f=h[N]) 压入小根堆",
           {"q": "队头 u 是否等于终点 1 ？", "yes": "记录答案 g，输出计数 ans_cnt++；若达 K 则结束", "no": "继续扩展"},
           {"q": "节点 u 弹出次数 cnt[u] > K ？", "yes": "跳过扩展（剪枝）", "no": "枚举 u 的出边 v，压入 (v, g+w, g+w+h[v])"},
           "若最终不足 K 条路径，补输出 -1",
       ])],
      [P("注意本题起点是 N、终点是 1，因此反图 Dijkstra 必须以 1 为源点；不可达点（<code>h[v] == INF</code>）无需压入 A* 堆。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1005;
const int INF = 0x3f3f3f3f;

struct Edge { int to, w; };
struct Node {
    int u, g, f;
    bool operator>(const Node& o) const { return f > o.f; }
};

int n, m, K;
vector<Edge> adj[MAXN], radj[MAXN];
int h[MAXN], cnt[MAXN];

void dijkstra(int T) {
    fill(h + 1, h + n + 1, INF);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> pq;
    h[T] = 0;
    pq.push({0, T});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > h[u]) continue;
        for (auto [v, w] : radj[u]) {
            if (h[v] > d + w) {
                h[v] = d + w;
                pq.push({h[v], v});
            }
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> K;
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
        radj[v].push_back({u, w});
    }
    dijkstra(1);
    priority_queue<Node, vector<Node>, greater<Node>> pq;
    if (h[n] < INF) pq.push({n, 0, h[n]});
    int got = 0;
    while (!pq.empty() && got < K) {
        Node cur = pq.top();
        pq.pop();
        cnt[cur.u]++;
        if (cur.u == 1) {
            cout << cur.g << '\n';
            got++;
            if (got == K) break;
        }
        if (cnt[cur.u] > K) continue;
        for (auto [v, w] : adj[cur.u]) {
            if (h[v] < INF) {
                pq.push({v, cur.g + w, cur.g + w + h[v]});
            }
        }
    }
    while (got < K) {
        cout << -1 << '\n';
        got++;
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("反图 Dijkstra 复杂度 O((N+M) log N)，A* 最多扩展 K·N 次，在 N=1000, K=100 下运行极快；最后用 <code>while (got &lt; K)</code> 补齐 -1。")])],
    [P("竞赛用法：当题目要求「前 K 短路」且 K 在百以内（图无刻意卡指数的零环/网格）时，反向 Dijkstra + A* 是最简洁好写的高效方案；超大 K 或构造卡 A* 数据则需可持久化左偏树。")],
    cover="覆盖：洛谷 P2901 / A* 求 k 短路",
    tags=["模型：A* 第 k 短路", "O((N+M)logN + KNlog)", "坑：起点是 N 终点是 1"],
    think=[
        ("在 A* 求第 k 短路的代码里，为什么不能像普通 Dijkstra 那样用布尔数组 vis[u] 防止节点重复出队？",
         "结论：加了 vis[u] 只能求出第 1 短路，其余第 2~k 短路经过公共节点时会被直接屏蔽导致 WA。理由：前 k 条不同的路径完全可以多次共享同一个中间节点 u，只是到达 u 的前缀距离 g 不同；改用计数器 cnt[u] &gt; K 剪枝才既不丢解又能防止无效扩展。常见错路：习惯性把 Dijkstra 的 if(vis[u]) continue 抄进 A*。"),
    ],
))

# ================================================================ 主题 2：IDA* 算法
SEC.append(INTRO(
    "IDA* 算法：迭代加深 + 乐观估价剪枝",
    what=[P(
        "IDA*（Iterative Deepening A*）把 A* 的估价思想移植到 IDDFS 中：外层递增深度上限 <code>maxd</code>，"
        "内层 DFS 每进入一个状态就计算估价 <code>h(state)</code>，只要满足 <code>dep + h(state) &gt; maxd</code> "
        "（当前已走步数加上乐观剩余步数已超过本轮上限），立刻剪枝返回。"
    )],
    can=[L([
        "<b>内存压到 O(d)：</b>彻底抛弃 A* 的优先队列与状态哈希表，在棋盘、魔方、排列翻转等超大规模状态空间里零 MLE 风险；",
        "<b>缓存极友好：</b>状态直接在原数组上修改与回溯（in-place），常数通常比需要反复拷贝和哈希状态的 A* 小一个数量级；",
        "<b>选型边界：</b>状态转移呈树状/去回头路容易时选 IDA*；若图中存在大量不同路径汇合到同一状态的菱形重合（如迷宫/图最短路），A* 带判重更有优势。"
    ])],
    frame=[
        C(r'''bool dfs(int dep, int maxd) {
    int h = calc_h();
    if (h == 0) return true;
    if (dep + h > maxd) return false;   // IDA* 核心乐观剪枝
    for (each move) {
        if (is_undo_prev(move)) continue;
        apply(move);
        if (dfs(dep + 1, maxd)) return true;
        undo(move);
    }
    return false;
}''', "IDA* 最小核心骨架"),
        DIAG("compare", cap="A*（优先队列） vs IDA*（迭代加深估价）选型对比",
             left=("A* 算法", [
                 "数据结构：priority_queue + 哈希/vis 表",
                 "空间复杂度：O(访问状态数)，深层易 MLE",
                 "强项：有向图 k 短路、多路径汇合去重场景",
                 "开销：频繁堆操作与状态拷贝/哈希"
             ]),
             right=("IDA* 算法", [
                 "数据结构：仅递归栈 + 原地修改状态",
                 "空间复杂度：O(d)，几乎不占内存",
                 "强项：棋盘拼图、铁盘翻转、步数 <= 20 题",
                 "开销：浅层重复访问极少，常数极快"
             ])),
    ],
    cover="覆盖：IDA* 概念 / 核心骨架 / 与 A* 选型对比",
))

SEC.append(DERIVE(
    "IDA* 估价函数构造法则：松弛约束与单步最大改善量",
    [P("问题：IDA* 代码本身只有二十行，成败 90% 取决于 <code>calc_h()</code> 怎么写。如何系统地构造一个既强力又绝不高估的 h(x)？")],
    [("① 两条通用构造套路",
      [P("方法 A（单步最大改善量下界）：找一个衡量当前态与目标态差异的量 D(x)（如错位棋子数、断点个数、旋钮剩余旋转总次数），"
         "算出<b>任意合法一步最多能把 D(x) 减少 c</b>，则 <code>h(x) = ceil(D(x) / c)</code> 必定满足可采纳性。"
         "方法 B（松弛约束法）：忽略题目的移动碰撞或联动限制，算独立归位的曼哈顿距离之和（如八数码/十五数码的曼哈顿总距离）。")],
      [P("验证：若 1 次操作最多修正 2 个元素，总差异为 5，则至少还需 ceil(5/2) = 3 步，取 3 绝不高估。")]),
     ("② 核验《骑士精神》中为何不能把空格算进错位数",
      [P("在 5×5 棋盘中，每一步把空格与马步位置的一枚骑士交换。设当前与目标态不同的<b>非空格棋子</b>有 k 枚（空格不计入）。"
         "一次交换只改变 1 枚骑士的坐标，因此最多让错位骑士数减 1，于是至少还需要 k 步（<code>h = k</code> 合法）。"
         "反观若把空格也计入错位：当最后 1 枚错位骑士恰好位于目标空格位置时，仅需 1 步交换就能让骑士与空格同时归位，错位格数一下子减少 2！此时把空格算进去会给出 h = 2 &gt; 1，触发错误剪枝。")],
      [P("验证：手算剩最后一步的状态——目标格 (2,2) 放着黑马、目标黑马格 (0,1) 是空格，非空格错位数 = 1（恰好等于真实步数 1），含空格错位数 = 2（高估 1 步，错！）。")])],
    [P("结论：构造 h(x) 必须严格检查<b>单步最大减少量 c</b>，尤其是“一步同时让两个位置归位”的边界情形，宁紧勿高估。")],
    cover="覆盖：估价函数构造法则 / 骑士精神空格反例",
    think=[
        ("在 P2324 骑士精神里，如果统计与目标棋盘不同的总格子数 diff（包含空格 *），并写成 h = diff - 1（当 diff > 0），这样是否依然满足可采纳性？",
         "结论：满足可采纳性，但估价力度不如「只数错位非空格骑士数」。理由：因为空格最多使 diff 虚高 1，所以 diff - 1 永不高估；但当空格恰好已在中心 (2,2) 且还有 k 枚骑士错位时，diff = k，diff - 1 会凭空白丢 1 步的剪枝力度，导致最后几层搜索量翻数倍。常见错路：直接写 h = diff 导致最后一步高估 1 步而 WA。"),
    ],
))

SEC.append(WALK(
    "IDA* 落地：5×5 棋盘骑士精神 15 步还原",
    [P('例题 · [SCOI2005] 骑士精神 · <a href="https://www.luogu.com.cn/problem/P2324" target="_blank" rel="noopener">洛谷 P2324</a> <span class="badge diff">提高+/省选-</span> —— 多组数据（T &lt;= 10），给定 5×5 棋盘（含 12 个 <code>1</code>、12 个 <code>0</code> 和 1 个空格 <code>*</code>），每次将空格与日字形相邻的骑士交换，求 15 步以内到达标准目标态的最少步数，不能则输出 -1。')],
    [("① 目标态表、错位骑士估价与防回头路 DFS",
      [C(r'''const char GOAL[5][6] = {
    "11111", "01111", "00*11", "00001", "00000"
};
int calc_h() {
    int h = 0;
    for (int i = 0; i < 5; ++i)
        for (int j = 0; j < 5; ++j)
            if (g[i][j] != '*' && g[i][j] != GOAL[i][j]) ++h;
    return h;
}
bool dfs(int dep, int maxd, int x, int y, int prev_x, int prev_y) {
    int h = calc_h();
    if (h == 0) return true;
    if (dep + h > maxd) return false;
    for (int k = 0; k < 8; ++k) {
        int nx = x + dx[k], ny = y + dy[k];
        if (nx < 0 || nx >= 5 || ny < 0 || ny >= 5) continue;
        if (nx == prev_x && ny == prev_y) continue; // 不立刻走回头路
        swap(g[x][y], g[nx][ny]);
        if (dfs(dep + 1, maxd, nx, ny, x, y)) return true;
        swap(g[x][y], g[nx][ny]);
    }
    return false;
}''', "IDA* 估价与原地回溯")],
      [P("记录上一步空格位置 <code>(prev_x, prev_y)</code> 避免无效来回跳；<code>calc_h()</code> 只统计非空格错位骑士，紧致且绝不高估。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const char GOAL[5][6] = {
    "11111",
    "01111",
    "00*11",
    "00001",
    "00000"
};
const int dx[8] = {-2, -2, -1, -1, 1, 1, 2, 2};
const int dy[8] = {-1, 1, -2, 2, -2, 2, -1, 1};

char g[5][6];

int calc_h() {
    int h = 0;
    for (int i = 0; i < 5; ++i)
        for (int j = 0; j < 5; ++j)
            if (g[i][j] != '*' && g[i][j] != GOAL[i][j]) ++h;
    return h;
}

bool dfs(int dep, int maxd, int x, int y, int px, int py) {
    int h = calc_h();
    if (h == 0) return true;
    if (dep + h > maxd) return false;
    for (int k = 0; k < 8; ++k) {
        int nx = x + dx[k], ny = y + dy[k];
        if (nx < 0 || nx >= 5 || ny < 0 || ny >= 5) continue;
        if (nx == px && ny == py) continue;
        swap(g[x][y], g[nx][ny]);
        if (dfs(dep + 1, maxd, nx, ny, x, y)) return true;
        swap(g[x][y], g[nx][ny]);
    }
    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) {
        int sx = 0, sy = 0;
        for (int i = 0; i < 5; ++i) {
            cin >> g[i];
            for (int j = 0; j < 5; ++j)
                if (g[i][j] == '*') sx = i, sy = j;
        }
        int ans = -1;
        for (int maxd = 0; maxd <= 15; ++maxd) {
            if (dfs(0, maxd, sx, sy, -1, -1)) {
                ans = maxd;
                break;
            }
        }
        cout << ans << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("外层 <code>maxd</code> 从 0 开始枚举至 15，兼顾初始棋盘已经达标（0 步）的情况；实测全部测试点总耗时通常不到 50ms。")])],
    [P("竞赛用法：只要看到题目给出类似「15 步内完成」「最少操作步数且单步只影响局部几个元素」，第一时间想 IDA* + 单步最大改善量估价函数。")],
    cover="覆盖：洛谷 P2324 / IDA* 模板",
    tags=["模型：IDA* 棋盘还原", "O(d) 空间", "坑：勿把空格计入错位"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：估价函数 h(x) 出现哪怕 1 步的高估。</b>不管是 A* 还是 IDA*，只要存在 h(x) &gt; h*(x)，最优解就可能被剪枝或滞后出队，直接 WA。",
    "<b>错 2：k 短路 A* 误加 vis[u] 判重或忘掉起终点方向。</b>每个点最多可出队 K 次，且反图 Dijkstra 必须从真正的终点（如 P2901 的 1 号点）出发。",
    "<b>错 3：IDA* 外层 maxd 从 1 开始漏掉 0 步已达标的情况。</b>若初始态就是目标态，必须允许 maxd = 0。",
    "<b>错 4：IDA* 找到解后未还原现场或未检查边界下标。</b>单次测试点尚可，但多组数据若直接覆盖全局数组后不清/不回溯，或越界访问，会造成诡异错误。",
]))

SEC.append(REPRO(
    "独立默写 P2901（反向 Dijkstra + A*）与 P2324（IDA* 骑士精神），不看模板写完后用样例验证。",
    "在 P2324 中把 calc_h() 改成包含空格 * 的差异数，构造一个 1 步就能还原的残局测试，亲眼观察高估估价如何导致输出偏大。",
))

M = MATH("数学补给：可采纳性（Admissibility）与一致性（Consistency）", [
    P("<b>1. 可采纳性：</b>对所有状态 x 满足 \\(0 \\le h(x) \\le h^*(x)\\)。它是保证 A* 首次弹出终点最优与 IDA* 不误剪最优解的充分条件。"),
    P("<b>2. 一致性（单调性）：</b>对任意有向边 \\((u, v, w)\\) 满足 \\(h(u) \\le w + h(v)\\) 且 \\(h(T) = 0\\)。"
      "把边权改写为非负势能权 \\(w'(u, v) = w + h(v) - h(u) \\ge 0\\) 后，A* 的优先级 \\(f(v) = g(v) + h(v)\\) 恰好等价于在势能图上跑普通 Dijkstra（只相差常数 \\(h(S)\\)），"
      "因此满足一致性的 A* 每个点在求单源最短路时只需出队一次即可确定最优。"),
])

CHECK = [
    "能用反证法口述「为什么 h(x) <= h*(x) 时 A* 首次弹出终点一定最优」。",
    "能写出反图 Dijkstra + A* 求有向图第 k 短路的完整代码，并说清为何不能用 vis[u]。",
    "面对新题目，能通过「单步最大改善量」或「松弛约束」独立推导出合法的 IDA* 估价函数。",
]

CH1 = CH(
    "[AHOI2012] 铁盘整理", "P2534", "提高+/省选-", "https://www.luogu.com.cn/problem/P2534",
    [P("给定 N（1 &lt;= N &lt;= 16）个半径互不相同的铁盘叠成的序列，每次操作可以选择前 k（2 &lt;= k &lt;= N）个铁盘整体翻转。"
       "求把铁盘整理成从小到大有序（顶部最小、底部最大）所需的最少翻转次数。")],
    sample="输入：\n5\n2 4 3 5 1\n\n输出：\n5",
    hint=[
        "先把半径离散化成 1~N 的排列，并在末尾补一个固定的哨兵元素 a[N+1] = N + 1。",
        "观察一次前缀翻转 [1..k]：内部相邻两盘的差值绝对值不变，只有断点 (k, k+1) 这一处相邻关系被改写！这意味着每一步最多消除 1 个断点。",
    ],
    idea=[
        "离散化为 1..N 后补哨兵 a[N+1] = N + 1，定义估价函数 h = 满足 |a[i] - a[i+1]| != 1 的下标 i（1 <= i <= N）的个数。",
        "每次翻转前缀 [1..k] 仅破坏并重建 k 与 k+1 之间的相邻关系，故单步最多使 h 减少 1，满足 h <= h*，且只有完全升序时 h = 0（哨兵排除了完全降序的情况）。",
        "用 IDA* 枚举 maxd，配合剪枝：禁止连续两次翻转同一长度 k，且若翻转前缀 k 后新相邻关系既没减少断点、又恰好反转整个已排好片段则优先级靠后；实测直接 IDA* + h 剪枝即可毫秒 AC。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int n, a[20], b[20];

int calc_h() {
    int h = 0;
    for (int i = 1; i <= n; ++i) {
        if (abs(a[i] - a[i + 1]) != 1) ++h;
    }
    return h;
}

bool dfs(int dep, int maxd, int prev_k) {
    int h = calc_h();
    if (h == 0) return true;
    if (dep + h > maxd) return false;
    for (int k = 2; k <= n; ++k) {
        if (k == prev_k) continue;
        reverse(a + 1, a + k + 1);
        if (dfs(dep + 1, maxd, k)) return true;
        reverse(a + 1, a + k + 1);
    }
    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        b[i] = a[i];
    }
    sort(b + 1, b + n + 1);
    for (int i = 1; i <= n; ++i) {
        a[i] = (int)(lower_bound(b + 1, b + n + 1, a[i]) - b);
    }
    a[n + 1] = n + 1;
    for (int maxd = 0; ; ++maxd) {
        if (dfs(0, maxd, -1)) {
            cout << maxd << '\n';
            return 0;
        }
    }
}''',
    explain=[
        ("a[n + 1] = n + 1;", "哨兵确保完全降序 [N, ..., 2, 1] 存在断点 |1 - (N+1)| != 1，防止误把降序当成 h == 0 的终态。"),
        ("if (abs(a[i] - a[i + 1]) != 1) ++h;", "断点个数估价函数：一次前缀翻转最多改变一处相邻对，故单步最多令 h 减 1，严格满足可采纳性。"),
    ],
    pitfalls=[
        "忘记离散化原始半径，直接算 |a[i] - a[i+1]| != 1 会完全失效。",
        "漏加末尾哨兵 a[n+1] = n+1，导致逆序排列被判为 0 步完成。",
    ],
)

CH2 = CH(
    "机关", "P5507", "提高+/省选-", "https://www.luogu.com.cn/problem/P5507",
    [P("有 12 个编号 1~12 的旋钮，每个旋钮有状态 1~4（循环旋转 1-&gt;2-&gt;3-&gt;4-&gt;1）。"
       "输入给出每个旋钮的初始状态，以及当它处于状态 j 时顺时针转动它会额外联动转动哪一个旋钮 <code>nxt[i][j]</code>。"
       "求把全部 12 个旋钮都调到状态 1 的最少操作次数并输出操作序列。")],
    sample="输入：\n1 1 2 1 1\n1 1 3 1 1\n...（共 12 行，每行 5 个整数：初态及 4 个状态下的联动旋钮编号）\n\n输出：\n最少步数及依次按下的旋钮编号",
    hint=[
        "12 个旋钮每个 4 种状态，总状态数 4^12 = 16,777,216，正好可以用 24 位整数压缩成一个状态编号！",
        "每次转动 1 个旋钮最多让 2 个旋钮各自前进 1 步，因此所有旋钮距离目标状态 1 的剩余步数总和 sum 除以 2（向上取整）就是严格合法的估价函数 h(s)！",
    ],
    idea=[
        "用 24 位整数表示 12 个旋钮的状态（每 2 位存 0~3，目标态为全 0），总共 2^24 个状态可直接用定长数组存步数、前驱状态与操作编号，无需哈希表。",
        "对任意状态 s，计算总剩余转动量 tot = sum((4 - state[i]) % 4)；因为单次操作恰好拨动自己和 1 个联动旋钮共 2 次，所以 h(s) = (tot + 1) / 2 满足 0 <= h(s) <= h*(s)。",
        "使用 A* 小根堆按 f = g + h 扩展（若用双精度或乘 2 避免整数取整误差更紧），由于 h 满足一致性且状态空间可数组直寻址，出队即最优并直接沿前驱数组回溯输出方案。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int NSTATES = 1 << 24;
int nxt_knob[12][4];
int dist_g[NSTATES];
int pre_state[NSTATES];
unsigned char pre_op[NSTATES];

inline int calc_h(int s) {
    int tot = 0;
    for (int i = 0; i < 12; ++i) {
        int v = (s >> (2 * i)) & 3;
        if (v) tot += 4 - v;
    }
    return (tot + 1) >> 1;
}

struct Node {
    int f, s;
    bool operator>(const Node& o) const { return f > o.f; }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int start = 0;
    for (int i = 0; i < 12; ++i) {
        int init_v;
        cin >> init_v;
        start |= ((init_v - 1) << (2 * i));
        for (int j = 0; j < 4; ++j) {
            cin >> nxt_knob[i][j];
            nxt_knob[i][j]--;
        }
    }
    memset(dist_g, 0x3f, sizeof(dist_g));
    priority_queue<Node, vector<Node>, greater<Node>> pq;
    dist_g[start] = 0;
    pre_state[start] = -1;
    pq.push({calc_h(start), start});
    while (!pq.empty()) {
        auto [f, s] = pq.top();
        pq.pop();
        int g = dist_g[s];
        if (s == 0) break;
        if (g + calc_h(s) < f) continue;
        for (int i = 0; i < 12; ++i) {
            int vi = (s >> (2 * i)) & 3;
            int k = nxt_knob[i][vi];
            int vk = (s >> (2 * k)) & 3;
            int ns = s ^ (vi << (2 * i)) ^ (((vi + 1) & 3) << (2 * i));
            if (k == i) {
                int v2 = (vi + 1) & 3;
                ns = ns ^ (v2 << (2 * i)) ^ (((v2 + 1) & 3) << (2 * i));
            } else {
                ns = ns ^ (vk << (2 * k)) ^ (((vk + 1) & 3) << (2 * k));
            }
            if (dist_g[ns] > g + 1) {
                dist_g[ns] = g + 1;
                pre_state[ns] = s;
                pre_op[ns] = (unsigned char)(i + 1);
                pq.push({g + 1 + calc_h(ns), ns});
            }
        }
    }
    vector<int> ops;
    for (int cur = 0; cur != start; cur = pre_state[cur]) {
        ops.push_back(pre_op[cur]);
    }
    reverse(ops.begin(), ops.end());
    cout << ops.size() << '\n';
    for (size_t i = 0; i < ops.size(); ++i) {
        if (i) cout << ' ';
        cout << ops[i];
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("return (tot + 1) >> 1;", "单次操作最多使总剩余量 tot 减少 2，因此 ceil(tot / 2) 是严格可采纳的估价下界。"),
        ("if (k == i)", "防御旋钮联动指向自身的边界情况，防止同位置异或抵消错误。"),
    ],
    pitfalls=[
        "忘记把输入的 1~4 状态与 1~12 编号转为 0-based（0~3 与 0~11），导致位运算错位。",
        "用 unordered_map 代替 2^24 定长数组会在大状态空间下严重超时（数组约 140MB，在 512MB 限制内极快）。",
    ],
)

LESSONS = [LESSON(
    26, "启发式搜索：A* 与 IDA*",
    "掌握估价函数可采纳性原理，熟练运用 A* 求解有向图 k 短路与状态搜索，运用 IDA* 以 O(d) 空间攻克高维棋盘与序列还原。",
    75, ["A*", "IDA*", "估价函数", "启发剪枝"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · A* 与 IDA*", "《算法竞赛进阶指南》第 0x27~0x28 节"],
)]
