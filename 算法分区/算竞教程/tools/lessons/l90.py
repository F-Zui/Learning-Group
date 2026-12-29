# -*- coding: utf-8 -*-
"""第 90 节 · STL 关联容器与 bitset"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# 1. 本节概述
SEC.append(P(
    "前面学过的 <code>vector</code>、<code>stack</code>、<code>queue</code> 属于序列容器；当题目需要动态增删元素并快速查前驱/后继、"
    "把字符串或大整数映射到值，或者批量对布尔状态做集合并/交/平移时，线性结构不再够用。"
    "本节按三个主题依次闭环：<b>① 有序集合 <code>set / multiset</code></b>（红黑树 O(log n) 查前驱后继）；"
    "<b>② 键值映射 <code>map</code></b>（防隐式插入的安全查删）；<b>③ 压位容器 <code>bitset</code></b>（64 位字级并行加速 0/1 背包）。"
))
SEC.append(Q(
    "红黑树把动态有序集合操作压到 O(log n)；bitset 把布尔集合运算压到 O(V / 64)。"
    "选容器前先问两句：需不需要动态有序？能不能压成 0/1 位运算？"
))
SEC.append(DIAG("steps", cap="本节容器选型三步决策路径", items=[
    "动态维护有序集合、查前驱后继 → set / multiset",
    "大值域或字符串键值映射 → map（务必用 find 判存在）",
    "布尔可行性 DP 或集合交并 → bitset 64 位字级并行加速",
]))
SEC.append(T(
    ["容器", "底层结构", "元素特点", "高频操作与复杂度", "典型用途"],
    [
        ["<code>set&lt;T&gt;</code>", "红黑树", "升序、自动去重", "插入/删除/查找/<code>lower_bound</code> 均 <code>O(log n)</code>", "动态维护有序集合、查前驱后继"],
        ["<code>multiset&lt;T&gt;</code>", "红黑树", "升序、允许重复", "同 <code>set</code>；<code>count(x)</code> 为 <code>O(log n + k)</code>", "动态维护可重集合、滑动窗口有序维护"],
        ["<code>map&lt;K, V&gt;</code>", "红黑树", "按键升序、键唯一", "按键查找/增删 <code>O(log n)</code>", "大值域映射、字符串统计、离散桶"],
        ["<code>bitset&lt;N&gt;</code>", "定长位数组", "编译期定长 <code>N</code> 位", "位运算 <code>| &amp; ^ &lt;&lt; &gt;&gt;</code> 与 <code>count()</code> 为 <code>O(N / 64)</code>", "0/1 背包加速、图传递闭包、集合交并"],
    ],
))

# 2. 主题一：set / multiset
SEC.append(INTRO(
    "set / multiset：基于红黑树的动态有序集合",
    what=[P("底层为自平衡二叉搜索树（红黑树），中序遍历天然严格升序，树高恒不超过 <code>2 log2(n + 1)</code>。"
            "<code>set</code> 自动去重，<code>multiset</code> 允许同一值出现多次；两者均提供双向迭代器（仅支持 <code>++ / -- / prev / next</code>，不支持 <code>it + k</code>）。")],
    can=[L(["O(log n) 插入、删除、查找元素，以及通过成员函数 <code>s.lower_bound(x)</code> 查前驱与后继；",
            "O(1) 访问全局最小 <code>*s.begin()</code> 与全局最大 <code>*s.rbegin()</code>；",
            "<code>set::insert(x).second</code> 一次红黑树查找同时完成判重与插入。"])],
    frame=[C(r'''const long long INF = 4e18;
set<long long> s = {-INF, INF};       // 左右哨兵免去 begin/end 判空
s.insert(x);                          // O(log n) 插入（返回值 .second 判重）
auto it = s.lower_bound(x);           // 首个 >= x 的迭代器（必须用成员函数！）
auto pre = prev(it);                  // 严格 < x 的最大元素（前驱）
// multiset 删单份：
auto mit = ms.find(x);
if (mit != ms.end()) ms.erase(mit);   // 传迭代器仅删 1 份，传值会全清''', "set / multiset 最小操作框架"),
           T(["接口", "作用与避坑要点"], [
               ["s.lower_bound(x) / upper_bound(x)", "严格 O(log n) 沿树下降；<b>绝不能调全局 <code>std::lower_bound</code></b>（退化为 O(n) TLE）。"],
               ["ms.erase(val) vs ms.erase(it)", "<code>multiset</code> 传值会清空全部等于 <code>val</code> 的副本；删单份必须先 <code>find</code> 判非 <code>end()</code> 再 <code>erase(it)</code>。"],
               ["s.insert(x).second", "返回 <code>bool</code>，<code>false</code> 表示元素已存在，免去二次查找。"],
           ]),
           DIAG("btree", cap="set 内部红黑树结构：中序遍历即升序 {10, 20, 30, 40, 50, 70}",
                root={"t": "30", "kids": [
                    {"t": "20", "kids": [{"t": "10"}]},
                    {"t": "50", "kids": [{"t": "40"}, {"t": "70"}]},
                ]},
                note="每次比较只需沿根向下走一条 O(log n) 路径，无需搬移任何其他节点")],
    cover="覆盖：set / multiset 概念、接口与红黑树结构",
    think=[
        ("既然 set 是有序的，为什么不能用 s.lower_bound(x) - s.begin() 在 O(log n) 内求 x 的排名？",
         "结论：编译直接报错，即使改用 std::distance(s.begin(), it) 复杂度也是 O(n) 而非 O(log n)。"
         "理由：STL 标准红黑树节点不维护子树大小 sz，无法跳过整棵子树计数，只能通过双向迭代器逐个步进。"
         "常见错路：把 vector 的下标减法习惯带到 set 上，或用 distance 导致 TLE；需要动态查排名或第 k 小应使用权值树状数组、平衡树或 pb_ds。"),
    ],
))

SEC.append(DERIVE(
    "成员二分、哨兵边界与 multiset 删单份的底层原理",
    [P("同样是做二分，为何在 <code>set</code> 上调全局 <code>std::lower_bound</code> 会 TLE？"
       "查前驱后继如何一次性消灭 <code>begin / end</code> 越界分支？<code>multiset</code> 删单个副本为何必须传迭代器？")],
    [("第一步：双向迭代器导致全局 std::lower_bound 退化为 O(n)",
      [P("红黑树节点在内存中分散存放，只能提供双向迭代器。全局 <code>std::lower_bound(s.begin(), s.end(), x)</code> "
         "每次找中点都会调用 <code>std::advance</code> 逐个 <code>++</code>，单次退化为 O(n)；"
         "而成员函数 <code>s.lower_bound(x)</code> 直接从根沿树枝向下二分，严格 O(log n)。"),
       C("auto it = s.lower_bound(x);   // O(log n)，沿红黑树下降\n"
         "// 错：lower_bound(s.begin(), s.end(), x) 是 O(n)！", "正确 vs 错误二分")],
      [P("验证：<code>n = 10^5</code> 做 <code>10^5</code> 次查询，全局版需约 <code>5e9</code> 次步进直接 TLE，成员版仅约 <code>1.7e6</code> 次比较。")]),
     ("第二步：用 ±INF 哨兵统一前驱与后继",
      [P("<code>it = s.lower_bound(x)</code> 指向首个 <code>&gt;= x</code> 的元素，<code>prev(it)</code> 为严格小于 <code>x</code> 的最大元素。"
         "提前插入足够远的 <code>-INF</code> 与 <code>+INF</code>（如 <code>±4e18</code>），确保非空时 <code>it</code> 与 <code>prev(it)</code> 永不越界，且真实差值恒小于到哨兵的距离。")],
      [P("验证：集合 <code>{-INF, 10, 30, 50, +INF}</code> 查 <code>35</code> 得 <code>*it = 50</code>、<code>*prev(it) = 30</code>；判仓库空只需查 <code>s.size() == 2</code>。")]),
     ("第三步：multiset 按值删与按迭代器删的区别",
      [P("<code>ms.erase(val)</code> 删除所有等于 <code>val</code> 的副本（复杂度 O(log n + 副本数)），"
         "而 <code>ms.erase(it)</code> 仅删 <code>it</code> 指向的单个节点（严格 O(log n)）。"),
       DIAG("compare", cap="multiset 删单个元素：erase(val) vs erase(it)",
            left=("ms.erase(val)（按值删除）", [
                "删除全部等于 val 的副本",
                "若集合中有 {5, 5, 5}，一次清空全部 3 个 5",
                "复杂度 O(log n + 出现次数)",
            ]),
            right=("ms.erase(it)（按迭代器删除）", [
                "先 auto it = ms.find(val)",
                "判 it != ms.end() 后执行 ms.erase(it)",
                "只删 1 个副本，剩余 {5, 5}，严格 O(log n)",
            ]))],
      [P("验证：对 <code>ms.end()</code> 调 <code>erase(it)</code> 是未定义行为（RE），因此删前必须判 <code>it != ms.end()</code>。")])],
    [P("使用 <code>set / multiset</code> 牢记三条铁律：① 二分必用成员 <code>s.lower_bound(x)</code>；"
       "② 哨兵 <code>±4e18</code> 消除前驱后继越界；③ <code>multiset</code> 删单份必先 <code>find</code> 判非空再 <code>erase(it)</code>。")],
    cover="覆盖：双向迭代器 / 成员二分 / 哨兵与 multiset 删除",
))

SEC.append(WALK(
    "木材仓库：用 set 动态维护有序库存并查最近长度",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5250" target="_blank" rel="noopener">洛谷 P5250 【深基17.例5】木材仓库</a> <span class="badge diff">普及-</span> —— '
       '支持 <code>m &lt;= 10^5</code> 次操作：<code>1 len</code> 进货（<code>1 &lt;= len &lt;= 10^9</code>，已有则输 <code>Already Exist</code>）；<code>2 len</code> 取出最接近 <code>len</code> 的木材并删除（同距取短，空库输 <code>Empty</code>）。'),
     C("输入：7 / 1 1 / 1 5 / 1 3 / 2 3 / 2 3 / 2 3 / 2 3\n输出：3 / 1 / 5 / Empty", "样例")],
    [("① 定义 set 与 ±4e18 哨兵",
      [C("const long long INF = 4e18;\n"
         "set<long long> s;\n"
         "s.insert(-INF);\n"
         "s.insert(INF);", "初始化带哨兵的 set")],
      [P("哨兵取 <code>4e18</code> 保证真实差值（≤ 10<sup>9</sup>）永远小于到哨兵的距离；判断空库用 <code>s.size() == 2</code>。")]),
     ("② 进货判重与出货查前驱后继",
      [C("if (op == 1) {\n"
         "    if (!s.insert(len).second) cout << \"Already Exist\\n\";\n"
         "} else if (s.size() == 2) {\n"
         "    cout << \"Empty\\n\";\n"
         "} else {\n"
         "    auto it = s.lower_bound(len), pre = prev(it);\n"
         "    if (len - *pre <= *it - len) { cout << *pre << '\\n'; s.erase(pre); }\n"
         "    else { cout << *it << '\\n'; s.erase(it); }\n"
         "}", "进货与出货核心逻辑"),
       DIAG("flow", cap="木材仓库出货查询前驱与后继流程图", items=[
           "读入 op = 2 与目标长度 len",
           {"q": "s.size() == 2（仓库无真实木材）？", "yes": "输出 Empty 并跳过本步", "no": "继续定位"},
           {"c": "auto it = s.lower_bound(len); auto pre = prev(it);", "t": "O(log n) 定位不小于 len 的最小者与严格小于 len 的最大者"},
           {"q": "len - *pre <= *it - len？", "yes": "输出 *pre 并 s.erase(pre)（相等也取较短）", "no": "输出 *it 并 s.erase(it)"},
       ])],
      [P("若恰好存在 <code>len</code>，则 <code>*it - len == 0 &lt; len - *pre</code>，自动走 <code>else</code> 分支取出 <code>*it</code>，无需特判；同距取较短故判断用 <code>&lt;=</code>。")]),
     ("③ 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const long long INF = 4e18;
    set<long long> s;
    s.insert(-INF);
    s.insert(INF);

    int m;
    if (!(cin >> m)) return 0;
    while (m--) {
        int op;
        long long len;
        cin >> op >> len;
        if (op == 1) {
            if (!s.insert(len).second) {
                cout << "Already Exist\n";
            }
        } else {
            if (s.size() == 2) {
                cout << "Empty\n";
            } else {
                auto it = s.lower_bound(len);
                auto pre = prev(it);
                if (len - *pre <= *it - len) {
                    cout << *pre << '\n';
                    s.erase(pre);
                } else {
                    cout << *it << '\n';
                    s.erase(it);
                }
            }
        }
    }
    return 0;
}''', "洛谷 P5250 完整代码（C++17）")],
      [P("每次操作均为 O(log m)，总复杂度 O(m log m)，空间 O(m)。")])],
    [P("<b>看到什么想到它</b>：动态增删 + 查与 x 最接近的值 / 前驱 / 后继 → <code>set / multiset</code> 配 <code>±4e18</code> 哨兵。"),
     P("<b>复杂度</b>：O(m log m)。常见坑：哨兵选太小致差值误判、用全局 <code>std::lower_bound</code> TLE、忘判空库。")],
    cover="覆盖：洛谷 P5250 / set 前驱后继与哨兵写法",
    tags=["模型：动态前驱后继", "O(m log m)", "坑：哨兵距离溢出与判空"],
    think=[
        ("如果不放 -INF / +INF 哨兵，自己写判空逻辑最容易漏掉哪种情况？",
         "结论：最容易在 it == s.end() 时直接解引用 *it，或在 it == s.begin() 时执行 prev(it) 导致未定义行为（RE）。"
         "理由：当 len 大于集合中所有元素时 lower_bound 返回尾后迭代器 s.end()，不能取 *it；当 len 小于等于最小元素时 it == s.begin()，不能再往前移。"
         "常见错路：只判了 it == s.end() 却忘了判 it == s.begin()；加上足够远的 -INF / +INF 哨兵（并用 long long 防相减溢出）可以彻底消灭这两类分支。"),
    ],
))

# 3. 主题二：map 键值映射
SEC.append(INTRO(
    "map：按键升序的动态键值映射表",
    what=[P("<code>map&lt;K, V&gt;</code> 底层同样是红黑树，存储键唯一的 <code>(key, value)</code> 键值对，并按 <code>key</code> 升序排列。"
            "键可以是大整数、<code>string</code> 或 <code>pair</code>。")],
    can=[L(["O(log n)（键为长 L 的字符串时 O(L log n)）完成按键插入、覆盖、查找与删除；",
            "配合 C++17 结构化绑定 <code>for (const auto&amp; [k, v] : mp)</code> 按键升序遍历全表。"])],
    frame=[C(r'''map<string, int> mp;
mp[name] = score;                          // 覆盖写入：不存在则新建
auto it = mp.find(name);                   // 安全查删：绝不产生多余空节点
if (it != mp.end()) { int v = it->second; mp.erase(it); }
for (const auto& [k, v] : mp) { /* 按键升序遍历 */ }''', "map 安全读写与遍历框架"),
           T(["操作", "行为与避坑要点"], [
               ["mp[k] = v", "覆盖或插入；<b>仅用于明确要写入时</b>，切勿用 <code>mp[k] == 0</code> 判键是否存在。"],
               ["mp.find(k)", "查存在与取值合二为一，返回迭代器；不存在时等于 <code>mp.end()</code>，不污染 <code>mp.size()</code>。"],
               ["mp.erase(it)", "拿到 <code>find</code> 迭代器后直接 <code>erase(it)</code>，省去二次红黑树查找与字符串比较。"],
           ])],
    cover="覆盖：map 概念 / find 与 operator[] 规范",
    think=[
        ("为什么在 map 查询键 k 是否存在时，不要直接写 if (mp[k] == 0)？",
         "结论：mp[k] 在键 k 不存在时会自动插入一条 (k, 0) 的新记录，既破坏 mp.size() 又可能爆内存或把「不存在」和「值本来就是 0」混为一谈。"
         "理由：operator[] 返回值引用，若红黑树里找不到 k 就必须先构造默认节点才能返回引用。"
         "常见错路：先用 mp[k] 判存在再输出 mp.size() 导致数量虚增；正确写法是始终用 mp.find(k) != mp.end() 或 mp.count(k)。"),
    ],
))

SEC.append(WALK(
    "用法 · map 键值映射：安全增删查改而不触发隐式插入",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P5266" target="_blank" rel="noopener">洛谷 P5266 【深基17.例6】学籍管理</a> <span class="badge diff">普及-</span> —— '
       '对学生姓名→成绩表执行 <code>n &lt;= 10^5</code> 次操作：插入/更新、查询、删除、查总人数（<code>mp.size()</code>）。'),
     C("输入：5 / 1 lxl 10 / 2 lxl / 3 lxl / 2 lxl / 4\n输出：OK / 10 / Deleted successfully / Not found / 0", "样例")],
    [("① 写入用下标，查删必先 find",
      [C("auto it = mp.find(name);\n"
         "if (it == mp.end()) cout << \"Not found\\n\";\n"
         "else cout << it->second << '\\n';", "安全查询，不产生多余节点")],
      [P("操作 1 直接 <code>mp[name] = score</code> 即可；操作 2、3 必须先 <code>find</code> 定位，操作 3 直接 <code>mp.erase(it)</code> 避免二次查找。")]),
     ("② C++17 结构化绑定按键升序遍历",
      [C("for (const auto& [name, score] : mp) {\n"
         "    // name 按字典序严格递增\n"
         "}", "C++17 遍历 map 写法")],
      [P("使用 <code>const auto&amp;</code> 避免循环中反复拷贝 <code>string</code>。")]),
     ("③ 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    map<string, int> mp;
    while (n--) {
        int op;
        cin >> op;
        if (op == 1) {
            string name;
            int score;
            cin >> name >> score;
            mp[name] = score;
            cout << "OK\n";
        } else if (op == 2) {
            string name;
            cin >> name;
            auto it = mp.find(name);
            if (it == mp.end()) cout << "Not found\n";
            else cout << it->second << '\n';
        } else if (op == 3) {
            string name;
            cin >> name;
            auto it = mp.find(name);
            if (it == mp.end()) cout << "Not found\n";
            else {
                mp.erase(it);
                cout << "Deleted successfully\n";
            }
        } else {
            cout << mp.size() << '\n';
        }
    }
    return 0;
}''', "洛谷 P5266 完整代码（C++17）")],
      [P("字符串最大长度 L ≤ 20、n ≤ 10⁵ 时总时间 O(n L log n)，轻松 100 ms 内通过。")])],
    [P("<b>看到什么想到它</b>：字符串/大整数/pair 键值映射且要求有序或防卡哈希 → <code>map</code>；无有序要求且不担心卡哈希可换 <code>unordered_map</code>（第 91 节）。"),
     P("<b>复杂度</b>：O(n L log n)。常见坑：用 <code>mp[k]</code> 判存在污染 <code>size()</code>、忽略字符串比较系数 L。")],
    cover="覆盖：map 键值映射 / find 与 erase 规范 / 洛谷 P5266",
    tags=["模型：键值映射表", "O(n L log n)", "坑：mp[k] 隐式插入"],
    think=[
        ("map 的单次查找真的是 O(log n) 吗？当键是长度为 L 的 string 时复杂度怎么算？",
         "结论：不是纯 O(log n)，而是 O(L log n)。"
         "理由：红黑树高度为 O(log n)，每次节点比较都要对两个 string 做字典序对比，最坏需比较 O(L) 个字符（例如大量共享长前缀的字符串）。"
         "常见错路：只看 n <= 10^5 却忽略了单个字符串长达 10^4，把大串直接当 map 的键导致 TLE；长串应先做双哈希或建 Trie 再映射。"),
    ],
))

# 4. 主题三：bitset 64 位字级并行加速
SEC.append(INTRO(
    "bitset：编译期定长的 64 位压位数组",
    what=[P("<code>bitset&lt;N&gt;</code> 底层是长度为 <code>ceil(N / 64)</code> 的 <code>uint64_t</code> 数组，把 64 个 0/1 状态压进一个机器字；"
            "模板参数 <code>N</code> 必须是<b>编译期常量</b>。")],
    can=[L(["O(N / 64) 整串执行按位与/或/异或/移位（<code>&amp; | ^ &lt;&lt; &gt;&gt;</code>）与 <code>count()</code> 硬件 popcount；",
            "把 0/1 背包可行性 DP、有向图传递闭包（Floyd）、集合交并的时间与空间同时除以常数 64。"])],
    frame=[C(r'''const int MAXV = 2005;
bitset<MAXV> f;
f[0] = 1;                  // 初始仅重量 0 可达
f |= (f << w);             // 一行完成整层 0/1 背包转移，O(MAXV / 64)
int ways = f.count() - 1;  // 统计 1 的个数（减去重量 0）''', "bitset 最小背包框架"),
           T(["高频操作", "作用与复杂度"], [
               ["f[i] / f.set(i) / f.reset(i)", "读写/置 1/清 0 第 i 位，O(1)。"],
               ["f |= (f &lt;&lt; w)", "整串平移并按位或，O(N / 64) 替代整层 0/1 背包循环。"],
               ["f.count() / f.any() / f.none()", "统计 1 的个数 / 判非空，O(N / 64)（调用硬件 popcount）。"],
               ["f._Find_first() / _Find_next(p)", "GCC 扩展：按 64 位整块跳过 0，快速遍历所有为 1 的下标。"],
           ]),
           DIAG("array", cap="bitset<256> 底层内存布局：256 位仅占 4 个 64 位字（32 字节）",
                cells=["Word 0 (0..63)", "Word 1 (64..127)", "Word 2 (128..191)", "Word 3 (192..255)"],
                idx=True, hl=[0, 1], marks={0: "f |= (f << w)", 3: "单次仅 4 次字运算"},
                note="原本需要循环 256 次的 bool 更新，现在 4 条 64 位 CPU 指令即可完成")],
    cover="覆盖：bitset 内存布局 / 64 位压位接口",
))

SEC.append(DERIVE(
    "bitset 为什么能把 0/1 集合与背包 DP 加速 64 倍",
    [P("用 <code>bool f[2005]</code> 做 0/1 背包可行性判定，每件物品都要循环 <code>j = V .. w</code> 逐字节读写 O(V)；"
       "外层再叠枚举或大批物品时总操作达 10<sup>9</sup> 级会 TLE，如何利用 CPU 字宽把常数压低 64 倍？")],
    [("第一步：64 个布尔位打包进一个 uint64_t",
      [P("单个 <code>bool</code> 占 1 字节浪费 7/8 空间，而 64 位 CPU 一条位运算指令可同时处理 64 个比特。"
         "<code>bitset&lt;N&gt;</code> 令时间操作数除以 64、内存体积缩小 8 倍，极大提升 L1 缓存命中率。")],
      [P("验证：<code>N = 64000</code> 时仅占 <code>8 KB</code> 内存，一次整体按位或只需 <code>1000</code> 次字运算。")]),
     ("第二步：左移按位或一行替代整层 0/1 背包循环",
      [P("若第 <code>j</code> 位为 1 表示重量 <code>j</code> 可凑出，加入重 <code>w</code> 的物品使每个可达 <code>j</code> 派生出 <code>j + w</code>——"
         "在位串上就是整体左移 <code>w</code> 位再与原串按位或：<code>f |= (f &lt;&lt; w);</code>。"),
       C("bitset<2005> f;\nf[0] = 1;\nf |= (f << w);   // 等价于倒序循环 f[j] |= f[j - w]", "一行完成一层 0/1 背包")],
      [P("验证：<code>f = 00001</code>（仅 0）放入 <code>w = 2</code> 得 <code>00101</code>（0, 2）；再放 <code>w = 3</code> 得 <code>11101</code>（0, 2, 3, 5），天然避免同一物品被重复使用。")])],
    [P("凡状态为布尔可达性且转移为固定偏移平移或集合交并，均可改用 <code>bitset&lt;N&gt;</code> 将时空同时压至 O(N / 64)。")],
    cover="覆盖：bitset 64 位压位 / 0-1 背包位运算加速",
    think=[
        ("为什么 f |= (f << w) 天然对应 0/1 背包（每个物品只用一次）而不是完全背包？",
         "结论：因为 f << w 读取的是转移前的整份快照，产生的新位不会在本条语句内再次被左移。"
         "理由：语句 f |= (f << w) 先计算右值临时位串 f << w，再与原 f 逐字按位或，等价于 0/1 背包的倒序更新。"
         "常见错路：想用 bitset 做完全背包却只写了一次 f |= (f << w)；若做完全背包或多重背包，需配合二进制拆分把数量拆成 1, 2, 4, ... 次位移。"),
    ],
))

SEC.append(WALK(
    "用法 · bitset 加速 0/1 背包：枚举子集 + 位运算统计可达重量",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1441" target="_blank" rel="noopener">洛谷 P1441 砝码称重</a> <span class="badge diff">普及/提高-</span> —— '
       '有 <code>n &lt;= 20</code> 个砝码（<code>a[i] &lt;= 100</code>），精确丢弃 <code>m</code> 个（<code>m &lt;= 4, m &lt; n</code>），求剩余砝码放同侧最多能称出多少种不同正整数重量。'),
     C("输入：3 1 / 1 2 2\n输出：3   （去一个 2，剩 1,2 可称出 1,2,3）", "样例")],
    [("① 估算位长上界并定长声明 bitset<2005>",
      [C("const int MAXV = 2005;\nbitset<MAXV> init;\ninit[0] = 1;", "编译期定长 bitset")],
      [P("最大总重 <code>20 * 100 = 2000</code>，模板参数必须为编译期常量故开 <code>2005</code> 覆盖 <code>0..2000</code>，不能写 <code>bitset&lt;sum + 1&gt;</code>。")]),
     ("② DFS 剪枝枚举丢弃砝码，边递归边滚动传递 bitset",
      [C("void dfs(int idx, int dropped, const bitset<2005>& cur) {\n"
         "    if (n - idx < m - dropped) return; // 剩余不够丢，剪枝\n"
         "    if (idx == n) {\n"
         "        ans = max(ans, (int)cur.count() - 1); // 减去重量 0\n"
         "        return;\n"
         "    }\n"
         "    if (dropped < m) dfs(idx + 1, dropped + 1, cur);\n"
         "    dfs(idx + 1, dropped, cur | (cur << a[idx]));\n"
         "}", "DFS 剪枝 + bitset 滚动转移")],
      [P("保留第 <code>idx</code> 个时直接传递 <code>cur | (cur &lt;&lt; a[idx])</code>，省去叶子处重跑背包循环；答案必须减 1 排除 <code>cur[0]</code>（重量 0）。")]),
     ("③ 完整可编译程序（C++17）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int n, m, ans;
int a[25];

void dfs(int idx, int dropped, const bitset<2005>& cur) {
    if (n - idx < m - dropped) return;
    if (idx == n) {
        ans = max(ans, (int)cur.count() - 1);
        return;
    }
    if (dropped < m) {
        dfs(idx + 1, dropped + 1, cur);
    }
    dfs(idx + 1, dropped, cur | (cur << a[idx]));
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n >> m)) return 0;
    for (int i = 0; i < n; ++i) cin >> a[i];

    bitset<2005> init;
    init[0] = 1;
    dfs(0, 0, init);
    cout << ans << '\n';
    return 0;
}''', "洛谷 P1441 完整代码（C++17）")],
      [P("组合数最多 C(20, 4) = 4845，每次操作仅约 32 个 64 位字，总运算量约 10⁶ 级，栈空间不足 6 KB，实测数毫秒通过。")])],
    [P("<b>看到什么想到它</b>：0/1 背包可行性、子集和判定、Floyd 传递闭包（<code>f[i] |= f[k]</code>）、集合交集计数（<code>(a &amp; b).count()</code>）→ <code>bitset</code> 64 倍加速。"),
     P("<b>复杂度</b>：O(C(n, m) · V / 64)。常见坑：位数不够或用运行期变量作模板参数、统计正重量忘减 <code>f[0]</code>。")],
    cover="覆盖：bitset 位运算背包 / DFS 剪枝 / 洛谷 P1441",
    tags=["模型：bitset 背包加速", "O(C(n,m) V / 64)", "坑：忘记减去重量 0"],
    think=[
        ("如果在 P1441 中题目改成砝码可以放在天平左右任意一侧（即允许做减法），bitset 还能一行转移吗？",
         "结论：可以，只需多加一次右移或偏移量，写成 cur |= (cur << w) | (cur >> w)（带偏移量 2000）即可。"
         "理由：把重量 0 映射到下标 BASE = 2000，放右侧等价于下标 +w（左移 w），放左侧等价于下标 -w（右移 w），不放保持不变。"
         "常见错路：没设偏移量直接写 cur >> w，导致负重量被移出低位丢弃，漏算如「先放 -1 再放 +3 凑出 2」这类中间出现负值的过程。"),
    ],
))

# 5. 易错与复现
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：在 <code>set</code> / <code>multiset</code> 上调用全局 <code>std::lower_bound(s.begin(), s.end(), x)</code>。</b>双向迭代器步进会退化成 <code>O(n)</code> 直接 TLE，必须写成成员函数 <code>s.lower_bound(x)</code>。",
    "<b>错 2：对 <code>multiset</code> 用 <code>ms.erase(x)</code> 想删一个元素。</b>按值删除会把所有等于 <code>x</code> 的副本全部清光；删单个副本必须 <code>auto it = ms.find(x); if (it != ms.end()) ms.erase(it);</code>。",
    "<b>错 3：用 <code>mp[k]</code> 判断键是否存在。</b>只要 <code>k</code> 不在 <code>map</code> 里就会隐式插入默认值节点，污染 <code>mp.size()</code> 并拖慢后续操作，查询存在性务必用 <code>mp.find(k)</code> 或 <code>mp.count(k)</code>。",
    "<b>错 4：<code>bitset</code> 位数不够或用变量定义长度。</b>模板参数 <code>N</code> 必须编译期确定，且要覆盖最大可能值域 <code>+ 1</code>（0 下标别漏）；统计正重量时别忘记排除 <code>f[0]</code>。",
]))

SEC.append(REPRO(
    "关掉页面独立默写 P5250（带哨兵 <code>set</code> 查前驱后继）与 P1441（<code>bitset</code> 背包），对照编译运行通过样例。",
    "刻意把 P5250 的 <code>s.lower_bound(len)</code> 改成全局 <code>lower_bound(s.begin(), s.end(), len)</code>，在 <code>m = 10^5</code> 随机数据上测时间差，直观感受 <code>O(log n)</code> 与 <code>O(n)</code> 的差距。",
))

# 8. 数学补给
M = MATH("红黑树高度上界与 bitset 的时空折算", [
    P("红黑树满足「任意节点到其所有空叶子路径上的黑节点数相同（黑高 <code>bh</code>），且红节点不能连续」。"
      "因此一棵黑高为 <code>bh</code> 的红黑树至少包含 <code>2^bh - 1</code> 个内部节点，由此推出 <code>bh &lt;= log2(n + 1)</code>；"
      "又因为路径上红节点至多占一半，整棵树最大高度严格满足 <code>h &lt;= 2 log2(n + 1)</code>。"
      "当 <code>n = 10^6</code> 时，树高不超过 <code>40</code>，保证了最坏情况下的严格 <code>O(log n)</code>，不会出现普通 BST 退化成链的问题。"),
    P("空间估算方面，64 位系统下 GCC 的 <code>std::set&lt;int&gt;</code> 每个节点含 1 个颜色字、3 个指针（父/左/右）与 1 个数据字段，加上堆分配器对齐约占 <b>40~48 字节</b>；"
      "插入 <code>10^6</code> 个元素约占 <code>48 MB</code>，因此在内存紧张的题目中要留意节点常数。"
      "相比之下，<code>bitset&lt;N&gt;</code> 仅占 <code>ceil(N / 64) * 8</code> 字节：<code>N = 10^6</code> 仅需 <code>125 KB</code>，空间开销不到 <code>set</code> 的千分之三。"),
])

# 9. 自测清单
CHECK = [
    "能不看代码写出带哨兵的 set 前驱/后继查询，并解释为什么哨兵要取 4e18。",
    "能分清 set::lower_bound 与 std::lower_bound、multiset::erase(val) 与 erase(it)、map[k] 与 map.find(k) 三组高频坑。",
    "能判断哪些 DP 或集合问题可以用 bitset 压缩，并正确估算其时间 O(操作数 * V / 64) 与空间占用。",
]

# 10. 挑战题 1：P2234 营业额统计
CH1 = CH(
    "[HNOI2002] 营业额统计", "P2234", "普及/提高-", "https://www.luogu.com.cn/problem/P2234",
    [P("记录某公司连续 <code>n</code> 天（<code>n &lt;= 32767</code>）的营业额 <code>a[1..n]</code>（<code>|a[i]| &lt;= 10^6</code>）。"
       "第 1 天的最小波动值为 <code>a[1]</code>；第 <code>i</code> 天（<code>i &gt;= 2</code>）的最小波动值定义为 <code>min_{1 &lt;= j &lt; i} |a[i] - a[j]|</code>。"
       "求这 <code>n</code> 天最小波动值之和。")],
    sample="输入：\n6\n5\n1\n2\n5\n4\n6\n\n输出：\n12",
    hint=[
        "第 i 天要找的其实就是前面所有营业额中，最接近 a[i] 的那个数。",
        "如果前面已经出现过相同的营业额，最小波动值直接为 0，所以用 set（自动去重）就完全足够，无需 multiset。",
    ],
    idea=[
        "维护一个 <code>set&lt;long long&gt;</code> 保存前 <code>i - 1</code> 天出现过的所有营业额，预先插入 <code>-INF</code> 和 <code>+INF</code> 哨兵。",
        "第 1 天直接把 <code>a[1]</code> 加入答案并插入集合；从第 2 天起，用 <code>it = s.lower_bound(x)</code> 定位首个 <code>&gt;= x</code> 的值，前驱为 <code>prev(it)</code>。",
        "当日波动值为 <code>min(*it - x, x - *pre)</code>，累加进答案后把 <code>x</code> 插入集合。总时间复杂度 <code>O(n log n)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;

    const long long INF = 4e18;
    set<long long> s;
    s.insert(-INF);
    s.insert(INF);

    long long ans = 0;
    for (int i = 1; i <= n; ++i) {
        long long x;
        cin >> x;
        if (i == 1) {
            ans += x;
        } else {
            auto it = s.lower_bound(x);
            auto pre = prev(it);
            ans += min(*it - x, x - *pre);
        }
        s.insert(x);
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("set<long long> s; s.insert(-INF); s.insert(INF);", "加入极大极小哨兵，使每次 lower_bound 与 prev(it) 都免判空。"),
        ("if (i == 1) ans += x;", "按题意第 1 天波动值直接是 a[1] 本身（注意题面未取绝对值，但首日一般非负）。"),
        ("ans += min(*it - x, x - *pre);", "若 x 已存在，则 *it == x，差值自然为 0，无需特判。"),
    ],
    pitfalls=[
        "部分评测数据存在负营业额，若哨兵选 0 或太小的正数会出错，必须用 long long 哨兵 ±4e18。",
        "累加和 ans 虽在 int 边缘，但加上差值运算建议统一使用 long long 防溢出。",
    ],
)

# 11. 挑战题 2：P3879 阅读理解（map + bitset 联合应用）
CH2 = CH(
    "[TJOI2010] 阅读理解", "P3879", "普及/提高-", "https://www.luogu.com.cn/problem/P3879",
    [P("给定 <code>N</code> 篇短文（<code>N &lt;= 1000</code>），第 <code>i</code> 篇包含 <code>L[i]</code> 个仅由小写字母组成的单词（单词长度不超过 20）。"
       "随后有 <code>M</code> 次查询（<code>M &lt;= 10^4</code>），每次给出一个单词，请按升序输出该单词在哪些短文中出现过（同一篇短文出现多次只输出一次编号），"
       "若所有短文都未出现该单词，则输出一个空行。")],
    sample="输入：\n3\n9 you are a good boy ha ha o yeah\n13 o my god you like bleach naruto one piece and so do i\n11 but i do not think you will get all the points\n5\nyou\ni\nIntro\nall\nha\n\n输出：\n1 2 3\n2 3\n\n3\n1",
    hint=[
        "每个单词对应的是一组不超过 1000 的短文编号集合，且要求自动去重、按升序输出。",
        "把 map 与 bitset 结合起来：键是单词 string，值是 bitset<1005>，第 i 位为 1 就代表该词在第 i 篇短文出现过。",
    ],
    idea=[
        "定义 <code>map&lt;string, bitset&lt;1005&gt;&gt; mp</code>（或 <code>unordered_map</code> 更快）。读入第 <code>i</code> 篇短文的每个单词 <code>w</code> 时，直接令 <code>mp[w].set(i)</code>，同一篇内重复出现自动幂等去重。",
        "回答查询单词 <code>q</code> 时，先用 <code>mp.find(q)</code> 确认存在，避免给不存在的查询词凭空分配 128 字节的 <code>bitset</code>。",
        "存在则从小到大扫 <code>i = 1 .. N</code>，输出所有满足 <code>b[i] == 1</code> 的编号，行末不留多余空格。单次查询仅扫 1000 位，总操作约 <code>10^7</code>，轻松通过。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    unordered_map<string, bitset<1005>> mp;
    for (int i = 1; i <= n; ++i) {
        int l;
        cin >> l;
        for (int j = 0; j < l; ++j) {
            string w;
            cin >> w;
            mp[w].set(i);
        }
    }

    int m;
    cin >> m;
    while (m--) {
        string q;
        cin >> q;
        auto it = mp.find(q);
        if (it == mp.end()) {
            cout << '\n';
            continue;
        }
        const auto& b = it->second;
        bool first = true;
        for (int i = 1; i <= n; ++i) {
            if (b.test(i)) {
                if (!first) cout << ' ';
                cout << i;
                first = false;
            }
        }
        cout << '\n';
    }
    return 0;
}''',
    explain=[
        ("unordered_map<string, bitset<1005>> mp;", "每个不同单词仅需约 128 字节存储其全部 1000 篇短文的出现掩码。"),
        ("mp[w].set(i);", "将第 i 位置 1，天然完成单篇短文内的去重与升序存储。"),
        ("auto it = mp.find(q);", "不存在的查询直接输出空行，不会触发隐式插入浪费内存。"),
    ],
    pitfalls=[
        "若用 vector<int> 存编号却忘了在单篇短文内去重，同一篇短文编号会输出多次；用 bitset 天然免疫此问题。",
        "查询不存在的单词必须输出一个空行，不能直接 continue 什么都不输出，否则后续所有行号错位。",
    ],
)

LESSONS = [LESSON(
    90, "STL 关联容器与 bitset",
    "掌握红黑树关联容器 set/multiset/map 的有序维护与防坑规范，以及 bitset 的 64 位字级并行加速。",
    65, ["set/multiset", "map", "bitset"], "普及/提高-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · C++ 标准库关联容器与 bitset", "《算法竞赛进阶指南》0x71 STL 章节"],
)]
