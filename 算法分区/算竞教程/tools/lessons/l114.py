# -*- coding: utf-8 -*-
"""第 114 节 · 数列分块：块内排序与懒标记维护"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("线段树擅长维护具备「区间可合并性」的信息（如区间和、区间最值），一旦题目要求「区间加 + 查询区间内 &gt;= c 的元素个数」或「强制在线查询静态区间众数」，左右两半无法 O(1) 合并。"
             "本节分两组展开<b>数列分块</b>：先学带修改的「块内有序副本 + 整块懒标记」（P2801 教主的魔法），再学静态在线的「块间预处理 + 散块候选合并」（P4168 蒲公英）。"))
SEC.append(Q("数列分块的核心哲学是「大段维护，局部朴素」：任意区间 [l, r] 至多覆盖 O(sqrt(n)) 个完整块，加上左右两端至多 2 个长度不超过 sqrt(n) 的不完整散块。"))

# ================================================================ 主题一：块内排序与整块懒标记
SEC.append(INTRO(
    "数列分块基础：整块打标记与散块重构骨架",
    what=[
        P("把长度为 n 的序列按块长 B 切成 <code>tot = (n + B - 1) / B</code> 段。每块 k 维护三份数据：原数组 <code>a[L[k]..R[k]]</code>、排好序的副本 <code>b[L[k]..R[k]]</code>、整块统一增量 <code>add[k]</code>，真实值始终为 <code>a[i] + add[bel[i]]</code>。"),
    ],
    can=[
        L([
            "支持区间整体加 + 查询区间内 <code>&gt;= c</code> 的个数、前驱/后继，单次修改 O(B log B + n/B)、查询 O(B + (n/B) log B)；",
            "与块间预处理范式互补，覆盖线段树难以合并的各类区间统计需求。",
        ]),
    ],
    frame=[
        C("int B = max(1, (int)sqrt(n)), tot = (n + B - 1) / B;\n"
          "for (int k = 1; k <= tot; ++k) {\n"
          "    L[k] = (k - 1) * B + 1; R[k] = min(n, k * B);\n"
          "    for (int i = L[k]; i <= R[k]; ++i) bel[i] = k, b[i] = a[i];\n"
          "    sort(b + L[k], b + R[k] + 1);\n"
          "}\n"
          "void rebuild(int k) {\n"
          "    for (int i = L[k]; i <= R[k]; ++i) b[i] = a[i];\n"
          "    sort(b + L[k], b + R[k] + 1);\n"
          "}", "建块边界与散块重构骨架"),
        T(["操作", "块内排序 + 懒标记", "块间预处理（静态在线）"],
          [["预处理复杂度", "O(n log B)", "O((n/B) · n) = O(n^2 / B)"],
           ["单次修改", "O(B log B + n/B)", "不支持（静态）"],
           ["单次查询", "O(B + (n/B) log B)", "O(B)"],
           ["典型例题", "P2801 教主的魔法", "P4168 蒲公英 / P4135 作诗"]]),
        DIAG("rangebars", cap="区间 [3, 10] 在块长 B = 3 下的整块与散块划分", n=12, items=[
            ("左散块（暴力）", 3, 3, "逐点修改并重构块 1"),
            ("整块 2（懒标记）", 4, 6, "add[2] += w，不重排"),
            ("整块 3（懒标记）", 7, 9, "add[3] += w，不重排"),
            ("右散块（暴力）", 10, 10, "逐点修改并重构块 4"),
        ], hi_label="区间拆分", note="无论原区间有多长，左右散块合计不超过 2B 个元素，中间整块不超过 n/B 个，取 B = sqrt(n) 时两者均衡。"),
    ],
    cover="覆盖：分块建块 / 散块重构 / 两种范式对比",
))

SEC.append(DERIVE(
    "为何整块加不破坏有序性，以及块内二分的块长调优",
    [P("问题：区间加之后，如何避免重排所有受影响的块？面对查询里的 <code>log B</code> 因子，块长 B 还应该机械取 <code>sqrt(n)</code> 吗？")],
    [("第一步：整块同增同减保序，仅散块需要重构副本",
      [P("对整块统一加 w 时，块内任意两元素差值不变、相对大小完全不变，因此只需 <code>add[k] += w</code>，副本 <code>b</code> 零改动；查询时只需在 <code>b[L[k]..R[k]]</code> 中二分 <code>c - add[k]</code>。"
         "只有左右至多 2 个散块被部分修改，局部破坏了块内顺序，暴力更新 <code>a[i] += w</code> 后调用 <code>rebuild</code> 重排这两块。")],
      [P("验证：一次修改耗时 O(B log B + n/B)，一次查询扫描散块 O(B) + 整块二分 O((n/B) log B)，把 O(n) 降到根号级。")]),
     ("第二步：用均值不等式精细平衡块长 B",
      [P("若修改较少、查询较多，查询耗时 O(B + (n/B) log B) 的两项在 <b>B = sqrt(n log n)</b> 处取得平衡；"
         "而在静态块间预处理中，预处理 O(n²/B) 与查询 O(mB) 平衡得 B = n/√m，同时还需兼顾前缀计数表 O((n/B)·U) 的内存上限。")],
      [P("验证：n = 10<sup>5</sup>、U = 10<sup>5</sup> 时，B = 316 使 <code>cnt[317][100005]</code> 占 127 MB 贴近红线；把 B 调大到 450，块数降到 223，内存立刻压至 89 MB 且单次查询仅扫 900 格。")]),
    ],
    [P("结论：<b>整块懒标记保序 + 散块重构副本</b> 解决带修值域统计；实际编码时结合时间平衡与内存上限反推最优块长 B。")],
    cover="覆盖：整块保序性质 / 均值不等式调块长",
    think=[
        ("在「区间加 + 块内排序」中，既然整块修改只改 add[k]，为什么散块修改后必须把 a[L[k]..R[k]] 重新拷贝到 b 再排序，而不能直接在 b 上改？",
         "结论：绝对不能在 b 上直接按原下标修改，因为排序已经打乱了原下标与 b 下标的对应关系。理由：b 数组只保留了块内元素按大小排列后的值集合，失去了「原序列第 i 个元素现在排在 b 的哪一位」的映射；修改原区间 [l, R[k]] 时，只能通过原数组 a 精确定位需要加 w 的元素，再重新拷贝并排序生成新的 b。常见错路：试图在 b 里二分找到 a[i] 改完再冒泡，代码变复杂还容易在重复元素上漏改。"),
    ],
))

SEC.append(WALK(
    "教主的魔法：区间加与查询区间 >= c 的元素个数",
    [P('例题 · 教主的魔法 · <a href="https://www.luogu.com.cn/problem/P2801" target="_blank" rel="noopener">洛谷 P2801</a> <span class="badge diff">提高+/省选-</span> —— '
       '长为 n ≤ 10<sup>6</sup> 的序列，支持 q ≤ 3000 次操作：<code>M l r w</code> 区间加 w（≤ 1000），<code>A l r c</code> 查区间内 ≥ c 的元素个数（aᵢ, c ≤ 10<sup>9</sup>）。'),
     C("输入：\n"
       "5 3\n"
       "1 2 3 4 5\n"
       "A 1 5 4\n"
       "M 3 5 1\n"
       "A 1 5 4\n\n"
       "输出：\n"
       "2\n"
       "3", "样例")],
    [("① 建块边界与初始块内排序",
      [P("取块长 <code>B = sqrt(n)</code>（n = 10<sup>6</sup> 时 B = 1000），用 <code>R[k] = min(n, k * B)</code> 截断末块，随后每块拷贝到 <code>b</code> 中排序。"),
       C("int B = max(1, (int)sqrt(n));\n"
         "int tot = (n + B - 1) / B;\n"
         "for (int k = 1; k <= tot; ++k) {\n"
         "    L[k] = (k - 1) * B + 1;\n"
         "    R[k] = min(n, k * B);\n"
         "    for (int i = L[k]; i <= R[k]; ++i) {\n"
         "        bel[i] = k;\n"
         "        b[i] = a[i];\n"
         "    }\n"
         "    sort(b + L[k], b + R[k] + 1);\n"
         "}", "建块与初始排序"),
       DIAG("flow", cap="数列分块区间加与块内二分查询流程图", items=[
           "读入操作 [l, r]，计算左块 bl = bel[l]、右块 br = bel[r]",
           {"q": "bl == br（落在同一块内）？", "yes": "暴力扫 [l, r]；若是修改则 rebuild(bl)", "no": "拆成左散块 [l, R[bl]] + 中间整块 [bl+1..br-1] + 右散块 [L[br], r]"},
           {"c": "add[k] += w; // 整块修改仅打标记", "t": "修改操作：两散块改 a[i] 后各调用一次 rebuild；整块只累加 add[k]"},
           {"c": "lower_bound(b+L[k], b+R[k]+1, c - add[k])", "t": "查询操作：两散块直接判 a[i] + add[bel[i]] >= c；整块二分 c - add[k]"},
           "汇总散块与整块计数并输出答案",
       ])],
      [P("用 <code>min(n, k * B)</code> 截断末块右端，避免把未初始化的 <code>a[n+1]</code> 排进副本。")]),
     ("② 区间加与整块二分 c - add[k] 查询",
      [P("同块 <code>bl == br</code> 单独处理；跨块时散块暴力改 <code>a</code> 并 <code>rebuild</code>、整块累加 <code>add[k]</code>；查询时散块判 <code>a[i] + add[bel[i]] &gt;= c</code>，整块二分 <code>c - add[k]</code>。"),
       C("void range_add(int l, int r, long long w) {\n"
         "    int bl = bel[l], br = bel[r];\n"
         "    if (bl == br) {\n"
         "        for (int i = l; i <= r; ++i) a[i] += w;\n"
         "        rebuild(bl);\n"
         "        return;\n"
         "    }\n"
         "    for (int i = l; i <= R[bl]; ++i) a[i] += w;\n"
         "    rebuild(bl);\n"
         "    for (int k = bl + 1; k <= br - 1; ++k) add[k] += w;\n"
         "    for (int i = L[br]; i <= r; ++i) a[i] += w;\n"
         "    rebuild(br);\n"
         "}\n\n"
         "int range_query(int l, int r, long long c) {\n"
         "    int bl = bel[l], br = bel[r], res = 0;\n"
         "    if (bl == br) {\n"
         "        for (int i = l; i <= r; ++i)\n"
         "            if (a[i] + add[bl] >= c) ++res;\n"
         "        return res;\n"
         "    }\n"
         "    for (int i = l; i <= R[bl]; ++i)\n"
         "        if (a[i] + add[bl] >= c) ++res;\n"
         "    for (int k = bl + 1; k <= br - 1; ++k) {\n"
         "        long long target = c - add[k];\n"
         "        res += (int)((b + R[k] + 1) - lower_bound(b + L[k], b + R[k] + 1, target));\n"
         "    }\n"
         "    for (int i = L[br]; i <= r; ++i)\n"
         "        if (a[i] + add[br] >= c) ++res;\n"
         "    return res;\n"
         "}", "区间加与查询 >= c")],
      [P("副本 <code>b</code> 存未加标记的基值，故整块必须二分 <code>c - add[k]</code>；<code>a, b, add</code> 均用 <code>long long</code> 防累加溢出。")]),
     ("③ 完整可编译程序（洛谷 P2801）",
      [P("组合建块、重构、区间加与区间查询得到完整 C++17 程序。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
const int MAXB = 1005;

int n, q, B, tot;
long long a[MAXN], b[MAXN], add[MAXB];
int bel[MAXN], L[MAXB], R[MAXB];

void rebuild(int k) {
    for (int i = L[k]; i <= R[k]; ++i) b[i] = a[i];
    sort(b + L[k], b + R[k] + 1);
}

void range_add(int l, int r, long long w) {
    int bl = bel[l], br = bel[r];
    if (bl == br) {
        for (int i = l; i <= r; ++i) a[i] += w;
        rebuild(bl);
        return;
    }
    for (int i = l; i <= R[bl]; ++i) a[i] += w;
    rebuild(bl);
    for (int k = bl + 1; k <= br - 1; ++k) add[k] += w;
    for (int i = L[br]; i <= r; ++i) a[i] += w;
    rebuild(br);
}

int range_query(int l, int r, long long c) {
    int bl = bel[l], br = bel[r], res = 0;
    if (bl == br) {
        for (int i = l; i <= r; ++i)
            if (a[i] + add[bl] >= c) ++res;
        return res;
    }
    for (int i = l; i <= R[bl]; ++i)
        if (a[i] + add[bl] >= c) ++res;
    for (int k = bl + 1; k <= br - 1; ++k) {
        long long target = c - add[k];
        res += (int)((b + R[k] + 1) - lower_bound(b + L[k], b + R[k] + 1, target));
    }
    for (int i = L[br]; i <= r; ++i)
        if (a[i] + add[br] >= c) ++res;
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> q)) return 0;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    B = max(1, (int)sqrt(n));
    tot = (n + B - 1) / B;
    for (int k = 1; k <= tot; ++k) {
        L[k] = (k - 1) * B + 1;
        R[k] = min(n, k * B);
        for (int i = L[k]; i <= R[k]; ++i) {
            bel[i] = k;
            b[i] = a[i];
        }
        sort(b + L[k], b + R[k] + 1);
    }
    while (q--) {
        char op;
        int l, r;
        long long x;
        cin >> op >> l >> r >> x;
        if (op == 'M') range_add(l, r, x);
        else cout << range_query(l, r, x) << '\n';
    }
    return 0;
}''', "洛谷 P2801 完整代码")],
      [P("总操作量约 3×10<sup>7</sup>，0.5 s 内稳过。若后续遇到区间覆盖赋值，散块修改前必须先下传覆盖标记。")]),
    ],
    [P("竞赛用法：「区间加/赋值 + 区间内按值域统计个数、前驱后继」直接套用块内排序副本 + 整块懒标记模板。")],
    cover="覆盖：洛谷 P2801 / 块内排序 / 整块懒标记与二分",
    tags=["模型：块内排序分块", "O(q sqrt(n) log n)", "坑：散块忘加 add[k]"],
    think=[
        ("在 P2801 的 `rebuild(bl)` 里，是否需要先把 `add[bl]` 下传到 `a[L[bl]..R[bl]]` 并把 `add[bl]` 清零？",
         "结论：对于纯区间加法不需要下传，但对于区间赋值覆盖或区间乘加则必须先下传。理由：区间加法满足交换律与可加性，给块内部分元素加 w 与全块统一加 add[bl] 互不影响，真实值依然保持 `a[i] + add[bl]`；但若存在区间覆盖赋值 `cov[bl]`，散块只覆盖一半元素时，另一半必须先把旧 `cov[bl]` 落地到 `a[i]` 才能区分新旧值。常见错路：在区间加里多此一举下传却忘了清零 `add[bl]`，导致整块元素凭空多加了一倍。"),
    ],
))

# ================================================================ 主题二：静态在线块间预处理
SEC.append(INTRO(
    "静态块间预处理：整块查表 + 散块候选合并",
    what=[
        P("针对「不带修改、强制在线、不可 O(1) 合并」的区间统计（如区间众数、出现正偶数次的种数），预处理全部块对 <code>(i, j)</code> 的整块答案 <code>mode[i][j]</code>，以及前 k 块每种值出现次数的前缀表 <code>cnt[k][v]</code>。"),
    ],
    can=[
        L([
            "在线 O(B) 回答单次询问（预处理 O(n²/B)），突破莫队必须离线与线段树必须可合并的双重限制；",
            "配合散块临时桶 <code>tmp[]</code> 与逐点撤销清零，确保总时间严格落在根号级。",
        ]),
    ],
    frame=[
        T(["预计算表", "含义与查询方式", "时空开销（B ≈ √n）"], [
            ["<code>cnt[k][v]</code>", "前 k 块中值 v 的出现次数；整块 <code>[bl+1, br-1]</code> 出现次数 = <code>cnt[br-1][v] - cnt[bl][v]</code>（O(1)）", "空间 O((n/B)·U)，时间 O(n·U/B)"],
            ["<code>mode[i][j]</code>", "第 i 块到第 j 块的区间最小众数；枚举左块 i 向右扫描一遍填完所有 j ≥ i", "空间 O((n/B)²)，时间 O(n²/B)"],
        ]),
        DIAG("compare", cap="数列分块 vs 线段树：如何做数据结构选型",
             left=("数列分块", [
                 "单次 O(sqrt(n))，通常适合 n <= 1e5 ~ 2e5（或 q 较小）",
                 "不要求信息可 O(1) 合并（众数、块内排序二分皆可）",
                 "代码直观，整块懒标记与散块暴力逻辑分离",
                 "可通过调块长 B 在预处理、查询、内存间灵活权衡",
             ]),
             right=("线段树", [
                 "单次 O(log n)，轻松承载 n, q <= 5e5 ~ 1e6",
                 "强依赖 pushup 合并性（左右子区间须快速合成父区间）",
                 "多懒标记复合下传时细节密集，容易写错优先级",
                 "空间固定 4n，对不可合并问题（如在线众数）无能为力",
             ]),
             note="能用线段树合并的问题优先线段树（更快）；一旦信息不可快速合并且要求在线，数列分块是最稳的根号工具。"),
    ],
    cover="覆盖：静态块间预处理 / cnt 与 mode 表 / 分块 vs 线段树",
))

SEC.append(DERIVE(
    "为何区间众数候选集只需「中间整块众数 ∪ 两散块」",
    [P("问题：区间 <code>[l, r]</code> 内可能有多达 n 种数字，为什么在线回答众数时只检查至多 2B + 1 个候选值就绝对不会漏掉真正的答案？")],
    [("第一步：排除未在散块出现过的非整块众数",
      [P("任取既不是中间整块 <code>[bl+1, br-1]</code> 最小众数 <code>best</code>、又未在左右两散块出现过的数值 x。由于 x 在散块出现 0 次，它在整个 <code>[l, r]</code> 中的总次数就等于它在中间整块中的次数，必然 ≤ <code>best</code> 的整块次数（且次数相等时 <code>best &lt; x</code>）。"
         "因此能击败或追平 <code>best</code> 的元素，<b>只可能出现在左右两个散块之中</b>（数量至多 2B 个）。")],
      [P("验证：只需借 <code>cnt[br-1][v] - cnt[bl][v] + tmp[v]</code> 算出 <code>best</code> 与每个散块元素的总出现次数，O(B) 即可精确比较。")]),
     ("第二步：守住相邻块边界与临时桶清零铁律",
      [P("当 <code>bl + 1 &gt;= br</code>（同块或相邻块）时，中间整块区间 <code>[bl+1, br-1]</code> 为空，必须直接暴力扫描 <code>[l, r]</code>。"
         "同时，无论预处理还是每次查询结束，清理 <code>tmp[]</code> 必须按本次访问过的下标逐个置 0，严禁 <code>memset</code>。")],
      [P("验证：漏判 <code>bl + 1 == br</code> 会访问倒置区间导致计数为负；查询内 <code>memset</code> 会把时间退化到 O(m·U) TLE。")]),
    ],
    [P("结论：<b>候选集 = {mode[bl+1][br-1]} ∪ 左右散块</b>，配合 <code>bl + 1 &gt;= br</code> 暴力特判与逐点清零，在线查询严格 O(B)。")],
    cover="覆盖：众数候选集证明 / 相邻块特判 / 逐点清零",
    think=[
        ("静态区间众数查询 [l, r] 时，如果 l 和 r 恰好落在同一块或相邻两块（没有中间整块），可以直接套用「中间整块 + 散块」公式吗？",
         "结论：必须单独特判 `bl == br` 或 `bl + 1 == br` 直接暴力扫 `[l, r]`，不能硬套整块下标。理由：当 `bl + 1 > br - 1` 时，中间整块区间 `[bl + 1, br - 1]` 为空，若不特判直接访问 `mode[bl + 1][br - 1]` 或做 `cnt[br - 1][v] - cnt[bl][v]`，会读到非法倒置区间导致负数或脏数据。常见错路：只判了 `bl == br` 却漏判 `bl + 1 == br`，结果在相邻块查询时出现数组越界或计数变负。"),
    ],
))

SEC.append(WALK(
    "用法 · 静态在线区间众数：块间预处理 + 散块候选合并",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4168" target="_blank" rel="noopener">洛谷 P4168 [Violet] 蒲公英</a> <span class="badge diff">省选/NOI-</span> —— '
       '长为 n ≤ 4×10<sup>4</sup> 的序列，m ≤ 5×10<sup>4</sup> 次强制在线询问（用 <code>lastans</code> 解密），求区间最小众数（次数并列取数值最小）。'),
     C("输入：\n"
       "6 3\n"
       "1 2 3 2 1 2\n"
       "1 5\n"
       "3 6\n"
       "1 5\n\n"
       "输出：\n"
       "1\n"
       "2\n"
       "1", "样例（含在线解密）")],
    [("① 离散化 + O(n sqrt(n)) 预处理 cnt 与 mode 表",
      [P("先将原序列离散化到 <code>1..U</code>（保留还原表 <code>orig[]</code>）；逐块继承累加前缀表 <code>cnt[k][v]</code>，再枚举左块 i 向右扫描填满 <code>mode[i][j]</code> 并逐点清空 <code>tmp[]</code>。"),
       C("for (int k = 1; k <= tot; ++k) {\n"
         "    for (int v = 1; v <= U; ++v) cnt[k][v] = cnt[k - 1][v];\n"
         "    for (int i = L[k]; i <= R[k]; ++i) ++cnt[k][a[i]];\n"
         "}\n"
         "for (int i = 1; i <= tot; ++i) {\n"
         "    int best = 0, best_cnt = 0;\n"
         "    for (int j = i; j <= tot; ++j) {\n"
         "        for (int p = L[j]; p <= R[j]; ++p) {\n"
         "            int v = a[p];\n"
         "            int c = ++tmp[v];\n"
         "            if (c > best_cnt || (c == best_cnt && v < best)) {\n"
         "                best_cnt = c; best = v;\n"
         "            }\n"
         "        }\n"
         "        mode[i][j] = best;\n"
         "    }\n"
         "    for (int p = L[i]; p <= n; ++p) tmp[a[p]] = 0;\n"
         "}", "O(n sqrt(n)) 预处理前缀块与众数表")],
      [P("每轮结束按 <code>p = L[i]..n</code> 逐点清零 <code>tmp[a[p]]</code>，避免 <code>memset</code> 扫完整值域。")]),
     ("② 在线 O(B) 查询：先填散块 tmp[]，再统一比较候选",
      [P("<code>bl + 1 &gt;= br</code> 直接暴力扫 <code>[l, r]</code>；否则先把两散块全部累加进 <code>tmp[]</code>，再取 <code>best = mode[bl+1][br-1]</code> 及其完整次数 <code>cnt[br-1][best] - cnt[bl][best] + tmp[best]</code>，逐个比较散块候选后清空 <code>tmp[]</code>。"),
       C("int query(int l, int r) {\n"
         "    int bl = bel[l], br = bel[r];\n"
         "    if (bl + 1 >= br) {\n"
         "        int best = 0, best_cnt = 0;\n"
         "        for (int i = l; i <= r; ++i) {\n"
         "            int v = a[i], c = ++tmp[v];\n"
         "            if (c > best_cnt || (c == best_cnt && v < best)) {\n"
         "                best_cnt = c; best = v;\n"
         "            }\n"
         "        }\n"
         "        for (int i = l; i <= r; ++i) tmp[a[i]] = 0;\n"
         "        return best;\n"
         "    }\n"
         "    for (int i = l; i <= R[bl]; ++i) ++tmp[a[i]];\n"
         "    for (int i = L[br]; i <= r; ++i) ++tmp[a[i]];\n"
         "    int best = mode[bl + 1][br - 1];\n"
         "    int best_cnt = cnt[br - 1][best] - cnt[bl][best] + tmp[best];\n"
         "    auto check = [&](int v) {\n"
         "        int c = cnt[br - 1][v] - cnt[bl][v] + tmp[v];\n"
         "        if (c > best_cnt || (c == best_cnt && v < best)) {\n"
         "            best_cnt = c; best = v;\n"
         "        }\n"
         "    };\n"
         "    for (int i = l; i <= R[bl]; ++i) check(a[i]);\n"
         "    for (int i = L[br]; i <= r; ++i) check(a[i]);\n"
         "    for (int i = l; i <= R[bl]; ++i) tmp[a[i]] = 0;\n"
         "    for (int i = L[br]; i <= r; ++i) tmp[a[i]] = 0;\n"
         "    return best;\n"
         "}", "O(B) 候选合并查询")],
      [P("先填满 <code>tmp[]</code> 再初始化 <code>best_cnt</code>，能确保若 <code>best</code> 也在散块出现过，它的散块次数不会被漏加。")]),
     ("③ 完整可编译程序（洛谷 P4168）",
      [P("在线解密公式 <code>l = (1LL * l0 + lastans - 1) % n + 1</code>（防 10<sup>9</sup> 级原值相加溢 int），若 <code>l &gt; r</code> 则交换，输出还原原值 <code>orig[best - 1]</code>。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 40005;
const int MAXB = 210;

int n, m, U, B, tot;
int a[MAXN], bel[MAXN], L[MAXB], R[MAXB];
int cnt[MAXB][MAXN], mode[MAXB][MAXB], tmp[MAXN];
vector<int> orig;

int query(int l, int r) {
    int bl = bel[l], br = bel[r];
    if (bl + 1 >= br) {
        int best = 0, best_cnt = 0;
        for (int i = l; i <= r; ++i) {
            int v = a[i], c = ++tmp[v];
            if (c > best_cnt || (c == best_cnt && v < best)) {
                best_cnt = c;
                best = v;
            }
        }
        for (int i = l; i <= r; ++i) tmp[a[i]] = 0;
        return best;
    }
    for (int i = l; i <= R[bl]; ++i) ++tmp[a[i]];
    for (int i = L[br]; i <= r; ++i) ++tmp[a[i]];
    int best = mode[bl + 1][br - 1];
    int best_cnt = cnt[br - 1][best] - cnt[bl][best] + tmp[best];
    auto check = [&](int v) {
        int c = cnt[br - 1][v] - cnt[bl][v] + tmp[v];
        if (c > best_cnt || (c == best_cnt && v < best)) {
            best_cnt = c;
            best = v;
        }
    };
    for (int i = l; i <= R[bl]; ++i) check(a[i]);
    for (int i = L[br]; i <= r; ++i) check(a[i]);
    for (int i = l; i <= R[bl]; ++i) tmp[a[i]] = 0;
    for (int i = L[br]; i <= r; ++i) tmp[a[i]] = 0;
    return best;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    orig.resize(n);
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        orig[i - 1] = a[i];
    }
    sort(orig.begin(), orig.end());
    orig.erase(unique(orig.begin(), orig.end()), orig.end());
    U = (int)orig.size();
    for (int i = 1; i <= n; ++i) {
        a[i] = (int)(lower_bound(orig.begin(), orig.end(), a[i]) - orig.begin()) + 1;
    }

    B = max(1, (int)sqrt(n));
    tot = (n + B - 1) / B;
    for (int k = 1; k <= tot; ++k) {
        L[k] = (k - 1) * B + 1;
        R[k] = min(n, k * B);
        for (int i = L[k]; i <= R[k]; ++i) bel[i] = k;
        for (int v = 1; v <= U; ++v) cnt[k][v] = cnt[k - 1][v];
        for (int i = L[k]; i <= R[k]; ++i) ++cnt[k][a[i]];
    }
    for (int i = 1; i <= tot; ++i) {
        int best = 0, best_cnt = 0;
        for (int j = i; j <= tot; ++j) {
            for (int p = L[j]; p <= R[j]; ++p) {
                int v = a[p], c = ++tmp[v];
                if (c > best_cnt || (c == best_cnt && v < best)) {
                    best_cnt = c;
                    best = v;
                }
            }
            mode[i][j] = best;
        }
        for (int p = L[i]; p <= n; ++p) tmp[a[p]] = 0;
    }

    int lastans = 0;
    while (m--) {
        int l0, r0;
        cin >> l0 >> r0;
        int l = (int)((1LL * l0 + lastans - 1) % n) + 1;
        int r = (int)((1LL * r0 + lastans - 1) % n) + 1;
        if (l > r) swap(l, r);
        lastans = orig[query(l, r) - 1];
        cout << lastans << '\n';
    }
    return 0;
}''', "洛谷 P4168 在线区间众数完整代码")],
      [P("总时间 O((n + m) sqrt(n))，空间 O(n sqrt(n)) ≈ 33 MB；解密处转 <code>long long</code> 是关键防 RE 细节。")]),
    ],
    [P("竞赛用法：强制在线 + 不可合并的静态区间统计标准解法；空间极紧时可用 <code>vector&lt;int&gt; pos[v]</code> + 二分替代 <code>cnt[k][v]</code> 将空间压到 O(n)。")],
    cover="覆盖：在线静态众数 / 洛谷 P4168 / 整块预处理与散块合并",
    tags=["模型：块间预处理分块", "O((n+m)sqrt(n))", "坑：解密溢出与 tmp 清空"],
    think=[
        ("如果在 P4168 中把 `cnt[k][v]` 去掉，改用 `vector<int> pos[v]` 存每种值的出现下标并用 `upper_bound - lower_bound` 查它在 [l, r] 里的次数，时间与空间会怎么变化？",
         "结论：空间从 O(n sqrt(n)) 降为 O(n)，时间从 O((n + m) sqrt(n)) 变为 O(n sqrt(n) + m sqrt(n) log n)，可通过适当调小块长缓解。理由：每次查询枚举至多 2B 个散块元素做两次二分耗 O(B log n)，而预处理块对众数仍需 O(n^2 / B)，取 B = sqrt(n / log n) 可使总复杂度优化为 O(n sqrt(n log n))。常见错路：只用 pos[v] 却忘了仍需维护 mode[i][j]，结果退化成每次枚举全值域。"),
    ],
))

# ---------------------------------------------------------------- 易错与动手复现
SEC.append(WARN("数列分块最容易犯的 4 个错", [
    "<b>错 1：同一块或相邻块未特判。</b>区间加时若 `bl == br` 却落入双散块代码，会把同一块重构两遍且漏改或重复改；静态预计算时若 `bl + 1 == br` 未特判，会非法查询倒置块区间 `[bl + 1, br - 1]`。",
    "<b>错 2：清空临时桶用 `memset(tmp, 0, sizeof(tmp))`。</b>每次查询都会调用一次，总时间瞬间退化为 O(m · U) TLE；必须只遍历散块中实际访问过的元素逐个置 0。",
    "<b>错 3：块数数组 `MAXB` 开小或整除向上取整写错。</b>总块数是 `tot = (n + B - 1) / B`（比 `n / B` 多 1），且如果手动把 `B` 调小（如 B = 200），`tot` 会大于 `sqrt(n)`，必须按 `MAXN / B + 5` 开足 `MAXB`。",
    "<b>错 4：在线解密忘记开 `long long` 或漏做 `if (l &gt; r) swap(l, r)`。</b>当原始元素值达 1e9 时，`l0 + lastans` 会超过 `int` 上限变成负数，导致取模结果非法 RE。",
]))

SEC.append(REPRO(
    "独立默写 P2801（块内排序 + 懒标记）与 P4168（在线众数预处理），重点检验块边界 `L[k]`、`R[k]`、`tot` 和散块清理逻辑。",
    "给 P4168 构造 n = 10、B = 3 的边界测试（包含单点询问 l = r、跨单块边界的相邻块询问、所有元素全相同以及全不相同），与 O(nm) 暴力对拍 1000 组。",
))

# ---------------------------------------------------------------- 数学补给
M = MATH("根号平衡的均值不等式与块长调参", [
    P("设修改或预处理的代价形如 A · (n / B) + C · B，由均值不等式可知，当 A · (n / B) = C · B 即 B = sqrt(A n / C) 时，总代价取最小值 2 sqrt(A C n)。"),
    P("在 P2801 中，若查询次数远多于修改次数，单次查询的耗时约为 c_1 · B + c_2 · (n / B) log_2 B。若盲目取 B = sqrt(n)，整块二分项会多出一个约 10 倍的 log_2 B 因子；把 B 调大至约 sqrt(n log_2 n) / 2，往往能让实测速度提升 2~3 倍。"),
    P("在静态预计算模型（P4168、P4135）中，预处理耗时 O(n^2 / B)，m 次查询耗时 O(m B)，空间占用 O((n / B) · U)。此时不仅要让 n^2 / B 与 m B 平衡，还要确保 4 · (n / B) · U 不超过题目内存限制（例如 128 MB）。"),
])

# ---------------------------------------------------------------- 自测清单
CHECK = [
    "能独立写出分块边界初始化 `bel[i]`、`L[k]`、`R[k]` 及 `bl == br` 特判，做到零越界。",
    "能说清为什么整块加不破坏块内有序性，而散块修改必须基于原数组 `a` 重构副本 `b`。",
    "能证明静态在线区间众数只需在「中间整块众数」与「左右散块元素」中取候选，并会控制 `cnt[k][v]` 的空间开销。",
]

# ---------------------------------------------------------------- 挑战题 1：P3870
CH1 = CH(
    "[TJOI2009] 开关（区间翻转与计数）", "P3870", "普及+/提高",
    "https://www.luogu.com.cn/problem/P3870",
    [P("有 n 盏排成一排的灯（1 &lt;= n &lt;= 1e5），初始全灭（状态 0）。执行 m 次操作（1 &lt;= m &lt;= 1e5）：`0 l r` 把区间 [l, r] 内每盏灯的状态取反（开变关，关变开）；`1 l r` 询问区间 [l, r] 内当前有多少盏灯亮着。")],
    sample="输入：\n4 5\n0 1 2\n0 2 4\n1 2 3\n0 2 4\n1 1 4\n\n输出：\n1\n2",
    hint=[
        "每块维护两个数：翻转懒标记 `rev[k] ∈ {0, 1}`，以及该块当前亮灯总数 `sum[k]`。",
        "整块翻转时 `rev[k] ^= 1`，亮灯数瞬间变成什么？散块单点翻转时，根据该点翻转后的真实状态 `a[i] ^ rev[k]` 来增减 `sum[k]` 即可，无需重扫整块。",
    ],
    idea=[
        "按块长 B = sqrt(n) 分块，每块维护翻转标记 `rev[k]`（0 未翻、1 已翻）与当前真实亮灯数 `sum[k]`。",
        "整块翻转：`rev[k] ^= 1; sum[k] = (R[k] - L[k] + 1) - sum[k];`，O(1) 完成。",
        "散块翻转单个位置 i：先令 `a[i] ^= 1`，若翻转后真实状态 `(a[i] ^ rev[k]) == 1`，说明由灭变亮，`++sum[k]`；否则 `--sum[k]`。",
        "查询 [l, r]：整块直接加 `sum[k]`，散块逐点累加 `a[i] ^ rev[bel[i]]`。总复杂度 O(m sqrt(n))，空间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXB = 350;

int n, m, B, tot;
int a[MAXN], bel[MAXN], L[MAXB], R[MAXB], rev[MAXB], sum[MAXB];

inline void flip_pt(int i) {
    int k = bel[i];
    a[i] ^= 1;
    if (a[i] ^ rev[k]) ++sum[k];
    else --sum[k];
}

void range_flip(int l, int r) {
    int bl = bel[l], br = bel[r];
    if (bl == br) {
        for (int i = l; i <= r; ++i) flip_pt(i);
        return;
    }
    for (int i = l; i <= R[bl]; ++i) flip_pt(i);
    for (int k = bl + 1; k <= br - 1; ++k) {
        rev[k] ^= 1;
        sum[k] = (R[k] - L[k] + 1) - sum[k];
    }
    for (int i = L[br]; i <= r; ++i) flip_pt(i);
}

int range_sum(int l, int r) {
    int bl = bel[l], br = bel[r], res = 0;
    if (bl == br) {
        for (int i = l; i <= r; ++i) res += (a[i] ^ rev[bl]);
        return res;
    }
    for (int i = l; i <= R[bl]; ++i) res += (a[i] ^ rev[bl]);
    for (int k = bl + 1; k <= br - 1; ++k) res += sum[k];
    for (int i = L[br]; i <= r; ++i) res += (a[i] ^ rev[br]);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    B = max(1, (int)sqrt(n));
    tot = (n + B - 1) / B;
    for (int k = 1; k <= tot; ++k) {
        L[k] = (k - 1) * B + 1;
        R[k] = min(n, k * B);
        for (int i = L[k]; i <= R[k]; ++i) bel[i] = k;
    }
    while (m--) {
        int op, l, r;
        cin >> op >> l >> r;
        if (op == 0) range_flip(l, r);
        else cout << range_sum(l, r) << '\n';
    }
    return 0;
}''',
    explain=[
        ("if (a[i] ^ rev[k]) ++sum[k]; else --sum[k];", "因为 `sum[k]` 始终存该块的真实亮灯数，翻转 `a[i]` 后直接检查真实状态即可 O(1) 同步维护 `sum[k]`。"),
        ("sum[k] = (R[k] - L[k] + 1) - sum[k];", "整块长度必须用 `R[k] - L[k] + 1` 而不能写死 `B`，否则最后一块不满 B 时计数出错。"),
    ],
    pitfalls=[
        "把整块长度写死成 `B` 是最常见错误，遇到最后一块不满 B 时亮灯数直接算多。",
        "散块更新 `sum[k]` 时忘记异或 `rev[k]`，会导致被翻转过的块里增减方向正好相反。",
    ],
)

# ---------------------------------------------------------------- 挑战题 2：P4135
CH2 = CH(
    "作诗（在线区间出现正偶数次的元素种数）", "P4135", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P4135",
    [P("给定长度为 n 的序列 a[1..n]（1 &lt;= a_i &lt;= c），进行 m 次强制在线询问（1 &lt;= n, c, m &lt;= 1e5）。每次读入 l'、r'，解密方式为 l = (l' + ans) % n + 1、r = (r' + ans) % n + 1（若 l &gt; r 则交换，初始 ans = 0），求区间 [l, r] 中出现次数为「正偶数」（2, 4, 6, ...）的不同数字种数。")],
    sample="输入：\n5 3 5\n1 2 2 3 1\n0 4\n1 2\n2 2\n2 3\n3 5\n\n输出：\n2\n0\n0\n0\n1",
    hint=[
        "与 P4168 蒲公英同属静态在线分块：预处理前缀块计数 `cnt[k][v]` 与整块区间答案 `f[i][j]`。",
        "把散块元素逐个并入中间整块 [bl+1, br-1] 时，某个元素 v 当前累计次数为 `cur = (cnt[br-1][v] - cnt[bl][v]) + tmp[v]`。把它再加 1 次后，哪些 `cur` 会让答案 +1，哪些会让答案 -1？",
    ],
    idea=[
        "为防止 `cnt[tot][c]` 超过 128 MB，取块长 B = 450，则块数 tot &lt;= 223，`cnt[230][100005]` 仅占约 92 MB。",
        "预处理：逐块累加前缀计数 `cnt[k][v]`；对每个左块 i 向右扫描，用临时桶统计偶次种数并填表 `f[i][j]`（出现次数从奇变偶答案 +1，从正偶变奇答案 -1）。",
        "查询 [l, r]：若 `bl + 1 &gt;= br` 暴力扫 `[l, r]`；否则先令 `res = f[bl + 1][br - 1]`，再逐个扫描两散块中的元素 v：设当前已计入次数 `cur = cnt[br - 1][v] - cnt[bl][v] + tmp[v]`，若 `cur &gt; 0 &amp;&amp; cur % 2 == 0` 则新加一次变为奇数 `res--`，若 `cur % 2 == 1` 则新加一次变为正偶数 `res++`（cur == 0 变 1 不变），最后 `++tmp[v]`。扫完后逐个清零 `tmp[]`。总复杂度 O((n/B)·n + m·B)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXB = 240;

int n, c, m, B, tot;
int a[MAXN], bel[MAXN], L[MAXB], R[MAXB];
int cnt[MAXB][MAXN], f[MAXB][MAXB], tmp[MAXN];

int query(int l, int r) {
    int bl = bel[l], br = bel[r];
    if (bl + 1 >= br) {
        int res = 0;
        for (int i = l; i <= r; ++i) {
            int v = a[i];
            if (tmp[v] > 0 && (tmp[v] & 1) == 0) --res;
            else if (tmp[v] & 1) ++res;
            ++tmp[v];
        }
        for (int i = l; i <= r; ++i) tmp[a[i]] = 0;
        return res;
    }
    int res = f[bl + 1][br - 1];
    auto add_val = [&](int v) {
        int cur = cnt[br - 1][v] - cnt[bl][v] + tmp[v];
        if (cur > 0 && (cur & 1) == 0) --res;
        else if (cur & 1) ++res;
        ++tmp[v];
    };
    for (int i = l; i <= R[bl]; ++i) add_val(a[i]);
    for (int i = L[br]; i <= r; ++i) add_val(a[i]);
    for (int i = l; i <= R[bl]; ++i) tmp[a[i]] = 0;
    for (int i = L[br]; i <= r; ++i) tmp[a[i]] = 0;
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> c >> m)) return 0;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    B = max(1, min(n, 450));
    tot = (n + B - 1) / B;
    for (int k = 1; k <= tot; ++k) {
        L[k] = (k - 1) * B + 1;
        R[k] = min(n, k * B);
        for (int i = L[k]; i <= R[k]; ++i) bel[i] = k;
        for (int v = 1; v <= c; ++v) cnt[k][v] = cnt[k - 1][v];
        for (int i = L[k]; i <= R[k]; ++i) ++cnt[k][a[i]];
    }
    for (int i = 1; i <= tot; ++i) {
        int res = 0;
        for (int j = i; j <= tot; ++j) {
            for (int p = L[j]; p <= R[j]; ++p) {
                int v = a[p];
                if (tmp[v] > 0 && (tmp[v] & 1) == 0) --res;
                else if (tmp[v] & 1) ++res;
                ++tmp[v];
            }
            f[i][j] = res;
        }
        for (int p = L[i]; p <= n; ++p) tmp[a[p]] = 0;
    }

    int lastans = 0;
    while (m--) {
        int l0, r0;
        cin >> l0 >> r0;
        int l = (l0 + lastans) % n + 1;
        int r = (r0 + lastans) % n + 1;
        if (l > r) swap(l, r);
        lastans = query(l, r);
        cout << lastans << '\n';
    }
    return 0;
}''',
    explain=[
        ("B = max(1, min(n, 450));", "把块长略调大至 450，将块数压到 223 以内，既稳控 `cnt[240][100005]` 在 96 MB 以内，又兼顾预处理与查询速度。"),
        ("if (cur > 0 && (cur & 1) == 0) --res; else if (cur & 1) ++res;", "用增量转移处理奇偶切换：0 变 1 不动，奇变正偶 +1，正偶变奇 -1，即使同一数字在散块中出现多次也完全精确。"),
    ],
    pitfalls=[
        "忘记判断 `cur > 0` 会把「从 0 次变成 1 次」误判为「从偶数变成奇数」，导致答案凭空多减 1。",
        "本题解密公式是 `(l0 + lastans) % n + 1`（没有 `- 1`），与 P4168 不同，读题时务必核对公式细节。",
    ],
)

LESSONS = [LESSON(
    114, "数列分块：块内排序与懒标记维护",
    "掌握数列分块的两大核心范式——「块内有序副本 + 懒标记」与「静态整块预处理 + 散块候选合并」，理解块长平衡与内存控制。",
    75, ["数列分块", "块内排序", "懒标记"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 分块思想", "hzwer 数列分块入门 1–9", "《算法竞赛进阶指南》· 分块"],
)]
