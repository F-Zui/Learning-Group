# -*- coding: utf-8 -*-
"""第 107 节 · 可持久化线段树（主席树）：静态第 k 小"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P("普通线段树每次修改都会原地覆盖旧节点，历史状态随之消失。<b>可持久化线段树（主席树）</b>通过动态开点与路径复制保留全部历史版本。本节按三个主题依次展开：① 前缀权值主席树与静态区间第 <code>k</code> 小；② 支持历史版本回退的<b>可持久化数组</b>；③ 按前驱位置建模的<b>在线区间数颜色（静态二维数点）</b>。"))
SEC.append(Q("单点修改只影响从根到叶子的 1 条链（共 ⌈log₂n⌉ + 1 个节点）；每次只复制这条链并复用其余未改子树，即可用 O((n + q) log n) 的时空保存全部历史版本。"))
SEC.append(DIAG("steps", cap="主席树解决静态区间第 k 小的四个阶段", items=[
    "离散化原数组到 [1, m]",
    "按位置 1..n 依次建版本 rt[i]",
    "用 rt[r] - rt[l-1] 差分得区间计数",
    "在两棵权值树上同步二分下走",
]))

# 2. 主题一：前缀主席树 · 基础说明卡 INTRO 1
SEC.append(INTRO(
    "可持久化权值线段树（主席树）：动态开点与路径复制",
    what=[P("用动态开点指针 <code>ls[u]</code>、<code>rs[u]</code> 打破堆式 <code>2p / 2p+1</code> 下标绑定；每次基于旧版本 <code>pre</code> 插入单点时，仅新建根到叶路径上的 <code>⌈log₂m⌉ + 1</code> 个节点，未修改那一侧直接指向旧版本子树，从而共享绝大部分节点。")],
    can=[L([
        "<code>O(n log n)</code> 建出 <code>n</code> 个前缀权值版本，单次静态区间第 <code>k</code> 小查询 <code>O(log n)</code>；",
        "支持任意区间 <code>[l, r]</code> 的值域计数（落在 <code>[x, y]</code> 的个数）、区间严格众数与树上路径第 <code>k</code> 小；",
        "空间复杂度 <code>O(n log m)</code>，节点池通常按 <code>N × (⌈log₂N⌉ + 5)</code> 开 <code>25×N ~ 32×N</code>。",
    ])],
    frame=[
        T(["核心数组 / 接口", "作用与注意事项"], [
            ["<code>rt[i]</code>", "第 <code>i</code> 个前缀版本的根节点编号（静态第 k 小直接令 <code>rt[0] = 0</code> 省建空树）"],
            ["<code>ls[u], rs[u], cnt[u]</code>", "动态开点左右儿子下标与当前值域区间内的元素计数"],
            ["<code>update(pre, l, r, pos)</code>", "先拷贝 <code>ls[u]=ls[pre], rs[u]=rs[pre], cnt[u]=cnt[pre]+1</code>，再递归修改单侧"],
            ["<code>query(u, v, l, r, k)</code>", "同步携带 <code>u = rt[l-1], v = rt[r]</code>，用 <code>cnt[ls[v]] - cnt[ls[u]]</code> 决定走向"],
        ]),
        C(r'''int update(int pre, int l, int r, int pos) {
    int u = ++tot;
    ls[u] = ls[pre]; rs[u] = rs[pre];
    cnt[u] = cnt[pre] + 1;
    if (l == r) return u;
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = update(ls[pre], l, mid, pos);
    else            rs[u] = update(rs[pre], mid + 1, r, pos);
    return u;
}''', "路径复制单点加 1 骨架"),
        DIAG("btree", cap="版本 v2 在 [1,4] 中插入值 2：仅新建标 * 的 3 个节点，[3,4] 与 [1,1] 直接复用 v1",
             root={
                 "t": "v2*:[1,4]=2",
                 "kids": [
                     {
                         "t": "v2*:[1,2]=2",
                         "kids": [
                             {"t": "v1:[1,1]=1", "e": "复用"},
                             {"t": "v2*:[2,2]=1", "e": "新建"},
                         ],
                     },
                     {"t": "v1:[3,4]=0", "e": "复用"},
                 ],
             },
             note="v1 已有元素 1（总计 1）；v2 插入元素 2，只新开 3 个节点，左右孩子通过数组 ls[]/rs[] 指向旧节点或新节点。"),
    ],
    cover="覆盖：可持久化线段树定义 / 动态开点与路径复制图",
    think=[
        ("为什么要把 <code>ls[u] = ls[pre]; rs[u] = rs[pre];</code> 写在递归之前？如果漏掉未修改那一侧的复制会怎样？",
         "结论：必须在递归前把旧节点的左右儿子都完整拷给新节点，漏掉任意一侧都会导致半棵子树丢失。理由：新建节点 <code>u</code> 的 <code>ls[u]</code> 与 <code>rs[u]</code> 默认为 0（空树），递归只覆盖被修改的那一侧，另一侧如果没继承 <code>pre</code> 的指针，就等于把历史版本里另外一半元素全部清零。常见错路：只写了 <code>ls[u] = update(...)</code> 却忘了 <code>rs[u] = rs[pre]</code>，样例往往会在查询右半值域时直接返回 0 或越界。"),
    ],
))

# 3. 主题一：推导卡 DERIVE 1（精简为 2 步）
SEC.append(DERIVE(
    "为什么能存下 n 个版本不爆空间，且任意区间可差分？",
    [P("问题：给定长为 <code>n = 2×10⁵</code> 的静态数组，若为每个前缀 <code>[1, i]</code> 单独建完整权值树需 <code>4nm ≈ 1.6×10¹¹</code> 个节点。如何既省空间又支持任意区间 <code>[l, r]</code> 的第 <code>k</code> 小查询？")],
    [("第一步：相邻版本仅差 1 条根到叶路径",
      [P("前缀 <code>[1, i]</code> 相比 <code>[1, i-1]</code> 仅多插入 1 个元素 <code>a[i]</code>，只有包含 <code>id(a[i])</code> 的一条链计数 +1，其余子树完全复用于 <code>rt[i-1]</code>。离散化后值域 <code>m ≤ 2×10⁵</code>，树高不超过 <code>⌈log₂m⌉ + 1 = 19</code>，<code>n</code> 个版本总共只需约 <code>3.8×10⁶</code> 个节点。")],
      [P("验证：从空版本 <code>rt[0] = 0</code> 起步（<code>ls[0]=rs[0]=cnt[0]=0</code>），无需显式 <code>build</code> 空树，还能再省 <code>2m</code> 个节点。")]),
     ("第二步：同构前缀树的可减性与同步二分",
      [P("所有版本共享完全相同的值域划分 <code>[1, m]</code>，因此区间 <code>[l, r]</code> 在任意值域节点上的频次严格等于 <code>cnt[v] - cnt[u]</code>（其中 <code>v</code> 走 <code>rt[r]</code>、<code>u</code> 走 <code>rt[l-1]</code>）。每层算出左半差分计数 <code>left_cnt</code>：若 <code>k ≤ left_cnt</code> 则双指针同步入左，否则令 <code>k -= left_cnt</code> 同步入右。"),
       DIAG("rangebars", cap="前缀树差分得到任意区间 [3, 6] 的权值分布（以序列 [5, 2, 8, 2, 7, 3, 9, 1] 为例）", n=8,
            items=[
                ("rt[6] 前缀", 1, 6, "元素 {5,2,8,2,7,3}"),
                ("rt[2] 前缀", 1, 2, "元素 {5,2}"),
                ("rt[6]-rt[2]", 3, 6, "目标 [3,6]={8,2,7,3}"),
            ],
            note="两棵树在每个值域节点上同步作差，等价于在 [3, 6] 专属的权值线段树上查询。")],
      [P("验证：对 <code>[3, 6] = {8, 2, 7, 3}</code> 查第 3 小：左半 <code>{2, 3}</code> 差分计数 <code>2 &lt; 3</code>，带着 <code>k - 2 = 1</code> 同步走右，在 <code>{7, 8}</code> 中得第 1 小 <code>7</code>。")])],
    [P("结论：路径复制 + 前缀差分实现 <code>O(n log n)</code> 预处理与 <code>O(log n)</code> 单次静态区间第 <code>k</code> 小查询。")],
    cover="覆盖：节点数上界推导 / 前缀可减性 / 同步二分",
    think=[
        ("静态第 k 小一定要先 build 一棵空树 <code>rt[0]</code> 吗？直接让 <code>rt[0] = 0</code> 有什么区别？",
         "结论：静态第 k 小不需要预先 build 空树，直接令 <code>rt[0] = 0</code> 既正确又省空间。理由：空节点 0 的 <code>ls[0] = rs[0] = cnt[0] = 0</code>，任何从 0 节点继续向下复制的链都会自动继承 0，且查询时在 0 节点上读到的计数恒为 0，与显式空树完全等价，还能省去 <code>2m</code> 个空节点。常见错路：把「可持久化数组（P3919，需要初始值 <code>a[i]</code>）」和「主席树空前缀」混为一谈，前者必须 <code>build</code> 写入初值，后者完全不必。"),
    ],
))

# 4. 主题一：主例题 WALK 1（P3834，精简题面与 3 步）
SEC.append(WALK(
    "静态区间第 k 小：前缀主席树与同步二分",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3834" target="_blank" rel="noopener">洛谷 P3834 【模板】可持久化线段树 2</a> <span class="badge diff">提高+/省选-</span> —— 给定长为 <code>n ≤ 2×10⁵</code>（<code>|a[i]| ≤ 10⁹</code>）的静态数组与 <code>m ≤ 2×10⁵</code> 次询问，每次求区间 <code>a[l..r]</code> 中第 <code>k</code> 小的值。')],
    [("① 离散化并依次建立 n 个前缀版本",
      [P("将原数组拷贝排序去重映射到 <code>[1, len]</code>（规避负数下标并把树高压缩到 19），节点池按 <code>25 × MAXN</code> 预留，顺序从 <code>rt[i-1]</code> 派生 <code>rt[i]</code>。"),
       C(r'''for (int i = 1; i <= n; ++i) b[i] = a[i];
sort(b + 1, b + n + 1);
int len = (int)(unique(b + 1, b + n + 1) - (b + 1));
for (int i = 1; i <= n; ++i) {
    int pos = (int)(lower_bound(b + 1, b + len + 1, a[i]) - b);
    rt[i] = update(rt[i - 1], 1, len, pos);
}''', "离散化与前缀建树")],
      [P("离散化后树高严格 ≤ 19，比直接值域 <code>[-10⁹, 10⁹]</code> 动态开点节省近 40% 内存且无负数截断隐患。")]),
     ("② 双指针同步二分查询第 k 小",
      [P("入口传入 <code>(rt[l - 1], rt[r])</code>，每层用 <code>cnt[ls[v]] - cnt[ls[u]]</code> 算出左半频次决定走向。"),
       C(r'''int query(int u, int v, int l, int r, int k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    int left_cnt = cnt[ls[v]] - cnt[ls[u]];
    if (k <= left_cnt) return query(ls[u], ls[v], l, mid, k);
    return query(rs[u], rs[v], mid + 1, r, k - left_cnt);
}''', "双指针同步二分"),
       DIAG("flow", cap="主席树 query(u, v, l, r, k) 的核心逻辑流", items=[
           "入口：u = rt[l-1], v = rt[r]，区间 [1, len]",
           {"q": "l == r（到达叶子）？", "yes": "返回离散化下标 l，输出 b[l]", "no": "继续二分"},
           {"c": "left_cnt = cnt[ls[v]] - cnt[ls[u]];", "t": "算出区间 [l, r] 在左半值域的元素总数"},
           {"q": "k <= left_cnt ？", "yes": "同步入左：query(ls[u], ls[v], l, mid, k)", "no": "同步入右：query(rs[u], rs[v], mid+1, r, k - left_cnt)"},
       ])],
      [P("减法方向必须是 <code>rt[r] - rt[l - 1]</code>，进右子树时别忘把 <code>k</code> 减去 <code>left_cnt</code>。")]),
     ("③ 完整可编译程序（P3834）",
      [P("汇总离散化、路径复制建树与同步二分，叶子返回离散化编号 <code>id</code> 后输出原值 <code>b[id]</code>。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
const int MAXM = MAXN * 25;

int n, m, len, tot;
int a[MAXN], b[MAXN], rt[MAXN];
int ls[MAXM], rs[MAXM], cnt[MAXM];

int update(int pre, int l, int r, int pos) {
    int u = ++tot;
    ls[u] = ls[pre];
    rs[u] = rs[pre];
    cnt[u] = cnt[pre] + 1;
    if (l == r) return u;
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = update(ls[pre], l, mid, pos);
    else rs[u] = update(rs[pre], mid + 1, r, pos);
    return u;
}

int query(int u, int v, int l, int r, int k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    int left_cnt = cnt[ls[v]] - cnt[ls[u]];
    if (k <= left_cnt) return query(ls[u], ls[v], l, mid, k);
    return query(rs[u], rs[v], mid + 1, r, k - left_cnt);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        b[i] = a[i];
    }
    sort(b + 1, b + n + 1);
    len = (int)(unique(b + 1, b + n + 1) - (b + 1));
    for (int i = 1; i <= n; ++i) {
        int pos = (int)(lower_bound(b + 1, b + len + 1, a[i]) - b);
        rt[i] = update(rt[i - 1], 1, len, pos);
    }
    for (int i = 1; i <= m; ++i) {
        int l, r, k;
        cin >> l >> r >> k;
        int id = query(rt[l - 1], rt[r], 1, len, k);
        cout << b[id] << '\n';
    }
    return 0;
}''', "洛谷 P3834 完整代码")],
      [P("总时间 <code>O((n + m) log n)</code>，空间 <code>O(n log n)</code>；若需查区间内数值落在 <code>[x, y]</code> 的个数，只需在同一组树上做常规区间和作差。")])],
    [P("识别信号：静态序列（无单点修改）+ 在线多次区间排名 / 第 k 小 / 值域计数。")],
    cover="覆盖：洛谷 P3834 / 静态区间第 k 小",
    tags=["模型：主席树", "O((n+m) log n)", "坑：空间 25 倍"],
    think=[
        ("如果把查询里的 <code>rt[l - 1]</code> 错写成 <code>rt[l]</code>，会漏掉什么？样例能查出来吗？",
         "结论：写成 <code>rt[l]</code> 会把左端点元素 <code>a[l]</code> 本身也减掉，导致查询区间从 <code>[l, r]</code> 缩水成 <code>(l, r]</code>。理由：<code>rt[i]</code> 统计的是闭区间 <code>[1, i]</code> 的频次，根据前缀和差分恒等式，闭区间 <code>[l, r]</code> 必须用 <code>[1, r] - [1, l-1]</code>；当 <code>l == r</code> 时 <code>rt[r] - rt[l]</code> 恒为 0，连第 1 小都查不到。常见错路：习惯性传 <code>(rt[l], rt[r])</code>，导致 <code>l == r</code> 的单点查询全部输出最大值 <code>b[len]</code>。"),
    ],
))

# 5. 主题二：可持久化数组 · 基础说明卡 INTRO 2 + 落地卡 WALK 2
SEC.append(INTRO(
    "可持久化数组：带历史版本的下标线段树",
    what=[P("以数组下标 <code>[1, n]</code> 建可持久化线段树，仅叶子节点保存 <code>val[u] = a[l]</code>。与静态第 k 小空前缀不同，0 号版本必须先 <code>build(1, n)</code> 写入初始数组。")],
    can=[L([
        "基于任意历史版本 <code>v</code> 单点修改并派生新版本：<code>O(log n)</code> 时间与节点增量；",
        "查询任意历史版本 <code>v</code> 的 <code>a[loc]</code>：<code>O(log n)</code> 时间、<b>零新增节点</b>（直接 <code>rt[i] = rt[v]</code> 继承版本号）；",
        "作为第 108 节可持久化并查集等一切依赖数组的历史版本结构的底层引擎。",
    ])],
    frame=[
        T(["操作", "实现要点与复杂度"], [
            ["<code>build(1, n)</code>", "构建初始 <code>rt[0]</code>，消耗 <code>2n - 1</code> 个节点，叶子写 <code>val[u] = a[l]</code>"],
            ["<code>modify(rt[v], 1, n, loc, val)</code>", "路径复制新开 ≤ <code>⌈log₂n⌉ + 1</code> 个节点，叶子改写新值"],
            ["<code>query(rt[v], 1, n, loc)</code>", "纯只读二分下走，版本直接复用 <code>rt[i] = rt[v]</code>"],
        ]),
    ],
    cover="覆盖：可持久化数组定义 / 三接口与复杂度",
    think=[
        ("在可持久化线段树上如果需要同时支持「区间加」和「可持久化」，直接把普通线段树的 pushdown 照搬过来会发生什么？",
         "结论：直接照搬原地 pushdown 会破坏历史版本，必须改成「标记永久化」或「下传时先复制两个儿子节点」。理由：pushdown 会修改左右儿子的 <code>sum</code> 与 <code>tag</code>，但左右儿子可能正被之前的历史版本共享；一旦原地改写，旧版本的查询结果会立刻串味。常见错路：在可持久化区间修改题里照抄普通线段树模板，结果单次修改没建新儿子，导致回退历史版本时输出被污染的数值。"),
    ],
))

SEC.append(WALK(
    "用法 · 可持久化数组：支持回退历史版本的单点改与单点查",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3919" target="_blank" rel="noopener">洛谷 P3919 【模板】可持久化线段树 1（可持久化数组）</a> <span class="badge diff">提高+/省选-</span> —— 长 <code>n ≤ 10⁶</code> 的数组，<code>m ≤ 10⁶</code> 次操作，每次基于历史版本 <code>v</code> 单点修改或单点查询并生成版本 <code>i</code>。')],
    [("① 建初始版本 rt[0] 与修改/查询函数",
      [P("先递归 <code>build(1, n)</code> 建立 <code>rt[0]</code>；修改时路径复制，查询时只读并令 <code>rt[i] = rt[v]</code> 零开销完成版本继承。"),
       C(r'''int build(int l, int r) {
    int u = ++tot;
    if (l == r) { val[u] = a[l]; return u; }
    int mid = (l + r) >> 1;
    ls[u] = build(l, mid);
    rs[u] = build(mid + 1, r);
    return u;
}
int modify(int pre, int l, int r, int pos, int v) {
    int u = ++tot;
    ls[u] = ls[pre]; rs[u] = rs[pre];
    if (l == r) { val[u] = v; return u; }
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = modify(ls[pre], l, mid, pos, v);
    else            rs[u] = modify(rs[pre], mid + 1, r, pos, v);
    return u;
}''', "build 与 modify 核心")],
      [P("查询操作不修改任何节点，切忌在查询时也复制链导致空间白白翻倍。")]),
     ("② 完整可编译程序（适配 n, m <= 10⁶）",
      [P("<code>n, m = 10⁶</code> 时树高最多 21，节点总数约 <code>2.3×10⁷</code>，数组开 <code>2.5×10⁷</code>（约 300 MB，满足 512 MB 限制）。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
const int MAXM = 25000005;

int n, m, tot;
int a[MAXN], rt[MAXN];
int ls[MAXM], rs[MAXM], val[MAXM];

int build(int l, int r) {
    int u = ++tot;
    if (l == r) {
        val[u] = a[l];
        return u;
    }
    int mid = (l + r) >> 1;
    ls[u] = build(l, mid);
    rs[u] = build(mid + 1, r);
    return u;
}

int modify(int pre, int l, int r, int pos, int v) {
    int u = ++tot;
    ls[u] = ls[pre];
    rs[u] = rs[pre];
    if (l == r) {
        val[u] = v;
        return u;
    }
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = modify(ls[pre], l, mid, pos, v);
    else rs[u] = modify(rs[pre], mid + 1, r, pos, v);
    return u;
}

int query(int u, int l, int r, int pos) {
    if (l == r) return val[u];
    int mid = (l + r) >> 1;
    if (pos <= mid) return query(ls[u], l, mid, pos);
    return query(rs[u], mid + 1, r, pos);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    rt[0] = build(1, n);
    for (int i = 1; i <= m; ++i) {
        int v, op, loc;
        cin >> v >> op >> loc;
        if (op == 1) {
            int value;
            cin >> value;
            rt[i] = modify(rt[v], 1, n, loc, value);
        } else {
            cout << query(rt[v], 1, n, loc) << '\n';
            rt[i] = rt[v];
        }
    }
    return 0;
}''', "洛谷 P3919 完整代码")],
      [P("总时间 <code>O((n + m) log n)</code>；若题目允许离线，可建操作版本树 DFS 回溯撤销把空间压到 <code>O(n)</code>，强制在线则必须使用本卡模板。")])],
    [P("竞赛用法：任何依赖普通数组（如并查集 <code>fa[]</code>）又要求强制在线访问历史版本的结构，只需把底层数组替换为可持久化数组，单次读写由 <code>O(1)</code> 变为 <code>O(log n)</code>。")],
    cover="覆盖：可持久化数组 / 洛谷 P3919",
    tags=["模型：可持久化数组", "O((n+m) log n)", "坑：千万级节点池"],
))

# 6. 主题三：在线区间数颜色（轻量变体 · 用法卡 WALK 3）
SEC.append(WALK(
    "用法 · 在线区间数颜色：按前驱位置建主席树",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1972" target="_blank" rel="noopener">洛谷 P1972 [SDOI2009] HH的项链</a> <span class="badge diff">提高+/省选-</span> —— 在线询问长 <code>n</code> 的颜色序列任意区间 <code>[l, r]</code> 中不同颜色的种数。记 <code>pre[i]</code> 为 <code>a[i]</code> 左侧最近相同颜色下标（无则为 0），则问题等价于统计 <code>i ∈ [l, r]</code> 中满足 <code>pre[i] &lt; l</code> 的点数。')],
    [("① 按 pre[i] 建主席树并做前缀值域和查询",
      [P("扫描序列维护 <code>last_pos[a[i]]</code>，把 <code>pre[i]</code> 直接插进值域 <code>[0, n]</code> 的主席树（0 直接纳入值域省去偏移）；询问 <code>[l, r]</code> 即在 <code>rt[r] - rt[l - 1]</code> 上统计 <code>[0, l - 1]</code> 的计数和。"),
       C(r'''int query_prefix(int u, int v, int l, int r, int lim) {
    if (r <= lim) return cnt[v] - cnt[u];
    int mid = (l + r) >> 1;
    int res = query_prefix(ls[u], ls[v], l, mid, lim);
    if (lim > mid) res += query_prefix(rs[u], rs[v], mid + 1, r, lim);
    return res;
}''', "统计 pre[i] <= l - 1 的个数")],
      [P("由于查询区间左端恒为 <code>0</code>，只需传右边界 <code>lim = l - 1</code>，当 <code>r &lt;= lim</code> 时整棵子树打包相减，常数更小。")]),
     ("② 完整可编译程序（在线二维数点写法）",
      [P("在线主席树写法可无缝推广到一切强制在线的静态二维数点（如 <code>a[i] ∈ [x, y]</code> 计数、区间 MEX 等）。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
const int MAXV = 1000005;
const int MAXM = MAXN * 24;

int n, m, tot;
int a[MAXN], last_pos[MAXV], rt[MAXN];
int ls[MAXM], rs[MAXM], cnt[MAXM];

int update(int pre, int l, int r, int pos) {
    int u = ++tot;
    ls[u] = ls[pre];
    rs[u] = rs[pre];
    cnt[u] = cnt[pre] + 1;
    if (l == r) return u;
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = update(ls[pre], l, mid, pos);
    else rs[u] = update(rs[pre], mid + 1, r, pos);
    return u;
}

int query_prefix(int u, int v, int l, int r, int lim) {
    if (r <= lim) return cnt[v] - cnt[u];
    int mid = (l + r) >> 1;
    int res = query_prefix(ls[u], ls[v], l, mid, lim);
    if (lim > mid) res += query_prefix(rs[u], rs[v], mid + 1, r, lim);
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        int p = last_pos[a[i]];
        last_pos[a[i]] = i;
        rt[i] = update(rt[i - 1], 0, n, p);
    }
    cin >> m;
    while (m--) {
        int l, r;
        cin >> l >> r;
        cout << query_prefix(rt[l - 1], rt[r], 0, n, l - 1) << '\n';
    }
    return 0;
}''', "在线主席树数颜色完整代码")],
      [P("对区间 <code>[3, 5]</code>（颜色 <code>3, 4, 3</code>），<code>pre</code> 为 <code>0, 0, 3</code>，满足 <code>pre &lt; 3</code> 的恰有 2 个，单次查询严格 <code>O(log n)</code>。")])],
    [P("竞赛用法：任何「静态二维偏序计数」（<code>x ∈ [l, r]</code> 且 <code>y ∈ [L, R]</code>）把 <code>x</code> 当版本号、<code>y</code> 当权值下标即可用主席树在线 <code>O(log n)</code> 回答；离线题优先扫描线+树状数组省空间。")],
    cover="覆盖：主席树二维数点 / 洛谷 P1972",
    tags=["模型：二维数点", "O((n+m) log n)", "坑：前驱下标 0 边界"],
    think=[
        ("如果题目把「离线区间数颜色」改成「强制在线区间数颜色」，为何树状数组离线做法失效，而主席树依然成立？",
         "结论：树状数组扫描线必须把所有询问按右端点排序后离线处理，一旦强制在线加密输入就无法排序；主席树保留了所有前缀 <code>r</code> 的快照，允许以任意顺序在线查询。理由：离线扫描线只在当前右端点 <code>r</code> 维护「每种颜色最后一次出现位置」的 0/1 标记，无法回退到任意旧的 <code>r</code>；而主席树把全部 <code>n</code> 个前缀的 <code>pre[i]</code> 分布持久化在内存中，拿到加密解密后的 <code>[l, r]</code> 即可立即作差。常见错路：只背了 P1972 的树状数组离线板子，遇到强制在线变体时不知如何转型。"),
    ],
))

# 6. 易错对比图 + WARN + REPRO
SEC.append(DIAG("compare", cap="主席树常见空间/查询失误对比",
                left=("易踩坑写法", [
                    "节点池只开 4×N → 建几十个版本就数组越界 RE",
                    "查询传 (rt[l], rt[r]) → 漏掉左端点 a[l]",
                    "离散化后查原值或忘记还原 b[id] → 输出排名而非数值",
                ]),
                right=("规范写法", [
                    "节点池按 N × (⌈log₂N⌉ + 4) 开 25×N 以上",
                    "闭区间 [l, r] 严格传 (rt[l - 1], rt[r])",
                    "值域用 [1, len]，叶子返回下标 id 后输出 b[id]",
                ])))

SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（空间倍数开小）：</b>习惯普通线段树的 <code>4×N</code>，导致主席树在 <code>n = 2×10⁵</code> 时瞬间越界 RE；应按 <code>N × (⌈log₂N⌉ + 5)</code> 估算（通常开 <code>25×N</code> ~ <code>32×N</code>），若含多次修改则把修改次数一并计入。",
    "<b>错 2（区间差分边界写错）：</b>查询 <code>[l, r]</code> 时误传 <code>rt[l]</code> 与 <code>rt[r]</code>，把 <code>a[l]</code> 减掉；正确写法是 <code>rt[l - 1]</code> 与 <code>rt[r]</code>。",
    "<b>错 3（右走忘记减左子树计数）：</b><code>query</code> 进入右子树时忘记把 <code>k</code> 更新为 <code>k - left_cnt</code>，导致所有落在右半值域的答案全部偏大甚至越界。",
    "<b>错 4（复制顺序错误或未离散化负数）：</b>若直接在未离散化的 <code>[-10⁹, 10⁹]</code> 上递归，<code>(l + r) &gt;&gt; 1</code> 在负数区间不会出错但直接 <code>(l + r) / 2</code> 会向零截断导致死循环；尽量离散化到 <code>[1, len]</code>。",
]))

SEC.append(REPRO(
    "关掉页面独立默写 P3834 模板（离散化 + update + query），写一份 <code>O(n log n)</code> 暴力拷贝排序程序，对 <code>n = 100</code>、含大量重复值和负数的随机数据对拍 1000 组。",
    "刻意把 <code>k - left_cnt</code> 改成 <code>k</code> 或把 <code>rt[l - 1]</code> 改成 <code>rt[l]</code>，观察对拍抓出的最小反例，加深对二分偏移和差分边界的肌肉记忆。",
))

# 7. 数学补给
M = MATH("主席树的节点数上界与内存精确估算", [
    P("设值域大小为 <code>m</code>，共进行 <code>u</code> 次单点插入（或修改），初始空树 <code>rt[0] = 0</code>。每次插入经过的区间长度依次减半：<code>m → ⌈m/2⌉ → … → 1</code>，路径上的节点个数严格不超过 <code>⌈log₂m⌉ + 1</code>。"),
    P("对于 <code>n = 2×10⁵</code> 的静态第 k 小：<code>⌈log₂(2×10⁵)⌉ + 1 = 19</code>，总节点数 <code>tot ≤ 3.8×10⁶</code>。每个节点存 <code>ls, rs, cnt</code> 三个 32 位 <code>int</code>（共 12 字节），实际内存约 <code>3.8×10⁶ × 12 B ≈ 45.6 MB</code>；即便数组开到 <code>25 × 2×10⁵ = 5×10⁶</code>，也仅占 <code>60 MB</code>，远低于常见 128MB / 256MB 限制。"),
    P("若题目支持树上路径第 k 小（如挑战 2），树上每个节点继承其父节点版本 <code>rt[u] = update(rt[fa[u]], ...)</code>，节点总数仍恰好为 <code>n × (⌈log₂m⌉ + 1)</code>，与序列主席树完全同阶。"),
])

# 8. 自测清单
CHECK = [
    "能解释为何每次单点修改只新建 ⌈log₂m⌉ + 1 个节点，并准确算出给定 n、m 下的数组大小与内存（MB）。",
    "能不看代码默写 P3834 静态区间第 k 小，以及 P3919 可持久化数组两套模板。",
    "能说明为什么主席树要求维护的信息满足「可减性」，以及不能直接照搬原地 pushdown 的原因。",
    "能把树上路径 (u, v) 的点集表示为 rt[u] + rt[v] - rt[lca] - rt[fa[lca]] 并完成同步二分。",
]

# 9. 挑战题 1：P3567 [POI 2014] KUR-Couriers（区间绝对众数）
CH1 = CH(
    "[POI 2014] KUR-Couriers（区间严格众数）", "P3567", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P3567",
    [P("给定长度为 <code>n</code> 的正整数序列 <code>a[1..n]</code>（<code>1 ≤ a[i] ≤ n ≤ 5×10⁵</code>）与 <code>m</code> 次询问（<code>m ≤ 5×10⁵</code>）。每次询问给出区间 <code>[l, r]</code>，若区间内存在某个数出现次数<b>严格大于</b>区间长度的一半（即 <code>&gt; (r - l + 1) / 2</code>），输出这个数；否则输出 <code>0</code>。")],
    sample="输入：\n7 5\n1 1 3 2 3 4 3\n1 3\n1 4\n3 7\n1 7\n6 6\n\n输出：\n1\n0\n3\n0\n4",
    hint=[
        "一个区间里最多有几个数出现次数严格超过区间长度的一半？",
        "在主席树的每个节点上，左半值域总频次和右半值域总频次最多有几侧能严格大于 <code>half = (r - l + 1) / 2</code>？",
    ],
    idea=[
        "记 <code>half = (r - l + 1) / 2</code>。若区间 <code>[l, r]</code> 存在出现次数严格大于 <code>half</code> 的数，则该数必然唯一，且它所在的那一侧子树（左半值域或右半值域）的差分计数一定严格大于 <code>half</code>。",
        "不可能同时有左右两侧计数都严格大于 <code>half</code>（因为总和等于区间长度），因此每层最多只会向一个方向递归！",
        "从 <code>rt[l-1]</code> 与 <code>rt[r]</code> 的根出发：若 <code>cnt[ls[v]] - cnt[ls[u]] &gt; half</code> 进左；else if <code>cnt[rs[v]] - cnt[rs[u]] &gt; half</code> 进右；否则直接返回 0。到达叶子即为唯一候选且计数必然大于 <code>half</code>。",
        "值域本身在 <code>[1, n]</code> 内无需离散化，单次查询 <code>O(log n)</code>，总时间 <code>O((n + m) log n)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
const int MAXM = MAXN * 22;

int n, m, tot;
int rt[MAXN], ls[MAXM], rs[MAXM], cnt[MAXM];

int update(int pre, int l, int r, int pos) {
    int u = ++tot;
    ls[u] = ls[pre];
    rs[u] = rs[pre];
    cnt[u] = cnt[pre] + 1;
    if (l == r) return u;
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = update(ls[pre], l, mid, pos);
    else rs[u] = update(rs[pre], mid + 1, r, pos);
    return u;
}

int query(int u, int v, int l, int r, int half) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    if (cnt[ls[v]] - cnt[ls[u]] > half)
        return query(ls[u], ls[v], l, mid, half);
    if (cnt[rs[v]] - cnt[rs[u]] > half)
        return query(rs[u], rs[v], mid + 1, r, half);
    return 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        int x;
        cin >> x;
        rt[i] = update(rt[i - 1], 1, n, x);
    }
    while (m--) {
        int l, r;
        cin >> l >> r;
        int half = (r - l + 1) >> 1;
        if (cnt[rt[r]] - cnt[rt[l - 1]] <= half) {
            cout << 0 << '\n';
        } else {
            cout << query(rt[l - 1], rt[r], 1, n, half) << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("if (cnt[ls[v]] - cnt[ls[u]] > half)", "左半值域总数严格过半时，绝对众数若存在一定在左子树，且右子树绝不可能过半"),
        ("return 0;", "左右两半均未严格过半，说明不存在任何出现次数 > half 的数，提前剪枝返回 0"),
        ("const int MAXM = MAXN * 22;", "n = 5e5 时树高 20，22 倍节点池约 1.1e7 节点（132 MB），满足 256MB 空间限制"),
    ],
    pitfalls=[
        "判断条件必须是严格大于 <code>&gt; half</code>（<code>half = (r - l + 1) / 2</code>），写成 <code>&gt;=</code> 会把刚好占一半的数误判为众数。",
        "<code>n = 5×10⁵</code> 时若节点池开到 35 倍以上可能超空间，按 <code>⌈log₂(5×10⁵)⌉ + 2 = 21</code> 开 22 倍最合适。",
    ],
)

# 10. 挑战题 2：P2633 Count on a tree（树上路径第 k 小）
CH2 = CH(
    "Count on a tree（树上路径第 k 小）", "P2633", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P2633",
    [P("给定一棵 <code>n</code> 个节点的树（<code>n, m ≤ 10⁵</code>），每个节点有点权 <code>w[i]</code>。有 <code>m</code> 次强制在线查询：给出 <code>u, v, k</code>（其中 <code>u</code> 需与上一次答案 <code>last_ans</code> 异或解密），求树上从 <code>u</code> 到 <code>v</code> 简单路径上所有点权中的第 <code>k</code> 小。")],
    sample="输入：\n8 5\n105 2 9 3 8 5 7 7\n1 2\n1 3\n1 4\n3 5\n3 6\n3 7\n4 8\n2 5 1\n0 5 2\n10 5 3\n11 5 4\n110 8 2\n\n输出：\n2\n8\n9\n105\n7",
    hint=[
        "序列主席树中版本 <code>i</code> 继承自 <code>i - 1</code>；在树上，节点 <code>u</code> 的版本应该继承自谁？",
        "如何用 4 个根到节点的前缀版本加减，精确凑出树上路径 <code>u → v</code> 的点集（每个点恰好算 1 次）？",
    ],
    idea=[
        "DFS 遍历整棵树，令每个节点 <code>u</code> 的权值线段树版本继承自其父节点：<code>rt[u] = update(rt[fa[u]], 1, len, id(w[u]))</code>，于是 <code>rt[u]</code> 维护从根到 <code>u</code> 路径上的所有点权。",
        "记 <code>g = lca(u, v)</code>，根据树上点差分公式，简单路径 <code>(u, v)</code> 上落在任意值域区间内的点数为：<code>cnt[rt[u]] + cnt[rt[v]] - cnt[rt[g]] - cnt[rt[fa[g]]]</code>。",
        "查询时同步维护 4 个节点指针 <code>(a, b, c, d) = (rt[u], rt[v], rt[g], rt[fa[g]])</code>，计算左子树计数 <code>left_cnt = cnt[ls[a]] + cnt[ls[b]] - cnt[ls[c]] - cnt[ls[d]]</code>，按与序列版完全一致的规则同步向左或向右走。",
        "配合倍增求 LCA，预处理 <code>O(n log n)</code>，每次在线查询 <code>O(log n)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXM = MAXN * 22;
const int LOGN = 18;

int n, m, len, tot;
int w[MAXN], b[MAXN], rt[MAXN];
int ls[MAXM], rs[MAXM], cnt[MAXM];
int up[MAXN][LOGN], dep[MAXN];
vector<int> adj[MAXN];

int update(int pre, int l, int r, int pos) {
    int u = ++tot;
    ls[u] = ls[pre];
    rs[u] = rs[pre];
    cnt[u] = cnt[pre] + 1;
    if (l == r) return u;
    int mid = (l + r) >> 1;
    if (pos <= mid) ls[u] = update(ls[pre], l, mid, pos);
    else rs[u] = update(rs[pre], mid + 1, r, pos);
    return u;
}

void dfs(int u, int fa) {
    up[u][0] = fa;
    dep[u] = dep[fa] + 1;
    for (int j = 1; j < LOGN; ++j) up[u][j] = up[up[u][j - 1]][j - 1];
    int pos = (int)(lower_bound(b + 1, b + len + 1, w[u]) - b);
    rt[u] = update(rt[fa], 1, len, pos);
    for (int v : adj[u]) {
        if (v != fa) dfs(v, u);
    }
}

int get_lca(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);
    int diff = dep[u] - dep[v];
    for (int j = 0; j < LOGN; ++j)
        if ((diff >> j) & 1) u = up[u][j];
    if (u == v) return u;
    for (int j = LOGN - 1; j >= 0; --j) {
        if (up[u][j] != up[v][j]) {
            u = up[u][j];
            v = up[v][j];
        }
    }
    return up[u][0];
}

int query(int a, int b_, int c, int d, int l, int r, int k) {
    if (l == r) return l;
    int mid = (l + r) >> 1;
    int left_cnt = cnt[ls[a]] + cnt[ls[b_]] - cnt[ls[c]] - cnt[ls[d]];
    if (k <= left_cnt)
        return query(ls[a], ls[b_], ls[c], ls[d], l, mid, k);
    return query(rs[a], rs[b_], rs[c], rs[d], mid + 1, r, k - left_cnt);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> w[i];
        b[i] = w[i];
    }
    sort(b + 1, b + n + 1);
    len = (int)(unique(b + 1, b + n + 1) - (b + 1));
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    dfs(1, 0);
    int last_ans = 0;
    while (m--) {
        int u, v, k;
        cin >> u >> v >> k;
        u ^= last_ans;
        int g = get_lca(u, v);
        int id = query(rt[u], rt[v], rt[g], rt[up[g][0]], 1, len, k);
        last_ans = b[id];
        cout << last_ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("rt[u] = update(rt[fa], 1, len, pos);", "树上主席树只需把前驱版本从 i-1 改为父节点 fa"),
        ("cnt[ls[a]] + cnt[ls[b_]] - cnt[ls[c]] - cnt[ls[d]]", "四棵树同步差分精确扣除 LCA 以上的重复祖先，同时恰好保留 LCA 本身 1 次"),
        ("u ^= last_ans;", "题目强制在线加密，仅对读入的 u 异或上一次答案"),
    ],
    pitfalls=[
        "点差分必须是 <code>u + v - lca - fa[lca]</code>，若误写成边差分 <code>u + v - 2*lca</code> 会把 LCA 本身的点权减没。",
        "根节点 1 的父节点是 0，恰好 <code>rt[0] = 0</code> 代表空树，无需特判 <code>g == 1</code>。",
    ],
)

LESSONS = [LESSON(
    107, "可持久化线段树（主席树）：静态第 k 小",
    "用动态开点路径复制保留线段树全部历史版本，掌握可持久化数组、静态区间第 k 小、二维数点与树上路径第 k 小。",
    80, ["主席树", "可持久化", "静态第k小"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 可持久化线段树", "《算法竞赛进阶指南》· 数据结构进阶"],
)]
