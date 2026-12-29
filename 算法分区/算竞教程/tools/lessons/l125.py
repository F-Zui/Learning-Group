# -*- coding: utf-8 -*-
"""第 125 节 · 状态压缩 DP 与数位 DP"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

SEC.append(P("前面几节的 DP 状态都是一个下标或一对下标。这一节的两种 DP 都换了“状态的形状”："
             "<b>状压</b>把“用过哪些东西”压进一个 int 的二进制位；<b>数位 DP</b>把数字当成字符串，从高位往低位一位一位填。"
             "记忆化的套路完全一样，只是“状态长什么样”变了。"))

SEC.append(Q("状压 DP 的复杂度只看两个数：状态数 2ⁿ × 状态里那“最后一个是谁”，以及每个状态往外转几次。"
             "n ≤ 15 是舒适区，n = 20 是天花板。"))

SEC.append(T(["", "状态压缩 DP", "数位 DP"], [
    ["状态", "一个 int 的低 n 位表示“选过哪些元素”", "填到第几位、上一位是什么、有没有顶到上界"],
    ["转移", "往集合里加 / 删一个元素，或把集合拆成两个子集", "这一位填 0..9，往低位递推"],
    ["顺序", "S 从小到大（新状态一定更大）", "记忆化 dfs，从高位往低位"],
    ["规模", "2ⁿ × n，n ≤ 20", "位数 × 附加状态 × 10，一般不到 10⁴"],
    ["典型题", "TSP、关灯、棋盘放置", "区间内满足数位条件的计数"],
]))

# ================================================================ 主题一 · 状态压缩 DP
SEC.append(INTRO(
    "状态压缩 DP：用二进制位表示集合的位运算工具箱",
    what=[P("把“选过哪些元素”压缩进一个整数 <code>S</code> 的低 <code>n</code> 个二进制位（第 <code>k</code> 位为 1 表示元素 <code>k</code> 在集合内，0-based），"
            "让集合直接充当 DP 数组下标；配合位运算与 <code>popcount</code> / <code>ctz</code> / 子集枚举完成集合操作。")],
    can=[L(["O(1) 完成集合元素的查询、加入、删除、翻转与最低位操作；",
            "O(2ⁿ·n²) 解决 TSP、排列最优化与棋盘覆盖问题（n ≤ 15 舒适，n ≤ 20 上限）；",
            "O(3ⁿ) 枚举所有状态及其全部非空子集，支撑子集划分型 DP。"])],
    frame=[
        C(r'''(x >> k) & 1                                    // 取第 k 位（0 或 1，k 从 0 数）
x | (1 << k)                                    // 加入元素 k（置 1）
x & ~(1 << k)                                   // 移出元素 k（清 0）
x ^ (1 << k)                                    // 翻转第 k 位（0 ↔ 1）
x & (x - 1)                                     // 去掉最低位的 1
x & (-x)                                        // 取出最低位的 1（lowbit）
__builtin_popcount(S); __builtin_ctz(S);        // 集合大小 / 最低位 1 的下标（S ≠ 0）
for (int sub = mask; sub; sub = (sub - 1) & mask) { /* 枚举 mask 所有非空子集 */ }''', "位运算与集合操作最小框架"),
        T(["写法 / 接口", "作用与注意事项"], [
            ["(x &gt;&gt; k) &amp; 1", "返回 0 或 1；直接写 <code>x &amp; (1&lt;&lt;k)</code> 返回 0 或 2ᵏ，做下标会越界。"],
            ["x | (1 &lt;&lt; k) / x &amp; ~(1 &lt;&lt; k)", "无条件置 1 与清 0；删除不能写 <code>x − (1&lt;&lt;k)</code>，该位为 0 时会借位破坏高位。"],
            ["优先级与字面量", "<code>==</code> 优先级高于 <code>&amp;</code>，必须写 <code>(x &amp; 1) == 0</code>；k ≥ 31 须用 <code>1LL &lt;&lt; k</code>。"],
            ["__builtin_popcount(S)", "O(1) 返回非负整数 S 二进制中 1 的个数（64 位用 <code>popcountll</code>）；手写递推：<code>pc[S] = pc[S&gt;&gt;1] + (S&amp;1)</code>。"],
            ["__builtin_ctz(S) / clz(S)", "末尾 0 个数（最低位 1 下标）/ 前缀 0 个数；<code>S = 0</code> 未定义，调用前须保证 <code>S ≠ 0</code>。"],
            ["sub = (sub − 1) &amp; mask", "按数值从大到小不重不漏枚举 <code>mask</code> 所有非空子集；空集在循环外单独处理。"],
        ]),
        DIAG("array", cap="S = 11 = 0b01011：int 的低 n 位就是“选过哪些”的集合（下标从左到右是第 0 位到第 4 位）", cells=["1", "1", "0", "1", "0"], idx=True,
             hl=[0, 1, 3], marks={0: "已吃", 3: "已吃"},
             note="第 i 位为 1 表示第 i 块奶酪已经吃过，n ≤ 15 时一个 int 装得下。加入 j 只是把某个 0 改成 1，所以 S | (1<<j) 的数值一定比 S 大"),
    ],
    cover="覆盖：位运算六件套 / popcount 与 ctz / 子集枚举语法",
    think=[
        ("把 <code>__builtin_popcount</code> 换成手写递推 <code>pc[S] = pc[S&gt;&gt;1] + (S&amp;1)</code>，"
         "在 2ⁿ 全部预处理时哪个更快？为什么？",
         "只建这一遍表，两者同一量级（都是 2ⁿ 次操作），__builtin_popcount 略快——一条硬件指令，不读内存；"
         "递推每格要多一次内存读和一次写。但在状压 DP 里同一个 S 的 popcount 会被反复查（按集合大小分层、判单元素集合），"
         "这时预处理的 pc[] 数组整体更快，等于把“每次数一遍”换成“每次读一格”。"
         "代价是 4×2ⁿ 字节，n = 20 时 4 MB，已经超出常见 L2，表大到装不下时又会反超。"
         "常见错路：以为 popcount 是 O(位数) 而不敢放进循环——它是 O(1)；反过来也别以为查表永远更快。"),
    ],
))

SEC.append(DERIVE(
    "状压核心推导：位运算集合、S 递增拓扑序与 3ⁿ 子集枚举",
    [P("用整数表示集合后，状压 DP 还要解决三个核心问题：位操作如何写不出错、为什么直接按 <code>S</code> 从小到大枚举就是合法拓扑序，"
       "以及拆分集合时如何把朴素 4ⁿ 的子集枚举压到 3ⁿ？")],
    [
        ("集合操作与 S 递增的天然拓扑序",
         [P("每次向集合 <code>S</code> 加入一个未选元素 <code>j</code>，得到的 <code>T = S | (1 &lt;&lt; j)</code> 把某一位从 0 变 1，"
            "数值严格大于 <code>S</code>。因此按 <code>S = 1..(1&lt;&lt;n)−1</code> 递增枚举时，所有前驱状态必已算完。"),
          C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    int S = 0b0101;                     // 集合 {0, 2}
    S |= 1 << 3;                        // 加入 3      → 0b1101
    S &= ~(1 << 0);                     // 移出 0      → 0b1100
    printf("%d\n", (S >> 2) & 1);       // 第 2 位：1
    for (int T = S; T; T &= T - 1)      // 逐位取出所有 1 的下标
        printf("%d ", __builtin_ctz(T));// 输出 2 3
    return 0;
}''')],
         [P("掩码位从 0 起数，<code>T &amp;= T - 1</code> 每次抹去最低位 1，配合 <code>__builtin_ctz(T)</code> 即可 O(集合大小) 遍历所有元素。")]),
        ("O(1) 统计元素个数：避开内层 O(位数) 循环",
         [C(r'''// 手写 popcount 每次 O(位数)，放进 2ⁿ 循环会多乘一层位数；改用硬件指令或 O(1) 递推：
int pc[1 << 15];
pc[0] = 0;
for (int S = 1; S < (1 << n); ++S)
    pc[S] = pc[S >> 1] + (S & 1);       // 右移一位的结果已算好，加最低位即可''')],
         [P("GCC 的 <code>__builtin_popcount</code> 是单条指令；若编译器不支持或需按层频繁查表，一遍 O(2ⁿ) 递推同样 O(1) 可查。")]),
        ("枚举子集 (sub − 1) & mask：为什么总次数是 3ⁿ 而不是 4ⁿ",
         [P("朴素两重循环 <code>for (sub = 0..S) if ((sub &amp; S) == sub)</code> 浪费在大量非子集判断上，总计 4ⁿ。"
            "改用 <code>sub = (sub − 1) &amp; mask</code> 直接跳过无关位：<code>sub − 1</code> 把最低位 1 变 0、更低位全变 1，再 <code>&amp; mask</code> 只保留母集内的位。"),
          C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    int mask = 0b1011;                        // 集合 {0, 1, 3}
    for (int sub = mask; sub; sub = (sub - 1) & mask)
        printf("%d(%d) ", sub, __builtin_popcount(sub));
    // 输出：11(3) 10(2) 9(2) 8(1) 3(2) 2(1) 1(1)
    printf("\n");
    return 0;
}''')],
         [P("对所有 <code>mask</code> 求和，每个元素只有三种身份（不在 mask / 在 mask 不在 sub / 在 sub 中），"
            "故总访问次数恰好是 3ⁿ（n = 15 时 1.43×10⁷ 可过）。注意末尾是 <code>&amp; mask</code> 而非 <code>&amp; sub</code>。")]),
    ],
    [P("<b>集合 = 整数低 n 位；S 递增 = 状压拓扑序；<code>(sub−1) &amp; mask</code> 将子集枚举从 4ⁿ 压到 3ⁿ</b>。"),
     L(["掩码 0-based 与输入 1-based 的错位是状压头号 bug，写完先核对单元素掩码。",
        "<code>sub = (sub−1) &amp; mask</code> 里的 <code>mask</code> 不能错写成 <code>sub</code>，否则只退化成去最低位 1 的单条链。"])],
    cover="覆盖：集合位运算 / S 递增拓扑序 / 3ⁿ 子集枚举推导",
    think=[
        ("上一节的石子合并 n = 100，能不能用状压做？把状态写成“哪些堆已经合并”需要多少位？这说明选题时要先估什么？",
         "不能。硬按“哪些堆已经合并”记状态要 n = 100 位，即 2¹⁰⁰ ≈ 1.3×10³⁰ 个状态；就算每秒处理 10⁸ 个也要 4×10¹⁴ 年。"
         "区间 DP 只要 n² = 10⁴ 个状态，是因为“合并出来的堆永远是连续的一段”这个结构把合法子集砍到了 O(n²)。"
         "所以选题第一步永远是估状态数：压到 10⁷ 以内才谈得上 DP，压不下去就换状态定义，而不是硬上状压。"
         "常见错路：看到“集合”两个字就条件反射用状压，不先看 n。"),
    ],
))

SEC.append(WALK(
    "吃奶酪 P1433：状压 DP 的标准形态",
    [P('例题 · 吃奶酪 · <a href="https://www.luogu.com.cn/problem/P1433" target="_blank" rel="noopener">洛谷 P1433</a> <span class="badge diff">普及/提高-</span> —— '
       '老鼠从原点 (0,0) 出发吃掉平面上 n 块奶酪（1 ≤ n ≤ 15，|xᵢ|,|yᵢ| ≤ 200），求最少跑动总距离（保留 2 位小数）。'),
     C("输入：\n4\n1 1\n1 -1\n-1 1\n-1 -1\n输出：\n7.41", "样例")],
    [
        ("① 起点归 0、预处理距离表与边界初值",
         [C(r'''int n;
double x[16], y[16], d[16][16];    // 0 号点存原点 (0,0)，1..n 存奶酪
double f[1 << 15][15];             // f[S][i]：已吃集合 S、最后停在 i(0..n-1) 的最小路程

    x[0] = y[0] = 0;
    for (int i = 0; i <= n; ++i)
        for (int j = 0; j <= n; ++j)
            d[i][j] = hypot(x[i] - x[j], y[i] - y[j]);   // 预处理距离，避免在转移里反复开方

    int full = (1 << n) - 1;
    for (int S = 0; S <= full; ++S)
        for (int i = 0; i < n; ++i) f[S][i] = 1e18;
    for (int i = 0; i < n; ++i)
        f[1 << i][i] = d[0][i + 1];                      // 第一口从原点直达第 i 块（坐标 1-based）''')],
         [P("提前算好 (n+1)² ≤ 256 个距离，省掉转移中数百万次开方；<code>f</code> 占 3.9 MB 放全局并置 <code>1e18</code>，"
            "边界盯紧 0-based 奶酪编号 <code>i</code> 与 1-based 坐标 <code>i+1</code> 的对应关系。")]),
        ("② 按 S 递增枚举集合，转移最后一口到下一口",
         [C(r'''    for (int S = 1; S <= full; ++S)                // S 递增天然是拓扑序
        for (int i = 0; i < n; ++i) {
            if (!(S >> i & 1)) continue;           // i 不在集合里，无效状态
            for (int j = 0; j < n; ++j) {
                if (S >> j & 1) continue;          // j 已吃过，跳过
                int T = S | (1 << j);              // 新集合 T 必然大于 S
                double nd = f[S][i] + d[i + 1][j + 1];
                if (nd < f[T][j]) f[T][j] = nd;
            }
        }''')],
         [P("新状态 <code>T = S | (1&lt;&lt;j)</code> 数值必大于 <code>S</code>，所以无需拓扑排序；"
            "必须保留第二维 <code>i</code>（最后停在哪），否则算不出到下一块 <code>j</code> 的距离。")]),
        ("③ 在全集 full 上枚举终点输出",
         [C(r'''    double ans = 1e18;
    for (int i = 0; i < n; ++i) ans = min(ans, f[full][i]);
    printf("%.2f\n", ans);''')],
         [P("题目不限定最后停在哪块奶酪，因此对 <code>f[full][0..n−1]</code> 取最小值并保留 2 位小数。")]),
        ("④ 完整代码（C++17 提交版）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int n;
double x[16], y[16];
double d[16][16];                  // d[i][j]：编号 i 与 j 的直线距离
double f[1 << 15][15];             // f[S][i]：已吃集合 S、最后一口在 i 的最小路程

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    x[0] = y[0] = 0;                               // 0 号点就是原点，当作起点
    for (int i = 1; i <= n; ++i) cin >> x[i] >> y[i];

    for (int i = 0; i <= n; ++i)                   // 两两距离只跟坐标有关，先算成表
        for (int j = 0; j <= n; ++j) {
            double dx = x[i] - x[j], dy = y[i] - y[j];
            d[i][j] = sqrt(dx * dx + dy * dy);     // 开方只做 (n+1)² 次，别放进转移里
        }

    int full = (1 << n) - 1;                       // 全部吃完的集合
    for (int S = 0; S <= full; ++S)
        for (int i = 0; i < n; ++i) f[S][i] = 1e18;   // 求最小，INF 要足够大

    for (int i = 0; i < n; ++i)
        f[1 << i][i] = d[0][i + 1];                // 第一口：从原点直接过去（注意 +1 的下标错位）

    for (int S = 1; S <= full; ++S)                // S 递增天然就是拓扑序
        for (int i = 0; i < n; ++i) {
            if (!(S >> i & 1)) continue;           // i 不在集合里，这个状态无意义
            for (int j = 0; j < n; ++j) {
                if (S >> j & 1) continue;          // j 已经吃过，不能重复吃
                int T = S | (1 << j);              // 新集合：把 j 加进去
                double nd = f[S][i] + d[i + 1][j + 1];
                if (nd < f[T][j]) f[T][j] = nd;    // 松弛
            }
        }

    double ans = 1e18;
    for (int i = 0; i < n; ++i) ans = min(ans, f[full][i]);
    printf("%.2f\n", ans);
    return 0;
}''', "完整代码"),
          DIAG("flow", cap="吃奶酪：外层枚举集合，内层挑“最后一口”和“下一口”，集合越大越晚算", items=[
              "读入 n 与 n 块奶酪坐标；坐标数组的 0 号位置存原点 (0,0)",
              {"c": "d[i][j] = sqrt(dx * dx + dy * dy);", "t": "预处理 (n+1)² 张距离表：开方只做这么多次，之后每步只查表"},
              {"c": "f[1 << i][i] = d[0][i + 1];", "t": "边界：只吃第 i 块，路程就是从原点直接过去（奶酪 i 在坐标数组里是 i+1）"},
              {"c": "for (int S = 1; S <= full; ++S)", "t": "阶段：集合按数值递增。T = S | (1<<j) 一定大于 S，所以轮到 T 时它必已算完"},
              {"c": "for (int i = 0; i < n; ++i) if (!(S >> i & 1)) continue;", "t": "i 是“最后一口”，不在集合里的 f[S][i] 根本没定义，直接跳过"},
              {"q": "第 j 块已经吃过了吗？（S >> j & 1）", "yes": "跳过：每块只能吃一次", "no": "T = S | (1 << j)，用 f[S][i] + d[i+1][j+1] 去松弛 f[T][j]"},
              {"c": "ans = min(f[full][i])", "t": "答案：全部吃完、最后一口在 i，i 取遍 0..n-1 后取最小"},
          ])],
         [P("三块结构清晰：预处理（距离表 + INF + 边界）、按 <code>S</code> 递增转移、<code>full</code> 上取最小值。")]),
    ],
    [P("<b>题型特征</b>：n ≤ 15~20、每个元素恰好用一次、求最优排列（TSP / 哈密顿路径）。"),
     P("<b>复杂度</b>：状态 2ⁿ × n，转移 n 次 → O(2ⁿ·n²)，n = 15 时约 7.4×10⁶。"),
     L(["掩码位记错一位（写成 1&lt;&lt;(i+1)）→ 答案错或越界 RE；f 忘初始化 INF → 输出 0.00。",
        "坐标 1-based、奶酪 0-based 忘 +1 → 样例直接挂；数组按 n 最大值开（1&lt;&lt;15）。"])],
    cover="覆盖：洛谷 P1433 / TSP 状压 DP",
    tags=["模型：状压 DP（TSP）", "O(2ⁿ·n²)，n ≤ 15", "坑：下标 +1 错位，INF 必须初始化"],
    think=[
        ("n = 20 时 f[2²⁰][20] 要 168 MB，已经危险。如果题目只问最短总长度、不问路径，最后一维能不能砍掉？为什么不能轻易砍？",
         "不能砍。f[S] 里没有“最后一口是谁”，而转移要用 d(最后一口, j)——同一个 S 可以由不同位置收尾，"
         "砍掉第二维就得替它猜一个终点，之后每段距离全变，转移式根本写不出来。"
         "这不是“不要路径就不用记”：路径靠 pre 数组从终点倒推，本来就不需要塞进 f；但<b>转移必须知道当前站在哪</b>。"
         "常见错路：以为只要长度就能省一维，照“改一改①”跑样例会得到一个偏小的错值——留下的只是“最小代价那条”，接不上以后的路。"),
        ("如果题目改成“必须按给定顺序吃奶酪”，还需要状压吗？状态能简化成什么？",
         "不需要，集合这一维彻底冗余。顺序一旦给定，“吃完第 i 块时前 i−1 块一定都吃过了”自动成立，"
         "所以状态退化成 f[i] = 按顺序吃完前 i 块的最小路程，转移 f[i] = f[i−1] + d(i−1, i)；"
         "其实连 DP 都不用，答案就是从原点按顺序连起来的总长。"
         "常见错路：还按 2ⁿ×n 写，能过但白费——7×10⁶ 次转移被压成 15 次加法；"
         "或者把状态改成“还剩哪些没吃”，以为更省，其实还是一样指数。"),
        ("若奶酪之间只能沿网格走曼哈顿距离，状态要改吗？这题的状态设计里，哪一部分依赖“距离的定义”？",
         "状态一个字都不用改，变的是边权。距离只出现在两处：预处理 d[i][j] 的公式，以及转移里的 "
         "<code>f[S][i] + d[i+1][j+1]</code>；把 <code>sqrt(dx*dx+dy*dy)</code> 换成 <code>fabs(dx)+fabs(dy)</code> 即可，"
         "f[S][i] 的含义（吃过哪些、最后在哪）跟距离怎么定义无关。"
         "常见错路：以为换了距离就得把“当前坐标”写进状态——坐标已经由 i 唯一确定；"
         "或者忘了 d 是预处理表，把曼哈顿距离现算进转移，白做几百万次。"),
    ],
))

# ================================================================ 主题二 · 数位 DP
SEC.append(INTRO(
    "数位 DP：按位记忆化搜索的参数与骨架",
    what=[P("把整数拆成十进制数字（<code>a[1]</code> 为个位、<code>a[len]</code> 为最高位），用记忆化 <code>dfs</code> 从高位向低位逐位填数；"
            "统计区间 <code>[a, b]</code> 先差分转为 <code>solve(b) − solve(a − 1)</code>。")],
    can=[L(["在 O(位数 × 附加状态 × 10) 内解决 [a, b] 区间数位计数问题（b 可达 10¹⁸，状态数常不到 10⁴）；",
            "典型题型：相邻位差限制（windy 数）、禁用数字/子串（不含 4 或 62）、各位数字和整除计数。"])],
    frame=[
        C(r'''long long dfs(int pos, bool limit, bool lead /* , 附加状态 */) {
    if (pos == 0) return 1;                                         // 填完所有位
    if (!limit && !lead && f[pos][...] != -1) return f[pos][...];   // 仅自由身查表
    int up = limit ? a[pos] : 9;                                    // 本位上限
    long long res = 0;
    for (int d = 0; d <= up; ++d)
        res += dfs(pos - 1, limit && (d == up), lead && (d == 0));
    if (!limit && !lead) f[pos][...] = res;                         // 仅自由身写表
    return res;
}''', "数位 DP 记忆化搜索最小骨架"),
        T(["组成部分", "含义与格式要求"], [
            ["pos", "还剩几位没填（从 len 递减到 0）；<code>pos == 0</code> 为递归出口。"],
            ["limit", "前缀是否紧贴上界；为真时本位上限 <code>up = a[pos]</code>，否则 <code>up = 9</code>。"],
            ["lead", "前缀是否全为前导零；为真时跳过“上一位”比较，填非零后永久变 false。"],
            ["limit &amp;&amp; (d == up)", "仅当本来顶格且本位填满上限，下一位才继续顶格；漏写会数出超过 n 的数。"],
            ["lead &amp;&amp; (d == 0)", "一直填 0 才维持前导零，避免把首位与假想的上一位 0 比较。"],
            ["!limit &amp;&amp; !lead 与 −1 哨兵", "只有自由状态与具体上界无关，可跨次复用；记忆化数组用 <code>memset(f, -1, sizeof f)</code> 初始化。"],
        ]),
        DIAG("steps", cap="数位 DP 的五步：附加状态和剪枝条件每题不同，这五步永远一样", items=[
            "① 区间拆前缀：答案 = solve(b) − solve(a−1)，上界从两个数变成一个数",
            "② 拆位：a[1] 是个位、a[len] 是最高位，dfs 从 len 往 1 填",
            "③ 枚举这一位：up = limit ? a[pos] : 9，d 从 0 到 up",
            "④ 递下去：dfs(pos−1, d, limit && d == up, lead && d == 0)",
            "⑤ 出口与记忆化：pos == 0 返回 1；只有 !limit && !lead 才查表、写表",
        ]),
    ],
    cover="覆盖：pos / limit / lead 参数表 / 五步骨架",
))

SEC.append(DERIVE(
    "数位 DP：为什么 10¹⁸ 也能压成几千次转移",
    [P("统计 [a, b] 内满足数位条件的数时，b 可达 2×10⁹ 甚至 10¹⁸，逐个枚举绝无可能。"
       "按位填数凭什么把指数级搜索树压成几千次转移？又为什么顶格状态和前导零绝对不能写进记忆化表？")],
    [
        ("区间拆前缀 + 上界松弛后的整块复用",
         [P("记 <code>solve(n)</code> 为 [0, n] 内合法数的个数，答案即 <code>solve(b) − solve(a−1)</code>。"
            "从高位向低位填时，只要某一位填得严格小于 <code>a[pos]</code>，<code>limit</code> 立刻变 <code>false</code>，"
            "后面所有位 0..9 完全自由，与具体上界 <code>n</code> 无关——于是整棵搜索树只有紧贴 <code>n</code> 的 O(位数) 条边需要单独展开，其余全部查表复用。")],
         [P("复杂度只取决于“位数 × 附加状态 × 10”：2×10⁹（10 位）和 10¹⁸（19 位）的转移量都只在几千量级。")]),
        ("为什么只有 !limit && !lead 才能读写记忆化表",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int a[15];
long long f[15];        // 仅存 !limit && !lead 的自由状态

long long dfs(int pos, bool limit, bool lead) {
    if (pos == 0) return 1;
    if (!limit && !lead && f[pos] != -1) return f[pos];
    int up = limit ? a[pos] : 9;
    long long res = 0;
    for (int d = 0; d <= up; ++d)
        res += dfs(pos - 1, limit && (d == up), lead && (d == 0));
    if (!limit && !lead) f[pos] = res;
    return res;
}

int main() {
    int n = 123, len = 0;
    for (int t = n; t; t /= 10) a[++len] = t % 10;
    memset(f, -1, sizeof f);
    cout << dfs(len, true, true) << "\n";     // 输出 124（含 0..123）
    return 0;
}'''),
          DIAG("compare", cap="顶格状态能不能进记忆化表：存错一次，solve(b) 的脏值会被 solve(a−1) 查到",
               left=("把顶格状态也写进 f（错）", [
                   "solve(2500)：pos=4 的 d=1 分支是自由身，第一次算出 f[3] = 1000",
                   "同一层的 d=2 是顶格分支、排在最后，算出 1 —— 错版本把它也存成 f[3] = 1，覆盖掉 1000",
                   "接着调 solve(2499)：它的 d=1 分支同样是自由身，查表直接拿到 1",
                   "应为 1000 种，于是 solve(2500) − solve(2499) 偏大得离谱",
                   "而 a=1、b=10 这种一两位的样例根本不会查 pos=3 的格子，本地完全看不出来"]),
               right=("只在自由身写表（对）", [
                   "solve(2500) 里 d=2 那条顶格链的结果算完就扔，不写表",
                   "表里 f[3] 始终是 1000 = 10³，与上界 2500 无关",
                   "solve(2499) 查 f[3] 得到 1000，答案正确",
                   "两次调用共用同一张表也不会出错"]),
               note="查表条件必须与写表条件一字不差，都写 !limit && !lead；带 limit 的状态只有 O(位数) 个，不记也不亏")],
         [P("带 <code>limit</code> 的状态依赖具体上界，写表会污染同表后续的 <code>solve(a−1)</code>；用 <code>-1</code> 而非 <code>0</code> 做哨兵，防止把合法方案数为 0 当成未计算。")]),
        ("前导零 lead 为什么不能省",
         [P("凡涉及“相邻位关系”（如 windy 数 <code>|d − prev| ≥ 2</code>）或“数字出现次数（含 0）”时，首位前面其实没有数字。"
            "若省略 <code>lead</code>，程序会把最高位拿去和初值 <code>prev = 0</code> 比较，导致 1、10 等合法/非法边界全部判错。")],
         [P("只有填下第一个非零数字后 <code>lead</code> 才变 <code>false</code>；此前若继续填 0，仍视作尚未开始真正的数字。")]),
    ],
    [P("<b>区间拆前缀 + 仅 <code>!limit &amp;&amp; !lead</code> 记忆化 + <code>-1</code> 哨兵 + <code>lead</code> 隔离前导零</b>，即可把大区间数位计数压到 O(位数 × 状态 × 10)。")],
    cover="覆盖：上界松弛复用 / 记忆化污染反例 / 前导零处理",
    think=[
        ("求 [a,b] 中“各位数字之和 mod 3 = 0”的数的个数：附加状态加什么？记忆化数组开多大？为什么不能只记 pos？",
         "附加状态加“当前数字和 mod 3”，只有 0、1、2 三种取值：<code>dfs(pos, sum3, limit, lead)</code>，"
         "递推时传 <code>(sum3 + d) % 3</code>，出口 <code>return sum3 == 0</code>；记忆化数组开 15×3 = 45 个 long long。"
         "不能只记 pos，因为三个余数的前缀后面各有各的合法填法，混成一个数等于假设“所有前缀余数都一样”。"
         "常见错路：把数字和本身当状态——也对，但状态数从 11×3 = 33 涨到 11×91 = 1001，约 30 倍；"
         "还有 lead 为真时把前导零加进了和里。"),
    ],
))

SEC.append(WALK(
    "windy 数 P2657：区间计数型数位 DP",
    [P('例题 · windy 数 · <a href="https://www.luogu.com.cn/problem/P2657" target="_blank" rel="noopener">洛谷 P2657</a> <span class="badge diff">提高</span> —— '
       '统计区间 [a, b]（1 ≤ a ≤ b ≤ 2×10⁹）内不含前导零且相邻两位数字之差 ≥ 2 的正整数（windy 数）个数。'),
     C("输入：\n1 10\n输出：\n9", "样例")],
    [
        ("① 拆位与区间转前缀",
         [C(r'''int a[15];                 // n 的各位，a[1] 是个位，a[len] 是最高位
long long f[15][10];       // f[pos][prev]：还剩 pos 位、上一位为 prev 的自由填法数

long long solve(int n) {
    if (n < 0) return 0;
    int len = 0;
    while (n) { a[++len] = n % 10; n /= 10; }
    return dfs(len, 0, true, true);       // n = 0 时 len = 0 立刻返回 1；差分时 0 自动抵消
}''')],
         [P("拆位后高位在 <code>a[len]</code>，故 <code>dfs</code> 从 <code>len</code> 往 1 填；初值 <code>lead = true</code> 时 <code>prev = 0</code> 不会被用于比较。")]),
        ("② 逐位枚举与 windy 剪枝",
         [C(r'''long long dfs(int pos, int prev, bool limit, bool lead) {
    if (pos == 0) return 1;
    if (!limit && !lead && f[pos][prev] != -1) return f[pos][prev];
    int up = limit ? a[pos] : 9;
    long long res = 0;
    for (int d = 0; d <= up; ++d) {
        if (!lead && abs(d - prev) < 2) continue;              // 非首位且与上一位差不足 2 → 剪掉
        res += dfs(pos - 1, d, limit && (d == up), lead && (d == 0));
    }
    if (!limit && !lead) f[pos][prev] = res;
    return res;
}''')],
         [P("仅需附加一维状态 <code>prev</code>（上一位数字）即可表达 windy 约束；<code>limit &amp;&amp; (d == up)</code> 两个条件缺一不可。")]),
        ("③ 主函数：一次 memset 共用记忆化表做差分",
         [C(r'''    int A, B;
    cin >> A >> B;
    memset(f, -1, sizeof f);                   // f 只存自由状态，solve(B) 与 solve(A-1) 可共用
    cout << solve(B) - solve(A - 1) << "\n";''')],
         [P("因为只对 <code>!limit &amp;&amp; !lead</code> 写表，<code>f</code> 与具体上界无关，整场只 <code>memset</code> 一次即可连续调用 <code>solve(B)</code> 和 <code>solve(A-1)</code>。")]),
        ("④ 完整代码（C++17 提交版）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int a[15];                 // n 的各位，a[1] 是个位
long long f[15][10];       // f[pos][prev]：还剩 pos 位、上一位是 prev 的自由填法数

// pos：还剩几位；prev：上一位数字；limit：是否贴住上界；lead：前缀是否全 0
long long dfs(int pos, int prev, bool limit, bool lead) {
    if (pos == 0) return 1;                                   // 每一位都填完了
    if (!limit && !lead && f[pos][prev] != -1) return f[pos][prev];
    int up = limit ? a[pos] : 9;                               // 顶格时最多到上界那一位
    long long res = 0;
    for (int d = 0; d <= up; ++d) {
        if (!lead && abs(d - prev) < 2) continue;              // 不是首位，且与上一位差不足 2
        res += dfs(pos - 1, d, limit && (d == up), lead && (d == 0));
    }
    if (!limit && !lead) f[pos][prev] = res;                   // 只有自由身才写表
    return res;
}

long long solve(int n) {
    if (n < 0) return 0;
    int len = 0;
    while (n) { a[++len] = n % 10; n /= 10; }
    return dfs(len, 0, true, true);       // n = 0 时 len = 0，dfs 立刻返回 1，正好把 0 数上
}

int main() {
    int A, B;
    cin >> A >> B;
    memset(f, -1, sizeof f);
    cout << solve(B) - solve(A - 1) << "\n";   // 0 在两边各出现一次，相减自动抵消
    return 0;
}''', "完整代码"),
          DIAG("tree", cap="n = 123 的搜索树：只有贴着上界的那一条链要逐位算，一旦小了就整块变成“自由填”", root={
              "t": "第 3 位：up = 1（顶住 123）", "kids": [
                  {"t": "填 0 → 已经比 123 小，limit 松成 false", "kids": [
                      {"t": "后两位 0..9 随便填：100 种，整块查表"},
                      {"t": "这就是 f[2] 能复用的原因"}]},
                  {"t": "填 1 → 仍顶格，第 2 位 up = 2", "kids": [
                      {"t": "填 0、1 → limit 松成 false，最后一位 0..9（各 10 种）"},
                      {"t": "填 2 → 仍顶格，第 1 位 up = 3（只剩 120 121 122 123 四条填法）"}]}]},
               note="整棵树只展开“贴住 123”的那几条边；松掉之后 pos=2 的 100 种就变成一个表项。这就是 10¹⁸ 也只要几百次转移的原因")],
         [P("换一道数位 DP 题通常只改两处：附加状态（把 <code>prev</code> 换成数字和 / 出现标记等）和循环里的剪枝语句。")]),
    ],
    [P("<b>题型特征</b>：求大区间 [a, b]（10⁹ 以上）中满足数位性质的整数个数或和。"),
     P("<b>复杂度</b>：O(位数 × 附加状态 × 10)，本题 10 × 10 × 10 ≈ 10³ 次转移，只看位数不看数值大小。"),
     L(["把带 limit/lead 的状态写表 → 自由状态读到脏值 WA；f 初始化为 0 → 答案偏小。",
        "<code>limit &amp;&amp; (d == up)</code> 写错或漏传 <code>lead</code> → 越界计数或首位误判。"])],
    cover="覆盖：洛谷 P2657 / windy 数 / 数位 DP 记忆化",
    tags=["模型：数位 DP（区间计数）", "O(位数 × 状态 × 10)", "坑：只在 !limit && !lead 时记忆化"],
    think=[
        ("求 [a,b] 中“含数字 4 或含子串 62”的数的个数，用补集怎么算？为什么直接算比补集麻烦？",
         "补集：答案 = (b−a+1) − “既不含 4、也不含 62”的个数，后者用 solve(B) − solve(A−1) 各算一次再相减。"
         "填位时两句剪枝就够：<code>if (d == 4) continue;</code> 与 <code>if (!lead &amp;&amp; prev == 6 &amp;&amp; d == 2) continue;</code>，"
         "附加状态仍然只有 prev。直接算“或”要同时记“出现过 4”“出现过 62”两个布尔，四个状态，还得处理“两样都有”被数两次。"
         "常见错路：判 62 时不看 lead，前导零被拿去当上一位；以及补集做完忘了 0 的处理——本题 a ≥ 1，solve 两端各含 0，相减正好抵消。"),
    ],
))

# ================================================================ 主题三 · 模板变形用法
SEC.append(WALK(
    "用法 · 两个模板的变形清单：换零件，不换骨架",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1896" target="_blank" rel="noopener">'
       '洛谷 P1896 互不侵犯</a> <span class="badge diff">提高+/省选-</span> —— '
       '在 N × N 棋盘（N ≤ 9）上放 K 个互不攻击的国王求方案数，把集合换成“本行各列放国王的掩码”即可迁移；'
       '下面用两个手算小例演示两套模板的“换零件”方法。'),
     C("① 3 × 3 每行放一子、列不重复：输出 6（3!）\n② [1,20] 各位数字和为偶数：输出 10", "两个小需求")],
    [
        ("① 状压换零件①：换集合含义与答案格子（棋盘放棋子）",
         [C(r'''// 换集合含义：S 的第 j 位 = “第 j 列是否已放棋子”（棋盘题如 P1896 类似）
long long dp[1 << 10];
dp[0] = 1;
for (int i = 0; i < n; ++i)                         // 第 i 行
    for (int S = 0; S < (1 << n); ++S) {
        if (__builtin_popcount(S) != i) continue;   // 只从已放 i 子的状态扩展
        for (int j = 0; j < n; ++j)
            if (!(S >> j & 1)) dp[S | 1 << j] += dp[S];
    }
// n = 3 时答案在 dp[(1<<3)-1] = 6（不再是 min f[full][i]）''', "换集合含义与答案")],
         [P("状压三处可换零件：①集合含义（已访问点 / 已占列 / 本行国王状态）；②转移动作；③答案位置（全集总和或极值）。"
            "集合含义变了，位运算写法不变，但答案格子要同步改。")]),
        ("② 状压换零件②：把“加一个元素”换成“3ⁿ 枚举子集拆分”",
         [C(r'''// 当转移需要把 S 拆成 sub 与 S^sub 两半合并时，改用 3ⁿ 子集枚举：
for (int S = 1; S < (1 << n); ++S)
    for (int sub = (S - 1) & S; sub; sub = (sub - 1) & S)
        f[S] = min(f[S], f[sub] + f[S ^ sub]);
// 计数题要固定某元素必在 sub 中，否则每种拆法会被数两遍''', "枚举子集转移")],
         [P("只有在转移需要“把集合分成两块各自最优再合并”时才用 3ⁿ 循环；普通逐个加元素的状压保持 2ⁿ·n 即可。")]),
        ("③ 数位换零件（完整可编译程序）：只改附加状态、出口与剪枝",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int d[20], len;
long long f[20][2];

long long dfs(int pos, int sum, bool limit, bool lead) {
    if (!pos) return (!lead && sum % 2 == 0);      // ← 零件②：出口返回是否合法
    if (!limit && !lead && f[pos][sum % 2] != -1)
        return f[pos][sum % 2];                    // ← 零件①：附加状态 = sum 奇偶
    int up = limit ? d[pos] : 9;
    long long res = 0;
    for (int x = 0; x <= up; ++x) {
        // ← 零件③：非法数字在此剪枝，如 if (x == 4) continue;
        if (lead && x == 0) res += dfs(pos - 1, 0, limit && x == up, true);
        else                res += dfs(pos - 1, sum + x, limit && x == up, false);
    }
    if (!limit && !lead) f[pos][sum % 2] = res;
    return res;
}

long long solve(int n) {
    if (n <= 0) return 0;
    len = 0;
    for (int x = n; x; x /= 10) d[++len] = x % 10;   // d[1] 是最低位
    memset(f, -1, sizeof f);
    return dfs(len, 0, true, true);
}

int main() {
    cout << solve(20) - solve(0) << '\n';            // [1,20] → 10
    return 0;
}''', "数位 DP 完整骨架（C++17）")],
         [P("数位 DP 三处可换零件：①附加状态（奇偶 / 余数 / 上一位 / 出现标记）；②出口返回值（计数或求和）；③循环内剪枝条件。"
            "拆位、limit、lead、自由身记忆化四步原封不动。")]),
    ],
    [P("拿到新题先判模板：小集合选排 / 棋盘状态用状压（加元素 2ⁿ·n，拆集合 3ⁿ）；大区间数位性质计数用数位 DP（位数 × 状态 × 10）。"),
     P("坑：状压改集合含义后忘改答案格子；子集拆分计数重算两遍；数位 DP 把带 limit/lead 的状态写进记忆化表。")],
    cover="覆盖：状压三零件 / 数位 DP 三零件 / 3ⁿ 枚举子集",
    tags=["模型：状压与数位模板", "换零件清单", "坑：3ⁿ 只在拆集合时用"],
))

SEC.append(WARN("这一节的 6 个坑，按症状记", [
    "掩码位记错一位（把第 i 个元素写成 1&lt;&lt;(i+1)）：<b>WA</b> 或答案少一半；"
    "n = 15 时还可能访问 <code>1&lt;&lt;15</code> 这一个越界状态 → <b>RE</b>。写完先打印每个单元素掩码对照。",
    "状压 f 没初始化成 INF（全局数组默认 0）：min 永远得到 0，输出 <code>0.00</code> → <b>WA</b>。",
    "把 <code>1&lt;&lt;n</code> 当成常量写死在数组里：n 变了就少一半空间；按 <b>n 的最大值</b>开（如 <code>1&lt;&lt;15</code>），不要按输入。",
    "数位 DP 把带 limit 的状态也写进 f：之后自由状态查到这个被上界限制过的错值 → <b>WA</b>，且小数据往往查不出来。",
    "lead 处理错（该跳过时去比较，或忘记 lead 直接算）：前者答案偏小，后者把首位当 0 比较，"
    "连 <code>[1,10]</code> 这种样例都会错。",
    "把 <code>1&lt;&lt;k</code> 用在 k ≥ 31 的地方，或给 <code>__builtin_popcount</code> 传负数："
    "前者未定义行为，后者按补码数出一堆 1 → 拿去做数组下标直接 <b>RE</b>。",
]))

SEC.append(REPRO("关掉页面，把 P1433 的完整代码从零敲一遍，n = 4 时确认输出 7.41。",
                "改一改①：把 <code>f[S][i]</code> 的第二维去掉，只留 <code>f[S]</code>，然后跑样例。"
                "它会输出一个偏小的错值——亲手体验“最后一口在哪”为什么非记不可。",
                "改一改②：把外层循环换成“按 <code>__builtin_popcount(S)</code> 从小到大”枚举"
                "（外层 k = 1..n，内层 S，popcount 不等于 k 就 continue），答案不变。"
                "这说明真正的依赖关系是“每次只多一个元素”，数值递增只是实现它的最省事写法。",
                "改一改③：在 P2657 的 dfs 开头加一句 <code>++cnt</code>，输出 cnt 和“状态总数 × 10”对照，"
                "亲眼看到它只有几千而不是 2×10⁹。"))

# ---------------------------------------------------------------- 数学补给
M = MATH("2ⁿ 与 3ⁿ：状压的两条复杂度线", [
    P("状压 DP 的费用永远是“状态数 × 每个状态的转移数”。状态数 = 2ⁿ ×（状态里那几维），转移数通常是 n，"
      "所以总量是 <b>2ⁿ·n²</b> 或 <b>2ⁿ·n</b>。先把这张表记住："),
    T(["n", "2ⁿ", "2ⁿ·n", "3ⁿ", "判决"], [
        ["10", "1024", "1.0×10⁴", "59049", "随便做"],
        ["15", "32768", "4.9×10⁵", "1.4×10⁷", "2ⁿ 轻松；3ⁿ 也还行"],
        ["18", "262144", "4.7×10⁶", "3.9×10⁸", "2ⁿ 稳；3ⁿ 超时"],
        ["20", "1048576", "2.1×10⁷", "3.5×10⁹", "2ⁿ·n² 已 4×10⁸，要压常数"],
        ["24", "16777216", "4×10⁸", "2.8×10¹¹", "内存和时间都爆"],
    ]),
    P("<b>3ⁿ 是怎么来的。</b>枚举子集的总次数是 Σ<sub>mask</sub> 2<sup>popcount(mask)</sup>。"
      "按 popcount 分组：有 C(n,k) 个 mask 含 k 个 1，每个枚举 2ᵏ 个子集，于是"),
    P("Σ<sub>k</sub> C(n,k)·2ᵏ = (1 + 2)ⁿ = <b>3ⁿ</b>（二项式定理，取 x = 1、y = 2）"),
    P("这也解释了 3ⁿ 比 4ⁿ 便宜在哪：所有 (sub, mask) 对是 4ⁿ 种，加上 sub ⊆ mask 这条约束后只剩 3ⁿ 种——"
      "每个元素只有三种身份：不在 mask 里、在 mask 里但不在 sub 里、在 sub 里。"),
    P("<b>另一个常用恒等式。</b>所有子集的元素个数之和 Σ<sub>S</sub> |S| = n·2<sup>n−1</sup>："
      "每个元素恰好出现在一半的子集里。所以“对所有子集求大小之和”不需要枚举，直接套公式。"),
    P("<b>数位 DP 的费用则是另一个量级。</b>状态数 = 位数 × 附加状态，转移固定 10 次。"
      "以 windy 为例：10 位 × 10 种 prev = 100 个状态，总转移约 10³ 次。"
      "b 从 10⁹ 涨到 10¹⁸ 只是位数从 10 变成 19，费用翻一倍都不到——<b>这就是“复杂度只看位数”的含义</b>。"),
])


CHECK = [
    "能说出 2¹⁵ 等于多少，并估出 f[1&lt;&lt;15][15] 的 double 数组占多少内存。",
    "能解释为什么状压 DP 按 S 递增枚举就是合法顺序，不需要额外排序或拓扑。",
    "能默写“加入元素、移出元素、判断元素在不在”三个位运算，并说清 <code>x &amp; 1 == 0</code> 错在哪。",
    "能手写 popcount 的 O(1) 递推版，并解释它凭什么只查一次表。",
    "能说清 limit 和 lead 各自防的是什么错，写漏一个会发生什么。",
    "能解释为什么“顶格”和“前导零”的状态不能写进记忆化表。",
    "能手算 windy 数在 [1,10] 的答案是 9，并指出 10 不合法是因为 |1−0| = 1 &lt; 2。",
]

CH2 = CH(
    "互不侵犯", "P1896", "提高+/省选-", "https://www.luogu.com.cn/problem/P1896",
    [
        P("在 N×N 的棋盘里放 K 个国王，使它们互不攻击。国王能攻击它上下左右以及四个斜方向上相邻的格子，一共 8 个格子。"),
        P("求合法的摆放方案数。"),
        P("输入格式：一行两个整数 N、K（1 ≤ N ≤ 9，0 ≤ K ≤ N×N）。"),
        P("输出格式：一行一个整数，方案总数。"),
    ],
    hint=[
        "一行只有 N ≤ 9 个格子，“这一行哪几格放了国王”正好用一个 0..2^N−1 的整数表示。",
        "两行能不能拼，只看这两行的状态：同列不能都有、左右两个斜方向也不能都有——三件事全是位运算。",
        "别急着枚举 512×512 个状态对：单行内部合法的状态很少（N = 9 时只有 89 个），先筛出来再两两配对。",
    ],
    idea=[
        "状态 dp[i][j][s]：前 i 行一共放了 j 个国王、第 i 行状态是 s 的方案数。",
        "单行合法：本行没有左右相邻的国王，即 s &amp; (s&lt;&lt;1) == 0。",
        "两行兼容（a 在下面、b 在上面）：(a &amp; b) == 0 保证同列不同时放；(a &amp; (b&gt;&gt;1)) == 0 与 ((a&gt;&gt;1) &amp; b) == 0 保证两个斜方向不同时放。",
        "转移：dp[i][j][s] += dp[i−1][j−popcount(s)][p]，p 取遍与 s 兼容的上一行状态。",
        "边界：dp[0][0][0] = 1，第 0 行当哨兵，什么都不放。答案：Σ_s dp[N][K][s]。",
        "为什么只压一行：攻击只跨相邻两行，更早的行不会再被引用，所以“上一行状态”就是全部需要的历史——无后效性。",
        "复杂度：合法状态 ≤ 89，兼容对约 89×25；再枚举行数 9 与国王数 K ≤ 81，合计约 2×10⁶ 次加法。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int n, K;
long long dp[10][82][512];     // dp[行][已放国王数][本行状态]
int ones[512];                 // 每个状态里有几个 1
vector<int> masks;             // 单行内部合法的状态
vector<int> compat[512];       // compat[s]：能放在 s 上一行的所有状态

bool ok(int s) { return (s & (s << 1)) == 0; }        // 本行没有左右相邻的国王

bool fit(int a, int b) {                              // a 在下面，b 在上面
    if (a & b) return false;                          // 同一列
    if (a & (b >> 1)) return false;                    // 左上
    if ((a >> 1) & b) return false;                    // 右上
    return true;
}

int main() {
    scanf("%d %d", &n, &K);
    int full = 1 << n;
    for (int s = 0; s < full; ++s) ones[s] = __builtin_popcount(s);
    for (int s = 0; s < full; ++s) if (ok(s)) masks.push_back(s);
    for (int a : masks)
        for (int b : masks)
            if (fit(a, b)) compat[a].push_back(b);

    dp[0][0][0] = 1;                                   // 第 0 行（哨兵）什么都不放，方案数 1
    for (int i = 1; i <= n; ++i)
        for (int s : masks) {
            int c = ones[s];
            for (int j = c; j <= K; ++j)
                for (int p : compat[s])
                    dp[i][j][s] += dp[i - 1][j - c][p];   // 本行放 c 个，上一行放 j-c 个
        }

    long long ans = 0;
    for (int s : masks) ans += dp[n][K][s];
    printf("%lld\n", ans);
    return 0;
}
''',
    explain=[
        ("if (ok(s)) masks.push_back(s);", "把 512 个状态里的非法状态提前删掉，后面所有循环只在合法状态上跑。"),
        ("for (int a : masks) for (int b : masks) if (fit(a, b)) compat[a].push_back(b);", "兼容关系只与两行状态有关，与行号、与已放几个国王都无关，预处理一次全题复用。"),
        ("return (s & (s << 1)) == 0;", "左右相邻判定。& 的优先级低于 ==，括号必须写。"),
        ("dp[0][0][0] = 1;", "哨兵行：第 1 行必须有前驱可接，否则整张表都是 0。"),
        ("dp[i][j][s] += dp[i - 1][j - c][p];", "本行放 c 个，剩下 j−c 个由前 i−1 行负责。"),
        ("long long ans = 0;", "方案总数会超过 int，N = 9、K 在中间值时尤其明显。"),
    ],
    pitfalls=[
        "位运算优先级：(a &amp; b) == 0 不加括号时 == 会先算，整个判定失去意义。",
        "只判同列不判斜：N = 3、K = 2 时正确答案 16，漏判斜方向会算出更多。",
        "dp 用 int：N 稍大、K 适中时方案数就超过 2³¹，溢出成负数。",
        "j 从 0 开始枚举：j &lt; popcount(s) 时 dp[i−1][j−c] 下标为负，读到数组外。",
    ],
    sample="输入：\n3 2\n输出：\n16",
)

CH = CH(
    "关灯问题 II", "P2622", "普及/提高-", "https://www.luogu.com.cn/problem/P2622",
    [P("现有 n 盏灯和 m 个按钮。按下第 i 个按钮会同时作用在所有灯上，对第 j 盏灯的效果 aᵢⱼ 是三种之一："
       "为 1 时，若这盏灯亮着就关掉，否则不动；为 −1 时，若这盏灯灭着就点亮，否则不动；为 0 时不动。"),
     P("开始时所有灯都是亮的。求最少按几次按钮能让所有灯都灭掉；做不到输出 −1。"),
     P("输入格式：第一行两个整数 n、m；接下来 m 行，每行 n 个整数，第 i 行第 j 个数是 aᵢⱼ。<br>"
       "输出格式：一行一个整数，表示最少次数，或 −1。"),
     P("数据范围：1 ≤ n ≤ 10，1 ≤ m ≤ 100。")],
    hint=["“所有灯的开关情况”一共只有 2ⁿ 种，n ≤ 10，可以用一个 0..1023 的整数把它表示出来。",
          "每个按钮的效果可以在一开始就翻译成两个掩码：哪些灯会被强制关掉、哪些会被强制点亮。之后按一次就是一次位运算。",
          "每次按按钮的代价都是 1，要求最少次数——这是无权图上的最短路。"],
    idea=["<b>状态。</b>用 int S 表示当前灯的情况，第 j 位为 1 表示第 j 盏灯亮着。初始 S = (1&lt;&lt;n) − 1，目标 S = 0。",
          "<b>把按钮翻译成掩码。</b>对第 i 个按钮预处理两个整数：clr[i] 记下所有 aᵢⱼ = 1 的位（这些灯按完一定是灭的），"
          "st[i] 记下所有 aᵢⱼ = −1 的位（这些灯按完一定是亮的）。aᵢⱼ = 0 的位谁也不记，保持不变。",
          "<b>转移就是一句位运算。</b><code>T = (S &amp; ~clr[i]) | st[i]</code>：先强制清掉该灭的位，再强制置上该亮的位。"
          "为什么“强制”是对的：a = 1 时无论灯原来亮还是灭，结果都是灭；a = −1 时无论原来如何，结果都是亮。",
          "<b>算法。</b>每条边权为 1，用 BFS 从 full 出发，dist 数组记最少按几次。"
          "dist 初始化为 −1，没被访问到的点自然是 −1，正好对上“无解输出 −1”。",
          "<b>复杂度。</b>状态 2ⁿ ≤ 1024 个，每个状态试 m ≤ 100 个按钮 → 10⁵ 次位运算，可以忽略不计。",
          "<b>为什么不能贪心。</b>按下按钮可能先把某些灯点亮，暂时变差但后面更省；BFS 把所有状态都试过，才敢说“最少”。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int n, m;
int clrMask[105], setMask[105];   // 每个按钮翻译成的两个掩码
int dist[1 << 10];                // dist[S]：从“全亮”走到 S 最少按几次

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    for (int i = 1; i <= m; ++i)
        for (int j = 0; j < n; ++j) {
            int a;
            cin >> a;
            if (a == 1) clrMask[i] |= 1 << j;         // 按完这盏一定是灭 → 记住“要清掉”
            else if (a == -1) setMask[i] |= 1 << j;   // 按完这盏一定是亮 → 记住“要置上”
            // a == 0：这一位两边都不记，按完保持不变
        }

    int full = (1 << n) - 1;          // 初始：所有灯都亮
    memset(dist, -1, sizeof dist);    // −1 同时表示“没访问过”，省掉 vis 数组
    queue<int> q;
    dist[full] = 0;
    q.push(full);

    while (!q.empty()) {
        int S = q.front();
        q.pop();
        if (S == 0) break;            // 已经全灭，不用再扩展
        for (int i = 1; i <= m; ++i) {
            int T = (S & ~clrMask[i]) | setMask[i];   // 一次位运算完成“该灭的灭、该亮的亮”
            if (dist[T] == -1) {                      // 每个状态只入队一次
                dist[T] = dist[S] + 1;
                q.push(T);
            }
        }
    }

    cout << dist[0] << "\n";          // 走不到就是 −1，正好是题目要的输出
    return 0;
}''',
    explain=[
        ("clrMask[i] |= 1 << j", "把“按第 i 个按钮会让第 j 盏灯灭”记成一个掩码。预处理的好处是运行时只做位运算，不再判分支。"),
        ("(S & ~clrMask[i]) | setMask[i]", "整个转移只有这一句。先 &amp; ~clr 强制清位，再 | set 强制置位，顺序不能反——反了会被后一步覆盖。"),
        ("memset(dist, -1, sizeof dist)", "int 数组按字节填 0xFF 得到 −1。用 0 初始化就分不清“没访问过”和“距离是 0”，会重复入队到 TLE。"),
        ("int full = (1 << n) - 1", "n 盏灯全亮。起点是它、终点是 0，写成反向也行，但要记得输出换成 dist[full]。"),
        ("if (S == 0) break;", "到达终点就能收工。BFS 第一次弹出 0 时，dist[0] 已经是答案。"),
        ("cout << dist[0] << \"\\n\";", "无解时 dist[0] 一直是 −1，输出 −1 与题目要求完全一致，不需要额外判断。"),
    ],
    pitfalls=["把 a = 1 当成“翻转”（写 <code>T ^= 1 &lt;&lt; j</code>）：原题是“亮着才关”，"
              "本来就灭的灯被翻成亮，状态全错 → WA。",
              "两个掩码的作用顺序写反成 <code>(S | setMask) &amp; ~clrMask</code>：该亮的位被清掉 → WA。",
              "dist 用 0 初始化而不是 −1：无法区分未访问，队列里反复入队 → TLE，或者直接输出 0。",
              "数组只开 <code>1 &lt;&lt; 9</code>：n = 10 时最大状态是 1023，正好越界 → RE。按 n 的上界开。"],
)

LESSONS = [LESSON(
    125, "状态压缩 DP 与数位 DP",
    "两种“变形”的 DP：状压把集合压进一个 int 的低 n 位，按 S 递增枚举就自带拓扑序；"
    "数位 DP 把数字当字符串逐位填，用 pos / limit / lead 三个参数把 10¹⁸ 的区间压成一千次转移。",
    75, ["状压 DP", "数位 DP", "位运算"], "提高",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》状态压缩 DP 一节（TSP 与子集 DP）",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》关于“把状态编码成整数”的章节",
          "洛谷 P1433、P2657、P2622 题解区的高赞实现"],
)]
