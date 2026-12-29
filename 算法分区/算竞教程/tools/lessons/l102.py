# -*- coding: utf-8 -*-
"""第 102 节 · 多维树状数组与二维线段树"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P(
    "第 95 节的一维树状数组和第 96 节的一维线段树面向一维序列；当查询与修改铺开到二维矩阵或三维网格（子矩阵加、子矩阵和、子矩阵最值）时，需要把这两种结构向高维拓展。"
))
SEC.append(P(
    "本节分为两大主题：<b>多维树状数组</b>（双层 lowbit 嵌套与二维差分四项展开实现子矩阵加/求和）与<b>二维线段树</b>（行线段树套列线段树 + 标记永久化维护子矩阵最值）；"
    "并在文末点明静态二维结构的<b>空间墙</b>——坐标达到 10<sup>6</sup> 级时须改用离线 CDQ 分治或树套树降维。"
))
SEC.append(Q("树状数组靠双层独立 lowbit 循环自然升维，二维线段树则靠「标记永久化」绕开 pushdown 退化陷阱。"))

# ==================================================================
# 主题一：多维树状数组与二维差分
# ==================================================================
SEC.append(INTRO(
    "多维树状数组：双层 lowbit 嵌套与二维差分四项展开",
    what=[P("将一维树状数组向正交维度直接嵌套：二维树状数组节点 <code>c[x][y]</code> 管辖右下角子矩形 <code>(x - lowbit(x), x] × (y - lowbit(y), y]</code>；叠加二维差分后，维护 4 棵二维树状数组即可支持子矩阵区间加与子矩阵求和。")],
    can=[L([
        "单点修改 + 子矩阵求和：1 棵二维树状数组 + 二维容斥，单次 O(log n log m)；",
        "子矩阵加 + 子矩阵求和：4 棵二维树状数组，单次 O(log n log m)，适用于 n, m ≤ 2048；",
        "可自然推广至 k 维（k 层 lowbit 嵌套），但容斥与树数量均按 2<sup>k</sup> 增长。",
    ])],
    frame=[
        C("void add(int x, int y, int v) {\n"
          "    for (int i = x; i <= n; i += i & -i)\n"
          "        for (int j = y; j <= m; j += j & -j)\n"
          "            c[i][j] += v;\n"
          "}\n"
          "long long sum(int x, int y) {\n"
          "    long long res = 0;\n"
          "    for (int i = x; i > 0; i -= i & -i)\n"
          "        for (int j = y; j > 0; j -= j & -j)\n"
          "            res += c[i][j];\n"
          "    return res;\n"
          "}", "二维树状数组基础骨架（单点改 + 前缀和）"),
        T(["树状数组编号", "单点存入值", "查询前缀 (x, y) 时的系数"], [
            ["t1[i][j]", "d[i][j]", "+(x + 1) * (y + 1)"],
            ["t2[i][j]", "i * d[i][j]", "-(y + 1)"],
            ["t3[i][j]", "j * d[i][j]", "-(x + 1)"],
            ["t4[i][j]", "i * j * d[i][j]", "+1"],
        ]),
    ],
    cover="覆盖：二维 lowbit 骨架 / 4 棵差分树表 / 高维推广边界",
    think=[
        ("如果在二维树状数组的 add(x, y, v) 里，把内层循环写成了 for (int j = y; j <= m; j += j & -j) 但把 y 变量在循环中直接修改了，会发生什么？",
         "结论：外层循环进入第二轮后，内层循环的起点 y 已经超过 m，后续整行全部漏改导致严重 WA。理由：二维更新必须用独立的循环变量 i 和 j（不能直接改形参 x、y），因为外层 i 每跳一次，内层 j 都必须从原始的 y 重新开始向上跳 lowbit。常见错路：习惯了一维树状数组里直接写 while (x <= n) { c[x] += v; x += x & -x; }，搬到二维写成双 while 循环且忘了重置内层变量。"),
        ("能否把二维树状数组进一步推广到三维（比如维护 n × m × h 立方体区域和）？复杂度和空间代价如何？",
         "结论：完全可以，但空间与查询常数会按 2^k 急剧膨胀。理由：三维单点改+子立方体和只需三层 lowbit 嵌套，单次 O(log n log m log h)，容斥需要 2^3 = 8 次前缀查询；若要支持三维区间加+区间和，则 (x+1-i)(y+1-j)(z+1-k) 展开需要 2^3 = 8 棵三维树状数组，空间达 8nmh，通常只在 n, m, h <= 100 的小网格内可行。常见错路：对 500×500×500 强开三维树状数组导致直接 MLE。"),
    ],
))

SEC.append(DERIVE(
    "二维差分如何拆成 4 棵二维树状数组",
    [P("问题：如何同时在 O(log n log m) 内支持「子矩阵整体加 Δ」与「子矩阵求和」，而不退化为 O(nm) 暴力扫描？")],
    [("第一步：二维差分把子矩阵加转为 4 角单点修改",
      [P("定义差分矩阵 <code>d[i][j]</code> 使 <code>a[x][y] = Σ<sub>i≤x, j≤y</sub> d[i][j]</code>。对子矩阵 <code>[a, c] × [b, d]</code> 全体加 Δ，只需修改 4 个角点：<code>(a,b)+Δ</code>、<code>(a,d+1)-Δ</code>、<code>(c+1,b)-Δ</code>、<code>(c+1,d+1)+Δ</code>。"),
       DIAG("matrix", cap="对子矩阵 [2,3]×[2,3] 全体加 +5 时，二维差分矩阵 d 的 4 角修改位置",
            head_row=["1", "2", "3", "4"], head_col=["1", "2", "3", "4"],
            rows=[
                ["0", "0", "0", "0"],
                ["0", "+5", "0", "-5"],
                ["0", "0", "0", "0"],
                ["0", "-5", "0", "+5"],
            ], hl=[(1, 1), (1, 3), (3, 1), (3, 3)],
            note="修改 (a,b)+Δ、(a,d+1)-Δ、(c+1,b)-Δ、(c+1,d+1)+Δ，二维前缀和精确还原矩形区域！")],
      [P("验证：任意格子 (x, y) 的左上角差分和在 2 ≤ x ≤ 3 且 2 ≤ y ≤ 3 内恰好为 +5，其余位置全部抵消为 0。")]),
     ("第二步：交换求和顺序，把前缀和展开成与 (x, y) 分离的 4 项",
      [P("求前缀和 <code>S(x, y) = Σ<sub>p≤x, q≤y</sub> a[p][q]</code> 时，每个差分点 <code>d[i][j]</code>（i ≤ x, j ≤ y）被覆盖了 <code>(x + 1 - i)(y + 1 - j)</code> 次，展开得："
         "<code>S(x, y) = (x+1)(y+1)Σd - (y+1)Σi·d - (x+1)Σj·d + Σi·j·d</code>，分别用 4 棵二维树状数组维护即可。")],
      [P("验证：在 (2, 3) 单点加 5 后查 <code>S(2, 3)</code>：<code>3·4·5 - 4·10 - 3·15 + 30 = 60 - 40 - 45 + 30 = 5</code>，精确吻合。")])],
    [P("结论：用 4 棵二维树状数组同步维护 <code>d, i·d, j·d, i·j·d</code>，即可在严格 O(log n log m) 内完成子矩阵修改与容斥求和。")],
    cover="覆盖：二维差分 4 角修改 / 4 项展开推导",
))

SEC.append(WALK(
    "二维树状数组标准落地：子矩阵加与子矩阵求和",
    [P('例题 · 上帝造题的七分钟 · <a href="https://www.luogu.com.cn/problem/P4514" target="_blank" rel="noopener">洛谷 P4514</a> <span class="badge diff">省选/NOI-</span> —— 初始全 0 的 n × m 矩阵（n, m ≤ 2048），支持子矩阵加 <code>L a b c d delta</code> 与子矩阵求和 <code>k a b c d</code>，保证全程不超 32 位 <code>int</code>。'),
     C("输入：\nX 4 4\nL 1 1 3 3 2\nL 2 2 4 4 1\nk 2 2 3 3\n\n输出：\n12", "样例")],
    [("① 4 棵 int 二维树状数组与双层 lowbit 更新",
      [P("4 棵 2055 × 2055 的 <code>int</code> 数组约占 67 MB（若开 <code>long long</code> 达 134 MB 会超 128 MB 限制）。在 <code>add_pt</code> 中先算出 <code>x*v, y*v, x*y*v</code> 再写入双层循环。"),
       C("void add_pt(int x, int y, int v) {\n"
         "    int xv = x * v, yv = y * v, xyv = x * y * v;\n"
         "    for (int i = x; i <= n; i += i & -i)\n"
         "        for (int j = y; j <= m; j += j & -j) {\n"
         "            t1[i][j] += v;   t2[i][j] += xv;\n"
         "            t3[i][j] += yv;  t4[i][j] += xyv;\n"
         "        }\n"
         "}", "四棵树状数组同步单点更新"),
       DIAG("flow", cap="二维差分树状数组更新与查询执行流程", items=[
           "读入操作字符：'L'（子矩阵加）或 'k'（子矩阵求和）",
           {"q": "是子矩阵加 L a b c d delta？", "yes": "对 4 角 (a,b)+Δ, (a,d+1)-Δ, (c+1,b)-Δ, (c+1,d+1)+Δ 调用 add_pt", "no": "调用 4 次前缀和 pref 容斥求矩形和"},
           {"c": "i <= n; i += i & -i / j <= m; j += j & -j", "t": "add_pt 用双层 lowbit 同步维护 d, x*d, y*d, x*y*d"},
           {"c": "(x+1)*(y+1)*s1 - (y+1)*s2 - (x+1)*s3 + s4", "t": "pref(x, y) 汇总 4 棵树状数组的前缀和并返回"},
       ])],
      [P("存入的权重必须是原始差分点坐标 <code>x, y</code>，绝不能误写成循环变量 <code>i, j</code>。")]),
     ("② 矩形加与循环外一次乘加的前缀查询",
      [P("在 <code>pref(x, y)</code> 内层循环分别累加 <code>s1..s4</code>，出循环后再做一次乘加运算，减少常数且更清晰；<code>c + 1, d + 1</code> 越界会被 <code>i &lt;= n</code> 自然忽略。"),
       C("void add_rect(int a, int b, int c, int d, int v) {\n"
         "    add_pt(a, b, v);         add_pt(a, d + 1, -v);\n"
         "    add_pt(c + 1, b, -v);    add_pt(c + 1, d + 1, v);\n"
         "}\n"
         "int pref(int x, int y) {\n"
         "    int s1 = 0, s2 = 0, s3 = 0, s4 = 0;\n"
         "    for (int i = x; i > 0; i -= i & -i)\n"
         "        for (int j = y; j > 0; j -= j & -j) {\n"
         "            s1 += t1[i][j]; s2 += t2[i][j];\n"
         "            s3 += t3[i][j]; s4 += t4[i][j];\n"
         "        }\n"
         "    return (x + 1) * (y + 1) * s1 - (y + 1) * s2 - (x + 1) * s3 + s4;\n"
         "}", "子矩阵修改与前缀求和")],
      [P("将乘法提到循环外，可把每步 3 次乘法降为单次查询总计 3 次乘法；<code>x == 0 || y == 0</code> 时循环不执行自动返回 0。")]),
     ("③ 完整程序",
      [P("可直接提交通过洛谷 P4514 的完整 C++17 代码："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 2055;
int n, m;
int t1[MAXN][MAXN], t2[MAXN][MAXN], t3[MAXN][MAXN], t4[MAXN][MAXN];

void add_pt(int x, int y, int v) {
    int xv = x * v, yv = y * v, xyv = x * y * v;
    for (int i = x; i <= n; i += i & -i) {
        for (int j = y; j <= m; j += j & -j) {
            t1[i][j] += v;
            t2[i][j] += xv;
            t3[i][j] += yv;
            t4[i][j] += xyv;
        }
    }
}

void add_rect(int a, int b, int c, int d, int v) {
    add_pt(a, b, v);
    add_pt(a, d + 1, -v);
    add_pt(c + 1, b, -v);
    add_pt(c + 1, d + 1, v);
}

int pref(int x, int y) {
    int s1 = 0, s2 = 0, s3 = 0, s4 = 0;
    for (int i = x; i > 0; i -= i & -i) {
        for (int j = y; j > 0; j -= j & -j) {
            s1 += t1[i][j];
            s2 += t2[i][j];
            s3 += t3[i][j];
            s4 += t4[i][j];
        }
    }
    return (x + 1) * (y + 1) * s1 - (y + 1) * s2 - (x + 1) * s3 + s4;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    char op;
    if (!(cin >> op >> n >> m)) return 0;
    while (cin >> op) {
        if (op == 'L') {
            int a, b, c, d, delta;
            cin >> a >> b >> c >> d >> delta;
            add_rect(a, b, c, d, delta);
        } else {
            int a, b, c, d;
            cin >> a >> b >> c >> d;
            int ans = pref(c, d) - pref(a - 1, d) - pref(c, b - 1) + pref(a - 1, b - 1);
            cout << ans << '\n';
        }
    }
    return 0;
}''', "洛谷 P4514 上帝造题的七分钟 完整代码")],
      [P("单次矩形加/查询均约 4 × 11 × 11 ≈ 484 次操作，总空间约 67 MB。样例 [2,3]×[2,3] 内 4 格均为 2 + 1 = 3，总和 12。")])],
    [P("竞赛用法：只要 n, m ≤ 2048 且操作为子矩阵加减与求和，二维树状数组在代码量、时间与空间上全方位优于二维线段树；注意查询命令字符 <code>k</code> 是小写。")],
    cover="覆盖：洛谷 P4514 / 二维差分 + 4 棵二维树状数组",
    tags=["模型：二维树状数组", "O(q log n log m)", "坑：x*v 误写 i*v 与 MLE"],
    think=[
        ("在 add_pt(x, y, v) 中，为什么如果把 t2[i][j] += x * v 误写成了 t2[i][j] += i * v，样例 1×1 单点改可能还能碰巧对，但大矩阵必错？",
         "结论：i 是树状数组向上爬 lowbit 的祖先下标而非差分点本身的坐标 x，写错会导致差分点在不同祖先处带上了错误的权重。理由：公式里 t2 维护的是 sum_{p<=x, q<=y} p * d[p][q]，每个差分值 d[x][y] 绑定的权重是它自己的固定行号 x，无论它在树状数组里被累加到哪个更高层的管辖块 (i, j) 里，权重必须始终保持为 x。常见错路：在双层循环里顺手敲成 i * v 和 j * v，极难肉眼查出。"),
    ],
))

# ==================================================================
# 主题二：二维线段树（树套树 + 标记永久化）
# ==================================================================
SEC.append(INTRO(
    "二维线段树：行树套列树与 mx / tag 标记永久化",
    what=[P("外层是一棵维护行区间 <code>[1, D]</code> 的线段树，每个行节点 <code>p</code> 内部同时挂载两棵维护列区间 <code>[1, S]</code> 的内层线段树：<code>mxX[p]</code>（所有与该行区间相交修改的最大值）与 <code>tagX[p]</code>（所有完全覆盖该行区间修改的最大值）。")],
    can=[L([
        "支持无逆元且满足交换律/结合律的二维区间操作（如子矩阵整体取 max 与查 max）；",
        "无需 <code>pushdown</code>，单次二维修改与查询均为严格 O(log D log S)；",
        "适合 D, S ≤ 1000 的静态稠密网格（精准开 2050 节点池约 67 MB）。",
    ])],
    frame=[
        DIAG("btree", cap="二维线段树外层行树结构：每个行节点同时挂载 mx 与 tag 两棵内层列树", root={
            "t": "行[1,4] mx+tag", "kids": [
                {"t": "行[1,2] mx+tag", "kids": [
                    {"t": "行[1,1]"},
                    {"t": "行[2,2]"},
                ]},
                {"t": "行[3,4] mx+tag", "kids": [
                    {"t": "行[3,3]"},
                    {"t": "行[4,4]"},
                ]},
            ]}, note="修改沿途更新所有经过行节点的 mx，在完全覆盖的行节点更新 tag 后停止；查询沿途累加经过行节点的 tag，在完全覆盖的行节点读 mx 后停止！"),
        T(["维度与操作", "经过节点（部分相交）", "终止节点（完全覆盖）"], [
            ["修改 modifyX / modifyY", "更新 mx（记录子树内所有相交修改）", "更新 mx 与 tag 后直接返回"],
            ["查询 queryX / queryY", "用 tag 更新答案并继续向下递归", "直接返回 mx，不再向下递归"],
        ]),
    ],
    cover="覆盖：行树套列树结构 / mx 与 tag 双轨接口 / 内存上界",
    think=[
        ("为什么对于 D <= 1000 的静态二维线段树，节点数组上限开 2050 就够用而不是必须开 4000？",
         "结论：对长度为 1000 的区间建堆式二叉树，最大节点编号严格不超过 2047，因此开 2050 就能把内存从 128 MB 压缩到约 67 MB。理由：1000 位于 2^9 = 512 与 2^10 = 1024 之间，二叉树前 10 层（根为第 0 层）满载节点编号 1..1023，其中第 9 层有 1000 - 512 = 488 个长度为 2 的区间需要再拆出 1 层叶子，叶子最大编号至多为 2 * 1023 + 1 = 2047。常见错路：盲目按 4 * 1000 开二维数组导致 4 * 4000 * 4000 * 4 B = 256 MB 直接 MLE。"),
    ],
))

SEC.append(DERIVE(
    "二维线段树为何不能普通 pushdown：标记永久化正确性",
    [P("问题：面对子矩阵取 max 与查 max，为何一维线段树的常规懒标记下传会在二维直接失效？双内层树 <code>mx + tag</code> 凭什么保证不重不漏？")],
    [("第一步：常规 pushdown 在二维退化为 O(S log D)",
      [P("外层节点 <code>p</code> 上积累的修改作用在各自不同的列子区间 <code>[y1, y2]</code> 上，无法用单个标量代表整棵内层树的懒标记；若强行将外层整棵内层树下推给左右儿子，单次 <code>pushdown</code> 需遍历 O(S) 个列节点，复杂度瞬间退化为 O(S log D)。")],
      [P("验证：二维区间的两维是笛卡尔积，外层标记本身是一棵列线段树，故常规下传彻底失效。")]),
     ("第二步：mx + tag 双轨标记永久化的相交全覆盖证明",
      [P("对任意修改行区间 <code>U</code> 与查询行区间 <code>Q</code>，只要二者相交，在行线段树递归分解中必满足其一：① <code>Q</code> 的某个终止节点是 <code>U</code> 某条修改路径的祖先（<code>U</code> 曾更新该节点 <code>mx</code>，<code>Q</code> 读 <code>mx</code> 命中）；② <code>U</code> 的某个终止节点是 <code>Q</code> 某条查询路径的祖先（<code>U</code> 曾更新该节点 <code>tag</code>，<code>Q</code> 沿途读 <code>tag</code> 命中）。")],
      [P("验证：因为取 max 满足交换律与结合律，内层列树沿用完全对称的 <code>mx + tag</code> 规则，全程无 <code>pushdown</code>，时间严格 O(log D log S)。")])],
    [P("结论：外层与内层对称采用「<code>mx</code>（相交汇总）+ <code>tag</code>（全覆盖永久标记）」双轨维护，是二维线段树保持 O(log D log S) 的标准范式。")],
    cover="覆盖：二维 pushdown 退化原因 / 双轨永久化证明",
    think=[
        ("二维线段树的标记永久化能否直接处理「任意值区间覆盖赋值（把子矩阵全部改成新值 v，v 可能比旧值小）」？",
         "结论：不能直接用简单标记永久化处理可大可小的覆盖赋值，因为它不满足交换律。理由：取 max 或加法无论外层 tag 和内层子节点操作先后顺序如何，合并结果都一样；但覆盖赋值必须分清「外层祖先的 tag 更新」还是「内层子树里的覆盖更新」谁发生的时间更晚。如果要做任意覆盖，必须给每个 tag 附带时间戳并在查询时取时间戳最新者，或者改用四分树/分块。常见错路：以为标记永久化能套一切区间操作，遇到可减小的区间覆盖直接 WA。"),
    ],
))

SEC.append(WALK(
    "用法 · 二维线段树与标记永久化（子矩阵取 max / 查 max）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3437" target="_blank" rel="noopener">洛谷 P3437 [POI 2006] TET-Tetris 3D</a> <span class="badge diff">省选/NOI-</span> —— D × S 地面（D, S ≤ 1000）依次掉落 N ≤ 20000 个底面投影为 [x, x+d] × [y, y+s]、高 w 的方块，将投影区整体抬升至区域原最高点 h<sub>0</sub> + w，求最终最高高度。'),
     C("输入：\n7 5 4\n4 3 2 0 0\n3 3 1 3 0\n7 1 2 0 3\n2 3 3 2 2\n\n输出：\n6", "样例")],
    [("① 封装内层列线段树 SegY",
      [P("将 0-based 几何投影转为 1-based 单位格 <code>[x + 1, x + d] × [y + 1, y + s]</code>，内层 <code>SegY</code> 仅维护 <code>mx</code> 与 <code>tag</code>。"),
       C("const int MAXM = 2050;\n"
         "struct SegY {\n"
         "    int mx[MAXM], tag[MAXM];\n"
         "    void modify(int p, int l, int r, int ql, int qr, int v) {\n"
         "        mx[p] = max(mx[p], v);\n"
         "        if (ql <= l && r <= qr) { tag[p] = max(tag[p], v); return; }\n"
         "        int mid = (l + r) >> 1;\n"
         "        if (ql <= mid) modify(p << 1, l, mid, ql, qr, v);\n"
         "        if (qr > mid)  modify(p << 1 | 1, mid + 1, r, ql, qr, v);\n"
         "    }\n"
         "    int query(int p, int l, int r, int ql, int qr) const {\n"
         "        if (ql <= l && r <= qr) return mx[p];\n"
         "        int res = tag[p], mid = (l + r) >> 1;\n"
         "        if (ql <= mid) res = max(res, query(p << 1, l, mid, ql, qr));\n"
         "        if (qr > mid)  res = max(res, query(p << 1 | 1, mid + 1, r, ql, qr));\n"
         "        return res;\n"
         "    }\n"
         "};", "内层列线段树封装")],
      [P("因为新高度 <code>h0 + w</code> 严格大于该区域原先所有高度，覆写完全等价于单调取 <code>max</code>，天然适用标记永久化。")]),
     ("② 外层行线段树对称嵌套调用",
      [P("把外层的整型数值替换成 <code>SegY</code> 树对象，修改/查询分别调用内层 <code>mxX[p]</code> 与 <code>tagX[p]</code>。"),
       C("SegY mxX[MAXM], tagX[MAXM];\n\n"
         "void modifyX(int p, int l, int r, int x1, int x2, int y1, int y2, int v) {\n"
         "    mxX[p].modify(1, 1, S, y1, y2, v);\n"
         "    if (x1 <= l && r <= x2) { tagX[p].modify(1, 1, S, y1, y2, v); return; }\n"
         "    int mid = (l + r) >> 1;\n"
         "    if (x1 <= mid) modifyX(p << 1, l, mid, x1, x2, y1, y2, v);\n"
         "    if (x2 > mid)  modifyX(p << 1 | 1, mid + 1, r, x1, x2, y1, y2, v);\n"
         "}", "外层行线段树修改")],
      [P("外层与内层代码结构高度对称，每经过一层最多访问 O(log D) 个行节点、每个行节点访问 O(log S) 个列节点。")]),
     ("③ 完整程序",
      [P("空间精准控制在 67 MB、可直接提交通过洛谷 P3437 的完整 C++17 代码："),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXM = 2050; // D, S <= 1000 时堆式线段树最大编号 <= 2047
int D, S, N;

struct SegY {
    int mx[MAXM], tag[MAXM];

    void modify(int p, int l, int r, int ql, int qr, int v) {
        mx[p] = max(mx[p], v);
        if (ql <= l && r <= qr) {
            tag[p] = max(tag[p], v);
            return;
        }
        int mid = (l + r) >> 1;
        if (ql <= mid) modify(p << 1, l, mid, ql, qr, v);
        if (qr > mid)  modify(p << 1 | 1, mid + 1, r, ql, qr, v);
    }

    int query(int p, int l, int r, int ql, int qr) const {
        if (ql <= l && r <= qr) return mx[p];
        int res = tag[p], mid = (l + r) >> 1;
        if (ql <= mid) res = max(res, query(p << 1, l, mid, ql, qr));
        if (qr > mid)  res = max(res, query(p << 1 | 1, mid + 1, r, ql, qr));
        return res;
    }
};

SegY mxX[MAXM], tagX[MAXM];

void modifyX(int p, int l, int r, int x1, int x2, int y1, int y2, int v) {
    mxX[p].modify(1, 1, S, y1, y2, v);
    if (x1 <= l && r <= x2) {
        tagX[p].modify(1, 1, S, y1, y2, v);
        return;
    }
    int mid = (l + r) >> 1;
    if (x1 <= mid) modifyX(p << 1, l, mid, x1, x2, y1, y2, v);
    if (x2 > mid)  modifyX(p << 1 | 1, mid + 1, r, x1, x2, y1, y2, v);
}

int queryX(int p, int l, int r, int x1, int x2, int y1, int y2) {
    if (x1 <= l && r <= x2) return mxX[p].query(1, 1, S, y1, y2);
    int res = tagX[p].query(1, 1, S, y1, y2);
    int mid = (l + r) >> 1;
    if (x1 <= mid) res = max(res, queryX(p << 1, l, mid, x1, x2, y1, y2));
    if (x2 > mid)  res = max(res, queryX(p << 1 | 1, mid + 1, r, x1, x2, y1, y2));
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> D >> S >> N)) return 0;
    for (int i = 0; i < N; ++i) {
        int d, s, w, x, y;
        cin >> d >> s >> w >> x >> y;
        int x1 = x + 1, x2 = x + d;
        int y1 = y + 1, y2 = y + s;
        int h0 = queryX(1, 1, D, x1, x2, y1, y2);
        modifyX(1, 1, D, x1, x2, y1, y2, h0 + w);
    }
    cout << queryX(1, 1, D, 1, D, 1, S) << '\n';
    return 0;
}''', "洛谷 P3437 二维线段树完整代码")],
      [P("总时间 O(N log D log S) ≈ 2 × 10<sup>6</sup> 次节点访问，空间 4 × 2050 × 2050 × 4 B ≈ 67 MB。")])],
    [P("竞赛用法：维护二维子矩阵最值且网格在 1000 × 1000 内首选标记永久化二维线段树；若坐标扩至 10<sup>5</sup> 以上，改用 KD-Tree（第 110 节）或离线 CDQ 分治降维。")],
    cover="覆盖：二维线段树标记永久化 / 洛谷 P3437",
    tags=["模型：二维线段树", "O(N log D log S)", "坑：空间 2050 与坐标+1"],
    think=[
        ("在 P3437 中，如果把底面坐标 [x, x + d] 错当成了包含 d + 1 个点 [x + 1, x + d + 1]，会导致什么逻辑错误？",
         "结论：两个原本相邻紧贴、在边界上不重叠的方块会被误判成重叠，进而把后落的方块错误叠在前一个方块上面。理由：题目给的是连续几何投影，底面长 d 的方块覆盖 [x, x + d] 这 d 个单位格子（1-based 编号即 x+1 到 x+d），例如 [0, 3] 和 [3, 5] 分别占格子 1..3 和 4..5，彼此相邻而不重叠；若误转成 [1, 4] 和 [4, 6]，第 4 格就会被误认为碰撞。常见错路：没区分「格点坐标」与「单位方格」，直接把端点平移 +1 写成闭区间 [x+1, x+d+1]。"),
    ],
))

# 对比图
SEC.append(DIAG("compare", cap="二维区域维护三大方案选型对照",
                left=("静态二维结构（坐标 <= 2000）", [
                    "子矩阵加 / 矩形和：优先二维树状数组（4 棵，约 67 MB）",
                    "子矩阵取 max / 查 max：用标记永久化二维线段树",
                    "支持在线实时回答，代码最简洁",
                ]),
                right=("大坐标 / 高维稀疏（坐标可达 10^6）", [
                    "静态二维数组 O(W^2) 必然 MLE，绝对不可强开",
                    "允许离线时：首选 CDQ 分治 + 一维树状数组（如 P4390）",
                    "强制在线时：转用树套树（第 109 节）或 KD-Tree（第 110 节）",
                ])))

# 易错与动手复现
SEC.append(WARN("多维树状数组与二维线段树最容易犯的 4 个错", [
    "<b>错 1（二维差分权重错用循环变量）：</b>在 <code>add_pt(x, y, v)</code> 中必须存 <code>x * v, y * v, x * y * v</code>，绝不可写成循环变量 <code>i * v, j * v</code>。",
    "<b>错 2（坐标输入顺序看反）：</b>P4514 和 P4390 的查询格式是 <code>x1 y1 x2 y2</code>，而 P4054 的查询格式是 <code>2 x1 x2 y1 y2 c</code>，写题前务必核对坐标顺序。",
    "<b>错 3（二维空间估算失误 MLE）：</b>二维线段树若盲目开 <code>4 * 1000</code> 套 <code>4 * 1000</code> 占 256 MB 必 MLE，须按实际堆式上界 <code>2050</code> 开数组；P4514 开 4 棵 <code>long long</code> 也会超 128 MB。",
    "<b>错 4（在大坐标题里强开二维数组）：</b>看到 <code>W &lt;= 2 &times; 10<sup>6</sup></code>（如 P4390）切忌直接开二维树状数组，应立即切换 CDQ 分治或树套树。",
]))

SEC.append(REPRO(
    "关闭本页，独立推导并写出 P4514 的 4 棵二维树状数组以及 P3437 的标记永久化二维线段树，分别与 O(nm) 暴力二维数组对拍 500 组随机操作。",
    "尝试把二维线段树的 <code>MAXM</code> 从 2050 改成 2000，测试在 D = 1000 时是否会数组越界，用小程序算出 n = 1000 时堆式线段树实际出现的最大节点编号（2047）。",
))

# 数学补给
M = MATH("多维数据结构的时间、空间与维数灾难", [
    P("<b>k 维树状数组的维数代价：</b>设 k 维网格各维长度为 n<sub>1</sub>, ..., n<sub>k</sub>。"
      "单点修改 + 超矩形查询需要 1 棵 k 维树状数组，查询容斥项数为 2<sup>k</sup>，单次时间 O(2<sup>k</sup> &prod; log n<sub>i</sub>)，空间 O(&prod; n<sub>i</sub>)；"
      "若再叠加 k 维区间修改 + 区间查询，由 &prod;(x<sub>r</sub> + 1 - i<sub>r</sub>) 展开得 2<sup>k</sup> 棵 k 维树状数组，修改也要打 2<sup>k</sup> 个角点，常数呈指数级增长，实战中 k 通常不超过 3。"),
    P("<b>静态堆式线段树精确节点上界：</b>对区间 [1, n] 建中点切分堆式线段树，设 2<sup>p</sup> &lt; n &lt;= 2<sup>p+1</sup>，最深一层出现在第 p + 1 层，最大节点编号严格小于 2<sup>p+2</sup>。"
      "当 n = 1000 时，2<sup>9</sup> &lt; 1000 &lt;= 2<sup>10</sup>，故最大编号不超过 2<sup>11</sup> - 1 = 2047（开 2050 即可，比盲目开 4n 省下四分之三的二维内存！）。"),
])

# 自测清单
CHECK = [
    "能独立把二维差分前缀和 S(x, y) 展开为 4 棵二维树状数组的线性组合，并准确默写系数正负号。",
    "能讲清二维线段树为何不能常规 pushdown，以及 mx + tag 双内层树标记永久化的正确性依据。",
    "能精确计算给定 n, m 下二维树状数组与二维线段树的内存占用（MB），避免 MLE。",
    "能识别 W = 2e6 级大坐标动态二维和问题，并用离线 CDQ 分治 + 一维树状数组完成降维。",
]

# 挑战题 1：P4054 [JSOI2009] 计数问题
CH1 = CH(
    "[JSOI2009] 计数问题", "P4054", "提高+/省选-", "https://www.luogu.com.cn/problem/P4054",
    [P("给定一个 N &times; M（1 &lt;= N, M &lt;= 300）的网格，初始每格有一个整数权值 c &isin; [1, 100]。"
       "接下来 Q（Q &lt;= 2 &times; 10<sup>5</sup>）次操作：<code>1 x y c</code> 把格子 (x, y) 的权值改为 c；"
       "<code>2 x1 x2 y1 y2 c</code> 查询子矩阵 [x1, x2] &times; [y1, y2] 内权值等于 c 的格子个数（注意输入顺序是先 x1 x2 再 y1 y2！）。")],
    sample="输入：\n3 3\n1 2 3\n3 2 1\n2 1 3\n3\n2 1 2 1 2 1\n1 2 1 2\n2 1 2 1 2 2\n\n输出：\n1\n2",
    hint=[
        "权值 c 只有 100 种，而网格只有 300 × 300！直接为每种颜色各自维护一棵二维树状数组，总空间仅 100 × 305 × 305 × 4 B 约 37 MB！",
        "修改格子 (x, y) 颜色从 old 变为 c 时，只需在 old 的二维树状数组里单点 -1，在新颜色 c 的二维树状数组里单点 +1。",
    ],
    idea=[
        "开三维数组 bit[101][305][305]（按颜色分层的 100 棵二维树状数组），并用 a[305][305] 记录每个格子的当前颜色。",
        "初始化读入 a[i][j] 时调用 add(a[i][j], i, j, 1)。",
        "操作 1：若新颜色 c != a[x][y]，先 add(a[x][y], x, y, -1)，再令 a[x][y] = c 并 add(c, x, y, 1)。",
        "操作 2：按 x1, x2, y1, y2, c 读入后，返回 sum(c, x2, y2) - sum(c, x1 - 1, y2) - sum(c, x2, y1 - 1) + sum(c, x1 - 1, y1 - 1)。时间 O(Q log N log M)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 305;
const int MAXC = 105;

int n, m, a[MAXN][MAXN];
int bit[MAXC][MAXN][MAXN];

void add(int c, int x, int y, int v) {
    for (int i = x; i <= n; i += i & -i) {
        for (int j = y; j <= m; j += j & -j) {
            bit[c][i][j] += v;
        }
    }
}

int sum(int c, int x, int y) {
    int res = 0;
    for (int i = x; i > 0; i -= i & -i) {
        for (int j = y; j > 0; j -= j & -j) {
            res += bit[c][i][j];
        }
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        for (int j = 1; j <= m; ++j) {
            cin >> a[i][j];
            add(a[i][j], i, j, 1);
        }
    }
    int q;
    cin >> q;
    while (q--) {
        int op;
        cin >> op;
        if (op == 1) {
            int x, y, c;
            cin >> x >> y >> c;
            if (a[x][y] != c) {
                add(a[x][y], x, y, -1);
                a[x][y] = c;
                add(c, x, y, 1);
            }
        } else {
            int x1, x2, y1, y2, c;
            cin >> x1 >> x2 >> y1 >> y2 >> c;
            int ans = sum(c, x2, y2) - sum(c, x1 - 1, y2)
                    - sum(c, x2, y1 - 1) + sum(c, x1 - 1, y1 - 1);
            cout << ans << '\n';
        }
    }
    return 0;
}''',
    explain=[
        ("int bit[MAXC][MAXN][MAXN];", "按颜色分层开 100 棵二维树状数组，第一维放颜色 c 使访问同一棵树时内存更连续。"),
        ("cin >> x1 >> x2 >> y1 >> y2 >> c;", "本题查询参数顺序是先两行后两列，与多数矩形题相反，必须仔细读题。"),
    ],
    pitfalls=[
        "按惯性把输入读成 x1 y1 x2 y2 c，导致查询范围彻底错位 WA。",
        "修改颜色时忘了对旧颜色 a[x][y] 减 1，或者忘记更新 a[x][y] = c 导致二次修改出错。",
    ],
)

# 挑战题 2：P4390 [BalkanOI 2007] Mokia 摩基亚
CH2 = CH(
    "[BalkanOI 2007] Mokia 摩基亚", "P4390", "省选/NOI-", "https://www.luogu.com.cn/problem/P4390",
    [P("维护一个 W &times; W（1 &lt;= W &lt;= 2 &times; 10<sup>6</sup>）的全零网格，支持读入直到命令 3 结束："
       "<code>0 W</code> 初始化大小；<code>1 x y a</code> 给格子 (x, y) 加上正整数 a（至多 160000 次）；"
       "<code>2 x1 y1 x2 y2</code> 查询子矩阵 [x1, x2] &times; [y1, y2] 的总和（至多 10000 次）。")],
    sample="输入：\n0 4\n1 2 3 3\n2 1 1 3 3\n1 2 2 2\n2 2 2 3 4\n3\n\n输出：\n3\n5",
    hint=[
        "这正是检验「空间边界意识」的经典跨章节题：W 高达 2 × 10^6，静态二维树状数组需要 4 × 10^12 空间必然 MLE！",
        "观察全部操作可以离线：把每个矩形查询用二维容斥拆成 4 个前缀查询 (x, y)，问题立刻转化成「时间 t1 < t2、横坐标 x1 <= x2、纵坐标 y1 <= y2」的三维偏序——用第 111 节学的 CDQ 分治消去时间与 x 两维，再用一维树状数组维护 y 维！",
    ],
    idea=[
        "把每次修改 (1 x y a) 记为事件 (type=0, x, y, val=a)；把每次矩形查询 (2 x1 y1 x2 y2) 容斥拆成最多 4 个前缀查询事件：(x2, y2, +1), (x1-1, y2, -1), (x2, y1-1, -1), (x1-1, y1-1, +1)（坐标含 0 的跳过）。",
        "按输入时间天然有序。执行 CDQ 分治 solve(l, r)：先递归处理左半 [l, mid] 和右半 [mid+1, r]（归并排好各自按 x 升序）。",
        "计算左半修改对右半查询的贡献：双指针扫描右半每个查询 j，把左半所有满足 x <= ev[j].x 的修改插入一维树状数组 bit[y]，随后累加 ev[j].type * bit.query(ev[j].y) 到 ans[ev[j].qid]。",
        "重要细节：本层统计完后，必须按原路把左半插入树状数组的修改全部反向减回清空（绝不可 memset 2e6 长度的树状数组，否则退化回 O(W * Q) TLE）！总时间 O(M log M log W)，空间仅 O(W + M) 约 20 MB。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXW = 2000005;
const int MAXE = 205005; // 160000 修改 + 4 * 10000 查询

struct Event {
    int x, y, val, qid; // qid == 0 表示修改，否则为查询编号，val 为 +1/-1 符号
} ev[MAXE], tmp[MAXE];

int W, ecnt = 0, qcnt = 0;
long long bit[MAXW], ans[10005];

void bit_add(int p, int v) {
    for (; p <= W; p += p & -p) bit[p] += v;
}

long long bit_sum(int p) {
    long long s = 0;
    for (; p > 0; p -= p & -p) s += bit[p];
    return s;
}

void cdq(int l, int r) {
    if (l >= r) return;
    int mid = (l + r) >> 1;
    cdq(l, mid);
    cdq(mid + 1, r);

    int i = l, j = mid + 1, k = l;
    while (i <= mid && j <= r) {
        if (ev[i].x <= ev[j].x) {
            if (ev[i].qid == 0) bit_add(ev[i].y, ev[i].val);
            tmp[k++] = ev[i++];
        } else {
            if (ev[j].qid > 0) ans[ev[j].qid] += ev[j].val * bit_sum(ev[j].y);
            tmp[k++] = ev[j++];
        }
    }
    int i_end = i;
    while (i <= mid) {
        tmp[k++] = ev[i++];
    }
    while (j <= r) {
        if (ev[j].qid > 0) ans[ev[j].qid] += ev[j].val * bit_sum(ev[j].y);
        tmp[k++] = ev[j++];
    }
    // 只回滚本层实际插入过树状数组的左半修改，避免 O(W) 清空
    for (int p = l; p < i_end; ++p) {
        if (ev[p].qid == 0) bit_add(ev[p].y, -ev[p].val);
    }
    for (int p = l; p <= r; ++p) ev[p] = tmp[p];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int op;
    while (cin >> op) {
        if (op == 0) {
            cin >> W;
        } else if (op == 1) {
            int x, y, a;
            cin >> x >> y >> a;
            ev[++ecnt] = {x, y, a, 0};
        } else if (op == 2) {
            int x1, y1, x2, y2;
            cin >> x1 >> y1 >> x2 >> y2;
            ++qcnt;
            ev[++ecnt] = {x2, y2, 1, qcnt};
            if (x1 > 1) ev[++ecnt] = {x1 - 1, y2, -1, qcnt};
            if (y1 > 1) ev[++ecnt] = {x2, y1 - 1, -1, qcnt};
            if (x1 > 1 && y1 > 1) ev[++ecnt] = {x1 - 1, y1 - 1, 1, qcnt};
        } else {
            break;
        }
    }
    cdq(1, ecnt);
    for (int i = 1; i <= qcnt; ++i) cout << ans[i] << '\n';
    return 0;
}''',
    explain=[
        ("if (ev[i].x <= ev[j].x)", "当左半修改与右半查询横坐标相等时，修改必须先于查询入树状数组。"),
        ("ev[++ecnt] = {x2, y2, 1, qcnt}; ...", "二维容斥拆成最多 4 个前缀查询，跳过 x-1 == 0 或 y-1 == 0 的空前缀。"),
        ("bit_add(ev[p].y, -ev[p].val);", "按原修改记录精确回滚树状数组，保证清空开销与本层区间长度同阶。"),
    ],
    pitfalls=[
        "在第二个 while (i <= mid) 之后再按 i 回滚 bit，会把并未插入 bit 的剩余左半修改多减一遍！必须记录第一个 while 结束时的位置 i_end 再回滚。",
        "用 memset(bit, 0, sizeof(bit)) 清空 2e6 数组，导致每次分治花 O(W) 直接 TLE。",
    ],
)

LESSONS = [LESSON(
    102, "多维树状数组与二维线段树",
    "把树状数组与线段树推向高维：推导二维差分 4 项展开与多维 lowbit，掌握标记永久化二维线段树维护子矩阵最值，并借助 CDQ 分治厘清二维结构的空间边界。",
    75, ["二维树状数组", "二维差分", "二维线段树"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 树状数组 / 二维线段树", "《算法竞赛进阶指南》· 数据结构进阶"],
)]
