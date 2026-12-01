# -*- coding: utf-8 -*-
"""VP 1 · Codeforces Round 987 (Div. 2)"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *

VP = VP(
    contest_id=2031,
    title="VP 1 · Codeforces Round 987 (Div. 2)",
    url="https://codeforces.com/contest/2031",
    start="2024-11-12 22:35 (UTC+8)",
    duration="2 小时 15 分",
    level="CF800–2100",
    intro=("第一章的五节已经学完，该打一场限时 VP 了。这场 Div.2 的 A/B 是热身，"
           "C/D/E 才是本阶段的训练目标：C 考构造，D 考「逆序边 = 连通块」，E 考树上的贪心合并。"),
    problems=[
        VP_PROB(
            letter="A", name="Penchick and Modern Monument", rating=800,
            link="https://codeforces.com/contest/2031/problem/A",
            statement=[
                P("有 <code>n</code> 根柱子排成一排，第 i 根高度为 <code>h_i</code>。"
                  "给定的高度是<b>非递增</b>的（<code>h_i ≥ h_{i+1}</code>）。"
                  "一次操作可以把任意一根柱子的高度改成任意正整数。"
                  "求最少操作几次，能让高度变成非递减（<code>h_i ≤ h_{i+1}</code>）。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行 n 个整数 <code>h_i</code>，"
                  "保证 <code>h_1 ≥ h_2 ≥ ... ≥ h_n</code>，<code>1≤h_i≤n≤50</code>。"),
                P("<b>输出</b>：每组一行，最少操作次数。"),
            ],
            sample_in="3\n5\n5 4 3 2 1\n3\n2 2 1\n1\n1",
            sample_out="4\n1\n0",
        ),
        VP_PROB(
            letter="B", name="Penchick and Satay Sticks", rating=900,
            link="https://codeforces.com/contest/2031/problem/B",
            statement=[
                P("给一个长度为 <code>n</code> 的排列 <code>p</code>。一次操作可以选相邻的两个位置 i、i+1，"
                  "如果 <code>|p_i − p_{i+1}| = 1</code>，就交换它们。操作可以做任意次。"
                  "问能否把排列排成 <code>1,2,...,n</code>。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行 n 个整数，是 1..n 的排列。"
                  "<code>1≤n≤2×10^5</code>，所有 n 之和 ≤2×10^5。"),
                P("<b>输出</b>：每组一行 <code>YES</code> 或 <code>NO</code>。"),
            ],
            sample_in="2\n4\n2 1 3 4\n4\n4 2 3 1",
            sample_out="YES\nNO",
        ),
        VP_PROB(
            letter="C", name="Penchick and BBQ Buns", rating=1300,
            link="https://codeforces.com/contest/2031/problem/C",
            statement=[
                P("有 <code>n</code> 个包子排成一排，要给每个包子选一种馅料（馅料编号 1..10⁶）。要求："),
                L([
                    "每种馅料要么不用，要么至少用两次；",
                    "同一种馅料的任意两个包子，位置距离 <code>|i−j|</code> 必须是完全平方数（1,4,9,16,...）。",
                ]),
                P("给出任意一种合法方案，或判断无解。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据，每组一个 <code>n</code>。"
                  "<code>1≤n≤2×10^5</code>，所有 n 之和 ≤2×10^5。"),
                P("<b>输出</b>：每组一行 n 个整数表示馅料；无解输出 <code>-1</code>。"),
            ],
            sample_in="2\n3\n12",
            sample_out="-1\n1 2 3 6 10 2 7 6 10 1 7 3",
            note="第二组样例是出题人给的一种方案，不是唯一解。",
        ),
        VP_PROB(
            letter="D", name="Penchick and Desert Rabbit", rating=1700,
            link="https://codeforces.com/contest/2031/problem/D",
            statement=[
                P("有 <code>n</code> 棵树排成一排，第 i 棵高度 <code>a_i</code>。兔子从第 i 棵出发，"
                  "可以跳到第 j 棵当且仅当满足下面之一："),
                L([
                    "<code>j &lt; i</code> 且 <code>a_j &gt; a_i</code>（往左跳到更高的树）；",
                    "<code>j &gt; i</code> 且 <code>a_j &lt; a_i</code>（往右跳到更矮的树）。",
                ]),
                P("对每个起点 i，求能到达的所有树中的最大高度。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行 n 个整数 <code>a_i</code>。"
                  "<code>1≤n≤5×10^5</code>，<code>1≤a_i≤n</code>，所有 n 之和 ≤5×10^5。"),
                P("<b>输出</b>：每组一行 n 个整数，第 i 个是起点 i 的答案。"),
            ],
            sample_in=("5\n4\n2 3 1 4\n5\n5 4 3 2 1\n4\n2 1 1 3\n4\n1 1 3 1\n"
                       "8\n2 4 1 6 3 8 5 7"),
            sample_out="3 3 3 4\n5 5 5 5 5\n2 2 2 3\n1 1 3 3\n8 8 8 8 8 8 8 8",
        ),
        VP_PROB(
            letter="E", name="Penchick and Chloe's Trees", rating=2100,
            link="https://codeforces.com/contest/2031/problem/E",
            statement=[
                P("给一棵以 1 为根的有根树，共 <code>n</code> 个点。Chloe 可以选一个非负整数 <code>d</code>，"
                  "造一棵深度为 d 的完美二叉树（每个内部点恰好两个儿子，所有叶子到根距离相同）。"),
                P("Chloe 可以对她的树做任意次下面的操作：选一条边 <code>(u,v)</code>（u 是 v 的父亲），"
                  "删掉 v 以及和 v 相连的所有边，再把 v 原来的所有儿子直接连到 u 上。"
                  "问最小的 d，使这棵完美二叉树能通过若干次操作变成给定的树（根不能换）。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行 <code>n−1</code> 个整数 "
                  "<code>p_2,...,p_n</code>，表示每个点的父亲，保证 <code>p_i &lt; i</code>。"
                  "<code>2≤n≤10^6</code>，所有 n 之和 ≤10^6。"),
                P("<b>输出</b>：每组一行，最小深度 d。"),
            ],
            sample_in="5\n6\n1 2 2 1 1\n15\n1 1 2 2 3 3 4 4 5 5 6 6 7 7\n5\n1 2 2 2\n7\n1 1 2 1 1 2\n10\n1 1 1 2 2 2 4 3 3",
            sample_out="2\n3\n3\n3\n3",
        ),
    ],
    solutions=[
        VP_SOL(
            letter="C", name="Penchick and BBQ Buns", rating=1300,
            idea=[
                P("先看无解条件。每种馅料至少用两次，所以馅料出现次数之和（也就是 n）必须是偶数。"
                  "n 为奇数时直接输出 <code>-1</code>。"),
                P("n 为偶数时，最简单的构造：第 1、2 个包子用馅料 1，第 3、4 个用馅料 2，依此类推。"
                  "每对相同馅料的位置差都是 1，而 1=1² 是完全平方数；每种馅料恰好用两次，不会出现「只用一次」。"),
                P("所以偶数答案就是 <code>1 1 2 2 ... n/2 n/2</code>。样例给的 12 个包子用了更复杂的方案，"
                  "但那只是出题人的一种构造，任何合法方案都可以。"),
            ],
            diagram=DIAG("array",
                         cap="n=6 的构造：每对相邻包子同馅料，距离 1=1²",
                         cells=["1", "1", "2", "2", "3", "3"], idx=True,
                         hl=[0, 1], marks={0: "对1", 2: "对2", 4: "对3"}),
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
        if (n % 2 == 1) {
            cout << -1 << "\n";
            continue;
        }
        for (int i = 1; i <= n / 2; ++i)
            cout << i << " " << i << " ";
        cout << "\n";
    }
    return 0;
}''',
            explain=[
                ("n % 2 == 1", "每种馅料至少出现两次，总次数必为偶数；奇数一定无解。"),
                ("for (int i = 1; i <= n / 2; ++i)", "每对相邻位置放同一种馅料。"),
                ("cout << i << \" \" << i", "两个相同馅料距离为 1，1=1²。"),
            ],
            pitfalls=[
                "n=1 或 n=3 忘记输出 −1。",
                "以为必须像样例那样用 9、16 这样的大平方距离；1 也是完全平方数。",
                "每种馅料用超过两次但距离不全是平方数。",
            ],
        ),
        VP_SOL(
            letter="D", name="Penchick and Desert Rabbit", rating=1700,
            idea=[
                P("先注意一个关键性质：如果从 i 能跳到 j，那么从 j 也能跳回 i。"
                  "因为两种跳法互为反向：左边更高 / 右边更矮，换一个方向看就是同一个条件。"
                  "所以「能到达」是一个<b>无向</b>关系，问题变成求每个点所在的连通块，再取块内最大高度。"),
                P("对 <code>i&lt;j</code>，i 能跳到 j 当且仅当 <code>a_i &gt; a_j</code>。"
                  "也就是说，每一对「左边比右边高」的位置之间都有一条边。"
                  "这种图的连通块一定是连续的一段：如果 i 和 k 相连（<code>a_i&gt;a_k</code>），"
                  "中间任意 j，要么 <code>a_i&gt;a_j</code>（i-j 相连），要么 <code>a_j&gt;a_k</code>（j-k 相连），"
                  "总之 j 也在同一个块里。"),
                P("于是只需要找「切点」：在 k 和 k+1 之间切开，当且仅当没有任何边跨过这条缝。"
                  "跨缝的边存在 ⇔ 存在 <code>i≤k&lt;j</code> 且 <code>a_i&gt;a_j</code> ⇔ "
                  "<code>max(a[1..k]) &gt; min(a[k+1..n])</code>。所以前缀最大值 ≤ 后缀最小值的地方就是切点。"),
                P("按切点把数组分成若干段，每段的答案就是这个段的最大值。复杂度 O(n)。"),
            ],
            diagram=DIAG("matrix",
                         cap="样例 1：前缀最大 3 ≤ 后缀最小 4，所以在第 3、4 个数之间切开；[1..3] 的答案是 3",
                         head_row=["1", "2", "3", "4"],
                         head_col=["a", "前缀max", "后缀min"],
                         rows=[["2", "3", "1", "4"], ["2", "3", "3", "4"], ["1", "1", "1", "4"]],
                         hl=[(0, 0), (0, 1), (0, 2), (1, 2), (2, 3)],
                         note="第 3 列：前缀最大 3，后缀最小（从第 4 位起）4，3≤4，所以缝在第 3/4 位之间。"),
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
        vector<int> a(n + 1), pre(n + 1), suf(n + 2);
        for (int i = 1; i <= n; ++i) cin >> a[i];

        pre[0] = 0;
        for (int i = 1; i <= n; ++i) pre[i] = max(pre[i-1], a[i]);
        suf[n + 1] = INT_MAX;
        for (int i = n; i >= 1; --i) suf[i] = min(suf[i+1], a[i]);

        vector<int> ans(n + 1);
        int L = 1;
        for (int k = 1; k <= n; ++k) {
            bool cut = (k == n) || (pre[k] <= suf[k+1]);
            if (!cut) continue;
            int mx = 0;
            for (int i = L; i <= k; ++i) mx = max(mx, a[i]);
            for (int i = L; i <= k; ++i) ans[i] = mx;
            L = k + 1;
        }
        for (int i = 1; i <= n; ++i) cout << ans[i] << " \n"[i == n];
    }
    return 0;
}''',
            explain=[
                ("pre[i] = max(pre[i-1], a[i])", "前缀最大，用来判断缝的左侧。"),
                ("suf[i] = min(suf[i+1], a[i])", "后缀最小，用来判断缝的右侧。"),
                ("pre[k] <= suf[k+1]", "没有任何 a_i>a_j 跨过 k/k+1，连通块可以在这里切开。"),
                ("for (int i = L; i <= k; ++i)", "同一块内答案相同，都是块内最大高度。"),
            ],
            pitfalls=[
                "把「能到达」当成有向关系：它其实是对称的，无向连通块才对。",
                "切点条件写成前缀最大 < 后缀最小；要包含等号（相等时也没有跨缝的严格大于边）。",
                "每个块都用 O(n) 扫最大值，总复杂度仍 O(n)，但别写成对每个 i 重新扫。",
            ],
        ),
        VP_SOL(
            letter="E", name="Penchick and Chloe's Trees", rating=2100,
            idea=[
                P("把操作反过来看：从给定的树 T 出发，我们可以把若干条边「细分」成一个完美二叉树。"
                  "更直接的做法是自底向上算 <code>dep[u]</code>：让子树 u 能被一个深度为 dep[u] 的完美二叉树覆盖，最少要多少层。"),
                P("叶子不需要任何层，<code>dep=0</code>。如果 u 只有一个儿子，完美树里 u 下面只保留一条路径，"
                  "<code>dep[u]=dep[son]+1</code>。"),
                P("如果 u 有多个儿子，它们的子树要在 u 下面拼成一棵二叉树。每个儿子 i 需要一个高度 "
                  "<code>dep[i]</code> 的子树；把两个儿子 a、b 并到同一个父亲下，这个父亲的高度就是 "
                  "<code>max(dep[a],dep[b])+1</code>。为了让最终高度最小，每次合并<b>当前高度最小的两个</b>。"),
                P("这就是一个 Huffman 式的贪心：用最小堆维护儿子们的高度，反复弹两个最小的、压回 "
                  "<code>max+1</code>，最后堆里剩下的就是 <code>dep[u]</code>。由于父亲编号一定小于儿子编号，"
                  "从 n 倒着扫一遍就能算出所有 dep，不需要 DFS。"),
            ],
            diagram=DIAG("btree",
                         cap="样例 1：根 1 有三个儿子，儿子 2 有两片叶子；把 5、6 与「2 的子树」合并，得到深度 2",
                         root={"t": "1", "kids": [
                             {"t": "2", "kids": [{"t": "3"}, {"t": "4"}]},
                             {"t": "5"}, {"t": "6"}]},
                         note="叶子 dep=0；节点 2 合并两个 0 → 1；根合并 1、0、0 → 1、1 → 2。"),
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
        vector<vector<int>> ch(n + 1);
        for (int i = 2; i <= n; ++i) {
            int p;
            cin >> p;
            ch[p].push_back(i);
        }

        vector<int> dep(n + 1, 0);
        for (int u = n; u >= 1; --u) {
            if (ch[u].empty()) {
                dep[u] = 0;
            } else if (ch[u].size() == 1) {
                dep[u] = dep[ch[u][0]] + 1;
            } else {
                priority_queue<int, vector<int>, greater<int>> pq;
                for (int v : ch[u]) pq.push(dep[v]);
                while (pq.size() > 1) {
                    int a = pq.top(); pq.pop();
                    int b = pq.top(); pq.pop();
                    pq.push(max(a, b) + 1);
                }
                dep[u] = pq.top();
            }
        }
        cout << dep[1] << "\n";
    }
    return 0;
}''',
            explain=[
                ("for (int u = n; u >= 1; --u)", "父亲编号一定小于儿子，倒序扫描保证儿子先算完。"),
                ("ch[u].size() == 1", "只有一个儿子时，另一棵子树整个删掉，代价是深度 +1。"),
                ("pq.push(max(a,b)+1)", "两个儿子并到一个父亲下，父亲需要的高度是两者较大值 +1。"),
                ("while (pq.size() > 1)", "每次合并最小的两个，Huffman 式贪心让最终高度最小。"),
            ],
            pitfalls=[
                "对多儿子节点只取 max(dep)+1：漏掉了「合并次数」带来的层数。",
                "用 DFS 递归：n 到 10⁶ 会爆栈；利用 p_i<i 倒序扫描。",
                "把叶子 dep 设成 1：深度 0 的完美树就是一个点。",
                "忘记多测清空 vector：每组重新构造即可。",
            ],
        ),
    ],
    note="A/B 低于普及难度（800/900），不提供题解；C/D/E 三题题解在页面下半部分。",
)
