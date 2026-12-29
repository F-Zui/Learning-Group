# -*- coding: utf-8 -*-
"""第 27 节 · 舞蹈链（DLX）：精确覆盖与重复覆盖"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "数独、N 皇后、多连块拼图与集合划分本质上都是<b>0/1 矩阵覆盖问题</b>：选出若干行，让每一列恰好出现一个 1（精确覆盖）或至少出现一个 1（重复覆盖）。"
    "高德纳（Donald Knuth）提出的<b>舞蹈链（Dancing Links，DLX）</b>用双向十字循环链表只存储稀疏矩阵中的 1 元素，"
    "把回溯搜索中最耗时的「删列删行与现场复原」压缩到 O(1) 指针修改，让看似指数级的组合拼图在毫秒内求解。"
))
SEC.append(Q(
    "删除节点时只改左右邻居指针、保留自身指针不动；回溯时按严格逆序把自身地址写回邻居，这就是舞蹈链零拷贝高速回溯的秘密。"
))

# ================================================================ 主题 1：精确覆盖与 DLX
SEC.append(INTRO(
    "舞蹈链（DLX）：双向十字循环链表加速 X 算法",
    what=[P(
        "<b>精确覆盖问题（Exact Cover）</b>给定一个 N×M 的 0/1 矩阵，要求选出一个行子集，使得 M 列中<b>每一列都恰好包含一个 1</b>。"
        "DLX 专门用静态数组实现的<b>双向十字循环链表</b>存储矩阵中所有值为 1 的节点，并设置总表头 0 与列头 1..M；"
        "每个节点保存上下左右四个指针 <code>U, D, L, R</code> 及所属行列 <code>row, col</code>。"
    )],
    can=[L([
        "<b>精确覆盖极速求解：</b>单次删点/复原仅需 2 次数组赋值，结合「优先挑 1 最少的列（MRV 启发）」可瞬间剪掉绝大部分无效分支；",
        "<b>统一建模框架：</b>9×9 数独、16×16 数独、智慧珠拼图、N 皇后等只需把“每个位置/约束”编成列、“每种放置方案”编成行，直接复用同一份 DLX 模板；",
        "<b>时间特性：</b>精确覆盖是 NP-Complete 问题，无多项式最坏界，但在稀疏强约束矩阵上（如标准数独）实际搜索树极小，通常 1~20ms 内出解。"
    ])],
    frame=[
        C(r'''void remove(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];         // 摘除列头 c
    for (int i = D[c]; i != c; i = D[i])    // 枚举 c 列上的每一行 i
        for (int j = R[i]; j != i; j = R[j]) { // 摘除行 i 的其他节点
            U[D[j]] = U[j]; D[U[j]] = D[j];
            --siz[col[j]];
        }
}
void resume(int c) {                        // 严格逆序复原
    for (int i = U[c]; i != c; i = U[i])
        for (int j = L[i]; j != i; j = L[j]) {
            ++siz[col[j]];
            U[D[j]] = j; D[U[j]] = j;
        }
    L[R[c]] = c; R[L[c]] = c;
}''', "DLX 精确覆盖删列与复原核心骨架"),
        T(["数组 / 字段", "含义与规模建议"], [
            ["<code>0, 1..M</code>", "总表头 0 与 M 个列头节点，横向成循环链表；<code>R[0] == 0</code> 表示所有列均已被覆盖"],
            ["<code>L[], R[], U[], D[]</code>", "四向循环链表指针，节点池大小需 >= M + 1 + 矩阵中 1 的总个数"],
            ["<code>row[], col[]</code>", "节点所属原矩阵行号与列号，<code>siz[c]</code> 记录第 c 列当前剩余 1 的个数"],
            ["<code>first[r]</code>", "第 r 行插入的首个节点编号，用于把同行新节点横插进循环行链表"],
        ]),
        DIAG("matrix", cap="高德纳经典 6×7 精确覆盖矩阵（高亮第 1、4、5 行组成唯一精确覆盖：每列恰好一个 1）",
             head_row=["C1", "C2", "C3", "C4", "C5", "C6", "C7"],
             head_col=["R1", "R2", "R3", "R4", "R5", "R6"],
             rows=[
                 ["0", "0", "1", "0", "1", "1", "0"],
                 ["1", "0", "0", "1", "0", "0", "1"],
                 ["0", "1", "1", "0", "0", "1", "0"],
                 ["1", "0", "0", "1", "0", "0", "0"],
                 ["0", "1", "0", "0", "0", "0", "1"],
                 ["0", "0", "0", "1", "1", "0", "1"],
             ],
             hl=[(0, 2), (0, 4), (0, 5), (3, 0), (3, 3), (4, 1), (4, 6)],
             note="实际 DLX 只为表中 16 个值为 1 的位置创建节点，0 元素完全不占内存也不参与遍历"),
    ],
    cover="覆盖：DLX 定义 / 十字链表数组 / 精确覆盖矩阵",
    think=[
        ("DLX 在执行 remove(c) 删掉大量行列节点后，为什么不需要额外的栈来备份被删节点的指针，resume(c) 就能精确复原？",
         "结论：因为 remove(c) 只修改了被删节点的邻居指针，从未清空被删节点自身的 L/R/U/D 字段。理由：被摘除的节点 j 仍然牢牢记着它原来的上下邻居 U[j] 和 D[j]，只要回溯时按与删除完全相反的顺序逐个把 U[D[j]] = j、D[U[j]] = j 写回，此时邻居节点必定已经恢复在链中，双向链表就能毫秒级无损复原。常见错路：在 remove 里顺手把 U[j]=D[j]=0 清零，直接摧毁复原能力。"),
    ],
))

SEC.append(DERIVE(
    "精确覆盖的断链—复原对称性与最少 1 列启发（MRV）",
    [P("问题：若在每次选行后直接复制整张 0/1 矩阵递归，时间和内存都会原地爆炸；即便改用十字链表，复原顺序写反或随便挑列也会出错或超时。关键拐点在哪？")],
    [("① 逆序复原的指针不变式",
      [P("假设同一列中先后摘除了相邻节点 x 与 y（D[x] = y）。摘除 x 后链表变为 <code>U[x] &lt;-&gt; y</code>；再摘除 y 后变为 <code>U[x] &lt;-&gt; D[y]</code>。"
         "此时 y 的指针指向 <code>U[y] = U[x]</code>（注意：y 记录的是摘除它那一瞬间的邻居！）。"
         "因此复原时<b>必须先复原后删的 y</b>（让 <code>U[x] &lt;-&gt; y &lt;-&gt; D[y]</code> 重新接通），再复原早删的 x（让 <code>U[x] &lt;-&gt; x &lt;-&gt; y</code> 接通）。"
         "若正序先复原 x，x 会把 y 永久跳过造成链断裂！")],
      [P("验证：<code>remove</code> 外层沿 <code>D[c]</code>、内层沿 <code>R[i]</code>；<code>resume</code> 外层沿 <code>U[c]</code>、内层沿 <code>L[i]</code>，每一步严格镜像。")]),
     ("② 挑选 1 最少的列（MRV 启发）",
      [P("无论先满足哪一列，最终所有列都必须被恰好覆盖一次。遍历列头表选出 <code>siz[c]</code> 最小的列 c："
         "若 <code>siz[c] == 0</code>，说明当前局面已无任何行能覆盖列 c，立刻剪枝回溯；"
         "若 <code>siz[c] == 1</code>，则该列只有唯一可选行，直接确定、分支因子为 1，大幅压缩搜索树规模。")],
      [P("验证：在 6×7 矩阵中，C1/C2/C3/C5 均只有 2 个 1 而 C4/C7 有 3 个 1，选 C1 只分 2 支，比随便选 C4 少走 1/3 分支。")])],
    [P("结论：<b>MRV 选最少 1 列 + 严格逆序 resume</b> 构成精确覆盖 DLX 的核心引擎，兼具极小搜索树与 O(1) 原地回溯。")],
    cover="覆盖：逆序复原不变式 / MRV 列选择启发",
    think=[
        ("如果把 resume(c) 里的循环方向粗心写成和 remove(c) 一样的 D[c] 与 R[i]，程序一定立刻 RE 吗，还是更隐蔽？",
         "结论：往往不会立刻 RE，而是导致极隐蔽的链表节点丢失与答案 WA。理由：当同一列或同一行有两个相邻节点被连续删除时，正序复原会把先恢复的节点挂在错误的前驱后继上，破坏双向循环链的闭环结构，甚至令 siz[] 计数与实际链长脱节。常见错路：复制 remove 函数改写 resume 时只改了赋值语句，忘了把 D 改 U、R 改 L。"),
    ],
))

SEC.append(WALK(
    "精确覆盖模板落地：0/1 矩阵行选择",
    [P('例题 · 【模板】舞蹈链（DLX） · <a href="https://www.luogu.com.cn/problem/P4929" target="_blank" rel="noopener">洛谷 P4929</a> <span class="badge diff">省选-</span> —— 给定 N 行 M 列（N, M &lt;= 500，矩阵中 1 的总数不超过 5000）的 0/1 矩阵，选出若干行使得每一列恰好有一个 1；输出任意一组行号（1-based），无解输出 <code>No Solution!</code>。')],
    [("① 建表插入与 dance 回溯流程",
      [C(r'''void insert(int r, int c) {
    int id = ++tot;
    row[id] = r; col[id] = c; ++siz[c];
    U[id] = c; D[id] = D[c]; U[D[c]] = id; D[c] = id;  // 头插到列头 c 下方
    if (!first[r]) {
        first[r] = L[id] = R[id] = id;
    } else {
        L[id] = first[r]; R[id] = R[first[r]];
        L[R[first[r]]] = id; R[first[r]] = id;         // 插到同行首节点右侧
    }
}''', "O(1) 十字链表节点插入"),
       DIAG("flow", cap="DLX 精确覆盖 dance(dep) 递归搜索流程", items=[
           {"q": "列头链表是否为空（R[0] == 0）？", "yes": "所有列均已精确覆盖，记录深度并返回 true", "no": "扫描列头表找 siz[c] 最小的列 c"},
           {"c": "remove(c);", "t": "摘除列头 c 及所有在 c 列为 1 的冲突行"},
           {"c": "for (i = D[c]; i != c; i = D[i])", "t": "尝试选中行 row[i]，依次 remove(col[j]) 覆盖该行所有其他列"},
           {"q": "递归 dance(dep + 1) 返回 true ？", "yes": "保留答案 ans[dep] = row[i] 并直接返回 true", "no": "按逆序 L[j] 依次 resume(col[j])，尝试下一行"},
           "若所有行均失败，执行 resume(c) 并返回 false",
       ])],
      [P("注意插入每行节点时，只要同行所有 1 都被串进同一个横向循环链表即可，头插法只需维护 <code>first[r]</code>，代码短且不易错。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 505;
const int MAXNODE = 6005;

int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE];
int row[MAXNODE], col[MAXNODE];
int first[MAXN], siz[MAXN], ans[MAXN];
int tot, ans_len;

void build(int r, int c) {
    for (int i = 0; i <= c; ++i) {
        L[i] = i - 1; R[i] = i + 1;
        U[i] = D[i] = i;
        siz[i] = 0;
    }
    L[0] = c; R[c] = 0;
    tot = c;
    fill(first + 1, first + r + 1, 0);
}

void insert(int r, int c) {
    int id = ++tot;
    row[id] = r; col[id] = c; ++siz[c];
    U[id] = c; D[id] = D[c];
    U[D[c]] = id; D[c] = id;
    if (!first[r]) {
        first[r] = L[id] = R[id] = id;
    } else {
        L[id] = first[r]; R[id] = R[first[r]];
        L[R[first[r]]] = id; R[first[r]] = id;
    }
}

void remove(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for (int i = D[c]; i != c; i = D[i]) {
        for (int j = R[i]; j != i; j = R[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j];
            --siz[col[j]];
        }
    }
}

void resume(int c) {
    for (int i = U[c]; i != c; i = U[i]) {
        for (int j = L[i]; j != i; j = L[j]) {
            ++siz[col[j]];
            U[D[j]] = j; D[U[j]] = j;
        }
    }
    L[R[c]] = c; R[L[c]] = c;
}

bool dance(int dep) {
    if (R[0] == 0) {
        ans_len = dep;
        return true;
    }
    int c = R[0];
    for (int i = R[0]; i != 0; i = R[i]) {
        if (siz[i] < siz[c]) c = i;
    }
    remove(c);
    for (int i = D[c]; i != c; i = D[i]) {
        ans[dep] = row[i];
        for (int j = R[i]; j != i; j = R[j]) remove(col[j]);
        if (dance(dep + 1)) return true;
        for (int j = L[i]; j != i; j = L[j]) resume(col[j]);
    }
    resume(c);
    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    build(n, m);
    for (int i = 1; i <= n; ++i) {
        for (int j = 1; j <= m; ++j) {
            int x;
            cin >> x;
            if (x) insert(i, j);
        }
    }
    if (!dance(0)) {
        cout << "No Solution!\n";
    } else {
        for (int i = 0; i < ans_len; ++i) {
            if (i) cout << ' ';
            cout << ans[i];
        }
        cout << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("主函数只把值为 1 的格子调用 <code>insert(i, j)</code>；若需多组测试数据，每次重新调用 <code>build(n, m)</code> 即可 O(N+M) 重置。")]),
    ],
    [P("竞赛用法：拿到精确覆盖题时无需改动 <code>build/insert/remove/resume/dance</code> 一行逻辑，全部精力都放在「把题目规则翻译成列与行」的建模上。")],
    cover="覆盖：洛谷 P4929 / 精确覆盖完整模板",
    tags=["模型：精确覆盖 DLX", "O(1) 断链复原", "坑：节点池大小与逆序 resume"],
    think=[
        ("在 dance(dep) 中已经调用了 remove(c)，为什么后面还能用 for (int i = D[c]; i != c; i = D[i]) 遍历列 c 上的节点，且只对 j = R[i] 调用 remove(col[j])？",
         "结论：remove(c) 只把列头 c 从横向列头表摘除，并未破坏列 c 自身的纵向链 D[c]，因此仍可安全遍历列 c 上的每一行。理由：列 c 上每个节点 i 所属的其他列（j = R[i]）才需要连带覆盖与冲突剔除，而列 c 自己已经在循环外被 remove(c) 处理过了，不能重复摘除。常见错路：在内部循环把列 c 又 remove 一遍导致列头表错乱。"),
    ],
))

# ================================================================ 主题 2：精确覆盖建模与重复覆盖
SEC.append(INTRO(
    "高维精确覆盖建模（数独）与重复覆盖（DLX + IDA*）",
    what=[P(
        "<b>精确覆盖建模</b>的核心口诀是「<b>约束作列，决策作行</b>」：以 K×K 数独为例（K=9 或 16），每个格子 (r, c) 填数字 v 是一条决策行，"
        "它同时满足 4 组共 4·K^2 个列约束（格约束、行数字约束、列数字约束、宫数字约束）。"
        "<b>重复覆盖（Repeated Cover）</b>则是另一大类问题：要求选出<b>最少行</b>，使得每一列<b>至少</b>有一个 1（允许同列被多行重复覆盖）。"
    )],
    can=[L([
        "<b>数独与拼图秒解：</b>9×9 数独仅 324 列、最多 729 行；16×16 数独 1024 列、最多 4096 行，建模后套用 DLX 均在毫秒级出解；",
        "<b>重复覆盖求最小覆盖集：</b>适用于雷达站覆盖、最小支配集、炮弹拦截等 Set Cover 题，需将 DLX 改造成「只删列不删冲突行」并叠加 IDA* 估价剪枝。"
    ])],
    frame=[
        C(r'''// 重复覆盖（Repeated Cover）专属 remove / resume 与乐观估价 h()
void rc_remove(int c) {                     // 只沿水平链摘除整列 c，不删同行其他列！
    for (int i = D[c]; i != c; i = D[i]) {
        L[R[i]] = L[i]; R[L[i]] = R[i];
    }
}
void rc_resume(int c) {
    for (int i = U[c]; i != c; i = U[i]) {
        L[R[i]] = i; R[L[i]] = i;
    }
}
int rc_h() {                                // 至少还需选多少行（乐观下界）
    int res = 0;
    vector<char> vis(M + 1, 0);
    for (int c = R[0]; c != 0; c = R[c]) {
        if (vis[c]) continue;
        ++res; vis[c] = 1;
        for (int i = D[c]; i != c; i = D[i])
            for (int j = R[i]; j != i; j = R[j])
                vis[col[j]] = 1;            // 免费覆盖与 c 同行可达的所有列
    }
    return res;
}''', "重复覆盖 DLX + IDA* 核心改造"),
        DIAG("compare", cap="精确覆盖 DLX vs 重复覆盖 DLX 核心差异",
             left=("精确覆盖（Exact Cover）", [
                 "要求：每列恰好 1 个 1（无重叠）",
                 "remove(c)：摘除列头 c 并删除所有冲突行",
                 "搜索策略：纯 dance + MRV，找到一组即停",
                 "典型题：P4929、数独、智慧珠、N 皇后"
             ]),
             right=("重复覆盖（Repeated Cover）", [
                 "要求：每列至少 1 个 1，选行数最少",
                 "remove(c)：只横向摘除列 c 自身，保留其他行",
                 "搜索策略：必须叠加 IDA* 剪枝 dep + rc_h() > maxd",
                 "典型题：最小集合覆盖、雷达/激光覆盖、支配集"
             ])),
    ],
    cover="覆盖：数独建模 / 重复覆盖改造 / 精确与重复对比",
))

SEC.append(DERIVE(
    "重复覆盖为何不能删冲突行，以及乐观估价 rc_h() 的合法性",
    [P("问题：把精确覆盖的 remove 直接用到集合覆盖问题上会漏掉最优解，而只删列不删行又会让搜索树暴涨。重复覆盖的两个核心改动为何既正确又高效？")],
    [("① 删列不删行保留多重覆盖可能",
      [P("假设第 1 行覆盖列 {1, 2}，第 2 行覆盖列 {2, 3}。在精确覆盖中选第 1 行必须把第 2 行整行删掉（因为列 2 冲突）；"
         "但在重复覆盖中，同时选第 1、2 行来覆盖 {1, 2, 3} 完全合法！因此选第 1 行后，只需把列 1 与列 2 的节点从水平链表摘除"
         "（注意调用对象是 <code>rc_remove(i)</code> 和 <code>rc_remove(j)</code>，甚至列头 <code>col[j]</code> 也要从列头链移除），保留第 2 行在列 3 的节点。")],
      [P("验证：摘除列 1、2 后，列 3 下依然挂着第 2 行的节点，下一步选择第 2 行即可完成全覆盖。")]),
     ("② 估价函数 rc_h() 绝不高估的证明",
      [P("设 <code>rc_h()</code> 依次挑出了 k 个彼此未被提前标记的列 c_1, c_2, ..., c_k。"
         "由于每选出一个 c_p 就把<b>所有包含 c_p 的行所能触及的列</b>全部标记掉了，因此剩下的未标记列中没有任何一列能和 c_p 出现在同一行里！"
         "这意味着这 k 列两两之间<b>不可能被同一行同时覆盖</b>，任何合法方案至少需要选出 k 行分别覆盖它们，故 <code>rc_h() &lt;= h*</code> 严格成立。")],
      [P("验证：在 IDA* 中加上 <code>if (dep + rc_h() &gt; maxd) return false;</code>，可剪掉 99% 以上深层冗余分支且绝不丢最优解。")])],
    [P("结论：重复覆盖 = 「只摘列不删冲突行」的 DLX + 「独立列打包计数」的 IDA* 乐观下界。")],
    cover="覆盖：重复覆盖机制 / rc_h() 可采纳性证明",
    think=[
        ("在重复覆盖的估价函数 rc_h() 里，为什么把与列 c 同行的所有其他列全部标为 vis=1，不会导致估价函数高估？",
         "结论：这种做法相当于放宽条件“选一次就免费白送所有沾边列”，只会让估价更乐观（更小或相等），绝不会高估。理由：被记入 res 的那些列 c_1..c_k 满足任意两列不存在公共行，根据抽屉原理，要覆盖这 k 列至少需要 k 个互不相同的行，因此 res 必然小于等于真实最少行数。常见错路：只标记某一行覆盖的列而非所有相交行覆盖的列，那样可能把原本能共行的两列拆开计数导致高估 WA。"),
    ],
))

SEC.append(WALK(
    "用法 · 精确覆盖建模落地：9×9 数独四组列编码",
    [P('例题 · 数独 · <a href="https://www.luogu.com.cn/problem/P1784" target="_blank" rel="noopener">洛谷 P1784</a> <span class="badge diff">普及+/提高</span> —— 给定一个 9×9 数独矩阵（0 表示空格，1~9 表示已知数），求补全后的合法数独。')],
    [("① 324 列映射公式与决策行插入",
      [C(r'''// r, c, v 均为 0-based (0..8)，共 9*9*4 = 324 列
void add_choice(int r, int c, int v) {
    int rid = (r * 9 + c) * 9 + v + 1;          // 唯一行号 1..729
    int box = (r / 3) * 3 + (c / 3);
    insert(rid, r * 9 + c + 1);                 // 约束1: (r, c) 恰好填一个数
    insert(rid, 81 + r * 9 + v + 1);            // 约束2: 第 r 行恰好有一个 v
    insert(rid, 162 + c * 9 + v + 1);           // 约束3: 第 c 列恰好有一个 v
    insert(rid, 243 + box * 9 + v + 1);         // 约束4: 第 box 宫恰好有一个 v
}''', "数独精确覆盖四维约束映射")],
      [P("已知数字的格子只插入对应的 1 条决策行，空格插入 v=0..8 共 9 条决策行；这样所有初始限制自动转化为精确覆盖的强制列约束。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXR = 735;
const int MAXC = 330;
const int MAXNODE = 3500;

int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE];
int row[MAXNODE], col[MAXNODE];
int first[MAXR], siz[MAXC], ans[MAXR];
int tot, ans_len;

void build(int r, int c) {
    for (int i = 0; i <= c; ++i) {
        L[i] = i - 1; R[i] = i + 1;
        U[i] = D[i] = i;
        siz[i] = 0;
    }
    L[0] = c; R[c] = 0;
    tot = c;
    fill(first + 1, first + r + 1, 0);
}

void insert(int r, int c) {
    int id = ++tot;
    row[id] = r; col[id] = c; ++siz[c];
    U[id] = c; D[id] = D[c];
    U[D[c]] = id; D[c] = id;
    if (!first[r]) {
        first[r] = L[id] = R[id] = id;
    } else {
        L[id] = first[r]; R[id] = R[first[r]];
        L[R[first[r]]] = id; R[first[r]] = id;
    }
}

void remove(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for (int i = D[c]; i != c; i = D[i]) {
        for (int j = R[i]; j != i; j = R[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j];
            --siz[col[j]];
        }
    }
}

void resume(int c) {
    for (int i = U[c]; i != c; i = U[i]) {
        for (int j = L[i]; j != i; j = L[j]) {
            ++siz[col[j]];
            U[D[j]] = j; D[U[j]] = j;
        }
    }
    L[R[c]] = c; R[L[c]] = c;
}

bool dance(int dep) {
    if (R[0] == 0) { ans_len = dep; return true; }
    int c = R[0];
    for (int i = R[0]; i != 0; i = R[i])
        if (siz[i] < siz[c]) c = i;
    remove(c);
    for (int i = D[c]; i != c; i = D[i]) {
        ans[dep] = row[i];
        for (int j = R[i]; j != i; j = R[j]) remove(col[j]);
        if (dance(dep + 1)) return true;
        for (int j = L[i]; j != i; j = L[j]) resume(col[j]);
    }
    resume(c);
    return false;
}

void add_choice(int r, int c, int v) {
    int rid = (r * 9 + c) * 9 + v + 1;
    int box = (r / 3) * 3 + (c / 3);
    insert(rid, r * 9 + c + 1);
    insert(rid, 81 + r * 9 + v + 1);
    insert(rid, 162 + c * 9 + v + 1);
    insert(rid, 243 + box * 9 + v + 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    build(729, 324);
    for (int r = 0; r < 9; ++r) {
        for (int c = 0; c < 9; ++c) {
            int x;
            cin >> x;
            if (x > 0) add_choice(r, c, x - 1);
            else for (int v = 0; v < 9; ++v) add_choice(r, c, v);
        }
    }
    dance(0);
    int board[9][9] = {};
    for (int i = 0; i < ans_len; ++i) {
        int id = ans[i] - 1;
        int v = id % 9;
        int cell = id / 9;
        board[cell / 9][cell % 9] = v + 1;
    }
    for (int r = 0; r < 9; ++r) {
        for (int c = 0; c < 9; ++c) {
            if (c) cout << ' ';
            cout << board[r][c];
        }
        cout << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("求解完成后只需把 <code>ans[i] - 1</code> 按进制反向解码出 <code>(r, c, v)</code> 填回棋盘，无需在搜索过程中维护任何数独状态数组。")])],
    [P("竞赛用法：任何「每个位置恰放一个元素、每种元素/行列/区块恰出现一次」的铺砖、拼图、数独变形题，均可直接按此四步套路转精确覆盖。")],
    cover="覆盖：洛谷 P1784 / 数独精确覆盖建模",
    tags=["模型：数独精确覆盖", "324 列 × 729 行", "坑：行列宫下标偏移勿重叠"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：节点池 MAXNODE 开小导致数组越界 RE。</b>必须按 <code>列数 + 1 + 每行 1 的个数 × 总行数</code> 估算（例如 16×16 数独需 1025 + 4096×4 ≈ 17500）。",
    "<b>错 2：resume(c) 的双层遍历方向未与 remove(c) 严格相反。</b>remove 是 D/R，resume 必须是 U/L，否则复原后链表断链。",
    "<b>错 3：建模时不同约束组的列号偏移算错导致两列撞号。</b>必须仔细核对每组列区间 [1..K^2], [K^2+1..2K^2] 等首尾相接且互不重叠。",
    "<b>错 4：重复覆盖误用精确覆盖的 remove。</b>精确覆盖会误删本可叠加贡献的同行节点；反之精确覆盖用重复覆盖的 remove 则会产生同列多个 1。",
]))

SEC.append(REPRO(
    "关闭模板，15 分钟内独立默写 P4929（build / insert / remove / resume / dance）并验证高德纳 6×7 矩阵输出 1 4 5。",
    "把 P1784 的 9×9 数独代码改成 16×16 数独（见下方挑战 1），核对列数 1024 与行数 4096 的偏移公式。",
))

M = MATH("数学补给：DLX 空间精确核算与精确覆盖复杂度", [
    P("<b>1. 稀疏节点精确规模：</b>设 K×K 数独（K = m^2），总列数为 \\(4K^2\\)，最大决策行数为 \\(K^3\\)，每行恰有 4 个 1，因此总节点数严格上界为 \\(1 + 4K^2 + 4K^3\\)。"
      "当 K=9 时仅 3241 个节点（占内存约 100KB）；当 K=16 时仅 17409 个节点（约 550KB），全部常驻 CPU L2 缓存内，指针跳转极快。"),
    P("<b>2. 算法复杂度定位：</b>精确覆盖与重复覆盖（Set Cover）均属于 Karp 21 个经典 NP-Complete 问题之一。"
      "DLX 的价值不在于改变最坏指数上界，而在于把单步回溯常数降到极限（仅 4 次整数数组写操作），并通过 MRV 启发把大量强制推演折算为 O(1) 无分支路径。"),
])

CHECK = [
    "能不看代码默写出双向十字循环链表的 build、insert、remove、resume 与 dance。",
    "能讲清 resume 必须严格逆序（U/L）的指针不变式，以及 MRV 启发为何能显著剪枝。",
    "能将数独、拼图等多维约束问题翻译成「列约束 + 行决策」的 0/1 精确覆盖矩阵，并分清精确覆盖与重复覆盖的区别。",
]

CH1 = CH(
    "SUDOKU - 16×16 数独", "SP1110", "提高+/省选-", "https://www.luogu.com.cn/problem/SP1110",
    [P("英文题简明题意：多组数据（T &lt;= 10），每组给出一个 16×16 的十六宫数独（由 16 个 4×4 宫组成），字符 <code>A</code>~<code>P</code> 表示已填数字 1~16，<code>-</code> 表示空格。"
       "请输出补全后的 16×16 字符矩阵，每组输出之间空一行（多组输入之间也可能有空行，用 <code>cin &gt;&gt; s</code> 可自动跳过）。")],
    sample="输入：\n1\n（16 行每行 16 个字符，由 A-P 与 - 组成）\n\n输出：\n（16 行补全后的 A-P 矩阵）",
    hint=[
        "与 9×9 数独完全同构，只需把 K=9 换成 K=16、宫大小 3×3 换成 4×4：共 16×16×4 = 1024 列，最多 16^3 = 4096 行。",
        "节点池需要至少 1 + 1024 + 4096 × 4 = 17409，开到 20000 即可；多组数据每次调用 build(4096, 1024) 清零重置。",
    ],
    idea=[
        "把 16×16 数独映射为 1024 列（4 组各 256 列：格子、行-字母、列-字母、4×4 宫-字母）与 4096 条潜在决策行。",
        "预填字符 c in ['A'..'P'] 只插入 v = c - 'A' 一条行；空格 '-' 插入 v = 0..15 共 16 条行。",
        "调用标准精确覆盖 DLX 的 dance(0)，把选出的行号逆解码回 (r, c, 'A' + v) 输出，注意按题意在相邻测试点间打印空行。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXR = 4105;
const int MAXC = 1030;
const int MAXNODE = 20005;

int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE];
int row[MAXNODE], col[MAXNODE];
int first[MAXR], siz[MAXC], ans[MAXR];
int tot, ans_len;

void build(int r, int c) {
    for (int i = 0; i <= c; ++i) {
        L[i] = i - 1; R[i] = i + 1;
        U[i] = D[i] = i;
        siz[i] = 0;
    }
    L[0] = c; R[c] = 0;
    tot = c;
    fill(first + 1, first + r + 1, 0);
}

void insert(int r, int c) {
    int id = ++tot;
    row[id] = r; col[id] = c; ++siz[c];
    U[id] = c; D[id] = D[c];
    U[D[c]] = id; D[c] = id;
    if (!first[r]) {
        first[r] = L[id] = R[id] = id;
    } else {
        L[id] = first[r]; R[id] = R[first[r]];
        L[R[first[r]]] = id; R[first[r]] = id;
    }
}

void remove(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for (int i = D[c]; i != c; i = D[i]) {
        for (int j = R[i]; j != i; j = R[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j];
            --siz[col[j]];
        }
    }
}

void resume(int c) {
    for (int i = U[c]; i != c; i = U[i]) {
        for (int j = L[i]; j != i; j = L[j]) {
            ++siz[col[j]];
            U[D[j]] = j; D[U[j]] = j;
        }
    }
    L[R[c]] = c; R[L[c]] = c;
}

bool dance(int dep) {
    if (R[0] == 0) { ans_len = dep; return true; }
    int c = R[0];
    for (int i = R[0]; i != 0; i = R[i])
        if (siz[i] < siz[c]) c = i;
    remove(c);
    for (int i = D[c]; i != c; i = D[i]) {
        ans[dep] = row[i];
        for (int j = R[i]; j != i; j = R[j]) remove(col[j]);
        if (dance(dep + 1)) return true;
        for (int j = L[i]; j != i; j = L[j]) resume(col[j]);
    }
    resume(c);
    return false;
}

void add_choice(int r, int c, int v) {
    int rid = (r * 16 + c) * 16 + v + 1;
    int box = (r / 4) * 4 + (c / 4);
    insert(rid, r * 16 + c + 1);
    insert(rid, 256 + r * 16 + v + 1);
    insert(rid, 512 + c * 16 + v + 1);
    insert(rid, 768 + box * 16 + v + 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    for (int tc = 0; tc < T; ++tc) {
        build(4096, 1024);
        string s;
        for (int r = 0; r < 16; ++r) {
            cin >> s;
            for (int c = 0; c < 16; ++c) {
                if (s[c] != '-') add_choice(r, c, s[c] - 'A');
                else for (int v = 0; v < 16; ++v) add_choice(r, c, v);
            }
        }
        dance(0);
        char board[16][17];
        for (int r = 0; r < 16; ++r) board[r][16] = '\0';
        for (int i = 0; i < ans_len; ++i) {
            int id = ans[i] - 1;
            int v = id % 16;
            int cell = id / 16;
            board[cell / 16][cell % 16] = (char)('A' + v);
        }
        if (tc) cout << '\n';
        for (int r = 0; r < 16; ++r) cout << board[r] << '\n';
    }
    return 0;
}''',
    explain=[
        ("int box = (r / 4) * 4 + (c / 4);", "16×16 数独的宫是 4×4 大小，按行除 4、列除 4 映射到 0..15 共 16 个宫。"),
        ("const int MAXNODE = 20005;", "4096 行 × 4 列 + 1025 列头 = 17409，节点池开 20005 留足安全余量。"),
    ],
    pitfalls=[
        "忘记多组数据之间用 build(4096, 1024) 重置链表头与 first[] 数组。",
        "用 getline 读入时没有过滤组间空行导致行错位（使用 cin >> s 自动跳过空白最稳妥）。",
    ],
)

CH2 = CH(
    "[NOI2005] 智慧珠游戏", "P4205", "省选/NOI-", "https://www.luogu.com.cn/problem/P4205",
    [P("给定一个 10 行直角三角形盘面（第 i 行有 i 个格，共 55 个格），以及 A~L 共 12 种固定形状的多连块零件（珠子总数恰好为 3+4+4+4+5×8=55，每个零件允许旋转和翻转）。"
       "输入已预先放好若干零件（对应字母 A~L，空格为 <code>.</code>），求一种填满剩余空位的完整摆放方案；无解输出 <code>No solution</code>。")],
    sample="输入：\n.\n..\n...\n....\n.....\n.....C\n...CCC.\nEEEHH...\nE.HHH....\nE.........\n\n输出：\n10 行填满 A~L 的直角三角形方案（无解输出 No solution）",
    hint=[
        "共 55 个盘面格子（每格恰被 1 个零件覆盖）+ 12 种零件（每种零件恰放 1 次）= 67 列精确覆盖！",
        "对 12 种零件分别生成 8 种对称变换（4 旋转 × 2 翻转）并归一化去重；已出现在输入盘面上的零件只插入其固定位置的 1 条决策行，未放置零件枚举全部合法且不与预放格冲突的放置位置作为决策行。",
    ],
    idea=[
        "给 55 个三角格子顺序编号 1..55，再给 12 个零件 A~L 编号列 56..67，总计 67 列精确覆盖问题。",
        "对每种基础形状生成所有 8 种旋转+翻转形态，平移使最小行/列归零后排序去重，得到各零件互异形态集合。",
        "读入初始盘面：标记已使用零件并把其已有格直接合成 1 条精确覆盖行；对未放置零件枚举所有在三角盘内且落点全为 '.' 的摆放生成决策行；最后调用 DLX 的 dance(0) 并在有解时填回盘面输出。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXR = 5005;
const int MAXC = 75;
const int MAXNODE = 35005;

int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE];
int row[MAXNODE], col[MAXNODE];
int first[MAXR], siz[MAXC], ans[MAXR];
int tot, ans_len;

void build(int r, int c) {
    for (int i = 0; i <= c; ++i) {
        L[i] = i - 1; R[i] = i + 1;
        U[i] = D[i] = i;
        siz[i] = 0;
    }
    L[0] = c; R[c] = 0;
    tot = c;
    fill(first + 1, first + r + 1, 0);
}

void insert(int r, int c) {
    int id = ++tot;
    row[id] = r; col[id] = c; ++siz[c];
    U[id] = c; D[id] = D[c];
    U[D[c]] = id; D[c] = id;
    if (!first[r]) {
        first[r] = L[id] = R[id] = id;
    } else {
        L[id] = first[r]; R[id] = R[first[r]];
        L[R[first[r]]] = id; R[first[r]] = id;
    }
}

void remove(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for (int i = D[c]; i != c; i = D[i])
        for (int j = R[i]; j != i; j = R[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j];
            --siz[col[j]];
        }
}

void resume(int c) {
    for (int i = U[c]; i != c; i = U[i])
        for (int j = L[i]; j != i; j = L[j]) {
            ++siz[col[j]];
            U[D[j]] = j; D[U[j]] = j;
        }
    L[R[c]] = c; R[L[c]] = c;
}

bool dance(int dep) {
    if (R[0] == 0) { ans_len = dep; return true; }
    int c = R[0];
    for (int i = R[0]; i != 0; i = R[i])
        if (siz[i] < siz[c]) c = i;
    remove(c);
    for (int i = D[c]; i != c; i = D[i]) {
        ans[dep] = row[i];
        for (int j = R[i]; j != i; j = R[j]) remove(col[j]);
        if (dance(dep + 1)) return true;
        for (int j = L[i]; j != i; j = L[j]) resume(col[j]);
    }
    resume(c);
    return false;
}

using Shape = vector<pair<int, int>>;

// A~L 12 种零件的标准坐标
const vector<Shape> BASE = {
    {{0,0},{0,1},{1,0}},                         // A (3)
    {{0,0},{1,0},{2,0},{3,0}},                   // B (4)
    {{0,0},{1,0},{1,1},{1,2}},                   // C (4)
    {{0,0},{0,1},{1,0},{1,1}},                   // D (4)
    {{0,0},{0,1},{0,2},{1,0},{2,0}},             // E (5)
    {{0,1},{1,0},{1,1},{1,2},{1,3}},             // F (5)
    {{0,0},{0,2},{1,0},{1,1},{1,2}},             // G (5)
    {{0,1},{0,2},{1,0},{1,1},{1,2}},             // H (5)
    {{0,1},{1,0},{1,1},{2,0},{3,0}},             // I (5)
    {{0,1},{1,0},{1,1},{1,2},{2,1}},             // J (5)
    {{0,0},{1,0},{1,1},{2,1},{2,2}},             // K (5)
    {{0,0},{1,0},{1,1},{1,2},{1,3}}              // L (5)
};

vector<Shape> gen_orientations(Shape s) {
    set<Shape> uniq;
    for (int flip = 0; flip < 2; ++flip) {
        for (int rot = 0; rot < 4; ++rot) {
            int mr = 1e9, mc = 1e9;
            for (auto [r, c] : s) mr = min(mr, r), mc = min(mc, c);
            Shape norm;
            for (auto [r, c] : s) norm.push_back({r - mr, c - mc});
            sort(norm.begin(), norm.end());
            uniq.insert(norm);
            for (auto& p : s) p = {p.second, -p.first};
        }
        for (auto& p : s) p.second = -p.second;
    }
    return vector<Shape>(uniq.begin(), uniq.end());
}

struct Placement {
    char ch;
    vector<pair<int, int>> cells;
};

int cell_id[10][10];
char grid_in[10][12];
vector<Placement> rows_info;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int cid = 0;
    for (int r = 0; r < 10; ++r)
        for (int c = 0; c <= r; ++c)
            cell_id[r][c] = ++cid; // 1..55

    vector<pair<int, int>> fixed_cells[12];
    bool used[12] = {};
    for (int r = 0; r < 10; ++r) {
        cin >> grid_in[r];
        for (int c = 0; c <= r; ++c) {
            if (grid_in[r][c] != '.') {
                int p = grid_in[r][c] - 'A';
                used[p] = true;
                fixed_cells[p].push_back({r, c});
            }
        }
    }

    build(MAXR - 5, 67);
    rows_info.push_back({' ', {}}); // 1-based dummy
    for (int p = 0; p < 12; ++p) {
        if (used[p]) {
            int rid = (int)rows_info.size();
            rows_info.push_back({(char)('A' + p), fixed_cells[p]});
            insert(rid, 56 + p);
            for (auto [r, c] : fixed_cells[p]) insert(rid, cell_id[r][c]);
        } else {
            auto oris = gen_orientations(BASE[p]);
            for (const auto& sh : oris) {
                for (int r = 0; r < 10; ++r) {
                    for (int c = 0; c <= r; ++c) {
                        bool ok = true;
                        vector<pair<int, int>> cur;
                        for (auto [dr, dc] : sh) {
                            int nr = r + dr, nc = c + dc;
                            if (nr < 0 || nr >= 10 || nc < 0 || nc > nr || grid_in[nr][nc] != '.') {
                                ok = false;
                                break;
                            }
                            cur.push_back({nr, nc});
                        }
                        if (ok) {
                            int rid = (int)rows_info.size();
                            rows_info.push_back({(char)('A' + p), cur});
                            insert(rid, 56 + p);
                            for (auto [nr, nc] : cur) insert(rid, cell_id[nr][nc]);
                        }
                    }
                }
            }
        }
    }

    if (!dance(0)) {
        cout << "No solution\n";
    } else {
        for (int i = 0; i < ans_len; ++i) {
            const auto& pl = rows_info[ans[i]];
            for (auto [r, c] : pl.cells) grid_in[r][c] = pl.ch;
        }
        for (int r = 0; r < 10; ++r) {
            for (int c = 0; c <= r; ++c) cout << grid_in[r][c];
            cout << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("insert(rid, 56 + p);", "后 12 列（56..67）保证 A~L 每种零件恰好使用一次，前 55 列保证每个三角格子恰好被覆盖一次。"),
        ("gen_orientations(BASE[p])", "通过 4 次 90° 旋转 × 2 次镜像翻转再平移归一化去重，避免对称零件产生重复决策行。"),
    ],
    pitfalls=[
        "漏掉翻转（镜像）只做了 4 个旋转方向，导致不对称零件（如 C/F/I/L）漏解。",
        "无解输出字符串大小写错写成 No Solution!（本题是 No solution，无感叹号且小写 s）。",
    ],
)

LESSONS = [LESSON(
    27, "舞蹈链（DLX）：精确覆盖与重复覆盖",
    "掌握双向十字循环链表实现的高德纳 X 算法（DLX），精通数独/拼图精确覆盖建模以及结合 IDA* 的重复覆盖框架。",
    80, ["DLX", "精确覆盖", "重复覆盖", "十字链表"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 舞蹈链（DLX）", "Donald E. Knuth · Dancing Links (2000)"],
)]
