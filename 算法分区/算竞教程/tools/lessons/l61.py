# -*- coding: utf-8 -*-
"""第 61 节 · 最短路：Dijkstra 与 Floyd"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("无权 BFS 依赖“每条边代价相同”，一旦带边权，走两步可能比走一步更短，必须改按“当前累计代价最小”推进。"
             "本节按三个主题展开：先用小根堆实现单源非负权最短路 <b>Dijkstra</b>（落地 P4779），"
             "再用三重循环实现全源最短路 <b>Floyd</b>（含传递闭包与判负环），"
             "最后剖析负权边下 Dijkstra 的失效边界并用 <b>Bellman-Ford</b> 判负环。"))

SEC.append(Q("Dijkstra 的全部正确性压在一句话上：每次取出当前 dist 最小的点，它的 dist 已经不会再变小了。"
             "边权非负是这句话成立的唯一理由。"))

# ================================================================ 主题一：堆优化 Dijkstra
SEC.append(INTRO(
    "最短路选型与小根堆 pair<距离, 点号>",
    what=[
        P("面对最短路题，先按“单源/全源、点数规模、有无负边”选算法：n = 10⁵、m = 2×10⁵ 时堆优化 Dijkstra 约 5×10⁶ 次操作；"
          "n ≤ 300~500 时 Floyd 约 1.25×10⁸ 次内层运算，稠密全源反倒更快；n = 1000 时 Floyd（10⁹）必超时。"),
        P("堆优化 Dijkstra 用小根堆 <code>priority_queue&lt;pair&lt;ll,int&gt;, vector&lt;pair&lt;ll,int&gt;&gt;, greater&lt;pair&lt;ll,int&gt;&gt;&gt;</code> "
          "存放候补记录 <code>(距离, 点号)</code>：堆不支持修改已有元素，因此每次距离改小就再压一份新记录，取出时用懒删除丢弃旧记录。"),
    ],
    can=[
        T(["算法", "解决什么", "复杂度", "对边权的要求", "什么时候用"], [
            ["BFS（第 24 节）", "单源", "O(n + m)", "全部相等（通常为 1）", "无权图、最少步数"],
            ["Dijkstra（堆优化）", "单源", "O((n + m) log n)", "非负", "绝大多数单源题，m 到 10⁶"],
            ["Floyd", "全源（所有点对）", "O(n³)", "允许负边，不能有负环", "n ≤ 300~500，或要任意两点距离"],
            ["Bellman-Ford / SPFA", "单源 + 判负环", "O(nm)", "允许负边", "有负权边或要判负环"],
        ]),
        T(["小根堆 pair 核心规则", "含义与注意事项"], [
            ["三个模板参数写全", "元素类型、底层容器 <code>vector&lt;...&gt;</code>、比较器 <code>greater&lt;...&gt;</code> 缺一不可，且类型必须完全一致。"],
            ["first 必须是距离", "pair 按字典序先比 first 再比 second；写成 <code>{u, d}</code> 会退化成按点号出堆。"],
            ["懒删除", "<code>auto [d, u] = pq.top(); pq.pop(); if (d != dist[u]) continue;</code> 过滤堆内过期旧记录。"],
            ["两种常见替身", "大根堆存负距离 <code>push({-d, u})</code>（漏负号必错），或自定义 <code>operator&lt;</code>（方向与 sort 相反）。"],
        ]),
    ],
    frame=[
        C(r'''using pli = pair<long long, int>;
priority_queue<pli, vector<pli>, greater<pli>> pq;   // 小根堆：first=距离，second=点号
pq.push({0, s});
while (!pq.empty()) {
    auto [d, u] = pq.top(); pq.pop();                // C++17 结构化绑定
    if (d != dist[u]) continue;                      // ★ 懒删除：扔掉过期记录
    for (auto &[v, w] : g[u])
        if (dist[u] + w < dist[v]) {
            dist[v] = dist[u] + w;
            pq.push({dist[v], v});
        }
}''', "堆优化 Dijkstra 最小框架"),
        DIAG("array", cap="样例跑完后堆里一共 6 条记录，只有 4 条是最新的",
             cells=["(0,1)", "(2,2)", "(3,4)", "(4,3)", "(4,4)", "(5,3)"],
             marks={4: "过期", 5: "过期"},
             note="按出堆顺序从左往右看。最后两条对不上现在的 dist：dist[4] 已是 3，(4,4) 作废；dist[3] 已是 4，(5,3) 作废。"
                  "删掉 if (d != dist[u]) continue; 答案仍对，但这两条记录还会各扫一遍出边——度数大的点被改多次时就是 TLE。"),
    ],
    cover="覆盖：最短路选型 / 小根堆 pair / greater 字典序 / 懒删除",
    think=[
        ('如果每条边的权只有 1 和 2 两种，能不能不用堆，把它做成 O(n + m)？提示：把每条权为 2 的边中间插一个虚拟点，拆成两条权为 1 的边（拆点），再用 BFS。',
         '能。把每条权为 2 的边 u→v 拆成 u→x→v，中间插一个虚拟点，两条边权都是 1；新图点数 n + (权 2 的边数)，边数不超过 2m，全是单位权，BFS 一遍 O(n + m)，常数约 2。常见错路：直接写 <code>dist[v] = dist[u] + 2</code> 还照用普通队列——队列按入队顺序出队，权 2 的边会让队列失去“按距离排序”的性质，答案就错了；权只有 0/1 时才有 deque 版的 0-1 BFS（0 压队头、1 压队尾），1/2 这组权重要拆点。'),
        ('有 10⁵ 个点和 10⁵ 条边，但所有边的权都是非负整数且总和不超过 10⁶，能不能做得比 Dijkstra 更快？提示：桶排序式的 Dijkstra（Dial 算法），第 89 节的 0-1 BFS 是它在 W = 1 时的特例。',
         '能，用 Dial 桶排序 Dijkstra。所有 dist 都落在 [0, 10⁶] 内，开 10⁶+1 个桶按距离分桶，从 0 扫到 10⁶，每个点出桶一次、每条边松弛一次，总代价 O(n + m + Σw) ≈ 10⁶，比堆版的 (n+m)log n ≈ 2×10⁶ 还快，常数也更小。0-1 BFS 就是 Σw = n 时的特例：只有两个桶，用 deque 把 0 权边压队头、1 权边压队尾，O(n + m)。常见错路：桶按“最大单边权”开而不是按“总权上界”开，越走越大的距离找不到桶；或者忘了同距离的点要一起处理，退化成普通 BFS。'),
    ],
))

SEC.append(DERIVE(
    "为什么“取最小即确定”成立，且 first 必须是距离",
    [P("普通 BFS 按层推进在带权图上已经失效。凭什么每次只弹出当前 <code>dist</code> 最小的点，就能断言它的最短距离永不再变小？"
       "堆里存 <code>pair</code> 时又为什么绝不能写成 <code>{u, d}</code>？")],
    [
        ("反证法证明：边权非负锁死“取最小即确定”",
         [P("假设弹出点 u 时，<code>dist[u]</code> 仍大于真实最短距 <code>d(u)</code>。"
            "沿 s→u 的真实最短路找第一个尚未确定的点 y：y 的前驱已确定并松弛过，故 <code>dist[y] = d(y)</code>；"
            "由<b>边权非负</b>，最短路越往后越长，得 <code>d(y) ≤ d(u)</code>；又因 u 是当前未确定点里 dist 最小者，有 <code>dist[u] ≤ dist[y]</code>。"
            "串起不等式：<code>d(y) ≤ d(u) &lt; dist[u] ≤ dist[y] = d(y)</code>，矛盾。∎")],
         [P("全证明只在 <code>d(y) ≤ d(u)</code> 用了一次“边权非负”——0 权边满足等号仍成立，负权边一旦出现立刻失效。")]),
        ("pair 字典序 + 懒删除：用 O((n+m) log m) 实现该贪心",
         [P("<code>greater&lt;pair&lt;ll,int&gt;&gt;</code> 依据 <code>&gt;</code> 字典序把更小的 <b>first</b> 浮到堆顶，"
            "因此 first 只能是距离；写成 <code>{u, d}</code> 会按点号出堆，破坏前提。"
            "堆不支持改值，所以每次松弛成功就压入新记录，出堆时用 <code>if (d != dist[u]) continue;</code> 跳过旧值。"),
          C("if (d != dist[u]) continue;        // 每条边最多入堆一次 → 堆规模 ≤ m + 1")],
         [P("每条边最多触发一次入堆，故总操作 O((n + m) log m)；朴素线性找最小则是 O(n²)。")])
    ],
    [P("<b>非负权保障“弹出即定稿”，小根堆按 first=距离排序 + 懒删除过滤旧值</b>，复杂度 O((n + m) log n)。")],
    cover="覆盖：Dijkstra 正确性证明 / first 序 / 懒删除复杂度",
    think=[
        ('Dijkstra 里什么时候可以提前退出？如果只关心“s 到 t 的距离”，弹出 t 的那一刻能不能停？换成“只关心 s 到某 k 个点的距离”呢？',
         '只关心 s 到 t：弹出 t 的那一刻可以停，因为出堆顺序就是 dist 递增序，第一次弹出 t 时它的 dist 已经确定。只关心 k 个目标点：第 k 个目标点被弹出时停（用计数器），理由相同。常见错路：在“松弛成功”时判断 <code>v == t</code> 就 break——那时 dist[t] 还可能被后来的路径改小，答案是错的；同理“入堆即停”也不行，入堆只代表候选。'),
        ('如果图里有 0 权边，Dijkstra 还对吗？回到证明里看“d(y) ≤ d(u)”这一步 —— 它能扛住 0 权边，为什么扛不住负权边？只差一个等号还是不等号？',
         '还对。证明里用的是“沿最短路越往后 d 越大”，0 权边让它相等但不减小，所以 <code>d(y) ≤ d(u)</code> 这一步仍然成立（等号不影响推导）。负权边才会让后面的点更小，不等式当场崩掉。准确的措辞是“边权 ≥ 0”，不是“边权 &gt; 0”。常见错路：给 0 权边写特判，或者担心“同距离的记录会顶掉正确答案”——它们只会多弹几条，答案不变。'),
    ],
))

SEC.append(WALK(
    "单源最短路径 P4779：堆优化 Dijkstra",
    [P('例题 · <a href="https://www.luogu.com.cn/problem/P4779" target="_blank" rel="noopener">洛谷 P4779 【模板】单源最短路径（标准版）</a> '
       '<span class="badge diff">普及/提高-</span> —— n ≤ 10⁵ 点、m ≤ 2×10⁵ 条非负权有向边（0 ≤ w ≤ 10⁹），求源点 s 到各点的最短距离。'),
     C("4 6 1（边 1→2(2), 2→3(2), 2→4(1), 1→3(5), 3→4(3), 1→4(4)） → 输出：0 2 4 3", "极简样例")],
    [
        ("① dist 初始化为 INF（4e18），仅压源点入堆",
         [C(r'''const ll INF = (ll)4e18;              // 4e18 + 4e18 仍在 long long 内
vector<ll> dist(n + 1, INF);
dist[s] = 0;                          // 源点到自己是 0
pq.push({0, s});''')],
         [P("初值绝不能为 0（否则一条边都松弛不动，输出全 0）；INF 取 <code>4e18</code> 保证远大于最短路且加法不溢出。")]),
        ("② 弹出验货（懒删除）+ 松弛出边",
         [C(r'''while (!pq.empty()) {
    auto [d, u] = pq.top(); pq.pop();
    if (d != dist[u]) continue;                 // ★ 过期记录直接扔掉
    for (auto &e : g[u]) {
        int v = e.first, w = e.second;
        if (dist[u] + w < dist[v]) {            // 三角不等式松弛
            dist[v] = dist[u] + w;
            pq.push({dist[v], v});
        }
    }
}'''),
          DIAG("flow", cap="Dijkstra 的循环：弹出的记录先验货，再拿它松弛出边", items=[
              {"c": "dist[s] = 0; pq.push({0, s});", "t": "只把源点入堆，其余 dist 全是 INF——这个 INF 不能写成 0"},
              {"q": "堆空了吗？", "yes": "结束，输出 dist[1..n]", "no": "取堆顶 (d, u)，pop 掉它"},
              {"q": "d == dist[u] ？", "yes": "u 的最新记录，扫它的每条出边 (v, w)", "no": "过期记录，直接扔掉，回到上一步"},
              {"q": "dist[u] + w < dist[v] ？", "yes": "dist[v] = dist[u] + w；push({dist[v], v})；旧记录留在堆里",
               "no": "这条路不更短，什么都不做"},
              {"c": "样例 4 6 1：出堆顺序 1(0) → 2(2) → 4(3) → 3(4)", "t": "出堆顺序就是 dist 递增序，答案 0 2 4 3"},
          ]),
          DIAG("matrix", cap="样例的 dist 演化：每一行只改“刚被松弛成功”的那几格",
               head_row=["dist[1]", "dist[2]", "dist[3]", "dist[4]"],
               head_col=["初始", "弹出 (0,1)", "弹出 (2,2)", "弹出 (3,4)", "弹出 (4,3)"],
               rows=[["0", "INF", "INF", "INF"],
                     ["0", "2", "5", "4"],
                     ["0", "2", "4", "3"],
                     ["0", "2", "4", "3"],
                     ["0", "2", "4", "3"]],
               hl=[(2, 2), (2, 3)],
               note="弹出 2 号点时一次松弛两条边：3 号由 5 改成 4，4 号由 4 改成 3。弹出顺序 1 → 2 → 4 → 3 就是 dist 递增序，"
                    "每格只会被改小有限次，这就是“取最小即确定”在数据上的样子。")],
         [P("每次松弛成功就压入新 <code>{dist[v], v}</code>，旧值留堆待过滤；删掉懒删除在高度数点重复更新时会 TLE。")]),
        ("③ 完整代码：提交版",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m, s;
    cin >> n >> m >> s;

    // 邻接表：g[u] 里每一项是 (终点, 边权)
    vector<vector<pair<int,int>>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});        // 有向边，只加一次
    }

    const ll INF = (ll)4e18;           // 4e18 + 4e18 仍在 long long 内
    vector<ll> dist(n + 1, INF);
    dist[s] = 0;                       // 源点到自己是 0

    // 小根堆：first 是距离，堆顶永远是"当前距离最小的记录"
    priority_queue<pair<ll,int>, vector<pair<ll,int>>, greater<pair<ll,int>>> pq;
    pq.push({0, s});

    while (!pq.empty()) {
        auto [d, u] = pq.top();        // C++17：把 pair 拆成 d 和 u
        pq.pop();
        if (d != dist[u]) continue;    // 懒删除：这是 u 的旧记录

        for (auto &e : g[u]) {         // 引用遍历，不复制 pair
            int v = e.first, w = e.second;
            if (dist[u] + w < dist[v]) {          // 绕 u 更快
                dist[v] = dist[u] + w;
                pq.push({dist[v], v});            // 旧记录留在堆里，靠上面那行过滤
            }
        }
    }

    for (int i = 1; i <= n; ++i)
        cout << dist[i] << (i == n ? '\n' : ' ');
    return 0;
}''', "完整代码（C++17）")],
         [P("距离统一 <code>long long</code> 防累加溢出；O((n + m) log m) 在 n = 10⁵、m = 2×10⁵ 下稳过。")]),
    ],
    [P("<b>题型特征</b>：单源、非负权、求最小距离/费用，n ≤ 10⁵、m ≤ 2×10⁵。"),
     P("<b>复杂度</b>：O((n + m) log m)。"),
     L(["<code>dist</code> 错初始化为 0；",
        "INF 取 1e9 太小或 INT_MAX 加法溢出；",
        "删掉懒删除、忘记 <code>greater</code> 或把 pair 写成 <code>{u, d}</code>。"])],
    cover="覆盖：洛谷 P4779 / 堆优化 Dijkstra",
    tags=["模型：单源最短路（非负权）", "O((n + m) log n)", "坑：dist 初值与懒删除"],
    think=[
        ('要求“从 s 到每个点的最短路径<b>条数</b>”，该在 Dijkstra 的哪一步累加？为什么必须在“松弛成功”和“距离相等”两种情况分开处理，且相等时不能重新入堆？',
         '在松弛那一步分两支：<code>dist[u]+w &lt; dist[v]</code> 时 <code>cnt[v] = cnt[u]</code>（更短的路出现，旧计数作废）；<code>== dist[v]</code> 时 <code>cnt[v] += cnt[u]</code>（同样短的另一条路，累加）。所以必须分开：小于要覆盖、等于要累加，写成同一支就会把“更短”和“同样短”混为一谈。相等时不能重新入堆——v 的距离没变，它的出边已经按这个距离处理过，重复入堆会让同一条路径被反复计数。还有一处例外要留神：有 0 权边时 dist 相同的点会互相贡献，必须保证同层按拓扑序处理，否则计数会漏。'),
        ('如果边权是浮点数，Dijkstra 还成立吗？哪些地方要改（<code>d != dist[u]</code> 这一句首当其冲）？',
         '成立，前提仍是边权非负，但三处要改。① 懒删除的 <code>if (d != dist[u])</code> 改成带容差：<code>if (d &gt; dist[u] + 1e-12) continue;</code>，否则舍入误差会让过期记录过滤不掉。② 松弛比较 <code>dist[u] + w &lt; dist[v]</code> 最好也留一个 eps，不然极小改进会反复入堆。③ 全程统一 double（或统一 long double），INF 取 1e18，别用 DBL_MAX——一加就变成 inf，比较全乱。常见错路：以为浮点下“距离相等”还能可靠判出来，用 == 当松弛条件，同层被反复处理。'),
    ],
))

# ================================================================ 主题二：全源最短路 Floyd
SEC.append(INTRO(
    "Floyd 算法：三重循环一次算出全源最短路",
    what=[
        P("<b>Floyd</b> 是全源最短路动态规划：定义 <code>f_k(i, j)</code> 为只允许使用编号 <code>1..k</code> 的点作中转点时，i 到 j 的最短距离。"
          "无负环时可滚动掉 k 维，仅需一个 <code>O(n²)</code> 二维表与三层循环。"),
    ],
    can=[
        L(["适用 <code>n ≤ 300~500</code> 的全源最短路与稠密图（O(n³) 时间，n = 500 稠密图比跑 500 次 Dijkstra 快 7 倍）；",
           "允许负权边（不能有负环），且同一副三重循环白送两项功能：<code>f[i][i] &lt; 0</code> <b>判负环</b>、换 <code>(or, and)</code> 求<b>传递闭包</b>。"]),
    ],
    frame=[
        C(r'''for (int i = 1; i <= n; ++i)
    for (int j = 1; j <= n; ++j) f[i][j] = (i == j ? 0 : INF);
// 读边时重边取 min：f[u][v] = min(f[u][v], (long long)w);
for (int k = 1; k <= n; ++k)                 // ★ k 是阶段维，必须在最外层
    for (int i = 1; i <= n; ++i) {
        if (f[i][k] == INF) continue;        // 剪枝：i 到不了 k 直接跳过
        for (int j = 1; j <= n; ++j)
            f[i][j] = min(f[i][j], f[i][k] + f[k][j]);
    }''', "Floyd 最小框架"),
        DIAG("flow", cap="Floyd 三重循环：k 是 DP 的阶段维，必须待在最外层", items=[
            {"c": "f[i][i] = 0，其余 INF，读入的边取 min", "t": "自己到自己是 0；漏了这一条，经过自己的转移全部失效"},
            {"c": "for (int k = 1; k <= n; ++k)", "t": "第 k 轮的含义：只允许编号 1..k 的点当中转点"},
            {"q": "f[i][k] == INF ？", "yes": "i 到不了 k，这一整层 j 都白算，直接 continue", "no": "接着枚举 j"},
            {"c": "f[i][j] = min(f[i][j], f[i][k] + f[k][j]);", "t": "用 k 中转更短就改小；就地覆盖，因为 k 那一维被滚掉了"},
            "k 跑完 n 轮，f[i][j] 就是 i 到 j 的最短路",
        ]),
    ],
    cover="覆盖：Floyd 阶段定义 / O(n³) 框架 / 传递闭包与判负环",
))

SEC.append(DERIVE(
    "为什么 Floyd 的 k 循环必须在最外层",
    [P("三重循环看起来只是枚举 (i, j, k)，写顺手很容易排成 <code>for i for j for k</code>——这为什么会在特定图上静默 WA？")],
    [
        ("状态转移与 k 维滚动",
         [P("从允许中转 1..k−1 推到 1..k，只看是否经过 k：<code>f_k(i,j) = min(f_{k-1}(i,j), f_{k-1}(i,k) + f_{k-1}(k,j))</code>。"
            "无负环时经过 k 不会让 i→k 或 k→j 变短，所以 <code>f_k(i,k) = f_{k-1}(i,k)</code>，可以直接在二维表上就地覆盖。")],
         [P("滚动成立的唯一前提是：算第 k 阶段时，所有用到的第 k−1 阶段值都已定稿——这就强迫 k 待在最外层。")]),
        ("四点反例：k 放里层为何漏算",
         [P("4 点 3 边 <code>1→3→4→2</code>（权均为 1，答案 d(1,2) = 3）。若写 <code>for i for j for k</code>，"
            "算 (1,2) 时 <code>f[1][4]</code> 尚未算到（仍为 INF），于是 <code>f[1][2]</code> 永远停在 INF。"),
          DIAG("compare", cap="k 放外层还是放里层：4 个点、3 条边 1→3→4→2，d(1,2) 一个给 3 一个给 INF",
               left=("k 在最里层（错）", [
                   "算 (i=1, j=2) 时整条循环里需要 f[1][4]",
                   "f[1][4] 要等 j=4 那一趟才算出来，此刻还是 INF",
                   "f[1][2] 永远停在 INF，小样例常常看不出来"]),
               right=("k 在最外层（对）", [
                   "k=3 时借 3 号点把 f[1][4] 更新成 2",
                   "k=4 时 f[1][2] = f[1][4] + 1 = 3",
                   "按阶段推进，用到的 f 值都是上一阶段的定稿"]))],
         [P("反例证明 k 的顺序不是习惯问题，而是 DP 阶段推进的硬约束。")]),
    ],
    [P("<b>k 必须最外层，对角线初始化为 0，重边取 min</b>；n ≤ 500 内 O(n³) 稳过。")],
    cover="覆盖：Floyd 阶段滚动 / k 放里层反例",
    think=[
        ('把 Floyd 的 (min, +) 换成 (max, min) 会得到什么？（提示：最大瓶颈路，答案是“路径上最小边权的最大值”。）为什么同一套循环换成 (max, +) 求最长路就不行了？',
         '(max, min) 得到<b>最大瓶颈路</b>：让路径上最小的那条边尽量大（最大生成树上的路径就取到这个值）。它成立是因为 max 对 min 满足分配律，k 维滚动的前提（加入中转点不会让已有答案变差）也保持。(max, +) 求最长路不行：有正环时答案无界；就算排除正环，“最长简单路径”也是 NP-hard 的（Hamilton 路径可以归约到它），不可能有 O(n³) 的做法。常见错路：把 Floyd 的 min 直接换成 max 就交——在 DAG 上碰巧对，一般图上错得无声无息。'),
    ],
))

SEC.append(WALK(
    "用法 · 全源最短路：Floyd 三重循环一次算出所有点对",
    [P("需求：一次算出所有点对最短距离（3 点 3 边 <code>1→2(2), 1→3(5), 2→3(1)</code>，绕 2 后 <code>d(1,3)=3</code>）。"),
     P('对应真题：<a href="https://www.luogu.com.cn/problem/P1119" target="_blank" rel="noopener">洛谷 P1119 灾后重建</a> '
       '<span class="badge diff">提高+/省选-</span> —— n ≤ 200 村庄在第 tᵢ 时刻修好，Q 次询问 t 时刻 x 到 y 最短路；'
       '利用 Floyd 的 k 阶段含义，随询问时间单调把 tᵢ ≤ t 的村庄作为新中转点推进一层 k 循环，总 O(n³ + Q)。')],
    [
        ("① 初始化（对角线 0、重边取 min）与一架多用",
         [C(r'''for (int i = 1; i <= n; ++i)
    for (int j = 1; j <= n; ++j) f[i][j] = (i == j ? 0 : INF);
for (int i = 0; i < m; ++i) {
    int u, v, w; cin >> u >> v >> w;
    f[u][v] = min(f[u][v], (long long)w);      // 重边取最小；无向图再补 f[v][u]
}
// 传递闭包：reach[i][j] = reach[i][j] || (reach[i][k] && reach[k][j]);
// 判负环：跑完检查是否存在 f[i][i] < 0''')],
         [P("漏掉 <code>f[i][i] = 0</code> 会让经过自身的转移全变 INF；重边直接赋值会覆盖更短边；同一三重循环换运算即可做传递闭包与判负环。")]),
        ("② 完整程序：输出整个距离矩阵",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 305;
const long long INF = (long long)4e18;
long long f[N][N];

int main() {
    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j)
            f[i][j] = (i == j ? 0 : INF);          // ★ 自己到自己是 0
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        f[u][v] = min(f[u][v], (long long)w);      // 有向边；无向图再补 f[v][u]
    }
    for (int k = 1; k <= n; ++k)                   // ★ 阶段：必须最外层
        for (int i = 1; i <= n; ++i) {
            if (f[i][k] == INF) continue;          // 剪枝：i 到不了 k，这一层白算
            for (int j = 1; j <= n; ++j)
                if (f[i][k] + f[k][j] < f[i][j])
                    f[i][j] = f[i][k] + f[k][j];
        }
    for (int i = 1; i <= n; ++i) {
        for (int j = 1; j <= n; ++j) {
            if (f[i][j] == INF) cout << "INF";
            else cout << f[i][j];
            cout << " \n"[j == n];
        }
    }
    return 0;
}''', "完整代码（C++17）")],
         [P("n = 305 时矩阵仅占 744 KB；n ≤ 500 稳过，n ≥ 1000 时 O(n³) = 10⁹ 必超时。")]),
    ],
    [P("<b>题型特征</b>：全源最短路、n ≤ 300~500 稠密图、按时间逐步开放中转点（P1119）、传递闭包、小图判负环。"),
     P("<b>复杂度</b>：O(n³) 时间、O(n²) 空间。"),
     L(["k 写进 i、j 里层导致部分点对停在 INF；",
        "忘写 <code>f[i][i] = 0</code> 或把整张矩阵清 0；",
        "重边直接覆盖未取 <code>min</code>。"])],
    cover="覆盖：Floyd 落地 / 重边与对角线 / 传递闭包",
    tags=["模型：全源最短路（Floyd）", "O(n³)", "坑：k 必须最外层"],
))

# ================================================================ 主题三：负权边与 Bellman-Ford
SEC.append(INTRO(
    "负权最短路：Dijkstra 的失效边界与 Bellman-Ford",
    what=[
        P("出现负权边时，“沿最短路距离不减”失效：<b>带 <code>vis</code> 锁死（弹出即确定）的 Dijkstra 会直接 WA</b>，"
          "而<b>不加 <code>vis</code> 的懒删除版虽能收敛但退化到 O(nm) 级别</b>。无向图只要含一条负边就必成负环（来回刷到 −∞）。"),
        P("<b>Bellman-Ford</b> 每轮扫全部 m 条边做松弛：无负环时任意最短路至多 n−1 条边，故 n−1 轮必收敛；"
          "若第 n 轮仍有边能松弛，即证明存在可达负环。"),
    ],
    can=[
        L(["处理含负权有向图的单源最短路并顺手判负环，时间 O(nm)（n ≤ 2000, m ≤ 3000 稳过）；",
           "队列优化版即 SPFA，平均快但最坏仍 O(nm)，易被构造网格/菊花图卡死。"]),
    ],
    frame=[
        C(r'''// 三点反例：1→2(2), 1→3(5), 3→2(-4)
// 加 vis 的 Dijkstra 先弹出 2 并锁死为 2，错过 1→3→2 = 1（WA）

// Bellman-Ford：跑 n 轮松弛，第 n 轮还能松弛即有负环
bool neg = false;
for (int i = 1; i <= n; ++i)
    for (int j = 0; j < m; ++j)
        if (dist[e[j].u] != INF && dist[e[j].u] + e[j].w < dist[e[j].v]) {
            dist[e[j].v] = dist[e[j].u] + e[j].w;
            if (i == n) neg = true;
        }''', "负权反例与 Bellman-Ford 核心框架"),
    ],
    cover="覆盖：负权失效边界 / 无向负边推论 / Bellman-Ford 框架",
))

SEC.append(WALK(
    "用法 · 负权边：Dijkstra 的失效边界与 Bellman-Ford",
    [P("需求：三点负权图 <code>1→2(2), 1→3(5), 3→2(-4)</code>（源点 1），正确最短路 <code>0 1 5</code>（带 vis 的 Dijkstra 错给 <code>0 2 5</code>），并能检测负环。"),
     P('对应真题：<a href="https://www.luogu.com.cn/problem/P3385" target="_blank" rel="noopener">洛谷 P3385 负环</a> '
       '<span class="badge diff">普及/提高-</span> —— n ≤ 2000 点、m ≤ 3000 条边的有向图，判断从 1 出发能否走到负环（输出 YE5 / N0）；'
       'Bellman-Ford 跑满 n 轮看第 n 轮是否仍有松弛即得解，O(nm) ≈ 6×10⁶。')],
    [
        ("① 分清两种 Dijkstra 写法的失效方式 + 无向负边推论",
         [C(r'''// 加 vis 锁死版：弹出 2 后 vis[2]=true，后续 3→2(-4) 被挡掉 → WA
// 懒删除无 vis 版：3→2 把 2 重新压入堆，答案收敛但复杂度退化为 O(nm) → TLE
// 无向负边 (u, v, -3)：u↔v 来回走一次权 -6，必成负环 → 最短路为 -∞''')],
         [P("准确记住两句话：<b>加 vis 版错在答案，懒删除版错在复杂度</b>；无向图只要有一条负边就不存在有限最短路。")]),
        ("② 完整程序：Bellman-Ford 求负权最短路并判负环",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
const long long INF = (long long)4e18;
int n, m, s;
struct Edge { int u, v; long long w; } e[N];
long long dist[N];

int main() {
    cin >> n >> m >> s;
    for (int i = 0; i < m; ++i) cin >> e[i].u >> e[i].v >> e[i].w;
    for (int i = 1; i <= n; ++i) dist[i] = INF;
    dist[s] = 0;

    bool neg = false;
    for (int i = 1; i <= n; ++i)                 // n 轮：第 n 轮还能松弛就是有负环
        for (int j = 0; j < m; ++j)
            if (dist[e[j].u] != INF && dist[e[j].u] + e[j].w < dist[e[j].v]) {
                dist[e[j].v] = dist[e[j].u] + e[j].w;
                if (i == n) neg = true;
            }

    if (neg) { cout << "NEGATIVE CYCLE\n"; return 0; }
    for (int i = 1; i <= n; ++i) {
        if (dist[i] == INF) cout << "INF";
        else cout << dist[i];
        cout << " \n"[i == n];
    }
    return 0;
}''', "完整代码（C++17）")],
         [P("必须判 <code>dist[u] != INF</code> 防止不可达点经负边把 INF 变小；输入三点样例输出 <code>0 1 5</code>。")]),
    ],
    [P("<b>题型特征</b>：边权可负、判断可达负环、收益/花费混合的最短路。"),
     P("<b>复杂度</b>：O(nm)；稠密小图也可用 Floyd 检查 <code>f[i][i] &lt; 0</code>。"),
     L(["判负环只跑 n−1 轮漏掉第 n 轮；",
        "未判 <code>dist[u] != INF</code> 导致不可达点被负边伪松弛；",
        "存在负环时仍直接输出 <code>dist</code>。"])],
    cover="覆盖：负权反例 / 无向负边 / Bellman-Ford 判负环",
    tags=["模型：负权最短路（Bellman-Ford）", "O(nm)", "坑：无向图负边必负环"],
))

# ---------------------------------------------------------------- 易错
SEC.append(WARN("本节的 8 个坑，每个都有具体症状", [
    "dist 用默认值 0 初始化（全局数组、或 <code>vector&lt;ll&gt; dist(n + 1)</code>）：所有点都“已到达且距离 0”，"
    "一条边也松弛不动，输出一整行 0 → <b>WA</b>。这是本节第一大坑。",
    "INF 取得太小（如 1e9）：真实最短路超过 1e9 时会被当成“不可达”，输出 1000000000 → <b>WA</b>。"
    "INF 取 INT_MAX：<code>INF + w</code> 溢出成负数，负数被当成更短的路 → <b>WA</b>。",
    "删掉 <code>if (d != dist[u]) continue;</code>：答案仍对，但过期记录也会去扫一遍所有出边，"
    "高度数点被反复更新时工作量成倍上涨 → <b>TLE</b>。",
    "pair 写成 <code>{u, d}</code>（点号在前）：堆顶变成“点号最小的记录”，距离没参与比较，"
    "复杂度退化到 SPFA 级别，构造数据 → <b>TLE</b>；若你还加了“弹出即确定”的 vis，则直接 <b>WA</b>。",
    "忘记写 greater（用默认大根堆）：每次取当前<b>最大</b>距离的点，和“取最小即确定”完全相反。"
    "小数据可能因为反复入堆而碰巧收敛，一旦加 vis 就 <b>WA</b> —— 这种“样例能过”的隐患最危险。",
    "Floyd 的 k 循环写进 i、j 里层：部分点对停在 INF 或偏大 → <b>WA</b>，而且小样例常常是过的。",
    "Floyd 忘记 <code>f[i][i] = 0</code>：经过自己的转移全部失效（INF + x 还是 INF），答案偏大 → <b>WA</b>；"
    "反过来，用 0 初始化整个矩阵会得到“任意两点距离都是 0” → <b>WA</b>。",
    "用 int 存 dist：n = 10³、w = 10⁴ 时单程才 10⁷，看着够；但 n、w 各放大十倍就是 10⁹ 出头，"
    "再加一条边就溢出成负数 → <b>WA</b>。统一 long long，代价只是一点内存。",
]))

SEC.append(REPRO("关掉页面，从空文件把 P4779 敲一遍并提交。",
                 "自测数据就用样例：<code>4 6 1</code> 加 6 条边，答案应为 <code>0 2 4 3</code>。"
                 "手推一遍 Dijkstra 的出堆顺序（1 → 2 → 4 → 3），再和程序打印的对照。",
                 "改一改①：把 dist 的初值从 INF 改成 0，重跑样例。输出会变成一行 0 ——"
                 "亲眼确认“默认 0 等于宣布所有点都可达”。",
                 "改一改②：删掉 <code>if (d != dist[u]) continue;</code>，在 while 里加一个计数器统计出堆次数。"
                 "同一组数据对比加不加这一行时堆里到底弹了多少条过期记录。",
                 "改一改③：把 <code>greater&lt;...&gt;</code> 整段删掉（变成默认大根堆），重跑样例。"
                 "答案可能仍然正确 —— 想清楚为什么（提示：每次改进都会重新入堆），"
                 "以及为什么一旦加上“弹出即确定”的 vis 就会错。",
                 "改一改④：把 Floyd 代码里的 k 循环挪到 i、j 里面，用 4 个点、3 条边 "
                 "<code>1 3 / 3 4 / 4 2</code>（权都是 1）测 d(1, 2)。正确答案 3，错写法给 INF。"))

# ---------------------------------------------------------------- 数学补给
M = MATH("无穷大怎么选、复杂度怎么估、k 为什么必须在外层", [
    P("先解决最容易出错的小事：<b>INF 要同时满足三条</b>。"
      "① 比任何可能的最短路都大；② <code>INF + w</code> 不溢出；③ <code>INF + w</code> 仍要远大于任何真实路径，"
      "这样“不可达”的点不会因为加了一次边权就变成“可达”。"),
    P("若最短路长度的上界是 L = (n − 1)·w<sub>max</sub>，取 INF &gt; L 就够了。"
      "P4779 里 Σw ≤ 10⁹，所以 L ≤ 10⁹，INF = 10⁹ + 1 都行；但习惯上写 4e18。"),
    T(["选法", "数值", "两倍是否溢出", "适用"], [
        ["0x3f3f3f3f（int）", "1061109567", "2122219134 &lt; 2³¹−1，安全", "int 版最短路，最常用"],
        ["INT_MAX（int）", "2147483647", "溢出成负数，危险", "不要用"],
        ["4e18（long long）", "4×10¹⁸", "8×10¹⁸ &lt; 9.22×10¹⁸，安全", "long long 版"],
        ["1e18（long long）", "10¹⁸", "2×10¹⁸，安全", "也常用，但要确认 L &lt; 10¹⁸"],
    ]),
    P("再看复杂度怎么估，这是选算法的唯一依据。记 (n + m) log m 里的 log 按 18 算（m = 2×10⁵）："),
    T(["n", "m", "一次 Dijkstra", "n 次 Dijkstra（全源）", "Floyd n³"], [
        ["500", "10⁵", "1.7×10⁶", "8.5×10⁸", "1.25×10⁸"],
        ["10³", "10⁴", "1.4×10⁵", "1.4×10⁸", "10⁹"],
        ["10⁵", "2×10⁵", "5.4×10⁶", "5.4×10¹¹", "10¹⁵"],
    ]),
    P("表里最值得盯的是第一行：<b>n = 500 的稠密图上，Floyd 比“跑 500 次 Dijkstra”快 7 倍</b>。"
      "原因很朴素：Floyd 的内层只有一次加法、一次比较、一次赋值，而 Dijkstra 每次出堆都要做 log 级别的比较，"
      "常数大得多。所以“Dijkstra 一定比 Floyd 快”是错的 —— <b>看 n、m 的比例</b>。"),
    P("最后解释 k 循环的位置。Floyd 是一个 DP：阶段 k 表示“允许用编号 ≤ k 的点当中转”。"
      "转移只从 k−1 层来，所以必须<b>按层推进、层层算完</b>。k 放里层，等于在用“还没算好的中间结果”做转移，"
      "某些点对就会停留在旧值上。"),
    P("换个角度也说得通：最短路满足三角不等式 d(i, j) ≤ d(i, k) + d(k, j)。"
      "松弛就是把违反它的估计值改小。Floyd 的第 k 轮做完时，所有“只允许 1..k 当中间点”的三角不等式都成立；"
      "k 从 1 跑到 n，所有可能的中转点都被检查过一遍，留下的就是最短路。"),
    P("顺带两条能直接用的结论：<b>①</b> 跑完看 f[i][i] &lt; 0 就是在判负环；"
      "<b>②</b> 把 (min, +) 换成 (or, and) 就得到传递闭包 —— 同一个三重循环骨架，两种语义。"
      "这也是“矩阵乘法式”算法的开端：Floyd 本质上是 (min, +) 半环上的矩阵乘方。"),
])

CHECK = [
    "能不看资料默写堆优化 Dijkstra：dist 初始化、堆、弹出、懒删除、松弛、入堆。",
    "能说清为什么 first 必须是距离，并解释“取最小即确定”的证明中哪一步用到了非负权。",
    "能写出 0x3f3f3f3f 与 4e18 两种 INF，并说明为什么 INT_MAX 不行。",
    "能默写 Floyd 三重循环，并给出一个“k 放里层就错”的具体图。",
    "能举出三点反例说明负权边为什么让 Dijkstra 失效，并知道这种情况该换什么算法。",
    "拿到一道题，能根据 n、m 的大小在 Dijkstra、Floyd、n 次 Dijkstra 之间做出选择并说出理由。",
]

CH2 = CH(
    "牛的旅行 Cow Tours", "P1522", "提高-/提高", "https://www.luogu.com.cn/problem/P1522",
    [P("农场里有 n 个牧区，编号 1..n，每个牧区有自己的坐标，某些牧区之间有路直接相连。"
       "如果两个牧区能通过若干条路互相到达，就说它们属于同一片<b>牧场</b>（即连通块）。"
       "一片牧场的<b>直径</b>是这片牧场里最远的两个牧区之间的最短距离。"),
     P("目前至少有两片牧场互不连通。现在要<b>恰好修一条路</b>，连接两个不同牧场里的牧区，"
       "使连通后的新牧场直径尽可能小。求这个最小直径。"),
     P("输入格式：第一行一个整数 n（1 ≤ n ≤ 150）；接下来 n 行，每行两个整数 x、y（0 ≤ x, y ≤ 10⁵），表示牧区坐标；"
       "接下来 n 行，每行 n 个数字（0 或 1），给出对称邻接矩阵——第 i 行第 j 列为 1 表示 i、j 之间有直接道路。"),
     P("输出格式：一行一个实数，表示新牧场直径的最小值，保留六位小数。")],
    hint=["两个概念要分清：牧区是最小单位，牧场是连通的牧区集合；直径是<b>同一片牧场内</b>最远两点的最短路。"
          "n ≤ 150，能不能一次算出所有点对的距离？",
          "Floyd 之后，每个牧区到「自己这片牧场里最远那个点」的距离可以直接扫出来，记为 mx[i]；"
          "一片牧场的直径就是这片牧场里 mx 的最大值。",
          "新修 i–j 之后，新直径只可能是三种情况之一：左牧场原直径、右牧场原直径、"
          "或者「先走到 i，跨过新路到 j，再往右边最远处走」。三者取最大，再对所有 (i, j) 取最小。"],
    idea=["<b>① 全源最短路。</b>n ≤ 150，Floyd 三重循环 O(n³) = 3.4×10⁶，一次算出所有点对的距离。"
          "直接相连的两点边长取欧氏距离，不直接相连的设成 INF。",
          "<b>② 分牧场。</b>Floyd 跑完后 d[i][j] 仍然是 INF，说明 i、j 不同牧场；据此做一次 DFS 给每个点标上牧场编号。"
          "注意判据必须是「最短路还是 INF」，而不是「邻接矩阵上是 1」——后者只能看到直接相连。",
          "<b>③ 两个量。</b>mx[i] = max{ d[i][j] : j 与 i 同牧场 }；dia[c] = max{ mx[i] : i 属于牧场 c }。"
          "两者都是 O(n²) 扫出来。",
          "<b>④ 枚举新路。</b>对每一对不同牧场的点 i、j，新直径 = max( dia[ci], dia[cj], mx[i] + dist(i,j) + mx[j] )，"
          "取所有方案的最小值。dist(i,j) 是两点间的欧氏距离（新修的那条路）。",
          "<b>为什么新直径一定长这样。</b>连通后的最短路只有两种形态：完全在某片老牧场内，或者跨过新路。"
          "跨过的那条一定形如 a → i → j → b，其中 a 与 i 同牧场、b 与 j 同牧场，"
          "长度 = d(a,i) + dist(i,j) + d(j,b) ≤ mx[i] + dist(i,j) + mx[j]。两个上界都是可达的，所以新直径就是这三项的最大值。",
          "<b>复杂度。</b>Floyd 3.4×10⁶，标记与统计 O(n²)，枚举 O(n²)。n = 150 时总操作不到 10⁷，几十毫秒。",
          "<b>精度。</b>全程用 double，最后统一输出六位小数；不要在中间转成 int 或 float 存距离。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 155;
const double INF = 1e18;
int n;
double x[N], y[N];
double d[N][N];          // d[i][j]：i 到 j 的最短距离
double far[N];           // far[i]：i 到本牧场内最远点的距离
double dia[N];           // dia[c]：第 c 个连通块的直径
int comp[N];

void dfs(int u, int c) {  // 只沿“有路且连通”的边扩散，给连通块编号
    comp[u] = c;
    for (int v = 1; v <= n; ++v)
        if (comp[v] == 0 && d[u][v] < INF / 2) dfs(v, c);
}

int main() {
    scanf("%d", &n);
    for (int i = 1; i <= n; ++i) scanf("%lf%lf", &x[i], &y[i]);

    char s[N];
    for (int i = 1; i <= n; ++i) {
        scanf("%s", s + 1);
        for (int j = 1; j <= n; ++j) {
            if (i == j) d[i][j] = 0;
            else if (s[j] == '1') d[i][j] = hypot(x[i] - x[j], y[i] - y[j]);
            else d[i][j] = INF;
        }
    }

    for (int k = 1; k <= n; ++k)                 // Floyd：n <= 150，O(n^3) = 3.4e6
        for (int i = 1; i <= n; ++i) {
            if (d[i][k] > INF / 2) continue;
            for (int j = 1; j <= n; ++j)
                if (d[i][k] + d[k][j] < d[i][j]) d[i][j] = d[i][k] + d[k][j];
        }

    int cc = 0;
    for (int i = 1; i <= n; ++i)
        if (comp[i] == 0) dfs(i, ++cc);

    for (int i = 1; i <= n; ++i) {
        far[i] = 0;
        for (int j = 1; j <= n; ++j)
            if (d[i][j] < INF / 2 && d[i][j] > far[i]) far[i] = d[i][j];
    }
    for (int i = 1; i <= n; ++i)
        if (far[i] > dia[comp[i]]) dia[comp[i]] = far[i];

    double ans = INF;
    for (int i = 1; i <= n; ++i)                 // 枚举新修的那条路的两端
        for (int j = 1; j <= n; ++j) {
            if (comp[i] == comp[j]) continue;    // 必须连两个不同牧场
            double cur = far[i] + hypot(x[i] - x[j], y[i] - y[j]) + far[j];
            if (dia[comp[i]] > cur) cur = dia[comp[i]];    // 新直径不会小于原来的两段
            if (dia[comp[j]] > cur) cur = dia[comp[j]];
            if (cur < ans) ans = cur;
        }

    printf("%.6f\n", ans);
    return 0;
}''',
    explain=[
        ("d[i][j] = hypot(x[i] - x[j], y[i] - y[j]);",
         "直接相连的两点，边长就是欧氏距离。用 hypot 免得自己写 sqrt 时漏掉开方或写错平方。"),
        ("else d[i][j] = INF;", "不直接相连先当不可达，交给 Floyd 去拼。INF 取 1e18，加法不会溢出。"),
        ("dfs(i, ++cc)", "分牧场靠一次 DFS，判据是 d[u][v] < INF/2（最短路存在），不是邻接矩阵上的 1。"),
        ("if (far[i] > dia[comp[i]]) dia[comp[i]] = far[i];", "牧场直径 = 场里所有 far 的最大值。far 是「到本场最远点」，两者差一层 max。"),
        ("if (comp[i] == comp[j]) continue;", "题目要求新路连接两个<b>不同</b>牧场。同一牧场内修路不改变直径，却会让答案变小。"),
        ("if (dia[comp[i]] > cur) cur = dia[comp[i]];",
         "新直径必须同时不小于两片老牧场的直径——新路只是多了一条选择，不会让老距离变短。漏掉这一项答案偏小。"),
        ("printf(\"%.6f\\n\", ans);", "六位小数。double 有 15~16 位有效数字，n = 150、坐标 10⁵ 时精度足够。"),
    ],
    pitfalls=["把「牧区」当成「牧场」：n 是牧区数，牧场数是连通块个数，两者不是一个量。",
              "用邻接矩阵判连通块：绕两个点才连上的牧区会被漏掉，牧场数偏大、直径偏小 → WA。",
              "枚举 i、j 时不做牧场判断，或让 i == j：同一片牧场里的点对也参与了取最小，答案偏小。",
              "新直径只算 far[i] + dist + far[j]，忘了跟两片老牧场的直径取最大：样例就会差一截。"],
    sample="输入：\n8\n10 10\n15 10\n20 10\n15 15\n20 15\n30 15\n25 10\n30 10\n"
           "01000000\n10111000\n01001000\n01001000\n01110000\n00000010\n00000101\n00000010\n"
           "输出：\n22.071068",
)

CH = CH(
    "邮递员送信", "P1629", "普及/提高-", "https://www.luogu.com.cn/problem/P1629",
    [P("邮局在 1 号点，要送 n − 1 件东西到 2..n 号点。城市里所有道路都是<b>单行道</b>，共 m 条。"
       "邮递员每次只能带一件东西，送完必须返回邮局。"),
     P("求送完这 n − 1 件东西并最终回到邮局所需的最少总时间。"),
     P("输入格式：第一行两个整数 n、m；接下来 m 行，每行三个整数 u、v、w，表示从 u 到 v 有一条耗时 w 的单行道。"),
     P("输出格式：一行一个整数，表示最少总时间。"),
     P("数据范围：1 ≤ n ≤ 10³，1 ≤ m ≤ 10⁵，1 ≤ w ≤ 10⁴，保证任意两点互相可达。")],
    hint=["每次出门的路线是 1 → i，回程是 i → 1，n − 1 次出差互不影响。"
          "所以总时间就是 Σ(d(1, i) + d(i, 1))，不要想成“一条大回路”。",
          "d(1, i) 跑一次 Dijkstra 就全有了。d(i, 1) 要对 n − 1 个 i 各跑一次吗？想想上一节的反向建图。",
          "把所有边方向掉个头，在反图上从 1 跑一次 Dijkstra —— 反图上 1 到 i 的最短路，就是原图上 i 到 1 的最短路。",
          "注意答案的最大量级：单程最坏约 10³ × 10⁴ = 10⁷，累加 10³ 次就是 10¹⁰，必须 long long。"],
    idea=["<b>拆开算。</b>送第 i 件东西的过程是“1 → i，再 i → 1”，与其他件无关，"
          "所以总时间 = Σ<sub>i=2..n</sub> ( d(1, i) + d(i, 1) )。两次 Dijkstra 就能得到全部 2(n − 1) 个值。",
          "<b>第一遍：正图。</b>以 1 为源点跑 Dijkstra，得到 distA[i] = d(1, i)。",
          "<b>第二遍：反图。</b>建一张把所有边反向的图，同样以 1 为源点跑 Dijkstra。"
          "反图上一条 1 → x<sub>1</sub> → … → i 的路径，在原图上正好是 i → … → x<sub>1</sub> → 1 的路径，长度相同。"
          "所以 distB[i] = d(i, 1)。",
          "<b>为什么不能只跑一遍。</b>正图给出的是“从 1 出发到各点”，"
          "而“从各点回到 1”在有向图里是完全不同的问题（单行道，去得回不得）。"
          "对每个点各跑一次是 O(n m log n) = 10³ × 10⁵ 量级，会超时；反图把它压回一次。",
          "<b>复杂度。</b>两遍堆优化 Dijkstra，O((n + m) log n)，n = 10³、m = 10⁵，约 2×10⁵ × 17 ≈ 3.4×10⁶ 次操作。",
          "<b>为什么不用 Floyd。</b>n = 10³ 时 10⁹ 次内层操作，超时；而且我们只需要 1 到各点、各点到 1 这两批值，"
          "Floyd 算的 10⁶ 个点对里绝大多数用不上。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

typedef long long ll;
const int N = 1005;
const ll INF = (ll)4e18;

int n, m;
vector<vector<pair<int,int>>> g, rg;   // g: 正图, rg: 反图
ll distA[N], distB[N];

// 从 s 出发的单源最短路，结果写进 d[1..n]
void dijkstra(vector<vector<pair<int,int>>> &gr, int s, ll *d) {
    for (int i = 1; i <= n; ++i) d[i] = INF;   // 全部先当不可达
    d[s] = 0;
    priority_queue<pair<ll,int>, vector<pair<ll,int>>, greater<pair<ll,int>>> pq;
    pq.push({0, s});
    while (!pq.empty()) {
        auto [du, u] = pq.top();
        pq.pop();
        if (du != d[u]) continue;              // 懒删除：过期记录
        for (auto &e : gr[u]) {
            int v = e.first, w = e.second;
            if (du + w < d[v]) {
                d[v] = du + w;
                pq.push({d[v], v});
            }
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    g.resize(n + 1);
    rg.resize(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});        // 正图：u → v
        rg[v].push_back({u, w});       // 反图：v → u，方向必须掉头
    }

    dijkstra(g, 1, distA);             // d(1, i)
    dijkstra(rg, 1, distB);            // 反图上从 1 出发 = 原图上 i 到 1

    ll ans = 0;
    for (int i = 2; i <= n; ++i)       // 1 号点是邮局自己，不算
        ans += distA[i] + distB[i];
    cout << ans << "\n";
    return 0;
}''',
    explain=[
        ("rg[v].push_back({u, w});",
         "全题的转折点。原边 u → v 在反图里存成 v → u，权值不变。这样“反图上 1 能到 i”就等价于"
         "“原图上 i 能到 1”，一次 Dijkstra 顶掉 n − 1 次。"),
        ("void dijkstra(vector<vector<pair<int,int>>> &gr, int s, ll *d)",
         "同一个函数跑两张图：传引用避免复制整张图，数组用指针传入 <code>ll *d</code>，"
         "传 <code>distA</code> 这种全局数组时会自动退化成指针。"),
        ("ans += distA[i] + distB[i];",
         "第 i 件东西的总耗时是“去 + 回”。i 从 2 开始，因为 1 号点是邮局，没有东西要送给自己。"),
        ("ll ans = 0;",
         "最大量级：单程最坏 (n − 1) × w = 999 × 10⁴ ≈ 10⁷，累加 999 次约 10¹⁰ —— "
         "超过 int 上限 2.1×10⁹，必须 long long。这是本题最容易漏的一处。"),
        ("for (int i = 1; i <= n; ++i) d[i] = INF;",
         "每次调用先重置。这里没写 0 而是 INF：写 0 就等于宣布“所有点距离 0”，一条边都松弛不动。"),
        ("if (du != d[u]) continue;",
         "懒删除。u 的距离每被改进一次就会 push 一份记录，堆里可能躺着好几份，"
         "只有 du == d[u] 的那份是最新的。"),
        ("if (du + w < d[v])",
         "松弛用本次弹出的 du 而不是 d[u]。通过懒删除后两者相等，但用 du 少一次数组访问，也更清楚。"),
        ("g.resize(n + 1); rg.resize(n + 1);",
         "开 n + 1 条空表，下标 1..n 直接用。两个 vector 分别在 main 里 resize，"
         "因为点数要到读入之后才知道。"),
        ("cout << ans << \"\\n\";",
         "只有一个整数，末尾换行。不要顺手输出“最少时间是：”这类提示语 —— 那会直接 WA。"),
    ],
    pitfalls=["把“回程”当成“去程”：只跑一遍正图，用 distA[i] 乘 2 当答案。有向图里两个方向的距离一般不同，必须建反图。",
              "反图加边时又写成 <code>rg[u].push_back({v, w})</code>：反图变成了正图的复制品，"
              "第二遍 Dijkstra 算的还是 d(1, i)，答案偏小。",
              "答案用 int：单程最坏 10⁷，累加 10³ 次约 10¹⁰，溢出成负数 → WA。累加与 dist 统一 long long。",
              "把单行道当无向边、每条边加两次：反向边凭空出现，去程和回程的距离都会变小 → WA。"],
    sample="自测小样例：\n输入：\n3 4\n1 2 1\n2 1 1\n1 3 5\n3 1 5\n输出：\n12",
)

PORTAL = {
    "course": "图论入门",
    "mark": "\u25c8",
    "home": "../../\u6570\u5b66\u5206\u533a/\u56fe\u8bba/index.html",
    "intro": "最短路本质是「路的代价」。本节的 Dijkstra 与 Floyd 建立在「路」这个概念上，"
             "《图论入门》先把路、圈、连通讲透，再看带权之后贪心为什么成立、负权为什么失效。",
    "links": [
        ("1.2", "路、圈与连通性",
         "../../\u6570\u5b66\u5206\u533a/\u56fe\u8bba/sections/1-2.html",
         "路的定义与长度、BFS 求无权最短路\u2014\u2014Dijkstra 的直觉来源"),
    ],
}

LESSONS = [LESSON(
    61, "最短路：Dijkstra 与 Floyd",
    "把 BFS 的队列换成按 dist 排序的小根堆：Dijkstra 靠“每次取 dist 最小的点”做到 O((n + m) log n)，"
    "Floyd 用三重循环一次算出所有点对。重点是懒删除、INF 的选法，以及 k 循环为什么必须最外层。",
    75, ["Dijkstra", "Floyd", "堆优化"], "提高-",
    SEC, math=M, portal=PORTAL, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》第 0x61 节：最短路",
          "《算法竞赛试炼场：洛谷 300 题精析》最短路章：堆优化与懒删除",
          "洛谷 P4779、P1629 题解区的高赞思路"],
)]
