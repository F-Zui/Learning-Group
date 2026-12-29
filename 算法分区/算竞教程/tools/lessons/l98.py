# -*- coding: utf-8 -*-
"""第 98 节 · 堆与对顶堆、启发式合并"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P("堆只有三条核心命令：<code>push</code>、<code>pop</code>、<code>top</code>，每次 <code>O(log n)</code>。"
             "本节按三个主题展开堆的组合与合并技术：<b>① 优先队列底层与对顶堆求动态中位数</b>，"
             "<b>② 启发式合并（小并大）与树上启发式合并（DSU on tree）</b>，"
             "<b>③ 可并堆入门（左偏树 O(log n) 合并）</b>。"))

SEC.append(Q("对顶堆的不变式只有一句：大根堆的元素个数 = 小根堆的元素个数，或比它多 1。"
             "于是中位数永远是大根堆的堆顶。"))

# ================================================================ 主题 1：优先队列进阶接口与对顶堆
SEC.append(INTRO(
    "优先队列（堆）底层结构与 emplace / swap 接口",
    what=[
        P("二叉堆是按层序存进数组的完全二叉树：0 起编号时节点 <code>i</code> 的儿子在 <code>2i+1</code> 与 <code>2i+2</code>（1 起编号为 <code>2i</code> 与 <code>2i+1</code>）。大根堆保证父节点不小于儿子，堆顶即最大值；小根堆反过来。"),
        P("STL <code>priority_queue&lt;int&gt;</code> 默认是大根堆；小根堆须写全三个模板参数 <code>priority_queue&lt;int, vector&lt;int&gt;, greater&lt;int&gt;&gt;</code>，二者属于<b>不同类型</b>。"),
    ],
    can=[
        T(["任务", "做法", "单次代价", "总代价"], [
            ["动态中位数：插入 + 查询", "对顶堆（大根堆 + 小根堆）", "O(log n)", "n 次操作 O(n log n)"],
            ["合并两个 priority_queue", "没有 merge，只能 pop 再 push", "O(m log(n+m))", "—"],
            ["N 个集合反复两两合并", "启发式合并：小的并进大的", "搬一个元素 O(log n)", "O(n log² n)"],
            ["同上，改用可并堆", "左偏树 merge", "O(log n)", "O(n log n)"],
            ["子树信息合并", "DSU on tree：重儿子保留", "—", "O(n log n)"],
        ]),
    ],
    frame=[
        C(r'''priority_queue<pair<int, int>> pq;
pq.emplace(3, 7);                     // 原地构造 pair(3,7)，省一次临时对象拷贝

priority_queue<int> a, b, empty_q;
if (a.size() < b.size()) a.swap(b);   // O(1) 交换底层容器指针，启发式合并关键一行
a.swap(empty_q);                      // O(1) 清空全局堆（比逐个 pop 快得多）''', "emplace 与 swap 最小操作框架"),
        T(["接口", "作用与易错点"], [
            ["emplace(args...)", "把参数直接交给构造函数原地构造，pair 尤其顺手；返回 void，参数不匹配会在模板内报错。"],
            ["a.swap(b)", "O(1) 只换底层容器指针，不搬元素；<b>两个堆必须同类型</b>，大根堆与小根堆不能 swap（直接 CE）。"],
            ["top() / size()", "空堆调 <code>top()</code> 是未定义行为；<code>size()</code> 是无符号数，与 +1/-1 混算须先转 <code>(int)</code>。"],
        ]),
        DIAG("btree", cap="大根堆 9 7 8 3 5 6 4：堆顶 i=0 的 9 最大，每个父亲都不小于它的两个儿子",
             root={"t": "i=0", "cells": ["9"], "kids": [
                 {"t": "i=1", "cells": ["7"], "kids": [
                     {"t": "i=3", "cells": ["3"]},
                     {"t": "i=4", "cells": ["5"]}]},
                 {"t": "i=2", "cells": ["8"], "kids": [
                     {"t": "i=5", "cells": ["6"]},
                     {"t": "i=6", "cells": ["4"]}]}]},
             note="按层序放进数组就是 a[0..6] = 9 7 8 3 5 6 4；i 的两个儿子在 2i+1 与 2i+2。"
                  "小根堆把比较反过来：每个父亲都不大于儿子，堆顶变成最小值。"),
        DIAG("array", cap="同一棵大根堆的数组存储：层序 9 7 8 3 5 6 4，父亲 i 的儿子在 2i+1、2i+2",
             cells=["9", "7", "8", "3", "5", "6", "4"], idx=True, hl=[1, 3, 4],
             marks={1: "i", 3: "2i+1", 4: "2i+2"},
             note="以 i=1 的 7 为例，它的两个儿子在下标 3、4（值 3、5）。若改成 1 起存储（手写堆常见），"
                  "儿子就变成 2i 与 2i+1，两种下标不能混用。"),
    ],
    cover="覆盖：堆的数组形态 / emplace / swap / 任务总览",
    think=[
        ("为什么 priority_queue 的 swap 是 O(1)，而「把 b 的全部元素 push 进 a」是 O(m log(n+m))？"
         "差在哪一步？",
         "差的只有一步：<b>要不要维护堆序</b>。swap 交换的是底层容器的三个指针（begin / end / capa"
         "city），元素一个都不搬，交换后两边各自内部的相对顺序完全没变，堆序天然还在，所以 O(1)。"
         "而 push 必须把元素放到容器末尾再一路向上 sift-up，最多 log(n+m) 次比较与交换；"
         "m 个元素各走一遍，就是 m·log(n+m)。顺带一提，push 还可能触发 vector 扩容拷贝，"
         "虽然均摊 O(1)，但常数是真的。常见错路是以为 swap 是“逐元素交换”所以也是 O(n)——这正是它值"
         "钱的地方；另一条是以为 push 是 O(1)（只有末尾插入那一步是 O(1)，修复堆序才是 log）。"),
    ],
))

SEC.append(DERIVE(
    "对顶堆如何用两条不变式锁住动态中位数",
    [P("边读入数据流边询问前 <code>1, 3, 5, …</code> 个数的中位数（<code>N &le; 10⁵</code>）。每次全排序需要 <code>O(N² log N)</code> 必 TLE——如果不要全序、只要中间那一个数，怎么把单次维护压到 <code>O(log n)</code>？")],
    [("第一步：把有序序列从中间掰成两半",
      [P("把已读入的数拆成两个堆：较小的一半放<b>大根堆 <code>big</code></b>（堆顶是左半边最大值），较大的一半放<b>小根堆 <code>small</code></b>（堆顶是右半边最小值）。两个堆顶恰好卡在序列正中央。"),
       P("维护两条不变式：① <b>值边界</b>：<code>big</code> 内所有数 ≤ <code>small</code> 内所有数；② <b>数量边界</b>：<code>size(big) = size(small)</code> 或 <code>size(small) + 1</code>。")],
      [P("验证：当总个数 <code>i</code> 为奇数时，<code>big</code> 恰好装了最小的 <code>(i+1)/2</code> 个数，堆顶 <code>big.top()</code> 必然就是第 <code>(i+1)/2</code> 小——即中位数。")]),
     ("第二步：每次插入最多挪一个堆顶即可恢复不变式",
      [P("新数 <code>x</code> 到来时先按 <code>big.empty() || x &lt;= big.top()</code> 归类进堆（保持值边界）。插入后两边数量差最多失衡 1 步（<code>size(big) == size(small) + 2</code> 或 <code>size(big) == size(small) - 1</code>），只需把偏多一侧的堆顶弹出并压入另一侧一次，即可恢复数量边界。"),
       DIAG("array", cap="样例读到第 7 个数（1 3 5 7 9 11 6）时，两个堆里各是什么",
            cells=["1", "3", "5", "6", "7", "9", "11"], idx=False, hl=[3], marks={3: "big.top()"},
            note="7 个数排序后从中间一刀切开：big = {1,3,5,6}（大根堆，堆顶 6）比 small = {7,9,11}（小根堆）多一个，"
                 "不变式正好成立，于是中位数就是 big.top() = 6 —— 样例的第 4 个输出。")],
      [P("验证复杂度：每次插入至多 1 次入堆 + 1 次堆顶挪动，严格 <code>O(log n)</code>，总计 <code>O(n log n)</code>。")]),
    ],
    [P("于是得到对顶堆核心定理：<b>大根堆管左半、小根堆管右半，按大小归类再按数量拉平</b>，单次 <code>O(log n)</code> 维护动态中位数（推而广之，让 <code>size(big) == k</code> 即可维护动态第 <code>k</code> 小）。")],
    cover="覆盖：对顶堆两条不变式 / O(log n) 动态中位数",
    think=[
        ("对顶堆的平衡条件改成「big 的大小 = small 的大小，或比它少 1」，输出会变成什么？"
         "要同时支持「下中位数」和「上中位数」，条件该怎么写？",
         "平衡条件一反过来（big 比 small 少 1），中位数就跑到 small 的堆顶去了："
         "i 为奇数时 big 只有 (i−1)/2 个，big.top() 是第 (i−1)/2 小，比正确答案小一位，"
         "必须改成输出 <code>small.top()</code>。要同时给两个中位数，一个对顶堆就够，"
         "不变式仍是 big ∈ {small, small+1}：i 为偶数时 下中位数 = big.top()、"
         "上中位数 = small.top()；i 为奇数时两者是同一个数，都是 big.top()。"
         "常见错路是只改平衡条件、不改输出语句，于是奇数位置全部偏小一位，"
         "而样例若是从 1 开始恰好会暴露；另一条是偶数长度时直接写 <code>(big.top()+small.top())/2"
         "</code>，本题要的是整数中位数，这个平均值既不是下中位数也不是上中位数。"),
        ("要动态维护中位数，还要能<b>删除</b>任意一个已知元素，对顶堆还够用吗？需要补什么结构？",
         "不够。priority_queue 只给 push / pop / top，<b>没有按值删除</b>，"
         "也没有迭代器能定位那个元素。补法有两种：① 惰性删除——再开一个“待删除堆”，"
         "删除时把值丢进去；每次取 top 前比较两边堆顶，相同就一起弹，"
         "等于让被删元素在自己冒到堆顶时自然消失；② 干脆把两边换成 multiset，"
         "用 <code>erase(find(x))</code> 真正删掉，再按大小重新平衡。两者都是 O(log n)，"
         "但惰性删除要额外维护“两堆的有效个数”，否则平衡条件会被幽灵元素带偏。"
         "常见错路是以为对顶堆天然支持删除——std::priority_queue 没有 erase，硬写只能重建；"
         "另一条是换成 set 而不是 multiset，重复元素被去重吞掉，删除一次把同值的几个全算错。"),
    ],
))

SEC.append(WALK(
    "例题 · 中位数 · 对顶堆",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1168" target="_blank" rel="noopener">洛谷 P1168 中位数</a> <span class="badge diff">普及/提高-</span> —— '
       '给定长度为 <code>N &le; 10⁵</code> 的非负整数序列（<code>0 &le; A_i &le; 10⁹</code>），依次输出前 <code>1, 3, 5, …, 2k-1</code> 个数的中位数。'),
     C("输入：\n7\n1 3 5 7 9 11 6\n输出：1 / 3 / 5 / 6", "样例")],
    [("① 声明大根堆 big 与小根堆 small",
      [C(r'''priority_queue<int> big;                                 // 大根堆：存较小的一半
priority_queue<int, vector<int>, greater<int>> small;    // 小根堆：存较大的一半''', "声明对顶堆")],
      [P("两堆模板参数不同、类型不同，不能 <code>big.swap(small)</code>，平衡时须逐个 <code>push / pop</code> 搬堆顶。")]),
     ("② 主循环三步维护：归类 → 拉平 → 奇数位输出",
      [C(r'''if (big.empty() || x <= big.top()) big.push(x);
else small.push(x);

if ((int)big.size() > (int)small.size() + 1) {
    small.push(big.top()); big.pop();
} else if (big.size() < small.size()) {
    big.push(small.top()); small.pop();
}

if (i & 1) printf("%d\n", big.top());''', "核心维护三步"),
       DIAG("flow", cap="对顶堆的一次插入：先按大小归类，再按数量拉平，最后才看要不要输出", items=[
           "读入第 i 个数 x：big 存较小的一半，small 存较大的一半",
           {"q": "big 为空 或 x ≤ big.top() ？", "yes": "big.push(x) —— 它属于较小的那一半",
            "no": "small.push(x) —— 它属于较大的那一半"},
           {"q": "size(big) > size(small) + 1 ？", "yes": "small.push(big.top()); big.pop(); 把左边最大的挪过去",
            "no": "看下一个条件"},
           {"q": "size(big) < size(small) ？", "yes": "big.push(small.top()); small.pop(); 把右边最小的挪过来",
            "no": "不变式已成立，一个都不挪"},
           {"q": "i 是奇数 ？", "yes": "输出 big.top()：它是第 (i+1)/2 小，也就是中位数",
            "no": "不输出，继续读下一个数"},
       ])],
      [P("<code>size()</code> 是无符号类型 <code>size_t</code>，与 <code>+ 1</code> 等混算先转 <code>(int)</code>；两个平衡分支缺一不可，少写右边会导致中位数整体偏小一位。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    scanf("%d", &n);

    priority_queue<int> big;                                 // 大根堆：存较小的一半
    priority_queue<int, vector<int>, greater<int>> small;     // 小根堆：存较大的一半

    for (int i = 1; i <= n; ++i) {
        int x; scanf("%d", &x);

        // ① 先按大小关系决定去左边还是右边
        if (big.empty() || x <= big.top()) big.push(x);
        else small.push(x);

        // ② 再按数量关系拉平：big 的大小只能是 small 或 small + 1
        if ((int)big.size() > (int)small.size() + 1) {
            small.push(big.top()); big.pop();
        } else if (big.size() < small.size()) {
            big.push(small.top()); small.pop();
        }

        // ③ 第奇数个数读完后总数为奇数，big 比 small 多一个，堆顶即中位数
        if (i & 1) printf("%d\n", big.top());
    }
    return 0;
}''', "洛谷 P1168 完整代码")],
      [P("单次插入 <code>O(log n)</code>，总复杂度 <code>O(n log n)</code>，空间 <code>O(n)</code>；输出用 <code>\\n</code> 避免十万次刷缓冲。")]),
    ],
    [P("<b>竞赛用法</b>：数据流中位数、动态第 <code>k</code> 小（如挑战题 P1801 黑匣子）首选对顶堆。"),
     P("<b>高频坑</b>：平衡只写单向、空堆调用 <code>top()</code>、试图 <code>big.swap(small)</code>、无符号 <code>size()</code> 溢出。")],
    cover="覆盖：洛谷 P1168 / 对顶堆求中位数",
    tags=["模型：对顶堆（动态中位数）", "O(n log n)", "坑：平衡只写一个方向"],
    think=[
        ("如果问题是「给一段区间，问它的中位数」，多组询问，对顶堆还能用吗？你会想到什么结构？",
         "对顶堆只能增量维护“前缀”，做不到对任意区间 O(log n) 查询——每个询问都重建就是 O(len log l"
         "en)，多组询问直接爆。标准解法是<b>可持久化权值线段树</b>（主席树）：按前缀建 n 个版本，"
         "区间 [l, r] 用版本 r 减版本 l−1，在树上二分找第 k 小，每次 O(log n)。另外三条路："
         "整体二分（离线，O((n+m) log n log V)）、莫队 + 值域分块（O(n√n)）、"
         "分块后二分答案（O(√n log n log V)）。"
         "常见错路是以为“对顶堆加个回滚就行”——对顶堆只有增量，删元素得靠惰性删除再恢复平衡，"
         "区间两端同时移动时会退化成 O(√n) 甚至更差；"
         "另一条是把区间中位数当成“两个前缀中位数相减”，中位数没有可减性，这个式子根本不成立。"),
    ],
))

# ================================================================ 主题 2：启发式合并与 DSU on tree
SEC.append(INTRO(
    "启发式合并（小并大）与 DSU on tree：把搬运次数锁死在 log₂n",
    what=[
        P("<code>priority_queue</code> 不支持 <code>merge</code> 也没有迭代器，合并两堆只能逐个 <code>pop/push</code>。<b>启发式合并</b>在合并前加一行 <code>if (a.size() &lt; b.size()) a.swap(b);</code>，强制永远把小集合搬进大集合。"),
        P("把“小并大”搬到树上就是 <b>DSU on tree（树上启发式合并）</b>：先递归轻儿子并清空、再递归重儿子并保留、最后把轻子树暴力补进桶，解决离线子树统计问题。"),
    ],
    can=[
        L([
            "任意 N 个堆/集合反复两两合并：每个元素每次被搬时所在集合至少翻倍，一生至多被搬 <code>log₂n</code> 次，堆合并总计 <code>O(n log² n)</code>；",
            "DSU on tree：每个点被加入次数 = 它到根路径的轻边条数 ≤ <code>log₂n</code>，桶操作 <code>O(1)</code> 时总计 <code>O(n log n)</code>。",
        ]),
    ],
    frame=[
        C(r'''void mergeInto(priority_queue<int>& a, priority_queue<int>& b) {
    if (a.size() < b.size()) a.swap(b);      // O(1) 交换底层容器，确保 b 是小堆
    while (!b.empty()) {
        a.push(b.top());
        b.pop();
    }
}''', "启发式合并 7 行骨架"),
        DIAG("steps", cap="启发式合并的账：一个元素一生最多被搬 log₂n 次", items=[
            "x 在大小 1 的集合里：一次都没被搬过",
            "并进 ≥ 2 的集合：搬第 1 次",
            "并进 ≥ 4 的集合：搬第 2 次",
            "并进 ≥ 8 的集合：搬第 3 次",
            "…每搬一次，所在集合至少翻倍，n = 10⁵ 时最多 17 次",
            "总搬动 ≤ n log₂n 次，每次 push 又是 log n → O(n log² n)",
        ]),
    ],
    cover="覆盖：启发式合并 / 势能 log₂n / DSU on tree 思路",
    think=[
        ("把启发式合并里的 priority_queue 换成 set，同样的题还能做吗？"
         "代价从 O(n log² n) 变成了什么？",
         "能做，但复杂度没有本质改善：还是把小集合的元素逐个 insert 进大集合，单次插入 O(log n)、"
         "一个元素最多被搬 log₂ n 次，合计仍是 <b>O(n log² n)</b>。set 真正的收益不在复杂度，"
         "而在它支持按值删除、找前驱后继——这些是 priority_queue 给不了的。想省掉那个 log，"
         "就得换“不搬值、只改指针”的结构：左偏树一次 merge 只沿右路径走 O(log n) 步，"
         "总代价从 O(n log² n) 掉到 O(n log n)；"
         "C++17 的 <code>set::merge</code> 能把节点整体摘过去、省掉重新分配，"
         "但它本质仍是“逐个找位置插入”，渐进复杂度救不回来。代价是常数和内存："
         "set 每个元素要三个指针加颜色位，10<sup>5</sup> 个元素比 priority_queue 的 int 数组大好几"
         "倍，同样的搬运次数会更慢。常见错路是以为“换了 set 就自动变 O(n log n)”；"
         "另一条是忘了 set 会去重，这类题一律要用 multiset。"),
    ],
))

SEC.append(WALK(
    "用法 · 启发式合并：永远把小堆往大堆里搬",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3377" target="_blank" rel="noopener">洛谷 P3377 左偏树（可并堆）</a> <span class="badge diff">提高+/省选-</span> —— '
       '对 <code>n &le; 10⁵</code> 个初始单元素小根堆做合并与删最小值；用 <code>priority_queue</code> 配合“小并大”启发式合并 <code>O(n log² n)</code> 即可处理多次合并（下面以 4 元素合并演示搬动 3 次 vs 6 次的差异）。'),
     C("输入：4\n3 1 4 2\n输出：4 3 2 1\n总搬动 3 次", "样例")],
    [("① 先 O(1) swap 锁死方向，再把小堆逐个搬进大堆",
      [C(r'''void mergeInto(priority_queue<int>& a, priority_queue<int>& b) {
    if (a.size() < b.size()) a.swap(b);      // ★ O(1)：只交换两个底层容器
    while (!b.empty()) {                     // 现在 b 一定是小的
        a.push(b.top());
        b.pop();
    }
}''', "启发式合并核心")],
      [P("没有 <code>a.swap(b)</code> 每次把大堆塞进小堆会退化成 <code>O(n² log n)</code>；加了这行后每个元素一生最多被搬 <code>log₂n</code> 次，总计 <code>O(n log² n)</code>。")]),
     ("② 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

// 把 b 的全部元素搬进 a，并保证搬的是较小的那一堆
void mergeInto(priority_queue<int>& a, priority_queue<int>& b) {
    if (a.size() < b.size()) a.swap(b);      // O(1)：只交换两个底层容器
    while (!b.empty()) {                     // 现在 b 一定是小的
        a.push(b.top());
        b.pop();
    }
}

int main() {
    int n;
    cin >> n;
    vector<priority_queue<int>> v;           // 每个集合一个堆
    for (int i = 0; i < n; ++i) {
        int x;
        cin >> x;
        priority_queue<int> one;
        one.push(x);
        v.push_back(move(one));
    }
    while (v.size() > 1) {                   // 两两合并，永远小的并进大的
        mergeInto(v[0], v[1]);
        v.erase(v.begin() + 1);
    }
    while (!v[0].empty()) {                  // 大根堆：降序弹出
        cout << v[0].top() << " ";
        v[0].pop();
    }
    cout << "\n";
    return 0;
}''', "完整程序")],
      [P("样例 4 个元素依次小并大共搬 3 次（反方向需搬 1+2+3=6 次），最终降序输出 <code>4 3 2 1</code>。")]),
    ],
    [P("<b>竞赛用法</b>：集合反复两两合并且能接受 <code>O(n log² n)</code> 时，直接用 STL + <code>swap</code> 启发式合并最短稳；若只合一次直接 pop/push 即可。"),
     P("<b>高频坑</b>：漏写 <code>if (a.size() &lt; b.size()) a.swap(b);</code> 退化 TLE；不同比较器堆不能 swap；多测记得清空堆。")],
    cover="覆盖：启发式合并 / 洛谷 P3377 / O(n log² n)",
    tags=["模型：启发式合并（小并大）", "O(n log² n)", "坑：swap 的两个堆必须同类型"],
))

SEC.append(WALK(
    "用法 · DSU on tree：重儿子保留、轻儿子算完清空",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/CF600E" target="_blank" rel="noopener">洛谷 CF600E Lomsat gelral</a> <span class="badge diff">提高+/省选-</span> —— '
       '给定 <code>n &le; 10⁵</code> 个点的树和每点颜色，对每个点 <code>u</code> 求子树中出现次数最多的所有颜色编号之和。'),
     C("输入：\n4\n1 2 2 1\n1 2\n1 3\n1 4\n输出：\n3 2 2 1", "样例")],
    [("① 第一遍 DFS 找重儿子 + 桶统计 add",
      [C(r'''void dfs1(int u, int p) {           // 第一遍：子树大小与重儿子
    sz[u] = 1;
    for (int v : g[u]) if (v != p) {
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void add(int u, int p, int d) {     // d=+1 加整棵子树，d=-1 清空
    cnt[c[u]] += d;
    if (d > 0) {
        if (cnt[c[u]] > mx) { mx = cnt[c[u]]; sum = c[u]; }
        else if (cnt[c[u]] == mx) sum += c[u];
    }
    for (int v : g[u]) if (v != p) add(v, u, d);
}''', "重儿子与子树加减桶")],
      [P("重儿子是子树最大的儿子，利用 <code>sz[0] = 0</code> 省去特判；清空阶段（<code>d &lt; 0</code>）无需维护 <code>mx / sum</code>，最后统一归零即可。")]),
     ("② 第二遍 DFS：轻儿子清空 → 重儿子保留 → 轻儿子补回",
      [C(r'''void dfs2(int u, int p, bool keep) {
    for (int v : g[u]) if (v != p && v != son[u]) dfs2(v, u, false);   // 轻儿子：算完清空
    if (son[u]) dfs2(son[u], u, true);                                 // 重儿子：算完保留
    for (int v : g[u]) if (v != p && v != son[u]) add(v, u, 1);        // 轻儿子暴力补回来

    cnt[c[u]]++;                                                       // 加上自己
    if (cnt[c[u]] > mx) { mx = cnt[c[u]]; sum = c[u]; }
    else if (cnt[c[u]] == mx) sum += c[u];
    ans[u] = sum;

    if (!keep) { add(u, p, -1); mx = 0; sum = 0; }                     // 用完清空并复位
}''', "DSU on tree 核心 dfs2"),
       DIAG("tree", cap="DSU on tree：重儿子一路保留，轻儿子算完就清空", root={
           "t": "1　sz=6　重儿子 2", "kids": [
               {"t": "2　sz=4　重儿子 4", "kids": [
                   {"t": "4　sz=2　重儿子 6", "kids": [
                       {"t": "6　sz=1"}]},
                   {"t": "5　sz=1　轻儿子"}]},
               {"t": "3　sz=1　轻儿子"}]},
           note="轻儿子先算、算完清空；重儿子后算、算完保留。算 1 时桶里已经有重儿子 2 那一整棵（2、4、5、6），"
                "只需把轻儿子 3 补进来。一个点被加入的次数 = 它到根路径上的轻边条数 + 1：5 被加了两次，"
                "6 走的是整条重链，一次都不用重加。")],
      [P("每走一条轻边父子树至少翻倍，故每点到根轻边不超过 <code>log₂n</code> 条，总计 <code>O(n log n)</code>；别忘加 <code>u</code> 自己，清空时务必复位 <code>mx = 0; sum = 0;</code>。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;
const int MAXN = 100005;

int n, c[MAXN];
vector<int> g[MAXN];
int sz[MAXN], son[MAXN];
int cnt[MAXN], mx;
long long sum, ans[MAXN];

void dfs1(int u, int p) {
    sz[u] = 1;
    for (int v : g[u]) if (v != p) {
        dfs1(v, u);
        sz[u] += sz[v];
        if (sz[v] > sz[son[u]]) son[u] = v;
    }
}

void add(int u, int p, int d) {
    cnt[c[u]] += d;
    if (d > 0) {
        if (cnt[c[u]] > mx) { mx = cnt[c[u]]; sum = c[u]; }
        else if (cnt[c[u]] == mx) sum += c[u];
    }
    for (int v : g[u]) if (v != p) add(v, u, d);
}

void dfs2(int u, int p, bool keep) {
    for (int v : g[u]) if (v != p && v != son[u]) dfs2(v, u, false);
    if (son[u]) dfs2(son[u], u, true);
    for (int v : g[u]) if (v != p && v != son[u]) add(v, u, 1);

    cnt[c[u]]++;
    if (cnt[c[u]] > mx) { mx = cnt[c[u]]; sum = c[u]; }
    else if (cnt[c[u]] == mx) sum += c[u];
    ans[u] = sum;

    if (!keep) { add(u, p, -1); mx = 0; sum = 0; }
}

int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    cin >> n;
    for (int i = 1; i <= n; ++i) cin >> c[i];
    for (int i = 1; i < n; ++i) {
        int u, v; cin >> u >> v;
        g[u].push_back(v); g[v].push_back(u);
    }
    dfs1(1, 0);
    dfs2(1, 0, false);
    for (int i = 1; i <= n; ++i) cout << ans[i] << " ";
    cout << "\n";
    return 0;
}''', "CF600E 完整程序")],
      [P("适用前提：只问子树、允许离线，且信息支持 <code>O(1)</code> 加点/删点/取答案；若不支持删除则改用线段树合并（第 100 节）；链状树 <code>10⁵</code> 深度注意栈空间。")]),
    ],
    [P("<b>竞赛用法</b>：子树颜色众数、子树深度统计等离线树上问题标准模板，复杂度 <code>O(n log n)</code>。"),
     P("<b>高频坑</b>：清空漏复位 <code>mx = 0; sum = 0;</code>、漏加 <code>u</code> 自身、重儿子误传 <code>false</code> 退化 <code>O(n²)</code>。")],
    cover="覆盖：DSU on tree / CF600E / O(n log n)",
    tags=["模型：DSU on tree", "O(n log n)", "坑：清空要复位 mx 与 sum"],
    think=[
        ("DSU on tree 里如果不用重儿子、对所有儿子一视同仁地保留，复杂度会变成多少？举一棵树说明。",
         "会退化到最坏 <b>O(n²)</b>。没有重儿子，“保留”就只是个愿望：父节点算第二个儿子时，"
         "桶里还留着第一个儿子的数据，必须先按 sz 清掉它，才能得到干净的状态；"
         "于是每个点会在每个分叉处被整棵加入、整棵清空各一次。反例是“扫帚树”：一条长 n/2 的链，"
         "每个链上结点再挂一个叶子。每层都要把下面那棵大子树整棵加一遍、再整棵清一遍，代价 Θ(n)，"
         "一共 Θ(n) 层，总计 <b>Θ(n²)</b>——n = 10<sup>5</sup> 时约 5×10<sup>9</sup> 次加点，"
         "必 TLE。常见错路是只拿一条纯链测试：纯链上每个点只有一个儿子，"
         "“一视同仁”和“选重儿子”没有差别，怎么测都是 O(n)；"
         "另一条是以为保留所有儿子能省掉清空的开销——省一次清空，赔上 depth 次重复加入。"),
    ],
))

# ================================================================ 主题 3：左偏树（可并堆入门）
SEC.append(INTRO(
    "左偏树（可并堆）：只沿右路径 O(log n) 合并",
    what=[
        P("启发式合并的 <code>O(n log² n)</code> 多出的一个 <code>log</code> 来自逐个 <code>push</code>。<b>左偏树</b>用 <code>ls[]</code>、<code>rs[]</code> 存二叉树并记录到最近空节点的距离 <code>dist[]</code>，强迫每个节点满足<b>左偏性质</b>：<code>dist[ls[x]] &gt;= dist[rs[x]]</code>。"),
    ],
    can=[
        L([
            "直接修改指针在 <code>O(log n)</code> 内合并两棵堆，把多堆合并总代价从 <code>O(n log² n)</code> 压到 <code>O(n log n)</code>；",
            "删除堆顶只需一行 <code>merge(ls[root], rs[root])</code>；无随机访问能力，定位所属堆需配合并查集（第 99 节详讲）。",
        ]),
    ],
    frame=[
        C(r'''int merge(int x, int y) {
    if (!x || !y) return x + y;
    if (val[x] < val[y]) swap(x, y);                     // 大根堆；小根堆改成 >
    rs[x] = merge(rs[x], y);                             // 只沿右子树递归
    if (dist[ls[x]] < dist[rs[x]]) swap(ls[x], rs[x]);   // 维持左偏性质
    dist[x] = dist[rs[x]] + 1;
    return x;
}
int pop(int x) { return merge(ls[x], rs[x]); }''', "左偏树 merge 与 pop 骨架"),
        T(["关键细节", "含义与坑点"], [
            ["dist[0] = 0 与 dist[i] = 1", "空节点 dist 为 0；每个真实单点初始化<b>必须手动置 <code>dist[i] = 1</code></b>，漏设会退化成 O(n)。"],
            ["rs[x] = merge(rs[x], y)", "只往右子树递归——写成 <code>ls[x]</code> 会破坏左偏性质导致 TLE。"],
            ["方案取舍", "只合一次直接 pop/push；反复合且不卡常可用启发式合并；合并频繁且常数敏感上左偏树。"],
        ]),
        DIAG("flow", cap="左偏树 merge 的五行：O(log n) 就从「只往右递归」这一句来", items=[
            "merge(x, y)：两棵各自已经是合法的大根堆 + 左偏结构",
            {"q": "x == 0 或 y == 0 ？", "yes": "return x + y —— 返回非空的那一棵", "no": "两棵都非空，往下合"},
            {"c": "if (val[x] < val[y]) swap(x, y);", "t": "让值大的当根（做小根堆就把 < 换成 >）"},
            {"c": "rs[x] = merge(rs[x], y);",
             "t": "★ 只往右子树递归：右路径长 ≤ log₂(n+1)，这就是 O(log n) 的全部来源"},
            {"c": "if (dist[ls[x]] < dist[rs[x]]) swap(ls[x], rs[x]); dist[x] = dist[rs[x]] + 1;",
             "t": "维持左偏、更新 dist。dist 只在这里维护，手改 ls / rs 就会让它失效"},
            "返回 x —— 新根。删除堆顶就是 merge(ls[root], rs[root])",
        ]),
    ],
    cover="覆盖：左偏树结构 / dist 初始化 / merge 流程",
))

SEC.append(DERIVE(
    "左偏树 merge 为何只需 O(log n)",
    [P("普通二叉树合并时如果一直沿长链递归会退化成 <code>O(n)</code>。左偏树既不要求整树平衡，也不做旋转，怎么仅靠一条 <code>dist[ls] &gt;= dist[rs]</code> 就保证每次合并严格 <code>O(log n)</code>？")],
    [("第一步：左偏性质把右路径压死在 log₂(n+1) 内",
      [P("定义 <code>dist[x]</code> 为 <code>x</code> 到最近空节点的边数（空节点 <code>dist[0] = 0</code>，叶子 <code>dist = 1</code>）。由 <code>dist[ls[x]] &gt;= dist[rs[x]]</code> 得 <code>dist[x] = dist[rs[x]] + 1</code>，归纳可知 <code>dist[x] = d</code> 的子树至少含 <code>2^d − 1</code> 个节点，因此右路径长度严格不超过 <code>log₂(n+1)</code>。")],
      [P("验证：<code>merge(x, y)</code> 每次只递归右儿子，每步让 <code>dist[x] + dist[y]</code> 至少减 1，故递归深度严格不超过 <code>O(log n)</code>。")]),
     ("第二步：用逐个插入再降序弹出验证 merge 与 pop",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int ls[MAXN], rs[MAXN], dist[MAXN], val[MAXN];

int merge(int x, int y) {
    if (!x || !y) return x + y;
    if (val[x] < val[y]) swap(x, y);                     // x 当根
    rs[x] = merge(rs[x], y);                             // 只递归右子树
    if (dist[ls[x]] < dist[rs[x]]) swap(ls[x], rs[x]);   // 维持左偏
    dist[x] = dist[rs[x]] + 1;
    return x;
}

int pop(int x) { return merge(ls[x], rs[x]); }

int main() {
    int n; cin >> n;
    for (int i = 1; i <= n; ++i) { cin >> val[i]; dist[i] = 1; }  // ★ 每个点单独成堆：dist = 1
    int root = 0;
    for (int i = 1; i <= n; ++i) root = merge(root, i);           // 全部并成一个大根堆
    while (root) { cout << val[root] << " "; root = pop(root); }  // 降序输出
    return 0;
}''', "示例：左偏树逐个合并再降序弹出")],
      [P("验证：无需手写单独的插入与建堆，单点置 <code>dist[i] = 1</code> 后直接 <code>merge</code> 即可；<code>pop</code> 合并左右子树即得次大值（进阶并查集删根见第 99 节与洛谷 P3377）。")]),
    ],
    [P("于是得到左偏树核心结论：<b>左偏树不限制左链高度，只把右路径锁死在 <code>O(log n)</code>，<code>merge</code> 与 <code>pop</code> 均严格 <code>O(log n)</code></b>。")],
    cover="覆盖：左偏树右路径上界 / merge 与 pop 演示",
    think=[
        ("左偏树怎么删除堆顶？怎么插入一个新元素？为什么它做不到 priority_queue 的「随机访问」？",
         "删堆顶：<code>root = merge(ls[root], rs[root])</code>，两个儿子各自还是合法左偏树，"
         "合一下就是 O(log n)。插入：让新元素单独成堆（<code>dist = 1</code>、"
         "<code>ls = rs = 0</code>），再 <code>root = merge(root, newnode)</code>，同样 O(log n)。"
         "做不到随机访问，是因为左偏树只维护“父子偏序”：<code>ls[]</code>、"
         "<code>rs[]</code> 里存的是散乱的下标，既没有按值排好的序列，也没有按位置排好的序列，"
         "第 k 小只能靠额外结构（权值线段树 / 平衡树）去找。"
         "常见错路是把二叉堆数组的写法搬过来——“把根改成 −∞ 再下沉”——左偏树根本没有“下标 = 位置”这"
         "层关系，改了值只会破坏堆序；另一条是以为插入要重建整棵树，其实它和合并是同一个操作。"),
    ],
))

# ================================================================ 易错、复现、数学补给、自测与挑战
SEC.append(WARN("这一节的 8 种典型错法（含症状）", [
    "<b>WA，中位数整体偏小</b>。—— 平衡漏了一个方向：只写了“big 太多就往 small 挪”，没写“big 太少就从 small 补”。"
    "插入一个很大的数后 big 会比 small 少 1 个，之后每个奇数位置输出的都是第 (i−1)/2 小，比正确答案小一位。",
    "<b>TLE</b>。—— 每读一个数就 sort 一遍。N = 10<sup>5</sup> 时是 10<sup>10</sup> 量级次比较，"
    "对顶堆只有 10<sup>5</sup> 次 O(log n)。",
    "<b>RE / 答案随机</b>。—— 在空的 priority_queue 上调用 <code>top()</code>。std::priority_queue 对空堆取 top 是未定义行为，"
    "常见表现是读到垃圾值或 0。每次 top() 前都要保证非空。",
    "<b>CE</b>。—— 想让大根堆和小根堆互换内容而写 <code>big.swap(small)</code>：两者模板参数不同、类型不同，编译期就报错。",
    "<b>WA，DSU on tree 从第二棵子树开始全错</b>。—— 清空时忘了 <code>mx = 0; sum = 0;</code>，"
    "下一棵子树沿用上一棵的最大出现次数。",
    "<b>RE，DSU on tree 在链状数据上崩</b>。—— 递归深度 10<sup>5</sup> 爆栈。开大栈或改成手工栈。",
    "<b>TLE，启发式合并反而更慢</b>。—— 忘了 <code>if (a.size() &lt; b.size()) a.swap(b);</code>，"
    "每次都把大堆往小堆里塞，一个元素可能被搬 O(n) 次，总代价退化成 O(n² log n)。",
    "<b>TLE，左偏树和普通堆一样慢</b>。—— merge 里写成 <code>ls[x] = merge(ls[x], y)</code>，左偏性质被破坏，"
    "右路径可能长达 O(n)，单次合并退化成 O(n)。",
]))

SEC.append(REPRO("关掉页面，从空文件把 P1168 的代码敲一遍并提交到洛谷。",
                 "改一改 ①：把「左边比右边少就挪」的那段 <code>else if (big.size() &lt; small.size())</code> 整段删掉，"
                 "输入 <code>3\n1 5 3</code>。正确输出是 <code>1 / 3</code>，删掉后第二个数会输出 1——"
                 "亲手看到不变式被破坏的后果。",
                 "改一改 ②：把 <code>if (i &amp; 1)</code> 改成 <code>if (!(i &amp; 1))</code>，"
                 "输入 <code>4\n1 2 3 4</code>，看看偶数位置输出的是哪两个数的哪一个。"
                 "再想：要输出「下中位数」和「上中位数」，平衡条件该怎么改？",
                 "改一改 ③：造一个只有 1 个元素的小根堆和一个 10<sup>5</sup> 元素的大根堆，"
                 "先用 <code>a.swap(b)</code> 计时，再改成把 10<sup>5</sup> 个元素逐个 push 计时——"
                 "两者的差距就是“搬元素”和“换指针”的差距。",
                 "改一改 ④：在 DSU on tree 的代码里只删掉 <code>mx = 0; sum = 0;</code> 这两句（保留清空），"
                 "造一棵有多个轻儿子的树，观察 ans[] 从哪个点开始变错。"))

M = MATH("势能分析：合并的账怎么算", [
    P("<b>堆有多高。</b>n 个元素的完全二叉树高度是 ⌊log₂ n⌋ + 1。n = 10<sup>6</sup> 时 20 层，"
      "push / pop 只走一条“叶子到根”的路径，交换次数 ≤ 20。这就是 O(log n) 的具体数字——"
      "所以堆操作在 10<sup>6</sup> 规模上几乎免费，真正的代价在搬元素的次数。"),
    P("<b>中位数的位置。</b>i 个数从小到大排好，中间那个是第 ⌈i/2⌉ 个；i 为奇数时它等于 (i+1)/2。"
      "对顶堆让 big 恰好装最小的 (i+1)/2 个，于是 big 的堆顶就是第 (i+1)/2 小。"
      "这条“位置 = 大小”的对应关系，就是对顶堆全部正确性的来源。"),
    P("<b>启发式合并的势能账。</b>设元素 x 当前所在集合大小为 s。x 被搬动，只可能是因为它属于较小的那一半；"
      "搬完后新集合大小 ≥ 2s。于是 s 每被搬一次就翻倍，x 一生最多被搬 ⌊log₂ n⌋ 次。"
      "总搬动次数 ≤ n log₂ n，每次 push 是 O(log n)，合计 <b>O(n log² n)</b>。"),
    P("<b>为什么左偏树能省掉一个 log。</b>它不搬元素，只改指针：merge 沿两棵树的右路径走，"
      "每步 O(1)，总 O(log n) 次比较。合并 n 次就是 O(n log n)。这就是“可并堆”三个字的全部价值。"),
    P("<b>右路径为什么不超过 log₂(n+1)。</b>dist(x) 定义成“x 到最近空节点的边数”，空节点 dist = 0，"
      "叶子 dist = 1。左偏性质保证 dist(ls) ≥ dist(rs)，且 dist(x) = dist(rs) + 1。"
      "归纳可得：dist(x) = d 的子树至少有 2<sup>d</sup> − 1 个节点。所以 d ≤ log₂(n+1)。"
      "而右路径的边数恰好是 dist(root) − 1，于是 merge 的递归深度 ≤ log₂(n+1)。"),
    P("<b>DSU on tree 的账。</b>一个点被“暴力加入”的次数 = 它到根路径上的轻边条数。"
      "轻边的定义是“父的 sz ≥ 2 × 子的 sz”（否则它就是重儿子），所以每走一条轻边，所在子树大小至少减半，"
      "轻边不超过 log₂ n 条。每次加入 O(1)，合计 <b>O(n log n)</b>。"),
    T(["结构", "单次操作", "总代价", "什么时候用"], [
        ["priority_queue", "O(log n)", "—", "只要极值，不合并"],
        ["对顶堆", "O(log n)", "O(n log n)", "动态中位数、动态第 k 小"],
        ["启发式合并", "搬一个 O(log n)", "O(n log² n)", "合并次数多，能接受一个 log"],
        ["左偏树", "merge O(log n)", "O(n log n)", "合并次数多且常数敏感"],
        ["DSU on tree", "加一个点 O(1)", "O(n log n)", "子树统计、可离线"],
    ]),
])

CHECK = [
    "能默写对顶堆的归类与平衡两段代码，并说清「奇数个时答案是大根堆堆顶」的理由。",
    "能说出 emplace 与 push 的区别，并用 emplace 往 priority_queue&lt;pair&lt;int,int&gt;&gt; 里塞元素。",
    "能写出 a.swap(b) 版的启发式合并，并解释它为什么必须是 O(1)。",
    "能独立推导启发式合并的 O(n log² n)：搬动次数 ≤ log₂ n，每次 push 又是 log。",
    "能复述 DSU on tree 的四步，并说清复杂度为什么是 O(n log n) 而不是 O(n log² n)。",
    "能写出左偏树 merge 的五行，并说清 dist 的定义与右路径 ≤ log₂(n+1) 的理由。",
    "知道 priority_queue 没有 merge，也知道大根堆和小根堆为什么不能 swap。",
]

CH2 = CH(
    "操作系统", "P2278", "提高-/提高", "https://www.luogu.com.cn/problem/P2278",
    [P("模拟一个单 CPU 的进程调度。每个进程的<b>进程号、到达时间、执行时间、运行优先级</b>都已知，"
       "优先级是自然数，数字越大优先级越高。调度规则是："),
     L(["进程到达时若 CPU 空闲，它就一直占用 CPU 直到运行结束；",
        "运行途中如果有<b>优先级更高</b>的进程到达，新进程抢占 CPU，被抢占的进程等以后继续；",
        "新进程到达时若 CPU 正在处理一个优先级<b>不低于</b>它的进程，则新进程排队等待；",
        "一旦 CPU 空闲，若有进程在等待，选优先级最高的运行；优先级相同则选到达时间最早的。"]),
     P("输入格式：若干行（读到文件结束），每行四个自然数：进程号、到达时间、执行时间、优先级，均不超过 10⁸。"
       "进程号互不相同，输入已按到达时间从小到大排序，且不会有两个相同优先级的进程同时到达；"
       "任意时刻等待队列中的进程不超过 15000 个。"),
     P("输出格式：按进程<b>结束时间</b>的先后，每行输出两个整数：进程号与结束时刻。"),
     P("<b>样例输入</b><br><code>1 1 10 1<br>2 2 3 5<br>3 3 1 4</code><br>"
       "<b>样例输出</b><br><code>2 5<br>3 6<br>1 15</code><br>"
       "样例解释：1 号在 t=1 开始跑；t=2 时 2 号（优先级 5）抢占；2 号跑到 t=5 结束；"
       "t=3 时 3 号（优先级 4）已在等待，t=5 时 CPU 空出来就让优先级更高的 3 号先跑，t=6 结束；"
       "最后 1 号只剩 9 个单位，跑到 t=15。")],
    hint=["时间值最大到 10⁸，进程一多，逐秒模拟就是 10¹² 次循环——必 TLE。"
          "把时间当成「事件」跳着走：只在<b>进程到达</b>和<b>进程结束</b>这两个时刻改变状态。",
          "任何时刻 CPU 上最多一个进程在跑，其余全在等待。等待集合要能 O(log n) 取出"
          "「优先级最高、同优先级里到达最早」的那个——想想哪个容器天生干这个。",
          "读入一个进程时，先把 CPU 从「现在」推进到它的到达时刻：途中可能跑完若干个排队的进程，"
          "每跑完一个就立刻输出它的结束时刻。"],
    idea=["<b>① 事件驱动。</b>用 now 表示当前时刻，cur 表示正在跑的进程（只记「还要跑多久」），"
          "等待集合用 priority_queue。时间只在事件处跳，不做逐秒循环。",
          "<b>② 读入一个进程 (id, arr, len, pri) 时先推进时间。</b>"
          "若 now + cur.len ≤ arr，说明 cur 会在 arr 之前（含等于）跑完：now 加上 cur.len、输出 cur，"
          "再从等待集合取下一位接着跑；重复直到「cur 跑不完」或「没人可跑」。",
          "<b>③ 被打断怎么办。</b>循环停下时若还有进程在跑，说明它只跑了 arr − now 这么久："
          "把它的剩余时间减掉、now 置成 arr。若本来就空闲，now 也置成 arr。",
          "<b>④ 新进程放哪。</b>CPU 空闲 → 它就地上机；正在跑 → 只有 pri 严格更大才抢占"
          "（题目说优先级相同则新来的等待），被打断的入队，新的上机；否则直接入队。",
          "<b>⑤ 堆的关键字。</b>第一关键字优先级<b>大</b>优先，第二关键字到达时间<b>小</b>优先。"
          "（题面保证同优先级不会同时到达，所以这样排序没有歧义。）",
          "<b>⑥ 读完之后。</b>把当前进程和等待队列里剩下的进程依次跑完，同样每完成一个就输出。",
          "<b>⑦ 数值。</b>进程数与执行时间都可能很大，结束时刻能到 10¹² 以上，now 必须 long long。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

struct Proc {
    long long id, arr, len, pri;   // len 在这里表示“还要跑多久”
};

struct Cmp {                        // 堆顶：优先级最高；同优先级取到达最早的
    bool operator()(const Proc &x, const Proc &y) const {
        if (x.pri != y.pri) return x.pri < y.pri;
        return x.arr > y.arr;
    }
};

int main() {
    priority_queue<Proc, vector<Proc>, Cmp> pq;   // 就绪队列
    long long now = 0;
    bool busy = false;
    Proc cur{};

    long long id, arr, len, pri;
    while (scanf("%lld%lld%lld%lld", &id, &arr, &len, &pri) == 4) {
        // 让 CPU 从 now 跑到 arr，途中结束的进程依次出结果
        while (busy && now + cur.len <= arr) {
            now += cur.len;
            printf("%lld %lld\n", cur.id, now);
            busy = false;
            if (!pq.empty()) { cur = pq.top(); pq.pop(); busy = true; }
        }
        if (busy) { cur.len -= (arr - now); now = arr; }   // 被打断，只跑了 arr-now 这么久
        else now = arr;                                    // 空闲到 arr

        Proc np{id, arr, len, pri};
        if (!busy) { cur = np; busy = true; }              // 空闲：直接开始
        else if (np.pri > cur.pri) { pq.push(cur); cur = np; }   // 严格更高才抢 CPU
        else pq.push(np);                                  // 否则排队
    }

    while (busy) {                       // 输入读完，把剩下的跑完
        now += cur.len;
        printf("%lld %lld\n", cur.id, now);
        busy = false;
        if (!pq.empty()) { cur = pq.top(); pq.pop(); busy = true; }
    }
    return 0;
}''',
    explain=[
        ("while (busy && now + cur.len <= arr)",
         "cur 会在 arr 之前（含恰好等于）跑完：先把它跑完、出结果，再从就绪队列取下一位。"
         "这一行等价于「时间跳跃」，把 O(时间) 的模拟压成 O(事件数)。"),
        ("cur.len -= (arr - now); now = arr;",
         "被打断：只跑了 arr − now 这么久。改的是「剩余时间」而不是原长——写成原长会让它多跑一遍。"),
        ("if (np.pri > cur.pri) { pq.push(cur); cur = np; }",
         "严格大于才抢占。题目说「优先级相同则新来的必须等待」，所以这里不能写 &gt;=。"),
        ("return x.arr > y.arr;",
         "同优先级时让到达早的排堆顶。比较器的方向与 sort 的 cmp 相反，这是 priority_queue 的老规矩。"),
        ("while (scanf(...) == 4)",
         "进程条数没给，读到文件结束为止。返回值等于 4 才说明这一行四个数都读到了。"),
        ("printf(\"%lld %lld\\n\", cur.id, now);",
         "按进程<b>结束</b>时间输出，所以每完成一个就立刻输出一次，不能攒到最后按进程号排。"),
    ],
    pitfalls=["逐秒模拟：时间值到 10⁸，进程一多就是 10¹² 次循环 → TLE。",
              "比较规则写反：抢占条件用 <code>&gt;=</code> 会让同优先级的新进程抢占 CPU；"
              "比较器第二关键字写成 <code>x.arr &lt; y.arr</code> 会让到达早的反而排在后面。",
              "用 int 存 now 和 len：结束时刻能到 10¹² 以上，溢出后输出负数。",
              "把被打断进程的剩余时间记成原长：它会多跑一遍，后面所有结束时刻全错。"],
    sample="输入：\n1 1 10 1\n2 2 3 5\n3 3 1 4\n输出：\n2 5\n3 6\n1 15",
)

CH = CH(
    "黑匣子", "P1801", "普及/提高-", "https://www.luogu.com.cn/problem/P1801",
    [P("Black Box 是一种原始的数据库。它能存一个整数数组，还有一个特殊的变量 i（初始为 0）。它支持两种操作："),
     P("<b>ADD(x)</b>：把 x 放进数组；<b>GET</b>：先把 i 加 1，然后输出数组中第 i 小的数。"),
     P("给定一个操作序列：先做 M 次 ADD，每次 ADD 之后可能紧跟若干次 GET。"
       "现在按顺序给出这 M 个被 ADD 的数，以及每次 GET 发生在第几次 ADD 之后，要求按顺序输出每次 GET 的结果。"),
     P("输入：第一行两个整数 M、N（1 ≤ N ≤ M ≤ 2×10<sup>5</sup>），分别是 ADD 的次数与 GET 的次数。"
       "第二行 M 个整数，依次是每次 ADD 的数（|x| ≤ 2×10<sup>9</sup>）。"
       "第三行 N 个整数 u<sub>1</sub> ≤ u<sub>2</sub> ≤ … ≤ u<sub>N</sub>（1 ≤ u<sub>j</sub> ≤ M），"
       "表示第 j 次 GET 紧跟在第 u<sub>j</sub> 次 ADD 之后。数据保证每次 GET 时数组里至少有 i 个数。"),
     P("输出：共 N 行，每行一个整数，依次是每次 GET 的答案。")],
    hint=["GET 要的是「第 i 小」，而 i 每次只加 1。这和例题里「前 i 个数的中位数」几乎是同一个问题。",
          "对顶堆的不变式可以推广：让大根堆里<b>恰好</b>放 i 个元素，它就是最小的 i 个，堆顶自然是第 i 小。",
          "ADD 时先随便塞进某一边并保持堆的性质；等到 GET 再按 i 调整两边的数量。x 可能为负，读入用 int，答案也用 int。"],
    idea=["把例题的不变式换掉：例题固定「big 的大小 = small 或 small + 1」，本题改成"
          "「<b>big 的大小恰好等于当前 GET 序号 i</b>」。这样 big 里就是最小的 i 个数，堆顶即第 i 小。",
          "ADD 阶段：x 比 big 堆顶小就进 big，否则进 small。此时 big 的大小可能大于或小于 i，先不管。",
          "GET 阶段：i 自增 1 之后调整——big 太小就从 small 的堆顶补，太大就把自己的堆顶送过去，"
          "直到 size(big) == i，输出 big.top()。",
          "为什么调整是 O(log n)：ADD 只做一次 push，GET 的调整次数等于 |size(big) − i|，"
          "而每次 GET 只让 i 加 1，累计的调整总量是 O(M)，摊到每次操作是 O(log n)。",
          "细节：u<sub>j</sub> 可以相等（同一次 ADD 后连续 GET），所以判断条件用 u[q] ≤ i 而不是 == i，"
          "并用 while 把这次 ADD 后面的所有 GET 都处理完。",
          "边界：只有 i 不超过已 ADD 个数时才会去 small 里取元素，所以 small 不会空——前提是 u 的含义没读错。"],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    int m, n;
    scanf("%d%d", &m, &n);

    vector<int> a(m + 1), u(n + 1);
    for (int i = 1; i <= m; ++i) scanf("%d", &a[i]);
    for (int j = 1; j <= n; ++j) scanf("%d", &u[j]);

    priority_queue<int> big;                                  // 存最小的 i 个数
    priority_queue<int, vector<int>, greater<int>> small;      // 存剩下的
    int q = 1;                                                 // 下一次要处理的 GET 编号

    for (int i = 1; i <= m; ++i) {
        // ADD a[i]
        if (big.empty() || a[i] <= big.top()) big.push(a[i]);
        else small.push(a[i]);

        // 第 i 次 ADD 之后可能有若干次 GET（u 可能重复）
        while (q <= n && u[q] <= i) {
            while ((int)big.size() < q) { big.push(small.top()); small.pop(); }  // 补到 q 个
            while ((int)big.size() > q) { small.push(big.top()); big.pop(); }    // 多的送回右边
            printf("%d\n", big.top());     // 第 q 小
            ++q;
        }
    }
    return 0;
}''',
    explain=[
        ("if (big.empty() || a[i] <= big.top())", "归类：比当前「第 i 小」还小的进左边。"
                                                 "这里用 ≤ 是为了让相等的元素也进 big，保持 big 里存的东西“够小”。"),
        ("while ((int)big.size() < q)", "big 不够 q 个，就从右边最小的（small 堆顶）补进来。补一次 size 加 1，最多补到 q。"),
        ("while ((int)big.size() > q)", "big 超过 q 个，把左边最大的（big 堆顶）送到右边。"
                                        "这两个 while 合起来保证 size(big) 最终恰好等于 q。"),
        ("u[q] <= i", "u 可能重复（同一次 ADD 后连续 GET），所以用 while + ≤ 一次处理干净。"
                      "写成 == i 且用 if 会漏掉后面的 GET。"),
        ("printf(\"%d\\n\", big.top())", "size(big) = q 时，big 就是最小的 q 个数，堆顶是第 q 小。"),
        ("vector<int> a(m + 1), u(n + 1)", "1 基下标，和 u<sub>j</sub> 的定义直接对应，省掉减一的换算。"),
    ],
    pitfalls=["GET 的调整只写了「补」没写「送」：x 特别小时一堆元素挤进 big，size(big) 会超过 q，"
              "big.top() 变成比第 q 小更小的数。",
              "把 <code>u[q] &lt;= i</code> 写成 <code>u[q] == i</code> 并用 if 判断：u 有重复值时漏掉 GET，输出行数不够。",
              "在 small 为空时调用 <code>small.top()</code>：只有 i 超过已 ADD 个数时才可能发生，"
              "也就是把 u 的定义读错（比如当成「第几次 GET 之后」）。",
              "x 用 int 读、答案用 int 输出是对的（|x| ≤ 2×10<sup>9</sup>），但若题目把范围放宽到 10<sup>18</sup> 就必须换 long long。",
              "读入格式：u 在第三行，别和 a 混着读。"],
    sample="输入：\n7 4\n3 1 -4 2 8 -1000 2\n1 2 6 6\n输出：\n3\n3\n1\n2",
)

LESSONS = [LESSON(
    98, "堆与对顶堆、启发式合并",
    "堆的第二层用法：两块堆拼成对顶堆，把「动态第 k 小」压到 O(log n)；多块堆拼起来时，"
    "用启发式合并（小并大）把总代价从 O(n²) 压到 O(n log² n)；再把同一笔账搬到树上（DSU on tree，O(n log n)），"
    "最后用左偏树把合并本身做到 O(log n)。",
    65, ["对顶堆", "中位数", "DSU on tree"], "提高",
    SEC, math=M, check=CHECK, challenge=CH, challenge2=CH2,
    refs=["《算法竞赛进阶指南》0x14：堆与可并堆、0x16：树上启发式合并",
          "《算法竞赛入门笔记》：优先队列与对顶堆",
          "《算法竞赛试炼场：洛谷300题精析》P1168、P1801 两题的精析",
          "《算法竞赛黄金法则：提高算法和思考力的77项技巧》：把合并的代价摊到“集合大小翻倍”上"],
)]
