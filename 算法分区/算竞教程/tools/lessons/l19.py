# -*- coding: utf-8 -*-
"""第 19 节 · 构造思想与不变量思维"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ---------------------------------------------------------------- 本节概述
SEC.append(P("构造题（Constructive Algorithms）没有固定数据结构模板，要求“判别是否存在合法方案，存在则输出任意一组”。"
             "本节按两条主线展开：<b>主题一</b>用不变量划出无解边界并用逆向差商构造排列；<b>主题二</b>掌握位运算下界取等与棋盘多米诺镜像配对两种高频短代码构造。"))
SEC.append(Q("构造题不是靠猜：先找不变量咬死无解边界，再把目标结果写成最规整的形式反推输入，就能把指数级解空间压缩成几行公式。"))

# ================================================================ 主题一：不变量判无解与逆向差商构造
SEC.append(INTRO(
    "不变量思维与逆向构造：构造题的标准化工具箱",
    what=[
        P("<b>不变量</b>是在题目允许的一切变换下保持不变（或单调变化）的量，例如总和奇偶性、模 n 余数、异或和、染色差或完美匹配。"
          "<b>逆向构造</b>则是先钦定最规整的目标结果形态，再通过做差、做商或配对直接反推出输入方案。"),
    ],
    can=[
        L([
            "用不变量一刀切出“无解的必要条件”，分清是真无解还是没找到解；",
            "把 n! 或 2<sup>n</sup> 的搜索空间压缩为 O(n) 乃至 O(1) 公式构造；",
            "配合本地暴力 Checker 对 n = 1..20 全量校验，杜绝“小样例碰巧对”的归纳陷阱。",
        ]),
    ],
    frame=[
        T(["常见不变量 / 武器", "核心作用", "本节典型应用"], [
            ["总和 / 乘积模 n", "锁定无解必要条件（如奇数总和 ≡ 0、合数整除 (n-1)!）", "P3599 前缀和/前缀积互异"],
            ["逆向做差 / 做商", "先钦定目标前缀序列，再反推相邻元素", "P3599 摆动前缀和、线性逆元差商"],
            ["位运算不等式", "证出答案不变量下界并构造取等方案", "P5514 分组最小异或权和"],
            ["1×2 骨牌完美匹配", "给出确定性镜像应答必胜策略", "P4136 棋盘移动博弈"],
        ]),
        DIAG("steps", cap="构造题标准四步思维流程",
             items=[
                 "小规模打表（n = 1..6 枚举合法解）",
                 "提取不变量（奇偶/模余/异或/配对判无解）",
                 "逆向构造特解（先定目标形态再反推输入）",
                 "证明完备性（核对边界 n=1、奇偶、质合数）",
             ]),
        DIAG("compare", cap="局部盲目试错 vs 不变量 + 逆向构造",
             left=("局部盲目试错", [
                 "在 n! 种排列或 2^n 种操作里凭直觉修修补补",
                 "看 1~2 个小样例猜公式，换到 n=6 或 n=4 立刻反例 WA",
                 "无法分清是「真的无解」还是「自己没构造出来」",
             ]),
             right=("不变量 + 逆向构造", [
                 "先提炼不变量（总和、奇偶、异或、匹配），一口锁定无解必要条件",
                 "先写最规整的目标态（摆动前缀和、递增前缀积、骨牌配对）再反推输入",
                 "必要性与充分性同步闭合，代码短小且逻辑严密",
             ])),
    ],
    cover="覆盖：不变量类型、四步构造流程与逆向思维框架",
    think=[
        ("在 Task 1（前缀和模 n 互异）中，有同学在样例 n = 8 时发现倒序排列 [8, 7, 6, 5, 4, 3, 2, 1] 也能过，为什么不能直接推广到所有偶数 n？",
         "结论：倒序排列在 n = 6 时立刻 WA，因为它无法保证前缀和模 n 互异。理由：n = 6 时倒序排列 [6, 5, 4, 3, 2, 1] 的前缀和模 6 依次为 0, 5, 3, 0, 2, 3，第 1 项与第 4 项同为 0、第 3 项与第 6 项同为 3；仅凭单个样例 n = 8 碰巧合法就猜规律极其危险。常见错路：看到样例输出一个好看的数列就不做一般性证明直接提交。"),
    ],
))

SEC.append(DERIVE(
    "如何用总和不变量判无解，并用逆向差分写出排列？",
    [P("构造 1..n 的排列使所有前缀和 S<sub>1</sub>..S<sub>n</sub> 模 n 两两不同（遍历 0..n-1）。面对 n! 种排列，怎么一眼锁定无解条件并一步写出通解？")],
    [
        ("锁定元素 n 的位置 + 总和不变量判无解",
         [P("元素 n ≡ 0 (mod n)，若放在位置 k ≥ 2 则 S<sub>k</sub> ≡ S<sub>k-1</sub> (mod n) 必撞车，故 <b>n 必须放第 1 位</b>（S<sub>1</sub> ≡ 0）。"),
          P("末项总和是不变量 S<sub>n</sub> = n(n + 1) / 2：当 <b>n &gt; 1 为奇数</b>时 (n+1)/2 为整数，故 S<sub>n</sub> ≡ 0 ≡ S<sub>1</sub> (mod n)，严格无解；仅 <b>n = 1 或偶数</b>可能有解。")],
         [P("验算 n = 3：总和 6 ≡ 0 (mod 3)，必然与 S<sub>1</sub> 撞车；n = 1 只有一项不冲突。")]),
        ("逆向构造：钦定摆动前缀和，作差分反推排列",
         [P("对偶数 n，逆向指定目标前缀和 <code>S mod n = [0, +1, -1, +2, -2, …, n/2]</code>，再取相邻差分 <code>a[i] = (S[i] - S[i-1]) mod n</code>："),
          T(["下标 i", "目标前缀和 S_i (mod n)", "所需差分 a_i = (S_i - S_{i-1}) mod n", "覆盖的元素集合"], [
              ["i = 1", "0", "a_1 = n", "唯一 0 余数元素 {n}"],
              ["偶数 i = 2k (1 ≤ k ≤ n/2)", "+k", "k - (-(k-1)) = 2k - 1 = i - 1", "全部奇数 {1, 3, 5, …, n-1}"],
              ["奇数 i = 2k+1 (1 ≤ k ≤ n/2-1)", "-k (即 n - k)", "(-k) - k = -2k ≡ n - 2k = n - i + 1", "全部非 n 偶数 {n-2, n-4, …, 2}"],
          ])],
         [P("验证 n = 6：公式直接给出 <code>a = [6, 1, 4, 3, 2, 5]</code>，前缀和模 6 为 <code>[0, 1, 5, 2, 4, 3]</code>，严格遍历 0..5 无一重复！")])],
    [P("总和不变量划出「n = 1 或偶数」的必要条件；逆向摆动前缀和取差分直接证明该条件也充分。前缀积任务沿用同一思路：先定前缀积 1..p-1, 0，再逆向做商 <code>i · inv[i-1] mod p</code>。")],
    cover="覆盖：总和同余不变量 / 逆向差分构造法",
    think=[
        ("为什么在 Task 2（前缀积模 n 互异）里，n = 4 是合数却有解，而所有大于 4 的合数全部无解？",
         "结论：因为 n 必须放在最后一位，所以前 n-1 项之积 (n-1)! 不能被 n 整除，而 n = 4 是唯一满足 n 不整除 (n-1)! 的合数。理由：当 n > 4 为合数时，若 n = p·q (1 < p < q < n) 则 p 和 q 都在 1..n-1 中，故 n | (n-1)!；若 n = p^2 (p >= 3) 则 p 与 2p 均小于 p^2，都在 1..n-1 中，故 p^2 | (n-1)!；唯独 n = 4 = 2^2 时 2p = 4 不在 1..3 中，(4-1)! = 6 不被 4 整除，且 [1, 3, 2, 4] 合法。常见错路：以为只有质数和 1 有解，漏掉特例 n = 4。"),
    ],
))

SEC.append(WALK(
    "前缀和与前缀积模 n 互异的双任务构造",
    [P('例题 · Koishi Loves Construction · <a href="https://www.luogu.com.cn/problem/P3599" target="_blank" rel="noopener">洛谷 P3599</a> <span class="badge diff">提高+/省选-</span> —— '
       '给定任务 X ∈ {1, 2} 与 T 组正整数 n（≤ 10<sup>5</sup>），分别构造 1..n 排列使前缀和（X=1）或前缀积（X=2）模 n 互异；无解输出 <code>0</code>，有解输出 <code>2</code> 及排列。'),
     C("输入：\n1 1\n8\n输出：\n2 8 1 6 3 4 5 2 7", "样例（合法构造之一）")],
    [
        ("① Task 1：偶数交替差分构造",
         [C(r'''void solve_sum(int n) {
    if (n == 1) { cout << "2 1\n"; return; }
    if (n % 2 == 1) { cout << "0\n"; return; }
    cout << "2 " << n;
    for (int i = 2; i <= n; ++i)
        cout << ' ' << (i % 2 == 0 ? i - 1 : n - i + 1);
    cout << '\n';
}''', "Task 1 构造"),
          DIAG("flow", cap="P3599 双任务不变量判定与构造流程", items=[
              "读入任务编号 X 与整数 n",
              {"q": "X == 1（前缀和模 n 互异）？", "yes": "n=1 或偶数有解：a[1]=n，交替输出 i-1 与 n-i+1；奇数>1输出 0", "no": "进入 Task 2（前缀积模 n 互异）"},
              {"q": "n == 1 或 n == 4 或 n 为质数？", "yes": "n=1 输出 1；n=4 输出 1 3 2 4；质数 p 线性求逆元输出 i·inv[i-1] mod p", "no": "合数 n > 4 必有 n | (n-1)!，直接输出 0"},
          ])],
         [P("偶数下标输出全部奇数 <code>1, 3, …, n-1</code>，奇数下标输出全部非 n 偶数 <code>n-2, …, 2</code>，首项为 n，恰好覆盖 1..n。")]),
        ("② Task 2：质数线性逆元差商 + n = 4 特判",
         [P("数字 n 必须放末位；当 n = p 为质数时钦定前缀积为 1..p-1, 0，令 <code>a[i] = i · inv[i-1] mod p = (1 + inv[i-1]) mod p</code>，随 <code>i-1</code> 遍历 1..p-2 恰好不重不漏覆盖 2..p-1。"),
          C(r'''void solve_prod(int n) {
    if (n == 1) { cout << "2 1\n"; return; }
    if (n == 4) { cout << "2 1 3 2 4\n"; return; }
    if (!is_prime(n)) { cout << "0\n"; return; }
    vector<long long> inv(n, 0);
    inv[1] = 1;
    for (int i = 2; i < n; ++i) inv[i] = (n - n / i) * inv[n % i] % n;
    cout << "2 1";
    for (int i = 2; i <= n - 1; ++i) cout << ' ' << (1LL * i * inv[i - 1] % n);
    cout << ' ' << n << '\n';
}''', "Task 2 构造")],
         [P("线性递推逆元 O(n) 省掉快速幂 log；特判 <code>n == 4</code> 不可或缺，且乘积必须 <code>1LL *</code> 防 <code>int</code> 溢出。")]),
        ("③ 完整程序（P3599）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

bool is_prime(int n) {
    if (n < 2) return false;
    for (int d = 2; 1LL * d * d <= n; ++d) {
        if (n % d == 0) return false;
    }
    return true;
}

void solve_sum(int n) {
    if (n == 1) { cout << "2 1\n"; return; }
    if (n % 2 == 1) { cout << "0\n"; return; }
    cout << "2 " << n;
    for (int i = 2; i <= n; ++i) {
        cout << ' ' << (i % 2 == 0 ? i - 1 : n - i + 1);
    }
    cout << '\n';
}

void solve_prod(int n) {
    if (n == 1) { cout << "2 1\n"; return; }
    if (n == 4) { cout << "2 1 3 2 4\n"; return; }
    if (!is_prime(n)) { cout << "0\n"; return; }
    vector<long long> inv(n, 0);
    inv[1] = 1;
    for (int i = 2; i < n; ++i) {
        inv[i] = (n - n / i) * inv[n % i] % n;
    }
    cout << "2 1";
    for (int i = 2; i <= n - 1; ++i) {
        cout << ' ' << (1LL * i * inv[i - 1] % n);
    }
    cout << ' ' << n << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int X, T;
    if (!(cin >> X >> T)) return 0;
    while (T--) {
        int n;
        cin >> n;
        if (X == 1) solve_sum(n);
        else solve_prod(n);
    }
    return 0;
}''', "完整代码（P3599）")],
         [P("每组 O(n)；验算 Task 2 n = 5：输出 <code>2 1 2 4 3 5</code>，前缀积模 5 依次为 1, 2, 3, 4, 0，完全互异。")]),
    ],
    [P("竞赛用法：「不变量判无解 + 先定前缀目标逆向做差/做商」是排列构造核心模板。坑点：Task 2 漏特判 n = 4 或 n = 1；<code>i * inv[i - 1]</code> 忘转 <code>long long</code> 溢出。")],
    cover="覆盖：洛谷 P3599 / 前缀和与前缀积逆向构造",
    tags=["模型：逆向差商构造", "O(n) 线性", "坑：漏特判 n=4"],
    think=[
        ("Task 2 中如果把 1LL * i * inv[i - 1] % n 里的 inv[i - 1] 改用 int 存且不写 1LL，会在什么规模下出错？",
         "结论：当质数 n > 46340 时，i * inv[i - 1] 最大可接近 n^2 > 2.147 × 10^9，直接溢出 32 位 int 产生负数或错误余数 WA。理由：题目范围 n ≤ 10^5，大于 √(2^31 - 1) ≈ 46340 的质数（如 99991）在测试点中必然出现。常见错路：只用小质数 5、7、11 自测通过，忽略大质数乘法溢出。"),
    ],
))

# ================================================================ 主题二：下界取等与配对镜像构造
SEC.append(INTRO(
    "下界取等与镜像配对：两种高频短代码构造模型",
    what=[
        P("两类常见思维构造：① <b>下界取等</b>——用全局不变量不等式直接证明任意方案答案 ≥ 某常量，再给出恰好取等的极简构造；"
          "② <b>镜像配对</b>——在棋盘或二分图上显式构造 1×2 骨牌完美匹配，让胜者每步沿着匹配边做确定性应答。"),
    ],
    can=[
        L([
            "把看似需要分组 DP 的问题坍缩成 O(n) 单遍扫描（如异或权和下界）；",
            "把网格 / 图上不重复路径博弈转化为 O(1) 匹配存在性判定，避免“只数奇偶”的疏漏。",
        ]),
    ],
    frame=[
        T(["构造模型", "第一步：不变量 / 边界", "第二步：显式构造"], [
            ["下界取等（位运算）", "a + b = (a ^ b) + 2(a &amp; b) ⇒ a ^ b ≤ a + b", "全体归为一组，总权和恰好等于总异或和"],
            ["镜像配对（棋盘博弈）", "整盘或删起点后的子图存在 1×2 完美匹配", "对手踏入某张骨牌一格，胜者立刻走另一格"],
        ]),
    ],
    cover="覆盖：下界放缩取等与多米诺镜像配对模型",
))

SEC.append(WALK(
    "用法 · 位运算不变量与下界取等构造",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5514" target="_blank" rel="noopener">洛谷 P5514 [MtOI2019] 永夜的报应</a> <span class="badge diff">普及-</span> —— '
       '将 n（≤ 10<sup>6</sup>）个非负整数分成若干非空组，每组权值为组内异或和，求各组权值之和的最小值。'),
     C("输入：\n3\n1 2 5\n输出：\n6", "样例")],
    [
        ("① 不变量放缩：a ^ b ≤ a + b，全体归为一组即取等",
         [P("按位异或是不带进位加法，满足 <code>a + b = (a ^ b) + 2(a &amp; b) ≥ a ^ b</code>。归纳知任意分组各组异或和相加 ≥ 各组再异或 = 全体总异或和 <code>X</code>（分组操作下的绝对不变量），将全部数归为 1 组恰好取到下界 <code>X</code>。"),
          C(r'''long long ans = 0, x;
for (int i = 0; i < n; ++i) {
    cin >> x;
    ans ^= x;                           // 全体合并为一组取到严格下界
}''', "下界取等一行解")],
         [P("一旦不变量给出可达下界，就无需写任何分组 DP 或贪心搜索。")]),
        ("② 完整程序（P5514）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    long long ans = 0, x;
    for (int i = 0; i < n; ++i) {
        cin >> x;
        ans ^= x;
    }
    cout << ans << '\n';
    return 0;
}''', "完整代码（P5514）")],
         [P("O(n) 时间、O(1) 空间，n = 10<sup>6</sup> 必须关同步流；样例 <code>1 ^ 2 ^ 5 = 6</code>。")]),
    ],
    [P("竞赛用法：「先证答案 ≥ 某不变量，再构造取等方案」是高分思维题常见短代码杀招。坑点：看到“分组求最值”条件反射套区间 DP。")],
    cover="覆盖：位运算不变量 / 下界取等构造 / 洛谷 P5514",
    tags=["模型：下界取等构造", "O(n)", "坑：盲目套 DP"],
))

SEC.append(WALK(
    "用法 · 棋盘多米诺配对构造与奇偶不变量",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4136" target="_blank" rel="noopener">洛谷 P4136 谁能赢呢？</a> <span class="badge diff">普及-</span> —— '
       'n × n（≤ 10000）棋盘左上角放石子，Alice 先手、Bob 后手轮流上下左右移一格到未访问格，无路可走判负，多组（以 0 结束）求胜者。'),
     C("输入：\n2\n0\n输出：\nAlice", "样例")],
    [
        ("① 显式构造 1×2 多米诺骨牌完美匹配",
         [L([
             "<b>n 为偶数：</b>每行横向两两配对覆盖整盘，Alice 第一步走起点所在骨牌的另一格，此后总沿 Bob 踏入骨牌的匹配边走，<b>Alice 必胜</b>。",
             "<b>n 为奇数：</b>去掉起点 (1,1) 后，第 1 行余下 n−1 格横向配对，下方 (n−1)×n 矩形纵向配对，覆盖余下全部 n<sup>2</sup>−1 格，Bob 沿匹配边镜像应答，<b>Bob 必胜</b>（n = 1 无路可走同样 Bob 胜）。",
         ]),
          C(r'''int n;
while (cin >> n && n != 0) {
    cout << (n % 2 == 0 ? "Alice\n" : "Bob\n");
}''', "配对结论与多组读入")],
         [P("仅靠“剩余格数奇偶”不严密（棋盘不一定走满），而完美匹配构造直接给出了确定性必胜策略。")]),
        ("② 完整程序（P4136）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    while (cin >> n && n != 0) {
        cout << (n % 2 == 0 ? "Alice\n" : "Bob\n");
    }
    return 0;
}''', "完整代码（P4136）")],
         [P("单组 O(1)；核对 n = 2：配对 {(1,1),(1,2)} 与 {(2,1),(2,2)}，Alice 走 (1,2) → Bob 走 (2,2) → Alice 走 (2,1) 必胜。")]),
    ],
    [P("竞赛用法：网格与图上不重复路径博弈中，黑白染色不变量与 1×2 骨牌完美匹配是两大核心工具。坑点：带障碍棋盘不能只凭总格数奇偶猜结论。")],
    cover="覆盖：多米诺配对构造 / 奇偶不变量 / 洛谷 P4136",
    tags=["模型：配对镜像构造", "O(1) 判定", "坑：带障碍不能只看奇偶"],
    think=[
        ("如果把 P4136 改成 3 × 3 棋盘但额外挖掉中心格子 (2, 2)，总可用格数变成了 8（偶数），是不是就能直接套用「偶数格先手赢」的结论？",
         "结论：完全不能直接套用，必须重新检查二分图完美匹配（本题挖掉 (2, 2) 后剩余 8 格其实仍构成一个 8 元环，存在完美匹配，先手依然胜，但若挖掉 (1, 2) 与 (2, 1) 则先手一步也走不了直接输！）。理由：棋盘是二分图，不变量除了奇偶还有黑白格数量差以及连通性；如果把起点的相邻格全封死，哪怕剩下 100 个偶数格先手也会立刻判负。常见错路：把「完美匹配必胜」简记成「点数偶数先手胜」。"),
    ],
))

# ---------------------------------------------------------------- 易错与动手复现
SEC.append(WARN("构造与不变量题最容易犯的 4 个错", [
    "<b>错 1（小样例归纳陷阱）：</b>只验了 n = 2, 4, 8 就以为公式普适，漏掉 n = 1、n = 4、n = 6 等临界特例；写完构造公式后必须手写暴力检查器（checker）对 n = 1..20 全量验证。",
    "<b>错 2（只证必要不证充分，或反过来）：</b>发现 n 为奇数无解后，没有确认所有偶数都能构造出来；务必同时给出严谨的无解证明与一般化的构造式。",
    "<b>错 3（把「总和/奇偶不变量」当成唯一条件）：</b>棋盘或图上构造还受连通性与局部度数限制，必须检验构造出的解是否满足题目全部约束。",
    "<b>错 4（邻项交换不变量漏查严格弱序）：</b>构造最优排列时，若自定义比较函数不满足传递性（如皇后游戏直接比 min(a_i, b_j) &lt; min(a_j, b_i)），<code>std::sort</code> 会出现乱序甚至越界 RE。",
]))

SEC.append(REPRO(
    "为 P3599 编写一个 20 行的本地 Special Judge 检查程序（验证输出是 1..n 的排列且所有前缀和 / 前缀积模 n 互异），对 n = 1..50 全部自动检验你的构造输出。",
    "尝试把 P2123（皇后游戏）的比较器故意写成不满足传递性的 <code>min(x.a, y.b) &lt; min(y.a, x.b)</code>，构造 3 个大臣的反例观察排序结果如何随初始顺序改变。",
))

# ---------------------------------------------------------------- 数学补给
M = MATH("邻项交换不变量与严格弱序（Strict Weak Ordering）", [
    P("很多最优排列构造题通过「交换相邻两项 i, i+1 是否使代价不增」来导出排序规则。设交换后代价更优的条件给出二元关系 x ≺ y。要能安全地交给 <code>std::sort</code>，关系 ≺ 必须构成<b>严格弱序</b>，核心检验三条：① 非自反（x ≺ x 恒假）；② 非对称（x ≺ y ⇒ ¬(y ≺ x)）；③ 不可比性的传递性（若 x 与 y 不可比、y 与 z 不可比，则 x 与 z 不可比）。"),
    P("在国王游戏（P1080）中，邻项交换得到 a<sub>i</sub>b<sub>i</sub> &lt; a<sub>j</sub>b<sub>j</sub>，它是实数标量键 f(x) = a·b 的直接比较，天然满足严格弱序。而在皇后游戏（P2123）中，直接邻项交换得到 min(a<sub>i</sub>, b<sub>j</sub>) &lt; min(a<sub>j</sub>, b<sub>i</sub>)，当存在 a = b 的元素时不可比性不传递（例如 (2,2) 与 (1,3)、(3,1) 均不可比，但 (1,3) 严格优先于 (3,1)），必须改写为 Johnson 三段分类键 <code>d = sgn(a - b)</code> 才能保证严格弱序！"),
])

# ---------------------------------------------------------------- 自测清单
CHECK = [
    "面对构造题能熟练按「打表观察 → 提不变量判无解 → 逆向构造特解 → 写 Checker 验边界」四步推进。",
    "能独立证明 P3599 两个任务的无解必要条件（奇数总和同余 0；合数 n > 4 整除 (n-1)!）并默写线性构造。",
    "能识别邻项交换条件何时破坏严格弱序，并掌握 Johnson 三段分段排序的标准写法。",
]

# ---------------------------------------------------------------- 挑战题 1 与挑战题 2
CH1 = CH(
    "[NOIP 2012 提高组] 国王游戏", "P1080", "普及+/提高", "https://www.luogu.com.cn/problem/P1080",
    [P("国王站在队首，后方排成一列 n（1 ≤ n ≤ 1000）位大臣。每人左右手各写有一个正整数 a<sub>i</sub>、b<sub>i</sub>（1 ≤ a<sub>i</sub>, b<sub>i</sub> &lt; 10000）。每位大臣获得的金币数等于「排在他前面所有人左手数字的乘积」除以「他自己右手数字」向下取整。重新排列 n 位大臣的顺序，使获奖最多的大臣所得金币数尽可能少。")],
    sample="输入：\n3\n1 1\n2 3\n7 4\n4 6\n\n输出：\n2",
    hint=[
        "使用邻项交换法：设前面所有人的左手乘积为 P，比较相邻两位大臣 (a1, b1) 与 (a2, b2) 交换前后两者获奖的最大值。",
        "由于最多 1000 个小于 10000 的数相乘，乘积高达 4000 位十进制数，需要用到第 11 节的高精乘低精与高精除低精！",
    ],
    idea=[
        "邻项交换不变量：若 (a1, b1) 排在 (a2, b2) 前更优，则 max(P/b1, P·a1/b2) <= max(P/b2, P·a2/b1)。因 a1, a2 >= 1，必有 P/b1 <= P·a2/b1 且 P/b2 <= P·a1/b2，故不等式等价于 a1/b2 <= a2/b1，即 a1·b1 <= a2·b2。",
        "按 a_i * b_i 升序排列全部 n 位大臣（严格弱序成立）。",
        "维护高精度前缀左手乘积 prod（初始为国王左手 a_0），对每位大臣做高精除低精 prod / b_i 更新高精度最大值 ans，再做高精乘低精 prod *= a_i。时间 O(n · L)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int BASE = 10000;
const int WIDTH = 4;

void mul_int(vector<int>& a, int k) {
    long long carry = 0;
    for (size_t i = 0; i < a.size(); ++i) {
        carry += 1LL * a[i] * k;
        a[i] = (int)(carry % BASE);
        carry /= BASE;
    }
    while (carry > 0) {
        a.push_back((int)(carry % BASE));
        carry /= BASE;
    }
}

vector<int> div_int(const vector<int>& a, int b) {
    vector<int> q(a.size(), 0);
    long long rem = 0;
    for (int i = (int)a.size() - 1; i >= 0; --i) {
        rem = rem * BASE + a[i];
        q[i] = (int)(rem / b);
        rem %= b;
    }
    while (q.size() > 1 && q.back() == 0) q.pop_back();
    return q;
}

bool big_less(const vector<int>& a, const vector<int>& b) {
    if (a.size() != b.size()) return a.size() < b.size();
    for (int i = (int)a.size() - 1; i >= 0; --i) {
        if (a[i] != b[i]) return a[i] < b[i];
    }
    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    int ka, kb;
    cin >> ka >> kb;
    vector<pair<int, int>> p(n);
    for (int i = 0; i < n; ++i) cin >> p[i].first >> p[i].second;
    sort(p.begin(), p.end(), [](const pair<int, int>& x, const pair<int, int>& y) {
        return 1LL * x.first * x.second < 1LL * y.first * y.second;
    });
    vector<int> prod = {ka}, ans = {0};
    if (prod[0] >= BASE) { prod.push_back(prod[0] / BASE); prod[0] %= BASE; }
    for (int i = 0; i < n; ++i) {
        auto cur = div_int(prod, p[i].second);
        if (big_less(ans, cur)) ans = cur;
        mul_int(prod, p[i].first);
    }
    cout << ans.back();
    for (int i = (int)ans.size() - 2; i >= 0; --i) {
        cout << setw(WIDTH) << setfill('0') << ans[i];
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("1LL * x.first * x.second < 1LL * y.first * y.second", "邻项交换唯一导出的严格弱序排序键 a_i * b_i"),
        ("const int BASE = 10000", "b_i < 10000，高精除低精时 rem * BASE < 10^8，完全安全且比单进制快 4 倍"),
        ("if (big_less(ans, cur)) ans = cur", "必须对所有 n 位大臣的奖金取最大值，不能只看最后一位大臣"),
    ],
    pitfalls=[
        "误以为排在最后一位的大臣一定拿得最多（当倒数第二位 b 极小而最后一位 b 极大时，倒数第二位远多于最后一位），必须逐位更新 ans。",
        "直接用 unsigned long long 算左手乘积导致后 60% 测试点全部溢出 WA。",
    ],
)

CH2 = CH(
    "皇后游戏", "P2123", "提高+/省选-", "https://www.luogu.com.cn/problem/P2123",
    [P("多组数据（T ≤ 10）。每组有 n（1 ≤ n ≤ 20000）位大臣，每人左右手各有正整数 a<sub>i</sub>、b<sub>i</sub>（≤ 10<sup>9</sup>）。排好队后，第 1 位大臣奖金 c<sub>1</sub> = a<sub>1</sub> + b<sub>1</sub>，第 i（i ≥ 2）位大臣奖金 c<sub>i</sub> = max(c<sub>i-1</sub>, ∑<sub>j=1..i</sub> a<sub>j</sub>) + b<sub>i</sub>。重新排列队伍顺序，使最大奖金（即 c<sub>n</sub>）最小。")],
    sample="输入：\n1\n3\n4 1\n2 2\n1 2\n\n输出：\n8",
    hint=[
        "展开递推式发现 c_n = max_{1 <= k <= n} (∑_{j=1..k} a_j + ∑_{j=k..n} b_j)，这与经典的流水线双机器调度（Johnson 法则）完全等价！",
        "直接写 min(a_i, b_j) < min(a_j, b_i) 会破坏严格弱序的传递性！必须按 d_i = sgn(a_i - b_i) 分成三组（a < b、a == b、a > b）分别排序。",
    ],
    idea=[
        "邻项交换推出最优局部条件为 min(a_i, b_j) <= min(a_j, b_i)。为满足 std::sort 的严格弱序，按 Johnson 法则将大臣分为三类：",
        "1. d = -1（a_i < b_i）：放在最前，组内按 a_i 升序排列；",
        "2. d = 0（a_i == b_i）：放在中间，组内任意顺序等价；",
        "3. d = +1（a_i > b_i）：放在最后，组内按 b_i 降序排列。",
        "排好序后按题意递推计算 sumA 与 c，输出最终的 c_n。时间 O(n log n)，注意 sumA 与 c 必须用 long long。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Node {
    long long a, b;
    int d;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n;
        cin >> n;
        vector<Node> v(n);
        for (int i = 0; i < n; ++i) {
            cin >> v[i].a >> v[i].b;
            if (v[i].a < v[i].b) v[i].d = -1;
            else if (v[i].a == v[i].b) v[i].d = 0;
            else v[i].d = 1;
        }
        sort(v.begin(), v.end(), [](const Node& x, const Node& y) {
            if (x.d != y.d) return x.d < y.d;
            if (x.d <= 0) return x.a < y.a;
            return x.b > y.b;
        });
        long long sumA = 0, c = 0;
        for (const auto& x : v) {
            sumA += x.a;
            c = max(c, sumA) + x.b;
        }
        cout << c << '\n';
    }
    return 0;
}''',
    explain=[
        ("if (x.d != y.d) return x.d < y.d", "先按 Johnson 三类标签 (-1, 0, +1) 划分大段，彻底消除不可比性传递漏洞"),
        ("if (x.d <= 0) return x.a < y.a; return x.b > y.b;", "第一段按 a 升序、第三段按 b 降序，任意两项之间严格弱序完备"),
        ("c = max(c, sumA) + x.b", "因 b_i > 0，c_i 严格递增，循环结束时的 c 就是全体最大奖金 c_n"),
    ],
    pitfalls=[
        "直接用 min(x.a, y.b) < min(y.a, x.b) 当 sort 比较函数：数据里只要混入 a == b 的元素就会破坏严格弱序，在洛谷数据上直接 WA。",
        "a_i, b_i 最高 10^9、n 最高 20000，sumA 与 c 可达 2 × 10^13，开成 int 必溢出。",
    ],
)

LESSONS = [LESSON(
    19, "构造思想与不变量思维",
    "建立「不变量判无解 + 逆向构造特解」的标准解题框架，掌握同余差商、位运算下界、骨牌配对与 Johnson 严格弱序。",
    70, ["构造", "不变量", "奇偶性"], "提高-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 构造与贪心专题", "《算法竞赛进阶指南》贪心与构造章节"],
)]
