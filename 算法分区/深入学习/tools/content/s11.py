# -*- coding: utf-8 -*-
"""第 11 节 · 数据结构与离线：DFS 序、树状数组、扫描线"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SECTION = LESSON(
    id=11,
    title="数据结构与离线：DFS 序、树状数组、扫描线",
    level="CF2000–2300",
    summary=("树上子树、二维区间、删边连通、带修改的相邻差、反复取 φ——这一节练的是同一件事："
             "把不好直接维护的查询，换成一条一维的扫描线，再交给树状数组、并查集或有序集合。"),
    minutes=150,
    tags=["DFS 序", "树状数组", "离线", "桥", "φ 树"],

    intro=[
        P("这一节不教你怎么写 <code>lowbit</code>，也不教 Tarjan 的板子——那些你背过。"
          "这一节练的是<b>翻译</b>：题面说的是树、是图、是“区间里有没有”，"
          "你要把它翻译成一条一维的扫描线，然后发现只需要树状数组、并查集、有序集合这些老朋友。"),
        P("先记住五个信号，考场上看到它们就该条件反射："),
        L([
            "<b>信号 1</b>：树上问“<code>x</code> 的子树里有没有 / 有多少 / 最小值是谁”。"
            "→ DFS 序，子树变区间。",
            "<b>信号 2</b>：询问同时卡“下标在 <code>[l,r]</code>”和“值在 <code>[L,R]</code>”。"
            "→ 二维矩形数点；离线按一个端点排序，另一个维度用树状数组做前缀。",
            "<b>信号 3</b>：图上“删掉一条边，让连通点对最少 / 最多”。"
            "→ 只有桥会改变连通性，删桥之后是两棵树。",
            "<b>信号 4</b>：数组带单点修改，还总问“排序后的相邻差 / 最大值”。"
            "→ 有序集合 + 相邻差的多重集。",
            "<b>信号 5</b>：反复对一个数取 φ，直到 1。"
            "→ φ 构成一棵树，操作是往上走一步；深度很小，可以用并查集跳过已经到 1 的位置。",
        ]),
        P("四道题正好是这些信号的组合：1899G 是信号 1+2，1986F 是信号 3，"
          "1862G 是信号 4，1797E 是信号 5 再加一点 LCA。"
          "它们的共同第一步都是：<b>先问“我要查询的自变量是什么”，再决定扫描顺序。</b>"),
        P("这四道题的代码都不长：树状数组三十行，Tarjan 五十行，<code>multiset</code> 六十行，"
          "线段树加并查集也就一百行出头。真正花时间的是想清楚“哪个维度可以变成扫描顺序”。"
          "所以本节的重点不是背模板，而是把下面两张推导卡的思路用熟。"),
        P("提醒一句：离线不是“把输入存下来乱搞”。它的意思是——"
          "<b>让处理的顺序，和数据结构能承受的修改顺序一致</b>。"
          "下面两张推导卡分别讲“子树为什么能变区间”和“为什么按右端点排”。"),
        P("具体到操作层面，这一节反复用同一个三步套路：先把对象拍平（DFS 序 / φ 树），"
          "再把查询拆成前缀（<code>F(r)-F(l-1)</code>），最后让修改顺序和扫描顺序一致"
          "（加点 / 删点 / 并查集跳）。你只要在草稿纸上写出这三步，代码基本就出来了。"),
    ],

    derives=[
        DERIVE(
            "DFS 序：子树变区间",
            [P("在树上，节点之间只有父子关系，没有“下标”这个概念。"
               "如果问你：<code>x</code> 的子树里有多少个节点？最直接的办法是从 <code>x</code> 再 DFS 一遍，"
               "O(size(x))。q 次询问最坏 O(nq)，1e5 的数据直接超时。"),
             P("可如果每次询问的 <code>x</code> 都不一样，我们能不能只 DFS 一次，"
               "就把所有子树的“位置”都记下来？")],
            [
                ("进入时盖一个只增不减的时间戳",
                 [P("从根开始 DFS，维护一个全局 <code>timer</code>。每次<b>第一次</b>走到 <code>u</code>，"
                    "就令 <code>tin[u] = ++timer</code>。注意不是“访问到就加”，而是“第一次进入就加”，"
                    "这样每个点只会领到一个 <code>tin</code>。"),
                  C(r'''int timer = 0;
void dfs(int u, int fa) {
    tin[u] = ++timer;          // 进入 u：盖时间戳
    for (int v : g[u])
        if (v != fa) dfs(v, u);
    tout[u] = timer;           // 离开 u：子树全部走完
}''')],
                 [P("DFS 是深度优先：进入一个点之后，会先把它的孩子们全部处理完，才轮到兄弟。"
                    "所以 <code>timer</code> 一路上涨，不会回头；<code>tin</code> 天然是 1..n 的一个排列。")]),
                ("离开时把右端点封口",
                 [P("在 <code>u</code> 的递归调用即将返回时，<code>timer</code> 停在哪？"
                    "停在 <code>u</code> 子树里最后一个被进入的节点上——因为中间没有别的子树能插进来。"
                    "于是令 <code>tout[u] = timer</code>，得到闭区间 <code>[tin[u], tout[u]]</code>。"),
                  P("这个区间有两个关键性质：<b>长度等于子树大小</b>；"
                    "<b>区间里不会混进子树外的点</b>。前者因为子树里每个点恰好贡献一次 <code>tin</code>；"
                    "后者因为 DFS 不把一棵子树走完，是不会离开它的根去别处的。")],
                 [P("很多人把 <code>tout[u]</code> 写成 <code>timer - 1</code> 或者 <code>timer + 1</code>，"
                    "结果区间要么少一个点、要么多一个点。记住：<code>tout</code> 就是“离开时 <code>timer</code> 的值”，"
                    "它是包含在区间里的。")]),
                ("拿 1899G 的真实树验一遍",
                 [P("用 1899G 第二组样例的树（根为 1），按输入顺序 DFS，得到的 <code>tin/tout</code> 是："),
                  T(["节点", "tin", "tout", "子树区间"], [
                      ["1", "1", "10", "[1, 10]"],
                      ["7", "2", "10", "[2, 10]"],
                      ["2", "3", "10", "[3, 10]"],
                      ["6", "4", "5", "[4, 5]"],
                      ["10", "5", "5", "[5, 5]"],
                      ["4", "6", "8", "[6, 8]"],
                      ["9", "7", "7", "[7, 7]"],
                      ["3", "8", "8", "[8, 8]"],
                      ["8", "9", "10", "[9, 10]"],
                      ["5", "10", "10", "[10, 10]"],
                  ]),
                  P("检查一下：子树 <code>2</code> 是 <code>{2,6,10,4,9,3,8,5}</code> 八个点，"
                    "区间 <code>[3,10]</code> 也正好八个位置；子树 <code>8</code> 是 <code>{8,5}</code>，"
                    "对应 <code>[9,10]</code>。区间长度和子树大小对上了，说明时间戳没打错。")],
                 [P("这一步是“手算验证”：不要只信代码。随便挑一个点，数一数 <code>tout-tin+1</code> 是否等于子树大小；"
                    "不等就说明 <code>tout</code> 或递归边界写错了。")]),
            ],
            [P("<b>一次 O(n) 的 DFS，把每棵子树压成一段闭区间 <code>[tin[x], tout[x]]</code>。</b>"
               "之后所有“子树内”的查询，都可以当成“数组下标区间内”的查询来做。"),
             P("注意方向：<code>tin</code> 是进入顺序，不是 BFS 的层序。"
               "BFS 序里同一层的点会挤在一起，但一棵子树会被拆成很多段，没法用一个区间表示——"
               "所以这里必须用 DFS 序。"),
             P("顺手记一个检查方法：对每个点算 <code>tout[u]-tin[u]+1</code>，它必须等于子树大小。"
               "如果某个点对不上，先查 <code>tout</code> 是不是在递归末尾赋值的，"
               "再查是不是把父边当成了孩子、多走了一遍。")],
            cover="覆盖：tin/tout / 子树 = 闭区间 / 一次 DFS 全搞定",
            think=[
                ("为什么 BFS 序不能把子树变成一段区间？",
                 "<b>结论</b>：BFS 按层扩展，同一棵子树的节点会和其它子树的同层节点交错出现，"
                 "在序列里不连续。"
                 "<b>理由</b>：BFS 先把根的所有孩子排完，再去排孙子；"
                 "而一棵子树的孙子可能和另一棵子树的孙子同层，于是被隔开。"
                 "<b>常见错路</b>：看到“树”就随手 BFS 求序，然后发现子树查询的区间里混进了别人。"),
            ]),

        DERIVE(
            "离线：按右端点排，为什么行",
            [P("1899G 的每个询问有两个维度：排列下标 <code>i</code> 要在 <code>[l,r]</code>；"
               "顶点 <code>p_i</code> 的 <code>tin</code> 要落在 <code>[tin[x], tout[x]]</code>。"
               "把每个位置看成一个点 <code>(i, tin[p_i])</code>，询问就是一个矩形里有没有点。"),
             P("在线做，需要二维数据结构；1e5 的询问用树套树，码量大、常数大、还容易写挂。"
               "注意题目只问“有没有”——而“有没有”可以先变成“数一数是否大于 0”，"
               "数数比判存在更容易离线。"),
             P("更一般地，任何“静态矩形里数点”的问题都可以这样拆：一个维度做扫描线，"
               "另一个维度做树状数组；如果询问的是“至少一个”，最后判答案是否大于 0 即可。"
               "这个套路在后面做三维偏序、区间不同数个数时还会反复出现。")],
            [
                ("把区间拆成两个前缀",
                 [P("定义 <code>F(t)</code> 为：前 <code>t</code> 个位置里，有多少个 <code>tin[p_i]</code> "
                    "落在 <code>[L,R]</code>（这里 <code>L=tin[x], R=tout[x]</code>）。那么"),
                  Q("<code>answer = F(r) - F(l-1)</code>"),
                  P("区间 <code>[l,r]</code> 里的点，就是前 <code>r</code> 个里的点，减掉前 <code>l-1</code> 个里的点。"
                    "每个点只被算一次，不重不漏。")],
                 [P("这个拆分是所有“区间计数”题的标准起手式，和前缀和一模一样；"
                    "区别只是这里的 <code>F</code> 不是预先算好的数组，而是要靠扫描现场维护。")]),
                ("扫到 t，就把第 t 个点插进树状数组",
                 [P("从 <code>t=1</code> 扫到 <code>n</code>：每扫到一个位置，就把 <code>tin[p[t]]</code> "
                    "这个下标 <code>+1</code>。扫完前 <code>t</code> 个之后，树状数组里恰好有 <code>t</code> 个点，"
                    "此时查询区间 <code>[L,R]</code> 的和，就是 <code>F(t)</code>。"),
                  C(r'''for (int t = 1; t <= n; ++t) {
    bit.add(tin[p[t]], 1);         // 第 t 个位置加入
    // 此刻 bit.range(L, R) == F(t)
}''')],
                 [P("为什么能这么顺？因为扫描方向是“位置从左到右”，加点也是“从左到右”，"
                    "两者一致。整个过程中只有单点加，没有删除——这正是树状数组最擅长的。")]),
                ("询问也拆成两个事件，按 t 排序",
                 [P("每个询问产生两个事件：在 <code>t=r</code> 时取一次 <code>+F(r)</code>，"
                    "在 <code>t=l-1</code> 时取一次 <code>-F(l-1)</code>。把事件按 <code>t</code> 升序排序，"
                    "然后和扫描指针一起往前走。"),
                  C(r'''struct Ev { int t, sign, x, id; };
// 询问 i：l, r, x
ev.push_back({r,     +1, x, i});
ev.push_back({l - 1, -1, x, i});
sort(ev.begin(), ev.end(),
     [](const Ev& a, const Ev& b) { return a.t < b.t; });''')],
                 [P("排序之后，扫描指针只会前进：<code>while (cur &lt; e.t) { ++cur; bit.add(...); }</code>。"
                    "<code>t=0</code> 的事件在加点之前处理，所以 <code>l=1</code> 时 <code>F(0)=0</code>，"
                    "正好对应“空前缀”。")]),
                ("用第一组询问对一遍数",
                 [P("还是 1899G 第二组样例。问 <code>(8,9,8)</code>：子树 8 的区间是 <code>[9,10]</code>。"
                    "<code>F(9)</code> 数的是位置 1..9 里 <code>tin</code> 落在 <code>[9,10]</code> 的点——"
                    "只有位置 10 的顶点 8 满足，可它还没被加入，所以 <code>F(9)=0</code>；"
                    "<code>F(7)=0</code>。答案 <code>0-0=0</code>，输出 NO。"),
                  P("再问 <code>(9,9,2)</code>：子树 2 的区间是 <code>[3,10]</code>。"
                    "<code>F(9)=7</code>，<code>F(8)=6</code>，差为 1，输出 YES。"
                    "这个 1 就是位置 9 上的顶点 3（<code>tin[3]=8</code>）。")],
                 [P("手算 <code>F</code> 的时候，先写下“前 t 个顶点”，再看它们的 <code>tin</code> 是否在区间里；"
                    "不要直接数区间里有几个位置，那样容易把两个维度搞混。")]),
            ],
            [P("<b>离线按右端点排序，让“位置”这一维变成扫描时间，剩下的“tin 是否落在子树区间”交给树状数组。</b>"
               "二维查询就这样被压成了一维前缀。"),
             P("为什么不是按左端点排？按左端点也行，但那样“已加入的点”是后缀，需要倒着扫或者做删除。"
               "选哪个端点，取决于哪个方向能让修改单调——本题从 1 往 n 扫最自然，所以按右端点。"),
             P("事件排序还有一个细节：同一个 <code>t</code> 上可能同时有多个事件，也有 <code>t=0</code> 的事件。"
               "先把点加到 <code>t</code>，再处理所有 <code>t</code> 的事件；<code>t=0</code> 时一个点都不加，"
               "<code>F(0)=0</code> 自然成立。顺序反了，<code>l=1</code> 的询问就会少算或多算。")],
            cover="覆盖：F(t)=F(r)-F(l-1) / 扫描加点 / 事件排序 / t=0 边界",
            think=[
                ("如果询问改成“<code>[l,n]</code> 里有没有”，按什么顺序扫？",
                 "<b>结论</b>：从右往左扫，按 <code>l</code> 降序处理。"
                 "<b>理由</b>：这样“已加入的点”恰好是后缀 <code>[l,n]</code>，"
                 "查询时树状数组里就是答案，仍然只有加点。"
                 "<b>常见错路</b>：不管方向，硬套“按右端点升序”，结果加入的是前缀，查询却要后缀。"),
                ("如果数组带单点修改，还能这样离线吗？",
                 "<b>结论</b>：单纯按右端点排不够了，要再加上“时间”这一维，变成三维偏序，"
                 "通常用 CDQ 分治或树套树。"
                 "<b>理由</b>：修改会改变某个位置的值，之前加入树状数组的点可能失效，扫描线不再单调。"
                 "<b>常见错路</b>：看到“单点修改”还硬套一维离线，答案会混用新旧版本。"),
            ]),
    ],

    walk=WALK(
        "树状数组：单点加、前缀和，8 个数走一遍",
        [P("玩具数据：<code>a = [3,1,4,1,5,9,2,6]</code>（8 个数，下标 1~8），依次执行 5 个操作："),
         C("输入：\n8\n3 1 4 1 5 9 2 6\n5\n2 4\n1 3 10\n2 4\n1 7 5\n2 8\n\n输出：\n9\n19\n46"),
         P("其中 <code>1 i x</code> 表示 <code>a[i] += x</code>，<code>2 p</code> 表示输出 "
           "<code>a[1]+...+a[p]</code>。题单见 "
           "<a href=\"https://codeforces.com/problemset?tags=data%20structures\" target=\"_blank\" rel=\"noopener\">"
           "Codeforces · data structures</a>。")],
        [
            ("先看 <code>bit[i]</code> 管哪一段",
             [P("树状数组的 <code>bit[i]</code> 不是只存 <code>a[i]</code>，它存的是"
                "<b>从 <code>i</code> 往前数 <code>lowbit(i)</code> 个数</b>的和，即区间 "
                "<code>(i-lowbit(i), i]</code>。比如 <code>bit[6]</code> 管 <code>a[5..6]</code>，"
                "<code>bit[8]</code> 管 <code>a[1..8]</code>。"),
              C(r'''int lowbit(int x) { return x & -x; }
// bit[i] = sum(a[i-lowbit(i)+1 .. i])'''),
              DIAG("rangebars",
                   cap="8 个下标的管辖区间：bit[i] 管的正好是 (i-lowbit(i), i]",
                   n=8,
                   items=[("bit[1]", 1, 1, "a1"),
                          ("bit[2]", 1, 2, "a1..a2"),
                          ("bit[3]", 3, 3, "a3"),
                          ("bit[4]", 1, 4, "a1..a4"),
                          ("bit[5]", 5, 5, "a5"),
                          ("bit[6]", 5, 6, "a5..a6"),
                          ("bit[7]", 7, 7, "a7"),
                          ("bit[8]", 1, 8, "a1..a8")],
                   note="下标越大不一定管得越长：bit[7] 只管 a7，bit[8] 却管整个前缀。管多长完全由 lowbit 决定。")],
             [P("<code>i &amp; -i</code> 取的是 <code>i</code> 二进制里最低位的 1。"
                "它同时决定了 <code>bit[i]</code> 管多长、以及修改时下一步跳到哪。")]),
            ("建树：把每个 <code>a[i]</code> 推给它的“父块”",
             [P("最省事的建法是 <code>for i: add(i, a[i])</code>，O(n log n)；"
                "也可以 O(n)：让 <code>bit[i]</code> 先加上 <code>a[i]</code>（此时它可能已经收了左边子块的值），"
                "再把自己整块推给 <code>i + lowbit(i)</code>。"),
              C(r'''for (int i = 1; i <= n; ++i) {
    bit[i] += a[i];
    int j = i + (i & -i);
    if (j <= n) bit[j] += bit[i];
}''')],
             [P("为什么推给 <code>i+lowbit(i)</code>？因为 <code>i</code> 这一块正好是父块管辖范围的最右边一截，"
                "父块要把所有子块都收进来。对玩具数据，建完是 "
                "<code>bit = [3,4,4,9,5,14,2,31]</code>。")]),
            ("单点加：沿 <code>i += lowbit(i)</code> 往上爬",
             [P("给 <code>a[3]</code> 加 10。哪些 <code>bit</code> 会变？所有管辖区间包含 3 的："
                "<code>bit[3]</code>、<code>bit[4]</code>、<code>bit[8]</code>。"),
              C(r'''void add(int i, int x) {
    for (; i <= n; i += i & -i) bit[i] += x;
}
// 3 -> 4 -> 8 -> 越界，停''')],
             [P("每次加的都是自身的 lowbit，所以下标至少翻倍地变大，最多跳 O(log n) 次。"
                "加完之后 <code>bit[3]=14, bit[4]=19, bit[8]=41</code>。")]),
            ("前缀和：沿 <code>i -= lowbit(i)</code> 往下拆",
             [P("要求 <code>a[1..7]</code>。7 的二进制是 111，先吃 <code>bit[7]</code>（<code>a[7]</code>），"
                "跳到 6，吃 <code>bit[6]</code>（<code>a[5..6]</code>），跳到 4，吃 <code>bit[4]</code>"
                "（<code>a[1..4]</code>），跳到 0 结束。"),
              C(r'''long long sum(int i) {
    long long s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}
// sum(7) = bit[7] + bit[6] + bit[4] = 7 + 14 + 19 = 40''')],
             [P("每一步去掉最低位的 1，所以最多拆 O(log n) 段；这些段正好拼成 <code>[1,i]</code>，"
                "不重不漏。这也是树状数组查询只能查“前缀”的原因——它天生就是按二进制拼前缀的。")]),
            ("完整程序：把上面几步拼起来",
             [P("读入数组、建树，然后支持两种操作：<code>1 i x</code> 单点加，<code>2 p</code> 前缀和。"),
              C(r'''#include <bits/stdc++.h>
using namespace std;

int n;
vector<long long> bit;

void add(int i, long long x) {
    for (; i <= n; i += i & -i) bit[i] += x;
}

long long sum(int i) {
    long long s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    bit.assign(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        long long x;
        cin >> x;
        add(i, x);
    }

    int q;
    cin >> q;
    while (q--) {
        int op;
        cin >> op;
        if (op == 1) {
            int i;
            long long x;
            cin >> i >> x;
            add(i, x);
        } else {
            int p;
            cin >> p;
            cout << sum(p) << "\n";
        }
    }
    return 0;
}''')],
             [P("这份代码用 <code>add</code> 建树，O(n log n)，1e5 完全够；"
                "如果卡常，再换成上面的 O(n) 建法。注意 <code>bit</code> 是全局的，多组数据要重新 assign。")]),
        ],
        [P("<b>题型特征</b>：单点修改 + 前缀查询；或者一个二维查询能被离线拆成“扫描时单点加、查询前缀和”。"),
         P("<b>复杂度</b>：单次修改 / 查询 O(log n)，空间 O(n)。"),
         L(["下标必须从 1 开始：<code>i += i &amp; -i</code> 在 0 上会死循环。",
            "答案可能很大，<code>bit</code> 和 <code>sum</code> 都用 <code>long long</code>。",
            "多组数据要清空 <code>bit</code>，或者直接重新 assign。",
            "树状数组维护的是“前缀”，不是“任意区间”：区间和要两次前缀相减。"])],
        cover="覆盖：lowbit / O(n) 建树 / 单点加 / 前缀和 / 完整程序",
        tags=["模型：树状数组", "单点加 + 前缀和", "坑：下标 0 与 long long"],
        think=[
            ("为什么 <code>i -= i &amp; -i</code> 能把 <code>[1,i]</code> 不重不漏地拆开？",
             "<b>结论</b>：每一步取走 <code>i</code> 最低位的 1，相当于取走“当前还没覆盖的最右边一段”。"
             "<b>理由</b>：<code>bit[i]</code> 管的正好是 <code>(i-lowbit(i), i]</code>，"
             "减掉之后剩下的前缀是 <code>[1, i-lowbit(i)]</code>，规模严格变小。"
             "<b>常见错路</b>：把 <code>i -= i &amp; -i</code> 写成 <code>i -= 1</code>，"
             "查询变成 O(n)，大数据直接超时。"),
        ]),
    problems=[
        PROB(
            name="Unusual Entertainment",
            pid="1899G",
            rating=1900,
            link="https://codeforces.com/problemset/problem/1899/G",
            statement=[
                P("给一棵 <code>n</code> 个点、以 1 为根的树，再给一个 <code>1..n</code> 的排列 "
                  "<code>p</code>。有 <code>q</code> 次询问，每次给 <code>l, r, x</code>，"
                  "问 <code>p_l, p_{l+1}, ..., p_r</code> 这 <code>r-l+1</code> 个顶点里，"
                  "是否至少有一个是 <code>x</code> 的后代。"),
                P("这里 <code>u</code> 是 <code>v</code> 的后代，当且仅当 <code>v</code> 在从根 1 到 "
                  "<code>u</code> 的路径上；按这个定义，<code>u</code> 也是自己的后代。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n,q</code>；"
                  "接下来 <code>n-1</code> 行是树边；然后一行 <code>n</code> 个整数表示排列 <code>p</code>；"
                  "最后 <code>q</code> 行，每行 <code>l,r,x</code>。"
                  "<code>1≤t≤10⁴</code>，<code>1≤n,q≤10⁵</code>，所有测试的 n 之和、q 之和都不超过 <code>10⁵</code>。"),
                P("<b>输出</b>：每个询问一行 <code>YES</code> 或 <code>NO</code>。"
                  "样例输出在两组数据之间留了一条空行，照抄即可；Codeforces 判题会忽略多余空白。"),
            ],
            sample_in=("3\n3 5\n1 2\n2 3\n1 2 3\n1 2 2\n1 2 3\n2 3 1\n1 2 3\n2 3 3\n"
                       "10 10\n2 6\n2 7\n2 4\n1 7\n2 8\n10 6\n8 5\n9 4\n3 4\n"
                       "10 2 5 9 1 7 6 4 3 8\n8 9 8\n7 8 1\n7 10 6\n4 8 9\n5 5 10\n"
                       "7 10 1\n9 9 2\n9 10 6\n6 6 2\n10 10 6\n1 1\n1\n1 1 1"),
            sample_out=("YES\nNO\nYES\nNO\nYES\n\nNO\nYES\nYES\nYES\nNO\nYES\nYES\nNO\nNO\nNO\n\nYES"),
            hint=["子树在 DFS 序里是一段连续区间。先把树拍平，问题就变成“排列的一段区间里，有没有值落在另一段区间”。",
                  "询问是“有没有”，可以先改成“数一数是否大于 0”；二维矩形数点，离线按右端点排序就能用树状数组。"],
            idea=[
                P("第一反应肯定是：对每个询问，把 <code>p_l..p_r</code> 扫一遍，看谁在 <code>x</code> 的子树里。"
                  "单次 O(r-l+1)，最坏 O(nq)，1e5 直接爆炸。"),
                P("先做一次 DFS，求出每个点的 <code>tin/tout</code>。这样“<code>u</code> 在 <code>x</code> 的子树里”"
                  "等价于 <code>tin[u] ∈ [tin[x], tout[x]]</code>。树上问题变成了序列问题。"),
                P("现在每个询问变成：数一数有多少个 <code>i ∈ [l,r]</code> 满足 "
                  "<code>tin[p_i] ∈ [tin[x], tout[x]]</code>。这是平面上的矩形数点——"
                  "位置 <code>i</code> 是一维，<code>tin[p_i]</code> 是另一维。"),
                P("把它离线：令 <code>F(t)</code> 为“前 <code>t</code> 个位置里，<code>tin[p_i]</code> 落在子树区间的个数”。"
                  "答案就是 <code>F(r)-F(l-1)</code>。从 <code>t=1</code> 扫到 <code>n</code>，"
                  "每步把 <code>tin[p_t]</code> 在树状数组里 +1；每个询问拆成 <code>t=r</code> 和 "
                  "<code>t=l-1</code> 两个事件，按 <code>t</code> 排序后一边扫一边回答。"),
                P("复杂度 O((n+q) log n)。<b>为什么这样是对的？</b>因为树状数组里始终存着“前 <code>t</code> 个位置”"
                  "的顶点集合，而前缀相减正好划出 <code>[l,r]</code>；每个顶点只加一次，没有删除，"
                  "所以扫描线单调、事件顺序不会乱。"),
                P("因为排列 <code>p</code> 里每个顶点只出现一次，<code>F(r)-F(l-1)</code> 就是区间里落在子树内的"
                  "顶点个数；它只可能是非负整数，所以“<code>&gt;0</code>”和“存在”完全等价。"
                  "我们不需要知道具体是哪个顶点，也就不需要可持久化或线段树套线段树。"),
            ],
            diagram=DIAG("btree",
                         cap="第二组样例的树：节点标签是「顶点 [tin,tout]」。子树 2 是区间 [3,10]，子树 8 是 [9,10]",
                         root={"t": "1 [1,10]", "kids": [
                             {"t": "7 [2,10]", "kids": [
                                 {"t": "2 [3,10]", "kids": [
                                     {"t": "6 [4,5]", "kids": [{"t": "10 [5,5]"}]},
                                     {"t": "4 [6,8]", "kids": [{"t": "9 [7,7]"}, {"t": "3 [8,8]"}]},
                                     {"t": "8 [9,10]", "kids": [{"t": "5 [10,10]"}]},
                                 ]},
                             ]},
                         ]},
                         note="询问 (8,9,8)：位置 8、9 上是顶点 4、3，它们的 tin 是 6、8，都不在子树 8 的 [9,10] 里，所以答案是 NO。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

struct Fenwick {
    int n;
    vector<int> t;
    Fenwick(int n = 0) : n(n), t(n + 1, 0) {}
    void add(int i, int v) { for (; i <= n; i += i & -i) t[i] += v; }
    int sum(int i) const { int s = 0; for (; i > 0; i -= i & -i) s += t[i]; return s; }
    int range(int l, int r) const { return l > r ? 0 : sum(r) - sum(l - 1); }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    for (int tc = 0; tc < T; ++tc) {
        int n, q;
        cin >> n >> q;
        vector<vector<int>> g(n + 1);
        for (int i = 0; i < n - 1; ++i) {
            int u, v;
            cin >> u >> v;
            g[u].push_back(v);
            g[v].push_back(u);
        }
        vector<int> p(n + 1);
        for (int i = 1; i <= n; ++i) cin >> p[i];

        // 迭代 DFS 求 tin/tout，避免 n=1e5 的链把递归栈打爆
        vector<int> tin(n + 1), tout(n + 1), par(n + 1, 0), it(n + 1, 0);
        int timer = 0;
        vector<int> st;
        st.reserve(n);
        st.push_back(1);
        while (!st.empty()) {
            int u = st.back();
            if (it[u] == 0) tin[u] = ++timer;
            if (it[u] < (int)g[u].size()) {
                int v = g[u][it[u]++];
                if (v == par[u]) continue;
                par[v] = u;
                st.push_back(v);
            } else {
                tout[u] = timer;
                st.pop_back();
            }
        }

        // 每个询问拆成两个事件：t=r 加，t=l-1 减
        struct Ev { int t, sign, x, id; };
        vector<Ev> ev;
        ev.reserve(2 * q);
        vector<int> ans(q, 0);
        for (int i = 0; i < q; ++i) {
            int l, r, x;
            cin >> l >> r >> x;
            ev.push_back({r, +1, x, i});
            ev.push_back({l - 1, -1, x, i});
        }
        sort(ev.begin(), ev.end(), [](const Ev& a, const Ev& b) { return a.t < b.t; });

        Fenwick fw(n);
        int cur = 0;
        for (const auto& e : ev) {
            while (cur < e.t) {
                ++cur;
                fw.add(tin[p[cur]], 1);      // 把第 cur 个位置加入
            }
            ans[e.id] += e.sign * fw.range(tin[e.x], tout[e.x]);
        }

        for (int i = 0; i < q; ++i) cout << (ans[i] > 0 ? "YES" : "NO") << "\n";
        if (tc + 1 < T) cout << "\n";        // 样例在两组之间有空行
    }
    return 0;
}''',
            explain=[
                ("if (it[u] == 0) tin[u] = ++timer", "第一次进入 u 时盖时间戳；返回父节点后 it[u]>0，不会重复盖。"),
                ("tout[u] = timer", "离开 u 时子树已经走完，timer 停在子树最后一个点上，所以右端点是包含的。"),
                ("ev.push_back({r, +1, x, i})", "在扫到 r 时，树状数组里是前 r 个位置，取一次子树区间和。"),
                ("ev.push_back({l - 1, -1, x, i})", "在扫到 l-1 时再取一次，用减法把 [1,l-1] 的部分扣掉。"),
                ("while (cur < e.t)", "扫描指针只前进；同一个 t 的多个事件共享同一份树状数组。"),
                ("if (tc + 1 < T) cout << \"\\n\"", "样例输出在测试组之间有空行；CF 忽略多余空白，照抄不会错。"),
            ],
            pitfalls=[
                "把 <code>tout[u]</code> 写成 <code>timer-1</code>：子树会少掉最后一个点，链上的叶子最容易暴露。",
                "树状数组下标用 0：<code>i += i &amp; -i</code> 在 0 处死循环，所有 <code>tin</code> 必须落在 1..n。",
                "事件按 <code>t</code> 排序后忘了先加点再处理事件：<code>t</code> 时刻的树状数组必须包含第 <code>t</code> 个位置。",
                "多测没清空：<code>g</code>、<code>tin</code>、<code>tout</code>、树状数组都要按本组 n 重新开，不要沿用上一组。",
            ],
        ),

        PROB(
            name="Non-academic Problem",
            pid="1986F",
            rating=1900,
            link="https://codeforces.com/problemset/problem/1986/F",
            statement=[
                P("给一个 <code>n</code> 个点、<code>m</code> 条边的连通无向图，没有重边。"
                  "你可以<b>恰好删掉一条边</b>。删完之后，图可能变成若干个连通块；"
                  "数一数有多少对点 <code>(u,v)</code>（<code>u&lt;v</code>）还在同一个连通块里，"
                  "也就是它们之间还存在路径。求这个对数的最小值。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n,m</code>；"
                  "接下来 <code>m</code> 行是无向边 <code>u,v</code>。"
                  "<code>2≤n≤10⁵</code>，<code>n-1≤m≤min(10⁵, n(n-1)/2)</code>；"
                  "所有测试的 n 之和、m 之和都不超过 <code>2×10⁵</code>。保证图连通、无重边。"),
                P("<b>输出</b>：每组一行，删一条边后最少的连通点对数。"),
            ],
            sample_in=("6\n2 1\n1 2\n3 3\n1 2\n2 3\n1 3\n5 5\n1 2\n1 3\n3 4\n4 5\n5 3\n"
                       "6 7\n1 2\n1 3\n2 3\n3 4\n4 5\n4 6\n5 6\n5 5\n1 2\n1 3\n2 3\n2 4\n3 5\n"
                       "10 12\n1 2\n1 3\n2 3\n2 4\n4 5\n5 6\n6 7\n7 4\n3 8\n8 9\n9 10\n10 8"),
            sample_out="0\n3\n4\n6\n6\n21",
            hint=["删掉一条非桥边，图还是连通的，点对数一点没少；只有桥会把图切成两块。",
                  "删桥之后两块大小是 <code>s</code> 和 <code>n-s</code>，点对数是 "
                  "<code>C(s,2)+C(n-s,2)=C(n,2)-s(n-s)</code>。要让点对最少，就要让 <code>s(n-s)</code> 最大。"],
            idea=[
                P("先想清楚删一条边到底改变了什么。图本来是连通的，删掉一条边之后："
                  "如果这条边不是桥，图仍然连通，任意两点之间还有路，点对数还是 <code>C(n,2)</code>；"
                  "如果这条边是桥，图会分成两个连通块，块内部仍然互相可达，跨块的点对全部失联。"),
                P("所以答案只可能在桥里产生。设桥的一侧有 <code>s</code> 个点，另一侧有 <code>n-s</code> 个点，"
                  "删掉它之后的点对数是"),
                Q("<code>C(s,2) + C(n-s,2) = C(n,2) - s(n-s)</code>"),
                P("要让点数最少，就要让 <code>s(n-s)</code> 最大。这个式子在 <code>s</code> 越接近 "
                  "<code>n/2</code> 时越大——所以题目其实是在所有桥里，找一条“切得最均匀”的桥。"
                  "拿 <code>n=2</code> 试一下：唯一一条边就是桥，两边各 1 个点，"
                  "<code>C(1,2)+C(1,2)=0</code>，答案 0，样例第一组就是它。"),
                P("接下来是 Tarjan 求桥。对无向图做 DFS，记 <code>tin[u]</code> 为进入时间，"
                  "<code>low[u]</code> 为 <code>u</code> 的子树里能通过一条回边到达的最小 <code>tin</code>。"
                  "如果 <code>low[v] &gt; tin[u]</code>，说明从 <code>v</code> 的子树里没有任何路能绕过 "
                  "<code>(u,v)</code> 回到 <code>u</code> 或更上面，这条边就是桥。"),
                P("求桥的同时可以顺手求子树大小：在 DFS 返回时把 <code>sub[v]</code> 加到 <code>sub[u]</code> 上。"
                  "对桥 <code>(u,v)</code>，<code>v</code> 这一侧恰好就是 <code>sub[v]</code> 个点。"
                  "于是每找到一条桥，就用 <code>s=sub[v]</code> 更新一次 <code>s(n-s)</code> 的最大值。"),
                P("最后输出 <code>C(n,2) - best</code>。<code>best</code> 初始为 0：如果一条桥都没有，"
                  "就相当于“删哪条都不影响”，答案正是 <code>C(n,2)</code>。"),
                P("复杂度：DFS 一次 O(n+m)，每条桥 O(1) 更新，总 O(n+m)，空间 O(n+m)。"
                  "题目保证图连通，所以从 1 开始一次 DFS 就能覆盖所有点，不需要再套一层循环。"
                  "但多测时一定要把 <code>g</code> 按本组 n 重开，别让上一组的边留下来。"),
            ],
            diagram=DIAG("compare",
                         cap="样例第 3 组的图（n=5）：删非桥 3-4 图仍连通；删桥 1-3 才分成 3+2 两块",
                         left=("删非桥：3-4",
                               ["图仍然连通",
                                "点对数 C(5,2)=10",
                                "不可能比删桥更小"]),
                         right=("删桥：1-3",
                                ["分成 {3,4,5} 与 {1,2}",
                                 "C(3,2)+C(2,2)=3+1=4",
                                 "所有桥里取最小 → 4"]),
                         note="另一条桥 1-2 只切出 1 和 4，点对数是 6，比 4 大；所以答案是 4。"),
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
        vector<vector<pair<int, int>>> g(n + 1);   // (邻居, 边编号)
        for (int i = 0; i < m; ++i) {
            int u, v;
            cin >> u >> v;
            g[u].push_back({v, i});
            g[v].push_back({u, i});
        }

        vector<int> tin(n + 1, 0), low(n + 1, 0), sub(n + 1, 0);
        vector<int> par(n + 1, 0), pe(n + 1, -1), it(n + 1, 0);
        long long best = 0;
        int timer = 0;

        // 迭代 DFS：手动栈，避免 1e5 的链把递归栈打爆
        vector<int> st;
        st.push_back(1);
        tin[1] = low[1] = ++timer;
        sub[1] = 1;

        while (!st.empty()) {
            int u = st.back();
            if (it[u] < (int)g[u].size()) {
                auto [v, id] = g[u][it[u]++];
                if (id == pe[u]) continue;          // 只跳过“来的那条边”
                if (!tin[v]) {
                    par[v] = u;
                    pe[v] = id;
                    tin[v] = low[v] = ++timer;
                    sub[v] = 1;
                    st.push_back(v);
                } else {
                    low[u] = min(low[u], tin[v]);   // 回边
                }
            } else {
                st.pop_back();
                if (par[u]) {
                    sub[par[u]] += sub[u];
                    low[par[u]] = min(low[par[u]], low[u]);
                    if (low[u] > tin[par[u]]) {     // (par[u], u) 是桥
                        long long s = sub[u];
                        best = max(best, s * ((long long)n - s));
                    }
                }
            }
        }

        long long total = 1LL * n * (n - 1) / 2;
        cout << total - best << "\n";
    }
    return 0;
}''',
            explain=[
                ("if (id == pe[u]) continue", "无向图存双向边，只能跳过“父亲过来的那条边”；用边编号判断，重边也不会误跳过。"),
                ("low[u] = min(low[u], tin[v])", "遇到已访问的祖先，说明子树能绕回去，用 tin[v] 更新 low。"),
                ("st.pop_back(); if (par[u]) ...", "u 的子树处理完了，先把 sub[u] 交给父亲，再用 low[u] 判断父亲边是不是桥。"),
                ("low[u] > tin[par[u]]", "v 的子树没有任何路能回到 par[u] 或更上方，说明这条边一旦删掉就断开——桥的定义。"),
                ("best = max(best, s * (n - s))", "删桥后的点对数是 C(n,2)-s(n-s)，所以要让 s(n-s) 最大。"),
                ("long long total, s", "n=1e5 时 C(n,2)≈5×10⁹，int 存不下。"),
            ],
            pitfalls=[
                "只枚举桥却把非桥也当成“断开”：删非桥图仍连通，点对数是 <code>C(n,2)</code>。",
                "没有桥时输出 0：<code>best</code> 初始为 0，答案应该是 <code>C(n,2)-0=C(n,2)</code>。",
                "<code>C(n,2)</code> 用 int：n=1e5 时是 4,999,950,000，直接溢出成负数。",
                "用递归 Tarjan：1e5 个点的链会爆栈；要么写迭代版，要么在本地开大栈（提交时不可控）。",
            ],
        ),

        PROB(
            name="The Great Equalizer",
            pid="1862G",
            rating=2000,
            link="https://codeforces.com/problemset/problem/1862/G",
            statement=[
                P("有一个设备，输入一个整数数组后反复执行："),
                L([
                    "把当前数组按非降序排序，并去重（每个值只留一个）。",
                    "如果当前长度等于 1，设备停止，输出这个数。",
                    "否则，设当前长度为 <code>n</code>，给第 <code>i</code> 个元素（<b>从 0 开始编号</b>）"
                    "加上 <code>n-i</code>，然后回到第一步。",
                ]),
                P("现在给一个长度为 <code>n</code> 的数组 <code>a</code>，以及 <code>q</code> 次操作："
                  "把 <code>a_i</code> 赋值为 <code>x</code>。每次操作后，把当前数组喂给设备，"
                  "求设备的输出。注意每次操作只改数组，设备运行期间数组不变。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行 <code>n</code> 个整数；"
                  "第三行 <code>q</code>，接下来 <code>q</code> 行每行 <code>i,x</code>。"
                  "<code>1≤n,q≤2×10⁵</code>，<code>1≤a_i,x≤10⁹</code>，所有测试的 n 之和、q 之和都不超过 <code>2×10⁵</code>。"),
                P("<b>输出</b>：每组数据输出一行，<code>q</code> 个整数，表示每次操作后设备的输出。"),
            ],
            sample_in=("4\n3\n2 4 8\n3\n1 6\n2 10\n3 1\n5\n1 2 2 2 2\n1\n5 3\n2\n5 6\n7\n"
                       "1 2\n1 7\n1 7\n2 5\n1 2\n2 7\n2 2\n5\n2 5 1 10 6\n10\n1 7\n4 8\n2 5\n"
                       "1 4\n2 8\n3 4\n1 9\n3 7\n3 4\n3 1"),
            sample_out=("10 12 15 \n4 \n10 8 8 9 8 12 2 \n14 12 12 11 11 10 11 10 11 14 "),
            hint=["先手玩几个小数组，猜一猜设备最终输出只跟“最大值”和“最大相邻差”有关。",
                  "把一轮操作写成公式：去重后 <code>x_i</code> 加上 <code>n-i</code>，"
                  "相邻差会变成原来的差减 1，最大值加 1。"],
            idea=[
                P("先别急着上数据结构，手玩一下。样例第一步 <code>[6,4,8]</code> 排完序是 <code>[4,6,8]</code>，"
                  "加 <code>3,2,1</code> 得 <code>[7,8,9]</code>，再加 <code>3,2,1</code> 得 <code>[10,10,10]</code>，"
                  "去重后只剩 <code>[10]</code>。答案是 10。"),
                P("10 从哪来？原来的最大值是 8，最大相邻差是 <code>max(6-4,8-6)=2</code>，"
                  "<code>8+2=10</code>。再看第二个询问 <code>[6,10,8]</code>：排序 <code>[6,8,10]</code>，"
                  "最大 10，最大相邻差 2，答案 12——也等于 <code>10+2</code>。这不是巧合。"),
                P("把一轮操作写成公式。设去重排序后是 <code>x_0&lt;x_1&lt;...&lt;x_{k-1}</code>，"
                  "当前长度是 <code>k</code>。第 <code>i</code> 个元素加 <code>k-i</code>，得到 "
                  "<code>y_i=x_i+(k-i)</code>。于是："),
                L([
                    "最大值：<code>y_{k-1}=x_{k-1}+1</code>，每轮加 1。",
                    "相邻差：<code>y_{i+1}-y_i=(x_{i+1}-x_i)-1</code>，每轮减 1。",
                    "如果某个差原来是 1，减完变成 0，两个数相等，去重后并成一个；"
                    "去重只会消掉 0，不会制造更大的差。",
                ]),
                P("所以每一轮，<b>最大值加 1，最大相邻差减 1</b>。经过“最大相邻差”那么多轮，"
                  "最大相邻差变成 0，所有数相等，设备停止。最终值就是"
                  "<code>max(a)+maxgap(a)</code>。"),
                P("拿 <code>[1,2,3,10]</code> 验一下。排序后相邻差是 <code>1,1,7</code>，最大值 10，"
                  "最大相邻差 7。第一轮加 <code>4,3,2,1</code> 得 <code>[5,5,5,11]</code>，"
                  "去重成 <code>[5,11]</code>，最大值 11、最大差 6；之后每轮最大值加 1、差减 1，"
                  "走 6 轮后相等，最终 <code>11+6=17</code>，和一开始的 <code>10+7</code> 一致。"
                  "中间去重并没有制造出更大的差——它只把差为 0 的那些位置并掉。"),
                P("严格说，去重只发生在 <code>y_i=y_{i+1}</code>（也就是原差为 1）的地方；"
                  "合并之后，新的相邻差仍然是某个 <code>g_j-1</code>，不会超过原来的最大差减 1。"
                  "所以“最大差每轮减 1”这条性质不会被去重破坏，答案公式才成立。"),
                P("剩下的就是维护这两个量。用 <code>set</code> 存所有不同的值，"
                  "用 <code>multiset</code> 存相邻两个不同值的差（每种差各存一份）。"
                  "修改 <code>a_i</code> 时，先把旧值删掉、把新值插进去；"
                  "只有旧值/新值前后的那几对相邻关系会变，其它差原封不动。"
                  "最大值就是 <code>set</code> 的最后一个元素，最大相邻差就是 <code>multiset</code> 的最后一个元素。"),
                P("注意重复元素：一个值可能出现很多次，删掉其中一个时集合里的“不同值”不一定少。"
                  "所以要再用一个 <code>map</code> 记每个值出现次数，次数归零时才真的从 <code>set</code> 里删。"),
            ],
            diagram=DIAG("matrix",
                         cap="样例第一步：a=[6,4,8] 去重排序成 [4,6,8]，最大值 8，最大相邻差 2，答案 8+2=10",
                         head_row=["1", "2", "3"],
                         head_col=["值", "相邻差"],
                         rows=[["4", "6", "8"], ["—", "2", "2"]],
                         hl=[(1, 1), (1, 2)],
                         note="下一轮 [7,8,9]：最大值 9，最大相邻差 1；再下一轮 [10,10,10]，差为 0，停止，输出 10。"),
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
        vector<int> a(n + 1);
        map<int, int> cnt;          // 每个值出现几次
        set<int> vals;              // 所有不同的值
        multiset<int> gaps;         // 相邻不同值的差，每种差各一份

        auto addVal = [&](int x) {
            if (cnt[x]++ == 0) {                 // 第一次出现这个值
                auto it = vals.lower_bound(x);
                if (it != vals.begin() && it != vals.end()) {
                    auto pr = prev(it);
                    gaps.erase(gaps.find(*it - *pr));   // 原来的跨距被拆开
                }
                if (it != vals.begin()) {
                    auto pr = prev(it);
                    gaps.insert(x - *pr);
                }
                if (it != vals.end()) gaps.insert(*it - x);
                vals.insert(x);
            }
        };
        auto delVal = [&](int x) {
            if (--cnt[x] == 0) {                 // 这个值彻底消失
                auto it = vals.find(x);
                auto nx = next(it);
                bool hp = (it != vals.begin());
                bool hn = (nx != vals.end());
                if (hp && hn) {
                    auto pr = prev(it);
                    gaps.erase(gaps.find(x - *pr));
                    gaps.erase(gaps.find(*nx - x));
                    gaps.insert(*nx - *pr);      // 左右并成一段
                } else if (hp) {
                    auto pr = prev(it);
                    gaps.erase(gaps.find(x - *pr));
                } else if (hn) {
                    gaps.erase(gaps.find(*nx - x));
                }
                vals.erase(it);
            }
        };

        for (int i = 1; i <= n; ++i) {
            cin >> a[i];
            addVal(a[i]);
        }

        int q;
        cin >> q;
        while (q--) {
            int i, x;
            cin >> i >> x;
            delVal(a[i]);
            a[i] = x;
            addVal(x);

            long long ans = *vals.rbegin();           // 最大值
            if (!gaps.empty()) ans += *gaps.rbegin(); // 最大相邻差
            cout << ans << (q ? ' ' : '\n');
        }
    }
    return 0;
}''',
            explain=[
                ("if (cnt[x]++ == 0)", "只有这个值第一次出现时，才需要改动 set 和相邻差；重复值不影响有序结构。"),
                ("if (--cnt[x] == 0)", "删到 0 次才从 set 里删；否则只减计数，相邻差不变。"),
                ("gaps.erase(gaps.find(*it - *pr))", "用 find 只删一个；直接 erase 值会把所有相同的差全删掉。"),
                ("gaps.insert(*nx - *pr)", "中间的值消失后，左右两个邻居变成相邻，补上新的差。"),
                ("long long ans = *vals.rbegin()", "答案是最大值 + 最大相邻差；两个 1e9 相加要用 long long。"),
                ("cout << ans << (q ? ' ' : '\\n')", "同一组数据输出一行，最后一个数后面换行，避免行末多空格。"),
            ],
            pitfalls=[
                "用 <code>set</code> 存相邻差：两个不同的相邻对可能差相同，<code>set</code> 会去重，答案偏小。",
                "删除时写 <code>gaps.erase(value)</code>：会把所有等于这个值的差都删掉，只能 <code>erase(find(value))</code>。",
                "<code>n=1</code> 时 <code>gaps</code> 为空，直接取 <code>*gaps.rbegin()</code> 会崩；要判空。",
                "忘了处理重复元素：删掉一个值但计数没归零，却把它从 <code>set</code> 里删了，后面的相邻差全错。",
            ],
        ),

        PROB(
            name="Li Hua and Array",
            pid="1797E",
            rating=2300,
            link="https://codeforces.com/problemset/problem/1797/E",
            statement=[
                P("给一个长度为 <code>n</code> 的数组 <code>a</code>，以及 <code>m</code> 次操作。"
                  "其中 <code>φ(x)</code> 是欧拉函数，表示 <code>1..x</code> 里与 <code>x</code> 互质的数的个数。"
                  "约定 <code>φ(1)=1</code>。"),
                L([
                    "<code>1 l r</code>：对每个 <code>x∈[l,r]</code>，令 <code>a_x = φ(a_x)</code>。这会真的修改数组。",
                    "<code>2 l r</code>：求最少需要多少次“单点取 φ”，才能让 <code>a_l,...,a_r</code> 全部相等。"
                    "每次可以选区间里任意一个位置做一次 <code>a_x = φ(a_x)</code>。"
                    "这个询问是独立的，不会修改数组。",
                ]),
                P("<b>输入</b>：第一行 <code>n,m</code>；第二行 <code>n</code> 个整数 <code>a_i</code>；"
                  "接下来 <code>m</code> 行，每行 <code>t,l,r</code>。"
                  "<code>1≤n,m≤10⁵</code>，<code>1≤a_i≤5×10⁶</code>。"),
                P("<b>输出</b>：对每个 <code>t=2</code> 的操作，输出一行答案。"),
            ],
            sample_in="5 4\n8 1 6 3 7\n2 1 5\n2 3 4\n1 1 3\n2 3 4",
            sample_out="10\n2\n1",
            hint=["把每个数反复取 φ 的链画出来：<code>8→4→2→1</code>，<code>7→6→2→1</code>。"
                  "所有链最终都到 1，它们拼成一棵以 1 为根的树。",
                  "区间询问要让所有数走到同一个公共祖先；最优目标是它们在这棵树上的 LCA，"
                  "代价是深度和减去 <code>len×depth(LCA)</code>。"],
            idea=[
                P("先把 φ 链画出来。对 <code>8</code>：<code>8→4→2→1</code>；对 <code>6</code>：<code>6→2→1</code>；"
                  "对 <code>3</code>：<code>3→2→1</code>；对 <code>7</code>：<code>7→6→2→1</code>。"
                  "因为 <code>x&gt;1</code> 时 <code>φ(x)&lt;x</code>，所以一直取下去一定会到 1，不会成环。"),
                P("把所有数当成节点，令 <code>x</code> 的父亲是 <code>φ(x)</code>（<code>x&gt;1</code>），"
                  "就得到一棵以 1 为根的树，叫它 <b>φ 树</b>。"
                  "一次操作 <code>a_x=φ(a_x)</code>，在树上看就是<b>往上走一步到父亲</b>。"),
                P("第二个询问要选一个目标值 <code>c</code>，让区间里每个数都走到 <code>c</code>。"
                  "能走到的 <code>c</code> 必须是所有 <code>a_i</code> 的公共祖先。"
                  "走到 <code>c</code> 的总代价是 "
                  "<code>Σ(depth(a_i)-depth(c))</code>，其中 <code>depth(1)=0</code>。"),
                P("这个代价随 <code>depth(c)</code> 增大而减小，所以要让 <code>c</code> 尽可能深。"
                  "最深的公共祖先就是 LCA。于是"),
                Q("<code>answer = Σdepth(a_i) - len × depth(LCA)</code>"),
                P("接下来要支持两个操作：区间每个数往上走一步；区间查询深度和与 LCA。"
                  "用线段树，每个节点存 <code>sumDepth</code> 和 <code>LCA</code>。"
                  "合并两个儿子时，深度和直接相加，LCA 用“先爬到同一深度、再一起往上爬”求。"
                  "因为 φ 链最长只有 23 步（<code>a_i≤5×10⁶</code>），单次 LCA 很便宜。"),
                P("修改怎么办？如果每次真的把区间里每个数都改一遍，最坏 O(nm)。"
                  "但每个数最多走 23 步就到 1，到了 1 之后 <code>φ(1)=1</code>，再怎么改都不变。"
                  "所以总的有效修改次数不超过 <code>23n</code>。"),
                P("用一个并查集维护“下一个还没到 1 的位置”：修改区间 <code>[l,r]</code> 时，"
                  "从 <code>find(l)</code> 开始，每次处理一个位置、在线段树上做单点更新；"
                  "如果这个位置变成 1，就把它从并查集里删掉（指向下一个位置）。"
                  "这样每个位置只会被真正处理 23 次左右，其余全是并查集的跳跃。"),
                P("复杂度这样算：预处理 φ 和深度 O(A log log A)，建树 O(n)；"
                  "每个位置最多被真正修改 23 次，每次在线段树上 O(log n) 且合并 LCA 至多爬 23 步；"
                  "每次询问 O(log n) 段、每段合并一次 LCA。"
                  "总修改次数 ≤23n，所以整体是 O((n log A + m) log n · log A) 量级，"
                  "但那个 log A 只有 23，常数很小。"),
                P("为什么不能给线段树打一个“整体取 φ”的懒标记？因为 φ 不是线性函数："
                  "<code>φ(x+y)</code> 既不等于 <code>φ(x)+φ(y)</code>，也不能从区间的 "
                  "<code>sumDepth</code> 和 LCA 反推出“整体再取一次 φ”之后的新值。"
                  "换句话说，这个修改不满足“标记可以合并”的前提，只能老老实实落到每个位置上；"
                  "能优化的只有“已经到 1 的位置不用再动”，这正是并查集做的事。"),
                P("<b>这里有一个真实的坑：</b>并查集的 <code>find</code> 不要写成递归。"
                  "连续 1e5 个 1 会让并查集形成一条长链，递归直接爆栈；"
                  "写成迭代 + 路径压缩，或者用“路径折半”，才稳。"),
            ],
            diagram=DIAG("mtree",
                         cap="样例里的 φ 树：8→4→2→1，7→6→2→1，6→2，3→2。括号里是到 1 的步数（深度）",
                         root={"t": "1 (d=0)", "kids": [
                             {"t": "2 (d=1)", "kids": [
                                 {"t": "4 (d=2)", "kids": [{"t": "8 (d=3)"}]},
                                 {"t": "6 (d=2)", "kids": [{"t": "7 (d=3)"}]},
                                 {"t": "3 (d=2)"},
                             ]},
                         ]},
                         note="询问 [1,5] 的 LCA 是 1，深度和 3+0+2+2+3=10，答案 10-5×0=10；询问 [3,4] 的 LCA 是 2，深度和 2+2=4，答案 4-2×1=2。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXA = 5000000;
int phi[MAXA + 1];
unsigned char dep[MAXA + 1];   // 到 1 的步数，最大 23

int lcaVal(int a, int b) {
    if (a == 0) return b;       // 0 表示“空”，线段树的单位元
    if (b == 0) return a;
    while (dep[a] > dep[b]) a = phi[a];
    while (dep[b] > dep[a]) b = phi[b];
    while (a != b) {
        a = phi[a];
        b = phi[b];
    }
    return a;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    // 线性筛的写法之外，这种埃氏筛求 φ 也足够快：O(A log log A)
    for (int i = 0; i <= MAXA; ++i) phi[i] = i;
    for (int i = 2; i <= MAXA; ++i) {
        if (phi[i] == i) {                       // i 是质数
            for (int j = i; j <= MAXA; j += i)
                phi[j] -= phi[j] / i;
        }
    }
    dep[1] = 0;
    for (int i = 2; i <= MAXA; ++i) dep[i] = dep[phi[i]] + 1;

    int n, m;
    cin >> n >> m;
    vector<int> a(n + 1);
    for (int i = 1; i <= n; ++i) cin >> a[i];

    // 迭代线段树：sumDepth + LCA
    int size = 1;
    while (size < n) size <<= 1;
    vector<long long> sum(2 * size, 0);
    vector<int> lc(2 * size, 0);
    for (int i = 0; i < n; ++i) {
        sum[size + i] = dep[a[i + 1]];
        lc[size + i] = a[i + 1];
    }
    for (int i = size - 1; i >= 1; --i) {
        sum[i] = sum[2 * i] + sum[2 * i + 1];
        lc[i] = lcaVal(lc[2 * i], lc[2 * i + 1]);
    }

    auto update = [&](int pos, int val) {       // pos 从 1 开始
        int idx = size + pos - 1;
        sum[idx] = dep[val];
        lc[idx] = val;
        for (idx >>= 1; idx; idx >>= 1) {
            sum[idx] = sum[2 * idx] + sum[2 * idx + 1];
            lc[idx] = lcaVal(lc[2 * idx], lc[2 * idx + 1]);
        }
    };

    auto query = [&](int l, int r) {            // 返回 {深度和, 区间 LCA}
        long long s = 0;
        int L = 0;
        for (l += size - 1, r += size - 1; l <= r; l >>= 1, r >>= 1) {
            if (l & 1) {
                s += sum[l];
                L = lcaVal(L, lc[l]);
                ++l;
            }
            if (!(r & 1)) {
                s += sum[r];
                L = lcaVal(L, lc[r]);
                --r;
            }
        }
        return pair<long long, int>(s, L);
    };

    // 并查集：nxt[i] 指向 >= i 的第一个“还没到 1”的位置
    vector<int> nxt(n + 2);
    for (int i = 1; i <= n + 1; ++i) nxt[i] = i;
    auto find = [&](int x) {
        int r = x;
        while (nxt[r] != r) r = nxt[r];
        while (nxt[x] != x) {                   // 迭代路径压缩，避免爆栈
            int y = nxt[x];
            nxt[x] = r;
            x = y;
        }
        return r;
    };
    for (int i = n; i >= 1; --i) {
        if (a[i] == 1) nxt[i] = i + 1;
    }

    while (m--) {
        int t, l, r;
        cin >> t >> l >> r;
        if (t == 1) {
            int i = find(l);
            while (i <= r) {
                a[i] = phi[a[i]];
                update(i, a[i]);
                if (a[i] == 1) nxt[i] = i + 1; // 之后不用再处理它
                i = find(i + 1);
            }
        } else {
            auto [s, L] = query(l, r);
            cout << s - 1LL * (r - l + 1) * dep[L] << "\n";
        }
    }
    return 0;
}''',
            explain=[
                ("dep[i] = dep[phi[i]] + 1", "φ 树下 x 的父亲是 φ(x)，深度就是走到 1 的步数。"),
                ("while (dep[a] > dep[b]) a = phi[a]; while (a != b) ...", "先把深的爬到同一层，再一起往上爬，第一次相遇就是 LCA。"),
                ("sum[i] = sum[2*i] + sum[2*i+1]", "线段树合并：深度和直接相加，LCA 用 lcaVal 合并。"),
                ("nxt[i] = i + 1", "值变成 1 之后永远不变，从并查集里删掉，后续修改直接跳过。"),
                ("while (nxt[r] != r) r = nxt[r]", "迭代找根；再走一遍把路径上的点全指向根，均摊近 O(1)。"),
                ("s - 1LL * len * dep[L]", "答案是 Σdepth - len×depth(LCA)；用 long long 防溢出。"),
            ],
            pitfalls=[
                "以为目标可以选任意值：φ 只能往上走，目标必须是公共祖先，LCA 才是最优。",
                "深度和下标从 0 开始：<code>depth(1)=0</code>，别把 1 的深度写成 1，否则答案整体多 <code>len</code>。",
                "φ 只预处理到 n：<code>a_i</code> 可以到 5e6，必须预处理到 <code>MAXA=5×10⁶</code>。",
                "递归 <code>find</code> 或递归 DFS：1e5 个 1 的长链会爆栈，迭代更稳。",
            ],
        ),

    ],

    warn=[
        "DFS 序的 <code>tout</code> 是“离开时的 timer”，是闭区间右端；写成开区间会多算或少算一个点。",
        "树状数组下标从 1 开始：<code>tin</code>、事件里的位置、BIT 的下标全部要落在 1..n，出现 0 就会死循环。",
        "1986F 里删掉非桥边，图仍然连通，点对数是 <code>C(n,2)</code>，不是 0；先求桥再谈最优。",
        "1862G 的相邻差要用 <code>multiset</code> 存“每种差各一个”，删除时只能删一个；用 <code>set</code> 会把重复的差吃掉。",
        "1797E 的并查集 <code>find</code> 不要写成递归：连续 1e5 个 1 会形成长链，递归直接爆栈；"
        "并且 φ 和深度要预处理到 <code>5×10⁶</code>（<code>a_i</code> 的最大值），不是只到 n。",
    ],

    math=MATH(
        "三个上界：log n、5×10⁹ 与 23",
        [P("这一节的三类复杂度/溢出都藏在“上界”里。先看树状数组：每次 <code>i += i &amp; -i</code> "
           "至少把最低位的 1 往左推一位，所以最多 O(log n) 步；<code>i -= i &amp; -i</code> 同理。"),
         P("再看 1986F 的点对数。n 个点的无向图里，最多有 <code>C(n,2)=n(n-1)/2</code> 对点。"
           "n=10⁵ 时这是 <code>4,999,950,000</code>，已经超过 32 位有符号 int 的 <code>2,147,483,647</code>。"
           "所以答案、<code>s*(n-s)</code>、前缀和一律 <code>long long</code>。"),
         P("最后看 φ 链。对 <code>x≤5×10⁶</code>，实测最长链是 23 步（<code>4227137</code> 这条），"
           "平均约 18 步。这解释了为什么 1797E 可以“暴力往上走”：每个位置最多被改 23 次，"
           "总修改次数不超过 <code>23n</code>。"),
         T(["量", "公式 / 实测", "量级"], [
             ["树状数组单次操作", "二进制中 1 的个数 ≤ log₂n+1", "≤ 18 步（n=1e5）"],
             ["n 点图的点对数", "C(n,2)=n(n-1)/2", "≈5.0×10⁹（n=1e5）"],
             ["int 上限", "2³¹−1", "2.147×10⁹"],
             ["φ 链最长（x≤5e6）", "实测", "23 步"],
             ["φ 链平均（x≤5e6）", "实测", "约 18 步"],
         ]),
         P("记三条线：<b>BIT 的操作是 log 级；点对数过 2×10⁹ 必须 long long；φ 链只有二十几步，"
           "所以“每个位置最多改二十几次”是可以拿来算复杂度的。</b>")],
    ),

    reproduce=[
        "拿 1899G 第二组样例的树，自己在纸上跑一遍 DFS，写出 10 个点的 <code>tin/tout</code>，"
        "再和题解里的表对；然后回答 <code>(8,9,8)</code> 和 <code>(9,9,2)</code> 两个询问。",
        "用 8 个随机数造一组单点加/前缀和操作，先手算，再用本节 walk 的完整程序跑；"
        "把 <code>bit</code> 改成 <code>int</code> 试试能不能溢出。"
        "然后对 1862G 直接模拟设备（排序、去重、加 n..1），和“最大值 + 最大相邻差”的公式在小数组上对拍，"
        "重点试有重复元素和 n=1 的情况。",
        "对 1986F，写一个 O(m(n+m)) 的暴力：枚举删哪条边、BFS 数连通块，和 Tarjan 版本在 n≤8 的随机图上对拍。",
        "对 1797E，把 <code>8,1,6,3,7</code> 的 φ 链画出来，手算三次询问的答案；"
        "再把样例输入跑一遍，确认输出是 <code>10,2,1</code>。",
    ],

    think=[
        ("为什么 DFS 序能把子树变成区间，而 BFS 序不行？",
         "<b>结论</b>：DFS 是“一条路走到黑”，进入一棵子树后会把它的所有后代连续走完；"
         "BFS 按层扩展，会把不同子树的同层节点混在一起。"
         "<b>理由</b>：区间要求“子树内”的节点在序列里连续；DFS 的递归栈保证了这种连续性，BFS 的队列不保证。"
         "<b>常见错路</b>：只记了“DFS 序”这个词，却用 BFS 求 <code>tin</code>，"
         "然后发现子树查询的区间里混进了别人。"),
        ("离线为什么按右端点排，而不是按左端点？",
         "<b>结论</b>：因为本题的加点方向是从左到右，按右端点排能让“已加入的点”恰好是前缀；"
         "按左端点排会得到后缀，要么倒着扫，要么需要删除。"
         "<b>理由</b>：扫描线的本质是让数据结构的修改顺序和查询需要的前缀一致；"
         "哪个端点能让修改单调，就按哪个排。"
         "<b>常见错路</b>：背了一个“按右端点排序”的模板，遇到“查询 <code>[l,n]</code>”的题也照套，"
         "结果加的是前缀、查的是后缀。"),
        ("1986F 里，为什么只考虑桥？删非桥边会不会反而更优？",
         "<b>结论</b>：不会。删非桥边图仍然连通，任意两点之间还有路，点对数就是 <code>C(n,2)</code>，"
         "这是“不减少”的情况；只有删桥才会把图分成两块，减少跨块的点对。"
         "<b>理由</b>：连通点对数 = 各连通块内部点对数之和；删非桥不改变连通块划分，"
         "删桥才会把一块拆成两块。"
         "<b>常见错路</b>：枚举所有边算删除后的连通块，O(m(n+m)) 超时；"
         "或者忘了“没有桥”时答案就是 <code>C(n,2)</code>，把 <code>best</code> 初始成 0 后输出 0。"),
        ("1797E 里，为什么答案是 <code>Σdepth(a_i) − len×depth(LCA)</code>，而不是选最小值或中位数？",
         "<b>结论</b>：因为操作只能让数沿着 φ 链往上走，所有数最终能到达的公共位置，"
         "必须是它们在 φ 树上的公共祖先；代价是每个数走的步数之和。"
         "<b>理由</b>：走到公共祖先 <code>c</code> 的代价是 <code>Σ(depth(a_i)-depth(c))</code>，"
         "它随 <code>depth(c)</code> 增大而减小，所以选最深的公共祖先，也就是 LCA。"
         "<b>常见错路</b>：把问题当成“把区间变成中位数”的绝对值问题；"
         "但 φ 只能往上走，不是任意加减，选最小/中位数根本没有意义。"),
    ],

    refs=[
        "DFS 序与树状数组：本课程《算竞教程》中“树链剖分 / 欧拉序”一节的前置内容。",
        "Codeforces 题单：<a href=\"https://codeforces.com/problemset?tags=data%20structures\" target=\"_blank\" rel=\"noopener\">data structures</a>。",
    ],
)
