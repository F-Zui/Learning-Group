# -*- coding: utf-8 -*-
"""第 131 节 · DP 套 DP（自动机状态压缩）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "当题目要求「统计有多少个输入序列/树权值方案，使得对它跑一遍某个内层 DP 后得到的最终结果恰好等于 l」时，"
    "外层不能暴力枚举所有输入方案，因为方案数是指数级的。"
    "<b>DP 套 DP（自动机状态压缩）</b>的核心思路，是把内层 DP 当前层的整个 DP 数组视为一个有限状态节点，"
    "通过差分、上界截断或 BFS 可达态压缩，将其建造成一张确定有限自动机（DFA），再在自动机上跑外层计数 DP。"
    "本节先通过 LCS 差分压态拆解标准 DP 套 DP，再串联 AC 自动机 / KMP 自动机与树形 DP 套 DP。"
))
SEC.append(Q("内层 DP 负责判定或求最值，把内层 DP 的一整行状态压缩成自动机节点，外层只需在自动机上数路径。"))

# ================================================================ 主题 1：内层 DP 差分压态 + DP 套 DP
SEC.append(INTRO(
    "DP 套 DP：把内层 DP 的一行数组压缩为自动机状态",
    what=[P(
        "DP 套 DP（又称 DFA-DP）处理的是<b>「对输入对象计数，约束条件本身需要另一个 DP 才能算出」</b>的双层问题。"
        "设外层正在逐字符构造字符串 S（长度 n），内层 DP 维护一个随着 S 的前缀不断演化的状态向量 f。"
        "只要能把所有可能出现的向量 f 编码成数量不大的整数编号 s ∈ [0, M)，"
        "就可以预先算好转移表 <code>trans[s][c]</code>（当前内层状态为 s，末尾追加字符 c 后变成哪个内层状态），"
        "从而把整道题彻底转化为自动机上的线性计数 DP。"
    )],
    can=[L([
        "求解「LCS 恰好为 l 的字符串计数」「LIS 长度为 l 的序列计数」「胡牌/正则匹配判定计数」等问题，将 O(Σⁿ) 暴力压到 <b>O(n · M · Σ)</b>；",
        "支持与其他小型自动机（如禁止出现某子串、KMP 状态）做笛卡尔积联合转移；",
        "适用前提：内层 DP 的可达状态数 M 必须足够小（常见 10³ ~ 10⁵），通常依赖相邻差分 ∈ {0, 1}、值域剪枝或 BFS 发现最小可达态集合。"
    ])],
    frame=[
        C(r'''// DP 套 DP 四步标准骨架
// 1. 预处理自动机转移表 trans[mask][c]
for (int mask = 0; mask < (1 << k); ++mask) {
    decode(mask, f);                     // 还原内层当前行 f[0..k]
    for (int c = 0; c < SIGMA; ++c) {
        step_inner_dp(f, g, c);          // 跑一步内层 DP 转移得到下一行 g[0..k]
        trans[mask][c] = encode(g);      // 差分/哈希重新编码为下一状态
    }
}
// 2. 外层按位置逐字符在自动机上做计数 DP
dp[0][init_state] = 1;
for (int i = 0; i < n; ++i)
    for (int s = 0; s < M; ++s)
        for (int c = 0; c < SIGMA; ++c)
            dp[i + 1][trans[s][c]] += dp[i][s];''', "基本框架"),
        T(["模块", "职责与常见实现"], [
            ["encode / decode", "把内层数组压缩成位掩码（如 LCS 差分 0/1）或哈希编号"],
            ["trans[s][c]", "预处理自动机有向边，避免外层循环里重复解码"],
            ["外层计数 DP", "按位滚动数组累加路径数，可与禁串/数位上界状态做乘积"],
        ]),
        DIAG("steps",
             cap="DP 套 DP 的四个标准构建阶段",
             items=[
                 "写出判定/最值的内层 DP",
                 "发现单调差分性质并编码压态",
                 "预计算自动机转移表 trans[s][c]",
                 "在外层按位推进计数 DP",
             ]),
    ],
    cover="覆盖：DP 套 DP 定义 / 四步骨架 / 阶段图",
    think=[
        ("为什么要把内层 DP 的整行数组都编进状态，只记内层当前最大值 f[k] 行不行？",
         "结论：绝对不行，因为内层 DP 下一行的转移依赖上一行的全部位置。理由：以 LCS 为例，新字符 c 如果与 T[j] 匹配，转移式 g[j] = f[j - 1] + 1 需要用到上一行第 j - 1 列的值；只知道行尾 f[k] 根本推不出下一行，必须把整行 f[0..k] 完整保留在自动机状态里，才能满足无后效性。常见错路：试图省状态只记局部最值，导致转移方程无法闭合。"),
        ("如果在某些问题里内层状态编码理论空间很大（例如 4¹⁰），但实际从初始态出发能走到的状态很少，应该怎么建自动机？",
         "结论：改用 BFS（宽搜）动态发现可达状态，再用 map 或哈希表给每个新状态分配连续编号。理由：DP 套 DP 只需要维护从空串初态出发能到达的状态子集，实际可达态往往远少于理论乘积（例如麻将胡牌自动机仅几千个态）；BFS 边出队边跑内层单步转移并填 trans[id][c]，就能自动剔除所有不可达态。常见错路：盲目开数组枚举全部理论状态导致 MLE 或 TLE。"),
    ],
))

SEC.append(DERIVE(
    "LCS 内层 DP 的二进制差分压态与禁串联合推导",
    [P("问题：给定长度 k ≤ 15 的字符集 {N, O, I} 串 T，对每个 l ∈ [0, k] 统计长度为 n ≤ 1000、不含连续子串 \"NOI\" 且与 T 的最长公共子序列（LCS）长度恰好为 l 的字符串个数。内层 LCS 数组的每个元素最大到 15，直接存需要 16¹⁵ 个状态，怎么压到 2¹⁵？")],
    [("① 利用 LCS 数组的相邻单调差分压缩为 k 位掩码",
      [P("记 f[j] 为当前已构造的 S 前缀与 T[1..j] 的 LCS 长度（f[0] = 0）。把 T 的前缀延长 1 位最多只能让 LCS 增加 1，且绝不会减少，因此恒有 <b>0 ≤ f[j] - f[j - 1] ≤ 1</b>！令差分位 d[j] = f[j] - f[j - 1] ∈ {0, 1}，整行 f[1..k] 就与一个 k 位二进制整数 mask 一一对应，且当前整串的 LCS 值 f[k] 恰好等于 <code>__builtin_popcount(mask)</code>！状态数瞬间从 16¹⁵ 骤降为 2¹⁵ = 32768。")],
      [P("验证：设 T = \"NOI\"（k = 3），当前 S = \"NI\"。LCS 行为 f = [0, 1, 1, 2]，差分数组为 [1, 0, 1]，对应掩码 (101)₂ = 5，popcount(5) = 2 恰好是 LCS(\"NI\", \"NOI\") = 2。")]),
     ("② 联合禁止子串 \"NOI\" 的三态小自动机",
      [P("为了禁止 S 中出现连续子串 \"NOI\"，额外维护一个小状态 st ∈ {0, 1, 2}，表示当前 S 的后缀与 \"NOI\" 最长匹配了多少位：收到 'N' 时无论原 st 为何都转到 1；收到 'O' 时仅当 st == 1 转到 2，否则回 0；收到 'I' 时若 st == 2 则构成 \"NOI\" 直接丢弃该转移，否则回 0。")],
      [P("验证：跟踪 \"NNOI\"：初态 0 → 'N' 到 1 → 'N' 保持 1 → 'O' 到 2 → 'I' 触发禁串丢弃，不会漏判重叠前缀。")]),
     ("③ 复杂度核算与零态跳过",
      [P("预处理 trans[mask][c] 仅需 2ᵏ · k · 3 ≈ 1.5 × 10⁶ 次运算；外层滚动数组 dp[cur][mask][st] 规模仅 32768 × 3，总转移步数 n · 2ᵏ · 3 · 3，配合跳过 dp == 0 的无效态，C++17 轻松跑进时限。")],
      [P("验证：n = 3, T = \"NOI\" 时，长度 3 的串共 27 个，去掉唯一禁串 \"NOI\" 剩 26 个；所有答案之和必为 26，可用作程序自检不变量。")])],
    [P("结论：LCS 行的相邻差分落在 {0, 1} 内，可无损压缩为 k 位掩码并预计算转移表 trans[mask][c]，再与 3 态禁串自动机做乘积，即在 <b>O(n · 2ᵏ · 9)</b> 时间内一次性求出所有 l ∈ [0, k] 的答案。")],
    cover="覆盖：LCS 差分压态 / NOI 禁串自动机联合推导",
))

SEC.append(WALK(
    "DP 套 DP 落地：LCS 与禁串联合计数",
    [P('例题 · [TJOI2018] 游园会 · <a href="https://www.luogu.com.cn/problem/P4590" target="_blank" rel="noopener">洛谷 P4590</a> <span class="badge diff">省选/NOI-</span> —— 给定 n ≤ 1000 与长度 k ≤ 15 的串 T（字符集仅含 N、O、I），对每个 l = 0..k 求不含连续子串 "NOI" 且 LCS(S, T) = l 的长度 n 串 S 的个数，对 10⁹ + 7 取模。')],
    [("① 预处理 LCS 差分自动机 trans[mask][c]",
      [C(r'''const char ALPHA[3] = {'N', 'O', 'I'};
int full = 1 << k;
vector<array<int, 3>> trans(full);
for (int mask = 0; mask < full; ++mask) {
    int f[16] = {0}, g[16] = {0};
    for (int j = 1; j <= k; ++j)
        f[j] = f[j - 1] + ((mask >> (j - 1)) & 1);
    for (int c = 0; c < 3; ++c) {
        int nmask = 0;
        for (int j = 1; j <= k; ++j) {
            g[j] = max(g[j - 1], f[j]);
            if (T[j - 1] == ALPHA[c]) g[j] = max(g[j], f[j - 1] + 1);
            if (g[j] > g[j - 1]) nmask |= (1 << (j - 1));
        }
        trans[mask][c] = nmask;
    }
}''', "构建内层 LCS 自动机"),
       DIAG("flow", cap="P4590 预处理自动机与外层联合计数流程", items=[
           "枚举 mask ∈ [0, 2ᵏ-1] 解码为前缀和 f[0..k]",
           {"c": "g[j] = max({g[j-1], f[j], f[j-1]+(T[j-1]==c)})",
            "t": "枚举追加字符 c ∈ {N,O,I}，重编码得到 trans[mask][c]"},
           "外层滚动枚举位 i = 1..n、状态 (mask, st) 与字符 c",
           {"q": "st == 2 且 c == 'I' ？",
            "yes": "构成禁串 \"NOI\"，跳过转移",
            "no": "累加 dp[cur][mask][st] 到 dp[nxt][trans[mask][c]][nst]"},
           "按 __builtin_popcount(mask) 归类汇总输出 l = 0..k 的答案",
       ])],
      [P("把 decode → LCS 单行转移 → encode 全部提前离线算成 trans[mask][c]，外层循环只做 O(1) 查表加法，彻底省掉内层 k 倍开销。")]),
     ("② 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 1000000007;
const char ALPHA[3] = {'N', 'O', 'I'};

inline void addMod(int &a, int b) {
    a += b;
    if (a >= MOD) a -= MOD;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    string T;
    if (!(cin >> n >> k >> T)) return 0;

    int full = 1 << k;
    vector<array<int, 3>> trans(full);
    for (int mask = 0; mask < full; ++mask) {
        int f[16] = {0}, g[16] = {0};
        for (int j = 1; j <= k; ++j) {
            f[j] = f[j - 1] + ((mask >> (j - 1)) & 1);
        }
        for (int c = 0; c < 3; ++c) {
            int nmask = 0;
            for (int j = 1; j <= k; ++j) {
                g[j] = max(g[j - 1], f[j]);
                if (T[j - 1] == ALPHA[c]) g[j] = max(g[j], f[j - 1] + 1);
                if (g[j] > g[j - 1]) nmask |= (1 << (j - 1));
            }
            trans[mask][c] = nmask;
        }
    }

    // "NOI" 匹配状态转移表：-1 表示触发禁串
    const int nxtSt[3][3] = {
        {1, 0, 0}, // st=0
        {1, 2, 0}, // st=1 ("N")
        {1, 0, -1} // st=2 ("NO")
    };

    vector<array<int, 3>> dp(full, {0, 0, 0}), ndp(full, {0, 0, 0});
    dp[0][0] = 1;
    for (int step = 0; step < n; ++step) {
        for (int mask = 0; mask < full; ++mask) ndp[mask] = {0, 0, 0};
        for (int mask = 0; mask < full; ++mask) {
            for (int st = 0; st < 3; ++st) {
                int v = dp[mask][st];
                if (!v) continue;
                for (int c = 0; c < 3; ++c) {
                    int ns = nxtSt[st][c];
                    if (ns == -1) continue;
                    addMod(ndp[trans[mask][c]][ns], v);
                }
            }
        }
        dp.swap(ndp);
    }

    vector<int> ans(k + 1, 0);
    for (int mask = 0; mask < full; ++mask) {
        int l = __builtin_popcount(mask);
        for (int st = 0; st < 3; ++st) addMod(ans[l], dp[mask][st]);
    }
    for (int l = 0; l <= k; ++l) cout << ans[l] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("用静态数组 nxtSt[3][3] 表驱动禁串转移，内层跳过 v == 0 并用减法取模替代 % 运算，显著降低常数；空间仅需两个 32768 × 3 的 int 数组，不到 1 MB。")])],
    [P("竞赛用法：见到「统计与给定短串 LCS 恰好为 l 的串数」或「小值域单调内层 DP 计数」，直接压缩相邻差分为二进制掩码建 DFA。高频坑点：禁串状态转回时遇到 'N' 忘了回到 1 而错回 0。")],
    cover="覆盖：洛谷 P4590 / LCS DP 套 DP 落地",
    tags=["模型：DP 套 DP", "O(n · 2ᵏ · 9)", "坑：禁串回退与零态剪枝"],
    think=[
        ("如果把禁串从 \"NOI\" 换成 \"NNO\"，nxtSt[2][0]（已匹配 \"NN\" 再来一个 'N'）应该转移到哪个状态？",
         "结论：应该保持在状态 2，而不是回到状态 1 或 0。理由：后缀 \"NNN\" 依然以两个连续的 'N' 结尾，它与 \"NNO\" 的最长公共前后缀长度仍为 2，若下一位来 'O' 依然会拼出禁串 \"NNO\"。一般化的多字符禁串不要手写 if-else，直接用 KMP 失配函数建转移表（见挑战 1）最稳妥。常见错路：凭直觉把重复字符回退到 1 导致漏判 \"NNNO\"。"),
    ],
))

# ================================================================ 主题 2：经典字符串自动机计数 DP 与补集转换
SEC.append(INTRO(
    "自动机计数 DP 基础：在 AC 自动机 / KMP 自动机上数路径",
    what=[P(
        "DP 套 DP 的广义母型就是<b>自动机上的计数 DP</b>：当内层判定器本身就是多模式串匹配（AC 自动机）或单模式匹配（KMP）时，"
        "不需要自己设计编码，Trie 图的每个节点 u 就是现成的 DFA 状态，边 <code>tr[u][c]</code> 就是现成的转移表。"
        "当题目要求「至少出现一次给定模式串」时，正面要记录「是否已出现过」一维，改用<b>补集思维（总串数 Σᵐ - 永远不踩禁点的串数）</b>更简洁。"
    )],
    can=[L([
        "求解「长度为 m、至少包含/完全不含若干禁止模式串」的字符串计数，复杂度 <b>O(m · S · Σ)</b>（S 为 AC 自动机总节点数）；",
        "当 m 高达 10⁹ 且自动机节点数 S ≤ 100 时，可直接把转移边写成 S × S 邻接矩阵做矩阵快速幂，压到 <b>O(S³ log m)</b>（见挑战 1）。"
    ])],
    frame=[
        C(r'''// AC 自动机补集计数 DP 骨架
// 建 Trie 图并在 BFS 中下传危险标记：bad[u] |= bad[fail[u]]
dp[0][0] = 1;
for (int i = 0; i < m; ++i)
    for (int u = 0; u <= tot; ++u)
        if (!bad[u] && dp[i][u])
            for (int c = 0; c < 26; ++c) {
                int v = tr[u][c];
                if (!bad[v]) dp[i + 1][v] = (dp[i + 1][v] + dp[i][u]) % MOD;
            }
// 合法（至少命中一个词）= 26^m - sum_u dp[m][u]''', "基本框架"),
        DIAG("compare",
             cap="字符串计数路径对比：暴力枚举 vs 自动机计数 DP",
             left=("暴力枚举所有串", [
                 "逐个生成 26ᵐ 个字符串再跑匹配",
                 "指数级复杂度，m = 10 就彻底超时",
                 "无法利用相同前缀的合并性质"
             ]),
             right=("自动机计数 DP", [
                 "所有走到同一自动机节点 u 的前缀完全等价",
                 "直接把方案数累加在节点 u 上同步向前推进",
                 "复杂度压至 O(m · S · 26)，轻松应对 m = 100"
             ])),
    ],
    cover="覆盖：AC 自动机计数 DP / 补集转换 / 对比",
    think=[
        ("在 AC 自动机上做禁串计数时，如果模式串 A 是模式串 B 的真后缀（如 A = \"BC\", B = \"ABC\"），为什么必须写 bad[u] |= bad[fail[u]]？",
         "结论：不写这句会导致走到 B 的前缀或某延伸节点时漏判后缀 A 已经出现。理由：节点 u 只在插入完整串的末尾打上 bad 标记，若某节点表示的串自身不是模式串，但它的某个后缀（沿 fail 链向上）是模式串，那么踩到 u 就已经非法了；按 BFS 序执行 bad[u] |= bad[fail[u]] 能一次性把所有祖先失配链上的禁点标记向下传播干净。常见错路：只在 insert 末尾标 bad[u] = 1 却忘了在 build() 的 BFS 中继承 fail 的 bad 标记。"),
    ],
))

SEC.append(WALK(
    "用法 · AC 自动机计数 DP 落地：文本生成器",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4052" target="_blank" rel="noopener">洛谷 P4052 [JSOI2007] 文本生成器</a> <span class="badge diff">提高+/省选-</span> —— 给定 n ≤ 60 个仅含大写字母的模式串（单串长 ≤ 100），求长度为 m ≤ 100 且至少包含一个模式串的字符串总数，对 <b>10007</b> 取模。')],
    [("① 建 Trie 图并下传禁点标记",
      [C(r'''queue<int> q;
for (int c = 0; c < 26; ++c)
    if (tr[0][c]) q.push(tr[0][c]);
while (!q.empty()) {
    int u = q.front(); q.pop();
    bad[u] |= bad[fail[u]]; // 核心：若真后缀已命中模式串，则当前节点也不可达
    for (int c = 0; c < 26; ++c) {
        if (tr[u][c]) {
            fail[tr[u][c]] = tr[fail[u]][c];
            q.push(tr[u][c]);
        } else {
            tr[u][c] = tr[fail[u]][c]; // 补全 Trie 图转移边
        }
    }
}''', "构建 AC 自动机 Trie 图")],
      [P("补全不存在的转移边 tr[u][c] = tr[fail[u]][c] 后，每个节点都拥有完整的 26 条确定出边，外层 DP 无需再跳 fail 链。")]),
     ("② 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 10007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;

    vector<array<int, 26>> tr(1);
    tr[0].fill(0);
    vector<int> fail(1, 0), bad(1, 0);

    for (int i = 0; i < n; ++i) {
        string s;
        cin >> s;
        int u = 0;
        for (char ch : s) {
            int c = ch - 'A';
            if (!tr[u][c]) {
                tr[u][c] = (int)tr.size();
                tr.push_back({});
                tr.back().fill(0);
                fail.push_back(0);
                bad.push_back(0);
            }
            u = tr[u][c];
        }
        bad[u] = 1;
    }

    queue<int> q;
    for (int c = 0; c < 26; ++c) {
        if (tr[0][c]) q.push(tr[0][c]);
    }
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        bad[u] |= bad[fail[u]];
        for (int c = 0; c < 26; ++c) {
            int v = tr[u][c];
            if (v) {
                fail[v] = tr[fail[u]][c];
                q.push(v);
            } else {
                tr[u][c] = tr[fail[u]][c];
            }
        }
    }

    int tot = (int)tr.size();
    vector<int> dp(tot, 0), ndp(tot, 0);
    dp[0] = 1;
    for (int step = 0; step < m; ++step) {
        fill(ndp.begin(), ndp.end(), 0);
        for (int u = 0; u < tot; ++u) {
            if (!dp[u] || bad[u]) continue;
            int val = dp[u];
            for (int c = 0; c < 26; ++c) {
                int v = tr[u][c];
                if (!bad[v]) {
                    ndp[v] += val;
                    if (ndp[v] >= MOD) ndp[v] -= MOD;
                }
            }
        }
        dp.swap(ndp);
    }

    int all = 1;
    for (int i = 0; i < m; ++i) all = all * 26 % MOD;
    int illegal = 0;
    for (int u = 0; u < tot; ++u) {
        if (!bad[u]) illegal = (illegal + dp[u]) % MOD;
    }
    cout << (all - illegal + MOD) % MOD << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总节点数 tot ≤ 6001，m ≤ 100，时间复杂度 O(m · tot · 26) ≈ 1.5 × 10⁷ 次加法；最后用 26ᵐ 减去全程避开 bad 点的串数即得至少命中一次的合法串数。")])],
    [P("竞赛用法：多模式串禁止/至少出现计数直接套 AC 自动机 + 滚动计数 DP + 补集转换。三大高频坑：忘记 bad[u] |= bad[fail[u]]、看错模数 10007、减法未补 + MOD。")],
    cover="覆盖：AC 自动机计数 DP / 洛谷 P4052",
    tags=["模型：AC 自动机 DP", "补集计数", "坑：fail 下传 bad 与模 10007"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（内层 LCS 差分下标错位）：</b>f[0] = 0 且差分位 d[j] = f[j] - f[j - 1] 对应二进制第 j - 1 位，若误写成第 j 位，会使掩码越界到 1 &lt;&lt; k 且漏掉第 0 位。",
    "<b>错 2（外层禁串匹配失配回退写错）：</b>手写禁串自动机时最容易在「连续匹配到新起点字符」时错回到 0（例如 st = 2 遇到 'N' 必须转 1 而非 0），建议统一打表 nxtSt 或用 KMP 自动机生成。",
    "<b>错 3（AC 自动机未沿 fail 下传标记）：</b>在 P4052 中，必须在 BFS 建 fail 时写 <code>bad[u] |= bad[fail[u]]</code>，否则当短模式串是长串后缀时会严重多算非法串。",
    "<b>错 4（树形 DP 套 DP 忘压差值导致状态爆炸）：</b>如挑战 2 的树上最大权独立集计数，直接记录 (f[u][0], f[u][1]) 两维均达 nk 会爆内存，必须转存 (f[u][0], max(0, f[u][1] - f[u][0])) 把第二维压进 [0, k]。",
]))

SEC.append(REPRO(
    "独立默写 P4590 的 LCS 差分编码/解码与转移预计算，用 n ≤ 7、k ≤ 4 的 3ⁿ 全暴力程序对拍 200 组，核对所有 l = 0..k 的输出以及总和等于无 \"NOI\" 串数。",
    "尝试在 P4052 中故意删去 <code>bad[u] |= bad[fail[u]]</code>，构造输入 n = 2、模式串为 \"BC\" 与 \"ABD\"、m = 3 的反例观察结果偏差。",
))

M = MATH("数学补给：DP 套 DP 状态数估算与树上卷积复杂度", [
    P("LCS 差分压缩为何严格是 2ᵏ？因为对任意 1 ≤ j ≤ k，增加 T 的一个字符最多使匹配边多 1 条，故 f[j] - f[j - 1] ∈ {0, 1}；且在 P4590 中，k ≤ 15 时 2ᵏ = 32768，外层滚动数组占用 2 × 32768 × 3 × 4 B ≈ 0.75 MB，时间约 1000 × 32768 × 9 ≈ 2.9 × 10⁸ 次简单加法（跳过 0 态后实际远少于 10⁸）。"),
    P("在树形 DP 套 DP（见挑战 2）中，记子树大小为 sz[u]，若对每条边 (u, v) 做背包合并耗时 O(sz[u] · sz[v] · k⁴)，由于树上每一对节点只会在它们的 LCA 处各贡献一次乘积，全树所有边的 ∑ sz[u] · sz[v] = C(n, 2) = O(n²)，因此整体时间复杂度并非 O(n³) 而是严格的 <b>O(n² k⁴)</b>。"),
])

CHECK = [
    "能解释 DP 套 DP 的核心思想：为何能把内层 DP 的一行数组抽象成确定有限自动机的单个节点。",
    "能独立证明 LCS 行相邻差分为 0 或 1，并无误写出 encode / decode 与 trans[mask][c] 预处理代码。",
    "能说明 KMP/AC 自动机计数 DP 的补集转换方法，以及在树形 DP 套 DP 中如何利用差值上界压状态。",
]

CH1 = CH(
    "[HNOI2008] GT考试（KMP 自动机 + 矩阵加速外层 DP）", "P3193", "提高+/省选-", "https://www.luogu.com.cn/problem/P3193",
    [P("给定整数 N, M, K（1 ≤ N ≤ 10⁹，1 ≤ M ≤ 20，2 ≤ K ≤ 1000）以及一个长度为 M 的数字串 X（仅含 '0'..'9'）。求长度为 N、且不包含连续子串 X 的数字串个数，对 K 取模。")],
    sample="输入：\n4 3 100\n111\n\n输出：\n81",
    hint=[
        "N 高达 10⁹ 不能逐位跑外层 DP，但模式串长度 M ≤ 20 极小，KMP 匹配状态只有 0..M-1 共 M 个。",
        "枚举每个合法状态 i ∈ [0, M - 1] 与下一位数字 c ∈ '0'..'9'，用 KMP 失配指针算出转移到的状态 j；若 j < M 则把转移矩阵 A[i][j] 加 1，最后求 Aᴺ。",
    ],
    idea=[
        "对长度 M 的禁用串 X 预处理 KMP 失配数组 nxt[1..M]（1-indexed）。",
        "构建 M × M 转移矩阵 A：枚举当前已匹配长度 i ∈ [0, M - 1] 与追加数字 c ∈ '0'..'9'，沿 nxt 链回跳直到匹配或回到 0，得到新匹配长度 j；若 j < M，则 A[i][j]++（j == M 说明触发禁串，不连边）。",
        "外层 DP 等价于初始行向量 [1, 0, …, 0] 右乘 Aᴺ；用矩阵快速幂在 O(M³ log N) 时间内算出 Aᴺ，累加第一行 ∑_{j=0}^{M-1} (Aᴺ)[0][j] mod K 即可。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int M, K;

struct Mat {
    int a[20][20];
    Mat(int diag = 0) {
        memset(a, 0, sizeof(a));
        if (diag) for (int i = 0; i < M; ++i) a[i][i] = diag % K;
    }
};

Mat operator*(const Mat &x, const Mat &y) {
    Mat r;
    for (int i = 0; i < M; ++i) {
        for (int k = 0; k < M; ++k) {
            if (!x.a[i][k]) continue;
            for (int j = 0; j < M; ++j) {
                r.a[i][j] = (r.a[i][j] + x.a[i][k] * y.a[k][j]) % K;
            }
        }
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    long long N;
    string s;
    if (!(cin >> N >> M >> K >> s)) return 0;
    s = " " + s; // 1-indexed

    vector<int> nxt(M + 1, 0);
    for (int i = 2, j = 0; i <= M; ++i) {
        while (j && s[j + 1] != s[i]) j = nxt[j];
        if (s[j + 1] == s[i]) ++j;
        nxt[i] = j;
    }

    Mat base;
    for (int i = 0; i < M; ++i) {
        for (char c = '0'; c <= '9'; ++c) {
            int j = i;
            while (j && s[j + 1] != c) j = nxt[j];
            if (s[j + 1] == c) ++j;
            if (j < M) base.a[i][j] = (base.a[i][j] + 1) % K;
        }
    }

    Mat res(1);
    while (N > 0) {
        if (N & 1) res = res * base;
        base = base * base;
        N >>= 1;
    }

    int ans = 0;
    for (int j = 0; j < M; ++j) ans = (ans + res.a[0][j]) % K;
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("while (j && s[j + 1] != c) j = nxt[j];", "模拟 KMP 收到新字符 c 后的确定自动机转移目标状态 j"),
        ("if (j < M) base.a[i][j]++", "丢弃进入禁止态 M 的转移边，其余合法边全部记入转移矩阵"),
        ("res = res * base;", "把外层 N 步线性自动机计数压成 O(M³ log N) 矩阵快速幂"),
    ],
    pitfalls=[
        "K 是任意模数（不保证质数且可能很小），初始化单位矩阵时对角线要写成 1 % K，防止极端情况出错。",
        "KMP 下标若混用 0-indexed 与 1-indexed 极易写歪，统一在串前补一个空格按 1..M 处理最不容易出错。",
    ],
)

CH2 = CH(
    "[SDOI/SXOI2022] 小 N 的独立集（树形 DP 套 DP）", "P8352", "省选/NOI-", "https://www.luogu.com.cn/problem/P8352",
    [P("给定一棵 n 个节点的树（1 ≤ n ≤ 1000）和整数 k（1 ≤ k ≤ 5）。每个节点可独立赋一个 [1, k] 内的整数点权（共 kⁿ 种赋权方案）。对每个 s = 1, 2, …, nk，统计最大权独立集权值恰好为 s 的赋权方案数，对 10⁹ + 7 取模。")],
    sample="输入：\n2 2\n1 2\n\n输出：\n1\n3\n0\n0",
    hint=[
        "内层求树上最大权独立集只需维护 (f[u][0], f[u][1])，令 g[u] = max(f[u][0], f[u][1])，观察差值 d = g[u] - f[u][0] 的取值上界是多少？",
        "因为 f[u][1] = w[u] + ∑ f[v][0] ≤ w[u] + ∑ g[v] = w[u] + f[u][0]，所以差值 d 永远落在 [0, k] 内！把外层状态压成 (f[u][0], d) 即可做树上背包合并。",
    ],
    idea=[
        "内层最大权独立集 DP 中，令 f₀ = f[u][0]、g = max(f[u][0], f[u][1])、d = g - f₀。由于每个儿子的 g[v] ≥ f[v][0]，恒有 f[u][1] - f[u][0] = w[u] + ∑(f[v][0] - g[v]) ≤ w[u] ≤ k，因此 0 ≤ d ≤ k！",
        "核对合并儿子 v（状态 (f0_v, d_v)）到当前 u（状态 (f0_u, d_u)）的转移：新的 f0' = f0_u + (f0_v + d_v)；新的 g' = max(f0_u + f0_v + d_v, f1_u + f0_v) = f0_u + f0_v + max(d_u, d_v)，于是新差值 d' = g' - f0' = max(0, d_u - d_v)！竟然完全不需要保留 f1_u < f0_u 的负差值！",
        "设 dp[u][f0][d] 表示在子树 u 中赋权使内层状态为 (f0, d) 的方案数。叶子初值对每个 w ∈ [1, k] 设 dp[u][0][w] = 1；按树上背包逐儿子卷积合并，维护 f0 上界 lim[u] = k · (sz[u] - 1)，整体复杂度 O(n² k⁴)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 1000000007;

inline void addMod(int &a, long long b) {
    a = (int)((a + b) % MOD);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, k;
    if (!(cin >> n >> k)) return 0;

    vector<vector<int>> adj(n + 1);
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }

    vector<int> sz(n + 1, 0);
    vector<vector<array<int, 6>>> dp(n + 1);

    function<void(int, int)> dfs = [&](int u, int fa) {
        sz[u] = 1;
        dp[u].assign(1, {0, 0, 0, 0, 0, 0});
        for (int w = 1; w <= k; ++w) dp[u][0][w] = 1;

        for (int v : adj[u]) {
            if (v == fa) continue;
            dfs(v, u);
            int limU = k * (sz[u] - 1);
            int limV = k * (sz[v] - 1);
            int newLim = k * (sz[u] + sz[v] - 1);
            vector<array<int, 6>> nxt(newLim + 1, {0, 0, 0, 0, 0, 0});

            for (int f0u = 0; f0u <= limU; ++f0u) {
                for (int du = 0; du <= k; ++du) {
                    int vu = dp[u][f0u][du];
                    if (!vu) continue;
                    for (int f0v = 0; f0v <= limV; ++f0v) {
                        for (int dv = 0; dv <= k; ++dv) {
                            int vv = dp[v][f0v][dv];
                            if (!vv) continue;
                            int nf0 = f0u + f0v + dv;
                            int nd = max(0, du - dv);
                            addMod(nxt[nf0][nd], 1LL * vu * vv);
                        }
                    }
                }
            }
            sz[u] += sz[v];
            dp[u].swap(nxt);
            vector<array<int, 6>>().swap(dp[v]); // 及时释放儿子内存
        }
    };

    dfs(1, 0);
    vector<int> ans(n * k + 1, 0);
    int lim1 = k * (sz[1] - 1);
    for (int f0 = 0; f0 <= lim1; ++f0) {
        for (int d = 0; d <= k; ++d) {
            if (dp[1][f0][d]) addMod(ans[f0 + d], dp[1][f0][d]);
        }
    }
    for (int s = 1; s <= n * k; ++s) cout << ans[s] << '\n';
    return 0;
}''',
    explain=[
        ("int nf0 = f0u + f0v + dv;", "合并儿子 v 后，u 不选时的最大权加上儿子的 g[v] = f0v + dv"),
        ("int nd = max(0, du - dv);", "差值截断为非负后依然对后续所有合并完全无后效性，把第二维压到 0..k"),
        ("vector<array<int, 6>>().swap(dp[v]);", "合并完立即回收儿子 DP 数组，保证树深较大时空间依然极小"),
    ],
    pitfalls=[
        "最终节点 1 的最大权独立集值是 g[1] = f0 + d，而不是单独的 f0，汇总时务必累加到 ans[f0 + d]。",
        "枚举 f0u、f0v 时必须紧贴当前子树大小上界 k * (sz - 1) 并跳过零状态，否则复杂度会从 O(n² k⁴) 退化到 O(n³ k⁴) 导致 TLE。",
    ],
)

LESSONS = [LESSON(
    131, "DP 套 DP（自动机状态压缩）",
    "掌握将内层 DP 数组通过差分与差值截断压成有限自动机、再由外层做计数 DP 的建模方法，并融通 AC/KMP 自动机与树形 DP 套 DP。",
    85, ["DP 套 DP", "自动机", "内层状态压缩"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · DP 套 DP / AC 自动机", "NOI / 省选真题题解（TJOI2018、SDOI2022）"],
)]
