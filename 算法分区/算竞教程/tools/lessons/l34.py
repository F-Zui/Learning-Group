# -*- coding: utf-8 -*-
"""第 34 节 · AC 自动机与 Trie 图、Fail 树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("本节讲多模式字符串匹配的核心结构——<b>AC 自动机（Aho-Corasick Automaton）</b>，以及它的两种关键形态：按 BFS 补全缺失转移得到的<b>Trie 图</b>（实现 $O(1)$ 状态转移），和由失配指针 <code>fail</code> 反向连边构成的<b>Fail 树</b>（把「多串出现次数统计」与「子串包含询问」转化为树上拓扑汇总与子树求和）。"))
SEC.append(Q("AC 自动机本质上是「Trie 树上的 KMP」：Trie 压缩所有模式串的公共前缀，<code>fail</code> 指针维护当前状态在 Trie 中存在的最长真后缀，Fail 树则把全部后缀包含关系收束为一棵静态有根树。"))

# ================================================================ 主题 1：AC 自动机与 Trie 图
SEC.append(INTRO(
    "AC 自动机与 Trie 图：把多串失配跳转压缩成 O(1) 转移",
    what=[P("将 $n$ 个模式串插入一棵根为 <code>0</code> 的 Trie 树后，为每个节点 $u$ 定义失配指针 <code>fail[u]</code>：指向「Trie 中存在的、且是节点 $u$ 所代表字符串的<b>最长真后缀</b>」的节点（不存在则指向根 <code>0</code>）。在 BFS 求解 <code>fail</code> 的同时，把节点 $u$ 缺失的字符边 <code>tr[u][c]</code> 直接指向 <code>tr[fail[u]][c]</code>，使 Trie 变为处处有转移的确定性自动机，称为 <b>Trie 图</b>。")],
    can=[L([
        "<b>多模式串同时匹配</b>：预处理时间 $O(\\Sigma \\cdot \\sum |P_i|)$（$\\Sigma=26$），单次扫描文本串 $O(|T|)$ 完成全部模式串的状态转移；",
        "<b>自动机上 DP</b>：由于 Trie 图对每个状态与每个字符都有唯一确定的下一状态，可直接在其上做计数 DP（如求不含任意禁止串的字符串方案数）。",
    ])],
    frame=[
        C(r'''int tr[MAXN][26], fail[MAXN], tot = 0;

void insert(const string& s) {
    int u = 0;
    for (char ch : s) {
        int c = ch - 'a';
        if (!tr[u][c]) tr[u][c] = ++tot;
        u = tr[u][c];
    }
}

void build() {
    queue<int> q;
    for (int c = 0; c < 26; c++)
        if (tr[0][c]) q.push(tr[0][c]);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int c = 0; c < 26; c++) {
            if (tr[u][c]) {
                fail[tr[u][c]] = tr[fail[u]][c];
                q.push(tr[u][c]);
            } else {
                tr[u][c] = tr[fail[u]][c];
            }
        }
    }
}''', "AC 自动机插入与 BFS 构建 Trie 图最小骨架"),
        T(["数组 / 结构", "含义与复杂度"], [
            ["<code>tr[u][c]</code>", "建图前为原 Trie 儿子；<code>build()</code> 后空边被补全为 <code>tr[fail[u]][c]</code>，实现 $O(1)$ 自动机转移"],
            ["<code>fail[u]</code>", "节点 <code>u</code> 所代表串在 Trie 中的最长真后缀对应节点，必满足 <code>depth(fail[u]) &lt; depth(u)</code>"],
            ["<code>tot</code>", "Trie 节点总数（根为 0，新节点从 1 编号），上限为 $\\sum |P_i|$"],
        ]),
        DIAG("mtree", cap="模式串 {\"he\", \"she\", \"his\"} 的 Trie 与失配目标（括号内标 fail 节点）",
             root={"t": "0:root", "kids": [
                 {"t": "1:h(f=0)", "e": "h", "kids": [
                     {"t": "2:he(f=0)", "e": "e"},
                     {"t": "3:hi(f=0)", "e": "i", "kids": [
                         {"t": "4:his(f=5)", "e": "s"},
                     ]},
                 ]},
                 {"t": "5:s(f=0)", "e": "s", "kids": [
                     {"t": "6:sh(f=1)", "e": "h", "kids": [
                         {"t": "7:she(f=2)", "e": "e"},
                     ]},
                 ]},
             ]},
             note="节点 6(\"sh\") 的最长 Trie 真后缀是 1(\"h\")，故 fail[6]=1；节点 7(\"she\") 由 tr[fail[6]]['e'] 直接得到 fail[7]=2(\"he\")"),
    ],
    cover="覆盖：AC 自动机定义 / Trie 图骨架 / fail 指向示意",
    think=[
        ("构建 AC 自动机的 fail 指针时，为什么必须用 BFS 按深度逐层求，而不能直接用 DFS 递归求？",
         "结论：DFS 会用到尚未计算的浅层跨子树节点的 fail 与转移表，导致结果错误，必须按 BFS 逐层推进。理由：计算节点 v = tr[u][c] 的 fail[v] = tr[fail[u]][c] 时，要求 fail[u] 的整个转移表 tr[fail[u]][0..25] 都已经补全；而 fail[u] 通常位于与 u 不同的另一棵子树中，但严格满足 depth(fail[u]) < depth(u)。BFS 保证处理第 d 层前所有深度 < d 的节点全部完成，DFS 则无法保证跨子树的浅层节点先被处理。常见错路：试图用 DFS 省去队列，结果在交叉后缀上算出全 0 的 fail。"),
    ],
))

SEC.append(DERIVE(
    "Trie 图推导：为什么一句 tr[u][c] = tr[fail[u]][c] 能替代整条 while 失配链",
    [P("问题：朴素 AC 自动机在文本匹配或建 fail 时，若当前状态没有字符 <code>c</code> 的出边，需要写 <code>while (p &amp;&amp; !tr[p][c]) p = fail[p];</code> 不断回跳。不仅代码冗长，在特定文本串上单步匹配也会反复回跳。")],
    [("① 归纳假设：深度更小的节点已经补全全部转移",
      [P("对根 <code>0</code> 的直接儿子（深度 1），其真后缀只有空串，故 <code>fail[tr[0][c]] = 0</code>，且根 <code>0</code> 本身缺失的边本来就等于 <code>0</code>（空串）。假设所有深度 $\\le d-1$ 的节点都已正确算出 <code>fail</code> 且补全了全部 26 条转移边 <code>tr[x][*]</code>。现在处理深度为 $d$ 的节点 <code>u</code>：因为 <code>depth(fail[u]) &lt; d</code>，<code>tr[fail[u]][c]</code> 已经是指向「<code>fail[u]</code> 不断跳 <code>fail</code> 后第一个拥有字符 <code>c</code> 出边的祖先的 <code>c</code> 儿子（无则为 0）」。")],
      [P("验证：对上图的 <code>u = 6(\"sh\")</code>，<code>fail[6] = 1(\"h\")</code>，深度 1 已处理完毕。处理 <code>c = 'e'</code> 时 <code>tr[6]['e'] = 7</code> 存在，于是 <code>fail[7] = tr[1]['e'] = 2(\"he\")</code>；处理 <code>c = 'i'</code> 时 <code>tr[6]['i']</code> 为空，直接重定向为 <code>tr[1]['i'] = 3(\"hi\")</code>。")]),
     ("② 路径压缩与状态机闭合",
      [P("将空边改写为 <code>tr[u][c] = tr[fail[u]][c]</code> 后，无论当前处于哪个状态 <code>u</code>、读入什么字符 <code>c</code>，一步 <code>u = tr[u][c]</code> 都能直接抵达「当前文本前缀在整棵 Trie 中的最长可匹配后缀」，彻底消灭匹配时的 <code>while</code> 回跳循环。")],
      [P("验证：扫描文本 <code>\"shis\"</code>：<code>0 -s-> 5 -h-> 6 -i-> 3(\"hi\", 借虚边一步直达) -s-> 4(\"his\")</code>，全程每个字符只做 1 次数组查表。")])],
    [P("结论：BFS 逐层执行「有真儿子设 <code>fail</code> 并入队、无真儿子用 <code>tr[fail[u]][c]</code> 补虚边」，可在 $O(\\Sigma \\cdot \\sum |P_i|)$ 时间内建成 Trie 图，使文本扫描步步 $O(1)$。")],
    cover="覆盖：BFS 归纳正确性 / Trie 图路径压缩",
    think=[
        ("build() 补全 Trie 图直接修改了 tr[u][c] 数组，如果后面还想按原始 Trie 树的结构做 DFS，会发生什么问题？该如何解决？",
         "结论：直接在修改后的 tr[u][c] 上做 DFS 会踩进虚边形成环，立刻死循环爆栈。理由：补全的虚边 tr[u][c] = tr[fail[u]][c] 会从深层节点指回浅层或同层其他分支（甚至指回根 0），原来的有根树已经变成了有向有环图。解决办法是在 build() 前另存原 Trie 邻接表（或单独记录真儿子标记，或在第二次遍历原模式串/操作串时只走原本非空的边）。常见错路：建完 Trie 图后直接对 tr[u][0..25] 递归遍历求深度或子树，触发无限递归 RE。"),
    ],
))

SEC.append(WALK(
    "AC 自动机落地：统计有多少个模式串在文本串中出现过",
    [P('例题 · AC 自动机（简单版） · <a href="https://www.luogu.com.cn/problem/P3808" target="_blank" rel="noopener">洛谷 P3808</a> <span class="badge diff">普及+/提高</span> —— 给定 $n$ 个小写模式串（总长 $\\le 10^6$）和 1 个文本串（长 $\\le 10^6$），求有多少个模式串在文本串中出现过（相同模式串分别计数）。')],
    [("① 建 Trie 图 + 打标记线性跳 fail",
      [C(r'''int u = 0, ans = 0;
for (char ch : text) {
    u = tr[u][ch - 'a'];
    for (int p = u; p && cnt[p] != -1; p = fail[p]) {
        ans += cnt[p];
        cnt[p] = -1; // 标记该节点及其全部 fail 祖先已结算
    }
}''', "每个节点只会被跳到一次，整体线性"),
       DIAG("flow", cap="AC 自动机建 Trie 图与匹配统计执行流程", items=[
           "逐个插入模式串，终止节点 cnt[u]++",
           {"c": "for (c = 0..25) if (tr[0][c]) q.push(tr[0][c]);", "t": "根的直接儿子入队（fail 均为 0）"},
           {"q": "BFS 队头 u 的儿子 tr[u][c] 存在？", "yes": "fail[v] = tr[fail[u]][c]; q.push(v)", "no": "tr[u][c] = tr[fail[u]][c]（补虚边）"},
           "扫文本串 u = tr[u][c]，沿 fail 累加未访问节点的 cnt[p] 并置 -1",
       ])],
      [P("注意相同模式串要算多次，因此终止节点存计数 <code>cnt[u]++</code> 而非 <code>bool</code>；只要某节点 <code>p</code> 被结算过，它沿 <code>fail</code> 往上的整条祖先链都已经结算过，直接置 <code>cnt[p] = -1</code> 剪断后续重复遍历。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int tr[MAXN][26], fail[MAXN], cnt[MAXN], tot = 0;

void insert(const string& s) {
    int u = 0;
    for (char ch : s) {
        int c = ch - 'a';
        if (!tr[u][c]) tr[u][c] = ++tot;
        u = tr[u][c];
    }
    cnt[u]++;
}

void build() {
    queue<int> q;
    for (int c = 0; c < 26; c++) {
        if (tr[0][c]) q.push(tr[0][c]);
    }
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int c = 0; c < 26; c++) {
            int v = tr[u][c];
            if (v) {
                fail[v] = tr[fail[u]][c];
                q.push(v);
            } else {
                tr[u][c] = tr[fail[u]][c];
            }
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    string s;
    for (int i = 0; i < n; i++) {
        cin >> s;
        insert(s);
    }
    build();
    string text;
    cin >> text;
    int u = 0, ans = 0;
    for (char ch : text) {
        u = tr[u][ch - 'a'];
        for (int p = u; p && cnt[p] != -1; p = fail[p]) {
            ans += cnt[p];
            cnt[p] = -1;
        }
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度 $O(26 \\sum |P_i| + |T|)$，空间 $O(26 \\sum |P_i|)$（约 110 MB）；因为每个节点 <code>cnt[p]</code> 至多由非 -1 变为 -1 一次，内层 <code>for</code> 全程总步数不超过 <code>tot</code>。")])],
    [P("竞赛用法：仅询问「哪些模式串出现过 / 出现过多少种」时，用 <code>cnt[p] = -1</code> 剪枝即可一次线性扫完；若要统计每个模式串各自出现<b>多少次</b>，不可直接暴力跳 fail，必须进入下面的 Fail 树拓扑汇总。")],
    cover="覆盖：洛谷 P3808 / Trie 图与标记去重匹配",
    tags=["模型：多模式存在性匹配", "O(|T|+26Σ|P|)", "坑：置 -1 而非 0"],
    think=[
        ("在 P3808 的内层循环中，为什么结算完要把 cnt[p] 改成 -1 并以 cnt[p] != -1 终止，如果改成 cnt[p] = 0 会出什么问题？",
         "结论：改成 cnt[p] = 0 会导致每步都一路跳到根 0，在长链数据上直接 TLE。理由：大量中间非终止节点原本 cnt[p] 就是 0，若置 0 而不区分「本来无模式串」与「已经跳过的链」，下一次走到该节点时无法得知上方祖先是否已被统计，只能重新沿 fail 爬到根；构造模式串 a, aa, ..., a^k 与文本串 a^m 会退化成 O(|T| * k)。置 -1 后每个节点全程最多访问一次，严格 O(|T| + tot)。常见错路：只把终止节点清零却保留非终止节点，依然被长链卡超时。"),
    ],
))

# ================================================================ 主题 2：Fail 树与拓扑汇总
SEC.append(INTRO(
    "Fail 树与拓扑汇总：把多串精确频次统计从平方压回线性",
    what=[P("所有非根节点 $u \\in [1, tot]$ 都恰有一条指向更浅节点的边 $u \\to \\text{fail}[u]$，因此把边反向（以 <code>fail[u]</code> 为父、<code>u</code> 为子）就形成一棵以 <code>0</code> 为根的有根树，称为 <b>Fail 树</b>。在 Fail 树上，节点 $x$ 是节点 $u$ 的祖先，等价于「$x$ 代表的字符串是 $u$ 代表字符串的后缀」。")],
    can=[L([
        "<b>精确统计全部模式串出现次数</b>：扫文本串时只在当前状态 <code>u</code> 打标记 <code>vis[u]++</code>，最后沿 Fail 树从叶到根做一次拓扑汇总，时间严格 $O(|T| + \\sum |P_i|)$；",
        "<b>子树查询与离线统计</b>：配合 Fail 树 DFS 序（欧拉序）与树状数组，可在 $O(\\log N)$ 内查询某个模式串在任意文本串（或当前前缀集合）中出现的次数。",
    ])],
    frame=[
        C(r'''// 文本扫描只打点标记，完全不跳 fail
int u = 0;
for (char ch : text) {
    u = tr[u][ch - 'a'];
    vis[u]++;
}
// 按 Fail 树入度跑拓扑序，自底向上把子树权值汇总给父节点
queue<int> q;
for (int i = 1; i <= tot; i++)
    if (indeg[i] == 0) q.push(i);
while (!q.empty()) {
    int x = q.front(); q.pop();
    int f = fail[x];
    vis[f] += vis[x];
    if (--indeg[f] == 0 && f != 0) q.push(f);
}''', "Fail 树拓扑汇总最小骨架"),
        DIAG("compare", cap="多模式频次统计：暴力跳 fail vs Fail 树拓扑汇总",
             left=("暴力每步跳 fail", ["每次读入文本字符沿 fail 爬到根", "对模式串 a, aa, ..., a^k 退化为 O(|T|·√Σ|P|)", "文本长 2×10^6 时必然 TLE"]),
             right=("Fail 树拓扑汇总", ["扫描文本串每步仅 vis[u]++，严格 O(|T|)", "扫完后沿 fail 边一次拓扑累加，严格 O(tot)", "彻底免疫构造长链，常数极小"])),
    ],
    cover="覆盖：Fail 树本质 / 拓扑汇总骨架 / 复杂度对比",
))

SEC.append(DERIVE(
    "Fail 树推导：为什么只需在扫描终点打 +1，最后沿 fail 汇总就是精确次数",
    [P("问题：统计每个模式串在文本串 $T$ 中各自出现多少次时，同一个模式串可能被命中上百万次，不能像 P3808 那样用 <code>-1</code> 剪断 fail 链；而每一步都从 <code>u</code> 爬到根又会超时。")],
    [("① 后缀匹配次数 = Fail 树子树访问总次数",
      [P("当文本串扫描到第 $i$ 个字符到达状态 $u_i$ 时，$T[1..i]$ 中所有出现在 Trie 里的后缀，恰好就是从 $u_i$ 沿 <code>fail</code> 不断上跳到根经过的全部节点——也就是 $u_i$ 在 Fail 树上的全部祖先。换个视角看，模式串对应节点 $x$ 在 $T[1..i]$ 结尾匹配成功，当且仅当 $u_i$ 落在 $x$ 的 <b>Fail 树子树</b>内。因此 $x$ 在整篇文本中的总出现次数，等于它 Fail 树子树内所有节点被停靠次数 <code>vis[v]</code> 的总和。")],
      [P("验证：模式串 <code>\"a\"</code>（节点 1）、<code>\"aa\"</code>（节点 2），文本 <code>\"aaa\"</code>。扫描经过状态 <code>1, 2, 2</code>，故 <code>vis[1]=1, vis[2]=2</code>。Fail 树中 <code>fail[2]=1</code>，汇总后 <code>vis[1] += vis[2]</code> 得 <code>vis[1]=3, vis[2]=2</code>，恰为 <code>\"a\"</code> 出现 3 次、<code>\"aa\"</code> 出现 2 次。")]),
     ("② 拓扑序一次累加 O(tot)",
      [P("给每个非根节点 <code>i</code> 向 <code>fail[i]</code> 连一条有向边，记录 <code>indeg[fail[i]]++</code>。因为 <code>depth(fail[i]) &lt; depth(i)</code>，该有向图必然无环（是一棵指向根的内向树）。从入度为 0 的叶子出发跑拓扑排序，弹出节点 <code>x</code> 时它已收齐全部子树的 <code>vis</code> 和，直接累加 <code>vis[fail[x]] += vis[x]</code> 并将 <code>indeg[fail[x]]</code> 减 1。整棵树每条边仅处理一次，耗时 $O(tot)$。")],
      [P("验证：若文本长 $2 \\times 10^6$、模式串总长 $2 \\times 10^5$，扫描仅做 $2 \\times 10^6$ 次加法，汇总仅做 $2 \\times 10^5$ 次加法，运行时间通常在 50 ms 以内。")])],
    [P("结论：将「每步向上跳 fail 链加 1」转化为「终点打标 + Fail 树自底向上一次拓扑求和」，多模式精确频次统计的复杂度从 $O(|T| \\cdot \\text{dep})$ 降至严格线性 $O(|T| + \\Sigma \\sum |P_i|)$。")],
    cover="覆盖：子树等价证明 / 拓扑汇总线性化",
    think=[
        ("在 Fail 树自底向上汇总时，如果不写 indeg 拓扑排序，而是把 build() 阶段 BFS 出队的节点序列记录下来并倒序累加 vis[fail[x]] += vis[x]，这样对不对？",
         "结论：完全正确，而且比再建一次队列更省代码、常数更小。理由：对任意非根节点 x，因为 fail[x] 代表 x 的真后缀，必有 depth(fail[x]) < depth(x)；而 BFS 严格按照 Trie 深度从小到大访问节点，所以 fail[x] 在 BFS 序中一定严格排在 x 之前。将 BFS 序倒过来遍历，就必然满足先处理所有子节点 x、再处理其父节点 fail[x]，天然就是一个合法的自底向上拓扑序。常见错路：倒序遍历节点编号 tot..1 代替 BFS 序——这是错的，因为插入顺序不保证深度单调。"),
    ],
))

SEC.append(WALK(
    "用法 · Fail 树拓扑汇总落地：求每个模式串在文本中的精确出现次数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5357" target="_blank" rel="noopener">洛谷 P5357 【模板】AC 自动机</a> <span class="badge diff">提高+/省选-</span> —— 给定 $n$ 个小写模式串（$n \\le 2 \\times 10^5$，总长 $\\le 2 \\times 10^5$，允许有相同模式串）和 1 个文本串（$|T| \\le 2 \\times 10^6$），按输入顺序输出每个模式串在文本串中的出现次数。')],
    [("① 记录 pos[i] 与 Fail 树拓扑汇总流程",
      [C(r'''// build() 中为每条真儿子设 fail 后同步累加入度：
// fail[v] = tr[fail[u]][c]; indeg[fail[v]]++;
int u = 0;
for (char ch : text) {
    u = tr[u][ch - 'a'];
    vis[u]++;
}
queue<int> q;
for (int i = 1; i <= tot; i++)
    if (indeg[i] == 0) q.push(i);
while (!q.empty()) {
    int x = q.front(); q.pop();
    int f = fail[x];
    vis[f] += vis[x];
    if (--indeg[f] == 0 && f) q.push(f);
}
for (int i = 1; i <= n; i++) cout << vis[pos[i]] << '\n';''', "拓扑汇总并按 pos[i] 映射输出"),
       DIAG("flow", cap="Fail 树拓扑汇总统计全模式串出现次数流程", items=[
           "insert(P_i) 时记录 pos[i] = u（允许不同 i 映射到同一 u）",
           "BFS 建 Trie 图，对每个新确定 fail[v] 执行 indeg[fail[v]]++",
           {"c": "u = tr[u][ch - 'a']; vis[u]++;", "t": "扫描文本串，仅在停靠点打 +1"},
           "入度为 0 的节点入队，弹出 x 时执行 vis[fail[x]] += vis[x]",
           "按 i = 1..n 输出 vis[pos[i]]",
       ])],
      [P("用 <code>pos[i]</code> 保存第 $i$ 个模式串落到的终止节点，天然兼容多个完全相同的模式串，无需在节点上挂链表。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
int tr[MAXN][26], fail[MAXN], indeg[MAXN], vis[MAXN], pos[MAXN], tot = 0;

void insert(const string& s, int id) {
    int u = 0;
    for (char ch : s) {
        int c = ch - 'a';
        if (!tr[u][c]) tr[u][c] = ++tot;
        u = tr[u][c];
    }
    pos[id] = u;
}

void build() {
    queue<int> q;
    for (int c = 0; c < 26; c++) {
        if (tr[0][c]) {
            q.push(tr[0][c]);
            indeg[0]++;
        }
    }
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int c = 0; c < 26; c++) {
            int v = tr[u][c];
            if (v) {
                fail[v] = tr[fail[u]][c];
                indeg[fail[v]]++;
                q.push(v);
            } else {
                tr[u][c] = tr[fail[u]][c];
            }
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    string s;
    for (int i = 1; i <= n; i++) {
        cin >> s;
        insert(s, i);
    }
    build();
    string text;
    cin >> text;
    int u = 0;
    for (char ch : text) {
        u = tr[u][ch - 'a'];
        vis[u]++;
    }
    queue<int> q;
    for (int i = 1; i <= tot; i++) {
        if (indeg[i] == 0) q.push(i);
    }
    while (!q.empty()) {
        int x = q.front();
        q.pop();
        int f = fail[x];
        vis[f] += vis[x];
        if (--indeg[f] == 0 && f != 0) q.push(f);
    }
    for (int i = 1; i <= n; i++) {
        cout << vis[pos[i]] << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总时间复杂度 $O(26 \\sum |P_i| + |T|)$，空间约 25 MB，对允许重复模式串与长全等链的极限数据均能在 100 ms 内通过。")])],
    [P("竞赛用法：只要涉及「多模式串各自出现次数」「文本串匹配总贡献」，一律用 <code>pos[i]</code> + <code>vis[u]++</code> + Fail 树拓扑汇总；切忌在扫描文本时写 <code>while</code> 跳 fail。")],
    cover="覆盖：Fail 树拓扑汇总 / 洛谷 P5357",
    tags=["模型：多模式频次统计", "O(|T|+26Σ|P|)", "坑：重复模式串用 pos[i]"],
    think=[
        ("在 P5357 中，为什么不能在终止节点存 ed[u] = i，然后拓扑汇总时把 vis[u] 记入 ans[ed[u]]，而必须用 pos[i] = u 反向映射？",
         "结论：因为题目允许输入多个完全相同的模式串，ed[u] = i 会被后面的相同模式串覆盖，导致先输入的那个模式串答案丢失变成 0。理由：两个相同的模式串在 Trie 上走到同一个终止节点 u，若在节点侧存单一编号 ed[u]，前一个编号就会被后一个冲掉；而改用模式串侧的数组 pos[i] = u，汇总结束后按 i = 1..n 各自读取 vis[pos[i]]，既 O(1) 又零冲突。常见错路：只测样例全互异字符串未发现重复串覆盖。"),
    ],
))

# ================================================================ 收尾：易错 / 复现 / 数学补给 / 小结 / 挑战题
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（把根 0 也放进建 fail 的初始队列）：</b>若把 <code>0</code> 入队，根的儿子 <code>v = tr[0][c]</code> 会算出 <code>fail[v] = tr[fail[0]][c] = tr[0][c] = v</code>，形成自环直接死循环！正确做法是只把 <code>tr[0][c] != 0</code> 的深度 1 节点入队（它们的 <code>fail</code> 自然为 0）。",
    "<b>错 2（拓扑排序时把根 0 再次入队）：</b>当 <code>indeg[0]</code> 减到 0 时，若误将 <code>0</code> 入队，<code>fail[0] = 0</code> 会导致 <code>vis[0]</code> 自我累加或死循环；务必加判断 <code>if (--indeg[f] == 0 &amp;&amp; f != 0)</code>。",
    "<b>错 3（多组数据忘记清空到 tot）：</b>像 P3796 这类多组数据题，不能只清 <code>tot = 0</code>，必须把 <code>0..tot</code> 的 <code>tr[u][0..25]</code>、<code>fail[u]</code>、<code>indeg[u]</code>、<code>vis[u]</code> 全部清零，否则上一组的残留虚边会污染下一组。",
    "<b>错 4（用节点编号倒序代替 Fail 树拓扑序）：</b>节点编号 <code>tot..1</code> 是按模式串插入顺序分配的，并非深度顺序，可能存在 <code>fail[u] &gt; u</code>；必须用 <code>indeg</code> 拓扑排序或 <code>build()</code> 时的 BFS 出队逆序。",
]))

SEC.append(REPRO(
    "合上页面，独立默写完整的 AC 自动机（insert + BFS 建 Trie 图 + Fail 树拓扑汇总），用暴力 string::find 对随机生成的 20 个模式串和长度 500 的文本串（字符集 {'a', 'b'}）对拍 2000 组。",
    "刻意构造模式串 \"a\", \"aa\", ..., \"a^500\" 与文本串 \"a^100000\"，分别测试「每步暴力跳 fail」和「Fail 树拓扑汇总」的运行时间差距。",
))

M = MATH("数学补给：暴力跳 fail 的退化界与 Trie 图空间估算", [
    P("<b>1. 暴力跳 fail 为何会超时：</b>设所有模式串总长 $L = \\sum |P_i|$。构造 $k$ 个模式串为长度 $1, 2, \\dots, k$ 的全 <code>'a'</code> 串，满足 $1 + 2 + \\dots + k = \\frac{k(k+1)}{2} \\le L$，即 $k = \\Theta(\\sqrt{L})$。当文本串为长度为 $|T|$ 的全 <code>'a'</code> 串时，扫描后 $|T| - k$ 个字符每次都会停在深度 $k$ 的节点，暴力跳 <code>fail</code> 每步跳 $k$ 次，总复杂度高达 $\\Theta(|T|\\sqrt{L})$；对 $L = 2 \\times 10^5, |T| = 2 \\times 10^6$，操作量达 $10^9$ 级别必然超时。"),
    P("<b>2. Fail 树汇总严格线性：</b>扫描文本仅做 $|T|$ 次单步查表与加 1，拓扑汇总每条 Fail 树边恰访问一次（共 $tot \\le L$ 条边），总时间 $\\Theta(\\Sigma L + |T|)$，与最坏深度无关。"),
    P("<b>3. 内存估算：</b>节点数上限 $N = \\sum |P_i|$，<code>int tr[N][26]</code> 占 $104 N$ 字节。当 $N = 2 \\times 10^5$ 时约 21 MB；当 $N = 10^6$ 时约 104 MB，需注意空间限制（若字符集更大则考虑离线或 <code>vector</code> 邻接表）。"),
])

CHECK = [
    "能解释为何建 fail 必须用 BFS 且只能把深度 1 的儿子初始入队（不能把根 0 入队）。",
    "能独立写出 Trie 图补边 tr[u][c] = tr[fail[u]][c] 与 Fail 树拓扑汇总（或 BFS 逆序汇总）模板。",
    "能理解「模式串 x 是状态 u 的后缀」等价于「u 在 Fail 树中位于 x 的子树内」，并知道如何配合 DFS 序做离线查询。",
]

CH1 = CH(
    "AC 自动机（简单版 II）", "P3796", "提高+/省选-", "https://www.luogu.com.cn/problem/P3796",
    [P("多组测试数据（读到 $N = 0$ 结束）。每组给定 $N$（$N \\le 150$）个互不相同的小写模式串（每个长度 $\\le 70$）和 1 个小写文本串（长度 $\\le 10^6$），求出在文本串中<b>出现次数最多</b>的次数，并按输入顺序输出所有达到该最大出现次数的模式串。")],
    sample="输入：\n2\naba\nbab\nabababac\n1\nbeta\nalpha\n0\n\n输出：\n3\naba\n0\nbeta",
    hint=[
        "本题模式串总节点数不超过 150 * 70 = 10500，但有多组数据，清空时按 0..tot 逐个清零比每次全局 memset 更安全快速。",
        "直接套用 Fail 树拓扑汇总（或记录 BFS 序倒序累加），算出每个模式串的出现次数 vis[pos[i]]，再扫描一遍求最大值并按序输出。",
    ],
    idea=[
        "每组数据重置 <code>tot = 0</code> 并清空节点 0 的转移表；每次新建节点 <code>++tot</code> 时顺手把该节点的 <code>tr[tot][0..25]</code>、<code>fail[tot]</code>、<code>vis[tot]</code> 清零（按需清空，杜绝跨组污染）。",
        "插入全部 $N$ 个模式串并记录 <code>pos[i]</code>，BFS 建 Trie 图的同时顺便把出队顺序存进数组 <code>ord</code>。",
        "扫描文本串在停靠状态执行 <code>vis[u]++</code>；然后<b>倒序遍历 <code>ord</code></b> 执行 <code>vis[fail[x]] += vis[x]</code>（比再开入度数组更短），最后找出 <code>mx = max(vis[pos[i]])</code> 并按输入顺序输出全部满足条件的模式串。每组时间 $O(26 \\sum |P_i| + |T|)$。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 11005;
int tr[MAXN][26], fail[MAXN], vis[MAXN], pos[155], tot;
string pat[155];

int new_node() {
    ++tot;
    memset(tr[tot], 0, sizeof(tr[tot]));
    fail[tot] = 0;
    vis[tot] = 0;
    return tot;
}

void insert(const string& s, int id) {
    int u = 0;
    for (char ch : s) {
        int c = ch - 'a';
        if (!tr[u][c]) tr[u][c] = new_node();
        u = tr[u][c];
    }
    pos[id] = u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    while (cin >> n && n) {
        tot = 0;
        memset(tr[0], 0, sizeof(tr[0]));
        fail[0] = vis[0] = 0;
        for (int i = 1; i <= n; i++) {
            cin >> pat[i];
            insert(pat[i], i);
        }
        vector<int> ord;
        ord.reserve(tot);
        queue<int> q;
        for (int c = 0; c < 26; c++) {
            if (tr[0][c]) q.push(tr[0][c]);
        }
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            ord.push_back(u);
            for (int c = 0; c < 26; c++) {
                int v = tr[u][c];
                if (v) {
                    fail[v] = tr[fail[u]][c];
                    q.push(v);
                } else {
                    tr[u][c] = tr[fail[u]][c];
                }
            }
        }
        string text;
        cin >> text;
        int u = 0;
        for (char ch : text) {
            u = tr[u][ch - 'a'];
            vis[u]++;
        }
        for (int i = (int)ord.size() - 1; i >= 0; i--) {
            int x = ord[i];
            vis[fail[x]] += vis[x];
        }
        int mx = 0;
        for (int i = 1; i <= n; i++) mx = max(mx, vis[pos[i]]);
        cout << mx << '\n';
        for (int i = 1; i <= n; i++) {
            if (vis[pos[i]] == mx) cout << pat[i] << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("new_node() 按需清空 tr[tot], fail[tot], vis[tot]", "多组数据下彻底避免上一组虚边残留，且不浪费整表 memset 时间"),
        ("ord.push_back(u); 倒序累加 vis[fail[x]] += vis[x]", "利用 BFS 出队逆序即为合法 Fail 树拓扑序的性质，零额外入度数组"),
        ("mx = max(vis[pos[i]]);", "即使所有模式串出现 0 次（样例 2），mx=0 时仍正确输出全部模式串"),
    ],
    pitfalls=[
        "忘记清空根节点 0 的 tr[0][0..25]，会导致第二组数据把第一组的根儿子误入队。",
        "样例 2 提示：最大出现次数为 0 时，所有出现 0 次的模式串都要按序输出，因此 mx 初值设为 0 即可。",
    ],
)

CH2 = CH(
    "[NOI2011] 阿狸的打字机", "P2414", "省选/NOI-", "https://www.luogu.com.cn/problem/P2414",
    [P("给定一段长度 $\\le 10^5$ 的打字机操作串：小写字母表示在末尾键入该字符，<code>B</code> 表示退格删除末尾字符，<code>P</code> 表示打印当前串（按打印顺序编号为 $1, 2, \\dots$）。随后给出 $m$（$m \\le 10^5$）次询问 <code>(x, y)</code>，求第 $x$ 个打印串在第 $y$ 个打印串中出现了多少次。")],
    sample="输入：\naPaPBbP\n3\n1 2\n1 3\n2 3\n\n输出：\n2\n1\n0",
    hint=[
        "打字机逐字符键入与退格，本质上就是在 Trie 树上向下走儿子与向上回退父亲 fa[u]，总节点数不超过操作串长度 10^5。",
        "第 x 个串在第 y 个串中出现的次数 = 第 y 个串的所有前缀节点（即 Trie 上根到 pos[y] 的路径）中，有多少个落在 pos[x] 的 Fail 树子树内！",
        "把询问 (x, y) 按 y 离线挂起，重新模拟一遍打字机操作串：键入向下走时在 Fail 树 DFS 序位置 +1，退格时 -1，遇到第 y 个 'P' 时用树状数组查 pos[x] 的 Fail 树子树区间和！",
    ],
    idea=[
        "第一遍扫描操作串建 Trie：遇到字母 <code>c</code> 向下走并记录 <code>fa[v] = u</code>；遇到 <code>'B'</code> 回退 <code>u = fa[u]</code>；遇到 <code>'P'</code> 登记第 <code>++cntP</code> 个打印串的节点 <code>pos[cntP] = u</code>。注意 <code>build()</code> 只会填补原本为 0 的虚边，绝不改动原有真儿子边。",
        "建好 AC 自动机后，把所有边 <code>fail[i] -> i</code> 建成 Fail 树邻接表，一次 DFS 求出每个节点的 DFS 序区间 <code>[tin[u], tout[u]]</code>。",
        "把所有询问 <code>(x, y)</code> 挂到对应的第 <code>y</code> 次打印事件上。第二遍重放操作串：向下走一步给树状数组 <code>tin[u]</code> 加 1，退格给当前 <code>tin[u]</code> 减 1 并回退 <code>fa[u]</code>；遇到第 <code>y</code> 个 <code>'P'</code> 时，树状数组中为 1 的点恰好是第 <code>y</code> 个串的全部前缀，直接查询 <code>[tin[pos[x]], tout[pos[x]]]</code> 区间和即得答案！总时间 $O((|S| + m) \\log |S|)$。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int tr[MAXN][26], fa[MAXN], fail[MAXN], pos[MAXN], tot = 0;
vector<int> ftree[MAXN];
int tin[MAXN], tout[MAXN], dfn = 0;
int bit[MAXN], ans[MAXN];
vector<pair<int, int>> qs[MAXN];

void add(int i, int v) {
    for (; i <= dfn; i += i & -i) bit[i] += v;
}
int sum(int i) {
    int r = 0;
    for (; i > 0; i -= i & -i) r += bit[i];
    return r;
}

void dfs_fail(int u) {
    tin[u] = ++dfn;
    for (int v : ftree[u]) dfs_fail(v);
    tout[u] = dfn;
}

void build() {
    queue<int> q;
    for (int c = 0; c < 26; c++)
        if (tr[0][c]) q.push(tr[0][c]);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int c = 0; c < 26; c++) {
            int v = tr[u][c];
            if (v) {
                fail[v] = tr[fail[u]][c];
                q.push(v);
            } else {
                tr[u][c] = tr[fail[u]][c];
            }
        }
    }
    for (int i = 1; i <= tot; i++) ftree[fail[i]].push_back(i);
    dfs_fail(0);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    int u = 0, cntP = 0;
    for (char ch : s) {
        if (ch == 'P') {
            pos[++cntP] = u;
        } else if (ch == 'B') {
            u = fa[u];
        } else {
            int c = ch - 'a';
            if (!tr[u][c]) {
                tr[u][c] = ++tot;
                fa[tot] = u;
            }
            u = tr[u][c];
        }
    }
    build();

    int m;
    cin >> m;
    for (int i = 1; i <= m; i++) {
        int x, y;
        cin >> x >> y;
        qs[y].push_back({x, i});
    }

    u = 0;
    int p_idx = 0;
    for (char ch : s) {
        if (ch == 'P') {
            p_idx++;
            for (auto [x, qid] : qs[p_idx]) {
                int px = pos[x];
                ans[qid] = sum(tout[px]) - sum(tin[px] - 1);
            }
        } else if (ch == 'B') {
            add(tin[u], -1);
            u = fa[u];
        } else {
            u = tr[u][ch - 'a'];
            add(tin[u], 1);
        }
    }
    for (int i = 1; i <= m; i++) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("第一遍扫 s 建 Trie 并记 fa[tot] = u，第二遍重放 s 维护树状数组", "利用 build() 不会修改已有真儿子边的特性，无需额外保存原 Trie 邻接表"),
        ("tin[u] = ++dfn; ... tout[u] = dfn;", "Fail 树 DFS 序把子树点权和转化为连续区间 [tin[px], tout[px]] 求和"),
        ("挂在打印编号 p_idx 而非节点 u 上", "即使操作串在同一 Trie 节点多次执行 'P'，每次打印也只回答对应编号的询问，绝不重复计算"),
    ],
    pitfalls=[
        "询问是「第 x 个串在第 y 个串中出现几次」，离线要按 y 分组、查 x 的 Fail 树子树，切勿把 x 和 y 写反。",
        "如果改用直接 DFS 原 Trie，切记不能在 build() 补全虚边后的 tr 数组上遍历所有非零边，否则会沿虚边无限递归。",
    ],
)

LESSONS = [LESSON(
    34, "AC 自动机与 Trie 图、Fail 树",
    "从 BFS 构建 Trie 图实现 O(1) 多串转移，到借助 Fail 树拓扑汇总与 DFS 序攻克频次与离线子串统计。",
    80, ["AC自动机", "Trie图", "Fail树", "多模式匹配"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · AC 自动机", "《算法竞赛进阶指南》字符串章节"],
)]
