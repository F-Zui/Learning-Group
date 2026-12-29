# -*- coding: utf-8 -*-
"""第 94 节 · 倍增与 ST 表"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P("倍增只有一个动作：<b>先把“走 2<sup>k</sup> 步之后到哪”全部算出来，再把任意步数拆成二进制去拼。</b>"
             "正整数的二进制分解唯一，因此 <code>10⁵</code> 步最多拆成 17 段，每段长度都是 2 的幂。"
             "本节按两组主题闭环：<b>① lg 查表与静态区间最值（ST 表）</b> → <b>② 树上倍增跳表与最近公共祖先（LCA）</b>。"))

SEC.append(Q("ST 表 = 预处理所有长度是 2 的幂的区间 + 每次查询用两段这样的区间拼出目标区间。"
             "建表 O(n log n)，查询 O(1)，代价是只能用于 max、min、gcd 这类“重复算不影响结果”的运算。"))

SEC.append(T(["要做的事", "数据规模", "做法", "复杂度"], [
    ["静态区间最值（ST 表）", "n ≤ 10<sup>5</sup>，m ≤ 2×10<sup>6</sup>", "倍增预处理 2 的幂长度区间", "建表 O(n log n)，单次 O(1)"],
    ["树上两点 LCA（倍增）", "n, m ≤ 5×10<sup>5</sup>", "up[k][v] 跳 2<sup>k</sup> 级祖先", "预处理 O(n log n)，单次 O(log n)"],
    ["树上第 k 级祖先", "n, m ≤ 5×10<sup>5</sup>", "把 k 按二进制拆开跳", "单次 O(log n)"],
    ["快速幂的指数拆分（第 40 节）", "b ≤ 10<sup>18</sup>", "同一个思想，底数平方递推", "单次 O(log b)"],
]))

# ================================================================ 主题 1：lg 预处理表与 ST 表
SEC.append(INTRO(
    "ST 表与 lg 查表：预处理 2 的幂长度区间实现 O(1) RMQ",
    what=[P("<code>lg2v[i] = ⌊log₂ i⌋</code> 用四行递推预处理区间长度对应的层号；"
            "<code>st[k][i]</code> 存储以 <code>i</code> 为左端点、长度恰好为 <code>2^k</code> 的区间 <code>[i, i + 2^k - 1]</code> 的答案（第 0 层即原数组）。")],
    can=[L([
        "对满足<b>结合律且幂等</b>（<code>max / min / gcd / 按位或 / 按位与</code>）的静态区间询问，<code>O(n log n)</code> 建表、<code>O(1)</code> 单次查询；",
        "轻松抗住 <code>m = 2×10⁶</code> 次密集询问（无修改场景下比线段树快一个 log 常数）；",
        "第一维放层号 <code>st[K][N]</code> 使查询时同行地址连续，缓存命中率更高。",
    ])],
    frame=[
        C("lg2v[1] = 0;\n"
          "for (int i = 2; i <= n; ++i) lg2v[i] = lg2v[i >> 1] + 1;\n\n"
          "for (int k = 1; (1 << k) <= n; ++k)\n"
          "    for (int i = 1; i + (1 << k) - 1 <= n; ++i)\n"
          "        st[k][i] = max(st[k - 1][i], st[k - 1][i + (1 << (k - 1))]);\n\n"
          "int query(int l, int r) {\n"
          "    int k = lg2v[r - l + 1];\n"
          "    return max(st[k][l], st[k][r - (1 << k) + 1]);\n"
          "}", "lg 预处理与 ST 表最小框架"),
        T(["量 / 约束", "含义与避坑要求"], [
            ["lg2v[1] = 0", "循环必须从 i = 2 开始；数组开到 n + 1，别用浮点 log2()（慢且对 2 的幂可能截断少 1）"],
            ["K 层数上限", "需满足 2^(K-1) ≥ n：n = 10⁵ 时 ⌊log₂ n⌋ = 16，需开 K = 17（0..16 共 17 层）"],
            ["两处 +1 边界", "长度写 r - l + 1，右段起点写 r - (1 << k) + 1，缺一即漏覆盖或越界"],
            ["适用运算", "仅限幂等运算（max/min/gcd/|/&）；求和、乘积、异或会被重叠部分算两遍而 WA"],
        ]),
        DIAG("array", cap="lg[0..8] 的实际取值：下标是区间长度，值是层号",
             cells=["0", "0", "1", "1", "2", "2", "2", "2", "3"], idx=True,
             hl=[4, 8], marks={0: "不用", 1: "2^0", 4: "2^2", 8: "2^3"},
             note="长度翻倍层号才 +1：lg[4] = 2、lg[8] = 3；长度 7 查到 lg[7] = 2，两段长 4 的区间就够盖住它。"),
    ],
    cover="覆盖：lg 查表 / st[k][i] 结构 / 幂等性适用范围",
))

SEC.append(DERIVE(
    "为什么 ST 表既能 O(1) 查任意区间，又只支持幂等运算",
    [P("问题：静态区间最值询问达到 <code>m = 2×10⁶</code> 时，每次扫区间 <code>O(n)</code> 必 TLE，存下全部 <code>O(n²)</code> 区间又装不下。"
       "只存 <code>O(n log n)</code> 个 2 的幂长度区间，凭什么能 O(1) 覆盖任意询问 <code>[l, r]</code>？")],
    [("第一步：四行整数递推算层号，避开浮点 log2 误差与开销",
      [P("<code>⌊log₂ i⌋</code> 即 <code>i</code> 的二进制位数减 1，对 <code>i ≥ 2</code> 恒满足 <code>⌊log₂ i⌋ = ⌊log₂⌊i/2⌋⌋ + 1</code>，因此 <code>lg2v[i] = lg2v[i &gt;&gt; 1] + 1</code> 可 <code>O(n)</code> 精确打出整张表。")],
      [P("验证：<code>(int)log2(8)</code> 在浮点精度扰动下可能得到 <code>2.9999999</code> 转成 2 查错层，而查表既绝对精确又只是一次数组访问。")]),
     ("第二步：倍增劈半建表，把 2^k 拆成两段 2^(k-1)",
      [P("长度为 <code>2^k</code> 的区间 <code>[i, i + 2^k - 1]</code> 从中点一分为二，恰好是左半段 <code>st[k-1][i]</code> 与右半段 <code>st[k-1][i + 2^(k-1)]</code>，一行 <code>max</code> 合成，共 <code>⌊log₂ n⌋ + 1</code> 层，空间仅 <code>O(n log n)</code>（<code>n = 10⁵</code> 时约 6.8 MB）。")],
      [P("验证：建表内层循环必须检查右端点 <code>i + (1 &lt;&lt; k) - 1 &lt;= n</code>，避免越界踩坏相邻数组。")]),
     ("第三步：两段必覆盖证明与幂等性约束",
      [P("令 <code>len = r - l + 1</code>、<code>k = ⌊log₂ len⌋</code>，有 <code>2^k ≤ len &lt; 2^(k+1)</code>。左段 <code>[l, l + 2^k - 1]</code> 与右段 <code>[r - 2^k + 1, r]</code> 均落在 <code>[l, r]</code> 内；"
         "若两段间有缺口则 <code>len &gt; 2^(k+1)</code> 矛盾，故两段必定完全覆盖且至多重叠 <code>2^(k+1) - len</code> 个元素。")],
      [P("验证：重叠部分会被计算两次，因此运算必须满足<b>幂等性</b>（<code>a ⊕ a = a</code>，如 <code>max / min / gcd</code>）；换成加法会把重叠段多加一遍导致 WA。")])],
    [P("<b>ST 表 = lg 查表 + 2 的幂劈半建表 + 两段重叠拼接</b>，实现 <code>O(n log n)</code> 建表与 <code>O(1)</code> 查询，仅适用于结合且幂等的静态区间询问。")],
    cover="覆盖：lg 递推 / 两段必覆盖证明 / 幂等性约束",
    think=[
        ("如果询问换成“区间 gcd”或“区间按位或”，ST 表还能不能原样用？区间和为什么不行？"
         "请从“一个元素最多被算几次”这个角度回答。",
         "gcd 和按位或都能原样用，一行递推只换合并运算：<code>__gcd</code> 或 <code>|</code>。"
         "它们都满足结合律，并且<b>幂等</b>——<code>gcd(x,x)=x</code>、<code>x|x=x</code>，"
         "所以重叠部分算两次不改变结果。从“一个元素最多被算几次”看：两段长度都是 2<sup>k</sup>，"
         "合计盖住 2<sup>k+1</sup> 个位置，而 len ∈ [2<sup>k</sup>, 2<sup>k+1</sup>)，"
         "于是重叠 2<sup>k+1</sup> − len 个元素，"
         "最多能到 2<sup>k</sup> 个（len 恰好是 2<sup>k</sup> 时两段完全重合）。区间和不行："
         "<code>a + a = 2a ≠ a</code>，重叠部分被加两遍，"
         "答案恒偏大（例题里 [1,6] 会算成 16 而真实和是 27）。"
         "常见错路是把“结合律”当成充分条件——加法也有结合律，但它不幂等；"
         "另一条是 gcd 表忘了第 0 层，全局数组的 0 参加 gcd 反而无害（gcd(x,0)=x），"
         "但换成 min 表就会把 0 卷进去，这类“初值恰好无害”的巧合不能当成通用规律。"),
        ("要用 ST 表查“区间内出现次数最多的数”或者“区间第 k 小”，行不行？"
         "不行的根本原因是缺少哪条性质？",
         "都不行，缺的是<b>可合并性</b>：每段的答案能不能用 O(1) 大小的信息表示。"
         "众数不满足——左段的众数和右段的众数拼不出整体的众数，"
         "右段里一个出现 3 次的数可能反超左段的 5 次，你根本不知道它出现了几次；第 k 小同理，"
         "两段的“第 k 小”给不出整体的第 k 小，除非知道完整分布。注意这里缺的不是幂等性，"
         "而是“信息量”：ST 表能成立的前提是“一段的答案就是一个数、合并只要 O(1)”，"
         "而众数和第 k 小的答案携带的信息量是 O(值域)。常见错路是用“左段众数 vs 右段众数，"
         "谁出现次数多取谁”——反例：左段 <code>1 1 1</code>、右段 <code>2 2</code>，"
         "整体众数是 1 而不是 2 也不是 1 对 2 的直接比较；另一条是把“可合并”误当成“满足结合律”，"
         "其实还要 O(1) 合并。这类题的正解是分块 / 莫队 / 值域线段树，不是 ST 表。"),
        ("如果数组会被单点修改、同时要区间最大值，ST 表还能保持 O(1) 查询吗？为什么？"
         "这时候应该换成什么结构？",
         "不能。ST 表是“把所有 2<sup>k</sup> 段提前算好”，改一个位置会让所有包含它的段失效："
         "长度 2<sup>k</sup> 的段里，包含位置 p 的起点有 2<sup>k</sup> 个（从 p−2<sup>k</sup>+1 到"
         " p，截断后更少），全部层加起来约 2n 个，所以单点修改要 O(n) 重建。"
         "这时换成<b>线段树</b>：单点改 O(log n)、区间查 O(log n)，n = 10<sup>5</sup>、"
         "m = 2×10<sup>6</sup> 时约 3.4×10<sup>7</sup> 次操作，勉强能过。"
         "注意不能换树状数组——max 没有逆运算，"
         "<code>max(1..r) − max(1..l−1)</code> 什么也还原不出（第 95 节已经算过这笔账）。"
         "常见错路是“只更新 st[0][p] 就行”，上层全部陈旧，查询命中旧区间时答案随机；"
         "另一条是以为可以像树状数组那样“改一个点只动 log n 个格子”——ST 表没有“管辖关系”，"
         "它存的是互不相同的固定长度段。"),
    ],
))

SEC.append(WALK(
    "m 到两百万次的静态区间最大值",
    [P('例题 · 【模板】ST 表 · <a href="https://www.luogu.com.cn/problem/P3865" target="_blank" rel="noopener">洛谷 P3865</a> <span class="badge diff">普及/提高-</span> —— '
       '给定 <code>n ≤ 10⁵</code> 个整数（<code>|aᵢ| ≤ 10⁹</code>）与 <code>m ≤ 2×10⁶</code> 次静态区间 <code>[l, r]</code> 最大值询问。'),
     C("输入：\n8 3\n9 3 1 7 5 2 6 4\n1 6\n2 8\n3 3\n输出：\n9\n7\n1", "样例")],
    [("① 第 0 层直读、lg 预处理与倍增建表",
      [P("直接把输入读进 <code>st[0][i]</code> 省去原数组；算完 <code>lg2v</code> 后按层递推建表，<code>K = 17</code> 覆盖到第 16 层。"),
       C(r'''for (int i = 1; i <= n; ++i) scanf("%d", &st[0][i]);
lg2v[1] = 0;
for (int i = 2; i <= n; ++i) lg2v[i] = lg2v[i >> 1] + 1;
for (int k = 1; (1 << k) <= n; ++k)
    for (int i = 1; i + (1 << k) - 1 <= n; ++i)
        st[k][i] = max(st[k - 1][i], st[k - 1][i + (1 << (k - 1))]);''', "建表核心")],
      [P("<code>m = 2×10⁶</code> 时统一用 <code>scanf / printf</code> 与 <code>\"\\n\"</code>；内层必须判右端点 <code>i + (1 &lt;&lt; k) - 1 &lt;= n</code>。")]),
     ("② 两段长 2^k 的区间 O(1) 拼出答案",
      [P("查 <code>k = lg2v[r - l + 1]</code>，取左段 <code>st[k][l]</code> 与右段 <code>st[k][r - (1 &lt;&lt; k) + 1]</code> 的较大值。"),
       C(r'''int k = lg2v[r - l + 1];
printf("%d\n", max(st[k][l], st[k][r - (1 << k) + 1]));''', "O(1) 两段查询"),
       DIAG("matrix", cap="查询 [2, 8]：两段长 4 的区间拼出长度 7 的询问",
            head_row=["1", "2", "3", "4", "5", "6", "7", "8"],
            head_col=["a[i]", "左段 [2,5]", "右段 [5,8]"],
            rows=[["9", "3", "1", "7", "5", "2", "6", "4"],
                  ["", "3", "1", "7", "5", "", "", ""],
                  ["", "", "", "", "5", "2", "6", "4"]],
            hl=[(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)],
            note="len = 7 → k = 2，max(st[2][2], st[2][5]) = max(7, 6) = 7；位置 5 重叠无害，换成求和则会多加一遍 a[5]。")],
      [P("<code>r - l + 1</code> 与 <code>r - (1 &lt;&lt; k) + 1</code> 两处 <code>+1</code> 都不能丢，且不设初值 0，全负区间照样正确。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
const int K = 17;                       // 2^16 = 65536 <= 1e5 < 2^17，层数最多到 16

int st[K][N];                           // st[k][i]：区间 [i, i + 2^k - 1] 的最大值
int lg2v[N];                            // lg2v[len] = floor(log2(len))

int main() {
    int n, m;
    scanf("%d %d", &n, &m);             // m 到 2e6，用 scanf/printf 比 cin/cout 稳

    for (int i = 1; i <= n; ++i) scanf("%d", &st[0][i]);   // 第 0 层直接读入，省掉 a[]

    lg2v[1] = 0;                                            // 长度 1 只需要第 0 层
    for (int i = 2; i <= n; ++i) lg2v[i] = lg2v[i >> 1] + 1;

    // 递推：长度 2^k 的区间 = 左右两个长度 2^(k-1) 的区间
    for (int k = 1; (1 << k) <= n; ++k)
        for (int i = 1; i + (1 << k) - 1 <= n; ++i)         // 右端点不越界
            st[k][i] = max(st[k - 1][i], st[k - 1][i + (1 << (k - 1))]);

    while (m--) {
        int l, r;
        scanf("%d %d", &l, &r);
        int k = lg2v[r - l + 1];                            // 2^k <= 长度 < 2^(k+1)
        // 左段以 l 开头，右段以 r 结尾；两段必然覆盖整个区间
        printf("%d\n", max(st[k][l], st[k][r - (1 << k) + 1]));
    }
    return 0;
}''', "完整代码")],
      [P("建表 <code>O(n log n)</code>、单次 <code>O(1)</code>，总空间约 <code>7.2 MB</code>。")])],
    [P("<b>竞赛用法</b>：静态无修改的区间最值 / gcd / 按位或且 <code>m</code> 极大，首选 ST 表；带修改则换线段树。")],
    cover="覆盖：洛谷 P3865 / ST 表模板",
    tags=["模型：ST 表（静态 RMQ）", "O(n log n) 建表 + O(1) 查询", "坑：查询长度要 +1", "坑：只支持幂等运算"],
    think=[
        ("二维 ST 表求子矩阵最大值：多一维之后，预处理和查询各变成多少？空间涨到什么量级？",
         "二维 ST 表 <code>st[k1][k2][i][j]</code> 表示左上角 (i,j)、"
         "大小 2<sup>k1</sup>×2<sup>k2</sup> 的子矩阵最值。预处理 O(nm log n log m)："
         "每个状态由四块 2<sup>k1−1</sup>×2<sup>k2−1</sup> 合并而来，O(1)。查询仍是 O(1)，"
         "但要取 <b>4 块</b>：<code>k1 = lg(高)</code>、<code>k2 = lg(宽)</code>，"
         "四个角各放一块 2<sup>k1</sup>×2<sup>k2</sup>，取 max——高和宽两个方向都可能留缝，"
         "所以两块不够。空间是 O(nm log n log m)：1000×1000 时层数各约 10，"
         "共 10×10×10<sup>6</sup> = 10<sup>8</sup> 个 int，<b>400 MB</b>，常见 125 MB 限制直接爆；"
         "500×500 才是 9×9×2.5×10<sup>5</sup> ≈ 2×10<sup>7</sup> 个 int ≈ 80 MB 的可接受量级。"
         "常见错路是只取两块（一维思维），剩下两个方向的部分完全没参与；"
         "另一条是层数按 max(n,m) 开，实际只用得到 log<sub>2</sub>min(n,m) 层，白白翻倍。"),
    ],
))

# ================================================================ 主题 2：树上倍增与 LCA
SEC.append(INTRO(
    "树上倍增跳表 up[k][v]：按 2 的幂向上跳",
    what=[P("定义 <code>up[k][v]</code> 为从节点 <code>v</code> 沿着父指针向上走 <code>2^k</code> 步到达的祖先（<code>k = 0</code> 即父亲），"
            "以 <code>0</code> 号点作树外哨兵（<code>up[*][0] = 0, dep[0] = 0</code>），把“沿树往上跳任意步”拆成二进制查表。")],
    can=[L([
        "<code>O(n log n)</code> 预处理后，<code>O(log n)</code> 求任意节点第 <code>k</code> 级祖先与两点最近公共祖先（LCA）；",
        "同步维护 <code>mn[k][v] / mx[k][v] / sum[k][v]</code>，即可 <code>O(log n)</code> 查询树上两点路径边权最值或路径和；",
        "用 BFS 建表彻底避免链状树（深度 <code>5×10⁵</code>）递归 DFS 爆栈。",
    ])],
    frame=[
        C("up[0][v] = fa[v];\n"
          "for (int k = 1; k < K; ++k)\n"
          "    up[k][v] = up[k - 1][up[k - 1][v]];   // 走 2^k = 走两次 2^(k-1)\n\n"
          "// 查第 d 级祖先：按二进制位跳\n"
          "for (int k = 0; k < K; ++k)\n"
          "    if (d >> k & 1) u = up[k][u];", "树上倍增跳表最小框架"),
        T(["要素", "含义与避坑要求"], [
            ["0 号哨兵", "根深度 dep[root] = 1、父亲 up[0][root] = 0，跳出树根自动停在 0，无需特判"],
            ["K 层数上限", "n = 5×10⁵ 时 2¹⁸ ≤ n < 2¹⁹，用到第 18 层，开 K = 20 留足余量"],
            ["建表顺序", "必须先算完祖先整行再算儿子；优先 BFS 防 5×10⁵ 链状树递归爆栈"],
            ["同时上跳方向", "k 必须从 K-1 降到 0，跳完仍不同才跳，结束时返回 up[0][u]"],
        ]),
        DIAG("tree", cap="沿 3→5→8→12→1 往上，up[k][3] 只记住 2 的幂那几跳", root={
            "t": "3（起点）",
            "kids": [{"t": "5 ← 往上 1 步，up[0][3]", "kids": [
                {"t": "8 ← 往上 2 步，up[1][3]", "kids": [
                    {"t": "12 ← 往上 3 步", "kids": [
                        {"t": "1 ← 往上 4 步，up[2][3]", "kids": [
                            {"t": "0 ← 往上 8 步，up[3][3]；0 是树外哨兵，再跳也停在 0"}]}]}]}]}]},
            note="深度差 d = 3 = 11₂ → 先 up[1][3] 跳到 8、再 up[0][8] 跳到 12，两步到位。"),
    ],
    cover="覆盖：up[k][v] 定义 / 0 号哨兵 / 二进制上跳",
))

SEC.append(DERIVE(
    "倍增求 LCA 为什么分三步，且第二步必须从大到小枚举 k",
    [P("问题：链状树深度可达 <code>5×10⁵</code>，朴素一步步向上爬求 LCA 会退化到 <code>O(nm)</code>。"
       "利用倍增跳表 <code>up[k][v]</code>，怎么确保两点精准停在 LCA 正下方而不错过？")],
    [("第一步：BFS 建表 + 二进制拆深度差对齐高度",
      [P("BFS 按层出队保证祖先的整行 <code>up[*][fa]</code> 已算完，从而直接递推 <code>up[k][u] = up[k-1][up[k-1][u]]</code>。"
         "求 <code>lca(u, v)</code> 时先令 <code>u</code> 更深，把深度差 <code>d = dep[u] - dep[v]</code> 按二进制位逐位上跳，最多 <code>log₂ n</code> 步对齐深度；若此时 <code>u == v</code> 则 <code>v</code> 本身就是祖先直接返回。")],
      [P("验证：若对齐后漏判 <code>if (u == v) return u;</code>，后续会错返回 <code>up[0][u]</code>（多跳了一层父亲）。")]),
     ("第二步：从大到小试探，“跳完仍不同”才跳，停在 LCA 的两儿子",
      [P("设两点到 LCA 的距离为 <code>D</code>，我们实际要往上跳 <code>D - 1</code> 步停在 LCA 的两个不同儿子处。"
         "从高位 <code>k = K - 1</code> 降到 <code>0</code>，只要 <code>up[k][u] != up[k][v]</code> 就同步上跳——这等价于逐位填出 <code>D - 1</code> 的二进制表示，最终答案必为 <code>up[0][u]</code>。")],
      [P("验证：若改为从小到大枚举 <code>k</code>，低位先跳 1 步后，剩余距离可能是 2 的幂而无法再由已错过的低位凑出，导致停在更深处返回错祖先（WA）。")])],
    [P("<b>倍增 LCA 三步</b>：二进制对齐深度 → 若未重合则从大到小“不同才跳” → 返回父亲 <code>up[0][u]</code>，单次严格 <code>O(log n)</code>。")],
    cover="覆盖：BFS 建表 / 对齐深度 / 从大到小枚举 k 证明",
    think=[
        ("倍增还能用在哪？至少举出两个例子并说清“跳 2<sup>k</sup> 步”在那里对应什么操作（提示："
         "快速幂的指数、树上第 k 级祖先、后缀数组的倍增构造）。",
         "三个通用例子：① <b>快速幂</b>——<code>a<sup>2<sup>k</sup></sup></code> 靠不断平方求出，"
         "把指数 b 按二进制拆开，"
         "“跳 2<sup>k</sup> 步”= 乘上 <code>a<sup>2<sup>k</sup></sup></code>，O(log b)；"
         "② <b>树上第 k 级祖先</b>——<code>up[k][v]</code> 就是跳 2<sup>k</sup> 级，"
         "“跳 2<sup>k</sup> 步”= 查一次表，O(log n)；"
         "③ <b>后缀数组的倍增构造</b>——<code>rk[i]</code> 是“从 i 开始长度 2<sup>k</sup> 的子串的"
         "排名”，从 2<sup>k</sup> 推到 2<sup>k+1</sup> 靠 <code>pair(rk[i], rk[i+2<sup>k</sup>])"
         "</code> 排序，“跳 2<sup>k</sup> 步”= 用两段 2<sup>k</sup> 拼出长度 2<sup>k+1</sup> 的关"
         "键字。本节的挑战题又给了一个："
         "<code>mn[k][v]</code> 表示往上 2<sup>k</sup> 步路径上的最小边权，"
         "“跳 2<sup>k</sup> 步”= 合并两段的最小值。"
         "常见错路是把倍增和二分混为一谈——倍增是“按 2 的幂拼”，每步自己决定跳不跳，不需要单调性；"
         "二分要先有单调性才能砍一半。"),
        ("LCA 的第二步为什么必须从大到小枚举 k？请构造一棵具体的小树，说明从小到大枚举会跳到哪里。",
         "因为“从大到小”配合“跳完还不同才跳”恰好等价于用二进制把“到 LCA 的距离减 1”填出来，"
         "每一步都保证仍在 LCA 下方，最终停在 LCA 的两个不同儿子上，返回它们的父亲正好是 LCA。"
         "反例：树是两条长 3 的链挂在根 1 下——<code>1-2-3-4</code> 与 <code>1-5-6-7</code>，"
         "问 LCA(4,7)，答案是 1。从小到大枚举：k=0 时 up[0][4]=3、up[0][7]=6 不同，"
         "于是各跳一步到 3 和 6；k=1 时 up[1][3]=1=up[1][6]，不跳；k=2 时都是 0，不跳。循环结束，"
         "返回 up[0][3] = <b>2</b>，而正确答案是 1——因为“跳完还不同”只保证两点不重合，"
         "不保证没跨过 LCA，一次跳 1 之后剩下的距离 2 已经没有机会再用 k=1 补上了。"
         "常见错路是以为“从小到大也能收敛，只是多跳几步”；"
         "另一条是把判据写成 <code>up[k][u] != 0</code>，那会一路跳到根以上。"),
        ("如果图的形状不是树而是 DAG（一个点可以有多个父亲），“LCA”还有意义吗？怎么定义才不矛盾？",
         "原来的定义会失去意义：DAG 里两点可能有多个公共祖先，"
         "而且其中可能没有任何一个“最近”的（两个公共祖先互不可达，谁都不比谁近）。"
         "两种能自洽的定义：① 加规则——“所有公共祖先里深度最大者，深度并列时取拓扑序最大”，"
         "这是工程上常用的补丁，但答案依赖编号；② 换成<b>支配树</b>："
         "u 支配 v 指从源点到 v 的所有路径都经过 u，支配关系天然构成一棵树，在支配树上求 u、"
         "v 的 LCA，就是“两条路径共同必经的、最深的那个点”，"
         "这也是编译器里求“最近公共支配点”的标准做法（Lengauer–Tarjan）。"
         "常见错路是把树上的倍增直接搬过来——沿父亲跳会停在某个公共祖先，但不保证最近，"
         "而且 DAG 里根本没有唯一的父亲可跳；另一条是以为“一个点可以有多个父亲”就完全用不了 LCA，"
         "其实支配树已经把它变回树了。"),
    ],
))

SEC.append(WALK(
    "用法 · 倍增求 LCA：把「往上走」也拆成 2 的幂",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3379" target="_blank" rel="noopener">洛谷 P3379 【模板】最近公共祖先（LCA）</a> <span class="badge diff">普及/提高-</span> —— '
       '给定一棵以 <code>S</code> 为根、含 <code>N ≤ 5×10⁵</code> 个点的树，回答 <code>M ≤ 5×10⁵</code> 次两点最近公共祖先询问。'),
     C("输入：\n7 3 1\n1 2\n1 5\n2 3\n3 4\n5 6\n5 7\n4 7\n4 3\n6 7\n输出：\n1\n3\n5", "手算样例（n m s / n-1 条边 / m 次询问）")],
    [("① BFS 建表：填深度、父亲并整行递推 up[k][u]",
      [P("链式前向星存无向边，根深度设为 1，遍历邻居时跳过父亲 <code>up[0][u]</code>。"),
       C(r'''void bfs(int root) {
    queue<int> q;
    q.push(root);
    dep[root] = 1;
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int k = 1; k < K; ++k)
            up[k][u] = up[k - 1][up[k - 1][u]];
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (v == up[0][u]) continue;
            up[0][v] = u; dep[v] = dep[u] + 1;
            q.push(v);
        }
    }
}''', "BFS 建倍增表")],
      [P("用 BFS 彻底杜绝 <code>5×10⁵</code> 链状树递归爆栈；跳过父亲防止无向边死循环。")]),
     ("② 对齐深度 + 从大到小同时上跳",
      [P("让 <code>u</code> 更深并按深度差二进制对齐；未重合时从 <code>K - 1</code> 降到 <code>0</code> 试探，结束返回 <code>up[0][u]</code>。"),
       C(r'''int lca(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);
    int d = dep[u] - dep[v];
    for (int k = 0; k < K; ++k)
        if (d >> k & 1) u = up[k][u];
    if (u == v) return u;
    for (int k = K - 1; k >= 0; --k)
        if (up[k][u] != up[k][v]) { u = up[k][u]; v = up[k][v]; }
    return up[0][u];
}''', "lca 核心查询"),
       DIAG("flow", cap="lca(u, v) 的三段：对齐深度 → 同时上跳 → 返回父亲", items=[
           {"c": "if (dep[u] < dep[v]) swap(u, v);",
            "t": "让 u 更深。例：dep[7] = 5、dep[6] = 2，交换后 u = 7"},
           {"c": "int d = dep[u] - dep[v];",
            "t": "d = 3 = 11₂ → 只跳 k = 1 和 k = 0 两位"},
           {"q": "d 的第 k 位是 1？", "yes": "u = up[k][u]：d = 3 先跳 2 步、再跳 1 步",
            "no": "这一位不动，k++ 继续看下一位"},
           {"c": "if (u == v) return u;",
            "t": "对齐后两点重合 → v 本来就是 u 的祖先，直接返回"},
           {"q": "up[k][u] != up[k][v]？（k 从 19 降到 0）",
            "yes": "u = up[k][u]; v = up[k][v]：跳完还不同才跳，保证停在 LCA 下方",
            "no": "相同说明这一步会落到 LCA 或它上面，不能跳"},
           {"c": "return up[0][u];",
            "t": "收敛时 u、v 是 LCA 的两个不同儿子，它们的父亲就是答案"},
       ])],
      [P("对齐前必须 <code>swap</code> 保证 <code>d ≥ 0</code>；第二步必须从大到小枚举 <code>k</code>。")]),
     ("③ 完整程序（输入格式同 P3379）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 500005;                  // P3379 的量级：5×10^5 个点
const int K = 20;                      // 2^18 = 262144 <= 5e5 < 2^19，层数到 18，开 20 留余量

int head[N], nxt[N << 1], to[N << 1], ecnt;   // 链式前向星（第 59 节）
int up[K][N], dep[N];

void addEdge(int u, int v) {
    to[++ecnt] = v; nxt[ecnt] = head[u]; head[u] = ecnt;
}

void bfs(int root) {
    queue<int> q;
    q.push(root);
    dep[root] = 1;                     // 根的深度设 1，于是 dep[0] = 0 天然是哨兵
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int k = 1; k < K; ++k)    // 整行一次算完：2^k = 2^(k-1) + 2^(k-1)
            up[k][u] = up[k - 1][up[k - 1][u]];
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (v == up[0][u]) continue;         // 无向边存了两遍，跳过父亲
            up[0][v] = u;                        // 儿子的一级祖先就是 u
            dep[v] = dep[u] + 1;
            q.push(v);
        }
    }
}

int lca(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);   // 让 u 更深
    int d = dep[u] - dep[v];
    for (int k = 0; k < K; ++k)        // 深度差按二进制拆开，逐位往上跳
        if (d >> k & 1) u = up[k][u];
    if (u == v) return u;              // v 本来就是 u 的祖先
    for (int k = K - 1; k >= 0; --k)   // 从大到小试：跳完还不同就跳
        if (up[k][u] != up[k][v]) { u = up[k][u]; v = up[k][v]; }
    return up[0][u];                   // 此时 u、v 是 LCA 的两个儿子
}

int main() {
    int n, m, s;
    scanf("%d %d %d", &n, &m, &s);
    for (int i = 1; i < n; ++i) {
        int u, v; scanf("%d %d", &u, &v);
        addEdge(u, v); addEdge(v, u);
    }
    bfs(s);
    while (m--) {
        int a, b; scanf("%d %d", &a, &b);
        printf("%d\n", lca(a, b));
    }
    return 0;
}''', "倍增求 LCA 完整代码")],
      [P("预处理 <code>O(n log n)</code>、单次询问 <code>O(log n)</code>（不足 40 次比较）；数组开 <code>up[20][500005]</code> 约 40 MB。")])],
    [P("<b>竞赛用法</b>：树上最近公共祖先、两点距离、路径边权最值与第 <code>k</code> 级祖先，第一反应倍增跳表；务必 BFS 建表、<code>K</code> 留余量且第二步从大到小。")],
    cover="覆盖：倍增 LCA / up 跳表 / 洛谷 P3379",
    tags=["模型：倍增（树上跳表）", "O(log n) 单次查询", "坑：第二步从大到小", "坑：K 少开一层"],
))

# ================================================================ 易错与复现
SEC.append(WARN("这一节的 8 种典型错法（附症状）", [
    "<b>WA，答案偏小</b>。—— 查询写成 <code>st[k][l]</code> 与 <code>st[k][l + 2^k - 1]</code>，"
    "右对齐的那一段没取，区间右半边根本没参与。第二个下标必须是 <code>r - (1 &lt;&lt; k) + 1</code>。",
    "<b>WA，答案偏大</b>。—— 把 max 换成 + 或 ×。两段在 len 不是 2 的幂时必然重叠，重叠部分被算了两次。",
    "<b>RE，或只有大数据错</b>。—— 建表少了 <code>i + (1 &lt;&lt; k) - 1 &lt;= n</code>，"
    "st[k][i] 写到数组外面，踩坏 lg 数组或别的变量。",
    "<b>RE，段错误</b>。—— K 开小一层。n = 10<sup>5</sup> 时要用到第 16 层，写 <code>K = 16</code> 就越界；"
    "n = 5×10<sup>5</sup> 的 LCA 要用到第 18 层，写 <code>K = 18</code> 同样越界。",
    "<b>TLE</b>。—— m = 2×10<sup>6</sup> 还开着 cin/cout 同步、每行用 endl。总量 4×10<sup>6</sup> 次读写，"
    "光刷新缓冲区就能吃掉 1 秒以上。",
    "<b>WA，全负区间输出 0</b>。—— 把答案初值写成 0 再 max 累加。区间里全是负数时 0 比任何元素都大。"
    "正确写法是直接对两个真实元素取 max，不设初值。",
    "<b>RE（爆栈）</b>。—— 倍增 LCA 用递归 DFS 建表，遇到链状树（深度 5×10<sup>5</sup>）栈溢出。改用 BFS。",
    "<b>WA，LCA 差一层</b>。—— 第二步的循环写成 <code>for (int k = 0; k &lt; K; ++k)</code>。"
    "从小到大跳会越过 LCA，返回的是 LCA 的某个祖先。",
]))

SEC.append(REPRO("关掉页面，把 P3865 从空文件敲一遍并提交。",
                 "改一改 ①：把查询里的 max 换成 +，输入上面的样例，手算 [1,6]："
                 "st[2][1] = 9（区间 1–4）、st[2][3] = 7（区间 3–6），相加得 16，而真实和是 27。"
                 "亲眼看清“重叠”是怎么回事。",
                 "改一改 ②：删掉 lg 数组，查询里写 <code>int k = (int)log2(r - l + 1);</code>，"
                 "构造长度 8、16 的询问，看会不会因为浮点误差取到 2 层而不是 3 层。",
                 "改一改 ③：把 st 声明改成 <code>st[N][K]</code>（两个维度交换），代码逻辑不变，"
                 "用 2×10<sup>6</sup> 次询问计时对比——差的是缓存命中，不是算法。",
                 "改一改 ④：把 LCA 代码交到 P3379 上，再把第二步的循环方向改成从小到大，重新提交，看答案错成什么样。"))

# ================================================================ 数学补给
M = MATH("log2、二进制分解与区间覆盖", [
    P("⌊log<sub>2</sub> n⌋ 就是 n 的二进制位数减 1。这个等式说明：<b>倍增的层数，和整数的二进制长度是同一件事</b>。"
      "估 K 的时候不用背表，把 n 写成二进制数位数即可。"),
    L(["n = 8 = 1000<sub>2</sub>，4 位，⌊log<sub>2</sub> n⌋ = 3，需要 0…3 共 4 层。",
       "n = 10<sup>5</sup> = 11000011010100000<sub>2</sub>，17 位，⌊log<sub>2</sub> n⌋ = 16，K 至少 17。",
       "n = 5×10<sup>5</sup>：2<sup>18</sup> = 262144 ≤ 5×10<sup>5</sup> &lt; 524288 = 2<sup>19</sup>，"
       "故 ⌊log<sub>2</sub> n⌋ = 18，K 至少 19。"]),
    P("<b>两段必覆盖的严格论证</b>：设 len = r − l + 1，k = ⌊log<sub>2</sub> len⌋，于是 2<sup>k</sup> ≤ len &lt; 2<sup>k+1</sup>。"
      "左段 L = [l, l+2<sup>k</sup>−1]，右段 R = [r−2<sup>k</sup>+1, r]。两段的端点都落在 [l, r] 里，所以 L、R ⊆ [l, r]。"
      "若 L ∪ R 有缺口，则 l+2<sup>k</sup>−1 &lt; r−2<sup>k</sup>+1，即 len = r−l+1 &gt; 2<sup>k+1</sup>，与 k 的定义矛盾。"
      "所以 L ∪ R = [l, r]，两段至多重叠 2<sup>k+1</sup> − len 个元素。"),
    P("<b>幂等性为什么是必要条件</b>：把运算记作 ⊕。要允许“同一元素被算两次”，必须 a ⊕ a = a（幂等）；"
      "要能“劈半合并”，必须有结合律。max、min、gcd、lcm、按位或、按位与都满足这两条；"
      "加法、乘法、异或只满足结合律不满足幂等，所以 sum 的区间查询必须用前缀和（第 13 节）或线段树（第 96 节）。"),
    P("<b>空间账</b>：ST 表存 (⌊log<sub>2</sub> n⌋ + 1) × n 个 int。n = 10<sup>5</sup> 时 17 × 10<sup>5</sup> × 4 B = 6.8 MB；"
      "lg 数组 0.4 MB。总计 7 MB 出头，洛谷常见的 125 MB 限制下非常宽裕；但 n 涨到 10<sup>6</sup> 就要 20 层、"
      "80 MB，这时候要么改用分块（第 112 节），要么改用线段树把空间压回 O(n)。"),
    P("<b>LCA 的运算量</b>：预处理 n log n ≈ 5×10<sup>5</sup> × 19 = 9.5×10<sup>6</sup> 次赋值；"
      "单次询问第一步最多 19 次跳、第二步最多 20 次判断，合计不到 40 次比较，与树有多大完全无关。"
      "这就是“把 O(n) 压成 O(log n)”的实际含义：<b>把和规模成正比的部分全部搬到预处理里</b>。"),
])

# ================================================================ 自测清单
CHECK = [
    "能默写 lg 数组的递推，并解释为什么 ⌊log<sub>2</sub> i⌋ = ⌊log<sub>2</sub>⌊i/2⌋⌋ + 1。",
    "能手算 n = 10<sup>5</sup> 与 n = 5×10<sup>5</sup> 时需要的 K，并说明 st 数组为什么要开 K × (n+1)。",
    "能说清 ST 表查询为什么只查两段、为什么允许两段重叠、为什么 sum 不行。",
    "能看着样例的 8 个数，把第 0/1/2/3 层全部手写出来。",
    "能默写倍增 LCA 的三步：对齐深度、同时上跳、返回父亲，并说清 0 号哨兵的作用。",
    "知道倍增 LCA 为什么优先用 BFS 建表而不是递归 DFS。",
    "拿到一道“静态区间最值、m 很大”的题，能立刻判断该用 ST 表还是线段树，并说出理由。",
]

# ================================================================ 挑战题 2：P1967
CH2 = CH(
    "货车运输", "P1967", "提高-/提高", "https://www.luogu.com.cn/problem/P1967",
    [P("A 国有 n 座城市（编号 1..n）和 m 条双向道路，每条道路对车辆有限重 z。"
       "有 q 辆货车，第 i 辆要从城市 x 运货到城市 y。"
       "问：在「路径上每条边的限重都不小于车载重」的前提下，这辆车最多能运多重的货？"
       "也就是求 x 到 y 所有路径中，<b>路径上最小边权的最大值</b>。"),
     P("输入：第一行两个整数 n、m（1 ≤ n &lt; 10<sup>4</sup>，1 ≤ m &lt; 5×10<sup>4</sup>）；"
       "接下来 m 行，每行三个整数 x、y、z（0 ≤ z ≤ 10<sup>5</sup>），表示 x 与 y 之间有一条限重 z 的道路，"
       "两点之间可能有多条道路。接下来一行一个整数 q（1 ≤ q &lt; 3×10<sup>4</sup>），"
       "再往下 q 行，每行两个整数 x、y，表示一次运输。"),
     P("输出：q 行，每行一个整数，表示该次运输的最大载重；若 x 到 y 不连通，输出 −1。"),
     P("样例：4 座城市、(1,2,7)、(2,3,5)、(1,3,3) 三条路。1 到 3 可以走 1-2-3（瓶颈 5）或直接走 1-3（瓶颈 3），"
       "取大的 5；4 号城市孤立，任何询问含 4 都输出 −1。")],
    hint=["q 只有 3×10<sup>4</sup>，但 m 有 5×10<sup>4</sup>。先想一个更基本的问题："
          "图里那么多条边，哪些边是<b>永远不可能</b>成为最优路径的一部分的？",
          "如果一条边的权值比另一条「同样连通这两堆点」的边小，它就没用。把所有「把两部分连通的最宽的那条边」留下来，"
          "剩下的结构是什么？",
          "换成一片森林之后，一次询问变成「树上两点路径上的最小边权」。链上求这个、还要 q 次，"
          "本节的正课里正好有一张表能让单次询问降到 log 级。"],
    idea=["暴力：每次询问跑一次「最大瓶颈路」的 Dijkstra 变体，O(m log n) 一次，q = 3×10<sup>4</sup> 时约 1.5×10<sup>9</sup>，TLE。",
          "关键结论：这样的边只可能来自<b>最大生成森林</b>。Kruskal 从大到小加边时，两点在「只保留权值 ≥ X 的边」下连通，"
          "当且仅当它们在最大生成森林里也连通。所以最大瓶颈路的瓶颈值 = 生成森林路径上的最小边权。",
          "第一步：边按权值降序排，用并查集合并，能合并就把这条边加进森林。O(m log m)，最多留下 n−1 条边。",
          "第二步：对森林的每一棵树 BFS，填 dep[v]、up[0][v]（父亲）、mn[0][v]（到父亲这条边的权值）。"
          "图可能不连通，所以要对每个没访问过的点都起一次 BFS。",
          "第三步：倍增。up[k][v] 是 v 的 2<sup>k</sup> 级祖先，mn[k][v] 是从 v 往上走 2<sup>k</sup> 步经过的最小边权，"
          "递推 mn[k][v] = min(mn[k−1][v], mn[k−1][up[k−1][v]])：跳 2<sup>k</sup> 步 = 先跳 2<sup>k−1</sup> 再跳 2<sup>k−1</sup>。",
          "询问：先把深的点跳到同一深度（沿途取 min）；两点重合就结束；否则从高位到低位同时往上跳，"
          "只要跳完祖先不同就跳并取 min，最后停在 LCA 的两个儿子上，再补上各自到 LCA 的那条边。",
          "不连通：并查集根不同，直接 −1。复杂度 O(m log m + (n + q) log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 10005, MAXM = 50005, LOG = 15, INF = 1e9;
struct Edge { int u, v, w; } e[MAXM];

int head[MAXN], nxt[MAXN << 1], to[MAXN << 1], wt[MAXN << 1], ecnt = 0;
void addEdge(int u, int v, int w) {
    to[++ecnt] = v; wt[ecnt] = w; nxt[ecnt] = head[u]; head[u] = ecnt;
}

int fa[MAXN];
int find(int x) { return fa[x] == x ? x : fa[x] = find(fa[x]); }

int up[LOG][MAXN], mn[LOG][MAXN], dep[MAXN];
bool vis[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= m; ++i) cin >> e[i].u >> e[i].v >> e[i].w;

    // 1) Kruskal 建最大生成森林：只有这些边可能出现在最优路径上
    for (int i = 1; i <= n; ++i) fa[i] = i;
    sort(e + 1, e + m + 1, [](const Edge& a, const Edge& b) { return a.w > b.w; });
    for (int i = 1; i <= m; ++i) {
        int ru = find(e[i].u), rv = find(e[i].v);
        if (ru == rv) continue;
        fa[ru] = rv;
        addEdge(e[i].u, e[i].v, e[i].w);
        addEdge(e[i].v, e[i].u, e[i].w);
    }

    // 2) 每棵树 BFS 一遍，填第 0 层：父亲与到父亲的边权
    queue<int> q;
    for (int r = 1; r <= n; ++r) {
        if (vis[r]) continue;
        vis[r] = true; dep[r] = 0; up[0][r] = r; mn[0][r] = INF;
        q.push(r);
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int i = head[u]; i; i = nxt[i]) {
                int v = to[i];
                if (vis[v]) continue;
                vis[v] = true; dep[v] = dep[u] + 1;
                up[0][v] = u; mn[0][v] = wt[i];
                q.push(v);
            }
        }
    }

    // 3) 倍增表：2^k 级祖先 + 这一段路径上的最小边权
    for (int k = 1; k < LOG; ++k)
        for (int v = 1; v <= n; ++v) {
            up[k][v] = up[k - 1][up[k - 1][v]];
            mn[k][v] = min(mn[k - 1][v], mn[k - 1][up[k - 1][v]]);
        }

    int Q;
    cin >> Q;
    while (Q--) {
        int u, v;
        cin >> u >> v;
        if (find(u) != find(v)) { cout << -1 << '\n'; continue; }
        int ans = INF;
        if (dep[u] < dep[v]) swap(u, v);
        int diff = dep[u] - dep[v];
        for (int k = 0; k < LOG; ++k)
            if (diff >> k & 1) { ans = min(ans, mn[k][u]); u = up[k][u]; }
        if (u == v) { cout << ans << '\n'; continue; }
        for (int k = LOG - 1; k >= 0; --k)
            if (up[k][u] != up[k][v]) {
                ans = min(ans, min(mn[k][u], mn[k][v]));
                u = up[k][u]; v = up[k][v];
            }
        ans = min(ans, min(mn[0][u], mn[0][v]));   // 补最后一条边，跳到 LCA
        cout << ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("sort(e + 1, e + m + 1, ... a.w > b.w)", "★ 要的是「最小边尽量大」，所以按权值从大到小加边。"
                                                  "写反就成了最小生成树，答案系统性偏小。"),
        ("if (ru == rv) continue; ... addEdge(...)", "Kruskal：把 m 条边的图压成森林，后续才能用树上工具。"),
        ("mn[k][v] = min(mn[k-1][v], mn[k-1][up[k-1][v]])", "倍增的核心：跳 2<sup>k</sup> 步拆成两段 2<sup>k−1</sup> 步，"
                                                           "最小值照样可以这样合并。"),
        ("for (int r = 1; r <= n; ++r) { if (vis[r]) continue; ... }", "图可能不连通：每棵树的根都要起一次 BFS，"
                                                                     "否则另一棵树的 up/mn 全是 0。"),
        ("for (int k = 0; k < LOG; ++k) if (diff >> k & 1)", "先对齐深度。二进制拆分保证每个点只跳 O(log n) 次。"),
        ("ans = min(ans, min(mn[0][u], mn[0][v]));", "★ 最后补的那一跳：两点还差一步就到 LCA，"
                                                    "忘了它答案会偏大。"),
    ],
    pitfalls=["按权值升序排序（写成了最小生成树）：答案是 WA 而不是 RE，纠错时先看这一行。",
              "倍增结束后忘了补 mn[0][u]、mn[0][v]：路径上最深的那条边没被统计，答案偏大。",
              "只从 1 号点开始建表：图不连通时其他树的 up/mn 全是 0，答案变 0。",
              "LOG 开小：n &lt; 10<sup>4</sup> 需要 2<sup>14</sup> &gt; 10<sup>4</sup>，所以 LOG 至少 15，"
              "数组下标 0..14。"],
    sample="输入：\n4 3\n1 2 7\n2 3 5\n1 3 3\n3\n1 3\n3 1\n1 4\n输出：\n5\n5\n-1",
)

# ================================================================ 挑战题 1：P2880
CH = CH(
    "Balanced Lineup G", "P2880", "普及/提高-", "https://www.luogu.com.cn/problem/P2880",
    [P("农夫约翰有 N 头奶牛，每天按固定顺序站成一排，第 i 头奶牛身高为 h<sub>i</sub>。"
       "有 Q 次询问，每次给出一个区间 [A, B]，求这段区间里最高牛与最矮牛的身高差。"),
     P("输入：第一行两个整数 N、Q（1 ≤ N ≤ 5×10<sup>4</sup>，1 ≤ Q ≤ 2×10<sup>5</sup>）。"
       "接下来 N 行，每行一个整数 h<sub>i</sub>（1 ≤ h<sub>i</sub> ≤ 10<sup>6</sup>）。"
       "接下来 Q 行，每行两个整数 A、B（1 ≤ A ≤ B ≤ N）。"),
     P("输出：Q 行，每行一个整数，表示 h<sub>A</sub> 到 h<sub>B</sub> 中的最大值减最小值。")],
    hint=["题目只要区间最值，没有任何修改操作——这类题的第一反应应该是 ST 表，而不是线段树。",
          "一次询问要两个最值。同一套 st 数组能不能同时存最大和最小？如果不能，要开几个二维数组？",
          "答案就是“区间最大值 − 区间最小值”。注意：局部变量的初值、数组的默认值会不会影响 min 的结果？"],
    idea=["把 ST 表模板复制两份：mx[k][i] 存区间 [i, i+2^k−1] 的最大值，mn[k][i] 存最小值，"
          "两者的建表方式完全一样，只是合并时一个用 max、一个用 min。",
          "第 0 层就是原数组，mx[0][i] = mn[0][i] = h[i]。这一步是 min 表唯一能拿到真实值的地方，"
          "不能指望全局数组的 0 初值——h<sub>i</sub> ≥ 1，用 0 初始化会让所有 min 都变成 0。",
          "每次询问按同样的 k 取出两段：hi = max(mx[k][A], mx[k][B−2^k+1])，lo = min(mn[k][A], mn[k][B−2^k+1])，"
          "输出 hi − lo。两段重叠对 max 和 min 都没有影响，所以同一个 k 可以直接用于两张表。",
          "复杂度：预处理 O(N log N) ≈ 5×10<sup>4</sup> × 16 = 8×10<sup>5</sup>，"
          "Q 次询问每次 4 次取最值，总计不到 10<sup>6</sup> 次运算。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 50005;
const int K = 17;                       // 2^15 = 32768 <= 5e4 < 65536，层数最多到 15

int mx[K][N], mn[K][N];
int lg2v[N];

int main() {
    int n, q;
    scanf("%d %d", &n, &q);

    lg2v[1] = 0;
    for (int i = 2; i <= n; ++i) lg2v[i] = lg2v[i >> 1] + 1;

    for (int i = 1; i <= n; ++i) {
        int x; scanf("%d", &x);
        mx[0][i] = mn[0][i] = x;        // 长度 1 的区间，最大最小都是自己
    }

    for (int k = 1; (1 << k) <= n; ++k) {
        for (int i = 1; i + (1 << k) - 1 <= n; ++i) {
            int j = i + (1 << (k - 1));             // 右半段的左端点
            mx[k][i] = max(mx[k - 1][i], mx[k - 1][j]);
            mn[k][i] = min(mn[k - 1][i], mn[k - 1][j]);
        }
    }

    while (q--) {
        int a, b;
        scanf("%d %d", &a, &b);
        int k = lg2v[b - a + 1];
        int hi = max(mx[k][a], mx[k][b - (1 << k) + 1]);
        int lo = min(mn[k][a], mn[k][b - (1 << k) + 1]);
        printf("%d\n", hi - lo);         // 身高差，不是和
    }
    return 0;
}''',
    explain=[
        ("int mx[K][N], mn[K][N];", "两张表结构完全相同，只有合并运算不同。一次建表顺手把两个都填好，"
                                   "比建两遍各扫一次省一半时间。"),
        ("mx[0][i] = mn[0][i] = x;", "★ 第 0 层必须真的写入。全局数组默认是 0，"
                                    "如果漏了 mn[0][i]，min 会在第 1 层就把 0 卷进去，答案恒等于最大值。"),
        ("(1 << k) <= n", "层数上限由 n 决定：2<sup>15</sup> = 32768 ≤ 5×10<sup>4</sup>，所以最高建到 k = 15。"),
        ("int j = i + (1 << (k - 1));", "右半段起点。写成 i + (1 &lt;&lt; k) 会跳过半个区间，"
                                        "写成 i + (1 &lt;&lt; k) - 1 会少覆盖一个元素。"),
        ("int k = lg2v[b - a + 1];", "长度 → 层号。两个查询都复用这个 k，因为 mx、mn 的层划分完全一致。"),
        ("b - (1 << k) + 1", "右段的起点。与模板一致，+1 不能丢。"),
        ("hi - lo", "题目要的是差。写成 lo - hi 会输出负数；写成 hi + lo 是另一道题。"),
    ],
    pitfalls=["mn 表没有写第 0 层：全局数组的 0 被卷进 min，n 以内的最小值全变 0，输出恒等于最大值，样例就能看出来。",
              "K 写成 15：n 到 5×10<sup>4</sup> 时需要第 15 层，数组只有 0…14，越界写 → RE 或答案随机。",
              "两张表用了不同的 k：mx 取 lg2v[len]、mn 取 lg2v[len−1]，覆盖区间不同，差值没有意义。",
              "把 hi − lo 写成 lo − hi 或 hi + lo：前者三个询问全是负数，后者全错，样例一眼可见，别靠样例蒙。"],
    sample="输入：\n6 3\n1\n7\n3\n4\n2\n5\n1 5\n4 6\n2 2\n输出：\n6\n3\n0",
)

LESSONS = [LESSON(
    94, "倍增与 ST 表",
    "把“走 2^k 步”预先存下来，任意步数就能拆成二进制去拼。本节用这一招做 O(1) 的静态区间最值（ST 表），"
    "以及 O(log n) 的树上 LCA，并给出 lg 数组、st 递推、up 跳表三张必须背下来的表。",
    65, ["ST 表", "倍增", "LCA"], "提高",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛入门笔记》倍增与 RMQ 章节",
          "《算法竞赛进阶指南》0x21 树与图的遍历：倍增求 LCA",
          "《算法竞赛试炼场：洛谷300题精析》P3865、P2880 两题的精析",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》第 44 条：把 2 的幂当作步长的单位"],
)]
