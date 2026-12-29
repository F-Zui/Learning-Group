# -*- coding: utf-8 -*-
"""第 32 节 · KMP 与字符串匹配"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

SEC.append(P("在长串 s1 里找模式串 s2 的所有出现位置，暴力做法最坏 O(|s1|·|s2|)——两个 10<sup>6</sup> 的全 <code>a</code> 串要 10<sup>12</sup> 次比较，必然超时。"
             "本节按三个主题展开：先约定 <b>1 基下标与 fail 数组</b>（border 递推），再完成 <b>KMP 线性匹配与最小周期</b>，最后学它的兄弟 <b>Z 函数</b>（以位置为轴求后缀 LCP）。"))

SEC.append(Q("失配时不需要把 s2 挪一格重来：已经匹配上的那一段，既等于 s2 的前一段，也等于 s1 的末尾，"
             "所以只要知道“s2 的这段前缀里，最长的、同时也是后缀的前缀有多长”——这个长度就是 fail。"))

SEC.append(T(["任务", "做法", "复杂度", "关键代码"], [
    ["s2 是否出现在 s1（暴力）", "每个起点逐字符比", "O(|s1|·|s2|)", "双层 for"],
    ["s2 在 s1 的所有位置", "KMP", "O(|s1|+|s2|)", "i 不回退，j = f[j]"],
    ["每个前缀的最长 border", "对自己做一次 KMP", "O(|s2|)", "f[i] = j"],
    ["最短循环节", "n − f[n]", "O(n)", "一行减法"],
    ["所有 border", "沿 f 链跳", "O(链长)", "j = f[j]"],
    ["每个后缀与前缀的 LCP", "Z 函数", "O(n)", "盒子 [l, r]"],
]))

# ================================================================ 主题一：1 基下标与 fail 数组
SEC.append(INTRO(
    "1 基字符串与 fail 数组：把“前缀长度”和“下标”对齐",
    what=[
        P("把第一个字符放在 <code>s[1]</code>、空置 <code>s[0]</code>，下标 <code>i</code> 就天然等于“前 i 个字符”的长度，彻底免去到处 ±1 换算。"
          "<code>f[i]</code> 定义为 <code>s[1..i]</code> 的<b>最长 border 长度</b>——border 指不是自身、但同时是前缀与后缀的子串。"),
    ],
    can=[
        L([
            "O(m) 递推求出模式串每个前缀的最长 border（<code>f[1..m]</code>）；",
            "为 KMP 失配跳转、最小周期 <code>n - f[n]</code>、全部 border 链与 fail 树提供基础数组。",
        ]),
    ],
    frame=[
        T(["写法 / 变量", "含义与硬性约定"], [
            ["cin &gt;&gt; (s + 1);", "读进 1 基位置；括号不能省（否则解析成 <code>(cin &gt;&gt; s) + 1</code>）。"],
            ["strlen(s + 1)", "取 1 基串长；数组放全局（不占栈）且至少开 <code>maxlen + 2</code>（留 s[0] 和 '\\0'）。"],
            ["f[1] = 0", "单字符没有非本身的 border，这是递推起点也是回退终点。"],
            ["j 跨轮保留", "写在 <code>for (int i = 2, j = 0; ...)</code> 初始化处：进第 i 轮时 <code>j = f[i-1]</code>，写在循环体内会每轮清零！"],
        ]),
        C(r'''const int MAXN = 1000005;
char s[MAXN];
int f[MAXN];

void buildFail(const char* s, int m) {
    f[1] = 0;
    for (int i = 2, j = 0; i <= m; ++i) {
        while (j && s[i] != s[j + 1]) j = f[j];
        if (s[i] == s[j + 1]) ++j;
        f[i] = j;
    }
}''', "1 基 fail 递推最小框架"),
        DIAG("array", cap="s = aabaaab 的 f[1..7]：最后那一项 3 就是最长 border",
             cells=["0", "1", "0", "1", "2", "2", "3"], idx=False, hl=[6], marks={6: "f[7]"},
             note="从左到右是 f[1]…f[7]。f[7] = 3 表示 s[1..3] = aab 同时等于 s[5..7] = aab，失配时能直接复用的长度上限就是它。"),
    ],
    cover="覆盖：1 基下标 / border 定义 / fail 递推框架",
))

SEC.append(DERIVE(
    "失配后为什么只沿 border 链跳 f[j]，且总代价只有 O(m)",
    [P("已知第 i−1 轮结束后 <code>j = f[i-1]</code>，即 <code>s[1..j] = s[i-j..i-1]</code>。"
       "当 <code>s[i] != s[j+1]</code> 时，为什么不用逐格退回、只跳 <code>j = f[j]</code> 就既不漏候选又不超时？")],
    [
        ("候选必然落在 border 链 j, f[j], f[f[j]], …, 0 上",
         [P("设 <code>f[i] = k</code>。去掉末位得 <code>s[1..k-1] = s[i-k+1..i-1]</code>，这是 <code>s[1..i-1]</code> 的 border，所以必有 <code>k ≤ f[i-1] + 1</code>。"
            "若 <code>s[i] != s[j+1]</code>，则 <code>k - 1</code> 还是 <code>s[1..j]</code> 的 border，即 <code>k - 1 ≤ f[j]</code>。"),
          P("因此 <code>while (j &amp;&amp; s[i] != s[j+1]) j = f[j];</code> 精确按从大到小枚举全部合法候选，不会漏掉任何解。")],
         [P("以 <code>aabaaab</code> 第 6 轮为例：j 从 2 跳到 <code>f[2] = 1</code>（不是 <code>--j</code>），再比 <code>s[6] == s[2]</code> 成立得 <code>f[6] = 2</code>。")]),
        ("势能分析：j 每轮最多 +1，总回退次数 ≤ m",
         [P("每轮 <code>++j</code> 至多执行一次，总增量 ≤ m；而 <code>j ≥ 0</code> 且每次 <code>j = f[j]</code> 都让 j 严格变小，故 <code>while</code> 的总减少量不可能超过总增量。")],
         [P("因此整段 <code>buildFail</code> 均摊 O(m)；若把 <code>j = f[j]</code> 改成 <code>--j</code>，则破坏线性保证，退化回 O(m²)。")]),
    ],
    [P("<b>fail 递推只需五行：失配沿 border 链跳 j = f[j]，匹配则 ++j，势能分析保证整体 O(m)</b>。")],
    cover="覆盖：border 链正确性 / 势能分析 O(m)",
    think=[
        ("f 数组只存了“最长 border”。如果要 O(1) 回答“某个前缀的全部 border”，需要额外存什么？"
         "总空间是多少？",
         "不用存。<b>f 本身已经把全部 border 编码成了一条链</b>："
         "前缀 i 的所有 border 长度就是 f[i]、f[f[i]]、f[f[f[i]]]……直到 0。"
         "但“O(1) 回答全部”做不到——答案本身可能有 i−1 个（s = a<sup>n</sup> 时链长 n−1），"
         "输出就至少要 Ω(n)。能 O(1) 的是“链上下一个是谁”（一次查表），走完整条链要 O(链长)；"
         "若只问<b>个数或总和</b>，可以 O(n) 预处理 <code>cnt[i] = cnt[f[i]] + 1</code>，"
         "此后 O(1)；若要在 O(log n) 内跳到“链上第一个 ≤ k 的位置”，就得存倍增表 f[i][t]，"
         "空间 O(n log n)。常见错路是以为 f[i] 是“第二长 border”（第二长是 f[f[i]]），"
         "或者想给每个前缀存一份 border 列表，那是 O(n²) 空间，10<sup>6</sup> 直接开不出来。"),
        ("怎么用 KMP 求“每个前缀在 s 中作为子串出现了多少次”？提示：建 fail 树，"
         "从长到短把计数累加到 f[i] 上。",
         "建 fail 树：把每个 i ≥ 2 的父亲设为 f[i]，根是 0。"
         "先给每个点置 <code>cnt[i] = 1</code>（前缀 s[1..i] 自己至少出现一次，就在位置 1），"
         "然后<b>按 i 从 n 到 1 倒序</b>执行 <code>cnt[f[i]] += cnt[i]</code>，"
         "最后 cnt[i] 就是 s[1..i] 在 s 中作为子串的出现次数（含重叠）。为什么对："
         "某次出现让匹配长度到了 j，沿 fail 链往上跳，j 一定会经过 i 的某个祖先，"
         "倒序累加相当于把这个计数沿链推给所有祖先；而每个点只把自己的值推给父亲一次，"
         "总代价 O(n)。常见错路是正序累加（从 1 到 n），父节点还没攒齐就往上推，结果系统偏小；"
         "另一条是忘了初值 1，只把“子串匹配”的位置算进去，漏掉前缀本身；"
         "还有人把它建在 <code>s + '#' + s</code> 上，跨界的匹配被算进来，计数直接翻倍。"),
    ],
))

SEC.append(WALK(
    "用法 · fail 递推的手算：失配为什么只跳到 f[j]",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4824" target="_blank" rel="noopener">洛谷 P4824 Censoring S</a> <span class="badge diff">提高+/省选-</span> —— '
       '在长串 S（|S| ≤ 10<sup>6</sup>）中反复删除首次出现的模式串 T，先对 T 建 fail 再配栈保存已保留字符即可 O(|S|+|T|) 解决（完整版见节末挑战 2）。'
       '本卡用 <code>aabaaab</code> 手算并落地 <code>buildFail</code>。'),
     C("输入：aabaaab\n输出：0 1 0 1 2 2 3", "样例")],
    [
        ("① 三行核心递推与 aabaaab 手算轨迹",
         [C(r'''while (j && s[i] != s[j + 1]) j = f[j];   // 情况 2：沿 border 链退
if (s[i] == s[j + 1]) ++j;                // 情况 1：延长 1 位
f[i] = j;                                 // 情况 3 出口：退到 0 仍不等则 f[i]=0''', "三行核心"),
          T(["i", "s[1..i]", "这一轮发生了什么", "f[i]"], [
              ["1", "a", "起点", "0"],
              ["2", "aa", "j=0，s[2]=s[1] → j=1", "1"],
              ["3", "aab", "j=1，s[3]≠s[2] → j=f[1]=0；s[3]≠s[1]", "0"],
              ["4", "aaba", "j=0，s[4]=s[1] → j=1", "1"],
              ["5", "aabaa", "j=1，s[5]=s[2] → j=2", "2"],
              ["6", "aabaaa", "j=2，s[6]≠s[3] → j=f[2]=1；s[6]=s[2] → j=2", "2"],
              ["7", "aabaaab", "j=2，s[7]=s[3] → j=3", "3"],
          ])],
         [P("第 6 轮最关键：<code>j</code> 从 2 跳到 <code>f[2] = 1</code>，而不是减一；每轮结束时的 <code>j</code> 直接留给下一轮作为起点。")]),
        ("② 完整程序与流程图",
         [DIAG("flow", cap="fail 递推的三步：先沿链跳，再尝试延长，最后记账", items=[
             "进入第 i 轮：j = f[i−1]，并且 s[1..j] 已经等于 s[i−j..i−1]",
             {"q": "j > 0 且 s[i] != s[j+1] ？",
              "yes": "j = f[j]：沿着 border 链跳到次长候选，一直跳到 j = 0",
              "no": "两段已经对齐，跳出去试 s[j+1]"},
             {"q": "s[i] == s[j+1] ？", "yes": "++j：border 延长一位", "no": "j 保持 0：这一轮没有非空 border"},
             {"c": "f[i] = j;", "t": "记下来，它就是下一轮的起点——所以 j 必须写在 for 的初始化里，不能每轮归零"},
             "i 走到 m 结束。aabaaab 走完得到 f[1..7] = 0 1 0 1 2 2 3",
         ]),
          C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
char s[MAXN];
int f[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> (s + 1);                    // 1 基：s[1] 是第一个字符
    int m = strlen(s + 1);

    f[1] = 0;
    for (int i = 2, j = 0; i <= m; ++i) {
        while (j && s[i] != s[j + 1]) j = f[j];
        if (s[i] == s[j + 1]) ++j;
        f[i] = j;
    }

    for (int i = 1; i <= m; ++i) {
        cout << f[i];
        cout << (i == m ? "\n" : " ");
    }
    return 0;
}''', "完整代码：求 fail 数组")],
         [P("多测题不必 <code>memset</code> 整个 <code>f</code>：i 从 1 到 m 会逐格覆盖；数组放全局防 1 MB 局部变量爆栈。")]),
    ],
    [P("题型特征：凡是涉及前缀 border、失配跳转、fail 树、周期的问题，第一步都是这五行递推。"),
     P("复杂度：O(m) 时间、O(m) 空间。"),
     P("常见坑：j 写在循环体内导致 f 全 0；0/1 基混用差一位；失配写成 <code>--j</code> 退化 O(m²)。")],
    cover="覆盖：洛谷 P4824 / fail 递推手算与实现",
    tags=["模型：border 链", "O(m)", "坑：j 必须写在 for 初始化里"],
))

# ================================================================ 主题二：KMP 匹配与周期
SEC.append(INTRO(
    "KMP 线性匹配与最小周期：fail 数组的两大主战场",
    what=[
        P("拿到模式串 <code>s2</code> 的 <code>f</code> 数组后，既可以用它驱动主串 <code>s1</code> 做 O(n+m) 单向扫描匹配，"
          "也可以直接用 <code>n - f[n]</code> 一步算出字符串的最小周期。"),
    ],
    can=[
        L([
            "<b>KMP 匹配</b>：主串指针 <code>i</code> 只增不减，流式扫一遍 O(|s1| + |s2|) 找出全部（含重叠）出现位置；",
            "<b>最小周期</b>：<code>p = n - f[n]</code> O(1) 得出；整除 <code>n % p == 0</code> 时为完整循环节，否则为不完整周期；",
            "<b>全部 border</b>：从 <code>k = f[n]</code> 起沿 <code>k = f[k]</code> 跳到 0 即可按从长到短枚举。",
        ]),
    ],
    frame=[
        C(r'''// ① KMP 匹配主循环（与 buildFail 同构）
for (int i = 1, j = 0; i <= n; ++i) {
    while (j && s1[i] != s2[j + 1]) j = f[j];
    if (s1[i] == s2[j + 1]) ++j;
    if (j == m) { /* 起点 i - m + 1 */ j = f[j]; }  // ★ 退到 f[m]，不写 0
}
// ② 最小周期与全部 border
int p = n - f[n];                                    // 最小周期
for (int k = f[n]; k > 0; k = f[k]) { /* border k */ }''', "KMP 匹配与周期骨架"),
        DIAG("matrix", cap="s1 = ABABABC 里找 s2 = ABA：位置 1 命中后靠 f[3] = 1 直接滑到位置 3",
             rows=[["A", "B", "A", "B", "A", "B", "C"], ["A", "B", "A"], ["A", "B", "A"]],
             offset=[0, 0, 2],
             note="位置 1 命中后写 j = f[3] = 1（不是 0），已经对上的那个 A 直接当作下一次的开头，于是位置 3 也立刻命中。"),
    ],
    cover="覆盖：KMP 匹配 / 重叠处理 / 最小周期 n-f[n]",
))

SEC.append(DERIVE(
    "i 为什么永不回退，以及周期为什么等于 n − f[n]",
    [P("匹配阶段如果每次失配都把主串指针 <code>i</code> 退回起点，或者命中后把 <code>j</code> 清零，要么超时要么漏掉重叠出现；"
       "另一边，为什么 <code>n - f[n]</code> 恰好是最小周期？")],
    [
        ("匹配与建 fail 同构：i 不回退，命中退到 j = f[j]",
         [P("当前 <code>s1[i-j..i-1] = s2[1..j]</code>，失配时沿 <code>j = f[j]</code> 找下一个能自动对齐的前缀，<code>i</code> 留在原地即可；"
            "完整匹配 <code>j == m</code> 时把 <code>j</code> 退到 <code>f[m]</code>，既保留重叠开头（如 <code>aaa</code> 找 <code>aa</code> 得位置 1、2），又防止下轮越界读 <code>s2[m+1]</code>。")],
         [P("势能同前：i 走 n 步，j 总增量 ≤ n，<code>while</code> 总次数 ≤ n，总时间 O(n + m) 且无需预处理 s1。")]),
        ("周期与 border 一一对应：p 是周期 ⟺ n − p 是 border",
         [P("周期定义 <code>s[i] = s[i+p]</code>（∀i+p ≤ n）等价于 <code>s[1..n-p] = s[p+1..n]</code>——正是长度为 <code>n - p</code> 的 border。"
            "要让周期 <code>p</code> 最小，就让 border 最长，即 <code>p = n - f[n]</code>。")],
         [P("注意区分：问“周期长度”（允许末段截断，如 <code>abababa</code> 的 p=2）直接答 <code>n - f[n]</code>；问“完整循环节块数”才额外判 <code>n % p == 0</code>。")]),
    ],
    [P("<b>KMP 靠 j = f[j] 同时守住 O(n+m) 复杂度与重叠匹配；周期与 border 互补给出最小周期 = n − f[n]</b>。")],
    cover="覆盖：KMP 线性匹配 / 周期与 border 对应",
    think=[
        ("求 s 的所有循环节长度。为什么它们一定是 n − f[n] 的倍数？给出证明或反例。",
         "这句话在一般意义下<b>不成立</b>，只在“q 整除 n”时成立。反例："
         "s = <code>abcdabcdabcd</code>（n = 12，f[12] = 8，p = 4），"
         "q = 9 也是周期——因为周期 9 只要求 s[1..3] = s[10..12]，"
         "而 <code>abc</code> 确实等于 <code>abc</code>；可 9 不是 4 的倍数。"
         "更小的反例是 s = <code>aabaa</code>：p = 5 − 2 = 3，q = 4 也是周期（只需 s[1] = s[5]，"
         "都是 a），4 不是 3 的倍数。证明（限 q | n）：q 是周期且 q 整除 n、q &lt; n 时 q ≤ n/2，"
         "又 p ≤ q，于是 <code>p + q − gcd(p,q) ≤ p + q − 1 ≤ n − 1 &lt; n</code>，"
         "由 Fine–Wilf 知 gcd(p,q) 也是周期；而 p 是最小周期，只能 gcd(p,q) = p，即 p | q。"
         "所以完整循环节的长度集合（n 的因数里那些是周期的）必定是 p 的倍数；"
         "不完整的“周期”则不受此限。常见错路是把周期和循环节混为一谈，"
         "然后拿 q = n−1 之类的数据验证，发现结论崩了却以为是自己算错。"),
    ],
))

SEC.append(WALK(
    "在长串里找出模式串的所有位置",
    [P('例题 · 【模板】KMP · <a href="https://www.luogu.com.cn/problem/P3375" target="_blank" rel="noopener">洛谷 P3375</a> <span class="badge diff">普及/提高-</span> —— '
       '给两个只含大写字母的串 s1、s2（长度均 ≤ 10<sup>6</sup>），先每行输出 s2 在 s1 中所有 1 基出现位置，最后一行空格输出 s2 每个前缀的最长 border 长度。'),
     C("输入：\nABABABC\nABA\n输出：\n1\n3\n0 0 1", "样例")],
    [
        ("① 1 基读入并预处理 s2 的 fail 数组",
         [C(r'''cin >> (s1 + 1) >> (s2 + 1);   // 1 基下标
int n = strlen(s1 + 1), m = strlen(s2 + 1);

f[1] = 0;
for (int i = 2, j = 0; i <= m; ++i) {
    while (j && s2[i] != s2[j + 1]) j = f[j];
    if (s2[i] == s2[j + 1]) ++j;
    f[i] = j;
}''', "读入与预处理")],
         [P("数组必须开 <code>1000005</code>（≥ maxlen + 2）放全局；注意比的是 <code>s2[j + 1]</code>，j 跨轮保留。")]),
        ("② 单向扫描 s1 匹配，命中后 j = f[j]",
         [C(r'''for (int i = 1, j = 0; i <= n; ++i) {
    while (j && s1[i] != s2[j + 1]) j = f[j];
    if (s1[i] == s2[j + 1]) ++j;
    if (j == m) {
        cout << i - m + 1 << "\n";
        j = f[j];                      // ★ 允许重叠，不能写 j = 0
    }
}''', "匹配主循环"),
          DIAG("flow", cap="KMP 匹配：i 一路向前，j 只沿 fail 链往回缩", items=[
              "i = 1, j = 0；j 是「已经匹配上的长度」，所以下一个要比的是 s2[j+1]",
              {"q": "j > 0 且 s1[i] != s2[j+1] ？",
               "yes": "j = f[j]：把已匹配长度缩到次长 border，i 原地不动", "no": "接着比这一位"},
              {"q": "s1[i] == s2[j+1] ？", "yes": "++j", "no": "j 不变（已经退到 0 的时候就还是 0）"},
              {"q": "j == m ？", "yes": "输出 i − m + 1；然后 j = f[j]（★ 不是 0，否则漏掉重叠的出现）", "no": "i 加一，下一轮"},
          ])],
         [P("1 基下出现起点是 <code>i - m + 1</code>；与预处理阶段相比，这两行核心代码一字不差。")]),
        ("③ 完整程序（含输出 f[1..m] 格式）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
char s1[MAXN], s2[MAXN];
int f[MAXN];                       // f[i]：s2 前 i 个字符的最长 border 长度

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> (s1 + 1) >> (s2 + 1);   // 1 基下标
    int n = strlen(s1 + 1), m = strlen(s2 + 1);

    // ① 预处理：s2 匹配自己，求出 f[1..m]
    f[1] = 0;                                  // 单字符没有非本身的 border
    for (int i = 2, j = 0; i <= m; ++i) {
        while (j && s2[i] != s2[j + 1]) j = f[j];   // 失配：沿 border 链后退
        if (s2[i] == s2[j + 1]) ++j;                // 对上了：border 延长 1
        f[i] = j;
    }

    // ② 匹配：i 扫 s1，j 记录已匹配长度
    for (int i = 1, j = 0; i <= n; ++i) {
        while (j && s1[i] != s2[j + 1]) j = f[j];
        if (s1[i] == s2[j + 1]) ++j;
        if (j == m) {                          // 出现一次
            cout << i - m + 1 << "\n";
            j = f[j];                          // 允许重叠，退到最长 border 继续
        }
    }

    // ③ 输出 f[1..m]，空格分隔，最后一个后换行
    for (int i = 1; i <= m; ++i) {
        cout << f[i];
        cout << (i == m ? "\n" : " ");
    }
    return 0;
}''', "完整代码：洛谷 P3375")],
         [P("时间 O(|s1| + |s2|)，三数组总计约 6 MB；注意 P3375 要求出现位置每行一个，末行空格输出 fail 数组。")]),
    ],
    [P("题型特征：看到“模式串所有出现位置”“最小循环节 / 周期”“所有 border”“前缀出现次数”，第一反应就是 fail 数组。"),
     P("复杂度：O(|s1| + |s2|) 时间、O(|s1| + |s2|) 空间。"),
     L(["1 基下标数组开 maxlen + 2，读入写 <code>cin &gt;&gt; (s + 1)</code>。",
        "失配与命中后一律写 <code>j = f[j]</code>，禁止 <code>--j</code> 或 <code>j = 0</code>。",
        "0 基与 1 基两套 fail 定义差一位，切忌混用。"])],
    cover="覆盖：洛谷 P3375 / KMP 匹配与 border",
    tags=["模型：KMP / border 链", "O(|s1| + |s2|)", "坑：j 必须写在 for 初始化里", "坑：命中后 j = f[j]"],
    think=[
        ("给一个串 s，最少补几个字符能让它变成“某个串重复至少两次”？先用 n − f[n]，"
         "再想整除条件该怎么接。",
         "p = n − f[n]。然后分两种：<b>n % p == 0</b> 时 s 已经是 p 的整数次重复——块数 n/p ≥ 2 答"
         "案就是 0，块数 = 1（即 p = n，s 没有 border）就得再补 n 个字符，把它复制一遍变成 ss；"
         "<b>n % p ≠ 0</b> 时补 <code>p − n % p</code> 个字符，让总长凑成 p 的倍数，"
         "补完正好是那个长度 p 的块重复若干次。合起来可以写成 <code>ans = (p − n % p) % p</code>，"
         "再单独补一句“若 ans == 0 且 n/p == 1 则 ans = p”。例："
         "<code>abcab</code> 的 p = 5 − 2 = 3，补 1 个得 <code>abcabc</code>；"
         "<code>aabaa</code> 的 p = 3，补 1 个得 <code>aabaab</code>。"
         "常见错路是直接把 n − f[n] 当答案（那是周期长度，不是要补的字符数）；"
         "另一条是漏了“至少两次”的条件，对 <code>abc</code> 这种 p = n 的串算出 0。"),
    ],
))

SEC.append(WALK(
    "用法 · 周期：最小周期 = n − f[n]",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4391" target="_blank" rel="noopener">洛谷 P4391 Radio Transmission</a> <span class="badge diff">提高+/省选-</span> —— '
       '给长 L ≤ 10<sup>6</sup> 的串，求最短子串长度 L′ 使原串是 L′ 无限拼接后的子串（末段允许截断）。'),
     C("输入：\n8\ncabcabca\n输出：\n3（f[8] = 5，8 - 5 = 3）", "样例")],
    [
        ("① 最小周期、完整循环节与全部 border",
         [C(r'''int p = n - f[n];                       // 最小周期（允许末段截断）
int blocks = (n % p == 0) ? n / p : 0;  // 完整循环节块数（0 表不完整周期）
for (int k = f[n]; k > 0; k = f[k]) cout << k << " ";  // 全部 border''', "周期与 border 链"),
          DIAG("compare", cap="n − f[n] 给出的是「周期」，不是「完整的循环节」",
               left=("ababab（n = 6）", [
                   "f[6] = 4 → p = 6 − 4 = 2",
                   "6 % 2 == 0 → 由 3 个 ab 拼成",
                   "是完整循环节"]),
               right=("abababa（n = 7）", [
                   "f[7] = 5 → p = 7 − 5 = 2",
                   "7 % 2 ≠ 0 → 最后一个 a 是截断的",
                   "只是「不完整周期」"]),
               note="P4391 问的是周期，所以答案就是 n − f[n]，不加整除判断；题目一旦改问「循环节个数」，才需要 n % p == 0。")],
         [P("P4391 允许末尾截断，直接输出 <code>L - f[L]</code> 即可；另注意 border 链最坏长 n−1（全 <code>a</code> 串），别在每个位置遍历整条链。")]),
        ("② 完整程序（P4391）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
char s[MAXN];
int f[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int L;
    cin >> L;
    cin >> (s + 1);                    // 1 基

    f[1] = 0;
    for (int i = 2, j = 0; i <= L; ++i) {
        while (j && s[i] != s[j + 1]) j = f[j];   // 沿 border 链后退
        if (s[i] == s[j + 1]) ++j;
        f[i] = j;
    }

    // 最小周期 = 长度 - 最长 border
    cout << L - f[L] << "\n";
    return 0;
}''', "完整代码：洛谷 P4391")],
         [P("边界自动正确：L = 1 时 f[1] = 0 得 1，全相同字符时 f[L] = L−1 也得 1。")]),
    ],
    [P("题型特征：看到“循环播放”“周期”“循环节”“最少补几个字符变成重复串”，先求 fail，再围绕 <code>n - f[n]</code> 判断是否要求整除。"),
     P("复杂度：O(L) 时间与空间。"),
     P("常见坑：问周期却多余加 <code>L % p == 0</code>；答案错写成 <code>L - f[L - 1]</code>；1 基数组开小 1 字节。")],
    cover="覆盖：洛谷 P4391 / fail 求周期 / border 链",
    tags=["模型：fail 数组求周期", "O(n)", "坑：问周期时不要判整除"],
))

# ================================================================ 主题三：Z 函数
SEC.append(INTRO(
    "Z 函数：以“位置”为轴的线性 LCP 算法",
    what=[
        P("<code>z[i]</code> 定义为后缀 <code>t[i..]</code> 与整串开头 <code>t[1..]</code> 的最长公共前缀（LCP）长度（规定 <code>z[1] = n</code>）。"
          "算法维护一个当前右端最远的已知匹配段——<b>Z-box <code>[l, r]</code></b>，满足 <code>t[l..r] = t[1..r-l+1]</code>。"),
    ],
    can=[
        L([
            "O(n) 求出字符串每个后缀与整串前缀的 LCP；",
            "把模式串与主串拼成 <code>b + '#' + a</code>（<code>#</code> 不在字符集内），一次 Z 就能 O(|a|+|b|) 扫出全部匹配位置；",
            "判 <code>z[i] == n - i + 1</code> 也能直接找出全部 border。",
        ]),
    ],
    frame=[
        T(["量 / 语句", "含义与要点"], [
            ["l, r", "当前最靠右的已知匹配盒子 <code>[l, r]</code>，初值 <code>l = 1, r = 0</code>。"],
            ["if (i &lt;= r)", "盒内先抄：<code>z[i] = min(z[i - l + 1], r - i + 1)</code>，不能越过右端 r。"],
            ["while 往外扩", "<code>while (i + z[i] &lt;= n &amp;&amp; t[1 + z[i]] == t[i + z[i]]) ++z[i];</code>"],
            ["更新盒子", "<code>if (i + z[i] - 1 &gt; r) { l = i; r = i + z[i] - 1; }</code>，r 只增不减保证 O(n)。"],
        ]),
        C(r'''void getZ(const char* t, int n) {          // t 从 t[1] 开始
    z[1] = n;
    int l = 1, r = 0;
    for (int i = 2; i <= n; ++i) {
        z[i] = 0;
        if (i <= r) z[i] = min(z[i - l + 1], r - i + 1);
        while (i + z[i] <= n && t[1 + z[i]] == t[i + z[i]]) ++z[i];
        if (i + z[i] - 1 > r) { l = i; r = i + z[i] - 1; }
    }
}''', "Z 函数最小框架"),
    ],
    cover="覆盖：Z 函数 / Z-box [l, r] / 拼串匹配",
))

SEC.append(DERIVE(
    "盒子 [l, r] 里为什么能先抄、又为什么必须用 min 截断",
    [P("按定义逐位比较每个后缀最坏 O(n²)。要做到 O(n)，必须把已经比较过的右端点 <code>r</code> 以内的信息直接复用，同时不越权偷看 <code>r</code> 右边未验证的字符。")],
    [
        ("盒内先抄并截断：t[i..r] 与 t[i−l+1..r−l+1] 完全相同",
         [P("因为 <code>t[l..r] = t[1..r-l+1]</code>，当 <code>i ≤ r</code> 时，盒内这一段已经逐位验证相等，"
            "所以 <code>z[i]</code> 可以直接抄对应位置 <code>z[i - l + 1]</code>——但最多只能确定到盒子右端（剩 <code>r - i + 1</code> 位），因此必须取 <code>min(z[i-l+1], r-i+1)</code>。")],
         [P("验证：漏掉 <code>r - i + 1</code> 截断就会把盒子外未验证的字符也抄进来，答案偏大。")]),
        ("暴力往外扩为何总代价只有 O(n)",
         [P("抄完后再用 <code>while</code> 逐位试探：只要 <code>while</code> 成功推进一次，<code>i + z[i] - 1</code> 就严格超过原来的 <code>r</code>，进而把 <code>r</code> 推右一格。"
            "<code>r</code> 从 0 到 n 只增不减，所以 <code>while</code> 全程最多成功 n 次，总时间 O(n)。")],
         [P("拼串做匹配时写 <code>t = b + '#' + a</code>：分隔符 <code>#</code> 不在字符集中，保证跨界 LCP 不会虚增，<code>z[i] ≥ |b|</code> 精确等价于一次出现。")]),
    ],
    [P("<b>Z 函数靠盒子 [l, r]“盒内取 min 抄答案、盒外暴力扩右端”，O(n) 求全部后缀 LCP；问位置用 Z，问 border/周期用 fail</b>。")],
    cover="覆盖：Z-box 截断原理 / 线性复杂度证明 / 拼串分隔符",
    think=[
        ("Z 函数和 KMP 都能做匹配。举一个 Z 更顺手、一个 fail 更顺手的例子，并说明为什么。",
         "Z 更顺手的场合：求“每个后缀与整个串的 LCP”（Z 的定义就是它）；"
         "求“主串每个位置往前能与模式串匹配多长”——拼成 <code>s2 + '#' + s1</code> 一次 Z 全给出，"
         "不用维护 j；还有“所有 border 长度”，判 <code>z[i] == n − i + 1</code> 即可。"
         "fail 更顺手的场合：求最小周期 / 循环节（<code>n − f[n]</code> 一行）；求 border 链；"
         "以及多模式匹配的 AC 自动机——它的骨架就是 fail 树。根子在两者的“轴”不同："
         "Z 以<b>位置</b>为轴（从 i 开始能对上开头多少位），"
         "fail 以<b>长度</b>为轴（前 i 个字符里前缀与后缀重合多少），所以问“某个位置”用 Z，"
         "问“某个长度、周期、border”用 fail。常见错路是硬把两者互换："
         "用 fail 求“每个位置的匹配长度”要自己维护 j 和输出，还容易漏掉重叠；"
         "用 Z 求最小周期则要额外推一遍下标关系。另一个坑是 Z 拼串忘了加字符集外的分隔符，"
         "跨界 LCP 虚增。"),
        ("把 s<sub>2</sub> + '#' + s<sub>1</sub> 拼起来求一次 fail，能不能直接读出所有匹配位置？"
         "和“边扫边匹配”比，代价差在哪？",
         "能。设 t = s2 + '#' + s1（'#' 不在字符集里），对 t 求一遍 f，"
         "s1 的第 pos 个字符对应 t 的下标 m+1+pos；若 <code>f[m+1+pos] == m</code>，"
         "说明以这个位置结尾的长度为 m 的段就是 s2，出现起点 pos = (m+1+pos) − 2m。"
         "之所以判等而不是判 ≥：'#' 的唯一性保证了 f 的值永远不超过 m（更长的 border 会要求后缀里"
         "也出现 '#'，前后位置对不上）。代价差在两处：<b>空间</b>从 O(m)（fail 数组）"
         "变成 O(n+m)（还要存整段拼串和它的 fail），<b>时间</b>多算一遍长度 n+m 的 fail；"
         "复杂度同为 O(n+m)，但常数更大，而且“边扫边匹配”是流式的，不需要先读完整段 s1。"
         "常见错路是分隔符取成字符集里的字符（比如 'a'），跨界的 border 立刻虚增，答案偏多；"
         "另一条是位置换算差一个 m+1——1 基下标下这里是 pos = p − 2m，写成 p − m 就差了一整段。"),
    ],
))

SEC.append(WALK(
    "用法 · Z 函数：把模式串拼在主串前面，一次扫出所有位置",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1308" target="_blank" rel="noopener">洛谷 P1308 统计单词数</a> <span class="badge diff">普及-</span> —— '
       '在文章（长 ≤ 10<sup>6</sup>）中不区分大小写统计独立单词的出现次数与首次 0 基位置；转小写后拼 <code>单词 + "#" + 文章</code> 跑 Z，再检查匹配两端是否为空格或串首尾即可 O(|文章|+|单词|)。'
       '本卡演示 Z 函数拼串找全部出现位置。'),
     C("输入：\nabababa\naba\n输出：\n1\n3\n5", "样例")],
    [
        ("① 拼接 b + '#' + a 并计算 Z 数组",
         [C(r'''for (int i = 1; i <= m; ++i) t[i] = b[i - 1];
t[m + 1] = '#';                    // 不在字符集里的分隔符，截断跨界匹配
for (int i = 1; i <= n; ++i) t[m + 1 + i] = a[i - 1];
int N = m + 1 + n;
getZ(N);''', "拼接与调用")],
         [P("数组须开到 <code>|a| + |b| + 5</code>（两串各 10<sup>6</sup> 时开 <code>2000005</code>）；分隔符若误选字符集里的字符会让跨界 LCP 虚高。")]),
        ("② 从 m + 2 起扫描，位置换算为 i − (m + 1)",
         [C(r'''for (int i = m + 2; i <= N; ++i)
    if (z[i] >= m) cout << i - m - 1 << "\n";''', "读取所有匹配位置")],
         [P("1 基下主串第 pos 个字符在拼串中的位置是 <code>m + 1 + pos</code>，反推起点即 <code>i - m - 1</code>；漏减 1 会整体偏移一位。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 2000005;              // |s1| + |s2| + 1 再留余量
char t[MAXN];
int z[MAXN];

void getZ(int n) {                     // t 从 t[1] 开始
    z[1] = n;
    int l = 1, r = 0;
    for (int i = 2; i <= n; ++i) {
        z[i] = 0;
        if (i <= r) z[i] = min(z[i - l + 1], r - i + 1);   // 盒子内先抄
        while (i + z[i] <= n && t[1 + z[i]] == t[i + z[i]]) ++z[i];
        if (i + z[i] - 1 > r) { l = i; r = i + z[i] - 1; }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string a, b;
    cin >> a >> b;                     // a 主串，b 模式串
    int n = a.size(), m = b.size();

    for (int i = 1; i <= m; ++i) t[i] = b[i - 1];
    t[m + 1] = '#';                    // 分隔符：不在字符集里，跨界的匹配立刻失败
    for (int i = 1; i <= n; ++i) t[m + 1 + i] = a[i - 1];

    int N = m + 1 + n;
    getZ(N);
    for (int i = m + 2; i <= N; ++i)
        if (z[i] >= m) cout << i - m - 1 << "\n";   // 起点 = i - (m + 1)
    return 0;
}''', "完整代码：Z 函数匹配")],
         [P("样例 <code>t = aba#abababa</code> 在 i = 5, 7, 9 处皆有 <code>z[i] = 3</code>，对应主串位置 1, 3, 5，与手算一致。")]),
    ],
    [P("题型特征：要“每个后缀与前缀的 LCP”或“主串每位开头能匹配模式串多长”，拼 <code>b + '#' + a</code> 跑一次 Z 一步到位。"),
     P("复杂度：O(|a| + |b|) 时间与空间。"),
     P("常见坑：忘加分隔符；盒内抄值忘 <code>min(..., r - i + 1)</code>；<code>i + z[i] &lt;= n</code> 写成 <code>&lt; n</code> 漏末位；换算写成 <code>i - m</code> 差 1。")],
    cover="覆盖：洛谷 P1308 / Z 函数拼串匹配",
    tags=["模型：Z 函数", "O(|a| + |b|)", "坑：盒子内要取 min 截断"],
))

# ---------------------------------------------------------------- 易错
SEC.append(WARN("KMP 的 6 种错法（带症状）", [
    "<b>WA，样例就错、fail 全为 0</b>。—— j 声明在循环体内（<code>for (int i = 2; ...) { int j = 0; ... }</code>），"
    "每轮归零，f 永远算不出非零值。",
    "<b>RE / 越界</b>。—— 数组按 |s1| 开。1 基下标要额外留出 s[0] 和结尾 '\\0'，必须开 |s1| + 2 以上；"
    "写 <code>char s1[1000000]</code> 装 10<sup>6</sup> 个字符一定爆。",
    "<b>WA，漏掉重叠的出现</b>。—— 匹配成功后写 <code>j = 0</code>。s2 = <code>aa</code>、s1 = <code>aaa</code> 时"
    "应输出 1 和 2 两个位置，写 0 只出 1 个。正确写法是 <code>j = f[j]</code>。",
    "<b>TLE</b>。—— 失配时写成 <code>--j</code> 或 <code>j = f[j-1]</code> 之类的“退一格”版本，退化成 O(nm)。"
    "10<sup>6</sup> 的对 a 串能跑出 10<sup>12</sup> 次比较。",
    "<b>WA，答案整体差 1</b>。—— 0 基写法与 1 基写法混用。网上有 <code>nxt[i]</code> 表示 s[0..i] 的 border 的版本，"
    "含义与本节 <code>f[i]</code> 差一位，两套不能混。",
    "<b>WA，格式错</b>。—— P3375 要求每个位置<b>单独一行</b>，最后一行才是 fail 数组；不少模板题是位置空格分隔在一行。"
    "先读输出格式再写输出。",
]))

SEC.append(REPRO("关掉页面，把 P3375 从空文件敲一遍并 AC。",
                 "改一改 ①：把 <code>while (j &amp;&amp; ...) j = f[j];</code> 换成 <code>if (j &amp;&amp; ...) --j;</code>，"
                 "输入 s<sub>1</sub> 为 10<sup>6</sup> 个 a、s<sub>2</sub> 为 1000 个 a，用 time 看超时差多少。",
                 "改一改 ②：把 <code>j = f[j]</code> 改成 <code>j = 0</code>，输入 <code>aaa</code> 与 <code>aa</code>，"
                 "位置从两个变成一个。",
                 "改一改 ③：用 <code>n − f[n]</code> 做周期题。输入 <code>cabcabca</code> 得 3；"
                 "输入 <code>abababa</code> 得 2，且 7 % 2 ≠ 0——它是“不完整周期”。",
                 "改一改 ④：把 Z 函数的 <code>min(z[i-l+1], r-i+1)</code> 改成 <code>z[i-l+1]</code>，"
                 "对拍 P3375 的输出，找出第一个出错的位置。"))

M = MATH("均摊 O(n) 与 border 链", [
    P("两个循环形状相同：j 每轮最多 +1，while 里每次至少 −1。设 j 的总增量 Δ<sub>+</sub>、总减少量 Δ<sub>−</sub>。"
      "因为 j ≥ 0 恒成立，有 Δ<sub>−</sub> ≤ Δ<sub>+</sub>；而 <code>++j</code> 每轮至多执行一次，故 Δ<sub>+</sub> ≤ n。"
      "于是 while 的总次数 ≤ n，整个匹配 O(n)。这种“把代价记到未来的增量上”的证明叫<b>势能分析</b>，j 就是势能。"),
    P("<b>两个恒等式</b>，所有 border 题都从它们出发："),
    L(["p 是 s 的周期 ⟺ s 有长度 n − p 的 border。所以<b>最小周期 = n − f[n]</b>。",
       "s[1..i] 的全部 border 长度恰好是 f[i]、f[f[i]]、f[f[f[i]]]……一直到 0。这条链叫 <b>border 链</b>。"]),
    P("<b>border 链没有对数界</b>：s = a<sup>n</sup> 时链就是 n−1, n−2, …, 1，长度 n−1。所以不能靠“链短”来保证复杂度。"
      "KMP 的 O(n) 来自势能分析：整场扫描里 +1 至多 n 次，因此 −1 至多 n 次，与某一次跳多远无关。"
      "这也解释了为什么“沿链跳”本身很便宜，而在每个位置都重新遍历整条链（例如求所有前缀的全部 border）会变成 O(n<sup>2</sup>)。"),
    P("<b>完整周期与不完整周期</b>：n % (n − f[n]) == 0 时 s 由 n/(n−f[n]) 个相同的块拼成；不整除时只是“不完整周期”，"
      "如 abababa 的最小周期是 2，但 7 不是 2 的倍数。题目问“循环节个数”还是“周期长度”，答案完全不同。"),
    P("<b>Fine–Wilf 定理</b>：若 p、q 都是 s 的周期且 p + q − gcd(p, q) ≤ |s|，则 gcd(p, q) 也是 s 的周期。"
      "它说明“两个周期会互相挤压出更小的周期”，是很多周期结论的来源。"),
    P("<b>Z 与 fail 的分工</b>：z[i] 回答“从 i 开始的后缀，与整串开头能对上多少位”；"
      "f[i] 回答“前 i 个字符这一段里，前缀与后缀最长能重合多少”。一个以“位置”为轴，一个以“长度”为轴。"
      "要“每个位置与前缀的匹配长度”用 Z 更直接；要“前缀的 border 链、周期”用 fail 更直接。"),
])

CHECK = [
    "能用一句话说出 f[i] 的定义，并手算任意短串的 fail 数组（例如 aabaaab → 0 1 0 1 2 2 3）。",
    "能默写 fail 递推的两行核心，并解释失配时为什么是 j = f[j] 而不是 j = j−1。",
    "能证明 KMP 匹配是 O(n + m)（用势能论证），并说清 j 的增量从哪来。",
    "知道最小周期 = n − f[n]，并能判断它是“完整循环节”还是“不完整周期”。",
    "能写 Z 函数，并说清盒子 [l, r] 里 z[i] 为什么可以先抄再扩、为什么要取 min。",
    "知道匹配成功后必须写 j = f[j] 才能找出重叠出现。",
]

CH2 = CH(
    "Censoring S", "P4824", "提高-/提高", "https://www.luogu.com.cn/problem/P4824",
    [P("给两个由小写字母组成的字符串 S 与 T（|T| ≤ |S| ≤ 10<sup>6</sup>）。反复执行下面的操作："
       "在当前 S 中找到 T 的<b>第一次</b>出现，把这一段删掉；删除后左右两边拼接起来，可能拼出新的 T。"
       "直到 S 中不再含有 T 为止。输出处理完的 S。"),
     P("输入：第一行 S，第二行 T。保证两串都只含小写字母，且 |T| ≤ |S|。"
       "题目保证删除过程中 S 不会变成空串。"),
     P("输出：一行，处理完成的字符串 S。"),
     P("样例：S = whatthemomooofun，T = moo。先删掉中间那个 moo，拼出 whatthemoofun；"
       "此时又出现 moo，再删，剩下 whatthefun。")],
    hint=["先估暴力：每次删完都从头重新找一遍 T，最坏要扫多少次字符？|T| = 1 时这个数字是多少？",
          "一次删除只影响被删位置附近的那几个字符，前面已经确认过的匹配不该重算。"
          "第 88 节有个结构天生适合「把最近加进来的东西拿掉」。",
          "KMP 里那个「当前已匹配 T 的多长前缀」的指针，在字符被删之后应该退到多少？"
          "你需要在 O(1) 内查到「删之前那个位置」的匹配长度——把它和字符一起存起来。"],
    idea=["暴力：反复 find 出 T、erase 掉，再从头找。string::erase 单次 O(|S|)，"
          "最坏删 10<sup>6</sup> 次 → 10<sup>12</sup> 次字符搬动。",
          "换存储：用栈保存「当前还活着的字符」，栈里的内容就是答案的前缀。删除一段 = 弹出最近压入的若干个字符。",
          "压入字符 c 时，KMP 的匹配长度 j 不能从 0 开始，而要从「栈中前一个位置存下来的值」开始——"
          "栈里前几个字符正是 c 左边紧邻的内容，匹配必须接着它算。",
          "然后照抄 KMP 的两行：沿 fail 链跳，再看能否 +1，把结果存进 len[栈顶]。",
          "当 j 达到 |T| 时，栈顶 |T| 个字符恰好是 T：整段弹出。弹完之后，下一个字符要继承的匹配长度"
          "就是新栈顶存的值——这就是「删完从哪继续」的 O(1) 答案。",
          "为什么正确：栈里的字符序列与被删改后的字符串完全相同，len[] 记录的正是「在原串上跑到这一步时」的匹配长度。"
          "被删掉的那些字符不会再影响后续匹配，所以直接丢弃它们的 len 是对的。",
          "复杂度：对 T 求 fail O(|T|)；主过程每个字符压一次、弹一次，j 的推进总量 O(|S|)。总 O(|S|+|T|)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int fail_[MAXN];              // fail_[i] = T[0..i] 的最长 border 长度
char stk[MAXN];               // 栈 = 当前还没被删掉的字符
int len[MAXN];                // len[k] = 栈的前 k 个字符里，结尾能与 T 匹配上的长度
int top = 0;

int main() {
    string s, t;
    cin >> s >> t;
    int n = s.size(), m = t.size();

    // 1) 只对模式串自身求 fail，O(m)
    fail_[0] = 0;
    for (int i = 1; i < m; ++i) {
        int j = fail_[i - 1];
        while (j && t[i] != t[j]) j = fail_[j - 1];
        if (t[i] == t[j]) ++j;
        fail_[i] = j;
    }

    // 2) 主串逐字符压栈，失配沿 fail 跳，凑满 |T| 就弹栈
    for (int i = 0; i < n; ++i) {
        stk[++top] = s[i];
        int j = (top > 1) ? len[top - 1] : 0;   // 继承栈里前一个位置的匹配长度
        while (j && s[i] != t[j]) j = fail_[j - 1];
        if (s[i] == t[j]) ++j;
        len[top] = j;
        if (j == m) top -= m;                   // 整段 T 弹出，指针自动回到删除前的位置
    }

    stk[top + 1] = '\0';
    cout << (stk + 1) << '\n';
    return 0;
}''',
    explain=[
        ("int j = (top > 1) ? len[top - 1] : 0;", "★ 本题唯一的新东西：j 从栈里前一个位置的值出发，"
                                                  "而不是从 0 重来；弹栈之后这个值依然有效。"),
        ("while (j && s[i] != t[j]) j = fail_[j - 1];", "标准 KMP 失配跳转，主串指针 i 永不回退。"),
        ("if (j == m) top -= m;", "凑满整段就弹，弹的是 m 个字符而不是 1 个；弹完不用重扫。"),
        ("fail_[0] = 0; for (int i = 1; i < m; ++i)", "fail 只依赖模式串，算一次就能反复用——"
                                                      "这正是 KMP 相对暴力的优势所在。"),
        ("stk[top + 1] = '\\0';", "把栈当字符串直接输出：末尾补 0，从 stk+1 开始打印。"),
        ("(top > 1) ? ... : 0", "栈里只剩 1 个字符时没有「前一个位置」，只能从 0 起。漏掉这个判断会读到 len[0]。"),
    ],
    pitfalls=["每删一次就重新 KMP 一遍：|T| = 1 时退化成 O(|S|²) = 10<sup>12</sup>，必 TLE。",
              "len[] 按字符在原串中的下标记：删除会让下标错位，必须按栈下标记录。",
              "删除时只 pop 掉一个字符：一次要弹 |T| 个，少弹答案会变长。",
              "用 string::erase 实现删除：单次 O(|S|) 的搬移，最坏是 10<sup>6</sup>×10<sup>6</sup> 次字符复制。"],
    sample="输入：\nwhatthemomooofun\nmoo\n输出：\nwhatthefun",
)

CH = CH(
    "Radio Transmission 无线传输", "P4391", "提高-", "https://www.luogu.com.cn/problem/P4391",
    [P("电台把一条信息 S′ 反复拼接后循环播放：S′S′S′……。你收到的是其中一段连续的字符序列 S，"
       "长度 L 保证不小于 |S′|。求 S′ 的最小可能长度。"),
     P("形式化地说：求 S 的最短子串 S′，使得 S 本身是无限串 S′S′S′…… 的一个子串。"),
     P("输入：第一行一个整数 L（1 ≤ L ≤ 10<sup>6</sup>）；第二行恰好 L 个小写字母，即序列 S。"),
     P("输出：一行一个整数，表示 S′ 的最小长度。")],
    hint=["“S 是 S′ 无限重复的一段”等价于：存在 p，使得对每个满足 i + p ≤ L 的 i 都有 S[i] = S[i+p]。这个 p 有个名字，叫周期。",
          "周期的“补集”是 border：p 是周期，当且仅当 S 有长度 L − p 的 border。想让 p 最小，就要让 border 最长。",
          "先手算样例 cabcabca：最长的、既是前缀又是后缀的真前缀有多长？把它从 L 里减掉，得到什么？再想想为什么不需要判断整除。"],
    idea=["记 p 为 S 的一个周期：S[i] = S[i+p] 对所有合法 i 成立。那么 S 去掉最后 p 个字符得到的前缀，"
          "与去掉最前 p 个字符得到的后缀完全相同，即 S 有长度 L−p 的 border。反过来，有长度 b 的 border 就等价于有周期 L−b。",
          "所以“最小周期” ⟺ “最长 border”。最长 border 就是 fail 数组的最后一项 f[L]。答案 = L − f[L]。",
          "为什么不需要整除判断：题目允许最后一段 S′ 被截断。样例 cabcabca 的 p = 3，8 不是 3 的倍数，"
          "但它确实是 abcabcabcabc 的一段子串。若要求“完整循环节个数”，才需要额外判 L % p == 0。",
          "复杂度：只需求一次 f[1..L]，O(L) 时间、O(L) 空间，L = 10<sup>6</sup> 轻松通过。",
          "边界：L = 1 时 f[1] = 0，答案 1；S 全为同一字符时 f[L] = L−1，答案 1。两端都对。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
char s[MAXN];
int f[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int L;
    cin >> L;
    cin >> (s + 1);                    // 1 基

    f[1] = 0;
    for (int i = 2, j = 0; i <= L; ++i) {
        while (j && s[i] != s[j + 1]) j = f[j];   // 沿 border 链后退
        if (s[i] == s[j + 1]) ++j;
        f[i] = j;
    }

    // 最小周期 = 长度 - 最长 border
    cout << L - f[L] << "\n";
    return 0;
}''',
    explain=[
        ("cin >> (s + 1);", "题目先给长度 L 再给串，读到 s[1] 起始位置，后面所有下标都是 1 基，与 f 的定义对齐。"),
        ("f[1] = 0;", "单字符没有非本身的 border。L = 1 时答案就是 1 − 0 = 1。"),
        ("for (int i = 2, j = 0; i &lt;= L; ++i)", "j 写在初始化里，跨轮保留 f[i−1] 的值，这是递推能接上的关键。"),
        ("while (j &amp;&amp; s[i] != s[j + 1]) j = f[j];", "失配跳 border 链。整段均摊 O(L)，不会退化。"),
        ("cout &lt;&lt; L - f[L] &lt;&lt; \"\\n\";", "★ 全部答案。最长 border 越长，周期越短；不判整除，因为末段允许被截断。"),
    ],
    pitfalls=["加了 <code>if (L % (L - f[L]) == 0)</code> 才输出，样例之外的数据全错——本题允许不完整周期。",
              "数组开成 <code>char s[1000000]</code>：1 基下标 + 结尾 '\\0' 需要 10<sup>6</sup>+2 个字节，会越界 RE。",
              "把答案写成 <code>L - f[L - 1]</code>：f 的下标是“前几个字符”，最后一项必须是 f[L]。",
              "用 0 基读入（<code>cin &gt;&gt; s</code>）却照抄 1 基的递推，整题位移一位。",
              "把 f[i] 算成“包含本身的 border”（f[L] = L）：答案会变成 0。border 必须是真子串，"
              "递推里 <code>f[1] = 0</code> 就是这条约束的起点。"],
    sample="输入：\n8\ncabcabca\n输出：\n3",
)

LESSONS = [LESSON(
    32, "KMP 与字符串匹配",
    "用 fail 数组把“失配后从哪重新比”预先算好：f[i] 是前缀 s[1..i] 的最长 border，"
    "失配时沿 border 链跳，主串指针永不回退，匹配 O(n+m)。同一套下标还能直接读出最小周期 n − f[n]，"
    "Z 函数则用 [l, r] 盒子在 O(n) 内给出每个后缀与前缀的 LCP。",
    70, ["KMP", "border", "Z 函数"], "提高",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》0x15 字符串：KMP 与最小表示法",
          "《算法竞赛入门笔记》字符串匹配章节：border 与周期",
          "《算法竞赛试炼场：洛谷300题精析》P3375、P4391 两题的精析",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》中“用势能分析估复杂度”的思路"],
)]
