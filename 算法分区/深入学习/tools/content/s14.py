# -*- coding: utf-8 -*-
"""第 14 节 · 博弈与决策 DP：先手到底赢在哪"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *

SECTION = LESSON(
    id=14,
    title="博弈与决策 DP：先手到底赢在哪",
    level="CF2000–2300",
    summary=("博弈题先别急着写搜索：先找「双方的最优策略长什么样」，把它变成一个不变量或一个 DP。"
             "这一节用四道题练两种思路：策略定型 + 决策 DP。"),
    minutes=160,
    tags=["博弈", "决策DP", "区间DP", "贪心"],

    intro=[
        P("博弈题最容易犯的错，是一上来就写 minimax 暴搜——状态是指数级的，n=100 就炸。"
          "真正要做的第一件事是问：<b>如果我是先手，我的最优策略有什么固定形状？</b>"
          "把形状定下来，博弈就退化成了普通的贪心或 DP。"),
        L([
            "<b>信号 1</b>：一方的操作受「之前吃过的最大值」限制。→ 按值排序，先想「我该吃最小的还是最大的」。",
            "<b>信号 2</b>：双方轮流、每次只能动一个位置。→ 把「轮到谁」写进状态，或者找先后手的奇偶性。",
            "<b>信号 3</b>：操作是「选一段区间 / 选两个位置」。→ 区间 DP 或配对 DP，先想最后一次操作。",
            "<b>信号 4</b>：答案是最小操作数 / 最小代价，且可行性单调。→ 二分答案 + 决策 DP。",
        ]),
        P("四道题按这个顺序排：<b>1975D</b> 先把「两人相遇再一起遍历」这个策略定下来；"
          "<b>1987D</b> 把 Alice 的策略定成「每次吃当前最小的」，只 DP Bob；"
          "<b>1733D2</b> 把「翻转两个位置」变成「配对差异位置」；"
          "<b>1927G</b> 把「选充电器」变成「区间覆盖 DP」。"),
    ],

    derives=[
        DERIVE(
            "博弈第一步：把「最优策略」变成一个固定形状",
            [P("拿 1987D 举例：Alice 每次必须吃严格大于她之前吃过的最大值的蛋糕。"
               "如果直接枚举她吃哪一块，分支立刻爆炸。但先想一步——她有没有必要跳过当前最小的可吃蛋糕？")],
            [
                ("先假设一个最简单的策略，再证明它不亏",
                 [P("Alice 的策略可以固定成：<b>每次吃当前能吃的、美味值最小的那块</b>。"
                    "因为所有更大的蛋糕都不会因为「她先吃了小的」而消失；先把小的吃掉，只会让后面的选择更多，"
                    "不会更少。"),
                  P("Bob 的策略则相反：他想让 Alice 少吃，就必须<b>把某一整种美味值全部吃光</b>，"
                    "让 Alice 永远够不到这个值。吃一半没有意义——剩下那一块仍然会被 Alice 吃掉。")],
                 [P("这一步把「每轮吃哪块」的指数选择，压成了「Bob 决定消灭哪几种美味值」的组合问题。")]),
                ("把「消灭一种值」的代价算出来",
                 [P("设第 i 种美味值有 <code>b_i</code> 块。Bob 要消灭它，得花 <code>b_i</code> 个回合。"
                    "而 Alice 从当前值走到第 i 种值，中间会吃掉 i−1 种值，也就是 Bob 只有 i−1 个回合可用。"
                    "所以「消灭前 i 种里的 j 种」必须满足 <code>总回合 ≤ i−j</code>。")],
                 [P("这个不等式是整道题的钥匙：Bob 的回合数不是无限的，他只能消灭「来得及吃完」的那些值。")]),
                ("DP：Bob 消灭了几种",
                 [P("令 <code>f[i][j]</code> = 考虑前 i 种值、Bob 消灭了 j 种时，Bob 花掉的最少回合数。"
                    "第 i 种要么不消灭（<code>f[i−1][j]</code>），要么消灭（<code>f[i−1][j−1]+b_i</code>，"
                    "并要求这个回合数 ≤ i−j）。"),
                  P("最后 Alice 吃掉的就是 <code>m − max(j)</code>，其中 m 是不同值的种数。")],
                 [P("状态 O(m²)，m≤n≤5000，转移 O(1)；总复杂度 O(n²)，跑得动。")]),
            ],
            [P("<b>博弈题的第一步不是搜，是「把一方的策略定型」</b>。"
               "定型之后，另一方的选择就变成了一个普通的计数/DP 问题。"),
             P("如果双方都定不了型，再考虑「把轮到谁写进状态」——这就是下一张卡要讲的决策 DP。")],
            cover="覆盖：Alice 吃最小可吃 / Bob 消灭整种值 / f[i][j] / O(n²)",
            think=[
                ("为什么 Alice 一定要吃「当前最小」的可吃蛋糕，而不是吃最大的？",
                 "<b>结论</b>：吃最小的不会减少她以后能吃的集合，吃最大的反而会把中间那些值全部跳过。"
                 "<b>理由</b>：她的限制是「严格大于之前吃过的最大值」；吃一个较小的值，之后仍然可以吃所有更大的值；"
                 "吃一个很大的值，中间那些值就永远吃不到了。"
                 "<b>常见错路</b>：以为 Alice 应该贪心吃最大的来「抢先手」，实际上那会把自己的路走窄。"),
                ("Bob 为什么必须「整种值全部吃光」才有意义？",
                 "<b>结论</b>：只吃一部分，剩下的那一块仍然会被 Alice 吃掉，Bob 的回合就白花了。"
                 "<b>理由</b>：Alice 只要还有任意一块该值的蛋糕，且该值大于她当前最大值，她就能吃。"
                 "<b>常见错路</b>：把 Bob 的回合用来吃「Alice 马上要吃的那一块」，但同值还有剩，Alice 换一块继续吃。"),
            ]),

        DERIVE(
            "决策 DP：把「这一步选什么」变成状态转移",
            [P("1733D2 和 1927G 都属于「操作序列」类问题：每一步选两个位置翻转，或选一个充电器覆盖一段。"
               "直接搜操作序列是指数级；但注意到<b>操作的效果可以合并</b>——"
               "翻转两次等于没翻，覆盖两次等于覆盖一次。于是可以把「当前局面」压成几个数，再 DP。")],
            [
                ("先找「操作的效果」而不是「操作的顺序」",
                 [P("1733D2 里，翻转两个位置只改变这两个位置的奇偶性。所以真正要关心的不是「先翻哪对」，"
                    "而是「哪些位置最后被翻了奇数次」——也就是初始不同的那些位置。"
                    "每个操作选两个位置，等价于把这些位置两两配对；配对方式决定总花费。")],
                 [P("这一步把「操作序列」压成了「差异位置的配对」，状态从 2^n 变成了 n。")]),
                ("把配对代价写成区间 DP",
                 [P("1733D2 的配对有两种代价：相邻位置翻转花 x，非相邻花 y。把差异位置排序后，"
                    "相邻配对可以按距离算，非相邻配对可以统一按 y 算。"
                    "于是可以设 <code>dp[i]</code> 表示前 i 个差异位置处理完的最小花费，"
                    "转移要么和 i−1 配，要么和 i−2 配。")],
                 [P("为什么只和 i−1、i−2 配？因为最优配对在排序后不会交叉——"
                    "如果两对位置交叉，交换配对不会让总距离变大。")]),
                ("区间覆盖：先想「最后一个充电器覆盖了哪一段」",
                 [P("1927G 里每个充电器只能选一个方向。固定最后一个被使用的充电器 i，它要么向左覆盖 "
                    "<code>[l_i, i]</code>，要么向右覆盖 <code>[i, r_i]</code>。"
                    "把它覆盖的那一段从问题里切掉，剩下的就是更小的前缀/后缀，可以递归成 DP。")],
                 [P("设 <code>dp[i]</code> 表示覆盖前 i 格的最少次数，转移时枚举「谁覆盖了第 i 格」，"
                    "再用前缀的 dp 拼起来。")]),
            ],
            [P("<b>决策 DP 的核心：把「操作的效果」写进状态，而不是记录操作序列。</b>"
               "翻转看奇偶、覆盖看并集、配对看距离——效果一旦能合并，状态就从指数降到多项式。")],
            cover="覆盖：效果合并 / 差异位置配对 / 区间覆盖 DP",
            think=[
                ("1733D2 里，为什么差异位置排序后可以假设最优配对不交叉？",
                 "<b>结论</b>：如果两对 (a,c)、(b,d) 满足 a<b<c<d，改成 (a,b)、(c,d) 或 (a,d)、(b,c) 不会更差。"
                 "<b>理由</b>：距离函数满足三角形不等式，交叉配对的总距离不会比不交叉更小；"
                 "而 y 的代价与距离无关，交叉与否都一样。"
                 "<b>常见错路</b>：直接按原顺序两两配对，不做交换论证，漏掉更优的嵌套配对。"),
            ]),
    ],

    walk=WALK(
        "区间 DP：从两端取数，先手最多领先多少",
        [P("玩具数据：<code>a = [3, 9, 1, 2]</code>。两人轮流从<b>两端</b>取一个数，先手先取，"
           "都取最优，求先手总分 − 后手总分的最大值。"),
         C("输入：\n4\n3 9 1 2\n输出：\n7"),
         P("为什么是 7：先手取 3，剩下 [9,1,2]；后手无论取 9 还是 2，先手都能拿到另一端……"
           "手算所有分支，先手 12 分、后手 5 分，差 7。题单见 "
           "<a href=\"https://codeforces.com/problemset?tags=game%20theory\" target=\"_blank\" rel=\"noopener\">"
           "Codeforces · game theory</a>。")],
        [
            ("把「两人得分」压成一个差值",
             [P("不用分别记先手、后手的分。令 <code>dp[l][r]</code> = 当前轮到的人，在区间 <code>[l,r]</code> 上"
                "能取得的「自己分 − 对方分」的最大值。"),
              C("dp[l][r] = max(a[l] - dp[l+1][r], a[r] - dp[l][r-1]);")],
             [P("取了 <code>a[l]</code> 之后，轮到对方在 <code>[l+1,r]</code> 上取；"
                "对方能取得的「自己−我」是 <code>dp[l+1][r]</code>，所以我的净胜是 "
                "<code>a[l] − dp[l+1][r]</code>。这就是「负号转移」的来源。")]),
            ("边界：只剩一个数",
             [P("区间长度 1 时，当前玩家只能取它，净胜就是它本身。"),
              C(r'''for (int i = 1; i <= n; ++i) dp[i][i] = a[i];''')],
             [P("区间长度从 1 开始推；长度 0 不需要，因为每次至少取一个数。")]),
            ("按区间长度从小到大推",
             [P("<code>dp[l][r]</code> 依赖更短的区间，所以外层枚举长度，内层枚举左端点。"),
              C(r'''for (int len = 2; len <= n; ++len)
    for (int l = 1; l + len - 1 <= n; ++l) {
        int r = l + len - 1;
        dp[l][r] = max(a[l] - dp[l+1][r], a[r] - dp[l][r-1]);
    }''')],
             [P("不能按 l 从 1 到 n、r 从 l 到 n 推：<code>dp[l+1][r]</code> 还没算。"
                "长度从小到大是区间 DP 的固定顺序。")]),
            ("完整程序",
             [P("加上读入、输出和边界，就是可提交版本。"),
              C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> a(n + 1);
    for (int i = 1; i <= n; ++i) cin >> a[i];

    vector<vector<long long>> dp(n + 2, vector<long long>(n + 2, 0));
    for (int i = 1; i <= n; ++i) dp[i][i] = a[i];

    for (int len = 2; len <= n; ++len)
        for (int l = 1; l + len - 1 <= n; ++l) {
            int r = l + len - 1;
            dp[l][r] = max(a[l] - dp[l + 1][r], a[r] - dp[l][r - 1]);
        }

    cout << dp[1][n] << "\n";
    return 0;
}''')],
             [P("这份代码是 O(n²) 时间、O(n²) 空间；n=5000 时 25M 个 long long 约 200MB，"
                "如果内存紧，可以滚成一维（但先写对二维）。")]),
        ],
        [P("<b>题型特征</b>：两人轮流从两端取、每次取一个或一段；答案问「先手最多/最少多少」。"),
         P("<b>复杂度</b>：区间数 O(n²)，每个 O(1) 转移；空间 O(n²) 或滚动 O(n)。"),
         L(["「负号转移」：<code>a[l] − dp[l+1][r]</code>，因为取完之后角色互换。",
            "先手必胜/必败题不要用 dp 值，改用布尔态 + 必胜必败转移。",
            "按区间长度推，不要按左右端点推。"])],
        cover="覆盖：区间 DP / 负号转移 / 按长度推",
        tags=["模型：区间 DP", "O(n²)", "坑：转移顺序与负号"],
        think=[
            ("如果两人不是「最优」，而是随机取，这个 DP 还能用吗？",
             "<b>结论</b>：不能，改成求期望。"
             "<b>理由</b>：<code>dp</code> 里的 max 是「对方也最优」的假设；随机时要用概率加权。"
             "<b>常见错路</b>：把 max 改成平均值却忘了角色互换的负号。"),
        ]),

    problems=[
        PROB(
            name="Paint the Tree",
            pid="1975D",
            rating=1700,
            link="https://codeforces.com/problemset/problem/1975/D",
            statement=[
                P("一棵 <code>n</code> 个点的树，初始所有点白色。棋子 A 在 <code>a</code>，棋子 B 在 <code>b</code>。"
                  "每一步按顺序做两件事：A 走到相邻点，如果目标是白色就染红；B 走到相邻点，如果目标是红色就染蓝。"
                  "初始 <code>a</code> 是红色；若 <code>a=b</code>，则 <code>a</code> 一开始就是蓝色。"
                  "两个棋子每一步都必须移动，可以重合。求把所有点染蓝的最少步数。"),
                P("<b>输入</b>：第一行 <code>t</code>。每组第一行 <code>n</code>，第二行 <code>a b</code>，"
                  "接下来 <code>n−1</code> 行每行一条边。<code>1≤n≤2×10⁵</code>，所有 n 之和 ≤2×10⁵。"),
                P("<b>输出</b>：每组一行，最少步数。"),
            ],
            sample_in=("3\n2\n1 2\n1 2\n5\n1 2\n1 2\n1 3\n1 4\n1 5\n"
                       "8\n5 4\n7 1\n1 5\n1 8\n8 3\n7 2\n8 6\n3 4"),
            sample_out="2\n8\n13",
            hint=["最优策略一定是：两人先沿最短路走到某个相遇点，再一起把剩下的树走一遍。",
                  "从相遇点出发遍历整棵树、不用回到起点，最少步数是 <code>2(n−1) − 最远深度</code>。相遇点取 a、b 路径的中点。"],
            idea=[
                P("先想「如果不考虑另一个人，一个人从 x 出发把整棵树走一遍、最后停在哪」："
                  "每条边至少走两次（下去、回来），只有最后停留的那条根到叶路径可以只走一次。"
                  "所以最少步数 = <code>2(n−1) − maxDepth(x)</code>，其中 maxDepth 是从 x 出发的最远距离。"),
                P("两个人一起走时，最优策略是<b>先让 A、B 沿 a–b 的最短路走到同一个点 x，再一起从 x 出发遍历整棵树</b>。"
                  "在遍历阶段，A 在前把白点染红，B 跟在后把红点染蓝，两人同步移动，"
                  "所有点最终都会被 B 染蓝。"),
                P("相遇点 x 取 a–b 路径的中点。距离为偶数时中点是唯一的；距离为奇数时有两个中点，"
                  "代码里的走法会自动处理「多走一步」的奇偶修正。"),
                P("具体实现：以 a 为根求深度和父亲；让 b 沿父亲往 a 走，走到中点附近，"
                  "统计 B 走的步数 <code>cnt</code>，以及是否需要奇偶修正 <code>ok</code>。"
                  "再以相遇点 x 为根求一遍深度，取最大深度 <code>md</code>。"
                  "答案 = <code>2(n−1) − md + cnt + ok</code>。"),
                P("为什么是 <code>2(n−1)−md</code>：遍历整棵树时，除最后一条从 x 到最深叶的路径外，"
                  "每条边都要下去再回来；最后那条路径只下去不回，所以省掉 <code>md</code> 步。"),
            ],
            diagram=DIAG("btree",
                         cap="样例 2：5 个点的星形，a=1（中心）、b=2（叶子）。相遇后从中心出发，最远深度 1，答案 2×4−1+1=8",
                         root={"t": "1", "kids": [{"t": "2", "cells": ["a"]}, {"t": "3"}, {"t": "4"}, {"t": "5"}]},
                         note="B 从 2 走到 1 需要 1 步（cnt=1），奇偶修正 ok=0；从 1 出发最远深度 1，"
                              "总步数 8−1+1=8。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n, a, b;
        cin >> n >> a >> b;
        vector<vector<int>> g(n + 1);
        for (int i = 0; i < n - 1; ++i) {
            int u, v;
            cin >> u >> v;
            g[u].push_back(v);
            g[v].push_back(u);
        }

        // 第一次 DFS：以 a 为根，求深度和父亲
        vector<int> par(n + 1, 0), dep(n + 1, 0), st;
        dep[a] = 1;
        st.push_back(a);
        while (!st.empty()) {
            int u = st.back();
            st.pop_back();
            for (int v : g[u]) if (v != par[u]) {
                par[v] = u;
                dep[v] = dep[u] + 1;
                st.push_back(v);
            }
        }

        // 让 b 沿最短路往 a 走，走到中点附近
        int cnt = 0, ok = 0, x = b;
        for (int i = 1; i <= n; ++i) {
            if (dep[x] == i) { ++cnt; break; }
            if (dep[x] > i + 1) { x = par[x]; ++cnt; }
            else { x = par[x]; ++cnt; ok = 1; break; }
        }

        // 第二次 DFS：以相遇点 x 为根，求最大深度
        vector<int> par2(n + 1, 0), dep2(n + 1, 0);
        dep2[x] = 1;
        st.push_back(x);
        while (!st.empty()) {
            int u = st.back();
            st.pop_back();
            for (int v : g[u]) if (v != par2[u]) {
                par2[v] = u;
                dep2[v] = dep2[u] + 1;
                st.push_back(v);
            }
        }
        int md = 0;
        for (int i = 1; i <= n; ++i) md = max(md, dep2[i]);

        cout << 2 * (n - 1) - md + cnt + ok << "\n";
    }
    return 0;
}''',
            explain=[
                ("dep[a] = 1", "深度从 1 开始，和中点走法的边界对齐。"),
                ("x = par[x]; ++cnt;", "B 每一步都往 A 的方向走；cnt 就是相遇前 B 走的步数。"),
                ("else { ... ok = 1; break; }", "距离为奇数/偶数时，B 会「走过中点」；ok 是这一步的奇偶修正。"),
                ("md = max(dep2[i])", "从相遇点出发的最远距离；最后一条路径不用回头。"),
                ("2 * (n - 1) - md + cnt + ok", "遍历整棵树 2(n−1)，省掉最远路径 md，再加相遇前的步数与修正。"),
            ],
            pitfalls=[
                "把答案写成 <code>2(n−1)−md</code>：漏了两人相遇前的步数，样例 2 会输出 7 而不是 8。",
                "以为 A、B 可以「原地等」：每一步两个棋子都必须移动，不能停。",
                "相遇点直接取 <code>b</code> 或 <code>a</code>：只有路径中点才能让 <code>max(dis)</code> 最小。",
                "用递归 DFS：n=2×10⁵ 会爆栈，必须迭代。",
            ],
        ),

        PROB(
            name="World is Mine",
            pid="1987D",
            rating=1800,
            link="https://codeforces.com/problemset/problem/1987/D",
            statement=[
                P("有 <code>n</code> 块蛋糕，第 i 块美味值 <code>a_i</code>。Alice 和 Bob 轮流吃，Alice 先手："
                  "Alice 每次只能吃<b>严格大于</b>她之前吃过的所有蛋糕的最大值的一块；Bob 每次可以吃任意一块。"
                  "当前玩家没有合法蛋糕时游戏结束。Alice 想让自己吃到的块数尽量多，Bob 想让她尽量少。"
                  "求双方最优时 Alice 吃到的块数。"),
                P("<b>输入</b>：第一行 <code>t</code>。每组第一行 <code>n</code>，第二行 n 个 <code>a_i</code>。"
                  "<code>1≤n≤5000</code>，<code>1≤a_i≤n</code>，所有 n 之和 ≤5000。"),
                P("<b>输出</b>：每组一行，Alice 吃到的块数。"),
            ],
            sample_in=("9\n4\n1 4 2 3\n3\n1 1 1\n5\n1 4 2 3 4\n4\n3 4 1 4\n1\n1\n"
                       "8\n4 3 2 5 6 8 3 4\n7\n6 1 1 3 5 3 1\n"
                       "11\n6 11 6 8 7 5 3 11 2 3 5\n"
                       "17\n2 6 5 3 9 1 6 2 5 6 3 2 3 9 6 1 6"),
            sample_out="2\n1\n3\n2\n1\n3\n2\n4\n4",
            hint=["Alice 的最优策略可以固定成：每次吃「当前能吃的最小值」。她不需要跳过小的去吃大的。",
                  "Bob 要阻止 Alice 吃某种值，必须把这种值的所有蛋糕吃光；只吃一半没有用。"],
            idea=[
                P("先把 Alice 的策略定下来：她每次吃当前能吃的<b>最小</b>值。"
                  "因为所有更大的值都不会因为先吃小的而消失，先吃小的只会让后面的选择更多。"),
                P("于是 Alice 会按美味值从小到大，一种一种地吃过去。Bob 想让她少吃，唯一的办法是"
                  "<b>把某一种值的所有蛋糕都吃光</b>，让 Alice 永远够不到这个值。吃一半没有意义。"),
                P("把不同美味值排序，设第 i 种有 <code>b_i</code> 块，一共 m 种。"
                  "Bob 要消灭前 i 种里的 j 种，需要吃掉这些种的全部蛋糕，总回合数是这些 <code>b</code> 的和。"
                  "而 Alice 从第 1 种走到第 i 种，只给 Bob 留下 <code>i−j</code> 个回合（她每吃一种，Bob 才能动一次）。"
                  "所以必须满足 <code>花费 ≤ i−j</code>。"),
                P("令 <code>f[i][j]</code> = 前 i 种里 Bob 消灭 j 种所需的最少回合数。"
                  "转移：不消灭第 i 种 → <code>f[i−1][j]</code>；消灭 → <code>f[i−1][j−1]+b_i</code>，"
                  "前提是 <code>f[i−1][j−1]+b_i ≤ i−j</code>。"),
                P("最后从大到小找最大的可行 j，Alice 吃到的就是 <code>m−j</code>。"
                  "复杂度 O(m²) ≤ O(n²)，n=5000 时 25M 次转移，稳过。"),
            ],
            diagram=DIAG("matrix",
                         cap="样例 1：a=[1,4,2,3] 合成 4 种值，Bob 最多只能消灭 2 种，Alice 吃 2 块",
                         head_row=["值", "1", "2", "3", "4"],
                         head_col=["b_i", "Alice 吃?", "Bob 消灭?"],
                         rows=[["1", "1", "1", "1"], ["√", "√", "×", "×"], ["×", "×", "√", "√"]],
                         note="Bob 若想消灭 3、4 两种，需要 2 个回合；但 Alice 走到第 3 种时 Bob 只有 2 个回合，"
                              "看似可行；再想消灭 1、2 就需要更多回合，超过可用回合，所以最多消灭 2 种。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        cin >> n;
        vector<int> a(n);
        for (int &x : a) cin >> x;
        sort(a.begin(), a.end());

        vector<int> b(1, 0);                 // b[1..m]：每种值的出现次数
        for (int i = 0; i < n; ) {
            int j = i;
            while (j < n && a[j] == a[i]) ++j;
            b.push_back(j - i);
            i = j;
        }
        int m = (int)b.size() - 1;
        const int INF = 1e9;

        // f[i][j]：前 i 种值里 Bob 消灭 j 种，最少花多少回合
        vector<vector<int>> f(m + 1, vector<int>(m + 1, INF));
        f[0][0] = 0;
        for (int i = 1; i <= m; ++i) {
            for (int j = 0; j <= i; ++j) {
                f[i][j] = f[i - 1][j];       // 不消灭第 i 种
                if (j > 0 && f[i - 1][j - 1] + b[i] <= i - j)
                    f[i][j] = min(f[i][j], f[i - 1][j - 1] + b[i]);
            }
        }

        int ans = 0;
        for (int j = m; j >= 0; --j) {
            if (f[m][j] < INF) { ans = m - j; break; }
        }
        cout << ans << "\n";
    }
    return 0;
}''',
            explain=[
                ("sort(a.begin(), a.end())", "按值排序后，同一种值聚在一起，方便统计 b_i。"),
                ("f[i][j] = f[i - 1][j]", "Bob 不消灭第 i 种值，代价不变。"),
                ("f[i-1][j-1] + b[i] <= i - j", "消灭第 i 种需要 b_i 个回合，且不能超过 Bob 可用的 i−j 个回合。"),
                ("ans = m - j", "Bob 最多消灭 j 种，Alice 就吃到剩下的 m−j 种。"),
            ],
            pitfalls=[
                "以为 Bob 可以「吃一半」：剩下半种仍然会被 Alice 吃到，必须整种吃光。",
                "把约束写成 <code>花费 ≤ i</code>：Alice 每吃一种，Bob 才有一个回合，可用回合是 <code>i−j</code>。",
                "忘了 Alice 先手：第 1 种值 Alice 可以立刻吃，Bob 没有机会先消灭它。",
                "f 的 j 从 0 到 i，不要多开或少开。",
            ],
        ),

        PROB(
            name="Zero-One (Hard Version)",
            pid="1733D2",
            rating=2000,
            link="https://codeforces.com/problemset/problem/1733/D2",
            statement=[
                P("给两个长度为 <code>n</code> 的 01 串 <code>a</code>、<code>b</code>。一次操作选两个下标 "
                  "<code>l&lt;r</code>，把 <code>a_l</code>、<code>a_r</code> 都取反。"
                  "如果 <code>r=l+1</code>，花费 <code>x</code>；否则花费 <code>y</code>。"
                  "求把 a 变成 b 的最小花费，无解输出 −1。"),
                P("<b>输入</b>：第一行 <code>t</code>。每组第一行 <code>n,x,y</code>，接下来两行 a、b。"
                  "<code>5≤n≤5000</code>，<code>1≤x,y≤10⁹</code>，所有 n 之和 ≤5000。"),
                P("<b>输出</b>：每组一行，最小花费或 −1。"),
            ],
            sample_in=("6\n5 8 9\n01001\n00101\n6 2 11\n000001\n100000\n5 7 2\n01000\n11011\n"
                       "7 8 3\n0111001\n0100001\n6 3 4\n010001\n101000\n5 10 1\n01100\n01100"),
            sample_out="8\n10\n-1\n6\n7\n0",
            hint=["先只看 a、b 不同的位置。一次操作翻转两个位置，所以不同位置数必须是偶数。",
                  "不同位置只有 2 个时要特判相邻；≥4 个时可以把它们排序后做配对 DP。"],
            idea=[
                P("先求差异位置 <code>p</code>。每次操作翻转两个位置，所以差异位置数 <code>m</code> 必须是偶数，"
                  "否则永远消不掉，输出 −1。m=0 输出 0。"),
                P("把 p 排序。一次操作等价于把两个差异位置配对；操作的花费只取决于这两个位置的距离："
                  "相邻（距离 1）花 x，非相邻花 y。但如果距离 d&gt;1，也可以沿着路径做 d 次相邻翻转，"
                  "总花费 d×x；所以一对位置的实际代价是 <code>min(y, d×x)</code>。"),
                P("<b>m=2 特判</b>：如果两个位置相邻，可以花 x 直接翻；也可以借用第三个位置，"
                  "做两次非相邻操作花 2y（n&gt;2 时）；所以代价 <code>min(x,2y)</code>，n=2 时只能 x。"
                  "如果不相邻，代价 <code>min(y, d×x)</code>。"),
                P("<b>m≥4</b>：可以两两配对。配对不会交叉（交叉交换后距离和不变或更小），"
                  "所以按排序后的顺序做 DP：<code>dp[i]</code> 表示前 i 个差异位置处理完的最小花费。"
                  "第 i 个可以和第 i−1 个配（<code>dp[i−2] + 2×d×x</code> 的双倍写法），"
                  "也可以留给「y 配对」（<code>dp[i−1] + y</code> 的双倍写法）。"),
                P("为了不用浮点数，代码把所有花费乘 2：<code>dp[1]=y</code>，"
                  "<code>dp[i]=min(dp[i−2]+2×d×x, dp[i−1]+y)</code>，最后 <code>dp[m]/2</code> 向上取整。"
                  "m≥4 时这条 DP 已经包含了「用 y 两两配对」和「相邻用 x」两种情况。"),
            ],
            diagram=DIAG("array",
                         cap="样例 1：a、b 只在位置 2、3 不同，相邻，x=8，y=9，代价 min(8,18)=8",
                         cells=["0", "1", "0", "0", "1"],
                         idx=True, hl=[1, 2], marks={1: "差异", 2: "差异"},
                         note="两个差异位置相邻，直接花 x=8 翻转；借第三个位置做两次 y 要 18，更贵。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        long long x, y;
        string a, b;
        cin >> n >> x >> y >> a >> b;

        vector<int> p;
        for (int i = 0; i < n; ++i)
            if (a[i] != b[i]) p.push_back(i);

        int m = (int)p.size();
        if (m % 2 == 1) { cout << -1 << "\n"; continue; }
        if (m == 0) { cout << 0 << "\n"; continue; }

        if (m == 2) {
            if (p[1] == p[0] + 1) {
                if (n == 2) cout << x << "\n";
                else cout << min(x, 2 * y) << "\n";
            } else {
                cout << min(y, (long long)(p[1] - p[0]) * x) << "\n";
            }
            continue;
        }

        const long long INF = (long long)4e18;
        vector<long long> dp(m + 1, INF);
        dp[0] = 0;
        dp[1] = y;                                  // 多出来的那个先用 y/2 记
        for (int i = 2; i <= m; ++i) {
            long long adj = 2LL * (p[i - 1] - p[i - 2]) * x;
            dp[i] = min(dp[i - 2] + adj, dp[i - 1] + y);
        }
        cout << (dp[m] + 1) / 2 << "\n";
    }
    return 0;
}''',
            explain=[
                ("if (m % 2 == 1)", "每次翻转两个位置，差异数必须偶数。"),
                ("p[1] == p[0] + 1", "m=2 且相邻时要特判，因为可以借第三个位置做两次 y。"),
                ("min(x, 2 * y)", "相邻两个差异：直接翻 x，或借位两次 2y。"),
                ("dp[1] = y", "双倍花费写法：一个差异先按 y/2 记，最后整体除以 2。"),
                ("dp[i - 2] + 2 * d * x", "第 i 个和第 i−1 个配对，距离 d 用 d 次相邻翻转。"),
                ("dp[i - 1] + y", "第 i 个暂时不配，留给后面的 y 配对；双倍后是 y。"),
            ],
            pitfalls=[
                "m=2 相邻时直接输出 min(x,y)：漏了「借第三个数做两次 y」的 2y 方案。",
                "n=2 且两个位置相邻时用 2y：没有第三个位置可借，只能 x。",
                "m≥4 时只考虑 y 配对：x 很小时相邻配对更便宜。",
                "花费和答案用 int：x、y 到 1e9，路径长度到 5000，乘起来到 5×10¹²。",
            ],
        ),

        PROB(
            name="Paint Charges",
            pid="1927G",
            rating=2300,
            link="https://codeforces.com/problemset/problem/1927/G",
            statement=[
                P("有 <code>n</code> 个格子排成一排，第 i 格有一个大小为 <code>a_i</code> 的充电器。"
                  "每个充电器最多用一次，可以选方向：向左覆盖 <code>[max(1,i−a_i+1), i]</code>，"
                  "或向右覆盖 <code>[i, min(n,i+a_i−1)]</code>，也可以不用。"
                  "求覆盖所有格子的最少使用次数。"),
                P("<b>输入</b>：第一行 <code>t</code>。每组第一行 <code>n</code>，第二行 n 个 <code>a_i</code>。"
                  "<code>1≤n≤100</code>，<code>1≤a_i≤n</code>，所有 n 之和 ≤1000。"),
                P("<b>输出</b>：每组一行，最少次数。"),
            ],
            sample_in=("13\n1\n1\n2\n1 1\n2\n2 1\n2\n1 2\n2\n2 2\n3\n1 1 1\n3\n3 1 2\n3\n1 3 1\n"
                       "7\n1 2 3 1 2 4 2\n7\n2 1 1 1 2 3 1\n10\n2 2 5 1 6 1 8 2 8 2\n"
                       "6\n2 1 2 1 1 2\n6\n1 1 4 1 3 2"),
            sample_out="1\n2\n1\n1\n1\n3\n1\n2\n3\n4\n2\n3\n3",
            hint=["每个充电器只有左/右两种覆盖，n≤100，可以用 DP 覆盖前缀。",
                  "固定「谁覆盖了第 i 格」，分三种情况：i 向左、某个 j 向右覆盖过 i、两个充电器一左一右接上。"],
            idea=[
                P("设 <code>l_i=max(1,i−a_i+1)</code>、<code>r_i=min(n,i+a_i−1)</code>。"
                  "问题变成：从 n 个「以 i 为一端」的区间里选若干个，每个 i 最多选一个方向，覆盖 [1,n]，最少几个。"),
                P("令 <code>dp[i]</code> = 覆盖前 i 格的最少次数。考虑谁覆盖了第 i 格，有三种情况："),
                L([
                    "<b>i 自己向左</b>：覆盖 <code>[l_i,i]</code>。只要前 <code>l_i−1</code> 格被覆盖，"
                    "就能接上：<code>dp[i] ← min(dp[j−1]+1)</code>，j 从 l_i 到 i。",
                    "<b>某个 j≤i 向右</b>：覆盖到 <code>r_j≥i</code>。那么前 j−1 格被覆盖即可："
                    "<code>dp[i] ← min(dp[j−1]+1)</code>，j 从 1 到 i 且 r_j≥i。",
                    "<b>两个充电器接上</b>：j 向右覆盖过 i，k 在 [j,i] 向左覆盖到 j 或更左。"
                    "这时用 2 个充电器把 [某段, i] 一次接起来，枚举 j、k，用 <code>dp[L−1]+2</code> 更新。",
                ]),
                P("第三种情况是这题的关键：如果只枚举「一个充电器覆盖 i」，会漏掉「j 向右、k 向左互相接上」的组合。"
                  "实现时枚举 j 从 i−1 往左，维护 k 能向左覆盖到的最左点 L，以及可用的前缀范围 [L,R]，"
                  "用 <code>dp[L−1]+2</code> 更新 <code>dp[i]</code>。"),
                P("n≤100，O(n³) 也能过；代码里的写法是 O(n²) 的经典实现。"),
            ],
            diagram=DIAG("array",
                         cap="样例 13：a=[1,1,4,1,3,2]，第 3 个向右覆盖 [3,6]，第 1 个覆盖 [1,1] 不够；正确方案 3 次",
                         cells=["1", "1", "4", "1", "3", "2"], idx=True,
                         hl=[0, 2, 4], marks={0: "左", 2: "右", 4: "左"},
                         note="第 3 个充电器向右覆盖 3..6；第 1 个覆盖 1；第 2 个覆盖 2——共 3 次。"
                              "只靠第 3 个和另一个充电器覆盖不了 1、2 两格。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        cin >> n;
        vector<int> a(n + 1), l(n + 1), r(n + 1);
        for (int i = 1; i <= n; ++i) {
            cin >> a[i];
            l[i] = max(i - a[i] + 1, 1);
            r[i] = min(i + a[i] - 1, n);
        }

        const int INF = 1e9;
        vector<int> dp(n + 1, INF);
        dp[0] = 0;

        for (int i = 1; i <= n; ++i) {
            // 情况 1：i 向左覆盖 [l_i, i]
            for (int j = l[i]; j <= i; ++j)
                dp[i] = min(dp[i], dp[j - 1] + 1);

            // 情况 2：某个 j<=i 向右覆盖到 i
            for (int j = 1; j <= i; ++j)
                if (r[j] >= i)
                    dp[i] = min(dp[i], dp[j - 1] + 1);

            // 情况 3：j 向右、k 向左接上，两个充电器一起覆盖 [L, i]
            int L = i + 1, R = i, x = i;
            for (int j = i - 1; j >= 1; --j) {
                if (r[j] < i) continue;
                R = min(L - 1, j);
                for (; x > j; --x)
                    if (l[x] <= j) L = min(L, l[x]);
                for (int k = L; k <= R; ++k)
                    dp[i] = min(dp[i], dp[k - 1] + 2);
            }
        }

        cout << dp[n] << "\n";
    }
    return 0;
}''',
            explain=[
                ("l[i] / r[i]", "第 i 个充电器向左、向右能覆盖的区间。"),
                ("for (int j = l[i]; j <= i; ++j)", "i 自己向左：前 j−1 格已覆盖即可接上。"),
                ("if (r[j] >= i)", "j 向右能盖到 i：前 j−1 格覆盖后，用 1 次接上。"),
                ("L = i + 1, R = i, x = i", "情况 3 的双指针：L 是当前能接到的最左点，R 是可以用 dp 的前缀右端。"),
                ("dp[k - 1] + 2", "j 向右 + k 向左两个充电器，接上前 k−1 格。"),
            ],
            pitfalls=[
                "只写情况 1、2：会漏掉「j 向右、k 向左接上」的组合，样例 13 输出 2 而不是 3。",
                "把情况 3 写成枚举 j、k 的 O(n³)：n=100 也能过，但边界容易写错。",
                "区间端点按 0 开始算：题面是 1 开始，<code>l_i=max(1,i−a_i+1)</code>。",
                "dp 初值用 0：没覆盖的前缀应是无解，除了 dp[0]=0。",
            ],
        ),
    ],

    warn=[
        "博弈题先想「最优策略的形状」，不要一上来写暴搜。1987D 定型后只剩一个 O(n²) DP。",
        "1733D2 的 m=2 相邻特判最容易漏：<code>min(x, 2y)</code>，n=2 时只能 x。",
        "1927G 的第三种转移（j 向右、k 向左）不能省：只枚举一个充电器会少算。",
        "1975D 每一步两个棋子都必须移动，不能原地等；相遇点取路径中点。",
        "所有花费/深度用 long long：1733D2 的 <code>d×x</code> 可到 5×10¹²。",
    ],

    math=MATH(
        "博弈 DP 的状态数：为什么 O(n²) 够用",
        [P("这一节三道 DP 的状态数分别是：1987D 的 <code>m²</code>（m 是不同值种数，m≤n）、"
           "1733D2 的 <code>m</code>（差异位置数）、1927G 的 <code>n</code>（前缀长度）。"
           "它们都不是 <code>2^n</code>，因为「策略定型」或「效果合并」把历史压掉了。"),
         T(["题", "状态", "转移", "复杂度"], [
             ["1987D", "f[i][j]：前 i 种值 Bob 消灭 j 种", "不消灭 / 消灭第 i 种", "O(m²)"],
             ["1733D2", "dp[i]：前 i 个差异位置", "与 i−1 配 / 留给 y", "O(m)"],
             ["1927G", "dp[i]：覆盖前 i 格", "i 向左 / j 向右 / 两充电器接上", "O(n²)~O(n³)"],
             ["1975D", "无 DP，公式", "相遇步数 + 2(n−1)−最远深度", "O(n)"],
         ]),
         P("判断能不能这么压，只看一条：<b>「过去的历史」里，除了状态里那几个数，还有没有别的信息会影响未来？</b>"
           "没有，就能压；有，就再补一维。"),
         P("以 1987D 为例：Alice 只关心「当前最大值」和「Bob 已经吃掉了哪些种」，"
           "而前者被「处理到第 i 种」隐含，后者就是 j。历史里的具体吃法完全不影响未来——这就是能压的原因。")],
    ),

    reproduce=[
        "对 1987D，写一个 <code>O(2^n)</code> 的暴搜（n≤10），和 DP 随机对拍 200 组，确认「Alice 吃最小」这个策略没漏。",
        "对 1733D2，把 m=2 的三种情况（相邻/不相邻、n=2/n>2）各手算一遍，再和程序对。",
        "对 1927G，把样例 13 的 dp 数组手算一遍，重点看第三种转移是怎么把 <code>dp[L−1]+2</code> 接上的。",
        "对 1975D，手玩一条 3 个点的链、a 在中间、b 在端点，确认答案是 4 而不是 3。",
    ],

    think=[
        ("1987D 里，为什么 Alice 吃「当前最小」不会让她少吃？",
         "<b>结论</b>：吃最小的不会缩小她未来能吃的集合，吃大的会跳过中间值。"
         "<b>理由</b>：限制是「严格大于之前的最大值」；吃小值后，所有更大值仍然可吃；吃大值后，中间值永远吃不到。"
         "<b>常见错路</b>：以为先吃大的能「抢节奏」，其实只会把自己的路走窄。"),
        ("1733D2 里，为什么 m≥4 时可以用「双倍花费」的 DP，而 m=2 不行？",
         "<b>结论</b>：m≥4 时每个差异都能找到另一个差异配对，y 可以两两摊；m=2 时如果两个相邻，"
         "「借第三个位置做两次 y」的 2y 方案需要额外特判。"
         "<b>理由</b>：双倍 DP 把 y 当成「每个差异 y/2」，只有 m 足够大、能两两配时才成立。"
         "<b>常见错路</b>：m=2 相邻时直接输出 <code>min(x,y)</code>，漏了 2y。"),
        ("1927G 里，为什么只枚举「谁覆盖第 i 格」不够？",
         "<b>结论</b>：可能出现「j 向右、k 向左互相接上」才覆盖到 i 的情况，一个充电器单独够不到。"
         "<b>理由</b>：j 向右的区间和 k 向左的区间在中间重叠，合起来才能跨过空隙；"
         "只看单个区间会以为 i 没被覆盖。"
         "<b>常见错路</b>：只写前两种转移，样例 13 会输出 2 而不是 3。"),
        ("1975D 里，为什么答案不是简单的 <code>2(n−1)</code>？",
         "<b>结论</b>：最后一条到最深叶的路径不用回头，省掉 <code>md</code> 步；但两人相遇前还要走一段。"
         "<b>理由</b>：遍历树时每条边走两次，只有最后停留的路径走一次；相遇步数要单独加。"
         "<b>常见错路</b>：忘了加相遇步数，或把相遇点取成 a/b 端点。"),
    ],

    refs=[
        "Codeforces 题单：<a href=\"https://codeforces.com/problemset?tags=game%20theory\" target=\"_blank\" rel=\"noopener\">game theory</a>、"
        "<a href=\"https://codeforces.com/problemset?tags=dp\" target=\"_blank\" rel=\"noopener\">dp</a>。",
        "区间 DP 的入门：本课程《算竞教程》里「区间 DP」一节；博弈的必胜/必败态可搜「SG 函数」。",
    ],
)
