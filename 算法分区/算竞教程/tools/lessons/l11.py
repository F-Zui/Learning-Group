# -*- coding: utf-8 -*-
"""第 11 节 · 高精度运算与压位优化"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 0. 本节概述
SEC.append(P("C++ 内置的 64 位有符号整数 <code>long long</code> 最多表示 19 位十进制数，<code>__int128</code> 也只能撑到 38 位左右。当题目要求计算 500 位整数的和、2000 位整数的积或 50! 的阶乘之和时，必须用数组模拟小学竖式实现<b>高精度运算</b>。"))
SEC.append(P("本节按三个主题依次展开：先用<b>低位在前 + 压位优化</b>搭起大整数骨架并落地高精度加法（P1601），再掌握 10<sup>4</sup> 压位卷积的高精乘高精（P1303），最后完成从高位向低位逐位试商的高精除低精（P1480）。"))
SEC.append(Q("高精度 = 低位在前的数组表示 + 竖式模拟 + 统一处理进位与前导零；选对压位进制 B，能把常数砍掉一个数量级，同时避开中间乘法溢出。"))

# ==========================================================================
# 主题 1：压位大整数表示与高精度加法
# ==========================================================================
SEC.append(INTRO(
    "压位大整数表示：低位在前的数组骨架",
    what=[P("用 <code>vector&lt;int&gt;</code> 逆序存储大整数：下标 0 放最低位段，<code>a.back()</code> 放最高位段。每格存 <i>w</i> 位十进制（即进制 B = 10<sup>w</sup>）称为<b>压位</b>；整数 0 统一表示为长度 1 的 <code>{0}</code>。")],
    can=[L([
        "O(L / w) 完成读入、输出、高精加、高精减、高精乘低精与高精除低精；",
        "O((L / w)<sup>2</sup>) 完成高精乘高精（相比单进制把乘法次数压缩 w<sup>2</sup> 倍）；",
        "最高位产生进位时直接 <code>push_back</code>，摊还 O(1)，且两数天然从下标 0 对齐。",
    ])],
    frame=[
        C(r'''const int BASE = 1000000000;   // 10^9 压位（用于加减与高精乘低精）
const int WIDTH = 9;

vector<int> parse(const string& s) {
    vector<int> a;
    for (int i = (int)s.size(); i > 0; i -= WIDTH) {
        int l = max(0, i - WIDTH);
        a.push_back(stoi(s.substr(l, i - l)));
    }
    while (a.size() > 1 && a.back() == 0) a.pop_back();
    return a;
}

void print_big(const vector<int>& a) {
    cout << a.back();
    for (int i = (int)a.size() - 2; i >= 0; --i)
        cout << setw(WIDTH) << setfill('0') << a[i];
    cout << '\n';
}''', "压位读入与补零输出骨架"),
        T(["运算类型", "临时峰值估算", "安全压位进制 B（long long 中间量）", "长度压缩倍数"], [
            ["高精加 / 高精减", "2B &lt; 2.1×10^9", "B = 10^9（每格 9 位，存 int）", "约 9 倍"],
            ["高精乘低精（低精 ≤ 10^9）", "B × 10^9 + B", "B = 10^9（用 long long 算乘加）", "约 9 倍"],
            ["高精乘高精（统一进位）", "L_块 × B^2", "B = 10^4（每格 4 位，单积 ≤ 10^8）", "乘法次数降 16 倍"],
            ["高精乘高精（使用 __int128）", "L_块 × B^2 ≤ 10^23", "B = 10^9（卷积存 __int128）", "乘法次数降 81 倍"],
            ["高精除低精（除数 ≤ 10^9）", "b × B + B", "用 B = 10（逐位）或 B = 10^4 防溢出", "安全优先"],
        ]),
        DIAG("array", cap="大整数 123456789012345678901 在 B = 10^9 压位下的低位在前存储",
             cells=["234567890", "345678901", "123"],
             idx=True, hl=[0, 2],
             marks={0: "最低 9 位 (×10^0)", 1: "中间 9 位 (×10^9)", 2: "最高位 (×10^18)"},
             note="a[0] 存最低段，a.back() 存最高段；最高段不补前导零，其余各段输出时必须补齐 9 位。"),
    ],
    cover="覆盖：低位在前存储 / 压位读入输出 / 进制选型表",
    think=[
        ("压位输出时，为什么最高位用普通输出，其余低位必须写成 setw(WIDTH) + setfill('0')？",
         "结论：低位段缺少前导零会导致数值少一位或多位数位错位，直接 WA。理由：例如 B = 10^9 时，数字 1000000005 拆成 a[1]=1、a[0]=5；若直接依次输出 1 和 5 会变成 15，正确输出必须在 a[0] 前补 8 个零变成 000000005。常见错路：只对非零段补零，或忘了给最高位以外的所有段统一补零。"),
    ],
))

SEC.append(DERIVE(
    "为什么要「低位在前」与「压位」，进制 B 的上限怎么算？",
    [P("正序字符串做竖式时，最高位进位要在头部插字符（整体右移 O(L)）；而 2000 位 × 2000 位单进制乘法要做 4 × 10<sup>6</sup> 次乘加。如何确定存储方向、前导零规范与进制 B 的安全上限？")],
    [("低位在前与去前导零规范",
      [P("从字符串末尾每次截 <i>w</i> 位 <code>push_back</code>，使 <code>a[i]</code> 固定对应权值 B<sup>i</sup>，最高位进位只需摊还 O(1) 追加。所有运算末尾统一执行："),
       C("while (c.size() > 1 && c.back() == 0) c.pop_back();", "保留唯一零的清理条件")],
      [P("验证：字符串 <code>\"123456789012\"</code>（12 位）在 B = 10<sup>9</sup> 下切成 <code>a[0] = 456789012</code>、<code>a[1] = 123</code>。条件写成 <code>c.size() &gt; 1</code> 而非 <code>!c.empty()</code>，保证 <code>1000 - 1000</code> 或 <code>123 × 0</code> 保留 <code>{0}</code>，不会因访问空数组 RE。")]),
     ("核算不同运算的压位峰值，防止中间量溢出",
      [P("压位宽度 <i>w</i> 的硬约束是<b>运算峰值不能超过中间整型上限</b>：加减峰值 2B，用 B = 10<sup>9</sup> 放进 <code>long long</code> 绰绰有余；但高精乘高精延迟进位时，单格累加和可达 (L/w) · B<sup>2</sup>，必须压低 B 或升级到 <code>__int128</code>。")],
      [P("验证：高精乘高精若用 B = 10<sup>9</sup> 配 <code>long long</code>，单积 10<sup>18</sup> 累加 10 项就超过 9.22 × 10<sup>18</sup> 溢出；改用 B = 10<sup>4</sup> 后单积 ≤ 10<sup>8</sup>，累加 10<sup>9</sup> 项才溢出，绝对安全。高精除低精同理，<code>rem * B</code> 必须低于 <code>long long</code> 上界。")])],
    [P("大整数统一采用「低位在前 <code>vector</code> + <code>size() &gt; 1</code> 去前导零」；纯加减选 B = 10<sup>9</sup>，<code>long long</code> 卷积乘法选 B = 10<sup>4</sup>（配 <code>__int128</code> 可用 B = 10<sup>9</sup>），高精除低精需先核算 <code>rem * B</code> 上界。")],
    cover="覆盖：低位在前 / 去前导零规范 / 压位溢出边界",
    think=[
        ("高精乘高精用 B = 10^4 时，一次卷积最多能安全支持多少位十进制数相乘而不溢出 long long？",
         "结论：足以支持百万位级别的十进制数而不溢出。理由：B = 10^4 时单次乘积最大为 9999 × 9999 &lt; 10^8，而 long long 上限约 9.22 × 10^18，因此单个卷积槽 c[i+j] 最多可累加约 9 × 10^10 项乘积，对应数长度高达 3.6 × 10^11 位，远远超过 O(L^2) 时间允许的规模。常见错路：把 B 设成 10^5 或 10^9 却继续用 long long 延迟进位，导致累加溢出。"),
    ],
))

SEC.append(WALK(
    "高精度加法（10^9 压位实现）：任意两个非负大整数求和",
    [P('例题 · A+B Problem（高精） · <a href="https://www.luogu.com.cn/problem/P1601" target="_blank" rel="noopener">洛谷 P1601</a> <span class="badge diff">普及-</span> —— 给定两个位数不超过 500 的非负整数 a、b（可能为 0），输出精确和 a + b。'),
     C("输入：\n1001\n9099\n\n输出：\n10100", "样例")],
    [("① 逐段相加与进位传递",
      [P("维护进位 <code>carry</code>，循环条件写为 <code>i &lt; a.size() || i &lt; b.size() || carry</code>，一次涵盖不等长与最高位新进位。"),
       C(r'''vector<int> add(const vector<int>& a, const vector<int>& b) {
    vector<int> c;
    int carry = 0;
    for (size_t i = 0; i < a.size() || i < b.size() || carry; ++i) {
        long long sum = carry;
        if (i < a.size()) sum += a[i];
        if (i < b.size()) sum += b[i];
        c.push_back((int)(sum % BASE));
        carry = (int)(sum / BASE);
    }
    return c;
}''', "高精度加法")],
      [P("把 <code>carry</code> 放进循环条件后，<code>999999999 + 1</code> 会在下一轮自动压入进位 1，省去循环外特判的遗漏风险。")]),
     ("② 完整程序（P1601）",
      [P("拼接压位读入、<code>add</code> 与补零输出 <code>print_big</code>，直接可编译提交。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int BASE = 1000000000;
const int WIDTH = 9;

vector<int> parse(const string& s) {
    vector<int> a;
    for (int i = (int)s.size(); i > 0; i -= WIDTH) {
        int l = max(0, i - WIDTH);
        a.push_back(stoi(s.substr(l, i - l)));
    }
    while (a.size() > 1 && a.back() == 0) a.pop_back();
    return a;
}

vector<int> add(const vector<int>& a, const vector<int>& b) {
    vector<int> c;
    int carry = 0;
    for (size_t i = 0; i < a.size() || i < b.size() || carry; ++i) {
        long long sum = carry;
        if (i < a.size()) sum += a[i];
        if (i < b.size()) sum += b[i];
        c.push_back((int)(sum % BASE));
        carry = (int)(sum / BASE);
    }
    return c;
}

void print_big(const vector<int>& a) {
    cout << a.back();
    for (int i = (int)a.size() - 2; i >= 0; --i) {
        cout << setw(WIDTH) << setfill('0') << a[i];
    }
    cout << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s1, s2;
    if (!(cin >> s1 >> s2)) return 0;
    auto a = parse(s1), b = parse(s2);
    print_big(add(a, b));
    return 0;
}''', "完整代码（P1601）")],
      [P("两数最长 L 位时切块后约 L/9 项，时间与空间均为 O(L)。样例 1001 + 9099 均落入第 0 段，<code>sum = 10100</code>。")])],
    [P("竞赛用法：高精加常作为 DP 计数（斐波那契、阶乘和、方案数）的底层运算，时间 O(L / w)。主要坑点：<code>setw</code> 只对紧邻的下一次输出生效，必须写在循环内部。")],
    cover="覆盖：洛谷 P1601 / 10^9 压位大整数加法",
    tags=["模型：压位大整数", "O(L / 9)", "坑：低位段补零"],
    think=[
        ("如果把 print_big 中的 setw(WIDTH) 提到 for 循环外面只写一次，会发生什么？",
         "结论：只有倒数第二段会补零，更低的段全部丢失前导零导致 WA。理由：C++ iomanip 中 setfill('0') 是持久状态，但 setw(WIDTH) 是一次性操纵符，在输出完第一个整数后宽度就会自动重置为 0。常见错路：误以为 setw 与 setfill 一样只需设置一次。"),
    ],
))

# ==========================================================================
# 主题 2：高精乘高精（10^4 压位卷积 + 统一进位）
# ==========================================================================
SEC.append(INTRO(
    "高精乘高精：多项式卷积与延迟进位模型",
    what=[P("把大整数视作关于 B 的多项式 ∑ a[i]·B<sup>i</sup>，则 <code>a[i] · b[j]</code> 的权值恰好是 B<sup>i+j</sup>，直接累加进 <code>tmp[i + j]</code>，全部乘完后再单趟统一进位。")],
    can=[L([
        "使用 B = 10<sup>4</sup> 把 2000 位乘法压到 500×500 = 2.5×10<sup>5</sup> 次乘加，内层最热循环零取模；",
        "使用 B = 10<sup>9</sup> 配 <code>__int128</code> 可进一步把乘法次数压到 1/81。",
    ])],
    frame=[
        C(r'''vector<long long> tmp(a.size() + b.size(), 0);
for (size_t i = 0; i < a.size(); ++i)
    for (size_t j = 0; j < b.size(); ++j)
        tmp[i + j] += 1LL * a[i] * b[j];   // 延迟进位，全算完再单趟处理''', "卷积乘法最小骨架"),
        DIAG("compare", cap="单进制（BASE = 10）vs 压位优化（BASE = 10^4 / 10^9）",
             left=("单进制 BASE = 10", [
                 "数组长度 = 十进制位数 L，代码直观不易漏补零",
                 "加减、除低精 O(L) 在 L ≤ 10^5 时完全够用",
                 "高精乘高精要做 L^2 次乘加，L = 5000 时需 2.5×10^7 次",
                 "适合考场快速写单次运算或 L 较小的题目",
             ]),
             right=("压位优化 BASE = 10^4 / 10^9", [
                 "数组长度缩小 w 倍（4 倍或 9 倍），缓存命中率显著提升",
                 "高精乘高精循环次数缩小 w^2 倍（16 倍或 81 倍）",
                 "严防中间乘积溢出（long long 用 10^4，__int128 用 10^9）",
                 "除最高段外，输出必须每段补齐宽度 w 的前导零",
             ])),
    ],
    cover="覆盖：卷积乘法 / 延迟进位 / 单进制 vs 压位对比",
))

SEC.append(WALK(
    "用法 · 高精乘高精（10^4 压位卷积 + 统一进位）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1303" target="_blank" rel="noopener">洛谷 P1303 A*B Problem</a> <span class="badge diff">普及-</span> —— 计算两个长度不超过 2000 位的非负整数乘积，采用 B = 10<sup>4</sup> 压位卷积，复杂度 O((L/4)<sup>2</sup>)。'),
     C("输入：\n123456789\n987654321\n\n输出：\n121932631112635269", "样例")],
    [("① 卷积累加：tmp[i + j] += 1LL * a[i] * b[j]",
      [P("先把全部同权乘积累加进 <code>vector&lt;long long&gt; tmp</code>，内层不做取模和除法。"),
       C(r'''vector<long long> tmp(a.size() + b.size(), 0);
for (size_t i = 0; i < a.size(); ++i) {
    for (size_t j = 0; j < b.size(); ++j) {
        tmp[i + j] += 1LL * a[i] * b[j];
    }
}''', "卷积累加"),
       DIAG("flow", cap="高精乘高精：压位卷积与统一进位流程", items=[
           "两串按 4 位切块（BASE = 10000）得数组 a、b",
           {"c": "tmp[i + j] += 1LL * a[i] * b[j];", "t": "双重循环累加所有同权乘积，暂不进位"},
           {"c": "carry += tmp[k]; c[k] = carry % BASE; carry /= BASE;", "t": "单趟从低到高统一处理进位"},
           {"q": "c.size() > 1 且 c.back() == 0？", "yes": "弹出高位多余的 0（处理乘数为 0 或未产生最高位进位）", "no": "保留当前长度，最高位原样输出，低位补齐 4 位"},
       ])],
      [P("取模和除法比整数乘加慢数倍，把进位延迟到外层一趟 O(n+m) 处理，实测提速明显。")]),
     ("② 统一进位与去前导零",
      [P("单趟扫描传递全部进位，再用 <code>while (c.size() &gt; 1 &amp;&amp; c.back() == 0)</code> 清理高位零。"),
       C(r'''vector<int> c(tmp.size(), 0);
long long carry = 0;
for (size_t k = 0; k < tmp.size(); ++k) {
    carry += tmp[k];
    c[k] = (int)(carry % BASE);
    carry /= BASE;
}
while (carry > 0) {
    c.push_back((int)(carry % BASE));
    carry /= BASE;
}
while (c.size() > 1 && c.back() == 0) c.pop_back();''', "统一进位与清理")],
      [P("当其中一个乘数是 0 时，<code>tmp</code> 全为 0 且长度大于 1，不去前导零会输出一长串 00000000。")]),
     ("③ 完整程序（P1303）",
      [P("组合 B = 10<sup>4</sup> 压位读入、卷积乘法与补零输出，完整可编译提交。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

const int BASE = 10000;
const int WIDTH = 4;

vector<int> parse(const string& s) {
    vector<int> a;
    for (int i = (int)s.size(); i > 0; i -= WIDTH) {
        int l = max(0, i - WIDTH);
        a.push_back(stoi(s.substr(l, i - l)));
    }
    while (a.size() > 1 && a.back() == 0) a.pop_back();
    return a;
}

vector<int> mul(const vector<int>& a, const vector<int>& b) {
    vector<long long> tmp(a.size() + b.size(), 0);
    for (size_t i = 0; i < a.size(); ++i) {
        for (size_t j = 0; j < b.size(); ++j) {
            tmp[i + j] += 1LL * a[i] * b[j];
        }
    }
    vector<int> c(tmp.size(), 0);
    long long carry = 0;
    for (size_t k = 0; k < tmp.size(); ++k) {
        carry += tmp[k];
        c[k] = (int)(carry % BASE);
        carry /= BASE;
    }
    while (carry > 0) {
        c.push_back((int)(carry % BASE));
        carry /= BASE;
    }
    while (c.size() > 1 && c.back() == 0) c.pop_back();
    return c;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s1, s2;
    if (!(cin >> s1 >> s2)) return 0;
    auto c = mul(parse(s1), parse(s2));
    cout << c.back();
    for (int i = (int)c.size() - 2; i >= 0; --i) {
        cout << setw(WIDTH) << setfill('0') << c[i];
    }
    cout << '\n';
    return 0;
}''', "完整代码（P1303）")],
      [P("时间 O((L<sub>1</sub>/4)(L<sub>2</sub>/4))，空间 O(L<sub>1</sub>+L<sub>2</sub>)。样例拆块卷积后精确得 121932631112635269。")])],
    [P("竞赛用法：位数 ≤ 2×10<sup>4</sup> 时首选 B = 10<sup>4</sup>（或 B = 10<sup>9</sup> 配 <code>__int128</code>）；位数达 10<sup>5</sup> 以上需切换 FFT/NTT。坑点：<code>tmp</code> 必须开 <code>long long</code>，且乘数为 0 必须去前导零。")],
    cover="覆盖：高精乘高精 / 10^4 压位卷积 / 洛谷 P1303",
    tags=["模型：多项式卷积", "O((L/4)^2)", "坑：延迟进位溢出"],
    think=[
        ("如果把两个 2000 位数改成长度 200000 位，压位还能过吗？应该换什么算法？",
         "结论：压位 O((L/w)^2) 一定会 TLE，必须改用 FFT 或 NTT。理由：即便用 B = 10^9 配 __int128 把长度压到 2.2 × 10^4 块，平方次乘加仍高达 5 × 10^8 次且每次是 128 位运算，轻松超时；而 FFT/NTT 把多项式卷积降到 O(L log L)。常见错路：盲目加大压位宽度试图硬扛 10^5 位乘法。"),
    ],
))

# ==========================================================================
# 主题 3：高精除低精（从高位到低位逐位试商）
# ==========================================================================
SEC.append(INTRO(
    "高精除低精：高位向低位逐位试商模型",
    what=[P("除法与加减乘方向相反：必须从最高位向最低位依次把上一步余数左移并拼入当前位（<code>rem = rem * 10 + d</code>），用 <code>rem / b</code> 得当前位商、<code>rem % b</code> 得新余数。")],
    can=[L([
        "O(L) 一次扫描同时算出向下取整的商与最终余数 <code>rem</code>；",
        "直接支撑大整数取模与大整数进制转换（不断除以目标进制取余）。",
    ])],
    frame=[
        C(r'''long long rem = 0;
string q;
for (char ch : s) {
    rem = rem * 10 + (ch - '0');     // b <= 10^9 时峰值 < 10^10，long long 绝对安全
    q.push_back(char('0' + rem / b));
    rem %= b;
}''', "逐位试商最小骨架"),
    ],
    cover="覆盖：高精除低精 / 高位试商 / 余数传递",
))

SEC.append(WALK(
    "用法 · 高精除低精（从高位到低位逐位试商）",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1480" target="_blank" rel="noopener">洛谷 P1480 A/B Problem</a> <span class="badge diff">普及-</span> —— 给定非负大整数 a（≤ 5000 位）与正整数 b（1 ≤ b ≤ 10<sup>9</sup>），求向下取整的商 a / b。'),
     C("输入：\n12345678901234567890\n1000000000\n\n输出：\n12345678901", "样例")],
    [("① 逐十进制位试商 + 去除商的前导零",
      [P("单进制（BASE = 10）扫描字符串直接试商；最后找到商中第一个非 <code>'0'</code> 位置截取，若全为 <code>'0'</code> 则输出 <code>\"0\"</code>。"),
       C(r'''long long rem = 0;
string q;
for (char ch : a) {
    rem = rem * 10 + (ch - '0');
    q.push_back(char('0' + rem / b));
    rem %= b;
}
size_t pos = q.find_first_not_of('0');
if (pos == string::npos) cout << "0\n";
else cout << q.substr(pos) << '\n';''', "试商与去前导零")],
      [P("当 b ≤ 10<sup>9</sup> 时若强压 BASE = 10<sup>9</sup>，<code>rem * BASE</code> 可达 10<sup>18</sup> 紧贴溢出边界；而单进制 <code>rem * 10 + 9 &lt; 10<sup>10</sup></code> 绝对安全且 5000 位仅需不到 1ms。特判 <code>pos == string::npos</code> 避免 <code>a &lt; b</code> 时输出空行。")]),
     ("② 完整程序（P1480）",
      [P("将试商与去前导零整合为完整可编译程序（顺带可得余数 <code>rem</code>）。"),
       C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string a;
    long long b;
    if (!(cin >> a >> b)) return 0;
    long long rem = 0;
    string q;
    q.reserve(a.size());
    for (char ch : a) {
        rem = rem * 10 + (ch - '0');
        q.push_back(char('0' + rem / b));
        rem %= b;
    }
    size_t pos = q.find_first_not_of('0');
    if (pos == string::npos) cout << "0\n";
    else cout << q.substr(pos) << '\n';
    return 0;
}''', "完整代码（P1480）")],
      [P("时间 O(L)，空间 O(L)。样例前 9 位商为 0，第 10 位起得 12345678901，去前导零后输出精确结果。")])],
    [P("竞赛用法：高精除低精常与高精度取模、大整数进制转换绑定出现，时间 O(L)。坑点：<code>rem</code> 与 <code>b</code> 必须开 <code>long long</code>，开 <code>int</code> 会在 <code>b = 10<sup>9</sup></code> 时直接溢出。")],
    cover="覆盖：高精除低精 / 逐位试商 / 洛谷 P1480",
    tags=["模型：逐位试商", "O(L)", "坑：rem 必须 long long"],
    think=[
        ("如果在高精除低精里把 rem 错开成 int，最小在什么规模下会出错？",
         "结论：只要除数 b 超过 2.14 × 10^8，哪怕被除数只有 10 位就会立刻溢出 WA。理由：试商过程中 rem 最大可达 b - 1，下一步计算 rem * 10 + d 最高达到 10b - 1；当 b = 3 × 10^8 时 10b = 3 × 10^9 已超过 32 位 int 上限 2.147 × 10^9，符号位翻转产生负商。常见错路：见题目写 b ≤ 10^9 在 int 范围内，便把 rem 也声明成 int。"),
    ],
))

# ==========================================================================
# 收尾：易错 / 复现 / 数学 / 自测 / 挑战
# ==========================================================================
SEC.append(WARN("高精度最容易犯的 4 个错", [
    "<b>错 1（压位输出漏补前导零）：</b>把 <code>setw(WIDTH) &lt;&lt; setfill('0')</code> 写在循环外，或者忘记对中间值为 0 的段补零，把 <code>1000000001</code> 错打成 <code>11</code>。",
    "<b>错 2（乘法压位过大导致溢出）：</b>在 B = 10<sup>9</sup> 下用 <code>long long</code> 累加 <code>a[i] * b[j]</code>，超过 9 项就溢出；正确做法是 <code>long long</code> 卷积配 B = 10<sup>4</sup>，或用 <code>__int128</code> 配 B = 10<sup>9</sup>。",
    "<b>错 3（去前导零把 0 删光）：</b>写成 <code>while (!c.empty() &amp;&amp; c.back() == 0)</code>，遇到 <code>0 + 0</code> 或 <code>123 × 0</code> 时数组被删空，访问 <code>c.back()</code> 直接 RE。",
    "<b>错 4（高精减未先判大小关系）：</b>直接用小数减大数导致最高位持续借位出负数；减法必须先比较两数大小，若 <code>a &lt; b</code> 则交换计算 <code>b - a</code> 并输出负号。",
]))

SEC.append(REPRO(
    "关闭本页，在 15 分钟内独立默写一套封装成 <code>struct BigInt</code> 的 B = 10<sup>4</sup> 模板（含读入、输出、加、减、乘、除低精），并用 Python 大整数生成 1000 组随机数据对拍。",
    "专门构造 5 类极端边界数据测试你的模板：<code>0 + 0</code>、<code>0 × 999999999</code>、<code>1000000000 - 999999999</code>、<code>99999999 + 1</code>、<code>5 / 1000000000</code>。",
))

M = MATH("压位进制的时空收益与乘法复杂度上界", [
    P("设十进制位数为 L，压位宽度为 w（即 B = 10<sup>w</sup>），则数组长度从 L 缩减为 m = ⌈L / w⌉。加法、减法、高精乘低精、高精除低精的时间与空间均缩小为原来的 1/w；高精乘高精的双重卷积次数从 L<sup>2</sup> 降至 m<sup>2</sup> ≈ L<sup>2</sup> / w<sup>2</sup>。"),
    P("当 w = 4（B = 10<sup>4</sup>）时，乘法常数直接降低 16 倍，同时单格卷积和满足 ∑ a[i]b[j] &lt; m · B<sup>2</sup> = (L/4) · 10<sup>8</sup>。当 L = 10<sup>5</sup> 时该和仍低于 2.5 × 10<sup>12</sup>，远小于 <code>long long</code> 上限 9.22 × 10<sup>18</sup>。若使用 GCC 的 <code>__int128</code> 并取 w = 9（B = 10<sup>9</sup>），乘法常数可降低 81 倍，L = 2 × 10<sup>4</sup> 的平方级乘法仅需约 5 × 10<sup>6</sup> 次循环，能在 0.05 秒内通过。"),
])

CHECK = [
    "能解释低位在前存储如何让进位追加做到摊还 O(1)，并正确写出压位读入与补零输出。",
    "能独立估算高精加、高精乘高精、高精除低精各自的中间变量峰值，避免 int/long long 溢出。",
    "能徒手默写高精加、高精减（含比大小与负号）、高精乘（卷积统一进位）和高精除低精，且全部通过全零与进位边界测试。",
]

CH1 = CH(
    "[NOIP 1998 普及组] 阶乘之和", "P1009", "普及-", "https://www.luogu.com.cn/problem/P1009",
    [P("给定正整数 n（1 ≤ n ≤ 50），计算高精度阶乘之和 S = 1! + 2! + 3! + … + n!，输出精确结果。")],
    sample="输入：\n3\n\n输出：\n9",
    hint=[
        "50! 约有 65 位十进制数，早已超出 long long 与 __int128，但乘数 k ≤ 50 很小，只需「高精乘低精 + 高精加」。",
        "递推维护 cur = k!（由 (k-1)! × k 得到），再把 cur 累加到总和 ans 中，避免每次从头重算阶乘。",
    ],
    idea=[
        "使用 B = 10^9 压位表示大整数：cur 初始为 {1} 表示 0!，ans 初始为 {0}。",
        "循环 k 从 1 到 n：先执行高精乘低精 cur = cur × k（用 long long 存乘积加进位），再执行高精加 ans = ans + cur。",
        "时间复杂度：50! 仅约 8 个 10^9 段，总计算量不到 500 次运算，瞬间完成。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int BASE = 1000000000;
const int WIDTH = 9;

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

void add_to(vector<int>& ans, const vector<int>& cur) {
    int carry = 0;
    for (size_t i = 0; i < ans.size() || i < cur.size() || carry; ++i) {
        if (i == ans.size()) ans.push_back(0);
        long long sum = (long long)ans[i] + carry + (i < cur.size() ? cur[i] : 0);
        ans[i] = (int)(sum % BASE);
        carry = (int)(sum / BASE);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<int> cur = {1}, ans = {0};
    for (int k = 1; k <= n; ++k) {
        mul_int(cur, k);
        add_to(ans, cur);
    }
    cout << ans.back();
    for (int i = (int)ans.size() - 2; i >= 0; --i) {
        cout << setw(WIDTH) << setfill('0') << ans[i];
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("carry += 1LL * a[i] * k", "即使 k 扩大到 10^9，1LL 强转也能保证乘积不溢出 int"),
        ("if (i == ans.size()) ans.push_back(0)", "当 cur 位数超过 ans 或发生最高位进位时动态扩容"),
        ("setw(WIDTH) << setfill('0')", "压位输出时低位段不足 9 位必须左侧补零"),
    ],
    pitfalls=[
        "把 1! + 2! + … + n! 误认为 n ≤ 20 可以用 unsigned long long（题目 n 最大为 50）。",
        "输出压位数组时漏掉非最高段的补零操作。",
    ],
)

CH2 = CH(
    "高精度减法", "P2142", "普及-", "https://www.luogu.com.cn/problem/P2142",
    [P("读入两个非负大整数 a、b（位数均不超过 10086，可能包含 a &lt; b 的情况），计算并输出精确的 a - b。若结果为负，先输出负号 <code>-</code>。")],
    sample="输入：\n2\n1\n\n输出：\n1",
    hint=[
        "减法必须保证「大数减小数」才能让借位一定在最高位前终止；如果 a &lt; b，交换计算 b - a 并在前面补一个负号。",
        "比较两个大整数大小时，先去前导零，再先比数组长度，长度相同再从最高段往最低段逐段比较。",
    ],
    idea=[
        "用 B = 10^9 压位读入 a、b 并去掉各自前导零。",
        "写比较函数 cmp_less(a, b)：若 a &lt; b，记录 neg = true 并交换 a、b。",
        "逐段做减法 diff = a[i] - b[i] - borrow；若 diff &lt; 0 则 diff += BASE 且 borrow = 1，否则 borrow = 0。",
        "最后用 while (c.size() &gt; 1 &amp;&amp; c.back() == 0) 去前导零；若 neg 为真且结果非零则输出 '-'。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int BASE = 1000000000;
const int WIDTH = 9;

vector<int> parse(const string& s) {
    vector<int> a;
    for (int i = (int)s.size(); i > 0; i -= WIDTH) {
        int l = max(0, i - WIDTH);
        a.push_back(stoi(s.substr(l, i - l)));
    }
    while (a.size() > 1 && a.back() == 0) a.pop_back();
    return a;
}

bool cmp_less(const vector<int>& a, const vector<int>& b) {
    if (a.size() != b.size()) return a.size() < b.size();
    for (int i = (int)a.size() - 1; i >= 0; --i) {
        if (a[i] != b[i]) return a[i] < b[i];
    }
    return false;
}

vector<int> sub(const vector<int>& a, const vector<int>& b) {
    vector<int> c(a.size(), 0);
    int borrow = 0;
    for (size_t i = 0; i < a.size(); ++i) {
        long long diff = (long long)a[i] - borrow - (i < b.size() ? b[i] : 0);
        if (diff < 0) {
            diff += BASE;
            borrow = 1;
        } else {
            borrow = 0;
        }
        c[i] = (int)diff;
    }
    while (c.size() > 1 && c.back() == 0) c.pop_back();
    return c;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s1, s2;
    if (!(cin >> s1 >> s2)) return 0;
    auto a = parse(s1), b = parse(s2);
    bool neg = false;
    if (cmp_less(a, b)) {
        neg = true;
        swap(a, b);
    }
    auto c = sub(a, b);
    if (neg && !(c.size() == 1 && c[0] == 0)) cout << '-';
    cout << c.back();
    for (int i = (int)c.size() - 2; i >= 0; --i) {
        cout << setw(WIDTH) << setfill('0') << c[i];
    }
    cout << '\n';
    return 0;
}''',
    explain=[
        ("if (a.size() != b.size()) return a.size() < b.size()", "去掉前导零后，段数多的数一定更大，避免直接按字典序比较字符串把 \"9\" 判成大于 \"10\""),
        ("if (diff < 0) { diff += BASE; borrow = 1; }", "当前段不够减时向高一段借 1（等价于本段加上 BASE）"),
        ("while (c.size() > 1 && c.back() == 0) c.pop_back()", "例如 1000000000 - 999999999 会留下高位 0，必须弹出，但结果为 0 时保留唯一一个 0"),
    ],
    pitfalls=[
        "直接用 string 的 operator< 比较大整数大小，没有先比长度导致 \"2\" > \"10\" 的错误。",
        "a == b 时若判断条件写成 a <= b 且输出负号，会误输出 \"-0\"。",
    ],
)

LESSONS = [LESSON(
    11, "高精度运算与压位优化",
    "掌握低位在前的大整数表示、10^4/10^9 压位优化与加减乘除四则模板，彻底解决内置整型溢出问题。",
    65, ["高精度", "大整数", "压位"], "普及-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 高精度计算", "《深入浅出程序设计竞赛（基础篇）》高精度章节"],
)]
