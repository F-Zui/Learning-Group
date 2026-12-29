# -*- coding: utf-8 -*-
"""第 71 节 · 2-SAT 问题"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "当题目存在 <code>n</code> 个二选一布尔决策（选或不选、取 0 或 1、做满式或汉式），且每条限制至多牵扯其中<b>两个</b>变量时，"
    "这就是经典的 <b>2-SAT（2-Satisfiability）问题</b>。"
    "虽然一般 3-SAT 是 NP-Complete 问题，但 2-SAT 可以通过<b>拆点建逻辑蕴含图 + Tarjan 强连通分量缩点</b>，"
    "在严格 <b><code>O(n + m)</code></b> 时间内完成可行性判定并构造出一组满足全部约束的合法方案。"
))
SEC.append(Q(
    "2-SAT 的核心是把“至少成立一个”（A ∨ B）改写成两条对称的逆否蕴含边（¬A → B 与 ¬B → A）；"
    "缩点后只要同一变量的真假不在同一 SCC，取 Tarjan 编号更小（拓扑序更靠后）的一侧即得合法解。"
))

# ================================================================ 主题 1：2-SAT 蕴含图建模与 Tarjan 构造
SEC.append(INTRO(
    "2-SAT 拆点建图与逆拓扑序取值框架",
    what=[P(
        "给定 <code>n</code> 个布尔变量 <code>x<sub>1</sub>, ..., x<sub>n</sub> ∈ {0, 1}</code> 和 <code>m</code> 条二元逻辑约束（均可化为若干条形如 <code>(x<sub>i</sub> = a) ∨ (x<sub>j</sub> = b)</code> 的析取子句）。"
        "把每个变量 <code>i</code> 拆成两个图论节点：通常令 <b><code>i</code> 表示 <code>x<sub>i</sub> = 0</code>（假）</b>、<b><code>i + n</code> 表示 <code>x<sub>i</sub> = 1</code>（真）</b>（或用 <code>2i, 2i+1</code>，取反直接 <code>^ 1</code>）。"
        "图中有向边 <code>p → q</code> 的含义是<b>“若状态 p 成立，则状态 q 必须成立”</b>。"
    )],
    can=[L([
        "在 <b><code>O(n + m)</code></b> 时间内判断全部约束是否存在可行解，并在有解时构造一组具体赋值；",
        "统一表达析取（或）、互斥、强制取真/假、相等、不等（异或）等所有二元布尔条件；",
        "失效边界：若单条约束同时牵涉 3 个及以上变量（3-SAT），无法直接化为蕴含图；但若少数特殊点有 3 种选择（如 NOI2017 游戏），可枚举转化回 2-SAT。",
    ])],
    frame=[
        T(["逻辑约束", "等价蕴含关系", "连边方式（设 ¬p 为 p 的反状态）"], [
            ["<code>p ∨ q</code>（至少一个成立）", "<code>¬p → q</code> 且 <code>¬q → p</code>", "<code>add(not_p, q); add(not_q, p);</code>"],
            ["<code>p</code> 必须成立（单点强制）", "<code>¬p → p</code>", "<code>add(not_p, p);</code>（选 ¬p 会推出矛盾）"],
            ["<code>p</code> 与 <code>q</code> 不能同真（互斥）", "<code>p → ¬q</code> 且 <code>q → ¬p</code>", "<code>add(p, not_q); add(q, not_p);</code>"],
            ["<code>p == q</code>（同真同假）", "<code>p ↔ q</code> 且 <code>¬p ↔ ¬q</code>", "连 4 条边：<code>p→q, q→p, ¬p→¬q, ¬q→¬p</code>"],
            ["<code>p != q</code>（一真一假）", "<code>p ↔ ¬q</code> 且 <code>¬p ↔ q</code>", "连 4 条边：<code>p→¬q, ¬q→p, ¬p→q, q→¬p</code>"],
        ]),
        C(r'''// 节点约定：id(i, 0) = i 表示 x_i = 0，id(i, 1) = i + n 表示 x_i = 1
auto id = [&](int i, int val) { return i + val * n; };
// 约束：(x_i == a) || (x_j == b)
add_edge(id(i, a ^ 1), id(j, b));
add_edge(id(j, b ^ 1), id(i, a));

for (int u = 1; u <= 2 * n; ++u)
    if (!dfn[u]) tarjan(u);
for (int i = 1; i <= n; ++i)
    if (scc[id(i, 0)] == scc[id(i, 1)]) return cout << "IMPOSSIBLE\n", 0;
// Tarjan 编号越小，在缩点 DAG 上拓扑序越靠后
for (int i = 1; i <= n; ++i)
    ans[i] = (scc[id(i, 1)] < scc[id(i, 0)]) ? 1 : 0;''', "2-SAT 拆点、判无解与构造解最小骨架"),
        DIAG("steps",
             cap="2-SAT 标准求解四阶段",
             items=[
                 "每变量拆成真/假两点（共 2n 点）",
                 "每条约束连对称逆否蕴含边",
                 "对 2n 个点跑 Tarjan 求 SCC",
                 "判 scc[x]==scc[¬x]，取编号更小者",
             ]),
    ],
    cover="覆盖：拆点映射 / 常见逻辑连边表 / 2-SAT 四步框架",
    think=[
        ("如果题目要求“变量 x_i 必须取 1”，为什么只需连一条单向边 (x_i = 0) → (x_i = 1) 就够了，而不用连双向边？",
         "结论：连 (x_i = 0) → (x_i = 1) 就能强制 Tarjan 选 1，绝不能再连反向边。理由：在蕴含图中，连 0 → 1 意味着“假设 x_i = 0，则可推出 x_i = 1”，那么若图中存在路径从 1 回到 0，两者进入同一 SCC 自动判无解；否则在缩点 DAG 上 1 处于 0 的下游，Tarjan 编号满足 scc[1] < scc[0]，程序必定选 x_i = 1。常见错路：错连双向边 0 ↔ 1，直接让 0 和 1 强连通导致必然误判无解。"),
    ],
))

SEC.append(DERIVE(
    "2-SAT 充要条件与“为何选 scc 更小者”的严格证明",
    [P(
        "问题：为什么有解当且仅当不存在 <code>scc[i] == scc[i+n]</code>？在有解时，为什么一定要选 <code>scc</code> 编号<b>较小</b>的状态，选较大为什么会错？"
    )],
    [("① 对称性与无解充要条件",
      [P(
          "因为每条约束都同时连了原命题 <code>p → q</code> 与逆否命题 <code>¬q → ¬p</code>，整张蕴含图具有严格的反对称性："
          "路径 <code>p ⇝ q</code> 存在，当且仅当路径 <code>¬q ⇝ ¬p</code> 存在。"
          "若某变量 <code>x</code> 满足 <code>scc[x] == scc[¬x]</code>，则 <code>x ⇝ ¬x</code> 且 <code>¬x ⇝ x</code>，无论取真取假都会推出自身否定，必然无解。"
      )],
      [P(
          "验证：仅连 <code>¬p → q</code> 而不连逆否边 <code>¬q → p</code> 时，若另有一条链 <code>q ⇝ ¬p</code>，虽不会让 <code>p</code> 与 <code>¬p</code> 同块，却可能漏掉从 <code>¬q</code> 出发的推导矛盾。"
      )]),
     ("② 为什么必须选拓扑序靠后（即 Tarjan 编号更小）的状态",
      [P(
          "若蕴含图存在路径 <code>(x = 0) ⇝ (x = 1)</code>（但无反向路径），这表示“若选 0 则被迫推出 1，产生矛盾；若选 1 则不会推出 0，完全安全”。"
          "在缩点 DAG 中，安全的一侧 <code>(x = 1)</code> 位于下游（拓扑序更靠后）。"
          "由第 69 节结论，Tarjan 的 SCC 编号是<b>逆拓扑序</b>——越靠下游，<code>scc</code> 编号越<b>小</b>。"
          "因此按 <code>scc[id(i, 1)] &lt; scc[id(i, 0)]</code> 取值，永远优先选不会向下游推出矛盾的那个状态。"
      ),
       DIAG("compare",
            cap="构造可行解时：选 scc 更小 vs 错误选 scc 更大",
            left=("正确：选 scc[v] 更小（拓扑序靠后）", [
                "若存在 0 → 1，则 scc[1] < scc[0]",
                "选择 1，不会沿边推出 0",
                "结合反对称性，绝不会推出任何已选状态的否定",
            ]),
            right=("错误：选 scc[v] 更大（拓扑序靠前）", [
                "存在 0 → 1 时 scc[0] > scc[1]",
                "强行选 0 会立刻沿有向边推出 1",
                "同一变量同时要求为 0 和 1，方案直接非法",
            ]))],
      [P(
          "验证：最小单变量约束 <code>x_1 = 1</code> 连边 <code>0 → 1</code>。Tarjan 从 0 出发先结算 1 得 <code>scc[1] = 1</code>，再结算 0 得 <code>scc[0] = 2</code>；"
          "判定 <code>scc[1] &lt; scc[0]</code> 为真，输出 <code>x_1 = 1</code>，完全正确。"
      )])],
    [P(
        "结论：在对称蕴含图上，2-SAT 有解 ⇔ 对所有 <code>i</code> 有 <code>scc[i] != scc[i+n]</code>；"
        "有解时令 <code>x<sub>i</sub> = (scc[i+n] &lt; scc[i])</code> 必构造出一组满足全部 <code>m</code> 条约束的合法解。"
    )],
    cover="覆盖：对称蕴含图 / 无解充要条件 / 逆拓扑序取值证明",
    think=[
        ("如果改用 Kosaraju 算法求 SCC（第一遍后序、第二遍在反图上编号），取值时的不等号还是 `scc[true] < scc[false]` 吗？",
         "结论：不是！Kosaraju 编号是正拓扑序，必须改为 scc[true] > scc[false]。理由：不管用哪种算法求强连通分量，真正决定安全性的永远是缩点 DAG 上的拓扑先后——必须选拓扑序靠后（下游）的状态；Tarjan 产出逆拓扑序所以选编号小的，而 Kosaraju 产出正拓扑序所以选编号大的。常见错路：死背“小于号”却换了 Kosaraju 或手动重编号后忘记反转符号。"),
    ],
))

SEC.append(WALK(
    "主题 1 落地：2-SAT 判定与百万规模线性构造",
    [P(
        '例题 · 【模板】2-SAT · '
        '<a href="https://www.luogu.com.cn/problem/P4782" target="_blank" rel="noopener">洛谷 P4782</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '给定 <code>n, m &lt;= 10<sup>6</sup></code>，每条约束形如 <code>i a j b</code> 表示“<code>x<sub>i</sub> = a</code> 或 <code>x<sub>j</sub> = b</code>”（<code>a, b ∈ {0, 1}</code>）。'
        '若无解输出 <code>IMPOSSIBLE</code>，否则输出 <code>POSSIBLE</code> 及任意一组 <code>x<sub>1</sub>..x<sub>n</sub></code>。'
    )],
    [("① 2n 点建图、静态前向星存 2m 条边",
      [C(r'''// 约定：i 表示 x_i = 0，i + n 表示 x_i = 1
// 约束 (x_i == a) || (x_j == b) 等价于：
//   (x_i == !a) -> (x_j == b)  与  (x_j == !b) -> (x_i == a)
add_edge(i + (a ^ 1) * n, j + b * n);
add_edge(j + (b ^ 1) * n, i + a * n);''', "对称连边映射"),
       DIAG("flow", cap="2-SAT 建图、Tarjan 缩点与输出可行解流程", items=[
           "读入 n, m；为每条 (i,a,j,b) 连两条逆否边（共 2n 点, 2m 边）",
           {"c": "for (u = 1..2*n) if (!dfn[u]) tarjan(u);", "t": "求所有 2n 个状态节点的强连通分量"},
           {"q": "存在 i 满足 scc[i] == scc[i + n]？", "yes": "输出 IMPOSSIBLE 并结束", "no": "一定有解，输出 POSSIBLE"},
           {"c": "ans[i] = (scc[i + n] < scc[i]);", "t": "取逆拓扑序编号更小的一侧，输出 x_1..x_n"},
       ])],
      [P(
          "本题 <code>n, m</code> 均高达 <code>10<sup>6</sup></code>，总点数达 <code>2 &times; 10<sup>6</sup></code>、边数达 <code>2 &times; 10<sup>6</sup></code>，用静态链式前向星避免 <code>vector</code> 动态扩容的额外开销。"
      )]),
     ("② 完整程序（P4782 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 2000005;
const int M = 2000005;

int n, m;
int head[N], to[M], nxt[M], ecnt;
int dfn[N], low[N], timer, scc[N], scc_cnt;
int stk[N], top;
bool in_stk[N];

void add_edge(int u, int v) {
    to[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    in_stk[u] = true;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) {
            tarjan(v);
            low[u] = min(low[u], low[v]);
        } else if (in_stk[v]) {
            low[u] = min(low[u], dfn[v]);
        }
    }
    if (dfn[u] == low[u]) {
        ++scc_cnt;
        while (true) {
            int x = stk[top--];
            in_stk[x] = false;
            scc[x] = scc_cnt;
            if (x == u) break;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int k = 0; k < m; ++k) {
        int i, a, j, b;
        cin >> i >> a >> j >> b;
        add_edge(i + (a ^ 1) * n, j + b * n);
        add_edge(j + (b ^ 1) * n, i + a * n);
    }
    for (int u = 1; u <= 2 * n; ++u)
        if (!dfn[u]) tarjan(u);
    for (int i = 1; i <= n; ++i) {
        if (scc[i] == scc[i + n]) {
            cout << "IMPOSSIBLE\n";
            return 0;
        }
    }
    cout << "POSSIBLE\n";
    for (int i = 1; i <= n; ++i)
        cout << (scc[i + n] < scc[i] ? 1 : 0) << (i == n ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度严格 <code>O(n + m)</code>，所有点数组必须按 <code>2n</code> 开到 <code>2 &times; 10<sup>6</sup></code> 以上。"
      )])],
    [P(
        "竞赛用法：2-SAT 模板最大的低级失误是数组仍按 <code>n</code> 开而不是 <code>2n</code>，以及循环写成了 <code>u &lt;= n</code> 漏掉真值半区 <code>n+1..2n</code>。"
    )],
    cover="覆盖：洛谷 P4782 / 2-SAT 线性模板",
    tags=["模型：2-SAT模板", "O(n+m)", "坑：点数组必须开2n"],
    think=[
        ("如果在 P4782 中出现同一变量的约束（例如 i == j 且 a == b == 1，表示 x_i = 1 或 x_i = 1），上面的两条对称连边还正确吗？",
         "结论：完全正确，且自动退化为强制取 1 的规则。理由：当 i == j 且 a == b == 1 时，两条语句都执行 add_edge(i, i + n)，即连了一条 (x_i = 0) → (x_i = 1) 的蕴含边（重边对 Tarjan 无影响），迫使 scc[i+n] < scc[i] 从而必选 1；若 a != b（即 x_i = 0 或 x_i = 1 永真），则连出两条自环，同样不影响任何连通性。常见错路：画蛇添足地特判 i == j 并错删了强制赋值约束。"),
    ],
))

# ================================================================ 主题 2：文字约束解析、多测清空与 3 选 1 化归
SEC.append(INTRO(
    "实战建模技巧：字符条件解析、多测清空与 3-SAT 退化枚举",
    what=[P(
        "比赛中的 2-SAT 很少直接给数字 <code>(i, a, j, b)</code>，通常会包装成字符标签（如满汉全席的 <code>m3 / h1</code>）、党派配对（<code>2k-1</code> 与 <code>2k</code> 二选一），"
        "或者给出极少量（<code>d &lt;= 8</code>）三选一的自由位置，要求外层 <code>2<sup>d</sup></code> 枚举后内层调用 2-SAT 判定。"
    )],
    can=[L([
        "编写简洁的 <code>parse(string)</code> 函数把文字需求统一映射到 <code>(变量编号, 布尔值)</code>；",
        "多组测试或外层 <code>2<sup>d</sup></code> 枚举时，按 <code>2n</code> 精确清空 <code>head, dfn, low, scc, in_stk</code> 与 <code>ecnt, timer, scc_cnt, top</code>，确保单次清空仅 <code>O(n)</code>；",
        "遇到三选一位置（A / B / C），只需枚举禁用 A（剩余 {B,C}）与禁用 B（剩余 {A,C}）两种情况，因为它们的并集已覆盖全部三种选择，把 <code>3<sup>d</sup></code> 降为 <code>2<sup>d</sup></code>！",
    ])],
    frame=[
        T(["常见包装形式", "二元变量映射方法", "关键细节"], [
            ["<code>m3 h1</code>（满式/汉式）", "材料 <code>i</code>：<code>0</code> 表满式、<code>1</code> 表汉式", "编号可能多位数，用 <code>stoi(s.substr(1))</code> 解析"],
            ["成对代表 <code>2k-1</code> 与 <code>2k</code>", "把 <code>1..2n</code> 转为 0-based <code>0..2n-1</code>，同党另一人即 <code>u ^ 1</code>", "互斥 <code>(u, v)</code> 直接连 <code>u → v^1</code> 与 <code>v → u^1</code>"],
            ["至多 <code>d &lt;= 8</code> 个 3 选 1 点", "每点枚举禁止 <code>A</code> 或禁止 <code>B</code>，变成 <code>2<sup>d</sup></code> 个 2-SAT", "若蕴含 <code>p → q</code> 中 <code>q</code> 已被禁止，改为连 <code>p → ¬p</code>"],
        ]),
    ],
    cover="覆盖：字符解析 / 多测 O(n) 清空 / 3选1降维枚举",
))

SEC.append(WALK(
    "用法 · 文字标签转 2-SAT 析取边与多组数据清空",
    [P(
        '对应题目：<a href="https://www.luogu.com.cn/problem/P4171" target="_blank" rel="noopener">洛谷 P4171 [JSOI2010] 满汉全席</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '多组数据（<code>K &lt;= 50</code>），每组有 <code>n &lt;= 100</code> 种食材（每种做满式 <code>m</code> 或汉式 <code>h</code> 之一）与 <code>m &lt;= 1000</code> 名评委，'
        '每名评委提出两道菜要求且至少满足其一，判断能否满足所有评委（输出 <code>GOOD</code> 或 <code>BAD</code>）。'
    )],
    [("① 解析两位及以上食材编号并对称连边",
      [C(r'''auto parse = [&](const string &s) -> pair<int, int> {
    int type = (s[0] == 'h') ? 1 : 0;         // m -> 0, h -> 1
    int idx = stoi(s.substr(1));              // 支持 m10、h100 等多位数
    return {idx, type};
};
// 评委要求 s1 或 s2 至少满足一个
auto [i, a] = parse(s1);
auto [j, b] = parse(s2);
add_edge(i + (a ^ 1) * n, j + b * n);
add_edge(j + (b ^ 1) * n, i + a * n);''', "字符标签解析与建边")],
      [P(
          "切忌用 <code>s[1] - '0'</code> 取编号，当 <code>n &gt;= 10</code> 时 <code>m12</code> 会被截断成 <code>1</code>；使用 <code>stoi(s.substr(1))</code> 彻底杜绝多位数解析 Bug。"
      )]),
     ("② 完整程序（P4171 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 205;
const int M = 2005;

int n, m;
int head[N], to[M], nxt[M], ecnt;
int dfn[N], low[N], timer, scc[N], scc_cnt;
int stk[N], top;
bool in_stk[N];

void add_edge(int u, int v) {
    to[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    in_stk[u] = true;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) {
            tarjan(v);
            low[u] = min(low[u], low[v]);
        } else if (in_stk[v]) {
            low[u] = min(low[u], dfn[v]);
        }
    }
    if (dfn[u] == low[u]) {
        ++scc_cnt;
        while (true) {
            int x = stk[top--];
            in_stk[x] = false;
            scc[x] = scc_cnt;
            if (x == u) break;
        }
    }
}

void solve() {
    cin >> n >> m;
    ecnt = timer = scc_cnt = top = 0;
    for (int u = 1; u <= 2 * n; ++u) {
        head[u] = dfn[u] = low[u] = scc[u] = 0;
        in_stk[u] = false;
    }
    auto parse = [&](const string &s) -> pair<int, int> {
        return {stoi(s.substr(1)), s[0] == 'h' ? 1 : 0};
    };
    for (int k = 0; k < m; ++k) {
        string s1, s2;
        cin >> s1 >> s2;
        auto [i, a] = parse(s1);
        auto [j, b] = parse(s2);
        add_edge(i + (a ^ 1) * n, j + b * n);
        add_edge(j + (b ^ 1) * n, i + a * n);
    }
    for (int u = 1; u <= 2 * n; ++u)
        if (!dfn[u]) tarjan(u);
    for (int i = 1; i <= n; ++i) {
        if (scc[i] == scc[i + n]) {
            cout << "BAD\n";
            return;
        }
    }
    cout << "GOOD\n";
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) solve();
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "每组数据严格在 <code>O(n + m)</code> 内完成初始化、建图与判定，50 组总耗时极短。"
      )])],
    [P(
        "竞赛用法：多测 2-SAT 一定要把清空封装成循环 <code>1..2*n</code>，并检查 <code>ecnt, timer, scc_cnt, top</code> 四个全局计数器是否全部归零。"
    )],
    cover="覆盖：文字条件建模与多测清空 / 洛谷 P4171",
    tags=["模型：文字约束转2-SAT", "O(K(n+m))", "坑：多位数编号与多测清空"],
    think=[
        ("如果多组测试数据里忘了清空 `in_stk` 或 `top`，是否一定安全？",
         "结论：虽然正常跑完所有 2n 个点后栈恰好弹空（top == 0 且 in_stk 全为 false），但一旦中途提前 return 或发生特判剪枝，残留的栈状态就会污染下一组测试。理由：养成每组数据开头统一重置 ecnt、timer、scc_cnt、top 以及 1..2n 的 head、dfn、low、scc、in_stk 的习惯，只需要 O(n) 时间却能杜绝一切隐蔽的多测串味问题。常见错路：只清 head 和 dfn，在 NOI2017 游戏等提前 break 的多轮 2-SAT 中立刻出错。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（只连单向蕴含边漏连逆否边）：</b>把“若 A 则 B”只连 <code>A → B</code> 而忘了连逆否命题 <code>¬B → ¬A</code>，会破坏蕴含图对称性，导致漏判矛盾或构造出非法方案。",
    "<b>错 2（点数组和循环上界写成 n 而非 2n）：</b>拆点后节点总数是 <code>2n</code>，数组大小、多测清空以及 <code>for (u = 1..2*n) tarjan(u)</code> 全都必须覆盖到 <code>2n</code>。",
    "<b>错 3（取值不等号写反）：</b>Tarjan 的 SCC 编号是逆拓扑序，有解时应选编号更小的一侧（<code>scc[true] &lt; scc[false]</code> 取真）；写反会选出沿蕴含边推出矛盾的非法解。",
    "<b>错 4（解析字符串标签按单字符取数字）：</b>遇到 <code>m12</code> 这种两位数及以上编号时，写 <code>s[1] - '0'</code> 会直接解析错误，必须使用 <code>stoi(s.substr(1))</code>。",
]))

SEC.append(REPRO(
    "独立写出 P4782 的 2-SAT 模板，并写一个验证器：对随机生成的 m 条二元约束，检查程序输出 POSSIBLE 时的赋值是否 100% 满足全部约束，以及 IMPOSSIBLE 时暴力枚举 2^n 是否确实无解。",
    "尝试把输出赋值那行改成 `scc[i + n] > scc[i]`，用验证器立刻抓出一个最小反例并手画它的缩点 DAG。",
))

M = MATH("数学补给：为什么 2-SAT 存在线性解法而 3-SAT 不存在已知多项式解法", [
    P(
        "一条 2-SAT 子句 <code>(A ∨ B)</code> 恰好等价于确定性的二元蕴含 <code>¬A → B</code>——只要左侧为假，右侧唯一被迫为真，因此所有推论都能表示成静态有向图上的可达性关系，从而由 <code>O(n + m)</code> 的 Tarjan 解决。"
        "而 3-SAT 子句 <code>(A ∨ B ∨ C)</code> 在 <code>A</code> 为假时只能推出 <code>(B ∨ C)</code>，右侧仍存在分支选择，无法表示成普通有向边（需要超图），导致问题复杂度跃升为 NP-Complete。"
    ),
    P(
        "空间估算：在 P4782 的 <code>n = m = 10<sup>6</sup></code> 极限数据下，<code>2n = 2 &times; 10<sup>6</sup></code> 个节点的前向星与 Tarjan 数组合计约占 <code>72 MB</code> 内存，完全符合常规 128~512 MB 限制。"
    ),
])

CHECK = [
    "能把任意二元逻辑约束（或、互斥、必选、相等、不等）准确翻译成对称的蕴含图连边。",
    "能说清 2-SAT 判无解条件与为什么 Tarjan 编号更小（拓扑序更靠后）的一侧才是安全赋值。",
    "能熟练处理 2n 数组尺寸、多位数字符解析、多测 O(n) 清空，以及把少量 3 选 1 约束降维枚举成 2-SAT。",
]

CH1 = CH(
    "[POI 2001] 和平委员会", "P5782", "提高+/省选-", "https://www.luogu.com.cn/problem/P5782",
    [P(
        "共有 <code>n &lt;= 8000</code> 个党派，第 <code>k</code> 个党派有编号为 <code>2k - 1</code> 和 <code>2k</code> 的两位代表，每个党派必须恰好选出 1 人进入委员会。"
        "给出 <code>m &lt;= 2 &times; 10<sup>4</sup></code> 对互相厌恶的代表 <code>(a, b)</code>，他们不能同时入选。"
        "若无解输出 <code>NIE</code>，否则输出任意一组 <code>n</code> 名入选代表的编号。"
    )],
    sample="输入：\n3 2\n1 3\n2 4\n\n输出：\n1\n4\n5",
    hint=[
        "每个党派恰在 2k-1 和 2k 中二选一，天然对应 2-SAT 中同一变量的两种相反状态！",
        "把 1..2n 减 1 变成 0..2n-1 后，同党派的另一位代表恰好是 u ^ 1；a 和 b 不能同选，连哪两条边？",
    ],
    idea=[
        "使用 0-based 编号 u ∈ [0, 2n-1]：党派 k 的两位代表为 2k 和 2k+1，互为反状态 u ^ 1。",
        "若代表 a 与代表 b 互相厌恶（不能同选），则选 a 必选 b^1、选 b 必选 a^1，对称连边 a → b^1 与 b → a^1。",
        "跑 Tarjan 求 SCC：若存在党派满足 scc[2k] == scc[2k+1] 则输出 NIE；否则对每个党派选择 scc 编号更小的那位代表输出（记得 +1 还原 1-based）。时间复杂度 O(n + m)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 16005;
const int M = 40005;

int n, m;
int head[N], to[M], nxt[M], ecnt;
int dfn[N], low[N], timer, scc[N], scc_cnt;
int stk[N], top;
bool in_stk[N];

void add_edge(int u, int v) {
    to[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    in_stk[u] = true;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) {
            tarjan(v);
            low[u] = min(low[u], low[v]);
        } else if (in_stk[v]) {
            low[u] = min(low[u], dfn[v]);
        }
    }
    if (dfn[u] == low[u]) {
        ++scc_cnt;
        while (true) {
            int x = stk[top--];
            in_stk[x] = false;
            scc[x] = scc_cnt;
            if (x == u) break;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 0; i < m; ++i) {
        int a, b;
        cin >> a >> b;
        --a; --b;
        add_edge(a, b ^ 1);
        add_edge(b, a ^ 1);
    }
    for (int u = 0; u < 2 * n; ++u)
        if (!dfn[u]) tarjan(u);
    for (int k = 0; k < n; ++k) {
        if (scc[2 * k] == scc[2 * k + 1]) {
            cout << "NIE\n";
            return 0;
        }
    }
    for (int k = 0; k < n; ++k) {
        int chosen = (scc[2 * k] < scc[2 * k + 1]) ? (2 * k) : (2 * k + 1);
        cout << chosen + 1 << '\n';
    }
    return 0;
}''',
    explain=[
        ("--a; --b; add_edge(a, b ^ 1); add_edge(b, a ^ 1);", "0-based 编号下同党配对恰好是偶数与奇数，直接用异或 1 取反状态"),
        ("chosen = (scc[2*k] < scc[2*k+1]) ? (2*k) : (2*k+1)", "同党两位代表中选 Tarjan 编号更小者，输出时加 1 恢复原编号"),
    ],
    pitfalls=[
        "若不转成 0-based 就直接用 a ^ 1，会把 1 和 0 配对、2 和 3 配对导致严重错乱！",
        "边数组大小必须开到至少 2m（40005），点数组开到 2n（16005）。",
    ],
)

CH2 = CH(
    "[NOI2017] 游戏", "P3825", "省选/NOI-", "https://www.luogu.com.cn/problem/P3825",
    [P(
        "共 <code>n &lt;= 5 &times; 10<sup>4</sup></code> 场赛车游戏，每场地图类型为 <code>a</code>/<code>b</code>/<code>c</code>（分别禁用 A/B/C 型赛车，剩余 2 种可选），"
        "或至多 <code>d &lt;= 8</code> 场 <code>x</code> 型地图（A/B/C 三种车均可使用）。"
        "另有 <code>m &lt;= 10<sup>5</sup></code> 条规则 <code>(i, hi, j, hj)</code>：若第 <code>i</code> 场用 <code>hi</code> 车，则第 <code>j</code> 场必须用 <code>hj</code> 车。"
        "求任意一组满足全部规则的赛车方案（长为 <code>n</code> 的大写串），无解输出 <code>-1</code>。"
    )],
    sample="输入：\n3 1\nxcx\n1\n1 A 2 B\n\n输出：\nABA",
    hint=[
        "每个普通地图 a/b/c 都只有 2 种可选赛车，恰好对应一个 2-SAT 布尔变量！",
        "对于至多 d <= 8 个 x 地图，为什么只需要枚举它当作 'a' 或 'b'（共 2^d <= 256 次）而不需要枚举 3^d 次？因为 'a' 允许 {B, C}、'b' 允许 {A, C}，两者的并集已经涵盖了 A、B、C 全部三种可能！",
    ],
    idea=[
        "找出所有 x 地图的位置，用二进制掩码枚举每个 x 地图退化为 'a' 或 'b'，共 2^d <= 256 种情形。",
        "固定地图串后，每场地图 i 恰好只有两种合法车：'a'→(B,C)，'b'→(A,C)，'c'→(A,B)，分别编号为 2i 与 2i+1。",
        "处理规则 (i, hi, j, hj)：若 hi 在地图 i 已被禁用，规则永真直接跳过；否则若 hj 在地图 j 被禁用，说明 i 绝不能选 hi，连边 p → p^1；否则对称连边 p → q 与 q^1 → p^1。",
        "对 2n 个点跑 Tarjan，一旦找到可行解立即按逆拓扑序输出并结束。时间复杂度 O(2^d (n + m))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
const int M = 200005;

struct Rule {
    int i, j;
    char hi, hj;
};

int n, d, m;
string s;
vector<Rule> rules;
vector<int> xpos;

int head[N], to[M], nxt[M], ecnt;
int dfn[N], low[N], timer, scc[N], scc_cnt;
int stk[N], top;
bool in_stk[N];

inline void add_edge(int u, int v) {
    to[++ecnt] = v;
    nxt[ecnt] = head[u];
    head[u] = ecnt;
}

// 地图类型为 ch ('a'/'b'/'c') 时，返回第 0/1 种允许的赛车字符
inline char car_of(char mp, int bit) {
    if (mp == 'a') return bit == 0 ? 'B' : 'C';
    if (mp == 'b') return bit == 0 ? 'A' : 'C';
    return bit == 0 ? 'A' : 'B';
}

// 赛车 c 在地图 mp 上的局部编号 (0 或 1)，若被禁用返回 -1
inline int bit_of(char mp, char c) {
    if (c == car_of(mp, 0)) return 0;
    if (c == car_of(mp, 1)) return 1;
    return -1;
}

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    in_stk[u] = true;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) {
            tarjan(v);
            low[u] = min(low[u], low[v]);
        } else if (in_stk[v]) {
            low[u] = min(low[u], dfn[v]);
        }
    }
    if (dfn[u] == low[u]) {
        ++scc_cnt;
        while (true) {
            int x = stk[top--];
            in_stk[x] = false;
            scc[x] = scc_cnt;
            if (x == u) break;
        }
    }
}

bool solve_once() {
    ecnt = timer = scc_cnt = top = 0;
    for (int u = 0; u < 2 * n; ++u) {
        head[u] = dfn[u] = low[u] = scc[u] = 0;
        in_stk[u] = false;
    }
    for (const auto &r : rules) {
        int bi = bit_of(s[r.i], r.hi);
        if (bi == -1) continue;                   // 前提不可发生，约束自动成立
        int bj = bit_of(s[r.j], r.hj);
        int p = 2 * r.i + bi;
        if (bj == -1) {
            add_edge(p, p ^ 1);                   // 结论不可发生，前提必须为假
        } else {
            int q = 2 * r.j + bj;
            add_edge(p, q);
            add_edge(q ^ 1, p ^ 1);
        }
    }
    for (int u = 0; u < 2 * n; ++u)
        if (!dfn[u]) tarjan(u);
    for (int i = 0; i < n; ++i)
        if (scc[2 * i] == scc[2 * i + 1]) return false;
    for (int i = 0; i < n; ++i) {
        int chosen = (scc[2 * i] < scc[2 * i + 1]) ? 0 : 1;
        cout << car_of(s[i], chosen);
    }
    cout << '\n';
    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> d >> s >> m;
    for (int i = 0; i < n; ++i)
        if (s[i] == 'x') xpos.push_back(i);
    rules.resize(m);
    for (int k = 0; k < m; ++k) {
        cin >> rules[k].i >> rules[k].hi >> rules[k].j >> rules[k].hj;
        rules[k].i--;
        rules[k].j--;
    }
    int total_mask = 1 << (int)xpos.size();
    for (int mask = 0; mask < total_mask; ++mask) {
        for (int k = 0; k < (int)xpos.size(); ++k)
            s[xpos[k]] = ((mask >> k) & 1) ? 'a' : 'b';
        if (solve_once()) return 0;
    }
    cout << -1 << '\n';
    return 0;
}''',
    explain=[
        ("s[xpos[k]] = ((mask >> k) & 1) ? 'a' : 'b'", "把每个 x 地图只枚举成 'a' 或 'b'，已覆盖 A/B/C 全部 3 种车，将 3^d 压成 2^d"),
        ("if (bj == -1) add_edge(p, p ^ 1);", "若结论车 hj 在地图 j 不可用，则前提车 hi 在地图 i 绝对不能选"),
        ("if (bi == -1) continue;", "若前提车 hi 在地图 i 本来就被禁用，整条蕴含规则恒真，直接忽略"),
    ],
    pitfalls=[
        "忘记处理 bj == -1（结论禁用导致前提必假）是最容易漏掉的逻辑分支。",
        "外层枚举多达 256 次，内层清空必须只清 0..2n-1 而不能 memset 整个 N 数组，否则常数暴增。",
    ],
)

LESSONS = [LESSON(
    71, "2-SAT 问题",
    "掌握 2-SAT 的拆点与对称逆否蕴含建图、Tarjan 逆拓扑序可行解构造，以及文字约束解析与 3 选 1 退化枚举技巧。",
    75, ["2-SAT", "对称建边", "逆拓扑序"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki 2-SAT", "《算法竞赛进阶指南》2-SAT 章节"],
)]
