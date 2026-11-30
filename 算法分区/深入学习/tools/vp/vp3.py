# -*- coding: utf-8 -*-
"""VP 3 · Codeforces Round 986 (Div. 2)"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *

VP = VP(
    contest_id=2028,
    title="VP 3 · Codeforces Round 986 (Div. 2)",
    url="https://codeforces.com/contest/2028",
    start="2024-11-10 22:35 (UTC+8)",
    duration="2 小时 15 分",
    level="CF900–2300",
    intro=("第三章的收官 VP。C 是「切蛋糕」的前后缀贪心，D 是「卡牌交易」的偏序可达性，"
           "E 是树上的概率 + 关键性质——都是本课程反复练的「先转化，再套结构」。"),
    problems=[
        VP_PROB(
            letter="A", name="Alice's Adventures in ''Chess''", rating=900,
            link="https://codeforces.com/contest/2028/problem/A",
            statement=[
                P("Alice 从 <code>(0,0)</code> 出发，红心皇后在 <code>(a,b)</code>。"
                  "Alice 按一个长度 n 的字符串 s 循环移动，字符 N/E/S/W 分别表示北/东/南/西走一格。"
                  "问她是否会经过 <code>(a,b)</code>。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n,a,b</code>，第二行字符串 s。"
                  "<code>1≤n,a,b≤10</code>。"),
                P("<b>输出</b>：每组一行 <code>YES</code> 或 <code>NO</code>。"),
            ],
            sample_in="6\n2 2 2\nNE\n3 2 2\nNNE\n6 2 1\nNNEESW\n6 10 10\nNNEESW\n3 4 2\nNEE\n4 5 5\nNEWS",
            sample_out="YES\nNO\nYES\nYES\nYES\nNO",
        ),
        VP_PROB(
            letter="B", name="Alice's Adventures in Permuting", rating=1400,
            link="https://codeforces.com/contest/2028/problem/B",
            statement=[
                P("数组 <code>a</code> 长度为 n，定义为 <code>a_i = b·(i−1) + c</code>。"
                  "一次操作：把数组中最大的元素替换成数组的 MEX（最小的不在数组中的非负整数）；"
                  "如果有多个最大值，替换最左边那个。"
                  "问最少几次操作能让 a 变成 <code>0..n−1</code> 的排列；不可能输出 −1。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组一行 <code>n,b,c</code>。"
                  "<code>1≤n≤10^18</code>，<code>0≤b,c≤10^18</code>。"),
                P("<b>输出</b>：每组一行，最少操作数或 −1。"),
            ],
            sample_in="7\n10 1 0\n1 2 3\n100 2 1\n3 0 1\n3 0 0\n1000000000000000000 0 0\n1000000000000000000 1000000000000000000 1000000000000000000",
            sample_out="0\n1\n50\n2\n-1\n-1\n1000000000000000000",
        ),
        VP_PROB(
            letter="C", name="Alice's Adventures in Cutting Cake", rating=1600,
            link="https://codeforces.com/contest/2028/problem/C",
            statement=[
                P("有一个长度为 n 的蛋糕，第 i 段美味度 <code>a_i</code>。有 m 只生物，"
                  "Alice 要把蛋糕切成 <b>m+1</b> 段连续的段，分给 m 只生物和她自己（她可以拿空段）。"
                  "每只生物拿到的段美味度之和必须 ≥<code>v</code>。"
                  "在满足条件的前提下，最大化 Alice 自己那段的美味度之和。无解输出 −1。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n,m,v</code>，"
                  "第二行 n 个 <code>a_i</code>。<code>1≤m≤n≤2×10^5</code>，<code>1≤v≤10^9</code>，"
                  "<code>1≤a_i≤10^9</code>。所有 n 之和 ≤2×10^5。"),
                P("<b>输出</b>：每组一行，Alice 的最大美味度，或 −1。"),
            ],
            sample_in=("7\n6 2 1\n1 1 10 1 1 10\n6 2 2\n1 1 10 1 1 10\n6 2 3\n1 1 10 1 1 10\n"
                       "6 2 10\n1 1 10 1 1 10\n6 2 11\n1 1 10 1 1 10\n6 2 12\n1 1 10 1 1 10\n"
                       "6 2 12\n1 1 1 1 10 10"),
            sample_out="22\n12\n2\n2\n2\n0\n-1",
        ),
        VP_PROB(
            letter="D", name="Alice's Adventures in Cards", rating=2000,
            link="https://codeforces.com/contest/2028/problem/D",
            statement=[
                P("有 n 种卡牌。Alice 现在有 1 号卡，目标是拿到 n 号卡。另外三位玩家（Queen、King、Jack）"
                  "各有一套完整的 1..n 卡牌，每人给出一个偏好排列 q/k/j。"),
                P("一位玩家认为卡 a 比卡 b 更有价值，当且仅当在他的排列里 <code>p_a &gt; p_b</code>。"
                  "玩家愿意用自己手里的卡 b 换 Alice 的卡 a，当且仅当他觉得 a 比 b 更有价值。"
                  "Alice 自己觉得卡 a 比 b 更有价值当且仅当 <code>a &gt; b</code>，"
                  "她也只会做「用小的换大的」这种交易。"),
                P("判断 Alice 能否从 1 换到 n；如果能，输出任意一组交易。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，接下来三行分别是 "
                  "Queen、King、Jack 的排列。<code>2≤n≤2×10^5</code>，所有 n 之和 ≤2×10^5。"),
                P("<b>输出</b>：先输出 <code>YES</code> 或 <code>NO</code>。若 YES，第二行输出交易次数 k，"
                  "接下来 k 行每行 <code>c x</code>，表示和玩家 c（q/k/j）交易，得到卡 x；最后一行必须 x=n。"),
            ],
            sample_in="2\n3\n1 3 2\n2 1 3\n1 2 3\n4\n2 3 1 4\n1 2 3 4\n1 4 2 3",
            sample_out="YES\n2\nk 2\nq 3\nNO",
        ),
        VP_PROB(
            letter="E", name="Alice's Adventures in the Rabbit Hole", rating=2300,
            link="https://codeforces.com/contest/2028/problem/E",
            statement=[
                P("兔洞是一棵 n 个点的树，出口在 1 号点。Alice 从某个点 v 出发。每分钟抛一次公平硬币："
                  "正面，Alice 选择走到相邻的一个点；反面，红心皇后选择把 Alice 拉到相邻的一个点。"
                  "如果 Alice 走到任何<b>非根叶子</b>，她立刻失败；走到 1 号点则成功逃出。"
                  "双方都最优，求从每个点出发的逃生概率，模 998244353。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，"
                  "接下来 n−1 行每行一条边。<code>2≤n≤2×10^5</code>，所有 n 之和 ≤2×10^5。"),
                P("<b>输出</b>：每组一行 n 个整数，表示从 1..n 出发的逃生概率。"),
            ],
            sample_in=("2\n5\n1 2\n1 3\n2 4\n3 5\n9\n1 2\n2 3\n4 5\n5 6\n7 8\n8 9\n2 4\n5 7"),
            sample_out=("1 499122177 499122177 0 0\n"
                        "1 499122177 0 332748118 166374059 0 443664157 720954255 0"),
        ),
    ],
    solutions=[
        VP_SOL(
            letter="C", name="Alice's Adventures in Cutting Cake", rating=1600,
            idea=[
                P("把 m 只生物的段想成「从左边拿若干段」和「从右边拿若干段」，Alice 的段就是中间剩下的那一段。"
                  "如果左边拿 x 段、右边拿 m−x 段，那么 Alice 的段就是 <code>[L[x]+1, R[m−x]−1]</code>，"
                  "其中 <code>L[x]</code> 是左边 x 段最早能结束的位置，<code>R[y]</code> 是右边 y 段最晚能开始的位置。"),
                P("为什么「最早结束」和「最晚开始」就够了？因为所有 <code>a_i</code> 都是正的。"
                  "左边 x 段占的位置越少，Alice 的段就能越早开始；右边 y 段占的位置越少，Alice 的段就能越晚结束。"
                  "中间的段越大，答案越大。"),
                P("<code>L</code> 的贪心：从当前位置开始，每次取最短的一段使和 ≥v，记下结束位置。"
                  "因为元素为正，取最短不会让后面的段更难凑——它给后面留的余地最大。"
                  "<code>R</code> 对称，从右往左取最短段。"),
                P("最后枚举 x=0..m，检查 <code>L[x] &lt; R[m−x]</code>，用前缀和算出 Alice 的段和，取最大。"
                  "整个 L/R 的计算是 O(n+m)，枚举 O(m)。"),
            ],
            diagram=DIAG("array",
                         cap="样例 1：v=1 时，左边取 2 段到位置 2，右边取 0 段，Alice 拿 [3..6]，和 22",
                         cells=["1", "1", "10", "1", "1", "10"], idx=True,
                         hl=[2, 3, 4, 5], marks={0: "段1", 1: "段2", 2: "Alice"},
                         note="L[2]=2，R[0]=7，Alice 的段是 [3..6]，和 10+1+1+10=22。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n, m;
        long long v;
        cin >> n >> m >> v;

        vector<long long> a(n + 1), pre(n + 1, 0);
        for (int i = 1; i <= n; ++i) {
            cin >> a[i];
            pre[i] = pre[i-1] + a[i];
        }

        // L[x]：从左边取 x 段，最早结束于哪个位置
        vector<int> L(m + 1, n + 1);
        L[0] = 0;
        int pos = 1;
        for (int x = 1; x <= m; ++x) {
            long long s = 0;
            int r = pos;
            while (r <= n && s < v) s += a[r++];
            if (s < v) break;
            L[x] = r - 1;
            pos = r;
        }

        // R[y]：从右边取 y 段，最晚开始于哪个位置
        vector<int> R(m + 1, 0);
        R[0] = n + 1;
        pos = n;
        for (int y = 1; y <= m; ++y) {
            long long s = 0;
            int l = pos;
            while (l >= 1 && s < v) s += a[l--];
            if (s < v) break;
            R[y] = l + 1;
            pos = l;
        }

        long long ans = -1;
        for (int x = 0; x <= m; ++x) {
            int y = m - x;
            if (L[x] <= n && R[y] >= 1 && L[x] < R[y]) {
                ans = max(ans, pre[R[y] - 1] - pre[L[x]]);
            }
        }
        cout << ans << "\n";
    }
    return 0;
}''',
            explain=[
                ("L[x]：每次取最短的 ≥v 段", "正数数组里，最短段给后面留的余地最大，所以最早结束位置最优。"),
                ("R[y]：从右往左取最短段", "对称，得到最晚开始位置。"),
                ("L[x] < R[y]", "Alice 的段非空；如果相等，Alice 只能拿空段。"),
                ("pre[R[y]-1] - pre[L[x]]", "Alice 段 [L[x]+1, R[y]-1] 的和。"),
            ],
            pitfalls=[
                "L[x] 和 R[y] 的可行性分开算，但最后要检查 L[x]<R[y]；只检查各自存在会算出重叠区间。",
                "Alice 的段可以为空，答案是 0 不是 −1；只有当 m 段都凑不出来才输出 −1。",
                "前缀和用 long long：n×a_i 可达 2×10^14。",
                "贪心取「和最小的段」而不是「最短的段」：这里只关心占的位置，最短才对。",
            ],
        ),
        VP_SOL(
            letter="D", name="Alice's Adventures in Cards", rating=2000,
            idea=[
                P("把「有卡 x」看成状态。Alice 只想用小的换大的，所以所有边都从 x 指向 y>x。"
                  "对于玩家 p，x 能换到 y 当且仅当 <code>y &gt; x</code> 且 <code>p_x &gt; p_y</code>。"
                  "我们只需要判断 n 能否从 1 到达，并输出一条路径。"),
                P("从大到小处理卡牌。维护三个数据结构，分别对应三位玩家：把「已经确认能到达 n 的卡 y」"
                  "按玩家的偏好值 <code>p_y</code> 插进去，查询时问「偏好值小于 p_x 的卡里，编号最大的 y 是谁」。"
                  "如果这样的 y 存在，那么 x 就能通过这个玩家到 y，因为 y>x 且 p_x>p_y。"),
                P("用树状数组维护前缀最大值即可：下标是偏好值 p_y，值是卡牌编号 y。"
                  "处理 x 时先查三个玩家的前缀 <code>[1, p_x−1]</code>，找到一个可行的 y 就记录 "
                  "<code>nxt[x]=y</code>、<code>who[x]=玩家</code>；然后把 x 插入三个玩家的树状数组（因为 x 也能到 n 了）。"),
                P("为什么从大到小？因为所有边都指向更大的卡，处理 x 时比 x 大的卡已经全部处理完；"
                  "此时树状数组里只有「能到 n 且编号 >x」的卡，查询结果天然满足 y>x。"),
            ],
            diagram=DIAG("flow",
                         cap="从 n 往下处理：每张能到 n 的卡插入三棵前缀最大值树，x 查 p_x−1 的前缀",
                         items=[
                             "把 n 插入 q/k/j 三棵树（下标 p_n，值 n）",
                             {"c": "for x = n-1 down to 1", "t": "倒序处理卡牌"},
                             {"q": "某个玩家存在 p_y < p_x 且 y 可达？",
                              "yes": "nxt[x]=y, who[x]=玩家；把 x 插入三棵树",
                              "no": "x 不可达，跳过"},
                             "最后从 1 沿 nxt 走到 n，输出 who 与 nxt",
                         ]),
            code=r'''#include <bits/stdc++.h>
using namespace std;

struct FenwickMax {
    int n;
    vector<int> t;
    FenwickMax(int n = 0) : n(n), t(n + 1, 0) {}
    void update(int i, int val) {
        for (; i <= n; i += i & -i) t[i] = max(t[i], val);
    }
    int query(int i) {
        int r = 0;
        for (; i > 0; i -= i & -i) r = max(r, t[i]);
        return r;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        cin >> n;
        vector<vector<int>> p(3, vector<int>(n + 1));
        for (int c = 0; c < 3; ++c)
            for (int i = 1; i <= n; ++i) cin >> p[c][i];

        vector<FenwickMax> bit(3, FenwickMax(n));
        for (int c = 0; c < 3; ++c) bit[c].update(p[c][n], n);

        vector<int> nxt(n + 1, 0), who(n + 1, -1);
        for (int x = n - 1; x >= 1; --x) {
            for (int c = 0; c < 3; ++c) {
                int y = bit[c].query(p[c][x] - 1);
                if (y > x) {                 // 树里都是比 x 大的卡，y>0 即可
                    nxt[x] = y;
                    who[x] = c;
                    break;
                }
            }
            if (nxt[x]) {
                for (int c = 0; c < 3; ++c) bit[c].update(p[c][x], x);
            }
        }

        if (!nxt[1]) {
            cout << "NO\n";
            continue;
        }

        vector<pair<char,int>> path;
        int x = 1;
        while (x != n) {
            path.push_back({(char)("qkj"[who[x]]), nxt[x]});
            x = nxt[x];
        }
        cout << "YES\n" << path.size() << "\n";
        for (auto [c, y] : path) cout << c << " " << y << "\n";
    }
    return 0;
}''',
            explain=[
                ("bit[c].query(p[c][x] - 1)", "找偏好值比 x 小（玩家更愿意要 x）的、能到 n 的卡。"),
                ("y > x", "Alice 只换更大的卡；树里插入的都是 >x 的卡，条件自然满足。"),
                ("nxt[x]=y; who[x]=c", "记录这条交易，供最后回溯路径。"),
                ("bit[c].update(p[c][x], x)", "x 也能到 n 了，插入三棵树。"),
                ("while (x != n)", "沿 nxt 走，输出每次交易拿到的卡。"),
            ],
            pitfalls=[
                "对 x 查询时把 x 自己也插进去：先查询、后插入。",
                "树状数组存最小值而不是最大编号：要输出路径，存编号最大的 y 方便回溯。",
                "偏好值理解反：玩家觉得 a 比 b 值钱当且仅当 p_a>p_b，所以查 <p_x。",
                "n=2 时 nxt[1] 可能直接是 2。",
            ],
        ),
        VP_SOL(
            letter="E", name="Alice's Adventures in the Rabbit Hole", rating=2300,
            idea=[
                P("先看双方的策略。Alice 一旦往上走到父亲，就离根更近；如果往下走，之后还得回到这个点再往上，"
                  "只会多冒一次风险。所以 Alice 的正着是<b>永远往上走</b>。"),
                P("皇后则相反：她要把 Alice 往离叶子最近的方向拖。设 <code>mnd[u]</code> 是 u 的子树里"
                  "「到最近的非根叶子」的距离（叶子 mnd=0，内部点 mnd=1+min mnd[儿子]）。"
                  "皇后每回合都会把 Alice 拖到 mnd 最小的那个儿子方向。"),
                P("定义 <code>P(x)</code>：当最近的叶子在下方 x 层时，Alice 在「不碰到叶子」的前提下成功向上走一步的概率。"
                  "<code>P(0)=0</code>（已经在叶子上，立刻输）；<code>P(1)=1/2</code>（一次正面就能上去，"
                  "反面被拖到叶子）。更一般地，正面上去概率 1/2；反面被拖到下一层，之后还要再成功一次，"
                  "所以 <code>P(x)=1/2 + 1/2·(P(x−1)/2)·? </code> 化简得到 <code>P(x)=x/(x+1)</code>。"),
                P("于是从 u 出发逃出去的概率 <code>dp[u]=dp[parent]·P(mnd[u])</code>，"
                  "根 <code>dp[1]=1</code>。一次 DFS 求 mnd，再一次 DFS 从根往下乘即可。"),
            ],
            diagram=DIAG("btree",
                         cap="mnd 的定义：叶子为 0，内部点取儿子最小值 +1；皇后总是把 Alice 拖向 mnd 最小的儿子",
                         root={"t": "1", "kids": [
                             {"t": "2", "kids": [
                                 {"t": "3", "cells": ["mnd=0"]},
                                 {"t": "4", "kids": [
                                     {"t": "5", "kids": [
                                         {"t": "6", "cells": ["mnd=0"]},
                                         {"t": "7", "kids": [
                                             {"t": "8", "kids": [
                                                 {"t": "9", "cells": ["mnd=0"]}]}]}]}]}]},
                             {"t": "..."}]},
                         note="节点 2 的 mnd=1（儿子 3 是叶子）；节点 4 的 mnd=2；节点 5 的 mnd=1。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 998244353LL;

long long modpow(long long a, long long e) {
    long long r = 1;
    while (e) {
        if (e & 1) r = r * a % MOD;
        a = a * a % MOD;
        e >>= 1;
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        cin >> n;
        vector<vector<int>> g(n + 1);
        for (int i = 0; i < n - 1; ++i) {
            int u, v;
            cin >> u >> v;
            g[u].push_back(v);
            g[v].push_back(u);
        }

        vector<int> par(n + 1, 0), order;
        order.reserve(n);
        order.push_back(1);
        for (int i = 0; i < (int)order.size(); ++i) {
            int u = order[i];
            for (int v : g[u]) if (v != par[u]) {
                par[v] = u;
                order.push_back(v);
            }
        }

        vector<int> mnd(n + 1, n + 1);
        for (int i = n - 1; i >= 0; --i) {
            int u = order[i];
            if (u != 1 && (int)g[u].size() == 1) {
                mnd[u] = 0;              // 非根叶子
            } else {
                for (int v : g[u]) if (v != par[u]) {
                    mnd[u] = min(mnd[u], mnd[v] + 1);
                }
            }
        }

        vector<long long> dp(n + 1, 0);
        dp[1] = 1;
        for (int u : order) {
            for (int v : g[u]) if (v != par[u]) {
                // P(mnd) = mnd / (mnd + 1)
                long long p = mnd[v] * modpow(mnd[v] + 1, MOD - 2) % MOD;
                dp[v] = dp[u] * p % MOD;
            }
        }

        for (int i = 1; i <= n; ++i) cout << dp[i] << " \n"[i == n];
    }
    return 0;
}''',
            explain=[
                ("mnd[u] = 0（非根叶子）", "叶子是失败态，概率 0，所以 mnd=0 会让 P=0。"),
                ("mnd[u] = min(mnd[v]+1)", "皇后会把 Alice 拖向离叶子最近的儿子。"),
                ("P(x)=x/(x+1)", "由 P(0)=0、P(x)=1/(2−P(x−1)) 推出；也可直接记结论。"),
                ("dp[v] = dp[u] * p", "从 u 成功上到 v 后，还要从 v 继续逃；概率相乘。"),
                ("modpow(mnd[v]+1, MOD-2)", "模意义下的除法；mnd≤n<MOD。"),
            ],
            pitfalls=[
                "把 P(x) 写成 1/2 的 x 次方：皇后每回合都会把 Alice 拖近叶子，概率不是简单折半。",
                "mnd 从根往下算：它是子树信息，必须自底向上。",
                "根节点的 mnd 参与计算：dp[1]=1，不要乘 P。",
                "递归 DFS 爆栈：n=2×10^5，用 BFS 序 + 倒序。",
            ],
        ),
    ],
    note="A/B 低于普及难度（900/1400），不提供题解；C/D/E 三题题解在页面下半部分。",
)
