# -*- coding: utf-8 -*-
"""第 35 节 · 后缀数组（SA）：倍增、Height 数组与 DC3 思想"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("字符串中任意一个子串，都是某个后缀的前缀；把所有后缀按字典序排好队后，拥有相同前缀的子串必然紧紧聚在一起。本节讲<b>后缀数组（Suffix Array，SA）</b>的 $O(n \\log n)$ 倍增基数排序构造、线性均摊求 <code>height</code> 数组的 <b>Kasai 算法</b>，并梳理 $O(n)$ 的 <b>DC3 算法</b>核心分治思想。"))
SEC.append(Q("后缀数组把二维的子串比较压扁为一维数组上的相邻关系：<code>sa</code> 给出字典序排布，<code>height</code> 把任意两后缀的最长公共前缀化归为区间最小值（RMQ）。"))

# ================================================================ 主题 1：后缀数组与倍增基数排序
SEC.append(INTRO(
    "后缀数组（SA）：用倍增与基数排序把全部后缀排好序",
    what=[P("对长度为 $n$ 的 1-based 字符串 $S[1..n]$，记从下标 $i$ 开始的后缀 $S[i..n]$ 为「后缀 $i$」。将这 $n$ 个非空后缀按字典序从小到大排序后，定义一对互逆置换数组：<code>sa[k]</code> 表示排名第 $k$ 的后缀起始下标，<code>rk[i]</code> 表示后缀 $i$ 的排名（恒满足 <code>sa[rk[i]] = i</code> 且 <code>rk[sa[k]] = k</code>）。")],
    can=[L([
        "<b>倍增 + 基数排序建 SA</b>：时间 $O(n \\log n)$、空间 $O(n)$，轻松处理 $n \\le 10^6$ 的字符串或离散化后的整数序列；",
        "<b>全套子串问题基石</b>：配合下文 <code>height</code> 数组，可求任意两后缀 LCP、本质不同子串数、出现至少 $K$ 次的最长子串以及多串最长公共子串。",
    ])],
    frame=[
        C(r'''// 倍增核心循环：w = 1, 2, 4, ...，每轮用两趟线性操作代替 O(n log n) 比较排序
for (int w = 1; w < n; w <<= 1) {
    int p = 0;
    for (int i = n - w + 1; i <= n; i++) id[++p] = i;   // 第二关键字为 0 者优先
    for (int i = 1; i <= n; i++)
        if (sa[i] > w) id[++p] = sa[i] - w;             // 借上轮 sa 顺序得第二关键字序
    memset(cnt, 0, (m + 1) * sizeof(int));
    for (int i = 1; i <= n; i++) cnt[px[i] = rk[id[i]]]++;
    for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
    for (int i = n; i >= 1; i--) sa[cnt[px[i]]--] = id[i]; // 第一关键字稳定计数排序
    memcpy(oldrk, rk, (n + 1) * sizeof(int));
    p = 0;
    for (int i = 1; i <= n; i++)
        rk[sa[i]] = (oldrk[sa[i]] == oldrk[sa[i - 1]] &&
                     oldrk[sa[i] + w] == oldrk[sa[i - 1] + w]) ? p : ++p;
    if (p == n) break;
    m = p;
}''', "倍增基数排序核心骨架（含 p == n 提前退出与值域收缩 m = p）"),
        T(["数组", "含义与规模"], [
            ["<code>sa[1..n]</code>", "排名第 $k$ 的后缀起点（核心输出），长度 $n+1$"],
            ["<code>rk[1..n]</code>", "后缀 $i$ 的当前排名；排序结束后为 $1..n$ 的排列"],
            ["<code>oldrk[1..2n]</code>", "上一轮的 <code>rk</code> 副本；开到 $2n$ 并保持 $&gt; n$ 处为 0，使 <code>oldrk[sa[i]+w]</code> 零越界"],
            ["<code>id[1..n], cnt[0..m]</code>", "按第二关键字排好序的下标序列，与计数排序前缀和桶"],
        ]),
        DIAG("array", cap="样例 S = \"banana\"（1-based）的 sa、rk 与 height 三数组对照",
             cells=["6:a", "4:ana", "2:anana", "1:banana", "5:na", "3:nana"],
             idx=False, hl=[1, 2, 5],
             marks={0: "h=0", 1: "h=1", 2: "h=3", 3: "h=0", 4: "h=0", 5: "h=2"},
             note="从左到右按排名 1..6 排列（即 sa=[6,4,2,1,5,3]）；对应 rk=[4,3,6,2,5,1]，相邻 LCP 即 height=[0,1,3,0,0,2]"),
    ],
    cover="覆盖：SA 定义 / 倍增核心骨架 / 三数组对照",
    think=[
        ("在倍增基数排序的每一轮中，为什么按第二关键字排序不需要再写一遍计数排序，只用两个简单 for 循环就能直接构造出 id[]？",
         "结论：因为上一轮结束时的 sa[] 已经把所有后缀按长为 w 的前缀排好序了，第二关键字其实就是偏移 w 后的同一组排名。理由：后缀 i 的第二关键字是 rk[i + w]。当 i > n - w 时第二关键字越界补 0，最小，直接先放进 id；其余位置 i = sa[j] - w（要求 sa[j] > w）的第二关键字就是 rk[sa[j]]，顺着 j = 1..n 扫描 sa[j] 天然就是按 rk[sa[j]] 从小到大的顺序。省掉第二趟计数排序不仅少写一半代码，常数还直接快近一倍。常见错路：把 sa[j] > w 误写成 sa[j] >= w，导致把下标 0 放进 id。"),
    ],
))

SEC.append(DERIVE(
    "倍增后缀排序推导：如何用 O(n) 基数排序把每轮排序压到线性",
    [P("问题：直接把 $n$ 个后缀放进 <code>std::sort</code>，每次比较两个字符串最坏耗 $O(n)$，总时间退化到 $O(n^2 \\log n)$；即便用倍增配合 <code>std::sort</code> 排二元组，时间仍是 $O(n \\log^2 n)$，在 $n = 10^6$ 时容易 TLE。")],
    [("① 倍增拆分：长度 2w 的比较 = 两个长度 w 排名的二元组比较",
      [P("设第 $t$ 轮已经求出每个位置 $i$ 开始、长度为 $w = 2^t$ 的子串在所有同类子串中的排名 <code>rk[i]</code>（越界截断视为在末尾补极小字符 0）。则长度为 $2w$ 的子串 $S[i..i+2w-1]$ 由前半段 $S[i..i+w-1]$ 与后半段 $S[i+w..i+2w-1]$ 拼接而成，其字典序完全等价于有序二元组 <code>(rk[i], rk[i + w])</code>（若 $i + w &gt; n$ 则第二维为 0）。每轮比较长度翻倍，至多 $\\lceil \\log_2 n \\rceil$ 轮即可区分全部后缀。")],
      [P("验证：对 <code>\"aba\"</code>，$w=1$ 得单字符排名 <code>rk=[1,2,1]</code>；$w=2$ 比较二元组 <code>1:(1,2)</code>、<code>2:(2,1)</code>、<code>3:(1,0)</code>，立刻得到严格序 <code>3 &lt; 1 &lt; 2</code>，1 轮即收敛。")]),
     ("② 稳定计数排序实现单轮 O(n + m)",
      [P("拿到按第二关键字有序的序列 <code>id[1..n]</code> 后，对第一关键字 <code>px[i] = rk[id[i]]</code> 做计数排序：累加桶前缀和 <code>cnt[v]</code> 后，<b>倒序</b>遍历 <code>i = n..1</code> 放入 <code>sa[cnt[px[i]]--] = id[i]</code>。倒序写入保证了第一关键字相同时，在 <code>id</code> 中靠后者（第二关键字较大者）落入更大的名次，从而严格维持稳定性。")],
      [P("验证：桶大小 <code>m</code> 初始为字符集上限 128，每轮更新为新的不同排名数 <code>p &lt;= n</code>，单轮总耗时严格 $O(n + m) = O(n)$。")]),
     ("③ 判重离散化与提前终止",
      [P("按新 <code>sa[1..n]</code> 扫描重算 <code>rk</code>：只有当 <code>sa[i]</code> 与 <code>sa[i-1]</code> 的第一、第二关键字均在 <code>oldrk</code> 中相等时才赋予相同排名，否则排名递增 1。一旦最大排名 <code>p == n</code>，说明所有 $n$ 个后缀排名已两两不同，后续倍增不会改变顺序，直接 <code>break</code>。")],
      [P("验证：至多执行 $\\lceil \\log_2 n \\rceil$ 轮，每轮 $O(n)$，总时间 $O(n \\log n)$；对随机串往往只需 3~4 轮就触发 <code>p == n</code> 提前退出。")])],
    [P("结论：倍增 + 基数排序通过复用上轮 <code>sa</code> 构造第二关键字序，再做单趟稳定计数排序，在 $O(n \\log n)$ 时间、$O(n)$ 空间内完成全部后缀排序。")],
    cover="覆盖：倍增二元组归约 / 稳定计数排序 / 提前终止",
    think=[
        ("重算新排名 rk[sa[i]] 时，为什么要把 oldrk 开到 2n 大小（且大于 n 的位置保持 0），或者为什么不能省略 oldrk 直接原地改写 rk？",
         "结论：不备份 oldrk 原地修改 rk 会导致后面比较 oldrk[sa[i] + w] 读到已经更新过的新排名，直接 WA；而 oldrk 不开 2n 且不判边界会在 sa[i] + w > n 时越界读脏内存或 RE。理由：重算新排名按 sa[1..n] 顺序执行，某个位置 sa[i] + w 可能排在 sa[i] 之前已被改写，必须全盘依赖上一轮快照 oldrk；当 sa[i] + w > n 时合法的越界第二关键字应恒为 0，将 oldrk 静态开至 2*MAXN（全局默认 0）即可免去每次循环内的条件判断，既安全又加速。常见错路：多组数据复用 oldrk 时只清空了 1..n 却没清 n+1..2n。"),
    ],
))

SEC.append(WALK(
    "后缀数组落地：百万级字符串后缀排序模板",
    [P('例题 · 【模板】后缀排序 · <a href="https://www.luogu.com.cn/problem/P3809" target="_blank" rel="noopener">洛谷 P3809</a> <span class="badge diff">提高+/省选-</span> —— 给定由大小写字母和数字组成的字符串 $S$（$|S| \\le 10^6$），将所有非空后缀按字典序从小到大排序，依次输出排名 $1..n$ 对应的后缀起始下标（1-based）。')],
    [("① 单字符初始化与倍增排序主流程",
      [C(r'''int m = 128; // 覆盖 ASCII 大小写字母与数字
for (int i = 1; i <= n; i++) cnt[rk[i] = s[i]]++;
for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
for (int i = n; i >= 1; i--) sa[cnt[rk[i]]--] = i;''', "第 0 轮单字符稳定计数排序"),
       DIAG("flow", cap="倍增后缀数组 O(n log n) 构造完整流程", items=[
           "第 0 轮按单字符 ASCII 计数排序得到初始 sa 与 rk（m = 128）",
           {"c": "for (w = 1; w < n; w <<= 1)", "t": "倍增长度 w = 1, 2, 4, ..."},
           "构造第二关键字序 id[]（先放 n-w+1..n，再按 sa 放 sa[i]-w）",
           "对第一关键字 rk[id[i]] 做稳定计数排序（倒序写入 sa）",
           "备份 oldrk 并按二元组判重重算 rk，记录不同排名数 p",
           {"q": "p == n ？", "yes": "全部后缀已区分，提前 break", "no": "m = p，进入下一轮倍增"},
       ])],
      [P("注意 P3809 字符集含数字 <code>'0'-'9'</code>、大写 <code>'A'-'Z'</code> 与小写 <code>'a'-'z'</code>，初始值域 <code>m</code> 必须设为 <code>128</code>（不能只设 26），且 <code>s</code> 采用 1-based 读入（<code>cin &gt;&gt; (s + 1)</code>）。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
char s[MAXN];
int sa[MAXN], rk[MAXN], oldrk[MAXN * 2], id[MAXN], px[MAXN], cnt[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> (s + 1);
    int n = (int)strlen(s + 1);
    int m = 128;

    for (int i = 1; i <= n; i++) cnt[rk[i] = (unsigned char)s[i]]++;
    for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
    for (int i = n; i >= 1; i--) sa[cnt[rk[i]]--] = i;

    for (int w = 1; w < n; w <<= 1) {
        int p = 0;
        for (int i = n - w + 1; i <= n; i++) id[++p] = i;
        for (int i = 1; i <= n; i++)
            if (sa[i] > w) id[++p] = sa[i] - w;

        memset(cnt, 0, (m + 1) * sizeof(int));
        for (int i = 1; i <= n; i++) cnt[px[i] = rk[id[i]]]++;
        for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
        for (int i = n; i >= 1; i--) sa[cnt[px[i]]--] = id[i];

        memcpy(oldrk, rk, (n + 1) * sizeof(int));
        p = 0;
        for (int i = 1; i <= n; i++) {
            rk[sa[i]] = (oldrk[sa[i]] == oldrk[sa[i - 1]] &&
                         oldrk[sa[i] + w] == oldrk[sa[i - 1] + w]) ? p : ++p;
        }
        if (p == n) break;
        m = p;
    }

    for (int i = 1; i <= n; i++) {
        if (i > 1) cout << ' ';
        cout << sa[i];
    }
    cout << '\n';
    return 0;
}''', "完整可编译代码（C++17，实测 1e6 约 300ms）")],
      [P("时间复杂度 $O(n \\log n)$，空间复杂度 $O(n)$（约 28 MB）；用 <code>px[i] = rk[id[i]]</code> 缓存一层间接寻址能明显改善百万级数据下的 Cache 命中率。")])],
    [P("竞赛用法：模板 25 行左右，实测 $10^6$ 稳定通过；常见坑点是 <code>n == 1</code> 时不进倍增循环（若后续要算 <code>height</code>，记得在 <code>n == 1</code> 时保证 <code>rk[1] = 1</code>，不要让 <code>rk[1]</code> 停留在 ASCII 码）。")],
    cover="覆盖：洛谷 P3809 / 倍增后缀排序落地",
    tags=["模型：后缀排序", "O(n log n)", "坑：n=1 时 rk 与 oldrk 开 2 倍"],
    think=[
        ("如果输入字符串长度 n = 1（例如 S = \"a\"），上面的代码输出 sa[1] 正确，但此时 rk[1] 的值是多少？如果后面紧接着算 height 数组会出什么问题？",
         "结论：当 n = 1 时 w < n 不成立，不会进入倍增循环，此时 rk[1] 仍停留在字符 ASCII 码 97 而非 1。理由：sa[1] = 1 没问题，但若后续代码直接用 rk[1] 去判断 if (rk[i] == 1) continue; 或访问 sa[rk[i] - 1] = sa[96]，就会读到错误位置甚至越界。修复方法极其简单：在倍增循环后补一句 for (int i = 1; i <= n; i++) rk[sa[i]] = i; 即可在 O(n) 内保证任意 n >= 1 都有 rk 与 sa 严格互逆。常见错路：只测长样例，在单字符边界点 RE/WA。"),
    ],
))

# ================================================================ 主题 2：Height 数组、LCP 性质与 DC3 思想
SEC.append(INTRO(
    "Height 数组（Kasai 算法）与 DC3 线性思想",
    what=[P("仅排好后缀顺序还不够，后缀数组真正威力来自相邻最长公共前缀数组 <code>height[i] = lcp(sa[i], sa[i - 1])</code>（规定 <code>height[1] = 0</code>），以及 <b>LCP 定理</b>：任意两个后缀的 LCP 等于它们在排名序之间所有 <code>height</code> 的最小值，即 $\\text{lcp}(sa[l], sa[r]) = \\min_{k=l+1}^{r} height[k]$。此外，若遇到严格要求线性建表的极端场景，<b>DC3（Difference Cover Modulo 3）算法</b>将下标按 $\\bmod 3$ 分为 $B_{1,2}$ 与 $B_0$，递归对 $2n/3$ 个后缀排序再 $O(n)$ 合并，实现严格 $O(n)$ 建 SA。")],
    can=[L([
        "<b>Kasai 均摊 O(n) 求 height</b>：仅需 8 行代码，依托不变量 $height[rk[i]] \\ge height[rk[i-1]] - 1$ 线性算完整个 <code>height</code> 数组；",
        "<b>三大高频题型</b>：本质不同子串总数 $= \\frac{n(n+1)}{2} - \\sum height[i]$；可重叠出现 $\\ge K$ 次最长子串（滑窗求长 $K-1$ 窗口 <code>height</code> 最小值之最大）；任意两后缀 LCP（<code>height</code> 上建 ST 表 $O(1)$ 查询）。",
    ])],
    frame=[
        C(r'''// 先确保 rk 与 sa 严格互逆（兼容 n == 1）
for (int i = 1; i <= n; i++) rk[sa[i]] = i;
for (int i = 1, k = 0; i <= n; i++) {
    if (rk[i] == 1) { k = 0; continue; }
    if (k) k--;
    int j = sa[rk[i] - 1];
    while (i + k <= n && j + k <= n && s[i + k] == s[j + k]) k++;
    height[rk[i]] = k;
}''', "Kasai 算法线性求 height 最小骨架（8 行）"),
        DIAG("compare", cap="后缀数组构造：倍增 O(n log n) vs DC3 线性 O(n) 对比",
             left=("倍增 + 基数排序", ["时间 O(n log n)，代码仅 ~25 行，极易默写", "常数极小且可提前 break，1e6 约 250~350ms", "竞赛实战 99% 场景的首选方案"]),
             right=("DC3 算法（mod 3 分治）", ["按 i%3!=0 构造 2n/3 规模子问题递归，再 O(n) 归并 B0", "理论时间 T(n) = T(2n/3) + O(n) = O(n)", "代码长约 90 行且常数与空间较大，实战多作思想了解（或改用 SA-IS）"])),
    ],
    cover="覆盖：height 定义 / Kasai 骨架 / 倍增与 DC3 对比",
))

SEC.append(DERIVE(
    "Kasai 算法与不同子串计数推导：为何按原串顺序扫描只需 O(n)",
    [P("问题：若对每个排名 $r = 2..n$ 逐字符比较 <code>sa[r]</code> 与 <code>sa[r - 1]</code>，在全 <code>'a'</code> 串上总比较次数为 $1 + 2 + \\dots + (n-1) = O(n^2)$。如何避免重复比较已经匹配过的前缀？")],
    [("① 关键不变量：h[i] >= h[i - 1] - 1",
      [P("记 $h[i] = height[rk[i]]$（后缀 $i$ 与其排名前驱的 LCP）。若 $h[i-1] \\le 1$，不等式显然成立。若 $h[i-1] &gt; 1$，设排在后缀 $i-1$ 紧前面的是后缀 $j = sa[rk[i-1]-1]$，两者首字符必然相同，且 LCP 为 $h[i-1]$。同时去掉首字符，得到后缀 $j+1$ 与后缀 $i$：它们满足字典序 $S[j+1..] &lt; S[i..]$ 且 $\\text{lcp}(j+1, i) = h[i-1] - 1$。再看排名紧挨在后缀 $i$ 前面的后缀 $p = sa[rk[i]-1]$，在字典序上必有 $S[j+1..] \\le S[p..] &lt; S[i..]$。由字典序夹逼性质，中间串 $p$ 与右端串 $i$ 的公共前缀不会短于左端串 $j+1$ 与 $i$ 的公共前缀，故 $h[i] = \\text{lcp}(p, i) \\ge \\text{lcp}(j+1, i) = h[i-1] - 1$。")],
      [P("验证：对 <code>\"banana\"</code>，后缀 2 (<code>\"anana\"</code>) 前驱是后缀 4 (<code>\"ana\"</code>)，$h[2] = 3$；右移一位看后缀 3 (<code>\"nana\"</code>)，前驱是后缀 5 (<code>\"na\"</code>)，$h[3] = 2 \\ge 3 - 1$，直接从 <code>k = 2</code> 开始验证即可，省去前两位重复比较。")]),
     ("② 均摊 O(n) 与本质不同子串计数公式",
      [P("按原串下标 $i = 1..n$ 维护 <code>k</code>（即当前的 $h[i]$）：每进入下一个 $i$，先令 <code>k = max(0, k - 1)</code>，再不断 <code>k++</code> 暴力扩展。因为 <code>k</code> 全程至多减 1 共 $n$ 次，且始终 $0 \\le k \\le n$，故 <code>k++</code> 的总执行次数严格 $\\le 2n$，求 <code>height</code> 总耗时严格 $O(n)$。进而统计本质不同子串：按排名依次加入后缀 <code>sa[1], ..., sa[n]</code>，后缀 <code>sa[i]</code> 共有 $n - sa[i] + 1$ 个前缀，其中与前面所有后缀重复的前缀长度恰好是 $\\max_{j &lt; i} \\text{lcp}(sa[j], sa[i]) = height[i]$，因此总数为 $\\sum_{i=1}^n (n - sa[i] + 1 - height[i])$。")],
      [P("验证：对 <code>\"banana\"</code>（$n=6$），总子串数 $6 \\times 7 / 2 = 21$，$\\sum height = 0+1+3+0+0+2 = 6$，本质不同子串数 $= 21 - 6 = 15$。")])],
    [P("结论：Kasai 算法沿原串下标利用 $h[i] \\ge h[i-1] - 1$ 在 $O(n)$ 时间内求出全部 <code>height</code>；结合 LCP 定理，本质不同子串数等于 $\\frac{n(n+1)}{2} - \\sum_{i=2}^n height[i]$。")],
    cover="覆盖：Kasai 不变量证明 / 均摊线性 / 子串去重公式",
    think=[
        ("Kasai 算法为什么必须按原串下标 i = 1..n 的顺序计算 height[rk[i]]，如果改成按排名 r = 1..n 顺序计算 height[r] 并沿用 k-- 会怎么样？",
         "结论：按排名顺序无法保证 height[r] >= height[r-1] - 1，沿用 k-- 会直接算出错误答案 WA。理由：排名相邻的两个后缀在原串中的起始位置毫无关联，可能 height[r-1] = 100 而下一名首字符就不同导致 height[r] = 0（例如 \"banana\" 中 height[3]=3，但紧接着 height[4]=0，差值远超 1）。只有按原串位置 i-1 到 i 同步剥去首字符，才能构造出位于中间的夹逼后缀 j+1，从而严格保证下界 h[i] >= h[i-1] - 1。常见错路：把循环写成 for (int r = 1; r <= n; r++) 导致全盘 WA。"),
    ],
))

SEC.append(WALK(
    "用法 · Height 数组落地：求字符串本质不同子串个数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2408" target="_blank" rel="noopener">洛谷 P2408 不同子串个数</a> <span class="badge diff">提高+/省选-</span> —— 给定长度为 $n$（$n \\le 10^5$）的小写字母串，求其本质不同的非空子串总数。')],
    [("① Kasai 求 height 与去重计数核心",
      [C(r'''for (int i = 1; i <= n; i++) rk[sa[i]] = i;
for (int i = 1, k = 0; i <= n; i++) {
    if (rk[i] == 1) { k = 0; continue; }
    if (k) k--;
    int j = sa[rk[i] - 1];
    while (i + k <= n && j + k <= n && s[i + k] == s[j + k]) k++;
    height[rk[i]] = k;
}
long long ans = 1LL * n * (n + 1) / 2;
for (int i = 2; i <= n; i++) ans -= height[i];''', "O(n) 求 height 并用 long long 容斥计数"),
       DIAG("flow", cap="SA + Kasai 线性求 height 与不同子串计数流程", items=[
           "倍增基数排序求出 sa[1..n] 并同步重建 rk[sa[i]] = i",
           {"c": "for (i = 1..n) { if (rk[i] == 1) k = 0; else ... }", "t": "按原串位置依次算 height[rk[i]]"},
           {"c": "if (k) k--; while (s[i+k] == s[j+k]) k++;", "t": "从 k-1 起步扩展，均摊 O(n)"},
           "输出 n*(n+1)/2 - sum(height[2..n])",
       ])],
      [P("注意 $n = 10^5$ 时总子串数约 $5 \\times 10^9$ 超出 32 位 <code>int</code> 上限，<code>ans</code> 与乘法 <code>1LL * n * (n + 1) / 2</code> 必须使用 <code>long long</code>。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
char s[MAXN];
int sa[MAXN], rk[MAXN], oldrk[MAXN * 2], id[MAXN], px[MAXN], cnt[MAXN], height[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n >> (s + 1);
    int m = 128;

    for (int i = 1; i <= n; i++) cnt[rk[i] = (unsigned char)s[i]]++;
    for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
    for (int i = n; i >= 1; i--) sa[cnt[rk[i]]--] = i;

    for (int w = 1; w < n; w <<= 1) {
        int p = 0;
        for (int i = n - w + 1; i <= n; i++) id[++p] = i;
        for (int i = 1; i <= n; i++)
            if (sa[i] > w) id[++p] = sa[i] - w;
        memset(cnt, 0, (m + 1) * sizeof(int));
        for (int i = 1; i <= n; i++) cnt[px[i] = rk[id[i]]]++;
        for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
        for (int i = n; i >= 1; i--) sa[cnt[px[i]]--] = id[i];
        memcpy(oldrk, rk, (n + 1) * sizeof(int));
        p = 0;
        for (int i = 1; i <= n; i++)
            rk[sa[i]] = (oldrk[sa[i]] == oldrk[sa[i - 1]] &&
                         oldrk[sa[i] + w] == oldrk[sa[i - 1] + w]) ? p : ++p;
        if (p == n) break;
        m = p;
    }

    for (int i = 1; i <= n; i++) rk[sa[i]] = i;
    for (int i = 1, k = 0; i <= n; i++) {
        if (rk[i] == 1) { k = 0; continue; }
        if (k) k--;
        int j = sa[rk[i] - 1];
        while (i + k <= n && j + k <= n && s[i + k] == s[j + k]) k++;
        height[rk[i]] = k;
    }

    long long ans = 1LL * n * (n + 1) / 2;
    for (int i = 2; i <= n; i++) ans -= height[i];
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 $O(n \\log n)$，空间 $O(n)$；对样例 <code>n = 5, s = \"aabaa\"</code>，总子串 15 减去 <code>sum(height) = 4</code> 得 <code>11</code>。")])],
    [P("竞赛用法：见到「本质不同子串数」「两后缀 LCP」「出现 $K$ 次最长子串」「两串公共子串」，先套 SA + Kasai 求 <code>height</code>，再按题意选 ST 表、二分分组、滑动窗口或单调栈。")],
    cover="覆盖：Height 数组与本质不同子串 / 洛谷 P2408",
    tags=["模型：本质不同子串", "O(n log n)", "坑：答案爆 int 用 long long"],
    think=[
        ("按排名依次加入后缀 sa[i] 时，为什么只需减去它与紧邻前驱 sa[i-1] 的 LCP（即 height[i]），不会漏减它与更早后缀 sa[j]（j < i-1）的公共前缀吗？",
         "结论：绝对不会漏减，因为 sa[i] 与所有更早后缀的最大 LCP 恰好就是 height[i]。理由：由 LCP 定理，对任意 j < i，lcp(sa[j], sa[i]) = min_{t=j+1..i} height[t] <= height[i]。也就是说，凡是 sa[i] 与任意更早后缀 sa[j] 共享的前缀，其长度都不会超过 height[i]，因此必定已经被紧邻前驱 sa[i-1] 完整包含。只要把长度 1..height[i] 的前缀全部扣除，剩下的 n - sa[i] + 1 - height[i] 个前缀就全是首次出现的新子串。常见错路：担心更早的串匹配更长而试图去重多次，反而破坏了正确性。"),
    ],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（cnt 桶大小开小导致越界）：</b>若字符串含大小写字母和数字，初始 <code>m</code> 至少为 128；若对整数序列先离散化再建 SA，离散化后值域可达 $n$，因此 <code>cnt</code> 数组大小应为 <code>max(128, MAXN)</code>。",
    "<b>错 2（忽略 rk[i] == 1 时重置 k = 0）：</b>在 Kasai 循环中遇到 <code>rk[i] == 1</code> 时，若只写 <code>continue;</code> 而忘记 <code>k = 0;</code>，下一轮循环会把前一次残留的大 <code>k</code> 带入导致错算 <code>height</code>！",
    "<b>错 3（拼接多串时用相同分隔符或忘记选字典序外字符）：</b>把多个串拼在一起建 SA 时，不同串之间必须插<b>互不相同</b>且不出现在原字符集中的分隔符（若仅两串可插一个未出现字符如 <code>'#'</code>），否则跨串伪匹配会把 LCP 算长。",
    "<b>错 4（用 height 滑窗/ST 表时搞混区间左端点 l 与 l+1）：</b>排名 <code>l</code> 与 <code>r</code>（$l &lt; r$）的 LCP 是 $\\min_{k=l+1}^{r} height[k]$，包含的是 <code>r - l</code> 个 <code>height</code> 值而非 <code>r - l + 1</code> 个；问「至少出现 $K$ 次」对应的是长度为 <code>K - 1</code> 的 <code>height</code> 窗口！",
]))

SEC.append(REPRO(
    "合上页面，独立默写「倍增基数排序 SA + Kasai 求 height」完整模板，写一份 $O(n^2 \\log n)$ 暴力排序所有后缀的程序，在随机串（长度 1..200、字符集 {'a','b','c'}，特别包含 n=1 和全相同串）上对拍 2000 组。",
    "把 Kasai 循环里 if (rk[i] == 1) 的 k = 0 删掉，用对拍器观察它如何迅速抓出反例。",
))

M = MATH("数学补给：Kasai 势能上界与 DC3 线性递推分析", [
    P("<b>1. Kasai 比较次数严格上界：</b>在 <code>for (i = 1..n)</code> 循环中，每次迭代开始 <code>k</code> 至多减少 1（或归零），因此全过程 <code>k</code> 减少的总量 $\\le n$；又因为任何时刻都有 $0 \\le k \\le n$，设 <code>while</code> 成功执行（即 <code>k++</code>）总次数为 $T$，必有 $T - n \\le n \\implies T \\le 2n$。加上每轮至多 1 次失配比较，总字符比较次数不超过 $3n$。"),
    P("<b>2. DC3 算法为何是 $O(n)$：</b>DC3 将所有后缀下标按模 3 分成集合 $B_{1,2} = \\{i : i \\bmod 3 \\ne 0\\}$（规模约 $2n/3$）与 $B_0 = \\{i : i \\bmod 3 = 0\\}$（规模约 $n/3$）。先用基数排序对 $B_{1,2}$ 的三元组子串 $S[i..i+2]$ 离散化，拼接成长度 $2n/3$ 的新串递归求出 $B_{1,2}$ 内部精确排位；再借 $i+1 \\in B_1$ 用单趟基数排序 $O(n)$ 推出 $B_0$ 的内部排位；最后任意 $i \\in B_0, j \\in B_{1,2}$ 至多比较 2 个字符就能落到 $B_{1,2}$ 已知排位上，故 $O(n)$ 归并完成。由主定理 $T(n) = T(2n/3) + O(n) = O(n)$。"),
    P("<b>3. 竞赛选型建议：</b>由于倍增 SA 仅有 25 行且常数极小，在 $n \\le 10^6$ 时往往比代码冗长、内存开销大的 DC3 更快更稳；若确实遇到卡 $\\log$ 的极端 $O(n)$ 模板题，可采用诱导排序（SA-IS）或后缀自动机（SAM）。"),
])

CHECK = [
    "能口述倍增基数排序中 id[] 如何复用上一轮 sa[] 省掉第二趟计数排序，以及倒序填 sa[] 保稳定的原因。",
    "能独立证明 Kasai 不变量 h[i] >= h[i-1] - 1 并默写出不漏 k=0 与 rk[sa[i]]=i 的 8 行代码。",
    "能把「本质不同子串」「至少出现 K 次最长子串」「两串相同子串对数」准确翻译为 height 数组上的操作。",
]

CH1 = CH(
    "[USACO06DEC] Milk Patterns G", "P2852", "提高+/省选-", "https://www.luogu.com.cn/problem/P2852",
    [P("给定长度为 $n$（$1 \\le n \\le 2 \\times 10^4$）的整数序列（元素值 $0 \\le a_i \\le 10^6$）以及整数 $K$（$2 \\le K \\le n$），求在序列中<b>至少出现 $K$ 次</b>（允许重叠）的最长连续子段长度。")],
    sample="输入：\n8 2\n1\n2\n3\n2\n3\n2\n3\n1\n\n输出：\n4",
    hint=[
        "元素值域到 10^6，但序列长度仅 20000，先将原数组离散化到 1..n 再套用倍增后缀数组与 Kasai 求 height。",
        "若一个子串出现至少 K 次，对应的 K 个后缀按字典序必然排在一起形成连续的 K 个排名；它们共同的 LCP 等于对应连续 K - 1 个 height 的最小值！",
    ],
    idea=[
        "将输入整数序列离散化为 $1..m$（$m \\le n$），把初始计数排序的字符集 <code>m</code> 设为离散化后的值域大小，跑倍增 SA 与 Kasai 求 <code>height[1..n]</code>。",
        "按 LCP 定理，任意 $K$ 个后缀的公共前缀最长不会超过字典序连续 $K$ 个后缀 <code>sa[r-K+1..r]</code> 的公共前缀，即 $\\min_{t=r-K+2}^{r} height[t]$。问题转化为：求数组 <code>height[2..n]</code> 中所有长度为 $W = K - 1$ 的滑动窗口最小值的最大值。",
        "用单调递增队列在 $O(n)$ 内扫过 <code>height[2..n]</code> 即可；总时间 $O(n \\log n)$。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 20005;
int a[MAXN], sa[MAXN], rk[MAXN], oldrk[MAXN * 2], id[MAXN], px[MAXN], cnt[MAXN], height[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, K;
    cin >> n >> K;
    vector<int> vals(n);
    for (int i = 1; i <= n; i++) {
        cin >> a[i];
        vals[i - 1] = a[i];
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    for (int i = 1; i <= n; i++) {
        a[i] = (int)(lower_bound(vals.begin(), vals.end(), a[i]) - vals.begin()) + 1;
    }

    int m = (int)vals.size();
    for (int i = 1; i <= n; i++) cnt[rk[i] = a[i]]++;
    for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
    for (int i = n; i >= 1; i--) sa[cnt[rk[i]]--] = i;

    for (int w = 1; w < n; w <<= 1) {
        int p = 0;
        for (int i = n - w + 1; i <= n; i++) id[++p] = i;
        for (int i = 1; i <= n; i++)
            if (sa[i] > w) id[++p] = sa[i] - w;
        memset(cnt, 0, (m + 1) * sizeof(int));
        for (int i = 1; i <= n; i++) cnt[px[i] = rk[id[i]]]++;
        for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
        for (int i = n; i >= 1; i--) sa[cnt[px[i]]--] = id[i];
        memcpy(oldrk, rk, (n + 1) * sizeof(int));
        p = 0;
        for (int i = 1; i <= n; i++)
            rk[sa[i]] = (oldrk[sa[i]] == oldrk[sa[i - 1]] &&
                         oldrk[sa[i] + w] == oldrk[sa[i - 1] + w]) ? p : ++p;
        if (p == n) break;
        m = p;
    }

    for (int i = 1; i <= n; i++) rk[sa[i]] = i;
    for (int i = 1, k = 0; i <= n; i++) {
        if (rk[i] == 1) { k = 0; continue; }
        if (k) k--;
        int j = sa[rk[i] - 1];
        while (i + k <= n && j + k <= n && a[i + k] == a[j + k]) k++;
        height[rk[i]] = k;
    }

    int W = K - 1, ans = 0;
    deque<int> dq;
    for (int i = 2; i <= n; i++) {
        while (!dq.empty() && height[dq.back()] >= height[i]) dq.pop_back();
        dq.push_back(i);
        if (dq.front() <= i - W) dq.pop_front();
        if (i >= W + 1) ans = max(ans, height[dq.front()]);
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("a[i] = lower_bound(...) + 1;", "整数序列离散化到 1..m（不能从 0 开始，因为 0 留给越界第二关键字）"),
        ("int W = K - 1;", "K 个连续排名后缀对应 K - 1 个相邻 height 值"),
        ("if (i >= W + 1) ans = max(ans, height[dq.front()]);", "height 有效下标从 2 开始，第 1 个满窗口右端点在 i = 2 + W - 1 = W + 1"),
    ],
    pitfalls=[
        "离散化后的值必须从 1 开始编号，绝不能从 0 开始，否则会和倍增中代表越界的第二关键字 0 冲突。",
        "滑动窗口宽度是 K - 1 而非 K，且合法右端点从 i = K 开始（即 W + 1）。",
    ],
)

CH2 = CH(
    "[HAOI2016] 找相同字符", "P3181", "省选/NOI-", "https://www.luogu.com.cn/problem/P3181",
    [P("给定两个小写字母串 $S_1, S_2$（$|S_1|, |S_2| \\le 2 \\times 10^5$），求从 $S_1$ 和 $S_2$ 中各取出一个非空子串且两者完全相同的方案数（两个子串只要起始位置不同就算不同方案）。")],
    sample="输入：\naabb\nbbaa\n\n输出：\n10",
    hint=[
        "对任意单个字符串 S，记 f(S) 为从 S 中选出两个不同起始位置的相同非空子串的无序对数，则 f(S) 恰好等于所有后缀对 (i < j) 的 LCP 之和！",
        "把两串用未出现的分隔符 '#' 拼接成 S1 + '#' + S2，跨过 '#' 的公共前缀不可能存在，因此答案就是 f(S1 + '#' + S2) - f(S1) - f(S2)！",
        "怎么 O(n) 求单串所有后缀对 LCP 之和？即求 height[2..n] 所有子区间的最小值之和——经典单调栈！",
    ],
    idea=[
        "定义函数 <code>solve(S)</code> 计算字符串 <code>S</code> 中所有不同后缀对的 LCP 总和：每对位置不同但内容相同的非空子串，唯一对应一对不同后缀的公共前缀，因此 <code>solve(S)</code> 恰为 <code>S</code> 内部相同非空子串无序对数。",
        "用不属于小写字母集的 <code>'#'</code> 拼接得到 <code>S1 + '#' + S2</code>：任何一对跨串公共前缀都会在 <code>'#'</code> 处截断，因此 <code>solve(S1 + '#' + S2)</code> 恰好等于「同在 $S_1$ 内的对数 + 同在 $S_2$ 内的对数 + 分别在 $S_1, S_2$ 各取一个的对数」，直接相减即得答案！",
        "计算 <code>solve(S)</code> 时，建立 SA 与 <code>height[2..n]</code>，问题等价于求 $\\sum_{2 \\le l \\le r \\le n} \\min_{k=l}^r height[k]$。用单调栈求出每个 <code>i</code> 左侧第一个严格小于 <code>height[i]</code> 的位置 <code>L[i]</code> 与右侧第一个小于等于 <code>height[i]</code> 的位置 <code>R[i]</code>（一侧严格、一侧非严格避免相等值重复计数），累加 <code>height[i] * (i - L[i]) * (R[i] - i)</code> 即可。总时间 $O((|S_1|+|S_2|)\\log(|S_1|+|S_2|))$。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

long long solve_single(const string& str) {
    int n = (int)str.size();
    if (n <= 1) return 0;
    vector<int> sa(n + 1), rk(n + 1), oldrk(2 * n + 2, 0), id(n + 1), px(n + 1);
    int m = max(128, n);
    vector<int> cnt(m + 1, 0);

    for (int i = 1; i <= n; i++) cnt[rk[i] = (unsigned char)str[i - 1]]++;
    for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
    for (int i = n; i >= 1; i--) sa[cnt[rk[i]]--] = i;

    for (int w = 1; w < n; w <<= 1) {
        int p = 0;
        for (int i = n - w + 1; i <= n; i++) id[++p] = i;
        for (int i = 1; i <= n; i++)
            if (sa[i] > w) id[++p] = sa[i] - w;
        fill(cnt.begin(), cnt.begin() + m + 1, 0);
        for (int i = 1; i <= n; i++) cnt[px[i] = rk[id[i]]]++;
        for (int i = 1; i <= m; i++) cnt[i] += cnt[i - 1];
        for (int i = n; i >= 1; i--) sa[cnt[px[i]]--] = id[i];
        copy(rk.begin(), rk.end(), oldrk.begin());
        p = 0;
        for (int i = 1; i <= n; i++)
            rk[sa[i]] = (oldrk[sa[i]] == oldrk[sa[i - 1]] &&
                         oldrk[sa[i] + w] == oldrk[sa[i - 1] + w]) ? p : ++p;
        if (p == n) break;
        m = p;
    }

    for (int i = 1; i <= n; i++) rk[sa[i]] = i;
    vector<int> height(n + 1, 0);
    for (int i = 1, k = 0; i <= n; i++) {
        if (rk[i] == 1) { k = 0; continue; }
        if (k) k--;
        int j = sa[rk[i] - 1];
        while (i + k <= n && j + k <= n && str[i + k - 1] == str[j + k - 1]) k++;
        height[rk[i]] = k;
    }

    vector<int> L(n + 1), R(n + 1), st;
    for (int i = 2; i <= n; i++) {
        while (!st.empty() && height[st.back()] >= height[i]) st.pop_back();
        L[i] = st.empty() ? 1 : st.back();
        st.push_back(i);
    }
    st.clear();
    for (int i = n; i >= 2; i--) {
        while (!st.empty() && height[st.back()] > height[i]) st.pop_back();
        R[i] = st.empty() ? n + 1 : st.back();
        st.push_back(i);
    }

    long long res = 0;
    for (int i = 2; i <= n; i++) {
        res += 1LL * height[i] * (i - L[i]) * (R[i] - i);
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s1, s2;
    cin >> s1 >> s2;
    long long ans = solve_single(s1 + "#" + s2) - solve_single(s1) - solve_single(s2);
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("solve_single(s1 + \"#\" + s2) - solve_single(s1) - solve_single(s2)", "用容斥把跨两串配对化为三次单串后缀 LCP 总和计算，省去维护两个单调栈的繁琐分讨"),
        ("左侧弹 >= 得严格小于 L[i]，右侧弹 > 得小于等于 R[i]", "保证相等的 height[i] 中每个区间仅被最右侧（或最左侧）最小值归属一次，不重不漏"),
        ("1LL * height[i] * (i - L[i]) * (R[i] - i)", "总和可达 10^15 量级，必须全程使用 long long"),
    ],
    pitfalls=[
        "单调栈左右两边如果都写 >=（或都写 >），遇到相邻相等 height 时会漏算或重复计算区间贡献。",
        "分隔符 '#' 只出现一次，以 '#' 开头的后缀与其他任何后缀的 LCP 恒为 0，不会引入任何虚假配对。",
    ],
)

LESSONS = [LESSON(
    35, "后缀数组（SA）：倍增、Height 数组与 DC3 思想",
    "掌握倍增基数排序构建后缀数组与 Kasai 线性求 height，借 LCP 定理解决子串去重、重复子串与多串匹配。",
    85, ["后缀数组", "倍增基数排序", "height", "DC3"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 后缀数组（SA）", "《算法竞赛进阶指南》字符串章节", "Kärkkäinen & Sanders, Simple Linear Work Suffix Array Construction (DC3)"],
)]
