# -*- coding: utf-8 -*-
"""第 1 节 · 前缀和与差分：把区间变成两个端点"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SECTION = LESSON(
    id=66,
    title="前缀和与差分：把区间变成两个端点",
    level="CF1500–1700",
    summary=("看到「区间和」「区间内有多少个」「前缀是否相等」这类话，先想能不能把区间压成两个端点。"
             "这一节用四道 1600 的真题，把前缀和从模板变成条件反射。"),
    minutes=150,
    tags=["前缀和", "差分", "贡献法", "map"],

    intro=[
        P("这一节不教你怎么写 <code>s[i]=s[i-1]+a[i]</code>——那个你早就会了。"
          "这一节练的是<b>什么时候该想到它</b>：题面里出现「区间」「子段」「前缀」，"
          "或者一个条件能写成 <code>f(r)-f(l-1)</code> 的形状，才是前缀和出场的信号。"),
        L([
            "<b>信号 1</b>：区间求和 / 区间计数，且数组不变。→ 前缀和，O(1) 查询。",
            "<b>信号 2</b>：条件里同时出现 <code>sum</code> 和 <code>len</code>。→ 把 <code>a_i</code> 减 1，变成「区间和为 0」。",
            "<b>信号 3</b>：要求「某个前缀最大/最小」。→ 前缀和 + 贪心调整，或者前缀和 + 堆。",
            "<b>信号 4</b>：矩阵里一条斜线、一个循环位移。→ 按对角线做前缀/计数。",
        ]),
        P("四道例题从「数子数组」到「翻符号」再到「矩阵位移」，看起来不像同一个算法；"
          "它们共同的第一步都是：<b>先把区间变成两个端点，再看端点之间差什么</b>。"),
    ],

    derives=[
        DERIVE(
            "区间和：为什么一次减法能代替一次循环",
            [P("暴力求 <code>a[l..r]</code> 的和要循环 <code>r-l+1</code> 次。"
               "如果有 q 次询问，最坏 O(nq)。可数组又不会变，每次重新加一遍，"
               "加的全是之前已经加过的数——重复计算就出在这里。")],
            [
                ("先造一个「从开头加到 i」的数组",
                 [P("定义 <code>P[i] = a[1] + a[2] + ... + a[i]</code>，<code>P[0]=0</code>。"
                    "P 的每一项都能用前一项 O(1) 推出来：<code>P[i] = P[i-1] + a[i]</code>。"),
                  C(r'''P[0] = 0;
for (int i = 1; i <= n; ++i) P[i] = P[i-1] + a[i];''')],
                 [P("<code>P[i]</code> 的含义是「前 i 个数的和」，所以 <code>P[r]</code> 里已经包含了 "
                    "<code>a[1..r]</code> 全部。")]),
                ("把 l 之前的那一段减掉",
                 [P("<code>P[r]</code> = <code>a[1..l-1]</code> + <code>a[l..r]</code>，"
                    "而 <code>P[l-1]</code> 正好就是 <code>a[1..l-1]</code>。两者相减，"
                    "前面那段抵消，只剩区间。"),
                  C("sum(l, r) = P[r] - P[l-1];")],
                 [P("减的是 <code>P[l-1]</code> 而不是 <code>P[l]</code>：因为 <code>a[l]</code> 本身要留在区间里。"
                    "这是前缀和最高频的 off-by-one。")]),
                ("验证一次具体数据",
                 [P("拿 <code>a = [3, 1, 4, 1, 5]</code> 算 <code>P = [0, 3, 4, 8, 9, 14]</code>。"
                    "查 <code>[2,4]</code>：<code>P[4]-P[1] = 9-3 = 6</code>；"
                    "手算 <code>1+4+1 = 6</code>，对上。"),
                  P("再查 <code>[1,5]</code>：<code>P[5]-P[0]=14</code>，正好是整个数组的和。")],
                 [P("两个边界都验过：<code>l=1</code> 要用到 <code>P[0]=0</code>；"
                    "<code>r=n</code> 要用到 <code>P[n]</code>。只要 <code>P[0]</code> 写了 0，公式就统一了。")]),
            ],
            [P("<b>区间和 = 两个前缀和相减</b>。前提是数组不变；一旦有修改，就要换成差分、树状数组或线段树。"),
             P("这条结论真正的价值不是「O(1) 查询」，而是<b>把「一段」的问题换成「两个点」的问题</b>——"
               "后面很多题不是要求和，而是要求「两个前缀满足某种关系」，套路是同一个。")],
            cover="覆盖：P[0]=0 / P[i]=P[i-1]+a[i] / sum(l,r)=P[r]-P[l-1]",
            think=[
                ("为什么 <code>P[0]</code> 一定要写 0？不写会怎样？",
                 "<b>结论</b>：<code>P[0]=0</code> 是让 <code>l=1</code> 也能套同一个公式的哨兵。"
                 "<b>理由</b>：<code>sum(1,r)=P[r]-P[0]</code>，只有 P[0]=0 时才等于 P[r]；"
                 "全局数组默认是 0，所以很多人「碰巧」对了，但换成局部数组或多次清空就会错。"
                 "<b>常见错路</b>：把 P 开在函数里忘了初始化，或者多组数据只清了 <code>P[1..n]</code>，"
                 "下一组的 P[0] 是上一组留下的值。"),
                ("如果数组支持「单点修改」，前缀和还能用吗？",
                 "<b>结论</b>：单点修改后，<code>P[i..n]</code> 全部要改，单次 O(n)，多次修改就退化。"
                 "<b>理由</b>：前缀和存的是「从开头到 i」的累积，改一个点会影响它后面的所有前缀。"
                 "<b>常见错路</b>：一边改一边用原公式查询，答案会混用新旧值；正确做法是换树状数组/线段树，"
                 "或者把修改离线下来做差分。"),
            ]),

        DERIVE(
            "「区间和 = 区间长度」：把两个变量挪到同一边",
            [P("1398C 的条件是 <code>sum(a[l..r]) = r-l+1</code>。左边是「和」，右边是「长度」，"
               "两个量都在变，前缀和没法直接套。看到这种「两个东西相等」的式子，第一反应应该是"
               "<b>把它们并到一边，凑出一个只跟端点有关的新数组</b>。")],
            [
                ("把长度拆成 n 个 1",
                 [P("区间长度 <code>r-l+1</code> 就是区间里每个位置贡献一个 1。于是条件变成："
                    "<code>Σ(a_i - 1) = 0</code>（i 从 l 到 r）。"),
                  C("b[i] = a[i] - 1;   // 原条件 ⇔ sum(b[l..r]) == 0")],
                 [P("这一步没有改变任何信息，只是把「和等于长度」换成了「新数组的区间和为 0」。"
                    "后面所有前缀和技巧都能用了。")]),
                ("区间和为 0 ⇔ 两个前缀和相等",
                 [P("设 <code>P[i]=b[1]+...+b[i]</code>。则 <code>sum(b[l..r])=P[r]-P[l-1]</code>，"
                    "它等于 0 当且仅当 <code>P[r]=P[l-1]</code>。"),
                  P("于是问题从「数区间」变成「数有多少对下标 <code>(x,y)</code>，<code>x&lt;y</code> 且 "
                    "<code>P[x]=P[y]</code>」，其中 <code>x=l-1</code>、<code>y=r</code>。")],
                 [P("每个合法区间和一对相等的前缀一一对应，不会重也不会漏："
                    "给定 <code>(x,y)</code> 就唯一确定 <code>l=x+1,r=y</code>。")]),
                ("用 map 数相等前缀对",
                 [P("从左往右扫，维护每个前缀值出现过多少次。扫到 <code>P[i]</code> 时，"
                    "它和之前每一个相同的 <code>P[j]</code> 都能组成一个合法区间，答案加上之前的次数，"
                    "再把当前值计数 +1。"),
                  C(r'''mp[0] = 1;                       // 空前缀，对应 l=1
for (int i = 1; i <= n; ++i) {
    pre += a[i] - 1;
    ans += mp[pre];               // 之前出现过几次，就能配出几个区间
    ++mp[pre];
}''')],
                 [P("先加答案再计数，保证不会把自己和自己配对；<code>mp[0]=1</code> 处理 <code>l=1</code> 的区间。"
                    "这两个细节各错一次，样例就会差 1 或翻倍。")]),
            ],
            [P("<b>把「和 = 长度」变成「b_i = a_i − 1 的区间和为 0」，再变成「两个前缀相等」</b>。"
               "这一串转化是计数类前缀和题的标准动作：先让条件只跟端点有关，再数相等前缀对。")],
            cover="覆盖：a_i−1 / 区间和为 0 / 相等前缀对 / map 计数",
            think=[
                ("为什么最后数的是「相等前缀对」，而不是「前缀和等于 0 的位置」？",
                 "<b>结论</b>：区间和只跟两个端点的差有关，不是单个前缀的性质。"
                 "<b>理由</b>：<code>P[r]-P[l-1]=0</code> 等价于两端相等；只数 <code>P[i]=0</code> 只能覆盖 "
                 "<code>l=1</code> 的区间。"
                 "<b>常见错路</b>：只统计前缀为 0 的个数，样例 11011 会少算中间那些 <code>l&gt;1</code> 的区间。"),
                ("map 里存 <code>int</code> 计数够吗？答案会不会爆 <code>int</code>？",
                 "<b>结论</b>：计数用 <code>long long</code>，答案也开 <code>long long</code>。"
                 "<b>理由</b>：n=1e5 时，全 1 数组的合法区间数是 <code>n(n+1)/2 ≈ 5×10⁹</code>，超过 int 上限。"
                 "<b>常见错路</b>：只把答案开 long long，map 的值还是 int，某个前缀出现次数超过 2³¹ 才会爆——"
                 "本题不会，但换成 n=1e6 就会；养成一起开的习惯。"),
            ]),
    ],

    walk=WALK(
        "前缀和模板：一次预处理，O(1) 查询",
        [P("玩具数据：<code>a = [3, 1, 4, 1, 5]</code>，要回答三个查询："
           "<code>[2,4]</code>、<code>[1,5]</code>、<code>[3,3]</code>。"),
         C("输入：\n5\n3 1 4 1 5\n3\n2 4\n1 5\n3 3\n输出：\n6\n14\n4"),
         P("要求：预处理 O(n)，每次查询 O(1)。题单见 "
           "<a href=\"https://codeforces.com/problemset?tags=prefix%20sums\" target=\"_blank\" rel=\"noopener\">"
           "Codeforces · prefix sums</a>。")],
        [
            ("预处理：把「从开头加到 i」存下来",
             [P("先读入数组，再从 1 到 n 递推前缀和。"),
              C(r'''const int N = 100005;
long long a[N], P[N];

for (int i = 1; i <= n; ++i) cin >> a[i];
P[0] = 0;
for (int i = 1; i <= n; ++i) P[i] = P[i-1] + a[i];''')],
             [P("<code>P</code> 用 <code>long long</code>：n 个 1e9 相加能到 1e14，int 存不下。"
                "<code>P[0]=0</code> 是哨兵，不是可有可无的初始化。")]),
            ("查询：两个端点相减",
             [P("读入 l、r，直接套公式，循环一次都不需要。"),
              C(r'''cin >> l >> r;
cout << P[r] - P[l-1] << "\n";''')],
             [P("减 <code>P[l-1]</code>。如果写成 <code>P[l]</code>，<code>a[l]</code> 就被减掉了，"
                "查询 <code>[3,3]</code> 会输出 0 而不是 4——单点查询最容易暴露这个错。")]),
            ("边界：l=1、r=n、负数和空区间",
             [P("<code>l=1</code> 用到 <code>P[0]</code>，<code>r=n</code> 用到 <code>P[n]</code>，"
                "公式都成立。如果题目有 <code>l&gt;r</code> 的非法查询，要自己判掉。"),
              C(r'''// 合法区间：1 <= l <= r <= n
// l=1 时 P[l-1] = P[0] = 0
// 数组有负数也不影响，前缀和只做加法''')],
             [P("前缀和不要求元素非负；只有「前缀和单调」才要求非负。二分答案时别把这两件事混了。")]),
            ("完整程序：把上面四步拼起来",
             [P("加上头文件、输入输出加速和 return 0，就是可提交版本。"),
              C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> P(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        long long x;
        cin >> x;
        P[i] = P[i-1] + x;
    }

    int q;
    cin >> q;
    while (q--) {
        int l, r;
        cin >> l >> r;
        cout << P[r] - P[l-1] << "\n";
    }
    return 0;
}''')],
             [P("这份代码不依赖全局数组，多组数据直接重新构造 <code>vector</code>，"
                "不会出现「上一组的 P[0] 没清」这种问题。竞赛里能用 vector 就用 vector。")]),
        ],
        [P("<b>题型特征</b>：数组不变 + 多次区间求和/计数；或者条件能化成 <code>f(r)-f(l-1)</code>。"),
         P("<b>复杂度</b>：预处理 O(n)，单次查询 O(1)，空间 O(n)。"),
         L(["<code>P[0]=0</code>，减的是 <code>P[l-1]</code>。",
            "答案上界大时用 <code>long long</code>；计数题答案也开 long long。",
            "条件里有「长度」时，先想 <code>a_i-1</code> 这类「减掉 1」的转化。",
            "数组带修改就别硬套前缀和，换数据结构。"])],
        cover="覆盖：一维前缀和 / 查询公式 / 边界与溢出",
        tags=["模型：前缀和", "O(n) 预处理 + O(1) 查询", "坑：P[0] 与 long long"],
        think=[
            ("二维前缀和为什么要用容斥？",
             "<b>结论</b>：二维里「前 i 行前 j 列」的矩形会重叠，直接相减多减了一块，要加回来。"
             "<b>理由</b>：<code>S[i][j]=S[i-1][j]+S[i][j-1]-S[i-1][j-1]+a[i][j]</code>，"
             "查询同理是四个角。"
             "<b>常见错路</b>：只减两个方向，忘了加回左上角；或者下标从 0 开始导致越界。"),
        ]),

    problems=[
        PROB(
            name="Good Subarrays",
            pid="1398C",
            rating=1600,
            link="https://codeforces.com/problemset/problem/1398/C",
            statement=[
                P("给一个长度为 <code>n</code> 的数组，元素是 0~9 的数字。"
                  "称一个子数组 <code>a[l..r]</code> 是好的，当且仅当它的元素和等于它的长度："
                  "<code>a_l+...+a_r = r-l+1</code>。求好子数组的个数。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行一个长度为 n 的数字串。"
                  "<code>1≤t≤1000</code>，<code>1≤n≤10⁵</code>，所有 n 之和 ≤10⁵。"),
                P("<b>输出</b>：每组一行，好子数组个数。"),
            ],
            sample_in="3\n3\n120\n5\n11011\n6\n600005",
            sample_out="3\n6\n1",
            hint=["条件里同时有「和」和「长度」。把长度拆成每个位置 1，会得到什么？",
                  "转化后是「区间和为 0」。前缀和相等的两个位置，能配出几个区间？"],
            idea=[
                P("先把「和 = 长度」变成「和 = 0」：令 <code>b[i]=a[i]-1</code>，"
                  "那么区间 <code>[l,r]</code> 满足原条件 ⇔ <code>sum(b[l..r])=0</code>。"),
                P("再令 <code>P[i]=b[1]+...+b[i]</code>，<code>P[0]=0</code>。"
                  "<code>sum(b[l..r])=P[r]-P[l-1]</code>，所以条件 ⇔ <code>P[r]=P[l-1]</code>。"
                  "问题变成：数有多少对下标 <code>x&lt;y</code> 满足 <code>P[x]=P[y]</code>。"),
                P("从左往右扫，用 map 记录每个前缀值出现过几次。扫到 <code>P[i]</code> 时，"
                  "之前每出现一次相同的值，就多一个以 <code>i</code> 结尾的合法区间；"
                  "加完答案再把 <code>P[i]</code> 计数加一。"),
                P("<b>为什么先加再计数？</b>如果先加计数再加答案，会把自己和自己配成一对，"
                  "区间长度变成 0；如果干脆不计数，后面所有区间都配不上。"
                  "<code>mp[0]=1</code> 则是为了处理 <code>l=1</code>（空前缀）的情况。"),
            ],
            diagram=DIAG("matrix",
                         cap="a = [1,2,0] 的转化：a 减 1 得到 b，b 的前缀和 P 在第 0、1、3 位都是 0，配出 3 个区间",
                         head_row=["0", "1", "2", "3"],
                         head_col=["a", "b", "P"],
                         rows=[["1", "2", "0"], ["0", "1", "-1"], ["0", "0", "1", "0"]],
                         offset=[1, 1, 0],
                         hl=[(2, 0), (2, 1), (2, 3)],
                         note="P[0]、P[1]、P[3] 相等，三个端点两两配对，正好对应题面里的 3 个好区间。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        string s;
        cin >> n >> s;

        map<int, long long> mp;   // 前缀值 -> 出现次数
        mp[0] = 1;                // 空前缀
        int pre = 0;
        long long ans = 0;

        for (char ch : s) {
            pre += (ch - '0') - 1;
            ans += mp[pre];       // 之前出现过几次，就能配几个区间
            ++mp[pre];
        }
        cout << ans << "\n";
    }
    return 0;
}''',
            explain=[
                ("pre += (ch - '0') - 1", "把 a_i 减 1 后累加，pre 就是 b 的前缀和。"),
                ("ans += mp[pre]", "之前每个相同的前缀值都能和当前位置配成一个和为 0 的区间。"),
                ("++mp[pre]", "当前前缀值入表，供后面的位置配对。"),
                ("mp[0] = 1", "空前缀也算一次，负责 l=1 的区间。"),
                ("long long ans", "n=1e5 时答案可达 n(n+1)/2≈5×10⁹，int 会溢出。"),
            ],
            pitfalls=[
                "先计数再加答案：当前点会和自己配对，区间长度算成 0。",
                "忘了 <code>mp[0]=1</code>：所有从 1 开始的合法区间全部漏掉。",
                "答案用 int：全 1 的数组答案是 5×10⁹ 量级，直接溢出。",
                "把 <code>a_i-1</code> 写成 <code>1-a_i</code>：符号反了，条件变成「和 = −长度」。",
            ],
        ),

        PROB(
            name="Zero-Sum Prefixes",
            pid="1748C",
            rating=1600,
            link="https://codeforces.com/problemset/problem/1748/C",
            statement=[
                P("给长度为 <code>n</code> 的数组 <code>a</code>。数组的分数等于满足 "
                  "<code>a_1+...+a_i=0</code> 的下标 <code>i</code> 的个数。"
                  "你可以把任意一个值为 0 的位置改成任意整数，操作可以做任意次。求最大分数。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行 n 个整数。"
                  "<code>1≤t≤10⁴</code>，<code>1≤n≤2×10⁵</code>，所有 n 之和 ≤2×10⁵，"
                  "<code>|a_i|≤10⁹</code>。"),
                P("<b>输出</b>：每组一行，最大分数。"),
            ],
            sample_in=("5\n5\n2 0 1 -1 0\n3\n1000000000 1000000000 0\n4\n0 0 0 0\n"
                       "8\n3 0 2 -10 10 -30 30 0\n9\n1 0 0 1 -1 0 1 0 -1"),
            sample_out="3\n1\n4\n4\n5",
            hint=["一个 0 能改变它后面所有前缀和，但改变不了它前面的。",
                  "以每个 0 为起点切块：块内所有前缀和会被同一个数整体平移。要让尽可能多的位置变成 0，应该把这个平移量设成谁？"],
            idea=[
                P("把前缀和 <code>S[i]=a_1+...+a_i</code> 先算出来。一个 0 位置 <code>i</code> 被改成 "
                  "<code>x</code> 后，<code>S[i..n]</code> 全部加上同一个偏移 <code>delta</code>，"
                  "而 <code>S[1..i-1]</code> 一点不变。"),
                P("所以按 0 的位置把数组切块：第一个 0 之前是一块（不能被任何 0 影响），"
                  "之后每遇到一个 0 就开一个新块，块一直延伸到下一个 0 之前。"
                  "块与块之间互不影响，可以分别取最优再相加。"),
                P("<b>第一块</b>：没有 0 能改它，只能数 <code>S[i]=0</code> 的个数。"),
                P("<b>每个以 0 开头的块</b>：块内的前缀和整体加同一个 <code>delta</code>，"
                  "而我们要最大化「等于 0 的个数」。显然把 <code>delta</code> 设成块内出现次数最多的那个 "
                  "<code>S</code> 值的相反数，就能让这些位置同时变成 0；其他值最多只能追平这个次数。"
                  "所以这一块的贡献就是<b>众数的出现次数</b>。"),
                P("实现时不需要真的改数组：先算前缀和，再按块用 map 数众数即可。"
                  "注意块从 0 位置本身开始算，因为把 <code>a[i]</code> 改成 <code>-S[i-1]</code> 后，"
                  "<code>S[i]</code> 也会变成 0。"),
            ],
            diagram=DIAG("array",
                         cap="样例 1 的前缀和 S=[2,2,3,2,2]：第一个 0 在位置 2，块 2..4 的众数是 2（出现 2 次）",
                         cells=["2", "2", "3", "2", "2"],
                         idx=True,
                         hl=[1, 2, 3],
                         marks={1: "0", 4: "0"},
                         note="位置 2、5 是原数组的 0。块 2..4 里 S 的众数是 2，出现 2 次；块 5 单独一次。加上第一块的 0，答案 3。"),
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
        vector<long long> a(n + 1), S(n + 1, 0);
        for (int i = 1; i <= n; ++i) {
            cin >> a[i];
            S[i] = S[i-1] + a[i];
        }

        long long ans = 0;
        int i = 1;

        // 第一块：第一个 0 之前，不能被修改
        while (i <= n && a[i] != 0) {
            if (S[i] == 0) ++ans;
            ++i;
        }

        // 之后每个以 0 开头的块，取前缀和的众数
        while (i <= n) {                 // 此时 a[i] == 0
            int j = i;
            map<long long, int> cnt;
            int best = 0;
            while (j <= n && (j == i || a[j] != 0)) {
                best = max(best, ++cnt[S[j]]);
                ++j;
            }
            ans += best;
            i = j;
        }
        cout << ans << "\n";
    }
    return 0;
}''',
            explain=[
                ("while (i <= n && a[i] != 0)", "第一块没有 0，前缀和不能被平移，只能数原值为 0 的位置。"),
                ("while (j <= n && (j == i || a[j] != 0))", "块从 0 位置 i 开始，到下一个 0 之前结束。"),
                ("best = max(best, ++cnt[S[j]])", "块内前缀和的众数出现次数，就是这一块能达到的最大分数。"),
                ("ans += best", "块之间互不影响，直接相加。"),
            ],
            pitfalls=[
                "第一块也从众数算：第一个 0 之前没有可改的 0，前缀和不能平移。",
                "块从 0 的下一个位置开始：漏掉 0 位置本身也能被改成 0。",
                "<code>S</code> 用 int：<code>a_i</code> 到 1e9、n 到 2e5，前缀和可达 2e14。",
                "把「众数出现次数」写成「不同前缀值的个数」：要求的是能同时变成 0 的位置数。",
            ],
        ),

        PROB(
            name="Least Prefix Sum",
            pid="1779C",
            rating=1600,
            link="https://codeforces.com/problemset/problem/1779/C",
            statement=[
                P("给长度为 <code>n</code> 的数组和整数 <code>m</code>。一次操作可以选一个下标 "
                  "<code>i</code>，把 <code>a_i</code> 变成 <code>-a_i</code>。"
                  "要求操作后 <code>S[m]=a_1+...+a_m</code> 是所有非空前缀和中最小的之一"
                  "（即对每个 k，都有 <code>S[k] ≥ S[m]</code>）。求最少操作次数。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n,m</code>，第二行 n 个整数。"
                  "<code>1≤m≤n≤2×10⁵</code>，<code>|a_i|≤10⁹</code>，所有 n 之和 ≤2×10⁵。"),
                P("<b>输出</b>：每组一行，最少操作次数。"),
            ],
            sample_in=("6\n4 3\n-1 -2 -3 -4\n4 3\n1 2 3 4\n1 1\n1\n5 5\n-2 3 -5 1 -20\n"
                       "5 2\n-2 3 -5 -5 -20\n10 4\n345875723 -48 384678321 -375635768 -35867853 "
                       "-35863586 -358683842 -81725678 38576 -357865873"),
            sample_out="1\n1\n0\n0\n3\n4",
            hint=["把条件拆成 m 左边和 m 右边：左边要求「从 k+1 到 m 的 suffix sum ≤ 0」，右边要求「从 m+1 到 k 的 prefix sum ≥ 0」。",
                  "从 m 往左扫，如果当前后缀和为正，翻掉这段里最大的正数最划算；右边对称，翻掉最小的负数。"],
            idea=[
                P("先看 <code>m</code> 左边。对 <code>k&lt;m</code>，"
                  "<code>S[k]=S[m]-sum(a[k+1..m])</code>，"
                  "所以 <code>S[k] ≥ S[m]</code> ⇔ <code>sum(a[k+1..m]) ≤ 0</code>。"
                  "也就是：<b><code>a[1..m]</code> 的每个后缀和都不能为正</b>。"),
                P("从 <code>m</code> 往左扫，维护当前后缀和 <code>cur</code>。如果 <code>cur&gt;0</code>，"
                  "必须在这一段里翻一个数把 <code>cur</code> 压下去。翻正数 <code>x</code> 会让 "
                  "<code>cur</code> 减少 <code>2x</code>，显然翻最大的那个正数最划算。"
                  "用一个最大堆维护扫过的正数，每次 <code>cur&gt;0</code> 就弹出堆顶翻掉。"),
                P("右边对称：对 <code>k&gt;m</code>，<code>S[k] ≥ S[m]</code> ⇔ "
                  "<code>sum(a[m+1..k]) ≥ 0</code>，即 <code>a[m+1..n]</code> 的每个前缀和都非负。"
                  "从 <code>m+1</code> 往右扫，<code>cur&lt;0</code> 时翻掉扫过的最小负数（它让 cur 增加得最多）。"),
                P("<b>为什么贪心对？</b>每次 <code>cur&gt;0</code> 时必须至少翻一个数；翻最大的正数让 "
                  "<code>cur</code> 下降最多，能给后面留最大的余量。而且翻过的数已经进入堆，"
                  "后面需要时还能继续翻，所以不会出现「现在翻早了」的问题。右边同理。"),
            ],
            diagram=DIAG("compare",
                         cap="把 m 两边拆成两个对称的贪心：左边压后缀和，右边抬前缀和",
                         left=("m 的左边（k < m）",
                               ["条件：sum(a[k+1..m]) ≤ 0",
                                "从 m 往左扫，cur = 当前后缀和",
                                "cur > 0 → 翻掉最大正数，cur -= 2x"]),
                         right=("m 的右边（k > m）",
                                ["条件：sum(a[m+1..k]) ≥ 0",
                                 "从 m+1 往右扫，cur = 当前前缀和",
                                 "cur < 0 → 翻掉最小负数，cur -= 2x"]),
                         note="左边用最大堆，右边用最小堆；两边独立，答案相加。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n, m;
        cin >> n >> m;
        vector<long long> a(n + 1);
        for (int i = 1; i <= n; ++i) cin >> a[i];

        long long ans = 0;

        // 左边：保证 a[1..m] 的每个后缀和 <= 0
        // k < m 才需要检查，所以从 m 扫到 2（m=1 时左边没有条件）
        priority_queue<long long> L;   // 最大堆，存正数
        long long cur = 0;
        for (int i = m; i >= 2; --i) {
            cur += a[i];
            if (a[i] > 0) L.push(a[i]);
            while (cur > 0) {
                long long x = L.top();
                L.pop();
                cur -= 2 * x;
                ++ans;
            }
        }

        // 右边：保证 a[m+1..n] 的每个前缀和 >= 0
        priority_queue<long long, vector<long long>, greater<long long>> R; // 最小堆，存负数
        cur = 0;
        for (int i = m + 1; i <= n; ++i) {
            cur += a[i];
            if (a[i] < 0) R.push(a[i]);
            while (cur < 0) {
                long long x = R.top();
                R.pop();
                cur -= 2 * x;
                ++ans;
            }
        }

        cout << ans << "\n";
    }
    return 0;
}''',
            explain=[
                ("for (int i = m; i >= 2; --i)", "k<m 才需要检查，所以从 m 扫到 2；m=1 时左边没有条件。"),
                ("if (a[i] > 0) L.push(a[i])", "只把正数放进最大堆：翻负数会让后缀和更大，不会帮忙。"),
                ("while (cur > 0) { cur -= 2*x; }", "翻掉最大的正数，cur 下降最多；一次不够就继续弹。"),
                ("priority_queue<..., greater<...>> R", "右边要最小负数，用最小堆；翻它让前缀和上升最多。"),
                ("long long cur", "n=2e5、|a_i|=1e9 时前缀和到 2e14，int 存不下。"),
            ],
            pitfalls=[
                "左边把负数也压进堆：翻负数会让后缀和更大，越翻越糟。",
                "右边用最大堆：应当翻最小的负数，才能让前缀和增加最多。",
                "左边循环写到 <code>i&gt;=1</code>：m=1 时没有 k&lt;m 的条件，多翻一次反而错。",
                "cur 用 int：前缀和最大 2e14。",
            ],
        ),

        PROB(
            name="Matrix and Shifts",
            pid="1660E",
            rating=1600,
            link="https://codeforces.com/problemset/problem/1660/E",
            statement=[
                P("给一个 <code>n×n</code> 的 01 矩阵。你可以任意次、以任意顺序把所有行整体上移/下移，"
                  "或把所有列整体左移/右移（这些操作免费）。之后你可以花 1 块钱把任意一个格子异或 1。"
                  "求把矩阵变成单位矩阵（主对角线全 1、其余全 0）的最少花费。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组先读 <code>n</code>，再读 n 行长度为 n 的 01 串。"
                  "<code>1≤t≤10⁴</code>，<code>1≤n≤2000</code>，所有 <code>n²</code> 之和 ≤4×10⁶。"
                  "注意每组数据前可能有一个空行。"),
                P("<b>输出</b>：每组一行，最少花费。"),
            ],
            sample_in=("4\n\n3\n010\n011\n100\n\n5\n00010\n00001\n10000\n01000\n00100\n\n"
                       "2\n10\n10\n\n4\n1111\n1011\n1111\n1111"),
            sample_out="1\n0\n2\n11",
            hint=["行/列的循环移动只能把某一条「斜线」搬到主对角线上，搬不动格子之间的相对位置。",
                  "把矩阵按 <code>(i-j) mod n</code> 分成 n 条循环对角线，每条有 n 个格子。枚举把哪条搬到主对角线。"],
            idea=[
                P("先看操作到底能做什么。所有行一起循环移动，等价于把每条「循环对角线」的编号整体平移；"
                  "所有列一起移动，等价于反方向平移。两种操作组合起来，<b>可以把任意一条循环对角线搬到主对角线位置</b>，"
                  "而且同一条对角线上的格子相对顺序不变。"),
                P("循环对角线按 <code>d=(i-j) mod n</code> 分类，每条恰好 n 个格子。"
                  "假设我们把第 <code>d</code> 条搬到主对角线：这条上的 1 会全部落到主对角线，不用改；"
                  "这条上的 0 需要改成 1，花 <code>n-cnt[d]</code>；其余位置上的 1 需要改成 0，"
                  "花 <code>totalOnes-cnt[d]</code>。"),
                P("总花费 <code>= n-cnt[d] + totalOnes-cnt[d] = n + totalOnes - 2*cnt[d]</code>。"
                  "要让花费最小，就要让 <code>cnt[d]</code> 最大。于是答案就是 "
                  "<code>n + totalOnes - 2*max(cnt)</code>。"),
                P("<b>为什么不用考虑行、列移动的具体次数？</b>因为所有移动都免费，只要「某条对角线能到主对角线」就够；"
                  "而循环移动能做到任意一条，所以直接枚举 d，不用模拟。"),
            ],
            diagram=DIAG("matrix",
                         cap="样例 1 的 3×3 矩阵：按 d=(i-j) mod 3 分三条斜线，d=1 这条有 3 个 1",
                         head_row=["j=0", "j=1", "j=2"],
                         head_col=["i=0", "i=1", "i=2"],
                         rows=[["0", "1", "0"], ["0", "1", "1"], ["1", "0", "0"]],
                         hl=[(0, 1), (1, 2), (2, 0)],
                         note="高亮的三格满足 (i-j) mod 3 = 1，是同一条循环对角线；它上面的 1 最多，搬到主对角线最省。"),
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
        vector<int> cnt(n, 0);
        int total = 0;

        for (int i = 0; i < n; ++i) {
            string row;
            cin >> row;
            for (int j = 0; j < n; ++j) {
                if (row[j] == '1') {
                    ++cnt[(i - j + n) % n];
                    ++total;
                }
            }
        }

        int best = *max_element(cnt.begin(), cnt.end());
        cout << n + total - 2 * best << "\n";
    }
    return 0;
}''',
            explain=[
                ("(i - j + n) % n", "给循环对角线编号。+n 是为了让负数取模回到 [0,n)。"),
                ("cnt[...]++", "统计每条对角线上的 1 有多少个。"),
                ("total", "全矩阵 1 的总数，用来计算「对角线以外的 1 要翻成 0」的花费。"),
                ("n + total - 2 * best", "把 best 这条搬到主对角线：补 n-best 个 1，再把 total-best 个多余 1 翻 0。"),
            ],
            pitfalls=[
                "忘记每组数据前的空行：<code>cin &gt;&gt; row</code> 会自动跳过空白，不会出错；用 getline 才要小心。",
                "对角线编号写成 <code>(i+j)%n</code>：那是副对角线方向，不是循环主对角线。",
                "试图模拟行/列移动：n=2000 时模拟会超时，而且没必要。",
                "花费公式漏掉 <code>total-best</code>：只补了对角线的 1，没清掉外面的 1。",
            ],
        ),
    ],

    warn=[
        "减错端点：<code>sum(l,r)=P[r]-P[l-1]</code>，不是 <code>P[r]-P[l]</code>。单点查询 <code>l=r</code> 会立刻暴露。",
        "忘了哨兵 <code>P[0]=0</code>：<code>l=1</code> 的区间全部受影响；多组数据时要重新清。",
        "用 int 存前缀和：<code>n=2×10⁵</code>、<code>a_i=10⁹</code> 时前缀和到 2×10¹⁴，必须 long long。",
        "条件里有「长度」时不敢转化：<code>a_i-1</code> 是这类题最常见的起手式。",
        "看到 0 就以为能随便改：一个 0 只能影响它<b>后面</b>的前缀和，前面的块是独立的。",
    ],

    math=MATH(
        "为什么答案能到 5×10⁹：组合数与前缀和计数",
        [P("1398C 里最坏情况是全 1 数组。此时每个区间都满足「和 = 长度」，答案是 "
           "<code>n(n+1)/2</code>。n=10⁵ 时约 <code>5×10⁹</code>，已经超过 32 位有符号 int 的 "
           "<code>2.147×10⁹</code>。"),
         P("更一般地，如果某个前缀值出现了 <code>c</code> 次，它能贡献 <code>C(c,2)=c(c-1)/2</code> 对相等前缀。"
           "所有前缀值的贡献相加，就是答案。"),
         T(["量", "公式", "n=10⁵ 时的量级"], [
             ["全部子区间数", "n(n+1)/2", "5.0×10⁹"],
             ["int 上限", "2³¹−1", "2.147×10⁹"],
             ["long long 上限", "2⁶³−1", "9.22×10¹⁸"],
             ["前缀和最大值（|a_i|≤10⁹）", "n×10⁹", "1×10¹⁴"],
         ]),
         P("记住两条线：<b>计数题答案过 2×10⁹ 就开 long long；前缀和过 10¹⁴ 也必须 long long</b>。"
           "这两条能挡掉本节一半的 WA。")],
    ),

    reproduce=[
        "合上页面，把 1398C 的「<code>a_i-1</code> → 前缀和 → map 数相等对」三步默写一遍，再敲代码。",
        "用 <code>n=5</code> 的全 1 数组跑一遍，答案应该是 15（<code>5×6/2</code>）；把答案变量改成 int 再跑，看看会不会变负数。",
        "对 1748C，自己造一组 <code>a=[0,1,-1,0]</code>，先手算最大分数，再和程序对。",
        "对 1779C，把 m 改成 1 和 n 各跑一次，检查左边/右边的循环边界有没有漏。",
    ],

    think=[
        ("为什么 1398C 转化后数的是「相等前缀对」，而不是「前缀和等于 0 的位置」？",
         "<b>结论</b>：区间和看的是两个端点的差，不是单个前缀的值。"
         "<b>理由</b>：<code>sum(b[l..r])=P[r]-P[l-1]</code>，等于 0 只要求两端相等；"
         "只数 <code>P[i]=0</code> 会漏掉所有 <code>l&gt;1</code> 的区间。"
         "<b>常见错路</b>：把 <code>mp[0]</code> 当成答案初始值，或者只统计值为 0 的前缀个数。"),
        ("1748C 里，为什么每个以 0 开头的块可以独立取众数？",
         "<b>结论</b>：每个 0 只影响它到下一个 0 之前的前缀和，块与块之间没有耦合。"
         "<b>理由</b>：把 <code>a[i]</code> 改成 <code>x</code> 会让 <code>S[i..n]</code> 加同一个偏移；"
         "但下一个 0 的修改又会把后面的偏移重新调平，所以前一块的选择不会限制后一块。"
         "<b>常见错路</b>：想用一个全局偏移同时满足所有块，或者把第一块也拿去做众数。"),
        ("1779C 的左边，为什么翻「最大正数」一定不亏？",
         "<b>结论</b>：每翻一个正数 <code>x</code>，后缀和减少 <code>2x</code>；翻最大的下降最多。"
         "<b>理由</b>：当前后缀和为正时必须至少翻一个；翻最大的能一步把 cur 压得最低，给后面留最多余量。"
         "而且被翻的数仍在堆里，后面需要时可以再翻，不存在「翻早了」的后悔。"
         "<b>常见错路</b>：翻绝对值最大的数（可能是负数），越翻后缀和越大；或者只翻一次就停止。"),
        ("1660E 里，行移动和列移动对循环对角线编号的影响是什么？",
         "<b>结论</b>：行整体下移一格，<code>d=(i-j) mod n</code> 全部 +1；列整体右移一格，d 全部 −1。"
         "<b>理由</b>：行下标 i 变大、列下标 j 不变，差值加 1；列右移则 j 变大、差值减 1。"
         "两种操作组合能把任意 d 平移到 0，所以只需枚举哪条对角线当主对角线。"
         "<b>常见错路</b>：以为行/列移动会改变同一条对角线上元素的相对顺序，从而去模拟整个矩阵。"),
    ],

    refs=[
        "前缀和与差分的系统讲解：本课程《算竞教程》第 17 节。",
        "Codeforces 题单：<a href=\"https://codeforces.com/problemset?tags=prefix%20sums\" target=\"_blank\" rel=\"noopener\">prefix sums</a>。",
    ],
)
