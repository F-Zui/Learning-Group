# -*- coding: utf-8 -*-
"""第 15 节 · 构造与交互：没有模板的题怎么下手"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SECTION = LESSON(
    id=15,
    title="构造与交互：没有模板的题怎么下手",
    level="CF2000–2300",
    summary=("构造题没有模板，但有三步：先找必要条件（它常常就是答案的形态），再把必要条件做成构造，"
             "最后用同一组不等式验证；交互题则是先想清楚每次询问能排除多少候选，把 2n 次询问用满。"),
    minutes=170,
    tags=["构造", "交互", "二分答案", "必要条件"],

    intro=[
        P("前 14 节里，每道题都能叫出一个算法的名字：前缀和、二分、并查集、DP。这一节不一样。"
          "题面要么只丢一句「输出任意一个合法方案」，要么是「你只能问 2n 次，把它猜出来」。"
          "没有模板可套，很多人就卡在这儿了——不是不会写代码，是不知道从哪下手。"),
        L([
            "<b>信号 1</b>：出现「构造」「输出任意一个方案」「最少可能的个数」→ 构造题。"
            "先别写代码，先找<b>必要条件</b>。",
            "<b>信号 2</b>：出现「interactive」「at most k queries」「输出 <code>! x y</code>」→ 交互题。"
            "先把「候选集合」写出来，再想一次询问能<b>排除谁</b>。",
            "<b>信号 3</b>：出现「最小化最大值」「最大化的最小值」→ 二分答案 + 判定；"
            "而判定本身常常就是一道「能不能构造出合法方案」的题（1918D 就是）。",
            "<b>信号 4</b>：<code>n</code> 很小但值域很大，或者题目专门给出 <code>n=2</code> 的样例 → "
            "多半要按 <code>n</code> 分类讨论，小范围暴力手算找规律（1763C 就是）。",
        ]),
        P("四道题由易到难排开：1918D 是「二分 + 构造判定」，1763C 是「先手算小 n、再猜规律」，"
          "1948E 是「必要条件就是下界、构造刚好取到」，最后的 1762D 是交互题，"
          "要靠「每次排除一个候选」把 2n 次询问卡着用满。它们表面上不是一个算法，"
          "但共同的第一步完全一样：<b>把题面里的「任意方案 / 最少次数」翻译成一个能用不等式描述的条件</b>。"),
        P("提前说一句：这一节的代码都很短（最长的也就 60 行），难的是想清楚「为什么这样构造是对的」。"
          "所以下面每道题的思路都比代码长很多，别跳——构造题的思路就是全部。"),
    ],

    derives=[
        DERIVE(
            "构造题：必要 → 构造 → 验证",
            [P("构造题最难的地方不是写代码，是第一步：题面说「输出任意一个合法方案」，"
               "可合法的方案有无数个，从哪一个开始想？很多人上手就试，试了半小时没进展。"
               "正确的顺序是反过来：<b>先问「什么样的方案一定不合法」，把这个限制写成不等式</b>。"
               "这个不等式通常就是答案的形状，甚至直接就是最优值的下界。")],
            [
                ("第一步：找必要条件，它常常就是下界",
                 [P("拿 1948E 举例。一个团里放 <code>s</code> 个点，随便挑两个："
                    "取团里数值最小的点 <code>u</code> 和数值最大的点 <code>v</code>。"
                    "<code>s</code> 个互不相同的整数，最大减最小至少是 <code>s-1</code>；"
                    "而 <code>u≠v</code>，下标差至少是 1。"),
                  P("把这两条塞进连边的条件 <code>|i-j|+|a_i-a_j| ≤ k</code>："
                    "<code>k ≥ (s-1) + 1 = s</code>。所以<b>一个团最多 k 个点</b>，"
                    "n 个点至少要 <code>⌈n/k⌉</code> 个团。这就是答案的下界。")],
                 [P("代真数据验一遍：<code>k=4,n=5</code> 时下界是 <code>⌈5/4⌉=2</code>，"
                    "和样例输出的 <code>q=2</code> 对上；<code>k=16,n=8</code> 时下界是 1，"
                    "样例也是 <code>q=1</code>。下界和样例对上了，说明这个方向大概率就是出题人想让你走的。")]),
                ("第二步：把必要条件做成构造，让界刚好取到",
                 [P("既然每团最多 k 个，那就<b>按每 k 个连续下标切一块</b>，每块自己当团。"
                    "块内怎么排？要的是「下标差 + 数值差 ≤ k」，那就让两个差互补："
                    "前半段从 <code>h=⌈len/2⌉</code> 一路降到 1，后半段从 <code>len</code> 一路降到 <code>h+1</code>。"),
                  C("k = 4 时块内：[2, 1, 4, 3]\nk = 5 时块内：[3, 2, 1, 5, 4]")],
                 [P("同在前半段的两点：下标差是 <code>d</code>，数值差也是 <code>d</code>（都是降 1），"
                    "距离 <code>2d ≤ len-1 ≤ k-1</code>。同在后半段一样。"
                    "一前一后的两点：下标差 <code>d</code>，数值差是 <code>len-d</code>，"
                    "加起来恰好 <code>len ≤ k</code>。<b>最大值正好是块长</b>，一点不浪费。")]),
                ("第三步：验证——拿最极端的那一对去算",
                 [P("构造写完，不要只跑样例就交。挑「最可能超」的那一对：块的首尾两点（距离最大的一对）。"
                    "k=4 的块 <code>[2,1,4,3]</code> 六对距离算出来是 2、4、4、4、4、2，最大 4 = k，稳。"),
                  P("反过来想一个错的构造：如果块内写成单调递增 <code>[1,2,3,4]</code>，"
                    "首尾距离是 <code>3+3=6 > 4</code>，样例当场就挂。这就是为什么验证要挑极端对，"
                    "而不是随便挑一对。")],
                 [P("最后一块不满 k 个也没关系：块越短，距离上界 <code>len</code> 越小，只会更松。"
                    "这一点要在代码里体现——块长取 <code>min(k, n-L+1)</code>，排列按实际长度算。")]),
            ],
            [P("<b>构造题的闭环是三步，而且三步用的是同一组不等式</b>：必要条件证明「不可能比下界更好」，"
               "构造证明「下界能达到」，验证证明「代码真的按构造在跑」。"),
             P("所以下次看到构造题，先别问「怎么造」，先问「什么样的方案一定不行」——"
               "答案往往自己就冒出来了。")],
            cover="覆盖：必要条件 / 下界 / 让界取到的构造 / 极端对验证",
            think=[
                ("为什么「每团最多 k 个」不能靠数相邻两点推出来？",
                 "<b>结论</b>：只能拿数值最小和最大的那一对来推，得到 <code>s ≤ k</code>。"
                 "<b>理由</b>：相邻两点确实都至少贡献 <code>1+1=2</code>，但那是 <code>s-1</code> 对不同点对，"
                 "距离条件是对<b>每一对</b>分别成立、不能相加；只有「数值差 ≥ s−1」和「下标差 ≥ 1」"
                 "被同一对点同时满足时，才能把它们加在一起。"
                 "<b>常见错路</b>：写成「每对至少 2，所以 <code>2(s-1) ≤ k</code>」，得出每团最多 <code>k/2+1</code> 个——"
                 "这个界是假的，n=4,k=4 时明明一个团就能装下 4 个点。"),
                ("构造题怎么快速自检？",
                 "<b>结论</b>：先算「最极端的一对」，再算「边界那一块」。"
                 "<b>理由</b>：构造的错误几乎总出现在边界——块首尾、最后一块、第一段、最大值在端点。"
                 "<b>常见错路</b>：只跑样例。构造题样例通常只有一两组，而且是多解，"
                 "样例过了完全不能说明构造对；1948E 的样例就没覆盖「最后一块不满」的情况。"),
            ]),

        DERIVE(
            "交互题：一次询问排除一个候选",
            [P("交互题不给你数组，只给你提问的机会，而且次数卡得很死。以 1762D 为例："
               "n 个位置里藏着一个 0，每次能问 <code>gcd(p_i,p_j)</code>，总共只有 2n 次。"
               "想在 2n 次内锁定答案，就不能「问一堆然后猜」，而要保证<b>每一次询问都在缩小候选集合</b>。")],
            [
                ("先把「找答案」改写成「缩小候选集」",
                 [P("一开始，0 可能在 n 个位置中的任何一个，候选集是全体。"
                    "我们的目标不是「问出 0 在哪」，而是「把候选集缩到 2 个」——"
                    "因为题目只要求输出两个位置、其中一个含 0。"),
                  P("定一条不变量：<b>每一轮结束时，0 一定还在候选集里</b>。"
                    "只要坚持这条，最后剩下的两个候选里必有一个是 0。")],
                 [P("为什么是 2 个而不是 1 个？因为每次询问得到的是一个 gcd 值，信息量有限；"
                    "而题目恰好只要 2 个，2n 次询问刚好够把 n 个候选砍到 2 个："
                    "每轮 2 次询问砍掉 1 个，砍 <code>n-2</code> 轮，共 <code>2n-4</code> 次。")]),
                ("设计一次「三选二」的淘汰",
                 [P("手里有两个候选 <code>a、b</code>，再拉一个还没问过的新位置 <code>z</code>。"
                    "问两次：<code>g1=gcd(p_a,p_z)</code>、<code>g2=gcd(p_b,p_z)</code>。"
                    "比较 <code>g1</code> 和 <code>g2</code>，就能淘汰一个。"),
                  C(r'''if (g1 > g2)      b = z;   // b 不可能是 0
else if (g2 > g1) a = z;   // a 不可能是 0
// g1 == g2 时：z 不可能是 0，两个候选取都不动''')],
                 [P("靠的是 <code>gcd(0,x)=x</code> 这条性质：<b>0 参与询问时，回答就是另一个人本身，是「最大可能值」</b>。"
                    "所以如果 <code>g1 &gt; g2</code>，那 <code>p_b</code> 一定不是 0——"
                    "否则 <code>g2 = gcd(0,p_z) = p_z ≥ gcd(p_a,p_z) = g1</code>，矛盾。"
                    "反过来 <code>g1 &lt; g2</code> 就淘汰 <code>a</code>。")]),
                ("相等怎么办：淘汰新来的那个",
                 [P("<code>g1 == g2</code> 时，两个候选谁都不能排除。但这时可以排除 <code>z</code>："
                    "如果 <code>p_z=0</code>，那 <code>g1=p_a</code>、<code>g2=p_b</code>；"
                    "而 a≠b 且 p 是排列，<code>p_a≠p_b</code>，不可能相等。所以 <code>z</code> 一定不是 0。"),
                  P("这一条是最容易漏的分支。漏了它，<code>g1==g2</code> 时就只能瞎猜一个淘汰，"
                    "而猜错一次，0 就没了。")],
                 [P("拿样例第二组走一遍：<code>p=[2,4,0,1,3]</code>。候选 (1,2)。"
                    "<code>z=3</code>：<code>gcd(2,0)=2 &lt; gcd(4,0)=4</code> → 淘汰 1，候选 (3,2)。"
                    "<code>z=4</code>：<code>gcd(0,1)=1 = gcd(4,1)=1</code> → 相等，淘汰 4，候选 (3,2)。"
                    "<code>z=5</code>：<code>gcd(0,3)=3 &gt; gcd(4,3)=1</code> → 淘汰 2，候选 (3,5)。"
                    "最后输出 3 和 5，<code>p_3=0</code>，对。")]),
            ],
            [P("<b>交互题的关键不是「问什么」，而是「问完能排除谁」</b>。"
               "每轮 2 次询问、排除 1 个候选，<code>n-2</code> 轮正好 <code>2n-4 ≤ 2n</code> 次，"
               "贴着限制把资源用满。"),
             P("同一套思路可以搬到别的题：先列出候选集，再找一个「回答的单调性」或者「极值性质」"
               "（本题是 <code>gcd(0,x)=x</code> 最大），让一次询问能把某一类候选一次性排除。")],
            cover="覆盖：候选集 / gcd(0,x)=x / 三种分支 / 2n-4 次",
            think=[
                ("1762D 为什么不干脆两两问一遍？",
                 "<b>结论</b>：两两问是 <code>O(n²)</code>，n=2e4 时 2×10⁸ 次，远超 2n。"
                 "<b>理由</b>：我们并不需要知道每一对的信息，只需要「确定两个一定含 0 的位置」；"
                 "把 n 个候选砍到 2 个，最少只要「每轮砍一个」。"
                 "<b>常见错路</b>：先想「谁是 0」再想「怎么问」，于是总想找「能直接确定 p_i=0」的询问；"
                 "实际上 gcd=0 才说明两个都是 0，而排列里只有一个 0，永远问不出这种回答。"),
                ("为什么相等时不能把两个候选都留着、把 z 也留着？",
                 "<b>结论</b>：那样候选会越攒越多，最后没有足够的询问次数把多余的人筛掉。"
                 "<b>理由</b>：每引入一个新位置最多花 2 次询问，只能承担「淘汰 1 个」的预算；"
                 "想留 3 个候选，就要多花一轮去砍，总次数会超过 2n。"
                 "<b>常见错路</b>：相等时「保险起见」把 z 也当候选，最后手里 3 个候选输出哪一个都没把握。"),
            ]),
    ],

    walk=WALK(
        "交互题 IO：把「问一次」封成函数",
        [P("玩具数据：<code>n=3</code>，隐藏排列 <code>p=[2,0,1]</code>，手算三步就够。"),
         P("候选 (1,2)。引入 <code>z=3</code>：<code>gcd(p_1,p_3)=gcd(2,1)=1</code>，"
           "<code>gcd(p_2,p_3)=gcd(0,1)=1</code>，两个相等 → 3 不是 0，淘汰 3，候选还是 (1,2)。"
           "输出 <code>! 1 2</code>，而 <code>p_2=0</code>，正确。这组只花了 2 次询问，上限是 6 次。"),
         P("要求：把「问一次」封装好，主循环只负责淘汰；程序要能处理多组数据。"
           "原题见 <a href=\"https://codeforces.com/problemset/problem/1762/D\" target=\"_blank\" rel=\"noopener\">"
           "Codeforces 1762D · GCD Queries</a>。")],
        [
            ("先写「问一次」的函数：输出要立刻刷出去",
             [P("交互题的输入输出是对话：你说一句，裁判回一句。所以每次输出之后必须 flush，"
                "否则那句话可能还躺在缓冲区里，双方互等，最后判 <code>Idleness limit exceeded</code>。"),
              C(r'''int ask(int i, int j) {
    printf("? %d %d\n", i, j);
    fflush(stdout);        // 关键：不刷新，裁判永远收不到这句询问
    int g;
    scanf("%d", &g);
    return g;
}''')],
             [P("<code>fflush(stdout)</code> 和 C++ 的 <code>endl</code> 是同一个作用，二选一即可，"
                "但不能两个都不用。用 <code>cin/cout</code> 时如果写了 "
                "<code>ios::sync_with_stdio(false)</code>，就更要注意用 <code>endl</code> 而不是 "
                "<code>\"\\n\"</code>——后者不会 flush。")]),
            ("主循环：两个候选，每轮砍掉一个",
             [P("维护 <code>a、b</code> 两个候选，从 3 号位置开始一个个引入。每引入一个 <code>z</code> 问两次，"
                "按三种情况更新候选。"),
              C(r'''int a = 1, b = 2;
for (int z = 3; z <= n; ++z) {
    int ga = ask(a, z), gb = ask(b, z);
    if (ga > gb)      b = z;   // b 若是 0，gb 必是最大值，矛盾
    else if (gb > ga) a = z;   // 对称
    // 相等：z 一定不是 0，候选不动
}''')],
             [P("每轮只淘汰一个，所以 (n−2) 轮之后正好剩两个，不会出现「三个候选挂着不知道选谁」的局面。"
                "把「淘汰」写成一次赋值（<code>b = z</code>），逻辑上就等于「把 z 顶替 b 的位置」，"
                "不容易写漏。")]),
            ("收尾：输出答案，再把 verdict 读掉",
             [P("输出 <code>! x y</code> 之后，裁判会回 1（对）或 −1（错）。这个数必须读掉，"
                "否则下一组读 <code>n</code> 的时候会把它当成 n，从此整组错位。"),
              C(r'''printf("! %d %d\n", a, b);
fflush(stdout);
int verdict;
scanf("%d", &verdict);
if (verdict == -1) return 0;   // 答案错，裁判让你退出''')],
             [P("很多人第一次写交互题就栽在这里：本地测起来「输出全对」，一交就 WA on test 1。"
                "原因就是没读 verdict，第二组开始读到的全是错位的数。")]),
            ("完整程序：拼起来就是可提交版本",
             [P("加上头文件、多组循环和 <code>return 0</code>，就是可以直接交的代码。"),
              C(r'''#include <bits/stdc++.h>
using namespace std;

int ask(int i, int j) {
    printf("? %d %d\n", i, j);
    fflush(stdout);
    int g;
    scanf("%d", &g);
    return g;
}

int main() {
    int T;
    scanf("%d", &T);
    while (T--) {
        int n;
        scanf("%d", &n);
        int a = 1, b = 2;
        for (int z = 3; z <= n; z++) {
            int ga = ask(a, z), gb = ask(b, z);
            if (ga > gb)      b = z;
            else if (gb > ga) a = z;
        }
        printf("! %d %d\n", a, b);
        fflush(stdout);
        int verdict;
        scanf("%d", &verdict);
        if (verdict == -1) return 0;
    }
    return 0;
}''')],
             [P("这份程序对 n=2 也成立：循环一次都不进，直接输出 <code>! 1 2</code>，"
                "而两个位置里必有一个是 0。n=2e4 时询问次数是 <code>2(n-2)=39996</code>，"
                "上限 <code>2n=40000</code>，刚好够。")]),
        ],
        [P("<b>题型特征</b>：题面写 interactive、给出询问次数上限、要求输出 <code>!</code> 开头的答案；"
           "输入输出交替进行。"),
         P("<b>复杂度</b>：每组 <code>2(n-2)</code> 次询问，O(n)；所有 n 之和 ≤2e4。"),
         L(["每次输出后 <code>fflush(stdout)</code> 或用 <code>endl</code>；",
            "输出答案后必须读 verdict，再读下一组的 <code>n</code>；",
            "候选始终只有两个，并且 0 一定在候选里；",
            "相等分支不要瞎猜——它只能证明新来的 z 不是 0。"])],
        cover="覆盖：询问函数 / 候选排除 / flush / 读 verdict",
        tags=["模型：交互题", "询问次数 2n-4", "坑：flush 与 verdict"],
        think=[
            ("本地怎么测交互题？",
             "<b>结论</b>：自己写一个 20 行的裁判脚本，读你的询问、算 gcd 回答、最后检查答案，"
             "顺便统计询问次数。"
             "<b>理由</b>：交互题在 OJ 上只能看到最后一句 WA/TLE，看不出是哪一轮逻辑错；"
             "本地裁判能打印每一轮候选，错在哪一眼就看出来。"
             "<b>常见错路</b>：把样例的交互记录当普通输入喂给程序——样例里混着裁判的回答和你的输出，"
             "直接喂会读错位。"),
        ]),

    problems=[
        PROB(
            name="Blocking Elements",
            pid="1918D",
            rating=1900,
            link="https://codeforces.com/problemset/problem/1918/D",
            statement=[
                P("给一个长度为 <code>n</code> 的正整数数组 <code>a</code>。你可以选若干个位置把它们「阻塞」掉，"
                  "设阻塞的位置是 <code>b_1&lt;b_2&lt;…&lt;b_m</code>（<code>m</code> 可以是 0）。"
                  "阻塞后数组被切成 <code>m+1</code> 段：第一个阻塞点前面、每两个相邻阻塞点之间、最后一个阻塞点后面"
                  "（空段的和算 0）。"),
                P("这份方案的代价 = max(<b>所有被阻塞元素之和</b>, <b>所有段的和中的最大值</b>)。求最小的代价。"),
                P("比如 <code>n=6</code>、<code>a=[1,4,5,3,3,2]</code>，阻塞 2 和 5：阻塞和 <code>4+3=7</code>，"
                  "三段是 <code>[1,1]=1</code>、<code>[3,4]=5+3=8</code>、<code>[6,6]=2</code>，"
                  "代价 <code>max(7,1,8,2)=8</code>。换成阻塞 2 和 4：阻塞和还是 7，三段是 1、5、5，"
                  "代价 <code>max(7,1,5,5)=7</code>，更优。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤30000</code>）。每组第一行 <code>n</code>"
                  "（<code>1≤n≤10⁵</code>），第二行 <code>n</code> 个整数（<code>1≤a_i≤10⁹</code>）。"
                  "所有 <code>n</code> 之和 ≤<code>10⁵</code>。"),
                P("<b>输出</b>：每组一行，最小代价。"),
            ],
            sample_in="3\n6\n1 4 5 3 3 2\n5\n1 2 3 4 5\n6\n4 1 6 3 10 7",
            sample_out="7\n5\n11",
            hint=["代价是「阻塞和」和「最大段和」取 max，两个都长成「不超过 X」的样子。"
                  "能不能二分 X，把最小化变成「能不能做到 ≤ X」？",
                  "判定时从左往右决定谁被阻塞。<code>dp[i]</code> 记「i 被阻塞、前面已经合法」时"
                  "最小的阻塞和；转移要满足「上一段的和 ≤ X」。"],
            idea=[
                P("先看代价的形状：<code>max(阻塞和, 最大段和)</code>，两个部分都要求「不超过某个数」。"
                  "这种「最小化最大值」几乎一定是二分答案：猜一个 <code>X</code>，问「能不能选出一些阻塞点，"
                  "让阻塞和 ≤ X 并且每一段的和也 ≤ X」。为什么可以二分：同一组阻塞方案，在更大的 <code>X</code> "
                  "下依然合法，所以可行性对 <code>X</code> 单调——<code>X</code> 行，<code>X+1</code> 一定行。"),
                P("判定怎么做？从左往右扫，决定哪些位置阻塞。定义 <code>dp[i]</code>："
                  "<b>位置 <code>i</code> 被阻塞，且 <code>1..i-1</code> 已经被合法切分</b>时，"
                  "最小的阻塞和。<code>dp[0]=0</code> 是虚拟起点。为什么只记「最小的阻塞和」就够："
                  "一旦 <code>i</code> 定下来，后面的切分只跟 <code>i</code> 有关，"
                  "之前攒下的阻塞和越小，后面越宽松，绝不会更差——这是标准的交换论证。"),
                P("转移：上一个阻塞点记作 <code>j</code>，那么中间的段是 <code>a[j+1..i-1]</code>，"
                  "它必须 ≤ X，也就是 <code>S[i-1]-S[j] ≤ X</code>（<code>S</code> 是前缀和）。"
                  "满足这个条件的 <code>j</code> 里取 <code>dp[j]</code> 最小的："
                  "<code>dp[i] = a[i] + min dp[j]</code>。加 <code>a[i]</code> 是因为 <code>i</code> 自己也被阻塞，"
                  "它的值要算进阻塞和。"),
                P("暴力枚举 <code>j</code> 是 O(n²)，但这里有个很好的性质：<code>a_i ≥ 1</code>，"
                  "所以 <code>S</code> 严格递增；「<code>S[i-1]-S[j] ≤ X</code>」等价于 "
                  "<code>S[j] ≥ S[i-1]-X</code>，满足它的 <code>j</code> 是下标的一段<b>后缀</b>。"
                  "而 <code>i</code> 变大时 <code>S[i-1]</code> 变大，这个后缀的左端点只会往右移。"
                  "于是可以用单调队列维护「窗口内 <code>dp</code> 的最小值」，每次转移 O(1)，整轮 O(n)。"),
                P("最后一个小技巧：在 <code>n+1</code> 放一个虚拟阻塞点（<code>a[n+1]=0</code>），"
                  "把「最后一段 <code>[j+1,n]</code> 也要 ≤ X」并进同一个转移；判定就变成 "
                  "<code>dp[n+1] ≤ X</code>。二分的范围是 <code>[0, S[n]]</code>：上界取「把所有元素都阻塞」，"
                  "此时阻塞和就是总和。总复杂度 <code>O(n log Σa)</code>，约 47 轮。"),
            ],
            diagram=DIAG("array",
                         cap="样例 1：阻塞 2、4 时，代价 = max(4+3, 1, 5, 5) = 7，这是最优",
                         cells=["1", "4", "5", "3", "3", "2"],
                         hl=[1, 3],
                         marks={1: "阻塞", 3: "阻塞"},
                         note="阻塞和 4+3=7；剩下三段 [1]=1、[3]=5、[5,6]=3+2=5；代价 max(7,1,5,5)=7。"),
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
        vector<long long> a(n + 2, 0), S(n + 2, 0);
        for (int i = 1; i <= n; ++i) {
            cin >> a[i];
            S[i] = S[i - 1] + a[i];
        }
        S[n + 1] = S[n];              // 虚拟终点，值也是 0

        auto check = [&](long long X) -> bool {
            const long long INF = (long long)4e18;
            vector<long long> dp(n + 2, INF);
            dp[0] = 0;                // 虚拟起点
            deque<int> dq;            // 存下标，dp 值单调递增
            for (int i = 1; i <= n + 1; ++i) {
                int j = i - 1;        // 先把 i-1 当作"上一个阻塞点"放进窗口
                if (dp[j] < INF) {
                    while (!dq.empty() && dp[dq.back()] >= dp[j]) dq.pop_back();
                    dq.push_back(j);
                }
                // 段和 S[i-1]-S[j] 超过 X 的 j 再也不能用了
                while (!dq.empty() && S[i - 1] - S[dq.front()] > X) dq.pop_front();
                dp[i] = dq.empty() ? INF : dp[dq.front()] + a[i];
            }
            return dp[n + 1] <= X;
        };

        long long lo = 0, hi = S[n];  // 全阻塞时代价就是总和
        while (lo < hi) {
            long long mid = lo + (hi - lo) / 2;
            if (check(mid)) hi = mid;
            else lo = mid + 1;
        }
        cout << lo << "\n";
    }
    return 0;
}''',
            explain=[
                ("dp[i]", "「i 被阻塞、1..i-1 已合法切分」时最小的阻塞和；只留最小值就够，"
                          "因为后面的切分只跟 i 有关。"),
                ("S[i-1] - S[dq.front()] > X", "队头那个 j 与 i 之间的段和已经超过 X，不能再用；"
                                               "S 单调，所以更靠左的 j 只会更差，直接弹掉。"),
                ("while (dp[dq.back()] >= dp[j]) dq.pop_back()", "单调队列维护窗口里 dp 的最小值；"
                                                                 "被后来更小值支配的 j 永远用不上。"),
                ("dp[i] = dp[dq.front()] + a[i]", "把 i 也阻塞，阻塞和要加上 a[i]。"),
                ("S[n + 1] = S[n]", "虚拟终点的位置在 n+1、值是 0，前缀和沿用 S[n]，"
                                    "这样最后一段也能套同一个转移。"),
                ("return dp[n + 1] <= X", "dp[n+1] 就是「所有段都 ≤ X」时最小的阻塞和，"
                                          "再和 X 比一次，两部分都 ≤ X 才算可行。"),
            ],
            pitfalls=[
                "dp 用 <code>int</code>：<code>n=10⁵</code>、<code>a_i=10⁹</code> 时阻塞和能到 <code>10¹⁴</code>，"
                "开 int 直接溢出。",
                "二分上界写成 <code>10⁹</code>：全部阻塞的代价是 <code>Σa</code>，上界必须取它，"
                "否则可能二不出答案。",
                "单调队列里忘了把 <code>i-1</code> 加进去（或加成了 <code>i</code>）：窗口里少了最新候选，"
                "dp 会凭空变大。",
                "忘了虚拟终点 <code>n+1</code>：最后一段 <code>[j+1,n]</code> 没人检查，"
                "答案会偏小（样例 1 会输出 5 左右）。",
            ],
        ),
        PROB(
            name="Another Array Problem",
            pid="1763C",
            rating=2000,
            link="https://codeforces.com/problemset/problem/1763/C",
            statement=[
                P("给一个长度为 <code>n</code> 的数组 <code>a</code>。一次操作：选两个下标 "
                  "<code>1≤i&lt;j≤n</code>，把 <code>a_i,a_{i+1},…,a_j</code> 这一段全部改成 "
                  "<code>|a_i-a_j|</code>（用的是<b>操作前</b>的 <code>a_i</code> 和 <code>a_j</code>）。"
                  "操作可以做任意多次，也可以一次都不做。"),
                P("求最终数组所有元素之和的最大值。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁵</code>）。每组第一行 <code>n</code>"
                  "（<code>2≤n≤2×10⁵</code>），第二行 <code>n</code> 个整数（<code>1≤a_i≤10⁹</code>）。"
                  "所有 <code>n</code> 之和 ≤<code>2×10⁵</code>。"),
                P("<b>输出</b>：每组一行，最大总和。"),
            ],
            sample_in="3\n3\n1 1 1\n2\n9 1\n3\n4 9 5",
            sample_out="3\n16\n18",
            hint=["先手算 <code>n=2</code> 和 <code>n=3</code>：能做的操作太少，可以枚举。"
                  "再看看 <code>n≥4</code> 时能不能把整个数组都变成最大值——关键是用两次同样的操作造出 0。",
                  "一次操作会把一段变成同一个数；对同一段再做一次，这一段就全变成 0。有了 0，"
                  "就能用 <code>|M-0|=M</code> 把最大值铺开。"],
            idea=[
                P("先看操作能不能让数变大：新值是 <code>|a_i-a_j| ≤ max(a_i,a_j)</code>，"
                  "所以数组的最大值 <code>M</code> 只会变小、不会变大。于是总和永远 ≤ <code>n·M</code>，"
                  "这是全局上界。剩下的问题就是：这个上界能不能取到？答案跟 <code>n</code> 有关，"
                  "所以按 <code>n</code> 分类讨论。"),
                P("<b>n=2</b>：只有一种操作可选（1,2），做 0 次或做 1 次；做 2 次会变成 0，不会更好。"
                  "所以答案是 <code>max(a_1+a_2, 2|a_1-a_2|)</code>。样例 <code>[9,1]</code>："
                  "<code>max(10, 16)=16</code>，正好是样例输出。"),
                P("<b>n=3</b>：想总和最大，最理想的是三个数都变成同一个值 <code>v</code>（和 = <code>3v</code>）。"
                  "能一次覆盖三格的只有操作 (1,3)，它把三个数都变成「当时位置 1 和位置 3 上的数的差的绝对值」。"
                  "而在它之前，位置 1 上的数只可能是 <code>a_1</code> 或 <code>|a_1-a_2|</code>"
                  "（想改位置 1 只能用 (1,2) 或 (1,3)），位置 3 上的数只可能是 <code>a_3</code> 或 "
                  "<code>|a_2-a_3|</code>。所以能当「统一值」的最大数就是 "
                  "<code>M = max(a_1, a_3, |a_1-a_2|, |a_2-a_3|)</code>。"),
                P("这四个候选<b>都能构造出来</b>，用的都是同一个套路：先把不要的那一侧用同一个操作做两次变成 0，"
                  "再用 (1,3) 让 <code>|v-0|=v</code> 铺满。"),
                L([
                    "<code>3a_1</code>：<code>(2,3)</code> 做两次把右边两格清零，再 <code>(1,3)</code>。",
                    "<code>3a_3</code>：对称，<code>(1,2)</code> 做两次再 <code>(1,3)</code>。",
                    "<code>3|a_1-a_2|</code>：先 <code>(1,2)</code> 得到 <code>(x,x,a_3)</code>，"
                    "再 <code>(2,3)</code> 两次清零，最后 <code>(1,3)</code> 铺满。",
                    "<code>3|a_2-a_3|</code>：对称。",
                ]),
                P("为什么不能是 <code>a_2</code>？想铺满必须做一次 (1,3)，而它会把中间那格也覆盖掉，"
                  "<code>a_2</code> 留不下来；碰中间位置的操作同样会改掉它。所以 <code>n=3</code> 的答案是 "
                  "<code>max(a_1+a_2+a_3, 3M)</code>——不操作也是一种方案，必须和原来的和取 max。"
                  "样例 <code>[4,9,5]</code>：<code>M=max(4,5,5,4)=5</code>，<code>3M=15</code>，"
                  "而 <code>sum=18</code>，所以输出 18。"),
                P("<b>n≥4</b>：可以做到 <code>n·M</code>。核心手法是「清零两格 → 用 <code>|M-0|</code> 扩过去」："
                  "因为 <code>n≥4</code>，<code>M</code> 至少有一侧空着两格以上，可以先把这两格用同一个操作做两次变成 0，"
                  "再用一次跨过它们的操作把 <code>M</code> 复制过去；重复几次，某一端就全是 <code>M</code>。"
                  "最后把剩下的那一两格也清零，数组就变成「一端 0、一端 M」，一次 <code>(1,n)</code> 全变 <code>M</code>。"
                  "下面用 <code>[1,9,1,1]</code> 走了一遍：注意 <code>n=3</code> 时两侧总共只有 2 格，"
                  "清不出「两个 0 还保住 M」的局面，这就是为什么 n=3 要单独讨论。"),
            ],
            diagram=DIAG("steps",
                         cap="n≥4 的例子 a=[1,9,1,1]：五步把 4 个数全变成 9，和 36 = 4×9",
                         items=[
                             "初始 [1,9,1,1]，M=9 在位置 2",
                             "操作 (3,4)：|1-1|=0 → [1,9,0,0]",
                             "操作 (2,4)：|9-0|=9 → [1,9,9,9]，M 铺到 2..4",
                             "操作 (1,2)：|1-9|=8 → [8,8,9,9]",
                             "操作 (1,2)：|8-8|=0 → [0,0,9,9]",
                             "操作 (1,4)：|0-9|=9 → [9,9,9,9]，sum=36=n·M",
                         ],
                         note="关键两步都是「同一个区间做两次 = 清零」，然后靠 |M-0|=M 把最大值铺开。"),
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
        vector<long long> a(n);
        for (auto &x : a) cin >> x;
        long long ans;
        if (n == 2) {
            // 不操作，或者把两个都变成 |a1-a2|
            ans = max(a[0] + a[1], 2 * max(a[0] - a[1], a[1] - a[0]));
        } else if (n == 3) {
            // 统一值只可能是这四个之一，取最大的那个
            long long M = max(max(a[0], a[2]),
                              max(max(a[0] - a[1], a[1] - a[0]),
                                  max(a[1] - a[2], a[2] - a[1])));
            ans = max(a[0] + a[1] + a[2], 3 * M);
        } else {
            // n >= 4：可以把整个数组都变成最大值
            long long mx = *max_element(a.begin(), a.end());
            ans = (long long)n * mx;
        }
        cout << ans << "\n";
    }
    return 0;
}''',
            explain=[
                ("if (n == 2)", "只有一种操作可选；做 0 次或 1 次，做 2 次变 0 不会更好。"),
                ("2 * max(a[0] - a[1], a[1] - a[0])", "手写绝对值，避免 abs 在整型上的意外；"
                                                      "a_i ≤ 10⁹，减法和乘 2 都在 long long 里。"),
                ("else if (n == 3)", "三个数时不能直接 n*max：最大值在中间的话会被覆盖掉，"
                                    "能铺满的最大值只有 M。"),
                ("M = max(a[0], a[2], 两个相邻差)", "统一值的四个候选：两端的原值 + 两个相邻差。"),
                ("max(a[0] + a[1] + a[2], 3 * M)", "不动数组也是一种方案，所以和原来的和取 max——"
                                                  "样例 3 就是 sum=18 更大。"),
                ("ans = (long long)n * mx", "n 到 2×10⁵、mx 到 10⁹，乘积 2×10¹⁴，必须 long long。"),
            ],
            pitfalls=[
                "<code>n=3</code> 写 <code>3*max(a)</code>：样例 3 的 <code>[4,9,5]</code> 会输出 27，"
                "正确是 18。",
                "<code>n=2</code> 写 <code>2*max(a)</code>：样例 2 的 <code>[9,1]</code> 会输出 18，正确是 16。",
                "只写 <code>3*M</code> 或 <code>n*M</code>，忘了和原来的和取 max：样例 3 会输出 15。",
                "用 <code>int</code> 存答案：<code>n·M</code> 最大 <code>2×10¹⁴</code>，直接溢出。",
            ],
        ),
        PROB(
            name="Clique Partition",
            pid="1948E",
            rating=2100,
            link="https://codeforces.com/problemset/problem/1948/E",
            statement=[
                P("给两个整数 <code>n</code> 和 <code>k</code>。有 <code>n</code> 个顶点，编号 <code>1..n</code>，"
                  "一开始没有边。你要给每个顶点 <code>i</code> 赋一个整数 <code>a_i</code>，"
                  "要求 <code>a</code> 是 <code>1..n</code> 的一个排列（两两不同）。"),
                P("赋完之后，对每一对 <code>i&lt;j</code>，如果 <code>|i-j| + |a_i-a_j| ≤ k</code>，"
                  "就在 <code>i</code>、<code>j</code> 之间连一条边。"),
                P("问：这张图<b>最少</b>能划分成几个团？（团就是任意两点之间都有边的点集；每个顶点必须恰好属于一个团。）"
                  "你还要把这个划分输出来。"),
                P("<b>输出</b>：每组三行。第一行 <code>n</code> 个互不相同的 <code>1..n</code> 的整数；"
                  "第二行一个整数 <code>q</code>，团数；第三行 <code>n</code> 个 <code>1..q</code> 的整数 "
                  "<code>c_1..c_n</code>，<code>c_u=c_v</code> 表示 <code>u、v</code> 在同一个团。"
                  "<code>q</code> 必须是最小值，多解输出任意一组。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤1600</code>）。每组一行 <code>n,k</code>"
                  "（<code>2≤n≤40</code>，<code>1≤k≤2n</code>）。"),
            ],
            sample_in="3\n2 3\n5 4\n8 16",
            sample_out=("2 1\n1\n1 1\n3 1 5 2 4\n2\n1 1 2 1 2\n"
                        "1 2 3 4 5 6 7 8\n1\n1 1 1 1 1 1 1 1"),
            sample_note=("本题多解，样例只是其中一组合法答案。本页的构造对这三组会输出：\n"
                         "n=2,k=3 → a=[1,2], q=1, c=[1,1]\n"
                         "n=5,k=4 → a=[2,1,4,3,5], q=2, c=[1,1,1,1,2]\n"
                         "n=8,k=16 → a=[4,3,2,1,8,7,6,5], q=1, c=[1,1,1,1,1,1,1,1]\n"
                         "它们和样例不同，但同样合法（每个团内部所有点对的距离都 ≤ k，q 也都是最小值）。"),
            hint=["一个团里最多能放几个点？取团里数值最小和最大的那两个点：数值差至少 <code>s-1</code>，"
                  "下标差至少 1。",
                  "把下标按每 <code>k</code> 个切一块，块内让「下标差」和「数值差」互补："
                  "前半段递减、后半段也递减，跨半段的距离恒等于块长。"],
            idea=[
                P("先把题面压缩成一句话：给每个点配一个值，两点之间的距离是 "
                  "<code>d(i,j)=|i-j|+|a_i-a_j|</code>，距离 ≤ k 的点必须能放进同一个团，问团数最少是多少。"
                  "注意这里的 <code>a</code> 是我们自己选的——所以既可以改距离，也可以改分组，两头都能动。"),
                P("<b>先找必要条件（它直接给出下界）</b>。假设某个团里有 <code>s</code> 个点，"
                  "取其中数值最小的点 <code>u</code> 和数值最大的点 <code>v</code>。因为 <code>s</code> 个值互不相同，"
                  "<code>|a_u-a_v| ≥ s-1</code>；又 <code>u≠v</code>，所以 <code>|u-v| ≥ 1</code>。"
                  "把这两条塞进连边条件：<code>k ≥ |u-v| + |a_u-a_v| ≥ 1+(s-1) = s</code>。"
                  "于是<b>每个团最多 k 个点</b>，<code>q ≥ ⌈n/k⌉</code>。"),
                P("这里最容易错的一步是「把多对点的距离加起来」。距离条件是对<b>每一对</b>分别成立的，"
                  "不同点对的距离不能相加；只有「下标差」和「数值差」落在<b>同一对点</b>上时，"
                  "才能合并成一个不等式。所以只能拿数值最小/最大的那一对来推。"),
                P("<b>再把它做成构造：让界刚好取到</b>。既然每团最多 k 个，那就按每 <code>k</code> 个连续下标切一块，"
                  "每块自己当团。块内长度为 <code>len</code>，令 <code>h=⌈len/2⌉</code>，排列规则是："
                  "前半段从 <code>h</code> 递减到 1，后半段从 <code>len</code> 递减到 <code>h+1</code>。"
                  "比如 <code>len=4</code> 时是 <code>[2,1,4,3]</code>，<code>len=5</code> 时是 "
                  "<code>[3,2,1,5,4]</code>。"),
                P("为什么这样一定是团？分两种情况算距离。"
                  "<b>两点同在半段</b>：下标差是 <code>d</code>，数值差也是 <code>d</code>（两边都在降 1），"
                  "距离 <code>2d ≤ len-1 ≤ k-1</code>。"
                  "<b>两点一前一后</b>：设前面那个在前半段、后面那个在后半段，下标差 <code>d</code>，"
                  "数值差恰好是 <code>len-d</code>，距离 <code>d+(len-d)=len ≤ k</code>。"
                  "所以块内任意两点的距离都不超过块长，块长不超过 k，块就是团。"),
                P("值域也要对上：每块分到连续的一段值（<code>base</code> 一块块累加），"
                  "所有块的长度加起来正好是 <code>n</code>，所以全局恰好是 <code>1..n</code> 的排列。"
                  "团数 <code>q=⌈n/k⌉</code> 正好等于下界，所以这个构造是最优的。"),
                P("最后一块不满 <code>k</code> 也没问题：块越短，块内距离的上界 <code>len</code> 越小，只会更松。"
                  "但块内的排列千万别写成单调递增 <code>[1,2,3,4]</code>——那样同半段还好，"
                  "首尾两点的距离会变成 <code>(len-1)+(len-1)=2len-2</code>，直接爆掉。"),
            ],
            diagram=DIAG("matrix",
                         cap="n=5,k=4 时第一块 a=[2,1,4,3] 的距离表：最大距离正好 4 = k，所以整块是一个团",
                         head_row=["j=1", "j=2", "j=3", "j=4"],
                         head_col=["i=1", "i=2", "i=3", "i=4"],
                         rows=[["0", "2", "4", "4"],
                               ["2", "0", "4", "4"],
                               ["4", "4", "0", "2"],
                               ["4", "4", "2", "0"]],
                         hl=[(0, 2), (0, 3), (1, 2), (1, 3)],
                         note="前两行是前半段（值 2,1），后两列是后半段（值 4,3）：一前一后的四对距离全是 4=块长。"),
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
        vector<int> a(n + 1);
        int base = 0;                       // 当前块分到的值从 base+1 开始
        for (int L = 1; L <= n; L += k) {   // 每 k 个连续下标一块
            int len = min(k, n - L + 1);    // 最后一块可能不满
            int h = (len + 1) / 2;
            for (int t = 1; t <= len; ++t) {
                // 前半段 h..1，后半段 len..h+1
                int v = (t <= h) ? (h - t + 1) : (len + h - t + 1);
                a[L + t - 1] = base + v;
            }
            base += len;
        }
        for (int i = 1; i <= n; ++i) cout << a[i] << " \n"[i == n];
        int q = (n + k - 1) / k;            // 团数：下界，正好能取到
        cout << q << "\n";
        for (int i = 1; i <= n; ++i) cout << (i - 1) / k + 1 << " \n"[i == n];
    }
    return 0;
}''',
            explain=[
                ("int q = (n + k - 1) / k", "团数就是 n/k 向上取整；由「每团 ≤ k 个」这条下界可知它已经最优。"),
                ("for (int L = 1; L <= n; L += k)", "按每 k 个连续下标切块；块与块的下标不重叠。"),
                ("int len = min(k, n - L + 1)", "最后一块可能不满 k 个，排列要按实际长度 len 算，不能写死 k。"),
                ("int h = (len + 1) / 2", "块的中点位置：前半段长 h，后半段长 len-h。"),
                ("v = (t <= h) ? (h - t + 1) : (len + h - t + 1)", "前半段 h..1、后半段 len..h+1；"
                                                                   "这样跨半段的距离恒等于 len。"),
                ("a[L + t - 1] = base + v", "base 让每块拿到连续的一段值，保证全局 1..n 各用一次。"),
            ],
            pitfalls=[
                "块大小取 <code>k/2+1</code>（由错误的「每对至少 2」推出来）：团数会比 <code>⌈n/k⌉</code> 多，"
                "n=4,k=4 时本该 1 个团，会输出 2 个。",
                "块内排列写成单调递增：同半段没问题，但首尾两点的距离是 <code>2(len-1)</code>，"
                "k=4 的块会算出 6 > 4。",
                "团数写成 <code>n/k</code>（向下取整）：n=5,k=4 时输出 1，少了一个团。",
                "值域越界：<code>base</code> 必须按每块实际长度累加，累加错了 <code>a_i</code> 就会重复或超出 <code>1..n</code>。",
            ],
        ),
        PROB(
            name="GCD Queries",
            pid="1762D",
            rating=2100,
            link="https://codeforces.com/problemset/problem/1762/D",
            statement=[
                P("<b>这是一道交互题。</b>有一个隐藏的排列 <code>p</code>，它是 <code>0,1,…,n-1</code> 的一个排列，"
                  "<code>p_i</code> 表示第 <code>i</code> 个位置上的数（下标从 1 开始）。"),
                P("你要找两个下标 <code>x、y</code>（<code>1≤x,y≤n</code>，可以相等），"
                  "使得 <code>p_x=0</code> 或者 <code>p_y=0</code>——也就是这两个位置里至少有一个放着 0。"),
                P("你最多可以问 <code>2n</code> 次。每次询问给两个不同的下标 <code>i、j</code>，"
                  "裁判告诉你 <code>gcd(p_i,p_j)</code>。注意 <code>gcd(0,x)=x</code>：0 和任何数的 gcd 就是这个数本身，"
                  "所以 0 参与询问时，回答会「特别大」。"),
                P("想好之后输出 <code>! x y</code>，裁判回你 1（正确）或 −1（错误）。"
                  "多组数据：读完 <code>n</code> 开始交互，输出答案后必须把那个 1/−1 读掉，再读下一组的 <code>n</code>。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）。每组一个 <code>n</code>"
                  "（<code>2≤n≤2×10⁴</code>），所有 <code>n</code> 之和 ≤<code>2×10⁴</code>。"),
            ],
            sample_in="2\n2\n\n1\n\n1\n5\n\n2\n\n4\n\n1",
            sample_out="? 1 2\n\n! 1 2\n\n\n? 1 2\n\n? 2 3\n\n! 3 3",
            sample_note=("交互题的样例不能逐字符比对：它把两侧的东西拼在一起——数字是裁判给你的输入，"
                         "? / ! 开头的是你的程序要输出的东西。去掉空行按顺序读：\n"
                         "第 1 组 n=2，隐藏排列 p=[1,0]。你输出 ? 1 2，裁判答 1；输出 ! 1 2，裁判答 1"
                         "（正确，因为 p_2=0）。\n"
                         "第 2 组 n=5，隐藏排列 p=[2,4,0,1,3]。你输出 ? 1 2，裁判答 2；"
                         "输出 ? 2 3，裁判答 4；输出 ! 3 3，裁判答 1（正确，因为 p_3=0）。\n"
                         "所以输入那一列 2 2 1 1 5 2 4 1 依次是：t、第一组的 n、两次裁判回答、第二组的 n、"
                         "三次裁判回答；输出那一列才是你的程序该打印的东西。真实交互里没有这些空行。"),
            hint=["题目只要求「两个位置里有一个是 0」，不要求指出是哪一个——所以候选集缩到 2 个就够了。",
                  "gcd(0,x)=x 是「最大可能回答」。维护两个候选 a、b，每次引入新位置 z，"
                  "问 gcd(a,z) 和 gcd(b,z)：回答小的那一方，一定不是 0。"],
            idea=[
                P("注意题目的要求被<b>故意放松</b>了：输出两个位置、只要其中一个是 0 就行，"
                  "不需要指出「是哪一个」。这一点决定了做法——我们只要把候选集缩到 2 个，"
                  "不需要真的把 0 找出来。如果目标改成「输出那个唯一含 0 的位置」，"
                  "同样的询问次数就不够了。"),
                P("关键性质是 <code>gcd(0,x)=x</code>。也就是说，<b>0 参与询问时，回答等于另一个位置上的数本身</b>，"
                  "这是「可能的最大回答」。反过来用：如果两次询问里，某一次的回答比另一次小，"
                  "那么「回答小的那一次」里如果含 0，另一次的回答不可能比它更大。这就是排除的依据。"),
                P("具体做法：维护两个候选 <code>a、b</code>，一开始是 1 和 2。每次引入一个还没问过的位置 "
                  "<code>z</code>，问两次 <code>g1=gcd(p_a,p_z)</code>、<code>g2=gcd(p_b,p_z)</code>，然后看三者关系："),
                L([
                    "<code>g1 &gt; g2</code>：<code>b</code> 一定不是 0。因为若 <code>p_b=0</code>，"
                    "则 <code>g2=p_z ≥ gcd(p_a,p_z)=g1</code>，矛盾。淘汰 <code>b</code>，候选换成 <code>(a,z)</code>。",
                    "<code>g1 &lt; g2</code>：对称，<code>a</code> 一定不是 0，淘汰 <code>a</code>，候选换成 <code>(b,z)</code>。",
                    "<code>g1 = g2</code>：<code>z</code> 一定不是 0。因为若 <code>p_z=0</code>，"
                    "则 <code>g1=p_a</code>、<code>g2=p_b</code>，而 <code>a≠b</code> 且 <code>p</code> 是排列，"
                    "<code>p_a≠p_b</code>，不可能相等。淘汰 <code>z</code>，候选不变。",
                ]),
                P("为什么不变量成立：每轮淘汰的那个，都被上面三条理由之一证明了「不是 0」；"
                  "而 0 要么本来在候选里，要么就是刚引入的 <code>z</code>。所以每轮结束时 0 一定还在候选里，"
                  "走完 <code>z=3..n</code> 之后，<code>(a,b)</code> 里必有一个是 0。"),
                P("次数：从 3 到 n 一共 <code>n-2</code> 个新位置，每个问 2 次，总共 <code>2n-4 ≤ 2n</code>，"
                  "刚好卡着限制。n=2 时循环一次都不进，直接输出 <code>(1,2)</code>——"
                  "排列只有 <code>{0,1}</code>，两个位置里必有一个 0。"),
                P("拿样例第二组走一遍：<code>p=[2,4,0,1,3]</code>。候选 (1,2)。"
                  "<code>z=3</code>：<code>gcd(2,0)=2 &lt; gcd(4,0)=4</code> → 淘汰 1，候选 (3,2)；"
                  "<code>z=4</code>：<code>gcd(0,1)=1 = gcd(4,1)=1</code> → 相等，淘汰 4，候选 (3,2)；"
                  "<code>z=5</code>：<code>gcd(0,3)=3 &gt; gcd(4,3)=1</code> → 淘汰 2，候选 (3,5)。"
                  "最后输出 3 和 5，<code>p_3=0</code>，正确。"),
            ],
            diagram=DIAG("flow",
                         cap="1762D 的一轮：引入 z，问两次，按比较结果淘汰一个候选",
                         items=[
                             "候选 (a,b)，初始 (1,2)；把 z=3..n 一个个引入",
                             {"c": "g1 = gcd(p_a,p_z);  g2 = gcd(p_b,p_z)", "t": "每个 z 花 2 次询问"},
                             {"q": "g1 与 g2 相等？",
                              "yes": "p_z≠0（否则 g1=p_a≠p_b=g2）→ 淘汰 z，候选不变",
                              "no": "看谁大：回答大的那一组里，搭档不可能是 0"},
                             {"q": "g1 > g2 ？",
                              "yes": "p_b=0 会让 g2=p_z≥g1 → 淘汰 b，候选换成 (a,z)",
                              "no": "p_a=0 会让 g1=p_z≥g2 → 淘汰 a，候选换成 (b,z)"},
                             "z 走完后 0 一定在 (a,b) 里 → 输出 ! a b，再读 verdict",
                         ],
                         note="每轮 2 次询问淘汰 1 个候选，n-2 轮共 2n-4 次，不超过 2n。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n;
        cin >> n;

        auto ask = [&](int i, int j) -> int {
            cout << "? " << i << " " << j << endl;   // endl 会 flush
            int g;
            cin >> g;
            return g;
        };

        int a = 1, b = 2;                    // 两个候选，0 一定在里面
        for (int z = 3; z <= n; ++z) {
            int g1 = ask(a, z);
            int g2 = ask(b, z);
            if (g1 > g2) {
                b = z;                       // 若 p_b=0 则 g2=p_z>=g1，矛盾 → 淘汰 b
            } else if (g2 > g1) {
                a = z;                       // 对称，淘汰 a
            }
            // g1 == g2：若 p_z=0 则 g1=p_a≠p_b=g2，矛盾 → 淘汰 z，候选不动
        }
        cout << "! " << a << " " << b << endl;
        int verdict;
        cin >> verdict;                      // 必须读掉，否则下一组读错位
        if (verdict == -1) return 0;
    }
    return 0;
}''',
            explain=[
                ("cout << \"? \" << i << \" \" << j << endl", "endl 会 flush；"
                                                              "少了刷新，裁判收不到询问，判 Idleness limit exceeded。"),
                ("int a = 1, b = 2", "候选集只维护两个；n=2 时循环不执行，直接输出这两个。"),
                ("if (g1 > g2) b = z", "淘汰 b 并把 z 顶替进来：若 p_b=0，g2=p_z 不可能小于 g1。"),
                ("else if (g2 > g1) a = z", "对称分支，淘汰 a。"),
                ("g1 == g2 什么都不做", "相等只能证明 z 不是 0（否则 g1=p_a、g2=p_b 且两者不同），"
                                        "所以淘汰 z，候选保持。"),
                ("cin >> verdict", "读完 ! 之后的 1/−1；不读的话，下一组的 n 会读到这个 1 或 −1。"),
            ],
            pitfalls=[
                "忘记 flush（用 <code>\"\\n\"</code> 又关了同步）：输出卡在缓冲区，双方互等，"
                "判 <b>Idleness limit exceeded</b>。",
                "<code>g1 == g2</code> 时把 <code>a</code> 或 <code>b</code> 换掉：相等只能推出 <code>z≠0</code>，"
                "换掉候选就可能把真正的 0 扔掉。",
                "输出 <code>! x y</code> 后不读 verdict：下一组读到的是 1/−1，整组数据错位。",
                "每轮多问一次 <code>gcd(a,b)</code>：每轮 3 次就变成 <code>3n</code>，超限；"
                "本题每轮只允许 2 次。",
            ],
        ),
    ],

    warn=[
        "交互题把 <code>endl</code> 换成 <code>\"\\n\"</code>，又关了同步：输出留在缓冲区里，裁判收不到，"
        "判 <b>Idleness limit exceeded</b>。要么用 <code>endl</code>，要么显式 <code>fflush(stdout)</code>。",
        "交互题输出 <code>! x y</code> 之后不读那 1/−1：下一组的 <code>n</code> 读到的是上一组的 verdict，"
        "从此整组数据错位，样例都能过、一交就 WA。",
        "1763C 的 <code>n=3</code> 直接写 <code>3*max(a)</code>：样例 3 的 <code>[4,9,5]</code> 会输出 27，"
        "正确答案是 18——9 在中间，任何覆盖中间位置的操作都会把它换掉。",
        "1918D 的 <code>dp</code> 用 <code>int</code>：<code>n=1e5</code>、<code>a_i=1e9</code> 时阻塞和能到 1e14，"
        "而且二分上界也别写成 <code>1e9</code>，要取 <code>sum(a)</code>。",
        "1948E 把块大小取成 <code>k/2+1</code>：团数会比 <code>⌈n/k⌉</code> 多，不是最小；"
        "块大小取 <code>k</code> 才刚好卡到下界。",
    ],

    math=MATH(
        "资源够不够：块、二分、询问三个计数",
        [P("构造题和交互题的复杂度常常不是「O(n log n)」这种形式，而是「资源够不够」："
           "1948E 问最少几个团，1918D 问最少多少代价，1762D 问最多问几次。"
           "这类题的核心是把资源写成公式，再看构造能不能达到。"),
         T(["资源", "上下界怎么来", "公式", "代入实例"], [
             ["1948E 每团最多几个点", "取数值最小/最大的两点：数值差 ≥ s−1，下标差 ≥ 1",
              "s ≤ k", "k=4 → 最多 4 个点"],
             ["1948E 最少团数", "总点数 ÷ 每团上限，向上取整", "⌈n/k⌉", "n=5,k=4 → 2"],
             ["1918D 二分轮数", "代价不超过 Σa，每轮折半", "⌈log₂(Σa+1)⌉", "Σa=1e14 → 47 轮"],
             ["1918D 单轮判定", "单调队列维护窗口最小 dp", "O(n)", "47×1e5 ≈ 5×10⁶"],
             ["1762D 询问次数", "每个新下标问 2 次", "2(n−2)", "n=2×10⁴ → 39996 ≤ 2n"],
             ["1762D 信息量视角", "每次 gcd 只能排除一个候选",
              "n−2 轮", "n=2 时一轮都不用问"],
         ]),
         P("最后一行值得多想一秒：如果按信息论算，n 个候选至少要 <code>⌈log₂n⌉</code> 次「是/否」回答；"
           "但这里每次询问得到的不是一个 bit，而是一个能「排除一个候选」的比较结果，"
           "所以总次数是线性的 <code>2n</code>。"),
         P("记住这个感觉：<b>二分是「每次把范围砍一半」，排除法是「每次把候选砍一个」</b>。"
           "两者都叫「缩小搜索空间」，但代价差一个量级。赛场上先估计你要砍多少，再决定用哪个。")],
    ),

    reproduce=[
        "对 1918D：在纸上手算 <code>check(7)</code> 在样例 1 上的 <code>dp</code> 数组，"
        "答案应该是 <code>0,1,4,5,7,8,7,7</code>（多了一个虚拟终点），确认 <code>dp[7]=7 ≤ 7</code>；"
        "再手算 <code>check(6)</code>，应该返回 false。",
        "对 1763C：写 20 行暴力，枚举所有可达状态（每次把一段变成 <code>|a_i-a_j|</code>，用 set 去重），"
        "对 <code>n=2,3,4</code> 的随机小数据跑一遍，验证「n=2 取两者较大、n=3 是 <code>max(sum, 3M)</code>、"
        "n≥4 是 n·max」这三条公式。",
        "对 1948E：写一个 checker——检查 <code>a</code> 是 1..n 的排列、每个团内部所有点对的距离 ≤ k、"
        "团数等于 <code>⌈n/k⌉</code>；然后对 <code>2≤n≤40</code>、<code>1≤k≤2n</code> 全部跑一遍。"
        "这一步能立刻抓出「块内排列写成单调递增」之类的错。",
        "对 1762D：写一个本地裁判（读隐藏排列、回答 gcd、最后检查答案、统计询问次数），"
        "随机 100 组排列对拍，确认每组询问次数 ≤ 2n，并且 n=2 时程序不问任何问题也能过。",
    ],

    think=[
        ("为什么 1918D 可以二分答案，1763C 就不行？",
         "<b>结论</b>：1918D 的可行性随 X 单调（X 行，X+1 一定行），1763C 的答案没有这种单调的判定量。"
         "<b>理由</b>：1918D 的代价是「最小化最大值」，同一组阻塞方案在更大的 X 下依然合法，"
         "所以「能否 ≤ X」是单调的；1763C 的答案要么是 <code>n·max</code>、要么是 <code>sum</code>、"
         "要么是 <code>3M</code>，是几种情况取最大，中间没有「X 行不行」这种判定。"
         "<b>常见错路</b>：对 1763C 也去二分「能不能达到某个和」——首先这不单调，"
         "其次就算单调也写不出判定函数（要枚举操作序列）。"),
        ("1948E 里，为什么每团上限是 k 而不是 k/2？",
         "<b>结论</b>：因为要拿「数值最小和最大的同一对点」来推：数值差 ≥ s−1，下标差 ≥ 1，合起来 s ≤ k。"
         "<b>理由</b>：条件 <code>|i−j|+|a_i−a_j| ≤ k</code> 是对每一对点分别成立的，不同点对的距离不能相加；"
         "只有同一对点同时提供「下标差」和「数值差」时才能合并成一个不等式。"
         "<b>常见错路</b>：数 <code>s−1</code> 对相邻点、每对至少 2，得出 <code>2(s−1) ≤ k</code>，"
         "于是每块只放 <code>k/2+1</code> 个——n=4,k=4 时本该一个团装完，这样会输出 2 个团，不是最小。"),
        ("1762D 相等时为什么淘汰 z，而不是 a 或 b？",
         "<b>结论</b>：相等只能推出「z 不是 0」，推不出 a、b 任何一个人的信息。"
         "<b>理由</b>：若 <code>p_z=0</code>，则 <code>g1=p_a</code>、<code>g2=p_b</code>，"
         "排列保证两者不同，不可能相等；反过来若 <code>p_a=0</code>，"
         "<code>g1=p_z</code> 完全可能等于 <code>g2=gcd(p_b,p_z)</code>（比如 <code>p_z=2, p_b=4</code>）。"
         "<b>常见错路</b>：相等时觉得「两个候选都危险」，随手淘汰一个，把真正的 0 淘汰掉——"
         "这种情况在本地对拍里非常容易复现（n=3、p=[0,1,2] 试一下）。"),
        ("构造题写完，最该检查哪一对点/哪一段？",
         "<b>结论</b>：检查「按你的构造最极端的那一对」和「最短/最长的那一块」。"
         "<b>理由</b>：构造的错几乎总在边界——块的首尾、最后一块不满、第一段没有左邻居、最大值在端点。"
         "<b>常见错路</b>：只跑样例。构造题多解，样例只覆盖一两种规模；"
         "1948E 的样例里 n=5,k=4 就恰好没出现「块内只剩 1 个点」的情况，"
         "n=2,k=1 这种边界更是完全没覆盖。"),
    ],

    refs=[
        "Codeforces 官方交互题指南：<a href=\"https://codeforces.com/blog/entry/45307\" target=\"_blank\" rel=\"noopener\">Interactive Problems: Guide for Participants</a>。",
        "构造类题单：<a href=\"https://codeforces.com/problemset?tags=constructive%20algorithms\" target=\"_blank\" rel=\"noopener\">Codeforces · constructive algorithms</a>。",
        "交互类题单：<a href=\"https://codeforces.com/problemset?tags=interactive\" target=\"_blank\" rel=\"noopener\">Codeforces · interactive</a>。",
    ],
)
