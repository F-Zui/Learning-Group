# -*- coding: utf-8 -*-
"""第 105 节 · Splay 伸展树与文艺平衡树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P("相比依赖随机优先级的 Treap，<b>Splay（伸展树）</b>不存随机值、高度或颜色，仅靠「双旋优先把访问节点转到根或指定祖先之下」即可保证严格均摊 O(log n)；同时天然维护父指针 <code>fa[]</code>，能从任意节点编号瞬间反查序列排名，也是动态树 LCT 的底层核心。"))
SEC.append(P("本节按主题串联三套高频落地：<b>序列 Splay（双哨兵文艺平衡树）</b>、<b>权值 Splay（±INF 哨兵统一删点与查询）</b>，以及<b>综合序列 Splay（批量插删、内存回收、双标记与最大子段和）</b>。"))
SEC.append(Q("Splay 不追求每一步都严格平衡，而是靠 zig-zig 同侧双旋在访问深链时把链长折半，用势能换来均摊 O(log n) 的全能序列操作。"))

# ==================================================================
# 主题一：Splay 伸展树与文艺平衡树
# ==================================================================
SEC.append(INTRO(
    "Splay 伸展树：维护父指针的均摊 O(log n) 平衡树",
    what=[P("自适应二叉搜索树：维护左右儿子 <code>ch[u][0/1]</code> 与父指针 <code>fa[u]</code>，不存任何平衡标记，每次访问节点 x 后调用 <code>splay(x, goal)</code> 将其旋转至 <code>goal</code> 的直接儿子位置（<code>goal = 0</code> 即转到根）。")],
    can=[L([
        "均摊 O(log n) 完成区间提取、翻转、插入、删除、赋值与聚合统计；",
        "支持由已知节点编号 <code>pos[id]</code> 直接 <code>splay</code> 上爬求当前排名；",
        "双哨兵套路 <code>splay(kth(l), 0); splay(kth(r + 2), root);</code> 把闭区间 <code>[l, r]</code> 完整隔离在 <code>ch[ch[root][1]][0]</code>。",
    ])],
    frame=[
        C("inline int get(int x) { return ch[fa[x]][1] == x; }\n"
          "void splay(int x, int goal = 0) {\n"
          "    while (fa[x] != goal) {\n"
          "        int y = fa[x], z = fa[y];\n"
          "        if (z != goal) rotate(get(x) == get(y) ? y : x); // 同侧先转父 y\n"
          "        rotate(x);\n"
          "    }\n"
          "    if (!goal) root = x;\n"
          "}", "6 行 Splay 伸展核心骨架"),
        T(["旋转类型", "条件", "执行序列", "对链长的压缩效果"], [
            ["zig（单旋）", "fa[x] == goal", "rotate(x)", "收尾一步，常数次势能变化"],
            ["zig-zig（同侧双旋）", "get(x) == get(y)", "rotate(y); rotate(x)", "核心压链操作，势能项严格消去"],
            ["zig-zag（异侧双旋）", "get(x) != get(y)", "rotate(x); rotate(x)", "把折线摊平为左右两棵更平衡子树"],
        ]),
        DIAG("array", cap="加双哨兵后：原序列 [1, 2, 3, 4, 5] 翻转区间 [1, 4] 前后的位置映射",
             cells=["哨兵L", "4", "3", "2", "1", "5", "哨兵R"],
             idx=True, hl=[1, 2, 3, 4], marks={0: "转到根(l)", 5: "转到右儿(r+2)"},
             note="原 [l, r]=[1, 4] 对应带哨兵下标 [2, 5]（1-based）；把第 1 个（哨兵L）转到根，第 6 个（值 5）转到根右儿，左子树恰好是 [1,2,3,4]，翻转后变为 [4,3,2,1]。"),
    ],
    cover="覆盖：6 行 Splay 骨架 / 三类旋转对照 / 双哨兵区间映射",
    think=[
        ("为什么在 Splay 里查完一个节点（如查找前驱、第 k 小或定位某个位置）后，也必须调用一次 splay(u, 0)？",
         "结论：不 splay 只读查找会直接破坏均摊复杂度保证，导致 TLE。理由：Splay 允许树在某一时刻暂时很深，但前提是每次耗费 O(d) 时间走到深度 d 的节点时，必须顺手把它伸展到根把深链压扁，这样高昂的访问开销才能由势能下降来买单；如果只查不转，同一条深度 O(n) 的链就能被反复查询 m 次而毫无改善。常见错路：查询操作直接返回结果却忘了 splay，结果在链状测试点超时。"),
    ],
))

SEC.append(DERIVE(
    "为什么 Splay 必须区分同侧双旋（zig-zig）与异侧双旋（zig-zag）",
    [P("问题：若每次访问 x 只做简单单旋（<code>while (fa[x] != goal) rotate(x)</code>），反复查长度为 n 的单链底端仍会退化为 O(n)。为何「同侧先转父 y」这一行差异就能保证均摊 O(log n)？")],
    [("第一步：同侧双旋的拓扑压链效应",
      [P("当 x、y、z 三点共斜线（<code>get(x) == get(y)</code>）时，先 <code>rotate(y)</code> 把父节点提到祖父上方，再 <code>rotate(x)</code> 把 x 提至最顶。对一条深度为 d 的单链连续执行同侧双旋，沿途节点会被成对折向两侧，整条链深瞬间压缩至约 d / 2。"),
       DIAG("btree", cap="同侧双旋（zig-zig，先转 y 再转 x）前后的局部形态",
            root={"t": "x(新根)", "kids": [
                {"t": "A", "e": "L"},
                {"t": "y(原父)", "e": "R", "kids": [
                    {"t": "B", "e": "L"},
                    {"t": "z(原祖)", "e": "R", "kids": [
                        {"t": "C", "e": "L"},
                        {"t": "D", "e": "R"},
                    ]},
                ]},
            ]},
            note="原形态是 z->y->x 左偏三点共线（A,B 挂 x 两侧，C 挂 y 右，D 挂 z 右）；先转 y 把 y 提到 z 上方，再转 x 提到最顶，长链上连续双旋会使深度近似减半。")],
      [P("验证：若跳过 <code>rotate(y)</code> 只连转 x，单链其余 n - 1 个节点只是整体下移一格，链长完全不缩短。")]),
     ("第二步：势能函数 Φ = Σ log₂ s(u) 的望远镜消去",
      [P("令 <code>r(u) = log₂ s(u)</code>，仅在同侧双旋时才能借助凹函数不等式推出单步均摊代价 <code>ΔΦ + 2 ≤ 3(r'(x) - r(x))</code>。将整条伸展路径相加，中间项裂项相消，总均摊代价严格 ≤ <code>3 log₂ n + 1 = O(log n)</code>。")],
      [P("验证：m 次任意伸展操作总耗时严格 O((n + m) log n)，不依赖任何随机假设。")])],
    [P("结论：「同侧先转父 y、异侧连转 x」是 Splay 势能引理成立的充要核心，绝不可简化为纯单旋。")],
    cover="覆盖：zig-zig 压链拓扑 / 势能均摊 O(log n)",
    think=[
        ("如果把 splay 里的 if (z != goal) rotate(get(x) == get(y) ? y : x); 删掉，只留 while (fa[x] != goal) rotate(x);，能构造出什么卡掉它的数据？",
         "结论：很容易构造出 O(n^2) 的卡常/超时数据。理由：按 1, 2, ..., n 依次插入后，整棵树变成一条深度为 n 的左链；如果每次反复查询当前最深的叶子并只做单旋，单旋只会把该节点提上去而把原链其余 n-1 个节点整体下推一层，树高始终维持在 n 附近，m 次查询耗时 Θ(nm)。常见错路：以为只要转到根就能平衡，忽略了同侧双旋才是势能定理成立的必要条件。"),
    ],
))

SEC.append(WALK(
    "Splay 实现文艺平衡树：双哨兵提取任意区间 [l, r] 并翻转",
    [P('例题 · 【模板】文艺平衡树 · <a href="https://www.luogu.com.cn/problem/P3391" target="_blank" rel="noopener">洛谷 P3391</a> <span class="badge diff">提高+</span> —— 初始排列 1..n（n, m ≤ 10<sup>5</sup>），执行 m 次区间 [l, r] 翻转后输出最终序列。'),
     C("输入：\n5 3\n1 3\n1 3\n1 4\n\n输出：\n4 3 2 1 5", "样例")],
    [("① 双哨兵设计与 O(n) 分治建树",
      [P("在序列两端放入下标 1 与 n + 2 的哨兵（原第 i 位对应树中第 i + 1 位），用中点分治 <code>build(1, n + 2, 0)</code> 一次性建成严格平衡树。"),
       C("int build(int l, int r, int f) {\n"
         "    if (l > r) return 0;\n"
         "    int mid = (l + r) >> 1, u = ++tot;\n"
         "    fa[u] = f; val[u] = a[mid];\n"
         "    ch[u][0] = build(l, mid - 1, u);\n"
         "    ch[u][1] = build(mid + 1, r, u);\n"
         "    push_up(u); return u;\n"
         "}", "O(n) 分治建树")],
      [P("左右哨兵消除了 l = 1 或 r = n 时的边界特判，分治建树比逐点插入更快且初始树高严格 ⌈log₂ n⌉。")]),
     ("② rotate 6 条边重连与区间提取流程",
      [P("<code>rotate(x)</code> 改接 6 条指针时，对内侧儿子 <code>ch[x][k ^ 1]</code> 务必判非空再改 <code>fa[]</code>；每次操作由 <code>kth</code> 沿途 <code>push_down</code> 定位后伸展提取 <code>ch[y][0]</code>。"),
       C("void rotate(int x) {\n"
         "    int y = fa[x], z = fa[y], k = get(x);\n"
         "    if (z) ch[z][get(y)] = x;\n"
         "    ch[y][k] = ch[x][k ^ 1];\n"
         "    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;\n"
         "    ch[x][k ^ 1] = y; fa[y] = x; fa[x] = z;\n"
         "    push_up(y); push_up(x);\n"
         "}", "Splay 旋转（必须判空再改 fa）"),
       DIAG("flow", cap="Splay 提取区间 [l, r] 并翻转的执行流程", items=[
           "读入操作区间 [l, r]（1-based，哨兵在位置 1 与 n+2）",
           {"c": "int x = kth(l), y = kth(r + 2);", "t": "沿途 push_down 找到原第 l-1 与 r+1 位置的节点"},
           {"c": "splay(x, 0); splay(y, x);", "t": "把 x 旋到根，把 y 旋到 x 的右儿子"},
           {"c": "rev[ch[y][0]] ^= 1;", "t": "此时 ch[y][0] 恰好是区间 [l, r]，直接打翻转标记"},
       ])],
      [P("不判空直接写 <code>fa[0] = y</code> 会污染空节点 0 的父指针，引发后续 <code>while (fa[x] != 0)</code> 死循环。")]),
     ("③ 完整程序",
      [P("中序遍历跳过值为 0 与 n + 1 的两哨兵即可输出答案，稳定通过洛谷 P3391："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

int ch[MAXN][2], fa[MAXN], val[MAXN], sz[MAXN];
bool rev[MAXN];
int a[MAXN], root = 0, tot = 0, n, m;

inline int get(int x) { return ch[fa[x]][1] == x; }

inline void push_up(int u) {
    sz[u] = sz[ch[u][0]] + sz[ch[u][1]] + 1;
}

inline void push_down(int u) {
    if (rev[u]) {
        swap(ch[u][0], ch[u][1]);
        if (ch[u][0]) rev[ch[u][0]] ^= 1;
        if (ch[u][1]) rev[ch[u][1]] ^= 1;
        rev[u] = false;
    }
}

void rotate(int x) {
    int y = fa[x], z = fa[y], k = get(x);
    if (z) ch[z][get(y)] = x;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    fa[x] = z;
    push_up(y);
    push_up(x);
}

void splay(int x, int goal = 0) {
    while (fa[x] != goal) {
        int y = fa[x], z = fa[y];
        if (z != goal) rotate(get(x) == get(y) ? y : x);
        rotate(x);
    }
    if (!goal) root = x;
}

int build(int l, int r, int f) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = ++tot;
    fa[u] = f;
    val[u] = a[mid];
    ch[u][0] = build(l, mid - 1, u);
    ch[u][1] = build(mid + 1, r, u);
    push_up(u);
    return u;
}

int kth(int k) {
    int u = root;
    while (true) {
        push_down(u);
        int lsz = sz[ch[u][0]];
        if (k <= lsz) u = ch[u][0];
        else if (k == lsz + 1) return u;
        else { k -= lsz + 1; u = ch[u][1]; }
    }
}

void dfs(int u, vector<int> &out) {
    if (!u) return;
    push_down(u);
    dfs(ch[u][0], out);
    if (val[u] >= 1 && val[u] <= n) out.push_back(val[u]);
    dfs(ch[u][1], out);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i <= n + 2; ++i) a[i] = i - 1;
    root = build(1, n + 2, 0);
    while (m--) {
        int l, r;
        cin >> l >> r;
        int x = kth(l), y = kth(r + 2);
        splay(x, 0);
        splay(y, x);
        rev[ch[y][0]] ^= 1;
    }
    vector<int> ans;
    ans.reserve(n);
    dfs(root, ans);
    for (int i = 0; i < n; ++i) {
        if (i) cout << ' ';
        cout << ans[i];
    }
    cout << '\n';
    return 0;
}''', "洛谷 P3391 · Splay 文艺平衡树完整代码")],
      [P("<code>kth(l)</code> 与 <code>kth(r + 2)</code> 已清干净两条根到点路径上的标记，<code>splay</code> 只重排路径节点不会引入脏标记；总时间均摊 O((n + m) log n)。")])],
    [P("竞赛用法：<code>splay(kth(l), 0); splay(kth(r + 2), root);</code> 是序列 Splay 的万金油入口，可直接扩展到区间加、区间赋值、批量插删与哈希维护。")],
    cover="覆盖：洛谷 P3391 / Splay 双哨兵与区间提取",
    tags=["模型：序列 Splay", "均摊 O((n+m) log n)", "坑：空节点 fa[0] 被污染"],
    think=[
        ("在 Splay 文艺平衡树中，执行完 rev[ch[y][0]] ^= 1 后，需要调用 push_up(y) 和 push_up(x) 吗？如果是区间加或区间赋值呢？",
         "结论：纯区间翻转不需要再 push_up，但只要维护了区间和、前后缀最大子段和或区间最值，打完标记修改完子树信息后必须依次 push_up(y) 再 push_up(x)。理由：翻转只交换左右顺序而不改变子树大小 sz，所以仅维护 sz 时父节点信息不变；但如果是区间赋值或翻转改变了 lmax/rmax，ch[y][0] 的聚合值变了，若不立刻 push_up(y) 和 push_up(x)，根节点和 y 就会缓存旧的区间统计值。常见错路：把文艺平衡树的模板直接搬去维护区间和，忘了在打标记后 push_up(y) 和 push_up(x)。"),
    ],
))

# ==================================================================
# 主题二：权值 Splay（±INF 哨兵）
# ==================================================================
SEC.append(INTRO(
    "权值 Splay：±INF 双哨兵消除删除与边界特判",
    what=[P("以节点权值 <code>val</code> 满足 BST 序并附带重复计数 <code>cnt[u]</code> 的 Splay；初始化时预先插入 <code>-INF</code> 与 <code>+INF</code> 两个极值哨兵节点。")],
    can=[L([
        "确保任意合法查询值的前驱与后继必然存在，彻底消除空树与极值边界讨论；",
        "将删点统一为「前驱转根、后继转右儿、直接摘除 <code>ch[nxt][0]</code>」的无分支写法；",
        "均摊 O(log n) 支持 6 种普通平衡树动态操作。",
    ])],
    frame=[
        T(["核心接口", "实现要点与哨兵偏移"], [
            ["find_val(v)", "沿 BST 走到最接近 v 的节点并 splay 到根"],
            ["neighbor(v, d)", "d=0 前驱 / d=1 后继；沿反方向走到底后务必 splay(u, 0)"],
            ["erase_val(v)", "splay(pre, 0); splay(nxt, pre); 删或减 cnt[ch[nxt][0]]"],
            ["get_rank(v)", "前驱 pre 转根后返回 sz[ch[pre][0]] + cnt[pre]（哨兵与 +1 抵消）"],
            ["get_kth(k)", "外部传参 k + 1 跳过左哨兵 -INF，命中后 splay(u, 0)"],
        ]),
    ],
    cover="覆盖：权值 Splay 接口表 / ±INF 哨兵偏移规则",
))

SEC.append(WALK(
    "用法 · 权值 Splay：用哨兵 ±INF 统一普通平衡树的前驱、后继与删点",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3369" target="_blank" rel="noopener">洛谷 P3369 【模板】普通平衡树</a> <span class="badge diff">提高+</span> —— 以权值 Splay（带 <code>cnt</code> 与 ±INF 哨兵）支持 n ≤ 10<sup>5</sup> 次插删、排名、第 k 小与前驱后继。'),
     C("输入：\n10\n1 106465\n4 1\n1 317721\n1 460929\n1 644985\n1 84185\n1 89851\n6 81968\n1 492737\n5 493598\n\n输出：\n106465\n84185\n492737", "样例")],
    [("① find_val 与前驱/后继查询 neighbor",
      [P("先 <code>find_val(v)</code> 把最接近 v 的节点转到根；若根已满足严格小于/大于 v 则直接返回，否则从对应子树一路往反方向走到底并 <code>splay(u, 0)</code>。"),
       C("void find_val(int v) {\n"
         "    int u = root;\n"
         "    while (ch[u][v > val[u]] && val[u] != v) u = ch[u][v > val[u]];\n"
         "    splay(u, 0);\n"
         "}\n"
         "int neighbor(int v, int d) { // d=0 前驱, d=1 后继\n"
         "    find_val(v);\n"
         "    if ((val[root] < v && d == 0) || (val[root] > v && d == 1)) return root;\n"
         "    int u = ch[root][d];\n"
         "    while (ch[u][d ^ 1]) u = ch[u][d ^ 1];\n"
         "    splay(u, 0);\n"
         "    return u;\n"
         "}", "权值定位与前驱后继")],
      [P("<code>while (ch[u][d ^ 1])</code> 可能走过深链，终点补一次 <code>splay(u, 0)</code> 才能保证均摊 O(log n)。")]),
     ("② 前驱转根、后继转右儿极简删点",
      [P("定位前驱 <code>pre</code> 与后继 <code>nxt</code> 后执行 <code>splay(pre, 0); splay(nxt, pre);</code>，此时 <code>ch[nxt][0]</code> 唯一对应值为 v 的节点，减 <code>cnt</code> 或置 0 即可。"),
       C("void erase_val(int v) {\n"
         "    int pre = neighbor(v, 0), nxt = neighbor(v, 1);\n"
         "    splay(pre, 0); splay(nxt, pre);\n"
         "    int del = ch[nxt][0];\n"
         "    if (cnt[del] > 1) { --cnt[del]; splay(del, 0); }\n"
         "    else { ch[nxt][0] = 0; push_up(nxt); push_up(pre); }\n"
         "}", "无分类讨论的 Splay 删除")],
      [P("预先插入 <code>±INF</code> 后，任意合法值 v 的前驱和后继必然存在，删点压缩到 8 行。")]),
     ("③ 完整程序",
      [P("可直接提交洛谷 P3369 的权值 Splay 完整 C++17 代码："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int INF = 0x3f3f3f3f;

int ch[MAXN][2], fa[MAXN], val[MAXN], cnt[MAXN], sz[MAXN];
int root = 0, tot = 0;

inline int get(int x) { return ch[fa[x]][1] == x; }

inline void push_up(int u) {
    sz[u] = sz[ch[u][0]] + sz[ch[u][1]] + cnt[u];
}

void rotate(int x) {
    int y = fa[x], z = fa[y], k = get(x);
    if (z) ch[z][get(y)] = x;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    fa[x] = z;
    push_up(y);
    push_up(x);
}

void splay(int x, int goal = 0) {
    while (fa[x] != goal) {
        int y = fa[x], z = fa[y];
        if (z != goal) rotate(get(x) == get(y) ? y : x);
        rotate(x);
    }
    if (!goal) root = x;
}

void insert_val(int v) {
    int u = root, f = 0;
    while (u && val[u] != v) {
        f = u;
        u = ch[u][v > val[u]];
    }
    if (u) {
        ++cnt[u];
    } else {
        u = ++tot;
        if (f) ch[f][v > val[f]] = u;
        fa[u] = f;
        val[u] = v;
        cnt[u] = sz[u] = 1;
    }
    splay(u, 0);
}

void find_val(int v) {
    int u = root;
    while (ch[u][v > val[u]] && val[u] != v) u = ch[u][v > val[u]];
    splay(u, 0);
}

int neighbor(int v, int d) {
    find_val(v);
    if ((val[root] < v && d == 0) || (val[root] > v && d == 1)) return root;
    int u = ch[root][d];
    while (ch[u][d ^ 1]) u = ch[u][d ^ 1];
    splay(u, 0);
    return u;
}

void erase_val(int v) {
    int pre = neighbor(v, 0);
    int nxt = neighbor(v, 1);
    splay(pre, 0);
    splay(nxt, pre);
    int del = ch[nxt][0];
    if (cnt[del] > 1) {
        --cnt[del];
        splay(del, 0);
    } else {
        ch[nxt][0] = 0;
        push_up(nxt);
        push_up(pre);
    }
}

int get_rank(int v) {
    int pre = neighbor(v, 0);
    splay(pre, 0);
    // 左子树全小于 pre，加上 pre 自身（含左哨兵 -INF），正好减去左哨兵的 1
    return sz[ch[pre][0]] + cnt[pre];
}

int get_kth(int k) {
    int u = root;
    while (true) {
        int lsz = sz[ch[u][0]];
        if (k <= lsz) u = ch[u][0];
        else if (k <= lsz + cnt[u]) { splay(u, 0); return val[u]; }
        else { k -= lsz + cnt[u]; u = ch[u][1]; }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    insert_val(-INF);
    insert_val(INF);
    int n;
    cin >> n;
    while (n--) {
        int opt, x;
        cin >> opt >> x;
        if (opt == 1) insert_val(x);
        else if (opt == 2) erase_val(x);
        else if (opt == 3) cout << get_rank(x) << '\n';
        else if (opt == 4) cout << get_kth(x + 1) << '\n';
        else if (opt == 5) cout << val[neighbor(x, 0)] << '\n';
        else if (opt == 6) cout << val[neighbor(x, 1)] << '\n';
    }
    return 0;
}''', "洛谷 P3369 · 权值 Splay 完整代码")],
      [P("通过前驱 <code>pre</code> 计算排名即使 x 不在树中也完全正确；第 k 小务必传入 <code>k + 1</code> 跳过左哨兵 <code>-INF</code>。")])],
    [P("竞赛用法：哨兵法让权值 Splay 删点零分类讨论，适合需要同时维护父指针或将权值与启发式合并结合的场景。")],
    cover="覆盖：权值 Splay 与 ±INF 哨兵 / 洛谷 P3369",
    tags=["模型：权值 Splay", "均摊 O(n log n)", "坑：忘跳左哨兵 k+1"],
    think=[
        ("权值 Splay 在 get_rank(x) 时，如果不走 neighbor(x, 0)，而是先 find_val(x) 再返回 sz[ch[root][0]]，会在什么情况下出错？",
         "结论：当 x 不在平衡树中时，直接 find_val(x) 返回 sz[ch[root][0]] 可能多算或少算 1。理由：若 x 不在树中，find_val(x) 最终停在离 x 最近的叶子节点 u，u 的权值可能小于 x（此时 u 本身也应该算进比 x 小的集合），也可能大于 x（此时不算）。常见错路：只考虑 x 一定在树中的情况，一遇到允许查询不存在元素排名的题目（如 P6136）立刻 WA。"),
    ],
))

# ==================================================================
# 主题三：Splay 综合序列维护（批量插删 + 内存回收 + 多标记）
# ==================================================================
SEC.append(INTRO(
    "序列 Splay 进阶：垃圾回收池、双标记交互与最大子段和",
    what=[P("在双哨兵序列 Splay 上扩展区间四元组（<code>sum / lmax / rmax / tmax</code>）、双懒标记（赋值 <code>has_same</code> 优先于翻转 <code>rev</code>）以及废弃节点回收栈 <code>rubbish[]</code>。")],
    can=[L([
        "在 5×10<sup>5</sup> 静态节点池内扛住累计 4×10<sup>6</sup> 次批量插删（删子树时递归回收编号）；",
        "均摊 O(log n) 支持区间批量插入/删除、统一赋值、翻转、求和与全局非空最大子段和；",
        "批量插入 <code>cnt</code> 个数先 <code>build</code> 成小树再一次性挂载，单次仅 O(cnt + log n)。",
    ])],
    frame=[
        T(["操作与标记规则", "精确写法与避坑要点"], [
            ["INSERT pos cnt", "提取 kth(pos + 1) 与 kth(pos + 2)，将 build(1, cnt, y) 挂入 ch[y][0]"],
            ["区间 [pos, pos+cnt-1]", "提取 kth(pos) 与 kth(pos + cnt + 1)（含左哨兵偏移），目标即 ch[y][0]"],
            ["赋值 vs 翻转", "apply_same 直接清 rev = false；apply_rev 互换 ch[0/1] 与 lmax/rmax"],
            ["非空最大子段和", "tmax[0] = -INF 且两哨兵 val = -INF，防全负数序列误选空节点或哨兵"],
        ]),
    ],
    cover="覆盖：双哨兵坐标表 / 内存回收 / 双标记优先级",
))

SEC.append(WALK(
    "用法 · Splay 综合序列维护：批量插删、内存回收、赋值翻转与最大子段和",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2042" target="_blank" rel="noopener">洛谷 P2042 [NOI2005] 维护数列</a> <span class="badge diff">省选/NOI-</span> —— 任意时刻 ≤ 5×10<sup>5</sup> 个数（累计插入 ≤ 4×10<sup>6</sup>），支持批量插入、删除、区间赋值、区间翻转、区间求和与全局非空最大子段和。'),
     C("输入：\n9 8\n2 -6 3 5 1 -5 -3 6 3\nGET-SUM 5 4\nMAX-SUM\nINSERT 8 3 -5 7 2\nDELETE 12 1\nMAKE-SAME 3 3 2\nREVERSE 3 6\nGET-SUM 5 4\nMAX-SUM\n\n输出：\n-1\n10\n1\n10", "样例")],
    [("① 区间四元组 push_up 与 0 号空节点初始化",
      [P("<code>lmax/rmax</code> 允许取 0（可空），<code>tmax</code> 必须非空；程序开局置 <code>tmax[0] = -INF</code> 且两端哨兵 <code>val = -INF</code>，确保全负数序列不误选 0 或哨兵。"),
       C("void push_up(int u) {\n"
         "    int l = ch[u][0], r = ch[u][1];\n"
         "    sz[u] = sz[l] + sz[r] + 1;\n"
         "    sum[u] = sum[l] + sum[r] + val[u];\n"
         "    lmax[u] = max(lmax[l], sum[l] + val[u] + lmax[r]);\n"
         "    rmax[u] = max(rmax[r], sum[r] + val[u] + rmax[l]);\n"
         "    tmax[u] = max({tmax[l], tmax[r], rmax[l] + val[u] + lmax[r]});\n"
         "}", "最大子段和上推（push_up）")],
      [P("跨越根 u 的子段 <code>rmax[l] + val[u] + lmax[r]</code> 已强行包含 <code>val[u]</code>，故左右缀允许为空（取 0），而整段 <code>tmax</code> 严格非空。")]),
     ("② 赋值优先于翻转的双标记与回收栈",
      [P("统一赋值为 c 后整段相同，<code>apply_same</code> 直接清除 <code>rev</code>（负数时 <code>tmax = c</code>）；<code>apply_rev</code> 同步互换左右儿子与 <code>lmax/rmax</code>；删除子树时递归压入 <code>rubbish</code> 复用。"),
       C("void apply_same(int u, int c) {\n"
         "    if (!u) return;\n"
         "    val[u] = same_v[u] = c; has_same[u] = true; rev[u] = false;\n"
         "    sum[u] = c * sz[u]; lmax[u] = rmax[u] = max(0, sum[u]);\n"
         "    tmax[u] = (c >= 0 ? sum[u] : c);\n"
         "}\n"
         "void apply_rev(int u) {\n"
         "    if (!u || has_same[u]) return;\n"
         "    swap(ch[u][0], ch[u][1]); swap(lmax[u], rmax[u]); rev[u] ^= 1;\n"
         "}\n"
         "void recycle(int u) {\n"
         "    if (!u) return;\n"
         "    recycle(ch[u][0]); recycle(ch[u][1]); rubbish[++rtop] = u;\n"
         "}", "双标记与子树节点回收")],
      [P("全负数 c 的非空最大子段只能选单个元素 c，故 <code>tmax[u] = (c &gt;= 0 ? sum[u] : c)</code>。")]),
     ("③ 完整程序",
      [P("完整通过洛谷 P2042 的 C++17 代码（每次修改 <code>ch[y][0]</code> 后务必 <code>push_up(y); push_up(x);</code>）："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
const int INF = 1000000000;

int ch[MAXN][2], fa[MAXN], val[MAXN], sz[MAXN];
int sum[MAXN], lmax[MAXN], rmax[MAXN], tmax[MAXN], same_v[MAXN];
bool rev[MAXN], has_same[MAXN];
int rubbish[MAXN], rtop = 0, ncnt = 0, root = 0;
int buf[MAXN];

inline int new_node(int v) {
    int u = rtop ? rubbish[rtop--] : ++ncnt;
    ch[u][0] = ch[u][1] = fa[u] = 0;
    val[u] = sum[u] = tmax[u] = v;
    lmax[u] = rmax[u] = max(0, v);
    sz[u] = 1;
    rev[u] = has_same[u] = false;
    same_v[u] = 0;
    return u;
}

inline int get(int x) { return ch[fa[x]][1] == x; }

inline void push_up(int u) {
    int l = ch[u][0], r = ch[u][1];
    sz[u] = sz[l] + sz[r] + 1;
    sum[u] = sum[l] + sum[r] + val[u];
    lmax[u] = max(lmax[l], sum[l] + val[u] + lmax[r]);
    rmax[u] = max(rmax[r], sum[r] + val[u] + rmax[l]);
    tmax[u] = max({tmax[l], tmax[r], rmax[l] + val[u] + lmax[r]});
}

inline void apply_same(int u, int c) {
    if (!u) return;
    val[u] = same_v[u] = c;
    has_same[u] = true;
    rev[u] = false;
    sum[u] = c * sz[u];
    lmax[u] = rmax[u] = max(0, sum[u]);
    tmax[u] = (c >= 0 ? sum[u] : c);
}

inline void apply_rev(int u) {
    if (!u || has_same[u]) return;
    swap(ch[u][0], ch[u][1]);
    swap(lmax[u], rmax[u]);
    rev[u] ^= 1;
}

inline void push_down(int u) {
    if (has_same[u]) {
        apply_same(ch[u][0], same_v[u]);
        apply_same(ch[u][1], same_v[u]);
        has_same[u] = false;
    }
    if (rev[u]) {
        apply_rev(ch[u][0]);
        apply_rev(ch[u][1]);
        rev[u] = false;
    }
}

void rotate(int x) {
    int y = fa[x], z = fa[y], k = get(x);
    if (z) ch[z][get(y)] = x;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    fa[x] = z;
    push_up(y);
    push_up(x);
}

void splay(int x, int goal = 0) {
    while (fa[x] != goal) {
        int y = fa[x], z = fa[y];
        if (z != goal) rotate(get(x) == get(y) ? y : x);
        rotate(x);
    }
    if (!goal) root = x;
}

int kth(int k) {
    int u = root;
    while (true) {
        push_down(u);
        int lsz = sz[ch[u][0]];
        if (k <= lsz) u = ch[u][0];
        else if (k == lsz + 1) return u;
        else { k -= lsz + 1; u = ch[u][1]; }
    }
}

int build(int l, int r, int f) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = new_node(buf[mid]);
    fa[u] = f;
    ch[u][0] = build(l, mid - 1, u);
    ch[u][1] = build(mid + 1, r, u);
    push_up(u);
    return u;
}

void recycle(int u) {
    if (!u) return;
    recycle(ch[u][0]);
    recycle(ch[u][1]);
    rubbish[++rtop] = u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    tmax[0] = -INF;
    int n, m;
    cin >> n >> m;
    buf[1] = -INF;
    for (int i = 1; i <= n; ++i) cin >> buf[i + 1];
    buf[n + 2] = -INF;
    root = build(1, n + 2, 0);

    string op;
    while (m--) {
        cin >> op;
        if (op == "INSERT") {
            int pos, cnt;
            cin >> pos >> cnt;
            for (int i = 1; i <= cnt; ++i) cin >> buf[i];
            int x = kth(pos + 1), y = kth(pos + 2);
            splay(x, 0);
            splay(y, x);
            ch[y][0] = build(1, cnt, y);
            push_up(y);
            push_up(x);
        } else if (op == "DELETE") {
            int pos, cnt;
            cin >> pos >> cnt;
            int x = kth(pos), y = kth(pos + cnt + 1);
            splay(x, 0);
            splay(y, x);
            recycle(ch[y][0]);
            ch[y][0] = 0;
            push_up(y);
            push_up(x);
        } else if (op == "MAKE-SAME") {
            int pos, cnt, c;
            cin >> pos >> cnt >> c;
            int x = kth(pos), y = kth(pos + cnt + 1);
            splay(x, 0);
            splay(y, x);
            apply_same(ch[y][0], c);
            push_up(y);
            push_up(x);
        } else if (op == "REVERSE") {
            int pos, cnt;
            cin >> pos >> cnt;
            int x = kth(pos), y = kth(pos + cnt + 1);
            splay(x, 0);
            splay(y, x);
            apply_rev(ch[y][0]);
            push_up(y);
            push_up(x);
        } else if (op == "GET-SUM") {
            int pos, cnt;
            cin >> pos >> cnt;
            int x = kth(pos), y = kth(pos + cnt + 1);
            splay(x, 0);
            splay(y, x);
            cout << sum[ch[y][0]] << '\n';
        } else if (op == "MAX-SUM") {
            cout << tmax[root] << '\n';
        }
    }
    return 0;
}''', "洛谷 P2042 · Splay 维护数列完整代码")],
      [P("因两哨兵值为 <code>-INF = -10^9</code> 且合法元素满足 |a_i| ≤ 1000，直接读 <code>tmax[root]</code> 绝不会选入哨兵。")])],
    [P("竞赛用法：这道题集中检验双哨兵偏移、批量 <code>build</code>、回收栈、赋值/翻转优先级与 <code>push_up(y); push_up(x);</code>，是序列平衡树的终极练手模板。")],
    cover="覆盖：Splay 批量插删与多标记维护 / 洛谷 P2042",
    tags=["模型：序列 Splay 综合", "均摊 O((n+m) log n)", "坑：哨兵与内存回收"],
    think=[
        ("在维护数列里，如果把哨兵节点的 val 设为 0 而不是 -INF，MAX-SUM 会出现什么致命错误？",
         "结论：当整个合法序列全是负数时，MAX-SUM 会错误地选中哨兵节点从而输出 0。理由：哨兵节点也是树中真实存在的节点，push_up 会把哨兵的 val 纳入 tmax[root] 的候选；题目要求最大子段和必须是非空子段，全负数序列的正确答案应是最大负数。常见错路：习惯性把哨兵 val 置 0，在全负数的边界测试点 WA；另一种等价防错法是查 MAX-SUM 前先 splay(kth(1), 0) 与 splay(kth(sz[root]), root) 再读 tmax[ch[y][0]]。"),
    ],
))

# 对比图
SEC.append(DIAG("compare", cap="Splay 同侧双旋（zig-zig）vs 纯单旋（move-to-root）",
                left=("纯单旋（while (fa[x]) rotate(x)）", [
                    "把目标点一步步提上根，但长链整体下移一层",
                    "访问单链底端后树高几乎不缩短",
                    "反复查深叶可构造出 Θ(nm) 卡超时数据",
                ]),
                right=("Splay 双旋（同侧先转父 y，异侧转 x）", [
                    "每两步把链上相邻节点成对折向两侧",
                    "单次访问把深度 d 的单链压缩到约 d / 2",
                    "由 Access Lemma 保证严格均摊 O(log n)",
                ])))

# 易错与动手复现
SEC.append(WARN("写 Splay 最容易犯的 4 个错", [
    "<b>错 1：<code>rotate</code> 里忘记对 <code>ch[x][k ^ 1]</code> 判空就改 <code>fa[]</code>。</b> 一旦写坏 <code>fa[0]</code>，后续循环 <code>while (fa[x] != 0)</code> 立刻死循环或越界。",
    "<b>错 2：把同侧双旋写反或漏掉。</b> 必须是 <code>get(x) == get(y) ? y : x</code>，先转父节点再转自己；若只写单旋会在链状数据下被卡成 O(n^2)。",
    "<b>错 3：修改 <code>ch[y][0]</code> 后漏掉 <code>push_up(y); push_up(x);</code>。</b> 只要进行了插入、删除、赋值或翻转（且维护了非对称信息如 <code>lmax</code> / <code>rmax</code> / <code>hash</code>），都必须自下而上依次更新 y 和 x。",
    "<b>错 4：从任意给定节点 <code>pos[id]</code> 直接 <code>splay</code> 时忘了先自顶向下 <code>push_down</code>。</b> 带有翻转等懒标记的树若不是从根 <code>kth</code> 走下来，必须先把 u 到根的路径压栈并自顶向下依次 <code>push_down</code>，才能开始 <code>splay</code>。",
]))

SEC.append(REPRO(
    "关闭参考代码，手写 Splay 的 <code>rotate</code> 与 <code>splay</code> 并在纸上画出 <code>k = 0</code> 和 <code>k = 1</code> 两种方向的 6 条边变化，确认零笔误。",
    "用小数据（n = 8, m = 20）把 P2042 的 Splay 代码与 O(nm) 的 <code>vector</code> 暴力模拟对拍 2000 组，重点覆盖全负数、<code>cnt = 0</code> 与连续赋值后翻转。",
))

# 数学补给
M = MATH("Splay 势能分析（Access Lemma）核心思路", [
    P("定义每个节点 u 的子树大小为 s(u)，秩（rank）为 r(u) = log_2 s(u)，整棵树的势能函数为 Φ = Σ_{u} r(u)。任意时刻，因为 1 ≤ s(u) ≤ n，有 0 ≤ Φ ≤ n log_2 n。"),
    P("Sleator-Tarjan 伸展引理（Access Lemma）证明了每一次局部旋转步骤的均摊代价（实际旋转次数 + 势能变化 ΔΦ）均满足上界：zig 步至多 1 + 3(r'(x) - r(x))；zig-zig 与 zig-zag 步至多 3(r'(x) - r(x))。其中 zig-zig 的关键一步利用了凹函数不等式 log_2 a + log_2 b ≤ 2 log_2((a + b) / 2) = 2 log_2(a + b) - 2，多出来的常数 -2 恰好抵消了两次旋转的实际耗时！"),
    P("把整次 <code>splay(x, 0)</code> 沿途所有步骤相加，中间项 <code>r'(x) - r(x)</code> 裂项相消，总均摊代价 ≤ 3(r(root) - r(x)) + 1 ≤ 3 log_2 n + 1 = O(log n)。因此任意连续 m 次操作的总时间严格为 O((n + m) log n)。"),
])

# 自测清单
CHECK = [
    "能徒手画出 rotate(x) 的 6 条指针重连，并准确说明为何必须对 ch[x][k^1] 判空。",
    "能解释为何同侧双旋（先转父）能把单链深度压半，以及只查不 splay 为何会退化。",
    "能熟练用双哨兵把任意区间 [l, r] 提取到 ch[ch[root][1]][0]，完成翻转、插入、删除与最大子段和。",
]

# 挑战题 1：P2596 [ZJOI2006] 书架
CH1 = CH(
    "[ZJOI2006] 书架", "P2596", "提高+", "https://www.luogu.com.cn/problem/P2596",
    [P("书架上自顶向下叠着 n ≤ 80000 本编号为 1..n 的书，支持 m ≤ 80000 次操作：<code>Top S</code> 把编号 S 的书放到最顶；<code>Bottom S</code> 放到最底；<code>Insert S T</code>（T ∈ {-1, 0, 1}）把编号 S 的书向上/不动/向下移动一位；<code>Ask S</code> 查询 S 上面有多少本书；<code>Query S</code> 查询从上往下第 S 本书的编号。")],
    sample="输入：\n10 10\n1 3 2 7 5 8 10 4 9 6\nQuery 3\nTop 5\nAsk 6\nBottom 3\nAsk 3\nTop 6\nInsert 4 -1\nQuery 5\nQuery 2\nAsk 2\n\n输出：\n2\n9\n9\n7\n5\n3",
    hint=[
        "这是 Splay 父指针 <code>fa[]</code> 发挥威力的代表作：用数组 <code>pos[id]</code> 直接记录编号为 <code>id</code> 的书在 Splay 中的节点编号。",
        "查 <code>Ask S</code> 只需 <code>splay(pos[S], 0)</code>，左子树大小（减去左哨兵 1）就是答案！而把一本书挪到新位置，就是先按排名把这本书从原处摘下来，再插回目标位置。",
    ],
    idea=[
        "建立带左右两哨兵的序列 Splay，并维护 <code>pos[id]</code> 记录书号 <code>id</code> 对应的树节点下标（书的编号与节点下标绑定后，旋转永远不会改变 <code>pos[id]</code>）。",
        "查询一本书当前排名：<code>splay(pos[S], 0)</code>，其在原序列中的 1-based 排名为 <code>rk = sz[ch[root][0]]</code>（因为最左侧有 1 个哨兵），故上面有 <code>rk - 1</code> 本书。",
        "<code>Top S</code> / <code>Bottom S</code>：先通过 <code>splay(pos[S], 0)</code> 算出排名 <code>rk</code>；用 <code>splay(kth(rk), 0); splay(kth(rk + 2), root);</code> 把书 S 对应的单节点摘下来，再插到位置 1 之后（最顶）或位置 n 之后（最底）。",
        "<code>Insert S T</code>（T = ±1）：找到当前排名 <code>rk</code>，只需将第 <code>rk</code> 本书与第 <code>rk + T</code> 本书的 <code>val</code> 互换并同步交换 <code>pos[]</code> 映射即可，连树结构都不用改！",
        "时间复杂度均摊 O((n + m) log n)，空间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 80005;

int ch[MAXN][2], fa[MAXN], val[MAXN], sz[MAXN], pos[MAXN];
int a[MAXN], root = 0, tot = 0, n, m;

inline int get(int x) { return ch[fa[x]][1] == x; }

inline void push_up(int u) {
    sz[u] = sz[ch[u][0]] + sz[ch[u][1]] + 1;
}

void rotate(int x) {
    int y = fa[x], z = fa[y], k = get(x);
    if (z) ch[z][get(y)] = x;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    fa[x] = z;
    push_up(y);
    push_up(x);
}

void splay(int x, int goal = 0) {
    while (fa[x] != goal) {
        int y = fa[x], z = fa[y];
        if (z != goal) rotate(get(x) == get(y) ? y : x);
        rotate(x);
    }
    if (!goal) root = x;
}

int build(int l, int r, int f) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = ++tot;
    fa[u] = f;
    val[u] = a[mid];
    if (val[u] >= 1 && val[u] <= n) pos[val[u]] = u;
    ch[u][0] = build(l, mid - 1, u);
    ch[u][1] = build(mid + 1, r, u);
    push_up(u);
    return u;
}

int kth(int k) {
    int u = root;
    while (true) {
        int lsz = sz[ch[u][0]];
        if (k <= lsz) u = ch[u][0];
        else if (k == lsz + 1) return u;
        else { k -= lsz + 1; u = ch[u][1]; }
    }
}

void move_book(int s, int target_rank) {
    int u = pos[s];
    splay(u, 0);
    int rk = sz[ch[u][0]]; // 1-based rank in 1..n (due to left sentinel)
    if (rk == target_rank) return;
    // 摘出位置 rk 的节点 u
    int x = kth(rk), y = kth(rk + 2);
    splay(x, 0);
    splay(y, x);
    ch[y][0] = 0;
    fa[u] = 0;
    push_up(y);
    push_up(x);
    // 插回目标位置 target_rank（此时树中有 n+1 个节点含双哨兵）
    x = kth(target_rank);
    y = kth(target_rank + 1);
    splay(x, 0);
    splay(y, x);
    ch[y][0] = u;
    fa[u] = y;
    push_up(y);
    push_up(x);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    a[1] = 0;
    for (int i = 1; i <= n; ++i) cin >> a[i + 1];
    a[n + 2] = 0;
    root = build(1, n + 2, 0);

    string op;
    while (m--) {
        cin >> op;
        int s;
        cin >> s;
        if (op == "Top") {
            move_book(s, 1);
        } else if (op == "Bottom") {
            move_book(s, n);
        } else if (op == "Insert") {
            int t;
            cin >> t;
            if (t == 0) continue;
            int u = pos[s];
            splay(u, 0);
            int rk = sz[ch[u][0]];
            int v = kth(rk + 1 + t); // 带哨兵的下标为 rk + 1，相邻为 rk + 1 + t
            swap(val[u], val[v]);
            pos[val[u]] = u;
            pos[val[v]] = v;
        } else if (op == "Ask") {
            int u = pos[s];
            splay(u, 0);
            cout << sz[ch[u][0]] - 1 << '\n';
        } else if (op == "Query") {
            int u = kth(s + 1);
            splay(u, 0);
            cout << val[u] << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("splay(u, 0); int rk = sz[ch[u][0]];", "带 1 个左哨兵时，左子树大小恰好等于书 u 在原序列中的 1-based 排名，上方书本数则为 rk - 1。"),
        ("swap(val[u], val[v]); pos[val[u]] = u; pos[val[v]] = v;", "相邻交换只需互换两节点存储的书号并同步更新 pos 映射，既省代码又无指针风险。"),
        ("int u = kth(s + 1); splay(u, 0);", "查询后顺手 splay(u, 0)，确保均摊 O(log n) 复杂度成立。"),
    ],
    pitfalls=[
        "带左哨兵后混淆 1-based 排名与带哨兵下标：原序列第 rk 本书在树中的下标是 rk + 1，它的前驱是 kth(rk)、后继是 kth(rk + 2)。",
        "交换相邻两本书的 val 后忘记同步更新 pos[] 数组，导致后续对这两本书的操作定位到错误节点。",
        "把书摘出来之后忘记清零 fa[u] 或在插回时忘记 push_up(y) 与 push_up(x)。",
    ],
)

# 挑战题 2：P4036 [JSOI2008] 火星人
CH2 = CH(
    "[JSOI2008] 火星人", "P4036", "提高+", "https://www.luogu.com.cn/problem/P4036",
    [P("给定一个初始仅含小写字母的字符串（长度 ≤ 10^5），支持 m ≤ 1.5×10^5 次在线操作：<code>Q x y</code> 查询从位置 x 与位置 y 开始的两个后缀的最长公共前缀（LCP）长度；<code>R x d</code> 把第 x 个字符修改为 d；<code>I x d</code> 在第 x 个字符后面插入字符 d（x = 0 表示插在最开头）。")],
    sample="输入：\nmadamimadam\n7\nQ 1 7\nQ 4 8\nQ 10 11\nR 3 a\nQ 1 7\nI 10 a\nQ 2 11\n\n输出：\n5\n1\n0\n2\n1",
    hint=[
        "静态字符串求两后缀 LCP 可以用「二分答案 + 字符串哈希」在 O(log n) 内完成；动态插入/修改字符只需把维护哈希的数组换成 Splay！",
        "在 Splay 的每个节点维护子树对应子串的多项式哈希 <code>h[u]</code>，合并公式为 <code>h[u] = h[l] * B^{sz[r]+1} + val[u] * B^{sz[r]} + h[r]</code>。",
    ],
    idea=[
        "预处理自然溢出 64 位无符号整数（<code>unsigned long long</code>）的进制幂 <code>pw[i] = BASE^i</code>（取 <code>BASE = 131</code> 或 <code>13331</code>）。",
        "用带左右双哨兵的 Splay 维护当前动态字符串，节点上推 <code>h[u]</code>。",
        "封装 <code>get_hash(l, len)</code>：把 <code>kth(l)</code> 旋到根、<code>kth(l + len + 1)</code> 旋到根右儿，直接读取 <code>h[ch[y][0]]</code> 即可得到子串 [l, l + len - 1] 的哈希值。",
        "处理 <code>Q x y</code>：二分 LCP 长度 <code>mid ∈ [0, cur_len - max(x, y) + 1]</code>，检验 <code>get_hash(x, mid) == get_hash(y, mid)</code>。",
        "时间复杂度：单次修改/插入均摊 O(log n)，单次 LCP 查询 O(log^2 n)，总复杂度 O(m log^2 n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

using ull = unsigned long long;
const int MAXN = 260005;
const ull BASE = 131;

int ch[MAXN][2], fa[MAXN], sz[MAXN];
ull val[MAXN], h[MAXN], pw[MAXN];
char init_s[MAXN];
int root = 0, tot = 0, cur_len = 0;

inline int get(int x) { return ch[fa[x]][1] == x; }

inline void push_up(int u) {
    int l = ch[u][0], r = ch[u][1];
    sz[u] = sz[l] + sz[r] + 1;
    h[u] = h[l] * pw[sz[r] + 1] + val[u] * pw[sz[r]] + h[r];
}

void rotate(int x) {
    int y = fa[x], z = fa[y], k = get(x);
    if (z) ch[z][get(y)] = x;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    fa[x] = z;
    push_up(y);
    push_up(x);
}

void splay(int x, int goal = 0) {
    while (fa[x] != goal) {
        int y = fa[x], z = fa[y];
        if (z != goal) rotate(get(x) == get(y) ? y : x);
        rotate(x);
    }
    if (!goal) root = x;
}

int build(int l, int r, int f) {
    if (l > r) return 0;
    int mid = (l + r) >> 1;
    int u = ++tot;
    fa[u] = f;
    val[u] = (ull)(init_s[mid] - 'a' + 1);
    ch[u][0] = build(l, mid - 1, u);
    ch[u][1] = build(mid + 1, r, u);
    push_up(u);
    return u;
}

int kth(int k) {
    int u = root;
    while (true) {
        int lsz = sz[ch[u][0]];
        if (k <= lsz) u = ch[u][0];
        else if (k == lsz + 1) return u;
        else { k -= lsz + 1; u = ch[u][1]; }
    }
}

ull get_hash(int l, int len) {
    int x = kth(l), y = kth(l + len + 1);
    splay(x, 0);
    splay(y, x);
    return h[ch[y][0]];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    cur_len = (int)s.size();
    pw[0] = 1;
    for (int i = 1; i < MAXN; ++i) pw[i] = pw[i - 1] * BASE;

    init_s[1] = 'a';
    for (int i = 1; i <= cur_len; ++i) init_s[i + 1] = s[i - 1];
    init_s[cur_len + 2] = 'a';
    root = build(1, cur_len + 2, 0);

    int m;
    cin >> m;
    while (m--) {
        char op;
        cin >> op;
        if (op == 'Q') {
            int x, y;
            cin >> x >> y;
            int lo = 0, hi = cur_len - max(x, y) + 1;
            while (lo < hi) {
                int mid = (lo + hi + 1) >> 1;
                if (get_hash(x, mid) == get_hash(y, mid)) lo = mid;
                else hi = mid - 1;
            }
            cout << lo << '\n';
        } else if (op == 'R') {
            int x;
            char d;
            cin >> x >> d;
            int u = kth(x + 1);
            splay(u, 0);
            val[u] = (ull)(d - 'a' + 1);
            push_up(u);
        } else if (op == 'I') {
            int x;
            char d;
            cin >> x >> d;
            int u = kth(x + 1), v = kth(x + 2);
            splay(u, 0);
            splay(v, u);
            int nd = ++tot;
            val[nd] = (ull)(d - 'a' + 1);
            fa[nd] = v;
            ch[v][0] = nd;
            push_up(nd);
            push_up(v);
            push_up(u);
            ++cur_len;
        }
    }
    return 0;
}''',
    explain=[
        ("h[u] = h[l] * pw[sz[r] + 1] + val[u] * pw[sz[r]] + h[r];", "把左子树、当前字符、右子树按顺序拼成完整子串的多项式哈希。"),
        ("int lo = 0, hi = cur_len - max(x, y) + 1;", "注意插入操作会增加 cur_len，二分上界必须用动态维护的 cur_len，不能用初始长度。"),
        ("int u = kth(x + 1), v = kth(x + 2);", "因为最左有 1 个哨兵，在第 x 个字符后插入即插入在树中第 x+1 与 x+2 个节点之间，对 x=0 同样成立。"),
    ],
    pitfalls=[
        "数组空间 MAXN 只开了 10^5，忽略了最多会有 1.5×10^5 次插入导致总长度达到 2.5×10^5。",
        "哈希合并时把 pw[sz[r] + 1] 错写成 pw[sz[l] + 1]（高位应由右侧长度决定）。",
        "修改 R 或插入 I 忘记把改动后的节点 push_up 回根，导致后续哈希查询全部失效。",
    ],
)

LESSONS = [LESSON(
    105, "Splay 伸展树与文艺平衡树",
    "掌握 Splay 的同侧双旋（zig-zig）均摊机制与双哨兵区间提取，用同一套骨架完成文艺平衡树、权值查询、批量插删与动态字符串哈希。",
    80, ["Splay", "双旋", "区间翻转"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · Splay", "Daniel Sleator & Robert Tarjan, Self-Adjusting Binary Search Trees (1985)"],
)]
