# -*- coding: utf-8 -*-
"""CF 难度分章课程的 13 类主题卡。

每节固定：2 张推导卡 + 1 张落地卡。主题卡是“这一类题怎么认、怎么转化”的
通用骨架；4 道真题各自有独立的题意/思路/代码卡。模板代码独立可编译。
"""
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import dsl as D  # noqa: E402

# name, signal, transform, walk_title, walk_req, walk_code, walk_why,
# warn(3), math_title, math_body, think(3)
TOPICS = {
    "贪心与交换论证": dict(
        signal="题面问“最多/最少/字典序最小”，每一步的选择只影响后面，且局部最优看起来能推到全局。",
        transform="先按某个关键字排序，再用交换论证：如果相邻两个选择交换后不更差，排序后的贪心就是最优。",
        walk_title="区间调度：按右端点排序，能选就选",
        walk_req="给 n 个区间 [l,r]，选尽量多的互不重叠区间。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<pair<int,int>> seg(n);
    for (auto &x : seg) cin >> x.second >> x.first; // (r,l)
    sort(seg.begin(), seg.end());

    int ans = 0, last = INT_MIN;
    for (auto [r, l] : seg) {
        if (l >= last) {          // 不重叠：左端点 >= 上一个右端点
            ++ans;
            last = r;
        }
    }
    cout << ans << "\n";
    return 0;
}''',
        walk_why="按右端点排序后，每次选结束最早的区间，给后面留出的空间最大；交换论证可证明不会更差。",
        warn=[
            "只按左端点排序：反例是长区间包住很多短区间，会少选。",
            "贪心前没证明交换论证：样例过、构造数据 WA。",
            "边界：区间端点相等算不算重叠，按题面确认。",
        ],
        math_title="交换论证的写法",
        math_body="假设最优解与贪心解在第一个不同位置选了不同的元素；把最优解里的那个元素换成贪心选的，证明答案不变差。重复下去，贪心解也是最优。",
        think=[
            "如果要求“区间覆盖总长度最大”，按右端点排序还成立吗？",
            "把“不重叠”改成“最多允许 k 层重叠”，贪心要怎么改？",
            "什么时候排序关键字应该换成左端点/长度/比值？",
        ],
    ),
    "数学与数论": dict(
        signal="题面出现整除、同余、gcd/lcm、质数、进制、计数取模，或数据范围大到不能枚举。",
        transform="把条件写成整除/同余式；枚举约数、余数类或质因子；用 gcd/快速幂/筛法把重复计算压掉。",
        walk_title="筛法 + 快速幂：把质数和幂次预处理掉",
        walk_req="求 1..n 的质数个数，以及 a^b mod p。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;
using int64 = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n; int64 a, b, p;
    cin >> n >> a >> b >> p;

    vector<int> prime;
    vector<bool> is(n + 1, true);
    is[0] = is[1] = false;
    for (int i = 2; i <= n; ++i) {
        if (!is[i]) continue;
        prime.push_back(i);
        if (1LL * i * i <= n)
            for (int j = i * i; j <= n; j += i) is[j] = false;
    }

    int64 ans = 1 % p;
    while (b) {
        if (b & 1) ans = ans * a % p;
        a = a * a % p;
        b >>= 1;
    }
    cout << prime.size() << " " << ans << "\n";
    return 0;
}''',
        walk_why="筛法每个合数只被最小质因子筛一次；快速幂把 b 次乘法压成 O(log b)。",
        warn=[
            "乘法前没开 long long：1e9 * 1e9 溢出。",
            "筛法下标从 0/1 开始，忘记把 0、1 标成非质数。",
            "模数为 1 时快速幂初值要写 1 % p。",
        ],
        math_title="同余与逆元",
        math_body="a ≡ b (mod m) 表示 m | (a-b)。若 gcd(a,m)=1，a 在模 m 下存在逆元；组合数取模常用费马小定理 a^(p-2)。",
        think=[
            "n 到 1e7 时，埃氏筛和线性筛的复杂度差在哪？",
            "要求 gcd(a,b) 但 a,b 到 1e18，不能枚举约数，怎么办？",
            "组合数取模但模数不是质数，费马小定理还能用吗？",
        ],
    ),
    "动态规划": dict(
        signal="决策可以分阶段，当前状态能由更小的状态推出来，数据范围通常在 n≤5000 或值域≤1e5。",
        transform="定义“前 i 个/容量 j/最后一个选谁”的状态；写转移；能压维就压维，注意遍历顺序。",
        walk_title="0/1 背包：倒序枚举容量",
        walk_req="n 件物品，每件重量 w、价值 v，背包容量 W，每件最多选一次。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, W;
    cin >> n >> W;
    vector<long long> dp(W + 1, 0);
    for (int i = 0; i < n; ++i) {
        int w; long long v;
        cin >> w >> v;
        for (int j = W; j >= w; --j)     // 倒序：保证每件只用一次
            dp[j] = max(dp[j], dp[j - w] + v);
    }
    cout << dp[W] << "\n";
    return 0;
}''',
        walk_why="dp[j] 表示容量 j 的最大价值；倒序枚举让 dp[j-w] 还是“没选当前物品”的旧值。",
        warn=[
            "0/1 背包正序枚举：同一件物品被重复选，变成完全背包。",
            "多测没清空 dp / 边界 W=0。",
            "价值/答案超过 int：开 long long。",
        ],
        math_title="状态与转移的计数",
        math_body="状态数 × 每个状态的转移数 = 时间复杂度。先数状态，再数转移；如果转移是区间最值，可以用前缀/单调队列优化。",
        think=[
            "完全背包把容量循环改成正序，为什么就允许重复选？",
            "如果要求“恰好装满”，dp 初值应该怎么改？",
            "转移是 dp[i] = max(dp[j] + ...) 且 j 是一段区间，怎么优化？",
        ],
    ),
    "数据结构": dict(
        signal="多次区间查询/单点修改、动态第 k 小、连通性变化，或需要把操作离线。",
        transform="把操作变成可合并的贡献；单点改区间查用 Fenwick，区间改区间查用线段树，连通性用 DSU。",
        walk_title="树状数组：单点加、前缀和",
        walk_req="给 n 个数，支持单点加、查询前缀和。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

struct BIT {
    int n; vector<long long> t;
    BIT(int n) : n(n), t(n + 1, 0) {}
    void add(int i, long long v) {
        for (; i <= n; i += i & -i) t[i] += v;
    }
    long long sum(int i) {
        long long s = 0;
        for (; i > 0; i -= i & -i) s += t[i];
        return s;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    BIT bit(n);
    for (int i = 1; i <= n; ++i) { int x; cin >> x; bit.add(i, x); }
    while (q--) {
        int op, x, y;
        cin >> op >> x >> y;
        if (op == 1) bit.add(x, y);
        else cout << bit.sum(y) - bit.sum(x - 1) << "\n";
    }
    return 0;
}''',
        walk_why="Fenwick 的每个节点管一段 lowbit 区间；修改沿 i += lowbit 上跳，查询沿 i -= lowbit 下跳，都是 O(log n)。",
        warn=[
            "下标从 0 开始：Fenwick 必须从 1 开始。",
            "区间和用 sum(r)-sum(l-1)，忘记减 1。",
            "long long：多次累加会溢出 int。",
        ],
        math_title="lowbit 与区间划分",
        math_body="lowbit(i)=i&-i。Fenwick 把前缀 [1..i] 拆成 O(log n) 个不相交区间，每个区间对应一个节点。",
        think=[
            "区间加、单点查怎么用差分 + Fenwick 做？",
            "区间加、区间和需要维护几个 BIT？",
            "带删除的连通性，为什么普通 DSU 不够？",
        ],
    ),
    "二分与双指针": dict(
        signal="题面出现“最大化最小值/最小化最大值/至少 k 个”，或答案有单调性。",
        transform="把答案当变量写 check(mid)；确认 check 单调；二分边界用 lo/hi 半开区间，最后核对。",
        walk_title="二分答案：找最小的可行值",
        walk_req="给 n 个数，找最小的 x，使得至少 k 个数 ≤ x。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int &x : a) cin >> x;
    sort(a.begin(), a.end());

    int lo = 0, hi = n;          // [lo,hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (mid + 1 >= k) hi = mid;   // 至少有 k 个 <= a[mid]
        else lo = mid + 1;
    }
    cout << a[lo] << "\n";
    return 0;
}''',
        walk_why="排序后“至少 k 个 ≤ x”等价于 x 至少是第 k 小的数；二分下标找第 k 小。",
        warn=[
            "check 不单调还二分：先证明单调性。",
            "边界：答案可能是 0 / n / 1e18，lo/hi 初值要覆盖。",
            "mid 用 (lo+hi)/2 在 long long 下也可能溢出，写 lo+(hi-lo)/2。",
        ],
        math_title="二分答案的复杂度",
        math_body="check 一次 O(n)，二分 O(log V)，总 O(n log V)。V 是答案值域；如果答案在数组下标里，log n。",
        think=[
            "“最大化最小值”和“最小化最大值”的 check 有什么区别？",
            "答案在实数域时，二分终止条件怎么写？",
            "双指针为什么要求决策单调？举一个不单调的反例。",
        ],
    ),
    "图论与树": dict(
        signal="题面出现点与边、连通块、最短路、树上路径、入度/出度、分层。",
        transform="先建图（显式/隐式/反向/分层）；无权用 BFS，非负权用 Dijkstra，DAG 用拓扑，树上用 DFS/换根。",
        walk_title="Dijkstra：非负权单源最短路",
        walk_req="n 点 m 边，边权非负，求 1 到每个点的最短路。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    cin >> n >> m;
    vector<vector<pair<int,int>>> g(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        g[u].push_back({v, w});
    }

    const ll INF = (1LL << 60);
    vector<ll> d(n + 1, INF);
    priority_queue<pair<ll,int>, vector<pair<ll,int>>, greater<>> pq;
    d[1] = 0; pq.push({0, 1});
    while (!pq.empty()) {
        auto [du, u] = pq.top(); pq.pop();
        if (du != d[u]) continue;       // 过期状态
        for (auto [v, w] : g[u]) {
            if (d[v] > du + w) {
                d[v] = du + w;
                pq.push({d[v], v});
            }
        }
    }
    for (int i = 1; i <= n; ++i)
        cout << (d[i] == INF ? -1 : d[i]) << " \n"[i == n];
    return 0;
}''',
        walk_why="每次取出当前距离最小的未确定点，它的最短路已经确定；松弛它的出边。过期状态用 du!=d[u] 跳过。",
        warn=[
            "有负权边：Dijkstra 不成立，要用 Bellman-Ford/SPFA。",
            "INF 太小：路径和可能超过 1e18。",
            "多测没清空邻接表和距离。",
        ],
        math_title="最短路的松弛",
        math_body="三角不等式：d[v] ≤ d[u] + w(u,v)。所有最短路算法都在反复用这条不等式把 d 变小，直到无法松弛。",
        think=[
            "边权只有 0/1 时，为什么 0-1 BFS 比 Dijkstra 快？",
            "分层图最短路怎么建边？",
            "树上路径查询什么时候用 LCA，什么时候用换根 DP？",
        ],
    ),
    "构造与实现": dict(
        signal="要求输出任意一种方案/排列/矩阵，或按规则模拟一个过程。",
        transform="先构造 n 很小的情况；找不变量/周期；从 n 推到 n+1；最后检查边界与输出格式。",
        walk_title="构造一个相邻差不为 1 的排列",
        walk_req="给 n，输出 1..n 的一个排列，使相邻两数差的绝对值都不等于 1。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<int> ans;
    for (int i = 2; i <= n; i += 2) ans.push_back(i);
    for (int i = 1; i <= n; i += 2) ans.push_back(i);

    for (int i = 0; i < n; ++i) cout << ans[i] << " \n"[i + 1 == n];
    return 0;
}''',
        walk_why="先放所有偶数，再放所有奇数；偶偶/奇奇差至少 2，交界处 2 和 1 差 1 只在 n 很小时出现，需按题面处理。",
        warn=[
            "只构造了一组样例，没验证 n=1/2/3。",
            "输出多一个空格/换行导致 PE/WA。",
            "构造方案不满足题面所有约束，只满足了样例。",
        ],
        math_title="构造题的三件套",
        math_body="不变量（奇偶、总和、逆序对）、周期（每 k 个一循环）、归纳（从 n 到 n+1 加两个数）。先找其中一个。",
        think=[
            "n=1/2/3 时你的构造还成立吗？",
            "如果要求字典序最小，构造要怎么改？",
            "怎么用随机小数据暴力验证构造的合法性？",
        ],
    ),
    "排序与暴力": dict(
        signal="n≤2000/5000，或答案只与大小关系有关；可以枚举两个点/子集/分界点。",
        transform="先排序把无序变有序；枚举分界点/两端；用前缀、后缀、双指针把内层优化掉。",
        walk_title="排序 + 枚举分界点",
        walk_req="给 n 个数，选两个不相交子数组，使各自和最大。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<long long> a(n + 1), pre(n + 1), suf(n + 2);
    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = 1; i <= n; ++i) pre[i] = max(pre[i - 1], 0LL) + a[i];
    for (int i = n; i >= 1; --i) suf[i] = max(suf[i + 1], 0LL) + a[i];

    long long best = LLONG_MIN;
    for (int i = 1; i < n; ++i) best = max(best, pre[i] + suf[i + 1]);
    cout << best << "\n";
    return 0;
}''',
        walk_why="枚举分界点 i，左段最大子段和是 pre[i]，右段是 suf[i+1]；两段独立，直接相加。",
        warn=[
            "子数组不能为空时，pre 的初值不能取 0。",
            "答案可能为负：best 初始化成 LLONG_MIN。",
            "排序后丢失原下标：需要下标时存 pair。",
        ],
        math_title="枚举的复杂度账",
        math_body="O(n²) 在 n=5000 时约 2.5e7，能过；n=1e5 必须 O(n log n)。先算清 n 的上限再决定枚举几层。",
        think=[
            "枚举分界点后，左右两段的最大子段和怎么 O(1) 得到？",
            "如果要求两个子数组不重叠但顺序可交换，需要枚举几次？",
            "n=1e5 时，这题还能怎么优化？",
        ],
    ),
    "组合计数": dict(
        signal="问方案数/排列数/选择数，或“至少/至多”可以用补集。",
        transform="把方案拆成独立选择相乘；用组合数/容斥；模数质数时预处理阶乘逆元。",
        walk_title="阶乘与逆元：预处理组合数",
        walk_req="q 次询问 C(n,m) mod 1e9+7。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;
using ll = long long;
const int MOD = 1000000007;
const int N = 200005;

ll qpow(ll a, ll b) {
    ll r = 1;
    while (b) { if (b & 1) r = r * a % MOD; a = a * a % MOD; b >>= 1; }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    vector<ll> fac(N), ifac(N);
    fac[0] = 1;
    for (int i = 1; i < N; ++i) fac[i] = fac[i - 1] * i % MOD;
    ifac[N - 1] = qpow(fac[N - 1], MOD - 2);
    for (int i = N - 2; i >= 0; --i) ifac[i] = ifac[i + 1] * (i + 1) % MOD;

    int q; cin >> q;
    while (q--) {
        int n, m; cin >> n >> m;
        if (m < 0 || m > n) { cout << 0 << "\n"; continue; }
        cout << fac[n] * ifac[m] % MOD * ifac[n - m] % MOD << "\n";
    }
    return 0;
}''',
        walk_why="C(n,m)=n!/(m!(n-m)!)，模质数时用费马小定理求阶乘逆元；O(N) 预处理，O(1) 询问。",
        warn=[
            "模数不是质数：不能用费马小定理。",
            "n 超过预处理上限：按最大 n 开数组。",
            "m<0 或 m>n：直接返回 0。",
        ],
        math_title="容斥的符号",
        math_body="|A∪B|=|A|+|B|-|A∩B|。多个集合时按交集大小交替加减；先想“补集是不是更好算”。",
        think=[
            "C(n,m) 的模数不是质数，怎么用 exgcd/Lucas？",
            "“至少一个”和“恰好一个”的容斥有什么区别？",
            "方案数很大但只需比较大小，能不能不取模？",
        ],
    ),
    "字符串": dict(
        signal="子串、前缀、回文、字典序、模式匹配，或需要比较大量字符串。",
        transform="把字符串变成数组（字符/哈希/前缀函数）；用 KMP/Z/Trie/哈希把 O(n²) 比较压掉。",
        walk_title="前缀函数：KMP 的骨架",
        walk_req="给字符串 s，求每个前缀的最长 border 长度。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string s;
    cin >> s;
    int n = (int)s.size();
    vector<int> pi(n, 0);
    for (int i = 1; i < n; ++i) {
        int j = pi[i - 1];
        while (j > 0 && s[i] != s[j]) j = pi[j - 1];
        if (s[i] == s[j]) ++j;
        pi[i] = j;
    }
    for (int i = 0; i < n; ++i) cout << pi[i] << " \n"[i + 1 == n];
    return 0;
}''',
        walk_why="pi[i] 是 s[0..i] 的最长真 border；失配时沿 pi 链回退，总回退次数 O(n)。",
        warn=[
            "pi[0] 必须是 0，不能从 1 开始。",
            "字符串下标 0/1 混用，border 长度和下标差 1。",
            "哈希冲突：用双哈希或随机 base。",
        ],
        math_title="border 与周期",
        math_body="若长度为 p 的前缀等于长度为 p 的后缀，则 n-p 是一个周期。KMP 的 pi 链能枚举所有 border。",
        think=[
            "怎么用 pi 求最小循环节？",
            "Z 函数和前缀函数分别适合什么题？",
            "哈希怎么做子串比较？冲突概率怎么估？",
        ],
    ),
    "位运算": dict(
        signal="n≤20/25，或状态只由“选/不选”组成；需要枚举子集/超集。",
        transform="用 mask 表示集合；枚举子集用 sub=(sub-1)&mask；低位用 x&-x。",
        walk_title="枚举所有子集",
        walk_req="给 n 个物品，输出所有子集的下标。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    for (int mask = 0; mask < (1 << n); ++mask) {
        cout << "{";
        for (int i = 0; i < n; ++i)
            if (mask >> i & 1) cout << i << " ";
        cout << "}\n";
    }
    return 0;
}''',
        walk_why="每个 mask 的二进制位表示一个子集；n≤20 时 2^n≤1e6，可以全部枚举。",
        warn=[
            "1<<n 用 int 在 n=31 时溢出。",
            "枚举子集的 sub 从 mask 开始，不是 mask-1。",
            "位运算优先级：& 低于 ==，要加括号。",
        ],
        math_title="子集枚举的复杂度",
        math_body="枚举所有子集 O(2^n)；枚举每个 mask 的所有子集总复杂度 O(3^n)，因为每个元素有“不在 mask/在 mask 不在 sub/在 sub”三种状态。",
        think=[
            "3^n 的子集枚举为什么是 3^n 而不是 4^n？",
            "怎么用 SOS DP 求每个 mask 的子集和？",
            "n=40 的 meet-in-the-middle 怎么做？",
        ],
    ),
    "几何": dict(
        signal="点、向量、线段、多边形、凸包、面积、方向判断。",
        transform="用叉积判方向/面积；极角排序；凸包用单调链；避免浮点，能用整数就整数。",
        walk_title="叉积：判断点在直线的哪一侧",
        walk_req="给 A,B,C 三点，判断 C 在有向直线 AB 的左侧/右侧/线上。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;
using ll = long long;

struct P { ll x, y; };
ll cross(P a, P b, P c) {
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    P a, b, c;
    cin >> a.x >> a.y >> b.x >> b.y >> c.x >> c.y;
    ll v = cross(a, b, c);
    cout << (v > 0 ? "LEFT" : v < 0 ? "RIGHT" : "ON") << "\n";
    return 0;
}''',
        walk_why="叉积的符号表示有向面积的方向；>0 在左侧，<0 在右侧，=0 共线。",
        warn=[
            "叉积用 int 溢出：坐标 1e9 时乘积 1e18。",
            "浮点比较用 eps，不要写 ==。",
            "凸包共线点要不要保留，按题面确认。",
        ],
        math_title="叉积与面积",
        math_body="cross(B-A,C-A) 的绝对值是以 A,B,C 为顶点的平行四边形面积；多边形面积用鞋带公式。",
        think=[
            "怎么判断两条线段相交？",
            "凸包单调链为什么要先排序再分别扫上/下凸壳？",
            "圆的交点/切线问题，什么时候必须用浮点？",
        ],
    ),
    "综合训练": dict(
        signal="四种题混在一起，先给每题贴标签：数据范围、操作类型、要求的是判定/最值/计数。",
        transform="先读数据范围估复杂度，再看操作能不能合并；最后选一个最像的模板，先写暴力对拍。",
        walk_title="综合检查表：从题面到算法",
        walk_req="给 n 个数，多次询问区间和。",
        walk_code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    vector<long long> pre(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        long long x; cin >> x;
        pre[i] = pre[i - 1] + x;
    }
    while (q--) {
        int l, r; cin >> l >> r;
        cout << pre[r] - pre[l - 1] << "\n";
    }
    return 0;
}''',
        walk_why="区间和用前缀和 O(1)；先判断“能不能预处理”，再考虑数据结构。",
        warn=[
            "一上来写数据结构，没看 n 是否允许 O(nq)。",
            "多测没清空前缀和/图/DP。",
            "输出格式和边界（l=1、r=n）。",
        ],
        math_title="复杂度先算再写",
        math_body="n≤5000 允许 O(n²)；n≤2e5 通常 O(n log n)；n≤1e18 只能 O(log n) 或数学。先算乘法，再决定算法。",
        think=[
            "这组四题分别最像哪个模板？",
            "哪一题的暴力可以拿来对拍？",
            "如果数据范围放大 10 倍，哪一步先失效？",
        ],
    ),
}


THINK_ANSWERS = {
    "贪心与交换论证": [
        "不成立。按右端点排序优化的是「最多选多少个互不重叠区间」；要最大化被覆盖的总长度，应该按左端点扫描并合并区间（或扫描线），因为一个长区间可能一次覆盖很多短区间。反例：[1,10] 与 [2,3]、[4,5]、[6,7]，右端点贪心会先拿三个短区间，总覆盖长度反而不如直接选 [1,10]。",
        "不能直接套「选最早结束」。选最多区间且任意点最多 k 层覆盖：按左端点排序，维护一个小根堆放当前已选区间的右端点；每加入一个区间，如果堆大小 > k，就弹出右端点最小的（它最占后面的空间），最后堆大小就是答案。",
        "先写目标函数：最多数量→右端点；合并/总覆盖→左端点；嵌套/包含→长度；带权/比值→交换论证后的关键字（如 a/b、增量）。不要背「区间题按右端点」，先问「我在优化什么」。",
    ],
    "数学与数论": [
        "埃氏筛 O(n log log n)，每个合数会被多个质数重复标记；线性筛 O(n)，每个合数只被最小质因子筛一次，同时可求积性函数。n = 10^7 两者都能过，线性筛常数更大但更稳。",
        "用欧几里得 gcd(a,b)=gcd(b,a%b)，O(log min(a,b))；不要枚举约数。要求逆元用扩展欧几里得；a,b 到 10^18 且要质因数分解时用 Pollard-Rho。",
        "费马小定理只适用于模数为质数且底数不被模数整除；非质数模用 exgcd（gcd(a,m)=1）、Lucas（模数为质数）、CRT 合并，或直接递推 Pascal。",
    ],
    "动态规划": [
        "正序时 dp[j-w] 已经是「本物品可以再选」的新值，所以允许重复；0/1 背包倒序保证 dp[j-w] 还是上一轮旧值，每件最多一次。",
        "dp[0]=0，其余 -INF；转移只从可达状态来；最后看 dp[W] 是否为 -INF。完全背包同样初始化，但容量正序。",
        "看转移区间：固定长度用前缀 max；滑动窗口用单调队列；任意区间用线段树/ST 表；有决策单调性用分治/斜率优化。先写朴素转移，再决定优化。",
    ],
    "数据结构": [
        "差分数组 d：区间加 [l,r] 变成 d[l]+=v、d[r+1]-=v；单点查就是 d 的前缀和。用 BIT 维护 d 可做到 O(log n)。",
        "区间加、区间和要维护两个 BIT：Σd 和 Σd·(i-1)，或线段树带 lazy；查询用 sum(r)-sum(l-1)。",
        "普通 DSU 不支持删除；离线倒序加边、时间线段树 + 可撤销 DSU、或 LCT。先看删除是否能转成「只加边」。",
    ],
    "二分与双指针": [
        "最大化最小值：check(x)=「能否让所有量 ≥ x」；最小化最大值：check(x)=「能否让所有量 ≤ x」。两者单调方向相反，二分边界和返回的 lo/hi 要对应。",
        "实数二分用固定 60~80 次迭代最稳，或 while(r-l>eps) 取 eps=1e-7；最后输出 l 或 r，按题目精度。",
        "双指针要求「移动一端后，另一端的最优位置不会回退」；全正数的滑动窗口满足，含负数时窗口和不再单调，双指针会漏解，改用前缀和 + map/线段树。",
    ],
    "图论与树": [
        "0/1 BFS 用 deque：边权 0 push_front，边权 1 push_back；每个点可能入队多次但总 O(V+E)，比 Dijkstra 的 log 快。",
        "把状态写成 (点, 层)：同一层内正常边，跨层边代表使用一次特殊操作；然后跑 Dijkstra/0-1 BFS。",
        "静态树上多次路径查询用 LCA + 前缀；要求每个点作为根/全树答案用换根 DP；路径可修改用树剖/LCT。",
    ],
    "构造与实现": [
        "先手算 n=1,2,3；很多构造在 n 很小时需要特判，n≥4 才有统一规律。写完先枚举小 n 验证。",
        "字典序最小要逐位贪心：每位尝试最小可行字符，并用一个 check 判断后缀能否补完；不能只保证「有一种构造」。",
        "写一个 validator：枚举小 n 的所有输入，检查输出是否满足题面全部约束；随机大 n 再查不变量/边界。",
    ],
    "排序与暴力": [
        "pre[i]=前 i 个里的最大子段和（可空/不可空按题意），suf[i]=后缀；枚举分界点 i 合并 pre[i]+suf[i+1]。",
        "若两段顺序可交换，跑两遍：一遍左段在前，一遍右段在前；或直接用「前/后缀最大子段和」同时覆盖两种顺序。",
        "n=1e5 时 O(n²) 必爆；用前缀/后缀、单调栈、双指针、线段树或排序后二分，把内层降为 O(log n)/O(1)。",
    ],
    "组合计数": [
        "模数非质数时阶乘可能没有逆元；用 exgcd（互质）、Lucas（模数为质数）、CRT 合并，或递推 C(n,m)=C(n-1,m)+C(n-1,m-1)。",
        "「至少一个」用补集：总数 − 一个都没有；「恰好 k 个」用「至少 k」−「至少 k+1」，或容斥。",
        "只需比较大小可用对数/长期望/大整数；需要精确值且超过 64 位用 Python/boost::multiprecision；不要中途取模后比大小。",
    ],
    "字符串": [
        "最小周期 p = n - pi[n-1]；若 n % p == 0 则 p 是循环节长度，否则最小周期是 n。",
        "Z[i]=LCP(s,s[i:])，适合匹配/前缀出现；pi 是 border，适合周期/前后缀；两者都 O(n)，按需要选。",
        "多项式哈希 + 双模/随机 base；比较子串 O(1)，冲突概率约 1/mod；不要用单 64 位自然溢出当唯一哈希。",
    ],
    "位运算": [
        "每个元素三种状态：不在 mask、在 mask 不在 sub、在 sub；总 3^n。枚举 sub=(sub-1)&mask 即可。",
        "SOS DP：f[mask]=Σ_{sub⊆mask} a[sub]；对每个 bit，若 mask 含该位则 f[mask]+=f[mask^bit]，O(n2^n)。",
        "n=40 拆成两半 20+20；枚举各自子集和，排序/哈希后对每个左半找右半的补，O(2^{n/2} log)。",
    ],
    "几何": [
        "先叉积判方向，再判 bounding box；跨立实验 cross(a,b,c)·cross(a,b,d) ≤ 0 且另一侧同理；共线/端点相交单独处理。",
        "按 (x,y) 排序，分别建下凸壳/上凸壳：叉积 ≤ 0 弹栈（共线按题意保留或删除），最后拼接。",
        "先算圆心距 d：d > r1+r2 相离，d < |r1-r2| 内含，d = r1+r2 或 |r1-r2| 相切；相交用余弦定理/叉积求交点；浮点比较用 eps。",
    ],
    "综合训练": [
        "先给每题贴标签：数据范围决定复杂度，操作决定结构，问法决定判定/最值/计数；再选最像的模板。",
        "先写 O(n²) 暴力对拍，再换优化；暴力是验证转化的基准，不要一上来写复杂结构。",
        "如果数据范围放大 10 倍，先看复杂度最高的一项；O(n²) 必换 O(n log n)，O(n log n) 检查常数/内存。",
    ],
}


def _derive(topic, band, idx):
    t = TOPICS[topic]
    if idx == 1:
        return D.DERIVE(
            "识别信号：%s" % topic,
            [D.P("这组 4 道题都在 <b>%s</b> 段。先别写代码：题面里出现什么信号，"
                 "会让你想到这一类方法？" % band)],
            [
                ("先看数据范围", [D.P("n 是 1e3、1e5 还是 1e18？它直接排除掉一半算法。")],
                 [D.P("复杂度是硬约束；先算 n 的上限，再谈优化。")]),
                ("再看对象与操作", [D.P(t["signal"])],
                 [D.P("把题面里的“对象”和“操作”各写一行；方法通常由这两行决定。")]),
                ("最后选工具", [D.P(t["transform"])],
                 [D.P("工具不是越多越好；能 O(n log n) 解决就不要上 O(n√n)。")]),
            ],
            [D.P("先认信号，再选工具；这一步错了，后面代码写得再对也是 0 分。")],
            cover="覆盖：数据范围 / 对象 / 操作 / 工具选择",
            think=[
                ("如果数据范围放大 10 倍，哪一步先失效？",
                 "<b>结论</b>：看复杂度里指数最高的一项。<b>理由</b>：n 变大 10 倍，O(n²) 变 100 倍，O(n log n) 只变约 11 倍。"),
            ])
    return D.DERIVE(
        "常见转化：把题面变成可算的东西",
        [D.P("同一道题换一种说法，往往就从“不会”变成“模板”。这一节练的是转化，不是背代码。")],
        [
            ("去掉无关信息", [D.P("只保留会影响答案的量：下标、大小关系、奇偶、余数、连通性。")],
             [D.P("题面里的故事、名字、颜色通常都可以丢掉。")]),
            ("找等价量", [D.P("把“要求”写成等式/不等式/判定：答案 = 前缀差、最大子段和、逆序对、最短路……")],
             [D.P(t["transform"])]),
            ("定复杂度，再写", [D.P("先写暴力，确认样例；再按数据范围换优化。")],
             [D.P("暴力不是浪费时间，它是对拍的基准。")]),
        ],
        [D.P("转化对了，代码通常只有二三十行；转化错了，写三百行也过不了。")],
        cover="覆盖：等价转化 / 暴力对拍 / 复杂度",
        think=[
            ("怎么用暴力验证你的转化？",
             "<b>结论</b>：随机造 n≤8 的小数据，分别跑暴力和新算法，对拍 1000 组。"),
        ])


def _walk(topic):
    t = TOPICS[topic]
    return D.WALK(
        t["walk_title"],
        [D.P(t["walk_req"]),
         D.P("先看模板；真正的题会把“区间/数组/图”换掉，骨架不变。")],
        [
            ("定状态/定顺序", [D.P("先把要维护的量写清楚，再决定枚举顺序。")],
             [D.P("顺序错了，后面的循环就会重复或漏算。")]),
            ("核心循环", [D.C(t["walk_code"])],
             [D.P(t["walk_why"])]),
            ("边界与复杂度", [D.P("跑 n=1、n=2、全相同、全不同四组小数据。")],
             [D.P("模板的复杂度是这一类题的底线；真题可能还要多一层优化。")]),
        ],
        [D.P("<b>题型特征</b>：%s" % t["signal"]),
         D.P("<b>复杂度</b>：模板是这一类题的起点；真题按数据范围再加 log/根号。"),
         D.L(["先写暴力对拍。", "边界：n=1、空输入、0 下标。", "多测清空。"])],
        cover="覆盖：%s / 模板 / 边界" % topic,
        tags=["模型：%s" % topic, "CF 模板", "坑：边界"],
        think=[
            ("模板能直接套到本组四题吗？",
             "<b>结论</b>：不一定；先看每题的对象/操作，模板只提供骨架。"),
        ])


def _math(topic):
    t = TOPICS[topic]
    return D.MATH(t["math_title"], [D.P(t["math_body"])])


def _think(topic, band):
    t = TOPICS.get(topic) or TOPICS["综合训练"]
    ans = THINK_ANSWERS.get(topic) or THINK_ANSWERS["综合训练"]
    out = []
    for i, q in enumerate(t["think"]):
        a = ans[i] if i < len(ans) else THINK_ANSWERS["综合训练"][i % 3]
        out.append((q, a))
    return out


def blocks(topic, band):
    t = TOPICS.get(topic) or TOPICS["综合训练"]
    return {
        "derives": [_derive(topic, band, 1), _derive(topic, band, 2)],
        "walk": _walk(topic),
        "warn": list(t["warn"]),
        "math": _math(topic),
        "think": _think(topic, band),
    }
