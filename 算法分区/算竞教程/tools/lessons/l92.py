# -*- coding: utf-8 -*-
"""第 92 节 · 单调栈与单调队列"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P("单调栈与单调队列解决同一类核心问题：<b>把永远不可能成为答案的元素当场删掉</b>，"
             "从而让每个下标一生只进一次、出一次，把 O(n²) 或 O(nk) 的重复扫描压到均摊 O(n)。"))

SEC.append(P("本节拆成两组主题闭环：<b>① 手写数组栈与单调栈</b>（下一个更大元素 + 柱状图最大矩形），"
             "→ <b>② 双端队列 deque 与单调队列</b>（滑动窗口最值 + 单调队列优化 DP）。"))

SEC.append(Q("单调栈维护“还没等到答案的下标”；单调队列维护“当前窗口里还可能成为最值的下标”。"
             "两者核心只有两处差别：弹队尾用 &lt; 还是 ≤，以及队头何时算过期。"))

SEC.append(T(["任务", "结构", "弹出条件", "均摊代价"], [
    ["右边第一个更大元素", "单调栈，栈内值不增", "栈顶值 &lt; 当前值就弹", "O(n)"],
    ["柱状图中最大矩形", "单调栈，左右各跑一遍", "栈顶值 ≥ 当前值就弹", "O(n)"],
    ["长度 k 的窗口最值", "单调队列，队内值单调", "队尾更差就弹 + 队头过期就弹", "O(n)"],
    ["f[i] = a[i] + max f[j]", "单调队列，窗口 [i−R, i−L]", "队尾 f 更小就弹 + 队头出窗", "O(n)"],
]))

# ================================================================ 主题 1：单调栈
SEC.append(INTRO(
    "手写数组栈与单调栈：只留有希望的候选下标",
    what=[P("用全局静态数组 <code>stk[1..top]</code> 加指针 <code>top</code> 实现的栈（栈内只存<b>下标</b>），"
            "新元素入栈前先把栈顶“已被支配、再也用不上”的元素弹掉，使栈内下标对应的原值始终单调不增（或不减）。")],
    can=[L([
        "均摊 <code>O(n)</code> 求每个元素左/右边第一个更大（或更小）的位置；",
        "两遍（或一遍）扫描求柱状图最大矩形、二维最大全 1 子矩阵，以及所有子数组最值之和（贡献法）；",
        "数组放全局无函数调用与动态分配，比 <code>std::stack</code> 快 2~3 倍，稳过 <code>n = 3×10⁶</code>。",
    ])],
    frame=[
        C("const int MAXN = 3000005;\n"
          "int stk[MAXN], top = 0;                 // 全局数组不占调用栈，top=0 为空\n\n"
          "for (int i = 1; i <= n; ++i) {\n"
          "    while (top > 0 && a[stk[top]] < a[i]) {\n"
          "        ans[stk[top]] = i; --top;       // 先记答案再出栈\n"
          "    }\n"
          "    stk[++top] = i;                     // 存下标不存值\n"
          "}", "手写数组单调栈最小框架"),
        T(["组成部分", "含义 / 避坑要求"], [
            ["top = 0 表示空栈", "元素落在 stk[1..top]，stk[0] 空着不用；判空必须写 top &gt; 0，否则空栈误读 stk[0]"],
            ["stk[++top] = i", "先加后写；栈内必须存下标，存值无法输出位置且无法区分重复值"],
            ["全局或 static 声明", "n = 3×10⁶ 时 12 MB，开在 main 局部会爆 8 MB 评测机调用栈（RE）"],
            ["比 std::stack 快", "无封装调用且可按 stk[k] 回溯，3×10⁶ 规模下配合快读最稳"],
        ]),
        DIAG("matrix", cap="P5788 样例 a = 1 4 2 3 5：每一步之后栈里还剩谁",
             head_row=["第 i 步", "栈底", "栈顶"],
             rows=[["i=1　a=1", "1", ""],
                   ["i=2　a=4", "4", ""],
                   ["i=3　a=2", "4", "2"],
                   ["i=4　a=3", "4", "3"],
                   ["i=5　a=5", "5", ""]],
             note="栈里存的是下标，这里写出对应 a 值：从栈底到栈顶严格不增。每次弹出都当场定下一份答案，最终 ans = 2 5 4 5 0。"),
    ],
    cover="覆盖：手写数组栈 / top 指针 / 单调栈概念",
))

SEC.append(DERIVE(
    "支配关系逼出单调栈：为什么均摊 O(n) 且能定柱状图边界",
    [P("问题：对每个 <code>i</code> 向后暴力找第一个更大元素最坏 <code>O(n²)</code>，瓶颈在哪？为什么删掉无用候选后自然变成一个单调栈，且能用来求柱状图最大矩形？")],
    [("第一步：支配关系淘汰无用候选，逼出单调性与均摊 O(n)",
      [P("若 <code>i &lt; j</code> 且 <code>a[i] ≤ a[j]</code>，对任何更靠左的查询点，<code>j</code> 都比 <code>i</code> 更高且满足条件；"
         "反之从左往右扫到新元素 <code>a[i]</code> 时，栈里所有满足 <code>a[stk[top]] &lt; a[i]</code> 的下标都当场拿到右边第一个更大位置 <code>i</code>，此后绝不会再被用到，立刻出栈。")],
      [P("验证：每个下标进栈恰好 1 次、出栈至多 1 次，<code>while</code> 总执行次数 ≤ <code>n</code>，故总复杂度严格均摊 <code>O(n)</code>；求“严格大于”必须用 <code>&lt;</code>，相等元素不能提前弹掉。")]),
     ("第二步：反转不等号求左右第一个更矮，锁死柱状图最大矩形",
      [P("柱状图最大矩形的上边界若悬空，向上抬到覆盖区间最矮柱顶宽度不变、面积必增，故最优矩形一定以某根柱高 <code>h[i]</code> 为高。"
         "只需把单调栈不等号反转（弹 <code>≥ h[i]</code>），左右各扫一遍求第一个更矮位置 <code>L[i], R[i]</code>，面积即 <code>h[i] × (R[i] - L[i] - 1)</code>。")],
      [P("验证：首尾置 <code>h[0] = h[n+1] = 0</code> 哨兵即可兜底无更矮柱子的边界；等高柱子一起弹掉后由最靠左的一根算全宽，最大面积不会遗漏。")])],
    [P("<b>单调性不是假设，是被支配关系逼出来的</b>：弹掉再无价值的候选后，单调栈以均摊 <code>O(n)</code> 统一解决“最近更大/更小”与“左右边界矩形面积”。")],
    cover="覆盖：支配关系 / 均摊 O(n) / 柱状图边界定理",
    think=[
        ("柱状图结论里“最大矩形一定以某根柱子的高度为高”这句话为什么成立？如果矩形上方悬空，"
         "能不能往上抬？抬的过程中宽度会变吗？",
         "因为矩形的高度只能是它覆盖的那些柱子的最小高度："
         "如果矩形的上边界 y 严格低于覆盖区间内的最小柱高，"
         "就把上边界一路抬到那根最矮的柱子顶端——覆盖的列一根都没变，<b>宽度不动、高度变大</b>，"
         "面积只会变大。所以最优矩形的上边界一定正好卡在某根柱子的高度上，"
         "枚举“以 h<sub>i</sub> 为高”就够了，宽度自然被左右第一个更矮的柱子夹住。"
         "常见错路是把结论记成“一定以最高的柱子为高”——最优矩形完全可能是“很矮但很宽”的那个，"
         "高度由区间最矮的柱子决定；另一条是担心用 ≥ 弹掉等高的柱子会漏解，"
         "其实等高的那几根由最靠左的一根算全宽就够了，最大值不会漏。"),
        ("所有子数组最小值之和可以用 L、R 做贡献法。那“所有子数组最大值之和”呢？L、R 该怎么定义？",
         "完全对称：把每个子数组归给它的最大值，"
         "L<sub>i</sub> 取左边第一个<b>严格大于</b> h<sub>i</sub> 的位置，"
         "R<sub>i</sub> 取右边第一个<b>大于或等于</b> h<sub>i</sub> 的位置，"
         "答案 = Σ h<sub>i</sub> × (i − L<sub>i</sub>) × (R<sub>i</sub> − i)。"
         "注意等号的方向要跟着换：最小值版本是“左严格小于、右小于等于”，"
         "最大值版本就变成“左严格大于、右大于等于”，这样每个子数组只会归给它最靠右的那个最大值，"
         "不会重复计数。偷懒的等价做法是把所有数取负，用最小值版本算完再取负。"
         "常见错路是把最小值那套 L、R 定义原样照搬（左小右小于等于），"
         "相等的最大值会被两个位置各统计一次，答案偏大。"),
    ],
))

SEC.append(WALK(
    "例题 · 【模板】单调栈 · 右边第一个更大的元素",
    [P('例题 · 【模板】单调栈 · <a href="https://www.luogu.com.cn/problem/P5788" target="_blank" rel="noopener">洛谷 P5788</a> <span class="badge diff">普及/提高-</span> —— '
       '给定长 <code>n ≤ 3×10⁶</code> 的正整数数列（<code>aᵢ ≤ 10⁹</code>），对每个 <code>i</code> 输出其之后第一个严格大于 <code>aᵢ</code> 的元素下标（不存在输出 <code>0</code>）。'),
     C("输入：\n5\n1 4 2 3 5\n输出：\n2 5 4 5 0", "样例")],
    [("① 主循环：弹栈、记答案、入栈",
      [P("维护从栈底到栈顶对应值单调不增的下标栈：遇到 <code>a[i]</code>，把所有严格小于它的栈顶弹出并当场记下答案 <code>i</code>，再将 <code>i</code> 压栈。"),
       C(r'''for (int i = 1; i <= n; ++i) {
    while (top > 0 && a[stk[top]] < a[i]) {
        ans[stk[top]] = i;   // i 是它右边第一个更大的位置
        --top;
    }
    stk[++top] = i;
}''', "单调栈主循环"),
       DIAG("stack", cap="P5788 的 a = 1 4 2 3 5：i=5 的 5 一到，栈顶的 3（i=4）先被弹掉，接着 4（i=2）也被弹掉",
            items=["4（i=2）", "3（i=4）"], top=1, hl=[0, 1],
            note="被弹掉的每个下标都在这一刻拿到答案 5；弹干净后再压入 i=5。留在栈里的下标 ans 保持全局初值 0。")],
      [P("先写 <code>ans[stk[top]] = i</code> 再 <code>--top</code>，顺序反了会记错人；严格大于必须用 <code>&lt;</code> 而非 <code>&lt;=</code>。")]),
     ("② 3×10⁶ 规模快读与全局数组",
      [P("读入 300 万个正整数用逐字符快读，数组开 <code>MAXN = 3000005</code> 并放全局静态区。"),
       C(r'''inline int readInt() {
    int x = 0; char c = getchar();
    while (c < '0' || c > '9') c = getchar();
    while (c >= '0' && c <= '9') { x = x * 10 + (c - '0'); c = getchar(); }
    return x;
}''', "手写快读")],
      [P("<code>n = 3×10⁶</code> 时未关同步的 <code>cin</code> 极易 TLE，<code>readInt</code> + <code>printf</code> 更稳。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;
const int MAXN = 3000005;

int n, a[MAXN], ans[MAXN];
int stk[MAXN], top = 0;          // 手写栈：stk[1..top] 存下标，top = 0 是空

inline int readInt() {           // 3×10^6 个数，逐字符读比 cin 快 3 倍以上
    int x = 0; char c = getchar();
    while (c < '0' || c > '9') c = getchar();
    while (c >= '0' && c <= '9') { x = x * 10 + (c - '0'); c = getchar(); }
    return x;
}

int main() {
    n = readInt();
    for (int i = 1; i <= n; ++i) a[i] = readInt();

    for (int i = 1; i <= n; ++i) {
        while (top > 0 && a[stk[top]] < a[i]) {
            ans[stk[top]] = i;
            --top;
        }
        stk[++top] = i;
    }

    for (int i = 1; i <= n; ++i) printf("%d ", ans[i]);
    printf("\n");
    return 0;
}''', "完整代码")],
      [P("样例 <code>1 4 2 3 5</code> 输出 <code>2 5 4 5 0</code>；均摊 <code>O(n)</code>，数组占 <code>36 MB</code>。")])],
    [P("<b>竞赛用法</b>：凡涉及“最近更大/更小元素”“柱状图最大矩形”“子数组最值之和”，直接套单调栈；警惕存值不存下标、<code>&lt;</code>/<code>&lt;=</code> 混淆与 <code>3×10⁶</code> 爆栈。")],
    cover="覆盖：洛谷 P5788 / 单调栈（下一个更大元素）",
    tags=["模型：单调栈", "均摊 O(n)", "坑：弹的条件用 < 不用 <="],
    think=[
        ("把“第一个更大”改成“第一个不小于”（允许相等），弹栈条件该怎么变？"
         "举一组数据说明两种写法输出不同。",
         "把弹栈条件从 <code>a[stk[top]] &lt; a[i]</code> 改成 <code>a[stk[top]] &lt;= a[i]</code>"
         "，把等号也弹掉——因为“不小于”里“等于”也算，"
         "<code>a[i] = a[top]</code> 时 i 就是栈顶的答案，栈顶没有理由再等下去。"
         "数据 <code>1 4 4 5</code>：严格大于输出 <code>2 4 4 0</code>，"
         "改成不小于输出 <code>2 3 4 0</code>，差别只在第 2 个数——它会认位置 3 那个 4，"
         "而不是跳过等号去认位置 4 的 5。常见错路是只改了一半：题面读成“不小于”，"
         "代码里还是 <code>&lt;</code>，重复值处答案一律偏右（偏到后面更大的那个）；"
         "更糟的是把不等号方向记反，写成 <code>a[stk[top]] &gt; a[i]</code>，那维护的是递增栈，"
         "语义整个换了。"),
        ("“左边第一个更大”和“右边第一个更大”能不能一遍扫完同时求出来？需要几个栈、"
         "各自的方向是什么？",
         "能，一次从左往右的扫描就够，只要把答案改成<b>弹出时结算</b>：p 被 i 弹出时，"
         "右边第一个更大就是 i；而弹完后 p 下面的那个元素（也就是新的栈顶）"
         "正是 p 左边第一个更大的位置。一个栈同时给出 L 和 R，不用反着再扫一遍。"
         "本节柱状图那份代码之所以跑两遍，是因为它把“扫描到 i 时结算 L”和“反向扫描结算 R”分开了，"
         "两遍写法更好读。常见错路是以为必须开两个栈（一个从左、一个从右）"
         "——方向不同不等于栈要两份；另一条是忘了没被弹出的元素<b>没有右边界</b>，"
         "一遍写法里必须在末尾补一个高度 0 的哨兵把它们全部弹出来，否则 L、R 只填了一半。"
         "等号放在哪一侧还要跟题目语义对齐：柱状图两边都用 ≥ 也行（面积与归给谁无关），"
         "做贡献法时就必须一边严格一边不严格。"),
    ],
))

SEC.append(WALK(
    "用法 · 柱状图最大矩形：左右各找第一个更矮的，宽度被夹住",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4147" target="_blank" rel="noopener">洛谷 P4147 玉蟾宫</a> <span class="badge diff">提高+/省选-</span> —— '
       '一维核心模型为给 <code>n</code> 根柱高 <code>hᵢ</code> 求最大矩形面积（二维玉蟾宫即把每行向上连续 <code>F</code> 的个数当柱高、逐行套本模型，总 <code>O(NM)</code>）。'),
     C("输入：6\n2 1 5 6 2 3\n输出：10", "一维柱状图样例")],
    [("① 左边界单调栈：弹掉 ≥ h[i]，栈顶即左边第一个更矮",
      [P("首尾留 <code>h[0] = h[n+1] = 0</code> 哨兵；从左往右维护高度递增栈，弹完后栈顶就是 <code>L[i]</code>（空栈则为 <code>0</code>）。"),
       C(r'''for (int i = 1; i <= n; ++i) {
    while (!stk.empty() && h[stk.back()] >= h[i]) stk.pop_back();
    L[i] = stk.empty() ? 0 : stk.back();
    stk.push_back(i);
}''', "求左边界 L[i]"),
       DIAG("array", cap="柱状图 h = 2 1 5 6 2 3：以第 3 根柱子为高能伸多宽",
            cells=["2", "1", "5", "6", "2", "3"],
            idx=False, hl=[2], marks={1: "L = 2", 4: "R = 5"},
            note="以第 3 根（高 5）为高时，左边第一个更矮是第 2 根、右边是第 5 根，宽度 5 − 2 − 1 = 2，面积 10。")],
      [P("与上一题完全镜像：不等号反向并带等号，确保等高柱子由最左一根算满宽度。")]),
     ("② 清空栈求右边界，用 long long 结算最大面积",
      [P("清空栈后从右往左同理求 <code>R[i]</code>（空栈为 <code>n + 1</code>），枚举每根柱子取 <code>max((ll)h[i] * (R[i] - L[i] - 1))</code>。"),
       C(r'''stk.clear();
for (int i = n; i >= 1; --i) {
    while (!stk.empty() && h[stk.back()] >= h[i]) stk.pop_back();
    R[i] = stk.empty() ? n + 1 : stk.back();
    stk.push_back(i);
}
ll best = 0;
for (int i = 1; i <= n; ++i)
    best = max(best, (ll)h[i] * (R[i] - L[i] - 1));''', "右边界与面积统计")],
      [P("两遍之间漏写 <code>stk.clear()</code> 会污染右边界；宽 <code>R[i] - L[i] - 1</code> 减 1 排除两根矮柱，且乘积可达 <code>10¹⁴</code> 必须转 <code>long long</code>。")]),
     ("③ 完整程序（含一遍扫描与二维拓展提示）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

int main() {
    int n;
    cin >> n;
    vector<int> h(n + 2, 0);                 // h[0] 与 h[n+1] 是高度 0 的哨兵
    for (int i = 1; i <= n; ++i) cin >> h[i];

    vector<int> L(n + 2), R(n + 2), stk;
    stk.reserve(n + 2);

    for (int i = 1; i <= n; ++i) {
        while (!stk.empty() && h[stk.back()] >= h[i]) stk.pop_back();
        L[i] = stk.empty() ? 0 : stk.back();
        stk.push_back(i);
    }
    stk.clear();
    for (int i = n; i >= 1; --i) {
        while (!stk.empty() && h[stk.back()] >= h[i]) stk.pop_back();
        R[i] = stk.empty() ? n + 1 : stk.back();
        stk.push_back(i);
    }

    ll best = 0;
    for (int i = 1; i <= n; ++i)
        best = max(best, (ll)h[i] * (R[i] - L[i] - 1));
    cout << best << "\n";
    return 0;
}''', "柱状图最大矩形完整程序")],
      [P("总复杂度 <code>O(n)</code>；也可从 <code>0</code> 扫到 <code>n+1</code> 在弹出时顺便结算左右边界省掉两个数组。二维地图（如 P4147）逐行累加连续 <code>F</code> 高度再跑本程序即 <code>O(nm)</code>。")])],
    [P("<b>竞赛用法</b>：一维柱状图最大矩形、二维最大全 1/全 F 子矩阵，本质都是求左右第一个更矮位置，牢记减 1、<code>clear()</code> 与 <code>long long</code>。")],
    cover="覆盖：柱状图最大矩形 / 左右第一个更矮 / 哨兵 / long long",
    tags=["模型：柱状图最大矩形", "均摊 O(n)", "坑：面积要转 long long"],
))

# ================================================================ 主题 2：双端队列与单调队列
SEC.append(INTRO(
    "deque（双端队列）与单调队列：两端都能删的滑动窗口容器",
    what=[P("<code>std::deque</code> 是支持两端 <code>O(1)</code> 增删与取值的双端队列；"
            "在滑动窗口里用队尾弹掉更差候选、用队头弹掉滑出窗口的过期下标，即构成<b>单调队列</b>（队列里必须存<b>下标</b>）。")],
    can=[L([
        "均摊 <code>O(n)</code> 维护定长滑动窗口的最小值或最大值，耗时与窗口长度 <code>k</code> 无关；",
        "把 <code>f[i] = a[i] + max{ f[j] : i-R ≤ j ≤ i-L }</code> 类定长窗口 DP 转移从 <code>O(nR)</code> 压到 <code>O(n)</code>；",
        "卡常场景下可用静态手写数组 <code>int q[N], head = 0, tail = -1;</code> 零开销替代 <code>deque</code>。",
    ])],
    frame=[
        C("deque<int> q;                                     // 必须存下标\n"
          "for (int i = 0; i < n; ++i) {\n"
          "    while (!q.empty() && a[q.back()] >= a[i]) q.pop_back();  // 弹队尾更差\n"
          "    q.push_back(i);\n"
          "    while (q.front() <= i - k) q.pop_front();                // 弹队头过期\n"
          "    if (i >= k - 1) ans.push_back(a[q.front()]);             // 读队头最值\n"
          "}", "单调队列最小框架"),
        T(["接口 / 要素", "含义与避坑要求"], [
            ["push_back / pop_back", "队尾进出，维护“值单调”一侧；最大值与最小值仅差 >= 与 <= 一个符号"],
            ["push_front / pop_front", "队头进出，淘汰滑出左边界的过期下标（这是 stack 做不到的）"],
            ["front() / back()", "O(1) 取两端；空队列上调用是未定义行为，必须先判 !q.empty()"],
            ["必须存下标", "只存值就无法判断队头是否仍落在当前窗口 [i-k+1, i] 内"],
            ["手写数组替代", "定长窗口极限卡常时用 int q[N], head, tail 比 deque 常数更小"],
        ]),
    ],
    cover="覆盖：deque 接口 / 存下标 / 单调队列骨架",
    think=[
        ("滑动窗口求最值时，如果 k 接近 n，单调队列还是 O(n) 吗？它省下的到底是哪部分工作？",
         "还是 O(n)。复杂度与 k 无关：每个下标入队 1 次、出队至多 1 次，总操作 ≤ 2n，"
         "k 是 10 还是 10<sup>6</sup> 都一样。"
         "但它省下的是“同一个元素被相邻的多个窗口重复比较”那部分：k 接近 n 时窗口只有 n−k+1 个，"
         "暴力总共才 (n−k+1)·k ≈ n 次，单调队列反而显不出优势；优势最大的是 k ≈ n/2，"
         "那时暴力约 n²/4，队列仍是 2n。"
         "常见错路是以为“k 大时队列会退化”或“队列长度是 k 所以复杂度带 k”——队列里最多 k 个元素，"
         "但每个元素一生只进出一次；反过来也有人以为 k 接近 n 时必须换 ST 表，其实没有必要。"),
    ],
))

SEC.append(DERIVE(
    "单调队列的三步逻辑：队尾支配、队头过期与 DP 窗口转移",
    [P("问题：窗口 <code>[i-k+1, i]</code> 右移时，为什么队尾淘汰和队头淘汰互不干扰？迁移到 DP 转移 <code>[i-R, i-L]</code> 时边界又该如何对齐？")],
    [("第一步：队尾维护单调（比新元素差且早过期），队头维护时效（≤ i-k 出窗）",
      [P("求最小值时，若 <code>a[q.back()] ≥ a[i]</code>，队尾既不更小又比 <code>i</code> 更早离开窗口，永远不可能再当最值，直接退休；"
         "队列下标严格递增，因此滑出左端 <code>i - k + 1</code> 的过期元素只可能出现在队头，用 <code>q.front() &lt;= i - k</code> 弹出即可。")],
      [P("验证：差一个等号写成 <code>q.front() &lt; i - k</code> 会少弹一轮（如 <code>n=2, k=1</code> 时队头 0 赖着不走）；每个下标至多进出一次，总复杂度 <code>O(n)</code> 与 <code>k</code> 无关。")]),
     ("第二步：DP 转移窗口 [i-R, i-L] 的入队时机与不可达过滤",
      [P("转移 <code>f[i] = a[i] + max{ f[j] : i-R ≤ j ≤ i-L }</code> 中，候选区间随 <code>i</code> 右移且宽度恒定："
         "每轮 <code>i</code> 新获得合法资格的候选恰好是 <code>j = i - L</code>（且需满足 <code>f[j] != NEG</code>），过期淘汰的是 <code>q.front() &lt; i - R</code>（等于 <code>i - R</code> 正好跳 <code>R</code> 格仍合法）。")],
      [P("验证：绝不能把起点 <code>0</code> 提前塞入队列，否则 <code>i &lt; L</code> 时会出现非法短跳；<code>NEG</code> 应设为 <code>LLONG_MIN / 4</code> 防止加负数下溢成正数。")])],
    [P("<b>单调队列 = 队尾支配淘汰 + 队头过期淘汰</b>；看清“何时入队、何时出窗、是否合法”三件事，滑动窗口与单调队列优化 DP 共用同一套 O(n) 骨架。")],
    cover="覆盖：单调队列两类淘汰 / 过期边界 / DP 优化窗口",
    think=[
        ("把 dp<sub>i</sub> = min{ dp<sub>j</sub> + (sum<sub>i</sub> − sum<sub>j</sub>)² } 的转移"
         "也交给单调队列，为什么不行？这类式子需要什么额外条件（决策单调性 / 凸性）"
         "才能用队列维护？",
         "不行。先把式子展开：<code>dp<sub>j</sub> + (s<sub>i</sub> − s<sub>j</sub>)² = s<sub>i"
         "</sub>² + (dp<sub>j</sub> + s<sub>j</sub>²) − 2·s<sub>i</sub>·s<sub>j</sub></code>，"
         "对固定的 j 它是 s<sub>i</sub> 的一次函数，斜率 −2s<sub>j</sub>、"
         "截距 dp<sub>j</sub> + s<sub>j</sub>²。单调队列能用的前提是“谁更优只看元素自身的值”，"
         "可这里两个 j 谁更优取决于当前查询的 s<sub>i</sub>——而且候选集合是 [1, i−1] 只增不减，"
         "根本不是定长滑动窗口。这类式子要用<b>斜率优化</b>：维护一个下凸包，"
         "队头按“两条直线的交点是否已越过 s<sub>i</sub>”弹，队尾按叉积弹，"
         "s<sub>i</sub> 不单调时还要在凸包上二分。"
         "常见错路是把“min + 平方”直接当滑动窗口最值套单调队列，"
         "队头弹出的元素过几步可能又变回最优，答案偏大；另一条是老老实实写 O(n²)，"
         "n = 10<sup>5</sup> 时 10<sup>10</sup> 次转移直接 TLE。"),
        ("窗口里如果要同时维护“最大值”和“最大值出现的次数”，单调队列还够用吗？为什么？",
         "够用，但必须改一处：弹队尾时<b>只弹严格更小的</b>（把 <code>&gt;=</code> 换成 <code>&gt;"
         "</code>），让等大的元素全部留在队列里。这样队列仍然非增，队头是最大值，"
         "而从队头开始连续的那一段等值元素，个数就是最大值出现的次数——过期只可能发生在队头，"
         "弹掉最左边那个就自然少一次。如果照本节求最值的习惯用 <code>&gt;=</code> 把等号弹掉，"
         "旧的最大值出现位置被删，计数一定偏小，而且只在有重复最大值的数据上错。常见错路是硬扛："
         "要么用 multiset 每窗口 O(log k)（能过但慢一个 log），"
         "要么想靠“记录最大值和它第一次出现的位置”蒙过去，窗口里有多个并列最大值时立刻错。"),
    ],
))

SEC.append(WALK(
    "用法 · 滑动窗口最值：单调队列三步，代价与窗口长度无关",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1886" target="_blank" rel="noopener">洛谷 P1886 滑动窗口</a> <span class="badge diff">普及/提高-</span> —— '
       '给长 <code>n ≤ 10⁶</code> 的序列与窗口长度 <code>k</code>，从左到右输出每个长度 <code>k</code> 窗口的最小值与最大值（求最大值仅把队尾 <code>>=</code> 换 <code><=</code>）。'),
     C("输入：8 3\n1 3 -1 -3 5 3 6 7\n输出（最小值）：-1 -3 -3 -3 3 3", "样例")],
    [("① 三步骨架：弹队尾 → 入队 → 弹队头 → 读队头",
      [P("先弹队尾不小于当前值的下标，再压入当前下标，再从队头弹掉滑出窗口的下标。"),
       C(r'''deque<int> q;                    // 存下标；对应值从队头到队尾单调递增
for (int i = 0; i < n; ++i) {
    while (!q.empty() && a[q.back()] >= a[i]) q.pop_back();  // ① 队尾更差的永久退休
    q.push_back(i);
    while (q.front() <= i - k) q.pop_front();                // ② 滑出窗口的从队头退休
    if (i >= k - 1) cout << a[q.front()] << " ";             // ③ 窗口满 k 个才有答案
}''', "滑动窗口三步骨架"),
       DIAG("flow", cap="滑动窗口的三步加一个输出条件：顺序不能换", items=[
           "窗口 [i−k+1, i] 右移一格：右边进来一个 i，左边最多出去一个",
           {"c": "while (!q.empty() && a[q.back()] >= a[i]) q.pop_back();",
            "t": "① 队尾比新元素更差的永久退休：既不更小、又更早过期"},
           {"c": "q.push_back(i);", "t": "② 新下标入队。存下标不存值——存了值就判断不出过期"},
           {"c": "while (q.front() <= i - k) q.pop_front();", "t": "③ 队头过期：窗口左端是 i−k+1，写成 < 就少弹一轮"},
           {"q": "i >= k - 1 ？", "yes": "输出 a[q.front()]，它就是当前窗口的最小值", "no": "窗口还没满 k 个，不输出"},
       ]),
       DIAG("queue", cap="滑动窗口 k=3、a = 1 3 −1 −3 5 3 6 7：走到 i=4 时队列里只剩 −3（i=3）和 5（i=4），队头 −3 就是窗口 [2,4] 的最小值",
            items=["−3（i=3）", "5（i=4）"], head=0, tail=1, hl=[0],
            note="队头到队尾值单调递增；i=3 的 −3 把 −1 弹掉，窗口左端 i−k+1 = 2，i=3 仍在窗内。")],
      [P("先弹队尾再入队，队列始终只含有效候选；等号也弹保留更新的下标，活得更久。")]),
     ("② 过期等号与输出边界辨析",
      [P("窗口左端为 <code>i - k + 1</code>，因此 <code>q.front() &lt;= i - k</code> 必须带等号；0 基下标下满窗条件为 <code>i &gt;= k - 1</code>；求最大值只把队尾 <code>&gt;=</code> 改为 <code>&lt;=</code>。"),
       C(r'''while (q.front() <= i - k) q.pop_front();      // 写成 < 会少弹一轮
if (i >= k - 1) cout << a[q.front()] << " ";   // 写成 > 会少输出第一个窗口''', "两处最易错边界"),
       DIAG("compare", cap="过期条件差一个等号：n = 2, k = 1, a = 3 5",
            left=("q.front() < i - k（少弹一轮）", [
                "i = 1 时 0 < 0 不成立，队头 0 赖着不走",
                "输出的仍是 a[0] = 3",
                "答案变成 3 3"]),
            right=("q.front() <= i - k（正好）", [
                "i = 1 时 0 <= 0 成立，队头 0 被弹掉",
                "输出的换成 a[1] = 5",
                "答案 3 5"]),
            note="k = 1 时窗口只有一格，上一格必须弹掉；大数据下少弹一轮表现为窗口最值偶发偏小/偏大。")],
      [P("用 <code>n = 2, k = 1</code> 一测就能立刻抓出 <code>&lt;</code> 与 <code>&lt;=</code> 的边界错。")]),
     ("③ 完整程序：输出每个长度 k 窗口的最小值",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    deque<int> q;
    for (int i = 0; i < n; ++i) {
        while (!q.empty() && a[q.back()] >= a[i]) q.pop_back();
        q.push_back(i);
        while (q.front() <= i - k) q.pop_front();
        if (i >= k - 1) cout << a[q.front()] << " ";
    }
    cout << "\n";
    return 0;
}''', "完整程序")],
      [P("均摊 <code>O(n)</code> 且与 <code>k</code> 无关，比 <code>multiset</code> 的 <code>O(n log k)</code> 快约 20 倍；样例输出 <code>-1 -3 -3 -3 3 3</code>。")])],
    [P("<b>竞赛用法</b>：定长滑动窗口最值首选单调队列，<code>O(n)</code> 时间、<code>O(k)</code> 空间；严防漏弹队头、少等号与空队列读 <code>front()</code>。")],
    cover="覆盖：单调队列 / 滑动窗口最值 / 洛谷 P1886",
    tags=["模型：单调队列", "均摊 O(n)", "坑：过期条件不能少一个等号"],
))

SEC.append(WALK(
    "用法 · 单调队列优化 DP：把 O(nR) 的 max 压成 O(1)",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2627" target="_blank" rel="noopener">洛谷 P2627 Mowing the Lawn G</a> <span class="badge diff">提高+/省选-</span> —— '
       '核心转移形如 <code>f[i] = a[i] + max{ f[j] : i-R ≤ j ≤ i-L }</code>（P2627 中把连续选不超过 <code>K</code> 头牛写成长度 <code>K+1</code> 窗口上的 <code>dp[j]-sum[j]</code> 最值，总 <code>O(N)</code>）。'),
     C("输入（走廊跳格模型 n L R）：\n5 2 3\n1 2 3 4 5\n输出：8", "样例（f0=0, f2=2, f3=3, f4=6, f5=8）")],
    [("① 入队时机：每轮只让新合法的 j = i - L 入队",
      [P("起点 <code>f[0] = 0</code>，其余初始化为 <code>NEG = LLONG_MIN / 4</code>。不要提前把 <code>0</code> 塞入队列，等 <code>i == L</code> 时它会随 <code>j = i - L</code> 自动入队。"),
       C(r'''if (i - L >= 0 && f[i - L] != NEG) {
    while (!q.empty() && f[q.back()] <= f[i - L]) q.pop_back();
    q.push_back(i - L);
}''', "按时机入队并过滤不可达状态"),
       DIAG("flow", cap="单调队列优化 DP：入队、出队、转移，三件事的顺序就是全部", items=[
           "f[0] = 0，队列空。不要把 0 提前塞进去——j 要满足 j ≤ i−L 才允许跳到 i",
           {"c": "if (i - L >= 0 && f[i - L] != NEG) { 弹队尾; q.push_back(i - L); }",
            "t": "① 每轮新获得资格的候选恰好一个：j = i−L（i = L 那一轮起，起点 0 自动进队）"},
           {"c": "while (!q.empty() && q.front() < i - R) q.pop_front();",
            "t": "② j < i−R 的跳得太远、够不到 i；j = i−R 正好跳 R 格，合法，不能弹"},
           {"q": "队列非空 ？", "yes": "f[i] = f[q.front()] + a[i]：队头就是 [i−R, i−L] 里 f 最大的那个 j",
            "no": "f[i] 保持 NEG —— 这一格跳不到"},
           "i 走到 n 结束；f[n] 仍是 NEG 就输出 −1",
       ])],
      [P("不可达状态 <code>NEG</code> 绝不能入队，否则加上 <code>a[i]</code> 会破坏 <code>f[n] == NEG</code> 判无解逻辑。")]),
     ("② 出队与 O(1) 转移：保留 j = i - R 合法边界",
      [P("弹掉 <code>q.front() &lt; i - R</code> 后，若队列非空则直接用队头 <code>O(1)</code> 转移 <code>f[i] = f[q.front()] + a[i]</code>。"),
       C(r'''while (!q.empty() && q.front() < i - R) q.pop_front();
if (!q.empty()) f[i] = f[q.front()] + a[i];''', "出队与队头 O(1) 转移")],
      [P("<code>q.front() &lt; i - R</code> 不能写成 <code>&lt;=</code>，否则正好跳 <code>R</code> 格的合法决策会被误删。")]),
     ("③ 完整程序：单调队列优化 DP",
      [C(r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
const ll NEG = LLONG_MIN / 4;            // "不可达"标记，加 a[i] 也不会溢出

int main() {
    int n, L, R;
    cin >> n >> L >> R;
    vector<ll> a(n + 1), f(n + 1, NEG);
    for (int i = 1; i <= n; ++i) cin >> a[i];

    f[0] = 0;                            // 起点，得分为 0
    deque<int> q;                        // 存下标 j，f 值从队头到队尾单调递减

    for (int i = 1; i <= n; ++i) {
        if (i - L >= 0 && f[i - L] != NEG) {
            while (!q.empty() && f[q.back()] <= f[i - L]) q.pop_back();
            q.push_back(i - L);
        }
        while (!q.empty() && q.front() < i - R) q.pop_front();
        if (!q.empty()) f[i] = f[q.front()] + a[i];
    }
    cout << (f[n] == NEG ? -1 : f[n]) << "\n";
    return 0;
}''', "完整程序")],
      [P("每个下标至多进出一次，转移从 <code>O(R)</code> 降到 <code>O(1)</code>，总复杂度 <code>O(n)</code>；样例输出 <code>8</code>。")])],
    [P("<b>竞赛用法</b>：DP 转移出现随 <code>i</code> 单调右移的定长区间最值 <code>max/min{ f[j] : i-R ≤ j ≤ i-L }</code>，直接单调队列优化至 <code>O(n)</code>。")],
    cover="覆盖：单调队列优化 DP / 入队时机 i−L / 出队 i−R / 洛谷 P2627",
    tags=["模型：单调队列优化 DP", "O(n)", "坑：入队时机与 NEG"],
))

# ================================================================ 易错与复现
SEC.append(WARN("这一节的 8 种典型错法（含症状）", [
    "<b>WA，答案整体错位一格</b>。—— 单调栈里存了值而不是下标。一旦出现重复值，或者题目要求输出位置，就彻底失效。",
    "<b>WA，只在有重复值的数据上错</b>。—— 求“第一个严格大于”却写成 <code>while (a[stk[top]] &lt;= a[i])</code>。"
    "相等的候选被提前弹掉，答案会记成一个“不大于它”的位置。样例通常没有重复值，看不出来。",
    "<b>WA，窗口答案偶尔偏小</b>。—— 滑动窗口忘了弹队头，或者过期条件写成 <code>q.front() &lt; i - k</code>。"
    "过期的元素还霸着队头，后面几个窗口全部被一个“幽灵”污染。用 n=2, k=1, a=3 5 一试就知道。",
    "<b>WA，第一行少输出一个数</b>。—— 输出条件写成 <code>i &gt; k - 1</code>，应该是 <code>i &gt;= k - 1</code>。",
    "<b>TLE，明明复杂度是 O(n)</b>。—— 3×10<sup>6</sup> 的输入用 cin 却没关同步；"
    "或者把“弹队尾”写成了每次扫一遍窗口找最小值（那就退回 O(nk)）。",
    "<b>RE（数组越界）</b>。—— MAXN 开成 10<sup>6</sup> 而 n 到 3×10<sup>6</sup>；"
    "或者空队列时调用 <code>q.front()</code>（<code>deque</code> 空时取值是未定义行为，多数时候读到垃圾值）。",
    "<b>WA，第二组数据开始全错</b>。—— 多测没有清空栈 / 队列 / top 指针。上组数据的残留让第一组之后的答案全歪。",
    "<b>WA，大测试点变成负数</b>。—— 柱状图面积写成 <code>h[i] * (R[i] - L[i] - 1)</code> 而没转 long long，"
    "10<sup>9</sup> 乘 10<sup>5</sup> 直接溢出成负数。",
]))

SEC.append(REPRO("关掉页面，从空文件把 P5788 的完整代码敲一遍并提交到洛谷。",
                 "改一改 ①：输入 <code>4\n1 4 4 5</code>，正确答案是 <code>2 4 4 0</code>。"
                 "把弹栈条件 <code>&lt;</code> 改成 <code>&lt;=</code>，答案变成 <code>2 3 4 0</code>——"
                 "亲手看清“严格大于”只差这一个等号。",
                 "改一改 ②：把栈里存的下标改成存值（<code>stk[++top] = a[i]</code>），"
                 "再用它当答案数组的下标——<code>ans[stk[top]]</code> 立刻越界（RE）。答案要的是位置，所以只能存下标。",
                 "改一改 ③：滑动窗口输入 <code>2 1</code> / <code>3 5</code>，正确输出 <code>3 5</code>；"
                 "把 <code>q.front() &lt;= i - k</code> 改成 <code>q.front() &lt; i - k</code>，输出变成 <code>3 3</code>。",
                 "改一改 ④：DP 的入队下标从 <code>i - L</code> 改成 <code>i - L - 1</code>，"
                 "允许的步长整体变成 L+1 … R+1——最小的那一步 L 被禁掉了。用 L=2, R=3 的数据跑一下，"
                 "答案可能变大、可能变小、也可能直接变成 -1。"))

# ================================================================ 数学补给
M = MATH("均摊、笛卡尔树与贡献法", [
    P("<b>均摊 O(n) 怎么证。</b>用会计法：给元素 i 进栈时预存 2 次操作额度，一次用于将来出栈、一次用于本次比较。"
      "while 循环每弹一个元素就消耗掉它进栈时存下的额度，所以 n 次扫描中 while 体执行总次数 ≤ n。"
      "单次 while 最坏 O(n)，但 n 次合计 O(n)——这就是“均摊”与“最坏”的区别。"),
    P("<b>滑动窗口同理。</b>n 个下标各入队 1 次、出队至多 1 次，总代价 ≤ 2n，与 k 无关。"
      "对比 multiset 的 O(n log k)：k = 10<sup>6</sup> 时 log k ≈ 20，等于凭空多 20 倍常数。"),
    P("<b>笛卡尔树。</b>把 L<sub>i</sub>、R<sub>i</sub>（左右第一个更矮）当作父子关系，单调栈恰好建出一棵二叉树："
      "节点 i 的子树区间正好是 (L<sub>i</sub>, R<sub>i</sub>)，子树大小 = R<sub>i</sub> − L<sub>i</sub> − 1。"
      "于是“以 h<sub>i</sub> 为高的最大矩形” = h<sub>i</sub> × 子树大小——柱状图问题就是笛卡尔树上的“高度 × 子树大小”。"
      "等高柱子怎么挂都不影响面积。"),
    P("<b>贡献法（本节 tag 里的第三件事）。</b>要求“所有子数组的最小值之和”，必须让每个子数组只归属一个最小值，"
      "否则等高元素会被重复计数。规则：L<sub>i</sub> 取左边第一个<b>严格小于</b> h<sub>i</sub> 的位置，"
      "R<sub>i</sub> 取右边第一个<b>小于或等于</b> h<sub>i</sub> 的位置——于是每个子数组归给它最靠右的最小值。"),
    P("按这个规则，以 h<sub>i</sub> 为最小值的子数组个数 = (i − L<sub>i</sub>) × (R<sub>i</sub> − i)："
      "左端点可选 L<sub>i</sub>+1 … i 共 i − L<sub>i</sub> 种，右端点可选 i … R<sub>i</sub>−1 共 R<sub>i</sub> − i 种。"
      "答案 = Σ h<sub>i</sub> × (i − L<sub>i</sub>) × (R<sub>i</sub> − i)。注意这里是“左小于、右小于等于”的"
      "<b>不对称</b>写法；柱状图求面积时两边都用 ≥ 也对，因为面积与“归给谁”无关。"),
    P("<b>量级感受。</b>n = 3×10<sup>6</sup> 时，O(n²) 是 9×10<sup>12</sup> 次比较，1 GHz 也要两小时；"
      "O(n) 是 3×10<sup>6</sup> 次。同一道题，两个复杂度之间差的是“能不能交”。"),
    T(["式子", "含义", "典型用途"], [
        ["R<sub>i</sub> − L<sub>i</sub> − 1", "以 h<sub>i</sub> 为高的矩形宽度", "柱状图最大矩形"],
        ["(i − L<sub>i</sub>) × (R<sub>i</sub> − i)", "以 h<sub>i</sub> 为最小值的子数组个数", "所有子数组最小值之和"],
        ["Σ (i − L<sub>i</sub>)(R<sub>i</sub> − i)", "应等于子数组总数 n(n+1)/2", "贡献法写完后的自检"],
    ]),
])

# ================================================================ 自测清单
CHECK = [
    "能默写求“右边第一个更大元素”的 4 行核心代码，并说清被弹出的元素为什么再也用不上。",
    "能说清为什么总复杂度是均摊 O(n)，而不是“最坏 O(n²)”。",
    "能写出柱状图最大矩形的 L/R 数组，并说清弹栈写成 ≥ 和写成 &gt; 都得到正确答案的原因。",
    "能默写滑动窗口最小值的三步（弹尾、弹头、输出），并指出每一步对应哪类错误。",
    "知道 deque 里为什么必须存下标，以及什么时候该换手写数组。",
    "能把 f<sub>i</sub> = a<sub>i</sub> + max{f<sub>j</sub>} 的转移改成单调队列版本，并说清入队时机为什么是 i−L。",
    "拿到一道“区间最值 + 单调移动”的题，能判断该用单调队列还是 ST 表 / 线段树，理由是什么。",
]

# ================================================================ 挑战题 2：P2216
CH2 = CH(
    "理想的正方形", "P2216", "提高-/提高", "https://www.luogu.com.cn/problem/P2216",
    [P("给定一个 a × b 的非负整数矩阵，请找出一个 n × n 的正方形区域，"
       "使这个区域内<b>最大值与最小值的差</b>尽可能小。输出这个最小差值。"),
     P("输入格式：第一行三个整数 a、b、n（2 ≤ a, b ≤ 1000，n ≤ a，n ≤ b，n ≤ 100）；"
       "接下来 a 行，每行 b 个非负整数，相邻两数之间一个空格。矩阵中所有数都不超过 10⁹。"),
     P("输出格式：一行一个整数，表示所有 n × n 正方形区域中「最大值 − 最小值」的最小值。"),
     P("<b>样例输入</b><br><code>5 4 2<br>1 2 5 6<br>0 17 16 0<br>16 17 2 1<br>2 10 2 1<br>1 2 2 2</code><br>"
       "<b>样例输出</b><br><code>1</code><br>"
       "样例解释：右下角的 2 × 2 方块是 {2,1;2,2}，最大 2 最小 1，差为 1，已经是最小可能值。")],
    hint=["先降到一维想：一条长度为 b 的数列，滑一个长度 n 的窗口，求每个窗口的最大值和最小值——"
          "这是本节刚学的单调队列，O(b)。",
          "二维怎么办？先<b>只在每一行内</b>滑一次，得到 rowmax[i][j] = 第 i 行第 j−n+1..j 列的最大值。"
          "接着把 rowmax 竖着看：每一列再滑一个长度 n 的窗口，拼起来正好是 n × n 方块的最大值。",
          "最大值和最小值要用两套单调队列，弹出方向相反，绝不能共用一个。"],
    idea=["<b>① 暴力为什么不行。</b>共 (a−n+1)(b−n+1) 个方块，每个求最值 O(n²)，"
          "最坏 10⁶ × 10⁴ = 10¹⁰。",
          "<b>② 二维最值可以拆成两次一维。</b>关键性质：n × n 方块的最大值 = 「每一行的窗口最大值」再对这 n 个值取最大；"
          "最小值同理。因为 max 和 min 都满足结合律，可以分方向做。",
          "<b>③ 第一次（横向）。</b>对每一行做长度 n 的单调队列，得到 rowmax[i][j]、rowmin[i][j]："
          "表示第 i 行以 j 结尾的长度 n 区间的最值。总代价 O(ab)。",
          "<b>④ 第二次（纵向）。</b>固定列 j，把 rowmax[1..a][j] 当成一个序列，再做一次长度 n 的单调队列，"
          "就得到以 (i, j) 为右下角的 n × n 方块的最大值；rowmin 同样处理后得到最小值。总代价还是 O(ab)。",
          "<b>⑤ 统计答案。</b>i ≥ n 且 j ≥ n 时（方块才凑得满）用 max − min 更新答案。",
          "<b>⑥ 复杂度。</b>两次 O(ab) 的滑动窗口，a、b ≤ 1000 时约 2×10⁶ 次队列操作，"
          "比暴力快 4 个数量级。三个 1005 × 1005 的 int 数组约 12 MB，放全局。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1005;
int A, B, n;
static int v[MAXN][MAXN];
static int rmin[MAXN][MAXN], rmax[MAXN][MAXN];

int main() {
    scanf("%d%d%d", &A, &B, &n);
    for (int i = 1; i <= A; ++i)
        for (int j = 1; j <= B; ++j) scanf("%d", &v[i][j]);

    // 第一遍：每行内部滑动窗口，rmin/rmax[i][j] 表示第 i 行 [j-n+1, j] 的最值
    for (int i = 1; i <= A; ++i) {
        deque<int> qmin, qmax;
        for (int j = 1; j <= B; ++j) {
            while (!qmin.empty() && v[i][qmin.back()] >= v[i][j]) qmin.pop_back();
            qmin.push_back(j);
            if (qmin.front() <= j - n) qmin.pop_front();
            while (!qmax.empty() && v[i][qmax.back()] <= v[i][j]) qmax.pop_back();
            qmax.push_back(j);
            if (qmax.front() <= j - n) qmax.pop_front();
            rmin[i][j] = v[i][qmin.front()];
            rmax[i][j] = v[i][qmax.front()];
        }
    }

    // 第二遍：每一列上对 rmin/rmax 再做一次长度为 n 的滑动窗口
    int ans = INT_MAX;
    for (int j = n; j <= B; ++j) {
        deque<int> qmin, qmax;
        for (int i = 1; i <= A; ++i) {
            while (!qmin.empty() && rmin[qmin.back()][j] >= rmin[i][j]) qmin.pop_back();
            qmin.push_back(i);
            if (qmin.front() <= i - n) qmin.pop_front();
            while (!qmax.empty() && rmax[qmax.back()][j] <= rmax[i][j]) qmax.pop_back();
            qmax.push_back(i);
            if (qmax.front() <= i - n) qmax.pop_front();
            if (i >= n) ans = min(ans, rmax[qmax.front()][j] - rmin[qmin.front()][j]);
        }
    }

    printf("%d\n", ans);
    return 0;
}''',
    explain=[
        ("while (!qmin.empty() && v[i][qmin.back()] >= v[i][j]) qmin.pop_back();",
         "队尾比新元素大（或相等）的全部弹掉：它们既不会更小、又比新元素先过期，永远轮不到当答案。"),
        ("if (qmin.front() <= j - n) qmin.pop_front();",
         "窗口是 [j−n+1, j]。队头 ≤ j−n 就滑出去了。每步最多过期一个，所以用 if 就够。"),
        ("rmin[i][j] = v[i][qmin.front()];", "队头是这一段的最小值。第一遍把「行内 n 个数」压成一个值。"),
        ("for (int j = n; j <= B; ++j) { ... for (int i = 1; i <= A; ++i)",
         "第二遍拿 rmin/rmax 当输入，同样的骨架再跑一次，只是把「沿行滑」换成「沿列滑」。"),
        ("if (i >= n) ans = min(ans, ...);", "竖直方向凑满 n 行才是一个完整的 n × n 方块，前面几行还不能统计。"),
        ("deque<int> qmin, qmax;", "最大值和最小值的弹出方向相反，两个队列必须分开。共用一个立即失去单调性。"),
    ],
    pitfalls=["只做一次滑动窗口：行内窗口的最值不是方块的最值，必须横竖各做一次。",
              "最大和最小共用一个队列：弹出条件一正一反，队列立刻不再单调，答案随机错。",
              "窗口左端点写成 j−n 而不是 j−n+1：每个窗口多留一个过期元素，min 偏小、max 偏大。",
              "数组开成 1000：下标能取到 1000，越界 → RE 或异常答案，习惯开 1005。"],
    sample="输入：\n5 4 2\n1 2 5 6\n0 17 16 0\n16 17 2 1\n2 10 2 1\n1 2 2 2\n输出：\n1",
)

# ================================================================ 挑战题 1：P1901
CH = CH(
    "发射站", "P1901", "普及/提高-", "https://www.luogu.com.cn/problem/P1901",
    [P("某地有 N 个能量发射站排成一行，第 i 个发射站的高度是 h<sub>i</sub>、能量值是 v<sub>i</sub>，"
       "所有 h<sub>i</sub> 互不相同。每个发射站同时向左右两边发射能量，"
       "能量只被<b>两边最近的、且比它高</b>的发射站接收；如果那边不存在更高的发射站，这份能量就损失掉。"),
     P("一个发射站收到的能量，是所有能到达它的发射站发出的能量之和。求收到的能量最多的那个发射站收到了多少。"),
     P("输入：第一行一个整数 N（1 ≤ N ≤ 10<sup>6</sup>）；接下来 N 行，每行两个整数 h<sub>i</sub>、v<sub>i</sub>"
       "（1 ≤ h<sub>i</sub>, v<sub>i</sub> ≤ 10<sup>9</sup>），数据保证所有 h<sub>i</sub> 互不相同。"),
     P("输出：一行一个整数，表示最大的接收能量。")],
    hint=["每个发射站只关心两件事：左边第一个比它高的、右边第一个比它高的。不用管能量会不会传到第三个人。",
          "“左边第一个比它高的”，和本节例题“右边第一个比它大的”，是同一个模板把方向反过来。",
          "从左往右跑一遍、从右往左跑一遍，两次都往一个累加数组里加。接收的能量总和可能到 10<sup>15</sup>。"],
    idea=["把任务拆成两半：对每个 i，找到 <b>左边</b>第一个 h 比自己大的位置 p，让 rec[p] += v<sub>i</sub>；"
          "再找<b>右边</b>第一个比自己大的位置 q，让 rec[q] += v<sub>i</sub>。两遍互不干扰。",
          "求“左边第一个更大”用单调栈：从左往右扫，维护一个高度<b>递减</b>的下标栈。"
          "遇到 i 时，把栈里所有高度小于 h<sub>i</sub> 的弹掉——它们挡不住 i，而且已经被 i 截住了，"
          "以后不可能再成为任何人的“最近的更高者”。",
          "弹干净之后，栈顶就是左边第一个比 h<sub>i</sub> 高的位置，把 v<sub>i</sub> 记在它头上。",
          "为什么栈顶一定对：设 j 是 i 左边第一个比 i 高的位置。若 j 被弹出，只能是被某个 k（j &lt; k &lt; i）"
          "以 h<sub>k</sub> &gt; h<sub>j</sub> &gt; h<sub>i</sub> 弹掉的，那 k 比 j 更靠右且也比 i 高，与 j 的“第一个”矛盾。"
          "所以 j 一定还在栈里，且栈里没有比它更靠右的合法候选，它就是栈顶。",
          "右边同理，从右往左再跑一遍同一个模板，栈清空后重新用。",
          "复杂度 O(N)：每个下标进栈一次、出栈至多一次，两遍合计 4N 次操作，N = 10<sup>6</sup> 轻松通过。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
const int MAXN = 1000005;

int n, h[MAXN], v[MAXN];
int stk[MAXN], top = 0;             // 单调栈：存下标，高度从栈底到栈顶递减
ll rec[MAXN];                       // rec[i] = 第 i 个发射站收到的总能量

int main() {
    scanf("%d", &n);
    for (int i = 1; i <= n; ++i) scanf("%d%d", &h[i], &v[i]);

    // 第一遍：每个站把能量交给左边最近的更高者
    for (int i = 1; i <= n; ++i) {
        while (top > 0 && h[stk[top]] < h[i]) --top;   // 更矮的挡不住我，弹掉
        if (top > 0) rec[stk[top]] += v[i];            // 栈顶就是左边第一个更高的
        stk[++top] = i;                                // 自己进栈
    }

    // 第二遍：反方向再来一次，处理右边
    top = 0;
    for (int i = n; i >= 1; --i) {
        while (top > 0 && h[stk[top]] < h[i]) --top;
        if (top > 0) rec[stk[top]] += v[i];
        stk[++top] = i;
    }

    ll best = 0;
    for (int i = 1; i <= n; ++i) best = max(best, rec[i]);   // 注意用 ll 接
    printf("%lld\n", best);
    return 0;
}''',
    explain=[
        ("while (top > 0 && h[stk[top]] < h[i]) --top;",
         "高度严格小于就弹。本题保证高度互不相同，所以不会遇到“相等该不该弹”的问题；"
         "如果高度可能相等，题意“比它高”要求不弹等高的那个。"),
        ("if (top > 0) rec[stk[top]] += v[i];",
         "弹干净后栈顶是左边第一个更高的站。注意是 rec += v[i]：能量记在<b>接收方</b>头上。"),
        ("stk[++top] = i;", "自己入栈。能量已经交出去了，入栈是为了<b>将来接收</b>右边那些比它矮的站交来的能量。"),
        ("top = 0; 第二遍循环", "同一个模板反着跑。清空栈这一步最容易漏，漏了会把上一遍的残留混进来。"),
        ("ll rec[MAXN];", "一个站最多收 10<sup>6</sup> 份、每份 10<sup>9</sup>，总和 10<sup>15</sup>，int 直接爆。"),
        ("printf(\"%lld\\n\", best);", "long long 必须配 %lld。用 %d 打印只会输出低 32 位，等于随机数。"),
    ],
    pitfalls=["只从左往右跑一遍，忘了右边的能量：样例往往看不出来（最大值的站可能恰好在中间），大测试点掉一半。",
              "能量总和用 int 存：10<sup>6</sup> × 10<sup>9</sup> = 10<sup>15</sup>，比 int 上限高五个数量级。",
              "栈数组开 10<sup>5</sup>：N 到 10<sup>6</sup>，直接 RE；开 1000005 才安全。",
              "把“交给最近更高者”写成“交给最近的一个”：漏了 if (top &gt; 0) 判空，或者忘了弹栈，结果全错。",
              "两遍之间忘了 top = 0，第二遍直接在上一遍的栈上继续操作。"],
)

LESSONS = [LESSON(
    92, "单调栈与单调队列",
    "一句话概括这一节：把不可能成为答案的元素当场删掉。四个用法串起来——单调栈求下一个更大元素、"
    "左右边界定柱状图最大矩形、单调队列求滑动窗口最值、单调队列把 DP 的 O(nR) 转移压成 O(1)。",
    65, ["单调栈", "滑动窗口最值", "贡献法"], "提高-",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》0x11：单调栈与单调队列",
          "《算法竞赛入门笔记》：栈、队列与滑动窗口最值",
          "《算法竞赛试炼场：洛谷300题精析》P5788、P1886 两题的精析",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》：先删无用元素，再谈优化"],
)]
