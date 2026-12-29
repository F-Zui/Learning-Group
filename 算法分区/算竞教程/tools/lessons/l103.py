# -*- coding: utf-8 -*-
"""第 103 节 · 笛卡尔树、归并树与划分树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P("当底层数组<b>静态给定</b>、问题聚焦于「区间最值支配范围」「BST 插入顺序等价性」或「静态区间排名与第 k 小」时，专用静态树形结构比动态平衡树更短、更快，也能更直接地暴露区间分治结构。"))
SEC.append(P("本节按主题讲解三种经典静态树：单调栈 O(n) 构造、兼具下标 BST 序与权值堆序的<b>笛卡尔树（Cartesian Tree）</b>；固化快排中位数分流、O(log n) 查静态区间第 k 小的<b>划分树（Partition Tree）</b>；以及在线段树节点保存有序表的<b>归并树（Merge Sort Tree）</b>。"))
SEC.append(Q("笛卡尔树把序列区间最值转化为树上分治，划分树固化快排划分，归并树固化归并排序——三者共同架起通往可持久化主席树的桥梁。"))

# ==================================================================
# 主题一：笛卡尔树（Cartesian Tree）
# ==================================================================
SEC.append(INTRO(
    "笛卡尔树：下标 BST 序与权值堆序的双重不变量",
    what=[P("将数组第 i 项视为二元组 <code>(key = i, val = a[i])</code> 构成的二叉树：按 <code>key</code>（下标）满足 BST 性质（中序遍历恰好是 <code>1..n</code>），按 <code>val</code>（权值）满足小根堆或大根堆性质。")],
    can=[L([
        "严格 O(n) 构造，整棵树根即为全局最值且固定位于栈底 <code>stk[1]</code>；",
        "任意节点 u 的子树恰好对应以 <code>a[u]</code> 为最值的极长连续区间 <code>[L_u, R_u]</code>；",
        "支持区间最值贡献统计、直方图最大矩形、BST 插入序等价性及启发式分治（总枚举 O(n log n)）。",
    ])],
    frame=[
        DIAG("btree", cap="数组 a = [9, 3, 7, 1, 8, 12, 10, 20, 15, 18] 对应的小根笛卡尔树（下标:权值）",
             root={"t": "4:1", "kids": [
                 {"t": "2:3", "e": "L", "kids": [
                     {"t": "1:9", "e": "L"},
                     {"t": "3:7", "e": "R"},
                 ]},
                 {"t": "5:8", "e": "R", "kids": [
                     {"t": "7:10", "e": "R", "kids": [
                         {"t": "6:12", "e": "L"},
                         {"t": "9:15", "e": "R", "kids": [
                             {"t": "8:20", "e": "L"},
                             {"t": "10:18", "e": "R"},
                         ]},
                     ]},
                 ]},
             ]},
             note="从根 4:1 一路向右走得到的「右链」是 4:1 -> 5:8 -> 7:10 -> 9:15 -> 10:18，下标递增且权值严格递增！"),
        C("int top = 0;\n"
          "for (int i = 1; i <= n; ++i) {\n"
          "    int k = top;\n"
          "    while (k && a[stk[k]] > a[i]) --k; // 小根堆；大根堆改为 <\n"
          "    if (k) rs[stk[k]] = i;\n"
          "    if (k < top) ls[i] = stk[k + 1];\n"
          "    stk[top = k + 1] = i;\n"
          "} // 树根为 stk[1]", "6 行单调栈建树最小骨架"),
    ],
    cover="覆盖：笛卡尔树双不变量 / 右链图解 / 6 行建树骨架",
    think=[
        ("如果数组 a[1..n] 中存在相等元素，单调栈弹出条件写 a[stk[top]] > a[i] 与写 a[stk[top]] >= a[i] 分别会得到什么结构？",
         "结论：两者都能合法建出满足「父节点 <= 子节点」的小根笛卡尔树，只是把相等元素的先后约定反过来了。理由：写 > 时，相等元素中下标靠左的留在上方（相当于按二元组 (a[i], i) 比较）；写 >= 时，相等元素中下标靠右的被提上去（相当于按 (a[i], -i) 比较）。常见错路：在用笛卡尔树做区间贡献计数时未统一等值归属规则，但只要固定使用严格 > 或 >= 之一，每个区间最值的极长支配区间 [L_u, R_u] 依然不重不漏覆盖所有子区间。"),
    ],
))

SEC.append(DERIVE(
    "笛卡尔树唯一性与单调栈 O(n) 右链构造",
    [P("问题：暴力找区间最小值递归建笛卡尔树在有序数组上会退化成 O(n²)，怎样利用「按顺序插入下标」把建树压缩到严格 O(n)？")],
    [("第一步：唯一性定理与右链单调性",
      [P("权值互异时，树根必为全局最小值位置 p，左子树固定包含 <code>1..p-1</code>、右子树固定包含 <code>p+1..n</code>，归纳得形态唯一。按 <code>i = 1..n</code> 顺序插入时，新下标 i 最大，只能接在当前树<b>最右侧的链（右链）</b>上，而小根堆性质保证右链权值自顶向下单调递增。")],
      [P("验证：任意区间 <code>[l, r]</code> 的最小值就是下标 l 与 r 在笛卡尔树上的 LCA；节点 u 的子树恰好覆盖其极长支配区间 <code>[L_u, R_u]</code>。")]),
     ("第二步：单调栈维护右链，每点至多进出栈各一次",
      [P("用单调递增栈 <code>stk[1..top]</code> 维护右链：插入 i 时不断弹出权值大于 <code>a[i]</code> 的栈顶，将最后弹出的节点 <code>stk[k + 1]</code> 挂为 <code>ls[i]</code>；若栈非空，将 i 挂为新栈顶的右儿子 <code>rs[stk[k]] = i</code>；最后 i 入栈。"),
       DIAG("stack", cap="插入 i = 7（a[7] = 10）前后的右链单调栈变化（弹出 6:12 挂为 7:10 的左儿子）",
            items=["4:1（根）", "5:8（新栈顶 -> rs[5]=7）", "7:10（入栈，ls[7]=6:12）"],
            top=2, hl=[2],
            note="原本栈内为 [4:1, 5:8, 6:12]；新点 7:10 弹出 6:12 并把 6:12 挂成 ls[7]，再把 7:10 挂成 rs[5] 入栈。")],
      [P("验证：每个下标至多入栈一次、出栈一次，建树总操作次数严格 ≤ 2n，时间与空间均为严格 O(n)。")])],
    [P("结论：借右链单调性，6 行单调栈即可在严格 O(n) 内构造笛卡尔树，且树根恒为 <code>stk[1]</code>。")],
    cover="覆盖：笛卡尔树唯一性 / 单调栈右链 O(n) 构造",
    think=[
        ("单调栈建笛卡尔树时，为什么只需要把「最后一个弹出的节点 last」挂成 ls[i]，而前面更早弹出的那些节点不会丢失？",
         "结论：不会丢失，因为更早弹出的节点已经是 last 的右子树里的后代了。理由：单调栈维护的是从根到最右叶的一条右链，栈中任意相邻两个元素 (u, v) 满足 v = rs[u]；当我们从栈顶往下依次弹出 v_1, v_2, ..., v_k（其中 last = v_k 是最浅的那个）时，v_1..v_{k-1} 依然通过右儿子指针串在 v_k 的右子树里，所以只要把 v_k 整体挂给 ls[i]，整段被截断的右链就原封不动地完整转移进了 i 的左子树。常见错路：在 while 循环里每弹出一个就覆盖 ls[i] 但误清空 rs[stk[top]]，反而把链拆断了。"),
    ],
))

SEC.append(WALK(
    "单调栈 O(n) 构建笛卡尔树：应对 n = 10^7 的极速右链维护",
    [P('例题 · 【模板】笛卡尔树 · <a href="https://www.luogu.com.cn/problem/P5854" target="_blank" rel="noopener">洛谷 P5854</a> <span class="badge diff">提高+</span> —— 给 1..n 排列 p（n ≤ 10<sup>7</sup>），建小根笛卡尔树并输出 ⊕ i×(ls[i]+1) 与 ⊕ i×(rs[i]+1)。'),
     C("输入：\n5\n4 1 3 2 5\n\n输出：\n19 21", "样例")],
    [("① 6 行单调栈右链建树（不存 p[] 省内存）",
      [P("在栈里同步存下标 <code>stk[]</code> 与权值 <code>stkv[]</code>，边读边建树，无需额外开全局 <code>p[10^7]</code> 数组，直接省下 40 MB 内存。"),
       C("int top = 0;\n"
         "for (int i = 1; i <= n; ++i) {\n"
         "    int v = read_int(), k = top;\n"
         "    while (k && stkv[k] > v) --k;\n"
         "    if (k) rs[stk[k]] = i;\n"
         "    if (k < top) ls[i] = stk[k + 1];\n"
         "    stk[k + 1] = i; stkv[k + 1] = v; top = k + 1;\n"
         "}", "内存压缩版 O(n) 笛卡尔树建树")],
      [P("循环停在第一个满足 <code>stkv[k] &lt;= v</code> 的位置，故 <code>stk[k + 1]</code> 恰好是最后弹出的节点；整棵树根固定为 <code>stk[1]</code>。")]),
     ("② n = 10^7 的 fread 块读快读",
      [P("面对 10<sup>7</sup> 个整数，常规 <code>cin</code> 容易在输入阶段超时；使用 1 MB 缓冲区的 <code>fread</code> 块读可将读入压至 150ms 内，统计异或时务必用 <code>1LL * i * (ls[i] + 1)</code> 防 32 位溢出。"),
       C("char buf[1 << 20], *p1 = buf, *p2 = buf;\n"
         "inline char gc() {\n"
         "    if (p1 == p2) {\n"
         "        p2 = (p1 = buf) + fread(buf, 1, 1 << 20, stdin);\n"
         "        if (p1 == p2) return EOF;\n"
         "    }\n"
         "    return *p1++;\n"
         "}\n"
         "inline int read_int() {\n"
         "    int x = 0; char c = gc();\n"
         "    while (c < '0' || c > '9') c = gc();\n"
         "    while (c >= '0' && c <= '9') { x = x * 10 + (c - '0'); c = gc(); }\n"
         "    return x;\n"
         "}", "fread 块读快读")],
      [P("单次 <code>fread</code> 批量吞入 1 MB 数据，将系统调用次数从千万次降到数十次。")]),
     ("③ 完整程序",
      [P("稳定通过洛谷 P5854 的完整 C++17 代码："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 10000005;

int ls[MAXN], rs[MAXN], stk[MAXN], stkv[MAXN];

char buf[1 << 20], *p1 = buf, *p2 = buf;
inline char gc() {
    if (p1 == p2) {
        p2 = (p1 = buf) + fread(buf, 1, 1 << 20, stdin);
        if (p1 == p2) return EOF;
    }
    return *p1++;
}
inline int read_int() {
    int x = 0;
    char c = gc();
    while (c < '0' || c > '9') c = gc();
    while (c >= '0' && c <= '9') {
        x = x * 10 + (c - '0');
        c = gc();
    }
    return x;
}

int main() {
    int n = read_int();
    int top = 0;
    for (int i = 1; i <= n; ++i) {
        int v = read_int();
        int k = top;
        while (k && stkv[k] > v) --k;
        if (k) rs[stk[k]] = i;
        if (k < top) ls[i] = stk[k + 1];
        stk[k + 1] = i;
        stkv[k + 1] = v;
        top = k + 1;
    }
    long long ansL = 0, ansR = 0;
    for (int i = 1; i <= n; ++i) {
        ansL ^= 1LL * i * (ls[i] + 1);
        ansR ^= 1LL * i * (rs[i] + 1);
    }
    cout << ansL << ' ' << ansR << '\n';
    return 0;
}''', "洛谷 P5854 · 笛卡尔树 O(n) 完整代码")],
      [P("样例 p=[4,1,3,2,5]：根为 2，ls[2]=1, rs[2]=4, ls[4]=3, rs[4]=5，校验 ansL = 1^4^3^16^5 = 19，ansR = 1^10^3^24^5 = 21。")])],
    [P("竞赛用法：凡见「所有子区间与 min/max 相关的贡献」「直方图最大矩形」「BST 插入序」，立刻 O(n) 建笛卡尔树，树根直接取 <code>stk[1]</code>。")],
    cover="覆盖：洛谷 P5854 / 单调栈 O(n) 建笛卡尔树",
    tags=["模型：笛卡尔树", "严格 O(n)", "坑：n=10^7 快读与 long long"],
    think=[
        ("笛卡尔树建完之后，为什么整棵树的根节点一定是单调栈底部的 stk[1]？",
         "结论：因为单调栈始终维护从树根一路向右的完整右链，栈底 stk[1] 永远存放已扫描前缀中的全局最小值（小根笛卡尔树）。理由：每当出现一个比当前栈底更小的新元素 v 时，while (k && stkv[k] > v) 会把 k 一直减到 0，原栈底 stk[1] 被挂到 ls[i]，而新元素 i 被放到 stk[1] 成为新根；反之，只要 v 大于等于原根，原根就稳居 stk[1] 不动。常见错路：额外开一个 fa[] 数组再循环找入度为 0 的点当根，其实直接取 stk[1] 即可。"),
    ],
))

# ==================================================================
# 主题二：划分树（Partition Tree）
# ==================================================================
SEC.append(INTRO(
    "划分树：固化快排中位数划分的静态区间第 k 小结构",
    what=[P("将快速排序按全局中位数递归划分的每一层结果存进二维数组 <code>tree[dep][1..n]</code>，并用 <code>toleft[dep][i]</code> 记录当前层区间 <code>[L, R]</code> 内前 <code>i - L + 1</code> 个位置有多少个分去了左子树。")],
    can=[L([
        "O(n log n) 建树与空间，无需离散化，内存仅两张定长二维表；",
        "O(log n) 回答静态区间 <code>[l, r]</code> 第 k 小，常数通常优于主席树；",
        "局限：功能专一，不支持带修或直接求区间值域和。",
    ])],
    frame=[
        T(["结构名称", "节点存储内容", "建树时间与空间", "静态区间查询复杂度", "典型用途"], [
            ["划分树", "按中位数分流 + <code>toleft</code> 前缀计数", "O(n log n) 时间与空间", "静态区间第 k 小严格 O(log n)", "纯静态区间第 k 小（省空间、免离散化）"],
            ["归并树", "线段树节点存有序 <code>vector</code>", "O(n log n) 时间与空间", "≤x 个数 O(log^2 n)；第 k 小 O(log^3 n)", "静态区间值域计数、值域和、前驱后继"],
            ["主席树（下节）", "可持久化权值线段树前缀版本", "O(n log n) 时间与空间", "静态区间第 k 小 O(log n)，支持树上/动态扩展", "竞赛主流首选，泛用性最强"],
        ]),
        C("int sorted_a[MAXN];          // 全局排好序的数组，提供每层中位数 sorted_a[mid]\n"
          "int tree[LOGN][MAXN];        // 第 dep 层各位置的元素值\n"
          "int toleft[LOGN][MAXN];      // 当前大区间 [L, R] 内前 i 位去左子树的个数", "划分树三数组结构"),
    ],
    cover="覆盖：划分树定义 / 静态区间结构选型表 / 三数组框架",
))

SEC.append(DERIVE(
    "划分树为何能 O(log n) 定位区间第 k 小",
    [P("问题：把整段 <code>[L, R]</code> 按中位数分流到左右子区间后，如何防止大量重复元素撑爆左半区，又如何把任意子查询 <code>[ql, qr]</code> 准确映射到下一层？")],
    [("第一步：相等元素配额 same_left 严格锁死左右长度",
      [P("在有序数组 <code>sorted_a[L..R]</code> 中，左半区间 <code>[L, mid]</code> 恰有 <code>mid - L + 1</code> 个坑位。所有严格小于 <code>mid_val = sorted_a[mid]</code> 的元素全进左子树后，剩余坑位 <code>same_left</code> 才分配给等于 <code>mid_val</code> 的元素，超额者发往右子树。")],
      [P("验证：无论重复元素有多少，左子树长度严格为 <code>mid - L + 1</code>、右子树长度严格为 <code>R - mid</code>，绝不越界。")]),
     ("第二步：保序分流让子区间 [ql, qr] 映射后依然连续",
      [P("由于扫描 <code>L..R</code> 是从左到右保序写入下一层的，<code>[ql, qr]</code> 中分往左子树的 <code>in_left</code> 个元素在左子树中仍排成连续一段，前面恰好排着 <code>[L, ql - 1]</code> 中去左边的 <code>before</code> 个元素，因此新查询区间立刻锁定为 <code>[L + before, L + before + in_left - 1]</code>（去右子树同理）。")],
      [P("验证：每层仅需 O(1) 次减法即可下沉一层，深度 log<sub>2</sub> n，单次查询严格 O(log n)。")])],
    [P("结论：相等配额保证划分均衡，保序分流与 <code>toleft</code> 前缀计数保证每层 O(1) 精确重映射区间坐标。")],
    cover="覆盖：same_left 配额 / 保序连续映射证明",
))

SEC.append(WALK(
    "用法 · 划分树：按中位数分流与 toleft 计数实现 O(log n) 静态区间第 k 小",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3834" target="_blank" rel="noopener">洛谷 P3834 【模板】可持久化线段树 2</a> <span class="badge diff">提高+</span> —— 静态数组 a[1..n]（n, m ≤ 2×10<sup>5</sup>），m 次询问区间 [l, r] 第 k 小。'),
     C("输入：\n5 5\n25957 6405 15770 26287 26465\n2 2 1\n3 4 1\n4 5 1\n1 2 2\n4 4 1\n\n输出：\n6405\n15770\n26287\n25957\n26287", "样例")],
    [("① 区间内独立前缀 toleft 与建树分流",
      [P("在每个大区间 <code>[L, R]</code> 内让 <code>toleft[dep][i]</code> 单独从 0 开始计前缀，彻底免去跨区间减 <code>toleft[dep][L - 1]</code> 的错位风险。"),
       C("void build(int dep, int L, int R) {\n"
         "    if (L == R) return;\n"
         "    int mid = (L + R) >> 1, mid_val = sorted_a[mid];\n"
         "    int same_left = mid - L + 1;\n"
         "    for (int i = L; i <= R; ++i) if (tree[dep][i] < mid_val) --same_left;\n"
         "    int lp = L, rp = mid + 1, cnt_l = 0;\n"
         "    for (int i = L; i <= R; ++i) {\n"
         "        int v = tree[dep][i];\n"
         "        if (v < mid_val || (v == mid_val && same_left > 0)) {\n"
         "            tree[dep + 1][lp++] = v; ++cnt_l;\n"
         "            if (v == mid_val) --same_left;\n"
         "        } else tree[dep + 1][rp++] = v;\n"
         "        toleft[dep][i] = cnt_l;\n"
         "    }\n"
         "    build(dep + 1, L, mid); build(dep + 1, mid + 1, R);\n"
         "}", "划分树建树与相等元素配额"),
       DIAG("flow", cap="划分树查询区间 [ql, qr] 第 k 小的逐层跳转逻辑", items=[
           "当前层 dep，大区间 [L, R]，查询子区间 [ql, qr] 内的第 k 小",
           {"c": "before = (ql == L ? 0 : toleft[dep][ql - 1]); in_left = toleft[dep][qr] - before;", "t": "统计 [L, ql-1] 与 [ql, qr] 中落入左子树的个数"},
           {"q": "in_left >= k？（答案在左子树？）", "yes": "新区间映射为 [L + before, L + before + in_left - 1]，下沉左子树 [L, mid]", "no": "k -= in_left；右移统计 (ql - L - before)，映射右子树区间，下沉 [mid + 1, R]"},
           "到达叶子 L == R 时，直接返回 tree[dep][L]",
       ])],
      [P("区间内独立从 0 计前缀让查询只需在 <code>ql == L</code> 判 0，极大降低下标出错概率。")]),
     ("② O(log n) 坐标映射查询",
      [P("比较 <code>in_left</code> 与 <code>k</code> 决定走向左子树还是右子树，计算新区间端点递归下沉。"),
       C("int query(int dep, int L, int R, int ql, int qr, int k) {\n"
         "    if (L == R) return tree[dep][L];\n"
         "    int mid = (L + R) >> 1;\n"
         "    int before = (ql == L ? 0 : toleft[dep][ql - 1]);\n"
         "    int in_left = toleft[dep][qr] - before;\n"
         "    if (in_left >= k)\n"
         "        return query(dep + 1, L, mid, L + before, L + before + in_left - 1, k);\n"
         "    int rb = (ql - L) - before, rc = (qr - ql + 1) - in_left;\n"
         "    return query(dep + 1, mid + 1, R, mid + 1 + rb, mid + rb + rc, k - in_left);\n"
         "}", "划分树 O(log n) 查询")],
      [P("<code>[L, ql - 1]</code> 共 <code>ql - L</code> 个元素，减去进左的 <code>before</code> 个，剩下 <code>rb</code> 个必然进了右子树。")]),
     ("③ 完整程序",
      [P("深度开 20 层（2<sup>18</sup> &gt; 2×10<sup>5</sup>），总空间约 32 MB，稳定通过洛谷 P3834："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
const int LOGN = 20;

int sorted_a[MAXN];
int tree[LOGN][MAXN];
int toleft[LOGN][MAXN];

void build(int dep, int L, int R) {
    if (L == R) return;
    int mid = (L + R) >> 1;
    int mid_val = sorted_a[mid];
    int same_left = mid - L + 1;
    for (int i = L; i <= R; ++i) {
        if (tree[dep][i] < mid_val) --same_left;
    }
    int lp = L, rp = mid + 1;
    int cnt_l = 0;
    for (int i = L; i <= R; ++i) {
        int v = tree[dep][i];
        if (v < mid_val || (v == mid_val && same_left > 0)) {
            tree[dep + 1][lp++] = v;
            ++cnt_l;
            if (v == mid_val) --same_left;
        } else {
            tree[dep + 1][rp++] = v;
        }
        toleft[dep][i] = cnt_l; // 仅在当前区间 [L, R] 内从 0 计前缀，彻底避免 L-1 跨区干扰
    }
    build(dep + 1, L, mid);
    build(dep + 1, mid + 1, R);
}

int query(int dep, int L, int R, int ql, int qr, int k) {
    if (L == R) return tree[dep][L];
    int mid = (L + R) >> 1;
    int before = (ql == L ? 0 : toleft[dep][ql - 1]);
    int in_left = toleft[dep][qr] - before;
    if (in_left >= k) {
        return query(dep + 1, L, mid, L + before, L + before + in_left - 1, k);
    } else {
        int rb = (ql - L) - before;
        int rc = (qr - ql + 1) - in_left;
        return query(dep + 1, mid + 1, R, mid + 1 + rb, mid + rb + rc, k - in_left);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= n; ++i) {
        cin >> tree[0][i];
        sorted_a[i] = tree[0][i];
    }
    sort(sorted_a + 1, sorted_a + n + 1);
    build(0, 1, n);
    while (m--) {
        int l, r, k;
        cin >> l >> r >> k;
        cout << query(0, 1, n, l, r, k) << '\n';
    }
    return 0;
}''', "洛谷 P3834 · 划分树完整代码")],
      [P("总时间 O((n + m) log n)，免离散化且内存紧凑。")])],
    [P("竞赛用法：纯静态区间第 k 小问题中，划分树不用离散化、空间紧凑且常数优秀；若需拓展到树上路径差分或带修动态第 k 小，则转向下一节主席树。")],
    cover="覆盖：划分树建树与静态区间第 k 小 / 洛谷 P3834",
    tags=["模型：划分树", "O((n+m) log n)", "坑：相等元素配额 same_left"],
    think=[
        ("划分树建树时，如果把所有 <= mid_val 的元素全都直接放进左子树，而不计算 same_left 配额，会出什么错？",
         "结论：一旦数组里有大量等于 mid_val 的重复元素，左子树会被塞爆（超过 mid - L + 1 个），直接覆盖掉右子树的内存区域，导致数组越界或答案错乱。理由：假如数组全是同一个数 5，那么所有元素都满足 <= mid_val，不设配额就会让 lp 一直递增到 R 越过 mid 边界，把原本属于 [mid+1, R] 的格子全部写坏且让右子树为空陷入死循环。常见错路：只拿互异小样例测通了 <= mid_val 的写法，提交到含大量重复数的测试点立刻 RE/WA。"),
    ],
))

# ==================================================================
# 主题三：归并树（Merge Sort Tree）
# ==================================================================
SEC.append(INTRO(
    "归并树：线段树节点保存有序表的区间值域计数",
    what=[P("将归并排序的每一层中间有序数组保留在线段树对应节点的 <code>vector&lt;int&gt; seg[p]</code> 中，形成支持节点内二分查找的静态线段树。")],
    can=[L([
        "O(n log n) 时间与空间建树（直接调用 <code>std::merge</code>）；",
        "O(log² n) 在线查询区间内 ≤ x 的元素个数、区间值域 [a, b] 元素和（配前缀和）或区间前驱/后继；",
        "外层套二分答案可 O(log³ n) 求静态区间第 k 小（大数据建议改用划分树或主席树）。",
    ])],
    frame=[
        C("vector<int> seg[MAXN << 2];\n"
          "// 建树：seg[p].resize(...); merge(ls, rs, seg[p].begin());\n"
          "// 查区间 <= x 个数：覆盖节点直接 upper_bound(seg[p], x) - seg[p].begin()", "归并树极简骨架"),
    ],
    cover="覆盖：归并树定义 / O(log^2 n) 区间值域计数",
))

SEC.append(WALK(
    "用法 · 归并树：在线段树节点保存有序表支持 O(log^2 n) 区间值域计数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3834" target="_blank" rel="noopener">洛谷 P3834 【模板】可持久化线段树 2</a> <span class="badge diff">提高+</span> —— 以同一模板题对照归并树实现：15 行支持 O(log² n) 区间值域排名计数，外层套去重下标二分求第 k 小。'),
     C("输入：\n5 5\n25957 6405 15770 26287 26465\n2 2 1\n3 4 1\n4 5 1\n1 2 2\n4 4 1\n\n输出：\n6405\n15770\n26287\n25957\n26287", "样例")],
    [("① 线段树 + std::merge O(n log n) 建树",
      [P("非叶节点先 <code>resize</code> 到左右儿子长度之和，再调用 <code>std::merge</code> 线性归并有序表。"),
       C("void build(int p, int l, int r) {\n"
         "    if (l == r) { seg[p] = {a[l]}; return; }\n"
         "    int mid = (l + r) >> 1;\n"
         "    build(p << 1, l, mid);\n"
         "    build(p << 1 | 1, mid + 1, r);\n"
         "    seg[p].resize(seg[p << 1].size() + seg[p << 1 | 1].size());\n"
         "    merge(seg[p << 1].begin(), seg[p << 1].end(),\n"
         "          seg[p << 1 | 1].begin(), seg[p << 1 | 1].end(), seg[p].begin());\n"
         "}", "std::merge 建归并树")],
      [P("<code>std::merge</code> 不会自动扩容，调用前必须先 <code>resize</code> 目标向量，否则越界段错误。")]),
     ("② O(log^2 n) 区间 <= x 计数与外层下标二分",
      [P("拆成 O(log n) 个完全覆盖节点各自 <code>upper_bound</code> 求和；外层在排序去重数组 <code>vals[]</code> 下标上二分第 k 小。"),
       C("int count_le(int p, int l, int r, int ql, int qr, int x) {\n"
         "    if (ql <= l && r <= qr)\n"
         "        return (int)(upper_bound(seg[p].begin(), seg[p].end(), x) - seg[p].begin());\n"
         "    int mid = (l + r) >> 1, res = 0;\n"
         "    if (ql <= mid) res += count_le(p << 1, l, mid, ql, qr, x);\n"
         "    if (qr > mid)  res += count_le(p << 1 | 1, mid + 1, r, ql, qr, x);\n"
         "    return res;\n"
         "}", "归并树区间值域计数")],
      [P("在去重下标 <code>[0, uniq - 1]</code> 上二分最多 18 步，比在 [-10<sup>9</sup>, 10<sup>9</sup>] 值域二分（31 步）快近一倍。")]),
     ("③ 完整程序",
      [P("完整归并树代码（支持区间排名计数与二分第 k 小）："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;

int a[MAXN];
vector<int> seg[MAXN << 2];

void build(int p, int l, int r) {
    if (l == r) {
        seg[p] = {a[l]};
        return;
    }
    int mid = (l + r) >> 1;
    build(p << 1, l, mid);
    build(p << 1 | 1, mid + 1, r);
    seg[p].resize(seg[p << 1].size() + seg[p << 1 | 1].size());
    merge(seg[p << 1].begin(), seg[p << 1].end(),
          seg[p << 1 | 1].begin(), seg[p << 1 | 1].end(), seg[p].begin());
}

int count_le(int p, int l, int r, int ql, int qr, int x) {
    if (ql <= l && r <= qr) {
        return (int)(upper_bound(seg[p].begin(), seg[p].end(), x) - seg[p].begin());
    }
    int mid = (l + r) >> 1, res = 0;
    if (ql <= mid) res += count_le(p << 1, l, mid, ql, qr, x);
    if (qr > mid)  res += count_le(p << 1 | 1, mid + 1, r, ql, qr, x);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<int> vals;
    vals.reserve(n);
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        vals.push_back(a[i]);
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    build(1, 1, n);

    while (m--) {
        int l, r, k;
        cin >> l >> r >> k;
        int lo = 0, hi = (int)vals.size() - 1;
        while (lo < hi) {
            int mid = (lo + hi) >> 1;
            if (count_le(1, 1, n, l, r, vals[mid]) >= k) hi = mid;
            else lo = mid + 1;
        }
        cout << vals[lo] << '\n';
    }
    return 0;
}''', "归并树实现静态区间计数与二分第 k 小")],
      [P("对比：P3834 大数据下归并树二分第 k 小达 O(m log³ n) 偏慢，但在「区间 ≤ x 计数 / 区间值域和 / 区间前驱后继」等无需外层二分的题上，O(log² n) 且 20 行写完非常趁手。")])],
    [P("竞赛用法：遇到静态区间值域计数或区间前驱后继（允许 O(log² n)），归并树 + 前缀和是最短最稳的方案；高频查第 k 小则用划分树或主席树。")],
    cover="覆盖：归并树建树与区间值域计数 / 洛谷 P3834 对照",
    tags=["模型：归并树", "计数 O(log^2 n) / 第k小 O(log^3 n)", "坑：merge 前忘 resize"],
    think=[
        ("归并树能不能在「区间 [l, r] 中所有 <= x 的元素之和」这类询问上继续保持 O(log^2 n)？如何改动？",
         "结论：完全可以，只需给每个节点 seg[p] 同步维护一份前缀和数组 pre[p]。理由：在完全覆盖的线段树节点 p 中，用 upper_bound 找到最后一个 <= x 的下标 pos 后，该节点内所有 <= x 的元素之和就是 pre[p][pos]，单节点查询依然是 O(log n)，跨 O(log n) 个覆盖节点累加总时间仍为 O(log^2 n)。常见错路：只知道归并树能数个数，忘了每个节点内部已经有序，顺手做一次前缀和就能扩展到区间值域求和。"),
    ],
))

# 对比图
SEC.append(DIAG("compare", cap="划分树 vs 归并树选型对照",
                left=("划分树（固化快排划分）", [
                    "每层按中位数分流，记录 toleft 计数",
                    "静态区间第 k 小严格 O(log n)，常数极小",
                    "无需离散化，内存仅两张定长二维表",
                    "功能较专一，难以直接求区间值域和或前驱后继",
                ]),
                right=("归并树（固化归并排序）", [
                    "线段树节点存有序 vector，std::merge 15 行建树",
                    "静态区间排名/值域计数/前驱后继 O(log^2 n)",
                    "配合节点前缀和可 O(log^2 n) 求区间值域和",
                    "求区间第 k 小需套二分达 O(log^3 n)，大数据易 TLE",
                ])))

# 易错与动手复现
SEC.append(WARN("写笛卡尔树、归并树与划分树最容易犯的 4 个错", [
    "<b>错 1：笛卡尔树建树把栈底搞丢或忘设树根。</b> 建完后树根一定是 <code>stk[1]</code>；如果在大规模数据（如 P5854 的 n = 10^7）里还用递归 DFS 遍历退化的单链笛卡尔树，极易爆系统栈，应改用显式栈遍历。",
    "<b>错 2：划分树不处理相等元素配额 <code>same_left</code>。</b> 把所有 <code>&lt;= mid_val</code> 全塞进左子树会在重复元素测试点越界或死循环。",
    "<b>错 3：划分树把 <code>toleft</code> 写成了跨区间全局前缀却在查询时忘减 <code>toleft[dep][L - 1]</code>。</b> 最稳写法是在每个递归大区间 [L, R] 内单独从 0 计前缀，查询时只在 <code>ql == L</code> 判 0 即可。",
    "<b>错 4：归并树在大规模第 k 小题里直接套二分 O(log^3 n) 导致 TLE。</b> 当 n, m = 2×10^5 且求第 k 小，应改用划分树或主席树（O(log n)）。",
]))

SEC.append(REPRO(
    "手造数组 <code>a = [5, 2, 4, 2, 6, 1, 3]</code>，在纸上一步步模拟单调栈建小根笛卡尔树的过程，核对每个节点的 <code>ls</code>、<code>rs</code> 与最终栈底树根。",
    "用相同随机数据（故意生成大量重复数字，值域 [1, 3]）对拍划分树、归并树与暴力排序 2000 组，检验 <code>same_left</code> 边界。",
))

# 数学补给
M = MATH("笛卡尔树区间支配性质与随机排列树高", [
    P("在互异序列 a[1..n] 的大根（或小根）笛卡尔树中，设节点 u 的子树对应下标区间 [L_u, R_u]，则：1）L_u - 1 是 u 左侧第一个严格大于（小根则为小于）a[u] 的位置，R_u + 1 是右侧第一个严格大于 a[u] 的位置；2）所有以 u 为最大值的子区间恰好是 {(i, j) | L_u ≤ i ≤ u ≤ j ≤ R_u}，数量为 (u - L_u + 1)(R_u - u + 1)。"),
    P("当我们在笛卡尔树上对每个节点 u 执行「启发式分治」（枚举左右两半中较短的一侧，在较长的一侧查询匹配点对）时：每次某元素被当作较短侧枚举，它所在的区间规模至少扩大为原来的 2 倍，因此每个元素至多被枚举 ⌊log_2 n⌋ 次，全树枚举总次数严格上界为 n log_2 n —— 即使笛卡尔树本身退化成单链，这一上界依然成立！"),
])

# 自测清单
CHECK = [
    "能不看代码在 10 行内默写出单调栈 O(n) 建笛卡尔树，并说明 stk[k+1] 成为 ls[i] 的原因。",
    "能独立写出划分树的 same_left 相等配额分配与 query 坐标跳转公式。",
    "能准确区分笛卡尔树、归并树、划分树与主席树各自的复杂度与适用题型。",
]

# 挑战题 1：P1377 [TJOI2011] 树的序
CH1 = CH(
    "[TJOI2011] 树的序", "P1377", "提高+", "https://www.luogu.com.cn/problem/P1377",
    [P("给定一个 1..n 的排列 a[1..n]（n ≤ 10^5），按顺序依次把每个数插入一棵初始为空的普通二叉搜索树（BST）。不同插入顺序可能生成形态完全相同的 BST，求所有能生成同一棵 BST 的插入排列中，<b>字典序最小</b>的那个排列。")],
    sample="输入：\n4\n1 3 4 2\n\n输出：\n1 3 2 4",
    hint=[
        "把 BST 换个角度看：节点的值 v ∈ [1, n] 决定了它在树里的<b>中序位置</b>（BST 性质），而它在原排列中出现的时间 <code>pos[v]</code>（即第几个被插入）决定了<b>父子先后关系</b>（父节点一定比子节点更早插入，即 <code>pos[fa] &lt; pos[child]</code>）！",
        "中序下标是 1..n、堆权值是 <code>pos[1..n]</code>——这棵 BST 根本就是数组 <code>pos[1..n]</code> 的小根笛卡尔树！而要让等价插入序列字典序最小，只要满足「父在子前」且尽量先选小编号即可，也就是笛卡尔树的<b>前序遍历</b>。",
    ],
    idea=[
        "读入原排列 <code>a[1..n]</code>，记录每个值 v 的插入时间 <code>pos[a[i]] = i</code>。",
        "以数值 1..n 为中序下标、以 <code>pos[1..n]</code> 为小根堆权值，用单调栈 O(n) 建出小根笛卡尔树，树根即 <code>stk[1]</code>。",
        "证明前序遍历字典序最小：每棵子树的根必须最先插入（否则树形会变）；根插入后，左子树全部节点数值均小于右子树全部节点，所以贪心先把整个左子树插完、再插右子树，字典序必然最小。",
        "为防止输入本身有序导致笛卡尔树退化成深度 10^5 的单链爆递归栈，用显式栈非递归输出前序遍历（先压右儿子再压左儿子）。",
        "时间复杂度严格 O(n)，空间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

int pos[MAXN], ls[MAXN], rs[MAXN], stk[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (int i = 1; i <= n; ++i) {
        int x;
        cin >> x;
        pos[x] = i;
    }
    int top = 0;
    for (int v = 1; v <= n; ++v) {
        int k = top;
        while (k && pos[stk[k]] > pos[v]) --k;
        if (k) rs[stk[k]] = v;
        if (k < top) ls[v] = stk[k + 1];
        stk[top = k + 1] = v;
    }
    int root = stk[1];
    vector<int> dfs_stk;
    dfs_stk.reserve(n);
    dfs_stk.push_back(root);
    bool first = true;
    while (!dfs_stk.empty()) {
        int u = dfs_stk.back();
        dfs_stk.pop_back();
        if (!first) cout << ' ';
        first = false;
        cout << u;
        if (rs[u]) dfs_stk.push_back(rs[u]);
        if (ls[u]) dfs_stk.push_back(ls[u]);
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("pos[x] = i;", "键值转置是本题核心：权值 x 当下标（BST 序），插入时刻 i 当堆权（小根堆序）。"),
        ("if (rs[u]) dfs_stk.push_back(rs[u]); if (ls[u]) dfs_stk.push_back(ls[u]);", "显式栈后进先出，先压右儿子再压左儿子，即可保证按「根-左-右」前序输出且绝不爆栈。"),
    ],
    pitfalls=[
        "直接拿原数组 a[i] 建笛卡尔树而没有转置成 pos[x] = i，导致下标和权值含义颠倒。",
        "用普通递归前序遍历，在输入为 1, 2, ..., 100000 的单链树上可能触发部分评测环境栈溢出。",
    ],
)

# 挑战题 2：P4755 Beautiful Pair
CH2 = CH(
    "Beautiful Pair", "P4755", "提高+", "https://www.luogu.com.cn/problem/P4755",
    [P("给定正整数序列 a[1..n]（n ≤ 10^5，1 ≤ a[i] ≤ 10^9），统计有多少对下标 (i, j)（1 ≤ i ≤ j ≤ n）满足 <code>a[i] × a[j] ≤ max(a[i], a[i+1], ..., a[j])</code>。")],
    sample="输入：\n5\n1 1 2 3 1\n\n输出：\n12",
    hint=[
        "看到所有子区间 (i, j) 上与 <code>max(a[i..j])</code> 相关的不等式，第一步建<b>大根笛卡尔树</b>！对每个节点 u（子树区间 [L, R]），所有跨越 u 的点对 i ∈ [L, u], j ∈ [u, R] 的区间最大值全部固定等于 <code>a[u]</code>。",
        "不等式化为 <code>a[i] × a[j] ≤ a[u]</code>，即 <code>a[j] ≤ ⌊a[u] / a[i]⌋</code>。用<b>启发式分治</b>枚举 [L, u] 与 [u, R] 中较短的那一侧，对每个点产生一个「查询另一侧区间内 ≤ ⌊a[u] / a[x]⌋ 的元素个数」的静态二维数点询问，最后离线用一棵树状数组统一扫描回答！",
    ],
    idea=[
        "用单调递减栈 O(n) 建出大根笛卡尔树，并通过非递归后序/双栈求出每个节点 u 管辖的子树区间 <code>[L[u], R[u]]</code>。",
        "对每个节点 u 统计满足 <code>i ∈ [L[u], u], j ∈ [u, R[u]]</code> 且 <code>a[i] × a[j] ≤ a[u]</code> 的点对（注意 <code>i = u, j = u</code> 恰好覆盖单点区间，且在 <code>a[u] == 1</code> 时合法）：",
        "启发式选短侧：若 <code>u - L[u] ≤ R[u] - u</code>，枚举 <code>i ∈ [L[u], u]</code>，在 <code>[u, R[u]]</code> 内查询 <code>≤ a[u] / a[i]</code> 的元素个数；否则枚举 <code>j ∈ [u, R[u]]</code>，在 <code>[L[u], u]</code> 内查询 <code>≤ a[u] / a[j]</code> 的元素个数。",
        "将每个区间查询 <code>[ql, qr]</code> 拆成两个前缀查询 <code>+(qr, lim)</code> 与 <code>-(ql - 1, lim)</code>。预先把 <code>a[1..n]</code> 离散化为 <code>vals[1..m]</code>，对限制值 <code>lim</code> 用 <code>upper_bound</code> 转为离散上界 <code>idx</code> 后挂载到对应前缀桶 <code>qs[pos]</code> 中。",
        "最后从左到右扫描 <code>p = 1..n</code>，把 <code>rk[p]</code> 插入树状数组，并回答挂载在位置 p 的全部离线询问。总查询数 O(n log n)，总时间复杂度 O(n log^2 n)，空间 O(n log n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

int a[MAXN], rk[MAXN], ls[MAXN], rs[MAXN], stk[MAXN];
int L[MAXN], R[MAXN];
int bit[MAXN], m_val;

inline void bit_add(int i, int v) {
    for (; i <= m_val; i += i & -i) bit[i] += v;
}

inline int bit_sum(int i) {
    int s = 0;
    for (; i > 0; i -= i & -i) s += bit[i];
    return s;
}

struct Query {
    int idx;
    int8_t sgn;
};

vector<Query> qs[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> vals(n);
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        vals[i - 1] = a[i];
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    m_val = (int)vals.size();
    for (int i = 1; i <= n; ++i) {
        rk[i] = (int)(lower_bound(vals.begin(), vals.end(), a[i]) - vals.begin()) + 1;
    }

    // 单调递减栈建大根笛卡尔树
    int top = 0;
    for (int i = 1; i <= n; ++i) {
        int k = top;
        while (k && a[stk[k]] < a[i]) --k;
        if (k) rs[stk[k]] = i;
        if (k < top) ls[i] = stk[k + 1];
        stk[top = k + 1] = i;
    }
    int root = stk[1];

    // 显式栈求出每个节点的管辖区间 [L[u], R[u]]
    vector<int> order;
    order.reserve(n);
    vector<int> st = {root};
    while (!st.empty()) {
        int u = st.back();
        st.pop_back();
        order.push_back(u);
        if (ls[u]) st.push_back(ls[u]);
        if (rs[u]) st.push_back(rs[u]);
    }
    for (int t = (int)order.size() - 1; t >= 0; --t) {
        int u = order[t];
        L[u] = ls[u] ? L[ls[u]] : u;
        R[u] = rs[u] ? R[rs[u]] : u;
    }

    // 笛卡尔树启发式分治生成离线前缀询问
    auto add_query = [&](int ql, int qr, int lim) {
        int idx = (int)(upper_bound(vals.begin(), vals.end(), lim) - vals.begin());
        if (idx == 0) return;
        qs[qr].push_back({idx, 1});
        if (ql > 1) qs[ql - 1].push_back({idx, -1});
    };

    for (int u = 1; u <= n; ++u) {
        if (u - L[u] <= R[u] - u) {
            for (int i = L[u]; i <= u; ++i) {
                add_query(u, R[u], a[u] / a[i]);
            }
        } else {
            for (int j = u; j <= R[u]; ++j) {
                add_query(L[u], u, a[u] / a[j]);
            }
        }
    }

    long long ans = 0;
    for (int p = 1; p <= n; ++p) {
        bit_add(rk[p], 1);
        for (const auto &q : qs[p]) {
            ans += q.sgn * bit_sum(q.idx);
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("while (k && a[stk[k]] < a[i]) --k;", "大根笛卡尔树维护单调递减栈；严格 < 保证相等元素时左侧作祖先，各节点支配区间不重不漏。"),
        ("if (u - L[u] <= R[u] - u)", "启发式枚举短侧保证每个元素至多被枚举 log n 次，同时两端都包含 u 本身，自然计入 (u, u) 点对。"),
        ("qs[qr].push_back({idx, 1}); if (ql > 1) qs[ql - 1].push_back({idx, -1});", "把静态区间二维数点拆成离线前缀差分，只需一棵一维树状数组即可解决，无需在线主席树。"),
    ],
    pitfalls=[
        "漏算单点区间 (u, u) 或重复算了两次 (u, u)：当左侧为 [L, u]、右侧为 [u, R] 时，不管枚举哪一侧，(u, u) 都恰好被统计 1 次。",
        "答案可达 n(n+1)/2 ≈ 5×10^9，必须用 long long 存 ans。",
        "对单链退化笛卡尔树使用深递归求 [L, R] 可能导致栈溢出，改用逆序拓扑（显式栈）绝对安全。",
    ],
)

LESSONS = [LESSON(
    103, "笛卡尔树、归并树与划分树",
    "掌握单调栈 O(n) 构造笛卡尔树及其区间支配分治，对比归并树与划分树在静态区间排名与第 k 小上的实现与复杂度权衡。",
    75, ["笛卡尔树", "归并树", "划分树"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 笛卡尔树", "OI Wiki · 划分树", "《算法竞赛进阶指南》数据结构综合应用"],
)]
