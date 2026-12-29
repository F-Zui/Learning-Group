# -*- coding: utf-8 -*-
"""第 141 节 · SG 进阶：阶梯 Nim、Multi-SG 与树上删边"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 本节概述
SEC.append(P(
    "竞赛中的 SG 进阶题常在三个方向突破「单步转移到单态」的默认假设：① 石子逐级搬运（<b>阶梯 Nim</b>）；"
    "② 单步操作把一个子游戏分裂成多个独立子游戏（<b>Multi-SG</b>）；③ 树上删边连带脱落整棵子树（<b>Colon 定理</b>）。"
    "本节按这三个独立主题依次建立结构化约简与代码落地。"
))
SEC.append(Q(
    "无论外在规则是阶梯搬运、分裂增殖还是砍断树枝，只要后继局面能拆分为若干互不干扰的独立子游戏，SG 定理的异或和法则就依然成立。"
))

# ================================================================ 主题 1：阶梯 Nim
SEC.append(INTRO(
    "阶梯 Nim（Staircase Nim）：奇偶层镜像约简",
    what=[P("编号 1..n 的台阶上各有 a_i 颗石子，每次可将第 i 级上的正数颗石子移到第 i - 1 级（移至 0 号地面即彻底移出游戏），无法移动者输。"
            "偶数级台阶可被对手镜像抵消，整个博弈严格等价于只对<b>奇数编号台阶</b>（距离出口奇数步）做普通 Nim。")],
    can=[L([
        "O(n) 判定阶梯搬运、单调不降取石子、数轴互不越过棋子移动等博弈；",
        "无需打表或求 mex，只需对距出口奇数步的差分/间距异或。",
    ])],
    frame=[
        DIAG(
            "array",
            cap="阶梯 Nim（5 级台阶）：只有奇数阶梯参与 Nim 异或和，偶数阶梯可被镜像抵消",
            cells=["地面(0)", "阶1: 4", "阶2: 7", "阶3: 2", "阶4: 9", "阶5: 5"],
            idx=True,
            hl=[1, 3, 5],
            marks={0: "终局汇点", 1: "奇(参异或)", 3: "奇(参异或)", 5: "奇(参异或)"},
            note="本例奇数阶梯异或和 = 4 ^ 2 ^ 5 = 3 != 0，先手必胜；偶数阶梯（7、9）上的任何搬运都能被对手等量下移一层抵消。",
        ),
        C("// 出口在右端（第 n 级离出口 1 步）时，从 n 往左步长 -2 累加异或\n"
          "int xsum = 0;\n"
          "for (int i = n; i >= 1; i -= 2) xsum ^= c[i];", "阶梯 Nim 最小判据骨架"),
    ],
    cover="覆盖：阶梯 Nim / 奇偶台阶定义",
    think=[
        ("阶梯 Nim 中，如果题目要求把石子从第 i 堆搬到第 i + 1 堆，直到搬到第 n + 1 堆移出游戏，哪些下标才是「奇数阶梯」？",
         "结论：编号 n, n-2, n-4, ...（即满足 (n - i + 1) 为奇数的下标）才是真正的奇数阶梯。理由：阶梯编号的本质是「距离终局汇点的步数」而不是数组读入的下标！哪一堆的石子一步就能离开棋盘，哪一堆就是第 1 级台阶（奇数阶）；离汇点两步的是第 2 级（偶数阶）。常见错路：死背「i 为奇数就异或」，遇到右端才是出口的题目（如 P3480）在 n 为偶数时直接全盘判反。"),
    ],
))

SEC.append(DERIVE(
    "阶梯 Nim 镜像抵消策略与差分转化的推导",
    [P("问题：把石子往相邻台阶搬运并不会立即消失，为什么偶数级台阶上的任意多石子竟然对胜负毫无影响？")],
    [("第一步：稳态下的两类镜像应对",
      [P("假设当前所有奇数台阶异或和为 0（后手稳态）：① 若对手从奇数台阶移 x 颗到偶数台阶，相当于在奇数 Nim 中取走 x 颗，我方按普通 Nim 策略在某个奇数台阶下移对应石子恢复异或为 0；"
         "② 若对手从偶数台阶 i 移 x 颗到奇数台阶 i - 1，我方立刻把这 x 颗从 i - 1 再移到偶数台阶 i - 2（或地面 0），奇数台阶状态分毫未变！")],
      [P("验证：若局面为 [阶1=0, 阶2=100]，先手只能把第 2 级搬 x 颗到第 1 级，后手立刻将这 x 颗清到地面 0，后手必胜。")]),
     ("第二步：势能单调下降保证有限步终结",
      [P("每次操作无论移向奇还是偶，石子距离地面的坐标总和都严格减少，故博弈必然在有限步内停在全 0 局面，此时轮到先手无石可移必败。")],
      [P("验证：因此先手必胜当且仅当距离出口为奇数步的台阶异或和非 0。")])],
    [P("结论：阶梯 Nim 等价于只对奇数级台阶做普通 Nim；遇到相邻单调限制或互不碰撞移动时，先作差分即可还原为阶梯搬运。")],
    cover="覆盖：阶梯 Nim 镜像证明 / 势能终结",
))

SEC.append(WALK(
    "用法 · 阶梯 Nim 与单调不降序列的差分转化",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3480" target="_blank" rel="noopener">洛谷 P3480 [POI 2009] KAM-Pebbles</a> <span class="badge diff">提高+</span> —— u ≤ 10 组数据，n ≤ 1000 堆单调不降石子（0 ≤ a_1 ≤ … ≤ a_n ≤ 10⁹），每次任取一堆正数颗但须保持单调不降，无石可取者输，输出 TAK/NIE。'),
     C("输入：\n2\n2\n2 2\n3\n1 2 4\n\n输出：\nNIE\nTAK", "样例")],
    [("① 差分构造与从右向左异或奇数阶",
      [P("令差分 c_i = a_i - a_{i-1}（a_0 = 0）。从第 i 堆取 x 颗等价于 c_i 减 x、且若 i &lt; n 则 c_{i+1} 加 x（i = n 时直接离场），是以右端为出口的阶梯 Nim。"),
       C("vector<int> c(n + 1, 0);\n"
         "for (int i = 1; i <= n; ++i) c[i] = a[i] - a[i - 1];\n"
         "int xsum = 0;\n"
         "for (int i = n; i >= 1; i -= 2) xsum ^= c[i];", "差分并异或奇数阶")],
      [P("从 i = n 开始步长 -2 累加，天然对齐「离右端出口奇数步」，不会因 n 的奇偶性写反。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int u;
    if (!(cin >> u)) return 0;
    while (u--) {
        int n;
        cin >> n;
        vector<int> a(n + 1, 0), c(n + 1, 0);
        for (int i = 1; i <= n; ++i) {
            cin >> a[i];
            c[i] = a[i] - a[i - 1];
        }
        int xsum = 0;
        for (int i = n; i >= 1; i -= 2) {
            xsum ^= c[i];
        }
        cout << (xsum ? "TAK\n" : "NIE\n");
    }
    return 0;
}''', "洛谷 P3480 完整可编译代码")],
      [P("时间 O(un)，空间 O(n)。样例 [2,2]→差分 [2,0]→c[2]=0→NIE；[1,2,4]→差分 [1,1,2]→c[3]^c[1]=3→TAK。")])],
    [P("竞赛用法：单调不降取数或数轴互不越过移子，先对相邻间距作差分还原为阶梯 Nim，再从出口向内隔一位异或一位。")],
    cover="覆盖：阶梯 Nim / 差分转化 / 洛谷 P3480",
    tags=["模型：阶梯 Nim", "O(un)", "坑：奇偶方向数反"],
    think=[
        ("在「一条数轴上有 n 枚棋子，坐标递增，每次可将某枚棋子向左移动任意正格但不能越过左侧棋子或坐标 0」的经典棋子移动博弈中，如何转化为阶梯 Nim？",
         "结论：把相邻两枚棋子之间的空位长度 d_i = pos[i] - pos[i-1] - 1 当作阶梯上的石子，从最右侧第 n 枚棋子开始，每隔一个异或一个即可。理由：向左移动第 i 枚棋子 x 格，恰好使它左侧空位 d_i 减少 x、右侧空位 d_{i+1} 增加 x（最右枚棋子移动后右侧空位直接废弃），这与 P3480 中 c_i 减少 x、c_{i+1} 增加 x 的动力学完全一致！常见错路：忘记把空位长度减 1（直接用 pos[i] - pos[i-1]），会多算出不可用的重合位置。"),
    ],
))

# ================================================================ 主题 2：Multi-SG
SEC.append(INTRO(
    "Multi-SG：允许分裂为多个独立子游戏的 SG 模型",
    what=[P("在一般 ICG 基础上，允许单步操作把状态 x 分裂成 k 个互不干扰的独立子游戏 y_1, …, y_k（k &gt;= 0，k = 0 即清空）。"
            "每个分裂后继的等效 SG 值等于各新子游戏 SG 值的异或和。")],
    can=[L([
        "处理石子/豆子分裂、棋子增殖等后继为多子游戏并联的博弈；",
        "小状态直接 O(状态 × 转移) 递推，大状态可结合数论分块（见数学补给 P3235）降至 O(√x)；",
        "配合总异或和 <code>tot ^ sg[旧] ^ sg[新1] ^ sg[新2] == 0</code> 构造最优必胜第一步。",
    ])],
    frame=[
        C("SG(x) = mex { SG(y_1) ^ SG(y_2) ^ ... ^ SG(y_k) | x -> (y_1, ..., y_k) }", "Multi-SG 递推方程"),
        T(["工程细节", "防错说明"], [
            ["同状态多颗豆子", "x ^ x = 0，同一位置只有奇数颗时才向全局异或和贡献一次 sg[i]"],
            ["递归公用 vis", "记忆化递归必须先用局部 vector 收集所有后继异或值，返回后再统一打时间戳求 mex"],
            ["枚举起点与重目标", "起点瓶必须 p[i] &gt; 0；目标 j, k 允许空瓶且允许 j == k（此时 sg[j] ^ sg[j] = 0）"],
        ]),
    ],
    cover="覆盖：Multi-SG 模型 / 分裂异或 mex",
))

SEC.append(DERIVE(
    "Multi-SG 异或转移与必胜首步反推的推导",
    [P("问题：单步把一个状态裂成多个子状态后，原始 <code>mex{SG(y)}</code> 不再适用，如何正确合成后继 SG 并高效定位字典序最小的必胜首步？")],
    [("第一步：SG 定理直接导出分裂后继值",
      [P("分裂产生的 (y_1, …, y_k) 彼此互不干扰，是 k 个独立子游戏的直和；由 SG 定理，该后继局面的等效 SG 值恰为 <code>SG(y_1) ^ … ^ SG(y_k)</code>。"
         "把它当作单个后继值放入集合再取 mex，即得 Multi-SG 递推式。")],
      [P("验证：石子堆允许任取或裂成两非空堆时，SG(1)=1, SG(2)=2；x=3 可到 0,1,2 或裂成 (1,2)（1^2=3），故 SG(3)=mex{0,1,2,3}=4。")]),
     ("第二步：用异或增量 O(1) 检验任意一步是否归零",
      [P("原总异或和为 tot 时，把位置 i 的一颗豆子分裂到 j, k，相当于移除一个 sg[i]、加入 sg[j] 和 sg[k]，"
         "新全局异或和为 <code>tot ^ sg[i] ^ sg[j] ^ sg[k]</code>。若该值为 0 即为必胜步；按 (i, j, k) 升序枚举，首个命中者即字典序最小。")],
      [P("验证：若原本 tot == 0（先手必败），因 sg[i] = mex{sg[j]^sg[k]} 必不等于任意 sg[j]^sg[k]，循环中绝无命中，自动得 0 方案。")])],
    [P("结论：Multi-SG 将分裂后继的异或和直接纳入 mex 集合；构造必胜步只需检查「原异或和 ^ 旧态 ^ 新态们 == 0」。")],
    cover="覆盖：Multi-SG 递推 / 必胜步异或增量",
))

SEC.append(WALK(
    "分裂游戏：Multi-SG 模型与字典序最小必胜步构造",
    [P('例题 · [HNOI2007] 分裂游戏 · <a href="https://www.luogu.com.cn/problem/P3185" target="_blank" rel="noopener">洛谷 P3185</a> <span class="badge diff">提高+</span> —— t 组数据，n ≤ 21 个瓶子（编号 0~n-1）各有 p_i 颗豆子；每次选 i &lt; j ≤ k，从 i 取 1 颗并向 j, k 各放 1 颗，无法操作者输，求字典序最小必胜第一步及方案总数。'),
     C("输入：\n2\n4\n1 0 1 5000\n3\n0 0 1\n\n输出：\n0 2 3\n1\n-1 -1 -1\n0", "样例")],
    [("① 倒序预处理单颗豆子的 Multi-SG",
      [P("每颗豆子互不干扰，本身是一个独立子游戏。位置 n - 1 无法移动，sg[n - 1] = 0；倒序枚举 i = n - 2 .. 0，遍历所有 i &lt; j ≤ k &lt; n 标记 sg[j] ^ sg[k] 并取 mex。"),
       C("vector<int> sg(n, 0);\n"
         "for (int i = n - 2; i >= 0; --i) {\n"
         "    vector<char> vis(1024, 0);\n"
         "    for (int j = i + 1; j < n; ++j)\n"
         "        for (int k = j; k < n; ++k)\n"
         "            vis[sg[j] ^ sg[k]] = 1;\n"
         "    int g = 0; while (vis[g]) ++g;\n"
         "    sg[i] = g;\n"
         "}", "倒序递推单豆 SG"),
       DIAG("flow", cap="Multi-SG 预处理与必胜首步判定流程", items=[
           "置 sg[n - 1] = 0，倒序遍历位置 i = n - 2 .. 0",
           {"c": "vis[sg[j] ^ sg[k]] = true;", "t": "枚举所有 i < j <= k < n 记录后继异或值"},
           {"c": "sg[i] = mex(vis);", "t": "最小未出现非负整数即为 sg[i]"},
           {"c": "if (p[i] & 1) tot ^= sg[i];", "t": "同位置偶数颗豆子异或抵消，只统计奇数瓶"},
           {"q": "枚举 (i, j, k) 且 p[i] > 0：tot ^ sg[i] ^ sg[j] ^ sg[k] == 0？", "yes": "计入必胜方案并记录首组最小字典序", "no": "继续下一三元组"},
       ])],
      [P("n ≤ 21 时后继数至多 210 个，sg 上界远小于 1024，用定长布尔数组比 <code>unordered_set</code> 快得多；只按 <code>p[i] &amp; 1</code> 累加全局异或和。")]),
     ("② 按字典序枚举必胜第一步",
      [P("跳过空瓶 <code>p[i] == 0</code>，三重循环升序枚举 i &lt; j ≤ k，首次满足 <code>(tot ^ sg[i] ^ sg[j] ^ sg[k]) == 0</code> 时记录 (ai, aj, ak) 并累计数目 cnt。"),
       C("int cnt = 0, ai = -1, aj = -1, ak = -1;\n"
         "for (int i = 0; i < n; ++i) {\n"
         "    if (p[i] == 0) continue;\n"
         "    for (int j = i + 1; j < n; ++j)\n"
         "        for (int k = j; k < n; ++k)\n"
         "            if ((tot ^ sg[i] ^ sg[j] ^ sg[k]) == 0) {\n"
         "                if (cnt == 0) { ai = i; aj = j; ak = k; }\n"
         "                ++cnt;\n"
         "            }\n"
         "}", "字典序枚举必胜步")],
      [P("注意 j 可以等于 k（向同一瓶放两颗），且目标瓶 j、k 可以为空，只有起点瓶 i 必须非空。")]),
     ("③ 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    if (!(cin >> t)) return 0;
    while (t--) {
        int n;
        cin >> n;
        vector<int> p(n);
        for (int i = 0; i < n; ++i) cin >> p[i];
        vector<int> sg(n, 0);
        for (int i = n - 2; i >= 0; --i) {
            vector<char> vis(1024, 0);
            for (int j = i + 1; j < n; ++j) {
                for (int k = j; k < n; ++k) {
                    int v = sg[j] ^ sg[k];
                    if (v < (int)vis.size()) vis[v] = 1;
                }
            }
            int g = 0;
            while (vis[g]) ++g;
            sg[i] = g;
        }
        int tot = 0;
        for (int i = 0; i < n; ++i) {
            if (p[i] & 1) tot ^= sg[i];
        }
        int cnt = 0, ai = -1, aj = -1, ak = -1;
        for (int i = 0; i < n; ++i) {
            if (p[i] == 0) continue;
            for (int j = i + 1; j < n; ++j) {
                for (int k = j; k < n; ++k) {
                    if ((tot ^ sg[i] ^ sg[j] ^ sg[k]) == 0) {
                        if (cnt == 0) { ai = i; aj = j; ak = k; }
                        ++cnt;
                    }
                }
            }
        }
        cout << ai << ' ' << aj << ' ' << ak << '\n' << cnt << '\n';
    }
    return 0;
}''', "洛谷 P3185 完整代码")],
      [P("单组时间 O(n³)，空间 O(n)。样例 1 得 sg=[4,2,1,0]、tot=5，唯一必胜步 0 2 3。")])],
    [P("竞赛用法：单颗棋子/豆子互不干扰且一步产生多颗新棋子时，拆为单元素 Multi-SG；找必胜步用异或增量 O(1) 判定归零。")],
    cover="覆盖：洛谷 P3185 / Multi-SG / 必胜步构造",
    tags=["模型：Multi-SG", "O(t·n³)", "坑：空瓶与 j=k 边界"],
    think=[
        ("如果把 P3185 中的「放入 2 颗豆子到 j, k」改成「放入 3 颗豆子到 j, k, l（i < j <= k <= l < n）」，SG 递推和必胜步判定要怎么改？",
         "结论：只需把两层循环扩成三层，异或三个后继 SG 值即可，核心框架零改动。理由：Multi-SG 定理对任意有限个子游戏的并联都成立，一颗豆子在 i 位置分裂成 j, k, l 三颗独立豆子时，后继状态的等效 SG 值就是 sg[j] ^ sg[k] ^ sg[l]；同理，判定必胜步只需检查 (tot ^ sg[i] ^ sg[j] ^ sg[k] ^ sg[l]) == 0。常见错路：以为只能分裂成 2 份才满足异或，或者忘记同位置两颗豆子异或会归零而误把 j==k==l 排除掉。"),
    ],
))

# ================================================================ 主题 3：树上删边游戏
SEC.append(INTRO(
    "树上删边游戏（Green Hackenbush）与 Colon 定理",
    what=[P("给定以 1 为根的有根树，双方轮流删一条边，与根不连通的整棵子树一并消失，无边可删者输。"
            "<b>Colon 定理（克朗原理）</b>给出自底向上公式：叶子 SG = 0，非叶节点 <code>SG(u) = ⊕_{v ∈ son(u)} (SG(v) + 1)</code>。")],
    can=[L([
        "O(n) 一遍 DFS 求解任意有根树的删边博弈胜负；",
        "多棵树组成的森林直接将各树根 SG 异或（树根间不再 +1）；",
        "仙人掌图可配合 <b>Fusion 原理</b>（偶环缩点贡献 0、奇环缩单边贡献 1）化归为树上 Colon 定理。",
    ])],
    frame=[
        DIAG(
            "mtree",
            cap="Colon 定理自底向上递推有根树各节点 SG 值",
            root={
                "t": "1: sg=5",
                "kids": [
                    {"t": "2: sg=3", "e": "+1→4", "kids": [
                        {"t": "4: sg=0", "e": "+1→1"},
                        {"t": "5: sg=1", "e": "+1→2", "kids": [
                            {"t": "6: sg=0", "e": "+1→1"},
                        ]},
                    ]},
                    {"t": "3: sg=0", "e": "+1→1"},
                ],
            },
            note="叶子 3、4、6 的 sg=0；节点 5 为 0+1=1；节点 2 为 (0+1)^(1+1)=3；根 1 为 (3+1)^(0+1)=4^1=5 != 0，先手必胜。",
        ),
        C("int dfs(int u, int fa) {\n"
          "    int sg = 0;\n"
          "    for (int v : adj[u])\n"
          "        if (v != fa) sg ^= (dfs(v, u) + 1);\n"
          "    return sg;\n"
          "}", "Colon 定理最小 DFS 骨架"),
    ],
    cover="覆盖：树上删边 / Colon 定理 / Fusion 原理",
    think=[
        ("在 Colon 定理公式 SG(u) = ⊕(SG(v) + 1) 中，为什么每个子树要先加 1 再异或，而不是直接异或子节点后再整体加 1？",
         "结论：加 1 对应的是连接 u 与 v 的那条独立父边，每条分支各自拥有一条连向 u 的边，必须先对各分支单独加 1 再把独立分支异或。理由：以 u 为根时，u 的不同子树分支之间互不干扰，各自形成独立子游戏；而对单个分支 (u-v 连着子树 v)，除了能在子树 v 内部删边得到状态 (SG(v') + 1) 外，还可以直接砍断 u-v 边得到空局势 0，因此整条分支的 SG 集合恰为 {0} ∪ {1, ..., SG(v)}，其 mex 为 SG(v) + 1。常见错路：写成 (⊕ SG(v)) + 1，对两棵叶子构成的 V 字形树会算出 (0^0)+1=1，实际两片叶子等价于两堆各 1 颗石子，SG 应为 1^1=0（后手胜）。"),
    ],
))

SEC.append(DERIVE(
    "Colon 定理从单链竹子到一般有根树的归纳推导",
    [P("问题：树上删边后整棵子树会连带消失，如何证明在根节点 u 下每棵子树 v 的贡献恰好是 SG(v) + 1？")],
    [("第一步：单链（竹子）与一条父边的「+1」效应",
      [P("长度为 L 的单链，删去第 k 条边等价于把链长缩到 k - 1（0 &lt;= k - 1 &lt; L），正是 Nim 单堆 L，故 SG = L。"
         "对任意子树 v 顶部接一条父边 (u, v)：若直接砍断 (u, v) 得到空态 0；若在子树 v 内部操作，由归纳假设各后继子树的 SG 覆盖 0 .. SG(v) - 1，接上父边后对应覆盖 1 .. SG(v)，故整条分支的 mex 严格等于 <code>SG(v) + 1</code>。")],
      [P("验证：叶子 v 的 SG(v) = 0，接一条父边变成单边链，贡献 0 + 1 = 1，完全吻合。")]),
     ("第二步：多分支独立并联与森林/仙人掌推广",
      [P("节点 u 的不同儿子分支仅在根 u 处交汇，砍断任一分支的边绝不影响其他分支，因此 u 是各独立分支的直和，由 SG 定理得 <code>SG(u) = ⊕(SG(v) + 1)</code>。"
         "若是多棵独立有根树组成的森林，各树根间无父边，直接异或各树根 SG 即可；若含仙人掌环，按 Fusion 原理偶环缩点、奇环缩单边后回归树上公式。")],
      [P("验证：V 字形树（根连两叶子）各分支贡献 0 + 1 = 1，总 SG = 1 ^ 1 = 0（等价两堆各 1 颗石子，后手胜）。")])],
    [P("结论：树上删边游戏满足 Colon 定理 <code>SG(u) = ⊕(SG(v) + 1)</code>，一遍 O(n) DFS 即可完成求解。")],
    cover="覆盖：Colon 定理归纳证明 / 森林与缩环",
))

SEC.append(WALK(
    "用法 · 树上删边游戏（Green Hackenbush）与 Colon 定理",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/AT_agc017_d" target="_blank" rel="noopener">洛谷 AT_agc017_d [AGC017D] Game on Tree</a> <span class="badge diff">提高+</span> —— n ≤ 10⁵ 个节点的树以 1 为根，两人轮流删边并丢弃不与 1 连通的子树，无边可删者输，输出胜者 Alice 或 Bob。'),
     C("输入：\n4\n1 2\n2 3\n1 4\n\n输出：\nAlice", "样例")],
    [("① 双向建树与自底向上 DFS 递推",
      [P("无向边双向存邻接表，DFS 传父节点 fa 避回头边；叶子自动返回 0，非叶节点累异或 <code>dfs(v, u) + 1</code>。"),
       C("int dfs(int u, int fa) {\n"
         "    int sg = 0;\n"
         "    for (int v : adj[u]) {\n"
         "        if (v == fa) continue;\n"
         "        sg ^= (dfs(v, u) + 1);\n"
         "    }\n"
         "    return sg;\n"
         "}", "Colon 定理 DFS")],
      [P("子节点汇总给父节点要 +1，若扩展成森林多树根合并则直接异或各树根结果，不再 +1。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

vector<vector<int>> adj;

int dfs(int u, int fa) {
    int sg = 0;
    for (int v : adj[u]) {
        if (v == fa) continue;
        sg ^= (dfs(v, u) + 1);
    }
    return sg;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    adj.assign(n + 1, {});
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    cout << (dfs(1, 0) != 0 ? "Alice\n" : "Bob\n");
    return 0;
}''', "洛谷 AT_agc017_d 完整可编译代码")],
      [P("时间 O(n)，空间 O(n)。样例中 sg(3)=sg(4)=0、sg(2)=1、sg(1)=(1+1)^(0+1)=3 ≠ 0，输出 Alice。")])],
    [P("竞赛用法：树上删边（或删非根节点及其子树）直接套用 Colon 定理 ⊕(SG(v)+1)，O(n) 求解；含环仙人掌配合 Tarjan 点双缩环。")],
    cover="覆盖：树上删边 / Colon 定理 / 洛谷 AT_agc017_d",
    tags=["模型：树上删边", "O(n)", "坑：多树并联误加 1"],
    think=[
        ("在树上删边游戏中，如果把规则改为「每次删去一个非根节点以及它所在的整棵子树」（即删点而不是删边），Colon 定理还能直接用吗？",
         "结论：完全等价，公式丝毫不变！理由：在有根树中，除根节点外的每一个节点 v 都与它通往父节点的那条唯一父边一一对应；删掉节点 v 连同子树，与砍断 v 的父边并丢弃不连通子树，产生的新树集合完全相同。因此两种描述是同一个博弈。常见错路：试图重新给点定义复杂的 mex 递推，没有发现点与父边的一一对应关系。"),
    ],
))

# 对比图
SEC.append(DIAG(
    "compare",
    cap="基础 SG vs 三大进阶 SG 模型对照",
    left=("阶梯 Nim & 树上删边（结构化约简）", [
        "阶梯 Nim：偶数层镜像抵消，只异或奇数层，O(n)",
        "树上删边：Colon 定理自底向上 ⊕(SG(v)+1)，O(n)",
        "无需显式维护 mex 数组，直接从图/序列结构出答案",
    ]),
    right=("Multi-SG（分裂型递推与优化）", [
        "单态分裂成多子游戏，后继 SG 为子游戏异或和",
        "小状态直接 O(状态×转移) 暴力 mex 预处理（如 P3185）",
        "大状态常需结合数论分块（如 P3235）或打表找二进制通项（如 P2148）",
    ]),
))

# 易错与动手复现
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（阶梯 Nim 搞反奇偶层）：</b>永远从「离出口（地面）最近的台阶为第 1 级」开始数奇数层；在差分序列中右端是出口时，应从 i = n 开始以步长 -2 累加异或。",
    "<b>错 2（Multi-SG 递归公用 vis 数组）：</b>在记忆化递归计算 <code>get_sg(x)</code> 时，如果边递归边往全局 <code>vis</code> 数组写标记，子调用会覆盖父调用的标记！必须先用局部数组收集全部后继异或值，等递归返回后再统一标记求 mex。",
    "<b>错 3（Colon 定理漏加 1 或多加 1）：</b>子节点向上汇总给父节点必须先 +1 再异或；但森林里多棵独立有根树合并总局面时，各树根的 SG 值直接异或，绝不能再 +1。",
    "<b>错 4（P3185 枚举必胜步漏判空瓶或 j = k）：</b>起点 i 必须满足 p[i] &gt; 0，而目标 j, k 可以是空瓶且允许 j == k。",
]))

SEC.append(REPRO(
    "默写 P3185 的 Multi-SG 递推与字典序枚举代码，手造 n = 5 的随机局面与暴力胜负态搜索对拍。",
    "手画一棵 7 个节点的有根树，先用 Colon 定理口算 SG(1)，再用暴力枚举删每条边验证根节点的真实 SG 值是否完全一致。",
))

# 数学补给
M = MATH("数论分块在 Multi-SG 中的奇偶周期优化与复杂度估算", [
    P("在挑战题 2（洛谷 P3235 [HNOI2014] 江南乐）中，将一堆大小为 x（x &gt;= F）的石子尽量均匀地分成 m 份（2 &lt;= m &lt;= x），会得到 r = x mod m 份大小为 q + 1 的堆与 m - r 份大小为 q 的堆（其中 q = ⌊x / m⌋）。根据 Multi-SG，该分裂结果的等效 SG 值只取决于 r 和 m - r 的<b>奇偶性</b>。"),
    P("当 m 在数论分块的同一段 [l, R]（R = ⌊x / q⌋）内每增加 1 时，r 减少 q、m - r 增加 q + 1；当 m 增加 2 时，r 减少 2q（奇偶不变），m - r 增加 2q + 2（奇偶也不变）！因此每一段数论分块至多产生 2 种不同的异或结果（只需检查 m = l 和 m = min(l + 1, R)）。单次求 sg(x) 的复杂度从 O(x) 骤降为 O(√x)，配合记忆化在 x &lt; 10^5 范围内只需数毫秒即可跑完。"),
])

# 自测清单
CHECK = [
    "能独立证明阶梯 Nim 为何只与奇数层有关，并能把单调序列/数轴棋子题通过差分转化为阶梯 Nim。",
    "能写出 Multi-SG 的 mex 递推，并在总异或和的基础上枚举构造字典序最小的必胜第一步。",
    "能用 Colon 定理 O(n) 求解树上删边游戏，并清楚森林并联与仙人掌缩环的处理规则。",
]

# 挑战题 1 与挑战题 2
CH1 = CH(
    "[POI 2009] KAM-Pebbles", "P3480", "提高+", "https://www.luogu.com.cn/problem/P3480",
    [P("有 u 组数据（u &lt;= 10），每组给定 n 堆石子（1 &lt;= n &lt;= 1000），初始数量满足 0 &lt;= a_1 &lt;= a_2 &lt;= ... &lt;= a_n &lt;= 10^9。两人轮流从任意一堆中取走至少 1 颗石子，但取完后必须保持序列单调不降（a_0 = 0）。不能操作者输。先手必胜输出 TAK，否则输出 NIE。")],
    sample="输入：\n2\n2\n2 2\n3\n1 2 4\n\n输出：\nNIE\nTAK",
    hint=[
        "单调不降约束意味着第 i 堆最多只能减少 a_i - a_{i-1} 颗石子，考虑定义差分数组 c_i = a_i - a_{i-1}。",
        "观察减少 a_i 时，c_i 与 c_{i+1} 各自怎么变化，这对应哪种经典模型？",
    ],
    idea=[
        "令 c_i = a_i - a_{i-1}（a_0 = 0）。从第 i 堆取走 x 颗石子（1 &lt;= x &lt;= c_i）后，c_i 减少 x，而当 i &lt; n 时 c_{i+1} 恰好增加 x；当 i = n 时这 x 颗石子直接离开数组。",
        "这正是以最右端（n + 1 位置）为地面的阶梯 Nim：台阶 n 是第 1 级，台阶 n - 1 是第 2 级，依此类推。",
        "只需从 i = n 开始每次减 2，将所有奇数级台阶的 c_i 异或起来；结果非 0 输出 TAK，为 0 输出 NIE，单组时间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int u;
    if (!(cin >> u)) return 0;
    while (u--) {
        int n;
        cin >> n;
        vector<int> a(n + 1, 0), c(n + 1, 0);
        for (int i = 1; i <= n; ++i) {
            cin >> a[i];
            c[i] = a[i] - a[i - 1];
        }
        int xsum = 0;
        for (int i = n; i >= 1; i -= 2) {
            xsum ^= c[i];
        }
        cout << (xsum ? "TAK\n" : "NIE\n");
    }
    return 0;
}''',
    explain=[
        ("c[i] = a[i] - a[i - 1]", "用相邻差值表示每一级阶梯上的可用石子数"),
        ("for (int i = n; i >= 1; i -= 2)", "出口在右端，故第 n, n-2, n-4... 堆是距离出口为奇数的台阶"),
    ],
    pitfalls=[
        "从 i = 1 开始每隔 2 个异或，当 n 为偶数时会错把偶数阶梯当成奇数阶梯。",
        "忘记把 a[0] 初始化为 0，导致第 1 堆的合法可取上限算错。",
    ],
)

CH2 = CH(
    "[HNOI2014] 江南乐", "P3235", "省选-", "https://www.luogu.com.cn/problem/P3235",
    [P("给定整数 F 和 T 组游戏（T &lt; 100，F &lt; 10^5）。每组游戏有 N 堆石子（N &lt; 100，每堆石子数 &lt; 10^5）。每次操作任选一堆数量 &gt;= F 的石子，并任选整数 M &gt;= 2，将其尽量平均地分成 M 堆（最大堆与最小堆石子数之差不超过 1）。当所有堆均严格小于 F 时当前玩家输。输出一行 T 个由空格隔开的 0 或 1（1 表示先手胜，0 表示后手胜）。")],
    sample="输入：\n4 3\n1 1\n1 2\n1 3\n1 5\n\n输出：\n0 0 1 1",
    hint=[
        "单堆分裂成 M 堆后，各堆互不干扰，属于典型的 Multi-SG 模型；且相同的堆成对异或会互相抵消，只看各大小堆数的奇偶性。",
        "直接枚举 M ∈ [2, x] 求 SG(x) 是 O(x) 的，用数论分块按商 q = floor(x / M) 分段，分析同一段内 M 增加 2 时两类堆数奇偶性的变化。",
    ],
    idea=[
        "当 x &lt; F 时无法分裂，SG(x) = 0；当 x &gt;= F 时，选定 M 后有 r = x % M 堆大小为 q + 1，以及 M - r 堆大小为 q（q = x / M），等效异或值为 (r &amp; 1 ? SG(q + 1) : 0) ^ ((M - r) &amp; 1 ? SG(q) : 0)。",
        "对商 q = x / M 做数论分块，每段区间 [l, R]（R = x / q）中，M 每加 2 则 r 与 M - r 均变化偶数，奇偶性完全周期为 2，故每段只需检查 M = l 和 M = min(l + 1, R) 两个值！",
        "采用记忆化搜索 + 局部 vector 收集后继 SG 值（避免递归破坏全局标记数组），单次求 SG(x) 仅 O(√x)，总耗时极快。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXV = 100005;
int F;
int sg[MAXV];
int vis[MAXV], timer_id = 0;

int get_sg(int x) {
    if (x < F) return 0;
    if (sg[x] != -1) return sg[x];
    vector<int> nxt;
    for (int l = 2, r; l <= x; l = r + 1) {
        int q = x / l;
        r = x / q;
        int lim = min(r, l + 1);
        for (int m = l; m <= lim; ++m) {
            int rem = x % m;
            int val = 0;
            if (rem & 1) val ^= get_sg(q + 1);
            if ((m - rem) & 1) val ^= get_sg(q);
            nxt.push_back(val);
        }
    }
    ++timer_id;
    for (int v : nxt) {
        if (v < MAXV) vis[v] = timer_id;
    }
    int g = 0;
    while (vis[g] == timer_id) ++g;
    return sg[x] = g;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T >> F)) return 0;
    memset(sg, -1, sizeof(sg));
    for (int tc = 0; tc < T; ++tc) {
        int n;
        cin >> n;
        int xsum = 0;
        for (int i = 0; i < n; ++i) {
            int a;
            cin >> a;
            xsum ^= get_sg(a);
        }
        if (tc) cout << ' ';
        cout << (xsum ? 1 : 0);
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("int lim = min(r, l + 1);", "同一数论分块内奇偶性周期至多为 2，只检查段首的 l 与 l+1 即可覆盖全部后继异或值"),
        ("vector<int> nxt; ... ++timer_id;", "先递归收集全部后继值，再统一用时间戳打标记求 mex，彻底避免递归互相污染 vis 数组"),
        ("if (x < F) return 0;", "石子数小于 F 无法拆分，SG 值为 0"),
    ],
    pitfalls=[
        "在递归调用 get_sg(q) 之前就往全局 vis 数组写标记，会被子递归的时间戳覆盖导致算错 mex。",
        "忘记当 m == x 时也会分裂成 x 堆大小为 1 的石子（q = 1, rem = 0），循环上界必须是 l <= x 而不是 l < x。",
    ],
)

LESSONS = [LESSON(
    141, "SG 进阶：阶梯 Nim、Multi-SG 与树上删边",
    "掌握阶梯 Nim 奇偶抵消、Multi-SG 分裂递推与树上删边 Colon 定理的推导和代码模板。",
    75, ["阶梯Nim", "Multi-SG", "树上删边", "Colon定理"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 组合博弈进阶（阶梯 Nim / Multi-SG / 删边游戏）", "贾志豪《组合游戏略述——浅谈 SG 游戏的若干拓展及变形》"],
)]
