# -*- coding: utf-8 -*-
"""第 36 节 · 后缀自动机（SAM）与广义 SAM"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("本节讲字符串算法体系中最强大的线性结构——<b>后缀自动机（Suffix Automaton，SAM）</b>及其多串扩展<b>广义 SAM</b>。它用至多 $2n-1$ 个状态和 $3n-4$ 条转移边浓缩了一个字符串的全部 $O(n^2)$ 个子串，把出现次数统计、本质不同子串计数、字典序第 $K$ 小子串和多串匹配全部压缩到 $O(n)$ 级别。"))
SEC.append(Q("理解 SAM 的核心是同时看清它的两张图：按字符前进的<b>转移 DAG</b>（每条从根出发的路径一一对应一个本质不同子串）和按 <code>endpos</code> 包含关系连边的<b>Parent 树</b>（每个节点的子树规模就是该类子串在原串中的精确出现次数）。"))

# ================================================================ 主题 1：后缀自动机（SAM）
SEC.append(INTRO(
    "后缀自动机（SAM）：endpos 等价类、Parent 树与在线线性构造",
    what=[P("对字符串 $S$ 的任意非空子串 $t$，定义 <code>endpos(t)</code> 为 $t$ 在 $S$ 中所有出现的<b>结束位置集合</b>。把 <code>endpos</code> 完全相同的子串归入同一个等价类，每个等价类就是 SAM 的一个状态节点 $u$。SAM 由两套边叠合而成：字符转移边 <code>ch[u][c]</code> 构成有向无环图（转移 DAG），后缀链接 <code>link[u]</code> 指向包含 <code>endpos(u)</code> 的最小真超集等价类，反向连边构成以初始状态 <code>1</code> 为根的 <b>Parent 树</b>。")],
    can=[L([
        "<b>线性点数与线性在线构建</b>：对长为 $n$ 的字符串，状态数严格 $\\le 2n - 1$，边数 $\\le 3n - 4$，逐字符增量插入总时间 $O(n)$（字符集 $\\Sigma = 26$）；",
        "<b>子串全家桶查询</b>：状态 $u$ 涵盖长度连续的后缀集合 $[len[link[u]] + 1, len[u]]$；本质不同子串数 $= \\sum (len[u] - len[link[u]])$；Parent 树子树和 <code>sz[u]</code> 为出现次数；转移 DAG 上 DP 可求第 $K$ 小子串。",
    ])],
    frame=[
        C(r'''int ch[MAXN * 2][26], link[MAXN * 2], len[MAXN * 2], sz[MAXN * 2];
int tot = 1, last = 1; // 初始状态（空串）编号为 1，len[1] = 0, link[1] = 0

void extend(int c) {
    int cur = ++tot, p = last;
    len[cur] = len[p] + 1;
    sz[cur] = 1; // 只有新建实节点代表前缀终点，克隆节点 sz 初值为 0
    for (; p && !ch[p][c]; p = link[p]) ch[p][c] = cur;
    if (!p) {
        link[cur] = 1;
    } else {
        int q = ch[p][c];
        if (len[q] == len[p] + 1) {
            link[cur] = q;
        } else {
            int nq = ++tot;
            len[nq] = len[p] + 1;
            memcpy(ch[nq], ch[q], sizeof(ch[q]));
            link[nq] = link[q];
            for (; p && ch[p][c] == q; p = link[p]) ch[p][c] = nq;
            link[q] = link[cur] = nq;
        }
    }
    last = cur;
}''', "SAM 在线增量构建 extend(c) 最小核心骨架（22 行）"),
        T(["数组", "含义与规模（需开 2n）"], [
            ["<code>ch[u][26]</code>", "转移 DAG 的字符出边；大字符集时改用 <code>map&lt;int, int&gt;</code>"],
            ["<code>len[u]</code>", "状态 <code>u</code> 等价类中最长子串的长度；最短长度恒为 <code>len[link[u]] + 1</code>"],
            ["<code>link[u]</code>", "Parent 树上的父节点（后缀链接），恒满足 <code>len[link[u]] &lt; len[u]</code>"],
            ["<code>sz[u]</code>", "<code>|endpos(u)|</code> 即出现次数：新建 <code>cur</code> 置 1、克隆 <code>nq</code> 置 0，建完后在 Parent 树自底向上累加"],
        ]),
        DIAG("mtree", cap="串 S = \"abcb\" 的 Parent 树与 endpos 集合划分（含克隆节点 6）",
             root={"t": "1:空(l=0)", "kids": [
                 {"t": "2:a {1}", "e": "l=1"},
                 {"t": "6:b {2,4}", "e": "l=1", "kids": [
                     {"t": "3:ab {2}", "e": "l=2"},
                     {"t": "5:abcb..cb {4}", "e": "l=4"},
                 ]},
                 {"t": "4:abc..c {3}", "e": "l=3"},
             ]},
             note="插入第 2 个 'b' 时，原状态 3({ab,b}, endpos={2}) 被拆出克隆点 6({b}, endpos={2,4})；同一父节点的儿子 endpos 两两不相交"),
    ],
    cover="覆盖：endpos 与 Parent 树 / extend 骨架 / 样例图解",
    think=[
        ("统计各等价类出现次数时，为什么新建实节点 cur 的 sz[cur] 初值设为 1，而克隆节点 nq 的 sz[nq] 初值必须设为 0（不能复制 sz[q]）？",
         "结论：因为每个原串前缀唯一对应一个实节点 cur，克隆节点 nq 并不代表任何新的原串前缀终点，若复制 sz[q] 会导致 Parent 树累加时重复计算出现次数。理由：在 Parent 树中，节点 u 的 endpos 集合等于它所有子节点的 endpos 之无交并（若 u 自身含某个原串前缀再额外多 1 个位置）。被拆开的 q 与新前缀 cur 都挂在 nq 下方成为 nq 的儿子，q 原先代表的那些前缀终点依然完整留在 q 的子树里；汇总时 nq 会从儿子 q 和 cur 处自动收齐全部出现次数，若再给 nq 赋非零初值就会平白多算一遍。常见错路：复制 q 信息时顺手把 sz[nq] = sz[q] 也抄过去，导致次数翻倍 WA。"),
    ],
))

SEC.append(DERIVE(
    "SAM 核心推导：endpos 嵌套定理与 extend(c) 三分支的必然性",
    [P("问题：长度为 $n$ 的字符串最多有 $O(n^2)$ 个子串，如何在每末尾追加一个字符时，只用均摊 $O(1)$ 的代价同时维护转移 DAG 与 Parent 树，并保证总点数不超过 $2n - 1$？")],
    [("① endpos 嵌套性质与连续长度段",
      [P("任取两个非空子串 $u, v$（设 $|u| \\le |v|$）：若它们有公共结束位置 $r$，则两串都在位置 $r$ 结束，短串 $u$ 必然是长串 $v$ 的后缀，进而 $v$ 每出现一次 $u$ 也随之出现一次，即 $\\text{endpos}(v) \\subseteq \\text{endpos}(u)$。因此任意两个 <code>endpos</code> 集合<b>要么互不相交，要么真包含</b>——这直接保证了后缀链接 <code>link</code> 构成一棵树（Parent 树），且同一状态内的子串是某个最长串的若干连续长度后缀，长度范围恰为 $[len[link[u]] + 1, len[u]]$。")],
      [P("验证：对 <code>\"abcb\"</code> 的状态 5（最长串 <code>\"abcb\"</code>，<code>link[5] = 6(\"b\")</code>），其包含子串长度范围为 $[1+1, 4] = [2, 4]$，即 <code>\"cb\", \"bcb\", \"abcb\"</code>，三者 <code>endpos</code> 均为 <code>{4}</code>。")]),
     ("② extend(c) 增量维护的三分支分类",
      [P("在原串末尾追加字符 <code>c</code>，新建代表新整串的状态 <code>cur</code>（<code>len[cur] = len[last] + 1</code>）。从 <code>p = last</code> 沿 <code>link</code> 向上跳，依次考察原串的所有后缀：凡是尚无 <code>c</code> 转移的 <code>p</code>，说明 <code>p + c</code> 是全新出现的子串（<code>endpos = {n}</code>），直接连边 <code>ch[p][c] = cur</code>。循环停下只有三种可能：")],
      [L([
          "<b>情况 A（<code>p == 0</code>）：</b>所有旧后缀后接 <code>c</code> 都不曾出现（<code>c</code> 是新字符），<code>link[cur] = 1</code>；",
          "<b>情况 B（<code>len[q] == len[p] + 1</code>，其中 <code>q = ch[p][c]</code>）：</b>状态 <code>q</code> 中的最长串恰为 <code>p</code> 的最长串加 <code>c</code>，故 <code>q</code> 内<b>所有</b>子串都是新前缀的后缀，直接令 <code>link[cur] = q</code>；",
          "<b>情况 C（<code>len[q] &gt; len[p] + 1</code>）：</b>状态 <code>q</code> 中只有长度 $\\le len[p] + 1$ 的串在末尾多出了新结束位置，更长的串没有！因此必须克隆节点 <code>nq</code>（<code>len[nq] = len[p] + 1</code>，继承 <code>q</code> 的出边与 <code>link</code>），将 <code>link[q]</code> 和 <code>link[cur]</code> 均改为 <code>nq</code>，并把沿 <code>link</code> 向上所有指向 <code>q</code> 的 <code>c</code> 边重定向到 <code>nq</code>。",
      ])]),
     ("③ 点数上界 2n - 1 与线性复杂度",
      [P("前两个字符各只建 1 个节点（不可能触发拆点），从第 3 个字符起每次 <code>extend</code> 最多新建 1 个 <code>cur</code> 和 1 个克隆点 <code>nq</code>，故对 $n \\ge 2$ 总状态数严格 $\\le 1 + 2 + 2(n - 2) = 2n - 1$。通过分析重定向循环每次推进都会严格缩小 <code>len[link[last]]</code>，可证总边数 $\\le 3n - 4$ 且总构建时间为严格 $O(n)$。")],
      [P("验证：极值串 <code>\"abbb...b\"</code>（1 个 <code>'a'</code> 加 $n-1$ 个 <code>'b'</code>）恰好达到 $2n - 1$ 个状态（例如 $n = 4$ 的 <code>\"abbb\"</code> 有 7 个状态），因此数组必须开 <code>2 * MAXN</code>。")])],
    [P("结论：依托 <code>endpos</code> 嵌套树形结构，在线算法 <code>extend(c)</code> 通过三种精确分类，在 $O(n)$ 时间与 $\\le 2n - 1$ 状态内建成后缀自动机。")],
    cover="覆盖：endpos 嵌套定理 / extend 三分支 / 2n-1 上界",
    think=[
        ("在情况 C 拆出克隆节点 nq 时，为什么必须用循环 for (; p && ch[p][c] == q; p = link[p]) ch[p][c] = nq; 把指向 q 的边重定向到 nq，如果不重定向会破坏什么？",
         "结论：不重定向会导致从根走某条路径进入 q 后，匹配到的子串长度超过原本应有的 len，甚至破坏「每个状态子串长度落在 [len[link]+1, len]」的不变量，直接 WA。理由：原本从 p 及更浅祖先经字符 c 走到的子串长度都 <= len[p] + 1，拆点后这批短串已经从 q 剥离并归属于新状态 nq（q 现在只保留长度 >= len[p] + 2 的长串）。若 p 的 c 边仍然指着 q，就会让短串错误落入长串等价类 q 中，既错乱后续转移，也破坏 Parent 树与转移 DAG 的一一对应。常见错路：只改了当前 p 的 ch[p][c] = nq，忘了继续沿 link[p] 向上改完所有指向 q 的祖先。"),
    ],
))

SEC.append(WALK(
    "SAM 落地：求所有出现次数大于 1 的子串中「次数 × 长度」最大值",
    [P('例题 · 【模板】后缀自动机（SAM） · <a href="https://www.luogu.com.cn/problem/P3804" target="_blank" rel="noopener">洛谷 P3804</a> <span class="badge diff">提高+/省选-</span> —— 给定只含小写字母的字符串 $S$（$|S| \\le 10^6$），求所有出现次数不为 1 的子串中，「出现次数 $\\times$ 子串长度」的最大值。')],
    [("① 桶排序拓扑汇总 sz[u] 与执行流程",
      [C(r'''// 按 len[u] 计数排序，ord[tot..1] 即 Parent 树自底向上拓扑序
for (int i = 1; i <= tot; i++) cnt[len[i]]++;
for (int i = 1; i <= n; i++) cnt[i] += cnt[i - 1];
for (int i = 1; i <= tot; i++) ord[cnt[len[i]]--] = i;

long long ans = 0;
for (int i = tot; i >= 1; i--) {
    int u = ord[i];
    sz[link[u]] += sz[u];
    if (sz[u] > 1) ans = max(ans, 1LL * sz[u] * len[u]);
}''', "免建邻接表，按 len 桶排序 O(n) 统计所有等价类出现次数"),
       DIAG("flow", cap="SAM 增量建图 extend(c) 与桶排序汇总执行流程", items=[
           "新建 cur，len[cur] = len[last] + 1，sz[cur] = 1；沿 link 补齐 ch[p][c] = cur",
           {"q": "跳到 p == 0 ？", "yes": "link[cur] = 1", "no": "取 q = ch[p][c]，判断 len[q] == len[p] + 1"},
           {"q": "len[q] == len[p] + 1 ？", "yes": "link[cur] = q（无须拆点）", "no": "拆出克隆点 nq，复制转移与 link，重定向 ch[p][c]=nq"},
           "全串插完后按 len[u] 桶排序得 ord[]，倒序累加 sz[link[u]] += sz[u] 并更新 max(sz[u]*len[u])",
       ])],
      [P("同一等价类 <code>u</code> 中所有子串出现次数都等于 <code>sz[u]</code>，因此使 <code>次数 × 长度</code> 最大的必然是该等价类中最长的那一个串（长度 <code>len[u]</code>）。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int ch[MAXN * 2][26], link[MAXN * 2], len[MAXN * 2], sz[MAXN * 2];
int cnt[MAXN], ord[MAXN * 2];
int tot = 1, last = 1;

void extend(int c) {
    int cur = ++tot, p = last;
    len[cur] = len[p] + 1;
    sz[cur] = 1;
    for (; p && !ch[p][c]; p = link[p]) ch[p][c] = cur;
    if (!p) {
        link[cur] = 1;
    } else {
        int q = ch[p][c];
        if (len[q] == len[p] + 1) {
            link[cur] = q;
        } else {
            int nq = ++tot;
            len[nq] = len[p] + 1;
            memcpy(ch[nq], ch[q], sizeof(ch[q]));
            link[nq] = link[q];
            for (; p && ch[p][c] == q; p = link[p]) ch[p][c] = nq;
            link[q] = link[cur] = nq;
        }
    }
    last = cur;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    int n = (int)s.size();
    for (char ch_c : s) extend(ch_c - 'a');

    for (int i = 1; i <= tot; i++) cnt[len[i]]++;
    for (int i = 1; i <= n; i++) cnt[i] += cnt[i - 1];
    for (int i = 1; i <= tot; i++) ord[cnt[len[i]]--] = i;

    long long ans = 0;
    for (int i = tot; i >= 1; i--) {
        int u = ord[i];
        sz[link[u]] += sz[u];
        if (sz[u] > 1) ans = max(ans, 1LL * sz[u] * len[u]);
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17，数组开 2*MAXN）")],
      [P("时间复杂度 $O(n)$，空间复杂度 $O(26 \\cdot 2n)$（约 240 MB）；对样例 <code>\"abab\"</code>，子串 <code>\"ab\"</code> 出现 2 次、长度 2，输出 <code>4</code>。")])],
    [P("竞赛用法：见到「子串出现次数 × 长度」「本质不同子串」「第 K 小子串」「子串 LCS」，优先考虑 SAM；记住 <code>MAXN * 2</code>、克隆点 <code>sz = 0</code>、按 <code>len</code> 桶排序三大要点。")],
    cover="覆盖：洛谷 P3804 / SAM 模板与桶排序汇总",
    tags=["模型：子串频次与长度最值", "O(n)", "坑：2n 空间与克隆点 sz=0"],
    think=[
        ("为什么按 len[u] 从小到大做一次计数排序得到 ord[1..tot]，倒序遍历 ord[tot..1] 就同时是 Parent 树和转移 DAG 两个图的合法逆拓扑序？",
         "结论：因为 Parent 树和转移 DAG 的所有有向边都严格满足起点 len 小于终点 len。理由：在 Parent 树中，link[u] 代表 u 中最短串删去首字符后的真后缀等价类，必有 len[link[u]] < len[u]；在转移 DAG 中，从 u 经字符边 c 到达 v = ch[u][c] 时，u 的最长串拼上 c 属于 v，故必有 len[v] >= len[u] + 1 > len[u]。因此按 len 升序排列节点后，任意一条 Parent 树边或转移边都从排位靠前指向靠后，倒序扫描天然满足先算完所有后继/子节点再算当前节点，零递归零爆栈。常见错路：直接倒序扫编号 tot..1 代替 ord[]——这是错的，因为克隆节点 nq 编号比 q 大但 len[nq] < len[q]。"),
    ],
))

# ================================================================ 主题 2：广义后缀自动机（广义 SAM）
SEC.append(INTRO(
    "广义后缀自动机（广义 SAM）：离线 Trie + BFS 零漏洞多串建图",
    what=[P("要把 $m$ 个字符串 $S_1, S_2, \\dots, S_m$ 的全部子串纳入同一棵最小自动机，只需两步：先把 $m$ 个串全部插入一棵 <b>Trie 树</b>（合并所有公共前缀），再按 <b>BFS 顺序</b>逐层遍历 Trie 树，对每条 Trie 边 $u \\xrightarrow{c} v$，以父节点对应的 SAM 状态 <code>pos[u]</code> 作为 <code>last</code> 调用单串 <code>extend(c, pos[u])</code>，记下 <code>pos[v]</code>。")],
    can=[L([
        "<b>多串本质不同子串总数与严格最小 DFA</b>：零冗余空节点，总点数严格等于最小 DFA 点数（$\\le 2 \\sum |S_i|$），本质不同子串数仍为 $\\sum_{u=2}^{tot} (len[u] - len[link[u]])$；",
        "<b>多串公共子串与子树颜色统计</b>：在广义 SAM 的 Parent 树上维护每个节点属于哪些串，结合启发式合并或线段树合并可解各类省选多串查询题。",
    ])],
    frame=[
        C(r'''// 1. 先把所有串插入 Trie（tr[u][c]）
// 2. BFS 遍历 Trie，按层调用单串 extend(c, last)
queue<int> q;
pos[0] = 1; // Trie 根 0 对应 SAM 初始状态 1
q.push(0);
while (!q.empty()) {
    int u = q.front(); q.pop();
    for (int c = 0; c < 26; c++) {
        int v = tr[u][c];
        if (!v) continue;
        pos[v] = extend(c, pos[u]); // BFS 序保证 ch[pos[u]][c] 必为 0
        q.push(v);
    }
}''', "离线 Trie + BFS 建广义 SAM 最小骨架"),
        DIAG("compare", cap="多串建广义 SAM：朴素重置 last=1（伪广义）vs 离线 Trie + BFS（真广义）",
             left=("直接重置 last = 1 跑单串 extend", ["遇重复前缀会盲目 ++tot 产生 len[cur]==len[link] 的空节点", "总点数大于最小 DFA，P6139 第二行直接 WA", "复杂多串数据上甚至破坏时间上界"]),
             right=("离线先建 Trie 再 BFS 扩展", ["Trie 天然去重公共前缀，BFS 严格按深度从小到大扩展", "处理每条 Trie 边时 ch[pos[u]][c] 恒为 0，零空节点", "直接复用单串 extend(c, last)，严格 O(Σ|S|) 与最小点数"])),
    ],
    cover="覆盖：广义 SAM 构造 / Trie+BFS 骨架 / 真伪写法对比",
))

SEC.append(DERIVE(
    "广义 SAM 推导：为什么 Trie 上按 BFS 顺序调用单串 extend 绝对不会产生空节点",
    [P("问题：把多个字符串直接重置 <code>last = 1</code> 塞进单串 <code>extend(c)</code>，一旦第二个串的前缀已在第一个串中出现，就会在 <code>ch[p][c]</code> 已经非空的情况下强行新建空节点 <code>cur</code>。为什么换成「先建 Trie 再按 BFS 序扩展」就能彻底杜绝这一问题？")],
    [("① 公共前缀去重 + 同深度节点长度与状态唯一性",
      [P("Trie 首先合并了所有字符串的相同前缀，同一节点 <code>u</code> 的同一字符 <code>c</code> 只会有一条儿子边。再按 BFS 深度 $d = 0, 1, 2, \\dots$ 归纳：假设处理完所有深度 $&lt; d$ 的 Trie 节点后，每个深度为 $d$ 的 Trie 节点 $u$ 都在 SAM 中对应一个专属状态 <code>pos[u]</code>，且满足 <code>len[pos[u]] == d</code>、<code>ch[pos[u]][0..25]</code> 全为 0。由于同一等价类中的不同串长度必互不相等，深度同为 $d$ 的两个不同 Trie 节点绝不可能落入同一个 SAM 状态。")],
      [P("验证：对 <code>{\"a\", \"ab\", \"ac\"}</code>，深度 1 只有 <code>\"a\"</code>（状态 2，<code>len=1</code>）；深度 2 的 <code>\"ab\"</code> 与 <code>\"ac\"</code> 依次从状态 2 沿不同字符 <code>'b','c'</code> 扩展，毫无冲突。")]),
     ("② BFS 单调深度保证 ch[pos[u]][c] 恒为 0",
      [P("现在依次处理深度为 $d$ 的节点 $u$ 及其儿子 $v = tr[u][c]$：在此之前，SAM 中已创建的任何状态 <code>x</code> 的 <code>len[x]</code> 都不超过 $d$（只有同层前面刚生成的儿子 <code>len</code> 达到 $d+1$）。同层前面生成的儿子沿 <code>link</code> 上跳时，第一步就会落到 <code>len &lt;= d - 1</code> 的浅层节点，永远不可能经过 <code>len == d</code> 的 <code>pos[u]</code>！因此轮到 $u$ 时，<code>ch[pos[u]][c]</code> <b>严格保证为 0</b>，直接调用标准单串 <code>extend(c, pos[u])</code> 既不会产生空节点，也不会破坏 <code>tot &lt;= 2 * trie_nodes</code> 的线性上界。")],
      [P("验证：在 <code>{\"aab\", \"cb\"}</code> 中，深度 1 建 <code>a, c</code>，深度 2 建 <code>aa, cb</code>，深度 3 扩展 <code>aab</code> 时 <code>ch[pos[\"aa\"]]['b'] == 0</code>，跳到根 1 命中 <code>ch[1]['b'] = pos[\"cb\"]</code> 并拆出克隆点 <code>\"b\"</code>，总点数 7（恰为最小 DFA），子串数 7。")])],
    [P("结论：离线建 Trie 合并公共前缀，再按 BFS 顺序逐层调用单串 <code>extend(c, pos[u])</code>，即可在 $O(\\sum |S_i|)$ 时间内得到零空节点的严格最小广义后缀自动机。")],
    cover="覆盖：BFS 深度归纳 / ch[pos[u]][c]==0 零空节点证明",
    think=[
        ("既然已经建好了 Trie 树，如果把 BFS 换成 DFS 遍历 Trie 树去调用单串 extend(c, pos[u])，为什么依然可能出错或超时？",
         "结论：DFS 遍历 Trie 无法保证 ch[pos[u]][c] == 0，直接复用单串 extend 会产生空节点（甚至在特判写法下退化到 O(n^2)）。理由：DFS 会先一口气把一条极深分支（如 \"baaa...a\"）全部插完，导致深层后缀沿 link 回填了浅层节点的转移边（例如给 \"a\" 填上了 'a' 出边）；等 DFS 回溯到另一条浅分支 \"aa\" 时，ch[pos[\"a\"]]['a'] 早已非空！若直接跑单串 extend 会强行新建重复空节点破坏最小 DFA，即便加特判复用旧点，在构造的菊花加长链 Trie 上也会因反复遍历长链而退化。BFS 按层推进从根源上杜绝了深层污染浅层。常见错路：觉得 DFS 少写一个队列更方便，结果在 P6139 被卡成 WA/TLE。"),
    ],
))

SEC.append(WALK(
    "用法 · 广义 SAM 落地：多串本质不同子串总数与最小 DFA 点数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P6139" target="_blank" rel="noopener">洛谷 P6139 【模板】广义后缀自动机（广义 SAM）</a> <span class="badge diff">省选/NOI-</span> —— 给定 $n$ 个小写字母串（总长 $\\sum |S_i| \\le 10^6$），第一行输出这些串的本质不同非空子串总数，第二行输出广义 SAM（最小 DFA）的总点数。')],
    [("① 离线 Trie 插入与 BFS 扩展流程",
      [C(r'''int extend(int c, int last) {
    int cur = ++tot, p = last;
    len[cur] = len[p] + 1;
    for (; p && !ch[p][c]; p = link[p]) ch[p][c] = cur;
    if (!p) link[cur] = 1;
    else {
        int q = ch[p][c];
        if (len[q] == len[p] + 1) link[cur] = q;
        else {
            int nq = ++tot;
            len[nq] = len[p] + 1;
            memcpy(ch[nq], ch[q], sizeof(ch[q]));
            link[nq] = link[q];
            for (; p && ch[p][c] == q; p = link[p]) ch[p][c] = nq;
            link[q] = link[cur] = nq;
        }
    }
    return cur;
}''', "广义 SAM 的 extend 直接返回新状态编号 cur"),
       DIAG("flow", cap="离线 Trie + BFS 构建广义 SAM 执行流程", items=[
           "读入全部 n 个字符串，逐个插入 Trie 树（共 trie_tot 个节点）",
           "置 pos[0] = 1（SAM 根），将 Trie 根 0 入队",
           {"c": "pos[v] = extend(c, pos[u]); q.push(v);", "t": "BFS 弹出 u，枚举真儿子 v = tr[u][c] 扩展 SAM"},
           "遍历 u = 2..tot 累加 ans += len[u] - len[link[u]]",
           "输出 ans（本质不同子串总数）与 tot（最小 DFA 总点数）",
       ])],
      [P("注意 P6139 要求输出两行：第一行本质不同子串数，第二行最小 DFA 总点数 <code>tot</code>（专门用于卡掉产生多余空节点的伪广义 SAM 写法）。")]) ,
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int tr[MAXN][26], trie_tot = 0, pos[MAXN];
int ch[MAXN * 2][26], link[MAXN * 2], len[MAXN * 2], tot = 1;

void insert_trie(const string& s) {
    int u = 0;
    for (char ch_c : s) {
        int c = ch_c - 'a';
        if (!tr[u][c]) tr[u][c] = ++trie_tot;
        u = tr[u][c];
    }
}

int extend(int c, int last) {
    int cur = ++tot, p = last;
    len[cur] = len[p] + 1;
    for (; p && !ch[p][c]; p = link[p]) ch[p][c] = cur;
    if (!p) {
        link[cur] = 1;
    } else {
        int q = ch[p][c];
        if (len[q] == len[p] + 1) {
            link[cur] = q;
        } else {
            int nq = ++tot;
            len[nq] = len[p] + 1;
            memcpy(ch[nq], ch[q], sizeof(ch[q]));
            link[nq] = link[q];
            for (; p && ch[p][c] == q; p = link[p]) ch[p][c] = nq;
            link[q] = link[cur] = nq;
        }
    }
    return cur;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    string s;
    for (int i = 0; i < n; i++) {
        cin >> s;
        insert_trie(s);
    }

    queue<int> q;
    pos[0] = 1;
    q.push(0);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int c = 0; c < 26; c++) {
            int v = tr[u][c];
            if (!v) continue;
            pos[v] = extend(c, pos[u]);
            q.push(v);
        }
    }

    long long ans = 0;
    for (int u = 2; u <= tot; u++) {
        ans += len[u] - len[link[u]];
    }
    cout << ans << '\n' << tot << '\n';
    return 0;
}''', "完整可编译代码（C++17，零空节点严格最小 DFA）")],
      [P("总时间复杂度 $O(26 \\sum |S_i|)$，空间约 330 MB（在 512 MB 限制内）；对样例 <code>{\"a\", \"ab\", \"ac\"}</code>，输出本质不同子串数 <code>5</code> 与最小 DFA 总点数 <code>4</code>。")])],
    [P("竞赛用法：多串子串统计、多串公共子串一律采用「离线 Trie + BFS 广义 SAM」；若内存受限（如 256 MB），可用链式前向星存 Trie 边（省掉 104 MB 的 <code>tr[MAXN][26]</code>），主体逻辑完全不变。")],
    cover="覆盖：广义 SAM 离线 BFS / 洛谷 P6139",
    tags=["模型：多串本质不同子串", "O(Σ|S|)", "坑：必须 BFS 不可 DFS"],
    think=[
        ("在 P6139 的循环 for (int u = 2; u <= tot; u++) ans += len[u] - len[link[u]]; 中，为什么从 u = 2 开始而不是 u = 1？如果多串输入中包含完全相同的两个字符串，这套写法会不会重复计数？",
         "结论：u = 1 是空串初始状态（len[1] = 0, link[1] = 0），非空子串全部由状态 2..tot 贡献；即使输入包含完全相同的字符串，也不会重复计数。理由：相同字符串在第一阶段插入 Trie 时会完全重合在同一条路径上，根本不会新建多余 Trie 节点，更不会产生重复 SAM 状态；每个状态 u >= 2 代表的等价类互不相交，恰好涵盖 len[u] - len[link[u]] 个本质不同非空子串，求和严丝合缝。常见错路：把 u = 1 也纳入计数但把 link[1] 初始化为 -1 或未清零，导致答案多 1 或越界。"),
    ],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（数组只开 1 倍 MAXN）：</b>SAM 状态数上限是 $2n - 1$，<code>ch</code>、<code>link</code>、<code>len</code>、<code>sz</code>、<code>ord</code> 都必须开到 <code>2 * MAXN</code>（唯有按 <code>len</code> 计数排序的桶 <code>cnt</code> 只需开到 <code>MAXN</code>，因为最大长度 $\\le n$）。",
    "<b>错 2（克隆点 nq 忘复制转移表或误复制 sz）：</b>克隆 <code>nq</code> 必须 <code>memcpy(ch[nq], ch[q], sizeof(ch[q]))</code> 并设 <code>link[nq] = link[q]</code>，但绝对不能复制 <code>sz[q]</code>（<code>sz[nq]</code> 必须保持 0）。",
    "<b>错 3（用编号倒序 tot..1 代替按 len 排序的拓扑序）：</b>克隆节点 <code>nq</code> 编号大于 <code>q</code>，但 <code>len[nq] &lt; len[q]</code>（<code>nq</code> 是 <code>q</code> 的父亲！），倒序遍历编号会先把父节点汇总给祖父、再把儿子加进父节点，直接漏算！",
    "<b>错 4（大字符集硬开 int ch[2*MAXN][Sigma]）：</b>像 P4070 字符值域高达 $10^9$，必须改用 <code>map&lt;int, int&gt; ch[MAXN * 2]</code> 存转移边，复制转移直接写 <code>ch[nq] = ch[q];</code>（时间 $O(n \\log \\Sigma)$，空间线性）。",
]))

SEC.append(REPRO(
    "合上页面，独立默写单串 SAM（extend + 按 len 桶排序汇总 sz）与离线 Trie + BFS 广义 SAM，用 set<string> 暴力枚举所有子串在随机小串（长度 1..30，字符集 {'a','b'}）上对拍 3000 组，特别检验本质不同子串数、出现次数和状态数。",
    "刻意把 extend 里的重定向循环 for (; p && ch[p][c] == q; p = link[p]) 改成只改一次 if (p && ch[p][c] == q)，观察对拍器抓出的最小反例。",
))

M = MATH("数学补给：SAM 状态数/边数上界与空间估算", [
    P("<b>1. 状态数 $\\le 2n - 1$ 与边数 $\\le 3n - 4$：</b>当 $n \\ge 2$ 时，状态数至多 $2n - 1$（由 <code>\"abbb...b\"</code> 达到）。边数上界证明思路：取转移 DAG 的一棵生成树（含至多 $2n - 2$ 条树边）；对每条非树边 $(u, v)$，从根沿树边到 $u$、走 $(u, v)$、再沿任意路径走到某终止态，对应一个唯一的非空后缀，除去生成树中已占用的后缀外，非树边总数至多为 $n - 2$ 条，合计转移边严格 $\\le (2n - 2) + (n - 2) = 3n - 4$（$n \\ge 3$）。"),
    P("<b>2. 动态插入增量恒等于 len[cur] - len[link[cur]]：</b>在情况 C 将 <code>q</code> 拆出 <code>nq</code> 后，原贡献 $len[q] - len[link_{\\text{old}}[q]]$ 变为 $(len[q] - len[nq]) + (len[nq] - len[link_{\\text{old}}[q]])$，两项抵消后净增量为 0！因此每次末尾追加一个字符，本质不同子串总数的精确增量始终仅为 <code>len[cur] - len[link[cur]]</code>，支持在线 $O(1)$ 维护（见挑战 2）。"),
    P("<b>3. 百万级内存规划：</b>当 $n = 10^6, \\Sigma = 26$ 时，<code>int ch[2e6][26]</code> 占 $2\\times 10^6 \\times 26 \\times 4 \\approx 208$ MB，加上 <code>link, len, sz, ord</code> 各 8 MB 合计约 240 MB；广义 SAM 再加 <code>int tr[1e6][26]</code> 约 345 MB，若遇 256 MB 限制可改用前向星存 Trie 边压到 250 MB 内。"),
])

CHECK = [
    "能不看代码讲清 endpos 等价类、Parent 树与转移 DAG 的关系，以及 extend(c) 三种分支各自的触发条件。",
    "能独立写出 SAM 的 22 行 extend 模板和按 len 桶排序自底向上汇总 sz[u] 的完整代码。",
    "能说明为什么广义 SAM 必须先建 Trie 再 BFS 扩展（而非直接重置 last = 1 或 DFS 遍历 Trie）。",
]

CH1 = CH(
    "[TJOI2015] 弦论", "P3975", "省选/NOI-", "https://www.luogu.com.cn/problem/P3975",
    [P("给定只含小写字母的字符串 $S$（$|S| \\le 5 \\times 10^5$）以及两个整数 $T \\in \\{0, 1\\}$、$K$（$1 \\le K \\le 10^9$）。当 $T = 0$ 时不同位置的相同子串只算 1 个；当 $T = 1$ 时不同位置的相同子串算多个。求 $S$ 的字典序第 $K$ 小非空子串；若总数不足 $K$ 个输出 <code>-1</code>。")],
    sample="输入：\naabc\n0 3\n\n输出：\naab",
    hint=[
        "在 SAM 上，每个状态 u 的点权 val[u] 决定了「停在 u 处的子串权重」：T = 0 时 val[u] = 1（u >= 2）；T = 1 时 val[u] = sz[u]（Parent 树子树和）。",
        "在转移 DAG 上按 len 从大到小（即同一份 ord[tot..1]！）做 DP：f[u] = val[u] + sum_{c=0..25} f[ch[u][c]]，表示从状态 u 出发还能走出的子串总权重。",
        "最后从初始状态 1 出发，按 'a'..'z' 贪心试探每个出边 v：若 K <= f[v] 就输出字符并走进 v，否则 K -= f[v]！",
    ],
    idea=[
        "先建 SAM 并按 <code>len[u]</code> 计数排序得到拓扑序 <code>ord[1..tot]</code>。若 $T = 1$，倒序扫 <code>ord</code> 在 Parent 树上累加 <code>sz[link[u]] += sz[u]</code>，令 <code>val[u] = sz[u]</code>；若 $T = 0$，令所有 $u \\ge 2$ 的 <code>val[u] = 1</code>。无论哪种情况，根节点的 <code>val[1] = 0</code>（不计空串）。",
        "再次倒序扫同一份 <code>ord[tot..1]</code>（因为转移边满足 <code>len[ch[u][c]] &gt; len[u]</code>），在转移 DAG 上递推 <code>f[u] = val[u] + sum(f[ch[u][c]])</code>。若 <code>K &gt; f[1]</code> 直接输出 <code>-1</code>。",
        "从 <code>u = 1</code> 开始循环：只要 <code>K &gt; val[u]</code>，先扣除当前停驻权重 <code>K -= val[u]</code>，再按字典序从小到大枚举字符 <code>c = 0..25</code>，找到首个满足 <code>K &lt;= f[ch[u][c]]</code> 的转移输出字符并跳过去即可。总时间 $O(26n)$。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
int ch[MAXN * 2][26], link[MAXN * 2], len[MAXN * 2];
long long sz[MAXN * 2], val[MAXN * 2], f[MAXN * 2];
int cnt[MAXN], ord[MAXN * 2];
int tot = 1, last = 1;

void extend(int c) {
    int cur = ++tot, p = last;
    len[cur] = len[p] + 1;
    sz[cur] = 1;
    for (; p && !ch[p][c]; p = link[p]) ch[p][c] = cur;
    if (!p) {
        link[cur] = 1;
    } else {
        int q = ch[p][c];
        if (len[q] == len[p] + 1) {
            link[cur] = q;
        } else {
            int nq = ++tot;
            len[nq] = len[p] + 1;
            memcpy(ch[nq], ch[q], sizeof(ch[q]));
            link[nq] = link[q];
            for (; p && ch[p][c] == q; p = link[p]) ch[p][c] = nq;
            link[q] = link[cur] = nq;
        }
    }
    last = cur;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    int T;
    long long K;
    cin >> s >> T >> K;
    int n = (int)s.size();
    for (char ch_c : s) extend(ch_c - 'a');

    for (int i = 1; i <= tot; i++) cnt[len[i]]++;
    for (int i = 1; i <= n; i++) cnt[i] += cnt[i - 1];
    for (int i = 1; i <= tot; i++) ord[cnt[len[i]]--] = i;

    for (int i = tot; i >= 1; i--) {
        int u = ord[i];
        sz[link[u]] += sz[u];
    }
    for (int u = 2; u <= tot; u++) val[u] = (T == 0 ? 1 : sz[u]);
    val[1] = 0;

    for (int i = tot; i >= 1; i--) {
        int u = ord[i];
        f[u] = val[u];
        for (int c = 0; c < 26; c++) {
            if (ch[u][c]) f[u] += f[ch[u][c]];
        }
    }

    if (K > f[1]) {
        cout << -1 << '\n';
        return 0;
    }

    int u = 1;
    while (K > val[u]) {
        K -= val[u];
        for (int c = 0; c < 26; c++) {
            int v = ch[u][c];
            if (!v) continue;
            if (K <= f[v]) {
                cout << char('a' + c);
                u = v;
                break;
            }
            K -= f[v];
        }
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("val[u] = (T == 0 ? 1 : sz[u]); val[1] = 0;", "用统一的点权把 T=0（去重）与 T=1（计重）合并进同一套 DAG 计数 DP"),
        ("倒序遍历 ord[tot..1] 同时算 sz[] 与 f[]", "利用 len 在 Parent 树边和转移边上均严格递增的性质，一份桶排复用于两张图"),
        ("while (K > val[u]) { K -= val[u]; ... }", "每次先扣掉停留在当前状态 u 的串，再按字典序选出子串区间包含 K 的出边"),
    ],
    pitfalls=[
        "T = 1 时子串总数高达 n(n+1)/2 ≈ 1.25×10^11，f[] 必须开 long long 否则溢出判错 -1。",
        "必须将初始状态 val[1] 设为 0（排除空串），否则会导致输出比第 K 小少 1 位。",
    ],
)

CH2 = CH(
    "[SDOI2016] 生成魔咒", "P4070", "省选/NOI-", "https://www.luogu.com.cn/problem/P4070",
    [P("给定长度为 $n$（$n \\le 10^5$）的正整数序列 $x_1, x_2, \\dots, x_n$（值域 $1 \\le x_i \\le 10^9$）。初始序列为空，依次在末尾追加 $x_1, x_2, \\dots, x_n$，每次追加后即时输出当前序列中本质不同的非空子串总数。")],
    sample="输入：\n2\n1 2\n\n输出：\n1\n3",
    hint=[
        "字符值域高达 10^9，不能用定长数组 ch[u][26]，把每个状态的转移表换成 map<int, int>（或 unordered_map）。",
        "每调用一次 extend(x)，拆点操作对原有本质不同子串总数的净改变量恰好是 0，总数的增量就是 len[cur] - len[link[cur]]！",
    ],
    idea=[
        "将 SAM 的转移表 <code>ch[MAXN * 2][26]</code> 替换为 <code>map&lt;int, int&gt; ch[MAXN * 2]</code>：判断是否有转移改用 <code>!ch[p].count(c)</code>，克隆转移表直接一句 <code>ch[nq] = ch[q];</code>（因为总边数 $\\le 3n - 4$，克隆复制的总复杂度经势能分析依然可控在 $O(n \\log n)$）。",
        "维护全局 <code>long long ans = 0</code>：每次插入 <code>x</code> 建完新状态 <code>cur</code>（以及可能出现的克隆点 <code>nq</code>）后，因为拆点 <code>q -> nq</code> 保持 <code>(len[q] - len[nq]) + (len[nq] - len[old_link]) == len[q] - len[old_link]</code> 不变，总子串数的净增量严格等于 <code>len[cur] - len[link[cur]]</code>。",
        "实时累加并输出 <code>ans</code> 即可；总时间 $O(n \\log n)$，空间 $O(n)$。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
map<int, int> ch[MAXN * 2];
int link[MAXN * 2], len[MAXN * 2];
int tot = 1, last = 1;
long long ans = 0;

void extend(int c) {
    int cur = ++tot, p = last;
    len[cur] = len[p] + 1;
    for (; p && !ch[p].count(c); p = link[p]) ch[p][c] = cur;
    if (!p) {
        link[cur] = 1;
    } else {
        int q = ch[p][c];
        if (len[q] == len[p] + 1) {
            link[cur] = q;
        } else {
            int nq = ++tot;
            len[nq] = len[p] + 1;
            ch[nq] = ch[q];
            link[nq] = link[q];
            for (; p && ch[p][c] == q; p = link[p]) ch[p][c] = nq;
            link[q] = link[cur] = nq;
        }
    }
    ans += len[cur] - len[link[cur]];
    last = cur;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        extend(x);
        cout << ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("map<int, int> ch[MAXN * 2];", "适配 10^9 超大字符集且避免哈希冲突，克隆转移表只需 ch[nq] = ch[q]"),
        ("for (; p && !ch[p].count(c); p = link[p])", "用 count(c) 判断存在性，避免直接用 ch[p][c] 读取时向 map 意外插入大量值为 0 的垃圾键"),
        ("ans += len[cur] - len[link[cur]];", "克隆拆点前后原有子串贡献完全抵消，O(1) 实时累加新增本质不同子串数"),
    ],
    pitfalls=[
        "千万不能写成 !ch[p][c]：对 std::map 使用下标 [] 访问不存在的键会自动插入值为 0 的键值对，既污染重定向判断又拖慢速度甚至 MLE！必须用 ch[p].count(c) 或 find。",
        "ans 最大可达 n(n+1)/2 ≈ 5×10^9，必须用 long long 存储。",
    ],
)

LESSONS = [LESSON(
    36, "后缀自动机（SAM）与广义 SAM",
    "吃透 endpos 等价类、Parent 树与转移 DAG 双结构，掌握线性建 SAM 与离线 Trie+BFS 广义 SAM。",
    90, ["SAM", "endpos", "Parent树", "广义SAM"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 后缀自动机（SAM）", "OI Wiki · 广义后缀自动机", "陈立杰《后缀自动机在字典树上的拓展》"],
)]
