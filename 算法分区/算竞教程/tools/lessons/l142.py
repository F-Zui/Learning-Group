# -*- coding: utf-8 -*-
"""第 142 节 · 博弈树与极大极小搜索（Minimax）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 本节概述
SEC.append(P(
    "当博弈不再满足公平组合游戏假设——例如双方走法不对称、目标是最大化净得分差或最优化追逃步数时，SG 异或和不再适用。"
    "本节围绕两大主题展开：一是通用求解引擎<b>博弈树与记忆化极大极小搜索（Minimax）</b>（含带环追逃的步数分层破环）；"
    "二是在大规模博弈树上利用<b>主动权剪枝（欧几里得博弈）</b>跳过整棵子树。"
))
SEC.append(Q(
    "零和博弈中，先手每一步都在后继中选最大值（MAX），后手每一步都在后继中选最小值（MIN），交替回传即得博弈树精确值。"
))

# ================================================================ 主题 1：博弈树与记忆化 Minimax
SEC.append(INTRO(
    "博弈树与极大极小搜索（Minimax）",
    what=[P("将两人轮流行动、信息公开的零和博弈展开为<b>博弈树</b>：叶节点标注先手视角的终局收益 V(s)（胜负、分差或步数），"
            "非叶节点按回合交替取后继最大（MAX 层）或最小（MIN 层）回传。")],
    can=[L([
        "精确求解无环 DAG 得分博弈（直接记忆化 f[state]）；",
        "通过把步数 step 纳入状态展开为分层 DAG，精确求解有环棋盘追逃步数博弈；",
        "对超大规模棋类可配合固定深度截断与启发式估价函数 eval(s) 近似决策。",
    ])],
    frame=[
        DIAG(
            "btree",
            cap="MAX / MIN 交替博弈树回传得分示意（叶节点为先手最终净得分）",
            root={
                "t": "MAX: 3",
                "kids": [
                    {"t": "MIN: 3", "e": "选左", "kids": [
                        {"t": "叶: 3"},
                        {"t": "叶: 5"},
                    ]},
                    {"t": "MIN: 2", "e": "选右", "kids": [
                        {"t": "叶: 2"},
                        {"t": "叶: 9"},
                    ]},
                ],
            },
            note="右子树虽有最高分 9，但若先手走右，后手（MIN）必选 2；因此先手（MAX）选左支稳拿 3 分。",
        ),
        C("// 先手回合（MAX 层）：V(s) = max_{t ∈ Next(s)} V(t)\n"
          "// 后手回合（MIN 层）：V(s) = min_{t ∈ Next(s)} V(t)", "Minimax 递推方程"),
        T(["状态图结构", "求解策略", "典型场景"], [
            ["无环 DAG（步数严格递增）", "直接记忆化 f[state]，无需记步数", "取石子、填格子（如 P4363 一双木棋）"],
            ["有环图且已知最优步数上界 K", "步数纳入状态 f[step][state]，step &gt; K 截断返回 INF", "棋盘追逃（如 P4576 棋盘游戏）"],
            ["有环图且只判胜负/平局", "逆向拓扑 BFS（Retrograde Analysis），未入队即平局", "象棋残局、网格追逃判平局"],
        ]),
    ],
    cover="覆盖：博弈树 / Minimax 方程 / 破环策略",
    think=[
        ("有人把 Minimax 写成统一的 Negamax（负极大值）形式：V(s) = max_{t} (-V(t))，这种写法在什么条件下等价于标准 Minimax？",
         "结论：仅当博弈严格零和且收益值对双方呈相反数对称（即先手得 +v 等价于后手得 -v）时才完全等价。理由：在得分差博弈（如 P4363，先手得分减后手得分）中，交换视角恰好把分差取反，因此 min(f) = -max(-f)，Negamax 能省去一半代码分支；但在步数追逃博弈（如 P4576）中，目标值「总步数」对双方同号（先手要最大化总步数，后手要最小化总步数，不存在取反含义），若强行加负号会破坏步数累加语义。常见错路：在步数类博弈中套用 Negamax 模板导致步数相抵出错。"),
    ],
))

SEC.append(DERIVE(
    "从博弈树交替回传到有环追逃的步数分层截断",
    [P("问题：朴素展开博弈树是指数级的 O(b^d)，而且棋盘追逃中棋子可以来回兜圈形成状态环，直接记忆化会死循环，怎么安全求解？")],
    [("第一步：状态重叠合并与步数分层破环",
      [P("不同走法顺序常到达同一局面，记忆化可把复杂度压至「状态总数 × 转移数」。"
         "若状态图有环且已知最优步数上界 K，把已走步数 <code>step</code> 加入状态（<code>f[step][state]</code>）：每次转移 step 严格 +1，有环图瞬间展开为分层 DAG，彻底消除环路。")],
      [P("验证：在 P4576 中，step 奇偶性同时唯一决定当前执棋方，连回合标记维都可以省掉。")]),
     ("第二步：截断值 INF 的极值方向校验",
      [P("当 <code>step &gt; K</code> 触发截断时，返回值必须与必胜/必败双方的优化方向一致：追捕方（MIN）希望步数尽量小、逃跑方（MAX）希望步数尽量大，故超界返回 <code>+INF</code>，逼迫 MIN 层主动避开超时分支，从而导出真实最短抓捕步数。")],
      [P("验证：若使用 <code>short</code> 压缩内存，INF 须留足加法余量（如取 10000 并对 <code>best + 1</code> 钳位），避免 32767 + 1 溢出变负。")])],
    [P("结论：无环小状态直接记忆化 Minimax；有环步数博弈按上界 K 做步数分层截断并校准 INF 方向，即可 O(K · 状态数 · 转移数) 精确求解。")],
    cover="覆盖：记忆化 Minimax / 步数分层破环",
    think=[
        ("在带环的棋盘追逃题（如 P4576）中，如果把 step > 3*n 时的截断返回值从 INF 误写成 0，会导致什么后果？",
         "结论：白棋（逃跑方）不会想走长路，而黑棋（追捕方）反而会故意拖满 3n 步去骗取返回值 0，彻底算错答案。理由：在追逃步数博弈中，黑棋是 MIN 层，目标是用尽可能少的步数抓到白棋；如果超步数返回 0（比任何正步数都小），MIN 层就会把「拖延超时」当成最优解疯狂选择，导致结果永远输出 0 或严重偏小！设为 +INF 后，MAX 层（白棋）乐于逃跑超时，而 MIN 层（黑棋）必然尽力回避 +INF，从而逼出真实的最短抓捕步数。常见错路：随手写 return 0 截断边界，未核对截断值对 MAX 和 MIN 的导向。"),
    ],
))

SEC.append(WALK(
    "棋盘游戏：有环追逃的步数分层记忆化 Minimax",
    [P('例题 · [CQOI2013] 棋盘游戏 · <a href="https://www.luogu.com.cn/problem/P4576" target="_blank" rel="noopener">洛谷 P4576</a> <span class="badge diff">省选-</span> —— n × n（n ≤ 20）棋盘上白先手每次走 1 格、黑后手每次走 1 或 2 格，走到对方格吃子获胜；必胜方求最少步、必败方求最多步，输出胜方与总步数。'),
     C("输入：\n2 1 1 2 2\n\n输出：\nBLACK 2", "样例")],
    [("① 首步吃子特判与 3n 步数分层边界",
      [P("初始曼哈顿距离为 1 时白棋 1 步直接吃子（输出 <code>WHITE 1</code>）；否则黑棋机动性更强必胜，且最坏总步数不超过 3n（≤ 60）。"
         "两棋重合瞬间：偶数 step 说明上一步黑吃白，返回 0；奇数 step 说明上一步白吃黑，返回 INF 让黑棋 MIN 层回避。"),
       C("if (abs(r1 - r2) + abs(c1 - c2) == 1) {\n"
         "    cout << \"WHITE 1\\n\";\n"
         "    return 0;\n"
         "}\n"
         "// 递归边界：if (step > 3 * n) return INF;\n"
         "// if (r1 == r2 && c1 == c2) return (step % 2 == 0) ? 0 : INF;", "胜负特判与重合边界"),
       DIAG("flow", cap="记忆化 Minimax 追逃搜索流程（P4576）", items=[
           "判断初始曼哈顿距离是否为 1，若是直接输出 WHITE 1",
           {"q": "step > 3 * n？", "yes": "返回 INF（防止白棋兜圈死循环）", "no": "继续检查重合终局"},
           {"q": "两棋子重合（r1 == r2 && c1 == c2）？", "yes": "偶数步黑吃白返回 0；奇数步白吃黑返回 INF", "no": "查记忆化表 f[step][r1][c1][r2][c2]"},
           {"q": "step % 2 == 0（白棋回合 / MAX 层）？", "yes": "枚举白棋 4 方向走 1 格，取所有子状态最大值 + 1", "no": "枚举黑棋 4 方向走 1 或 2 格，取所有子状态最小值 + 1"},
           "写入记忆化数组并返回结果",
       ])],
      [P("step 从 0 开始每步 +1，偶白奇黑自动确定执棋方；黑棋走 2 格时若第 1 格就是白棋，走 1 格已吃子返回 0，无需额外判阻挡。")]),
     ("② MAX/MIN 记忆化转移与 short 内存压缩",
      [P("白棋层从 <code>best = 0</code> 取 max，黑棋层从 <code>best = INF</code> 取 min，结果用 <code>min&lt;short&gt;(INF, best + 1)</code> 钳位。数组开 <code>short f[63][21][21][21][21]</code> 仅占约 24 MB。"),
       C("short &res = f[step][r1][c1][r2][c2];\n"
         "if (res != -1) return res;\n"
         "if (step % 2 == 0) { // 白棋 MAX\n"
         "    short best = 0;\n"
         "    for (int d = 0; d < 4; ++d) {\n"
         "        int nr = r1 + dx[d], nc = c1 + dy[d];\n"
         "        if (ok(nr, nc)) best = max(best, dfs(step + 1, nr, nc, r2, c2));\n"
         "    }\n"
         "    return res = min<short>(INF, best + 1);\n"
         "}", "MAX 层转移片段")],
      [P("用 <code>short</code>（INF = 10000）使数组体积减半、缓存命中率大幅提升，同时避免 <code>best + 1</code> 溢出。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const short INF = 10000;
const int dx[4] = {-1, 1, 0, 0};
const int dy[4] = {0, 0, -1, 1};

int n;
short f[63][21][21][21][21];

inline bool ok(int r, int c) {
    return r >= 1 && r <= n && c >= 1 && c <= n;
}

short dfs(int step, int r1, int c1, int r2, int c2) {
    if (step > 3 * n) return INF;
    if (r1 == r2 && c1 == c2) return (step % 2 == 0) ? 0 : INF;
    short &res = f[step][r1][c1][r2][c2];
    if (res != -1) return res;
    if (step % 2 == 0) {
        short best = 0;
        for (int d = 0; d < 4; ++d) {
            int nr = r1 + dx[d], nc = c1 + dy[d];
            if (ok(nr, nc)) {
                best = max(best, dfs(step + 1, nr, nc, r2, c2));
            }
        }
        return res = min<short>(INF, best + 1);
    } else {
        short best = INF;
        for (int len = 1; len <= 2; ++len) {
            for (int d = 0; d < 4; ++d) {
                int nr = r2 + dx[d] * len, nc = c2 + dy[d] * len;
                if (ok(nr, nc)) {
                    best = min(best, dfs(step + 1, r1, c1, nr, nc));
                }
            }
        }
        return res = min<short>(INF, best + 1);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int r1, c1, r2, c2;
    if (!(cin >> n >> r1 >> c1 >> r2 >> c2)) return 0;
    if (abs(r1 - r2) + abs(c1 - c2) == 1) {
        cout << "WHITE 1\n";
        return 0;
    }
    memset(f, -1, sizeof(f));
    cout << "BLACK " << dfs(0, r1, c1, r2, c2) << '\n';
    return 0;
}''', "洛谷 P4576 完整代码")],
      [P("时间 O(n⁵)（n = 20 实测约 50 ms），空间约 24 MB。样例 (2,1,1,2,2) 白走 1 步后黑 1 步吃掉，输出 BLACK 2。")])],
    [P("竞赛用法：不对称棋盘追逃或步数最优化博弈，走「步数上界分层 + 记忆化 Minimax」；关键是校准 INF 方向与控制高维数组内存。")],
    cover="覆盖：洛谷 P4576 / 记忆化 Minimax / 有环破环",
    tags=["模型：记忆化 Minimax", "O(n^5)", "坑：截断值符号与内存"],
    think=[
        ("在 P4576 的代码中，如果把数组 f 的类型改成 int，再把 step 上限写成 4 * n（81），内存会占用多少？会不会超限？",
         "结论：81 × 21^4 × 4 字节 ≈ 63 MB，虽未超常见的 128 MB，但缓存命中率明显下降、初始化 memset 时间也会翻倍。理由：21^4 = 194,481，乘以 81 约 1.575 × 10^7 个元素，每个 int 占 4 字节约 63 MB；而使用 short（2 字节）且将上界控制在 3n = 60 时，总数组仅 63 × 194,481 × 2 ≈ 24.5 MB，memset 与随机访存都要快得多。常见错路：开成 long long 或者额外多开一维 [2] 记录回合，导致内存直接飙升到 250 MB 以上而 MLE。"),
    ],
))

# ================================================================ 主题 2：博弈树主动权约简
SEC.append(INTRO(
    "博弈树的主动权剪枝（策略窃取与欧几里得博弈）",
    what=[P("在规模高达 10⁹ 的博弈树中无法逐态展开，但若某节点既能直达目标态 X，又能先走一步强迫对手唯一走向 X，"
            "则当前玩家掌握绝对主动权，该节点无需展开子树即可直接判为必胜态。")],
    can=[L([
        "O(log min(a, b)) 求解欧几里得博弈（两数轮流减较小数的正整数倍）；",
        "识别博弈树中的支配结构，把指数级搜索约简为对数级强制链。",
    ])],
    frame=[
        C("bool first_win(long long a, long long b) {\n"
          "    if (a < b) swap(a, b);\n"
          "    if (b == 0) return false;\n"
          "    if (a % b == 0 || a / b >= 2) return true;\n"
          "    return !first_win(b, a - b);\n"
          "}", "欧几里得博弈最小骨架"),
    ],
    cover="覆盖：策略窃取 / 主动权剪枝 / 欧几里得博弈",
))

SEC.append(DERIVE(
    "欧几里得博弈中 a >= 2b 必胜与 O(log n) 复杂度的推导",
    [P("问题：两正整数 (a, b) 可达 2 × 10⁹，每次从大数减去小数的正整数倍，为何不需要搜索所有倍数？")],
    [("第一步：a >= 2b 时的双路主动权（策略窃取）",
      [P("设 a &gt;= b &gt; 0，r = a mod b。若 r = 0 一步归零必胜；若 r &gt; 0 且 a &gt;= 2b，当前玩家既可直接走到 <code>X = (b, r)</code>，"
         "也可留一个 b 走到 <code>(b + r, b)</code>——而后者因 b + r &lt; 2b 迫使对手唯一走到 X！"
         "无论 X 是胜态还是败态，当前玩家总能把败态留给对手，故必胜，完全不必计算 X。")],
      [P("验证：(25, 7) 中 25/7 = 3 ≥ 2，先手可选 (7, 4) 或 (11, 7)（后手被迫去 (7, 4)），直接必胜。")]),
     ("第二步：b < a < 2b 的唯一强制转移",
      [P("当 a / b == 1 时，当前玩家只能走到 (b, a - b)，胜负直接取反。连续强制转移相当于辗转相减商全为 1 的情形，呈斐波那契级衰减，至多 O(log a) 步即终止。")],
      [P("验证：(24,15) → (15,9) → (9,6) → (6,3) 共 3 次强制转移，第 4 手后手整除获胜。")])],
    [P("结论：遇到 a % b == 0 或 a / b &gt;= 2 立即判当前玩家必胜；其余情形沿唯一后继推进，时间 O(log min(a, b))。")],
    cover="覆盖：主动权判定 / 欧几里得博弈推导",
))

SEC.append(WALK(
    "用法 · 博弈树的主动权剪枝（欧几里得博弈）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1290" target="_blank" rel="noopener">洛谷 P1290 欧几里德的游戏</a> <span class="badge diff">普及/提高-</span> —— C 组数据，两正整数 a, b ≤ 2×10⁹，Stan 先手与 Ollie 轮流从大数减去小数的正整数倍（结果 ≥ 0），先把某数减至 0 者胜，输出胜者。'),
     C("输入：\n2\n25 7\n24 15\n\n输出：\nStan wins\nOllie wins", "样例")],
    [("① 除法防溢出判定与强制步推进",
      [P("用 <code>a / b &gt;= 2</code> 代替 <code>a &gt;= 2 * b</code> 规避乘 2 溢出；若只需无栈开销，也可用 while 循环统计强制步数奇偶性。"),
       C("bool win = true;\n"
         "while (true) {\n"
         "    if (a < b) swap(a, b);\n"
         "    if (a % b == 0 || a / b >= 2) break;\n"
         "    a -= b;\n"
         "    win = !win;\n"
         "}", "迭代版强制步奇偶统计")],
      [P("只要 <code>a / b == 1</code> 就只有唯一合法步，每走一步胜负归属翻转一次，遇到整除或商 ≥ 2 立即锁定胜者。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

bool first_win(long long a, long long b) {
    if (a < b) swap(a, b);
    if (b == 0) return false;
    if (a % b == 0 || a / b >= 2) return true;
    return !first_win(b, a - b);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int C;
    if (!(cin >> C)) return 0;
    while (C--) {
        long long a, b;
        cin >> a >> b;
        cout << (first_win(a, b) ? "Stan wins\n" : "Ollie wins\n");
    }
    return 0;
}''', "洛谷 P1290 完整可编译代码")],
      [P("单组时间 O(log min(a, b))，空间 O(1)。样例 (25, 7) → Stan wins；(24, 15) → Ollie wins。")])],
    [P("竞赛用法：大数值博弈树优先检查「直达 X 与垫一步逼对手去 X」的主动权支配结构，一旦命中即可瞬间剪掉整棵子树。")],
    cover="覆盖：博弈树主动权剪枝 / 欧几里得博弈 / 洛谷 P1290",
    tags=["模型：博弈树约简", "O(C log n)", "坑：2*b 整数溢出"],
    think=[
        ("在欧几里得博弈中，最坏情况（递归步数最多）的输入 (a, b) 长什么样？为什么不会超过 100 步？",
         "结论：最坏输入是相邻的两个斐波那契数 (F_{k+1}, F_k)，在 2 × 10^9 以内最多只需约 45 步。理由：要让递归尽可能深，每一步都必须满足 a < 2b 且 b 不整除 a，即每次商恰好为 1，余数序列恰好反向构成最慢衰减的斐波那契数列 F_{k+1} → F_k → F_{k-1} → ...；由于 F_{46} > 2 × 10^9，总步数严格受 O(log_φ a) 限制。常见错路：误以为减法 a -= b 会退化成 O(a) 超时，忘记了只有 a < 2b 时才做减法。"),
    ],
))

# 对比图
SEC.append(DIAG(
    "compare",
    cap="博弈树中先手（MAX 层）与后手（MIN 层）转移规则对照",
    left=("先手回合（MAX 层）", [
        "目标：最大化博弈值 V(s)（高净得分 / 拖延步数）",
        "初值单位元：best = -INF（得分）或 0（步数）",
        "回传合并：best = max(best, child_val)",
        "剪枝直觉：一旦达到必胜值（如 +1），立刻提前返回",
    ]),
    right=("后手回合（MIN 层）", [
        "目标：最小化博弈值 V(s)（压低对手分 / 尽快抓捕）",
        "初值单位元：best = +INF",
        "回传合并：best = min(best, child_val)",
        "剪枝直觉：一旦对手某一步已能保底更高分，即可由下节 α-β 剪枝提前截断",
    ]),
))

# 易错与动手复现
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（MAX/MIN 初值写反）：</b>在 MAX 层把 best 初始化为 +INF、或在 MIN 层初始化为 0，导致 <code>max</code>/<code>min</code> 永远不被子状态更新。",
    "<b>错 2（有环图直接不带步数记忆化）：</b>状态转移允许来回兜圈时，不加步数维或未用逆向拓扑 BFS，会直接触发无限递归爆栈（RE）或算错循环状态。",
    "<b>错 3（截断值 INF 参与加法后溢出或误判）：</b>使用 <code>short</code> 存 INF = 32767 时，<code>best + 1</code> 会直接溢出成负数 -32768，让 MIN 层误以为找到了超短路径！应选安全值（如 short 用 10000，int 用 1e9）并钳位。",
    "<b>错 4（记忆化未区分「未计算」与「真实值为 0」）：</b>得分博弈中 0 分是完全合法的结果，绝不能用 0 表示「未访问」，必须单独开 <code>vis</code> 标记数组或用哨兵值（如 <code>INT_MIN</code>）初始化。",
]))

SEC.append(REPRO(
    "独立默写 P4576 的记忆化 Minimax 搜索，手动把样例从 2×2 扩大到 4×4 并核对白棋在不同初始位置下的最优步数。",
    "尝试删掉 P4576 中的 <code>if (step &gt; 3 * n) return INF;</code> 并设置一个递归深度计数器，观察程序为何在无截断时会立刻陷入兜圈死循环。",
))

# 数学补给
M = MATH("博弈树复杂度、状态去重与区间博弈 DP 拓展", [
    P("<b>无记忆化 vs 记忆化复杂度：</b>若博弈树分支因子为 b、深度为 d，朴素 Minimax 的时间复杂度为 O(b^d)。以 P4576 为例，b 约 4~8，d 可达 60，朴素展开高达 6^60 彻底不可行；而加入记忆化后，复杂度降至「状态总数 × 单步转移数」，即 (3n) · n^4 · 8 = O(n^5)，在 n = 20 时仅约 10^7 级别。"),
    P("<b>当博弈树状态大到连记忆化都装不下时（以挑战 2 · P2599 为例）：</b>面对两端取石子，每堆数量高达 10^9，无法把全部石子数塞进状态。此时应把「固定中间区间 [i, j]，反求左侧补多少石子能使其成为必败态」记为区间状态 L[i][j]（对称定义 R[i][j]）。由唯一性引理，对任意区间 [i, j]，使 (y, a[i..j]) 为必败态的 y 唯一存在！从而把 10^9^n 的博弈树状态直接压缩成 O(n²) 的区间博弈 DP。"),
])

# 自测清单
CHECK = [
    "能清晰画出任意 3 层博弈树的 MAX/MIN 回传过程，并解释为什么先手不能只盯着叶节点最大值走。",
    "能识别有环状态图与无环 DAG 的区别，熟练使用步数分层截断完成记忆化 Minimax。",
    "能用「主动权 / 唯一强制转移」思想独立证明欧几里得博弈的 O(log n) 结论。",
]

# 挑战题 1 与挑战题 2
CH1 = CH(
    "取数游戏II", "P1288", "普及/提高-", "https://www.luogu.com.cn/problem/P1288",
    [P("给定一个长度为 n（1 &lt;= n &lt;= 20）的环，环上顺时针排列着 n 个非负整数 a_0, a_1, ..., a_{n-1}（保证至少有一个 0）。初始硬币停在 a_{n-1} 与 a_0 之间的节点上，双方轮流把硬币沿当前节点相邻的一条非零边移动到下一节点，同时将经过的边权严格减小为某个非负整数（允许直接清零）。无法移动者输。先手必胜输出 YES，否则输出 NO。")],
    sample="输入：\n3\n1 0 1\n\n输出：\nYES",
    hint=[
        "环上至少有一个 0，因此从起点向顺时针、逆时针两个方向走，最终都会撞到 0 停下。",
        "如果某个方向到第一个 0 之间有奇数条非零边，先手第一步把第一条边直接清零会发生什么？",
    ],
    idea=[
        "设从起点顺时针到第一个 0 经过的非零边数为 L，逆时针到第一个 0 经过的非零边数为 R。",
        "若 L 或 R 中至少有一个是奇数：先手立刻选择奇数那侧走过去并把该边权直接清为 0（堵死退路）。此后双方只能沿着剩余的偶数条非零边单向推进，无论对手每次把边减成多少，先手总能一路清零走到最后一条边，先手必胜。",
        "若 L 与 R 均为偶数：无论先手选择哪一侧，后手都可以在那条偶数长度的路径上采取对称清零策略，最终必由后手走完最后一步，先手必败。",
        "时间复杂度 O(n)，空间复杂度 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    int l = 0;
    while (l < n && a[l] != 0) ++l;
    int r = 0;
    while (r < n && a[n - 1 - r] != 0) ++r;
    if ((l & 1) || (r & 1)) {
        cout << "YES\n";
    } else {
        cout << "NO\n";
    }
    return 0;
}''',
    explain=[
        ("while (l < n && a[l] != 0) ++l;", "统计顺时针方向遇到第一个 0 之前的连续非零边条数"),
        ("while (r < n && a[n - 1 - r] != 0) ++r;", "统计逆时针方向遇到第一个 0 之前的连续非零边条数"),
        ("(l & 1) || (r & 1)", "只要两侧中有一侧距离为奇数，先手即可靠首步清零封路必胜"),
    ],
    pitfalls=[
        "误以为边权大小影响胜负而去写复杂搜索，实际上任何大于 0 的边都可以被一步清零封路，边权具体数值（只要非 0）毫不影响结论。",
        "忘记起点位于 a[n-1] 与 a[0] 之间，导致逆时针下标起点写偏一位。",
    ],
)

CH2 = CH(
    "[ZJOI2009] 取石子游戏", "P2599", "省选", "https://www.luogu.com.cn/problem/P2599",
    [P("共 T 组数据（T &lt;= 10），每组有 n 堆石子排成一排（1 &lt;= n &lt;= 1000，每堆石子数 1 &lt;= a_i &lt;= 10^9）。双方轮流操作，每次只能从当前最左端或最右端的一堆石子中取走至少 1 颗（可全取）。无法操作者输。若先手必胜输出 1，否则输出 0。")],
    sample="输入：\n1\n4\n3 1 9 4\n\n输出：\n0",
    hint=[
        "单堆数量高达 10^9，不能直接把石子数放进 DP 状态。反过来想：固定区间 [i, j]，在最左侧额外放一堆多大的石子 y，才能让整个局面成为必败态？",
        "证明这样的必败平衡值 L[i][j] 对每个区间 [i, j] 唯一存在，并按区间长度从小到大讨论 a[j] 与 L[i][j-1]、R[i][j-1] 的大小关系完成 O(1) 转移。",
    ],
    idea=[
        "定义 L[i][j] 为在区间 [i, j] 左侧放一堆数量为 L[i][j] 的石子时，整体成为先手必败态（P 态）的唯一非负整数；对称定义 R[i][j]。边界 L[i][i] = R[i][i] = a[i]。",
        "求 L[i][j] 时，记 L = L[i][j-1]、R = R[i][j-1]、x = a[j]，分类讨论五种情形：① x == R 时区间 [i, j] 本身已必败，故 L[i][j] = 0；② x &lt; L 且 x &lt; R，或 x &gt; L 且 x &gt; R 时，两侧放等量 x 可对称镜像抵消，故 L[i][j] = x；③ L &lt;= x &lt; R 时，偏移避开旧必败点得 L[i][j] = x + 1；④ R &lt; x &lt;= L 时，同理得 L[i][j] = x - 1。",
        "R[i][j] 按完全对称规则由 [i+1, j] 与 a[i] 推出。最终整个序列 [1, n] 必败当且仅当 a[1] == L[2][n]（n = 1 时先手直接全取必胜）。时间复杂度 O(Tn²)，空间 O(n²)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1005;
int a[MAXN], L[MAXN][MAXN], R[MAXN][MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n;
        cin >> n;
        for (int i = 1; i <= n; ++i) {
            cin >> a[i];
            L[i][i] = R[i][i] = a[i];
        }
        if (n == 1) {
            cout << 1 << '\n';
            continue;
        }
        for (int len = 2; len <= n; ++len) {
            for (int i = 1; i + len - 1 <= n; ++i) {
                int j = i + len - 1;
                // 计算 L[i][j]
                int l = L[i][j - 1], r = R[i][j - 1], x = a[j];
                if (x == r) L[i][j] = 0;
                else if ((x < l && x < r) || (x > l && x > r)) L[i][j] = x;
                else if (l <= x && x < r) L[i][j] = x + 1;
                else L[i][j] = x - 1;
                // 对称计算 R[i][j]
                l = L[i + 1][j]; r = R[i + 1][j]; x = a[i];
                if (x == l) R[i][j] = 0;
                else if ((x < l && x < r) || (x > l && x > r)) R[i][j] = x;
                else if (r <= x && x < l) R[i][j] = x + 1;
                else R[i][j] = x - 1;
            }
        }
        cout << (a[1] == L[2][n] ? 0 : 1) << '\n';
    }
    return 0;
}''',
    explain=[
        ("L[i][i] = R[i][i] = a[i];", "两堆相等的石子互为镜像必败态，故单堆区间的平衡值为其本身"),
        ("else if (l <= x && x < r) L[i][j] = x + 1;", "当 x 夹在 [l, r) 之间时，左侧取 x 会被对手清空右侧打入旧必败态 l，需顺移 +1"),
        ("a[1] == L[2][n] ? 0 : 1", "原局面等价于在 [2, n] 左侧放上 a[1]，恰好等于平衡值则先手必败"),
    ],
    pitfalls=[
        "把不等号 l <= x && x < r 误写成 l < x && x < r，漏掉 x == l < r 这一临界点（此时应取 x + 1 而非 x - 1）。",
        "未特判 n == 1 时直接访问 L[2][1]，导致读取上一组测试数据的脏值。",
    ],
)

LESSONS = [LESSON(
    142, "博弈树与极大极小搜索（Minimax）",
    "掌握零和完全信息博弈的博弈树建模、记忆化 Minimax、有环步数截断与博弈树约简技巧。",
    70, ["博弈树", "极大极小搜索", "估价函数"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 博弈论与对抗搜索", "《算法竞赛进阶指南》对抗搜索与记忆化博弈"],
)]
