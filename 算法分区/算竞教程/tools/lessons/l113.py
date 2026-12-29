# -*- coding: utf-8 -*-
"""第 113 节 · 整体二分"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("当一道题有 q 个独立询问、每个都能在 O(n log n) 内单独二分答案时，逐个二分会达到 O(q n log n)。"
             "本节分两组讲清<b>整体二分</b>：先建立值域/时间轴同步分治框架并用环形差分落地陨石雨（P3527），"
             "再把单点修改拆成删旧插新事件流，解决动态区间第 k 小（P2617）。"))
SEC.append(Q("单个二分是「一次判定只服务一个询问」；整体二分是「借一次中点判定把整批询问劈成左右两半」，每一层只花与当前子集规模成正比的时间。"))

# ================================================================ 主题一：整体二分框架与时间轴二分
SEC.append(INTRO(
    "整体二分：把整批询问同步放进值域分治树",
    what=[
        P("整体二分把所有离线询问（以及对应的修改事件）打包进同一个递归函数 <code>solve(vl, vr, ql, qr)</code>，在值域或时间轴 <code>[vl, vr]</code> 上取中点 <code>mid</code>，用一次扫描同时把当前操作段劈成左右两半。"),
    ],
    can=[
        L([
            "以 O((n + q) log n log V) 时间、O(n + q) 空间批量处理静态/动态第 k 小与最早达标时刻；",
            "底层仅需一棵树状数组，代码短、常数小，在允许离线时全面替代易 MLE 的树套树。",
        ]),
    ],
    frame=[
        C("void solve(int vl, int vr, int ql, int qr) {\n"
          "    if (ql > qr) return;\n"
          "    if (vl == vr) { /* 记录 [ql, qr] 内所有询问答案为 vl */ return; }\n"
          "    int mid = vl + (vr - vl) / 2;\n"
          "    // 1. 仅扫描 [ql, qr]，将左半修改加入 BIT 并分流询问到 q1/q2\n"
          "    // 2. 仅逐条撤销刚才加入 BIT 的左半修改（绝不 memset）\n"
          "    // 3. 将 q1, q2 全部写回原数组，再分别递归左/右子问题\n"
          "}", "整体二分标准分治骨架"),
        T(["维度", "单个二分", "整体二分"],
          [["每次判定对象", "仅 1 个询问", "当前节点内的全部询问"],
           ["数据结构清空", "每次重建 O(n)", "只撤销本层插入的左半修改"],
           ["时间复杂度", "O(q · T_check · log V)", "O((n + q) · T_op · log V)"]]),
        DIAG("btree", cap="整体二分值域 [1, 4] 同步划分询问队列示意", root={
            "t": "值域 [1, 4] · 询问 {Q1, Q2, Q3, Q4}",
            "kids": [
                {
                    "t": "左半 [1, 2] · 询问 {Q1, Q3}",
                    "e": "满足 ≤ mid",
                    "kids": [
                        {"t": "叶 [1, 1] → Q3=1", "e": "≤ 1"},
                        {"t": "叶 [2, 2] → Q1=2", "e": "> 1"},
                    ],
                },
                {
                    "t": "右半 [3, 4] · 询问 {Q2, Q4}",
                    "e": "不满足 > mid",
                    "kids": [
                        {"t": "叶 [3, 3] → Q4=3", "e": "≤ 3"},
                        {"t": "叶 [4, 4] → Q2=4", "e": "> 3"},
                    ],
                },
            ],
        }, gap=24, row_h=88, note="每个询问从根到叶只走 O(log V) 层，同层所有节点包含的修改与询问互不相交，总和恰为 n + q。"),
    ],
    cover="覆盖：整体二分定义 / 标准骨架 / 与单二分对比",
))

SEC.append(DERIVE(
    "四条适用前提、贡献扣除与不 memset 铁律",
    [P("问题：为什么有些多询问二分题能做整体二分、有些却不能？为什么一次 <code>memset</code> 或漏掉一次贡献扣除就会让算法彻底失效？")],
    [("第一步：提炼可整体二分的四条判定前提",
      [P("想在一次分治中同时推进所有询问，题目必须同时满足："),
       L([
           "<b>答案可二分：</b>单个询问存在单调分界点，判定「答案 &lt;= mid」真假明确；",
           "<b>贡献相互独立且可加：</b>多个修改对同一询问的贡献可直接累加；",
           "<b>修改增量与判定标准无关：</b>落在左半 <code>[vl, mid]</code> 的修改增量固定；",
           "<b>允许离线：</b>能提前读入全部操作统一分流（强制在线加密题不适用）。",
       ])],
      [P("验证：静态/动态区间第 k 小与陨石雨四条全满足；强制在线依赖 <code>lastans</code> 的题违反第 4 条。")]),
     ("第二步：贡献扣除 + 逐条撤销守住每层 O(len log n)",
      [P("核心铁律：<b>严禁在递归节点内做 O(n) 或 O(V) 的遍历或 memset</b>。本层只把左半修改加入树状数组，统计完询问后逐条取反撤销；"
         "对未达标的询问必须执行 <code>need -= cnt</code> 再送入右队列 <code>q2</code>，这样右子树无需重新插入左半修改即可独立求解。")],
      [P("验证：若节点有 len 个操作，扫描、加树、撤销、写回全为 O(len)，单层全部节点之和 ≤ n + q，整层耗时 O((n + q) log n)。")]),
     ("第三步：汇总总时间与空间复杂度",
      [P("值域/时间轴递归树高 O(log V)，每层总耗时 O((n + q) log n)，因此总时间严格为 <b>O((n + q) log n log V)</b>，空间仅 <b>O(n + q)</b>。")],
      [P("验证：n = q = 2×10<sup>5</sup> 时，log₂V ≈ 18，树状数组常数极小，通常 300 ms、30 MB 内通过。")])],
    [P("结论：满足离线、可二分与贡献独立可加时，用「贡献扣除 + 逐条撤销」守住每层线性扫描，即可用一棵树状数组以 O((n + q) log n log V) 替代树套树。")],
    cover="覆盖：四条适用前提 / 贡献扣除与撤销铁律 / 复杂度",
    think=[
        ("为什么要把不满足条件的询问减去左半贡献（need -= cnt）再丢给右子树，而不是在右子树重新累加左半贡献？",
         "结论：必须扣除左半贡献并撤销左半修改，否则右子树无法独立求解且复杂度会退化。理由：若右子树不扣除左半贡献，就必须在进入右子树前重新插入全部左半修改，导致底层节点反复处理上层全部修改，复杂度直接退化到 O(n · V)。常见错路：只把询问分到右队列却忘了执行 need -= cnt，结果右子树统计到的永远只是右半区间的贡献，答案整体偏大。"),
        ("整体二分递归结束前，如果用 memset(bit, 0, sizeof(bit)) 清空树状数组会发生什么？",
         "结论：一定会 TLE，复杂度从 O((n + q) log^2 n) 退化为 O(n · V)。理由：值域递归树最多有 O(V) 个节点，哪怕某层一个节点里只有 1 个询问，一次 memset 仍要扫描长度 n 的数组，整棵树光清零就耗掉 O(n V) 时间。常见错路：以为递归深度只有 log V 所以清零次数少，忽略了递归树节点总数是指数级的 O(V)。"),
    ],
))

SEC.append(WALK(
    "陨石雨：时间轴整体二分与环形区间加",
    [P('例题 · [POI 2011] MET-Meteors · <a href="https://www.luogu.com.cn/problem/P3527" target="_blank" rel="noopener">洛谷 P3527</a> <span class="badge diff">省选/NOI-</span> —— '
       'n 个国家拥有环形轨道 1..m 的若干扇区，国家 i 目标收集 pᵢ 颗陨石；按序降下 k 场环形区间加陨石雨（n, m, k ≤ 3×10<sup>5</sup>, pᵢ, aⱼ ≤ 10<sup>9</sup>），求各国最早达标的场次或输出 NIE。'),
     C("输入：\n"
       "3 5\n"
       "1 3 2 1 3\n"
       "10 5 7\n"
       "3\n"
       "4 2 4\n"
       "1 3 1\n"
       "3 5 2\n\n"
       "输出：\n"
       "3\n"
       "NIE\n"
       "1", "样例")],
    [("① 时间轴哨兵 [1, k + 1] 与环形差分树状数组",
      [P("把「永远达不到」统一视作哨兵时刻 <code>k + 1</code>，答案区间定为 <code>[1, k + 1]</code>；"
         "若陨石雨 <code>l &gt; r</code> 则拆成 <code>[l, m]</code> 与 <code>[1, r]</code> 两段做差分树状数组区间加。"),
       C("struct Rain { int l, r; long long a; };\n"
         "Rain rain[MAXN];\n"
         "vector<int> sectors[MAXN];\n"
         "long long bit[MAXN];\n\n"
         "void add_pt(int x, long long v) {\n"
         "    for (; x <= m; x += x & -x) bit[x] += v;\n"
         "}\n"
         "void range_add(int l, int r, long long v) {\n"
         "    add_pt(l, v);\n"
         "    add_pt(r + 1, -v);\n"
         "}\n"
         "void apply_rain(int id, long long sign) {\n"
         "    long long v = rain[id].a * sign;\n"
         "    if (rain[id].l <= rain[id].r) range_add(rain[id].l, rain[id].r, v);\n"
         "    else { range_add(rain[id].l, m, v); range_add(1, rain[id].r, v); }\n"
         "}", "环形区间差分树状数组"),
       DIAG("flow", cap="整体二分单层分流与防溢出判定流程图", items=[
           "进入 solve(vl, vr, ql, qr)，若 ql > qr 直接返回",
           {"q": "vl == vr 到达值域叶子？", "yes": "记录 [ql, qr] 中所有国家的答案 = vl 并返回", "no": "取 mid = (vl + vr) / 2"},
           {"c": "for i in [vl..mid]: apply_rain(i, +1);", "t": "把左半时间段的陨石雨加入树状数组"},
           {"c": "sum += query(pos); if (sum >= need) break;", "t": "累加国家所有扇区收益，超额即跳出防溢出"},
           {"q": "sum >= need[u]？", "yes": "国家 u 进左队列 q1", "no": "need[u] -= sum，国家 u 进右队列 q2"},
           {"c": "for i in [vl..mid]: apply_rain(i, -1);", "t": "逐条撤销左半陨石雨，还原树状数组为空"},
           "写回原队列，先递归左半 [vl, mid]，再递归右半 [mid+1, vr]",
       ])],
      [P("哨兵 k + 1 让无解国家自然落到最右叶子，输出时直接判 <code>ans[i] == k + 1</code> 打印 NIE，无需额外特判。")]),
     ("② 累加扇区收益时提前截断防 64 位溢出",
      [P("单扇区最多接 3×10<sup>14</sup> 颗，若一国占全部 3×10<sup>5</sup> 扇区，全加起来达 9×10<sup>19</sup> 会冲爆 <code>long long</code>！"
         "利用 <code>need[u] ≤ 10<sup>9</sup></code>，累加中一旦 <code>sum &gt;= need[u]</code> 立即 <code>break</code>，配合 <code>unsigned long long</code> 彻底安全。"),
       C("int c1 = 0, c2 = 0;\n"
         "for (int i = ql; i <= qr; ++i) {\n"
         "    int u = ord[i];\n"
         "    unsigned long long sum = 0;\n"
         "    for (int pos : sectors[u]) {\n"
         "        sum += (unsigned long long)ask_pt(pos);\n"
         "        if (sum >= need[u]) break;\n"
         "    }\n"
         "    if (sum >= need[u]) q1[++c1] = u;\n"
         "    else { need[u] -= sum; q2[++c2] = u; }\n"
         "}", "提前截断 + unsigned long long 防溢出")],
      [P("不提前 break 会使有符号 <code>long long</code> 溢出成负数，将已达标国家误判为未达标。")]),
     ("③ 完整可编译程序（洛谷 P3527）",
      [P("本层只把 <code>[vl, mid]</code> 加入树状数组，因为 <code>[1, vl - 1]</code> 已在父节点分流时从 <code>need[u]</code> 中扣掉。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 300005;

struct Rain {
    int l, r;
    long long a;
};

int n, m, k;
Rain rain[MAXN];
vector<int> sectors[MAXN];
unsigned long long need[MAXN];
long long bit[MAXN];
int ord[MAXN], q1[MAXN], q2[MAXN], ans[MAXN];

inline void add_pt(int x, long long v) {
    for (; x <= m; x += x & -x) bit[x] += v;
}

inline void range_add(int l, int r, long long v) {
    add_pt(l, v);
    if (r + 1 <= m) add_pt(r + 1, -v);
}

inline long long ask_pt(int x) {
    long long s = 0;
    for (; x > 0; x -= x & -x) s += bit[x];
    return s;
}

inline void apply_rain(int id, long long sign) {
    long long v = rain[id].a * sign;
    if (rain[id].l <= rain[id].r) {
        range_add(rain[id].l, rain[id].r, v);
    } else {
        range_add(rain[id].l, m, v);
        range_add(1, rain[id].r, v);
    }
}

void solve(int vl, int vr, int ql, int qr) {
    if (ql > qr) return;
    if (vl == vr) {
        for (int i = ql; i <= qr; ++i) ans[ord[i]] = vl;
        return;
    }
    int mid = (vl + vr) >> 1;
    for (int i = vl; i <= mid; ++i) apply_rain(i, 1);

    int c1 = 0, c2 = 0;
    for (int i = ql; i <= qr; ++i) {
        int u = ord[i];
        unsigned long long sum = 0;
        for (int pos : sectors[u]) {
            sum += (unsigned long long)ask_pt(pos);
            if (sum >= need[u]) break;
        }
        if (sum >= need[u]) {
            q1[++c1] = u;
        } else {
            need[u] -= sum;
            q2[++c2] = u;
        }
    }

    for (int i = vl; i <= mid; ++i) apply_rain(i, -1);

    for (int i = 1; i <= c1; ++i) ord[ql + i - 1] = q1[i];
    for (int i = 1; i <= c2; ++i) ord[ql + c1 + i - 1] = q2[i];

    solve(vl, mid, ql, ql + c1 - 1);
    solve(mid + 1, vr, ql + c1, qr);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= m; ++i) {
        int owner;
        cin >> owner;
        sectors[owner].push_back(i);
    }
    for (int i = 1; i <= n; ++i) {
        cin >> need[i];
        ord[i] = i;
    }
    cin >> k;
    for (int i = 1; i <= k; ++i) {
        cin >> rain[i].l >> rain[i].r >> rain[i].a;
    }
    solve(1, k + 1, 1, n);
    for (int i = 1; i <= n; ++i) {
        if (ans[i] == k + 1) cout << "NIE\n";
        else cout << ans[i] << '\n';
    }
    return 0;
}''', "洛谷 P3527 整体二分完整代码")],
      [P("总时间复杂度 O((m + k) log m log k)，空间 O(n + m + k)。样例国家 1、2、3 分别在 3、NIE、1 场达标。")]),
    ],
    [P("竞赛用法：多个对象各自询问最早达标时刻、且按时间叠加的区间修改可用差分树状数组维护时，直接按时间轴做整体二分；注意累加防溢出与全局缓存 <code>q1/q2</code> 先全写回再递归。")],
    cover="覆盖：洛谷 P3527 / 时间轴整体二分 / 环形区间加",
    tags=["模型：时间轴整体二分", "O((m+k)log m log k)", "坑：溢出与全局缓存"],
    think=[
        ("代码里 q1、q2 是全局数组，如果在递归 solve(vl, mid, ...) 之后才把 q2 拷贝回 ord，会出什么问题？",
         "结论：一定会 WA，右半询问列表会被左子树的递归彻底覆盖破坏。理由：q1 和 q2 是全局复用的缓冲区，一旦进入左子树 solve(vl, mid, ...)，左子树会立刻向 q1、q2 写入自己的分流结果，覆盖掉当前层尚未写回的 q2 内容。常见错路：只先写回 q1 就递归左子树，忘记先把 q1 和 q2 全部写回 ord[ql..qr] 再启动任何递归。"),
    ],
))

# ================================================================ 主题二：带修整体二分（动态区间第 k 小）
SEC.append(INTRO(
    "带修整体二分：把单点修改拆成删旧插新事件流",
    what=[
        P("面对动态修改（如 <code>C x y</code>），不能提前把元素按值排好序。统一把数组初始值、修改拆出的「删旧值 (coef = -1) + 插新值 (coef = +1)」和询问按时间先后塞进同一个操作流 <code>ops[]</code>。"),
    ],
    can=[
        L([
            "离线解决动态区间第 k 小与带权排名问题，时间 O((n + m) log n log(n + m))，空间 O(n + m)；",
            "按原序稳定分流至 <code>q1/q2</code>，天然保住左右子树内部的修改与询问先后关系。",
        ]),
    ],
    frame=[
        C("struct Op {\n"
          "    int type; // 0 = 修改/初始元素, 1 = 询问\n"
          "    int x, y; // 修改: pos, val; 询问: l, r\n"
          "    int k;    // 修改: +1/-1;    询问: 第 k 小\n"
          "    int id;   // 询问编号\n"
          "};\n"
          "// 每次单点修改拆 2 条事件，故数组容量 MAXOP >= n + 2m", "操作流统一结构"),
        DIAG("compare", cap="整体二分 vs 树套树（树状数组套主席树）",
             left=("整体二分", [
                 "必须离线，不支持强制在线",
                 "时间 O((n + q) log n log V)，常数小",
                 "空间 O(n + q)，几十 MB 即可轻松应对",
                 "底层仅需树状数组，代码短且极易调试",
             ]),
             right=("树套树（BIT 套权值线段树）", [
                 "天然支持强制在线加密询问",
                 "时间 O((n + q) log n log V)，常数较大",
                 "空间 O((n + q) log n log V)，极易 MLE",
                 "动态开点指针多，考场实现与排错成本高",
             ]),
             note="能离线优先整体二分；强制在线再上树套树或主席树。"),
    ],
    cover="覆盖：删旧插新操作流 / 与树套树选型对比",
))

SEC.append(WALK(
    "用法 · 动态区间第 k 小：把单点修改拆成删旧插新",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P2617" target="_blank" rel="noopener">洛谷 P2617 Dynamic Rankings</a> <span class="badge diff">省选/NOI-</span> —— '
       '长为 n ≤ 10<sup>5</sup> 的序列，支持 m ≤ 10<sup>5</sup> 次单点修改 <code>C x y</code> 与查询区间 [l, r] 第 k 小。'),
     C("输入：\n"
       "5 3\n"
       "3 2 1 4 7\n"
       "Q 1 4 3\n"
       "C 2 6\n"
       "Q 2 5 3\n\n"
       "输出：\n"
       "3\n"
       "6", "样例")],
    [("① 统一建模：初始元素 + 删旧插新操作流",
      [P("初始 <code>a[i]</code> 作 <code>coef = +1</code> 插入事件；单点修改 <code>C x y</code> 拆成先删旧 <code>(x, cur[x], -1)</code> 再插新 <code>(x, y, +1)</code> 并同步更新 <code>cur[x]</code>。"),
       C("struct Op {\n"
         "    int type; // 0 = 修改/初始元素, 1 = 询问\n"
         "    int x, y; // 修改: pos, val; 询问: l, r\n"
         "    int k;    // 修改: +1/-1;    询问: 第 k 小\n"
         "    int id;   // 询问编号\n"
         "};\n\n"
         "// 读入 C x y 时：\n"
         "ops[++tot] = {0, x, cur[x], -1, 0};\n"
         "cur[x] = y;\n"
         "ops[++tot] = {0, x, cur[x], +1, 0};", "操作流统一建模")],
      [P("稳定扫描分流能严格保持时间顺序，保证任何询问只看到它之前发生的修改。")]),
     ("② 按值域中点 mid 同步分流并只撤销 q1 修改",
      [P("扫描 <code>ops[ql..qr]</code>：修改值 <code>&lt;= mid</code> 则更新树状数组并进 <code>q1</code>，否则进 <code>q2</code>；询问查区间和 <code>cnt</code>，达标进 <code>q1</code>，否则 <code>k -= cnt</code> 进 <code>q2</code>。最后仅撤销 <code>q1</code> 里的修改。"),
       C("int c1 = 0, c2 = 0;\n"
         "for (int i = ql; i <= qr; ++i) {\n"
         "    if (ops[i].type == 0) {\n"
         "        if (ops[i].y <= mid) {\n"
         "            add(ops[i].x, ops[i].k);\n"
         "            q1[++c1] = ops[i];\n"
         "        } else {\n"
         "            q2[++c2] = ops[i];\n"
         "        }\n"
         "    } else {\n"
         "        int cnt = ask(ops[i].y) - ask(ops[i].x - 1);\n"
         "        if (cnt >= ops[i].k) q1[++c1] = ops[i];\n"
         "        else { ops[i].k -= cnt; q2[++c2] = ops[i]; }\n"
         "    }\n"
         "}\n"
         "for (int i = 1; i <= c1; ++i)\n"
         "    if (q1[i].type == 0) add(q1[i].x, -q1[i].k);", "按值域分流并逐条撤销")],
      [P("所有动过树状数组的修改都在 <code>q1</code> 中，逐条加 <code>-k</code> 即可精确清零。")]),
     ("③ 完整可编译程序（洛谷 P2617）",
      [P("先对全部初始值与新值离散化压到 [1, U]（U ≤ 2×10<sup>5</sup>），再跑整体二分。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXOP = 300005;

struct Op {
    int type; // 0: modify, 1: query
    int x, y, k, id;
};

int n, m, tot, qcnt;
int cur[MAXN], bit[MAXN], ans[MAXN];
Op ops[MAXOP], q1[MAXOP], q2[MAXOP];
vector<int> vals;

inline void add(int x, int v) {
    for (; x <= n; x += x & -x) bit[x] += v;
}

inline int ask(int x) {
    int s = 0;
    for (; x > 0; x -= x & -x) s += bit[x];
    return s;
}

void solve(int vl, int vr, int ql, int qr) {
    if (ql > qr) return;
    if (vl == vr) {
        for (int i = ql; i <= qr; ++i) {
            if (ops[i].type == 1) ans[ops[i].id] = vals[vl - 1];
        }
        return;
    }
    int mid = (vl + vr) >> 1;
    int c1 = 0, c2 = 0;
    for (int i = ql; i <= qr; ++i) {
        if (ops[i].type == 0) {
            if (ops[i].y <= mid) {
                add(ops[i].x, ops[i].k);
                q1[++c1] = ops[i];
            } else {
                q2[++c2] = ops[i];
            }
        } else {
            int cnt = ask(ops[i].y) - ask(ops[i].x - 1);
            if (cnt >= ops[i].k) {
                q1[++c1] = ops[i];
            } else {
                ops[i].k -= cnt;
                q2[++c2] = ops[i];
            }
        }
    }
    for (int i = 1; i <= c1; ++i) {
        if (q1[i].type == 0) add(q1[i].x, -q1[i].k);
    }
    for (int i = 1; i <= c1; ++i) ops[ql + i - 1] = q1[i];
    for (int i = 1; i <= c2; ++i) ops[ql + c1 + i - 1] = q2[i];
    solve(vl, mid, ql, ql + c1 - 1);
    solve(mid + 1, vr, ql + c1, qr);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> cur[i];
        vals.push_back(cur[i]);
        ops[++tot] = {0, i, cur[i], 1, 0};
    }
    for (int i = 1; i <= m; ++i) {
        char ch;
        cin >> ch;
        if (ch == 'Q') {
            int l, r, k;
            cin >> l >> r >> k;
            ops[++tot] = {1, l, r, k, ++qcnt};
        } else {
            int x, y;
            cin >> x >> y;
            vals.push_back(y);
            ops[++tot] = {0, x, cur[x], -1, 0};
            cur[x] = y;
            ops[++tot] = {0, x, cur[x], 1, 0};
        }
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    for (int i = 1; i <= tot; ++i) {
        if (ops[i].type == 0) {
            ops[i].y = (int)(lower_bound(vals.begin(), vals.end(), ops[i].y) - vals.begin()) + 1;
        }
    }
    solve(1, (int)vals.size(), 1, tot);
    for (int i = 1; i <= qcnt; ++i) cout << ans[i] << '\n';
    return 0;
}''', "洛谷 P2617 动态区间第 k 小完整代码")],
      [P("总操作数 <code>tot ≤ n + 2m ≤ 3×10<sup>5</sup></code>，时间 O((n + m) log n log(n + m))，空间仅 O(n + m)。")]),
    ],
    [P("竞赛用法：离线动态第 k 小、动态带权排名优先用整体二分替代树套树；务必将操作数组 <code>MAXOP</code> 开足至 <code>n + 2m</code>。")],
    cover="覆盖：动态第 k 小 / 洛谷 P2617 / 删旧插新操作流",
    tags=["模型：带修整体二分", "O((n+m)log^2 n)", "坑：MAXOP>=n+2m"],
    think=[
        ("如果某条修改事件把 a[x] 从 2 改成 6，而当前中点 mid = 4，删旧（值 2，coef=-1）去了左队列，插新（值 6，coef=+1）去了右队列，这样拆散不会出错吗？",
         "结论：完全不会出错，这正是整体二分处理动态修改最精妙之处。理由：在左子树 [vl, 4] 中，所有 &gt; 4 的数都视为不存在，因此把 2 改成 6 对左子树而言等价于「删除了 2」；而在右子树 [5, vr] 中，所有 &lt;= 4 的数已通过 need -= cnt 结算完毕，把 2 改成 6 对右子树而言等价于「新插入了 6」。常见错路：试图把同一条修改的删旧与插新捆绑分流，反而会破坏左右子树各自的值域独立性。"),
    ],
))

# ---------------------------------------------------------------- 易错与动手复现
SEC.append(WARN("整体二分最容易犯的 4 个错", [
    "<b>错 1：在递归函数内用 memset 清空树状数组。</b>哪怕只清零 n 个元素，乘以 O(V) 个递归节点也会立刻 TLE；必须只对本层实际插入的左半修改做反向撤销。",
    "<b>错 2：操作数组空间开小。</b>带单点修改的整体二分中，初始 n 个元素 + m 次修改（每次拆成删旧与插新 2 条）+ m 次询问，总操作数最高可达 n + 2m；若只开 MAXN 会直接数组越界 RE。",
    "<b>错 3：未提前剪枝空询问区间或越界溢出。</b>当 `ql &gt; qr` 时必须立刻 `return`；累加收益类题目（如 P3527）在遍历扇区时必须提前判断 `sum &gt;= need` 跳出，避免 signed long long 溢出。",
    "<b>错 4：临时队列 q1/q2 尚未写回原数组就先递归。</b>q1/q2 通常是全局数组，务必先把本层的 q1、q2 全部拷贝回 `ops[ql..qr]`，再调用左右子递归；若用局部 `vector` 虽安全，但常数和栈内存开销会明显上升。",
]))

SEC.append(REPRO(
    "合上代码，用 20 分钟独立写出 P2617（动态区间第 k 小）的整体二分版本，并用 O(nm log n) 暴力排序对拍 500 组随机数据（n &lt;= 50，包含连续修改同一位置、相同权值、k = 1 与 k = r - l + 1）。",
    "刻意去掉 `ops[i].k -= cnt` 或调换「写回 q2」与「递归左子树」的顺序，观察对拍程序在多小的数据上就能抓出反例。",
))

# ---------------------------------------------------------------- 数学补给
M = MATH("整体二分的时间复杂度严格证明与空间估算", [
    P("把值域递归看成一棵深度为 D = ceil(log_2 V) 的二叉树。设第 d 层有节点 u_1, u_2, ..., u_t，对应操作子集大小分别为 s_1, s_2, ..., s_t。因为每个操作在当前节点要么进入 q1，要么进入 q2，绝不同时进入两边，所以同层满足 s_1 + s_2 + ... + s_t &lt;= N_op（其中 N_op = n + 2m 为总操作数）。"),
    P("在节点 u_j 内，每个修改至多执行 2 次树状数组更新（插入与撤销），每个询问至多执行 2 次树状数组前缀查询，因此节点 u_j 耗时 O(s_j log n)。对第 d 层求和得 O((sum s_j) log n) = O(N_op log n)。再乘以树高 D = O(log V)，总时间复杂度严格为 O(N_op log n log V)。"),
    P("以 n = 1e5, m = 1e5 的 P2617 为例：N_op &lt;= 3e5，结构数组 `ops`、`q1`、`q2` 各占 3e5 × 20B ≈ 6 MB，总内存约 20 MB，远低于 128 MB 上限。注意当某些特殊题目没有「每层只保留有效修改」时（例如某些前缀单调加入模型），必须通过右先左后或游标移动来保证每个修改每层最多操作 O(1) 次。"),
])

# ---------------------------------------------------------------- 自测清单
CHECK = [
    "能清晰说出整体二分成立的四条前提，并判断一道新题是否适合整体二分。",
    "能不看模板写出「树状数组加入 → 询问分流并扣除贡献 → 逐条撤销 → 写回原数组 → 递归」五步骨架。",
    "能解释为何动态单点修改必须拆成删旧与插新两条带权事件，且能正确处理 P3527 的溢出边界。",
]

# ---------------------------------------------------------------- 挑战题 1：P1527
CH1 = CH(
    "[国家集训队] 矩阵乘法（二维子矩阵第 k 小）", "P1527", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P1527",
    [P("给定一个 n × n 的整数矩阵（1 &lt;= n &lt;= 500，元素值 0 &lt;= a[i][j] &lt;= 1e9），以及 q 次询问（1 &lt;= q &lt;= 6e4）。每次询问给出子矩阵左上角 (x1, y1)、右下角 (x2, y2) 和整数 k，求该子矩阵内第 k 小的数。")],
    sample="输入：\n2 2\n2 1\n3 4\n1 2 1 2 1\n1 1 2 2 3\n\n输出：\n1\n3",
    hint=[
        "如果把一维区间查询换成二维子矩阵内「&lt;= mid 的元素个数」，只需要把底层的一维树状数组换成什么数据结构？",
        "矩阵有 n^2 &lt;= 2.5e5 个静态元素，先把它们按权值升序排好后，在整体二分中只需维护元素数组的下标区间 [pl, pr]，避免反复拷贝 n^2 个格子。",
    ],
    idea=[
        "将矩阵所有 n^2 个格子存为 (val, x, y) 并按 val 升序排序；同时收集去重后的权值表 vals[1..U]（或直接二分排好序的格子权值）。",
        "底层用二维树状数组维护当前激活格子的数量：单点加 (x, y, +1) 与二维前缀和容斥 sum(x2, y2) - sum(x1 - 1, y2) - sum(x2, y1 - 1) + sum(x1 - 1, y1 - 1)，单次操作 O(log^2 n)。",
        "整体二分 solve(vl, vr, pl, pr, ql, qr)：先在已排好序的格子区间 [pl, pr] 中找到最后一个权值 &lt;= vals[mid] 的位置 pm，把格子 [pl, pm] 全部加入二维 BIT；扫描询问 [ql, qr] 按子矩阵内已激活个数 cnt 与 k 的大小分流到 q1/q2；最后撤销格子 [pl, pm] 并分别递归左右两半。总复杂度 O((n^2 + q) log^2 n log(n^2))。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 505;
const int MAXQ = 60005;

struct Cell {
    int v, x, y;
    bool operator<(const Cell& o) const { return v < o.v; }
};

struct Query {
    int x1, y1, x2, y2, k, id;
};

int n, q, bit[MAXN][MAXN], ans[MAXQ];
Cell cells[MAXN * MAXN];
Query qs[MAXQ], q1[MAXQ], q2[MAXQ];
vector<int> vals;

inline void add2d(int x, int y, int d) {
    for (int i = x; i <= n; i += i & -i)
        for (int j = y; j <= n; j += j & -j)
            bit[i][j] += d;
}

inline int sum2d(int x, int y) {
    int s = 0;
    for (int i = x; i > 0; i -= i & -i)
        for (int j = y; j > 0; j -= j & -j)
            s += bit[i][j];
    return s;
}

inline int query2d(int x1, int y1, int x2, int y2) {
    return sum2d(x2, y2) - sum2d(x1 - 1, y2) - sum2d(x2, y1 - 1) + sum2d(x1 - 1, y1 - 1);
}

void solve(int vl, int vr, int pl, int pr, int ql, int qr) {
    if (ql > qr) return;
    if (vl == vr) {
        for (int i = ql; i <= qr; ++i) ans[qs[i].id] = vals[vl - 1];
        return;
    }
    int mid = (vl + vr) >> 1;
    int lim = vals[mid - 1];
    int pm = pl - 1;
    while (pm + 1 <= pr && cells[pm + 1].v <= lim) {
        ++pm;
        add2d(cells[pm].x, cells[pm].y, 1);
    }
    int c1 = 0, c2 = 0;
    for (int i = ql; i <= qr; ++i) {
        int cnt = query2d(qs[i].x1, qs[i].y1, qs[i].x2, qs[i].y2);
        if (cnt >= qs[i].k) {
            q1[++c1] = qs[i];
        } else {
            qs[i].k -= cnt;
            q2[++c2] = qs[i];
        }
    }
    for (int i = pl; i <= pm; ++i) add2d(cells[i].x, cells[i].y, -1);
    for (int i = 1; i <= c1; ++i) qs[ql + i - 1] = q1[i];
    for (int i = 1; i <= c2; ++i) qs[ql + c1 + i - 1] = q2[i];
    solve(vl, mid, pl, pm, ql, ql + c1 - 1);
    solve(mid + 1, vr, pm + 1, pr, ql + c1, qr);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> q)) return 0;
    int cnt = 0;
    vals.reserve(n * n);
    for (int i = 1; i <= n; ++i) {
        for (int j = 1; j <= n; ++j) {
            int v;
            cin >> v;
            cells[++cnt] = {v, i, j};
            vals.push_back(v);
        }
    }
    sort(cells + 1, cells + cnt + 1);
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    for (int i = 1; i <= q; ++i) {
        cin >> qs[i].x1 >> qs[i].y1 >> qs[i].x2 >> qs[i].y2 >> qs[i].k;
        qs[i].id = i;
    }
    solve(1, (int)vals.size(), 1, cnt, 1, q);
    for (int i = 1; i <= q; ++i) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("while (pm + 1 <= pr && cells[pm + 1].v <= lim)", "利用格子已按权值排好序的性质，线性切出左半值域对应的连续下标段 [pl, pm]，省去拷贝 n^2 个元素。"),
        ("sum2d(x2, y2) - sum2d(x1 - 1, y2) - sum2d(x2, y1 - 1) + sum2d(x1 - 1, y1 - 1)", "二维前缀和容斥查询子矩阵内已激活格子总数。"),
        ("for (int i = pl; i <= pm; ++i) add2d(..., -1);", "只撤销本层加入的格子，严格守住整体二分不 memset 的铁律。"),
    ],
    pitfalls=[
        "二维树状数组内层循环变量 j 必须每次重置为 y，若误写成外层 i 会导致死循环或答案全错。",
        "矩阵元素值可能重复，切分 `cells` 时务必按 `vals[mid - 1]` 切分，而不能简单取 `(pl + pr) / 2`，否则相等的权值会被拆到左右两侧导致计数错误。",
    ],
)

# ---------------------------------------------------------------- 挑战题 2：P4602
CH2 = CH(
    "[CTSC2018] 混合果汁", "P4602", "省选/NOI-",
    "https://www.luogu.com.cn/problem/P4602",
    [P("商店有 n 种果汁，第 i 种美味度为 d_i、每升单价为 p_i、最多可买 l_i 升（1 &lt;= n, m, d_i, p_i, l_i &lt;= 1e5）。混合果汁的美味度等于所用果汁美味度的最小值。有 m 位顾客，第 j 位预算最多 g_j 元、至少要喝 L_j 升（1 &lt;= g_j, L_j &lt;= 1e18）。对每位顾客求能买到的最大混合美味度，若买不够或预算不足则输出 -1。")],
    sample="输入：\n3 4\n1 3 5\n2 1 3\n3 2 5\n6 3\n5 3\n10 10\n20 10\n\n输出：\n3\n2\n-1\n1",
    hint=[
        "把果汁按美味度 d_i 从大到小排序。若允许使用前 mid 种果汁，要凑够 L 升且花费最少，贪心策略显然是什么？",
        "用权值线段树以下标 p_i（单价）维护区间总升数和总花费，就能在 O(log P) 内求出凑够 L 升的最小花费；结合「进入 solve(vl, vr) 时前 vl - 1 种果汁已在线段树中」的不变量，可以免去重置。",
    ],
    idea=[
        "将 n 种果汁按 d_i 降序排列，并增设第 n + 1 种哨兵果汁代表无解（输出 -1）。对顾客来说，可选前缀长度越长，能凑出的最小花费单调不增，具备可二分性。",
        "以单价 p in [1, 1e5] 为下标建立权值线段树，每个节点维护该单价区间的可用总升数 sumL 与总费用 sumC。查询买够 L 升的最小花费时在线段树上二分：若左子树总升数 &gt;= L 则只走左子树，否则全买左子树并在右子树继续买 L - leftL 升。",
        "整体二分 solve(vl, vr, ql, qr) 维持不变量「进入前，果汁 1..vl-1 已经插入线段树」：本层先插入果汁 vl..mid，此时线段树恰含 1..mid；对每个顾客检查是否总升数 &gt;= L 且最小花费 &lt;= g，满足进 q1（[vl, mid]），不满足进 q2（[mid+1, vr]）；接着直接递归右半（此时树内恰为 1..mid，完美匹配右子树不变量！），再撤销果汁 vl..mid，最后递归左半（树内恢复为 1..vl-1）。总复杂度 O((n + m) log n log P)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXP = 100000;

struct Juice {
    int d, p;
    long long l;
    bool operator<(const Juice& o) const { return d > o.d; }
};

struct Query {
    long long g, L;
    int id;
};

int n, m, ans[MAXN];
Juice ju[MAXN];
Query qs[MAXN], q1[MAXN], q2[MAXN];
long long trL[MAXP * 4 + 5], trC[MAXP * 4 + 5];

void update(int u, int l, int r, int pos, long long dl) {
    trL[u] += dl;
    trC[u] += dl * pos;
    if (l == r) return;
    int mid = (l + r) >> 1;
    if (pos <= mid) update(u << 1, l, mid, pos, dl);
    else update(u << 1 | 1, mid + 1, r, pos, dl);
}

long long minCost(int u, int l, int r, long long need) {
    if (l == r) return need * l;
    int mid = (l + r) >> 1;
    if (trL[u << 1] >= need) return minCost(u << 1, l, mid, need);
    return trC[u << 1] + minCost(u << 1 | 1, mid + 1, r, need - trL[u << 1]);
}

void solve(int vl, int vr, int ql, int qr) {
    if (ql > qr) return;
    if (vl == vr) {
        int res = (vl > n ? -1 : ju[vl].d);
        for (int i = ql; i <= qr; ++i) ans[qs[i].id] = res;
        return;
    }
    int mid = (vl + vr) >> 1;
    for (int i = vl; i <= mid; ++i) update(1, 1, MAXP, ju[i].p, ju[i].l);

    int c1 = 0, c2 = 0;
    for (int i = ql; i <= qr; ++i) {
        if (trL[1] >= qs[i].L && minCost(1, 1, MAXP, qs[i].L) <= qs[i].g) {
            q1[++c1] = qs[i];
        } else {
            q2[++c2] = qs[i];
        }
    }
    for (int i = 1; i <= c1; ++i) qs[ql + i - 1] = q1[i];
    for (int i = 1; i <= c2; ++i) qs[ql + c1 + i - 1] = q2[i];

    // 先递归右半（此时 1..mid 已在线段树中）
    solve(mid + 1, vr, ql + c1, qr);
    // 撤销 vl..mid，恢复 1..vl-1，再递归左半
    for (int i = vl; i <= mid; ++i) update(1, 1, MAXP, ju[i].p, -ju[i].l);
    solve(vl, mid, ql, ql + c1 - 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) cin >> ju[i].d >> ju[i].p >> ju[i].l;
    sort(ju + 1, ju + n + 1);
    for (int i = 1; i <= m; ++i) {
        cin >> qs[i].g >> qs[i].L;
        qs[i].id = i;
    }
    solve(1, n + 1, 1, m);
    for (int i = 1; i <= m; ++i) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("if (trL[1] >= qs[i].L && minCost(...) <= qs[i].g)", "先检查总升数是否 &gt;= L，既避免了不够买时的越界，又保证进入 minCost 时 need &lt;= trL[1] &lt;= 1e10，乘以单价 p &lt;= 1e5 至多 1e15，彻底杜绝 long long 溢出。"),
        ("solve(mid + 1, vr, ...); 撤销 vl..mid; solve(vl, mid, ...);", "利用「右先左后」的递归顺序维护前缀不变量，让无法按元素独立扣除贡献的贪心前缀模型也能跑整体二分。"),
    ],
    pitfalls=[
        "顾客要求的 L_j 可达 1e18，若不先判断 `trL[1] >= qs[i].L` 就直接进入 `minCost`，叶节点计算 `need * l` 时会立刻发生 long long 溢出。",
        "本题不能把「不满足」的顾客减去左半升数再进右子树，因为右子树新加入的果汁可能更便宜，会替代左半里较贵的果汁；因此必须使用前缀不变量（右先左后）而非贡献扣除。",
    ],
)

LESSONS = [LESSON(
    113, "整体二分",
    "把多个相互独立的二分答案询问打包同步分治，配合树状数组或权值线段树逐层分流与精确撤销，在 O((n + q) log n log V) 内解决离线第 k 小与阈值时刻问题。",
    80, ["整体二分", "离线分治", "动态第k小"], "省选-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 整体二分", "《算法竞赛进阶指南》· 分治与整体二分", "2013 国家集训队论文 · 许昊然《浅谈数据结构题的几个非经典解法》"],
)]
