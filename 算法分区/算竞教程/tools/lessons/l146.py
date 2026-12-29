# -*- coding: utf-8 -*-
"""第 146 节 · 旋转卡壳"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("求出点集的凸包后，许多关于平面极值的问题（最远点对、凸包宽度、最小面积外接矩形、最大内接四边形）都会把最优解锁定在凸包顶点上。如果朴素两两枚举凸包顶点，复杂度仍是 O(m²)。旋转卡壳利用凸包沿逆时针方向极角单调的性质，让极值指针随枚举底边同步逆时针推进且永不回退，把 O(m²) 降到均摊 O(m)。本节按「单指针卡壳求凸包直径 → 多指针卡壳求最小矩形覆盖」两个主题展开。"))
SEC.append(Q("先求严格凸包去掉共线中间点，再沿逆时针枚举每条底边；无论是对踵点、最右点还是最左点，极值指针都单调不回退地绕凸包旋转一圈，总推进次数线性 O(m)。"))

# ================================================================ 主题 1：单指针旋转卡壳与凸包直径
SEC.append(INTRO(
    "旋转卡壳（Rotating Calipers）：用单调指针线性扫遍凸包对踵点",
    what=[P("设逆时针凸包共有 m 个顶点 H₀, H₁, …, H<sub>m-1</sub>。若存在两条平行的支撑直线恰好分别穿过顶点 p 和 q 且把整个凸包夹在中间，则称 (p, q) 为一对<b>对踵点</b>（Antipodal Pair）。旋转卡壳将其中一条平行线贴合在凸包边 e<sub>i</sub> = H<sub>i</sub>H<sub>i+1</sub> 上依次逆时针旋转一周，此时另一侧距离边 e<sub>i</sub> 最远的对踵点指针 j 也会沿凸包逆时针<b>单调推进</b>，从而在线性时间内遍历全部有效对踵点。")],
    can=[L(["<b>单指针 O(m) 求解</b>：求平面最远点对（凸包直径）、凸包最小宽度（相邻平行切线最小距离），加上 Andrew 凸包排序总复杂度 O(n log n)；",
            "<b>前提与退化边界</b>：必须先通过严格凸包（<code>&lt;= 0</code> 弹栈）剔除边上多余的共线点；且若所有输入点共线导致凸包顶点数 m ≤ 2，必须提前特判返回首尾点距离。"])],
    frame=[C(r'''// 逆时针严格凸包 H[0..m-1]（m >= 3）上的单指针旋转卡壳骨架
auto nxt = [&](int k) { return k + 1 == m ? 0 : k + 1; };
long long ans = 0;
for (int i = 0, j = 1; i < m; ++i) {
    while (cross(H[i], H[nxt(i)], H[nxt(j)]) > cross(H[i], H[nxt(i)], H[j]))
        j = nxt(j);
    ans = max({ans, dist2(H[i], H[j]), dist2(H[nxt(i)], H[j]),
                    dist2(H[i], H[nxt(j)]), dist2(H[nxt(i)], H[nxt(j)])});
}''', "凸包直径旋转卡壳核心骨架"),
           T(["经典问题", "维护指针数与总复杂度"], [
               ["凸包直径（平面最远点对）", "1 个对踵指针 j（最大化叉积），O(n log n) + O(m)"],
               ["凸包最小宽度", "1 个对踵指针 j，取 min(cross / |e_i|)，O(n log n) + O(m)"],
               ["最小面积 / 周长外接矩形", "3 个指针 up / r / l（叉积最大、点积最大/最小），O(n log n) + O(m)"],
               ["凸包最大内接四边形", "固定对角线 i, j + 两侧 2 个单调指针 a, b，O(m²)"],
           ]),
           DIAG("array", cap="逆时针凸包顶点序列与底边 (i, i+1)、对踵点指针 j 单调推进示意",
                cells=["H0(0,0)", "H1(5,0)", "H2(6,3)", "H3(3,6)", "H4(-1,4)"],
                idx=True, hl=[0, 1, 3], marks={0: "底边起点 i", 1: "底边终点 i+1", 3: "对踵点 j（叉积最大）"},
                note="当底边从 (H0, H1) 推进到 (H1, H2) 时，j 从 H3 单调向 H4 推进，永不倒退")],
    cover="覆盖：对踵点定义 / 单指针骨架 / 题型对照",
    think=[
        ("在旋转卡壳推进对踵点指针 j 时，为什么直接比较叉积 cross(H[i], H[i+1], H[j]) 的大小，而不用点到直线的真实距离公式？",
         "结论：因为同一条底边 H[i]H[i+1] 的长度 |e_i| 是固定正数，点到直线距离与叉积严格成正比，直接比叉积既省去了开方除法又零精度误差。理由：三角形 ΔH[i]H[i+1]H[j] 的面积等于底边长乘以高的一半，即 2S = |e_i| · h(j) = cross(H[i], H[i+1], H[j])；比较同一底边下的 h(j+1) 与 h(j) 等价于直接比较叉积，在整点题中全程保持 long long 精确运算。常见错路：在 while 循环内每次除以 hypot 求距离，徒增常数并引入浮点误差。"),
    ],
))

SEC.append(DERIVE(
    "旋转卡壳单调性推导：为什么点到边的距离在凸包上是单峰且指针不回退",
    [P("问题：固定凸包的一条底边 e<sub>i</sub> 时，凭什么只要 <code>cross(j+1) &gt; cross(j)</code> 不成立就可以立刻停下？切到下一条底边 e<sub>i+1</sub> 时，凭什么 j 一定不需要往回退？")],
    [("① 固定底边上的单峰性",
      [P("把凸包视为由逆时针排列的有向边向量 v₀, v₁, …, v<sub>m-1</sub> 首位相连构成，它们的极角严格递增。取底边 e<sub>i</sub> 向内的单位法向量 n<sub>i</sub>，从 H<sub>k</sub> 走到 H<sub>k+1</sub> 时高度增量为 Δh = v<sub>k</sub> · n<sub>i</sub>。随着边向量极角逆时针转过一周，v<sub>k</sub> 与 n<sub>i</sub> 的夹角先小于 90°（Δh &gt; 0，高度严格递增），跨过垂直线后大于 90°（Δh &lt; 0，高度严格递减），因此高度函数在凸包上呈严格单峰（仅在存在与 e<sub>i</sub> 平行的对边时在峰顶出现连续 2 个等高顶点）。")],
      [P("验证：取凸五边形 (0,0)→(5,0)→(6,3)→(3,6)→(-1,4)，对底边 H₀H₁=(5,0) 各顶点叉积依次为 0, 0, 15, 30, 20，先严格增后严格减，峰值唯一落在 H₃。")]),
     ("② 切换底边时的不回退性与 O(m) 均摊证明",
      [P("当底边从 e<sub>i</sub> 逆时针转到 e<sub>i+1</sub> 时，内法向量 n<sub>i</sub> 也逆时针旋转了正角度 α。原本使 v<sub>k</sub> · n<sub>i</sub> 由正转负的分界方向同步逆时针旋转了 α，因此新的峰顶下标 j' 在逆时针序中必然不早于旧的 j。既然指针 j 只会单调向前推进且绕凸包最多 2 圈，整个外层循环结束时 j 的累计推进步数严格不超过 2m，均摊 O(1)。")],
      [P("验证：上述五边形底边切到 H₁H₂=(1,3) 时，各点叉积为 H₂:0, H₃:12, H₄:22, H₀:15, H₁:0，峰顶从 H₃ 顺延推进到 H₄，没有回退。")])],
    [P("结论：严格凸包的极角单调性保证了「单边单峰 + 换边不回退」，旋转卡壳只需 O(m) 即可遍历全部对踵点对。")],
    cover="覆盖：单峰性证明 / 指针不回退 / O(m) 复杂度",
    think=[
        ("如果所有输入点恰好共线（例如都在 x 轴上），建完严格凸包后只剩 m = 2 个顶点，直接套用常规旋转卡壳循环会发生什么？",
         "结论：m = 2 时两条边互为反向平行边，循环虽可能不死循环但逻辑已退化（对 m = 1 更会因 nxt(0) = 0 或越界直接出错），必须在旋转卡壳前统一特判 m ≤ 2。理由：当所有点重合时去重后 m = 1，最远点对距离为 0；当所有点共线且不止一点时严格凸包保留首尾两端点 m = 2，最远点对距离就是 dist2(H[0], H[1])。提前特判 m == 1 返回 0、m == 2 返回 dist2(H[0], H[1])，可确保进入卡壳的凸包必有 m ≥ 3 且面积严格为正。常见错路：只判 n ≤ 2 却忘了 n = 10000 个点全共线时 m 也会退化为 2。"),
    ],
))

SEC.append(WALK(
    "旋转卡壳落地：平面最远点对（凸包直径）",
    [P('例题 · [USACO03FALL] Beauty Contest G / 【模板】旋转卡壳 · <a href="https://www.luogu.com.cn/problem/P1452" target="_blank" rel="noopener">洛谷 P1452</a> <span class="badge diff">提高+</span> —— 给定平面上 N ≤ 5×10⁴ 个整点（|x|, |y| ≤ 10⁴），求平面上最远两点之间欧氏距离的平方。')],
    [("① Andrew 严格凸包与退化特判",
      [C(r'''sort(p.begin(), p.end());
p.erase(unique(p.begin(), p.end()), p.end());
int n = (int)p.size();
if (n <= 1) { cout << 0 << '\n'; return 0; }
vector<Pt> H;
for (int i = 0; i < n; ++i) {
    while (H.size() >= 2 && cross(H[H.size() - 2], H.back(), p[i]) <= 0) H.pop_back();
    H.push_back(p[i]);
}
int lower_sz = (int)H.size();
for (int i = n - 2; i >= 0; --i) {
    while ((int)H.size() > lower_sz && cross(H[H.size() - 2], H.back(), p[i]) <= 0) H.pop_back();
    H.push_back(p[i]);
}
H.pop_back(); // 弹出重复压入的起点 p[0]''', "Andrew 算法构建严格逆时针凸包"),
       DIAG("flow", cap="P1452 凸包 + 旋转卡壳求平面最远点对流程", items=[
           "按 (x, y) 升序排序并 unique 去重",
           {"c": "cross(H[sz-2], H.back(), p[i]) <= 0", "t": "Andrew 上下凸壳剔除共线点"},
           {"q": "凸包顶点数 m <= 2？", "yes": "特判输出 0 或 dist2(H[0], H[1])", "no": "枚举每条底边 (i, i+1) 推进对踵指针 j"},
           {"c": "while (cross(i, i+1, j+1) > cross(i, i+1, j)) j = nxt(j);", "t": "严格 > 推进并同步更新 j 与 j+1"},
           "输出最大平方距离 ans",
       ])],
      [P("用 <code>&lt;= 0</code> 弹栈保证凸包上没有多余的共线点，且末尾 <code>H.pop_back()</code> 去掉重复闭合的起点，使得 <code>H[0..m-1]</code> 恰好是不重复的逆时针顶点序列。")]) ,
     ("② 严格不等号推进并覆盖平行对边",
      [C(r'''int m = (int)H.size();
if (m == 2) { cout << dist2(H[0], H[1]) << '\n'; return 0; }
auto nxt = [&](int k) { return k + 1 == m ? 0 : k + 1; };
long long ans = 0;
for (int i = 0, j = 1; i < m; ++i) {
    int ni = nxt(i);
    while (cross(H[i], H[ni], H[nxt(j)]) > cross(H[i], H[ni], H[j]))
        j = nxt(j);
    int nj = nxt(j);
    ans = max({ans, dist2(H[i], H[j]), dist2(H[ni], H[j]),
                    dist2(H[i], H[nj]), dist2(H[ni], H[nj])});
}''', "杜绝死循环与平行对边漏解")],
      [P("若存在与底边平行的对边，至多连续两个顶点 j 与 nxt(j) 同取最大叉积；使用严格 <code>&gt;</code> 防止在平行边上陷入死循环，同时检查 j 与 nxt(j) 即可把平行对边的两端点全部覆盖。")]) ,
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Pt {
    long long x, y;
    bool operator<(const Pt &o) const { return x != o.x ? x < o.x : y < o.y; }
    bool operator==(const Pt &o) const { return x == o.x && y == o.y; }
};

long long cross(const Pt &o, const Pt &a, const Pt &b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

long long dist2(const Pt &a, const Pt &b) {
    long long dx = a.x - b.x, dy = a.y - b.y;
    return dx * dx + dy * dy;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<Pt> p(n);
    for (int i = 0; i < n; ++i) cin >> p[i].x >> p[i].y;
    sort(p.begin(), p.end());
    p.erase(unique(p.begin(), p.end()), p.end());
    n = (int)p.size();
    if (n <= 1) {
        cout << 0 << '\n';
        return 0;
    }

    vector<Pt> H;
    for (int i = 0; i < n; ++i) {
        while (H.size() >= 2 && cross(H[H.size() - 2], H.back(), p[i]) <= 0) H.pop_back();
        H.push_back(p[i]);
    }
    int lower_sz = (int)H.size();
    for (int i = n - 2; i >= 0; --i) {
        while ((int)H.size() > lower_sz && cross(H[H.size() - 2], H.back(), p[i]) <= 0) H.pop_back();
        H.push_back(p[i]);
    }
    H.pop_back();

    int m = (int)H.size();
    if (m == 2) {
        cout << dist2(H[0], H[1]) << '\n';
        return 0;
    }
    auto nxt = [&](int k) { return k + 1 == m ? 0 : k + 1; };
    long long ans = 0;
    for (int i = 0, j = 1; i < m; ++i) {
        int ni = nxt(i);
        while (cross(H[i], H[ni], H[nxt(j)]) > cross(H[i], H[ni], H[j]))
            j = nxt(j);
        int nj = nxt(j);
        ans = max({ans, dist2(H[i], H[j]), dist2(H[ni], H[j]),
                        dist2(H[i], H[nj]), dist2(H[ni], H[nj])});
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("排序求凸包 O(N log N)，旋转卡壳 O(m)，全程 64 位整数计算，彻底告别浮点精度坑。")])],
    [P("竞赛用法：平面最远点对与凸包宽度直接套本模板；牢记「严格凸包 + m ≤ 2 特判 + 严格 > 推进 + 检查 j 与 nxt(j)」四重保险。")],
    cover="覆盖：洛谷 P1452 / Andrew 凸包 + 旋转卡壳",
    tags=["模型：凸包直径", "O(N log N)", "坑：共线退化与平行对边"],
    think=[
        ("在旋转卡壳推进对踵指针 j 时，为什么推荐使用严格 > 并在循环后同时检查 j 和 nxt(j)，而不是直接把 while 条件写成 >=？",
         "结论：写成 >= 容易在平行对边或存在冗余共线点时多推进过头甚至触发死循环，而严格 > 配合检查 j 与 nxt(j) 既绝不死循环又零漏解。理由：对严格凸包而言，与当前底边平行且同取最大叉积的对边最多包含连续 2 个顶点 j 和 nxt(j)；若用 >= 且不幸凸包上有退化边（如未去干净共线点或矩形所有边全等叉积），j 可能停不住；改用严格 > 保证每次循环叉积严格增大必然有限步终止，再同时用 j 和 nxt(j) 与底边两端计算距离即可覆盖平行对边的全部四个角点。常见错路：图省事直接把 while 写成 >= 却没加步数上限。"),
    ],
))

# ================================================================ 主题 2：多指针旋转卡壳（最小矩形覆盖）
SEC.append(INTRO(
    "多指针旋转卡壳：同时维护上、右、左三个方向极值点",
    what=[P("求覆盖平面点集的最小面积（或最小周长）外接矩形时，有一条核心几何定理：<b>最小外接矩形必有一条边与凸包的某条边完全重合</b>。因此只需枚举凸包每条底边 e<sub>i</sub> = H<sub>i</sub>H<sub>i+1</sub> 作为矩形底边，同时用三个单调指针同步维护凸包在底边方向上的三个极值点：<b>上指针 up</b>（叉积最大，决定矩形高度）、<b>右指针 r</b>（点积最大，决定右侧边界）、<b>左指针 l</b>（点积最小，决定左侧边界）。")],
    can=[L(["<b>三指针同步 O(m) 扫描</b>：随着底边 e<sub>i</sub> 逆时针旋转，up、r、l 三个指针全部沿逆时针单调推进，总时间复杂度 O(n log n)（建凸包）+ O(m)（卡壳）；",
            "<b>向量法无损还原四顶点</b>：令底边单位向量 u = e<sub>i</sub> / |e<sub>i</sub>|，左旋 90° 单位法向量 v = (-u<sub>y</sub>, u<sub>x</sub>)，四顶点直接由 H<sub>i</sub> 与投影长度 dr、dl、h 做线性组合得到，无需联立直线求交点。"])],
    frame=[C(r'''// 对第 i 条底边 e = H[ni] - H[i]，维护三指针 r、up、l
if (r == i) r = ni;
if (up == i) up = ni;
while (dot(e, H[nxt(r)] - H[i]) > dot(e, H[r] - H[i]) + EPS) r = nxt(r);
while (cross(H[i], H[ni], H[nxt(up)]) > cross(H[i], H[ni], H[up]) + EPS) up = nxt(up);
// 关键：保证 l 永远位于逆时针区间 [up, i] 内，防止钝角处卡死在底边右侧！
if (i == 0 || (l != i && (l - i + m) % m < (up - i + m) % m)) l = up;
while (dot(e, H[nxt(l)] - H[i]) < dot(e, H[l] - H[i]) - EPS) l = nxt(l);''', "三指针防卡死推进骨架"),
           DIAG("compare", cap="O(n²) 暴力枚举 vs O(n) 旋转卡壳对比",
                left=("O(n²) 暴力做法", [
                    "枚举每条底边后重新 O(m) 扫全凸包找最值",
                    "n = 5×10⁴ 且凸包接近圆时 m 可达数万，直接 TLE",
                    "求最大四边形枚举 4 点更是 O(m⁴)",
                ]),
                right=("O(n) / O(m²) 旋转卡壳", [
                    "利用单峰与换边不回退，up / r / l 均摊 O(1)",
                    "建凸包 O(n log n) + 卡壳 O(m)，5×10⁴ 点秒过",
                    "最大四边形枚举对角线配双指针压到 O(m²)",
                ]))],
    cover="覆盖：三指针旋转卡壳 / 向量还原顶点 / 复杂度对比",
))

SEC.append(DERIVE(
    "最小矩形覆盖推导：贴边定理与左指针起步陷阱",
    [P("问题：为什么最小面积外接矩形不会四条边都只斜着顶在四个孤立顶点上？又为什么左指针 l 不能和 r、up 一样从下标 1 起步？")],
    [("① 贴边定理（微旋扰动论证）",
      [P("假设存在一个最小面积外接矩形，其四条边仅分别接触凸包的四个顶点（均不包含任何凸包边）。将这四条相互垂直的切线绕各自接触点同时旋转微小角度 θ，此时矩形的高与宽可写成关于 θ 的三角函数乘积 S(θ) = (A cos θ + B sin θ)(C cos θ + D sin θ)，化简为 k₁ + k₂ sin(2θ + φ) 形式。因为正弦函数在非极小值处的二阶导数不允许在平滑内部取严格局部极小（若在内部取极小，需满足特定驻点条件而其极小值必在区间端点达到，端点恰对应某条切线转到与凸包一条边重合）。")],
      [P("验证：对正三角形，任意斜放的外接矩形面积均大于某条边贴合三角形一底边的外接矩形面积。")]),
     ("② 左指针 l 必须从 up 之后起步",
      [P("沿逆时针绕凸包一圈，点积 dot(e<sub>i</sub>, H<sub>k</sub> - H<sub>i</sub>) 的变化规律是「从 H<sub>i</sub> 到 r 先单调递增，再从 r 经 up 到 l 单调递减，最后从 l 回 H<sub>i</sub> 再次递增」。若在 i = 0 时把 l 错从下标 0 或 1 起步，由于此时正处于递增段，循环条件 <code>dot(next) &lt; dot(cur)</code> 一开始就不成立，l 会当场卡死在右侧！必须把 l 置于递减段起点 up（并在后续换边时若 up 反超 l 也把 l 同步到 up）。")],
      [P("验证：取凸四边形 (0,0)→(4,0)→(5,2)→(-1,2)，底边 e₀=(4,0) 时点积依次为 0, 16, 20, -4；若 l 从 0 起步，dot(H₁)=16 &gt; dot(H₀)=0，循环不执行错得 l=0；从 up=2 起步则 dot(H₃)=-4 &lt; dot(H₂)=20，准确停在 l=3。")])],
    [P("结论：枚举凸包各底边并用三指针 up、r、l（保证 l 始终在 [up, i] 递减段内）即可在 O(m) 内找到精确的最小面积外接矩形。")],
    cover="覆盖：贴边定理 / 左指针递减段起步证明",
    think=[
        ("在最小矩形覆盖中，如果只在 i == 0 时写了 l = up，而在后续 i > 0 换边时不做 l 落后于 up 的修正，有没有可能出 bug？",
         "结论：在包含钝角顶点的特殊凸包上确实可能出 bug，因此在每次更新完 up 后都应检查 l 是否落后于 up。理由：假设在上一条底边时左极值点恰好紧挨着下一条底边的终点，切到新底边 e_i 后若该处夹角使得下一点在 e_i 方向上点积反而变大，而新的 up 已经向前跨过了旧的 l，那么旧 l 就落回了递增段；此时 while (dot(next) < dot(cur)) 会立刻终止导致 l 卡死。只需加一句判断：若 l != i 且 (l - i + m) % m < (up - i + m) % m 则令 l = up，既保持均摊 O(m) 又彻底根除此坑。常见错路：只记住 i == 0 时 l = up 而忽略换边后 up 反超 l 的极端构型。"),
    ],
))

SEC.append(WALK(
    "用法 · 三指针旋转卡壳落地：最小面积覆盖矩形与顶点还原",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3187" target="_blank" rel="noopener">洛谷 P3187 [HNOI2007] 最小矩形覆盖</a> <span class="badge diff">省选-</span> —— 给定平面上 n ≤ 5×10⁴ 个实数点，求面积最小的覆盖矩形面积，并按「纵坐标最小（同 y 则横坐标最小）为起点、逆时针顺序」输出矩形 4 个顶点坐标（保留 5 位小数，禁止输出 -0.00000）。')],
    [("① 投影算面积与单位向量还原四顶点",
      [C(r'''double len = hypot(e.x, e.y);
Pt u = {e.x / len, e.y / len};        // 底边单位方向向量
Pt v = {-u.y, u.x};                   // 左旋 90° 单位法向量
double dr = dot(u, H[r] - H[i]);
double dl = dot(u, H[l] - H[i]);
double h  = cross(u, H[up] - H[i]);   // 等价于 dot(v, H[up] - H[i])
double area = (dr - dl) * h;
if (area < bestArea) {
    bestArea = area;
    bestRect[0] = H[i] + u * dr;
    bestRect[1] = bestRect[0] + v * h;
    bestRect[2] = H[i] + u * dl + v * h;
    bestRect[3] = H[i] + u * dl;
}''', "单位向量线性组合还原逆时针四顶点")],
      [P("由 H[i] 沿 u 走 dr 到右下角、沿 v 走 h 到右上角、沿 u 走 dl 再沿 v 走 h 到左上角、沿 u 走 dl 到左下角，天然构成严格逆时针的 4 个矩形顶点。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-9;

struct Pt {
    double x, y;
    Pt operator+(const Pt &o) const { return {x + o.x, y + o.y}; }
    Pt operator-(const Pt &o) const { return {x - o.x, y - o.y}; }
    Pt operator*(double k) const { return {x * k, y * k}; }
    bool operator<(const Pt &o) const {
        if (fabs(x - o.x) > EPS) return x < o.x;
        return y < o.y;
    }
};

double cross(const Pt &a, const Pt &b) { return a.x * b.y - a.y * b.x; }
double cross(const Pt &o, const Pt &a, const Pt &b) { return cross(a - o, b - o); }
double dot(const Pt &a, const Pt &b) { return a.x * b.x + a.y * b.y; }
double clean(double v) { return fabs(v) < 1e-8 ? 0.0 : v; }

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<Pt> p(n);
    for (int i = 0; i < n; ++i) cin >> p[i].x >> p[i].y;
    sort(p.begin(), p.end());
    vector<Pt> pts;
    for (const auto &q : p) {
        if (pts.empty() || fabs(q.x - pts.back().x) > EPS || fabs(q.y - pts.back().y) > EPS)
            pts.push_back(q);
    }
    n = (int)pts.size();
    vector<Pt> H;
    for (int i = 0; i < n; ++i) {
        while (H.size() >= 2 && cross(H[H.size() - 2], H.back(), pts[i]) <= EPS) H.pop_back();
        H.push_back(pts[i]);
    }
    int lower_sz = (int)H.size();
    for (int i = n - 2; i >= 0; --i) {
        while ((int)H.size() > lower_sz && cross(H[H.size() - 2], H.back(), pts[i]) <= EPS) H.pop_back();
        H.push_back(pts[i]);
    }
    H.pop_back();

    int m = (int)H.size();
    auto nxt = [&](int k) { return k + 1 == m ? 0 : k + 1; };
    double bestArea = 1e30;
    array<Pt, 4> bestRect;

    int r = 1, up = 1, l = 1;
    for (int i = 0; i < m; ++i) {
        int ni = nxt(i);
        Pt e = H[ni] - H[i];
        if (r == i) r = ni;
        if (up == i) up = ni;
        while (dot(e, H[nxt(r)] - H[i]) > dot(e, H[r] - H[i]) + EPS) r = nxt(r);
        while (cross(H[i], H[ni], H[nxt(up)]) > cross(H[i], H[ni], H[up]) + EPS) up = nxt(up);
        if (i == 0 || (l != i && (l - i + m) % m < (up - i + m) % m)) l = up;
        while (dot(e, H[nxt(l)] - H[i]) < dot(e, H[l] - H[i]) - EPS) l = nxt(l);

        double len = hypot(e.x, e.y);
        Pt u = {e.x / len, e.y / len};
        Pt v = {-u.y, u.x};
        double dr = dot(u, H[r] - H[i]);
        double dl = dot(u, H[l] - H[i]);
        double h = cross(u, H[up] - H[i]);
        double area = (dr - dl) * h;
        if (area < bestArea) {
            bestArea = area;
            bestRect[0] = H[i] + u * dr;
            bestRect[1] = bestRect[0] + v * h;
            bestRect[2] = H[i] + u * dl + v * h;
            bestRect[3] = H[i] + u * dl;
        }
    }

    int st = 0;
    for (int k = 1; k < 4; ++k) {
        if (bestRect[k].y < bestRect[st].y - 1e-8 ||
            (fabs(bestRect[k].y - bestRect[st].y) <= 1e-8 && bestRect[k].x < bestRect[st].x)) {
            st = k;
        }
    }
    cout << fixed << setprecision(5) << clean(bestArea) << '\n';
    for (int k = 0; k < 4; ++k) {
        Pt c = bestRect[(st + k) % 4];
        cout << clean(c.x) << ' ' << clean(c.y) << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总复杂度 O(n log n)，空间 O(n)；输出前用 clean() 清洗 [-1e-8, 1e-8] 内的极小负数，彻底避免输出 -0.00000 导致评测判错。")])],
    [P("竞赛用法：最小面积/周长外接矩形只需将 area 改为 2 * (dr - dl + h) 即可共用同一套三指针模板；高危坑是左指针起步位置与输出 -0.00000。")],
    cover="覆盖：洛谷 P3187 / 三指针旋转卡壳",
    tags=["模型：最小矩形覆盖", "O(n log n)", "坑：左指针起步与-0.00000"],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（凸包未踢干净共线点）：</b>建凸包时把弹栈条件写成严格 <code>&lt; 0</code> 保留了边上共线点，导致后续旋转卡壳把相邻共线点当成拐角边，容易漏算最值或死循环。",
    "<b>错 2（忘判 m ≤ 2 的共线退化）：</b>当全部输入点共线或重合时凸包只剩 1~2 个顶点，不特判直接进卡壳循环会导致下标越界或漏算距离。",
    "<b>错 3（最小矩形覆盖左指针 l 卡死）：</b>把 l 初始化在 0 或 1 而不是从 up 起步，或在换边后未处理 up 超过 l 的情况，导致 l 停留在点积递增段上求出错误宽度。",
    "<b>错 4（实数输出未洗掉 -0.00000）：</b>浮点算出的极小负数如 <code>-1e-13</code> 保留 5 位小数会打印成 <code>-0.00000</code>，在严格字符比对的评测机上会直接判 WA。",
]))

SEC.append(REPRO(
    "关闭页面独立默写 P1452（整点凸包直径）与 P3187（三指针最小矩形覆盖），用随机点集、全共线点集与正多边形点集和 O(n²) 暴力程序对拍 500 组。",
    "把 P3187 的目标从最小面积改成最小周长外接矩形，观察代码里只需要改动哪一行表达式。",
))

M = MATH("数学补给：多指针卡壳均摊 O(m) 势能与数值稳定性分析", [
    P("设凸包有 m 个顶点，在旋转卡壳主循环中，记某个极值指针（如 up、r 或 l）自起点以来走过的累计步数（不取模的逻辑下标）为 Φ。每次内层 <code>while</code> 循环执行一次，Φ 严格加 1；由于底边旋转满一圈 360° 时，支撑切线的法向量同样恰好旋转 360°，极值指针绕凸包一圈即可回到起始方向，因此 Φ 的终值不超过 2m。三个指针合计推进次数不超过 6m，主循环严格为 O(m)。"),
    P("数值稳定性方面：求矩形四顶点时，相比先算出四条支撑直线再两两联立求交点（容易在垂直/水平边处出现斜率无穷大或除零），采用单位方向向量 u 与单位法向量 v 做线性组合 <code>H[i] + u * dr + v * h</code> 只需对底边长度做一次除法 <code>len = hypot(e.x, e.y)</code>，彻底消除垂直边特判，且相对误差被控制在 10⁻¹⁴ 量级。"),
])

CHECK = [
    "能从凸包极角单调性出发，讲清对踵点高度单峰性与换边不回退原理。",
    "能不看模板默写整点版 Andrew 凸包 + 旋转卡壳（含 m ≤ 2 特判与平行对边处理）。",
    "能独立写出三指针最小矩形覆盖，并说明为何左指针 l 必须维持在 [up, i] 区间内。",
]

CH1 = CH(
    "[HNOI2007] 最小矩形覆盖", "P3187", "省选-", "https://www.luogu.com.cn/problem/P3187",
    [P("给定平面上 n ≤ 5×10⁴ 个点的实数坐标，求能够覆盖所有点的面积最小的矩形，输出最小面积（保留 5 位小数），并从纵坐标最小（相同时横坐标最小）的顶点开始按逆时针顺序输出矩形 4 个顶点坐标。")],
    sample="输入：\n6\n1.0 3.00000\n1 4.00000\n2.0000 1\n3 0.0000\n3.00000 6\n6.0 3.0\n\n输出：\n18.00000\n3.00000 0.00000\n6.00000 3.00000\n3.00000 6.00000\n0.00000 3.00000",
    hint=["任意覆盖点集的矩形必然也覆盖点集的凸包；结合贴边定理，如何只需 O(m) 枚举凸包每条底边并维护高、右边界、左边界？",
          "把矩形 4 个顶点按逆时针顺序存好后，如何选出起点索引并避免浮点输出 -0.00000？"],
    idea=["先去重并求严格逆时针凸包 H[0..m-1]（实数比较统一带 EPS = 1e-9）。",
          "枚举底边 e = H[i+1] - H[i]，用三指针同步单调推进右极值点 r（点积最大）、上极值点 up（叉积最大）与左极值点 l（点积最小，始终保证落在 [up, i] 区间内）。",
          "用底边单位向量 u 与法向量 v 直接线性组合算出最小面积矩形的 4 个逆时针顶点，找到最小 y（同 y 取最小 x）的起点循环输出并清洗 -0.00000。总复杂度 O(n log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-9;

struct Pt {
    double x, y;
    Pt operator+(const Pt &o) const { return {x + o.x, y + o.y}; }
    Pt operator-(const Pt &o) const { return {x - o.x, y - o.y}; }
    Pt operator*(double k) const { return {x * k, y * k}; }
    bool operator<(const Pt &o) const {
        if (fabs(x - o.x) > EPS) return x < o.x;
        return y < o.y;
    }
};

double cross(const Pt &a, const Pt &b) { return a.x * b.y - a.y * b.x; }
double cross(const Pt &o, const Pt &a, const Pt &b) { return cross(a - o, b - o); }
double dot(const Pt &a, const Pt &b) { return a.x * b.x + a.y * b.y; }
double fix0(double v) { return fabs(v) < 1e-8 ? 0.0 : v; }

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<Pt> raw(n);
    for (int i = 0; i < n; ++i) cin >> raw[i].x >> raw[i].y;
    sort(raw.begin(), raw.end());
    vector<Pt> pts;
    for (const auto &q : raw) {
        if (pts.empty() || fabs(q.x - pts.back().x) > EPS || fabs(q.y - pts.back().y) > EPS)
            pts.push_back(q);
    }
    n = (int)pts.size();
    vector<Pt> H;
    for (int i = 0; i < n; ++i) {
        while (H.size() >= 2 && cross(H[H.size() - 2], H.back(), pts[i]) <= EPS) H.pop_back();
        H.push_back(pts[i]);
    }
    int lower_sz = (int)H.size();
    for (int i = n - 2; i >= 0; --i) {
        while ((int)H.size() > lower_sz && cross(H[H.size() - 2], H.back(), pts[i]) <= EPS) H.pop_back();
        H.push_back(pts[i]);
    }
    H.pop_back();

    int m = (int)H.size();
    auto nxt = [&](int k) { return k + 1 == m ? 0 : k + 1; };
    double ansArea = 1e30;
    array<Pt, 4> rect;
    int r = 1, up = 1, l = 1;

    for (int i = 0; i < m; ++i) {
        int ni = nxt(i);
        Pt e = H[ni] - H[i];
        if (r == i) r = ni;
        if (up == i) up = ni;
        while (dot(e, H[nxt(r)] - H[i]) > dot(e, H[r] - H[i]) + EPS) r = nxt(r);
        while (cross(H[i], H[ni], H[nxt(up)]) > cross(H[i], H[ni], H[up]) + EPS) up = nxt(up);
        if (i == 0 || (l != i && (l - i + m) % m < (up - i + m) % m)) l = up;
        while (dot(e, H[nxt(l)] - H[i]) < dot(e, H[l] - H[i]) - EPS) l = nxt(l);

        double len = hypot(e.x, e.y);
        Pt u = {e.x / len, e.y / len};
        Pt v = {-u.y, u.x};
        double dr = dot(u, H[r] - H[i]);
        double dl = dot(u, H[l] - H[i]);
        double h = cross(u, H[up] - H[i]);
        double area = (dr - dl) * h;
        if (area < ansArea) {
            ansArea = area;
            rect[0] = H[i] + u * dr;
            rect[1] = rect[0] + v * h;
            rect[2] = H[i] + u * dl + v * h;
            rect[3] = H[i] + u * dl;
        }
    }

    int st = 0;
    for (int k = 1; k < 4; ++k) {
        if (rect[k].y < rect[st].y - 1e-8 ||
            (fabs(rect[k].y - rect[st].y) <= 1e-8 && rect[k].x < rect[st].x)) {
            st = k;
        }
    }
    cout << fixed << setprecision(5) << fix0(ansArea) << '\n';
    for (int k = 0; k < 4; ++k) {
        Pt c = rect[(st + k) % 4];
        cout << fix0(c.x) << ' ' << fix0(c.y) << '\n';
    }
    return 0;
}''',
    explain=[("if (i == 0 || (l != i && (l - i + m) % m < (up - i + m) % m)) l = up;", "确保左指针 l 始终从递减段 [up, i] 开始推进，杜绝在钝角顶点处卡死。"),
             ("fix0(v)", "当坐标在零附近带微小负误差时强制归 0.0，避免输出 -0.00000。")],
    pitfalls=["比较矩形起点纵坐标时必须带 1e-8 容差，避免本应相同的 y 值因浮点误差把更靠右的点选成起点。",
              "实数建凸包时输入可能含重复点，sort 后务必按 EPS 去重。"],
)

CH2 = CH(
    "[SCOI2007] 最大土地面积", "P4166", "提高+", "https://www.luogu.com.cn/problem/P4166",
    [P("平面上给出 n ≤ 2000 个点的实数坐标，从中选出 4 个点作为顶点组成面积最大的四边形，输出最大面积（保留 3 位小数）。")],
    sample="输入：\n5\n0.000 0.000\n1.000 2.000\n1.000 0.000\n0.000 1.000\n1.000 1.000\n\n输出：\n1.500",
    hint=["当凸包顶点数 m ≥ 4 时，最大四边形的四个顶点一定都在凸包上；若枚举一条对角线 (H[i], H[j])，两侧面积最大的三角形顶点如何随 j 单调推进？",
          "如果所有点建完凸包后恰好只有 m = 3 个顶点（其余点都在三角形内部），怎样 O(n) 算出最大凹四边形的面积？"],
    idea=["首先求出严格逆时针凸包 H[0..m-1]。若 m < 3 则最大面积为 0；若 m == 3，最大四边形为凹四边形，用大三角形面积减去内部某点与三角形三边构成的最小三角形面积即可 O(n) 特判。",
          "当 m ≥ 4 时，最优四边形的 4 个顶点必全在凸包上。枚举对角线起点 i（0 ≤ i < m），再令对角线终点 j 沿逆时针从 i + 2 推进到 i + m - 2；同时在对角线右侧区间 (i, j) 维护指针 a、在左侧区间 (j, i) 维护指针 b。",
          "固定 i 随着 j 逆时针移动时，使 ΔH[i]H[j]H[a] 与 ΔH[i]H[j]H[b] 面积最大的指针 a、b 均单调不回退，每个 i 耗时 O(m)，总复杂度 O(n log n + m²)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const double EPS = 1e-9;

struct Pt {
    double x, y;
    bool operator<(const Pt &o) const {
        if (fabs(x - o.x) > EPS) return x < o.x;
        return y < o.y;
    }
};

double cross(const Pt &o, const Pt &a, const Pt &b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<Pt> raw(n);
    for (int i = 0; i < n; ++i) cin >> raw[i].x >> raw[i].y;
    sort(raw.begin(), raw.end());
    vector<Pt> pts;
    for (const auto &q : raw) {
        if (pts.empty() || fabs(q.x - pts.back().x) > EPS || fabs(q.y - pts.back().y) > EPS)
            pts.push_back(q);
    }
    int k = (int)pts.size();
    vector<Pt> H;
    for (int i = 0; i < k; ++i) {
        while (H.size() >= 2 && cross(H[H.size() - 2], H.back(), pts[i]) <= EPS) H.pop_back();
        H.push_back(pts[i]);
    }
    int lower_sz = (int)H.size();
    for (int i = k - 2; i >= 0; --i) {
        while ((int)H.size() > lower_sz && cross(H[H.size() - 2], H.back(), pts[i]) <= EPS) H.pop_back();
        H.push_back(pts[i]);
    }
    if (!H.empty()) H.pop_back();

    int m = (int)H.size();
    double ans2 = 0.0;
    if (m == 3) {
        double tri2 = fabs(cross(H[0], H[1], H[2]));
        for (const auto &q : pts) {
            bool isVertex = false;
            for (int t = 0; t < 3; ++t)
                if (fabs(q.x - H[t].x) <= EPS && fabs(q.y - H[t].y) <= EPS) isVertex = true;
            if (isVertex) continue;
            double mn = min({fabs(cross(q, H[0], H[1])),
                             fabs(cross(q, H[1], H[2])),
                             fabs(cross(q, H[2], H[0]))});
            ans2 = max(ans2, tri2 - mn);
        }
    } else if (m >= 4) {
        auto nxt = [&](int idx) { return idx + 1 == m ? 0 : idx + 1; };
        for (int i = 0; i < m; ++i) {
            int a = nxt(i);
            int b = (i + 3) % m;
            for (int step = 2; step <= m - 2; ++step) {
                int j = (i + step) % m;
                if (b == j) b = nxt(j);
                while (nxt(a) != j && fabs(cross(H[i], H[j], H[nxt(a)])) >= fabs(cross(H[i], H[j], H[a])))
                    a = nxt(a);
                while (nxt(b) != i && fabs(cross(H[i], H[j], H[nxt(b)])) >= fabs(cross(H[i], H[j], H[b])))
                    b = nxt(b);
                ans2 = max(ans2, fabs(cross(H[i], H[j], H[a])) + fabs(cross(H[i], H[j], H[b])));
            }
        }
    }
    cout << fixed << setprecision(3) << ans2 / 2.0 << '\n';
    return 0;
}''',
    explain=[("while (nxt(a) != j && fabs(cross(...)) >= fabs(cross(...)))", "固定对角线起点 i 后，随着终点 j 逆时针移动，两侧最大面积顶点 a、b 单调推进且受 nxt(a) != j 与 nxt(b) != i 保护不会越界。"),
             ("if (m == 3) ... tri2 - mn", "若所有点被包含在 3 个凸包顶点构成的三角形内，任选一个内部点挖去最小边三角形即得最大凹四边形面积。")],
    pitfalls=["不要漏掉 m == 3 的退化凹四边形特判；当 n ≥ 4 且凸包恰好是三角形时，答案并非 0。",
              "外层枚举对角线 j 的推进过程中，如果 b 恰好停在 j 处，必须先将 b 推进到 nxt(j) 保证四顶点互不重合。"],
)

LESSONS = [LESSON(
    146, "旋转卡壳",
    "掌握严格凸包上的旋转卡壳单调性证明，以及单指针求凸包直径、三指针求最小矩形覆盖与双指针求最大四边形面积的完整实现。",
    75, ["旋转卡壳", "凸包直径", "最小矩形覆盖"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki：旋转卡壳", "《算法竞赛进阶指南》计算几何章节"],
)]
