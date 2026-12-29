# -*- coding: utf-8 -*-
"""第 68 节 · 二分图进阶：最大权匹配（KM 算法）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "第 63 节用匈牙利算法解决了无权二分图的最大匹配，但在实际分配、指派与调度问题中，每条匹配边往往带有不同权值，"
    "需要在满足完美匹配（或一般匹配）的前提下使总边权最大。本节学习 <b>Kuhn-Munkres（KM）算法</b>："
    "先通过可行顶标与相等子图把带权最优化问题转化为无权完美匹配判定，再掌握严格 <code>O(n<sup>3</sup>)</code> 的 BFS 迭代实现，"
    "最后延伸到一般最大权匹配、最小权匹配、必经边判定与分数规划等经典变体。"
))
SEC.append(Q(
    "KM 算法的本质是线性规划对偶：只要维持 lx[i] + ly[j] ≥ w(i, j)，顶标之和就是任意完美匹配权和的上界；"
    "当相等子图存在完美匹配时，匹配权和恰好等于该上界，最优性一步到位。"
))

# ================================================================ 主题 1：可行顶标、相等子图与 BFS 迭代版 O(n^3) KM
SEC.append(INTRO(
    "KM 算法基础：可行顶标、相等子图与松弛量 slack",
    what=[P(
        "给定左右各 <code>n</code> 个点的完全二分图，边 <code>(i, j)</code> 权值为 <code>w(i, j)</code>（不存在的边补极小值 <code>-INF</code>）。"
        "给每个左部点 <code>i</code> 赋顶标 <code>lx[i]</code>、每个右部点 <code>j</code> 赋顶标 <code>ly[j]</code>，"
        "若对所有 <code>(i, j)</code> 都满足 <b><code>lx[i] + ly[j] &gt;= w(i, j)</code></b>，则称 <code>(lx, ly)</code> 为一组<b>可行顶标</b>。"
        "仅保留满足等号 <code>lx[i] + ly[j] == w(i, j)</code> 的边所组成的子图，称为当前顶标下的<b>相等子图</b>。"
    )],
    can=[L([
        "在 <b><code>O(n<sup>3</sup>)</code></b> 时间、<code>O(n<sup>2</sup>)</code> 空间内求二分图的最大权完美匹配（支持负权边，<code>n &lt;= 500</code> 轻松通过）；",
        "相比最小费用最大流（最坏 <code>O(n<sup>2</sup>m) = O(n<sup>4</sup>)</code>），KM 在稠密二分图指派问题上常数更小、代码更短；",
        "适用边界：要求二分图存在完美匹配（若原图两侧点数不等或只求最大权非完美匹配，需先补虚点或补零权边转化）。",
    ])],
    frame=[
        C(r'''const long long INF = 1e15;
long long w[N][N], lx[N], ly[N], slack[N];
int match_r[N], pre[N];
bool vis[N];

void bfs(int s) {
    fill(vis, vis + n + 1, false);
    fill(slack, slack + n + 1, INF);
    int y = 0; match_r[0] = s;
    do {
        vis[y] = true;
        int x = match_r[y], nxt = 0;
        long long delta = INF;
        for (int j = 1; j <= n; ++j) if (!vis[j]) {
            long long d = lx[x] + ly[j] - w[x][j];
            if (d < slack[j]) slack[j] = d, pre[j] = y;
            if (slack[j] < delta) delta = slack[j], nxt = j;
        }
        for (int j = 0; j <= n; ++j)
            if (vis[j]) lx[match_r[j]] -= delta, ly[j] += delta;
            else slack[j] -= delta;
        y = nxt;
    } while (match_r[y] != 0);
    while (y) match_r[y] = match_r[pre[y]], y = pre[y];
}''', "BFS 迭代版 KM 核心骨架（严格 O(n^3)）"),
        T(["数组 / 变量", "含义与维护方式"], [
            ["<code>w[i][j]</code>", "左点 i 到右点 j 的边权，缺边初始化为 <code>-INF</code>（防溢取 <code>1e15</code>）"],
            ["<code>lx[i], ly[j]</code>", "可行顶标，初始 <code>lx[i] = max_j w[i][j]</code>，<code>ly[j] = 0</code>"],
            ["<code>match_r[j]</code>", "右点 j 当前匹配的左点编号（<code>match_r[0]</code> 暂存本轮起点 s）"],
            ["<code>slack[j]</code>", "右点 j（未入树）到当前交错树左部集合的最小顶标差 <code>min(lx[x]+ly[j]-w[x][j])</code>"],
            ["<code>pre[j]</code>", "交错树中右点 j 的前驱右点编号，找到未匹配右点后沿 <code>pre</code> 倒推翻转增广路"],
        ]),
        DIAG("matrix",
             cap="3×3 权矩阵的初始可行顶标与松弛量 slack（高亮为相等子图边）",
             head_row=["R1 (ly=0)", "R2 (ly=0)", "R3 (ly=0)"],
             head_col=["L1 (lx=5)", "L2 (lx=4)", "L3 (lx=3)"],
             rows=[
                 ["w=2, s=3", "w=5, s=0", "w=1, s=4"],
                 ["w=4, s=0", "w=4, s=0", "w=2, s=2"],
                 ["w=3, s=0", "w=1, s=2", "w=3, s=0"],
             ],
             hl=[(0, 1), (1, 0), (1, 1), (2, 0), (2, 2)],
             note="每格显示边权 w 与松弛量 s = lx[i]+ly[j]-w(i,j)；s=0 的格子构成初始相等子图"),
    ],
    cover="覆盖：可行顶标 / 相等子图 / slack 与 BFS 骨架",
    think=[
        ("初始顶标能不能全部设为 0（即 lx[i] = 0, ly[j] = 0）？",
         "结论：当图中有正权边时绝对不行。理由：可行顶标必须对所有边满足 lx[i] + ly[j] >= w(i, j)，全 0 初始值会直接破坏可行性，导致算法找到的匹配权和不再受顶标和上界约束，输出错误答案。常见错路：有人在存在负权边时把 lx[i] 初始化为 0，若某一行全为负数，这样做虽仍可行，但会多做一次无意义的顶标调整，不如统一初始化为该行最大边权。"),
    ],
))

SEC.append(DERIVE(
    "KM 正确性与严格 O(n^3) 复杂度推导",
    [P(
        "问题：相等子图刚开始往往不存在完美匹配（多个左点抢同一个右点）。怎样修改顶标才能在<b>不破坏可行性</b>和<b>不丢失已有匹配</b>的前提下，引入新边并把总复杂度压到 <code>O(n<sup>3</sup>)</code>？"
    )],
    [("① 最优性定理与顶标调整量 delta",
      [P(
          "对任意完美匹配 <code>M</code>，都有 <code>∑w(i, M(i)) &lt;= ∑lx[i] + ∑ly[j]</code>；"
          "若 <code>M*</code> 全部由相等子图的边构成，则等号成立，<code>M*</code> 必为全局最大权完美匹配。"
          "增广失败时，记当前交错树中的左点集为 <code>S</code>、右点集为 <code>T</code>，令 "
          "<code>delta = min{ lx[i] + ly[j] - w(i, j) | i ∈ S, j ∉ T }</code>。"
          "将 <code>S</code> 中左点顶标减 <code>delta</code>、<code>T</code> 中右点顶标加 <code>delta</code>："
          "两端都在树内（<code>S-T</code>）的边 <code>lx+ly</code> 不变，原有匹配边全部保留；"
          "两端都不在树内（<code>S'-T'</code>）的边不变；"
          "从 <code>S</code> 指向 <code>T'</code> 的边差值减少 <code>delta</code>，既保持 <code>&gt;= 0</code>，又至少有一条边变为 0 进入相等子图。"
      )],
      [P(
          "验证：若 <code>S={L1, L2}, T={R2}</code>，设 <code>L1-R1</code> 差值为 1、<code>L2-R1</code> 差值为 3，则 <code>delta = 1</code>。"
          "调整后 <code>L1, L2</code> 顶标减 1，<code>R2</code> 顶标加 1，原匹配 <code>L1-R2</code> 仍紧，新边 <code>L1-R1</code> 恰好进入相等子图。"
      )]),
     ("② 为什么 BFS 迭代版能把复杂度从 O(n^4) 压到稳定 O(n^3)",
      [P(
          "经典 DFS 递归版每次修改顶标后，都会清空 <code>vis</code> 从起点重跑整棵交错树：单次寻找增广路最多改 <code>O(n)</code> 次顶标，每次重搜 <code>O(n<sup>2</sup>)</code>，最坏被构造数据卡成 <code>O(n<sup>4</sup>)</code>。"
          "BFS 迭代版不丢弃已经建立好的交错树：每轮选出未入树右点中 <code>slack[j]</code> 最小的 <code>nxt</code>，"
          "直接令 <code>delta = slack[nxt]</code>，批量更新所有已入树点的顶标与未入树点的 <code>slack[j] -= delta</code>，"
          "随即把 <code>nxt</code> 纳入交错树并只用 <code>x = match_r[nxt]</code> 的一行去松弛剩余右点。"
      )],
      [P(
          "验证：每轮 <code>do-while</code> 至少有一个新右点 <code>nxt</code> 的 <code>vis[nxt]</code> 从 <code>false</code> 变为 <code>true</code>，"
          "故单次 <code>bfs(s)</code> 最多循环 <code>n</code> 次，每次循环扫 <code>n</code> 列为 <code>O(n)</code>，"
          "共 <code>n</code> 个左点，总时间严格 <code>O(n<sup>3</sup>)</code>，与边权分布完全无关。"
      )])],
    [P(
        "结论：维护交错树与最小松弛量 <code>slack[j]</code> 的 BFS 迭代版 KM，在任意边权（含负权、极端差值）下都严格保证 "
        "<b><code>O(n<sup>3</sup>)</code> 时间</b>与 <b><code>O(n<sup>2</sup>)</code> 空间</b>找到全局最大权完美匹配。"
    )],
    cover="覆盖：顶标对偶证明 / 交错树不重搜 / O(n^3) 推导",
    think=[
        ("如果某条边从非树左点指向树内右点（即 i ∉ S, j ∈ T），修改顶标后会怎样？",
         "结论：这条边的顶标和会增大 delta，可能离开相等子图，但完全不影响正确性。理由：由于 i ∉ S，这条边不可能属于当前匹配（若它属于匹配，则 j ∈ T 必然把 i 拉进 S），因此它离开相等子图不会破坏已有匹配，且 lx[i] + ly[j] 增大更不会破坏可行性不等式。常见错路：误以为所有相等子图边都必须永久保留，其实只需要保留交错树内的匹配边即可。"),
    ],
))

SEC.append(WALK(
    "主题 1 落地：二分图最大权完美匹配模板",
    [P(
        '例题 · 【模板】二分图最大权完美匹配 · '
        '<a href="https://www.luogu.com.cn/problem/P6577" target="_blank" rel="noopener">洛谷 P6577</a> '
        '<span class="badge diff">省选/NOI-</span> —— '
        '给定左右各 <code>n &lt;= 500</code> 个点、<code>m &lt;= n<sup>2</sup></code> 条带权边（权值绝对值不超过 <code>10<sup>9</sup></code>，保证存在完美匹配），'
        '求最大权完美匹配的权值和，并输出每个右部点 <code>1..n</code> 所匹配的左部点编号。'
    )],
    [("① 缺边初始化、重边取大与 BFS 增广主循环",
      [C(r'''const long long INF = 1e15;
// 缺边设为 -INF；若输入有重边，只保留权值更大的一条
for (int i = 1; i <= n; ++i)
    for (int j = 1; j <= n; ++j) w[i][j] = -INF;
for (int k = 0; k < m; ++k) {
    int u, v; long long c;
    cin >> u >> v >> c;
    w[u][v] = max(w[u][v], c);
}
for (int i = 1; i <= n; ++i) {
    lx[i] = -INF;
    for (int j = 1; j <= n; ++j) lx[i] = max(lx[i], w[i][j]);
}''', "建图与初始顶标"),
       DIAG("flow", cap="BFS 迭代版 KM 单轮增广流程", items=[
           "置 match_r[0] = s, y = 0；清空 vis[], slack[] = INF",
           {"c": "vis[y] = true; x = match_r[y];", "t": "将右点 y 及其匹配左点 x 加入交错树"},
           {"c": "d = lx[x] + ly[j] - w[x][j];", "t": "扫描未入树右点 j，更新 slack[j], pre[j] 并找最小 delta 与 nxt"},
           {"c": "lx[match_r[j]] -= delta; ly[j] += delta;", "t": "同步修改树内顶标，未入树点 slack[j] -= delta"},
           {"q": "match_r[nxt] == 0（找到未匹配右点）？", "yes": "沿 pre 倒推翻转整条增广路", "no": "令 y = nxt，继续扩张交错树"},
       ])],
      [P(
          "用 <code>match_r[0] = s</code> 把本轮新起点挂在虚右点 0 上，使得顶标更新循环 <code>for (j = 0..n)</code> 能顺带更新 <code>lx[s]</code>，免去单独特判起点。"
      )]),
     ("② 完整程序（P6577 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 505;
const long long INF = 1e15;

int n, m;
long long w[N][N], lx[N], ly[N], slack[N];
int match_r[N], pre[N];
bool vis[N];

void bfs(int s) {
    for (int j = 0; j <= n; ++j) vis[j] = false, slack[j] = INF, pre[j] = 0;
    int y = 0;
    match_r[0] = s;
    do {
        vis[y] = true;
        int x = match_r[y], nxt = 0;
        long long delta = INF;
        for (int j = 1; j <= n; ++j) {
            if (vis[j]) continue;
            long long d = lx[x] + ly[j] - w[x][j];
            if (d < slack[j]) {
                slack[j] = d;
                pre[j] = y;
            }
            if (slack[j] < delta) {
                delta = slack[j];
                nxt = j;
            }
        }
        for (int j = 0; j <= n; ++j) {
            if (vis[j]) {
                lx[match_r[j]] -= delta;
                ly[j] += delta;
            } else {
                slack[j] -= delta;
            }
        }
        y = nxt;
    } while (match_r[y] != 0);
    while (y) {
        match_r[y] = match_r[pre[y]];
        y = pre[y];
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j)
            w[i][j] = -INF;
    for (int k = 0; k < m; ++k) {
        int u, v;
        long long c;
        cin >> u >> v >> c;
        if (c > w[u][v]) w[u][v] = c;
    }
    for (int i = 1; i <= n; ++i) {
        lx[i] = -INF;
        ly[i] = 0;
        match_r[i] = 0;
        for (int j = 1; j <= n; ++j)
            if (w[i][j] > lx[i]) lx[i] = w[i][j];
    }
    for (int i = 1; i <= n; ++i) bfs(i);
    long long ans = 0;
    for (int j = 1; j <= n; ++j) ans += w[match_r[j]][j];
    cout << ans << '\n';
    for (int j = 1; j <= n; ++j)
        cout << match_r[j] << (j == n ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度严格 <code>O(n<sup>3</sup>)</code>，空间 <code>O(n<sup>2</sup>)</code>。注意 P6577 第二行要求输出每个<b>右部点</b>对应的左部点，直接按 <code>j = 1..n</code> 打印 <code>match_r[j]</code> 即可。"
      )])],
    [P(
        "竞赛用法：看到 <code>n &lt;= 500</code> 的二分图最大/最小权指派问题首选 BFS 版 KM；"
        "两个最高频坑点：一是边权与 <code>INF</code> 必须用 <code>long long</code> 且 <code>INF</code> 不能太大（取 <code>1e15</code> 防止 <code>lx[x] + ly[j] - w[x][j]</code> 溢出）；"
        "二是严禁用 DFS 递归版交 P6577，必被专门构造的 Hack 数据卡成 TLE。"
    )],
    cover="覆盖：洛谷 P6577 / BFS 迭代版 KM",
    tags=["模型：最大权完美匹配", "O(n^3)", "坑：INF溢出与DFS卡常"],
    think=[
        ("如果把代码里的 `if (slack[j] < delta)` 改成 `if (slack[j] <= delta)`，或者不初始化 `nxt = 0`，会出现什么问题？",
         "结论：若某次全部未入树点的 slack[j] 仍等于 INF 且未放宽边界，nxt 会停在 0 导致死循环；而改成 <= 本身在存在完美匹配时不会死循环，但必须确保 INF 严格大于最大可能差值。理由：最大可能边权差约为 2e9 乘步数，取 INF = 1e15 可保证至少存在一条合法边使 slack[j] < INF，从而 nxt 必指向有效未入树右点。常见错路：把 INF 设成 LLONG_MAX / 2，导致减掉 -INF 时直接溢出成负数。"),
    ],
))

# ================================================================ 主题 2：KM 经典建模变体与必经边判定
SEC.append(INTRO(
    "KM 建模变体：非完美匹配、最小权匹配与必经边判定",
    what=[P(
        "现实题目很少直接给出“两侧等大、边权求最大、必选完美匹配”的标准形式，但只需微调权矩阵 <code>w[i][j]</code>，所有常见变体都能无损归约到同一份 KM 模板。"
    )],
    can=[L([
        "<b>一般最大权匹配（允许某些点不匹配或选负权边不划算）</b>：补虚点使两侧均为 <code>max(nl, nr)</code>，将缺边及负权边一律置为 <code>0</code>，跑完 KM 后累加所有正权边；",
        "<b>最小权完美匹配</b>：把每条边权取反 <code>w[i][j] = -c</code>（缺边仍为 <code>-INF</code>），跑最大权完美匹配后再把答案取反；",
        "<b>最大权匹配的必经边判定</b>：先求出全局最大权 <code>best</code> 与一组方案，仅需枚举该方案中的 <code>n</code> 条匹配边（非该方案中的边绝不可能是必经边），逐条删除（置 <code>-INF</code>）重跑 KM，若最大权严格变小则为必经边，总复杂度 <code>O(n<sup>4</sup>)</code>。",
    ])],
    frame=[
        T(["题目需求", "矩阵改造方式", "复杂度"], [
            ["两侧点数不等 <code>nl != nr</code>", "扩充为 <code>N = max(nl, nr)</code>，虚点连边权 0", "<code>O(N<sup>3</sup>)</code>"],
            ["最小权完美匹配", "合法边权取 <code>-w</code>，缺边保持 <code>-INF</code>，结果取反", "<code>O(n<sup>3</sup>)</code>"],
            ["必经边（所有最优方案都含）", "只枚举任一最优匹配的 <code>n</code> 条边，删边重跑 KM 比较权和", "<code>O(n<sup>4</sup>)</code>"],
            ["最大比率匹配 <code>∑a / ∑b</code>", "二分比值 <code>mid</code>，令 <code>w = a - mid * b</code> 判最大权 <code>&gt;= 0</code>", "<code>O(n<sup>3</sup> log V)</code>"],
        ]),
        DIAG("compare",
             cap="DFS 递归版 KM vs BFS 迭代版 KM 工程对比",
             left=("DFS 递归版（易被卡）", [
                 "每次改顶标清空 vis 重跑整棵树",
                 "最坏复杂度 O(n^4)，P6577 必 TLE",
                 "实数权值下判等 == 易因浮点误差死循环",
             ]),
             right=("BFS 迭代版（竞赛推荐）", [
                 "保留交错树与 slack，每步至少扩充 1 点",
                 "任意数据严格 O(n^3)，常数极小",
                 "按最小 slack 取 nxt，支持实数权值不死循环",
             ])),
    ],
    cover="覆盖：KM 变体归约 / DFS 与 BFS 版本对比",
))

SEC.append(WALK(
    "用法 · 必经边判定：枚举初始最优匹配删边检验",
    [P(
        '对应题目：<a href="https://www.luogu.com.cn/problem/P3967" target="_blank" rel="noopener">洛谷 P3967 [TJOI2014] 匹配</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '给定 <code>n &lt;= 80</code> 的男女好感矩阵，求最大好感和，并按男方编号升序输出所有必经匹配边（在任意最大权完美匹配中都必须出现的边）。'
    )],
    [("① 先求一组最大权完美匹配，再逐条禁用这 n 条边检验",
      [C(r'''long long best = solve_km();
vector<pair<int, int>> init_edges;
for (int j = 1; j <= n; ++j)
    init_edges.push_back({match_r[j], j});
sort(init_edges.begin(), init_edges.end());

vector<pair<int, int>> must;
for (auto [u, v] : init_edges) {
    long long bak = w[u][v];
    w[u][v] = -INF;
    if (solve_km() < best) must.push_back({u, v});
    w[u][v] = bak;
}''', "仅需枚举初始匹配中的 n 条边")],
      [P(
          "一条边若连当前这组最大权匹配都没用到，就不可能在所有最优方案中都出现；因此候选集从 <code>n<sup>2</sup></code> 条直接缩减为 <code>n</code> 条，总复杂度降至 <code>O(n<sup>4</sup>)</code>。"
      )]),
     ("② 完整程序（P3967 AC 实现）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 85;
const long long INF = 1e15;

int n;
long long w[N][N], lx[N], ly[N], slack[N];
int match_r[N], pre[N];
bool vis[N];

void bfs(int s) {
    for (int j = 0; j <= n; ++j) vis[j] = false, slack[j] = INF, pre[j] = 0;
    int y = 0;
    match_r[0] = s;
    do {
        vis[y] = true;
        int x = match_r[y], nxt = 0;
        long long delta = INF;
        for (int j = 1; j <= n; ++j) {
            if (vis[j]) continue;
            long long d = lx[x] + ly[j] - w[x][j];
            if (d < slack[j]) slack[j] = d, pre[j] = y;
            if (slack[j] < delta) delta = slack[j], nxt = j;
        }
        for (int j = 0; j <= n; ++j) {
            if (vis[j]) lx[match_r[j]] -= delta, ly[j] += delta;
            else slack[j] -= delta;
        }
        y = nxt;
    } while (match_r[y] != 0);
    while (y) match_r[y] = match_r[pre[y]], y = pre[y];
}

long long solve_km() {
    for (int i = 1; i <= n; ++i) {
        lx[i] = -INF;
        ly[i] = 0;
        match_r[i] = 0;
        for (int j = 1; j <= n; ++j) lx[i] = max(lx[i], w[i][j]);
    }
    for (int i = 1; i <= n; ++i) bfs(i);
    long long sum = 0;
    for (int j = 1; j <= n; ++j) sum += w[match_r[j]][j];
    return sum;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j) cin >> w[i][j];
    long long best = solve_km();
    vector<pair<int, int>> base;
    for (int j = 1; j <= n; ++j) base.push_back({match_r[j], j});
    sort(base.begin(), base.end());
    cout << best << '\n';
    for (auto [u, v] : base) {
        long long bak = w[u][v];
        w[u][v] = -INF;
        if (solve_km() < best) cout << u << ' ' << v << '\n';
        w[u][v] = bak;
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "<code>n &lt;= 80</code> 时 <code>n<sup>4</sup> &approx; 4.1 &times; 10<sup>7</sup></code>，运行耗时不到 50ms；按男方编号排序后逐个检验，输出天然有序。"
      )])],
    [P(
        "竞赛用法：求最优解结构中的必经边/必选元素时，永远先求出一组特解，只在特解包含的 <code>O(n)</code> 条边上做删除重算，可以把枚举规模降低一个维度。"
    )],
    cover="覆盖：KM 必经边检验 / 洛谷 P3967",
    tags=["模型：必经边判定", "O(n^4)", "坑：删边后务必还原权值"],
    think=[
        ("如果题目改为 n <= 500，求最大权完美匹配的所有必经边，O(n^4) 会超时，有什么更快的思路？",
         "结论：可以在最终相等子图上跑一次 Tarjan 缩点实现 O(n^3) 判定。理由：根据互补松弛条件，任何最大权完美匹配只能使用最终可行顶标下的相等子图边；将初始匹配边定向为右到左、其余相等子图边定向为左到右，一条匹配边可被替换当且仅当它位于某个有向环中（即两端在同一强连通分量内）。常见错路：只检查原图全边而不限于相等子图，会把非最优边误算进替换环。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（用了 DFS 递归版 KM）：</b>在洛谷 P6577 等卡常题上，DFS 递归版会被专门构造的数据卡到 <code>O(n<sup>4</sup>)</code> 直接 TLE，必须使用保留交错树的 BFS 迭代版。",
    "<b>错 2（INF 取值不当导致溢出）：</b>把 <code>INF</code> 设成 <code>LLONG_MAX</code> 或 <code>4e18</code> 时，计算 <code>lx[x] + ly[j] - w[x][j]</code>（其中 <code>w[x][j] = -INF</code>）极易超出 64 位上限；对 <code>|w| &lt;= 10<sup>9</sup>, n &lt;= 500</code>，取 <code>INF = 1e15</code> 最稳妥。",
    "<b>错 3（输入重边直接覆盖或输出方向写反）：</b>若同一对 <code>(u, v)</code> 出现多条边，必须取最大值 <code>max(w[u][v], c)</code>；另外 P6577 要求按右部点 <code>1..n</code> 输出对应左部点，别误输出左部点对应的右部点。",
    "<b>错 4（把非完美匹配问题直接填 -INF）：</b>若题目允许某些点不匹配或负权边可不选，缺边和负权边应填 <code>0</code> 而非 <code>-INF</code>，否则 KM 会强行选满 <code>n</code> 条边把负权甚至 <code>-INF</code> 算进答案。",
]))

SEC.append(REPRO(
    "合上页面，从空白文件独立写出 BFS 迭代版 KM，并写一个 n <= 8 的全排列暴力程序对拍 1000 组含负权和缺边的随机矩阵。",
    "刻意把 `w[i][j]` 初始化改为 `0` 测试含全负权边的完美匹配样例，观察答案如何出错并体会 `-INF` 与 `0` 的本质区别。",
))

M = MATH("数学补给：线性规划对偶视角与内存估算", [
    P(
        "二分图最大权完美匹配可以写为线性规划：最大化 <code>∑w<sub>ij</sub>x<sub>ij</sub></code>，约束为每行每列之和等于 1、<code>x<sub>ij</sub> &gt;= 0</code>。"
        "由于二分图关联矩阵满足全幺模性，其线性松弛最优解自动为整数。它的对偶规划正是最小化 <code>∑lx<sub>i</sub> + ∑ly<sub>j</sub></code>，约束为 <code>lx<sub>i</sub> + ly<sub>j</sub> &gt;= w<sub>ij</sub></code>。"
        "KM 算法始终维护对偶可行解 <code>(lx, ly)</code>，并不断在紧约束（相等子图）上扩大原问题匹配，一旦凑满 <code>n</code> 条匹配边，原对偶目标值相等，由强对偶定理立即证毕。"
    ),
    P(
        "空间估算：当 <code>n = 500</code> 时，<code>long long w[505][505]</code> 占用 <code>505 &times; 505 &times; 8 &approx; 2.04 MB</code>，其余一维数组总计不足 50 KB；"
        "时间操作量：<code>n<sup>3</sup> = 1.25 &times; 10<sup>8</sup></code> 次纯数组比较与加减，在 C++ <code>-O2</code> 下仅需约 100~150 ms。"
    ),
])

CHECK = [
    "能不看代码口述可行顶标、相等子图、松弛量 slack 的定义，以及为何等号成立即全局最优。",
    "能独立写出严格 O(n^3) 的 BFS 迭代版 KM，并清楚 `match_r[0] = s` 与 `pre[j]` 倒推的作用。",
    "能根据题意把非完美匹配、最小权匹配、必经边判定和最大比率匹配快速归约到 KM。",
]

CH1 = CH(
    "运动员最佳匹配问题", "P1559", "提高+/省选-", "https://www.luogu.com.cn/problem/P1559",
    [P(
        "羽毛球队有男女运动员各 <code>n &lt;= 20</code> 人，给定男配女优势矩阵 <code>P[i][j]</code> 与女配男优势矩阵 <code>Q[j][i]</code>。"
        "若男 <code>i</code> 与女 <code>j</code> 搭档混合双打，则竞赛优势为 <code>P[i][j] &times; Q[j][i]</code>。求所有男女一一配对后的最大竞赛优势总和。"
    )],
    sample="输入：\n3\n10 2 3\n2 3 4\n3 4 5\n2 2 2\n3 5 3\n4 5 1\n\n输出：\n52",
    hint=[
        "每一对男女配对的贡献只取决于两人编号 (i, j)，与其他配对互不干扰。",
        "直接令边权 w[i][j] = P[i][j] * Q[j][i]，问题立刻变成标准最大权完美匹配。",
    ],
    idea=[
        "将男运动员作为左部点 1..n，女运动员作为右部点 1..n，连权值为 P[i][j] * Q[j][i] 的完全二分图。",
        "直接调用 BFS 迭代版 KM 算法求最大权完美匹配即可，相比搜索剪枝或状压 DP，KM 在 n 扩大到 500 时同样稳定通过。",
        "时间复杂度 O(n^3)，空间复杂度 O(n^2)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 25;
const long long INF = 1e15;

int n;
long long P[N][N], Q[N][N], w[N][N], lx[N], ly[N], slack[N];
int match_r[N], pre[N];
bool vis[N];

void bfs(int s) {
    for (int j = 0; j <= n; ++j) vis[j] = false, slack[j] = INF, pre[j] = 0;
    int y = 0;
    match_r[0] = s;
    do {
        vis[y] = true;
        int x = match_r[y], nxt = 0;
        long long delta = INF;
        for (int j = 1; j <= n; ++j) {
            if (vis[j]) continue;
            long long d = lx[x] + ly[j] - w[x][j];
            if (d < slack[j]) slack[j] = d, pre[j] = y;
            if (slack[j] < delta) delta = slack[j], nxt = j;
        }
        for (int j = 0; j <= n; ++j) {
            if (vis[j]) lx[match_r[j]] -= delta, ly[j] += delta;
            else slack[j] -= delta;
        }
        y = nxt;
    } while (match_r[y] != 0);
    while (y) match_r[y] = match_r[pre[y]], y = pre[y];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j) cin >> P[i][j];
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j) cin >> Q[i][j];
    for (int i = 1; i <= n; ++i) {
        lx[i] = -INF;
        ly[i] = 0;
        match_r[i] = 0;
        for (int j = 1; j <= n; ++j) {
            w[i][j] = P[i][j] * Q[j][i];
            lx[i] = max(lx[i], w[i][j]);
        }
    }
    for (int i = 1; i <= n; ++i) bfs(i);
    long long ans = 0;
    for (int j = 1; j <= n; ++j) ans += w[match_r[j]][j];
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("w[i][j] = P[i][j] * Q[j][i]", "注意第二张矩阵的下标是 Q[j][i]（女 j 配男 i），不要误写成 Q[i][j]"),
        ("bfs(i)", "每次增量加入 1 个男运动员，严格 O(n^2) 维护交错树"),
    ],
    pitfalls=[
        "最容易写错的是把 Q[j][i] 写成 Q[i][j]，读题时务必核对行列含义。",
        "乘积 P[i][j] * Q[j][i] 累加建议使用 long long 避免溢出。",
    ],
)

CH2 = CH(
    "[SDOI2017] 新生舞会", "P3705", "省选/NOI-", "https://www.luogu.com.cn/problem/P3705",
    [P(
        "学校有 <code>n &lt;= 100</code> 名男生和 <code>n</code> 名女生，男生 <code>i</code> 与女生 <code>j</code> 搭档的喜悦程度为 <code>a[i][j]</code>、不协调程度为 <code>b[i][j]</code>（均在 <code>[1, 10<sup>4</sup>]</code>）。"
        "将所有人两两配成 <code>n</code> 对，最大化 <code>C = (∑a[i][p_i]) / (∑b[i][p_i])</code>，输出保留 6 位小数。"
    )],
    sample="输入：\n3\n19 17 16\n25 24 23\n35 36 31\n9 5 6\n3 4 2\n7 8 9\n\n输出：\n5.357143",
    hint=[
        "遇到形如 (∑a) / (∑b) 的分式最优化，第一时间联想到 0/1 分数规划：二分答案 mid。",
        "不等式 (∑a) / (∑b) >= mid 等价于 ∑(a[i][p_i] - mid * b[i][p_i]) >= 0，恰好是边权为实数的最大权完美匹配。",
    ],
    idea=[
        "二分最终比值 mid ∈ [0, 10000]，固定二分次数 55 次即可保证精度远优于 1e-9。",
        "每次 check(mid) 令 w[i][j] = a[i][j] - mid * b[i][j]，跑一遍 BFS 迭代版实数 KM，判断最大权完美匹配是否 >= 0。",
        "得益于 BFS 迭代版 KM 按最小 slack 推进而不依赖浮点判等 ==，实数权值下完全不会死循环。时间复杂度 O(n^3 log(V / eps))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 105;
const double INF = 1e18;

int n;
int a[N][N], b[N][N];
double w[N][N], lx[N], ly[N], slack[N];
int match_r[N], pre[N];
bool vis[N];

void bfs(int s) {
    for (int j = 0; j <= n; ++j) vis[j] = false, slack[j] = INF, pre[j] = 0;
    int y = 0;
    match_r[0] = s;
    do {
        vis[y] = true;
        int x = match_r[y], nxt = 0;
        double delta = INF;
        for (int j = 1; j <= n; ++j) {
            if (vis[j]) continue;
            double d = lx[x] + ly[j] - w[x][j];
            if (d < slack[j]) slack[j] = d, pre[j] = y;
            if (slack[j] < delta) delta = slack[j], nxt = j;
        }
        for (int j = 0; j <= n; ++j) {
            if (vis[j]) lx[match_r[j]] -= delta, ly[j] += delta;
            else slack[j] -= delta;
        }
        y = nxt;
    } while (match_r[y] != 0);
    while (y) match_r[y] = match_r[pre[y]], y = pre[y];
}

bool check(double mid) {
    for (int i = 1; i <= n; ++i) {
        lx[i] = -INF;
        ly[i] = 0.0;
        match_r[i] = 0;
        for (int j = 1; j <= n; ++j) {
            w[i][j] = a[i][j] - mid * b[i][j];
            if (w[i][j] > lx[i]) lx[i] = w[i][j];
        }
    }
    for (int i = 1; i <= n; ++i) bfs(i);
    double sum = 0.0;
    for (int j = 1; j <= n; ++j) sum += w[match_r[j]][j];
    return sum >= 0.0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j) cin >> a[i][j];
    for (int i = 1; i <= n; ++i)
        for (int j = 1; j <= n; ++j) cin >> b[i][j];
    double l = 0.0, r = 10000.0;
    for (int it = 0; it < 55; ++it) {
        double mid = (l + r) * 0.5;
        if (check(mid)) l = mid;
        else r = mid;
    }
    cout << fixed << setprecision(6) << l << '\n';
    return 0;
}''',
    explain=[
        ("w[i][j] = a[i][j] - mid * b[i][j]", "0/1 分数规划把分式极值线性化为带权完美匹配判定"),
        ("for (int it = 0; it < 55; ++it)", "固定迭代 55 次比用 while(r - l > eps) 更安全，避免浮点死循环且区间缩至 1e-12"),
    ],
    pitfalls=[
        "若用 DFS 递归版实数 KM，相等判定 fabs(lx+ly-w) < eps 极易调参失败导致死循环，务必用 BFS 迭代版。",
        "二分右边界必须至少取 10000.0（最大 a[i][j] / 最小 b[i][j] = 10000 / 1），不要设小。",
    ],
)

LESSONS = [LESSON(
    68, "二分图进阶：最大权匹配（KM 算法）",
    "从可行顶标与相等子图出发，掌握严格 O(n^3) 的 BFS 迭代版 KM 算法，以及最小权、非完美匹配、必经边与分数规划建模。",
    80, ["KM 算法", "顶标", "最大权匹配"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki 二分图最大权匹配", "《算法竞赛进阶指南》二分图匹配章节"],
)]
