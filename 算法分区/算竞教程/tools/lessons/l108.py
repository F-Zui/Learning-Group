# -*- coding: utf-8 -*-
"""第 108 节 · 可持久化拓展：并查集、Trie、左偏树与平衡树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P("掌握第 107 节的「路径复制」后，几乎所有单次最坏只改 <code>O(log n)</code> 个节点的树形结构都能持久化。本节按四个高频省选主题依次闭环：① <b>可持久化并查集</b>（含可持久化统一判据与禁路径压缩推导）；② <b>可持久化 01-Trie</b>（区间最大异或和）；③ <b>可持久化左偏树</b>（k 短路堆引擎）；④ <b>可持久化 FHQ-Treap</b>（对比 Splay，全历史排名与前驱后继）。"))
SEC.append(Q("可持久化的统一判据：单次操作的最坏修改节点数必须是严格 O(log n)（而非均摊 O(log n)），才能在多版本分叉下保持 O(log n) 的时空增量。"))
SEC.append(DIAG("steps", cap="四种可持久化结构的底层路径复制特征", items=[
    "可持久化并查集：用可持久化数组存 fa/dep，按秩合并",
    "可持久化 01-Trie：按位新建高到低 24~30 层链",
    "可持久化左偏树：merge 时仅复制右链上的节点",
    "可持久化 FHQ-Treap：split/merge 复制访问节点",
]))

# 2. 主题一：可持久化并查集 · 基础说明卡 INTRO 1
SEC.append(INTRO(
    "可持久化并查集：可持久化数组 + 严格按深度合并",
    what=[P("把并查集所需的 <code>fa[1..n]</code> 与 <code>dep[1..n]</code> 合并存进同一棵可持久化线段树的叶子节点中，抛弃路径压缩、仅用<b>按深度（或按大小）合并</b>控制树高 ≤ <code>⌊log₂n⌋</code>，从而在线支持历史版本的合并、回退与连通性查询。")],
    can=[L([
        "查询连通性 <code>find_node</code>：单次严格 <code>O(log² n)</code>，且<b>零新增节点</b>；",
        "合并两集合：最多调用 2 次可持久化数组单点改（改 <code>fa</code> 一次、同深时 <code>dep+1</code> 一次），增量 <code>O(log n)</code>；",
        "回退到历史版本 <code>k</code>：直接 <code>rt[i] = rt[k]</code>，<code>O(1)</code> 完成。",
    ])],
    frame=[
        T(["数据结构", "单版本复杂度机制", "持久化后的表现与对策"], [
            ["并查集（路径压缩）", "均摊 O(α(n))，单次可能改 O(n) 个 fa", "回退旧版反复触发 O(n) 时空爆炸；对策：改用严格按深度合并"],
            ["Splay 伸展树", "每次查询也旋转改树形态，均摊 O(log n)", "查询必须新建节点且旧版长链可被反复攻击；对策：改用 FHQ-Treap"],
            ["FHQ-Treap", "随机优先级保证树高期望 O(log n)，非均摊", "split / merge 仅沿一条高 O(log n) 链走，复制经过节点即可"],
            ["左偏树", "右链长度严格 ≤ log₂(n + 1)", "merge 只沿右链递归，每次最坏仅新建 O(log n) 个节点"],
        ]),
        C(r'''int build(int l, int r) {
    int u = ++tot;
    if (l == r) { fa[u] = l; dep[u] = 1; return u; }
    int mid = (l + r) >> 1;
    ls[u] = build(l, mid); rs[u] = build(mid + 1, r);
    return u;
}
int find_node(int root, int x) {
    while (true) {
        int p = query_pos(root, 1, n, x);
        if (fa[p] == x) return p;
        x = fa[p];
    }
}''', "叶子同存 fa/dep 与无压缩查找骨架"),
    ],
    cover="覆盖：可持久化并查集定位 / 四类结构持久化适配表",
    think=[
        ("可持久化并查集中，查询 <code>find</code> 时到底能不能偷偷做一次路径压缩来加速？",
         "结论：绝对不能在可持久化并查集里做路径压缩。理由：底层 <code>fa[]</code> 存在可持久化数组里，修改一个 <code>fa[x]</code> 就要在主席树上新开 <code>O(log n)</code> 个节点；如果把路径上所有点都压缩一遍，每次查询不仅会产生大量冗余空间导致 MLE，在反复回退到旧版本的情况下还会被卡成 <code>O(n log n)</code> 节点爆炸。常见错路：只看到某题数据弱没卡空间就加上路径压缩，遇到卡版本回退的数据立即爆内存。"),
    ],
))

# 3. 主题一：推导卡 DERIVE 1（精简为 2 步）
SEC.append(DERIVE(
    "为什么可持久化并查集不能路径压缩，Splay 也难以直接持久化？",
    [P("问题：普通并查集的路径压缩与 Splay 双旋在单版本下都极快，一旦允许「回退到任意历史版本 <code>v</code> 继续操作」，为何均摊优化会当场退化到 <code>O(n)</code>？")],
    [("第一步：历史版本分叉击穿势能均摊",
      [P("均摊分析依赖「一次 <code>O(n)</code> 高代价操作会把长链改好，供后续操作享用」。在可持久化中，对手可以在每次操作前都<b>回退到尚未改好的高势能旧版本 <code>v</code></b>，反复触发同一次 <code>O(n)</code> 代价，时间与节点数瞬间双双爆炸。")],
      [P("验证：若旧版有一条长 <code>n</code> 的链，每次回退查链底，路径压缩会在可持久化数组里连改 <code>n</code> 个下标，单次查询即新开 <code>O(n log n)</code> 个节点并 MLE。")]),
     ("第二步：用最坏 / 期望树高 O(log n) 替代均摊优化",
      [P("并查集删去路径压缩、只留按深度合并，树高严格 ≤ <code>⌊log₂n⌋</code>，查询零写节点；平衡树同理把 Splay 换成期望树高 <code>O(log n)</code> 的 FHQ-Treap，只读查询绝不改节点，写操作只复制路径。"),
       DIAG("compare", cap="为何 FHQ-Treap 易持久化而 Splay 难持久化",
            left=("Splay（难以直接持久化）", [
                "查询/查找操作也必须 splay 旋转改结构",
                "单次最坏深度 O(n)，势能均摊可被回退旧版击穿",
                "旋转同时改父子三代指针，路径复制开销大且难维护",
            ]),
            right=("FHQ-Treap（天然适合持久化）", [
                "随机权值保证期望树高严格 O(log n)，无均摊漏洞",
                "只读查询无需改动任何节点，空间零增量",
                "split/merge 仅走树高路径，直接 new_node 复制即可",
            ]))],
      [P("验证：可持久化并查集合并两集合最多改 1 个 <code>fa</code> 和 1 个 <code>dep</code>，空间增量严格 <code>O(log n)</code>。")])],
    [P("结论：可持久化两条铁律——① 禁用均摊优化，选用最坏/期望树高严格 <code>O(log n)</code> 的结构；② 只读查询零分配节点，写操作仅复制 <code>O(log n)</code> 路径。")],
    cover="覆盖：均摊失效原理 / FHQ-Treap vs Splay 持久化对比",
))

# 4. 主题一：主例题 WALK 1（P3402，精简题面与 3 步）
SEC.append(WALK(
    "可持久化并查集：可持久化数组维护 fa 与按深度合并",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3402" target="_blank" rel="noopener">洛谷 P3402 可持久化并查集</a> <span class="badge diff">省选/NOI-</span> —— <code>n ≤ 10⁵</code> 个集合、<code>m ≤ 2×10⁵</code> 次操作，第 <code>i</code> 次基于版本 <code>i-1</code> 支持合并 <code>1 a b</code>、回退至版本 <code>2 k</code> 与查询连通性 <code>3 a b</code>。')],
    [("① 叶子同存 fa 与 dep 的单点修改函数",
      [P("把 <code>fa</code> 与 <code>dep</code> 存在同一棵可持久化线段树叶子中，比建两棵树省一半节点。修改其中一项时，叶子处必须拷贝保留另一项的旧值。"),
       C(r'''int modify_fa(int pre, int l, int r, int pos, int new_fa) {
    int u = ++tot;
    ls[u] = ls[pre]; rs[u] = rs[pre];
    if (l == r) { fa[u] = new_fa; dep[u] = dep[pre]; return u; }
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = modify_fa(ls[pre], l, mid, pos, new_fa);
    else            rs[u] = modify_fa(rs[pre], mid + 1, r, pos, new_fa);
    return u;
}''', "改父亲同时保留 dep[pre]")],
      [P("<code>add_dep</code> 叶子处同样必须保留 <code>fa[u] = fa[pre]</code>，否则未修改字段清零会导致查找死循环。")]),
     ("② 按深度合并流程与空间估算",
      [P("先用 <code>find_node</code> 查两根叶子下标 <code>pa, pb</code>，若不同则把浅树挂向深树；深度相等时再对深树根调用一次 <code>add_dep</code>。"),
       C(r'''if (fa[pa] != fa[pb]) {
    if (dep[pa] > dep[pb]) swap(pa, pb);
    rt[i] = modify_fa(rt[i], 1, n, fa[pa], fa[pb]);
    if (dep[pa] == dep[pb]) rt[i] = add_dep(rt[i], 1, n, fa[pb]);
}''', "按深度合并核心逻辑"),
       DIAG("flow", cap="可持久化并查集单次合并（操作 1 a b）执行流程", items=[
           "继承上一版本：rt[i] = rt[i - 1]",
           {"c": "pa = find_node(rt[i], a); pb = find_node(rt[i], b);", "t": "查出两元素所在集合根的叶子下标"},
           {"q": "fa[pa] == fa[pb]（已连通）？", "yes": "无需修改，本步结束", "no": "比较 dep[pa] 与 dep[pb]"},
           {"c": "if (dep[pa] > dep[pb]) swap(pa, pb);", "t": "确保 pa 深度不大于 pb"},
           {"c": "rt[i] = modify_fa(rt[i], 1, n, fa[pa], fa[pb]);", "t": "把浅树根 pa 的父亲改为 pb"},
           {"q": "dep[pa] == dep[pb] ？", "yes": "add_dep(rt[i], 1, n, fa[pb]) 使深树高度 +1", "no": "树高不变，结束"},
       ])],
      [P("单次合并最多调用 2 次线段树单点改，节点池按 <code>2n + 2m log₂n ≈ 40 × MAXN</code> 预留最稳妥。")]),
     ("③ 完整可编译程序（P3402）",
      [P("汇总建树、查叶子、改父亲、增深度与三类操作，完整代码如下。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
const int MAXM = MAXN * 40;

int n, m, tot;
int rt[MAXN], ls[MAXM], rs[MAXM], fa[MAXM], dep[MAXM];

int build(int l, int r) {
    int u = ++tot;
    if (l == r) {
        fa[u] = l;
        dep[u] = 1;
        return u;
    }
    int mid = (l + r) >> 1;
    ls[u] = build(l, mid);
    rs[u] = build(mid + 1, r);
    return u;
}

int query_pos(int u, int l, int r, int pos) {
    if (l == r) return u;
    int mid = (l + r) >> 1;
    if (pos <= mid) return query_pos(ls[u], l, mid, pos);
    return query_pos(rs[u], mid + 1, r, pos);
}

int modify_fa(int pre, int l, int r, int pos, int new_fa) {
    int u = ++tot;
    ls[u] = ls[pre];
    rs[u] = rs[pre];
    if (l == r) {
        fa[u] = new_fa;
        dep[u] = dep[pre];
        return u;
    }
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = modify_fa(ls[pre], l, mid, pos, new_fa);
    else rs[u] = modify_fa(rs[pre], mid + 1, r, pos, new_fa);
    return u;
}

int add_dep(int pre, int l, int r, int pos) {
    int u = ++tot;
    ls[u] = ls[pre];
    rs[u] = rs[pre];
    if (l == r) {
        fa[u] = fa[pre];
        dep[u] = dep[pre] + 1;
        return u;
    }
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = add_dep(ls[pre], l, mid, pos);
    else rs[u] = add_dep(rs[pre], mid + 1, r, pos);
    return u;
}

int find_node(int root, int x) {
    while (true) {
        int p = query_pos(root, 1, n, x);
        if (fa[p] == x) return p;
        x = fa[p];
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    rt[0] = build(1, n);
    for (int i = 1; i <= m; ++i) {
        int op;
        cin >> op;
        if (op == 1) {
            int a, b;
            cin >> a >> b;
            rt[i] = rt[i - 1];
            int pa = find_node(rt[i], a);
            int pb = find_node(rt[i], b);
            if (fa[pa] == fa[pb]) continue;
            if (dep[pa] > dep[pb]) swap(pa, pb);
            rt[i] = modify_fa(rt[i], 1, n, fa[pa], fa[pb]);
            if (dep[pa] == dep[pb]) {
                rt[i] = add_dep(rt[i], 1, n, fa[pb]);
            }
        } else if (op == 2) {
            int k;
            cin >> k;
            rt[i] = rt[k];
        } else {
            int a, b;
            cin >> a >> b;
            rt[i] = rt[i - 1];
            int pa = find_node(rt[i], a);
            int pb = find_node(rt[i], b);
            cout << (fa[pa] == fa[pb] ? 1 : 0) << '\n';
        }
    }
    return 0;
}''', "洛谷 P3402 完整代码")],
      [P("离线版本回退题可改建版本树用「可撤销并查集 + DFS」，时间少一个 log 且空间 <code>O(n)</code>；强制在线则用本模板。")])],
    [P("竞赛用法：强制在线查询历史连通性时使用，单次时间 <code>O(log² n)</code>，空间 <code>O((n + m) log n)</code>。")],
    cover="覆盖：可持久化并查集 / 洛谷 P3402",
    tags=["模型：可持久化并查集", "O(m log² n)", "坑：严禁路径压缩"],
    think=[
        ("如果在 <code>modify_fa</code> 里忘了写 <code>dep[u] = dep[pre]</code>，程序会立刻 RE 还是隐蔽地 TLE/WA？",
         "结论：不会立刻 RE，而是隐蔽地把新节点的 <code>dep</code> 清零，破坏按深度合并的树高保障，甚至影响后续合并方向导致 TLE。理由：全局数组默认初始化为 0，新叶子 <code>u</code> 如果只赋值 <code>fa[u]</code> 没拷 <code>dep[pre]</code>，它的深度变成 0（比实际深度小得多）；虽然非根节点暂时不被读取，但若在 <code>add_dep</code> 里漏拷 <code>fa[u] = fa[pre]</code>，则根节点父亲变成 0，下一次 <code>find_node</code> 立即无限死循环或越界。常见错路：只写了一半字段复制，调试半天才发现 <code>fa[u]</code> 变成了 0。"),
    ],
))

# 5. 主题二：可持久化 01-Trie · 基础说明卡 INTRO 2 + 落地卡 WALK 2
SEC.append(INTRO(
    "可持久化 01-Trie：按位路径复制与 latest 左边界过滤",
    what=[P("将每个前缀异或和 <code>s[i]</code> 从高到低按二进制位（如 <code>23 → 0</code>）路径复制插入 01-Trie，每个节点记录子树最大版本号 <code>latest[u]</code>（或子树大小 <code>sz[u]</code> 用于差分）。")],
    can=[L([
        "严格最坏 <code>O(log V)</code> 插入与区间最大 / 最小 / 第 <code>k</code> 大异或查询（无需旋转或随机化）；",
        "查询 <code>[l - 1, r - 1]</code> 只需在 <code>rt[r - 1]</code> 上贪心优先走相反位 <code>b ^ 1</code>，只要 <code>latest[ch[u][b ^ 1]] &gt;= l - 1</code> 即说明该分支在左边界内存在；",
        "推广到树上路径最大异或：令 <code>rt[u]</code> 继承 <code>rt[fa[u]]</code>，用 <code>sz</code> 四树差分即可。",
    ])],
    frame=[
        C(r'''// 哨兵初始化：空节点 0 的最新版本设为 -1，再插入空前缀 s[0] = 0
latest[0] = -1;
rt[0] = ++tot;
insert(0, 23, 0, rt[0]);''', "0 号空前缀与 latest[0] = -1 哨兵"),
        DIAG("mtree", cap="可持久化 01-Trie 插入 5(101) 与 3(011) 后，从 rt[2] 查与 6(110) 异或最大",
             root={
                 "t": "rt[2] lat=2",
                 "kids": [
                     {
                         "t": "lat=2", "e": "0",
                         "kids": [
                             {"t": "lat=2", "e": "1", "kids": [{"t": "s[2]=3", "e": "1"}]},
                         ],
                     },
                     {
                         "t": "lat=1", "e": "1",
                         "kids": [
                             {"t": "lat=1", "e": "0", "kids": [{"t": "s[1]=5", "e": "1"}]},
                         ],
                     },
                 ],
             },
             note="查询 l=2 时过滤 lat >= 1：6(110) 最高位 1 优先走 0 分支（lat=2 >= 1 合法），得 6^3 = 5。"),
    ],
    cover="覆盖：可持久化 01-Trie 结构 / latest 边界过滤图",
    think=[
        ("为什么可持久化 01-Trie 不需要任何旋转或随机化就能保证最坏 <code>O(log V)</code>？",
         "结论：01-Trie 的深度完全由数值的二进制位数决定，与插入顺序无关。理由：若所有数字满足 <code>0 ≤ x &lt; 2^B</code>，则每个数字在 01-Trie 中对应的路径长度严格等于 <code>B</code>（如 <code>B = 24</code> 或 <code>30</code>），既不会退化成链，也没有平衡调整开销，因此插入只需稳定新建 <code>B + 1</code> 个节点。常见错路：把值域上界 <code>B</code> 估小（例如 <code>10⁷</code> 需 24 位却只开了 20 位），导致高位被截断而 WA。"),
    ],
))

SEC.append(WALK(
    "用法 · 可持久化 01-Trie：区间最大异或和",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4735" target="_blank" rel="noopener">洛谷 P4735 最大异或和</a> <span class="badge diff">提高+/省选-</span> —— 支持末尾追加数 <code>A x</code> 与询问 <code>Q l r x</code>：找 <code>p ∈ [l, r]</code> 最大化后缀异或 <code>a[p] ⊕ … ⊕ a[n] ⊕ x</code>（<code>n, m ≤ 3×10⁵</code>，值 ≤ <code>10⁷</code>）。令前缀异或 <code>s[i]</code>，问题等价于在 <code>k ∈ [l-1, r-1]</code> 中最大化 <code>s[k] ⊕ (s[n] ⊕ x)</code>。')],
    [("① 路径复制插入与按位贪心查询",
      [P("每层先把未走分支拷自 <code>pre</code>、向当前位新开节点并写 <code>latest[cur] = idx</code>；查询从第 23 位贪心判 <code>latest[ch[cur][c ^ 1]] &gt;= limit</code>。"),
       C(r'''void insert(int idx, int bit, int pre, int cur) {
    latest[cur] = idx;
    if (bit < 0) return;
    int c = (s[idx] >> bit) & 1;
    ch[cur][c ^ 1] = ch[pre][c ^ 1];
    ch[cur][c] = ++tot;
    insert(idx, bit - 1, ch[pre][c], ch[cur][c]);
}
int query(int cur, int val, int limit) {
    for (int bit = 23; bit >= 0; --bit) {
        int c = (val >> bit) & 1;
        if (latest[ch[cur][c ^ 1]] >= limit) cur = ch[cur][c ^ 1];
        else cur = ch[cur][c];
    }
    return s[latest[cur]] ^ val;
}''', "插入与区间最大异或查询")],
      [P("到达叶子时 <code>latest[cur]</code> 必是满足 <code>&gt;= limit</code> 的合法下标，直接返回 <code>s[latest[cur]] ^ val</code>。")]),
     ("② 完整可编译程序（P4735）",
      [P("总插入最多 <code>6×10⁵</code> 次，每次新建 25 个节点，节点池开 <code>6×10⁵ × 26 ≈ 1.6×10⁷</code>。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 600005;
const int MAXM = MAXN * 26;

int n, m, tot;
int s[MAXN], rt[MAXN];
int ch[MAXM][2], latest[MAXM];

void insert(int idx, int bit, int pre, int cur) {
    latest[cur] = idx;
    if (bit < 0) return;
    int c = (s[idx] >> bit) & 1;
    ch[cur][c ^ 1] = ch[pre][c ^ 1];
    ch[cur][c] = ++tot;
    insert(idx, bit - 1, ch[pre][c], ch[cur][c]);
}

int query(int cur, int val, int limit) {
    for (int bit = 23; bit >= 0; --bit) {
        int c = (val >> bit) & 1;
        if (latest[ch[cur][c ^ 1]] >= limit) cur = ch[cur][c ^ 1];
        else cur = ch[cur][c];
    }
    return s[latest[cur]] ^ val;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    latest[0] = -1;
    rt[0] = ++tot;
    insert(0, 23, 0, rt[0]);
    for (int i = 1; i <= n; ++i) {
        int x;
        cin >> x;
        s[i] = s[i - 1] ^ x;
        rt[i] = ++tot;
        insert(i, 23, rt[i - 1], rt[i]);
    }
    while (m--) {
        char op;
        cin >> op;
        if (op == 'A') {
            int x;
            cin >> x;
            ++n;
            s[n] = s[n - 1] ^ x;
            rt[n] = ++tot;
            insert(n, 23, rt[n - 1], rt[n]);
        } else {
            int l, r, x;
            cin >> l >> r >> x;
            cout << query(rt[r - 1], s[n] ^ x, l - 1) << '\n';
        }
    }
    return 0;
}''', "洛谷 P4735 完整代码")],
      [P("必须先把 <code>latest[0] = -1</code> 再插入 <code>s[0] = 0</code>，才能避免 <code>l = 1</code> 时误进空子节点 0。")])],
    [P("竞赛用法：区间异或最值 / 第 k 大优先前缀可持久化 01-Trie，单次 <code>O(log V)</code>；树上路径版用四树 <code>sz</code> 差分。")],
    cover="覆盖：可持久化 01-Trie / 洛谷 P4735",
    tags=["模型：可持久化01-Trie", "O((n+m) log V)", "坑：latest[0] = -1"],
    think=[
        ("在 P4735 中如果忘了把 <code>latest[0]</code> 设为 <code>-1</code>（默认 0），哪一类询问一定会立刻出错？",
         "结论：所有左端点 <code>l = 1</code> 的询问都会出错。理由：当 <code>l = 1</code> 时，左边界下限 <code>limit = l - 1 = 0</code>；若空节点 0 的 <code>latest[0]</code> 仍为默认值 0，判断条件 <code>latest[ch[cur][c ^ 1]] &gt;= 0</code> 对空儿子竟然也成立，导致指针跳进空节点 0，后续全停在 0 上并最终返回错误的前缀 <code>s[0] ^ val</code>。常见错路：只测试 <code>l &gt;= 2</code> 的样例没发现异常，交上去 WA 一半点。"),
    ],
))

# 6. 主题三：可持久化左偏树 · 基础说明卡 INTRO 3 + 落地卡 WALK 3
SEC.append(INTRO(
    "可持久化左偏树：右链路径复制与树上堆继承",
    what=[P("普通左偏树合并时原地修改 <code>rs[x]</code>；可持久化左偏树在 <code>merge(x, y)</code> 每层先新建副本 <code>u = ++tot</code> 拷贝较小根 <code>x</code>，再把 <code>rs[u]</code> 指向递归合并结果并维护左偏距 <code>d[ls[u]] &gt;= d[rs[u]]</code>。")],
    can=[L([
        "右链长度严格 ≤ <code>⌊log₂(size + 1)⌋</code>，单次合并时空严格 <code>O(log m)</code> 且绝不破坏原堆；",
        "允许树上多个子节点并发共享父节点的候选堆 <code>rt[fa[u]]</code>，是 Eppstein <code>k</code> 短路算法与可回退反悔堆的核心引擎。",
    ])],
    frame=[
        C(r'''int merge_heap(int x, int y) {
    if (!x || !y) return x | y;
    if (val[x] > val[y]) swap(x, y);
    int u = ++tot;
    ls[u] = ls[x]; rs[u] = rs[x];
    val[u] = val[x]; to_v[u] = to_v[x];
    rs[u] = merge_heap(rs[u], y);
    if (d[ls[u]] < d[rs[u]]) swap(ls[u], rs[u]);
    d[u] = d[rs[u]] + 1;
    return u;
}''', "可持久化左偏树 merge 骨架"),
    ],
    cover="覆盖：可持久化左偏树原理 / 右链复制 merge 骨架",
))

SEC.append(WALK(
    "用法 · 可持久化左偏树：k 短路问题的核心堆引擎",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2483" target="_blank" rel="noopener">洛谷 P2483 【模板】k 短路 / [SDOI2010] 魔法猪学院</a> <span class="badge diff">省选/NOI-</span> —— 带权有向图（<code>n ≤ 5000, m ≤ 2×10⁵</code>）与总预算 <code>E</code>，求从 1 到 <code>n</code> 最多走出多少条总权和 ≤ <code>E</code> 的不同路径。反图跑 Dijkstra 建最短路树，任何路径由若干偏离边（增量 <code>Δ = dist[v] + w - dist[u] ≥ 0</code>）唯一决定。')],
    [("① 沿最短路树自顶向下继承父节点的偏离边堆",
      [P("按 <code>dist</code> 升序枚举节点 <code>u ≠ n</code>，把从 <code>u</code> 出发的所有非树边 <code>merge</code> 进 <code>rt[u]</code> 后，再与 <code>rt[fa[u]]</code> 可持久化合并；于是 <code>rt[u]</code> 堆顶即为从 <code>u</code> 到 <code>n</code> 沿树路径上增量最小的偏离边。"),
       C(r'''for (int u : order) {
    if (u == n) continue;
    for (auto &e : non_tree_edges[u])
        rt[u] = merge_heap(rt[u], new_node(e.delta, e.to));
    if (fa[u]) rt[u] = merge_heap(rt[u], rt[fa[u]]);
}''', "树上前缀可持久化堆合并")],
      [P("多个儿子共享 <code>rt[fa[u]]</code> 互不干扰，总建堆时空严格 <code>O(m log m)</code>。")]),
     ("② 优先队列扩展前 k 短路与完整可编译程序",
      [P("每次出队状态 <code>(cost, h)</code> 仅扩展至多 3 个后继：① 替换为左偏树左/右儿子（同层换边）；② 采纳当前偏离边到 <code>to_v[h]</code> 并追加 <code>rt[to_v[h]]</code> 堆顶。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 5005;
const int MAXM = 200005;
const int MAXP = 4500000;
const double INF = 1e18;

struct Edge { int to; double w; };
vector<Edge> G[MAXN], RG[MAXN];

int n, m, tot;
double E, dist_t[MAXN];
int fa[MAXN], fa_edge[MAXN], rt[MAXN];
bool vis[MAXN];

int ls[MAXP], rs[MAXP], d[MAXP], to_v[MAXP];
double val[MAXP];

int new_node(double v, int tv) {
    int u = ++tot;
    val[u] = v; to_v[u] = tv; d[u] = 1;
    ls[u] = rs[u] = 0;
    return u;
}

int merge_heap(int x, int y) {
    if (!x || !y) return x | y;
    if (val[x] > val[y]) swap(x, y);
    int u = ++tot;
    ls[u] = ls[x]; rs[u] = rs[x];
    val[u] = val[x]; to_v[u] = to_v[x];
    rs[u] = merge_heap(rs[u], y);
    if (d[ls[u]] < d[rs[u]]) swap(ls[u], rs[u]);
    d[u] = d[rs[u]] + 1;
    return u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m >> E)) return 0;
    for (int i = 0; i < m; ++i) {
        int u, v; double w;
        cin >> u >> v >> w;
        if (u == n) continue; // 到达终点 n 即停，不能再从 n 出发
        G[u].push_back({v, w});
        RG[v].push_back({u, w});
    }
    fill(dist_t + 1, dist_t + n + 1, INF);
    dist_t[n] = 0.0;
    using Pdi = pair<double, int>;
    priority_queue<Pdi, vector<Pdi>, greater<Pdi>> dij;
    dij.push({0.0, n});
    vector<int> order;
    while (!dij.empty()) {
        auto [du, u] = dij.top(); dij.pop();
        if (vis[u]) continue;
        vis[u] = true;
        order.push_back(u);
        for (auto &e : RG[u]) {
            if (dist_t[e.to] > du + e.w) {
                dist_t[e.to] = du + e.w;
                fa[e.to] = u;
                dij.push({dist_t[e.to], e.to});
            }
        }
    }
    if (dist_t[1] > E) { cout << 0 << '\n'; return 0; }
    for (int u : order) {
        if (u == n) continue;
        bool skipped_tree_edge = false;
        for (auto &e : G[u]) {
            if (dist_t[e.to] >= INF / 2) continue;
            if (!skipped_tree_edge && e.to == fa[u] &&
                fabs(dist_t[e.to] + e.w - dist_t[u]) < 1e-9) {
                skipped_tree_edge = true;
                continue;
            }
            double delta = dist_t[e.to] + e.w - dist_t[u];
            rt[u] = merge_heap(rt[u], new_node(delta, e.to));
        }
        if (fa[u]) rt[u] = merge_heap(rt[u], rt[fa[u]]);
    }
    int ans = 1;
    E -= dist_t[1];
    priority_queue<Pdi, vector<Pdi>, greater<Pdi>> pq;
    if (rt[1]) pq.push({dist_t[1] + val[rt[1]], rt[1]});
    while (!pq.empty()) {
        auto [cost, h] = pq.top(); pq.pop();
        if (cost > E + 1e-12) break;
        E -= cost;
        ++ans;
        if (ls[h]) pq.push({cost - val[h] + val[ls[h]], ls[h]});
        if (rs[h]) pq.push({cost - val[h] + val[rs[h]], rs[h]});
        int nxt = rt[to_v[h]];
        if (nxt) pq.push({cost + val[nxt], nxt});
    }
    cout << ans << '\n';
    return 0;
}''', "洛谷 P2483 完整代码")],
      [P("必须过滤起点为 <code>n</code> 的出边，并用 <code>skipped_tree_edge</code> 仅跳过 1 条最短路树边，防止重边被一并误删。")])],
    [P("竞赛用法：可持久化左偏树用于 <code>k</code> 短路（<code>O((n+m) log m + k log k)</code>）、历史贪心反悔堆与树上祖先候选集维护。")],
    cover="覆盖：可持久化左偏树 / 洛谷 P2483",
    tags=["模型：可持久化左偏树", "O(m log m + k log k)", "坑：过滤终点出边与重边"],
    think=[
        ("在 P2483 的最短路树去重中，如果有多条从 <code>u</code> 到 <code>fa[u]</code> 且权值相同的重边，把它们全部跳过会怎样？",
         "结论：全部跳过会丢失合法的平行路径，导致答案偏小。理由：每条重边在题目中都算一条不同的路径，最短路树只消耗其中恰好 1 条树边，其余相同权值的重边虽然偏离增量 <code>Δ = 0</code>，但走它们会产生新的不同路径，必须照常插进可持久化左偏树。常见错路：只判断 <code>e.to == fa[u]</code> 就直接 <code>continue</code>，把同起终点的所有重边全删光。"),
    ],
))

# 7. 主题四：可持久化平衡树 · 基础说明卡 INTRO 4 + 落地卡 WALK 4
SEC.append(INTRO(
    "可持久化 FHQ-Treap：无旋分裂复制与只读零分配查询",
    what=[P("以期望树高 <code>O(log n)</code> 的 FHQ-Treap 为底座，在 <code>split</code>、<code>merge_tree</code>（以及带懒标记时的 <code>pushdown</code>）中对经过的节点先调用 <code>copy_node</code> 生成副本再改指针，保证绝不污染历史版本。")],
    can=[L([
        "期望 <code>O(log n)</code> 支持任意历史版本的插入、删除、查排名、第 <code>k</code> 小、前驱与后继；",
        "只读查询（排名/第 k 小/前驱/后继）写成纯迭代 BST 查找，<b>零节点分配</b>且直接 <code>rt[i] = rt[v]</code>；",
        "加上 <code>pushdown</code> 复制非空左右儿子后，可进一步实现可持久化文艺平衡树（见挑战 2）。",
    ])],
    frame=[
        T(["操作阶段", "是否需要 copy_node", "原因"], [
            ["<code>split</code> 沿途节点", "必须复制", "断开子树后会改写路径上节点的左右儿子"],
            ["<code>merge_tree</code> 较小优先级根", "删除/翻转时必须复制", "拼接旧版 <code>ls[b], rs[b]</code> 时防止篡改历史版本"],
            ["<code>pushdown</code> 非空左右儿子", "必须先复制再下传标记", "防止翻转标记污染共享该子树的旧版本"],
            ["排名 / 第 k 小 / 前驱 / 后继", "不复制（零分配）", "纯只读 <code>while</code> 下走，<code>rt[i] = rt[v]</code>"],
        ]),
        C(r'''int copy_node(int u) {
    int p = ++tot;
    ls[p] = ls[u]; rs[p] = rs[u];
    val[p] = val[u]; pri[p] = pri[u]; sz[p] = sz[u];
    return p;
}''', "节点浅拷贝函数"),
    ],
    cover="覆盖：可持久化 FHQ-Treap 复制原则 / 防串版规范",
))

SEC.append(WALK(
    "用法 · 可持久化平衡树（FHQ-Treap）：全历史版本排名与前驱后继",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3835" target="_blank" rel="noopener">洛谷 P3835 【模板】可持久化平衡树</a> <span class="badge diff">省选/NOI-</span> —— <code>n ≤ 5×10⁵</code> 次操作，每次基于历史版本 <code>v</code> 执行 6 种经典权值平衡树操作并生成版本 <code>i</code>（前驱/后继不存在输出 <code>±2147483647</code>）。')],
    [("① split / merge 复制路径与只读迭代查询",
      [P("<code>split</code> 与 <code>merge_tree</code> 在改写儿子前均先 <code>copy_node</code>；四种查询全部用只读 <code>while</code> 循环实现，不消耗任何节点池。"),
       C(r'''void split(int u, int k, int &x, int &y) {
    if (!u) { x = y = 0; return; }
    if (val[u] <= k) {
        x = copy_node(u);
        split(rs[x], k, rs[x], y);
        pushup(x);
    } else {
        y = copy_node(u);
        split(ls[y], k, x, ls[y]);
        pushup(y);
    }
}
int get_kth(int u, int k) {
    while (u) {
        if (k <= sz[ls[u]]) u = ls[u];
        else if (k == sz[ls[u]] + 1) return val[u];
        else { k -= sz[ls[u]] + 1; u = rs[u]; }
    }
    return 0;
}''', "路径复制 split 与只读第 k 小")],
      [P("把查询写成纯只读迭代循环而非 <code>split</code>，不仅零空间增量，速度也快 3 倍以上。")]),
     ("② 完整可编译程序（P3835）",
      [P("在 <code>merge_tree</code> 中同样先复制节点再拼接，确保删除操作执行 <code>merge_tree(ls[b], rs[b])</code> 时绝不串改旧版本。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
const int MAXM = MAXN * 50;

int n, tot;
int rt[MAXN], ls[MAXM], rs[MAXM], val[MAXM], sz[MAXM];
unsigned int pri[MAXM];
mt19937 rng(2026074);

inline void pushup(int u) { sz[u] = sz[ls[u]] + sz[rs[u]] + 1; }

int new_node(int v) {
    int p = ++tot;
    val[p] = v; pri[p] = rng(); sz[p] = 1;
    ls[p] = rs[p] = 0;
    return p;
}

int copy_node(int u) {
    int p = ++tot;
    ls[p] = ls[u]; rs[p] = rs[u];
    val[p] = val[u]; pri[p] = pri[u]; sz[p] = sz[u];
    return p;
}

void split(int u, int k, int &x, int &y) {
    if (!u) { x = y = 0; return; }
    if (val[u] <= k) {
        x = copy_node(u);
        split(rs[x], k, rs[x], y);
        pushup(x);
    } else {
        y = copy_node(u);
        split(ls[y], k, x, ls[y]);
        pushup(y);
    }
}

int merge_tree(int x, int y) {
    if (!x || !y) return x | y;
    if (pri[x] < pri[y]) {
        int u = copy_node(x);
        rs[u] = merge_tree(rs[u], y);
        pushup(u);
        return u;
    } else {
        int u = copy_node(y);
        ls[u] = merge_tree(x, ls[u]);
        pushup(u);
        return u;
    }
}

int get_rank(int u, int k) {
    int res = 1;
    while (u) {
        if (k <= val[u]) u = ls[u];
        else { res += sz[ls[u]] + 1; u = rs[u]; }
    }
    return res;
}

int get_kth(int u, int k) {
    while (u) {
        if (k <= sz[ls[u]]) u = ls[u];
        else if (k == sz[ls[u]] + 1) return val[u];
        else { k -= sz[ls[u]] + 1; u = rs[u]; }
    }
    return 0;
}

int get_pre(int u, int k) {
    int ans = -2147483647;
    while (u) {
        if (val[u] < k) { ans = val[u]; u = rs[u]; }
        else u = ls[u];
    }
    return ans;
}

int get_nxt(int u, int k) {
    int ans = 2147483647;
    while (u) {
        if (val[u] > k) { ans = val[u]; u = ls[u]; }
        else u = rs[u];
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) {
        int v, op, x;
        cin >> v >> op >> x;
        if (op == 1) {
            int a, b;
            split(rt[v], x, a, b);
            rt[i] = merge_tree(merge_tree(a, new_node(x)), b);
        } else if (op == 2) {
            int a, b, c;
            split(rt[v], x, a, c);
            split(a, x - 1, a, b);
            if (b) b = merge_tree(ls[b], rs[b]);
            rt[i] = merge_tree(merge_tree(a, b), c);
        } else {
            rt[i] = rt[v];
            if (op == 3) cout << get_rank(rt[v], x) << '\n';
            else if (op == 4) cout << get_kth(rt[v], x) << '\n';
            else if (op == 5) cout << get_pre(rt[v], x) << '\n';
            else cout << get_nxt(rt[v], x) << '\n';
        }
    }
    return 0;
}''', "洛谷 P3835 完整代码")],
      [P("删除不存在的元素时 <code>b == 0</code> 自动保持原树不变，所有版本严格隔离。")])],
    [P("竞赛用法：凡涉及删除合并旧子树或区间懒标记下传，务必在 <code>merge_tree</code> 与 <code>pushdown</code> 中同步复制节点，彻底杜绝共享节点串版。")],
    cover="覆盖：可持久化 FHQ-Treap / 洛谷 P3835",
    tags=["模型：可持久化平衡树", "O(n log n)", "坑：删除合并需防串版"],
    think=[
        ("在 P3835 的删除操作中，执行 <code>b = merge_tree(ls[b], rs[b])</code> 时如果 <code>merge_tree</code> 本身不复制节点，会不会篡改历史版本？",
         "结论：会篡改历史版本，存在极隐蔽的串版 Bug！理由：虽然 <code>split</code> 复制了 <code>b</code> 本身，但 <code>ls[b]</code> 和 <code>rs[b]</code> 仍然是旧版本的原始节点；当 <code>merge_tree(ls[b], rs[b])</code> 沿着 <code>ls[b]</code> 的右链或 <code>rs[b]</code> 的左链合并时，会直接改写旧节点的 <code>rs[]</code> 或 <code>ls[]</code> 与 <code>sz[]</code>，导致历史版本 <code>v</code> 里凭空多出或少了节点。常见错路：只测试了顺次操作未回退旧版本，一旦在删除后回退到 <code>v</code> 立即 WA；正确做法是在 <code>merge_tree</code> 中也调用 <code>copy_node</code>（或单独写一个带复制的 <code>merge_copy</code> 用于删除）。"),
    ],
))

# 7. 易错与动手复现
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（在可持久化结构里写均摊优化）：</b>可持久化并查集顺手加了路径压缩，或试图直接持久化 Splay，都会在反复回退旧版本的数据上 TLE / MLE。",
    "<b>错 2（可持久化 01-Trie 漏初始化 latest[0] = -1）：</b>导致左边界 <code>l = 1</code>（<code>limit = 0</code>）时误把空节点 0 当成合法分支跳进去。",
    "<b>错 3（可持久化 FHQ-Treap 删除或 pushdown 漏复制节点）：</b><code>pushdown</code> 修改左右儿子的翻转标记前，必须先对非空左右儿子各 <code>copy_node</code> 一次再下传，否则历史版本的区间会被一起翻转。",
    "<b>错 4（可持久化左偏树忘记跳过恰 1 条树边）：</b>最短路树重边全部跳过会少算路径，全部保留会把最短路树本身重复计数。",
]))

SEC.append(REPRO(
    "把 P3835 里的 <code>merge_tree</code> 改成先 <code>copy_node</code> 再修改儿子，并构造一组「插入 5 个数 → 记下版本 v → 删除中间元素 → 回退版本 v 查排名和第 k 小」的专项对拍，亲眼验证不复制时历史版本是如何被污染的。",
    "为可持久化并查集写一份 <code>O(nm)</code> 暴力拷贝数组对拍程序，专门构造高频回退版本 0 和深度合并的极限用例，验证 1000 组零偏差。",
))

# 8. 数学补给
M = MATH("四类可持久化结构的时空复杂度总览", [
    T(["数据结构", "单次时间", "单次新增节点", "典型内存估算（2e5~5e5 操作）"], [
        ["可持久化并查集", "O(log² n)", "≤ 2(⌈log₂n⌉ + 1)", "n=1e5, m=2e5 → ~7e6 节点 (~110 MB)"],
        ["可持久化 01-Trie", "O(log V)", "B + 1（常为 25~31）", "6e5 插入 → ~1.5e7 节点 (~180 MB)"],
        ["可持久化左偏树", "O(log m)", "≤ ⌈log₂m⌉ + 1", "2e5 边合并 → ~4e6 节点 (~95 MB)"],
        ["可持久化 FHQ-Treap", "期望 O(log n)", "≈ 2 ln n ~ 4 ln n", "5e5 操作 → ~2.5e7 节点 (~500 MB)"],
    ]),
    P("经验法则：当总节点数逼近 <code>2.5×10⁷</code> 时，尽量把不需要的 64 位字段压缩为 32 位 <code>int</code>，避免使用 <code>struct</code> 产生内存对齐浪费，并在能用只读遍历的查询（如排名、第 k 小、前驱后继）中坚决零分配节点。"),
])

# 9. 自测清单
CHECK = [
    "能从势能均摊的角度讲清为何「路径压缩」与「Splay 旋转」在历史版本分叉下会退化。",
    "能独立写出可持久化并查集（叶子同存 fa/dep，按深度合并）。",
    "能独立写出可持久化 01-Trie 并解释 latest[0] = -1 的边界含义。",
    "能说明可持久化 FHQ-Treap 在删除与 pushdown 时如何保证绝对不污染历史版本。",
]

# 10. 挑战题 1：P5283 [十二省联考 2019] 异或粽子（可持久化 01-Trie + 堆求前 k 大异或和）
CH1 = CH(
    "[十二省联考 2019] 异或粽子", "P5283", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P5283",
    [P("给定长度为 <code>n</code> 的非负整数序列 <code>a[1..n]</code>（<code>n ≤ 5×10⁵</code>，<code>0 ≤ a[i] &lt; 2³²</code>）以及整数 <code>k</code>（<code>k ≤ min(2×10⁵, n(n+1)/2)</code>）。选出 <code>k</code> 个互不相同的区间 <code>[l, r]</code>，最大化这 <code>k</code> 个区间的异或和总和，输出最大总和。")],
    sample="输入：\n3 2\n1 2 3\n\n输出：\n6",
    hint=[
        "把区间异或和转成前缀异或和 <code>s[r] ⊕ s[l-1]</code>（<code>0 ≤ l-1 &lt; r ≤ n</code>）。如果允许任意有序对 <code>(i, j)</code>，前 <code>2k</code> 大的和正好是无序对前 <code>k</code> 大之和的几倍？",
        "固定一个 <code>s[i]</code>，如何用 01-Trie 查它与全局所有 <code>s[0..n]</code> 异或的第 <code>rk</code> 大值？再结合大根堆每次只展开下一个排名！",
    ],
    idea=[
        "设前缀异或和 <code>s[0..n]</code>（<code>s[0] = 0</code>）。由于 <code>s[i] ⊕ s[i] = 0</code>（最小），每对不同下标 <code>(i, j)</code> 在有序对中被计算恰好 2 次，因此求出所有 <code>(n+1)²</code> 个有序对中异或和前 <code>2k</code> 大的总和，最后除以 2 即为答案（甚至不需要可持久化区间限制，当然也可以用可持久化 01-Trie 对每个 <code>r</code> 只查 <code>[0, r-1]</code> 省去 2 倍系数）。",
        "为了紧扣本节可持久化 01-Trie 主题，我们直接用<b>可持久化 01-Trie</b>：将 <code>s[0..n]</code> 依次插入，维护子树大小 <code>sz[u]</code>。对每个右端点 <code>r = 1..n</code>，只在其前缀树 <code>rt[r - 1]</code> 中查询第 <code>rk</code> 大的异或值（精确对应 <code>0 ≤ l-1 &lt; r</code>，绝无重复配对！）。",
        "初始将每个 <code>r ∈ [1, n]</code> 的第 1 大异或值 <code>(query_kth(rt[r - 1], s[r], 1), r, 1)</code> 放入大根堆；循环 <code>k</code> 次，每次弹出堆顶计入答案，若 <code>rk &lt; r</code> 则把 <code>(query_kth(rt[r - 1], s[r], rk + 1), r, rk + 1)</code> 压回堆中。",
        "时间复杂度 <code>O((n + k) log V + k log n)</code>，其中 <code>V = 2³²</code>（32 位无符号整数），空间 <code>O(n log V)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
const int MAXM = MAXN * 34;

int n, k, tot;
unsigned int s[MAXN];
int rt[MAXN], ch[MAXM][2], sz[MAXM];

int insert_trie(int pre, unsigned int val) {
    int root = ++tot;
    int cur = root;
    for (int bit = 31; bit >= 0; --bit) {
        int c = (val >> bit) & 1;
        ch[cur][c ^ 1] = ch[pre][c ^ 1];
        ch[cur][c] = ++tot;
        sz[cur] = sz[pre] + 1;
        cur = ch[cur][c];
        pre = ch[pre][c];
    }
    sz[cur] = sz[pre] + 1;
    return root;
}

unsigned int query_kth(int cur, unsigned int val, int rk) {
    unsigned int res = 0;
    for (int bit = 31; bit >= 0; --bit) {
        int c = (val >> bit) & 1;
        int want = c ^ 1;
        if (sz[ch[cur][want]] >= rk) {
            res |= (1u << bit);
            cur = ch[cur][want];
        } else {
            rk -= sz[ch[cur][want]];
            cur = ch[cur][c];
        }
    }
    return res;
}

struct Node {
    unsigned int val;
    int r, rk;
    bool operator<(const Node &o) const { return val < o.val; }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> k)) return 0;
    rt[0] = insert_trie(0, 0u);
    for (int i = 1; i <= n; ++i) {
        unsigned int x;
        cin >> x;
        s[i] = s[i - 1] ^ x;
        rt[i] = insert_trie(rt[i - 1], s[i]);
    }
    priority_queue<Node> pq;
    for (int r = 1; r <= n; ++r) {
        pq.push({query_kth(rt[r - 1], s[r], 1), r, 1});
    }
    unsigned long long ans = 0;
    for (int step = 0; step < k; ++step) {
        Node cur = pq.top(); pq.pop();
        ans += cur.val;
        if (cur.rk < cur.r) {
            pq.push({query_kth(rt[cur.r - 1], s[cur.r], cur.rk + 1), cur.r, cur.rk + 1});
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("unsigned int s[MAXN];", "元素范围达到 2^32 - 1，必须使用无符号 32 位整型并用 1u << bit 移位，防止符号位溢出"),
        ("if (sz[ch[cur][want]] >= rk)", "相反位子树元素数足够时，第 rk 大异或和该位必为 1；否则减去相反位计数转走同位分支"),
        ("if (cur.rk < cur.r)", "前缀树 rt[r - 1] 内恰有 r 个前缀（s[0..r-1]），因此最多只能查询到第 r 大"),
    ],
    pitfalls=[
        "<code>1 &lt;&lt; 31</code> 在有符号 <code>int</code> 下属于未定义行为且会变成负数，必须写 <code>1u &lt;&lt; bit</code>，答案累加器需用 <code>unsigned long long</code>。",
        "如果采用 <code>2k</code> 全局 01-Trie 写法，注意 <code>k</code> 乘以 2 后可能超过 <code>2×10⁵</code>，且最终结果要除以 2；可持久化版只跑 <code>k</code> 次堆弹出且逻辑更直接。",
    ],
)

# 11. 挑战题 2：P5055 【模板】可持久化文艺平衡树
CH2 = CH(
    "【模板】可持久化文艺平衡树", "P5055", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P5055",
    [P("维护一个支持历史版本的整数序列，共 <code>n ≤ 2×10⁵</code> 次强制在线操作（除版本号与操作类型外，其余参数均需异或 <code>last_ans</code>），每次基于历史版本 <code>v</code> 生成新版本 <code>i</code>：① <code>1 p x</code> 在第 <code>p</code> 个数后插入 <code>x</code>；② <code>2 p</code> 删除第 <code>p</code> 个数；③ <code>3 l r</code> 翻转区间 <code>[l, r]</code>；④ <code>4 l r</code> 查询区间 <code>[l, r]</code> 的元素和。")],
    sample="输入：\n10\n0 1 0 1\n1 1 1 2\n2 4 1 2\n3 1 2 0\n4 4 2 1\n5 3 5 7\n6 4 5 6\n4 1 7 1\n8 3 4 6\n9 4 4 1\n\n输出：\n3\n4\n5\n10",
    hint=[
        "按子树大小 <code>sz</code> 分裂实现序列操作，翻转标记 <code>rev</code> 下传时能直接修改原来的左右儿子吗？",
        "既然每次 <code>pushdown</code> 都要先复制非空左右儿子再把标记打给新儿子，那 <code>merge</code> 时还要不要复制？",
    ],
    idea=[
        "以可持久化 FHQ-Treap 维护序列：每个节点存 <code>ls, rs, val, pri, sz, sum, rev</code>，其中 <code>sum</code> 用 <code>long long</code> 存子树和。",
        "核心不变量：<b>任何时刻绝不原地修改旧版本节点</b>。因此：① <code>pushdown(u)</code> 若 <code>rev[u] == 1</code>，必须先对非空的 <code>ls[u]</code> 和 <code>rs[u]</code> 各自调用 <code>copy_node</code> 生成副本，再交换 <code>ls[u], rs[u]</code> 并将副本的 <code>rev ^= 1</code>；② <code>split_sz</code> 递归前先复制当前节点并 <code>pushdown</code>；③ <code>merge_tree</code> 合并前也先复制较小优先级的根并 <code>pushdown</code>（这样哪怕在删除/查询拼合时也绝对安全）。",
        "查询区间和时可以直接 <code>split</code> 出 <code>[l, r]</code> 取 <code>sum[b]</code>（由于不需保留拆后的树，可直接令 <code>rt[i] = rt[v]</code>，甚至在递归查询时仅携带翻转奇偶性做到零拷贝查询）。这里给出最稳健通用的全复制 <code>split + merge</code> 模板，逻辑统一不易出错。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
const int MAXM = 20000005;

int n, tot;
int rt[MAXN], ls[MAXM], rs[MAXM], val[MAXM], sz[MAXM];
unsigned int pri[MAXM];
bool rev[MAXM];
long long sum[MAXM];
mt19937 rng(20260742);

inline void pushup(int u) {
    sz[u] = sz[ls[u]] + sz[rs[u]] + 1;
    sum[u] = sum[ls[u]] + sum[rs[u]] + val[u];
}

int new_node(int v) {
    int p = ++tot;
    val[p] = v; sum[p] = v; sz[p] = 1;
    pri[p] = rng(); rev[p] = false;
    ls[p] = rs[p] = 0;
    return p;
}

int copy_node(int u) {
    int p = ++tot;
    ls[p] = ls[u]; rs[p] = rs[u];
    val[p] = val[u]; sum[p] = sum[u];
    sz[p] = sz[u]; pri[p] = pri[u]; rev[p] = rev[u];
    return p;
}

void pushdown(int u) {
    if (!rev[u]) return;
    if (ls[u]) ls[u] = copy_node(ls[u]), rev[ls[u]] ^= 1;
    if (rs[u]) rs[u] = copy_node(rs[u]), rev[rs[u]] ^= 1;
    swap(ls[u], rs[u]);
    rev[u] = false;
}

void split_sz(int u, int k, int &x, int &y) {
    if (!u) { x = y = 0; return; }
    int p = copy_node(u);
    pushdown(p);
    if (sz[ls[p]] < k) {
        x = p;
        split_sz(rs[x], k - sz[ls[p]] - 1, rs[x], y);
        pushup(x);
    } else {
        y = p;
        split_sz(ls[y], k, x, ls[y]);
        pushup(y);
    }
}

int merge_tree(int x, int y) {
    if (!x || !y) return x | y;
    if (pri[x] < pri[y]) {
        int u = copy_node(x);
        pushdown(u);
        rs[u] = merge_tree(rs[u], y);
        pushup(u);
        return u;
    } else {
        int u = copy_node(y);
        pushdown(u);
        ls[u] = merge_tree(x, ls[u]);
        pushup(u);
        return u;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    long long last_ans = 0;
    for (int i = 1; i <= n; ++i) {
        int v, op;
        cin >> v >> op;
        if (op == 1) {
            long long p, x;
            cin >> p >> x;
            p ^= last_ans; x ^= last_ans;
            int a, b;
            split_sz(rt[v], (int)p, a, b);
            rt[i] = merge_tree(merge_tree(a, new_node((int)x)), b);
        } else if (op == 2) {
            long long p;
            cin >> p;
            p ^= last_ans;
            int a, b, c;
            split_sz(rt[v], (int)p, a, c);
            split_sz(a, (int)p - 1, a, b);
            rt[i] = merge_tree(a, c);
        } else if (op == 3) {
            long long l, r;
            cin >> l >> r;
            l ^= last_ans; r ^= last_ans;
            int a, b, c;
            split_sz(rt[v], (int)r, a, c);
            split_sz(a, (int)l - 1, a, b);
            if (b) {
                b = copy_node(b);
                rev[b] ^= 1;
            }
            rt[i] = merge_tree(merge_tree(a, b), c);
        } else {
            long long l, r;
            cin >> l >> r;
            l ^= last_ans; r ^= last_ans;
            int a, b, c;
            split_sz(rt[v], (int)r, a, c);
            split_sz(a, (int)l - 1, a, b);
            last_ans = sum[b];
            cout << last_ans << '\n';
            rt[i] = rt[v];
        }
    }
    return 0;
}''',
    explain=[
        ("if (ls[u]) ls[u] = copy_node(ls[u]), rev[ls[u]] ^= 1;", "下传翻转标记前先复制儿子，防止改动共享子树的 rev 标志"),
        ("int u = copy_node(x); pushdown(u);", "先复制再 pushdown，确保原节点 x 的 rev 和左右儿子指针原封不动"),
        ("rt[i] = rt[v];", "查询操作不会改变序列内容，直接复用原版本根指针即可"),
    ],
    pitfalls=[
        "<code>split_sz</code> 中若先在旧节点 <code>u</code> 上调用 <code>pushdown(u)</code>，实际上会原地交换旧节点 <code>u</code> 的左右儿子并把 <code>rev[u]</code> 置 0——注意因为已经把 <code>ls[u]/rs[u]</code> 复制成了新节点，语义等价于惰性计算完翻转，对旧版本结果<b>完全等价</b>！但如果想要绝对零原地写入，也可以先 <code>u = copy_node(u)</code> 再 <code>pushdown(u)</code>。",
        "<code>last_ans</code> 累加区间和可能超过 32 位 <code>int</code>，加密异或读入的 <code>p, x, l, r</code> 必须用 <code>long long</code> 接收后再转 <code>int</code>。",
    ],
)

LESSONS = [LESSON(
    108, "可持久化拓展：并查集、Trie、左偏树与平衡树",
    "掌握可持久化并查集、可持久化 01-Trie、可持久化左偏树与可持久化 FHQ-Treap 四大进阶结构，理解严禁均摊优化的底层原因。",
    85, ["可持久化并查集", "可持久化Trie", "可持久化左偏树", "可持久化Treap"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 可持久化并查集 / 可持久化 Trie / 可持久化平衡树", "《算法竞赛进阶指南》"],
)]
