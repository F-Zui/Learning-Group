# -*- coding: utf-8 -*-
"""第 18 节 · 贪心进阶：区间问题与堆"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("上一节的贪心按单一数值排序，一次 <code>sort</code> 就结束。本节按两条主线升级："
             "<b>主题一（区间与比值排序贪心）</b>把排序键换成区间端点或性价比；"
             "<b>主题二（动态最值与优先队列）</b>面对集合在过程中不断变化的问题，改用堆在 O(log n) 内维护当前最值。"))
SEC.append(Q("区间问题的排序键只有那么几个：左端点、右端点、长度、性价比。选错键的代价是整个算法错，所以要逐个排除；而动态集合每步都要取当前最值，排一次序不够，必须上堆。"))

# ================================================================ 主题一：区间贪心与性价比排序
SEC.append(INTRO(
    "区间贪心与性价比贪心：选对排序键",
    what=[
        P("区间贪心把决策对象从单个数换成区间 <code>[l, r]</code>（或可分割物品 <code>(m, v)</code>）。算法骨架仍是“定排序键 → <code>sort</code> 一次 → 线性扫一遍”，成败完全取决于排序键与扫描边界。"),
    ],
    can=[
        T(["问题", "排序键", "每一步怎么决定", "复杂度"], [
            ["区间调度（最多不重叠区间）", "右端点 r 升序", "当前 l ≥ 上一个 r 就选它", "O(n log n)"],
            ["区间选点（最少点打中所有区间）", "右端点 r 升序", "当前 l &gt; 最后一个点，就在 r 处补一个点", "O(n log n)"],
            ["区间覆盖（最少区间盖满 [1, T]）", "左端点 l 升序", "在能接上的区间里挑 r 最大的", "O(n log n)"],
            ["分数背包（可切割）", "性价比 v/m 降序", "装得下就整堆拿，装不下就切一块", "O(n log n)"],
            ["合并果子（哈夫曼）", "不排序，每次取最小的两个", "合并后把新堆放回集合（需用堆）", "O(n log n)"],
        ]),
    ],
    frame=[
        C(r'''struct Seg { int l, r; } a[N];

// 区间调度与区间选点共用同一套排序键：右端点升序
bool cmp(const Seg &x, const Seg &y) {
    if (x.r != y.r) return x.r < y.r;   // 主键：越早结束越优先
    return x.l < y.l;                   // 次键：保证严格弱序
}
// 扫描差异仅在等号：
// 调度（端点相接合法）：if (a[i].l >= last) { ++ans; last = a[i].r; }
// 选点（落左端算打中）：if (a[i].l >  last) { ++cnt; last = a[i].r; }''', "区间贪心最小骨架"),
    ],
    cover="覆盖：五类进阶贪心速查表、区间排序键与扫描骨架",
))

SEC.append(DERIVE(
    "区间调度：三个候选排序键，为什么只有右端点升序成立？",
    [P("给定 n 个时间区间 <code>[a_i, b_i]</code>，要求选出尽量多互不重叠的区间。按左端点、按长度、按右端点升序这三种直觉写法，哪两种一测就挂，唯一正确的那个凭什么成立？")],
    [
        ("反例排除：按左端点升序与按长度升序均不成立",
         [L([
             "<b>按左端点 a<sub>i</sub> 升序：</b>反例 <code>[0,100]、[1,2]、[3,4]</code>，先选 <code>[0,100]</code> 只能 1 场，最优是后两场共 2 场——开始早不代表占得少。",
             "<b>按长度 b<sub>i</sub>−a<sub>i</sub> 升序：</b>反例 <code>[0,6]、[6,10]、[0,10]</code>（或 <code>[0,5]、[4,7]、[6,10]</code>），最短区间可能卡在中间把两边同时切断。",
         ])],
         [P("两个直觉候选都在 n = 3 的小数据上直接阵亡，问题在于它们都可能吞掉大量未来可用时间。")]),
        ("替换证明：右端点最小的一定在某个最优解里",
         [P("设按右端点升序后第一个区间为 I<sub>1</sub> = [l<sub>1</sub>, r<sub>1</sub>]。任取最优解，其首场 J = [l<sub>J</sub>, r<sub>J</sub>] 必有 r<sub>J</sub> ≥ r<sub>1</sub>。"
            "把 J 替换成 I<sub>1</sub>：原最优解第二场 K 满足 l<sub>K</sub> ≥ r<sub>J</sub> ≥ r<sub>1</sub>，故 I<sub>1</sub> 与 K 不冲突且总场数不变。")],
         [P("删掉与 I<sub>1</sub> 冲突的区间后剩余问题同构，归纳即得<b>按右端点 r 升序</b>最优。同一原理落到区间选点上就是：在未覆盖区间的最右端点 r 放点，能顺带打中最多后续区间。")]),
    ],
    [P("结论：区间调度与区间选点共享同一条判据——<b>越早结束 / 越靠右放点，越不消耗未来资源</b>，统一按右端点 r 升序排序后线性扫描 O(n log n)。")],
    cover="覆盖：候选键反例排除 / 替换证明 / 调度与选点统一",
))

SEC.append(WALK(
    "区间调度：按右端点升序求最多不重叠场次",
    [P('例题 · 凌乱的 yyy / 线段覆盖 · <a href="https://www.luogu.com.cn/problem/P1803" target="_blank" rel="noopener">洛谷 P1803</a> <span class="badge diff">普及-</span> —— '
       '给定 n（≤ 10<sup>6</sup>）场比赛起止时刻 [a<sub>i</sub>, b<sub>i</sub>]（0 ≤ a<sub>i</sub> &lt; b<sub>i</sub> ≤ 10<sup>6</sup>），前一场结束时刻可立刻开始下一场，求最多参加场数。'),
     C("输入：\n3\n0 2\n2 4\n1 3\n输出：\n2", "样例")],
    [
        ("① 全局数组 + 右端点升序排序",
         [C(r'''const int N = 1000005;
struct Seg { int l, r; } a[N];          // n=10^6 必须开全局防爆栈

bool cmp(const Seg &x, const Seg &y) {
    if (x.r != y.r) return x.r < y.r;   // 主键：越早结束越优先
    return x.l < y.l;                   // 次键：严格弱序
}''', "结构体与排序键")],
         [P("n 达 10<sup>6</sup>，数组放 <code>main</code> 会爆栈，同时读入前必须关掉 <code>cin</code> 同步以免 TLE。")]),
        ("② 扫描推进：last 只在选中时更新，等号不能少",
         [C(r'''int ans = 0, last = 0;                  // 时刻均 >= 0，初值 0 安全
for (int i = 1; i <= n; ++i) {
    if (a[i].l >= last) {               // 结束时刻 == 开始时刻允许衔接
        ++ans;
        last = a[i].r;                  // 按 r 升序保证 a[i].r >= last
    }
}''', "核心扫描"),
          DIAG("flow", cap="P1803 的扫描：排序键只有一行，last 只在“真的选了”时才改", items=[
              "读入 n 与 n 个区间 [l, r]",
              {"c": "sort(a + 1, a + n + 1, cmp);", "t": "cmp 只看右端点：r 不同就比 r，r 相同再比 l（补齐严格弱序）"},
              {"c": "int ans = 0, last = 0;", "t": "last = 已选区间中最晚的结束时刻；时刻都 ≥ 0，初值 0 等价于“第一场随时能开始”"},
              {"q": "a[i].l >= last ？（这一场接得上吗）", "yes": "++ans; last = a[i].r", "no": "跳过这一场，last 保持不动"},
              "i 从 1 扫到 n 之后输出 ans",
          ]),
          DIAG("array", cap="样例 3 场按右端点排好后的实际推进：选 [0,2] → 跳过 [1,3] → 选 [2,4]，ans = 2",
               cells=["[0,2]", "[1,3]", "[2,4]"], idx=True, hl=[0, 2],
               marks={0: "选① last=2", 1: "l=1<2 跳过", 2: "l=2≥2 选②"},
               note="标记写在格子下方。等号不能少：[0,2] 在 2 时刻结束，[2,4] 在 2 时刻开始，"
                    "题目允许“结束的同一时刻立刻开始另一场”。去掉等号答案从 2 变成 1。")],
         [P("只有选中当前区间才更新 <code>last</code>；若去掉 <code>&gt;=</code> 的等号，样例 <code>[0,2]</code> 与 <code>[2,4]</code> 接不上，答案从 2 变 1。")]),
        ("③ 完整程序（P1803）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 1000005;
int n;
struct Seg { int l, r; } a[N];

// 唯一的贪心决策：按右端点升序
bool cmp(const Seg &x, const Seg &y) {
    if (x.r != y.r) return x.r < y.r;   // 主键：越早结束越优先
    return x.l < y.l;                   // 次键：保证严格弱序
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> a[i].l >> a[i].r;
    sort(a + 1, a + n + 1, cmp);        // O(n log n)，n = 10^6 也能过

    int ans = 0, last = 0;              // last = 上一场的结束时刻；时刻都 >= 0，初值 0 安全
    for (int i = 1; i <= n; ++i) {
        if (a[i].l >= last) {           // 接得上（等号不能少：t 结束、t 开始是允许的）
            ++ans;
            last = a[i].r;              // 只有真的选了才更新，这是贪心的"落子"
        }
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
         [P("总时间 O(n log n)，n = 10<sup>6</sup> 约 2×10<sup>7</sup> 次比较，1 秒内稳过。")]),
    ],
    [P("竞赛用法：问“最多互不重叠区间数”一律按<b>右端点升序</b>扫描，O(n log n)。坑点：等号 <code>&gt;=</code> 误写 <code>&gt;</code>；10<sup>6</sup> 数组开局部爆栈；未关 cin 同步 TLE。")],
    cover="覆盖：洛谷 P1803 / 区间调度（最多不重叠区间）",
    tags=["模型：区间调度", "O(n log n)", "坑：等号 / 全局数组"],
    think=[
        ('如果每个区间带一个价值，要求“选出互不重叠的区间使总价值最大”，按右端点贪心还成立吗？先造一个反例（提示：一个很长但价值极高的区间），再想正'
         '确解法要什么工具（第 15、69 节）。',
         '不成立。反例：A = [0,100] 价值 100，B = [1,2] 价值 1，C = [3,4] 价值 1。按右端点升序先选 B 再选 '
         'C，得 2；最优是只选 A 得 100。错因：带上价值以后“结束得早”不再等于“占用得少”，一个长区间可以一次换到极大收益，正文那条证明靠的'
         '是“每个区间收益相同”。正确工具是“按右端点排序 + 二分 + DP”：f[i] = max(f[i−1], f[p(i)] + v_i)，'
         'p(i) 用 upper_bound 找最后一个右端点 ≤ l_i 的区间（第 15 节），这就是第 119 节的加权区间调度。常见错路：改成'
         '按“价值 / 长度”排序想救回来——反例照样能造，两个中等价值区间就能压死一个比值更高的长区间。'),
        ('n = 10⁶ 个区间、时刻范围也只有 10⁶，除了 sort 还能怎么排？（提示：第 5 节的桶计数，按右端点扔进桶里，O(n + V)。'
         '）',
         '可以按右端点扔进桶，用第 5 节的计数排序思想：开 V = 10⁶ 个桶，把区间挂到自己的 r 上，再从时刻 1 扫到 V，每到一个时刻就处'
         '理该时刻结束的所有区间，O(n + V) ≈ 2×10⁶。而 sort 是 O(n log n)，10⁶ 个区间约 2×10⁷ 次比较，桶排'
         '序快一个量级，代价是要开 10⁶ 大小的桶数组，还要处理“同一时刻多个区间”的挂链（前向星或 vector 数组）。注意桶只按右端点分，左端'
         '点完全不用管——两个区间算法的判断只用到 r 和 last。常见错路：把桶开成 int 而不是链表，同一时刻的多个区间互相覆盖只剩一个，答案'
         '偏小。'),
        ('区间选点如果要求“每个区间至少包含 2 个点”，还能贪心吗？先试 [1,2] 这种短区间，看会不会放不下两个点。',
         '还能贪，但要把“维护一个点”改成“维护最近放下的两个点 p1 ≤ p2”：若 p1 ≥ l，两个点都在区间里，跳过；若只有 p2 ≥ l，就'
         '在 r 处补一个点；若 p2 &lt; l，就在 r−1 和 r 处各补一个。短区间放得下：[1,2] 的两个整数点 1、2 正好够，按上面'
         '的规则补 r−1、r 就能同时打中它。真正无解的是“只有一个整数点却要求两个点”的区间（如 [3,3]），要单独判掉，题面一般不会这么出。常'
         '见错路：把“每个区间 2 个点”当成“把单点版本跑两遍”——两遍之间不共享已放的点，第二遍会重新补，点数最多翻倍。'),
    ],
))

SEC.append(WALK(
    "用法 · 区间选点：同一套排序，换一个判断",
    [P("给定 n 个闭区间（如 <code>[0,2]、[1,4]、[3,5]</code>），选最少的点使每个区间至少含一个点（本例选点 2 与 5，共 2 个）。排序键与区间调度完全一致，仅扫描判断改为 <code>l &gt; last</code>。"),
     C("输入：\n3\n0 2\n1 4\n3 5\n输出：\n2", "样例"),
     P('对应题目：<a href="https://www.luogu.com.cn/problem/P4053" target="_blank" rel="noopener">洛谷 P4053 建筑抢修</a> <span class="badge diff">普及/提高-</span> —— '
       'N（&lt; 1.5×10<sup>5</sup>）座建筑各有耗时 T1<sub>i</sub> 与报废时限 T2<sub>i</sub>，按右端点 T2 升序后配合大根堆反悔即可在 O(N log N) 求最多抢修数（完整题解见节末挑战题）。')],
    [
        ("① 复用右端点升序，扫描改为 l > last",
         [C(r'''int cnt = 0;
long long last = -1;                    // 坐标 >= 0，-1 等价于 -inf
for (int i = 1; i <= n; ++i) {
    if (a[i].l > last) {                // 上一个点没打中当前区间
        ++cnt;
        last = a[i].r;                  // 放在右端点，覆盖尽量多后续区间
    }
}''', "核心扫描（与区间调度仅差 2 行）")],
         [P("按 r 升序保证 <code>last ≤ a[i].r</code>，因此只要 <code>a[i].l ≤ last</code> 就已打中，仅当 <code>a[i].l &gt; last</code> 才在右端点补点。初值不能取 0，避免误判 <code>[0, x]</code> 已打中。")]),
        ("② 并排核对 >= 与 > 的分工",
         [C(r'''if (a[i].l >= last) { ++ans; last = a[i].r; }   // 调度：端点相接可再选
if (a[i].l >  last) { ++cnt; last = a[i].r; }   // 选点：点落左端已打中，不补''', "同一个 last，两种边界")],
         [P("调度问“能否接上”（等号允许选），选点问“是否漏打”（等号算打中不补），把两行放一起就不易写反。")]),
        ("③ 完整程序（区间选点）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 1000005;
int n;
struct Seg { int l, r; } a[N];

bool cmp(const Seg &x, const Seg &y) {
    if (x.r != y.r) return x.r < y.r;   // 主键：越早结束越优先
    return x.l < y.l;                   // 次键：保证严格弱序
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> a[i].l >> a[i].r;
    sort(a + 1, a + n + 1, cmp);        // O(n log n)

    int cnt = 0;
    long long last = -1;                // 还没有放点；坐标 >= 0，-1 相当于 -inf
    for (int i = 1; i <= n; ++i) {
        if (a[i].l > last) {            // 上一个点没打中这个区间
            ++cnt;
            last = a[i].r;              // 在右端点补一个点，覆盖尽量多的后续区间
        }
    }
    cout << cnt << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
         [P("复杂度 O(n log n)，同模型还有“最少箭引爆所有气球”；若要输出选点位置，在 <code>++cnt</code> 后打印 <code>a[i].r</code> 即可。")]),
    ],
    [P("竞赛用法：求“最少点覆盖所有闭区间”统一按右端点升序 + <code>l &gt; last</code> 补右端点，O(n log n)。坑点：写成 <code>l &gt;= last</code> 或把 <code>last</code> 初始化为 0（坐标可为 0）。")],
    cover="覆盖：区间选点 / 右端点升序 / l > last",
    tags=["模型：区间选点", "O(n log n)", "坑：等号方向"],
))

SEC.append(WALK(
    "用法 · 分数背包：换一个排序键，按性价比",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2240" target="_blank" rel="noopener">洛谷 P2240 部分背包问题</a> <span class="badge diff">普及-</span> —— '
       'n 堆物品各有重量 m<sub>i</sub>、价值 v<sub>i</sub>，背包容量 T，每堆可任意切割并按比例计价，求最大总价值（保留 2 位小数）。'),
     C("输入：\n3 10\n5 10\n4 6\n3 3\n输出：\n17.00", "样例：10 + 6 + 3×(1/3) = 17.00")],
    [
        ("① 性价比降序：用交叉相乘避开浮点误差",
         [C(r'''struct Item { long long m, v; } a[N];

// 性价比 v/m 降序：交叉相乘代替除法，避开 double 精度与除零问题
bool cmpRatio(const Item &x, const Item &y) {
    return x.v * y.m > y.v * x.m;       // v, m <= 10^6 时乘积 <= 10^12
}''', "性价比比较器")],
         [P("可分割时把容量看成单位格子，每格都填最贵的单位价值最优；交叉相乘纯整数运算，避免 <code>double</code> 比较误差与 <code>m == 0</code> 除零。")]),
        ("② 整堆装或按比例切一块",
         [C(r'''long long cap = T;
double ans = 0;
for (int i = 1; i <= n && cap > 0; ++i) {
    if (a[i].m <= cap) {                // 整堆装得下
        cap -= a[i].m;
        ans += a[i].v;
    } else {                            // 切最后一块后收工
        ans += 1.0 * a[i].v * cap / a[i].m;
        cap = 0;
    }
}''', "贪心装载")],
         [P("切块时必须写 <code>1.0 * v * cap / m</code> 防止整数除法截断小数；切完置 <code>cap = 0</code> 终止循环，至多切开 1 堆。")]),
        ("③ 完整程序（P2240）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 105;
int n;
long long cap;                          // 剩余容量
struct Item { long long m, v; } a[N];

// 性价比 v/m 降序：交叉相乘代替除法，避开浮点误差
bool cmpRatio(const Item &x, const Item &y) {
    return x.v * y.m > y.v * x.m;       // v, m <= 10^6 时乘积 <= 10^12，long long 安全
}

int main() {
    cin >> n >> cap;
    for (int i = 1; i <= n; ++i) cin >> a[i].m >> a[i].v;
    sort(a + 1, a + n + 1, cmpRatio);

    double ans = 0;
    for (int i = 1; i <= n && cap > 0; ++i) {
        if (a[i].m <= cap) {            // 整堆装得下，全拿
            cap -= a[i].m;
            ans += a[i].v;
        } else {                        // 只剩部分空间，按比例切一块
            ans += 1.0 * a[i].v * cap / a[i].m;
            cap = 0;
        }
    }
    cout << fixed << setprecision(2) << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
         [P("总时间 O(n log n)、空间 O(n)；仅当物品可分割时贪心成立，0/1 背包必须换 DP。")]),
    ],
    [P("竞赛用法：可切割背包一律按性价比降序贪心，O(n log n)。坑点：浮点除法比性价比、切块整数除法、切完忘置 <code>cap = 0</code>、误用到 0/1 背包。")],
    cover="覆盖：分数背包 / 性价比排序 / 交叉相乘 / 洛谷 P2240",
    tags=["模型：分数背包（可切割）", "O(n log n)", "坑：整数除法"],
))

# ================================================================ 主题二：优先队列（堆）与哈夫曼贪心
SEC.append(INTRO(
    "priority_queue（优先队列 / 堆）：动态集合的 O(log n) 最值容器",
    what=[
        P("底层是存放在数组里的<b>完全二叉树（堆）</b>：只保证父结点不劣于子结点，<code>top()</code> 永远是当前全局最值。"
          "当贪心过程需要不断把新元素放回集合并继续取最值时（如合并果子），一次性 <code>sort</code> 失效，必须使用 <code>priority_queue</code>。"),
    ],
    can=[
        L([
            "<code>q.push(x)</code> 与 <code>q.pop()</code> 各 O(log n)，<code>q.top()</code> 只读堆顶 O(1)；",
            "默认是<b>大根堆</b>（堆顶最大），传入三个模板参数配 <code>greater&lt;T&gt;</code> 变为<b>小根堆</b>；",
            "自定义结构体放进堆，需在结构体内重载 <code>bool operator&lt;(const Node &amp;o) const</code> 指定优先级。",
        ]),
    ],
    frame=[
        C(r'''priority_queue<int> mx;                                // 默认大根堆：top() 最大
priority_queue<int, vector<int>, greater<int>> mn;     // 小根堆：三个模板参数缺一不可

struct Task {
    int w;
    // operator< 回答“this 优先级是否更低（排在 o 后面）”——与 sort 的 cmp 方向相反！
    bool operator<(const Task &o) const { return w > o.w; }  // w 小的浮到堆顶
};''', "大小根堆与自定义结构体签名"),
        T(["操作 / 组成", "含义与易错点"], [
            ["push(x) / pop()", "插入 / 删除堆顶，各 O(log n)。<b>pop() 返回 void</b>，取值必须先 top() 再 pop()。"],
            ["top() / size() / empty()", "只读堆顶 O(1)；调用 top()/pop() 前必须确保非空，否则 RE。"],
            ["小根堆三参数", "①元素类型 ②底层容器 <code>vector&lt;T&gt;</code> ③比较器 <code>greater&lt;T&gt;</code>，少写容器会报大量模板错。"],
            ["operator&lt; 末尾 const", "表示不修改自身，漏写会直接编译报错且错误信息藏在 stl_queue.h 深处。"],
        ]),
        DIAG("btree", cap="堆的数组下标：依次压入 3 1 4 1 5 之后的小根堆，q[0] 是堆顶，孩子是 q[2p+1] 与 q[2p+2]",
             root={"t": "q[0]　堆顶", "cells": ["1"], "kids": [
                 {"t": "q[1]", "cells": ["1"], "kids": [
                     {"t": "q[3]　叶子", "cells": ["3"]},
                     {"t": "q[4]　叶子", "cells": ["5"]}]},
                 {"t": "q[2]　叶子", "cells": ["4"]}]},
             note="方框里是真实取值，依次压入 3 1 4 1 5 后数组是 [1, 1, 4, 3, 5]，q[0] 就是堆顶，top() 只读这一格。"
                  "父结点是 (i−1)/2：q[4] 的父是 q[1]，不是 q[3]。push 沿“自己 → 父亲”这条链上浮，"
                  "pop 把末元素搬到 q[0] 再往下沉，两者都只走 O(log n) 步。"
                  "堆只保证“父 ≤ 子”，左右孩子之间、同一层之间没有任何顺序。"),
        DIAG("array", cap="同一个堆的物理存储：q = [1, 1, 4, 3, 5]，树里每个结点就是数组里的一格",
             cells=["1", "1", "4", "3", "5"], idx=True, hl=[0],
             marks={0: "堆顶 top()", 3: "父是 q[1]", 4: "父是 q[1]"},
             note="把上面那棵树从上往下、从左往右读，正好读出 q[0..4]。"
                  "下标 i 的父是 (i−1)/2、左孩子 2i+1、右孩子 2i+2，所以 priority_queue 不用存指针。"),
    ],
    cover="覆盖：priority_queue 接口、大小根堆、operator< 与堆结构图",
))

SEC.append(DERIVE(
    "动态贪心为何必须用堆？小根堆与 operator< 的方向怎么定？",
    [P("合并果子中 1、2、9 先并出 3 后，3 比 9 小、下一轮必须优先碰它，只 <code>sort</code> 一次直接出错。为什么每次合并最轻两堆一定最优？自定义结构体放进堆时，<code>operator&lt;</code> 为何必须与 <code>sort</code> 的 <code>cmp</code> 反着写？")],
    [
        ("哈夫曼 WPL 交换论证：最轻两堆必在最深层先合并",
         [P("把合并过程画成二叉树，某堆果子被合并 d 次，其权值就被计入总代价 d 次，总代价 = Σ a<sub>i</sub> · d<sub>i</sub>（带权路径长度 WPL）。"
            "若最优树里最轻的两堆不在最深层，把它们与最深叶子交换，小权值下移、大权值上移，WPL 严格变小，矛盾！")],
         [P("验算 <code>1, 2, 9</code>：先并 1+2=3（代价 3），再并 3+9=12（代价 12），合计 15；若先并 1+9=10 再并 10+2=12 则需 22；若错用大根堆先并 9+2=11 更要 23。")]),
        ("默认大根堆 vs 小根堆：同一批数据出队方向完全相反",
         [C(r'''priority_queue<int> big;
priority_queue<int, vector<int>, greater<int>> small;
for (int x : {3, 1, 4, 1, 5}) { big.push(x); small.push(x); }
// big 出队：5 4 3 1 1 ； small 出队：1 1 3 4 5''', "大根堆与小根堆对照")],
         [P("<code>cout &lt;&lt; q.pop()</code> 编译失败，合法取值永远是 <code>int x = q.top(); q.pop();</code> 两步。")]),
        ("operator< 回答“谁在后”，与 sort 的 cmp 恰好相反",
         [P("<code>sort</code> 的 <code>cmp(a, b)</code> 返回 true 表示 <b>a 排在 b 前面</b>；而堆的 <code>operator&lt;</code> 返回 true 表示 <b>this 的优先级更低（排在 o 后面）</b>，堆顶永远是“比较意义下最大”的元素。"),
          C(r'''// 同样的效果“w 小的优先”，两处不等号正好相反：
// sort 的 cmp：   return a.w < b.w;     -> w 小的排最前
// 堆的 operator<：return w > o.w;       -> w 小的浮到堆顶''', "两处方向并排对照")],
         [P("压入 <code>{3}, {1}, {4}</code>，写 <code>w &gt; o.w</code> 时 <code>q.top().w</code> 为 1；若写反成 <code>w &lt; o.w</code> 则输出 4，这就是结构体题最高频的 WA 来源。")]),
    ],
    [P("<b>动态最值贪心用 priority_queue，每次 O(log n) 维护堆顶</b>。记住两条口诀：默认大根堆、加 <code>greater</code> 变小根堆；<code>cmp</code> 写“谁在前”、<code>operator&lt;</code> 写“谁在后”。"),
     WARN("两条入口规矩", [
         "<code>cout &lt;&lt; q.pop()</code> 直接编译错误：pop() 的返回类型是 void。",
         "堆里元素的类型必须可比较：int、pair 可以，struct 必须重载 operator&lt; 且末尾带 const。",
     ]),
     NOTE("tip", "一句口诀", [
         "口诀：<b>cmp 写“谁在前”，operator&lt; 写“谁在后”。</b>堆顶永远是“比较意义下最大”的元素。",
     ])],
    cover="覆盖：哈夫曼交换论证 / 大小根堆验证 / operator< 反向规则",
))

SEC.append(WALK(
    "合并果子：小根堆维护动态最小两堆",
    [P('例题 · 合并果子 · <a href="https://www.luogu.com.cn/problem/P1090" target="_blank" rel="noopener">洛谷 P1090</a> <span class="badge diff">普及/提高-</span> —— '
       '有 n（≤ 10<sup>4</sup>）堆果子，第 i 堆数量 a<sub>i</sub>（≤ 2×10<sup>4</sup>），每次合并两堆消耗体力为两堆之和，求合成 1 堆的最小总体力（答案 &lt; 2<sup>31</sup>）。'),
     C("输入：\n3\n1 2 9\n输出：\n15", "样例")],
    [
        ("① 声明小根堆并全部入堆",
         [C(r'''priority_queue<int, vector<int>, greater<int>> q;   // 小根堆
for (int i = 0; i < n; ++i) {
    int w; cin >> w;
    q.push(w);
}''', "小根堆初始化")],
         [P("漏写 <code>greater&lt;int&gt;</code> 会退化为默认大根堆，每轮并最大两堆，样例 <code>1 2 9</code> 错出 23。")]),
        ("② 循环 size() > 1：pop 两次、累加、新堆 push 回去",
         [C(r'''long long cost = 0;
while (q.size() > 1) {                  // 合并 n-1 次，剩 1 堆时停
    int x = q.top(); q.pop();
    int y = q.top(); q.pop();
    cost += x + y;
    q.push(x + y);                      // 新堆回堆，参与后续比较
}''', "哈夫曼合并主循环"),
          DIAG("tree", cap="合并果子 1 2 9 的哈夫曼树：总代价 = 所有内部结点的权值和 = 3 + 12 = 15",
               root={"t": "12 = 3 + 9　第 2 次合并，本次消耗 12",
                     "kids": [{"t": "3 = 1 + 2　第 1 次合并，本次消耗 3"},
                              {"t": "9　叶子，就是原始的第 3 堆"}]},
               note="叶子的深度 = 这堆果子被计入代价的次数：1×2 + 2×2 + 9×1 = 15。"
                    "先并 1+9 = 10、再并 10+2 = 12，总代价是 10 + 12 = 22；改用大根堆先并 9 与 2，得到 23。"),
          DIAG("flow", cap="合并果子的堆循环：pop 两次、push 一次，循环条件是 size() > 1 而不是 !empty()", items=[
              {"c": "priority_queue<int, vector<int>, greater<int>> q;", "t": "三个模板参数缺一不可；写成 priority_queue<int> 就是大根堆"},
              {"c": "for (int i = 0; i < n; ++i) q.push(w);", "t": "n 堆全部入堆，每堆 O(log n)"},
              {"q": "q.size() > 1 ？（还剩下不止一堆吗）", "yes": "x = q.top(); q.pop();  y = q.top(); q.pop();  cost += x + y;  q.push(x + y);", "no": "只剩 1 堆，合并结束"},
              {"c": "cout << cost << '\\n';", "t": "输出 n−1 次合并的累计消耗"},
          ])],
         [P("循环条件写成 <code>!q.empty()</code> 会在最后一轮第二次 <code>pop()</code> 崩溃 RE；忘记 <code>q.push(x + y)</code> 会丢失新堆导致结果错乱。")]),
        ("③ 完整程序（P1090）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    // 三个模板参数：元素类型、底层容器、比较器。greater 表示小的优先 -> 小根堆
    priority_queue<int, vector<int>, greater<int>> q;
    for (int i = 0; i < n; ++i) {
        int w;
        cin >> w;
        q.push(w);
    }

    long long cost = 0;                 // 本题保证答案 < 2^31，但用 long long 不亏
    while (q.size() > 1) {              // 合并 n-1 次，剩 1 堆时结束
        int x = q.top(); q.pop();       // 当前最轻的两堆
        int y = q.top(); q.pop();
        cost += x + y;                  // 这次合并消耗的体力
        q.push(x + y);                  // 新堆放回集合，参与后面的合并
    }
    cout << cost << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
         [P("合并 n − 1 次，每次 O(log n)，总时间 O(n log n)、空间 O(n)。")]),
    ],
    [P("竞赛用法：每次合并/选取的代价为两者之和且结果回集合，直接用小根堆实现哈夫曼贪心，O(n log n)。坑点：错用大根堆、<code>!q.empty()</code> 空堆 RE、忘记 <code>push(x + y)</code>。")],
    cover="覆盖：洛谷 P1090 / 哈夫曼 + 优先队列",
    tags=["模型：哈夫曼 / 堆", "O(n log n)", "坑：大根堆 / 空堆"],
    think=[
        ('合并果子如果改成“每次只能合并相邻的两堆”，每次取最小的相邻对还对吗？先手算 4 组数据找反例，再看第 122 节的区间 DP——这是“加一个'
         '限制，贪心就退化成 DP”的典型。',
         '不对。反例 6 4 4 6：贪心先并中间两个 4（代价 8）得 6 8 6，再并 6+8（14）得 14 6，最后 20，合计 42；最优是'
         '先并 6+4 和 4+6（各 10），再 10+10 = 20，合计 40。错因：“相邻”把可交换的范围锁死了——交换两次合并的顺序会改变中'
         '间结果的相邻关系，上一节“交换不变差”的前提直接崩了。解法是区间 DP：f[l][r] = min over k of (f[l][k] +'
         ' f[k+1][r]) + sum(l..r)，O(n³)，第 122 节。常见错路：以为“只在相邻里挑最小的”是原题加了个小限制——它其实把'
         '问题从排序贪心换成了另一类算法。'),
        ('合并果子如果每次可以合并任意 3 堆，会多出什么麻烦？提示：每次减少 2 堆，要保证最后正好剩 1 堆，可能需要补几个 0 堆。补几个？',
         '变成 k 叉哈夫曼：每次取最小的 3 堆合并，代价加三者之和，再把新堆放回堆里，O(n log n)。麻烦在于“每次少 2 堆”要求 (n−'
         '1) 能被 2 整除，否则最后剩 2 堆、没法按“合 3 堆”的规则收尾；标准做法是先补若干个权值为 0 的堆，补的个数是 (2 − (n−'
         '1) mod 2) mod 2，也就是 n 为偶数补 1 个、n 为奇数补 0 个。补 0 不影响最优性（0 最小、只会被最先合并），但让每'
         '个内部结点都恰好有 3 个孩子，深度与代价的对应关系才成立。常见错路：忘了补 0，最后硬把 2 堆并成 1 堆——那等于允许一个结点只有 2'
         ' 个孩子，代价被算小。'),
    ],
))

# ---------------------------------------------------------------- 易错与动手复现
SEC.append(WARN("这一节的 5 个坑，每个都有具体症状", [
    "在空堆上 <code>q.top()</code> 或 <code>q.pop()</code>：未定义行为，通常 <b>RE</b>（段错误）。"
    "合并果子的循环条件必须是 <code>q.size() &gt; 1</code>。",
    "合并果子错用大根堆（漏写 greater）：每轮合并最大的两堆，样例 3 / 1 2 9 会输出 23 而不是 15 → <b>WA</b>。"
    "这种错最容易藏在“样例过了”的错觉后面，一定要用这组数据验证。",
    "operator&lt; 写成 <code>return w &lt; o.w;</code> 以为是小根堆：堆顶其实是最大值 → <b>WA</b>，"
    "而且结构体题通常没有小样例能暴露它。",
    "cmp 或 operator&lt; 里用 <code>&lt;=</code>、<code>&gt;=</code>：破坏严格弱序，std::sort 可能越界写内存 → "
    "<b>RE</b>；开 -fsanitize 会报 invalid comparator。",
    "区间调度按左端点或区间长度排序，用 [0,100]、[1,2]、[3,4] 或 [0,6]、[6,10]、[0,10] 一测就 <b>WA</b>；"
    "n = 10⁶ 时不关 cin 同步会 <b>TLE</b>，把 10⁶ 的数组开在 main 里会 <b>RE</b>（爆栈）。",
]))

SEC.append(REPRO("关掉页面，把 P1803 的代码从零敲一遍并提交，确认样例输出 2。",
                "改一改①：把 <code>a[i].l &gt;= last</code> 的等号去掉，用数据 <code>2 / 1 2 / 2 3</code> 试。"
                "正确答案是 2（第一场 2 时刻结束，第二场 2 时刻开始，可以接着打），改完变成 1。",
                "改一改②：合并果子把 <code>greater&lt;int&gt;</code> 删掉变成大根堆，跑 <code>3 / 1 2 9</code>，"
                "看答案从 15 变成 23。亲手体会一次“堆的方向决定贪心方向”。"))

# ---------------------------------------------------------------- 数学补给
M = MATH("合并果子的代价 = 哈夫曼树的带权路径长度", [
    P("把每次合并画成一个新结点，两个孩子是参与合并的两堆。n 堆最终合并成一棵树："
      "<b>叶子是原始堆，内部结点是合并出来的新堆</b>，共 n − 1 个内部结点。"
      "某堆果子被合并 d 次，它的数量就在 d 个内部结点的权值里各出现一次，所以"),
    P("总代价 = Σ（内部结点权值）= Σ a_i × d_i，d_i 是叶子的深度。这个量叫 <b>带权路径长度 WPL</b>，"
      "也就是哈夫曼编码里的平均码长项。例：a = 1, 2, 3, 4，"
      "合并 1+2 = 3、再合并 3+3 = 6、最后 6+4 = 10，总代价 19；检验深度：1、2 深度 3，3 深度 2，4 深度 1，"
      "1×3 + 2×3 + 3×2 + 4×1 = 19。"),
    P("<b>为什么“取最小的两堆”最优？</b>最轻的两堆在最优树里一定是最深的一对兄弟；"
      "否则把它们与最深的叶子交换，小权值下移、大权值上移，WPL 严格变小，与最优性矛盾。"),
    P("规模：n 堆合并 n − 1 次，每次堆操作 O(log n)，总 O(n log n)。树深最坏可到 n − 1，代价不能按 log n 估。"
      "P6033（n 到 10⁷）必须用 long long 并换 O(n) 做法。"),
])

CHECK = [
    "能说出区间调度的三个候选排序键，并各给一个反例或一句证明。",
    "能写出小根堆的完整声明，并解释三个模板参数分别是什么。",
    "知道 operator&lt; 与 sort 的 cmp 方向相反，能现场写出“w 最小的在堆顶”的版本。",
    "能在 O(1) 时间里判断“区间调度”和“区间选点”的判断条件差在哪里（&gt;= 与 &gt;）。",
    "能不看书写出合并果子的堆循环，并解释为什么新堆要 push 回去。",
    "看到“每步取当前最优 + 集合动态变化”，能立刻想到用堆而不是 sort。",
]

CH = CH(
    "建筑抢修", "P4053", "普及/提高-", "https://www.luogu.com.cn/problem/P4053",
    [P("有 N 个受损建筑，只有一个修理工。修第 i 个建筑需要 T1_i 秒，如果它在 T2_i 秒之内还没有修完就会报废。"
       "修理工一次只能修一个，求最多能抢修多少个建筑。"),
     P("输入格式：第一行一个整数 N；接下来 N 行，每行两个整数 T1_i、T2_i。"),
     P("输出格式：一行一个整数 S，表示最多能抢修的建筑数。"),
     P("数据范围：1 ≤ N &lt; 150000，1 ≤ T1_i &lt; T2_i &lt; 2³¹。")],
    hint=["报废时间早的建筑必须优先处理，否则一定来不及。先按 T2 升序排序，再想“排好序之后怎么决定修不修”。",
          "如果某一刻发现总时间已经超过当前建筑的报废时间，说明前面选多了——该从已选的里面去掉一个，"
          "去掉哪个最划算？",
          "去掉“最费时”的那个能让总时间降得最多，而建筑个数不变。用一个大根堆维护已选建筑的修复时间。"],
    idea=["<b>排序。</b>按报废时间 T2 升序。若存在一种方案能修 k 个，把它们按 T2 升序排列也不会违反任何报废时间。",
          "依次处理每个建筑，维护：已选集合 S、总修复时间 sum、一个存 S 中所有 T1 的大根堆。",
          "若 sum + T1_i ≤ T2_i：直接加入 S。它在 S 里最后修，前面已选建筑的完成时间不变，"
          "所以只要它自己赶得上，整个 S 仍然合法。",
          "若 sum + T1_i &gt; T2_i：加不进第 |S| + 1 个，最多只能保持 |S| 个。此时如果堆顶（S 里最费时的）"
          "&gt; T1_i，就用当前建筑替换它：个数不变、sum 变小；而且当前建筑 T2 最大、排在最后，"
          "替换后每个前缀的完成时间都不会变大，合法性保住。若堆顶 ≤ T1_i，替换只会让 sum 更大，什么也不做。",
          "最后答案就是堆的大小。复杂度 O(N log N)，N = 1.5×10⁵ 轻松过。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 150005;
int n;
struct Build { int t1, t2; } a[N];

// 按报废时间升序：越早报废越先考虑
bool cmp(const Build &x, const Build &y) {
    if (x.t2 != y.t2) return x.t2 < y.t2;
    return x.t1 < y.t1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> a[i].t1 >> a[i].t2;
    sort(a + 1, a + n + 1, cmp);

    priority_queue<int> q;      // 大根堆：已选建筑的修复时间，堆顶最费时
    long long sum = 0;          // 已选建筑的总耗时，最大约 1.5e5 * 2^31，必须 long long

    for (int i = 1; i <= n; ++i) {
        if (sum + a[i].t1 <= a[i].t2) {
            sum += a[i].t1;             // 赶得上，直接修
            q.push(a[i].t1);
        } else if (!q.empty() && q.top() > a[i].t1) {
            // 赶不上：用当前建筑换掉已选里最费时的那个，数量不变、总时间变小
            sum -= (long long)q.top() - a[i].t1;
            q.pop();
            q.push(a[i].t1);
        }
        // 否则当前建筑直接放弃：换了只会更慢
    }

    cout << q.size() << '\n';       // 堆里剩几个就是最多能修几个
    return 0;
}''',
    explain=[
        ("sort(a + 1, a + n + 1, cmp);",
         "按报废时间排序。这一步定下了“修的顺序就是处理顺序”，后面所有判断都基于这个顺序。"),
        ("priority_queue<int> q;",
         "这里要的是<b>大根堆</b>：每次想知道“已选里最费时的是谁”，所以用默认的 priority_queue，不要加 greater。"),
        ("if (sum + a[i].t1 <= a[i].t2)",
         "当前建筑排在这一批的最后修，只要它的完成时刻不超过自己的报废时间，前面已选的完成时刻都没变，整批仍合法。"),
        ("sum -= (long long)q.top() - a[i].t1;",
         "先减后加写成一句。括号里显式转 long long，避免 int 减法在极端数据下出问题。"),
        ("cout << q.size();",
         "答案不是 sum、不是 cnt，而是集合大小。q.size() 的类型是 size_t，直接输出没问题。"),
    ],
    pitfalls=["用 int 存 sum：N = 1.5×10⁵、T1 接近 2³¹ 时总和远超 int → 溢出成负数，判断全乱，WA 一片。",
              "把替换条件写成 q.top() &lt; a[i].t1（方向反了）：换成更费时的建筑，sum 变大，答案偏小 → WA。",
              "忘了先判空就 q.top()：第一栋建筑赶不上且堆为空时 RE。",
              "按 T1 或按 T2/T1 排序：必须按 T2 升序，其他键都能构造反例。"],
)

LESSONS = [LESSON(
    18, "贪心进阶：区间问题与堆",
    "区间问题的四种排序键与两个证明；把“每步取当前最优”从排序升级到堆："
    "用 priority_queue 与 greater 解决合并果子，用大根堆 + 反悔解决建筑抢修。",
    65, ["区间调度", "优先队列", "哈夫曼"], "普及/提高-",
    SEC, math=M, check=CHECK, challenge=CH,
    refs=["《算法竞赛进阶指南》第 0x07 节：贪心（区间问题与哈夫曼树）",
          "《算法竞赛试炼场：洛谷 300 题精析》贪心章：线段覆盖与合并果子",
          "洛谷 P1803、P1090、P4053 题解区的高赞证明"],
)]
