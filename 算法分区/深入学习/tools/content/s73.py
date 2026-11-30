# -*- coding: utf-8 -*-
"""第 8 节 · 树形 DP 与换根：子树信息怎么汇总"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

PROBLEMS = []

# ---------------------------------------------------------------- 例题 1 · 1946C
PROBLEMS.append(PROB(
    name="Tree Cutting",
    pid="1946C",
    rating=1600,
    link="https://codeforces.com/problemset/problem/1946/C",
    statement=[
        P("给一棵 <code>n</code> 个点的树。你要删掉<b>恰好</b> <code>k</code> 条边，"
          "树会碎成 <code>k+1</code> 个连通块。要求每个连通块的点数都 <code>≥ x</code>。"
          "求能取到的最大 <code>x</code>。"),
        P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）组数据。每组第一行 "
          "<code>n,k</code>（<code>1≤k&lt;n≤10⁵</code>），接下来 <code>n−1</code> 行每行两个数，表示一条边。"
          "保证所有组的 <code>n</code> 之和 <code>≤10⁵</code>。"),
        P("<b>输出</b>：每组一行，能取到的最大 <code>x</code>。"),
    ],
    sample_in=("6\n5 1\n1 2\n1 3\n3 4\n3 5\n2 1\n1 2\n6 1\n1 2\n2 3\n3 4\n4 5\n5 6\n"
               "3 1\n1 2\n1 3\n8 2\n1 2\n1 3\n2 4\n2 5\n3 6\n3 7\n3 8\n6 2\n1 2\n2 3\n1 4\n4 5\n5 6"),
    sample_out="2\n1\n3\n1\n1\n2",
    hint=[
        "答案有单调性：如果 <code>x</code> 做得到，那 <code>x−1</code> 一定也做得到（同一套切法，条件更松）。所以先二分。",
        "给定 <code>x</code> 之后从叶子往上攒：一棵子树攒够 <code>x</code> 个点，就立刻把它和父亲之间那条边切掉。",
    ],
    idea=[
        P("先确认单调性。<code>x</code> 是「每块至少多大」，<code>x</code> 越小要求越松。"
          "所以如果删 <code>k</code> 条边能保证每块 <code>≥ x</code>，那把 <code>x</code> 降到 "
          "<code>x−1</code>，完全一样的切法仍然合法。可行集合是一段前缀，二分就是了。"
          "问题变成：<b>给定 <code>x</code>，判断能不能做到</b>。"),
        P("<b>check(x) 的做法</b>：以 1 为根，从叶子往上攒。每个点先把自己算 1 个点；"
          "儿子那一块如果没被切走，就并进来。一旦当前攒到的点数 <code>≥ x</code>，"
          "就立刻把它和父亲之间那条边切掉，计数器 +1，然后这个子块从父亲那里「消失」。"
          "扫完以后，根上还剩的那一坨如果 <code>≥ x</code> 也算一块（根没有父边可切）。"),
        P("<b>为什么「能切就切」是对的？</b>假设现在有一棵子树已经攒够 <code>x</code> 个点。"
          "如果不在此刻切，它只能继续往父亲身上并，越并越大；而题目只要求每块 <code>≥ x</code>，"
          "并得再大也没用，反而把「本该切的那一刀」推迟到了一个更差的位置——因为到了父亲那里，"
          "你切下来的块会包含更多本来可以不包含的点，把上面的余量吃掉了。"
          "所以早切不会让任何一块变小（被切下来的块已经 <code>≥ x</code>，剩下的部分只会更大），"
          "也不会减少能切的总数，贪心是安全的。"),
        P("<b>最后数块数</b>：<code>cnt</code> 是切下来的块数，每一块恰好对应一条被删的边。"
          "删 <code>k</code> 条边得到 <code>k+1</code> 块，所以判 <code>cnt ≥ k+1</code>。"
          "为什么不是 <code>cnt == k+1</code>？因为如果多切得出，我们完全可以只删其中 "
          "<code>k</code> 条：少切一刀只是把两块合成一块，合起来的块比原来更大，"
          "仍然 <code>≥ x</code>。可行性只要求「存在恰好 k 刀的切法」，多了反而是余量。"),
        P("复杂度：一次 check 就是把 <code>order</code> 倒着扫一遍，<code>O(n)</code>；"
          "二分 <code>O(log n)</code>；总共 <code>O(n log n)</code>。<code>Σn ≤ 10⁵</code>，很宽松。"),
    ],
    diagram=DIAG(
        "btree",
        cap="样例第 1 组（n=5, k=1）：按 x=2 从叶子往上攒，子树 {3,4,5} 先攒到 3 个点，于是切掉 1—3",
        root={"t": "1 sz=5", "kids": [
            {"t": "2 sz=1"},
            {"t": "3 sz=3", "e": "切",
             "kids": [{"t": "4 sz=1"}, {"t": "5 sz=1"}]},
        ]},
        note="切开后两块：{3,4,5} 大小 3、{1,2} 大小 2，都 ≥2，k=1 正好一刀。"
             "换成 x=3 再试：4、5 都不够 3，只能并给 3 凑成 3 个点，切下这一刀后根上只剩 {1,2} 两个点，"
             "凑不出第二块 ≥3——所以答案是 2。"),
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n, k;
        cin >> n >> k;
        vector<vector<int>> g(n + 1);
        for (int i = 0; i < n - 1; ++i) {
            int u, v;
            cin >> u >> v;
            g[u].push_back(v);
            g[v].push_back(u);
        }

        // 以 1 为根，迭代求出「父亲」和「父亲排在儿子前面」的访问序
        vector<int> par(n + 1, 0), order;
        order.reserve(n);
        par[1] = -1;
        vector<int> st{1};
        while (!st.empty()) {
            int u = st.back();
            st.pop_back();
            order.push_back(u);
            for (int v : g[u])
                if (v != par[u]) { par[v] = u; st.push_back(v); }
        }

        vector<int> sz(n + 1);
        auto check = [&](int x) -> bool {
            fill(sz.begin(), sz.end(), 1);   // 每个点先算自己 1 个
            int cnt = 0;                      // 已经切下来的块数
            for (int i = n - 1; i >= 1; --i) {
                int u = order[i];             // 倒序：儿子全部处理完才轮到父亲
                if (sz[u] >= x) ++cnt;        // 攒够了，切掉这条父边
                else sz[par[u]] += sz[u];     // 不够，并进父亲一起凑
            }
            if (sz[1] >= x) ++cnt;            // 根没有父边，但自己那一坨也算一块
            return cnt >= k + 1;              // 删 k 条边 -> k+1 块
        };

        int lo = 1, hi = n, ans = 1;
        while (lo <= hi) {
            int mid = (lo + hi) / 2;
            if (check(mid)) { ans = mid; lo = mid + 1; }
            else hi = mid - 1;
        }
        cout << ans << "\n";
    }
    return 0;
}''',
    explain=[
        ("for (int i = n - 1; i >= 1; --i)",
         "倒着扫前序序列。order 里父亲一定排在儿子前面，所以倒过来扫到 u 时，它的整棵子树都已经算完了。"),
        ("if (sz[u] >= x) ++cnt;",
         "攒够 x 就切：cnt 记的是「切下来的块数」，也就是被删的边数。"),
        ("else sz[par[u]] += sz[u];",
         "不够 x 的块不能单独成块，只能并给父亲一起凑，否则它最后会小于 x。"),
        ("if (sz[1] >= x) ++cnt;",
         "根没有父边可切，但它自己那一坨如果 ≥ x 也算一块，别忘了数。"),
        ("return cnt >= k + 1;",
         "删 k 条边得到 k+1 块。cnt 比 k+1 多时只删其中 k 条就行（少切一刀只是合并两块，块更大），所以判 ≥。"),
        ("fill(sz.begin(), sz.end(), 1);",
         "每次 check 都要重置：树上每个点先把自己算成 1 个点。"),
    ],
    pitfalls=[
        "判成 <code>cnt == k+1</code>（或者干脆 <code>cnt ≥ k</code>）：删 <code>k</code> 条边是 <code>k+1</code> 块，"
        "这里差一，能多切的时候会误判成不可行，二分答案整体偏小。",
        "「不够 x 就丢掉」而不是「并给父亲」：丢掉的点凭空消失，<code>cnt</code> 虚高，答案偏大。",
        "递归写 <code>dfs</code>：<code>n=10⁵</code> 的链递归深度 10⁵，评测机上容易 RE；本地栈大，可能侥幸过。",
        "多组数据忘清邻接表：<code>t</code> 能到 <code>10⁴</code>，每组都要重新建 <code>vector</code>，别用全局数组忘了 reset。",
    ],
))

# ---------------------------------------------------------------- 例题 2 · 1774E
PROBLEMS.append(PROB(
    name="Two Chess Pieces",
    pid="1774E",
    rating=1900,
    link="https://codeforces.com/problemset/problem/1774/E",
    statement=[
        P("给一棵 <code>n</code> 个点的树，根是 1 号点。一开始两个棋子都站在 1 号点。"
          "每一步你可以任选一个棋子，把它移到相邻的点。给定 <code>d</code>，"
          "要求<b>任何时刻</b>两个棋子之间的距离都不超过 <code>d</code>。"),
        P("第一个棋子必须经过给定的 <code>m₁</code> 个点，第二个棋子必须经过给定的 <code>m₂</code> 个点"
          "（顺序随意），最后两个棋子都要回到 1 号点。求最少的总步数（两个棋子的步数之和）。"),
        P("<b>输入</b>：第一行 <code>n,d</code>（<code>2≤d≤n≤2×10⁵</code>）。"
          "接下来 <code>n−1</code> 行每行一条边的两个端点。"
          "再一行是 <code>m₁</code> 和 <code>m₁</code> 个整数，再一行是 <code>m₂</code> 和 <code>m₂</code> 个整数"
          "（<code>1≤m₁,m₂≤n</code>）；同一行里给出的点互不相同。"),
        P("<b>输出</b>：一个整数，最少步数。"),
    ],
    sample_in="4 2\n1 2\n1 3\n2 4\n1 3\n1 4",
    sample_out="6",
    sample_note="第二组样例：输入 4 2 / 1 2 / 2 3 / 3 4 / 4 1 2 3 4 / 1 1，输出 8。",
    hint=[
        "先不管 <code>d</code>：一个棋子要访问若干个点，必走的边就是「这些点到根的路径」的并集，每条走走两遍（下去、回来）。",
        "加回 <code>d</code>：如果第一个棋子要下到深度 <code>h</code>，第二个棋子就必须跟到深度至少 <code>h−d</code>——这一段「陪走」也得算进必走的边。",
    ],
    idea=[
        P("<b>第一步：先算没有 d 的版本。</b>棋子 <code>i</code> 的必过点集合记作 "
          "<code>S_i</code>。它从根出发、绕一圈回到根，一条边要么完全不走，要么下去一次、上来一次——"
          "因为在树上从根出发再回到根，走的必然是一条「来回」的路。所以总步数 = "
          "<code>2 × 必走边数</code>，而必走的边就是 <code>⋃_{x∈S_i} path(root,x)</code>："
          "要走到 <code>x</code>，路径上每条边都躲不掉；反过来，按 dfs 的顺序把所有必过点走一遍，"
          "每条必走的边正好走两次，一条也不多。"),
        P("<b>第二步：d 会逼出「陪走」。</b>假设第一个棋子要下到深度 <code>h</code> 的点 "
          "<code>u</code>。它站在 <code>u</code> 的那一刻，第二个棋子必须离它不超过 <code>d</code>。"
          "离 <code>u</code> 距离不超过 <code>d</code> 的点，只有「<code>u</code> 的 <code>d</code> 级祖先"
          "以下的那些」。而最省的位置就是沿着同一条根到 <code>u</code> 的路径往下站——也就是"
          "第二个棋子必须走到深度至少 <code>h−d</code>。它要是赖在根上，距离就是 <code>h &gt; d</code>，非法。"),
        P("<b>第三步：把陪走也折成边。</b>于是第二个棋子的必走边，除了自己的需求，还要加上："
          "对每个第一个棋子的必过点 <code>u</code>，路径 <code>root → (u 的 h−d 级祖先)</code> 上的边。"
          "反过来，第一个棋子也要陪第二个棋子。两只棋子各算各的边数，最后相加。"),
        P("<b>怎么 O(n) 算这件事。</b>定义 <code>h1[v]</code> = 子树 <code>v</code> 里"
          "「第一个棋子必过点」的最大深度（没有就是 −1），<code>h2[v]</code> 同理。"
          "倒着扫一遍 order，把儿子的 <code>h</code> 往父亲身上取 max 就得到了。"
          "然后枚举每条边（也就是每个非根点 <code>v</code>，它对应父边，深度是 <code>dep[v]</code>）："
          "第一个棋子要不要走这条边？"
          "<b>要么</b>自己要去：<code>h1[v] ≥ dep[v]</code>；"
          "<b>要么</b>要陪对方：对方最远要下到 <code>h2[v]</code>，自己就得跟到 <code>h2[v]−d</code>，"
          "而这条边的深度 <code>dep[v] ≤ h2[v]−d</code> 时，它就在陪走路径上。两者取或，就是这条边的去留。"),
        P("<b>为什么两只棋子可以直接相加？</b>因为距离约束只在「两只棋子同时在不同位置」时才紧张。"
          "我们可以安排成：一只棋子动的时候，另一只待在它该待的位置（陪走路径上的某个点）等它。"
          "这样任何时刻的距离都被陪走路径保证住了，两只棋子的路线互不打架，总步数就是各自边数 ×2 的和。"),
        P("复杂度：建树 + 求深度 + 两遍上传 + 枚举边，全是 <code>O(n)</code>。"
          "<code>n=2×10⁵</code>，答案最大 <code>4(n−1)=8×10⁵</code>，用 <code>long long</code> 更省心。"),
    ],
    diagram=DIAG(
        "matrix",
        cap="样例第 2 组（链 1-2-3-4，d=2）：逐条边判断「哪只棋子必须走」，第 1 行被高亮",
        head_row=["边", "dep[v]", "h1[v]", "h2[v]", "①自己走？", "②陪①走？"],
        rows=[
            ["1—2", "1", "3", "0", "3≥1 ✓", "3−2≥1 ✓"],
            ["2—3", "2", "3", "—", "3≥2 ✓", "3−2≥2 ✗"],
            ["3—4", "3", "3", "—", "3≥3 ✓", "3−2≥3 ✗"],
        ],
        hl=[(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5)],
        note="两列的判据：①自己走 ⟺ h1[v]≥dep[v]；②陪①走 ⟺ h1[v]−d≥dep[v]。"
             "第一个棋子必过 1、2、3、4，最深处是 4（深度 3），所以它要走 3 条边；"
             "第二个棋子只必过根（h2 全是 −1，自己不需要走任何边），但 d=2 逼它陪到深度 3−2=1，"
             "于是 1—2 这条边它也得走。答案 = 2×(3+1) = 8。"),
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, d;
    cin >> n >> d;
    vector<vector<int>> g(n + 1);
    for (int i = 0; i < n - 1; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }

    // 迭代建树：父亲 + 深度 + 前序（父亲在前）
    vector<int> par(n + 1, 0), dep(n + 1, 0), order;
    order.reserve(n);
    par[1] = -1;
    vector<int> st{1};
    while (!st.empty()) {
        int u = st.back();
        st.pop_back();
        order.push_back(u);
        for (int v : g[u])
            if (v != par[u]) { par[v] = u; dep[v] = dep[u] + 1; st.push_back(v); }
    }

    const int NONE = -1;                       // 子树里没有必过点
    vector<int> h1(n + 1, NONE), h2(n + 1, NONE);
    int m1, m2;
    cin >> m1;
    for (int i = 0, x; i < m1; ++i) { cin >> x; h1[x] = max(h1[x], dep[x]); }
    cin >> m2;
    for (int i = 0, x; i < m2; ++i) { cin >> x; h2[x] = max(h2[x], dep[x]); }

    // 自底向上：把「子树里最深的必过点深度」传给父亲
    for (int i = n - 1; i >= 1; --i) {
        int u = order[i];
        h1[par[u]] = max(h1[par[u]], h1[u]);
        h2[par[u]] = max(h2[par[u]], h2[u]);
    }

    long long cnt1 = 0, cnt2 = 0;              // 两只棋子各自必须走的边数
    for (int v = 2; v <= n; ++v) {
        // v 的父边在深度 dep[v]：自己要去，或者要陪对方下到 h2[v]-d
        if (h1[v] >= dep[v] || h2[v] - d >= dep[v]) ++cnt1;
        if (h2[v] >= dep[v] || h1[v] - d >= dep[v]) ++cnt2;
    }
    cout << 2 * (cnt1 + cnt2) << "\n";         // 每条必走的边下去一次、回来一次
    return 0;
}''',
    explain=[
        ("h1[par[u]] = max(h1[par[u]], h1[u]);",
         "倒序扫，把子树里最深的必过点深度往上传。扫完之后 h1[v] 的含义就是「子树 v 里棋子 1 最远要下到多深」。"),
        ("if (h1[v] >= dep[v] || h2[v] - d >= dep[v]) ++cnt1;",
         "前半是自己必须走到这；后半是对方的必过点在 h2[v] 深处，自己得陪到 h2[v]−d，这条边落在陪走路径上。"),
        ("h2[v] - d >= dep[v]",
         "子树里没有对方的必过点时 h2[v] 还是 −1，减 d 以后是负数，条件自然不成立，不用特判。"),
        ("cout << 2 * (cnt1 + cnt2)",
         "每条必走的边要下去一次、上来一次，所以乘 2；两只棋子的路线可以错开走，边数直接相加。"),
        ("if (v != par[u])",
         "树的边不会成环，用「不等于父亲」判回头就够了，不需要 visited 数组。"),
    ],
    pitfalls=[
        "只算自己的必过路径、忘了陪走：样例 2 会输出 6 而不是 8——这是本题最大的坑。",
        "陪走的深度写成 <code>h2[v]</code> 或 <code>dep[v]−d</code>：应该是 <code>h2[v]−d</code>，写成别的方向条件永远不成立。",
        "忘了乘 2：一条边下去还得上来，答案会正好少一半。",
        "用节点编号当深度：深度必须从根算（<code>dep[1]=0</code>），因为 <code>h−d</code> 是深度差，不是编号差。",
    ],
))

# ---------------------------------------------------------------- 例题 3 · 1914F
PROBLEMS.append(PROB(
    name="Programming Competition",
    pid="1914F",
    rating=1900,
    link="https://codeforces.com/problemset/problem/1914/F",
    statement=[
        P("公司里有 <code>n</code> 个员工，1 号是老板，没有上级；其他员工 <code>i</code> 有唯一的直接上级 "
          "<code>p_i</code>。如果 <code>x</code> 是 <code>y</code> 的上级（直接或间接），那么 "
          "<code>x</code> 和 <code>y</code> 就不能组队——两个人一队，要求谁也不是谁的上司。"
          "每个员工最多进一个队。求最多能组多少队。"),
        P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）。每组第一行 <code>n</code>"
          "（<code>2≤n≤2×10⁵</code>），第二行 <code>n−1</code> 个整数 <code>p₂…p_n</code>"
          "（<code>1≤p_i≤n</code>）。保证所有组的 <code>n</code> 之和 <code>≤2×10⁵</code>，"
          "且 1 号是所有人的上级（所以确实是棵以 1 为根的树）。"),
        P("<b>输出</b>：每组一行，最多队数。"),
    ],
    sample_in="6\n4\n1 2 1\n2\n1\n5\n5 5 5 1\n7\n1 2 1 1 3 3\n7\n1 1 3 2 2 4\n7\n1 2 1 1 1 3",
    sample_out="1\n0\n1\n3\n3\n3",
    hint=[
        "两个人能同队 ⟺ 互不为祖先 ⟺ 他们的 LCA 既不是甲也不是乙。等价地说：<b>不同儿子子树里的人可以随便配</b>。",
        "自底向上，每个子树只往上报一个数：还有几个人没配上。老板不能和任何下属配，所以他自己一定剩着。",
    ],
    idea=[
        P("<b>先把条件翻译成树上的话。</b>「<code>x</code> 是 <code>y</code> 的上级」就是 "
          "<code>x</code> 是 <code>y</code> 的祖先。所以两人能同队 ⟺ 谁也不是谁的祖先。"
          "写成 LCA 就是：<code>lca(u,v)</code> 既不是 <code>u</code> 也不是 <code>v</code>，"
          "也就是两人落在某个点的<b>两个不同儿子</b>的子树里。"),
        P("<b>由此得到一条特别好用的性质：两个不同儿子的子树里的任意两个人，一定能配对。</b>"
          "这条性质是整题的钥匙——它意味着在合并的时候，我们根本不用关心「具体剩下的是谁」，"
          "只需要知道「这一支还剩几个人」。树形 DP 里这种「同构的点可以互换」的性质，"
          "是把状态压成一个整数的前提。"),
        P("<b>定义状态。</b><code>f[u]</code> = 子树 <code>u</code> 的点数；"
          "<code>g[u]</code> = 子树 <code>u</code> 里配完对之后，还剩几个人没配上。"
          "答案是 <code>(n − g[1]) / 2</code>——全树只有 <code>g[1]</code> 个人没配上，其他人都成对了。"),
        P("<b>转移。</b>设 <code>S = Σ f[c]</code>（<code>c</code> 取遍 <code>u</code> 的儿子），"
          "也就是子树 <code>u</code> 里除了 <code>u</code> 自己的点数。"
          "<code>u</code> 自己和子树里所有人都是祖先关系，一辈子配不掉，所以先记一笔 <code>+1</code>。"
          "剩下的 <code>S</code> 个点里，谁可能剩？假设剩点都来自某个儿子 <code>c</code>："
          "它可以拿「其他儿子子树里的点」来配，其他子树的点一共有 <code>S − f[c]</code> 个，"
          "每一个都能和 <code>c</code> 的剩点配（不同儿子子树，随便配）。"
          "所以 <code>c</code> 这一支最后还剩 <code>max(0, g[c] − (S − f[c]))</code> 个。"),
        P("<b>为什么只考虑一个儿子？</b>如果两个儿子 <code>c₁</code>、<code>c₂</code> 都有剩点，"
          "那 <code>c₁</code> 的剩点可以先去配 <code>c₂</code> 的剩点——它们同样来自不同子树。"
          "所以真正会剩下的人只会出在「最贪心的那一个儿子」身上，对它取 max 就够了。"
          "如果每个儿子都能被吸收完（<code>g[c] ≤ S − f[c]</code> 对所有 <code>c</code> 成立），"
          "那剩下的只有奇偶：<code>S</code> 是奇数就还剩 1 个。"),
        P("<b>于是</b> <code>g[u] = 1 + max(S mod 2, max_c(g[c] − (S − f[c])))</code>，"
          "答案 <code>(n − g[1]) / 2</code>。"),
        P("<b>特别注意：这里用 <code>f[c]</code>（整棵子树的点数），不是 <code>g[c]</code>（剩点数）。</b>"
          "为什么？因为「其他子树里的点」是随时可以被拆出来配给别人的：它们内部原本配好的对，"
          "可以拆开重配——拆掉一对去吸收两个外来点，总数不变；只吸收一个才会亏一对。"
          "DP 里那个 <code>max</code> 恰好就在权衡这件事。如果图省事，把「能吸收几个」写成 "
          "<code>g[c]</code>，就等于提前把「可以拆对」的可能性锁死了，会在某些数据上少算一对。"),
        P("复杂度：每个点扫一遍自己的儿子，全部加起来是 <code>O(n)</code>。"
          "注意输入只保证 <code>1≤p_i≤n</code>，并没有保证 <code>p_i&lt;i</code>（编号可以是乱的），"
          "所以不能像 1856E1 那样直接倒着扫下标，得先迭代 DFS 求一个「父亲在前」的顺序。"),
    ],
    diagram=DIAG(
        "btree",
        cap="样例第 4 组（p = 1 2 1 1 3 3）：每个点标出 g，也就是「子树里配完还剩下的人数」",
        root={"t": "1 g=1", "kids": [
            {"t": "2 g=2", "kids": [
                {"t": "3 g=1", "kids": [{"t": "6 g=1"}, {"t": "7 g=1"}]},
            ]},
            {"t": "4 g=1"},
            {"t": "5 g=1"},
        ]},
        note="节点 3 的两个儿子 6、7 先配成一对，剩自己 g=1；节点 2 只有 3 这一支，"
             "没法再配，g=1+1=2；根 1 下面：节点 2 有 2 个剩点，正好被兄弟 4、5 的 2 个点吸收完，"
             "S=6 是偶数，所以只剩根自己 g=1。答案 (7−1)/2 = 3，对应 (2,4)、(3,5)、(6,7)。"),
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
        for (int i = 2, p; i <= n; ++i) {
            cin >> p;
            ch[p].push_back(i);            // p_i 不保证比 i 小，所以必须建树后 DFS
        }

        // 迭代 DFS：父亲一定排在儿子前面
        vector<int> order;
        order.reserve(n);
        vector<int> st{1};
        while (!st.empty()) {
            int u = st.back();
            st.pop_back();
            order.push_back(u);
            for (int v : ch[u]) st.push_back(v);
        }

        vector<int> f(n + 1, 0), rem(n + 1, 0);
        for (int i = n - 1; i >= 0; --i) {
            int u = order[i];
            int s = 0;
            for (int v : ch[u]) s += f[v];        // 子树里除 u 以外的点数
            int best = s % 2;                     // 全都能吸收时，只剩奇偶
            for (int v : ch[u])
                best = max(best, rem[v] - (s - f[v]));   // 剩点 - 别人能来配的点
            f[u] = s + 1;
            rem[u] = best + 1;                    // u 自己永远配不掉
        }
        cout << (n - rem[1]) / 2 << "\n";
    }
    return 0;
}''',
    explain=[
        ("for (int v : ch[u]) s += f[v];",
         "s 是子树 u 里除 u 以外的点数，也就是所有儿子子树的点数之和。"),
        ("int best = s % 2;",
         "如果每个儿子的剩点都能被其他子树吸收完，那么剩下的只有奇偶：s 为奇数时还剩 1 个。"),
        ("best = max(best, rem[v] - (s - f[v]));",
         "儿子 v 有 rem[v] 个剩点，最多被「其他子树里的 s−f[v] 个点」吸收掉，吸收不掉的部分只能往上传。"),
        ("rem[u] = best + 1;",
         "u 自己一定配不掉：它是子树里所有人的祖先。这一行漏了，答案会少一半。"),
        ("cout << (n - rem[1]) / 2;",
         "全树只剩 rem[1] 个人没配上，其余都成了对，除以 2 就是队数。"),
        ("for (int i = n - 1; i >= 0; --i)",
         "倒着扫前序：扫到 u 时，所有儿子的 f、rem 都已经算好了。"),
    ],
    pitfalls=[
        "把「能吸收几个」写成 <code>rem[v]</code> 而不是 <code>f[v]</code>：其他子树里已经配好的对是可以拆开重配的，"
        "用剩点数会把这种可能性锁死。",
        "忘了 <code>+1</code>（<code>u</code> 自己配不掉）：答案会多算半队，奇数时还会除不尽。",
        "以为 <code>p_i &lt; i</code>、直接倒着扫下标：这题<b>没有</b>这个保证（1856E1 才有），编号可以是乱的，必须 DFS。",
        "递归 DFS：<code>Σn ≤ 2×10⁵</code>，一条链就爆栈，必须迭代 + 倒序扫。",
    ],
))

# ---------------------------------------------------------------- 挑战 · 1856E1
PROBLEMS.append(PROB(
    name="PermuTree (easy version)",
    pid="1856E1",
    rating=1800,
    link="https://codeforces.com/problemset/problem/1856/E1",
    statement=[
        P("给一棵以 1 为根、<code>n</code> 个点的树（<code>p_i &lt; i</code>）。"
          "给每个点赋一个 <code>1…n</code> 的排列 <code>a</code>（每个数用一次），"
          "定义 <code>f(a)</code> 为满足 <code>a_u &lt; a_lca(u,v) &lt; a_v</code> 的点对 "
          "<code>(u,v)</code> 的个数，其中 <code>lca</code> 是最近公共祖先。求 <code>f(a)</code> 的最大值。"),
        P("<b>输入</b>：第一行 <code>n</code>（<code>2≤n≤5000</code>）。第二行 <code>n−1</code> 个整数 "
          "<code>p₂…p_n</code>（<code>1≤p_i&lt;i</code>），表示 <code>i</code> 和 <code>p_i</code> 之间有一条边。"),
        P("<b>输出</b>：一行，<code>f(a)</code> 的最大值。"),
    ],
    sample_in="5\n1 1 3 3",
    sample_out="4",
    sample_note=("另外三组官方样例（每组单独输入）：n=2, p=1 → 0；"
                 "n=6, p=1 2 2 1 5 → 7；n=4, p=1 1 1 → 2。"),
    hint=[
        "先把贡献拆到 LCA 上：每一对点只在它的 LCA 处被数一次，所以可以对每个点单独算它能贡献多少对。",
        "在 <code>w</code> 处，<code>u</code> 和 <code>v</code> 必须来自 <code>w</code> 的两个不同儿子。"
        "把儿子子树分成「排在 <code>w</code> 前面」和「排在 <code>w</code> 后面」两堆，贡献就是两堆大小之积——让它尽量平均。",
    ],
    idea=[
        P("<b>第一步：把总贡献拆开。</b>每一对 <code>(u,v)</code> 只有一个 LCA，而且这个 LCA 既不是 "
          "<code>u</code> 也不是 <code>v</code>（因为要求 <code>a_u &lt; a_lca &lt; a_v</code>）。"
          "所以 <code>f(a) = Σ_w (LCA 恰为 w 的合法点对数)</code>，每个 <code>w</code> 独立算。"),
        P("<b>第二步：固定 w 看结构。</b><code>lca(u,v) = w</code> ⟺ <code>u</code>、<code>v</code> 在 "
          "<code>w</code> 的<b>两个不同儿子</b>的子树里。把每个儿子 <code>c</code> 的子树看成一个「块」，"
          "大小 <code>s_c = sz[c]</code>，块的总点数 <code>total = Σ s_c = sz[w] − 1</code>——"
          "注意 <code>w</code> 自己不算，因为它不能当 <code>u</code> 或 <code>v</code>。"),
        P("<b>第三步：赋值的视角。</b>在 <code>w</code> 这里，所有点按 <code>a</code> 值分成三类："
          "比 <code>a_w</code> 小的（记作 A 组）、等于 <code>a_w</code> 的（只有 <code>w</code>）、"
          "比 <code>a_w</code> 大的（记作 B 组）。一对合法点必须一个在 A、一个在 B，"
          "而且来自不同块。所以 <code>w</code> 处的贡献 <code>≤ |A|·|B|</code>"
          "（来自不同块的对只会比这更少）。"),
        P("<b>第四步：这个上界能取到。</b>把儿子块<b>整块</b>地分给 A 或 B——不分拆。"
          "这样 <code>|A|·|B|</code> 里的每一对都来自不同块，全部合法，贡献正好等于乘积。"
          "所以 <code>w</code> 处的最优就是「把儿子块分成两堆，让两堆大小尽量接近」，"
          "答案 <code>max_x x·(total−x)</code>，其中 <code>x</code> 是某个儿子子集的大小之和。"),
        P("<b>第五步：为什么所有 w 的最优能同时实现？</b>因为每个子树的 <code>a</code> 值可以安排成"
          "一段<b>连续区间</b>：在 <code>w</code> 处，先把 A 组所有子树的数值排在前面（每棵子树内部"
          "递归安排），再放 <code>w</code>，再放 B 组。每个子树只占自己那一段，段与段不重叠，"
          "所以 <code>w</code> 的分法和子树内部的分法互不干扰。递归下去，每个点都取到自己的最优。"
          "上界是 <code>Σ max_w</code>，构造又达到了它，所以这就是答案。"),
        P("<b>第六步：怎么算。</b>对每个 <code>w</code>，从「儿子子树大小」里挑一个子集，"
          "让和尽量接近 <code>total/2</code>——标准的子集和（01 背包）。"
          "容量 <code>total ≤ n</code>，用 <code>bitset</code> 把「能凑出哪些和」压成位运算："
          "<code>dp |= dp &lt;&lt; s_c</code>，每次只要 <code>O(n/64)</code>。"
          "每个 <code>w</code> 的贡献是 <code>best·(total−best)</code>，全部加起来。"),
        P("复杂度：<code>Σ_w (儿子数 × n/64) ≈ n·n/64</code>，"
          "<code>n=5000</code> 时约 <code>39 万</code>次 64 位运算，非常快。"
          "另外题目给了 <code>p_i &lt; i</code>，所以儿子的编号一定比父亲大——"
          "倒着从 <code>n</code> 扫到 1，扫到 <code>u</code> 时它的儿子全部算完了，连 DFS 都不用写。"),
    ],
    diagram=DIAG(
        "matrix",
        cap="样例第 1 组（n=5，p = 1 1 3 3）：每个节点把儿子块分成两堆，贡献相加得 4",
        head_row=["节点", "儿子子树大小", "total", "能凑出的子集和", "最好的 x", "贡献"],
        rows=[
            ["1", "1, 3", "4", "0,1,3,4", "1", "1×3=3"],
            ["3", "1, 1", "2", "0,1,2", "1", "1×1=1"],
            ["2,4,5", "无儿子", "0", "0", "0", "0"],
        ],
        hl=[(0, 5), (1, 5)],
        note="树是 1—2、1—3、3—4、3—5。节点 1 的儿子块是 {2} 和 {4,5}，只能分成 1 和 3 两堆；"
             "节点 3 的儿子是两块大小 1，正好对半分。总数 3+1=4，和样例输出一致。"),
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<vector<int>> ch(n + 1);
    for (int i = 2, p; i <= n; ++i) {
        cin >> p;
        ch[p].push_back(i);        // 题目保证 p_i < i，儿子的编号一定比父亲大
    }

    vector<int> sz(n + 1, 1);
    long long ans = 0;
    for (int u = n; u >= 1; --u) {          // 倒着扫：处理 u 时它的儿子都已经算完
        int total = 0;
        bitset<5005> dp;                    // dp[s]=1 表示能挑出一组儿子凑出 s
        dp[0] = 1;
        for (int v : ch[u]) {
            dp |= (dp << sz[v]);            // 01 背包：选这个儿子 / 不选
            total += sz[v];
            sz[u] += sz[v];
        }
        int best = total / 2;
        while (best > 0 && !dp[best]) --best;   // 从一半往下找第一个凑得出的和
        ans += 1LL * best * (total - best);
    }
    cout << ans << "\n";
    return 0;
}''',
    explain=[
        ("bitset<5005> dp; dp[0] = 1;",
         "dp 的第 s 位是 1，表示「能挑出一组儿子，子树大小之和正好是 s」。0 永远可达。"),
        ("dp |= (dp << sz[v]);",
         "每来一个儿子做一次 01 背包：这个儿子选或不选。移位一次就推完整个数组，比循环快 64 倍。"),
        ("while (best > 0 && !dp[best]) --best;",
         "从 total/2 往下找第一个能凑出来的和：它让 x·(total−x) 最大。"),
        ("ans += 1LL * best * (total - best);",
         "w 处的贡献就是两堆大小之积，每个点分别加。"),
        ("for (int u = n; u >= 1; --u)",
         "因为 p_i<i，儿子的编号一定大于父亲，倒着扫下标就是「先儿子后父亲」，不需要 DFS。"),
        ("total += sz[v]; sz[u] += sz[v];",
         "total 只累计儿子（不含 u 自己），sz[u] 才是包含 u 的子树大小——这两个数别混。"),
    ],
    pitfalls=[
        "把 <code>w</code> 自己也放进某一堆：<code>w</code> 不能当 <code>u</code> 或 <code>v</code>，"
        "<code>total</code> 必须是 <code>sz[w]−1</code>，不是 <code>sz[w]</code>。",
        "不做子集和、直接写 <code>total²/4</code>：只有儿子块能平均分的时候才取得到，只有一个儿子时贡献必须是 0。",
        "<code>bitset</code> 大小按 <code>n</code> 开：本题 <code>n=5000</code>、<code>total</code> 最大 4999 刚好卡住，"
        "换个数据就截断成 WA，直接开 <code>n+1</code> 以上。",
        "以为 <code>p_i</code> 顺序任意、还要写 DFS：<code>p_i&lt;i</code> 是题目给的，倒着扫下标就能自底向上。",
    ],
))

# ---------------------------------------------------------------- 推导卡
DERIVES = [

    DERIVE(
        "子树信息怎么定义",
        [P("先看一个容易卡住的地方：题面问的几乎都是整棵树的全局问题——删 <code>k</code> 条边之后每块多大、"
           "<code>n</code> 个人能凑几队、给点赋排列能凑出多少点对。dfs 从根往下走，回来的时候手上只有"
           "「某个儿子递上来的一点东西」。到底该让儿子递什么？递多了算不动，递少了不够用。"),
         P("这一步没想清楚，后面就只能猜。所以树形 DP 的第一件事从来不是写转移，而是"
           "<b>定清楚 <code>f[u]</code> 到底代表什么</b>。")],
        [
            ("先选根，树才有「子树」",
             [P("无根树上没有「子树」这个概念。选了 1 当根，每个点才有唯一的父亲，"
                "才有「以 <code>u</code> 为根的子树」。所以所有树形 DP 的第一行都是："
                "随便定个根，从根开始走一遍。"),
              C(r'''par[1] = -1;
vector<int> st{1};
while (!st.empty()) {
    int u = st.back(); st.pop_back();
    order.push_back(u);
    for (int v : g[u])
        if (v != par[u]) { par[v] = u; st.push_back(v); }
}''')],
             [P("这里用栈而不是递归：<code>n</code> 到 <code>2×10⁵</code> 时，一条链的递归深度就是 "
                "<code>2×10⁵</code>，评测机的栈不一定扛得住。手工模拟顺便还得到一个 "
                "<code>order</code> 数组——里面父亲一定排在儿子前面（因为儿子是从父亲推过去的），"
                "后面所有「自底向上」都靠倒着扫它来实现。")]),
            ("f[u] 只准依赖子树 u",
             [P("定义 <code>f[u]</code> 时有条硬约束：它只能用到子树 <code>u</code> 里的信息。"
                "用到了外面的点，就不是自底向上，而是「自底向上 + 猜」，写不出来。"),
              P("举几个例子感受一下：<code>f[u]=子树大小</code> ✓；<code>f[u]=u 到所有点的距离和</code> ✗"
                "（一半的点在子树外面）；<code>f[u]=子树里最深的必过点</code>（1774E）✓；"
                "<code>f[u]=以 u 为根时的最大深度</code> ✗（要往上走）。")],
             [P("如果题目真的需要「外面」的信息，只有两条路：一是<b>换根</b>（下一张推导），"
                "把「外面」也算成一个独立的状态；二是<b>把外面折成一个参数往下传</b>。"
                "判断标准很干脆：这个量能不能只由「<code>u</code> 和儿子们的 <code>f</code>」拼出来。")]),
            ("合并：把儿子递上来的东西拼成自己的",
             [P("定好 <code>f</code>，转移就是一句话：<code>f[u]</code> 用 "
                "<code>{f[c] : c 是 u 的儿子}</code> 和 <code>u</code> 自己拼出来。"
                "子树大小是 <code>1 + Σ</code>；最远必过点是 <code>max + 1</code>；"
                "能配对多少是「把儿子们当成不同颜色的堆，看能配掉几对」。"),
              C(r'''for (int i = n - 1; i >= 0; --i) {   // 倒序 = 自底向上
    int u = order[i];
    f[u] = 1;                            // 先算自己
    for (int c : ch[u]) f[u] += f[c];    // 再并儿子
}''')],
             [P("复杂度不是 <code>n × 平均儿子数</code>，而是 "
                "<code>Σ_u (儿子数 + 1) = n + (n−1)</code>，也就是 <code>O(n)</code>——"
                "因为每条边只在「父亲看儿子」时被碰一次。这条是树形 DP 与「在每层扫整个数组」的 "
                "<code>O(n²)</code> 写法之间的分水岭，写完先数一遍「每条边被处理了几次」。")]),
            ("验证：拿 7 个点的树手算一遍",
             [P("树：<code>1-2, 2-3, 2-4, 4-5, 1-6, 6-7</code>。倒着扫 <code>order</code>，"
                "先叶子后父亲："),
              P("<code>size[3]=size[5]=size[7]=1</code>，"
                "<code>size[4]=1+size[5]=2</code>，"
                "<code>size[2]=1+size[3]+size[4]=4</code>，"
                "<code>size[6]=1+size[7]=2</code>，"
                "<code>size[1]=1+size[2]+size[6]=7</code>。")],
             [P("7 个点、6 条边，一共只发生了 6 次「儿子加到父亲身上」的加法。"
                "这就是 <code>O(n)</code> 的实证：不是玄学，是每个儿子恰好交一次作业。")]),
        ],
        [P("<b>树形 DP = 选根 + 定一个只依赖子树的 f + 用儿子合并 f</b>。"
           "代码永远长一个样：迭代求 <code>order</code>、倒着扫 <code>order</code>、"
           "在合并的地方顺手更新全局答案。"),
         P("能不能做出来，全看 <code>f</code> 定义得够不够「刚好」：少一个维度不够用，"
           "多一个维度算不动。四道例题的差别也就在这里——信息是什么、怎么合并。")],
        cover="覆盖：选根 / f 只依赖子树 / 每条边一次",
        think=[
            ("为什么 <code>f[u]</code> 不能用到子树外面的点？如果题目非要不可呢？",
             "<b>结论</b>：因为自底向上的顺序是「儿子先算完，父亲才知道儿子的值」，"
             "子树外的点还没算出来，用不到。<b>理由</b>：<code>order</code> 的顺序决定了信息只能从儿子流向父亲；"
             "想反方向流，就得再来一遍扫描（换根）或者把外部的量当成参数传下去。"
             "<b>常见错路</b>：在 <code>f[u]</code> 里写「<code>u</code> 到所有点的距离」，"
             "然后发现子树外的距离算不出来，硬凑一个常数，样例能过、随机数据全错。"),
            ("为什么用迭代 DFS 而不是递归？递归不是更短吗？",
             "<b>结论</b>：链上的递归深度是 <code>n</code>，<code>n=2×10⁵</code> 时 C++ 默认的 8MB 栈经常爆。"
             "<b>理由</b>：每个栈帧还要放循环变量、指针和引用，深链上很容易超；而评测机的栈大小不可控。"
             "<b>常见错路</b>：本地（Windows 默认栈大）跑得好好的，交上去 RE，还以为是自己逻辑错了。"),
        ],
    ),

    DERIVE(
        "换根为什么能 O(n)",
        [P("另一类题会问「以每个点为根时的某个量」：每个点的答案、到所有点的距离和、"
           "以它为根时的最大深度、它是不是重心。最直接的做法是每个点跑一遍 DFS，"
           "<code>O(n²)</code>——<code>n=2×10⁵</code> 时是 <code>4×10¹⁰</code>，直接死。"),
         P("可是这些答案之间差得并不多：把根从 <code>u</code> 挪到它的儿子 <code>v</code>，只动了一条边。"
           "既然只动一条边，凭什么要重算整棵树？")],
        [
            ("先算「只往下看」的 down",
             [P("以 1 为根算一遍 <code>down[u]</code>：只往子树里看的信息，比如子树大小、"
                "子树内的深度和、子树里最远的必过点。算法就是上一张推导里的倒序合并。")],
             [P("<code>down</code> 只能回答「以 1 为根」时的答案。换到别的点，一半的信息在「上面」，"
                "<code>down</code> 里根本没有——这就是为什么需要第二遍扫描。")]),
            ("根从 u 挪到儿子 v，到底改了什么",
             [P("以 <code>u</code> 为根时，<code>v</code> 那一支一共 <code>size[v]</code> 个点，属于「下面」；"
                "以 <code>v</code> 为根时，这 <code>size[v]</code> 个点变成「上面」的一部分，"
                "剩下的 <code>n − size[v]</code> 个点反而变成了「下面」。"),
              P("所以「到每个点的距离和」满足 "
                "<code>S[v] = S[u] + (n − 2·size[v])</code>：<code>size[v]</code> 个点的距离各减 1，"
                "另外 <code>n − size[v]</code> 个点各加 1，一加一减就出来了。"),
              C("S[v] = S[u] + n - 2 * size[v];")],
             [P("手算链 <code>1-2-3-4</code>：<code>S[1]=0+1+2+3=6</code>；"
                "<code>S[2]=6+(4−2×3)=4</code>，手数 1+0+1+2=4 ✓。"
                "这条式子就是换根最干净的样子：<b>不重算，只做差</b>。")]),
            ("一般形式：扣掉一支，把剩下的当成 up",
             [P("不是所有量都有这么漂亮的闭式。通用做法是<b>二次扫描</b>：dfs 到 <code>u</code> 时，"
                "手上已经有「以 <code>u</code> 为根」的完整答案；要把根挪到儿子 <code>v</code>，"
                "就从 <code>u</code> 的答案里<b>扣掉 <code>v</code> 那一支的贡献</b>，"
                "剩下的部分就是 <code>v</code> 眼里的「上面」（记作 <code>up[v]</code>），"
                "再和 <code>down[v]</code> 合并一次，就得到 <code>v</code> 的答案。"),
              C(r'''up[v] = max(up[u], 其他儿子的 down) + 1;
ans[v] = max(down[v], up[v]);''')],
             [P("扣贡献这一步最容易写错：想用 <code>max</code> 把 <code>v</code> 去掉是扣不掉的——"
                "<code>max</code> 不可逆。正确做法是在算 <code>down[u]</code> 时顺手记下「最大值」和「次大值」，"
                "扣掉一个儿子时用次大值顶上。累加类（sum、异或）可以直接减、直接异或掉；"
                "<code>gcd</code> 也能扣（注意 0）；乘除在模意义下要逆元。")]),
            ("复杂度：每条边上下各一次",
             [P("第一次 dfs，每条边往下走一次；第二次扫描，每条边往下传一次。"
                "总共 <code>O(n)</code>——和「跑 n 遍 dfs」的 <code>O(n²)</code> 完全不是一个量级。")],
             [P("要小心的是第二次扫描的写法：<code>up</code> 可以边扫边传（当成一个参数），"
                "但如果需要「前缀/后缀合并」，每个点就多一层 <code>O(儿子数)</code> 的预处理——"
                "那还是 <code>O(n)</code> 总量，别写成每个儿子都扫一遍全数组。")]),
        ],
        [P("<b>换根 = 以 1 为根算一遍 down，再做一次自顶向下的二次扫描；把根挪到儿子时只做"
           "「扣掉这支贡献 + 把剩下的当 up」两件事，总复杂度 O(n)</b>。"),
         P("可逆的运算直接扣；不可逆的（max、次大、众数）就先记下最大和次大，或者用前缀/后缀预处理。"
           "记住这个套路，看到「每个点作为根」就不用再想着写 n 遍 DFS 了。")],
        cover="覆盖：down / up / 扣贡献 / O(n)",
        think=[
            ("哪些运算可以直接「扣掉一个儿子」，哪些不行？",
             "<b>结论</b>：加法、异或、gcd 可以直接扣；max/min 不行，需要次值；乘除在模意义下要逆元。"
             "<b>理由</b>：扣贡献的本质是「从合并结果里反解出不含这个儿子的合并结果」，"
             "只有满足可逆性的运算才有反解。<b>常见错路</b>：换根求「到所有点距离的最大值」时直接 "
             "<code>max(...) 减掉</code>，写出来的东西没有任何意义；正确做法是记最大值和次大值。"),
            ("换根和树形 DP 是什么关系？",
             "<b>结论</b>：换根就是树形 DP 的「补集版本」——第一次算出「子树内」，"
             "第二次算出「子树外」，两者一合并就是「以每个点为根」的答案。"
             "<b>理由</b>：一个点眼里的世界 = 它下面的子树 + 它上面剩下的部分，"
             "而「上面剩下的部分」恰好等于「父节点的全世界」减去「自己这一支」。"
             "<b>常见错路</b>：只做一次 DFS 就想拿到所有点的答案，或者在第二次扫描时忘了把 "
             "<code>up</code> 一路传下去。"),
        ],
    ),
]

# ---------------------------------------------------------------- 落地卡
WALK = WALK(
    "树的重心与子树大小：一次 DFS 拿到两个答案",
    [P("玩具数据：7 个点的树，边是 <code>1-2, 2-3, 2-4, 4-5, 1-6, 6-7</code>。"
       "要求输出两行：第一行 <code>size[1..7]</code>，第二行重心编号"
       "（删掉它之后，最大连通块最小的那个点；这组数据里重心唯一）。"),
     C("输入：\n7\n1 2\n2 3\n2 4\n4 5\n1 6\n6 7\n\n输出：\n7 4 1 2 1 2 1\n2"),
     P("手算一遍：3、5、7 是叶子，<code>size=1</code>；4 拖着 5，<code>size=2</code>；"
       "2 拖着 3、4，<code>size=1+1+2=4</code>；6 拖着 7，<code>size=2</code>；1 是全体 7。"
       "重心：删掉 2 之后三块是 <code>{3}</code>、<code>{4,5}</code>、<code>{1,6,7}</code>，最大 3；"
       "删掉 1 之后最大是 4，删掉 4 之后最大是 5——所以重心是 2。"),
     P("题单：<a href=\"https://codeforces.com/problemset?tags=trees\" target=\"_blank\" rel=\"noopener\">"
       "Codeforces · trees</a>。")],
    [
        ("建图：邻接表",
         [P("先把树读进来，用 <code>vector&lt;vector&lt;int&gt;&gt;</code> 存邻接表。"),
          C(r'''int n;
cin >> n;
vector<vector<int>> g(n + 1);
for (int i = 0; i < n - 1; ++i) {
    int u, v;
    cin >> u >> v;
    g[u].push_back(v);
    g[v].push_back(u);
}''')],
         [P("总边数是 <code>2(n−1)</code>，内存没问题。多组数据时要每组建一个新的 <code>vector</code>，"
            "别图省事用全局数组忘了清——<code>t</code> 能到 <code>10⁴</code>，忘了清就是一连串莫名其妙的 WA。")]),
        ("迭代 DFS：拿到父亲和顺序",
         [P("用栈模拟 DFS，顺便把 <code>par</code> 和 <code>order</code> 都求出来。"),
          C(r'''vector<int> par(n + 1, 0), order;
order.reserve(n);
par[1] = -1;
vector<int> st{1};
while (!st.empty()) {
    int u = st.back(); st.pop_back();
    order.push_back(u);
    for (int v : g[u])
        if (v != par[u]) { par[v] = u; st.push_back(v); }
}''')],
         [P("这八行是整节的「底座」。<code>order</code> 里父亲一定排在儿子前面，所以倒着扫就是自底向上；"
            "<code>par</code> 让每条边只被往下走一次。递归版本能写得更短，但链上会爆栈——"
            "比赛里为这个 RE 一次，很不值。")]),
        ("倒序累加 size",
         [P("每个点先算自己 1 个点，然后倒着扫，把儿子交上来。"),
          C(r'''vector<int> sz(n + 1, 1);          // 每个点先算自己
for (int i = n - 1; i >= 1; --i) {  // 根没有父边，跳过 order[0]
    int u = order[i];
    sz[par[u]] += sz[u];            // 扫到 u 时，u 的整棵子树已经加完了
}''')],
         [P("倒着扫，扫到 <code>u</code> 时它的每个儿子都已经把自己那棵子树的大小加到了 "
            "<code>sz[u]</code> 上，所以 <code>sz[u]</code> 已经是最终值，可以一次性交给父亲。"
            "这就是最朴素的「儿子交给父亲」，也是所有树形 DP 合并的原型。")]),
        ("重心：n − size[u] 就是「上面」那一块",
         [P("枚举每个点，算删掉它之后最大的连通块。"),
          C(r'''int cen = 1, bestMax = n + 1;
for (int u = 1; u <= n; ++u) {
    int mx = n - sz[u];                       // 「上面」那一整块
    for (int v : g[u])
        if (v != par[u]) mx = max(mx, sz[v]); // 每个儿子各算一块
    if (mx < bestMax) { bestMax = mx; cen = u; }
}
cout << cen << "\n";''')],
         [P("删掉 <code>u</code> 之后，连通块只有两类：每个儿子子树各一块（大小 <code>sz[v]</code>），"
            "以及「<code>u</code> 的上面」那一整块（大小 <code>n − sz[u]</code>）。"
            "这个 <code>n − sz[u]</code> 就是换根的第一次出场：把根从 <code>u</code> 挪到父亲时，"
            "父亲眼里的「那一支」正是 <code>n − sz[u]</code>。先把这个量想清楚，换根就顺了。")]),
        ("完整程序：把上面四步拼起来",
         [P("加上输入输出和输出格式，就是可提交版本。"),
          C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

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
    par[1] = -1;
    vector<int> st{1};
    while (!st.empty()) {
        int u = st.back(); st.pop_back();
        order.push_back(u);
        for (int v : g[u])
            if (v != par[u]) { par[v] = u; st.push_back(v); }
    }

    vector<int> sz(n + 1, 1);
    for (int i = n - 1; i >= 1; --i) {
        int u = order[i];
        sz[par[u]] += sz[u];
    }

    for (int i = 1; i <= n; ++i) cout << sz[i] << " \n"[i == n];

    int cen = 1, bestMax = n + 1;
    for (int u = 1; u <= n; ++u) {
        int mx = n - sz[u];
        for (int v : g[u])
            if (v != par[u]) mx = max(mx, sz[v]);
        if (mx < bestMax) { bestMax = mx; cen = u; }
    }
    cout << cen << "\n";
    return 0;
}''')],
         [P("注意 <code>\" \\n\"[i == n]</code> 这个小技巧：<code>i &lt; n</code> 时取第 0 个字符（空格），"
            "<code>i == n</code> 时取第 1 个字符（换行），省掉一个 <code>if</code>。"
            "跑一遍玩具数据，输出应该是 <code>7 4 1 2 1 2 1</code> 和 <code>2</code>。")]),
    ],
    [P("<b>题型特征</b>：题面出现「子树大小」「删掉某个点之后的连通块」「重心」，"
       "或者「以每个点为根」——前者一次 DFS，后者换根再来一遍。"),
     P("<b>复杂度</b>：一次 DFS <code>O(n)</code>，空间 <code>O(n)</code>。重心最多两个，"
       "这组数据保证唯一（判 <code>&lt;</code> 而不是 <code>≤</code> 就会输出编号最小的那个）。"),
     L(["求 <code>size</code> 的循环一定从 <code>order</code> 的末尾开始，从 1 开始就变成自顶向下，<code>size</code> 还没算完。",
        "<code>n − sz[u]</code> 别写成 <code>n − sz[par[u]]</code>：前者是「去掉 u 这棵子树」，后者是把父亲的子树又减了一遍。",
        "多组数据要重新构建 <code>vector</code>，<code>sz</code> 也要重新 <code>assign(n+1, 1)</code>。",
        "重心的判据是「最大块 <code>≤ n/2</code>」，不是「子树大小最大」——两者完全不同。"])],
    cover="覆盖：子树大小 / 迭代 DFS / 重心 / n−size[u]",
    tags=["模型：子树大小", "一次 DFS + 换根视角", "坑：递归爆栈 / n−size[u]"],
    think=[
        ("为什么重心最多只有两个？",
         "<b>结论</b>：删掉重心后每块 <code>≤ n/2</code>，如果两个点都满足，它们必然相邻，"
         "而且各自那一侧的大小都正好是 <code>n/2</code>（<code>n</code> 为偶数）。"
         "<b>理由</b>：重心沿一条边移动时，「最大块」的大小是单调变化的，所以最优只可能出现在一个位置或相邻两个位置。"
         "<b>常见错路</b>：以为重心就是「子树大小最大的点」或者「深度中点」；"
         "链 <code>1-2-3-4</code> 上重心是 2 和 3，而子树大小最大的是 1。"),
        ("如果题目要求「以每个点为根时的子树大小最大值」，怎么写？",
         "<b>结论</b>：先一次 DFS 求出以 1 为根的 <code>size</code>，再换根："
         "对每个点 <code>u</code>，答案是 <code>max(max 儿子的 size, n − size[u])</code>；"
         "这两个量都在第一次 DFS 里就有，所以<b>不用第二遍扫描</b>。"
         "<b>理由</b>：这个量天生就是「儿子块 + 上面块」的结构，正好是换根要的那两项。"
         "<b>常见错路</b>：老老实实对每个点跑一遍 DFS，<code>O(n²)</code> 直接 TLE。"),
    ],
)

# ---------------------------------------------------------------- 整节
SECTION = LESSON(
    id=73,
    title="树形 DP 与换根：子树信息怎么汇总",
    level="CF1700–2000",
    summary=("树形 DP 的套路是「先算子树的答案，再用子树拼全局」；换根是「把根挪到邻居」，"
             "不是重新 DFS。这一节用四道 1600–1900 的真题，练「该让子树交上来什么」。"),
    minutes=170,
    tags=["树形 DP", "换根", "子树大小", "贪心"],

    intro=[
        P("这一节不教新算法。树形 DP 你肯定写过：<code>dfs</code> 一遍，回来的时候 "
          "<code>size</code> 就出来了。这一节练的是另一件事——<b>该让子树交上来什么</b>。"
          "同样是自底向上，1946C 只交一个 <code>size</code>，1774E 交「子树里最深的必过点」，"
          "1914F 交「还剩几个人没配上」，1856E1 交「一组子集和」。信息定义对了，转移就是两三行；"
          "定义错了，写一整天也绕不出来。"),
        L([
            "<b>信号 1</b>：题面出现「删 <code>k</code> 条边」「每个连通块至少多大」→ 从叶子往上攒，攒够就切（1946C）。",
            "<b>信号 2</b>：出现「每个棋子必须经过某些点」「树上走一圈回根」→ 必走的边走两遍，"
            "再算「谁必须陪谁走」（1774E）。",
            "<b>信号 3</b>：出现「树上配对，两人互不为祖先」→ 在每个点把儿子子树当「不同颜色的堆」合并（1914F）。",
            "<b>信号 4</b>：出现「<code>LCA</code>」「点对」「给点赋排列」→ 把点对的贡献拆到它的 LCA 上，"
            "每个 LCA 独立算（1856E1）。",
            "<b>信号 5</b>：出现「以每个点为根」「每个点作为起点」→ 换根，别跑 <code>n</code> 遍 DFS。",
        ]),
        P("四道题串起来看，骨架一模一样：<b>选根 → 定义只依赖子树的信息 → 从儿子合并 → "
          "在合并的地方取最优</b>。差别只在「信息是什么」和「怎么合并」。所以这一节看一道题不够，"
          "要四道一起看，才能分清哪部分是模板、哪部分是题目的个性。"),
        P("最后提醒一句：树形 DP 翻车基本不是想不出转移，而是想出来了却写成 <code>O(n²)</code>——"
          "在节点上把所有儿子两两配对、或者每个儿子都扫一遍整个数组。写完先数「每条边被处理了几次」，"
          "比算渐进表达式更靠谱。"),
    ],

    derives=DERIVES,
    walk=WALK,
    problems=PROBLEMS,

    warn=[
        "递归 DFS 的深度等于树高：<code>n=2×10⁵</code> 的一条链，递归深度就是 <code>2×10⁵</code>，"
        "评测机上很容易 RE（本地栈大，常常侥幸过）。统统一律改成「栈 + <code>order</code> + 倒着扫」。",
        "多组数据忘清：<code>t</code> 能到 <code>10⁴</code>，邻接表、<code>sz</code>、<code>f</code>、"
        "<code>rem</code> 都要每组重建；用全局数组的写法最容易在这里出问题。",
        "树形 DP 写成 <code>O(n²)</code>：在节点上遍历所有「儿子对」，或者对每个儿子把长度为 "
        "<code>n</code> 的数组扫一遍。正确写法是「每个儿子 O(1)」或「每个儿子 O(n/64)」。",
        "换根时对 <code>max</code> 直接做减法：<code>max</code> 不可逆，要记最大值和次大值；"
        "写成 <code>max - ...</code> 得到的东西没有任何意义。",
        "「自己算不算」这类 off-by-one：1946C 是 <code>cnt ≥ k+1</code>（删 k 条边得 k+1 块），"
        "1914F 要给 <code>u</code> 自己 <code>+1</code>（它永远配不掉），"
        "1856E1 的 <code>total</code> 是 <code>sz[w]−1</code>（<code>w</code> 不能当 <code>u</code> 或 <code>v</code>）。"
        "三处都是同一个毛病：忘了把当前节点自己算进去、或者忘了把它刨出去。",
    ],

    math=MATH(
        "树上合并的复杂度：每条边一次，还是每个点一次",
        [P("树形 DP 的复杂度几乎总是「<code>Σ_每个点 处理儿子的代价</code>」。"
           "如果每个儿子是 <code>O(1)</code>，加起来就是 <code>n−1</code> 次合并，"
           "也就是 <code>O(n)</code>；如果每个儿子要动一个和「子树大小」相关的数组，总复杂度里就会冒出 "
           "<code>n²</code> 或 <code>n²/64</code>。"),
         T(["合并的写法", "每个儿子的代价", "总计", "本节的题"], [
             ["子树大小相加", "O(1)", "O(n)", "1946C"],
             ["传「最深的必过点」", "O(1)", "O(n)", "1774E"],
             ["多堆配剩点", "O(1)", "O(n)", "1914F"],
             ["子集和（bitset）", "O(n/64)", "O(n²/64)", "1856E1"],
             ["对每个儿子扫整棵子树", "O(n)", "O(n²)", "❌ 典型 TLE 写法"],
         ]),
         P("数字感受一下：<code>n=2×10⁵</code> 时，<code>O(n)</code> 是 <code>2×10⁵</code> 次操作，"
           "<code>O(n²)</code> 是 <code>4×10¹⁰</code> 次——差 20 万倍，不是「常数大一点」。"
           "1856E1 的 <code>n=5000</code> 时 <code>n²/64 ≈ 39 万</code>，所以 bitset 版本轻松过，"
           "而 <code>bool</code> 数组的 <code>O(n²)</code> 背包就很勉强。"),
         P("答案上界也顺手记一下：1914F 的答案 <code>≤ n/2 = 10⁵</code>；"
           "1774E 的答案 <code>≤ 4(n−1) = 8×10⁵</code>；"
           "1856E1 每个点的贡献 <code>≤ (sz/2)²</code>，总和在 <code>10⁷</code> 量级。"
           "这几个 <code>int</code> 都装得下，但开 <code>long long</code> 不亏——省下的那几个字节，"
           "不值一次 WA。"),
         P("还有一个常用的量：<code>Σ_u sz[u]</code> 等于「所有点的深度之和 + n」。"
           "在链上是 <code>O(n²)</code>，在随机树上是 <code>O(n log n)</code>，在菊花上是 <code>O(n)</code>。"
           "这解释了为什么「对每个点扫一遍子树」在链上必炸、在菊花上却看不出来——"
           "如果你只拿随机树测，很容易漏掉这个坑。")],
    ),

    reproduce=[
        "把落地卡的程序敲一遍，跑玩具数据，确认输出 <code>7 4 1 2 1 2 1</code> 和 <code>2</code>；"
        "然后把重心那一段改成输出「删掉每个点之后最大连通块的大小」，七个点的答案应该是 "
        "<code>4 3 4 5 4 4 5</code>。",
        "1946C：拿 <code>n=6</code> 的链 <code>1-2-3-4-5-6</code>，把 <code>k</code> 从 1 跑到 5，"
        "答案应该是 <code>3, 2, 1, 1, 1</code>；再想想为什么 <code>k=3</code> 也是 1"
        "（<code>6</code> 个点要切成 4 块，每块至少 2 就需要 8 个点，不够了）。",
        "1914F：自己造一组 <code>n=7</code>、父亲是 <code>1 2 2 1 5 6</code> 的数据"
        "（树是 <code>1-2,2-3,2-4,1-5,5-6,6-7</code>），正确答案是 3："
        "<code>(3,5)、(4,6)、(2,7)</code>。如果你的程序输出 2，说明你把「能吸收几个」写成了儿子剩点数 "
        "<code>rem[v]</code>，而不是子树大小 <code>f[v]</code>。",
        "1856E1：把 <code>bitset</code> 换成 <code>bool dp[5005]</code> 的普通背包，在一条 5000 点的链和"
        "一棵 5000 个叶子的菊花上各跑一次，看时间差；再把 <code>bitset</code> 的大小改成 100，"
        "看会不会 WA（会被截断）。",
    ],

    think=[
        ("1946C 的 <code>check</code> 为什么判 <code>cnt ≥ k+1</code>，而不是 <code>cnt == k+1</code>？",
         "<b>结论</b>：因为我们只需要「存在一种恰好删 <code>k</code> 条边的方案」，多切出来的块可以合并。"
         "<b>理由</b>：少切一刀就是把两块连起来，合起来的块比原来任何一块都大，"
         "仍然满足 <code>≥ x</code>；所以只要切得出 <code>≥ k+1</code> 块，就一定能凑出恰好 "
         "<code>k+1</code> 块。<b>常见错路</b>：判 <code>==</code>，在能切更多的时候误判成不可行，"
         "二分答案整体偏小（样例第 1 组会输出 1 而不是 2）。"),
        ("1914F 里为什么用 <code>f[c]</code>（子树大小）当「能吸收几个」，而不是 <code>g[c]</code>（剩点数）？",
         "<b>结论</b>：因为其他子树里已经配好的对，随时可以拆开重配。"
         "<b>理由</b>：拆掉一对（2 个点）去吸收 2 个外来点，配对总数不变；"
         "只有「吸收不满两个」时才亏一对——而这个权衡恰好被转移里的 <code>max</code> 表达了。"
         "用 <code>g[c]</code> 等于提前把「可以拆对」这个可能性锁死。"
         "<b>常见错路</b>：写 <code>g[c] − (S − g[c])</code> 之类的式子；官方样例不一定抓得住，"
         "自己造 <code>1-2,2-3,2-4,1-5,5-6,6-7</code> 这组就会少算一对。"),
        ("1856E1 里每个点的最优为什么可以同时取到？不会互相打架吗？",
         "<b>结论</b>：不会，因为每个子树可以占一段<b>连续</b>的 <code>a</code> 值区间。"
         "<b>理由</b>：在 <code>w</code> 处先排 A 组所有子树（每棵子树内部递归安排），"
         "再放 <code>w</code>，再排 B 组；每个子树只占自己那一段，段与段不重叠，"
         "所以父节点的「分堆」和子节点内部的「分堆」互不干扰。"
         "<b>常见错路</b>：担心「父节点要求这个子树整体在左边，子树内部又要求某些点在最左边」会冲突——"
         "其实不冲突，因为「整体在左边」只约束段的位置，「内部怎么排」约束的是段内的顺序。"),
        ("1774E 里 <code>d=n</code> 和 <code>d=1</code> 分别会发生什么？",
         "<b>结论</b>：<code>d=n</code> 时陪走条件永远不成立（<code>h−d ≤ n−1−n &lt; 0</code>），"
         "退化成「各自必走边数之和 ×2」；<code>d=1</code> 时两只棋子几乎必须贴着走，"
         "陪走路径会把对方的整条路径都覆盖进来，答案接近 <code>2×2×</code>（共同的必走边数）。"
         "<b>理由</b>：陪走的深度是 <code>h−d</code>，<code>d</code> 越小，要陪得越深。"
         "<b>常见错路</b>：以为 <code>d</code> 越小答案越小——正好相反，"
         "<code>d</code> 越小限制越紧，要陪的路越多，步数只会变多。"),
    ],

    refs=[
        "树形 DP 与换根的系统讲解：本课程《算竞教程》第 23 节（树上 DP）与第 24 节（换根与二次扫描）。",
        "Codeforces 题单：<a href=\"https://codeforces.com/problemset?tags=trees\" target=\"_blank\" "
        "rel=\"noopener\">trees</a>、"
        "<a href=\"https://codeforces.com/problemset?tags=dp%2Ctrees\" target=\"_blank\" rel=\"noopener\">"
        "dp + trees</a>。",
    ],
)

