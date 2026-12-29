# -*- coding: utf-8 -*-
"""第 126 节 · 轮廓线 DP"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("普通的棋盘状压 DP 以「整行」为单位转移，每次需要枚举上一行与当前行的状态对，时间复杂度高达 <code>O(n &middot; 4ᵐ)</code>，在 <code>m = 12</code> 时就会超时。<b>轮廓线 DP</b>把转移粒度从「一行」细化到「单个格子」，只维护已决策区与未决策区交界处的 <code>m</code> 个格子状态，让单格转移降为 <code>O(1)</code>，总时间骤降至 <code>O(nm &middot; 2ᵐ)</code>。"))
SEC.append(Q("轮廓线 DP 的本质是「以空间换转移分支」：把整行一次决定 m 格的指数级枚举，拆成 m 次只决定 1 格的 O(1) 转移。"))

# ================================================================ 主题 1：锯齿轮廓线与骨牌铺砖
SEC.append(INTRO(
    "锯齿轮廓线与逐格转移：从整行 O(4ᵐ) 到逐格 O(m·2ᵐ)",
    what=[P("按从上到下、从左到右的顺序逐格决策 <code>n &times; m</code> 棋盘。当正准备处理格子 <code>(i, j)</code> 时，已处理区与未处理区的分界线呈一道锯齿折线，称为<b>轮廓线</b>。它恰好紧贴着 <code>m</code> 个格子：第 <code>i</code> 行的 <code>0 ~ j-1</code> 列（当前格左侧已填好的部分）与第 <code>i-1</code> 行的 <code>j ~ m-1</code> 列（当前格正上方及右侧尚未被本行覆盖的部分）。用一个 <code>m</code> 位二进制整数 <code>mask</code> 记录这 <code>m</code> 个格子的状态即可完整刻画过去对未来的全部影响。")],
    can=[L(["<b>骨牌/瓷砖覆盖计数</b>（如 <code>1 &times; 2</code> 骨牌铺满 <code>h &times; w</code> 棋盘）：单格至多 3 种转移，时间 <code>O(hw &middot; 2<sup>min(h,w)</sup>)</code>，空间 <code>O(2<sup>min(h,w)</sup>)</code>；",
            "<b>网格相邻约束选点</b>（如互不相邻独立集）：直接读取轮廓线上的「上格」与「左格」两位，<code>O(1)</code> 判断冲突；",
            "<b>适用边界</b>：要求较小一维满足 <code>m &le; 15~20</code>（二进制状态）；若涉及连通性/单一回路约束，则需升级到下一节的插头 DP。"])],
    frame=[C(r'''// 轮廓线 DP 逐格滚动最小骨架（0-based 行 i ∈ [0, n), 列 j ∈ [0, m)）
int full = 1 << m;
vector<long long> cur(full, 0), nxt(full, 0);
cur[init_mask] = 1;
for (int i = 0; i < n; ++i) {
    for (int j = 0; j < m; ++j) {
        fill(nxt.begin(), nxt.end(), 0);
        for (int s = 0; s < full; ++s) {
            if (!cur[s]) continue;
            int up = (s >> j) & 1;                 // 格 (i-1, j) 状态
            int left = j ? ((s >> (j - 1)) & 1) : 1; // 格 (i, j-1) 状态
            // 根据 up / left 决定格 (i, j) 的放法，更新 s 的第 j 位（及第 j-1 位）
        }
        swap(cur, nxt);
    }
}''', "轮廓线逐格转移最小框架"),
           T(["位运算表达", "对应轮廓线位置", "含义与注意事项"], [
               ["(s >> j) & 1", "正上方格 (i-1, j)", "推进到 (i, j) 后，第 j 位将被 (i, j) 的新状态覆盖"],
               ["(s >> (j - 1)) & 1", "左侧格 (i, j-1)", "仅当 j > 0 时有效；j = 0 时没有左格，不可横放"],
               ["s ^ (1 << j)", "翻转第 j 位", "在 0 与 1 之间原地切换当前格状态，时间 O(1)"],
           ]),
           DIAG("matrix", cap="3×4 棋盘处理到 (1, 2) 时的 4 位锯齿轮廓线（高亮格构成当前 mask）",
                head_row=["列 0", "列 1", "列 2", "列 3"],
                head_col=["行 0", "行 1", "行 2"],
                rows=[["已决", "已决", "bit2 (上)", "bit3 (右上)"],
                      ["bit0 (已)", "bit1 (左)", "当前(1,2)", "未决"],
                      ["未决", "未决", "未决", "未决"]],
                hl=[(1, 0), (1, 1), (0, 2), (0, 3)],
                note="处理完 (1, 2) 后，轮廓线在第 2 列向下推进一格，bit2 由 (0, 2) 替换为 (1, 2)")],
    cover="覆盖：轮廓线定义 / 位运算表 / 锯齿掩码图解",
    think=[
        ("轮廓线处理完一行的最后一列 (i, m-1) 换行到 (i+1, 0) 时，二进制掩码 mask 需要整体移位吗？",
         "结论：基础 0/1 轮廓线（只记录格子占用状态）不需要移位，mask 的第 k 位始终严格对应第 k 列最靠下的已决策格。理由：刚处理完 (i, m-1) 时，第 i 行的 0 到 m-1 列都已决策完毕，轮廓线变成一条水平直线，第 k 位恰好存着 (i, k) 的状态，它正好就是下一行处理 (i+1, 0) 时所有正上方格子的状态。常见错路：把插头 DP 中针对 m+1 条边的换行左移套用到 m 格轮廓线上，导致列号错位。"),
    ],
))

SEC.append(DERIVE(
    "骨牌铺砖的三分支逐格转移：为何每格只需 O(1)",
    [P("问题：用 <code>1 &times; 2</code> 骨牌不重不漏铺满 <code>h &times; w</code> 棋盘，求方案数。整行状压每次需枚举两行兼容状态对，最坏 <code>O(h &middot; 4^w)</code>。改为逐格扫描后，如何保证不漏不重？")],
    [("① 明确定义每一位的 0/1 语义",
      [P("规定轮廓线上第 <code>k</code> 位为 <code>1</code> 表示该格已被骨牌覆盖，为 <code>0</code> 表示暂时留空（必须由其正下方紧邻的一格竖放骨牌来补齐）。初始在第 <code>0</code> 行之前，假想第 <code>-1</code> 行全被墙封死，因此初值为 <code>cur[(1 &lt;&lt; w) - 1] = 1</code>。")],
      [P("验证：若初值全 1，处理第 <code>0</code> 行任意格时正上方均为 <code>1</code>，自然禁止向棋盘外竖放，无需额外特判 <code>i == 0</code>。")]),
     ("② 格 (i, j) 的三种互斥决策",
      [P("扫描到 <code>(i, j)</code> 时，检查正上方 <code>up = (s &gt;&gt; j) &amp; 1</code> 与左侧 <code>left = (s &gt;&gt; (j - 1)) &amp; 1</code>："),
       L(["<b>竖放（覆盖 <code>(i-1, j)</code> 与 <code>(i, j)</code>）</b>：仅当 <code>up == 0</code> 时合法且<b>必须执行</b>（否则 <code>(i-1, j)</code> 永无机会被覆盖），新状态把第 <code>j</code> 位置 <code>1</code>，即 <code>s | (1 &lt;&lt; j)</code>；",
          "<b>留空（等下一行竖放补齐）</b>：仅当 <code>up == 1</code> 时合法，新状态把第 <code>j</code> 位清 <code>0</code>，即 <code>s ^ (1 &lt;&lt; j)</code>；",
          "<b>横放（覆盖 <code>(i, j-1)</code> 与 <code>(i, j)</code>）</b>：仅当 <code>up == 1</code> 且 <code>j &gt; 0</code> 且 <code>left == 0</code> 时合法，新状态第 <code>j</code> 位保持 <code>1</code>，同时把第 <code>j-1</code> 位置 <code>1</code>，即 <code>s | (1 &lt;&lt; (j - 1))</code>。"])],
      [P("验证：手算 <code>2 &times; 2</code>（全 1 为 <code>11₂ = 3</code>）：(0,0) 只可留空得 <code>10₂</code>；(0,1) 可留空得 <code>00₂</code> 或横放得 <code>11₂</code>；第 1 行结束时，<code>00₂</code> 竖竖变 <code>11₂</code>，<code>11₂</code> 先留空再横放也变 <code>11₂</code>，共 <code>2</code> 种，完全正确。")]),
     ("③ 复杂度跃迁与行列交换",
      [P("每个状态在单格内最多产生 2 个后继（<code>up == 0</code> 时 1 个，<code>up == 1</code> 时至多留空与横放 2 个），总操作量严格 <code>O(hw &middot; 2^w)</code>。若 <code>w &gt; h</code>，直接 <code>swap(h, w)</code> 使列数最小化，将指数压到 <code>2<sup>min(h, w)</sup></code>。")],
      [P("验证：当 <code>h = w = 11</code> 时，整行枚举最坏 <code>11 &times; 4¹¹ &approx; 4.6 &times; 10⁷</code>，而轮廓线仅需 <code>121 &times; 2¹¹ &approx; 2.5 &times; 10⁵</code>，提速近 200 倍。")])],
    [P("结论：用二进制 <code>0/1</code> 记录轮廓线上每格是否已被覆盖，逐格执行「上空必竖放、上满可留空、上满左空可横放」三分支，即可在 <code>O(hw &middot; 2<sup>min(h,w)</sup>)</code> 内完成骨牌铺砖计数。")],
    cover="覆盖：骨牌铺砖三分支状态定义与复杂度证明",
    think=[
        ("在骨牌铺砖中，当 up == 0 且 left == 0 时，能不能先在 (i, j-1) 和 (i, j) 横放一块骨牌？",
         "结论：绝对不能。理由：一旦处理完格子 (i, j)，轮廓线就会向下推进，格子 (i-1, j) 将永远脱离轮廓线再也无法被任何后续骨牌触及。若 up == 0（即 (i-1, j) 尚未覆盖）却选择横放，会在棋盘中永久留下一个无法填补的空洞。因此 up == 0 时竖放是唯一合法且强制的转移。常见错路：把横放条件只写成 j > 0 && left == 0 而漏掉 up == 1，导致统计大量非法方案。"),
    ],
))

SEC.append(WALK(
    "轮廓线 DP 经典落地：蒙德里安的梦想（骨牌铺砖）",
    [P('例题 · Mondriaan\'s Dream · <a href="https://www.luogu.com.cn/problem/P10975" target="_blank" rel="noopener">洛谷 P10975</a> <span class="badge diff">提高+</span> —— 多组数据，每组给定 <code>h, w</code>（<code>1 &le; h, w &le; 11</code>，以 <code>0 0</code> 结束），求用 <code>1 &times; 2</code> 骨牌铺满 <code>h &times; w</code> 矩形的方案数。')],
    [("① 逐格三分支转移与流程图",
      [C(r'''for (int i = 0; i < h; ++i) {
    for (int j = 0; j < w; ++j) {
        fill(nxt.begin(), nxt.end(), 0);
        for (int s = 0; s < full; ++s) {
            long long val = cur[s];
            if (!val) continue;
            if (!((s >> j) & 1)) {
                // 上方为空：必须竖放覆盖 (i-1, j) 与 (i, j)
                nxt[s | (1 << j)] += val;
            } else {
                // 上方已满：决策 1 —— 留空等待下一行竖放
                nxt[s ^ (1 << j)] += val;
                // 上方已满且左格为空：决策 2 —— 横放覆盖 (i, j-1) 与 (i, j)
                if (j > 0 && !((s >> (j - 1)) & 1)) {
                    nxt[s | (1 << (j - 1))] += val;
                }
            }
        }
        cur.swap(nxt);
    }
}''', "逐格三分支核心代码"),
       DIAG("flow", cap="轮廓线 DP 骨牌铺砖单格 (i, j) 转移逻辑", items=[
           "取出当前状态 s 与方案数 val = cur[s]（为 0 跳过）",
           {"q": "正上方 up = (s >> j) & 1 为 0？", "yes": "强制竖放：nxt[s | (1 << j)] += val", "no": "进入上方已满分支"},
           {"c": "nxt[s ^ (1 << j)] += val;", "t": "分支 A：留空当前格，第 j 位清 0"},
           {"q": "j > 0 且左侧 (s >> (j-1)) & 1 == 0？", "yes": "分支 B 横放：nxt[s | (1 << (j-1))] += val", "no": "结束本状态转移"},
       ])],
      [P("通过 <code>if (!val) continue;</code> 跳过所有不可达状态，并用 <code>cur.swap(nxt)</code> 在 <code>O(1)</code> 内完成滚动数组交换，不发生内存拷贝。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int h, w;
    while (cin >> h >> w && (h || w)) {
        if ((h * w) & 1) {
            cout << 0 << "\n";
            continue;
        }
        if (w > h) swap(h, w);
        int full = 1 << w;
        vector<long long> cur(full, 0), nxt(full, 0);
        cur[full - 1] = 1;
        for (int i = 0; i < h; ++i) {
            for (int j = 0; j < w; ++j) {
                fill(nxt.begin(), nxt.end(), 0);
                for (int s = 0; s < full; ++s) {
                    long long val = cur[s];
                    if (!val) continue;
                    if (!((s >> j) & 1)) {
                        nxt[s | (1 << j)] += val;
                    } else {
                        nxt[s ^ (1 << j)] += val;
                        if (j > 0 && !((s >> (j - 1)) & 1)) {
                            nxt[s | (1 << (j - 1))] += val;
                        }
                    }
                }
                cur.swap(nxt);
            }
        }
        cout << cur[full - 1] << "\n";
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("全部格子处理完毕后，最后一行不允许有留空待补的格子，因此答案唯一落在全 <code>1</code> 状态 <code>cur[full - 1]</code>。当 <code>h = w = 11</code> 时面积为奇数直接输出 <code>0</code>；当 <code>h = 10, w = 11</code> 时方案数超 <code>int</code> 上限，必须用 <code>long long</code>。")])],
    [P("竞赛用法：凡是小宽度棋盘铺砖、覆盖计数题，第一时间套用轮廓线逐格滚动模板；先 <code>if (w &gt; h) swap(h, w)</code>，初态与终态均取 <code>full - 1</code>，复杂度 <code>O(hw &middot; 2<sup>min(h,w)</sup>)</code>。")],
    cover="覆盖：洛谷 P10975 / 骨牌铺砖轮廓线 DP",
    tags=["模型：轮廓线铺砖", "O(hw·2^w)", "坑：奇面积特判与 long long"],
    think=[
        ("如果把最终输出误写成把 cur[0..full-1] 全部求和，会多算出什么？",
         "结论：会多算出所有「最后一行仍有空格伸出棋盘底部」的非法方案。理由：第 k 位为 0 代表最后一行第 k 格尚未被覆盖，还在等待第 h 行（已越界不存在）竖放一块骨牌来补齐。只有全 1 状态 full - 1 才保证最后一行全部严格封口。常见错路：把独立集计数（所有终态求和）和铺砖覆盖（只取全 1 终态）的统计方式混用。"),
    ],
))

# ================================================================ 主题 2：网格独立集轮廓线压缩
SEC.append(INTRO(
    "网格独立集与相邻约束：把 0/1 轮廓线迁移到选点问题",
    what=[P("在网格选点/放棋子问题中（如相邻两格不能同时选），整行状压通常需要先预处理合法行再两两比对，复杂度 <code>O(n &middot; S²)</code>。改用<b>0/1 轮廓线 DP</b>后，<code>mask</code> 第 <code>k</code> 位仅表示「轮廓线上第 <code>k</code> 列的格子有没有被选中」，决策格 <code>(i, j)</code> 只需看正上方 <code>(i-1, j)</code> 和正左侧 <code>(i, j-1)</code> 是否为 <code>1</code>。")],
    can=[L(["<b>四连通相邻互斥计数 / 最值</b>：每格至多 2 个分支（选 / 不选），直接达到 <code>O(nm &middot; 2^m)</code>，无需任何行内预处理；",
            "<b>带全局选点数限制 k</b>：只需多加一维 <code>dp[s][cnt]</code> 即可扩展到类似「放 k 个互不攻击棋子」的模型；",
            "<b>与铺砖模型的差异</b>：选点问题没有「必须覆盖完」的约束，因此初态是 <code>cur[0] = 1</code>（第 -1 行全未选），终态是<b>所有 <code>s</code> 的方案数之和</b>。"])],
    frame=[C(r'''// 网格独立集轮廓线转移核心（a[i][j] == 1 表示允许选）
// 不选 (i, j)：无论原第 j 位是 0 还是 1，新第 j 位一律清 0
nxt[s & ~(1 << j)] = (nxt[s & ~(1 << j)] + val) % MOD;
// 选 (i, j)：要求格可用，且上格为 0，且（若 j > 0）左格为 0
bool up = (s >> j) & 1;
bool left = (j > 0) && ((s >> (j - 1)) & 1);
if (a[i][j] == 1 && !up && !left) {
    nxt[s | (1 << j)] = (nxt[s | (1 << j)] + val) % MOD;
}''', "独立集轮廓线核心转移"),
           DIAG("steps", cap="网格独立集单格 (i, j) 轮廓线转移四步", items=[
               "读入 cur[s]", "清零第 j 位执行「不选」", "检肥沃且上/左均为 0", "置位第 j 位执行「选」"
           ])],
    cover="覆盖：网格独立集轮廓线模型 / 与铺砖模型区别",
))

SEC.append(WALK(
    "用法 · 网格独立集轮廓线压缩：洛谷 P1879 Corn Fields",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1879" target="_blank" rel="noopener">洛谷 P1879 [USACO06NOV] Corn Fields G</a> <span class="badge diff">提高</span> —— <code>M &times; N</code>（<code>1 &le; M, N &le; 12</code>）网格，<code>1</code> 表示肥沃可种草、<code>0</code> 表示贫瘠不可种，任意两块种草格不能有公共边，求方案数对 <code>10⁸</code> 取模（全不种也算 1 种）。')],
    [("① 单格清零与置位转移",
      [C(r'''int up = (s >> j) & 1;
int left = (j > 0) ? ((s >> (j - 1)) & 1) : 0;
// 1. 不选当前格：把第 j 位置 0
int ns0 = s & ~(1 << j);
nxt[ns0] += val;
if (nxt[ns0] >= MOD) nxt[ns0] -= MOD;
// 2. 选当前格：肥沃且上、左都未选
if (grid[i][j] && !up && !left) {
    int ns1 = s | (1 << j);
    nxt[ns1] += val;
    if (nxt[ns1] >= MOD) nxt[ns1] -= MOD;
}''', "独立集单格转移")],
      [P("当 <code>j == 0</code> 时当前格位于行首，左侧没有格子，因此 <code>left</code> 必须强制为 <code>0</code>，绝不能误读上一行最后一列 <code>(i-1, n-1)</code> 的状态。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 100000000;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m, n;
    if (!(cin >> m >> n)) return 0;
    vector<vector<int>> grid(m, vector<int>(n));
    for (int i = 0; i < m; ++i)
        for (int j = 0; j < n; ++j)
            cin >> grid[i][j];

    int full = 1 << n;
    vector<int> cur(full, 0), nxt(full, 0);
    cur[0] = 1;
    for (int i = 0; i < m; ++i) {
        for (int j = 0; j < n; ++j) {
            fill(nxt.begin(), nxt.end(), 0);
            for (int s = 0; s < full; ++s) {
                int val = cur[s];
                if (!val) continue;
                int up = (s >> j) & 1;
                int left = (j > 0) ? ((s >> (j - 1)) & 1) : 0;
                int ns0 = s & ~(1 << j);
                nxt[ns0] += val;
                if (nxt[ns0] >= MOD) nxt[ns0] -= MOD;
                if (grid[i][j] && !up && !left) {
                    int ns1 = s | (1 << j);
                    nxt[ns1] += val;
                    if (nxt[ns1] >= MOD) nxt[ns1] -= MOD;
                }
            }
            cur.swap(nxt);
        }
    }
    int ans = 0;
    for (int s = 0; s < full; ++s) {
        ans += cur[s];
        if (ans >= MOD) ans -= MOD;
    }
    cout << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("总状态转移次数仅 <code>12 &times; 12 &times; 4096 &approx; 5.9 &times; 10⁵</code>，且加减取模无需耗时除法，运行时间仅数毫秒。")])],
    [P("竞赛用法：四连通独立集计数或最大权独立集均可直接用 0/1 轮廓线在 <code>O(mn &middot; 2^n)</code> 内解决，代码比整行状压更短且常数极优。")],
    cover="覆盖：轮廓线独立集 / 洛谷 P1879",
    tags=["模型：轮廓线独立集", "O(mn·2^n)", "坑：j=0 行首左格特判"],
    think=[
        ("在八连通互斥（如国王互不侵犯，对角线也不能相邻）里，只记录 m 位锯齿轮廓线还够用吗？为什么？",
         "结论：不够，还必须额外记录「左上角格 (i-1, j-1)」这 1 位的状态。理由：处理完 (i, j-1) 时，轮廓线第 j-1 位已经从 (i-1, j-1) 更新成了 (i, j-1)，导致 (i-1, j-1) 的信息被覆盖丢失；而在八连通里，格 (i, j) 恰恰需要检查左上角 (i-1, j-1) 和右上角 (i-1, j+1)。因此八连通轮廓线需要 m+1 位掩码（多 1 位暂存刚被覆盖的左上角）。常见错路：直接照搬四连通的 m 位掩码，导致对角线冲突漏判。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（行首 j = 0 漏判左边界）：</b>当 <code>j == 0</code> 时，表达式 <code>s &gt;&gt; (j - 1)</code> 会触发负数右移未定义行为（UB）或错误检查；凡涉及左格必须先判断 <code>j &gt; 0</code>。",
    "<b>错 2（滚动数组每格忘清零）：</b><code>nxt</code> 在每个 <code>(i, j)</code> 内层循环开始前必须 <code>fill</code> 清零，否则上一格残留的状态值会持续污染后续所有转移。",
    "<b>错 3（初态与终态混用）：</b>铺砖覆盖类问题初态和终态都是全 <code>1</code>（<code>full - 1</code>）；独立集选点类问题初态是全 <code>0</code>，终态是全部状态求和。",
    "<b>错 4（忘交换较大维度）：</b>若题目给 <code>h = 3, w = 20</code>，不交换直接做 <code>2^20</code> 会 TLE/MLE；在对称问题中务必保证较小维做列数 <code>w</code>。",
]))

SEC.append(REPRO(
    "独立默写 P10975 骨牌铺砖与 P1879 轮廓线独立集，并手算 <code>3 &times; 4</code> 骨牌铺砖（答案 11）与 <code>2 &times; 3</code> 全肥沃网格独立集（答案 18）验证程序输出。",
    "把 P1879 改成「选出若干不相邻肥沃格子，使选中格子点权之和最大」，尝试在不查笔记的情况下把 <code>+=</code> 改为 <code>max</code> 并设不可达状态为 <code>-INF</code>。",
))

M = MATH("数学补给：轮廓线复杂度优势与阶梯轮廓线状态数", [
    P("<b>复杂度跃迁：</b>整行状压 DP 每行需枚举上一行与本行全部兼容状态对，时间 <code>O(n &middot; 4ᵐ)</code>（即便只枚举无相邻 1 的 Fibonacci 状态，也有 <code>O(n &middot; &phi;<sup>2m</sup>) &approx; O(n &middot; 2.618ᵐ)</code>）。轮廓线 DP 把行内 <code>m</code> 步拆开，单格仅 <code>O(1)</code>，总时间为 <code>O(nm &middot; 2ᵐ)</code>。当 <code>m = 15</code> 时，<code>4¹⁵ &approx; 10⁹</code> 彻底不可做，而 <code>15 &times; 2¹⁵ &approx; 4.9 &times; 10⁵</code> 轻松通过。"),
    P("<b>空间估算与阶梯轮廓线：</b>常规 0/1 轮廓线只需两个长度为 <code>2ᵐ</code> 的滚动数组，<code>m = 16</code> 时 <code>long long</code> 仅占 <code>2 &times; 65536 &times; 8 B = 1 MB</code>。在挑战 2（一双木棋）中，已落子区域永远呈单调阶梯状，其右下边界是从左下到右上长度为 <code>n + m</code> 的 01 折线，合法轮廓线总数恰好是组合数 <code>C(n + m, n)</code>，<code>n = m = 10</code> 时仅 <code>C(20, 10) = 184756</code> 个状态。"),
])

CHECK = [
    "能画出处理到格 (i, j) 时的锯齿轮廓线，并准确说出第 j 位与第 j-1 位分别代表哪个格子。",
    "能不看代码写出骨牌铺砖三分支与独立集两分支的位运算转移，且不犯 j=0 越界与终态混用错误。",
    "能理解阶梯轮廓线如何把二维落子局面压缩为长度为 n+m 的 01 路径，并结合记忆化搜索求解博弈 DP。",
]

CH1 = CH(
    "[NOI2001] 炮兵阵地", "P2704", "提高+", "https://www.luogu.com.cn/problem/P2704",
    [P("在 <code>N &times; M</code>（<code>N &le; 100, M &le; 10</code>）网格中，<code>P</code> 为平原可部署炮兵、<code>H</code> 为山地不可部署。每门炮的攻击范围为上下左右各两格，求互不攻击前提下最多可部署多少门炮兵。")],
    sample="输入：\n5 4\nPHPP\nPPHH\nPPPP\nPHPP\nPHHP\n\n输出：\n6",
    hint=["每门炮会管到上方两行，因此行间状态需同时记住「上一行」和「上两行」；可以先预筛行内合法状态（M=10 时最多只有 60 个，比 2^10 小得多！）。",
          "用滚动数组 dp[i & 1][cur_idx][pre_idx] 存前 i 行的最大炮数，三层枚举合法状态索引即可轻松通过。"],
    idea=["由于炮兵左右两格内不能有另一门炮，单行掩码 s 合法当且仅当 (s & (s << 1)) == 0 且 (s & (s << 2)) == 0。M <= 10 时合法状态数 K <= 60。",
          "每行状态既依赖上一行也依赖上两行（相当于高度为 2 的双行轮廓），设 dp[i & 1][a][b] 为第 i 行选第 a 个合法状态、第 i-1 行选第 b 个合法状态时的最大总数。",
          "转移时枚举第 i-2 行合法状态 c，检查地形冲突与 a, b, c 两两按位与为 0，时间 O(N · K³) ≈ 100 × 60³ ≈ 2.1×10⁷，空间仅 O(K²)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<int> hill(n, 0);
    for (int i = 0; i < n; ++i) {
        string s;
        cin >> s;
        for (int j = 0; j < m; ++j) {
            if (s[j] == 'H') hill[i] |= (1 << j);
        }
    }

    vector<int> st, cnt;
    for (int s = 0; s < (1 << m); ++s) {
        if ((s & (s << 1)) || (s & (s << 2))) continue;
        st.push_back(s);
        cnt.push_back(__builtin_popcount(s));
    }
    int K = (int)st.size();
    vector<vector<int>> cur(K, vector<int>(K, -1)), nxt(K, vector<int>(K, -1));

    // 第 0 行初始化：假想第 -1 行为状态 0（空行）
    for (int a = 0; a < K; ++a) {
        if (st[a] & hill[0]) continue;
        cur[a][0] = cnt[a];
    }
    for (int i = 1; i < n; ++i) {
        for (int a = 0; a < K; ++a) fill(nxt[a].begin(), nxt[a].end(), -1);
        for (int a = 0; a < K; ++a) {
            if (st[a] & hill[i]) continue;
            for (int b = 0; b < K; ++b) {
                if (st[a] & st[b]) continue;
                int best = -1;
                for (int c = 0; c < K; ++c) {
                    if (cur[b][c] < 0) continue;
                    if (st[a] & st[c]) continue;
                    best = max(best, cur[b][c]);
                }
                if (best >= 0) nxt[a][b] = best + cnt[a];
            }
        }
        cur.swap(nxt);
    }

    int ans = 0;
    for (int a = 0; a < K; ++a)
        for (int b = 0; b < K; ++b)
            ans = max(ans, cur[a][b]);
    cout << ans << "\n";
    return 0;
}''',
    explain=[("if ((s & (s << 1)) || (s & (s << 2))) continue;", "预筛行内合法状态，将 2^10 = 1024 压缩至至多 60 个有效状态。"),
             ("if (st[a] & st[c]) continue;", "双行轮廓约束：当前行 a 必须同时与上一行 b 和上两行 c 均无同列冲突。")],
    pitfalls=["dp 初值不可达状态需设为 -1 而非 0，防止非法地形或非法前驱凭空转移出有效炮兵数。",
              "当 N = 1 时循环不执行，直接从初始化后的 cur[a][0] 中取最大值即可，注意别硬假设 N >= 2。"],
)

CH2 = CH(
    "[九省联考 2018] 一双木棋 chess", "P4363", "省选-", "https://www.luogu.com.cn/problem/P4363",
    [P("在 <code>n &times; m</code>（<code>1 &le; n, m &le; 10</code>）棋盘上，菲菲（先手）和牛牛轮流落子。一个格子能落子当且仅当它上面和左面的所有格子均已落子。菲菲落在 <code>(i, j)</code> 得 <code>A[i][j]</code>，牛牛落在 <code>(i, j)</code> 得 <code>B[i][j]</code>，双方都希望最大化「己方得分减对方得分」，输出最终「菲菲得分 - 牛牛得分」。")],
    sample="输入：\n2 3\n2 7 3\n9 1 2\n3 7 2\n2 3 1\n\n输出：\n2",
    hint=["任何时刻已落子的格子都是每行的一段前缀，且从上到下长度单调不增——它们的右下边界是一条从左下角走到右上角的阶梯轮廓线！",
          "把向右走记为 1、向上走记为 0，轮廓线就是一个含 m 个 1、n 个 0 的二进制数；轮廓线上每出现一对相邻的「先右后上（低位 1、高位 0，即 01 变 10 或按方向 10 变 01）」就对应一个合法的凹角可落子格。"],
    idea=["从棋盘左下角 (n, 0) 走到右上角 (0, m)，沿着已落子区与未落子区的边界共走 n+m 步：向上走（行号减 1）记位 0，向右走（列号加 1）记位 1。",
          "初始全空时，先向上走 n 步再向右走 m 步，对应掩码低 n 位为 0、高 m 位为 1，即 ((1 << m) - 1) << n；终态全满时先向右 m 步再向上 n 步，掩码为 (1 << m) - 1。",
          "沿折线从第 0 步扫描到第 n+m-1 步维护当前坐标 (r, c)：初始 (n, 0)，遇到 0 则 r--，遇到 1 则 c++。若第 k 位是 0 且第 k+1 位是 1（先上后右的凸折角），则说明格子 (r, c) 上方与左侧均已满且自身为空，翻转这两位即可完成落子！",
          "合法状态仅 C(n+m, n) <= 184756 个，按已落子数奇偶性判断当前是先手（取 max 加 A[r][c]）还是后手（取 min 减 B[r][c]），记忆化搜索即可在 O((n+m) · C(n+m, n)) 求解。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int INF = 1e9;
int n, m, A[11][11], B[11][11];
int full_mask;
int memo[1 << 20];
bool vis[1 << 20];

// state: 从左下(n,0)走到右上(0,m)共 n+m 步，第 k 位 0=上(r--), 1=右(c++)
int dfs(int state, int step) {
    if (state == full_mask) return 0;
    if (vis[state]) return memo[state];
    vis[state] = true;
    bool first_player = (step % 2 == 0);
    int res = first_player ? -INF : INF;

    int r = n, c = 0;
    for (int k = 0; k < n + m - 1; ++k) {
        int b0 = (state >> k) & 1;
        int b1 = (state >> (k + 1)) & 1;
        if (b0 == 0) --r;
        else ++c;
        // 先上(b0=0)后右(b1=1)：刚经过折角，可落子于格 (r, c)
        if (b0 == 0 && b1 == 1) {
            int nxt = state ^ (1 << k) ^ (1 << (k + 1));
            int val = dfs(nxt, step + 1);
            if (first_player) res = max(res, val + A[r][c]);
            else res = min(res, val - B[r][c]);
        }
    }
    return memo[state] = res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j)
            cin >> A[i][j];
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j)
            cin >> B[i][j];

    int init_mask = ((1 << m) - 1) << n; // 先 n 个 0(上)，再 m 个 1(右)
    full_mask = (1 << m) - 1;            // 先 m 个 1(右)，再 n 个 0(上)
    cout << dfs(init_mask, 0) << "\n";
    return 0;
}''',
    explain=[("int init_mask = ((1 << m) - 1) << n;", "空棋盘轮廓线沿最左边界向上 n 步（低 n 位为 0）再沿最上边界向右 m 步（高 m 位为 1）。"),
             ("if (b0 == 0 && b1 == 1)", "折线出现「先上后右」的凹角时，恰好对应一个上方与左侧都已被覆盖的可落子格 (r, c)，交换这两位即把边界向右下方推过该格。"),
             ("if (first_player) res = max(...); else res = min(...);", "Minimax 博弈：菲菲最大化差值，牛牛最小化差值。")],
    pitfalls=["注意坐标更新顺序：当 b0 == 0 时 r 先减 1，此时 (r, c) 正是位于该上移段右侧、右移段下方的那个 0-based 格子。",
              "memo 数组开到 1 << 20（约 4 MB 整型），虽然值域 2^20，但实际访问到的状态只有 C(20, 10) = 184756 个，不要用循环遍历整个 2^20。"],
)

LESSONS = [LESSON(
    126, "轮廓线 DP",
    "掌握锯齿轮廓线逐格滚动转移，将棋盘铺砖与网格独立集复杂度从 O(n·4^m) 降至 O(nm·2^m)，并延伸至阶梯轮廓线博弈。",
    80, ["轮廓线 DP", "棋盘铺砖", "逐格转移"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 轮廓线 DP", "《算法竞赛进阶指南》状态压缩 DP"],
)]
