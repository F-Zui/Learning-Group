# -*- coding: utf-8 -*-
"""第 29 节 · 字符与字符串基础"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

SEC.append(P("<b>char 不是字母，是一个 0~127 的整数。</b>'0' 是 48，'A' 是 65，'a' 是 97。"
             "本节分三大主题：先掌握 <b>ASCII 三组连续区间与整行读入（getline / cin.ignore）</b>，"
             "再掌握 <b>string::size()、范围 for 与 cctype 工具箱</b>，最后用两种查表方式落地字符统计题。"))

SEC.append(Q("字符题只有两种操作：把字符变成下标，把下标变成字符。"))

# ================================================================ 主题 1：ASCII 连续区间与整行读入
SEC.append(INTRO(
    "ASCII 连续区间与整行读入（getline / cin.ignore）",
    what=[P("ASCII 中数字、大写字母、小写字母三组各自<b>内部连续、组间不连续</b>；<code>getline(cin, s)</code> 读入含空格的一整行（不含行尾 <code>'\\n'</code>），<code>cin.ignore()</code> 负责吃掉 <code>cin &gt;&gt;</code> 留下的换行符。")],
    can=[L([
        "用 <code>c - '0'</code>、<code>c - 'A'</code>、<code>c - 'a'</code> O(1) 把字符映射成整数下标；",
        "完整读取带空格的文本行，并安全处理“先读整数、再读整行”的混用输入。",
    ])],
    frame=[
        T(["区间", "ASCII 码", "长度", "取序号", "用途"], [
            ["'0' ~ '9'", "48 ~ 57", "10", "c - '0'", "数字字符 → 0~9"],
            ["'A' ~ 'Z'", "65 ~ 90", "26", "c - 'A'", "大写字母 → 0~25"],
            ["'a' ~ 'z'", "97 ~ 122", "26", "c - 'a'", "小写字母 → 0~25"],
            ["'a' - 'A'", "32", "—", "c ^ 32", "大小写互换（须先确认是字母）"],
        ]),
        DIAG("matrix", cap="三组连续区间的全部数字：区间内部连续，所以 c − 'a' 就是序号；区间之间不连续，所以不能跨组比较",
             head_row=["'0' ~ '9'", "'A' ~ 'Z'", "'a' ~ 'z'"],
             head_col=["起点", "终点", "长度", "取序号"],
             rows=[["48", "65", "97"], ["57", "90", "122"], ["10", "26", "26"], ["c - '0'", "c - 'A'", "c - 'a'"]],
             hl=[(2, 2), (3, 2)],
             note="'a' − 'A' = 32；'9' + 1 = ':'、'Z' + 1 = '['、'z' + 1 = '{'。判“是不是字母”必须两头都写，或直接用 isalpha。"),
        T(["接口", "作用与注意"], [
            ["getline(cin, s)", "一直读到 '\\n'，取走并丢弃 '\\n'；返回流本身，支持 <code>while (getline(cin, s))</code>。"],
            ["cin.ignore()", "吃掉 1 个残留字符（常用在 <code>cin &gt;&gt; n</code> 后吃掉换行）。"],
            ["cin.ignore(n, '\\n')", "最多吃 n 个字符，遇 '\\n' 提前停并一并吃掉。"],
        ]),
        C(r'''int n;
cin >> n;               // 读走数字，缓冲区还留着行尾 '\n'
cin.ignore();           // 吃掉残留换行
string s;
getline(cin, s);        // 读到真正的第 2 行（含空格，不含 '\n'）''', "先读数再读整行框架"),
        DIAG("steps", cap="先读整数、再读整行：三步缺一不可，漏掉第 2 步就会读到空串", items=[
            "cin >> n：读走数字，停在换行前——那个换行还留在缓冲区里",
            "cin.ignore()：把残留的 '\\n' 吃掉，它不属于任何数据",
            "getline(cin, s)：现在读到的才是真正的第 2 行，且不含行尾换行",
        ]),
    ],
    cover="覆盖：ASCII 三组区间 / getline / cin.ignore",
))

SEC.append(DERIVE(
    "为什么 cin >> 遇空格停，且与 getline 混用必须补 ignore",
    [P("含空格的一行输入用 <code>cin &gt;&gt; s</code> 只拿到第一个词；换成 <code>getline</code> 后，前面多写一句 <code>cin &gt;&gt; n</code> 又读出空串。两件事背后是同一条缓冲区规则。")],
    [
        ("cin >> 停在空白且不取走它",
         [P("<code>cin &gt;&gt;</code> 读到空格或 <code>'\\n'</code> 就立刻停下，并把那个空白留在输入缓冲区。"
            "因此输入 <code>hello world</code> 时 <code>cin &gt;&gt; s</code> 只拿走 <code>hello</code>，"
            "后面的 <code>\" world\"</code> 仍留在缓冲区。")],
         [P("若全程只用 <code>cin &gt;&gt;</code> 则无事，因为下一次 <code>&gt;&gt;</code> 会自动跳过前导空白。")]),
        ("getline 见换行即停：残留换行直接触发空串",
         [P("<code>getline</code> 一上来就撞见 <code>cin &gt;&gt; n</code> 留在缓冲区的 <code>'\\n'</code>，于是当场返回空串并吃掉它，"
            "后面所有行整体错位一位。插入 <code>cin.ignore()</code> 精确吃掉这一个换行，后续 <code>getline</code> 才能对准真正的数据行。")],
         [P("<code>getline</code> 读完后会主动丢掉自己的行尾 <code>'\\n'</code>，所以连续多次 <code>getline</code> 之间不需要 <code>ignore</code>。")]),
    ],
    [P("<b>整行含空格用 getline，cin &gt;&gt; 接 getline 中间必加 cin.ignore()</b>；连续 getline 无需 ignore。")],
    cover="覆盖：缓冲区残留换行 / cin >> 与 getline 混用",
    think=[
        ("为什么 getline 要把 '\\n' 取走却不把它放进 string？如果它放进去了，本节两道题分别会出什么错？",
         "getline 的契约就是“取一行、不含行尾换行”：<code>'\\n'</code> 是分隔符，取走它是为了让下一次读从下一行开始；真放进 string 里，它就成了内容的一部分。"
         "若真放进去，P1765 里这个字符既不是空格也不在 a~z，<code>press[c - 'a']</code> 会拿到负下标，越界读或 RE；P1308 里文章末尾多一个换行，右边界判断 <code>text[i+m] == ' '</code> 会失败，"
         "最后一个单词永远匹配不上，答案少 1。<br>常见错路是用 <code>cin &gt;&gt; n</code> 之后直接 getline——那不是“放不放换行”的问题，是残留换行让 getline 读到了空串。"),
    ],
))

# ================================================================ 主题 2：遍历、size() 陷阱与 cctype 工具箱
SEC.append(INTRO(
    "string::size()、范围 for 与 cctype 工具箱",
    what=[P("<code>s.size()</code> O(1) 返回无符号长度 <code>size_t</code>；范围 <code>for</code> 按值或引用自动遍历整串；<code>&lt;cctype&gt;</code> 提供字符分类（<code>isdigit/isalpha</code>）与大小写转换（<code>tolower/toupper</code>）。")],
    can=[L([
        "零手写边界错漏地统计字母/数字、统一大小写、倒序遍历字符串；",
        "范围 <code>for</code> 与 <code>cctype</code> 通用于 string、数组、vector。",
    ])],
    frame=[
        T(["工具", "签名 / 写法", "关键规则"], [
            ["长度", "<code>int n = (int)s.size();</code>", "<code>size()</code> 返回无符号 <code>size_t</code>，参与减法或下标前先转 <code>int</code>。"],
            ["范围 for", "<code>for (char c : s)</code> / <code>for (char &amp;c : s)</code>", "不加 <code>&amp;</code> 是副本（只读）；加 <code>&amp;</code> 是引用（改原串）。遍历中不增删元素。"],
            ["判断类", "<code>isdigit(c)</code> / <code>isalpha(c)</code>", "返回 int（非 0 为真，0 为假）；只认标准区间，不认符号。同族有 <code>isalnum/isspace</code>。"],
            ["转换类", "<code>c = (char)tolower(c);</code> / <code>toupper(c)</code>", "不就地修改，必须接回返回值；非字母字符原样返回。"],
        ]),
        C(r'''string s = "Luogu 2024";
int n = (int)s.size();                         // 先转 int，倒序循环安全
for (char &c : s) c = (char)tolower(c);        // 加 & 且接返回值才改到原串

int letters = 0, digits = 0;
for (char c : s) {                             // 只读统计不加 &
    if (isalpha(c)) ++letters;
    else if (isdigit(c)) ++digits;
}''', "遍历与 cctype 最小框架"),
        DIAG("compare", cap="范围 for 里加不加 &：一个改的是 s 里的字符，一个改的是副本",
             left=("for (char c : s)（错）", [
                 "c 是 s[i] 的一份拷贝",
                 "c = tolower(c) 只改了这份拷贝",
                 "输出仍是 Hello，原串一个字符没变"]),
             right=("for (char &c : s)（对）", [
                 "c 是 s[i] 的别名，同一个字节",
                 "赋值直接写回原串",
                 "输出 hello"]),
             note="判断标准只有一条：要不要改原串。要改就加 &，只读就别加。"),
    ],
    cover="覆盖：size() / 范围 for / isdigit·isalpha / tolower·toupper",
    think=[
        ("把长度不超过 18 的数字字符串变成 long long，循环怎么写？若长度到 10⁵ 位还能用这个办法吗——这是第 30 节要解决的问题。",
         "循环是秦九韶：<code>long long x = 0; for (char c : s) x = x * 10 + (c - '0');</code>，每位一次乘加，长度 18 时最大 999999999999999999 &lt; 9.22×10¹⁸，安全。"
         "长度到 10⁵ 位就不行了：long long 只有 19 位，第 20 位乘 10 就溢出，任何整数类型都装不下。<br>"
         "第 30 节的答案是全程留在 string 里，只在需要时保留“部分信息”——比如模某个数的余数，中间值永远小于 10·m。"
         "常见错路是用 <code>stoll</code> 转：20 位直接抛 out_of_range，评测显示 RE，连输出都没有。"),
    ],
))

SEC.append(DERIVE(
    "字符处理里的三个静默坑：无符号回绕、改副本与跨区间误判",
    [P("字符串题经常“编译零警告、样例全过、提交却 RE 或原串纹丝不动”，根源集中在三个静默陷阱。")],
    [
        ("空串时 s.size() - 1 回绕成 1.8×10¹⁹",
         [P("<code>size()</code> 返回无符号 <code>size_t</code>：当 <code>s</code> 为空时，<code>s.size() - 1</code> 不是 −1，"
            "而是 <code>18446744073709551615</code>；用于循环条件 <code>i &lt;= s.size() - 1</code> 会无限越界 RE。")],
         [P("习惯动作：一上来写 <code>int n = (int)s.size();</code>，此后所有下标运算都带符号。")]),
        ("范围 for 漏 & 或 tolower(c) 不接返回值，静默无效",
         [P("<code>for (char c : s) c = tolower(c);</code> 只改了局部变量副本；单独写 <code>tolower(c);</code> 丢弃了返回值——"
            "两种写法既不报错也不警告，原串一个字节都没变。")],
         [P("改原串必须同时满足两件事：循环变量写 <code>char &amp;c</code>，转换结果赋回 <code>c = (char)tolower(c);</code>。")]),
        ("跨区间比较会把 6 个符号误判成字母",
         [P("'Z'(90) 与 'a'(97) 之间夹着 <code>'[' '\\' ']' '^' '_' '`'</code> 6 个字符；写成 <code>c &gt;= 'A' &amp;&amp; c &lt;= 'z'</code> 会把它们当字母。")],
         [P("要么两头写全 <code>(c &gt;= 'A' &amp;&amp; c &lt;= 'Z') || (c &gt;= 'a' &amp;&amp; c &lt;= 'z')</code>，要么直接调用 <code>isalpha(c)</code>。")]),
    ],
    [P("<b>长度先转 int、改串加 &amp; 接返回值、判类优先用 cctype</b>，即可避开字符基础题的绝大多数静默 WA/RE。")],
    cover="覆盖：size_t 回绕 / 副本修改 / 跨区间误判",
    think=[
        ("<code>c &amp; 32</code> 对 'A'、'0'、'@' 分别返回什么？为什么这三个结果说明用位运算判断大小写之前必须先 isalpha？",
         "<code>'A'</code> 是 65 = 1000001，&amp; 32 得 <b>0</b>；<code>'0'</code> 是 48 = 0110000，&amp; 32 得 <b>32</b>（非 0，会被当成“小写”）；<code>'@'</code> 是 64 = 1000000，&amp; 32 得 <b>0</b>（会被当成“大写”）。"
         "三个结果说明 &amp; 32 只回答了“第 5 位是几”，完全没回答“是不是字母”——'0' 和 '@' 都在字母区间之外，却给出了和字母一样的答案。<br>"
         "所以用位运算判大小写之前必须先 isalpha，或者干脆用 tolower/toupper。常见错路是写 <code>if (c &amp; 32) 转小写</code>，把数字和标点一起改了，得到乱码。"),
        ("统计单词时把“左右是空格”改成“左右不是字母”，文章里出现逗号、句号、换行时哪种写法更稳？各举一个反例。",
         "“左右不是字母”更稳。反例一：文章里有 <code>to,</code>，逗号紧跟其后——按“右边是空格”判，这个 to 不算；按“右边不是字母”判，算，正确。"
         "反例二：文章以单词结尾、末尾没有空格（如 <code>not to be</code> 的 be 后面直接是行尾），按空格判就要额外写 <code>i+m == n</code> 的特判，漏一个就错；"
         "按“不是字母”判只需 <code>i+m == n || !isalpha(text[i+m])</code>。<br>"
         "常见错路是只判一边：<code>today to</code> 会把 today 开头的 to 也算一次，那是右边界漏了；反过来 <code>unto to</code> 里 unto 尾部的 to 被算，那是左边界漏了。"),
    ],
))

# ================================================================ 主题 3：字符映射查表实战
SEC.append(WALK(
    "手机按键：把“按几下”做成一张 26 元查表",
    [P('例题 · <a href="https://www.luogu.com.cn/problem/P1765" target="_blank" rel="noopener">洛谷 P1765 手机</a> '
       '<span class="badge diff">普及-</span> —— 九宫格键位 2:abc … 7:pqrs 8:tuv 9:wxyz，空格按 0 键 1 下；给定一行仅含小写字母与空格的文本（长 ≤ 200），求总按键次数。'),
     C("输入：hello world\n输出：25", "样例")],
    [
        ("用 getline 读含空格整行",
         [C(r'''string s;
getline(cin, s);            // 一行含空格，cin >> s 只会拿到第一个词''', "读入整行")],
         [P("字符贡献彼此独立，读入整行后一次遍历累加即可。")]),
        ("按字母顺序建 26 元按键表",
         [C(r'''// a b c | d e f | g h i | j k l | m n o | p q r s | t u v | w x y z
int press[26] = {1,2,3, 1,2,3, 1,2,3, 1,2,3, 1,2,3,
                 1,2,3,4, 1,2,3, 1,2,3,4};''', "26 元查表"),
          DIAG("array", cap="press[0..25] 就是 a~z 各自要按几下：下标 = c - 'a'，一次数组访问查完",
               cells=["1", "2", "3", "1", "2", "3", "1", "2", "3", "1", "2", "3", "1", "2", "3", "1", "2", "3", "4", "1", "2", "3", "1", "2", "3", "4"],
               idx=True, hl=[18, 25], marks={18: "s", 25: "z"},
               note="pqrs 和 wxyz 各 4 个字母，第 18 格（s）和第 25 格（z）为 4。hello world 合计 25。")],
         [P("用 <code>c - 'a'</code> 直接索引 O(1) 查表，比写 8 段 if 更短更快；特别注意 7 键（pqrs）与 9 键（wxyz）各有 4 个字母。")]),
        ("遍历累加，空格必须单独拦截",
         [C(r'''int ans = 0;
for (char c : s) {              // 只读，不加 &
    if (c == ' ') ans += 1;     // 空格按 0 键一下
    else ans += press[c - 'a']; // ASCII 连续 ⇒ 下标 0..25
}''', "分类累加"),
          DIAG("flow", cap="P1765 的主循环：getline 读整行，空格单独算 1 下，其余按 c - 'a' 查 press 表", items=[
              {"c": "getline(cin, s);", "t": "一行里含空格，cin >> s 只会拿到第一个词"},
              {"c": "int press[26] = {1,2,3, ...};", "t": "a~z 的按键次数表，按字母顺序抄，下标就是字母序号"},
              {"q": "c == ' ' ？", "yes": "ans += 1：空格按 0 键一下", "no": "ans += press[c - 'a']：'a'→0、'z'→25"},
              {"q": "整行遍历完了吗？", "yes": "输出 ans，加一个换行", "no": "取下一个字符，回到上一个判断"},
              "hello world → 2+2+3+3+3+1+1+3+3+3+1 = 25",
          ])],
         [P("空格 ASCII 为 32，若直接代入 <code>c - 'a'</code> 会得到 −65 负下标越界。")]),
        ("完整程序",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string s;
    getline(cin, s);            // 一行含空格，只能整行读

    // press[i]：打出第 i 个字母（a 记 0）要按几下
    // a b c | d e f | g h i | j k l | m n o | p q r s | t u v | w x y z
    int press[26] = {1,2,3, 1,2,3, 1,2,3, 1,2,3, 1,2,3,
                     1,2,3,4, 1,2,3, 1,2,3,4};

    int ans = 0;
    for (char c : s) {              // 只读，不加 & ，c 是副本
        if (c == ' ') ans += 1;     // 空格按 0 键一下
        else ans += press[c - 'a']; // ASCII 连续 ⇒ 下标 = c - 'a'
    }

    cout << ans << "\n";
    return 0;
}''', "完整代码")],
         [P("时间 O(n)、空间 O(1)，样例 <code>hello world</code> 输出 25。")]),
    ],
    [P("题型特征：字符到固定代价/权值的映射统计，优先用 <code>c - 'a'</code> 转小整数下标查表，O(n)。"),
     P("常见坑：用 <code>cin &gt;&gt; s</code> 丢后半行；空格代入 <code>c - 'a'</code> 负下标；pqrs/wxyz 抄漏第 4 位。")],
    cover="覆盖：洛谷 P1765 / 字符 → 下标查表",
    tags=["模型：字符映射 + 查表", "O(n)，n ≤ 200", "坑：cin >> 只读一个词 / 负下标"],
    think=[
        ("除了 26 元 int 表，还能用 8 个字符串查表。两种写法的比较次数、抄错风险、扩展到 100 个字符时的代价各是什么？",
         "26 元 int 表每查一个字符就是一次数组访问，O(1)；8 个字符串的表最坏要把 8 组全扫一遍、每组最多 4 个字符，正文给的数是每字符最多 32 次比较，"
         "n = 10⁶ 时约 3×10⁷ 次，仍然过。抄错风险上字符串表更低：abc、pqrs 这样的分组一眼能看出对不对，而 26 个数字里错一个很难自查。<br>"
         "扩到 100 个字符时，int 表要抄 100 个数、维护成本陡增；字符串表只要十几个串，明显更划算——表越大越该用结构化的表。"
         "常见错路是以为“数组访问一定更快所以永远选它”，忽略了手抄 26 个数字的出错概率。"),
        ("同样是 O(n) 扫描，为什么字符题常常边读边算就够，而不必先存整个串？什么情况下必须先存下来？",
         "因为字符题要的通常只是“当前字符 + 已有统计量”（计数、最大值、前一个字符），不需要回头访问，所以一遍 O(n)、O(1) 内存就够，边读边算。"
         "必须先存的情况只有三类：要回看（P1308 要比 <code>text[i..i+m-1]</code>、回文要首尾对扫）、要按原顺序输出、要多次查询（find/substr 或反复二分）。<br>"
         "常见错路是明明能边读边算却先开 10⁶ 的数组，多花 4MB、多扫一遍，还给“数组开小”留了机会；反过来，需要回看却硬要边读边算，就会写出根本没法比较的代码。"),
    ],
))

SEC.append(WALK(
    "用法 · 另一种建表：把键盘存成 8 个字符串",
    [P('同一道 <a href="https://www.luogu.com.cn/problem/P1765" target="_blank" rel="noopener">洛谷 P1765 手机</a> '
       '<span class="badge diff">普及-</span>（文本长 ≤ 200），改用 8 个键位字符串建表、<code>find</code> 查组内位置，省去手抄 26 个数字的出错风险（O(32n)）。')],
    [
        ("按数字键直接存 8 个字符串",
         [C(r'''// key[g]：数字键 g 上的字母，分组一眼可核对
string key[10] = {"", "", "abc", "def", "ghi", "jkl",
                  "mno", "pqrs", "tuv", "wxyz"};''', "8 个字符串建表")],
         [P("组内下标 + 1 即按键次数（如 <code>\"pqrs\"</code> 中 <code>'s'</code> 在下标 3 → 按 4 下），肉眼比 26 个数字好核对得多。")]),
        ("find 定位并用 string::npos 判未找到",
         [C(r'''int presses(char c) {
    for (int g = 2; g <= 9; ++g) {
        size_t p = key[g].find(c);
        if (p != string::npos) return (int)p + 1;
    }
    return 0;
}''', "查表函数")],
         [P("<code>find</code> 返回无符号 <code>size_t</code>，必须判 <code>!= string::npos</code>（写 <code>&lt; 0</code> 恒假）；空格调用前单独判 1 下。")]),
        ("完整程序：常数换可读性与低出错率",
         [C(r'''#include <bits/stdc++.h>
using namespace std;

string key[10] = {"", "", "abc", "def", "ghi", "jkl",
                  "mno", "pqrs", "tuv", "wxyz"};

int presses(char c) {
    for (int g = 2; g <= 9; ++g) {
        size_t p = key[g].find(c);
        if (p != string::npos) return (int)p + 1;
    }
    return 0;
}

int main() {
    string s;
    getline(cin, s);

    int ans = 0;
    for (char c : s)
        ans += (c == ' ') ? 1 : presses(c);

    cout << ans << "\n";                   // hello world → 25
    return 0;
}''', "完整代码：字符串表版")],
         [P("每字符最多 8×4 = 32 次比较，表越大时结构化字符串表比平铺数字表更不容易抄错。")]),
    ],
    [P("题型特征：分组 + 组内位置型字符映射；表小时 int 表 O(1) 最快，表大时字符串表 O(k) 更稳。"),
     P("常见坑：<code>find</code> 写成 <code>&gt;= 0</code> 判找到；遇到大写未先 <code>tolower</code>；空格直接喂进查表。")],
    cover="覆盖：8 个字符串建表 / find 与 npos / 建表取舍",
    tags=["模型：字符映射 / 字符串表", "O(32n)", "坑：npos 判断 / 空格单独处理"],
))

SEC.append(WARN("这一节最常见的 5 个错（附症状）", [
    "<b>WA，答案总是偏小</b>：用 <code>cin &gt;&gt; s</code> 读含空格的整行，只拿到第一个词，<code>s.size()</code> 永远等于词长。",
    "<b>WA，读到空串</b>：<code>cin &gt;&gt; n</code> 后直接 getline，读到残留换行。补 <code>cin.ignore();</code>。",
    "<b>RE 或答案是个天文数字</b>：大写字母、空格代进 <code>press[c - 'a']</code>，下标为负，访问到数组外。",
    "<b>TLE / RE</b>：<code>for (int i = s.size() - 1; i &gt;= 0; --i)</code>。s 为空时 size()-1 回绕成 1.8×10¹⁹，"
    "i 转 int 后变负，条件恒真，越界读到崩。先把 size 存进 int。",
    "<b>WA，字符串没变</b>：<code>for (char c : s) c = tolower(c);</code> 改的是副本，加 <code>&amp;</code>。",
]))

SEC.append(REPRO(
    "关掉本页，把上面的完整代码从头敲一遍，提交 P1765，AC 了再往下。",
    "改一改 ①：输入换成含大写的 <code>Hello World</code>，先猜答案再运行；然后加一行 "
    "<code>for (char &amp;c : s) c = tolower(c);</code>，看结果变不变。",
    "改一改 ②：题目改成“输出 2~9 每个数字键各被按了多少次”，用 <code>int cnt[10]</code> 边算边统计。",
    "改一改 ③：先读整数 n，再读 n 行文本求和。故意删掉 <code>cin.ignore()</code> 跑一次，亲眼看它读空。",
))

# ---------------------------------------------------------------- 数学补给
M = MATH("为什么大小写只差 32", [
    P("把三组区间写成二进制，规律立刻出来："),
    T(["字符", "十进制", "二进制", "区间长度"], [
        ["'0'", "48", "011 0000", "—"],
        ["'9'", "57", "011 1001", "10 个"],
        ["'A'", "65", "100 0001", "—"],
        ["'Z'", "90", "101 1010", "26 个"],
        ["'a'", "97", "110 0001", "—"],
        ["'z'", "122", "111 1010", "26 个"],
    ]),
    P("'A' 与 'a' 只差第 5 位（权重 32）：100 0001 对 110 0001。'Z' 与 'z' 同样只差这一位，"
      "所以字母在编码表里的相对位置完全一致，这才有 <code>'a' - 'A' = 32</code>。"),
    L(["<code>tolower(c)</code>：标准库，最清楚，推荐。",
       "<code>c | 32</code>：把第 5 位置 1。大写变小写，小写不变，但它<b>不检查</b>字符是不是字母。",
       "<code>c &amp; 32</code>：看第 5 位。'a' 得 32，'A' 得 0——但 '0' = 011 0000 也得 32，会被误判成小写。",
       "<code>c + 32</code>：只对大写成立，小写字母会跑出区间。"]),
    P("数字字符同理：'0' = 48 是区间起点，<code>c - '0'</code> 直接得 0~9；反过来写 <code>d + '0'</code>，"
      "别写 <code>d + 48</code>——前者与编码表无关，后者只在 ASCII 上成立。"),
    P("循环移位是同一套想法：<code>(c - 'a' + k) % 26 + 'a'</code> 把整数轴折成长度 26 的环，'z' 后一位自动回到 'a'。"
      "k 可能为负时要写 <code>((c - 'a' + k) % 26 + 26) % 26 + 'a'</code>，因为 C++ 的 % 对负数取余仍是负的。"),
])

CHECK = [
    "能默写三组 ASCII 区间的端点与长度（10 / 26 / 26），并说出 'a' - 'A' 等于多少。",
    "能写出“先读整数 n，再读一整行文本”的正确代码，并解释 cin.ignore() 为什么不能省。",
    "能说出 <code>for (char c : s)</code> 与 <code>for (char &amp;c : s)</code> 的区别，各举一个该用的场景。",
    "能解释 s 为空时 <code>s.size() - 1</code> 为什么会出事，并给出两种安全写法。",
    "能用 isalpha / isdigit / isspace 写出“一行里字母、数字、其他各多少个”。",
    "能不看资料写出 P1765 的完整代码并一次 AC。",
]

CH = CH(
    "统计单词数", "P1308", "普及-", "https://www.luogu.com.cn/problem/P1308",
    [P("给定一个单词和一篇文章，统计它作为<b>独立单词</b>出现了多少次，以及第一次出现的位置。"
       "匹配不区分大小写；若它只是一个更长单词的一部分（to 出现在 today 里），不算。"),
     P("输入格式：第 1 行一个只含字母的字符串，表示单词（长度不超过 10）；"
       "第 2 行一个只含字母和空格的字符串，表示文章（长度不超过 10<sup>6</sup>）。"),
     P("输出格式：一行。出现过则输出两个整数——出现次数与第一次出现的位置（文章第一个字符的位置记为 0）；"
       "从未出现则输出 -1。")],
    hint=["大小写不影响匹配。先把两行统一成同一种大小写，再讨论比较；想想这一步要不要改到原串上。",
          "一次“算作出现”要同时满足两件事：从这个位置起的若干字符完全相同，并且前后都不是单词的字母。",
          "位置从 0 开始数：文章第一个字符是位置 0，不是 1。"],
    idea=["用 getline 读两行：第 2 行含空格，cin &gt;&gt; 只能拿到第一个词。",
          "两串都转小写，之后只比较一种形式。",
          "枚举起点 i（0 ≤ i ≤ n-m），逐字符比较 text[i..i+m-1] 与 word[0..m-1]。",
          "全同后再查边界：左边是 i == 0 或 text[i-1] == ' '，右边是 i+m == n 或 text[i+m] == ' '。",
          "两边都满足才计数，第一次满足时记下 i。复杂度 O(n·m) ≤ 10⁷。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string word, text;
    getline(cin, word);          // 第 1 行：要查的单词
    getline(cin, text);          // 第 2 行：文章，含空格

    // 统一转小写。必须用引用，否则改的是副本，原串一点没动
    for (char &c : word) c = tolower(c);
    for (char &c : text) c = tolower(c);

    int n = (int)text.size(), m = (int)word.size();
    int cnt = 0, first = -1;     // first = -1 表示没出现，0 是合法位置

    for (int i = 0; i + m <= n; ++i) {       // i 是起点，保证 i+m-1 < n
        bool same = true;
        for (int j = 0; j < m; ++j)          // 手写比较，省一次子串拷贝
            if (text[i + j] != word[j]) { same = false; break; }
        if (!same) continue;

        // 完整单词：左边是开头或空格，右边是结尾或空格
        // || 的先后不能换：i == 0 时不能去访问 text[-1]
        bool leftOK  = (i == 0)     || (text[i - 1] == ' ');
        bool rightOK = (i + m == n) || (text[i + m] == ' ');

        if (leftOK && rightOK) {
            ++cnt;
            if (first == -1) first = i;      // 只记第一次
        }
    }

    if (cnt == 0) cout << -1 << "\n";
    else          cout << cnt << " " << first << "\n";
    return 0;
}''',
    explain=[
        ("getline(cin, word);", "第一行没有空格也用 getline，省掉“cin &gt;&gt; 之后要不要 ignore”的判断。"),
        ("for (char &c : word) c = tolower(c);", "引用绑定到原串元素才改得动；漏掉 &amp; 就全场 0 次。"),
        ("i + m <= n", "起点上限。写成 i &lt; n 会越界访问 text[i+m-1]。"),
        ("text[i + j] != word[j]", "逐字符比较，不同就立刻 break。"),
        ("(i == 0) || (text[i - 1] == ' ')", "短路求值：i 为 0 时右边不执行，不会访问 text[-1]。调换顺序就在第一个单词上越界。"),
        ("(i + m == n) || (text[i + m] == ' ')", "右边界。漏掉它，to 会把 today 开头的 to 也算一次。"),
        ("first == -1", "用 -1 表示“没出现”，因为位置 0 是合法的。"),
    ],
    pitfalls=[
        "用 <code>cin &gt;&gt; text</code> 读文章，只拿到第一个词，答案几乎是 0。",
        "转小写忘写 <code>&amp;</code>，word 仍是大写，任何输入都匹配不上，输出 -1。",
        "先写 text[i-1] 再判 i == 0，下标 -1 越界读，拿到随机值。",
        "只判左边界不判右边界：文章 “today to” 会把 today 开头的 to 也算一次。",
        "位置从 1 数起，答案整体差 1。",
    ],
    sample="输入：\nTo\nto be or not to be is a question\n输出：\n2 0",
)

LESSONS = [LESSON(
    29, "字符与字符串基础",
    "把 char 当整数、把 string 当数组：掌握 ASCII 三组连续区间、getline 与 cin.ignore 的配合、"
    "cctype 工具箱，以及范围 for 中引用与非引用的差别。",
    55, ["ASCII", "getline", "cctype"], "入门",
    SEC, math=M, check=CHECK, challenge=CH,
    refs=["《算法竞赛入门笔记》第 3 章：字符与字符串",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》：把字符当整数看",
          "洛谷 P1765、P1308 题解区的高赞思路"],
)]
