# -*- coding: utf-8 -*-
"""第 16 节 · 三分法与单峰函数极值"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("二分查找与二分答案要求函数具有<b>单调性</b>；但竞赛中大量最优化目标函数先增后减（<b>单峰函数</b>，求极大值）或先减后增（<b>单谷函数 / 凸函数</b>，求极小值）。"
             "本节按两条主线展开：先用<b>实数三分</b>攻克多项式极值与几何最值，再用<b>整数三分</b>解决离散凸函数防死循环问题。"))
SEC.append(Q("二分靠一个中点裁掉一半区间，依赖函数单调；三分靠两个分点裁掉三分之一区间，依赖函数单峰（或凹凸性）。"))

# ================================================================ 主题一：实数三分法
SEC.append(INTRO(
    "三分法与单峰 / 凸函数：双分点收缩求极值",
    what=[
        P("在区间 <code>[l, r]</code> 上先增后减的函数称为<b>单峰函数</b>（存在唯一极大值），先减后增的称为<b>单谷函数</b>（存在唯一极小值）。"
          "<b>三分法</b>每轮在区间内取两个三等分点 <code>m1 &lt; m2</code>，仅靠一次函数值比较 <code>f(m1)</code> 与 <code>f(m2)</code>，就能安全裁掉至少 1/3 的区间。"),
    ],
    can=[
        L([
            "实数域 O(log<sub>3/2</sub>(L / ε)) 锁定极值点，固定迭代 100 轮即可打满 <code>double</code> 的 10<sup>-15</sup> 级精度；",
            "只需会计算黑盒函数值 <code>f(x)</code>，无需解析求导，天然支持分段函数、多凸函数取 max 及「三分套三分」；",
            "适用边界必须先核对——<b>非最值区域绝不能出现水平平台</b>：",
        ]),
        T(["函数性质", "是否存在非最值水平平台", "能否安全三分"], [
            ["严格单峰 / 严格单谷", "不存在", "可以安全三分"],
            ["凸函数 / 凹函数（允许极值处平顶）", "仅可能在全局最值处平顶", "可以安全三分（不会丢光所有最值点）"],
            ["含非最值平台或双峰函数", "存在非最值平台或多峰", "绝对不能直接三分，会 WA"],
        ]),
    ],
    frame=[
        C(r'''// 实数三分最小框架（求极大值：丢较小的一侧；求极小值：把 < 改为判断后丢较大侧）
for (int it = 0; it < 100; ++it) {
    double m1 = l + (r - l) / 3.0;
    double m2 = r - (r - l) / 3.0;
    if (f(m1) < f(m2)) l = m1;   // 求极小值则改为 r = m2
    else r = m2;                 // 求极小值则改为 l = m1
}
double x_opt = (l + r) / 2.0;''', "实数三分标准骨架"),
        DIAG("array", cap="单峰函数 f(x) = -(x - 4)^2 + 16 在区间 [0, 6] 上的一次三分收缩",
             cells=["x=0, f=0", "x=2, f=12", "x=4, f=16", "x=6, f=12"],
             idx=False, hl=[1, 2],
             marks={0: "l = 0", 1: "m1 = 2", 2: "m2 = 4", 3: "r = 6"},
             note="比较 f(m1)=12 < f(m2)=16：极大值点绝不可能落在 m1 左侧 [0, 2]，直接令 l = m1 = 2，区间长度缩小为原来的 2/3。"),
    ],
    cover="覆盖：单峰/凸函数定义、适用边界与实数三分框架",
    think=[
        ("如果一个单峰函数在左侧上升途中有一段平的（例如 x ∈ [1, 3] 时 f(x) = 5，而峰顶在 x = 8 处 f(8) = 10），为什么三分法会错？",
         "结论：一旦 m1、m2 同时落入 [1, 3]，三分法无法判断峰顶在左还是在右，若按 f(m1) <= f(m2) 错选了 r = m2，就会把 x = 8 永久裁掉导致 WA。理由：反证法依赖「峰顶一侧严格单调」；非最值平台打破了严格单调性，使得 f(m1) == f(m2) 不再能推出峰顶在 [m1, m2] 之间。常见错路：只画了大致先增后减的草图，没有检查是否存在常数段。"),
    ],
))

SEC.append(DERIVE(
    "为什么必须取 2 个分点？裁边反证与凸函数平台定理",
    [P("假设 f(x) 在 [l, r] 上先增后减，峰顶在未知位置 x<sup>*</sup>。只算一个中点 f(mid) 无法判断 mid 处于上坡还是下坡；取两个点 m<sub>1</sub> &lt; m<sub>2</sub> 凭什么保证一定能安全裁掉一侧？")],
    [
        ("双分点反证：求极大必丢小侧，求极小必丢大侧",
         [P("任取 l &lt; m<sub>1</sub> &lt; m<sub>2</sub> &lt; r，以求<b>极大值</b>为例比较 f(m<sub>1</sub>) 与 f(m<sub>2</sub>)："),
          L([
              "<b>若 f(m<sub>1</sub>) &lt; f(m<sub>2</sub>)：</b>反证——若峰顶 x<sup>*</sup> ∈ [l, m<sub>1</sub>]，则峰顶右侧严格递减必有 f(m<sub>1</sub>) &gt; f(m<sub>2</sub>)，矛盾！故 x<sup>*</sup> ∈ [m<sub>1</sub>, r]，安全令 <code>l = m1</code>。",
              "<b>若 f(m<sub>1</sub>) &gt; f(m<sub>2</sub>)：</b>同理，峰顶不可能在 [m<sub>2</sub>, r]，安全令 <code>r = m2</code>。",
              "<b>若 f(m<sub>1</sub>) == f(m<sub>2</sub>)：</b>在严格单峰下峰顶必夹在 [m<sub>1</sub>, m<sub>2</sub>] 之间，令 <code>l = m1</code> 或 <code>r = m2</code> 均安全。",
          ])],
         [P("求<b>极小值（单谷）</b>时符号完全相反：若 <code>f(m1) &lt; f(m2)</code> 令 <code>r = m2</code>，否则令 <code>l = m1</code>。记忆口诀：<b>求极大丢较小的一侧，求极小丢较大的一侧</b>。")]),
        ("凸函数平台定理与 100 轮收敛保证",
         [P("每轮区间宽乘以 2/3，经过 k = 100 轮后 (2/3)<sup>100</sup> ≈ 2.46 × 10<sup>-18</sup>，即使初始跨度达 10<sup>12</sup> 也足以触及 <code>double</code> 精度上限。"),
          P("若 f(x) 为下凸函数且 f(m<sub>1</sub>) = f(m<sub>2</sub>)，对任意 x &lt; m<sub>1</sub> 若 f(x) &lt; f(m<sub>1</sub>)，由凸性 m<sub>1</sub> 在 (x, f(x)) 与 (m<sub>2</sub>, f(m<sub>2</sub>)) 连线下方，必有 f(m<sub>1</sub>) &lt; f(m<sub>2</sub>)，矛盾！")],
         [P("这证明凸函数的水平平台只可能出现在全局最值处，裁掉一侧后仍保留最值点，因此凸/凹函数可放心三分。")]),
    ],
    [P("确认目标函数为严格单峰或凸/凹函数后，按「求大丢小侧、求小丢大侧」每轮缩至 2/3；实数三分固定迭代 100 次，彻底杜绝精度耗尽死循环。")],
    cover="覆盖：三分裁边反证 / 凸函数平台定理 / 收敛速度",
    think=[
        ("实数三分为什么通常推荐写 for (int it = 0; it < 100; ++it) 而不是 while (r - l > 1e-12)？",
         "结论：固定次数迭代彻底杜绝浮点精度耗尽导致的死循环（TLE）。理由：IEEE-754 double 只有 53 位尾数（约 15~17 位有效数字）；当坐标量级在 10^6 以上时，相邻两个可表示浮点数的间距已接近 1e-10，此时 r - l 永远不可能小于 1e-12，while 循环将无限执行。常见错路：把 eps 设成 1e-15 配 while，结果在小样例过、大坐标数据上直接 TLE。"),
    ],
))

SEC.append(WALK(
    "实数三分模板：多项式单峰函数求极大值点",
    [P('例题 · 【模板】三分 · <a href="https://www.luogu.com.cn/problem/P3382" target="_blank" rel="noopener">洛谷 P3382</a> <span class="badge diff">普及/提高-</span> —— '
       '给出 N（6 ≤ N ≤ 13）次多项式系数与区间 [l, r]，保证区间内存在唯一极大值点 x<sup>*</sup>，求 x<sup>*</sup>（误差 ≤ 10<sup>-5</sup>）。'),
     C("输入：\n3 -0.9981 0.5\n1 -3 -3 1\n输出：\n-0.41421", "样例")],
    [
        ("① 秦九韶算法（Horner 法则）O(N) 稳定求值",
         [C(r'''double eval(const vector<double>& a, double x) {
    double res = 0.0;
    for (double c : a) res = res * x + c;
    return res;
}''', "秦九韶求值")],
         [P("把多项式改写为嵌套乘加，只需 N 次乘法，避开 <code>pow()</code> 的高开销以及负数底数配浮点指数可能产生的 NaN。")]),
        ("② 三等分点收缩与固定 100 轮迭代",
         [C(r'''for (int it = 0; it < 100; ++it) {
    double m1 = l + (r - l) / 3.0;
    double m2 = r - (r - l) / 3.0;
    if (eval(a, m1) < eval(a, m2)) l = m1;
    else r = m2;
}''', "实数三分主循环"),
          DIAG("flow", cap="实数三分法主循环逻辑", items=[
              "读入多项式系数与搜索区间 [l, r]",
              {"c": "m1 = l + (r - l) / 3.0; m2 = r - (r - l) / 3.0;", "t": "计算两个三等分点"},
              {"q": "f(m1) < f(m2)？（求极大值）", "yes": "峰顶不在 [l, m1]，令 l = m1", "no": "峰顶不在 [m2, r]，令 r = m2"},
              {"q": "迭代次数达到 100 次？", "yes": "输出 (l + r) / 2.0 结束", "no": "进入下一轮收缩（区间宽 × 2/3）"},
          ])],
         [P("用 <code>l + (r - l) / 3.0</code> 与 <code>r - (r - l) / 3.0</code> 而非 <code>(2*l + r) / 3.0</code>，避免大坐标下求和误差与溢出。")]),
        ("③ 完整程序（P3382）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

double eval(const vector<double>& a, double x) {
    double res = 0.0;
    for (double c : a) res = res * x + c;
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    double l, r;
    if (!(cin >> n >> l >> r)) return 0;
    vector<double> a(n + 1);
    for (int i = 0; i <= n; ++i) cin >> a[i];
    for (int it = 0; it < 100; ++it) {
        double m1 = l + (r - l) / 3.0;
        double m2 = r - (r - l) / 3.0;
        if (eval(a, m1) < eval(a, m2)) l = m1;
        else r = m2;
    }
    cout << fixed << setprecision(5) << (l + r) / 2.0 << '\n';
    return 0;
}''', "完整代码（P3382）")],
         [P("总计仅 200N 次浮点运算；样例导数 3x<sup>2</sup> - 6x - 3 = 0 的根为 1 - √2 ≈ -0.41421，与输出一致。")]),
    ],
    [P("竞赛用法：函数易求值、难求导时直接套用固定 100 轮实数三分。坑点：看清题目要求输出「极值点 x」还是「极值 f(x)」，P3382 问的是 x。")],
    cover="覆盖：洛谷 P3382 / 实数三分标准模板 / 秦九韶算法",
    tags=["模型：实数三分", "O(N log(1/eps))", "坑：求 x 还是求 f(x)"],
    think=[
        ("同样求实数单峰极大值，用「中点微偏移法（m1 = mid - eps, m2 = mid + eps）」和「三等分点法（l+(r-l)/3, r-(r-l)/3）」各有什么优缺点？",
         "结论：三等分点法更稳定不易受浮点误差破坏，微偏移法每次缩半收敛更快但极易选错 eps。理由：三等分点每轮长度乘 2/3，约 100 轮达到 10^-18 且无需猜测步长 eps；微偏移法每轮长度乘 1/2，但如果 eps 设得太小会被大坐标的浮点舍入抹成 0，导致 m1 == m2 失去方向感。常见错路：在坐标范围 10^9 的题里把微偏移 eps 设为 1e-9 导致偏移彻底失效。"),
    ],
))

SEC.append(WALK(
    "用法 · 几何最值建模与实数三分",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5931" target="_blank" rel="noopener">洛谷 P5931 [清华集训2015] 灯泡</a> <span class="badge diff">普及/提高-</span> —— '
       '灯泡高 H 距墙 D，身高 h（h &lt; H）的人在距灯 x ∈ [0, D] 处走动，影子可落在地面与墙面，多组数据求影子最大总长度（保留 3 位小数）。'),
     C("输入：\n3\n2 1 0.5\n2 0.5 3\n4 3 4\n输出：\n1.000\n0.750\n4.000", "样例")],
    [
        ("① 相似三角形分段建模与单峰区间确定",
         [P("设人距灯水平距离 x：当 x ≤ x<sub>L</sub> = (H - h)D / H 时影子全在地上，长度 hx / (H - h) 严格递增；"
            "当 x ∈ [x<sub>L</sub>, D] 时影子跨地面与墙面，总长 L(x) = D + H - (x + (H - h)D / x)。"),
          C(r'''double shadow(double x, double H, double h, double D) {
    return D + H - x - (H - h) * D / x;
}''', "阶段二影子长度函数")],
         [P("阶段一单调递增，最大值必 ≥ L(x<sub>L</sub>)；阶段二的对勾函数取负后严格上凸（单峰），在 [x<sub>L</sub>, D] 上三分同时避开了 x = 0 除零奇点。")]),
        ("② 在 [x_L, D] 上实数三分",
         [C(r'''double l = (H - h) * D / H, r = D;
for (int it = 0; it < 100; ++it) {
    double m1 = l + (r - l) / 3.0;
    double m2 = r - (r - l) / 3.0;
    if (shadow(m1, H, h, D) < shadow(m2, H, h, D)) l = m1;
    else r = m2;
}''', "区间 [x_L, D] 三分")],
         [P("若极值落在端点 x<sub>L</sub> 或 D，三分会自动收敛到该端点，函数连续保证了直接输出中点函数值即可，无需特判。")]),
        ("③ 完整程序（P5931）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

double shadow(double x, double H, double h, double D) {
    return D + H - x - (H - h) * D / x;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    cout << fixed << setprecision(3);
    while (T--) {
        double H, h, D;
        cin >> H >> h >> D;
        double l = (H - h) * D / H, r = D;
        for (int it = 0; it < 100; ++it) {
            double m1 = l + (r - l) / 3.0;
            double m2 = r - (r - l) / 3.0;
            if (shadow(m1, H, h, D) < shadow(m2, H, h, D)) l = m1;
            else r = m2;
        }
        cout << shadow((l + r) / 2.0, H, h, D) << '\n';
    }
    return 0;
}''', "完整代码（P5931）")],
         [P("总时间 O(100T)；验证样例 3（H=4, h=3, D=4）：x<sub>L</sub> = 1，极值点 x = 2，L(2) = 4.000。")]),
    ],
    [P("竞赛用法：几何最值通解是「选单自变量 → 写解析式 → 验单峰性与合法定义域 → 三分求值」。坑点：从 x = 0 套阶段二公式会除零得 NaN。")],
    cover="覆盖：几何单峰建模 / 洛谷 P5931",
    tags=["模型：几何单峰三分", "O(100T)", "坑：避开 x=0 奇点"],
))

# ================================================================ 主题二：整数三分法
SEC.append(INTRO(
    "整数三分：离散凸函数的防死循环写法",
    what=[
        P("当自变量必须是整数（如最优天数、最优操作次数）时，整数除法向下取整会在 <code>r - l ≤ 2</code> 时让 <code>(r - l) / 3 == 0</code>，导致 <code>m1 == l</code>、<code>m2 == r</code> 进而死循环。"),
    ],
    can=[
        L([
            "在离散凸/单峰函数上以 O(T(n) log V) 求最值，无需推导差分公式或前缀和；",
            "通过 <code>while (r - l &gt; 3)</code> 保证每轮区间严格缩短，退出后暴力扫完剩余 ≤ 4 个整数，彻底免疫边界死循环。",
        ]),
    ],
    frame=[
        C(r'''// 整数三分防死循环框架（求极小值）
while (r - l > 3) {
    int m1 = l + (r - l) / 3;
    int m2 = r - (r - l) / 3;
    if (calc(m1) <= calc(m2)) r = m2;
    else l = m1;
}
auto ans = calc(l);
for (int x = l + 1; x <= r; ++x) ans = min(ans, calc(x));''', "整数三分 + 暴力收尾骨架"),
        DIAG("compare", cap="二分导数 / 差分 vs 三分函数值",
             left=("二分导数 / 离散差分", [
                 "每轮区间缩小为 1/2，迭代次数比三分少约 40%",
                 "整数域直接比较 f(mid) 与 f(mid + 1)，天然防平台（取最左最值）",
                 "实数域需要能写出解析导数 f'(x)，分段/嵌套函数往往难求导",
             ]),
             right=("三分函数值", [
                 "只需会算原函数 f(x)，完全无需解析求导",
                 "天然支持「多个凸函数取 max」以及「三分套三分」等黑盒最值",
                 "要求严格单峰或全局凹凸性，严禁在非最值处出现水平平台",
             ])),
    ],
    cover="覆盖：整数三分防死循环框架 / 二分差分对比",
))

SEC.append(WALK(
    "用法 · 整数三分与防死循环写法（缩小到长度 ≤ 3 后暴力扫）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3745" target="_blank" rel="noopener">洛谷 P3745 [六省联考 2017] 期末考试</a> <span class="badge diff">提高+/省选-</span> —— '
       'n 名学生期望公布日 t[i]、m 门课原定公布日 b[j]（n, m, t[i], b[j] ≤ 10<sup>5</sup>），调剂一天代价 A、加派提前一天代价 B、学生每晚等一天代价 C（≤ 10<sup>16</sup>），求总不愉快度最小值。'),
     C("输入：\n100 100 2\n4 5\n5 5 1 2\n3 1 1 2 3\n输出：\n6", "样例")],
    [
        ("① 固定最晚公布日 x，O(n + m) 算最小代价",
         [P("固定所有课程最迟第 x 天出分：学生总等待 <code>wait = ∑ max(0, x - t[i])</code>，需提前天数 <code>need = ∑ max(0, b[j] - x)</code>，可吸收富余天数 <code>slack = ∑ max(0, x - b[j])</code>。"
            "若 A &lt; B 优先用 <code>min(need, slack)</code> 次调剂，余下加派；否则全用 B。总代价是关于 x 的下凸函数。"),
          C(r'''__int128 calc(int x) {
    __int128 wait = 0, need = 0, slack = 0;
    for (int v : t) if (v < x) wait += (x - v);
    for (int v : b) {
        if (v > x) need += (v - x);
        else slack += (x - v);
    }
    __int128 cost = wait * C;
    if (A < B) {
        __int128 u = min(need, slack);
        cost += u * A + (need - u) * B;
    } else {
        cost += need * B;
    }
    return cost;
}''', "目标日 x 的代价函数")],
         [P("C 最高 10<sup>16</sup>、wait 可达 10<sup>9</sup>，乘积达 10<sup>25</sup> 超出 64 位整数，必须用 <code>__int128</code> 防溢出。")]),
        ("② 整数三分 while (r - l > 3) + 暴力扫尾",
         [C(r'''int l = 1, r = max_b;
while (r - l > 3) {
    int m1 = l + (r - l) / 3;
    int m2 = r - (r - l) / 3;
    if (calc(m1) <= calc(m2)) r = m2;
    else l = m1;
}
__int128 ans = calc(l);
for (int x = l + 1; x <= r; ++x) ans = min(ans, calc(x));''', "整数三分防死循环写法")],
         [P("只要 <code>r - l &gt; 3</code> 就严格有 <code>l &lt; m1 &lt; m2 &lt; r</code>，不会陷入 <code>(r - l) / 3 == 0</code> 的死循环；退出后扫描 ≤ 4 个整数确保精确。")]),
        ("③ 完整程序（P3745）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

long long A, B, C;
vector<int> t, b;

__int128 calc(int x) {
    __int128 wait = 0, need = 0, slack = 0;
    for (int v : t) if (v < x) wait += (x - v);
    for (int v : b) {
        if (v > x) need += (v - x);
        else slack += (x - v);
    }
    __int128 cost = wait * C;
    if (A < B) {
        __int128 u = min(need, slack);
        cost += u * A + (need - u) * B;
    } else {
        cost += need * B;
    }
    return cost;
}

void print128(__int128 x) {
    if (x == 0) { cout << "0\n"; return; }
    string s;
    while (x > 0) { s.push_back(char('0' + x % 10)); x /= 10; }
    reverse(s.begin(), s.end());
    cout << s << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> A >> B >> C >> n >> m)) return 0;
    t.resize(n);
    b.resize(m);
    for (int i = 0; i < n; ++i) cin >> t[i];
    int max_b = 1;
    for (int i = 0; i < m; ++i) {
        cin >> b[i];
        max_b = max(max_b, b[i]);
    }
    int l = 1, r = max_b;
    while (r - l > 3) {
        int m1 = l + (r - l) / 3;
        int m2 = r - (r - l) / 3;
        if (calc(m1) <= calc(m2)) r = m2;
        else l = m1;
    }
    __int128 ans = calc(l);
    for (int x = l + 1; x <= r; ++x) ans = min(ans, calc(x));
    print128(ans);
    return 0;
}''', "完整代码（P3745）")],
         [P("三分约 30 轮，总复杂度 O((n + m) log V)，在 10<sup>5</sup> 规模下约 6 × 10<sup>6</sup> 次加法轻松通过。")]),
    ],
    [P("竞赛用法：整数域凸性代价函数直接套 <code>while (r - l &gt; 3)</code> + 暴力扫描，也可用二分差分 f(mid+1) - f(mid) 替代。坑点：漏写 <code>r - l &gt; 3</code> 必死循环；漏开 <code>__int128</code> 必溢出。")],
    cover="覆盖：整数三分 / 防死循环收尾 / 洛谷 P3745",
    tags=["模型：整数三分", "O((n+m) log V)", "坑：r-l<=3 死循环"],
    think=[
        ("在整数域上，求单谷函数最小值除了用三分法，还能怎样转化为标准二分法？哪种更快？",
         "结论：可以直接二分相邻差分 Δ(mid) = f(mid + 1) - f(mid) 的正负号，且二分法常数比三分更小。理由：凸函数的一阶差分 Δ(x) 单调不降，第一个满足 f(mid) <= f(mid + 1) 的位置即为极小值点；每次只需 2 次求值却能把区间砍半（而非缩为 2/3），且不用担心 m1 == m2。常见错路：只知道实数域二分导数需要会求导，忘了整数域差分 f(x+1)-f(x) 天然就是离散导数。"),
    ],
))

# ---------------------------------------------------------------- 易错与动手复现
SEC.append(WARN("三分法最容易犯的 4 个错", [
    "<b>错 1（极大与极小丢错方向）：</b>求极小值却照抄了极大值的 <code>if (f(m1) &lt; f(m2)) l = m1</code>，结果一路冲向边界最大值；务必记住「求大丢小侧，求小丢大侧」。",
    "<b>错 2（实数三分用过小 eps 配合 while）：</b>当坐标在 10<sup>6</sup> 以上而 <code>eps = 1e-12</code> 时，<code>double</code> 无法区分间隔，直接死循环 TLE；统一改用固定迭代 80–120 次。",
    "<b>错 3（整数三分写成 <code>while (l &lt; r)</code>）：</b>当 <code>r - l ≤ 2</code> 时 <code>(r - l) / 3 == 0</code>，导致 <code>m1 == l, m2 == r</code> 死循环；务必写 <code>while (r - l &gt; 3)</code> 后暴力扫尾。",
    "<b>错 4（未验证单峰性盲目三分）：</b>对双峰函数或含非最值平台的函数套用三分，在随机小数据上可能碰巧过，大数据立刻 WA。",
]))

SEC.append(REPRO(
    "关闭本页，分别默写实数三分（固定 100 次）与整数三分（<code>while (r - l &gt; 3)</code> + 暴力扫尾），在函数 f(x) = (x - 123456)<sup>2</sup> 上验证二者都能稳定收敛到精确解。",
    "手动构造一个含非最值平台的分段函数（如 x ∈ [0, 4] 为 5，x = 7 处峰值为 10），观察标准三分在什么初始区间下会把峰顶误裁掉。",
))

# ---------------------------------------------------------------- 数学补给
M = MATH("三分法迭代次数估算与凸函数保凸运算", [
    P("每轮标准三分使区间长度缩小为原来的 2/3。要使最终区间长度不超过 ε，需满足 (r - l) · (2/3)<sup>k</sup> ≤ ε，解得 k ≥ log<sub>3/2</sub>((r - l) / ε) ≈ 2.466 · ln((r - l) / ε)。若 r - l = 10<sup>9</sup>、ε = 10<sup>-9</sup>，则 2.466 × ln(10<sup>18</sup>) ≈ 102.2，因此固定迭代 100~120 次足以打满 <code>double</code> 的全部精度。"),
    P("判断竞赛题能否安全三分，最实用的工具是三条<b>保凸运算定理</b>：① 若干凸函数的非负线性组合仍是凸函数；② 若干凸函数的逐点最大值 F(x) = max<sub>i</sub> f<sub>i</sub>(x) 仍是凸函数（如 P1883）；③ 二元凸函数 g(x, y) 固定 x 对 y 取最小值后的轮廓函数 h(x) = min<sub>y</sub> g(x, y) 仍是关于 x 的凸函数（这是「三分套三分」如 P2571 成立的严格数学依据）。"),
])

# ---------------------------------------------------------------- 自测清单
CHECK = [
    "能不靠死记硬背，在 10 秒内用反证法推导出「求极大丢小侧、求极小丢大侧」。",
    "能解释为何凸函数允许在最值处平顶，而非最值水平平台会导致三分法失效。",
    "能独立写出防死循环的实数三分（固定次数）与整数三分（r - l > 3 + 暴力收尾），并理解「三分套三分」的数学依据。",
]

# ---------------------------------------------------------------- 挑战题 1 与挑战题 2
CH1 = CH(
    "【模板】三分 / 函数（Error Curves）", "P1883", "普及/提高-", "https://www.luogu.com.cn/problem/P1883",
    [P("多组测试数据（T ≤ 10）。每组给出 n（1 ≤ n ≤ 10<sup>4</sup>）个函数 f<sub>i</sub>(x) = a<sub>i</sub>x<sup>2</sup> + b<sub>i</sub>x + c<sub>i</sub>（保证 0 ≤ a<sub>i</sub> ≤ 100，|b<sub>i</sub>| ≤ 5000，|c<sub>i</sub>| ≤ 5000，注意 a<sub>i</sub> 可能为 0）。"),
     P("定义 F(x) = max{ f<sub>1</sub>(x), f<sub>2</sub>(x), …, f<sub>n</sub>(x) }，求 F(x) 在闭区间 [0, 1000] 上的最小值，保留 4 位小数。")],
    sample="输入：\n2\n1\n2 0 0\n2\n2 0 0\n2 -4 2\n\n输出：\n0.0000\n0.5000",
    hint=[
        "每个 a_i >= 0 的二次函数（包括退化成一次函数 a_i = 0 的直线）都是下凸函数。",
        "若干下凸函数的逐点最大值 F(x) = max f_i(x) 仍然是下凸函数，因此可以直接在 [0, 1000] 上对 F(x) 实数三分求最小值。",
    ],
    idea=[
        "编写单次求值函数 F(x)：遍历全部 n 个函数计算 (a_i * x + b_i) * x + c_i，返回最大值，耗时 O(n)。",
        "在区间 [0, 1000] 上运行 80~100 轮实数三分（求极小值：若 F(m1) < F(m2) 则 r = m2，否则 l = m1）。",
        "时间复杂度 O(100 · T · n)，当 T = 10, n = 10^4 时总操作约 2 × 10^7 次浮点运算，约 0.05 秒轻松通过。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    cout << fixed << setprecision(4);
    while (T--) {
        int n;
        cin >> n;
        vector<double> a(n), b(n), c(n);
        for (int i = 0; i < n; ++i) cin >> a[i] >> b[i] >> c[i];
        auto eval = [&](double x) {
            double mx = -1e300;
            for (int i = 0; i < n; ++i) {
                double val = (a[i] * x + b[i]) * x + c[i];
                if (val > mx) mx = val;
            }
            return mx;
        };
        double l = 0.0, r = 1000.0;
        for (int it = 0; it < 90; ++it) {
            double m1 = l + (r - l) / 3.0;
            double m2 = r - (r - l) / 3.0;
            if (eval(m1) < eval(m2)) r = m2;
            else l = m1;
        }
        cout << eval((l + r) / 2.0) << '\n';
    }
    return 0;
}''',
    explain=[
        ("double mx = -1e300", "c_i 可以为负数，初始最大值必须设为极小负数而不能设为 0"),
        ("if (eval(m1) < eval(m2)) r = m2; else l = m1;", "求最小值时丢弃函数值较大的一侧"),
        ("cout << eval((l + r) / 2.0)", "本题要求输出最小函数值 F(x*)，而不是自变量 x*"),
    ],
    pitfalls=[
        "把 mx 初始化为 0，当所有函数在当前 x 处都为负数时会错误返回 0。",
        "最后把极值点 (l + r) / 2 错当成答案输出，忽略题目问的是最小值 F(x)。",
    ],
)

CH2 = CH(
    "[SCOI2010] 传送带", "P2571", "提高+/省选-", "https://www.luogu.com.cn/problem/P2571",
    [P("平面上有两条线段传送带 AB 和 CD（坐标均为 0..1000 内的整数）。人在 AB 上的移动速度为 P，在 CD 上的移动速度为 Q，在平面其余区域的速度为 R（1 ≤ P, Q, R ≤ 10）。求从点 A 到达点 D 的最短时间，保留 2 位小数。")],
    sample="输入：\n0 0 0 100\n100 0 100 100\n2 2 1\n\n输出：\n136.60",
    hint=[
        "最优路线一定形如 A → E（沿 AB）→ F（直线穿过平面）→ D（沿 CD），其中 E 在线段 AB 上，F 在线段 CD 上。",
        "用比例参数 t1 ∈ [0, 1] 表示 E = A + t1(B - A)，用 t2 ∈ [0, 1] 表示 F = C + t2(D - C)，总时间 g(t1, t2) 是二元下凸函数，可以外层三分 t1、内层三分 t2！",
    ],
    idea=[
        "任意两点欧氏距离是关于坐标的凸函数，所以总耗时 g(t1, t2) = |AE|/P + |EF|/R + |FD|/Q 是关于 (t1, t2) 的二元下凸函数。",
        "由保凸定理：固定 t1 后，g(t1, t2) 关于 t2 单谷（可用内层三分求最小值 h(t1)）；且 h(t1) = min_{t2} g(t1, t2) 关于 t1 仍然单谷（可用外层三分求全局最小值）。",
        "内外层各固定迭代 70 次，总调用次数约 2 × 70 × 2 × 70 ≈ 2 × 10^4 次，精度可达 10^-12，耗时不足 2 毫秒。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Pt {
    double x, y;
};

double dist(const Pt& a, const Pt& b) {
    return hypot(a.x - b.x, a.y - b.y);
}

Pt lerp_pt(const Pt& a, const Pt& b, double t) {
    return {a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t};
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    Pt A, B, C, D;
    double P, Q, R;
    if (!(cin >> A.x >> A.y >> B.x >> B.y >> C.x >> C.y >> D.x >> D.y >> P >> Q >> R)) return 0;

    auto best_for_E = [&](double t1) {
        Pt E = lerp_pt(A, B, t1);
        double base = dist(A, E) / P;
        auto cost = [&](double t2) {
            Pt F = lerp_pt(C, D, t2);
            return base + dist(E, F) / R + dist(F, D) / Q;
        };
        double l = 0.0, r = 1.0;
        for (int it = 0; it < 70; ++it) {
            double m1 = l + (r - l) / 3.0;
            double m2 = r - (r - l) / 3.0;
            if (cost(m1) < cost(m2)) r = m2;
            else l = m1;
        }
        return cost((l + r) / 2.0);
    };

    double l = 0.0, r = 1.0;
    for (int it = 0; it < 70; ++it) {
        double m1 = l + (r - l) / 3.0;
        double m2 = r - (r - l) / 3.0;
        if (best_for_E(m1) < best_for_E(m2)) r = m2;
        else l = m1;
    }
    cout << fixed << setprecision(2) << best_for_E((l + r) / 2.0) << '\n';
    return 0;
}''',
    explain=[
        ("lerp_pt(A, B, t)", "用参数 t ∈ [0, 1] 统一参数化线段，天然兼容 A == B 或垂直线段，无需分类讨论斜率"),
        ("hypot(a.x - b.x, a.y - b.y)", "精确计算欧几里得距离，避免中间平方溢出与精度损失"),
        ("内外层各迭代 70 次", "(2/3)^70 ≈ 4.7 × 10^-13，双层均稳定收敛且总耗时极低"),
    ],
    pitfalls=[
        "试图按 x 坐标三分线段端点，遇到竖直线段（x_A == x_B，正好本题样例就是竖直线段！）直接崩溃；用比例参数 t ∈ [0, 1] 彻底避开该坑。",
        "内层精度设得比外层粗糙（例如内层只迭代 20 次），导致外层函数值带噪声破坏单峰性，使外层收敛到错误位置。",
    ],
)

LESSONS = [LESSON(
    16, "三分法与单峰函数极值",
    "理解单峰函数与凸函数的三分裁边原理，掌握实数三分、整数三分防死循环与三分套三分实战模板。",
    65, ["三分法", "单峰函数", "实数三分"], "普及/提高-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 三分法", "《算法竞赛进阶指南》基础算法 · 三分与凸性"],
)]
