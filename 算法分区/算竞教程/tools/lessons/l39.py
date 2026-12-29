# -*- coding: utf-8 -*-
"""第 39 节 · 质数与整除：筛法与分解"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

SEC.append(P("唯一分解定理保证每个大于 1 的正整数都能唯一拆成质数之积，因此数论题的第一步几乎总是判素、建质数表或分解质因数。"
             "本节按三个主题展开：先讲单数 <b>试除判素与质因数分解</b>（上界 √n），再讲整段 <b>埃氏筛与线性筛</b>（含最小质因子表 lpf），最后讲大右端小长度的 <b>区间筛</b>。"))

SEC.append(Q("判一个数是不是质数，试到 √n 就够；找一整段的质数，用筛；"
             "分解一个数，同样只试到 √n，最后剩下的那部分不用再试。"))

SEC.append(T(["要做的事", "数据规模", "用什么", "复杂度"], [
    ["判单个 n 是否质数", "n ≤ 10^12", "试除到 √n", "≤ 10^6 次除法"],
    ["求 2..n 的全部质数", "n ≤ 10^7", "埃氏筛", "O(n log log n)"],
    ["同上，还要最小质因子", "n ≤ 10^7", "线性筛", "O(n)"],
    ["分解一个 n", "n ≤ 10^12", "试除到 √n", "≤ 10^6 次除法"],
    ["[L, R] 内的质数", "R ≤ 10^12，R−L ≤ 10^6", "区间筛", "O(√R + (R−L)·log log R)"],
]))

# ================================================================ 主题一：试除法判素与分解质因数
SEC.append(INTRO(
    "试除法判素与分解：上界 √n 与唯一分解",
    what=[
        P("大于 1 的整数中，除 1 和自身外无其他正因子的是<b>质数</b>，否则为<b>合数</b>；每个大于 1 的整数都能唯一写成质数幂乘积。"
          "对单个数 n 做试除时，只需试到 √n 即可完成判素或质因数分解。"),
    ],
    can=[
        L([
            "O(√n) 判定单个 n（≤ 10<sup>12</sup>）是否质数，跳过偶数后最多约 5×10<sup>5</sup> 次取模；",
            "O(√n) 分解单个 n 的全部质因子与指数，每除尽一个因子上界自动跟着收紧。",
        ]),
    ],
    frame=[
        T(["写法要素", "含义与防坑"], [
            ["if (n &lt; 2) return false;", "0 和 1 不是质数，漏掉会让答案多算一个 1。"],
            ["if (n % 2 == 0) return n == 2;", "2 是唯一偶质数，特判后只试奇数（<code>i += 2</code>），工作量减半。"],
            ["i &lt;= n / i", "等价于 <code>i * i &lt;= n</code> 但永不溢出（<code>i * i</code> 在 int 下接近 2<sup>31</sup> 时溢成负数死循环）。"],
            ["分解收尾 if (n &gt; 1)", "试除结束后若剩下的 n &gt; 1，必是最后一个质因子（指数 1），不能漏。"],
        ]),
        C(r'''bool isPrime(long long n) {
    if (n < 2) return false;
    if (n % 2 == 0) return n == 2;
    for (long long i = 3; i <= n / i; i += 2)
        if (n % i == 0) return false;
    return true;
}''', "试除法判素最小框架"),
        DIAG("flow", cap="试除法判素的三道门：先砍掉 0/1，再单独处理偶数，最后只试到 √n 的奇数", items=[
            "输入 n（用 long long，因为 n 会到 10^12）",
            {"q": "n < 2 吗？", "yes": "return false：0 和 1 都不是质数", "no": "进下一道门"},
            {"q": "n % 2 == 0 吗？", "yes": "return n == 2：偶数里只有 2 是质数", "no": "n 必是奇数，从 3 开始只试奇数"},
            {"c": "for (long long i = 3; i <= n / i; i += 2)", "t": "循环条件等价于 i·i ≤ n，但永远不溢出；步长 2 把候选数砍掉一半"},
            {"q": "n % i == 0 吗？", "yes": "return false：找到一个真因子就立刻收工", "no": "i 加 2，继续试下一个奇数"},
            "循环跑完一个因子都没找到 → return true",
        ]),
    ],
    cover="覆盖：isPrime / 上界 √n / 0 与 1 / n/i 防溢出",
))

SEC.append(DERIVE(
    "为什么试到 √n 就够，且循环条件必须写 i <= n / i",
    [P("判 n ≤ 10<sup>12</sup> 是否质数，试到 n−1 要 10<sup>12</sup> 次除法（跑一小时）；"
       "即使压到 √n，把条件写成 <code>i * i &lt;= n</code> 也会在接近 INT_MAX 时直接 TLE。")],
    [
        ("反证压缩上界：合数必有不超过 √n 的真因子",
         [P("若 n 为合数，必可写为 <code>n = a·b</code> 且 <code>2 ≤ a ≤ b</code>。两边同乘 a 得 <code>a² ≤ a·b = n</code>，即 <code>a ≤ √n</code>。"
            "因此“2..√n 全无因子”与“n 是质数”等价，n = 10<sup>12</sup> 时从 10<sup>12</sup> 次直降到 10<sup>6</sup> 次（只试奇数再减半）。")],
         [P("同一结论也保证分解质因数循环结束时，若剩余 <code>n &gt; 1</code>，它绝不可能是合数（否则它的 ≤ √n 因子早已被除走），必然是质数。")]),
        ("上界写除法不写乘法：杜绝 46341² 溢出死循环",
         [DIAG("compare", cap="判素/分解的循环上界：i * i <= n 会溢出成负数，i <= n / i 永远不会",
               left=("写 i * i <= n，且 i 是 int（错）", [
                   "n = 2147483647（2³¹−1），i 一路试到 46341",
                   "i·i = 2147488281，比 INT_MAX 大 4634",
                   "溢出成负数，于是 i·i <= n 恒成立",
                   "循环再也停不下来 → TLE，小数据点全过、大数据点全挂"]),
               right=("写 i <= n / i（对）", [
                   "n / i 是整数除法，i 最多走到 ⌊√n⌋ 附近",
                   "n = 10^12 时 i 到 10^6 就停，共 10^6 次除法",
                   "全程只有除法、没有乘法，不存在溢出",
                   "同一份代码换成 long long 的 n 也不用改"]),
               note="两种写法在 n ≤ 10^9 时结果一模一样，小样例永远暴露不了，所以这是必须背下来的一条")],
         [P("规模红线：单次判素 ≤ 10<sup>12</sup> 很快，但要判 10<sup>5</sup> 个数就会达到 2.2×10<sup>9</sup> 次，必须换筛法（下一主题）。")]),
    ],
    [P("<b>试除上界 √n 把复杂度压掉六个数量级，循环条件一律写 i &lt;= n / i 永防溢出</b>。")],
    cover="覆盖：√n 证明 / i <= n/i 防溢出 / 分解收尾",
    think=[
        ('如果有 10<sup>5</sup> 个不超过 10<sup>12</sup> 的数要判素，筛法筛不到 10<sup>12</sup>，逐个试除又要 10<sup>5</sup>×10<sup>6</sup> 次，你会怎么折中？（提示：试除时只除以质数，能省多少？）', '折中的关键是把“试除的候选”从 10<sup>6</sup> 个整数换成 10<sup>6</sup> 以内的 78498 个质数，省 12.7 倍：总量从 10<sup>11</sup> 降到约 7.8×10<sup>9</sup>。这还不够稳，所以同时要加两条：一旦 p &gt; n/p 立刻停；大部分合数会被前几十个小质数除掉，实际远小于最坏值。剩下最坏的情况（10<sup>5</sup> 个大质数）才需要 Miller-Rabin。常见错路：为每个数都重新筛一遍 10<sup>6</sup> 的表（筛 10<sup>5</sup> 次），或者忘了 p &gt; n/p 的提前退出。'),
        ('为什么 1 既不算质数也不算合数？如果把 1 当质数，唯一分解定理会怎么破？举个具体的反例。', '质数的定义是“恰有两个正因子”，合数是“因子多于两个”；1 只有一个因子（它自己），两边都不沾。把 1 当质数，唯一分解就变成 6 = 2×3 = 1×2×3 = 1×1×2×3 = …，同一个数有无数种写法，“唯一”当场作废。所以唯一分解定理的前提必须写“大于 1 的整数”，这个前提不是客套。常见错路：筛表忘了 isp[1] = false，1 被当成质数装进口袋，P5723 的第二行从 100 变成 101。'),
        ('n = 10<sup>18</sup> 时还能筛吗？不能的话，判断一个 10<sup>18</sup> 的数是否质数，有什么别的思路？', '不能筛：10<sup>18</sup> 个 bool 就是 10<sup>18</sup> 字节，约 10<sup>9</sup> GB，连分配都做不到；试除到 10<sup>9</sup> 也远超时限。思路是换判定方式：Miller-Rabin 概率判素，配合快速幂，复杂度 O(k log³n)，取前 12 个质数 2、3、5、…、37 作底数时，在 64 位范围内是<b>确定</b>正确的；要分解则用 Pollard-Rho。常见错路：以为“把筛的上界开大一点”或“少开几个数组”就能糊过去；或者仍然去试除到 √n——10<sup>18</sup> 的平方根是 10<sup>9</sup>，10<sup>9</sup> 次除法必 TLE。'),
    ],
))

SEC.append(WALK(
    "用法 · 分解质因数：边除边缩上界，剩下的必是质数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1075" target="_blank" rel="noopener">洛谷 P1075 质因数分解</a> <span class="badge diff">普及-</span> —— '
       '已知 n = p·q（两不同质数之积，n ≤ 2×10<sup>9</sup>），求较大质数（试除到 √n 找第一个因子 p，答 n/p，完整代码见节末挑战题）。'
       '本卡落地通用版：把任意 n ≤ 10<sup>12</sup> 分解为质因子幂乘积。'),
     C("输入：360\n输出：360 = 2^3 * 3^2 * 5", "样例")],
    [
        ("① 动态缩上界 p <= n / p，while 一次把 p 除干净",
         [C(r'''for (long long p = 2; p <= n / p; ++p) {   // 上界随 n 缩小自动收紧
    if (n % p != 0) continue;
    int c = 0;
    while (n % p == 0) { n /= p; ++c; }    // 除干净，c 是指数
    if (!first) cout << " * ";
    cout << p << "^" << c;
    first = false;
}''', "试除并除干净"),
          DIAG("steps", cap="分解 360 的完整轨迹：每轮把一个 p 除干净，n 一边变小、循环上界跟着收紧", items=[
              "p = 2：360 → 180 → 90 → 45，连除 3 次，记下 2^3",
              "p = 3：45 → 15 → 5，连除 2 次，记下 3^2",
              "p = 4：此时 n = 5，循环条件 4 ≤ 5 / 4 = 1 已不成立，循环直接退出",
              "退出后 n = 5 > 1，所以还要补记一项 5^1——漏掉它答案就少一个质因子",
              "最终 360 = 2^3 × 3^2 × 5，三个质因子都是循环里一个个除出来的",
          ])],
         [P("内层必须用 <code>while</code> 而非 <code>if</code>：若只除一次，360 会残留合数因子 4 和 15；因为每次除干净，后面遇到合数 p 时 <code>n % p</code> 必然不为 0。")]),
        ("② 收尾补记：剩下的 n > 1 必是质数",
         [C(r'''if (n > 1) {                               // 剩下的必是大于 √原数 的唯一大质因子
    if (!first) cout << " * ";
    cout << n << "^1";
}''', "补最后一项")],
         [P("例如 n = 14：p = 2 除完剩 7，循环条件 3 ≤ 7/3 = 2 不成立退出，全靠这里补出 <code>7^1</code>。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n;
    cin >> n;
    cout << n << " = ";

    bool first = true;
    for (long long p = 2; p <= n / p; ++p) {   // 上界跟着 n 一起缩小
        if (n % p != 0) continue;              // p 不是因子
        int c = 0;
        while (n % p == 0) { n /= p; ++c; }    // 除干净，c 就是指数
        if (!first) cout << " * ";
        cout << p << "^" << c;
        first = false;
    }
    if (n > 1) {                               // 剩下的一定是质数
        if (!first) cout << " * ";
        cout << n << "^1";
    }
    cout << "\n";
    return 0;
}''', "完整代码：试除分解质因数")],
         [P("复杂度 O(√n)，n ≤ 10<sup>12</sup> 最多 10<sup>6</sup> 轮；拿到所有 (p, c) 后，约数个数 Π(c+1)、约数和与欧拉函数都一步算完。")]),
    ],
    [P("题型特征：看到“质因数分解 / 约数个数 / 约数和 / 最大质因子 / 欧拉函数”，第一步就是这套试除循环。"),
     P("复杂度：O(√n)，n 到 10<sup>18</sup> 须换 Miller–Rabin + Pollard–Rho。"),
     P("常见坑：<code>while</code> 写成 <code>if</code> 没除透；漏写 <code>if (n &gt; 1)</code>；<code>p * p &lt;= n</code> 配 int 溢出死循环。")],
    cover="覆盖：洛谷 P1075 / 试除分解 / n^1 收尾",
    tags=["模型：试除分解", "O(√n)", "坑：while 要除干净"],
))

# ================================================================ 主题二：埃氏筛与线性筛
SEC.append(INTRO(
    "埃氏筛与线性筛：批量筛出 2..n 的质数表",
    what=[
        P("求一整段 2..n 的所有质数，反过来从质数出发<b>划掉倍数</b>，避免逐个试除的 O(n√n)。"
          "<b>埃氏筛</b>代码极短、常数极小（O(n log log n)）；<b>线性筛（欧拉筛）</b>保证每个合数只被最小质因子划一次（O(n)），并顺手产出最小质因子表 <code>lpf</code>。"),
    ],
    can=[
        L([
            "<b>埃氏筛</b>：n = 10<sup>7</sup> 仅约 0.06 秒，只求质数表时最省事；",
            "<b>线性筛</b>：n = 10<sup>8</sup> 级别或需要 <code>lpf</code>（O(log n) 分解任意 ≤ n 的数）/ 积性函数时必选；",
            "<b>省内存技巧</b>：用 <code>bool</code> / <code>vector&lt;char&gt;</code> 替代 <code>int</code>，n = 10<sup>7</sup> 时 10 MB 对 40 MB。",
        ]),
    ],
    frame=[
        T(["对比项", "埃氏筛", "线性筛（欧拉筛）"], [
            ["复杂度", "O(n log log n)（n=10<sup>7</sup> 时常数 ≈ 2.8）", "严格 O(n)"],
            ["外层循环上界", "到 <code>√n</code>（<code>i &lt;= n / i</code>）即可", "必须跑满 <code>n</code>（<code>i &lt;= n</code>）"],
            ["核心动作", "质数 i 从 <code>j = i * i</code> 起以步长 i 划 0", "用已知 <code>primes</code> 划 <code>p * i</code>，遇 <code>i % p == 0</code> 立刻 <code>break</code>"],
            ["副产物", "仅质数标记表 <code>isp[]</code>", "有序质数表 <code>primes</code> + 最小质因子表 <code>lpf[]</code>"],
        ]),
        DIAG("array", cap="n = 16 时埃氏筛实际划掉的那些数：高亮的是被标成合数的位置",
             cells=["2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16"], idx=True,
             hl=[2, 4, 6, 7, 8, 10, 12, 13, 14],
             note="i=2 从 4 起划掉 4 6 8 10 12 14 16；i=3 从 9 起划掉 9 15；i=4 自己已是合数跳过。没被高亮的 2 3 5 7 11 13 就是全部质数。"),
        C(r'''// 埃氏筛最小框架
vector<char> isp(n + 1, 1);
isp[0] = isp[1] = 0;
for (int i = 2; i <= n / i; ++i)
    if (isp[i])
        for (int j = i * i; j <= n; j += i) isp[j] = 0;''', "埃氏筛最小框架"),
    ],
    cover="覆盖：埃氏筛 / 线性筛 / isp 与 lpf 表",
))

SEC.append(DERIVE(
    "埃氏筛的双优化，与线性筛靠一句 break 压到 O(n)",
    [P("逐个试除 2..n 在 n = 10<sup>7</sup> 时要 3×10<sup>9</sup> 次除法；改划倍数后，埃氏筛仍会把 30 被 2、3、5 各划一次，如何把重复标记彻底清零？")],
    [
        ("埃氏筛的两个独立优化：外层到 √n，内层从 i·i 起",
         [P("<b>优化一（外层到 √n）</b>：任何 ≤ n 的合数必有 ≤ √n 的质因子，超过 √n 的质数其最小未划倍数 i² &gt; n，不会划掉新数。"),
          P("<b>优化二（内层从 i·i 起）</b>：2i、3i、…、(i−1)i 早已含小于 i 的因子、被更小质数划掉，直接从 <code>i * i</code> 开始即可。")],
         [P("两个优化各管一层循环，谁也不能替代谁；总标记次数 Σ<sub>p ≤ n</sub> n/p = O(n log log n)。")]),
        ("线性筛：if (i % p == 0) break 保证每个合数只被最小质因子划一次",
         [P("外层跑 <code>i = 2..n</code>，内层从小到大枚举质数 <code>p</code> 标记 <code>p·i</code>。当 <code>i % p == 0</code> 时，说明 <code>p</code> 已是 <code>i</code> 的最小质因子："
            "若继续拿更大的质数 <code>p′</code> 去标 <code>p′·i</code>，它的最小质因子仍是 <code>p</code> 而不是 <code>p′</code>，后面会被 <code>p</code> 再标一次。"),
          P("因此遇到 <code>i % p == 0</code> 立刻 <code>break</code>，每个合数 k 唯一在 <code>i = k / lpf[k], p = lpf[k]</code> 时被划一次，总操作 ≤ n，同时精确填出 <code>lpf[p * i] = p</code>。")],
         [P("注意：线性筛外层必须跑到 <code>n</code>（不能照搬埃氏筛只到 √n），且越界判断要强转 <code>(long long)p * i &gt; n</code> 防 int 溢出。")]),
    ],
    [P("<b>埃氏筛双优化达 O(n log log n)；线性筛靠 i % p == 0 处 break 做到每个合数唯一标记，达成严格 O(n) 与最小质因子表 lpf</b>。")],
    cover="覆盖：埃氏筛双优化 / 线性筛 break 证明 / lpf",
    think=[
        ('怎么用筛法一次求出 1..n 每个数的约数个数，而不是逐个分解？状态该怎么设计？', '不用分解，反着来：让每个数 i 主动去给自己的所有倍数记一笔。<code>for (i = 1..n) for (j = i; j &lt;= n; j += i) ++d[j];</code>，d[k] 就是 k 的约数个数，复杂度是调和级数 Σ n/i = O(n log n)，n = 10<sup>6</sup> 时约 1.4×10<sup>7</sup> 次。状态设计就是“d[k] = 目前统计到的约数个数”，i 从 1 开始——漏掉 1 会少算每个数的约数 1。常见错路：想“先分解每个数再乘 (eᵢ+1)”，那要每个数都分解，退化成 O(n√n)；同理约数和只要把 ++d[j] 换成 d[j] += i。'),
        ('如果一个合数被它的两个质因子各划了一次，答案会错吗？会错的是哪个量？这解释了线性筛存在的理由吗？', '答案不会错：两次都是把同一个位置赋成 0，标记是单向的，重复划不会把质数划成质数之外的东西。错的是<b>工作量</b>——埃氏筛的内层总次数是 Σ n/p 而不是 n，多出来的那个 log log n 就是重复划的代价。所以线性筛存在的理由不是“改答案”，是把每个合数限定为只被最小质因子划一次，把总次数压到 n，同时顺手拿到埃氏筛给不了的 lpf（埃氏筛只知道“是合数”，不知道最小质因子是谁）。常见错路：以为重复标记会让某个数被误判——真正会误判的是忘了 isp[1] = false，那是另一回事。'),
        ('有了 lpf 表以后，怎么把一个数 n 在 O(log n) 内分解完？写出循环，并说明为什么它比试除到 √n 快。', '循环是 <code>while (n &gt; 1) { p = lpf[n]; while (n % p == 0) n /= p; }</code>：lpf 直接告诉你下一个因子是谁，不用再从 2 一个个试。每轮至少把 n 除以 2，不同质因子个数不超过 log₂n，每轮的除法总次数就是指数和，也 ≤ log₂n，所以 n = 10<sup>12</sup> 时最多约 40 次除法，而试除要 10<sup>6</sup> 次。常见错路：内层把 while 写成 if，同一个质因子只除一次，剩下的数就不再是质数；还有忘了 lpf 表只能覆盖筛过的范围（一般 10<sup>7</sup>），n 更大就得先试除小因子再用别的办法。'),
    ],
))

SEC.append(WALK(
    "质数口袋 P5723：筛表 + 从小到大装",
    [P('例题 · 质数口袋 · <a href="https://www.luogu.com.cn/problem/P5723" target="_blank" rel="noopener">洛谷 P5723</a> <span class="badge diff">普及-</span> —— '
       '给定负荷上限 L（1 ≤ L ≤ 10<sup>5</sup>），从 2 起依次把质数装进口袋使总和 ≤ L，输出最多装的质数个数与最终总负荷。'),
     C("输入：\n100\n输出：\n9\n100", "样例")],
    [
        ("① 埃氏筛一次标出 2..L 的所有质数",
         [C(r'''fill(isp, isp + L + 1, true);        // 全局 bool 默认全 false，必须先填 true
isp[0] = isp[1] = false;             // 0 和 1 不是质数

for (int i = 2; i <= L / i; ++i) {
    if (!isp[i]) continue;
    for (int j = i * i; j <= L; j += i) isp[j] = false;
}''', "埃氏筛")],
         [P("数组开 <code>100005</code> 防止取到 <code>isp[100000]</code> 越界；全局 bool 数组默认 false，必须先 <code>fill</code> 再手动划掉 0 和 1。")]),
        ("② 从小到大贪心装入，超重立刻 break",
         [C(r'''int cnt = 0, sum = 0;
for (int i = 2; i <= L; ++i) {
    if (!isp[i]) continue;
    if (sum + i > L) break;          // 再加就超重，后面的质数只会更大
    sum += i;
    ++cnt;
}''', "贪心累加")],
         [P("条件写 <code>sum + i &gt; L</code> 而不是 <code>sum &gt;= L</code>（样例 100 正好装满 2+…+23 = 100，写 <code>&gt;=</code> 会丢掉最后一个质数）；超重直接 <code>break</code>。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;         // L ≤ 10^5，多留几个位置
bool isp[MAXN];                  // isp[i] = true 表示 i 是质数

int main() {
    int L;
    cin >> L;

    // ---------- ① 埃氏筛：标出 2..L 的所有质数 ----------
    fill(isp, isp + L + 1, true);        // 只填 0..L，别填满 MAXN
    isp[0] = isp[1] = false;             // 0 和 1 不是质数，漏了答案会多算一个

    for (int i = 2; i <= L / i; ++i) {   // 外层只到 √L：更大的 i 划不动任何新数
        if (!isp[i]) continue;           // i 自己是合数，跳过
        for (int j = i * i; j <= L; j += i) {
            isp[j] = false;              // 从 i*i 起划，2i..(i-1)i 已被更小的质数划掉
        }
    }

    // ---------- ② 从小到大装 ----------
    int cnt = 0, sum = 0;
    for (int i = 2; i <= L; ++i) {
        if (!isp[i]) continue;           // 不是质数
        if (sum + i > L) break;          // 再加就超重；后面的质数更大，一定也超
        sum += i;
        ++cnt;
    }

    cout << cnt << "\n" << sum << "\n";
    return 0;
}''', "完整代码：洛谷 P5723")],
         [P("典型的“先筛后扫”模板：O(L log log L) 筛表 + O(L) 贪心，比逐个试除 O(L√L) 快出数量级。")]),
    ],
    [P("题型特征：处理一整段 2..n 的质数（个数、和、第 k 个），n ≤ 10<sup>7</sup> 直接筛法。"),
     P("复杂度：O(L log log L) 时间、O(L) 空间。"),
     L(["忘了 <code>isp[0] = isp[1] = false</code> 会多算一个 1。",
        "全局 bool 数组忘记 <code>fill(..., true)</code> 会一个质数都筛不出来。",
        "超重用 <code>&gt;</code> 且立刻 <code>break</code>，不漏掉正好装满的情况。"])],
    cover="覆盖：洛谷 P5723 / 埃氏筛 + 贪心",
    tags=["模型：筛法 + 贪心", "O(L log log L)", "坑：1 不是质数，超重要 break"],
))

SEC.append(WALK(
    "用法 · 线性筛：每个合数只被最小质因子划一次",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3383" target="_blank" rel="noopener">洛谷 P3383 线性筛素数</a> <span class="badge diff">普及/提高-</span> —— '
       '给定 n ≤ 10<sup>8</sup> 和 q 次询问，每次输出第 k 小的素数（本题不需要 <code>lpf</code>，去掉可省 400 MB 内存，仅保留 <code>isp</code> 与 <code>primes</code>）。'
       '本卡演示完整版线性筛（同步求 <code>primes</code> 与 <code>lpf</code>）。'),
     C("输入：10\n输出：2 3 5 7\nlpf[2..10] = 2 3 2 5 2 7 2 3 2", "样例")],
    [
        ("① 外层跑满 n，登记质数并设 lpf[i] = i",
         [C(r'''primes.clear();
fill(isp, isp + n + 1, true);
isp[0] = isp[1] = false;
for (int i = 2; i <= n; ++i) {
    if (isp[i]) { primes.push_back(i); lpf[i] = i; }''', "外层与初始化")],
         [P("外层必须跑到 <code>n</code>，因为合数 k 是在 <code>i = k / lpf[k]</code> 时被标掉的；多测别忘 <code>primes.clear()</code>。")]),
        ("② 内层乘已知质数，遇 i % p == 0 立刻 break",
         [C(r'''    for (int p : primes) {
        if ((long long)p * i > n) break;   // 强转防 int 溢出
        isp[p * i] = false;
        lpf[p * i] = p;                    // p 必是 p*i 的最小质因子
        if (i % p == 0) break;             // ★ 每个合数只被最小质因子划一次
    }
}''', "内层核心")],
         [P("<code>if (i % p == 0) break;</code> 是线性复杂度的唯一支点：删掉它答案不错，但重复标记让复杂度退化回埃氏筛。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000000 + 5;
vector<int> primes;
int lpf[MAXN];
bool isp[MAXN];

void eulerSieve(int n) {
    primes.clear();
    fill(isp, isp + n + 1, true);
    isp[0] = isp[1] = false;
    for (int i = 2; i <= n; ++i) {
        if (isp[i]) { primes.push_back(i); lpf[i] = i; }
        for (int p : primes) {
            if ((long long)p * i > n) break;
            isp[p * i] = false;
            lpf[p * i] = p;
            if (i % p == 0) break;          // ★ 每个合数只被最小质因子标一次
        }
    }
}

int main() {
    int n;
    cin >> n;
    eulerSieve(n);
    for (int p : primes) cout << p << " ";                // 2 3 5 7
    cout << "\n";
    for (int k = 2; k <= n; ++k) cout << lpf[k] << " ";   // 2 3 2 5 2 7 2 3 2
    cout << "\n";
    return 0;
}''', "完整代码：线性筛")],
         [P("严格 O(n) 时间与空间；n = 10<sup>7</sup> 时三张表合计约 50 MB，需要快速分解或积性函数时选它。")]),
    ],
    [P("题型特征：严格 O(n) 筛素数（n = 10<sup>8</sup>）、需要最小质因子表 <code>lpf</code> 或同步求欧拉函数/约数个数。"),
     P("复杂度：O(n) 时间、O(n) 空间。"),
     P("常见坑：外层错写到 √n；漏 <code>if (i % p == 0) break</code>；<code>p * i</code> 不转 long long 溢出。")],
    cover="覆盖：洛谷 P3383 / 线性筛 / lpf",
    tags=["模型：线性筛", "O(n)", "坑：break 那一句不能漏"],
))

# ================================================================ 主题三：区间筛
SEC.append(INTRO(
    "区间筛：R ≤ 10¹² 但 R−L ≤ 10⁶ 时的下标平移",
    what=[
        P("当右端点 R 达到 10<sup>12</sup>、无法开长度为 R 的筛表，但区间长度 <code>R - L ≤ 10^6</code> 很小时："
          "先筛出 <code>√R ≤ 10^6</code> 以内的小质数，再把 <code>[L, R]</code> 平移到长度 <code>R - L + 1</code> 的数组 <code>seg</code>（<code>seg[k]</code> 对应数字 <code>L + k</code>）上划掉倍数。"),
    ],
    can=[
        L([
            "仅用 O(√R + (R−L)) 内存（两个 1 MB 的 <code>char</code> 数组）统计超大区间的全部质数；",
            "时间复杂度 O(√R + (R−L)·log log R)，两段均为 10<sup>6</sup> 量级。",
        ]),
    ],
    frame=[
        DIAG("array", cap="区间筛把 [10, 20] 整体搬到 seg[0..10]：下标 k 装的是真实数字 10 + k",
             cells=["10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20"], idx=True,
             hl=[1, 3, 7, 9], marks={0: "seg[0]=10", 10: "seg[10]=20"},
             note="p=2 从 max(4, 10) = 10 起划；p=3 从 max(9, 12) = 12 起划；p=5 起点 25 已越过 20 不划。剩下的 11 13 17 19 即区间质数。"),
        C(r'''long long start = max(p * p, (L + p - 1) / p * p);  // 既防划掉 p 自己，又不小于 L
for (long long j = start; j <= R; j += p) seg[j - L] = 0;''', "区间划倍数核心"),
    ],
    cover="覆盖：区间筛 / 下标平移 / 起点公式 max(p², ⌈L/p⌉p)",
    think=[
        ('区间筛的时间花在两段：筛 √R 内的质数、划 [L, R] 的倍数。R = 10<sup>12</sup>、R−L = 10<sup>6</sup> 时哪段更贵？如果改成 R−L = 10<sup>2</sup> 呢？', 'R = 10<sup>12</sup>、R−L = 10<sup>6</sup> 时两段同量级：筛 √R 内的质数约 2.2×10<sup>6</sup> 次标记，划区间是 Σ<sub>p ≤ 10<sup>6</sup></sub> ((R−L)/p + 1) ≈ 10<sup>6</sup>×2.9 + 78498 ≈ 3×10<sup>6</sup>，第二段略贵。改成 R−L = 10<sup>2</sup> 后，第二段只剩约 7.9×10<sup>4</sup> 次（主要是在 78498 个质数上各查一次），第一段仍是 2.2×10<sup>6</sup>——这时候贵的是筛 √R，不如直接对这一个小区间里的每个数试除或做 Miller-Rabin。常见错路：以为区间越小就一定越快，忘了“筛 √R”这一步与区间长度无关，是固定成本。'),
    ],
))

SEC.append(WALK(
    "用法 · 区间筛：R 到 10¹²，只筛 [L, R] 这一小段",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1865" target="_blank" rel="noopener">洛谷 P1865 A % B Problem</a> <span class="badge diff">普及/提高-</span> —— '
       '询问区间 [l, r] 内质数个数（m ≤ 10<sup>6</sup> 时可一次筛完接前缀和 O(m+n)；当 R 到 10<sup>12</sup> 而 R−L ≤ 10<sup>6</sup> 时须用本卡区间筛）。'),
     C("输入：10 20\n输出：4（11、13、17、19）", "样例")],
    [
        ("① 筛出 √R 内小质数，并初始化平移数组 seg",
         [C(r'''int lim = (int)sqrt((long double)R) + 1;        // +1 防浮点精度误差
vector<char> small(lim + 1, 1);
small[0] = small[1] = 0;
for (int i = 2; i <= lim / i; ++i)
    if (small[i])
        for (int j = i * i; j <= lim; j += i) small[j] = 0;

vector<char> seg(R - L + 1, 1);                 // seg[k] 对应真实数字 L + k
if (L == 1) seg[0] = 0;                         // 左端可能是 1，须特判''', "小质数表与平移")],
         [P("<code>sqrt</code> 强转加 1 确保不漏边界质数；<code>L == 1</code> 时 1 不是质数，单独把 <code>seg[0]</code> 置 0。")]),
        ("② 从 max(p², ⌈L/p⌉·p) 起划掉区间合数",
         [C(r'''for (int i = 2; i <= lim; ++i) {
    if (!small[i]) continue;
    long long p = i;
    long long start = max(p * p, (L + p - 1) / p * p);
    for (long long j = start; j <= R; j += p) seg[j - L] = 0;
}''', "划区间倍数")],
         [P("<code>max(p * p, ...)</code> 缺一不可：若 L ≤ p，仅写向上取整会得到 <code>p</code> 自己，把区间里的质数 p 错划成合数；<code>j</code> 必须用 <code>long long</code>。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

// 统计 [L, R] 内的质数个数，要求 L ≥ 1，R ≤ 10^12，R - L ≤ 10^6
long long countPrimes(long long L, long long R) {
    int lim = (int)sqrt((long double)R) + 1;
    vector<char> small(lim + 1, 1);
    small[0] = small[1] = 0;
    for (int i = 2; i <= lim / i; ++i)
        if (small[i])
            for (int j = i * i; j <= lim; j += i) small[j] = 0;

    vector<char> seg(R - L + 1, 1);
    if (L == 1) seg[0] = 0;

    for (int i = 2; i <= lim; ++i) {
        if (!small[i]) continue;
        long long p = i;
        long long start = max(p * p, (L + p - 1) / p * p);
        for (long long j = start; j <= R; j += p) seg[j - L] = 0;
    }

    long long cnt = 0;
    for (long long k = L; k <= R; ++k) cnt += seg[k - L];
    return cnt;
}

int main() {
    long long L, R;
    cin >> L >> R;
    cout << countPrimes(L, R) << "\n";
    return 0;
}''', "完整代码：区间筛")],
         [P("两数组各约 1 MB，时间 O(√R + (R−L)log log R)；同样骨架也可做区间欧拉函数或区间最大质因子。")]),
    ],
    [P("题型特征：R 达 10<sup>12</sup> 但区间长度 R−L ≤ 10<sup>6</sup>，问区间内质数个数或相关性质。"),
     P("复杂度：O(√R + (R−L)·log log R)。"),
     P("常见坑：漏 <code>max(p * p, ...)</code> 把质数自身划掉；漏特判 <code>L == 1</code>；<code>j</code> 用 int 溢出。")],
    cover="覆盖：洛谷 P1865 / 区间筛 / 下标平移",
    tags=["模型：区间筛", "O(√R + (R−L)log log R)", "坑：max(p*p, …) 不能省"],
))

SEC.append(WARN("这一节的 7 种典型错法（含症状）", [
    "<b>WA，答案多 1</b>。—— 筛完忘了 <code>isp[1] = false</code>。1 被当成质数先装进去，白占 1 点负荷，"
    "后面的数整体错位（L = 100 时第二行变成 78，而不是 100）。",
    "<b>TLE，卡在 n 接近 2<sup>31</sup> 的数据点上</b>。—— 循环写成 <code>i * i &lt;= n</code> 且 i 是 int。"
    "i 到 46341 时 i·i = 2147488281 &gt; INT_MAX，溢出成负数，条件永远成立，循环停不下来。改用 <code>i &lt;= n / i</code>。",
    "<b>WA，表里全是 true、cnt 大得离谱</b>。—— 把 <code>bool isp[]</code> 换成 <code>int isp[]</code> 后"
    "还用 <code>memset(isp, 1, sizeof(isp))</code>。逐字节填 1 得到 16843009，不是 1（第 24 节的坑在这里复发）。",
    "<b>RE，越界写</b>。—— 数组开 <code>MAXN = 1000000</code> 却让 n = 10<sup>6</sup>，"
    "<code>isp[1000000]</code> 已经越界一格，读到数组外的内存，症状是随机 WA 或 RE。开 1000005。",
    "<b>WA，代码看着全对但答案是错的</b>。—— 分解质因数里把 <code>while (n % p == 0)</code> 写成 if，"
    "同一个质因子只除一次，n 没除透：360 会拆成 2^1 * 3^1 * 4^1 * 15^1，合数被当成了质因子。",
    "<b>TLE，n 是大质数时跑不出来</b>。—— 分解循环写成 <code>p &lt; n</code>，对 n = 999999937 要试 10<sup>9</sup> 次。"
    "必须是 <code>p &lt;= n / p</code>。",
    "<b>WA，区间筛少算质数</b>。—— 起手写成 <code>start = (L + p - 1) / p * p</code>，漏了 <code>max(p * p, ...)</code>，"
    "于是区间内的质数 p 自己被自己划掉。症状是答案比正确值少一点，且 L 越小区越多。",
]))

SEC.append(REPRO("关掉页面，从空文件把 P5723 敲一遍并提交到洛谷。",
                 "改一改 ①：把外层换成 <code>for (int i = 2; i &lt;= L; ++i)</code>，输入 100000，"
                 "用 <code>time ./a.out</code> 计时，和原版比一下——两行代码差多少倍？",
                 "改一改 ②：把内层的 <code>j = i * i</code> 改成 <code>j = 2 * i</code>，重跑样例与 100000。"
                 "答案变了吗？为什么变不了（想清楚“多做的功”和“错的功”的区别）？",
                 "改一改 ③：把 <code>bool isp[MAXN]</code> 改成 <code>int isp[MAXN]</code>，"
                 "把 <code>fill(...)</code> 换成 <code>memset(isp, 1, sizeof(isp))</code>，打印 isp[4] 的值。"
                 "看清楚它是不是 1，再解释为什么筛完表里还有合数被当成质数。",
                 "改一改 ④：写一份分解质因数的程序，输入 999999937（10<sup>9</sup> 以内最大的质数），"
                 "先把循环写成 <code>p &lt; n</code> 计时，再改成 <code>p &lt;= n / p</code> 计时。"))

M = MATH("为什么筛法比试除快：调和级数与素数计数", [
    P("判 n 以内每个数是不是质数，逐个试除是 O(n√n)：n = 10<sup>6</sup> 时 √n = 10<sup>3</sup>，总工作量 10<sup>9</sup>，必然超时。"
      "筛法把这件事压到 O(n log log n)，差在哪？"),
    P("<b>筛法的工作量</b>：质数 p 会划掉 n/p 个倍数，总工作量 = Σ<sub>p ≤ n</sub> n/p = n · Σ<sub>p ≤ n</sub> 1/p。"
      "而质数倒数和满足 Σ<sub>p ≤ n</sub> 1/p ≈ ln ln n + 0.2615（梅滕斯定理）。"),
    T(["n", "ln ln n", "n log log n 的常数因子"], [
        ["10^5", "2.44", "2.4"],
        ["10^7", "2.78", "2.8"],
        ["10^9", "3.03", "3.0"],
        ["10^12", "3.32", "3.3"],
    ]),
    P("这张表的意思是：n 从 10<sup>5</sup> 涨到 10<sup>12</sup>（一千万倍），常数因子只从 2.4 涨到 3.3。"
      "所以埃氏筛几乎就是线性的，重活全在 n 那个乘法里。"),
    P("<b>素数的个数</b>：π(n) ≈ n / ln n，实际值比估计略大。"),
    T(["n", "π(n) 实际值", "n / ln n"], [
        ["10^5", "9592", "8686"],
        ["10^6", "78498", "72382"],
        ["10^7", "664579", "620421"],
        ["10^8", "5761455", "5428681"],
    ]),
    P("用途很直接：<b>开数组估大小</b>。n = 10<sup>8</sup> 时质数只有 5.76×10<sup>6</sup> 个，"
      "primes 数组开 6×10<sup>6</sup> 就够（int 约 23 MB），不用开 10<sup>8</sup>。按 n/ln n 再乘 1.1 估，永远够用。"),
    P("<b>唯一分解定理的推论</b>：若 n = p<sub>1</sub><sup>e<sub>1</sub></sup>p<sub>2</sub><sup>e<sub>2</sub></sup>…p<sub>k</sub><sup>e<sub>k</sub></sup>，则"),
    L(["约数个数 d(n) = (e<sub>1</sub>+1)(e<sub>2</sub>+1)…(e<sub>k</sub>+1)；",
       "约数之和 σ(n) = Π (p<sub>i</sub><sup>e<sub>i</sub>+1</sup> − 1) / (p<sub>i</sub> − 1)；",
       "欧拉函数 φ(n) = n · Π (1 − 1/p<sub>i</sub>)。"]),
    P("这说明分解质因数不是一道孤立的题，而是数论题的通用预处理。"
      "后面凡是题目里出现“约数”“真因子”“能整除的数有几个”，想到的第一步都该是这个循环。"),
])

CHECK = [
    "能不看资料写出 <code>i &lt;= n / i</code> 版本的试除法判素，并说清为什么不能用 <code>i * i &lt;= n</code> 配 int。",
    "能默写埃氏筛，并分别说出两个优化各自省了什么，以及删掉其中一个会发生什么。",
    "能解释线性筛里 <code>if (i % p == 0) break;</code> 的作用，说清删掉它之后哪个结果会错。",
    "能写出分解质因数的循环，并说明 <code>if (n &gt; 1)</code> 那一句为什么必要。",
    "知道 10<sup>7</sup>、10<sup>8</sup> 以内各有多少个质数，能据此估算 primes 数组该开多大。",
    "拿到一道题，能根据 n 的范围在 10 秒内选对：试除、埃氏筛、线性筛还是区间筛。",
]

CH2 = CH(
    "细胞分裂", "P1069", "普及+/提高", "https://www.luogu.com.cn/problem/P1069",
    [
        P("有 N 种细胞，第 i 种细胞每过 1 秒就分裂成 Sᵢ 个同种细胞。培养皿里最初放 1 个选定的细胞，让它自由分裂。"),
        P("一段时间后要把培养皿里的所有细胞平均分进 M 个试管，其中 M = m₁^{m₂}。不能分割单个细胞，所以细胞总数必须能被 M 整除，实验才能开始。"),
        P("求最少经过多少秒可以让实验开始（可以任选一种细胞培养）；若任何一种细胞都做不到，输出 −1。"),
        P("输入格式：第一行 N（1 ≤ N ≤ 10000）。第二行两个正整数 m₁、m₂（1 ≤ m₁ ≤ 30000，1 ≤ m₂ ≤ 10000）。第三行 N 个正整数 S₁…S_N（1 ≤ Sᵢ ≤ 2×10⁹）。"),
        P("输出格式：一行一个整数，最少秒数；无解输出 −1。"),
    ],
    hint=[
        "t 秒后细胞数是 Sᵗ，要求 m₁^{m₂} 整除 Sᵗ。别真的去算 Sᵗ——2×10⁹ 的 10⁴ 次方，什么类型都装不下。",
        "把 m₁ 分解质因数：m₁ = Π qⱼ^{eⱼ}，那么 m₁^{m₂} = Π qⱼ^{eⱼ·m₂}。整除这件事只和这些指数有关。",
        "Sᵗ 里 qⱼ 的指数是 t·vⱼ（vⱼ 是 S 里 qⱼ 的指数），所以每个质因子都要求 t·vⱼ ≥ eⱼ·m₂，取其中最紧的那个下界。",
    ],
    idea=[
        "分解 m₁ = q₁^{e₁}·q₂^{e₂}…q_k^{e_k}，则 M = m₁^{m₂} 的分解是指数各乘 m₂。m₁ 以外的质因子与判断无关。",
        "整除的质因数判据：M | Sᵗ ⟺ 对每个 qⱼ，Sᵗ 里 qⱼ 的指数 ≥ M 里 qⱼ 的指数。",
        "Sᵗ 里 qⱼ 的指数正好是 t·vⱼ(S)，所以条件变成 t·vⱼ(S) ≥ eⱼ·m₂。",
        "若某个 qⱼ 不整除 S（vⱼ = 0），这株细胞永远凑不够这个质因子，直接淘汰。",
        "否则这一株所需的时间是 max_j ⌈eⱼ·m₂ / vⱼ(S)⌉（向上取整写成 (a + b − 1) / b）。最后在所有可用的细胞里取最小值。",
        "边界：m₁ = 1 时 M = 1，任何细胞数都能整除，答案是 0；所有细胞都不可用时输出 −1。",
        "复杂度：分解 m₁ 是 O(√m₁) ≈ 173 次；每个数对每个质因子算一次 vⱼ，质因子个数 ≤ 6（2·3·5·7·11·13 = 30030 > 30000），总运算量约 N×6×6 ≈ 4×10⁵。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int q[20], e[20], k = 0;    // q[j]^e[j] 是 m1 的质因数分解；M = m1^m2 里指数还要再乘 m2

int main() {
    int N, m1, m2;
    scanf("%d %d %d", &N, &m1, &m2);

    // 只要 m1 的质因数就够：Sᵗ 能被 m1^m2 整除，与 m1 之外的因子无关
    for (int p = 2; p * p <= m1; ++p)
        if (m1 % p == 0) {
            q[k] = p; e[k] = 0;
            while (m1 % p == 0) { m1 /= p; ++e[k]; }
            ++k;
        }
    if (m1 > 1) { q[k] = m1; e[k] = 1; ++k; }

    int best = INT_MAX;
    for (int i = 0; i < N; ++i) {
        int s;
        scanf("%d", &s);
        int need = 0;                    // 这一种细胞需要的秒数
        bool ok = true;
        for (int j = 0; j < k; ++j) {    // 逐质因子算：每个都要“凑够”，取最大
            if (s % q[j]) { ok = false; break; }     // s 里没有这个质因子，永远凑不够
            int cnt = 0, tmp = s;
            while (tmp % q[j] == 0) { tmp /= q[j]; ++cnt; }   // v_{q[j]}(s)
            long long req = 1LL * e[j] * m2;
            need = max(need, (int)((req + cnt - 1) / cnt));   // 向上取整：cnt 个/秒，至少要 req 个
        }
        if (ok) best = min(best, need);
    }
    printf("%d\n", best == INT_MAX ? -1 : best);
    return 0;
}
''',
    explain=[
        ("for (int p = 2; p * p <= m1; ++p)", "试除法分解。循环里的 m1 会被除小，所以循环会提前结束——剩下的部分单独处理。"),
        ("while (m1 % p == 0) { m1 /= p; ++e[k]; }", "把 p 除干净，同时数出指数 e。除完的 m1 不再含 p。"),
        ("if (m1 > 1) { q[k] = m1; e[k] = 1; ++k; }", "试除结束后剩的 m1 一定是素数，指数为 1。漏了它就少一个质因子。"),
        ("if (s % q[j]) { ok = false; break; }", "S 里没有这个质因子，Sᵗ 里也永远不会有，这株细胞直接淘汰。"),
        ("while (tmp % q[j] == 0) { tmp /= q[j]; ++cnt; }", "算出 vⱼ(S)，即 S 里 qⱼ 的指数。"),
        ("long long req = 1LL * e[j] * m2;", "要求的指数 eⱼ·m₂。用 long long 免去估上界。"),
        ("need = max(need, (int)((req + cnt - 1) / cnt));", "t·cnt ≥ req 的最小 t 是 ⌈req/cnt⌉，必须向上取整。"),
        ("printf(\"%d\\n\", best == INT_MAX ? -1 : best);", "一株都不行时 best 没被更新，输出 −1。"),
    ],
    pitfalls=[
        "真的去算 Sᵗ 再取模：数值早就溢出，必须用质因数的指数判断。",
        "向上取整写成 req / cnt：req = 3、cnt = 2 时正确答案 2 秒，整除会得 1 秒。",
        "试除后剩下的 m1 &gt; 1 忘了登记：它是最后一个素因子，漏掉就少一个约束，答案偏小。",
        "m₁ = 1 时判成无解：M = 1，0 秒即可，答案应为 0。",
    ],
    sample="输入：\n2\n24 1\n30 12\n输出：\n2",
)

CH = CH(
    "质因数分解", "P1075", "普及-", "https://www.luogu.com.cn/problem/P1075",
    [P("已知正整数 n 恰好是两个<b>不同</b>质数的乘积，求这两个质数中较大的那个。"),
     P("输入：一行一个正整数 n（6 ≤ n ≤ 2×10<sup>9</sup>），保证 n 是两个不同质数之积。"),
     P("输出：一行一个正整数，即较大的那个质数。")],
    hint=["两个质数 p &lt; q 满足 p·q = n，那么 p 一定不超过 √n。所以从 2 往上试，第一个能整除 n 的数就是 p。",
          "试到什么时候停？想清楚 p 和 √n 的大小关系，循环的上界就出来了。",
          "找到 p 之后不用再找了——q 就是 n/p，它一定是质数，因为 n 只有这两个质因子。"],
    idea=["设 n = p·q，p &lt; q 都是质数。由 p &lt; q 得 p·p &lt; p·q = n，所以 p &lt; √n。",
          "从 i = 2 开始往上试，第一个满足 n % i == 0 的 i 就是 p：比 p 小的数都不整除 n（n 只有 p、q 两个质因子）；"
          "而 p 本身是质数，不会漏。",
          "答案 = n / p。因为 q = n/p，且 q &gt; p。",
          "循环上界用 i &lt;= n / i（等价 i·i ≤ n）。写成 i·i &lt;= n 而 i 是 int 时，n 接近 2<sup>31</sup> 会溢出；"
          "写成 i &lt; n 则会 TLE。",
          "复杂度：最坏情况 p 接近 √n ≈ 44721，循环 4 万多轮，远小于 1 秒。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n;
    cin >> n;

    // n = p * q 且 p < q 都为质数，则 p < √n，从 2 往上找第一个因子即是 p
    for (long long i = 2; i <= n / i; ++i) {
        if (n % i == 0) {              // 第一个因子就是较小的质数 p
            cout << n / i << "\n";     // 较大的是 q = n / p
            return 0;                  // 找到即结束，不必再试
        }
    }
    return 0;
}''',
    explain=[
        ("long long n;", "n ≤ 2×10<sup>9</sup>，int 装得下，但乘法和上界比较容易出事，统一用 long long 更稳。"),
        ("for (long long i = 2; i &lt;= n / i; ++i)",
         "上界是 √n。因为 p &lt; q 推出 p &lt; √n，p 一定落在这个范围内；写成 n/i 而不是 i*i，永远不会溢出。"),
        ("if (n % i == 0)", "找到因子。第一个找到的 i 必然是最小的质因子 p——比它小的数都不能整除 n。"),
        ("cout << n / i &lt;&lt; \"\\n\";", "输出较大的那个。注意不是输出 i：题目要的是大的。"),
        ("return 0;", "写完答案立刻退出，避免继续循环。"),
    ],
    pitfalls=["把 <code>n / i</code> 写成 <code>i</code>：输出的是较小的质数，样例 21 会输出 3 而不是 7。",
              "循环里改动了 n（比如 <code>n /= i</code>）：后面就要用原来的 n 算 n/i，改了就错。",
              "i 用 int 且条件写 <code>i * i &lt;= n</code>：n 取 2<sup>31</sup>−1 时 i·i 溢出成负数，循环停不下来。",
              "把上界写成 <code>i &lt; n</code>：本题因为找到 p 就 return，还能侥幸过关；"
              "但换成“判断 n 是否质数”，循环就是 2×10<sup>9</sup> 次，TLE。上界必须写 √n。",
              "忘了 return：虽然本题能找到因子，但换成“n 本身是质数”的版本就没有输出，养成循环兜底的习惯。"],
    sample="输入：\n21\n输出：\n7",
)

PORTAL = {
    "course": "数论入门",
    "mark": "\u2124",
    "home": "../../\u6570\u5b66\u5206\u533a/\u6570\u8bba/index.html",
    "intro": "本节用的「唯一分解、埃氏筛 / 线性筛、试除」在《数论入门》里有完整的证明、配图与复杂度推导。"
             "想真正弄懂为什么线性筛是 O(n)，去那里看两页，比在这里背结论有用。",
    "links": [
        ("1.3", "素数与算术基本定理",
         "../../\u6570\u5b66\u5206\u533a/\u6570\u8bba/sections/1-3.html",
         "素数无穷多的证明、算术基本定理、Euclid 引理"),
        ("1.4", "筛法、素性判定与分解",
         "../../\u6570\u5b66\u5206\u533a/\u6570\u8bba/sections/1-4.html",
         "从埃氏筛到线性筛、Miller\u2013Rabin 与 Pollard\u2013Rho"),
    ],
}

LESSONS = [LESSON(
    39, "质数与整除：筛法与分解",
    "把整除问题拆成三个动作：判一个数是否质数、一次筛出一整段的质数、把一个数拆成质因数之积。"
    "掌握埃氏筛的两个优化、线性筛的最小质因子、分解循环的 √n 上界，以及 R 很大而区间很小时的区间筛。",
    60, ["埃氏筛", "线性筛", "质因数分解"], "普及-",
    SEC, math=M, portal=PORTAL, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛入门笔记》数论章节：质数判定与筛法",
          "《算法竞赛进阶指南》0x30 数学知识：质数与约数",
          "《算法竞赛试炼场：洛谷300题精析》P5723、P1075 两题的精析",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》第 22 条：先估规模再选算法"],
)]
