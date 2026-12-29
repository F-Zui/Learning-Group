# -*- coding: utf-8 -*-
"""第 30 节 · 字符串进阶：数字、进制与格式"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

SEC.append(P("上一节把字符串当<b>字符数组</b>用，这一节把字符串当成<b>数字的另一种写法</b>——同一个值 255，10 进制写作 <code>255</code>，2 进制写作 <code>11111111</code>，16 进制写作 <code>FF</code>。"
             "本节按三个主题展开：先掌握 <code>to_string</code> / <code>stoi</code> / <code>reverse</code> / <code>find</code> / <code>substr</code> / <code>sprintf</code> 工具箱，再落地任意进制互转，最后守住 19 位红线做纯字符串处理。"))

SEC.append(Q("判断标准只有一条：这个数能保证不超过 19 位吗？能，就用 long long 中转；"
             "不能，就全程 string，一个字符都别进数字类型。"))

# ================================================================ 主题一：字符串工具箱
SEC.append(INTRO(
    "字符串与数字工具箱：转换、翻转、切段与格式化",
    what=[
        P("把数摊成字符串就能直接按位访问（<code>s[i]</code>）和算位数（<code>s.size()</code>）；反过来把串读成数才能做算术运算。"
          "标准库把最常用的五类动作封装好了：<code>to_string</code>（数→串）、<code>stoi/stoll</code>（串→数）、"
          "<code>reverse</code>（就地翻转）、<code>find/substr</code>（定位与切段）、<code>sprintf</code>（带格式写进字符数组）。"),
    ],
    can=[
        L([
            "<b>数字 → 字符串</b>：<code>to_string(x)</code> O(位数) 转换；需要补前导零或十六进制格式时用 <code>sprintf</code>。",
            "<b>字符串 → 数字</b>：<code>stoi</code> / <code>stoll(s, &amp;pos, base)</code> 支持 2~36 进制并报告停止下标。",
            "<b>翻转与切段</b>：<code>reverse(s.begin(), s.end())</code> 原地 O(n) 翻转；<code>find</code> 定位分隔符（找不到返回 <code>string::npos</code>），<code>substr(pos, len)</code> 切段。",
        ]),
    ],
    frame=[
        T(["函数 / 写法", "核心签名与参数", "关键注意点"], [
            ["to_string", "<code>string to_string(int / ll / double x)</code>", "double 版固定 6 位小数，不能去零；循环 10⁶ 次以上较慢。"],
            ["stoi / stoll", "<code>stoll(s, &amp;pos = nullptr, base = 10)</code>", "base 可取 2~36；超 int(≤9 位) / long long(≤18 位) 抛 <code>out_of_range</code> → <b>RE</b>。"],
            ["reverse", "<code>reverse(s.begin(), s.end())</code>（&lt;algorithm&gt;）", "返回 <b>void</b> 原地修改，不能直接塞进 <code>cout</code>；数组写 <code>reverse(a, a+n)</code>。"],
            ["find", "<code>s.find(target, 起点 = 0)</code>", "返回 <code>size_t</code>；找不到是 <code>string::npos</code>，不能写 <code>&lt; 0</code>，循环接着找必须传 <code>p + 1</code>。"],
            ["substr", "<code>s.substr(pos = 0, len = npos)</code>", "第一参数是<b>起点</b>、第二参数是<b>长度</b>；取 <code>[l, r)</code> 写 <code>s.substr(l, r - l)</code>；<code>pos &gt; size()</code> 抛 RE。"],
            ["sprintf", "<code>sprintf(buf, fmt, ...)</code>（&lt;cstdio&gt;）", "唯一方便造前导零（<code>%03d</code>）和十六进制（<code>%X</code>）的方式；<code>long long</code> 必须写 <code>%lld</code>。"],
        ]),
        C(r'''string s1 = to_string(42);                  // "42"，位数 = s1.size()
size_t pos;
int x = stoi("  -123abc", &pos);            // -123，pos = 6（停在 'a'）
int y = stoi("7f", nullptr, 16);            // 127（16 进制解析）
reverse(s1.begin(), s1.end());              // 原地变成 "24"
string t = "123.456";
size_t p = t.find('.');                     // 3；判断用 p != string::npos
string a = t.substr(0, p), b = t.substr(p + 1);  // "123" 与 "456"
char buf[64];
sprintf(buf, "%03d-%X", 7, 255);            // "007-FF"
string formatted = buf;''', "最小操作框架"),
    ],
    cover="覆盖：to_string / stoi / stoll / reverse / find / substr / sprintf",
    think=[
        ("判断回文串可以写 <code>s == string(s.rbegin(), s.rend())</code>，也可以双指针首尾对比。两者时间、空间差多少？长度 10⁷ 时哪个会 MLE？",
         "时间都是 O(n)，差别在空间：<code>string(s.rbegin(), s.rend())</code> 要额外构造一个长度 n 的新串再比较，双指针只用两个下标。<br>"
         "n = 10⁷ 时新串就是 10MB，加上原串 10MB，再算输入缓冲，内存紧的题（16MB/32MB）会把构造副本的那种写法 MLE 掉，双指针不会。"
         "常见错路是在循环里反复构造副本（每次 O(n)，总 O(n²)），或者先 <code>reverse(s.begin(), s.end())</code> 再比——那虽然也是 O(1) 额外空间，但把原串改坏了，后面还要用就得再翻回来。"),
        ("十六进制在真实世界里至少出现三处：内存地址、颜色 #RRGGBB、哈希。把 <code>\"#FF8800\"</code> 拆成三个 0~255 的整数，"
         "用本节的哪几个函数组合最省事？",
         "最省事是 substr 加 stoi 的 base 参数：先 <code>string t = s.substr(1);</code> 去掉 #，再把 <code>t.substr(0,2)</code>、<code>t.substr(2,2)</code>、<code>t.substr(4,2)</code> 分别喂给 <code>stoi(段, nullptr, 16)</code>，"
         "得到 255、136、0。substr 负责切段，stoi 的第三个参数负责“按十六进制读”，两个函数各干一件事。<br>"
         "常见错路是把 # 一起喂给 stoi——'#' 不是合法数码，stoi 抛 invalid_argument，表现为 RE；或者把整个 FF8800 一次 stoi 成 16746496，忘了颜色本来就是三个字节拼起来的。"),
    ],
))

SEC.append(DERIVE(
    "工具链的三条边界：异常 RE、无符号 npos 与前导零格式",
    [P("工具箱函数都很短，但在评测机上最容易出事故的不是逻辑，而是三个“静默踩雷”的边界："
       "<code>stoll</code> 越界、<code>find/substr</code> 衔接、以及 <code>to_string</code> 做不到的补零格式。")],
    [
        ("转换的硬边界：位数超限抛异常就是 RE",
         [P("<code>int</code> 稳妥存 9 位，<code>long long</code> 上限 9223372036854775807（19 位）。"
            "一旦超过类型上限，<code>stoi/stoll</code> 直接抛 <code>std::out_of_range</code> 终止进程——评测机显示 <b>RE</b>，连输出都没有。"),
          P("另外 <code>to_string(1.0)</code> 固定产出 <code>\"1.000000\"</code>，且两个结果只能用 <code>+</code> 拼接，不能相减。")],
         [P("结论：≤ 9 位用 <code>stoi</code>，10~18 位用 <code>stoll</code>，19 位对照上限，≥ 20 位绝不转数字；怕抛异常就手写秦九韶循环 <code>x = x * 10 + (c - '0')</code>。")]),
        ("切段的双陷阱：npos 判法与续找 +1",
         [P("<code>find</code> 返回无符号 <code>size_t</code>，找不到时返回 <code>string::npos</code>（2⁶⁴−1）。"
            "写成 <code>s.find(c) &lt; 0</code> 条件永远为假；把未检查的 <code>npos + 1</code> 传给 <code>substr</code> 则因 <code>pos &gt; size()</code> 抛异常 RE。"),
          P("循环统计子串出现次数时，下一次查找必须从 <code>p + 1</code> 开始，漏掉 <code>+ 1</code> 会反复命中同一位置导致死循环 TLE。")],
         [P("验证：<code>s.substr(s.size())</code> 合法且返回空串，但只要 <code>pos &gt; s.size()</code> 就立刻崩；因此调用 <code>substr</code> 前必须先确认 <code>p != string::npos</code>。")]),
        ("格式化的唯一捷径：sprintf 与缓冲区余量",
         [P("需要输出 <code>007</code> 或大写 <code>FF</code> 时，<code>to_string</code> 办不到，<code>sprintf</code> 把宽度、补零、进制一次性写进格式串（<code>%03d</code>、<code>%X</code>、<code>%lld</code>）。"
            "代价是 <code>char buf[]</code> 不检查越界，必须按“最长可能输出 + 16 字节余量”开大。")],
         [P("注意：用 <code>%d</code> 打印 <code>long long</code> 是未定义行为，往往只在部分大测试点输出乱码。")]),
    ],
    [P("<b>三条铁律：超 19 位不进 stoll、find 必判 != string::npos 且续找 +1、补零与进制格式用 sprintf 配足够大的 buf</b>。")],
    cover="覆盖：越界 RE / npos 与 substr / sprintf 格式化",
    think=[
        ("给定 10⁵ 个长度不超过 20 的数字串，要求按数值排序。直接用 sort 比字符串为什么错？"
         "先比长度、再比字典序为什么对？有前导零时这个方案会怎样？",
         "直接 sort 比字符串比的是<b>字典序</b>：<code>“9” &gt; “10”</code>（'9' = 57 &gt; '1' = 49），位数不同时结果和数值完全对不上。"
         "先比长度、长度相同再比字典序，对无前导零的数是对的：位数多的一定大，位数相同则字典序等价于逐位数值比较。<br>"
         "有前导零时这个方案就错了：007 和 10，长度 3 &gt; 2 会判 007 更大，而实际 7 &lt; 10；要么先去前导零，要么按“去掉前导零后的长度”比。"
         "常见错路是用拼接比较 <code>a + b &lt; b + a</code>——那是“拼成最小数”的排序，不是数值比较；或者用 stoll 转，20 位直接爆。"),
        ("洛谷 P1601（高精度加法）为什么不能写成 <code>cout &lt;&lt; a + b</code>？把理由压成一句话。",
         "因为 C++ 的整数类型最多 19 位，P1601 的两个加数是几百位，没有任何内置类型装得下；而 <code>a + b</code> 在两个 string 上是<b>拼接</b>，"
         "“123”加“456”得“123456”，根本没做加法。一句话：位数超过 19，就只能自己逐位模拟竖式加法。<br>"
         "常见错路是换 <code>long long</code> 或 <code>__int128</code> 再试——128 位也只有 38 位十进制，500 位差着一个数量级。"),
    ],
))

SEC.append(WALK(
    "用法 · 同一套字符串工具，五类题各用哪一件",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1957" target="_blank" rel="noopener">洛谷 P1957 口算练习</a> <span class="badge diff">入门</span> —— '
       '给 i ≤ 50 行算式（首词可能是 a/b/c 表加减乘，否则沿用上一行运算符），要求逐行输出完整算式（如 <code>5+8=13</code>）及其总字符长度。'
       '本卡集中演示回文、位数/拼算式、大数数值排序、分隔符切段四类高频写法（进制互转见下一主题）。'),
     C("① 回文：abcdedcba → 是\n② 拼算式：a 5 8 → 5+8=13（长 6）\n③ 数值排序：\"9\" \"10\" \"100\" → 9 10 100\n④ 切段：2024-03-15 → 2024 03 15", "手算小例子")],
    [
        ("① 回文判定与大数按数值排序",
         [C(r'''// 回文：双指针 O(1) 额外空间（10^7 长度也不会像构造副本那样 MLE）
bool isPal(const string& s) {
    int i = 0, j = (int)s.size() - 1;
    while (i < j) if (s[i++] != s[j--]) return false;
    return true;
}

// 大数按数值排序（无前导零）：位数多的大，位数相同比字典序
bool numLess(const string& a, const string& b) {
    if (a.size() != b.size()) return a.size() < b.size();
    return a < b;
}''', "回文与大数排序")],
         [P("长度到 10⁷ 时构造翻转副本会多占 10MB，双指针更稳；位数超过 19 位时 <code>stoll</code> 会 RE，先比长度再比字典序是唯一通解（若有前导零须先去零）。")]),
        ("② 分隔符切段：find 定位、substr 按起点与长度切开",
         [C(r'''string date = "2024-03-15";
size_t p1 = date.find('-');
size_t p2 = date.find('-', p1 + 1);            // 必须从 p1 + 1 续找
string y = date.substr(0, p1);                 // "2024"
string m = date.substr(p1 + 1, p2 - p1 - 1);   // "03"
string d = date.substr(p2 + 1);                // "15"''', "切段"),
          DIAG("flow", cap="切段分支：find 命中哪个分隔符，就走哪条路（P1553 的骨架）", items=[
              {"c": "size_t p = s.find('%');", "t": '先试百分号："12.5%" 命中 p = 4'},
              {"q": "p != string::npos？", "yes": "百分数：a = s.substr(0, p) → reverse → 去前导零 → 输出 a 加 %", "no": "往下试小数点"},
              {"q": 's.find(\'.\') 命中？（"123.456" → 3）', "yes": "a = s.substr(0, p)、b = s.substr(p + 1)；两段各自 reverse；左去前导零、右去末尾零", "no": "往下试分数线"},
              {"q": 's.find(\'/\') 命中？（"700/27" → 3）', "yes": "两段各自 reverse，都按整数规则去前导零，中间补 /", "no": "整数：整串 reverse，再去前导零"},
              "四个分支必须用 else if 串起来：写成四个独立 if，同一串会被输出两遍",
          ])],
         [P("日期、分数、小数、百分数全都是同一套路：<code>find</code> 定位，<code>substr(l, r - l)</code> 切段；多分支必须用 <code>else if</code> 串起。")]),
        ("③ 完整程序：P1957 口算练习（to_string + stoi 实战）",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    char op = 'a';
    for (int i = 0; i < n; ++i) {
        string first;
        cin >> first;
        int a, b;
        if (first[0] == 'a' || first[0] == 'b' || first[0] == 'c') {
            op = first[0];
            cin >> a >> b;
        } else {
            a = stoi(first);       // 首词就是第一个运算数，运算符沿用上一行
            cin >> b;
        }
        char sym = (op == 'a' ? '+' : (op == 'b' ? '-' : '*'));
        int ans = (op == 'a' ? a + b : (op == 'b' ? a - b : a * b));
        string line = to_string(a) + sym + to_string(b) + "=" + to_string(ans);
        cout << line << "\n" << line.size() << "\n";
    }
    return 0;
}''', "完整代码：洛谷 P1957")],
         [P("把不确定是不是字母的首词先读进 <code>string</code>：是运算符就更新 <code>op</code>，否则用 <code>stoi</code> 转成第一个数；拼成 <code>line</code> 后直接用 <code>line.size()</code> 输出长度，O(n) 一遍过。")]),
    ],
    [P("题型特征：看到“回文 / 位数与拼串 / 大数数值排序 / 分隔符切段”，直接对号入座选工具箱里的对应函数。"),
     P("复杂度：回文、切段、拼串均 O(n)，大数排序 O(N log N × 串长)。"),
     P("常见坑：用 <code>stoll</code> 排序 20 位数直接 RE；<code>find</code> 漏 <code>+1</code> 死循环；<code>substr</code> 把第二参数当成右端点；多分隔符分支漏写 <code>else if</code>。")],
    cover="覆盖：洛谷 P1957 / 回文 / 位数 / 大数排序 / 切段",
    tags=["模型：字符串工具箱", "O(n) ~ O(n log n)", "坑：大数不能转数字"],
))

# ================================================================ 主题二：任意进制互转
SEC.append(INTRO(
    "任意进制互转与数码表：以十进制为中转站",
    what=[
        P("不同进制之间（除 2/4/8/16 等幂次关系外）没有逐位对应关系，通用做法是用<b>十进制</b>作中转站："
          "先用秦九韶算法把 n 进制串压成十进制数，再用除基取余把十进制数拆成 m 进制串。"),
    ],
    can=[
        L([
            "O(k) 完成 2~36 进制任意互转（k 为位数）；",
            "一张数码表 <code>digit = \"0123456789ABCDEF\"</code> 同时承担「数值→字符」（下标访问）和「字符→数值」（<code>find</code> 反查）；",
            "通过切换大小写或扩到 36 字符（0-9A-Z），一行代码适配大小写与 36 进制。",
        ]),
    ],
    frame=[
        T(["进制", "数码", "一位能表示", "典型场合"], [
            ["2", "0 1", "2", "位运算、状压 DP、集合的子集"],
            ["10", "0~9", "10", "所有读入输出、日常计算"],
            ["16", "0~9 A~F", "16", "内存地址 0x7ffd、颜色 #FF8800、哈希"],
            ["36", "0~9 A~Z", "36", "短链接、编号压缩：位数能省一半"],
        ]),
        DIAG("array", cap="数码表 digit[0..15]：下标即数值，find 是反查", cells=[
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "A", "B", "C", "D", "E", "F"],
            idx=True, hl=[15], marks={15: "F"},
            note="digit[15] = 'F'，digit.find('F') = 15。16 个字符撑满 2~16 进制；扩到 36 进制只需把表换成 0-9A-Z，代码一行不动。"),
        C(r'''string digit = "0123456789ABCDEF";
// ① n 进制 → 十进制（秦九韶）
long long dec = 0;
for (char c : s) dec = dec * n + (int)digit.find(c);
// ② 十进制 → m 进制（除基取余 + reverse）
string res;
if (dec == 0) res = "0";
while (dec > 0) { res += digit[dec % m]; dec /= m; }
reverse(res.begin(), res.end());''', "进制互转最小框架"),
    ],
    cover="覆盖：数码表 / 秦九韶 / 除基取余 / 2~36 进制",
))

SEC.append(DERIVE(
    "秦九韶与除基取余：为什么不用算幂，又为什么必须 reverse",
    [P("按位权展开 <code>d_{k-1}·n^{k-1} + … + d_0</code> 既要反复算幂又慢；反过来从十进制拆成 m 进制时，余数出来的顺序恰好和书写顺序相反。")],
    [
        ("进来用秦九韶：把 k(k−1)/2 次乘法压成 k 次",
         [P("每读入一位新数码 <code>d</code>，就把已有值乘一次 <code>n</code> 再加 <code>d</code>：<code>dec = dec * n + d</code>。"
            "第 i 位最终被乘了 n<sup>k−1−i</sup> 次，自动获得精确位权，全程不用调用 <code>pow</code>。")],
         [P("手算 <code>FF</code>（16 进制）：0×16+15 = 15 → 15×16+15 = 255，两步到位。")]),
        ("出去用除基取余：余数是最低位，必须最后 reverse 且特判 0",
         [P("带余除法 <code>V = q·m + r</code> 中，<code>r = V % m</code> 必然是 m 进制的<b>最低位</b>，商 <code>q = V / m</code> 是砍掉最低位后的数。"
            "因此循环产生的字符顺序是“从低到高”，结尾必须 <code>reverse</code>。"),
          DIAG("steps", cap="6 转 2 进制：除基取余为什么必须倒序", items=[
              "6 % 2 = 0，余数 0 —— 这是最低位",
              "6 / 2 = 3，商 3，规模严格变小，继续",
              "3 % 2 = 1，余数 1",
              "3 / 2 = 1，商 1",
              "1 % 2 = 1，余数 1；1 / 2 = 0，停",
              "余数按 0、1、1 的顺序产生，倒序读才是 110 —— reverse 不是装饰",
          ])],
         [P("数据边界：<code>dec == 0</code> 时 <code>while (dec &gt; 0)</code> 一次不进，不特判会输出空行。"
            "提交前可用三招验证：<b>回环验证</b>（转出再转回还原原串）、<b>0~100 对拍</b>、<b>边界四连</b>（0、1、n−1、n）。")]),
    ],
    [P("<b>秦九韶进来（O(k) 免算幂）、除基取余出去（0 特判 + 末位 reverse），十进制值 ≤ 10¹⁸ 时全程 long long 线性搞定</b>。")],
    cover="覆盖：秦九韶原理 / 除基取余倒序 / 0 特判与回环验证",
))

SEC.append(WALK(
    "进制转换：先落到十进制，再长出来",
    [P('例题 · 进制转换 · <a href="https://www.luogu.com.cn/problem/P1143" target="_blank" rel="noopener">洛谷 P1143</a> <span class="badge diff">普及-</span> —— '
       '给定原进制 n、一个 n 进制数 s（A~F 表 10~15，十进制值 ≤ 10⁹）和目标进制 m（2 ≤ n, m ≤ 16），输出它在 m 进制下的大写写法。'),
     C("输入：\n16\nFF\n2\n输出：\n11111111", "样例")],
    [
        ("① 读入 + 数码表秦九韶（n 进制 → 十进制）",
         [C(r'''int n, m;
string s;
cin >> n >> s >> m;                  // 三行输入；cin 按“词”读，换行自动跳过

string digit = "0123456789ABCDEF";   // 数码表：下标即数值，够用到 16 进制
long long dec = 0;
for (int i = 0; i < (int)s.size(); ++i) {
    int d = (int)digit.find(s[i]);   // 'F' 在表里的下标是 15
    dec = dec * n + d;               // 旧值升一档，再加新的一位
}''', "读入与秦九韶")],
         [P("用数码表查字符替代 <code>if-else</code>，正查反查同一张表；题目保证十进制值 ≤ 10⁹，<code>long long</code> 很富余。")]),
        ("② 除基取余 + 0 特判 + reverse（十进制 → m 进制）",
         [C(r'''string res;
if (dec == 0) res = "0";             // 特判：否则 while 一次不进，输出空行
while (dec > 0) {
    res += digit[(int)(dec % m)];    // 余数就是当前最低位
    dec /= m;                        // 砍掉最低位，下一位升上来
}
reverse(res.begin(), res.end());     // 低位先产生，倒过来才是正常写法''', "除基取余")],
         [P("余数从低到高追加（O(1) 摊还），切忌写成 <code>res = ch + res</code>（每轮拷贝退化 O(k²)）；最后一次 <code>reverse</code> 翻正，并保留 <code>dec == 0</code> 特判。")]),
        ("③ 完整程序与流程图",
         [DIAG("flow", cap="P1143 主流程：秦九韶进来（①），除基取余出去（②）", items=[
             '读入 n = 16、s = "FF"、m = 2；数码表 digit = "0123456789ABCDEF"',
             {"q": "① 的 i 走完 s 了吗？（共 2 位）", "yes": "退出循环，dec 已定为 255", "no": "进循环体：查表 + 秦九韶"},
             {"c": "int d = (int)digit.find(s[i]);", "t": "i = 0 时 s[0] = 'F'，find 返回 15 —— 字符翻成数值"},
             {"c": "dec = dec * n + d;", "t": "0×16 + 15 = 15；第二轮 15×16 + 15 = 255"},
             {"q": "② 的 dec > 0 吗？", "yes": "res += digit[dec % m]；dec /= m", "no": "商为 0，余数已取完，跳出"},
             {"c": "reverse(res.begin(), res.end());", "t": "余数从低位到高位产生，倒过来才是答案"},
             "输出 res：FF₁₆ → 255 → 11111111₂，与样例一致",
         ]),
          C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    string s;
    cin >> n >> s >> m;                  // 三行输入；cin 按“词”读，换行自动跳过

    string digit = "0123456789ABCDEF";   // 数码表：下标即数值，够用到 16 进制

    // ① n 进制 -> 十进制，秦九韶
    long long dec = 0;
    for (int i = 0; i < (int)s.size(); ++i) {
        int d = (int)digit.find(s[i]);   // 'F' 在表里的下标是 15
        dec = dec * n + d;               // 旧值升一档，再加新的一位
    }

    // ② 十进制 -> m 进制，除基取余
    string res;
    if (dec == 0) res = "0";             // 特判：否则 while 一次不进，输出空行
    while (dec > 0) {
        res += digit[(int)(dec % m)];    // 余数就是当前最低位
        dec /= m;                        // 砍掉最低位，下一位升上来
    }
    reverse(res.begin(), res.end());     // 低位先产生，倒过来才是正常写法

    cout << res << "\n";
    return 0;
}''', "完整代码：洛谷 P1143")],
         [P("整段两轮 O(k) 循环衔接一个 <code>long long dec</code>；自测 <code>16/FF/2 → 11111111</code>、<code>2/1011/10 → 11</code>、<code>10/0/16 → 0</code> 并做回环验证。")]),
    ],
    [P("题型特征：题面给“n 进制 / m 进制”“A~F”“数码”“0x”，先想“秦九韶进来、除基取余出去”。"),
     P("复杂度：O(k)，k 是数的位数；本题 k ≤ 10 位，线性完成。"),
     P("常见坑：字符忘了减 <code>'0'</code>；除基取余忘 <code>reverse</code>；0 不特判输出空行；用 <code>find(c) &lt; 0</code> 判没找到。")],
    cover="覆盖：洛谷 P1143 / 秦九韶 + 除基取余",
    tags=["模型：进制转换 / 数码表", "O(k)，k 为位数", "坑：忘 reverse / 0 特判 / size_t 无符号"],
    think=[
        ("P1143 保证“十进制值不超过 10⁹”，所以 long long 中转很安全。若把这条保证删掉、改成“位数不超过 10⁵”，"
         "你的秦九韶还成立吗？除基取余会卡在哪一步？",
         "秦九韶的“形状”还成立，数值不成立：中间量 dec 会涨到 10^(10⁵) 量级，long long 在第 20 位就溢出，换更大的类型也没用。"
         "于是“求完整数值”这条路断了，除基取余第一步 <code>dec % m</code> 就卡住——它需要完整的 dec。"
         "还能救的是“只需要部分信息”的版本：求余数时写 <code>r = (r * n + d) % m</code>，中间值永远小于 n·m。<br>"
         "常见错路是把类型从 int 换成 unsigned long long 再试，20 位照样爆；或者以为“位数多只是慢一点”，其实是根本存不下。"),
        ("判断一个 20 位正整数能否被 3 整除，可以全程用字符串。提示：秦九韶不必保留整个数，只保留那部分有用信息就够——推广到 7、13 呢？",
         "循环是 <code>int r = 0; for (char c : s) r = (r * 10 + (c - '0')) % 3;</code>，中间值最大 2×10 + 9 = 29，远在 int 内。"
         "原理是秦九韶对取模同态：只保留余数，乘 10 加下一位再取模，结果与原数取模相同。推广到 7：中间值最大 6×10 + 9 = 69；到 13 是 12×10 + 9 = 129，都安全。<br>"
         "常见错路是先 <code>stoll</code> 把 20 位转成数再取模（第 20 位就抛异常），或者某一步忘写 %，中间值照样爆 long long。"),
    ],
))

# ================================================================ 主题三：19 位红线与纯字符串大数处理
SEC.append(INTRO(
    "19 位红线：何时进数字类型，何时全程 string",
    what=[
        P("<code>long long</code> 上限 9223372036854775807（19 位）。遇到 20 位及以上的数字串，"
          "“string → 数字 → string”这条链会直接断在 <code>stoll</code> 上，必须改走纯字符串路线。"),
    ],
    can=[
        L([
            "看到数字题先答三问：① 最大位数多少？（≤9 位 int，≤18 位 long long，≥20 位必 string）② 需要整体数值还是局部信息（余数/位数/反转）？③ 输出有无前导零或大小写要求？",
            "只求余数时，借助同余性质在秦九韶每一步取模，O(k) 时间、O(1) 额外空间，位数到 10⁶ 也不溢出。",
            "去掉多余前导零时从下标 0 跳过 <code>'0'</code>，但<b>至少保留一位</b>，避免把 <code>\"0\"</code> 删成空串。",
        ]),
    ],
    frame=[
        DIAG("compare", cap="19 位红线：同一个 20 位数，走两条路两种结局",
             left=("long long 中转", [
                 "上限 9223372036854775807，正好 19 位",
                 'stoll("12345678901234567890") 抛 out_of_range → RE',
                 "第 20 位一进来，“string → 数 → string”整条链就断"]),
             right=("全程 string，只留需要的那部分", [
                 "求 mod 7：r = (r * 10 + d) % 7，一位一位推",
                 "中间值最大 6×10 + 9 = 69，20 位也装得下",
                 "扫完 20 位得 r = 1，与真实余数一致"]),
             note="判据只有一条：需要这个数的“整体”吗？需要整体才转数字；只要余数、位数、某一位，就全程字符串。"),
        C(r'''int r = 0;
for (char c : s) r = (r * 10 + (c - '0')) % k;   // k = 3、7、13 都安全''', "大数逐位取模框架"),
    ],
    cover="覆盖：19 位红线 / 纯 string 决策 / 逐位取模",
))

SEC.append(WALK(
    "用法 · 19 位红线：只保留需要的那部分",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1553" target="_blank" rel="noopener">洛谷 P1553 数字反转升级版</a> <span class="badge diff">普及-</span> —— '
       '对最多 20 位的整数/小数/分数/百分数按段反转并去多余零（不能进 <code>stoll</code>，须全程 <code>string</code>，完整解法见节末挑战题）。'
       '本卡以“求 20 位数 <code>12345678901234567890</code> 除以 7 的余数”落地纯字符串算术。'),
     C("输入：\n12345678901234567890\n输出：\n1", "样例")],
    [
        ("① 撞红线与同余替换：每步取模只留余数",
         [C(r'''string s = "12345678901234567890";       // 20 位
// long long x = stoll(s);               // 抛 out_of_range → RE

int r = 0;                               // 只留“除以 7 的余数”这一件事
for (int i = 0; i < (int)s.size(); ++i)
    r = (r * 10 + (s[i] - '0')) % 7;     // 中间值最大 6*10+9 = 69''', "秦九韶每步取模")],
         [P("不进数字类型不等于不能算：只要结果只依赖余数、位数或各位字符，秦九韶就能每步取模推进，中间值最大 (k−1)×10 + 9，任意长数字串都装得下。")]),
        ("② 完整程序：全程 string 求大数余数",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;                     // 20 位也照读，一个字符都不进数字类型

    int r = 0;
    for (int i = 0; i < (int)s.size(); ++i)
        r = (r * 10 + (s[i] - '0')) % 7;   // 中间值最大 69

    cout << r << "\n";
    return 0;
}''', "完整代码：全程 string，只留余数")],
         [P("复杂度 O(k) 时间、O(1) 额外空间，k 是位数；把 7 换成 3、13 或任意小模数 k 都直接复用，永不抛异常。")]),
    ],
    [P("题型特征：位数 ≥ 20、题面写“很长的数字串”且只问余数、位数、某一位或反转——先问需要哪部分信息，全程用 <code>string</code>。"),
     P("复杂度：O(k) 时间、O(1) 额外空间，与数值大小无关。"),
     P("常见坑：<code>stoll</code> 抛 <code>out_of_range</code>（RE）；换 <code>unsigned long long</code> 只把红线推到 20 位、21 位照爆；循环里某步漏写 <code>%</code> 照样溢出。")],
    cover="覆盖：洛谷 P1553 / 19 位红线 / 纯字符串取模",
    tags=["模型：字符串取模 / 大数", "O(k)，k 为位数", "坑：stoll 抛异常"],
))

SEC.append(WARN("这一节最容易踩的 7 个坑", [
    "把 20 位数喂给 <code>stoll</code>：抛 <code>std::out_of_range</code>，进程直接结束，评测显示 <b>RE</b>，连输出都看不到。",
    "字符忘了减 <code>'0'</code>：写成 <code>dec = dec * n + s[i]</code>，<code>'7'</code> 的 ASCII 是 55，答案偏到天边。",
    "除基取余忘了 <code>reverse</code>：6 转 2 进制应输出 <code>110</code>，你会输出 <code>011</code>，带前导零，<b>WA</b>。",
    "用 <code>s.find(c) &lt; 0</code> 判断没找到：<code>size_t</code> 无符号，条件永远为假。一律写 <code>!= string::npos</code>。",
    "拿 <code>find</code> 的返回值直接当 <code>substr</code> 起点：找不到时 npos + 1 是个天文数字，<code>pos &gt; size()</code> 抛异常 → <b>RE</b>。",
    "在循环里写 <code>res = to_string(i) + res</code>：每轮都要整体搬移整串，10⁵ 轮就是 O(n²)，本地跑得动、交上去 <b>TLE</b>。正确做法是往后追加、最后 reverse 一次。",
    "<code>dec == 0</code> 不特判：输入 <code>0</code> 时 <code>res</code> 是空串，输出一个空行 → <b>WA</b>。",
]))

SEC.append(REPRO(
    "关掉页面，把 P1143 的代码从零敲一遍提交。第一组数据用 <code>16 / FF / 2</code>，输出应为 11111111。",
    "再打两个边界：<code>2 / 1011 / 10</code> 应得 11；<code>10 / 0 / 16</code> 应得 0（专打特判）。",
    "改一改：把数码表换成全小写 <code>\"0123456789abcdef\"</code>，输出立刻变小写十六进制；但输入也得跟着变小写——"
    "同一张表既要用 <code>find</code> 查字符、又要用下标取字符，大小写必须一致。用 <code>16 / ff / 2</code> 验证。",
    "再改一改：把表扩成 36 个字符 <code>\"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ\"</code>，代码一行都不用动，"
    "输入 <code>36 / Z / 10</code> 就得到 35——这就是表比 if-else 划算的地方。",
    "最后一改：把秦九韶换成“倒着扫、第 i 位重算 n^i”的直白写法，用 18 位输入数一数两种写法各做多少次乘法。"))

# ---------------------------------------------------------------- 数学补给
M = MATH("位权、秦九韶与位数公式", [
    P("设 n 进制数从高到低是 d<sub>k−1</sub>, …, d<sub>0</sub>，它的值就是各位乘自己位权的和："
      "<b>V = d<sub>k−1</sub>·n<sup>k−1</sup> + … + d<sub>1</sub>·n + d<sub>0</sub></b>。"),
    P("秦九韶把它改写成嵌套乘法：<b>V = ((…(d<sub>k−1</sub>·n + d<sub>k−2</sub>)·n + d<sub>k−3</sub>)…·n + d<sub>0</sub></b>。"
      "把括号一层层拆开，每一项的系数与 n 的次数都和上式相同，两者等价。"),
    P("差别只在代价：直白写法每位都要重算一次 n<sup>i</sup>，乘法 0+1+…+(k−1) = k(k−1)/2 次，k = 18 时是 153 次；"
      "秦九韶一次乘加一位，18 次。"),
    P("除基取余的正确性来自带余除法：V = q·m + r，0 ≤ r &lt; m，所以 r 一定是 m 进制写法里的<b>最低位</b>，"
      "q 是“砍掉最低位”后的数。对 q 重复同样的推理，位就从低到高被逐位剥出，因此最后必须倒序。"),
    P("位数估算：k = ⌊log<sub>n</sub> V⌋ + 1。十进制 19 位对应 2⁶³−1 = 9223372036854775807；"
      "同一个值写成二进制要 63 位，写成十六进制只要 16 位——基数越大，位数越少，36 进制因此能把编号压到一半。"),
    P("顺手把“19”推导一遍：2¹⁰ = 1024 ≈ 10³，于是 2⁶³ = (2¹⁰)⁶·2³ ≈ 10¹⁸×8 = 8×10¹⁸，"
      "精确值是 9.223×10¹⁸，刚好落在 10¹⁹ 以下——所以 long long 装得下 19 位、装不下 20 位；"
      "unsigned long long 是 2⁶⁴ ≈ 1.84×10¹⁹，正好 20 位，再多一位也装不下。"),
    P("最后解释那个例外：2、4、8、16 之间可以<b>直接换</b>，不必经过十进制，因为 16 = 2⁴、8 = 2³——"
      "一个十六进制位恰好对应 4 个二进制位。所以 <code>FF</code> 逐位查表就得到 <code>1111 1111</code>。"
      "十六进制在底层代码里流行，正因为它对人可读（8 位一组）对机器整齐（4 位一组）。"),
])

CHECK = [
    "能默写 to_string / stoi / stoll 的签名，并说出各自的位数上限。",
    "能手算 0x3F：秦九韶每一步的值写在纸上（3、63），并说出它是二进制的几位。",
    "知道 reverse 为什么不能直接接在 cout 后面，也说得清它改的是谁。",
    "能解释 find 返回 npos 时为什么不能写成 <code>&lt; 0</code>。",
    "看到“20 位数字”四个字，第一反应是 string 而不是 long long。",
    "能说清除基取余为什么必须倒序输出，并举一个不倒序就错的例子（6 → 110）。",
]

CH = CH(
    "数字反转（升级版）", "P1553", "普及-", "https://www.luogu.com.cn/problem/P1553",
    [P("给定一个不含负号的实数 s，把它的各个数位反转。s 可能是整数、小数、分数或百分数。"),
     P("整数：所有数位对调。小数：整数部分、小数部分各自反转，小数点不动。"
       "分数：分子、分母各自反转，分数线不动，不约分。百分数：只反转数字部分，% 保留。"),
     P("反转后的最高位不能是 0（0 本身除外）；小数部分末尾的 0 要去掉，若只剩 0 则保留一个 0。"),
     P("输入格式：一行，一个实数 s，各段长度最多 20 位。输出格式：一行，s 的反转数。"
       "样例：<code>600.084</code> 得 <code>6.48</code>，<code>700/27</code> 得 <code>7/72</code>。")],
    hint=["四种情况互斥，判别靠串里有没有 %、.、/ 这三个字符，不需要猜数据类型。",
          "整段串里已经有全部信息。先想清楚：能不能把某一段转成数字再反转？数据范围允许吗？",
          "真正要动脑的不是 reverse，而是删零：哪一端是“无意义的 0”，四种情况各不相同。"],
    idea=["① 依次 <code>find('%')</code>、<code>find('.')</code>、<code>find('/')</code>，命中哪个就是哪一类，都没命中就是整数。",
          "② 用 <code>substr</code> 在分隔符两侧切开，左右两段各自 <code>reverse</code>。",
          "③ 左段（整数部分、分子、百分数的数字）去掉反转后开头连续的 0，至少留一位；"
          "右段若是小数部分，去掉反转后末尾连续的 0，也至少留一位；若是分母，按整数规则去掉开头的 0。",
          "④ 拼回去：<code>a + \"%\"</code>、<code>a + \".\" + b</code>、<code>a + \"/\" + b</code>，整数直接输出 a。"
          "全程在 string 里流动，一个字符都不进 long long。",
          "为什么小数部分要删末尾的 0：<code>600.084</code> 的小数段 \"084\" 反转得 \"480\"，"
          "末尾那个 0 由原数的前导 0 变来，是无意义的 0，答案要求 6.48 而不是 6.480。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;                       // 整行只有一个串，不含空格

    size_t p = s.find('%');
    if (p != string::npos) {                    // 百分数：只动数字部分
        string a = s.substr(0, p);
        reverse(a.begin(), a.end());
        int i = 0;
        while (i + 1 < (int)a.size() && a[i] == '0') ++i;  // 去前导零，至少留一位
        cout << a.substr(i) << "%\n";
    } else if ((p = s.find('.')) != string::npos) {        // 小数：两段各管自己
        string a = s.substr(0, p), b = s.substr(p + 1);
        reverse(a.begin(), a.end());
        reverse(b.begin(), b.end());
        int i = 0;
        while (i + 1 < (int)a.size() && a[i] == '0') ++i;  // 整数段去前导零
        int e = (int)b.size() - 1;
        while (e > 0 && b[e] == '0') --e;                  // 小数段去末尾零
        cout << a.substr(i) << "." << b.substr(0, e + 1) << "\n";
    } else if ((p = s.find('/')) != string::npos) {        // 分数：分子分母都按整数
        string a = s.substr(0, p), b = s.substr(p + 1);
        reverse(a.begin(), a.end());
        reverse(b.begin(), b.end());
        int i = 0, j = 0;
        while (i + 1 < (int)a.size() && a[i] == '0') ++i;
        while (j + 1 < (int)b.size() && b[j] == '0') ++j;
        cout << a.substr(i) << "/" << b.substr(j) << "\n";
    } else {                                               // 整数
        reverse(s.begin(), s.end());
        int i = 0;
        while (i + 1 < (int)s.size() && s[i] == '0') ++i;
        cout << s.substr(i) << "\n";
    }
    return 0;
}''',
    explain=[
        ("size_t p = s.find('%');", "先单独算一次，后面三个分支复用 p。用 size_t 接，别用 int。"),
        ("(p = s.find('.')) != string::npos", "赋值表达式的值就是 p，少写一行，也保证 p 只在这个分支里有意义。"),
        ("s.substr(0, p) / s.substr(p + 1)", "分隔符左边取 [0, p)，右边从 p+1 取到结尾，两段长度互不影响。"),
        ("while (i + 1 < (int)a.size() && a[i] == '0') ++i;", "去前导零，但下标最多走到最后一位：保证 \"0\" 这类串不会被删成空串。"),
        ("int e = (int)b.size() - 1; while (e > 0 && b[e] == '0') --e;", "小数段规则相反：删末尾的 0，同样留最后一位。e 是最后一个保留字符的下标。"),
        ("b.substr(0, e + 1)", "取 [0, e]，长度是 e+1 而不是 e。差一错就在这里。"),
        ("a.substr(i)", "只给起点，取到结尾——删完前导零剩下的正是答案。"),
        ("i + 1 < (int)a.size()", "size() 是 size_t（无符号），与 int 比较会有警告，显式转 int 更保险。"),
    ],
    pitfalls=[
        "用 stoll 读整数部分：输入能到 20 位；即使是 19 位的 <code>9223372036854775808</code>，也已超过 LLONG_MAX，"
        "直接抛 out_of_range，评测 <b>RE</b>。",
        "删零删成空串：<code>\"0\"</code> 反转后还是 <code>\"0\"</code>，无条件删前导零会输出空行 → <b>WA</b>。循环条件里必须有 <code>i + 1 &lt; size()</code>。",
        "小数段照抄整数规则去前导零：<code>600.084</code> 会输出 6.480 而不是 6.48。小数段要删的是<b>末尾</b>的 0。",
        "拼回分隔符时手抖：<code>cout &lt;&lt; a &lt;&lt; b</code> 少了小数点，输出 648，只差一个字符，判 <b>WA</b>。",
        "四个分支用四个独立 if 而不是 else if：同一串可能被输出两次，答案多出一行。",
    ],
    sample="输入：\n600.084\n输出：\n6.48\n\n输入：\n700/27\n输出：\n7/72",
)

LESSONS = [LESSON(
    30, "字符串进阶：数字、进制与格式",
    "把字符串当“数字的另一种写法”：用 to_string / stoi / stoll 在两个方向搬运，"
    "用秦九韶与除基取余做任意进制互转，用 find / substr / reverse 切段，并且记住 19 位这条硬红线。",
    60, ["to_string", "进制转换", "find/substr"], "普及-",
    SEC, math=M, check=CHECK, challenge=CH,
    refs=["《算法竞赛入门笔记》字符串与进制转换一章",
          "《算法竞赛试炼场：洛谷300题精析》P1143、P1553 的多解对比",
          "《算法竞赛进阶指南》0x10 基本算法：位运算与进位制",
          "cppreference：std::stoi / std::stoll / std::to_string"],
)]
