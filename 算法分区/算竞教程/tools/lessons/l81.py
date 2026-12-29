# -*- coding: utf-8 -*-
"""第 81 节 · Prüfer 序列、树哈希与树分块"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "树论进阶中除了路径与分治维护外，还有三把专门解决「树计数、树等价判定、树上分块维护」的瑞士军刀："
    "<b>Prüfer 序列</b>建立有标号无根树与定长序列的一一双射，把树计数转化为多重集排列；"
    "<b>树哈希</b>把无序树压缩为抗碰撞 64 位指纹，在线性时间内解决树同构与换根同构；"
    "<b>树分块（王室联邦法）</b>将任意形态的树稳定切分为规模在 [B, 3B] 的连通块，支撑树上莫队与块状维护。"
))
SEC.append(Q("Prüfer 把树压成序列做计数，树哈希把树压成指纹判同构，树分块把树切成块降维度。"))

# ================================================================ 主题 1：Prüfer 序列
SEC.append(INTRO(
    "Prüfer 序列：有标号无根树与序列的一一双射",
    what=[P(
        "对一棵有 n 个带标号节点（1..n，n &ge; 2）的无根树，反复执行以下操作直到只剩 2 个节点："
        "<b>找出当前编号最小的叶子节点，将其唯一邻点的编号追加到序列末尾，然后删去该叶子</b>。"
        "最终得到的长度为 <b>n - 2</b>、每个元素取值在 1..n 的序列，称为该树的 <b>Prüfer 序列</b>。"
    )],
    can=[L([
        "<b>树与序列 O(n) 互转</b>：利用单调右移指针 <code>ptr</code>，无需堆即可在线性时间内完成树转 Prüfer 序列与序列还原无根树；",
        "<b>有标号树计数</b>：节点 i 在 Prüfer 序列中恰好出现 <code>deg[i] - 1</code> 次，直接导出 Cayley 公式（n 节点有标号无根树共 n<sup>n-2</sup> 棵）与给定度数序列的树计数；",
        "<b>适用边界</b>：仅针对「有标号无根树」（若为有根树则方案数乘 n）；n = 1 时序列无意义需特判。"
    ])],
    frame=[
        C(r'''// 线性指针法的核心状态（规定以 n 为根，fa[1..n-1] 存父亲）
int fa[N], deg[N], p[N];
// 树转 Prüfer：deg[u] 统计 u 的儿子数，叶子的 deg == 0
// Prüfer 转树：deg[u] = 1 + (u 在序列 p 中出现次数)，叶子的 deg == 1''', "基本框架与度数定义"),
        T(["核心性质", "结论表达", "典型用途"], [
            ["序列长度", "恰为 n - 2（n &ge; 2）", "最后剩 2 个点（必含 n），无需再记录"],
            ["出现次数", "点 i 出现次数 = deg[i] - 1", "叶子不出现；度数确定即多重集确定"],
            ["一一双射", "n 点无根树 &harr; [1, n]<sup>n-2</sup>", "直接得 Cayley 公式 n<sup>n-2</sup>"],
            ["时间复杂度", "单调指针 O(n)（优先队列 O(n log n)）", "n = 5&times;10<sup>6</sup> 必须用 O(n) 指针法"],
        ]),
        DIAG("array", cap="6 节点树（边：1-4, 3-2, 2-4, 4-5, 5-6）的 Prüfer 序列 [4, 2, 4, 5]",
             cells=["4", "2", "4", "5"], idx=True, hl=[0, 2],
             marks={0: "删叶1", 1: "删叶3", 2: "删叶2", 3: "删叶4"},
             note="叶集合演变：{1,3,6}→删1记4→{3,6}→删3记2→{2,6}→删2记4→{4,6}→删4记5→剩边(5,6)；点4出现2次(度3)、点2与5各1次(度2)"),
    ],
    cover="覆盖：Prüfer 定义 / 度数性质 / 双射关系",
    think=[
        ("为什么任意 n 节点无根树做完 n - 2 次删叶后，剩下的最后两个节点中必然包含编号最大的点 n？",
         "结论：因为任意不少于 3 个点的树至少有 2 个叶子，编号最大的点 n 永远不可能是「编号最小的叶子」。理由：在剩余点数 k >= 3 时，树中必存在至少两个度为 1 的叶子节点，即便点 n 当前也是叶子，另一个叶子的编号也严格小于 n，因此每次选最小叶子都绝不会删掉点 n。直到仅剩 2 个点时过程结束，点 n 必然留在最后的唯一剩余边上。常见错路：在树转 Prüfer 时随便选 1 号点当根，结果 1 号点可能在某步成为最小叶子被删掉，破坏父指针方向。"),
    ],
))

SEC.append(DERIVE(
    "Prüfer 互转的线性优化：为什么单调指针 ptr 就能替代小根堆",
    [P("问题：每次找编号最小的叶子若用优先队列需要 O(n log n)，当 n = 5&times;10<sup>6</sup> 时必然超时。能否在 O(n) 时间内维护当前最小叶子？")],
    [("① 删叶后新叶子的编号分布规律",
      [P("设指针 <code>ptr</code> 从 1 开始单调向右扫描，始终指向当前已知的最小叶子（<code>ptr</code> 左侧已无未删叶子）。假设我们删掉当前最小叶子 <code>leaf</code>，并让其父亲 <code>v = fa[leaf]</code> 的剩余儿子数减 1。只有 <code>v</code> 可能成为新叶子：若 <code>v</code> 变成叶子且 <code>v &lt; ptr</code>，由于 <code>ptr</code> 左侧原本没有其他叶子，<code>v</code> 必然立刻成为全局唯一最小叶子，下一步直接删 <code>v</code>（<code>ptr</code> 保持不动）；否则 <code>ptr</code> 左侧依旧无叶子，只需把 <code>ptr</code> 继续右移找到下一个 <code>deg == 0</code> 的点。")],
      [P("验证：手算 5 节点链 <code>2-3-1-4-5</code>（根为 5）：<code>ptr=2</code>，删 2 记 3；3 变叶但 3 &gt; 2，<code>ptr</code> 右移到 3；删 3 记 1，1 变叶且 <code>1 &lt; ptr(3)</code>，立刻取 <code>leaf=1</code> 不动 <code>ptr</code>；删 1 记 4，4 变叶且 4 &gt; 3，<code>ptr</code> 右移到 4。指针全程只增不减，总移动次数 &le; n。")]),
     ("② 序列还原树时的完全对称性",
      [P("已知序列 <code>p[1..n-2]</code>，每个点的初始度数 <code>deg[i] = 1 + cnt(i)</code>。每一步当前最小叶子 <code>leaf</code> 必然连向 <code>v = p[i]</code>（因为 <code>leaf</code> 不在后续序列中，是此刻最小的叶子），令 <code>fa[leaf] = v</code> 并使 <code>deg[v]--</code>。同样仅需判断 <code>deg[v] == 1 &amp;&amp; v &lt; ptr</code> 决定立刻复用 <code>v</code> 还是右移 <code>ptr</code>；循环 n - 2 步后，最后剩下的那个 <code>leaf</code> 直接连向根 <code>n</code>（<code>fa[leaf] = n</code>）。")],
      [P("验证：对 <code>p = [3, 1, 4]</code>（n = 5），初始 <code>deg = [?, 2, 1, 2, 2, 1]</code>，<code>ptr = 2</code>：先后连 <code>fa[2]=3</code>、<code>fa[3]=1</code>（1 &lt; 3 立刻转 <code>leaf=1</code>）、<code>fa[1]=4</code>、最后 <code>fa[4]=5</code>，完整还原链 <code>2-3-1-4-5</code>。")])],
    [P("结论：因为每次至多产生一个新叶子，用一个只增不减的指针 <code>ptr</code> 加当前变量 <code>leaf</code>，即可在严格 O(n) 时间与 O(n) 空间内完成树与 Prüfer 序列的双向转换。")],
    cover="覆盖：O(n) 单调指针正确性与双射还原",
    think=[
        ("如果在树转 Prüfer 时删掉 leaf 后产生了新叶子 v < ptr，紧接着又删掉 v 产生更小的新叶子 w < ptr，单调指针法还能正确处理连续向左跳跃吗？",
         "结论：完全正确，且不需要回退 ptr。理由：ptr 的不变量是「所有编号小于 ptr 且不等于当前 leaf 的点，要么已删除、要么度数仍大于 0」。当 leaf 指向 v (< ptr) 时，ptr 左侧仍然只有 v 这一个叶子；删掉 v 后若产生新叶子 w < ptr，w 同样成为 ptr 左侧唯一的新叶子，继续令 leaf = w 即可；直到某次不再产生小于 ptr 的新叶子，才从原 ptr 位置继续右移。因此无论连续向左跳多少次，ptr 都绝不会漏掉任何叶子，且全程总步数严格 O(n)。常见错路：每次遇到 v < ptr 就把 ptr 改成 v，导致后续反复重扫已删区间退化成 O(n^2)。"),
    ],
))

SEC.append(WALK(
    "Prüfer 模板落地：O(n) 树与 Prüfer 序列双向转换",
    [P('例题 · 【模板】Prüfer 序列 · <a href="https://www.luogu.com.cn/problem/P6086" target="_blank" rel="noopener">洛谷 P6086</a> <span class="badge diff">提高+</span> —— 给定 n &le; 5&times;10<sup>6</sup> 与操作类型 m &isin; {1, 2}：m = 1 给出以 n 为根的父数组 f<sub>1..n-1</sub>，求 Prüfer 序列 p<sub>1..n-2</sub> 的校验异或和 &oplus;<sub>i=1..n-2</sub>(i &times; p<sub>i</sub>)；m = 2 给出 p<sub>1..n-2</sub>，还原以 n 为根的 f<sub>1..n-1</sub> 并输出 &oplus;<sub>i=1..n-1</sub>(i &times; f<sub>i</sub>)。')],
    [("① 树转 Prüfer 序列（O(n) 指针法）",
      [C(r'''void treeToPrufer(int n) {
    for (int i = 1; i < n; ++i) {
        cin >> fa[i];
        ++deg[fa[i]];                 // deg 存儿子数，叶子的 deg == 0
    }
    int ptr = 1;
    while (deg[ptr]) ++ptr;
    int leaf = ptr;
    for (int i = 1; i <= n - 2; ++i) {
        int v = p[i] = fa[leaf];
        if (--deg[v] == 0 && v < ptr) {
            leaf = v;                 // 新叶子在 ptr 左侧，立刻处理且不动 ptr
        } else {
            ++ptr;
            while (deg[ptr]) ++ptr;
            leaf = ptr;
        }
    }
}''', "树转 Prüfer 核心代码"),
       DIAG("flow", cap="Prüfer 线性指针法双向转换核心流程", items=[
           "统计度数：树转序列记儿子数 deg[fa[i]]++；序列转树记总度 deg[p[i]]++（初值 1）",
           {"c": "int ptr = 1; while (isNotLeaf(ptr)) ++ptr; leaf = ptr;", "t": "定位全局第一个最小叶子"},
           {"c": "v = fa[leaf] 或 fa[leaf] = v = p[i]; --deg[v];", "t": "记录序列或连父边，令邻点度数减 1"},
           {"q": "v 成为新叶子且 v < ptr？", "yes": "leaf = v（保持 ptr 不动）", "no": "ptr 单调右移至下一个叶子，leaf = ptr"},
           "循环 n - 2 轮；若为序列转树，最后令 fa[leaf] = n",
       ])],
      [P("以 n 为根使根永远留在最后，避免处理无根树临时删边；注意校验异或和 <code>1LL * i * p[i]</code> 必须强转 64 位整型。")]),
     ("② Prüfer 序列还原树（O(n) 指针法）",
      [C(r'''void pruferToTree(int n) {
    for (int i = 1; i <= n; ++i) deg[i] = 1;
    for (int i = 1; i <= n - 2; ++i) {
        cin >> p[i];
        ++deg[p[i]];                  // 总度数 = 1 + 出现次数
    }
    int ptr = 1;
    while (deg[ptr] != 1) ++ptr;
    int leaf = ptr;
    for (int i = 1; i <= n - 2; ++i) {
        int v = p[i];
        fa[leaf] = v;
        if (--deg[v] == 1 && v < ptr) {
            leaf = v;
        } else {
            ++ptr;
            while (deg[ptr] != 1) ++ptr;
            leaf = ptr;
        }
    }
    fa[leaf] = n;                     // 最后剩余的叶子与根 n 相连
}''', "Prüfer 转树核心代码")],
      [P("n = 2 时循环执行 0 次，直接落到 <code>fa[1] = 2</code>，无需额外特判。")]),
     ("③ 完整程序（P6086）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 5000005;
int fa[N], p[N], deg[N];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    long long ans = 0;
    if (m == 1) {
        for (int i = 1; i < n; ++i) {
            cin >> fa[i];
            ++deg[fa[i]];
        }
        int ptr = 1;
        while (deg[ptr]) ++ptr;
        int leaf = ptr;
        for (int i = 1; i <= n - 2; ++i) {
            int v = p[i] = fa[leaf];
            if (--deg[v] == 0 && v < ptr) leaf = v;
            else {
                ++ptr;
                while (deg[ptr]) ++ptr;
                leaf = ptr;
            }
        }
        for (int i = 1; i <= n - 2; ++i) ans ^= 1LL * i * p[i];
    } else {
        for (int i = 1; i <= n; ++i) deg[i] = 1;
        for (int i = 1; i <= n - 2; ++i) {
            cin >> p[i];
            ++deg[p[i]];
        }
        int ptr = 1;
        while (deg[ptr] != 1) ++ptr;
        int leaf = ptr;
        for (int i = 1; i <= n - 2; ++i) {
            int v = p[i];
            fa[leaf] = v;
            if (--deg[v] == 1 && v < ptr) leaf = v;
            else {
                ++ptr;
                while (deg[ptr] != 1) ++ptr;
                leaf = ptr;
            }
        }
        fa[leaf] = n;
        for (int i = 1; i < n; ++i) ans ^= 1LL * i * fa[i];
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度严格 O(n)，空间 3 个 5&times;10<sup>6</sup> 的 int 数组约 60 MB，轻松通过 5&times;10<sup>6</sup> 规模。")])],
    [P("竞赛用法：见到「带标号无根树计数」「给定每个点度数（或部分度数限制）求树方案数」「k 个连通块连成一棵树的方案数（广义 Cayley 公式 n<sup>k-2</sup> &prod; s<sub>i</sub>）」优先切入 Prüfer 序列。")],
    cover="覆盖：洛谷 P6086 / Prüfer 线性互转",
    tags=["模型：树与序列双射", "O(n)", "坑：校验和防 int 溢出"],
))

# ================================================================ 主题 2：树哈希与树同构
SEC.append(INTRO(
    "树哈希：非线性混合与无根树同构判定",
    what=[P(
        "<b>树哈希（Tree Hash）</b>为每棵无序有根树分配一个 64 位无符号整数指纹，使得同构的子树必有相同哈希值，不同构的子树碰撞概率极低。"
        "由于子节点无序，聚合运算必须满足<b>交换律</b>（如自然溢出加法），但为防被针对性构造碰撞，每个子树的哈希必须先经过<b>非线性位混合函数</b> <code>shift(x)</code> 再累加。"
    )],
    can=[L([
        "<b>有根树同构判定</b>：单遍 DFS 在 O(n) 时间内算出所有子树哈希，判对称子树或重复子树结构；",
        "<b>无根树同构判定</b>：找出树的重心（至多 2 个）作为规范根，或用换根 DP 在 O(n) 时间内求出以每个点为根的哈希值集合；",
        "<b>支持可逆删除</b>：因为父节点汇总用的是加法 <code>H(u) = mask + &sum; shift(H(v))</code>，换根或删去某棵子树只需做 <code>uint64_t</code> 减法，极易扩展到换根 DP。"
    ])],
    frame=[
        C(r'''using u64 = unsigned long long;
const u64 MASK = chrono::steady_clock::now().time_since_epoch().count() ^ 0x9e3779b97f4a7c15ULL;

u64 shift(u64 x) {
    x ^= MASK;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    x ^= MASK;
    return x;
}
// 递归计算有根子树哈希：h[u] = 1 + sum_{v in child(u)} shift(h[v])''', "抗碰撞非线性位混合树哈希骨架"),
        DIAG("compare", cap="简单线性树哈希 vs 非线性位混合树哈希（xorshift + 随机盐）",
             left=("简单求和 / 固定多项式哈希", [
                 "直接 h[u] = 1 + sum(h[v] * P) 或异或和",
                 "异或和在两棵相同子树并列时直接抵消为 0",
                 "固定系数多项式易被卡哈希构造碰撞（如 BJOI/NOIP 毒瘤数据）",
             ]),
             right=("非线性 xorshift + 运行期随机盐", [
                 "h[u] = 1 + sum(shift(h[v]))，保留加法交换律与可逆减法",
                 "三步位移异或彻底打乱高低位，无明显代数结构",
                 "混入运行期随机盐 MASK，离线出题人无法针对性构造反例",
             ])),
    ],
    cover="覆盖：抗卡树哈希 / 加法可逆性 / 无根树规范化",
    think=[
        ("为什么树哈希汇总子节点时用加法 sum(shift(h[v])) 而不用异或 xor(shift(h[v]))？",
         "结论：用异或会导致两棵完全同构的兄弟子树哈希相互抵消为 0，立刻产生致命碰撞。理由：若节点 u 下挂着两棵完全相同的子树 T，异或汇总满足 shift(h(T)) ^ shift(h(T)) == 0，结果节点 u 算出的哈希值和一个没有任何儿子的单点叶子完全一模一样，任何偶数个同构兄弟都会彻底「隐身」。而使用 uint64_t 自然溢出加法既满足无序子树的交换律，又能区分不同重数的同构子树，同时还保留了减法可逆性以支持 O(n) 换根。常见错路：以为异或更快就随手把 += 写成 ^=。"),
    ],
))

SEC.append(DERIVE(
    "无根树同构规范化：为什么取重心或全部换根哈希等价于无根树同构",
    [P("问题：两棵无根树没有指定根节点，且节点编号已被任意打乱。如何把「是否存在一种重标号使两树完全相同」降维为两个指纹的直接比较？")],
    [("① 重心是无根树的结构不变量",
      [P("节点 u 是树的重心，当且仅当删去 u 后最大连通块大小 &le; &lfloor;n / 2&rfloor;。任何同构映射都是保持邻接关系的双射，必然保持每个连通块的大小，因此两棵同构无根树的重心必然一一对应。一棵树至多有 2 个重心（且当有 2 个时必定相邻）。")],
      [P("验证：对 4 节点链 <code>1-2-3-4</code>，重心集合为 <code>{2, 3}</code>；重标号后无论编号怎么变，中间两个点仍是重心，以它们为根算出的两个有根树哈希排序后形成的有序二元组必完全相同。")]),
     ("② 换根 O(n) 求出所有点为根的哈希（推广到删叶、局部匹配）",
      [P("在有根 DFS 算出向下的 <code>down[u] = 1 + &sum;<sub>v&isin;son(u)</sub> shift(down[v])</code> 后，再做一次自顶向下换根 DFS：设 <code>allH[u]</code> 为以 u 为根时的整树哈希，则从父 u 转移到子 v 时，把 v 子树从 u 中剥离得到的「u 方向补树哈希」为 <code>up = allH[u] - shift(down[v])</code>，于是 <code>allH[v] = down[v] + shift(up)</code>。")],
      [P("验证：对边 <code>1-2</code>，<code>down[2]=1</code>，<code>down[1]=1+shift(1)</code>，<code>allH[1]=1+shift(1)</code>；换根到 2 时 <code>up = allH[1]-shift(1) = 1</code>，<code>allH[2] = 1 + shift(1)</code>，与 1 对称相等。")])],
    [P("结论：判两棵无根树同构只需比较其重心（1 或 2 个）的有序哈希对（O(n)）；涉及多棵树或删叶/加叶匹配时，用 O(n) 换根树哈希求出所有点为根的哈希集合。")],
    cover="覆盖：重心规范根 / O(n) 换根树哈希公式",
    think=[
        ("如果一棵无根树恰好有两个重心 c1 和 c2，只随便选编号较小的重心算一次有根哈希可行吗？",
         "结论：不可行，必须同时计算 c1 和 c2 的哈希并排序组成有序对 (min, max)。理由：两棵同构树在编号被打乱后，原本对应 c1 的节点在另一棵树里可能编号比对应 c2 的节点更大；若两个重心两侧的子树本身不对称（例如 c1 挂一条链而 c2 挂一朵菊花），只选编号小的重心会分别选中不同侧的重心，导致同构树哈希不相等而 WA。把两者哈希排序成 pair(min, max) 后即可消除编号顺序依赖。常见错路：找重心时只保留第一个满足条件的最优点。"),
    ],
))

SEC.append(WALK(
    "用法 · 无根树同构判定：重心规范化 + 抗卡树哈希",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5043" target="_blank" rel="noopener">洛谷 P5043 【模板】树同构（[BJOI2015] 树的同构）</a> <span class="badge diff">提高+</span> —— 给出 M &le; 50 棵无根树（每棵点数 N &le; 50，以父数组格式输入），对每棵树输出与它同构的最小树编号。')],
    [("① 重心定位与有根树哈希函数",
      [C(r'''u64 calcHash(int u, int f, const vector<vector<int>>& g) {
    u64 h = 1;
    for (int v : g[u]) if (v != f) {
        h += shift(calcHash(v, u, g));
    }
    return h;
}
pair<u64, u64> canonicalHash(int n, const vector<vector<int>>& g) {
    vector<int> sz(n + 1), maxp(n + 1);
    vector<int> cents;
    function<void(int, int)> dfs = [&](int u, int f) {
        sz[u] = 1; maxp[u] = 0;
        for (int v : g[u]) if (v != f) {
            dfs(v, u);
            sz[u] += sz[v];
            maxp[u] = max(maxp[u], sz[v]);
        }
        maxp[u] = max(maxp[u], n - sz[u]);
        if (maxp[u] * 2 <= n) cents.push_back(u);
    };
    dfs(1, 0);
    u64 h1 = calcHash(cents[0], 0, g);
    u64 h2 = (cents.size() > 1) ? calcHash(cents[1], 0, g) : 0;
    if (h1 > h2) swap(h1, h2);
    return {h1, h2};
}''', "重心定位与无根树规范双指纹")],
      [P("一棵树最多找到 2 个满足 <code>2 * maxp[u] &le; n</code> 的重心；只有 1 个重心时第二维补 0 并排序，彻底消除输入编号干扰，且单棵树仅 O(n)。")]) ,
     ("② 完整程序（P5043）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

using u64 = unsigned long long;
const u64 MASK = chrono::steady_clock::now().time_since_epoch().count() ^ 0x9e3779b97f4a7c15ULL;

u64 shift(u64 x) {
    x ^= MASK;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    x ^= MASK;
    return x;
}

u64 calcHash(int u, int f, const vector<vector<int>>& g) {
    u64 h = 1;
    for (int v : g[u]) {
        if (v != f) h += shift(calcHash(v, u, g));
    }
    return h;
}

pair<u64, u64> canonicalHash(int n, const vector<vector<int>>& g) {
    vector<int> sz(n + 1), maxp(n + 1), cents;
    function<void(int, int)> dfs = [&](int u, int f) {
        sz[u] = 1;
        maxp[u] = 0;
        for (int v : g[u]) {
            if (v == f) continue;
            dfs(v, u);
            sz[u] += sz[v];
            maxp[u] = max(maxp[u], sz[v]);
        }
        maxp[u] = max(maxp[u], n - sz[u]);
        if (maxp[u] * 2 <= n) cents.push_back(u);
    };
    dfs(1, 0);
    u64 h1 = calcHash(cents[0], 0, g);
    u64 h2 = (cents.size() > 1) ? calcHash(cents[1], 0, g) : 0;
    if (h1 > h2) swap(h1, h2);
    return {h1, h2};
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m;
    if (!(cin >> m)) return 0;
    map<pair<int, pair<u64, u64>>, int> firstId;
    for (int id = 1; id <= m; ++id) {
        int n;
        cin >> n;
        vector<vector<int>> g(n + 1);
        for (int i = 1; i <= n; ++i) {
            int p;
            cin >> p;
            if (p != 0) {
                g[p].push_back(i);
                g[i].push_back(p);
            }
        }
        auto key = make_pair(n, canonicalHash(n, g));
        if (!firstId.count(key)) firstId[key] = id;
        cout << firstId[key] << '\n';
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("把点数 <code>n</code> 一同放进 key（<code>{n, {h1, h2}}</code>）可进一步杜绝不同规模树的意外碰撞；时间复杂度 O(&sum; n log M)。")])],
    [P("竞赛用法：单树判同构用重心规范哈希；若题目涉及「删一个叶子/改一条边后与另一棵树同构」，立刻切入换根树哈希 <code>allH[v] = down[v] + shift(allH[u] - shift(down[v]))</code>。")],
    cover="覆盖：树哈希 / 洛谷 P5043",
    tags=["模型：无根树同构", "O(n)", "坑：双重心与防卡随机盐"],
))

# ================================================================ 主题 3：树分块（王室联邦法）
SEC.append(INTRO(
    "树分块（王室联邦法）：把树稳定划分为 [B, 3B] 的连通块",
    what=[P(
        "普通序列分块可以简单按每 B 个元素一刀切，但树上存在高次数的菊花节点——直接按 DFS 序切块会导致同一块里的节点在树上四分五裂。"
        "<b>王室联邦树分块</b>通过自底向上 DFS 维护一个待分配点栈，保证划分出的每个省（块）满足："
        "① 块大小严格落在 <b>[B, 3B]</b> 之间；② 每个块指定一个「省会」（不必在块内），且从省会到块内任意节点的简单路径上，除省会本身外全部节点都属于该块。"
    )],
    can=[L([
        "<b>块大小与连通性双保证</b>：任意形态的树（包括菊花图与长链）均可在 O(n) 时间内完成分块，块大小上下界严格受控于 [B, 3B]；",
        "<b>树上莫队与树上分块基础</b>：确保块内节点距离或块间指针移动可控，是经典树上莫队排序关键字与在线树上分块的底层划分方式。"
    ])],
    frame=[
        C(r'''// 王室联邦树分块 DFS 骨架
void dfs(int u, int f) {
    int bot = top;                  // 记录进入 u 前的栈底快照
    for (int v : g[u]) if (v != f) {
        dfs(v, u);
        if (top - bot >= B) {       // 攒够至少 B 个未分配点，立刻切出一块
            cap[++bcnt] = u;        // 当前分叉点 u 成为该块省会
            while (top > bot) bel[stk[top--]] = bcnt;
        }
    }
    stk[++top] = u;                 // 最后把 u 自己压栈，留给 u 的祖先处理
}
// 根退出后，栈里剩余的 < B 个点统一并入最后一个省（bel[...] = bcnt）''', "王室联邦树分块最小骨架"),
        T(["参数 / 边界", "取值与证明要点"], [
            ["单次切块大小", "每次子树返回后栈增量至多 B - 1，故刚超过 B 时至多 2B - 1"],
            ["末块归并上界", "根节点退出后栈中剩余至多 B 个点，并入最后一个块后最大 3B - 1 &le; 3B"],
            ["无解判定", "当 n &lt; B 时无法凑出哪怕 1 个大小 &ge; B 的块，直接特判（或整体成 1 块）"],
        ]),
    ],
    cover="覆盖：王室联邦树分块 / 大小上界 3B",
    think=[
        ("在王室联邦树分块中，为什么必须在每棵子树 v 返回后立刻检查 top - bot >= B，而不是等 u 的所有儿子全部遍历完再统一检查一次？",
         "结论：若等所有儿子遍历完再检查，菊花图上一次可能攒下远超 3B 个点导致块大小超限 WA。理由：假设根节点 u 有 1000 个叶子儿子、B = 10，每个儿子返回后都只往栈里压 1 个点。若每返回一棵子树就检查 top - bot >= B，每攒满 10 个儿子就会立刻切出一个大小为 10 的省，块大小永远不超过 2B - 1；反之若等循环结束再切，1000 个叶子会被一次性塞进同一个块，严重违反 &le; 3B 的约束。常见错路：把 if (top - bot >= B) 写到了 for 循环外面。"),
    ],
))

SEC.append(WALK(
    "用法 · 王室联邦树分块：O(n) 构造合法分块与省会",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2325" target="_blank" rel="noopener">洛谷 P2325 [SCOI2005] 王室联邦</a> <span class="badge diff">省选-</span> —— 给定 n 个城市的树与块大小参数 B（1 &le; B &le; n &le; 1000），将所有城市划分成若干大小在 [B, 3B] 的省并为每省指定一个省会（允许省会不在该省内，允许多个省共用同一省会），满足省会到省内任意城市路径上除省会外全属该省。')],
    [("① DFS 栈切块与根部余点归并",
      [C(r'''void dfs(int u, int f) {
    int bot = top;
    for (int v : g[u]) {
        if (v == f) continue;
        dfs(v, u);
        if (top - bot >= B) {
            cap[++bcnt] = u;
            while (top > bot) bel[stk[top--]] = bcnt;
        }
    }
    stk[++top] = u;
}
// 主函数中：dfs(1, 0);
// if (bcnt == 0) cap[++bcnt] = 1; // 防止 n == B 且全压在根处未切块
// while (top) bel[stk[top--]] = bcnt;''', "王室联邦 DFS 与余点归并")],
      [P("注意当 <code>n == B</code> 时，根的每个子树增量都 &lt; B，直到最后把根压栈栈里才恰好有 B 个点，此时 <code>bcnt == 0</code>，必须先新建 1 号省再把栈清空并入！")]),
     ("② 完整程序（P2325）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 1005;
vector<int> g[N];
int n, B, stk[N], top = 0, bcnt = 0, bel[N], cap[N];

void dfs(int u, int f) {
    int bot = top;
    for (int v : g[u]) {
        if (v == f) continue;
        dfs(v, u);
        if (top - bot >= B) {
            cap[++bcnt] = u;
            while (top > bot) bel[stk[top--]] = bcnt;
        }
    }
    stk[++top] = u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> B)) return 0;
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }
    dfs(1, 0);
    if (bcnt == 0) cap[++bcnt] = 1;
    while (top) bel[stk[top--]] = bcnt;
    cout << bcnt << '\n';
    for (int i = 1; i <= n; ++i) {
        cout << bel[i] << (i == n ? '\n' : ' ');
    }
    for (int i = 1; i <= bcnt; ++i) {
        cout << cap[i] << (i == bcnt ? '\n' : ' ');
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度与空间复杂度均为 O(n)。因为每次弹出都是 <code>u</code> 的若干完整剩余子树，<code>u</code> 到块内任意点的路径必然只经过这些子树节点，天然满足连通约束。")])],
    [P("竞赛用法：该分块模板可直接作为树上莫队的块号生成器（以 <code>bel[u]</code> 为第一关键字、<code>dfn[v]</code> 为第二关键字排序），也可配合块内前缀/关键点维护树上路径询问。")],
    cover="覆盖：树分块 / 洛谷 P2325",
    tags=["模型：王室联邦树分块", "O(n)", "坑：bcnt==0 特判与循环内切块"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（Prüfer 指针法把 ptr 回退到 v）：</b>遇到新叶子 <code>v &lt; ptr</code> 时只应设置 <code>leaf = v</code>，切不可写 <code>ptr = v</code>，否则退化为 O(n<sup>2</sup>) 直接 TLE。",
    "<b>错 2（Prüfer 序列忘记 n = 1 或度数合法性检查）：</b>在做 Prüfer 计数题（如给定度数序列求树个数）时，n = 1 时合法度数是 d<sub>1</sub> = 0 而非 1；n &ge; 2 时任意 d<sub>i</sub> = 0 或 &sum; d<sub>i</sub> &ne; 2n - 2 均无解。",
    "<b>错 3（树哈希用异或汇总或漏双重心）：</b>用异或合并子树会让成对同构子树抵消为 0；无根树只取单个重心会在双重心不对称树上误判同构。",
    "<b>错 4（王室联邦法把切块判断写在循环外或漏判 bcnt == 0）：</b>把 <code>if (top - bot &gt;= B)</code> 移出循环会在菊花图切出超 3B 的大块；当所有子树均不足 B（例如 n = B）时 <code>bcnt</code> 为 0，不特判会把全部点分进 0 号非法省。",
]))

SEC.append(REPRO(
    "关闭参考，分别在 10 分钟内独立写出：O(n) Prüfer 互转（验证互转可逆）、换根树哈希（用随机打乱编号的同构树验证指纹全同）与王室联邦树分块（对随机树与菊花树检验所有块大小均在 [B, 3B]）。",
    "把树哈希中的 += 刻意改成 ^=，构造一棵根下挂两个相同叶子的 3 节点树与 1 节点单点树，观察两者哈希值瞬间碰撞。",
))

M = MATH("数学补给：Cayley 公式、树哈希碰撞概率与 3B 上界证明", [
    P("<b>1. Cayley 公式与多重集计数</b>：每棵 n 个带标号节点的无根树与一个长度为 n - 2、元素属于 {1, ..., n} 的 Prüfer 序列一一对应，因此 n 节点有标号无根树总数为 n<sup>n-2</sup>。若进一步指定节点 i 的度数为 d<sub>i</sub>（满足 &sum; d<sub>i</sub> = 2n - 2 且 d<sub>i</sub> &ge; 1），则点 i 在序列中恰好出现 d<sub>i</sub> - 1 次，树的总数恰为多重集排列数 (n - 2)! / &prod;<sub>i=1..n</sub> (d<sub>i</sub> - 1)!。"),
    P("<b>2. 树哈希碰撞估算</b>：采用 64 位无符号整数 + 运行期随机盐 <code>MASK</code> 的非线性混合函数，把哈希近似看作均匀分布。由生日悖论，对 M = 10<sup>5</sup> 棵不同子树两两比较，发生至少一次碰撞的概率约为 M<sup>2</sup> / (2 &times; 2<sup>64</sup>) &approx; 2.7 &times; 10<sup>-10</sup>，在竞赛场景下极其安全。"),
    P("<b>3. 王室联邦块大小上界 3B - 1</b>：任一子树返回时未切块的剩余点数 &le; B - 1。循环中某次刚满足 <code>top - bot &ge; B</code> 之前，栈增量至多 B - 1，加上刚返回的这棵子树至多 B - 1 个点，切出的每块大小严格落在 [B, 2B - 2]；根节点退出后，栈中剩余点数（含根节点）至多 B 个，将其并入最后一块后，最后一块大小至多 (2B - 2) + B = 3B - 2 &lt; 3B。"),
])

CHECK = [
    "能独立写出 O(n) 指针法实现树与 Prüfer 序列双向转换，并说明为何 ptr 无需回退。",
    "能写出防卡的非线性树哈希及 O(n) 换根树哈希公式，并正确处理无根树的双重心情况。",
    "能写出王室联邦树分块代码，并口述每块大小落在 [B, 3B] 且连通的证明思路。",
]

CH1 = CH(
    "[HNOI2004] 树的计数", "P2290", "提高+", "https://www.luogu.com.cn/problem/P2290",
    [P("给定 n 个节点（1 &le; n &le; 150）以及每个节点的目标度数 d<sub>1</sub>, ..., d<sub>n</sub>，求有多少棵不同的有标号无根树恰好满足该度数序列。保证合法答案不超过 10<sup>17</sup>。")],
    sample="输入：\n4\n2 1 2 1\n\n输出：\n2",
    hint=["由 Prüfer 序列双射，每个点 i 在序列中恰好出现 d_i - 1 次，答案就是多重集排列数 (n - 2)! / prod((d_i - 1)!)。",
          "n = 1 时必须特判（唯一合法度数为 d_1 = 0）；直接算 (n - 2)! 会远远超过 long long 上限，需要用质因数分解把分子分母约分后再相乘。"],
    idea=["先特判 n == 1：若 d[1] == 0 输出 1，否则输出 0。",
          "当 n >= 2 时，检查是否存在 d[i] <= 0 或 sum(d[i] - 1) != n - 2，不满足则直接输出 0。",
          "利用勒让德定理（或直接对 2..n-2 逐数质因数分解）统计 (n-2)! 中每个质因子 p 的指数，再减去每个 (d[i]-1)! 的质因子指数，最后把剩余质因子幂全部乘进 long long，全程不会中途溢出。时间复杂度 O(n^2)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> d(n + 1);
    for (int i = 1; i <= n; ++i) cin >> d[i];
    if (n == 1) {
        cout << (d[1] == 0 ? 1 : 0) << '\n';
        return 0;
    }
    int sum = 0;
    for (int i = 1; i <= n; ++i) {
        if (d[i] <= 0) {
            cout << 0 << '\n';
            return 0;
        }
        sum += d[i] - 1;
    }
    if (sum != n - 2) {
        cout << 0 << '\n';
        return 0;
    }
    vector<int> cnt(n + 1, 0);
    auto addFact = [&](int x, int sign) {
        for (int k = 2; k <= x; ++k) {
            int tmp = k;
            for (int p = 2; p * p <= tmp; ++p) {
                while (tmp % p == 0) {
                    cnt[p] += sign;
                    tmp /= p;
                }
            }
            if (tmp > 1) cnt[tmp] += sign;
        }
    };
    addFact(n - 2, 1);
    for (int i = 1; i <= n; ++i) addFact(d[i] - 1, -1);
    long long ans = 1;
    for (int p = 2; p <= n; ++p) {
        for (int k = 0; k < cnt[p]; ++k) ans *= p;
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("if (n == 1) cout << (d[1] == 0 ? 1 : 0)", "单点树没有边，唯一合法度数是 0，不能套用 n-2 公式"),
             ("addFact(n - 2, 1) 与 addFact(d[i] - 1, -1)", "在质因子指数空间完成分子分母约分，彻底规避 148! 溢出的问题")],
    pitfalls=["漏判 n = 1 且 d[1] = 0 会把唯一合法单点树错判成 0。",
              "若先算 (n - 2)! 再除，即使最终答案 <= 10^17，中间阶乘在 n = 25 时就已经溢出 long long。"],
)

CH2 = CH(
    "[JSOI2016] 独特的树叶", "P4323", "省选-", "https://www.luogu.com.cn/problem/P4323",
    [P("给定一棵 n 个节点的无根树 A（1 &le; n &le; 10<sup>5</sup>），以及一棵 n + 1 个节点的无根树 B。已知 B 是在 A 上任选一个节点加挂一个新叶子并重新随机标号得到的，求 B 中编号最小的可能是新增叶子的节点。")],
    sample="输入：\n5\n1 2\n2 3\n3 4\n3 5\n1 2\n2 3\n3 4\n4 5\n4 6\n\n输出：\n1",
    hint=["对树 A 做一次换根树哈希，把 A 以每个节点为根的整树哈希存入有序数组。",
          "对树 B 也做一次换根树哈希：删去 B 中某个叶子 v（唯一邻点为 p）后，剩下树以 p 为根的哈希就是 allH_B[p] - shift(1)！"],
    idea=["采用满足加法交换律与减法可逆的非线性树哈希：down[u] = 1 + sum_{v in child(u)} shift(down[v])。",
          "对树 A 做两遍 DFS 换根求出所有点为根的整树哈希 allH_A[1..n]，排序备用。",
          "对树 B 同样做两遍 DFS 换根求出 allH_B[1..n+1]。枚举 B 中每个度为 1 的叶子 v（唯一邻点为 p），把 v 摘掉后以 p 为根的哈希恰好为 allH_B[p] - shift(1)；二分查找它是否出现在 allH_A 中，取满足条件的最小编号 v。总复杂度 O(n log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

using u64 = unsigned long long;
const u64 MASK = chrono::steady_clock::now().time_since_epoch().count() ^ 0x9e3779b97f4a7c15ULL;

u64 shift(u64 x) {
    x ^= MASK;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    x ^= MASK;
    return x;
}

vector<u64> allRootHash(int n, const vector<vector<int>>& g) {
    vector<u64> down(n + 1, 1), allH(n + 1, 0);
    function<void(int, int)> dfs1 = [&](int u, int f) {
        down[u] = 1;
        for (int v : g[u]) if (v != f) {
            dfs1(v, u);
            down[u] += shift(down[v]);
        }
    };
    function<void(int, int)> dfs2 = [&](int u, int f) {
        for (int v : g[u]) if (v != f) {
            u64 up = allH[u] - shift(down[v]);
            allH[v] = down[v] + shift(up);
            dfs2(v, u);
        }
    };
    dfs1(1, 0);
    allH[1] = down[1];
    dfs2(1, 0);
    return allH;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<vector<int>> gA(n + 1), gB(n + 2);
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        gA[u].push_back(v);
        gA[v].push_back(u);
    }
    for (int i = 1; i <= n; ++i) {
        int u, v;
        cin >> u >> v;
        gB[u].push_back(v);
        gB[v].push_back(u);
    }
    auto hA = allRootHash(n, gA);
    vector<u64> pool(hA.begin() + 1, hA.end());
    sort(pool.begin(), pool.end());

    auto hB = allRootHash(n + 1, gB);
    u64 leafContrib = shift(1);
    for (int v = 1; v <= n + 1; ++v) {
        if (gB[v].size() == 1) {
            int p = gB[v][0];
            u64 target = hB[p] - leafContrib;
            if (binary_search(pool.begin(), pool.end(), target)) {
                cout << v << '\n';
                return 0;
            }
        }
    }
    return 0;
}''',
    explain=[("u64 up = allH[u] - shift(down[v])", "利用自然溢出减法从 u 的整树哈希中剥离 v 子树，O(1) 得到 u 方向补树哈希"),
             ("u64 target = hB[p] - shift(1)", "叶子 v 的子树哈希恒为 1，摘掉 v 后以邻点 p 为根的哈希直接减去 shift(1) 即可"),
             ("binary_search(pool.begin(), pool.end(), target)", "排序数组二分替代 unordered_set，彻底避免常数抖动与哈希表卡常")],
    pitfalls=["树 B 有 n + 1 个点、n 条边，读入循环上界必须写 i <= n 而非 i < n。",
              "若在 hB[p] 上漏了减 shift(1) 而直接减 1，算出的并非摘叶后的合法树哈希。"],
)

LESSONS = [LESSON(
    81, "Prüfer 序列、树哈希与树分块",
    "掌握 Prüfer 序列的 O(n) 互转与计数应用、抗碰撞换根树哈希以及王室联邦树分块。",
    80, ["Prüfer序列", "树哈希", "树分块"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki - Prüfer 序列 / 树哈希 / 树分块", "《算法竞赛进阶指南》树论拓展"],
)]
