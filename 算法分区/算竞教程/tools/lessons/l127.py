# -*- coding: utf-8 -*-
"""第 127 节 · 插头 DP"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("上一节的轮廓线 DP 记录的是「格子本身被占或未被占」，足以解决铺砖与选点，却无法处理网格上的<b>回路、路径与连通块</b>约束。本节引入<b>插头 DP（基于连通性的状态压缩 DP）</b>：把轮廓线状态从「格子」改为「穿过轮廓线的边（插头）」，先用二进制 0/1 插头完成多回路计数入门，再引入<b>括号表示法 + 手写哈希表</b>彻底解决单一哈密顿回路计数与最值问题。"))
SEC.append(Q("插头 DP 的本质是把平面图上的连通性压缩到轮廓线的 m+1 条边界边上；借助平面路径不相交性质，括号表示法能让连通块合并与闭环判定都在 O(m) 内完成。"))

# ================================================================ 主题 1：0/1 插头与多回路计数
SEC.append(INTRO(
    "插头与 m+1 条轮廓线边：0/1 插头多回路入门",
    what=[P("在网格回路问题中，每个必须经过的格子恰有 <b>2 条边</b>与相邻格子相连（度数为 2）。若把一条穿过轮廓线的连线端点称为一个<b>插头</b>，当逐格扫描到 <code>(i, j)</code> 时，轮廓线恰好横跨 <b><code>m + 1</code> 条边</b>：左侧 <code>j</code> 列向下的 <code>j</code> 条边、当前格正左侧的 <code>1</code> 条水平边（<b>左插头 L</b>，位置 <code>j</code>）、当前格正上方的 <code>1</code> 条竖直边（<b>上插头 U</b>，位置 <code>j+1</code>），以及右侧 <code>m - 1 - j</code> 条向下的边。处理完 <code>(i, j)</code> 后，位置 <code>j</code> 与 <code>j+1</code> 分别更新为当前格的<b>下插头 D</b> 与<b>右插头 R</b>。")],
    can=[L(["<b>多回路覆盖计数（不限制回路条数）</b>：不需要区分两个插头是否属于同一连通块，每条轮廓线边只需 <code>1 bit</code>（0 无插头 / 1 有插头），复杂度 <code>O(nm &middot; 2<sup>m+1</sup>)</code>；",
            "<b>换行移位规则</b>：处理完第 <code>i</code> 行最后一列 <code>(i, m-1)</code> 后，位置 <code>m</code> 代表右边界外的插头，必须为 <code>0</code>；进入第 <code>i+1</code> 行前将合法掩码整体左移 1 格（<code>s &lt;&lt; 1</code>），让位置 <code>0</code> 自动补 0（左边界无插头）；",
            "<b>边界</b>：0/1 插头无法区分「合并两条不同路径」还是「提前闭合出一条小环」，遇到单一哈密顿回路时必须升级为括号表示法。"])],
    frame=[C(r'''// 0/1 插头多回路最小骨架（轮廓线共 m+1 位，位置 j 为左插头 L，j+1 为上插头 U）
for (int i = 0; i < n; ++i) {
    // 换行：过滤掉行末右插头(第 m 位)非 0 的状态，再左移 1 位对齐下一行
    fill(nxt.begin(), nxt.end(), 0);
    for (int s = 0; s < (1 << m); ++s) nxt[s << 1] = cur[s];
    cur.swap(nxt);
    for (int j = 0; j < m; ++j) {
        fill(nxt.begin(), nxt.end(), 0);
        for (int s = 0; s < (1 << (m + 1)); ++s) {
            if (!cur[s]) continue;
            int L = (s >> j) & 1, U = (s >> (j + 1)) & 1;
            int base = s & ~(1 << j) & ~(1 << (j + 1)); // 清空位置 j 与 j+1
            // 按 L, U 组合设置新下插头 D(位 j) 与右插头 R(位 j+1)
        }
        cur.swap(nxt);
    }
}''', "0/1 插头 DP 最小骨架"),
           T(["(左插头 L, 上插头 U)", "可通行格子的合法 (下插头 D, 右插头 R)", "几何含义"], [
               ["(0, 0)", "(1, 1)", "新建拐角，同时向下和向右伸出两个插头"],
               ["(0, 1) 或 (1, 0)", "(1, 0) 或 (0, 1)", "承接唯一插头，选择直行或 90° 拐弯"],
               ["(1, 1)", "(0, 0)", "把左、上两个插头在当前格内接通（合并或闭合）"],
           ]),
           DIAG("matrix", cap="3×3 网格处理到 (1, 1) 时的 m+1=4 条轮廓线插头位置",
                head_row=["列 0", "列 1", "列 2"],
                head_col=["行 0", "行 1", "行 2"],
                rows=[["已决", "↓ 位2(U)", "↓ 位3"],
                      ["↓ 位0 | → 位1(L)", "当前(1,1)", "未决"],
                      ["未决", "未决", "未决"]],
                hl=[(1, 1)],
                note="处理完 (1,1) 后，位 1(L) 与位 2(U) 原地替换为 (1,1) 的下插头 D(位 1) 与右插头 R(位 2)")],
    cover="覆盖：插头定义 / m+1 轮廓线编码 / 0/1 转移表",
    think=[
        ("轮廓线 DP 记录 m 个格子时换行不用移位，为什么插头 DP 记录 m+1 条边换行时必须左移 1 格？",
         "结论：因为行末多出一条贴着棋盘最右边界的垂直短边，换行后该短边消失，下一行最左边界又凭空出现一条新的垂直短边。理由：处理完 (i, m-1) 时，位置 0..m-1 是第 i 行所有下插头，位置 m 是 (i, m-1) 的右插头（必须为 0）。切到 (i+1, 0) 时，位置 0 必须表示 (i+1, 0) 的左插头（恒为 0），而原先的 0..m-1 号下插头整体变成新行的 1..m 号上插头，因此必须整体左移 1 个槽位。常见错路：忘记移位导致第 0 列读到上一行第 0 列的下插头当成左插头。"),
    ],
))

SEC.append(WALK(
    "0/1 插头多回路落地：洛谷 P5074 Eat the Trees",
    [P('例题 · Eat the Trees · <a href="https://www.luogu.com.cn/problem/P5074" target="_blank" rel="noopener">洛谷 P5074</a> <span class="badge diff">提高+</span> —— 多组数据（共 <code>T</code> 组），每组给定 <code>n &times; m</code>（<code>1 &le; n, m &le; 12</code>）网格，<code>1</code> 表示必须经过的空地、<code>0</code> 表示障碍，求用<b>若干条互不相交的闭合回路</b>恰好覆盖全部空地的方案数（答案在 <code>long long</code> 范围内）。')],
    [("① 障碍与空地的 0/1 插头转移",
      [C(r'''int L = (s >> j) & 1, U = (s >> (j + 1)) & 1;
int base = s & ~(1 << j) & ~(1 << (j + 1));
if (!a[i][j]) {
    // 障碍格：只允许没有任何插头传入
    if (!L && !U) nxt[base] += val;
} else {
    if (!L && !U) {
        nxt[base | (1 << j) | (1 << (j + 1))] += val; // 新建 (D=1, R=1)
    } else if (L && U) {
        nxt[base] += val;                             // 合并/闭合 (D=0, R=0)
    } else {
        nxt[base | (1 << j)] += val;                  // 向下延续 (D=1, R=0)
        nxt[base | (1 << (j + 1))] += val;            // 向右延续 (D=0, R=1)
    }
}''', "0/1 插头核心转移")],
      [P("当 <code>(i, j)</code> 处于最右列或最底行时，即使允许产生越界的 <code>R=1</code> 或 <code>D=1</code>，也会在换行过滤 <code>s &lt; (1 &lt;&lt; m)</code> 与最终只读取 <code>cur[0]</code> 时自动被筛掉，代码极简且无漏判。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n, m;
        cin >> n >> m;
        vector<vector<int>> a(n, vector<int>(m));
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < m; ++j)
                cin >> a[i][j];

        int states = 1 << (m + 1);
        vector<long long> cur(states, 0), nxt(states, 0);
        cur[0] = 1;
        for (int i = 0; i < n; ++i) {
            fill(nxt.begin(), nxt.end(), 0);
            for (int s = 0; s < (1 << m); ++s) nxt[s << 1] = cur[s];
            cur.swap(nxt);
            for (int j = 0; j < m; ++j) {
                fill(nxt.begin(), nxt.end(), 0);
                for (int s = 0; s < states; ++s) {
                    long long val = cur[s];
                    if (!val) continue;
                    int L = (s >> j) & 1;
                    int U = (s >> (j + 1)) & 1;
                    int base = s & ~(1 << j) & ~(1 << (j + 1));
                    if (!a[i][j]) {
                        if (!L && !U) nxt[base] += val;
                    } else {
                        if (!L && !U) {
                            nxt[base | (1 << j) | (1 << (j + 1))] += val;
                        } else if (L && U) {
                            nxt[base] += val;
                        } else {
                            nxt[base | (1 << j)] += val;
                            nxt[base | (1 << (j + 1))] += val;
                        }
                    }
                }
                cur.swap(nxt);
            }
        }
        cout << cur[0] << "\n";
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单组时间 <code>O(nm &middot; 2<sup>m+1</sup>)</code>，<code>n = m = 12</code> 时仅约 <code>144 &times; 8192 &approx; 1.18 &times; 10⁶</code> 次操作；最终所有插头都必须闭合，故答案在 <code>cur[0]</code>。")])],
    [P("竞赛用法：若网格回路题允许任意条不相交回路（无「单一连通」限制），直接上 0/1 插头 DP，无需哈希表和括号匹配，20 行写完且跑得飞快。")],
    cover="覆盖：洛谷 P5074 / 0/1 插头多回路计数",
    tags=["模型：0/1 插头多回路", "O(nm·2^(m+1))", "坑：换行左移 1 位"],
    think=[
        ("在 P5074 中，如果整张网格全是障碍（全是 0），上述代码输出多少？是否符合题意？",
         "结论：输出 1，符合 0 条回路覆盖空集的组合定义。理由：初始 cur[0] = 1，每遇到障碍格 0 且 L = U = 0 时，转移 nxt[0] += cur[0] 原样保留，最终 cur[0] 仍为 1。而在下一节单一哈密顿回路（P5056）里，全障碍不存在任何回路，必须特判无非障碍格时输出 0。常见错路：在单回路题里直接读 cur[0] 而忘特判全障碍。"),
    ],
))

# ================================================================ 主题 2：括号表示法与单一哈密顿回路
SEC.append(INTRO(
    "括号表示法与手写哈希表：解决单一哈密顿回路",
    what=[P("当题目要求所有空地连成<b>恰好一条</b>哈密顿回路时，我们必须在状态中区分「哪些插头属于同一条未闭合路径」，以防提前形成小环。由于路径画在二维平面网格上<b>互不相交</b>，轮廓线下方已连好的每一段路径都恰好有两个端点伸出轮廓线，且任意两段路径的端点绝不会交叉（不会出现 <code>A B A B</code>）——它们严格满足<b>合法括号序列</b>的嵌套结构！因此每条轮廓线边只需 3 种状态（四进制 2 bit）：<code>0</code> 无插头、<code>1</code> 左括号 <code>(</code>、<code>2</code> 右括号 <code>)</code>。")],
    can=[L(["<b>单一哈密顿回路计数 / 最值</b>：只需记录四进制 2 bit/格的括号掩码，用 <code>uint32_t</code> 即可存下 <code>m &le; 15</code> 的状态；",
            "<b>拉链哈希表稀疏压缩</b>：长度为 <code>m+1</code> 的合法括号插头状态总数不超过 Motzkin 数 <code>M<sub>m+1</sub></code>（<code>m=12</code> 时仅约 <code>2&times;10⁵</code>，远小于 <code>4¹³</code>），因此绝不开完整数组，而是用滚动哈希表只存可达状态；",
            "<b>对比最小表示法</b>：括号表示法仅需 2 bit/格且合并时只修改一个配对括号，比最小表示法（3 bit/格 + 每次重编号）更快更短，是回路类插头 DP 的绝对首选。"])],
    frame=[C(r'''// 四进制位操作与手写稀疏哈希表核心接口
inline int get_p(uint32_t s, int pos) { return (s >> (pos << 1)) & 3; }
inline uint32_t set_p(uint32_t s, int pos, int v) {
    return (s & ~(3u << (pos << 1))) | (uint32_t(v) << (pos << 1));
}
struct HashMap {
    static const int MOD = 300007, MAXS = 400005;
    int head[MOD], nxt[MAXS], bkt[MAXS], cnt = 0;
    uint32_t key[MAXS];
    long long val[MAXS];
    void clear() { while (cnt) head[bkt[cnt]] = 0, --cnt; } // O(已用槽数)安全清零
    void add(uint32_t k, long long v) {
        int h = k % MOD;
        for (int i = head[h]; i; i = nxt[i])
            if (key[i] == k) { val[i] += v; return; }
        key[++cnt] = k; val[cnt] = v; bkt[cnt] = h; nxt[cnt] = head[h]; head[h] = cnt;
    }
};''', "四进制读写与手写拉链哈希表"),
           DIAG("compare", cap="连通性编码对比：最小表示法 vs 括号表示法",
                left=("最小表示法（3 bit/格）", ["同一连通块标相同最小正整数", "每次合并需扫描全行重新规范化编号", "适合任意非平面/多度连通块问题"]),
                right=("括号表示法（2 bit/格）", ["0=空, 1=左括号(, 2=右括号)", "合并仅需 O(m) 找配对括号翻转 1 位", "回路/简单路径题代码更短、常数极优"]))],
    cover="覆盖：括号表示法原理 / 四进制接口 / 拉链哈希表",
    think=[
        ("手写哈希表清空时，为什么建议写成 while (cnt) head[bkt[cnt]] = 0, --cnt; 而不是 memset(head, 0, sizeof(head))？",
         "结论：避免前期稀疏格子被 O(MOD) 的清零拖慢甚至 TLE。理由：在 12×12 = 144 个格子中，前几十格可达状态往往只有几十到几千个，若每格都执行一次 30 万级别的 memset，总清零量将达 4.3×10⁷ 次。按已插入记录逐个还原 head[bkt[cnt]] = 0，总清零量严格等于全过程产生的有效状态数总和，且不受换行移位 key 影响。常见错路：图省事直接 memset 或用 unordered_map 导致大常数超时。"),
    ],
))

SEC.append(DERIVE(
    "括号插头 DP 的 7 类转移与「唯一闭环」判定",
    [P("问题：在括号表示法中，遇到左插头 <code>L</code> 与上插头 <code>U</code>（取值 <code>0, 1, 2</code>）共有 9 种组合。合并两个相同方向的括号时如何维护合法性？又如何保证全图最终只闭合出<b>恰好一条</b>哈密顿回路？")],
    [("① 合并与连接的四类核心情形（L ≠ 0 且 U ≠ 0）",
      [P("把位置 <code>j, j+1</code> 清零记为 <code>base</code>，分类讨论 <code>(L, U)</code>："),
       L(["<b><code>(1, 1)</code>（两个左括号相接）</b>：它们代表两段独立路径的左端连在一起，两段合为一段，原先 <code>U</code> 向右匹配的那个 <code>)</code> 成为新路径的左端，因此向右扫描找到 <code>U</code> 的配对 <code>)</code> 并把它改为 <code>(</code>（即 <code>2 &rarr; 1</code>）；",
          "<b><code>(2, 2)</code>（两个右括号相接）</b>：同理，向左扫描找到 <code>L</code> 的配对 <code>(</code> 并把它改为 <code>)</code>（即 <code>1 &rarr; 2</code>）；",
          "<b><code>(2, 1)</code>（右括号接左括号）</b>：形如 <code>( ... )( ... )</code>，接通中间后外部括号天然匹配成 <code>( ...... )</code>，直接保留 <code>base</code>，无需改动任何其他位！",
          "<b><code>(1, 2)</code>（左括号接右括号）</b>：<code>L</code> 和 <code>U</code> 恰好是一对匹配括号（同一条路径的两端），把它们接通就会<b>闭合出一个环</b>！"])],
      [P("验证：设轮廓线为 <code>( ( ) )</code>，下标 <code>0,1</code> 为 <code>(1,1)</code> 合并，先清空 <code>0,1</code>，从位置 <code>2</code> 向右找第 1 个多余的 <code>)</code>（位置 <code>2</code>），将其改为 <code>(</code>，得到 <code>_ _ ( )</code>，依然是合法括号串。")]),
     ("② 防止提前闭合小环的充要条件",
      [P("什么时候允许执行 <code>(1, 2)</code> 闭环？当且仅当同时满足两个条件：① 当前格 <code>(i, j)</code> 是全图<b>最后一个非障碍格</b> <code>(ex, ey)</code>（在此之前闭环必有未经过的非障碍格）；② 清空 <code>L, U</code> 后的其余插头全为空（<code>base == 0</code>），确保轮廓线上没有残留其他未闭合路径。此时直接把方案数累加进全局 <code>ans</code>。")],
      [P("验证：若某方案在 <code>(ex, ey)</code> 之前出现 <code>(1, 2)</code>，它必形成不经过 <code>(ex, ey)</code> 的小环，直接丢弃即可保证所有计入 <code>ans</code> 的方案都是单一哈密顿回路。")]),
     ("③ 其余单插头与无插头情形",
      [P("<code>(0, 0)</code> 只能新建一对嵌套括号 <code>D = 1, R = 2</code>（要求下方与右侧均为非障碍格）；<code>(0, U)</code> 或 <code>(L, 0)</code> 原样保留括号类型，分别尝试向下或向右延伸。")],
      [P("验证：因为我们只在目标相邻格存在且非障碍时才生成对应方向的插头，任何越界或撞墙的非法分支在生成前即被剪枝，行末第 <code>m</code> 槽自然恒为 <code>0</code>。")])],
    [P("结论：括号表示法把平面连通性维护浓缩为 7 条确定性规则，只需在唯一闭环分支 <code>(1, 2)</code> 上检查「末格 <code>(ex, ey)</code> 且 <code>base == 0</code>」，即可精确统计单一哈密顿回路。")],
    cover="覆盖：括号插头 7 类转移 / 唯一闭环充要条件",
    think=[
        ("在 (1, 1) 合并时，为什么要从 j+2 开始向右找配对右括号并把深度初始化为 1，而不是找最近的第一个右括号？",
         "结论：因为 U 右侧可能嵌套着其他完整的括号对，最近的右括号未必属于 U。理由：例如轮廓线片段为 L=(, U=(, (, ), )，如果直接把紧邻的第一个 ) 改成 (，会得到 _ _ ( ( )，括号序列非法；正确做法是以 depth = 1 从 j+2 向右扫，遇到 ( 使 depth++、遇到 ) 使 depth--，直到 depth 首次归零，那个位置才是 U 的真正配对端点。常见错路：只找第一个 ) 导致嵌套回路出现错位合并。"),
    ],
))

SEC.append(WALK(
    "插头 DP 标准模板：洛谷 P5056 【模板】插头 DP",
    [P('例题 · 【模板】插头 DP · <a href="https://www.luogu.com.cn/problem/P5056" target="_blank" rel="noopener">洛谷 P5056</a> <span class="badge diff">省选</span> —— <code>n &times; m</code>（<code>2 &le; n, m &le; 12</code>）网格，<code>.</code> 为空地、<code>*</code> 为障碍，求经过所有空地的<b>单一哈密顿回路</b>方案数。')],
    [("① 括号配对查找与 7 分支核心逻辑",
      [C(r'''// 已知 L = get_p(s, j), U = get_p(s, j + 1)，base 为清零 j 与 j+1 后的掩码
if (L == 1 && U == 1) {
    int dep = 1;
    for (int k = j + 2; k <= m; ++k) {
        int p = get_p(s, k);
        if (p == 1) ++dep;
        else if (p == 2 && --dep == 0) {
            nxt->add(set_p(base, k, 1), val);
            break;
        }
    }
} else if (L == 2 && U == 2) {
    int dep = 1;
    for (int k = j - 1; k >= 0; --k) {
        int p = get_p(s, k);
        if (p == 2) ++dep;
        else if (p == 1 && --dep == 0) {
            nxt->add(set_p(base, k, 2), val);
            break;
        }
    }
} else if (L == 2 && U == 1) {
    nxt->add(base, val);
} else if (L == 1 && U == 2) {
    if (i == ex && j == ey && base == 0) ans += val;
}''', "括号合并与闭环核心代码"),
       DIAG("flow", cap="单格 (i, j) 括号插头 (L, U) 分类与闭环判定流程", items=[
           "从当前哈希表取出状态 s 与方案数 val，提取 L(槽 j)、U(槽 j+1)",
           {"q": "当前格是障碍 '*' ？", "yes": "仅 L==0 && U==0 时转移 base", "no": "进入空地分类"},
           {"q": "L 与 U 至少有一个为 0？", "yes": "(0,0)建(1,2)；单插头向下/右延续", "no": "进入双插头合并"},
           {"q": "L == 1 且 U == 2（形成闭环）？", "yes": "仅当 (i,j)==(ex,ey) 且 base==0 累加 ans", "no": "(1,1)右改(；(2,2)左改)；(2,1)直连"},
       ])],
      [P("把四类双插头分支独立写清，代码可读性极高；因为每步仅扫描至多 <code>m &le; 12</code> 个槽位，括号配对耗时几乎为零。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

inline int get_p(uint32_t s, int pos) { return (s >> (pos << 1)) & 3; }
inline uint32_t set_p(uint32_t s, int pos, int v) {
    return (s & ~(3u << (pos << 1))) | (uint32_t(v) << (pos << 1));
}

struct HashMap {
    static const int MOD = 300007, MAXS = 400005;
    int head[MOD], nxt[MAXS], bkt[MAXS], cnt = 0;
    uint32_t key[MAXS];
    long long val[MAXS];

    void clear() {
        while (cnt) {
            head[bkt[cnt]] = 0;
            --cnt;
        }
    }
    void add(uint32_t k, long long v) {
        int h = k % MOD;
        for (int i = head[h]; i; i = nxt[i]) {
            if (key[i] == k) {
                val[i] += v;
                return;
            }
        }
        key[++cnt] = k;
        val[cnt] = v;
        bkt[cnt] = h;
        nxt[cnt] = head[h];
        head[h] = cnt;
    }
} hm[2];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<string> g(n);
    int ex = -1, ey = -1;
    for (int i = 0; i < n; ++i) {
        cin >> g[i];
        for (int j = 0; j < m; ++j) {
            if (g[i][j] == '.') ex = i, ey = j;
        }
    }
    if (ex == -1) {
        cout << 0 << "\n";
        return 0;
    }

    HashMap *cur = &hm[0], *nxt = &hm[1];
    cur->add(0, 1);
    long long ans = 0;

    for (int i = 0; i < n; ++i) {
        // 换行：把所有状态的 2*(m+1) 位整体左移 2 bit（新行左边界插头补 0）
        for (int idx = 1; idx <= cur->cnt; ++idx) {
            cur->key[idx] <<= 2;
        }
        for (int j = 0; j < m; ++j) {
            nxt->clear();
            bool down_ok = (i + 1 < n && g[i + 1][j] == '.');
            bool right_ok = (j + 1 < m && g[i][j + 1] == '.');
            for (int idx = 1; idx <= cur->cnt; ++idx) {
                uint32_t s = cur->key[idx];
                long long val = cur->val[idx];
                int L = get_p(s, j), U = get_p(s, j + 1);
                uint32_t base = set_p(set_p(s, j, 0), j + 1, 0);

                if (g[i][j] == '*') {
                    if (L == 0 && U == 0) nxt->add(base, val);
                } else if (L == 0 && U == 0) {
                    if (down_ok && right_ok) {
                        nxt->add(set_p(set_p(base, j, 1), j + 1, 2), val);
                    }
                } else if (L == 0 && U != 0) {
                    if (down_ok) nxt->add(set_p(base, j, U), val);
                    if (right_ok) nxt->add(set_p(base, j + 1, U), val);
                } else if (L != 0 && U == 0) {
                    if (down_ok) nxt->add(set_p(base, j, L), val);
                    if (right_ok) nxt->add(set_p(base, j + 1, L), val);
                } else if (L == 1 && U == 1) {
                    int dep = 1;
                    for (int k = j + 2; k <= m; ++k) {
                        int p = get_p(s, k);
                        if (p == 1) ++dep;
                        else if (p == 2 && --dep == 0) {
                            nxt->add(set_p(base, k, 1), val);
                            break;
                        }
                    }
                } else if (L == 2 && U == 2) {
                    int dep = 1;
                    for (int k = j - 1; k >= 0; --k) {
                        int p = get_p(s, k);
                        if (p == 2) ++dep;
                        else if (p == 1 && --dep == 0) {
                            nxt->add(set_p(base, k, 2), val);
                            break;
                        }
                    }
                } else if (L == 2 && U == 1) {
                    nxt->add(base, val);
                } else if (L == 1 && U == 2) {
                    if (i == ex && j == ey && base == 0) ans += val;
                }
            }
            swap(cur, nxt);
        }
    }
    cout << ans << "\n";
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("通过 <code>bkt[cnt] = h</code> 记录插入时的原始桶号，换行原地执行 <code>cur-&gt;key[idx] &lt;&lt;= 2</code> 后，下一次 <code>cur-&gt;clear()</code> 依然能把当初用过的旧桶全部精准归零，既免去了换行重插开销，又彻底杜绝幽灵桶污染。")])],
    [P("竞赛用法：见到「小宽度网格 + 单一回路 / 简单路径 / L 型铺砖」，直接套四进制括号 + 拉链哈希表模板；换行原地左移 <code>key</code> 时务必配合 <code>bkt[]</code> 原始桶号清零，否则会引发隐蔽的幽灵桶污染。")],
    cover="覆盖：洛谷 P5056 / 括号插头 DP 标准模板",
    tags=["模型：括号插头 DP", "O(nm·M_{m+1})", "坑：换行移位与 clear 桶一致"],
    think=[
        ("刚才代码里如果直接原地执行 cur->key[idx] <<= 2，为什么下一次调用 cur->clear() 会导致幽灵桶污染？该如何根治？",
         "结论：原地修改 key 会让 key[cnt] % MOD 与当初插入 head[h] 时的桶号 h 不一致，导致旧 head[h] 永远清不成 0，后续 add 会把新一格的状态串进旧链表里引发 WA 甚至死循环！理由：clear() 依赖 key[i] 与插入时完全一致才能擦除正确的 head 桶。根治方法有二：一是换行时把 s << 2 插入 nxt 再 swap(cur, nxt)，二是另外开一个 bucket[MAXS] 数组记录每次插入时的原始桶号 h，clear() 时直接 head[bucket[cnt]] = 0。常见错路：只测样例没暴露，遇到多行长链后哈希冲突立刻暴雷。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（原地左移 key 破坏哈希表 clear）：</b>若 <code>clear()</code> 用 <code>head[key[cnt] % MOD] = 0</code> 还原桶，则绝对禁止原地改 <code>key[idx] &lt;&lt;= 2</code>；必须额外记录 <code>bkt[cnt] = h</code> 或在换行时重新插入 <code>nxt</code> 表。",
    "<b>错 2（提前闭合小环漏判末格）：</b>单一哈密顿回路的 <code>(1, 2)</code> 分支必须同时检查 <code>i == ex &amp;&amp; j == ey &amp;&amp; base == 0</code>；而在「不必经过所有格」的最值回路题（如 P3190）里，只需检查 <code>base == 0</code> 即可在任意格更新答案。",
    "<b>错 3（四进制位宽算错或用有符号 int 移位溢出）：</b><code>m = 12</code> 时有 <code>13</code> 个插头，占 <code>26</code> bit；若 <code>m = 15</code> 占 <code>32</code> bit，有符号 <code>int</code> 左移会触发符号位溢出 UB，务必用 <code>uint32_t</code>（或 <code>uint64_t</code>）。",
    "<b>错 4（障碍格未拦截非空插头）：</b>当 <code>(i, j)</code> 是障碍格时，只要 <code>L != 0</code> 或 <code>U != 0</code> 就必须直接丢弃该状态，绝不能把障碍格当成空地传递插头。",
]))

SEC.append(REPRO(
    "独立默写拉链哈希表（带 <code>bkt[]</code> 安全清零）与 P5056 全部 7 个分支，用手算 <code>2 &times; 2</code>（答案 1）、<code>4 &times; 4</code>（答案 6）与带中心障碍的 <code>3 &times; 3</code>（答案 1）验证。",
    "把 P5056 改成「必须经过所有非障碍格，但允许最多 2 个起点/终点的单一哈密顿路径」，思考需要增加哪一种独立插头状态 <code>3</code>。",
))

M = MATH("数学补给：Motzkin 数状态上界与哈希表内存估算", [
    P("<b>可达状态上界（Motzkin 数）：</b>长度为 <code>L = m + 1</code> 的轮廓线上，每个位置填 <code>0</code>（空）、<code>1</code>（<code>(</code>）或 <code>2</code>（<code>)</code>），且忽略 <code>0</code> 后必须构成合法括号串，这种序列的总数正是组合数学中的 <b>Motzkin 数</b> <code>M<sub>L</sub></code>。当 <code>m = 12</code>（<code>L = 13</code>）时，<code>4¹³ &approx; 6.7 &times; 10⁷</code>，而实际 <code>M₁₃ = 218893</code>（且在单格内受奇偶性和边界约束，峰值可达状态通常不超过 <code>5 &times; 10⁴</code>），稀疏压缩让时间空间同时下降三个数量级。"),
    P("<b>内存估算：</b>两张拉链哈希表，设 <code>MOD = 300007</code>、<code>MAXS = 300005</code>，每张表占用 <code>head(1.2MB) + nxt(1.2MB) + bkt(1.2MB) + key(1.2MB) + val(2.4MB) &approx; 7.2 MB</code>，两张表合计不足 <code>15 MB</code>。"),
])

CHECK = [
    "能准确说出处理 (i, j) 时轮廓线上 m+1 个槽位与左、上、下、右插头的对应下标。",
    "能不查表默写出括号插头 (1,1)、(2,2)、(2,1)、(1,2) 四种双插头分支及 (1,2) 在必经全格 vs 可选格题里的不同判定条件。",
    "能独立写出带 O(cnt) 安全清零的拉链哈希表，并避开原地改 key 污染桶号的隐蔽 bug。",
]

CH1 = CH(
    "[HNOI2007] 神奇游乐园", "P3190", "省选-", "https://www.luogu.com.cn/problem/P3190",
    [P("给定 <code>n &times; m</code>（<code>2 &le; n &le; 100, 2 &le; m &le; 6</code>）网格，每个格子有可正可负的整数满意度 <code>a[i][j]</code>。求一条不经过重复格子的<b>单一简单回路</b>（不必经过所有格子），使经过格子的满意度之和最大。")],
    sample="输入：\n4 4\n100 300 -400 400\n-100 1000 1000 1000\n-100 -100 -100 -100\n-100 -100 -100 1000\n\n输出：\n4000",
    hint=["相比 P5056 只有三处改动：① (0, 0) 允许跳过当前格不选（保持 base 且不加 a[i][j]）；② 哈希表把累加 += 改为取最大值 max；③ (1, 2) 只要满足 base == 0 就可以在任意格闭合更新 ans！",
          "由于格子权值可能全为负数，ans 初值必须设为 -INF，且哈希表新插入状态需正确初始化。"],
    idea=["轮廓线宽 m <= 6，2*(m+1) <= 14 bit，合法状态极少（不足 200 个），用拉链哈希表存「轮廓线状态 -> 最大权值和」。",
          "处理格 (i, j) 时：若 L == 0 && U == 0，既可以不经过该格（状态 base，权值不变），也可以在该格新建一对括号 (1, 2)（权值加 a[i][j]）。",
          "其他分支只要经过当前格，权值都加 a[i][j]；当 L == 1 && U == 2 且 base == 0 时，立刻用 val + a[i][j] 更新全局最大回路权值 ans，因为允许剩余格子都不经过。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int NEG_INF = -1e9;
inline int get_p(uint32_t s, int pos) { return (s >> (pos << 1)) & 3; }
inline uint32_t set_p(uint32_t s, int pos, int v) {
    return (s & ~(3u << (pos << 1))) | (uint32_t(v) << (pos << 1));
}

struct HashMap {
    static const int MOD = 10007, MAXS = 20005;
    int head[MOD], nxt[MAXS], bkt[MAXS], cnt = 0;
    uint32_t key[MAXS];
    int val[MAXS];

    void clear() {
        while (cnt) {
            head[bkt[cnt]] = 0;
            --cnt;
        }
    }
    void upd(uint32_t k, int v) {
        int h = k % MOD;
        for (int i = head[h]; i; i = nxt[i]) {
            if (key[i] == k) {
                if (v > val[i]) val[i] = v;
                return;
            }
        }
        key[++cnt] = k;
        val[cnt] = v;
        bkt[cnt] = h;
        nxt[cnt] = head[h];
        head[h] = cnt;
    }
} hm[2];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    vector<vector<int>> a(n, vector<int>(m));
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j)
            cin >> a[i][j];

    HashMap *cur = &hm[0], *nxt = &hm[1];
    cur->upd(0, 0);
    int ans = NEG_INF;

    for (int i = 0; i < n; ++i) {
        for (int idx = 1; idx <= cur->cnt; ++idx) cur->key[idx] <<= 2;
        for (int j = 0; j < m; ++j) {
            nxt->clear();
            bool down_ok = (i + 1 < n);
            bool right_ok = (j + 1 < m);
            int w = a[i][j];
            for (int idx = 1; idx <= cur->cnt; ++idx) {
                uint32_t s = cur->key[idx];
                int val = cur->val[idx];
                int L = get_p(s, j), U = get_p(s, j + 1);
                uint32_t base = set_p(set_p(s, j, 0), j + 1, 0);

                if (L == 0 && U == 0) {
                    nxt->upd(base, val); // 允许跳过当前格
                    if (down_ok && right_ok) {
                        nxt->upd(set_p(set_p(base, j, 1), j + 1, 2), val + w);
                    }
                } else if (L == 0 && U != 0) {
                    if (down_ok) nxt->upd(set_p(base, j, U), val + w);
                    if (right_ok) nxt->upd(set_p(base, j + 1, U), val + w);
                } else if (L != 0 && U == 0) {
                    if (down_ok) nxt->upd(set_p(base, j, L), val + w);
                    if (right_ok) nxt->upd(set_p(base, j + 1, L), val + w);
                } else if (L == 1 && U == 1) {
                    int dep = 1;
                    for (int k = j + 2; k <= m; ++k) {
                        int p = get_p(s, k);
                        if (p == 1) ++dep;
                        else if (p == 2 && --dep == 0) {
                            nxt->upd(set_p(base, k, 1), val + w);
                            break;
                        }
                    }
                } else if (L == 2 && U == 2) {
                    int dep = 1;
                    for (int k = j - 1; k >= 0; --k) {
                        int p = get_p(s, k);
                        if (p == 2) ++dep;
                        else if (p == 1 && --dep == 0) {
                            nxt->upd(set_p(base, k, 2), val + w);
                            break;
                        }
                    }
                } else if (L == 2 && U == 1) {
                    nxt->upd(base, val + w);
                } else if (L == 1 && U == 2) {
                    if (base == 0) ans = max(ans, val + w);
                }
            }
            swap(cur, nxt);
        }
    }
    cout << ans << "\n";
    return 0;
}''',
    explain=[("nxt->upd(base, val);", "当 L == 0 && U == 0 时新增「跳过当前格」分支，使回路可以只覆盖任意局部区域。"),
             ("if (base == 0) ans = max(ans, val + w);", "只要其余所有插头都为空，就可以在任意格子闭合出完整单回路并更新答案，不再要求必须是最后一格。")],
    pitfalls=["不要把 ans 初始化为 0：当最优回路包含负权格导致总和为负时，初始化为 0 会输出错误的 0。",
              "若在闭合 (1, 2) 时把状态 0 再次插回 nxt，会允许后续再开第二条回路，破坏「单一回路」约束！"],
)

CH2 = CH(
    "[SCOI2011] 地板", "P3272", "省选", "https://www.luogu.com.cn/problem/P3272",
    [P("给定 <code>r &times; c</code>（<code>r &times; c &le; 100</code>）网格，<code>_</code> 为空地、<code>*</code> 为柱子（障碍）。用若干块恰好拐一次 90° 弯的 <b>L 型瓷砖</b>（两臂长度均 &ge; 1）不重不漏铺满全部空地，输出方案数对 <code>20110520</code> 取模。")],
    sample="输入：\n2 2\n*_\n__\n\n输出：\n1",
    hint=["r * c <= 100 意味着 min(r, c) <= 10！如果 r < c，先把矩阵转置，保证列数 c <= 10。",
          "每块 L 型瓷砖由「一段直行 + 一次拐弯 + 一段直行」组成，且彼此独立无需维护连通块！用三进制插头表示：0 = 无插头，1 = 尚未拐弯的直插头，2 = 已经拐过弯的待终结插头。"],
    idea=["若 r < c 则转置网格使列数 c <= 10，四进制 2 bit/格存三进制插头（0 空、1 未拐弯、2 已拐弯），配合拉链哈希表。",
          "对空地格 (i, j)，按 (L, U) 分类：\n- (0, 0)：可向下开 1、向右开 1，或直接在当前格拐弯开出 (D=2, R=2)；\n- (1, 0) / (0, 1)：可沿原方向继续输出 1，或在当前格拐弯向垂直方向输出 2；\n- (2, 0) / (0, 2)：可沿原方向继续输出 2，或在当前格终止该块瓷砖（输出 0, 0）；\n- (1, 1)：两条未拐弯臂在当前格汇合并拐弯，直接封口输出 (0, 0)！其余组合均非法。",
          "所有格子扫描完毕后，输出状态 0 的方案数对 20110520 取模。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MOD_ANS = 20110520;
inline int get_p(uint32_t s, int pos) { return (s >> (pos << 1)) & 3; }
inline uint32_t set_p(uint32_t s, int pos, int v) {
    return (s & ~(3u << (pos << 1))) | (uint32_t(v) << (pos << 1));
}

struct HashMap {
    static const int MOD = 200003, MAXS = 200005;
    int head[MOD], nxt[MAXS], bkt[MAXS], cnt = 0;
    uint32_t key[MAXS];
    int val[MAXS];

    void clear() {
        while (cnt) {
            head[bkt[cnt]] = 0;
            --cnt;
        }
    }
    void add(uint32_t k, int v) {
        int h = k % MOD;
        for (int i = head[h]; i; i = nxt[i]) {
            if (key[i] == k) {
                val[i] += v;
                if (val[i] >= MOD_ANS) val[i] -= MOD_ANS;
                return;
            }
        }
        key[++cnt] = k;
        val[cnt] = v;
        bkt[cnt] = h;
        nxt[cnt] = head[h];
        head[h] = cnt;
    }
} hm[2];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int r, c;
    if (!(cin >> r >> c)) return 0;
    vector<string> raw(r);
    for (int i = 0; i < r; ++i) cin >> raw[i];

    vector<string> g;
    if (r >= c) {
        g = raw;
    } else {
        g.assign(c, string(r, '*'));
        for (int i = 0; i < r; ++i)
            for (int j = 0; j < c; ++j)
                g[j][i] = raw[i][j];
        swap(r, c);
    }

    HashMap *cur = &hm[0], *nxt = &hm[1];
    cur->add(0, 1);
    for (int i = 0; i < r; ++i) {
        for (int idx = 1; idx <= cur->cnt; ++idx) cur->key[idx] <<= 2;
        for (int j = 0; j < c; ++j) {
            nxt->clear();
            bool down_ok = (i + 1 < r && g[i + 1][j] == '_');
            bool right_ok = (j + 1 < c && g[i][j + 1] == '_');
            for (int idx = 1; idx <= cur->cnt; ++idx) {
                uint32_t s = cur->key[idx];
                int val = cur->val[idx];
                int L = get_p(s, j), U = get_p(s, j + 1);
                uint32_t base = set_p(set_p(s, j, 0), j + 1, 0);

                if (g[i][j] == '*') {
                    if (L == 0 && U == 0) nxt->add(base, val);
                } else if (L == 0 && U == 0) {
                    if (down_ok) nxt->add(set_p(base, j, 1), val);
                    if (right_ok) nxt->add(set_p(base, j + 1, 1), val);
                    if (down_ok && right_ok) {
                        nxt->add(set_p(set_p(base, j, 2), j + 1, 2), val);
                    }
                } else if (L == 1 && U == 0) {
                    if (right_ok) nxt->add(set_p(base, j + 1, 1), val);
                    if (down_ok) nxt->add(set_p(base, j, 2), val);
                } else if (L == 0 && U == 1) {
                    if (down_ok) nxt->add(set_p(base, j, 1), val);
                    if (right_ok) nxt->add(set_p(base, j + 1, 2), val);
                } else if (L == 2 && U == 0) {
                    if (right_ok) nxt->add(set_p(base, j + 1, 2), val);
                    nxt->add(base, val);
                } else if (L == 0 && U == 2) {
                    if (down_ok) nxt->add(set_p(base, j, 2), val);
                    nxt->add(base, val);
                } else if (L == 1 && U == 1) {
                    nxt->add(base, val);
                }
            }
            swap(cur, nxt);
        }
    }

    int ans = 0;
    for (int idx = 1; idx <= cur->cnt; ++idx) {
        if (cur->key[idx] == 0) {
            ans = cur->val[idx];
            break;
        }
    }
    cout << ans << "\n";
    return 0;
}''',
    explain=[("if (r < c) ... swap(r, c);", "r × c <= 100 时把较短维转置为列数，确保列数不超过 10，否则 r = 1, c = 100 会直接超位宽。"),
             ("else if (L == 1 && U == 1) nxt->add(base, val);", "两条尚未拐弯的臂在此汇合，刚好在当前格完成唯一一次 90° 拐弯并结束一块 L 型砖。")],
    pitfalls=["忘记转置 r < c 的输入会在 c > 15 时直接触发 uint32_t 移位溢出。",
              "L 型砖不允许直条（必须拐弯），因此状态 1 不能直接终结，只有状态 2（已拐弯）或 (1, 1) 汇合才能终结。"],
)

LESSONS = [LESSON(
    127, "插头 DP",
    "掌握轮廓线 m+1 条边的插头编码、0/1 多回路转移、四进制括号表示法与手写拉链哈希表，攻克单一哈密顿回路与广义铺砖问题。",
    85, ["插头 DP", "括号表示法", "哈密顿回路"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 插头 DP", "陈丹琦《基于连通性状态压缩的动态规划问题》"],
)]
