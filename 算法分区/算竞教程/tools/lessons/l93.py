# -*- coding: utf-8 -*-
"""第 93 节 · 带权并查集与扩展域并查集"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P(
    "普通并查集只能表达对称、自反、传递的<b>等价关系</b>（“在不在同一集合”）。"
    "当题目关系带有方向、数值差或对立属性（如循环捕食、区间收入差、敌友关系、纵队间距）时，需要把普通并查集升级为两大标准模型："
    "<b>① 带权并查集</b>（边权向量维护相对偏移）与 <b>② 扩展域并查集</b>（平行副本拆回普通并查集）。"
))
SEC.append(Q(
    "带权并查集把关系压缩在「边权向量」里，能处理无限值域的距离与前缀和差；扩展域并查集把关系拆成「平行副本」，零公式推导就能处理有限种类关系。"
))
SEC.append(DIAG("steps", cap="并查集进阶题三步建模路径", items=[
    "判关系种类：有限 2~3 类选扩展域，数值差/距离选带权并查集",
    "写准不变量：d[x] = val(x) - val(fa[x])，find 先压父再累加",
    "先判越界与同根矛盾，无矛盾再按向量公式或平行域合并",
]))

# ================================================================ 主题 1：带权并查集
SEC.append(INTRO(
    "带权并查集：在父子边上挂相对偏移 d[x]",
    what=[P("在普通并查集父指针 <code>fa[x]</code> 基础上，为每条有向边 <code>x → fa[x]</code> 挂一个权值 <code>d[x] = val(x) - val(fa[x])</code>"
            "（循环捕食在模 <code>K</code> 意义下成立），树根恒满足 <code>d[rt] = 0</code>。")],
    can=[L([
        "单次近乎 <code>O(α(n))</code> 在线维护传递性相对偏移，支持任意整数值域的前缀和差、队列位置距离与模 <code>K</code> 循环关系；",
        "实时校验新约束 <code>val(x) - val(y) = rel</code> 是否与历史真话冲突，冲突则直接忽略；",
        "仅需 1 倍节点空间 <code>O(n)</code>，常数紧凑。",
    ])],
    frame=[
        C("int find(int x) {\n"
          "    if (fa[x] == x) return x;\n"
          "    int p = fa[x];\n"
          "    int rt = find(p);\n"
          "    d[x] += d[p];       // 模 K 场景写作 d[x] = (d[x] + d[p]) % K\n"
          "    return fa[x] = rt;\n"
          "}\n\n"
          "// 合并约束 val(x) - val(y) == rel\n"
          "int rx = find(x), ry = find(y);\n"
          "if (rx == ry) { /* 校验 d[x] - d[y] == rel */ }\n"
          "else { fa[rx] = ry; d[rx] = rel + d[y] - d[x]; }", "带权并查集最小框架"),
        T(["核心数组 / 场景", "不变量与注意事项"], [
            ["fa[x], d[x]", "d[x] 永远表示 x 相对 fa[x] 的偏移；压缩后表示 x 相对树根 rt 的偏移"],
            ["d[rt] == 0", "合并前必须判 rx != ry，否则会破坏根节点 d[rt] = 0 不变量"],
            ["模 K 减法", "C++ 负数取模为负，写 ((a - b) % K + K) % K 保非负"],
        ]),
        DIAG("mtree", cap="路径压缩边权累加：x → y → rt 压缩为 x → rt，边权叠加为 d[x] + d[y]",
             root={"t": "rt (d=0)", "kids": [
                 {"t": "y (压缩后 d[y]=w2)", "e": "w2", "kids": [
                     {"t": "x (压缩前 d[x]=w1)", "e": "w1"},
                 ]},
                 {"t": "x (压缩后 d[x]=w1+w2)", "e": "w1+w2"},
             ]},
             note="必须先暂存原父亲 p = fa[x] 并完成 find(p)，再令 d[x] += d[p]，最后才改 fa[x] = rt"),
    ],
    cover="覆盖：带权并查集定义 / 不变量 / 路径压缩结构",
))

SEC.append(DERIVE(
    "带权并查集的两道核心公式：路径压缩累加与四边形反解 d[rx]",
    [P("问题：已知边权定义 <code>d[x] = val(x) - val(fa[x])</code>，路径压缩时如何避免边权丢失？合并两棵树 <code>rx → ry</code> 时如何保证不背错正负号？")],
    [("第一步：路径压缩——先暂存原父并递归，再向量叠加",
      [P("设压缩前 <code>p = fa[x]</code>，则 <code>d[x] = val(x) - val(p)</code>。先递归 <code>rt = find(p)</code> 后，<code>d[p]</code> 已更新为 <code>val(p) - val(rt)</code>；"
         "两式相加，中间项 <code>val(p)</code> 抵消：<code>d[x] + d[p] = val(x) - val(rt)</code>，最后再把 <code>fa[x]</code> 改指 <code>rt</code>。")],
      [P("验证：若错把 <code>fa[x] = find(fa[x])</code> 写在更新 <code>d[x]</code> 之前，读 <code>d[fa[x]]</code> 读到的是 <code>d[rt] = 0</code>，整条路径权值丢失。")]),
     ("第二步：画四边形由恒等式反解合并边权 d[rx]",
      [P("压缩后 <code>x</code> 直连 <code>rx</code>（权 <code>d[x]</code>）、<code>y</code> 直连 <code>ry</code>（权 <code>d[y]</code>），已知 <code>val(x) - val(y) = rel</code>："
         "若 <code>rx == ry</code> 直接检验 <code>d[x] - d[y] == rel</code>；若 <code>rx != ry</code> 令 <code>fa[rx] = ry</code>，"
         "由合并后 <code>(d[x] + d[rx]) - d[y] = rel</code> 移项立得 <code>d[rx] = rel + d[y] - d[x]</code>。")],
      [P("验证：把 <code>d[rx] = rel + d[y] - d[x]</code> 代回 <code>(d[x] + d[rx]) - d[y]</code>，恒等于 <code>rel</code>，10 秒现推绝不出错。")])],
    [P("牢记「<code>d[x] = val(x) - val(fa[x])</code>」，路径压缩（先压父再加权）与合并公式（四边形移项）均可零记忆现推。")],
    cover="覆盖：路径压缩累加 / 四边形合并公式推导",
    think=[
        ("在带权并查集的 find(x) 中，为什么绝对不能写成 return fa[x] = find(fa[x]); 然后再更新 d[x]？",
         "结论：一旦先把 fa[x] 改写成树根 rt，再读 d[fa[x]] 读到的永远是 d[rt] = 0，原父节点到根的累积边权彻底丢失。"
         "理由：只有先保存原父节点 p = fa[x]，等递归 find(p) 把 d[p] 更新成 p 到 rt 的完整权值后，执行 d[x] += d[p] 才能把两段向量正确相加。"
         "常见错路：随手照抄普通并查集的一行路径压缩模板，忘了带权并查集对赋值顺序有严格依赖。"),
        ("如果合并时习惯写 fa[ry] = rx（把 ry 挂到 rx 下面），新边权 d[ry] 的公式会怎么变？",
         "结论：d[ry] = d[x] - d[y] - rel（模 K 时写作 ((d[x] - d[y] - rel) % K + K) % K）。"
         "理由：把 ry 挂到 rx 后，val(x) - val(y) = d[x] - (d[y] + d[ry]) = rel，移项解出 d[ry] 即可，依然满足四边形向量闭环。"
         "常见错路：代码里把 fa[rx] = ry 改成了 fa[ry] = rx（例如为了按秩合并），却忘了把 d[rx] 的公式同步改成 d[ry] 的公式，导致半数关系正负颠倒。"),
    ],
))

SEC.append(WALK(
    "食物链：用模 3 带权并查集在线判定真假话",
    [P('例题 · [NOI2001] 食物链 · <a href="https://www.luogu.com.cn/problem/P2024" target="_blank" rel="noopener">洛谷 P2024</a> <span class="badge diff">普及+/提高</span> —— '
       '<code>N ≤ 5×10⁴</code> 只动物分属环形捕食链 A→B→C→A，依次给出 <code>K ≤ 10⁵</code> 句陈述（<code>1 x y</code> 同类，<code>2 x y</code> <code>x</code> 吃 <code>y</code>），统计与前文矛盾、越界或自吃的假话数（假话忽略）。'),
     C("输入：\n100 7\n1 101 1\n2 1 2\n2 2 3\n2 3 3\n1 1 3\n2 3 1\n1 5 5\n\n输出：\n3", "样例")],
    [("① 模 3 偏移定义与带权 find",
      [P("令 <code>d[x] = (rank(x) - rank(fa[x])) mod 3 ∈ {0, 1, 2}</code>：0 同类、1 吃父、2 被父吃。"),
       C("const int MAXN = 50005;\n"
         "int fa[MAXN], d[MAXN];\n\n"
         "int find(int x) {\n"
         "    if (fa[x] == x) return x;\n"
         "    int p = fa[x], rt = find(p);\n"
         "    d[x] = (d[x] + d[p]) % 3;\n"
         "    return fa[x] = rt;\n"
         "}", "模 3 带权 find"),
       DIAG("flow", cap="带权并查集 find(x) 递归回溯更新边权流程", items=[
           {"q": "fa[x] == x（已到达当前树根）？", "yes": "直接返回 x（此时 d[x] 恒为 0）", "no": "继续向上递归"},
           {"c": "int p = fa[x]; int rt = find(p);", "t": "先保存原父 p，递归把 p 压缩直连根 rt 并更新完 d[p]"},
           {"c": "d[x] = (d[x] + d[p]) % 3;", "t": "利用向量叠加把 x 到 p 与 p 到 rt 合成 x 到 rt 的边权"},
           {"c": "return fa[x] = rt;", "t": "最后再把 fa[x] 改指树根并返回"},
       ])],
      [P("当 <code>x == y</code> 时 <code>d[x] - d[y] == 0</code>：同类（<code>rel=0</code>）自动通过，自吃（<code>rel=1</code>）自动判假，逻辑自洽。")]),
     ("② 先判越界，再统一校验与合并",
      [P("令 <code>rel = op - 1</code>；先拦截 <code>x &gt; n || y &gt; n</code> 再进 <code>find</code>，校验与合并均加 3 保非负。"),
       C("if (x > n || y > n) { ++lies; continue; }\n"
         "int rel = op - 1, rx = find(x), ry = find(y);\n"
         "if (rx == ry) {\n"
         "    if ((d[x] - d[y] + 3) % 3 != rel) ++lies;\n"
         "} else {\n"
         "    fa[rx] = ry;\n"
         "    d[rx] = (rel + d[y] - d[x] + 3) % 3;\n"
         "}", "判越界 + 校验/合并")],
      [P("<code>rel + d[y] - d[x] ≥ 0 + 0 - 2 = -2</code>，加一次 3 恒 ≥ 1，彻底避免负余数。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 50005;
int fa[MAXN], d[MAXN];

int find(int x) {
    if (fa[x] == x) return x;
    int p = fa[x];
    int rt = find(p);
    d[x] = (d[x] + d[p]) % 3;
    return fa[x] = rt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    if (!(cin >> n >> k)) return 0;
    for (int i = 1; i <= n; ++i) {
        fa[i] = i;
        d[i] = 0;
    }

    int lies = 0;
    while (k--) {
        int op, x, y;
        cin >> op >> x >> y;
        if (x > n || y > n) {
            ++lies;
            continue;
        }
        int rel = op - 1;
        int rx = find(x), ry = find(y);
        if (rx == ry) {
            if ((d[x] - d[y] + 3) % 3 != rel) ++lies;
        } else {
            fa[rx] = ry;
            d[rx] = (rel + d[y] - d[x] + 3) % 3;
        }
    }
    cout << lies << '\n';
    return 0;
}''', "洛谷 P2024 完整代码")],
      [P("样例第 1、4、5 句为假话共输出 3；时间复杂度 <code>O(K α(N))</code>。")])],
    [P("竞赛用法：在线维护模 <code>M</code> 相对关系或线性差分等式，随时判冲突并忽略假话，直接套本卡带权并查集。")],
    cover="覆盖：洛谷 P2024 / 模 3 带权并查集在线判矛盾",
    tags=["模型：带权并查集", "O(K α(N))", "坑：越界先判与负数取模"],
    think=[
        ("在 P2024 中，如果遇到一句假话，能不能先把它们合并了再加 lies？",
         "结论：绝对不行，题目要求假话必须直接忽略，不能污染后续真话的推理图。"
         "理由：若仅在 rx == ry 冲突时忽略是天然不合并的，而越界 x > N 时若未提前 continue 就会把非法节点并进合法树里导致越界 RE 或错误连通。"
         "常见错路：只判了 x > n || y > n 没判 x <= 0 || y <= 0（虽本题保证正整数，防御性加上更稳），或者在冲突分支后没写 else 继续执行了合并。"),
    ],
))

SEC.append(WALK(
    "用法 · 带权并查集维护纵队距离：边权 d[] 与集合大小 sz[] 联动",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1196" target="_blank" rel="noopener">洛谷 P1196 [NOI2002] 银河英雄传说</a> <span class="badge diff">普及+/提高</span> —— '
       '<code>30000</code> 艘战舰初始各成一列，<code>T ≤ 5×10⁵</code> 次指令：<code>M i j</code> 将 <code>i</code> 所在整列接到 <code>j</code> 所在整列末尾；<code>C i j</code> 查两舰是否同列及间隔战舰数。'),
     C("输入：\n4\nM 2 3\nC 1 2\nM 2 4\nC 4 2\n\n输出：\n-1\n1", "样例")],
    [("① 定义队头作根：d[x] 存前排战舰数，sz[r] 存整列长度",
      [P("让队头战舰作树根 <code>r</code>，<code>sz[r]</code> 初值 1、<code>d[x]</code> 初值 0；<code>find</code> 路径压缩累加 <code>d[x] += d[p]</code>。"),
       C("const int N = 30000;\n"
         "int fa[N + 5], d[N + 5], sz[N + 5];\n\n"
         "int find(int x) {\n"
         "    if (fa[x] == x) return x;\n"
         "    int p = fa[x], rt = find(p);\n"
         "    d[x] += d[p];\n"
         "    return fa[x] = rt;\n"
         "}", "队头作根的带权并查集")],
      [P("<code>M i j</code> 固定把 <code>i</code> 列接到 <code>j</code> 列尾部，新队头必为 <code>ry</code>，绝不可按秩把 <code>ry</code> 挂到 <code>rx</code> 下。")]),
     ("② 接队时先赋 d[rx] = sz[ry]，再累加 sz[ry]",
      [P("原 <code>rx</code> 队头前多出了整条 <code>ry</code> 列共 <code>sz[ry]</code> 艘战舰；同列间隔数为 <code>abs(d[i] - d[j]) - 1</code>（<code>i == j</code> 时为 0）。"),
       C("if (op == 'M') {\n"
         "    if (rx != ry) { fa[rx] = ry; d[rx] = sz[ry]; sz[ry] += sz[rx]; }\n"
         "} else {\n"
         "    if (rx != ry) cout << -1 << '\\n';\n"
         "    else if (i == j) cout << 0 << '\\n';\n"
         "    else cout << abs(d[i] - d[j]) - 1 << '\\n';\n"
         "}", "接队与间隔查询")],
      [P("<code>d[rx] = sz[ry]</code> 必须在 <code>sz[ry] += sz[rx]</code> 之前，否则会多加上自己这列的长度。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int N = 30000;
int fa[N + 5], d[N + 5], sz[N + 5];

int find(int x) {
    if (fa[x] == x) return x;
    int p = fa[x];
    int rt = find(p);
    d[x] += d[p];
    return fa[x] = rt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    for (int i = 1; i <= N; ++i) {
        fa[i] = i;
        d[i] = 0;
        sz[i] = 1;
    }

    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        char op;
        int i, j;
        cin >> op >> i >> j;
        int rx = find(i), ry = find(j);
        if (op == 'M') {
            if (rx != ry) {
                fa[rx] = ry;
                d[rx] = sz[ry];
                sz[ry] += sz[rx];
            }
        } else {
            if (rx != ry) cout << -1 << '\n';
            else if (i == j) cout << 0 << '\n';
            else cout << abs(d[i] - d[j]) - 1 << '\n';
        }
    }
    return 0;
}''', "洛谷 P1196 完整代码")],
      [P("样例拼队得 <code>[4, 3, 2]</code>，<code>C 4 2</code> 输出 <code>|0 - 2| - 1 = 1</code>；时间复杂度 <code>O(T α(N))</code>。")])],
    [P("竞赛用法：具备“整列接尾 / 整体偏移平移”特征的合并查询，用带权并查集联动 <code>sz[r]</code> 即可 <code>O(α(N))</code> 完成。")],
    cover="覆盖：带权并查集维护队内位置 / sz 联动 / 洛谷 P1196",
    tags=["模型：带权距离并查集", "O(T α(N))", "坑：d[rx] 与 sz[ry] 更新顺序"],
    think=[
        ("在 P1196 中，如果题目出现 M i j 且 i 和 j 已经在同一列，不加 if (rx != ry) 判断会发生什么灾难？",
         "结论：会写出 fa[rx] = rx 且 d[rx] = sz[rx] > 0，破坏根节点 d[rt] == 0 的不变量，且把 sz[rx] 翻倍，后续所有距离全部出错。"
         "理由：根节点到自己的距离必须恒为 0，否则下次压缩别的节点时会平白加上 d[rt]。"
         "常见错路：觉得题目保证合法就不判 rx != ry；任何并查集带权合并前都必须先判断 rx != ry。"),
    ],
))

# ================================================================ 主题 2：扩展域并查集
SEC.append(INTRO(
    "扩展域并查集（种类并查集）：平行副本回退到纯普通并查集",
    what=[P("将每个对象 <code>x ∈ [1, n]</code> 拆成 <code>K</code> 个代表不同身份的平行节点（如 <code>2n</code> 敌友/奇偶域，<code>3n</code> 同类/捕食/天敌域），"
            "只用最朴素的无权普通并查集合并不同域即可表达对立与循环种类关系。")],
    can=[L([
        "零向量公式、零正负号与负数取模隐患，写起来更快更稳；",
        "直接处理 <code>K = 2</code>（二分图/敌友/奇偶）与 <code>K = 3</code>（食物链）等有限离散种类关系；",
        "空间为 <code>K · n</code>，需注意统计真实连通块时只统计本体域 <code>1..n</code>。",
    ])],
    frame=[
        C("// 2n 扩展域（敌友 / 奇偶）：1..n 本体域，n+1..2n 对立域\n"
          "for (int i = 1; i <= 2 * n; ++i) fa[i] = i;\n"
          "// 敌对关系：merge(p + n, q); merge(q + n, p);\n\n"
          "// 3n 扩展域（食物链）：x 同类，x+n 捕食，x+2n 天敌\n"
          "// x 吃 y：merge(x + n, y); merge(x, y + 2*n); merge(x + 2*n, y + n);", "扩展域并查集最小框架"),
        DIAG("array", cap="扩展域并查集 3n 节点分区（以 n = 4 为例）",
             cells=["1..4 (同类域 x)", "5..8 (捕食域 x+n)", "9..12 (天敌域 x+2n)"],
             idx=False, hl=[0, 1, 2],
             marks={0: "x 同类", 1: "x 所吃", 2: "吃 x 者"},
             note="「x 吃 y」等价于同步合并三对：(x+n, y)、(x, y+2n)、(x+2n, y+n)"),
        DIAG("compare", cap="带权并查集 vs 扩展域并查集选型对照",
             left=("带权并查集（1 倍节点 + 边权 d[]）", [
                 "空间仅 O(n)，常数更小",
                 "支持无限值域关系：前缀和差、队列距离、任意整数偏移",
                 "需要推导 find 累加式与合并反解式，小心正负号与负数取模",
             ]),
             right=("扩展域并查集（K 倍节点，纯普通并查集）", [
                 "代码极简，零数学公式，几乎不会写错正负号",
                 "只适用于有限种类的离散关系（K = 2 敌友/奇偶，K = 3 食物链）",
                 "空间乘 K 倍；统计真实连通块时需小心只统计本体域 1..n",
             ])),
    ],
    cover="覆盖：扩展域 2n/3n 映射 / 两种并查集选型对照",
))

SEC.append(DERIVE(
    "扩展域如何自动闭合传递链，以及与带权并查集的选型边界",
    [P("问题：扩展域没有任何加减取模公式，为什么依然能自动推出“A 吃 B 且 B 吃 C ⇒ C 吃 A”？面对新题如何在两种并查集之间快速拍板？")],
    [("第一步：三对平行域同步合并，自动打通循环传递链",
      [P("当同步执行「A 吃 B」的 <code>(A+n, B), (A, B+2n), (A+2n, B+n)</code> 与「B 吃 C」的 <code>(B+n, C), (B, C+2n), (B+2n, C+n)</code> 时，"
         "<code>A+2n</code> 通过中间桥 <code>B+n</code> 自动与 <code>C</code> 连通——并查集天然推出了「C 是 A 的天敌（C 吃 A）」。")],
      [P("验证：若涉及单向逻辑（如 P1892“敌人的敌人是朋友，但朋友的敌人不一定是敌人”），则只能在 <code>E</code> 时连敌人域，<code>F</code> 时只并本体域，绝不可机械并敌人域。")]),
     ("第二步：按值域有限与否一秒选型",
      [P("若关系取值无限（区间和等于 <code>v ≤ 10⁹</code>、纵队间距），不可能开无限个平行域，必用带权并查集；"
         "若种类只有 2~3 类（敌友、奇偶、捕食），扩展域零公式零符号错，且可与带权并查集互拍验证。")],
      [P("验证：扩展域节点数组必须按 <code>K × n</code> 开足，且统计真实团伙数时只能统计 <code>1..n</code> 各自 <code>find(i)</code> 的不同根个数。")])],
    [P("记住选型口诀：<b>有限种类（2~3 类）优先扩展域，数值差与距离必用带权并查集</b>。")],
    cover="覆盖：扩展域传递闭包 / 选型决策边界",
    think=[
        ("在扩展域并查集中，为什么「x 吃 y」必须同时合并 (x+n, y)、(x, y+2n)、(x+2n, y+n) 三对，只合并 (x+n, y) 一对行不行？",
         "结论：只合并一对会丢失传递推导链，无法推导出「A 吃 B 且 B 吃 C ⇒ C 吃 A」。"
         "理由：三个域分别承载三种视角，只有把三对同步合并，A 的天敌域 A+2n 才会和 B 的捕食域 B+n 连通，进而和 C 的同类域连通。"
         "常见错路：只写了单向连接 (x+n, y)，导致三步循环捕食关系无法闭合，或者漏判反向矛盾。"),
    ],
))

SEC.append(WALK(
    "用法 · 扩展域并查集：处理「敌人的敌人是朋友」与本体域计数",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1892" target="_blank" rel="noopener">洛谷 P1892 [BOI2003] 团伙</a> <span class="badge diff">普及/提高-</span> —— '
       '<code>n ≤ 1000</code> 个人与 <code>m ≤ 5000</code> 条关系（<code>F</code> 朋友，<code>E</code> 敌人），满足“朋友的朋友是朋友、敌人的敌人是朋友”（朋友的敌人不一定是敌人），求最大团伙数。'),
     C("输入：\n6\n4\nE 1 4\nF 3 5\nF 4 6\nE 1 2\n\n输出：\n3", "样例（{1}, {2,4,6}, {3,5}）")],
    [("① 按题面逻辑合并 2n 扩展域：F 不合并敌人域",
      [P("<code>1..n</code> 为本体（朋友）域，<code>n+1..2n</code> 为敌人域：<code>F</code> 只并本体，<code>E</code> 交叉把对方并入己方敌人域。"),
       C("if (op == 'F') {\n"
         "    merge_set(p, q);          // 仅并本体，不并敌人域\n"
         "} else {\n"
         "    merge_set(p + n, q);      // q 是 p 的敌人\n"
         "    merge_set(q + n, p);      // p 是 q 的敌人\n"
         "}", "严格匹配题面规则的合并")],
      [P("反例：若 1、2 是朋友，1 敌 3、2 敌 4，多写 <code>merge(1+n, 2+n)</code> 会错误把 3 和 4 并成朋友。")]),
     ("② 统计本体域连通块：对 1..n 的 find(i) 去重计数",
      [P("本体节点可能被挂到敌人域节点 <code>&gt; n</code> 下，不能数 <code>1..n</code> 中 <code>fa[i] == i</code> 的个数，应用 <code>vis[find(i)]</code> 去重统计。"),
       C("vector<char> vis(2 * n + 1, 0);\n"
         "int ans = 0;\n"
         "for (int i = 1; i <= n; ++i) {\n"
         "    int r = find(i);\n"
         "    if (!vis[r]) { vis[r] = 1; ++ans; }\n"
         "}", "不依赖合并方向的本体域计数")],
      [P("用 <code>vis[find(i)]</code> 去重彻底免疫 <code>merge(a, b)</code> 谁挂谁的方向差异。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 2005;
int fa[MAXN];

int find(int x) {
    return fa[x] == x ? x : fa[x] = find(fa[x]);
}

void merge_set(int x, int y) {
    x = find(x);
    y = find(y);
    if (x != y) fa[x] = y;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= 2 * n; ++i) fa[i] = i;

    while (m--) {
        char op;
        int p, q;
        cin >> op >> p >> q;
        if (op == 'F') {
            merge_set(p, q);
        } else {
            merge_set(p + n, q);
            merge_set(q + n, p);
        }
    }

    vector<char> vis(2 * n + 1, 0);
    int ans = 0;
    for (int i = 1; i <= n; ++i) {
        int r = find(i);
        if (!vis[r]) {
            vis[r] = 1;
            ++ans;
        }
    }
    cout << ans << '\n';
    return 0;
}''', "洛谷 P1892 完整代码")],
      [P("样例最终 <code>{1}, {2,4,6}, {3,5}</code> 共 3 个团伙，时间复杂度 <code>O(m α(n))</code>。")])],
    [P("竞赛用法：2 类对立关系开 <code>2n</code> 扩展域；务必审清对称性规则，并只对 <code>1..n</code> 本体域去重计数。")],
    cover="覆盖：扩展域并查集 / 单向敌友规则 / 洛谷 P1892",
    tags=["模型：扩展域并查集", "O(m α(n))", "坑：误并敌人域与计数错算"],
    think=[
        ("如果在 P1892 的样例基础上，把统计团伙数的代码写成统计 1..n 里 fa[i] == i 的个数，且合并时写的是 fa[find(q)] = find(p + n)，结果会错成什么？",
         "结论：结果会严重偏小，甚至漏掉所有曾出现过敌人的团伙！"
         "理由：因为本体节点 4、2 都被挂到了敌人域节点 1+n=7 下面，fa[2]=7、fa[4]=7，而在 1..n 的循环里根本遍历不到 7，于是整个 {2, 4, 6} 团伙如果根都在 7 上就被完全漏数了。"
         "常见错路：只遍历 1..n 判 fa[i] == i 却没控制合并方向；用 vis[find(i)] 去重统计本体域根集合，彻底免疫合并方向问题。"),
    ],
))

# ================================================================ 易错与复现
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：带权并查集先写 <code>fa[x] = find(fa[x])</code> 再写 <code>d[x] += d[fa[x]]</code>。</b>这会覆盖原父指针导致读到树根的 <code>d[rt] = 0</code>，必须先暂存 <code>int p = fa[x]</code>。",
    "<b>错 2：模意义下的减法漏加模数导致负余数。</b>C++ 里 <code>(0 - 2) % 3 == -2</code> 而非 <code>1</code>，写减法取模务必写成 <code>((a - b) % K + K) % K</code>。",
    "<b>错 3：扩展域数组忘了开 <code>2n</code> 或 <code>3n</code> 倍空间。</b>题目 <code>n = 5 * 10^4</code> 时 3 倍域要开到 <code>150005</code>，只开 <code>50005</code> 直接数组越界 RE。",
    "<b>错 4：扩展域计数时把空敌人域也算成团伙，或直接用 <code>fa[i] == i</code> 漏掉挂在敌人域下的本体团伙。</b>必须遍历 <code>1..n</code> 对 <code>find(i)</code> 去重计数。",
]))

SEC.append(REPRO(
    "分别用「带权并查集」和「3n 扩展域并查集」两套代码独立实现 P2024 食物链，并用随机生成的 1000 组真假话数据对拍，验证两者输出完全一致。",
    "默写 P1196（银河英雄传说）与 P2294（狡猾的商人），不看笔记自己通过四边形向量法推一遍 <code>d[rx]</code> 的更新式。",
))

# ================================================================ 数学补给
M = MATH("带权并查集的群结构本质与时间复杂度", [
    P("从代数视角看，带权并查集之所以能在任意路径压缩后保持边权一致，是因为边权运算构成一个<b>群（Group）</b>："
      "存在结合律（<code>(w1 ∘ w2) ∘ w3 = w1 ∘ (w2 ∘ w3)</code>，保证路径压缩分段累加等价）、单位元（根节点到自身为 <code>0</code>）以及逆元（合并时能从 <code>d[x] ∘ d[rx] = rel ∘ d[y]</code> 唯一反解出 <code>d[rx]</code>）。"
      "食物链对应循环群 <code>(Z_3, +)</code>，奇偶判定对应 <code>(Z_2, ⊕)</code>，区间前缀和约束与纵队距离对应整数加法群 <code>(Z, +)</code>。"),
    P("复杂度方面，带权并查集只做路径压缩时单次 <code>find</code> 均摊 <code>O(log n)</code>（最坏均摊上界），若同时配合按秩合并（合并时同步注意反向反解 <code>d[ry]</code>）则为严格 <code>O(α(n))</code>；"
      "实际竞赛中仅路径压缩已足够在 <code>5 * 10^5</code> 次操作内 50 ms 级通过，且避免按秩合并翻转方向写错 <code>d[]</code> 公式的风险。"),
])

# ================================================================ 自测清单
CHECK = [
    "能不看代码在 10 秒内通过四边形向量恒等式推出带权并查集的 find 与合并公式。",
    "能准确判断一道关系维护题该用带权并查集还是扩展域并查集，并能用两者互拍 P2024。",
    "能处理大值域前缀和约束（离散化 + 带权/扩展域并查集）以及多组数据的并查集清空。",
]

# ================================================================ 挑战题 1：P2294
CH1 = CH(
    "[HNOI2005] 狡猾的商人", "P2294", "提高+/省选-", "https://www.luogu.com.cn/problem/P2294",
    [P("多组测试数据（<code>w &lt;= 100</code>）。每组给出月份数 <code>n &lt;= 100</code> 与账本记录条数 <code>m &lt;= 1000</code>。"
       "每条记录 <code>s t v</code> 表示从第 <code>s</code> 个月到第 <code>t</code> 个月的总收入恰好为整数 <code>v</code>（可正可负）。"
       "判断这 <code>m</code> 条记录之间是否存在逻辑矛盾：无矛盾输出 <code>true</code>，存在矛盾输出 <code>false</code>。")],
    sample="输入：\n2\n3 3\n1 2 10\n1 3 -5\n3 3 -15\n5 3\n1 5 100\n3 5 50\n1 2 51\n\n输出：\ntrue\nfalse",
    hint=[
        "设 S[i] 为前 i 个月的收入前缀和（S[0] = 0），则「第 s 到第 t 个月收入为 v」恰好是等式 S[t] - S[s - 1] = v！",
        "把 0..n 共 n + 1 个前缀和点放进带权并查集，d[x] = S[x] - S[fa[x]]，逐条检验并合并即可。",
    ],
    idea=[
        "令 <code>l = s - 1, r = t</code>，每条账目化为线性约束 <code>S[r] - S[l] = v</code>，节点编号为 <code>0 .. n</code>。",
        "维护带权并查集 <code>d[x] = S[x] - S[fa[x]]</code>：若 <code>find(l) == find(r)</code>，校验 <code>d[r] - d[l] == v</code>，不等则本组为 <code>false</code>；",
        "若不在同一连通块，则将 <code>rr</code> 挂到 <code>rl</code> 下，由 <code>(d[r] + d[rr]) - d[l] = v</code> 得 <code>d[rr] = v + d[l] - d[r]</code>。每组数据复杂度 <code>O(n + m α(n))</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 105;
int fa[MAXN];
long long d[MAXN];

int find(int x) {
    if (fa[x] == x) return x;
    int p = fa[x];
    int rt = find(p);
    d[x] += d[p];
    return fa[x] = rt;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int w;
    if (!(cin >> w)) return 0;
    while (w--) {
        int n, m;
        cin >> n >> m;
        for (int i = 0; i <= n; ++i) {
            fa[i] = i;
            d[i] = 0;
        }
        bool ok = true;
        for (int i = 0; i < m; ++i) {
            int s, t;
            long long v;
            cin >> s >> t >> v;
            if (!ok) continue;
            int l = s - 1, r = t;
            int rl = find(l), rr = find(r);
            if (rl == rr) {
                if (d[r] - d[l] != v) ok = false;
            } else {
                fa[rr] = rl;
                d[rr] = v + d[l] - d[r];
            }
        }
        cout << (ok ? "true\n" : "false\n");
    }
    return 0;
}''',
    explain=[
        ("for (int i = 0; i <= n; ++i)", "前缀和下标包含 0（表示 S[0]），循环初始化必须从 0 开始到 n，不能漏掉 0！"),
        ("if (!ok) continue;", "发现矛盾后不能提前 break 跳出读入循环，必须把本组剩余 m 条记录读完以免干扰下一组数据！"),
        ("d[rr] = v + d[l] - d[r];", "由 S[r] - S[l] = (d[r] + d[rr]) - d[l] = v 直接移项得到，使用 long long 防止多段累加溢出。"),
    ],
    pitfalls=[
        "忘记初始化 0 号节点（S[0]）是最常见 RE/WA 原因，因为 s = 1 时 l = s - 1 = 0。",
        "多组数据中一旦提前 break 会把本组未读完的账目留给下一组数据读取，导致后续全错。",
    ],
)

# ================================================================ 挑战题 2：P5937
CH2 = CH(
    "[CEOI 1999] Parity Game", "P5937", "普及+/提高", "https://www.luogu.com.cn/problem/P5937",
    [P("有一个长度为 <code>n &lt;= 10^9</code> 的未知 01 序列，依次给出 <code>m &lt;= 5000</code> 条回答，每条为 <code>l r s</code>，"
       "其中 <code>s</code> 为 <code>even</code>（区间 <code>[l, r]</code> 中 1 的个数为偶数）或 <code>odd</code>（奇数）。"
       "请找出最小的正整数位置使之前的回答全部自洽而该条产生矛盾，输出最大无矛盾前缀长度 <code>k</code>（若全部 <code>m</code> 条均无矛盾则输出 <code>m</code>）。")],
    sample="输入：\n10\n5\n1 2 even\n3 4 odd\n5 6 even\n1 6 even\n7 10 odd\n\n输出：\n3",
    hint=[
        "和上一题一样转成前缀和：区间 [l, r] 中 1 的个数为偶数 ⇔ S[r] 与 S[l-1] 奇偶性相同；为奇数 ⇔ S[r] 与 S[l-1] 奇偶性相反。",
        "序列长度 n 可达 10^9，但 m <= 5000 最多只涉及 2m <= 10000 个端点（l-1 与 r），先离线离散化端点再套扩展域（或异或带权）并查集！",
    ],
    idea=[
        "先读入全部 <code>m</code> 条询问，把所有 <code>l - 1</code> 和 <code>r</code> 收集进数组排序去重，映射为紧凑编号 <code>1..U</code>（<code>U &lt;= 2m &lt;= 10000</code>）。",
        "建立 <code>2U</code> 个节点的扩展域并查集：<code>1..U</code> 为同奇偶域，<code>U+1..2U</code> 为异奇偶域。",
        "按顺序遍历第 <code>i</code> 条回答（<code>0..m-1</code>）：若为 <code>even</code>，先检 <code>find(x) == find(y + U)</code>，成立则立刻输出 <code>i</code> 结束，否则合并 <code>(x, y)</code> 与 <code>(x + U, y + U)</code>；若为 <code>odd</code>，先检 <code>find(x) == find(y)</code>，成立则输出 <code>i</code>，否则合并 <code>(x, y + U)</code> 与 <code>(x + U, y)</code>。全部通过则输出 <code>m</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Query {
    int l, r;
    bool odd;
};

int fa[20005];

int find(int x) {
    return fa[x] == x ? x : fa[x] = find(fa[x]);
}

void merge_set(int x, int y) {
    x = find(x);
    y = find(y);
    if (x != y) fa[x] = y;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    if (!(cin >> n >> m)) return 0;

    vector<Query> qs(m);
    vector<int> pts;
    pts.reserve(2 * m);
    for (int i = 0; i < m; ++i) {
        int l, r;
        string s;
        cin >> l >> r >> s;
        qs[i] = {l - 1, r, s[0] == 'o'};
        pts.push_back(l - 1);
        pts.push_back(r);
    }

    sort(pts.begin(), pts.end());
    pts.erase(unique(pts.begin(), pts.end()), pts.end());
    int U = (int)pts.size();
    for (int i = 1; i <= 2 * U; ++i) fa[i] = i;

    for (int i = 0; i < m; ++i) {
        int x = (int)(lower_bound(pts.begin(), pts.end(), qs[i].l) - pts.begin()) + 1;
        int y = (int)(lower_bound(pts.begin(), pts.end(), qs[i].r) - pts.begin()) + 1;
        if (!qs[i].odd) {
            if (find(x) == find(y + U)) {
                cout << i << '\n';
                return 0;
            }
            merge_set(x, y);
            merge_set(x + U, y + U);
        } else {
            if (find(x) == find(y)) {
                cout << i << '\n';
                return 0;
            }
            merge_set(x, y + U);
            merge_set(x + U, y);
        }
    }
    cout << m << '\n';
    return 0;
}''',
    explain=[
        ("pts.push_back(l - 1); pts.push_back(r);", "前缀和差分端点是 l - 1 与 r（不是 l 与 r），确保相邻区间 [1, 2] 与 [3, 4] 共享端点 2 从而能传递奇偶性！"),
        ("merge_set(x, y); merge_set(x + U, y + U);", "奇偶性是严格的对称二元关系（同奇偶者的反面也同奇偶），所以必须同时合并两个域。"),
        ("cout << i << '\\n'; return 0;", "下标 i 从 0 开始，第 i 条（即第 i+1 条提问）首次矛盾时，前面恰好有 i 条无矛盾回答。"),
    ],
    pitfalls=[
        "最经典错误是把端点存成 l 和 r 而不是 l - 1 和 r，导致 [1, 2] 与 [3, 4] 完全断开，连不出 [1, 4] 的奇偶性！",
        "m 最多 5000，离散化后不同端点最多 2m = 10000 个，2 倍扩展域数组必须开到 20005 以上。",
    ],
)

LESSONS = [LESSON(
    93, "带权并查集与扩展域并查集",
    "掌握带权并查集的路径压缩累加与四边形合并公式，以及扩展域并查集的平行域建模与选型对比。",
    70, ["带权并查集", "扩展域", "种类并查集"], "提高",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 并查集（带权与种类扩展）", "《算法竞赛进阶指南》0x41 并查集"],
)]
