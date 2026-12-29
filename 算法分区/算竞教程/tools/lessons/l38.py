# -*- coding: utf-8 -*-
"""第 38 节 · 后缀树与后缀平衡树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P("前面两节已经介绍了后缀数组（SA）与后缀自动机（SAM）。本节将后缀家族的最后两块拼图补齐：首先揭示<b>后缀树（Suffix Tree）</b>与反串 SAM 的 Parent 树之间的严格等价关系，用十几行 SAM 代码直接得到压缩后缀树并求解 LCP 与频次统计；接着引入支持在线动态增删字符的<b>后缀平衡树（Suffix Balanced Tree）</b>，用替罪羊树的实数标号实现 O(1) 比较任意两后缀，并给出与后缀仙人掌等结构的横向选型。"))
SEC.append(Q("反串 SAM 的 Parent 树就是原串的压缩后缀树；而后缀平衡树把全部后缀按字典序维护在重量平衡树中，用区间实数标号把两后缀比较压到 O(1)。"))

# ================================================================ 主题 1：后缀树（反串 SAM 构造）
SEC.append(INTRO(
    "后缀树（Suffix Tree）：反串 SAM 的 Parent 树视角",
    what=[P("把字符串 S 的所有非空后缀插入一棵 Trie，再把所有只有一个儿子的链缩成带子串标签的压缩边，得到的就是<b>后缀树（Suffix Tree）</b>。虽然经典的 Ukkonen 算法可以在线 O(n) 直接建树，但在竞赛中几乎总是利用一条等价定理：<b>将 S 翻转得到 S^R 并构造后缀自动机（SAM），该 SAM 的 Parent 树就是原串 S 的后缀树</b>（节点对应后缀树的内部节点与叶节点，边权为 <code>len[u] - len[link[u]]</code>）。")],
    can=[L(["任意两后缀 S[i..n] 与 S[j..n] 的最长公共前缀 <code>LCP(i, j)</code>，恰好等于它们在后缀树上对应节点的 <b>LCA 的 <code>len</code> 值</b>；",
            "节点 u 子树内包含的后缀叶节点个数 <code>sz[u]</code>，等于压缩边 <code>(link[u], u]</code> 上所有子串（长度在 <code>(len[link[u]], len[u]]</code> 内）在原串中的精确出现次数；",
            "构造时间 O(n)，空间 O(n · |Σ|)，总节点数 ≤ 2n - 1，避免编写冗长的 Ukkonen 指针分类。"])],
    frame=[C(r'''// 反串插入 SAM：i 从 n 到 1 倒序 extend，Parent 树即为原串后缀树
for (int i = n; i >= 1; --i) {
    extend(s[i] - 'a');
    pos[i] = last;   // 原串后缀 S[i..n] 对应的后缀树节点
    sz[last] = 1;    // 标记为原串的一个真实后缀
}
// 桶排按 len 降序自底向上汇总（无需显式建边即可树形 DP）
for (int i = 1; i <= tot; ++i) cnt[len[i]]++;
for (int i = 1; i <= n; ++i) cnt[i] += cnt[i - 1];
for (int i = tot; i >= 1; --i) ord[cnt[len[i]]--] = i;''', "反串 SAM 构建后缀树核心骨架"),
           T(["后缀树概念", "反串 SAM 中的对应量"], [
               ["后缀树的节点 u", "反串 SAM 的状态节点 u（共 ≤ 2n - 1 个）"],
               ["根到 u 的路径串", "原串中对应等价类的最长子串（反串中该状态的串翻转）"],
               ["压缩边 <code>(fa, u)</code> 的长度", "<code>len[u] - len[link[u]]</code>，边上字符可通过任一端位置 O(1) 定位"],
               ["两个后缀的 LCP", "两个后缀节点在 Parent 树上的 <code>len[LCA(pos[i], pos[j])]</code>"],
           ]),
           DIAG("mtree", cap="原串 \"ababa\" 的压缩后缀树（边标原串子串，节点标 len 与后缀起点集合）",
                root={"t": "根 len=0", "kids": [
                    {"t": "u1: len=1", "e": "\"a\"", "cells": ["a", "sz=3"], "kids": [
                        {"t": "后缀 5", "e": "$", "cells": ["\"a\""]},
                        {"t": "u2: len=3", "e": "\"ba\"", "cells": ["aba", "sz=2"], "kids": [
                            {"t": "后缀 3", "e": "$", "cells": ["\"aba\""]},
                            {"t": "后缀 1", "e": "\"ba\"", "cells": ["\"ababa\""]},
                        ]},
                    ]},
                    {"t": "u3: len=2", "e": "\"ba\"", "cells": ["ba", "sz=2"], "kids": [
                        {"t": "后缀 4", "e": "$", "cells": ["\"ba\""]},
                        {"t": "后缀 2", "e": "\"ba\"", "cells": ["\"baba\""]},
                    ]},
                ]},
                note="后缀 1 (\"ababa\") 与后缀 3 (\"aba\") 的 LCA 为 u2，len[u2] = 3，恰好等于 LCP(\"ababa\", \"aba\")")],
    cover="覆盖：后缀树等价定理 / 对应关系 / 骨架代码",
    think=[
        ("为什么一定要对「反串 S^R」建 SAM 才能得到后缀树，而不是直接对正串 S 建 SAM？",
         "结论：正串 SAM 的 Parent 树维护的是「相同后缀（右端点等价类）」，对应的是原串的<b>前缀树</b>；反串 SAM 的 Parent 树维护的是反串的公共后缀，翻转回来恰好是原串的<b>公共前缀</b>，即后缀树。理由：若题目需要按字典序遍历原串后缀或求两后缀的 LCP，必须把公共前缀压缩到根路径上。常见错路：只求子串出现次数时正反串等价，但一旦要按原串后缀求 LCA = LCP 或补全压缩边首字符，用正串 SAM 会算成 LCS（最长公共后缀）而 WA。"),
    ],
))

SEC.append(DERIVE(
    "等价定理证明：为什么反串 SAM 的 Parent 树就是原串的压缩后缀树",
    [P("问题：SAM 的 Parent 树本来是按 <code>endpos</code> 等价类包含关系连出的树，为什么翻转字符串后它正好和把全部后缀压成压缩 Trie 得到的后缀树同构？")],
    [("① 等价类翻转：<code>endpos</code> 集合变成 <code>startpos</code> 集合",
      [P("原串 S 的子串 T 翻转后是反串 S^R 的子串 T^R。T^R 在 S^R 中的所有结束位置，一一对应于 T 在原串 S 中的所有起始位置（即包含 T 作为前缀的后缀集合）。Parent 树中 u 是 v 的祖先，当且仅当 T_u^R 是 T_v^R 的后缀，等价于 <b>T_u 是 T_v 的前缀</b>。")],
      [P("验证：在 <code>\"ababa\"</code> 中，前缀 <code>\"a\"</code> 出现在后缀 {1, 3, 5}，前缀 <code>\"aba\"</code> 出现在后缀 {1, 3} ⊂ {1, 3, 5}，于是 <code>\"a\"</code> 恰好是 <code>\"aba\"</code> 在后缀树上的祖先。")]),
     ("② 压缩边一一对应与 O(n) 空间",
      [P("在后缀 Trie 中，凡是只出现于相同后缀集合（没有分叉、也不是某个后缀终点）的连续单链节点，在反串 SAM 中拥有完全相同的 <code>endpos</code>，因此自动合并为同一个状态 u，覆盖的长度区间正好是 <code>(len[link[u]], len[u]]</code>，边上的第一个字符就是 <code>S[pos[u] + len[link[u]]]</code>。")],
      [P("验证：任意内部节点至少有 2 个子节点（或自身是一个后缀终点），叶节点不超过 n 个，所以后缀树节点总数严格 ≤ 2n - 1，边数 ≤ 2n - 2。")])],
    [P("结论：反串建 SAM + 取 Parent 树即得 O(n) 压缩后缀树；任意两条后缀的 LCP 等于其 LCA 的 <code>len</code>，每条压缩边代表一段连续长度的子串区间。")],
    cover="覆盖：Parent 树与后缀树同构证明",
    think=[
        ("如果需要在后缀树上按原串字典序 DFS 所有后缀，反串 SAM 建完后如何给 Parent 树的每条边确定首字符？",
         "结论：记录每个节点任意一个后缀起点 <code>fir[u]</code>（叶子节点为自身起点 i，内部节点从任意儿子继承），则边 <code>link[u] → u</code> 的首字符就是 <code>S[fir[u] + len[link[u]]]</code>。理由：从根到 <code>link[u]</code> 的路径已经匹配了长度为 <code>len[link[u]]</code> 的前缀，进入子节点 u 后的第一个分叉字符必位于下标 <code>fir[u] + len[link[u]]</code>。常见错路：错用 <code>len[u]</code> 当偏移量，取到的其实是边末尾的字符而非边首字符。"),
    ],
))

SEC.append(WALK(
    "后缀树落地：统计恰好出现 k 次的子串中最常见的长度",
    [P('例题 · [TJOI2019] 甲苯先生和大中锋的字符串 · <a href="https://www.luogu.com.cn/problem/P5341" target="_blank" rel="noopener">洛谷 P5341</a> <span class="badge diff">省选-</span> —— T 组数据（∑|S| ≤ 10⁵），给小写串 S 与正整数 k，在所有<b>恰好出现 k 次</b>的子串中，按长度分类求子串个数最多的长度（并列取最大，无解输出 -1）。')],
    [("① 后缀树汇总频次 + 边长区间差分",
      [C(r'''// 桶排倒序累加子树后缀数，得到每条压缩边对应子串的出现次数
for (int i = tot; i >= 2; --i) {
    int u = ord[i];
    sz[link[u]] += sz[u];
    if (sz[u] == k) {
        diff[len[link[u]] + 1]++;
        diff[len[u] + 1]--;
    }
}''', "后缀树边区间差分统计")],
      [P("节点 u 对应的压缩边包含长度为 <code>len[link[u]] + 1</code> 到 <code>len[u]</code> 的各 1 个本质不同子串，且它们出现次数全为 <code>sz[u]</code>；用差分数组 O(1) 给这段长度区间全部 +1。")]),
     ("② 完整程序（含多组数据精确清空）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;

int ch[MAXN][26], link[MAXN], len[MAXN], sz[MAXN];
int cnt[MAXN], ord[MAXN], diff[MAXN];
int tot, last;

int new_node(int l) {
    ++tot;
    len[tot] = l; link[tot] = 0; sz[tot] = 0;
    memset(ch[tot], 0, sizeof(ch[tot]));
    return tot;
}

void extend(int c) {
    int cur = new_node(len[last] + 1);
    sz[cur] = 1;
    int p = last;
    while (p && !ch[p][c]) { ch[p][c] = cur; p = link[p]; }
    if (!p) {
        link[cur] = 1;
    } else {
        int q = ch[p][c];
        if (len[p] + 1 == len[q]) {
            link[cur] = q;
        } else {
            int cl = new_node(len[p] + 1);
            memcpy(ch[cl], ch[q], sizeof(ch[q]));
            link[cl] = link[q];
            while (p && ch[p][c] == q) { ch[p][c] = cl; p = link[p]; }
            link[q] = link[cur] = cl;
        }
    }
    last = cur;
}

void solve() {
    string s;
    int k;
    cin >> s >> k;
    int n = (int)s.size();
    tot = 0;
    last = new_node(0);
    for (int i = n - 1; i >= 0; --i) extend(s[i] - 'a'); // 反串建 SAM 得后缀树

    for (int i = 0; i <= n; ++i) cnt[i] = 0;
    for (int i = 1; i <= tot; ++i) cnt[len[i]]++;
    for (int i = 1; i <= n; ++i) cnt[i] += cnt[i - 1];
    for (int i = tot; i >= 1; --i) ord[cnt[len[i]]--] = i;

    for (int i = 0; i <= n + 1; ++i) diff[i] = 0;
    for (int i = tot; i >= 2; --i) {
        int u = ord[i];
        sz[link[u]] += sz[u];
        if (sz[u] == k) {
            diff[len[link[u]] + 1]++;
            diff[len[u] + 1]--;
        }
    }
    int best = 0, ans = -1, cur = 0;
    for (int L = 1; L <= n; ++L) {
        cur += diff[L];
        if (cur > 0 && cur >= best) { best = cur; ans = L; }
    }
    cout << ans << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) solve();
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P5341）")],
      [P("单组时间 O(n)，节点数组开 <code>2n</code>；多组数据通过 <code>new_node</code> 按需清空新节点，避免整数组 <code>memset</code> 导致 TLE。")])],
    [P("竞赛用法：凡是按子串出现次数筛选并统计长度分布、LCP 之和或压缩树 DP，均可用反串 SAM 建后缀树 + 桶排逆拓扑汇总，时间 O(n)。")],
    cover="覆盖：洛谷 P5341 / 后缀树区间贡献",
    tags=["模型：后缀树(反串SAM)", "O(n)", "坑：数组开2n与按需清空"],
))

# ================================================================ 主题 2：后缀平衡树与后缀仙人掌对比
SEC.append(INTRO(
    "后缀平衡树（Suffix Balanced Tree）与后缀仙人掌对比",
    what=[P("当字符串需要<b>在线动态在前端插入/删除字符</b>并随时查询子串排名或出现次数时，静态的 SA 与难以删点的 SAM 都不再适用。<b>后缀平衡树</b>把当前串的全部后缀按字典序存入一棵<b>重量平衡树（常用替罪羊树）</b>：给根节点分配实数区间 <code>(0, 1)</code>，若节点 u 的区间为 <code>(L, R)</code>，则其标号 <code>tag[u] = (L + R) / 2</code>，左子树分得 <code>(L, mid)</code>，右子树分得 <code>(mid, R)</code>。这样比较两个后缀字典序时，只比首字符 + 后一位的 <code>tag</code>，严格 O(1)！")],
    can=[L(["支持前端插入/删除字符（等价于原串后端增删字符的翻转视图），单次均摊 O(log n)；",
            "在线查询模式串 T 在当前串中的出现次数：O(|T| log n) 在平衡树上二分求 <code>count_less(T^R + '[') - count_less(T^R)</code>；",
            "补充视野——<b>后缀仙人掌（Suffix Cactus）</b>是结合了后缀树与后缀数组的线性空间压缩结构，竞赛中极少手写，动态维护后缀序首选后缀平衡树，静态问题首选 SA / SAM / 后缀树。"])],
    frame=[C(r'''// 节点 u 代表以 s[u] 开头的翻转后缀 s[u] s[u-1] ... s[1]
bool cmp_suf(int u, int v) {
    if (s[u] != s[v]) return s[u] < s[v];
    return tag[u - 1] < tag[v - 1];   // 其余部分早已在树中，O(1) 比较！
}''', "后缀平衡树 O(1) 后缀比较核心"),
           DIAG("btree", cap="后缀平衡树（替罪羊树）区间实数标号示例：串 \"ABAB\" 翻转前缀集合",
                root={"t": "3:\"ABA\" (0.5)", "cells": ["0.0", "1.0"], "kids": [
                    {"t": "1:\"A\" (0.25)", "e": "L", "cells": ["0.0", "0.5"]},
                    {"t": "2:\"BA\" (0.75)", "e": "R", "cells": ["0.5", "1.0"], "kids": [
                        {"t": "4:\"BABA\" (0.875)", "e": "R", "cells": ["0.75", "1.0"]},
                    ]},
                ]},
                note="中序遍历依次为 \"A\"(0.25) < \"ABA\"(0.5) < \"BA\"(0.75) < \"BABA\"(0.875)；比较新后缀只需比首字符与上一位的 tag"),
           T(["数据结构", "核心优势", "典型复杂度与定位"], [
               ["后缀树（反串 SAM）", "天然压缩边 + LCA 即 LCP", "静态 O(n)，树形 DP / 子串统计首选"],
               ["后缀平衡树（替罪羊树）", "支持在线前端增删字符 + 维护后缀序", "动态 O(log n) 增删、O(|T| log n) 查询"],
               ["后缀仙人掌（Suffix Cactus）", "融合后缀树与 SA，常数空间更紧", "理论结构，竞赛中以 SA / SAM 替代为主"],
           ])],
    cover="覆盖：后缀平衡树 / 实数标号 / 后缀仙人掌对比",
    think=[
        ("为什么后缀平衡树必须用替罪羊树（重量平衡树）而不能直接用 Splay 或 Treap 旋转维护 <code>tag</code>？",
         "结论：因为旋转会改变子树结构，导致被旋转子树内所有节点的实数区间 <code>(L, R)</code> 与 <code>tag</code> 失效，而 Splay 单次旋转的子树规模可能高达 O(n)。理由：替罪羊树只在子树严重失衡（<code>max(sz[ls], sz[rs]) &gt; α · sz[u]</code>）时整棵拍平重构，均摊重构代价为 O(log n)，因此整棵子树重新分配 <code>tag</code> 的总开销均摊仍为 O(log n)。常见错路：试图在 Treap 旋转后只改旋转轴的 <code>tag</code>，破坏了子节点 <code>tag</code> 落在父区间内的不变量。"),
    ],
))

SEC.append(DERIVE(
    "后缀平衡树的两个核心保障：精度安全性与查询差分公式",
    [P("问题：不断把区间 <code>(L, R)</code> 对半折分，<code>double</code> 精度会不会不够导致两个不同节点的 <code>tag</code> 相等？查询模式串 T 的出现次数时如何避免逐位二分？")],
    [("① 平衡因子 α = 0.75 时的最大树高与精度估算",
      [P("替罪羊树保证任意子树的儿子规模不超过 α 倍父树规模，故树高严格不超过 <code>log_{1/α}(n)</code>。取 α = 0.75、n = 8×10⁵ 时，最大树高约为 <code>log_{4/3}(8×10⁵) ≈ 47.3</code>；而 IEEE-754 双精度浮点 <code>double</code> 拥有 52 位有效尾数（<code>long double</code> 在 x86-64 下更达 64 位），区间每次折半 1 位，48 层内绝不会出现相邻 <code>tag</code> 碰撞。")],
      [P("验证：若把 α 调大到 0.9，最大树高会飙升至 <code>log_{10/9}(8×10⁵) ≈ 129 &gt; 64</code>，立刻发生精度撞车；因此 α 必须稳妥取 <code>0.72 ~ 0.75</code>。")]),
     ("② 在线子串计数：<code>count_less(T^R + '[') - count_less(T^R)</code>",
      [P("若原串 S 在末尾追加/删除字符，等价于把翻转串 S^R 在<b>前端</b>插入/删除字符：原串的连续子串 T，正好是翻转串 S^R 某个后缀的前缀 T^R。在平衡树中统计严格小于字符串 P 的后缀个数 <code>count_less(P)</code>：所有以 T^R 为前缀的后缀必然满足 <code>T^R ≤ R(u) &lt; T^R + '['</code>（<code>'[' = 'Z' + 1</code>，严格大于所有大写字母），于是两者作差即得精确出现次数。")],
      [P("验证：对 S = <code>\"ABAB\"</code> 查 T = <code>\"AB\"</code>（T^R = <code>\"BA\"</code>），小于 <code>\"BA\"</code> 的有 <code>\"A\",\"ABA\"</code>（2 个），小于 <code>\"BA[\"</code> 的有全部 4 个，差值 4 - 2 = 2。")])],
    [P("结论：取 α = 0.75 与 <code>double</code>/<code>long double</code> 标号可保证 10⁶ 级数据零精度碰撞；单次动态增删均摊 O(log n)，模式串计数 O(|T| log n)。")],
    cover="覆盖：精度树高上界 / 差分查询公式",
))

SEC.append(WALK(
    "用法 · 后缀平衡树落地：在线末尾增删字符与子串出现次数查询",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P6164" target="_blank" rel="noopener">洛谷 P6164 【模板】后缀平衡树</a> <span class="badge diff">省选</span> —— 初始给大写字母串（总增删长度 ≤ 8×10⁵），在线支持 <code>ADD str</code>（末尾追加）、<code>DEL k</code>（末尾删 k 个字符）、<code>QUERY str</code>（查出现次数，询问总长 ≤ 3×10⁶），输入串需按 <code>mask</code> 解密，每次查询后 <code>mask ^= ans</code>。')],
    [("① 替罪羊树插入、拍平重构与 BST 删除",
      [C(r'''void insert(int &u, int x, double l, double r) {
    if (!u) { u = x; ls[u] = rs[u] = 0; sz[u] = 1; tag[u] = (l + r) * 0.5; return; }
    double mid = (l + r) * 0.5;
    if (cmp_suf(x, u)) insert(ls[u], x, l, mid);
    else insert(rs[u], x, mid, r);
    push_up(u);
    if (max(sz[ls[u]], sz[rs[u]]) > sz[u] * ALPHA) { bad = &u; badL = l; badR = r; }
}

void erase(int &u, int x) { // 只删除最新后缀 x，绝不被其他节点的 x-1 依赖
    if (u == x) {
        if (!ls[u] || !rs[u]) { u = ls[u] | rs[u]; return; }
        int p = ls[u], fa = u;
        while (rs[p]) { fa = p; p = rs[p]; }
        if (fa != u) { rs[fa] = ls[p]; ls[p] = ls[u]; }
        rs[p] = rs[u];
        // 重新更新从 ls[p] 到 fa 路径的 sz（或递归摘除左子树最大值）
        u = p;
        return;
    }
    if (cmp_suf(x, u)) erase(ls[u], x);
    else erase(rs[u], x);
    push_up(u);
}''', "核心插入重构标记与删除思路"),
       DIAG("flow", cap="后缀平衡树 ADD / DEL / QUERY 主循环执行流程", items=[
           "读入操作类型（ADD / DEL / QUERY）并按 mask 解密字符串",
           {"q": "是 ADD 或 DEL？", "yes": "逐字符在 cur_len 端插入或删除节点", "no": "翻转查询串得 rt"},
           {"c": "if (bad) rebuild(*bad, badL, badR);", "t": "插入回溯后若最顶层失衡节点非空，中序拍平重建并重赋 tag"},
           {"c": "ans = count_less(rt + '[') - count_less(rt);", "t": "QUERY 在平衡树上二分比较，更新 mask ^= ans 并输出"},
       ])],
      [P("注意记录最靠近根的失衡指针 <code>bad</code>，插入返回到顶层后只重构一次；删除节点时使用递归摘取左子树最右节点可自动正确回溯维护整条路径的 <code>sz</code>。")]),
     ("② 完整程序（含强制在线解密与严谨递归删点）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 800005;
const double ALPHA = 0.75;

int ls[MAXN], rs[MAXN], sz[MAXN], buf[MAXN];
double tag[MAXN];
char s[MAXN];
int root = 0, cur_len = 0, bcnt = 0;
int *bad = nullptr;
double badL = 0, badR = 1;

inline void push_up(int u) { sz[u] = sz[ls[u]] + sz[rs[u]] + 1; }

inline bool cmp_suf(int u, int v) {
    if (s[u] != s[v]) return s[u] < s[v];
    return tag[u - 1] < tag[v - 1];
}

void flatten(int u) {
    if (!u) return;
    flatten(ls[u]);
    buf[++bcnt] = u;
    flatten(rs[u]);
}

int build(int L, int R, double vl, double vr) {
    if (L > R) return 0;
    int mid = (L + R) >> 1;
    int u = buf[mid];
    double vm = (vl + vr) * 0.5;
    tag[u] = vm;
    ls[u] = build(L, mid - 1, vl, vm);
    rs[u] = build(mid + 1, R, vm, vr);
    push_up(u);
    return u;
}

void rebuild(int &u, double vl, double vr) {
    bcnt = 0;
    flatten(u);
    u = build(1, bcnt, vl, vr);
}

void insert(int &u, int x, double vl, double vr) {
    if (!u) {
        u = x; ls[u] = rs[u] = 0; sz[u] = 1;
        tag[u] = (vl + vr) * 0.5;
        return;
    }
    double vm = (vl + vr) * 0.5;
    if (cmp_suf(x, u)) insert(ls[u], x, vl, vm);
    else insert(rs[u], x, vm, vr);
    push_up(u);
    if (max(sz[ls[u]], sz[rs[u]]) > sz[u] * ALPHA) {
        bad = &u; badL = vl; badR = vr;
    }
}

int pop_max(int &u) {
    if (!rs[u]) {
        int res = u;
        u = ls[u];
        return res;
    }
    int res = pop_max(rs[u]);
    push_up(u);
    return res;
}

void erase(int &u, int x) {
    if (u == x) {
        if (!ls[u] || !rs[u]) { u = ls[u] | rs[u]; return; }
        int p = pop_max(ls[u]);
        ls[p] = ls[u]; rs[p] = rs[u];
        push_up(p);
        u = p;
        return;
    }
    if (cmp_suf(x, u)) erase(ls[u], x);
    else erase(rs[u], x);
    push_up(u);
}

// 判定翻转后缀 R(u) = s[u]s[u-1]...s[1] 是否严格小于字符串 pat
bool less_than_pat(int u, const string &pat) {
    int m = (int)pat.size();
    for (int i = 0; i < m; ++i) {
        if (u - i <= 0) return true; // R(u) 是 pat 的真前缀
        if (s[u - i] != pat[i]) return s[u - i] < pat[i];
    }
    return false; // R(u) >= pat
}

int count_less(const string &pat) {
    int u = root, res = 0;
    while (u) {
        if (less_than_pat(u, pat)) {
            res += sz[ls[u]] + 1;
            u = rs[u];
        } else {
            u = ls[u];
        }
    }
    return res;
}

void decode(string &str, int mask) {
    int n = (int)str.size();
    for (int i = 0; i < n; ++i) {
        mask = (int)((1LL * mask * 131 + i) % n);
        swap(str[i], str[mask]);
    }
}

void add_str(const string &str) {
    for (char ch : str) {
        s[++cur_len] = ch;
        bad = nullptr;
        insert(root, cur_len, 0.0, 1.0);
        if (bad) rebuild(*bad, badL, badR);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int q;
    string init_s;
    if (!(cin >> q >> init_s)) return 0;
    tag[0] = 0.0;
    add_str(init_s);
    int mask = 0;
    while (q--) {
        string op;
        cin >> op;
        if (op == "ADD") {
            string str; cin >> str;
            decode(str, mask);
            add_str(str);
        } else if (op == "DEL") {
            int k; cin >> k;
            while (k-- > 0) {
                erase(root, cur_len);
                cur_len--;
            }
        } else {
            string str; cin >> str;
            decode(str, mask);
            reverse(str.begin(), str.end());
            int ans = count_less(str + '[') - count_less(str);
            cout << ans << '\n';
            mask ^= ans;
        }
    }
    return 0;
}''', "完整可编译代码（C++17 · 洛谷 P6164）")],
      [P("用 <code>pop_max(ls[u])</code> 递归摘除前驱节点，既不破坏任何节点的 <code>tag</code> 相对大小，又保证整条路径的 <code>sz</code> 精确维护。注意 <code>decode</code> 中 <code>mask * 131</code> 用 <code>1LL</code> 防整数溢出。")])],
    [P("竞赛用法：题目要求强制在线在字符串一端增删字符，并支持查模式串出现次数、查某后缀排名或第 k 小后缀时，使用后缀平衡树，增删均摊 O(log n)，查询 O(|T| log n)。")],
    cover="覆盖：后缀平衡树 / 洛谷 P6164",
    tags=["模型：后缀平衡树", "O((n+|T|) log n)", "坑：翻转查询串与α取值"],
    think=[
        ("如果在 P6164 中，每次 <code>ADD</code> 后没有清空 <code>bad = nullptr</code>，或者重构了最底层的失衡节点而非最顶层的失衡节点，会产生什么问题？",
         "结论：不清空 <code>bad</code> 会反复重构同一棵无关子树导致 TLE；只重构最底层失衡节点会导致上层祖先继续失衡、树高超限从而引发 <code>double</code> 精度碰撞（WA）或退化超时。理由：回溯过程从深到浅执行，后写入的 <code>bad = &amp;u</code> 天然覆盖为最靠近根的失衡祖先，一次拍平就能同时修复其下方全部失衡子树。常见错路：在 <code>insert</code> 里当场直接 <code>rebuild</code> 而不等回溯结束。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（正反串混淆）：</b>求原串两后缀的 LCP 必须对<b>反串</b>建 SAM 得后缀树；用正串建 SAM 算出的 LCA 是最长公共后缀而非最长公共前缀。",
    "<b>错 2（后缀平衡树查询忘翻转）：</b>P6164 的 <code>ADD</code> 是在原串末尾追加，对应翻转串的前端插入；因此 <code>QUERY</code> 必须把查询串 <code>reverse</code> 后再做 <code>count_less</code> 差分。",
    "<b>错 3（替罪羊树 α 过大或 <code>tag[0]</code> 未置 0）：</b>α 超过 0.8 会让树高突破 52 层导致 <code>double</code> 标号撞车；<code>tag[0]</code> 必须设为 0（小于区间 <code>(0, 1)</code> 内所有有效 <code>tag</code>），保证空后缀严格最小。",
    "<b>错 4（SAM 空间未翻倍）：</b>长度为 n 的字符串其 SAM / 后缀树最多有 <code>2n - 1</code> 个节点，数组大小必须至少开到 <code>2n + 5</code>。",
]))

SEC.append(REPRO(
    "分别手写「反串 SAM 建后缀树」与「替罪羊树版后缀平衡树」核心代码；在串 <code>\"banana\"</code> 上打印后缀平衡树的中序遍历，确认与暴力排序全部后缀的结果逐一吻合。",
    "对后缀平衡树随机生成 5000 次 <code>ADD</code> / <code>DEL</code> / <code>QUERY</code> 混合操作，与暴力 <code>std::string</code> 查找对拍，验证无删除遗漏或 <code>sz</code> 错算。",
))

M = MATH("数学补给：后缀树节点上界与替罪羊树高精度保障", [
    P("<b>后缀树规模上界</b>：后缀树中每个非后缀终点的内部节点至少有 2 个子节点，而后缀终点至多 n 个。设叶节点数为 L ≤ n，分支点（度 ≥ 2）数为 I，由树边数公式可得 I ≤ L - 1 ≤ n - 1，因此总节点数 ≤ 2n - 1。"),
    P("<b>替罪羊树均摊重构与精度上界</b>：当平衡因子取 α = 3/4 时，每次规模为 s 的子树发生重构，说明自上次重构以来至少经过了 (α - 1/2)s = s/4 次插入，把 O(s) 重构代价均摊到这些插入上为 O(1)/层，乘以树高 log_{4/3}(n) 得均摊 O(log n)。n = 8×10⁵ 时 log_{4/3}(n) ≈ 47.3 &lt; 52，确保 <code>double</code> 在 <code>(0, 1)</code> 上每次折半不丢精。"),
])

CHECK = [
    "能说清反串 SAM 的 Parent 树与原串压缩后缀树的严格对应关系（节点、边长、LCP 与频次）。",
    "能不查资料写出后缀树桶排汇总与树形 DP（求两两 LCP 和或频次区间贡献）。",
    "能讲明后缀平衡树为何能 O(1) 比较两个后缀、为何必须搭配重量平衡树而非旋转平衡树。",
]

CH1 = CH(
    "[AHOI2013] 差异", "P4248", "省选-", "https://www.luogu.com.cn/problem/P4248",
    [P("给定长为 n（n ≤ 5×10⁵）的小写字母串 S，记 T_i 为从第 i 位开始的后缀，求所有无序后缀对 <code>(i, j)</code>（1 ≤ i &lt; j ≤ n）的 <code>|T_i| + |T_j| - 2 · LCP(T_i, T_j)</code> 之和。")],
    sample="输入：\ncacao\n\n输出：\n54",
    hint=["前半部分 ∑(|T_i| + |T_j|) 与字符串内容无关，直接化简为 <code>(n - 1) · n · (n + 1) / 2</code>。",
          "后半部分 ∑LCP(T_i, T_j) 直接在后缀树（反串 SAM 的 Parent 树）上做树形 DP：每对后缀在它们的 LCA 处统计贡献 <code>len[lca]</code>。"],
    idea=["由于每个后缀 T_i 会和其他 n - 1 个后缀配对一次，故 ∑_{i&lt;j}(|T_i| + |T_j|) = (n - 1) ∑_{i=1}^n i = (n - 1) n (n + 1) / 2。",
          "对反串建 SAM 得到原串后缀树，初值把所有真实后缀节点置 <code>sz[u] = 1</code>。",
          "按 <code>len</code> 降序枚举每个非根节点 u，令 <code>fa = link[u]</code>：在将 u 并入 <code>fa</code> 之前，u 子树与 <code>fa</code> 已有后缀恰好形成 <code>sz[fa] × sz[u]</code> 对以 <code>fa</code> 为 LCA 的后缀，减去 <code>2 × len[fa] × sz[fa] × sz[u]</code> 后更新 <code>sz[fa] += sz[u]</code>，总时间 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;

int ch[MAXN][26], link[MAXN], len[MAXN], sz[MAXN];
int cnt[MAXN], ord[MAXN];
int tot = 1, last = 1;

void extend(int c) {
    int cur = ++tot;
    len[cur] = len[last] + 1;
    sz[cur] = 1;
    int p = last;
    while (p && !ch[p][c]) { ch[p][c] = cur; p = link[p]; }
    if (!p) {
        link[cur] = 1;
    } else {
        int q = ch[p][c];
        if (len[p] + 1 == len[q]) {
            link[cur] = q;
        } else {
            int cl = ++tot;
            len[cl] = len[p] + 1;
            memcpy(ch[cl], ch[q], sizeof(ch[q]));
            link[cl] = link[q];
            while (p && ch[p][c] == q) { ch[p][c] = cl; p = link[p]; }
            link[q] = link[cur] = cl;
        }
    }
    last = cur;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    if (!(cin >> s)) return 0;
    int n = (int)s.size();
    for (int i = n - 1; i >= 0; --i) extend(s[i] - 'a');

    for (int i = 1; i <= tot; ++i) cnt[len[i]]++;
    for (int i = 1; i <= n; ++i) cnt[i] += cnt[i - 1];
    for (int i = tot; i >= 1; --i) ord[cnt[len[i]]--] = i;

    long long ans = 1LL * (n - 1) * n * (n + 1) / 2;
    for (int i = tot; i >= 2; --i) {
        int u = ord[i], fa = link[u];
        ans -= 2LL * len[fa] * sz[fa] * sz[u];
        sz[fa] += sz[u];
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[("1LL * (n - 1) * n * (n + 1) / 2", "所有无序后缀对长度之和，n = 5×10⁵ 时约为 6.25×10¹⁶，在 long long 范围内"),
             ("ans -= 2LL * len[fa] * sz[fa] * sz[u];", "每对后缀仅在第一次汇合的 LCA 处精确扣除一次 2·LCP"),
             ("sz[fa] += sz[u];", "合并子树规模，供 fa 的后续儿子继续配对")],
    pitfalls=["<code>n = 5×10⁵</code> 时 <code>(n-1) * n * (n+1) / 2</code> 达到 6.25×10¹⁶，虽然装得下 <code>long long</code>（最大 9.22×10¹⁸），但注意先除以 2 或确保分子不溢出：<code>(n-1)*n</code> 先除 2 更稳妥，不过 5×10⁵ 的三次方仅 1.25×10¹⁷ 不会溢出。",
              "节点数最多 <code>2n</code>，<code>MAXN</code> 必须开到 <code>1000005</code> 而非 <code>500005</code>。"],
)

CH2 = CH(
    "[NOI2015] 品酒大会", "P2178", "省选-", "https://www.luogu.com.cn/problem/P2178",
    [P("给定长为 n（n ≤ 3×10⁵）的小写字母串 S 及每个位置对应的美味度 a_i（|a_i| ≤ 10⁹）。两杯酒 p ≠ q 称为「r 相似」，当且仅当后缀 p 与后缀 q 的 LCP ≥ r。对每个 r = 0, 1, …, n - 1，输出有多少对 r 相似的酒，以及任选一对 r 相似的酒可得到的最大乘积 a_p · a_q（无合法对则输出 <code>0 0</code>）。")],
    sample="输入：\n10\nponoiiipoi\n2 1 4 7 4 8 3 6 4 7\n\n输出：\n45 56\n10 56\n3 32\n0 0\n0 0\n0 0\n0 0\n0 0\n0 0\n0 0",
    hint=["两后缀 LCP 恰好为 r 的点对，在后缀树上以 <code>len[lca] == r</code> 的节点为 LCA；统计出恰好等于 r 的方案数与最大乘积后，从大到小做后缀和与后缀最大值即可。",
          "因为 a_i 可以为负数，两个负数相乘可能成为最大乘积！所以每个子树同时维护最大值 <code>mx[u]</code> 与最小值 <code>mn[u]</code>。"],
    idea=["对反串建 SAM 得后缀树，将原串第 i 位（1 ≤ i ≤ n）的美味度 a_i 挂在对应后缀节点上：初始化 <code>sz[u] = 1, mx[u] = mn[u] = a_i</code>。",
          "按 <code>len</code> 降序合并儿子 u 到父亲 <code>fa = link[u]</code>：当 <code>sz[fa] &gt; 0 &amp;&amp; sz[u] &gt; 0</code> 时，新增 <code>sz[fa] × sz[u]</code> 对 LCA 为 <code>fa</code> 的点对，跨子树最大乘积必为 <code>{mx[fa]*mx[u], mn[fa]*mn[u], mx[fa]*mn[u], mn[fa]*mx[u]}</code> 中的最大值。",
          "合并完毕后，对 r = n - 2 倒序到 0 做后缀累加 <code>ways[r] += ways[r + 1]</code> 与后缀取 max <code>best[r] = max(best[r], best[r + 1])</code>，总时间 O(n)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 600005;
const long long NEG_INF = -(1LL << 62);

int ch[MAXN][26], link[MAXN], len[MAXN], sz[MAXN];
int cnt[MAXN], ord[MAXN];
long long mx[MAXN], mn[MAXN], ways[MAXN], best[MAXN], a[MAXN];
int tot = 1, last = 1;

void extend(int c, long long val) {
    int cur = ++tot;
    len[cur] = len[last] + 1;
    sz[cur] = 1;
    mx[cur] = mn[cur] = val;
    int p = last;
    while (p && !ch[p][c]) { ch[p][c] = cur; p = link[p]; }
    if (!p) {
        link[cur] = 1;
    } else {
        int q = ch[p][c];
        if (len[p] + 1 == len[q]) {
            link[cur] = q;
        } else {
            int cl = ++tot;
            len[cl] = len[p] + 1;
            memcpy(ch[cl], ch[q], sizeof(ch[q]));
            link[cl] = link[q];
            while (p && ch[p][c] == q) { ch[p][c] = cl; p = link[p]; }
            link[q] = link[cur] = cl;
        }
    }
    last = cur;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    string s;
    if (!(cin >> n >> s)) return 0;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = n; i >= 1; --i) extend(s[i - 1] - 'a', a[i]);

    for (int i = 1; i <= tot; ++i) cnt[len[i]]++;
    for (int i = 1; i <= n; ++i) cnt[i] += cnt[i - 1];
    for (int i = tot; i >= 1; --i) ord[cnt[len[i]]--] = i;

    for (int i = 0; i <= n; ++i) best[i] = NEG_INF;
    for (int i = tot; i >= 2; --i) {
        int u = ord[i], fa = link[u];
        if (!sz[u]) continue;
        if (sz[fa] > 0) {
            int r = len[fa];
            ways[r] += 1LL * sz[fa] * sz[u];
            long long prod = max({mx[fa] * mx[u], mn[fa] * mn[u],
                                  mx[fa] * mn[u], mn[fa] * mx[u]});
            best[r] = max(best[r], prod);
            mx[fa] = max(mx[fa], mx[u]);
            mn[fa] = min(mn[fa], mn[u]);
        } else {
            mx[fa] = mx[u];
            mn[fa] = mn[u];
        }
        sz[fa] += sz[u];
    }
    for (int r = n - 2; r >= 0; --r) {
        ways[r] += ways[r + 1];
        best[r] = max(best[r], best[r + 1]);
    }
    for (int r = 0; r < n; ++r) {
        if (ways[r] == 0) cout << "0 0\n";
        else cout << ways[r] << ' ' << best[r] << '\n';
    }
    return 0;
}''',
    explain=[("const long long NEG_INF = -(1LL << 62);", "最大乘积可能为负数，不能用 0 作初值"),
             ("max({mx[fa]*mx[u], mn[fa]*mn[u], ...})", "负数×负数得正数，四组极值组合必覆盖跨子树最大乘积"),
             ("if (sz[fa] > 0) ... else { mx[fa] = mx[u]; mn[fa] = mn[u]; }", "空克隆节点第一次接收子树时直接继承极值，避免用未初始化的 0 参与计算")],
    pitfalls=["把 <code>best[r]</code> 初始化为 0，当某个 r 相似的所有酒对乘积都是负数（如样例 2 的 r = 7, 8, 9 答案为 -4）时会误输出 0。",
              "当 <code>fa</code> 最初是克隆节点（<code>sz[fa] == 0</code>）时，不能直接拿它未赋值的 <code>mx[fa]/mn[fa]</code> 去乘，必须在 <code>sz[fa] == 0</code> 时先覆盖赋值。"],
)

LESSONS = [LESSON(
    38, "后缀树与后缀平衡树",
    "掌握反串 SAM 构造压缩后缀树与树形 DP，理解后缀平衡树的实数标号 O(1) 比较与在线动态维护。",
    85, ["后缀树", "后缀平衡树", "后缀仙人掌"], "省选",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 后缀树 / 后缀平衡树", "陈立杰《重量平衡树和后缀平衡树在信息学奥赛中的应用》"],
)]
