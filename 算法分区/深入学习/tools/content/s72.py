# -*- coding: utf-8 -*-
"""第 7 节 · 并查集与树：连通块、路径与离线"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SECTION = LESSON(
    id=72,
    title="并查集与树：连通块、路径与离线",
    level="CF1700–2000",
    summary=("并查集不只是「连边判连通」：带权版本维护两个数的差，树上的逆序 DFS 维护子树，"
             "而「按位分组」本质也是在划等价类。这一节用四道真题，练怎么把一句话翻译成一个等价关系。"),
    minutes=150,
    tags=["并查集", "带权并查集", "树上 DFS", "按位分组"],

    intro=[
        P("这一节要解决的问题其实只有一个：<b>题目里的那句话，到底在说哪些元素「一样」</b>。"
          "并查集你早就会写了——<code>fa[]</code> 数组、<code>find</code>、<code>union</code>，十行代码。"
          "但赛场上难的从来不是写它，而是两件事：认出「这题在维护等价类」，"
          "以及决定「等价类里还要额外记什么」。"),
        L([
            "<b>信号 1</b>：条件长成「<code>x</code> 比 <code>y</code> 前面 <code>d</code> 米」「两个数差 <code>d</code>」，"
            "问能不能同时满足。→ 带权并查集，边权是<b>差值</b>。",
            "<b>信号 2</b>：一棵树上剪掉若干条边，让每个连通块满足某个大小。→ 自底向上，"
            "维护「还没被剪走的子树大小」。",
            "<b>信号 3</b>：树上一条路径，问「路径上有没有一段连续子段和等于 <code>k</code>」。"
            "→ 路径压成前缀和之差，维护前缀的最小/最大。",
            "<b>信号 4</b>：可以交换两个元素，条件写成了「异或小于 4」这种位运算。"
            "→ 先验证这个关系是不是等价关系，是的话直接按位分组。",
        ]),
        P("四道题按难度排下来：1850H 是带权并查集的模板题，1833G 换成树上的贪心，"
          "1843F1 把路径压成前缀，最后一道 1971G 是「挑战」——它一行并查集都不用写，"
          "但考的是同一件事：<b>先把「能互相换」证明成一个等价类，再想怎么在类里排</b>。"
          "把它放最后，是因为做完前三题你的手会自动去找 <code>fa[]</code>，"
          "而这道题恰好提醒你：等价类不一定非得用并查集来算。"),
        P("两张推导卡分别回答两个「为什么」：为什么一个 <code>fa[]</code> 就能代表等价类；"
          "带权并查集里那条边的权为什么是「差值」而不是「坐标」。落地卡给一份能背下来的带权并查集模板，"
          "玩具数据就是 1850H 的前两组样例——五个士兵、四条条件，手算得出来。"),
    ],

    derives=[
        DERIVE(
            "并查集维护的是等价类",
            [P("刚学并查集的时候，很多人以为它的用途是「判断图上两点连不连通」。"
               "可 1971G 里根本没有图，只有一句「<code>a_i XOR a_j &lt; 4</code> 就能交换」；"
               "1833G 里是一棵树。它们和并查集到底有什么关系？")],
            [
                ("先看这个关系够不够「等价」",
                 [P("并查集能维护的关系，必须同时满足三条：<b>自反</b>（自己和自己有关系）、"
                    "<b>对称</b>（<code>a</code> 和 <code>b</code> 有关系，<code>b</code> 和 <code>a</code> 也有）、"
                    "<b>传递</b>（<code>a~b</code> 且 <code>b~c</code> 推出 <code>a~c</code>）。"
                    "满足这三条的关系叫<b>等价关系</b>，它把元素切成一个个互不相交的类。"),
                  P("拿 1971G 的条件试一下：<code>a XOR b &lt; 4</code>。自反——自己异或是 0，"
                    "0 小于 4；对称——异或可交换；传递——两个数的第 2 位及以上相同，这个性质当然能传下去。"
                    "三条全过，所以可以合。"),
                  P("再看一个反例：「<code>a</code> 比 <code>b</code> 小」。自反就不成立，"
                    "所以「谁比谁小」永远不能直接塞进并查集——真塞进去，它会把两个不可比的元素宣布成「同类」。")],
                 [P("这一步不是形式主义。很多题 WA 在「想当然地合并」，说到底就是关系不传递，"
                    "而并查集把不该合的合了，后面对答案的判断全歪。")]),
                ("一个类只留一个代表，其余全指向它",
                 [P("等价类里挑一个元素当<b>代表</b>（也就是树根）。同一类的其他元素不用互相认识，"
                    "只要都指到同一个代表就够了——这就是 <code>fa[]</code> 那棵树的来历。"),
                  P("<code>find(x)</code> 沿 <code>fa</code> 一路往上走到根，返回的就是 <code>x</code> 所在类的编号。"
                    "要知道两个元素在不在同一个类，只要比较两次 <code>find</code> 的返回值，"
                    "完全不需要知道它们之间具体是怎么连起来的。")],
                 [P("「不需要知道具体怎么连」是并查集最值钱的地方：它只保留「同不同类」这一位信息，"
                    "所以合并只是改一个指针，而不是把两个集合的元素两两连一遍。")]),
                ("路径压缩：把这一次的代价摊到以后所有次",
                 [P("如果树退化成一条链，每次 <code>find</code> 都要一路走到根，最坏 O(n)。"
                    "路径压缩的做法很直接：既然我这次已经走到根了，就顺手把路上每个点直接挂到根下面，"
                    "以后再问同一个点，一步就到。"),
                  C(r'''int find(int x) {
    if (fa[x] == x) return x;      // 自己是根
    return fa[x] = find(fa[x]);    // 顺手把整条路压平
}''')],
                 [P("单次操作最坏仍然是 O(n)，但<b>摊还</b>下来是 O(α(n))。α 是反阿克曼函数，"
                    "n = 2×10⁵ 时也不超过 5，所以你可以放心地把它当成 O(1) 用。")]),
                ("知道「谁和谁一类」之后，还要往里存东西",
                 [P("纯并查集只回答「同不同类」。可题目经常还要问「同类里这两个差多少」「这个类里最小的是谁」。"
                    "这时候就得在每个点上额外挂一个值，让它在 <code>find</code> 的时候跟着一起维护——"
                    "下一张推导卡讲的就是最常用的一种：<b>带权并查集</b>。"),
                  P("反过来，如果「同类」的判据能直接算出来（比如 1971G 的 <code>a &gt;&gt; 2</code>），"
                    "那根本不用并查集，拿一个 map 按 key 分组就够了。判断标准很粗糙但很好用："
                    "<b>关系能用 O(1) 的 key 直接算 → 用 map；关系是一条条边喂给你的、要动态合并 → 用并查集</b>。")],
                 [P("这也是为什么 1971G 放在最后一题：先想清楚「等价类是怎么来的」，再决定「要不要动并查集」。"
                    "为了一个能直接算的 key 去写 DSU，属于把简单问题复杂化。")]),
            ],
            [P("<b>并查集维护的是等价类</b>：先验证关系满足自反、对称、传递，"
               "再用「一个代表 + 树形指针」表示整个类，用路径压缩把查询摊还到 O(α(n))。"),
             P("识别信号：题目给出成对的约束或者「可以互换」的关系，并且这个关系有传递性。"
               "最典型的伪装就是「可以互相交换」——交换天然自反、对称、传递（换两次就换回来了），"
               "所以只要题目允许你交换，那些元素就自动被切成一个个可以任意重排的类。")],
            cover="覆盖：等价关系三条 / 代表与 fa[] / 路径压缩 / 什么时候不必用 DSU",
            think=[
                ("「<code>a</code> 和 <code>b</code> 的差不超过 5」能不能直接用并查集合并？",
                 "<b>结论</b>：不能，它不是等价关系——卡在传递性上。"
                 "<b>理由</b>：取 <code>a=0, b=4, c=8</code>，<code>a</code> 和 <code>b</code> 差 4、"
                 "<code>b</code> 和 <code>c</code> 差 4，可 <code>a</code> 和 <code>c</code> 差 8。"
                 "并查集一旦把三个点合进一个类，就等于宣布「两两都满足」，直接错。"
                 "<b>常见错路</b>：把「距离 ≤ d」当成「同类」硬合并，样例能过、随机数据全错。"),
                ("1971G 里为什么可以不用并查集，而 1850H 一定要用？",
                 "<b>结论</b>：1971G 的「同类」可以用 <code>a &gt;&gt; 2</code> 一次算出来；"
                 "1850H 的「同类」要靠一条条条件动态拼出来。"
                 "<b>理由</b>：前者是元素的静态属性，后者是元素之间的关系；前者一个 map 就够，"
                 "后者只能一边读一边合并。"
                 "<b>常见错路</b>：1971G 真的去两两判 XOR 再 union，n=2×10⁵ 时是 O(n²) 条边，必 TLE。"),
            ]),

        DERIVE(
            "带权并查集的边权是差值",
            [P("1850H 给了一堆「<code>a</code> 在 <code>b</code> 前面 <code>d</code> 米」的条件，"
               "问能不能同时满足。只用普通并查集，你最多知道「这几个士兵被条件串在一起了」，"
               "但串在一起之后谁在谁前面多少米，它一个字都答不上来。"
               "更麻烦的是：<b>绝对坐标根本确定不了</b>——整块士兵一起往右挪 100 米，所有条件照样成立。")],
            [
                ("先数清楚「自由度」有几个",
                 [P("把一个连通块里的每个士兵看成一个未知数 <code>x_i</code>。条件全是 "
                    "<code>x_a - x_b = d</code> 的形状，也就是<b>差值约束</b>。"),
                  P("差值约束有个好性质：只要定住块里<b>任意一个</b>点的坐标，其余所有点的坐标就被唯一确定"
                    "（沿着条件一路加加减减）。所以一个连通块只剩 1 个自由度——整块平移。"
                    "既然整体平移不影响任何条件，那<b>有解与否只取决于「块内部自不自洽」</b>。")],
                 [P("这条观察直接决定了做法：绝对坐标完全不用管，只要维护「块内任意两点差多少」就够了。"
                    "后面的 <code>w</code> 数组干的就是这件事。")]),
                ("把「到父亲的差」记在边上",
                 [P("每个连通块挑一个根。定义 <code>w[x] = x 的坐标 - fa[x] 的坐标</code>，"
                    "注意是到<b>父亲</b>的差，不是到根的差。"),
                  P("为什么偏偏记到父亲的差？因为父亲会变——合并的时候整棵树要挂到别人下面去，"
                    "但「儿子减父亲」这个值不会因为合并而改变，它天生是稳定的。到根的差是会变的那种，"
                    "所以不能存，只能现场算。"),
                  C(r'''int find(int x) {
    if (fa[x] == x) return x;
    int old = fa[x];
    int r = find(old);        // 先把 old 压到根，w[old] 变成「old 到根的差」
    w[x] += w[old];           // 再把自己那一段接上去
    return fa[x] = r;
}''')],
                 [P("这样 <code>find(x)</code> 跑完，<code>w[x]</code> 就自动变成「<code>x</code> 到根的差」。"
                    "想知道 <code>a</code> 和 <code>b</code> 差多少？同根的话直接 <code>w[a] - w[b]</code>，"
                    "根自己的坐标被减掉了。")]),
                ("合并：用两条已知的差，推出新的那条边",
                 [P("现在新来一条约束 <code>x_a - x_b = d</code>，而 <code>a</code>、<code>b</code> 分别待在两棵树里，"
                    "根是 <code>ra</code>、<code>rb</code>。要把 <code>rb</code> 挂到 <code>ra</code> 下面，"
                    "就得知道 <code>x_rb - x_ra</code> 等于多少。"),
                  P("把已知的两条写出来：<code>x_a = w[a] + x_ra</code>、<code>x_b = w[b] + x_rb</code>。"
                    "代进 <code>x_a - x_b = d</code> 得 <code>w[a] - w[b] + x_ra - x_rb = d</code>，"
                    "移项就是 <code>x_rb - x_ra = w[a] - w[b] - d</code>。这个值正好就是要写进 "
                    "<code>w[rb]</code> 的东西。"),
                  C(r'''if (ra == rb) return w[a] - w[b] == d;   // 同根：直接对答案
long long g = w[a] - w[b] - d;           // g = x[rb] - x[ra]
fa[rb] = ra;  w[rb] = g;''')],
                 [P("如果同根，说明 <code>a</code>、<code>b</code> 的差早就被别的条件定死了，"
                    "这时候只能比较：<code>w[a] - w[b]</code> 必须正好是 <code>d</code>，否则矛盾。"
                    "这一步就是 1850H 的全部判据——同根之前的一切都只是「记账」，同根这一刻才真正验账。")]),
                ("符号最容易错，用一组手算数据把它钉死",
                 [P("拿样例第一组的前两条条件代进去。<code>1 2 2</code> 要求 <code>x1 - x2 = 2</code>。"
                    "一开始 1、2 都是根，<code>ra=1, rb=2</code>，"
                    "<code>g = 0 - 0 - 2 = -2</code>，所以 <code>w[2] = -2</code>——"
                    "读作「2 比 1 少 2」，对得上。"),
                  P("再加 <code>2 3 4</code>：<code>find(2)</code> 之后 <code>w[2] = -2</code>（2 到根 1 的差），"
                    "<code>ra=1, rb=3</code>，<code>g = -2 - 0 - 4 = -6</code>，于是 <code>w[3] = -6</code>。"
                    "手算验证：<code>x3 = x2 - 4 = x1 - 6</code>，一致。"),
                  P("把 <code>-2</code>、<code>-6</code> 这两个数记住。写模板的时候如果算出来是 <code>+2</code>、"
                    "<code>+6</code>，说明 <code>d</code> 的符号用反了。带权并查集九成的 WA 都是符号问题，"
                    "而符号问题用手算一组数据，十秒钟就能发现。")],
                 [P("这一步别跳过。带权并查集的公式很短，短到你可以「凭感觉」写出来，"
                    "而感觉错了的时候，样例往往还是过的——因为它只错在少数几条路径上。")]),
            ],
            [P("<b>带权并查集的边权是「子减父」的差值</b>：路径压缩时把一路的差值累加成「到根的差」，"
               "合并时用两条已知的差推出新边 <code>w[rb] = w[a] - w[b] - d</code>，"
               "同根时比较两个差值就是判矛盾。"),
             P("它成立的前提是「差值可加」：<code>x - z = (x - y) + (y - z)</code>。"
               "换成「两个数模 3 同余」照样能做（余数也可加）；但换成「谁比较大」就不行——"
               "那个关系既不传递，也加不起来。"),
             P("还有两个工程细节：<code>d</code> 可以是负数，负号表达的就是「在后面」，别自己取绝对值；"
               "<code>w</code> 必须开 <code>long long</code>，一条 2×10⁵ 长的链能把差值累加到 2×10¹⁴。")],
            cover="覆盖：差值约束 / w[x]=x−fa[x] / find 累加 / w[rb]=w[a]−w[b]−d",
            think=[
                ("为什么可以随便挑根？换一个根答案会不会变？",
                 "<b>结论</b>：不会，根只是「记账的参照物」。"
                 "<b>理由</b>：所有判据都写成 <code>w[a] - w[b]</code>，根本身的坐标在减法里被消掉了；"
                 "换一个根，同一块里所有 <code>w</code> 同时平移同一个量，差不变。"
                 "<b>常见错路</b>：以为要额外维护每个点的绝对坐标，写出一堆用不上的代码，"
                 "还容易在合并时漏改某一半。"),
                ("同根但差值不对时，为什么可以直接判 NO，而不是「再想办法调一下」？",
                 "<b>结论</b>：因为这两个点的差已经被前面的条件唯一确定了，没有第二个自由度可调。"
                 "<b>理由</b>：块内自由度只有 1，也就是整块平移；平移会同时改变 <code>x_a</code> 和 "
                 "<code>x_b</code>，它们的差值纹丝不动。"
                 "<b>常见错路</b>：试图「修一下」前面的某条边——那条边可能还被别的约束用着，"
                 "改它只会把矛盾搬到别的地方去。"),
            ]),
    ],

    walk=WALK(
        "带权并查集模板：5 个点、4 条边",
        [P("玩具数据直接借 1850H 的前两组：5 个士兵、4 条「谁在谁前面多少米」的条件。"
           "第一组自洽，第二组多了一条 <code>3 5 100</code> 就矛盾了。"),
         C("输入：\n2\n5 4\n1 2 2\n2 3 4\n4 2 -6\n5 4 4\n"
           "5 4\n1 2 2\n2 3 4\n4 2 -6\n3 5 100\n输出：\nYES\nNO"),
         P("要求：一边读一边合并，读完就知道是 YES 还是 NO，总复杂度 O((n+m)α(n))。"
           "原题见 <a href=\"https://codeforces.com/problemset/problem/1850/H\" target=\"_blank\" rel=\"noopener\">"
           "CF 1850H The Third Letter</a>。顺便先在心里过一遍：如果令 <code>x1 = 0</code>，"
           "那么 <code>x2, x3, x4, x5</code> 分别是多少？——<code>-2, -6, -8, -4</code>。"
           "能自己算出这四个数，后面的公式就不会写错。")],
        [
            ("把「权」定义成「我减我父亲」",
             [P("先写数据结构：<code>fa[x]</code> 是父亲，<code>w[x]</code> 是「<code>x</code> 的坐标减父亲的坐标」。"
                "注意不是「到根的差」——到根的差是 <code>find</code> 跑完之后的产物，不是数组里存的原始值。"),
              C(r'''vector<int> fa, sz;
vector<long long> w;          // w[x] = x 的值 - fa[x] 的值

DSU(int n) : fa(n + 1), sz(n + 1, 1), w(n + 1, 0) {
    for (int i = 0; i <= n; ++i) fa[i] = i;   // 一开始每个点自成一类
}''')],
             [P("为什么从「自成一类」开始？因为一条条件都还没有的时候，每个士兵想站哪就站哪，"
                "没有任何差值信息，<code>w</code> 当然是 0。而 <code>w</code> 开 <code>long long</code>，"
                "是因为差值会沿着链累加。")]),
            ("find：先递归到底，再一路累加",
             [P("这是整个模板里唯一有「顺序」的地方，也是错得最多的地方。"),
              C(r'''int find(int x) {
    if (fa[x] == x) return x;
    int old = fa[x];          // 先记住原来的父亲
    int r = find(old);        // 递归：old 被压到根，w[old] 变成 old 到根的差
    w[x] += w[old];           // 自己那一段接上去，w[x] 变成 x 到根的差
    return fa[x] = r;
}''')],
             [P("三行的顺序是死的：<b>必须先递归，再累加</b>。如果写成 <code>w[x] += w[fa[x]]; fa[x] = find(x);</code>，"
                "你加到的是「父亲到它父亲」的半截值，链一长就会少加好几段，答案偏得莫名其妙。"
                "另外 <code>fa[x] = r</code> 要放在最后——先把 <code>w[x]</code> 算对，再动指针。")]),
            ("unite：同根比差值，异根挂过去",
             [P("所有条件都调用这一个函数。同根的时候它只做一件事：验证差值；异根的时候才是真的合并。"),
              C(r'''bool unite(int a, int b, long long d) {   // 约束：x[a] - x[b] = d
    int ra = find(a), rb = find(b);
    if (ra == rb) return w[a] - w[b] == d;           // 同根：差值必须刚好吻合
    long long g = w[a] - w[b] - d;                   // g = x[rb] - x[ra]
    if (sz[ra] < sz[rb]) { swap(ra, rb); g = -g; }   // 按大小合并，方向换了符号也要换
    fa[rb] = ra;  w[rb] = g;  sz[ra] += sz[rb];
    return true;
}''')],
             [P("按大小合并是为了让树高不超过 O(log n)，免得递归的 <code>find</code> 在链式数据上爆栈。"
                "但注意：一旦 <code>swap</code> 了 <code>ra</code>、<code>rb</code>，"
                "<code>g</code> 的语义就从「rb 减 ra」变成了「ra 减 rb」，所以必须 <code>g = -g</code>。"
                "这一行漏掉，样例照样能过，随机数据必挂。")]),
            ("完整程序：拼起来跑样例",
             [P("加上头文件、多组数据的循环和输出，就是一份可以直接提交的程序。"),
              C(r'''#include <bits/stdc++.h>
using namespace std;

struct DSU {
    vector<int> fa, sz;
    vector<long long> w;              // w[x] = x 的坐标 - fa[x] 的坐标

    explicit DSU(int n) : fa(n + 1), sz(n + 1, 1), w(n + 1, 0) {
        for (int i = 0; i <= n; ++i) fa[i] = i;
    }
    int find(int x) {
        if (fa[x] == x) return x;
        int old = fa[x];
        int r = find(old);            // 先把 old 压到根，w[old] 变成「old 到根的差」
        w[x] += w[old];               // 再累加自己这一小段
        return fa[x] = r;
    }
    // 新增约束 x[a] - x[b] = d；和已有信息冲突就返回 false
    bool unite(int a, int b, long long d) {
        int ra = find(a), rb = find(b);
        if (ra == rb) return w[a] - w[b] == d;
        long long g = w[a] - w[b] - d;        // g = x[rb] - x[ra]
        if (sz[ra] < sz[rb]) { swap(ra, rb); g = -g; }
        fa[rb] = ra;  w[rb] = g;  sz[ra] += sz[rb];
        return true;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n, m;
        cin >> n >> m;
        DSU dsu(n);
        bool ok = true;
        for (int i = 0; i < m; ++i) {
            int a, b;
            long long d;
            cin >> a >> b >> d;
            if (!dsu.unite(a, b, d)) ok = false;
        }
        cout << (ok ? "YES" : "NO") << "\n";
    }
    return 0;
}''')],
             [P("把样例第一组跑完，五个士兵全都直接挂在 1 下面，<code>w</code> 分别是 "
                "<code>-2, -6, -8, -4</code>（对应 <code>x2,x3,x4,x5</code> 减 <code>x1</code>），"
                "和你手算的一模一样。第二组在处理 <code>3 5 100</code> 时同根，"
                "<code>w[3] - w[5] = -6 - (-4) = -2 != 100</code>，于是输出 NO。")]),
        ],
        [P("<b>题型特征</b>：条件能写成 <code>x_a - x_b = d</code>；或者「给一个点定了值，整块就被推出来了」。"),
         P("<b>复杂度</b>：路径压缩 + 按大小合并，单次摊还 O(α(n))，总计 O((n+m)α(n))，空间 O(n)。"),
         L(["同根时一定要比较差值；只判「同根」等于放弃矛盾检测。",
            "<code>d</code> 和 <code>w</code> 都开 <code>long long</code>，差的累加会超 int。",
            "多组数据时并查集要<b>重建</b>，别只清 <code>fa[1..n]</code>，<code>fa[0]</code> 和 <code>w</code> 还留着旧值。",
            "如果题目真的要求输出坐标：随便给根赋 0，再用 <code>w[x]</code> 还原即可，不用改模板。"])],
        cover="覆盖：w 的定义 / find 的累加顺序 / 合并公式 / 按大小合并的符号",
        tags=["模型：带权并查集", "O((n+m)α(n))", "坑：符号与累加顺序"],
        think=[
            ("为什么 <code>find</code> 里要先用 <code>int old</code> 把父亲存下来，不能直接写 <code>w[x] += w[fa[x]]</code>？",
             "<b>结论</b>：因为 <code>w[fa[x]]</code> 在递归之前只是「父亲到它父亲」的一小段，不是到根的差。"
             "<b>理由</b>：<code>find(old)</code> 的作用就是沿着链把每一段的差累加起来，让 <code>w[old]</code> "
             "升级成「old 到根的差」；这一步必须在 <code>w[x] += w[old]</code> 之前完成。"
             "<b>常见错路</b>：直接写 <code>w[x] += w[fa[x]]</code>，树浅的时候看不出来，"
             "链一长（比如 1-2-3-4-5 这样依次合并）就差得离谱。"),
        ]),

    problems=[
        PROB(
            name="The Third Letter",
            pid="1850H",
            rating=1700,
            link="https://codeforces.com/problemset/problem/1850/H",
            statement=[
                P("有 <code>n</code> 个士兵，每人恰好住一个营地。营地分布在数轴的整数点上"
                  "（<code>…,-2,-1,0,1,2,…</code>），每个整数点上都有一个营地，"
                  "不同士兵可以住同一个营地。"),
                P("给出 <code>m</code> 个条件，第 <code>i</code> 个条件是：士兵 <code>a_i</code> 的营地在士兵 "
                  "<code>b_i</code> 的营地<b>前面</b> <code>d_i</code> 米处；如果 <code>d_i</code> 是负数，"
                  "就表示它在后面 <code>-d_i</code> 米处。问是否存在一种安排，同时满足所有条件。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n m</code>；接下来 <code>m</code> 行，"
                  "每行三个整数 <code>a_i b_i d_i</code>。"),
                P("<b>输出</b>：每组一行，<code>YES</code> 或 <code>NO</code>。"),
                P("<b>范围</b>：<code>1≤t≤100</code>，<code>2≤n≤2×10⁵</code>，<code>1≤m≤n</code>，"
                  "<code>a_i≠b_i</code>，<code>|d_i|≤10⁹</code>，所有测试的 <code>n</code> 之和 ≤<code>2×10⁵</code>。"),
            ],
            sample_in=("4\n5 3\n1 2 2\n2 3 4\n4 2 -6\n6 5\n1 2 2\n2 3 4\n4 2 -6\n5 4 4\n3 5 100\n"
                       "2 2\n1 2 5\n1 2 4\n4 1\n1 2 3"),
            sample_out="YES\nNO\nNO\nYES",
            hint=["把一个条件写成 <code>x_a - x_b = d</code>。<code>n</code> 个未知数、<code>m</code> 个差值约束"
                  "——先问自己：一个连通块里还剩几个自由度？",
                  "整块士兵一起往右平移，所有条件还成立吗？如果成立，说明哪些信息其实是多余的？"],
            idea=[
                P("第一步先翻译。把士兵 <code>i</code> 的营地坐标记成 <code>x_i</code>，"
                  "那么「<code>a</code> 在 <code>b</code> 前面 <code>d</code> 米」就是 "
                  "<code>x_a = x_b + d</code>，也就是 <code>x_a - x_b = d</code>。"
                  "注意 <code>d</code> 的符号已经把方向表达完了，负数就是「在后面」，"
                  "千万不要再自己取一次绝对值——取了绝对值，所有方向信息瞬间消失。"),
                P("第二步看这个约束的性质。差值约束是<b>可以传递</b>的：1 比 2 前 2 米、2 比 3 前 4 米，"
                  "那 1 就比 3 前 6 米。也就是说，只要这几个士兵被条件串在同一个连通块里，"
                  "定住其中任意一个，其余的坐标就全被唯一确定了。"),
                P("所以每个连通块只有 1 个自由度：<b>整块平移</b>。而整块平移不改变任何一条差值条件，"
                  "因此「有没有解」跟绝对坐标一点关系都没有，只跟「每个块内部自不自洽」有关。"
                  "块与块之间没有任何条件相连（相连就同块了），所以可以各自独立判断——"
                  "只要有一块矛盾，整体就是 NO。"),
                P("第三步才是数据结构。既然只关心块内的差值，就维护一棵以根为参照的树："
                  "<code>w[x]</code> 存「<code>x</code> 的坐标减父亲的坐标」，"
                  "<code>find</code> 的时候把一路的 <code>w</code> 累加起来，就得到「<code>x</code> 减根」。"
                  "新来一条 <code>a b d</code>：如果 <code>a</code>、<code>b</code> 同根，"
                  "那它们的差 <code>w[a] - w[b]</code> 早就被定死了，直接和 <code>d</code> 比；"
                  "如果不同根，就把 <code>rb</code> 挂到 <code>ra</code> 下面，"
                  "边权写 <code>w[a] - w[b] - d</code>（上一张推导卡推过）。"),
                P("复杂度：每条条件一次 <code>find</code>，摊还 O(α(n))，总计 O((n+m)α(n))，空间 O(n)。"
                  "另一种同样正确的做法是把条件建成无向图，从每个点 DFS 推坐标、冲突就 NO——"
                  "复杂度一样，但要存 2m 条边，而且必须先读完所有条件才能开始判。"
                  "并查集的优势是<b>在线</b>：边读边判，读到矛盾立刻就能记下来。"),
            ],
            diagram=DIAG("mtree",
                         cap="样例第一组三条条件处理完：根是 1，边上写的是「该点坐标 − 根坐标」",
                         root={"t": "1", "kids": [
                             {"t": "2", "e": "-2"},
                             {"t": "3", "e": "-6"},
                             {"t": "4", "e": "-8"},
                         ]},
                         note="x2−x1=−2、x3−x1=−6、x4−x1=−8。于是 x4−x2 = −8−(−2) = −6，正好是第三条条件 "
                              "「4 在 2 后面 6 米」要求的 −6。根是谁无所谓，差值才是信息。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

struct DSU {
    vector<int> fa, sz;
    vector<long long> w;              // w[x] = x 的位置 - fa[x] 的位置

    explicit DSU(int n) : fa(n + 1), sz(n + 1, 1), w(n + 1, 0) {
        for (int i = 0; i <= n; ++i) fa[i] = i;
    }
    int find(int x) {
        if (fa[x] == x) return x;
        int old = fa[x];
        int r = find(old);            // 先把 old 压到根，w[old] 变成「old 到根的差」
        w[x] += w[old];               // 再累加自己这一小段
        return fa[x] = r;
    }
    // 新增约束 x[a] - x[b] = d；和已有信息冲突就返回 false
    bool unite(int a, int b, long long d) {
        int ra = find(a), rb = find(b);
        if (ra == rb) return w[a] - w[b] == d;
        long long g = w[a] - w[b] - d;        // g = x[rb] - x[ra]
        if (sz[ra] < sz[rb]) { swap(ra, rb); g = -g; }
        fa[rb] = ra;  w[rb] = g;  sz[ra] += sz[rb];
        return true;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n, m;
        cin >> n >> m;
        DSU dsu(n);
        bool ok = true;
        for (int i = 0; i < m; ++i) {
            int a, b;
            long long d;
            cin >> a >> b >> d;
            if (!dsu.unite(a, b, d)) ok = false;
        }
        cout << (ok ? "YES" : "NO") << "\n";
    }
    return 0;
}''',
            explain=[
                ("int old = fa[x]; int r = find(old);",
                 "必须先递归到根，<code>w[old]</code> 才会从「old 到它父亲」升级成「old 到根」；顺序反了就会少加若干段。"),
                ("w[x] += w[old]",
                 "把「x 到 old」和「old 到根」接起来，<code>w[x]</code> 变成「x 到根」。"),
                ("return w[a] - w[b] == d",
                 "同根时两个差值相减，根的坐标被抵消，剩下的正好是 <code>a</code> 与 <code>b</code> 的差。"),
                ("long long g = w[a] - w[b] - d",
                 "由 <code>x_a − x_b = d</code> 推出的 <code>x_rb − x_ra</code>，也就是挂过去要写的边权。"),
                ("if (sz[ra] < sz[rb]) { swap(ra, rb); g = -g; }",
                 "按大小合并把树高压到 O(log n)；换挂的方向，差值的符号也要跟着翻转。"),
                ("vector<long long> w",
                 "差值沿链累加，2×10⁵ 条 10⁹ 的条件能累到 2×10¹⁴，int 早就爆了。"),
            ],
            pitfalls=[
                "把 <code>d</code> 取绝对值再合并：负的 <code>d</code> 表示在后面，符号就是唯一的方向信息，取了绝对值全反。",
                "同根时只判「同根」不比较差值：一个士兵被两条路径推出两个不同位置，本来该输出 NO。",
                "<code>w</code> 用 int：单条 <code>|d|</code> 就到 10⁹，链上累加直接溢出成负数。",
                "路径压缩时先 <code>w[x] += w[fa[x]]</code> 再递归：加到的是半截值，链越长错得越多。",
            ],
        ),

        PROB(
            name="Ksyusha and Chinchilla",
            pid="1833G",
            rating=1800,
            link="https://codeforces.com/problemset/problem/1833/G",
            statement=[
                P("给一棵 <code>n</code> 个点的树。你可以剪掉若干条边（也可以一条都不剪），"
                  "使得剪完之后<b>每个连通块恰好有 3 个点</b>，并且每个点恰好属于一个块。"
                  "求一种剪法，或者判断做不到。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>；"
                  "接下来 <code>n-1</code> 行，每行 <code>v_i u_i</code>，表示第 <code>i</code> 条边"
                  "（边按输入顺序编号为 1 到 n−1）。"),
                P("<b>输出</b>：每组输出第一行 <code>k</code>（剪掉的边数），第二行是 <code>k</code> 个边号"
                  "（顺序任意）；如果 <code>k=0</code>，第二行输出一个空行。无解时只输出一行 <code>-1</code>。"),
                P("<b>范围</b>：<code>1≤t≤10⁴</code>，<code>2≤n≤2×10⁵</code>，所有测试的 <code>n</code> 之和 ≤<code>2×10⁵</code>。"),
            ],
            sample_in=("4\n9\n1 2\n4 3\n7 9\n5 4\n4 6\n3 2\n8 7\n1 7\n"
                       "6\n1 2\n1 3\n4 3\n1 5\n6 1\n"
                       "6\n1 2\n3 2\n3 4\n4 5\n6 5\n"
                       "5\n1 3\n5 3\n5 2\n3 4"),
            sample_out="2\n2 8 \n-1\n1\n3 \n-1",
            hint=["从叶子往上想：一个点的子树里，如果「还没被剪走的点」正好凑够 3 个，"
                  "它连父亲的那条边该不该剪？",
                  "看起来只有两种选择：现在剪，或者留着和上面的点凑——后者会让这个块变成 4 个点以上。那还犹豫什么？"],
            idea=[
                P("先算两个必要条件。<code>n</code> 必须是 3 的倍数，否则怎么分都分不出来；"
                  "而且如果最后分成 <code>n/3</code> 块，块与块之间恰好剪了 <code>n/3 - 1</code> 条边"
                  "（每剪一刀多一块）。这两个数先算出来，后面可以当哨兵用。"),
                P("然后自底向上看。定义 <code>sz[v]</code> 为「<code>v</code> 的子树里，还没有被剪走的点数」——"
                  "已经被剪走、自成一块的那些点记为 0，不再往上贡献。这个定义是整道题的核心，"
                  "它把「剪过的部分」从视野里彻底抹掉了。"),
                P("关键观察：<b><code>sz[v]</code> 一旦等于 3，就必须立刻剪掉 <code>v</code> 连父亲的那条边</b>。"
                  "为什么是「必须」而不是「可以」？因为这 3 个点要自成一块；如果留着往上并，"
                  "它们所在的块就会有 4 个点以上，而上面的点再多也没法把 4 个变回 3 个。"
                  "既然如此，晚剪不如早剪。"),
                P("反过来，如果 <code>sz[v] &gt; 3</code>，说明这棵子树里有些点永远凑不成 3 了——"
                  "它内部的边已经全部做过决定，剩下的只能整体往上交，而整体交上去必然超过 3，"
                  "所以直接判无解，不用再往上走。"),
                P("根要特殊处理：根没有父亲，不能剪自己的边。所以最后根剩下的部分必须正好是 3"
                  "（<code>n=3</code> 时就是整棵树，一条边都不用剪）。"
                  "实现上用一个栈做迭代 DFS 拿到先序，再<b>逆着先序</b>处理——先序里儿子一定排在父亲后面，"
                  "倒过来就是「儿子先于父亲」，正好是自底向上。为什么不用递归？"
                  "<code>2×10⁵</code> 的链在 Windows 上会直接爆栈，这是很多人 RE 的原因。"),
            ],
            diagram=DIAG("btree",
                         cap="样例第一组的树（以 1 为根），括号里是每棵子树「还没被剪走」的点数",
                         root={"t": "1 (3)", "kids": [
                             {"t": "2 (2)", "kids": [
                                 {"t": "3 (1)", "kids": [
                                     {"t": "4 (3) 剪边②", "kids": [
                                         {"t": "5 (1)"},
                                         {"t": "6 (1)"},
                                     ]},
                                 ]},
                             ]},
                             {"t": "7 (3) 剪边⑧", "kids": [
                                 {"t": "9 (1)"},
                                 {"t": "8 (1)"},
                             ]},
                         ]},
                         note="5、6 各 1 个点，交给 4 之后正好凑成 3 → 剪掉边②（4 连 3）；"
                              "9、8 交给 7 也凑成 3 → 剪掉边⑧（7 连 1）。最后根剩 3 个点，正好一块。"),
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
        vector<vector<pair<int, int>>> g(n + 1);      // (邻居, 边号)
        for (int i = 1; i < n; ++i) {
            int u, v;
            cin >> u >> v;
            g[u].push_back({v, i});
            g[v].push_back({u, i});
        }
        if (n % 3 != 0) { cout << -1 << "\n"; continue; }

        vector<int> par(n + 1, 0), pe(n + 1, 0), order;
        order.reserve(n);
        vector<int> st{1};
        while (!st.empty()) {                        // 迭代 DFS，先拿到一个先序
            int u = st.back();
            st.pop_back();
            order.push_back(u);
            for (auto [v, id] : g[u]) {
                if (v == par[u]) continue;
                par[v] = u;
                pe[v] = id;                          // v 连父亲的那条边的编号
                st.push_back(v);
            }
        }

        vector<int> sz(n + 1, 1), cut;
        bool ok = true;
        for (int i = (int)order.size() - 1; i >= 1; --i) {   // 逆先序：儿子先于父亲
            int u = order[i];
            if (sz[u] == 3) { cut.push_back(pe[u]); sz[u] = 0; }
            else if (sz[u] > 3) { ok = false; break; }
            sz[par[u]] += sz[u];
        }
        if (!ok || sz[1] != 3) { cout << -1 << "\n"; continue; }

        cout << cut.size() << "\n";
        for (int e : cut) cout << e << " ";
        cout << "\n";
    }
    return 0;
}''',
            explain=[
                ("if (n % 3 != 0) { cout << -1; continue; }",
                 "每块恰好 3 个点，总点数不是 3 的倍数就绝无可能。"),
                ("pe[v] = id;", "记下 <code>v</code> 连父亲那条边在输入里的编号，最后要输出的就是它。"),
                ("for (int i = order.size() - 1; i >= 1; --i)", "逆先序保证儿子先处理完；<code>i≥1</code> 是跳过根，根没有父边可剪。"),
                ("if (sz[u] == 3) { cut.push_back(pe[u]); sz[u] = 0; }",
                 "凑满 3 就立刻剪断父边，并把自己清零——这一块不再往上贡献点数。"),
                ("else if (sz[u] > 3) { ok = false; break; }", "超过 3 且内部的边已经定完，再怎么并都不可能变小，直接判死。"),
                ("if (!ok || sz[1] != 3)", "根剩下的一坨必须正好是一块；菊花图上这一句就是救命的那一句。"),
            ],
            pitfalls=[
                "递归 DFS：<code>2×10⁵</code> 的链会爆栈，必须用迭代 + 逆先序。",
                "只判 <code>n%3</code> 不判根：<code>n=6</code> 的菊花图（1 连 2..6）根最后剩 6 个点，漏判就会输出「0 条边」这种假解。",
                "输出端点编号而不是边号：边号是输入顺序 1..n−1，不是 <code>v</code>。",
                "<code>k=0</code> 时忘了第二行的空行：题面要求输出空串，少这一行直接 WA。",
            ],
        ),

        PROB(
            name="Omsk Metro (simple version)",
            pid="1843F1",
            rating=1800,
            link="https://codeforces.com/problemset/problem/1843/F1",
            statement=[
                P("一开始只有 1 号站，权值 <code>x=1</code>。接下来有 <code>n</code> 个事件，每个是下面两种之一："),
                L(["<code>+ v x</code>：在 <code>v</code> 号站上接一个新站，编号是当前站数 +1，权值 <code>x∈{-1,1}</code>；",
                   "<code>? u v k</code>：问 <code>u</code> 到 <code>v</code> 的路径上，是否存在一段<b>连续</b>子段"
                   "（可以为空），使经过的站点权值之和正好等于 <code>k</code>。"
                   "权值 −1 表示收 1 块钱，权值 1 表示赚 1 块钱。"]),
                P("<b>简单版</b>：保证所有询问里 <code>u_i = 1</code>，也就是只问「根到 <code>v</code>」这一条链。"
                  "（困难版会问任意两点之间的路径。）"),
                P("<b>输入</b>：第一行 <code>t</code>；每组第一行 <code>n</code>，接下来 <code>n</code> 行事件。"),
                P("<b>输出</b>：每个 <code>?</code> 输出一行 <code>YES</code> 或 <code>NO</code>。"),
                P("<b>范围</b>：<code>1≤t≤10⁴</code>，<code>1≤n≤2×10⁵</code>，所有 <code>n</code> 之和 ≤<code>2×10⁵</code>，"
                  "<code>|k|≤n</code>。"),
            ],
            sample_in=("1\n8\n+ 1 -1\n? 1 1 2\n? 1 2 1\n+ 1 1\n? 1 3 -1\n? 1 1 1\n? 1 3 2\n? 1 1 0"),
            sample_out="NO\nYES\nNO\nYES\nYES\nYES",
            hint=["<code>u</code> 恒为 1，所以问的是根到 <code>v</code> 的一条链。链上的子段和，"
                  "能不能写成两个「根到某点」的前缀和之差？",
                  "元素只有 ±1，所以「能凑出来的子段和」不是一堆散点，而是一整段连续整数。你只需要这一段的两端。"],
            idea=[
                P("先看清简单版省掉了什么：<code>u</code> 恒等于 1，所以每次问的都是「根到 <code>v</code>」这一条链。"
                  "而且新站的父亲一定比它先存在、编号更小——因为编号只会往上加。"
                  "这意味着<b>按编号从小到大处理，就等价于一次从根出发的 DFS</b>，连建图和递推顺序都不用操心。"),
                P("再来看「子段和」怎么表示。记 <code>s[v]</code> 为根到 <code>v</code> 的权值和，"
                  "并规定 <code>s[0] = 0</code> 表示根之前那个虚拟点。"
                  "那么链上从 <code>u</code> 到 <code>v</code> 的一段子段和，就是 "
                  "<code>s[v] - s[父亲(u)]</code>——<b>任意子段和都是两个前缀之差</b>。"),
                P("于是「以 <code>v</code> 结尾的所有子段」，能取到的最大值就是 "
                  "<code>s[v]</code> 减去链上所有前缀（含空的那个 0）的最小值；最小值同理，是减去最大值。"
                  "所以只要维护两个东西：<code>mn[v]</code>、<code>mx[v]</code>，"
                  "分别是「根到 <code>v</code> 路径上所有前缀和（含 0）的最小/最大值」。"),
                P("再往上叠一层：整条链上的子段不一定以 <code>v</code> 结尾，它可能整个落在父亲那边。"
                  "所以递推写成 <code>lo[v] = min(lo[fa], s[v] - mx[fa])</code>、"
                  "<code>hi[v] = max(hi[fa], s[v] - mn[fa])</code>，两边的初值都是 0（空段）。"),
                P("最后一个问题：<code>lo</code> 到 <code>hi</code> 之间的整数，是不是每个都能取到？"
                  "这是本题最容易被跳过的一步，也是正确性的关键。答案是<b>能</b>，理由在下面「举一反三」里展开："
                  "从和最大的那段开始，每次从端点扔掉一个元素，和每次只变 ±1，一路走到空段，"
                  "于是 <code>[0, hi]</code> 全取得到；从最小那段同理拿到 <code>[lo, 0]</code>。合起来就是 <code>[lo, hi]</code>。"
                  "所以询问只要判 <code>lo[v] ≤ k ≤ hi[v]</code>。"
                  "复杂度：每个事件 O(1)，每组 O(n)，空间 O(n)——每个点只在被添加的那一刻算一次，没有任何重复遍历。"),
            ],
            diagram=DIAG("btree",
                         cap="样例第一组加点之后的三条链，每格依次是 s、lo、hi（能凑出的子段和范围）",
                         root={"t": "1  a=+1", "cells": ["1", "0", "1"],
                               "kids": [
                                   {"t": "2  a=−1", "cells": ["0", "-1", "1"]},
                                   {"t": "3  a=+1", "cells": ["2", "0", "2"]},
                               ]},
                         note="问 k=2 时看 1 号站：hi=1，取不到，答 NO；问 k=−1 时看 3 号站：lo=0，也取不到，答 NO。"
                              "而问 k=0 时任何一条链都答 YES，因为空段的和就是 0。"),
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
        vector<int> par(n + 2, 0), s(n + 2, 0);      // 根到点的路径和
        vector<int> mn(n + 2, 0), mx(n + 2, 0);      // 路径上前缀和（含空）的最小 / 最大
        vector<int> lo(n + 2, 0), hi(n + 2, 0);      // 路径上子段和的最小 / 最大（含空段）
        int cnt = 1;
        s[1] = 1;
        mn[1] = min(mn[0], s[1]);
        mx[1] = max(mx[0], s[1]);
        lo[1] = min(lo[0], s[1] - mx[0]);
        hi[1] = max(hi[0], s[1] - mn[0]);

        for (int i = 0; i < n; ++i) {
            char op;
            cin >> op;
            if (op == '+') {
                int v, x;
                cin >> v >> x;
                ++cnt;
                par[cnt] = v;
                s[cnt] = s[v] + x;
                mn[cnt] = min(mn[v], s[cnt]);
                mx[cnt] = max(mx[v], s[cnt]);
                lo[cnt] = min(lo[v], s[cnt] - mx[v]);   // 以 cnt 结尾，或整段在父亲那边
                hi[cnt] = max(hi[v], s[cnt] - mn[v]);
            } else {
                int u, v, k;
                cin >> u >> v >> k;
                cout << (lo[v] <= k && k <= hi[v] ? "YES" : "NO") << "\n";
            }
        }
    }
    return 0;
}''',
            explain=[
                ("s[cnt] = s[v] + x", "根到新点的前缀和 = 根到父亲的前缀和 + 自己的权值。"),
                ("mn[cnt] = min(mn[v], s[cnt])", "维护链上最小的前缀和，注意 <code>mn</code> 初值 0 已经把「空前缀」算进去了。"),
                ("lo[cnt] = min(lo[v], s[cnt] - mx[v])",
                 "两种可能：子段整段落在父亲那边（<code>lo[v]</code>），或者以 <code>cnt</code> 结尾（减去链上最大前缀）。"),
                ("cout << (lo[v] <= k && k <= hi[v])",
                 "±1 序列的子段和是一段连续整数，落在区间里就一定凑得出；落在外面就一定凑不出。"),
                ("int cnt = 1; s[1] = 1; ...", "1 号点权值是 1，把它当成 0 号虚拟点的儿子来初始化，公式就能全程统一。"),
            ],
            pitfalls=[
                "只统计非空子段：题面明确允许空段，<code>k=0</code> 时全 +1 的链会被误判成 NO。",
                "每次询问都从根重新走一遍：O(n²)，<code>2×10⁵</code> 直接 TLE。",
                "把 <code>lo/hi</code> 当成前缀和的最小/最大：那是 <code>mn/mx</code>，差了一层。",
                "以为必须建图做 DFS：「父亲编号一定更小」这个性质让按编号递推就够了，省掉一次建图和一次栈。",
            ],
        ),

        PROB(
            name="XOUR",
            pid="1971G",
            rating=1700,
            link="https://codeforces.com/problemset/problem/1971/G",
            statement=[
                P("给 <code>n</code> 个非负整数。你可以交换位置 <code>i</code> 和 <code>j</code> 上的元素，"
                  "当且仅当 <code>a_i XOR a_j &lt; 4</code>，操作可以做任意多次。"
                  "求能得到的<b>字典序最小</b>的数组。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行 <code>n</code> 个整数。"),
                P("<b>输出</b>：每组一行 <code>n</code> 个整数。"),
                P("<b>范围</b>：<code>1≤t≤10⁴</code>，<code>1≤n≤2×10⁵</code>，<code>0≤a_i≤10⁹</code>，"
                  "所有 <code>n</code> 之和 ≤<code>2×10⁵</code>。"),
            ],
            sample_in="4\n4\n1 0 3 2\n5\n2 7 1 5 6\n8\n1 2 1 2 1 2 1 2\n4\n16 4 1 64",
            sample_out="0 1 2 3 \n1 5 2 6 7 \n1 1 1 1 2 2 2 2 \n16 4 1 64 ",
            hint=["<code>XOR &lt; 4</code> 用二进制去读：它只允许最低两位不同，第 2 位及以上必须完全一样。",
                  "所以「能不能换」只跟 <code>a_i &gt;&gt; 2</code> 有关。同一个 key 里的元素，是不是两两都能直接换？"],
            idea=[
                P("先把条件拆开。<code>a XOR b &lt; 4</code> 等价于「<code>a XOR b</code> 的二进制里，第 2 位及以上全是 0」，"
                  "也就等价于「<code>a</code> 和 <code>b</code> 在第 2 位及以上完全相同」，"
                  "写成代码就是 <code>a &gt;&gt; 2 == b &gt;&gt; 2</code>。"
                  "换句话说，一个数只有最低两位是「自由的」，高位是它的身份证。"),
                P("于是「能换」只看 key：<code>a &gt;&gt; 2</code>。同一个 key 的两个元素可以直接一步换到位；"
                  "不同 key 的两个元素永远换不了，因为它们的异或必然带着某个高位，至少是 4。"
                  "这就把数组切成了若干个等价类，类内元素可以<b>任意排列</b>——"
                  "想得到任何一种排列，用相邻交换一步步换过去就行，每步交换的两个元素都同属一类，合法。"),
                P("接下来是纯贪心：要让字典序最小，从左往右，每个位置都应该放「本类当前还能用的最小值」。"
                  "因为越靠前的位越重要，把小的数往后放只会让字典序变大。"
                  "实现上等价于：对每个 key，把这一类所有的值排个序，再按位置从小到大依次填回去——"
                  "第 <code>j</code> 小的值放到类内第 <code>j</code> 个位置上。"),
                P("为什么这题不用并查集？因为「同类」的判据 <code>a &gt;&gt; 2</code> 可以直接 O(1) 算出来，"
                  "一个 map 分组就够了。真去把「所有异或小于 4 的点对」都 <code>union</code> 起来，"
                  "在 <code>n=2×10⁵</code> 时是 O(n²) 条边，必然 TLE。"
                  "这也是本节最后一道题想说的：<b>等价类不等于并查集</b>，先看关系的来源，再挑工具。"),
                P("复杂度：分组 O(n log n)（map 的 log），组内排序总共 O(n log n)，空间 O(n)。"
                  "题目还保证所有测试的 n 之和 ≤2×10⁵，所以多测也不用担心。"),
            ],
            diagram=DIAG("matrix",
                         cap="样例第二组 a=[2,7,1,5,6]：按 a>>2 分组，组内排序后按原位置填回",
                         head_row=["1", "2", "3", "4", "5"],
                         head_col=["a", "a>>2", "答案"],
                         rows=[["2", "7", "1", "5", "6"],
                               ["0", "1", "0", "1", "1"],
                               ["1", "5", "2", "6", "7"]],
                         hl=[(0, 0), (0, 2), (1, 0), (1, 2), (2, 0), (2, 2)],
                         note="高亮的两列（第 1、3 位）高位都是 0，属于同一组，组内排好序后 1 放到前面、2 放到后面；"
                              "剩下三列高位都是 1，同理把 5、6、7 按顺序填回原来的位置。"),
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

        map<int, vector<int>> pos;                   // 高 30 位 -> 这些位置可以互相换
        for (int i = 0; i < n; ++i) pos[a[i] >> 2].push_back(i);

        for (auto &kv : pos) {
            vector<int> val;
            for (int i : kv.second) val.push_back(a[i]);
            sort(val.begin(), val.end());            // 组内从小到大
            for (size_t j = 0; j < val.size(); ++j)  // 位置本来就是升序的，直接按序填回
                a[kv.second[j]] = val[j];
        }

        for (int i = 0; i < n; ++i) cout << a[i] << " \n"[i + 1 == n];
    }
    return 0;
}''',
            explain=[
                ("pos[a[i] >> 2].push_back(i)", "按高 30 位分组；位置是顺次加入的，所以每个 vector 里的下标天然升序。"),
                ("sort(val.begin(), val.end())", "组内要让字典序最小，就按从小到大排。"),
                ("a[kv.second[j]] = val[j]", "组内第 j 小的值放到组内第 j 个位置，前面自然是最小的。"),
                (r'cout << a[i] << " \n"[i + 1 == n]', "最后一位输出换行，其余输出空格。"),
                ("a[i] >> 2", "小于 4 只允许最低两位不同，把最低两位 shift 掉、剩下的高位就是这一组的「身份证」。"),
            ],
            pitfalls=[
                "按低两位分组（或者写 <code>a[i] % 4</code>）：方向正好反了，<code>XOR&lt;4</code> 看的是高位相同。",
                "以为必须并查集：两两判 XOR 再 union 是 O(n²)，<code>2×10⁵</code> 必 TLE。",
                "组内排序了但回填到错误的格子：位置序列和值序列必须一一对应，<code>j</code> 用错就是错位。",
                "用 set 去重：相同的值本来就在同一组，去重会直接丢掉元素。",
            ],
        ),
    ],

    warn=[
        "带权并查集的 <code>w</code> 必须 <code>long long</code>：一条 2×10⁵ 长的链、每条差 10⁹，"
        "累加能到 2×10¹⁴，int 存不下。",
        "<code>find</code> 里必须「先递归、后累加」，顺序反了拿到的是半截的 <code>w[old]</code>；"
        "同理 <code>fa[x] = r</code> 要放在最末尾。",
        "树题别用递归 DFS：<code>2×10⁵</code> 的链在默认栈上会爆，改成迭代 + 逆先序，"
        "代价只是多写四行。",
        "多组数据要么每组重建容器，要么逐个清空；只清 <code>fa[1..n]</code> 会把 <code>fa[0]</code>、"
        "<code>w</code>、<code>sz</code> 的旧值留到下一组。",
        "「同类」还得保证合并封闭。1833G 要求每块<b>恰好</b> 3 个点，两块一合就是 6 个点，"
        "本来合法的东西合完就不合法了——这种题只能用逆序 DFS 一次算清，不能边读边合。",
    ],

    math=MATH(
        "α(n) 有多小：并查集的复杂度与「可加」条件",
        [P("并查集的复杂度既不是 O(1)，也不是 O(log n)，而是<b>摊还</b> O(α(n))。"
           "α 是反阿克曼函数，长得极慢：<code>α(2×10⁵) ≤ 5</code>，n 再大几个数量级它也几乎不动。"
           "所以平常直接当 O(1) 用就行。"),
         T(["写法", "单次操作", "n = 2×10⁵ 时的上界"], [
             ["只按大小合并", "最坏 O(log n)", "≤ 18 层"],
             ["只路径压缩", "摊还 O(log n)", "理论上界 18，实测更小"],
             ["两者都做", "摊还 O(α(n))", "α(n) ≤ 5"],
             ["带权 + 两者都做", "摊还 O(α(n))，每次多几次加法", "同上"],
         ]),
         P("为什么带权并查集能沿着路径累加？因为差值满足<b>可加性</b>："
           "<code>x - z = (x - y) + (y - z)</code>。路径压缩时，每一段「子减父」都能这样一节节接起来，"
           "最后得到「到根的差」。判据里又用了一次减法把根消掉："
           "<code>x_a - x_b = (x_a - x_r) - (x_b - x_r)</code>。"),
         P("反过来，像「<code>max</code>」这种<b>不可逆</b>的运算就不能这么存："
           "从 <code>max(max(a,b), c)</code> 里面没法「减掉」<code>c</code> 还原出 <code>max(a,b)</code>。"
           "所以并查集里挂的权值，必须是可以沿路径合并、并且能从两个合并结果里反解出关系的那种量。"),
         P("最后记一条溢出线：本节带权并查集的差值最大是 <code>n × |d| = 2×10⁵ × 10⁹ = 2×10¹⁴</code>，"
           "而 <code>int</code> 上限只有 <code>2.1×10⁹</code>。差了两个数量级，所以 <code>w</code> 必须 "
           "<code>long long</code>——这不是保守，是硬性要求。")],
    ),

    reproduce=[
        "合上页面，手算 1850H 样例第一组：令 <code>x1 = 0</code>，用四条条件依次算出 "
        "<code>x2 = -2, x3 = -6, x4 = -8, x5 = -4</code>，再回头验证每条条件。",
        "把带权并查集 <code>find</code> 里的「先递归再累加」改成「先累加再递归」，"
        "拿 <code>1-2, 2-3, 3-4, 4-5</code> 这样依次合并的链跑一遍，打印每个点的 <code>w</code>，"
        "看它和正确值差了多少段。",
        "1833G：<code>n=6</code> 的菊花图（1 连 2..6）应该输出 <code>-1</code>；"
        "<code>n=6</code> 的链 <code>1-2-3-4-5-6</code> 应该输出 1 条边（编号 3）。两个都跑一遍。",
        "1971G：自己造 <code>[3,0,1,2]</code> 和 <code>[4,6,5,7]</code>，先手写分组和答案，再和程序对；"
        "然后把 key 改成 <code>a[i] % 4</code>，观察答案怎么变错。",
    ],

    think=[
        ("1850H 里，为什么「整块平移」不会影响答案？",
         "<b>结论</b>：因为所有条件都是差值，平移会同时改变块内每个点的坐标，差值原封不动。"
         "<b>理由</b>：<code>(x_a + t) - (x_b + t) = x_a - x_b</code>，所以块内只有 1 个自由度，"
         "而它恰好被所有条件忽略。"
         "<b>常见错路</b>：以为必须把坐标定死才能判，于是去猜某个点的坐标；"
         "猜错了整块跟着错，还会把本来有解的数据判成 NO。"),
        ("1833G 里，<code>sz[v] == 3</code> 时为什么必须<b>立刻</b>剪，而不是留到上面一起处理？",
         "<b>结论</b>：因为留着只会让它和上面的点并成 4 个以上，而块大小只能更大不能更小。"
         "<b>理由</b>：块的大小是「并起来之后就不再拆」的，一旦超过 3 就没有任何操作能把它降回 3；"
         "所以「等于 3」是最后的机会。"
         "<b>常见错路</b>：想着「等上面看一下再决定」，结果整棵树都处理完了才发现有些块是 4 个点。"),
        ("1843F1 里，为什么 <code>[lo, hi]</code> 之间的每个整数都一定取得到？",
         "<b>结论</b>：因为元素只有 ±1，相邻两个子段和之间只差 1，中间不会「跳空」。"
         "<b>理由</b>：从和最大的那段开始，每次从某一端扔掉一个元素，和就变化 ±1（扔的是 1 就减 1，"
         "扔的是 −1 就加 1），一路扔到空段（和为 0），途中必然走遍 <code>[0, hi]</code> 的每个整数；"
         "从最小那段同理拿到 <code>[lo, 0]</code>。"
         "<b>常见错路</b>：以为只有「最大子段和」有用，只判 <code>k ≤ hi</code>，"
         "于是把 <code>lo</code> 一侧的询问全判成 YES。"),
        ("1971G 和并查集到底什么关系？什么时候该用哪一个？",
         "<b>结论</b>：1971G 的等价类可以直接用 <code>a>>2</code> 算出来，所以用 map 分组；"
         "1850H 的等价类要靠条件一条条拼，所以用并查集。"
         "<b>理由</b>：并查集解决的是「关系以边的形式给出、需要动态合并」；"
         "如果 key 是元素的静态属性，分组是 O(n) 的。"
         "<b>常见错路</b>：看到「可以交换」「同一类」就条件反射写 DSU，"
         "1971G 真去枚举点对会 TLE；反过来 1850H 想用 map 分组，又根本没 key 可算。"),
    ],

    refs=[
        "路径压缩与按大小合并的推导：本课程《算竞教程》第 43 节《最小生成树与并查集》。",
        "Codeforces 题单：<a href=\"https://codeforces.com/problemset?tags=dsu\" target=\"_blank\" rel=\"noopener\">dsu</a>、"
        "<a href=\"https://codeforces.com/problemset?tags=trees\" target=\"_blank\" rel=\"noopener\">trees</a>。",
    ],
)
