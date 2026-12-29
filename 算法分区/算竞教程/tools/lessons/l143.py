# -*- coding: utf-8 -*-
"""第 143 节 · Alpha-Beta 剪枝与博弈论模型总览"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 本节概述
SEC.append(P(
    "上一节建立了博弈树与极大极小搜索（Minimax）的通用框架，但大分支博弈树盲目展开会迅速指数爆炸。"
    "本节分两大主题完成博弈论专题收官：一是无损剪枝技术 <b>Alpha-Beta（α-β）剪枝</b>与轮廓线对抗搜索落地（《一双木棋》）；"
    "二是<b>全套博弈论模型总览</b>与反常博弈（Anti-Nim / SJ 定理）选型收束。"
))
SEC.append(Q(
    "Alpha-Beta 剪枝不丢弃任何最优解：只要当前分支已经差到「祖先节点已有严格不劣的保底选择」，剩余兄弟分支就无需再看一眼。"
))

# ================================================================ 主题 1：Alpha-Beta 剪枝与轮廓线对抗搜索
SEC.append(INTRO(
    "Alpha-Beta（α-β）剪枝：窗口不变量与无损截断",
    what=[P("在 Minimax 搜索路径上自顶向下传递窗口区间 <code>[α, β]</code>：<b>α</b> 是路径上祖先 MAX 节点已确保的最低保底分，"
            "<b>β</b> 是祖先 MIN 节点已确保压住的最高上限分；当 <code>β &lt;= α</code>（窗口闭合）时立即截断剩余分支。")],
    can=[L([
        "零误差跳过博弈树大量无用子树，在理想走法排序下将访问规模从 O(b^d) 压至 O(b^{d/2})；",
        "在大状态棋类搜索中使同等时间可搜深度翻倍；",
        "与小状态精确记忆化形成清晰工程分工：状态数 ≤ 10⁶ 可编码时直接精确记忆化，否则上 α-β + 启发排序。",
    ])],
    frame=[
        DIAG(
            "btree",
            cap="Alpha-Beta 剪枝过程：左支保底 α = 5，右支读到 3 后 β = 3 <= α = 5 立即剪掉剩余分支",
            root={
                "t": "MAX α=5",
                "kids": [
                    {"t": "MIN: 5", "e": "先算左", "kids": [
                        {"t": "叶: 5"},
                        {"t": "叶: 8"},
                    ]},
                    {"t": "MIN β=3", "e": "β<=α剪!", "kids": [
                        {"t": "叶: 3"},
                        {"t": "叶: ?(剪)"},
                    ]},
                ],
            },
            note="右支 MIN 节点看到 3 后，其最终值绝不会超过 3；而根 MAX 节点已有保底 5，绝不会走右支，故右侧未展开分支被安全剪除。",
        ),
        C("int alphabeta(State s, int alpha, int beta, bool isMax) {\n"
          "    if (is_terminal(s)) return eval(s);\n"
          "    if (isMax) {\n"
          "        for (State nxt : moves(s)) {\n"
          "            alpha = max(alpha, alphabeta(nxt, alpha, beta, false));\n"
          "            if (beta <= alpha) break; // β 剪枝\n"
          "        }\n"
          "        return alpha;\n"
          "    } else {\n"
          "        for (State nxt : moves(s)) {\n"
          "            beta = min(beta, alphabeta(nxt, alpha, beta, true));\n"
          "            if (beta <= alpha) break; // α 剪枝\n"
          "        }\n"
          "        return beta;\n"
          "    }\n"
          "}", "标准 Alpha-Beta 剪枝骨架"),
    ],
    cover="覆盖：Alpha-Beta 剪枝 / 窗口 [α, β] / 骨架",
    think=[
        ("在标准 Alpha-Beta 中，剪枝条件写成 beta <= alpha 与写成 beta < alpha 有什么区别？分别适用于什么场景？",
         "结论：求最优得分数值时用 beta <= alpha 更激进且完全无损；若需要输出所有并列最优方案，才需放宽为 beta < alpha。理由：当 beta == alpha 时，说明当前分支即便继续搜索，也最多只能拿到与已有保底相同的分数，绝不可能严格刷新最优值，因此只需知道最优分值或任意一个最优步时，beta <= alpha 安全且剪枝更多。常见错路：只求最大得分却写成 beta < alpha，白白错失大量相等分值分支的剪枝机会。"),
    ],
))

SEC.append(DERIVE(
    "Alpha-Beta 无损性、走法排序加速与缓存冲突分析",
    [P("问题：为什么窗口闭合后可以安全丢弃剩余子树？什么决定了剪枝的真实加速比？以及为何不能直接把它和普通记忆化拼在一起？")],
    [("第一步：窗口闭合的无损性",
      [P("在 MIN 节点内，每算一个子节点都会使 β 单调不增，因此该节点最终值必然 ≤ 当前 β；一旦 β ≤ α，说明无论剩余兄弟分支给出多大的值，"
         "该 MIN 节点都不会超过祖先 MAX 已经握在手里的保底 α，祖先绝不会选择它，立即 break 不改变根节点精确值（MAX 层对称）。")],
      [P("验证：如说明卡树图所示，左支已保底 α = 5，右支 MIN 看到 3 后最终值 ≤ 3 ≤ 5，右侧未展开节点彻底不影响根取 5。")]),
     ("第二步：走法排序（Move Ordering）把复杂度开根号",
      [P("若最差走法排在最前，窗口迟迟收不紧，最坏仍退化为 O(b^d)；若每层优先搜索吃子、高权值格或历史启发最优步，"
         "首支即确立紧边界，其余 b - 1 支各看 1 个子节点即触发剪枝，总节点数降至 <b>O(b^{d/2})</b>。")],
      [P("验证：b = 10, d = 8 时，朴素 Minimax 需 10⁸ 节点，理想排序 α-β 仅约 2 × 10⁴ 节点。")]),
     ("第三步：为何不可直接与普通记忆化混用",
      [P("触发剪枝时返回的是真实值的上界或下界而非精确值，直接写入普通缓存会污染后续以不同窗口访问同一状态的查询。"
         "因此要么对小状态 DAG 做无剪枝精确记忆化，要么使用带 EXACT/LOWER/UPPER 标志位的置换表。")],
      [P("验证：在 n, m ≤ 10 的一双木棋中，合法轮廓线仅 C(20, 10) = 184,756 个，直接精确记忆化既 10 ms 通过又零风险。")])],
    [P("结论：α-β 剪枝靠 [α, β] 窗口与走法排序实现 O(b^{d/2}) 无损加速；工程上须把「精确记忆化」与「无缓存 α-β 剪枝」清晰隔离或升级置换表。")],
    cover="覆盖：无损证明 / 走法排序 / 置换表陷阱",
    think=[
        ("把 Alpha-Beta 剪枝与「普通记忆化数组 memo[state] = val」直接拼在一起，为什么常常会导致 WA？应该怎么解决？",
         "结论：因为触发剪枝时返回的值只是真实博弈值的上界或下界，并非精确值，直接写入缓存会污染后续以不同 [α, β] 窗口访问同一状态的查询。理由：假设状态 s 的真实值是 7，但在窗口 [10, 20] 下触发剪枝提前返回了 10（或返回 6 表示 <= 6），若直接把该值存作 memo[s]，以后另一条路径以窗口 [0, 8] 访问 s 时就会读到错误缓存。正确做法要么在状态数可控的 DAG 中直接做无剪枝精确记忆化（保证每个状态只算一次），要么实现带标志位（EXACT / LOWERBOUND / UPPERBOUND）的置换表（Transposition Table）。常见错路：既想蹭记忆化又想加 break 剪枝，结果小样例碰巧通过、大数据随机 WA。"),
    ],
))

SEC.append(WALK(
    "一双木棋：轮廓线状态压缩与对抗搜索（附 Alpha-Beta 剪枝对照）",
    [P('例题 · [九省联考 2018] 一双木棋 chess · <a href="https://www.luogu.com.cn/problem/P4363" target="_blank" rel="noopener">洛谷 P4363</a> <span class="badge diff">省选-</span> —— n × m（n, m ≤ 10）棋盘，菲菲先手与牛牛轮流在「上方和左方已填满」的空格落子，分别得 a[i][j]、b[i][j] 分，求双方最优下的最终分差（菲菲 − 牛牛）。'),
     C("输入：\n2 3\n2 7 3\n9 1 2\n3 7 2\n2 3 1\n\n输出：\n2", "样例")],
    [("① 阶梯轮廓线的 n + m 位二进制编码",
      [P("已占格构成左上对齐阶梯，从左下 (n, 0) 到右上 (0, m) 的边界共 n 步向上（位 1）和 m 步向右（位 0），总长 n + m ≤ 20。"
         "连续两位 <code>b0 == 1 &amp;&amp; b1 == 0</code> 即合法落子拐角，落子等价于翻转这两位（10 → 01）。"),
       C("int r = n, c = 0;\n"
         "for (int k = 0; k < n + m - 1; ++k) {\n"
         "    int b0 = (mask >> k) & 1, b1 = (mask >> (k + 1)) & 1;\n"
         "    if (b0 == 1) --r; else ++c;\n"
         "    if (b0 == 1 && b1 == 0) {\n"
         "        int nxt = mask ^ (1 << k) ^ (1 << (k + 1)); // 落在 (r, c)\n"
         "    }\n"
         "}", "轮廓线拐角扫描"),
       DIAG("flow", cap="带 α-β 剪枝或精确记忆化的对抗搜索执行流程", items=[
           "编码当前棋盘轮廓线 mask（n 个 1 与 m 个 0）",
           {"q": "mask == END_MASK（棋盘已满）？", "yes": "返回终局差值 0", "no": "扫描轮廓线所有 10 拐角"},
           {"q": "当前是菲菲回合（MAX 层）？", "yes": "val = max(val, dfs(nxt) + a[r][c])，更新 α", "no": "val = min(val, dfs(nxt) - b[r][c])，更新 β"},
           {"q": "纯搜索模式下 β <= α？（或记忆化模式下搜完全部拐角）", "yes": "触发剪枝提前 break / 存入精确缓存", "no": "继续下一可落子拐角"},
           "返回最优分差",
       ])],
      [P("先按 b0 移动 (r, c) 再判断 <code>b0 == 1 &amp;&amp; b1 == 0</code>，此时 (r, c) 恰好是拐角包夹的 0-indexed 格子；且每次 10→01 使逆序对 +1，mask 唯一确定当前轮到谁。")]),
     ("② 精确记忆化完整程序（P4363 满分版）",
      [P("可达轮廓线仅 C(20, 10) = 184,756 个，用独立 <code>vis[1 &lt;&lt; 20]</code> 做无剪枝精确记忆化，仅占 5 MB 且 10 ms 级通过。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int INF = 0x3f3f3f3f;
int n, m, end_mask;
int a[12][12], b[12][12];
int memo[1 << 20];
unsigned char vis[1 << 20];

int dfs(int mask, bool isMax) {
    if (mask == end_mask) return 0;
    if (vis[mask]) return memo[mask];
    int best = isMax ? -INF : INF;
    int r = n, c = 0;
    for (int k = 0; k < n + m - 1; ++k) {
        int b0 = (mask >> k) & 1;
        int b1 = (mask >> (k + 1)) & 1;
        if (b0 == 1) --r;
        else ++c;
        if (b0 == 1 && b1 == 0) {
            int nxt = mask ^ (1 << k) ^ (1 << (k + 1));
            int val = dfs(nxt, !isMax) + (isMax ? a[r][c] : -b[r][c]);
            best = isMax ? max(best, val) : min(best, val);
        }
    }
    vis[mask] = 1;
    return memo[mask] = best;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j)
            cin >> a[i][j];
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j)
            cin >> b[i][j];
    int start_mask = (1 << n) - 1;
    end_mask = start_mask << m;
    cout << dfs(start_mask, true) << '\n';
    return 0;
}''', "洛谷 P4363 完整代码")],
      [P("分差可能为 0 或负，必须用独立 <code>vis[mask]</code> 判访问。时间 O((n+m)·C(n+m, n))，空间 O(2^{n+m})。")]),
     ("③ 通用 Alpha-Beta 剪枝对照模板（面向无缓存对抗搜索）",
      [P("遇到状态无法压缩的大规模博弈树（如限深棋类）时，去掉普通缓存，改为传递 <code>(alpha, beta)</code> 窗口并提前 break："),
       C("int dfs_ab(int mask, int alpha, int beta, bool isMax) {\n"
         "    if (mask == end_mask) return 0;\n"
         "    int r = n, c = 0;\n"
         "    for (int k = 0; k < n + m - 1; ++k) {\n"
         "        int b0 = (mask >> k) & 1, b1 = (mask >> (k + 1)) & 1;\n"
         "        if (b0 == 1) --r; else ++c;\n"
         "        if (b0 == 1 && b1 == 0) {\n"
         "            int nxt = mask ^ (1 << k) ^ (1 << (k + 1));\n"
         "            if (isMax) alpha = max(alpha, dfs_ab(nxt, alpha, beta, false) + a[r][c]);\n"
         "            else       beta  = min(beta,  dfs_ab(nxt, alpha, beta, true)  - b[r][c]);\n"
         "            if (beta <= alpha) break; // 窗口闭合，安全剪枝\n"
         "        }\n"
         "    }\n"
         "    return isMax ? alpha : beta;\n"
         "}", "Alpha-Beta 剪枝对照写法")],
      [P("牢记工程分界：状态数 ≤ 10⁶ 可整数编码 → 精确记忆化；大状态树搜 → Alpha-Beta 剪枝 + 启发排序。")])],
    [P("竞赛用法：阶梯落子必想 n + m 位轮廓线压缩；对抗搜索先估算合法状态总数，再清晰选型精确记忆化或 α-β 剪枝。")],
    cover="覆盖：洛谷 P4363 / 轮廓线状压 / Alpha-Beta 剪枝",
    tags=["模型：轮廓线对抗搜索", "O(C(n+m,n)·(n+m))", "坑：剪枝污染缓存"],
    think=[
        ("在一双木棋的轮廓线编码中，为什么 n + m <= 20 看似有 2^20 = 1,048,576 种编码，实际可达状态却只有 184,756 个？这在时间与空间上分别有什么意义？",
         "结论：因为合法轮廓线必须恰好包含 n 个 1（向上步）与 m 个 0（向右步），所以可达状态数被严格限制为组合数 C(n + m, n) <= C(20, 10) = 184,756。理由：空间上我们直接开 2^20 的定长数组（约 5 MB）换取 O(1) 哈希免冲突；而时间上记忆化递归只会真正访问那 18.4 万个合法状态，不会触碰其余 86 万个非法编码。常见错路：看到 20 位就按 2^20 乘上转移数误以为会超时，或者用 unordered_map 导致巨大常数反而变慢。"),
    ],
))

# ================================================================ 主题 2：博弈论总览与反常规则（Anti-Nim / SJ 定理）
SEC.append(INTRO(
    "全套博弈论模型总览与反常规则（SJ 定理）",
    what=[P("将第 89–93 节的全部博弈工具按「规则是否对称」「能否拆成独立子游戏」「终局是否反常（取最后者输）」收束为一张实战决策表，"
            "并补齐反常规则（Misère Play）的通用 <b>SJ 定理</b>。")],
    can=[L([
        "读题 30 秒内完成模型定位：闭式三博弈 / SG 家族 / SJ 反常博弈 / 区间与状压 DP / 对抗搜索；",
        "用 SJ 定理 O(n) 判定任意标准 Anti-Nim 与 Anti-SG 游戏的胜负。",
    ])],
    frame=[
        T(["模型类别", "典型规则特征", "核心判据 / 算法", "代表例题"], [
            ["Bash / Wythoff / Fibonacci", "单堆限步、两堆同取、至多取上次 2 倍", "模 (m+1) / ⌊kφ⌋ / 齐肯多夫分解", "P2252、P4018、P6487"],
            ["标准 Nim &amp; SG 函数", "多独立子游戏之和，无操作者输", "SG(x)=mex，总局面 ⊕SG(x) ≠ 0", "P2197、P2148"],
            ["Anti-Nim / Anti-SG（SJ 定理）", "取最后一颗者输（反常规则）", "全 ≤1 异或为 0，或有 &gt;1 且异或非 0", "P4279"],
            ["阶梯 Nim / Multi-SG / 树上删边", "逐级搬运、分裂成多堆、砍树枝", "奇数层异或 / 分裂异或 mex / ⊕(SG(v)+1)", "P3480、P3185、AT_agc017_d、P3235"],
            ["区间 / 状压博弈 DP", "两端取物、阶梯轮廓线、无环中等状态", "平衡值区间 DP / 状压记忆化", "P2599、P4363"],
            ["博弈树 Minimax + α-β 剪枝", "不对称追逃、得分差、大规模对抗搜索", "MAX/MIN 交替回传 + α-β 剪枝 + 启发排序", "P4576、P4363"],
        ]),
        C("bool anti_sg_win(const vector<int>& sgs) {\n"
          "    int x = 0, mx = 0;\n"
          "    for (int g : sgs) { x ^= g; mx = max(mx, g); }\n"
          "    return (mx > 1 && x != 0) || (mx <= 1 && x == 0);\n"
          "}", "SJ 定理通用判据骨架"),
    ],
    cover="覆盖：博弈论总览 / 选型决策 / SJ 定理",
))

SEC.append(DERIVE(
    "Anti-Nim 与 SJ 定理的分界推导",
    [P("问题：把常规 Nim 改为「取走最后一颗石子者输」后，为什么不能简单把常规 Nim 的胜负结论直接取反？")],
    [("第一步：反例 (2, 2) 与充裕堆的控制权",
      [P("两堆 (2, 2) 在常规 Nim 中先手败；在 Anti-Nim 中先手无论改成 (2, 1) 还是 (2, 0)，后手分别改成 (1, 1) 或 (1, 0) 都会让先手拿到最后一颗而败！"
         "原因是只要存在至少一堆 &gt; 1，先手在异或和非 0 时既能维持异或为 0，又能在只剩最后一堆 &gt; 1 时自主选择把它取成 1 还是 0，精准控制剩余全 1 堆的奇偶性。")],
      [P("验证：存在 &gt; 1 堆时，胜负与常规 Nim 完全一致（异或和非 0 先手胜）。")]),
     ("第二步：全 ≤ 1 堆的奇偶反转与一般 Anti-SG 推广",
      [P("当所有堆都 ≤ 1 时，每步被迫拿走 1 堆，1 的个数为偶数（即 <code>xsum == 0</code>）时最后一颗归后手，先手胜。"
         "贾志豪的 <b>SJ 定理</b> 将此结论推广至一般 Anti-SG：全局 SG 异或和非 0 且存在子游戏 SG &gt; 1，或异或和为 0 且所有子游戏 SG ≤ 1 时先手必胜。")],
      [P("验证：样例 [3, 5, 1] 有 &gt; 1 且异或为 7 ≠ 0 → 先手胜；[1] 全 ≤ 1 且异或为 1 ≠ 0 → 后手胜。")])],
    [P("结论：Anti-Nim / Anti-SG 遵循口诀「有大于 1 看非零，全不超 1 看为零」，切忌盲目把常规 Nim 结果取反。")],
    cover="覆盖：Anti-Nim 证明 / SJ 定理推广",
))

SEC.append(WALK(
    "用法 · 博弈模型总览落地：Anti-Nim（反尼姆）与 SJ 定理判定",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4279" target="_blank" rel="noopener">洛谷 P4279 [SHOI2008] 小约翰的游戏</a> <span class="badge diff">提高+</span> —— T 组数据，n ≤ 50 堆石子（a_i ≤ 5000），每次任取一堆正数颗，取走最后一颗者输，输出胜者 John 或 Brother。'),
     C("输入：\n2\n3\n3 5 1\n1\n1\n\n输出：\nJohn\nBrother", "样例")],
    [("① 同步统计异或和与 > 1 标记",
      [P("边读入边计算异或和 <code>xsum</code>，并用 <code>has_gt1</code> 记录是否存在石子数 &gt; 1 的堆，按 SJ 判据一行得出结果。"),
       C("int xsum = 0;\n"
         "bool has_gt1 = false;\n"
         "for (int i = 0; i < n; ++i) {\n"
         "    int v; cin >> v;\n"
         "    xsum ^= v;\n"
         "    if (v > 1) has_gt1 = true;\n"
         "}\n"
         "bool win = has_gt1 ? (xsum != 0) : (xsum == 0);", "Anti-Nim 判定片段")],
      [P("审题时务必圈出终局规则是 Normal Play 还是 Misère Play，再确认是否存在 &gt; 1 堆。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n;
        cin >> n;
        int xsum = 0;
        bool has_gt1 = false;
        for (int i = 0; i < n; ++i) {
            int v;
            cin >> v;
            xsum ^= v;
            if (v > 1) has_gt1 = true;
        }
        bool win = has_gt1 ? (xsum != 0) : (xsum == 0);
        cout << (win ? "John\n" : "Brother\n");
    }
    return 0;
}''', "洛谷 P4279 完整可编译代码")],
      [P("时间 O(Tn)，空间 O(1)。样例 [3,5,1] 输出 John，[1] 输出 Brother。")])],
    [P("竞赛用法：反常独立和博弈先检查是否满足 SJ 定理前提（全部子游戏结束才算终局），切忌直接对常规 Nim 取反。")],
    cover="覆盖：Anti-Nim / SJ 定理 / 洛谷 P4279",
    tags=["模型：Anti-Nim / SJ", "O(Tn)", "坑：盲目把 Nim 取反"],
    think=[
        ("如果一个反常博弈（最后操作者输）的规则是：有若干独立子游戏，但某个子游戏允许在一步之内从 SG = 0 转移到 SG > 0 吗？SJ 定理成立的前提是什么？",
         "结论：SG = 0 的状态本就无法转移到 SG = 0，但可以转移到 SG > 0；SJ 定理严格要求「任意 SG = 0 的终局状态没有后继，且对任意非终局但 SG = 0 的状态，其存在至少一步转移仍受单步逻辑制约」。实际上，若某子游戏存在 SG = 0 的非终局状态，只要把所有非零 SG 堆的判定放进完整 SJ 条件中（特别是注意单堆全 0 时直接先手胜），在标准 ICG（每个独立子游戏终局 SG 均为 0）下 SJ 定理完全成立。常见错路：遇到带全局停机限制（只要有一堆空就立刻结束）的题目也硬套 SJ 定理，忽略了「所有子游戏全部结束才算终局」的前提。"),
    ],
))

# 对比图
SEC.append(DIAG(
    "compare",
    cap="ICG 数学判据 vs 博弈树对抗搜索的最终选型对照",
    left=("ICG 数学判据（Bash / Wythoff / SG 家族）", [
        "规则对称（双方合法操作集合完全相同）",
        "只问胜负或最优第一步，不涉及得分差与步数极值",
        "支持多子游戏异或拆分，复杂度多为 O(1) ~ O(n)",
        "代表：Nim、阶梯 Nim、Multi-SG、Colon 定理、SJ 定理",
    ]),
    right=("博弈树搜索与 DP（Minimax / α-β / 区间博弈）", [
        "允许双方规则不对称、带权重得分或最优步数目标",
        "状态间高度耦合，无法拆分成独立子游戏求异或",
        "小状态用状压/区间记忆化，大树用 α-β 剪枝 + 启发排序",
        "代表：P4576 棋盘游戏、P4363 一双木棋、P2599 区间博弈",
    ]),
))

# 易错与动手复现
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（Alpha-Beta 剪枝与普通记忆化混用）：</b>触发 <code>beta &lt;= alpha</code> 剪枝时返回的只是上下界而非精确值，直接写入无标志位缓存会造成隐蔽 WA。",
    "<b>错 2（轮廓线坐标偏置错位）：</b>扫描二进制轮廓线时，需先按当前位 <code>b0</code> 移动坐标 <code>(r, c)</code> 再判定 <code>b0 == 1 &amp;&amp; b1 == 0</code>，若先判定再移动会导致行列坐标整体错偏一格。",
    "<b>错 3（把 Anti-Nim 当成常规 Nim 取反）：</b>仅在全部堆数 &lt;= 1 时胜负与常规 Nim 相反；只要存在任意一堆 &gt; 1，胜负判据与常规 Nim 完全相同！",
    "<b>错 4（盲目对所有博弈套模板而忽略博弈分析）：</b>如挑战 1（三国游戏）中对手策略是固定贪心而非完美对抗，不需要建博弈树，直接分析对手必堵项就能 O(n² log n) 解决。",
]))

SEC.append(REPRO(
    "分别用「精确记忆化」与「纯 Alpha-Beta 剪枝（不带记忆化）」跑 5 × 5 的 P4363 随机棋盘，统计两者的递归调用次数并核对输出是否完全一致。",
    "整理一份属于自己的「博弈论 10 分钟速查卡」，把第 140 节和第 89、91–93 节的 8 类模型判据与适用前提手写在一页纸上。",
))

# 数学补给
M = MATH("Alpha-Beta 剪枝的 O(b^{d/2}) 节点数估算与轮廓线组合计数", [
    P("<b>最优排序下的节点数推导：</b>设博弈树均匀分支因子为 b、深度为 d。在理想排序下，每个 MAX 节点的第一棵子树必须完全搜索以确立最优 α，其余 b - 1 棵子树（MIN 节点）均只需查看它们的第 1 个子节点就能触发 β &lt;= α 剪枝。设深度为 d 的满搜索节点数为 T(d)，则递推满足 T(d) = T(d - 1) + (b - 1) · T(d - 2)（简化模型），特征根约为 √b，严格解析解为 b^{⌈d/2⌉} + b^{⌊d/2⌋} - 1 = O(b^{d/2})。"),
    P("<b>轮廓线状态数与内存：</b>在 n × m 网格中，合法阶梯轮廓线一一对应从 (n, 0) 到 (0, m) 的单调网格路径，数量为 C(n + m, n)。当 n = m = 10 时，C(20, 10) = 184,756；直接开辟长度为 2^20 = 1,048,576 的 int 缓存与 byte 标记数组共占用 5 MB 内存，完全满足 128 MB 空间限制。"),
])

# 自测清单
CHECK = [
    "能手动演示一棵 3 层博弈树的 α/β 更新与剪枝过程，并解释为什么走法排序能把复杂度降到 O(b^{d/2})。",
    "能讲清为什么普通记忆化不能与 Alpha-Beta 剪枝直接混用，以及轮廓线编码如何把 10 × 10 棋盘压进 20 位整数。",
    "能不翻笔记复述全套博弈论选型框架（闭式三博弈、SG/阶梯/Multi-SG/Colon/SJ、博弈树 Minimax 与 α-β 剪枝）。",
]

# 挑战题 1 与挑战题 2
CH1 = CH(
    "[NOIP2010 普及组] 三国游戏", "P1199", "普及/提高-", "https://www.luogu.com.cn/problem/P1199",
    [P("有偶数位武将 n（4 &lt;= n &lt;= 500），任意两位武将之间有一个互不相同的正整数默契值 w[i][j]。你（先手）与计算机轮流挑选尚未被选的武将直到分完。计算机采用固定贪心策略：每次挑选能拆散你当前已选武将与剩余自由武将中默契值最大组合的那位武将。最终双方比较各自手中任意一对武将的最大默契值。判断你能否必胜；若能，输出 1 和你能保证拿到的最大默契值。")],
    sample="输入：\n6\n5 28 16 29 27\n23 3 20 1\n8 32 26\n33 11\n12\n\n输出：\n1\n32",
    hint=[
        "对手不是全知博弈树，而是固定的贪心破坏策略：你选了武将 x 后，计算机一定会立刻抢走与 x 默契值最大的那位武将 y。",
        "既然每行的最大值都一定被计算机抢走，你能稳稳拿到哪一个值？计算机又能否拿到比你所有次大值之最大值更高的组合？",
    ],
    idea=[
        "对于任意武将 i，将它与其他 n - 1 位武将的默契值从大到小排序。只要你先选武将 i，计算机必然抢走排第 1 的伙伴，于是你下一手一定能拿到排第 2 的伙伴（即第 i 行的次大值）。",
        "记 M = max_i {第 i 行次大值}，假设它在第 u 行由 (u, v) 达成。你第一步直接选 u，计算机抢走 u 的最大伙伴 w，你第二步抢下 v 即可锁定 M！",
        "反证计算机绝不可能凑出严格大于 M 的组合：若计算机某对武将 (x, y) 默契值大于 M，说明 x 与 y 在各自的行里都必是第一大（否则其中至少一行的次大值就会 &gt;= w[x][y] &gt; M，与 M 最大矛盾）；但计算机永远只在「拆你最大组合」时才被动拿武将，它绝不可能同时主动凑齐一对互为行最大值的组合，因此先手必胜（恒输出 1）且最优答案就是所有行次大值的最大值。",
        "时间复杂度 O(n² log n)（或 O(n²) 线性扫最大与次大），空间复杂度 O(n²)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<vector<int>> w(n + 1, vector<int>(n + 1, 0));
    for (int i = 1; i <= n - 1; ++i) {
        for (int j = i + 1; j <= n; ++j) {
            int val;
            cin >> val;
            w[i][j] = w[j][i] = val;
        }
    }
    int ans = 0;
    for (int i = 1; i <= n; ++i) {
        sort(w[i].begin() + 1, w[i].begin() + n + 1);
        ans = max(ans, w[i][n - 1]);
    }
    cout << 1 << '\n' << ans << '\n';
    return 0;
}''',
    explain=[
        ("w[i][j] = w[j][i] = val;", "题目只给出上三角矩阵，必须对称补全整个 n × n 矩阵再找每行次大值"),
        ("w[i][n - 1]", "升序排序后下标 n 是最大值，下标 n - 1 恰好是该行次大值"),
    ],
    pitfalls=[
        "忘记对称赋值 w[j][i] = val，只对上三角求次大值，会漏掉排在前面的武将与后面武将的配对。",
        "受惯性影响强行去写博弈搜索，忽略了本题对手策略是确定贪心这一关键条件。",
    ],
)

CH2 = CH(
    "[SDOI2009] E&D", "P2148", "提高+", "https://www.luogu.com.cn/problem/P2148",
    [P("共 T 组数据（T &lt;= 20），每组有偶数堆石子 N（N &lt;= 2 × 10^4），两两分成 N / 2 组，第 i 组的两堆石子数量分别为 a_i, b_i（1 &lt;= a_i, b_i &lt;= 2 × 10^9）。每次操作任选一组，丢弃其中一堆，并将另一堆（石子数须 &gt;= 2）拆分成两堆非空石子作为该组新的两堆。无法操作者输。先手必胜输出 YES，否则输出 NO。")],
    sample="输入：\n2\n4\n1 2 1 3\n2\n1 1\n\n输出：\nYES\nNO",
    hint=[
        "N / 2 组之间互不干扰，总 SG 值等于各组 SG(a, b) 的异或和；但 a, b 高达 2 × 10^9，无法直接递推。",
        "写个小暴力程序打出 1 <= a, b <= 16 的 SG(a, b) 表，把 (a - 1) 和 (b - 1) 写成二进制，观察 SG(a, b) 与最低位 0 的关系。",
    ],
    idea=[
        "每组 (a, b) 是一个独立子游戏：终局 (1, 1) 的 SG 值为 0；对任意 (a, b)，后继是把 a 拆成 (x, a - x) 或把 b 拆成 (y, b - y)。",
        "小范围打表可得：SG(1,1)=0, SG(1,2)=1, SG(1,3)=0, SG(2,3)=2, SG(1,4)=2, SG(4,5)=3... 将坐标减 1 后对比二进制按位或 <code>x = (a - 1) | (b - 1)</code>，可以归纳证明 SG(a, b) 恰好等于 x 二进制表示中<b>最低位 0 所在的位置</b>（即末尾连续 1 的个数）！",
        "直观证明：记 f(a, b) 为 (a - 1) | (b - 1) 末尾连续 1 的个数。若第 k 位是 0 而低 k 位全是 1，可把其中非 0 的数减 1 并按位拆成任意低位组合以覆盖 0..k-1 全部 SG 值，且无法拆出两个低 k 位同时覆盖全 1 的组合使新值为 k。",
        "单组求 SG 仅需 O(log a)（至多 31 次右移），总时间复杂度 O(TN log V)，空间 O(1)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int calc_sg(int a, int b) {
    unsigned int x = (unsigned int)(a - 1) | (unsigned int)(b - 1);
    int sg = 0;
    while (x & 1u) {
        x >>= 1;
        ++sg;
    }
    return sg;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n;
        cin >> n;
        int xsum = 0;
        for (int i = 0; i < n; i += 2) {
            int a, b;
            cin >> a >> b;
            xsum ^= calc_sg(a, b);
        }
        cout << (xsum ? "YES\n" : "NO\n");
    }
    return 0;
}''',
    explain=[
        ("unsigned int x = (a - 1) | (b - 1);", "减 1 后做按位或，使用无符号整型避免最高位右移符号扩展问题"),
        ("while (x & 1u) { x >>= 1; ++sg; }", "统计二进制末尾连续 1 的个数，即最低位 0 的下标（0-indexed）"),
        ("for (int i = 0; i < n; i += 2)", "输入给出的是总堆数 n（偶数），每次读入一对 (a, b)"),
    ],
    pitfalls=[
        "忘记把 a 和 b 先减 1 再按位或，导致 SG 表整体错位。",
        "误把输入中的 N 当成「组数」读入 2N 个数，实际 N 是「总堆数」（共 N/2 组）。",
    ],
)

LESSONS = [LESSON(
    143, "Alpha-Beta 剪枝与博弈论模型总览",
    "掌握 Alpha-Beta 剪枝的区间传递、走法排序、轮廓线对抗搜索及全套博弈论模型的实战选型框架。",
    75, ["Alpha-Beta剪枝", "对抗搜索", "博弈总览"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · Alpha-Beta 剪枝与博弈论总览", "《算法竞赛进阶指南》博弈论综合复习"],
)]
