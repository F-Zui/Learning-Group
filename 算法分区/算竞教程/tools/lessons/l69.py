# -*- coding: utf-8 -*-
"""第 69 节 · Tarjan（一）：强连通分量（SCC）与缩点"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "第 60 节介绍了有向无环图（DAG）上的拓扑排序与 DP，但一般的有向图往往包含环，环内节点互相可达、不存在拓扑序。"
    "本节学习有向图连通性的核心工具——<b>Tarjan 强连通分量（SCC）算法</b>："
    "用一次 <code>O(n + m)</code> 的 DFS 识别所有极大互相可达的点集，并将每个强连通分量压缩为单个超级节点，"
    "从而把任意有向图无损转化为 DAG，进而完成路径 DP、零出度/零入度统计与半连通子图计数。"
))
SEC.append(Q(
    "Tarjan 算法的精髓在于用 dfn 与 low 锁定每个强连通分量在 DFS 树中最早被访问的“根”；"
    "当 dfn[u] == low[u] 时，栈顶到 u 的所有点恰好构成一个完整 SCC，且出栈编号天然呈逆拓扑序。"
))

# ================================================================ 主题 1：强连通分量与 Tarjan 缩点
SEC.append(INTRO(
    "强连通分量（SCC）与 Tarjan 算法基本框架",
    what=[P(
        "在有向图中，若两点 <code>u, v</code> 之间既存在 <code>u → v</code> 的有向路径，也存在 <code>v → u</code> 的有向路径，则称它们<b>强连通</b>。"
        "极大的强连通子图称为<b>强连通分量（Strongly Connected Component, SCC）</b>。"
        "任意有向图都可以唯一地划分为若干两两不相交的 SCC；把每个 SCC 缩成一个点、保留跨分量的有向边后，所得新图一定是 <b>DAG</b>。"
    )],
    can=[L([
        "单次 DFS 在 <b><code>O(n + m)</code></b> 时间、<code>O(n + m)</code> 空间内求出全部 SCC 编号与各分量大小；",
        "将带环有向图缩点为 DAG 后，直接衔接拓扑序 DP（如最大点权和路径、最长链与方案计数）；",
        "Tarjan 产出的分量编号 <code>scc[u]</code> 天然满足<b>逆拓扑序</b>：若有缩点边 <code>A → B</code>，必有 <code>A &gt; B</code>。",
    ])],
    frame=[
        C(r'''int dfn[N], low[N], timer, scc[N], scc_cnt, sz[N];
int stk[N], top;
bool in_stk[N];

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    in_stk[u] = true;
    for (int v : g[u]) {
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
            sz[scc_cnt]++;
            if (x == u) break;
        }
    }
}''', "Tarjan 求 SCC 最小核心骨架（O(n + m)）"),
        T(["数组 / 变量", "含义与不变量"], [
            ["<code>dfn[u]</code>", "节点 u 的 DFS 首次访问时间戳（0 表示尚未访问）"],
            ["<code>low[u]</code>", "从 u 的子树出发，最多经一条指向栈中节点的非树边能到达的最小 <code>dfn</code>"],
            ["<code>stk[], top</code>", "维护当前尚未归属任何已出栈 SCC 的节点栈"],
            ["<code>in_stk[u]</code>", "标记 u 当前是否在栈中，用于区分有效的返祖/栈内横叉边与无效的已出栈横叉边"],
            ["<code>scc[u], sz[c]</code>", "u 所属的 SCC 编号（1..scc_cnt）以及第 c 个 SCC 的节点个数"],
        ]),
        DIAG("stack",
             cap="有向图 1→2→3→2, 1→4 运行到 u=2 时 dfn[2]==low[2]，弹出 SCC={2,3}",
             items=["1 (dfn=1, low=1)", "2 (dfn=2, low=2) ← SCC 根", "3 (dfn=3, low=2)"],
             top=2, hl=[1, 2],
             note="节点 3 通过返祖边 3→2 更新 low[3]=2；回溯至 2 时 dfn[2]==low[2]，弹出 3 和 2 构成 SCC #1，节点 1 留在栈中"),
    ],
    cover="覆盖：SCC 定义 / dfn 与 low / Tarjan 骨架与栈",
    think=[
        ("有向图可能不连通，主函数调用 Tarjan 时应该怎么写？",
         "结论：必须枚举所有顶点 i = 1..n，只要 !dfn[i] 就调用 tarjan(i)。理由：只从 1 号点出发只能遍历 1 可达的导出子图，其余未访问节点的 dfn 和 scc 会保持为 0，在缩点建图或统计入度/出度时会把所有未访问点错合并到不存在的 0 号分量中。常见错路：习惯性只写 tarjan(1)，在多连通块或起点无出边的数据上直接 WA。"),
    ],
))

SEC.append(DERIVE(
    "Tarjan 正确性核心：in_stk 的必要性与逆拓扑序性质",
    [P(
        "问题：有向图 DFS 存在树边、返祖边、前向边和横叉边四种边。为什么更新 <code>low[u]</code> 时必须检查 <code>in_stk[v]</code>？"
        "又为什么 <code>dfn[u] == low[u]</code> 时弹出的节点恰好是一个完整的 SCC？"
    )],
    [("① 为什么必须判断 in_stk[v]，不能直接写 else low[u] = min(low[u], dfn[v])",
      [P(
          "当遇到已访问的邻点 <code>v</code> 时，存在两种截然不同的横叉边："
          "若 <code>v</code> <b>仍在栈中</b>，说明 <code>v</code> 所在分量尚未封闭，从 <code>v</code> 必有路径通往 <code>u</code> 与 <code>v</code> 的公共祖先，从而经由该祖先到达 <code>u</code>，故 <code>u</code> 与 <code>v</code> 互相可达；"
          "若 <code>v</code> <b>已经出栈</b>，说明 <code>v</code> 所在的完整 SCC 已经独立封闭，不存在从 <code>v</code> 回到 <code>u</code> 的路径。"
          "此时若错误地用 <code>dfn[v]</code> 拉低 <code>low[u]</code>，会导致 <code>u</code> 永远等不到 <code>dfn[u] == low[u]</code>，把两个无关分量强行粘在一起。"
      ),
       DIAG("compare",
            cap="已访问邻点 v：在栈中 vs 已出栈的本质区别",
            left=("in_stk[v] == true（有效）", [
                "v 尚未构成封闭 SCC",
                "v 可达当前路径上的公共祖先",
                "必须更新 low[u] = min(low[u], dfn[v])",
            ]),
            right=("in_stk[v] == false（必须忽略）", [
                "v 所在 SCC 已弹出完毕，无路回 u",
                "u → v 只是指向下方已结算分量的单向边",
                "若误更新会把 u 所在分量并入更早的祖先",
            ]))],
      [P(
          "验证：构造图 <code>1→2, 1→3, 3→2</code>。先访 1 再访 2，2 无出边立即出栈（<code>dfn[2]=2, in_stk[2]=false</code>）；"
          "接着访 3（<code>dfn[3]=3</code>）看到边 <code>3→2</code>，因 <code>in_stk[2]==false</code> 必须忽略，3 才能在 <code>dfn[3]==low[3]==3</code> 时独立成块。"
      )]),
     ("② 为什么弹栈顺序恰好是缩点 DAG 的逆拓扑序",
      [P(
          "设缩点图上存在有向边 <code>C(u) → C(v)</code>（即原图有边 <code>u → v</code> 且两者分属不同 SCC）。"
          "若 DFS 先到 <code>u</code>，则会沿 <code>u → v</code> 先深入并完全结算完 <code>C(v)</code>，使 <code>C(v)</code> 先出栈得到更小的编号；"
          "若 DFS 先到 <code>v</code>，因 <code>C(v)</code> 无法到达 <code>C(u)</code>，<code>C(v)</code> 同样会在回溯退出前先出栈，之后另起分支才访问到 <code>C(u)</code>。"
          "无论访问次序如何，总有 <b><code>scc[u] &gt; scc[v]</code></b>。"
      )],
      [P(
          "验证：上述 <code>1→2, 1→3, 3→2</code> 中，2 先出栈得 <code>scc=1</code>，3 其次得 <code>scc=2</code>，1 最后得 <code>scc=3</code>；"
          "每条缩点边 <code>3→2, 3→1, 2→1</code> 都满足起点编号严格大于终点编号，倒序遍历 <code>scc_cnt..1</code> 即是合法拓扑序。"
      )])],
    [P(
        "结论：借助 <code>in_stk</code> 屏蔽已出栈横叉边，每个 SCC 有且仅有唯一满足 <code>dfn[u] == low[u]</code> 的最高祖先负责弹栈；"
        "并且按 <code>c = scc_cnt</code> 递减至 <code>1</code> 遍历即直接获得缩点 DAG 的拓扑序。"
    )],
    cover="覆盖：in_stk 横叉边证明 / 逆拓扑序定理",
    think=[
        ("在 `else if (in_stk[v])` 这一行，把 `low[u] = min(low[u], dfn[v])` 写成 `low[u] = min(low[u], low[v])`，求 SCC 时会对吗？",
         "结论：仅求有向图 SCC 时结果碰巧仍然正确，但强烈建议统一写 dfn[v]。理由：对于 SCC 而言，我们只关心 low[u] 是否严格小于 dfn[u]（即能否跳回比 u 更浅的栈内祖先），只要 v 在栈中且 dfn[v] < dfn[u]，用 dfn[v] 或 low[v] 都能让 low[u] < dfn[u]。常见错路：把这种写法带到下一节求无向图割点时，用 low[v] 会通过割点继续向上越级传递，直接导致割点判定出错！养成统一写 dfn[v] 的习惯最安全。"),
    ],
))

SEC.append(WALK(
    "主题 1 落地：缩点建 DAG 与拓扑序最长点权路",
    [P(
        '例题 · 【模板】缩点 · '
        '<a href="https://www.luogu.com.cn/problem/P3387" target="_blank" rel="noopener">洛谷 P3387</a> '
        '<span class="badge diff">普及+/提高</span> —— '
        '给定 <code>n &lt;= 10<sup>4</sup></code> 个点、<code>m &lt;= 10<sup>5</sup></code> 条边的有向图，每点有非负点权 <code>a[i]</code>；'
        '允许重复经过点与边但每点权值只计一次，求任意路径能获得的最大点权和。'
    )],
    [("① 累加 SCC 点权并利用逆拓扑序直接做 DAG DP",
      [C(r'''// 缩点建新图（每个 SCC 的点权为内部所有原点权之和）
for (int u = 1; u <= n; ++u) {
    sum_w[scc[u]] += a[u];
    for (int v : g[u]) {
        if (scc[u] != scc[v]) dag[scc[u]].push_back(scc[v]);
    }
}
// Tarjan 编号天生是逆拓扑序：从 scc_cnt 倒推到 1 即为正拓扑序
int ans = 0;
for (int u = scc_cnt; u >= 1; --u) {
    dp[u] = max(dp[u], sum_w[u]);
    ans = max(ans, dp[u]);
    for (int v : dag[u])
        dp[v] = max(dp[v], dp[u] + sum_w[v]);
}''', "缩点 + 逆拓扑序 DP"),
       DIAG("flow", cap="Tarjan 缩点与 DAG 拓扑 DP 主流程", items=[
           "读入有向图与点权 a[1..n]",
           {"c": "for (i = 1..n) if (!dfn[i]) tarjan(i);", "t": "求全部 SCC，同时累加分量权 sum_w[c]"},
           {"q": "原图边 (u, v) 满足 scc[u] != scc[v]？", "yes": "在缩点图连有向边 scc[u] → scc[v]", "no": "分量内部边，直接忽略"},
           {"c": "for (u = scc_cnt..1) dp[v] = max(dp[v], dp[u] + sum_w[v]);", "t": "按逆拓扑序倒序转移，取所有 dp[u] 最大值输出"},
       ])],
      [P(
          "同一 SCC 内所有点可任意互相到达，一旦进入某个 SCC 必可取光其全部非负点权；而按 <code>scc_cnt</code> 倒序到 <code>1</code> 天然是拓扑序，省去写 Kahn 队列的代码。"
      )]),
     ("② 完整程序（P3387 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 10005;

int n, m, a[N];
vector<int> g[N], dag[N];
int dfn[N], low[N], timer, scc[N], scc_cnt;
int stk[N], top;
bool in_stk[N];
long long sum_w[N], dp[N];

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    in_stk[u] = true;
    for (int v : g[u]) {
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
            sum_w[scc_cnt] += a[x];
            if (x == u) break;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
    }
    for (int i = 1; i <= n; ++i)
        if (!dfn[i]) tarjan(i);
    for (int u = 1; u <= n; ++u)
        for (int v : g[u])
            if (scc[u] != scc[v])
                dag[scc[u]].push_back(scc[v]);
    long long ans = 0;
    for (int u = scc_cnt; u >= 1; --u) {
        dp[u] = max(dp[u], sum_w[u]);
        ans = max(ans, dp[u]);
        for (int v : dag[u])
            dp[v] = max(dp[v], dp[u] + sum_w[v]);
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间与空间复杂度均为 <code>O(n + m)</code>。对于最大值转移 <code>max</code>，缩点重边不影响正确性；若是方案计数 DP 则必须先去重。"
      )])],
    [P(
        "竞赛用法：看到“有向图可重复走点、权值只计一次”或“把环缩成单点再 DP”，直接套用 Tarjan 缩点 + 倒序拓扑 DP。"
    )],
    cover="覆盖：洛谷 P3387 / Tarjan 缩点与 DAG DP",
    tags=["模型：缩点+DAG最长路", "O(n+m)", "坑：漏循环跑不连通点"],
    think=[
        ("缩点建新图 `dag` 时，如果两分量之间有多条重边，为什么在 P3387 里不用去重，但在计数题里必须去重？",
         "结论：max 操作满足幂等性，而加法计数不满足幂等性。理由：P3387 做的是 dp[v] = max(dp[v], dp[u] + sum_w[v])，同一条缩点边 (u, v) 松弛十次和松弛一次结果完全一致；但若是求路径方案数或最大半连通子图方案数，每条重边都会把 ways[u] 重复累加到 ways[v]，导致方案数翻倍出错。常见错路：把 P3387 模板直接套用到 P2272 忘记去重。"),
    ],
))

# ================================================================ 主题 2：缩点后零入度与零出度分量分析
SEC.append(INTRO(
    "缩点图的度数分析：汇点分量与强连通补边",
    what=[P(
        "许多有向图可达性问题并不需要显式建出缩点新图，只需遍历原图所有边 <code>(u, v)</code>，当 <code>scc[u] != scc[v]</code> 时统计每个 SCC 的出度 <code>outdeg[scc[u]]++</code> 与入度 <code>indeg[scc[v]]++</code>。"
    )],
    can=[L([
        "<b>被所有点可达的节点集合（明星问题）</b>：缩点 DAG 中出度为 0 的分量称为汇点；当且仅当全图恰有 <b>1 个</b>出度为 0 的 SCC 时，该 SCC 内全部节点都被所有其他点可达（否则任意两个出度为 0 的分量互不可达，答案为 0）；",
        "<b>最少加边使全图强连通</b>：设入度为 0 的 SCC 有 <code>in0</code> 个、出度为 0 的有 <code>out0</code> 个；若全图原本就是 1 个 SCC（<code>scc_cnt == 1</code>）则需 0 条边，否则最少需加 <b><code>max(in0, out0)</code></b> 条边。",
    ])],
    frame=[
        T(["问题目标", "缩点后度数判定结论", "特判边界"], [
            ["所有点都能到达的目标点数量", "若 <code>out0 == 1</code> 答案为该 SCC 的 <code>sz</code>，否则为 <code>0</code>", "图本身就是 1 个 SCC 时 <code>out0 == 1</code>，答案为 <code>n</code>"],
            ["最少选多少起点可覆盖全图", "入度为 0 的 SCC 数量 <code>in0</code>", "无特判，单个 SCC 时 <code>in0 = 1</code>"],
            ["最少加几条边使全图强连通", "<code>scc_cnt == 1 ? 0 : max(in0, out0)</code>", "<b>必须特判 <code>scc_cnt == 1</code> 输出 0！</b>"],
        ]),
    ],
    cover="覆盖：零入度/零出度分量定理与特判",
))

SEC.append(WALK(
    "用法 · 统计出度为 0 的强连通分量",
    [P(
        '对应题目：<a href="https://www.luogu.com.cn/problem/P2341" target="_blank" rel="noopener">洛谷 P2341 [USACO03FALL / HAOI2006] 受欢迎的牛 G</a> '
        '<span class="badge diff">普及+/提高</span> —— '
        '给定 <code>n &lt;= 10<sup>4</sup></code> 头牛、<code>m &lt;= 5 &times; 10<sup>4</sup></code> 条仰慕关系（有向边 <code>a → b</code> 且仰慕具传递性），求被其余所有牛仰慕的明星牛数量。'
    )],
    [("① 不必建新图，直接扫原边统计各 SCC 出度",
      [C(r'''for (int u = 1; u <= n; ++u)
    for (int v : g[u])
        if (scc[u] != scc[v]) outdeg[scc[u]]++;

int zero_cnt = 0, ans = 0;
for (int c = 1; c <= scc_cnt; ++c) {
    if (outdeg[c] == 0) {
        zero_cnt++;
        ans = sz[c];
    }
}
cout << (zero_cnt == 1 ? ans : 0) << '\n';''', "零出度分量判定")],
      [P(
          "有限 DAG 必至少存在一个出度为 0 的节点；若恰有 1 个汇点 SCC，则从任意点沿出边走到底都必落入该分量；若存在 2 个及以上，它们彼此都走不到对方，故无明星牛。"
      )]),
     ("② 完整程序（P2341 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 10005;

int n, m;
vector<int> g[N];
int dfn[N], low[N], timer, scc[N], scc_cnt, sz[N], outdeg[N];
int stk[N], top;
bool in_stk[N];

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    in_stk[u] = true;
    for (int v : g[u]) {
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
            sz[scc_cnt]++;
            if (x == u) break;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
    }
    for (int i = 1; i <= n; ++i)
        if (!dfn[i]) tarjan(i);
    for (int u = 1; u <= n; ++u)
        for (int v : g[u])
            if (scc[u] != scc[v]) outdeg[scc[u]]++;
    int zero_cnt = 0, ans = 0;
    for (int c = 1; c <= scc_cnt; ++c) {
        if (outdeg[c] == 0) {
            zero_cnt++;
            ans = sz[c];
        }
    }
    cout << (zero_cnt == 1 ? ans : 0) << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度 <code>O(n + m)</code>，连新图都无需存储，代码极为简洁。"
      )])],
    [P(
        "竞赛用法：遇到“所有点可达 / 可达所有点 / 最少加边成强连通”类题目，先缩点，再把条件翻译成缩点 DAG 上的 <code>indeg == 0</code> 或 <code>outdeg == 0</code> 计数。"
    )],
    cover="覆盖：零出度分量 / 洛谷 P2341",
    tags=["模型：缩点汇点判定", "O(n+m)", "坑：图不连通导致多个汇点"],
    think=[
        ("如果题目给出的是不连通的有向图（例如有两个孤立连通块），本程序还会输出正确结果吗？",
         "结论：会正确输出 0。理由：每个弱连通块在缩点 DAG 中都各自至少有一个出度为 0 的 SCC，因此当原图有 k >= 2 个弱连通块时，全图出度为 0 的 SCC 总数至少为 k >= 2，zero_cnt == 1 为假，程序自然输出 0。常见错路：只从 1 号点跑 Tarjan 会漏掉其他弱连通块的零出度 SCC，误以为 zero_cnt == 1 而输出错解。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（漏判 <code>in_stk[v]</code>）：</b>把 <code>else if (in_stk[v])</code> 写成 <code>else</code>，会把已出栈的横叉边误当返祖边，导致多个独立 SCC 错合并成一个。",
    "<b>错 2（只对节点 1 跑 Tarjan）：</b>有向图可能不连通或从 1 无法到达所有点，必须写 <code>for (int i = 1; i &lt;= n; ++i) if (!dfn[i]) tarjan(i);</code>。",
    "<b>错 3（忘记特判 <code>scc_cnt == 1</code>）：</b>在“最少加边使全图强连通”类问题中，全图本来就是 1 个 SCC 时 <code>in0 = out0 = 1</code>，但答案应为 0 而非 <code>max(1, 1) = 1</code>。",
    "<b>错 4（计数型缩点 DP 忘记去重）：</b>原图在两个 SCC 之间可能存在多条跨分量边，做路径数或方案数 DP 前必须对缩点边排序去重，否则方案数会重复累加。",
]))

SEC.append(REPRO(
    "不看参考代码独立写出 Tarjan SCC 模板与缩点 DAG 建图，构造一个含横叉边 1→2, 1→3, 3→2 的手算样例单步跟踪 dfn、low 和栈内状态。",
    "尝试删去 `in_stk[v]` 判断再跑同一组手算样例，亲眼确认节点 3 的 low 如何被错误拉低为 2 并粘连到节点 1。",
))

M = MATH("数学补给：为什么单遍 DFS 复杂度严格是 O(n + m)", [
    P(
        "在 Tarjan 算法中，每个顶点至多调用一次 <code>tarjan(u)</code>，入栈一次、出栈一次，所以所有点上的弹栈循环总迭代次数严格等于 <code>n</code>。"
        "每条有向边仅在遍历起点 <code>u</code> 的邻接表时检查一次，总边扫描次数严格为 <code>m</code>。"
        "因此整体时间复杂度严格为 <code>O(n + m)</code>，无任何隐含对数因子。"
    ),
    P(
        "内存与爆栈估算：当 <code>n = 10<sup>5</sup>, m = 10<sup>6</sup></code> 时，链式前向星存边需 <code>8 MB</code>，"
        "Tarjan 五个辅助数组共约 <code>2 MB</code>；但在 Windows 本地测试若图退化成长度为 <code>10<sup>5</sup></code> 的链，"
        "递归深度达 <code>10<sup>5</sup></code> 层，编译需加 <code>-Wl,--stack=268435456</code> 增大栈空间（Linux 评测机一般与内存限制一致）。"
    ),
])

CHECK = [
    "能准确说清 dfn[u]、low[u] 的定义，以及为什么必须用 in_stk[v] 屏蔽已出栈的横叉边。",
    "能解释为何 Tarjan 给出的 SCC 编号天然是缩点 DAG 的逆拓扑序，并能不写队列直接倒序做 DAG DP。",
    "能在 O(n + m) 内完成缩点后零入度/零出度分析，并记得特判 scc_cnt == 1 与计数去重。",
]

CH1 = CH(
    "校园网络 [USACO Network of Schools]", "P2812", "普及+/提高", "https://www.luogu.com.cn/problem/P2812",
    [P(
        "给定 <code>n &lt;= 10<sup>4</sup></code> 所学校之间的单向软件传递网络。"
        "任务 A：最少需要把新软件直接发给多少所学校，才能使所有学校都收到；"
        "任务 B：最少需要新增多少条单向线路，才能保证无论把软件发给任意一所学校，所有学校都能收到。"
    )],
    sample="输入：\n5\n2 4 3 0\n4 5 0\n0\n0\n1 0\n\n输出：\n1\n2",
    hint=[
        "同一强连通分量内只要有一所学校拿到软件，分量内所有学校都能拿到，所以先缩点。",
        "缩点成 DAG 后，任务 A 只需要发给哪些节点？任务 B 要把整个图变成 1 个强连通分量，至少要消灭多少个零入度和零出度分量？",
    ],
    idea=[
        "用 Tarjan 求所有 SCC 并统计缩点 DAG 中每个分量的入度 indeg 与出度 outdeg。",
        "任务 A：所有入度为 0 的 SCC 无法从外界获得软件，必须各发 1 份，且发给它们就足以覆盖整个 DAG，故答案为 in0。",
        "任务 B：要使全图强连通，必须让所有入度为 0 和出度为 0 的分量都不复存在；当 scc_cnt == 1 时答案为 0，否则为 max(in0, out0)。复杂度 O(n + m)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 10005;

int n;
vector<int> g[N];
int dfn[N], low[N], timer, scc[N], scc_cnt;
int stk[N], top, indeg[N], outdeg[N];
bool in_stk[N];

void tarjan(int u) {
    dfn[u] = low[u] = ++timer;
    stk[++top] = u;
    in_stk[u] = true;
    for (int v : g[u]) {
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
    cin >> n;
    for (int i = 1; i <= n; ++i) {
        int v;
        while (cin >> v && v != 0) g[i].push_back(v);
    }
    for (int i = 1; i <= n; ++i)
        if (!dfn[i]) tarjan(i);
    for (int u = 1; u <= n; ++u)
        for (int v : g[u])
            if (scc[u] != scc[v]) {
                outdeg[scc[u]]++;
                indeg[scc[v]]++;
            }
    int in0 = 0, out0 = 0;
    for (int c = 1; c <= scc_cnt; ++c) {
        if (indeg[c] == 0) in0++;
        if (outdeg[c] == 0) out0++;
    }
    cout << in0 << '\n';
    cout << (scc_cnt == 1 ? 0 : max(in0, out0)) << '\n';
    return 0;
}''',
    explain=[
        ("while (cin >> v && v != 0)", "每行邻接列表以 0 结尾，读到 0 立刻结束当前点的边读入"),
        ("scc_cnt == 1 ? 0 : max(in0, out0)", "若全图已是一个整体强连通分量，任务 B 无需加边必须输出 0"),
    ],
    pitfalls=[
        "忘记特判 scc_cnt == 1 是本题最高频的 WA 原因（此时 in0 = out0 = 1，直接输出 max 会多输出 1）。",
        "注意任务 A 即使 scc_cnt == 1 也仍需输出 1（至少发给 1 所学校）。",
    ],
)

CH2 = CH(
    "[ZJOI2007] 最大半连通子图", "P2272", "提高+/省选-", "https://www.luogu.com.cn/problem/P2272",
    [P(
        "若导出子图 <code>G'</code> 中任意两点 <code>u, v</code> 满足“<code>u</code> 可达 <code>v</code> 或 <code>v</code> 可达 <code>u</code>”（至少单向可达），则称其为半连通子图。"
        "给定 <code>n &lt;= 10<sup>5</sup></code> 个点、<code>m &lt;= 10<sup>6</sup></code> 条边的有向图与模数 <code>X &lt;= 10<sup>8</sup></code>，"
        "求最大半连通子图的节点数 <code>K</code>，以及不同的最大半连通子图个数 <code>C mod X</code>。"
    )],
    sample="输入：\n6 6 20070603\n1 2\n2 1\n1 3\n2 4\n5 6\n6 4\n\n输出：\n3\n3",
    hint=[
        "同一 SCC 内所有点一定同时选进最大半连通子图（否则加入剩余点仍保持半连通且点数更大）。",
        "缩点成 DAG 后，任意两点之间至少单向可达等价于缩点 DAG 上的一条有向链；统计最长链方案数前别忘了去除缩点重边！",
    ],
    idea=[
        "先用 Tarjan 缩点，每个 SCC 的权值为其包含的原图点数 sz[c]。",
        "收集所有跨 SCC 的有向边 (scc[u], scc[v])，按起点和终点排序后用 unique 去重，彻底消除重边对方案计数的干扰。",
        "利用 Tarjan 编号天然为逆拓扑序的性质，从 u = scc_cnt 倒序到 1 做 DAG DP：维护以 u 结尾的最大点数 dp[u] 与方案数 ways[u] mod X。",
        "最终 K = max dp[c]，C = ∑_{dp[c] == K} ways[c] mod X。时间复杂度 O(n + m log m)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
const int M = 1000005;

int n, m, X;
int head[N], to[M], nxt[M], ecnt;
int dfn[N], low[N], timer, scc[N], scc_cnt, sz[N];
int stk[N], top;
bool in_stk[N];
int dp[N], ways[N];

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
            sz[scc_cnt]++;
            if (x == u) break;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m >> X;
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        add_edge(u, v);
    }
    for (int i = 1; i <= n; ++i)
        if (!dfn[i]) tarjan(i);

    vector<pair<int, int>> edges;
    edges.reserve(m);
    for (int u = 1; u <= n; ++u) {
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (scc[u] != scc[v])
                edges.push_back({scc[u], scc[v]});
        }
    }
    sort(edges.begin(), edges.end());
    edges.erase(unique(edges.begin(), edges.end()), edges.end());

    // 重用链式前向星存去重后的缩点 DAG
    memset(head, 0, sizeof(int) * (scc_cnt + 1));
    ecnt = 0;
    for (auto [u, v] : edges) add_edge(u, v);

    int best = 0;
    for (int u = scc_cnt; u >= 1; --u) {
        if (dp[u] == 0) {
            dp[u] = sz[u];
            ways[u] = 1 % X;
        }
        best = max(best, dp[u]);
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (dp[u] + sz[v] > dp[v]) {
                dp[v] = dp[u] + sz[v];
                ways[v] = ways[u];
            } else if (dp[u] + sz[v] == dp[v]) {
                ways[v] = (ways[v] + ways[u]) % X;
            }
        }
    }
    int total = 0;
    for (int c = 1; c <= scc_cnt; ++c)
        if (dp[c] == best) total = (total + ways[c]) % X;
    cout << best << '\n' << total << '\n';
    return 0;
}''',
    explain=[
        ("edges.erase(unique(...), edges.end())", "对所有跨 SCC 边排序去重，避免两分量间多条边重复累加 ways"),
        ("for (int u = scc_cnt; u >= 1; --u)", "利用 Tarjan 编号逆拓扑序直接顺推 DAG DP，省去拓扑队列"),
        ("if (dp[u] == 0) dp[u] = sz[u], ways[u] = 1 % X", "入度为 0 的分量（从未被前驱更新）在此初始化，同时对 X=1 兼容取模"),
    ],
    pitfalls=[
        "未去重缩点重边是本题最经典坑点，样例里若缩点产生重边就会立刻多算方案数。",
        "本题 m <= 10^6，使用链式前向星存储原图与缩点图能显著降低内存与常数。",
    ],
)

LESSONS = [LESSON(
    69, "Tarjan（一）：强连通分量（SCC）与缩点",
    "掌握有向图 Tarjan 算法求强连通分量的核心不变量、in_stk 横叉边判定、逆拓扑序性质，以及缩点 DAG 上的 DP 与度数分析。",
    75, ["Tarjan", "SCC", "缩点"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki 强连通分量", "《算法竞赛进阶指南》有向图连通性章节"],
)]
