# -*- coding: utf-8 -*-
"""第 111 节 · 分治与 CDQ 思想"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("上一节（回顾九）末尾给过一段归并排序求逆序对，它正是分治的原型：把区间砍成两半，答案 = 左半 + 右半 + <b>跨中点</b>的贡献。"
             "本节按三个主题层层推进：先用分治骨架 + 双指针归并解决二维偏序（逆序对 P1908），再引入树状数组将同一骨架升维到 CDQ 三维偏序（P3810），"
             "最后展示这套分治架子的两项延伸——整体二分与 CDQ 优化 DP。"))

SEC.append(Q("分治能成立只有一条理由：<b>每个答案对恰好在一个合并点被数一次</b>。"
             "想不清这一点，写出来必然重复计数或者漏算。"))

# ================================================================ 主题一：分治骨架与归并计数
SEC.append(INTRO(
    "分治骨架与双指针归并：拆半、递归、线性合并",
    what=[
        P("分治把闭区间 <code>[l, r]</code> 从中点 <code>mid = (l + r) &gt;&gt; 1</code> 切成左右两半，递归算完各自内部答案后，只在合并阶段统计<b>跨中点</b>的贡献。"),
        P("动手前必须先回答三问：<b>①</b> 怎么切（两半规模尽量相等）；<b>②</b> 递归结束后两半各处于什么状态（各自升序）；<b>③</b> 合并时如何 O(n) 或 O(n log n) 算完跨中点贡献。"),
    ],
    can=[
        L([
            "O(n log n) 完成归并排序与逆序对 / 二维偏序批量计数，空间 O(n)；",
            "只依赖元素两两比较，<b>省掉离散化</b>，值域到 10<sup>9</sup> 照样处理；",
            "同一骨架替换合并段后，可直接升级为 CDQ 三维偏序（O(n log n log k)）。",
        ]),
    ],
    frame=[
        C("void solve(int l, int r) {\n"
          "    if (l >= r) return;            // 闭区间长度 <= 1 天然有序\n"
          "    int mid = (l + r) >> 1;\n"
          "    solve(l, mid);\n"
          "    solve(mid + 1, r);\n"
          "    /* 双指针合并 [l..mid] 与 [mid+1..r]，统计跨中点贡献并抄回 a[l..r] */\n"
          "}", "分治最小骨架"),
        T(["步骤 / 关键语句", "归并排序 / 逆序对", "CDQ 三维偏序"], [
            ["闭区间与出口", "<code>if (l &gt;= r) return;</code>，左 [l, mid] 右 [mid+1, r]，层数 log₂n ≈ 19 不爆栈", "同左，先按 a 排序再按位置切"],
            ["递归顺序", "先递归两半使各自升序，再做线性合并", "先递归两半使各自按 b 升序，再合并"],
            ["合并指针与写回", "读指针 <code>i=l, j=mid+1</code>、写指针 <code>k=l</code> 写 <code>tmp</code>，相等取左 <code>a[i]&lt;=a[j]</code>，末了抄回 <code>a[l..r]</code>", "按 b 归并，左半进树状数组、右半查 c，用完撤销并写回"],
            ["跨中点贡献", "取右段时 <code>ans += mid - i + 1</code>（O(n log n)）", "左半 (b, c) 都不超过右半（O(n log n log k)）"],
        ]),
        DIAG("btree", cap="solve(1, 8) 的切分形状：每个框里就是这一段管的下标，每一层的区间总长都还是 8", root={
            "t": "[1, 8]  mid = 4", "cells": ["1", "2", "3", "4", "5", "6", "7", "8"], "kids": [
                {"t": "[1, 4]  mid = 2", "cells": ["1", "2", "3", "4"], "kids": [
                    {"t": "[1, 2]  mid = 1", "cells": ["1", "2"], "kids": [
                        {"t": "[1, 1]", "cells": ["1"]}, {"t": "[2, 2]", "cells": ["2"]}]},
                    {"t": "[3, 4]  mid = 3", "cells": ["3", "4"], "kids": [
                        {"t": "[3, 3]", "cells": ["3"]}, {"t": "[4, 4]", "cells": ["4"]}]}]},
                {"t": "[5, 8]  mid = 6", "cells": ["5", "6", "7", "8"], "kids": [
                    {"t": "[5, 6]  mid = 5", "cells": ["5", "6"], "kids": [
                        {"t": "[5, 5]", "cells": ["5"]}, {"t": "[6, 6]", "cells": ["6"]}]},
                    {"t": "[7, 8]  mid = 7", "cells": ["7", "8"], "kids": [
                        {"t": "[7, 7]", "cells": ["7"]}, {"t": "[8, 8]", "cells": ["8"]}]}]}]},
            note="8 个元素切 3 层；第 i 层有 2^i 段、每段长 8/2^i，乘起来每层工作量都是 8。"
                 "这就是 O(n log n) 的来历：层数 log n，每层 O(n)。最底下一层的框只剩一个下标（长度 1），"
                 "就是 l >= r 直接返回的出口。"),
        DIAG("array", cap="双指针归并两段有序数据：谁小先取谁，取走的那一侧才前移",
             cells=["1", "4", "7", "2", "5", "8", "9", "9"], hl=[0, 1, 2],
             marks={0: "i", 3: "j"},
             note="左段 a[1..3] = 1 4 7，右段 a[4..8] = 2 5 8 9 9。比较 a[i] 与 a[j]：1 < 2 取 1、i 右移；"
                  "再比 4 与 2 取 2、j 右移……结果写进 tmp 得 1 2 4 5 7 8 9 9，"
                  "整个 while 最多走 8 步。相等时取左边，才保证稳定、也才让相等的一对不算逆序。"),
    ],
    cover="覆盖：分治骨架 / 双指针归并 / 递归层数",
))

SEC.append(DERIVE(
    "为何只数跨中点就不重不漏，以及等号为何决定稳定性",
    [P("数 5×10<sup>5</sup> 个数的逆序对，暴力枚举 C(n, 2) ≈ 1.25×10<sup>11</sup> 次必然 TLE；若每层合并重新排序，代价退化为 O(n log² n)。"
       "怎么让每一对<b>只被算一次</b>，且每层合并压到线性 O(区间长度)？")],
    [("第一步：最低公共层唯一 —— 跨中点计数不重不漏",
      [P("若 (i, j) 同在某半内部，递归到那一层时已数过；若 (i, j) 被中点分开，它只可能在这一层被数到——更外层的合并只管跨自己中点的对，绝不会再碰到它。"
         "每一对在递归树上有唯一的最低公共层，因此合起来恰好覆盖全部 C(n, 2) 对。"),
       P("切分完成后，每层区间总长之和恒为 n，递归层数 log₂n；只要每层合并是 O(区间长度)，总时间就是 O(n log n)。")],
      [P("验证：8 个元素切 3 层，每层总长均为 8；递归函数切勿按值传大 vector，否则每个元素被复制 log n 次，常数直接翻倍。")]),
     ("第二步：双指针线性合并两段有序区间",
      [P("两半递归结束后各自升序，用读指针 i、j 分别扫左右两段，谁小就写进 <code>tmp[k++]</code> 并右移该侧指针，最后把剩余段照抄并写回 <code>a[l..r]</code>。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

int a[9] = {0, 1, 4, 7, 2, 5, 8, 9, 9};   // a[1..3] 与 a[4..8] 各自升序
int tmp[9];

int main() {
    int i = 1, j = 4, k = 1;
    while (i <= 3 && j <= 8) tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
    while (i <= 3) tmp[k++] = a[i++];      // 左段剩余
    while (j <= 8) tmp[k++] = a[j++];      // 右段剩余
    for (int p = 1; p <= 8; ++p) cout << tmp[p] << " ";
    cout << "\n";                          // 1 2 4 5 7 8 9 9
    return 0;
}''', "示例：双指针归并")],
      [P("验证：每轮循环 i 或 j 必有一个前进 1 步，总步数不超过区间长度 8，输出 <code>1 2 4 5 7 8 9 9</code>。")]),
     ("第三步：为什么必须写 <code>a[i] &lt;= a[j]</code>",
      [P("改为 <code>&lt;</code> 时排序结果相同，但相等元素的相对顺序被颠倒；计数时相等的一对会落入“取右段”分支被错算成逆序对，症状是隐蔽的 WA。")],
      [P("验证：对全等数据 <code>2 2 2 | 2 2 2</code>，用 <code>&lt;=</code> 始终先取左边，逆序对为 0；改为 <code>&lt;</code> 则先取右边，凭空多算出 9 对。")]),
    ],
    [P("结论：<b>分治按闭区间先递归、再双指针 O(区间长) 归并并抄回</b>；唯一最低公共层保证不重不漏，<code>&lt;=</code> 保证稳定与严格逆序对口径一致。")],
    cover="覆盖：不重不漏证明 / 线性归并 / 稳定性边界",
    think=[
        ("若把逆序对的 “&gt;” 换成 “&gt;=”（相等也算），合并里哪个符号要改？答案会多出多少？", "改“取左边”的那个条件：把 <code>a[i] &lt;= a[j]</code> 改成 <code>a[i] &lt; a[j]</code>。"
        "因为现在相等也算逆序对，所以 a[i] == a[j] 时必须走 else 分支、把 <code>ans += mid - i + 1</code> 算上；"
        "增量式子一个字不用动，因为 a[i..mid] 升序、且都 ≥ a[j]（含相等）。"
        "答案会多出“相等数对”的个数，即每个值出现 cnt 次就多 C(cnt,2) 对：样例 <code>3 3 1</code> 从 2 变成 3，多出的正是那一对 (3,3)。"
        "常见错路是把 else 里的 <code>ans += ...</code> 改成判断 <code>a[i] == a[j]</code> 再单独加 1——那会把整段的贡献算漏（左半可能有多个相等元素）；"
        "另一条是只改符号不改理解，以为“改成 &gt;= 就是把 &lt;= 取反”，结果写成 <code>a[i] &gt;= a[j]</code> 取左边，相等时反而放走了。"),
    ]
))

SEC.append(WALK(
    "数出序列里所有逆序对",
    [P('例题 · 逆序对 · <a href="https://www.luogu.com.cn/problem/P1908" target="_blank" rel="noopener">洛谷 P1908</a> <span class="badge diff">普及/提高-</span> —— '
       '给定长为 n ≤ 5×10<sup>5</sup> 的序列（元素 ≤ 10<sup>9</sup>），求满足 i &lt; j 且 aᵢ &gt; aⱼ 的逆序对总数（上限 ≈ 1.25×10<sup>11</sup>，需 <code>long long</code>）。'),
     C("输入：\n6\n5 4 2 6 3 1\n\n输出：\n11", "样例")],
    [("① 递归拆半：先让两半各自升序",
      [P("<code>msort(l, r)</code> 既负责递归累加左右内部答案，又保证返回时 <code>a[l..r]</code> 升序——这是合并能 O(n) 批量计数的先决条件。"),
       C(r'''const int N = 500005;
int n, a[N], tmp[N];
long long ans;                 // 上限 n(n-1)/2 ≈ 1.25e11，int 装不下

void msort(int l, int r) {
    if (l >= r) return;                  // 长度 1，天然有序
    int mid = (l + r) >> 1;
    msort(l, mid);                       // 先让两半各自有序
    msort(mid + 1, r);''', "递归拆半"),
       DIAG("flow", cap="merge_sort 的三层动作：递归 → 合并 → 抄回（以 4 3 2 1 为例）", items=[
           "区间 [1,4]：mid = 2，先递归左半 [1,2]，再递归右半 [3,4]",
           {"c": "if (l >= r) return;", "t": "只剩一个元素就是有序的，直接返回——这是分治的出口"},
           {"c": "merge_sort(l, mid); merge_sort(mid + 1, r);", "t": "两半各自排好，回来的已经是两段有序"},
           {"q": "tmp[i] <= tmp[j] 吗？", "yes": "取左段 a[i]，i++（不产生逆序对）",
            "no": "取右段 a[j]，答案 += mid-i+1（左段剩下的都比它大）"},
           {"c": "for (k = l; k <= r; ++k) a[k] = tmp[k];", "t": "写回原数组，把有序状态交给上一层"},
       ])],
      [P("答案上限 1.25×10<sup>11</sup> 必须开 <code>long long</code>；单元素区间无内部对也无跨中点对直接返回，全局 <code>tmp</code> 避免每层开栈数组爆栈。")]),
     ("② 双指针合并计数与抄回原数组",
      [P("只有“取右段”时产生逆序对：此刻 <code>a[i] &gt; a[j]</code> 且 <code>a[i..mid]</code> 单调不降，故这 <b>mid − i + 1</b> 个数全都 &gt; a[j]，一次累加整段；收尾后必须抄回 <code>a[l..r]</code>。"),
       C(r'''    int i = l, j = mid + 1, k = l;
    while (i <= mid && j <= r) {
        if (a[i] <= a[j]) {
            tmp[k++] = a[i++];           // 取左边：这一对不是逆序对
        } else {
            ans += mid - i + 1;          // a[i..mid] 全都 > a[j]，一次加一整段
            tmp[k++] = a[j++];
        }
    }
    while (i <= mid) tmp[k++] = a[i++];
    while (j <= r) tmp[k++] = a[j++];
    for (int p = l; p <= r; ++p) a[p] = tmp[p];   // 抄回，供上层合并使用
}''', "合并计数与抄回"),
       DIAG("flow", cap="合并段的分支：只有「取右边」时才产生逆序对", items=[
           {"c": "int mid = (l + r) >> 1;", "t": "切点：左半 [l, mid]、右半 [mid+1, r]"},
           {"c": "msort(l, mid); msort(mid + 1, r);",
            "t": "两个递归先跑完——此刻两半各自升序，合并才能线性进行"},
           {"c": "int i = l, j = mid + 1, k = l;",
            "t": "两个读指针 + 一个写指针；写的是 tmp，不是 a"},
           {"q": "a[i] <= a[j]？", "yes": "tmp[k++] = a[i++]：这一对不是逆序对，左边直接放走",
            "no": "ans += mid − i + 1; tmp[k++] = a[j++]：a[i..mid] 全都 > a[j]，一次加一整段。"
                  "例：i = 1、mid = 3 时取右段的数，一次就加 3 对"},
           {"q": "一侧走空了？", "yes": "把另一侧剩下的元素照抄进 tmp，主循环结束",
            "no": "回到上一句继续比较"},
           {"c": "for (p = l; p <= r; ++p) a[p] = tmp[p];",
            "t": "抄回 a：上一层合并要看到这一段已经有序"},
       ])],
      [P("漏写抄回会让上层看到乱序、答案偏小；把 <code>&lt;=</code> 误写成 <code>&lt;</code> 会把相等对计入答案。")]),
     ("③ 完整程序（洛谷 P1908）",
      [P("组合递归、合并计数、抄回与快读，直接通过 P1908。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;
int n, a[N], tmp[N];
long long ans;                 // 上限 n(n-1)/2 ≈ 1.25e11，int 装不下

void msort(int l, int r) {
    if (l >= r) return;                  // 长度 1，天然有序
    int mid = (l + r) >> 1;
    msort(l, mid);                       // 先让两半各自有序
    msort(mid + 1, r);

    int i = l, j = mid + 1, k = l;
    while (i <= mid && j <= r) {
        if (a[i] <= a[j]) {
            tmp[k++] = a[i++];           // 取左边：这一对不是逆序对
        } else {
            ans += mid - i + 1;          // a[i..mid] 全都 > a[j]，一次加一整段
            tmp[k++] = a[j++];
        }
    }
    while (i <= mid) tmp[k++] = a[i++];
    while (j <= r) tmp[k++] = a[j++];
    for (int p = l; p <= r; ++p) a[p] = tmp[p];   // 抄回，供上层合并使用
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    msort(1, n);
    cout << ans << "\n";
    return 0;
}''', "完整代码")],
      [P("总时间 O(n log n)，额外空间 O(n)。相比第 95 节树状数组写法省去离散化，但仅限静态离线计数。")]),
    ],
    [P("题型特征：看到“数逆序对”“数左边比它大的个数”“答案规模 n² 级需批量数”，第一反应是归并分治或树状数组。"),
     P("复杂度：O(n log n) 时间，O(n) 空间。"),
     L(["答案必须开 <code>long long</code>（1.25×10<sup>11</sup> 超出 int）。",
        "比较写 <code>a[i] &lt;= a[j]</code>，合并完必须抄回 <code>a[l..r]</code>。"])],
    cover="覆盖：洛谷 P1908 / 归并排序求逆序对",
    tags=["模型：归并分治计数", "O(n log n)", "坑：答案要 long long", "坑：等号决定是否稳定"],
    think=[
        ("要求输出“每个位置 i 左边比它大的个数”，而不是总数，归并里的那一行要怎么改？要不要多开一个数组？", "要改的不止一行：<b>归并会把 a 的物理位置重排</b>，所以 j 早就不是原始下标了。必须让每个元素带着“原始下标 id”一起归并，"
        "把 <code>ans += mid - i + 1</code> 改成 <code>cnt[id[j]] += mid - i + 1</code>。"
        "所以要多开两个数组：<code>cnt[N]</code> 存每个位置的答案（long long 或 int 都行，单项最多 n−1），以及每个元素的 id（可以塞进结构体，也可以单开一个 id 数组跟着交换）。"
        "省事的替代：这题用第 95 节的树状数组从左往右扫，天然就是“每个位置左边比它大的个数”，代价是要离散化。"
        "常见错路是直接写 <code>cnt[j]</code>（用归并后的物理位置），答案全部对不上原序列；"
        "另一条是归并完才想把答案挪回原位，但没有 id 就再也还原不出映射了。"),
    ]
))

# ================================================================ 主题二：CDQ 分治与三维偏序
SEC.append(INTRO(
    "CDQ 分治：一维排序、一维归并、一维树状数组",
    what=[
        P("逆序对本质是二维偏序（下标一维、值一维）；再加第三维 c 就成为三维偏序：统计满足 <code>aⱼ ≤ aᵢ, bⱼ ≤ bᵢ, cⱼ ≤ cᵢ</code> 的对数。"),
        P("CDQ 分治把三维分工给三个工具：<b>先按 a 排序</b>保证切分后左半 a 永远 ≤ 右半，<b>合并时按 b 归并</b>，同时用<b>树状数组维护第三维 c</b>。"),
    ],
    can=[
        L([
            "O(n log n log k) 解决静态三维偏序（n ≤ 10<sup>5</sup>, k ≤ 2×10<sup>5</sup> 约 3×10<sup>7</sup> 次操作），空间仅 O(n + k)；",
            "将“修改时间”视作第一维，可直接把带单点修改的动态二维偏序降为静态三维偏序求解。",
        ]),
    ],
    frame=[
        C("struct Node { int a, b, c, cnt, id; };   // cnt: 相同三元组份数；id: 合并后编号\n"
          "bool cmp(const Node &x, const Node &y) {\n"
          "    if (x.a != y.a) return x.a < y.a;\n"
          "    if (x.b != y.b) return x.b < y.b;\n"
          "    return x.c < y.c;                    // 全相等返回 false，保证相同元素相邻\n"
          "}", "CDQ 节点与字典序比较"),
        T(["维数", "要数的东西", "工具", "复杂度"], [
            ["1 维", "aᵢ ≤ aⱼ 的对数", "排序 + 双指针", "O(n log n)"],
            ["2 维（逆序对）", "i &lt; j 且 aᵢ &gt; aⱼ", "归并 / 排序 + 树状数组", "O(n log n)"],
            ["3 维", "aᵢ ≤ aⱼ、bᵢ ≤ bⱼ、cᵢ ≤ cⱼ", "排序 + CDQ + 树状数组", "O(n log n log k)"],
            ["4 维以上", "再叠一维", "CDQ 套 CDQ / 树套树", "O(n log³ n) 起步"],
        ]),
        DIAG("steps", cap="三维偏序拆给三个工具，一维一件", items=[
            "① 排序管 a 维：按 (a, b, c) 字典序排完，样例里 (1,2,3) 三组必然排在 (2,1,1) 两组前面，左半的 a 永远 ≤ 右半",
            "② 分治管 b 维：合并时按 b 归并，左半元素一动就进树状数组，右半元素只负责查",
            "③ 树状数组管 c 维：进树在 c 上加 cnt，查询 sum(c) 数出「b、c 都不超过它」的左半个数",
        ]),
    ],
    cover="覆盖：三维偏序降维 / Node 与 cmp / 维度工具表",
    think=[
        ("二维偏序（aᵢ ≤ aⱼ 且 bᵢ ≤ bⱼ、j 任意）为什么“排序 + 树状数组”就够，不需要分治？三维时缺的到底是哪一步？", "二维时，排序把 a 这一维变成了“扫描顺序”：按 a 排完，从左往右扫，前面的元素天然满足 a ≤ 当前，"
        "于是只剩 b 一维要数“b 更小的有几个”，一个树状数组就够，O(n log n)。"
        "三维缺的正是这一步：排完 a 之后剩下的 (b, c) 是二维问题，标准解法是“再按 b 排一次 + 树状数组管 c”，"
        "可<b>你不能再排一次</b>——一按 b 重排，a 的先后就全乱了，跨中点的 a 偏序也就没了。"
        "CDQ 解决的就是这个矛盾：切分永远按 a 的位置来，合并时按 b 归并，两个顺序同时保住，c 才轮得到树状数组。"
        "常见错路是“排两次序就完事了”，第二次排序把第一次的顺序毁掉；另一条是以为三维也能只用一个树状数组，"
        "那需要二维树状数组，空间 O(k²) = 4×10¹⁰，开不出来。"),
    ],
))

SEC.append(DERIVE(
    "完全相同的三元组为何必须先合并，以及为何每层撤销树状数组",
    [P("若输入里存在三个属性完全相同的元素，CDQ 只统计「左半 → 右半」的跨中点贡献，会漏掉排在右边的相同元素对左边相同元素的贡献；"
       "同时，所有递归层共用同一棵树状数组，如何避免层间互相污染？")],
    [("第一步：看清重复三元组的漏算漏洞",
      [P("三个属性全相同的两个元素排序后相邻，右半元素不会向左半贡献，导致排在前面的那一个漏算了后面相同元素对它的贡献。"
         "解决办法不是打补丁，而是<b>把相同三元组合并成一个节点</b>，用 <code>cnt</code> 记份数，进树时一次加 <code>cnt</code> 份。"),
       DIAG("compare", cap="为什么必须先去重：完全相同的三元组永远不会被中点分开",
            left=("不去重：5 个元素原样进递归", ["(1,2,3) 出现了 3 次，排序后永远挨在一起",
                                           "递归到长度 1 就停，它们之间从不跨中点",
                                           "互相之间的贡献一条都数不到 → WA",
                                           "只在数据有重复时挂，没重复时全对"]),
            right=("去重：同值合并成 cnt", ["(1,2,3) 并成一组，cnt = 3，只占一个位置",
                                      "进树状数组时 add(c, cnt)，一次记满 3 份",
                                      "最后补组内 cnt − 1 = 2 个，答案补齐",
                                      "样例 5 个三元组去重后只剩 2 组，cdq 只在 1..2 上跑"]),
            note="判等靠 !cmp(q[tot], q[i])：数组已按 cmp 升序，「不小于」就只能是「相等」。")],
      [P("验证：5 个三元组 (1,2,3)×3、(2,1,1)×2 去重后只剩 2 组，<code>cdq</code> 仅在 1..2 上运行。")]),
     ("第二步：排序后一趟去重并编号 <code>id</code>",
      [P("数组已按 <code>cmp</code> 升序，<code>!cmp(q[tot], q[i])</code> 即可判等；同时给每组分配固定编号 <code>id</code>，因为归并会打乱数组物理顺序。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

struct Node {
    int a, b, c, cnt, id;
} q[10];

bool cmp(const Node &x, const Node &y) {
    if (x.a != y.a) return x.a < y.a;
    if (x.b != y.b) return x.b < y.b;
    return x.c < y.c;                 // 全相等返回 false，保证相同元素相邻
}

int main() {
    int raw[5][3] = {{1, 2, 3}, {1, 2, 3}, {2, 1, 1}, {1, 2, 3}, {2, 1, 1}};
    int n = 5, tot = 0;
    for (int i = 1; i <= n; ++i) {
        q[i].a = raw[i - 1][0];
        q[i].b = raw[i - 1][1];
        q[i].c = raw[i - 1][2];
    }
    sort(q + 1, q + n + 1, cmp);

    for (int i = 1; i <= n; ++i) {
        if (tot && !cmp(q[tot], q[i])) ++q[tot].cnt;      // 与上一组完全相同
        else { q[++tot] = q[i]; q[tot].cnt = 1; q[tot].id = tot; }
    }

    for (int i = 1; i <= tot; ++i)
        cout << q[i].a << " " << q[i].b << " " << q[i].c
             << "  cnt=" << q[i].cnt << "  id=" << q[i].id << "\n";
    // 1 2 3 cnt=3 id=1   /   2 1 1 cnt=2 id=2
    return 0;
}''', "示例：排序 + 去重")],
      [P("验证：输出 <code>1 2 3 cnt=3 id=1</code> 与 <code>2 1 1 cnt=2 id=2</code>。")]),
     ("第三步：层末逐条撤销树状数组 + 结算组内 <code>cnt - 1</code>",
      [P("本层合并完后必须对左半每个进树元素执行 <code>add(q[p].c, -q[p].cnt)</code> 恢复树状数组（绝不可 <code>memset</code>，否则退化 O(n·k)）。"
         "最终每组的 f 值等于树状数组累计的跨组贡献 <code>ans[id]</code> 加上组内其余 <code>cnt - 1</code> 个元素，该组共 <code>cnt</code> 个元素一起计入 <code>res</code>。")],
      [P("验证：<code>(1,2,3)</code> 出现 3 次，组内互贡献 <code>cnt - 1 = 2</code>，最终给 <code>res[ans + 2]</code> 加上 3，一次结算三个元素。")]),
    ],
    [P("结论：<b>CDQ 三维偏序必须先合并完全相同的三元组（记 <code>cnt</code> 与 <code>id</code>），合并层尾逐条撤销树状数组，输出前补 <code>cnt - 1</code></b>。")],
    cover="覆盖：去重合并 / cnt 与 id / 树状数组撤销",
    think=[
        ("n = 5×10⁵ 个点、但 k（属性最大值）只有 10 的偏序问题，O(n log n log k) 里的 log k 还有意义吗？该不该换算法？", "log k = log₂10 ≈ 3.3，也就是说树状数组的 add/sum 各只走三四步，这一项已经是常数，"
        "O(n log n log k) 实质就是 O(n log n)，换算法省不出东西。"
        "真正该改的是<b>思路</b>：k ≤ 10 意味着三个属性的取值都只有 10 种，不同三元组最多 10³ = 1000 个。"
        "去重之后对每一组暴力扫其余组（10⁶ 次比较）就能算出所有 f 值，比 CDQ 更短也更快——值域小的时候，桶比树状数组值钱。"
        "常见错路是“k 小所以把树状数组换成长度为 k 的普通数组再每次求前缀和”，那是 O(k) = 10 步，比树状数组的 3 步还慢；"
        "另一条是看见 log k 就以为还能再优化一层，实际上瓶颈在 n log n 的排序与递归。"),
    ]
))

SEC.append(WALK(
    "三维偏序（陌上花开）",
    [P('例题 · 【模板】三维偏序（陌上花开） · <a href="https://www.luogu.com.cn/problem/P3810" target="_blank" rel="noopener">洛谷 P3810</a> <span class="badge diff">提高+/省选-</span> —— '
       '给定 n ≤ 10<sup>5</sup> 个三元组 (aᵢ, bᵢ, cᵢ)（值域 1..k，k ≤ 2×10<sup>5</sup>），设 f(i) 为满足 aⱼ ≤ aᵢ, bⱼ ≤ bᵢ, cⱼ ≤ cᵢ 且 j ≠ i 的个数，对每个 d ∈ [0, n) 输出 f(i) = d 的元素个数。')],
    [("① 排序去重解决 a 维 + 树状数组维护 c 维",
      [P("按 (a, b, c) 排序并合并完全相同的三元组，使左半 a 恒 ≤ 右半；树状数组下标为属性值 c，数组上限按 k（2×10<sup>5</sup>）开而非 n。"),
       C(r'''int bit[M];                    // 树状数组，管第三维 c，M 按 k 开到 2e5
int lowbit(int x) { return x & -x; }
void add(int i, int v) { for (; i <= k; i += lowbit(i)) bit[i] += v; }
int sum(int i) { int s = 0; for (; i > 0; i -= lowbit(i)) s += bit[i]; return s; }

    sort(q + 1, q + n + 1, cmp);
    for (int i = 1; i <= n; ++i) {                 // 相同三元组合并成一组
        if (tot && !cmp(q[tot], q[i])) ++q[tot].cnt;
        else { q[++tot] = q[i]; q[tot].cnt = 1; q[tot].id = tot; }
    }''', "排序去重与树状数组")],
      [P("<code>bit[M]</code> 只开到 N = 10<sup>5</sup> 会越界 RE；<code>!cmp(q[tot], q[i])</code> 利用升序性质一趟完成去重。")]),
     ("② cdq 分治：按 b 归并，左半进树、右半查询并撤销",
      [P("先递归左右两半使各自按 b 升序；归并时左半 <code>q[i].b &lt;= q[j].b</code> 则 <code>add(q[i].c, q[i].cnt)</code>，右半则 <code>ans[q[j].id] += sum(q[j].c)</code>；收尾撤销左半并按 b 写回 <code>q</code>。"),
       C(r'''void cdq(int l, int r) {
    if (l >= r) return;
    int mid = (l + r) >> 1;
    cdq(l, mid);                       // 先把两半内部的答案算完
    cdq(mid + 1, r);                   // 两个递归结束后，两半各自按 b 有序

    // 合并：按 b 归并，只统计“左半 → 右半”的贡献
    int i = l, j = mid + 1, t = l;
    while (i <= mid && j <= r) {
        if (q[i].b <= q[j].b) {            // 左半这个 b 更小，它可以贡献给后面所有右半元素
            add(q[i].c, q[i].cnt);         // 第三维交给树状数组
            tmp[t++] = q[i++];
        } else {
            ans[q[j].id] += sum(q[j].c);   // 树里的都满足 b 更小，再查 c <= 它的有几个
            tmp[t++] = q[j++];
        }
    }
    while (i <= mid) { add(q[i].c, q[i].cnt); tmp[t++] = q[i++]; }
    while (j <= r) { ans[q[j].id] += sum(q[j].c); tmp[t++] = q[j++]; }

    for (int p = l; p <= mid; ++p) add(q[p].c, -q[p].cnt);   // 撤销本层，别污染外层
    for (int p = l; p <= r; ++p) q[p] = tmp[p];              // 按 b 有序写回
}''', "cdq 核心实现")],
      [P("漏撤销 <code>add(q[p].c, -q[p].cnt)</code> 会污染外层导致答案偏大；漏写回 <code>q[p] = tmp[p]</code> 会让上层看到乱序。")]),
     ("③ 按 id 找回答案并补齐组内 cnt − 1",
      [P("归并已打乱 <code>q</code> 顺序，必须通过 <code>q[i].id</code> 取回跨组贡献，并补上同组其余 <code>cnt - 1</code> 个元素的贡献。"),
       C(r'''    cdq(1, tot);

    for (int i = 1; i <= tot; ++i)                 // 同组内另外 cnt-1 个也要算
        res[ans[q[i].id] + q[i].cnt - 1] += q[i].cnt;
    for (int d = 0; d < n; ++d) cout << res[d] << "\n";''', "统计答案")],
      [P("每组 <code>q[i].cnt</code> 个元素状态完全等价，一次性加到 <code>res[ans + cnt - 1]</code> 即可。")]),
     ("④ 完整程序（洛谷 P3810）",
      [P("六段拼合得到完整可编译程序。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;          // 元素个数上限
const int M = 200005;          // 属性值上限：树状数组下标是 c，要开到 2e5
int n, k, tot;
int bit[M];                    // 树状数组，管第三维 c
int ans[N];                    // ans[id]：比第 id 组小的元素个数
int res[N];                    // res[d]：f(i) = d 的元素个数

struct Node {
    int a, b, c, cnt, id;
} q[N], tmp[N];

bool cmp(const Node &x, const Node &y) {
    if (x.a != y.a) return x.a < y.a;
    if (x.b != y.b) return x.b < y.b;
    return x.c < y.c;
}

int lowbit(int x) { return x & -x; }
void add(int i, int v) { for (; i <= k; i += lowbit(i)) bit[i] += v; }
int sum(int i) { int s = 0; for (; i > 0; i -= lowbit(i)) s += bit[i]; return s; }

void cdq(int l, int r) {
    if (l >= r) return;
    int mid = (l + r) >> 1;
    cdq(l, mid);                       // 先把两半内部的答案算完
    cdq(mid + 1, r);                   // 两个递归结束后，两半各自按 b 有序

    // 合并：按 b 归并，只统计“左半 → 右半”的贡献
    int i = l, j = mid + 1, t = l;
    while (i <= mid && j <= r) {
        if (q[i].b <= q[j].b) {            // 左半这个 b 更小，它可以贡献给后面所有右半元素
            add(q[i].c, q[i].cnt);         // 第三维交给树状数组
            tmp[t++] = q[i++];
        } else {
            ans[q[j].id] += sum(q[j].c);   // 树里的都满足 b 更小，再查 c <= 它的有几个
            tmp[t++] = q[j++];
        }
    }
    while (i <= mid) { add(q[i].c, q[i].cnt); tmp[t++] = q[i++]; }
    while (j <= r) { ans[q[j].id] += sum(q[j].c); tmp[t++] = q[j++]; }

    for (int p = l; p <= mid; ++p) add(q[p].c, -q[p].cnt);   // 撤销本层，别污染外层
    for (int p = l; p <= r; ++p) q[p] = tmp[p];              // 按 b 有序写回
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> k;
    for (int i = 1; i <= n; ++i) cin >> q[i].a >> q[i].b >> q[i].c;
    sort(q + 1, q + n + 1, cmp);

    for (int i = 1; i <= n; ++i) {                 // 相同三元组合并成一组
        if (tot && !cmp(q[tot], q[i])) ++q[tot].cnt;
        else { q[++tot] = q[i]; q[tot].cnt = 1; q[tot].id = tot; }
    }

    cdq(1, tot);

    for (int i = 1; i <= tot; ++i)                 // 同组内另外 cnt-1 个也要算
        res[ans[q[i].id] + q[i].cnt - 1] += q[i].cnt;
    for (int d = 0; d < n; ++d) cout << res[d] << "\n";
    return 0;
}''', "完整代码")],
      [P("总时间 O(n log n log k)，空间 O(n + k)。n = 10<sup>5</sup>、k = 2×10<sup>5</sup> 时约 3×10<sup>7</sup> 次操作，稳过。")]),
    ],
    [P("题型特征：看到“三个不等式同时成立的对数”或“把修改看成时间维”的带修二维计数，就是 CDQ 的典型形状。"),
     P("复杂度：O(n log n log k)，空间 O(n + k)。"),
     L(["相同三元组必须先合并，<code>bit</code> 按值域 k 开。",
        "层尾必须撤销树状数组并按 b 写回 <code>q</code>，答案按 <code>id</code> 存。"])],
    cover="覆盖：洛谷 P3810 / CDQ 三维偏序",
    tags=["模型：CDQ 分治 + 树状数组", "O(n log n log k)", "坑：重复元素必须先合并", "坑：本层要撤销树状数组"],
    think=[
        ("CDQ 里把树状数组换成“合并完再双指针扫一遍 b”，能省掉一个 log 吗？代价是什么？", "省不掉。双指针只能利用<b>已经有序</b>的那一维：合并时 b 是有序的，可 c 是乱序的，"
        "要数“b 不超且 c 不超”是二维条件，一个指针同时管不了两个条件。"
        "想给 c 也做双指针，就得先把两半按 c 排序——可那样 b 的顺序又没了，等于把刚解决的问题原样退回去。"
        "真要硬省，只能在合并里再套一层分治（对 c 归并），层数变成 log²，和树状数组的一个 log 完全等价，一分钱没省下来。"
        "所以树状数组的 O(log k) 是“在不破坏已有顺序的前提下引入一个新维度”的最小代价。"
        "常见错路是写“按 b 归并完再从左到右扫一遍 c 累加”——那只是在数“c 更小”，b 的条件被丢掉了，答案偏大。"),
        ("带修改的逆序对（单点修改 + 查全局逆序对数）能不能用 CDQ？把什么当成第三维？", "能，第三维就是<b>时间</b>：把初始的 n 个元素看成一串“插入”事件，每次单点修改拆成“删除旧值”和“插入新值”两个事件，"
        "要数的对满足“插入时间更早、位置更小、值更大”，正好三维，CDQ 直接套。"
        "本节的挑战题 P3157 是这个模型的简化版：它把“第几步被删”记成 t，未删的记成 m+1，"
        "“删第 q 步时它还在不在”就变成 t ≥ q 的偏序条件，于是同一份 CDQ 跑两遍（一遍数左边更大、一遍镜像后数右边更小）就出答案。"
        "常见错路是把“修改”当成一个点而不是两个事件，旧值消失这一步被漏掉；"
        "另一条是忘了时间和位置必须同时进偏序条件——只按位置扫，就退化成静态问题了。"),
    ]
))

# ================================================================ 主题三：分治骨架的两张延伸牌
SEC.append(INTRO(
    "分治骨架的两张延伸牌：整体二分与 CDQ 优化 DP",
    what=[
        P("P3810 的「先递归、再合并」只是后序分治；换一种切分对象或递归顺序，同一副骨架就变成两类经典工具："),
        L([
            "<b>整体二分：</b>切<b>值域</b>而非下标，把 m 个询问的二分答案合并成一次同步分治（第 113 节专题展开）；",
            "<b>CDQ 优化 DP：</b>改为<b>中序</b>分治（先递归左半定稿 dp → 用左半批量更新右半 → 再递归右半）。",
        ]),
    ],
    can=[
        L([
            "整体二分：O((n + m) log n log V) 离线解决区间第 k 小及其带修变形；",
            "CDQ 优化 DP：O(n log² n) 取代 O(n²) 暴力转移（前提是转移条件为若干偏序不等式）。",
        ]),
    ],
    frame=[
        T(["工具", "切分对象", "递归顺序", "跨中点任务"], [
            ["CDQ 偏序计数", "下标 / 第一维", "左 → 右 → 合并（后序）", "按 b 归并，树状数组统计左对右的个数"],
            ["整体二分", "值域 [vl, vr]", "判定分流 → 左 → 右（前序）", "把满足 ≤ mid 与不满足的询问劈成两拨"],
            ["CDQ 优化 DP", "状态下标 [l, r]", "左 → 左更新右 → 右（中序）", "左半已定稿的 dp 批量松弛右半的 dp"],
        ]),
    ],
    cover="覆盖：整体二分 / CDQ 优化 DP / 三种分治顺序对比",
))

SEC.append(WALK(
    "用法 · 分治的另外两张牌：整体二分与 CDQ 优化 DP",
    [P("需求：对多组询问 <code>l r k</code> 求区间第 k 小（整体二分），或加速形如 <code>dp[i] = min(dp[j] + c[i])</code> 的带偏序 DP（CDQ 优化 DP）。"),
     C(r'''输入：
5 2
3 1 4 1 5
2 4 1
1 5 3

输出：
1
3''', "区间第 k 小样例"),
     P('对应题目：<a href="https://www.luogu.com.cn/problem/P3157" target="_blank" rel="noopener">'
       '洛谷 P3157 动态逆序对</a> <span class="badge diff">提高+/省选-</span> —— '
       '1..n 排列依次删 m 个元素（n ≤ 10<sup>5</sup>, m ≤ 5×10<sup>4</sup>），求每次删除前的逆序对数；把删除时间作第三维，套本卡 CDQ 骨架 O(n log² n) 求解。')],
    [("① 整体二分：把 m 次二分合并成一次值域分治",
      [P("把所有询问一起带进 <code>solve(vl, vr, ql, qr)</code>，值域中点 <code>mid</code> 把询问劈成两拨，每层共用一次树状数组统计并在递归前撤销。"),
       C(r'''// 值域 [vl, vr]；答案落在这个值域里的询问是 q[ql..qr]
void solve(int vl, int vr, int ql, int qr) {
    if (ql > qr) return;
    if (vl == vr) {                                   // 值域缩到一个数，这一批询问全部定答案
        for (int i = ql; i <= qr; ++i) ans[q[i].id] = vl;
        return;
    }
    int mid = (vl + vr) >> 1;

    for (int i = 1; i <= n; ++i) if (a[i] <= mid) add(i, 1);   // 值 ≤ mid 的位置记 1

    int lc = 0, rc = 0;
    for (int i = ql; i <= qr; ++i) {
        int c = sum(q[i].r) - sum(q[i].l - 1);        // 询问区间里有几个数 ≤ mid
        if (c >= q[i].k) Lq[++lc] = q[i];             // 第 k 小落在左半值域
        else { q[i].k -= c; Rq[++rc] = q[i]; }        // 落在右半，k 要减去左边这一批
    }

    for (int i = 1; i <= n; ++i) if (a[i] <= mid) add(i, -1);  // 撤销，别污染下一层

    for (int i = 1; i <= lc; ++i) q[ql + i - 1] = Lq[i];
    for (int i = 1; i <= rc; ++i) q[ql + lc + i - 1] = Rq[i];
    solve(vl, mid, ql, ql + lc - 1);
    solve(mid + 1, vr, ql + lc, qr);
}''', "整体二分骨架")],
      [P("<code>q[i].k -= c</code> 最易遗漏：去右半时左半那 c 个更小数已用掉，要查第 k − c 小；撤销与写回同样不能省。")]),

     ("② 整体二分的每层复杂度账",
      [P("切的是<b>值域</b>而非下标，深度为 log V（V 大时先离散化压到 n）；每层三步都在树状数组上完成，总计 O((n + m) log n log V)。"),
       C(r'''// 每一层正好做三件事，成本都落在树状数组上：
for (int i = 1; i <= n; ++i) if (a[i] <= mid) add(i, 1);      // ① 标记值 ≤ mid 的位置：O(n log n)
int c = sum(q[i].r) - sum(q[i].l - 1);                        // ② 每个询问查一次区间和：O(m log n)
for (int i = 1; i <= n; ++i) if (a[i] <= mid) add(i, -1);     // ③ 撤销干净：O(n log n)

// 值域 [1, V] 二分 log V 层 → O((n + m) log n log V)
// 统计量若能用前缀和直接算（例如个数可以离线排好序一遍扫），
// 每层就是 O(n + m)，总共 O((n + m) log V)。''', "复杂度账")],
      [P("和 CDQ 的区别只在“切什么”：CDQ 切下标、整体二分切值域；递归结构与撤销铁律完全一致。")]),

     ("③ CDQ 优化 DP：中序递归让左半先定稿",
      [P("对带偏序条件 <code>j &lt; i, a[j] ≤ a[i], b[j] ≤ b[i]</code> 的 DP，必须先 <code>cdq(l, mid)</code> 让左半 dp 定稿，再用左半批量更新右半，最后 <code>cdq(mid+1, r)</code>。"),
       C(r'''// dp[i] = min over j < i、a[j] <= a[i]、b[j] <= b[i] 的 (dp[j] + c[i])
void cdq(int l, int r) {                      // 处理下标区间 [l, r]
    if (l == r) return;
    int mid = (l + r) >> 1;
    cdq(l, mid);                              // ① 左半的 dp 全部定稿

    // ② 用左半批量更新右半：a 这一维靠排序 + 双指针，b 这一维交给树状数组
    vector<int> L(idx.begin() + l, idx.begin() + mid + 1);
    sort(L.begin(), L.end(), [](int x, int y) { return a[x] < a[y]; });
    int i = 0;
    for (int j = mid + 1; j <= r; ++j) {
        while (i < (int)L.size() && a[L[i]] <= a[idx[j]]) { bitAdd(b[L[i]], dp[L[i]]); ++i; }
        dp[idx[j]] = min(dp[idx[j]], bitQuery(b[idx[j]]) + c[idx[j]]);
    }
    for (int k = 0; k < i; ++k) bitAdd(b[L[k]], INF);   // 撤销

    cdq(mid + 1, r);                          // ③ 右半内部继续
}''', "CDQ 优化 DP 骨架")],
      [P("中序顺序绝不能错：若在左半定稿前就更新右半，右半拿到的是未算完的脏 dp；树状数组维护前缀 min 时撤销应重置回 INF。")]),

     ("④ 适用判据与用不动的反例",
      [P("分治能用的唯一判据：<b>跨中点贡献能否在 O(n) 或 O(n log n) 内算清</b>。若转移耦合了区间内部最值，CDQ 无法拆开 j 与 i。"),
       C(r'''// 反例：dp[i] = min over j < i 的 (dp[j] + max(a[j+1..i]))
for (int i = 1; i <= n; ++i)
    for (int j = 0; j < i; ++j)
        dp[i] = min(dp[i], dp[j] + rangeMax(j + 1, i));

// 跨中点的贡献里带着 “区间内部的最大值”，它随 j、i 同时变化，
// 不能像 a[j] <= a[i] 那样用一个双指针 + 树状数组一次扫完。
// 这类转移要靠单调栈 + 线段树，或者决策单调性，而不是 CDQ。''', "用不动的形状")],
      [P("能用的信号是若干偏序不等式或可拆项 <code>dp[j] + f(j) + g(i)</code>；算不清跨中点代价时果断换单调栈/线段树/斜率优化。")]),
    ],
    [P("<b>这套骨架还能去哪</b>："),
     L(["<b>CDQ 类</b>：偏序计数（P3810）、带修改偏序（时间作第三维，P3157）、CDQ 优化 DP（O(n log² n)）。",
        "<b>整体二分</b>：所有询问同步二分答案，O((n + m) log n log V)（详讲见第 113 节）。"]),
     P("<b>常见的坑</b>：① 整体二分漏 <code>k -= c</code> 或漏撤销树状数组；② CDQ 优化 DP 写错中序顺序；③ 把无法拆项的区间最值转移硬套分治。")],
    cover="覆盖：整体二分 / CDQ 优化 DP / 适用范围",
    tags=["模型：整体二分 / CDQ 优化 DP", "O(n log² n)", "坑：k 忘了减去左半的计数"],
))

SEC.append(WARN("这一节的坑，按症状记", [
    "把 <code>a[i] &lt;= a[j]</code> 写成 <code>a[i] &lt; a[j]</code>：相等的一对被算成逆序对 → <b>WA</b>，"
    "而答案恰好偏大“相同元素对数”那么多；没有重复数的样例完全测不出来。",
    "<code>ans</code> 用 int：上限 1.25×10¹¹，溢出成负数 → <b>WA</b>，小数据全对，大数据全挂。",
    "忘记 <code>a[p] = tmp[p]</code> 抄回：上层合并看到的是乱序段 → <b>WA</b>，答案偏小，且错得很隐蔽。",
    "CDQ 里忘记撤销树状数组（<code>add(q[p].c, -q[p].cnt)</code>）：外层查询混入不属于它的元素 → <b>WA</b>，"
    "答案单调偏大，n 越大错得越离谱。",
    "CDQ 没做相同三元组的合并：三个属性全相同的元素在递归里永远同侧，互相的贡献全丢 → <b>WA</b>；"
    "只要数据有重复就挂，没重复就全对。",
    "树状数组只开到 <code>N = 10⁵</code> 而属性 c 能到 2×10⁵：越界写 → <b>RE</b>，或者更糟——写坏别的全局变量。",
]))

SEC.append(REPRO("关掉页面，把 P1908 的 30 行从零敲一遍，提交确认样例输出 11。",
                "改一改①：把 <code>a[i] &lt;= a[j]</code> 改成 <code>a[i] &lt; a[j]</code>。先用样例跑（答案仍是 11，因为没有重复数），"
                "再输入 <code>3</code> 换行 <code>3 3 1</code>，预测并验证：正确答案 2，改后变成 3。",
                "改一改②：在合并前打印 <code>l r mid ans</code>，观察 ans 只在“取右边”时增长——这就是 cross 的定义在代码里的样子。",
                "改一改③：把 CDQ 里撤销树状数组那一行注释掉，用 n = 10 的小数据跑 P3810 的样例，看输出怎么变，再想为什么。"))

# ---------------------------------------------------------------- 数学补给
M = MATH("分治的 log n 是从哪一层数出来的", [
    P("设一次规模为 n 的归并耗时不超过 c·n（每个元素搬进 tmp 再抄回，常数次操作）。三步骤直接给出递归式"),
    P("<b>T(n) = 2T(n/2) + c·n</b>，T(1) = O(1)。"),
    P("按层展开，每层的工作量居然完全相同：第 i 层有 2ⁱ 段，每段长 n/2ⁱ，一段的合并代价是 c·n/2ⁱ，"
      "相乘还是 c·n。层数是 log₂n + 1。"),
    T(["层 i", "区间段数 2ⁱ", "每段长度 n / 2ⁱ", "本层总工作量"], [
        ["0", "1", "n", "c·n"],
        ["1", "2", "n/2", "c·n"],
        ["2", "4", "n/4", "c·n"],
        ["…", "…", "…", "…"],
        ["log₂n", "n", "1", "c·n"],
    ]),
    P("所以 T(n) = c·n·(log₂n + 1) = <b>O(n log n)</b>。n = 5×10⁵ 时 log₂n ≈ 18.9，"
      "总操作约 5×10⁵ × 19 ≈ 9.5×10⁶——比 O(n²) 的 1.25×10¹¹ 小四个数量级。"),
    P("<b>CDQ 多出来的那个 log 来自树状数组。</b>每层所有区间长度之和恰好是 n，"
      "每个元素在每层要么 add 一次、要么 sum 一次，各 O(log k)。于是每层 O(n log k)，"
      "共 log n 层：<b>O(n log n log k)</b>。n = 10⁵、k = 2×10⁵ 时约 10⁵ × 17 × 18 ≈ 3×10⁷。"),
    P("<b>先估答案位数再写类型。</b>逆序对最多 n(n−1)/2，n = 5×10⁵ 时是 124999750000 ≈ 1.25×10¹¹，"
      "12 位十进制。int 上限 2.147×10⁹，差两个数量级，所以 <code>long long</code> 不是保险，是必须。"),
    P("主定理一句话：T(n) = aT(n/b) + f(n)，本题 a = b = 2、f(n) = Θ(n)，结果 Θ(n log n)。"
      "注意结论的另一半——<b>合并做多慢，分治就多慢</b>：若合并要 Θ(n²)，总复杂度就是 Θ(n²)，分治毫无收益。"),
])

CHECK = [
    "能默写分治骨架的三段，并说出为什么必须“先递归后合并”。",
    "能解释 <code>ans += mid - i + 1</code> 为什么可以一次加一整段，且不会重复。",
    "能说清“不重不漏”的依据：每一对在递归树上有唯一的最低公共层。",
    "能写出 CDQ 的合并段，并指出 add / sum 各负责哪一维。",
    "能说出为什么必须撤销树状数组、为什么必须做相同三元组的合并。",
    "能估出 O(n log n log k) 在 n = 10⁵ 时的量级，并判断需要 64 位整数。",
]

# ---------------------------------------------------------------- 挑战 2
CH2 = CH(
    "动态逆序对", "P3157", "提高-/提高", "https://www.luogu.com.cn/problem/P3157",
    [P("给出 1..n 的一个排列，再按某种顺序依次删除 m 个元素（每次删的元素互不相同）。"
       "你的任务：在每次删除<b>之前</b>，输出整个序列当前的逆序对个数。"),
     P("输入：第一行两个整数 n、m（1 ≤ n ≤ 10<sup>5</sup>，1 ≤ m ≤ 5×10<sup>4</sup>）；"
       "接下来 n 个整数，是 1..n 的一个排列；接下来 m 个整数，依次是每次要删除的元素。"),
     P("输出：m 行，第 i 行是<b>删除第 i 个元素之前</b>的逆序对数。"),
     P("样例：排列 1 5 3 4 2，删除顺序 5、1、4、2。初始逆序对 5 对；删 5 后剩 (3,2)、(4,2) 两对；"
       "删 1 后仍是两对；删 4 后剩一对；删 2 后为 0。前四次的答案是 5、2、2、1。")],
    hint=["逆序对总数只会因为「和刚删掉的那个数有关的对」而减少。所以问题变成：删它的时候，"
          "场上还有多少个和它构成逆序对的数？",
          "把「第几步被删」也当成一维数据。一个元素要计入答案，必须同时满足三个条件：它还没被删、"
          "位置在它左边、值比它大。三个条件放在一起是什么问题？",
          "本节正课那副 CDQ 骨架可以原样搬：一维靠排序、一维靠归并、一维靠树状数组。"
          "另外别忘「右边比它小」也是逆序对——把位置和值同时镜像一下，它就变成同一个问题了。"],
    idea=["记 t[i] 为位置 i 的元素「第几步被删」，没被删的记为 m+1（永远在场）。删第 q 步的元素 e 时，"
          "场上的元素恰好是 {j : t[j] ≥ q}。",
          "这一步减少的逆序对数 = A + B："
          "A = #{j : t[j] ≥ t[e], pos[j] &lt; pos[e], a[j] &gt; a[e]}（左边比它大），"
          "B = #{j : t[j] ≥ t[e], pos[j] &gt; pos[e], a[j] &lt; a[e]}（右边比它小）。",
          "B 用镜像坐标 p′ = n+1−pos、v′ = n+1−a 一代，就变成「p′ 更小且 v′ 更大」，与 A 完全同形。"
          "所以同一份 CDQ 写一遍，跑两遍，两次的答案相加就是该元素的贡献。",
          "CDQ 怎么切：把元素按 t 降序排好，递归时按 mid 切。这样任一层切出来的左半，t 全部 ≥ 右半，"
          "「时间」这一维自动满足，剩下的只有 pos 与 a 两维。",
          "谁来管这两维：归并管 pos（按 pos 升序合并），树状数组管 a（下标是值）。"
          "合并时右半元素按 pos 递增取出，把 pos 更小的左半元素逐个塞进树状数组，"
          "查询「值比它大」的个数 = 已插入个数 − sum(a[e])。",
          "不重不漏：左半内部、右半内部的对在更深层已经数完；跨中点的对只可能在这一层被数到一次。",
          "每层合并完必须把树状数组撤销，否则外层的查询会把不属于它的元素也加进来，答案单调偏大。",
          "最后：初始逆序对用树状数组单独数一遍；之后每一步先输出当前值，再减去该元素的 A + B。",
          "复杂度 O(n log² n)：n = 10<sup>5</sup> 时约 10<sup>5</sup>×17×17 ≈ 2.9×10<sup>7</sup> 次操作，跑两遍常数 ×2。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int n, m;
int a[MAXN], posv[MAXN];     // posv[值] = 下标
int tim[MAXN];               // tim[下标] = 第几步被删；未被删的记为 m+1
int delVal[MAXN];

struct Item { int t, p, v, id; } it[MAXN], tmp[MAXN];
int out[MAXN];               // out[下标] = 和它构成逆序对、且删它时还在场的元素个数
int bit[MAXN];

inline int lowbit(int x) { return x & -x; }
void add(int i, int d) { for (; i <= n; i += lowbit(i)) bit[i] += d; }
int sum(int i) { int s = 0; for (; i > 0; i -= lowbit(i)) s += bit[i]; return s; }

// 统计每个元素：排在它前面（t 更大或相等）的元素里，p 更小且 v 更大的个数
void cdq(int l, int r) {
    if (l == r) return;
    int mid = (l + r) >> 1;
    cdq(l, mid);
    cdq(mid + 1, r);         // 递归后两半各自按 p 升序；t 的大小关系由最外层排序保证
    int i = l;
    for (int j = mid + 1; j <= r; ++j) {
        while (i <= mid && it[i].p < it[j].p) { add(it[i].v, 1); ++i; }
        out[it[j].id] += (i - l) - sum(it[j].v);   // 已进的左半元素里 v 比它大的个数
    }
    for (int k = l; k < i; ++k) add(it[k].v, -1);  // 撤销
    int x = l, y = mid + 1, z = l;
    while (x <= mid && y <= r) tmp[z++] = (it[x].p < it[y].p) ? it[x++] : it[y++];
    while (x <= mid) tmp[z++] = it[x++];
    while (y <= r) tmp[z++] = it[y++];
    for (int k = l; k <= r; ++k) it[k] = tmp[k];
}

void solveOnce(bool reflect) {
    for (int p = 1; p <= n; ++p) {
        it[p].t = tim[p];
        it[p].p = reflect ? n + 1 - p : p;
        it[p].v = reflect ? n + 1 - a[p] : a[p];
        it[p].id = p;
    }
    sort(it + 1, it + n + 1, [](const Item& x, const Item& y) { return x.t > y.t; });
    memset(bit, 0, sizeof(int) * (n + 1));
    cdq(1, n);
}

int main() {
    scanf("%d%d", &n, &m);
    for (int i = 1; i <= n; ++i) { scanf("%d", &a[i]); posv[a[i]] = i; tim[i] = m + 1; }
    for (int q = 1; q <= m; ++q) { scanf("%d", &delVal[q]); tim[posv[delVal[q]]] = q; }

    long long cur = 0;
    for (int i = 1; i <= n; ++i) { cur += (i - 1) - sum(a[i]); add(a[i], 1); }
    memset(bit, 0, sizeof(int) * (n + 1));

    solveOnce(false);        // 左边比它大
    solveOnce(true);         // 镜像后是同一个问题：右边比它小

    for (int q = 1; q <= m; ++q) {
        int p = posv[delVal[q]];
        printf("%lld\n", cur);   // 先输出「删除前」的答案
        cur -= out[p];
    }
    return 0;
}''',
    explain=[
        ("it[p].t = tim[p];", "时间维把「在场」变成偏序条件：t ≥ 当前步数 就等价于「还没被删」。"),
        ("sort(it + 1, it + n + 1, ... x.t > y.t)", "★ 按 t 降序，靠 mid 切；切出来的左半 t 全都 ≥ 右半，第一维自动成立。"),
        ("out[it[j].id] += (i - l) - sum(it[j].v);", "已插入的左半元素（p 更小）里，值比它大的个数 = 总数 − 前缀和。"),
        ("for (int k = l; k < i; ++k) add(it[k].v, -1);", "撤销。漏掉这一句，外层查询会混进不属于它的元素。"),
        ("tmp[z++] = (it[x].p < it[y].p) ? it[x++] : it[y++];", "归并按 p 升序，上一层才能用双指针一趟扫完。"),
        ("solveOnce(true);", "镜像：位置和值同时反号，「右边更小」就变成「左边更大」，代码一行不用改。"),
        ("printf(...); cur -= out[p];", "先输出再减：题目要的是删除<b>之前</b>的逆序对数。"),
    ],
    pitfalls=["先减后输出：整份答案错位一行，第一行变成删除之后的值。",
              "忘记撤销树状数组：多层累加，答案单调偏大。",
              "只统计「左边比它大」这一个方向：漏掉右边比它小的那些对，答案偏大。",
              "先按 p 归并再想用 mid 划分：mid 只能切「按 t 有序」的数组，排序必须在最外层做一次。"],
    sample="输入：\n5 4\n1 5 3 4 2\n5 1 4 2\n输出：\n5\n2\n2\n1",
)

CH = CH(
    "寒假作业", "P2717", "提高-", "https://www.luogu.com.cn/problem/P2717",
    [P("给定长度为 n 的正整数序列 a，求有多少个<b>连续</b>子序列的平均值不小于给定的 k。"),
     P("输入格式：第一行两个整数 n、k；接下来 n 行，每行一个整数，第 i 个数是 aᵢ。<br>"
       "输出格式：一行一个整数，表示答案。"),
     P("数据范围：1 ≤ n ≤ 10⁵，1 ≤ aᵢ, k ≤ 10⁴。答案最大约 n(n+1)/2 ≈ 5×10⁹，需用 64 位整数。")],
    hint=["平均值的除法不好处理：它把整数比较变成了小数比较，也破坏了“能和前缀和相减”的性质。",
          "试着把 k 从每个数里先减掉。子段 [i, j] 的平均值 ≥ k，等价于这段 (a − k) 的和 ≥ 0。",
          "对 (a − k) 做前缀和 S[0..n]。子段 [i, j] 对应一对下标 (i−1, j)，且 i−1 &lt; j。问题变成数“有多少对 S[p] ≤ S[q]”。"],
    idea=["<b>变形。</b>sum(a[i..j]) ≥ k·(j−i+1) 等价于 sum(a[i..j] − k) ≥ 0。令 bᵢ = aᵢ − k，"
          "S₀ = 0、S_x = b₁+…+b_x，则子段 [i, j] 合法 ⟺ S_j ≥ S_{i−1}。",
          "<b>数对。</b>于是答案是：数下标对 (p, q)，0 ≤ p &lt; q ≤ n，满足 S_p ≤ S_q。注意这里共有 <b>n+1</b> 个前缀和，S₀ 必须参与。",
          "<b>反过来数。</b>不满足的就是 S_p &gt; S_q 的对，即严格逆序对数 inv。总对数 C(n+1, 2)，答案 = 总对数 − inv。"
          "这样可以直接套本节模板，不必在合并里额外处理“等于”。",
          "<b>求 inv。</b>把这 n+1 个 long long 前缀和交给归并排序，用 <code>a[i] &lt;= a[j]</code> 取左边，"
          "答案 O(n log n)。数值规模：|aᵢ − k| ≤ 10⁴，n·10⁴ = 10⁹，前缀和不会超 int，但比较与相减统一用 long long 更省心。",
          "<b>为什么不能把 k 直接乘进下标。</b>常见的错法是把 S_x 写成 S_x − k·x：那等于把 k 减了两次，样例就会挂。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int n, k;
long long s[N], tmp[N], inv;          // s: 减掉 k 之后的前缀和

void msort(int l, int r) {
    if (l >= r) return;
    int mid = (l + r) >> 1;
    msort(l, mid);
    msort(mid + 1, r);

    int i = l, j = mid + 1, t = l;
    while (i <= mid && j <= r) {
        if (s[i] <= s[j]) tmp[t++] = s[i++];       // 相等不算逆序对
        else { inv += mid - i + 1; tmp[t++] = s[j++]; }
    }
    while (i <= mid) tmp[t++] = s[i++];
    while (j <= r) tmp[t++] = s[j++];
    for (int p = l; p <= r; ++p) s[p] = tmp[p];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> k;
    s[0] = 0;                                  // 空前缀，别忘了它
    for (int i = 1; i <= n; ++i) {
        long long a;
        cin >> a;
        s[i] = s[i - 1] + (a - k);             // 把“平均值 ≥ k”化成“前缀和不降”
    }

    msort(0, n);                               // n+1 个数，下标 0..n
    long long tot = (long long)(n + 1) * n / 2;
    cout << tot - inv << "\n";
    return 0;
}''',
    explain=[
        ("s[i] = s[i - 1] + (a - k)", "把 k 摊到每个元素上：sum(a) − k·len ≥ 0 等价于 sum(a − k) ≥ 0。一次前缀和就把区间条件变成两点比较。"),
        ("msort(0, n)", "0..n 共 n+1 个前缀和。写成 msort(1, n) 会漏掉所有“从第 1 个元素开始”的子段。"),
        ("s[i] <= s[j]", "取等号：S_p == S_q 表示子段和为 0，平均值恰好等于 k，是合法答案，不能算成逆序对。"),
        ("inv += mid - i + 1", "左半剩下的 i..mid 都严格大于 s[j]，一次加一整段，这是 O(n log n) 的关键。"),
        ("tot - inv", "总对数减去“S_p &gt; S_q”的对数，剩下的正是“S_p ≤ S_q”。"),
        ("(long long)(n + 1) * n / 2", "C(n+1, 2) 可达 5×10⁹，先转 long long 再乘，否则中间就溢出成负数。"),
    ],
    pitfalls=["下标只取 1..n，漏掉 S₀：所有“从第 1 个元素开始”的子段全丢 → WA，且答案恰好少若干个。",
              "取左边时漏掉等号：S_p == S_q 的对被当成逆序对减掉 → WA，测试数据里有“平均值恰好等于 k”的子段就会挂。",
              "tot 用 int 算：5×10⁹ 溢出成负数 → WA，小样例照样过。",
              "把前缀和写成 S_x − k·x：等价于把 k 减了两次，样例立刻挂——这是这道题最常见的错。",
              "忘记把 tmp 抄回 s：上层合并看到乱序段，inv 偏小 → WA。"],
)

LESSONS = [LESSON(
    111, "分治与 CDQ 思想",
    "分治的三步骤说清后，先把归并排序改造成逆序对计数器，再把同一副骨架升到三维："
    "排序管 a、归并管 b、树状数组管 c，得到 O(n log n log k) 的 CDQ 分治，"
    "顺带看清“每个答案对只在一个合并点被数一次”这条不重不漏的依据。",
    70, ["分治", "CDQ", "偏序"], "提高",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》0x30 分治：CDQ 分治与三维偏序",
          "《算法竞赛入门笔记》归并排序与逆序对一节",
          "洛谷 P1908、P3810 题解区的高赞实现"],
)]
