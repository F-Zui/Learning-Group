# -*- coding: utf-8 -*-
"""第 104 节 · 有旋 Treap 与 FHQ-Treap（无旋 Treap）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P("普通二叉搜索树（BST）在有序输入下会退化成 O(n) 单链，而 STL 的 <code>set</code> / <code>multiset</code> 不暴露子树大小 <code>sz</code>，无法在 O(log n) 内查第 k 小、查排名或翻转任意区间。"))
SEC.append(P("Treap（Tree + Heap）为每个节点赋予随机优先级 <code>pri</code>，让树在关键字 <code>val</code> 上满足 BST、在 <code>pri</code> 上满足堆序，将树高稳定在期望 O(log n)。本节按主题依次展开<b>权值 FHQ-Treap（无旋 Treap）</b>、<b>有旋 Treap（计数压缩应对 10<sup>6</sup> 操作）</b>以及<b>序列 FHQ-Treap（按排名分裂做区间翻转）</b>。"))
SEC.append(Q("Treap 用随机优先级消除最坏输入：FHQ-Treap 靠 split 与 merge 通吃权值维护、区间翻转与可持久化，有旋 Treap 靠左右旋 + cnt 压缩换取更低常数。"))

# ==================================================================
# 主题一：Treap 与无旋 FHQ-Treap（权值平衡树）
# ==================================================================
SEC.append(INTRO(
    "Treap 与 FHQ-Treap：随机优先级的无旋平衡树",
    what=[P("每个节点同时维护真实关键字 <code>val[u]</code>（满足 BST 序）与由 <code>mt19937</code> 生成的随机优先级 <code>pri[u]</code>（满足大根堆序）。FHQ-Treap（无旋 Treap）完全放弃旋转操作，仅靠<b>按值分裂 <code>split_val</code></b> 与<b>合并 <code>merge</code></b> 两个递归函数完成全部维护。")],
    can=[L([
        "期望 O(log n) 支持动态插入、删除单个重复元素、查排名、查第 k 小、查前驱与后继；",
        "无需维护父指针与复杂旋转讨论，代码不足 60 行，且天然支持可持久化；",
        "将分裂条件换为子树大小即可无缝切换至序列区间维护。",
    ])],
    frame=[
        C("struct Node {\n"
          "    int ls, rs;          // 左右儿子下标（0 表示空节点）\n"
          "    int val, sz;         // 节点权值、子树节点总数\n"
          "    unsigned int pri;    // 随机优先级（务必用 mt19937 生成）\n"
          "};", "FHQ-Treap 节点定义"),
        DIAG("btree", cap="按值 k=25 分裂（split_val）前的 Treap 结构（格式：val|pri）",
             root={"t": "20|91", "kids": [
                 {"t": "10|42", "e": "L", "kids": [
                     {"t": "5|18", "e": "L"},
                     {"t": "15|30", "e": "R"},
                 ]},
                 {"t": "30|65", "e": "R", "kids": [
                     {"t": "22|50", "e": "L"},
                     {"t": "40|27", "e": "R"},
                 ]},
             ]},
             note="split_val(root, 25)：20<=25 归入左树 x，递归拆右子树 30|65；30>25 归入右树 y，其左儿子 22<=25 挂回 20 的右儿子；最终 x={5,10,15,20,22}，y={30,40}。"),
        T(["操作", "split / merge 组合写法", "注意事项"], [
            ["1 插入 v", "split(root, v, x, y); merge(merge(x, node(v)), y)", "顺序必须是 x, node, y"],
            ["2 删一个 v", "拆出 ==v 的子树 y，令 y = merge(ls[y], rs[y])", "加 if(y) 防止删不存在值越界"],
            ["3 查 v 排名", "split(root, v - 1, x, y); ans = sz[x] + 1; merge(x, y)", "查完务必 merge 回 root"],
            ["4 查第 k 小", "迭代沿 sz[ls] 走 kth(root, k)", "无需 split，常数更小"],
            ["5 查 v 前驱", "split(root, v - 1, x, y); kth(x, sz[x]); merge(x, y)", "左树最大值即第 sz[x] 小"],
            ["6 查 v 后继", "split(root, v, x, y); kth(y, 1); merge(x, y)", "右树最小值即第 1 小"],
        ]),
    ],
    cover="覆盖：Treap 双不变量 / 按值分裂图 / 6 操作速查表",
    think=[
        ("如果直接用 C++ 的 rand() 生成优先级 pri，在 Windows 评测机上会出什么问题？",
         "结论：在 Windows（MinGW）环境下极易触发大量优先级冲突，导致树高退化甚至超时。理由：Windows 下 RAND_MAX 只有 32767（15 位），当节点数达到 10^5 时，平均每个优先级都会出现 3 次以上重复，破坏「优先级互异」的随机性假设。常见错路：只写 srand(time(0)) 搭配 rand()，正确做法应统一使用 32 位无符号随机数引擎 mt19937，或手写 xorshift32。"),
    ],
))

SEC.append(DERIVE(
    "为什么随机优先级 + split/merge 能保持期望 O(log n) 树高",
    [P("问题：不维护严格高度差或红黑颜色，仅靠随机优先级与分裂合并，怎样保证树既不破坏 BST/堆不变量，又不会在有序输入下退化？")],
    [("第一步：split 与 merge 天然维持双重不变量",
      [P("<code>split_val(u, k, x, y)</code> 中，若 <code>val[u] ≤ k</code> 则 u 与整个左子树归入 x 并递归拆 <code>rs[u]</code>，反之归入 y 并递归拆 <code>ls[u]</code>——仅把更深后代提升到空儿子位，堆序与 BST 序均严格保持。<code>merge(x, y)</code> 要求 x 全体在 y 左侧，比较 <code>pri[x]</code> 与 <code>pri[y]</code> 让大者做根并递归合并内侧子树，中序恰好为 x 拼 y。")],
      [P("验证：只要节点集合和互异的随机优先级确定，整棵 Treap 形态唯一等价于「按 <code>pri</code> 降序依次插入普通 BST」，与真实输入顺序完全无关。")]),
     ("第二步：指示变量证明期望深度严格小于 2 ln n",
      [P("将节点按权值排成 v<sub>1</sub>, ..., v<sub>n</sub>。在等价的按 <code>pri</code> 降序插入视角下，v<sub>i</sub> 是 v<sub>j</sub> 的祖先当且仅当 v<sub>i</sub> 是下标区间 [min(i,j), max(i,j)] 内 <code>pri</code> 最大者，概率恰为 <code>1 / (|j - i| + 1)</code>。"),
       T(["分析对象", "数学表达式与结论"], [
           ["v_i 是 v_j 祖先的概率", "P(i 祖先 j) = 1 / (|j - i| + 1)"],
           ["节点 v_j 的期望深度", "E[depth(j)] = Σ_{i!=j} 1 / (|j - i| + 1) &lt; 2 H_n ≈ 2 ln n"],
           ["split / merge 单次耗时", "每次递归下降一层，期望访问节点数 O(log n)"],
       ])],
      [P("验证：n = 10<sup>5</sup> 时 2 ln n ≈ 23，绝大多数操作仅递归 20~35 层，不会退化。")])],
    [P("结论：高质量随机优先级 + <code>split</code>/<code>merge</code> 保证任意输入下 Treap 期望深度为 O(log n)，全部单次操作期望耗时 O(log n)。")],
    cover="覆盖：split-merge 不变量 / 期望树高 O(log n) 证明",
    think=[
        ("为什么 FHQ-Treap 的 merge(x, y) 必须满足「x 树全部元素在 y 树之前」这一前提？",
         "结论：不满足该前提直接 merge 会彻底破坏 BST 的中序有序性，导致后续查询全部错乱。理由：merge 内部完全不比较 val，只按 pri 决定谁当根，并且把 x 始终压在左侧分支、y 始终压在右侧分支，从而保证合并后的中序遍历严格等于「x 的中序」拼接「y 的中序」。常见错路：在写代码时手滑把 merge(x, y) 写成 merge(y, x)，会导致序列或值域顺序反转。"),
    ],
))

SEC.append(WALK(
    "FHQ-Treap 实现普通平衡树：只用 split 与 merge 完成 6 种动态查询",
    [P('例题 · 【模板】普通平衡树 · <a href="https://www.luogu.com.cn/problem/P3369" target="_blank" rel="noopener">洛谷 P3369</a> <span class="badge diff">提高+</span> —— 维护可重整数集，n ≤ 10<sup>5</sup> 次操作（|x| ≤ 10<sup>7</sup>），支持插删、查排名、查第 k 小、查前驱与后继。'),
     C("输入：\n10\n1 106465\n4 1\n1 317721\n1 460929\n1 644985\n1 84185\n1 89851\n6 81968\n1 492737\n5 493598\n\n输出：\n106465\n84185\n492737", "样例")],
    [("① 核心原子：split_val 与 merge",
      [P("每个重复元素独立占一节点，省去 <code>cnt</code> 分类讨论；每次改动左右儿子后必须立刻 <code>push_up(u)</code> 维护子树大小。"),
       C("void split_val(int u, int k, int &x, int &y) {\n"
         "    if (!u) { x = y = 0; return; }\n"
         "    if (tr[u].val <= k) { x = u; split_val(tr[u].rs, k, tr[u].rs, y); }\n"
         "    else { y = u; split_val(tr[u].ls, k, x, tr[u].ls); }\n"
         "    push_up(u);\n"
         "}\n"
         "int merge(int x, int y) {\n"
         "    if (!x || !y) return x | y;\n"
         "    if (tr[x].pri > tr[y].pri) {\n"
         "        tr[x].rs = merge(tr[x].rs, y); push_up(x); return x;\n"
         "    } else {\n"
         "        tr[y].ls = merge(x, tr[y].ls); push_up(y); return y;\n"
         "    }\n"
         "}", "按值分裂与无旋合并"),
       DIAG("flow", cap="FHQ-Treap merge(x, y) 执行流程图", items=[
           "输入两棵 Treap 根 x, y（要求 x 全在 y 左侧）",
           {"q": "x == 0 或 y == 0？", "yes": "直接返回 x | y", "no": "进入优先级比较"},
           {"q": "tr[x].pri > tr[y].pri？", "yes": "x 做根：tr[x].rs = merge(tr[x].rs, y); push_up(x); return x", "no": "y 做根：tr[y].ls = merge(x, tr[y].ls); push_up(y); return y"},
       ])],
      [P("分裂条件用 <code>&lt;= k</code>，查前驱按 <code>k - 1</code> 分裂取左树最大，查后继按 <code>k</code> 分裂取右树最小，接口完全统一。")]),
     ("② 删除单个重复值与查询后合回",
      [P("删除单个 v 需两次分裂拆出全等于 v 的子树 y，只抛弃 y 的根（<code>y = merge(tr[y].ls, tr[y].rs)</code>）再拼回；所有通过 <code>split_val</code> 完成的查询，查完必须 <code>root = merge(x, y)</code> 还原整棵树。"),
       C("void erase_val(int v) {\n"
         "    int x, y, z;\n"
         "    split_val(root, v, x, z);\n"
         "    split_val(x, v - 1, x, y);\n"
         "    if (y) y = merge(tr[y].ls, tr[y].rs);\n"
         "    root = merge(merge(x, y), z);\n"
         "}", "仅删除一个值为 v 的节点")],
      [P("<code>split_val</code> 直接改动了树中指针，任何查询漏掉 <code>root = merge(x, y)</code> 都会让树永久裂成两半。")]),
     ("③ 完整程序",
      [P("可直接提交洛谷 P3369 的完整 C++17 代码："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Node {
    int ls, rs;
    int val, sz;
    unsigned int pri;
} tr[MAXN];

int root = 0, tot = 0;
mt19937 rng(20261228u);

inline void push_up(int u) {
    tr[u].sz = tr[tr[u].ls].sz + tr[tr[u].rs].sz + 1;
}

inline int new_node(int v) {
    ++tot;
    tr[tot] = {0, 0, v, 1, rng()};
    return tot;
}

void split_val(int u, int k, int &x, int &y) {
    if (!u) { x = y = 0; return; }
    if (tr[u].val <= k) {
        x = u;
        split_val(tr[u].rs, k, tr[u].rs, y);
    } else {
        y = u;
        split_val(tr[u].ls, k, x, tr[u].ls);
    }
    push_up(u);
}

int merge(int x, int y) {
    if (!x || !y) return x | y;
    if (tr[x].pri > tr[y].pri) {
        tr[x].rs = merge(tr[x].rs, y);
        push_up(x);
        return x;
    } else {
        tr[y].ls = merge(x, tr[y].ls);
        push_up(y);
        return y;
    }
}

int kth(int u, int k) {
    while (u) {
        int lsz = tr[tr[u].ls].sz;
        if (k <= lsz) u = tr[u].ls;
        else if (k == lsz + 1) return tr[u].val;
        else { k -= lsz + 1; u = tr[u].rs; }
    }
    return 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    while (n--) {
        int opt, v;
        cin >> opt >> v;
        int x, y, z;
        if (opt == 1) {
            split_val(root, v, x, y);
            root = merge(merge(x, new_node(v)), y);
        } else if (opt == 2) {
            split_val(root, v, x, z);
            split_val(x, v - 1, x, y);
            if (y) y = merge(tr[y].ls, tr[y].rs);
            root = merge(merge(x, y), z);
        } else if (opt == 3) {
            split_val(root, v - 1, x, y);
            cout << tr[x].sz + 1 << '\n';
            root = merge(x, y);
        } else if (opt == 4) {
            cout << kth(root, v) << '\n';
        } else if (opt == 5) {
            split_val(root, v - 1, x, y);
            cout << kth(x, tr[x].sz) << '\n';
            root = merge(x, y);
        } else if (opt == 6) {
            split_val(root, v, x, y);
            cout << kth(y, 1) << '\n';
            root = merge(x, y);
        }
    }
    return 0;
}''', "洛谷 P3369 · FHQ-Treap 完整代码")],
      [P("期望时间 O(n log n)，空间 O(n)。样例三次输出依次为 106465、84185、492737。")])],
    [P("竞赛用法：常规动态平衡树优先写 FHQ-Treap，不足 60 行且无旋转细节；若题目不保证前驱/后继必存在，调用 <code>kth</code> 前需判 <code>x</code> 或 <code>y</code> 非空。")],
    cover="覆盖：洛谷 P3369 / FHQ-Treap 权值平衡树",
    tags=["模型：权值 FHQ-Treap", "期望 O(n log n)", "坑：查询后忘 merge"],
    think=[
        ("在 erase_val(v) 中，为什么不能直接把整棵 y 子树扔掉，而要写成 y = merge(tr[y].ls, tr[y].rs)？",
         "结论：直接扔掉 y 会把集合里所有等于 v 的重复元素一次性全删光，而题目只要求删除其中一个。理由：按 v 和 v-1 两次分裂后，y 子树里所有节点权值都等于 v，数量可能大于 1；merge(ls[y], rs[y]) 只剥离了根节点 y 自己，其余等于 v 的节点全部被重新合并保留下来。常见错路：删点时直接 root = merge(x, z)，在有重复元素的测试点必定 WA。"),
    ],
))

# ==================================================================
# 主题二：有旋 Treap（计数压缩应对 10^6 强制在线）
# ==================================================================
SEC.append(INTRO(
    "有旋 Treap：单旋修复堆序与 cnt 计数压缩",
    what=[P("经典有旋 Treap 将相同权值合并到同一节点的 <code>cnt</code> 字段，通过单旋 <code>rotate(u, d)</code> 局部维护堆序：插入时若子优先级更大就向上旋，删除双儿子节点时把优先级更大的儿子旋上来、当前节点下沉至单儿子/叶子再摘除。")],
    can=[L([
        "排名、第 k 小、前驱、后继全部是纯迭代只读查询，不修改树结构；",
        "面对 m = 10<sup>6</sup> 强制在线与大量重复值时，常数与内存占用明显优于无旋 Treap；",
        "局限：无法直接提取任意序列区间做翻转，也不支持可持久化。",
    ])],
    frame=[
        C("struct Node { int ch[2]; int val, cnt, sz; unsigned int pri; };\n"
          "void rotate(int &u, int d) { // d=0 左旋提右儿，d=1 右旋提左儿\n"
          "    int k = tr[u].ch[d ^ 1];\n"
          "    tr[u].ch[d ^ 1] = tr[k].ch[d]; tr[k].ch[d] = u;\n"
          "    push_up(u); push_up(k); u = k;\n"
          "}", "统一左右旋与 cnt 节点骨架"),
    ],
    cover="覆盖：有旋 Treap 旋转语义 / cnt 压缩 / 适用边界",
))

SEC.append(WALK(
    "用法 · 有旋 Treap：zig/zag 单旋与值计数压缩应对 10^6 强制在线",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P6136" target="_blank" rel="noopener">洛谷 P6136 【模板】普通平衡树（数据加强版）</a> <span class="badge diff">提高+</span> —— n ≤ 10<sup>5</sup> 初始数、m ≤ 10<sup>6</sup> 次强制在线操作（参数异或 <code>last</code>），输出所有查询答案异或和。'),
     C("输入：\n6 7\n1 1 4 5 1 4\n2 1\n1 9\n4 1\n5 8\n3 13\n6 7\n1 4\n\n输出：\n6", "样例（强制在线异或加密）")],
    [("① 统一左右旋 rotate(int &u, int d)",
      [P("用 <code>ch[u][0/1]</code> 合并左旋（<code>d = 0</code> 提右儿）与右旋（<code>d = 1</code> 提左儿），旋转后先 <code>push_up(u)</code> 再 <code>push_up(k)</code>。"),
       C("void rotate(int &u, int d) {\n"
         "    int k = tr[u].ch[d ^ 1];\n"
         "    tr[u].ch[d ^ 1] = tr[k].ch[d];\n"
         "    tr[k].ch[d] = u;\n"
         "    push_up(u);\n"
         "    push_up(k);\n"
         "    u = k;\n"
         "}", "统一左右旋（zig / zag）")],
      [P("旋转后原根 u 变为新根 k 的儿子，必须先更新儿子 u 的 <code>sz</code> 再更新父 k，反序会导致 <code>sz[k]</code> 错乱。")]),
     ("② 插入上浮与删除下沉",
      [P("插入遇到相同权值直接 <code>++cnt</code>，否则递归回溯修复堆序；删除双儿子节点时把 <code>pri</code> 更大的儿子旋上来，让待删节点继续下沉直至可直接摘除。"),
       C("void insert_val(int &u, int v) {\n"
         "    if (!u) { u = new_node(v); return; }\n"
         "    if (tr[u].val == v) { ++tr[u].cnt; push_up(u); return; }\n"
         "    int d = (v > tr[u].val);\n"
         "    insert_val(tr[u].ch[d], v);\n"
         "    if (tr[tr[u].ch[d]].pri > tr[u].pri) rotate(u, d ^ 1);\n"
         "    push_up(u);\n"
         "}\n"
         "void erase_val(int &u, int v) {\n"
         "    if (!u) return;\n"
         "    if (tr[u].val == v) {\n"
         "        if (tr[u].cnt > 1) { --tr[u].cnt; push_up(u); return; }\n"
         "        if (!tr[u].ch[0] || !tr[u].ch[1]) { u = tr[u].ch[0] | tr[u].ch[1]; return; }\n"
         "        int d = (tr[tr[u].ch[0]].pri > tr[tr[u].ch[1]].pri) ? 1 : 0;\n"
         "        rotate(u, d); erase_val(tr[u].ch[d], v);\n"
         "    } else erase_val(tr[u].ch[v > tr[u].val], v);\n"
         "    push_up(u);\n"
         "}", "有旋 Treap 插入与删除")],
      [P("把 <code>pri</code> 更大的儿子旋上来可保证新根优先级高于另一侧兄弟，局部堆序立即恢复。")]),
     ("③ 只读迭代查询与完整程序",
      [P("四类查询全为纯迭代只读遍历，稳定通过洛谷 P6136："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1100005;

struct Node {
    int ch[2];
    int val, cnt, sz;
    unsigned int pri;
} tr[MAXN];

int root = 0, tot = 0;
mt19937 rng(20261228u);

inline void push_up(int u) {
    tr[u].sz = tr[tr[u].ch[0]].sz + tr[tr[u].ch[1]].sz + tr[u].cnt;
}

inline int new_node(int v) {
    ++tot;
    tr[tot] = {{0, 0}, v, 1, 1, rng()};
    return tot;
}

inline void rotate(int &u, int d) {
    int k = tr[u].ch[d ^ 1];
    tr[u].ch[d ^ 1] = tr[k].ch[d];
    tr[k].ch[d] = u;
    push_up(u);
    push_up(k);
    u = k;
}

void insert_val(int &u, int v) {
    if (!u) { u = new_node(v); return; }
    if (tr[u].val == v) { ++tr[u].cnt; push_up(u); return; }
    int d = (v > tr[u].val);
    insert_val(tr[u].ch[d], v);
    if (tr[tr[u].ch[d]].pri > tr[u].pri) rotate(u, d ^ 1);
    push_up(u);
}

void erase_val(int &u, int v) {
    if (!u) return;
    if (tr[u].val == v) {
        if (tr[u].cnt > 1) { --tr[u].cnt; push_up(u); return; }
        if (!tr[u].ch[0] || !tr[u].ch[1]) {
            u = tr[u].ch[0] | tr[u].ch[1];
            return;
        }
        int d = (tr[tr[u].ch[0]].pri > tr[tr[u].ch[1]].pri) ? 1 : 0;
        rotate(u, d);
        erase_val(tr[u].ch[d], v);
    } else {
        erase_val(tr[u].ch[v > tr[u].val], v);
    }
    push_up(u);
}

int get_rank(int v) {
    int u = root, res = 1;
    while (u) {
        if (v <= tr[u].val) u = tr[u].ch[0];
        else { res += tr[tr[u].ch[0]].sz + tr[u].cnt; u = tr[u].ch[1]; }
    }
    return res;
}

int get_kth(int k) {
    int u = root;
    while (u) {
        int lsz = tr[tr[u].ch[0]].sz;
        if (k <= lsz) u = tr[u].ch[0];
        else if (k <= lsz + tr[u].cnt) return tr[u].val;
        else { k -= lsz + tr[u].cnt; u = tr[u].ch[1]; }
    }
    return 0;
}

int get_prev(int v) {
    int u = root, ans = INT_MIN;
    while (u) {
        if (tr[u].val < v) { ans = tr[u].val; u = tr[u].ch[1]; }
        else u = tr[u].ch[0];
    }
    return ans;
}

int get_next(int v) {
    int u = root, ans = INT_MAX;
    while (u) {
        if (tr[u].val > v) { ans = tr[u].val; u = tr[u].ch[0]; }
        else u = tr[u].ch[1];
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    for (int i = 0; i < n; ++i) {
        int a;
        cin >> a;
        insert_val(root, a);
    }
    int last = 0, xr = 0;
    while (m--) {
        int opt, x;
        cin >> opt >> x;
        x ^= last;
        if (opt == 1) insert_val(root, x);
        else if (opt == 2) erase_val(root, x);
        else {
            if (opt == 3) last = get_rank(x);
            else if (opt == 4) last = get_kth(x);
            else if (opt == 5) last = get_prev(x);
            else last = get_next(x);
            xr ^= last;
        }
    }
    cout << xr << '\n';
    return 0;
}''', "洛谷 P6136 · 有旋 Treap 完整代码")],
      [P("即使查询的 x 不在集合中，<code>get_rank</code> 严格累加所有小于 x 的节点个数再加 1，结果完全准确；期望时间 O((n + m) log n)。")])],
    [P("竞赛用法：纯权值平衡树且操作数达 10<sup>6</sup> 卡常时，有旋 Treap 的只读查询与 <code>cnt</code> 压缩优势明显。")],
    cover="覆盖：有旋 Treap 旋转与计数压缩 / 洛谷 P6136",
    tags=["模型：有旋 Treap", "O((n+m) log n)", "坑：强制在线异或与 cnt"],
    think=[
        ("有旋 Treap 的 get_rank(v) 里，遇到 v == tr[u].val 时为什么不能直接 return res + sz[ch[u][0]]，而是写成 v <= tr[u].val 继续向左走？",
         "结论：实际上有 cnt 合并时全树权值互异，遇到 v == tr[u].val 直接返回 res + tr[tr[u].ch[0]].sz 也是正确的；但写成 v <= tr[u].val 向左走更通用。理由：一旦以后遇到没有合并 cnt、允许相同权值分散在多节点的树，提前返回会漏掉左子树中可能存在的更小或相等节点，而统一向左走能自然退化到空节点并累加所有严格小于 v 的元素个数。常见错路：在有重复节点但未合并 cnt 的 BST 里遇到相等就直接返回，导致排名偏大。"),
    ],
))

# ==================================================================
# 主题三：序列 FHQ-Treap（按排名分裂与区间翻转）
# ==================================================================
SEC.append(INTRO(
    "序列 FHQ-Treap：按子树大小分裂与区间翻转懒标记",
    what=[P("将树的中序遍历直接对应为动态数组下标，把 <code>split_val</code> 替换为按子树大小切分的 <code>split_sz(u, k, x, y)</code>（前 k 个归 x，其余归 y），并给节点挂翻转懒标记 <code>rev</code>。")],
    can=[L([
        "O(log n) 提取任意闭区间 <code>[l, r]</code>，无需双哨兵节点；",
        "支持区间翻转、区间平移/剪切粘贴、任意位置批量插删与区间统计；",
        "与权值 FHQ-Treap 共享几乎相同的 <code>merge</code> 骨架，极易迁移。",
    ])],
    frame=[
        C("int x, y, z;\n"
          "split_sz(root, r, x, z);       // 先切出前 r 个\n"
          "split_sz(x, l - 1, x, y);      // 再切出 [l, r] 到 y\n"
          "apply_rev(y);                  // 翻转标记打在 y 根上\n"
          "root = merge(merge(x, y), z);  // 三段依次拼回", "三段拆合提取 [l, r] 模板（push_down 必写于 split_sz / merge / inorder）"),
    ],
    cover="覆盖：按排名分裂 / 三段拆合 / push_down 三处必写",
))

SEC.append(WALK(
    "用法 · FHQ-Treap 按排名分裂：维护序列与区间翻转懒标记",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3391" target="_blank" rel="noopener">洛谷 P3391 【模板】文艺平衡树</a> <span class="badge diff">提高+</span> —— 初始排列 1..n（n, m ≤ 10<sup>5</sup>），执行 m 次区间 [l, r] 翻转后输出最终序列。'),
     C("输入：\n5 3\n1 3\n1 3\n1 4\n\n输出：\n4 3 2 1 5", "样例")],
    [("① 翻转懒标记 push_down 与按排名分裂 split_sz",
      [P("打标记 <code>apply_rev(u)</code> 时立即交换左右儿子并翻转 <code>rev[u] ^= 1</code>；凡进入左右儿子前（<code>split_sz</code>、<code>merge</code>、<code>inorder</code>）必须先调用 <code>push_down(u)</code>。"),
       C("inline void apply_rev(int u) {\n"
         "    if (!u) return;\n"
         "    swap(tr[u].ls, tr[u].rs); tr[u].rev ^= 1;\n"
         "}\n"
         "inline void push_down(int u) {\n"
         "    if (tr[u].rev) { apply_rev(tr[u].ls); apply_rev(tr[u].rs); tr[u].rev = false; }\n"
         "}\n"
         "void split_sz(int u, int k, int &x, int &y) {\n"
         "    if (!u) { x = y = 0; return; }\n"
         "    push_down(u);\n"
         "    int lsz = tr[tr[u].ls].sz;\n"
         "    if (k <= lsz) { y = u; split_sz(tr[u].ls, k, x, tr[u].ls); }\n"
         "    else { x = u; split_sz(tr[u].rs, k - lsz - 1, tr[u].rs, y); }\n"
         "    push_up(u);\n"
         "}", "懒标记下放与按排名分裂")],
      [P("打标记时立即交换儿子语义更清晰：<code>rev[u] = 1</code> 仅代表「两个儿子的内部尚未翻」，配合 <code>push_down</code> 极不易漏。")]),
     ("② 先拆 r 再拆 l - 1 提取闭区间 [l, r]",
      [P("先按 <code>r</code> 切出前 r 个节点 <code>x</code>，再对 <code>x</code> 按 <code>l - 1</code> 切出目标区间 <code>y</code>，打翻转标记后三段合并回 <code>root</code>。"),
       C("int x, y, z;\n"
         "split_sz(root, r, x, z);\n"
         "split_sz(x, l - 1, x, y);\n"
         "apply_rev(y);\n"
         "root = merge(merge(x, y), z);", "提取区间 [l, r] 并打翻转标记")],
      [P("先拆 <code>r</code> 再对左树拆 <code>l - 1</code> 无需换算长度 <code>r - l + 1</code>，比先拆左端更不易错位。")]),
     ("③ 完整程序",
      [P("在 <code>merge</code> 与 <code>inorder</code> 中同样执行 <code>push_down</code>，稳定通过洛谷 P3391："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Node {
    int ls, rs;
    int val, sz;
    bool rev;
    unsigned int pri;
} tr[MAXN];

int root = 0, tot = 0;
mt19937 rng(20261228u);

inline void push_up(int u) {
    tr[u].sz = tr[tr[u].ls].sz + tr[tr[u].rs].sz + 1;
}

inline void apply_rev(int u) {
    if (!u) return;
    swap(tr[u].ls, tr[u].rs);
    tr[u].rev ^= 1;
}

inline void push_down(int u) {
    if (tr[u].rev) {
        apply_rev(tr[u].ls);
        apply_rev(tr[u].rs);
        tr[u].rev = false;
    }
}

void split_sz(int u, int k, int &x, int &y) {
    if (!u) { x = y = 0; return; }
    push_down(u);
    int lsz = tr[tr[u].ls].sz;
    if (k <= lsz) {
        y = u;
        split_sz(tr[u].ls, k, x, tr[u].ls);
    } else {
        x = u;
        split_sz(tr[u].rs, k - lsz - 1, tr[u].rs, y);
    }
    push_up(u);
}

int merge(int x, int y) {
    if (!x || !y) return x | y;
    if (tr[x].pri > tr[y].pri) {
        push_down(x);
        tr[x].rs = merge(tr[x].rs, y);
        push_up(x);
        return x;
    } else {
        push_down(y);
        tr[y].ls = merge(x, tr[y].ls);
        push_up(y);
        return y;
    }
}

void inorder(int u, vector<int> &out) {
    if (!u) return;
    push_down(u);
    inorder(tr[u].ls, out);
    out.push_back(tr[u].val);
    inorder(tr[u].rs, out);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= n; ++i) {
        tr[++tot] = {0, 0, i, 1, false, rng()};
        root = merge(root, tot);
    }
    while (m--) {
        int l, r;
        cin >> l >> r;
        int x, y, z;
        split_sz(root, r, x, z);
        split_sz(x, l - 1, x, y);
        apply_rev(y);
        root = merge(merge(x, y), z);
    }
    vector<int> ans;
    ans.reserve(n);
    inorder(root, ans);
    for (int i = 0; i < n; ++i) {
        if (i) cout << ' ';
        cout << ans[i];
    }
    cout << '\n';
    return 0;
}''', "洛谷 P3391 · FHQ-Treap 文艺平衡树完整代码")],
      [P("期望时间 O((n + m) log n)。样例依次变为 [3,2,1,4,5] → [1,2,3,4,5] → [4,3,2,1,5]。")])],
    [P("竞赛用法：面对「区间翻转」「剪切粘贴」「任意位置插删」，按排名分裂的 FHQ-Treap 无需哨兵且不涉及父指针，上手最快。")],
    cover="覆盖：FHQ-Treap 序列维护与区间翻转 / 洛谷 P3391",
    tags=["模型：序列 FHQ-Treap", "O((n+m) log n)", "坑：merge 忘 push_down"],
    think=[
        ("在文艺平衡树的 merge(x, y) 里，如果忘了写 push_down(x) 和 push_down(y)，只会在哪些情况下出错？",
         "结论：只要被合并的树根身上还挂着未下放的翻转标记，立刻就会把新并入的外部子树一起卷进旧的翻转操作里，导致答案完全错乱。理由：假如树 x 刚被打上 rev=1（表示 x 原有区间要翻转），紧接着 merge(x, y) 把 y 挂到 x 的右儿子而未先下放 rev，下次 push_down(x) 时就会把本不该翻转的 y 也一并翻转并换到左边。常见错路：只记得在 split 里写 push_down，漏掉了 merge 和最终 dfs 里的 push_down。"),
    ],
))

# 对比图
SEC.append(DIAG("compare", cap="有旋 Treap vs FHQ-Treap（无旋 Treap）选型对照",
                left=("有旋 Treap（zig / zag）", [
                    "靠左右旋局部修复堆序，重复元素可合并 cnt",
                    "查询操作只读不改树，常数小、内存更紧凑",
                    "无法直接提取任意区间，难以维护区间翻转",
                    "旋转修改多处指针，不支持直接可持久化",
                ]),
                right=("FHQ-Treap（split / merge）", [
                    "仅两个递归函数通吃全部增删查改，极不易写错",
                    "切换 split_val / split_sz 即可兼顾权值与序列",
                    "天然支持区间翻转、剪切粘贴与懒标记下放",
                    "每次只改一条根到叶的路径，可直接可持久化",
                ])))

# 易错与动手复现
SEC.append(WARN("写 Treap / FHQ-Treap 最容易犯的 4 个错", [
    "<b>错 1：split 查询后忘记把拆开的两棵树 merge 回 root。</b> 例如查完前驱 <code>split_val(root, v - 1, x, y)</code> 后直接输出答案却没写 <code>root = merge(x, y)</code>，树在第一次查询后就丢失了半边数据。",
    "<b>错 2：在 Windows 上用 <code>rand()</code> 当优先级。</b> <code>RAND_MAX = 32767</code> 会让 10^5 级数据严重冲突；务必用 <code>mt19937</code>（或 <code>mt19937_64</code>）且传固定种子方便复现调试。",
    "<b>错 3：<code>push_down</code> 漏写位置。</b> 序列 FHQ-Treap 必须在 <code>split_sz</code>、<code>merge</code>、最终 <code>inorder</code> 三处全部先 <code>push_down</code>，漏掉任意一处都会把新合并进来的节点卷入旧标记。",
    "<b>错 4：删除一个元素时把所有重复值全删了。</b> 不合并 <code>cnt</code> 时必须拆出全等于 v 的子树 y，只去掉 y 的根：<code>y = merge(tr[y].ls, tr[y].rs)</code>，再拼回 x 和 z。",
]))

SEC.append(REPRO(
    "合上页面，分别用 FHQ-Treap（60 行内）和有旋 Treap 默写一遍 P3369，并写一个基于 <code>vector</code> 的暴力程序随机生成 5000 组含大量重复元素的操作对拍。",
    "刻意把文艺平衡树 <code>merge</code> 中的 <code>push_down</code> 删掉，用 n = 6, m = 4 的随机翻转数据对拍，观察第一个触发 WA 的最小反例。",
))

# 数学补给
M = MATH("Treap 期望树高的精确推导与空间预算", [
    P("设 n 个节点按权值升序排列为 v_1 &lt; v_2 &lt; ... &lt; v_n，各自绑定独立连续均匀随机优先级 pri_i。定义一个指示随机变量 A_{i,j} = 1 当且仅当 v_i 是 v_j 的真祖先。"),
    P("因为 BST 性质要求 v_i 与 v_j 之间不存在任何节点落在二者分别所在的相反子树，所以 v_i 是 v_j 的祖先当且仅当在下标闭区间 [min(i, j), max(i, j)] 中，v_i 拥有最大的优先级。由于区间长度为 |j - i| + 1 且各点成为最大值的概率均等，故 E[A_{i,j}] = 1 / (|j - i| + 1)。"),
    P("由期望的线性性，节点 v_j 的期望深度为 E[depth(j)] = Σ_{i != j} E[A_{i,j}] = (H_j - 1) + (H_{n-j+1} - 1) &lt; 2 H_n - 2 ≈ 2 ln n ≈ 1.386 log_2 n。高概率分析（Chernoff 界）进一步保证：整棵树的最大深度超过 6 ln n 的概率小于 1 / n^2。"),
    P("空间估算：FHQ-Treap 单节点含 <code>ls, rs, val, sz, pri</code> 共 20 字节；若 n + m = 10^6（不合并 cnt），节点池约占 20 MB，远低于 128 MB / 256 MB 限制。"),
])

# 自测清单
CHECK = [
    "能不看代码讲清为什么「BST 性质 + 随机堆性质」能唯一确定树形并消除有序输入退化。",
    "能独立写出 FHQ-Treap 的 split_val、split_sz、merge 以及 6 种基本操作与区间翻转。",
    "能说明有旋 Treap 与 FHQ-Treap 在常数、重复元素处理、区间操作与可持久化上的各自边界。",
]

# 挑战题 1：P1486 [NOI2004] 郁闷的出纳员
CH1 = CH(
    "[NOI2004] 郁闷的出纳员", "P1486", "提高+", "https://www.luogu.com.cn/problem/P1486",
    [P("公司设定工资下界 min_wage，初始没有员工。接下来有 n ≤ 10^5 条命令：<code>I k</code> 新来一名初始工资为 k 的员工（若 k &lt; min_wage 则立刻离开且不计入离开人数）；<code>A k</code> 全员工资加 k；<code>S k</code> 全员工资减 k，之后所有工资严格低于 min_wage 的员工立刻离开并计入总数；<code>F k</code> 查询当前第 k <b>多</b>的工资（不足 k 人输出 -1）。最后输出因减薪离开的员工总数。")],
    sample="输入：\n9 10\nI 60\nI 70\nS 50\nF 2\nI 30\nS 15\nA 5\nF 1\nF 2\n\n输出：\n10\n20\n-1\n2",
    hint=[
        "全员统一加减工资不需要遍历整棵树，只需维护一个全局偏移量 <code>delta</code>。",
        "用 FHQ-Treap 维护「存储值 = 真实工资 - delta」；当全员减薪后，只需一次 <code>split_val</code> 就能把所有低于 <code>min_wage - delta</code> 的整棵子树直接切掉，统计其 <code>sz</code> 即可！",
    ],
    idea=[
        "维护全局增量 <code>delta</code>（真实工资 = 树中节点值 + <code>delta</code>）。",
        "<code>I k</code>：若 <code>k &lt; min_wage</code> 直接忽略（不计入 <code>left_cnt</code>）；否则向 FHQ-Treap 插入 <code>k - delta</code>。",
        "<code>A k</code>：<code>delta += k</code>。<code>S k</code>：<code>delta -= k</code>，然后以 <code>min_wage - delta - 1</code> 为阈值分裂整棵树，左树 <code>x</code> 全部不达标，令 <code>left_cnt += tr[x].sz</code> 并把 <code>root</code> 置为右树 <code>y</code>。",
        "<code>F k</code>：题目查第 k <b>大</b>，即第 <code>tr[root].sz - k + 1</code> 小，查出节点值后加上 <code>delta</code> 输出。",
        "复杂度：每次命令最多执行一次分裂合并，时间期望 O(n log n)，空间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Node {
    int ls, rs;
    int val, sz;
    unsigned int pri;
} tr[MAXN];

int root = 0, tot = 0;
mt19937 rng(20261228u);

inline void push_up(int u) {
    tr[u].sz = tr[tr[u].ls].sz + tr[tr[u].rs].sz + 1;
}

inline int new_node(int v) {
    ++tot;
    tr[tot] = {0, 0, v, 1, rng()};
    return tot;
}

void split_val(int u, int k, int &x, int &y) {
    if (!u) { x = y = 0; return; }
    if (tr[u].val <= k) {
        x = u;
        split_val(tr[u].rs, k, tr[u].rs, y);
    } else {
        y = u;
        split_val(tr[u].ls, k, x, tr[u].ls);
    }
    push_up(u);
}

int merge(int x, int y) {
    if (!x || !y) return x | y;
    if (tr[x].pri > tr[y].pri) {
        tr[x].rs = merge(tr[x].rs, y);
        push_up(x);
        return x;
    } else {
        tr[y].ls = merge(x, tr[y].ls);
        push_up(y);
        return y;
    }
}

int kth(int u, int k) {
    while (u) {
        int lsz = tr[tr[u].ls].sz;
        if (k <= lsz) u = tr[u].ls;
        else if (k == lsz + 1) return tr[u].val;
        else { k -= lsz + 1; u = tr[u].rs; }
    }
    return 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, min_wage;
    cin >> n >> min_wage;
    int delta = 0, left_cnt = 0;
    while (n--) {
        char op;
        int k;
        cin >> op >> k;
        if (op == 'I') {
            if (k < min_wage) continue;
            int x, y;
            split_val(root, k - delta, x, y);
            root = merge(merge(x, new_node(k - delta)), y);
        } else if (op == 'A') {
            delta += k;
        } else if (op == 'S') {
            delta -= k;
            int x, y;
            split_val(root, min_wage - delta - 1, x, y);
            left_cnt += tr[x].sz;
            root = y;
        } else if (op == 'F') {
            if (k > tr[root].sz) {
                cout << -1 << '\n';
            } else {
                cout << kth(root, tr[root].sz - k + 1) + delta << '\n';
            }
        }
    }
    cout << left_cnt << '\n';
    return 0;
}''',
    explain=[
        ("if (k < min_wage) continue;", "初始工资低于下界的员工直接跳过，不入树也不计入离开总数。"),
        ("split_val(root, min_wage - delta - 1, x, y);", "真实工资 val + delta < min_wage 等价于 val <= min_wage - delta - 1，一次分裂整批裁员。"),
        ("kth(root, tr[root].sz - k + 1) + delta", "把第 k 大转为第 sz - k + 1 小，再加回全局偏移量还原真实工资。"),
    ],
    pitfalls=[
        "误把初始工资低于 min_wage 的 I 操作也累加进 left_cnt，题目明确要求不计入。",
        "S 操作分裂阈值漏减 1：工资恰好等于 min_wage 的员工不会离开，因此阈值必须是 min_wage - delta - 1。",
        "F k 查询的是第 k 大而不是第 k 小，需用 sz - k + 1 转换。",
    ],
)

# 挑战题 2：P2286 [HNOI2004] 宠物收养场
CH2 = CH(
    "[HNOI2004] 宠物收养场", "P2286", "提高+", "https://www.luogu.com.cn/problem/P2286",
    [P("收养所按时间顺序发生 n ≤ 80000 个事件 (a, b)：a = 0 表示来了特点值为 b 的宠物，a = 1 表示来了希望领养特点值为 b 的顾客（0 ≤ b &lt; 2^31）。任意时刻所内只会剩余宠物或只剩余顾客（不会同时非空）。若新来者与所内剩余群体同类（或所内为空），则直接入所等待；否则在所内挑选特点值与 b 差值绝对值最小的匹配并一起离开（若距离相等则选特点值更小的那个），累加不满意程度 |y - b|。输出总不满意程度对 1000000 取模的结果。")],
    sample="输入：\n5\n0 2\n0 4\n1 3\n1 2\n1 5\n\n输出：\n3",
    hint=[
        "既然任意时刻所内只存一种对象，就只需要维护一棵平衡树和一个标志位 <code>cur_type</code>（0 代表树里全是宠物，1 代表树里全是顾客）。",
        "当异类到来时，用 FHQ-Treap 查 b 的前驱（&lt;= b 的最大值，含相等）和后继（&gt; b 的最小值），按规则比较二者与 b 的距离并删除胜出者。",
    ],
    idea=[
        "维护一棵 FHQ-Treap 和当前树内群体类型 <code>cur_type</code>。树为空时，直接令 <code>cur_type = a</code> 并插入 b。",
        "若 <code>a == cur_type</code>，直接把 b 插入树中。",
        "若 <code>a != cur_type</code>，按 b 分裂出 <code>x</code>（&lt;= b）和 <code>y</code>（&gt; b）：左树最大值 <code>lv</code> 是不大于 b 的最近值，右树最小值 <code>rv</code> 是大于 b 的最近值。",
        "比较 <code>b - lv</code> 与 <code>rv - b</code>（注意用 <code>long long</code> 防止 b 接近 2^31 时减法溢出）：若 <code>x</code> 非空且（<code>y</code> 为空或 <code>b - lv &lt;= rv - b</code>），选 <code>lv</code> 并删掉 <code>x</code> 中最右节点；否则选 <code>rv</code> 并删掉 <code>y</code> 中最左节点。",
        "时间复杂度期望 O(n log n)，空间 O(n)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 80005;
const long long MOD = 1000000;

struct Node {
    int ls, rs;
    long long val;
    int sz;
    unsigned int pri;
} tr[MAXN];

int root = 0, tot = 0;
mt19937 rng(20261228u);

inline void push_up(int u) {
    tr[u].sz = tr[tr[u].ls].sz + tr[tr[u].rs].sz + 1;
}

inline int new_node(long long v) {
    ++tot;
    tr[tot] = {0, 0, v, 1, rng()};
    return tot;
}

void split_val(int u, long long k, int &x, int &y) {
    if (!u) { x = y = 0; return; }
    if (tr[u].val <= k) {
        x = u;
        split_val(tr[u].rs, k, tr[u].rs, y);
    } else {
        y = u;
        split_val(tr[u].ls, k, x, tr[u].ls);
    }
    push_up(u);
}

int merge(int x, int y) {
    if (!x || !y) return x | y;
    if (tr[x].pri > tr[y].pri) {
        tr[x].rs = merge(tr[x].rs, y);
        push_up(x);
        return x;
    } else {
        tr[y].ls = merge(x, tr[y].ls);
        push_up(y);
        return y;
    }
}

long long get_min(int u) {
    while (tr[u].ls) u = tr[u].ls;
    return tr[u].val;
}

long long get_max(int u) {
    while (tr[u].rs) u = tr[u].rs;
    return tr[u].val;
}

void erase_one(int &rt, long long v) {
    int x, y, z;
    split_val(rt, v, x, z);
    split_val(x, v - 1, x, y);
    if (y) y = merge(tr[y].ls, tr[y].rs);
    rt = merge(merge(x, y), z);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    int cur_type = -1;
    long long ans = 0;
    while (n--) {
        int a;
        long long b;
        cin >> a >> b;
        if (root == 0 || cur_type == a) {
            cur_type = a;
            int x, y;
            split_val(root, b, x, y);
            root = merge(merge(x, new_node(b)), y);
        } else {
            int x, y;
            split_val(root, b, x, y);
            long long pick = 0;
            bool take_left = false;
            if (!y) {
                take_left = true;
            } else if (!x) {
                take_left = false;
            } else {
                long long lv = get_max(x), rv = get_min(y);
                take_left = (b - lv <= rv - b);
            }
            if (take_left) {
                pick = get_max(x);
                ans = (ans + (b - pick)) % MOD;
                root = merge(x, y);
                erase_one(root, pick);
            } else {
                pick = get_min(y);
                ans = (ans + (pick - b)) % MOD;
                root = merge(x, y);
                erase_one(root, pick);
            }
        }
    }
    cout << ans % MOD << '\n';
    return 0;
}''',
    explain=[
        ("if (root == 0 || cur_type == a)", "树为空时说明没有等待中的异类，重置 cur_type 并直接插入。"),
        ("take_left = (b - lv <= rv - b);", "距离相等时优先选择特点值更小的 lv，故此处必须写 <= 而不是 <。"),
        ("long long val;", "特点值 b 最大接近 2^31，用 64 位整数避免求差溢出。"),
    ],
    pitfalls=[
        "忽略「距离相同时选更小值」的平局规则，误写成 < 导致 WA。",
        "用 int 存特点值并在哨兵设为 INF=1e9 时导致差值溢出或哨兵被误选，直接按 x/y 是否为空判边界最安全。",
        "只在最终取模而未在累加时取模或未用 long long，可能导致中间结果溢出 32 位整数。",
    ],
)

LESSONS = [LESSON(
    104, "有旋 Treap 与 FHQ-Treap（无旋 Treap）",
    "用随机优先级把 BST 与堆合二为一：掌握有旋 Treap 的 zig/zag 旋转与 FHQ-Treap 的 split/merge 范式，解决权值排名与区间翻转问题。",
    80, ["Treap", "FHQ-Treap", "分裂合并"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · Treap", "《算法竞赛进阶指南》第 0x46 节 · 二叉查找树与平衡树"],
)]
