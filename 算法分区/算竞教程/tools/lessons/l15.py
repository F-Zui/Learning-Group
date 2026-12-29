# -*- coding: utf-8 -*-
"""第 15 节 · 二分查找与二分答案"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 0. 本节概述
SEC.append(P("本节覆盖二分的三大核心主题：<b>标准库 <code>lower_bound</code> / <code>upper_bound</code> 与排序二分</b>（P1918）、<b>手写整数二分与 <code>mid</code> 取整防死循环铁律</b>，以及把最优化翻译成判定问题的<b>二分答案</b>（P1873）。三者共享同一本质——靠单调性每次排除一半候选，把线性扫描压成 O(log) 轮。"))
SEC.append(Q("二分的本质不是“找”，是“排除”：每一次判断都要让你能一次性丢掉一半候选。丢掉一半的前提是——候选是有序或单调的。"))

# ==========================================================================
# 主题 1：标准库二分（lower_bound / upper_bound）与排序二分
# ==========================================================================
SEC.append(INTRO(
    "lower_bound 与 upper_bound：有序区间查找与三段划分",
    what=[P("C++ 标准库在已按 <code>&lt;</code> 排好序（单调不减，允许重复）的半开区间 <code>[首, 尾后)</code> 上做二分：<code>lower_bound</code> 返回第一个 <b>≥ x</b> 的迭代器，<code>upper_bound</code> 返回第一个 <b>&gt; x</b> 的迭代器，均找不到时返回尾后指针。")],
    can=[L([
        "O(log n) 定位第一个 ≥ x（<code>lo</code>）、第一个 &gt; x（<code>up</code>）与最后一个 ≤ x（<code>up - 1</code>）；",
        "一次减法 <code>up - lo</code> 算出 x 出现次数，<code>lo &lt; up</code> 或 <code>p &lt;= n &amp;&amp; a[p] == x</code> 干净判存在；",
        "乱序静态数组先 O(n log n) 排序并绑定原下标（<code>pair&lt;值, 原位置&gt;</code>），再 O(log n) 响应大量询问。",
    ])],
    frame=[
        C(r'''// 1-based 数组 a[1..n]：右端必须写尾后指针 a + n + 1（不含）
int lo = lower_bound(a + 1, a + n + 1, x) - a;   // 第一个 >= x（范围 1..n+1）
int up = upper_bound(a + 1, a + n + 1, x) - a;   // 第一个 >  x（范围 1..n+1）
int cnt = up - lo;                               // x 出现次数
bool has = (lo < up);                            // 等价于 lo <= n && a[lo] == x
int le  = up - 1;                                // 最后一个 <= x 的位置''', "标准库二分最小骨架"),
        T(["组成 / 关系", "含义与边界规则"], [
            ["首 / 尾后指针", "<code>[a + 1, a + n + 1)</code> 左闭右开；写成 <code>a + n</code> 会漏掉 <code>a[n]</code>"],
            ["三段划分", "<code>[1, lo)</code> 全 &lt; x，<code>[lo, up)</code> 全 == x，<code>[up, n]</code> 全 &gt; x"],
            ["极端值边界", "x 比全部元素大时两者均返回 <code>n + 1</code>（直接解引用越界）；比全部小均返回 1"],
            ["判存在铁律", "单用 <code>lower_bound</code> 时必须同时查 <code>p &lt;= n &amp;&amp; a[p] == x</code>"],
        ]),
        DIAG("array", cap="P1918 排完序后的数组：存的是 (值, 原位置) 两个分量，二分只在「值」这一维上走",
             cells=["1", "2", "3", "4"], idx=True, hl=[2],
             marks={0: "原位置 3", 1: "原位置 4", 2: "原位置 1", 3: "原位置 2"},
             note="输入 3 4 1 2 排成 (1,3) (2,4) (3,1) (4,2)。问 m = 3 命中下标 2 输出原位置 1；问 m = 5 返回尾后 4，p < n 为假输出 0。"),
    ],
    cover="覆盖：lower_bound / upper_bound / 三段划分 / 尾后指针",
    think=[
        ("“第一个 &gt; x 的位置”和“最后一个 ≤ x 的位置”差几？能不能用其中一个算出另一个？"
         "如果有 10⁵ 次询问、每次都要答这两个数，总复杂度是多少？",
         "差 1：“第一个 &gt; x 的位置”记作 up，则“最后一个 ≤ x 的位置”就是 up − 1，正文直接写了 <code>int le = up - 1;</code>；"
         "同理“第一个 ≥ x 的位置”是 lo，而“最后一个 &lt; x”是 lo − 1。"
         "一次询问里 lo、up 各查一次，就同时得到“出现次数 = up − lo”和“最后一个 ≤ x = up − 1”，10⁵ 次询问总 O(10⁵ × 20) ≈ 2×10⁶ 次比较。"
         "常见错路：把“最后一个 ≤ x”写成 lower_bound − 1——那是“最后一个 &lt; x”，x 存在时答案正好差 1，x 不存在时才碰巧对。"),
    ],
))

SEC.append(DERIVE(
    "为什么尾后指针必须写 a + n + 1，且判存在要查两个条件？",
    [P("<code>lower_bound</code> 返回的是迭代器而非下标，还可能指向数组末尾之外；若只查一次位置或漏写 +1，往往在边界样例悄悄 WA 或 RE。")],
    [("半开区间与三种返回情形",
      [P("对 <code>a[1..6] = {1, 2, 2, 2, 5, 7}</code> 调用 <code>lower_bound(a + 1, a + 7, x) - a</code>："),
       C(r'''int a[7] = {0, 1, 2, 2, 2, 5, 7};
int p = lower_bound(a + 1, a + 7, 2) - a;   // p = 2（命中第一个 2）
int q = lower_bound(a + 1, a + 7, 3) - a;   // q = 5（不命中，落在第一个 >3 的 5）
int r = lower_bound(a + 1, a + 7, 9) - a;   // r = 7（全 <9，落到尾后越界！）''', "三种返回情形")],
      [P("验证：只有 <code>p</code> 同时满足 <code>p &lt;= n</code> 且 <code>a[p] == x</code>；<code>q</code> 落在范围内但值不对，<code>r</code> 直接越界，若不先判范围读 <code>a[r]</code> 会 RE。写成 <code>a + n</code> 更会把 <code>a[n]</code> 排除出区间。")]),
     ("配对 upper_bound：一次减法搞定计数与存在性",
      [P("<code>lower_bound</code> 定出等于 x 段的起点 <code>lo</code>，<code>upper_bound</code> 定出起点之后的尾后 <code>up</code>，于是出现次数 = <code>up - lo</code>，存在性 = <code>lo &lt; up</code>，最后一个 ≤ x = <code>up - 1</code>。")],
      [P("验证：在 <code>{1, 2, 2, 2, 5}</code> 中查 x = 2 得 lo = 2、up = 5、cnt = 3；查 x = 3 得 lo = up = 5、cnt = 0、has = false，无需任何特判。")])],
    [P("<code>lower_bound</code> 与 <code>upper_bound</code> 配合把有序数组切成 <code>&lt; / == / &gt;</code> 三段：<b>尾后指针不含右端，单用判存在必查 <code>p &lt;= n &amp;&amp; a[p] == x</code></b>。")],
    cover="覆盖：尾后指针防漏 / 双条件判存在 / up−lo 计数",
))

SEC.append(WALK(
    "保龄球：排序 + 二分，把原下标一起带着",
    [P('例题 · 保龄球 · <a href="https://www.luogu.com.cn/problem/P1918" target="_blank" rel="noopener">洛谷 P1918</a> <span class="badge diff">普及-</span> —— 给 n（≤ 10<sup>5</sup>）个互不相同的瓶子数 a<sub>i</sub>（≤ 10<sup>9</sup>），Q（≤ 10<sup>5</sup>）次询问值为 m 的原位置编号（1..n），不存在输出 0。'),
     C("输入：\n4\n3 4 1 2\n3\n3\n4\n5\n输出：\n1\n2\n0", "样例")],
    [("① 绑定 (值, 原位置) 并排序",
      [P("二分要求有序但答案要原位置，必须在排序前用 <code>pair&lt;int, int&gt;</code> 把瓶子数与 1..n 下标绑在一起。"),
       C(r'''vector<pair<int, int>> v(n);
for (int i = 0; i < n; ++i) {
    cin >> v[i].first;
    v[i].second = i + 1;
}
sort(v.begin(), v.end());''', "绑定原下标并排序")],
      [P("若只排一维数组，排序后原位置永久丢失；<code>pair</code> 默认先比 <code>first</code>，且瓶子数互不相同，顺序唯一。")]),
     ("② 用 make_pair(m, 0) 探针二分并双条件判存在",
      [P("查询第一个不小于 <code>(m, 0)</code> 的元素，同时校验 <code>p &lt; n &amp;&amp; v[p].first == m</code>，命中输出 <code>v[p].second</code>。"),
       C(r'''int p = lower_bound(v.begin(), v.end(), make_pair(m, 0)) - v.begin();
if (p < n && v[p].first == m) cout << v[p].second << "\n";
else                          cout << 0 << "\n";''', "二分查找与输出原位置")],
      [P("所有原位置 ≥ 1，故探针 <code>second = 0</code> 必落在第一个 <code>first ≥ m</code> 的位置；答案是 <code>v[p].second</code> 而非下标 <code>p</code>。")]),
     ("③ 完整程序（P1918）",
      [P("整合排序与 Q 次二分查询，直接可编译提交。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<pair<int, int>> v(n);        // (瓶子数, 原位置 1..n)
    for (int i = 0; i < n; ++i) {
        cin >> v[i].first;
        v[i].second = i + 1;            // 先把原位置记下来，排序后就找不回来了
    }

    sort(v.begin(), v.end());           // pair 默认按 first 排，值互不相同，顺序唯一

    int q;
    cin >> q;
    while (q--) {
        int m;
        cin >> m;
        int p = lower_bound(v.begin(), v.end(), make_pair(m, 0)) - v.begin();   // 第一个 >= m 的位置
        if (p < n && v[p].first == m) cout << v[p].second << "\n";              // 命中
        else                          cout << 0 << "\n";                        // 不存在
    }
    return 0;
}''', "完整代码（P1918）")],
      [P("复杂度 O((n + Q) log n) ≈ 2×10<sup>6</sup> 次比较，比暴力 O(nQ) 快四个数量级，常数也比 <code>std::map</code> 更小。")])],
    [P("题型特征：静态乱序数据 + 大量查值并输出原编号 → <code>pair&lt;值, 原下标&gt;</code> + 排序 + <code>lower_bound</code>，总 O((n + Q) log n)。坑点：丢原下标、判存在漏 <code>first == m</code>、错输出 <code>p</code>。")],
    cover="覆盖：洛谷 P1918 / 排序 + lower_bound + 原下标",
    tags=["模型：排序 + 二分查找", "O((n+Q) log n)", "坑：原下标要一起排", "坑：判存在要两个条件"],
    think=[
        ("数组要支持动态插入、删除，还要能“找第一个 ≥ x”。二分还成立吗？需要换成什么结构？",
         "不成立。普通数组上插入/删除要搬移 O(n) 个元素，而且“第一个 ≥ x”要求随时有序，二分本身救不了。"
         "要换成平衡树（<code>std::set</code> 的 <code>lower_bound</code>，插入、删除、查询都是 O(log n)），"
         "或者值域不大时用树状数组 / 线段树维护“下标 = 值、点上是出现次数”，查询走树状数组上二分，O(log V)。"
         "正文 P1918 用的是“排序 + 二分”，那是静态数组的解法，一旦要动态改就必须换结构。"
         "常见错路：插入后重新 sort 再二分——每次 O(n log n)，q 次操作就是 O(qn log n)；或者用 vector 的 insert 硬撑，每次 O(n) 搬移。"),
    ],
))

# ==========================================================================
# 主题 2：手写整数二分与 mid 取整铁律
# ==========================================================================
SEC.append(INTRO(
    "手写整数二分：闭区间与半开区间两套标准模板",
    what=[P("面对“最后一个满足条件”“最小可行值”或 <code>long long</code> 答案域时，需手写二分。两套标准写法分别是<b>写法 A（闭区间 <code>[lo, hi]</code> + <code>ans</code>）</b>与<b>写法 B（半开区间 <code>[lo, hi)</code> + 哨兵）</b>。")],
    can=[L([
        "O(log(hi - lo)) 收敛到任意单调谓词的精确分界点；",
        "统一写法 A 左右都 ±1 绝不死循环；写法 B 省去 <code>ans</code> 变量但必须严格匹配取整方向。",
    ])],
    frame=[
        C(r'''// 写法 A（最稳）：闭区间 [l, r] + ans，左右都 ±1 不会死循环
int l = 1, r = n, ans = -1;
while (l <= r) {
    int mid = l + (r - l) / 2;
    if (a[mid] >= x) { ans = mid; r = mid - 1; }
    else               l = mid + 1;
}

// 写法 B：半开区间 [lo, hi)，n+1 作哨兵，hi = mid 必须配向下取整
int lo = 1, hi = n + 1;
while (lo < hi) {
    int mid = lo + (hi - lo) / 2;
    if (a[mid] >= x) hi = mid;
    else             lo = mid + 1;
}''', "手写二分两套标准模板"),
        T(["更新式", "mid 必须", "循环条件", "写错的症状"], [
            ["lo = mid + 1;  hi = mid;", "向下 (lo+hi)&gt;&gt;1", "lo &lt; hi", "向上取整时 hi = mid 不缩小 → 死循环 TLE"],
            ["lo = mid;  hi = mid - 1;", "向上 (lo+hi+1)&gt;&gt;1", "lo &lt; hi", "向下取整时 lo = mid 不缩小 → 死循环 TLE"],
            ["lo = mid + 1;  hi = mid - 1;", "两种都对", "lo &lt;= hi", "无（最稳的一套）"],
        ]),
        DIAG("compare", cap="mid 的取整方向与收缩式必须成套：hi = mid 配了上取整，区间长度就再也不缩小",
             left=("hi = mid 配 (lo+hi+1)>>1（错）", [
                 "lo = 1, hi = 2 时 mid = 2 == hi",
                 "若 a[2] >= x，执行 hi = mid = 2，区间 [1,2] 原地不动",
                 "循环条件 lo < hi 永远成立 → 死循环 TLE（不是 WA，样例也看不出来）"]),
             right=("hi = mid 配 (lo+hi)>>1（对）", [
                 "同样的 lo = 1, hi = 2 时 mid = 1 < hi",
                 "无论走哪一支，区间长度都严格变小，必然收敛到 lo == hi",
                 "收敛点就是第一个满足条件的下标；求最小时同理，用 r = mid 配下取整"])),
    ],
    cover="覆盖：闭区间 / 半开区间 / mid 取整成套表",
    think=[
        ("数组是“先严格递增、再严格递减”（单峰），还能二分吗？应该拿 a[mid] 和 a[mid+1] 比，还是和 x 比？"
         "如果是“先减后增”，要改哪一处？",
         "能二分，但比较的是 <code>a[mid]</code> 与 <code>a[mid+1]</code>，不是 a[mid] 与 x：a[mid] &lt; a[mid+1] 说明 mid 在上升段、峰在右边，"
         "<code>lo = mid + 1</code>；否则在下降段、峰在左边，<code>hi = mid</code>。"
         "这一步只负责找到峰 p，与目标值无关；找到 p 之后在 [1,p] 与 [p,n] 两个有序段上各做一次普通二分，总 O(log n)。"
         "“先减后增”（谷）只需把比较方向反过来：a[mid] &lt; a[mid+1] 时谷在左边，<code>hi = mid</code>。"
         "常见错路：直接拿 a[mid] 与 x 比——整体没有单调性，比较结果排除不了任何一半；另一种是只在一个有序段里找，漏掉另一半的解。"),
        ("如果答案不是整数，而是一个实数（比如“最大的平均收益”），二分要不要改？"
         "为什么通常固定循环 100 次而不是写 while (r − l &gt; 1e−8)？",
         "骨架不用改，只改三处：区间用 double（或 long double）、mid 用 <code>(l + r) / 2</code> 而不是右移一位、终止条件改成固定循环 100 次。"
         "为什么不用 <code>while (r - l &gt; eps)</code>：eps 取大了精度不够，取小了可能因浮点误差永不收敛"
         "（r 与 l 在相邻两个可表示的浮点数之间来回，差值永远大于 eps）；固定 100 次时区间长度缩到 (r−l)/2¹⁰⁰，早已超过任何意义下的精度，而且一定终止。"
         "实数二分的 check 通常仍是 O(n)，例如“平均收益 ≥ mid 是否可能”化成 max Σ(a_i − mid·b_i) ≥ 0 的贪心。"
         "常见错路：写 <code>while (r - l &gt; 1e-8)</code> 又配上不加 1 的 <code>l = mid</code>——浮点下 mid 可能等于 l，直接死循环。"),
    ],
))

SEC.append(DERIVE(
    "手写二分为什么常错成死循环？取整方向与防溢出怎么配？",
    [P("手写二分仅七八行，写错却常直接卡死 TLE 而不报 WA。区间长度为什么会停止缩小，又该如何彻底规避？")],
    [("死循环铁律：谁不 ±1，mid 就朝另一边取整",
      [P("二分终止的唯一条件是每轮区间长度严格变小。当 <code>lo = 1, hi = 2</code> 时：若收缩式含 <code>hi = mid</code> 却配上取整，<code>mid = 2 == hi</code>，命中分支后区间原地不动死循环；同理 <code>lo = mid</code> 若配下取整，<code>mid = 1 == lo</code> 同样死循环。")],
      [P("验证：<code>hi = mid</code> 配向下取整（<code>mid = 1 &lt; hi</code>），<code>lo = mid</code> 配向上取整（<code>mid = 2 &gt; lo</code>），无论走哪一支区间都严格缩小；写法 B 里 <code>mid</code> 永小于 <code>hi</code>，故不会越界读哨兵 <code>a[n+1]</code>。")]),
     ("防溢出写法：lo + (hi - lo) / 2",
      [P("当 <code>hi</code> 接近 2×10<sup>9</sup> 时，<code>(lo + hi) / 2</code> 的加法会先溢出 <code>int</code> 变成负数，导致 <code>a[mid]</code> 越界 RE。统一写作 <code>lo + (hi - lo) / 2</code>（上取整为 <code>lo + (hi - lo + 1) / 2</code>）。")],
      [P("验证：<code>lo = 1.5×10<sup>9</sup>, hi = 2×10<sup>9</sup></code> 时 <code>lo + hi = 3.5×10<sup>9</sup></code> 溢出 32 位 <code>int</code>，而 <code>hi - lo = 5×10<sup>8</sup></code> 绝不溢出。")])],
    [P("记住口诀：<b>谁不 ±1，mid 就朝另一边取整</b>（<code>hi = mid</code> 配下取整，<code>lo = mid</code> 配上取整），并用 <code>lo + (hi - lo) / 2</code> 防溢出；拿不准时一律用闭区间写法 A（左右均 ±1 + <code>ans</code>）。")],
    cover="覆盖：mid 取整铁律 / 防死循环 / 防加法溢出",
))

# ==========================================================================
# 主题 3：二分答案（最优化转判定）
# ==========================================================================
SEC.append(INTRO(
    "二分答案：把「求最值」翻译成「判断可行」",
    what=[P("二分查找在<b>数组</b>上二分，二分答案在<b>答案取值区间 <code>[lo, hi]</code></b>上二分：编写判定函数 <code>check(v)</code> 只回答“取 v 行不行”，当 <code>check</code> 沿大小方向单调（真真…真假假…假，或反过来）时，即可每次砍半定位最优边界。")],
    can=[L([
        "把 O(值域 × n) 的线性枚举压到 O(log(值域) × cost(check))；",
        "专治“最大可行值”“最小可行值”“最大化最小值”“最小化最大值”四类高频最优化题。",
    ])],
    frame=[
        T(["题目问法", "check(v) 为真的含义", "真的时候怎么走", "最后返回"], [
            ["最大可行值（砍树、木材加工）", "取 v 可行", "ans = mid; lo = mid + 1", "ans"],
            ["最小可行值（数列分段、跳石头）", "取 v 可行", "ans = mid; hi = mid - 1", "ans"],
            ["第一个 ≥ x 的位置", "a[mid] ≥ x", "ans = mid; hi = mid - 1", "ans"],
            ["最后一个 ≤ x 的位置", "a[mid] ≤ x", "ans = mid; lo = mid + 1", "ans"],
        ]),
        DIAG("steps", cap="二分答案的四步：写 check → 验证单调 → 圈定边界 → 选收缩方式，顺序不能换", items=[
            "第 1 步：把「求最值」翻译成一句判断，check(v) 只回答「取 v 行不行」，不许回答「v 是不是最优」",
            "第 2 步：验证单调，v 变大时 check 必须形如 真真…真假假…假（或反过来），来回跳就只能枚举",
            "第 3 步：圈定边界，lo 必须 ≤ 真答案、hi 必须 ≥ 真答案，宁可放宽一格也不能截断",
            "第 4 步：选收缩方式，求最小用 r = mid（下取整）、求最大用 l = mid（上取整），返回值跟着走",
        ]),
    ],
    cover="覆盖：二分答案四步法 / 四类问法收缩对照表",
    think=[
        ("求一个无序数组的第 k 小数，能不能二分答案？check(mid) 要做什么，复杂度是多少？"
         "它和 nth_element（第 9 节）比，谁更快？",
         "能：在值域 [min, max] 上二分 mid，<code>check(mid)</code> = “数组里 ≤ mid 的数有几个”（扫一遍 O(n)），"
         "答案是“第一个使 count ≥ k 的 mid”，总 O(n log C)，C 是值域（10⁹ 时约 30 轮，3×10⁷ 次比较）。"
         "nth_element（快速选择）期望 O(n)、最坏 O(n²)，实际比二分答案快一个 log，所以能用它就用它；"
         "二分答案的优势是“只依赖计数”，可以对付流式数据、或者无法随机访问的输入。"
         "常见错路：在 check 里对每个 mid 重新 sort 一遍（退化成 O(n log n log C)）；以及以为二分答案还能顺带得到第 k 小的位置——它只能定位数值。"),
        ("二分答案的 check 如果是 O(n log n)，总复杂度变成多少？能不能先把数据排序一次，让 check 降到 O(n)？",
         "总复杂度 O(log(值域) × n log n)：值域 10⁹ 时约 30 轮，n = 10⁵ 时是 30 × 1.7×10⁶ ≈ 5×10⁷，勉强能过但不稳。"
         "能优化的前提是“check 里那次排序与 mid 无关”：先花一次 O(n log n) 排好序、做好前缀和，让每次 check 降到 O(n) 或 O(log n)，"
         "总代价变成 O(n log n + log C × n)。"
         "正文数学补给最后一句就是这个提醒：check 里再套一层 sort 或二分，复杂度会乘上 log。"
         "常见错路：把排序写在 check 内部——那才是真正的 O(n log n log C)；以及以为“排序不影响答案”就随便放，忽略它是每轮都要付的代价。"),
    ],
))

SEC.append(WALK(
    "EKO / 砍树：把“求最大”变成“判断可行”",
    [P('例题 · EKO / 砍树 · <a href="https://www.luogu.com.cn/problem/P1873" target="_blank" rel="noopener">洛谷 P1873</a> <span class="badge diff">普及/提高-</span> —— 给 N（≤ 10<sup>6</sup>）棵树高 h<sub>i</sub>（≤ 4×10<sup>5</sup>），锯片升到 H 可得 Σ max(0, h<sub>i</sub> − H) 木材，求使木材至少 M（≤ 2×10<sup>9</sup>）的最大整数 H。'),
     C("输入：\n4 20\n20 15 10 17\n输出：\n10\n（H=10 得 22 ≥ 20；H=11 得 19）", "样例")],
    [("① 编写 O(n) 判定函数 ok(H) 并验证单调",
      [P("只回答“锯片设到 H 时木头够不够 M”。H 越大木材越少，故 <code>ok(H)</code> 呈「前真后假」单调。"),
       C(r'''bool ok(int H) {
    long long sum = 0;
    for (int i = 1; i <= n; ++i) {
        if (a[i] > H) sum += a[i] - H;   // 只有高过锯片的部分被锯下
        if (sum >= M) return true;
    }
    return sum >= M;
}''', "判定函数 ok(H)")],
      [P("必须加 <code>if (a[i] &gt; H)</code> 避开负贡献，且 <code>sum</code> 峰值 4×10<sup>11</sup> 必开 <code>long long</code>（开 <code>int</code> 溢出后答案恒 0）。")]),
     ("② 圈定边界 [0, mx] 与闭区间求最大可行值",
      [P("读入顺手记录最高树 <code>mx</code>；可行时记下 <code>ans = mid</code> 并往右试更高（<code>lo = mid + 1</code>），不可行则降（<code>hi = mid - 1</code>）。"),
       C(r'''int lo = 0, hi = mx, ans = 0;
while (lo <= hi) {
    int mid = lo + (hi - lo) / 2;
    if (ok(mid)) { ans = mid; lo = mid + 1; }
    else         { hi = mid - 1; }
}''', "求最大可行值的二分循环"),
       DIAG("flow", cap="P1873 的二分手写骨架：ok(mid) 只有两种结果，ans 只在「真」那一支被改写", items=[
           "先把题目翻译成 check：ok(H) = Σ max(0, a[i] − H) ≥ M，扫一遍 O(n)，与最优值无关",
           "lo = 0, hi = mx = 20, ans = 0（4 棵树 20 15 10 17、M = 20，真答案 10 就在这段区间里）",
           {"q": "lo <= hi ？", "yes": "mid = lo + (hi − lo) / 2，等价于 (lo+hi)/2 但不会溢出",
            "no": "跳出循环，输出 ans"},
           {"q": "ok(mid) 为真？", "yes": "ans = mid; lo = mid + 1 —— 先记下来，再试着锯得更高",
            "no": "hi = mid − 1 —— mid 和它右边全部作废"},
           {"c": "if (a[i] > H) sum += a[i] - H;",
            "t": "check 内部唯一的一句累加：只有高过锯片的树贡献木材；sum 必须是 long long（4×10¹¹ 会爆 int）"},
           "回到 while 条件：4 轮之后 lo = 11 > hi = 10，ans = 10 就是最大的可行高度",
       ]),
       DIAG("matrix", cap="P1873 二分的四次收缩（样例 a = 20 15 10 17，M = 20）：ans 只在 ok 为真时被改写",
            head_row=["轮次", "lo", "hi", "mid", "ok(mid)", "木材", "这一轮的改写"],
            rows=[["1", "0", "20", "10", "真", "22", "ans = 10，lo = 11"],
                  ["2", "11", "20", "15", "假", "7", "hi = 14"],
                  ["3", "11", "14", "12", "假", "16", "hi = 11"],
                  ["4", "11", "11", "11", "假", "19", "hi = 10"],
                  ["收尾", "11", "10", "—", "lo > hi", "—", "输出 ans = 10"]],
            note="第 4 轮 mid = 11 不可行，hi 退到 10 后 lo > hi 结束，ans 停在最大可行高度 10。")],
      [P("手算核对两端：<code>ok(0)</code> 为真、<code>ok(mx)</code> 为假，一真一假确认区间与方向无误。")]),
     ("③ 完整程序（P1873）",
      [P("完整可编译提交，10<sup>6</sup> 读入务必关闭 <code>cin</code> 同步。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int a[MAXN];
int n;
long long M;

// check(H)：锯片升到 H 米，能不能拿到至少 M 米木材
bool ok(int H) {
    long long sum = 0;
    for (int i = 1; i <= n; ++i) {
        if (a[i] > H) sum += a[i] - H;   // 高过锯片的部分才被锯下
        if (sum >= M) return true;       // 已经够了，后面不用看
    }
    return sum >= M;
}

int main() {
    ios::sync_with_stdio(false);   // 10⁶ 个读入，而且要被扫 19 遍
    cin.tie(nullptr);

    cin >> n >> M;
    int mx = 0;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        if (a[i] > mx) mx = a[i];
    }

    int lo = 0, hi = mx, ans = 0;      // 答案一定在 [0, mx] 内
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;  // 与 (lo+hi)/2 等价，但不会溢出
        if (ok(mid)) { ans = mid; lo = mid + 1; }   // 可行：记下来，再试着升高
        else         { hi = mid - 1; }              // 不可行：只能降
    }
    cout << ans << "\n";
    return 0;
}''', "完整代码（P1873）")],
      [P("总复杂度 O(n log maxH) ≈ 19 × 10<sup>6</sup> ≈ 1.9×10<sup>7</sup> 次加法，相比朴素枚举 4×10<sup>11</sup> 快四个数量级。")])],
    [P("题型特征：问“最大/最小可行值”“最大化最小值”，且可行性单调。复杂度 O(log(值域) × cost(check))。坑点：<code>check</code> 方向写反、<code>sum</code> 开 <code>int</code> 溢出、边界未覆盖真答案、<code>(lo+hi)/2</code> 溢出。")],
    cover="覆盖：洛谷 P1873 / 二分答案 + check 单调性",
    tags=["模型：二分答案求最大可行", "O(n log 值域)", "坑：sum 要 long long", "坑：ans 只在可行时更新"],
))

# ==========================================================================
# 收尾：易错 / 复现 / 数学 / 自测 / 挑战
# ==========================================================================
SEC.append(WARN("二分查找的 6 种典型错法（含症状）", [
    "<b>WA：偶尔少算一个</b>。—— 区间右端写成 <code>a + n</code>，漏掉 a[n]。做“找第一个 ≥ x”时"
    "有时看不出问题（后面还有 <code>a[p] == q</code> 兜着），一改成计数 <code>up - lo</code> 就立刻错。"
    "凡是 n 个元素都要写 <code>a + n + 1</code>。",
    "<b>RE：随机崩或答案乱</b>。—— 直接解引用返回值。所有元素都 &lt; x 时它等于尾后指针，"
    "读它就是越过数组末尾。先判 <code>p &lt;= n</code>。",
    "<b>WA：输出一个位置，正确答案是 −1</b>。—— 只判了 <code>p &lt;= n</code>，没判 <code>a[p] == q</code>。"
    "数组里有比 q 大的数时就会漏判。",
    "<b>TLE：程序不结束</b>。—— 手写二分混用了 <code>lo = mid</code> 和 <code>hi = mid - 1</code>，"
    "或者 <code>hi = mid</code> 配了向上取整。区间长度不再缩小，循环永远跑。",
    "<b>WA：结果毫无规律</b>。—— 忘了数组必须有序。二分在无序数组上不报错，只是每次都往错的方向排除。",
    "<b>TLE</b>。—— n = 10⁶、m = 10⁵ 却没写 <code>ios::sync_with_stdio(false)</code>。",
]))

SEC.append(WARN("二分答案的 5 种典型错法（含症状）", [
    "<b>WA：答案永远是 0 或上界</b>。—— check 的方向写反了。验证方法：手算 check(lo) 与 check(hi)，"
    "确认一个真一个假；如果两个同真假，说明区间或方向错了。",
    "<b>WA：答案恒为 0，且怎么改区间都没用</b>。—— check 里用 int 累加，"
    "4×10¹¹ 溢出成负数，于是永远“不够”。这一类 bug 只在最大数据上出现，小样例全过。",
    "<b>WA：总是差 1</b>。—— 返回 lo / hi / ans 选错，或 ans 忘了在可行分支里更新。"
    "自查：把区间缩到长度 1，手推一遍 mid、赋值、返回，看是否正好落在答案上。",
    "<b>TLE：卡死不结束</b>。—— <code>while (lo &lt; hi)</code> 里写了 <code>lo = mid</code> 却没配上取整。",
    "<b>RE：数组越界</b>。—— mid 用 <code>(lo + hi) / 2</code> 且 hi 接近 2×10⁹，溢出成负数后拿去当下标。",
]))

SEC.append(REPRO("关掉页面，从空文件把 P1918 敲一遍并提交。",
                 "改一改 ①：把程序改成输出“q 在序列里出现了几次”——<code>up - lo</code>，其中 up 用 upper_bound。"
                 "题目立刻变成一道统计题。",
                 "改一改 ②：在 ① 的基础上把两处 <code>a + n + 1</code> 都改成 <code>a + n</code>，"
                 "输入 <code>3 1 / 1 2 2 / 2</code>：正确答案是 2，改完输出 1——最后一个元素根本没进搜索区间。",
                 "改一改 ③：把 lower_bound 换成手写的半开二分（写法 B），答案必须完全一致。",
                 "改一改 ④：P1873 里把 <code>lo + (hi - lo) / 2</code> 改成 <code>(lo + hi) / 2</code>，"
                 "再把 hi 的上界改成 2×10⁹ 跑一次，观察是否进入死循环或数组越界。"))

M = MATH("二分为什么只要 log：判定树与不变式", [
    P("n 个有序元素，每次比较把候选砍成一半：n → n/2 → n/4 → … → 1。"
      "需要 k 次使 n/2ᵏ ≤ 1，即 k ≥ log₂n。最坏比较次数精确地是 ⌈log₂(n+1)⌉。"),
    T(["n", "10", "10³", "10⁶", "10⁹"], [
        ["二分比较次数", "4", "10", "20", "30"],
        ["线性扫描次数", "10", "1000", "10⁶", "10⁹"],
    ]),
    P("这就解释了为什么 n = 10⁶、m = 10⁵ 的查找题必须用二分：10⁵ × 20 = 2×10⁶ 次比较，"
      "而线性做法是 10¹¹ 次。"),
    P("<b>不变式（半开写法的正确性）</b>：循环开始时，真答案一定落在 [lo, hi] 这一段里"
      "（把 n+1 当作“不存在”的合法答案）。"),
    L(["若 <code>a[mid] &gt;= x</code>：mid 满足条件，答案 ≤ mid，所以 <code>hi = mid</code>，答案仍在 [lo, mid] 内。",
       "否则 mid 一定不是答案，答案 &gt; mid，所以 <code>lo = mid + 1</code>，答案仍在 [mid+1, hi] 内。",
       "又因为 mid = ⌊(lo+hi)/2⌋ &lt; hi（只要 lo &lt; hi），每次迭代区间长度都严格减小。"
       "长度有限且严格递减 ⇒ 必然终止；终止时 lo == hi，而答案还在这个只含一个元素的区间里 ⇒ lo 就是答案。∎"]),
    P("这段证明顺便解释了铁律：如果把 mid 改成上取整，<code>hi = mid</code> 在 hi = lo + 1 时会令 mid = hi，"
      "区间长度不减，证明的第三步就失效了——程序表现为死循环。"),
    P("<b>二分答案的总代价</b> = O(log(hi − lo) × cost(check))。P1873 是 19 × 10⁶ ≈ 2×10⁷，"
      "P1182 是 44 × 10⁵ ≈ 4×10⁶，都在 1 秒的余量内。这也提醒你：check 必须是 O(n) 级别的，"
      "如果 check 里再套一层 sort 或二分，复杂度会乘上 log，很可能就过不去了。"),
    P("<b>单调性是硬前提</b>。形如“真真…真假假…假”的判定才可二分。"
      "如果判据是“总和恰好等于 M”，可行集合是散点，二分直接失效，只能枚举或换思路。"
      "拿到题先问自己：答案变大时，可行性是<b>一直真然后一直假</b>，还是会来回跳？"),
    P("<b>实数域</b>：二分实数时不写 <code>while (r - l &gt; eps)</code>，因为浮点误差可能让它永远不结束；"
      "固定循环 100 次，区间长度缩到 2⁻¹⁰⁰，精度早就够了。"),
])


CHECK = [
    "能不看资料写出 lower_bound / upper_bound 调用的四个参数，并说清右端为什么是 n+1。",
    "能说清 lower_bound 与 upper_bound 的语义差别，并用它们算出“x 出现的次数”。",
    "能默写两种手写二分，并说出各自的 mid 取整方向；能解释写错为什么是死循环而不是 WA。",
    "能把一道“求最大/最小值”的题翻译成 check(v) + 单调性两句话，并写对 lo、hi 的初值。",
    "知道二分答案什么时候会失效（check 不单调），能举一个反例。",
    "能在 10 秒内判断一道题该用二分查找还是二分答案。",
]

CH2 = CH(
    "聪明的质监员", "P1314", "提高+", "https://www.luogu.com.cn/problem/P1314",
    [P("有 n 个矿石，第 i 个的重量是 wᵢ、价值是 vᵢ。另有 m 个区间 [lᵢ, rᵢ] 和一个参数 W。"),
     P("对第 i 个区间，挑出区间内所有重量 ≥ W 的矿石，记个数为 cntᵢ、价值和为 sumᵢ，"
       "该区间的检验值 <code>yᵢ = cntᵢ × sumᵢ</code>；总检验值 <code>y = y₁ + y₂ + … + y_m</code>。"),
     P("再给定一个标准值 s。请你选一个整数 W，使 <code>|y − s|</code> 最小，输出这个最小值。"),
     P("输入格式：第一行三个整数 n、m、s（1 ≤ n, m ≤ 2×10⁵，0 ≤ s ≤ 10¹²）；"
       "接下来 n 行，每行两个整数 wᵢ、vᵢ（0 ≤ wᵢ, vᵢ ≤ 10⁶）；"
       "接下来 m 行，每行两个整数 lᵢ、rᵢ（1 ≤ lᵢ ≤ rᵢ ≤ n）。"),
     P("输出格式：一行一个整数，表示 |y − s| 的最小值。"),
     P("样例：取 W = 4 时三个区间的检验值分别是 20、5、0，总检验值 25，|25 − 15| = 10；"
       "取 W = 5 时总检验值是 5，|5 − 15| = 10；再大或再小都更差，所以答案是 10。")],
    hint=["W 越大，被选中的矿石越少，y 就越小——这个单调性说明可以二分 W。",
          "但每次“给定 W 求 y”如果对每个区间都扫一遍，是 O(nm)。想想第 13 节的前缀和："
          "能不能 O(n) 预处理、O(1) 取一个区间？",
          "注意有两个量要同时求和：个数 cnt 与价值和 sum。开两个前缀和数组分别维护。"],
    idea=["<b>第一步：单调性。</b>固定 W，条件“wᵢ ≥ W”随 W 增大越来越难满足，所以 cntᵢ、sumᵢ 都不增，"
          "从而 y(W) 单调不增。于是 y 与 s 的大小关系只有一个分界点，可以二分。",
          "<b>第二步：O(n + m) 求 y(W)。</b>对给定的 W 扫一遍矿石，把“满足 wᵢ ≥ W”的位置记 1：",
          L(["<code>cnt[i] = cnt[i−1] + (w[i] ≥ W)</code> —— 前缀个数；",
             "<code>sum[i] = sum[i−1] + (w[i] ≥ W ? v[i] : 0)</code> —— 前缀价值和。"]),
          "然后每个区间 O(1) 取值：<code>c = cnt[r] − cnt[l−1]</code>、"
          "<code>t = sum[r] − sum[l−1]</code>，累加 <code>c × t</code> 就是 y(W)。",
          "<b>第三步：二分找分界点。</b>找<b>最小的</b>满足 <code>y(W) ≤ s</code> 的 W（记作 W*）。"
          "因为 y 单调不增，最接近 s 的答案只可能出现在 W* 与 W*−1 这两处，各算一次取较小的 |y − s|。",
          "<b>为什么只看这两个 W。</b>W &lt; W* 时 y > s 且随 W 增大而减小，所以 W*−1 是“y 仍大于 s”的那一侧里最接近的；"
          "W ≥ W* 时 y ≤ s 且随 W 增大而减小，所以 W* 是这一侧里最接近的。两侧各取端点即可。",
          "<b>量级与类型。</b>cnt ≤ 2×10⁵，sum ≤ 2×10⁵ × 10⁶ = 2×10¹¹，"
          "相乘到 4×10¹⁶，再乘 m 会更大——必须全程 long long。s ≤ 10¹²，所以差值也可能很大。",
          "<b>复杂度。</b>每次判定 O(n + m) = 4×10⁵，二分约 log₂(10⁶) ≈ 20 次，总计 8×10⁶，"
          "1 秒内完成。若每次判定都三分量暴力，是 O(nm) = 4×10¹⁰，必超时。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int n, m;
long long s;
long long w[200005], v[200005];
int L[200005], R[200005];
long long cnt[200005], sumv[200005];   // 两个前缀和：个数、价值和

long long calc(int W) {                // 给定 W，求总检验值 y
    for (int i = 1; i <= n; ++i) {
        bool take = (w[i] >= W);
        cnt[i]  = cnt[i - 1]  + (take ? 1 : 0);
        sumv[i] = sumv[i - 1] + (take ? v[i] : 0);
    }
    long long y = 0;
    for (int i = 1; i <= m; ++i) {
        long long c = cnt[R[i]] - cnt[L[i] - 1];
        long long t = sumv[R[i]] - sumv[L[i] - 1];
        y += c * t;                     // 每个区间的检验值
    }
    return y;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m >> s;
    long long maxw = 0;
    for (int i = 1; i <= n; ++i) { cin >> w[i] >> v[i]; maxw = max(maxw, w[i]); }
    for (int i = 1; i <= m; ++i) cin >> L[i] >> R[i];

    // 找最小的 W 使 y(W) <= s
    int lo = 0, hi = (int)maxw + 1;
    while (lo < hi) {
        int mid = (lo + hi) / 2;
        if (calc(mid) <= s) hi = mid;
        else                lo = mid + 1;
    }

    long long ans = llabs(calc(lo) - s);                 // 分界点这一侧
    if (lo > 0) ans = min(ans, llabs(calc(lo - 1) - s)); // 另一侧
    cout << ans << "\n";
    return 0;
}''',
    explain=[
        ("long long cnt[], sumv[];", "两个前缀和数组。cnt 最大 2×10⁵，sumv 最大 2×10¹¹，所以 sumv 必须是 long long。"),
        ("for (int i = 1; i &lt;= n; ++i) { cnt[i] = cnt[i-1] + (take ? 1 : 0); ... }",
         "一次扫描同时算两个前缀和。判定条件 <code>w[i] &gt;= W</code> 只算一次，避免重复比较。"),
        ("long long c = cnt[R[i]] - cnt[L[i] - 1];",
         "区间和公式：前缀 [1, R] 减去前缀 [1, L−1]。注意是 L−1，写成 L 会多算一个元素。"),
        ("y += c * t;", "每个区间的检验值 = 个数 × 价值和。两个数都是 long long，乘积不会溢出。"),
        ("int lo = 0, hi = maxw + 1;", "W 的取值区间。hi 取 maxw+1 覆盖“一个矿石都不选”的情况（此时 y = 0）。"),
        ("if (calc(mid) &lt;= s) hi = mid; else lo = mid + 1;",
         "找“最小的满足 y ≤ s 的 W”。因为 y 单调不增，这个判定天然二分。"),
        ("long long ans = llabs(calc(lo) - s);",
         "分界点本身。用 llabs 而不是 abs：参数是 long long，abs 可能只处理 int。"),
        ("if (lo &gt; 0) ans = min(ans, llabs(calc(lo - 1) - s));",
         "另一侧的端点。最接近 s 的答案一定在这两点之中，不必再枚举其他 W。"),
    ],
    pitfalls=["前缀和用 int：sumv 到 2×10¹¹，直接溢出成负数，答案随机。",
              "区间取值写成 <code>cnt[R] - cnt[L]</code>：把 l 这个元素漏掉了，区间整体右移一格。",
              "只算分界点 W* 一侧：最接近 s 的可能在另一侧，答案偏大。",
              "把二分写成“找最大的 W 使 y ≥ s”：方向反了，边界处理容易错一个；写完之后一定要手算小数据验证。"],
    sample="输入：\n5 3 15\n1 5\n2 5\n3 5\n4 5\n5 5\n1 5\n2 4\n3 3\n输出：\n10",
)

CH = CH(
    "数列分段 Section II", "P1182", "普及/提高-", "https://www.luogu.com.cn/problem/P1182",
    [P("给出一个长度为 N 的正整数数列 A₁…A<sub>N</sub>，要把它分成 M 段（M ≤ N），每段必须连续。"
       "设每段内数字之和为 S<sub>i</sub>，求 max(S<sub>i</sub>) 的<b>最小值</b>。"),
     P("输入：第一行两个正整数 N、M；第二行 N 个空格隔开的非负整数 A<sub>i</sub>"
       "（1 ≤ N ≤ 10⁵，M ≤ N，A<sub>i</sub> &lt; 10⁸，答案不超过 10⁹）。"),
     P("输出：一行一个正整数，即每段和最大值的最小值。")],
    hint=["题目问的是“最大值最小”，这是二分答案最典型的信号。先把“求最小”换成判断："
          "给定一个上限 v，能不能分成<b>不超过 M 段</b>，使每段和都不超过 v？",
          "判定一个 v 是否可行，从左往右贪心即可：能塞进当前段就塞，塞不下就另起一段。"
          "这样得到的段数是所有分法里最少的。",
          "v 的取值下界不能随便设：某个 A<sub>i</sub> 单独一段都超过 v 时，无论怎么分都不行，所以下界至少是 max(A<sub>i</sub>)。"],
    idea=["二分答案 x = “每段和的上限”。问题变成：最小的可行 x 是多少。",
          "check(x)：从左往右扫，cur 记当前段的和。若 cur + A<sub>i</sub> ≤ x 就并进去；否则开新段（cnt++，cur = A<sub>i</sub>）。"
          "最后 cnt ≤ M 就可行。",
          "为什么贪心是最优的：任何合法分法的第一段右端点都不会超过贪心的第一段右端点（贪心尽量往右塞），"
          "归纳下去，贪心的段数 ≤ 任何分法的段数。所以“贪心段数 ≤ M”与“存在一种分法不超过 M 段”等价——"
          "这就是第 17 节的交换论证。",
          "单调性：x 越大越容易分，check 形如“假假…假真真…真”。要求<b>最小的</b>可行值，"
          "所以真的时候 hi = mid（保留 mid），假的时候 lo = mid + 1。",
          "下界 lo = max(Aᵢ)（否则单个元素都装不下），上界 hi = ΣAᵢ（全部塞进一段，一定可行）。"
          "答案是 lo 收敛到的位置，O(N log Σ) ≈ 10⁵ × 44 ≈ 4.4×10⁶。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int n, m;
long long a[MAXN];

// check(limit)：每段和都不超过 limit 时，最少要分成几段？不超过 m 段就可行
bool ok(long long limit) {
    int cnt = 1;              // 至少一段
    long long cur = 0;        // 当前这一段已经装了多少
    for (int i = 1; i <= n; ++i) {
        if (cur + a[i] <= limit) {
            cur += a[i];      // 塞得下就塞：段数越少越容易满足 "<= m"
        } else {
            ++cnt;            // 塞不下，a[i] 自己开一段
            cur = a[i];       // 注意不是 0，a[i] 已经在这一段里了
            if (cnt > m) return false;   // 段数只会增不会减，提前剪枝
        }
    }
    return cnt <= m;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    long long lo = 0, hi = 0;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        hi += a[i];              // 上界：全部放进一段，一定可行
        lo = max(lo, a[i]);      // 下界：至少要装得下最大的那个数
    }

    while (lo < hi) {            // 半开写法：答案域 [lo, hi]
        long long mid = lo + (hi - lo) / 2;
        if (ok(mid)) hi = mid;        // 可行：mid 可能就是答案，保留
        else         lo = mid + 1;    // 不可行：mid 及更小全部排除
    }
    cout << lo << "\n";          // 循环结束时 lo == hi == 最小的可行上限
    return 0;
}''',
    explain=[
        ("int cnt = 1; long long cur = 0;", "段数从 1 开始：n ≥ 1 时至少有一段。cur 是当前段已装的和。"),
        ("if (cur + a[i] <= limit) cur += a[i];", "能塞就塞。这一步的贪心性质是后面所有论证的基础。"),
        ("else { ++cnt; cur = a[i]; }", "塞不下才开新段，并把 a[i] 放进新段（重置成 a[i]，不是 0）。"),
        ("if (cnt > m) return false;", "段数只增不减，一旦超过 m 立刻返回，省掉后半段扫描。"),
        ("lo = max(lo, a[i]);", "下界的正确来源。设成 0 或 1 不会错但会多跑几轮；设成平均值会漏解。"),
        ("while (lo < hi) ... hi = mid;", "半开写法。mid 保留在区间里，所以 mid 必须向下取整，否则 lo+1 == hi 时死循环。"),
        ("long long mid / a[] / cur", "mid 最大到 ΣAᵢ ≈ 10¹³，cur 也可能很大，一律 long long。"),
        ("cout << lo;", "第一个可行的上限就是答案；此时 lo == hi，返回谁都可以。"),
    ],
    pitfalls=["cnt 初值写成 0：最后比真实段数少 1，check 变宽松，答案偏小（有时差 1，有时差很多）。",
              "开新段时 cur 重置成 0：漏掉 a[i]，check 认为可行，答案偏小。",
              "段内累加用 int：limit 可以到 ΣAᵢ ≈ 10¹³，cur 溢出成负数，check 结果全乱。",
              "下界设得比真答案大（例如写成 ΣAᵢ/M 的向上取整）：二分只在 [lo, hi] 里找，"
              "真答案根本不在区间内，输出必然偏大、甚至是个不可行的值。",
              "把 <code>hi = mid</code> 写成 <code>hi = mid - 1</code> 又保留半开区间：漏掉答案，输出比真值小 1。"],
    sample="输入：\n5 3\n4 2 4 5 1\n输出：\n6",
)

LESSONS = [LESSON(
    15, "二分查找与二分答案",
    "把“找”变成“排除”：数组有序时用 lower_bound / upper_bound 一次砍掉一半，"
    "答案的可行性单调时把最优化问题转成判定问题再二分。核心是三件事——语义、mid 取整、check 与区间。",
    70, ["二分", "单调性", "check 函数"], "普及/提高-",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》二分一章：整数二分的两种写法与二分答案",
          "《算法竞赛黄金法则》关于“把最优化转成判定”的技巧条目",
          "洛谷 P1918、P1873、P1182、P1083 题解区的高赞推导"],
)]
