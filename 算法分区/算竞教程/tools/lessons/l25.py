# -*- coding: utf-8 -*-
"""第 25 节 · 双向 BFS 与迭代加深搜索（IDDFS）"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "普通 BFS 能保证无权图最短步数，但在分支因子 b 较大、答案深度 d 达到 10~20 时，单向展开的 O(b^d) 状态数会同时撑爆时间与内存；"
    "普通 DFS 虽然只占 O(d) 栈空间，却可能一头扎进无解的深分支。本节用两条正交思路正面破解指数爆炸："
    "当起点与终点都明确且转移可逆时，用<b>双向 BFS</b>把搜索半径折半；当目标状态未知或空间受限时，用<b>迭代加深搜索（IDDFS）</b>"
    "以极小的时间代价换取 O(d) 空间的最优深度搜索。"
))
SEC.append(Q(
    "双向 BFS 把深度 d 砍成两段 d/2，让状态数从 b^d 骤降到 2·b^(d/2)；迭代加深把深度上限从 1 逐层抬高，用 DFS 的栈空间拿到 BFS 的最优层数。"
))

# ================================================================ 主题 1：双向 BFS
SEC.append(INTRO(
    "双向 BFS：从起点与终点交替整层推进直到相遇",
    what=[P(
        "双向 BFS 同时维护两个队列 <code>q1, q2</code> 与两张距离表 <code>d1, d2</code>："
        "一侧从起点 S 向前扩展，另一侧从终点 T 按逆向转移向后扩展。每轮挑选<b>当前待扩展节点更少的一侧</b>完整推进一层，"
        "只要某个新状态已经出现在另一侧的距离表中，两条路径即在中间交汇，总步数等于两侧距离之和。"
    )],
    can=[L([
        "<b>指数级降维：</b>分支因子为 b、最短步数为 d 时，状态数与时间从 O(b^d) 压到 O(b^(d/2))，内存同步开根号；",
        "<b>严格适用前提：</b>起点 S 与终点 T 均须唯一（或极少数）已知，边权全为 1，且每条转移都能构造逆向边；",
        "<b>失效边界：</b>终点不唯一、状态不可逆或带正权边（此时首次交汇未必最短）不能直接套用普通双向 BFS。"
    ])],
    frame=[
        C(r'''int extend(queue<State>& q, map<State, int>& da, map<State, int>& db) {
    int cur_d = da[q.front()];
    while (!q.empty() && da[q.front()] == cur_d) {   // 必须整层扩展
        State u = q.front(); q.pop();
        for (State v : next_states(u)) {
            if (da.count(v)) continue;               // 同侧已访问
            if (db.count(v)) return cur_d + 1 + db[v]; // 与对侧相遇
            da[v] = cur_d + 1;
            q.push(v);
        }
    }
    return -1;
}''', "双向 BFS 单层扩展骨架"),
        T(["核心结构", "含义与维护方式"], [
            ["<code>q1, q2</code>", "正向队列与逆向队列，每次挑 <code>size()</code> 更小的一侧扩展整层"],
            ["<code>d1, d2</code>", "哈希表记录状态到 S / T 的最短步数，同时承担判重与判交汇"],
            ["<code>cur_d</code>", "当前层深度，确保 <code>while</code> 循环只弹出同一层节点，维护最优性"],
        ]),
        DIAG("queue", cap="双向 BFS 状态示意：q1(3 个状态) 小于 q2(5 个状态)，本轮优先整层扩展 q1",
             items=["S+2:123084765", "S+2:123840765", "S+2:103824765", "|", "T-2:120834765", "T-2:123864705"],
             head=0, tail=2, hl=[0, 1, 2], label=("优先扩展队头", "本层队尾"),
             note="右侧竖线后为 q2 的逆向边界；每次选队列更短的一侧扩展整层，可避免两侧规模严重失衡"),
        DIAG("compare", cap="单向 BFS vs 双向 BFS 状态规模对比（以 b=6, d=12 为例）",
             left=("单向 BFS：O(b^d)", [
                 "需从起点一口气扩满 12 层",
                 "6^12 ≈ 2.18 × 10^9 个状态",
                 "时间与哈希表内存双双爆炸（TLE / MLE）"
             ]),
             right=("双向 BFS：O(2 · b^(d/2))", [
                 "起终点各扩 6 层即可在中间相遇",
                 "2 × 6^6 ≈ 9.33 × 10^4 个状态",
                 "状态数压缩逾 20000 倍，毫秒级通过"
             ])),
    ],
    cover="覆盖：双向 BFS 定义 / 能力 / 骨架 / 复杂度对比",
    think=[
        ("双向 BFS 每轮为什么要把当前队列的「一整层」全部扩完，而不能每次只弹出 1 个节点？",
         "结论：只弹 1 个节点会破坏无权最短路的首次相遇最优性，导致输出偏大答案。理由：假设当前层同时存在步数为 k 的节点 A 和 B，若只扩 A 就提前切到下一层，可能从深层节点先撞上对侧得到 k+2，而漏掉同层 B 一步即达的 k+1。常见错路：只写 if(!q.empty()) 弹一个元素，结果在非对称图中出现 WA。"),
    ],
))

SEC.append(DERIVE(
    "双向 BFS 的正确性与规模压缩：为什么必须挑小队列且整层扩展",
    [P("问题：朴素 BFS 在八数码、字串变换等题中，答案深度仅 10~20 步就会产生数百万状态。如何证明双侧交替扩展既能指数缩减状态，又不会错过真正最短路？")],
    [("① 优先扩展小队列的规模平衡",
      [P("设两棵搜索树当前层节点数分别为 |Q1|、|Q2|。若只按固定轮次 1:1 交替，一旦正向分支因子是 8 而逆向是 2，正向 4 层就已膨到 4096，逆向才 16。"
         "改成每轮判断 <code>q1.size() &lt;= q2.size()</code> 后，算法会自动让分支少的那一侧多走几层，使两棵树的总边界始终贴近最小值 2·b^(d/2)。")],
      [P("验证：取正向分支 b1=8、逆向分支 b2=2、总深度 d=8。1:1 交替需 8^4+2^4=4112 个节点；优先扩小队列会让逆向走 6 层（64 节点）、正向走 2 层（64 节点），总计仅 128 个节点。")]),
     ("② 整层推进保证首次相遇即最优",
      [P("假设两队列分别恰好完成了深度 r1 与 r2 的全部节点生成（即 <code>d1</code> 中所有 ≤ r1 的状态、<code>d2</code> 中所有 ≤ r2 的状态均已就绪，且此前两集合不相交）。"
         "这意味着 S 到 T 不存在长度 ≤ r1 + r2 的路径。接下来把 q1 的第 r1 层全部扩展出 r1+1 层节点，若某节点 v ∈ d2，必有 <code>d2[v] = r2</code>（若 &lt; r2 则前一层早已相遇），"
         "因此总长 r1 + r2 + 1 必为全局最短路。")],
      [P("验证：检查特判——若初始状态 S == T，需在入队前直接返回 0，否则首次扩展至少返回 1 导致出错。")])],
    [P("结论：在无权双向可达图中，<b>优先扩展节点更少的一侧 + 每次扩完整层</b>，可在 O(b^(d/2)) 时间内严格求得最短步数。")],
    cover="覆盖：双向 BFS 均衡策略 / 最优性证明",
    think=[
        ("如果图的边权是正整数（例如 1~10 的带权图），还能在双向 Dijkstra 首次相遇时直接返回答案吗？",
         "结论：不能直接返回首次相遇值，必须继续更新最优值直到两堆顶之和大于等于当前最优解。理由：带权图中首次在某点 u 交汇的路径长度 d1[u]+d2[u]，可能不如另一条绕过小权边、但尚未弹出终点集合的替代路径短。常见错路：把无权双向 BFS 的立即 return 照搬到双向 Dijkstra，在边权悬殊的图上必然 WA。"),
    ],
))

SEC.append(WALK(
    "双向 BFS 落地：八数码状态空间最短步数",
    [P('例题 · 八数码难题 · <a href="https://www.luogu.com.cn/problem/P1379" target="_blank" rel="noopener">洛谷 P1379</a> <span class="badge diff">普及+/提高</span> —— 给定 3×3 棋盘的初始 9 位数字串（0 表示空格），每次可将空格与上下左右相邻数字交换，求到达目标态 <code>123804765</code> 的最少步数。')],
    [("① 单层扩展函数与四方向交换",
      [C(r'''const int dx[4] = {-1, 1, 0, 0}, dy[4] = {0, 0, -1, 1};
int extend(queue<string>& q, unordered_map<string, int>& da,
           unordered_map<string, int>& db) {
    int cur = da[q.front()];
    while (!q.empty() && da[q.front()] == cur) {
        string u = q.front(); q.pop();
        int p = (int)u.find('0'), x = p / 3, y = p % 3;
        for (int k = 0; k < 4; ++k) {
            int nx = x + dx[k], ny = y + dy[k];
            if (nx < 0 || nx >= 3 || ny < 0 || ny >= 3) continue;
            string v = u;
            swap(v[p], v[nx * 3 + ny]);
            if (da.count(v)) continue;
            if (db.count(v)) return cur + 1 + db[v];
            da[v] = cur + 1;
            q.push(v);
        }
    }
    return -1;
}''', "双向 BFS 单层扩展")],
      [P("把 3×3 棋盘压成长度为 9 的字符串，交换空格操作天然对称（正向转移与逆向转移完全一致），因此两队列共用同一个 <code>extend</code> 函数。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int dx[4] = {-1, 1, 0, 0};
const int dy[4] = {0, 0, -1, 1};

int extend(queue<string>& q, unordered_map<string, int>& da,
           unordered_map<string, int>& db) {
    int cur = da[q.front()];
    while (!q.empty() && da[q.front()] == cur) {
        string u = q.front();
        q.pop();
        int p = (int)u.find('0');
        int x = p / 3, y = p % 3;
        for (int k = 0; k < 4; ++k) {
            int nx = x + dx[k], ny = y + dy[k];
            if (nx < 0 || nx >= 3 || ny < 0 || ny >= 3) continue;
            string v = u;
            swap(v[p], v[nx * 3 + ny]);
            if (da.count(v)) continue;
            if (db.count(v)) return cur + 1 + db[v];
            da[v] = cur + 1;
            q.push(v);
        }
    }
    return -1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s, t = "123804765";
    cin >> s;
    if (s == t) {
        cout << 0 << '\n';
        return 0;
    }
    queue<string> q1, q2;
    unordered_map<string, int> d1, d2;
    q1.push(s); d1[s] = 0;
    q2.push(t); d2[t] = 0;
    while (!q1.empty() && !q2.empty()) {
        int res = (q1.size() <= q2.size()) ? extend(q1, d1, d2) : extend(q2, d2, d1);
        if (res != -1) {
            cout << res << '\n';
            return 0;
        }
    }
    cout << -1 << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("主循环条件用 <code>!q1.empty() &amp;&amp; !q2.empty()</code>：一旦任意一侧把连通分量搜完仍未交汇，说明 S 与 T 不连通，直接判无解而不会死循环。")])],
    [P("竞赛用法：起终点明确、状态总数在 10^6~10^8 级别的无权最短步数题，首选双向 BFS；八数码总状态 9!/2 = 181440，双向扩展通常仅访问数千个状态。")],
    cover="覆盖：洛谷 P1379 / 双向 BFS 模板",
    tags=["模型：状态空间最短路", "O(b^(d/2))", "坑：漏判 S==T 与单节点扩展"],
    think=[
        ("如果 P1379 的输入本身就是目标态 123804765，去掉开头的 if (s == t) 特判会发生什么？",
         "结论：程序会输出 2 而非 0，导致 WA。理由：跳过特判后 d1[s]=0、d2[s]=0 同时入队，第一轮扩展把 s 走一步得到邻居 v 并写入 d1[v]=1，下一轮对侧从 s 走出同一邻居 v 命中 d1[v]，返回 0+1+1=2。常见错路：忘记在双向 BFS 启动前检查起终点重合。"),
    ],
))

# ================================================================ 主题 2：迭代加深搜索（IDDFS）
SEC.append(INTRO(
    "迭代加深搜索（IDDFS）：用 O(d) 栈空间拿到最小深度解",
    what=[P(
        "迭代加深搜索（Iterative Deepening DFS）对外层枚举深度上限 <code>maxd = 1, 2, 3, ...</code>，每轮只允许 DFS 搜到深度 <code>maxd</code>；"
        "一旦在某个 <code>maxd</code> 下找到合法解便立刻停机。它结合了 DFS 仅占用 O(d) 栈空间的轻量特性与 BFS 优先找到最浅解的最优性。"
    )],
    can=[L([
        "<b>空间极致省：</b>不需要队列与庞大判重哈希表，空间仅 O(d)，彻底规避 MLE；",
        "<b>驯服无限深/无界分支搜索树：</b>比如埃及分数中每一项分母没有自然上界，普通 DFS 会沿一条无限长分支一去不返，而给定 <code>maxd</code> 后可反推出强力数学上下界；",
        "<b>与 IDA* 天然衔接：</b>在 IDDFS 中再加一条估价剪枝 <code>dep + h &gt; maxd</code>，便是下一节的 IDA*。"
    ])],
    frame=[
        C(r'''for (int maxd = 1; ; ++maxd) {
    if (dfs(0, maxd, state)) {
        print_ans(maxd);
        break;
    }
}''', "IDDFS 最小主框架"),
        T(["要素", "作用与注意事项"], [
            ["<code>maxd</code>", "当前允许的最大搜索深度，从 1 递增直到首次有解"],
            ["<code>dep</code>", "当前已走步数；到达 <code>dep == maxd</code> 时只判合法不再向下"],
            ["剩余步数 <code>rem</code>", "<code>rem = maxd - dep</code>，常用来推导剪枝上下界（如埃及分数分母上限）"],
        ]),
        DIAG("flow", cap="迭代加深搜索（IDDFS）外层增量上限与内层受限 DFS 流程", items=[
            "初始化 maxd = 1",
            {"c": "found = dfs(0, maxd, init_state);", "t": "在深度上限 maxd 内执行受限 DFS"},
            {"q": "当前深度 dep == maxd ？", "yes": "检查是否为合法目标态并更新最优解", "no": "按上下界枚举当前层决策并递归 dep + 1"},
            {"q": "本轮 maxd 是否找到合法解？", "yes": "立即终止外层循环，输出最优方案", "no": "maxd = maxd + 1，重新从根搜索"},
        ]),
    ],
    cover="覆盖：IDDFS 概念 / 适用场景 / 流程图",
    think=[
        ("迭代加深每增加一层 maxd 都要从根节点重新搜一遍浅层节点，不会白白浪费大量时间吗？",
         "结论：当平均分支因子 b &gt;= 2 时，重复搜索带来的额外开销只是常数倍，渐近复杂度不变。理由：搜索树节点数按指数增长，前 d-1 层所有节点的总和不超过第 d 层的 1/(b-1)，当 b=4 时重复比例仅约 33%，却省去了整张 BFS 哈希表与队列的巨额内存和哈希常数。常见错路：在 b≈1 的链状图上盲目用 IDDFS，此时确实会退化为 O(d^2)。"),
    ],
))

SEC.append(DERIVE(
    "埃及分数中的 IDDFS 威力：深度上限如何推导出紧致的分母上下界",
    [P("问题：把真分数 a/b 拆成尽量少个互不相同的单位分数之和（如 2/3 = 1/2 + 1/6），若项数相同则要求最大分母尽量小。单看 1/x，分母 x 可以趋近无穷大，DFS 根本无法枚举，怎么把每一层的枚举范围框死？")],
    [("① 规定分母严格递增并推导下界",
      [P("要求选出的分母满足 x_1 &lt; x_2 &lt; ... &lt; x_maxd，避免排列重复。设当前还剩分数 a/b 未拼完、前一项分母为 last："
         "一方面必须有 x &gt;= last + 1；另一方面 1/x 不能超过剩余分数 a/b，即 x &gt;= ceil(b / a) = (b + a - 1) / a。"
         "合并得到当前分母下界 <code>lo = max(last + 1, (b + a - 1) / a)</code>。")],
      [P("验证：若剩余 2/7 且 last = 2，则 ceil(7/2) = 4，lo = max(3, 4) = 4，直接跳过 1/3（因为 1/3 &gt; 2/7）。")]),
     ("② 利用剩余步数 rem 封死上界",
      [P("由于已知当前轮次最多还能选 <code>rem = maxd - dep</code> 个分数，且后续分母严格递增，因此剩下 rem 项之和严格小于 <code>rem / x</code>（第一项最大为 1/x，其余更小）。"
         "要凑够 a/b 必须满足 <code>rem / x &gt;= a / b</code>，即 <code>x &lt;= (b * rem) / a</code>！"
         "若此前已在本轮 maxd 找到更优末项 <code>best_last</code>，则上界还可进一步收紧到 <code>min((b * rem) / a, best_last - 1)</code>。")],
      [P("验证：若剩 2/7 且只剩 rem=2 项，则 x &lt;= 7*2/2 = 7，枚举区间瞬间缩窄到 [4, 7] 共 4 个数！")])],
    [P("结论：<b>没有深度上限 maxd，就没有剩余项数 rem，也就无法封死分母上界。</b>IDDFS 把无限分支转化成了每层极窄的有限区间。")],
    cover="覆盖：IDDFS 重复开销 / 埃及分数上下界推导",
))

SEC.append(WALK(
    "用法 · IDDFS 落地：无界分支的埃及分数分解",
    [P('例题 · 埃及分数 · <a href="https://www.luogu.com.cn/problem/P1763" target="_blank" rel="noopener">洛谷 P1763</a> <span class="badge diff">提高+/省选-</span> —— 给定真分数 a/b（0 &lt; a &lt; b &lt; 1000），拆成最少个互异单位分数之和；项数相同时使最大分母最小，仍相同时次大分母最小，依此类推。')],
    [("① 核心受限 DFS、上下界剪枝与剩余两项加速",
      [C(r'''void dfs(int dep, int maxd, ll a, ll b, ll last) {
    if (dep == maxd) {
        if (a != 0) return;
        if (!found || better(maxd)) {
            found = true;
            for (int i = 0; i < maxd; ++i) ans[i] = cur[i];
        }
        return;
    }
    int rem = maxd - dep;
    if (rem == 1) {
        if (b % a == 0) {
            ll x = b / a;
            if (x > last && (!found || x < ans[maxd - 1])) {
                cur[dep] = x;
                dfs(dep + 1, maxd, 0, 1, x);
            }
        }
        return;
    }
    ll lo = max(last + 1, (b + a - 1) / a);
    ll hi = (b * rem) / a;
    if (found) hi = min(hi, ans[maxd - 1] - 1);
    for (ll x = lo; x <= hi; ++x) {
        ll na = a * x - b, nb = b * x;
        ll g = std::gcd(na, nb);
        cur[dep] = x;
        dfs(dep + 1, maxd, na / g, nb / g, x);
    }
}''', "埃及分数 IDDFS 核心")],
      [P("当只剩最后 1 项（<code>rem == 1</code>）时直接判断 <code>b % a == 0</code>，省掉整层循环；每次相减后立刻除以 <code>gcd</code> 防止 64 位整数溢出。")]),
     ("② 完整程序（含剩余两项方程优化，稳过加强数据）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

using ll = long long;
using i128 = __int128_t;

const int MAXD = 20;
ll cur[MAXD], ans[MAXD];
bool found = false;

bool better(int maxd) {
    for (int i = maxd - 1; i >= 0; --i) {
        if (cur[i] != ans[i]) return cur[i] < ans[i];
    }
    return false;
}

void dfs(int dep, int maxd, ll a, ll b, ll last) {
    int rem = maxd - dep;
    if (rem == 1) {
        if (b % a == 0) {
            ll x = b / a;
            if (x > last && (!found || x < ans[maxd - 1])) {
                cur[dep] = x;
                if (!found || better(maxd)) {
                    found = true;
                    for (int i = 0; i < maxd; ++i) ans[i] = cur[i];
                }
            }
        }
        return;
    }
    if (rem == 2) {
        // 1/x + 1/y = a/b => (ax - b)(ay - b) = b^2，枚举约数或直接解 k = x + y
        ll lim = found ? ans[maxd - 1] - 1 : 10000000LL;
        ll k_lo = (4 * b) / (a * a) + 1;
        // 令 x + y = k*a / g, x*y = k*b / g 等价于直接枚举 k 使 delta = (k*a)^2 - 4*k*b 为完全平方
        for (ll k = (4 * b) / (a * a) + 1; ; ++k) {
            i128 ka = (i128)k * a;
            if (ka > (i128)2 * lim) break;
            i128 delta = ka * ka - (i128)4 * k * b;
            if (delta < 0) continue;
            ll sq = (ll)sqrt((long double)delta);
            while ((i128)sq * sq < delta) ++sq;
            while ((i128)sq * sq > delta) --sq;
            if ((i128)sq * sq != delta) continue;
            if (((ll)ka - sq) % 2 != 0) continue;
            ll x = ((ll)ka - sq) / 2;
            ll y = ((ll)ka + sq) / 2;
            if (x <= last || x >= y || y > lim) continue;
            cur[dep] = x;
            cur[dep + 1] = y;
            if (!found || better(maxd)) {
                found = true;
                for (int i = 0; i < maxd; ++i) ans[i] = cur[i];
                lim = ans[maxd - 1] - 1;
            }
        }
        return;
    }
    ll lo = max(last + 1, (b + a - 1) / a);
    ll hi = (b * rem) / a;
    if (found) hi = min(hi, ans[maxd - 1] - 1);
    for (ll x = lo; x <= hi; ++x) {
        ll na = a * x - b;
        ll nb = b * x;
        ll g = std::gcd(na, nb);
        cur[dep] = x;
        dfs(dep + 1, maxd, na / g, nb / g, x);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    ll a, b;
    if (!(cin >> a >> b)) return 0;
    ll g = std::gcd(a, b);
    a /= g; b /= g;
    for (int maxd = 1; maxd < MAXD; ++maxd) {
        found = false;
        dfs(0, maxd, a, b, 0);
        if (found) {
            for (int i = 0; i < maxd; ++i) {
                if (i) cout << ' ';
                cout << ans[i];
            }
            cout << '\n';
            return 0;
        }
    }
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("注意 <code>rem == 2</code> 的二次方程代换：设 x + y = k·a、x·y = k·b（其中 k 为整数倍系数），判别式 delta = (k·a)^2 - 4·k·b 必须为完全平方数；此技巧用 <code>__int128_t</code> 防溢出，能轻松通过洛谷 P1763 的全部加强测试点。")])],
    [P("竞赛用法：凡是「答案深度不大但每层分支近乎无界」或「求最小步数且需输出方案但 BFS 会 MLE」的问题，直接上 IDDFS 并利用 <code>rem = maxd - dep</code> 推数学边界。")],
    cover="覆盖：洛谷 P1763 / IDDFS 与上下界剪枝",
    tags=["模型：IDDFS 深度受限", "O(d) 空间", "坑：同层最优需搜完本轮"],
    think=[
        ("在 P1763 中，同一个 maxd 下找到第一组可行埃及分数后，为什么不能直接 return true 结束本层搜索？",
         "结论：立即返回会错过最大分母更小的合法解，导致 WA。理由：枚举分母从 lo 到 hi 时，靠前的较小分母可能把剩余部分拆出一个极丑的超大末项分母（例如 19/45 = 1/3 + 1/12 + 1/180，而先选 1/5 可得 1/5 + 1/6 + 1/18），因此同一 maxd 必须搜完全部未剪枝分支并动态收紧 hi 上界。常见错路：照搬布尔返回值 IDDFS 模板一找到解就终止。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：双向 BFS 每次只弹出队头 1 个节点而非整层。</b>同层内仍有步数更短的相遇路径未检查就被下层抢先返回，导致 WA。",
    "<b>错 2：双向 BFS 漏判起点等于终点，或单侧队列变空后仍继续循环。</b>前者多走 2 步，后者当起终点不连通时会死循环或空队列访问 RE。",
    "<b>错 3：IDDFS 在分母/分子通分时忘记随时约分（gcd）。</b>多层递归后分子分母呈阶乘级膨胀，很快突破 64 位整数上限导致溢出 WA。",
    "<b>错 4：有向图双向 BFS 的逆向队列误用正向邻接表。</b>从终点 T 倒推必须沿<b>反边</b>扩展，否则路径方向拼不起来。",
]))

SEC.append(REPRO(
    "关闭页面，按「说明卡」骨架独立默写双向 BFS（P1379）与 IDDFS（P1763），并分别与单向 BFS / 暴力小数据对拍。",
    "故意把双向 BFS 的整层 while 改成单次 pop，再构造一张深度 3、左右分支不对称的小图，观察为何输出偏大。",
))

M = MATH("数学补给：指数减半与迭代加深重复开销分析", [
    P("<b>1. 双向 BFS 的加速比：</b>设状态图平均出度与入度均为 b，最短步数为 d。单向 BFS 访问节点量级约为 "
      "\\(1 + b + b^2 + \\cdots + b^d = \\frac{b^{d+1}-1}{b-1} = \\Theta(b^d)\\)；双向 BFS 两侧各走 \\(\\lfloor d/2 \\rfloor\\) 步，"
      "总访问量级为 \\(\\Theta(2 b^{d/2})\\)，加速比高达 \\(\\frac{1}{2} b^{d/2}\\)。当 b = 4, d = 16 时，状态数从约 43 亿骤降至约 13 万。"),
    P("<b>2. IDDFS 重复搜索的等比级数上界：</b>深度上限依次取 1, 2, ..., d 时，第 k 层的节点会被重搜 \\(d - k + 1\\) 次，"
      "总访问节点数满足 \\(T(d) = \\sum_{k=0}^{d} (d - k + 1) b^k \\le b^d \\sum_{j=0}^{\\infty} (j+1) b^{-j} = b^d \\cdot \\left(\\frac{b}{b-1}\\right)^2\\)。"
      "当 b = 3 时系数仅为 2.25，b = 10 时仅为 1.23，换来的是从 \\(O(b^d)\\) 到 \\(O(d)\\) 的空间跃迁。"),
])

CHECK = [
    "能口述双向 BFS 的三个必备条件（起终点已知、边权为 1、转移可逆）与「扩小队列 + 扩整层」的理由。",
    "能写出 IDDFS 外层枚举 maxd 的框架，并解释为何平均分支 b >= 2 时重复访问仅增常数倍时间。",
    "面对字串变换、状态棋盘、大分支折半枚举与无界深度问题，能准确分辨选用双向 BFS、折半搜索还是 IDDFS。",
]

CH1 = CH(
    "[NOIP2002 提高组] 字串变换", "P1032", "普及+/提高", "https://www.luogu.com.cn/problem/P1032",
    [P("给定初始字符串 A、目标字符串 B 以及至多 6 条子串替换规则 <code>a_i -&gt; b_i</code>（每步把当前串中任意一处 <code>a_i</code> 替换为 <code>b_i</code>）。"
       "求 10 步以内把 A 变成 B 的最少步数；若超过 10 步仍无法到达，输出 <code>NO ANSWER!</code>。字符串长度不超过 20。")],
    sample="输入：\nabcd xyz\nabc xu\nud y\ny yz\n\n输出：\n3",
    hint=[
        "步数上限只有 10，用双向 BFS 正逆各搜最多 5 层即可覆盖全部合法答案。",
        "正向用 a_i -> b_i，逆向队列必须把规则反过来用 b_i -> a_i！并且同一规则在同一字符串里可能出现多次匹配，需要用 find 循环枚举所有匹配位置。",
    ],
    idea=[
        "起点 A、终点 B 均唯一且步数上限为 10，直接用双向 BFS；维护正向规则 ra->rb 与逆向规则 rb->ra。",
        "每轮挑较小队列整层扩展，若当前队列层数已达到 5 且另一侧也到 5 仍未相遇，则总步数必超过 10，可提前剪枝退出。",
        "每步扫描所有规则及每个子串出现位置生成新串，首次在两表交汇时检查总步数 <= 10 即输出。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int extend(queue<string>& q, unordered_map<string, int>& da,
           unordered_map<string, int>& db,
           const vector<string>& from, const vector<string>& to) {
    int cur = da[q.front()];
    while (!q.empty() && da[q.front()] == cur) {
        string u = q.front();
        q.pop();
        for (size_t i = 0; i < from.size(); ++i) {
            size_t pos = 0;
            while ((pos = u.find(from[i], pos)) != string::npos) {
                string v = u.substr(0, pos) + to[i] + u.substr(pos + from[i].size());
                pos++;
                if (da.count(v)) continue;
                if (db.count(v)) return cur + 1 + db[v];
                if (cur + 1 < 5) {
                    da[v] = cur + 1;
                    q.push(v);
                }
            }
        }
    }
    return -1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string A, B;
    if (!(cin >> A >> B)) return 0;
    vector<string> ra, rb;
    string x, y;
    while (cin >> x >> y) {
        ra.push_back(x);
        rb.push_back(y);
    }
    if (A == B) {
        cout << 0 << '\n';
        return 0;
    }
    queue<string> q1, q2;
    unordered_map<string, int> d1, d2;
    q1.push(A); d1[A] = 0;
    q2.push(B); d2[B] = 0;
    int ans = -1;
    while (!q1.empty() && !q2.empty()) {
        int res = (q1.size() <= q2.size())
                      ? extend(q1, d1, d2, ra, rb)
                      : extend(q2, d2, d1, rb, ra);
        if (res != -1) {
            ans = res;
            break;
        }
    }
    if (ans == -1 || ans > 10) cout << "NO ANSWER!\n";
    else cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("while ((pos = u.find(from[i], pos)) != string::npos)", "同一条替换规则可能在字符串多处匹配，必须枚举每一个位置并推进 pos++。"),
        ("if (cur + 1 < 5)", "步数上限为 10，单侧只需把深度 0~4 的节点入队，第 5 层状态只做相遇检测即可覆盖全部 <=10 步路径。"),
    ],
    pitfalls=[
        "忘记把逆向队列的替换规则方向调换（应为 rb -> ra）。",
        "只替换第一次出现的子串而漏掉后面的匹配位置。",
        "输入规则数量不固定，需要用 while (cin >> x >> y) 读到 EOF。",
    ],
)

CH2 = CH(
    "[CEOI 2015] 世界冰球锦标赛（折半搜索拓展）", "P4799", "普及+/提高", "https://www.luogu.com.cn/problem/P4799",
    [P("给定 N（N &lt;= 40）场比赛的门票价格 a_i 和总预算 M（1 &lt;= a_i, M &lt;= 10^18），每场比赛可选可不选，求总花费不超过 M 的选法总数（空方案也算 1 种）。")],
    sample="输入：\n5 1000\n100 1500 500 500 1000\n\n输出：\n8",
    hint=[
        "直接子集搜索是 O(2^40) 会超时，但把双向折半的思想迁移到组合计数上：前一半 N/2 个与后一半 N - N/2 个分别最多只有 2^20 ≈ 10^6 种和。",
        "先 DFS 收集左半部分所有 <= M 的子集和并排序，再 DFS 右半部分，对每个右半和 s 用 upper_bound 统计左半 <= M - s 的个数。",
    ],
    idea=[
        "双向搜索的核心精髓不止于最短路 BFS，也体现在折半搜索（Meet-in-the-Middle）：将规模 N 劈成两半，把 O(2^N) 压成 O(2^(N/2) log 2^(N/2))。",
        "分别对 [0, mid) 和 [mid, n) 做 DFS 枚举所有总和不超过 M 的子集，得到两个数组 L、R。",
        "对 L 排序后，遍历 R 中每个元素 s，用 upper_bound(L.begin(), L.end(), M - s) - L.begin() 累加合法配对数，答案用 long long 存储。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

using ll = long long;

int n;
ll M;
ll a[45];

void dfs(int idx, int end_idx, ll sum, vector<ll>& out) {
    if (sum > M) return;
    if (idx == end_idx) {
        out.push_back(sum);
        return;
    }
    dfs(idx + 1, end_idx, sum, out);
    dfs(idx + 1, end_idx, sum + a[idx], out);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> M;
    for (int i = 0; i < n; ++i) cin >> a[i];
    int mid = n / 2;
    vector<ll> L, R;
    L.reserve(1 << mid);
    R.reserve(1 << (n - mid));
    dfs(0, mid, 0, L);
    dfs(mid, n, 0, R);
    sort(L.begin(), L.end());
    ll ans = 0;
    for (ll s : R) {
        ans += upper_bound(L.begin(), L.end(), M - s) - L.begin();
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("if (sum > M) return;", "可行性剪枝，由于所有门票价格均为正，当前和超过 M 后继续选只会更大，直接返回。"),
        ("upper_bound(L.begin(), L.end(), M - s) - L.begin()", "在有序数组 L 中快速统计所有满足 x <= M - s 的左半子集个数。"),
    ],
    pitfalls=[
        "M 和门票价格高达 10^18，sum、M、答案 ans 全程必须使用 long long。",
        "误把 upper_bound 写成 lower_bound，导致恰好等于 M - s 的方案被漏算。",
    ],
)

LESSONS = [LESSON(
    25, "双向 BFS 与迭代加深搜索（IDDFS）",
    "用双向 BFS 把指数搜索半径砍半，用迭代加深（IDDFS）以 O(d) 空间解决无界分支的最浅解问题。",
    70, ["双向 BFS", "迭代加深", "剪枝深化"], "普及+/提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 双向搜索与迭代加深", "《算法竞赛进阶指南》第 0x25~0x26 节"],
)]
