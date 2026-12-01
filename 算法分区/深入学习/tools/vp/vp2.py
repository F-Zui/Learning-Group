# -*- coding: utf-8 -*-
"""VP 2 · Codeforces Round 976 (Div. 2)"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *

VP = VP(
    contest_id=2020,
    title="VP 2 · Codeforces Round 976 (Div. 2)",
    url="https://codeforces.com/contest/2020",
    start="2024-09-29 22:35 (UTC+8)",
    duration="2 小时",
    level="CF800–2000",
    intro=("第二章的多知识点融合练到这里，来一场 Div.2 检验。C 是位运算构造，D 是「区间连边」的并查集加速，"
           "E 是期望 + 异或的线性性——三道题分别对应本章的三类转化。"),
    problems=[
        VP_PROB(
            letter="A", name="Find Minimum Operations", rating=800,
            link="https://codeforces.com/contest/2020/problem/A",
            statement=[
                P("给两个整数 <code>n</code>、<code>k</code>。一次操作可以把 <code>n</code> 减去 "
                  "<code>k</code> 的任意非负整数次幂（<code>n := n − k^x</code>，x≥0）。"
                  "求把 n 变成 0 的最少操作次数。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组一行 <code>n,k</code>。"
                  "<code>1≤n,k≤10^9</code>。"),
                P("<b>输出</b>：每组一行，最少操作次数。"),
            ],
            sample_in="6\n5 2\n3 5\n16 4\n100 3\n6492 10\n10 1",
            sample_out="2\n3\n1\n4\n21\n10",
        ),
        VP_PROB(
            letter="B", name="Brightness Begins", rating=1200,
            link="https://codeforces.com/contest/2020/problem/B",
            statement=[
                P("有 <code>n</code> 个灯泡，编号 1..n，初始全亮。对每个 <code>i=1..n</code>，"
                  "翻转所有编号是 i 的倍数的灯泡。最后还亮着的灯泡数量必须恰好是 <code>k</code>。"
                  "求最小的 <code>n</code>。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据，每组一个 <code>k</code>。"
                  "<code>1≤t≤10^4</code>，<code>1≤k≤10^18</code>。"),
                P("<b>输出</b>：每组一行，最小的 n。"),
            ],
            sample_in="3\n1\n3\n8",
            sample_out="2\n5\n11",
        ),
        VP_PROB(
            letter="C", name="Bitwise Balancing", rating=1400,
            link="https://codeforces.com/contest/2020/problem/C",
            statement=[
                P("给三个非负整数 <code>b,c,d</code>。找一个非负整数 <code>a∈[0,2^61]</code>，"
                  "满足 <code>(a | b) − (a &amp; c) = d</code>。"
                  "如果有多解，输出任意一个；无解输出 <code>-1</code>。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组一行 <code>b,c,d</code>。"
                  "<code>0≤b,c,d≤10^18</code>。"),
                P("<b>输出</b>：每组一行一个 <code>a</code>，或 <code>-1</code>。"),
            ],
            sample_in="3\n2 2 2\n4 2 6\n10 2 14",
            sample_out="0\n-1\n12",
        ),
        VP_PROB(
            letter="D", name="Connect the Dots", rating=1800,
            link="https://codeforces.com/contest/2020/problem/D",
            statement=[
                P("一条直线上有 <code>n</code> 个点，编号 1..n，初始没有边。"
                  "进行 <code>m</code> 次操作：每次给 <code>a_i, d_i, k_i</code>，"
                  "把点 <code>a_i, a_i+d_i, ..., a_i+k_i·d_i</code> 中任意两点之间都连一条边。"
                  "求所有操作完成后，这 n 个点形成多少个连通块。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n,m</code>；"
                  "接下来 m 行，每行 <code>a_i,d_i,k_i</code>。"
                  "<code>1≤n,m≤2×10^5</code>，<code>1≤d_i≤10</code>，"
                  "<code>1≤a_i≤a_i+k_i·d_i≤n</code>。所有 n 之和、m 之和均 ≤2×10^5。"),
                P("<b>输出</b>：每组一行，连通块数量。"),
            ],
            sample_in="3\n10 2\n1 2 4\n2 2 4\n100 1\n19 2 4\n100 3\n1 2 5\n7 2 6\n17 2 31",
            sample_out="2\n96\n61",
        ),
        VP_PROB(
            letter="E", name="Expected Power", rating=2000,
            link="https://codeforces.com/contest/2020/problem/E",
            statement=[
                P("给两个长度 <code>n</code> 的数组 <code>a</code> 和 <code>p</code>。"
                  "对每个 i，以概率 <code>p_i/10^4</code> 把 <code>a_i</code> 放进集合 S（各个元素独立）。"
                  "设 <code>f(S)</code> 是 S 中所有数的按位异或。求 <code>E[(f(S))²]</code> 模 <code>10^9+7</code>。"),
                P("<b>输入</b>：第一行 <code>t</code> 组数据。每组第一行 <code>n</code>，第二行 n 个 <code>a_i</code>，"
                  "第三行 n 个 <code>p_i</code>。<code>1≤n≤2×10^5</code>，<code>1≤a_i≤1023</code>，"
                  "<code>1≤p_i≤10^4</code>，所有 n 之和 ≤2×10^5。"),
                P("<b>输出</b>：每组一行，期望值模 1e9+7。"),
            ],
            sample_in=("4\n2\n1 2\n5000 5000\n2\n1 1\n1000 2000\n"
                       "6\n343 624 675 451 902 820\n6536 5326 7648 2165 9430 5428\n1\n1\n10000"),
            sample_out="500000007\n820000006\n280120536\n1",
        ),
    ],
    solutions=[
        VP_SOL(
            letter="C", name="Bitwise Balancing", rating=1400,
            idea=[
                P("把 <code>a</code> 的每一位单独看：第 i 位参与运算的只有 <code>a_i</code>、"
                  "<code>b_i</code>、<code>c_i</code>。令 <code>A_i = a_i | b_i</code>、"
                  "<code>B_i = a_i &amp; c_i</code>，那么第 i 位要做的是 <code>A_i − B_i − borrow_i</code>，"
                  "结果必须等于 <code>d_i</code>，并向高位产生新的 borrow。"),
                P("每个 <code>a_i</code> 只有 0/1 两种选择，borrow 也只有 0/1 两种状态。"
                  "于是可以从低位往高位做一个 2 状态的 DP：<code>dp[borrow]</code> 表示处理到当前位时，"
                  "是否可能带着这个 borrow。每位枚举 <code>a_i</code>，检查 "
                  "<code>(d_i − A_i + B_i + borrow)</code> 是否为偶数，并且得到的下一 borrow 是 0/1。"),
                P("因为 b、c、d 都 < 2^60，第 60 位之后全为 0；处理 0..60 位就够。"
                  "最后要求 borrow=0，再沿 DP 记录的选择回溯出 <code>a</code>。若 <code>a&gt;2^61</code> 或没有终态，输出 −1。"),
            ],
            diagram=DIAG("flow",
                         cap="每一位的决策：枚举 a_i 的 0/1，用 borrow 串起低位到高位",
                         items=[
                             "从 bit 0 开始，dp[0]=true，dp[1]=false",
                             {"c": "A = a_i | b_i;  B = a_i & c_i;", "t": "这一位的 OR / AND"},
                             {"q": "(d_i − A + B + borrow) 是偶数，且下一 borrow 合法？",
                              "yes": "标记下一状态可达，记下 a_i 与来源 borrow",
                              "no": "换另一个 a_i 再试"},
                             "处理完 bit 0..60 后，要求 dp[0]=true；回溯输出 a",
                         ]),
            code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        unsigned long long b, c, d;
        cin >> b >> c >> d;

        const int B = 61;                 // 处理 bit 0..60
        int dp[2] = {1, 0};
        int prevB[61][2], pick[61][2];
        memset(prevB, -1, sizeof(prevB));
        memset(pick, -1, sizeof(pick));

        for (int i = 0; i < B; ++i) {
            int nb[2] = {0, 0};
            int bi = (b >> i) & 1ULL;
            int ci = (c >> i) & 1ULL;
            int di = (d >> i) & 1ULL;

            for (int borrow = 0; borrow < 2; ++borrow) {
                if (!dp[borrow]) continue;
                for (int ai = 0; ai < 2; ++ai) {
                    int A = ai | bi;
                    int Bv = ai & ci;
                    int num = di - A + Bv + borrow;
                    if ((num & 1) != 0) continue;
                    int no = num / 2;
                    if (no < 0 || no > 1) continue;
                    if (!nb[no]) {
                        nb[no] = 1;
                        prevB[i][no] = borrow;
                        pick[i][no] = ai;
                    }
                }
            }
            dp[0] = nb[0];
            dp[1] = nb[1];
        }

        if (!dp[0]) {
            cout << -1 << "\n";
            continue;
        }

        unsigned long long a = 0;
        int borrow = 0;
        for (int i = B - 1; i >= 0; --i) {
            int ai = pick[i][borrow];
            if (ai) a |= (1ULL << i);
            borrow = prevB[i][borrow];
        }

        if (a > (1ULL << 61)) {
            cout << -1 << "\n";
        } else {
            cout << a << "\n";
        }
    }
    return 0;
}''',
            explain=[
                ("A = ai | bi; Bv = ai & ci", "第 i 位 OR 与 AND 的结果。"),
                ("num = di - A + Bv + borrow", "减法在这一位的等式：A−B−borrow+2·nextBorrow=di。"),
                ("if ((num & 1) != 0) continue", "num 必须偶数，下一 borrow 才是整数。"),
                ("prevB[i][no] = borrow", "记录 DP 来源，最后从高位往低位回溯出 a。"),
                ("a > (1ULL << 61)", "题目要求 a≤2^61。"),
            ],
            pitfalls=[
                "只从高位往低位贪心：borrow 的方向是从低位到高位，必须 DP/回溯。",
                "num 可能为负，用 `num & 1` 判断奇偶在补码下仍正确，但 `num/2` 要向零取整；这里 num∈[−2,2]，先判奇偶再除即可。",
                "处理位数不够：b,c,d 到 1e18，至少 60 位。",
                "忘记检查 a 的上界 2^61。",
            ],
        ),
        VP_SOL(
            letter="D", name="Connect the Dots", rating=1800,
            idea=[
                P("一次操作把等差数列上的所有点两两连边，等价于只把<b>相邻</b>的点连起来："
                  "相邻点连成一条链，链上任意两点自然连通。所以一次操作只需要做 k 次 union。"),
                P("但 m、n 都到 2×10^5，直接做 k 次会超时。关键条件：<b>d≤10</b>。"
                  "对于每个步长 d，一条边 <code>(x, x+d)</code> 最多只需要处理一次，"
                  "之后再遇到同样的边可以直接跳过。"),
                P("给每个 d 维护一个「下一个还没处理的起点」数组 <code>nxt[d][x]</code>："
                  "处理完 <code>(x,x+d)</code> 后，把 <code>nxt[d][x]</code> 指向 "
                  "<code>get(x+d)</code>；查询时沿指针跳到下一个未处理的同余位置。"
                  "这样所有 d 的所有边总共 O(10n) 次，每次并查集 O(α)。"),
                P("最后数并查集的根：初始 n 个连通块，每成功 union 一次就减一。"),
            ],
            diagram=DIAG("array",
                         cap="d=2 时，一次操作把 1,3,5,7,9 连成一条链；只需 union 相邻的 (1,3),(3,5),...",
                         cells=["1", "2", "3", "4", "5", "6", "7", "8", "9"],
                         idx=True, hl=[0, 2, 4, 6, 8],
                         marks={0: "起点", 8: "终点"},
                         note="链上任意两点都连通，不需要真的连 10 条边。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

struct DSU {
    vector<int> p, sz;
    DSU(int n) : p(n + 1), sz(n + 1, 1) {
        iota(p.begin(), p.end(), 0);
    }
    int find(int x) {
        while (p[x] != x) {
            p[x] = p[p[x]];
            x = p[x];
        }
        return x;
    }
    bool unite(int a, int b) {
        a = find(a); b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);
        p[b] = a; sz[a] += sz[b];
        return true;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n, m;
        cin >> n >> m;

        DSU dsu(n);
        int components = n;

        // nxt[d][x]：步长 d 下，从 x 开始下一个还没处理过的起点
        vector<vector<int>> nxt(11, vector<int>(n + 2));
        for (int d = 1; d <= 10; ++d)
            for (int i = 0; i <= n + 1; ++i) nxt[d][i] = i;

        function<int(int,int)> get = [&](int x, int d) -> int {
            if (x > n) return n + 1;
            if (nxt[d][x] == x) return x;
            return nxt[d][x] = get(nxt[d][x], d);
        };

        while (m--) {
            int a, d, k;
            cin >> a >> d >> k;
            int end = a + k * d;
            int x = get(a, d);
            while (x + d <= end) {
                if (dsu.unite(x, x + d)) --components;
                nxt[d][x] = get(x + d, d);   // 这条边已处理
                x = get(x, d);
            }
        }

        cout << components << "\n";
    }
    return 0;
}''',
            explain=[
                ("dsu.unite(x, x + d)", "一次操作只需连相邻点；链式连通等价于两两连边。"),
                ("nxt[d][x] = get(x + d, d)", "处理完 (x,x+d) 后，把 x 从「未处理起点」里删掉。"),
                ("get(a, d)", "跳过这个步长下已经处理过的起点，保证每条边只做一次。"),
                ("--components", "初始 n 个块，每次成功合并少一个。"),
            ],
            pitfalls=[
                "真的把等差数列两两连边：k=2×10^5 时会 TLE。",
                "nxt 只按全局下标跳，不按同余类跳：会走到不在这条等差数列上的点。",
                "get 递归深度：路径压缩后总深度很小，但可以用迭代更稳。",
                "多测重新构造 nxt。",
            ],
        ),
        VP_SOL(
            letter="E", name="Expected Power", rating=2000,
            idea=[
                P("直接对 1024 种异或值做 DP 也能过，但这里用期望的线性性更快。"
                  "把 <code>X = f(S)</code> 写成二进制："
                  "<code>X² = Σ_{u,v} 2^{u+v} · [X 的第 u 位和第 v 位都是 1]</code>。"
                  "取期望后，只需要求每个位对 <code>(u,v)</code> 同时为 1 的概率。"),
                P("对固定的一对位 <code>(u,v)</code>，每个 <code>a_i</code> 只会翻转这两个位的奇偶。"
                  "维护 4 个概率 <code>d[x][y]</code>：当前异或的第 u 位奇偶为 x、第 v 位奇偶为 y。"
                  "每个元素以 <code>p_i</code> 的概率被选入，选入时 <code>(x,y)</code> 异或上 "
                  "<code>(a_i 的第 u 位, 第 v 位)</code>；不选则不变。"),
                P("做完 n 个元素后，<code>d[1][1]</code> 就是这一对位同时为 1 的概率，"
                  "乘上 <code>2^{u+v}</code> 累加。位最多 10 个，位对只有 55 对，"
                  "每对 O(n)，总复杂度 O(55·n)，比 1024 的 DP 更稳。"),
                P("概率 <code>p_i/10^4</code> 在模 1e9+7 下用 <code>p_i · inv(10^4)</code> 表示；"
                  "注意每道题都要重新算 4 个状态。"),
            ],
            diagram=DIAG("matrix",
                         cap="位对 (u,v) 的 4 状态转移：选入时两个奇偶位一起翻转",
                         head_row=["(0,0)", "(0,1)", "(1,0)", "(1,1)"],
                         head_col=["不选", "选入"],
                         rows=[["保持", "保持", "保持", "保持"],
                               ["翻转两位", "翻转两位", "翻转两位", "翻转两位"]],
                         note="实际代码对每个状态分别乘 q（不选）或 p（选入），再异或到目标状态。"),
            code=r'''#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007LL;

long long modpow(long long a, long long e) {
    long long r = 1;
    while (e) {
        if (e & 1) r = r * a % MOD;
        a = a * a % MOD;
        e >>= 1;
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const long long INV10000 = modpow(10000, MOD - 2);
    const int B = 10;

    int T;
    cin >> T;
    while (T--) {
        int n;
        cin >> n;
        vector<int> a(n), p(n);
        for (int i = 0; i < n; ++i) cin >> a[i];
        for (int i = 0; i < n; ++i) cin >> p[i];

        long long ans = 0;
        for (int u = 0; u < B; ++u) {
            for (int v = u; v < B; ++v) {
                long long d[2][2] = {{1, 0}, {0, 0}};

                for (int i = 0; i < n; ++i) {
                    long long pi = p[i] * INV10000 % MOD;
                    long long qi = (1 - pi + MOD) % MOD;
                    int bu = (a[i] >> u) & 1;
                    int bv = (a[i] >> v) & 1;

                    long long nd[2][2] = {{0, 0}, {0, 0}};
                    for (int x = 0; x < 2; ++x) {
                        for (int y = 0; y < 2; ++y) {
                            nd[x][y] = (nd[x][y] + d[x][y] * qi) % MOD;
                            nd[x ^ bu][y ^ bv] =
                                (nd[x ^ bu][y ^ bv] + d[x][y] * pi) % MOD;
                        }
                    }
                    for (int x = 0; x < 2; ++x)
                        for (int y = 0; y < 2; ++y) d[x][y] = nd[x][y];
                }

                long long w = (1LL << (u + v)) % MOD;
                if (u != v) w = w * 2 % MOD;   // 无序对 (u,v) 与 (v,u) 都贡献
                ans = (ans + d[1][1] * w) % MOD;
            }
        }
        cout << ans << "\n";
    }
    return 0;
}''',
            explain=[
                ("X² = Σ 2^{u+v} · [两位都为 1]", "把平方拆成位对贡献，再用期望线性性。"),
                ("d[2][2] = {{1,0},{0,0}}", "初始异或为 0，两位奇偶都是 0。"),
                ("nd[x][y] += d[x][y] * qi", "不选这个元素：状态不变。"),
                ("nd[x^bu][y^bv] += d[x][y] * pi", "选入：两个奇偶位同时翻转。"),
                ("d[1][1] * (1LL << (u+v))", "这一对位同时为 1 的贡献。"),
            ],
            pitfalls=[
                "直接对 1024 个异或值做 DP 在 n=2e5 时可能卡常；位对 DP 更稳。",
                "u 和 v 都从 0 枚举到 9 导致重复计数；只枚举 u≤v。",
                "概率用整数 p_i 而不是 p_i/10^4。",
                "负数取模：qi=(1−pi+MOD)%MOD。",
            ],
        ),
    ],
    note="A/B 低于普及难度（800/1200），不提供题解；C/D/E 三题题解在页面下半部分。",
)
