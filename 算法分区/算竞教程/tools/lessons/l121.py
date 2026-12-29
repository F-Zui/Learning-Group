# -*- coding: utf-8 -*-
"""第 121 节 · 背包进阶：多重背包单调队列优化、分组与有依赖背包"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "学完 0/1 背包与完全背包后，真实竞赛题往往在物品数量与选择规则上进一步加码：每种物品限选 <code>c<sub>i</sub></code> 件（<b>多重背包</b>）、若干物品互斥至多选一件（<b>分组背包</b>）、选附件前必选主件（<b>有依赖的背包</b>）。"
    "本节先用<b>按余数分组 + 单调队列</b>把多重背包彻底压到线性 <code>O(nW)</code>，再讲清分组背包的循环顺序铁律与附件打包化归。"
))
SEC.append(Q(
    "多重背包单调队列靠「同余拆链 + 减去线性偏移」消除数量因子；分组背包靠「组外、容量中、组内最里」强制互斥；小附件依赖背包直接打包成分组背包。"
))

# ================================================================ 主题 1：多重背包单调队列优化
SEC.append(INTRO(
    "多重背包单调队列优化：把 O(nW log c) 再降一维到 O(nW)",
    what=[P(
        "<b>多重背包</b>指第 <code>i</code> 种物品重 <code>w<sub>i</sub></code>、价值 <code>v<sub>i</sub></code>、至多选 <code>c<sub>i</sub></code> 件，求总重不超过 <code>W</code> 时的最大总价值。"
        "转移方程为 <code>dp[j] = max<sub>0 ≤ t ≤ c<sub>i</sub></sub> (dp<sub>old</sub>[j - t·w<sub>i</sub>] + t·v<sub>i</sub>)</code>。"
        "由于 <code>j</code> 只从模 <code>w<sub>i</sub></code> 同余的前驱转移，按余数 <code>r ∈ [0, w<sub>i</sub> - 1]</code> 拆链后，每条链上的转移正好是一个定长 <code>c<sub>i</sub></code> 的<b>滑动窗口最大值</b>问题，可用单调队列均摊 <code>O(1)</code> 完成每个状态的更新。"
    )],
    can=[L([
        "<b>极限时间复杂度 O(nW)</b>：完全摆脱物品件数 <code>c<sub>i</sub></code>（哪怕 <code>c<sub>i</sub> = 10⁹</code> 仍为严格 <code>O(nW)</code>），彻底解决二进制拆分被卡 <code>log c</code> 常数的问题；",
        "<b>空间复杂度 O(W)</b>：只需保留上一轮数组 <code>pre[]</code> 与一个长度 <code>W</code> 的手写数组单调队列；",
        "<b>选型边界</b>：若 <code>n · W · log c ≤ 2 × 10⁷</code>，二进制拆分代码更短；一旦 <code>nW</code> 已逼近 <code>10⁷</code> 量级或 <code>c</code> 极大，必须上单调队列优化。"
    ])],
    frame=[
        C(r'''// 多重背包单调队列优化最小骨架（处理一件重量 w、价值 v、数量 c 的物品）
memcpy(pre, dp, sizeof(int) * (W + 1)); // 保存上一轮状态，避免同层污染
for (int r = 0; r < w; ++r) {           // 枚举余数 r = j % w
    int hh = 0, tt = -1;
    for (int k = 0; r + k * w <= W; ++k) {
        int val = pre[r + k * w] - k * v;          // 剥离偏移后的比较基准
        while (hh <= tt && q[hh] < k - c) ++hh;    // 弹出滑出窗口的队头
        while (hh <= tt && qval[tt] <= val) --tt;  // 维护队内单调递减
        q[++tt] = k; qval[tt] = val;
        dp[r + k * w] = qval[hh] + k * v;          // 队头即为窗口最优前驱
    }
}''', "单调队列多重背包基本框架"),
        DIAG("compare", cap="多重背包：二进制拆分 vs 单调队列优化对比",
             left=("二进制拆分（转化为 0/1 背包）", [
                 "把 c 拆成 1, 2, 4, ..., 余数 共 O(log c) 份",
                 "时间复杂度 O(n · W · log c)",
                 "代码仅 10 行，极难写错",
                 "nW 达 10^7 时多一个 log c ≈ 15 倍可能 TLE",
             ]),
             right=("单调队列优化（按模拆链滑窗）", [
                 "按 j % w 拆成 w 条独立链，每链滑窗取最值",
                 "严格线性时间复杂度 O(n · W)",
                 "需备份上一轮 dp 数组并剥离 k·v 偏移",
                 "大数据多重背包与混合背包的最优通解",
             ]))
    ],
    cover="覆盖：多重背包定义 / 单调队列骨架 / 方案对比",
    think=[
        ("在单调队列优化多重背包的循环中，如果不把上一轮 dp 拷贝到 pre，直接原地读写 dp 数组会怎样？",
         "结论：会导致逻辑错误（变成无限次选取的完全背包或重复叠加价值）。理由：内层 k 是从小到大递增遍历的，若直接修改 dp[r + k*w]，随后遍历到更大 k 时读到的将是本轮已经选过该物品的新值，破坏了「只能从上一轮状态转移」的前提；而把 k 倒序写又与窗口起点向前推移相冲突。常见错路：习惯性沿用一维滚动数组省掉 pre，结果连样例都过不了。"),
    ],
))

SEC.append(DERIVE(
    "同余拆链与偏移量剥离：为什么单调队列能比较不同位置的候选",
    [P(
        "问题：转移式 <code>dp[j] = max<sub>t ∈ [0, c]</sub> (pre[j - t·w] + t·v)</code> 里，随着 <code>j</code> 增大，同一个历史状态 <code>pre[p·w + r]</code> 附带的加成 <code>(k - p)·v</code> 一直在变，怎么放进单调队列里直接比大小？"
    )],
    [("① 按余数 r = j mod w 改写下标",
      [P(
          "令 <code>j = k·w + r</code>（<code>0 ≤ r &lt; w</code>），历史前驱可写为 <code>p·w + r</code>，其中 <code>k - c ≤ p ≤ k</code>，选取件数 <code>t = k - p</code>。"
          "代入原转移方程得：<code>dp[k·w + r] = max<sub>k-c ≤ p ≤ k</sub> (pre[p·w + r] + (k - p)·v)</code>。"
      )],
      [P(
          "验证：设 <code>w = 3, v = 5, c = 2</code>，对余数 <code>r = 1</code> 这条链，状态依次是容量 <code>1(k=0), 4(k=1), 7(k=2), 10(k=3)</code>。"
          "计算容量 <code>10(k=3)</code> 时，合法前驱恰为 <code>p ∈ [1, 3]</code>（对应容量 <code>4, 7, 10</code>，分别选 <code>2, 1, 0</code> 件）。"
      )]),
     ("② 剥离常数项 k·v，队列只存与 k 无关的基准值",
      [P(
          "把只依赖当前 <code>k</code> 的 <code>+ k·v</code> 提到 <code>max</code> 外面："
          "<code>dp[k·w + r] = k·v + max<sub>k-c ≤ p ≤ k</sub> (pre[p·w + r] - p·v)</code>。"
          "令 <code>g(p) = pre[p·w + r] - p·v</code>，它完全不随 <code>k</code> 变化！因此任何两个候选下标 <code>p<sub>1</sub> &lt; p<sub>2</sub></code> 之间的优劣关系是永久固定的，直接维护 <code>g(p)</code> 单调递减队列即可。"
      )],
      [P(
          "验证：承接上例设 <code>pre[1]=0, pre[4]=7, pre[7]=11, pre[10]=12</code>。"
          "算得基准值 <code>g(0)=0, g(1)=2, g(2)=1, g(3)=-3</code>。"
          "当 <code>k = 3</code> 时，窗口 <code>[1, 3]</code> 队头为 <code>p = 1（g=2）</code>，故 <code>dp[10] = 2 + 3×5 = 17</code>（即容量 4 的 7 加上 2 件的 10），与枚举核对完全一致。"
      )]),
     ("③ 队列快照与均摊 O(1) 复杂度",
      [DIAG("queue", cap="余数链 r = 1（w=3, v=5, c=2）推进到 k = 3 时的单调队列状态",
            items=["p=1 | g=2", "p=2 | g=1", "p=3 | g=-3"],
            head=0, tail=2, hl=[0],
            note="p=0 因 0 < k-c=1 已从队头弹出；队内 g 值严格递减，取队头 g(1)=2 加上 3×5 得 dp[10]=17。")],
      [P(
          "每条链的每个下标 <code>k</code> 至多入队 1 次、出队 1 次；所有余数链的节点总数之和恰好为 <code>W + 1</code>，故单件物品总耗时严格 <code>O(W)</code>。"
      )])],
    [P(
        "结论：通过 <code>j = k·w + r</code> 同余拆链并提取 <code>k·v</code>，多重背包每一层转移都等价于总长度 <code>W + 1</code> 的滑动窗口最值，总复杂度严格 <code>O(nW)</code>。"
    )],
    cover="覆盖：同余拆链 / 偏移剥离 / 均摊分析",
    think=[
        ("如果某件多重背包物品满足 w == 0 或 c * w >= W，单调队列循环会遇到什么问题，应该如何预处理？",
         "结论：w == 0 时 r < w 循环不执行且若 v > 0 应特判直接累加 c*v（否则按 0 跳过）；而 c * w >= W 时可直接按完全背包正序一维转移，既快又省 pre 拷贝。理由：当数量上限乘重量已覆盖整个背包，数量限制形同虚设，完全背包单层正序循环只需 2 行且免去队列维护与内存拷贝；同时将 c = min(c, W / w) 也能防止 k - c 整数溢出。常见错路：没对 c 取 min(c, W / w)，当 c = 10^9 时虽然逻辑还对但浪费判断或遇到 w=0 死循环。"),
    ],
))

SEC.append(WALK(
    "多重背包单调队列落地：宝物筛选",
    [P(
        '例题 · 宝物筛选 · '
        '<a href="https://www.luogu.com.cn/problem/P1776" target="_blank" rel="noopener">洛谷 P1776</a> '
        '<span class="badge diff">普及+/提高</span> —— '
        '给定 <code>n</code>（<code>n ≤ 100</code>）种宝物和载重上限 <code>W</code>（<code>W ≤ 4 × 10⁴</code>），'
        '第 <code>i</code> 种宝物价值 <code>v<sub>i</sub></code>、重量 <code>w<sub>i</sub></code>、件数 <code>m<sub>i</sub> ≤ 10⁵</code>，求最大装载价值。'
    )],
    [("① 按模分类滑动窗口转移代码与流程图",
      [C(r'''int c = min(m, W / w);
memcpy(pre, dp, sizeof(int) * (W + 1));
for (int r = 0; r < w; ++r) {
    int hh = 0, tt = -1;
    for (int k = 0; r + k * w <= W; ++k) {
        int val = pre[r + k * w] - k * v;
        while (hh <= tt && q[hh] < k - c) ++hh;
        while (hh <= tt && qv[tt] <= val) --tt;
        q[++tt] = k;
        qv[tt] = val;
        dp[r + k * w] = qv[hh] + k * v;
    }
}''', "核心单调队列转移"),
       DIAG("flow", cap="洛谷 P1776 按模分类滑动窗口单调队列执行流程", items=[
           "读入物品 (v, w, m)，特判 w == 0 并令 c = min(m, W / w)",
           {"c": "memcpy(pre, dp, ...);", "t": "备份上一轮状态到 pre"},
           {"c": "for (r = 0; r < w; ++r) hh = 0, tt = -1;", "t": "按余数 r 拆链，清空队列"},
           {"q": "对当前 k，队头 q[hh] < k - c？", "yes": "弹出过时队头 ++hh", "no": "队头在窗口内"},
           {"c": "弹出队尾 qv[tt] <= pre[r+kw]-kv，入队后 dp[r+kw] = qv[hh] + kv;", "t": "维护单调递减并更新答案"},
       ])],
      [P(
          "先截断 <code>c = min(m, W / w)</code>；内层先弹过期队头、再把队尾所有不如当前基准值 <code>val</code> 的元素弹掉、最后入队并用队头更新 <code>dp[r + k * w]</code>（包含选 0 件的自身状态，所以 <code>k</code> 先入队再取队头）。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXW = 40005;
int dp[MAXW], pre[MAXW], q[MAXW], qv[MAXW];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, W;
    cin >> n >> W;
    long long zeroBonus = 0;
    for (int i = 0; i < n; ++i) {
        int v, w, m;
        cin >> v >> w >> m;
        if (w == 0) {
            if (v > 0) zeroBonus += 1LL * v * m;
            continue;
        }
        int c = min(m, W / w);
        memcpy(pre, dp, sizeof(int) * (W + 1));
        for (int r = 0; r < w; ++r) {
            int hh = 0, tt = -1;
            for (int k = 0; r + k * w <= W; ++k) {
                int val = pre[r + k * w] - k * v;
                while (hh <= tt && q[hh] < k - c) ++hh;
                while (hh <= tt && qv[tt] <= val) --tt;
                q[++tt] = k;
                qv[tt] = val;
                dp[r + k * w] = qv[hh] + k * v;
            }
        }
    }
    cout << dp[W] + zeroBonus << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度严格 <code>O(nW)</code>（最多 <code>4 × 10⁶</code> 次操作，耗时约 15ms），空间 <code>O(W)</code>；特判了重量为 0 的边界情况。"
      )])],
    [P(
        "竞赛用法：看到 <code>nW ≤ 10⁷</code> 但每种物品数量高达 <code>10⁵</code> 以上的多重背包直接上单调队列；两个高频坑：一是把 <code>dp[r + k*w]</code> 放在入队前更新漏掉「选 0 件」，二是队列数组只开了 <code>n</code> 没开 <code>W</code> 导致 RE。"
    )],
    cover="覆盖：洛谷 P1776 / 单调队列多重背包",
    tags=["模型：多重背包单调队列", "O(nW)", "坑：忘记备份 pre 与 w=0"],
))

# ================================================================ 主题 2：分组背包
SEC.append(INTRO(
    "分组背包（Grouped Knapsack）：互斥集合的「外组、中容、内物」铁律",
    what=[P(
        "<b>分组背包</b>将全部物品划分为 <code>G</code> 组，每组内部的所有物品<b>互相冲突，至多只能选一件</b>，求总重不超过 <code>W</code> 时的最大总价值。"
    )],
    can=[L([
        "<b>通用互斥建模</b>：一切「每个阶段/每个槽位有若干互斥决策，消耗一定代价并获得收益」的问题都可化归为分组背包；",
        "<b>时间与空间复杂度</b>：时间 <code>O(W · ∑|group<sub>g</sub>|)</code>（即 <code>O(nW)</code>），滚动一维空间 <code>O(W)</code>。"
    ])],
    frame=[
        C(r'''// 分组背包三层循环铁律：外层组 → 中层容量倒序 → 内层组内物品
for (int g = 1; g <= G; ++g) {             // 1. 逐组决策
    for (int j = W; j >= 0; --j) {         // 2. 容量必须在组内物品外层且倒序！
        for (auto [w, v] : group[g]) {     // 3. 组内互斥：统一从上一组 dp[j - w] 转移
            if (j >= w) dp[j] = max(dp[j], dp[j - w] + v);
        }
    }
}''', "分组背包标准骨架"),
    ],
    cover="覆盖：分组背包定义 / 循环顺序铁律",
    think=[
        ("如果把分组背包的第二层（容量 j 倒序）和第三层（枚举组内物品）交换顺序，程序会算错什么？",
         "结论：会允许在同一组内选出多件物品，彻底破坏「每组至多选一件」的互斥约束。理由：若先枚举组内物品再倒序枚举容量 j，处理组内第 2 件物品时，dp[j - w2] 里已经混入了刚才选过同组第 1 件物品的状态，等价于把整组拆成了普通 0/1 背包。常见错路：机械背诵 0/1 背包「物品在外、容量在内」的习惯，照搬到分组背包导致样例就 WA。"),
    ],
))

SEC.append(WALK(
    "用法 · 分组背包落地：通天之分组背包",
    [P(
        '对应题目：<a href="https://www.luogu.com.cn/problem/P1757" target="_blank" rel="noopener">洛谷 P1757 通天之分组背包</a> '
        '<span class="badge diff">普及-</span> —— '
        '给定背包容量 <code>m ≤ 1000</code> 和 <code>n ≤ 1000</code> 件物品，每件给出重量 <code>a</code>、价值 <code>b</code> 与所属组号 <code>c</code>（组号可能不连续，上限 100），每组至多选一件，求最大总价值。'
    )],
    [("① 按组桶装与标准三层循环",
      [C(r'''vector<pair<int, int>> grp[105];
int maxG = 0;
for (int i = 0; i < n; ++i) {
    int a, b, c;
    cin >> a >> b >> c;
    grp[c].push_back({a, b});
    maxG = max(maxG, c);
}
for (int g = 1; g <= maxG; ++g)
    for (int j = m; j >= 0; --j)
        for (auto [w, v] : grp[g])
            if (j >= w) dp[j] = max(dp[j], dp[j - w] + v);''', "按组归类与互斥转移")],
      [P(
          "用 <code>vector</code> 数组按组号 <code>c</code> 归类并记录最大组号 <code>maxG</code>（兼容跳号空组）；内层固定容量 <code>j</code> 后再扫同组物品，保证每次读到的 <code>dp[j - w]</code> 均来自前 <code>g - 1</code> 组。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m, n;
    cin >> m >> n;
    vector<vector<pair<int, int>>> grp(1005);
    int maxG = 0;
    for (int i = 0; i < n; ++i) {
        int a, b, c;
        cin >> a >> b >> c;
        if (c >= (int)grp.size()) grp.resize(c + 1);
        grp[c].push_back({a, b});
        maxG = max(maxG, c);
    }
    vector<int> dp(m + 1, 0);
    for (int g = 1; g <= maxG; ++g) {
        if (grp[g].empty()) continue;
        for (int j = m; j >= 0; --j) {
            for (auto [w, v] : grp[g]) {
                if (j >= w) dp[j] = max(dp[j], dp[j - w] + v);
            }
        }
    }
    cout << dp[m] << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度 <code>O(nm)</code>（至多 <code>10⁶</code> 次运算），空间 <code>O(n + m)</code>；动态兼容组号大小，空组直接跳过。"
      )])],
    [P(
        "竞赛用法：只要题面出现「每行/每类/每座城堡至多选一种方案」，立刻抽象成分组背包；唯一铁律就是容量倒序必须包在组内枚举外面。"
    )],
    cover="覆盖：洛谷 P1757 / 分组背包落地",
    tags=["模型：分组背包", "O(nm)", "坑：二三层循环写反"],
))

# ================================================================ 主题 3：有依赖的背包
SEC.append(INTRO(
    "有依赖的背包（主件-附件模型）：子集打包化归分组背包",
    what=[P(
        "<b>有依赖的背包</b>指物品间存在前置依赖：若选附件 <code>y</code>，则必须先选其所属主件 <code>x</code>。"
        "当每个主件的附件数量很少（例如 NOIP 经典的至多 2 个附件）时，无需建树做树上背包，直接枚举该主件及其附件的合法组合打包成一个「互斥组」，瞬间转化为<b>分组背包</b>。"
    )],
    can=[L([
        "<b>小附件依赖秒杀</b>：若主件最多带 <code>k</code> 个附件（<code>k ≤ 2</code> 或 <code>k ≤ 10</code>），直接枚举附件子集生成 <code>2<sup>k</sup></code> 个互斥组合，复杂度 <code>O(n · W · 2<sup>k</sup>)</code>；",
        "<b>延伸衔接</b>：当依赖关系形成一般多叉树（附件还能再带附件）时，则需要升级为第 123 节的<b>树上背包</b>。"
    ])],
    frame=[
        C(r'''// 主件带至多 2 个附件 → 打包成 1~4 种互斥方案的分组背包
vector<pair<int, int>> opt;
opt.push_back({mw, mv});                                     // 方案 1：只选主件
if (cnt >= 1) opt.push_back({mw + aw[0], mv + av[0]});       // 方案 2：主 + 附 1
if (cnt >= 2) {
    opt.push_back({mw + aw[1], mv + av[1]});                 // 方案 3：主 + 附 2
    opt.push_back({mw + aw[0] + aw[1], mv + av[0] + av[1]}); // 方案 4：主 + 附 1 + 附 2
}
// 随后直接套用分组背包：j 倒序在外，opt 枚举在内''', "主附件打包基本框架"),
    ],
    cover="覆盖：依赖背包定义 / 子集打包化归",
))

SEC.append(DERIVE(
    "附件组合打包为何完全等价于无依赖的分组背包",
    [P(
        "问题：选附件必选主件，如果先按 0/1 背包处理主件再处理附件，无法知道 <code>dp[j]</code> 中到底选没选主件；如何彻底消除依赖耦合？"
    )],
    [("① 枚举单主件簇的全部合法决策",
      [P(
          "观察一个主件 <code>u</code> 和它的附件集合 <code>A(u)</code>：对外界其余主件而言，我们对簇 <code>{u} ∪ A(u)</code> 的整体选择无非是「什么都不选」，"
          "或是「选主件 <code>u</code> 再搭配 <code>A(u)</code> 的任意一个子集 <code>S ⊆ A(u)</code>」。"
          "这些方案两两互斥，恰好只能发生其中之一。"
      )],
      [P(
          "验证：当 <code>|A(u)| = 2</code> 时，非空合法方案恰好是 <code>{主}、{主,附1}、{主,附2}、{主,附1,附2}</code> 共 4 种，既不会出现漏选主件的非法态，也完整覆盖全部合法组合。"
      )]),
     ("② 簇间独立性与分组背包复杂度",
      [P(
          "由于不同主件的附件互不相交，各主件簇之间完全独立，直接对每个主件簇运行一次分组背包转移，总状态转移次数不超过 <code>4 · m · n</code>。"
      )],
      [P(
          "验证：在金明的预算方案中 <code>m ≤ 60, n ≤ 32000</code>（且价格均为 10 的倍数，可整体除 10 令 <code>n' ≤ 3200</code>），总计算量仅 <code>4 × 60 × 3200 ≈ 7.7 × 10⁵</code>。"
      )])],
    [P(
        "结论：有限附件的主从依赖背包只需把「主件 + 附件子集」打包成互斥组，即可零耦合化归为分组背包。"
    )],
    cover="覆盖：主附件打包等价性 / 复杂度估算",
))

SEC.append(WALK(
    "有依赖背包落地：金明的预算方案",
    [P(
        '例题 · [NOIP 2006 提高组] 金明的预算方案 · '
        '<a href="https://www.luogu.com.cn/problem/P1064" target="_blank" rel="noopener">洛谷 P1064</a> '
        '<span class="badge diff">普及+/提高</span> —— '
        '总预算 <code>n ≤ 32000</code>（所有价格均为 10 的倍数），<code>m ≤ 60</code> 件物品，每件给出价格 <code>v</code>、重要度 <code>p</code> 与所属主件编号 <code>q</code>（<code>q = 0</code> 为主件，每个主件至多 2 个附件），求总花费不超过 <code>n</code> 时 <code>∑ v<sub>i</sub> · p<sub>i</sub></code> 的最大值。'
    )],
    [("① 主件归组与 4 种互斥方案打包",
      [C(r'''for (int i = 1; i <= m; ++i) {
    if (!isMain[i]) continue;
    vector<pair<int, int>> opt;
    opt.push_back({w[i], val[i]});
    int k = att[i].size();
    if (k >= 1) opt.push_back({w[i] + w[att[i][0]], val[i] + val[att[i][0]]});
    if (k >= 2) {
        opt.push_back({w[i] + w[att[i][1]], val[i] + val[att[i][1]]});
        opt.push_back({w[i] + w[att[i][0]] + w[att[i][1]],
                       val[i] + val[att[i][0]] + val[att[i][1]]});
    }
    for (int j = n; j >= 0; --j)
        for (auto [cw, cv] : opt)
            if (j >= cw) dp[j] = max(dp[j], dp[j - cw] + cv);
}''', "打包并做分组背包")],
      [P(
          "先读完全部物品再把附件挂到对应主件 <code>att[q]</code> 下（因为输入顺序中附件可能出现在主件之前）；把预算与单价同除 10 缩小 10 倍，输出时乘回 10 即可。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    n /= 10;
    vector<int> w(m + 1), val(m + 1), isMain(m + 1, 0);
    vector<vector<int>> att(m + 1);
    for (int i = 1; i <= m; ++i) {
        int v, p, q;
        cin >> v >> p >> q;
        w[i] = v / 10;
        val[i] = w[i] * p;
        if (q == 0) isMain[i] = 1;
        else att[q].push_back(i);
    }
    vector<int> dp(n + 1, 0);
    for (int i = 1; i <= m; ++i) {
        if (!isMain[i]) continue;
        vector<pair<int, int>> opt;
        opt.push_back({w[i], val[i]});
        int k = (int)att[i].size();
        if (k >= 1) {
            int a = att[i][0];
            opt.push_back({w[i] + w[a], val[i] + val[a]});
        }
        if (k >= 2) {
            int a = att[i][0], b = att[i][1];
            opt.push_back({w[i] + w[b], val[i] + val[b]});
            opt.push_back({w[i] + w[a] + w[b], val[i] + val[a] + val[b]});
        }
        for (int j = n; j >= 0; --j)
            for (auto [cw, cv] : opt)
                if (j >= cw) dp[j] = max(dp[j], dp[j - cw] + cv);
    }
    cout << dp[n] * 10 << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度 <code>O(m · (n / 10))</code>，空间 <code>O(n / 10)</code>；输入均除以 10 后加速 10 倍，最终 <code>dp[n] * 10</code> 还原精确答案。"
      )])],
    [P(
        "竞赛用法：遇到「主件带极少量附件」先打包转分组背包；特别小心两件事：一是附件可能比主件先输入，必须全部读入后再打包；二是本题价值是「价格 × 重要度」而非重要度本身。"
    )],
    cover="覆盖：洛谷 P1064 / 有依赖背包落地",
    tags=["模型：有依赖打包转分组", "O(mn)", "坑：附件先于主件输入"],
    think=[
        ("如果题目把每个主件的附件上限从 2 个放宽到 15 个，继续把 2^15 种组合全部打包成分组背包会怎样，应该怎么改？",
         "结论：2^15 = 32768 会导致分组背包内层暴增至 TLE，必须改成「组内先跑一次 0/1 背包」再合并到全局 dp。理由：只把当前主件的附件当成普通 0/1 背包在临时数组 f[0..W-w_main] 上跑完（复杂度仅 O(kW)），再强制加上主件用 dp[j] = max(dp[j], f[j - w_main] + v_main) 合并，即可把指数 2^k 压成线性 k，这正是泛化物品与树上背包的思想。常见错路：机械套用子集枚举导致时间爆炸。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（多重背包单调队列未备份 pre）：</b>直接原地读写 <code>dp</code> 会把同一层新算出的结果当作前驱，导致物品被无限次重复选取。",
    "<b>错 2（分组背包循环顺序颠倒）：</b>把「枚举组内物品」写在「容量倒序」外面会让同组物品被同时选多件，违背互斥约束。",
    "<b>错 3（有依赖背包假设主件一定先输入）：</b>一边读入一边打包会漏掉先出现的附件；应先把所有主附件关系存进数组，读完再统一打包。",
    "<b>错 4（单调队列先更新 dp 再入队）：</b>若在当前 <code>k</code> 入队前就取队头更新 <code>dp[r + k*w]</code>，队列为空或未包含 <code>p = k</code>（选 0 件）会导致答案漏掉不选该物品的情况。",
]))

SEC.append(REPRO(
    "关掉页面独立默写多重背包单调队列优化（P1776），并用二进制拆分写法生成 500 组随机数据（含 w = 0、c = 1、c * w > W）对拍验证完全一致。",
    "刻意把分组背包 P1757 的二、三层循环调换位置，构造一个 2 件同组物品的最小反例观察错解如何多选。",
))

M = MATH("数学补给：三种背包模型复杂度与队列均摊证明", [
    P(
        "<b>1. 单调队列均摊 O(nW) 严格计数：</b>处理第 <code>i</code> 种物品（重 <code>w</code>）时，余数 <code>r ∈ [0, w - 1]</code> 对应的链长度分别为 "
        "<code>⌊(W - r) / w⌋ + 1</code>，所有链长度之和恰好等于 <code>W + 1</code>。"
        "每个节点入队至多 1 次、从队头或队尾出队至多 1 次，单层总队列操作严格不超过 <code>3(W + 1)</code> 次，故总复杂度为严格 <code>O(nW)</code>。"
    ),
    P(
        "<b>2. 混合背包与二进制拆分边界：</b>当 <code>n = 10⁴, W = 1000</code>（如挑战 2 樱花）时，单调队列 <code>nW = 10⁷</code> 约需 30ms；"
        "若物品为 0/1（<code>p = 1</code>）直接倒序 <code>O(W)</code>，完全背包（<code>p = 0</code>）直接正序 <code>O(W)</code>，多重背包按单调队列或二进制拆分，可按物品类型动态分流以压低常数。"
    ),
])

CHECK = [
    "能推导多重背包的同余拆链与偏移量剥离，不看页面写出无 bug 的单调队列优化代码。",
    "能解释分组背包「外组、中容倒序、内组内物品」为何缺一不可，并识别题面中的隐式互斥分组。",
    "能把小附件依赖打包成分组背包，并说清附件较多时如何用临时 0/1 背包替代子集枚举。",
]

CH1 = CH(
    "[BJOI2019] 排兵布阵", "P5322", "提高+/省选-", "https://www.luogu.com.cn/problem/P5322",
    [P(
        "共有 <code>s ≤ 100</code> 名对手、<code>n ≤ 100</code> 座城堡，你共有 <code>m ≤ 20000</code> 名士兵。"
        "已知第 <code>k</code> 名对手在第 <code>i</code> 座城堡的派兵数 <code>a<sub>k, i</sub></code>；"
        "若你在城堡 <code>i</code> 派兵严格大于对手的 2 倍（即 <code>≥ 2a<sub>k, i</sub> + 1</code>），即可击败该对手并获得 <code>i</code> 分。求最大总得分。"
    )],
    sample="输入：\n1 3 10\n2 2 6\n\n输出：\n3",
    hint=[
        "对于同一座城堡 i，如果你决定了要击败 k 名对手，最优派兵数一定恰好等于哪一个值？",
        "把第 i 座城堡所有对手的派兵数从小到大排序后，只要派兵 2*a[i][k] + 1，就必然同时击败前 k 名对手，净赚 k * i 分。",
        "每座城堡最终只能选一个出兵档位（0 档或第 1..s 档），这正是标准的分组背包！",
    ],
    idea=[
        "对每座城堡 <code>i ∈ [1, n]</code>，将 <code>s</code> 名对手的派兵数升序排序得 <code>a[i][1..s]</code>。",
        "在城堡 <code>i</code> 中，选择击败前 <code>k</code> 名对手的最小代价为 <code>cost = 2 · a[i][k] + 1</code>，收益为 <code>k · i</code>；这 <code>s</code> 个档位互相排斥，构成第 <code>i</code> 组。",
        "直接套用分组背包（外层城堡 <code>1..n</code>，中层兵力 <code>m..0</code> 倒序，内层档位 <code>1..s</code>），总复杂度 <code>O(n · m · s)</code>，实测约 <code>2 × 10⁸</code> 极简运算，加 <code>cost &gt; j</code> 剪枝（因为已排序直接 <code>break</code>）极速通过。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int s, n, m;
    cin >> s >> n >> m;
    vector<vector<int>> a(n + 1, vector<int>(s));
    for (int k = 0; k < s; ++k)
        for (int i = 1; i <= n; ++i)
            cin >> a[i][k];

    vector<int> dp(m + 1, 0);
    for (int i = 1; i <= n; ++i) {
        sort(a[i].begin(), a[i].end());
        for (int j = m; j >= 0; --j) {
            for (int k = 0; k < s; ++k) {
                int cost = a[i][k] * 2 + 1;
                if (cost > j) break;
                dp[j] = max(dp[j], dp[j - cost] + (k + 1) * i);
            }
        }
    }
    cout << dp[m] << '\n';
    return 0;
}''',
    explain=[
        ("sort(a[i].begin(), a[i].end())", "按对手派兵升序排好后，档位代价单调不减，既确定了前 k 人的门槛又能提前 break。"),
        ("int cost = a[i][k] * 2 + 1", "题面要求严格大于两倍，故最小所需兵力为 2*a + 1。"),
        ("if (cost > j) break", "因为已排序，后续 k 更大 cost 只会更大，直接 break 大幅降低常数。"),
    ],
    pitfalls=[
        "读入矩阵时行列搞反：输入共 s 行、每行 n 个数，表示第 k 个玩家在各城堡的兵力。",
        "忘记严格大于两倍的 +1，写成 a[i][k] * 2 导致全错。",
    ],
)

CH2 = CH(
    "樱花", "P1833", "普及+/提高", "https://www.luogu.com.cn/problem/P1833",
    [P(
        "给出起始时刻 <code>T<sub>s</sub></code> 与结束时刻 <code>T<sub>e</sub></code>（格式 <code>HH:MM</code>，总时长 <code>T ≤ 1000</code> 分钟）及 <code>n ≤ 10⁴</code> 棵樱花树。"
        "第 <code>i</code> 棵树耗时 <code>t<sub>i</sub></code>、美学值 <code>c<sub>i</sub></code>、最多观赏 <code>p<sub>i</sub></code> 次（<code>p<sub>i</sub> = 0</code> 表示无限次），求总耗时不超过 <code>T</code> 时的最大美学值总和。"
    )],
    sample="输入：\n6:50 7:00 3\n2 1 0\n3 3 1\n4 5 4\n\n输出：\n11",
    hint=[
        "先把 HH:MM 格式的两个时间换算成分钟差 T = (h2 * 60 + m2) - (h1 * 60 + m1)。",
        "三种物品共处同一背包：p == 0 是完全背包（正序），p == 1 是 0/1 背包（倒序），p > 1 是多重背包（单调队列或二进制拆分）。",
        "注意 t_i == 0 且 p_i > 0 的边界无需陷入除零（虽然本题一般 t_i >= 1，但加上防御更稳健）。",
    ],
    idea=[
        "解析时间字符串得到背包总容量 <code>T</code>。",
        "逐棵树分三类转移：<code>p == 0</code> 或 <code>p · t ≥ T</code> 直接走完全背包正序 <code>O(T)</code>；<code>p == 1</code> 走 0/1 背包倒序 <code>O(T)</code>；其余多重背包走单调队列优化 <code>O(T)</code>。",
        "整体严格线性复杂度 <code>O(nT)</code>（至多 <code>10⁷</code> 运算），轻松跑进 50ms 内。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int dp[1005], pre[1005], q[1005], qv[1005];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int h1, m1, h2, m2, n;
    char ch;
    cin >> h1 >> ch >> m1 >> h2 >> ch >> m2 >> n;
    int T = (h2 * 60 + m2) - (h1 * 60 + m1);

    for (int i = 0; i < n; ++i) {
        int t, c, p;
        cin >> t >> c >> p;
        if (t == 0) continue;
        if (p == 0 || 1LL * p * t >= T) {
            for (int j = t; j <= T; ++j)
                dp[j] = max(dp[j], dp[j - t] + c);
        } else if (p == 1) {
            for (int j = T; j >= t; --j)
                dp[j] = max(dp[j], dp[j - t] + c);
        } else {
            memcpy(pre, dp, sizeof(int) * (T + 1));
            for (int r = 0; r < t; ++r) {
                int hh = 0, tt = -1;
                for (int k = 0; r + k * t <= T; ++k) {
                    int val = pre[r + k * t] - k * c;
                    while (hh <= tt && q[hh] < k - p) ++hh;
                    while (hh <= tt && qv[tt] <= val) --tt;
                    q[++tt] = k;
                    qv[tt] = val;
                    dp[r + k * t] = qv[hh] + k * c;
                }
            }
        }
    }
    cout << dp[T] << '\n';
    return 0;
}''',
    explain=[
        ("cin >> h1 >> ch >> m1", "用字符变量 ch 吃掉冒号 ':'，兼容 1 位或 2 位小时格式（如 6:50 与 12:05）。"),
        ("if (p == 0 || 1LL * p * t >= T)", "把无限次和「次数够装满整个背包」统一归入完全背包正序转移，减少常数。"),
        ("else 单调队列", "真正受限的多重物品走 O(T) 单调队列，整题严格 O(nT)。"),
    ],
    pitfalls=[
        "解析时间时写死两字符切片（如 substr(0,2)）导致 6:50 读入崩溃；用 >> h >> ch >> m 最安全。",
        "判断 p * t >= T 时未转 long long 导致大 p 溢出成负数。",
    ],
)

LESSONS = [LESSON(
    121, "背包进阶：多重背包单调队列优化、分组与有依赖背包",
    "掌握多重背包 O(nW) 单调队列优化、分组背包互斥循环铁律与有依赖背包的打包化归，贯通混合背包综合建模。",
    75, ["多重背包", "单调队列优化", "分组背包", "有依赖背包"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 背包 DP", "《背包九讲》多重背包 / 分组背包 / 有依赖的背包"],
)]
