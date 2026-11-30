# -*- coding: utf-8 -*-
"""第 10 节 · 区间贡献：单调栈、双指针与扫描"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

PROBLEMS = []

# ---------------------------------------------------------------- 例题 1 · 1849D
PROBLEMS.append(PROB(
    name="Array Painting",
    pid="1849D",
    rating=1700,
    link="https://codeforces.com/problemset/problem/1849/D",
    statement=[
        P("给一个长度为 <code>n</code> 的数组，每个元素是 <code>0</code>、<code>1</code> 或 <code>2</code>。"
          "一开始所有位置都是<b>蓝色</b>，目标是把它们全部变成红色。允许两种操作："),
        L(["<b>花 1 金币</b>：任选一个蓝色位置，直接把它涂红，不管它的值是多少；",
           "<b>免费扩散</b>：选一个<b>红色且值不为 0</b> 的位置 <code>i</code>，把 <code>a_i</code> 减 1，"
           "再把它<b>相邻</b>的某一个蓝色位置涂红。"]),
        P("注意扩散消耗的是「发动扩散的那个红格子」的值：值为 1 的红格子只能再拉一个人，值为 2 的能拉两个，"
          "值为 0 的红格子谁也拉不动。被拉进来的新格子<b>保留自己的值</b>，所以它可以继续往更远处拉人。"
          "问把所有位置都涂红，最少要花多少金币。"),
        P("<b>输入</b>：第一行 <code>n</code>（<code>1≤n≤2×10⁵</code>）；第二行 <code>n</code> 个整数，"
          "每个是 <code>0</code>、<code>1</code> 或 <code>2</code>。"),
        P("<b>输出</b>：一个整数，最少金币数。"),
    ],
    sample_in="3\n0 2 0",
    sample_out="1",
    sample_note=("另外两组样例：输入 <code>4 / 0 0 1 1</code> 输出 <code>2</code>；"
                 "输入 <code>7 / 0 1 0 0 1 0 2</code> 输出 <code>4</code>。"),
    hint=[
        "把「花金币的位置」看成树根，把「谁把谁拉红」看成父子关系：每个位置最多有左右两个孩子，"
        "而它的孩子数不能超过它的值。于是问题变成「用最少的根覆盖整条链」。",
        "0 谁都拉不动，所以被一个金币负责的那一段，<b>中间</b>不能有 0。再想想：一段「中间没有 0」的区间，"
        "什么时候能靠一个金币全部吃下？",
    ],
    idea=[
        P("<b>第一步：把过程翻译成一棵树。</b>每个位置最后总要被某一次操作涂红。如果它是被金币涂红的，"
          "就叫它<b>根</b>；如果它是被别人拉红的，那拉它的那个人就是它的<b>父亲</b>。"
          "一个位置只会被涂红一次，所以每个点最多一个父亲——这确实是一片森林，森林里每棵树恰好对应一枚金币。"),
        P("<b>第二步：约束是什么。</b>位置 <code>i</code> 有左右两个邻居，所以它最多有两个孩子；"
          "而它每拉一个孩子就要把值减 1，所以孩子数 <code>≤ a_i</code>。合起来："
          "<code>a_i=0</code> 不能有孩子，<code>a_i=1</code> 最多一个孩子，<code>a_i=2</code> 最多两个。"
          "反过来，只要树长成这个形状，就一定能按「从根往下」的顺序把它拉完——因为每个点的父亲在它之前变红，"
          "拉它的时候父亲还有剩余的值。"),
        P("<b>第三步：一棵树覆盖的是一段连续区间，而且内部不能有 0。</b>树是连通的，落在一条链上就是一段区间。"
          "如果区间内部有个 0，它必须有一个孩子（因为它不是两端），但 0 不能有孩子——矛盾。"
          "所以：<b>除了两个端点，区间内部全是 1 或 2</b>。"),
        P("<b>第四步：这样的区间什么时候能用一个金币吃下？</b>取区间里的某一个点当根：如果根在中间，"
          "它要同时往左往右两个方向发人，所以需要 <code>a=2</code>；如果根就在端点，只有一个方向，"
          "需要 <code>a≥1</code>。内部那些点只需要「一个方向进、一个方向出」或者「只进不出」，"
          "<code>a≥1</code> 就够了。所以判据是：<b>区间内部全非零，且端点是 1/2，或者内部有 2</b>。"),
        P("<b>第五步：压缩成段。</b>把数组切成「非零段」和「零段」交替的样子。每个非零段自己至少要一枚金币"
          "（它得有个根）；每个 0 默认也要一枚（自己花钱）。但一个非零段可以「捎带」它旁边紧挨着的 0："
          "因为 0 段里的 0 只有紧贴着非零段的<b>那一个</b>能被拉到，更里面的 0 左右都是 0，只能自己花钱。"),
        P("<b>第六步：能捎带几个？</b>非零段如果含 2，可以同时吃掉左右各一个 0（拿那个 2 当根，两个方向各发一次）；"
          "如果全是 1，就只能吃一边——把根放在<b>这一段的另一头</b>，链一路推过来，最后一个 1 顺手把 0 带走，"
          "每个点都只花掉自己唯一的那个名额。再看零段：长度 <code>≥2</code> 时，"
          "最左的 0 归左边的非零段、最右的 0 归右边的非零段，两件事互不干扰；长度 <code>=1</code> 时，"
          "这唯一的 0 只能被左边或右边<b>其中一边</b>吃掉。于是从左往右扫：零段先找左边借，左边没额度了再找右边。"
          "为什么左边优先？因为左边非零段的另一个方向已经处理完了，它的额度留着也没用；"
          "而右边非零段的额度可能还得留给它右边那个零段。"),
        P("最后：<b>答案 = 非零段数 + 零的个数 − 成功省掉的个数</b>。每个零段先按「一个零一枚」记账，"
          "每成功捎带一个就减一。复杂度 <code>O(n)</code>，一遍扫描。"),
    ],
    diagram=DIAG(
        "rangebars",
        cap="样例 3：a = [0,1,0,0,1,0,2]，四个金币各自负责一段，正好 4 枚",
        n=7,
        items=[
            ("① 2 号起头（值 1）", 1, 2, "涂 1、2"),
            ("② 3 号自己花钱", 3, 3, "涂 3"),
            ("③ 5 号起头（值 1）", 4, 5, "涂 4、5"),
            ("④ 7 号起头（值 2）", 6, 7, "涂 6、7"),
        ],
        note="2 号（值 1）花一枚金币，顺手把 1 号拉红；5 号（值 1）同理带走 4 号；"
             "7 号（值 2）花一枚，把 6 号拉红，另一边没邻居，额度浪费掉也没关系。"
             "3 号本身就是 0：左邻 2 号那唯一的一次机会已经用去拉 1 号了，右邻 4 号也是 0、拉不动它，"
             "所以它只能自己花一枚，一共 4 枚，和样例输出一致。",
    ),
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    vector<int> bud;              // 每个非零段的「捎带额度」：段里有 2 就是 2，否则 1
    vector<int> zlen, zl, zr;     // 每个零段：长度、左边非零段编号、右边非零段编号
    long long ans = 0;
    int i = 0, lastNonzero = -1, pendingZero = -1;

    while (i < n) {
        if (a[i] == 0) {                       // 一段连续的 0
            int j = i, len = 0;
            while (j < n && a[j] == 0) { ++j; ++len; }
            zlen.push_back(len);
            zl.push_back(lastNonzero);         // 紧挨在左边的非零段（可能不存在）
            zr.push_back(-1);                  // 右边等下一段非零来填
            pendingZero = (int)zlen.size() - 1;
            i = j;
        } else {                                // 一段连续的非零
            int j = i;
            bool hasTwo = false;
            while (j < n && a[j] != 0) {
                if (a[j] == 2) hasTwo = true;
                ++j;
            }
            bud.push_back(hasTwo ? 2 : 1);
            lastNonzero = (int)bud.size() - 1;
            ++ans;                              // 这一段必须有根，花一枚金币
            if (pendingZero >= 0) {             // 刚才那个零段的右邻就是它
                zr[pendingZero] = lastNonzero;
                pendingZero = -1;
            }
            i = j;
        }
    }

    for (int k = 0; k < (int)zlen.size(); ++k) {
        ans += zlen[k];                         // 每个 0 先按一枚记账
        int L = zl[k], R = zr[k];
        if (zlen[k] == 1) {                     // 只有一个 0：左右只能挑一边
            if (L >= 0 && bud[L] > 0) { --bud[L]; --ans; }
            else if (R >= 0 && bud[R] > 0) { --bud[R]; --ans; }
        } else {                                // 两头的 0 各找各的邻居
            if (L >= 0 && bud[L] > 0) { --bud[L]; --ans; }
            if (R >= 0 && bud[R] > 0) { --bud[R]; --ans; }
        }
    }

    cout << ans << "\n";
    return 0;
}''',
    explain=[
        ("while (j < n && a[j] != 0) { if (a[j] == 2) hasTwo = true; ++j; }",
         "把一个非零段压成「有没有 2」这一个布尔值：这段能捎带两边还是一边，全看它。"),
        ("bud.push_back(hasTwo ? 2 : 1);",
         "额度 2 表示左右各能拉一个 0；额度 1 表示只能拉一边。段里的 1 再多，也还是一个名额。"),
        ("++ans;",
         "每个非零段都得有一枚金币当根——它不会凭空变红。漏了这一行，答案会偏小。"),
        ("if (zlen[k] == 1) { ... } else { ... }",
         "长度 1 的零段只有一份名额，左右只能二选一（写成两个独立 if 就会把同一个 0 数两次）；"
         "长度 ≥2 时，最左和最右的 0 分属两个邻段，互不冲突。"),
        ("if (L >= 0 && bud[L] > 0) { --bud[L]; --ans; } else if (R >= 0 && bud[R] > 0)",
         "先向左边借：左边非零段的另一个方向已经处理完，额度留着没用；右边的额度可能还要给它右边那个零段。"),
        ("ans += zlen[k];",
         "零段先按「每个 0 一枚」记账，后面每捎带成功一个就减一。这样即使一个都捎带不了，答案也是对的。"),
    ],
    pitfalls=[
        "每个 0 都老老实实算一枚金币：样例 1 <code>[0,2,0]</code> 会输出 3 而不是 1。",
        "把「没有 2 的非零段」当成能捎带两边，或者以为长度 <code>≥2</code> 的零段两端能被<b>同一个</b>非零段"
        "同时带走：这两种都会让答案偏小（样例 2 <code>[0,0,1,1]</code> 会输出 1 而不是 2）。",
        "只数零段、忘了非零段自己也要一枚金币：全 1 的数组会输出 0。",
        "长度为 1 的零段两边都扣额度（两个 <code>if</code> 而不是 <code>if / else if</code>）："
        "同一个 0 被省了两次，答案偏小。",
    ],
))

# ---------------------------------------------------------------- 例题 2 · 1779D
PROBLEMS.append(PROB(
    name="Boris and His Amazing Haircut",
    pid="1779D",
    rating=1700,
    link="https://codeforces.com/problemset/problem/1779/D",
    statement=[
        P("Boris 的头发用长度为 <code>n</code> 的数组 <code>a</code> 描述，<code>a_i</code> 是第 <code>i</code> "
          "个位置的高度；他想要的发型是数组 <code>b</code>。理发师有 <code>m</code> 把剃刀，"
          "第 <code>j</code> 把的大小是 <code>x_j</code>，<b>每把最多用一次</b>（大小相同的算不同的两把）。"),
        P("一次操作：选一把还没用过的、大小为 <code>x</code> 的剃刀，再选一段区间 <code>[l,r]</code>，"
          "把这段里每个位置都变成 <code>min(a_i, x)</code>。操作可以做任意多次，也可以不用完所有剃刀。"),
        P("问：能不能把 <code>a</code> 变成 <code>b</code>。"),
        P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤2×10⁴</code>）组数据。每组：<code>n</code>"
          "（<code>3≤n≤2×10⁵</code>）；一行 <code>a_1…a_n</code>；一行 <code>b_1…b_n</code>；"
          "<code>m</code>（<code>1≤m≤2×10⁵</code>）；一行 <code>x_1…x_m</code>。所有 <code>a_i,b_i,x_i</code> "
          "都在 <code>[1,10⁹]</code>。保证所有组的 <code>n</code> 之和、<code>m</code> 之和都不超过 "
          "<code>2×10⁵</code>。"),
        P("<b>输出</b>：每组一行 <code>YES</code> 或 <code>NO</code>（大小写都行）。"),
    ],
    sample_in=("7\n3\n3 3 3\n2 1 2\n2\n1 2\n6\n3 4 4 6 3 4\n3 1 2 3 2 3\n3\n3 2 3\n"
               "10\n1 2 3 4 5 6 7 8 9 10\n1 2 3 4 5 6 7 8 9 10\n10\n1 2 3 4 5 6 7 8 9 10\n"
               "3\n1 1 1\n1 1 2\n12\n4 2 4 3 1 5 6 3 5 6 2 1\n"
               "13\n7 9 4 5 3 3 3 6 8 10 3 2 5\n5 3 1 5 3 2 2 5 8 5 1 1 5\n"
               "8\n1 5 3 5 4 2 3 1\n"
               "13\n7 9 4 5 3 3 3 6 8 10 3 2 5\n5 3 1 5 3 2 2 5 8 5 1 1 5\n"
               "7\n1 5 3 4 2 3 1\n"
               "3\n19747843 2736467 938578397\n2039844 2039844 2039844\n1\n2039844"),
    sample_out="YES\nNO\nYES\nNO\nYES\nNO\nYES",
    hint=[
        "剃刀只能把数变小，所以 <code>b_i &gt; a_i</code> 直接无解。再看 <code>b_i &lt; a_i</code> 的位置："
        "它必须被一把大小<b>恰好等于</b> <code>b_i</code> 的剃刀扫到——大了留下残值，小了削过头。",
        "一把大小 <code>x</code> 的剃刀，能一次盖住的区间必须满足「区间里每个 <code>b_j ≤ x</code>」，"
        "否则会把那个位置削到 <code>x</code> 以下。所以 <code>b_j &gt; x</code> 的位置是一堵墙。"
        "从左往右扫，用单调栈维护「已经数过的、还能往右延伸的剃刀高度」。",
    ],
    idea=[
        P("<b>第一步：每个位置要什么。</b>对位置 <code>i</code>，最终要变成 <code>b_i</code>，"
          "而一次大小 <code>x</code> 的裁剪只会把它变成 <code>min(a_i, x)</code>。分三种情况："),
        L(["<code>b_i &gt; a_i</code>：剃刀只会变小，永远到不了，直接 <code>NO</code>；",
           "<code>b_i = a_i</code>：这个位置可以不被任何剃刀碰到，也不用管；",
           "<code>b_i &lt; a_i</code>：必须至少有一把剃刀扫过它，而且那把的大小必须<b>恰好</b>是 "
           "<code>b_i</code>——大了变成 <code>x &gt; b_i</code>，小了变成 <code>x &lt; b_i</code>，都不对。"]),
        P("<b>第二步：一把剃刀能盖多长。</b>大小 <code>x</code> 的剃刀扫过区间 <code>[l,r]</code> 之后，"
          "区间里每个位置都变成 <code>min(a_j, x)</code>。要保证这不会把某个位置削得比目标还低，"
          "就必须有 <code>b_j ≤ x</code>（因为 <code>a_j ≥ b_j</code>，所以 <code>min(a_j,x) ≥ b_j</code> 正好等价于 "
          "<code>b_j ≤ x</code>）。反过来说，<b>只要区间里所有 <code>b_j ≤ x</code>，这一刀就是安全的</b>："
          "本来要变成 <code>b_j</code> 的位置，要么被别的剃刀精确削到，要么本来就 <code>a_j = b_j</code>。"),
        P("<b>第三步：墙。</b>于是 <code>b_j &gt; x</code> 的位置就成了这堵墙：大小 <code>x</code> 的剃刀"
          "跨不过它。而「两个都要 <code>b_i = x</code> 的位置能否共用一把 <code>x</code>」的判据就是"
          "<b>中间有没有 <code>b_j &gt; x</code></b>。"),
        P("<b>第四步：从左往右扫。</b>维护一个栈，栈里存「已经数过、而且还能盖到当前位置的剃刀大小」，"
          "从栈底到栈顶<b>严格递减</b>。扫到 <code>i</code> 时，先把所有小于 <code>b_i</code> 的栈顶弹掉"
          "——它们跨不过 <code>i</code> 这堵墙（<code>b_i</code> 比它们大，用它们剪会把 <code>i</code> 削过头），"
          "以后也不可能再用。"),
        P("弹完之后，栈顶就是「还能用的最大…不，是最小的那把」。如果 <code>a_i &gt; b_i</code>，"
          "说明这个位置必须被恰好 <code>b_i</code> 的剃刀扫过：<b>栈顶正好等于 <code>b_i</code>，就说明有一把还能延过来，"
          "不用新买</b>；否则（栈空或者栈顶大于 <code>b_i</code>）就得再消耗一把大小为 <code>b_i</code> 的剃刀，"
          "把它记进 <code>need</code> 并压栈。"),
        P("<b>为什么栈顶大于 <code>b_i</code> 时不能说「以前数过一把 b_i」？</b>因为栈是严格递减的，"
          "比栈顶更深的只会更大，所以栈里根本不存在 <code>b_i</code>。这也是「严格递减」这个不变式的作用："
          "它让「栈顶是不是 <code>b_i</code>」这一句判断就够了，不用去栈里翻。"),
        P("<b>第五步：注意 <code>a_i = b_i</code> 的位置也要弹栈。</b>它自己不需要被剪，但它照样是一堵"
          "「<code>b_i</code> 这么高的墙」：比它小的剃刀跨不过去。忘了弹，就会把左边的小剃刀错误地延到右边，"
          "答案偏 YES。"),
        P("最后按高度汇总：<code>need[v]</code> 是大小 <code>v</code> 的剃刀至少要用几把，"
          "<code>have[v]</code> 是库存。任何一个高度 <code>need[v] &gt; have[v]</code> 就 <code>NO</code>。"
          "复杂度 <code>O(n log n)</code>（<code>map</code> 的代价），<code>n</code> 到 <code>2×10⁵</code> 完全够。"),
    ],
    diagram=DIAG(
        "array",
        cap="样例第 2 组：a = [3,4,4,6,3,4]，b = [3,1,2,3,2,3]，高亮的是「必须新买一把」的位置",
        cells=["3", "1", "2", "3", "2", "3"],
        idx=True,
        hl=[1, 2, 3, 4],
        marks={1: "新1", 2: "新2", 3: "新3", 4: "又一把2"},
        note="图上格子下标是 0 起，按题面的 1 起说：第 1 位 a=b，不用剪；第 2 位要剪到 1，"
             "而一把大小为 1 的剃刀都没有 —— 光这一条就已经 NO 了。另外第 3、5 位都要 2，得两把"
             "（中间第 4 位要求 3，比 2 大，是一堵墙，跨不过去），库存里却只有一把 2；"
             "第 4、6 位要 3，共用一把就够，那边倒是富余。",
    ),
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
        vector<long long> a(n), b(n);
        for (int i = 0; i < n; ++i) cin >> a[i];
        for (int i = 0; i < n; ++i) cin >> b[i];
        int m;
        cin >> m;
        map<long long, int> have;              // 每种大小的库存
        for (int i = 0; i < m; ++i) {
            long long x;
            cin >> x;
            ++have[x];
        }

        bool ok = true;
        map<long long, int> need;              // 每种大小至少要用几把
        vector<long long> st;                  // 从栈底到栈顶严格递减

        for (int i = 0; i < n; ++i) {
            if (b[i] > a[i]) { ok = false; break; }          // 只会变小，够不着
            while (!st.empty() && st.back() < b[i]) st.pop_back();  // 比 b[i] 小的跨不过这堵墙
            if (a[i] > b[i]) {                               // 这一位必须被「恰好 b[i]」削一次
                if (st.empty() || st.back() != b[i]) {       // 栈顶不是 b[i]：没有可用的，得新买
                    ++need[b[i]];
                    st.push_back(b[i]);
                }
            }
        }

        if (ok) {
            for (auto &kv : need)
                if (have[kv.first] < kv.second) { ok = false; break; }
        }
        cout << (ok ? "YES" : "NO") << "\n";
    }
    return 0;
}''',
    explain=[
        ("if (b[i] > a[i]) { ok = false; break; }",
         "剃刀只取 min，数组元素只会变小，目标比现在还高就永远达不到。"),
        ("while (!st.empty() && st.back() < b[i]) st.pop_back();",
         "栈里存的是「已经数过、还能延伸到当前位置的剃刀大小」。比 b[i] 小的那把跨不过 i："
         "用它剪 i 会把 i 削到 b[i] 以下，从此外面再也用不上它。"),
        ("if (a[i] > b[i]) { if (st.empty() || st.back() != b[i]) ... }",
         "只有 a_i &gt; b_i 的位置必须被剪，而且必须被恰好 b_i 的剃刀剪。栈顶正好是 b_i，说明有一把能延过来。"),
        ("st.empty() || st.back() != b[i]",
         "栈严格递减，栈顶 &gt; b_i 就说明栈里（更深处的只会更大）根本没有 b_i，只能新买一把。"),
        ("st.push_back(b[i]);",
         "新买的这把从 i 开始，以后还能往右延伸，所以压栈；注意 a_i == b_i 时不要压（那把并不存在）。"),
        ("if (have[kv.first] < kv.second)",
         "按高度分别对库存：每把剃刀只能用一次，不能借，也不能拿大的顶小的。"),
    ],
    pitfalls=[
        "只在 <code>a_i &gt; b_i</code> 时才弹栈：<code>a_i = b_i</code> 的位置不需要剪，但它照样是一堵"
        "<code>b_i</code> 高的墙，不弹就会把左边的小剃刀错误地延到右边。",
        "把弹栈条件写成 <code>st.back() &lt;= b[i]</code>：等于的时候不该弹（大小正好等于 <code>b_i</code> 的剃刀"
        "是可以剪 <code>b_i</code> 的），弹了就白多数一把。",
        "<code>a_i = b_i</code> 时也把 <code>b_i</code> 压栈：这等于凭空多出一把不存在的剃刀，后面会误判成「有得用」。",
        "库存查表时忘了 <code>have</code> 里可能没有这个高度：<code>map</code> 默认值 0 正好表示「没有」，"
        "但如果你用数组存、下标越界就炸了。",
    ],
))

# ---------------------------------------------------------------- 例题 3 · 1744F
PROBLEMS.append(PROB(
    name="MEX vs MED",
    pid="1744F",
    rating=2000,
    link="https://codeforces.com/problemset/problem/1744/F",
    statement=[
        P("给一个长度为 <code>n</code> 的排列 <code>p</code>（<code>0,1,…,n−1</code> 各出现一次）。"
          "定义两个量："),
        L(["<code>mex(S)</code>：最小的<b>不在</b> <code>S</code> 里的非负整数。"
           "比如 <code>mex{0,1,2,3}=4</code>、<code>mex{0,4,1,3}=2</code>、<code>mex{5,4,0,1,2}=3</code>。",
           "<code>med(S)</code>：把 <code>S</code> 排序后，位于第 <code>⌊(|S|+1)/2⌋</code> 个位置的元素"
           "（位置从 1 开始编号）。也就是<b>下中位数</b>：<code>|S|</code> 是偶数时取中间偏小的那个。"
           "比如 <code>med{0,1,2,3}=1</code>、<code>med{0,4,1,3}=1</code>、<code>med{5,4,0,1,2}=2</code>。"]),
        P("数一数有多少个子段 <code>[l,r]</code> 满足 "
          "<code>mex(p_l,…,p_r) &gt; med(p_l,…,p_r)</code>。"),
        P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）组数据。每组第一行 <code>n</code>"
          "（<code>1≤n≤2×10⁵</code>），第二行 <code>n</code> 个整数是排列 <code>p</code>。"
          "保证所有组的 <code>n</code> 之和 <code>≤2×10⁵</code>。"),
        P("<b>输出</b>：每组一行，满足条件的子段个数。"),
    ],
    sample_in=("8\n1\n0\n2\n1 0\n3\n1 0 2\n4\n0 2 1 3\n5\n3 1 0 2 4\n6\n2 0 4 1 3 5\n"
               "8\n3 7 2 6 0 1 5 4\n4\n2 0 1 3"),
    sample_out="1\n2\n4\n4\n8\n8\n15\n6",
    hint=[
        "别从区间出发，从 <code>mex</code> 出发：固定 <code>mex = m</code>，那么区间必须包含 "
        "<code>0…m−1</code> 全部、且不含 <code>m</code>。",
        "在这种区间里，小于 <code>m</code> 的数恰好就是 <code>0…m−1</code> 这 <code>m</code> 个，"
        "所以「<code>med &lt; m</code>」只跟区间长度有关——把它算出来。",
    ],
    idea=[
        P("<b>第一步：枚举 mex，而不是枚举区间。</b>一个子段的 mex 取值只有 <code>0…n</code>，"
          "而 <code>mex = m</code> 的含义非常干脆：<b>包含 <code>0,1,…,m−1</code> 全部，且不包含 <code>m</code></b>。"
          "于是所有子段按 mex 被分成了不重不漏的 <code>n+1</code> 类，我们只需要对每个 <code>m</code> 数一类。"),
        P("<b>第二步：把 med 的条件翻译成「长度」。</b>设区间长度是 <code>L</code>，"
          "则 <code>med</code> 是排序后第 <code>k=⌊(L+1)/2⌋</code> 个元素。"
          "因为区间里一定含 <code>0…m−1</code> 这 <code>m</code> 个数，而其余的数都 <code>&gt; m</code>"
          "（不可能等于 <code>m</code>，因为 mex 是 <code>m</code>），所以「第 <code>k</code> 个元素 "
          "<code>&lt; m</code>」当且仅当 <code>k ≤ m</code>——因为比 <code>m</code> 小的数正好只有这 <code>m</code> 个。"),
        P("<b>第三步：解不等式。</b><code>k = ⌊(L+1)/2⌋ ≤ m</code>。代进去："
          "<code>L=2m</code> 时 <code>k=m</code> 成立；<code>L=2m+1</code> 时 <code>k=m+1</code> 不成立。"
          "所以条件是<b>长度 <code>L ≤ 2m</code></b>。这一步把「中位数」这个看起来很麻烦的东西，"
          "变成了一个关于长度的上界——整题的关键就在这里。"),
        P("<b>第四步：窗口。</b>令 <code>[L_m, R_m]</code> 是「包含 <code>0…m−1</code>」的<b>最短</b>区间，"
          "也就是这些数的位置的最小值和最大值。任何 mex 为 <code>m</code> 的区间都必须包含它。"
          "而 <code>m</code> 增大时，这个窗口只会往两边扩，所以可以从 <code>m=1</code> 开始一路维护下去，"
          "不用每次重算。"),
        P("<b>第五步：数区间。</b>设窗口长度 <code>w = R−L+1</code>，还能往外「借」的格子数是 "
          "<code>D = 2m − w</code>（长度上限减去窗口本身）。左边能借 <code>x</code> 个（<code>0≤x≤L−1</code>，"
          "因为位置从 1 开始），右边能借 <code>y</code> 个（<code>0≤y≤n−R</code>），要求 <code>x+y ≤ D</code>。"
          "这就是一个二维计数，用等差数列能 O(1) 算完。"),
        P("<b>第六步：扣掉包含 m 的。</b>窗口本身不含 <code>m</code>（因为窗口只覆盖 <code>0…m−1</code>），"
          "但往两边借的时候可能会把 <code>pos[m]</code> 圈进来，那样 mex 就变成 <code>&gt; m</code> 了。"
          "如果 <code>pos[m]</code> 落在窗口里，这一整类的答案直接是 0；如果它在窗口左边，"
          "那么「向左借 <code>x ≥ L−pos[m]</code>」的方案全部非法，把下界抬高再减掉；右边对称。"),
        P("复杂度：<code>m</code> 从 1 扫到 <code>n</code>，每一步都是常数次加减乘除，总共 <code>O(n)</code>。"
          "答案最大是「全部子段数」<code>n(n+1)/2</code>，<code>n=2×10⁵</code> 时 <code>2×10¹⁰</code>，"
          "必须 <code>long long</code>。"),
        P("<b>第七步：拿样例第 3 组对一遍。</b><code>p = [1,0,2]</code>，答案 4。按算法走："
          "<code>m=1</code>，窗口是 0 所在的 <code>[2,2]</code>，能借 1 格，不含 1 所在的位置，"
          "于是数出 <code>[2,2]</code>（值 <code>{0}</code>）和 <code>[2,3]</code>（值 <code>{0,2}</code>）两段；"
          "<code>m=2</code>，窗口扩到 <code>[1,2]</code>（值 <code>{1,0}</code>），长度上限 4，"
          "扣掉包含位置 3 的方案后只剩窗口本身一段；<code>m=3</code>，窗口是整个数组，只有一段。"
          "合计 <code>2+1+1=4</code>，和题目注释里点名的四段一模一样。"),
    ],
    diagram=DIAG(
        "rangebars",
        cap="样例第 4 组：p = [0,2,1,3]，满足 mex > med 的 4 个子段，全部从位置 1 开始",
        n=4,
        items=[
            ("[1,1] 值 {0}", 1, 1, "len1 med0 mex1 ✓"),
            ("[1,2] 值 {0,2}", 1, 2, "len2 med0 mex1 ✓"),
            ("[1,3] 值 {0,2,1}", 1, 3, "len3 med1 mex3 ✓"),
            ("[1,4] 值 {0,2,1,3}", 1, 4, "len4 med1 mex4 ✓"),
        ],
        note="看长度这一列：mex=1 的两段长度是 1、2，都 ≤ 2×1；mex=3 的那段长度 3 ≤ 6；"
             "最长的整段 mex=4、长度 4 ≤ 8。另一方向，位置 2 的 {2} 因为 mex=0 直接出局——"
             "「0 不在区间里」时 mex 永远是 0，而 med ≥ 0，不可能严格大于。",
    ),
    code=r'''#include <bits/stdc++.h>
using namespace std;

// f(A,B,D) = #{(x,y) : 0<=x<=A, 0<=y<=B, x+y<=D}
// 左边最多借 A 格、右边最多借 B 格、总共最多借 D 格，问有几种借法
long long cnt2(long long A, long long B, long long D) {
    if (A < 0 || B < 0 || D < 0) return 0;
    long long X = min(A, D);              // x 最多取到 X
    long long s = 0;
    long long k = min(X, D - B - 1);      // x <= k 时 y 能取满 B+1 个
    if (k >= 0) s += (k + 1) * (B + 1);
    long long lo = max(0LL, k + 1);
    if (lo <= X) {                        // 这一段 y 有 D-x+1 个选择
        long long m = X - lo + 1;
        s += m * (D + 1) - (lo + X) * m / 2;
    }
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        cin >> n;
        vector<int> p(n), pos(n);
        for (int i = 0; i < n; ++i) {
            cin >> p[i];
            pos[p[i]] = i;                // 0 下标
        }

        long long ans = 0;
        int L = pos[0], R = pos[0];       // 0..m-1 的最小包含窗口
        for (int m = 1; m <= n; ++m) {    // 枚举 mex = m
            long long w = R - L + 1;
            long long D = 2LL * m - w;    // 长度上限 2m，还能往外借 D 格
            if (D >= 0) {
                long long A = L;          // 左边最多借 L 格（0 下标）
                long long B = n - 1 - R;  // 右边最多借 n-1-R 格
                long long total = cnt2(A, B, D);
                if (m < n) {
                    int q = pos[m];       // 值为 m 的位置：区间含它就不是 mex = m
                    if (q >= L && q <= R) {
                        total = 0;        // 窗口里就有 m，这一类一个都不算
                    } else if (q < L) {
                        total -= cnt2(A - (L - q), B, D - (L - q));
                    } else {
                        total -= cnt2(A, B - (q - R), D - (q - R));
                    }
                }
                ans += total;
            }
            if (m < n) {                  // 为下一轮 m+1 把 m 并进窗口
                L = min(L, pos[m]);
                R = max(R, pos[m]);
            }
        }
        cout << ans << "\n";
    }
    return 0;
}''',
    explain=[
        ("for (int m = 1; m <= n; ++m)",
         "枚举 mex。m=0 不用算：mex=0 意味着区间里没有 0，而 med ≥ 0，不可能 mex &gt; med。"),
        ("long long D = 2LL * m - w;",
         "长度上限是 2m，窗口已经占了 w 格，剩下的 D 格才是可以往两边借的额度。D &lt; 0 说明" 
         "窗口本身已经超长，这一类无解。"),
        ("long long total = cnt2(A, B, D);",
         "先数「包含窗口、总长度 ≤ 2m」的所有区间：左边借 x、右边借 y，x+y ≤ D。"),
        ("if (q >= L && q <= R) total = 0;",
         "pos[m] 就在窗口里，那么任何包含窗口的区间都包含 m，mex 会 &gt; m，这一类整类作废。"),
        ("total -= cnt2(A - (L - q), B, D - (L - q));",
         "pos[m] 在窗口左边：只要向左借到 x ≥ L−q 就会把它圈进来。把 x 的下界抬高 L−q，"
         "等价于把「可借上限 A」和「总额度 D」各减掉 L−q，再数一遍当作非法部分减掉。"),
        ("if (m < n) { L = min(L, pos[m]); R = max(R, pos[m]); }",
         "本轮结束，把值 m 的位置并进窗口，下一轮（mex = m+1）要包含 0..m。最后 m=n 时没有 pos[n]。"),
    ],
    pitfalls=[
        "把 <code>med</code> 当成「上中位数」：长度偶数时取中间偏大的那个，会推出 <code>L ≤ 2m−1</code>，"
        "样例第 3 组会少 1（输出 3 而不是 4）。",
        "忘了扣掉包含 <code>pos[m]</code> 的区间，或者在 <code>pos[m]</code> 落在窗口内部时没把这一类清零："
        "两种情况都会让 mex &gt; m 的段混进 mex = m 的账里。",
        "<code>cnt2</code> 里用 <code>int</code>：<code>m</code> 到 <code>2×10⁵</code> 时 "
        "<code>m*(D+1)</code> 能到 <code>4×10¹⁰</code>。",
        "<code>m = n</code> 时去访问 <code>pos[n]</code>：数组只有 <code>0…n−1</code>，会越界。",
    ],
))

# ---------------------------------------------------------------- 挑战 · 1795E
PROBLEMS.append(PROB(
    name="Explosions?",
    pid="1795E",
    rating=2200,
    link="https://codeforces.com/problemset/problem/1795/E",
    statement=[
        P("一排 <code>n</code> 个格子，第 <code>i</code> 个格子里有一只血量为 <code>h_i</code> 的怪物。"
          "你手上有两种手段："),
        L(["<b>普通法术</b>：花 1 点 MP 造成 1 点伤害，可以施放任意多次，伤害可以任意分配到任意怪物身上"
           "（打到血量 ≤ 0 它就死了）；",
           "<b>爆炸卷轴</b>：只能用一次。你先决定威力 <code>x</code>（花 <code>x</code> 点 MP，就造成 "
           "<code>x</code> 点伤害），再指定一个目标 <code>i</code>。"]),
        P("爆炸的结算过程：目标 <code>i</code> 受到 <code>x</code> 点伤害。如果它<b>当前血量 ≤ x</b>，"
          "它就死了，并且爆炸，对左右相邻格子里<b>还活着的</b>怪物各造成「它死亡时的血量 − 1」点伤害；"
          "如果某一侧那只怪物这次受到的伤害足够杀死它（即它的血量 ≤ 这次伤害），它也会死，并且再以"
          "「它死亡时的血量 − 1」向它的另一侧邻居继续扩散——如此一环一环，直到某一环没能炸死下一个为止。"
          "如果 <code>x</code> 不足以杀死目标，那它只是掉血，什么链都不会发生。"),
        P("因为伤害只传给「相邻且还活着」的怪物，<b>提前用普通法术打死的怪物会把链条截断</b>。"
          "所以你要先花普通法术削血（甚至直接打死一些），再放一次爆炸，让所有活着的怪物都在这条链里死掉。"
          "总花费 = 普通法术造成的总伤害 + 爆炸的 <code>x</code>。求最小总花费。"),
        P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）。每组第一行 <code>n</code>"
          "（<code>1≤n≤3×10⁵</code>），第二行 <code>n</code> 个整数 <code>h_i</code>"
          "（<code>1≤h_i≤10⁶</code>）。保证所有组的 <code>n</code> 之和 <code>≤3×10⁵</code>。"),
        P("<b>输出</b>：每组一行，最小总 MP。"),
    ],
    sample_in="5\n3\n1 1 1\n4\n4 1 2 1\n4\n5 10 15 10\n1\n42\n9\n1 2 3 2 2 2 3 2 1",
    sample_out="3\n6\n15\n42\n12",
    hint=[
        "先只看链条的形状：设爆炸前第 <code>j</code> 只的血量是 <code>H_j</code>。要让它被右边的爆炸炸死，"
        "必须 <code>H_j ≤ H_{j+1} − 1</code>。也就是说——从中心往两边，血量必须严格递减。",
        "枚举爆炸中心 <code>i</code>。左边要花多少、右边要花多少可以分别预处理，中心自己的花费就是 "
        "<code>h_i</code>（普通伤害和 <code>x</code> 正好抵消）。预处理时每个位置的目标血量是 "
        "<code>min(h_j, h_k − (k−j))</code> 这种「阶梯」，用单调栈把它分段，再用前缀和 O(1) 算代价。",
    ],
    idea=[
        P("<b>第一步：链条对血量提出了什么要求。</b>设放爆炸之前，第 <code>j</code> 只怪物的血量是 "
          "<code>H_j</code>（<code>H_j ≤ h_j</code>，因为我们只会用普通法术把它往下打；<code>H_j ≤ 0</code> "
          "表示已经死了）。目标 <code>i</code> 被 <code>x ≥ H_i</code> 打死，爆炸对 <code>i−1</code> 造成 "
          "<code>H_i − 1</code> 点伤害。要让 <code>i−1</code> 也死，就必须 <code>H_{i−1} ≤ H_i − 1</code>；"
          "同理 <code>H_{i−2} ≤ H_{i−1} − 1</code>，一路往外。所以——<b>从中心往两边，最终血量必须严格递减，"
          "每次至少减 1</b>。这是本题唯一的形状约束，先把它想死。"),
        P("<b>第二步：多算一笔，把中心的账抵掉。</b>固定中心 <code>i</code>，总花费是 "
          "<code>Σ_j (h_j − H_j) + x</code>（<code>j</code> 取遍所有格子，死的那些 <code>H_j = 0</code>，"
          "贡献 <code>h_j</code>）。最优一定取 <code>x = H_i</code>（多一分都是浪费），于是总花费 = "
          "<code>Σ_{j≠i}(h_j − H_j) + h_i</code>。注意 <code>H_i</code> 从式子里消失了："
          "中心削血省下的 MP 正好等于爆炸少花的 MP，一分不差。"),
        P("这条式子有个直接推论：<b>中心永远不要用普通法术打</b>，即 <code>H_i = h_i</code>。"
          "因为把 <code>H_i</code> 调大（最大到 <code>h_i</code>）只会让两边的约束 <code>H_j ≤ H_{j+1} − 1</code> "
          "更松、让 <code>Σ_{j≠i} H_j</code> 更大，而花费公式里 <code>H_i</code> 已经抵消掉了。"
          "所以「中心打不打」这件事根本不用纠结：不打。"),
        P("<b>第三步：给定中心，怎么取 H 最优。</b>我们要最大化 <code>Σ_{j≠i} H_j</code>，约束是"
          "<code>H_j ≤ h_j</code>、<code>H_j ≤ H_{j+1} − 1</code>（<code>j &lt; i</code>）、"
          "<code>H_j ≥ 1</code>（活着的才能被炸死；一旦某个位置取到 ≤ 0，更外面的全部只能打死）。"
          "从中心往外贪心：<code>H_j = min(h_j, H_{j+1} − 1)</code>。为什么最优？每个 <code>H_j</code> 的"
          "上界只依赖右边那个值，取到上界既让目标函数变大，又让再往左的人更松——没有任何理由取小。"),
        P("<b>第四步：把贪心写成闭式。</b>把上式展开：<code>H_j = min(h_j, h_{j+1}−1, h_{j+2}−2, …)</code>，"
          "整理成 <code>H_j = j + min_{k=j..i}(h_k − k)</code>。也就是说，往左走的时候，真正的「上界来源」"
          "只有那些 <code>h_k − k</code> 创下新低的位置——其余位置都是被前面那个更矮的家伙压住的。"
          "这和我们上一题「每个位置管哪段」是同一个味道：<b>关键量只由少数几个「破纪录」的位置决定</b>。"),
        P("<b>第五步：单调栈分段。</b>扫到 <code>i</code> 时维护一个栈，栈里存「<code>h_k − k</code> 的严格递增记录」"
          "（从栈底到栈顶递增，也就是越靠右的记录值越大）。新来一个 <code>i</code>，把所有 "
          "<code>h_k − k ≥ h_i − i</code> 的记录弹掉——它们不再是任何位置的最小值来源了。"
          "弹完之后栈顶 <code>pre</code> 就是最近一个 <code>h_pre − pre &lt; h_i − i</code> 的位置，"
          "于是 <code>(pre, i]</code> 这一整段的目标血量都是 <code>H_j = j + (h_i − i)</code>。"),
        P("<b>第六步：算代价 O(1)。</b>这一段的代价 = 原来的血量和 − 保留下来的血量和 = "
          "<code>(P[i−1] − P[pre])</code> 减去 <code>Σ_{j=pre+1}^{i−1} max(0, j + v)</code>，"
          "其中 <code>v = h_i − i</code>。而 <code>j + v ≤ 0</code> 的那些位置是直接被普通法术打死的，"
          "保留量为 0，所以求和的下界是 <code>max(pre+1, 1−v)</code>。区间和是等差数列，前缀和 O(1)。"
          "再用 <code>left[i] = left[pre] + 这一段的代价</code> 递推，就把左边全部算完了。"),
        P("<b>第七步：右边和汇总。</b>把数组翻过来，跑同一个函数，就得到右边。最后 "
          "<code>ans = min_i (left[i] + right[i] + h_i)</code>。整个算法 O(n)，栈里每个位置最多进出一次。"
          "注意 1 号位（最左）和 n 号位（最右）也要当中心试一次——链条只有一边的情况是合法的。"),
        P("最后验一下样例 2：<code>h = [4,1,2,1]</code>，中心取 3 号（值 2）。左边 2 号要 <code>≤ 1</code>，"
          "正好是 1，不用削；再往左 1 号要 <code>≤ 0</code>，只能整只打死，花 4。右边 4 号要 <code>≤ 1</code>，"
          "不用削。合计 <code>4 + 2 = 6</code>，和输出一致。"),
    ],
    diagram=DIAG(
        "matrix",
        cap="样例 2：h = [4,1,2,1]，爆炸中心取 3 号；第二行是它要求的目标血量，第三行是代价",
        head_row=["1", "2", "3", "4"],
        head_col=["h", "目标 H", "普通伤害"],
        rows=[
            ["4", "1", "2", "1"],
            ["0", "1", "2", "1"],
            ["4", "0", "0", "0"],
        ],
        hl=[(1, 0), (2, 0)],
        note="中心 3 号不打（H=2），花 2 点 MP 放爆炸；往左 2 号 H=1 正好，不用削；再往左 1 号要 ≤ 0，"
             "只能整只打死，花 4；往右 4 号 H=1，不用削。总花费 4 + 0 + 2 + 0 = 6。"
             "高亮的两格说明「1 号位置的 H 已经掉到 0」——从那里开始链条根本到不了，"
             "所以它必须被普通法术提前清掉（这也正是它把链条截断、不会挡住别人的原因）。",
    ),
    code=r'''#include <bits/stdc++.h>
using namespace std;

// left[i] = 为了以 i 为爆炸中心，把 1..i-1 削成「向 i 严格递减的阶梯」要花的伤害
vector<long long> calc(vector<long long> h) {
    int n = (int)h.size() - 1;               // h 从 1 开始用
    vector<long long> pref(n + 1, 0), res(n + 2, 0);
    for (int i = 1; i <= n; ++i) pref[i] = pref[i - 1] + h[i];

    vector<int> st;                          // h[k]-k 的严格递增记录（存下标）
    for (int i = 1; i <= n; ++i) {
        long long v = h[i] - i;              // 这一段的阶梯是 H_j = j + v
        while (!st.empty() && h[st.back()] - st.back() >= v) st.pop_back();
        int pre = st.empty() ? 0 : st.back();
        long long cost = res[pre] + (pref[i - 1] - pref[pre]);
        long long lo = max((long long)pre + 1, 1 - v);   // H_j = j+v <= 0 的位置只能整只打死
        if (lo <= i - 1) {
            long long cnt = i - lo;                        // j = lo .. i-1
            long long sumj = (lo + i - 1) * cnt / 2;       // 等差数列求和
            cost -= sumj + v * cnt;                        // 减掉保留下来的血量
        }
        res[i] = cost;
        st.push_back(i);
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        cin >> n;
        vector<long long> h(n + 1);
        for (int i = 1; i <= n; ++i) cin >> h[i];

        vector<long long> L = calc(h);         // 左边
        vector<long long> hr(n + 1);           // 翻转，算右边
        for (int i = 1; i <= n; ++i) hr[i] = h[n + 1 - i];
        vector<long long> RL = calc(hr);

        long long ans = LLONG_MAX;
        for (int i = 1; i <= n; ++i)
            ans = min(ans, L[i] + RL[n + 1 - i] + h[i]);   // 左 + 右 + 中心的爆炸花费
        cout << ans << "\n";
    }
    return 0;
}''',
    explain=[
        ("long long v = h[i] - i;",
         "把「斜率 −1 的阶梯」折成一个数：这一段里每个位置的目标血量都是 H_j = j + v。"),
        ("while (!st.empty() && h[st.back()] - st.back() >= v) st.pop_back();",
         "弹掉「更高或相等」的旧记录：它们给的上界比 i 更松（或被 i 打平），再也不会成为最小值来源。"
         "剩下的栈顶就是最近一个能撑住的位置。"),
        ("long long cost = res[pre] + (pref[i - 1] - pref[pre]);",
         "pre 左边（含 pre 自己这一段的代价）已经算好，直接抄 res[pre]；(pre, i) 这一段先按「全部打死」记账。"),
        ("long long lo = max((long long)pre + 1, 1 - v);",
         "H_j = j + v ≤ 0 的位置，链条根本到不了，只能整只打死，保留量是 0，所以求和从 1−v 开始。"),
        ("cost -= sumj + v * cnt;",
         "把保留下来的血量减掉：Σ(j+v) = Σj + cnt×v。等差求和先乘后除，cnt 是奇数时也不会掉精度。"),
        ("ans = min(ans, L[i] + RL[n + 1 - i] + h[i]);",
         "左边代价 + 右边代价 + 中心自己的爆炸花费 h_i。右边是把数组翻过来跑同一个函数，所以下标要翻回去。"),
    ],
    pitfalls=[
        "把阶梯写成「不严格递减」：链条每一环的伤害是 <code>H−1</code>，血量相等或更大就炸不死，链条直接断。",
        "中心也用普通法术打：公式里 <code>H_i</code> 已经和 <code>x</code> 抵消，打了纯亏（还会让两边更难）。",
        "忘了把数组翻过来算右边，或者翻回来时下标写成 <code>RL[i]</code>：应该是 <code>RL[n+1−i]</code>。",
        "数值上的两个坑：等差数列写成 <code>(lo + i − 1) / 2 * cnt</code>（必须<b>先乘后除</b>），"
        "以及用 <code>int</code> 存代价（<code>n=3×10⁵</code>、<code>h_i=10⁶</code> 时总和到 <code>3×10¹¹</code>）。",
    ],
))

# ---------------------------------------------------------------- 推导卡
DERIVES = [

    DERIVE(
        "贡献法：每个位置管哪段",
        [P("先看一个几乎每场 CF 都会出现的问法：<b>有多少个子区间，满足「区间最小值」的某个条件</b>。"
           "枚举左右端点是 <code>O(n²)</code> 个区间，<code>n=2×10⁵</code> 时就是 <code>2×10¹⁰</code> 个，"
           "一个一个数到天荒地老。"),
         P("但这类题的条件有个共同点：<b>它只由区间里的某一个元素决定</b>。「最小值是谁」——"
           "区间里可能有一堆元素，可「负责」这个最小值的位置往往只有一个。"
           "既然每个区间都有一个负责的元素，能不能反过来，问每个元素负责多少个区间？")],
        [
            ("先给每个区间指定唯一的代表",
             [P("这里有个必须先解决的技术问题：<b>唯一</b>。数组里最小值可能同时出现在好几个位置，"
                "如果不定规矩，同一个区间会被好几个相等的最小值分别数一遍，答案直接翻倍。"),
              P("所以先立一条规矩：<b>最小值出现多次时，只认最右边的那一个</b>。这样一来，"
                "每个区间恰好有一个代表元素，每个元素负责的区间集合也互不重叠——"
                "「区间的个数」才能安全地拆成「元素的贡献之和」。")],
             [P("这一步是整个方法的地基，也是最多人含糊过去的地方。你可以自己反问一句："
                "如果我问的是「区间最大值」，规矩该怎么改？只认最右边那个、或者只认最左边那个，都行，"
                "但必须<b>选一个并且只选一个</b>——规矩和边界条件的严格性必须对上。")]),
            ("代表 i 能管哪些区间：夹在左右第一个更小之间",
             [P("既然 <code>i</code> 是区间 <code>[l,r]</code> 的最小值，那么从 <code>i</code> 往左、往右，"
                "都不能跨过任何一个比 <code>a_i</code> 更小的元素（跨过去它就不是最小值了）。"
                "所以 <code>l</code> 只能在「左边第一个更小的位置」和 <code>i</code> 之间选，"
                "<code>r</code> 只能在 <code>i</code> 和「右边第一个更小的位置」之间选。"),
              C(r'''// L[i] = 左边第一个 a[j] <  a[i] 的位置（没有就是 0）
// R[i] = 右边第一个 a[j] <= a[i] 的位置（没有就是 n+1）
// 左严格、右非严格 —— 这正是「重复元素只认最右边」在代码里的样子
long long cnt = 1LL * (i - L[i]) * (R[i] - i);''')],
             [P("为什么左边用 <code>&lt;</code>、右边用 <code>≤</code>？因为「只认最右边」的意思是："
                "<b>左边的相等元素算进来，右边的相等元素不认</b>。所以左边要一直找到「严格更小」才停，"
                "右边一碰到「不大于」就停。两边都严格会重复计数（<code>[1,1]</code> 会被两个人各数一次），"
                "两边都不严格会漏——这个不对称是故意的，别顺手改成一样。")]),
            ("验证：拿 [2,1,4,3] 数一遍",
             [P("<code>a = [2,1,4,3]</code>，一共 <code>4×5/2 = 10</code> 个子区间。逐个元素算它负责几个："),
              P("<code>i=1</code>（值 2）：<code>L=0</code>，右边第一个不大于 2 的是位置 2（值 1）→ "
                "<code>1×1=1</code>；<code>i=2</code>（值 1）：<code>L=0</code>、<code>R=5</code> → "
                "<code>2×3=6</code>；<code>i=3</code>（值 4）：<code>L=2</code>、<code>R=4</code> → "
                "<code>1×1=1</code>；<code>i=4</code>（值 3）：<code>L=2</code>、<code>R=5</code> → <code>2×1=2</code>。")],
             [P("加起来 <code>1+6+1+2=10</code>，正好等于区间总数。这不是巧合：每个区间都被它自己的"
                "代表元素数了<b>一次</b>，所以总和必然等于 <code>n(n+1)/2</code>。"
                "调试时这个小恒等式特别好用——加起来不等于 10，就是边界写错了，不用往下猜。")]),
        ],
        [P("<b>贡献法三步：给每个区间指定唯一的代表元素 → 求出这个元素的管辖范围 → 用乘法原理把"
           "「多少个区间」变成「左边几种选法 × 右边几种选法」，最后求和。</b>"),
         P("它的代价从「枚举区间」的 <code>O(n²)</code> 变成了「对每个元素求范围」，而所有范围可以用"
           "一遍单调栈扫出来（下一张推导）。所以贡献法真正的门槛不是求和，而是"
           "<b>能不能给区间找到一个唯一的代表</b>。找到，维度就掉一层；找不到，还是老老实实枚举。")],
        cover="覆盖：唯一代表 / 左右第一个更小 / (i−L)(R−i)",
        think=[
            ("为什么「最小值出现多次」时一定要指定「只认最右边」（或最左边）？不定会怎样？",
             "<b>结论</b>：不指定代表，同一个区间会被好几个相等的最小值位置各数一次，答案成倍放大。"
             "<b>理由</b>：贡献法的求和前提是「每个区间恰好被数一次」，这要求代表是一个<b>函数</b>——"
             "给定区间，答案唯一。<b>常见错路</b>：左边右边都用严格小于，于是 <code>[1,1]</code> 这种"
             "「相等的最小值挨在一起」的区间会被两边同时认领：区间 <code>[1,2]</code> 被 1 号数一次、"
             "又被 2 号数一次，答案正好翻倍，而小样例里往往看不出来。"),
            ("如果题目问的是「区间和」「区间 GCD」这类跟具体某个位置无关的量，贡献法还能用吗？",
             "<b>结论</b>：不能直接照搬，因为「谁代表这个区间」根本不存在——和是所有元素一起贡献的，"
             "GCD 也是整段算的。<b>理由</b>：贡献法要求区间的属性可以由单个元素的管辖范围决定，"
             "而 <code>(i−L)(R−i)</code> 这套只有在「属性 = 某个元素的值」时才成立。"
             "<b>常见错路</b>：硬套 <code>(i−L)(R−i)</code> 去算「区间和大于 k 的区间数」，"
             "写出来的东西既不是必要条件也不是充分条件，样例全过、对拍全错。"),
        ],
    ),

    DERIVE(
        "单调栈为什么能 O(n) 找左右第一个更小",
        [P("上一张推导把问题落到了「对每个 <code>i</code>，求左边第一个比它小的位置和右边第一个比它小的位置」。"
           "暴力写法是对每个 <code>i</code> 往两边扫一遍，最坏 <code>O(n²)</code>——数组递增时，"
           "每个位置都要扫到最左端。"),
         P("可是这里有个很朴素的事实：<b>有些元素永远不可能再当答案了</b>。"
           "把这句话想透，所有询问一次扫描就能答完，而且每个元素只进出一次。")],
        [
            ("淘汰规则：更近又更矮的人挡死了后面",
             [P("假设 <code>j &lt; k</code> 且 <code>a_j ≥ a_k</code>。对任何 <code>i &gt; k</code> 来说，"
                "候选人 <code>j</code> 永远输给 <code>k</code>：<code>k</code> 更近，而且 <code>a_k ≤ a_j</code>，"
                "所以「<code>k</code> 都过不去」的区间，<code>j</code> 更过不去。"),
              P("所以 <code>a_k</code> 一出现，<code>j</code> 就可以被永久删掉。注意这句话的用量："
                "<b>每个元素只会因为「右边来了个不比它高的」而被删一次</b>，所以总删除次数不超过 "
                "<code>n</code>。这就是 O(n) 的全部来源。")],
             [P("换个说法：只要维护「还没被删掉的人」，这个集合必然满足<b>下标递增、值递增</b>——"
                "一旦出现「前面的人比我高」，我就把他删了。这样的集合用栈维护最顺手，"
                "每次只在栈顶删（因为能挡死别人的，总是最后进来的那个）。")]),
            ("扫描：删人的同时把右边界发出去",
             [P("扫到 <code>i</code> 时，把所有 <code>a[top] ≥ a[i]</code> 的栈顶弹掉。"
                "被弹掉的 <code>top</code>，它的「右边第一个不大于它」的位置正好就是 <code>i</code>——"
                "这是同一件事的另一面：<b>你是被谁挤掉的，谁就是你的右边界</b>。"
                "弹完之后，栈顶就是 <code>i</code> 左边第一个比它小的位置。"),
              C(r'''for (int i = 1; i <= n; ++i) {
    while (!st.empty() && a[st.back()] >= a[i]) {   // 被 i 淘汰
        R[st.back()] = i;                            // 顺手确定右边界
        st.pop_back();
    }
    L[i] = st.empty() ? 0 : st.back();               // 左边第一个更小
    st.push_back(i);
}''')],
             [P("这两行 <code>while</code> 一共执行不到 <code>n</code> 次（每个下标进栈一次、出栈一次），"
                "所以整段是 <code>O(n)</code>——不是平均，是最坏。"
                "也正因为「一边弹栈一边发右边界」，右边界不需要再扫一遍：写两遍扫描是最容易出错的地方，"
                "第二遍很容易把「第一个更小」和「第一个不大于」搞混。")]),
            ("验证：数一数 [2,1,4,3] 里弹了几次",
             [P("<code>i=1</code>：栈空，<code>L=0</code>，压入 1，栈 <code>[1]</code>；"
                "<code>i=2</code>：<code>a[1]=2 ≥ 1</code>，弹 1（<code>R[1]=2</code>），栈空，"
                "<code>L[2]=0</code>，压入 2，栈 <code>[2]</code>；"
                "<code>i=3</code>：<code>a[2]=1 &lt; 4</code> 不弹，<code>L[3]=2</code>，"
                "栈 <code>[2,3]</code>；<code>i=4</code>：<code>a[3]=4 ≥ 3</code> 弹 3（<code>R[3]=4</code>），"
                "<code>a[2]=1 &lt; 3</code> 停下，<code>L[4]=2</code>，栈 <code>[2,4]</code>。"),
              P("结果 <code>L = [0,0,2,2]</code>、<code>R = [2,5,4,5]</code>（没被弹的保持 <code>n+1</code>）。"
                "4 个元素，弹了 2 次。")],
             [P("手推这一遍，你会同时看清三件事：<code>R</code> 是在被弹的那一刻填的；"
                "扫完之后还留在栈里的元素右边界就是 <code>n+1</code>；栈里的值从头到尾保持严格递增。"
                "第三件事就是正确性的不变式，写错的时候先检查它。")]),
        ],
        [P("<b>单调栈的两条不变式：栈内下标递增、栈内值单调（严格与否由判断条件定）；"
           "每个元素最多进栈一次、出栈一次，所以是 O(n)。</b>"),
         P("严格还是非严格，决定你求的是「第一个更小」还是「第一个不大于」："
           "弹栈条件写 <code>&gt;=</code>，算出来的是「第一个严格更小」（左边）和「第一个不大于」（右边）；"
           "写 <code>&gt;</code> 就整体平移一格。这一节的 1849D「一段只需要一个起点」、"
           "1779D「同高度还能不能共用一把剃刀」、1795E「左边第一个撑得住的位置」，都是同一个栈换了个判断条件——"
           "所以别去背代码，背这两条不变式。")],
        cover="覆盖：淘汰规则 / 边弹边填 / 严格与非严格",
        think=[
            ("为什么弹出 <code>top</code> 的那一刻，能断定 <code>i</code> 就是 <code>top</code> 的右边界？",
             "<b>结论</b>：因为 <code>top</code> 之所以还在栈里，说明它和 <code>i</code> 之间所有元素都比 "
             "<code>a[top]</code> 高；而 <code>a[i] ≤ a[top]</code> 是弹出的条件。两个合起来，"
             "<code>i</code> 就是第一个「不大于」的位置。<b>理由</b>：如果中间有某个 <code>m</code> 满足 "
             "<code>a[m] ≤ a[top]</code>，那 <code>top</code> 在处理 <code>m</code> 时就会被弹掉，"
             "不可能活到现在。<b>常见错路</b>：把右边界单独写一遍循环，结果扫描方向搞反，"
             "求出「右边最后一个更小」；或者忘了在弹栈时不更新，导致大部分位置保持默认值。"),
            ("栈里为什么要「值严格递增」，而不是「值递减」？",
             "<b>结论</b>：因为被删的是「比我高」的人，活下来的自然是从底到顶递增。"
             "<b>理由</b>：每次有新元素进来，比它高或相等的都出局；所以越往后进栈的值越大。"
             "<b>常见错路</b>：写成「递减栈」然后自己也说不清在求什么——不同的单调方向对应完全不同的问题"
             "（求下一个更大 / 更小），先写清楚「栈里存的是谁的候选人」，再决定方向。"),
        ],
    ),
]

# ---------------------------------------------------------------- 落地卡
WALK = WALK(
    "单调栈：一次扫描求出左右第一个更小",
    [P("玩具数据：<code>a = [2,1,4,3]</code>（下标从 1 开始）。要输出三行："
       "第一行是每个位置<b>左边</b>第一个更小的下标（没有就 0），第二行是<b>右边</b>第一个更小的下标"
       "（没有就 5），第三行是<b>以它为最小值的区间个数</b>。"),
     C("输入：\n4\n2 1 4 3\n\n输出：\n0 0 2 2\n2 5 4 5\n1 6 1 2"),
     P("先手算一遍：位置 3 的值是 4，左边第一个比它小的是位置 2（值 1），右边第一个比它小的是位置 4（值 3）；"
       "它能当最小值的区间必须包含位置 3，左端点只能在 3 和 4 之间纠结、右端点只能在 3 和 4 之间，"
       "所以是 <code>(3−2)×(4−3)=1</code> 个。第三行求和一定是 <code>n(n+1)/2 = 10</code>，"
       "对不上就说明边界写错了，这是最快的自检。"),
     P("题单：<a href=\"https://codeforces.com/problemset?tags=monotonic%20stack\" target=\"_blank\" "
       "rel=\"noopener\">Codeforces · monotonic stack</a>。")],
    [
        ("先写暴力：每个 i 往两边扫",
         [P("暴力版本最能说清楚「我们要什么」。对每个 <code>i</code>，往左找到第一个严格更小的、"
            "往右找到第一个严格更小的，然后乘起来。"),
          C(r'''for (int i = 1; i <= n; ++i) {
    int l = i - 1;
    while (l >= 1 && a[l] >= a[i]) --l;      // 左边第一个严格更小
    int r = i + 1;
    while (r <= n && a[r] >= a[i]) ++r;      // 右边第一个严格更小
    ans += 1LL * (i - l) * (r - i);
}''')],
         [P("复杂度是 <code>O(n²)</code>：递增数组里，每个 <code>i</code> 往左都要扫到底。"
            "但它的价值在于把「答案 = (i−L)×(R−i)」这个式子先写对——"
            "很多人后面代码写错了，其实是这个式子就没想清楚。")]),
        ("把「永远用不上的人」删掉：栈",
         [P("观察暴力的第二行：往左扫的时候，如果先遇到一个小的、再遇到一个大的，那个大的就白看了。"
            "换句话说，<b>只有「从右往左看创下新低」的元素才可能成为某个人的左边界</b>。"
            "这些元素放进栈里，天然满足「下标递增、值递增」。"),
          C(r'''vector<int> st;
for (int i = 1; i <= n; ++i) {
    while (!st.empty() && a[st.back()] >= a[i]) st.pop_back();  // 比 a[i] 高的人出局
    L[i] = st.empty() ? 0 : st.back();                          // 栈顶就是答案
    st.push_back(i);
}''')],
         [P("为什么弹掉就再也不用管了？因为 <code>a[i] ≤ a[st.back()]</code> 且 <code>i</code> 更靠右，"
            "后面任何询问「左边第一个更小」的位置，都会先碰到 <code>i</code>，而且 <code>i</code> 更矮——"
            "那个被弹掉的人彻底失去机会。每个下标只进栈一次、出栈一次，总操作 <code>O(n)</code>。")]),
        ("顺手把右边界和「管几个区间」也做掉",
         [P("上面那个 <code>while</code> 里，被弹出去的那个 <code>top</code> 的右边界正好就是 <code>i</code>。"
            "所以不用第二遍扫描，在弹栈时填 <code>R</code> 就行；扫完之后还留在栈里的，右边界是 <code>n+1</code>。"),
          C(r'''vector<int> L(n + 1, 0), R(n + 1, n + 1);
vector<int> st;
for (int i = 1; i <= n; ++i) {
    while (!st.empty() && a[st.back()] >= a[i]) {
        R[st.back()] = i;              // 被 i 挤掉，右边界就是 i
        st.pop_back();
    }
    L[i] = st.empty() ? 0 : st.back();
    st.push_back(i);
}
long long ans = 0;
for (int i = 1; i <= n; ++i) ans += 1LL * (i - L[i]) * (R[i] - i);''')],
         [P("注意左右两边的「严格程度」不一样：左边弹的是 <code>≥</code>，所以 <code>L</code> 是严格更小；"
            "被弹的时候填的 <code>R</code> 是「第一个不大于」。这正是「重复元素只认最右边」的写法："
            "相等的元素里，只有最右那个能把左边的兄弟一起圈进来。")]),
        ("完整程序：把三步拼起来",
         [P("加上输入输出，就是可提交版本。"),
          C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> a(n + 1);
    for (int i = 1; i <= n; ++i) cin >> a[i];

    vector<int> L(n + 1, 0), R(n + 1, n + 1);   // 0 和 n+1 表示「没有」
    vector<int> st;                             // 候选人：下标递增、值递增

    for (int i = 1; i <= n; ++i) {
        while (!st.empty() && a[st.back()] >= a[i]) {
            R[st.back()] = i;                   // i 是它右边第一个「不比它大」的位置
            st.pop_back();
        }
        L[i] = st.empty() ? 0 : st.back();       // 弹完之后栈顶就是左边第一个更小的
        st.push_back(i);
    }

    for (int i = 1; i <= n; ++i) cout << L[i] << " \n"[i == n];
    for (int i = 1; i <= n; ++i) cout << R[i] << " \n"[i == n];
    for (int i = 1; i <= n; ++i) cout << 1LL * (i - L[i]) * (R[i] - i) << " \n"[i == n];
    return 0;
}''')],
         [P("跑玩具数据应该输出 <code>0 0 2 2</code> / <code>2 5 4 5</code> / <code>1 6 1 2</code>。"
            "第三行加起来是 10，等于 <code>4×5/2</code>。换一组递增的 <code>1 2 3 4 5</code> 再跑："
            "<code>L</code> 是 <code>0 1 2 3 4</code>（每个人左边紧挨着的就是更小的那个）、"
            "<code>R</code> 全是 6（右边谁都比自己大），第三行是 <code>5 4 3 2 1</code>；"
            "再换全相等的 <code>1 1 1 1</code>：<code>L</code> 全是 0、<code>R</code> 是 "
            "<code>2 3 4 5</code>、第三行 <code>1 2 3 4</code>。三种极端数据的第三行加起来都必须是 "
            "<code>n(n+1)/2</code>——这种「恒等式自检」比盯着代码看有效得多。")]),
    ],
    [P("<b>题型特征</b>：问「有多少个区间的某个属性满足条件」，而那个属性由区间里某个特殊元素决定"
       "（最小值、最大值、「第一个更大」）；或者需要「每个位置左边/右边第一个更小/更大」这两个数组当零件。"),
     P("<b>复杂度</b>：一遍扫描 <code>O(n)</code>，空间 <code>O(n)</code>。"
       "用两遍扫描分别求左右边界也是 <code>O(n)</code>，但更容易在严格/非严格上翻车。"),
     L(["<code>L</code> 用严格更小、<code>R</code> 用不大于：两边不对称，对应的是「重复值只认最右边」这条规矩。",
        "扫完后栈里剩下的元素右边界是 <code>n+1</code>，别忘了一开始就初始化成 <code>n+1</code>。",
        "覆盖数是 <code>(i−L)(R−i)</code>，用 <code>long long</code>：<code>n=2×10⁵</code> 时到 "
        "<code>10¹⁰</code>。",
        "同样的骨架换成「下一个更大」只要把比较方向反过来——但要想清楚在求什么，别背代码。"])],
    cover="覆盖：左边界 / 右边界 / 覆盖区间计数",
    tags=["模型：单调栈", "O(n) 一次扫描", "坑：严格与非严格边界"],
    think=[
        ("如果数组里全是一样的数（比如 <code>[1,1,1,1]</code>），这套代码会输出什么？",
         "<b>结论</b>：<code>L = [0,0,0,0]</code>、<code>R = [2,3,4,5]</code>，第三行是 "
         "<code>1,2,3,4</code>，加起来正好 10。<b>理由</b>：弹出条件是 <code>≥</code>，所以每个元素"
         "一进来就把左边那个和它相等的弹掉了——<code>L</code> 全是 0（左边没有严格更小的）；"
         "同时弹栈的那一刻又给被弹的人填上了右边界，所以 <code>R[i] = i+1</code>。"
         "于是位置 <code>i</code> 负责的区间是「左端点 1..i、右端点正好 i」这 <code>i</code> 个，"
         "代表元素就是区间里<b>最右边</b>的那个最小值，和前面定的规矩一致。"
         "<b>常见错路</b>：把左边写成 <code>&gt;</code>，于是 <code>[1,2]</code> 会被 1 号和 2 号各数一次，"
         "答案变成 20 而不是 10。"),
    ],
)

# ---------------------------------------------------------------- 整节
SECTION = LESSON(
    id=10,
    title="区间贡献：单调栈、双指针与扫描",
    level="CF1700–2000",
    summary=("区间题不要枚举区间：要么给每个位置算「它能管多长的区间」（贡献法 + 单调栈），"
             "要么固定一端让另一端单调（双指针/扫描）。这一节用四道 1700–2200 的真题练这两条路。"),
    minutes=180,
    tags=["单调栈", "贡献法", "双指针", "扫描"],

    intro=[
        P("上一节之前，看到「数区间」三个字，很多人的第一反应还是枚举两个端点。这一节的四道题，"
          "题面全都在问「有多少个区间」「最少花多少」这种跟区间有关的事，但没有一道允许你枚举区间："
          "<code>n</code> 到 <code>2×10⁵</code>，<code>O(n²)</code> 就是 <code>4×10¹⁰</code>。"
          "所以这一节只练一件事：<b>把「区间」这个对象换掉</b>。"),
        L([
            "<b>信号 1</b>：问「有多少个区间，满足区间最小值/最大值满足某条件」→ 反过来问"
            "「每个元素能当多少个区间的代表」，用左右第一个更小夹出管辖范围（推导卡 + 落地卡）。",
            "<b>信号 2</b>：题面里每个位置带着一个「能向外扩几次」的额度，出现涂色、扩散、灌溉、传播这类词 → "
            "把它压成一段一段，每段只需要一个起点（1849D）。",
            "<b>信号 3</b>：判断能不能用一堆固定大小的工具，把数组削成目标数组 → 从大到小看，"
            "或者从左往右用单调栈维护「同高度还能不能共用一把」（1779D）。",
            "<b>信号 4</b>：条件里同时出现 mex 和 med，而且数组是<b>排列</b> → 固定 mex，"
            "区间被迫包含一段前缀值，窗口只会往两边长，「中位数」这个条件直接塌缩成一个长度上界（1744F）。",
            "<b>信号 5</b>：一个操作从中心往两边衰减（爆炸、倒水、涟漪）→ 枚举中心，"
            "两侧的代价各自预处理，答案 = 左 + 右 + 中心（1795E）。",
        ]),
        P("四道题从「一段只需要一个起点」到「枚举中心 + 两侧预处理」，难度从 1700 排到 2200。"
          "它们表面上一个比一个花，但内核是同一句话：<b>不要让区间成为你的循环变量</b>。"
          "要么把它换成某个元素（贡献法），要么把它换成两个端点的不等式（双指针、扫描），"
          "要么干脆证明「最优解只可能长成某种形状」（贪心 + 单调栈）。"),
        P("两张推导卡分别讲「贡献法三步」和「单调栈为什么能 O(n)」，落地卡把单调栈从头写一遍。"
          "<b>建议先做落地卡</b>：它是这一节里三道题的零件；不熟这个零件，后面三道题都会卡在"
          "「道理我懂，但我不知道该怎么把边界算出来」。"),
    ],

    derives=DERIVES,
    walk=WALK,
    problems=PROBLEMS,

    warn=[
        "严格与非严格混着用：求「左边第一个更小」用 <code>&gt;=</code> 弹栈，右侧自然得到「第一个不大于」。"
        "两边都写成严格，重复的最小值会让同一个区间被数两次；两边都不严格，又会漏。"
        "改比较符之前，先想清楚「重复值归谁」。",
        "覆盖区间数写成 <code>(i−L+1)*(R−i+1)</code> 或者漏掉「包含 i 自己」："
        "左端点有 <code>i−L</code> 种、右端点有 <code>R−i</code> 种，两边都要算上「就取 <code>i</code>」这一种。",
        "该开 <code>long long</code> 的地方开了 <code>int</code>：这一节最小的答案是 <code>10¹⁰</code> 量级"
        "（1744F 的区间数），最大的到 <code>3×10¹¹</code>（1795E 的血量总和）。"
        "连临时变量 <code>(lo + i − 1) * cnt</code> 都要 <code>long long</code>。",
        "「猜测 + 特判」代替证明：1849D 里「零段长度为 1 时只能被一边带走」、"
        "1779D 里「<code>a_i = b_i</code> 也要弹栈」、1795E 里「中心不用打」——"
        "这三处如果不把「为什么」讲通，样例能过，强测必挂。",
        "多组数据忘清：1779D 的 <code>map</code>、1795E 的栈和前缀和数组，都是每组重新构造的；"
        "用全局数组的写法最容易在这里翻车（<code>t</code> 能到 <code>10⁴</code>）。",
    ],

    math=MATH(
        "贡献法的乘法：答案能有多大，long long 从哪来",
        [P("贡献法的核心运算是 <code>(i−L)(R−i)</code>。两个因子最大都能到 <code>n</code>，"
           "所以单个元素的贡献能到 <code>n²/4 = 10¹⁰</code>（<code>n=2×10⁵</code>），"
           "早就超出了 32 位有符号 int 的 <code>2.147×10⁹</code>。这不是「可能溢出」，是「一定溢出」。"),
         P("另一条线是「代价求和」。1795E 的答案上界是 <code>Σh_i ≤ n×10⁶ = 3×10¹¹</code>；"
           "1744F 的答案上界是所有子段数 <code>n(n+1)/2 ≈ 2×10¹⁰</code>。"
           "这两条都要求从「读入之后」到「输出之前」全程 <code>long long</code>。"),
         T(["量", "公式", "n=2×10⁵ 时的量级"], [
             ["全部子区间数", "n(n+1)/2", "2.0×10¹⁰"],
             ["单个元素的贡献", "(i−L)(R−i) ≤ n²/4", "1.0×10¹⁰"],
             ["int 上限", "2³¹−1", "2.1×10⁹"],
             ["long long 上限", "2⁶³−1", "9.2×10¹⁸"],
             ["1795E 的代价和（h≤10⁶）", "Σh_i", "3.0×10¹¹"],
         ]),
         P("还有一个「隐藏的除法」：1795E 里算等差数列 <code>Σ_{j=lo}^{i−1} j = (lo + i − 1) × cnt / 2</code>。"
           "必须先乘后除——<code>cnt</code> 是奇数时，先除会丢掉 <code>0.5</code>，"
           "而 <code>(lo + i − 1)</code> 恰好是偶数能补上。写成 <code>(lo+i-1)/2*cnt</code> 在 "
           "<code>n</code> 大了之后会稳定偏小，而且偏得很隐蔽。"),
         P("最后记一下 1744F 用到的那个「中位数位置」公式：长度 <code>L</code> 的集合，"
           "<code>med</code> 在排序后第 <code>⌊(L+1)/2⌋</code> 个。于是 <code>med &lt; m</code> "
           "等价于 <code>⌊(L+1)/2⌋ ≤ m</code>，也就是 <code>L ≤ 2m</code>。"
           "代两个数验证：<code>L=2m</code> 时位置是 <code>m</code>（成立），"
           "<code>L=2m+1</code> 时位置是 <code>m+1</code>（不成立）。"
           "这个「把中位数换成长度」的动作，是这道题从 2000 掉到 1700 的关键一步。")],
    ),

    reproduce=[
        "把落地卡敲一遍，跑玩具数据 <code>4 / 2 1 4 3</code>，确认输出 <code>0 0 2 2</code>、"
        "<code>2 5 4 5</code>、<code>1 6 1 2</code>；再换成递增的 <code>1 2 3 4 5</code>，"
        "第三行应该是 <code>5 4 3 2 1</code>，换成全相等的 <code>1 1 1 1</code>，第三行应该是 "
        "<code>1 2 3 4</code>。三种极端数据都过，这个模板才算真的会了。",
        "1849D：把 <code>[0,2,0]</code>、<code>[0,0,1,1]</code>、<code>[0,1,0,0,1,0,2]</code> 三组"
        "手算一遍，再跑程序对；然后自己造 <code>[1,0,0,2]</code>（答案 2）和 "
        "<code>[0,1,0]</code>（答案 2），想想为什么后者不是 1。",
        "1779D：用 <code>a=[5,5,5], b=[3,1,3]</code> 和剃刀 <code>[3,1]</code> 跑一次（YES），"
        "再把 1 去掉（NO）；然后故意把弹栈条件改成只在 <code>a_i &gt; b_i</code> 时执行，"
        "看样例第 5 组会不会变成 NO——这就是「墙」那个坑的复现。",
        "1795E：拿 <code>h=[4,1,2,1]</code> 跑出 6，再把中心分别钉死在 1、2、3、4 号位，"
        "手工算四遍 <code>left + right + h_i</code>，确认最小值出现在 3 号；"
        "然后把数组翻过来那两行的下标写成 <code>RL[i]</code>，看样例怎么错。",
    ],

    think=[
        ("1849D 里，为什么「零段长度 ≥ 2」时最左和最右的 0 可以同时被两边带走，而长度 1 时不行？",
         "<b>结论</b>：长度 ≥2 的零段里，最左那个 0 只和左边的非零段相邻、最右那个只和右边相邻，"
         "两者没有任何共享的「额度」；长度 1 时这两个角色压在同一个 0 上，它只能被一边涂红。"
         "<b>理由</b>：0 自己不能扩散，所以每个 0 必须由<b>紧挨着</b>它的非零邻居来涂；"
         "一个非零段每涂一个 0 就消耗一次自己的值。<b>常见错路</b>：长度 1 的零段写两个独立的 "
         "<code>if</code>，把同一个 0 算了两次「省下」，答案偏小。"),
        ("1779D 里，为什么 <code>a_i = b_i</code> 的位置不需要剃刀，却<b>必须</b>让它参与弹栈？",
         "<b>结论</b>：因为它是一堵「<code>b_i</code> 这么高的墙」——任何小于 <code>b_i</code> 的剃刀"
         "扫过它都会把它削到 <code>b_i</code> 以下，从此报废。<b>理由</b>：剃刀的作用是 "
         "<code>min(a_j, x)</code>，能不能安全跨过位置 <code>j</code> 只取决于 <code>b_j ≤ x</code>，"
         "和 <code>a_j</code> 等不等于 <code>b_j</code> 无关。<b>常见错路</b>：只在 <code>a_i &gt; b_i</code> "
         "时弹栈，于是把左边的小剃刀错误地延到右边，本该 NO 的数据输出 YES。"),
        ("1744F 里为什么「<code>med &lt; mex</code>」能变成一个纯长度条件？这一步依赖了什么？",
         "<b>结论</b>：因为区间里比 <code>m</code> 小的数恰好就是 <code>0…m−1</code> 这 <code>m</code> 个，"
         "所以「第 <code>k</code> 小的数 <code>&lt; m</code>」等价于 <code>k ≤ m</code>，再等价于 "
         "<code>L ≤ 2m</code>。<b>理由</b>：依赖两个前提——<b>排列</b>（每个值恰好出现一次，"
         "所以小于 <code>m</code> 的数不多不少正好 <code>m</code> 个）和 <b>固定了 mex = m</b>"
         "（所以区间不含 <code>m</code>，剩下的数全 <code>&gt; m</code>）。"
         "<b>常见错路</b>：换成带重复值的普通数组还照抄这个长度条件——那时候小于 <code>m</code> 的数"
         "可能少于 <code>m</code> 个，整个推导就崩了。"),
        ("1795E 里为什么「中心那只怪物一定不要用普通法术打」？打它难道不会让爆炸更便宜吗？",
         "<b>结论</b>：打了确实让 <code>x</code> 变小，但省下的 MP 恰好等于它掉的血，一分不多一分不少；"
         "而它掉血会让两边的约束 <code>H_j ≤ H_{j+1} − 1</code> 更紧，只能让总花费变大。"
         "<b>理由</b>：把总花费写成 <code>Σ_{j≠i}(h_j − H_j) + h_i</code> 之后，<code>H_i</code> "
         "已经从式子里消失了——它只出现在约束里。<b>常见错路</b>：以为「中心血量越低，爆炸越便宜」就拼命削，"
         "结果两边被迫多花更多；或者反过来，把中心也当成普通位置一起做阶梯，"
         "白白多算一份伤害。"),
    ],

    refs=[
        "贡献法与单调栈的系统讲解：本课程《算竞教程》第 21 节「单调栈与单调队列」。",
        "Codeforces 题单：<a href=\"https://codeforces.com/problemset?tags=monotonic%20stack\" "
        "target=\"_blank\" rel=\"noopener\">monotonic stack</a>、"
        "<a href=\"https://codeforces.com/problemset?tags=two%20pointers\" target=\"_blank\" "
        "rel=\"noopener\">two pointers</a>。",
    ],
)
