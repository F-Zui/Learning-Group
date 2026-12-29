# -*- coding: utf-8 -*-
"""第 31 节 · 字符串哈希与 Trie"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

SEC.append(P("字符串题只有两个基本动作：<b>比较</b>和<b>查找</b>。一万个长 1000 的串两两比较是 5×10<sup>10</sup> 次，必然超时。"
             "本节按三个主题展开：<b>多项式哈希</b>（整串去重与 O(1) 子串比较）、<b>Trie 字典树</b>（折叠公共前缀做前缀计数）和 <b>01-Trie</b>（按二进制位建树求最大异或）。"))

SEC.append(Q("哈希回答“这两个串一样吗”，Trie 回答“这个前缀出现过几次”，"
             "01-Trie 回答“和 x 异或最大的数是谁”。三个问题，一条共同的思路：把串或数变成可以随手比较、随手走几步的东西。"))

SEC.append(T(["任务", "规模", "工具", "单次操作", "主要风险"], [
    ["判断两个串是否相等", "长 10<sup>6</sup>，比较 10<sup>5</sup> 次", "多项式哈希", "O(1)", "哈希冲突 → 判成相等"],
    ["求子串 [l, r] 的指纹", "长 10<sup>6</sup>，询问 10<sup>5</sup> 次", "前缀哈希 + 幂表", "O(1)", "同上"],
    ["插入 / 查询一个串", "总长 10<sup>6</sup>", "Trie", "O(len)", "数组开小 → RE"],
    ["和 x 异或最大的数", "n ≤ 10<sup>5</sup>，值 &lt; 2<sup>31</sup>", "01-Trie", "O(31)", "位宽取错 → WA"],
]))

# ================================================================ 主题一：多项式哈希与子串指纹
SEC.append(INTRO(
    "多项式哈希：自然溢出（ull）与双哈希",
    what=[
        P("多项式哈希把字符串看成一个 B 进制数并取模：<code>H(s) = Σ s_i·B^{L-i} mod M</code>，从而把整个串压成一个 64 位整数指纹。"
          "用 <code>unsigned long long</code>（简称 <code>ull</code>）时，无符号溢出由硬件直接按 2<sup>64</sup> 取模，一次 <code>%</code> 都不写；"
          "需要防专门构造的 anti-hash 数据时，用两套互不相同的 <code>(模数, 基数)</code> 组成 <code>pair</code> 做双哈希。"),
    ],
    can=[
        L([
            "O(L) 预处理整串或前缀哈希，O(1) 判断两串或任意两段子串是否相等；",
            "配合 <code>sort + unique</code> 在 O(Σ|s| + N log N) 内完成 N 个字符串去重；",
            "双哈希把被定向构造卡掉的风险压到几乎为零，代价仅常数 ×2、代码多三行。",
        ]),
    ],
    frame=[
        T(["要素", "单哈希（自然溢出）", "双哈希（防卡）"], [
            ["类型 / 模数", "<code>unsigned long long</code>（模 2<sup>64</sup>，0 ~ 1.84×10<sup>19</sup>）", "<code>pair&lt;long long, long long&gt;</code>，如 10<sup>9</sup>+7 与 10<sup>9</sup>+9"],
            ["基数选择", "大于字符集的质数（131 / 13331）", "两套基数也要不同（如 131 与 13331），或运行时随机基数"],
            ["核心递推", "<code>h = h * B + (ull)c;</code>（先转无符号防负字符）", "两路分别 <code>(h * B + c) % M</code>，<code>pair</code> 自带比较"],
            ["性能与风险", "无除法指令最快；固定基数 + 2<sup>64</sup> 存在 Thue–Morse 反例", "常数 ×2；同时卡住两个模数极难"],
        ]),
        C(r'''typedef unsigned long long ull;
const ull B = 131;
ull hashSingle(const string& s) {
    ull h = 0;
    for (unsigned char c : s) h = h * B + c;     // 无符号溢出即 mod 2^64
    return h;
}

typedef long long ll;
const ll M1 = 1000000007, M2 = 1000000009, B1 = 131, B2 = 13331;
pair<ll, ll> hashDouble(const string& s) {
    ll h1 = 0, h2 = 0;
    for (unsigned char c : s) { h1 = (h1 * B1 + c) % M1; h2 = (h2 * B2 + c) % M2; }
    return {h1, h2};
}''', "单哈希与双哈希最小框架"),
        DIAG("compare", cap="同样是「溢出」：unsigned 是算法，signed 是未定义行为",
             left=("long long 自然溢出（错）", [
                 "有符号溢出是 UB，标准不保证任何结果",
                 "-O2 下编译器可以假设「不会溢出」，把比较整段优化掉",
                 "同一份代码本地对、交上去错"]),
             right=("unsigned long long（对）", [
                 "标准明确规定：按 2⁶⁴ 取模，溢出位丢弃",
                 "一次 % 都不用写，硬件免费完成",
                 "减法也回绕：1 − 2 得到 1.8×10¹⁹"]),
             note="哈希里大量用到「减法回绕」，子串哈希公式能成立正是靠它。类型选错，跑起来的就不是同一个算法了。"),
    ],
    cover="覆盖：ull 自然溢出 / 双哈希 / 基数与模数",
))

SEC.append(DERIVE(
    "自然溢出为什么免写 %，以及单哈希为什么需要升级双哈希",
    [P("逐字符累加 <code>h = h * B + c</code> 必须取模，但 <code>%</code> 除法比乘加慢 10~40 倍；"
       "换成 <code>ull</code> 自然溢出省掉取模后，又面临出题人专门造数据卡冲突（Hash Killer）的威胁。")],
    [
        ("为什么无符号溢出零成本等价于 mod 2⁶⁴",
         [P("当模数是 2<sup>64</sup> 时，取模就是保留最低 64 位、丢弃高位——64 位寄存器溢出天生做这件事，且 C++ 标准明确保证无符号算术（含减法回绕）严格按 2<sup>64</sup> 取模。"),
          P("一旦误用有符号 <code>long long</code>，溢出即未定义行为（UB），-O2 优化可能让程序本地对、评测错。")],
         [P("验证：<code>ull x = 0; --x;</code> 确定得到 2<sup>64</sup>−1；子串哈希的减法 <code>h[r] - h[l-1]*pw[len]</code> 正靠无符号减法回绕免去 <code>+M</code>。")]),
        ("随机数据很稳，但固定基数 + 2⁶⁴ 可被确定性卡掉",
         [P("由生日问题，n = 10<sup>5</sup> 个串落进 2<sup>64</sup> 个桶，期望冲突对数仅 ≈ 2.7×10<sup>−10</sup>。"
            "然而 2<sup>64</sup> 不是质数，固定奇数基数下按 Thue–Morse 串构造可以确定性地造出等长同哈希的反例。"),
          DIAG("compare", cap="单哈希够不够：随机数据够，专门造的 anti-hash 数据不够",
               left=("单哈希（B = 131，mod 2⁶⁴）", [
                   "随机数据 n = 10⁵，期望冲突 2.7×10⁻¹⁰",
                   "基数固定 → 存在 Thue–Morse 构造的反例",
                   "出题人放 Hash Killer 数据就必挂"]),
               right=("双哈希（两套模数 + 两套基数）", [
                   "要同时卡住两个不同的模数，造不出来",
                   "代价：常数 ×2、代码多三行",
                   "字符串题里最便宜的保险"]),
               note="右边不是「绝对安全」：长度 11 起就理论上存在同哈希的两个串，只是搜索代价高到没人愿意去造。")],
         [P("解决方案：用两套互不相同的大质数模数与不同基数（或运行时用 <code>steady_clock</code> 取随机基数），把攻击难度推到赛场不可行。")]),
    ],
    [P("<b>无符号自然溢出用硬件零成本实现 mod 2⁶⁴；要防 Hash Killer 则上双哈希（两套不同模数与不同基数）或随机基数</b>。")],
    cover="覆盖：自然溢出原理 / Thue–Morse 攻击 / 双哈希防卡",
    think=[
        ("双哈希一定安全吗？要构造同时卡住两个模数的数据，串至少要多长？提示："
         "两个模数乘积约 10<sup>18</sup>，而长度 L 的串有 62<sup>L</sup> 种。",
         "不绝对安全，但构造代价很高。用鸽巢算一下：长度 L 的串有 62<sup>L</sup> 种，"
         "双哈希的桶数约 10<sup>18</sup>，而 62<sup>11</sup> ≈ 5.2×10<sup>19</sup> 已经超过它，"
         "所以<b>长度 11 起就保证存在</b>同哈希的两个串。但“存在”不等于“找得到”：实际要造出来，"
         "得做生日攻击量级的搜索（约 10<sup>9</sup> 次枚举才有 50% 命中），还要同时满足两个模数，"
         "比卡 2<sup>64</sup> 难得多——所以双哈希在赛场上够用，被专门针对时仍然会崩。"
         "常见错路是以为“双哈希绝对安全所以基数可以固定”，其实基数一旦固定，攻击者就能离线搜；"
         "另一条是以为“串越长越安全”，桶数不变、可用串更多，只会更容易撞。"),
        ("把 ull 换成 uint32_t（模 2<sup>32</sup> 自然溢出），"
         "n = 10<sup>5</sup> 时期望冲突数约 1.2。这个数字说明什么？",
         "这个数字说明“撞车是必然，不是运气”："
         "期望冲突对数 = n(n−1)/(2M) = 10<sup>10</sup>/(2×4.3×10<sup>9</sup>) ≈ 1.16，"
         "标准差也是 1 的量级，意味着大约一半以上的概率至少撞一次。"
         "换成单模 10<sup>9</sup>+7 更糟：10<sup>10</sup>/(2×10<sup>9</sup>) = 5 次，几乎必错。"
         "所以 32 位哈希只适合 n ≤ 10<sup>4</sup> 量级（那时期望 ≈ 1.2×10<sup>−2</sup>），"
         "n = 10<sup>5</sup> 必须上 64 位或双哈希。"
         "常见错路是把 2<sup>32</sup> ≈ 4×10<sup>9</sup> 当成“够大”，或者觉得“冲突是概率，"
         "交上去也许能过”——期望 1 次以上就不叫概率了。"),
    ],
))

SEC.append(WALK(
    "N 个字符串里有多少个不同",
    [P('例题 · 【模板】字符串哈希 · <a href="https://www.luogu.com.cn/problem/P3370" target="_blank" rel="noopener">洛谷 P3370</a> <span class="badge diff">普及-</span> —— '
       '给定 N ≤ 10<sup>4</sup> 个大小写敏感的字符串（单串长 ≤ 1500，总长 ≤ 1.5×10<sup>7</sup>），求共有多少个不同的字符串。'),
     C("输入：\n5\nabc\naaaa\nabc\nabcc\n12345\n输出：\n4", "样例")],
    [
        ("① 逐串压成 64 位指纹",
         [C(r'''const ull B = 131;          // 基数：大于字符集(62)，且是质数
vector<ull> h;
h.reserve(n);
string s;
for (int i = 0; i < n; ++i) {
    cin >> s;
    ull x = 0;              // 必须在循环内部清零，每个串独立累加
    for (char c : s) x = x * B + (ull)c;
    h.push_back(x);
}''', "逐串算指纹")],
         [P("把“字符串去重”降级成“8 字节整数去重”，避开两两 O(L) 比较的 7×10<sup>10</sup> 次开销；基数必须大于字符集，否则如 B = 1 时 <code>ab</code> 与 <code>ba</code> 必撞。")]),
        ("② 排序 + unique 统计不同个数",
         [C(r'''sort(h.begin(), h.end());
cout << (int)(unique(h.begin(), h.end()) - h.begin()) << "\n";''', "排序去重")],
         [P("<code>unique</code> 只消除相邻重复，必须先 <code>sort</code>；整数排序是 O(N log N)，比 <code>set&lt;string&gt;</code> 每次 O(L) 比较便宜得多。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long ull;

const ull B = 131;          // 基数：大于字符集(62)，且是质数

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    vector<ull> h;
    h.reserve(n);

    string s;
    for (int i = 0; i < n; ++i) {
        cin >> s;
        ull x = 0;
        // 每个串独立从 0 开始累；乘 131 后的溢出位被丢弃，正是 mod 2^64
        for (char c : s) x = x * B + (ull)c;
        h.push_back(x);
    }

    sort(h.begin(), h.end());              // 整数排序，比字符串比较便宜得多
    // unique 把不重复的元素挪到前面，返回新结尾；减去 begin 即个数
    cout << (int)(unique(h.begin(), h.end()) - h.begin()) << "\n";
    return 0;
}''', "完整代码：洛谷 P3370")],
         [P("总输入达 1.5×10<sup>7</sup> 字符，关闭流同步 <code>ios::sync_with_stdio(false)</code> 必不可少；赛场防卡可把 <code>ull</code> 替换为双哈希 <code>pair</code>。")]),
    ],
    [P("题型特征：看到“N 个串里有多少个不同”“O(1) 判等”，先上多项式哈希再接 <code>sort + unique</code>。"),
     P("复杂度：O(Σ|s| + N log N) 时间，O(N) 额外空间。"),
     L(["基数必须大于字符集，双哈希两套基数也要不同。",
        "必须用 <code>unsigned long long</code>，<code>long long</code> 自然溢出是 UB。",
        "<code>unique</code> 前必须 <code>sort</code>；防定向卡哈希上双哈希或随机基数。"])],
    cover="覆盖：洛谷 P3370 / 字符串哈希去重",
    tags=["模型：多项式哈希 + 排序去重", "O(Σ|s| + N log N)", "坑：基数必须大于字符集", "坑：signed 溢出是 UB"],
    think=[
        ("判断“一个串是否在另一个串中出现”，哈希和下一节的 KMP 都能做，都是 O(n+m)。"
         "什么情况下哈希会退化成 O(nm)，什么情况下必须用 KMP？",
         "标准写法不会退化成 O(nm)：主串预处理 O(n)、幂表 O(n)，枚举 n−m+1 个起点各 O(1)，"
         "合计 O(n+m)。退化只发生在三种写法上：① 不用前缀哈希，每个起点重新扫 m 个字符算一份哈希，"
         "正好 O(nm)；② 哈希相等后再逐字符 verify 防冲突，"
         "遇到全 <code>a</code> 这类数据每次都要比 m 个字符，最坏 O(nm)；"
         "③ 求“最长公共前缀”时对每个起点线性往后比。必须用 KMP 的场合有两类："
         "<b>要 next 数组本身</b>（最小循环节、所有 border、前缀出现次数、AC 自动机），"
         "哈希给不出失配位置，只能对每个长度二分或枚举，退成 O(n log n) 甚至 O(n²)；"
         "<b>要求确定性正确</b>，题目专门放了 anti-hash 数据（固定基数 + 模 2<sup>64</sup> 的 Thue"
         "–Morse 构造），这时哈希不是慢，是错。"),
        ("如果题目要求“把 s 的某个位置改成另一个字符，然后判断两个子串是否相等”，"
         "前缀哈希要怎么改？提示：h[i] 是一个和，能不能用树状数组维护？",
         "关键认识：改一个字符会让后面所有 h[i] 都变，所以不能直接在 h 上做单点改。"
         "换成<b>固定指数</b>写法：令 <code>t[j] = c<sub>j</sub>·B<sup>n−j</sup></code>，"
         "那么 <code>Σ(j=l..r) t[j] = B<sup>n−r</sup>·H(l..r)</code>，"
         "区间哈希 = 两次前缀和相减再乘 <code>B<sup>n−r</sup></code> 的逆元。"
         "于是单点改字符只改 t[p] 一项，正好落在树状数组上：改一次 O(log n)，"
         "查一段 O(log n)（模意义下要预存逆元表，或者用线段树合并哈希，免掉逆元）。"
         "常见错路是“在 h[i] 上做单点修改”——修改的真实效果是给后缀每个 h[i] 加上 Δ·B<sup>i−p</sup>"
         "，这个增量随下标指数变化，普通树状数组的区间加根本表达不了，硬做出来的区间和全是错的。"),
    ],
))

SEC.append(WALK(
    "用法 · 子串哈希：一次减法抠出任意一段的指纹",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3375" target="_blank" rel="noopener">洛谷 P3375 KMP字符串匹配</a> <span class="badge diff">普及/提高-</span> —— '
       '在串 s1 中找模式串 s2 的全部出现位置（|s1|, |s2| ≤ 10<sup>6</sup>）；子串哈希可 O(1) 比对每个长度为 |s2| 的窗口指纹（border 问由下一节 KMP 完成）。'
       '本卡演示 O(1) 比较任意两段子串是否相等。'),
     C("s = abcab，问 [2,4] vs [1,3] → No（bca ≠ abc）；[1,2] vs [4,5] → Yes（ab = ab）", "手算样例")],
    [
        ("① 预处理前缀哈希 h[i] 与幂表 pw[i]",
         [C(r'''cin >> (s + 1);                 // 1 基下标，括号不能省
int n = strlen(s + 1);
pw[0] = 1;
for (int i = 1; i <= n; ++i) {
    h[i]  = h[i - 1] * B + (ull)s[i];   // 前 i 个字符的指纹
    pw[i] = pw[i - 1] * B;              // B^i 预存，免去每次 O(log n) 快速幂
}''', "建前缀哈希与幂表")],
         [P("因为 <code>h[r] = h[l-1]·B^{r-l+1} + H(l..r)</code>，预存幂表后每次询问查表只要 O(1)。")]),
        ("② 一次减法抠出区间 [l, r] 指纹",
         [C(r'''auto sub = [&](int l, int r) -> ull {
    return h[r] - h[l - 1] * pw[r - l + 1];   // 位权对齐再相减，ull 自动回绕
};''', "子串指纹"),
          DIAG("array", cap="s = abcab、B = 131 的前缀哈希：sub(2,4) 靠一次减法就抠出来了",
               cells=["97", "12805", "1677554", "219759671"], idx=False, hl=[0, 3],
               marks={3: "h[4]", 0: "h[1]"},
               note="从左到右是 h[1]…h[4]。H(2..4) = h[4] − h[1]×B³ = 219759671 − 97×2248091 = 1694844；"
                    "按定义直接算是 b、c、a 三个字符：98×131² + 99×131 + 97 = 1694844，一模一样。")],
         [P("必须把 <code>h[l-1]</code> 乘 <code>pw[r-l+1]</code> 抬到与 <code>h[r]</code> 同位权再相减；减法在 <code>ull</code> 下自动按 2<sup>64</sup> 回绕，无需 <code>+M</code>。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long ull;

const ull B = 131;
const int MAXN = 1000005;
char s[MAXN];
ull h[MAXN], pw[MAXN];          // h：前缀哈希；pw：B 的幂

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> (s + 1);             // 1 基下标，s[1] 是第一个字符
    int n = strlen(s + 1);

    pw[0] = 1;
    for (int i = 1; i <= n; ++i) {
        h[i]  = h[i - 1] * B + (ull)s[i];   // 前 i 个字符的指纹
        pw[i] = pw[i - 1] * B;              // B^i
    }

    // 子串 [l, r]（1 ≤ l ≤ r ≤ n）的指纹
    auto sub = [&](int l, int r) -> ull {
        return h[r] - h[l - 1] * pw[r - l + 1];
    };

    int q;
    cin >> q;
    while (q--) {
        int l1, r1, l2, r2;
        cin >> l1 >> r1 >> l2 >> r2;
        cout << (sub(l1, r1) == sub(l2, r2) ? "Yes\n" : "No\n");
    }
    return 0;
}''', "完整代码：子串哈希")],
         [P("预处理 O(n)，每次询问 O(1)；结合二分还能 O(log n) 求最长公共前缀（LCP），正反各建一套还能 O(1) 判回文。")]),
    ],
    [P("这个公式是所有子串题的地基：窗口匹配、二分 LCP、回文判断都靠它把逐字符比较压成 O(1) 整数比较。")],
    cover="覆盖：洛谷 P3375 / 前缀哈希 / 子串哈希 / 幂表",
    tags=["模型：前缀哈希", "O(1) 比较", "坑：h[l-1] 漏乘幂"],
))

# ================================================================ 主题二：Trie 字典树
SEC.append(INTRO(
    "Trie（字典树）：把公共前缀折成一条路径",
    what=[
        P("Trie 是一棵以“前缀”为节点、以“字符”为边的多叉树。竞赛里用静态数组 <code>ch[MAXN][26]</code> 扁平存树："
          "0 号节点既是根、也代表“边不存在”，新节点编号从 1 开始用 <code>++tot</code> 分配。"),
    ],
    can=[
        L([
            "O(|s|) 插入字符串、判断是否为完整单词（<code>ended[u]</code>）、统计有多少串以 s 为前缀（<code>pass[u]</code>），耗时与集合串数无关；",
            "节点总数 ≤ 所有串的总字符数 + 1，静态数组连续存储缓存友好、清空方便。",
        ]),
    ],
    frame=[
        T(["数组 / 变量", "含义与空间估算"], [
            ["ch[u][c]", "节点 u 沿字符 c 走到的子节点编号；0 表示边不存在，根为 0。"],
            ["tot", "已分配节点数，新建节点写 <code>ch[u][x] = ++tot</code>。"],
            ["pass[u]", "经过节点 u 的串数 = 以 u 对应前缀开头的串数。"],
            ["ended[u]", "恰好在节点 u 结束的串数，用于区分“前缀”与“完整单词”。"],
            ["空间估算", "<code>MAXN</code> 按<b>总字符数 + 1</b> 开（不是串数！）；26 叉 <code>int</code> 每节点 104 字节，10<sup>6</sup> 节点约 104 MB。"],
        ]),
        DIAG("mtree", cap="依次插入 abc、abd、ab、cab 之后的 Trie：公共前缀只存一份",
             root={"t": "0 空串", "kids": [
                 {"t": "a", "e": "a", "kids": [
                     {"t": "ab", "e": "b", "kids": [
                         {"t": "abc", "e": "c", "cells": ["end"]},
                         {"t": "abd", "e": "d", "cells": ["end"]}]}]},
                 {"t": "c", "e": "c", "kids": [
                     {"t": "ca", "e": "a", "kids": [
                         {"t": "cab", "e": "b", "cells": ["end"]}]}]}]},
             note="abc 与 abd 共享 ab 这条路径，只多花 1 个节点、不是 3 个——4 个串一共只用了 8 个节点。"),
        DIAG("btree", cap="pass / ended 在树上怎么数：插入时沿路累加 pass，结尾累加 ended",
             root={"t": "root", "cells": ["pass=4"], "kids": [
                 {"t": "a", "cells": ["pass=3"], "kids": [
                     {"t": "ab", "cells": ["pass=3", "end=1"], "kids": [
                         {"t": "abc", "cells": ["pass=1", "end=1"]},
                         {"t": "abd", "cells": ["pass=1", "end=1"]}]}]},
                 {"t": "c", "cells": ["pass=1"], "kids": [
                     {"t": "ca", "cells": ["pass=1", "end=1"], "kids": [
                         {"t": "cab", "cells": ["pass=1", "end=1"]}]}]}]},
             note="查询「多少个串以 p 为前缀」只需 O(len) 走到节点 p 读一次 pass[p]，不用往下遍历子树。"),
    ],
    cover="覆盖：Trie / ch 数组 / pass 与 ended / 空间估算",
))

SEC.append(DERIVE(
    "前缀为什么能只存一份，且 pass 与 ended 缺一不可",
    [P("哈希能 O(1) 判两串相等，却答不出“集合里有多少串以 s 为前缀”（暴力扫 N 个串要 O(N|s|)）。"
       "要让查询开销只和 |s| 有关、与集合规模 N 无关，就必须把重复前缀折叠到同一批节点上。")],
    [
        ("共享前缀折成树路径，查询退化成走 |s| 步",
         [P("插入时若 <code>!ch[u][x]</code> 才新建节点，否则直接复用已有边。每个字符最多新增一个节点，"
            "故节点总数 ≤ 总字符数 + 1；所有以 s 为前缀的串都必经 s 走到的那个节点 u。")],
         [P("注意：全局数组默认全 0，因此用 0 表示“无边”、判定写 <code>if (!ch[u][x])</code>；若误写 <code>== -1</code> 会把 0 号根当合法子节点死循环。")]),
        ("沿路记 pass、终点记 ended，两件事分开记",
         [P("<code>ab</code> 是 <code>abc</code> 的前缀，但 <code>ab</code> 自己未必被插入过——此时 <code>pass[ab] &gt; 0</code> 而 <code>ended[ab] == 0</code>。"
            "插入时每走一步 <code>++pass[u]</code>，循环结束后 <code>++ended[u]</code>，就能同时回答“前缀计数”和“单词判存在”。")],
         [P("查询只需写一个 <code>node(s)</code> 返回终点编号（走不通返回 -1），外层按需读取 <code>pass[u]</code> 或 <code>ended[u]</code>。")]),
    ],
    [P("<b>Trie 用数组扁平存前缀树，O(|s|) 插入查询；pass 数经过次数、ended 判单词结尾，MAXN 必须按总字符数开</b>。")],
    cover="覆盖：共享前缀原理 / pass 与 ended 区分",
    think=[
        ("Trie 的空间是 O(总字符数)。那它比“把所有串塞进 set”省在哪？"
         "如果字符集是 10<sup>5</sup> 个汉字，<code>ch[u][c]</code> 还能这么开吗？替代方案是什么？",
         "省的是<b>公共前缀</b>，不是字符：Trie 的节点数 = 不同前缀的个数 + 1，"
         "所有串共享同一段前缀时那一段只存一份；set 里每个串的每个字符都各存一份，"
         "外加红黑树每节点约 40 字节。但 Trie 的节点很贵——<code>ch[u][26]</code> 是 104 字节/节点"
         "，所以字符串几乎没公共前缀时 Trie 反而更费："
         "总长 1.5×10<sup>7</sup> 时就是 1.5×10<sup>7</sup>×104 ≈ 1.5 GB，必然 MLE。"
         "字符集到 10<sup>5</sup> 个汉字时 <code>ch[u][c]</code> 绝对不能这样开（每节点 400 KB）："
         "换成邻接表（<code>vector&lt;pair&lt;int,int&gt;&gt;</code> 或 <code>map</code> 存“字符 →"
         " 子节点”），或者把用到的字符离散化后压成小整数，再或者用“左儿子右兄弟”的链表表示。"
         "常见错路是以为“Trie 一定比 set 省”，于是照着 26 叉模板开到总长上限，"
         "评测机上直接开不出内存。"),
        ("为什么哈希替代不了 Trie 的“前缀计数”？前缀哈希能算出“某个前缀的指纹”，"
         "但它答不了哪个问题？",
         "哈希答不出“有多少个串以 s 为前缀”。"
         "它能 O(1) 判出“某一个串是不是以 s 开头”（比该串的前缀哈希），"
         "但要数个数就得把 N 个串全扫一遍，代价 O(N) 次比较——Trie 是 O(|s|)，与 N 完全无关。"
         "根子在于哈希把每个串<b>独立</b>压成一个数：共享 999 个字符前缀的两个串，"
         "那 999 个字符的贡献混在同一个 64 位数里，取不出结构；"
         "Trie 的 <code>pass[u]</code> 天生就是“经过这个节点的串数”，"
         "因为公共前缀在树上是同一批节点。常见错路是“把所有前缀都哈希一遍存进哈希表”——那确实能数，"
         "但每个串的每个前缀都要算一次，总共 ΣM<sub>i</sub> 个条目，"
         "空间和 Trie 同量级而常数大得多，还丢掉了字典序，等于用哈希表把 Trie 重写了一遍。"),
    ],
))

SEC.append(WALK(
    "用法 · Trie：公共前缀只存一份，问“有多少个以它开头”",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P8306" target="_blank" rel="noopener">洛谷 P8306 字典树</a> <span class="badge diff">普及/提高-</span> —— '
       '给定 n 个模式串与 q 次询问（字符串总长 ≤ 3×10<sup>6</sup>），每次问有多少个模式串以给定串为前缀（注意 P8306 含大小写与数字，字符集需扩到 62）。'
       '本卡以小写字母版演示 <code>insert</code> 与 <code>node</code> 查询。'),
     C("插入 abc / abd / ab；问 ab → 3 1（3 个前缀、本身是词）；问 z → 0 0", "手算样例")],
    [
        ("① 插入：复用公共边，沿路 ++pass、终点 ++ended",
         [C(r'''void insert(const string& s) {
    int u = 0;                         // 根
    for (char c : s) {
        int x = c - 'a';
        if (!ch[u][x]) ch[u][x] = ++tot;   // 没有这条边才新建：前缀只存一份
        u = ch[u][x];
        ++pass[u];                     // 放在走完一步之后，统计经过 u 的串数
    }
    ++ended[u];                        // 循环外加一次：有一个串在这里结束
}''', "insert")],
         [P("<code>++pass[u]</code> 在循环内、<code>++ended[u]</code> 在循环外，差一行含义完全不同；<code>MAXN</code> 必须按所有串总长 + 1 开。")]),
        ("② 查询：沿边走到终点，路断返回 -1",
         [C(r'''int node(const string& s) {            // 返回路径终点；-1 表示路断了
    int u = 0;
    for (char c : s) {
        int x = c - 'a';
        if (!ch[u][x]) return -1;
        u = ch[u][x];
    }
    return u;
}''', "node 查询")],
         [P("走不通立刻返回 -1（前缀数必为 0）；单次查询 O(|s|)，与集合大小完全无关。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;               // 节点上限 = 所有串总长 + 1
int ch[MAXN][26], pass[MAXN], ended[MAXN], tot = 0;

void insert(const string& s) {
    int u = 0;                         // 根
    for (char c : s) {
        int x = c - 'a';
        if (!ch[u][x]) ch[u][x] = ++tot;   // 没有这条边才新建：前缀只存一份
        u = ch[u][x];
        ++pass[u];                     // 经过 u 的串多了一个
    }
    ++ended[u];                        // 有一个串在这里结束
}

int node(const string& s) {            // 返回路径终点；-1 表示路断了
    int u = 0;
    for (char c : s) {
        int x = c - 'a';
        if (!ch[u][x]) return -1;
        u = ch[u][x];
    }
    return u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, q;
    cin >> n >> q;
    string s;
    for (int i = 0; i < n; ++i) { cin >> s; insert(s); }

    while (q--) {
        cin >> s;
        int u = node(s);
        if (u == -1) { cout << "0 0\n"; continue; }
        cout << pass[u] << " " << (ended[u] > 0 ? 1 : 0) << "\n";
        // 第一个数：以 s 为前缀的串数；第二个数：s 自己是不是一个插入过的串
    }
    return 0;
}''', "完整代码：Trie")],
         [P("多组测试数据题（如 P8306）记得只清 <code>0..tot</code> 的节点再置 <code>tot = 0</code>，切忌每次 <code>memset</code> 整个大数组导致 TLE。")]),
    ],
    [P("看到“前缀出现次数”“按字典序第 k 小”“单词查重/补全”就用 Trie；插入与查询均 O(len)。")],
    cover="覆盖：洛谷 P8306 / Trie 插入与前缀计数",
    tags=["模型：字典树", "O(len) 插入查询", "坑：MAXN 按总长开"],
))

# ================================================================ 主题三：01-Trie
SEC.append(INTRO(
    "01-Trie：把整数按二进制位建树求最大异或",
    what=[
        P("把 Trie 的 26 条字符边换成 0、1 两条二进制边，把每个整数从最高位（第 30 位）到最低位（第 0 位）看成一条 31 长的 01 串插进树里，就得到 <b>01-Trie</b>。"),
    ],
    can=[
        L([
            "O(31) 插入一个 31 位整数；",
            "O(31) 查询集合中与 x 异或值最大（或最小）的数，与集合大小 n 无关；",
            "扩展节点计数 <code>cnt[u]</code> 后，还能支持删除或统计“异或值 ≥ k 的数对数”。",
        ]),
    ],
    frame=[
        T(["要点", "规范与估算"], [
            ["数组大小", "<code>int ch[MAXN * 31][2]</code>：每个数最多占 31 个节点，n = 10<sup>5</sup> 约 3.1×10<sup>6</sup> 节点（~25 MB）。"],
            ["位宽选择", "值 &lt; 2<sup>31</sup> 从 <code>b = 30</code> 降到 0；值到 10<sup>18</sup> 改 <code>b = 62</code> 且位运算用 <code>1LL &lt;&lt; b</code>。"],
            ["贪心方向", "求最大异或：尽量走反边 <code>ch[u][c ^ 1]</code>；求最小异或：尽量走同边 <code>ch[u][c]</code>。"],
        ]),
        C(r'''const int MAXN = 100005;
int ch[MAXN * 31][2], tot = 0;

void insert(int x) {
    int u = 0;
    for (int b = 30; b >= 0; --b) {
        int c = (x >> b) & 1;
        if (!ch[u][c]) ch[u][c] = ++tot;
        u = ch[u][c];
    }
}
int query(int x) {
    int u = 0, r = 0;
    for (int b = 30; b >= 0; --b) {
        int c = (x >> b) & 1;
        if (ch[u][c ^ 1]) { r |= 1 << b; u = ch[u][c ^ 1]; }
        else u = ch[u][c];
    }
    return r;
}''', "01-Trie 最小框架"),
    ],
    cover="覆盖：01-Trie / 二进制建树 / 位宽与空间",
))

SEC.append(DERIVE(
    "异或没有单调性，为什么从高位逐位走反边一定全局最优",
    [P("求 n = 10<sup>5</sup> 个数里与 x 异或最大的数，两两枚举要 5×10<sup>9</sup> 次；"
       "异或既不保序也不能前缀相减，必须找到能把答案逐位敲定的性质。")],
    [
        ("位权碾压：高位赢 1 胜过全部低位之和",
         [P("异或结果第 b 位取 1 贡献 2<sup>b</sup>，而所有更低位全取 1 合计只有 2<sup>b</sup>−1 &lt; 2<sup>b</sup>。"
            "因此只要高位能让异或出 1，低位怎么组合都追不回来，局部高位贪心严格等价于全局最优。")],
         [P("验证：于是“求最大异或”拆成了 31 个从高到低的独立二选一：有反边 <code>ch[u][c ^ 1]</code> 就必走并把 <code>1 &lt;&lt; b</code> 记进答案，否则只能走同边。")]),
        ("复杂度与值域红线",
         [P("每个数固定走 31 步，n = 10<sup>5</sup> 总代价约 3.1×10<sup>6</sup> 步、空间 25 MB。"
            "注意两个 &lt; 2<sup>31</sup> 的数异或仍在 <code>int</code> 内；若值域扩大到 2<sup>31</sup> 以上，<code>1 &lt;&lt; b</code> 必须改成 <code>1LL &lt;&lt; b</code> 且答案换 <code>long long</code>。")],
         [P("注意：<code>MAXN * 31</code> 绝不能按点数 <code>MAXN</code> 开，否则立刻越界 RE。")]),
    ],
    [P("<b>2<sup>b</sup> &gt; 2<sup>b</sup>−1 保证从高位往下逐位走反边一定最优；01-Trie 用 O(31) 把最大异或查询降到与 n 无关</b>。")],
    cover="覆盖：01-Trie 贪心证明 / 位宽与溢出",
    think=[
        ("01-Trie 求“最大异或对”是 O(31n)。如果改问“异或值 ≥ k 的数对有多少个”，怎么在树上做？"
         "提示：走边时同时统计子树里的数值个数。",
         "在 01-Trie 上边统计：每个节点记 <code>cnt[u]</code> = 子树里的数值个数（插入时沿路 ++）"
         "。对每个 x 从第 30 位往下走，同时看 k 的当前位：k 这一位是 0，就往“异或出 1”的反边走，"
         "并把那条边整棵子树的 <code>cnt</code> 一次性加进答案（这一位已经比 k 大，低位随便），"
         "然后自己走“异或出 0”的边继续；k 这一位是 1，就只能走反边（走同边立刻小于 k，整枝舍弃），"
         "继续往下。走到 b &lt; 0 说明正好等于 k，也算一对。每个 x 走 31 步、每步 O(1)，"
         "总 O(31n)；这样每个数对会被数两遍，最后除以 2（或者先插入全部、再统一查询）。"
         "常见错路是只在“等于 k”时判一次，把“高位已经严格大于”的整片子树漏掉，答案偏小；"
         "另一条是对每个 x 遍历整棵子树，直接退化成 O(n²)。"),
    ],
))

SEC.append(WALK(
    "用法 · 01-Trie：每一位尽量走反边，求最大异或",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4551" target="_blank" rel="noopener">洛谷 P4551 最长异或路径</a> <span class="badge diff">提高+/省选-</span> —— '
       'n ≤ 10<sup>5</sup> 个点的带权树求任意两点路径边权异或最大值；先求出根到各点异或值 d[u] 后，问题等价于序列最大异或对（树上完整版见节末挑战 2）。'),
     C("输入：n = 3，序列 3 10 25\n输出：26（3 ⊕ 25 = 26）", "样例")],
    [
        ("① 按位建树与查询走反边",
         [C(r'''int query(int x) {                     // 返回与 x 异或能得到的最大值
    int u = 0, r = 0;
    for (int b = 30; b >= 0; --b) {
        int c = (x >> b) & 1;
        if (ch[u][c ^ 1]) {            // 反边存在 → 这一位异或出 1，必选
            r |= 1 << b;
            u = ch[u][c ^ 1];
        } else {
            u = ch[u][c];              // 没得选，这一位异或出 0
        }
    }
    return r;
}''', "按位贪心查询"),
          DIAG("flow", cap="01-Trie 查询：从第 30 位往下，每一位都尽量走反边", items=[
              "树里已插入 3、10、25；查询 x = 5（二进制 00101）",
              {"c": "for (int b = 30; b >= 0; --b) { int c = (x >> b) & 1; ... }",
               "t": "从最高位开始：第 b 位的一个 1 抵得过所有低位之和"},
              {"q": "ch[u][c ^ 1] 存在 ？", "yes": "r |= 1 << b; u = ch[u][c ^ 1]; 这一位异或出 1，必选",
               "no": "u = ch[u][c]; 反边不存在，这一位只能异或出 0"},
              {"q": "还有更低的位 ？", "yes": "b 减一，回到上一步", "no": "返回 r"},
              "x = 5 查到时第 4、3、2 位都走成了反边：r = 2⁴ + 2³ + 2² = 28，而 25 ⊕ 5 正好是 28",
          ])],
         [P("从第 30 位降到 0，保证覆盖所有 &lt; 2<sup>31</sup> 的非负整数；位宽写小（如从 20 起）会漏高位导致 WA。")]),
        ("② 边读边算：先问后插，确保配对来自两个不同元素",
         [C(r'''int ans = 0;
for (int i = 1; i <= n; ++i) {
    int x;
    cin >> x;
    if (i > 1) ans = max(ans, query(x));   // 先问已有的数，不会问到自己
    insert(x);
}''', "先问后插")],
         [P("先 <code>query</code> 再 <code>insert</code>：每对数只算一次且避免问到自己（在求最小异或或计数题里写反会直接算错）。")]),
        ("③ 完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int ch[MAXN * 31][2], tot = 0;         // 每个数最多占 31 个节点

void insert(int x) {
    int u = 0;
    for (int b = 30; b >= 0; --b) {    // 从最高位开始，高位决定大小
        int c = (x >> b) & 1;
        if (!ch[u][c]) ch[u][c] = ++tot;
        u = ch[u][c];
    }
}

int query(int x) {                     // 返回与 x 异或能得到的最大值
    int u = 0, r = 0;
    for (int b = 30; b >= 0; --b) {
        int c = (x >> b) & 1;
        if (ch[u][c ^ 1]) {            // 反边存在 → 这一位异或出 1，必选
            r |= 1 << b;
            u = ch[u][c ^ 1];
        } else {
            u = ch[u][c];              // 没得选，这一位异或出 0
        }
    }
    return r;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    int ans = 0;
    for (int i = 1; i <= n; ++i) {
        int x;
        cin >> x;
        if (i > 1) ans = max(ans, query(x));   // 先问已有的数，答案一定来自两个不同的数
        insert(x);
    }
    cout << ans << "\n";
    return 0;
}''', "完整代码：01-Trie 求最大异或对")],
         [P("n = 10<sup>5</sup> 时总代价 O(31n) ≈ 3×10<sup>6</sup>；加上树上前缀异或 d[u] 就是 P4551 正解。")]),
    ],
    [P("看到“异或最大/最小”“值域 &lt; 2<sup>31</sup>”“按位统计”就用 01-Trie；单次 O(31)，持久化版本还能查区间最大异或。")],
    cover="覆盖：洛谷 P4551 / 01-Trie / 最大异或对",
    tags=["模型：二进制 Trie", "O(31) 查询", "坑：位宽取错"],
))

SEC.append(WARN("这一节的 7 种错法（都带症状）", [
    "<b>RE / 段错误</b>。—— Trie 的 MAXN 按“串的个数”开成 10<sup>4</sup>。节点数等于<b>总字符数</b>，"
    "1 万个长 1500 的串要 1.5×10<sup>7</sup> 个节点，insert 时写 ch[u][x] 越界。",
    "<b>WA，形如 ab 和 ba 被判成同一个串</b>。—— 基数取了 B = 1 或 2，哈希退化成字符求和，任何重排都同值。"
    "B 必须大于字符集大小。",
    "<b>WA，本地全对、-O2 下答案诡异</b>。—— 用 <code>long long</code> 做自然溢出。有符号溢出是 UB，"
    "编译器可以按“不会溢出”优化。必须 <code>unsigned long long</code>。",
    "<b>TLE</b>。—— 用 <code>set&lt;string&gt;</code> 或 <code>map&lt;string,int&gt;</code> 存 10<sup>5</sup> 个长 10<sup>3</sup> 的串："
    "每次比较 O(L)，总代价 O(N·L·log N)。哈希后排序整数是 O(N log N)。",
    "<b>WA，只有个别测试点错</b>。—— 单哈希被卡。长串 + 固定基数 + 模 2<sup>64</sup> 有确定的 Thue–Morse 反例，"
    "换双哈希或随机基数。",
    "<b>RE / 死循环</b>。—— 用 -1 表示“边不存在”，但全局数组默认 0。判定写成 <code>if (ch[u][x] == -1)</code> "
    "永远不成立，于是把 0 当成合法子节点原地打转。约定：0 表示不存在，编号从 1 开始。",
    "<b>WA，01-Trie 答案偏小</b>。—— 位宽只写到第 20 位而数据里有 10<sup>6</sup> 以上的数；"
    "或者值域到 2<sup>31</sup> 还写 <code>1 &lt;&lt; 31</code>（有符号移位溢出），应写 <code>1LL &lt;&lt; b</code>。",
]))

SEC.append(REPRO("关掉页面，把 P3370 从空文件敲一遍并 AC。",
                 "改一改 ①：把 B 改成 1，输入 <code>5 / ab / ba / abc / cba / aabb</code>，"
                 "不同字符串数会从 5 变成 3。想清楚哪几对撞了。",
                 "改一改 ②：把 <code>ull</code> 全换成 <code>long long</code>，加 <code>-O2</code> 编译，"
                 "输入 10<sup>5</sup> 个随机串，对比两种写法的答案是否一致。",
                 "改一改 ③：把 sort + unique 换成 <code>set&lt;ull&gt;</code>，用 time 命令比较 10<sup>5</sup> 个串的耗时差。",
                 "改一改 ④：在 01-Trie 里把位宽从 30 改成 20，输入 10<sup>6</sup> 以内的数，看答案错在哪一位。",
                 "改一改 ⑤：给子串哈希那题加一组询问，让 l1、r1、l2、r2 长度不同，验证“长度不同必然不等”是否由公式自动保证。"))

M = MATH("哈希为什么会有冲突：生日问题与 2^64", [
    P("多项式哈希把长 L 的串映射到 <b>H(s) = Σ s<sub>i</sub>·B<sup>L−i</sup> mod M</b>。"
      "不取模时这是 B 进制表示，B 大于字符集时不同串必得不同整数；取模把 M 以外的信息丢掉了，"
      "不同的串就可能落到同一个余数上，这就是冲突。"),
    P("<b>生日问题</b>：把 n 个串丢进 M 个桶，期望冲突对数 ≈ n(n−1)/(2M)。"
      "要让冲突概率低于 10<sup>−6</sup>，需要 M ≳ 5×10<sup>11</sup>·n<sup>2</sup>。"),
    T(["模数", "大小", "n = 10⁵ 时的期望冲突数", "能否被构造攻击"], [
        ["2<sup>32</sup>", "4.3×10<sup>9</sup>", "≈ 1.2", "能"],
        ["2<sup>64</sup>", "1.8×10<sup>19</sup>", "≈ 2.7×10<sup>−10</sup>", "能（Thue–Morse）"],
        ["10<sup>9</sup>+7 单哈希", "10<sup>9</sup>", "≈ 5", "能"],
        ["双哈希 10<sup>9</sup>+7 × 10<sup>9</sup>+9", "10<sup>18</sup>", "≈ 5×10<sup>−9</sup>", "极难"],
    ]),
    P("<b>为什么模 2<sup>64</sup> 特别脆</b>：2<sup>64</sup> 不是质数，奇数基数 B 的高次幂在模 2<sup>64</sup> 下很快退化，"
      "于是可以用“差分”构造出等长且哈希相同的两个串。已知的构造按 Thue–Morse 串取位"
      "（第 i 位由 popcount(i) 的奇偶决定），在模 2<sup>64</sup>、基数为奇数时两个串哈希完全相同。"
      "这就是 anti-hash 数据的来源——它不是运气，是构造。"),
    P("<b>双哈希为什么够</b>：两套哈希同时撞上的概率近似为两个概率之积。两个 10<sup>9</sup> 量级的模数给到 10<sup>18</sup> 的组合空间，"
      "且出题人要同时对两个不同模数构造反例，难度远超对 2<sup>64</sup>。代价只是常数 ×2。"),
    P("<b>子串哈希的恒等式</b>：h[r] = h[l−1]·B<sup>r−l+1</sup> + H(l..r)，移项即 "
      "<b>H(l..r) = h[r] − h[l−1]·B<sup>r−l+1</sup></b>。这一步把任意子串的指纹变成两次查表加一次乘法，"
      "是所有“子串比较”类题目的地基。"),
    P("<b>基数怎么选</b>：B 要大于字符集（否则不同字符会进位混叠），且最好与模数互质（取质数最省事）。"
      "131、13331 是习惯用法；更稳的是运行时随机取一个 10<sup>8</sup> 附近的质数，让反例无法预先构造。"),
])

CHECK = [
    "能默写多项式哈希的那一行，并说清为什么必须用 unsigned long long 而不是 long long。",
    "能写出子串哈希公式，并解释 h[l−1]·B<sup>r−l+1</sup> 这一项在做什么、去掉会错成什么样。",
    "能说出单哈希、双哈希在 n = 10<sup>5</sup> 时的冲突期望值数量级，并知道 Hash Killer 的存在。",
    "能默写 Trie 的 insert 与 node 查询，说清 0 号为什么既是根又是“不存在的边”。",
    "能默写 01-Trie 的插入与查询，并用“高位大于所有低位之和”解释贪心的正确性。",
    "拿到一道字符串题，能判断该用哈希、Trie，还是该等下一节的 KMP。",
]

CH2 = CH(
    "最长异或路径", "P4551", "提高-/提高", "https://www.luogu.com.cn/problem/P4551",
    [P("给定一棵 n 个点的带权树，点编号 1..n。一条“异或路径”指树上 u、v 两点之间唯一路径上"
       "所有边权的异或值。求所有点对之间异或路径的最大值。"),
     P("输入：第一行一个整数 n（1 ≤ n ≤ 10<sup>5</sup>）；接下来 n−1 行，每行三个整数 u、v、w，"
       "表示 u 与 v 之间有一条权值为 w 的边（0 ≤ w &lt; 2<sup>31</sup>）。"),
     P("输出：一行一个整数，最大的异或路径值。"),
     P("样例：4 个点，边是 (1,2,3)、(2,3,4)、(2,4,6)。1 到 3 要经过权值 3 和 4 两条边，3 ⊕ 4 = 7，"
       "这一对是所有点对里最大的。")],
    hint=["先把问题从树上搬下来：记 d[u] 为“根走到 u”这一路的边权异或值。一条 u→v 的路径，"
          "和 d[u]、d[v] 之间差了什么？注意异或的逆运算是它自己，两个相同的数异或起来是多少？",
          "树上 n 个 d 值两两异或要 5×10<sup>9</sup> 次。本节正课里有个结构能把“和 x 异或最大”压到 31 步，"
          "它要求的输入是“一堆整数”还是“一棵树”？",
          "别按点数开数组：一个数要 31 个二进制位，10<sup>5</sup> 个数最多需要 3.1×10<sup>6</sup> 个 Trie 节点。"],
    idea=["记 d[u] 为根到 u 路径上的边权异或值。u→v 的路径 = u→lca→v，而 d[u] ⊕ d[v] 里"
          "“根→lca”那一段出现了两次，异或后归零，剩下的正好是 u→v 这一段的异或值。"
          "所以答案 = max{d[u] ⊕ d[v]}，与树的形状无关，只跟这 n 个数有关。",
          "题目于是变成：给 n 个不超过 2<sup>31</sup> 的整数，求两两异或的最大值。暴力 C(n,2) = 5×10<sup>9</sup> 次，超时。",
          "把这 n 个数从第 30 位到第 0 位插进 01-Trie，查询 x 时从高位往下走：只要 x 这一位的反向儿子存在，"
          "就一定走它。因为第 k 位贡献 2<sup>k</sup>，而 2<sup>k</sup> 大于所有更低位之和 2<sup>k</sup>−1，"
          "所以“先保高位”的贪心不会错。",
          "对每个 d[i] 查一次，答案取最大。单次 31 步，总计 O(31n)；Trie 节点数上限 31n+1。",
          "边界：n = 1 时没有边，只有 d[1] = 0，答案为 0（自己和自己异或）；w 可以取 0；"
          "d 用 int 就够，因为异或不会超过 2<sup>31</sup>−1。",
          "复杂度：时间 O(31n)，空间 O(31n)，n = 10<sup>5</sup> 时约 3.1×10<sup>6</sup> 个节点、25 MB。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int head[MAXN], nxt[MAXN << 1], to[MAXN << 1], wt[MAXN << 1], ecnt = 0;
int d[MAXN];                 // d[u] = 根到 u 的边权异或值
bool vis[MAXN];

void addEdge(int u, int v, int w) {
    to[++ecnt] = v; wt[ecnt] = w; nxt[ecnt] = head[u]; head[u] = ecnt;
}

// 01-Trie：每个数从第 30 位插到第 0 位，节点数 <= 31n + 1
const int MAXT = 3200005;
int ch[MAXT][2], tot = 0;

void insert(int x) {
    int u = 0;
    for (int i = 30; i >= 0; --i) {
        int b = (x >> i) & 1;
        if (!ch[u][b]) ch[u][b] = ++tot;      // 走不通才建新点，前缀靠共享
        u = ch[u][b];
    }
}

int query(int x) {
    int u = 0, res = 0;
    for (int i = 30; i >= 0; --i) {
        int b = (x >> i) & 1;
        if (ch[u][b ^ 1]) {                    // 反向位存在就先走，这一位能拿到 1
            res |= 1 << i;
            u = ch[u][b ^ 1];
        } else {
            u = ch[u][b];
        }
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    for (int i = 1; i < n; ++i) {
        int u, v, w;
        cin >> u >> v >> w;
        addEdge(u, v, w);
        addEdge(v, u, w);
    }
    // 迭代 BFS 求前缀异或：链状树深度 10^5，递归 DFS 有爆栈风险
    queue<int> q;
    q.push(1);
    vis[1] = true;
    while (!q.empty()) {
        int u = q.front(); q.pop();
        insert(d[u]);
        for (int e = head[u]; e; e = nxt[e]) {
            int v = to[e];
            if (vis[v]) continue;
            vis[v] = true;
            d[v] = d[u] ^ wt[e];               // 异或是自己的逆运算，可沿路径累积
            q.push(v);
        }
    }
    int ans = 0;
    for (int i = 1; i <= n; ++i) ans = max(ans, query(d[i]));
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("d[v] = d[u] ^ wt[e];", "地基：异或是自己的逆运算，所以 d[u] ⊕ d[v] 里“根→lca”那一段自动消掉，"
                                 "剩下正是 u→v 的路径异或值。"),
        ("for (int i = 30; i >= 0; --i)", "位宽。w &lt; 2<sup>31</sup>，最高位是第 30 位；"
                                          "写成从 29 起循环会把 2<sup>30</sup> 那一档算漏。"),
        ("if (ch[u][b ^ 1]) { res |= 1 << i; ... }", "★ 贪心核心：反向位存在就选它。"
                                                    "第 k 位的一个 1 抵得过后面所有位之和。"),
        ("const int MAXT = 3200005;", "节点上限 31n+1 ≈ 3.1×10<sup>6</sup>。按点数 n 开数组必 RE。"),
        ("queue&lt;int&gt; q; ... vis[v] = true;", "链状树深 10<sup>5</sup>，递归 DFS 会爆栈；"
                                                  "BFS 里顺手算 d 并插入，一个循环干完两件事。"),
        ("for (int i = 1; i <= n; ++i) ans = max(ans, query(d[i]));", "每个 d 查一次。"
                                                                     "n = 1 时循环仍执行，答案是 0，正确。"),
    ],
    pitfalls=["Trie 数组按点数 n 开：节点数是 31n+1（每个节点 2 个儿子），10<sup>5</sup> 时直接越界 RE。",
              "位宽取错：w &lt; 2<sup>31</sup> 意味着第 30 位也要建，从 29 或从 20 起循环都会答案偏小。",
              "忘了每条无向边要建两条：只 addEdge(u, v, w) 时树是断的，一半的点 d 值永远是 0。",
              "n = 1 时特判成“无解”或直接输出 −1：此时答案是 0（自己到自己），不该特殊处理掉。"],
    sample="输入：\n4\n1 2 3\n2 3 4\n2 4 6\n输出：\n7",
)

CH = CH(
    "于是他错误的点名开始了", "P2580", "普及/提高-", "https://www.luogu.com.cn/problem/P2580",
    [P("化学竞赛组有 n 名学生，教练手里有名单。教练会依次报出 m 个名字，你要对每个名字给出判断："),
     P("若这个名字在名单里且是<b>第一次</b>被点到，输出 <code>OK</code>；"
       "若在名单里但<b>之前已经被点过</b>，输出 <code>REPEAT</code>；若<b>不在</b>名单里，输出 <code>WRONG</code>。"),
     P("输入：第一行一个整数 n；接下来 n 行每行一个名字（互不相同，只含小写字母，长度 ≤ 50）；"
       "第 n+2 行一个整数 m；接下来 m 行每行一个教练报的名字（只含小写字母，长度 ≤ 50）。"
       "数据范围 n ≤ 10<sup>4</sup>，m ≤ 10<sup>5</sup>。"),
     P("输出：对教练报的每个名字输出一行，为 <code>OK</code>、<code>REPEAT</code> 或 <code>WRONG</code>。")],
    hint=["名字总数 10<sup>4</sup>、长度 ≤ 50，总字符数不超过 5×10<sup>5</sup>。这个数字提示你：可以按字符建结构，不必按名字建。",
          "查询要区分三件事：这条路径存在吗？路径的终点真的有名字结束吗？这个名字之前被点过吗？三件事需要三种不同的信息。",
          "“前缀”和“单词”要分开：名单里只有 ab，教练报 abc，这条路径走不通；名单里只有 abc，教练报 ab，路径走得通但 ab 不结束。"],
    idea=["把名单建成 Trie：每个名字从根出发逐字符走，没有边就新建节点。走完整个名字时，把该节点的“结束计数”加一。",
          "查询一个名字也是逐字符走：中途某条边不存在，说明名单里没有以它为前缀的名字，直接 WRONG。",
          "走完整条路径后，还要看终点节点的结束计数是否为 0。为 0 说明它只是某个更长名字的前缀，自己不是名单里的名字——也是 WRONG。",
          "为了区分 OK 和 REPEAT，再给每个节点一个 vis 标记：第一次走到这里输出 OK 并置 true，之后再走到就输出 REPEAT。",
          "为什么用 Trie 而不是 set：set 查一次是 O(len·log n) 次字符串比较，Trie 是 O(len) 次下标访问，而且 m 到 10<sup>5</sup>，差距会放大。",
          "复杂度：插入 O(总字符数) ≤ 5×10<sup>5</sup>，查询 O(m×50) ≤ 5×10<sup>6</sup>，空间 O(总字符数)。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;               // 节点上限 = n × 50
int ch[MAXN][26], ended[MAXN], tot = 0;
bool vis[MAXN];                        // 这个节点被点过名没有

void insert(const string& s) {
    int u = 0;
    for (char c : s) {
        int x = c - 'a';
        if (!ch[u][x]) ch[u][x] = ++tot;   // 前缀只有一份
        u = ch[u][x];
    }
    ++ended[u];                        // 这个名字真的在名单里
}

int node(const string& s) {            // 返回终点编号；-1 表示路径不存在
    int u = 0;
    for (char c : s) {
        int x = c - 'a';
        if (!ch[u][x]) return -1;
        u = ch[u][x];
    }
    return u;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    string s;
    for (int i = 0; i < n; ++i) { cin >> s; insert(s); }

    int m;
    cin >> m;
    for (int i = 0; i < m; ++i) {
        cin >> s;
        int u = node(s);
        // 路走不通，或者走通了但这里没有名字结束：都不是名单里的名字
        if (u == -1 || ended[u] == 0) { cout << "WRONG\n"; continue; }
        if (vis[u]) { cout << "REPEAT\n"; continue; }
        vis[u] = true;
        cout << "OK\n";
    }
    return 0;
}''',
    explain=[
        ("const int MAXN = 500005;", "n ≤ 10<sup>4</sup>、每个名字长 ≤ 50，总字符数 ≤ 5×10<sup>5</sup>，"
                                     "节点数不会超过总长 + 1。按“名字个数”开数组是这题最常见的 RE。"),
        ("if (!ch[u][x]) ch[u][x] = ++tot;", "共享前缀。名字 abc 与 abd 只多花一个节点，不是三个。"),
        ("++ended[u];", "★ 结束标记。没有它，“abc 在名单里，报 ab”会被判 OK，而正确答案是 WRONG。"),
        ("if (!ch[u][x]) return -1;", "边走边判。路径断了就没有必要走下去，也顺便区分了“不存在”和“存在但不是名字”。"),
        ("if (u == -1 || ended[u] == 0)", "两个条件缺一不可。u == -1 是路径断了；ended[u] == 0 是路径存在但只是别人的前缀。"),
        ("if (vis[u])", "★ 用节点编号当访问标记，而不是再存一份字符串。同一个名字必然落在同一个节点上，"
                        "所以节点编号就是名字的唯一 ID。"),
        ("vis[u] = true;", "只在这一步置真：确保“第一次报”输出 OK，“第二次及以后”输出 REPEAT。"),
    ],
    pitfalls=["把 MAXN 按名字个数开成 10<sup>4</sup>：节点数是总字符数，直接 RE。",
              "忘了判 <code>ended[u] == 0</code>：名单里只有 abc 时报 ab，会错判成 OK。",
              "用 <code>map&lt;string,int&gt;</code> 记是否点过名：能过，但多了一次哈希，且意图不如“节点编号当 ID”清晰；"
              "n、m 更大时会被卡。",
              "用 <code>ended[u]--</code> 表示“点过”：同一个名字第二次来时 ended[u] 已变成 0，"
              "会被判成 WRONG 而不是 REPEAT。",
              "多测不清空：本题只有一组，但换到多测题时必须把 tot、ch、ended、vis 一起清。"],
    sample="输入：\n5\na\nb\nc\nad\nacd\n3\na\na\ne\n输出：\nOK\nREPEAT\nWRONG",
)

LESSONS = [LESSON(
    31, "字符串哈希与 Trie",
    "把字符串压成整数、把前缀压成路径：多项式哈希与 ull 自然溢出解决整串比较，前缀哈希 + 幂表解决子串比较，"
    "Trie 解决前缀计数，01-Trie 解决最大异或。附带一套防冲突的规矩：基数大于字符集、模数用双哈希、溢出必须无符号。",
    65, ["哈希", "Trie", "冲突"], "提高-",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》0x14 哈希与 0x31 字典树",
          "《算法竞赛入门笔记》字符串章节：哈希与 Trie",
          "《算法竞赛试炼场：洛谷300题精析》P3370、P2580 两题的精析",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》中“把比较换成指纹”的思路",
          "洛谷 P3370 题目的“拓展阅读”：Hash Killer I~Extra 系列"],
)]
