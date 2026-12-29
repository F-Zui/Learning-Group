# -*- coding: utf-8 -*-
"""第 80 节 · Link-Cut Tree（LCT 动态树）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "树链剖分能用线段树以 O(log<sup>2</sup> n) 处理静态树的路径修改与查询，但一旦题目允许"
    "<b>动态删边、加边（森林合并与分裂）以及换根</b>，静态 DFS 序立刻失效。本节介绍动态树的核心结构 "
    "<b>Link-Cut Tree（LCT）</b>：它放弃固定的重儿子划分，改用可随时切换的<b>实链剖分</b>，"
    "每条实链交给一棵按原树深度排序的 Splay 维护，从而在均摊 O(log n) 时间内同时支持链查询、链修改与动态连断边。"
    "（前置说明：本节辅助树依赖 Splay 旋转与区间翻转懒标记，若对双旋细节不熟可先查阅第 105 节《Splay 伸展树与文艺平衡树》。）"
))
SEC.append(Q("LCT 的全部威力只浓缩在两条结构约定里：实链用按深度排序的 Splay 维护，虚边始终「认父不认子」。"))

# ================================================================ 主题 1：实链剖分与辅助树
SEC.append(INTRO(
    "LCT 的核心结构：实链剖分与辅助树（Splay 森林）",
    what=[P(
        "<b>Link-Cut Tree（LCT）</b> 用于维护动态森林。对原森林中每个非叶子节点，最多选一条连向儿子的边作为<b>实边</b>，"
        "其余儿子连边为<b>虚边</b>；连续实边构成一条<b>实链</b>。LCT 为每条实链建立一棵 <b>Splay（辅助树）</b>，"
        "其<b>中序遍历顺序严格等于原树中该实链从浅到深的节点顺序</b>。不同 Splay 之间通过原树的虚边相连："
        "若某条实链的顶端节点（该 Splay 中序第一个点）在原树中的父亲是 <code>p</code>，则该 Splay 的根节点的 "
        "<code>fa</code> 指向 <code>p</code>，但 <code>p</code> 的左右儿子指针 <code>ch[p][0/1]</code> <b>不指向</b>该根——这就是「认父不认子」。"
    )],
    can=[L([
        "<b>动态结构操作</b>：<code>link(x, y)</code> 连边、<code>cut(x, y)</code> 删边、<code>makeRoot(x)</code> 换根、<code>findRoot(x)</code> 判连通，均摊时间 O(log n)；",
        "<b>路径信息维护</b>：<code>split(x, y)</code> 把任意两点间路径拉成单棵 Splay，支持路径异或和、路径和、路径最值、链加/链乘等单点或区间维护，均摊 O(log n)；",
        "<b>适用边界</b>：必须始终保持为森林（不能形成环，维护边权需把边拆成虚点）；若只做子树求和，需额外维护虚子树信息数组 <code>si[u]</code>。"
    ])],
    frame=[
        C(r'''// LCT 最小核心数组与六大原语签名
int ch[N][2], fa[N], rev[N];     // 左右儿子、父指针、区间翻转标记
int val[N], xsum[N];             // 点权、Splay 子树异或和

bool isRoot(int x);              // 判断 x 是否为其所在 Splay 的根
void pushup(int x);              // 向上汇总子树信息
void pushdown(int x);            // 下传翻转标记 rev
void rotate(int x);              // Splay 单旋（注意先判父是否为根）
void splay(int x);               // 先沿根到 x 路径下传标记，再双旋至当前 Splay 根
void access(int x);              // 打通原树根到 x 的实链
void makeRoot(int x);            // access(x) + splay(x) + 翻转，使 x 成为原树根
int  findRoot(int x);            // 找 x 所在原树的根（判连通）
void split(int x, int y);        // 拉出 x 到 y 的实链，y 为 Splay 根
void link(int x, int y);         // 若不连通则连一条虚边
void cut(int x, int y);          // 若直接相邻则断边''', "基本框架与核心接口"),
        T(["核心函数 / 字段", "职责与不变量", "均摊复杂度"], [
            ["isRoot(x)", "ch[fa[x]][0] != x &amp;&amp; ch[fa[x]][1] != x，区分虚边与实边", "O(1)"],
            ["access(x)", "把原树根到 x 的边全变实边，x 原有实儿子变虚", "O(log n)"],
            ["makeRoot(x)", "access(x) → splay(x) → pushRev(x)，令 x 深度最小", "O(log n)"],
            ["findRoot(x)", "access(x) → splay(x) → 沿左儿子走到底并再次 splay", "O(log n)"],
            ["split(x, y)", "makeRoot(x) → access(y) → splay(y)，路径信息在 y 处", "O(log n)"],
            ["link / cut", "先 makeRoot(x)，用 findRoot 校验后再改 fa 或断实边", "O(log n)"],
        ]),
        DIAG("btree", cap="原树实链剖分与辅助树对应示意（实边在同棵 Splay 内，虚边仅子节点 fa 指向父）",
             root={
                 "t": "1(根)",
                 "kids": [
                     {"t": "2(实)", "e": "实", "kids": [
                         {"t": "4(实)", "e": "实"},
                         {"t": "5(虚)", "e": "虚fa->2"},
                     ]},
                     {"t": "3(虚)", "e": "虚fa->1", "kids": [
                         {"t": "6(实)", "e": "实"},
                     ]},
                 ],
             },
             note="实链 {1,2,4}、{5}、{3,6} 各自构成一棵 Splay；Splay 根 5 的 fa 指向 2，Splay 根 3 的 fa 指向 1，但 2 与 1 的 ch 数组不含 5、3"),
    ],
    cover="覆盖：实链剖分 / 辅助树不变量 / 核心接口",
    think=[
        ("为什么 LCT 中可以用 isRoot(x) 仅凭 ch[fa[x]][0/1] != x 就准确判断 x 是当前 Splay 的根？",
         "结论：因为虚边严格维持「认父不认子」的单向指针约定。理由：同一棵 Splay 内部父子之间必定双向互指（ch[p][k]==x 且 fa[x]==p），而跨 Splay 的虚边仅让子 Splay 的根记录 fa[r]=p，绝不写入 ch[p]。因此只要 fa[x] 的两个儿子都不是 x，无论 fa[x] 为 0 还是指向另一棵 Splay 的节点，x 都必然是当前 Splay 的根。常见错路：在 rotate 里忘记用 isRoot(y) 判断，把虚边父节点 z 的儿子误改成了 x。"),
    ],
))

SEC.append(DERIVE(
    "LCT 核心原语推导：为什么 access 与 makeRoot 能动态提取任意路径",
    [P("问题：原树形态随时在变，静态重链剖分维护不了动态加删边。如何在不破坏 Splay 中序按深度递增的前提下，动态把任意两点 x、y 之间的路径合并进同一棵 Splay？")],
    [("① access(x)：自底向上打通原树根到 x 的实链",
      [P("从 <code>y = 0</code>、当前点 <code>x</code> 出发循环直到 <code>x == 0</code>：先 <code>splay(x)</code> 把 <code>x</code> 旋到所在 Splay 的根，然后直接令 <code>ch[x][1] = y</code>，再 <code>pushup(x)</code>，最后令 <code>y = x, x = fa[x]</code> 沿虚边上跳。由于 Splay 按原树深度排序，<code>x</code> 的右子树全部是深度大于 <code>x</code> 的节点，直接把右儿子替换成下方已拼好的实链 <code>y</code>，就顺手切断了 <code>x</code> 原先向下的实边（原右子树节点仍保有 <code>fa == x</code>，自动退化为合法虚边），同时接通了指向目标路径的新实边。")],
      [P("验证：在上一张图例中调用 <code>access(6)</code>。先 <code>splay(6)</code> 断其右儿子（空），沿虚边跳到 <code>1</code>；<code>splay(1)</code> 后把 <code>1</code> 的右儿子从 <code>{2,4}</code> 换成 <code>{3,6}</code>。此时 <code>{2,4}</code> 的根仍有 <code>fa=1</code> 变为虚边，而 <code>{1,3,6}</code> 合并为一棵按深度 1&lt;3&lt;6 排序的 Splay。")]),
     ("② makeRoot(x)：翻转整条实链把 x 变成深度最小的原树根",
      [P("执行 <code>access(x); splay(x);</code> 后，原树根到 <code>x</code> 的所有节点恰在同一棵 Splay 内，且 <code>x</code> 是该路径最深点（中序最后一个）。把这棵 Splay 整体做一次左右子树翻转（打上 <code>rev</code> 标记），整条链上的父子方向全部倒转，原链深浅顺序完全逆序，<code>x</code> 立刻成为中序第一个节点——即深度最小的新原树根。其余通过虚边挂在这条链上的子树相对挂接点不变，因此整棵原树的拓扑结构丝毫未损。")],
      [P("验证：对链 <code>1-3-6</code> 执行 <code>makeRoot(6)</code>，翻转后中序变为 <code>6-3-1</code>，原挂在 <code>1</code> 下的虚子树 <code>{2,4}</code> 仍然通过 <code>fa=1</code> 挂在最深点 <code>1</code> 下方，深度序完全合法。")]),
     ("③ split / findRoot / link / cut 与势能均摊上界",
      [P("有了 <code>makeRoot</code>，<code>split(x, y)</code> 只需 <code>makeRoot(x); access(y); splay(y);</code> 就把 <code>x</code> 到 <code>y</code> 的唯一路径孤立成一棵以 <code>y</code> 为根的 Splay。注意 <code>findRoot(x)</code> 沿左儿子找最浅点时，每步都必须先 <code>pushdown(x)</code> 释放翻转标记，找到根后必须 <code>splay(x)</code> 保证 Splay 均摊势能不被链状退化破坏。以原树轻重虚实切换次数为势能函数，Sleator-Tarjan 定理证明单次 <code>access</code> 与 <code>splay</code> 的总均摊时间复杂度为 O(log n)。")],
      [P("验证：若 <code>cut(x, y)</code> 时题目不保证边 <code>(x, y)</code> 存在，必须先 <code>makeRoot(x)</code>，再检验 <code>findRoot(y) == x &amp;&amp; fa[y] == x &amp;&amp; !ch[y][0]</code>，三条缺一不可。")])],
    [P("结论：仅靠 <code>splay</code>、<code>access</code> 和翻转标记 <code>rev</code> 三个核心操作，LCT 就能在均摊 O(log n) 时间内完成动态加边、删边、换根与任意路径聚合查询。")],
    cover="覆盖：access 切链 / makeRoot 换根 / 合法性判定与均摊分析",
    think=[
        ("为什么 cut(x, y) 判断两点之间是否直接有边时，在 findRoot(y) == x 之后还要检查 fa[y] == x 且 ch[y][0] == 0？",
         "结论：缺少任一条件都会误删间接相连路径或破坏 Splay 结构。理由：执行 makeRoot(x) 后再调用 findRoot(y)，findRoot 内部会执行 access(y)、splay(y) 并最终把 x 旋到当前 Splay 的根。此时若 x 与 y 之间有直接边，则 x-y 路径上不含第三点，Splay 中恰好只有 x 和 y 两点且 y 是 x 的右儿子，故必须满足 fa[y]==x 且 y 没有左儿子（ch[y][0]==0，否则左子树里的点深度介于 x 与 y 之间，说明两者并非直接相邻）。常见错路：只判 findRoot(y)==x 就直接断开，导致中间存在其他节点时结构崩坏。"),
    ],
))

SEC.append(WALK(
    "LCT 模板落地：动态森林路径异或和与动态连断边",
    [P('例题 · 【模板】动态树（LCT） · <a href="https://www.luogu.com.cn/problem/P3690" target="_blank" rel="noopener">洛谷 P3690</a> <span class="badge diff">省选-</span> —— 给定 n 个带权点（初始无边）与 m 次操作（n &le; 10<sup>5</sup>, m &le; 3&times;10<sup>5</sup>），支持 4 种操作：0 查询 x 到 y 路径点权异或和；1 若 x, y 不连通则连边；2 若边 (x, y) 存在则删边；3 将点 x 的权值改为 y。')],
    [("① 辅助树 Splay 核心维护（标记先下传再旋转）",
      [C(r'''bool isRoot(int x) { return ch[fa[x]][0] != x && ch[fa[x]][1] != x; }
int getDir(int x) { return ch[fa[x]][1] == x; }
void pushup(int x) { xsum[x] = xsum[ch[x][0]] ^ xsum[ch[x][1]] ^ val[x]; }
void pushRev(int x) { if (x) swap(ch[x][0], ch[x][1]), rev[x] ^= 1; }
void pushdown(int x) {
    if (rev[x]) {
        pushRev(ch[x][0]);
        pushRev(ch[x][1]);
        rev[x] = 0;
    }
}
void rotate(int x) {
    int y = fa[x], z = fa[y], k = getDir(x);
    if (!isRoot(y)) ch[z][getDir(y)] = x; // 关键：先改 z 指向，再动 y！
    fa[x] = z;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    pushup(y);
    pushup(x);
}
void splay(int x) {
    int top = 0, u = x;
    stk[++top] = u;
    while (!isRoot(u)) stk[++top] = u = fa[u];
    while (top) pushdown(stk[top--]);     // 从当前 Splay 根一路下传到 x
    while (!isRoot(x)) {
        int y = fa[x];
        if (!isRoot(y)) rotate(getDir(x) == getDir(y) ? y : x);
        rotate(x);
    }
}''', "辅助树 Splay 旋转与标记下传"),
       DIAG("flow", cap="LCT 一次路径查询 / 动态加删边的执行主流程", items=[
           "读入操作类型 op 与端点 x, y",
           {"q": "op == 0（路径异或查询）？", "yes": "split(x, y) 后直接输出 xsum[y]", "no": "进入结构修改或单点改权"},
           {"c": "makeRoot(x); findRoot(y);", "t": "统一把 x 置为原树根并探测 y 的根"},
           {"q": "op == 1（连边）还是 op == 2（删边）？", "yes": "若根不同则 fa[x] = y（连虚边）", "no": "若根为 x 且 fa[y]==x 且 !ch[y][0] 则双向断边并 pushup(x)"},
           "单点改权（op == 3）：先 splay(x)，再改 val[x] 并 pushup(x)",
       ])],
      [P("<code>rotate</code> 中必须先判断 <code>!isRoot(y)</code> 再修改 <code>ch[z]</code>，否则若先改了 <code>fa[y] = x</code>，<code>isRoot(y)</code> 的语义就会失真；<code>splay</code> 前用栈把路径上的翻转标记自顶向下清空，防止左右儿子方向错位。")]),
     ("② LCT 六大核心原语（access / makeRoot / findRoot / split / link / cut）",
      [C(r'''void access(int x) {
    for (int y = 0; x; y = x, x = fa[x]) {
        splay(x);
        ch[x][1] = y;
        pushup(x);
    }
}
void makeRoot(int x) { access(x); splay(x); pushRev(x); }
int findRoot(int x) {
    access(x); splay(x);
    while (ch[x][0]) { pushdown(x); x = ch[x][0]; }
    splay(x);
    return x;
}
void split(int x, int y) { makeRoot(x); access(y); splay(y); }
void link(int x, int y) {
    makeRoot(x);
    if (findRoot(y) != x) fa[x] = y;
}
void cut(int x, int y) {
    makeRoot(x);
    if (findRoot(y) == x && fa[y] == x && !ch[y][0]) {
        fa[y] = ch[x][1] = 0;
        pushup(x);
    }
}''', "LCT 六大操作")],
      [P("单点改权必须先 <code>splay(x)</code> 再改 <code>val[x]</code> 并 <code>pushup(x)</code>，因为此时 <code>x</code> 是所在 Splay 的根，没有实祖先需要联动更新，也不会影响任何虚父亲的实链异或和。")]),
     ("③ 完整程序（P3690）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int ch[N][2], fa[N], rev[N], val[N], xsum[N], stk[N];

bool isRoot(int x) { return ch[fa[x]][0] != x && ch[fa[x]][1] != x; }
int getDir(int x) { return ch[fa[x]][1] == x; }

void pushup(int x) {
    xsum[x] = xsum[ch[x][0]] ^ xsum[ch[x][1]] ^ val[x];
}
void pushRev(int x) {
    if (!x) return;
    swap(ch[x][0], ch[x][1]);
    rev[x] ^= 1;
}
void pushdown(int x) {
    if (rev[x]) {
        pushRev(ch[x][0]);
        pushRev(ch[x][1]);
        rev[x] = 0;
    }
}
void rotate(int x) {
    int y = fa[x], z = fa[y], k = getDir(x);
    if (!isRoot(y)) ch[z][getDir(y)] = x;
    fa[x] = z;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    pushup(y);
    pushup(x);
}
void splay(int x) {
    int top = 0, u = x;
    stk[++top] = u;
    while (!isRoot(u)) stk[++top] = u = fa[u];
    while (top) pushdown(stk[top--]);
    while (!isRoot(x)) {
        int y = fa[x];
        if (!isRoot(y)) rotate(getDir(x) == getDir(y) ? y : x);
        rotate(x);
    }
}
void access(int x) {
    for (int y = 0; x; y = x, x = fa[x]) {
        splay(x);
        ch[x][1] = y;
        pushup(x);
    }
}
void makeRoot(int x) {
    access(x);
    splay(x);
    pushRev(x);
}
int findRoot(int x) {
    access(x);
    splay(x);
    while (ch[x][0]) {
        pushdown(x);
        x = ch[x][0];
    }
    splay(x);
    return x;
}
void split(int x, int y) {
    makeRoot(x);
    access(y);
    splay(y);
}
void link(int x, int y) {
    makeRoot(x);
    if (findRoot(y) != x) fa[x] = y;
}
void cut(int x, int y) {
    makeRoot(x);
    if (findRoot(y) == x && fa[y] == x && !ch[y][0]) {
        fa[y] = ch[x][1] = 0;
        pushup(x);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> val[i];
        xsum[i] = val[i];
    }
    while (m--) {
        int op, x, y;
        cin >> op >> x >> y;
        if (op == 0) {
            split(x, y);
            cout << xsum[y] << '\n';
        } else if (op == 1) {
            link(x, y);
        } else if (op == 2) {
            cut(x, y);
        } else if (op == 3) {
            splay(x);
            val[x] = y;
            pushup(x);
        }
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("时间复杂度均摊 O((n + m) log n)，空间复杂度 O(n)。读入初值时同步设置 <code>xsum[i] = val[i]</code>，避免未旋转单点直接查询返回 0。")])],
    [P("竞赛用法：遇到「在线动态加边、删边 + 路径查询/修改」，或「在线维护动态最小生成树（连边成环删环上最大边）」时直接套 LCT；边权问题把每条边新建为第 n+i 号点，连 (u, n+i) 和 (n+i, v)。")],
    cover="覆盖：洛谷 P3690 / LCT 标准模板",
    tags=["模型：动态树链查询", "均摊 O((n+m) log n)", "坑：findRoot 需 splay 与 pushdown"],
    think=[
        ("如果在 findRoot(x) 找到最浅节点后省略最后的 splay(x)，会导致什么后果？",
         "结论：正确性不受影响，但时间复杂度会从均摊 O(log n) 退化到最坏 O(n)，引发 TLE。理由：Splay 的势能均摊证明要求「每次沿树走过一条长链后，必须把访问的最深或最浅目标节点旋到根来压扁链长」。若连续多次对同一条退化链调用 findRoot 却不 splay，每次都要 O(n) 重新走一遍左链，均摊分析彻底失效。常见错路：只记得在 while 里 pushdown，却漏写循环外的 splay(x)。"),
    ],
))

# ================================================================ 主题 2：动态连通性与选型对比
SEC.append(INTRO(
    "LCT 轻量化应用与树链剖分选型边界",
    what=[P(
        "在只维护动态森林连通性（加边、删边、询问两点是否连通）的场景中，不需要维护点权与 <code>pushup</code>，"
        "LCT 可以精简为纯拓扑结构，成为在线版的「可撤销/可删除森林并查集」。"
        "同时在工程选型上，必须清楚 LCT 与重链剖分各自的主场。"
    )],
    can=[L([
        "<b>动态树连通性</b>：支持在线强制加边、删边与连通判定，均摊 O(log n)；",
        "<b>静态树请勿滥用 LCT</b>：静态树没有连断边需求，重链剖分 + 线段树虽然名义上多一个 log，但常数远小于 LCT，且天然支持子树区间操作。"
    ])],
    frame=[
        C(r'''// 判定 x, y 是否在同一棵树内（无权连通性简化版）
bool sameTree(int x, int y) {
    makeRoot(x);
    return findRoot(y) == x;
}''', "连通性查询核心片段"),
        DIAG("compare", cap="静态树链剖分 vs 动态树 LCT 选型对比",
             left=("重链剖分 + 线段树", [
                 "仅支持静态树形态，不可动态加删边",
                 "链查询 O(log^2 n)，但数组连续、常数极小",
                 "DFS 序天然支持整棵子树区间修改与查询",
                 "支持线段树上二分、复杂懒标记嵌套",
             ]),
             right=("Link-Cut Tree（LCT）", [
                 "在线支持动态 link / cut / 任意换根",
                 "单次操作均摊 O(log n)，但指针跳转常数大",
                 "原生只维护实链，维护子树需额外加虚子树数组",
                 "维护边权需拆边为点，总点数翻倍到 n + m",
             ])),
    ],
    cover="覆盖：动态连通性 / 树剖与 LCT 选型",
    think=[
        ("为什么维护动态图的边权最大值（例如动态维护最小生成树）时，不能直接把边权存在深度更深的端点上，而必须把边拆成点？",
         "结论：因为 LCT 会反复调用 makeRoot 换根，原本的父子关系随时会彻底颠倒。理由：静态树中根是固定的，每条边唯一对应深度更大的儿子；但 LCT 每次 makeRoot 都会翻转整条实链的父子方向，若把边权寄存在端点上，换根后边权与原边的绑定关系会全部错乱。拆边为独立虚点 e（连 u-e 和 e-v）后，无论怎么换根，点 e 始终夹在 u 与 v 之间，路径最大值只需查询 split(u, v) 后的区间最大值即可。常见错路：套用静态树剖「边权下放给儿子」的习惯导致换根后 WA。"),
    ],
))

SEC.append(WALK(
    "用法 · 动态连通性维护：在线森林加边、删边与连通判定",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2147" target="_blank" rel="noopener">洛谷 P2147 [SDOI2008] 洞穴勘测</a> <span class="badge diff">提高+</span> —— 维护 n 个点（n &le; 10<sup>4</sup>）构成的动态森林，执行 m &le; 2&times;10<sup>5</sup> 次操作：Connect u v 连边、Destroy u v 删边（保证操作合法且无环）、Query u v 询问 u, v 是否连通。')],
    [("① 精简无权 LCT 与合法断边简化",
      [C(r'''void link(int x, int y) {
    makeRoot(x);
    fa[x] = y;                      // 题目保证连边前不连通，直接挂虚边
}
void cut(int x, int y) {
    split(x, y);                    // 题目保证 (x, y) 存在，split 后 x 必为 y 的左儿子
    fa[x] = ch[y][0] = 0;
}
bool connected(int x, int y) {
    return findRoot(x) == findRoot(y);
}''', "无权动态连通性三核心操作")],
      [P("题目保证图始终为森林且删边必然存在时，<code>split(x, y)</code> 后该 Splay 内仅有 <code>x, y</code> 两点且 <code>x</code> 是 <code>y</code> 的左儿子，直接双向清零即可断边；若无此保证，仍应沿用 P3690 的完整校验版。")]),
     ("② 完整程序（P2147）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 10005;
int ch[N][2], fa[N], rev[N], stk[N];

bool isRoot(int x) { return ch[fa[x]][0] != x && ch[fa[x]][1] != x; }
int getDir(int x) { return ch[fa[x]][1] == x; }
void pushRev(int x) { if (x) swap(ch[x][0], ch[x][1]), rev[x] ^= 1; }
void pushdown(int x) {
    if (rev[x]) {
        pushRev(ch[x][0]);
        pushRev(ch[x][1]);
        rev[x] = 0;
    }
}
void rotate(int x) {
    int y = fa[x], z = fa[y], k = getDir(x);
    if (!isRoot(y)) ch[z][getDir(y)] = x;
    fa[x] = z;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
}
void splay(int x) {
    int top = 0, u = x;
    stk[++top] = u;
    while (!isRoot(u)) stk[++top] = u = fa[u];
    while (top) pushdown(stk[top--]);
    while (!isRoot(x)) {
        int y = fa[x];
        if (!isRoot(y)) rotate(getDir(x) == getDir(y) ? y : x);
        rotate(x);
    }
}
void access(int x) {
    for (int y = 0; x; y = x, x = fa[x]) {
        splay(x);
        ch[x][1] = y;
    }
}
void makeRoot(int x) { access(x); splay(x); pushRev(x); }
int findRoot(int x) {
    access(x); splay(x);
    while (ch[x][0]) { pushdown(x); x = ch[x][0]; }
    splay(x);
    return x;
}
void split(int x, int y) { makeRoot(x); access(y); splay(y); }
void link(int x, int y) {
    makeRoot(x);
    if (findRoot(y) != x) fa[x] = y;
}
void cut(int x, int y) {
    makeRoot(x);
    if (findRoot(y) == x && fa[y] == x && !ch[y][0]) {
        fa[y] = ch[x][1] = 0;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    while (m--) {
        string op;
        int u, v;
        cin >> op >> u >> v;
        if (op[0] == 'C') link(u, v);
        else if (op[0] == 'D') cut(u, v);
        else cout << (findRoot(u) == findRoot(v) ? "Yes\n" : "No\n");
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("单次操作均摊 O(log n)，总时间复杂度 O(m log n)，空间 O(n)。保留安全检查的 <code>link/cut</code> 对合法输入也完全零额外风险。")])],
    [P("竞赛用法：若题目允许离线且仅询问连通性，可用「线段树分治 + 可撤销并查集」；若强制在线且保证为森林，直接上无权 LCT。")],
    cover="覆盖：动态连通性 / 洛谷 P2147",
    tags=["模型：动态森林连通性", "均摊 O(m log n)", "坑：必须保证无环"],
    think=[
        ("在 P2147 的连通判定中，写 findRoot(u) == findRoot(v) 为什么比连续调用两次 makeRoot 更好？如果图里允许出现环，LCT 还能直接判连通吗？",
         "结论：findRoot 不改变原树形态且只需两次 access，若图含环则 LCT 不能直接连环边。理由：LCT 的每棵辅助树只能维护无环树结构，一旦连出环，access 沿 fa 向上跳会陷入死循环或破坏树结构。处理带环动态连通性需结合删除时间最大生成树思想（用 LCT 维护按边删除时间的最大生成树，成环时弹出最早被删除的旧边），或离线走线段树分治。常见错路：对一般无向图不判环直接 link 导致死循环 TLE。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（rotate 顺序写反）：</b>先改了 <code>fa[y] = x</code> 再判断 <code>!isRoot(y)</code>，导致虚边父节点的 <code>ch</code> 被篡改，辅助树立刻错乱。必须先判 <code>!isRoot(y)</code> 并更新 <code>ch[z]</code>。",
    "<b>错 2（findRoot 漏 pushdown 或漏 splay）：</b>沿左儿子往下走时漏下传 <code>rev</code> 会走错方向导致 WA；找到根后不 <code>splay(x)</code> 会失去均摊保证导致 TLE。",
    "<b>错 3（pushRev 忘记特判空节点 0）：</b>若 <code>pushRev(0)</code> 把 0 号空节点的 <code>rev[0]</code> 翻转成 1，后续所有空儿子都会错误触发下传或影响 <code>sz[0]</code>。",
    "<b>错 4（单点改权不先 splay）：</b>直接修改 <code>val[x]</code> 并只 <code>pushup(x)</code>，会导致 <code>x</code> 在当前 Splay 里的祖先聚合值过时，必须先 <code>splay(x)</code> 再改值。",
]))

SEC.append(REPRO(
    "合上代码，凭 6 个原语的依赖链（isRoot/pushdown → rotate/splay → access → makeRoot → findRoot/split → link/cut）从零默写 P3690。",
    "写一个暴力 DFS 森林程序，随机生成 5000 组含 link、cut、单点改权与路径异或的操作序列对拍；再故意把 rotate 里的 !isRoot(y) 移到 fa[y]=x 后面，观察对拍在第几步抓出结构崩溃。",
))

M = MATH("数学补给：LCT 势能分析与空间估算", [
    P("<b>均摊 O(log n) 的势能来源</b>：定义原树每个节点 <code>u</code> 的子树大小为 <code>s(u)</code>，把边 <code>(p, u)</code> 称为重边当且仅当 <code>2s(u) &gt; s(p)</code>，否则为轻边（这与静态重链剖分定义一致，仅用于分析而不需代码维护）。定义势能 &Phi; = Splay 势能（&sum; log<sub>2</sub> sz<sub>Splay</sub>(u)）+ 当前作为「虚重边」的边数。"),
    P("每次 <code>access(x)</code> 沿原树根到 <code>x</code> 走过若干条虚边：其中<b>虚轻边</b>至多 O(log n) 条（每过一条子树规模至少翻倍）；每经过一条<b>虚重边</b>并将其变为实边，势能中的虚重边数减 1，恰好支付这次 <code>splay</code> 的开销。而把原有的实重边切为虚重边，每次 <code>access</code> 至多增加 O(log n) 条。因此单次操作均摊复杂度严格为 O(log n)。"),
    P("<b>内存估算</b>：以 n = 10<sup>5</sup> 为例，基础数组 <code>ch[N][2], fa[N], rev[N], val[N], xsum[N], stk[N]</code> 共 7 个 int 数组，约占 7 &times; 4 &times; 10<sup>5</sup> &asymp; 2.8 MB；若需拆边为点维护边权，数组需开到 <code>N + M</code>（约 3&times;10<sup>5</sup>，仍不足 15 MB）。"),
])

CHECK = [
    "能清晰说出实链剖分与虚边「认父不认子」的指针表示，并写出正确的 isRoot 与 rotate 顺序。",
    "能口述 access、makeRoot、findRoot、split、link、cut 的依赖顺序及每个操作维护的不变量。",
    "能说明为什么维护动态边权必须拆边为点，以及什么时候该选树链剖分而非 LCT。",
]

CH1 = CH(
    "[HNOI2010] 弹飞绵羊", "P3203", "省选-", "https://www.luogu.com.cn/problem/P3203",
    [P("一条直线上有 n 个弹力装置（编号 0 到 n-1，n &le; 2&times;10<sup>5</sup>），第 i 个装置有弹力系数 k<sub>i</sub>，踩上去会弹到 i + k<sub>i</sub>（若 &ge; n 则弹飞）。支持 m &le; 10<sup>5</sup> 次操作：查询从点 x 出发弹几次会被弹飞，或单点修改 k<sub>x</sub>。")],
    sample="输入：\n4\n1 2 1 1\n3\n1 1\n2 1 1\n1 1\n\n输出：\n2\n3",
    hint=["把「弹飞」视作一个统一的虚拟终点 n+1，每个装置向落点连一条有向边，整张图构成一棵以 n+1 为根的树。",
          "修改 k_x 等价于断开 x 与旧父亲的边，再连向新父亲；查询弹飞次数就是 x 到根 n+1 路径上的点数减一。"],
    idea=["把所有装置平移成 1-indexed（1..n），新增虚拟根节点 R = n + 1；每个点 i 初始连向 min(i + k_i, R)。",
          "单点修改 k_i 时，先 cut(i, old_nxt)，再 link(i, new_nxt)。由于始终保持以 R 为根的有向树，所有操作后无环。",
          "查询点 x 的弹飞步数时，执行 split(x, R)，路径节点数即 sz[R]，步数为 sz[R] - 1。均摊复杂度 O((n + m) log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 200005;
int ch[N][2], fa[N], rev[N], sz[N], stk[N], nxt[N];

bool isRoot(int x) { return ch[fa[x]][0] != x && ch[fa[x]][1] != x; }
int getDir(int x) { return ch[fa[x]][1] == x; }
void pushup(int x) { sz[x] = sz[ch[x][0]] + sz[ch[x][1]] + 1; }
void pushRev(int x) { if (x) swap(ch[x][0], ch[x][1]), rev[x] ^= 1; }
void pushdown(int x) {
    if (rev[x]) {
        pushRev(ch[x][0]);
        pushRev(ch[x][1]);
        rev[x] = 0;
    }
}
void rotate(int x) {
    int y = fa[x], z = fa[y], k = getDir(x);
    if (!isRoot(y)) ch[z][getDir(y)] = x;
    fa[x] = z;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    pushup(y);
    pushup(x);
}
void splay(int x) {
    int top = 0, u = x;
    stk[++top] = u;
    while (!isRoot(u)) stk[++top] = u = fa[u];
    while (top) pushdown(stk[top--]);
    while (!isRoot(x)) {
        int y = fa[x];
        if (!isRoot(y)) rotate(getDir(x) == getDir(y) ? y : x);
        rotate(x);
    }
}
void access(int x) {
    for (int y = 0; x; y = x, x = fa[x]) {
        splay(x);
        ch[x][1] = y;
        pushup(x);
    }
}
void makeRoot(int x) { access(x); splay(x); pushRev(x); }
void split(int x, int y) { makeRoot(x); access(y); splay(y); }
void link(int x, int y) { makeRoot(x); fa[x] = y; }
void cut(int x, int y) { split(x, y); fa[x] = ch[y][0] = 0; pushup(y); }

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    int R = n + 1;
    for (int i = 1; i <= R; ++i) sz[i] = 1;
    for (int i = 1; i <= n; ++i) {
        int k;
        cin >> k;
        nxt[i] = min(i + k, R);
        link(i, nxt[i]);
    }
    int m;
    cin >> m;
    while (m--) {
        int op, x;
        cin >> op >> x;
        ++x; // 题目为 0-indexed，转为 1-indexed
        if (op == 1) {
            split(x, R);
            cout << sz[R] - 1 << '\n';
        } else {
            int k;
            cin >> k;
            cut(x, nxt[x]);
            nxt[x] = min(x + k, R);
            link(x, nxt[x]);
        }
    }
    return 0;
}''',
    explain=[("int R = n + 1", "统一虚拟终点，把「弹飞」转化为到达根节点 R"),
             ("split(x, R); cout << sz[R] - 1", "提取 x 到 R 的路径实链，链上点数减去虚根 R 即为弹跳次数"),
             ("cut(x, nxt[x]); link(x, new_nxt)", "因为每个点严格只连向编号更大的点，断旧边连新边必然无环")],
    pitfalls=["题目输入下标从 0 开始，必须整体加 1 避开 LCT 的空节点 0。",
              "初始化时必须把 1..n+1 的 sz[i] 都设为 1，否则未旋转的单点查询会少算自己。"],
)

CH2 = CH(
    "[国家集训队] Tree II", "P1501", "省选", "https://www.luogu.com.cn/problem/P1501",
    [P("给定一棵 n 个节点的树（n, q &le; 10<sup>5</sup>），初始每个节点点权为 1。支持 q 次操作：路径点权统一加 c（+ u v c）、删旧边加新边保持仍是树（- u1 v1 u2 v2）、路径点权统一乘 c（* u v c）、查询路径点权和（/ u v），所有结果对 51061 取模。")],
    sample="输入：\n3 2\n1 2\n2 3\n* 1 3 4\n/ 1 1\n\n输出：\n4",
    hint=["参考线段树双懒标记（先乘后加），为每个 Splay 节点维护 sz、sum、add、mul 和 rev。",
          "打标记和下传标记时一定要用 unsigned int 或 long long 做中间乘法防溢出，再对 51061 取模。"],
    idea=["在 LCT 辅助树节点上同时维护子树点数 sz[x]、子树点权和 sum[x]、加法标记 add[x]（初始 0）、乘法标记 mul[x]（初始 1）及翻转标记 rev[x]。",
          "定义复合标记应用函数 apply(x, m, a)：先乘后加，即 sum[x] = (sum[x] * m + a * sz[x]) % MOD，val[x] = (val[x] * m + a) % MOD，mul[x] = mul[x] * m % MOD，add[x] = (add[x] * m + a) % MOD。",
          "链加执行 split(u, v) 后 apply(v, 1, c)；链乘执行 split(u, v) 后 apply(v, c, 0)；换边依次 cut(u1, v1) 与 link(u2, v2)；查询 split(u, v) 后输出 sum[v]。时间均摊 O((n + q) log n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
const unsigned int MOD = 51061;

int ch[N][2], fa[N], rev[N], stk[N];
unsigned int val[N], sum[N], sz[N], add[N], mul[N];

bool isRoot(int x) { return ch[fa[x]][0] != x && ch[fa[x]][1] != x; }
int getDir(int x) { return ch[fa[x]][1] == x; }

void pushup(int x) {
    sz[x] = sz[ch[x][0]] + sz[ch[x][1]] + 1;
    sum[x] = (sum[ch[x][0]] + sum[ch[x][1]] + val[x]) % MOD;
}
void pushRev(int x) {
    if (!x) return;
    swap(ch[x][0], ch[x][1]);
    rev[x] ^= 1;
}
void apply(int x, unsigned int m, unsigned int a) {
    if (!x) return;
    sum[x] = (sum[x] * m + a * sz[x]) % MOD;
    val[x] = (val[x] * m + a) % MOD;
    mul[x] = (mul[x] * m) % MOD;
    add[x] = (add[x] * m + a) % MOD;
}
void pushdown(int x) {
    if (mul[x] != 1 || add[x] != 0) {
        apply(ch[x][0], mul[x], add[x]);
        apply(ch[x][1], mul[x], add[x]);
        mul[x] = 1;
        add[x] = 0;
    }
    if (rev[x]) {
        pushRev(ch[x][0]);
        pushRev(ch[x][1]);
        rev[x] = 0;
    }
}
void rotate(int x) {
    int y = fa[x], z = fa[y], k = getDir(x);
    if (!isRoot(y)) ch[z][getDir(y)] = x;
    fa[x] = z;
    ch[y][k] = ch[x][k ^ 1];
    if (ch[x][k ^ 1]) fa[ch[x][k ^ 1]] = y;
    ch[x][k ^ 1] = y;
    fa[y] = x;
    pushup(y);
    pushup(x);
}
void splay(int x) {
    int top = 0, u = x;
    stk[++top] = u;
    while (!isRoot(u)) stk[++top] = u = fa[u];
    while (top) pushdown(stk[top--]);
    while (!isRoot(x)) {
        int y = fa[x];
        if (!isRoot(y)) rotate(getDir(x) == getDir(y) ? y : x);
        rotate(x);
    }
}
void access(int x) {
    for (int y = 0; x; y = x, x = fa[x]) {
        splay(x);
        ch[x][1] = y;
        pushup(x);
    }
}
void makeRoot(int x) { access(x); splay(x); pushRev(x); }
void split(int x, int y) { makeRoot(x); access(y); splay(y); }
void link(int x, int y) { makeRoot(x); fa[x] = y; }
void cut(int x, int y) { split(x, y); fa[x] = ch[y][0] = 0; pushup(y); }

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    for (int i = 1; i <= n; ++i) {
        val[i] = sum[i] = sz[i] = mul[i] = 1;
        add[i] = 0;
    }
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        link(u, v);
    }
    while (q--) {
        char op;
        cin >> op;
        if (op == '+') {
            int u, v; unsigned int c;
            cin >> u >> v >> c;
            split(u, v);
            apply(v, 1, c % MOD);
        } else if (op == '*') {
            int u, v; unsigned int c;
            cin >> u >> v >> c;
            split(u, v);
            apply(v, c % MOD, 0);
        } else if (op == '-') {
            int u1, v1, u2, v2;
            cin >> u1 >> v1 >> u2 >> v2;
            cut(u1, v1);
            link(u2, v2);
        } else if (op == '/') {
            int u, v;
            cin >> u >> v;
            split(u, v);
            cout << sum[v] << '\n';
        }
    }
    return 0;
}''',
    explain=[("apply(x, m, a)", "先乘后加统一更新 sum、val、mul、add，且特判 !x 避免污染 0 号空节点"),
             ("mul[i] = 1", "乘法单位元必须初始化为 1，下传后也必须重置为 1"),
             ("unsigned int", "模数 51061 下 51061 * 51061 ≈ 2.6e9 超过有符号 int 上限，用 unsigned int 恰好安全不溢出")],
    pitfalls=["51061^2 超过 32 位有符号 int 最大值 2.14e9，用普通 int 直接相乘必溢出 WA，应使用 unsigned int 或 long long。",
              "apply(0, ...) 若未特判空节点，会把 sz[0] 或 sum[0] 改脏，导致整棵树求和错乱。"],
)

LESSONS = [LESSON(
    80, "Link-Cut Tree（LCT 动态树）",
    "掌握实链剖分与辅助树 Splay 的核心约定，用均摊 O(log n) 处理动态连断边、换根与路径查改。",
    90, ["LCT", "实链剖分", "Access", "Makeroot"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki - Link Cut Tree", "Sleator & Tarjan (1983), A Data Structure for Dynamic Trees"],
)]
