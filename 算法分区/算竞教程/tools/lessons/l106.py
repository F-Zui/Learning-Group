# -*- coding: utf-8 -*-
"""第 106 节 · 替罪羊树与经典平衡树家族对比"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P("前两节的 Treap 与 Splay 分别依赖随机优先级与局部旋转维持平衡，但在多维空间检索（第 110 节 KD-Tree）或树套树（第 109 节）的外层结构中，节点维护的几何包围盒与内层树<b>无法通过旋转</b>维护。本节围绕两大主题展开：一是无旋转、靠「失衡就拍扁二分重建」实现均摊 O(log n) 的<b>替罪羊树</b>及其工程优化；二是系统对比 <b>AVL、红黑树、SBT、Treap、Splay 与替罪羊树</b>六大平衡树的设计权衡与选型边界。"))
SEC.append(Q("替罪羊树用「不旋转、失衡就整棵拍扁重建」换来确定性均摊 O(log n) 与极强的通用性；掌握它之后，就能看清整个平衡树家族的适用边界。"))

# 2. 主题一：替罪羊树 · 基础说明卡 INTRO 1
SEC.append(INTRO(
    "替罪羊树（Scapegoat Tree）：无旋转的 α-权重平衡 BST",
    what=[P("替罪羊树是一种<b>不依赖旋转、也不依赖随机数</b>的确定性平衡二叉搜索树：平时按普通 BST 执行插入与惰性删除（将节点计数 <code>cnt[u]</code> 减 1 而不立即删点）；一旦某棵子树违反 α-权重平衡条件，就找到路径上<b>最高</b>的失衡祖先（即「替罪羊」），把整棵子树中序拍扁成活节点数组，再二分取中点原地重建为完全平衡二叉树。")],
    can=[L([
        "查询严格最坏 <code>O(log n)</code>（树高 ≤ <code>log_{1/α}(n)</code>），插入与惰性删除均摊 <code>O(log n)</code>；",
        "支持普通平衡树的全部权值操作（插入、删除、查排名、第 k 小、前驱、后继）；",
        "<b>核心优势：</b>全程无旋转，可直接作为 KD-Tree 与树套树（替罪羊树套权值线段树）的平衡底座；",
        "<b>局限：</b>无法在 <code>O(log n)</code> 内提取任意连续区间打标记，因此不适合区间翻转与可持久化。",
    ])],
    frame=[
        T(["节点字段 / 核心函数", "含义与注意事项"], [
            ["<code>nodes[u]</code>", "子树物理节点总数（含 <code>cnt == 0</code> 废点），用于判定偏斜失衡"],
            ["<code>alive[u]</code>", "子树有效节点数（<code>cnt &gt; 0</code>），用于判定废点过多触发清理"],
            ["<code>sz[u]</code>", "子树所有元素按 <code>cnt</code> 累加的总个数，仅用于查排名与第 k 小，<b>严禁用于判平衡</b>"],
            ["<code>is_bad(u)</code>", "<code>max(nodes[ls], nodes[rs]) &gt; α·nodes[u]</code> 或 <code>alive[u] &lt; α·nodes[u]</code>（竞赛常取 α = 0.75）"],
            ["<code>flatten / build / rebuild</code>", "中序收集活节点到 <code>flat[]</code>，二分中点递归重建完全平衡树"],
        ]),
        C("const double ALPHA = 0.75;\ninline bool is_bad(int u) {\n    if (nodes[u] < 5) return false;\n    return max(nodes[ls[u]], nodes[rs[u]]) > ALPHA * nodes[u]\n        || alive[u] < ALPHA * nodes[u];\n}", "α-权重失衡判定骨架"),
        DIAG("btree", cap="α-失衡子树拍扁并二分重建为完全平衡树（以 {2, 5, 8, 12, 19, 25} 为例）",
             root={"t": "8(mid)", "kids": [
                 {"t": "2", "e": "L", "kids": [
                     {"t": "5", "e": "R"},
                 ]},
                 {"t": "19", "e": "R", "kids": [
                     {"t": "12", "e": "L"},
                     {"t": "25", "e": "R"},
                 ]},
             ]},
             note="原本退化为右斜链 2->5->8->12->19->25（高 6），中序收集 flat=[2,5,8,12,19,25] 后二分取 mid 建树，高度立即压缩至 3 且左右子树大小差不超过 1。"),
    ],
    cover="覆盖：替罪羊树定义 / 三字段分工 / α-失衡判定与拍扁重建图",
    think=[
        ("替罪羊树能不能直接支持文艺平衡树那样的「区间翻转」操作？为什么？",
         "结论：不能高效支持，区间翻转应使用 FHQ-Treap 或 Splay。理由：区间翻转要求在 O(log n) 内把任意区间 [l, r] 隔离成一棵独立子树打懒标记，这需要 split/merge 或 splay 旋转把端点提到树顶；而替罪羊树不旋转也不分裂，[l, r] 在树中横跨多个分散子树，无法在不破坏权重平衡的前提下把它们合并成单棵子树打标记。常见错路：试图用替罪羊树统一替代所有平衡树，忽略了它只适合按值检索与高维划分而不适合区间拓扑切割。"),
    ],
))

# 3. 主题一：推导卡 DERIVE 1（精简为 2 步）
SEC.append(DERIVE(
    "替罪羊树的 α-权重平衡上界与均摊 O(log n) 证明",
    [P("问题：把一棵大小为 S 的子树拍扁重排需要 O(S) 的暴力时间。频繁重建会不会退化成 O(n^2)？平衡因子 α 应取多大才能同时控住树高与重建频次？")],
    [("第一步：树高严格上界与最高失衡祖先（替罪羊）",
      [P("只要全树每个节点都满足 <code>max(nodes[ls], nodes[rs]) &lt;= α · nodes[u]</code>，从根每向下一层子树物理规模至少乘以 α，故整棵树严格最坏高度不超过 <code>log_{1/α}(n)</code>（α = 0.75 时 <code>log_{4/3}(10^5) ≈ 40</code>）。一次增删可能导致路径上多个祖先同时失衡，回溯时记录<b>最靠近根（最高）</b>的失衡点 <code>scapegoat</code> 并一次性对它整棵拍扁二分重建即可。")],
      [P("验证：重建后，新子树内任意节点的左右子树大小差至多为 1（占比约 0.5），要再次触发 <code>&gt; α · S</code>（如 0.75S）的偏斜，至少要再向同一侧累积 Ω(S) 次插入或删除。")]),
     ("第二步：O(S) 重建如何平摊到均摊 O(log n) 与 α 选型",
      [P("每次把规模为 S 的子树拍扁花费 O(S)，但它必然消耗掉了自上次重建以来至少 (2α - 1)S 次增删所积累的不平衡差值。将 O(S) 平摊到这 Ω(S) 次操作上，每个祖先位置仅分摊 O(1) 费用；单次操作最多经过 <code>log_{1/α}(n)</code> 个祖先，因此总均摊时间严格为 <code>O(log n)</code>。"),
       T(["α 取值", "最大树高倍数 log_{1/α}(2)", "重建频率与适用场景"], [
           ["α = 0.60", "≈ 1.36 log_2 n（树很矮）", "重建频繁，查询极多、修改极少时适用"],
           ["α = 0.75", "≈ 2.41 log_2 n（均衡）", "竞赛默认甜点值，兼顾树高与重建开销"],
           ["α = 0.85", "≈ 4.26 log_2 n（树较深）", "重建极少，插入密集、查询稀疏时适用"],
       ])],
      [P("验证：α 逼近 0.5 时每次插入都可能触发重建退化回 O(n)；α 逼近 1 时树高失控；取 α ∈ [0.7, 0.8] 常数最稳。")])],
    [P("结论：替罪羊树靠「惰性删除 + 最高失衡祖先拍扁二分重建」实现最坏 O(log n) 查询与均摊 O(log n) 增删，也是唯一能直接推广到 KD-Tree 等不可旋转高维结构的平衡机制。")],
    cover="覆盖：α-树高上界 / 拍扁重构均摊分析 / α 取值权衡",
    think=[
        ("插入回溯时如果发现多个祖先同时失衡，为什么必须重建「最靠近根的最高失衡祖先」，而不是遇到第一个失衡节点就立刻重建？",
         "结论：只重建最低失衡点无法消除上方祖先的失衡，若每遇到一个失衡点都重建则会在同一次插入里把同一批节点反复拍扁多次。理由：最高失衡祖先 u 的子树已经完整包含了下方所有失衡祖先，对 u 一次性拍扁二分重建后，u 内部所有节点都恢复了 0.5 严格平衡，且物理规模 S 只被线性扫描一次。常见错路：在递归回溯途中每层各自触发 rebuild，导致同一次插入发生多次嵌套重建，常数暴增。"),
    ],
))

# 4. 主题一：主例题算法落地卡 WALK 1（P3369，精简题面与 3 步）
SEC.append(WALK(
    "替罪羊树实现普通平衡树：惰性删除、回溯找失衡点与二分拍扁重建",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3369" target="_blank" rel="noopener">洛谷 P3369 【模板】普通平衡树</a> <span class="badge diff">提高+</span> —— 维护可重整数集，支持 n ≤ 10^5 次操作（|x| ≤ 10^7）：插入、删一个 x、查排名、查第 k 小、查前驱与后继。')],
    [("① 拍扁与二分重建（push_up / flatten / build / rebuild）",
      [P("<code>flatten(u)</code> 仅收集 <code>cnt[u] &gt; 0</code> 的活节点，惰性废点在重建时自动清理；<code>build</code> 取中点 <code>mid</code> 递归挂载左右子树并 <code>push_up</code>。"),
       C("inline void push_up(int u) {\n    nodes[u] = nodes[ls[u]] + nodes[rs[u]] + 1;\n    alive[u] = alive[ls[u]] + alive[rs[u]] + (cnt[u] > 0);\n    sz[u] = sz[ls[u]] + sz[rs[u]] + cnt[u];\n}\nvoid flatten(int u) {\n    if (!u) return;\n    flatten(ls[u]);\n    if (cnt[u] > 0) flat.push_back(u);\n    flatten(rs[u]);\n}\nint build(int l, int r) {\n    if (l > r) return 0;\n    int mid = (l + r) >> 1;\n    int u = flat[mid];\n    ls[u] = build(l, mid - 1);\n    rs[u] = build(mid + 1, r);\n    push_up(u);\n    return u;\n}\nvoid rebuild(int &u) {\n    flat.clear();\n    flatten(u);\n    u = build(0, (int)flat.size() - 1);\n}", "拍扁与二分重建")],
      [P("<code>rebuild</code> 必须传引用 <code>int &amp;u</code>，才能把父节点的 <code>ls/rs</code> 或 <code>root</code> 原地改写为新子树的根 <code>flat[mid]</code>。")]),
     ("② 指针覆盖定位最高失衡点（insert / erase）",
      [P("用全局指针 <code>int *bad_ptr = nullptr;</code> 在递归回溯时不断覆盖记录失衡子树的引用地址 <code>&amp;u</code>；递归退出到顶层时，它保存的恰好就是最靠近根的最高失衡点指针。"),
       C("int *bad_ptr = nullptr;\nvoid insert_rec(int &u, int v) {\n    if (!u) { u = new_node(v); return; }\n    if (val[u] == v) ++cnt[u];\n    else if (v < val[u]) insert_rec(ls[u], v);\n    else insert_rec(rs[u], v);\n    push_up(u);\n    if (is_bad(u)) bad_ptr = &u;\n}\nvoid insert_val(int v) {\n    bad_ptr = nullptr;\n    insert_rec(root, v);\n    if (bad_ptr) rebuild(*bad_ptr);\n}", "指针回溯定位最高失衡点"),
       DIAG("flow", cap="替罪羊树插入并定位最高失衡点（替罪羊）的流程", items=[
           "入口：令 bad_ptr = nullptr，调用 insert_rec(root, v)",
           {"c": "insert_rec(v < val[u] ? ls[u] : rs[u], v);", "t": "按普通 BST 递归向下寻找或新建节点"},
           {"c": "push_up(u);", "t": "自底向上回溯，重算 nodes / alive / sz"},
           {"q": "回溯到节点 u 时 is_bad(u) 为真？", "yes": "覆盖 bad_ptr = &u（越靠近根越晚覆盖）", "no": "继续向上回溯"},
           {"q": "递归结束后 bad_ptr != nullptr？", "yes": "执行 rebuild(*bad_ptr) 拍扁二分重建该子树", "no": "整棵树保持 α-平衡，操作结束"},
       ])],
      [P("<code>ls[]</code>、<code>rs[]</code> 与 <code>root</code> 均为静态全局存储，<code>&amp;u</code> 地址始终有效，无需开额外路径栈即可精准拿到最高失衡指针。")]),
     ("③ 废点安全查询与完整可编译程序",
      [P("用 <code>get_kth(get_rank(x) - 1)</code> 和 <code>get_kth(get_rank(x + 1))</code> 求前驱与后继，完全基于活计数 <code>sz</code>，天然免疫惰性废点干扰。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const double ALPHA = 0.75;

int ls[MAXN], rs[MAXN], val[MAXN], cnt[MAXN];
int nodes[MAXN], alive[MAXN], sz[MAXN];
int root = 0, tot = 0;
int *bad_ptr = nullptr;
vector<int> flat;

inline int new_node(int v) {
    ++tot;
    ls[tot] = rs[tot] = 0;
    val[tot] = v;
    cnt[tot] = nodes[tot] = alive[tot] = sz[tot] = 1;
    return tot;
}

inline void push_up(int u) {
    nodes[u] = nodes[ls[u]] + nodes[rs[u]] + 1;
    alive[u] = alive[ls[u]] + alive[rs[u]] + (cnt[u] > 0);
    sz[u] = sz[ls[u]] + sz[rs[u]] + cnt[u];
}

inline bool is_bad(int u) {
    if (nodes[u] < 5) return false;
    return max(nodes[ls[u]], nodes[rs[u]]) > ALPHA * nodes[u]
        || alive[u] < ALPHA * nodes[u];
}

void flatten(int u) {
    if (!u) return;
    flatten(ls[u]);
    if (cnt[u] > 0) flat.push_back(u);
    flatten(rs[u]);
}

int build(int l, int r) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = flat[mid];
    ls[u] = build(l, mid - 1);
    rs[u] = build(mid + 1, r);
    push_up(u);
    return u;
}

void rebuild(int &u) {
    flat.clear();
    flatten(u);
    u = build(0, (int)flat.size() - 1);
}

void insert_rec(int &u, int v) {
    if (!u) { u = new_node(v); return; }
    if (val[u] == v) ++cnt[u];
    else if (v < val[u]) insert_rec(ls[u], v);
    else insert_rec(rs[u], v);
    push_up(u);
    if (is_bad(u)) bad_ptr = &u;
}

void erase_rec(int &u, int v) {
    if (!u) return;
    if (val[u] == v) {
        if (cnt[u] > 0) --cnt[u];
    } else if (v < val[u]) {
        erase_rec(ls[u], v);
    } else {
        erase_rec(rs[u], v);
    }
    push_up(u);
    if (is_bad(u)) bad_ptr = &u;
}

void insert_val(int v) {
    bad_ptr = nullptr;
    insert_rec(root, v);
    if (bad_ptr) rebuild(*bad_ptr);
}

void erase_val(int v) {
    bad_ptr = nullptr;
    erase_rec(root, v);
    if (bad_ptr) rebuild(*bad_ptr);
}

int get_rank(int v) {
    int u = root, res = 1;
    while (u) {
        if (v <= val[u]) u = ls[u];
        else { res += sz[ls[u]] + cnt[u]; u = rs[u]; }
    }
    return res;
}

int get_kth(int k) {
    int u = root;
    while (u) {
        int lsz = sz[ls[u]];
        if (k <= lsz) u = ls[u];
        else if (k <= lsz + cnt[u]) return val[u];
        else { k -= lsz + cnt[u]; u = rs[u]; }
    }
    return 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    while (n--) {
        int opt, x;
        cin >> opt >> x;
        if (opt == 1) insert_val(x);
        else if (opt == 2) erase_val(x);
        else if (opt == 3) cout << get_rank(x) << '\n';
        else if (opt == 4) cout << get_kth(x) << '\n';
        else if (opt == 5) cout << get_kth(get_rank(x) - 1) << '\n';
        else if (opt == 6) cout << get_kth(get_rank(x + 1)) << '\n';
    }
    return 0;
}''', "洛谷 P3369 · 替罪羊树完整代码")],
      [P("<code>get_rank(x + 1)</code> 统计的是 ≤ x 的活元素总数加 1，故无论 x 是否存在或重复，<code>get_kth(get_rank(x + 1))</code> 都严格返回后继；若 x 可达 <code>INT_MAX</code> 需用 <code>long long</code> 防 <code>x + 1</code> 溢出。")])],
    [P("竞赛用法：替罪羊树全程无旋转、不靠随机数，且 <code>get_rank</code> + <code>get_kth</code> 联动求前驱后继完美免疫惰性废点干扰。")],
    cover="覆盖：洛谷 P3369 / 替罪羊树模板与废点安全查询",
    tags=["模型：替罪羊树", "均摊 O(n log n)", "坑：废点干扰前驱后继"],
    think=[
        ("如果直接沿 BST 写传统的 get_prev(x)（遇到 val[u] < x 就记录 ans = val[u] 并向右走），在替罪羊树里为什么容易 WA？",
         "结论：因为替罪羊树采用惰性删除，树里可能残留着 cnt[u] == 0 的已删废点，直接记录 val[u] 会把已经删掉的数当成合法前驱输出。理由：即使在更新 ans 前加上 if (cnt[u] > 0)，当某个节点 val[u] < x 且 cnt[u] == 0 时，你依然需要向左子树还是右子树递归也必须小心（右子树可能全空导致正确答案其实在左子树），而用 get_kth(get_rank(x) - 1) 完全基于活元素计数 sz，天然跳过所有 cnt == 0 的废点且代码只需一行。常见错路：把普通 BST 的前驱后继函数直接抄到替罪羊树里，遇删点测试点 WA。"),
    ],
))

# 5. 主题一变体：用法卡（P6136，精简为 2 步）
SEC.append(WALK(
    "用法 · 替罪羊树工程优化：废点内存池复用与 10^6 强制在线",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P6136" target="_blank" rel="noopener">洛谷 P6136 【模板】普通平衡树（数据加强版）</a> <span class="badge diff">提高+</span> —— 初始 n ≤ 10^5 个数，m ≤ 10^6 次强制在线异或解密操作（x ≤ 10^9），要求在百万级数据下控制内存与常数。')],
    [("① 废点回收栈、静态 flat 数组与整数判失衡",
      [P("在 <code>flatten</code> 遇到 <code>cnt[u] == 0</code> 时将下标压入 <code>rubbish[]</code>，<code>new_node</code> 优先复用；同时用静态数组 <code>flat[MAXN]</code> 与整数乘法 <code>* 4 &gt; * 3</code> 替代浮点判定 α = 0.75，并用 <code>long long</code> 接收 <code>get_rank</code> 参数防 <code>x + 1</code> 溢出。"),
       C("inline int new_node(int v) {\n    int u = rtop ? rubbish[rtop--] : ++tot;\n    ls[u] = rs[u] = 0;\n    val[u] = v;\n    cnt[u] = nodes[u] = alive[u] = sz[u] = 1;\n    return u;\n}\nvoid flatten(int u) {\n    if (!u) return;\n    flatten(ls[u]);\n    if (cnt[u] > 0) flat[fcnt++] = u;\n    else rubbish[++rtop] = u;\n    flatten(rs[u]);\n}\nint get_rank(long long v) {\n    int u = root, res = 1;\n    while (u) {\n        if (v <= val[u]) u = ls[u];\n        else { res += sz[ls[u]] + cnt[u]; u = rs[u]; }\n    }\n    return res;\n}", "废点复用、静态数组与防溢出排名查询")],
      [P("静态数组消除了 <code>vector</code> 动态扩容与缓存抖动，废点回收避免反复插删不同权值撑爆节点池。")]),
     ("② 完整可编译程序（P6136）",
      [P("结合强制在线异或解密与异或校验输出，汇总得到百万级高速替罪羊树实现。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1100005;

int ls[MAXN], rs[MAXN], val[MAXN], cnt[MAXN];
int nodes[MAXN], alive[MAXN], sz[MAXN];
int flat[MAXN], rubbish[MAXN];
int root = 0, tot = 0, rtop = 0, fcnt = 0;
int *bad_ptr = nullptr;

inline int new_node(int v) {
    int u = rtop ? rubbish[rtop--] : ++tot;
    ls[u] = rs[u] = 0;
    val[u] = v;
    cnt[u] = nodes[u] = alive[u] = sz[u] = 1;
    return u;
}

inline void push_up(int u) {
    nodes[u] = nodes[ls[u]] + nodes[rs[u]] + 1;
    alive[u] = alive[ls[u]] + alive[rs[u]] + (cnt[u] > 0);
    sz[u] = sz[ls[u]] + sz[rs[u]] + cnt[u];
}

inline bool is_bad(int u) {
    if (nodes[u] < 5) return false;
    return max(nodes[ls[u]], nodes[rs[u]]) * 4 > nodes[u] * 3
        || alive[u] * 4 < nodes[u] * 3;
}

void flatten(int u) {
    if (!u) return;
    flatten(ls[u]);
    if (cnt[u] > 0) flat[fcnt++] = u;
    else rubbish[++rtop] = u;
    flatten(rs[u]);
}

int build(int l, int r) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = flat[mid];
    ls[u] = build(l, mid - 1);
    rs[u] = build(mid + 1, r);
    push_up(u);
    return u;
}

void rebuild(int &u) {
    fcnt = 0;
    flatten(u);
    u = build(0, fcnt - 1);
}

void insert_rec(int &u, int v) {
    if (!u) { u = new_node(v); return; }
    if (val[u] == v) ++cnt[u];
    else if (v < val[u]) insert_rec(ls[u], v);
    else insert_rec(rs[u], v);
    push_up(u);
    if (is_bad(u)) bad_ptr = &u;
}

void erase_rec(int &u, int v) {
    if (!u) return;
    if (val[u] == v) {
        if (cnt[u] > 0) --cnt[u];
    } else if (v < val[u]) {
        erase_rec(ls[u], v);
    } else {
        erase_rec(rs[u], v);
    }
    push_up(u);
    if (is_bad(u)) bad_ptr = &u;
}

inline void insert_val(int v) {
    bad_ptr = nullptr;
    insert_rec(root, v);
    if (bad_ptr) rebuild(*bad_ptr);
}

inline void erase_val(int v) {
    bad_ptr = nullptr;
    erase_rec(root, v);
    if (bad_ptr) rebuild(*bad_ptr);
}

int get_rank(long long v) {
    int u = root, res = 1;
    while (u) {
        if (v <= val[u]) u = ls[u];
        else { res += sz[ls[u]] + cnt[u]; u = rs[u]; }
    }
    return res;
}

int get_kth(int k) {
    int u = root;
    while (u) {
        int lsz = sz[ls[u]];
        if (k <= lsz) u = ls[u];
        else if (k <= lsz + cnt[u]) return val[u];
        else { k -= lsz + cnt[u]; u = rs[u]; }
    }
    return 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    for (int i = 0; i < n; ++i) {
        int a;
        cin >> a;
        insert_val(a);
    }
    int last = 0, xr = 0;
    while (m--) {
        int opt, x;
        cin >> opt >> x;
        x ^= last;
        if (opt == 1) insert_val(x);
        else if (opt == 2) erase_val(x);
        else {
            if (opt == 3) last = get_rank(x);
            else if (opt == 4) last = get_kth(x);
            else if (opt == 5) last = get_kth(get_rank(x) - 1);
            else last = get_kth(get_rank((long long)x + 1));
            xr ^= last;
        }
    }
    cout << xr << '\n';
    return 0;
}''', "洛谷 P6136 · 替罪羊树工程优化完整代码")],
      [P("百万级操作下，静态数组 + 废点复用 + 整数比较使替罪羊树时空紧凑且完全不依赖 <code>mt19937</code>；若初始数组提前排序再直接二分 <code>build</code>，初始建树还能降到严格 O(n)。")])],
    [P("竞赛用法：当题目不允许旋转（如 KD-Tree、树套树外层）或需要确定性最坏树高上界且不想写 AVL/红黑树时，工程化替罪羊树性价比最高。")],
    cover="覆盖：替罪羊树内存回收与常数优化 / 洛谷 P6136",
    tags=["模型：工程化替罪羊树", "O((n+m) log n)", "坑：废点回收与 x+1 溢出"],
    think=[
        ("如果把 is_bad(u) 里的 nodes[u] < 5 保护条件去掉，或者只在 insert 时检查失衡而在 erase 时不检查失衡，分别会引发什么后果？",
         "结论：去掉小规模保护只会导致少量无效微重建（仍正确但拖慢常数），而 erase 时不检查废点失衡则会导致整棵树堆满死节点，查询退化为 O(n)。理由：设想先插入 10^5 个递增数再删光 99999 个，如果删点不触发重建清理废点，树里依然挂着 10^5 个 cnt=0 的空壳节点，后续哪怕只剩 1 个活节点，树高也依然是 log(10^5) 且大量反复插删新值会把内存池撑爆。常见错路：只记得在 insert 里判偏斜失衡，漏了 erase 里的废点比例失衡判定。"),
    ],
))

# 6. 主题二：经典平衡树家族 · 基础说明卡 INTRO 2
SEC.append(INTRO(
    "经典平衡树家族：AVL、红黑树、SBT 与竞赛六强选型",
    what=[L([
        "<b>AVL 树（高度平衡）：</b>维护子树高度 <code>h[u]</code>，严格要求 <code>|h[ls] - h[rs]| &lt;= 1</code>，通过 LL/RR 单旋与 LR/RL 双旋修复。",
        "<b>红黑树（黑高平衡）：</b>节点染红/黑，满足「根黑、空叶黑、红点不相邻、根到叶黑高一致」，最长路径不超过最短路径 2 倍，是 C++ <code>std::set/map</code> 底层实现。",
        "<b>SBT（Size Balanced Tree）：</b>利用节点数 <code>sz[u]</code> 维护「侄子子树大小 ≤ 叔叔子树大小」（<code>sz[ls[ls]] &lt;= sz[rs]</code> 等 4 情形），零额外平衡字段。",
    ])],
    can=[
        T(["平衡树", "核心不变量", "树高保证", "旋转 / 复杂度特点", "竞赛适用场景"], [
            ["FHQ-Treap", "BST + 随机大根堆", "期望 O(log n)", "无旋转，split/merge 代码最短", "首选万能板子：权值/序列/可持久化"],
            ["有旋 Treap", "BST + 随机大根堆", "期望 O(log n)", "单旋 + cnt 压缩，只读查询快", "纯权值大数据卡常（10^6 级）"],
            ["Splay", "无显式标记，双旋伸展", "均摊 O(log n)", "维护 fa[]，支持区间提取与 LCT", "序列操作、按编号查排名、LCT 底层"],
            ["替罪羊树", "max(ls, rs) ≤ α·sz", "最坏 O(log n)", "无旋转，失衡整棵拍扁二分重建", "不能旋转的结构：KD-Tree / 树套树"],
            ["SBT", "侄子 sz ≤ 叔叔 sz", "严格 O(log n)", "maintain 4 情形旋转，自带 sz", "纯权值极速查询（无区间翻转）"],
            ["AVL / 红黑树", "高度差≤1 / 黑高一致", "严格 O(log n)", "代码长、分类多，红黑树写操作≤3旋", "STL 底层与工程库，考场一般不手写"],
        ]),
        DIAG("compare", cap="无旋重建派（替罪羊树）vs 旋转维护派（Treap / Splay / AVL / 红黑树 / SBT）",
             left=("替罪羊树（拍扁二分重建）", [
                 "完全不旋转，天然适配 KD-Tree 与树套树外层",
                 "无随机性，最坏查询树高严格 ≤ log_{1/α}(n)",
                 "靠惰性删除维护，需区分 nodes / alive / sz",
                 "不支持直接区间分裂翻转，不适合可持久化",
             ]),
             right=("旋转 / 分裂派（Treap / Splay / 红黑树 / SBT）", [
                 "局部改常数条指针，无偶发单次 O(S) 重建停顿",
                 "FHQ-Treap 与 Splay 可高效支持区间翻转与插删",
                 "Splay 维护 fa[] 支持 LCT 与按编号直达查排名",
                 "红黑树/AVL/SBT 严格最坏 O(log n)，常用于标准库",
             ])),
    ],
    frame=[
        C("// SBT maintain 核心框架（flag=false 检查左偏，flag=true 检查右偏）\nvoid maintain(int &u, bool flag) {\n    if (!u) return;\n    if (!flag) {\n        if (sz[ls[ls[u]]] > sz[rs[u]]) zig(u);                     // LL\n        else if (sz[rs[ls[u]]] > sz[rs[u]]) { zag(ls[u]); zig(u); } // LR\n        else return;\n    } else {\n        if (sz[rs[rs[u]]] > sz[ls[u]]) zag(u);                     // RR\n        else if (sz[ls[rs[u]]] > sz[ls[u]]) { zig(rs[u]); zag(u); } // RL\n        else return;\n    }\n    maintain(ls[u], false); maintain(rs[u], true);\n    maintain(u, false);     maintain(u, true);\n}", "SBT 节点数平衡维护骨架"),
    ],
    cover="覆盖：AVL / 红黑树 / SBT / 六大平衡树选型对照",
    think=[
        ("既然 AVL 树的高度上界（1.44 log n）比红黑树（2 log n）更严格，为什么 C++ std::map 和 Java TreeMap 都选了红黑树而不是 AVL 树？",
         "结论：红黑树在频繁插入和删除的混合负载下旋转次数远少于 AVL 树，且删除只需至多 3 次旋转即可恢复平衡。理由：AVL 的高度差 <= 1 条件过于苛刻，一次删除后可能需要从叶到根一路回溯执行 O(log n) 次旋转；而红黑树允许路径长度最多相差 2 倍，用轻微放宽的查询深度换来了插入 <= 2 旋、删除 <= 3 旋的极稳写性能（且变色操作只改 1 bit，几乎无指针写开销）。常见错路：只看最坏树高系数就断言 AVL 全面优于红黑树。"),
    ],
))

# 7. 主题二：推导卡 DERIVE 2（精简为 2 步）
SEC.append(DERIVE(
    "为什么竞赛首选「FHQ-Treap + Splay + 替罪羊树」而少手写红黑树？",
    [P("问题：同为 O(log n) 平衡树，为什么工程标准库选红黑树，而算法竞赛却普遍用 FHQ-Treap、Splay 与替罪羊树？")],
    [("第一步：写操作旋转次数 vs 考场代码复杂度",
      [P("红黑树删除需处理 4 大类对称情形，考场手写代码量大且极易漏边界；而只需要有序集合（插入/删点/前驱/后继）时直接用 <code>std::set/multiset</code> 即可免费拿到红黑树性能。一旦题目要求「查排名、第 k 小或区间操作」，FHQ-Treap 用 30 行 <code>split/merge</code> 就能兼顾权值、序列与可持久化。")],
      [P("验证：SBT 虽然把 <code>sz</code> 直接复用成平衡指标且均摊 O(1) 旋，但因无法 O(log n) 提取任意区间，现代竞赛里大多已被代码更短的 FHQ-Treap 替代。")]),
     ("第二步：三剑客的互补选型边界",
      [P("① 常规权值/序列/可持久化题一律首选 <b>FHQ-Treap</b>；② 需要维护父指针 <code>fa[]</code>、按编号直达查排名或做 LCT 辅助树时选 <b>Splay</b>；③ 节点挂有高维包围盒或内层重型树结构而<b>禁止旋转</b>时选 <b>替罪羊树</b>。")],
      [P("验证：三者分别覆盖「无旋分裂」「双旋父指针」「拍扁重建」三种不可替代的机制，合起来可解决 99% 的平衡树考题。")])],
    [P("结论：无需在考场硬背红黑树或 AVL，精通「FHQ-Treap + Splay + 替罪羊树」并清楚其余平衡树的权衡即可。")],
    cover="覆盖：平衡树竞赛选型推导 / 三剑客分工",
))

# 7. 易错与动手复现
SEC.append(WARN("写替罪羊树最容易犯的 4 个错", [
    "<b>错 1：把 <code>sz[u]</code>（含重复计数）拿来当失衡判据。</b> 若同一个数 x 被插入 10^5 次，该节点 <code>cnt[u] = 10^5</code>，用 <code>sz</code> 判失衡会导致整棵树永远无法平衡而每次插入都全树重建退化成 O(n^2)！平衡判据必须用物理节点数 <code>nodes[u]</code> 和有效节点数 <code>alive[u]</code>。",
    "<b>错 2：直接在含废点的树里写普通 BST 前驱/后继。</b> 废点 <code>cnt[u] == 0</code> 会污染前驱/后继结果，应统一使用 <code>get_kth(get_rank(x) - 1)</code> 与 <code>get_kth(get_rank((long long)x + 1))</code>。",
    "<b>错 3：回溯时遇到第一个失衡节点就立刻 <code>rebuild</code>。</b> 必须在递归结束后对最高失衡点一次性重建，否则单次插入可能触发多次嵌套重建。",
    "<b>错 4：重构 <code>build</code> 时忘记重置叶子儿子的 <code>ls/rs</code>。</b> <code>build</code> 复用旧节点编号，必须明确赋值 <code>ls[u] = build(...)</code> 与 <code>rs[u] = build(...)</code>（空区间返回 0）再 <code>push_up(u)</code>，否则会残留重建前的旧指针形成环！",
]))

SEC.append(REPRO(
    "关闭代码独立默写替罪羊树的 <code>flatten</code>、<code>build</code> 与二级指针定位最高失衡点，构造「插入 10^5 个相同值 42」与「插入 1..10^5 再全删」两组极端数据测试耗时。",
    "刻意把 <code>is_bad</code> 里的 <code>nodes</code> 错改成 <code>sz</code>，输入 20000 次相同的 <code>1 7</code>，实测并观察耗时暴涨的原因。",
))

# 8. 数学补给
M = MATH("替罪羊树势能函数与最坏单次重建界", [
    P("对每个节点 u 定义局部势能 Δ(u) = max(0, |nodes[ls[u]] - nodes[rs[u]]| - 1)，整棵树势能 Φ = c · Σ_u Δ(u)（其中常数 c = 1 / (2α - 1)）。"),
    P("每次插入或删除仅修改从根到叶路径上至多 h ≤ log_{1/α}(n) 个祖先的子树规模，每个祖先的 Δ(u) 至多增加 1，因此单次操作使总势能 Φ 至多增加 c · log_{1/α}(n) = O(log n)。"),
    P("当某棵规模为 S = nodes[u] 的子树因偏斜触发重建时，较大一侧至少有 αS 个节点，较小一侧至多 (1 - α)S 个节点，故重建前该节点独占的势能 Δ(u) ≥ (2α - 1)S - 1，重建后整个子树完全平衡使该子树内所有节点的 Δ 全部归零，势能至少下降 c · ((2α - 1)S - 1) ≈ S，恰好完全支付掉 O(S) 的拍扁重建开销！因此连续 m 次操作的总时间严格为 O(m log n)。"),
])

# 9. 自测清单
CHECK = [
    "能讲清替罪羊树必须区分 nodes / alive / sz 三个字段的原因，以及为何不能用 sz 判平衡。",
    "能独立写出替罪羊树的拍扁重构与二级指针定位最高失衡点。",
    "能准确说出 FHQ-Treap、Splay、替罪羊树、AVL、红黑树、SBT 六种平衡树的核心差异与适用题型。",
]

# 10. 挑战题 1：P3285 [SCOI2014] 方伯伯的OJ
CH1 = CH(
    "[SCOI2014] 方伯伯的OJ", "P3285", "省选/NOI-", "https://www.luogu.com.cn/problem/P3285",
    [P("初始有 n ≤ 10^8 名用户，按排名 1..n 依次编号为 1..n。进行 m ≤ 10^5 次<b>强制在线</b>操作（输入里的 x, y, k 都要先减去上一次输出的答案 a，初始 a = 0）：<code>1 x y</code> 把编号 x 改为 y（保证 y 未出现过）并输出其当前排名；<code>2 x</code> 把编号 x 移到第 1 名并输出其原排名；<code>3 x</code> 把编号 x 移到最后一名并输出其原排名；<code>4 k</code> 输出当前第 k 名的用户编号。")],
    sample="输入：\n10 10\n1 2 11\n3 13\n2 5\n3 7\n2 8\n2 10\n2 11\n3 14\n2 18\n4 9\n\n输出：\n2\n2\n2\n4\n3\n5\n5\n7\n8\n11",
    hint=[
        "n 高达 10^8，不可能建 10^8 个节点！但 m 只有 10^5，绝大多数相邻编号从未被分开过，可以把连续一段编号 <code>[L, R]</code> 压缩成平衡树里的<b>一个区间节点</b>。",
        "用 <code>std::map&lt;int, int&gt; mp</code> 记录「区间右端点 R → 平衡树节点下标 u」，查找任意编号 x 所属区间只需 <code>mp.lower_bound(x)</code>；在替罪羊树节点上顺手维护父指针 <code>fa[]</code>，利用替罪羊树严格的 O(log m) 树高直接沿 <code>fa[]</code> 爬回树根即可算出当前排名！",
    ],
    idea=[
        "初始整棵树只有一个节点 <code>[1, n]</code>，记 <code>mp[n] = root</code>。每个节点维护区间 <code>[L, R]</code>、长度 <code>len</code>（0 表示惰性删除）、子树总人数 <code>sz</code>、物理节点数 <code>nodes</code>、活节点数 <code>alive</code> 与父指针 <code>fa</code>。",
        "<b>拆区间技巧：</b>设 x 落在节点 u 的区间 <code>[oldL, oldR]</code> 内。先沿 <code>fa[]</code> 爬到根算出 u 左边总人数，加上 <code>x - oldL + 1</code> 即为 x 的原排名 <code>rk</code>。接着先把 u 原地缩为单点 <code>[x, x]</code>，若 <code>oldL &lt; x</code> 则把 <code>[oldL, x - 1]</code> 挂在 u 的前驱位置（左子树最右端），若 <code>x &lt; oldR</code> 则把 <code>[x + 1, oldR]</code> 挂在 u 的后继位置（右子树最左端），同步更新 <code>mp</code> 与回溯重构。",
        "拆完后：对于操作 1，直接把 u 的区间改为 <code>[y, y]</code> 并更新 <code>mp[y] = u</code>；对于操作 2 / 3，将 u 惰性删除（<code>len[u] = 0</code>），再在树的最左端或最右端插入新单点节点 <code>[x, x]</code>。",
        "操作 4 直接按子树总人数 <code>sz</code> 二分下走，落在节点 u 时返回 <code>L[u] + k - 1</code>。因为 <code>rebuild</code> 复用原节点编号，<code>mp</code> 里的节点下标始终有效！",
        "总节点数不超过 3m，时间复杂度均摊 O(m log m)，空间 O(m)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXM = 400005;

int ls[MAXM], rs[MAXM], fa[MAXM];
int L[MAXM], R[MAXM], len[MAXM];
int sz[MAXM], nodes[MAXM], alive[MAXM];
int flat[MAXM];
int root = 0, tot = 0, fcnt = 0;
map<int, int> mp;

inline int new_node(int l, int r) {
    ++tot;
    ls[tot] = rs[tot] = fa[tot] = 0;
    L[tot] = l;
    R[tot] = r;
    len[tot] = sz[tot] = r - l + 1;
    nodes[tot] = alive[tot] = 1;
    return tot;
}

inline void push_up(int u) {
    sz[u] = sz[ls[u]] + sz[rs[u]] + len[u];
    nodes[u] = nodes[ls[u]] + nodes[rs[u]] + 1;
    alive[u] = alive[ls[u]] + alive[rs[u]] + (len[u] > 0);
}

inline bool is_bad(int u) {
    if (nodes[u] < 5) return false;
    return max(nodes[ls[u]], nodes[rs[u]]) * 4 > nodes[u] * 3
        || alive[u] * 4 < nodes[u] * 3;
}

void flatten(int u) {
    if (!u) return;
    flatten(ls[u]);
    if (len[u] > 0) flat[fcnt++] = u;
    flatten(rs[u]);
}

int build(int l, int r, int p) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = flat[mid];
    fa[u] = p;
    ls[u] = build(l, mid - 1, u);
    rs[u] = build(mid + 1, r, u);
    push_up(u);
    return u;
}

void rebuild_at(int u) {
    int p = fa[u];
    bool is_r = (p && rs[p] == u);
    fcnt = 0;
    flatten(u);
    int sub = build(0, fcnt - 1, p);
    if (!p) root = sub;
    else (is_r ? rs[p] : ls[p]) = sub;
    for (int cur = p; cur; cur = fa[cur]) push_up(cur);
}

void fix_up(int u) {
    int bad = 0;
    for (int cur = u; cur; cur = fa[cur]) {
        push_up(cur);
        if (is_bad(cur)) bad = cur;
    }
    if (bad) rebuild_at(bad);
}

int get_rank(int u) {
    int res = sz[ls[u]] + 1;
    for (int cur = u; fa[cur]; cur = fa[cur]) {
        int p = fa[cur];
        if (cur == rs[p]) res += sz[ls[p]] + len[p];
    }
    return res;
}

void attach_left(int u, int v) {
    if (!ls[u]) {
        ls[u] = v;
        fa[v] = u;
    } else {
        int p = ls[u];
        while (rs[p]) p = rs[p];
        rs[p] = v;
        fa[v] = p;
    }
    fix_up(v);
}

void attach_right(int u, int v) {
    if (!rs[u]) {
        rs[u] = v;
        fa[v] = u;
    } else {
        int p = rs[u];
        while (ls[p]) p = ls[p];
        ls[p] = v;
        fa[v] = p;
    }
    fix_up(v);
}

void insert_front(int v) {
    if (!root) { root = v; fa[v] = 0; return; }
    int p = root;
    while (ls[p]) p = ls[p];
    ls[p] = v;
    fa[v] = p;
    fix_up(v);
}

void insert_back(int v) {
    if (!root) { root = v; fa[v] = 0; return; }
    int p = root;
    while (rs[p]) p = rs[p];
    rs[p] = v;
    fa[v] = p;
    fix_up(v);
}

int kth(int k) {
    int u = root;
    while (u) {
        if (k <= sz[ls[u]]) u = ls[u];
        else if (k <= sz[ls[u]] + len[u]) return L[u] + (k - sz[ls[u]]) - 1;
        else { k -= sz[ls[u]] + len[u]; u = rs[u]; }
    }
    return 0;
}

int split_point(int x, int &rk) {
    auto it = mp.lower_bound(x);
    int u = it->second;
    int oldL = L[u], oldR = R[u];
    rk = get_rank(u) + (x - oldL);
    mp.erase(it);
    L[u] = R[u] = x;
    len[u] = 1;
    fix_up(u);
    if (oldL < x) {
        int lv = new_node(oldL, x - 1);
        mp[x - 1] = lv;
        attach_left(u, lv);
    }
    if (x < oldR) {
        int rv = new_node(x + 1, oldR);
        mp[oldR] = rv;
        attach_right(u, rv);
    }
    return u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    root = new_node(1, n);
    mp[n] = root;
    int last = 0;
    while (m--) {
        int opt;
        cin >> opt;
        if (opt == 1) {
            int x, y;
            cin >> x >> y;
            x -= last;
            y -= last;
            int rk = 0;
            int u = split_point(x, rk);
            L[u] = R[u] = y;
            mp[y] = u;
            last = rk;
            cout << last << '\n';
        } else if (opt == 2) {
            int x;
            cin >> x;
            x -= last;
            int rk = 0;
            int u = split_point(x, rk);
            len[u] = 0;
            fix_up(u);
            int nv = new_node(x, x);
            mp[x] = nv;
            insert_front(nv);
            last = rk;
            cout << last << '\n';
        } else if (opt == 3) {
            int x;
            cin >> x;
            x -= last;
            int rk = 0;
            int u = split_point(x, rk);
            len[u] = 0;
            fix_up(u);
            int nv = new_node(x, x);
            mp[x] = nv;
            insert_back(nv);
            last = rk;
            cout << last << '\n';
        } else if (opt == 4) {
            int k;
            cin >> k;
            k -= last;
            last = kth(k);
            cout << last << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("int rk = get_rank(u) + (x - oldL);", "先沿 fa[] 求出节点 u 左端点 oldL 的排名，再加上段内偏移量 x - oldL 即得用户 x 的精确排名。"),
        ("L[u] = R[u] = x; len[u] = 1; fix_up(u);", "先保持 u 存活并挂好左右残段，避免在操作 2/3 中提前标死 u 导致重构把 u 丢弃后无法挂残段。"),
        ("x -= last;", "本题强制在线采用的是「减去上一次答案」而不是异或解密，读题时务必核对。"),
    ],
    pitfalls=[
        "把强制在线规则习惯性写成异或 x ^= last，而 SCOI2014 本题明确是减法 x -= last。",
        "拆区间时先标死 u 再挂左右残段：若中间触发重建把死点 u 清掉，左右残段就会挂到游离节点上丢失。",
        "节点数组只开了 m，而每次拆区间最多把 1 个区间拆成 3 段并新增 1 个单点，数组应至少开到 4m。",
    ],
)

# 11. 挑战题 2：P1110 [ZJOI2007] 报表统计
CH2 = CH(
    "[ZJOI2007] 报表统计", "P1110", "提高+", "https://www.luogu.com.cn/problem/P1110",
    [P("初始有 n ≤ 5×10^5 个各含 1 个元素的序列，按顺序拼接成一个总序列。接下来 m ≤ 5×10^5 次操作：<code>INSERT i k</code> 在第 i 个序列的末尾追加整数 k（|k| ≤ 5×10^8）；<code>MIN_GAP</code> 查询当前总序列中所有相邻元素差值绝对值的最小值；<code>MIN_SORT_GAP</code> 查询当前总序列中任意两个最接近元素的差值绝对值的最小值。")],
    sample="输入：\n3 5\n5 3 1\nINSERT 2 9\nMIN_SORT_GAP\nINSERT 2 6\nMIN_GAP\nMIN_SORT_GAP\n\n输出：\n2\n2\n1",
    hint=[
        "把两个查询彻底解耦：<code>MIN_GAP</code> 只关心相邻元素差，每段序列只需记住首元素 <code>head[i]</code> 和当前尾元素 <code>tail[i]</code>，追加 k 到第 i 段末尾时只会删掉旧相邻差 <code>|tail[i] - head[i+1]|</code> 并新增两个相邻差！",
        "<code>MIN_SORT_GAP</code> 只会随着元素增加而单调不增（甚至出现重复值后永远为 0）！用替罪羊树维护所有出现过的数，每次插入 k 前查一次 k 的前驱和后继更新全局最小差即可。",
    ],
    idea=[
        "维护每段的首尾元素 <code>head[i]</code>、<code>tail[i]</code>（初始均等于 <code>a[i]</code>），并用两个小根堆（<code>pq_add</code> 存所有加入过的相邻差，<code>pq_del</code> 存已被破坏的旧相邻差，堆顶相等时同步弹出）实现 O(log m) 可删堆查询 <code>MIN_GAP</code>。",
        "当执行 <code>INSERT i k</code> 时：若 <code>i &lt; n</code>，将旧相邻差 <code>|tail[i] - head[i + 1]|</code> 压入 <code>pq_del</code>，并将新相邻差 <code>|k - head[i + 1]|</code> 压入 <code>pq_add</code>；无论 i 是否等于 n，均将 <code>|tail[i] - k|</code> 压入 <code>pq_add</code>，最后更新 <code>tail[i] = k</code>。",
        "用替罪羊树维护全体数值集合（支持重复计数）并维护答案 <code>min_sort_gap</code>：插入 k 时，若 <code>min_sort_gap == 0</code> 直接跳过；否则用替罪羊树查 k 的排名 <code>rk</code>，若 k 已存在（<code>get_rank(k + 1) &gt; rk</code>）直接把 <code>min_sort_gap</code> 置 0；否则用第 <code>rk - 1</code> 小（前驱）与第 <code>rk</code> 小（后继）更新 <code>min_sort_gap</code>，再把 k 插入替罪羊树。",
        "时间复杂度均摊 O((n + m) log(n + m))，空间 O(n + m)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
const int INF = 0x3f3f3f3f;

int ls[MAXN], rs[MAXN], val[MAXN], cnt[MAXN];
int nodes[MAXN], alive[MAXN], sz[MAXN], flat[MAXN];
int root = 0, tot = 0, fcnt = 0;
int *bad_ptr = nullptr;

inline int new_node(int v) {
    ++tot;
    ls[tot] = rs[tot] = 0;
    val[tot] = v;
    cnt[tot] = nodes[tot] = alive[tot] = sz[tot] = 1;
    return tot;
}

inline void push_up(int u) {
    nodes[u] = nodes[ls[u]] + nodes[rs[u]] + 1;
    alive[u] = alive[ls[u]] + alive[rs[u]] + (cnt[u] > 0);
    sz[u] = sz[ls[u]] + sz[rs[u]] + cnt[u];
}

inline bool is_bad(int u) {
    if (nodes[u] < 5) return false;
    return max(nodes[ls[u]], nodes[rs[u]]) * 4 > nodes[u] * 3;
}

void flatten(int u) {
    if (!u) return;
    flatten(ls[u]);
    if (cnt[u] > 0) flat[fcnt++] = u;
    flatten(rs[u]);
}

int build(int l, int r) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = flat[mid];
    ls[u] = build(l, mid - 1);
    rs[u] = build(mid + 1, r);
    push_up(u);
    return u;
}

void rebuild(int &u) {
    fcnt = 0;
    flatten(u);
    u = build(0, fcnt - 1);
}

void insert_rec(int &u, int v) {
    if (!u) { u = new_node(v); return; }
    if (val[u] == v) ++cnt[u];
    else if (v < val[u]) insert_rec(ls[u], v);
    else insert_rec(rs[u], v);
    push_up(u);
    if (is_bad(u)) bad_ptr = &u;
}

int get_rank(long long v) {
    int u = root, res = 1;
    while (u) {
        if (v <= val[u]) u = ls[u];
        else { res += sz[ls[u]] + cnt[u]; u = rs[u]; }
    }
    return res;
}

int get_kth(int k) {
    int u = root;
    while (u) {
        int lsz = sz[ls[u]];
        if (k <= lsz) u = ls[u];
        else if (k <= lsz + cnt[u]) return val[u];
        else { k -= lsz + cnt[u]; u = rs[u]; }
    }
    return 0;
}

int min_sort_gap = INF;

void add_to_tree(int v) {
    if (min_sort_gap == 0) return;
    int rk = get_rank(v);
    int rk_next = get_rank((long long)v + 1);
    if (rk_next > rk) {
        min_sort_gap = 0;
        return;
    }
    if (rk > 1) min_sort_gap = min(min_sort_gap, v - get_kth(rk - 1));
    if (rk <= sz[root]) min_sort_gap = min(min_sort_gap, get_kth(rk) - v);
    bad_ptr = nullptr;
    insert_rec(root, v);
    if (bad_ptr) rebuild(*bad_ptr);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<int> head(n + 1), tail(n + 1);
    priority_queue<int, vector<int>, greater<int>> pq_add, pq_del;

    for (int i = 1; i <= n; ++i) {
        cin >> head[i];
        tail[i] = head[i];
        add_to_tree(head[i]);
        if (i > 1) pq_add.push(abs(head[i] - head[i - 1]));
    }

    string op;
    while (m--) {
        cin >> op;
        if (op == "INSERT") {
            int i, k;
            cin >> i >> k;
            if (i < n) {
                pq_del.push(abs(tail[i] - head[i + 1]));
                pq_add.push(abs(k - head[i + 1]));
            }
            pq_add.push(abs(tail[i] - k));
            tail[i] = k;
            add_to_tree(k);
        } else if (op == "MIN_GAP") {
            while (!pq_del.empty() && pq_add.top() == pq_del.top()) {
                pq_add.pop();
                pq_del.pop();
            }
            cout << pq_add.top() << '\n';
        } else if (op == "MIN_SORT_GAP") {
            cout << min_sort_gap << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("if (min_sort_gap == 0) return;", "一旦出现任意两个相等元素，全局最接近两数之差永久锁死为 0，之后完全不需要再插树，极大提速。"),
        ("if (i < n) { pq_del.push(...); pq_add.push(...); }", "追加到第 i 段末尾时，只有 i < n 才会拆散旧相邻对 (tail[i], head[i+1])；最后一段 i == n 只需新增 (tail[n], k)。"),
        ("while (!pq_del.empty() && pq_add.top() == pq_del.top())", "懒删除双堆技巧：常数极小，避免额外维护第二棵平衡树。"),
    ],
    pitfalls=[
        "忘记对第 n 段末尾做边界判断（误访问 head[n + 1] 越界）。",
        "查询 rk 之前忘了判断 rk > 1 和 rk <= sz[root]，在树为空或 v 是极值时调用 get_kth(0) 返回错误值 0。",
        "数值绝对值可达 5×10^8，两数之差可达 10^9，初始 min_sort_gap 若设成 1e9 可能会截断真实差值（应设为 0x3f3f3f3f 或 2e9）。",
    ],
)

LESSONS = [LESSON(
    106, "替罪羊树与经典平衡树家族对比",
    "掌握无旋拍扁重建的替罪羊树（Scapegoat Tree）与 α-权重平衡证明，并系统对比 AVL、红黑树、SBT、Treap、Splay 的结构特性与竞赛选型。",
    75, ["替罪羊树", "AVL", "红黑树", "SBT"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 替罪羊树", "Igal Galperin & Ronald Rivest, Scapegoat Trees (SODA 1993)", "陈启峰《Size Balanced Tree》"],
)]
