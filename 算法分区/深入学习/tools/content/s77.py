# -*- coding: utf-8 -*-
"""第 12 节 · 图论进阶：最短路、分层图与连通性"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SECTION = LESSON(
    id=77,
    title="图论进阶：最短路、分层图与连通性",
    level="CF2000–2300",
    summary=("2000 分往上的图论，考的不再是「会不会写 Dijkstra」，而是「状态够不够」："
             "马、钱、已经打了几只怪，都得塞进点里。这一节用四道真题把这件事练成条件反射。"),
    minutes=180,
    tags=["最短路", "分层图", "优先队列", "构造"],

    intro=[
        P("这一节不教模板。Dijkstra、BFS、并查集你都会写了，写不出 2000 分的图论题，"
          "原因通常不是「算法不会」，而是<b>状态没建对</b>：题面里多了一个跟位置无关、"
          "却决定后面每一步的量，你没把它塞进点里，于是只能对着原图硬跑，怎么跑都不对。"),
        L([
            "<b>信号 1</b>：题面里有一个「开关」——有没有马、有没有钥匙、是不是已经翻过面。"
            "→ 分层图，把开关变成点的一维。",
            "<b>信号 2</b>：状态里的某个量是「我身上还有多少钱」「我见过的最好的收益是多少」。"
            "→ 状态记成 <code>(位置, 这个量)</code>，值记成二元组，比大小要先定优先级。",
            "<b>信号 3</b>：题目问「能不能」，而过程天然是「能打就打，打不动就卡住」。"
            "→ 贪心 + 小根堆，固定起点的版本几乎不用想。",
            "<b>信号 4</b>：要你输出一整个方案，而答案是一个「最大/最小值」。"
            "→ 先猜这个值等于某个最短路（或最小割），把它证出来，再照着最短路分层构造。",
        ]),
        P("四道题按这个顺序串起来：2014E 给「有没有马」加一维，是最标准的分层图；"
          "1801D 给「最赚钱的城市」加一维，难在<b>两个状态怎么比大小</b>；"
          "1842D 反过来，把最短路当成答案本身，再拿它当构造的图纸；"
          "1810E 是这节的挑战题，表面上是「换个起点再跑一遍」，实际上是「怎么证明你那批点可以永久划掉」。"),
        P("一句提醒：这一节的两道 2100（1801D、1810E）代码都不长，难在<b>为什么可以这么剪枝</b>。"
          "先把样例跑通，再回来读那两段「为什么」——跳过证明直接抄代码，比赛里换个包装就又不认识了。"),
    ],

    derives=[
        DERIVE(
            "分层图：把额外状态放进点里",
            [P("2014E 里，同一条边有两个长度：走着过去是 <code>w</code>，骑着马是 <code>w/2</code>。"
               "你要是直接对原图跑 Dijkstra，等于假设「全程都按更快的那个速度走」——"
               "可你手上根本没马。"),
             P("难点不在最短路，在于<b>「我现在有没有马」这件事会影响后面每一条边的长度</b>。"
               "这种「跟位置无关、却决定未来」的量，就是分层图要处理的东西。")],
            [
                ("先问一句：未来由什么决定",
                 [P("站在点 <code>v</code> 上，往后怎么走只取决于两件事：我在哪、我有没有马。"
                    "至于我是怎么走到 v 的、已经花了几秒，跟未来一点关系都没有。"),
                  P("所以状态写成 <code>(v, 0/1)</code>：0 是还没上马，1 是已经骑着。")],
                 [P("注意「已经花了多久」不在状态里——它是我们要求的答案，不是决定未来的信息。"
                    "<b>状态只放「决定未来的量」</b>，多放一个，状态数就白翻一倍。")]),
                ("把状态画成一张新图",
                 [P("原来的 n 个点变成 2n 个点；每条无向边 <code>(u,v,w)</code> 变成两组有向边："),
                  C(r'''(u,0) --w----> (v,0)     还没马，只能走路
(v,0) --w----> (u,0)
(u,1) --w/2--> (v,1)     已经骑着，全程减半
(v,1) --w/2--> (u,1)'''),
                  P("另外，如果 <code>u</code> 有马，加一条 0 权边 <code>(u,0) --0--> (u,1)</code>："
                    "上马不花时间。")],
                 [P("0 权边不破坏 Dijkstra——Dijkstra 只要求边权<b>非负</b>，0 完全合法。"
                    "它表达的是「在同一个点上换状态」，不消耗时间。")]),
                ("在新图上验证样例第 5 组",
                 [P("数据：3 个点，边 <code>1-2</code> 权 4、<code>1-3</code> 权 16，马在 2 号点，"
                    "Marian 从 1 号出发。"),
                  P("在分层图上走：<code>(1,0) →4→ (2,0) →0→ (2,1) →2→ (1,1) →8→ (3,1)</code>，"
                    "总长 <code>4+0+2+8 = 14</code>。"),
                  P("而全程走路的 <code>(3,0)</code> 距离是 <code>4+16 = 20</code>。取小的：14，"
                    "正好是样例第 5 组的输出 14。"),
                  P("骑马段为什么是 2 和 8？边权 4 和 16 减半——题目保证 w 全是偶数，"
                    "减半之后还是整数，不用 double。")],
                 [P("这一步是分层图最值钱的地方：<b>它把「两个不同的速度」变成了一张普通的图</b>，"
                    "之后你只需要跑一遍你最熟的那个 Dijkstra。")]),
                ("多一维的代价",
                 [P("点数 ×2（状态从 <code>v</code> 变成 <code>(v,0/1)</code>），"
                    "边数 ×2（每条边两层各存一份）。Dijkstra 还是 <code>O((n+m) log n)</code>，"
                    "只是常数变成两倍。"),
                  P("这题的 0/1 状态特别简单，所以还有一个更省事的写法：先跑一遍普通 Dijkstra 得到"
                    "「走到每个点要多久」，再以所有马点为源、以「走到它的时间」为初始距离，"
                    "在「边权减半」的图上跑一遍多源 Dijkstra。两遍拼起来就是答案，"
                    "连 2n 个点都不用显式建出来。")],
                 [P("两种写法等价。显式建 2n 个点更好理解，多源两遍更好写——"
                    "本节的题解用的是后者，因为它的状态只有 0/1，拆开来反而更短。")]),
            ],
            [P("<b>分层图 = 把 <code>(位置, 附加状态)</code> 当成新图的点，重新连边。</b>"
               "附加状态必须满足一条：它和位置一起，决定了未来的一切。"),
             P("以后判断要不要加维度，就问一句：<b>同一个点、两种不同的「历史」，会不会导致两种不同的走法？</b>"
               "会，就加；不会，就别加——状态多一维，时间就多一个乘数。")],
            cover="覆盖：状态=位置+决定未来的量 / 0 权换层边 / 状态数乘几倍",
            think=[
                ("状态里到底放什么、不放什么，怎么判断？",
                 "<b>结论</b>：只放「和位置一起能决定未来」的量；已经花掉的时间、走过的路径都不放。"
                 "<b>理由</b>：状态是信息的压缩，两个不同的真实历史，只要对未来的影响完全一样，"
                 "就可以合并成同一个状态——这正是 Dijkstra 能重复利用 <code>d[v]</code> 的原因。"
                 "<b>常见错路</b>：把「上一步从哪来」也塞进去，状态数翻倍，实际上对答案毫无帮助；"
                 "反过来漏掉「有没有马」，就会在同一张图上混着两种速度算。"),
                ("0 权边为什么不会让 Dijkstra 出错？",
                 "<b>结论</b>：只要边权非负就没事，0 是合法的。"
                 "<b>理由</b>：Dijkstra 的证明只用到「沿路走不会变短」，0 权边满足 <code>w ≥ 0</code>；"
                 "同一层里 0 权边最多让两个状态距离相等，不会产生矛盾。"
                 "<b>常见错路</b>：以为必须正权，于是把换层边的权设成 1，答案整体偏移；"
                 "或者反过来，在负权图上硬跑 Dijkstra——那才是真的会错。"),
            ]),

        DERIVE(
            "Dijkstra 的贪心：凭什么弹出就能定死",
            [P("Dijkstra 的骨架简单得可疑：每次从堆里取「当前距离最小」的点，拿它去松弛邻居，"
               "取出来就再也不改了。凭什么？万一后面绕一圈更短呢？")],
            [
                ("先把「已确定」围成一个圈",
                 [P("维护集合 S：已经弹出、距离已定的点。归纳假设是：S 里每个点的 d 都是真正的最短路。"),
                  P("现在从堆里弹出 u，它是所有<b>未定</b>点里 d 最小的。要证：d[u] 就是最终答案。")],
                 [P("这个「归纳假设」是整个证明的地基：我们不是一次证明所有点，而是"
                    "「每次弹出一个点，保证它不影响已经定好的那些」——这就是为什么弹出来的点可以永久定死。")]),
                ("任何一条更好的路，都会在某个时刻露馅",
                 [P("假设存在一条更短的路 P 到 u。它从起点出发、终点是 u，中间必然有一步是"
                    "「第一次离开 S」。设这一步是 <code>x → y</code>，其中 <code>x ∈ S</code>、<code>y ∉ S</code>。"),
                  P("那么 P 的长度 ≥ <code>d[x] + w(x,y)</code>（因为 d[x] 已经是 x 的最短路了，"
                    "P 走到 x 那一段不会比它更短）。而 <code>d[x] + w(x,y)</code> 本身是 y 的一条候选路径，"
                    "所以 <code>d[y] ≤ d[x] + w(x,y)</code>。"),
                  P("又因为 <code>w ≥ 0</code>，<code>d[y] ≤ P 到 y 的那段长度 ≤ P 的总长 &lt; d[u]</code>。"
                    "可 u 是所有未定点里 d 最小的，<code>d[y] &lt; d[u]</code> 直接矛盾。")],
                 [P("整段只用了两个条件：<b>边权非负</b>（w ≥ 0）、<b>u 是当前最小</b>。"
                    "把任何一个拿掉，证明立刻断——下面的负权反例就是这么来的。")]),
                ("拿本节的玩具图跑一遍，看它怎么工作",
                 [P("图：5 个点 6 条边，<code>(1,2,7) (1,3,9) (2,3,10) (2,4,15) (3,4,11) (4,5,6)</code>。"
                    "从 1 号点出发。"),
                  C(r'''弹出 1 (d=0) : 2 <- 7, 3 <- 9
弹出 2 (d=7) : 3 不变 (7+10 > 9), 4 <- 22
弹出 3 (d=9) : 4 <- 20 (9+11 < 22)
弹出 4 (d=20): 5 <- 26
弹出 5 (d=26): 结束'''),
                  P("注意第三行：4 号点的估计从 22 被改小到 20。这时候 4 <b>还没弹出</b>，"
                    "改小完全合法。而已经弹出的 1、2、3 一次都没被改小——这正是上面那条证明保证的。")],
                 [P("如果 4 号点弹出、定死之后又冒出一条 20 的路，那就真的错了。"
                    "Dijkstra 的全部正确性，就压在这句「不会发生」上。")]),
                ("负权为什么不行：一个具体反例",
                 [P("三个点：<code>1→2</code> 权 1、<code>2→3</code> 权 −5、<code>1→3</code> 权 0。"),
                  C(r'''初始 d = [0, 1, 0]
弹出 3 (d=0) -> 定死
但真正的 1->3 最短路是 1->2->3 = -4'''),
                  P("弹出 3 的时候，2 还没被处理，那条 −5 的边还没被用到。"
                    "w ≥ 0 一破，第二步里的「d[y] ≤ 路程长度」就不成立了。负权请换 Bellman-Ford / SPFA。")],
                 [P("还有一类常见误解：觉得「负权但没负环」就能凑合跑 Dijkstra。"
                    "上面这个例子没有负环，照样错。")]),
            ],
            [P("<b>Dijkstra = 非负边权 + 每次弹最小值 + 弹出即定死。</b>这三件事是一套的，少一个就散架。"),
             P("代码里那两个配套动作也是从证明里来的：<b>堆里存 <code>pair(距离, 点)</code></b>"
               "（pair 默认先比距离），<b>弹出时判 <code>if (du &gt; d[u]) continue;</code></b>"
               "（这个点之前被更优的路更新过，堆里这条是旧账）。")],
            cover="覆盖：非负边权 / 弹出即定死 / 过期判断",
            think=[
                ("为什么堆里要存 <code>pair(距离, 点)</code>，不能存 <code>pair(点, 距离)</code>？",
                 "<b>结论</b>：<code>priority_queue</code> 默认按 pair 的字典序比较，先比 first；"
                 "所以 first 必须是距离。"
                 "<b>理由</b>：我们要的是「距离最小的点先出堆」，把点放 first 就变成「编号小的先出堆」，"
                 "贪心的前提直接没了。"
                 "<b>常见错路</b>：写反了之后在小样例上偶尔还能对（因为编号顺序凑巧接近距离顺序），"
                 "一交就 WA；另一种写法是用 <code>greater&lt;pair&lt;int,int&gt;&gt;</code> 又忘了加，"
                 "变成大根堆，先弹出最远的点。"),
                ("为什么弹出时要写 <code>if (du &gt; d[u]) continue;</code>？",
                 "<b>结论</b>：同一个点可能被多次入堆，堆里大多数是过期记录。"
                 "<b>理由</b>：我们只更新 <code>d[v]</code>，不会去删堆里的旧元素；"
                 "所以弹出时要拿它跟当前最优值比一下，对不上就丢掉。"
                 "<b>常见错路</b>：不加判断，用旧距离去松弛邻居，答案偏大；"
                 "或者更糟——旧记录把邻居的距离改大，来回震荡。"),
            ]),
    ],

    walk=WALK(
        "Dijkstra 模板：小根堆 + 松弛",
        [P("玩具数据：5 个点 6 条边（无向），从 1 号点出发，求到每个点的最短路。"),
         C(r'''输入：
5 6
1 2 7
1 3 9
2 3 10
2 4 15
3 4 11
4 5 6

输出：
0 7 9 20 26'''),
         P("要求：<code>O((n+m) log n)</code>，能直接改成本节四道题的代码。"
           "同题单见 <a href=\"https://codeforces.com/problemset?tags=shortest%20paths\" "
           "target=\"_blank\" rel=\"noopener\">Codeforces · shortest paths</a>。")],
        [
            ("建图：邻接表，无向图存两条",
             [P("n、m 到 2×10⁵ 时用 <code>vector&lt;vector&lt;pair&lt;int,int&gt;&gt;&gt;</code> 就够，"
                "不需要链式前向星。"),
              C(r'''int n, m;
cin >> n >> m;
vector<vector<pair<int,int>>> g(n + 1);
for (int i = 0; i < m; ++i) {
    int u, v, w;
    cin >> u >> v >> w;
    g[u].push_back({v, w});
    g[v].push_back({u, w});   // 无向图才有这一行
}''')],
             [P("有向图必须把第二行删掉：1801D 的航班是单向的，多存一条方向会算出根本不存在的路。"
                "这个错很难在样例上暴露，但在赛场上会稳定 WA。")]),
            ("初始化：距离数组 + 小根堆",
             [P("距离全设成 INF，起点设 0，然后把 <code>{0, 起点}</code> 压进堆。"),
              C(r'''const int INF = 1e9;
vector<int> d(n + 1, INF);
priority_queue<pair<int,int>, vector<pair<int,int>>, greater<pair<int,int>>> pq;

d[1] = 0;
pq.push({0, 1});''')],
             [P("必须写全堆的类型：<code>greater&lt;pair&lt;int,int&gt;&gt;</code> 才是小根堆，"
                "不写它默认是<b>大</b>根堆，先弹出最远的点。"
                "距离用 <code>long long</code> 的题（本节 2014E、1801D）把 int 换成 long long 即可，"
                "整个结构不用动。")]),
            ("主循环：弹出、判过期、松弛",
             [P("三步：取最小、丢掉过期记录、用当前最优值去更新邻居。"),
              C(r'''while (!pq.empty()) {
    auto [du, u] = pq.top(); pq.pop();
    if (du > d[u]) continue;          // 过期记录，扔掉
    for (auto [v, w] : g[u]) {
        if (du + w < d[v]) {
            d[v] = du + w;
            pq.push({d[v], v});
        }
    }
}''')],
             [P("松弛成功的条件是 <code>du + w &lt; d[v]</code>：只有真的变短了才更新、才入堆。"
                "每成功一次就入堆一次，所以堆里最多有 <code>m</code> 条记录，"
                "总复杂度 <code>O((n+m) log n)</code>。")]),
            ("完整程序：可以直接改成本节的题解",
             [P("加上头文件、输入输出加速和输出，就是能提交的版本。"),
              C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
        g[v].push_back({u, w});
    }

    const int INF = 1e9;
    vector<int> d(n + 1, INF);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> pq;

    d[1] = 0;
    pq.push({0, 1});

    while (!pq.empty()) {
        auto [du, u] = pq.top();
        pq.pop();
        if (du > d[u]) continue;                 // 过期的那条，丢掉
        for (auto [v, w] : g[u]) {
            if (du + w < d[v]) {
                d[v] = du + w;
                pq.push({d[v], v});
            }
        }
    }

    for (int v = 1; v <= n; ++v)
        cout << (d[v] == INF ? -1 : d[v]) << (v == n ? '\n' : ' ');
    return 0;
}''')],
             [P("这份程序不靠全局数组：多组数据直接重新构造 vector，"
                "不会出现「上一组的 d 没清」这种问题。"
                "本节四道题都是在这 20 行上加东西：2014E 加一层状态，1801D 加一维下标，"
                "1810E 把「距离最小」换成「a 最小」。")]),
        ],
        [P("<b>题型特征</b>：边权非负 + 求「最早 / 最少 / 最短」；或者状态是「位置 + 一个开关」。"),
         P("<b>复杂度</b>：<code>O((n+m) log n)</code>，空间 <code>O(n+m)</code>。"
           "分层图上把 n、m 换成「状态数、转移数」即可。"),
         L(["堆里存 <code>pair(距离, 点)</code>，小根堆要写 <code>greater&lt;&gt;</code>。",
            "弹出必判 <code>if (du &gt; d[u]) continue;</code>。",
            "无向图存两条边，有向图存一条——这一行错了最难查。",
            "距离上界能到 10¹¹ 的题（本节有两道）必须 <code>long long</code>。"])],
        cover="覆盖：邻接表 / 小根堆 / 过期判断 / 有向无向",
        tags=["模型：单源最短路", "O((n+m) log n)", "坑：pair 顺序与 long long"],
        think=[
            ("为什么 1810E 里「每次拿 a 最小的边界怪」和 Dijkstra 是同一个套路？",
             "<b>结论</b>：两者都是「每次取当前最优的未处理项，处理完不再回头」。"
             "<b>理由</b>：Dijkstra 的「最优」是距离最小，1810E 的「最优」是危险值最小；"
             "共同点是<b>取出来之后，之后再也不会变得更差</b>（距离只会更大，cnt 只会更多）。"
             "<b>常见错路</b>：在 1810E 里用大根堆（先打最凶的），那样会把「现在能打」的机会浪费掉。"),
        ]),

    problems=[
        PROB(
            name="Rendez-vous de Marian et Robin",
            pid="2014E",
            rating=1800,
            link="https://codeforces.com/problemset/problem/2014/E",
            statement=[
                P("一张 <code>n</code> 个点、<code>m</code> 条边的无向图，第 i 条边连接 <code>u_i</code>、"
                  "<code>v_i</code>，走过去要 <code>w_i</code> 秒（<b>所有 w_i 都是偶数</b>）。"
                  "Marian 从 1 号点出发，Robin 从 n 号点出发，两人同时动身。"),
                P("图里有 <code>h</code> 个点各拴着一匹马。两个人都会骑马，<b>上马不花时间</b>；"
                  "骑上马之后所有通行时间减半，而且<b>这匹马会一直骑到底</b>（不存在半路下马，"
                  "也没法换马加速第二次）。相遇必须发生在点上，不能在边的中间；"
                  "两个人都可以在任意点原地等待。"),
                P("求两人最早能相遇的时间。如果 1 和 n 不连通，输出 −1。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）。每组："
                  "<code>n m h</code>（<code>2≤n≤2×10⁵</code>、<code>1≤m≤2×10⁵</code>、"
                  "<code>1≤h≤n</code>）；第二行 h 个互不相同的整数，表示有马的点；"
                  "接下来 m 行 <code>u v w</code>（<code>2≤w≤10⁶</code>，w 为偶数，无重边无自环）。"
                  "所有测试的 n 之和、m 之和都不超过 <code>2×10⁵</code>。"),
                P("<b>输出</b>：每组一行，最早相遇时间；不可能相遇输出 −1。"),
            ],
            sample_in="6\n2 1 1\n1\n1 2 10\n3 1 2\n2 3\n1 2 10\n3 3 1\n2\n1 2 4\n1 3 10\n2 3 6\n4 3 2\n2 3\n1 2 10\n2 3 18\n3 4 16\n3 2 1\n2\n1 2 4\n1 3 16\n7 7 1\n3\n1 5 2\n2 6 12\n1 2 12\n6 4 8\n7 3 4\n6 3 4\n7 6 4",
            sample_out="5\n-1\n6\n19\n14\n12",
            hint=["两个人的行程互不干扰：只要算出「各自最早到每个点的时间」t1、t2，"
                  "答案就是 <code>min_v max(t1[v], t2[v])</code>（早到的那个等着）。",
                  "对一个人来说，「有没有马」是个一次性开关，所以他的路径永远是"
                  "「先走一段路，再骑到底」——中间那个转折点就是某匹马。"],
            idea=[
                P("先只解决一个人的问题：<b>给定起点 s，求它最早到每个点的时间。</b>"),
                P("一条路径长什么样？上马之前是走路，上马之后一路骑着。所以它一定能写成"
                  "「走到某匹马 u（全程步行）+ 从 u 骑马到 v」。于是"),
                P("<code>t(s,v) = min( dist0(s,v), min_u ( dist0(s,u) + dist1(u,v) ) )</code>，"
                  "其中 dist0 用原边权，dist1 用减半的边权。"),
                P("这个 min 不用枚举 u。<b>把所有马点当成源，源的初始距离设成 dist0(s,u)</b>，"
                  "在「边权减半」的图上跑一次多源 Dijkstra，得到的就是 "
                  "<code>min_u(dist0(s,u)+dist1(u,v))</code>。为什么？多源 Dijkstra 的本质就是"
                  "「一开始把每个源按它自己的初始距离塞进堆」，堆里最小值的语义恰好就是这个 min。"),
                P("所以一个人只要两遍 Dijkstra：第一遍普通边权得到 dist0；第二遍以马点为源、"
                  "以 dist0 为初始距离、用 w/2 得到 distH；最后 <code>t[v] = min(dist0[v], distH[v])</code>。"
                  "第二遍里的「初始距离」是关键，写成 0 就等于让人瞬移到所有马点。"),
                P("为什么 w 全是偶数？减半之后还是整数，不用 double，也不会有 0.5 的误差——"
                  "这种「输入保证」通常是出题人在提示你「放心整除」。"),
                P("两个人各算一遍，答案是 <code>min_v max(t1[v], t2[v])</code>。"
                  "为什么是 max：早到的人可以等，相遇时间由晚到的那个决定。"
                  "为什么只枚举点：题目规定不能在边上相遇。"),
                P("复杂度：四遍 Dijkstra，<code>O((n+m) log n)</code>，常数是 4。"),
            ],
            diagram=DIAG("matrix",
                         cap="样例第 5 组（3 个点，马在 2 号点，边 1-2 权 4、1-3 权 16）："
                             "两人各自最早到每个点的时间，最后一行的最小值 14 就是答案",
                         head_row=["v=1", "v=2", "v=3"],
                         head_col=["Marian 从 1", "Robin 从 3", "相遇时间"],
                         rows=[["0", "4", "14"], ["16", "20", "0"], ["16", "20", "14"]],
                         hl=[(2, 2)],
                         note="Marian 到 3 号点是 14：先走 1→2（4 秒），上马后 2→1（2 秒）、"
                              "1→3（8 秒）。Robin 到 1 号点是 16，全程走。三个点里 max 最小的是 14。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
const ll INF = (ll)4e18;

int n, m, h;
vector<vector<pair<int, int>>> g;

// 多源 Dijkstra：src 里是一堆 (初始距离, 起点)
// half = 1 表示骑马（边权减半），0 表示步行
vector<ll> multi(const vector<pair<ll, int>> &src, int half) {
    vector<ll> d(n + 1, INF);
    priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<pair<ll, int>>> pq;
    for (auto &s : src) {
        if (s.first < d[s.second]) {
            d[s.second] = s.first;
            pq.push(s);
        }
    }
    while (!pq.empty()) {
        auto [du, u] = pq.top();
        pq.pop();
        if (du > d[u]) continue;
        for (auto [v, w] : g[u]) {
            ll nd = du + (half ? w / 2 : w);
            if (nd < d[v]) {
                d[v] = nd;
                pq.push({nd, v});
            }
        }
    }
    return d;
}

// 从 s 出发，最早到每个点的时间
vector<ll> fromStart(int s, const vector<int> &horse) {
    vector<ll> walk = multi({{0, s}}, 0);        // 全程步行
    vector<pair<ll, int>> src;                    // 骑马的起点：马点 + 走到它的时间
    for (int u : horse)
        if (walk[u] < INF) src.push_back({walk[u], u});
    vector<ll> ride = multi(src, 1);              // 上马之后全程骑
    for (int v = 1; v <= n; ++v) ride[v] = min(ride[v], walk[v]);
    return ride;
}

int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        scanf("%d %d %d", &n, &m, &h);
        vector<int> horse(h);
        for (int i = 0; i < h; ++i) scanf("%d", &horse[i]);
        g.assign(n + 1, {});
        for (int i = 0; i < m; ++i) {
            int u, v, w;
            scanf("%d %d %d", &u, &v, &w);
            g[u].push_back({v, w});
            g[v].push_back({u, w});
        }
        vector<ll> tM = fromStart(1, horse);
        vector<ll> tR = fromStart(n, horse);
        ll ans = INF;
        for (int v = 1; v <= n; ++v) {
            if (tM[v] >= INF || tR[v] >= INF) continue;
            ans = min(ans, max(tM[v], tR[v]));
        }
        printf("%lld\n", ans >= INF ? -1 : ans);
    }
    return 0;
}''',
            explain=[
                ("multi(src, half)", "多源 Dijkstra：把每个源的初始距离直接塞进堆，一次跑完所有源。"
                                     "返回的 d[v] 就是 min(初始距离 + 到 v 的骑马/步行距离)。"),
                ("half ? w / 2 : w", "骑马时边权减半。w 是偶数，整除不丢精度，也不用开 double。"),
                ("for (int u : horse) src.push_back({walk[u], u})",
                 "骑马的起点是「走到这匹马的时间」，不是 0。写 0 等于让人瞬移到马点，答案会小得离谱。"),
                ("ride[v] = min(ride[v], walk[v])", "别忘了全程走路也可能更优——比如目标点就在起点旁边，"
                                                    "压根没必要去骑马。"),
                ("max(tM[v], tR[v])", "两人可以等，所以相遇时间取晚到的那个；再对所有点取最小。"),
            ],
            pitfalls=[
                "多源 Dijkstra 的初始距离写成 0：等于让两个人瞬移到所有马点，样例第 5 组会输出 0。",
                "只算「骑马」不算「走路」：<code>ride</code> 和 <code>walk</code> 必须取 min，"
                "否则「终点就在旁边」这类情况会算大。",
                "把 <code>w/2</code> 写成 <code>w*0.5</code> 用 double：比较会有精度问题，"
                "而且常数更大。",
                "忘记判不连通：<code>INF + INF</code> 会溢出成负数，输出奇奇怪怪的值；"
                "本代码用 <code>4e18</code> 当 INF，加一次边权仍在 long long 范围内。",
            ],
        ),

        PROB(
            name="Tenzing and His Animal Friends",
            pid="1842D",
            rating=1900,
            link="https://codeforces.com/problemset/problem/1842/D",
            statement=[
                P("Tenzing 有 <code>n</code> 个动物朋友，编号 1 到 n。他要办若干场游戏："
                  "每场选一个集合 S 和一个时长 t，和 S 里的朋友玩 t 分钟。"),
                P("限制有三条：<b>1 号必须在 S 里</b>；<b>n 号必须不在 S 里</b>；"
                  "另外有 m 条额外限制，第 i 条形如 <code>(u_i, v_i, y_i)</code>——"
                  "设 x 是「<code>u_i</code> 和 <code>v_i</code> 中恰好一个在 S 里」的总时长，"
                  "必须满足 <code>x ≤ y_i</code>。"),
                P("求总时长 T 的最大值，并给出一种达到最大值的办游戏方案（场数不超过 n²）。"
                  "如果 T 可以无穷大，输出 <code>inf</code>。"),
                P("<b>输入</b>：第一行 <code>n m</code>（<code>2≤n≤100</code>、"
                  "<code>0≤m≤n(n−1)/2</code>）；接下来 m 行 <code>u v y</code>"
                  "（<code>1≤u&lt;v≤n</code>、<code>0≤y≤10⁹</code>，不重复）。"),
                P("<b>输出</b>：无穷则输出 <code>inf</code>；否则第一行 <code>T k</code>"
                  "（总时长与场数），接下来 k 行每行一个长度为 n 的 01 串和一个整数 t，"
                  "第 i 位是 1 表示 i 号在 S 里。"),
            ],
            sample_in="5 4\n1 3 2\n1 4 2\n2 3 1\n2 5 1",
            sample_out="4 4\n10000 1\n10010 1\n10100 1\n11110 1",
            sample_note="（本题多解：上面的输出只是其中一种合法方案，4 局各 1 分钟。"
                        "本页程序用的是「按最短路分层」，会输出 4 3 / 10000 2 / 10110 1 / 11110 1，"
                        "总时长一样是 4，也是合法方案。构造题只要满足限制都对。）",
            hint=["任意一条从 1 到 n 的路径，每一场游戏都会「切」它至少一次——"
                  "因为 1 在 S 里、n 不在 S 里，沿路径走总要跨出 S 一次。",
                  "把「切了几次」按边摊开求和，你会得到一个只跟路径长度有关的上界；"
                  "再想怎么构造才能刚好顶到这个上界。"],
            idea=[
                P("先盯住一场游戏 S。对任意一条 <code>1→n</code> 的路径，起点 1 在 S 里、"
                  "终点 n 不在 S 里，沿着路径走，状态必然从「在 S 里」变成「不在 S 里」至少一次。"
                  "所以路径上至少有一条边「恰好一个端点在 S 里」。"),
                P("把每场游戏的这个贡献加起来。设路径是 <code>1=v₀, v₁, ..., v_k=n</code>："),
                P("<code>T = Σ_局 t ≤ Σ_局 t·(这条路径被切的边数) = Σ_边 (恰好一个端点的时间) "
                  "≤ Σ_边 y = 路径长度</code>。"),
                P("中间那个等号是关键：对路径上的每条边、每一场游戏，要么被切一次、要么没被切到，"
                  "所以「按局加起来」和「按边加起来」是同一个数；而按边加出来的，"
                  "恰好就是限制里定义的那个 x。"
                  "于是 <code>T ≤ 任意一条 1→n 路径的长度</code>，取最短的那条："
                  "<code>T ≤ dist(1,n)</code>，dist 的边权就是 y。"),
                P("下界（也就是构造）：令 <code>d[v]</code> 是 1 到 v 的最短路。"
                  "把 d 值排序去重成 <code>0 = L₀ &lt; L₁ &lt; ... &lt; L_r = d[n]</code>，"
                  "然后对每个相邻层造一局：<b><code>S = {v : d[v] ≤ L_i}</code>，时长 "
                  "<code>L_{i+1} − L_i</code></b>。总时长正好 <code>d[n] − 0 = d[n]</code>。"),
                P("为什么合法？看一条边 <code>(u,v,y)</code>，不妨 d[u] ≤ d[v]。"
                  "u 和 v 被分开的时间，恰好是那些「层刻度落在 <code>[d[u], d[v])</code> 里」的段，"
                  "加起来就是 <code>d[v] − d[u]</code>。而最短路满足三角不等式 "
                  "<code>d[v] ≤ d[u] + y</code>，所以 <code>d[v] − d[u] ≤ y</code> ✓。"),
                P("两个边界也自动成立：S 一定含 1（<code>d[1] = 0</code> 不超过任何层），"
                  "一定不含 n（n 的距离是最后一层，不在任何 S 里）。"),
                P("什么时候是 inf？如果 n 从 1 根本走不到，取 S = 「1 能到达的所有点」，"
                  "跨出这个集合的边一条都没有，内部边两端都在 S 里，限制永远等于 0，可以无限玩。"
                  "反过来，n 可达就一定满足 <code>T ≤ d[n]</code> 有限。所以判据就是 "
                  "<code>d[n] = ∞</code>。"),
                P("复杂度：一次 Dijkstra（n ≤ 100，甚至写 O(n²) 的朴素版都行）加排序，随便过。"),
            ],
            diagram=DIAG("steps",
                         cap="样例 1 的构造过程：先求最短路，再按层「切蛋糕」，每层一局",
                         items=["求最短路（边权就是 y）：d = [0, 3, 2, 2, 4]",
                                "排序去重得到层：0, 2, 3, 4",
                                "每相邻两层一局：{1} 玩 2 分钟、{1,3,4} 玩 1 分钟、"
                                "{1,2,3,4} 玩 1 分钟",
                                "总时长 2+1+1 = 4，恰好等于 d[5] = 4"]),
            code=r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
const ll INF = (ll)4e18;

int main() {
    int n, m;
    if (scanf("%d %d", &n, &m) != 2) return 0;
    vector<vector<pair<int, ll>>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        ll y;
        scanf("%d %d %lld", &u, &v, &y);
        g[u].push_back({v, y});
        g[v].push_back({u, y});
    }

    // 从 1 出发的最短路，边权就是限制 y
    vector<ll> d(n + 1, INF);
    d[1] = 0;
    priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<pair<ll, int>>> pq;
    pq.push({0, 1});
    while (!pq.empty()) {
        auto [du, u] = pq.top();
        pq.pop();
        if (du > d[u]) continue;
        for (auto [v, w] : g[u])
            if (du + w < d[v]) {
                d[v] = du + w;
                pq.push({d[v], v});
            }
    }

    if (d[n] >= INF / 2) {          // n 走不到：可以无限玩
        puts("inf");
        return 0;
    }

    ll T = d[n];
    vector<ll> level;               // 所有出现过的距离，就是「时间刻度」
    for (int v = 1; v <= n; ++v)
        if (d[v] < INF / 2 && d[v] <= T) level.push_back(d[v]);
    sort(level.begin(), level.end());
    level.erase(unique(level.begin(), level.end()), level.end());

    vector<pair<string, ll>> games;
    for (size_t i = 0; i + 1 < level.size(); ++i) {
        ll t = level[i + 1] - level[i];
        if (t == 0) continue;       // y 可能是 0，重复层跳过
        string s(n, '0');
        for (int v = 1; v <= n; ++v)
            if (d[v] < INF / 2 && d[v] <= level[i]) s[v - 1] = '1';
        games.push_back({s, t});
    }

    printf("%lld %d\n", T, (int)games.size());
    for (auto &gm : games) printf("%s %lld\n", gm.first.c_str(), gm.second);
    return 0;
}''',
            explain=[
                ("if (d[n] >= INF / 2) puts(\"inf\")",
                 "n 从 1 不可达：取 1 所在的连通块一直玩，所有跨边的「恰好一个」时间都是 0。"),
                ("d[v] < INF / 2 && d[v] <= T", "只有距离不超过 d[n] 的点才进 S。距离更大的点永远不打，"
                                                "它们的时间贡献是 0，不会违反任何限制。"),
                ("level.erase(unique(...))", "y 可能是 0，会出现重复的层；重复层之间的时长为 0，直接跳过。"),
                ("s[v - 1] = '1'", "把「距离 ≤ 当前层」的点放进 S。注意 1 号点距离是 0，一定在里面。"),
                ("printf(\"%lld %d\\n\", T, ...)", "先输出总时长和场数，再逐局输出 01 串与时长。"),
            ],
            pitfalls=[
                "inf 判据写成「m == 0」：只要 1 到 n 没路就是 inf，哪怕图里还有一大堆别的边。",
                "构造时把 n 放进 S：题目明令禁止；用 <code>d[v] ≤ L_i</code> 就天然碰不到 "
                "<code>d[n] = T</code>。",
                "y 相加用 int：n=100、y=10⁹ 时 T 能到 10¹¹，<code>printf(\"%d\")</code> 会输出负数。",
                "场数超过 n²：按层构造最多 n−1 局，安全；但别「每条边单独造一局」，那是 m 局，"
                "m 最大可以到 4950。",
            ],
        ),
        PROB(
            name="The way home",
            pid="1801D",
            rating=2100,
            link="https://codeforces.com/problemset/problem/1801/D",
            statement=[
                P("n 座城市、m 条<b>单向</b>航班。第 i 条从 <code>a_i</code> 飞往 <code>b_i</code>，"
                  "票价 <code>s_i</code> 元；要坐它，你必须人在 <code>a_i</code>、并且身上至少有 "
                  "<code>s_i</code> 元（钱会一次性花掉）。"),
                P("Borya 在 1 号城市被抢了，身上只剩 <code>p</code> 元，他要回 n 号城市。"
                  "在城市 i 他可以卖艺赚钱，每演一场得 <code>w_i</code> 元，可以演任意多场。"
                  "求到家所需的最少表演场数；到不了输出 −1。"),
                P("注意：航班是单向的，而且「身上至少 s_i 元」是登机前的检查，"
                  "飞到一半没钱这种事不存在。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤80</code>）。每组："
                  "<code>n m p</code>（<code>2≤n≤800</code>、<code>1≤m≤3000</code>、"
                  "<code>0≤p≤10⁹</code>）；第二行 n 个 <code>w_i</code>（<code>1≤w_i≤10⁹</code>）；"
                  "接下来 m 行 <code>a b s</code>（<code>1≤s≤10⁹</code>）。"
                  "所有测试的 n 之和不超过 800、m 之和不超过 10000。"),
                P("<b>输出</b>：每组一行，最少表演场数；做不到输出 −1。"),
            ],
            sample_in="4\n4 4 2\n7 4 3 1\n1 2 21\n3 2 6\n1 3 8\n2 4 11\n4 4 10\n1 2 10 1\n1 2 20\n2 4 30\n1 3 25\n3 4 89\n4 4 7\n5 1 6 2\n1 2 5\n2 3 10\n3 4 50\n3 4 70\n4 1 2\n1 1 1 1\n1 3 2",
            sample_out="4\n24\n10\n-1",
            hint=["什么时候该表演？只在你「见过的 w 最大的那座城市」表演最划算——"
                  "钱早赚晚赚都能花，但早赚的更宽松。",
                  "把「见过的最大 w 是哪个城市」塞进状态：<code>f[v][u]</code> = 人在 v、"
                  "见过的最大收益是 <code>w_u</code> 时的最少场数，再记一个「这个场数下最多剩多少钱」。"],
            idea=[
                P("先看一个直觉：如果你已经在收益 7 的城市演过，现在跑到收益 3 的城市再演，"
                  "那不如当初在 7 那儿多演几场。钱不会贬值，早拿到只会更宽松——"
                  "同样的场数，在收益高的地方换来的钱更多，而多出来的钱在任何时刻都能花。"),
                P("所以最优方案可以假设成：<b>所有表演都在「当前见过的最大 w」那座城市完成</b>。"
                  "哪怕人已经走远了，也可以理解成「当年在那儿多演了几场」："
                  "钱只是用来付过路费的，早拿到不会让任何一步变得不合法。"),
                P("于是状态只需要 <code>(v, u)</code>：人在 v，见过的最大收益城市是 u。"
                  "值是一个二元组 <code>(f, g)</code>：最少表演场数 f，以及在这个场数下最多剩多少钱 g。"),
                P("转移：从 <code>(v,u)</code> 走边 <code>v→to</code> 花 s。钱不够就地补齐："
                  "<code>need = ceil((s−g)/w_u)</code>，<code>f += need</code>，"
                  "<code>g += need·w_u − s</code>；到了 to 之后，如果 <code>w_to &gt; w_u</code>，"
                  "把状态里的 u 换成 to。"),
                P("接下来是这题最关键的一步：<b>两个状态怎么比大小？</b>先比 f，f 小的更好；"
                  "f 相同再比 g，g 大的更好。为什么「f 小」可以一票否决「g 大」？"),
                P("因为只要补过钱，<b>g 就永远小于 w_u</b>：每次补钱都是「刚好补到够付这条边」，"
                  "补 k 场后钱落在 <code>[s, s+w_u)</code> 里，付掉 s 就落到 <code>[0, w_u)</code>。"
                  "设 A 比 B 少演一场，A 只要再多演一场拿到 <code>w_u</code> 元，就有 "
                  "<code>g_A + w_u &gt; g_B</code>——场数追平、钱还更多，后面 B 能做的事 A 都能做。"
                  "（严格说，一开始的 p 可能比 <code>w_u</code> 大，那时 g 不受这条约束；"
                  "但那时 f=0，比任何 f≥1 的方案都强，结论不变。）"),
                P("这条性质顺手解释了为什么不能按「钱多的优先」：钱多的那个可能多演了好几场，"
                  "完全不划算。也解释了为什么状态里不用记「钱」这一维——它被 f 和 u 管着。"),
                P("实现：在 (v,u) 这张 <code>n²</code> 个状态的新图上跑 Dijkstra，"
                  "关键字就是 <code>(f, −g)</code>。复杂度 <code>O((n²+nm) log n)</code>："
                  "状态 n²，每个状态枚举 v 的出边，总转移数 nm。n ≤ 800 就是为了让这个复杂度能过。"),
                P("最后一个坑：<b>有向图</b>。边只加一个方向，加错了样例第 2 组就过不去。"),
            ],
            diagram=DIAG("flow",
                         cap="样例第 1 组（p=2，w=[7,4,3,1]，路线 1→3→2→4 总花费 25）："
                             "每一段都在「收益 7」那儿补钱，一共 4 场",
                         items=[{"c": "p = 2,  w = [7, 4, 3, 1]",
                                 "t": "起点 1 号，身上 2 元；见过的最大收益是 7"},
                                {"c": "1 --8--> 3 --6--> 2 --11--> 4",
                                 "t": "路线总花费 8+6+11 = 25"},
                                {"c": "need = ceil((8-2)/7) = 1",
                                 "t": "第一段：补 1 场，2+7=9，付 8 剩 1（第 1 场）"},
                                {"c": "need = ceil((6-1)/7) = 1",
                                 "t": "第二段：补 1 场，1+7=8，付 6 剩 2（第 2 场）；w2=4 < 7，银行不变"},
                                {"c": "need = ceil((11-2)/7) = 2",
                                 "t": "第三段：补 2 场，2+14=16，付 11 剩 5（第 3、4 场）"},
                                {"c": "f = 1 + 1 + 2 = 4",
                                 "t": "和样例输出 4 一致；等价于一开始就在 1 号城市演 4 场，拿 30 元"}],
                         note="每一段都是「补到刚好够」，所以剩下的钱永远小于 7——这就是「f 小一定更好」的依据。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
const ll INF = (ll)4e18;

int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        int n, m;
        ll p;
        scanf("%d %d %lld", &n, &m, &p);
        vector<ll> w(n + 1);
        for (int i = 1; i <= n; ++i) scanf("%lld", &w[i]);
        vector<vector<pair<int, ll>>> g(n + 1);
        for (int i = 0; i < m; ++i) {
            int a, b;
            ll s;
            scanf("%d %d %lld", &a, &b, &s);
            g[a].push_back({b, s});          // 单向航班，只存一条
        }

        // f[v][u]    = 人在 v、见过的最大收益城市是 u 时的最少表演场数
        // money[v][u]= 在这个最少场数下，最多能剩多少钱
        vector<vector<ll>> f(n + 1, vector<ll>(n + 1, INF));
        vector<vector<ll>> money(n + 1, vector<ll>(n + 1, -1));

        // 关键字：(场数升序, 剩钱降序)
        priority_queue<tuple<ll, ll, int, int>,
                       vector<tuple<ll, ll, int, int>>, greater<>> pq;
        f[1][1] = 0;
        money[1][1] = p;
        pq.push({0, -p, 1, 1});

        while (!pq.empty()) {
            auto [k, negm, v, u] = pq.top();
            pq.pop();
            ll m0 = -negm;
            if (k > f[v][u] || (k == f[v][u] && m0 < money[v][u])) continue;   // 过期

            for (auto [to, s] : g[v]) {
                ll k2 = k, m2 = m0;
                if (m2 < s) {                       // 钱不够，回到 u 补几场
                    ll need = (s - m2 + w[u] - 1) / w[u];
                    k2 += need;
                    m2 += need * w[u];
                }
                m2 -= s;
                int u2 = (w[to] > w[u]) ? to : u;    // 更新「最赚钱的城市」
                if (k2 < f[to][u2] || (k2 == f[to][u2] && m2 > money[to][u2])) {
                    f[to][u2] = k2;
                    money[to][u2] = m2;
                    pq.push({k2, -m2, to, u2});
                }
            }
        }

        ll ans = INF;
        for (int u = 1; u <= n; ++u) ans = min(ans, f[n][u]);
        printf("%lld\n", ans >= INF ? -1 : ans);
    }
    return 0;
}''',
            explain=[
                ("g[a].push_back({b, s})", "单向航班，只加一条边。写成双向的话样例第 2 组直接错。"),
                ("if (m2 < s) { need = ...; }", "钱不够才补，够的话一分钱都不用演——补多余的场次只会让 f 变大。"),
                ("(s - m2 + w[u] - 1) / w[u]", "向上取整的整数写法。三处全用 long long，别在中间悄悄截断成 int。"),
                ("int u2 = (w[to] > w[u]) ? to : u;",
                 "只有更赚钱才换「银行」。相等或更差都不换，否则状态里的 u 会乱跳，同一个状态被重复算很多次。"),
                ("k2 < f[to][u2] || (k2 == f[to][u2] && m2 > money[to][u2])",
                 "先比场数，再比剩钱——这就是前面那段证明落到的比较规则。"),
                ("pq.push({k2, -m2, to, u2})", "堆里第二关键字取负号，等价于「钱多的先出堆」。"),
            ],
            pitfalls=[
                "按「剩钱多」当第一关键字：场数多当然钱多，但答案要的是场数最少。",
                "把有向边当无向边存：1801D 是单向航班，这条错了样例第 2 组就挂。",
                "向上取整写成 <code>(s - m2 + w[u] - 1) / w[u]</code> 却漏了 −1，"
                "或者写成 <code>(s-m2)/w[u]</code> 少了向上取整——差一场，答案整体偏小。",
                "f 和答案用 int：一条路径的总花费能到 <code>8×10¹¹</code>，而 w 最小是 1。",
            ],
        ),

        PROB(
            name="Monsters",
            pid="1810E",
            rating=2100,
            link="https://codeforces.com/problemset/problem/1810/E",
            statement=[
                P("n 个点 m 条边的无向图，每个点上有一只怪，危险值 <code>a_i</code>。"
                  "记你<b>已经击败的怪数</b>为 cnt，那么只有当 <code>cnt ≥ a_v</code> 时，"
                  "你才能击败 v 上的怪。"),
                P("第一步：选一个起点 s，击败 s 上的怪。因为此时 cnt=0，所以必须 <code>a_s = 0</code>。"
                  "之后可以在图上任意走动：想从 u 走到 v，要么 v 的怪已经被击败过，"
                  "要么你现在就能击败它（击败后 cnt 加 1，并走到 v）。"),
                P("问：能不能击败所有怪。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）。每组："
                  "<code>n m</code>（<code>1≤n,m≤2×10⁵</code>）；第二行 n 个 "
                  "<code>a_i</code>（<code>0≤a_i≤n</code>）；接下来 m 行 <code>u v</code>。"
                  "所有测试的 n 之和、m 之和都不超过 <code>2×10⁵</code>，无重边无自环。"),
                P("<b>输出</b>：每组一行 <code>YES</code> / <code>NO</code>。"),
            ],
            sample_in="5\n4 3\n2 1 0 3\n1 2\n2 3\n3 4\n6 6\n0 1 2 3 0 1\n1 2\n2 3\n3 4\n4 5\n4 6\n5 6\n4 3\n0 1 2 0\n1 2\n2 3\n1 3\n4 6\n1 1 1 0\n1 2\n3 2\n4 3\n2 4\n4 1\n1 3\n5 5\n0 1 3 2 0\n1 2\n2 3\n3 4\n4 5\n3 5",
            sample_out="YES\nYES\nNO\nYES\nNO",
            hint=["固定起点之后，先打哪只怪？一定先打「当前边界上最弱的那只」。",
                  "从某个起点失败时，被打到的这一批点——它们还有机会成为别的起点吗？"],
            idea=[
                P("先解决「起点固定」的版本。人已经站稳了，边界上有一堆能打的怪：先打谁？"),
                P("先打 a 最小的那只。为什么：cnt 只会增加，现在打不动的以后只会更容易，"
                  "现在能打的以后也一定能打。如果某个方案先打了 a 大的 x、再打 a 小的 y，"
                  "把这两步换一下：y 在更小的 cnt 下就能打（<code>a_y ≤ a_x ≤</code> 当时的 cnt），"
                  "x 换到后面打也不会更难。所以「每次打最小」不亏。"),
                P("用小根堆维护边界：堆顶是「边界上 a 最小的怪」。如果堆顶的 a 都大于 cnt，"
                  "说明边界上每一只都打不动——这个起点失败。这里不用继续弹，弹了也没用。"),
                P("接下来是多起点。每个 a=0 的点都试一遍是 O(n²)，怎么优化？"),
                P("关键观察：<b>如果从 s 出发失败，那么「这次打到的集合 S」里的任何一个点，"
                  "都不可能成为成功的起点。</b>"),
                P("证明很短：想从 S 内部打到 S 外面，必须击败某个「贴着 S 的边界点」w"
                  "（有一条边连到 S、但 w ∉ S）。而这次尝试卡住了，说明 S 的每个边界点都满足 "
                  "<code>a_w &gt; |S|</code>。你在 S 内部无论怎么打，cnt 最多到 |S|，"
                  "永远满足不了 <code>a_w</code>——所以出不去。"),
                P("于是失败时把 S 里的点全部标成「别再当起点」，一共只有 n 个点会被标一次。"
                  "加上用时间戳代替每次清空数组，总复杂度 <code>O((n+m) log n)</code>。"),
                P("一个容易搞错的细节：<b>只标「打到的点」，不要标「堆里那些打不动的边界点」</b>。"
                  "上面的证明只说明了 S 内部不行；边界点不在 S 里，它完全可能是别的起点的第一步。"),
                P("还有：如果图本身不连通，那一定打不完。代码里不用特意判——cnt 到不了 n 就是失败。"),
            ],
            diagram=DIAG("flow",
                         cap="样例第 1 组（a=[2,1,0,3]，链 1-2-3-4，只有 3 号点 a=0）："
                             "每次挑边界上 a 最小的怪，cnt 刚好跟着涨",
                         items=[{"c": "start = 3,  a[3] = 0",
                                 "t": "只有 a=0 的点能当起点"},
                                {"c": "cnt = 1", "t": "击败 3 号；边界：2 号(a=1)、4 号(a=3)，最小是 1"},
                                {"c": "cnt = 2", "t": "打 2 号（1 ≤ 1）；边界变成 1 号(a=2)、4 号(a=3)"},
                                {"c": "cnt = 3", "t": "打 1 号（2 ≤ 2）；边界只剩 4 号(a=3)"},
                                {"c": "cnt = 4 = n", "t": "打 4 号（3 ≤ 3），全部打完 → YES"}],
                         note="每一步都是「边界最小 ≤ cnt」。如果某一步边界最小都大于 cnt，这个起点就废了。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    while (T--) {
        int n, m;
        scanf("%d %d", &n, &m);
        vector<int> a(n + 1);
        for (int i = 1; i <= n; ++i) scanf("%d", &a[i]);
        vector<vector<int>> g(n + 1);
        for (int i = 0; i < m; ++i) {
            int u, v;
            scanf("%d %d", &u, &v);
            g[u].push_back(v);
            g[v].push_back(u);
        }

        vector<int> dead(n + 1, 0);   // 试过、并且注定失败的点，不再当起点
        vector<int> vis(n + 1, 0);    // 时间戳，省掉每次清空
        int stamp = 0;
        bool ok = false;

        for (int s = 1; s <= n && !ok; ++s) {
            if (a[s] != 0 || dead[s]) continue;      // 只有 a=0 且没被判死的点能当起点
            ++stamp;
            int cnt = 1;                             // 起点那只已经打掉
            vis[s] = stamp;
            vector<int> members{s};                  // 这次尝试打到的所有点
            priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> pq;
            for (int v : g[s])
                if (vis[v] != stamp) {
                    vis[v] = stamp;
                    pq.push({a[v], v});              // 小根堆：边界上最弱的先出
                }
            while (!pq.empty()) {
                auto [av, v] = pq.top();
                if (av > cnt) break;                 // 最弱的都打不动，后面更打不动
                pq.pop();
                ++cnt;
                members.push_back(v);
                for (int to : g[v])
                    if (vis[to] != stamp) {
                        vis[to] = stamp;
                        pq.push({a[to], to});
                    }
            }
            if (cnt == n) {
                ok = true;
                break;
            }
            for (int v : members) dead[v] = 1;       // 这批点永远不可能成为成功的起点
        }
        puts(ok ? "YES" : "NO");
    }
    return 0;
}''',
            explain=[
                ("if (a[s] != 0 || dead[s]) continue;",
                 "只有 a=0 的点能当起点；dead 是「试过并且注定失败」的点。"),
                ("int cnt = 1;", "起点那只怪已经打掉，所以从 1 开始数。"),
                ("if (av > cnt) break;", "堆顶是边界上最小的 a，它都打不动，边界上就没有能打的了。"),
                ("for (int v : members) dead[v] = 1;",
                 "这次打到的点（注意不含堆里打不动的边界点）永远不可能成为成功的起点。"),
                ("vis[to] != stamp", "用时间戳代替 memset，多测时不会退化成 O(n²)。"),
                ("if (cnt == n) ok = true", "只有打满 n 只才算成功；不连通时 cnt 到不了 n，自动判 NO。"),
            ],
            pitfalls=[
                "用大根堆：应该先打最弱的，堆顶要是 a 最小的那只。",
                "失败后只标记起点：S 里每一个点都不可能成功，漏标会 TLE。",
                "把堆里「打不动的边界点」也标成 dead：它们不在 S 里，可能正是别的起点的第一步。",
                "每次尝试都 <code>memset(vis)</code>：t 到 10⁴，直接 TLE；用时间戳。",
            ],
        ),
    ],

    warn=[
        "堆里 pair 存反了：写成 <code>pair&lt;点, 距离&gt;</code>，排序就按点编号来，最短路立刻失效。",
        "多源 Dijkstra 的初始距离写成 0：2014E 会变成「瞬移到所有马点」，答案小得离谱。",
        "有向边当无向边存：1801D 的航班是单向的，多存一条反方向，样例都过不去。",
        "该开 <code>long long</code> 的地方开成 int：2014E 的单程时间、1801D 的场数与钱、"
        "1842D 的 T 都能到 10¹¹ 以上。",
        "多测不清空：<code>vis</code>、<code>dead</code>、<code>dist</code> 都要重置；"
        "用时间戳代替 <code>memset</code>，别指望全局数组每轮自动归零。",
    ],

    math=MATH(
        "状态数 × 转移数：图论题的复杂度怎么念",
        [P("这一节四道题的复杂度，全都是一个乘法：<b>状态数 × 每个状态的转移数 × log</b>。"
           "分层图里多一维 k，状态数就 ×k，转移数通常也 ×k，所以「加一维」从来不是免费的。"),
         T(["题", "状态", "状态数", "总转移数", "复杂度"], [
             ["2014E", "<code>v</code>（两遍 Dijkstra 代替 2n 个点）", "n", "2m", "O((n+m) log n)"],
             ["1801D", "<code>(v, u)</code>，u 是见过的最大 w 城市", "n²", "n·m", "O((n²+nm) log n)"],
             ["1842D", "<code>v</code>，值是最短路", "n", "m", "O((n+m) log n)"],
             ["1810E", "边界上的怪（堆）", "n", "均摊 m", "O((n+m) log n)"],
         ]),
         P("代入具体上限：1801D 的 n=800、m=3000，<code>n² = 6.4×10⁵</code>、"
           "<code>n·m = 2.4×10⁶</code>——乘上 log 也就几千万，稳过。"
           "这就是为什么它允许 <code>O(n²)</code> 级别的状态：出题人把 n 压到了 800。"),
         P("再看溢出的量级。四道题里所有「会变大」的量："),
         T(["量", "上界", "需要"], [
             ["2014E 单程时间", "(n−1)×10⁶ ≈ 2×10¹¹", "long long"],
             ["1801D 演出场数", "(n−1)×10⁹ ≈ 8×10¹¹（w 最小时）", "long long"],
             ["1801D 剩钱", "p + 场数×w ≈ 10¹¹ 量级", "long long"],
             ["1842D 总时长 T", "(n−1)×10⁹ ≈ 1×10¹¹", "long long"],
             ["1810E 危险值 a_i", "≤ n = 2×10⁵", "int 够"],
         ]),
         P("记住两条线：<b>int 上限约 2.1×10⁹，long long 上限约 9.2×10¹⁸</b>。"
           "只要算式里出现「边权 × 点数」，先按 long long 写，回头再往下收窄——"
           "反过来做（先 int，WA 了再改）通常要浪费一次提交。")],
    ),

    reproduce=[
        "合上页面，把 Dijkstra 的 4 步默写一遍，重点检查 <code>pair</code> 的顺序、"
        "<code>greater&lt;&gt;</code>、以及 <code>if (du &gt; d[u]) continue;</code> 这三处。",
        "对 2014E：把有马的点改成只有 1 号点，再跑一次样例第 5 组，"
        "先手算「两人各自最早到每个点的时间」，再和程序输出对。",
        "对 1801D：把样例第 1 组的 <code>p</code> 从 2 改成 10⁹，答案应该变成 0——"
        "因为一场都不用演。再改成 0，看答案怎么变。",
        "对 1810E：自己造一条链 <code>a = [0,1,2,3,4]</code>，手算 cnt 的增长，"
        "再把程序里 <code>members</code> 打印出来对照扩展顺序。",
    ],

    think=[
        ("2014E 为什么可以把两个人完全拆开算？",
         "<b>结论</b>：因为在点上相遇 + 可以等，所以两人的行程互不约束，"
         "答案就是 <code>min_v max(t1[v], t2[v])</code>。"
         "<b>理由</b>：早到的人只需要在 v 等着，晚到的人什么时候到，相遇就是什么时候；"
         "两人的路径、上马时机都不需要「配合」，各自取最优即可。"
         "<b>常见错路</b>：去搜「两人同时出发、中途相遇」的状态，把 <code>(位置1, 位置2)</code> 当成状态——"
         "那是 n² 个状态，n 到 2×10⁵ 直接爆内存；而且根本不用考虑「两人同时移动」，因为可以等。"),
        ("1801D 里「场数少的方案一定更好」为什么成立？钱多的那个不是更宽松吗？",
         "<b>结论</b>：场数少一定更好，因为钱永远小于 <code>w_u</code>，补一场就能反超。"
         "<b>理由</b>：每次补钱都是补到「刚好够付这条边」，付完剩下的钱 <code>&lt; w_u</code>；"
         "所以 A 比 B 少一场时，A 再演一场就有 <code>g_A + w_u &gt; g_B</code>，"
         "场数追平、钱还更多，后面 B 能做的 A 都能做。"
         "<b>常见错路</b>：把「剩钱多」当第一关键字，于是贪心地多演几场——"
         "钱确实多了，但答案要的是场数最少。"),
        ("1810E 从一个起点失败后，凭什么把「打到的这一批点」全部划掉？",
         "<b>结论</b>：因为从这批点内部出发，永远走不出这批点。"
         "<b>理由</b>：失败说明这批点 S 的每个边界点都有 <code>a &gt; |S|</code>；"
         "而站在 S 内部，最多只能打掉 S 里的 |S| 只怪，cnt 到不了边界点的要求，"
         "所以任何从 S 内部开始的尝试都超不出 S。"
         "<b>常见错路</b>：只把起点划掉（其余点还要再试一遍，最坏 O(n²)）；"
         "或者反过来，把「堆里打不动的边界点」也划掉——那些点不在 S 里，"
         "完全可能是别的起点的第一步。"),
        ("1842D 的答案为什么是「最短路」，而不是别的什么？",
         "<b>结论</b>：因为每一场游戏都会把任意一条 1→n 的路径切至少一次，"
         "把所有场次的时长按「切了几次」摊到路径上，就得到 <code>T ≤ 路径长度</code>。"
         "<b>理由</b>：1 在 S 里、n 不在 S 里，沿路径走必然有一次从「在 S 内」跨到「在 S 外」，"
         "这一次跨越恰好是一条边的「恰好一个端点在 S 里」的时间；把这些时间按边展开再求和，"
         "上界就是路径的边权之和。"
         "<b>常见错路</b>：以为要枚举集合（2ⁿ 种），或者以为答案和「最小割」有关就去写网络流——"
         "本题的构造恰好只要按最短路分层，一层一局。"),
    ],

    refs=[
        "最短路与分层图的系统讲解：本课程《算竞教程》第 24 节。",
        "Codeforces 题单：<a href=\"https://codeforces.com/problemset?tags=shortest%20paths\" "
        "target=\"_blank\" rel=\"noopener\">shortest paths</a>。",
    ],
)
