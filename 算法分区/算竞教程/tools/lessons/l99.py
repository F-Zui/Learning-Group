# -*- coding: utf-8 -*-
"""第 99 节 · 可并堆进阶：左偏树、斜堆与配对堆"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P(
    "前面用 <code>priority_queue</code> 解决过单堆维护与对顶堆中位数，但数组完全二叉树无法高效合并——启发式合并只能做到均摊 <code>O(log² n)</code>。"
    "本节按三个主题彻底打通堆的底层实现与可并堆家族：<b>① 手写数组二叉堆与可删堆基础</b>，"
    "<b>② 左偏树（Leftist Tree）最坏 O(log n) 合并与并查集删根不断链</b>，<b>③ 斜堆、配对堆、斐波那契堆与随机堆选型对比</b>。"
))
SEC.append(Q("可并堆的本质是放弃「完全二叉树」的刚性形态，换取「沿单条极短链递归合并」的 O(log n) 能力。"))
SEC.append(DIAG("steps", cap="堆结构能力演进路线", items=[
    "手写二叉堆：完全二叉树数组存储，支持 O(log n) 增删，合并需 O(n)",
    "左偏树：维护零距离 dist，强迫右链 <= log n，最坏 O(log n) 合并",
    "斜堆与配对堆：免去 dist 维护，依靠均摊平衡实现更短代码与更小常数",
]))

# ================================================================ 主题 1：手写数组二叉堆与可删堆
SEC.append(INTRO(
    "手写数组二叉堆：完全二叉树下标映射与可删扩展",
    what=[
        P("用 1-based 数组 <code>h[1..sz]</code> 存储完全二叉树：节点 <code>u</code> 的父亲是 <code>u &gt;&gt; 1</code>，左儿子 <code>u &lt;&lt; 1</code>，右儿子 <code>u &lt;&lt; 1 | 1</code>。"),
        P("插入走末尾上浮 <code>sift_up</code>，弹出走末尾补顶再下沉 <code>sift_down</code>；若同步维护元素编号到堆下标的映射 <code>pos[id]</code>，可进一步支持按编号删改任意点。"),
    ],
    can=[
        L([
            "插入、删堆顶、按编号删改任意点均为 <code>O(log n)</code>，常数显著优于 STL；",
            "Floyd 自底向上建堆（从 <code>n/2</code> 倒序 <code>sift_down</code>）严格 <code>O(n)</code>；",
            "短板：不支持快速合并（两堆合并需 <code>O(n)</code> 重建）。",
        ]),
    ],
    frame=[
        C(r'''int h[MAXN], sz = 0;
void push(int x) { h[++sz] = x; sift_up(sz); }   // 放末尾再上浮
void pop()       { h[1] = h[sz--]; sift_down(1); } // 末位补顶再下沉''', "1-based 手写二叉堆骨架"),
        T(["操作", "实现要点", "复杂度"], [
            ["sift_up(u)", "<code>u &gt; 1 &amp;&amp; h[u] &lt; h[u &gt;&gt; 1]</code> 时与父交换", "O(log n)"],
            ["sift_down(u)", "先判 <code>v + 1 &lt;= sz</code> 选较小儿子再交换下沉", "O(log n)"],
            ["Floyd 建堆", "从 <code>sz / 2</code> 倒序下沉到 1", "O(n)"],
        ]),
    ],
    cover="覆盖：1-based 手写二叉堆 / sift_up & sift_down / 可删扩展",
))

SEC.append(WALK(
    "用法 · 手写二叉堆与可删堆基础",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3378" target="_blank" rel="noopener">洛谷 P3378 【模板】堆</a> <span class="badge diff">普及-</span> —— '
       '对小根堆执行 <code>n &le; 10⁶</code> 次插入、查询最小值、删除最小值操作，手写数组二叉堆 <code>O(n log n)</code> 且常数极低。'),
     C("输入：\n5\n1 2\n1 5\n2\n3\n2\n输出：2 / 5", "样例")],
    [("① 上浮 sift_up 与下沉 sift_down",
      [C(r'''void sift_up(int u) {
    while (u > 1 && h[u] < h[u >> 1]) {
        swap(h[u], h[u >> 1]);
        u >>= 1;
    }
}

void sift_down(int u) {
    while ((u << 1) <= sz) {
        int v = u << 1;
        if (v + 1 <= sz && h[v + 1] < h[v]) ++v;  // 先判右儿子存在
        if (h[u] <= h[v]) break;
        swap(h[u], h[v]);
        u = v;
    }
}''', "上浮与下沉恢复堆序")],
      [P("必须先判断 <code>v + 1 &lt;= sz</code> 再访问 <code>h[v + 1]</code>，否则堆尾为左儿子时会读到已弹出的脏数据；若需按编号删任意点，在每次 <code>swap</code> 时同步更新 <code>pos[id]</code>，目标与末位交换后各做一次 <code>sift_up</code> 与 <code>sift_down</code>。")]),
     ("② 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int h[MAXN], sz = 0;

void sift_up(int u) {
    while (u > 1 && h[u] < h[u >> 1]) {
        swap(h[u], h[u >> 1]);
        u >>= 1;
    }
}

void sift_down(int u) {
    while ((u << 1) <= sz) {
        int v = u << 1;
        if (v + 1 <= sz && h[v + 1] < h[v]) ++v;
        if (h[u] <= h[v]) break;
        swap(h[u], h[v]);
        u = v;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    while (n--) {
        int op;
        cin >> op;
        if (op == 1) {
            int x;
            cin >> x;
            h[++sz] = x;
            sift_up(sz);
        } else if (op == 2) {
            cout << h[1] << '\n';
        } else {
            h[1] = h[sz--];
            sift_down(1);
        }
    }
    return 0;
}''', "洛谷 P3378 手写二叉堆完整代码")],
      [P("单次插入/删除 <code>O(log n)</code>；若无需合并但需支持懒删，也可采用「主堆 + 已删辅助堆」双 <code>priority_queue</code> 替代。")]),
    ],
    [P("竞赛用法：卡常或需要带位置映射 <code>pos[id]</code> 的可修改/可删除堆时，手写数组二叉堆最稳妥。")],
    cover="覆盖：手写二叉堆 / 洛谷 P3378",
    tags=["模型：手写二叉堆", "O(n log n)", "坑：右儿子越界"],
    think=[
        ("对一个长度为 n 的无序数组建二叉堆，为什么逐个插入 sift_up 是 O(n log n)，而从 n/2 倒序 sift_down 是 O(n)？",
         "结论：倒序 sift_down 建堆严格线性 O(n)。理由：堆中一半节点是叶子（下沉 0 步），1/4 节点最多下沉 1 步，1/8 节点最多下沉 2 步，总步数不超过 sum(k * n / 2^(k+1)) = O(n)；相反，逐个 sift_up 时占总数一半的底层节点每个都要向上爬最多 log n 步，累计为 O(n log n)。常见错路：认为两种建堆方式只是常数差异，在需要多次建堆的大数据题里选错方法。"),
    ],
))

# ================================================================ 主题 2：左偏树与并查集删根不断链
SEC.append(INTRO(
    "左偏树（Leftist Tree）：维护零距离 dist 的最坏 O(log n) 可并堆",
    what=[
        P("对二叉树中任意节点 <code>u</code>，定义<b>零距离 <code>dist[u]</code></b> 为从 <code>u</code> 向下到达最近<b>外节点</b>（至少缺一个儿子的节点）的边数加 1，约定空节点 <code>dist[0] = 0</code>，单点叶子 <code>dist[u] = 1</code>。"),
        P("左偏树在满足堆序的同时强制每个节点满足<b>左偏性质</b>：<code>dist[ls[u]] &gt;= dist[rs[u]]</code>，从而 <code>dist[u] = dist[rs[u]] + 1</code>。"),
    ],
    can=[
        T(["操作", "实现方式", "最坏时间复杂度"], [
            ["合并 merge(x, y)", "选较小根，递归合并其右儿子与另一堆，回溯维护左偏", "O(log n + log m)"],
            ["插入节点 v", "把单节点 v 视作大小为 1 的左偏树与原根 merge", "O(log n)"],
            ["删除堆顶 rt", "直接返回 merge(ls[rt], rs[rt]) 作为新根", "O(log n)"],
            ["删除任意节点 u", "合并 u 的左右子树接回父节点，向上修复 dist 与左偏", "O(log n)"],
        ]),
    ],
    frame=[
        C(r'''int val[MAXN], ls[MAXN], rs[MAXN], dist[MAXN], fa[MAXN];
bool dead[MAXN];

int merge_heap(int x, int y) {
    if (!x || !y) return x | y;
    if (val[x] > val[y] || (val[x] == val[y] && x > y)) swap(x, y);
    rs[x] = merge_heap(rs[x], y);
    if (dist[ls[x]] < dist[rs[x]]) swap(ls[x], rs[x]);
    dist[x] = dist[rs[x]] + 1;
    return x;
}''', "小根左偏树核心 merge 骨架"),
        DIAG("btree", cap="左偏树节点 (val, dist) 结构：合并后右儿子 dist 偏大时交换左右儿子", root={
            "t": "3 (d=2)", "kids": [
                {"t": "7 (d=2)", "kids": [
                    {"t": "10 (d=1)"},
                    {"t": "12 (d=1)"},
                ]},
                {"t": "5 (d=1)", "kids": [
                    {"t": "9 (d=1)"},
                ]},
            ]}, note="根 3 的左子树 dist=2 >= 右子树 dist=1；若往右子树合并后右侧 dist 变成 2 且左侧为 1，立即 swap(ls, rs)。"),
    ],
    cover="覆盖：左偏树定义 / 零距离 dist / 最坏 O(log n) 操作表",
))

SEC.append(DERIVE(
    "左偏树为何能在最坏 O(log n) 时间内合并两个堆",
    [P("两棵规模分别为 <code>n, m</code> 的小根堆，如果不重新建堆、也不做平衡旋转，怎样保证只沿两条根到叶子的路径合并就严格不超过 <code>O(log n + log m)</code>？")],
    [("第一步：零距离递推与满二叉树下界",
      [P("由 <code>dist[u] = min(dist[ls[u]], dist[rs[u]]) + 1</code> 与左偏性质 <code>dist[ls[u]] &gt;= dist[rs[u]]</code>，有 <code>dist[u] = dist[rs[u]] + 1</code>。"
         "若 <code>dist[root] = k</code>，则从根向下的前 <code>k</code> 层必为<b>满二叉树</b>（否则存在更浅的外节点，与 <code>dist = k</code> 矛盾）。"),
       C("dist[0] = 0;\ndist[u] = min(dist[ls[u]], dist[rs[u]]) + 1;   // 左偏下化简为 dist[rs[u]] + 1", "零距离递推")],
      [P("验证：前 <code>k</code> 层满二叉树至少有 <code>2^k - 1</code> 个节点，故 <code>n &gt;= 2^{dist[root]} - 1</code>，移项即得 <code>dist[root] &lt;= floor(log₂(n + 1))</code>。")]),
     ("第二步：只沿右链递归合并，每步让 dist 和严格减 1",
      [P("<code>merge(x, y)</code> 每次把较大根并入较小根的<b>右儿子</b>，每次递归都会使 <code>dist[x] + dist[y]</code> 严格减 1，因此递归深度严格不超过 <code>log₂(n+1) + log₂(m+1)</code>。")],
      [P("验证反直觉情形：即使左偏树退化成一条向左倾斜的长链（高度为 <code>n</code>），其右儿子为空、<code>dist[root] = 1</code>，合并一次仅需 <code>O(1)</code>。")]),
    ],
    [P("于是得到左偏树核心定理：<b>左偏树不限制整棵树的高度，只限制右链长度为 <code>O(log n)</code></b>；合并、插入、删堆顶与删任意节点的最坏复杂度均为 <code>O(log n)</code>，且因最坏界可靠，天然支持可持久化。")],
    cover="覆盖：零距离 dist / 满二叉树下界 / 右链上界证明",
    think=[
        ("左偏树能不能把 dist 换成「子树大小 sz」或「子树高度 h」来判断左右交换？",
         "结论：不能直接换用子树高度，换成子树大小虽仍可证明复杂度但不再是左偏树（称为 Weight-Biased Leftist Tree）。理由：若按高度交换（保持左高 >= 右高），仍可沿右链走，但合并后高度更新需取 max(h[ls], h[rs]) + 1，不再满足「右链长度 = 满二叉树层数」；换成子树大小 sz 并保持 sz[ls] >= sz[rs]，则每向右走一步子树规模至少减半，同样保证右链 <= log n，且无需回溯更新即可自顶向下合并。常见错路：误以为左偏树是平衡二叉树，企图用高度差旋转维持整树平衡。"),
        ("删除左偏树中任意一个非根节点 u 时，为什么向上修复 dist 的循环总次数仍是 O(log n)？",
         "结论：删去 u 后将 merge(ls[u], rs[u]) 接回 u 的父节点，向上修复 dist 最多走 O(log n) 步就会终止。理由：一旦沿父指针向上遇到某个祖先 p 满足 dist[p] 没有变化（或者从左儿子上爬但原本左儿子 dist 更大导致变化不影响右儿子），循环立即 break；只有连续沿着右侧向上且 dist 严格递增时才会继续爬，而每次上升 dist 至少增 1，又受限于全树最大 dist <= log n。常见错路：只合并 u 的左右子树却忘了更新父节点指针或漏掉向上回溯更新 dist，导致后续左偏性质被破坏而退化。"),
    ],
))

SEC.append(WALK(
    "例题 · 罗马游戏 · 左偏树 + 并查集路径压缩",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2713" target="_blank" rel="noopener">洛谷 P2713 罗马游戏</a> <span class="badge diff">提高+/省选-</span> —— '
       '有 <code>n &le; 10⁶</code> 名士兵（分数 <code>a_i &le; 10⁷</code>，初始各自成团），执行 <code>m &le; 10⁵</code> 次操作：<code>M i j</code> 合并两团（任一人死或同团忽略），<code>K i</code> 处决 <code>i</code> 所在团分数最低者并输出其分数（<code>i</code> 已死输出 0）。'),
     C("输入：\n5\n3 5 2 4 1\n5\nM 1 2\nK 1\nM 2 3\nK 2\nK 1\n输出：3 / 2 / 0", "样例")],
    [("① 并查集查堆顶与删根防断链流程",
      [C(r'''int find_root(int x) {
    return fa[x] == x ? x : fa[x] = find_root(fa[x]);
}''', "并查集路径压缩定位堆顶"),
       DIAG("flow", cap="左偏树 merge 与删除堆顶路径压缩维护流程", items=[
           "收到操作 M i j 或 K i，先判断 dead[i]（及 dead[j]）",
           {"c": "x = find_root(i); y = find_root(j);", "t": "通过路径压缩定位各自堆顶"},
           {"q": "是合并操作 M 且 x != y？", "yes": "rt = merge(x, y); fa[x] = fa[y] = rt", "no": "进入删堆顶流程 K"},
           {"c": "dead[x] = true; rt = merge(ls[x], rs[x]);", "t": "标记原堆顶死亡并合并其左右子树"},
           {"c": "if (rt) fa[rt] = rt; fa[x] = rt;", "t": "关键：重置新根并把旧堆顶 fa[x] 指向 rt，防压缩指针断链与二元环"},
       ])],
      [P("路径压缩后堆内大量存活点仍直接指向已死的旧堆顶 <code>rx</code>，因此删顶后必须同时写 <code>if (rt) fa[rt] = rt;</code> 与 <code>fa[rx] = rt;</code>，且不要直接写 <code>fa[ls[rx]] = rt</code> 污染 0 号空节点。")]),
     ("② 核心 merge 与 pop 边界检查",
      [C(r'''dead[rx] = true;
int rt = merge_heap(ls[rx], rs[rx]);
if (rt) fa[rt] = rt;                 // 避免新根与旧根互指成环
fa[rx] = rt;                         // 保留路径压缩链的跳板
ls[rx] = rs[rx] = dist[rx] = 0;      // 清空野边防复用污染''', "安全删堆顶 5 行"),
       T(["关键语句", "作用与边界"], [
           ["if (rx == ry) continue;", "严禁同堆自合并，否则形成自环无限递归"],
           ["if (rt) fa[rt] = rt; fa[rx] = rt;", "避免改写 <code>fa[0]</code>，同时防止 <code>rx</code> 与 <code>rt</code> 成二元环"],
           ["ls[rx] = rs[rx] = dist[rx] = 0;", "清空已删节点指针，复用节点（如 P1456）时必写"],
       ])],
      [P("合并前必须先判 <code>rx != ry</code>，删根后把 <code>ls / rs / dist</code> 归零是最干净的工程习惯。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int val[MAXN], ls[MAXN], rs[MAXN], dist[MAXN], fa[MAXN];
bool dead[MAXN];

int find_root(int x) {
    return fa[x] == x ? x : fa[x] = find_root(fa[x]);
}

int merge_heap(int x, int y) {
    if (!x || !y) return x | y;
    if (val[x] > val[y] || (val[x] == val[y] && x > y)) swap(x, y);
    rs[x] = merge_heap(rs[x], y);
    if (dist[ls[x]] < dist[rs[x]]) swap(ls[x], rs[x]);
    dist[x] = dist[rs[x]] + 1;
    return x;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> val[i];
        dist[i] = 1;
        fa[i] = i;
    }

    int m;
    cin >> m;
    while (m--) {
        char op;
        cin >> op;
        if (op == 'M') {
            int i, j;
            cin >> i >> j;
            if (dead[i] || dead[j]) continue;
            int rx = find_root(i), ry = find_root(j);
            if (rx != ry) {
                int rt = merge_heap(rx, ry);
                fa[rx] = fa[ry] = rt;
            }
        } else {
            int i;
            cin >> i;
            if (dead[i]) {
                cout << 0 << '\n';
                continue;
            }
            int rx = find_root(i);
            cout << val[rx] << '\n';
            dead[rx] = true;
            int rt = merge_heap(ls[rx], rs[rx]);
            if (rt) fa[rt] = rt;
            fa[rx] = rt;
            ls[rx] = rs[rx] = dist[rx] = 0;
        }
    }
    return 0;
}''', "洛谷 P2713 罗马游戏 完整代码")],
      [P("总复杂度 <code>O((n + m) log n)</code>，空间约 25 MB；样例 <code>M 1 2</code>→<code>K 1</code> 杀 1 输出 3，<code>M 2 3</code>→<code>K 2</code> 杀 3 输出 2，<code>K 1</code> 已死输出 0。")]),
    ],
    [P("竞赛用法：「动态合并集合 + 通过任意成员编号删集合最值」的标配就是<b>左偏树 + 并查集路径压缩</b>，核心命门是删根后的 <code>if (rt) fa[rt] = rt; fa[rx] = rt;</code>。")],
    cover="覆盖：洛谷 P2713 / 左偏树 + 并查集路径压缩",
    tags=["模型：左偏树+并查集", "O((n+m) log n)", "坑：删根不断链"],
    think=[
        ("如果在 K 操作合并左右子树得到新根 rt 后，忘了写 fa[rt] = rt 会发生什么？",
         "结论：下一次查该团内任意存活节点时会陷入死循环（TLE）或指向已死旧根（WA）。理由：新根 rt 原本是旧根 rx 的儿子，在之前的路径压缩或合并中 fa[rt] 指向 rx；现在又把 fa[rx] 设为 rt，如果不把 fa[rt] 重置为 rt，就会形成 fa[rx] = rt 且 fa[rt] = rx 的二元环，find_root(rt) 立即无限递归爆栈。常见错路：只写了 fa[rx] = rt 却漏掉 if (rt) fa[rt] = rt，样例里单步测试很难暴露，连删两次必炸。"),
    ],
))

# ================================================================ 主题 3：斜堆、配对堆与可并堆家族
SEC.append(INTRO(
    "可并堆家族：斜堆、配对堆、随机堆与斐波那契堆",
    what=[
        P("放弃 <code>dist</code> 数组后，可并堆分化出多种低常数形态：<b>斜堆</b>每次合并后无条件交换左右儿子；<b>随机堆</b>按 1/2 概率随机向左右递归；<b>配对堆</b>用「长子-右兄弟」多叉树做到 <code>O(1)</code> 合并与两趟配对删除；<b>斐波那契堆</b>靠懒森林与级联剪枝达理论最优均摊界。"),
    ],
    can=[
        T(["堆类型", "merge", "insert", "pop", "decrease-key", "竞赛实用性"], [
            ["手写二叉堆", "O(n)", "O(log n)", "O(log n)", "O(log n) 需定位", "极高，常数最小"],
            ["左偏树", "最坏 O(log n)", "O(log n)", "O(log n)", "O(log n)", "极高，可持久化首选"],
            ["斜堆", "均摊 O(log n)", "均摊 O(log n)", "均摊 O(log n)", "均摊 O(log n)", "高，代码极短，不可持久化"],
            ["配对堆", "O(1)", "O(1)", "均摊 O(log n)", "均摊 o(log n)", "高，Dijkstra / 合并均快"],
            ["随机堆", "期望 O(log n)", "期望 O(log n)", "期望 O(log n)", "期望 O(log n)", "中，实现短但不抗最坏卡常"],
            ["斐波那契堆", "均摊 O(1)", "均摊 O(1)", "均摊 O(log n)", "均摊 O(1)", "低，仅理论分析用"],
        ]),
    ],
    frame=[
        C(r'''int merge_skew(int x, int y) {
    if (!x || !y) return x | y;
    if (val[x] > val[y]) swap(x, y);
    rs[x] = merge_skew(rs[x], y);
    swap(ls[x], rs[x]);               // 无条件交换，省去 dist 数组
    return x;
}''', "斜堆 6 行合并骨架"),
    ],
    cover="覆盖：斜堆 / 配对堆 / 随机堆 / 斐波那契堆选型表",
))

SEC.append(DERIVE(
    "无 dist 自适应合并与配对堆两趟合并为何守住均摊 O(log n)",
    [P("省去 <code>dist</code> 数组之后，斜堆和配对堆没有显式平衡字段，为什么仍能做到均摊 <code>O(log n)</code>？什么场景下会踩坑退化？")],
    [("第一步：斜堆与随机堆的自适应均摊（及不可持久化原因）",
      [P("斜堆每次合并后无条件 <code>swap(ls[x], rs[x])</code>，通过重轻边势能分析可证全操作均摊 <code>O(log n)</code>，且免去 <code>dist</code> 读写与比较，普通场景常比左偏树更快；随机堆靠随机方向获得期望 <code>O(log n)</code>。"),
       P("但两者<b>单次最坏仍可退化到 <code>O(n)</code></b>：一旦需要可持久化（第 108 节）反复访问退化历史版本，均摊失效且空间卡爆，此时必须回到左偏树。")],
      [P("验证：最坏复杂度保证决定能否可持久化，这是左偏树不可替代的根本原因。")]),
     ("第二步：配对堆 O(1) 合并与两趟配对拆散星形树",
      [P("配对堆合并直接把较大根头插进较小根的儿子链表，时间 <code>O(1)</code>，工作全部推迟到 <code>pop()</code>。"
         "删根后若把儿子链从左到右逐个顺序合并，会反复形成浅星形树导致单次 <code>O(n)</code>；改为<b>第一趟相邻两两配对合并、第二趟从右向左依次汇合</b>，每轮把儿子数减半，均摊回到 <code>O(log n)</code>。")],
      [P("验证：斐波那契堆虽有理论最优的 <code>decrease-key</code> 均摊 <code>O(1)</code>，但每个节点需维护四向指针+度数+失子标记常数过大，工程与竞赛中普遍用配对堆或二叉堆替代。")]),
    ],
    [P("选型结论：<b>要最坏界或可持久化用左偏树；只需普通合并删最值且求极短代码或低常数用斜堆/配对堆；无合并需求优先手写二叉堆或 STL <code>priority_queue</code></b>。")],
    cover="覆盖：斜堆势能 / 配对堆两趟合并 / 实战选型",
    think=[
        ("配对堆在 pop() 时如果不做「相邻两两合并」，而是从左到右把儿子列表依次 merge 起来，会出什么问题？",
         "结论：会退化成单次 O(n)，总复杂度跌回 O(n^2)。理由：连续插入 n 个递减或递增元素后，根节点会挂着 n-1 个儿子形成星形树；若 pop 时从左到右顺序合并，新根会把剩下的 n-2 个节点继续挂成同样结构的浅星形树，下一次 pop 再次遍历全部儿子。两两配对合并把儿子数每轮减半，从结构上拆散星形聚集，才能拿到均摊 O(log n)。常见错路：图省事写一个单循环逐个 merge 兄弟链表，导致随机数据能过但构造数据 TLE。"),
    ],
))

SEC.append(WALK(
    "用法 · 配对堆实现 O(1) 合并与两两配对删除",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3377" target="_blank" rel="noopener">洛谷 P3377 【模板】左偏树/可并堆</a> <span class="badge diff">提高+/省选-</span> —— '
       '对 <code>n &le; 10⁵</code> 个小根堆执行合并与删除最小值（同值取下标最小），配对堆 <code>merge O(1)</code>、<code>pop</code> 均摊 <code>O(log n)</code> 直接通关。'),
     C("输入：\n5 5\n1 5 4 2 3\n1 1 5\n1 2 5\n2 2\n1 4 2\n2 2\n输出：1 / 2", "样例")],
    [("① 儿子-兄弟表示法与 O(1) 合并 meld",
      [C(r'''bool cmp_node(int x, int y) {
    return val[x] != val[y] ? val[x] < val[y] : x < y;
}

int meld(int x, int y) {
    if (!x || !y) return x | y;
    if (!cmp_node(x, y)) swap(x, y);
    sib[y] = ch[x];
    ch[x] = y;
    return x;
}''', "配对堆 O(1) 合并"),
       DIAG("mtree", cap="配对堆多叉树：删去根 1 后，儿子 (3, 5), (2, 7), (4) 先两两合并再从右向左汇合", root={
           "t": "1 (del)", "kids": [
               {"t": "3", "e": "pair1"},
               {"t": "5", "e": "pair1"},
               {"t": "2", "e": "pair2"},
               {"t": "7", "e": "pair2"},
               {"t": "4", "e": "single"},
           ]}, note="第一趟合并得到 3(5)、2(7)、4；第二趟从右向左依次 meld(meld(4, 2), 3)，最终新根为 2。")],
      [P("<code>meld</code> 要求传入的 <code>x, y</code> 均为当前堆根（<code>sib == 0</code>），否则改写 <code>sib[y]</code> 会截断其原兄弟链表。")]),
     ("② 两趟配对合并 merges(a) 与断开 sib",
      [C(r'''int merges(int a) {
    if (!a || !sib[a]) return a;
    int b = sib[a], c = sib[b];
    sib[a] = sib[b] = 0;             // 必须先断开兄弟指针再 meld
    return meld(meld(a, b), merges(c));
}''', "两趟配对合并")],
      [P("若不先写 <code>sib[a] = sib[b] = 0</code>，合并后的新根会残留旧兄弟指针，后续 <code>merges</code> 立即出现环或重复遍历。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int val[MAXN], ch[MAXN], sib[MAXN], fa[MAXN];
bool dead[MAXN];

int find_root(int x) {
    return fa[x] == x ? x : fa[x] = find_root(fa[x]);
}

bool cmp_node(int x, int y) {
    return val[x] != val[y] ? val[x] < val[y] : x < y;
}

int meld(int x, int y) {
    if (!x || !y) return x | y;
    if (!cmp_node(x, y)) swap(x, y);
    sib[y] = ch[x];
    ch[x] = y;
    return x;
}

int merges(int a) {
    if (!a || !sib[a]) return a;
    int b = sib[a], c = sib[b];
    sib[a] = sib[b] = 0;
    return meld(meld(a, b), merges(c));
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> val[i];
        fa[i] = i;
    }

    while (m--) {
        int op;
        cin >> op;
        if (op == 1) {
            int x, y;
            cin >> x >> y;
            if (dead[x] || dead[y]) continue;
            int rx = find_root(x), ry = find_root(y);
            if (rx != ry) {
                int rt = meld(rx, ry);
                fa[rx] = fa[ry] = rt;
            }
        } else {
            int x;
            cin >> x;
            if (dead[x]) {
                cout << -1 << '\n';
                continue;
            }
            int rx = find_root(x);
            cout << val[rx] << '\n';
            dead[rx] = true;
            int rt = merges(ch[rx]);
            ch[rx] = sib[rx] = 0;
            if (rt) fa[rt] = rt;
            fa[rx] = rt;
        }
    }
    return 0;
}''', "洛谷 P3377 配对堆完整代码")],
      [P("合并严格 <code>O(1)</code>、删除均摊 <code>O(log n)</code>；若单点积累 <code>10⁵</code> 个儿子后首次删顶担心递归爆栈，可用临时数组改写两趟迭代合并。")]),
    ],
    [P("竞赛用法：配对堆是 <code>__gnu_pbds::priority_queue&lt;T, cmp, pairing_heap_tag&gt;</code> 的默认底层，稠密图最短路与合并密集题表现极佳。")],
    cover="覆盖：配对堆 / 洛谷 P3377",
    tags=["模型：配对堆", "merge O(1) / pop 均摊 O(log n)", "坑：断开 sib 与递归栈"],
    think=[
        ("配对堆的递归版 merges(a) 在什么数据下会爆栈？如何改成迭代版？",
         "结论：当一个根节点连续执行 k 次 meld 后首次 pop，其儿子链表长度达到 k，递归版 merges 会递归 k/2 层，k = 2e5 以上在默认小栈环境下可能 RE。理由：每次递归只削掉 2 个兄弟节点。改写方法：第一趟用 while 循环把相邻 (a, b) 合并后的根存入临时数组或新链表，第二趟倒序把临时数组里的根依次 meld 合并即可，完全零递归栈开销。常见错路：在 Windows 本地或栈限制 8MB 的评测机上直接交递归版，大数据点莫名 RE。"),
    ],
))

# ================================================================ 对比图、易错、复现、数学补给、自测与挑战
SEC.append(DIAG("compare", cap="左偏树删除堆顶的并查集维护：错写法 vs 正确写法",
                left=("错写法（断链 / 成环）", [
                    "删堆顶 rx 后令 fa[rx] = 0：原来路径压缩指向 rx 的存活点全部跳到 0 导致 WA",
                    "只写 fa[rx] = rt 却漏写 fa[rt] = rt：rt 与 rx 互指形成死循环",
                    "直接合并同一堆的 rx == ry：节点自己和自己 merge 形成自环无限递归",
                ]),
                right=("正确写法（三步安全闭环）", [
                    "合并前先判 rx == ry，同堆直接跳过",
                    "删堆顶后令 rt = merge(ls[rx], rs[rx])，非空则重置 fa[rt] = rt",
                    "将 fa[rx] = rt，并清零 ls[rx] = rs[rx] = dist[rx] = 0",
                ])))

SEC.append(WARN("可并堆最容易犯的 4 个错", [
    "<b>错 1（同堆自合并）：</b>未判断 <code>rx == ry</code> 就调用 <code>merge(rx, ry)</code>，导致节点与自身不断合并形成环或栈溢出（RE / TLE）。",
    "<b>错 2（删根后并查集断链或成环）：</b>删掉旧根 <code>rx</code> 后必须同时维护 <code>if (rt) fa[rt] = rt;</code> 与 <code>fa[rx] = rt;</code>，缺一不可。",
    "<b>错 3（忘记初始化 dist[i] = 1）：</b>空节点 <code>dist[0] = 0</code>，初始单节点若漏设为 <code>dist[i] = 1</code>，首次合并可能把左偏方向判反；多组数据时还须清空 <code>ls, rs, dist, dead</code>。",
    "<b>错 4（弹出节点重新入堆未清空子树指针）：</b>如 P1456 把堆顶取出减半再插回堆时，如果不先 <code>ls[x] = rs[x] = 0; dist[x] = 1;</code>，旧子树会被二次合并造成结构环路。",
]))

SEC.append(REPRO(
    "关闭本页，独立默写左偏树 <code>merge_heap</code> 与 <code>pop</code>（含并查集防断链），用 <code>priority_queue</code> 模拟暴力对拍 1000 组随机 M/K 操作（刻意包含重复合并同堆、连续删空单堆）。",
    "把 <code>if (rt) fa[rt] = rt;</code> 注释掉，再把配对堆的 <code>sib[a] = sib[b] = 0;</code> 注释掉，分别观察对拍在几步内抓出死循环或错误输出。",
))

M = MATH("左偏树右链上界定理与空间估算", [
    P("<b>定理（左偏树右链长度上界）：</b>设一棵左偏树共有 n 个节点，根节点零距离为 d = dist[root]，则必有 n &gt;= 2<sup>d</sup> - 1，从而 d &lt;= floor(log<sub>2</sub>(n + 1))。"),
    P("<b>归纳证明：</b>当 d = 1 时树至少有 1 = 2<sup>1</sup> - 1 个节点，成立。假设对所有零距离为 d - 1 的左偏树结论成立。"
      "对于零距离为 d 的根 u，由左偏性质 <code>dist[ls[u]] &gt;= dist[rs[u]] = d - 1</code>，因此左右子树均各自至少包含 2<sup>d-1</sup> - 1 个节点。"
      "加上根节点自身，全树节点数至少为 (2<sup>d-1</sup> - 1) + (2<sup>d-1</sup> - 1) + 1 = 2<sup>d</sup> - 1，证毕。"),
    P("<b>空间估算：</b>以 n = 10<sup>6</sup>（如 P2713）为例，左偏树需要 5 个 int 数组（<code>val, ls, rs, dist, fa</code>）和 1 个 bool 数组（<code>dead</code>），"
      "总内存约 10<sup>6</sup> &times; (5 &times; 4 + 1) B &approx; 21 MB，完全满足 128 MB / 256 MB 限制。"),
])

CHECK = [
    "能独立用归纳法证明左偏树右链长度不超过 log2(n + 1)，并说明为何左链可以很长但不影响合并复杂度。",
    "能解释删除堆顶时 fa[rt] = rt 与 fa[rx] = rt 各自防止了什么错误。",
    "能写出数组二叉堆的 sift_up / sift_down 以及配对堆的 meld / merges。",
    "能根据题目是否需要合并、是否可持久化、是否需要 decrease-key 选择最合适的堆结构。",
]

CH1 = CH(
    "Monkey King", "P1456", "提高+/省选-", "https://www.luogu.com.cn/problem/P1456",
    [P("森林里有 n 只猴子（n &lt;= 10<sup>5</sup>），第 i 只强壮值为 s<sub>i</sub>（s<sub>i</sub> &lt;= 32768），初始互不认识。接下来有 m 次冲突（m &lt;= 10<sup>5</sup>），每次给出 x 和 y："
       "若两只猴子已认识则输出 -1；否则各自所在团的最强壮猴子决斗，这两只最强壮猴子的强壮值均向下取整减半，随后两团合并，输出合并后新团的最强壮值。多组数据读到 EOF。")],
    sample="输入：\n5\n20\n16\n10\n10\n4\n5\n2 3\n3 4\n3 5\n4 5\n1 5\n\n输出：\n8\n5\n5\n-1\n10",
    hint=[
        "每个朋友圈需要维护「最大值」且支持「合并」，用大根左偏树 + 并查集。",
        "最强猴子战斗力减半后仍在堆中：相当于先从各自堆弹出堆顶、清空其左右儿子并把值除以 2，再与原剩余子树及另一堆合并！",
    ],
    idea=[
        "建立大根左偏树（merge 比较改为 val[x] < val[y] 时 swap），并查集维护各团的堆顶。",
        "收到冲突 (x, y) 时先找 rx = find_root(x), ry = find_root(y)，若 rx == ry 输出 -1。",
        "对 rx 执行「弹出堆顶 -> 数值减半 -> 重置孤立节点 -> 合并回剩余子树」：先记 rest_x = merge(ls[rx], rs[rx])，再把 ls[rx] = rs[rx] = 0, dist[rx] = 1, val[rx] /= 2，然后 new_x = merge(rest_x, rx)。对 ry 同理得到 new_y。",
        "最终把 new_x 与 new_y 合并得到新根 rt，将 fa[rx] = fa[ry] = fa[new_x] = fa[new_y] = fa[rt] = rt，输出 val[rt]。",
        "单组复杂度 O((n + m) log n)，注意多组数据每组必须重置数组。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int val[MAXN], ls[MAXN], rs[MAXN], dist[MAXN], fa[MAXN];

int find_root(int x) {
    return fa[x] == x ? x : fa[x] = find_root(fa[x]);
}

int merge_heap(int x, int y) {
    if (!x || !y) return x | y;
    if (val[x] < val[y]) swap(x, y); // 大根左偏树
    rs[x] = merge_heap(rs[x], y);
    if (dist[ls[x]] < dist[rs[x]]) swap(ls[x], rs[x]);
    dist[x] = dist[rs[x]] + 1;
    return x;
}

int weaken_and_pop(int x) {
    int rest = merge_heap(ls[x], rs[x]);
    ls[x] = rs[x] = 0;
    dist[x] = 1;
    val[x] >>= 1;
    int rt = merge_heap(rest, x);
    fa[x] = fa[rt] = rt;
    if (rest) fa[rest] = rt;
    return rt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    while (cin >> n) {
        for (int i = 1; i <= n; ++i) {
            cin >> val[i];
            ls[i] = rs[i] = 0;
            dist[i] = 1;
            fa[i] = i;
        }
        int m;
        cin >> m;
        while (m--) {
            int x, y;
            cin >> x >> y;
            int rx = find_root(x), ry = find_root(y);
            if (rx == ry) {
                cout << -1 << '\n';
                continue;
            }
            int nx = weaken_and_pop(rx);
            int ny = weaken_and_pop(ry);
            int rt = merge_heap(nx, ny);
            fa[rx] = fa[ry] = fa[nx] = fa[ny] = fa[rt] = rt;
            cout << val[rt] << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("if (val[x] < val[y]) swap(x, y);", "本题查最大值，建大根左偏树，注意符号与小根堆相反。"),
        ("ls[x] = rs[x] = 0; dist[x] = 1;", "把旧堆顶重新当单节点合并回堆前，必须彻底清空旧左右儿子与 dist。"),
        ("fa[rx] = fa[ry] = fa[nx] = fa[ny] = fa[rt] = rt;", "统一把可能被路径压缩指向的旧根全部重定向到最终新根 rt。"),
    ],
    pitfalls=[
        "题目是多组数据（读到 EOF），每组必须清空 ls、rs、dist 和 fa。",
        "旧堆顶 x 减半前如果不先弹出重组，直接改 val[x] 会破坏整棵树的堆序。",
    ],
)

CH2 = CH(
    "[APIO2012] 派遣", "P1552", "省选/NOI-", "https://www.luogu.com.cn/problem/P1552",
    [P("一棵 n 个节点的有根树（n &lt;= 10<sup>5</sup>），第 i 个忍者有上级 B<sub>i</sub>（B<sub>i</sub> &lt; i，根的 B<sub>i</sub> = 0）、薪水 C<sub>i</sub>（1 &lt;= C<sub>i</sub> &lt;= M）与领导力 L<sub>i</sub>（L<sub>i</sub> &lt;= 10<sup>9</sup>）。"
       "选定一名忍者 u 作为管理者，并在 u 的子树中挑选若干忍者（可不含 u）使总薪水不超过预算 M（M &lt;= 10<sup>9</sup>），最大化 <code>L<sub>u</sub> &times; 挑选人数</code>。")],
    sample="输入：\n4 4\n0 3 3\n1 3 5\n1 2 2\n1 1 1\n\n输出：\n6",
    hint=[
        "当管理者 u 固定时，为了让挑选人数尽可能多，在 u 的子树里显然应该贪心选薪水最小的若干忍者——反过来说，就是只要总薪水超过 M，就不断踢掉薪水最大的忍者！",
        "如何快速从 u 的所有儿子子树汇总薪水集合？每个节点维护一棵大根左偏树，自底向上合并儿子的大根堆，超预算就弹堆顶！",
    ],
    idea=[
        "因为题目保证 B_i < i，编号本身就是拓扑序，直接从 n 倒序遍历到 1 即可自底向上合并，连 DFS 都省了。",
        "每个节点 u 维护所在大根左偏树的根 rt[u]、堆中节点个数 cnt[u] 以及堆中薪水总和 sum[u]。初始 rt[u] = u, cnt[u] = 1, sum[u] = C[u]。",
        "当 sum[u] > M 时，反复弹出堆顶（薪水最大者），同步减少 sum[u] 和 cnt[u]；随后用 L[u] * cnt[u] 更新全局答案。",
        "若 u 有上级 B[u] > 0，把 u 的堆合并到 B[u] 上并累加 cnt 与 sum。注意被弹出的忍者不可能在更上方祖先的最优解中重新被选（祖先预算不变但可选人数更宽裕，踢掉最贵的一定仍不劣），因此全局每个节点最多被弹出一次，总时间严格 O(n log n)！",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int B[MAXN], ls[MAXN], rs[MAXN], dist[MAXN], rt[MAXN], cnt[MAXN];
long long C[MAXN], L[MAXN], sum[MAXN];

int merge_heap(int x, int y) {
    if (!x || !y) return x | y;
    if (C[x] < C[y]) swap(x, y); // 大根左偏树：优先踢掉薪水最大的忍者
    rs[x] = merge_heap(rs[x], y);
    if (dist[ls[x]] < dist[rs[x]]) swap(ls[x], rs[x]);
    dist[x] = dist[rs[x]] + 1;
    return x;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long M;
    if (!(cin >> n >> M)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> B[i] >> C[i] >> L[i];
        rt[i] = i;
        dist[i] = 1;
        cnt[i] = 1;
        sum[i] = C[i];
    }

    long long ans = 0;
    for (int u = n; u >= 1; --u) {
        while (sum[u] > M && rt[u]) {
            sum[u] -= C[rt[u]];
            --cnt[u];
            rt[u] = merge_heap(ls[rt[u]], rs[rt[u]]);
        }
        ans = max(ans, L[u] * cnt[u]);
        int p = B[u];
        if (p) {
            rt[p] = merge_heap(rt[p], rt[u]);
            cnt[p] += cnt[u];
            sum[p] += sum[u];
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("for (int u = n; u >= 1; --u)", "利用题目保证 B_i < i，倒序循环天然完成树的自底向上合并，零递归栈开销。"),
        ("while (sum[u] > M && rt[u])", "贪心踢掉当前子树里薪水最高的忍者，由于每个节点最多被踢一次，while 总次数 <= n。"),
        ("ans = max(ans, L[u] * cnt[u]);", "L[u] 可达 1e9、cnt[u] 可达 1e5，乘积达 1e14，必须使用 long long。"),
    ],
    pitfalls=[
        "忘记开 long long：sum[u] 最多可达 n * M = 10^14，L[u] * cnt[u] 同样可达 10^14。",
        "误以为管理者本人必须被派遣导致少算答案：实际上管理者本身薪水也在子树堆里，若它最贵同样会被弹出，弹出后它仍可作为管理者指挥剩余子树下属。",
    ],
)

LESSONS = [LESSON(
    99, "可并堆进阶：左偏树、斜堆与配对堆",
    "补齐手写二叉堆与可并堆全家桶：从零距离与右链上界推导左偏树，掌握并查集删根不断链技巧，并对比斜堆、配对堆、斐波那契堆与随机堆。",
    75, ["二叉堆", "左偏树", "斜堆", "配对堆"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 左偏树 / 配对堆", "《算法竞赛进阶指南》· 进阶数据结构", "Mark Allen Weiss《数据结构与算法分析》"],
)]
