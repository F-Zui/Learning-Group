# -*- coding: utf-8 -*-
"""第 12 节 · 经典排序算法全解：快排、归并、堆排与基数排序"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 0. 本节概述
SEC.append(P("竞赛中虽常用 <code>std::sort</code>，但拉开差距的题目考的是排序背后的<b>核心机制</b>：三路随机快排防退化与快速选择、归并排序顺手统计逆序对与 CDQ 分治、原地堆排序严格 O(1) 空间、256 进制基数排序绕开比较下界做到 O(n)。"))
SEC.append(P("本节按四个主题依次闭环：先建立比较模型下界与 8 种排序选型框架并落地三路快排（P1177），再依次攻克归并排序与逆序对（P1908）、原地堆排序（P1177）以及 256 进制 LSD 基数排序（P1271）。"))
SEC.append(Q("基于两两比较的排序下界是 Ω(n log n)；想要更快，必须利用值域或进制位信息（计数/基数排序）；想要在排序过程中顺带统计跨区间信息，必须手写归并分治。"))

# ==========================================================================
# 主题 1：比较排序下界、8 种排序选型与三路随机快排
# ==========================================================================
SEC.append(INTRO(
    "排序算法全景与三路快速排序骨架",
    what=[P("排序按信息来源分为<b>比较排序</b>（仅凭两两大小比较决定顺序，如快排、归并、堆排）和<b>非比较排序</b>（利用整数值域或进制位直接分桶，如计数、基数排序）。三路快排将区间划分为 <code>&lt; pivot</code>、<code>== pivot</code>、<code>&gt; pivot</code> 三段，彻底消除重复元素退化。")],
    can=[L([
        "依据数据规模、额外空间与稳定性要求，在 8 种经典排序中精准选型；",
        "理解 <code>std::sort</code>（Introsort：快排 + 深度过深切堆排 + 小区间切插入）的工程设计；",
        "用三路随机划分实现期望 O(n log n)、全相等数据 O(n) 的原地快速排序。",
    ])],
    frame=[
        T(["算法", "平均时间", "最坏时间", "额外空间", "稳定性", "核心适用场景"], [
            ["插入排序", "O(n^2)", "O(n^2)", "O(1)", "稳定", "n ≤ 32 小区间或基本有序数组"],
            ["冒泡 / 选择", "O(n^2)", "O(n^2)", "O(1)", "冒泡稳 / 选择不稳", "教学理解，竞赛基本不用"],
            ["希尔排序", "O(n^1.3)", "O(n^2)", "O(1)", "不稳定", "缩小增量插入，依赖步长序列"],
            ["快速排序（三路随机）", "O(n log n)", "O(n log n) 期望", "O(log n)", "不稳定", "常数极小，原地划分与第 k 小"],
            ["归并排序", "O(n log n)", "O(n log n)", "O(n)", "稳定", "稳定排序、逆序对、CDQ 分治"],
            ["堆排序", "O(n log n)", "O(n log n)", "O(1)", "不稳定", "严格 O(1) 空间 + 最坏 O(n log n)"],
            ["计数排序", "O(n + V)", "O(n + V)", "O(V)", "稳定", "值域 V ≤ 10^6 的整数排序"],
            ["基数排序（LSD）", "O(d(n + B))", "O(d(n + B))", "O(n + B)", "稳定", "大数据整数排序、后缀数组"],
        ]),
        C(r'''// 三路划分循环不变量：[l, lt-1] < pivot，[lt, i-1] == pivot，[gt+1, r] > pivot
int lt = l, i = l, gt = r;
while (i <= gt) {
    if (a[i] < pivot) swap(a[lt++], a[i++]);
    else if (a[i] > pivot) swap(a[i], a[gt--]);
    else ++i;
}''', "荷兰国旗三路划分骨架"),
    ],
    cover="覆盖：8 种经典排序全景表 / Introsort / 三路快排骨架",
    think=[
        ("堆排序和归并排序最坏都是 O(n log n)，为什么现实中快排平均更快？",
         "结论：缓存局部性（Cache Locality）和元素比较交换次数决定了常数差距。理由：快排是顺序扫描连续内存，极度友好 CPU 缓存行；堆排序每次下沉都在下标 i 与 2i 之间大跨度跳跃，缓存未命中率高；归并排序需要频繁在原数组与辅助数组之间整段搬运。常见错路：只看大 O 符号，误认为同阶算法跑起来一样快。"),
    ],
))

SEC.append(DERIVE(
    "比较排序为何无法突破 Ω(n log n)？如何破壁？",
    [P("快排、归并、堆排都停在 O(n log n)，为什么不存在 O(n) 的通用比较排序？而基数排序又凭什么做到 O(n)？")],
    [("决策树下界：比较排序的理论铁律",
      [P("n 个互异元素有 n! 种排列。任何仅靠两两比较决定分支的排序算法都对应一棵二叉树（决策树），叶子数至少为 n!。高度为 h 的二叉树最多有 2<sup>h</sup> 个叶子，故 2<sup>h</sup> ≥ n!，由斯特林近似得 h ≥ log<sub>2</sub>(n!) = Ω(n log n)。")],
      [P("验证：n = 3 时 3! = 6，2<sup>2</sup> = 4 &lt; 6 ≤ 8 = 2<sup>3</sup>，最坏至少需要 3 次比较。")]),
     ("破壁思路：改用值域下标映射跳出二叉树模型",
      [P("已知元素是范围有限的整数（如 0 ≤ a<sub>i</sub> &lt; 2<sup>32</sup>）时，直接把数值的 256 进制位当作桶下标，一次可分出 256 个分支而非 2 个，跳出比较决策树，复杂度降为 O(d · (n + B))。")],
      [P("验证：对 10<sup>6</sup> 个 32 位无符号整数做 256 进制基数排序，只需 d = 4 趟计数入桶，总操作约 4 × 10<sup>6</sup> 次，通常快于 <code>std::sort</code>。")])],
    [P("通用排序认准 <code>std::sort</code> / <code>std::stable_sort</code>；需防卡且省空间用三路随机快排或堆排；需统计跨区间信息用归并；海量整数排序选 256 进制基数排序。")],
    cover="覆盖：Ω(n log n) 决策树下界 / 非比较排序破壁原理",
    think=[
        ("为什么朴素二路快排在遇到「10 万个完全相同的数」时会退化成 O(n^2)？三路划分怎么解决？",
         "结论：若二路划分把等于基准值 pivot 的元素全分到同一侧，每次区间只缩小 1，递归深度退化为 n 导致 TLE。理由：全相等数组无论怎么随机选 pivot，值都完全一样；三路划分把区间分成 (&lt; pivot) / (== pivot) / (&gt; pivot) 三段，等于段直接就位不再递归，全相等数据直接退化成 O(n)。常见错路：只加了随机选基准，以为就能防住所有退化数据。"),
    ],
))

SEC.append(WALK(
    "随机化三路快速排序：把 O(n^2) 退化彻底堵死",
    [P('例题 · 【模板】排序 · <a href="https://www.luogu.com.cn/problem/P1177" target="_blank" rel="noopener">洛谷 P1177</a> <span class="badge diff">普及-</span> —— 将 N（1 ≤ N ≤ 10<sup>5</sup>）个正整数（≤ 10<sup>9</sup>）升序输出，含大量重复元素与有序卡常测试点。'),
     C("输入：\n5\n4 2 4 5 1\n\n输出：\n1 2 4 4 5", "样例")],
    [("① 随机选基准 + 三路划分",
      [P("用 <code>mt19937</code> 在 <code>[l, r]</code> 内等概率选 <code>pivot</code>，再用三指针 <code>lt / i / gt</code> 划分三段。"),
       C(r'''mt19937 rng(20261228);
int pivot = a[l + (int)(rng() % (r - l + 1))];
int lt = l, i = l, gt = r;
while (i <= gt) {
    if (a[i] < pivot) swap(a[lt++], a[i++]);
    else if (a[i] > pivot) swap(a[i], a[gt--]);
    else ++i;
}''', "随机基准与三路划分")],
      [P("不用 <code>rand()</code> 是因 Windows 下 <code>RAND_MAX</code> 仅 32767；<code>a[i] &gt; pivot</code> 交换后 <code>i</code> 不能自增，因为从右端 <code>gt</code> 换来的元素尚未检查，而从 <code>lt</code> 换来的一定等于 pivot。")]),
     ("② 完整程序（三路随机快排过 P1177）",
      [P("划分后只递归 <code>[l, lt - 1]</code> 与 <code>[gt + 1, r]</code>，等于段直接归位。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

mt19937 rng(20261228);

void quick_sort(vector<int>& a, int l, int r) {
    if (l >= r) return;
    int pivot = a[l + (int)(rng() % (r - l + 1))];
    int lt = l, i = l, gt = r;
    while (i <= gt) {
        if (a[i] < pivot) swap(a[lt++], a[i++]);
        else if (a[i] > pivot) swap(a[i], a[gt--]);
        else ++i;
    }
    quick_sort(a, l, lt - 1);
    quick_sort(a, gt + 1, r);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    quick_sort(a, 0, n - 1);
    for (int i = 0; i < n; ++i) {
        if (i) cout << ' ';
        cout << a[i];
    }
    cout << '\n';
    return 0;
}''', "完整代码（三路快排）")],
      [P("期望时间 O(n log n)，全相等数据退化为 O(n)，递归栈深期望 O(log n)。样例 <code>[4,2,4,5,1]</code> 选 4 划分得 <code>[2,1 | 4,4 | 5]</code>。")])],
    [P("竞赛用法：掌握三路划分后可顺势写出期望 O(n) 的快速选择（求第 k 小，只递归含目标位置的一侧）。坑点：绝不要把等于 pivot 的元素留在递归区间，也不要固定选端点。")],
    cover="覆盖：洛谷 P1177 / 三路随机化快速排序",
    tags=["模型：三路快排", "O(n log n) 期望", "坑：重复元素退化"],
    think=[
        ("三路划分中如果把 else if (a[i] > pivot) 分支错写成 swap(a[i++], a[gt--])，会出什么错？",
         "结论：会漏检从右端换到位置 i 的元素，导致排序结果完全错误（WA）。理由：位置 gt 的元素处于未扫描区间 [i, gt] 内，它可能小于 pivot 甚至大于 pivot；若直接让 i++ 跳过它，就会把小于或大于 pivot 的值永久遗留在中间的等于段里。常见错路：对称照抄左侧 swap(a[lt++], a[i++])。"),
    ],
))

# ==========================================================================
# 主题 2：归并排序与逆序对统计
# ==========================================================================
SEC.append(INTRO(
    "归并排序：稳定 O(n log n) 分治与跨区间统计",
    what=[P("自顶向下二分把数组拆成 ⌈log<sub>2</sub> n⌉ 层，自底向上用双指针合并相邻两个有序半区，相等时优先取左侧以保持原有相对次序（稳定排序）。")],
    can=[L([
        "最坏严格 O(n log n) 且完全稳定，代价是 O(n) 全局辅助数组；",
        "合并阶段 O(1) 顺手累加跨半区逆序对，无需离散化；也是二维偏序与 CDQ 分治的直接前身。",
    ])],
    frame=[
        C(r'''void merge_sort(int l, int r) {
    if (l >= r) return;
    int mid = l + ((r - l) >> 1);
    merge_sort(l, mid); merge_sort(mid + 1, r);
    // 双指针合并 [l, mid] 与 [mid+1, r] 到全局 tmp[l..r]，再写回 a[l..r]
}''', "归并分治最小骨架"),
        DIAG("btree", cap="归并排序分治树：数组 [5, 2, 8, 1, 7, 3, 6, 4] 的拆分与归并",
             root={
                 "t": "[5, 2, 8, 1, 7, 3, 6, 4]",
                 "kids": [
                     {"t": "[5, 2, 8, 1]", "kids": [
                         {"t": "[5, 2]", "kids": [{"t": "5"}, {"t": "2"}]},
                         {"t": "[8, 1]", "kids": [{"t": "8"}, {"t": "1"}]},
                     ]},
                     {"t": "[7, 3, 6, 4]", "kids": [
                         {"t": "[7, 3]", "kids": [{"t": "7"}, {"t": "3"}]},
                         {"t": "[6, 4]", "kids": [{"t": "6"}, {"t": "4"}]},
                     ]},
                 ],
             },
             gap=24, row_h=82,
             note="自顶向下二分拆成 log2(n) 层，每层自底向上双指针合并总耗时 O(n)，总时间严格 O(n log n)。"),
    ],
    cover="覆盖：归并分治树 / 稳定性 / 全局辅助数组",
))

SEC.append(WALK(
    "用法 · 归并排序与逆序对统计（稳定 O(n log n)）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1908" target="_blank" rel="noopener">洛谷 P1908 逆序对</a> <span class="badge diff">普及/提高-</span> —— 求长为 n ≤ 5×10<sup>5</sup> 的整数序列（a<sub>i</sub> ≤ 10<sup>9</sup>）中满足 i &lt; j 且 a<sub>i</sub> &gt; a<sub>j</sub> 的逆序对总数。'),
     C("输入：\n6\n5 4 2 6 3 1\n\n输出：\n11", "样例")],
    [("① 双指针合并与跨半区逆序对累加",
      [P("左右半区各自有序：若 <code>a[i] ≤ a[j]</code> 取左半；若 <code>a[i] &gt; a[j]</code>，则左半 <code>[i, mid]</code> 共 <code>mid - i + 1</code> 个数均严格大于 <code>a[j]</code>，一次性计入 <code>ans</code>。"),
       C(r'''int i = l, j = mid + 1, k = l;
while (i <= mid && j <= r) {
    if (a[i] <= a[j]) tmp[k++] = a[i++];
    else {
        ans += (mid - i + 1);
        tmp[k++] = a[j++];
    }
}
while (i <= mid) tmp[k++] = a[i++];
while (j <= r) tmp[k++] = a[j++];
for (int p = l; p <= r; ++p) a[p] = tmp[p];''', "合并、统计与复用 tmp 写回")],
      [P("相等时必须写 <code>a[i] &lt;= a[j]</code> 取左半，既保证稳定又不把相等元素算成逆序对；外层一次申请全局 <code>tmp</code> 避免递归内反复堆分配。")]),
     ("② 完整程序（P1908）",
      [P("逆序对上限 n(n-1)/2 ≈ 1.25×10<sup>11</sup>，计数器 <code>ans</code> 必须用 <code>long long</code>。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

long long ans = 0;
vector<int> a, tmp;

void merge_sort(int l, int r) {
    if (l >= r) return;
    int mid = l + ((r - l) >> 1);
    merge_sort(l, mid);
    merge_sort(mid + 1, r);
    int i = l, j = mid + 1, k = l;
    while (i <= mid && j <= r) {
        if (a[i] <= a[j]) tmp[k++] = a[i++];
        else {
            ans += (mid - i + 1);
            tmp[k++] = a[j++];
        }
    }
    while (i <= mid) tmp[k++] = a[i++];
    while (j <= r) tmp[k++] = a[j++];
    for (int p = l; p <= r; ++p) a[p] = tmp[p];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    a.resize(n);
    tmp.resize(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    merge_sort(0, n - 1);
    cout << ans << '\n';
    return 0;
}''', "完整代码（P1908）")],
      [P("严格 O(n log n) 时间、O(n) 空间。样例 <code>[5,4,2,6,3,1]</code> 左右各 3 对，合并贡献 3+2 对，共 11 对。")])],
    [P("竞赛用法：归并分治不仅求逆序对，还是二维偏序与 CDQ 分治的直接前身。坑点：<code>ans</code> 开 <code>int</code> 必爆；比较漏等号会误计相等对。")],
    cover="覆盖：归并排序 / 稳定性 / 逆序对 / 洛谷 P1908",
    tags=["模型：归并分治", "O(n log n) 稳定", "坑：ans 需 long long"],
    think=[
        ("如果把归并条件改成 if (a[i] < a[j]) 优先取右半，除了稳定性被破坏，逆序对计数会错在哪？",
         "结论：会把所有相等元素对 a[i] == a[j] 错误地计入逆序对，导致答案偏大 WA。理由：当 a[i] == a[j] 时代码会走进 else 分支，累加 mid - i + 1，不仅多算了 a[i] 本身与 a[j] 这一对，还把左半后面所有等于 a[j] 的元素都误算进去了。常见错路：只记得严格大于才是逆序对，却在 if 条件里少写了一个等号。"),
    ],
))

# ==========================================================================
# 主题 3：原地堆排序
# ==========================================================================
SEC.append(INTRO(
    "原地堆排序：O(1) 额外空间的严格 O(n log n) 排序",
    what=[P("用 0-based 数组表示完全二叉树构建大根堆：先从最后一个非叶节点自底向上线性建堆，再反复将堆顶最大值交换到数组末尾并缩小堆边界下沉修复。")],
    can=[L([
        "最坏严格 O(n log n) 不退化，且零递归栈深、严格 O(1) 额外空间；",
        "是 <code>std::sort</code>（Introsort）防退化的兜底算法，也是手写二叉堆的基本功。",
    ])],
    frame=[
        T(["0-based 完全二叉树关系", "下标公式"], [
            ["节点 u 的左孩子", "<code>2 * u + 1</code>"],
            ["节点 u 的右孩子", "<code>2 * u + 2</code>"],
            ["最后一个非叶子节点", "<code>n / 2 - 1</code>（从它倒序到 0 执行下沉）"],
        ]),
        C(r'''for (int i = n / 2 - 1; i >= 0; --i) sift_down(a, n, i); // Floyd 线性建堆 O(n)
for (int end = n - 1; end > 0; --end) {
    swap(a[0], a[end]);                                    // 最大值归位到尾部
    sift_down(a, end, 0);                                  // 堆边界缩至 end
}''', "原地堆排序骨架"),
    ],
    cover="覆盖：0-based 完全二叉树 / 大根堆 / Floyd 线性建堆",
))

SEC.append(WALK(
    "用法 · 堆排序（原地 O(1) 额外空间 + 严格 O(n log n)）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1177" target="_blank" rel="noopener">洛谷 P1177 【模板】排序</a> <span class="badge diff">普及-</span> —— 同题的原地 O(1) 额外空间堆排序实现，最坏时间严格 O(n log n)。'),
     C("输入：\n5\n4 2 4 5 1\n\n输出：\n1 2 4 4 5", "样例")],
    [("① 大根堆下沉 sift_down",
      [P("每次挑选 <code>u</code> 与其左右孩子中的最大值；若孩子更大则交换并继续向下调整。"),
       C(r'''void sift_down(vector<int>& a, int n, int u) {
    while (true) {
        int l = u * 2 + 1, r = l + 1, mx = u;
        if (l < n && a[l] > a[mx]) mx = l;
        if (r < n && a[r] > a[mx]) mx = r;
        if (mx == u) break;
        swap(a[u], a[mx]);
        u = mx;
    }
}''', "大根堆下沉")],
      [P("升序排序建大根堆而非小根堆，才能把最大值直接换到数组末尾 <code>a[end]</code> 就位，不占额外数组。")]),
     ("② 完整程序（原地堆排序）",
      [P("先自底向上 O(n) 建堆，再循环换顶并传入缩小的堆界 <code>end</code>。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

void sift_down(vector<int>& a, int n, int u) {
    while (true) {
        int l = u * 2 + 1, r = l + 1, mx = u;
        if (l < n && a[l] > a[mx]) mx = l;
        if (r < n && a[r] > a[mx]) mx = r;
        if (mx == u) break;
        swap(a[u], a[mx]);
        u = mx;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    for (int i = n / 2 - 1; i >= 0; --i) sift_down(a, n, i);
    for (int end = n - 1; end > 0; --end) {
        swap(a[0], a[end]);
        sift_down(a, end, 0);
    }
    for (int i = 0; i < n; ++i) {
        if (i) cout << ' ';
        cout << a[i];
    }
    cout << '\n';
    return 0;
}''', "完整代码（原地堆排序）")],
      [P("<code>sift_down</code> 第二参数必须传 <code>end</code> 而非 <code>n</code>，否则会把已排好的尾部重新搅乱。总时间严格 O(n log n)，额外空间 O(1)。")])],
    [P("竞赛用法：内存极度受限且要求绝不退化时的首选；坑点是 0-based 与 1-based 父子下标公式切勿混写。")],
    cover="覆盖：原地堆排序 / Floyd 线性建堆 / 洛谷 P1177",
    tags=["模型：大根堆原地排序", "O(n log n) / O(1)空间", "坑：0/1下标混用"],
))

# ==========================================================================
# 主题 4：计数排序与 256 进制 LSD 基数排序
# ==========================================================================
SEC.append(INTRO(
    "计数排序与 256 进制 LSD 基数排序：O(n) 线性排序",
    what=[P("小值域整数可直接按值计数入桶；对 32 位大整数，拆成 4 段 8 位（0..255），从低位到高位做 4 趟稳定的计数排序（LSD 基数排序），每趟靠前缀和定位、倒序写入保持低位顺序。")],
    can=[L([
        "突破比较排序 Ω(n log n) 下界，以 O(4 · (n + 256)) = O(n) 线性时间排序百万级整数；",
        "位运算 <code>(x &gt;&gt; shift) &amp; 255</code> 替代取模，256 桶仅占 1 KB 常驻 L1 缓存；有符号数首尾各异或一次 <code>0x80000000u</code> 即可兼容。",
    ])],
    frame=[
        C(r'''int cnt[256] = {0};
for (unsigned int x : a) ++cnt[(x >> shift) & 255];
for (int i = 1; i < 256; ++i) cnt[i] += cnt[i - 1];
for (int i = n - 1; i >= 0; --i)
    tmp[--cnt[(a[i] >> shift) & 255]] = a[i];   // 必须倒序写入保持稳定
a.swap(tmp);''', "单趟 256 进制稳定入桶骨架"),
        DIAG("compare", cap="四种核心手写排序选型对比",
             left=("快排 / 堆排（不稳定、省空间）", [
                 "三路随机快排：常数最小，平均 O(n log n)，递归栈 O(log n)",
                 "原地堆排序：最坏严格 O(n log n)，额外空间严格 O(1)",
                 "二者均为不稳定排序，相等元素相对次序可能改变",
             ]),
             right=("归并 / 基数（稳定、可拓展）", [
                 "归并排序：严格 O(n log n)，顺带统计逆序对与 CDQ 分治",
                 "256 进制基数排序：O(n) 线性时间，适合百万级整数排序",
                 "二者均为稳定排序，代价是需要 O(n) 额外辅助数组",
             ])),
    ],
    cover="覆盖：256 进制 LSD 基数排序 / 四种排序选型对比",
))

SEC.append(WALK(
    "用法 · 计数排序与 256 进制基数排序（线性突破 O(n log n)）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1271" target="_blank" rel="noopener">洛谷 P1271 【深基9.例1】选举学生会</a> <span class="badge diff">普及-</span> —— 对最多 m ≤ 2×10<sup>6</sup> 张选票（编号 1..n）在线性时间升序输出；本卡给出通用 256 进制基数排序，10<sup>9</sup> 值域同样 O(n) 通过。'),
     C("输入：\n5 10\n2 5 2 2 5 2 2 2 1 2\n\n输出：\n1 2 2 2 2 2 2 2 5 5", "样例")],
    [("① 单趟计数前缀和与倒序稳定写入",
      [P("统计 256 个桶频次并求前缀和得到每桶右边界，再<b>倒序遍历原数组</b>填入 <code>tmp</code>，最后交换指针。"),
       C(r'''int cnt[256] = {0};
for (unsigned int x : a) ++cnt[(x >> shift) & 255];
for (int i = 1; i < 256; ++i) cnt[i] += cnt[i - 1];
for (int i = n - 1; i >= 0; --i) {
    unsigned int key = (a[i] >> shift) & 255;
    tmp[--cnt[key]] = a[i];
}
a.swap(tmp);''', "单趟 LSD 计数入桶"),
       DIAG("flow", cap="256 进制 LSD 基数排序执行流程", items=[
           "设定 shift = 0（处理第 0~7 位），准备辅助数组 tmp[n]",
           {"c": "++cnt[(x >> shift) & 255];", "t": "统计 256 个桶各自的元素个数"},
           {"c": "cnt[i] += cnt[i - 1];", "t": "做前缀和，cnt[k] 变为桶 k 末尾的下一位置"},
           {"c": "tmp[--cnt[key]] = a[i];", "t": "从后往前稳定填入 tmp，并交换 a 与 tmp"},
           {"q": "shift 到达 32？", "yes": "4 趟全部完成，a 已有序", "no": "shift += 8，继续处理更高 8 位"},
       ])],
      [P("前缀和指向桶尾，倒序遍历才能把原数组靠后的元素留在桶尾，严格保持低位已排好的相对顺序。")]),
     ("② 完整程序（P1271 通用基数排序）",
      [P("固定 4 趟 8 位切分即可排完 32 位无符号整数，零比较线性通过。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

void radix_sort(vector<unsigned int>& a) {
    int n = (int)a.size();
    vector<unsigned int> tmp(n);
    for (int shift = 0; shift < 32; shift += 8) {
        int cnt[256] = {0};
        for (unsigned int x : a) ++cnt[(x >> shift) & 255];
        for (int i = 1; i < 256; ++i) cnt[i] += cnt[i - 1];
        for (int i = n - 1; i >= 0; --i) {
            unsigned int key = (a[i] >> shift) & 255;
            tmp[--cnt[key]] = a[i];
        }
        a.swap(tmp);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<unsigned int> a(m);
    for (int i = 0; i < m; ++i) cin >> a[i];
    radix_sort(a);
    for (int i = 0; i < m; ++i) {
        if (i) cout << ' ';
        cout << a[i];
    }
    cout << '\n';
    return 0;
}''', "完整代码（P1271 基数排序）")],
      [P("时间 O(4 · (m + 256)) = O(m)，空间 O(m)。200 万数据实测显著快于 O(m log m) 比较排序。")])],
    [P("竞赛用法：n 达 10<sup>6</sup> ~ 5×10<sup>6</sup> 且排序为瓶颈（如后缀数组倍增、海量整数排序）时的利器。坑点：内层写入忘了倒序会破坏稳定性；含负数须先异或 <code>0x80000000u</code> 翻转符号位。")],
    cover="覆盖：计数排序 / 256 进制 LSD 基数排序 / 洛谷 P1271",
    tags=["模型：LSD 基数排序", "O(n) 线性", "坑：必须倒序保持稳定"],
    think=[
        ("如果基数排序里某趟计数入桶不小心写成了正序遍历 for (int i = 0; i < n; ++i)，为什么排序结果会错？",
         "结论：低位已经排好的顺序会被整段反转，最终输出彻底乱序（WA）。理由：前缀和 cnt[key] 是从桶尾往前填的，正序遍历会把原数组里排在前面（低位更小）的数填到桶尾（更大的下标），把低位更大的数填到桶头，破坏了 LSD 基数排序赖以成立的稳定性归纳假设。常见错路：只核对了桶大小对不对，忘了验证同桶内的前后相对顺序。"),
    ],
))

# ==========================================================================
# 收尾：易错 / 复现 / 数学 / 自测 / 挑战
# ==========================================================================
SEC.append(WARN("手写排序最容易犯的 4 个错", [
    "<b>错 1（快排只随机不三路）：</b>在全相等或少量不同值的测试点上，二路快排即使随机选基准仍会退化成 O(n<sup>2</sup>) TLE。",
    "<b>错 2（归并把 <code>&lt;=</code> 写成 <code>&lt;</code>）：</b>既破坏稳定性，又会把相等元素算进逆序对，造成 WA。",
    "<b>错 3（逆序对计数器用 <code>int</code>）：</b>当 n = 5 × 10<sup>5</sup> 时逆序对最多约 1.25 × 10<sup>11</sup>，远超 <code>int</code> 上限 2.14 × 10<sup>9</sup>。",
    "<b>错 4（基数排序有符号负数直接右移）：</b>负数的二进制补码符号位为 1，直接当无符号排会把负数全排到正数后面；必须先异或 <code>0x80000000u</code> 翻转符号位，排完再异或还原。",
]))

SEC.append(REPRO(
    "分别默写三路快排、归并排序、原地堆排序与 256 进制基数排序，用同一组随机数据（n = 200000，含全相等、正序、逆序、随机四类）对比四者耗时并与 <code>std::sort</code> 核对输出完全一致。",
    "把归并排序中的 <code>a[i] &lt;= a[j]</code> 改成 <code>a[i] &lt; a[j]</code>，在样例 <code>[2, 2, 1]</code> 上观察逆序对结果如何从 2 错变成 3。",
))

M = MATH("Floyd 线性建堆 O(n) 证明与基数排序轮数权衡", [
    P("为什么堆排序中自底向上建堆只需 O(n) 而不是 O(n log n)？在一棵有 n 个节点的完全二叉树里，高度为 h（从叶往上数，叶高度为 0）的节点最多有 ⌈n / 2<sup>h+1</sup>⌉ 个，每个节点最多下沉 h 层。因此总交换次数上界为 ∑<sub>h=1..⌊log n⌋</sub> h · (n / 2<sup>h+1</sup>) &lt; (n / 2) · ∑<sub>h=1..∞</sub> h / 2<sup>h</sup> = (n / 2) · 2 = n，严格线性 O(n)。"),
    P("对于基数排序，设键总比特数为 W（如 32 位），每趟处理 b 位，则桶数 B = 2<sup>b</sup>，趟数 d = ⌈W / b⌉，总操作量约 d · (n + 2<sup>b</sup>)。取 b = 8（B = 256）时仅需 4 趟且计数数组仅 1 KB；若 n ≥ 10<sup>6</sup>，取 b = 11 或 b = 16（2 趟，桶占 256 KB）甚至还能进一步压低趟数。"),
])

CHECK = [
    "能用决策树叶子数 ≥ n! 解释为什么任何比较排序都无法突破 Ω(n log n)。",
    "能独立写出防卡的三路随机快排、稳定归并排序（带逆序对）、原地堆排序与 256 进制基数排序。",
    "能根据题目规模、内存限制与稳定性需求，在 8 种经典排序中做出准确选型。",
]

CH1 = CH(
    "帮贡排序", "P1786", "普及-", "https://www.luogu.com.cn/problem/P1786",
    [P("帮派中有 n（3 ≤ n ≤ 110）人，每人有姓名、原职位、帮贡、等级四个信息。职位从高到低依次为：帮主（1 人）、副帮主（2 人）、护法（2 人）、长老（4 人）、堂主（7 人）、精英（25 人）、帮众（不限）。"),
     P("先固定帮主和副帮主（输入的前 3 人）职位不变，将剩余所有人按<b>帮贡降序、输入顺序升序</b>排序并依次分配护法、长老、堂主、精英、帮众新职位；随后将全体成员按<b>新职位从高到低、等级降序、输入顺序升序</b>排序，输出每人的姓名、新职位与等级。")],
    sample="输入：\n9\nDrangonflyKang BangZhu 100000 66\nRenZaiJiangHu FuBangZhu 80000 60\nabsi2011 FuBangZhu 90000 60\nBingQiLingDeYanLei HuFa 89000 58\nLcey HuFa 30000 49\nBangYou3 ZhangLao 1000 1\nBangYou1 TangZhu 100 40\nBangYou2 JingYing 40000 10\nBangYou4 BangZhong 400 1\n\n输出：\nDrangonflyKang BangZhu 66\nRenZaiJiangHu FuBangZhu 60\nabsi2011 FuBangZhu 60\nBingQiLingDeYanLei HuFa 58\nBangYou2 HuFa 10\nLcey ZhangLao 49\nBangYou1 ZhangLao 40\nBangYou3 ZhangLao 1\nBangYou4 ZhangLao 1",
    hint=[
        "保留每个人的原始输入下标 id，作为两轮排序最后的兜底关键字，这样无论用 sort 还是 stable_sort 都绝对满足题目要求的稳定性。",
        "只有下标 3..n-1 的成员参与第一轮帮贡排序和职位重分配，下标 0..2（1 帮主 + 2 副帮主）的职位固定不变，但全体 0..n-1 都要参与第二轮排序。",
    ],
    idea=[
        "为每个成员记录 name, job, bg(帮贡), lv(等级), id(输入序号)，并为职位编写优先级映射函数 rank_of(job)。",
        "第一轮只对 [3, n) 排序：帮贡降序，若相等则 id 升序；随后按排名 0..1 赋 HuFa、2..5 赋 ZhangLao、6..12 赋 TangZhu、13..37 赋 JingYing、38+ 赋 BangZhong。",
        "第二轮对全体 [0, n) 排序：rank_of(job) 升序，其次等级 lv 降序，最后 id 升序。时间 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Member {
    string name, job;
    long long bg;
    int lv, id;
};

int job_rank(const string& s) {
    if (s == "BangZhu") return 0;
    if (s == "FuBangZhu") return 1;
    if (s == "HuFa") return 2;
    if (s == "ZhangLao") return 3;
    if (s == "TangZhu") return 4;
    if (s == "JingYing") return 5;
    return 6;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<Member> a(n);
    for (int i = 0; i < n; ++i) {
        cin >> a[i].name >> a[i].job >> a[i].bg >> a[i].lv;
        a[i].id = i;
    }
    if (n > 3) {
        sort(a.begin() + 3, a.end(), [](const Member& x, const Member& y) {
            if (x.bg != y.bg) return x.bg > y.bg;
            return x.id < y.id;
        });
        for (int i = 3; i < n; ++i) {
            int k = i - 3;
            if (k < 2) a[i].job = "HuFa";
            else if (k < 6) a[i].job = "ZhangLao";
            else if (k < 13) a[i].job = "TangZhu";
            else if (k < 38) a[i].job = "JingYing";
            else a[i].job = "BangZhong";
        }
    }
    sort(a.begin(), a.end(), [](const Member& x, const Member& y) {
        int rx = job_rank(x.job), ry = job_rank(y.job);
        if (rx != ry) return rx < ry;
        if (x.lv != y.lv) return x.lv > y.lv;
        return x.id < y.id;
    });
    for (const auto& m : a) {
        cout << m.name << ' ' << m.job << ' ' << m.lv << '\n';
    }
    return 0;
}''',
    explain=[
        ("a.begin() + 3, a.end()", "跳过前 3 位（1 名帮主 + 2 名副帮主），只对余下成员按帮贡重排"),
        ("k < 2 / 6 / 13 / 38", "对应护法 2 人、长老 4 人、堂主 7 人、精英 25 人的前缀累计名额"),
        ("return x.id < y.id", "显式加入原始序号作为末级关键字，彻底杜绝不稳定排序带来的次序漂移"),
    ],
    pitfalls=[
        "忘记两轮排序中「同分按输入顺序」都指最原始的输入顺序 id，而不是第一轮排完后的新位置。",
        "误把两位副帮主也放进第一轮排序，或者忘记第二轮里两位副帮主之间仍需按等级与原始序号排序。",
    ],
)

CH2 = CH(
    "[NOIP 2015 普及组] 推销员", "P2672", "普及/提高-", "https://www.luogu.com.cn/problem/P2672",
    [P("一条单向街道入口在 0 处，沿途有 N（1 ≤ N ≤ 10<sup>5</sup>）户人家，第 i 户距入口距离为 S<sub>i</sub>（单调不降），向其推销的疲劳值为 A<sub>i</sub>。往返走动每单位距离消耗 2 点疲劳（去 1 回 1，即若最远走到 S<sub>max</sub>，走路总疲劳为 2 S<sub>max</sub>）。"),
     P("对于每个 X = 1, 2, …, N，求出恰好向 X 户人家推销能获得的最大总疲劳值。")],
    sample="输入：\n5\n1 2 2 4 5\n5 4 3 4 1\n\n输出：\n12\n17\n21\n24\n27",
    hint=[
        "总疲劳 = 选中的 X 个 A_i 之和 + 2 × max(选中住户的 S_i)。按推销疲劳 A_i 从大到小排序后，前 X 户已经拿到了最大的推销疲劳和。",
        "想要比「直接选 A_i 最大的前 X 户」更优，唯一可能的方式是放弃其中 1 户（最优当然是放弃第 X 户），改选第 X+1..N 户中某个 2S_j + A_j 最大的更远住户。",
    ],
    idea=[
        "将所有住户按 A_i 降序排序（下标 1..N）。预处理三个数组：",
        "1. 前缀推销疲劳和 preA[i] = ∑_{k=1..i} A_k；",
        "2. 前缀最大距离 preMaxS[i] = max_{k=1..i} S_k；",
        "3. 后缀最大综合贡献 sufMax[i] = max_{k=i..N} (2 S_k + A_k)。",
        "对每个 X，答案必为以下两种方案的较大值：直接选前 X 户 preA[X] + 2·preMaxS[X]，或选前 X-1 户再从 X..N 中挑最远综合贡献最大的 1 户 preA[X-1] + sufMax[X]。时间 O(N log N)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Home {
    long long s, a;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<Home> h(n + 1);
    for (int i = 1; i <= n; ++i) cin >> h[i].s;
    for (int i = 1; i <= n; ++i) cin >> h[i].a;
    sort(h.begin() + 1, h.end(), [](const Home& x, const Home& y) {
        return x.a > y.a;
    });
    vector<long long> preA(n + 1, 0), preS(n + 1, 0), suf(n + 2, 0);
    for (int i = 1; i <= n; ++i) {
        preA[i] = preA[i - 1] + h[i].a;
        preS[i] = max(preS[i - 1], h[i].s);
    }
    for (int i = n; i >= 1; --i) {
        suf[i] = max(suf[i + 1], 2 * h[i].s + h[i].a);
    }
    for (int x = 1; x <= n; ++x) {
        long long ans1 = preA[x] + 2 * preS[x];
        long long ans2 = preA[x - 1] + suf[x];
        cout << max(ans1, ans2) << '\n';
    }
    return 0;
}''',
    explain=[
        ("sort(..., x.a > y.a)", "按推销疲劳值降序排列，使任意前 X 项拥有最大推销疲劳和"),
        ("suf[i] = max(suf[i + 1], 2 * h[i].s + h[i].a)", "计算在后缀 [i, n] 中选一户当最远点能带来的最大总增量"),
        ("max(preA[x] + 2 * preS[x], preA[x - 1] + suf[x])", "最多只需替换 1 户即可把最远距离拉满，其余 X-1 户必取 A 最大的前 X-1 户"),
    ],
    pitfalls=[
        "以为需要换掉超过 1 户才能达到最优：其实确定最远住户后，其余 X-1 户不影响走路疲劳，必贪心取 A 最大的 X-1 户，因此替换不会超过 1 户。",
        "疲劳值累加可能超过 int，必须全程使用 long long。",
    ],
)

LESSONS = [LESSON(
    12, "经典排序算法全解：快排、归并、堆排与基数排序",
    "从决策树 Ω(n log n) 下界出发，全面掌握三路随机快排、归并排序与逆序对、原地堆排序及 256 进制基数排序。",
    70, ["快排", "归并排序", "堆排序", "基数排序"], "普及/提高-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 排序简介", "《算法导论》第 6–8 章（堆排序、快速排序与线性时间排序）"],
)]
