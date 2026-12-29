# -*- coding: utf-8 -*-
"""第 89 节 · 双端队列与优先队列"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("边权全为 1 的普通 BFS 靠 <code>queue</code> 保证先发现的点更近；可一旦出现 0 权边，“层数”与“距离”脱钩，"
             "需要两端都能 O(1) 进出的 <code>deque</code> 做 0-1 BFS。另一类问题根本不关心先后顺序，只关心“当前最小是谁”，"
             "需要用二叉堆 <code>priority_queue</code> 在 O(log n) 内随时取最值。本节按两大主题闭环：<b>① deque 与 0-1 BFS</b>；<b>② priority_queue 与多路归并、Top-K</b>。"))
SEC.append(Q("三种容器，三种规矩：queue 守顺序，deque 守“距离只差 0 或 1”，priority_queue 守“堆顶最值”。选错了不是慢一点，是答案错。"))

SEC.append(T(["容器", "元素怎么进出", "能拿到什么", "单次代价", "用在哪种题上"], [
    ["queue&lt;int&gt;", "队尾进、队头出", "最旧的元素", "O(1)", "边权全为 1 的 BFS、按层扩散"],
    ["deque&lt;int&gt;", "两端都能进、两端都能出", "最旧的和最新的", "O(1)", "0-1 BFS、滑动窗口最值（第 14 节）"],
    ["priority_queue&lt;int&gt;", "随便进、只能从堆顶出", "当前最大/最小", "O(log n)", "每步取当前最优、多路归并、Top-K"],
]))

# ---------------------------------------------------------------- 主题一：deque 与 0-1 BFS
SEC.append(INTRO(
    "deque：两端都能 O(1) 进出的双端队列",
    what=[P("<code>deque&lt;T&gt;</code>（头文件 <code>&lt;deque&gt;</code>）底层采用<b>分段连续内存</b>，头插往首段挂、尾插往末段挂，"
            "因此不像 <code>vector</code> 那样需要整块搬移，两端插入删除均严格 O(1)。")],
    can=[L(["O(1) 完成 <code>push_front / push_back / pop_front / pop_back</code> 与 <code>front / back</code>；",
            "支持 O(1) 随机下标 <code>dq[i]</code>；适合需要“往队头插队”或“两头分别淘汰”的场景（0-1 BFS、单调队列）。"])],
    frame=[C(r'''deque<int> dq;
dq.push_back(1); dq.push_back(2);       // [1, 2]
dq.push_front(0);                       // [0, 1, 2]  只有 deque 能 O(1) 头插
cout << dq.front() << dq.back();        // 02
if (!dq.empty()) dq.pop_front();        // 先判空再 pop（pop 返回 void）''', "deque 最小两端操作框架"),
           T(["接口", "作用与避坑要点"], [
               ["push_back / push_front", "队尾 / 队头插入 O(1)；vector 没有 <code>push_front</code>。"],
               ["pop_back / pop_front", "删队尾 / 队头 O(1)，<b>返回 void</b>；空容器调用 RE。"],
               ["front() / back()", "读队头 / 队尾 O(1)，不删除；调用前务必 <code>!dq.empty()</code>。"],
               ["分段内存限制", "无 <code>reserve()</code>，不能做 <code>&amp;dq[0] + n</code> 指针算术或 <code>memcpy</code>。"],
           ]),
           NOTE("warn", "注意", [
               "0-1 BFS 里<b>只有边权为 0 才允许 push_front</b>；把 1 权边也插队头会破坏单调性，退化成 SPFA 量级导致 TLE。"])],
    cover="覆盖：deque 两端操作 / 分段内存 / 接口边界",
    think=[
        ("用 deque 求滑动窗口最大值（第 14 节单调队列）时，为什么被淘汰的元素从队尾弹，而不是队头？"
         "把“队头”和“队尾”的角色说清楚，你就真的懂 deque 了。",
         "因为淘汰的判据是“新元素更优且更晚过期”：a[r] 进队时，队尾那些 ≤ a[r] 的旧元素既比它小（做不了最大值），下标又比它小（会先离开窗口），"
         "永远不可能再成为答案，所以从队尾成批弹掉。"
         "队头淘汰的则是“下标滑出窗口”的过期元素，与值无关，所以从队头弹。"
         "两个方向的职责完全不同：队尾维护“值的单调递减”，队头维护“时间的有效性”。"
         "常见错路：从队头弹“比新元素小的”——那会打乱下标顺序、还可能丢掉仍在窗口内的候选；"
         "反过来从队尾弹过期元素也不行，下标在队列里是递增的，过期的只会在队头。"),
    ],
))

SEC.append(DERIVE(
    "0-1 BFS：为什么边权 0 插队头、边权 1 排队尾就能省掉堆",
    [P("边权出现 0 后，普通 BFS 的“先发现就更近”失效；用 Dijkstra 虽对却要 O(E log V)。"
       "当边权只有 0 和 1 时，怎么靠一个 <code>deque</code> 把 O(log V) 的堆彻底省掉？")],
    [("第一步：双桶不变式——队内距离非降且至多只含 d 与 d+1",
      [P("设当前 <code>dq</code> 内元素距离非递减且仅含 <code>d</code> 与 <code>d+1</code> 两种取值。"
         "从队头取出距离为 <code>d</code> 的点 u：走 0 权边到达新点距离仍是 <code>d</code>，<code>push_front</code> 插到队头保持非降；"
         "走 1 权边到达新点距离为 <code>d+1</code>，<code>push_back</code> 排到队尾同样保持非降。于是队头永远是全局最小距离点。")],
      [P("验证：源点距离为 0 最小，也从队头进；每次取队头就等价于 Dijkstra 取出堆顶最小点，只是堆退化成了两个桶，单次 O(1)。")]),
     ("第二步：不能加 visited，只靠松弛 nd < d[nx][ny]",
      [P("同一点可能先被一条 1 权边松弛到 <code>d+1</code> 排在队尾，随后又被一条 0 权边改小到 <code>d</code> 插到队头先出队。"
         "因此不能写“访问过就不进队”，必须写松弛判断 <code>if (nd &gt;= d[nx][ny]) continue;</code>。")],
      [P("验证：每个点距离最多从 INF 改小一次、再被 0 权边提前一次，至多入队两次，总时间严格 O(V + E)。")])],
    [P("<b>0-1 BFS 定理</b>：边权仅 0 / 1 时，0 权 <code>push_front</code>、1 权 <code>push_back</code> 配距离松弛，"
       "保证队头恒为最小距离，O(V + E) 替代 Dijkstra。")],
    cover="覆盖：0-1 BFS 不变式 / 双桶思想 / 无 visited 松弛",
    think=[
        ("如果边权只有 0、1、2 三种，deque 还够用吗？想想需要几个“桶”，"
         "以及为什么不能简单地用两个 deque 循环装（提示：取最小的时候要同时看两个桶的头）。",
         "不够，需要 3 个桶（值域 0..2，桶数 = 最大权 + 1）。"
         "0-1 BFS 之所以只要一个 deque，是因为队列里的距离只可能是 d 与 d+1 两种，两个桶正好；三种边权会产生 d、d+1、d+2 三种值，deque 只有两端装不下。"
         "这时的标准做法是 Dial 算法：开 W+1 个桶按距离取模循环使用，取最小距离时从当前桶的位置顺序往后找第一个非空桶。"
         "为什么不能“两个 deque 轮流取”：两个桶各自有序，但“全局最小”要同时看两个桶的队头，谁更小并不固定，轮流取一定取错。"
         "常见错路：把 0..2 的权值除以 2 硬塞进 0-1 框架——那会把 1 权当成 0 权，答案偏小。"),
        ("为什么 0-1 BFS 的队列里元素距离“最多只差 1”？如果图里有 −1 权边，这个性质会怎么坏掉？"
         "再想想为什么负权图需要 Bellman-Ford 而不是 Dijkstra。",
         "不变式是这样的：出队的点距离是 d，新压入的点距离只能是 d（0 权边）或 d+1（1 权边），而队里原有的点距离都不超过 d+1，"
         "所以队列里的取值始终只有 d 与 d+1 两种且非降——deque 的两个“桶”就是这个意思。"
         "有 −1 权边时，新点的距离可能是 d−1，会被塞到队头，可队里还压着距离 d 的点，队头不再最小；"
         "更糟的是 d−1 又能引出 d−2，距离没有下界，只能在环上无限“改进”，Bellman-Ford 正是靠“最多 n−1 轮、每轮扫所有边”兜住这种情况并检测负环。"
         "Dijkstra 的前提是“取出最小后它不可能再被改小”，负权边直接破坏这个前提。"
         "常见错路：以为“负权只要把 dist 初值调大就行”——问题不在初值，在“已确定的最短路可能被后来的负边推翻”。"),
    ]))

SEC.append(WALK(
    "用法 · 0-1 BFS：只有两种边权时，deque 当两个桶用",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4667" target="_blank" rel="noopener">洛谷 P4667 电路维修</a> <span class="badge diff">普及/提高-</span> —— '
       '给 N×M（≤ 500）电路板，顺对角线走代价 0、旋转元件代价 1，求左上到右下最少旋转次数（无解输 <code>NO SOLUTION</code>）；下面先用 0/1 权网格演示标准 0-1 BFS 骨架。'),
     C("输入：3 3 / 1 0 1 / 0 1 0 / 1 0 1\n输出：2   （普通 BFS 数步数会错答 4）", "手算样例")],
    [("① 核心入队规则：0 权插队头，1 权排队尾",
      [C(r'''deque<int> dq;
d[0][0] = 0; dq.push_front(0);                      // 源点距离最小，从队头进
// 松弛成功后：
if (w[nx][ny] == 0) dq.push_front(nx * m + ny);     // 0 权：插队头
else                dq.push_back(nx * m + ny);      // 1 权：排队尾''', "两条入队规矩"),
       DIAG("flow", cap="0-1 BFS 的主循环：整个算法的全部魔法只在「0 权插队头、1 权排队尾」这一行上", items=[
           "d 全置 INF；d[0][0] = 0；dq.push_front(0) —— 源点从队头进",
           {"q": "deque 非空？", "yes": "id = dq.front(); dq.pop_front()", "no": "输出 d[n−1][m−1]，结束"},
           {"q": "越界 或 nd >= d[nx][ny] ？", "yes": "continue —— 没有更优就不进队（这里没有 visited）",
            "no": "d[nx][ny] = nd，准备入队"},
           {"c": "int nd = d[x][y] + w[nx][ny];", "t": "代价记在「进入 v」上，所以加的是 w[nx][ny]，不是 w[x][y]"},
           {"q": "w[nx][ny] == 0 ？", "yes": "dq.push_front —— 0 权插到队头，和当前点同层",
            "no": "dq.push_back —— 1 权排队尾，进下一层"},
           "回到循环条件：队头永远是当前距离最小的点，这就是它代替优先队列的原因",
       ]),
       DIAG("queue", cap="0-1 BFS 弹出源点后：两个 0 权邻居 (1,0)、(0,1) 都从队头插进来，距离仍是 0",
            items=["(0,1) 步=0", "(1,0) 步=0"], head=0, tail=1, hl=[0, 1],
            note="代码里先对 (1,0) 做 push_front，再对 (0,1) 做 push_front，所以 (0,1) 最后排到最前面。"
                 "两次插队都发生在队头，队列里的距离仍然只有 0 一种——0 权边不产生新的一层。"),
       DIAG("queue", cap="再弹出 (0,1)：1 权邻居 (1,1)、(0,2) 从队尾排上去，距离变成 1 —— 队头仍是距离 0 的 (1,0)",
            items=["(1,0) 步=0", "(1,1) 步=1", "(0,2) 步=1"], head=0, tail=2, hl=[1, 2],
            note="两个新点都走 1 权边，所以 push_back；队列里的距离只有 0 和 1 两种且非降，"
                 "队头 (1,0) 依然是全局最小。一旦把 1 权点也 push_front，队头不再最小，算法退化成 SPFA 量级。")],
      [P("判断对象是<b>进入新点 v 的边权</b> <code>w[nx][ny]</code>，而非当前点权或距离奇偶。")]),
     ("② 坐标拆解与纯松弛循环（不加 visited）",
      [C(r'''int x = id / m, y = id % m;          // 除和模都用列数 m，不是行数 n
for (int k = 0; k < 4; ++k) {
    int nx = x + dx[k], ny = y + dy[k];
    if (nx < 0 || nx >= n || ny < 0 || ny >= m) continue;
    int nd = d[x][y] + w[nx][ny];
    if (nd >= d[nx][ny]) continue;   // 无 visited，仅看能否松弛
    d[nx][ny] = nd;
    if (w[nx][ny] == 0) dq.push_front(nx * m + ny);
    else                dq.push_back(nx * m + ny);
}''', "松弛与防非方阵越界")],
      [P("行优先展开编号 <code>x * m + y</code> 还原时必须用列数 <code>m</code>（用 n 在非方阵立刻 WA）；若题面把代价计在出发格则终点补加 <code>w[0][0]</code>。")]),
     ("③ 完整可编译程序（C++17）与样例距离表",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 1005;
const int INF = 0x3f3f3f3f;
int n, m;
int w[N][N], d[N][N];
int dx[4] = {-1, 1, 0, 0}, dy[4] = {0, 0, -1, 1};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < m; ++j) {
            cin >> w[i][j];
            d[i][j] = INF;
        }

    deque<int> dq;                       // 存编号 x*m+y，省一个 pair 的拷贝
    d[0][0] = 0;
    dq.push_front(0);                    // 源点距离最小，从队头进
    while (!dq.empty()) {
        int id = dq.front();
        dq.pop_front();
        int x = id / m, y = id % m;      // 注意除的是列数 m，不是行数 n
        for (int k = 0; k < 4; ++k) {
            int nx = x + dx[k], ny = y + dy[k];
            if (nx < 0 || nx >= n || ny < 0 || ny >= m) continue;
            int nd = d[x][y] + w[nx][ny];
            if (nd >= d[nx][ny]) continue;   // 不比已知更优，就不必再进队
            d[nx][ny] = nd;
            if (w[nx][ny] == 0) dq.push_front(nx * m + ny);   // 0 边：插队头
            else                dq.push_back(nx * m + ny);    // 1 边：排队尾
        }
    }
    cout << d[n - 1][m - 1] << '\n';
    return 0;
}''', "0-1 BFS 完整骨架（C++17）"),
       DIAG("matrix", cap="3 × 3 的 0/1 权网格跑完 0-1 BFS 的 dist 表：普通 BFS 会答 4（数步数），它答 2（数代价）",
            head_row=["j=0", "j=1", "j=2"], head_col=["i=0", "i=1", "i=2"],
            rows=[["0", "0", "1"],
                  ["0", "1", "1"],
                  ["1", "1", "2"]],
            hl=[(0, 0), (2, 2)],
            note="格子权值 w 是 1 0 1 / 0 1 0 / 1 0 1，代价记在「进入」上（源点 (0,0) 的 0 是手动设的）。"
                 "从 (0,0) 出发，进入 (0,1)、(1,0) 不花代价；再进 (1,1)、(0,2)、(2,0) 各付 1；进终点 (2,2) 再付 1，答案 2。")],
      [P("总复杂度 O(V + E) = O(nm)，比 Dijkstra 少一个 log；每个格点至多入队两次。")]),
    ],
    [P("<b>看到什么想到它</b>：边权仅为 0 和 1 的最短路（转向代价 0/1、破墙 1/空地 0、开关电路）→ <code>deque</code> 0-1 BFS。"),
     P("<b>复杂度</b>：O(V + E)。常见坑：错加 visited、展开坐标除以行数 n、把 0 权边写成 <code>push_back</code>。")],
    cover="覆盖：0-1 BFS / deque 双桶 / 洛谷 P4667",
    tags=["模型：0-1 BFS", "O(V + E)", "坑：不能加 visited"],
    think=[
        ("把 0-1 BFS 的 deque 直接换成 priority_queue，答案还对吗？复杂度变成多少？"
         "在什么形状的数据上这两种写法几乎没差别？",
         "答案还对——priority_queue 版本就是 Dijkstra，0-1 BFS 只是它在“边权 0/1”下的特例；"
         "复杂度从 O(V+E) 变成 O(E log V)（每点出队一次、每边松弛一次，堆操作 O(log V)）。"
         "在“边几乎全是 1 权、0 权很少”或者“图很小很稠密”的数据上两者几乎没差别：松弛次数一样，只是容器常数不同，0-1 BFS 的 push_front 优势根本用不上。"
         "常见错路：以为换成优先队列就不用写松弛条件——Dijkstra 仍然必须写 <code>if (d + w &lt; dist[v])</code>，写成“没访问过才入队”就会漏掉更短的路。"),
    ],
))

# ---------------------------------------------------------------- 主题二：priority_queue 与多路归并 / Top-K
SEC.append(INTRO(
    "priority_queue：O(log n) 随时取最值的二叉堆容器",
    what=[P("<code>priority_queue&lt;T, Container, Compare&gt;</code>（头文件 <code>&lt;queue&gt;</code>）底层是建在 <code>vector</code> 上的完全二叉树（二叉堆），"
            "默认为<b>大根堆</b>（<code>top()</code> 为最大值）。它放弃顺序与遍历，换取每次 O(log n) 动态维护最值。")],
    can=[L(["O(log n) <code>push(x)</code> 与 <code>pop()</code>，O(1) <code>top()</code> 取全局最大或最小值；",
            "用于多路归并取前 m 小、数据流 Top-K、Dijkstra 最短路、贪心每步取当前最优。"])],
    frame=[C(r'''// 1. 默认大根堆；小根堆必须写全三个模板参数
priority_queue<int> big;
priority_queue<int, vector<int>, greater<int>> small;

// 2. 自定义结构体小根堆：operator< 回答「谁排在后面」（方向与 sort 相反）
struct Node {
    long long val; int id, x;
    bool operator<(const Node &o) const { return val > o.val; }
};
priority_queue<Node> pq;''', "priority_queue 常用声明骨架"),
           T(["模板参数 / 规则", "含义与避坑要点"], [
               ["T / Container / Compare", "想换比较器时前两个参数必须写全；容器只能是 <code>vector</code> 或 <code>deque</code>（写 <code>list</code> 报错）。"],
               ["Compare 语义", "<code>Cmp(a, b) == true</code> 表示 a 优先级<b>更低</b>、排在 b 后面；小根堆需让大数排后面（<code>greater</code> 或 <code>val &gt; o.val</code>）。"],
               ["pair 默认比较", "先比 <code>first</code> 再比 <code>second</code>；自定义比较器需写带 <code>const</code> 的函数对象，不能直接传函数名。"],
               ["不支持修改 / 删任意点", "不能修改已入堆元素的值；改值用“重 push 一份新值 + 出堆时跳过旧值”的懒惰删除。"],
           ]),
           DIAG("compare", cap="priority_queue 的 operator< 写反一个不等号：小根堆变多路归并，大根堆变「只吃一条序列」",
                left=("return val < o.val;（大根堆）", [
                    "top() 是当前最大的候选，题意要最小 → 方向全反",
                    "P2085 输出 4 8 14 22：四个数全来自 F₂，F₁ 一次都没出队",
                    "样例 n = 1 时完全看不出来，n ≥ 2 立刻 WA"]),
                right=("return val > o.val;（小根堆）", [
                    "top() 是当前最小候选，正是多路归并要的",
                    "P2085 输出 3 4 7 8：3、7 来自 F₁，4、8 来自 F₂，两条序列交替出队",
                    "记法：operator< 回答「谁该排在后面」，与 sort 的 cmp 正好相反"]))],
    cover="覆盖：priority_queue 三参数模板 / 比较器语义 / 懒惰删除",
))

SEC.append(DERIVE(
    "多路归并与 Top-K：为什么堆里只需保留常数倍候选",
    [P("n 条递增序列合起来有无穷多个值，要求全局最小的 m 个；或者给 n = 10⁶ 个数只要最大的 k = 10 个。"
       "全算出来排序既慢又爆内存，怎么利用二叉堆把候选集压缩到 O(n) 甚至 O(k)？")],
    [("第一步：多路归并——每条有序序列只放“尚未输出的首项”",
      [P("对 n 个单调递增函数 <code>F_i(x)</code>，全局最小值必然是某条序列尚未输出部分的首元素。"
         "因此堆里只需放 n 个首项；每次弹出堆顶输出后，<b>只让刚出队的那一条序列推进一格</b>（<code>x + 1</code>）压回堆，"
         "其余 n−1 条序列不动。一出一进，堆大小恒为 n。"),
       DIAG("btree", cap="把例题扩成 4 个函数 F_i(x) = x² + x + i 时的初始堆：数组是 3 4 5 6，堆顶一定是 3", root={
           "t": "F₁(1)", "cells": ["3"], "kids": [
               {"t": "F₂(1)", "cells": ["4"], "kids": [{"t": "F₄(1)", "cells": ["6"]}]},
               {"t": "F₃(1)", "cells": ["5"]},
           ]},
           note="物理存储就是数组 [3, 4, 5, 6]；弹出 3 后压回 F₁(2)=7，堆大小恒等于函数个数 n，总复杂度 O((n+m) log n)。")],
      [P("验证：n = m = 10⁴ 时总操作 O((n+m) log n) 仅约 2.8×10⁵ 次比较；若每步扫数组则是 O(nm) = 10⁸。")]),
     ("第二步：Top-K 反用堆顶——求最大 k 个反而要用小根堆",
      [P("只维护大小为 k 的候选堆，每次判断新数 x 能否挤进前 k，只需要拿 x 跟<b>当前候选里最差的那个（第 k 大）</b>比。"
         "小根堆的堆顶正好是候选最小值：若 <code>x &gt; q.top()</code>，弹掉堆顶换入 x；否则直接丢弃。")],
      [P("验证：n = 10⁶, k = 10 时 O(n log k) ≈ 3.3×10⁶，比全排序 2×10⁷ 快 6 倍；求最小的 k 个则反过来用大根堆（<code>x &lt; q.top()</code> 替换）。")])],
    [P("<b>堆选型定理</b>：多路归并每条序列放 1 个首项（堆大小恒 n，O((n+m) log n)）；"
       "Top-K 用反方向堆顶守门槛（堆大小恒 k，O(n log k)）。")],
    cover="覆盖：多路归并不变式 / Top-K 反向堆顶原理",
    think=[
        ("P2085 如果 m 到 10⁹ 而 n 只有 10，堆还合适吗？提示：二分答案 mid，"
         "数一数每个函数有几个 x 满足 F_i(x) ≤ mid —— 解一元二次不等式，O(n log C) 就能定位第 m 小。",
         "堆不合适：它每次只推进一个候选，要取第 m 小就得 push/pop m 次，m = 10⁹ 时是 10⁹ 次堆操作。"
         "改成二分第 m 小的值：对候选值 mid，<code>check(mid)</code> = Σ #{x ≥ 1 : a_i·x² + b_i·x + c_i ≤ mid}，"
         "每个函数解一元二次不等式就能 O(1) 算出个数，总 O(n log C)，C 为值域。"
         "但要注意题目要的是“输出前 m 个值”，m = 10⁹ 时光输出本身就不现实，所以这种改法只适合“只问第 m 小”的版本；真要输出还得靠堆按需推进。"
         "常见错路：用堆硬推（TLE）；或者二分时把“≤ mid 的个数”数成“&lt; mid”，边界差一，输出错值。"),
        ("P2085 如果 a_i 允许为负，单调性就没了。这时该怎么办？"
         "提示：抛物线顶点在 x₀ = −b/(2a)，从顶点往两边各是一条单调序列，相当于每个函数贡献两条序列。",
         "单调性没了：a 为负时 x ≥ 1 这一段可能先减后增，“每个函数贡献一条递增序列”的前提崩了。"
         "处理办法是求顶点 x₀ = −b/(2a)，把定义域 x ≥ 1 拆成两段：x ≤ x₀ 递减、x ≥ x₀ 递增；"
         "于是“n 个函数”变成“最多 2n 条有序序列”，多路归并的堆里每条序列放一个候选，取出后按它所在的方向推进（递减段 x 减 1、递增段 x 加 1）。"
         "x₀ &lt; 1 时整段递增，退化成原题。"
         "常见错路：只在顶点处放一个候选——取完顶点后两边都要能推进，只放一个就漏了一半；或者没处理“顶点不是整数”，两段分界重叠、同一个 x 被取两次。"),
    ]))

SEC.append(WALK(
    "最小函数值：把无穷多个值看成 n 条有序序列",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2085" target="_blank" rel="noopener">洛谷 P2085 最小函数值</a> <span class="badge diff">普及/提高-</span> —— '
       '给定 n 个正系数二次函数 F_i(x) = a_i x² + b_i x + c_i（x ∈ ℕ⁺，1 ≤ n, m ≤ 10⁴），输出所有函数值中最小的 m 个（升序，重复值各算一个）。')],
    [("① 定义小根堆节点并压入每个函数的首项 F_i(1)",
      [C(r'''struct Func { long long a, b, c; };
struct Node {
    long long val; int id, x;
    bool operator<(const Node &o) const { return val > o.val; } // 小根堆反写
};
// 每个函数在 x >= 1 上单调递增，初始只压入 F_i(1)
for (int i = 0; i < n; ++i) pq.push({f[i].a + f[i].b + f[i].c, i, 1});''', "小根堆与初始候选")],
      [P("因 a_i, b_i &gt; 0，x ≥ 1 严格落在抛物线增区间上；<code>val</code> 用 <code>long long</code> 防 a·x² 溢出；<code>operator&lt;</code> 末尾 <code>const</code> 不能漏。")]),
     ("② 弹出堆顶输出，仅让对应函数推进一格",
      [C(r'''for (int t = 0; t < m; ++t) {
    Node cur = pq.top(); pq.pop();
    cout << cur.val << '\n';
    const Func &g = f[cur.id];
    int nx = cur.x + 1;
    pq.push({g.a * nx * nx + g.b * nx + g.c, cur.id, nx});
}''', "一出一进多路归并"),
       DIAG("flow", cap="P2085 的输出循环：一出一进，堆里永远只有 n 个候选，被推进的只有刚取走的那一条序列", items=[
           "读入 n 个函数，每个只压入 F_i(1) = a + b + c —— 堆大小一开始就是 n",
           {"q": "已经输出 m 个？", "yes": "结束（复现数据 n = 2、m = 4，输出 3 4 7 8）",
            "no": "cur = pq.top(); pq.pop() —— 先复制再删，pop 不返回值"},
           "输出 cur.val；注意输出的是值，不是下标 id、也不是自变量 x",
           {"c": "int nx = cur.x + 1;", "t": "只让被取走的那个函数往前走一格，别的 n−1 条序列原地不动"},
           {"c": "pq.push({g.a*nx*nx + g.b*nx + g.c, cur.id, nx});",
            "t": "把同一函数的下一项放回堆；id 必须沿用 cur.id，写成别的 id 会让某条序列断层"},
           "回到循环条件：堆大小始终等于 n，所以总代价是 m 次 O(log n)，不是 m 次 O(n)",
       ])],
      [P("先 <code>top()</code> 拷贝再 <code>pop()</code>；推进时必须沿用 <code>cur.id</code>，保持堆大小恒等于 n。")]),
     ("③ 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Func { long long a, b, c; };   // 系数只存一份，堆结点里不重复存

struct Node {
    long long val;                    // 这个函数当前能给出的最小值
    int id, x;                        // 来自第 id 个函数，自变量取 x
    // 小根堆：val 大的"排在后面"。方向和 sort 的 cmp 相反（第 18 节）
    bool operator<(const Node &o) const { return val > o.val; }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<Func> f(n);
    priority_queue<Node> pq;          // 大小恒为 n：每个函数只放一个候选

    for (int i = 0; i < n; ++i) {
        cin >> f[i].a >> f[i].b >> f[i].c;
        long long v = f[i].a + f[i].b + f[i].c;   // F_i(1) = a+b+c，a 是 long long 自动提升
        pq.push({v, i, 1});
    }

    for (int t = 0; t < m; ++t) {
        Node cur = pq.top();
        pq.pop();                     // pop 不返回值，所以先把堆顶存下来
        cout << cur.val << '\n';

        // 只让同一个函数往前走一格：其他函数的候选本来就在堆里，不需要重放
        const Func &g = f[cur.id];
        int nx = cur.x + 1;
        long long nv = g.a * nx * nx + g.b * nx + g.c;
        pq.push({nv, cur.id, nx});
    }
    return 0;
}''', "完整代码（C++17）")],
      [P("总时间 O((n + m) log n)，空间 O(n)；n = m = 10⁴ 仅数十万次比较。")]),
    ],
    [P("<b>看到什么想到它</b>：多条单调有序序列合在一起求前 m 小（最小函数值、序列合并）→ 小根堆多路归并。"),
     P("<b>复杂度</b>：O((n + m) log n)。常见坑：<code>operator&lt;</code> 写反成大根堆、<code>val</code> 用 int 溢出、推进写错 <code>id</code>。")],
    cover="覆盖：洛谷 P2085 / 多路归并 + 小根堆",
    tags=["模型：多路归并取前 k 小", "O((n+m) log n)", "坑：operator< 要反着写", "坑：堆大小恒为 n"],
))

SEC.append(WALK(
    "用法 · Top-K：只留 k 个候选，小根堆的堆顶就是第 k 名",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1168" target="_blank" rel="noopener">洛谷 P1168 中位数</a> <span class="badge diff">普及/提高-</span> —— '
       '依次加入 n ≤ 10⁵ 个数并在每个奇数时刻输出中位数（对顶堆维护前 k 名门槛，每次 O(log n)）；本卡先演示单小根堆 O(n log k) 求数据流前 k 大。'),
     C("输入：6 3 / 5 1 9 3 7 2\n输出：9 7 5", "样例")],
    [("① 大小为 k 的小根堆：未满直接进，满 k 后仅大于堆顶才替换",
      [C(r'''priority_queue<int, vector<int>, greater<int>> q;   // 小根堆，堆顶 = 当前第 k 大
if ((int)q.size() < k) q.push(x);
else if (x > q.top()) { q.pop(); q.push(x); }     // 弹掉候选里最差的''', "在线筛选前 k 大")],
      [P("堆顶永远是候选里最差的那一个（第 k 大）；未满 k 时不能读 <code>q.top()</code> 防空堆 RE；求最小 k 个则换大根堆且条件改为 <code>x &lt; q.top()</code>。")]),
     ("② 弹出升序反转降序 + 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    cin >> n >> k;
    priority_queue<int, vector<int>, greater<int>> q;   // 小根堆，堆顶 = 第 k 大
    for (int i = 0; i < n; ++i) {
        int x;
        cin >> x;
        if ((int)q.size() < k) q.push(x);               // 前 k 个直接进
        else if (x > q.top()) {                         // 只有更大才值得换
            q.pop();
            q.push(x);
        }
    }
    vector<int> ans;
    while (!q.empty()) { ans.push_back(q.top()); q.pop(); }   // 弹出是升序
    reverse(ans.begin(), ans.end());                   // 翻成降序
    for (int x : ans) cout << x << ' ';
    cout << '\n';
    return 0;
}''', "完整代码（C++17）")],
      [P("时间复杂度 O(n log k)、空间 O(k)；k 远小于 n 时优势明显，k 接近 n 时直接 sort 更省事。")]),
    ],
    [P("<b>看到什么想到它</b>：海量数据流只求前 k 大/前 k 小、动态中位数（对顶堆）→ 定长反向堆守门槛。"),
     P("<b>复杂度</b>：O(n log k)，空间 O(k)。常见坑：求前 k 大误用大根堆、k = 0 未特判读空堆 RE。")],
    cover="覆盖：Top-K / 大小为 k 的小根堆 / 洛谷 P1168",
    tags=["模型：Top-K 小根堆", "O(n log k)", "坑：堆顶是候选里最差"],
    think=[
        ("Top-K 要改成“只求第 k 大、不要排序”时，还能更快吗？回忆第 9 节的 nth_element 与快速选择，"
         "为什么它的期望复杂度是 O(n) 而不是 O(n log k)？",
         "能更快：nth_element（快速选择）期望 O(n)。"
         "为什么是 O(n)：快速选择每轮只递归“含有第 k 小的那一半”，工作量 n + n/2 + n/4 + … = 2n；而堆要维护 k 个元素的有序结构，n 次操作共 O(n log k)。"
         "差值随 k 变化：k = 10 时 log k ≈ 3.3，堆的 3.3×10⁶ 次比较并不比快速选择的 2×10⁶ 差太多，而且堆还能顺带得到“最大的 k 个”；k = n/2 时 log k ≈ 16，nth_element 明显更快。"
         "常见错路：以为 nth_element 会给出完整排序（它只保证第 k 位就位，其余无序）；以及忽略它最坏 O(n²)，对最坏情况敏感时要随机化。"),
    ],
))

SEC.append(WARN("这一节的 7 个坑，每个都有具体症状", [
    "空 deque 上调用 front() / back() / pop_front()：未定义行为，几乎必然 <b>RE</b>。"
    "0-1 BFS 里忘记 push 源点，或者把 while 写成 do-while，第一轮就访问空容器。",
    "0-1 BFS 把 0 边的 push_front 写成 push_back：距离序列不再非递减，同一个点被反复松弛，"
    "<b>答案仍然正确但会超时（TLE）</b>。这种错在随机小数据上完全看不出来，必须用长链数据压。",
    "0-1 BFS 用 <code>int x = id / n</code>：只有 n == m 时才对，矩形网格一测就 <b>WA</b>。"
    "牢记“行优先编号，除和模都用列数”。",
    "priority_queue 自定义比较器方向写反（想要小根堆却写 <code>return val &lt; o.val;</code>）："
    "只有一个函数时看不出问题，n 个函数立刻 <b>WA</b>。方向口诀：cmp 写“谁在前”，operator&lt; 写“谁在后”。",
    "Top-K 用默认大根堆还写 <code>if (x &gt; q.top())</code>：堆顶是候选里最大的，新数几乎永远比不过它，"
    "结果输出的是前 k 个输入数 → <b>WA</b>（数据 <code>5 1 9 3 7 2</code>、k = 3 时会输出 1 5 9，正确答案 9 7 5）。",
    "用 int 存函数值或前缀乘积：P2085 里 a·x² 可到 10¹¹，溢出成负数后堆顶跑到最小端，"
    "输出一整片负数 → <b>WA</b>。凡是“平方”“乘积”“累加”，先估一遍量级。",
    "想修改已经 push 进堆的元素（比如把某个点的 dist 改小后直接改结构体字段）：堆内部顺序不会重排，"
    "之后 top() 拿到的是错的值 → <b>WA</b>。正确做法是 push 一份新值，取出时判旧值并跳过。",
]))

SEC.append(REPRO("关掉页面，把 P2085 的代码从零敲一遍并提交。",
                "自测数据：<code>2 4 / 1 1 1 / 1 1 2</code>，两个函数的值是 3,7,13,21 和 4,8,14,22，"
                "答案应为 3 4 7 8。手算一遍再对拍。",
                "改一改①：把 <code>operator&lt;</code> 里的 <code>val &gt; o.val</code> 改成 <code>val &lt; o.val</code>"
                "（变成大根堆），同一组数据，输出从 3 4 7 8 变成 4 8 14 22 —— 四个数全取自第二个函数，"
                "第一个函数一次都没出队。只改一个字符，却是本节最高频的错。",
                "改一改②：Top-K 代码把 <code>greater&lt;int&gt;</code> 删掉变成大根堆，跑 n = 6、k = 3、"
                "数据 <code>5 1 9 3 7 2</code>。正确答案是 9 7 5，改完得到 1 5 9 —— 亲手确认一次“堆顶是谁决定了一切”。"))

# ---------------------------------------------------------------- 数学补给
M = MATH("log 到底省了多少：堆的高度、Top-K 与两个桶", [
    P("堆是一棵完全二叉树：n 个结点时高度 h = ⌊log₂ n⌋ + 1。一次 push 或 pop 沿着一条从根到叶的路径上下移动，"
      "最多比较 h 次，所以是 O(log n)。<b>堆的所有复杂度都来自这一条路径。</b>"),
    T(["n", "⌊log₂ n⌋", "堆高 h", "n·log₂n 次比较", "n·log₂k（k = 10）次比较"], [
        ["10³", "9", "10", "10⁴", "3.3×10³"],
        ["10⁵", "16", "17", "1.7×10⁶", "3.3×10⁵"],
        ["10⁶", "19", "20", "2.0×10⁷", "3.3×10⁶"],
        ["10⁸", "26", "27", "2.7×10⁹", "3.3×10⁸"],
    ]),
    P("速记：<b>2¹⁰ = 1024 ≈ 10³</b>，所以每 10 次二分大约跨越 3 个十进制位。"
      "log₂(10⁶) = 19.9，log₂(10⁹) = 29.9 —— 十亿也就 30 层。竞赛里 n ≤ 10⁶ 时，"
      "log n 的常数按 20 估，堆操作 10⁶ 次约 2×10⁷ 次比较，在 1 秒内很宽裕。"),
    P("Top-K 的收益就来自把 log n 换成 log k：n = 10⁶、k = 10 时是 3.3×10⁶ 对 2.0×10⁷，差 6 倍；"
      "k = 10³ 时是 10⁷ 对 2×10⁷，只差 2 倍 —— <b>k 越大越不值得用堆</b>，这是选择排序还是堆的量化依据。"),
    P("0-1 BFS 省掉的则是整个 log。Dijkstra 每次要取 dist 最小的点，所以需要堆；"
      "而边权只有 0 和 1 时，队列中的 dist 只可能是 d 与 d + 1 两个值，"
      "<b>“取最小”退化成“看队头属于哪个桶”</b>，O(log V) 变成 O(1)，总复杂度从 O(E log V) 降到 O(V + E)。"),
    P("这类“值域很小的最短路”有统一名字：桶排序式的最短路（Dial 算法）。边权是 0…W 时开 W + 1 个桶循环使用，"
      "复杂度 O(E + W·V)；W = 1 就是本节的双端队列版本。"),
])


CHECK = [
    "能不看资料写出 deque 的四个两端操作，并说出它与 vector 的实质差别（以及它不能做什么）。",
    "能写出 priority_queue 的三参数模板，并解释三个参数各自为什么不能省。",
    "能说清 0-1 BFS 中 push_front 与 push_back 分别对应哪种权值，并给出“队头最小”的证明。",
    "能证明 P2085 中每个函数只推进 m 次，并算出总复杂度 O((n + m) log n)。",
    "能用一句话说明 Top-K 为什么用小根堆、堆顶代表什么、被替换的为什么是堆顶。",
    "知道 priority_queue 不能修改已入堆的值，要用“重新 push 一份 + 取出时跳过旧值”的办法。",
]

CH2 = CH(
    "电路维修", "P4667", "普及/提高-", "https://www.luogu.com.cn/problem/P4667",
    [P("一块 N 行 M 列的电路板上，每个格子是一个正方形元件：它的两条对角线中，只有一条接着导线，"
       "另一条不接。元件上画 <code>/</code> 或 <code>\\</code> 表示接着的是哪一条对角线。"),
     P("电源接在电路板的左上角（格点），灯接在右下角（格点）。导线只在格点上相连，"
       "所以电流要沿着元件里的对角线一段一段走。"),
     P("任意元件都可以旋转 90°（每旋转一个元件算 1 次操作）。求让灯亮起来所需的最少旋转次数；"
       "如果无论怎么转都接不通，输出 <code>NO SOLUTION</code>。"),
     P("输入格式：第一行 N、M（1 ≤ N, M ≤ 500）；接下来 N 行，每行 M 个字符，只含 <code>/</code> 或 <code>\\</code>。"),
     P("输出格式：一行，最少旋转次数，或 <code>NO SOLUTION</code>。"),
     P("样例：1×1 的元件画成 <code>/</code> 时，它接的是左下到右上，而电源在左上、灯在右下，通不了；"
       "旋转一次变成 <code>\\</code> 就接通了，所以答案是 1。")],
    hint=["把“格点”当节点、把“元件里的导线”当边，这就是一张图。元件不需要转时这条边权是 0，需要转时权是 1。",
          "边权只有 0 和 1，用普通 BFS 会错（它按边数分层，不按权值分层）。想想第 89 节的 deque 能怎么用："
          "权 0 的边放到队头，权 1 的边放到队尾。",
          "还有一个必须提前判掉的情况：从左上角走到右下角，横竖坐标之和的奇偶性是固定的——"
          "只有奇偶性匹配的格点才可能被走到，否则直接判无解。"],
    idea=["<b>建模。</b>把 (N+1)×(M+1) 个格点当作图的节点，编号 (i,j)（0 ≤ i ≤ N，0 ≤ j ≤ M）。"
          "每个元件 (i,j) 连接它的两条对角线中的一条：",
          L(["画 <code>\\</code>：连接左上 (i,j) 与右下 (i+1,j+1)；",
             "画 <code>/</code>：连接右上 (i,j+1) 与左下 (i+1,j)。"]),
          "<b>边权。</b>从当前格点沿元件里真实存在的对角线走到对面格点，花费 0；"
          "如果元件方向不对、必须旋转才能沿这条对角线走，花费 1。"
          "于是“最少旋转次数”= 从 (0,0) 到 (N,M) 的 0-1 最短路。",
          "<b>为什么普通 BFS 不行。</b>BFS 按“边数”分层，而这里一条 0 权边不花代价。"
          "若把 0/1 混在一起入队，某个点可能先被 1 权路径标记，之后又发现 0 权路径——没法更新。",
          "<b>0-1 BFS 的做法。</b>队列换成 <code>deque</code>：边权 0 时把新点 <code>push_front</code>，"
          "边权 1 时 <code>push_back</code>。这样队列里的距离始终只有两种取值、且非降，"
          "和普通 BFS 的“两层”性质一模一样，只是每层内又把 0 权边先处理完。"
          "复杂度 O(V + E) = O(NM)，每个格点最多被“稳定”两次。",
          "<b>松弛条件。</b>写成 <code>if (d + w &lt; dist[nx][ny]) { dist[nx][ny] = d + w; push... }</code>，"
          "而不是简单的“没访问过就入队”——因为同一个点可能先以较大的距离被访问，之后才找到更短的 0 权路。"
          "这是 0-1 BFS 与普通 BFS 最大的代码区别。",
          "<b>无解的奇偶性判断。</b>每走一个元件，格点的 (i+j) 奇偶性都改变一次（因为两个端点的 i+j 相差 1）。"
          "从 (0,0)（偶）走到 (N,M) 需要 N+M 步，所以 N+M 必须是偶数；否则一步都走不到，直接输出 "
          "<code>NO SOLUTION</code>。这一句能在最前面挡掉一半的无解数据。",
          "<b>量级。</b>节点数 (N+1)(M+1) ≤ 251001，每个节点 4 条出边，deque 操作均为 O(1)，"
          "总共约 10⁶ 次操作，1 秒内轻松跑完。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXV = 505 * 505;
int n, m;
string g[505];                     // g[i][j]：第 i 行第 j 列的元件（0-based）
int dist[505][505];                // 到格点 (i,j) 的最少旋转次数，-1 表示没到过

struct Node { int x, y; };

int main() {
    cin >> n >> m;
    for (int i = 0; i < n; ++i) cin >> g[i];

    if ((n + m) % 2) {             // 奇偶性不匹配，永远走不到
        cout << "NO SOLUTION\n";
        return 0;
    }

    memset(dist, -1, sizeof dist);
    deque<Node> dq;
    dist[0][0] = 0;
    dq.push_front({0, 0});

    // 四个方向：目标格点 (nx,ny)、涉及的元件坐标、走这条对角线元件"应该"画成什么
    int dx[4] = {1, 1, -1, -1}, dy[4] = {1, -1, 1, -1};
    char want[4] = {'\\', '/', '/', '\\'};

    while (!dq.empty()) {
        Node u = dq.front(); dq.pop_front();
        int d = dist[u.x][u.y];
        if (u.x == n && u.y == m) break;            // 出了队首就说明它已是最短

        for (int k = 0; k < 4; ++k) {
            int nx = u.x + dx[k], ny = u.y + dy[k];
            if (nx < 0 || nx > n || ny < 0 || ny > m) continue;
            int cx = min(u.x, nx), cy = min(u.y, ny);   // 这一步跨过的元件坐标
            int w = (g[cx][cy] == want[k]) ? 0 : 1;     // 方向对 = 0，要转 = 1
            if (dist[nx][ny] == -1 || d + w < dist[nx][ny]) {
                dist[nx][ny] = d + w;
                if (w == 0) dq.push_front({nx, ny});    // 0 权走队头
                else        dq.push_back({nx, ny});     // 1 权走队尾
            }
        }
    }

    if (dist[n][m] == -1) cout << "NO SOLUTION\n";
    else                  cout << dist[n][m] << "\n";
    return 0;
}''',
    explain=[
        ("int dist[505][505];", "存的是“最少旋转次数”，不是“步数”。它是 0/1 权最短路，取值范围 0..NM。"),
        ("if ((n + m) % 2) { cout &lt;&lt; \"NO SOLUTION\"; }",
         "每走一个元件，(i+j) 的奇偶性必变。从 (0,0) 出发能到的格点必须满足 i+j 为偶数，"
         "所以 N+M 为奇数时终点根本不可达。这一句直接挡掉一半无解数据。"),
        ("deque&lt;Node&gt; dq;", "普通 queue 只能从队尾进；0-1 BFS 需要把 0 权的新点插到队头，所以必须用双端队列。"),
        ("int cx = min(u.x, nx), cy = min(u.y, ny);",
         "这一步跨过的元件的左上角坐标。因为 (nx,ny) 与 (u.x,u.y) 只差 1，取最小值正好是元件的位置。"),
        ("char want[4] = {'\\\\', '/', '/', '\\\\'};",
         "四条对角线与“元件应有的字符”的对应表。注意反斜杠在 C++ 字符串里要写成 <code>'\\\\'</code>。"
         "四个方向与四个字符必须一一对应，写错一个答案就整体偏大。"),
        ("int w = (g[cx][cy] == want[k]) ? 0 : 1;",
         "方向对就不用转（0），方向错就转一次（1）。这就是边权的全部来源。"),
        ("if (dist[nx][ny] == -1 || d + w &lt; dist[nx][ny])",
         "必须用“松弛”而不是“没访问过才进”。同一个格点可能先被一条 1 权路径访问，"
         "之后才被 0 权路径找到更优值。"),
        ("if (w == 0) dq.push_front(...); else dq.push_back(...);",
         "0-1 BFS 的核心一行：0 权插队头，1 权插队尾。这样队列里的距离始终只有两种取值。"),
        ("if (u.x == n &amp;&amp; u.y == m) break;",
         "终点一出队就可以停。因为 deque 保证出队顺序的距离非降，第一次出队即最短。"),
    ],
    pitfalls=["用普通 BFS 的“没访问过就入队”：0 权边和 1 权边混在一起，答案偏大。",
              "用了 deque 但仍然“访问过就不再更新”：漏掉了“后来发现更短的 0 权路”的情况。",
              "方向字符表写错（<code>/</code> 与 <code>\\</code> 对应反了）：所有边权整体反转，答案完全不对。",
              "忘了奇偶性判断：N+M 为奇数时答案应为 NO SOLUTION，但程序可能输出一个错误的小数字。"],
    sample="输入：\n1 1\n/\n输出：\n1",
)
CH = CH(
    "序列合并", "P1631", "普及/提高-", "https://www.luogu.com.cn/problem/P1631",
    [P("有两个长度都是 N 的序列 A、B。在 A 中取一个数、在 B 中取一个数相加，一共能得到 N² 个和。"
       "求这些和里最小的 N 个，按升序输出。"),
     P("输入格式：第一行一个整数 N；第二行 N 个整数 A_i；第三行 N 个整数 B_i。"),
     P("输出格式：一行 N 个整数，为最小的 N 个和，从小到大排列，用空格隔开。"),
     P("数据范围：1 ≤ N ≤ 10⁵，1 ≤ A_i, B_i ≤ 10⁹。")],
    hint=["N² 个和存都存不下（N = 10⁵ 时是 10¹⁰ 个），必须利用“有序”。先把 A、B 都升序排序，再观察结构。",
          "固定 A_i，序列 A_i + B_1, A_i + B_2, …, A_i + B_N 是递增的（因为 B 已排序）。"
          "于是 N² 个和 = N 个递增序列的并，问题变成多路归并。",
          "要求全局第 1 小，只需在这 N 个序列的首元素里取最小 —— 用一个堆维护这 N 个候选，"
          "取出之后只把被取走的那条序列往前推一格。"],
    idea=["<b>排序。</b>把 A、B 都升序排。设排好后 A_1 ≤ … ≤ A_N，B_1 ≤ … ≤ B_N。",
          "<b>转化。</b>对每个 i，S_i = (A_i + B_1, A_i + B_2, …, A_i + B_N) 是一条非递减序列。"
          "N² 个和正是这 N 条序列的全部元素。求最小的 N 个 = N 路归并取前 N 项。",
          "<b>候选。</b>每个序列只把首元素 A_i + B_1 放进堆：堆结点存 (和, i, j)，i 是行号，j 是 B 的下标。"
          "堆里初始有 N 个元素。",
          "<b>循环 N 次。</b>取堆顶输出；若 j &lt; N，把同一行的下一个 (A_i + B_{j+1}, i, j+1) 放回堆。"
          "一出一进，堆大小恒为 N。",
          "<b>正确性。</b>堆里始终是每条序列“尚未输出部分”的首元素，而序列内部非递减，"
          "所以全局最小必定是某个序列的首元素 —— 它一定在堆里。取出后只推进该序列，"
          "其余序列的首元素不变，不变式保持。",
          "<b>为什么只推进一格不会漏。</b>S_i 的第 j+1 项只有在第 j 项被取走之后，才可能成为全局最小"
          "（它 ≥ 第 j 项，而第 j 项当时就在堆里且更小）。",
          "<b>复杂度。</b>排序 O(N log N)，归并 N 次、每次 O(log N)，总共 O(N log N)，N = 10⁵ 轻松过。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int n;
long long a[N], b[N];

struct Node {
    long long val;          // 和：A_i + B_j
    int i, j;               // 来自 A 的第 i 个、B 的第 j 个（1-indexed）
    // 小根堆：val 大的排在后面（与 sort 的 cmp 反着写）
    bool operator<(const Node &o) const { return val > o.val; }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = 1; i <= n; ++i) cin >> b[i];
    sort(a + 1, a + n + 1);
    sort(b + 1, b + n + 1);      // 两个都要排，只排一个序列就不单调了

    priority_queue<Node> pq;
    for (int i = 1; i <= n; ++i)
        pq.push({a[i] + b[1], i, 1});    // 每条序列只放首元素，共 N 个候选

    for (int t = 1; t <= n; ++t) {
        Node cur = pq.top();
        pq.pop();                        // pop 不返回值，先存堆顶
        cout << cur.val << (t == n ? '\n' : ' ');

        if (cur.j < n) {                 // 该行还有下一个，放回去
            int nj = cur.j + 1;
            pq.push({a[cur.i] + b[nj], cur.i, nj});
        }
    }
    return 0;
}''',
    explain=[
        ("sort(a + 1, a + n + 1); sort(b + 1, b + n + 1);",
         "两个序列都必须升序。只排 A 的话，固定 A_i 得到的 A_i + B_j 就不再单调，"
         "“堆里放首元素”的前提直接崩了。"),
        ("pq.push({a[i] + b[1], i, 1});",
         "初始候选是每条序列的最小项，共 N 个。不要把所有 N² 个和都塞进去 —— 内存和时间都不允许。"),
        ("bool operator<(const Node &o) const { return val > o.val; }",
         "取最小 → 小根堆 → operator&lt; 里写 val &gt; o.val。方向反了就是每次输出当前最大，答案整片错。"),
        ("cout << cur.val << (t == n ? '\\n' : ' ');",
         "行末不能多空格，用一个条件表达式控制分隔符。写成先输出再判空也等价，但别两边都加空格。"),
        ("if (cur.j < n)",
         "边界：j = N 时该行已经取完，不能再 push。不加这个判断会访问 b[N+1]，读到 0 或脏数据 → WA。"),
        ("pq.push({a[cur.i] + b[nj], cur.i, nj});",
         "只推进 cur 所在的这一行，i 必须沿用 cur.i。写成别的行号会让某条序列断层、另一条重复，答案错。"),
        ("long long val", "A_i、B_i 到 10⁹，两个相加到 2×10⁹，已经贴着 int 上限；必须 long long。"),
    ],
    pitfalls=["只排序一个序列：固定 A_i 后 A_i + B_j 不单调，堆里放的“首元素”不是最小，WA。",
              "把 N² 个和全部算出来再排序：N = 10⁵ 时是 10¹⁰ 个 long long，内存直接爆（MLE / RE）。",
              "弹出后忘记 push 下一项：堆会提前变空，循环还没走完就对空堆 top() → RE；"
              "只忘了 j 加 1（一直 push 同一个 j）：输出一堆重复值 → WA。",
              "用 int 存和：2×10⁹ 溢出成负数后堆序全乱 → WA。",
              "行末多输出一个空格：本机看不出，严格比对时会 WA。"],
)

LESSONS = [LESSON(
    89, "双端队列与优先队列",
    "把 BFS 的 queue 拆成两种新工具：deque 用两端插入把 0-1 BFS 做到 O(V+E)，"
    "priority_queue 用堆顶取最值解决多路归并与 Top-K。重点在“队头最小”的不变式与比较器方向。",
    60, ["deque", "priority_queue", "0-1 BFS"], "普及/提高-",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》第 0x26 节：广搜的变形（双端队列 BFS）",
          "《算法竞赛试炼场：洛谷 300 题精析》搜索章：0-1 BFS 与多路归并",
          "洛谷 P2085、P1631 题解区的高赞思路"],
)]
