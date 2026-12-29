# -*- coding: utf-8 -*-
"""第 95 节 · 树状数组"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P("前缀和的硬伤在于改一个数后面全部作废（重建 O(n)）。树状数组按二进制位分段压缩前缀，"
             "仅用 <b>12 行代码</b>即可让单点修改与前缀查询双双达到 <code>O(log n)</code>。"
             "本节按三组主题闭环：<b>① lowbit 与基础树状数组（单点改 + 区间和）</b> → <b>② 差分树状数组（区间加 + 单点查）</b>"
             " → <b>③ 值域树状数组（逆序对）与树状数组上二分（第 k 小）</b>。"))

SEC.append(Q("树状数组的全部秘密在一句话里：<b>t[i] 管辖的区间长度恰好是 lowbit(i)</b>。"
             "换一种下标与存储含义，同一份 12 行代码即可覆盖四种高频竞赛模型。"))

SEC.append(T(["操作", "朴素数组", "前缀和", "树状数组"], [
    ["单点修改 a[i] += v", "O(1)", "O(n) 重建", "O(log n)"],
    ["前缀和 a[1..i]", "O(n)", "O(1)", "O(log n)"],
    ["区间和 a[l..r]", "O(n)", "O(1)", "O(log n)"],
    ["区间加 + 单点查", "O(n)", "O(n)", "O(log n)（差分）"],
    ["区间最大值", "O(n)", "不支持", "不支持"],
    ["代码量", "3 行", "5 行", "12 行"],
]))

# ================================================================ 主题 1：lowbit 与基础树状数组
SEC.append(INTRO(
    "树状数组（Fenwick Tree）与 lowbit：12 行实现动态前缀和",
    what=[P("记 <code>lowbit(x) = x &amp; -x</code>（取出 <code>x</code> 二进制最低位 <code>1</code> 的权值）。"
            "树状数组用静态全局数组 <code>t[1..n]</code> 维护区间段，其中 <code>t[i]</code> 存 <code>a[i - lowbit(i) + 1 .. i]</code> 的和，下标必须从 <code>1</code> 开始。")],
    can=[L([
        "<code>O(log n)</code> 单点加 <code>add(i, v)</code> 与前缀和 <code>sum(i)</code>，区间和即 <code>sum(r) - sum(l - 1)</code>；",
        "支持所有<b>可差分（有逆运算）</b>的结合运算，如加法、异或、模意义乘法；不支持无逆运算的区间最值；",
        "无递归、代码仅 12 行，常数远小于线段树（<code>n = 5×10⁵</code> 单次最多 19 次加法）。",
    ])],
    frame=[
        C("int lowbit(int x) { return x & -x; }\n"
          "void add(int i, long long v) {\n"
          "    for (; i <= n; i += lowbit(i)) t[i] += v;   // 往右上跳：改所有管辖 i 的节点\n"
          "}\n"
          "long long sum(int i) {\n"
          "    long long s = 0;\n"
          "    for (; i > 0; i -= lowbit(i)) s += t[i];    // 往左上跳：拼出 [1..i]\n"
          "    return s;\n"
          "}", "树状数组 12 行核心框架"),
        T(["要素", "含义与避坑要求"], [
            ["lowbit(x) = x & -x", "2 的幂返回自身，奇数返回 1；x = 0 时返回 0 会死循环（下标必须 1-based）"],
            ["add(i, v) 方向", "i += lowbit(i) 向上爬到 <= n；建树可做 n 次 add（O(n log n)）或线性推 t[i+lowbit(i)]+=t[i]"],
            ["sum(i) 方向", "i -= lowbit(i) 向左上跳到 > 0；区间和 [l, r] 写 sum(r) - sum(l - 1)"],
            ["数组类型与位置", "t[N] 放全局自动清零且不占栈；大数值累加统一用 long long"],
        ]),
        DIAG("rangebars",
             cap="t[i] 到底管哪一段：下标 i 往左数 lowbit(i) 个，就是它覆盖的区间",
             n=8,
             items=[("t[1]", 1, 1, "a1"), ("t[2]", 1, 2, "a1..a2"), ("t[3]", 3, 3, "a3"),
                    ("t[4]", 1, 4, "a1..a4"), ("t[5]", 5, 5, "a5"), ("t[6]", 5, 6, "a5..a6"),
                    ("t[7]", 7, 7, "a7"), ("t[8]", 1, 8, "a1..a8")],
             note="t[6] 管 a5..a6（长 2），t[8] 管 a1..a8（长 8）；sum(i) 沿 i -= lowbit(i) 最多跳 log n 次拼完前缀。"),
        DIAG("array", cap="a = 3 1 4 1 5 9 2 6 时 t[1..8] 的真实取值",
             cells=["3", "4", "4", "9", "5", "14", "2", "31"],
             idx=False, hl=[3, 5], marks={5: "t[6] ①", 3: "t[4] ②"},
             note="sum(6) 只拼两段：① t[6] = a[5..6] = 14，② t[4] = a[1..4] = 9，合计 23，其余 6 格全未碰。"),
    ],
    cover="覆盖：lowbit / t[i] 管辖区间 / add 与 sum 框架",
))

SEC.append(DERIVE(
    "为什么 x & -x 能取最低位 1，且 add 与 sum 一上一下都是 O(log n)",
    [P("问题：想把前缀拆成 <code>log n</code> 段让改点与查前缀都变快，<code>x &amp; -x</code> 凭什么刚好取出最低位的 1？为什么 <code>i -= lowbit(i)</code> 和 <code>i += lowbit(i)</code> 恰好覆盖完整且不超 <code>log₂ n</code> 步？")],
    [("第一步：补码让 x & -x 只保留最低位 1",
      [P("计算机补码下 <code>-x = ~x + 1</code>：逐位取反后，最低位 1 变成 0、其右侧的 0 全变成 1；再加 1 连续进位回来，最低位 1 恢复为 1 而其左侧仍与原数完全相反，按位与后只剩下最低位 1。")],
      [P("验证：<code>lowbit(6) = lowbit(110₂) = 2</code>、<code>lowbit(8) = 8</code>、<code>lowbit(7) = 1</code>；唯独 <code>lowbit(0) = 0</code>，所以 0-based 必须整体加 1。")]),
     ("第二步：sum 沿 i -= lowbit(i) 拆二进制位，不重不漏拼成 [1, i]",
      [P("<code>t[i]</code> 覆盖 <code>(i - lowbit(i), i]</code>，执行 <code>i -= lowbit(i)</code> 恰好把左边界紧接在下一段右端点上，并消去 <code>i</code> 的最低位 1。"
         "例如 <code>sum(6)</code> 走 <code>6 → 4 → 0</code>，拼出 <code>a[5..6] + a[1..4]</code>。")],
      [P("验证：每次至少消掉一个二进制 1，步数 ≤ <code>⌊log₂ n⌋ + 1</code>。")]),
     ("第三步：add 沿 i += lowbit(i) 逐层进位，命中全部管辖节点",
      [P("包含位置 <code>i</code> 的直接父区间恰好在 <code>i + lowbit(i)</code>（把最低位 1 往前推一位，使管辖长度至少翻倍且仍含 <code>i</code>）。"
         "例如 <code>add(5, v)</code> 依次改 <code>5 → 6 → 8 → 16</code>，每次最低位 1 严格左移，至多 <code>log₂ n</code> 步超过 <code>n</code>。")],
      [P("验证：<code>add</code> 往右上（<code>i ≤ n</code>）、<code>sum</code> 往左上（<code>i &gt; 0</code>），方向与边界相反，绝不可写反。")])],
    [P("<b>12 行核心</b>：<code>lowbit</code> 决定管辖长度，<code>add</code> 往右上爬、<code>sum</code> 往左上跳，单次均严格 <code>O(log n)</code>。")],
    cover="覆盖：补码原理 / sum 完整覆盖 / add 祖先链",
    think=[
        ("把维护的信息从“和”换成“异或”，<code>add</code> 和 <code>sum</code> 各改哪几处？"
         "为什么异或可以而 max 不行？（提示：异或的“逆运算”是谁？）",
         "只改两个运算符：<code>t[i] += v</code> 换成 <code>t[i] ^= v</code>，"
         "<code>s += t[i]</code> 换成 <code>s ^= t[i]</code>，lowbit、跳跃方向、边界一个都不用动。"
         "能换是因为异或是<b>自己的逆运算</b>（<code>x ^ x = 0</code>），"
         "所以 <code>a[l..r] = sum(r) ^ sum(l-1)</code> 照样成立，和减法只差一个符号。"
         "<code>max</code> 没有逆运算，从 max(1..r) 和 max(1..l−1) 反推不出 max(l..r)，"
         "所以换不了。最容易走的错路是“异或没有减法，"
         "所以只能求前缀不能求区间”——其实 <code>sum(r) ^ sum(l-1)</code> 正是区间异或；"
         "另一个错路是 add 里保留 <code>+=</code>、只把 sum 改成 <code>^=</code>，两边不配套，"
         "答案必错。"),
        ("二维版：n × m 的网格，支持单点加和子矩阵求和。t 该开成几维？add 和 sum 各有几层循环？"
         "复杂度是多少？",
         "t 开成二维 <code>t[N][M]</code>；add 和 sum 各是<b>两层</b>循环，"
         "<code>for (i=x; i&lt;=n; i+=lowbit(i)) for (j=y; j&lt;=m; j+=lowbit(j))</code>，"
         "单次操作 O(log n · log m)。子矩阵查询用四次二维前缀和容斥："
         "sum(x2,y2)−sum(x1−1,y2)−sum(x2,y1−1)+sum(x1−1,y1−1)。真正的门槛是内存："
         "5000×5000 的 long long 就是 5000×5000×8 = 2×10⁸ 字节 = 200 MB，直接 MLE，"
         "所以二维题的值域通常只到 2000 上下（2000×2000×8 ≈ 32 MB）。"
         "常见错路是把 (i,j) 压成 <code>i*m+j</code> 当一维下标——lowbit 跳跃的语义当场就丢了；"
         "或者以为复杂度是 O(log(nm))，其实两个 log 是相乘的。"),
    ],
))

SEC.append(WALK(
    "例题 · 【模板】树状数组 1 · 单点修改 + 区间求和",
    [P('例题 · 【模板】树状数组 1 · <a href="https://www.luogu.com.cn/problem/P3374" target="_blank" rel="noopener">洛谷 P3374</a> <span class="badge diff">普及/提高-</span> —— '
       '对长 <code>n ≤ 5×10⁵</code> 的数列执行 <code>m ≤ 5×10⁵</code> 次操作：<code>1 x k</code> 单点加 <code>k</code>；<code>2 x y</code> 求区间 <code>[x, y]</code> 和。'),
     C("输入：\n5 5\n1 5 4 2 3\n1 1 3\n2 2 5\n1 3 -1\n1 4 2\n2 1 4\n\n输出：\n14\n16", "样例")],
    [("① 两条方向相反的链：add 往上爬，sum 往左上跳",
      [P("用 <code>long long t[N]</code> 防累加溢出；<code>add</code> 维护管辖链，<code>sum</code> 拼前缀。"),
       C(r'''int lowbit(int x) { return x & -x; }
void add(int i, long long v) { for (; i <= n; i += lowbit(i)) t[i] += v; }
long long sum(int i) { long long s = 0; for (; i > 0; i -= lowbit(i)) s += t[i]; return s; }''', "12 行核心"),
       DIAG("flow", cap="add 与 sum 是两条方向相反的链：一条往上爬，一条往左上跳", items=[
           {"c": "void add(int i, long long v) { for (; i <= n; i += lowbit(i)) t[i] += v; }",
            "t": "从待改位置出发，把所有「管着它」的节点都改一遍：5 → 6 → 8 → 16（超过 n 停）"},
           {"q": "i ≤ n ？", "yes": "改 t[i]，再 i += lowbit(i)", "no": "停：管着原位置的节点已全部改完"},
           {"c": "long long sum(int i) { for (; i > 0; i -= lowbit(i)) s += t[i]; return s; }",
            "t": "从 i 出发往左上跳，每次吃掉一整段：6 → 4 → 0"},
           {"q": "i > 0 ？", "yes": "s += t[i]，再 i -= lowbit(i)", "no": "返回 s = a[1..i]"},
           "两个循环方向相反、条件相反；两边的步数都 ≤ log₂n，n = 5×10⁵ 时最多 19 步",
       ])],
      [P("<code>n = m = 5×10⁵</code> 时总计约 <code>10⁷</code> 次加法，稳过 1 秒时限。")]),
     ("② 读入即建树，两次前缀相减得区间和",
      [P("读入 <code>a[i]</code> 时直接调用 <code>add(i, x)</code> 建树；查询 <code>[x, y]</code> 输出 <code>sum(y) - sum(x - 1)</code>。"),
       C(r'''for (int i = 1; i <= n; ++i) { int x; cin >> x; add(i, x); }
while (m--) {
    int op, x, y; cin >> op >> x >> y;
    if (op == 1) add(x, y);
    else cout << sum(y) - sum(x - 1) << "\n";
}''', "建树与双操作")],
      [P("减的是 <code>sum(x - 1)</code> 而非 <code>sum(x)</code>，否则把 <code>a[x]</code> 扣掉了。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;
int n, m;
long long t[N];                       // t[i] 管 a[i-lowbit(i)+1 .. i] 这一段

int lowbit(int x) { return x & -x; }

void add(int i, long long v) {
    for (; i <= n; i += lowbit(i))    // 往上跳：把所有"管着 i"的节点都改掉
        t[i] += v;
}

long long sum(int i) {
    long long s = 0;
    for (; i > 0; i -= lowbit(i))     // 往左上跳：把几个大段拼成前缀
        s += t[i];
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    for (int i = 1; i <= n; ++i) {    // 建树：读一个数就当成一次单点加
        int x;
        cin >> x;
        add(i, x);
    }

    while (m--) {
        int op, x, y;
        cin >> op >> x >> y;
        if (op == 1) add(x, y);                    // 第 x 个数加 y
        else cout << sum(y) - sum(x - 1) << "\n";  // 区间和 = 两个前缀之差
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("全局 <code>t[N]</code> 占 4 MB，样例两次查询分别输出 14、16，时间复杂度 <code>O((n + m) log n)</code>。")])],
    [P("<b>竞赛用法</b>：单点改 + 区间和（或异或和）首选树状数组；牢记 1-based、<code>sum(y) - sum(x - 1)</code> 与 <code>long long</code>。")],
    cover="覆盖：洛谷 P3374 / 树状数组单点修改 + 区间求和",
    tags=["模型：树状数组（前缀和型）", "O(log n) 单次", "坑：下标从 1 开始"],
    think=[
        ("如果一道题有 5×10⁵ 次单点修改，但只有 10 次区间查询，你还会用树状数组吗？用什么更划算？"
         "反过来呢？",
         "不会。10 次查询用 O(n) 暴力扫，5×10⁵ × 10 = 5×10⁶ 次加法，"
         "比树状数组光建树（n 次 add ≈ 10⁷）还便宜，代码只有几行。反过来，"
         "5×10⁵ 次查询只有 10 次修改时，就用前缀和：每次修改后整体重建一次，"
         "10 次重建 = 5×10⁶ 次运算，查询 O(1)。判据不是“要修改就用树状数组”，"
         "而是<b>贵的操作出现了多少次</b>：总代价 = 修改次数×修改代价 + 查询次数×查询代价，"
         "三种做法各算一遍取小的。常见错路是看到“单点修改 + 区间查询”就条件反射写树状数组，"
         "多写 20 行还白搭一个 log；另一种是把前缀和当成“不能修改”而排除掉，"
         "忘了修改次数少时重建是允许的。"),
    ],
))

# ================================================================ 主题 2：差分树状数组
SEC.append(INTRO(
    "树状数组 + 差分：让区间加退化成两次单点加",
    what=[P("保持树状数组 12 行代码一字不改，只把 <code>t[]</code> 维护的对象从原数组 <code>a[]</code> 换成<b>差分数组</b> <code>d[i] = a[i] - a[i - 1]</code>，"
            "则原值 <code>a[x] = d[1] + ... + d[x]</code> 恰好是差分的前缀和。")],
    can=[L([
        "<code>O(log n)</code> 完成区间加 <code>[l, r] += k</code>（化为 <code>add(l, k)</code> 与 <code>add(r + 1, -k)</code> 两次单点改）；",
        "<code>O(log n)</code> 完成单点查询 <code>a[x] = sum(x)</code>；",
        "再配第二个树状数组维护 <code>i · d[i]</code>，还可扩展至 <code>O(log n)</code> 区间加 + 区间和。",
    ])],
    frame=[
        C("// 读入就地差分建树（a[0] = 0）\n"
          "for (int i = 1; i <= n; ++i) { cin >> a[i]; add(i, a[i] - a[i - 1]); }\n\n"
          "// 区间 [l, r] 加 k：两次 add（r = n 时 add(n+1, -k) 自动空转）\n"
          "add(l, k); add(r + 1, -k);\n"
          "// 单点查 a[x]：一次 sum\n"
          "long long val = sum(x);", "差分树状数组最小框架"),
        DIAG("matrix", cap="区间加 [2,4] += 2 在差分数组上只动两格",
             head_row=["", "d[1]", "d[2]", "d[3]", "d[4]", "d[5]"],
             rows=[["原来的 d", "1", "4", "-1", "-2", "1"],
                   ["[2,4] += 2 后", "1", "6", "-1", "-2", "-1"]],
             hl=[(1, 2), (1, 5)],
             note="d[2] += 2 让 2 起都多 2，d[5] -= 2 从 5 起还回去，中间 d[3]、d[4] 一格未动。"),
    ],
    cover="覆盖：差分树状数组 / 区间加转两点改",
))

SEC.append(WALK(
    "例题 · 【模板】树状数组 2 · 区间加 + 单点查（差分）",
    [P('例题 · 【模板】树状数组 2 · <a href="https://www.luogu.com.cn/problem/P3368" target="_blank" rel="noopener">洛谷 P3368</a> <span class="badge diff">普及/提高-</span> —— '
       '对长 <code>n ≤ 5×10⁵</code> 的数列执行 <code>m ≤ 5×10⁵</code> 次操作：<code>1 x y k</code> 区间 <code>[x, y]</code> 全部加 <code>k</code>；<code>2 x</code> 查第 <code>x</code> 个数的值。'),
     C("输入：\n5 5\n1 5 4 2 3\n1 2 4 2\n2 3\n1 1 5 -1\n1 3 5 7\n2 4\n\n输出：\n6\n10", "样例")],
    [("① 读入时就地差分建树",
      [P("全局 <code>a[0] = 0</code>，逐个插入差分值 <code>a[i] - a[i - 1]</code> 即可完成初值构建。"),
       C(r'''for (int i = 1; i <= n; ++i) {
    cin >> a[i];
    add(i, a[i] - a[i - 1]);      // 差分 d[i] 直接进树状数组
}''', "就地差分建树")],
      [P("若误直接写 <code>add(i, a[i])</code>，后面 <code>sum(x)</code> 查出来的会变成原数组前缀和而不是 <code>a[x]</code>。")]),
     ("② 区间加 = 两次 add，单点查 = 一次 sum",
      [P("<code>add(l, k)</code> 让 <code>l..n</code> 整体加 <code>k</code>，<code>add(r + 1, -k)</code> 把 <code>r + 1..n</code> 收回。"),
       C(r'''if (op == 1) {
    int l, r; long long k;
    cin >> l >> r >> k;
    add(l, k);
    add(r + 1, -k);               // r = n 时循环条件 i <= n 不成立，自动安全空转
} else {
    int x; cin >> x;
    cout << sum(x) << "\n";
}''', "区间加与单点查")],
      [P("当 <code>r = n</code> 时 <code>add(n + 1, -k)</code> 直接不进循环，天然不会越界写；切忌漏写 <code>-k</code> 的负号。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;
int n, m;
long long a[N], t[N];                 // t 维护的是差分数组 d

int lowbit(int x) { return x & -x; }

void add(int i, long long v) {
    for (; i <= n; i += lowbit(i)) t[i] += v;
}

long long sum(int i) {
    long long s = 0;
    for (; i > 0; i -= lowbit(i)) s += t[i];
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        add(i, a[i] - a[i - 1]);      // 差分 d[i] 直接进树状数组
    }

    while (m--) {
        int op;
        cin >> op;
        if (op == 1) {
            int l, r;
            long long k;
            cin >> l >> r >> k;
            add(l, k);                // 从 l 起，后面都多 k
            add(r + 1, -k);           // 从 r+1 起还回去（r=n 时这行自动空转）
        } else {
            int x;
            cin >> x;
            cout << sum(x) << "\n";   // 原数组第 x 个值 = 差分的前缀和
        }
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("样例依次输出 6、10；所有数值统一开 <code>long long</code>，总复杂度 <code>O((n + m) log n)</code>。")])],
    [P("<b>竞赛用法</b>：成段修改 + 单点询问立刻想差分树状数组；骨架与 P3374 完全相同，仅 <code>t[]</code> 语义切换为差分。")],
    cover="覆盖：洛谷 P3368 / 树状数组（差分）区间加 + 单点查",
    tags=["模型：树状数组 + 差分", "O(log n) 单次", "坑：r+1 与负号"],
    think=[
        ("区间加 <b>并且</b> 区间求和，能不能只用树状数组做？需要几个？（提示："
         "把 sum(l..r) 用差分的前缀和展开成两个可维护的量）",
         "能，要<b>两个</b>树状数组。设差分 d，则 <code>Σ(i=1..x) a[i] = (x+1)·Σd[j] − Σ j·d[j]"
         "</code>，所以 t1 存 d[j]、t2 存 j·d[j]；区间加 [l,r] += k 就是 t1 上 add(l,k)、"
         "add(r+1,−k)，t2 上 add(l, l·k)、add(r+1, −(r+1)·k)，前缀和用上面那个式子拼，"
         "区间和再相减，仍是 O(log n)。代价在数值：t2 里存 j·d[j]，j 到 5×10⁵、k 到 10⁵，"
         "单次就能到 5×10¹⁰，累加后更大，必须 long long。常见错路是只开一个树状数组维护 d，"
         "然后拿 sum(x) 当区间和——那只是第 x 个数的值；或者忘了 t2 里要乘 l，直接把 k 塞进 t2，"
         "公式对不上。"),
    ],
))

# ================================================================ 主题 3：值域树状数组与树状数组上二分
SEC.append(INTRO(
    "值域树状数组与树上二分：把下标从「位置」换成「数值 / 名次」",
    what=[P("让树状数组的下标代表<b>数值（大值域先离散化为名次 1..tot）</b>，<code>t[]</code> 存出现次数，则 <code>sum(v)</code> 即“值 ≤ <code>v</code> 的元素个数”。"
            "在此基础上直接按二进制高位向下试跳，还能免去外层二分，单趟 <code>O(log n)</code> 查第 <code>k</code> 小。")],
    can=[L([
        "<code>O(n log n)</code> 求逆序对数、每个位置左/右边更大/更小的元素个数与各类偏序统计；",
        "在权值全非负（前缀和单调）时，<code>O(log n)</code> 动态求集合第 <code>k</code> 小（比外层二分 + <code>sum</code> 少一个 log）；",
        "统一收束本节全部四种树状数组模型，一套 12 行代码通吃。",
    ])],
    frame=[
        C("// 离散化 + 值域计数核心\n"
          "sort(b + 1, b + n + 1);\n"
          "int tot = unique(b + 1, b + n + 1) - b - 1;\n"
          "for (int i = 1; i <= n; ++i) {\n"
          "    int rk = lower_bound(b + 1, b + tot + 1, a[i]) - b;\n"
          "    ans += (i - 1) - sum(rk);   // 先查后改\n"
          "    add(rk, 1);\n"
          "}", "值域树状数组与离散化最小框架"),
        T(["用法", "下标代表", "t 存什么", "查询是什么"], [
            ["单点改 + 区间和", "位置", "一段位置的和", "前缀和相减"],
            ["区间加 + 单点查", "位置", "差分数组的一段和", "前缀和 = 原值"],
            ["逆序对 / 计数", "数值（名次）", "该值出现的次数", "前缀和 = 值 ≤ v 的个数"],
            ["上二分（第 k 小）", "位置 / 名次", "一段位置的非负和", "不用 sum，高位拼位直跳"],
        ]),
    ],
    cover="覆盖：值域计数 / 离散化 / 树状数组四种用法对照",
))

SEC.append(DERIVE(
    "树状数组上倍增二分：为什么一趟拼位就能 O(log n) 找第 k 小",
    [P("问题：在非负权值树状数组上找最小的 <code>p</code> 使 <code>sum(p) ≥ k</code>，如果写外层二分套 <code>sum(mid)</code> 要 <code>O(log² n)</code>。"
       "如何直接利用树状数组内部节点的二进制结构，把两次 log 压成一次？")],
    [("第一步：高位到低位试跳 step，t[p + step] 恰好就是增量段 (p, p + step]",
      [P("从 <code>p = 0</code> 起，令 <code>step</code> 从“不小于 <code>n</code> 的 2 的幂”逐次右移减半：由于 <code>p</code> 始终是 <code>2 · step</code> 的倍数，"
         "<code>lowbit(p + step) == step</code>，所以 <code>t[p + step]</code> 严格等于区间 <code>(p, p + step]</code> 的和！"
         "只要 <code>p + step ≤ n &amp;&amp; t[p + step] &lt; k</code>，说明整段还不够 <code>k</code>，直接令 <code>p += step; k -= t[p];</code>。")],
      [P("验证：如果 <code>step</code> 从 <code>n</code>（非 2 的幂）开始，不变量立即被打破，<code>t[p + step]</code> 管辖区间与 <code>(p, p + step]</code> 对不上，直接 WA/越界。")]),
     ("第二步：非负单调性保证结束时 p + 1 必为答案",
      [P("因为所有元素非负、前缀和单调不降，循环结束时 <code>p</code> 是最后一个满足 <code>sum(p) &lt; k</code> 的位置，于是第一个使 <code>sum ≥ k</code> 的位置恰好是 <code>p + 1</code>。")],
      [P("验证：若数组含负数，前缀和不再单调，树状数组上二分直接失效；若 <code>k</code> 大于总和则返回 <code>n + 1</code>，调用方需特判。")])],
    [P("<b>树状数组上二分</b>把“找位”和“求和”合并为一趟从高到低的二进制拼位，严格 <code>O(log n)</code> 完成动态第 <code>k</code> 小查询。")],
    cover="覆盖：树状数组上二分 / step 起点不变量 / 非负单调前提",
    think=[
        ("树状数组上二分的 <code>step</code> 为什么必须从“≥ n 的 2 的幂”开始？如果从 n 开始，"
         "第一个被尝试的位置是 n，会漏掉或重复哪一段？",
         "因为 kth 靠“二进制拼位”：每一步都要求 p 是 2·step 的倍数，"
         "这样 <code>t[p+step]</code> 管的才恰好是 (p, p+step]。起点取 ≥ n 的 2 的幂，"
         "这个不变量从 p = 0 起就成立，step 一路右移，正好把 p 的每一位从高到低定下来。"
         "换成 n 就破了前提：n = 6 时第一步试的是 t[6]，而 t[6] 只管 a[5..6]，"
         "代码却当成 a[1..6] 整段吃掉，只要 <code>t[6] &lt; k</code> 成立，p 就直接跳到 6、"
         "函数返回 7，越界；就算不成立，后面的拼位顺序也已经乱了。"
         "n = 8 时换成 8 碰巧还对（8 本身就是 2 的幂），所以这个错只在部分 n 上暴露，更难查。"
         "另一个错路是从 step = 1 往上乘 2：此时 p 不再是 2·step 的倍数，"
         "<code>t[p+step]</code> 取的段和 p 对不上，同样是错。"),
    ],
))

SEC.append(WALK(
    "用法 · 逆序对：从左往右扫，问「前面有多少个比我大」",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1908" target="_blank" rel="noopener">洛谷 P1908 逆序对</a> <span class="badge diff">普及/提高-</span> —— '
       '求长 <code>n ≤ 5×10⁵</code> 数列（<code>aᵢ ≤ 10⁹</code>）中满足 <code>i &lt; j</code> 且 <code>aᵢ &gt; aⱼ</code> 的对数；先离散化到 <code>1..n</code> 再值域树状数组计数，总 <code>O(n log n)</code>。'),
     C("输入（值域 ≤ n 手算样例）：\n5\n3 1 4 1 5\n输出：\n3", "样例")],
    [("① 先查后改：(i - 1) - sum(a[i]) 即前面严格大于 a[i] 的个数",
      [P("扫到第 <code>i</code> 个数时，前面已有 <code>i - 1</code> 个数，其中 ≤ <code>a[i]</code> 的有 <code>sum(a[i])</code> 个，相减即本位贡献，随后 <code>add(a[i], 1)</code>。"),
       C(r'''long long ans = 0;                  // 上限 n(n-1)/2 ≈ 1.25×10¹¹，必须 long long
for (int i = 1; i <= n; ++i) {
    ans += (i - 1) - sum(a[i]);     // 先查：自己此刻还没进树
    add(a[i], 1);                   // 后改：把值 a[i] 出现次数 +1
}''', "值域计数核心"),
       DIAG("array", cap="逆序对：扫到 a[5] = 3 时，前面有几个比它大",
            cells=["5", "4", "2", "6", "3", "1"], idx=False, hl=[4],
            marks={0: "5>3", 1: "4>3", 3: "6>3"},
            note="前面有 4 个数，其中 ≤ 3 的只有 2，故 sum(3) = 1，本位贡献 4 − 1 = 3（对应 5、4、6）。")],
      [P("查 <code>sum(a[i])</code> 而非 <code>sum(a[i] - 1)</code> 才能把相等元素扣掉，严格符合 <code>a[i] &gt; a[j]</code>；先查后改防止把自己算进去。")]),
     ("② 值域到 10⁹ 时先排序去重离散化",
      [P("拷贝数组排序去重，用 <code>lower_bound</code> 把原数值换成 <code>1..tot</code> 的名次，大小关系完全不变（完整离散化实现见节末挑战题 P1908）。"),
       C(r'''sort(b + 1, b + n + 1);
int tot = unique(b + 1, b + n + 1) - b - 1;
int rk = lower_bound(b + 1, b + tot + 1, a[i]) - b;
ans += (i - 1) - sum(rk);
add(rk, 1);''', "离散化压值域")],
      [P("重复值经 <code>unique</code> 后共用同一名次，依然满足“相等不算逆序对”；忘记去重会导致同名次分裂 WA。")]),
     ("③ 完整代码：值域 ≤ n 版本",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;
int n, a[N], t[N];                    // t 的下标是"值"，不是"位置"

int lowbit(int x) { return x & -x; }

void add(int i, int v) {
    for (; i <= n; i += lowbit(i)) t[i] += v;
}

int sum(int i) {
    int s = 0;
    for (; i > 0; i -= lowbit(i)) s += t[i];
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> a[i];   // 保证 1 <= a[i] <= n

    long long ans = 0;
    for (int i = 1; i <= n; ++i) {
        ans += (i - 1) - sum(a[i]);   // 前面 i-1 个里，≤ a[i] 的有 sum(a[i]) 个
        add(a[i], 1);                 // 再把 a[i] 记进去：这个值多出现了一次
    }
    cout << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）：值域 ≤ n 版本")],
      [P("样例输出 <code>3</code>；总复杂度 <code>O(n log n)</code>，答案最大 <code>1.25×10¹¹</code> 必须开 <code>long long</code>。")])],
    [P("<b>竞赛用法</b>：求逆序对、相邻交换排升序最少次数、二维偏序计数，直接值域树状数组 + 离散化。")],
    cover="覆盖：逆序对 / 计数型树状数组 / 离散化 / 洛谷 P1908",
    tags=["模型：值域树状数组", "O(n log n)", "坑：离散化与 long long"],
    think=[
        ("逆序对那一题，如果要输出“每个位置 i 左边比它大的个数”而不是总和，代码要改哪一行？"
         "空间要不要多加一个数组？",
         "只改一行：把 <code>ans += (i-1) - sum(a[i]);</code> 改成 <code>cnt[i] = (i-1) - sum(a[i]"
         ");</code>，或者直接把这一项 <code>cout</code> 出来。扫描本来就是 i 从小到大，"
         "所以<b>不必多加数组</b>，边算边输出就是 O(1) 额外空间；只有题目要求先攒着、"
         "或后面还要用这些数时，才需要 <code>int cnt[N]</code>（5×10⁵ 个 int = 2 MB）。顺带一句："
         "单看某一项最多 n−1 ≈ 5×10⁵，int 就够，真正需要 long long 的是把它们累加起来的那个总和。"
         "常见错路是顺手改成从右往左扫——那统计的是“右边比它小”，不是题目要的东西。"),
    ],
))

SEC.append(WALK(
    "用法 · 树状数组上二分：O(log n) 找「第 k 小」",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1801" target="_blank" rel="noopener">洛谷 P1801 黑匣子</a> <span class="badge diff">普及/提高-</span> —— '
       '支持向集合插入元素与查询当前第 <code>k</code> 小（值域离散化后用值域树状数组 + 本卡 <code>kth</code> 实现，总 <code>O((n + q) log n)</code>）。'),
     C("位置:  1 2 3 4 5 6 7 8\n次数:  0 1 0 0 2 0 1 0\n\nk = 1..4 的答案：2 5 5 7", "手算样例")],
    [("① kth(k) 核心：step 从不小于 n 的 2 的幂向下减半拼位",
      [P("每次判断 <code>t[p + step] &lt; k</code>，不够就吃掉整段并扣减 <code>k</code>，结束返回 <code>p + 1</code>。"),
       C(r'''int kth(int k) {                        // 最小的 p，使 sum(p) >= k
    int p = 0;
    for (int step = 1 << 20; step; step >>= 1)
        if (p + step <= n && t[p + step] < k) {
            p += step;
            k -= t[p];
        }
    return p + 1;
}''', "kth 一趟二进制拼位"),
       DIAG("flow", cap="在树状数组上二分：找最小的 p 使 sum(p) ≥ k", items=[
           "t 里记着：2 出现 1 次、5 出现 2 次、7 出现 1 次，一共 4 个",
           {"c": "for (int step = 1 << 20; step; step >>= 1)", "t": "step 从「不小于 n 的 2 的幂」开始，每次减半"},
           {"q": "p + step <= n 且 t[p + step] < k ？",
            "yes": "p += step; k -= t[p];  这一整段还不够 k，吃掉它，答案在右边",
            "no": "原地不动：答案就落在这一段里"},
           {"c": "return p + 1;", "t": "循环结束时 p 是最后一个 sum(p) < k 的位置，第一个够 k 的就是 p + 1"},
       ])],
      [P("相比“外层二分 + <code>sum</code>”的 <code>O(log² n)</code>，直接省去一个 log，<code>n = 5×10⁵</code> 时仅 19 步。")]),
     ("② 三处生死边界：2 的幂起点、越界保护、元素非负",
      [P("也可动态算 <code>while (step &lt; n) step &lt;&lt;= 1;</code> 确定起点，但必须保留 <code>p + step &lt;= n</code> 且保证权值非负。"),
       C(r'''int step = 1;
while (step < n) step <<= 1;            // 起点必须是 >= n 的 2 的幂
int p = 0;
for (; step; step >>= 1)
    if (p + step <= n && t[p + step] < k) { p += step; k -= t[p]; }
return p + 1;''', "动态起点与越界保护")],
      [P("若 <code>k</code> 大于总元素数会返回 <code>n + 1</code>，调用前需确认合法性。")]),
     ("③ 完整代码：k = 1..4 输出 2 5 5 7",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int n = 8, t[10];                       // 用 t 记"每个位置出现了几次"

int lowbit(int x) { return x & -x; }
void add(int i, int v) { for (; i <= n; i += lowbit(i)) t[i] += v; }

int kth(int k) {                        // 最小的 p，使 sum(p) >= k
    int p = 0;
    for (int step = 1 << 20; step; step >>= 1)      // 起点取一个不小于 n 的 2 的幂
        if (p + step <= n && t[p + step] < k) {     // 这一段还不够，就整段吃掉
            p += step;
            k -= t[p];                              // t[p] 正是刚吃掉那一段的和
        }
    return p + 1;
}

int main() {
    add(2, 1); add(5, 2); add(7, 1);                // 位置 2 一个、位置 5 两个、位置 7 一个
    for (int k = 1; k <= 4; ++k) cout << kth(k) << " ";   // 2 5 5 7
    cout << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("输出 <code>2 5 5 7</code>，与手算完全一致；第 <code>k</code> 大可转为求第 <code>总数 - k + 1</code> 小。")])],
    [P("<b>竞赛用法</b>：动态非负计数集合求第 <code>k</code> 小/第 <code>k</code> 大或前缀和 <code>lower_bound</code>，树状数组上二分代码最简且仅 <code>O(log n)</code>。")],
    cover="覆盖：树状数组上二分 / 第 k 小 / 洛谷 P1801",
    tags=["模型：树状数组上二分", "O(log n)", "坑：step 起点"],
))

# ================================================================ 总结与易错、复现
SEC.append(P("<b>什么时候别用树状数组：</b>只能维护<b>可差分</b>的运算（加法、异或、模意义乘法）；区间最值没有逆运算，需用下一节的线段树。"
             "<b>逆序对等价身份：</b>冒泡排序交换次数、最少相邻交换升序次数均等于逆序对数；求“右边比它小的个数”只需从右往左扫并查 <code>sum(a[i] - 1)</code>。"))

SEC.append(WARN("这一节的 6 个坑，按症状记", [
    "下标从 0 开始：<code>lowbit(0) = 0</code>，<code>add</code> 里 <code>i += 0</code> 永远不动 → <b>TLE</b>，"
    "表现为程序卡死、一个字符都不输出。原题 1-based 就直接用，0-based 记得整体 +1。",
    "差分区间加漏了 <code>add(r + 1, -k)</code>，或者把 +k 和 −k 写反 → <b>WA</b>。"
    "症状很典型：前几个数对，从 l 之后全部偏大（或偏小），而且差值恰好是 k 的倍数。",
    "逆序对的 <code>ans</code> 用 int：n = 5×10⁵ 时答案可达 1.25×10¹¹，溢出后变成负数 → <b>WA</b>，"
    "而且小数据完全正常，只有大测试点挂。",
    "把 <code>ans += (i-1) - sum(a[i])</code> 写成 <code>ans += i - sum(a[i])</code>：多算了自己 → <b>WA</b>，"
    "答案恰比如正确答案大 n。",
    "用树状数组求区间最大值：<code>sum(r) - sum(l-1)</code> 那套逻辑对 max 不成立，"
    "代码能编译能跑，样例甚至可能过 → <b>WA</b>。这类“逻辑不成立”的错最难查，因为不报错。",
    "多组数据忘记清空 t：第 2 组开始答案全错 → <b>WA</b>。只要 t 是全局数组，多测就在每组开头 <code>memset(t, 0, sizeof t)</code>。",
]))

SEC.append(REPRO("关掉页面，把 P3374 的 30 行从零敲一遍（不看书），提交确认样例输出 14 和 16。",
                 "改一改①：把 <code>add</code> 的循环改成 <code>for (; i &gt; 0; i -= lowbit(i))</code>，"
                 "先预测再跑。你会发现 add(1, x) 只改了很少几个位置，sum(5) 立刻不对——上行下行的方向不能反。",
                 "改一改②：在 <code>add</code> 里加一句 <code>cout &lt;&lt; i &lt;&lt; ' ';</code>，调用 <code>add(5, 1)</code>，"
                 "看到 5 6 8 16，这就是“进位”的形状。",
                 "改一改③：在 P3368 里删掉 <code>add(r + 1, -k)</code>，用样例跑一遍，"
                 "观察第 2 个输出的变化——一半的区间被多加了，这正是“忘记减回去”。"))

# ================================================================ 数学补给
M = MATH("lowbit 与 log n 到底从哪来", [
    P("把 n = 8 时每个节点的管辖范围列出来，规律一眼可见："),
    T(["i", "二进制", "lowbit(i)", "t[i] 管辖", "下一个管 i 的节点 i+lowbit(i)"], [
        ["1", "1", "1", "a[1..1]", "2"],
        ["2", "10", "2", "a[1..2]", "4"],
        ["3", "11", "1", "a[3..3]", "4"],
        ["4", "100", "4", "a[1..4]", "8"],
        ["5", "101", "1", "a[5..5]", "6"],
        ["6", "110", "2", "a[5..6]", "8"],
        ["7", "111", "1", "a[7..7]", "8"],
        ["8", "1000", "8", "a[1..8]", "16"],
    ]),
    P("<b>为什么 <code>x &amp; -x</code> 能取出最低位的 1。</b>补码下 <code>-x = ~x + 1</code>："
      "取反把最低位 1 变成 0、把它右边的 0 全变成 1，再 +1 让右边的 1 全部进位回 0，"
      "只有最低位那个 1 被完整地还原。所以 <code>x &amp; -x</code> 只留下它，其余全 0。"),
    P("<b>sum 为什么是 O(log n)。</b>每步 <code>i -= lowbit(i)</code> 至少消掉一个二进制 1。"
      "2¹⁸ = 262144 ≤ n &lt; 2¹⁹ = 524288 时，i 最多 19 位，所以最多 19 步。"
      "n = 5×10⁵ 落在这一档，<b>一次 sum 最多 19 次加法</b>。"),
    P("<b>add 为什么也是 O(log n)。</b><code>i += lowbit(i)</code> 是把最低位的 1 往前推一位，"
      "下标最多涨到 2 倍，19 步之内必定超过 n。一次 add 也是最多 19 次加法。"),
    P("两边合起来：一次操作 ≤ 19 次加法，5×10⁵ 次操作 ≈ 10⁷ 次，实际运行 0.1 秒量级。"
      "这就是为什么树状数组的常数比线段树小得多——它连一次递归都没有。"),
    P("<b>不能做最值的根源是“没有逆运算”。</b>sum 能相减是因为加法有相反数；"
      "max 若要“相减”，等于要从 max(l..r) 和 max(1..l−1) 反推出 max(1..r)，信息不足。"
      "所以区间最值必须让每个节点存“自己那一段的最值”，查询时把 O(log n) 段的答案合并——这正是线段树。"),
])

# ================================================================ 自测清单
CHECK = [
    "能默写 lowbit、add、sum 三个函数，并说出每个的复杂度。",
    "能说出 n = 8 时 t[6] 管辖哪一段，以及 add(6, v) 会改到哪些位置。",
    "能解释区间加为什么只改 l 和 r+1 两处，并说明 r = n 时为什么不写越界判断也安全。",
    "能用树状数组求逆序对，并说清 <code>(i-1) - sum(a[i])</code> 里每一项的含义。",
    "能说出树状数组不能维护区间最值的原因，以及该换成什么结构。",
    "能手写树状数组上二分的 6 行，并解释 <code>k -= t[p]</code> 在做什么。",
]

# ================================================================ 挑战题 2：P1966
CH2 = CH(
    "火柴排队", "P1966", "提高-/提高", "https://www.luogu.com.cn/problem/P1966",
    [P("两盒火柴各 n 根，每根有一个高度。同一列火柴的高度互不相同。"
       "两列火柴的距离定义为 Σ(aᵢ − bᵢ)²（aᵢ 是第一列第 i 根的高度，bᵢ 是第二列第 i 根的高度）。"),
     P("每列火柴中<b>相邻两根</b>都可以交换位置。请通过交换使两列火柴的距离最小，"
       "求达到最小距离所需的最少交换次数；如果这个数太大，输出它对 10⁸−3 = <b>99999997</b> 取模的结果。"),
     P("输入格式：第一行一个整数 n（1 ≤ n ≤ 10⁵）；第二行 n 个整数，表示第一列火柴的高度；"
       "第三行 n 个整数，表示第二列火柴的高度。0 ≤ aᵢ, bᵢ &lt; 2³¹，同一列内高度互不相同。"),
     P("输出格式：一行一个整数，表示最少交换次数对 99999997 取模的结果。"),
     P("<b>样例输入</b><br><code>4<br>2 3 1 4<br>3 2 1 4</code><br><b>样例输出</b><br><code>1</code><br>"
       "样例解释：最小距离是 0（两列排到同样顺序即可），交换第一列的前两根就做到了，只需 1 次。")],
    hint=["先不管交换次数，只问最小距离怎么达到：把两列都从小到大排序，再「第 k 小配第 k 小」，"
          "这正是排序不等式取等号的情形。所以真正要做的是把两列按同一套大小顺序对齐。",
          "把「第 k 小配第 k 小」写成一个排列：记 pa[k] = 第一列第 k 小所在的位置，pb[k] = 第二列第 k 小所在的位置。"
          "于是问题变成「把一个排列变成 1 2 … n 最少要几次相邻交换」。",
          "相邻交换的最少次数等于排列里的逆序对个数。n ≤ 10⁵，用树状数组 O(n log n) 数出来，最后对 99999997 取模。"],
    idea=["<b>① 最小距离的形态。</b>排序不等式：两列都升序对齐时 Σ(aᵢ−bᵢ)² 最小。"
          "证明是一步交换论证：若某处 a₁ &lt; a₂ 却配了 b₁ &gt; b₂，交换后差值平方和不会变大。",
          "<b>② 把「配对」写成排列。</b>pa[k] = 第一列第 k 小的位置，pb[k] = 第二列第 k 小的位置。"
          "最优状态要求「位置 pb[k] 上放的东西，和位置 pa[k] 上放的东西是同一名次」。"
          "于是定义 c[pb[k]] = pa[k]，c 是一个 1..n 的排列，把 c 排成 1,2,…,n 就等价于把两列都对齐了。",
          "<b>③ 相邻交换 = 逆序对。</b>一次相邻交换只能让逆序对数变化 1，而冒泡排序每次恰好消掉一个逆序对，"
          "所以最少交换次数正好等于 c 的逆序对数。",
          "<b>④ 用树状数组数逆序对。</b>从右往左扫 c：扫到 c[i] 时树里是「右边已经出现过的秩」，"
          "<code>sum(c[i]−1)</code> 就是右边比它小的个数，累加即可；随后 <code>add(c[i])</code>。",
          "<b>⑤ 数值。</b>逆序对最多 n(n−1)/2 ≈ 5×10⁹，超过 int，用 long long 存精确值，最后再对 99999997 取模"
          "（先算后模才不会错）。",
          "<b>⑥ 复杂度。</b>两次排序 O(n log n)，逆序对 O(n log n)，n = 10⁵ 时约 3×10⁶ 次操作。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005, MOD = 99999997;
int n;
long long a[N], b[N];
int pa[N], pb[N], c[N], t[N];      // t：树状数组，下标是“秩”

int lowbit(int x) { return x & -x; }
void add(int i) { for (; i <= n; i += lowbit(i)) ++t[i]; }
int sum(int i) { int s = 0; for (; i > 0; i -= lowbit(i)) s += t[i]; return s; }

int main() {
    scanf("%d", &n);
    for (int i = 1; i <= n; ++i) { scanf("%lld", &a[i]); pa[i] = i; }
    for (int i = 1; i <= n; ++i) { scanf("%lld", &b[i]); pb[i] = i; }

    // pa[k]：第一列第 k 小的火柴所在的位置；pb 同理
    sort(pa + 1, pa + n + 1, [](int i, int j) { return a[i] < a[j]; });
    sort(pb + 1, pb + n + 1, [](int i, int j) { return b[i] < b[j]; });

    // 把“第 k 小配第 k 小”翻译成排列：第二列位置 pb[k] 上要放第一列的位置 pa[k]
    for (int k = 1; k <= n; ++k) c[pb[k]] = pa[k];

    long long inv = 0;
    for (int i = n; i >= 1; --i) {   // 逆序对：右边比 c[i] 小的个数
        inv += sum(c[i] - 1);
        add(c[i]);
    }
    printf("%lld\n", inv % MOD);
    return 0;
}''',
    explain=[
        ("sort(pa + 1, pa + n + 1, [](int i, int j) { return a[i] < a[j]; });",
         "排的是<b>下标</b>不是数值——我们要的是「第 k 小在哪一格」。直接排 a 就把位置信息丢了。"),
        ("for (int k = 1; k <= n; ++k) c[pb[k]] = pa[k];",
         "全题的核心一行：把两列的排名对应关系压成一个排列。c 的逆序对数就是答案。"),
        ("for (int i = n; i >= 1; --i)",
         "从右往左扫，树状数组里正好是「i 右边已经出现过的秩」，于是 sum 查出来的就是右边的逆序贡献。"),
        ("inv += sum(c[i] - 1);",
         "右边比 c[i] 小的个数。用 c[i]−1 排除相等——排列里不会有相等，但写成 −1 能避免把自己算进去。"),
        ("add(c[i]);", "把自己记进树状数组，供更左边查询。漏了这一句答案恒为 0。"),
        ("printf(\"%lld\\n\", inv % MOD);",
         "MOD = 99999997，就是题面的 10⁸−3。先算精确逆序对再取模，因为上界 5×10⁹ 在 long long 内。"),
    ],
    pitfalls=["把树状数组下标用 0 开始：lowbit(0) = 0，add 里 i += 0 原地踏步 → TLE。秩从 1 开始。",
              "取模取成 1e9+7 / 998244353：本题是 10⁸−3 = 99999997，抄错就是 0 分。",
              "逆序对用 int：最坏 5×10⁹，溢出成负数，而样例只有 1，本地完全看不出来。",
              "读入用 int：aᵢ 可以到 2³¹−1，虽然刚好在 int 内，但比较与拷贝时统一 long long 更省心。"],
    sample="输入：\n4\n2 3 1 4\n3 2 1 4\n输出：\n1",
)

# ================================================================ 挑战题 1：P1908
CH = CH(
    "逆序对", "P1908", "普及/提高-", "https://www.luogu.com.cn/problem/P1908",
    [P("给定一个长度为 n 的正整数序列。若 i &lt; j 且 aᵢ &gt; aⱼ，则称 (i, j) 是一个逆序对。求序列中逆序对的个数。"),
     P("输入格式：第一行一个整数 n；第二行 n 个整数，表示序列。<br>"
       "输出格式：一行一个整数，表示逆序对个数。"),
     P("数据范围：1 ≤ n ≤ 5×10⁵，1 ≤ aᵢ ≤ 10⁹。答案最大约 n(n−1)/2 ≈ 1.25×10¹¹，需用 64 位整数。")],
    hint=["值到 10⁹，下标放不下；但 n 只有 5×10⁵——能当下标的只有“排名”，不是数值本身。",
          "从左往右扫。读到第 i 个数时，只需要回答一句：前面已经出现过的数里，有多少个严格比它大？",
          "把“某个排名出现了几次”存进树状数组，前缀和就是“不超过某排名的元素个数”。"],
    idea=["<b>离散化。</b>把 a 拷贝一份排序去重，再用 <code>lower_bound</code> 把每个 a[i] 换成它在去重数组里的名次 1..tot。"
          "大小关系不变，而值域被压到 n 以内，可以当下标。O(n log n)。",
          "<b>树状数组的含义换成计数。</b>下标是名次，t 里存“这个名次出现了几次”。"
          "于是 <code>sum(rk)</code> = 已经出现过的、名次 ≤ rk 的元素个数。",
          "<b>逐位统计。</b>扫到第 i 个数时，前面已经有 i−1 个；其中 ≤ a[i] 的有 sum(rk) 个，"
          "剩下 (i−1) − sum(rk) 个都严格大于它，每一个都构成逆序对，累加。",
          "<b>然后把它记进去。</b><code>add(rk, 1)</code>。先查后改，不能颠倒。",
          "<b>复杂度与数值。</b>离散化 O(n log n)，统计 O(n log n)，n = 5×10⁵ 时约 2×10⁷ 次操作。"
          "ans 用 long long：最坏 1.25×10¹¹。相同元素不会互相构成逆序对，所以查的是 sum(rk)（含等号）。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;
int n, a[N], b[N], t[N];              // t 的下标是"名次"

int lowbit(int x) { return x & -x; }

void add(int i) {                     // 名次 i 的出现次数 +1
    for (; i <= n; i += lowbit(i)) ++t[i];
}

int sum(int i) {                      // 名次 <= i 的元素出现了几个
    int s = 0;
    for (; i > 0; i -= lowbit(i)) s += t[i];
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    for (int i = 1; i <= n; ++i) { cin >> a[i]; b[i] = a[i]; }

    sort(b + 1, b + n + 1);                          // 离散化：排序
    int tot = unique(b + 1, b + n + 1) - b - 1;      // 去重后值域缩到 1..tot

    long long ans = 0;
    for (int i = 1; i <= n; ++i) {
        int rk = lower_bound(b + 1, b + tot + 1, a[i]) - b;   // a[i] 的名次
        ans += (i - 1) - sum(rk);    // 前面 ≤ 它的有 sum(rk) 个，其余都严格大于它
        add(rk);                     // 再把它的名次记进去
    }
    cout << ans << "\n";
    return 0;
}''',
    explain=[
        ("b[i] = a[i]; sort(b + 1, b + n + 1)", "拷贝一份排序，原数组 a 不能动，后面还要按原顺序扫。"),
        ("unique(b + 1, b + n + 1) - b - 1", "去重后返回到新末尾的迭代器，减去首地址 b 再 −1 就是不同值的个数 tot。"
                                            "重复值共用一个名次，正好符合逆序对“严格大于”的语义。"),
        ("lower_bound(b + 1, b + tot + 1, a[i]) - b", "找 a[i] 在去重数组里的位置，得到 1..tot 的名次。"
                                                     "注意右端是 b + tot + 1，区间左闭右开。"),
        ("ans += (i - 1) - sum(rk)", "把“前面有多少个比我大”算出来。sum(rk) 数的是名次 ≤ rk 的，含相等元素。"),
        ("add(rk)", "计数型树状数组：只 +1，不传 v。先查后改，自己不会被算进 sum。"),
        ("i <= n 的循环上界", "名次只到 tot ≤ n，用 n 当上界完全安全，t 不会越界。"),
    ],
    pitfalls=["离散化时忘记去重，直接用 <code>lower_bound</code> 在未去重的数组里查：名次不唯一，"
              "重复元素的计数会错 → WA。",
              "<code>ans</code> 用 int：答案到 10¹¹，溢出成负数 → WA，小数据全对，大数据全挂。",
              "把 <code>sum(rk)</code> 改成 <code>sum(rk - 1)</code>：相等的元素被算成“比它大”，"
              "有重复值时答案偏大。",
              "先 <code>add(rk)</code> 再统计：自己也被数进去，每个数贡献少 1 或不稳定 → WA。",
              "数组只开到 10⁵（看 n 是 5×10⁵ 却没改）：越界 → RE 或随机 WA。三个数组都要 5×10⁵ 以上。"],
)

LESSONS = [LESSON(
    95, "树状数组",
    "用 lowbit 把前缀和切成 log n 段，让“改一个点”和“查一段和”都变成 O(log n)。"
    "一份 12 行的代码，换三种下标含义，就能做单点改区间和、区间改单点查、逆序对，再顺手学会在树状数组上二分。",
    65, ["树状数组", "逆序对", "区间修改"], "提高-",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》0x40 数据结构进阶：树状数组",
          "《算法竞赛入门笔记》树状数组与逆序对一节",
          "洛谷 P3374、P3368、P1908 题解区的高赞实现"],
)]
