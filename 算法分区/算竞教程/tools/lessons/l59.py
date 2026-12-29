# -*- coding: utf-8 -*-
"""第 59 节 · 图的存储与遍历"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("第 23、24 节的 DFS 和 BFS 都在隐式网格上跑，邻居靠方向数组现算；"
             "一旦题目给出 n 个点、m 条边的显式边表，就必须先存图再遍历。"
             "本节按四个主题展开：先用邻接表（及带权 <code>struct Edge</code>）完成显式存图与 DFS/BFS 遍历（落地 P5318），"
             "再复用同一遍历骨架依次拿下无向图连通块计数、二分图染色判定，以及链状图防爆栈的显式栈 DFS。"))

SEC.append(Q("存图只有两个判据：n 大不大，以及你要不要 O(1) 查一条边。选错了不是慢一点，是存不下。"))

# ================================================================ 主题一：图的存储与 DFS/BFS 遍历
SEC.append(INTRO(
    "图的三种存法：邻接表与 struct Edge",
    what=[
        P("<b>隐式图</b>（迷宫、棋盘）邻居现算无需存储；<b>显式图</b>由边表 <code>u v w</code> 给出，必须按规模选容器。"
          "无向边 (u, v) 在内存里拆为两条反向有向弧（<code>g[u].push_back(v)</code> 与 <code>g[v].push_back(u)</code>），"
          "因此 m 条无向边占 2m 条记录，度数之和 Σdeg(u) = 2m，度为奇数的点必有偶数个。"),
        P("建图前三问：① 有向还是无向（无向加两次边）；② 有无边权（无权 <code>vector&lt;int&gt;</code>，带权 <code>vector&lt;Edge&gt;</code>）；"
          "③ 下标从 1 开始则开 <code>n + 1</code>。"),
    ],
    can=[
        T(["存法", "空间", "查 u→v", "枚举 u 的邻点", "什么时候用"], [
            ["邻接矩阵 g[u][v]", "O(n²)", "O(1)", "O(n)", "n ≤ 3000、频繁查边、Floyd（第 61 节）"],
            ["邻接表 vector", "O(n + m) / 无向 O(n + 2m)", "O(deg(u))", "O(deg(u))", "绝大多数题，m 到 10⁶ 也存得下"],
            ["边集数组 (u,v,w)", "O(m)", "O(m)", "O(m)", "只按边处理，如 Kruskal（第 62 节）"],
        ]),
        T(["邻接表 / Edge 核心写法", "含义与注意事项"], [
            ["vector&lt;vector&lt;int&gt;&gt; g(n + 1)", "外层长 n+1 供下标 1..n；全局先声明时需 <code>g.resize(n + 1)</code>，多测用 <code>g.assign(n + 1, {})</code> 清空。"],
            ["g[u].push_back(v)", "追加邻点；有向加一次，无向 u/v 各加一次。"],
            ["g[u].size()", "返回 <code>size_t</code>（出度/无向度数）；倒序遍历须强转 <code>(int)g[u].size() - 1</code>。"],
            ["struct Edge { int to, w; };", "带权图把终点与边权打包，<code>g[u].push_back({v, w})</code> 按声明顺序填；遍历用 <code>for (auto &amp;e : g[u])</code>。"],
        ]),
    ],
    frame=[
        C(r'''// 无权图邻接表（动态点数）
vector<vector<int>> g(n + 1);
g[u].push_back(v);                 // 有向边 u→v；无向图再补 g[v].push_back(u)
for (int v : g[u]) ...

// 带权图邻接表（打包终点与边权）
struct Edge { int to, w; };
vector<Edge> gw[N];
gw[u].push_back({v, w});           // 按成员声明顺序 {to, w} 构造
for (auto &e : gw[u]) ...          // 引用遍历，访问 e.to 与 e.w''', "无权 / 带权邻接表最小框架"),
        DIAG("matrix", cap="同一张 4 点 3 边的小图：邻接矩阵固定 n² 个格子，与有几条边无关",
             head_row=["1", "2", "3", "4"], head_col=["1", "2", "3", "4"],
             rows=[["0", "1", "1", "0"],
                   ["0", "0", "0", "1"],
                   ["0", "0", "0", "0"],
                   ["0", "0", "0", "0"]],
             hl=[(0, 1), (0, 2), (1, 3)],
             note="有边的三格是 1：1→2、1→3、2→4。点 1 的出度 = 第 1 行里 1 的个数 = 2。"
                  "n = 10⁵ 时这张表要 10¹⁰ 个 int（40 GB）；同样稀疏的图换成邻接表只要 2m 条记录——"
                  "存法选错不是慢一点，是存不下。"),
    ],
    cover="覆盖：三种存图对比 / 邻接表 API / struct Edge",
    think=[
        ('重边（同一个 u→v 出现多次）对 DFS/BFS 的遍历序列有影响吗？对连通块数呢？对“从 1 到 n 的路径条数”呢？三种情况分别给结论。',
         '遍历序列：没有影响。第二次走到同一个点时 vis 已为真，直接跳过，DFS 序和 BFS 序都不变。连通块数：没有影响，重边不改变连通性。从 1 到 n 的路径<b>条数</b>：有影响，每条重边算一种不同的走法，条数按重数成倍增加。常见错路：以为重边会让 BFS 输出重复编号（vis 会挡掉）；或者求路径条数时用 set 去重，把不同的走法合并成一条。'),
        ('把本节所有代码里的 <code>vector&lt;vector&lt;int&gt;&gt;</code> 换成邻接矩阵，哪些题会 TLE 或 MLE？换成边集数组呢？分别写出 n = 10⁵、m = 10⁶ 时的估算。',
         '换邻接矩阵：n = 10⁵ 时矩阵是 10¹⁰ 个 int = 40 GB，根本开不出来（MLE）；就算开得出，遍历一个点要扫 n 格，总代价 O(n²) = 10¹⁰，也必然 TLE。本题、连通块、二分图、P3916 全是这个下场，n ≥ 10⁴ 就不能用矩阵。换边集数组：空间只有 2m 个 int = 8 MB，存得下；但“枚举 u 的邻点”要扫全部 m 条边，一次遍历 O(n·m) = 10¹¹，必 TLE。所以边集只适合按边处理的算法（Kruskal 排序边），不适合遍历——“存得下”和“走得动”是两件事。'),
    ],
))

SEC.append(DERIVE(
    "稀疏图为什么必选邻接表，带权边为什么打成 struct",
    [P("n = 10⁵、m = 10⁶ 的稀疏图用邻接矩阵需要 40 GB，而各点出度极不均匀又无法用定长二维数组；"
       "带权图若拆成 <code>to[u][i]</code> 与 <code>w[u][i]</code> 两个平行数组，一旦不同步就会悄悄错位。")],
    [
        ("算清空间账：每个点一条可变长 vector",
         [P("外层开 <code>n + 1</code> 个空 <code>vector</code>（每个 24 字节，共 2.4 MB），内层按需追加邻点（无向 2m 个 int 共 8 MB），"
            "总空间 <code>O(n + 2m)</code> ≈ 10 MB，且各点内存分段独立（不能 <code>memcpy</code>）。"),
          C(r'''vector<vector<int>> g;             // 声明后外层长度为 0，直接访问 g[1] 越界！
g.assign(n + 1, vector<int>());    // 多测必须先分配并清空''')],
         [P("遍历全图时每个点进一次、每条邻接表扫一次，总代价 <code>O(n + m)</code>，彻底摆脱 n²。")]),
        ("打包边信息：struct Edge 消掉平行数组错位",
         [P("把终点 <code>to</code> 与边权 <code>w</code> 放进 <code>struct Edge</code>，以后再加“边编号”“反向边下标”只改一处。"),
          C(r'''struct Edge { int to, w; };
g[u].push_back({v, w});            // 严格按声明顺序填；交换 to/w 声明顺序会静默错义''')],
         [P("注意：自己写了构造函数就不能再按花括号位置聚合初始化；无权图别多存无用的 <code>w</code>。")]),
    ],
    [P("<b>无权图用 <code>vector&lt;int&gt;</code> 邻接表，带权图用 <code>vector&lt;Edge&gt;</code> 邻接表</b>，空间与单次遍历均为 O(n + m)。")],
    cover="覆盖：邻接表空间账 / struct Edge / 多测清空",
    think=[
        ('有 10⁵ 次询问“a 能否到达 b”，图不变。每次都跑 DFS 是 10⁵ × (n + m)，肯定超时。能预处理出什么，让每次询问 O(1)？（先想无向图，再想有向图难在哪。）',
         '无向图可以 O(1)：一次 DFS 给每个点标上连通块编号（或并查集合并），询问时比两个编号即可。有向图难在“可达”不是等价关系——a 能到 b 不代表 b 能到 a，不能简单分块。标准路线是先 Tarjan 缩成强连通分量、得到 DAG，再在 DAG 上做传递闭包：n ≤ 5000 时用 bitset，O(n²/64)；n = 10⁵ 时 bitset 要 10⁹ 位/行，存不下，只能靠题目结构（树、区间、离线）另想办法。常见错路：把有向图当无向图按连通块回答，答案会在一半询问上错。'),
        ('无向图删掉一条边会让连通块数 +1，这样的边叫什么？用一次 DFS 找出所有这样的边，需要额外记什么？（提示：记“进入每个点的时刻”和“不走父边能回到的最早时刻”。）',
         '这种边叫<b>桥（割边）</b>。需要额外记两个量：dfn[u]（进入 u 的时刻）和 low[u]（不经过父边能回到的最早时刻）。对树边 (u,v)（v 是 u 的儿子），它是桥 ⟺ low[v] &gt; dfn[u]：low[v] ≤ dfn[u] 说明 v 的子树有回边绕回 u 或更早，删了照样连通。常见错路：用“父节点编号”判回头，遇到重边会把两条平行边误判成一条桥——必须按<b>边的编号</b>跳过父边；还有只记 dfn 不记 low，那就退化成枚举删边重跑 DFS。'),
    ],
))

SEC.append(WALK(
    "查找文献 P5318：有向图上的 DFS 与 BFS",
    [P('例题 · <a href="https://www.luogu.com.cn/problem/P5318" target="_blank" rel="noopener">洛谷 P5318 查找文献</a> '
       '<span class="badge diff">普及/提高-</span> —— n ≤ 10⁵ 篇文章、m ≤ 10⁶ 条有向引用 <code>X → Y</code>，'
       '从 1 号出发（同层/同点多选择时优先编号小者），分两行输出 DFS 序列与 BFS 序列。'),
     C("8 点 9 边样例 → DFS：1 2 4 8 5 3 6 7 ｜ BFS：1 2 3 4 5 6 7 8", "极简样例")],
    [
        ("① 有向建图 + 邻接表升序排序",
         [C(r'''g.resize(n + 1);
for (int i = 0; i < m; ++i) {
    int x, y; cin >> x >> y;
    g[x].push_back(y);                    // 有向边只加一次
}
for (int u = 1; u <= n; ++u)
    sort(g[u].begin(), g[u].end());       // 决定优先访问编号小的邻点'''),
          DIAG("flow", cap="P5318 的四步：建图 → 排序 → DFS → 清 vis → BFS", items=[
              {"c": "g[x].push_back(y);", "t": "有向图只加一次；加成双向会把可达点放大，输出多出一堆编号"},
              {"c": "for (u) sort(g[u].begin(), g[u].end());", "t": "题目要“先看编号小的”，序列顺序完全由邻接表的存储顺序决定"},
              {"c": "dfs(1);", "t": "递归到黑：进点即输出（先序），vis 挡住成环"},
              {"c": "memset(vis, 0, sizeof(vis));", "t": "★ 不清零，下一步只会输出一个 1，第二个序列直接废掉"},
              {"c": "q.push(1); vis[1] = true;", "t": "BFS 入队即标记；等出队再标记，同一个点会被多个前驱重复压入"},
              {"c": "while (!q.empty()) { ... }", "t": "样例结果：DFS 1 2 4 8 5 3 6 7，BFS 1 2 3 4 5 6 7 8"},
          ])],
         [P("引用是单向的，加双向边会让可达点增多；DFS/BFS 访问顺序完全取决于 <code>g[u]</code> 存储顺序，排序总代价 O(m log m) 是全题瓶颈。")]),
        ("② 先序 DFS：进点即标记并输出",
         [C(r'''void dfs(int u) {
    vis[u] = true;
    cout << u << " ";                     // 先序输出
    for (int v : g[u])
        if (!vis[v]) dfs(v);              // 判重挡环，防爆栈
}'''),
          DIAG("tree", cap="样例图的 DFS 递归树：按先序读出来就是 1 2 4 8 5 3 6 7",
               root={"t": "1", "kids": [
                   {"t": "2", "kids": [
                       {"t": "4", "kids": [{"t": "8"}]},
                       {"t": "5"}]},
                   {"t": "3", "kids": [
                       {"t": "6", "kids": [{"t": "7"}]}]},
               ]},
               note="递归树上一共 8 个点，等于 n：每个点只被进入一次。边 5→8 和 3→7 没有出现在树里——"
                    "8 已经被 4 走到、7 已经被 6 走到，if (!vis[v]) 把它们挡掉了。")],
         [P("每个点仅进入一次、每条出边扫一次，复杂度 O(n + m)。")]),
        ("③ 清空 vis + BFS 入队即标记",
         [C(r'''memset(vis, 0, sizeof(vis));              // ★ 必须重置，否则 BFS 只输出 1
queue<int> q;
q.push(1); vis[1] = true;                 // 入队即标记，避免被多前驱重复压队
while (!q.empty()) {
    int u = q.front(); q.pop();
    cout << u << " ";
    for (int v : g[u])
        if (!vis[v]) { vis[v] = true; q.push(v); }
}''')],
         [P("两轮遍历共用 <code>vis</code>，漏掉 <code>memset</code> 会导致 BFS 行只输出单个 1；BFS 必须入队即标 <code>vis</code>，不可延后到出队。")]),
        ("④ 完整代码：提交版",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int n, m;
vector<vector<int>> g;            // g[u] = u 引用的所有文献
bool vis[N];                      // 访问标记：两个序列共用，用前都要清

void dfs(int u) {
    vis[u] = true;
    cout << u << " ";             // 先序：一进点就输出，这就是"DFS 序列"
    for (int v : g[u])            // g[u] 已升序，天然满足"先看编号小的"
        if (!vis[v]) dfs(v);      // 有环时必须判重，否则无限递归
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    g.resize(n + 1);              // n+1 条空表，下标 1..n 可用
    for (int i = 0; i < m; ++i) {
        int x, y;
        cin >> x >> y;
        g[x].push_back(y);        // 有向边 X→Y，只加一个方向
    }
    for (int u = 1; u <= n; ++u)  // 每个邻接表单独升序
        sort(g[u].begin(), g[u].end());

    dfs(1);                       // 从 1 号文章出发
    cout << "\n";

    memset(vis, 0, sizeof(vis));  // ★ 第二轮必须清空
    queue<int> q;
    q.push(1);
    vis[1] = true;                // 入队即标记，不能等出队
    while (!q.empty()) {
        int u = q.front();
        q.pop();                  // front 取值、pop 删除，两句不能合并
        cout << u << " ";
        for (int v : g[u])
            if (!vis[v]) {        // 判重同时保证"每个点只进队一次"
                vis[v] = true;
                q.push(v);
            }
    }
    cout << "\n";
    return 0;
}''', "完整代码（C++17）")],
         [P("总复杂度 O(n + m + m log m)，m = 10⁶ 时约 2×10⁷ 次操作，1 秒内稳过。")]),
    ],
    [P("<b>题型特征</b>：显式边表上的遍历序列、可达性、分层最短路。"),
     P("<b>复杂度</b>：建图 O(m)，排序 O(m log m)，DFS/BFS 各 O(n + m)。"),
     L(["共用 <code>vis</code> 忘记 <code>memset</code>；",
        "BFS 出队才标 <code>vis</code> 导致重复入队；",
        "未对邻接表排序或把有向边错加为双向边。"])],
    cover="覆盖：洛谷 P5318 / 有向图 DFS 与 BFS",
    tags=["模型：邻接表 + 两种遍历", "O(n + m + m log m)", "坑：vis 忘记重置"],
    think=[
        ('如果题目要输出“每个点在第几层被 BFS 扫到”，BFS 代码改哪两行？为什么层号就是无权图上的最短距离？把这个 dis 数组和第 24 节的 dis 对比一下，看是不是同一个东西。',
         '加一个 dis[]，改两处：入队时写 <code>dis[s] = 0</code>，以及 push 之前写 <code>dis[v] = dis[u] + 1</code>。层号就是最短距离，因为边权全是 1：第一次访问 v 时走的一定是最少边数——若存在更短的路径，那条路上的点会更早把 v 标记掉。它和第 24 节网格 BFS 的 dis 是同一个东西，只换了“邻居从哪来”：方向数组换成邻接表。常见错路：出队时才标记（同一个点被多个前驱压入，dis 被后者覆盖成更大的值）；或者靠“遍历了几层”手工计数，忘了同一层有多个点。'),
        ('P5318 里 m 到 10⁶，排序花了 O(m log m)。能不能降到 O(n + m)？提示：把 m 条边当记录做两趟<b>稳定</b>的计数排序（先按终点 v，再按起点 u），第二趟排完就是“按 u 分组、组内按 v 升序”，这就是基数排序（第 5 节的桶计数推广）。',
         '能，用两趟稳定的计数排序（基数排序）。把 m 条边当记录：第一趟按终点 v 分桶（桶宽 n），第二趟按起点 u 分桶；因为计数排序稳定，第二趟排完同一组 u 内仍保持第一趟的 v 升序，结果与 sort 完全一致。代价 O(n + m) 两趟，n = 10⁵、m = 10⁶ 时约 2×10⁶ 次操作，比 m log m ≈ 2×10⁷ 小一个量级。常见错路：第二趟用不稳定排序（sort 本身），组内 v 的顺序被打乱；或者桶只开到 max(u) 而不是 n，末尾的点丢失。'),
    ],
))

# ================================================================ 主题二：无向图连通块计数
SEC.append(INTRO(
    "无向图连通块：外层扫描 + 整块标记",
    what=[
        P("无向图里互相可达的极大点集叫一个<b>连通块</b>（仅无向图的连通是等价关系；有向图对应强连通分量，不能照搬）。"
          "从任意未访问点跑一次 DFS/BFS，恰好把所属整个块标为已访问。"),
    ],
    can=[
        L(["一段外层循环同时回答三件事：① 是否连通（<code>blocks == 1</code>）；② 连通块个数（<code>blocks</code>）；③ 每点所属块号（<code>block[u]</code>）；",
           "加最少几条边使全图连通：<code>blocks − 1</code>；",
           "自检不等式：n 点 m 边 k 个连通块必满足 <code>k ≥ n − m</code>；总复杂度仍是 <code>O(n + m)</code>。"]),
    ],
    frame=[
        C(r'''int blocks = 0;
for (int i = 1; i <= n; ++i)
    if (!vis[i]) {                 // 新块起点
        ++blocks;
        curBlock = blocks;
        dfs(i);                    // 一次 DFS 标记整个连通块，不重复进点
    }''', "连通块计数最小框架"),
    ],
    cover="覆盖：连通块计数 / 块编号 / k ≥ n − m",
))

SEC.append(WALK(
    "用法 · 连通块计数：外层扫一遍，没访问过就整块点亮",
    [P("需求：给定无向图 n 点 m 边，统计连通块个数并输出每点所属块号（样例：n = 6，边 1–2、2–3、4–5 → 3 块，块号 1 1 1 2 2 3）。"),
     P('对应真题：<a href="https://www.luogu.com.cn/problem/P1551" target="_blank" rel="noopener">洛谷 P1551 亲戚</a> '
       '<span class="badge diff">普及-</span> —— 给 n 人、m 对亲戚关系及 p 次询问，判断两人是否连通；'
       '一次 DFS 给每点打上 <code>block[u]</code> 编号后，p 次询问全变为 O(1) 比较 <code>block[x] == block[y]</code>，总 O(n + m + p)。')],
    [
        ("① 无向双边建图 + DFS 记录块号",
         [C(r'''g[u].push_back(v);
g[v].push_back(u);                         // ★ 无向边必须加两次

void dfs(int u) {
    vis[u] = true;
    block[u] = curBlock;                   // 进点即打块号
    for (int v : g[u]) if (!vis[v]) dfs(v);
}''')],
         [P("无向图漏加反向边会导致块数偏大；一次 <code>dfs(i)</code> 扫完整个块，外层遇到已访问点直接跳过，故总复杂度 O(n + m) 而非 O(n(n+m))。")]),
        ("② 完整程序：读图、数块、输出块号",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int n, m, curBlock;
vector<vector<int>> g;
bool vis[N];
int block[N];                      // block[u]：u 属于第几块

void dfs(int u) {
    vis[u] = true;
    block[u] = curBlock;           // 进点即记下块号
    for (int v : g[u])
        if (!vis[v]) dfs(v);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    g.resize(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);         // 无向图：两个方向各加一次
        g[v].push_back(u);
    }

    int blocks = 0;
    for (int i = 1; i <= n; ++i)
        if (!vis[i]) {             // 这个点没被任何已发现的块扫到 → 新块
            ++blocks;
            curBlock = blocks;
            dfs(i);                // 一次 DFS 把整个块标记完
        }

    cout << blocks << "\n";
    for (int i = 1; i <= n; ++i) cout << block[i] << " \n"[i == n];
    return 0;
}''', "完整代码（C++17）")],
         [P("样例输出 <code>3</code> 与 <code>1 1 1 2 2 3</code>；多测记得清空 <code>vis</code> 与 <code>g</code>。")]),
    ],
    [P("<b>题型特征</b>：判断连通性、求连通块数、静态两点是否连通、最少加边连通（<code>blocks − 1</code>）。"),
     P("<b>复杂度</b>：O(n + m)。"),
     L(["无向图只加单向边；",
        "只从 1 号点跑一次遍历而漏掉其余连通块；",
        "10⁵ 链状图递归爆栈（可换 BFS 或显式栈）。"])],
    cover="覆盖：连通块计数 / 块编号 / 静态连通查询",
    tags=["模型：连通块外层循环", "O(n + m)", "坑：无向边加两次"],
))

# ================================================================ 主题三：二分图染色判定
SEC.append(INTRO(
    "二分图判定：相邻异色 ⟺ 无奇环",
    what=[
        P("把无向图点集分为两类，使每条边两端分属不同类，这样的图叫<b>二分图</b>，充要条件是<b>图中不含奇数长度的环</b>。"),
    ],
    can=[
        T(["图结构", "染色轨迹", "判定结果"], [
            ["偶环 1–2–3–4–1", "1 2 1 2", "YES：闭合边两端必异色"],
            ["奇环 1–2–3–4–5–1", "1 2 1 2 1", "NO：闭合边 (5,1) 两端同色冲突"],
            ["自环 (u, u)", "u 与自身相邻", "NO：长度 1 的奇环，当场判 false"],
        ]),
        L(["BFS/DFS 染色均为 O(n + m)；须满足三点：① 每个连通块单独起一次遍历；② 仅适用于无向图；③ 颜色取 1/2 用 <code>3 - color[u]</code> 互翻。"]),
    ],
    frame=[
        C(r'''int color[N];                              // 0 未染，1 / 2 两种颜色
for (int s = 1; s <= n; ++s) {             // ★ 必须扫遍所有连通块
    if (color[s]) continue;
    color[s] = 1; queue<int> q; q.push(s);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int v : g[u]) {
            if (!color[v]) { color[v] = 3 - color[u]; q.push(v); }
            else if (color[v] == color[u]) return false;
        }
    }
}''', "二分图染色最小框架"),
    ],
    cover="覆盖：二分图定义 / 无奇环等价性 / 染色框架",
))

SEC.append(WALK(
    "用法 · 二分图判定：一条边的两端必须异色",
    [P("需求：判定给定无向图能否二染色（五元环 1–2–3–4–5–1 输出 NO，四元环输出 YES）。"),
     P('对应真题：<a href="https://www.luogu.com.cn/problem/P1525" target="_blank" rel="noopener">洛谷 P1525 关押罪犯</a> '
       '<span class="badge diff">提高+/省选-</span> —— n 名罪犯、m 对怨气值 c 的冲突，分配至两座监狱使同狱最大怨气最小；'
       '二分答案 mid，只保留 c &gt; mid 的边跑本卡二分图染色即可判定可行性，总 O((n + m) log C)。')],
    [
        ("① 邻点反色 3 − color[u] + 同色冲突检测",
         [C(r'''for (int v : g[u]) {
    if (!color[v]) {                 // 未染色：强制染反色
        color[v] = 3 - color[u];
        q.push(v);
    } else if (color[v] == color[u]) {
        return false;                // 同色相邻 → 发现奇环
    }
}'''),
          DIAG("flow", cap="染色 BFS：没染过的染反色，染过的只看是不是同色", items=[
              {"c": "for (int s = 1; s <= n; ++s) if (!color[s])",
               "t": "每个连通块各起一次；只从 1 号点起，别的块全是 0，永远判成二分图"},
              {"c": "color[s] = 1; q.push(s);", "t": "块内第一个点随便染，1 还是 2 不影响结论"},
              {"c": "color[v] = 3 - color[u];", "t": "没染过的邻点强制染反色：1 和 2 互换"},
              {"q": "邻点已染色且 color[v] == color[u]？",
               "yes": "return false：同一条边两端同色，说明有奇环", "no": "继续看下一个邻点"},
              {"c": "五元环 1-2-3-4-5-1",
               "t": "从 1 染 1，沿环得 1 2 1 2 1；最后一条边 (5,1) 两端都是 1 → 判 false"},
          ])],
         [P("同一连通块定下首点颜色后，其余各点颜色唯一确定；只要遇到已染同色邻点就证明存在奇环，立即返回 false。")]),
        ("② 完整程序：覆盖全部连通块的染色 BFS",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int n, m, color[N];
vector<vector<int>> g;

bool isBipartite() {
    for (int s = 1; s <= n; ++s) {            // ★ 每个连通块都要单独起一次
        if (color[s]) continue;
        color[s] = 1;                          // 块内第一个点随便染
        queue<int> q; q.push(s);
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int v : g[u]) {
                if (!color[v]) {               // 没染过：强制染成反色
                    color[v] = 3 - color[u];
                    q.push(v);
                } else if (color[v] == color[u]) {
                    return false;              // 同色相邻 → 奇环 → 不是二分图
                }
            }
        }
    }
    return true;
}

int main() {
    cin >> n >> m;
    g.resize(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);                     // 无向图：两个方向各加一次
        g[v].push_back(u);
    }
    cout << (isBipartite() ? "YES" : "NO") << "\n";
    return 0;
}''', "完整代码（C++17）")],
         [P("用 BFS 替代递归 DFS 顺带避免了链状图爆栈；多测记得清空 <code>color</code>。")]),
    ],
    [P("<b>题型特征</b>：敌对关系分两组、每条边两端异类、判定无奇环。"),
     P("<b>复杂度</b>：O(n + m)。"),
     L(["只从 1 号点跑一次 BFS，漏掉其他连通块里的奇环；",
        "把 <code>3 - color[u]</code> 写死成 <code>2</code>；",
        "多测忘记清空 <code>color</code>。"])],
    cover="覆盖：二分图染色 / 无奇环 / 多连通块",
    tags=["模型：二分图染色", "O(n + m)", "坑：只从 1 号点起 BFS"],
    think=[
        ('二分图判定里，为什么只检查“邻点与自己同色”就够，不用检查更远的点？如果图里有奇环，染色一定在奇环的哪一步失败？画一个五元环推一遍。',
         '因为染色是沿边逐步推进的：每次只给未染色的邻点染反色，唯一可能出错的地方就是“遇到已染色且同色的邻点”。五元环 v₁..v₅ 从 v₁ 染 1，沿环得到 1、2、1、2、1，最后一条边 (v₅,v₁) 两端都是 1——失败正好发生在闭合环的那条边上。偶环交替后首尾颜色必不相同，所以永远不冲突；这就是“二分图 ⟺ 无奇环”的染色版本。常见错路：只从 1 号点起一次 BFS，别的连通块全是 0，永远判成二分图。'),
    ],
))

# ================================================================ 主题四：显式栈 DFS
SEC.append(INTRO(
    "显式栈 DFS：用 vector 替代系统调用栈",
    what=[
        P("递归 DFS 的深度等于图中最长链长度：当 n = 10⁵ 呈一条长链时，系统调用栈会压入 10⁵ 帧（数 MB），在 8 MB 栈限制的评测机上会直接 RE。"
          "把系统调用栈换为堆区的 <code>vector&lt;int&gt;</code>，即可彻底消除爆栈风险。"),
    ],
    can=[
        L(["保持 O(n + m) 时间与完全一致的先序 DFS 序列；",
           "记住三条核心规则：① <b>出栈后判重</b>（同一节点可能被多前驱压入）；② <b>逆序压栈</b>（让最小邻点居栈顶）；③ <code>(int)g[u].size() - 1</code> 防无符号下溢。"]),
    ],
    frame=[
        C(r'''vector<int> st = {s};
while (!st.empty()) {
    int u = st.back(); st.pop_back();
    if (vis[u]) continue;                              // ★ 出栈判重
    vis[u] = true; cout << u << " ";
    for (int i = (int)g[u].size() - 1; i >= 0; --i)    // ★ 逆序压栈 + 转 int
        if (!vis[g[u][i]]) st.push_back(g[u][i]);
}''', "显式栈 DFS 最小框架"),
        DIAG("stack", cap="递归 DFS 的调用栈：样例走到 8 时，系统栈底到栈顶压着 1 → 2 → 4 → 8",
             items=["1", "2", "4", "8"], top=3, hl=[3],
             note="每深入一层就多一帧，链有多长栈就有多深。样例的最长链只有 4 层，"
                  "换成一条 10⁵ 个点的链就是 10⁵ 帧 —— 数组没越界也会 RE（栈溢出）。"),
    ],
    cover="覆盖：递归栈风险 / 显式栈三规则",
))

SEC.append(WALK(
    "用法 · 递归改显式栈：深度 10⁵ 也不怕",
    [P("需求：不用递归，按邻点升序输出与递归版逐位相同的 DFS 序（5 点边 1→2, 1→3, 2→4, 2→5 输出 <code>1 2 4 5 3</code>）。"),
     P('对应真题：<a href="https://www.luogu.com.cn/problem/P3916" target="_blank" rel="noopener">洛谷 P3916 图的遍历</a> '
       '<span class="badge diff">普及/提高-</span> —— N, M ≤ 10⁵ 有向图求每点能到达的最大编号；'
       '在反图上从 N 到 1 遍历时，用本卡显式栈（或 BFS 队列）替代递归 DFS 可彻底规避 10⁵ 长链爆栈，总 O(N + M)。')],
    [
        ("① 出栈判重 + 逆序压栈还原先序 DFS",
         [C(r'''if (vis[u]) continue;                              // 同一节点可能被多前驱压入
vis[u] = true;
cout << u << " ";
for (int i = (int)g[u].size() - 1; i >= 0; --i)    // 逆序压栈：最小邻点居栈顶
    if (!vis[g[u][i]]) st.push_back(g[u][i]);'''),
          DIAG("array", cap="逆序压栈：g[1] = [2, 3] 时先压 3 再压 2，栈顶才轮到 2",
               cells=["3", "2"], marks={1: "栈顶"},
               note="左边是栈底、右边是栈顶。递归版先走 2 再走 3，所以这里必须把 3 先压进去；正序压栈会让栈顶变成 3，"
                    "输出序列就和递归版不一样了。栈里最多压 m 条记录（一个点可能被多个前驱重复压入），m = 10⁶ 时 4 MB。"),
          DIAG("stack", cap="显式栈 DFS：输出 1、2 之后，栈底到栈顶是 3 5 4，下一个弹出的是 4",
               items=["3", "5", "4"], top=2, hl=[2],
               note="2 出栈时把邻点 5、4 逆序压入，所以 4 落在栈顶。接着依次弹出 4、5、3，"
                    "输出 1 2 4 5 3，与递归版逐位相同。")],
         [P("栈后进先出，必须先压大编号再压小编号，弹出顺序才与递归一致；<code>size()</code> 是无符号 <code>size_t</code>，空表时不转 <code>int</code> 会下溢死循环。")]),
        ("② 完整程序：样例输出 1 2 4 5 3",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int n, m;
vector<vector<int>> g;
bool vis[N];

void dfs_iter(int s) {
    vector<int> st;                        // 自己当栈用
    st.push_back(s);
    while (!st.empty()) {
        int u = st.back();
        st.pop_back();
        if (vis[u]) continue;              // 同一个点可能被多个前驱压进来
        vis[u] = true;
        cout << u << " ";                  // 出栈即输出
        for (int i = (int)g[u].size() - 1; i >= 0; --i)
            if (!vis[g[u][i]]) st.push_back(g[u][i]);
    }
}

int main() {
    cin >> n >> m;
    g.resize(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
    }
    for (int u = 1; u <= n; ++u) sort(g[u].begin(), g[u].end());  // 先排好，逆序压栈才有意义
    dfs_iter(1);
    cout << "\n";
    return 0;
}''', "完整代码（C++17）")],
         [P("栈在堆区分配，最多压入 m 条记录（m = 10⁶ 仅占 4 MB），深度 10⁵ 长链稳过。")]),
    ],
    [P("<b>题型特征</b>：n ≥ 10⁵ 链状树/图、数组未越界却 RE（爆系统栈）。"),
     P("<b>复杂度</b>：时间 O(n + m)，额外空间 O(m)。"),
     L(["正序压栈导致遍历顺序与递归相反；",
        "出栈后未写 <code>if (vis[u]) continue;</code> 导致重复输出；",
        "<code>g[u].size() - 1</code> 未强转 <code>int</code> 触发无符号下溢。"])],
    cover="覆盖：显式栈 DFS / 逆序压栈 / 防爆栈",
    tags=["模型：显式栈 DFS", "O(n + m)", "坑：逆序压栈与出栈判重"],
))

# ---------------------------------------------------------------- 易错
SEC.append(WARN("本节的 8 个坑，每个都有具体症状", [
    "无向图只加了一次边（漏了 <code>g[v].push_back(u)</code>）：从 v 出发回到 u 的路消失，"
    "连通块数偏大、可达点偏少 → <b>WA</b>。样例常是树，容易蒙过去。",
    "两个序列共用 vis 却不重置：第二个序列只剩源点 → <b>WA</b>，且错得非常整齐（一行只有一个数）。",
    "BFS 在出队时才标记：同一个点被多个前驱各压一次，序列里出现重复编号 → <b>WA</b>。",
    "忘记 sort 邻接表：输出的是输入顺序决定的序列，与“先看编号小的”不符 → <b>WA</b>。"
    "这种错样例就能查出来，属于最好查的一类，务必先手推样例。",
    "数组开 <code>vector&lt;int&gt; g[100000]</code> 而 n 正好是 10⁵：下标 g[100000] 越界 → <b>RE</b> 或随机 WA。"
    "习惯写 N + 5。",
    "有环图删掉 <code>if (!vis[v])</code>：递归无出口，几秒内爆栈 → <b>RE</b>（报错信息通常是 "
    "Stack overflow / Segmentation fault）。",
    "链状数据上递归 DFS，深度 10⁵ → <b>RE</b>，而且数组完全没越界。改显式栈即可。",
    "邻接矩阵开在函数里：n = 5000 时 5000² × 4 字节 = 100 MB，直接爆栈 → <b>RE</b>。"
    "大数组一律放全局或静态区（全局数组在 BSS 段，不受 8 MB 栈限制）。",
]))

SEC.append(REPRO("关掉页面，从空文件把 P5318 敲一遍并提交。",
                 "用样例里的 8 个点、9 条边手推两个序列，再和程序输出逐位比对：DFS 应为 "
                 "<code>1 2 4 8 5 3 6 7</code>，BFS 应为 <code>1 2 3 4 5 6 7 8</code>。",
                 "改一改①：在 <code>g[x].push_back(y)</code> 后面补一句 <code>g[y].push_back(x)</code>（当成无向图），"
                 "同一组数据重跑 —— 两个序列居然一模一样。因为新增的反向边全部指向已经访问过的点。"
                 "这就是“样例查不出方向错误”的原因：改一条边为 <code>7 1</code>（或任何指向未访问点的边）再看，顺序立刻变。",
                 "改一改②：删掉 <code>sort</code> 那一行。样例的两个序列都变，说明顺序由邻接表的存储顺序决定。",
                 "改一改③：删掉 <code>memset(vis, 0, sizeof(vis))</code>。BFS 那一行只剩一个 <code>1</code> ——"
                 "这是本节最高频的错，亲眼见一次比读十遍有用。",
                 "改一改④：把 vis 换成 <code>int block[N]</code>，先补成无向图，再按连通块给每个点标号，"
                 "输出块数和每个点所属的块号，看看 1 号文章到底能不能到全部 8 篇。"))

# ---------------------------------------------------------------- 数学补给
M = MATH("度、握手引理与两种存法的空间账", [
    P("无向图里，点 u 的<b>度</b> deg(u) 是与它相连的边数。有向图分成出度（从 u 出发的边数）和入度。"
      "邻接表里 <code>g[u].size()</code> 在有向图中就是出度，这一点在读题时经常要用。"),
    P("<b>握手引理：</b>Σ<sub>u</sub> deg(u) = 2m。理由只有一句：每条边 u–v 给 deg(u) 贡献 1、给 deg(v) 贡献 1，"
      "被数了两次。有向图里同样的道理给出 Σ out(u) = Σ in(u) = m。"),
    P("推论（很实用）：<b>度数为奇数的点一定有偶数个</b>。这就是欧拉路径判定里“奇点只有 0 个或 2 个”的来源，"
      "也是很多构造题的突破口 —— 如果一个构造要求“每个点的度数都是奇数”，那么点数必须是偶数，否则无解。"),
    P("空间账。设 int 占 4 字节，一个空的 <code>vector</code> 对象占 24 字节："),
    T(["n", "m", "邻接矩阵 n² × 4", "邻接表（无向）n × 24 + 2m × 4"], [
        ["10³", "10⁵", "4 MB", "24 KB + 0.8 MB ≈ 0.8 MB"],
        ["10⁴", "10⁵", "400 MB（存不下）", "0.24 MB + 0.8 MB ≈ 1 MB"],
        ["10⁵", "10⁶", "40 GB（存不下）", "2.4 MB + 8 MB ≈ 10 MB"],
    ]),
    P("表里能读出一条分界线：<b>n ≤ 3000 时矩阵还能用（36 MB，放全局），n ≥ 10⁴ 时矩阵必死（400 MB 起）</b>。"
      "所以“n ≤ 500 的 Floyd 题”用矩阵，“n 到 10⁵ 的遍历题”用邻接表，不是风格问题，是能不能存下的问题。"),
    P("遍历的代价。DFS 每个点进一次、每条邻点表扫一次；无向图里邻点表的总长度是 2m，"
      "所以是 O(n + 2m) = O(n + m)。递归深度不超过 n，BFS 队列长度也不超过 n。"
      "本题 n = 10⁵、m = 10⁶，两次遍历共约 2×(10⁵ + 2×10⁶) ≈ 4×10⁶ 次操作，加上排序的 2×10⁷ 次比较 —— "
      "<b>瓶颈在排序，不在遍历</b>，这是很多图论题的真实情况。"),
    P("最后记一个二分图的计数结论：n 个点的二分图最多有 ⌊n²/4⌋ 条边（Mantel 定理），"
      "取到等号的是两部各 n/2 个点的完全二分图。所以看到“二分图 + 边数接近 n²/4”就该警觉："
      "这图是稠密的，邻接矩阵可能比邻接表更合适。"),
])

CHECK = [
    "能不看资料写出“读 n、m，建有向图，排序邻接表，跑 DFS 和 BFS”的完整程序。",
    "能说清无向图为什么要加两次边，以及 2m 这个数字会出现在哪些地方（内存、复杂度、度数和）。",
    "能默写连通块计数的外层循环，并解释为什么总复杂度仍是 O(n + m) 而不是 O(n(n + m))。",
    "能说出二分图判定的染色规则，以及为什么必须对每个连通块各起一次遍历。",
    "知道递归 DFS 的深度风险和显式栈的写法，能说出“逆序压栈”是为了什么。",
    "拿到一道新图论题，能在 30 秒内决定用邻接矩阵还是邻接表，并说出理由。",
]

CH2 = CH(
    "寻找道路", "P2296", "提高-/提高", "https://www.luogu.com.cn/problem/P2296",
    [P("在有向图 G 中，每条边的长度都是 1。给定起点 s 和终点 t，请找一条从 s 到 t 的路径，满足："
       "<b>路径上的每个点，它的所有出边所指向的点都能直接或间接到达 t</b>。在这个前提下让路径最短。"),
     P("注意图里可能有重边和自环，题目保证终点 t 没有出边。"),
     P("输入格式：第一行两个整数 n、m（1 ≤ n ≤ 10⁴，1 ≤ m ≤ 2×10⁵），表示点数和边数；"
       "接下来 m 行，每行两个整数 x、y，表示一条 x → y 的有向边；最后一行两个整数 s、t，表示起点与终点。"),
     P("输出格式：一行一个整数，表示符合条件的路径长度；不存在这样的路径输出 −1。"),
     P("<b>样例输入</b><br><code>6 6<br>1 2<br>1 3<br>2 3<br>2 6<br>3 4<br>4 5<br>1 5</code><br>"
       "<b>样例输出</b><br><code>3</code><br>"
       "样例解释：合法路径是 1 → 3 → 4 → 5，长度 3。点 2 不能出现在答案里——它有一条出边连到 6，"
       "而 6 到不了终点 5。注意 1 号点自己是合法的：它的两条出边通向 2 和 3，两者都能到达 5。")],
    hint=["条件里「所有出边」最难办：一个点能不能上路径，取决于它<b>全部</b>的出边，而不是某一条。"
          "先别管路径，先回答一个更简单的问题——哪些点「能到达 t」？",
          "「x 能到 t」和「反图上 t 能到 x」是同一句话。一次 BFS 就能把「能到 t」的点全部标出来，"
          "这个动作和本节挑战题 P3916 里的一样。",
          "有了 canReach 之后，一个点 u 合法当且仅当它的每条出边都指向 canReach 为真的点。"
          "在合法点上再跑一次 BFS，第一次踩到 t 的步数就是答案。"],
    idea=["<b>① 谁能到 t。</b>建反图（原边 u→v 存成 v→u），从 t 出发做一次 BFS。"
          "标到的每个 x 都满足「原图上 x 能走到 t」。正着对每个点各跑一次是 O(n(n+m))，"
          "反图上一次就够：O(n+m)。",
          "<b>② 谁合法。</b>u 合法 ⟺ canReach[u] 为真，且 u 的每条出边指向的 v 都有 canReach[v] 为真。"
          "只要有一条出边通向死路，u 就不能上路径——这就是题面里「所有出边」四个字的全部含义。",
          "<b>③ 在合法点上跑 BFS。</b>从 s 出发，只允许经过合法的点。边权全是 1，所以第一次到达 t 的层数就是最短长度；"
          "到不了输出 −1。",
          "<b>为什么这样就对。</b>合法性只和「点的出边集合」有关，与路径无关，所以可以先一次性算好；"
          "再把不合法点整片删掉，剩下图里任何一条 s→t 路径都满足题目条件，反之亦然。两条方向合起来就是等价。",
          "<b>复杂度。</b>反图 BFS O(n+m)、扫一遍所有边判合法 O(m)、原图 BFS O(n+m)，合计 O(n+m)。"
          "n = 10⁴、m = 2×10⁵ 时约 6×10⁵ 次操作。",
          "<b>两个边界。</b>t 保证没有出边，所以 t 一定合法；s 若本身不合法（比如 s 有一条边通向死路），答案直接是 −1。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 10005;
int n, m, s, t;
vector<int> g[N], rg[N];     // g：原图；rg：反图
bool canReach[N];            // canReach[x]：x 能（直接或间接）走到终点 t
bool ok[N];                  // ok[x]：x 的所有出边都指向 canReach 为真的点
int dist[N];

int main() {
    scanf("%d%d", &n, &m);
    for (int i = 0; i < m; ++i) {
        int u, v;
        scanf("%d%d", &u, &v);
        g[u].push_back(v);
        rg[v].push_back(u);      // 反着存，才能从终点往回搜
    }
    scanf("%d%d", &s, &t);

    // 第一遍：反图上从 t 出发，标出所有“能到达 t”的点
    queue<int> q;
    q.push(t);
    canReach[t] = true;
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int v : rg[u])
            if (!canReach[v]) { canReach[v] = true; q.push(v); }
    }

    // 第二遍：一个点的所有出边都必须指向“能到达 t”的点，它才允许出现在路径上
    for (int u = 1; u <= n; ++u) {
        if (!canReach[u]) continue;
        bool good = true;
        for (int v : g[u])
            if (!canReach[v]) { good = false; break; }
        ok[u] = good;
    }

    // 第三遍：在 ok 的点上做 BFS，边权都是 1，第一次到达即最短
    memset(dist, -1, sizeof dist);
    if (ok[s]) {
        q.push(s);
        dist[s] = 0;
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int v : g[u]) {
                if (!ok[v] || dist[v] != -1) continue;
                dist[v] = dist[u] + 1;
                q.push(v);
            }
        }
    }

    printf("%d\n", dist[t]);
    return 0;
}''',
    explain=[
        ("rg[v].push_back(u);",
         "反着存一条边。第一次 BFS 全靠它：从终点出发沿反边走，走到谁，谁就能正着回到终点。"),
        ("q.push(t); canReach[t] = true;",
         "终点自己算「能到达自己」。漏了这一行，t 的入点全部标不上，答案恒为 −1。"),
        ("for (int v : g[u]) if (!canReach[v]) { good = false; break; }",
         "「所有出边」的判定就在这里：只要有一条出边通向到不了 t 的点，u 直接作废。写成「存在一条能到 t」是另一道题。"),
        ("if (!canReach[u]) continue;",
         "自己都到不了 t 的点本来就上不了 s→t 的路径，不必再查它的出边，省一半时间。"),
        ("if (!ok[v] || dist[v] != -1) continue;",
         "第二次 BFS 只走合法点，且每个点只入队一次，所以整遍仍是 O(n+m)。"),
        ("printf(\"%d\\n\", dist[t]);",
         "dist 全部初始化成 −1，所以不可达时自然输出 −1，不需要额外的 if。"),
    ],
    pitfalls=["只在原图上从 s 搜一次、不做合法性预处理：路径可能经过 2 这种「出边通向死路」的点 → WA。",
              "反图 BFS 忘了把 t 自己标成 canReach：t 的入点全标不上，任何数据都输出 −1。",
              "合法性写成「存在一条出边能到 t」（用 || 提前 break）：条件被放松，会输出一条并不合法的短路 → WA。",
              "数组只开 10⁴：n 能取到 10⁴，g[10000] 已经在界外，习惯写 10005。"],
    sample="输入：\n6 6\n1 2\n1 3\n2 3\n2 6\n3 4\n4 5\n1 5\n输出：\n3",
)

CH = CH(
    "图的遍历", "P3916", "普及/提高-", "https://www.luogu.com.cn/problem/P3916",
    [P("给出 N 个点、M 条边的有向图。对每个点 v，令 A(v) 表示从点 v 出发能到达的编号最大的点。"
       "请求出 A(1), A(2), …, A(N)。"),
     P("输入格式：第一行两个整数 N、M（1 ≤ N, M ≤ 10⁵）；接下来 M 行，每行两个整数 U、V，表示一条边 U → V。"
       "点用 1..N 编号。"),
     P("输出格式：一行 N 个整数，依次为 A(1) 到 A(N)，用空格分隔。")],
    hint=["对每个点各跑一次 DFS 是 O(N(N + M))，N = 10⁵ 时是 10¹⁰ 量级，必然超时。换个方向想。",
          "“从 v 出发能到 w”和“在反图里从 w 出发能到 v”是同一句话。反图就是把每条边掉个头。",
          "先处理编号大的点：在反图上从 w 出发，一次能扫到的所有点，它们的答案至少是 w。"
          "从 N 递减到 1 走一遍，每个点只需要被扫到一次。"],
    idea=["建<b>反图</b>：原边 u → v 在反图里存成 v → u，即 <code>rg[v].push_back(u)</code>。"
          "这样“反图上从 w 出发能到达 x”就等价于“原图上 x 能到达 w”。",
          "ans[] 全部先置 0，vis[] 全部先置 false。",
          "for w = N down to 1：若 vis[w] 为假，就把 ans[w] 记成 w，然后从 w 出发在反图上做一次 BFS/DFS，"
          "把遇到的每个未访问点 x 都标成 <code>vis[x] = true; ans[x] = w;</code>。",
          "正确性：处理到 w 时，所有编号大于 w 的点都已经处理完，它们能到达的点全被标记过。"
          "若 x 此刻还没被标记，说明原图上 x 到不了任何编号大于 w 的点；而反图上从 w 能扫到 x，"
          "说明原图上 x 能到 w。两者合起来，x 能到达的最大编号正好是 w。",
          "若 w 已标记就整块跳过：此时原图上 w 能到某个编号更大的点，w 的答案已经定了；"
          "能到达 w 的点当然也能到达那个更大的点，答案同样已经定了，不必再扫。",
          "复杂度：每个点在反图上最多被扫到一次，每条反边最多被看一次，O(N + M)，N = M = 10⁵ 时"
          "总操作不到 2×10⁵ 次。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int n, m;
int ans[N];                        // ans[v]：从 v 出发能到达的最大编号
bool vis[N];
vector<vector<int>> rg;            // 反图：rg[v] 存"能一步到达 v 的点"

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    rg.resize(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        cin >> u >> v;
        rg[v].push_back(u);        // 原边 u→v，反图里是 v→u
    }

    queue<int> q;
    for (int w = n; w >= 1; --w) {         // 从大到小，先定大答案
        if (vis[w]) continue;              // 已被更大的点扫过，答案已定
        vis[w] = true;
        ans[w] = w;                        // w 能到自己，且到不了更大的点
        q.push(w);
        while (!q.empty()) {               // 反图上从 w 扩散
            int u = q.front();
            q.pop();
            for (int x : rg[u])
                if (!vis[x]) {             // 每个点只标一次 → O(N+M)
                    vis[x] = true;
                    ans[x] = w;
                    q.push(x);
                }
        }
    }

    for (int i = 1; i <= n; ++i)
        cout << ans[i] << (i == n ? '\n' : ' ');
    return 0;
}''',
    explain=[
        ("rg[v].push_back(u);",
         "反着存。这是全题的关键一步：把“从 v 出发能到谁”变成“谁一步能到 v”，"
         "于是从一个大声号的点出发，就能一次扫出“能到达它”的所有点。"),
        ("for (int w = n; w >= 1; --w)",
         "从大到小枚举。只有“先处理大的”，第一次被标记才一定是最大值。写成从小到大答案全错，"
         "而且错得很有规律：每个点都得到最小的那个可达点。"),
        ("if (vis[w]) continue;",
         "w 已被更大的点扫过，说明原图上 w 能到达编号更大的点，w 的答案已经定了；"
         "能到达 w 的点答案也早就定了，整块不用再扫。这一步保证总复杂度是 O(N + M)。"),
        ("ans[w] = w;",
         "w 至少能到自己，所以 A(w) ≥ w；而所有比 w 大的点都没扫到过 w，说明 w 到不了它们，"
         "所以 A(w) 正好等于 w。"),
        ("q.push(w);",
         "用队列做 BFS。这里用 DFS 也对（顺序不影响标记结果），但 BFS 不会递归，"
         "天然避开 10⁵ 长链的爆栈问题。"),
        ("for (int x : rg[u]) if (!vis[x])",
         "把“能一步到 u”的点全摊开，它们都能沿原图 u 继续走到 w。判重让每个点只被标记一次。"),
        ("ans[x] = w;",
         "给新点打上答案。注意写的是 w（这一轮出发的大点），不是 u、也不是 x。"),
        ("(i == n ? '\\n' : ' ')",
         "行末只换行、不多空格。N 个数一行时这个细节直接决定 WA 与否。"),
    ],
    pitfalls=["忘记建反图，直接在原图上从 w 出发扩散：方向反了，扫到的是“w 能到达的点”，答案整片错。",
              "从 1 开始从小到大枚举：先被标记的是小的可达点，而题目要最大值 → WA。",
              "用递归 DFS 且数据是一条 10⁵ 长的链：栈溢出 → RE，数组却没越界。改成队列或显式栈。",
              "数组只开 <code>100000</code>（而 N 能到 10⁵）：<code>ans[100000]</code>、<code>vis[100000]</code> 越界，"
              "→ RE 或随机 WA，习惯写 N + 5。"],
    sample="自测小样例：\n输入：\n4 3\n1 2\n2 4\n4 3\n输出：\n4 4 3 4",
)

PORTAL = {
    "course": "图论入门",
    "mark": "\u25c8",
    "home": "../../\u6570\u5b66\u5206\u533a/\u56fe\u8bba/index.html",
    "intro": "「度」和「连通」在《图论入门》里是精确到能写进证明的定义。本节的握手引理、"
             "邻接表与邻接矩阵的空间账，那里都有配图与推导。",
    "links": [
        ("1.1", "顶点、边与度：握手定理",
         "../../\u6570\u5b66\u5206\u533a/\u56fe\u8bba/sections/1-1.html",
         "度数列、握手定理及存在性约束、邻接表与邻接矩阵的空间对比"),
        ("1.2", "路、圈与连通性",
         "../../\u6570\u5b66\u5206\u533a/\u56fe\u8bba/sections/1-2.html",
         "路、圈、连通块的精确定义；BFS 求连通块与无权最短路"),
    ],
}

LESSONS = [LESSON(
    59, "图的存储与遍历",
    "把“邻居现算”的习惯换成显式建图：用 vector 邻接表存下 n 个点、m 条边（无向边加两次），"
    "再用 DFS/BFS 一次扫完。顺带解决连通块计数与二分图染色，并说清递归深度这个隐形炸弹。",
    65, ["邻接表", "DFS/BFS 图", "连通块"], "普及/提高-",
    SEC, math=M, portal=PORTAL, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》第 0x21 节：树与图的遍历",
          "《算法竞赛入门笔记》图论章：邻接表、连通块与染色",
          "洛谷 P5318、P3916 题解区的图论视角讲解"],
)]
