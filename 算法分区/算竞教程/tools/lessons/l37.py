# -*- coding: utf-8 -*-
"""第 37 节 · 回文自动机（PAM / 回文树）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("Manacher 只能在线性时间内求出每个中心的最长回文半径，遇到「本质不同回文子串个数」「每个回文串出现次数」「长度不超过一半的最长回文后缀」等问题就会捉襟见肘。本节系统讲解<b>回文自动机（PAM，又称回文树）</b>：先建立偶根 0 与奇根 1 组成的双树结构并完成增量构造，再进一步利用 Fail 树自底向上汇总频次以及 <code>trans</code> 指针处理双倍回文。"))
SEC.append(Q("任意长度为 n 的字符串至多包含 n 个本质不同的非空回文子串；PAM 用 O(n) 个节点存下全部回文子串，同时用 fail 边把它们组织成一棵回文后缀树。"))

# ================================================================ 主题 1：双树结构与增量构造
SEC.append(INTRO(
    "回文自动机（PAM）：双根结构与失配指针",
    what=[P("回文自动机（Palindrome Automaton，简称 PAM）是专门表示一个字符串全部<b>本质不同回文子串</b>的确定性自动机。每个非根节点代表一个本质不同的回文串：节点 <code>0</code> 是<b>偶根</b>（代表空串，<code>len[0] = 0</code>），节点 <code>1</code> 是<b>奇根</b>（代表虚构的长度为 <code>-1</code> 的串，<code>len[1] = -1</code>）。沿转移边 <code>ch[u][c] = v</code> 走一步，意味着在节点 <code>u</code> 所代表回文串的<b>左右两端同时拼上字符 c</b>，因此 <code>len[v] = len[u] + 2</code>。")],
    can=[L(["在线逐字符插入，均摊 O(1) 维护当前前缀的最长回文后缀 <code>last</code>，整串构造时间 O(n)；",
            "随时 O(1) 回答：当前前缀的本质不同回文子串总数（<code>tot - 1</code>）、以当前位置结尾的回文子串个数（<code>num[last]</code>）；",
            "空间复杂度 O(n · |Σ|)（小写字母下 |Σ| = 26），当字符集过大时可改用邻接表或哈希表存转移边。"])],
    frame=[C(r'''struct PAM {
    int ch[MAXN][26], fail[MAXN], len[MAXN], num[MAXN];
    int s[MAXN], tot, last;

    void init() {
        s[0] = -1;            // 哨兵，保证与任何字符不等
        len[0] = 0;  fail[0] = 1;
        len[1] = -1; fail[1] = 0;
        tot = 1; last = 0;
    }
    int get_fail(int u, int pos) {
        while (s[pos - len[u] - 1] != s[pos]) u = fail[u];
        return u;
    }
};''', "PAM 最小核心骨架"),
           T(["数组 / 字段", "含义与不变量"], [
               ["<code>len[u]</code>", "节点 u 代表的回文串长度；偶根 <code>len[0]=0</code>，奇根 <code>len[1]=-1</code>"],
               ["<code>ch[u][c]</code>", "在 u 两端各加字符 c 得到的回文节点，长度增加 2"],
               ["<code>fail[u]</code>", "u 的<b>最长真回文后缀</b>（也是最长真回文前缀）对应的节点；<code>fail[0] = 1</code>"],
               ["<code>num[u]</code>", "节点 u 在 Fail 树上的深度（不含根），即以该回文串结尾的回文后缀总数"],
               ["<code>last</code>", "上一个插入位置结尾的最长回文后缀所在节点"],
           ]),
           DIAG("mtree", cap="串 \"ababa\" 建出的 PAM 双树结构（边为两端扩展字符，括号内为 len / fail）",
                root={"t": "PAM 双根", "kids": [
                    {"t": "偶根 0", "e": "len=0, fail→1", "cells": ["0", "len=0"], "kids": [
                        {"t": "无偶回文", "e": "fail=1"},
                    ]},
                    {"t": "奇根 1", "e": "len=-1, fail→0", "cells": ["1", "len=-1"], "kids": [
                        {"t": "2: \"a\"", "e": "a", "cells": ["len=1", "f=0"], "kids": [
                            {"t": "4: \"bab\"", "e": "b", "cells": ["len=3", "f=3"]},
                        ]},
                        {"t": "3: \"b\"", "e": "b", "cells": ["len=1", "f=0"], "kids": [
                            {"t": "5: \"aba\"", "e": "a", "cells": ["len=3", "f=2"], "kids": [
                                {"t": "6: \"ababa\"", "e": "a", "cells": ["len=5", "f=5"]},
                            ]},
                        ]},
                    ]},
                ]},
                note="奇根 1 经字符 c 扩展得到单字符回文（len = -1 + 2 = 1）；偶根 0 经字符 c 扩展得到双字符回文 cc（len = 0 + 2 = 2）")],
    cover="覆盖：PAM 双根定义 / 数组含义 / 骨架结构",
    think=[
        ("为什么要把 <code>fail[0]</code> 设成 1（奇根），并把 <code>len[1]</code> 设成 -1？",
         "结论：这让所有失配回退都能在奇根 1 必然终止，彻底消除边界特判。理由：当检查 <code>s[pos - len[u] - 1] == s[pos]</code> 时，若回退到奇根 <code>u = 1</code>，下标变为 <code>pos - (-1) - 1 = pos</code>，恒有 <code>s[pos] == s[pos]</code>，于是单字符本身一定合法匹配，且新节点长度为 <code>-1 + 2 = 1</code>。常见错路：把 <code>fail[0]</code> 留成 0，会导致找不到偶回文时在 0 节点死循环。"),
    ],
))

SEC.append(DERIVE(
    "PAM 的两个核心定理：本质不同回文串上界与均摊 O(n) 构造",
    [P("问题：逐字符插入时，每次都要在 <code>get_fail</code> 中沿 <code>fail</code> 链反复上跳，节点数会不会达到 O(n²)？总跳跃次数会不会退化成 O(n²)？")],
    [("① 每插入一个字符，至多新增 1 个本质不同回文子串",
      [P("假设在前缀 S[1..i-1] 末尾追加字符 S[i]，设以 i 结尾的最长回文子串为 P = S[l..i]。任意另一个以 i 结尾的较短回文子串 Q = S[k..i]（l &lt; k ≤ i）都完全落在 P 的右半部分，按 P 的对称轴翻折到左侧，必有完全相同的串 Q' = S[l..l+i-k] 早已在 i-1 之前出现过。")],
      [P("验证：对 <code>\"ababa\"</code> 插入第 5 个字符 <code>'a'</code>，以 5 结尾的回文有 <code>\"ababa\"</code>、<code>\"aba\"</code>、<code>\"a\"</code>；后两个对称到左端已在位置 3 和位置 1 出现，因此新出现的只有最长的 <code>\"ababa\"</code> 这 1 个。")]),
     ("② 势能分析：<code>get_fail</code> 总跳跃次数 ≤ 2n",
      [P("定义势能 Φ 为节点 <code>last</code> 在 Fail 树上的深度（即 <code>num[last]</code>，初值为 0 且恒非负）。每次插入字符时，先在 <code>get_fail(last, i)</code> 中每跳一次 <code>fail</code>，当前深度就严格减 1；找到合法父节点 <code>p</code> 后，新 <code>last = ch[p][c]</code> 的深度至多为 <code>dep(p) + 1</code>（仅当新建节点且 <code>fail[cur]</code> 来自 <code>fail[p]</code> 链时，<code>fail[cur]</code> 的寻找过程每跳一次同样使候选深度减 1）。")],
      [P("验证：每步深度最多增加 1，因此 n 次插入累计增加的深度不超过 n，从而两次 <code>get_fail</code> 的总跳跃次数均摊为 O(1)，整体构造时间严格为 O(n)。")]),
     ("③ 新建节点时必须先算 <code>fail[cur]</code> 再连 <code>ch[p][c] = cur</code>",
      [P("当 <code>p = 1</code>（奇根）时，<code>fail[1] = 0</code>；计算 <code>fail[cur]</code> 时调用 <code>get_fail(fail[1], i)</code> 可能会从 0 再次跳回 1。如果提前执行了 <code>ch[1][c] = cur</code>，那么 <code>fail[cur] = ch[1][c]</code> 就会指向 <code>cur</code> 自身，形成自环死循环！")],
      [P("验证：按先算 <code>fail[cur] = ch[get_fail(fail[p], i)][c]</code>、再赋值 <code>ch[p][c] = cur</code> 的顺序，第一次插入 <code>'a'</code> 时 <code>ch[1]['a']</code> 仍为 0，故 <code>fail[2] = 0</code>，完全正确。")])],
    [P("结论：长度为 n 的字符串至多有 n 个本质不同非空回文子串；PAM 总节点数 ≤ n + 2，在线增量构造总时间复杂度 O(n)。")],
    cover="覆盖：回文串上界证明 / 势能分析 / 连边顺序",
    think=[
        ("如果把字符集扩大到 10⁹（整数序列），PAM 的时间和空间复杂度会变成多少？",
         "结论：空间可压至 O(n)，时间变为 O(n log n) 或均摊 O(n)。理由：PAM 总节点数与总转移边数均不超过 n（每个非根节点恰好被一条树边指向），因此用 <code>map&lt;int,int&gt;</code> 存出边时总空间仍为 O(n)，每次查询转移 O(log |Σ|)；若改用哈希表则期望 O(n)。常见错路：仍开二维数组 <code>ch[N][SIGMA]</code> 导致 MLE，或误以为总边数是 O(n²)。"),
    ],
))

SEC.append(WALK(
    "PAM 增量构造落地：强制在线统计以每个位置结尾的回文子串数",
    [P('例题 · 【模板】回文自动机（PAM） · <a href="https://www.luogu.com.cn/problem/P5496" target="_blank" rel="noopener">洛谷 P5496</a> <span class="badge diff">省选-</span> —— 给定长为 n（n ≤ 5×10⁵）的小写字母串，强制在线解密（当前真实字符下标为 <code>(s[i] - \'a\' + lastans) % 26</code>），逐位输出以位置 i 结尾的回文子串个数。')],
    [("① 增量插入核心 <code>extend(c, i)</code> 与 <code>num</code> 维护",
      [C(r'''int get_fail(int u, int pos) {
    while (s[pos - len[u] - 1] != s[pos]) u = fail[u];
    return u;
}

void extend(int c, int pos) {
    s[pos] = c;
    int p = get_fail(last, pos);
    if (!ch[p][c]) {
        int cur = ++tot;
        len[cur] = len[p] + 2;
        fail[cur] = ch[get_fail(fail[p], pos)][c]; // 必须在连边之前
        ch[p][c] = cur;
        num[cur] = num[fail[cur]] + 1;             // Fail 树深度即回文后缀数
    }
    last = ch[p][c];
}''', "核心增量插入与深度递推"),
       DIAG("flow", cap="PAM 增量插入字符 c（位置 pos）执行流程", items=[
           "写入 s[pos] = c，令 u = last",
           {"q": "s[pos - len[u] - 1] == c ?", "yes": "找到父节点 p = u", "no": "u = fail[u] 继续回跳"},
           {"q": "ch[p][c] 是否已存在？", "yes": "直接复用已有节点", "no": "新建 cur = ++tot，len[cur] = len[p] + 2"},
           {"c": "fail[cur] = ch[get_fail(fail[p], pos)][c]; ch[p][c] = cur;", "t": "先挂 fail 再连 ch 边，并更新 num[cur] = num[fail[cur]] + 1"},
           "更新 last = ch[p][c]，输出 num[last]",
       ])],
      [P("以位置 i 结尾的所有回文子串，恰好是 <code>last</code> 沿 <code>fail</code> 链一直跳到偶根 0 所经过的全部非根节点，因此个数就是 Fail 树深度 <code>num[last] = num[fail[last]] + 1</code>。")]),
     ("② 完整程序（含强制在线解密）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;

int ch[MAXN][26], fail[MAXN], len[MAXN], num[MAXN], s[MAXN];
int tot, last;

void init() {
    s[0] = -1;
    len[0] = 0;  fail[0] = 1;
    len[1] = -1; fail[1] = 0;
    tot = 1; last = 0;
}

int get_fail(int u, int pos) {
    while (s[pos - len[u] - 1] != s[pos]) u = fail[u];
    return u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string raw;
    if (!(cin >> raw)) return 0;
    init();
    int n = (int)raw.size(), lastans = 0;
    for (int i = 1; i <= n; ++i) {
        int c = (raw[i - 1] - 'a' + lastans) % 26;
        s[i] = c;
        int p = get_fail(last, i);
        if (!ch[p][c]) {
            int cur = ++tot;
            len[cur] = len[p] + 2;
            fail[cur] = ch[get_fail(fail[p], i)][c];
            ch[p][c] = cur;
            num[cur] = num[fail[cur]] + 1;
        }
        last = ch[p][c];
        lastans = num[last];
        cout << lastans << (i == n ? '\n' : ' ');
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P5496）")],
      [P("时间 O(n)，空间约 60 MB（<code>5×10⁵ × 26 × 4</code> 字节为主）。注意哨兵 <code>s[0] = -1</code> 与 0..25 的字符值互不相等，防止 <code>pos - len[u] - 1 == 0</code> 时误匹配。")]),
    ],
    [P("竞赛用法：题目出现「强制在线」「以每个位置结尾的回文个数」「本质不同回文串数」时直接套 PAM 模板，时间 O(n)，最容易踩的坑是连边与算 <code>fail</code> 的先后顺序以及哨兵未设成非法字符。")],
    cover="覆盖：洛谷 P5496 / PAM 在线构造",
    tags=["模型：PAM 在线构造", "O(n)", "坑：先算 fail 再连 ch"],
    think=[
        ("如果在 P5496 中把哨兵 <code>s[0]</code> 设成 0（忘记赋值为 -1），输入字符串以 <code>'a'</code> 开头会发生什么？",
         "结论：立刻输出错误答案（WA），甚至产生非法长度的回文节点。理由：字符 <code>'a'</code> 映射为数字 0，当 <code>i = 1</code> 时在偶根 <code>u = 0</code> 处检查 <code>s[1 - 0 - 1] == s[1]</code> 即 <code>s[0] == 0</code> 会误判匹配成功，于是在偶根下凭空造出长度为 2 的回文串，导致后续所有 <code>len</code> 和 <code>num</code> 错位。常见错路：只把 <code>s</code> 全局默认清零而不单独设 <code>s[0] = -1</code>。"),
    ],
))

# ================================================================ 主题 2：Fail 树汇总频次与 trans 指针
SEC.append(INTRO(
    "PAM 进阶：Fail 树频次汇总、trans 指针与 Manacher 选型对比",
    what=[P("在构造 PAM 时，若每次插入都在当前节点执行 <code>cnt[last]++</code>，记录的只是「该回文串作为<b>某前缀最长回文后缀</b>出现的次数」，而非总出现次数。因为节点 u 每次出现时，它的所有真回文后缀（即 Fail 树上的全部祖先）也必然同步出现一次，所以真正的出现次数等于 <b>Fail 树子树和</b>。此外，若题面涉及「长度不超过一半的最长回文后缀」（如双倍回文），可同步维护第二条失配指针 <code>trans[u]</code>。")],
    can=[L(["倒序遍历节点编号 <code>tot..2</code> 执行 <code>cnt[fail[i]] += cnt[i]</code>，O(n) 完成所有本质不同回文串的出现频次汇总，无需显式建图或 DFS；",
            "维护 <code>trans[u]</code>（指向长度 ≤ len[u]/2 的最长回文后缀），均摊 O(1) 判断双倍回文、构造回文划分 DP；",
            "明确与 Manacher 的分工：只求最长回文或回文半径选 Manacher（常数小、空间 O(n)）；涉及本质不同回文、出现次数或回文后缀链结构必选 PAM。"])],
    frame=[C(r'''// 1) Fail 树自底向上汇总频次（节点编号天然满足 fail[i] < i）
for (int i = tot; i >= 2; --i) {
    cnt[fail[i]] += cnt[i];
}

// 2) 维护半长指针 trans[cur]（长度 <= len[cur] / 2 的最长回文后缀）
if (len[cur] <= 2) trans[cur] = fail[cur];
else {
    int t = trans[p];
    while (s[pos - len[t] - 1] != c || (len[t] + 2) * 2 > len[cur]) t = fail[t];
    trans[cur] = ch[t][c];
}''', "Fail 树汇总与 trans 指针骨架"),
           DIAG("compare", cap="Manacher 与 回文自动机（PAM）能力对比",
                left=("Manacher 算法", [
                    "时间 O(n)，空间仅需 O(n) 几个一维数组",
                    "求出以每个位置为中心的最大回文半径 d[i]",
                    "无法直接去重，难以统计本质不同回文串与各自出现次数",
                ]),
                right=("回文自动机（PAM）", [
                    "时间 O(n)，空间 O(n · |Σ|)",
                    "天然去重，节点一一对应全部本质不同回文串",
                    "沿 Fail 树可 O(n) 统计每个回文串的出现次数、维护 trans 指针",
                ]))],
    cover="覆盖：Fail 树拓扑序 / trans 指针 / 与 Manacher 对比",
))

SEC.append(DERIVE(
    "为什么倒序循环等价于 Fail 树拓扑序，以及 trans 指针的均摊复杂度",
    [P("问题：不建 Fail 树的邻接表，直接写 <code>for (int i = tot; i &gt;= 2; --i) cnt[fail[i]] += cnt[i];</code> 一定不会漏算吗？维护 <code>trans[cur]</code> 时不断跳 <code>fail</code> 会不会超时？")],
    [("① 节点编号单调性保证天然拓扑序",
      [P("每个非根节点 <code>cur</code> 的 <code>fail[cur]</code> 要么是根（0 或 1），要么是此前早已创建好的已有节点，因此严格满足 <code>fail[i] &lt; i</code>（对任意 <code>i ≥ 2</code>）。倒序从 <code>tot</code> 扫描到 <code>2</code> 时，任意节点的全部儿子必然排在它后面并已累加完毕。")],
      [P("验证：对 <code>\"ababa\"</code>，节点 6（<code>\"ababa\"</code>）的 <code>fail</code> 为节点 5（<code>\"aba\"</code>），节点 5 的 <code>fail</code> 为节点 2（<code>\"a\"</code>）；倒序累加依次把 6 汇入 5、5 汇入 2，得到 <code>cnt[\"aba\"] = 2</code>、<code>cnt[\"a\"] = 3</code>，完全准确。")]),
     ("② <code>trans[cur]</code> 从 <code>trans[p]</code> 继承而非从 <code>fail[cur]</code> 重头跳",
      [P("因为 <code>cur = c + p + c</code>，所以 <code>cur</code> 的任意长度不超过一半的回文后缀（除单字符外）去掉两端字符 c 后，必为 <code>p</code> 的回文后缀，且长度不超过 <code>(len[p] + 2)/2 - 2 &lt; len[p]/2</code>，一定落在 <code>trans[p]</code> 的 Fail 链上。因此从 <code>t = trans[p]</code> 起跳既不会漏解，又使 <code>trans</code> 深度单次至多增 1，均摊 O(1)。")],
      [P("验证：当 <code>len[cur] = 4</code> 且为 <code>\"aaaa\"</code> 时，<code>p = \"aa\"</code>，<code>trans[p] = \"a\"</code>（len=1），加两端后长度 3 的两倍为 6 &gt; 4，跳一次 <code>fail</code> 到偶根 0，加两端得 <code>\"aa\"</code>（len=2），恰好满足 <code>2 × 2 = 4</code>。")])],
    [P("结论：倒序遍历 <code>tot..2</code> 是 Fail 树的合法逆拓扑序；<code>trans[cur]</code> 从 <code>trans[p]</code> 出发沿 <code>fail</code> 回退，总复杂度仍为 O(n)。")],
    cover="覆盖：逆拓扑序证明 / trans 均摊 O(1)",
))

SEC.append(WALK(
    "用法 · Fail 树频次汇总：最大化「回文串长度 × 出现次数」",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3649" target="_blank" rel="noopener">洛谷 P3649 [APIO2014] 回文串</a> <span class="badge diff">省选-</span> —— 给定长为 n（n ≤ 3×10⁵）的小写字母串，求所有回文子串中「出现次数 × 长度」的最大值。')],
    [("① 构造 PAM 时打点计数 + 倒序沿 Fail 树汇总",
      [C(r'''// 插入每个位置后，只给当前最长回文后缀打 +1 标记
last = ch[p][c];
cnt[last]++;

// 全部插入完毕后，沿 Fail 树自底向上汇总
long long ans = 0;
for (int i = tot; i >= 2; --i) {
    cnt[fail[i]] += cnt[i];
    ans = max(ans, 1LL * cnt[i] * len[i]);
}''', "频次打点与 Fail 树汇总")],
      [P("不在插入过程中沿 Fail 链暴力加 1（那样最坏 O(n²)），而是延迟到建树结束后按编号倒序一次性向上汇总，把总代价压回 O(n)。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 300005;

int ch[MAXN][26], fail[MAXN], len[MAXN], cnt[MAXN], s[MAXN];
int tot, last;

void init() {
    s[0] = -1;
    len[0] = 0;  fail[0] = 1;
    len[1] = -1; fail[1] = 0;
    tot = 1; last = 0;
}

int get_fail(int u, int pos) {
    while (s[pos - len[u] - 1] != s[pos]) u = fail[u];
    return u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string str;
    if (!(cin >> str)) return 0;
    init();
    int n = (int)str.size();
    for (int i = 1; i <= n; ++i) {
        int c = str[i - 1] - 'a';
        s[i] = c;
        int p = get_fail(last, i);
        if (!ch[p][c]) {
            int cur = ++tot;
            len[cur] = len[p] + 2;
            fail[cur] = ch[get_fail(fail[p], i)][c];
            ch[p][c] = cur;
        }
        last = ch[p][c];
        cnt[last]++;
    }
    long long ans = 0;
    for (int i = tot; i >= 2; --i) {
        cnt[fail[i]] += cnt[i];
        ans = max(ans, 1LL * cnt[i] * len[i]);
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P3649）")],
      [P("当串为全 <code>'a'</code> 时，<code>cnt[i] × len[i]</code> 最大可达 n²/4 ≈ 2.25×10¹⁰，超过 <code>int</code> 上限，因此相乘前必须转成 <code>long long</code>（<code>1LL * cnt[i] * len[i]</code>）。")])],
    [P("竞赛用法：凡是要统计「每个本质不同回文串的出现次数」「按长度分组计数回文子串」，都采用「插入时 <code>cnt[last]++</code> + 结束后倒序汇总」的标准套路，总时间 O(n)。")],
    cover="覆盖：Fail 树频次汇总 / 洛谷 P3649",
    tags=["模型：PAM Fail树汇总", "O(n)", "坑：乘积开 long long"],
    think=[
        ("在 P3649 的倒序汇总中，如果把循环下界误写成 <code>i &gt;= 0</code> 或 <code>i &gt;= 1</code>，会影响最终答案吗？",
         "结论：若仅在 <code>i &gt;= 2</code> 更新 <code>ans</code> 但对 0/1 做累加，可能导致 <code>len[1] = -1</code> 干扰或把偶根累加到奇根；更危险的是若在循环内同时更新 <code>ans</code>，虽然 <code>len[0] = 0</code>、<code>len[1] = -1</code> 不会比正数大，但一旦题目求最小值或取模乘积，就会把两个虚构根节点混进真实回文串里导致 WA。常见错路：遍历所有回文节点时从 0 或 1 开始，忘记真实回文节点编号从 2 起。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（自环死循环）：</b>新建节点时先写 <code>ch[p][c] = cur</code> 再求 <code>fail[cur]</code>，导致奇根 1 下的单字符节点 <code>fail[cur] == cur</code>，程序直接 TLE 死循环。",
    "<b>错 2（哨兵冲突）：</b>未把 <code>s[0]</code> 设为非法值（如 <code>-1</code>），当字符按 <code>c - 'a'</code> 存为 0..25 时，<code>s[0] == 0</code> 会与字符 <code>'a'</code> 误匹配。",
    "<b>错 3（数组大小与多组清空）：</b>节点数最多为 <code>n + 2</code>，数组至少开 <code>n + 5</code>；多测题不能用 <code>memset(ch, 0, sizeof ch)</code>，只能清 <code>0..tot</code> 的 <code>ch/fail/len/cnt</code>。",
    "<b>错 4（真实节点编号范围）：</b>节点 0 和 1 分别是偶根与奇根，统计本质不同回文串个数是 <code>tot - 1</code>，枚举真实回文串必须从 <code>2</code> 到 <code>tot</code>。",
]))

SEC.append(REPRO(
    "关掉页面，从 <code>init()</code>、<code>get_fail()</code>、<code>extend()</code> 三段独立默写 PAM，并手绘串 <code>\"abbaabba\"</code> 的节点 <code>len</code>、<code>fail</code>、<code>trans</code> 表逐一核对。",
    "写一个 O(n³) 暴力统计回文子串的程序，随机生成长度 1~30、字符集 <code>{a, b}</code> 的串对拍 2000 组，验证 <code>tot - 1</code>、每个位置 <code>num[last]</code> 与每个串的 <code>cnt</code> 完全一致。",
))

M = MATH("数学补给：本质不同回文串上界与空间估算", [
    P("<b>本质不同回文串定理</b>：长度为 n 的字符串至多有 n 个本质不同的非空回文子串。证明的关键在于：固定右端点 i，设最长回文后缀为 S[l..i]，任意更短回文后缀 S[k..i]（l &lt; k）关于中心 (l+i)/2 的镜像串 S[l..l+i-k] 必已出现在前缀 S[1..i-1] 中，故每个右端点至多贡献 1 个全新回文串。全 <code>'a'</code> 串恰好取到等号（长度为 1..n 各 1 个）。"),
    P("<b>内存精确估算</b>：当 n = 5×10⁵、|Σ| = 26 时，<code>ch[500005][26]</code> 占 <code>500005 × 26 × 4 ≈ 52.0 MB</code>，加上 <code>fail/len/cnt/num/trans/s</code> 约 12 MB，总计约 64 MB；若 n = 10⁶（如 P1659），总内存约 120 MB，应避免同时开多余的无用数组（如不用的 <code>num</code>/<code>trans</code>）。"),
])

CHECK = [
    "能不看代码说出 PAM 偶根 0（len=0, fail=1）与奇根 1（len=-1, fail=0）的设计目的。",
    "能独立证明本质不同回文子串 ≤ n，以及新建节点时必须「先算 fail 再连 ch」的原因。",
    "能区分何时用 Manacher、何时用 PAM，并熟练写出 Fail 树倒序汇总与 <code>trans</code> 指针维护。",
]

CH1 = CH(
    "[国家集训队] 拉拉队排练", "P1659", "省选-", "https://www.luogu.com.cn/problem/P1659",
    [P("给定长为 n（n ≤ 10⁶）的小写字母串与正整数 K（K ≤ 10¹²）。将所有<b>长度为奇数</b>的回文子串按长度降序排列，求前 K 个的长度乘积对 <code>19930726</code> 取模；若总数不足 K 则输出 <code>-1</code>。")],
    sample="输入：\n5 3\nababa\n\n输出：\n45",
    hint=["PAM 汇总完每个节点的出现次数 <code>cnt[i]</code> 后，把所有奇数长度节点的 <code>cnt[i]</code> 累加到桶 <code>bucket[len[i]]</code> 中。",
          "从大到小枚举奇数长度 L，每次取 <code>take = min(K, bucket[L])</code> 个，用快速幂乘入 <code>L^take mod 19930726</code>。"],
    idea=["对原串建 PAM 并倒序沿 Fail 树累加得到每个本质不同回文串的出现次数 <code>cnt[i]</code>。",
          "遍历 <code>i = 2..tot</code>，若 <code>len[i]</code> 为奇数，令 <code>bucket[len[i]] += cnt[i]</code>（注意 <code>bucket</code> 开 <code>long long</code>，全同字符时总次数可达 O(n²)）。",
          "从最大不超过 n 的奇数开始步长 -2 向下贪心选取，结合快速幂计算乘积，总时间 O(n)，空间约 118 MB（精简掉不用的数组即可稳过 128 MB）。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
const long long MOD = 19930726;

int ch[MAXN][26], fail[MAXN], len[MAXN], cnt[MAXN];
char s[MAXN];
long long bucket[MAXN];
int tot, last;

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

int get_fail(int u, int pos) {
    while (s[pos - len[u] - 1] != s[pos]) u = fail[u];
    return u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    long long k;
    if (!(cin >> n >> k)) return 0;
    string str;
    cin >> str;
    s[0] = '#';
    len[0] = 0;  fail[0] = 1;
    len[1] = -1; fail[1] = 0;
    tot = 1; last = 0;
    for (int i = 1; i <= n; ++i) {
        s[i] = str[i - 1];
        int c = s[i] - 'a';
        int p = get_fail(last, i);
        if (!ch[p][c]) {
            int cur = ++tot;
            len[cur] = len[p] + 2;
            fail[cur] = ch[get_fail(fail[p], i)][c];
            ch[p][c] = cur;
        }
        last = ch[p][c];
        cnt[last]++;
    }
    for (int i = tot; i >= 2; --i) {
        cnt[fail[i]] += cnt[i];
        if (len[i] & 1) bucket[len[i]] += cnt[i];
    }
    long long ans = 1;
    for (int L = (n & 1 ? n : n - 1); L >= 1 && k > 0; L -= 2) {
        if (!bucket[L]) continue;
        long long take = min(k, bucket[L]);
        ans = ans * qpow(L, take) % MOD;
        k -= take;
    }
    cout << (k > 0 ? -1 : ans) << '\n';
    return 0;
}''',
    explain=[("char s[MAXN]; s[0] = '#';", "用 char 存原串省下 3 MB 空间，哨兵 '#' 与小写字母互不相等"),
             ("if (len[i] & 1) bucket[len[i]] += cnt[i];", "只统计奇数长度回文串，按长度分桶"),
             ("qpow(L, take)", "一次乘入全部 take 个长度为 L 的回文串，避免对 K ≤ 10¹² 逐个循环")],
    pitfalls=["K 高达 10¹² 且某长度的总出现次数可超 int 范围，<code>k</code> 与 <code>bucket</code> 必须开 <code>long long</code>。",
              "当 n = 10⁶ 时 <code>ch[MAXN][26]</code> 已占 ~104 MB，切勿再额外开未使用的 <code>num</code>/<code>trans</code> 数组导致 MLE。"],
)

CH2 = CH(
    "[SHOI2011] 双倍回文", "P4287", "省选-", "https://www.luogu.com.cn/problem/P4287",
    [P("若字符串 x 能写成 <code>w w^R w w^R</code>（其中 <code>w^R</code> 为 w 的翻转，且 w 非空），则称 x 为双倍回文。给定长为 n（n ≤ 5×10⁵）的小写字母串，求最长的双倍回文子串长度。")],
    sample="输入：\n16\ngggabaabaabagg\n\n输出：\n12",
    hint=["双倍回文等价于：长度为 4 的倍数、本身是回文串，且存在一个长度恰好等于自身一半的回文后缀。",
          "在 PAM 上维护 <code>trans[u]</code>（长度 ≤ len[u]/2 的最长回文后缀），最后扫一遍所有节点即可。"],
    idea=["若 u 是双倍回文，则 <code>len[u] % 4 == 0</code>，且其左半段与右半段均是长度为 <code>len[u]/2</code> 的回文串，即存在长度为 <code>len[u]/2</code> 的回文后缀。",
          "建 PAM 时同步维护 <code>trans[cur]</code>：当 <code>len[cur] ≤ 2</code> 时 <code>trans[cur] = fail[cur]</code>；否则从 <code>t = trans[p]</code> 沿 <code>fail</code> 上跳，直到 <code>s[i - len[t] - 1] == c</code> 且 <code>(len[t] + 2) * 2 ≤ len[cur]</code>，令 <code>trans[cur] = ch[t][c]</code>。",
          "最后遍历 <code>i = 2..tot</code>，只要满足 <code>len[i] % 4 == 0 &amp;&amp; len[trans[i]] * 2 == len[i]</code> 就更新答案，总时间 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;

int ch[MAXN][26], fail[MAXN], len[MAXN], trans[MAXN];
char s[MAXN];
int tot, last;

int get_fail(int u, int pos) {
    while (s[pos - len[u] - 1] != s[pos]) u = fail[u];
    return u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    string str;
    if (!(cin >> n >> str)) return 0;
    s[0] = '#';
    len[0] = 0;  fail[0] = 1;
    len[1] = -1; fail[1] = 0;
    tot = 1; last = 0;
    for (int i = 1; i <= n; ++i) {
        s[i] = str[i - 1];
        int c = s[i] - 'a';
        int p = get_fail(last, i);
        if (!ch[p][c]) {
            int cur = ++tot;
            len[cur] = len[p] + 2;
            fail[cur] = ch[get_fail(fail[p], i)][c];
            ch[p][c] = cur;
            if (len[cur] <= 2) {
                trans[cur] = fail[cur];
            } else {
                int t = trans[p];
                while (s[i - len[t] - 1] != s[i] || (len[t] + 2) * 2 > len[cur])
                    t = fail[t];
                trans[cur] = ch[t][c];
            }
        }
        last = ch[p][c];
    }
    int ans = 0;
    for (int i = 2; i <= tot; ++i) {
        if (len[i] % 4 == 0 && len[trans[i]] * 2 == len[i])
            ans = max(ans, len[i]);
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("if (len[cur] <= 2) trans[cur] = fail[cur];", "长度为 1 或 2 时，最长真回文后缀的长度恰好不超过一半"),
             ("(len[t] + 2) * 2 > len[cur]", "在 t 两端扩展后长度不能超过 len[cur]/2"),
             ("len[i] % 4 == 0 && len[trans[i]] * 2 == len[i]", "判定 w 为非空串且前后两半均为回文")],
    pitfalls=["忘记判断 <code>len[i] % 4 == 0</code>，会把形如 <code>\"abaaba\"</code>（长 6，前半 <code>\"aba\"</code> 为奇回文）误判为双倍回文。",
              "若在更新 <code>trans[cur]</code> 时误从 <code>fail[cur]</code> 开始暴力跳 <code>fail</code>，最坏情况（如串 <code>\"aaaa...\"</code>）会退化到 O(n²) 超时。"],
)

LESSONS = [LESSON(
    37, "回文自动机（PAM / 回文树）",
    "掌握 PAM 的双根结构、均摊 O(n) 增量构造、Fail 树频次汇总与 trans 指针维护。",
    80, ["PAM", "回文树", "回文子串计数"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 回文树（PAM）", "《算法竞赛进阶指南》字符串专题"],
)]
