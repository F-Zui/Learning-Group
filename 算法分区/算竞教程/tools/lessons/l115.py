# -*- coding: utf-8 -*-
"""第 115 节 · 带修莫队与回滚莫队"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("普通莫队有两个天然限制：一是只能处理静态序列，遇到单点修改立刻失效；二是要求增删操作都能在 O(1) 内互逆维护，遇到区间最大值、最远同值距离或 mex 时单侧收缩难以回退。"
             "本节按两组逐一突破：先用<b>带修莫队</b>引入第三维时间指针处理单点修改（P1903），再用<b>回滚莫队</b>通过「单调扩展 + 快照撤销」消灭难逆方向（P5906）。"))
SEC.append(Q("带修莫队把二维区间扩充为三维时空窗口 (l, r, t)，最优块长跃迁为 n^(2/3)；回滚莫队放弃右端点的奇偶锯齿，只做容易的方向，另一端靠快照撤销。"))

# ================================================================ 主题一：带修莫队
SEC.append(INTRO(
    "带修莫队：把区间窗口升级为三维时空窗口 (L, R, T)",
    what=[
        P("在普通莫队的空间窗口 <code>[L, R]</code> 上叠加时间指针 <code>T</code>（当前已生效的单点修改条数）。每条询问附带时间戳 <code>t</code>（此前发生的修改总数），按 <code>(bel[l], bel[r], t)</code> 三关键字排序。"),
    ],
    can=[
        L([
            "离线处理「单点修改 + 区间计数类询问」（不同颜色数、频次统计等），时间 O(n^(5/3))，在 n ≤ 1.5×10<sup>5</sup> 下 1 s 内稳过；",
            "利用 <code>swap(a[pos], mods[t].val)</code> 让时间前进与倒退共用同一段代码。",
        ]),
    ],
    frame=[
        C("struct Query { int l, r, t, id; };   // 按 (bel[l], bel[r], t) 升序\n"
          "struct Mod   { int pos, val; };      // 初始保留原数组 a[]，修改存入 mods[]\n"
          "// 六指针转移：先扩缩 L/R，再调 T\n"
          "while (L > ql) add(a[--L]);  while (R < qr) add(a[++R]);\n"
          "while (L < ql) del(a[L++]);  while (R > qr) del(a[R--]);\n"
          "while (T < qt) apply_mod(++T);\n"
          "while (T > qt) apply_mod(T--);", "带修莫队三维指针骨架"),
        DIAG("array", cap="带修莫队三维窗口 (L, R, T)：时间指针跨越修改位置 pos 时的增量更新",
             cells=["c[1]=2", "c[2]=5", "c[3]=1", "c[4]=5", "c[5]=3", "c[6]=2"],
             idx=False, hl=[1, 2, 3], marks={1: "L", 2: "pos(改)", 3: "R"},
             note="当时间指针执行修改 (pos, val) 时：仅当 L <= pos <= R 才同步删旧增新；无论是否在区间内都执行 swap(a[pos], mod[t].val)，天然支持正向生效与反向回退。"),
    ],
    cover="覆盖：三维时空窗口 / 三关键字排序 / 六指针骨架",
))

SEC.append(DERIVE(
    "为什么最优块长跃迁为 n^(2/3)，以及 swap 双向回退",
    [P("问题：带修莫队为什么不能沿用普通莫队的 <code>B = sqrt(n)</code>？时间指针前进与回退怎样才能不写两套易错的撤销逻辑？")],
    [("第一步：三维指针总移动量平衡出 B = n^(2/3)",
      [P("按 <code>(bel[l], bel[r], t)</code> 排序（块长 B，共 n/B 块），三指针总步数分别为："),
       L([
           "<b>L 指针：</b>O(m B)；",
           "<b>R 指针：</b>O(m B + n² / B)；",
           "<b>T 指针：</b>每对固定的 <code>(bel[l], bel[r])</code> 内单调扫过总修改数 C，共 (n/B)² 对组合，合计 O(C · n² / B²)。",
       ]),
       C("// 三维总步数（设 m, C 与 n 同阶）\n"
         "// f(B) = n * B + n^3 / B^2\n"
         "// 令 n * B = n^3 / B^2  ==>  B^3 = n^2  ==>  B = n^(2/3)\n"
         "int B = max(1, (int)pow(n, 2.0 / 3.0));", "最优块长推导")],
      [P("验证：若沿用 B = sqrt(n)，T 指针会飙升至 O(n² ) 直接 TLE；取 B = n^(2/3)（n = 1.33×10<sup>5</sup> 时 B ≈ 2600），三项平衡为 O(n^(5/3))。")]),
     ("第二步：用 swap 技巧统一前进与回退",
      [P("执行 <code>apply_mod(t)</code> 时：若 <code>L &lt;= pos &amp;&amp; pos &lt;= R</code>，先 <code>del(a[pos])</code> 再 <code>add(mods[t].val)</code>；随后直接 <code>swap(a[pos], mods[t].val)</code>。"
         "交换后 <code>mods[t].val</code> 存的恰是修改前的旧值，下次时间倒退再调一次 <code>apply_mod(t)</code> 即自动复原。")],
      [P("验证：初始 a[3] = 1, mod[1] = {3, 7}：首次执行得 a[3] = 7, mod[1].val = 1；倒退再执行得 a[3] = 1, mod[1].val = 7，完全互逆。")]),
    ],
    [P("结论：<b>带修莫队取块长 B = n^(2/3) 实现 O(n^(5/3))</b>，并用 <code>swap(a[pos], mods[t].val)</code> 统一时间维的正反向切换。")],
    cover="覆盖：B=n^(2/3) 推导 / swap 互逆回退",
    think=[
        ("如果带修莫队中修改次数 C 远小于询问次数 m（例如 n = 1e5, m = 1e5, C = 100），块长还应该机械取 n^(2/3) 吗？",
         "结论：不应机械取 n^(2/3)，最优块长应按公式 B = (n^2 · C / m)^(1/3) 动态计算。理由：总移动量是 O(m B + n^2 C / B^2)，令两项相等解得 B = cbrt(n^2 · C / m)。当 C 很小时，B 会明显变小接近 sqrt(n)，让左右指针跑得更快；若 C = 0（无修改），退化回普通莫队。常见错路：不管修改次数多少都硬套固定常数 2500，在无修改或少修改测试点白白多跑几倍步数。"),
    ],
))

SEC.append(WALK(
    "数颜色 / 维护队列：带修莫队标准模板",
    [P('例题 · [国家集训队] 数颜色 / 维护队列 · <a href="https://www.luogu.com.cn/problem/P1903" target="_blank" rel="noopener">洛谷 P1903</a> <span class="badge diff">提高+/省选-</span> —— '
       '长为 n ≤ 133333 的彩色序列（m ≤ 133333，颜色值 ≤ 10<sup>6</sup>），支持 <code>Q l r</code> 查区间不同颜色种数与 <code>R p col</code> 单点改色。'),
     C("输入：\n"
       "6 5\n"
       "1 2 3 4 5 5\n"
       "Q 1 4\n"
       "Q 2 6\n"
       "R 1 2\n"
       "Q 1 4\n"
       "Q 2 6\n\n"
       "输出：\n"
       "4\n"
       "4\n"
       "3\n"
       "4", "样例")],
    [("① 分离询问与修改并按 (bel[l], bel[r], t) 排序",
      [P("读入时原样保留初始 <code>a[]</code>，用计数器 <code>mcnt</code> 给每条查询打上时间戳 <code>t</code>，修改按顺序记入 <code>mods[]</code>，以 <code>B = pow(n, 2.0/3.0)</code> 排序。"),
       C("struct Query {\n"
         "    int l, r, t, id;\n"
         "    bool operator<(const Query& o) const {\n"
         "        if (bel[l] != bel[o.l]) return bel[l] < bel[o.l];\n"
         "        if (bel[r] != bel[o.r]) return bel[r] < bel[o.r];\n"
         "        return t < o.t;\n"
         "    }\n"
         "};\n"
         "struct Mod { int pos, val; };", "三维询问与修改结构体")],
      [P("带修莫队从 <code>T = 0</code> 起步，读入阶段绝不能直接覆盖初始数组 <code>a[]</code>。")]),
     ("② 颜色频次增删与时间维 swap 转移",
      [P("<code>cnt[x]</code> 从 0 变 1 时 <code>++cur</code>、从 1 变 0 时 <code>--cur</code>；时间前进写 <code>apply_mod(++T)</code>，倒退写 <code>apply_mod(T--)</code>。"),
       C("inline void add(int x) { if (++cnt[x] == 1) ++cur; }\n"
         "inline void del(int x) { if (--cnt[x] == 0) --cur; }\n\n"
         "inline void apply_mod(int t) {\n"
         "    int p = mods[t].pos;\n"
         "    if (L <= p && p <= R) {\n"
         "        del(a[p]);\n"
         "        add(mods[t].val);\n"
         "    }\n"
         "    swap(a[p], mods[t].val);\n"
         "}", "区间增删与时间维双向切换")],
      [P("前进时第 <code>T + 1</code> 号修改未生效故先自增，倒退时第 <code>T</code> 号修改正生效故先撤销再自减。")]),
     ("③ 完整可编译程序（洛谷 P1903）",
      [P("整合排序与六指针转移得到完整 C++17 程序。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 133340;
const int MAXV = 1000005;

int n, m, B, qcnt, mcnt;
int a[MAXN], bel[MAXN], cnt[MAXV], ans[MAXN];
int L = 1, R = 0, T = 0, cur = 0;

struct Query {
    int l, r, t, id;
    bool operator<(const Query& o) const {
        if (bel[l] != bel[o.l]) return bel[l] < bel[o.l];
        if (bel[r] != bel[o.r]) return bel[r] < bel[o.r];
        return t < o.t;
    }
} qs[MAXN];

struct Mod {
    int pos, val;
} mods[MAXN];

inline void add(int x) {
    if (++cnt[x] == 1) ++cur;
}

inline void del(int x) {
    if (--cnt[x] == 0) --cur;
}

inline void apply_mod(int t) {
    int p = mods[t].pos;
    if (L <= p && p <= R) {
        del(a[p]);
        add(mods[t].val);
    }
    swap(a[p], mods[t].val);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) cin >> a[i];
    for (int i = 1; i <= m; ++i) {
        char op;
        int x, y;
        cin >> op >> x >> y;
        if (op == 'Q') {
            ++qcnt;
            qs[qcnt] = {x, y, mcnt, qcnt};
        } else {
            mods[++mcnt] = {x, y};
        }
    }
    B = max(1, (int)pow(n, 2.0 / 3.0));
    for (int i = 1; i <= n; ++i) bel[i] = (i - 1) / B + 1;
    sort(qs + 1, qs + qcnt + 1);

    for (int i = 1; i <= qcnt; ++i) {
        int ql = qs[i].l, qr = qs[i].r, qt = qs[i].t;
        while (L > ql) add(a[--L]);
        while (R < qr) add(a[++R]);
        while (L < ql) del(a[L++]);
        while (R > qr) del(a[R--]);
        while (T < qt) apply_mod(++T);
        while (T > qt) apply_mod(T--);
        ans[qs[i].id] = cur;
    }
    for (int i = 1; i <= qcnt; ++i) cout << ans[i] << '\n';
    return 0;
}''', "洛谷 P1903 带修莫队完整代码")],
      [P("时间 O(n^(5/3))，空间 O(n + V)；四空间指针依然坚持「先扩再缩」防止空区间计负。")]),
    ],
    [P("竞赛用法：n ≤ 1.5×10<sup>5</sup> 的离线单点修改 + 区间频次统计直接套用带修莫队，注意 <code>cnt</code> 按颜色值域上限开。")],
    cover="覆盖：洛谷 P1903 / 带修莫队 / 时间指针 swap 技巧",
    tags=["模型：带修莫队", "O(n^(5/3))", "坑：T++ 与 T-- 边界"],
    think=[
        ("在 `apply_mod(t)` 中，如果某次修改刚好发生在 `L = 1, R = 0`（空区间）时，会错误地调用 `del` 和 `add` 吗？",
         "结论：不会出错，因为 `L &lt;= p &amp;&amp; p &lt;= R` 对空区间 `1 &lt;= p &amp;&amp; p &lt;= 0` 恒为假。理由：空区间中没有任何合法下标满足 `1 &lt;= p &lt;= 0`，因此不会触发增删，只会安全地执行 `swap(a[p], mods[t].val)` 更新底层数组。常见错路：把主循环里四个空间指针的移动写在时间指针之后，虽然不出错但若先扩缩再调时间，也能同样保证 `L &lt;= R` 始终成立。"),
    ],
))

# ================================================================ 主题二：回滚莫队
SEC.append(INTRO(
    "回滚莫队：单调扩展 + 快照撤销消灭难逆方向",
    what=[
        P("面对「插入易维护、删除难逆」（如区间 max、最远同值距离）或「删除易维护、插入难逆」（如区间 mex）的离线静态询问，回滚莫队把右指针锁死为单向推进，左端临时试探后用快照与撤销栈复原。"),
    ],
    can=[
        L([
            "在保持 O((n + m) sqrt(n)) 复杂度的前提下，彻底消除无法 O(1) 实现的那一侧指针操作；",
            "分「不删除回滚莫队」（同块 r 升序）与「不插入回滚莫队」（同块 r 降序）两种对称写法。",
        ]),
    ],
    frame=[
        DIAG("compare", cap="普通莫队、带修莫队与回滚莫队核心参数对比",
             left=("带修莫队（处理单点修改）", [
                 "维度：(L, R, T) 三维指针",
                 "排序：(bel[l], bel[r], t)",
                 "最优块长：B = n^(2/3)",
                 "复杂度：O(n^(5/3))，支持双向增删与时间 swap",
             ]),
             right=("回滚莫队（处理难逆操作）", [
                 "维度：(L, R) 二维指针 + 快照撤销",
                 "排序：(bel[l], r) 升序（不删除）或降序（不插入）",
                 "最优块长：B = sqrt(n)（严禁奇偶排序）",
                 "复杂度：O((n + m) sqrt(n))，彻底消灭难逆方向",
             ]),
             note="普通莫队：二维无修、B = sqrt(n)、推荐奇偶优化；三者按「有无修改」「能否 O(1) 双向撤销」精准对号入座。"),
    ],
    cover="覆盖：回滚莫队定位 / 三种莫队核心参数对比",
))

SEC.append(DERIVE(
    "回滚莫队的单调不变式与禁止奇偶排序的原因",
    [P("问题：不删除回滚莫队如何在完全不写 <code>del()</code> 的情况下回答任意区间询问？又为什么必须关闭普通莫队的奇偶排序优化？")],
    [("第一步：建立「同块暴力 + 右端单调 + 左端快照回滚」不变式",
      [P("以「只插入不删除」为例，把询问按 <code>(bel[l], r)</code> 严格升序分组处理第 b 块："),
       L([
           "<b>同块询问（bel[l] == bel[r]）：</b>长度 ≤ B，独立暴力 O(B) 算完并逐点清零，不碰主结构；",
           "<b>跨块主窗口：</b>左端钉死在块右端外侧 <code>L = R_end[b] + 1</code>，右指针 R 从 <code>R_end[b]</code> 向右<b>只增不减</b>，累计维护主窗口答案 <code>cur</code>；",
           "<b>临时左扩与回滚：</b>拍下快照 <code>snap = cur</code>，左指针从 <code>R_end[b]</code> 向左一路只插不删扩到 <code>ql</code> 得到答案；随后逆序撤销左散块数组改动并直接赋回 <code>cur = snap</code>。",
       ])],
      [P("验证：对「只删除不插入」问题（如 mex），对称改为同块内 r 降序、初始窗口 <code>[block_L[b], n]</code>，R 只减不增、L 临时右删后回滚。")]),
     ("第二步：为何严禁开启奇偶排序优化",
      [P("若开启奇偶排序让奇数块的 r 降序，右指针 R 就会被迫向左收缩，立刻触发本就被禁止的删除操作，直接破坏单调不变式。")],
      [P("验证：关闭奇偶排序后，每块 R 最多右移 n 步，tot = n/B 块共 O(n²/B)，加上左试探 O(mB)，取 B = sqrt(n) 仍为 O((n + m) sqrt(n))。")]),
    ],
    [P("结论：<b>回滚莫队必须按 (bel[l], r) 严格单调排序（严禁奇偶翻转）</b>，用快照与撤销栈将任意单向易维护问题彻底去逆。")],
    cover="覆盖：三段不变式 / 禁止奇偶排序证明",
    think=[
        ("回滚莫队中，为什么左散块回滚只需要恢复计数数组和把答案赋回 snap，而不需要把撤销操作套进复杂的数据结构里？",
         "结论：因为左散块扩展是一次性的临时试探，扩展前的状态早已作为快照完整保存。理由：主窗口 `[R_end[b] + 1, R]` 的答案 `cur` 已经被提前备份到局部变量 `snap` 中；撤销左散块时只需把临时改动的计数数组（或位置数组）还原为扩展前的值，根本不需要在回滚过程中重新计算最大值，直接 `cur = snap` 即可 O(1) 复原答案。常见错路：在撤销左散块时试图再次维护 max，结果又绕回了删除无法维护最大值的死胡同。"),
    ],
))

SEC.append(WALK(
    "用法 · 回滚莫队（不删除）：区间相同元素最远距离",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5906" target="_blank" rel="noopener">洛谷 P5906 【模板】回滚莫队&amp;不删除莫队</a> <span class="badge diff">提高+/省选-</span> —— '
       '长为 n ≤ 2×10<sup>5</sup> 的序列（aᵢ ≤ 2×10<sup>9</sup>），m ≤ 2×10<sup>5</sup> 次询问区间 [l, r] 内满足 aᵢ = aⱼ 的最大距离 j - i。'),
     C("输入：\n"
       "5\n"
       "1 2 1 2 1\n"
       "3\n"
       "1 2\n"
       "1 4\n"
       "2 5\n\n"
       "输出：\n"
       "0\n"
       "2\n"
       "2", "样例")],
    [("① 严格升序比较器与块处理流程",
      [P("先离散化到 <code>1..U</code>，询问严格按 <code>(bel[l], r)</code> 升序排序（禁止奇偶翻转）；同块询问用独立 <code>bf_first[]</code> 暴力求解并逐点清零。"),
       C("struct Query {\n"
         "    int l, r, id;\n"
         "    bool operator<(const Query& o) const {\n"
         "        if (bel[l] != bel[o.l]) return bel[l] < bel[o.l];\n"
         "        return r < o.r;\n"
         "    }\n"
         "};", "回滚莫队严格升序比较器"),
       DIAG("flow", cap="只增不删回滚莫队单块处理流程图", items=[
           "按左块号 b 分组，初始化 R = block_R[b]，清空上块用过的 first / last",
           {"q": "当前询问 bel[ql] == bel[qr]？", "yes": "独立暴力扫 [ql, qr] 求答案并逐点清零", "no": "进入跨块回滚流程"},
           {"c": "while (R < qr) expand_right(++R);", "t": "右指针单调右移，更新 first[v]、last[v] 与 cur_ans"},
           {"c": "int tmp_ans = cur_ans;", "t": "拍下当前主窗口答案快照"},
           {"c": "for (i = block_R[b]; i >= ql; --i) ...", "t": "左指针从块右端向左试探，若 last[v]==0 则暂记 last[v]=i 并入撤销栈"},
           {"c": "while (!undo.empty()) last[undo.pop()] = 0;", "t": "记录答案后，按撤销栈还原 last[]，丢弃 tmp_ans"},
       ])],
      [P("左端从 <code>block_R[b]</code> 向左扫时，位置 i 能配出的最远同值位置必是 <code>last_pos[v]</code>，因此左试探只读/暂写 <code>last_pos[]</code>，不碰 <code>first_pos[]</code>。")]),
     ("② 右端单调扩展 + 左端试探与撤销栈",
      [P("右扩展记录 <code>first_pos[v]</code>、<code>last_pos[v]</code> 与 <code>touched</code>（换块清零）；左试探仅在 <code>last_pos[v] == 0</code> 时暂记并压入 <code>undo</code>，试探完把 <code>undo</code> 中元素的 <code>last_pos</code> 全清回 0。"),
       C("while (R < qr) {\n"
         "    int v = a[++R];\n"
         "    if (!first_pos[v]) {\n"
         "        first_pos[v] = R;\n"
         "        touched.push_back(v);\n"
         "    }\n"
         "    last_pos[v] = R;\n"
         "    cur_ans = max(cur_ans, R - first_pos[v]);\n"
         "}\n"
         "int tmp_ans = cur_ans;\n"
         "for (int i = block_r; i >= ql; --i) {\n"
         "    int v = a[i];\n"
         "    if (!last_pos[v]) {\n"
         "        last_pos[v] = i;\n"
         "        undo.push_back(v);\n"
         "    } else {\n"
         "        tmp_ans = max(tmp_ans, last_pos[v] - i);\n"
         "    }\n"
         "}\n"
         "ans[qs[idx].id] = tmp_ans;\n"
         "for (int v : undo) last_pos[v] = 0;\n"
         "undo.clear();", "右扩展 + 左试探 + 撤销栈")],
      [P("右半段已有值的 <code>last_pos[v]</code> 非零，左试探只读不写，故撤销栈里所有项直接归 0 即完美复原。")]),
     ("③ 完整可编译程序（洛谷 P5906）",
      [P("离散化、按左块分组、同块暴力与跨块回滚整合为完整 C++17 代码。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;

struct Query {
    int l, r, id;
};

int n, m, B, tot;
int a[MAXN], bel[MAXN], block_R[MAXN], ans[MAXN];
int first_pos[MAXN], last_pos[MAXN], bf_first[MAXN];
Query qs[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    vector<int> vals(n);
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        vals[i - 1] = a[i];
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    for (int i = 1; i <= n; ++i) {
        a[i] = (int)(lower_bound(vals.begin(), vals.end(), a[i]) - vals.begin()) + 1;
    }

    cin >> m;
    for (int i = 1; i <= m; ++i) {
        cin >> qs[i].l >> qs[i].r;
        qs[i].id = i;
    }

    B = max(1, (int)sqrt(n));
    tot = (n + B - 1) / B;
    for (int k = 1; k <= tot; ++k) {
        block_R[k] = min(n, k * B);
        for (int i = (k - 1) * B + 1; i <= block_R[k]; ++i) bel[i] = k;
    }

    sort(qs + 1, qs + m + 1, [](const Query& x, const Query& y) {
        if (bel[x.l] != bel[y.l]) return bel[x.l] < bel[y.l];
        return x.r < y.r;
    });

    vector<int> touched, undo;
    touched.reserve(n);
    undo.reserve(B + 5);

    int idx = 1;
    for (int b = 1; b <= tot && idx <= m; ++b) {
        int br = block_R[b];
        int R = br, cur_ans = 0;
        while (idx <= m && bel[qs[idx].l] == b) {
            int ql = qs[idx].l, qr = qs[idx].r;
            if (bel[qr] == b) {
                int res = 0;
                for (int i = ql; i <= qr; ++i) {
                    int v = a[i];
                    if (!bf_first[v]) bf_first[v] = i;
                    else res = max(res, i - bf_first[v]);
                }
                for (int i = ql; i <= qr; ++i) bf_first[a[i]] = 0;
                ans[qs[idx].id] = res;
                ++idx;
                continue;
            }
            while (R < qr) {
                int v = a[++R];
                if (!first_pos[v]) {
                    first_pos[v] = R;
                    touched.push_back(v);
                }
                last_pos[v] = R;
                cur_ans = max(cur_ans, R - first_pos[v]);
            }
            int tmp_ans = cur_ans;
            for (int i = br; i >= ql; --i) {
                int v = a[i];
                if (!last_pos[v]) {
                    last_pos[v] = i;
                    undo.push_back(v);
                } else {
                    tmp_ans = max(tmp_ans, last_pos[v] - i);
                }
            }
            ans[qs[idx].id] = tmp_ans;
            for (int v : undo) last_pos[v] = 0;
            undo.clear();
            ++idx;
        }
        for (int v : touched) first_pos[v] = last_pos[v] = 0;
        touched.clear();
    }

    for (int i = 1; i <= m; ++i) cout << ans[i] << '\n';
    return 0;
}''', "洛谷 P5906 回滚莫队完整代码")],
      [P("总时间 O((n + m) sqrt(n))，空间 O(n + m)，换块按 <code>touched</code> 精准清零常数极低。")]),
    ],
    [P("竞赛用法：离线静态区间询问中「插入易、删除难」（max / 并查集合并）选不删除回滚莫队；「删除易、插入难」（mex）选不插入回滚莫队。")],
    cover="覆盖：回滚莫队 / 洛谷 P5906 / 撤销栈与单调右扩",
    tags=["模型：不删除回滚莫队", "O((n+m)sqrt(n))", "坑：禁止奇偶排序"],
    think=[
        ("在 P5906 中，如果把换块时的清空写成 `memset(first_pos, 0, sizeof(first_pos))`，总复杂度会退化成 O(n^2) 吗？",
         "结论：不会退化到 O(n^2)，而是 O(n sqrt(n))，但常数会变大且在小块多块时明显拖慢速度。理由：全过程最多换 `tot = sqrt(n)` 次块，每次 `memset` 花 O(n)，总清零代价是 O(n sqrt(n))，与算法主复杂度同阶；不过用 `touched` 列表只清实际出现过的值，能把常数压到最低，在卡常题里优势非常明显。常见错路：把 `memset` 放进了每条询问内部而不是换块外层，那才会立刻 TLE 到 O(mn)。"),
    ],
))

# ---------------------------------------------------------------- 易错与动手复现
SEC.append(WARN("带修莫队与回滚莫队最容易犯的 4 个错", [
    "<b>错 1：带修莫队沿用 `B = sqrt(n)`。</b>时间指针移动次数会飙升到 O(n^2)，直接 TLE；务必按 `pow(n, 2.0 / 3.0)` 取块长。",
    "<b>错 2：回滚莫队顺手套了奇偶排序优化。</b>奇偶排序会让奇数块的右指针 R 从右向左倒退，直接破坏单调性并触发不允许的删除操作。",
    "<b>错 3：回滚莫队换块忘记清空主窗口状态。</b>从左块 b 切换到 b + 1 时，上一块右指针走过的 `first_pos` / `last_pos` / `cnt` 必须全部清零，否则会污染新块的统计。",
    "<b>错 4：带修莫队把 `T++` 与 `++T` 写反。</b>前进时要应用下一条修改 `apply_mod(++T)`，回退时要撤销当前已生效的最后一条修改 `apply_mod(T--)`，写反会错位一整步。",
]))

SEC.append(REPRO(
    "独立默写带修莫队（P1903）与不删除回滚莫队（P5906），分别造 n = 50 的随机数据与 O(nm) 暴力程序对拍 1000 组。",
    "在 P1903 中特意构造连续多次修改同一位置、修改后再改回原值的测试点；在 P5906 中特意构造大量同块询问和全相等序列测试边界。",
))

# ---------------------------------------------------------------- 数学补给
M = MATH("带修莫队三维分块复杂度与奇偶块长讨论", [
    P("设序列长度为 n，询问数为 m，修改数为 C，块长为 B（总块数 K = ceil(n / B)）。左指针在每条询问内移动 O(B) 且跨块总移动 O(n)，合计 O(m B + n)。右指针在 (bel[l], bel[r]) 固定时移动 O(B)，当 bel[l] 固定而 bel[r] 递增时最多走遍一次序列 O(n)，共 K 个 bel[l] 块，合计 O(m B + n^2 / B)。"),
    P("时间指针 T 在每一对固定的 (bel[l], bel[r]) 内单调走过至多 C 次修改，而不同的 (bel[l], bel[r]) 组合至多有 K^2 = (n / B)^2 对，因此 T 指针总移动量为 O(C n^2 / B^2)。当 n、m、C 同阶时，总步数 T(B) = n B + n^3 / B^2，求导得 T'(B) = n - 2 n^3 / B^3 = 0，解得极值点 B = (2)^(1/3) · n^(2/3)，代入得 O(n^(5/3))。"),
    P("回滚莫队中，设总块数 K = n / B，每个左块最多把 R 单调推进 O(n) 步，合计 O(n^2 / B)；每条询问的左端试探与同块暴力各不超过 B 步，合计 O(m B)。平衡得 B = n / sqrt(m)，总复杂度 O(n sqrt(m))。"),
])

# ---------------------------------------------------------------- 自测清单
CHECK = [
    "能从三维指针移动量推导出带修莫队最优块长 B = n^(2/3) 与 O(n^(5/3)) 复杂度。",
    "能不看代码写出 `apply_mod` 的 swap 互逆结构，且分清 `apply_mod(++T)` 与 `apply_mod(T--)`。",
    "能独立实现不删除回滚莫队与不插入回滚莫队，说清为何两者都禁止奇偶排序。",
]

# ---------------------------------------------------------------- 挑战题 1：AT_joisc2014_c
CH1 = CH(
    "[JOISC 2014] 历史的研究（区间最大 权值×频次）", "AT_joisc2014_c", "省选/NOI-",
    "https://www.luogu.com.cn/problem/AT_joisc2014_c",
    [P("给定长度为 n 的事件类型序列 X[1..n]（1 &lt;= n, q &lt;= 1e5，1 &lt;= X_i &lt;= 1e9），进行 q 次询问：每次给出区间 [l, r]，定义某种类型 v 的重要度为 `v × (v 在 [l, r] 中出现的次数)`，求区间内所有类型的最大重要度。")],
    sample="输入：\n5 5\n9 8 7 8 9\n1 2\n3 4\n4 4\n1 4\n2 4\n\n输出：\n9\n8\n8\n16\n16",
    hint=[
        "插入一个元素时，新答案只需 `cur = max(cur, orig[v] * (++cnt[v]))`，是 O(1) 的；但删除一个元素时，无法在 O(1) 内知道剩下的最大值。",
        "标准不删除回滚莫队：右指针只增不减维护 `cnt[]` 和 `cur`，左散块先快照 `snap = cur`，临时加完计入 `tmp_ans`，随后直接 `--cnt[a[i]]` 回滚即可！",
    ],
    idea=[
        "先将 X[1..n] 离散化为 1..U，保留原值表 `orig[]`（注意 `orig[v] * cnt[v]` 可达 1e14，必须用 `long long`）。",
        "取块长 B = sqrt(n)，询问按 `(bel[l], r)` 升序排序。同块询问用独立计数数组 `bf_cnt[]` 暴力求解并逐点清零。",
        "跨块询问按左块 b 分组：右指针 R 从 `block_R[b]` 单调右移，维护 `cnt[v]` 与 `cur_ans`；回答单条询问时拍下 `tmp_ans = cur_ans`，左指针从 `block_R[b]` 向左扫到 `ql` 临时递增 `cnt[v]` 并更新 `tmp_ans`；记录答案后，逐个执行 `--cnt[a[i]]` 撤销左散块改动，直接恢复 `cur_ans`。总复杂度 O((n + q) sqrt(n))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

struct Query {
    int l, r, id;
};

int n, q, B, tot;
int a[MAXN], bel[MAXN], block_R[MAXN];
int cnt[MAXN], bf_cnt[MAXN];
long long orig[MAXN], ans[MAXN];
Query qs[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> q)) return 0;
    vector<long long> vals(n);
    for (int i = 1; i <= n; ++i) {
        cin >> vals[i - 1];
        a[i] = (int)i;
    }
    vector<long long> raw = vals;
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    for (int i = 0; i < (int)vals.size(); ++i) orig[i + 1] = vals[i];
    for (int i = 1; i <= n; ++i) {
        a[i] = (int)(lower_bound(vals.begin(), vals.end(), raw[i - 1]) - vals.begin()) + 1;
    }

    for (int i = 1; i <= q; ++i) {
        cin >> qs[i].l >> qs[i].r;
        qs[i].id = i;
    }

    B = max(1, (int)sqrt(n));
    tot = (n + B - 1) / B;
    for (int k = 1; k <= tot; ++k) {
        block_R[k] = min(n, k * B);
        for (int i = (k - 1) * B + 1; i <= block_R[k]; ++i) bel[i] = k;
    }
    sort(qs + 1, qs + q + 1, [](const Query& x, const Query& y) {
        if (bel[x.l] != bel[y.l]) return bel[x.l] < bel[y.l];
        return x.r < y.r;
    });

    int idx = 1;
    for (int b = 1; b <= tot && idx <= q; ++b) {
        int br = block_R[b];
        int R = br;
        long long cur_ans = 0;
        while (idx <= q && bel[qs[idx].l] == b) {
            int ql = qs[idx].l, qr = qs[idx].r;
            if (bel[qr] == b) {
                long long res = 0;
                for (int i = ql; i <= qr; ++i) {
                    int v = a[i];
                    res = max(res, orig[v] * (++bf_cnt[v]));
                }
                for (int i = ql; i <= qr; ++i) bf_cnt[a[i]] = 0;
                ans[qs[idx].id] = res;
                ++idx;
                continue;
            }
            while (R < qr) {
                int v = a[++R];
                cur_ans = max(cur_ans, orig[v] * (++cnt[v]));
            }
            long long tmp_ans = cur_ans;
            for (int i = br; i >= ql; --i) {
                int v = a[i];
                tmp_ans = max(tmp_ans, orig[v] * (++cnt[v]));
            }
            ans[qs[idx].id] = tmp_ans;
            for (int i = br; i >= ql; --i) --cnt[a[i]];
            ++idx;
        }
        for (int i = br + 1; i <= R; ++i) cnt[a[i]] = 0;
    }

    for (int i = 1; i <= q; ++i) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("for (int i = br; i >= ql; --i) --cnt[a[i]];", "左散块回滚只需要把刚加过的计数减回去，不需要更新 cur_ans，因为 cur_ans 从未被修改。"),
        ("for (int i = br + 1; i <= R; ++i) cnt[a[i]] = 0;", "换块时只清空本块右指针真正走过的区间 [br + 1, R]，保证 O(n sqrt(n)) 零冗余清零。"),
    ],
    pitfalls=[
        "重要度 `orig[v] * cnt[v]` 最大可达 1e9 × 1e5 = 1e14，必须用 `long long` 存储 `orig`、`cur_ans` 和 `ans`。",
        "离散化后不能用离散化下标乘以 `cnt[v]`，必须乘以原始权值 `orig[v]`。",
    ],
)

# ---------------------------------------------------------------- 挑战题 2：P4137
CH2 = CH(
    "Rmq Problem / mex（不插入只删除回滚莫队）", "P4137", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P4137",
    [P("给定长度为 n 的非负整数序列 a[1..n]（1 &lt;= n, m &lt;= 2e5，0 &lt;= a_i &lt;= 2e5），m 次询问区间 [l, r] 内没有出现过的最小非负整数（mex）。")],
    sample="输入：\n5 5\n2 1 0 2 1\n3 3\n2 3\n2 4\n1 2\n3 5\n\n输出：\n1\n2\n3\n0\n3",
    hint=[
        "插入一个数时，mex 可能跳跃式上升，很难 O(1) 维护；但删除一个数 x 时，若 `--cnt[x] == 0`，新的 mex 一定等于 `min(cur_mex, x)`，仅需 O(1)！",
        "改为「只删除不插入」回滚莫队：同块内按 r 降序排列！每块初始窗口设为 `[block_L[b], n]`，R 从 n 向左单调删到 qr，L 再临时从 `block_L[b]` 向右删到 `ql - 1` 后回滚。",
    ],
    idea=[
        "任何长度 &lt;= n 的区间，其 mex 绝不超过 n，因此所有 &gt; n 的元素对答案毫无影响，可直接忽略。",
        "先统计整段 [1, n] 的计数数组 `cnt[]` 并求出全局 `block_mex`。把询问按 `(bel[l], -r)` 排序（同一左块内 r 从大到小）。",
        "进入左块 b 时，当前 `cnt[]` 恰对应后缀 `[block_L[b], n]`，其 mex 为 `block_mex`。令 `R = n, cur_mex = block_mex`：依次处理左块 b 内的所有询问（甚至同块询问也能统一处理无需分支），先将 R 单调左删至 `qr` 并更新 `cur_mex`；快照 `tmp_mex = cur_mex`，将 L 从 `block_L[b]` 临时右删至 `ql - 1` 更新 `tmp_mex`；记下答案后把 `block_L[b]..ql-1` 的计数加回 `cnt[]`。",
        "整块 b 处理完后，先将 R 走过的 `qr+1..n` 计数加回恢复 `[block_L[b], n]`，再删除整个第 b 块 `[block_L[b], block_R[b]]` 并同步更新 `block_mex`，即自然过渡到下一块 `[block_L[b+1], n]`！总复杂度 O((n + m) sqrt(n))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;

struct Query {
    int l, r, id;
};

int n, m, B, tot;
int a[MAXN], bel[MAXN], block_L[MAXN], block_R[MAXN];
int cnt[MAXN], ans[MAXN];
Query qs[MAXN];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        if (a[i] <= n) ++cnt[a[i]];
    }
    for (int i = 1; i <= m; ++i) {
        cin >> qs[i].l >> qs[i].r;
        qs[i].id = i;
    }

    B = max(1, (int)sqrt(n));
    tot = (n + B - 1) / B;
    for (int k = 1; k <= tot; ++k) {
        block_L[k] = (k - 1) * B + 1;
        block_R[k] = min(n, k * B);
        for (int i = block_L[k]; i <= block_R[k]; ++i) bel[i] = k;
    }
    sort(qs + 1, qs + m + 1, [](const Query& x, const Query& y) {
        if (bel[x.l] != bel[y.l]) return bel[x.l] < bel[y.l];
        return x.r > y.r;
    });

    int block_mex = 0;
    while (cnt[block_mex] > 0) ++block_mex;

    int idx = 1;
    for (int b = 1; b <= tot && idx <= m; ++b) {
        int bl = block_L[b], br = block_R[b];
        int R = n, cur_mex = block_mex;
        while (idx <= m && bel[qs[idx].l] == b) {
            int ql = qs[idx].l, qr = qs[idx].r;
            while (R > qr) {
                int v = a[R--];
                if (v <= n && --cnt[v] == 0) cur_mex = min(cur_mex, v);
            }
            int tmp_mex = cur_mex;
            for (int i = bl; i < ql; ++i) {
                int v = a[i];
                if (v <= n && --cnt[v] == 0) tmp_mex = min(tmp_mex, v);
            }
            ans[qs[idx].id] = tmp_mex;
            for (int i = bl; i < ql; ++i) {
                if (a[i] <= n) ++cnt[a[i]];
            }
            ++idx;
        }
        // 恢复 R 到 n
        while (R < n) {
            int v = a[++R];
            if (v <= n) ++cnt[v];
        }
        // 永久删去第 b 块，推进到下一块后缀 [block_L[b+1], n]
        for (int i = bl; i <= br; ++i) {
            int v = a[i];
            if (v <= n && --cnt[v] == 0) block_mex = min(block_mex, v);
        }
    }

    for (int i = 1; i <= m; ++i) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("return x.r > y.r;", "只删除回滚莫队要求同块内右端点严格降序，保证 R 从 n 向左只删不增。"),
        ("if (v <= n && --cnt[v] == 0) cur_mex = min(cur_mex, v);", "删除一个元素时 mex 只会单调不增，仅当某值计数降为 0 时取 min 即可 O(1) 维护。"),
        ("while (R < n) ...; for (int i = bl; i <= br; ++i) ...", "块尾先还原 R 到 n，再永久删掉第 b 块同步更新 block_mex，无需每块 O(n) 重新扫描计数数组。"),
    ],
    pitfalls=[
        "忘记过滤 `a[i] > n` 会导致访问 `cnt[a[i]]` 越界 RE；注意 mex 永远落在 `[0, n]` 之间，大于 n 的元素完全无需入桶。",
        "回滚恢复 `cnt[]` 时不需要也不应该去更新 `cur_mex`，因为 `cur_mex` 始终保持在删除左散块前的快照状态。",
    ],
)

LESSONS = [LESSON(
    115, "带修莫队与回滚莫队",
    "突破普通莫队「不能修改」与「必须 O(1) 双向增删」两大局限：用三维时空指针 + n^(2/3) 块长实现带修莫队，用单调扩展 + 快照撤销实现不删除与不插入回滚莫队。",
    80, ["带修莫队", "回滚莫队", "不删除莫队"], "提高+/省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 带修改莫队与回滚莫队", "《算法竞赛进阶指南》· 莫队进阶"],
)]
