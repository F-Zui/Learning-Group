# -*- coding: utf-8 -*-
"""第 40 节 · 最大公约数、同余与快速幂"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

SEC.append(P("上一节把数拆成质数，这一节处理“两个数的公共结构”和“大指数”。"
             "本节按三个主题展开：先讲 <b>gcd / lcm 与 __int128 防溢出</b>，再讲 O(log b) 算大指数的 <b>快速幂</b>，最后用 <b>扩展欧几里得与模逆元</b> 解决“除法取模”与线性同余方程。"))

SEC.append(Q("gcd(a, b) = gcd(b, a mod b)，递归到 b = 0 就得到答案；"
             "a<sup>b</sup> mod m 只要把 b 拆成二进制，31 轮乘法就能算完。"))

SEC.append(T(["要做的事", "数据规模", "用什么", "复杂度"], [
    ["两个数的 gcd", "a, b ≤ 10^18", "辗转相除", "O(log min(a,b))，≤ 95 步"],
    ["两个数的 lcm", "结果 ≤ 9.2×10^18", "a / gcd * b，先除后乘", "同上"],
    ["a·x ≡ 1 (mod m) 的逆元", "m ≤ 10^9", "扩展欧几里得 / 费马小定理", "O(log m)"],
    ["a^b mod m", "b ≤ 10^18", "快速幂", "O(log b)"],
    ["两个 10^18 的数相乘再取模", "mod ≤ 10^18", "__int128", "O(1)"],
]))

# ================================================================ 主题一：gcd、lcm 与 __int128
SEC.append(INTRO(
    "gcd、lcm 与 __int128：公共基础与防溢出工具",
    what=[
        P("辗转相除利用 <code>gcd(a, b) = gcd(b, a mod b)</code> 把公因子问题压缩到对数步；"
          "<code>lcm</code> 通过 <code>a / gcd * b</code> 先消公因子防中间溢出；"
          "当两个 10<sup>18</sup> 量级的数必须相乘再取模（中间值达 10<sup>36</sup>）时，用 GCC 的 <code>__int128</code>（范围 ±1.7×10<sup>38</sup>）托底。"),
    ],
    can=[
        L([
            "O(log min(a, b))（a, b ≤ 10<sup>18</sup> 时 ≤ 95 步）求最大公约数与最小公倍数；",
            "C++17 直接调 <code>std::gcd(a, b)</code>（&lt;numeric&gt;，返回非负且支持 <code>gcd(x, 0) = |x|</code>）；",
            "O(1) 把 10<sup>36</sup> 级乘积抬到 128 位算完取模再降回 <code>long long</code>。",
        ]),
    ],
    frame=[
        T(["工具 / 写法", "核心规矩与陷阱"], [
            ["std::gcd(a, b)", "两参数类型必须完全相同（<code>gcd(3, 4LL)</code> 会 CE）；统一用 <code>long long</code>。"],
            ["手写辗转相除", "出口必为 <code>b == 0</code>（写 <code>b == 1</code> 会除零 RE）；含负数先取绝对值。"],
            ["lcm", "必须写 <code>a / gcd(a, b) * b</code>（先除后乘）；<code>a * b / gcd</code> 会在 4×10<sup>9</sup> 时溢出。"],
            ["__int128", "强转须在乘法前：<code>(__int128)a * b % m</code>；不能直接 <code>cin/cout</code>，需按位递归输出；仅 GCC/Clang 支持。"],
        ]),
        C(r'''// ① 手写 gcd（不依赖 C++17）
long long myGcd(long long a, long long b) {
    while (b) { long long t = a % b; a = b; b = t; }
    return a;
}
// ② 防溢出 lcm 与 128 位乘法取模
long long myLcm(long long a, long long b) { return a / gcd(a, b) * b; }
long long mulMod(long long a, long long b, long long m) {
    return (long long)((__int128)a * b % m);
}
// ③ 打印 __int128
void print128(__int128 x) {
    if (x < 0) { putchar('-'); x = -x; }
    if (x > 9) print128(x / 10);
    putchar('0' + (int)(x % 10));
}''', "gcd / lcm / __int128 最小框架"),
        DIAG("flow", cap="辗转相除的整趟：每轮把 (a, b) 换成 (b, a mod b)，b 归零那一刻就是答案", items=[
            "读入 a、b（都声明成 long long）",
            {"c": "t = a % b;  a = b;  b = t;", "t": "一步就把两个数换成 (b, a mod b)：规模一定变小，所以最多 95 步"},
            {"q": "b == 0 吗？", "yes": "返回 a —— 此刻的 a 就是 gcd。出口必须是 b == 0，写成 b == 1 会除零",
             "no": "回到上一行，再换一次"},
            "gcd(48, 18) 的实际轨迹：(48,18) → (18,12) → (12,6) → (6,0)，答案 6",
        ]),
    ],
    cover="覆盖：std::gcd / lcm 先除后乘 / __int128 乘法取模",
    think=[
        ('gcd(a, b) = gcd(b, a mod b) 为什么成立？请用“a、b 的公因子集合 = b、a mod b 的公因子集合”这个角度写出证明。', '两边公因子集合相等，所以最大元相等。① 若 d | a 且 d | b，由 a mod b = a − (a/b)·b 得 d | (a mod b)，故 d 也是 b 与 a mod b 的公因子；② 反过来若 d | b 且 d | (a mod b)，则 d | ((a/b)·b + (a mod b)) = a，故 d 也是 a、b 的公因子。两个方向合起来，两个集合相同，最大元自然相同。常见错路：只写方向 ①，那只能得到 gcd(a,b) ≤ gcd(b, a mod b)，推不出相等；还有忘了 b ≠ 0 这个前提（a mod b 要有定义）。'),
    ],
))

SEC.append(DERIVE(
    "辗转相除为何 ≤ 95 步，以及防溢出的两条乘法规矩",
    [P("朴素从 min(a, b) 往下找公因子对 10<sup>18</sup> 不可行；即使求出了 gcd，直写 <code>a * b / gcd</code> 或 <code>a * b % m</code> 也会在大数据点莫名输出负数。")],
    [
        ("每两步至少折半，相邻斐波那契数是最坏输入",
         [P("每轮 <code>(a, b) → (b, a mod b)</code> 中 <code>a mod b &lt; b</code> 严格缩小；增长最慢的反向序列正是斐波那契数列，而 F<sub>95</sub> 已超出 10<sup>18</sup>，因此 64 位整数最多 95 步必停。")],
         [P("手写版若允许负数，必须先取绝对值，否则 C++ 负余数会导致边界异常。")]),
        ("先除后乘消公因子，避开 lcm 中间值爆炸",
         [DIAG("compare", cap="同一组 a = b = 4×10⁹：只有先除后乘，中间值才不会冲出 long long",
               left=("a * b / gcd（错）", [
                   "a = b = 4×10⁹，gcd = 4×10⁹",
                   "先算 a·b = 1.6×10¹⁹",
                   "long long 上限只有 9.22×10¹⁸ → 有符号溢出（未定义行为）",
                   "结果变成负数或完全无关的数，再除也没救了",
                   "症状：小数据全对，大数据点输出负数"]),
               right=("a / gcd * b（对）", [
                   "先算 a / gcd = 1（gcd 一定整除 a，不丢精度）",
                   "再乘 b = 4×10⁹",
                   "中间值最大就是最终答案本身，永远不会超过 lcm",
                   "同一组数据，答案正确"]),
               note="两种写法数学上恒等（a·b/g = (a/g)·b），差别只在中间值：一个是 10¹⁹，一个是 10⁹")],
         [P("若 lcm 本身超过 9.22×10<sup>18</sup>，任何 <code>long long</code> 写法都装不下，只能换 <code>__int128</code>。")]),
        ("10¹⁸ 乘法取模：强转必须写在乘法之前",
         [P("<code>(__int128)a * b % m</code> 先把 a 提升为 128 位，b 自动跟着提升，乘积 10<sup>36</sup> 远小于 1.7×10<sup>38</sup>；"
            "写成 <code>(__int128)(a * b)</code> 则在 <code>long long</code> 里先溢出成垃圾，再强转已经晚了。")],
         [P("注意：<code>__int128</code> 乘除比 <code>long long</code> 慢 3~10 倍，在 10<sup>8</sup> 级紧循环里慎用，而在快速幂这种 O(log b) 场景下可无脑复用。")])
    ],
    [P("<b>gcd 对数级必停；lcm 一律 a / gcd * b 先除后乘；10¹⁸ 乘法取模一律 (__int128)a * b % m</b>。")],
    cover="覆盖：拉梅步数界 / lcm 溢出对比 / __int128 提升时机",
    think=[
        ('gcd(a, b) · lcm(a, b) = a · b 对两个数成立。三个数的时候还成立吗？lcm(a, b, c) 该怎么算才不会溢出？', '不成立。反例 a = 2、b = 4、c = 8：gcd = 2、lcm = 8，乘积 16，而 abc = 64。三数的正确关系是 lcm(a,b,c) = abc·gcd(a,b,c) / (gcd(a,b)·gcd(a,c)·gcd(b,c))，代进去得 64×2/(2×2×4) = 8 ✓——不是“gcd·lcm = 乘积”那种干净形式。算法上老老实实两步：lcm(lcm(a,b), c)，每一步都 a/gcd*b，乘之前先估一次中间值，必要时上 __int128。常见错路：以为 gcd·lcm = abc 可以推广，于是拿 a·b·c/gcd 去算，既错又早溢出。'),
    ],
))

# ================================================================ 主题二：快速幂
SEC.append(INTRO(
    "快速幂 qpow：把 2³¹ 次乘法压成 31 轮",
    what=[
        P("快速幂把指数 <code>b</code> 写成二进制，借助不断平方的底数 <code>a, a², a⁴, …</code>，只把 <code>b</code> 中二进制位为 1 对应的幂乘进累乘器 <code>r</code>，每步取模。"),
    ],
    can=[
        L([
            "O(log b) 计算 <code>a^b mod m</code>：b ≤ 2<sup>31</sup> 仅 31 轮，b ≤ 10<sup>18</sup> 仅 60 轮；",
            "把乘法替换为矩阵乘法就是矩阵快速幂；在质数模下传 <code>b = m - 2</code> 即费马小定理求逆元。",
        ]),
    ],
    frame=[
        T(["参数 / 语句", "作用与防坑"], [
            ["a %= mod", "底数进门先取模，防止首轮乘法就拿大数相乘溢出。"],
            ["b 用 long long", "2<sup>31</sup> = 2147483648 已超 int 上限，用 int 读入会失败。"],
            ["r = 1 % mod", "兜底 <code>mod = 1</code> 且 <code>b = 0</code> 的退化情形（应得 0 而非 1）。"],
            ["if (b &amp; 1)", "检查最低位，为 1 时把当前的 <code>a^(2^k)</code> 乘进 <code>r</code> 并立刻取模。"],
            ["a = a * a % mod; b &gt;&gt;= 1;", "底数平方准备下一份幂，指数右移看下一位；<code>mod &gt; 2^31</code> 时乘法套 <code>(__int128)</code>。"],
        ]),
        C(r'''long long qpow(long long a, long long b, long long mod) {
    long long r = 1 % mod;
    a %= mod;
    while (b) {
        if (b & 1) r = (__int128)r * a % mod;
        a = (__int128)a * a % mod;
        b >>= 1;
    }
    return r;
}''', "快速幂通用模板"),
        DIAG("flow", cap="快速幂跑 qpow(2, 10, 9)：指数每右移一位，底数就平方一次", items=[
            "b = 2、p = 10（二进制 1010）、k = 9；初值 r = 1，a = 2",
            {"q": "p 的最低位是 1 吗？（p & 1）", "yes": "r = r · a % k —— 这一位是 1，这份 a^(2^t) 要乘进答案",
             "no": "跳过：这一位是 0，这份幂不参与乘积"},
            {"c": "a = a * a % k;", "t": "底数平方成下一份幂：2 → 4 → 7 → 4（每步立刻取模，中间值不超过 k²）"},
            {"c": "p >>= 1;", "t": "右移看下一位；p 变 0 就停，轮数等于 p 的二进制位数（p ≤ 2³¹ 时 32 轮封顶）"},
            "四轮的账：位0 是 0 跳过 → 位1 是 1，r = 4 → 位2 是 0 跳过 → 位3 是 1，r = 4·4 % 9 = 7",
            "输出 7（2¹⁰ = 1024，1024 mod 9 = 7）",
        ]),
    ],
    cover="覆盖：qpow / 二进制拆指数 / r=1%mod / 每步取模",
))

SEC.append(DERIVE(
    "二进制拆指数如何做到 O(log b)，以及为什么每步必须取模",
    [P("循环做 p 次乘法求 <code>b^p mod k</code> 在 p = 2<sup>31</sup> 时要 21 亿次（必 TLE）；而若只在循环结束统一取模，几十次乘法就彻底溢出。")],
    [
        ("二进制拆指数 + 平方递推：从 p 步降到 ⌊log₂ p⌋ + 1 步",
         [P("任意指数 p 可拆成若干不同的 2<sup>k</sup> 之和，故 <code>b^p</code> 等于对应 <code>b^(2^k)</code> 的乘积。"
            "因为 <code>(b^(2^k))² = b^(2^(k+1))</code>，每一份幂只需把前一份平方一次，31 轮即可攒齐 2<sup>31</sup> 以内的所有位权幂。")],
         [P("手算 <code>2^10 mod 9</code>：10 = (1010)₂ = 2 + 8，只需挑出 <code>2^2 = 4</code> 和 <code>2^8 ≡ 4</code> 相乘模 9 得 7。")]),
        ("同余对乘法封闭：r、a 每步取模保结果不变且永不爆炸",
         [P("由 <code>(x·y) mod m = ((x mod m)·(y mod m)) mod m</code>，每乘一次立刻降回 <code>[0, m)</code>，最终结果严格不变且中间乘积 ≤ m²。"
            "配合 <code>r = 1 % m</code>，连 <code>m = 1</code> 也能返回正确的 0。")],
         [P("注意：只有底数 <code>a</code> 和累乘器 <code>r</code> 能对 m 取模，指数 <code>b</code> 绝不能对 m 取模（降幂只能模 φ(m)）。")]),
    ],
    [P("<b>把指数按二进制拆开并逐轮平方底数、每步取模，O(log b) 算出 a^b mod m</b>。")],
    cover="覆盖：平方递推 / 同余封闭性 / 指数不能模 m",
    think=[
        ('如果要算 a<sup>b</sup> mod m，但 b 是一个 1000 位的十进制字符串（远超 long long），该怎么办？（提示：指数能不能也“取模”？取模的对象是什么？）', '别把 1000 位读成整数。按十进制位从左往右推：ans = ans<sup>10</sup> · a<sup>d<sub>i</sub></sup> mod m，每一步用快速幂算 ans<sup>10</sup>，总共 1000×log10 次乘法。想走“指数取模”这条路，要模的是 <b>φ(m)</b> 而不是 m：a 与 m 互质时 a<sup>b</sup> ≡ a<sup>b mod φ(m)</sup>；不互质时要用扩展欧拉定理 a<sup>b</sup> ≡ a<sup>b mod φ(m) + φ(m)</sup>（b ≥ φ(m) 时），而 b 的大小比较又得回到按位处理。常见错路：把指数对 m 取模——a<sup>b mod m</sup> 和 a<sup>b</sup> 毫无关系；或者用 long long 去读这串数字，直接读失败。'),
        ('快速幂的模板能不能直接用来算矩阵的幂？需要满足什么条件（结合律？单位元？）才能照抄？', '能，逐字照抄。快速幂只依赖三件事：乘法有<b>结合律</b>、存在<b>单位元</b>、能反复平方，矩阵乘法三条全占。改法只有三处：把 1 换成单位矩阵 I（对角线 1、其余 0），把乘法换成矩阵乘法，每个元素在乘加时都取模。常见错路：把累乘器初始化成全 0 矩阵——那不是单位元，乘完永远是零矩阵；或者只在最后取模，矩阵乘是 n³ 次累加，中间值撑爆 long long；还有指数为 0 时要返回 I 而不是 0。'),
        ('为什么 r 和 a 每一步都要取模，而 b 不需要？如果 b 也取模会发生什么？', 'r、a 都参与乘法，而同余对乘法封闭：每步乘完立刻降回 [0, m)，结果不变，中间值也不会溢出。b 是指数，它只决定“乘几次”，对 b 取模等于改变了乘的次数。反例：a = 2、m = 9、b = 10，2<sup>10</sup> mod 9 = 7；而 b mod 9 = 1，2<sup>1</sup> = 2，完全不是一回事。指数上唯一合法的“降”是欧拉定理那一类（对 φ(m) 取模），不是随便取模。常见错路：在循环前顺手写一句 b %= m；或者以为“取模不影响结果”对所有变量都成立。'),
    ],
))

SEC.append(WALK(
    "【模板】快速幂 P1226：31 轮算完 2³¹ 次方",
    [P('例题 · 【模板】快速幂 · <a href="https://www.luogu.com.cn/problem/P1226" target="_blank" rel="noopener">洛谷 P1226</a> <span class="badge diff">普及/提高-</span> —— '
       '输入三个整数 b、p、k（1 ≤ b, p, k ≤ 2<sup>31</sup>，p 须用 <code>long long</code> 读入），按严格格式 <code>b^p mod k=s</code>（等号两边无空格）输出 b<sup>p</sup> mod k。'),
     C("输入：\n2 10 9\n输出：\n2^10 mod 9=7", "样例")],
    [
        ("① 初值防坑与二进制循环三步",
         [C(r'''ll qpow(ll a, ll b, ll m) {
    ll r = 1 % m;                          // m = 1 时结果恒 0
    a %= m;                                // 底数先落进 [0, m)
    while (b) {
        if (b & 1) r = (__int128)r * a % m; // 最低位为 1 才乘进答案
        a = (__int128)a * a % m;            // 准备下一份 2^k 次幂
        b >>= 1;
    }
    return r;
}''', "qpow 函数")],
         [P("按值传参保证 <code>main</code> 里的原始 <code>b, p, k</code> 不被修改；乘法套 <code>(__int128)</code> 兼顾 m ≤ 10<sup>18</sup>。")]),
        ("② 严格按格式输出原始 b、p、k 与结果",
         [C(r'''ll b, p, k;
cin >> b >> p >> k;
cout << b << "^" << p << " mod " << k << "=" << qpow(b, p, k) << "\n";''', "读入与格式输出")],
         [P("<code>^</code> 与 <code>=</code> 两侧皆无空格，输出的是未取模前的原始 <code>b, p, k</code>。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

// 计算 a^b mod m
ll qpow(ll a, ll b, ll m) {
    ll r = 1 % m;                          // m = 1 时答案恒为 0，1 % 1 = 0
    a %= m;                                // 底数先进模，后面的乘法才安全
    while (b) {
        if (b & 1) r = (__int128)r * a % m; // 这一位是 1，把当前的 a^(2^k) 乘进答案
        a = (__int128)a * a % m;            // 平方，得到下一份的幂
        b >>= 1;                            // 处理下一个二进制位
    }
    return r;
}

int main() {
    ll b, p, k;
    cin >> b >> p >> k;                     // p 可达 2^31，必须 long long
    cout << b << "^" << p << " mod " << k << "=" << qpow(b, p, k) << "\n";
    return 0;
}''', "完整代码：洛谷 P1226")],
         [P("最多 31 轮乘法，比朴素 21 亿轮快 7 个数量级；也是后面逆元与矩阵幂的底座。")]),
    ],
    [P("题型特征：指数极大（≥ 10<sup>9</sup>）且有固定模数、或需要质数模逆元 / 矩阵幂。"),
     P("复杂度：O(log b) 时间、O(1) 空间。"),
     L(["p 必须用 <code>long long</code> 读入；<code>r = 1 % m</code> 防 m = 1。",
        "每一步乘完立刻取模；先 <code>a %= m</code> 防首轮大数相乘。"])],
    cover="覆盖：洛谷 P1226 / 快速幂模板",
    tags=["模型：快速幂", "O(log b)", "坑：p 用 long long，r = 1 % mod"],
))

# ================================================================ 主题三：扩展欧几里得与模逆元
SEC.append(INTRO(
    "扩展欧几里得与模逆元：解决“除法不能直接取模”",
    what=[
        P("模运算中加、减、乘都能边算边取模，唯独除法不行——必须把“除以 b”改写为“乘以 b 的<b>模逆元</b> b<sup>−1</sup>”（满足 <code>b·x ≡ 1 (mod m)</code>）。"
          "<b>扩展欧几里得（exgcd）</b>在求 gcd 的同时回代给出 <code>a·x + b·y = gcd(a, b)</code> 的一组整数解，从而在任意模数下求逆元与解线性同余方程。"),
    ],
    can=[
        L([
            "<b>exgcd</b>：O(log min(a, b)) 解 <code>a·x + b·y = gcd(a, b)</code>，适用于<b>任意模数</b>（只要 <code>gcd(a, m) = 1</code> 就有逆元）；",
            "<b>费马小定理</b>：当模数 m 是<b>质数</b>且 <code>m ∤ a</code> 时，直接 <code>qpow(a, m - 2, m)</code> 一步求逆元；",
            "<b>通用归一化</b>：C++ 负余数仍为负，用 <code>(x % mod + mod) % mod</code> 一步把解拉进 <code>[0, mod)</code>。",
        ]),
    ],
    frame=[
        T(["运算", "能否直接取模", "正确写法"], [
            ["(a + b) mod m", "能", "(a mod m + b mod m) mod m"],
            ["(a − b) mod m", "能", "((a mod m − b mod m) + m) mod m，先加 m 防负"],
            ["(a × b) mod m", "能", "每步取模；中间乘积超 <code>long long</code> 上 <code>__int128</code>"],
            ["(a ÷ b) mod m", "<b>不能</b>", "乘以逆元 b<sup>−1</sup>（存在 ⟺ <code>gcd(b, m) = 1</code>）"],
        ]),
        C(r'''long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (b == 0) { x = 1; y = 0; return a; }
    long long x1, y1, g = exgcd(b, a % b, x1, y1);
    x = y1; y = x1 - (a / b) * y1;
    return g;
}
long long invExgcd(long long a, long long m) {      // 任意模数（需 gcd=1）
    long long x, y;
    if (exgcd(a, m, x, y) != 1) return -1;
    return (x % m + m) % m;
}
long long invFermat(long long a, long long m) {     // 仅限质数模 m
    return qpow(a, m - 2, m);
}''', "exgcd 与两种求逆元最小框架"),
    ],
    cover="覆盖：exgcd / 模逆元 / 费马小定理 / 负数归一化",
))

SEC.append(DERIVE(
    "exgcd 回代公式怎么推出来，以及解为什么要对 m/g 归一化",
    [P("辗转相除只给出最大公约数 g，如何顺手把满足 <code>a·x + b·y = g</code> 的系数 x、y 构造出来？拿到一组可能为负的特解后，又如何一步求出最小正整数解？")],
    [
        ("把 a mod b 展开代入下层等式，对照系数立得回代公式",
         [P("出口 <code>b == 0</code> 时 <code>a·1 + 0·0 = a</code>，直接取 <code>x = 1, y = 0</code>。"
            "一般情形假设下层已给出 <code>b·x1 + (a mod b)·y1 = g</code>，代入 <code>a mod b = a − (a/b)·b</code> 展开整理："
            "<code>a·y1 + b·(x1 − (a/b)·y1) = g</code>。"),
          P("对照系数即得：<code>x = y1</code>、<code>y = x1 − (a / b) * y1</code>——两行必须成套，写反必错。")],
         [P("因为递归路径与辗转相除完全相同，深度 ≤ 95 层，绝不爆栈。")]),
        ("裴蜀判据与通解周期：有解 ⟺ g | c，周期是 m/g",
         [P("对 <code>a·x ≡ c (mod m)</code>（即 <code>a·x + m·y = c</code>），裴蜀定理决定有解 ⟺ <code>g = gcd(a, m)</code> 整除 <code>c</code>；"
            "特别地，逆元（c = 1）存在 ⟺ <code>gcd(a, m) = 1</code>。"),
          P("若一组特解为 x₀，则通解为 <code>x₀ + k·(m/g)</code>；用 <code>(x % mod + mod) % mod</code>（其中 <code>mod = m / g</code>）即可 O(1) 拉进 <code>[0, mod)</code>。"
            "若 m 为质数且只求逆元，费马小定理 <code>a^{m-1} ≡ 1 (mod m)</code> 直接给出 <code>a^{-1} ≡ a^{m-2}</code>。")],
         [P("提醒：m 不是质数时（如 m = 10）费马小定理不成立，只能用 <code>exgcd</code>。")]),
    ],
    [P("<b>exgcd 靠展开 a mod b 递归回代得特解，再按周期 m/g 归一化；质数模求逆元可直接用费马小定理 qpow(a, m-2, m)</b>。")],
    cover="覆盖：exgcd 回代推导 / 裴蜀定理 / 通解周期 m/g",
    think=[
        ('扩展欧几里得求出的一组解不唯一。如果要求 x 为最小正数，怎么在 O(1) 内调整（不能暴力试 k）？', '通解是 x = x<sub>0</sub> + k·(m/g)，g = gcd(a, m)，所以周期是 m/g 而不是 m。最小正数解一步算完：<code>t = (x0 % (m/g) + (m/g)) % (m/g); if (t == 0) t += m/g;</code>。为什么周期是 m/g：a·(x+T) ≡ a·x (mod m) ⟺ m | a·T ⟺ (m/g) | (a/g)·T，而 a/g 与 m/g 互质，故必须 (m/g) | T。常见错路：对 m 取模，得到的可能是 x<sub>0</sub> + 若干倍 m/g，不是最小；或者用 while (x &lt; 0) x += m 硬挪——能过小数据，等价于 O(m/g) 的暴力；还有忘了“最小正数”不能是 0。'),
        ('若 gcd(a, m) = d &gt; 1，方程 a·x ≡ b (mod m) 有解的条件是什么？有解时不同的解有几个？怎么把它化归成互质的情形？', '有解 ⟺ d | b，其中 d = gcd(a, m)；有解时在 [0, m) 内恰好有 <b>d 个</b>解。化归办法是两边同除以 d：a′·x ≡ b′ (mod m′)，a′=a/d、b′=b/d、m′=m/d，此时 gcd(a′, m′)=1，逆元存在，解出模 m′ 的唯一解 x<sub>0</sub>，原方程的 d 个解就是 x<sub>0</sub> + k·m′（k = 0..d−1）。常见错路：不知道有 d 个解，只输出一个；或者直接拿 exgcd 的解当答案——它满足的是 a·x + m·y = d，右边不是 b。'),
    ],
))

SEC.append(WALK(
    "用法 · 扩展欧几里得：先递归到底，再一层层回代",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1516" target="_blank" rel="noopener">洛谷 P1516 青蛙的约会</a> <span class="badge diff">提高+/省选-</span> —— '
       '两青蛙在长 L ≤ 2.1×10<sup>9</sup> 的环上分别从 x、y 出发每步跳 m、n，求最少跳几次相遇；列方程 <code>(m-n)t ≡ y-x (mod L)</code> 用 exgcd 求解（完整版见节末挑战 2）。'
       '本卡演示 <code>exgcd</code> 求解 <code>a·x + b·y = gcd(a, b)</code>。'),
     C("输入：3 10\n输出：gcd = 1  x = -3  y = 1（检验：3*(-3) + 10*1 = 1）", "样例")],
    [
        ("① 出口、递归与回代公式",
         [C(r'''long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (b == 0) { x = 1; y = 0; return a; }   // 出口：a*1 + 0*0 = a
    long long x1, y1;
    long long g = exgcd(b, a % b, x1, y1);    // 先缩小规模
    x = y1;                                   // 回代：a 的系数
    y = x1 - (a / b) * y1;                    // 回代：b 的系数
    return g;
}''', "exgcd 实现"),
          DIAG("steps", cap="exgcd(3, 10) 的一整趟：先递归到底，再一层层回代，最后归一化", items=[
              "往下递归：exgcd(3,10) → exgcd(10,3) → exgcd(3,1) → exgcd(1,0)，规模一路变小",
              "出口 b = 0：取 x = 1、y = 0，返回 gcd = 1（此时 a·1 + 0·0 = a 成立）",
              "回到 (3,1)：x = y1 = 0，y = x1 − (3/1)·y1 = 1 → 3·0 + 1·1 = 1 ✓",
              "回到 (10,3)：x = 1，y = 0 − 3·1 = −3 → 10·1 + 3·(−3) = 1 ✓",
              "回到 (3,10)：x = −3，y = 1 → 3·(−3) + 10·1 = 1 ✓",
              "x = −3 是负数：归一化 (−3 % 10 + 10) % 10 = 7 —— 正好是 P1082 输入的 3 10 要输出的 7",
          ])],
         [P("x、y 用引用传出，返回值顺手带回 gcd 供判无解（<code>c % g != 0</code>）；回代两行绝不能对调。")]),
        ("② 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (b == 0) { x = 1; y = 0; return a; }
    long long x1, y1;
    long long g = exgcd(b, a % b, x1, y1);
    x = y1;
    y = x1 - (a / b) * y1;
    return g;
}

int main() {
    long long a, b, x, y;
    cin >> a >> b;
    long long g = exgcd(a, b, x, y);
    cout << "gcd = " << g << "  x = " << x << "  y = " << y << "\n";
    return 0;
}''', "完整代码：扩展欧几里得")],
         [P("复杂度 O(log min(a, b))，最多 95 层递归；若需最小非负解，继续按 <code>b / g</code> 归一化即可。")]),
    ],
    [P("题型特征：解 <code>a·x + b·y = c</code>、判线性同余方程有无解、任意模数求逆元。"),
     P("复杂度：O(log min(a, b))。"),
     P("常见坑：回代两行写反；出口写成 <code>b == 1</code> 除零 RE；忘记引用参数；未归一化直接输出负解。")],
    cover="覆盖：洛谷 P1516 / exgcd 递归回代",
    tags=["模型：扩展欧几里得", "O(log min(a,b))", "坑：回代公式不能写反"],
))

SEC.append(WALK(
    "用法 · 求逆元：exgcd 通用，费马小定理只在质数模下",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1082" target="_blank" rel="noopener">洛谷 P1082 同余方程</a> <span class="badge diff">普及/提高-</span> —— '
       '给定 2 ≤ a, b ≤ 2×10<sup>9</sup>（保证有解，b 不一定是质数），求 <code>a·x ≡ 1 (mod b)</code> 的最小正整数解。'),
     C("输入：3 10\n输出：7（3 × 7 = 21 ≡ 1 (mod 10)）", "样例")],
    [
        ("① exgcd 判互质并归一化到 [0, m)",
         [C(r'''long long invExgcd(long long a, long long m) {
    long long x, y;
    long long g = exgcd(a, m, x, y);     // a*x + m*y = gcd(a, m)
    if (g != 1) return -1;               // 不互质，逆元不存在
    return (x % m + m) % m;              // 拉进 [0, m)
}''', "exgcd 版逆元"),
          DIAG("array", cap="3 模 10 的逆元：不是“三分之一”，而是同余类里落进 [0, 10) 的那个数",
               cells=["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"], idx=True,
               hl=[7], marks={7: "x = 7"},
               note="3·7 = 21 ≡ 1 (mod 10)，所以 7 是答案。exgcd 直接给出的是 −3，+10 再取模即把它拉进 [0, 10)。")],
         [P("必须判 <code>g != 1</code>（否则不互质也吐出假解）；且必须 <code>(x % m + m) % m</code> 防负解（例如 a = 2, m = 3 时 <code>x % m = -1</code>）。")]),
        ("② 质数模捷径：费马小定理 + 快速幂",
         [C(r'''long long invFermat(long long a, long long m) {
    return qpow(a, m - 2, m);            // 仅限 m 为质数（如 1e9+7、998244353）
}''', "费马小定理版")],
         [P("指数是 <code>m - 2</code> 不是 <code>m - 1</code>；仅当模数 m 是质数时成立，像 P1082 这样模数不保证质数的题只能用 <code>invExgcd</code>。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

long long exgcd(long long a, long long b, long long &x, long long &y) {
    if (b == 0) { x = 1; y = 0; return a; }
    long long x1, y1;
    long long g = exgcd(b, a % b, x1, y1);
    x = y1;
    y = x1 - (a / b) * y1;
    return g;
}

long long qpow(long long a, long long b, long long mod) {
    long long r = 1 % mod;
    a %= mod;
    while (b) {
        if (b & 1) r = (__int128)r * a % mod;
        a = (__int128)a * a % mod;
        b >>= 1;
    }
    return r;
}

long long invExgcd(long long a, long long m) {
    long long x, y;
    long long g = exgcd(a, m, x, y);
    if (g != 1) return -1;               // 不互质，逆元不存在
    return (x % m + m) % m;
}

long long invFermat(long long a, long long m) {
    return qpow(a, m - 2, m);
}

int main() {
    long long a, m;
    cin >> a >> m;
    cout << invExgcd(a, m) << "\n";
    return 0;
}''', "完整代码：求模逆元")],
         [P("两版均为 O(log m)：质数模（10<sup>9</sup>+7 / 998244353）用费马版代码极短，一般模数一律用 exgcd 版。")]),
    ],
    [P("题型特征：模意义下的除法、组合数取模、<code>a·x ≡ 1 (mod m)</code>、中国剩余定理。"),
     P("复杂度：O(log m)。"),
     P("常见坑：漏写 <code>(x % m + m) % m</code> 输出负解；合数模误用费马小定理；不判 <code>g != 1</code>；指数写成 <code>m - 1</code>。")],
    cover="覆盖：洛谷 P1082 / 模逆元 / exgcd 与费马小定理",
    tags=["模型：模逆元", "O(log m)", "坑：归一化与质数模"],
))

SEC.append(WARN("这一节的 8 种典型错法（含症状）", [
    "<b>WA，答案恒为 0</b>。—— 快速幂的累乘器写成 <code>long long r = 0;</code>。任何数乘 0 都是 0，样例就能看出来。",
    "<b>WA，小数据全对、大数据错误或为负</b>。—— 每步忘了取模，中间值 40 次乘法后溢出。凡是“取模题答案忽正忽负”，先查这一步。",
    "<b>TLE 或输出随机值</b>。—— 指数 p 用 int 读 2^31。<code>cin</code> 解析失败后 p 保持未初始化值，"
    "循环次数完全随机，表现为 TLE 或答案离谱。指数、模数一律 long long。",
    "<b>WA，输出负数</b>。—— 逆元直接写 <code>x % m</code>。样例 3 10 恰好得到正数 7 看不出来，"
    "换 a = 2、b = 3 会输出 −1（正确答案 2）。必须 <code>(x % m + m) % m</code>。",
    "<b>WA，答案比正确值小且是负数</b>。—— lcm 写成 <code>a * b / gcd(a, b)</code>，a、b 到 4×10^9 时乘积溢出。",
    "<b>RE（除零）或无限递归</b>。—— 手写 gcd 的出口写成 <code>if (b == 1) return 1;</code>。"
    "该停的时候 b 已经变成 0，下一轮还要算 <code>a % b</code>，除零 RE。必须是 <code>if (b == 0)</code>。",
    "<b>CE（编译失败）</b>。—— <code>gcd(3, 4LL)</code> 类型不一致；或者用 <code>cin &gt;&gt; x</code> 读 __int128。"
    "前者加一个 <code>LL</code> 后缀统一类型，后者只能先读 long long 再赋值。",
    "<b>WA，本应输出“无解”却输出了一个数</b>。—— 同余方程 a·x ≡ b (mod m) 在 gcd(a, m) ∤ b 时无解，"
    "但 exgcd 照样会返回 a·x + m·y = g 的一组解，直接拿来用就是错的。先判 <code>b % g != 0</code> 再谈求解。",
]))

SEC.append(REPRO("关掉页面，从空文件把 P1226 敲一遍并提交到洛谷。",
                 "改一改 ①：把 while 循环换成 <code>for (ll i = 0; i &lt; p; ++i) r = r * b % k;</code>，"
                 "输入 <code>2 1000000000 998244353</code>，用 time 计时——亲眼看一次 10 亿次乘法要多久。",
                 "改一改 ②：把 <code>if (b &amp; 1)</code> 改成 <code>if (b &amp; 2)</code>，输入 <code>2 10 1000</code>，"
                 "看答案从 24 变成多少。想清楚为什么只“少乘了某些位”。",
                 "改一改 ③：把 lcm 写成 <code>a * b / gcd(a, b)</code>，输入 a = b = 4000000000，"
                 "打印中间值 a*b——观察它变成负数，再换回 <code>a / gcd * b</code> 对比。",
                 "改一改 ④：用 exgcd 版求逆元，把 <code>(x % m + m) % m</code> 改成 <code>x % m</code>，"
                 "输入 a = 2、m = 3，输出会变成 −1。这就是“最小正整数解”必须归一化的原因。"))

M = MATH("同余、裴蜀与逆元", [
    P("同余的定义只有一句：a ≡ b (mod m) 表示 m 整除 a − b。它把整数按“除以 m 的余数”分成 m 类，"
      "而所有运算都在这 m 个类上进行——这就是“模 m 剩余系”。"),
    P("<b>为什么加减乘可以随便取模</b>：若 a ≡ a′、b ≡ b′ (mod m)，则 a ± b ≡ a′ ± b′、a·b ≡ a′·b′。"
      "所以每一步乘完立刻取模，结果不变。这也解释了快速幂为什么能边乘边模。"),
    P("<b>除法为什么不行</b>：2 ≡ 8 (mod 6)，两边同除 2 得 1 与 4，而 1 ≢ 4 (mod 6)。"
      "取模把“差 m 的倍数”这个信息扔掉了，而除法恰好要用到它。补救办法是乘逆元。"),
    P("<b>裴蜀定理</b>：对任意整数 a、b（不全为 0），存在整数 x、y 使 a·x + b·y = gcd(a, b)，"
      "而且 gcd(a, b) 是所有形如 a·x + b·y 的正数中最小的那个。"),
    L(["推论 1：a·x ≡ 1 (mod m) 有解 ⟺ gcd(a, m) = 1。（右边 1 必须能被 gcd 整除）",
       "推论 2：a·x ≡ b (mod m) 有解 ⟺ gcd(a, m) | b。有解时在 [0, m) 内恰好有 gcd(a, m) 个解。"]),
    P("<b>通解结构</b>：若 (x<sub>0</sub>, y<sub>0</sub>) 是 a·x + b·y = g 的一组解，则全部解为 "
      "x = x<sub>0</sub> + k·(b/g)、y = y<sub>0</sub> − k·(a/g)，k 取遍整数。"
      "所以对 b 取模后逆元唯一——这就是 <code>(x % m + m) % m</code> 一定对的理由。"),
    P("<b>费马小定理</b>：p 为质数且 p ∤ a，则 a<sup>p−1</sup> ≡ 1 (mod p)，于是 a<sup>−1</sup> ≡ a<sup>p−2</sup>。"
      "模 10<sup>9</sup>+7 求逆元时 p − 2 = 1000000005，一次快速幂 30 轮乘法搞定。"
      "（更一般的是欧拉定理 a<sup>φ(m)</sup> ≡ 1，条件只有 gcd(a, m) = 1。）"),
    P("<b>量级感受</b>：gcd 的递归次数不超过 5·log<sub>10</sub>(min(a, b))（拉梅定理），"
      "a、b ≤ 2×10<sup>9</sup> 时不超过 50 层，绝无爆栈风险；快速幂的轮数等于指数的二进制位数，"
      "b ≤ 10<sup>18</sup> 时 60 轮。两个算法在 10<sup>18</sup> 的量级上都只要几十步——这就是“对数级”的含义。"),
])

CHECK = [
    "能默写辗转相除（递归与迭代两种），并说清出口为什么是 b == 0 而不是 b == 1。",
    "知道 std::gcd 的两个参数类型必须一致，能说出 gcd(0, x)、gcd(−12, 18) 各等于什么。",
    "能写出 lcm 的正确写法，并解释先除后乘省下的是哪一次溢出。",
    "能默写快速幂，说清 r 的初值为什么是 1 % mod、b 为什么要用 long long。",
    "能写出 exgcd 并解释回代公式 y = x1 − (a/b)·y1 是怎么从 a mod b 展开得到的。",
    "知道逆元存在的充要条件，能用 exgcd 和费马小定理各写一遍求逆元，并处理负数归一化。",
    "拿到一道乘法可能溢出的题，能判断该用 long long 还是 __int128，并说清 (__int128)a * b 与 (__int128)(a * b) 的区别。",
]

CH2 = CH(
    "青蛙的约会", "P1516", "提高+/省选-", "https://www.luogu.com.cn/problem/P1516",
    [
        P("把一条长度 L 的纬度线看成一个环，坐标 0..L−1，首尾相接。青蛙 A 从坐标 x 出发，每次向前跳 m 米；青蛙 B 从坐标 y 出发，每次向前跳 n 米。两只青蛙每跳一次花的时间相同，并且同时开始跳。"),
        P("求至少跳多少次它们会落在同一个点上；如果永远不可能，输出 Impossible。"),
        P("输入格式：一行五个整数 x、y、m、n、L。"),
        P("输出格式：一行，一个整数表示次数，或者字符串 Impossible。"),
        P("数据范围：1 ≤ x, y, m, n ≤ 2×10⁹，x ≠ y，1 ≤ L ≤ 2.1×10⁹。"),
    ],
    hint=[
        "跳 t 次后 A 在 (x + m·t) mod L，B 在 (y + n·t) mod L。相遇就是这两个数同余。",
        "把式子移项整理成 (m−n)·t ≡ y−x (mod L)，这正是第 40 节那种 a·t + L·k = b 的方程。",
        "扩展欧几里得只解出右边等于 gcd 的那一版；右边不是 gcd 的倍数就无解，是的话还要放大并把解归一到最小非负。",
    ],
    idea=[
        "列方程：(m−n)·t ≡ (y−x) (mod L)。记 a = (m−n) mod L、b = (y−x) mod L，先都归一到 [0, L)。",
        "它等价于求整数解 a·t + L·k = b。裴蜀定理：有解 ⟺ gcd(a, L) | b。",
        "先 exgcd(a, L, u, v) 得到 a·u + L·v = g。若 b % g ≠ 0 → 输出 Impossible。",
        "放大：a·(u·b/g) + L·(v·b/g) = b，所以一个特解是 t₀ = u·(b/g)。",
        "通解 t = t₀ + k·(L/g)：t 每加 L/g 就回到同一个同余类。所以最小非负解就是把 t₀ 对 L/g 取模再归正。",
        "为什么周期是 L/g 而不是 L：a·(t+T) ≡ a·t (mod L) ⟺ L | a·T ⟺ (L/g) | (a/g)·T，而 a/g 与 L/g 互质，故必须 (L/g) | T。",
        "溢出检查：u &lt; L/g ≤ 2.1×10⁹，b/g &lt; L/g，乘积 &lt; 4.5×10¹⁸ &lt; 9.2×10¹⁸，long long 够用。",
        "复杂度：一次 exgcd，O(log L) ≈ 31 层递归。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

ll exgcd(ll a, ll b, ll &x, ll &y) {       // a·x + b·y = gcd(a, b)
    if (b == 0) { x = 1; y = 0; return a; }
    ll x1, y1;
    ll g = exgcd(b, a % b, x1, y1);
    x = y1;
    y = x1 - (a / b) * y1;
    return g;
}

int main() {
    ll x, y, m, n, L;
    scanf("%lld %lld %lld %lld %lld", &x, &y, &m, &n, &L);

    // 相遇条件 (x + m·t) ≡ (y + n·t) (mod L)  →  (m-n)·t ≡ y-x (mod L)
    ll a = ((m - n) % L + L) % L;          // 方程左边系数，先归一到 [0, L)
    ll b = ((y - x) % L + L) % L;          // 方程右边常数，同样归一

    ll u, v;
    ll g = exgcd(a, L, u, v);              // a·u + L·v = g
    if (b % g != 0) { puts("Impossible"); return 0; }   // 裴蜀定理：右边不是 g 的倍数就无解

    ll mod = L / g;                        // 解在模 mod 意义下唯一
    u = (u % mod + mod) % mod;             // 归一成最小非负解
    u = u * (b / g) % mod;                 // 把 a·u = g 放大成 a·u = b
    printf("%lld\n", u);
    return 0;
}
''',
    explain=[
        ("ll a = ((m - n) % L + L) % L;", "系数先归一到 [0, L)：m &lt; n 时 (m−n) 为负，不归一解会带负号。"),
        ("ll g = exgcd(a, L, u, v);", "解 a·u + L·v = g，u、v 靠引用带出，返回值是 gcd。"),
        ("if (b % g != 0) { puts(\"Impossible\"); return 0; }", "裴蜀定理的判定：右边不是 gcd 的倍数就没有整数解。"),
        ("ll mod = L / g;", "解的周期。a = 2、L = 6 时 g = 2，周期是 3，用 L = 6 会把同一个解数成两个。"),
        ("u = (u % mod + mod) % mod;", "把特解归一到 [0, mod)，负解也能变成最小非负解。"),
        ("u = u * (b / g) % mod;", "放大到右边等于 b。先除后乘，中间值不会超过 4.5×10¹⁸。"),
    ],
    pitfalls=[
        "归一化只写 u % mod 不加 mod：exgcd 常给出负解，直接输出负数。",
        "模数用 L 而不是 L/g：解集是 t₀ + k·(L/g)，用 L 归一化会得到偏大的 t，样例就过不了。",
        "(m−n) 不归一到非负：系数为负时 b 也必须同步归一，否则正负混用，解错符号。",
        "用 int 存 u·(b/g)：约 4×10¹⁸，long long 才装得下，int 直接溢出。",
    ],
    sample="输入：\n1 2 3 4 5\n输出：\n4",
)

CH = CH(
    "同余方程", "P1082", "普及/提高-", "https://www.luogu.com.cn/problem/P1082",
    [P("求关于 x 的同余方程 a·x ≡ 1 (mod b) 的最小正整数解。"),
     P("输入：一行两个正整数 a、b（2 ≤ a, b ≤ 2×10<sup>9</sup>），用一个空格隔开。"),
     P("输出：一行一个正整数 x<sub>0</sub>，即最小正整数解。输入数据保证一定有解。")],
    hint=["把“a·x 除以 b 余 1”翻译成等式：a·x − 1 是 b 的倍数，也就是存在整数 y 使 a·x + b·y = 1。",
          "求 a·x + b·y = gcd(a, b) 的一组解是扩展欧几里得的标准任务。先想清楚：本题里 gcd(a, b) 必须等于几，方程才有解？",
          "解出来的 x 可能为负、也可能大于 b。怎么把它挪进 1 到 b−1 之间？注意 C++ 里负数取模的结果。"],
    idea=["a·x ≡ 1 (mod b) 等价于 b | (a·x − 1)，即存在整数 y 使 a·x − 1 = b·y，也就是 a·x + b·(−y) = 1。"
          "令 y′ = −y，问题变成解 a·x + b·y′ = 1。",
          "由裴蜀定理，a·x + b·y 能取到的最小正数恰是 gcd(a, b)。题目保证有解，所以 gcd(a, b) 只能是 1。",
          "调用 exgcd(a, b, x, y)，返回时 x 满足 a·x + b·y = gcd(a, b) = 1，它就是一组解。",
          "通解是 x + k·b：因为 a·(x + k·b) = a·x + k·a·b ≡ a·x (mod b)。所以把所有解对 b 取模，"
          "落进 [0, b) 的那个就是唯一答案。",
          "C++ 的 % 对负数返回负余数，必须写成 (x % b + b) % b。又因为 b ≥ 2 且 a·x ≡ 1 ≠ 0，"
          "所以结果不会等于 0，落在 1..b−1，正是最小正整数解。",
          "复杂度：与辗转相除同阶，b ≤ 2×10<sup>9</sup> 时递归不超过 50 层，O(log b)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

// 求 a*x + b*y = gcd(a,b) 的一组整数解，返回 gcd(a,b)
ll exgcd(ll a, ll b, ll &x, ll &y) {
    if (b == 0) {                       // 出口：a*1 + 0*0 = a
        x = 1; y = 0;
        return a;
    }
    ll x1, y1;
    ll g = exgcd(b, a % b, x1, y1);     // 规模先变小
    x = y1;                             // 回代：a 的系数
    y = x1 - (a / b) * y1;              // 回代：b 的系数
    return g;
}

int main() {
    ll a, b, x, y;
    cin >> a >> b;

    exgcd(a, b, x, y);                  // 得到 a*x + b*y = gcd(a,b) = 1
    x = (x % b + b) % b;                // 归一化到 [0, b)：先 % 再 +b 再 %
    cout << x << "\n";
    return 0;
}''',
    explain=[
        ("ll exgcd(ll a, ll b, ll &x, ll &y)", "x、y 用引用传递，答案靠它们带出；返回值是 gcd。"
                                              "a、b 都是 long long，因为上限 2×10^9 已经贴着 int 的边缘。"),
        ("if (b == 0) { x = 1; y = 0; return a; }",
         "递归出口，也就是辗转相除的最后一步：此时 gcd = a，取 x = 1、y = 0 使 a·1 + 0·0 = a 成立。"),
        ("exgcd(b, a % b, x1, y1)", "把 (a, b) 换成 (b, a mod b)。这是整个算法唯一“变小”的地方，"
                                    "也是它必然终止的原因。"),
        ("x = y1; y = x1 - (a / b) * y1;", "回代。由 b·x1 + (a − (a/b)·b)·y1 = g 直接对照系数得到，不能写反。"),
        ("x = (x % b + b) % b;", "★ 归一化。exgcd 给的解可能为负（例如 a = 2、b = 3 时 x = −1），"
                                 "负余数仍是负数，必须加 b 再取模才能落进 [0, b)。"),
        ("cout &lt;&lt; x", "b ≥ 2 且 a·x ≡ 1 (mod b)，所以 x 不会是 0；归一化后的值就是最小正整数解。"),
    ],
    pitfalls=["输出 x 而不归一化：样例 3 10 恰好是正数 7，看不出问题；换 a = 2、b = 3 会输出 −1（正确答案 2），WA。",
              "把 <code>x % b</code> 当成“取最小正数”：C++ 的余数跟随被除数符号，负数取模还是负数。",
              "回代公式写错：把 <code>x = y1; y = x1 - (a/b)*y1;</code> 里的 x1、y1 对调，"
              "样例 3 10 立刻输出 1 而不是 7。这两行必须从 a mod b 的展开式自己推一遍。",
              "把递归参数换成 <code>exgcd(b, a % b, y, x)</code>（另一种紧凑写法）却照抄上面两行回代公式——"
              "两种写法必须成套使用，混用会得到错误的符号。",
              "参数用 int：a、b 到 2×10<sup>9</sup>，中间 <code>a / b</code>、乘法都贴着 int 上限，统一 long long 更安全。"],
    sample="输入：\n3 10\n输出：\n7",
)

PORTAL = {
    "course": "数论入门",
    "mark": "\u2124",
    "home": "../../\u6570\u5b66\u5206\u533a/\u6570\u8bba/index.html",
    "intro": "裴蜀定理、模逆元、快速幂背后的 Fermat\u2013Euler 定理，在《数论入门》里都有完整证明。"
             "本节只给结论和用法，证明过程去那里补。",
    "links": [
        ("1.2", "Euclid 算法与 B\u00e9zout 恒等式",
         "../../\u6570\u5b66\u5206\u533a/\u6570\u8bba/sections/1-2.html",
         "gcd 为什么能取余，exgcd 怎么解 ax+by=gcd 与线性丢番图方程"),
        ("2.1", "同余、逆元与中国剩余定理",
         "../../\u6570\u5b66\u5206\u533a/\u6570\u8bba/sections/2-1.html",
         "同余类的运算、模逆存在的条件、CRT 怎么合并多个模条件"),
        ("2.2", "快速幂、Fermat\u2013Euler 与 Wilson 定理",
         "../../\u6570\u5b66\u5206\u533a/\u6570\u8bba/sections/2-2.html",
         "a^(p-1)\u22611 的证明，以及它为什么能用来求逆元"),
    ],
}

LESSONS = [LESSON(
    40, "最大公约数、同余与快速幂",
    "数论应用的三件套：辗转相除求 gcd 与 lcm、扩展欧几里得解同余方程与逆元、"
    "二进制拆分求 a^b mod m。每一件都附一条防溢出规矩：lcm 先除后乘、快速幂每步取模、乘积超范围上 __int128。",
    65, ["gcd", "扩展欧几里得", "快速幂"], "普及/提高-",
    SEC, math=M, portal=PORTAL, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛入门笔记》数论章节：gcd、同余与快速幂",
          "《算法竞赛进阶指南》0x33 同余：扩展欧几里得与逆元",
          "《算法竞赛试炼场：洛谷300题精析》P1226、P1082 两题的精析",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》第 31 条：把乘法搬到大类型里算"],
)]
