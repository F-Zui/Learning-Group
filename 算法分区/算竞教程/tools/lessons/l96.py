# -*- coding: utf-8 -*-
"""第 96 节 · 线段树"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P("第 95 节的树状数组很快，但它只吃“能相减”的信息：和、异或、计数。"
             "一旦题目要<b>区间加并且区间求和</b>，或者要<b>区间最值 / gcd / 最大子段和</b>，那套 12 行就不够了。"
             "本节按三个递进主题讲透线段树：<b>① 区间二分结构、建树与查询</b>，"
             "<b>② 懒标记（Lazy Tag）实现 O(log n) 区间修改</b>，<b>③ 换信息与单点修改精简版</b>。"))

SEC.append(Q("线段树的所有细节都能由一句话推出来：<b>每个节点负责一个区间，节点上的值由两个儿子合并而来</b>。"
             "哪个函数不会写，就回到这句话，问自己“我要的是哪一段、它的儿子是谁”。"))

# ================================================================ 主题 1：结构、建树与区间查询
SEC.append(INTRO(
    "线段树：把区间二分到底的通用结构",
    what=[
        P("把总区间 <code>[1, n]</code> 不断按 <code>mid = (l + r) &gt;&gt; 1</code> 二分成左儿子 <code>[l, mid]</code> 与右儿子 <code>[mid+1, r]</code>，直到 <code>l == r</code> 为叶子。每个节点维护自己管辖区间的整体信息，由左右儿子自底向上合并得到。"),
        P("采用<b>堆式编号</b>：根固定为 <code>1</code>，节点 <code>p</code> 的左儿子是 <code>p &lt;&lt; 1</code>（<code>2p</code>）、右儿子是 <code>p &lt;&lt; 1 | 1</code>（<code>2p+1</code>）；区间端点 <code>l, r</code> 随递归参数现场推算，不存入数组。"),
    ],
    can=[
        L([
            "建树 <code>O(n)</code>，单点/区间修改与区间查询均为 <code>O(log n)</code>；",
            "不依赖信息“可相减”，通吃区间和、区间最值、区间 gcd、区间最大子段和等；",
            "常数约树状数组的 3~5 倍，因堆式编号跳号（如 n = 6 时最大编号 13），数组须开 <code>4n</code>。",
        ]),
        T(["问题", "树状数组", "线段树"], [
            ["单点改 + 前缀和", "O(log n)，12 行", "O(log n)，40 行"],
            ["区间加 + 单点查", "O(log n)，差分", "O(log n)，懒标记"],
            ["区间加 + 区间和", "要两个树状数组推式子", "直接做，只改 pushup"],
            ["区间最值 / gcd", "不支持", "O(log n)"],
            ["区间最大子段和", "不支持", "O(log n)，多维护 3 个量"],
            ["常数 / 空间", "极小无递归 / n", "约 3~5 倍 / 4n"],
        ]),
    ],
    frame=[
        C(r'''const int N = 100005;
long long a[N], s[N << 2];                       // 堆式编号开 4n

void pushup(int p) { s[p] = s[p << 1] + s[p << 1 | 1]; }   // 唯一随信息种类变化的行

void build(int p, int l, int r) {
    if (l == r) { s[p] = a[l]; return; }         // 叶子直接抄原数
    int mid = (l + r) >> 1;
    build(p << 1, l, mid);
    build(p << 1 | 1, mid + 1, r);
    pushup(p);                                   // 必须在两次递归之后
}

long long query(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return s[p];         // 整段被包住直接返回
    int mid = (l + r) >> 1;
    long long res = 0;
    if (ql <= mid) res += query(p << 1, l, mid, ql, qr);
    if (qr > mid)  res += query(p << 1 | 1, mid + 1, r, ql, qr);
    return res;
}''', "最小结构骨架（build / pushup / query）"),
        T(["关键写法", "含义与易错点"], [
            ["p << 1 / p << 1 | 1", "左儿子 2p、右儿子 2p+1；写成 <code>p &lt;&lt; 1 + 1</code> 会先算加法变成 <code>p &lt;&lt; 2</code>！"],
            ["l, r 递归传参", "当前节点管辖闭区间，不存数组省 8n 空间；初始调用 <code>build(1, 1, n)</code>。"],
            ["pushup(p)", "儿子 → 自己；只在 build 与 update 末尾调用，query 只读不调用。"],
            ["ql <= mid 与 qr > mid", "两个<b>互相独立</b>的 if，询问跨中线时两边都进；写成 else if 会漏掉右半边。"],
        ]),
        DIAG("btree",
            cap="区间 [1,9] 的线段树：每个节点管一段连续的区间，左儿子管左半、右儿子管右半",
            root={'t': '[1,9]', 'cells': ['1','2','3','4','5','6','7','8','9'], 'kids': [
                {'t': '[1,4]', 'cells': ['1','2','3','4'], 'kids': [
                    {'t': '[1,2]', 'cells': ['1','2'], 'kids': [
                        {'t': '[1]', 'cells': ['1']}, {'t': '[2]', 'cells': ['2']}]},
                    {'t': '[3,4]', 'cells': ['3','4'], 'kids': [
                        {'t': '[3]', 'cells': ['3']}, {'t': '[4]', 'cells': ['4']}]}]},
                {'t': '[5,9]', 'cells': ['5','6','7','8','9'], 'kids': [
                    {'t': '[5,6]', 'cells': ['5','6'], 'kids': [
                        {'t': '[5]', 'cells': ['5']}, {'t': '[6]', 'cells': ['6']}]},
                    {'t': '[7,9]', 'cells': ['7','8','9'], 'kids': [
                        {'t': '[7,8]', 'cells': ['7','8'], 'kids': [
                            {'t': '[7]', 'cells': ['7']}, {'t': '[8]', 'cells': ['8']}]},
                        {'t': '[9]', 'cells': ['9']}]}]}]},
            note="红色是节点管辖的区间，方框里是它覆盖的那些 a[i]。查询 [l,r] 就是沿这棵树把区间拆成不相交的几段。"),
        DIAG("btree",
            cap="同一棵树换成堆式编号：根是 1，左儿子 2p、右儿子 2p+1——所以一个数组 s[] 就能装下整棵树",
            root={'t': 'p=1', 'cells': ['[1,9]'], 'kids': [
                {'t': 'p=2', 'cells': ['[1,4]'], 'kids': [
                    {'t': 'p=4', 'cells': ['[1,2]'], 'kids': [
                        {'t': 'p=8', 'cells': ['[1]']}, {'t': 'p=9', 'cells': ['[2]']}]},
                    {'t': 'p=5', 'cells': ['[3,4]'], 'kids': [
                        {'t': 'p=10', 'cells': ['[3]']}, {'t': 'p=11', 'cells': ['[4]']}]}]},
                {'t': 'p=3', 'cells': ['[5,9]'], 'kids': [
                    {'t': 'p=6', 'cells': ['[5,6]'], 'kids': [
                        {'t': 'p=12', 'cells': ['[5]']}, {'t': 'p=13', 'cells': ['[6]']}]},
                    {'t': 'p=7', 'cells': ['[7,9]'], 'kids': [
                        {'t': 'p=14', 'cells': ['[7,8]'], 'kids': [
                            {'t': 'p=28', 'cells': ['[7]']}, {'t': 'p=29', 'cells': ['[8]']}]},
                        {'t': 'p=15', 'cells': ['[9]']}]}]}]},
            note="编号是堆式的：不用存指针，区间端点 l、r 由递归参数现场推。p 的子树最多 4n 个位置，所以数组开到 4n。"),
    ],
    cover="覆盖：线段树结构 / 堆式编号 4n / build & query 骨架",
    think=[
        ("树状数组和线段树都能做“单点改 + 区间和”。给你一道题，你用哪两条依据决定选谁？",
         "两条依据：① <b>信息有没有逆运算</b>——和、异或、计数能靠两个前缀相减，"
         "树状数组 12 行就够；最值、gcd、最大子段和没法把前一段“减掉”，只能上线段树。"
         "② <b>常数与规模</b>——n = m = 5×10⁵ 时树状数组约 10⁷ 次加法、0.1 秒量级，"
         "线段树慢 3~5 倍；到了 10⁶ 或时限 0.5 秒，这个差距就决定过不过。另外两条附加项："
         "要区间修改时，树状数组得推两个树状数组的式子，线段树直接做；"
         "要“第一个前缀和 ≥ k”的位置时，树状数组上二分比线段树好写。"
         "常见错路是“线段树更通用所以无脑上”，明明 12 行能过的题写成 40 行还慢三倍；反过来更危险："
         "看到区间最值还硬套 sum 相减，代码能编译能跑，答案是错的。"),
    ],
))

SEC.append(DERIVE(
    "线段树建树与区间查询的正确性与 O(log n) 上界",
    [P("区间最值等不可减信息没法用两个前缀相减得到。把区间二分建成树后，如何保证 <code>build</code> 是 <code>O(n)</code> 而不是 <code>O(n log n)</code>，且任意一次区间查询 <code>query(ql, qr)</code> 只碰 <code>O(log n)</code> 个节点？")],
    [("第一步：自底向上建树为何是 O(n)",
      [P("<code>build(1, 1, n)</code> 把 <code>[1, n]</code> 不断二分到叶子赋值，回溯时调用 <code>pushup(p)</code> 由两个儿子推出 <code>s[p]</code>。一棵 n 个叶子的二叉树恰有 <code>2n − 1</code> 个真实节点，每个节点只进出一次，故总代价 <code>O(n)</code>。"),
       P("注意 <code>pushup(p)</code> <b>必须写在两次递归之后</b>：若写在前面，儿子还是初值 0，推出来的祖先全部错误；而初始全 0 的空数列可直接跳过 build。")],
      [P("手算 <code>a = [1, 5, 4, 2, 3]</code>：根 <code>s[1] = 15</code>，左半 <code>[1,3]</code> 得 <code>s[2] = 10</code>，右半 <code>[4,5]</code> 得 <code>s[3] = 5</code>；递归深度 <code>⌈log₂n⌉ + 1</code>，n = 10⁵ 时仅 18 层。")]),
     ("第二步：区间查询的三态切分与每层至多 2 个分支节点",
      [P("询问 <code>[ql, qr]</code> 与当前节点 <code>[l, r]</code> 只有三种关系：<b>完全包含</b>（<code>ql &lt;= l &amp;&amp; r &lt;= qr</code>，整段拿走直接返回）、<b>完全不相交</b>（上层 if 拦住不进入）、<b>部分相交</b>（按 <code>ql &lt;= mid</code> 和 <code>qr &gt; mid</code> 两个独立判断进入左右儿子）。"),
       DIAG("array", cap="n = 5、a = 1 5 4 2 3 建出来的 s[1..9]，以及 query[2,4] 只碰哪三个节点",
            cells=["15", "10", "5", "6", "4", "2", "3", "1", "5"], idx=False,
            hl=[4, 5, 8], marks={8: "p=9", 4: "p=5", 5: "p=6"},
            note="从左到右是 s[1]…s[9]。query[2,4] 只命中三段：p=9 的 [2,2] = 5、p=5 的 [3,3] = 4、"
                 "p=6 的 [4,4] = 2，5 + 4 + 2 = 11；其余六个节点一次都没进。"),
       DIAG("compare", cap="第二个 if 写成 else：跨中线的那一半直接被丢掉",
            left=("if (qr > mid) 写成 else", [
                "query[2,4] 返回 5（正确 11）",
                "[3,3] 与 [4,4] 两块都没被访问",
                "小数据可能蒙对，跨中线必错"]),
            right=("两个互相独立的 if", [
                "query[2,4] 返回 5 + 4 + 2 = 11",
                "ql ≤ mid 与 qr > mid 可以同时成立",
                "写成 else if 同样会漏掉一半"]),
            note="询问区间从 mid 左边伸到右边，就是两个 if 同时成立的标准情形——也正是 else 唯一会漏的那种情形。")],
      [P("验证复杂度：只有包含端点 <code>ql</code> 或 <code>qr</code> 的节点才会“部分相交”继续向下；同一层节点区间互不相交，故每层最多 2 个节点继续分叉，共 <code>⌈log₂n⌉</code> 层，总访问节点数不超过 <code>4⌈log₂n⌉ = O(log n)</code>。")]),
    ],
    [P("于是得到线段树基础定理：<b>建树 <code>O(n)</code>，区间查询命中整段即止，每层至多 2 个部分相交节点，严格 <code>O(log n)</code></b>；换信息只需改 <code>pushup</code> 与 <code>query</code> 的合并规则。")],
    cover="覆盖：build O(n) / query 三态切分 / O(log n) 证明",
    think=[
        ("求区间最大子段和时，一个节点要维护几个量？为什么只存 best 不够，还必须存 sum、"
         "前缀最大值、后缀最大值？",
         "要 4 个量：<code>sum</code>、<code>pre</code>（最大前缀和）、"
         "<code>suf</code>（最大后缀和）、<code>best</code>（最大子段和）。"
         "合并是 <code>sum = L.sum + R.sum</code>、<code>pre = max(L.pre, L.sum + R.pre)</code>、"
         "<code>suf = max(R.suf, R.sum + L.suf)</code>、"
         "<code>best = max(L.best, R.best, L.suf + R.pre)</code>。只存 best 不够，"
         "因为最优段可能<b>跨中线</b>，它等于左后缀加右前缀；而 pre、suf 自己的合并又要用到 sum，"
         "缺一个就还原不出跨中线那项。常见错路是写成 <code>best = max(L.best, R.best)</code>，"
         "全正数时答案偏小；或者把 pre 的初值取成 0 而不是 −∞，题目要求非空子段时会选出空段，"
         "答案偏大。"),
    ],
))

# ================================================================ 主题 2：懒标记与区间修改
SEC.append(INTRO(
    "懒标记（Lazy Tag）：整段修改的按需结算机制",
    what=[
        P("<code>tag[p]</code> 记录节点 <code>p</code> 管辖区间内<b>每个数还欠着的修改量</b>。整段被修改范围完全覆盖时，不再递归到叶子，而是只改节点自己的值并把账记在 <code>tag[p]</code> 上。"),
        P("配套两个短函数：<code>apply(p, l, r, v)</code> 同时更新 <code>s[p]</code> 与 <code>tag[p]</code>；<code>pushdown(p, l, r)</code> 在即将进入儿子前把 <code>tag[p]</code> 分给左右儿子并清零。"),
    ],
    can=[
        L([
            "把区间加/区间赋值/区间取反的修改代价从 <code>O(n)</code> 压到 <code>O(log n)</code>；",
            "与 <code>pushup</code> 反向配合：<code>pushup</code> 是儿子 → 自己，<code>pushdown</code> 是自己 → 儿子；",
            "复合标记（如区间乘 + 区间加）只需规定下传顺序（先乘后加）即可统一维护。",
        ]),
    ],
    frame=[
        C(r'''void apply(int p, int l, int r, long long v) {
    s[p] += v * (r - l + 1);                     // 和增加 v 乘区间长度
    tag[p] += v;                                 // 累加欠账（不能写成 = v）
}

void pushdown(int p, int l, int r) {
    if (!tag[p]) return;                         // 没欠账立刻返回，决定常数
    int mid = (l + r) >> 1;
    apply(p << 1, l, mid, tag[p]);               // 左儿子结账
    apply(p << 1 | 1, mid + 1, r, tag[p]);       // 右儿子结账
    tag[p] = 0;                                  // 账分完后自己清零
}''', "懒标记核心框架（apply + pushdown）"),
        T(["要素", "规则与注意事项"], [
            ["apply 两件事", "同时更新 <code>s[p]</code> 与 <code>tag[p]</code>；漏乘 <code>(r - l + 1)</code> 会把整段当单点。"],
            ["pushdown 时机", "<b>只要准备往儿子走就必须先调</b>：<code>update</code> 递归前、<code>query</code> 递归前各一处，缺一不可。"],
            ["为何只推一层", "按需结算：只结算真正走过的那条 <code>O(log n)</code> 路径，不破坏复杂度。"],
            ["复合标记顺序", "如“区间乘 + 区间加”或“区间赋值 + 区间加”，必须按时间/优先级先乘（或先赋值）后加。"],
        ]),
    ],
    cover="覆盖：懒标记 tag / apply / pushdown 框架与时机",
    think=[
        ("单点修改的题为什么可以把 tag 和 pushdown 整套删掉？如果保留它们，会多出多少无用的操作？",
         "因为 tag 存在的唯一理由是“整段被改、但儿子还没跟着改”。单点修改一路递归到叶子，"
         "路径上每个节点都被真正走过、儿子也都被递归改对了，从来不会留下欠账，所以 tag 恒为 0，"
         "pushdown 的第一行 <code>if (!tag[p]) return;</code> 每次都立刻返回。保留它们不会算错，"
         "只是白花：每次 update / query 在每个非叶节点多一次函数调用加一次判空，深度 18 层，"
         "10⁵ 次操作就是约 1.8×10⁶ 次空调用，还要多占一个 4n 的 tag 数组（10⁵ 时 3.2 MB）。"
         "常见错路是把结论反过来用——“单点修改不用 tag，那区间修改也能删”，那必错；"
         "另一头是把单点修改也写成每次先 pushdown 一遍，纯属浪费，因为根本没有账可结。"),
    ],
))

SEC.append(DERIVE(
    "懒标记如何把区间修改压到 O(log n) 且不丢精度",
    [P("区间加若老老实实改到每个叶子，单次 <code>O(n)</code>，<code>m = 10⁵</code> 时达 <code>10¹⁰</code> 直接 TLE。把加量“记账”在整段被覆盖的节点上，如何保证之后无论怎么查怎么改都不会读到旧值？")],
    [("第一步：整段命中即停手，apply 保证“自己永远是对的”",
      [P("当 <code>ql &lt;= l &amp;&amp; r &lt;= qr</code> 时，调用 <code>apply(p, l, r, v)</code> 同时把 <code>s[p]</code> 加上 <code>v * (r - l + 1)</code> 并累加 <code>tag[p] += v</code>，然后立刻 <code>return</code>。"),
       P("这样一次区间加和查询一样，只会停在 <code>O(log n)</code> 个整段节点上，其祖先在回溯时通过 <code>pushup(p)</code> 重算完毕。此时<b>只有未进入的儿子还停在旧值</b>。")],
      [P("手算验证：根 <code>[1,5]</code> 和为 15（左 <code>[1,3]=10</code>、右 <code>[4,5]=5</code>）。整段加 2 后，<code>s[1]</code> 立即变为 <code>15 + 2×5 = 25</code>，<code>tag[1] = 2</code>，而 <code>s[2]</code> 暂仍为 10。")]),
     ("第二步：进儿子前强制 pushdown，update 与 query 缺一不可",
      [P("“儿子旧了”在什么时候会造成错误？<b>只在我们要往下访问儿子的时候</b>！因此无论是 <code>update</code> 还是 <code>query</code>，只要没被整段出口拦住、准备递归左右儿子，就必须先执行 <code>pushdown(p, l, r)</code>。"),
       DIAG("compare", cap="query 里漏掉 pushdown：样例前两个答案对，第三个从 20 变成 16",
            left=("只在 update 里 pushdown", [
                "前两次查询 11、8 仍然对（那时 tag 恰好是 0）",
                "第三次答案变成 16（正确 20）",
                "少掉的 4 = 根上欠的 +1 × 4 个元素"]),
            right=("update 和 query 都 pushdown", [
                "11、8、20 全部正确",
                "只要准备往儿子走，就先结算",
                "同一段代码，只多一行"]),
            note="样例最后一次是「[1,5] 整段加 1」，账记在根上；查询 [1,4] 不进根结算，就永远读不到这 4。")],
      [P("验证上步例子：对根调用 <code>pushdown(1, 1, 5)</code> 后，左儿子 3 个数各加 2 变为 <code>10 + 6 = 16</code>，右儿子 2 个数各加 2 变为 <code>5 + 4 = 9</code>，<code>tag[1]</code> 清 0，账目完全对齐。")]),
    ],
    [P("于是得到懒标记核心定理：<b><code>apply</code> 守住当前节点准确，<code>pushdown</code> 在递归前一层层按需结账，区间修改与查询均严格 <code>O(log n)</code></b>。")],
    cover="覆盖：懒标记正确性 / 按需下传 / query 防漏 pushdown",
    think=[
        ("把区间和换成区间<b>异或</b>和，tag 还能记成“加 v”吗？如果操作是“区间取反”，"
         "apply 该怎么写？",
         "不能。tag 的语义必须换成“这一段每个数还要异或上 t”——加 v 对异或和没有闭式（加法不分配于"
         "异或），所以“区间加 + 区间异或和”不是写法问题，是根本没有简单的懒标记。"
         "异或标记的 apply 要写 <code>s[p] ^= ((r - l + 1) &amp; 1 ? t : 0)</code>，"
         "因为 t 在这 len 个数里出现 len 次，偶数次自相抵消；同时 <code>tag[p] ^= t</code>，"
         "不是 <code>+= t</code>（异或自逆，两次等于没做）。区间取反是 t = 1 的特例；"
         "若节点存的是“1 的个数”，apply 就直接写 <code>s[p] = (r - l + 1) - s[p]</code>、"
         "<code>tag[p] ^= 1</code>，正是挑战题 P2574 的写法。"
         "最常见的错路是照抄加法的 apply 写成 <code>s[p] ^= v</code>：段长是偶数时这一位本该抵消，"
         "却被留了下来，而小样例的段长常常是奇数，本地根本看不出来。"),
        ("如果同时有“区间加”和“区间赋值”两种标记，一个 tag 够不够？pushdown 里的顺序该怎么定？"
         "（提示：赋值会把之前的加量全部作废）",
         "一个不够，要两个：<b>赋值标记</b>（赋过没有、赋成几）和<b>加量标记</b>。"
         "规则只有一条——赋值会把之前所有的加量作废：打赋值标记时把 add 清 0；打加法标记时，"
         "如果当前有赋值标记就把赋值值 += v，否则 add += v。pushdown 的顺序是<b>先赋值、"
         "后加法</b>，这正是两笔账真正发生的时间顺序；反过来推，等于把后来的加法加在了旧值上。"
         "常见错路是把 setv 和 add 当两个互不干扰的数组各推各的，"
         "于是被赋过值的节点还留着一笔旧加法，越查越偏；另一个错路是 pushdown 里只推了一个、"
         "忘记把父节点的另一个也清掉，同一笔账被结算两次。"),
    ],
))

SEC.append(WALK(
    "例题 · 【模板】线段树 1 · 区间加 + 区间求和",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3372" target="_blank" rel="noopener">洛谷 P3372 【模板】线段树 1</a> <span class="badge diff">普及/提高-</span> —— '
       '维护长度为 <code>n &le; 10⁵</code> 的数列，支持 <code>m &le; 10⁵</code> 次操作：<code>1 x y k</code> 区间 <code>[x, y]</code> 加 <code>k</code>，<code>2 x y</code> 查区间和（保证答案在 64 位整数范围内）。'),
     C(r'''输入：
5 5
1 5 4 2 3
2 2 4
1 2 3 2
2 3 4
1 1 5 1
2 1 4
输出：11 / 8 / 20''', "样例")],
    [("① 区间加 update：整段停手、进儿子先下传、回溯重算",
      [C(r'''void update(int p, int l, int r, int ql, int qr, ll v) {
    if (ql <= l && r <= qr) { apply(p, l, r, v); return; }   // 整段被包住就停手
    pushdown(p, l, r);                                       // 要进儿子了，先结账
    int mid = (l + r) >> 1;
    if (ql <= mid) update(p << 1, l, mid, ql, qr, v);
    if (qr > mid)  update(p << 1 | 1, mid + 1, r, ql, qr, v);
    pushup(p);                                               // 儿子变了，自己重算
}''', "区间加 update"),
       DIAG("flow", cap="update 的三个出口：整段命中就停手，要进儿子就先结账", items=[
           "update(p, l, r, ql, qr, v) 从根 [1,5] 开始往下走",
           {"q": "ql ≤ l 且 r ≤ qr（当前这段整个被包住）？",
            "yes": "apply(p,l,r,v)：s[p] += v × (r−l+1); tag[p] += v; return —— 不再往下",
            "no": "继续：这一段只有一部分落在修改范围里"},
           {"c": "pushdown(p, l, r);",
            "t": "★ 准备进儿子，先把父节点欠的账分给两个儿子，再把 tag[p] 清零"},
           {"q": "ql ≤ mid ？   /   qr > mid ？",
            "yes": "两个独立判断，可以同时成立：左儿子进一次、右儿子进一次",
            "no": "这一边与修改范围不相交，跳过"},
           {"c": "pushup(p);", "t": "两个儿子都改完了，重算 s[p]；漏掉它，祖先全部停在旧值"},
       ])],
      [P("<code>pushdown</code> 必须在两次递归<b>之前</b>，否则儿子算完才结账等于没结；回溯末尾的 <code>pushup(p)</code> 不能漏，否则祖先全部停在旧值。")]),
     ("② 区间查 query：最容易漏的一行是 pushdown",
      [C(r'''ll query(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return s[p];                     // 整段都要，直接返回
    pushdown(p, l, r);                                       // 漏掉这一行，样例第三问变 16
    int mid = (l + r) >> 1;
    ll res = 0;
    if (ql <= mid) res += query(p << 1, l, mid, ql, qr);
    if (qr > mid)  res += query(p << 1 | 1, mid + 1, r, ql, qr);
    return res;
}''', "区间查 query")],
      [P("前两次查询时根上 tag 恰好为 0，漏掉 <code>pushdown</code> 样例前两问仍对、第三问才暴露；两个 <code>if</code> 必须独立，写成 <code>else if</code> 跨中线直接漏一半。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

const int N = 100005;
int n, m;
ll a[N], s[N << 2], tag[N << 2];       // s：区间和；tag：还没下推的加量

void pushup(int p) { s[p] = s[p << 1] + s[p << 1 | 1]; }

void build(int p, int l, int r) {
    if (l == r) { s[p] = a[l]; return; }        // 叶子
    int mid = (l + r) >> 1;
    build(p << 1, l, mid);
    build(p << 1 | 1, mid + 1, r);
    pushup(p);
}

void apply(int p, int l, int r, ll v) {         // 给整段 [l,r] 加 v
    s[p] += v * (r - l + 1);                    // 和增加 v 乘元素个数
    tag[p] += v;                                // 记账，等以后要用儿子时再结
}

void pushdown(int p, int l, int r) {            // 把欠账分给两个儿子
    if (!tag[p]) return;                        // 没欠账，省掉一切
    int mid = (l + r) >> 1;
    apply(p << 1, l, mid, tag[p]);
    apply(p << 1 | 1, mid + 1, r, tag[p]);
    tag[p] = 0;                                 // 账已分完，自己清零
}

void update(int p, int l, int r, int ql, int qr, ll v) {
    if (ql <= l && r <= qr) { apply(p, l, r, v); return; }   // 整段被包住就停手
    pushdown(p, l, r);                          // 要进儿子了，先结账
    int mid = (l + r) >> 1;
    if (ql <= mid) update(p << 1, l, mid, ql, qr, v);
    if (qr > mid)  update(p << 1 | 1, mid + 1, r, ql, qr, v);
    pushup(p);                                  // 儿子变了，自己重算
}

ll query(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return s[p];        // 整段都要，直接返回
    pushdown(p, l, r);                          // 漏掉这一行，样例就会错
    int mid = (l + r) >> 1;
    ll res = 0;
    if (ql <= mid) res += query(p << 1, l, mid, ql, qr);
    if (qr > mid)  res += query(p << 1 | 1, mid + 1, r, ql, qr);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    build(1, 1, n);

    while (m--) {
        int op, x, y;
        ll k;
        cin >> op >> x >> y;
        if (op == 1) { cin >> k; update(1, 1, n, x, y, k); }
        else cout << query(1, 1, n, x, y) << "\n";
    }
    return 0;
}''', "洛谷 P3372 完整代码（C++17）")],
      [P("<b>必须全开 long long</b>：<code>n = 10⁵</code>、单数 <code>10⁹</code> 时区间和可达 <code>10¹⁴</code>；样例手推：<code>[2,4]</code> 为 11，<code>[2,3]+2</code> 后 <code>[3,4]</code> 为 8，<code>[1,5]+1</code> 后 <code>[1,4]</code> 为 20。")]),
    ],
    [P("<b>竞赛用法</b>：区间修改 + 区间查询的标准底座，总复杂度 <code>O((n + m) log n)</code>，空间 <code>4n</code>。n = 10⁵ 时树高 18 层、单次访问约 40~56 个节点，1 秒内稳过。"),
     P("<b>高频坑</b>：query 漏 pushdown、apply 漏乘 <code>(r - l + 1)</code>、<code>tag[p]</code> 错写成 <code>= v</code>、数组只开 <code>2n</code>、未开 <code>long long</code>。")],
    cover="覆盖：洛谷 P3372 / 线段树区间加 + 区间求和",
    tags=["模型：线段树 + 懒标记", "O((n+m) log n)", "坑：query 忘记 pushdown"],
    think=[
        ("n = 10⁶ 时 4n 个 long long 要多少内存？如果内存限制 256 MB，还能开几棵树？"
         "这时该怎么压空间？",
         "4n = 4×10⁶ 个 long long，每个 8 字节，<b>一棵树 32 MB</b>；带 tag 就是两倍，64 MB。"
         "256 MB 下：只放 s 能放 8 棵，s 和 tag 一起只能放 4 棵。压空间有三条路：① 别用堆式编号，"
         "改成 build 时按访问顺序发新编号，真实节点只有 2n−1 个，"
         "数组开 2n 直接省一半（迭代 zkw 写法也是 2n）；② 数值装得下就用 int，"
         "再省一半（4n×4B = 16 MB）；③ 只有单点修改的题把 tag 整个删掉。"
         "常见错路是听说“线段树必须开 4n”就照抄到底，"
         "然后 n = 10⁶ 时三棵树直接 MLE——4n 是堆式编号的上界，不是节点数的下界。"),
    ],
))

# ================================================================ 主题 3：换信息与单点修改精简版
SEC.append(INTRO(
    "线段树换信息：只改 pushup、query 中性元与 tag 语义",
    what=[
        P("线段树的区间二分与堆式编号完全独立于维护的信息种类。把“区间和”换成最值、gcd、区间取反或最大子段和时，骨架不动，只改三处：<b><code>pushup</code> 合并式</b>、<b><code>query</code> 拼装与中性元</b>、<b><code>apply / tag</code> 语义</b>。"),
    ],
    can=[
        L([
            "只有<b>单点修改</b>时一路递归到叶子，不存在未结算整段，<code>tag</code> 与 <code>pushdown</code> 整套删除，代码更短常数更小；",
            "同一套骨架稍作延伸即得后续三大进阶：<b>权值线段树</b>（下标换成值域）、<b>动态开点</b>（只建访问路径）、<b>线段树合并</b>（第 100 节）。",
        ]),
    ],
    frame=[
        C(r'''// ① 合并：pushup
s[p]  = s[p << 1] + s[p << 1 | 1];          // 和
mx[p] = max(mx[p << 1], mx[p << 1 | 1]);    // 最值
g[p]  = __gcd(g[p << 1], g[p << 1 | 1]);    // gcd

// ② 查询：中性元与合并
res = 0;   res += query(...);               // 和（gcd/按位或初值也为 0）
res = NEG; res = max(res, query(...));      // 最值（NEG = -(1LL << 60)）

// ③ 区间修改：apply 与 tag
s[p] += v * (r - l + 1); tag[p] += v;       // 区间加
s[p] = v * (r - l + 1);  tag[p] = v;        // 区间赋值
s[p] = (r - l + 1) - s[p]; tag[p] ^= 1;     // 区间取反（节点存 1 的个数）''', "换信息只需改这三处"),
        T(["题目要什么", "pushup 写法", "query 的合并", "tag 含义"], [
            ["区间加 + 区间和", "s = L + R", "res += ...", "加量 v"],
            ["区间加 + 区间最值", "mx = max(L, R)", "res = max(...)", "加量 v"],
            ["区间赋值 + 区间和", "s = L + R", "res += ...", "赋值成 v"],
            ["区间取反 + 区间和", "s = L + R", "res += ...", "翻转次数（奇偶）"],
            ["区间最大子段和", "sum / pre / suf / best 四量合并", "四量合并", "加量 v（best 也加 len·v）"],
        ]),
    ],
    cover="覆盖：换信息三处改动 / 单点无 tag 精简 / 变体速查表",
))

SEC.append(WALK(
    "用法 · 换信息：区间最大值，单点改 + 区间查",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1198" target="_blank" rel="noopener">洛谷 P1198 最大数</a> <span class="badge diff">普及/提高-</span> —— '
       '支持 <code>M &le; 2×10⁵</code> 次“末尾插入单点”与“查询末尾 L 个数最大值”；下面以通用的“单点赋值 <code>1 pos v</code> + 区间最大值 <code>2 l r</code>”落地演示，无区间修改故省去全部懒标记。'),
     C(r'''输入：
6
3 1 4 1 5 9
3
2 2 4
1 3 8
2 2 4
输出：4 / 8''', "样例")],
    [("① pushup 换 max 与无 tag 单点修改 modify",
      [C(r'''void pushup(int p) { mx[p] = max(mx[p << 1], mx[p << 1 | 1]); }   // 只换这一句

void modify(int p, int l, int r, int pos, ll v) {                 // 单点赋值，无需 tag
    if (l == r) { mx[p] = v; return; }
    int mid = (l + r) >> 1;
    if (pos <= mid) modify(p << 1, l, mid, pos, v);
    else            modify(p << 1 | 1, mid + 1, r, pos, v);
    pushup(p);
}''', "pushup 与单点修改")],
      [P("单点修改每条边都走到叶子，不会产生未结算的整段，删除 <code>tag / pushdown</code> 既减代码量又省常数。")]),
     ("② queryMax：合并方式与 −∞ 中性元",
      [C(r'''const ll NEG = -(1LL << 60);           // 最值查询的中性元：比任何答案都小

ll queryMax(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return mx[p];
    int mid = (l + r) >> 1;
    ll res = NEG;
    if (ql <= mid) res = max(res, queryMax(p << 1, l, mid, ql, qr));
    if (qr > mid)  res = max(res, queryMax(p << 1 | 1, mid + 1, r, ql, qr));
    return res;
}''', "区间最大值查询")],
      [P("初值必须是 <code>−∞</code> 而非 <code>0</code>：只要数列允许负数，<code>max(0, ...)</code> 就会把负答案吞掉；同理求 gcd 初值为 <code>0</code>。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

const int N = 100005;
const ll NEG = -(1LL << 60);           // 最值查询的中性元：比任何答案都小
ll mx[N << 2];

void pushup(int p) { mx[p] = max(mx[p << 1], mx[p << 1 | 1]); }   // 只换这一句

void modify(int p, int l, int r, int pos, ll v) {                 // 单点赋值
    if (l == r) { mx[p] = v; return; }
    int mid = (l + r) >> 1;
    if (pos <= mid) modify(p << 1, l, mid, pos, v);
    else            modify(p << 1 | 1, mid + 1, r, pos, v);
    pushup(p);                        // 儿子变了，自己跟着变
}

ll queryMax(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return mx[p];
    int mid = (l + r) >> 1;
    ll res = NEG;
    if (ql <= mid) res = max(res, queryMax(p << 1, l, mid, ql, qr));
    if (qr > mid)  res = max(res, queryMax(p << 1 | 1, mid + 1, r, ql, qr));
    return res;
}

int n, q;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    for (int i = 1; i <= n; ++i) {        // 逐个位置建树：不用 build 也能建
        ll x; cin >> x;
        modify(1, 1, n, i, x);
    }
    cin >> q;
    while (q--) {
        int op, x; ll y;
        cin >> op >> x >> y;
        if (op == 1) modify(1, 1, n, x, y);                    // 把 a[x] 改成 y
        else         cout << queryMax(1, 1, n, x, (int)y) << "\n";   // 问 [x, y] 的最大值
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单次修改与查询均为 <code>O(log n)</code>，空间 <code>4n</code>；若数据规模冲到 <code>10⁶</code> 且时限 0.5 秒，可再改用非递归 zkw 线段树压常数。")]),
    ],
    [P("<b>竞赛用法</b>：单点改 + 区间不可减信息查询（最值、gcd、最大子段和）一律删去 tag 轻装上阵；若再扩展到值域维度，就是第 100 节的权值线段树与动态开点。"),
     L(["求最值时 <code>res</code> 初值取 0，遇到全负区间必 WA；",
        "只改了 <code>pushup</code> 却忘了把 <code>query</code> 的 <code>res +=</code> 改成 <code>max</code>；",
        "数组按 <code>2n</code> 开在 <code>n = 6</code> 就会跳号越界。"])],
    cover="覆盖：洛谷 P1198 / 区间最大值与单点无 tag 写法",
    tags=["模型：线段树换信息", "O(log n) 单次", "坑：res 初值取 −∞"],
))

# ================================================================ 易错、复现、数学补给、自测与挑战
SEC.append(WARN("这一节的 7 个坑，按症状记", [
    "数组按 n 或 2n 开：n = 6 时最大编号已是 13，n = 10⁵ 时是 262141 → <b>RE</b>（越界写坏别的变量）"
    " 或随机 <b>WA</b>。一律开 4n，别算。",
    "只在 update 里 pushdown，query 里忘了 → <b>WA</b>。症状：先加后查的数据全错，"
    "而这题样例最后一个答案会从 20 变成 16。",
    "update 里把 <code>if (qr &gt; mid)</code> 写成 <code>else</code>：询问区间跨中线时只进了一边 → <b>WA</b>，"
    "小数据可能蒙对。",
    "apply 里写成 <code>s[p] += v</code>，漏了乘 (r−l+1)：把“整段”当成“一个数” → <b>WA</b>，"
    "区间越长错得越多。",
    "把 <code>p &lt;&lt; 1 | 1</code> 写成 <code>p &lt;&lt; 1 + 1</code>：因为 + 优先级高于 &lt;&lt;，"
    "它等于 p&lt;&lt;2，跑到完全不相干的节点 → <b>WA</b> 或 <b>RE</b>。",
    "s 用 int：区间和到 10¹⁴ → 溢出成负数 → <b>WA</b>，样例全过（数太小）。",
    "多组数据不清 tag 和 s → 第二组开始全错 → <b>WA</b>。memset 两个数组，或者把 4n 个位置清 0。",
]))

SEC.append(REPRO("关掉页面，把 P3372 的六个函数（pushup / build / apply / pushdown / update / query）默写一遍，"
                "提交确认样例输出 11、8、20。",
                "改一改①：删掉 <code>query</code> 里那一行 <code>pushdown(p, l, r)</code>，再跑样例。"
                "前两个答案仍是 11 和 8，第三个会变成 <b>16</b>（正确是 20）——少掉的 4 正是节点 1 欠下的账。",
                "改一改②：把 <code>s</code> 改成 <code>int</code>，自己造一组“n = 10、每个数 10⁹、全区间求和”的数据，"
                "看输出为什么是负数。",
                "改一改③：把 <code>query</code> 里第二个 <code>if (qr &gt; mid)</code> 改成 <code>else</code>，"
                "查询 [2, 4] 会返回 <b>5</b>（正确是 11）：跨中线的右半边 [3,3]、[4,4] 全被跳过了。"))

M = MATH("4n 是怎么来的，O(log n) 又是怎么来的", [
    P("<b>先数节点。</b>n 个叶子，每个内部节点恰好有两个儿子，所以内部节点 n−1 个，整棵树 2n−1 个节点。"
      "如果按“节点个数”开数组，2n 就够。"),
    P("<b>但堆式编号会跳号。</b>编号是 2p、2p+1，当 n 不是 2 的幂时最后一层不满，"
      "空出来的位置仍然占着编号。实测最大编号："),
    T(["n", "最大编号", "2n", "4n"], [
        ["6", "13", "12（不够）", "24"],
        ["10", "25", "20（不够）", "40"],
        ["100", "253", "200（不够）", "400"],
        ["100000", "262141", "200000（不够）", "400000"],
    ]),
    P("<b>上界证明。</b>设 2^(k−1) &lt; n ≤ 2^k，则树高最多 k+1 层，编号最大不超过 2^(k+1)−1。"
      "又因为 n &gt; 2^(k−1)，所以 2^(k+1) = 4·2^(k−1) &lt; 4n。"
      "即<b>最大编号一定小于 4n</b>，这就是所有人写 <code>N &lt;&lt; 2</code> 的原因。"),
    P("<b>再算高度。</b>每递归一层，区间长度至少减半，所以层数 = ⌈log₂n⌉ + 1。"
      "n = 10⁵ 时 ⌈log₂10⁵⌉ = 17，共 18 层。递归深度 18，爆栈是不可能的事。"),
    P("<b>最后算查询为什么是 O(log n)。</b>关键观察：<b>同一层里，最多只有 2 个节点是“部分相交”的</b>。"
      "因为部分相交意味着节点区间里有询问区间的端点 ql 或 qr；而同一层的节点区间互不相交，"
      "所以含 ql 的最多一个，含 qr 的最多一个，合起来最多两个。"
      "每层 2 个、共 log n 层，于是访问节点数不超过 4⌈log₂n⌉。"),
    P("实测对得上：n = 10⁵ 时单点查询访问 17 个节点（正好等于高度），"
      "随机区间平均 43 个、最坏 56 个，而理论上界 4×17 = 68。"
      "m = 10⁵ 次操作因此只有几百万次节点访问，1 秒的时限绰绰有余。"),
])

CHECK = [
    "能默写 build / pushup / update / query / pushdown 五个函数，并说出每个的递归出口。",
    "能画出 n = 5 的线段树，写出每个节点管辖的区间和编号。",
    "能解释为什么数组要开 4n，并说出 n = 6 时最大编号是 13。",
    "能说清 pushdown 必须在哪两个地方调用，以及漏掉 query 里的那次会错成什么样。",
    "能解释“每层最多 2 个部分相交节点”，从而说明区间查询是 O(log n)。",
    "能把区间和改成区间最大值，指出要改的三处。",
]

CH2 = CH(
    "XOR 的艺术", "P2574", "普及+/提高", "https://www.luogu.com.cn/problem/P2574",
    [P("有一个长度为 n 的伤害串，只含字符 <code>0</code> 和 <code>1</code>，下标从 1 开始。"
       "给定区间 [l, r]，这段区间的伤害定义为其中字符 <code>1</code> 的个数。"),
     P("有 m 次操作，每次给出 op、l、r：<b>op = 0</b> 表示把 [l, r] 里的 <code>0</code> 全变成 <code>1</code>、"
       "<code>1</code> 全变成 <code>0</code>；<b>op = 1</b> 表示询问 [l, r] 里 <code>1</code> 的个数。"),
     P("输入格式：第一行两个整数 n、m（2 ≤ n, m ≤ 2×10⁵）；第二行一个长度为 n 的 01 串；"
       "接下来 m 行，每行三个整数 op、l、r（0 ≤ op ≤ 1，1 ≤ l ≤ r ≤ n）。"),
     P("输出格式：对每个 op = 1 的操作，输出一行一个整数。"),
     P("<b>样例输入</b><br><code>10 6<br>1011101001<br>0 2 4<br>1 1 5<br>0 3 7<br>1 1 10<br>0 1 4<br>1 2 6</code><br>"
       "<b>样例输出</b><br><code>3<br>6<br>1</code><br>"
       "样例解释：第一次翻 [2,4] 后串变成 1100101001，查询 [1,5] 得 3；翻 [3,7] 后变成 1111010001，"
       "查询 [1,10] 得 6；再翻 [1,4] 后变成 0000010001，查询 [2,6] 得 1。")],
    hint=["n、m 都到 2×10⁵。老老实实把 [l, r] 一个字符一个字符翻是 O(nm) = 4×10¹⁰，先想清楚暴力死在哪。",
          "线段树每个节点存「这一段里 1 的个数」。整段取反之后，这个数会变成什么？"
          "只需要长度就能算出来——这就是 apply 的全部内容。",
          "取反标记不必记「翻了几次」，只记<b>奇偶</b>：翻两次等于没翻。所以 tag 用一个 bool，下推时异或。"],
    idea=["<b>① 暴力为什么不行。</b>一次区间取反是 O(n)，m = 2×10⁵ 时 4×10¹⁰ 次操作。"
          "要支持「区间改 + 区间问」，就是线段树 + 懒标记的场合。",
          "<b>② 节点存什么。</b>sum[p] = 这一段里 '1' 的个数。它可合并（左 + 右），所以 pushup 还是加法，一个字都不用改。",
          "<b>③ 整段取反怎么改。</b>取反后 1 的个数 = 总长度 − 原来的个数，即 "
          "<code>sum[p] = (r − l + 1) − sum[p]</code>；同时把标记翻一下：<code>tag[p] ^= 1</code>。"
          "两件事必须一起做——少了第一件，节点自己的值就不对；少了第二件，儿子永远不知道要翻。",
          "<b>④ 为什么标记能只记奇偶。</b>取反是自逆运算：翻两次等于没翻。"
          "所以「欠了几次」只需要一个 bit，下推时用异或，而不是加法。",
          "<b>⑤ pushdown 的时机没有变。</b>只要准备往儿子走，就先结算：update 递归前、query 递归前各一次，"
          "漏掉 query 里那次，查询就会读到没翻过的儿子。",
          "<b>⑥ 复杂度。</b>O((n + m) log n) ≈ 2×10⁵ × 18 ≈ 3.6×10⁶ 次节点访问，1 秒内几百万次，稳过。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 200005;
int n, m;
int s[N << 2];                 // s[p]：这一段里 '1' 的个数
bool tag[N << 2];              // tag[p]：这一段整体还要翻转几次（奇偶）
int a[N];

void build(int p, int l, int r) {
    if (l == r) { s[p] = a[l]; return; }
    int mid = (l + r) >> 1;
    build(p << 1, l, mid);
    build(p << 1 | 1, mid + 1, r);
    s[p] = s[p << 1] + s[p << 1 | 1];
}

void apply(int p, int l, int r) {   // 整段翻转：1 的个数变成补集
    s[p] = (r - l + 1) - s[p];
    tag[p] ^= 1;                    // 翻转两次等于没翻，所以用异或
}

void pushdown(int p, int l, int r) {
    if (!tag[p]) return;
    int mid = (l + r) >> 1;
    apply(p << 1, l, mid);
    apply(p << 1 | 1, mid + 1, r);
    tag[p] = 0;
}

void update(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) { apply(p, l, r); return; }
    pushdown(p, l, r);
    int mid = (l + r) >> 1;
    if (ql <= mid) update(p << 1, l, mid, ql, qr);
    if (qr > mid)  update(p << 1 | 1, mid + 1, r, ql, qr);
    s[p] = s[p << 1] + s[p << 1 | 1];
}

int query(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return s[p];
    pushdown(p, l, r);
    int mid = (l + r) >> 1, res = 0;
    if (ql <= mid) res += query(p << 1, l, mid, ql, qr);
    if (qr > mid)  res += query(p << 1 | 1, mid + 1, r, ql, qr);
    return res;
}

int main() {
    scanf("%d%d", &n, &m);
    char ch[N];
    scanf("%s", ch + 1);
    for (int i = 1; i <= n; ++i) a[i] = ch[i] - '0';
    build(1, 1, n);

    while (m--) {
        int op, l, r;
        scanf("%d%d%d", &op, &l, &r);
        if (op == 0) update(1, 1, n, l, r);
        else printf("%d\n", query(1, 1, n, l, r));
    }
    return 0;
}''',
    explain=[
        ("s[p] = (r - l + 1) - s[p];",
         "整段取反：1 变 0、0 变 1，所以新的 1 的个数 = 总长度 − 原来的个数。写成 <code>+=</code> 就完全不是取反了。"),
        ("tag[p] ^= 1;",
         "取反是自逆运算，翻两次等于没翻，所以标记按位异或维护奇偶；写成 <code>+= 1</code> 时翻两次会留下 2，"
         "下推时会白翻一轮。"),
        ("if (!tag[p]) return;", "没有欠账立刻返回。绝大多数调用 tag 是 0，这一行决定了常数。"),
        ("update 与 query 里各有一句 pushdown(p, l, r);",
         "只要准备往儿子走就先结算。只写 update 那一处，查询会读到还没翻的儿子——这是本节最容易漏的一行。"),
        ("s[p] = s[p << 1] + s[p << 1 | 1];",
         "取反不改变「可合并」这件事，所以 pushup 仍然是加法。换别的信息才需要改这一行。"),
        ("scanf(\"%s\", ch + 1);",
         "整个 01 串一次读进数组，下标从 1 开始，和题目一致；再拆成 a[i] = ch[i] − '0' 建树。"),
    ],
    pitfalls=["apply 里写成 <code>s[p] += (r - l + 1)</code>：取反不是加法，区间一长答案就飞。",
              "tag 用 <code>+= v</code> 而不是 <code>^= 1</code>：翻两次标记变成 2，逻辑上等于没翻，但代码里通常会误判成「还要翻」→ WA。",
              "只在 update 里 pushdown，query 里忘了：查询结果漏掉祖先欠下的翻转。",
              "数组开成 <code>N</code>：n = 2×10⁵ 时最大节点编号接近 5.2×10⁵，必须开 4n。"],
    sample="输入：\n10 6\n1011101001\n0 2 4\n1 1 5\n0 3 7\n1 1 10\n0 1 4\n1 2 6\n输出：\n3\n6\n1",
)

CH = CH(
    "最大数", "P1198", "普及/提高-", "https://www.luogu.com.cn/problem/P1198",
    [P("维护一个数列，初始为空，需要支持 m 次操作："),
     P("<b>A n</b>：把 n 加上 t 之后对固定常数 D 取模（t 是最近一次询问的答案，若还没问过则 t = 0），"
       "把结果追加到数列末尾。<b>Q L</b>：询问当前数列中<b>最后 L 个数</b>的最大值，输出它，并把它作为新的 t。"),
     P("输入格式：第一行两个整数 m、D；接下来 m 行，每行一个字符（A 或 Q）和一个整数。<br>"
       "输出格式：对每个 Q 操作，输出一行一个整数。"),
     P("数据范围：1 ≤ m ≤ 2×10⁵，1 ≤ D ≤ 2×10⁹，保证 L 不超过当前数列长度；每次给出的整数在 64 位整数范围内，可能为负。")],
    hint=["插入只会发生在末尾，位置一旦确定就再也不会变——所以“最后 L 个”永远是数组里连续的一段。",
          "既然最多插入 m 次，那位置最多只有 m 个。能不能先开一棵长度为 m 的空树，边插边改？",
          "这题只需要两个操作：单点赋值、区间最大值。想想为什么一个 tag 都不需要。"],
    idea=["<b>离线看出上界。</b>共 m 次操作，每次最多插入一个数，所以数列长度永远 ≤ m。"
          "于是可以直接建一棵管 [1, m] 的线段树，初始全是 0，等着被填。",
          "<b>在线维护。</b>用 <code>tail</code> 记当前长度。<b>A n</b>：<code>++tail</code>，"
          "把 <code>((n + t) % D + D) % D</code> 单点赋值到 <code>tail</code> 位置；"
          "<b>Q L</b>：查询 <code>[tail − L + 1, tail]</code> 的最大值，更新 <code>t</code> 并输出。",
          "<b>为什么正确。</b>插入位置的顺序就是数列顺序；已经插入的部分之后不再改动，"
          "而询问的区间一定落在 <code>[1, tail]</code> 内，全是已插入的有效值，树里的 0 初值永远不会被问到。",
          "<b>为什么不需要 tag。</b>修改是单点的，一路递归到叶子，中间没有任何“整段还没结算”的状态。"
          "把 pushdown 和 tag 全删掉，代码更短也更快。",
          "<b>易错的数值细节。</b><code>n + t</code> 可能超过 int（D 到 2×10⁹），全部用 long long；"
          "取模后可能为负，要 <code>((n + t) % D + D) % D</code> 才能落回 [0, D)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

const int N = 200005;
int cap;                              // 树的长度 = 操作总数（最多插入这么多次）
ll D, mx[N << 2];                     // 插入值都落在 [0, D)，所以 0 是安全的初值

void modify(int p, int l, int r, int pos, ll v) {        // 单点赋值
    if (l == r) { mx[p] = v; return; }
    int mid = (l + r) >> 1;
    if (pos <= mid) modify(p << 1, l, mid, pos, v);
    else            modify(p << 1 | 1, mid + 1, r, pos, v);
    mx[p] = max(mx[p << 1], mx[p << 1 | 1]);             // 儿子变了，自己跟着变
}

ll queryMax(int p, int l, int r, int ql, int qr) {
    if (ql <= l && r <= qr) return mx[p];                // 整段被包住
    int mid = (l + r) >> 1;
    ll res = 0;                                          // 非负数，用 0 当"没有"
    if (ql <= mid) res = max(res, queryMax(p << 1, l, mid, ql, qr));
    if (qr > mid)  res = max(res, queryMax(p << 1 | 1, mid + 1, r, ql, qr));
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int m;
    cin >> m >> D;
    cap = m;                                         // 最多插 m 次，树不用更长
    int tail = 0;                                    // 当前数列长度
    ll t = 0;

    while (m--) {
        char op;
        ll n;
        cin >> op >> n;
        if (op == 'A') {
            ll v = ((n + t) % D + D) % D;             // 先加 t，再取模，负数也落进 [0,D)
            modify(1, 1, cap, ++tail, v);             // 追加到最后一个位置
        } else {
            int L = (int)n;
            t = queryMax(1, 1, cap, tail - L + 1, tail);   // 最后 L 个
            cout << t << "\n";
        }
    }
    return 0;
}''',
    explain=[
        ("cap = m", "把操作总数存下来当树的长度。后面 <code>while (m--)</code> 会把 m 用掉，所以必须提前保存。"),
        ("mx[N << 2]", "N = 2×10⁵，4N = 8×10⁵ 个 long long，约 6.4 MB，安全。"),
        ("((n + t) % D + D) % D", "C++ 的 % 对负数取模结果仍为负，加一个 D 再取模才能保证落在 [0, D)。"),
        ("modify(1, 1, cap, ++tail, v)", "先 ++tail 再传，参数求值顺序在这里无歧义（只有一个自增）。"),
        ("mx[p] = max(mx[p << 1], mx[p << 1 | 1])", "pushup 直接写在 modify 末尾，省一个函数调用。换信息只改这一句。"),
        ("queryMax(1, 1, cap, tail - L + 1, tail)", "末尾 L 个 = 区间 [tail−L+1, tail]。保证 L ≤ tail，所以不会越界。"),
        ("ll res = 0", "所有插入值都 ≥ 0，用 0 当“没有”是安全的；若允许负数，必须用 −∞ 起头。"),
    ],
    pitfalls=["漏掉 <code>cap = m</code>，直接拿被 <code>while (m--)</code> 消耗掉的 m 当右端点 → 树的范围变成 0，"
              "行为完全错乱。",
              "取模写成 <code>(n + t) % D</code>：n 可能为负，结果也为负，插进去的值破坏“非负”前提 → WA。",
              "Q 操作只 <code>cout</code> 忘了把答案写回 <code>t</code>：之后的每个 A 都少加了上一次的答案 → 从第二个 A 起全错。",
              "把查询区间写成 <code>[tail − L, tail]</code>：多算了前一个数，答案偏大。",
              "数组开成 <code>mx[N]</code> 而不是 <code>mx[N &lt;&lt; 2]</code>：堆式编号最大到 4m 附近 → 越界 → RE。"],
)

LESSONS = [LESSON(
    96, "线段树",
    "把区间二分到底，每个节点维护自己那一段的信息：build 自底向上，query 命中整段就返回，"
    "区间修改靠懒标记停在整段上、要进儿子时才 pushdown。一份代码，换掉 pushup 和合并方式就能做和、最值、最大子段和。",
    80, ["线段树", "懒标记", "区间合并"], "提高",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》0x43 线段树（懒标记、标记下传顺序）",
          "《算法竞赛试炼场：洛谷300题精析》线段树专题",
          "洛谷 P3372、P1198 题解区的高赞实现"],
)]
