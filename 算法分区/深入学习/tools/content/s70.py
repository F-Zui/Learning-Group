# -*- coding: utf-8 -*-
"""第 5 节 · 数论与计数：约数、同余、排列组合"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SECTION = LESSON(
    id=70,
    title="数论与计数：约数、同余、排列组合",
    level="CF1500–1700",
    summary=("数论题的第一反应不该是 exgcd，而是「这个整除/同余条件，能翻译成数什么」。"
             "这一节用四道 1600–1700 的真题，把 lcm 分段计数、阶乘进位、排列前缀、余数分类练成条件反射。"),
    minutes=150,
    tags=["数论", "计数", "lcm", "同余", "Trie"],

    intro=[
        P("这一节不教你写 exgcd、CRT、Miller–Rabin。那些模板你多半背过，可这一节的四道题"
          "一个都用不上。它们要的是另一件事：<b>把题面里的「整除」「同余」翻译成「数什么」</b>。"
          "翻译对了，代码常常只有二十行；翻译不出来，就会在「枚举 i 到 10¹⁶」这种死路上"
          "耗掉一整场。"),
        L([
            "<b>信号 1</b>：要求「最小的不满足某个整除性质的数」，或者「所有 i 的某个函数值之和」，"
            "而 i 的范围大到 10¹⁶。→ 别逐个求值，<b>按答案分类去数</b>。",
            "<b>信号 2</b>：出现 <code>a_i!</code> 的和、问能不能被 <code>x!</code> 整除。"
            "→ 阶乘之间有进位关系：<code>(v+1)·v! = (v+1)!</code>，低位攒够了就往高位搬。",
            "<b>信号 3</b>：排列的乘积、前缀是否等于 <code>1..k</code>。"
            "→ 把「乘积的前缀」翻译成「<b>逆排列</b>的前缀」，比较就从乘法变成查表。",
            "<b>信号 4</b>：<code>gcd(a_i+x, a_j+x)=1</code> 要对所有对成立，而 x 可以自己挑。"
            "→ 按素数分类，数每个余数类里有几个人。",
        ]),
        P("四道题从「按 lcm 分段」到「按余数分类」，中间夹着一个阶乘进位和一个排列前缀。"
          "它们的共同套路是同一句话：<b>先把「对每个元素成立的条件」变成「对某一类元素成立的条件」，"
          "再去数这一类有多大</b>。数论计数题真正通用的部分就这一句，剩下都是细节。"),
        P("做题节奏建议：1542C 用来建立「分类计数」的手感（20 分钟）；1753B 学「进位合并」"
          "（20 分钟）；1792D 换个语言——排列（30 分钟）；1770C 把余数分类用出来（30 分钟）。"
          "四题都先自己写，卡够 20 分钟再看提示。"),
        Q("一句话记住这一节：<b>数论题的难点不在「会不会 exgcd」，而在「这个条件能翻译成数什么」。</b>"
          "翻译对了，剩下的都是二十行代码。"),
    ],

    derives=[
        DERIVE(
            "整除 → 按 lcm 分段计数",
            [P("1542C 要算 <code>Σ f(i)</code>，其中 <code>f(i)</code> 是「最小的不整除 <code>i</code> 的正整数」，"
               "<code>n</code> 最大 <code>10¹⁶</code>。按定义硬来：对每个 <code>i</code> 从 1 开始试，"
               "看谁第一个不整除。一个 <code>i</code> 的代价是 <code>O(f(i))</code>，"
               "总数是 <code>10¹⁶</code> 个 <code>i</code>——这个方向没有任何优化余地，直接死。"),
             P("所以得换个问法：不去求「每个 <code>i</code> 的 <code>f</code>」，而问"
               "「<b>哪些 <code>i</code> 的 <code>f</code> 等于同一个 <code>k</code></b>」。"
               "可这个「哪些」又该怎么数？这就是本节第一个要练的动作。")],
            [
                ("把「求值」换成「分类」",
                 [P("先手算几个值找感觉：<code>f(1)=2</code>（1 只能被 1 整除）、<code>f(2)=3</code>、"
                    "<code>f(3)=2</code>、<code>f(4)=3</code>、<code>f(5)=2</code>、"
                    "<code>f(6)=4</code>（6 能被 1、2、3 整除，不能被 4 整除）。"),
                  P("按 <code>f</code> 的值分组：<code>f=2</code> 的是 1、3、5——全是奇数；"
                    "<code>f=3</code> 的是 2、4、8、10——都是偶数但不是 3 的倍数。"
                    "这时应该有一个猜想冒出来：<b><code>f(i)</code> 只取决于 <code>i</code> 被若干个小整数整除的情况</b>。")],
                 [P("「只取决于整除情况」等价于说它是<b>周期性的</b>：存在一个周期 <code>L</code>，"
                    "<code>f(i)</code> 只跟 <code>i mod L</code> 有关。周期一出现，就能一段一段地数，"
                    "而不是一个一个地算。")]),
                ("把「一堆数都整除 i」压成一个 lcm",
                 [P("按定义，<code>f(i)=k</code> 就是两件事：<code>1,2,...,k−1</code> 都整除 <code>i</code>，"
                    "而 <code>k</code> 不整除 <code>i</code>。"),
                  P("前半句「一堆数都整除 <code>i</code>」不方便直接用。但有个基本事实："
                    "<b>若 <code>d₁,d₂</code> 都整除 <code>i</code>，则 <code>lcm(d₁,d₂)</code> 也整除 <code>i</code></b>；"
                    "反过来 <code>lcm</code> 整除 <code>i</code> 当然推出每个 <code>d</code> 整除 <code>i</code>。"
                    "所以「<code>1..k−1</code> 都整除 <code>i</code>」⇔「<code>lcm(1,...,k−1)</code> 整除 <code>i</code>」。"),
                  C(r'''long long L[50];          // L[k] = lcm(1, 2, ..., k)
L[1] = 1;
for (int k = 2; k < 50 && L[k-1] <= (long long)1e16; ++k)
    L[k] = L[k-1] / __gcd(L[k-1], (long long)k) * k;
// f(i) = k  ⇔  L[k-1] | i  且  L[k] ∤ i''')],
                 [P("用 <code>k=4</code> 验一遍：<code>L[3]=6</code>、<code>L[4]=12</code>，"
                    "所以 <code>f(i)=4</code> ⇔ 6 整除 <code>i</code> 但 12 不整除 <code>i</code> ⇔ "
                    "<code>i ≡ 6 (mod 12)</code>。拿 <code>i=18</code> 检查：18 能被 1、2、3 整除，"
                    "不能被 4 整除，<code>f(18)=4</code> ✓，而 <code>18 ≡ 6 (mod 12)</code> ✓。")]),
                ("倍数个数就是一次除法",
                 [P("在 <code>[1,n]</code> 里，是 <code>L</code> 的倍数的数有几个？<code>⌊n/L⌋</code> 个。"
                    "这就是全部信息，一个循环都不需要。"),
                  P("于是 <code>f(i)=k</code> 的 <code>i</code> 有多少个？"
                    "「<code>L[k−1]</code> 的倍数」减去「<code>L[k]</code> 的倍数」——后者是前者的子集，"
                    "因为 <code>L[k−1] | L[k]</code>。两个商一减就是答案："),
                  C(r'''long long cnt = n / L[k-1] - n / L[k];   // f(i)=k 的 i 的个数''')],
                 [P("拿 <code>n=4</code> 手算整条链：<code>L[1]=1, L[2]=2, L[3]=6, L[4]=12</code>。"
                    "<code>k=2</code>：<code>4/1−4/2 = 4−2 = 2</code> 个，贡献 <code>2×2=4</code>；"
                    "<code>k=3</code>：<code>4/2−4/6 = 2−0 = 2</code> 个，贡献 <code>3×2=6</code>；"
                    "<code>k=4</code>：<code>4/6−4/12 = 0</code> 个。合计 <code>10</code>，和样例对上 ✓。")]),
                ("k 能走到多大：41 就停",
                 [P("最后一个担心：<code>k</code> 会不会大到没法枚举？<code>L[k]</code> 每碰到一个「素数的最高次幂」"
                    "就乘一次，涨得非常猛：<code>L[10]=2520</code>、<code>L[20]≈2.3×10⁸</code>、"
                    "<code>L[30]≈2.3×10¹²</code>、<code>L[40]≈5.3×10¹⁵</code>、<code>L[41]≈2.2×10¹⁷</code>。"),
                  P("<code>n</code> 最多 <code>10¹⁶</code>，所以 <code>k</code> 走到 41，<code>n/L[k]</code> 就一定是 0 了，"
                    "后面每一段都是空段，贡献全是 0。整个循环最多 40 轮。"),
                  C(r'''for (long long k = 2; ; ++k) {
    long long nL = L / __gcd(L, k) * k;                 // L[k] = lcm(L[k-1], k)
    ans = (ans + k % MOD * ((n / L - n / nL) % MOD)) % MOD;
    L = nL;
    if (n / L == 0) break;                             // 后面全是空段
}''')],
                 [P("顺手把溢出也检查掉：进循环体时 <code>L ≤ n ≤ 10¹⁶</code>，<code>k ≤ 41</code>，"
                    "所以 <code>L/gcd·k ≤ 4.1×10¹⁷ &lt; 9.2×10¹⁸</code>，<code>long long</code> 完全够。"
                    "这不是运气，是「循环只有 40 轮」顺带保证的——先想清楚上界，再写循环，溢出就一并解决了。")]),
            ],
            [P("<b>「<code>f(i)=k</code>」不是要求的东西，而是分类用的标签</b>。把标签的充要条件写成 lcm 的整除，"
               "再用 <code>⌊n/L⌋</code> 数倍数，逐个 <code>i</code> 的问题就变成了几十段的求和。"),
             P("这个套路能复述成一句话：<b>当答案只有少数几种取值时，不要算每个位置的答案，"
               "而是算每种答案覆盖多少个位置</b>。本节四道题里有两道都是这句话的变体。")],
            cover="覆盖：f(i)=k ⇔ L[k−1]|i 且 L[k]∤i / ⌊n/L⌋ 数倍数 / lcm 增长上界",
            think=[
                ("为什么停在 <code>n/L == 0</code> 之后是安全的？万一后面 <code>L</code> 又变小了呢？",
                 "<b>结论</b>：安全。<code>L[k]</code> 是非降的，一旦 <code>L[k] &gt; n</code>，"
                 "对所有 <code>k' ≥ k</code> 都有 <code>n/L[k'] = 0</code>，贡献恒为 0。"
                 "<b>理由</b>：lcm 是「加入一个数之后的最小公倍数」，只可能变大或不变，不会变小。"
                 "<b>常见错路</b>：把终止条件写成 <code>L &gt; n</code> 并且在循环<b>开头</b>判，"
                 "就会漏掉「<code>L[k−1] ≤ n &lt; L[k]</code>」那一项的贡献，答案偏小。"),
                ("如果题目要求对每个 <code>k</code> 单独输出 <code>f(i)=k</code> 的个数，这个做法还成立吗？",
                 "<b>结论</b>：成立，而且更直接——<code>n/L[k−1] − n/L[k]</code> 本来就是每个 <code>k</code> 的答案。"
                 "<b>理由</b>：分段计数的本质是把「<code>i</code> 属于哪一段」判出来，每段的人数天然可读。"
                 "<b>常见错路</b>：以为必须先把 <code>f</code> 数组算出来才能分组，"
                 "于是又回到 <code>O(n)</code> 的枚举上——这正是本题要避开的循环。"),
            ]),

        DERIVE(
            "同余 → 余数分类",
            [P("1770C：给 <code>n</code> 个正整数 <code>a_i</code>，问是否存在正整数 <code>x &gt; 0</code>，"
               "使<b>所有</b> <code>i &lt; j</code> 都有 <code>gcd(a_i+x, a_j+x)=1</code>。"),
             P("<code>n ≤ 100</code>，<code>a_i ≤ 10¹⁸</code>。<code>x</code> 有无穷多个候选，逐个试不可能；"
               "而「所有对都互质」是 <code>n²/2</code> 个条件，看着像根本满足不了——"
               "可样例第一组 <code>5 7 10</code> 偏偏是 YES（取 <code>x=4</code>）。"
               "所以问题不在这两个方向，得换个语言。")],
            [
                ("gcd &gt; 1 等价于「存在一个素数同时整除」",
                 [P("两个数不互质，说明它们的 <code>gcd ≥ 2</code>，这个 gcd 有某个素因子 <code>p</code>，"
                    "<code>p</code> 同时整除这两个数。反过来，只要存在这样的 <code>p</code>，<code>gcd</code> 就 &gt; 1。"),
                  P("于是「所有对都互质」可以等价地写成：「不存在任何一对 <code>(i,j)</code> 和任何素数 <code>p</code>，"
                    "使 <code>p</code> 同时整除 <code>a_i+x</code> 和 <code>a_j+x</code>」。"),
                  C(r'''// gcd(a_i+x, a_j+x) > 1
//   ⇔  存在素数 p，使 a_i+x ≡ 0 (mod p) 且 a_j+x ≡ 0 (mod p)''')],
                 [P("这一步的价值在于：<code>gcd</code> 是个一行算不完的东西，而「素数」是离散、可枚举的。"
                    "把「判断一个 gcd」换成「枚举一个素数」，问题就从算术变成了计数。")]),
                ("两个数同时被 p 整除 ⇔ 它们同余",
                 [P("<code>a_i+x ≡ 0</code> 和 <code>a_j+x ≡ 0</code> 同时成立，等价于 "
                    "<code>a_i ≡ a_j ≡ −x (mod p)</code>。也就是说：<b>能被同一个 <code>p</code> 抓到的两个数，"
                    "恰好是「都等于 <code>−x</code> 这个余数」的两个数</b>。"),
                  P("固定一个素数 <code>p</code>，把 <code>a</code> 里的数按 <code>a_i mod p</code> 分成 <code>p</code> 类。"
                    "设 <code>r = (−x) mod p</code>，那么「<code>p</code> 抓到某一对」⇔「第 <code>r</code> 类里有 ≥2 个数」。"),
                  C(r'''// 固定 p 时，x 只剩「x mod p」这一个自由度
// 被 p 抓不到的区域只有一类：r = (-x) mod p
// 所以：min over r of cnt[r] 是否 <= 1 ？''')],
                 [P("这里最容易走偏：不是「<code>p</code> 整除所有数」，而是「两个数都 <code>≡ 0</code>」。"
                    "很多人第一反应是「把 <code>a_i+x</code> 都变成奇数」，那是把「同余 0」和「同余 1」搞混了——"
                    "同余 1 的一对数完全可能互质。")]),
                ("对每个 p，只要存在一个「人少」的类就过关",
                 [P("既然 <code>x mod p</code> 有 <code>p</code> 种选法，而危险类只有一个（<code>−x</code> 落进去的那个），"
                    "结论就很干脆："),
                  P("<b>只要存在某个余数类里只有 0 个或 1 个数，就把 <code>x mod p</code> 定成让这个类成为危险类的值"
                    "（即 <code>x ≡ −r</code>），<code>p</code> 这关就过了。</b>反过来，如果每一类都 ≥2 个数，"
                    "那么无论 <code>x mod p</code> 取什么，危险类里都至少有一对，<code>p</code> 一定抓得到 → 无解。"),
                  C(r'''for (每个素数 p <= n) {
    cnt[r] = #{ i : a_i % p == r }
    if (min(cnt) >= 2) return NO;      // 每一类都挤了 >= 2 个人
}''')],
                 [P("样例 1 的 <code>a = [5,7,10]</code>：<code>p=2</code> 时 <code>{0:1, 1:2}</code>（10 是偶数，5、7 是奇数），"
                    "有只含 1 个数的类 → 过；<code>p=3</code> 时 <code>{0:0, 1:2, 2:1}</code>（5≡2、7≡1、10≡1），"
                    "还有空类 → 过。所以答案是 YES。")]),
                ("为什么只看 p ≤ n，为什么各 p 互不干扰",
                 [P("要让 <code>p</code> 这一关失败，需要 <code>p</code> 个类每类至少 2 个数，也就是至少 <code>2p</code> 个元素。"
                    "<code>n</code> 个元素不够时自动过关，所以 <code>2p &gt; n</code> 的素数根本不用查；"
                    "写代码时干脆筛到 <code>n</code>，多查几个也无害，反正是 <code>O(π(n)·n)</code>。"),
                  P("各素数之间会不会互相拖累？我们要同时满足「<code>x ≡ −r_p (mod p)</code>」对每个 <code>p</code> 成立。"
                    "这些模两两互质（都是不同素数），中国剩余定理保证<b>一定有解</b>，而且解有无穷多个，"
                    "取一个正整数就行。所以<b>不需要构造 <code>x</code></b>，只要每个 <code>p</code> 单独可行，"
                    "整体就可行。"),
                  P("最后补一个边界：如果 <code>a_i = a_j</code>，那 <code>gcd(a_i+x, a_j+x) = a_i+x ≥ 2</code>，直接 NO。"
                    "这个情况跟素数无关，得先查。")],
                 [P("「重复直接 NO」其实不是特例，它正是 <code>p</code> 取遍所有素数时的极限："
                    "<code>a_i − a_j = 0</code> 能被任何素数整除，所以这两个数永远同余，"
                    "永远会被某个 <code>p</code> 一起抓到。")]),
            ],
            [P("<b>把 gcd 条件翻译成「对每个素数 <code>p</code>，<code>a_i mod p</code> 的分布不能每类都 ≥2」</b>。"
               "分类之后，条件变成「逐个素数独立验证」，而独立性由 CRT 兜底。"),
             P("这类题的通用动作可以串成一条链：<b>看到 <code>gcd(...)=1</code> 就想「对每个素数 p，不同时为 0」；"
               "看到「同时」就想「同余类」；看到「x 可以自己挑」就想「每个素数单独挑，最后用 CRT 拼」</b>。"
               "这条链比背模板有用得多。")],
            cover="覆盖：gcd>1 ⇔ 存在素数 / 同余类 / 每类计数 / CRT 保证独立性",
            think=[
                ("为什么不用检查合数（比如 4、6、9）？",
                 "<b>结论</b>：不用。合数能同时整除两个数，必有某个素因子也能同时整除它们。"
                 "<b>理由</b>：若 <code>d | a</code> 且 <code>d | b</code>，取 <code>p | d</code>，就有 <code>p | a</code>、<code>p | b</code>；"
                 "所以「存在合数公共因子」⇒「存在素数公共因子」，检查素数就够了。"
                 "<b>常见错路</b>：以为 <code>a_i+x ≡ a_j+x ≡ 0 (mod 4)</code> 是额外的坏情况，"
                 "其实它必然伴随「同余 0 (mod 2)」，p=2 那关已经会拦住。"),
                ("如果 <code>n</code> 很大（比如 10⁵）而 <code>a_i</code> 很小，这个判法还能用吗？",
                 "<b>结论</b>：思路能，但复杂度变成 <code>O(π(n)·n)</code>，<code>n=10⁵</code> 时约 <code>10⁷</code>，勉强能过；"
                 "再大就得换角度（比如直接算不同 <code>a_i mod p</code> 的种数是否 <code>≥2</code> 时提前退出）。"
                 "<b>理由</b>：判法本身只依赖「每个余数类的计数」，与 <code>a_i</code> 的大小无关。"
                 "<b>常见错路</b>：把 <code>cnt</code> 数组开成 <code>a_i</code> 大小，或者对每个 <code>p</code> 都开 <code>n</code> 大小的数组反复清零。"),
            ]),
    ],

    walk=WALK(
        "线性筛：一次 O(n) 拿到素数表和最小质因子",
        [P("玩具数据：<code>N = 30</code>。要两样东西：① 不超过 30 的所有素数；② <code>lcm(1..k)</code> 随 <code>k</code> 怎么变，"
           "用来确认它只在「素数幂」上跳。"),
         P("手算的预期：素数一共 10 个——2、3、5、7、11、13、17、19、23、29；<code>lcm</code> 从 1 开始，"
           "只在 <code>k = 2,3,4,5,7,8,9,11,13,16,17,19,23,25,27,29</code> 处变（这些正好是不超过 30 的素数幂）。"
           "最后 <code>lcm(1..30) = 2329089562800</code>，可以先记住这个数用来对答案。"),
         P("题单见 <a href=\"https://codeforces.com/problemset?tags=number+theory\" target=\"_blank\" "
           "rel=\"noopener\">Codeforces · number theory</a>。")],
        [
            ("先想清楚「为什么要筛」",
             [P("本节两道题都要小素数：1770C 要枚举所有 <code>p ≤ n</code> 的素数（<code>n ≤ 100</code>）；"
                "1542C 里那条 <code>lcm(1..k)</code> 链，手算时靠「只在素数幂处跳」才能估出它有几轮。"
                "两件事都离不开<b>素数表</b>和<b>每个数的最小质因子</b>。"),
              P("试除的复杂度是 <code>O(n√n)</code>，够用但浪费；线性筛 <code>O(n)</code>，"
                "顺手还给每个合数记下最小质因子 <code>lp[i]</code>。这是数论题里性价比最高的一个预处理。"),
              C(r'''vector<int> lp(N + 1, 0), primes;   // lp[i] = i 的最小质因子''')],
             [P("别小看 <code>lp</code>：有了它，判「<code>k</code> 是不是素数幂」只要反复除以 <code>lp[k]</code>，"
                "看能不能除到 1；判「<code>k</code> 有几个不同素因子」也只要沿 <code>lp</code> 跳。"
                "只存一个 <code>isPrime</code> 布尔数组是拿不到这些的。")]),
            ("线性筛的两行核心",
             [P("线性筛的想法：<b>每个合数只被它的最小质因子筛掉一次</b>。枚举 <code>i</code>，"
                "用已经筛出来的素数 <code>p</code> 去乘 <code>i</code> 得到 <code>i·p</code>，"
                "一旦 <code>p &gt; lp[i]</code> 就停——这时候 <code>lp[i·p] = p</code> 才成立。"),
              C(r'''for (int i = 2; i <= N; ++i) {
    if (lp[i] == 0) { lp[i] = i; primes.push_back(i); }     // i 自己是素数
    for (int p : primes) {
        if (p > lp[i] || (long long)i * p > N) break;
        lp[i * p] = p;                                      // p 就是 i*p 的最小质因子
    }
}''')],
             [P("为什么 <code>p &gt; lp[i]</code> 必须停？<code>i·p</code> 的最小质因子是 <code>min(lp[i], p)</code>。"
                "若 <code>p &gt; lp[i]</code>，那 <code>i·p</code> 的最小质因子其实是 <code>lp[i]</code>，"
                "它应该在「乘 <code>lp[i]</code>」的那一轮被筛掉；现在筛就是重复。停在 <code>p = lp[i]</code> 之后，"
                "每个合数恰好被筛一次，总复杂度 <code>O(n)</code>。"),
              P("另外注意 <code>i * p</code> 要转 <code>long long</code> 再比 <code>N</code>，"
                "<code>int</code> 相乘在 <code>N</code> 接近 <code>2×10⁹</code> 时会溢出成负数——"
                "虽然本节 <code>N</code> 很小，但模板要写对，将来 <code>N=10⁷</code> 才不会翻车。")]),
            ("用 lp 判素数幂，验证 lcm 只在素数幂处跳",
             [P("<code>k</code> 是素数幂 ⇔ 反复除以 <code>lp[k]</code> 能把 <code>k</code> 除成 1。"
                "判出来之后，只在素数幂上更新 <code>lcm</code>——因为 <code>k</code> 不是素数幂时，"
                "它的每个素因子的最高次幂 <code>p^a</code> 都满足 <code>p^a ≤ k/2 &lt; k</code>，"
                "早就作为 <code>1..k−1</code> 里的某一项被 <code>L</code> 收进去了，所以 <code>lcm</code> 根本不会变。"),
              C(r'''int t = k;
while (t % lp[k] == 0) t /= lp[k];
if (t == 1) L = L / __gcd(L, (long long)k) * k;    // k 是素数幂，lcm 真的会变''')],
             [P("验两个：<code>k=12</code>，<code>lp[12]=2</code>，<code>12→6→3</code>，<code>3 % 2 ≠ 0</code>，"
                "<code>t=3≠1</code>，不是素数幂，跳过——确实 <code>lcm(1..12) = lcm(1..11) = 27720</code>；"
                "<code>k=25</code>，<code>lp=5</code>，<code>25→5→1</code>，是素数幂，"
                "<code>L</code> 从 <code>5354228880</code> 变成 <code>26771144400</code> ✓。"),
              P("这条「lcm 只在素数幂处跳」是手算 <code>L[k]</code> 的捷径，也是 1542C 里判断循环轮数的依据。")]),
            ("完整程序：把筛和 lcm 链拼起来",
             [P("读入 <code>N</code>，先筛，再输出素数表，最后输出 <code>k=2..N</code> 的 <code>lcm</code> 链。"
                "用 <code>N=30</code> 跑一遍，和上面手算的预期逐行对。"),
              C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N;
    cin >> N;

    // ---- 线性筛：lp[i] = i 的最小质因子
    vector<int> lp(N + 1, 0), primes;
    for (int i = 2; i <= N; ++i) {
        if (lp[i] == 0) { lp[i] = i; primes.push_back(i); }
        for (int p : primes) {
            if (p > lp[i] || (long long)i * p > N) break;
            lp[i * p] = p;
        }
    }

    cout << "primes <= " << N << " : " << primes.size() << "\n";
    for (int p : primes) cout << p << ' ';
    cout << "\n";

    // ---- lcm(1..k) 只在 k 是素数幂时变化
    long long L = 1;
    for (int k = 2; k <= N; ++k) {
        int t = k;
        while (t % lp[k] == 0) t /= lp[k];            // 剥掉 lp[k] 的所有因子
        if (t == 1) L = L / __gcd(L, (long long)k) * k;
        cout << "k=" << k << "  lcm=" << L << "\n";
    }
    return 0;
}''')],
             [P("这份程序的两半正好对应本节的两个套路：<b>筛</b>给 1770C 提供 <code>p ≤ n</code> 的素数；"
                "<b>lcm 链</b>给 1542C 提供分段点。写不出 1542C 的时候，回来把这段 lcm 链跑一遍，"
                "看看 <code>k</code> 停在几，基本就有思路了。"),
              P("真实比赛里 <code>L</code> 一旦超过 <code>n</code> 就该停：<code>N</code> 到 <code>10⁷</code> 时 "
                "<code>lcm(1..k)</code> 会迅速超出 <code>long long</code>，所以模板里必须加一句 "
                "<code>if (L &gt; n) break;</code>。这里故意不加，是因为 <code>N=30</code> 时最大才 "
                "<code>2.3×10¹²</code>，加了反而看不出链的走势。")]),
        ],
        [P("<b>识别信号</b>：题面出现「素因子」「<code>p ≤ n</code>」「最小质因子」「<code>lcm</code>」「幂次」时，"
           "先把筛子搭好，再谈别的。"),
         P("<b>复杂度</b>：筛 <code>O(N)</code>、空间 <code>O(N)</code>；之后判素数幂是 <code>O(log N)</code>，"
           "枚举素数 <code>O(π(n))</code>。整节四题里没有一道需要 <code>O(n²)</code> 以上的数论预处理。"),
         L(["<code>lp[i]</code> 顺手把「判素数幂」「求不同素因子」都解决了，比布尔筛多花不了几行。",
            "<code>i * p</code> 先转 <code>long long</code> 再比上界。",
            "多组数据时筛子别每次重开：<code>N</code> 取所有查询的最大值，筛一次就够。",
            "lcm 一定要写 <code>L / __gcd(L,k) * k</code>，先乘后除在 <code>L</code> 大时会溢出。"])],
        cover="覆盖：线性筛 / 最小质因子 / 判素数幂 / lcm 链",
        tags=["模型：线性筛", "O(n) 预处理", "坑：lcm 溢出与 i*p 越界"],
        think=[
            ("为什么用「每个合数只被最小质因子筛一次」就能保证 O(n)？",
             "<b>结论</b>：因为每个合数 <code>x</code> 只有一条「产生路径」——<code>x = lp[x] · (x/lp[x])</code>，"
             "而且当 <code>i = x/lp[x]</code>、<code>p = lp[x]</code> 时必有 <code>p ≤ lp[i]</code>，不会被 <code>break</code> 掉。"
             "<b>理由</b>：<code>lp[x] ≤ lp[x/lp[x]]</code> 恒成立（最小质因子最小的那个因子一定会留下），"
             "所以那一轮一定会执行到，且只有那一轮会执行。"
             "<b>常见错路</b>：把判断写成 <code>p &gt;= lp[i]</code> 才 break，"
             "会让 <code>p = lp[i]</code> 被跳过，<code>lp</code> 数组出现 0，后面 <code>t % lp[k]</code> 直接除零。"),
        ]),

    problems=[
        PROB(
            name="Strange Function",
            pid="1542C",
            rating=1600,
            link="https://codeforces.com/problemset/problem/1542/C",
            statement=[
                P("定义 <code>f(i)</code> 为<b>最小的、不整除 <code>i</code> 的正整数</b>。"
                  "例如 <code>f(1)=2</code>（1 只能被 1 整除，2 不整除 1）、<code>f(2)=3</code>、"
                  "<code>f(4)=3</code>（4 能被 1、2 整除，不能被 3 整除）。"
                  "给定 <code>n</code>，求 <code>f(1)+f(2)+...+f(n)</code> 对 <code>10⁹+7</code> 取模的结果。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）组数据。每组一行一个整数 "
                  "<code>n</code>（<code>1≤n≤10¹⁶</code>）。"),
                P("<b>输出</b>：每组一行，<code>Σ_{i=1..n} f(i) mod (10⁹+7)</code>。"),
            ],
            sample_in="6\n1\n2\n3\n4\n10\n10000000000000000",
            sample_out="2\n5\n7\n10\n26\n366580019",
            sample_note="样例说明：n=4 时 f(1)=2、f(2)=3、f(3)=2、f(4)=3，和是 10；"
                        "最后一组的 366580019 是 n=10¹⁶ 时的答案取模后的值。",
            hint=["别急着求 f(i)。先问一句：f(i)=k 的那些 i，在数轴上长什么样？",
                  "「1,2,...,k−1 都整除 i」是很多个整除条件，能不能压成<b>一个</b>？"],
            idea=[
                P("先把「逐个 i 求 f」这条路过掉：<code>n</code> 到 <code>10¹⁶</code>，"
                  "就算每个 i 只花 O(1)，也要算 <code>10¹⁶</code> 次，超时几十个数量级。"
                  "必须换个维度。"),
                P("换个维度就是<b>按 f 的值分类</b>：不数「每个 i 的 f 是多少」，而数"
                  "「f 等于同一个 k 的 i 有几个」。理由很直接——<code>f(i)</code> 的取值范围太窄了，"
                  "绝大多数 i 的 f 都是 2 或 3，值域小、定义域大，这正是该反过来数的形状。"),
                P("按定义，<code>f(i)=k</code> 就是 <code>1..k−1</code> 全都整除 <code>i</code>，"
                  "而 <code>k</code> 不整除 <code>i</code>。前半句「一堆数都整除 i」可以压成一句："
                  "<code>lcm(1..k−1)</code> 整除 <code>i</code>。为什么？因为对任意一堆数，"
                  "它们的最小公倍数是「能被它们全部整除」的最小正整数；lcm 整除 i 就一定每个都整除 i，"
                  "反之每个都整除 i 也推得出 lcm 整除 i。于是条件变成一层整除："),
                C(r'''// 记 L[k] = lcm(1, 2, ..., k)
// f(i) = k   ⇔   L[k-1] | i  且  L[k] ∤ i'''),
                P("在 <code>[1,n]</code> 里，<code>L</code> 的倍数有 <code>⌊n/L⌋</code> 个。"
                  "所以 <code>f(i)=k</code> 的个数就是两个商相减："
                  "<code>⌊n/L[k−1]⌋ − ⌊n/L[k]⌋</code>。答案再乘上 <code>k</code> 累加。"),
                DIAG("matrix",
                     cap="n=10 的前四段：L[k] 越大，⌊n/L⌋ 越小；两个商相减就是 f=k+1 的人数",
                     head_row=["k=1", "k=2", "k=3", "k=4"],
                     head_col=["lcm(1..k)", "⌊10/L⌋", "f=k+1 的个数"],
                     rows=[["1", "2", "6", "12"],
                           ["10", "5", "1", "0"],
                           ["5", "4", "1", "0"]],
                     hl=[(2, 0), (2, 1), (2, 2)],
                     note="5 个 i 的 f=2、4 个 f=3、1 个 f=4，贡献 5×2+4×3+1×4=26，正好是样例里 n=10 的答案。"
                          "从 k=4 开始 ⌊10/L⌋=0，后面全是空段。"),
                P("剩下的问题只有一个：<code>k</code> 能走到多大？<code>L[k]</code> 每遇到一个"
                  "「素数的最高次幂」就乘一次，涨得极快：<code>L[30]≈2.3×10¹²</code>、"
                  "<code>L[40]≈5.3×10¹⁵</code>、<code>L[41]≈2.2×10¹⁷</code>。"
                  "<code>n</code> 最多 <code>10¹⁶</code>，所以走到 41 就会出现 <code>n/L[k]=0</code>，"
                  "循环最多 40 轮。这同时解决了溢出担心：进循环体时 <code>L ≤ n</code>，"
                  "<code>k ≤ 41</code>，<code>L/gcd·k ≤ 4.1×10¹⁷</code>，<code>long long</code> 够。"),
                P("再补一个等价写法，可以用来交叉验证自己没算重：把每段的人数代回求和，整条式子能化简成 "
                  "<code>n + Σ_{k≥1} ⌊n/L[k]⌋</code>——相邻两项互相抵消，这就是一次「望远镜求和」。"
                  "拿 <code>n=4</code> 验：<code>4 + (4 + 2 + 0 + ...) = 10</code> ✓。"
                  "两种写法答案一样，但代码里用<b>差分</b>那种更好写：每一步只依赖两个相邻的商，不用记前缀；"
                  "而望远镜形式的好处是「每一项都非负」，一眼能看出不会出现负数取模。"),
            ],
            code=r'''#include <bits/stdc++.h>
using namespace std;

using ll = long long;
const ll MOD = 1000000007LL;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        ll n;
        cin >> n;

        ll L = 1;      // L = lcm(1..k-1)，从 k=2 开始
        ll ans = 0;
        for (ll k = 2; ; ++k) {
            ll nL = L / __gcd(L, k) * k;          // L[k] = lcm(L[k-1], k)
            ll cnt = n / L - n / nL;              // f(i) = k 的 i 有多少个
            ans = (ans + (k % MOD) * (cnt % MOD)) % MOD;
            L = nL;
            if (n / L == 0) break;                // 再往后每段都是空段
        }
        cout << ans << "\n";
    }
    return 0;
}''',
            explain=[
                ("ll nL = L / __gcd(L, k) * k;",
                 "算 lcm 要先除后乘：<code>L*k</code> 在 L 接近 1e16 时直接溢出，先除 gcd 让中间量最小。"),
                ("ll cnt = n / L - n / nL;",
                 "L[k−1] 的倍数个数减掉 L[k] 的倍数个数——后者是前者子集，差就是「f 恰好等于 k」的那一段。"),
                ("ans = (ans + (k % MOD) * (cnt % MOD)) % MOD;",
                 "两个因子都先取模再相乘；k 虽然最大只有 41，但习惯统一，换成别的题就不用再想一遍。"),
                ("if (n / L == 0) break;",
                 "放在更新之后：先吃掉 L 刚超过 n 的那一段贡献，再停，否则会漏掉最后一段。"),
                ("ll L = 1;  for (ll k = 2; ; ++k)",
                 "L 是 long long：链会走到 10¹⁷ 量级；用 int 的话 k 到 23 就溢出成负数了。"),
            ],
            pitfalls=[
                "用 <code>int</code> 存 <code>L</code>：<code>lcm(1..13)=360360</code> 还好，"
                "<code>lcm(1..23)≈5.4×10⁹</code> 就已经超出 int 了。",
                "把终止条件写在循环<b>开头</b>（<code>while (L &lt;= n)</code>）：会漏掉「<code>L[k−1] ≤ n &lt; L[k]</code>」"
                "这一段，答案偏小。",
                "真的去枚举 <code>i=1..n</code> 求 <code>f(i)</code>：<code>n=10¹⁶</code>，"
                "连样例最后一组都跑不出来。",
                "把 <code>n/L</code> 先取模再相减：两个商取模后大小关系丢了，差会变成负数。",
            ],
        ),

        PROB(
            name="Factorial Divisibility",
            pid="1753B",
            rating=1600,
            link="https://codeforces.com/problemset/problem/1753/B",
            statement=[
                P("给定 <code>n</code>、<code>x</code> 和长度为 <code>n</code> 的数组 <code>a</code>"
                  "（<code>1 ≤ a_i ≤ x</code>），判断 <code>a_1! + a_2! + ... + a_n!</code> 能否被 "
                  "<code>x!</code> 整除。"),
                P("<b>输入</b>：第一行 <code>n</code> 和 <code>x</code>（<code>1≤n≤5×10⁵</code>，"
                  "<code>1≤x≤5×10⁵</code>）。第二行 <code>n</code> 个整数 <code>a_i</code>（<code>1≤a_i≤x</code>）。"),
                P("<b>输出</b>：一行 <code>Yes</code> 或 <code>No</code>。"),
            ],
            sample_in="6 4\n3 2 2 2 3 3",
            sample_out="Yes",
            sample_note="样例说明：3!+2!+2!+2!+3!+3! = 6+2+2+2+6+6 = 24，正好等于 4! = 24。"
                        "（官方另外几组：8 3 / 3 2 2 2 2 2 1 1 是 Yes；"
                        "7 8 / 七个 7 是 No；10 5 / 4 3 2 1 4 3 2 4 3 4 是 No。）",
            hint=["<code>a_i = x</code> 的项模 <code>x!</code> 是 0，可以直接扔。"
                  "剩下的都是 <code>v!</code>（<code>v&lt;x</code>），而 <code>(v+1)</code> 个 <code>v!</code> "
                  "恰好能合成一个 <code>(v+1)!</code>。",
                  "从 <code>v=1</code> 往上进位。什么样的情况可以当场判定「不行」？"],
            idea=[
                P("先做一件必然对的事：<code>a_i = x</code> 的那些项，<code>a_i!</code> 本身就是 "
                  "<code>x!</code> 的整数倍，对「能不能整除」没有任何影响，直接扔掉。"
                  "扔完之后，数组里剩下的都是 <code>v! (1 ≤ v &lt; x)</code>。"),
                P("然后用<b>进位</b>的想法把它们合并。关键恒等式是 <code>(v+1)·v! = (v+1)!</code>："
                  "也就是说，<b><code>v+1</code> 个 <code>v!</code> 正好等于一个 <code>(v+1)!</code></b>。"
                  "这跟十进制里「10 个 1 进成 1 个 10」是同一件事，只不过进位基数是 <code>v+1</code>，"
                  "而且每一级的基数都不一样。"),
                P("所以按 <code>v</code> 从小到大扫，记 <code>cnt[v]</code> 为当前有「多少个 <code>v!</code>」。"
                  "每 <code>v+1</code> 个就能进一位到 <code>v+1</code>。如果 <code>cnt[v]</code> 不能被 "
                  "<code>v+1</code> 整除，那么余下 <code>r = cnt[v] mod (v+1)</code> 个 <code>v!</code> 没法再合并，"
                  "它们加起来是 <code>r·v!</code>，其中 <code>1 ≤ r ≤ v</code>。"),
                P("<b>为什么这就一定是 No？</b>因为 <code>(v+1)!</code> 整除 <code>x!</code>（注意 <code>v+1 ≤ x</code>）。"
                  "而 <code>r·v!</code> 里 <code>v!</code> 只乘了一个 <code>r ≤ v</code>，凑不出因子 "
                  "<code>v+1</code>，所以 <code>r·v!</code> 不是 <code>(v+1)!</code> 的倍数，自然也不是 "
                  "<code>x!</code> 的倍数。别的高位项都是 <code>(v+1)!</code> 的倍数，救不了它。反过来，"
                  "如果每一级都能整除，一路进到 <code>x!</code> 上，总和就是 <code>x!</code> 的倍数，答案 Yes。"),
                DIAG("array",
                     cap="样例 1（6 4 / 3 2 2 2 3 3）的 cnt：左起分别是 cnt[1]、cnt[2]、cnt[3]",
                     cells=["0", "3", "3"],
                     marks={0: "cnt[1]", 1: "cnt[2]", 2: "cnt[3]"},
                     hl=[1, 2],
                     note="v=1：cnt[1]=0，0 能被 2 整除，不进位；v=2：3 个 2! 正好是 3!，"
                          "3 能被 3 整除，进 1 个给 cnt[3]，cnt[3] 变 4；v=3：4 能被 4 整除，进 1 个 4!，"
                          "而 4! 就是 x! 本身 → Yes。"),
                P("复杂度：读入 <code>O(n)</code>，进位 <code>O(x)</code>，<code>n, x ≤ 5×10⁵</code>，"
                  "几百毫秒都不到。注意 <code>cnt</code> 要开到 <code>x+1</code>：<code>v = x−1</code> 时会往 "
                  "<code>cnt[x]</code> 里写。"),
                P("为什么不能偷懒只判「总和能不能被 <code>x!</code> 整除」，非要逐级进位？因为阶乘太大了，"
                  "求和本身就做不了：<code>5×10⁵!</code> 有二百六十多万位，写都写不出来。"
                  "逐级进位其实是在<b>用结构代替数值</b>——把「这个和有多大」换成「它在每一个阶乘位上的系数是多少」，"
                  "而这张系数表只有 <code>x</code> 个格子，每个格子不超过 <code>n</code>。"
                  "这也是本节反复出现的主线：<b>能数结构，就不要算数值</b>。"),
            ],
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, x;
    cin >> n >> x;

    vector<long long> cnt(x + 2, 0);   // cnt[v] = 有多少个 v!；v 到 x 就够
    for (int i = 0; i < n; ++i) {
        int v;
        cin >> v;
        if (v < x) ++cnt[v];           // v == x 的项是 x! 的倍数，直接丢掉
    }

    for (int v = 1; v < x; ++v) {
        if (cnt[v] % (v + 1) != 0) {   // 余下的 v! 凑不成 (v+1)!
            cout << "No\n";
            return 0;
        }
        cnt[v + 1] += cnt[v] / (v + 1); // 每 v+1 个 v! 合成一个 (v+1)!
    }
    cout << "Yes\n";
    return 0;
}''',
            explain=[
                ("if (v < x) ++cnt[v];",
                 "<code>a_i = x</code> 的项是 <code>x!</code> 的倍数，对整除性零贡献，先扔掉能少一整类边界讨论。"),
                ("vector<long long> cnt(x + 2, 0);",
                 "下标最大会用到 <code>cnt[x]</code>，所以至少要开 <code>x+1</code>；再宽一格纯粹是防手滑。"
                 "<code>x=1</code> 时这个数组只有 3 格，循环一次都不跑，直接 Yes。"),
                ("if (cnt[v] % (v + 1) != 0)",
                 "余下 <code>r</code> 个 <code>v!</code>，<code>r·v!</code> 不是 <code>(v+1)!</code> 的倍数，"
                 "而 <code>(v+1)! | x!</code>，所以整个和也除不尽 <code>x!</code>。"),
                ("cnt[v + 1] += cnt[v] / (v + 1);",
                 "把能合并的部分整体搬上去。先判再搬，顺序反了就会把余数也搬走。"),
                ("for (int v = 1; v < x; ++v)",
                 "必须从低位到高位：高位的进位来自低位已经合并完的数量，倒着扫等于没合并。"
                 "循环到 <code>v &lt; x</code> 正好，不用管 <code>cnt[x]</code>——它已经是 <code>x!</code> 的倍数。"),
            ],
            pitfalls=[
                "从 <code>v = x−1</code> 往下扫：低位还没进位，高位就已经被判完了，答案是随机的。",
                "<code>cnt</code> 只开到 <code>x</code>：<code>v = x−1</code> 时写 <code>cnt[x]</code> 越界，RE 或悄悄写坏别的变量。",
                "把 <code>a_i = x</code> 也记进 <code>cnt[x]</code>，然后对它判 <code>cnt[x] % (x+1)</code>："
                "<code>x!</code> 本来就是自己的倍数，不该再往上合并。",
                "想真算阶乘：<code>x</code> 到 <code>5×10⁵</code>，<code>x!</code> 有几百万位，只能比结构不能比数值。",
            ],
        ),

        PROB(
            name="Fixed Prefix Permutations",
            pid="1792D",
            rating=1700,
            link="https://codeforces.com/problemset/problem/1792/D",
            statement=[
                P("给 <code>n</code> 个长度为 <code>m</code> 的排列 <code>a_1..a_n</code>"
                  "（每个都是 <code>1..m</code> 的排列）。"),
                P("<b>beauty</b>：排列 <code>p</code> 的 beauty 是最大的 <code>k</code>，使得 "
                  "<code>p_1=1, p_2=2, ..., p_k=k</code>；如果 <code>p_1 ≠ 1</code>，beauty 就是 0。"),
                P("<b>乘积</b>：两个排列的积 <code>p·q</code> 定义为排列 <code>r</code>，其中 "
                  "<code>r_j = q_{p_j}</code>（也就是「先按 <code>p</code> 查位置，再用结果去 <code>q</code> 里取值」）。"),
                P("对每个 <code>i</code>，求 <code>max_{1≤j≤n} beauty(a_i · a_j)</code>（<code>j</code> 可以和 <code>i</code> 相同）。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤10⁴</code>）。每组第一行 <code>n m</code>"
                  "（<code>1≤n≤5×10⁴</code>，<code>1≤m≤10</code>），接下来 <code>n</code> 行每行 <code>m</code> 个数。"
                  "所有数据的 <code>n</code> 之和 ≤ <code>5×10⁴</code>。"),
                P("<b>输出</b>：每组一行 <code>n</code> 个整数，第 <code>i</code> 个是第 <code>i</code> 个排列的答案。"),
            ],
            sample_in=("3\n3 4\n2 4 1 3\n1 2 4 3\n2 1 3 4\n2 2\n1 2\n2 1\n8 10\n"
                       "3 4 9 6 10 2 7 8 1 5\n3 9 1 8 5 7 4 10 2 6\n"
                       "3 10 1 7 5 9 6 4 2 8\n1 2 3 4 8 6 10 7 9 5\n"
                       "1 2 3 4 10 6 8 5 7 9\n9 6 1 2 10 4 7 8 3 5\n"
                       "7 9 3 2 5 6 4 8 1 10\n9 4 3 7 5 6 1 10 8 2"),
            sample_out="1 4 4 \n2 2 \n10 8 1 6 8 10 1 7 ",
            sample_note="样例输出每行末尾带一个空格，本页程序输出不带；判题会忽略行末空白。",
            hint=["先把 beauty 翻译成「前 k 项就是 1..k」。再问：<code>(a_i·a_j)_t = t</code> 这句话，"
                  "用 <code>a_i</code> 和 <code>a_j</code> 各自的性质怎么写？",
                  "答案只和「某个排列的前缀」有关。那能不能把所有排列的前缀放进一棵树里，"
                  "让每个 <code>a_i</code> 只走一次？"],
            idea=[
                P("第一步先把 beauty 这个定义翻译掉：<code>beauty(p) ≥ k</code> ⇔ <code>p</code> 的前 "
                  "<code>k</code> 项恰好是 <code>1,2,...,k</code>。所以「求 beauty 的最大值」本质上就是"
                  "<b>求最长的一段前缀，使得它和 <code>1..k</code> 完全一样</b>。"),
                P("第二步展开乘积。<code>(a_i · a_j)_t = a_j[a_i[t]]</code>。要求它等于 <code>t</code>："),
                C(r'''a_j[ a_i[t] ] = t       对 t = 1..k 都成立
⇔  a_i[t] = inv(a_j)[t]   对 t = 1..k 都成立   // 因为 a_j 是双射'''),
                P("这里的 <code>inv(a_j)</code> 就是逆排列：<code>inv[v]</code> 记录值 <code>v</code> 落在第几位，"
                  "即 <code>inv[a_j[t]] = t</code>。上面这步用的是「<code>a_j[x] = t</code> ⇔ "
                  "<code>x = inv(a_j)[t]</code>」——<code>a_j</code> 是双射，所以这条等价完全没问题。"),
                P("于是结论非常干净：<b><code>beauty(a_i · a_j) ≥ k</code> ⇔ <code>a_i</code> 的前 <code>k</code> 项"
                  "和 <code>inv(a_j)</code> 的前 <code>k</code> 项一模一样</b>。原来那个又乘又查的乘积不见了，"
                  "只剩下「两个序列的最长公共前缀」。"),
                P("接下来的事就是数据结构了。对每个 <code>j</code> 求出 <code>inv(a_j)</code>，把它们全部插入一棵 Trie；"
                  "然后对每个 <code>i</code>，拿 <code>a_i</code> 的元素当路标在 Trie 里往下走，能走多远，答案就是多远。"
                  "因为 Trie 里每条从根出发的路径就是一个 <code>inv(a_j)</code> 的前缀，走不动了说明没有任何 "
                  "<code>j</code> 能和 <code>a_i</code> 共享更长的前缀。"),
                DIAG("mtree",
                     cap="样例 1 的三条逆排列建的 Trie：a₂=[1,2,4,3] 能一路走到底，a₁=[2,4,1,3] 走到 2 就断了",
                     root={"t": "根", "kids": [
                         {"t": "3", "e": "3", "kids": [
                             {"t": "1", "e": "1", "kids": [
                                 {"t": "4", "e": "4", "kids": [{"t": "2", "e": "2"}]}]}]},
                         {"t": "1", "e": "1", "kids": [
                             {"t": "2", "e": "2", "kids": [
                                 {"t": "4", "e": "4", "kids": [{"t": "3", "e": "3"}]}]}]},
                         {"t": "2", "e": "2", "kids": [
                             {"t": "1", "e": "1", "kids": [
                                 {"t": "3", "e": "3", "kids": [{"t": "4", "e": "4"}]}]}]},
                     ]},
                     note="三条路径分别是 inv(a₁)=[3,1,4,2]、inv(a₂)=[1,2,4,3]、inv(a₃)=[2,1,3,4]。"
                          "a₁=[2,4,1,3]：走 2 到头，下一步要 4 但节点 2 下面只有 1，深度 1；"
                          "a₂=[1,2,4,3]：1→2→4→3 全通，深度 4；a₃=[2,1,3,4]：2→1→3→4 全通，深度 4。"
                          "所以第一组答案是 1 4 4。"),
                P("复杂度：建 Trie <code>O(nm)</code>，每个 <code>a_i</code> 走一次 <code>O(m)</code>，"
                  "总 <code>O(nm)</code>。<code>n=5×10⁴</code>、<code>m=10</code> 时是 5×10⁵ 步——"
                  "对比一下暴力枚举所有 <code>(i,j)</code> 的 <code>n²m = 2.5×10¹⁰</code>，差距就是这题的考点。"),
                P("最后提一个容易踩的坑：样例里 <code>a₂ = [1,2,4,3]</code> 恰好是<b>自逆</b>的"
                  "（<code>inv(a₂) = a₂</code>），所以 <code>j = i</code> 时 beauty 直接是 <code>m</code>。"
                  "如果实现里把「<code>a_i</code> 的前缀 = <code>inv(a_j)</code> 的前缀」写成了"
                  "「<code>a_i</code> 的前缀 = <code>a_j</code> 的前缀」，那么 <code>a₁</code> 会算出 4"
                  "（它和自己完全匹配），只有自逆的 <code>a₂</code> 碰巧还对——这组样例其实抓得住这个错，"
                  "但如果你只盯 <code>a₂</code> 那一项核对，就会被骗过去。"),
                P("顺便说一个替代做法，方便以后遇到更大的 <code>m</code>：要判断的其实只是"
                  "「某个 <code>inv(a_j)</code> 是否以给定前缀开头」。这件事用前缀哈希、"
                  "或者把所有逆排列排好序再二分也能做，量级都是 <code>O(nm)</code>。"
                  "本题 <code>m ≤ 10</code>，Trie 常数最小、写起来最短，所以选它；"
                  "真要 <code>m</code> 到 <code>10⁵</code>，Trie 的节点数会是 <code>n·m</code>，那时才该换哈希。"),
            ],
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

        vector<vector<int>> a(n, vector<int>(m + 1));
        for (int i = 0; i < n; ++i)
            for (int j = 1; j <= m; ++j) cin >> a[i][j];

        // Trie：每个节点最多 m 个孩子（值域 1..m，m <= 10）
        vector<array<int, 11>> ch(1);
        ch[0].fill(0);

        for (int i = 0; i < n; ++i) {
            vector<int> inv(m + 1);
            for (int j = 1; j <= m; ++j) inv[a[i][j]] = j;   // inv[v] = 值 v 在第几位

            int u = 0;
            for (int j = 1; j <= m; ++j) {
                int c = inv[j];
                if (ch[u][c] == 0) {
                    ch[u][c] = (int)ch.size();
                    ch.push_back(array<int, 11>());
                    ch.back().fill(0);
                }
                u = ch[u][c];
            }
        }

        for (int i = 0; i < n; ++i) {
            int u = 0, depth = 0;
            for (int j = 1; j <= m; ++j) {
                int c = a[i][j];
                if (ch[u][c] == 0) break;        // 没有任何 inv(a_j) 共享更长的前缀
                u = ch[u][c];
                ++depth;
            }
            cout << depth << (i + 1 == n ? '\n' : ' ');
        }
    }
    return 0;
}''',
            explain=[
                ("for (int j = 1; j <= m; ++j) inv[a[i][j]] = j;",
                 "逆排列的定义：值 <code>a[i][j]</code> 出现在位置 <code>j</code>。这就是「查表」用的那张表。"),
                ("ch.push_back(array<int, 11>()); ch.back().fill(0);",
                 "新节点，m+1 个孩子全部清零。<code>m ≤ 10</code> 所以开 11；用定长数组比 map 快一个量级。"),
                ("for (int j = 1; j <= m; ++j) { int c = inv[j]; ... }",
                 "插的是 <code>inv</code> 这把「值 → 位置」的序列，不是 <code>a_i</code> 本身。"
                 "插错的话只有自逆的那些排列碰巧还对（样例 1 的 <code>a₂</code> 就是）。"),
                ("if (ch[u][c] == 0) break;",
                 "走不动说明没有任何 <code>inv(a_j)</code> 和 <code>a_i</code> 共享到这一层的前缀，"
                 "再往下走也没意义。"),
                ("cout << depth << (i + 1 == n ? '\\n' : ' ');",
                 "输出格式用空格分隔；行末多一个或少一个空格判题都不管。"),
                ("vector<array<int, 11>> ch(1);",
                 "建在 <code>while (T--)</code> 里面：多测之间自动销毁，不存在忘记清空 Trie 的问题。"),
            ],
            pitfalls=[
                "把条件写成「<code>a_i</code> 的前缀 = <code>a_j</code> 的前缀」：改错之后，样例第一组里 "
                "<code>a₁</code> 会从 1 变成 4（它和自己能完全匹配），只有自逆的 <code>a₂</code> 碰巧还对。",
                "老老实实对每对 <code>(i,j)</code> 算乘积再求 beauty：<code>O(n²m)</code>，"
                "<code>n=5×10⁴</code> 时 2.5×10¹⁰ 次，必然 TLE。",
                "Trie 开成全局、多测只清一部分：上一组的残留路径会让这一组的答案偏大。",
                "默认答案从 1 开始：<code>m=1</code> 或 <code>a_i[1] ≠</code> 任何前缀时，答案应该是 0 或 1，"
                "从 1 起手会整体偏大。",
            ],
        ),

        PROB(
            name="Koxia and Number Theory",
            pid="1770C",
            rating=1700,
            link="https://codeforces.com/problemset/problem/1770/C",
            statement=[
                P("给 <code>n</code> 个正整数 <code>a_1..a_n</code>。问：是否存在正整数 <code>x &gt; 0</code>，"
                  "使得对<b>所有</b> <code>1 ≤ i &lt; j ≤ n</code> 都有 "
                  "<code>gcd(a_i+x, a_j+x) = 1</code>。"),
                P("<b>输入</b>：第一行 <code>t</code>（<code>1≤t≤100</code>）。每组第一行 <code>n</code>"
                  "（<code>2≤n≤100</code>），第二行 <code>n</code> 个整数 <code>a_i</code>"
                  "（<code>1≤a_i≤10¹⁸</code>）。所有数据的 <code>n</code> 之和 ≤ 1000。"),
                P("<b>输出</b>：<code>YES</code> 或 <code>NO</code>。"),
            ],
            sample_in="2\n3\n5 7 10\n3\n3 3 4",
            sample_out="YES\nNO",
            sample_note="样例说明：第一组取 x=4，三对分别是 gcd(9,11)=1、gcd(9,14)=1、gcd(11,14)=1；"
                        "第二组有重复的 3，gcd(3+x,3+x)=3+x 永远大于 1。",
            hint=["<code>gcd &gt; 1</code> 等价于「存在某个素数 p 同时整除这两个数」。"
                  "于是问题变成：对每个素数 p，能不能让 p 一个都抓不到？",
                  "固定 p，统计 <code>a_i mod p</code> 每一类里有几个数。<code>x</code> 只有 p 种余数可选，"
                  "什么情况下无论怎么选都会有一对被 p 抓住？"],
            idea=[
                P("先处理一个立刻能判的情况：如果数组里有重复元素 <code>a_i = a_j</code>，那么 "
                  "<code>gcd(a_i+x, a_j+x) = a_i+x ≥ 2</code>（<code>a_i ≥ 1</code>、<code>x ≥ 1</code>），"
                  "永远不互质 → 直接 NO。"),
                P("接下来没有重复。核心观察是：<code>gcd &gt; 1</code> ⇔「存在素数 <code>p</code> 同时整除这两个数」。"
                  "所以「所有对互质」⇔「对每个素数 <code>p</code>，不存在一对 <code>(i,j)</code> 让 <code>p</code> 同时整除 "
                  "<code>a_i+x</code> 和 <code>a_j+x</code>」。把 gcd 换成了素数的存在性——这是这题第一个关键翻译。"),
                P("第二个翻译：<code>p</code> 同时整除它们 ⇔ <code>a_i+x ≡ 0</code> 且 <code>a_j+x ≡ 0 (mod p)</code> "
                  "⇔ <code>a_i ≡ a_j ≡ −x (mod p)</code>。固定 <code>p</code> 之后，<code>x</code> 只剩「模 p 的余数」"
                  "这一个自由度，而危险区就是 <code>−x</code> 落进去的那个余数类。"),
                P("于是判据出来了：把 <code>a_i</code> 按 <code>mod p</code> 分类。如果<b>某一类里只有 0 个或 1 个数</b>，"
                  "就把 <code>x</code> 取成让 <code>−x</code> 正好落进这一类，<code>p</code> 抓不到成对的数，这关过了。"
                  "如果<b>每一类都至少 2 个数</b>，那么不管 <code>x mod p</code> 取什么，危险类里都有 ≥2 个数，"
                  "必有一对被 <code>p</code> 抓住 → 无解。"),
                DIAG("matrix",
                     cap="样例 1 的 a=[5,7,10]：p=2 和 p=3 时各余数类里有几个人",
                     head_row=["r=0", "r=1", "r=2"],
                     head_col=["p=2", "p=3"],
                     rows=[["1", "2", ""],
                           ["0", "2", "1"]],
                     hl=[(0, 1), (1, 1)],
                     note="高亮的是「≥2 人」的类：p=2 的 r=1 挤着 5、7；p=3 的 r=1 挤着 7、10。"
                          "但每一行都还有「≤1 人」的类，所以能让 −x 躲开它们："
                          "x=4 时 −x ≡ 0 (mod 2)、−x ≡ 2 (mod 3)，两关都过 → YES。"),
                P("两个上界/独立性要交代清楚。第一，<code>p</code> 筛到 <code>n</code> 就够：要让每类都 ≥2 人，"
                  "至少需要 <code>2p</code> 个数，<code>2p &gt; n</code> 时自动过关。"
                  "第二，不同的 <code>p</code> 之间不打架：我们要同时满足 <code>x ≡ −r_p (mod p)</code>，"
                  "这些模两两互质，中国剩余定理保证有解，而且有无穷多个解。所以<b>根本不用构造 x</b>，"
                  "逐素数检查通过就等于整体可行。"),
                P("最后一个细节：答案只取决于 <code>a_i mod p</code>，跟 <code>a_i</code> 的绝对大小无关，"
                  "所以 <code>a_i ≤ 10¹⁸</code> 只需要用 <code>long long</code> 读进来，取模之后就没事了。"
                  "复杂度 <code>O(π(n)·n)</code>，<code>n ≤ 100</code> 时可以忽略不计。"),
                P("肯定会有人想：<code>x</code> 试到某个范围就够了吧？方向对，但那个范围大到离谱——"
                  "CRT 给出的解在 <code>x &lt; ∏_{p≤n} p</code> 之内，<code>n=100</code> 时这个乘积约 <code>10³⁶</code>，"
                  "照样枚举不动。所以本题真正要的是<b>判定</b>而不是<b>构造</b>：每个素数那关都能过，"
                  "存在性就已经成立，具体 <code>x</code> 是多少根本不重要。"
                  "读题时先分清「判定」和「构造」，这一句话能省掉很多无用功。"),
            ],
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
        for (auto &v : a) cin >> v;

        // 1) 有重复元素直接 NO：gcd(a_i+x, a_i+x) = a_i+x >= 2
        sort(a.begin(), a.end());
        bool ok = true;
        for (int i = 1; i < n; ++i)
            if (a[i] == a[i - 1]) ok = false;

        // 2) 线性筛出 <= n 的所有素数
        vector<int> lp(n + 1, 0), primes;
        if (ok) {
            for (int i = 2; i <= n; ++i) {
                if (lp[i] == 0) { lp[i] = i; primes.push_back(i); }
                for (int p : primes) {
                    if (p > lp[i] || (long long)i * p > n) break;
                    lp[i * p] = p;
                }
            }
        }

        // 3) 每个素数 p：如果每个余数类都 >= 2 个数，无论 x 取什么都躲不开
        for (int p : primes) {
            vector<int> cnt(p, 0);
            for (long long v : a) ++cnt[v % p];
            int mn = *min_element(cnt.begin(), cnt.end());
            if (mn >= 2) ok = false;
        }

        cout << (ok ? "YES\n" : "NO\n");
    }
    return 0;
}''',
            explain=[
                ("if (a[i] == a[i - 1]) ok = false;",
                 "重复元素必败：<code>gcd(a_i+x, a_i+x) = a_i+x ≥ 2</code>。排序后相邻比较就行，不用 map。"),
                ("vector<int> cnt(p, 0); for (long long v : a) ++cnt[v % p];",
                 "把 <code>a_i</code> 按 <code>mod p</code> 分类。<code>v</code> 是 <code>long long</code>，"
                 "<code>v % p</code> 才是安全的。"),
                ("int mn = *min_element(cnt.begin(), cnt.end());",
                 "最少的那一类有多少人。有 0 或 1 人的类，就能把 <code>−x</code> 塞进这一类。"),
                ("if (mn >= 2) ok = false;",
                 "每一类都 ≥2 → 无论 <code>x mod p</code> 怎么取，危险类里都有成对的数 → 这个 p 一定抓到一对。"),
                ("for (int p : primes)   // 只到 n",
                 "<code>p &gt; n</code> 时 n 个数连「每类 2 人」都凑不齐，自动过关，不用查。"),
                ("if (ok) { ...筛... }",
                 "已经判 NO 就不用白筛了；更重要的是别让筛子带着上一组的残值。"),
            ],
            pitfalls=[
                "漏掉重复元素的判断：<code>3 3 4</code> 这种样例在 <code>p=2</code> 那关可能是过的，"
                "光靠素数检查会输出 YES。",
                "把判据写成「存在一个类 ≥2 就 NO」：样例 1 的 <code>p=2</code> 有 <code>{0:1,1:2}</code>，"
                "会被误判成 NO。正确的是「<b>每一类</b>都 ≥2 才 NO」。",
                "素数筛到 <code>10⁹</code> 或者干脆从 <code>2</code> 试到 <code>10¹⁸</code>：<code>a_i</code> 大不代表 "
                "<code>p</code> 要大，<code>p</code> 只需要到 <code>n</code>。",
                "用 <code>int</code> 读 <code>a_i</code>：<code>10¹⁸</code> 直接溢出成负数，取模结果全错。",
            ],
        ),
    ],

    warn=[
        "1542C：<code>L</code> 一定要 <code>long long</code>（<code>lcm(1..23)≈5.4×10⁹</code> 就超 int 了）；"
        "终止条件必须<b>在更新之后</b>判，写在循环开头会漏掉「<code>L</code> 刚超过 <code>n</code>」那一段。",
        "1753B：进位必须<b>从低位到高位</b>，否则高位的判断用的是还没收到低位的旧计数；"
        "<code>cnt</code> 要开到 <code>x+1</code>，<code>v=x−1</code> 时会写 <code>cnt[x]</code>。",
        "1792D：Trie 里插的是<b>逆排列</b> <code>inv(a_j)</code>，不是 <code>a_j</code> 本身。"
        "改错之后自逆的 <code>a₂</code> 那一项碰巧还对，只有非自逆的 <code>a₁</code> 会露馅。",
        "1770C：先判重复元素（重复必 NO）；判据是「<b>每个</b>余数类都 ≥2 才 NO」，"
        "不是「有一个类 ≥2 就 NO」，这两个一字之差会让样例 1 从 YES 变 NO。",
        "取模的通用坑：<code>n/L − n/nL</code> 要用<b>原始</b>的 <code>n</code> 算完再对答案取模；"
        "先把两个商各自取模，大小关系丢失，差值可能是负数。",
    ],

    math=MATH(
        "数学补给 · lcm 涨多快、取模在哪一步做",
        [P("本节两处最容易翻车的地方都不是算法，而是数值：lcm 涨得太快、取模做得太早。"
           "先把量级表放在这里，做题时对一眼。"),
         T(["k", "lcm(1..k)", "量级", "写在代码里会怎样"], [
             ["10", "2520", "2.5×10³", "int 也放得下"],
             ["20", "232792560", "2.3×10⁸", "int 还放得下"],
             ["23", "5354228880", "5.4×10⁹", "int 溢出"],
             ["30", "2329089562800", "2.3×10¹²", "long long 安全"],
             ["40", "5342931457063200", "5.3×10¹⁵", "<code>n=10¹⁶</code> 时还在 n 以内"],
             ["41", "219060189739591200", "2.2×10¹⁷", "超过 <code>n</code>，可以停了"],
         ]),
         P("看这张表：<code>lcm(1..k)</code> 每遇到一个「素数的最高次幂」就乘一次，从 23 开始就离不开 "
           "<code>long long</code> 了，到 41 已经超过 <code>10¹⁶</code>。所以 1542C 的循环最多 40 轮——"
           "这个「只有 40 轮」是结论，不是巧合，也是溢出安全的来源。"),
         T(["类型", "上限", "本节哪里会碰到"], [
             ["int", "2.147×10⁹", "1753B 的 <code>cnt</code>（安全）；1542C 的 <code>L</code>（会炸）"],
             ["long long", "9.22×10¹⁸", "1542C 的 <code>n</code>、<code>L</code>；1770C 的 <code>a_i</code>"],
             ["unsigned long long", "1.84×10¹⁹", "本节用不到，只有在 9.2×10¹⁸ 之上才需要"],
         ]),
         P("取模有三条纪律。第一条：<code>(a×b) mod M</code> 要先把 <code>a</code>、<code>b</code> 各自取模，"
           "再乘——本节 <code>k ≤ 41</code> 不会溢出，但换个题就会，习惯要一次养成。"
           "第二条：<b>计数本身不能用取模后的值去比较大小</b>，<code>n/L</code> 这种商必须用原始 <code>n</code> 算，"
           "只在最后乘进去的时候取模。第三条：减法前先想符号，<code>(n/L − n/nL)</code> 在取模之前一定非负，"
           "取模之后就说不准了。"),
         P("最后记住一件更朴素的事：<b>阶乘不要真的算</b>。<code>5×10⁵!</code> 有二百多万位，"
           "而 1753B 只需要知道「每个 <code>v!</code> 有几个、能不能进位」——这正是「计数代替求值」的另一个例子。"),
         T(["题", "真正要数的东西", "复杂度", "最贵的那个量"], [
             ["1542C", "不超过 41 段里各有多少个 <code>i</code>", "O(41)", "lcm 能到 <code>10¹⁷</code>"],
             ["1753B", "每个阶乘位上的系数", "O(n + x)", "系数要一级级进位"],
             ["1792D", "和所有逆排列的最长公共前缀", "O(nm)", "<code>n·m</code> 个 Trie 节点"],
             ["1770C", "每个素数下各余数类的人数", "O(π(n)·n)", "<code>a_i</code> 到 <code>10¹⁸</code>，只能取模"],
         ]),
         P("看完这张表会发现一件反直觉的事：<b>四道题的复杂度都很低</b>，最高的也才 <code>O(nm)</code> 量级。"
           "所以它们难的地方根本不在实现，而在「想清楚要数什么」。数论计数题的失分，九成发生在翻译阶段，"
           "而不是敲代码阶段——这也是为什么这一节花了大半篇幅在讲「怎么翻译」，代码反而很短。")],
    ),

    reproduce=[
        "把 1542C 的循环加上一行 <code>cerr &lt;&lt; k &lt;&lt; \" \" &lt;&lt; L &lt;&lt; \"\\n\";</code>，"
        "用 <code>n=10</code> 跑一遍，对着上面的矩阵图核对每一段的 <code>⌊n/L⌋</code>；"
        "再换成 <code>10¹⁶</code> 看 <code>k</code> 停在哪一轮——应该是 41。",
        "对 1753B 手造四组：<code>4 4 / 2 2 2 2</code>（<code>4·2!=8</code>，不是 24 的倍数 → No）、"
        "<code>3 5 / 5 5 5</code>（全是 <code>x!</code>，→ Yes）、<code>2 1 / 1 1</code>（<code>x!=1</code>，→ Yes）、"
        "<code>2 2 / 2 1</code>（<code>2!+1!=3</code>，2 不整除 3 → No），四组跑完再改代码。",
        "对 1792D 把 <code>m</code> 改成 1 跑一次：答案应该全是 1（自己乘自己的第一项总是 1）。"
        "然后故意把 Trie 里插的 <code>inv[j]</code> 改成 <code>j</code> 再跑样例：<code>a₂</code> 那一项照样是 4"
        "（它自逆），但 <code>a₁</code> 会从 1 变成 4——这个坑只有拿非自逆的数据才看得见。",
        "对 1770C 造 <code>n=4</code> 的 <code>1 2 3 4</code>：<code>p=2</code> 的两个类各 2 人，应该输出 NO；"
        "把它改成 <code>1 2 3 5</code> 再跑，应该变 YES（<code>x=2</code> 时四数是 3、4、5、7，两两互质）。",
    ],

    think=[
        ("1542C 里「<code>k</code> 停在 41」是怎么来的？如果 <code>n</code> 的上界改成 <code>10⁹</code>，会停在几？",
         "<b>结论</b>：停在第 <code>k</code>，其中 <code>k</code> 是第一个使 <code>lcm(1..k) &gt; n</code> 的数。"
         "<code>n=10¹⁶</code> 时是 41；<code>n=10⁹</code> 时 <code>lcm(1..22)=232792560 ≤ 10⁹</code>、"
         "<code>lcm(1..23)=5354228880 &gt; 10⁹</code>，所以是 23。"
         "<b>理由</b>：循环的终止条件就是 <code>n/L == 0</code>，而 <code>L</code> 单调不减，"
         "第一个超过 <code>n</code> 的 <code>L</code> 之后全是 0。"
         "<b>常见错路</b>：死记「41 轮」，换一道 <code>n ≤ 10¹⁸</code> 的题就不知道怎么估复杂度了——"
         "记住的是「lcm 增长极快」，不是那个具体的数。"),
        ("1753B 里如果 <code>a_i</code> 可以大于 <code>x</code>，结论还成立吗？",
         "<b>结论</b>：成立，而且更简单：<code>a_i &gt; x</code> 时 <code>x! | a_i!</code>，"
         "这一项同样是 <code>x!</code> 的整数倍，一起扔掉就行。"
         "<b>理由</b>：<code>k! | (k+1)!</code> 对任意 <code>k</code> 成立（<code>(k+1)! = (k+1)·k!</code>），"
         "所以只要 <code>a_i ≥ x</code>，这一项对取模 <code>x!</code> 就是 0。"
         "<b>常见错路</b>：以为 <code>a_i &gt; x</code> 要单独讨论、或者以为会「溢出到高位」；"
         "本题把范围限制成 <code>a_i ≤ x</code>，只是为了让「扔掉」的对象恰好是 <code>a_i = x</code> 一类，"
         "减少干扰。"),
        ("1792D 里，为什么只比「前缀」就够了，不用管 <code>a_i</code> 和 <code>a_j</code> 后面几位是否对上？",
         "<b>结论</b>：因为 beauty 只数<b>从第 1 位开始连续对上的长度</b>，一旦某一位不匹配，后面再对也白搭。"
         "<b>理由</b>：定义是「最大的 <code>k</code> 使前 <code>k</code> 项等于 <code>1..k</code>」，"
         "这是在第一个不匹配处就停止的计数，不是「有多少位对上」。"
         "<b>常见错路</b>：以为要整个排列相等（那答案只有 0 和 m 两种）；"
         "或者去比较两个排列的「集合是否相同」——排列的集合永远都是 <code>{1..m}</code>，比了等于没比。"),
        ("1770C 里 <code>a_i</code> 能到 <code>10¹⁸</code>，却只筛到 <code>n ≤ 100</code> 的素数，会不会漏掉大素数造成的冲突？",
         "<b>结论</b>：不会。要让 <code>p</code> 这一关失败，需要 <code>p</code> 个余数类每类至少 2 个数，"
         "也就是至少 <code>2p</code> 个元素；<code>p &gt; n/2</code> 时 <code>2p &gt; n</code>，凑不齐，自动过关。"
         "<b>理由</b>：判据只看「余数类里的人数」，人数总和是 <code>n</code>，这是唯一的资源约束。"
         "<b>常见错路</b>：被 <code>10¹⁸</code> 吓到，转头去枚举 <code>a_i</code> 的素因子或做质因数分解——"
         "那才是真的会超时，而且完全没必要。"),
    ],

    refs=[
        "Codeforces 题单：<a href=\"https://codeforces.com/problemset?tags=number+theory\" "
        "target=\"_blank\" rel=\"noopener\">number theory</a> · "
        "<a href=\"https://codeforces.com/problemset?tags=combinatorics\" target=\"_blank\" "
        "rel=\"noopener\">combinatorics</a>。",
        "四道题的官方题解都在各自比赛页面的 Editorial 里，1542C 的 lcm 上界和 1770C 的「只看 p ≤ n」"
        "都有完整证明，值得顺着读一遍。",
    ],
)

