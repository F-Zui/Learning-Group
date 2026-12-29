# -*- coding: utf-8 -*-
"""第 33 节 · Manacher 与最小表示法"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("本节讲两个线性时间 $O(n)$ 字符串算法：<b>Manacher</b> 在单次扫描内求出每个中心的最长回文半径，把朴素中心扩展的 $O(n^2)$ 压到 $O(n)$；<b>最小表示法</b>用双指针维护环状串的两个候选起点，一旦失配就整段跳过不可能成为答案的前缀，在 $O(n)$ 时间求出字典序最小的循环同构。"))
SEC.append(Q("两个算法提速的共同本质都是「利用已经匹配过的信息避免回头重扫」：Manacher 用最右回文盒的镜像对称初始化半径，最小表示法用失配位置一次性淘汰整段无效起点。"))

# ================================================================ 主题 1：Manacher 算法
SEC.append(INTRO(
    "Manacher 算法：在线性时间内求出所有中心的最长回文半径",
    what=[P("在原串 $S$ 的每个字符两侧插入未出现过的分隔符 <code>#</code>，并在首尾各放一个互异哨兵 <code>^</code> 与 <code>$</code>，得到长度为 $2n+1$（不含哨兵）的新串 $T$。Manacher 维护数组 <code>d[i]</code>，表示以新串下标 <code>i</code> 为中心的最大回文半径（包含中心本身），并同步记录当前右边界最靠右的回文盒 <code>[l, r]</code> 及其中点 <code>mid</code>。")],
    can=[L([
        "<b>求全部最长回文半径</b>：时间复杂度 $O(n)$、空间复杂度 $O(n)$，直接得到原串任意位置的最长奇/偶回文子串长度（恰为 <code>d[i] - 1</code>）；",
        "<b>统计与扩展应用</b>：一次扫描可算全部回文子串总数 $\\sum \\lfloor d[i]/2 \\rfloor$，或配合左右端点递推求最长双回文串、按长度桶计数；若需统计<b>本质不同</b>回文子串个数，则应转向后续的回文自动机（PAM）。",
    ])],
    frame=[
        C(r'''// 新串下标 1..m 为 #s[0]#s[1]#...#，0 放 '^'，m+1 放 '$'
int mid = 0, r = 0; // r 为当前最右回文盒的右边界（闭区间右端）
for (int i = 1; i <= m; i++) {
    d[i] = (i < r) ? min(d[2 * mid - i], r - i) : 1;
    while (t[i - d[i]] == t[i + d[i]]) d[i]++;
    if (i + d[i] > r) { mid = i; r = i + d[i]; }
}''', "Manacher 核心骨架（开边界 r = mid + d[mid] 写法，简洁无边界偏移）"),
        T(["变量 / 数组", "含义与边界"], [
            ["<code>t[0..m+1]</code>", "预处理串：<code>t[0]='^'</code>、<code>t[m+1]='$'</code>，中间 <code>1..m</code> 交替存放 <code>#</code> 与原串字符（<code>m = 2n + 1</code>）"],
            ["<code>d[i]</code>", "以 <code>i</code> 为中心的最长回文半径（含中心），覆盖闭区间 <code>[i-d[i]+1, i+d[i]-1]</code>，原串回文长度 = <code>d[i] - 1</code>"],
            ["<code>mid, r</code>", "目前到达最远的回文中心与开右边界 <code>r = mid + d[mid]</code>；满足 <code>i &lt; r</code> 时可用对称点 <code>j = 2*mid - i</code>"],
        ]),
        DIAG("array", cap="原串 \"ababa\" 预处理后的 t 与回文半径 d[i]（标出最右回文盒与对称点）",
             cells=["#", "a", "#", "b", "#", "a", "#", "b", "#", "a", "#"],
             idx=True, hl=[5, 7, 3],
             marks={3: "j=2mid-i", 5: "mid(d=6)", 7: "i(d≥4)", 10: "r-1"},
             note="此处为 0-based 示意：mid=5 时回文盒覆盖 [0, 10]（开边界 r=11）；算 i=7 时对称点 j=3 有 d[3]=4，且 r-i=4，直接从 4 起步避免重复比较"),
    ],
    cover="覆盖：Manacher 预处理 / d 数组含义 / 核心骨架",
    think=[
        ("预处理新串首尾为什么要分别放两个互异哨兵 '^' 和 '$'，只放相同的字符行不行？",
         "结论：必须放两个互异且不在原串及分隔符中出现的字符，放相同字符会立刻越界。理由：外扩循环 while(t[i-d[i]] == t[i+d[i]]) 依靠左右字符失配自然停止，不写下标边界判断；若首尾都放 '#'，当中心 i 扩到整串两端时会把两个哨兵判为相等，下一轮立刻访问 t[-1] 与 t[m+2] 触发越界。常见错路：省掉哨兵后在 while 里漏写 i-d[i] &gt;= 1 导致 RE。"),
    ],
))

SEC.append(DERIVE(
    "Manacher 推导：为什么插 '#' 能统一奇偶，且总比较次数严格 O(n)",
    [P("问题：朴素做法枚举每个回文中心向两侧暴力扩展，遇到全 <code>'a'</code> 串时每次都要扩到边界，总耗时 $O(n^2)$；而且奇数回文中心在字符上、偶数回文中心在两字符缝隙中，分开讨论极易写错下标。")],
    [("① 插分隔符统一奇偶，并建立半径与原长的精确换算",
      [P("在相邻字符间及两端各插入一个 <code>#</code>，原串长度 $n$ 变为 $m = 2n + 1$。此时任何奇数长度回文串中心仍在原字符位置，任何偶数长度回文串中心落在中间的 <code>#</code> 上，两者在新串中都是<b>奇数长度</b>回文。且极长回文在新串两端必然停在 <code>#</code> 上，包含 $d[i] - 1$ 个原串字符与 $d[i]$ 个 <code>#</code>，因此对应原串回文长度恰好恒等于 <code>d[i] - 1</code>。")],
      [P("验证：原串 <code>\"abba\"</code> 变为 <code>\"#a#b#b#a#\"</code>。以中间 <code>#</code>（下标 5）为中心，覆盖 <code>[1, 9]</code>，半径 <code>d[5] = 5</code>，原串长度 <code>5 - 1 = 4</code>；以单个 <code>'a'</code>（下标 2）为中心，覆盖 <code>\"#a#\"</code>，半径 <code>d[2] = 2</code>，原串长度 <code>2 - 1 = 1</code>。")]),
     ("② 利用最右回文盒的镜像对称初始化 d[i]",
      [P("设当前最右回文盒中心为 <code>mid</code>，开右边界为 <code>r = mid + d[mid]</code>（对称开左边界为 <code>l = mid - d[mid]</code>）。当枚举到 <code>i &lt; r</code> 时，它在盒内关于 <code>mid</code> 的对称点为 <code>j = 2 * mid - i</code>。因为开区间 <code>(l, r)</code> 内左右完全镜像，以 <code>j</code> 为中心、且不越出 <code>(l, r)</code> 的那一段回文，镜像到 <code>i</code> 处必然也是回文，因此直接得到下界 <code>d[i] &gt;= min(d[j], r - i)</code>。")],
      [P("验证：若 <code>d[j] &lt; r - i</code>，说明 <code>j</code> 的回文被严格包在盒内，其外侧一对字符在 <code>j</code> 处已经失配，镜像到 <code>i</code> 处同样失配，<code>d[i]</code> 严格等于 <code>d[j]</code>，<code>while</code> 一次就退；仅当 <code>d[j] &gt;= r - i</code> 顶到盒边界 <code>r</code> 时，右侧未知区域才需要继续外扩。")]),
     ("③ 势能摊还证明总时间 O(n)",
      [P("观察开右边界 <code>r</code>：每次 <code>while</code> 条件成立使 <code>d[i]</code> 加 1 时，要么原本 <code>i &gt;= r</code>（本步结束时新边界 <code>i + d[i] &gt; r</code>），要么原本 <code>i &lt; r</code> 且初始化已经让 <code>i + d[i] == r</code>（只要成功扩 1 步，<code>i + d[i]</code> 就立刻严格大于 <code>r</code>）。因此 <code>while</code> 每成功执行 1 次，循环结束后的新 <code>r</code> 至少向右推进 1 格。")],
      [P("验证：<code>r</code> 从 0 开始单调不减，最大不超过 $m + 1 = 2n + 2$，故全过程 <code>while</code> 成功总次数 $\\le 2n + 2$，失败次数每个位置至多 1 次（总计 $2n + 1$ 次），总字符比较次数严格不超过 $4n + 3 = O(n)$。")])],
    [P("结论：Manacher 通过插入分隔符统一奇偶回文，并用最右回文盒 <code>(mid, r)</code> 将回文半径初始化为 <code>min(d[2*mid-i], r-i)</code>，在 $O(n)$ 时间内求出所有中心的最长回文半径。")],
    cover="覆盖：奇偶统一 / 镜像下界 / 势能线性证明",
    think=[
        ("当 i < r 且对称点满足 d[j] == r - i 时，为什么不能直接令 d[i] = d[j] 跳过 while，而必须继续尝试外扩？",
         "结论：此时 d[i] 仍可能大于 r - i，必须执行 while 外扩。理由：d[j] == r - i 说明 j 的回文恰好触及最右盒子的左边界 l+1，j 处停下是因为 t[l] != t[2j-l]；但镜像到 i 时，t[r] 落在当前盒外且尚未与盒左侧对称位置比较过，t[r] 完全可能恰好等于 t[2i-r] 从而把回文继续向右延长。常见错路：把 d[j] <= r - i 都当成定值直接 continue，导致漏算跨出右边界的更长回文。"),
    ],
))

SEC.append(WALK(
    "Manacher 落地：千万级字符串求最长回文子串",
    [P('例题 · 【模板】manacher · <a href="https://www.luogu.com.cn/problem/P3805" target="_blank" rel="noopener">洛谷 P3805</a> <span class="badge diff">普及+/提高</span> —— 给定只含小写字母的字符串 $S$（$|S| \\le 1.1 \\times 10^7$），求 $S$ 的最长回文子串长度。')],
    [("① 预处理插分隔符与主循环流程",
      [C(r'''int m = 0;
t[0] = '^';
for (int i = 0; s[i]; i++) {
    t[++m] = '#';
    t[++m] = s[i];
}
t[++m] = '#';
t[m + 1] = '$';''', "线性构造预处理串 t"),
       DIAG("flow", cap="Manacher 算法单次扫描执行流程", items=[
           "构造 t = \"^#s[0]#...#$\"，置 mid = 0, r = 0",
           {"q": "当前中心 i < r ？", "yes": "d[i] = min(d[2*mid-i], r-i)", "no": "d[i] = 1"},
           {"c": "while (t[i - d[i]] == t[i + d[i]]) d[i]++;", "t": "尝试向右边界外继续扩展"},
           {"q": "i + d[i] > r ？", "yes": "mid = i; r = i + d[i]", "no": "保持原最右盒"},
           "更新 ans = max(ans, d[i] - 1)，遍历完输出 ans",
       ])],
      [P("字符数高达 $1.1 \\times 10^7$，预处理串长度 $m = 2n + 1 \\approx 2.2 \\times 10^7$，必须开静态全局数组并避免用 <code>string</code> 逐字符拼接产生多余拷贝。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 11000005;
char s[MAXN], t[MAXN * 2];
int d[MAXN * 2];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> s;
    int m = 0;
    t[0] = '^';
    for (int i = 0; s[i]; i++) {
        t[++m] = '#';
        t[++m] = s[i];
    }
    t[++m] = '#';
    t[m + 1] = '$';

    int mid = 0, r = 0, ans = 0;
    for (int i = 1; i <= m; i++) {
        d[i] = (i < r) ? min(d[2 * mid - i], r - i) : 1;
        while (t[i - d[i]] == t[i + d[i]]) d[i]++;
        if (i + d[i] > r) {
            mid = i;
            r = i + d[i];
        }
        ans = max(ans, d[i] - 1);
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17，适配 P3805 1.1e7 规模）")],
      [P("时间复杂度 $O(n)$，全局数组占用约 $11 + 22 + 88 = 121$ MB 内存；对样例 <code>\"aaa\"</code> 得到 <code>m = 7</code>、最大 <code>d[4] = 4</code>，输出 <code>3</code>。")])],
    [P("竞赛用法：见到「最长回文子串」「每个位置的最长回文半径」「两段回文拼接」优先上 Manacher；时间 $O(n)$，主要坑点是数组忘记开原长的 2 倍以及哨兵与字符集冲突。")],
    cover="覆盖：洛谷 P3805 / Manacher 模板落地",
    tags=["模型：最长回文子串", "O(n)", "坑：数组开 2 倍与哨兵"],
    think=[
        ("如果误把初始化写成 d[i] = d[2*mid-i]（漏掉了和 r - i 取 min），在什么情况下会出错？",
         "结论：会导致严重 WA 甚至数组越界 RE，而且破坏线性复杂度。理由：当对称点 j 的回文半径超出最右盒左边界 l 时，d[j] > r - i，而盒外右侧 [r, i+d[j]-1] 的字符完全没有保证和左侧镜像相等；直接给 d[i] 赋 d[j] 会跳过未验证区间，把非回文误当回文，甚至让 i + d[i] 直接冲出 t[m+1] 哨兵触发越界。常见错路：只测对称全相同样例未暴露此 bug。"),
    ],
))

# ================================================================ 主题 2：最小表示法
SEC.append(INTRO(
    "最小表示法：双指针 O(n) 求环状序列的字典序最小循环同构",
    what=[P("将长度为 $n$ 的序列 $S[0..n-1]$ 首尾相接看作环，从任意位置 $p \\in [0, n-1]$ 出发绕环一圈得到的序列称为 $S$ 的一个<b>循环同构</b>（$S[p..n-1] + S[0..p-1]$）。最小表示法用两个候选起点指针 <code>i</code>、<code>j</code> 和公共前缀长度 <code>k</code>，在线性时间内定位字典序最小的起点 <code>min(i, j)</code>。")],
    can=[L([
        "<b>求最小/最大循环同构</b>：时间 $O(n)$、额外空间 $O(1)$（支持字符序列或任意整数序列）；",
        "<b>环状同构判定</b>：判断两个环状串 $A, B$ 是否循环同构，只需分别求最小表示再逐位比较，时间 $O(n)$，不依赖哈希且零冲突。",
    ])],
    frame=[
        C(r'''int i = 0, j = 1, k = 0;
while (i < n && j < n && k < n) {
    int a = s[(i + k) % n], b = s[(j + k) % n];
    if (a == b) { k++; continue; }
    if (a > b) i += k + 1;
    else       j += k + 1;
    if (i == j) j++;
    k = 0;
}
int start = min(i, j);''', "最小表示法核心双指针骨架（0-based）"),
        T(["变量", "含义与不变量"], [
            ["<code>i, j</code>", "当前仍在竞争的唯二候选起点（始终维持 <code>i != j</code>），所有小于 <code>min(i, j)</code> 且被跳过的起点都已证明不是最优"],
            ["<code>k</code>", "从 <code>i</code> 和 <code>j</code> 出发当前已经匹配成功的公共前缀长度，失配时重置为 0"],
            ["<code>min(i, j)</code>", "循环终止时，另一个指针已越过 <code>n-1</code>（或 <code>k == n</code> 出现整周期），较小者必为最小表示起点"],
        ]),
        DIAG("compare", cap="朴素 / 后缀数组 vs Manacher 与最小表示法复杂度对比",
             left=("常规做法", ["回文中心暴力扩展：最坏 O(n²)", "最小表示用后缀数组倍增：O(n log n) 且代码长", "环状同构用哈希+二分：O(n log n) 有哈希冲突风险"]),
             right=("本节线性算法", ["Manacher：利用最右盒对称性，严格 O(n)", "最小表示法：失配整段淘汰，严格 O(n) 且空间 O(1)", "零哈希冲突、常数极小、代码均不超过 15 行"])),
    ],
    cover="覆盖：循环同构定义 / 双指针框架 / 选型对比",
))

SEC.append(DERIVE(
    "最小表示法推导：为什么失配一次能跳过整段 k + 1 个起点",
    [P("问题：如果枚举所有 $n$ 个起点两两比较，每次比较最坏耗时 $O(n)$，总复杂度 $O(n^2)$。如何利用失配前已经比较过的 $k$ 个相等字符，一次性淘汰一批起点？")],
    [("① 失配整段淘汰定理",
      [P("假设从 <code>i</code> 与 <code>j</code> 出发，前 <code>k</code> 个元素完全相同，即对所有 $0 \\le t &lt; k$ 有 $S[(i+t)\\bmod n] = S[(j+t)\\bmod n]$，且在第 $k$ 位首次不等，不妨设 $S[(i+k)\\bmod n] &gt; S[(j+k)\\bmod n]$。任取偏移 $p \\in [0, k]$，比较以 $i+p$ 和 $j+p$ 为起点的循环串：它们的前 $k-p$ 位依然完全相同，而在第 $k-p$ 位上 $S[(i+k)\\bmod n] &gt; S[(j+k)\\bmod n]$。因此<b>所有 $i, i+1, \\dots, i+k$ 都严格劣于对应的 $j, j+1, \\dots, j+k$</b>，不可能成为最小表示起点，直接令 <code>i += k + 1</code>。")],
      [P("验证：对 <code>\"bcab\"</code>，<code>i=0(\"bcab\")</code> 与 <code>j=1(\"cabb\")</code> 在 <code>k=0</code> 失配且 <code>'b' &lt; 'c'</code>，直接淘汰 <code>j=1</code> 跳到 <code>j=2(\"abbc\")</code>；再比 <code>i=0</code> 与 <code>j=2</code>，<code>'b' &gt; 'a'</code> 淘汰 <code>i=0</code> 跳到 <code>i=1</code>；随后 <code>i=1</code> 败给 <code>j=2</code> 跳到 <code>i=2</code>，防重合令 <code>j=3</code>，最终确定起点 <code>2</code>。")]),
     ("② 终止正确性与 3n 次比较上界",
      [P("每次淘汰后若 <code>i == j</code> 则令 <code>j++</code>（两指针指向同一起点无比较意义，且该点作为两个相等候选保留一个即可）。循环在 <code>i &gt;= n</code>、<code>j &gt;= n</code> 或 <code>k == n</code> 时结束：若 <code>i</code> 或 <code>j</code> 越界，说明 $[0, n-1]$ 中除 <code>min(i, j)</code> 外每个起点都被某个更优起点淘汰，故 <code>min(i, j)</code> 必最优；若 <code>k == n</code>，说明两个不同起点对应的循环串完全一致（串存在真周期），此时所有剩余未淘汰起点等价，取 <code>min(i, j)</code> 仍是最优。")],
      [P("验证：定义势能 $\\Phi = i + j + k$。每次字符相等时 $k$ 加 1（$\\Phi$ 增 1）；每次失配时 $i+j$ 至少增加 $k+1$ 而 $k$ 归零（$\\Phi$ 净增至少 1，若触发 <code>i==j</code> 再增 1）。全程 $i, j \\le n$ 且 $k \\le n$，故 $\\Phi \\le 3n$，总迭代次数严格不超过 $3n = O(n)$。")])],
    [P("结论：最小表示法维护双指针 <code>i, j</code> 并在失配处直接跳 <code>k + 1</code> 格，以不超过 $3n$ 次比较在 $O(n)$ 时间内求出字典序最小的循环同构起点。")],
    cover="覆盖：整段淘汰证明 / 势能线性上界",
    think=[
        ("当输入序列所有元素全部相同时（如 n 个 5），最小表示法的 while 循环会死循环吗？为什么必须判断 k < n？",
         "结论：若不写 k < n 就会死循环 TLE，加上 k < n 后恰好跑 n 步安全退出。理由：全相同序列从任意起点 i, j 出发每一步都有 a == b，永远不会触发失配分支去推进 i 或 j；当 k 累加到 n 时已经完整比较了一圈，证明两个循环同构完全相等，此时必须靠 k < n 终止循环，再取 min(i, j) = 0 作为合法答案。常见错路：漏写 k < n 在全等数据上直接卡死。"),
    ],
))

SEC.append(WALK(
    "用法 · 最小表示法落地：线性求整数环序列的最小循环同构",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1368" target="_blank" rel="noopener">洛谷 P1368 【模板】最小表示法</a> <span class="badge diff">普及+/提高</span> —— 给定长为 $n$（$n \\le 3 \\times 10^5$）的环状整数序列 $a_0 \\dots a_{n-1}$，输出其字典序最小的循环同构序列。')],
    [("① 双指针跳段核心实现与流程",
      [C(r'''int i = 0, j = 1, k = 0;
while (i < n && j < n && k < n) {
    int x = a[(i + k) % n], y = a[(j + k) % n];
    if (x == y) k++;
    else {
        if (x > y) i += k + 1;
        else j += k + 1;
        if (i == j) j++;
        k = 0;
    }
}
int st = min(i, j);''', "最小表示法双指针核心"),
       DIAG("flow", cap="最小表示法双指针跳段执行流程", items=[
           "初始化 i = 0, j = 1, k = 0",
           {"q": "a[(i+k)%n] == a[(j+k)%n] ？", "yes": "k++，继续向后匹配", "no": "失配：大者跳过 k+1 格"},
           {"c": "if (i == j) j++; k = 0;", "t": "防止两指针重合，重置匹配长度"},
           {"q": "i < n && j < n && k < n ？", "yes": "继续循环", "no": "输出从 min(i, j) 开始的 n 个数"},
       ])],
      [P("注意本题元素是整数而非单个字符，直接用 <code>vector&lt;int&gt;</code> 存储并用 <code>(i + k) % n</code> 绕环，避免拼两倍数组浪费空间。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; i++) cin >> a[i];

    int i = 0, j = 1, k = 0;
    while (i < n && j < n && k < n) {
        int x = a[(i + k) % n], y = a[(j + k) % n];
        if (x == y) {
            k++;
        } else {
            if (x > y) i += k + 1;
            else j += k + 1;
            if (i == j) j++;
            k = 0;
        }
    }
    int st = min(i, j);
    for (int t = 0; t < n; t++) {
        if (t) cout << ' ';
        cout << a[(st + t) % n];
    }
    cout << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 $O(n)$，空间复杂度 $O(n)$；对样例 <code>10 9 8 7 6 5 4 3 2 1</code>（或含重复数环序列）直接定位最小值起点并在 $O(n)$ 内输出。")])],
    [P("竞赛用法：见到「环状串/项链/工艺品旋转字典序最小」「判断两环是否同构」直接套最小表示法；时间 $O(n)$，核心坑点是忘判 <code>i == j</code>、忘判 <code>k &lt; n</code> 以及把整数序列误当字符读入。")],
    cover="覆盖：最小表示法 / 洛谷 P1368",
    tags=["模型：最小循环同构", "O(n)", "坑：i==j 与 k<n"],
    think=[
        ("如果题目改求「字典序最大的循环同构」，或者在有多个相同最小表示时要求「起始下标最小」，代码分别需要怎么改？",
         "结论：求最大表示只需把 if (x > y) 改成 if (x < y)（淘汰更小的起点）；而原算法返回的 min(i, j) 本身就保证是起始下标最小的最小表示起点，无需额外修改。理由：被跳过的起点要么严格劣于某个候选起点，要么只在 i==j 时把较大的那一份加 1 保留较小下标，因此若最小循环同构重复出现，最先出现的那一个起点永远不会被严格淘汰，循环终止时必留在 min(i, j)。常见错路：在 i==j 时误把小指针加 1，导致破坏下标最小性。"),
    ],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（Manacher 数组未开 2 倍）：</b>原串长 $n$ 插完 <code>#</code> 后长度是 $2n+1$，加上两端哨兵至少需 $2n+3$；P3805 中 $n = 1.1 \\times 10^7$，<code>t</code> 与 <code>d</code> 必须开到 $2.2 \\times 10^7 + 5$。",
    "<b>错 2（Manacher 漏写 min 或边界闭开混淆）：</b>若 <code>r</code> 存开右边界 <code>mid + d[mid]</code>，则条件是 <code>i &lt; r</code>、下界是 <code>min(d[2*mid-i], r - i)</code>；若 <code>r</code> 存闭右边界 <code>mid + d[mid] - 1</code>，对应要改成 <code>r - i + 1</code>，两者混写会直接 WA。",
    "<b>错 3（最小表示法漏判 k &lt; n 或 i == j）：</b>漏判 <code>k &lt; n</code> 在全相同序列上必 TLE；漏判 <code>if (i == j) j++;</code> 会让两指针重叠后一直相等直到 <code>k == n</code>，提前停在非最优起点。",
    "<b>错 4（用 Manacher 误算「本质不同」回文串数）：</b>$\\sum \\lfloor d[i]/2 \\rfloor$ 统计的是按位置区分的全部回文子串数（同一串在不同位置会重复计入）；若题目问去重后的本质不同回文串数，需用回文自动机（PAM）。",
]))

SEC.append(REPRO(
    "合上页面，分别用 10 分钟独立默写 Manacher（含 '^' 与 '$' 哨兵）和最小表示法双指针模板，写一份 $O(n^2)$ 暴力程序在随机小串（字符集仅 {'a', 'b'}、长度 1..15）上对拍 5000 组。",
    "刻意去掉最小表示法里的 if (i == j) j++; 或去掉 Manacher 里的 min(..., r - i)，观察对拍器在几组内抓出的最小反例。",
))

M = MATH("数学补给：势能分析与千万级内存估算", [
    P("<b>1. Manacher 严格比较次数上界：</b>设新串有效长度 $m = 2n + 1$。每轮 <code>for</code> 的 <code>while</code> 循环包含若干次「成功匹配」和恰好 1 次「失败匹配」。令势能函数 $\\Phi = r$（开右边界），初始 $\\Phi = 0$，终态 $\\Phi \\le m + 1$。每次成功匹配都必然使 <code>i + d[i]</code> 超越当前 <code>r</code> 从而让 $\\Phi$ 至少增加 1，因此成功匹配总次数 $\\le m + 1$，加上 $m$ 次失败匹配，总字符比较次数 $\\le 2m + 1 = 4n + 3$。"),
    P("<b>2. 最小表示法严格比较次数上界：</b>令势能函数 $\\Phi = i + j + k$，初始 $\\Phi = 1$，循环内恒有 $i, j &lt; n$、$k &lt; n$，结束前 $\\Phi \\le 3n$。分支一（字符相等）使 $k \\leftarrow k+1$，$\\Delta \\Phi = +1$；分支二（字符失配）使 $i+j$ 增加 $k+1$（若重合再加 1）且 $k$ 归零，$\\Delta \\Phi \\ge +1$。因此循环体总执行次数严格 $\\le 3n$。"),
    P("<b>3. 千万级内存估算（P3805）：</b>当 $n = 1.1 \\times 10^7$ 时，<code>char s[1.1e7]</code> 占 11 MB，<code>char t[2.2e7]</code> 占 22 MB，<code>int d[2.2e7]</code> 占 88 MB，总计约 121 MB；切忌将 <code>d</code> 误开成 <code>long long</code>（会额外涨到 176 MB 甚至触发紧张空间的 MLE）。"),
])

CHECK = [
    "能说清 Manacher 插入 '#' 与互异哨兵 '^'/'$' 的各自作用，以及原串回文长度为何恒等于 d[i] - 1。",
    "能独立画出最右回文盒 [l, r] 与对称点 j = 2*mid - i，并证明 d[i] >= min(d[j], r - i) 及整体 O(n) 复杂度。",
    "能独立证明最小表示法失配时 [i, i+k] 整段皆非最优，并默写出不遗漏 i == j 与 k < n 的 O(n) 双指针代码。",
]

CH1 = CH(
    "[国家集训队] 拉拉队排练", "P1659", "提高+/省选-", "https://www.luogu.com.cn/problem/P1659",
    [P("给定长度为 $n$（$1 \\le n \\le 10^6$）的小写字母串与正整数 $k$（$1 \\le k \\le 10^{12}$）。将串中所有<b>奇数长度</b>的回文子串按长度从大到小排序，求前 $k$ 个长度的乘积对 <code>19930726</code> 取模的结果；若奇数回文子串总数不足 $k$ 个，输出 <code>-1</code>。")],
    sample="输入：\n5 3\nababa\n\n输出：\n45",
    hint=[
        "只统计奇数长度回文串，因此在预处理串 t 中只需关注落在原字符位置的偶数下标中心 i = 2, 4, ..., 2n。",
        "以某中心为极长半径得到奇数长度 L = d[i] - 1 时，它同时贡献长度为 L, L-2, ..., 1 的各一个奇回文串——不需要逐一加桶，只需记 cnt[L]++ 再从大到小做后缀累加！",
    ],
    idea=[
        "用 Manacher 在 $O(n)$ 求出所有中心半径 <code>d[i]</code>，对所有原字符位置（偶数下标 <code>i = 2, 4, ..., 2n</code>），其极长奇回文长度为 <code>L = d[i] - 1</code>，令 <code>cnt[L]++</code>。",
        "将奇数长度 <code>len</code> 从不大于 $n$ 的最大奇数每次减 2 倒序枚举到 1，维护累计个数 <code>sum += cnt[len]</code>：因为每个极长奇回文 $\\ge len$ 的中心恰好贡献 1 个长度为 <code>len</code> 的奇回文。",
        "每步取出 <code>take = min(k, sum)</code> 个，用快速幂将 <code>len^take mod 19930726</code> 乘入答案并令 <code>k -= take</code>；总时间 $O(n \\log k)$（实际仅取用到 $k=0$，极快）。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 19930726;

long long qpow(long long a, long long b) {
    long long res = 1;
    a %= MOD;
    while (b > 0) {
        if (b & 1) res = res * a % MOD;
        a = a * a % MOD;
        b >>= 1;
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long k;
    string s;
    cin >> n >> k >> s;

    int m = 2 * n + 1;
    string t(m + 2, '#');
    t[0] = '^';
    for (int i = 0; i < n; i++) t[2 * i + 2] = s[i];
    t[m + 1] = '$';

    vector<int> d(m + 2, 0);
    int mid = 0, r = 0;
    for (int i = 1; i <= m; i++) {
        d[i] = (i < r) ? min(d[2 * mid - i], r - i) : 1;
        while (t[i - d[i]] == t[i + d[i]]) d[i]++;
        if (i + d[i] > r) { mid = i; r = i + d[i]; }
    }

    vector<long long> cnt(n + 2, 0);
    for (int i = 2; i <= 2 * n; i += 2) {
        cnt[d[i] - 1]++;
    }

    long long ans = 1, sum = 0;
    for (int len = (n % 2 ? n : n - 1); len >= 1 && k > 0; len -= 2) {
        sum += cnt[len];
        long long take = min(k, sum);
        if (take > 0) {
            ans = ans * qpow(len, take) % MOD;
            k -= take;
        }
    }
    cout << (k > 0 ? -1 : ans) << '\n';
    return 0;
}''',
    explain=[
        ("for (int i = 2; i <= 2 * n; i += 2) cnt[d[i] - 1]++;", "仅遍历原字符中心，排除偶数长度回文串，记录各极长奇回文频次"),
        ("sum += cnt[len]; take = min(k, sum);", "极长奇回文 >= len 的中心必包含一个长为 len 的奇回文，倒序后缀累加 O(1) 得该长度总数"),
        ("ans = ans * qpow(len, take) % MOD;", "k 可达 10^12，必须用快速幂一次乘上 len^take"),
    ],
    pitfalls=[
        "k 高达 10^12，读入和 sum、take 都必须用 long long，不能逐个相乘。",
        "题目只统计奇数长度回文串，不可把 '#' 中心对应的偶回文也加进 cnt。",
    ],
)

CH2 = CH(
    "[国家集训队] 最长双回文串", "P4555", "提高+/省选-", "https://www.luogu.com.cn/problem/P4555",
    [P("给定只含小写字母的字符串 $S$（$2 \\le |S| \\le 10^5$），求 $S$ 中最长的形如 $XY$ 的子串长度，其中 $X$ 与 $Y$ 均为<b>非空</b>回文串。")],
    sample="输入：\nbaacaabbacabb\n\n输出：\n12",
    hint=[
        "在 Manacher 预处理串中，两个相邻非空子串 X 与 Y 的分界线恰好对应某一个内部 '#' 位置 p（p = 3, 5, ..., 2n-1）。",
        "若维护 ll[p] 为以 '#' 位置 p 为右端点的最长回文原长，rr[p] 为以 p 为左端点的最长回文原长，如何由极长回文递推补全被包含在内的较短回文？",
    ],
    idea=[
        "先跑 Manacher 求出每个中心 <code>i</code> 的极长回文半径 <code>d[i]</code>。它在新串中左端 <code>#</code> 在 <code>L = i - d[i] + 1</code>，右端 <code>#</code> 在 <code>R = i + d[i] - 1</code>，原串长度为 <code>d[i] - 1</code>，先用它更新 <code>ll[R]</code> 和 <code>rr[L]</code>。",
        "一个以 <code>p</code> 为右端 <code>#</code>、长度为 <code>ll[p]</code> 的回文，左右各剥掉 1 个原字符后，变为以 <code>p - 2</code> 为右端 <code>#</code>、长度为 <code>ll[p] - 2</code> 的回文！因此从右向左每隔 2 格递推 <code>ll[p - 2] = max(ll[p - 2], ll[p] - 2)</code>，同理从左向右递推 <code>rr[p + 2] = max(rr[p + 2], rr[p] - 2)</code>，即可覆盖所有非极长回文。",
        "枚举所有内部 <code>#</code> 分界点 <code>p = 3, 5, ..., 2n - 1</code>，取 <code>ll[p] + rr[p]</code> 的最大值即为答案（内部 <code>#</code> 保证左右两段都非空）。总时间 $O(n)$。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    int n = (int)s.size();
    int m = 2 * n + 1;
    string t(m + 2, '#');
    t[0] = '^';
    for (int i = 0; i < n; i++) t[2 * i + 2] = s[i];
    t[m + 1] = '$';

    vector<int> d(m + 2, 0), ll(m + 2, 0), rr(m + 2, 0);
    int mid = 0, r = 0;
    for (int i = 1; i <= m; i++) {
        d[i] = (i < r) ? min(d[2 * mid - i], r - i) : 1;
        while (t[i - d[i]] == t[i + d[i]]) d[i]++;
        if (i + d[i] > r) { mid = i; r = i + d[i]; }
        int len = d[i] - 1;
        int L = i - d[i] + 1, R = i + d[i] - 1;
        ll[R] = max(ll[R], len);
        rr[L] = max(rr[L], len);
    }

    for (int p = m; p >= 3; p -= 2) ll[p - 2] = max(ll[p - 2], ll[p] - 2);
    for (int p = 1; p <= m - 2; p += 2) rr[p + 2] = max(rr[p + 2], rr[p] - 2);

    int ans = 0;
    for (int p = 3; p <= m - 2; p += 2) {
        if (ll[p] > 0 && rr[p] > 0) ans = max(ans, ll[p] + rr[p]);
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("ll[R] = max(ll[R], len); rr[L] = max(rr[L], len);", "极长回文两端必落在奇数下标 '#' 上，先登记极长回文的左右边界贡献"),
        ("ll[p - 2] = max(ll[p - 2], ll[p] - 2);", "回文左右各收缩 1 个原字符时，右端 '#' 左移 2 格且原长减 2，线性补全所有非极长回文"),
        ("for (int p = 3; p <= m - 2; p += 2)", "只枚举内部 '#' 分界点，排除首端 p=1 与末端 p=m，确保 X、Y 均非空"),
    ],
    pitfalls=[
        "分界点若枚举到 p=1 或 p=m，会把空串算成一段，导致整串本身是回文时误把单回文当双回文。",
        "递推步长必须是 2（只走在 '#' 位置上）且长度每次减 2（而非减 1），因为回文左右两端必须同时剥离一个字符。",
    ],
)

LESSONS = [LESSON(
    33, "Manacher 与最小表示法",
    "用最右回文盒与双指针失配跳段，把最长回文子串与最小循环同构统一压到严格 O(n)。",
    70, ["Manacher", "最长回文子串", "最小表示法"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · Manacher 算法", "OI Wiki · 最小表示法", "《算法竞赛进阶指南》字符串章节"],
)]
