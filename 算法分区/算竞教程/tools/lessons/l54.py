# -*- coding: utf-8 -*-
"""第 54 节 · 线性基（三卡联动精简模板）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "把整数看成模 2 域 F<sub>2</sub> 上的二进制向量，异或运算就是向量加法。<b>线性基</b>本质上是 F<sub>2</sub> 上的极简高斯消元结果："
    "它能把任意规模的整数集合压缩成最多 log<sub>2</sub> V + 1（64 位下最多 63）个基向量，并完整保留原集合所能异或出的全部数值。"
    "本节按三个递进主题展开：<b>异或线性基构造与最大异或和</b>、<b>对角化重建（第 k 小异或与方案计数）</b>，以及<b>带权贪心线性基与前缀/树上线性基</b>。"
))
SEC.append(Q(
    "线性基把「选任意子集求异或」的指数级 2<sup>n</sup> 空间，压缩为最多 63 个按最高位一一对齐的独立开关，插入、查最值与查第 k 小全部在 O(log V) 内完成。"
))

# ================================================================ 主题 1：异或线性基与最大异或和
SEC.append(INTRO(
    "异或线性基：把任意整数集压缩成最多 63 个按位对齐的基向量",
    what=[
        P("设整数值域为 [0, 2<sup>B+1</sup> - 1]，数组 <code>p[B..0]</code> 维护一组基向量，满足三条核心约束："
          "① 原集合任一非空子集的异或和都能由 <code>p[]</code> 中若干元素异或得到；"
          "② 任意非零 <code>p[i]</code> 的最高二进制 1 恰好位于第 i 位；"
          "③ <code>p[]</code> 中非零元素线性无关（任何非空子集异或和均不为 0）。")
    ],
    can=[L([
        "<b>插入与存在性判定</b>：单次 <code>insert(x)</code> / <code>contains(x)</code> 时间复杂度均为 O(B)，空间仅 O(B)；",
        "<b>最大 / 最小异或和</b>：O(B) 贪心求出原集合任意非空子集的最大异或和、最小异或和，以及与给定初值 v 异或后的最大值；",
        "<b>局限性</b>：普通线性基不支持直接删除元素（需要删除时改用线段树分治、离线时间戳前缀线性基或维护删除时刻）。"
    ])],
    frame=[
        C(r'''// 60 位异或线性基最小骨架
struct LinearBasis {
    static const int B = 60;
    unsigned long long p[B + 1]{};
    int cnt = 0;
    bool zero = false; // 是否存在非空子集异或和为 0

    bool insert(unsigned long long x) {
        for (int i = B; i >= 0; --i) {
            if (!((x >> i) & 1ULL)) continue;
            if (!p[i]) { p[i] = x; ++cnt; return true; }
            x ^= p[i];
        }
        zero = true;
        return false;
    }

    unsigned long long query_max(unsigned long long ans = 0) const {
        for (int i = B; i >= 0; --i)
            if ((ans ^ p[i]) > ans) ans ^= p[i];
        return ans;
    }
};''', "异或线性基基本框架"),
        T(["核心成员 / 操作", "含义与复杂度"], [
            ["<code>p[i]</code>", "最高位恰为第 i 位的基向量（0 表示该位暂无基）；空间 O(B)"],
            ["<code>cnt</code>", "当前线性基的秩（非零基向量个数），本质不同异或和共 2<sup>cnt</sup> 个"],
            ["<code>zero</code>", "是否存在插入失败（消元归零），决定非空子集能否异或出 0"],
            ["<code>insert(x)</code> / <code>query_max()</code>", "从高位 B 扫到低位 0，单次均 O(B)"],
        ]),
        DIAG("array",
             cap="依次插入 20(10100₂)、12(01100₂)、10(01010₂)、6(00110₂) 后的线性基 p[4..0]",
             cells=["p[4]=20 (10100)", "p[3]=12 (01100)", "p[2]=6 (00110)", "p[1]=0", "p[0]=0"],
             hl=[0, 1, 2],
             marks={0: "20 落位", 1: "12 落位", 2: "10^12=6 落位"},
             note="最后插入 6 时 6^p[2]=0，插入失败并置 zero=true；贪心求最大异或得 20^12^6=30 (11110₂)"),
    ],
    cover="覆盖：线性基三大性质 / 核心骨架 / 插入示意",
    think=[
        ("把同一批数字按不同顺序插入线性基，最终得到的数组 p[] 一定完全相同吗？原集合的最大异或和会受影响吗？",
         "结论：数组 p[] 的具体数值可能不同，但基的大小 cnt、张成空间以及最大/最小/第 k 小异或和完全相同。理由：不同顺序相当于对同一组向量做不同次序的初等列变换，虽然选出的具体基向量不同，但它们张成的线性空间是同一个子空间，维数（秩）与空间内极值都是空间不变量。常见错路：误以为两组数的线性基数组逐位不同就说明张成空间不同。"),
    ],
))

SEC.append(DERIVE(
    "线性基的核心推导：张成不变性与高位贪心最优性",
    [P("问题：原集合最多有 2<sup>n</sup> 个子集，为什么插入时不断把 x 异或已有基向量 p[i] 不会丢失任何可拼出的数，且求最大值只需按位贪心？")],
    [("① 张成空间不变性（消元不丢解）",
      [P("每当新元素 x 在第 i 位为 1 且 p[i] 非空时，用 <code>x' = x ^ p[i]</code> 替换 x。"
         "由于 <code>x = x' ^ p[i]</code> 且 <code>x' = x ^ p[i]</code>，任意包含 x 的异或组合都可以改写成包含 x' 和 p[i] 的组合，反之亦然。"
         "若最终 x 归零，说明它原本就能被现有基线性表出，删去它不缩小张成空间，同时记录 <code>zero = true</code>。")],
      [P("验证：前例中 10 被改写为 10^12 = 6 存入 p[2]，原数 10 仍可由 p[3]^p[2] = 12^6 精确还原。")]),
     ("② 为什么从高位到低位贪心一定得到最大异或和",
      [P("因为 <code>p[i]</code> 的最高位恰为第 i 位，且所有低于 i 的基向量 <code>p[0..i-1]</code> 在第 i 位及更高位全为 0，"
         "所以处理到第 i 位时，<b>此后任何操作都不可能再改变第 i 位及更高位的值</b>。"
         "又因 2<sup>i</sup> &gt; 2<sup>i-1</sup> + ··· + 2<sup>0</sup>，只要异或 p[i] 能让当前答案变大（即让第 i 位从 0 变 1），这一选择必然严格优于放弃第 i 位而换取所有更低位。")],
      [P("验证：手算前例 p[4]=20, p[3]=12, p[2]=6：ans 从 0 开始，0^20=20（变大）→ 20^12=24（变大）→ 24^6=30（变大），对应原集合子集 20^10=30，确为全局最大。")]),
     ("③ 最小非空异或和的判定",
      [P("若 <code>zero == true</code>，说明存在线性相关子集，其非空异或和为 0，这就是最小值 0；"
         "否则所有基向量线性无关，任何异或组合中最高位最低只能达到最小的非零基 <code>p[i]</code>（若异或入任何更高位基 p[j]，第 j 位变为 1 必然更大），故最小非空异或和就是下标最小的非零 <code>p[i]</code>。")],
      [P("验证：若集合为 {20, 12, 10}（不插入 6），zero=false，最小非零基 p[2]=6，确为所有非空子集的最小异或和。")])],
    [P("结论：线性基保证张成等价、最高位唯一且线性无关，单次插入与求最大/最小异或和均严格 O(B)。")],
    cover="覆盖：张成不变性 / 高位贪心证明 / 最小异或和",
    think=[
        ("如果把 query_max() 的循环顺序误写成从低位 i = 0 到高位 i = B，为什么会得出错误答案？",
         "结论：从低位往高位贪心会 WA。理由：高位基向量 p[j] 在低位也可能为 1，若先在低位把 ans 拼成较大值，后面遇到更高位基 p[j] 时为了把第 j 位置 1 而异或 p[j]，可能会把之前低位拼出的 1 意外翻成 0，且之后已经没有机会再用低位基修补。常见错路：只记得“异或变大就异或”，忘记循环必须从最高位 B 倒序扫描到 0。"),
    ],
))

SEC.append(WALK(
    "异或线性基落地：求子集最大异或和",
    [P('例题 · 【模板】线性基 · <a href="https://www.luogu.com.cn/problem/P3812" target="_blank" rel="noopener">洛谷 P3812</a> <span class="badge diff">提高+/省选-</span> —— 给定 n (1 ≤ n ≤ 50) 个非负整数（0 ≤ a<sub>i</sub> ≤ 2<sup>50</sup>），求任选若干个数（可全选或选 1 个）能得到的最大异或和。')],
    [("① 64 位无符号位移与插入消元",
      [C(r'''void insert(unsigned long long x) {
    for (int i = 50; i >= 0; --i) {
        if (!((x >> i) & 1ULL)) continue;
        if (!p[i]) { p[i] = x; return; }
        x ^= p[i];
    }
}''', "高位优先插入，使用 unsigned long long 防止符号位干扰"),
       DIAG("flow", cap="线性基插入消元、最大异或与对角化第 k 小执行流程", items=[
           "读入元素 x，进入插入循环 i = B downto 0",
           {"q": "x 的第 i 位为 1？", "yes": "检查槽位 p[i]", "no": "直接看下一位 i-1"},
           {"q": "p[i] == 0？", "yes": "存入 p[i] = x，++cnt，插入结束", "no": "x ^= p[i]，继续向低位消元"},
           "若循环结束仍未落位，置 zero = true",
           {"c": "query_max(): ans = max(ans, ans ^ p[i])", "t": "求最大异或：从 B 到 0 贪心取大"},
           {"c": "rebuild() → kth(k)", "t": "求第 k 小：先把高位含低位 1 消干净，再按 k 的二进制位拼接"},
       ])],
      [P("本题数据上限为 2<sup>50</sup>，必须用 <code>unsigned long long</code> 或 <code>long long</code> 并写成 <code>(x >> i) &amp; 1ULL</code>，绝不能写 32 位的 <code>1 &lt;&lt; i</code>。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    unsigned long long p[55] = {};
    for (int k = 0; k < n; ++k) {
        unsigned long long x;
        cin >> x;
        for (int i = 50; i >= 0; --i) {
            if (!((x >> i) & 1ULL)) continue;
            if (!p[i]) {
                p[i] = x;
                break;
            }
            x ^= p[i];
        }
    }
    unsigned long long ans = 0;
    for (int i = 50; i >= 0; --i) {
        if ((ans ^ p[i]) > ans) ans ^= p[i];
    }
    cout << ans << '\n';
    return 0;
}''', "洛谷 P3812 完整可编译代码（C++17）")],
      [P("时间复杂度 O(n log V)，n = 50 时总循环不超过 2600 次；即使 n = 10<sup>6</sup> 也只需约 5×10<sup>7</sup> 次位运算，速度极快。")])],
    [P("竞赛用法：见到「选子集最大化异或和」「从图中选任意环与路径异或最大化」，第一反应就是把可选向量丢进线性基求 <code>query_max()</code>。")],
    cover="覆盖：洛谷 P3812 / 异或线性基基础落地",
    tags=["模型：最大异或和", "O(n log V)", "坑：1ULL位移防溢出"],
    think=[
        ("代码里如果把 <code>(x &gt;&gt; i) &amp; 1ULL</code> 写成 <code>x &amp; (1 &lt;&lt; i)</code>，在洛谷 P3812 中会触发什么 Bug？",
         "结论：当 i ≥ 31 时会发生 32 位有符号整数移位未定义行为（UB）并溢出，直接导致高位全错、WA。理由：整数字面量 1 的类型是 32 位 int，左移 31 位以上在 C++ 中属于未定义行为，通常会回绕成低位或 0，完全检测不到 2^31 到 2^50 的比特位。常见错路：写 30 位以内的题习惯了 1 << i，换到 60 位题忘了改成 1ULL << i 或 (x >> i) & 1。"),
    ],
))

# ================================================================ 主题 2：对角基、第 k 小与方案计数
SEC.append(INTRO(
    "对角化线性基（行最简形）：求本质不同异或个数、第 k 小与合并",
    what=[
        P("普通线性基只是上三角形式：高位基 <code>p[j]</code> 在低位主元 i 上可能仍为 1。"
          "仿照高斯-约旦消元，把每个高位基 <code>p[j]</code> 中包含低位主元 i 的比特全部用 <code>p[j] ^= p[i]</code> 消成 0，"
          "再把所有非零基按从低到高收集到紧凑数组 <code>d[0..sz-1]</code> 中，就得到<b>对角化线性基</b>。"
          "此外，两个线性基 A 与 B 合并只需把 B 中所有非零基逐一插入 A，耗时 O(B<sup>2</sup>)。")
    ],
    can=[L([
        "<b>本质不同异或和计数</b>：含 0 共 2<sup>cnt</sup> 个（若要求非空子集且 <code>zero == false</code> 则为 2<sup>cnt</sup> - 1 个）；",
        "<b>第 k 小异或和查询</b>：O(B<sup>2</sup>) 一次性对角化后，每次查询只需按 k 的二进制位拼接 <code>d[i]</code>，单次 O(B)；",
        "<b>区间 / 树上可合并性</b>：支持放进线段树、ST 表或点分治节点中，单次合并 O(B<sup>2</sup>)。"
    ])],
    frame=[
        C(r'''// 对角化重建 + 查询第 k 小非空子集异或和（无解返回 -1）
vector<unsigned long long> d;
void rebuild() {
    d.clear();
    for (int i = B; i >= 0; --i) {
        if (!p[i]) continue;
        for (int j = i - 1; j >= 0; --j)
            if (p[j] && ((p[i] >> j) & 1ULL)) p[i] ^= p[j];
    }
    for (int i = 0; i <= B; ++i)
        if (p[i]) d.push_back(p[i]);
}

long long kth(unsigned long long k) {
    if (zero) --k; // 0 占去第 1 小，后续排名整体前移 1
    if (k == 0) return 0;
    if (d.size() < 63 && k >= (1ULL << d.size())) return -1;
    unsigned long long ans = 0;
    for (size_t i = 0; i < d.size(); ++i)
        if ((k >> i) & 1ULL) ans ^= d[i];
    return (long long)ans;
}''', "对角化线性基与第 k 小查询骨架"),
        T(["边界情形", "正确处理方式"], [
            ["<code>zero == true</code>（能异或出 0）", "第 1 小是 0，先 <code>--k</code>；若 k 变 0 直接返回 0"],
            ["<code>zero == false</code>（不能异或出 0）", "k 直接按 1..(2<sup>sz</sup> - 1) 映射到非空子集，不减 1"],
            ["<code>k ≥ 2<sup>sz</sup></code>（含减 1 后）", "不同异或和总数不足 k 个，返回 -1（注意 sz ≥ 63 时不能移位）"],
        ]),
    ],
    cover="覆盖：对角化重建 / 第 k 小异或和 / 线性基合并",
    think=[
        ("查询第 k 小非空子集异或和时，为什么要额外记录布尔变量 zero 并在 zero 为真时先令 k--？",
         "结论：因为题目通常统计的是「非空子集」的异或和，而空集本身不在合法集合内，但 0 能否由非空子集拼出取决于原集合是否线性相关。理由：若原集合线性无关（zero == false），任意非空子集异或和都大于 0，最小的合法值对应二进制编码 k = 1；若线性相关（zero == true），0 是合法的第 1 小值，对应编码 0，因此必须把询问排名减 1 才能对齐编码。常见错路：忘了判断 zero，或误以为数组里有 0 才算 zero == true（实际任意线性相关如 {1,2,3} 也会让 zero == true）。"),
    ],
))

SEC.append(DERIVE(
    "对角基唯一表示定理：为什么消成行最简形就能按 k 的二进制位直接取值",
    [P("问题：普通上三角线性基已经满足最高位互不相同，为什么不能直接按 k 的二进制位把非零基异或起来当第 k 小？")],
    [("① 上三角基的反例与干扰机制",
      [P("考虑前例上三角基 <code>p[4]=20(10100), p[3]=12(01100), p[2]=6(00110)</code>。"
         "若直接按编码取：编码 2（只取 p[3]）得 12(01100)，编码 3（取 p[3]^p[2]）得 10(01010) &lt; 12！顺序竟然倒挂了。"
         "原因在于 <code>p[3]</code> 在 <code>p[2]</code> 的主元位（第 2 位）上为 1，异或 <code>p[2]</code> 反而把第 2 位从 1 翻成 0 导致数值变小。")],
      [P("验证：对角化后 p[3] 变为 12^6 = 10(01010)，p[4] 变为 20^6 = 18(10010)，此时 p[4], p[3], p[2] 在彼此的主元位 {4,3,2} 上全部为 0。")]),
     ("② 对角化后的严格保序双射",
      [P("对角化后，设第 i 个基 <code>d[i]</code> 的主元位为 b<sub>i</sub>（b<sub>0</sub> &lt; b<sub>1</sub> &lt; ··· &lt; b<sub>sz-1</sub>）。"
         "因为其他基向量在 b<sub>i</sub> 位全为 0，所以编码 k 对应的异或和 <code>f(k) = ⊕<sub>k的第i位=1</sub> d[i]</code> 在主元位 b<sub>i</sub> 上的比特<b>恰好等于 k 的第 i 位</b>。"
         "比较任意两编码 k<sub>1</sub> &lt; k<sub>2</sub>，在它们最高不同位 t 上必有 k<sub>1</sub> 为 0、k<sub>2</sub> 为 1，而所有高于 b<sub>t</sub> 的比特位完全一致，因此必有 f(k<sub>1</sub>) &lt; f(k<sub>2</sub>)。")],
      [P("验证：前例对角基 d=[6(00110), 10(01010), 18(10010)]，按 k=1..7 依次生成 6, 10, 12, 18, 20, 24, 30，严格递增无一倒挂。")])],
    [P("结论：对角化线性基把二进制编码 k ∈ [0, 2<sup>sz</sup>-1] 严格单调双射到全部 2<sup>sz</sup> 个不同异或和，使方案计数与第 k 小查询同时落定。")],
    cover="覆盖：对角化必要性 / 严格单调双射证明",
))

SEC.append(WALK(
    "用法 · 线性基计数与对角基拓展落地",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3857" target="_blank" rel="noopener">洛谷 P3857 [TJOI2008] 彩灯</a> <span class="badge diff">提高+</span> —— 有 n 盏初始熄灭的灯与 m 个开关（1 ≤ n, m ≤ 50），每个开关用长度 n 的 <code>O</code>/<code>X</code> 串表示它控制的灯（按下会翻转对应灯的亮灭），求所有开关组合能产生的不同亮灯状态数 mod 2008。')],
    [("① 把每个开关压成二进制向量插入线性基",
      [C(r'''unsigned long long mask = 0;
for (int j = 0; j < n; ++j)
    if (s[j] == 'O') mask |= (1ULL << j);
lb.insert(mask);''', "每个开关对应一个 n 位 F₂ 向量")],
      [P("同一开关按两次等于没按，故所有开关组合能达成的亮灯状态恰好构成这 m 个向量（含全不按对应的 0 向量）的线性张成空间，大小严格等于 2<sup>cnt</sup>。")]),
     ("② 完整程序（含可复用对角基与第 k 小接口）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct LinearBasis {
    static const int B = 55;
    unsigned long long p[B + 1]{};
    int cnt = 0;
    bool zero = false;
    vector<unsigned long long> d;

    void insert(unsigned long long x) {
        for (int i = B; i >= 0; --i) {
            if (!((x >> i) & 1ULL)) continue;
            if (!p[i]) { p[i] = x; ++cnt; return; }
            x ^= p[i];
        }
        zero = true;
    }

    void rebuild() {
        d.clear();
        for (int i = B; i >= 0; --i) {
            if (!p[i]) continue;
            for (int j = i - 1; j >= 0; --j)
                if (p[j] && ((p[i] >> j) & 1ULL)) p[i] ^= p[j];
        }
        for (int i = 0; i <= B; ++i)
            if (p[i]) d.push_back(p[i]);
    }

    long long kth(unsigned long long k) const {
        if (zero) --k;
        if (k == 0) return 0;
        if (d.size() < 63 && k >= (1ULL << d.size())) return -1;
        unsigned long long ans = 0;
        for (size_t i = 0; i < d.size(); ++i)
            if ((k >> i) & 1ULL) ans ^= d[i];
        return (long long)ans;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    if (!(cin >> n >> m)) return 0;
    LinearBasis lb;
    for (int i = 0; i < m; ++i) {
        string s;
        cin >> s;
        unsigned long long mask = 0;
        for (int j = 0; j < n; ++j)
            if (s[j] == 'O') mask |= (1ULL << j);
        lb.insert(mask);
    }
    cout << ((1ULL << lb.cnt) % 2008ULL) << '\n';
    return 0;
}''', "洛谷 P3857 完整可编译代码（C++17）")],
      [P("因为 cnt ≤ n ≤ 50，<code>1ULL &lt;&lt; lb.cnt</code> 不会溢出 64 位无符号整数；若题目还追问第 k 小状态，直接调用 <code>lb.rebuild()</code> 与 <code>lb.kth(k)</code> 即可。")])],
    [P("竞赛用法：见到「操作为按位异或/翻转，问能达成多少种不同状态」或「求第 k 小异或和」，先看秩 cnt 得 2<sup>cnt</sup>，需要排名则多写 10 行对角化。")],
    cover="覆盖：线性基计数与对角基 / 洛谷 P3857",
    tags=["模型：异或状态计数", "O(m log V)", "坑：空状态0是否计入"],
))

# ================================================================ 主题 3：带权贪心线性基与前缀线性基
SEC.append(INTRO(
    "带权贪心线性基与前缀线性基：从静态全局走向带权与区间/树上查询",
    what=[
        P("在基础线性基之上，竞赛中还有两类高频进阶形态："
          "一是<b>带权线性基</b>——每个向量附带权值 w<sub>i</sub>，要求选出一个线性无关子集使权值和最大，只需按权值降序贪心插入；"
          "二是<b>前缀线性基</b>——为每个基位额外记录时间戳/下标 <code>pos[i]</code>，插入时若新下标更靠右就与当前基交换并把旧基继续下推，从而实现 O(B) 查询任意区间 [l, r] 的最大异或和。")
    ],
    can=[L([
        "<b>最大权线性无关组</b>：O(n log n + nB) 解决「选出任意非空子集异或和不为 0 的最大权集合」（拟阵贪心最优基）；",
        "<b>静态区间 / 树上路径最大异或</b>：前缀线性基 O(nB) 预处理后，区间查询仅 O(B)；推广到树上按深度 <code>dep[u]</code> 贪心维护，任意路径查询只需合并两端点有效基，耗时 O(B<sup>2</sup>)，无需倍增套线性基的 O(B<sup>2</sup> log n)。"
    ])],
    frame=[
        C(r'''// 前缀 / 深度贪心线性基插入骨架（总是把更大 pos 留在高位）
void insert_prefix(unsigned long long p[], int pos[], unsigned long long x, int id) {
    for (int i = B; i >= 0; --i) {
        if (!((x >> i) & 1ULL)) continue;
        if (!p[i]) { p[i] = x; pos[i] = id; return; }
        if (pos[i] < id) {
            swap(p[i], x);
            swap(pos[i], id);
        }
        x ^= p[i];
    }
}
// 查询区间 [l, r] 最大异或：仅用前缀 r 中满足 pos[i] >= l 的基向量
unsigned long long query_range(const unsigned long long p[], const int pos[], int l) {
    unsigned long long ans = 0;
    for (int i = B; i >= 0; --i)
        if (pos[i] >= l && (ans ^ p[i]) > ans) ans ^= p[i];
    return ans;
}''', "前缀线性基核心框架"),
        DIAG("compare",
             cap="普通线性基 vs 带权贪心线性基 vs 前缀/树上线性基选型",
             left=("普通线性基 & 带权贪心线性基", [
                 "普通线性基：无序插入 O(nB)，求全局最大/最小/第 k 小异或",
                 "带权贪心线性基：先按权值降序排序 O(n log n)，再依次插入",
                 "适用：全局极值、Nim 博弈禁 0 异或、最大权线性无关组",
             ]),
             right=("前缀线性基 & 树上深度线性基", [
                 "前缀线性基：每个基位记最大下标 pos[i]，支持 O(B) 查任意 [l, r]",
                 "树上深度线性基：根到 u 记最大深度 pos[u][i]，查 (u,v) 只合一次 O(B²)",
                 "适用：区间最大异或、树上路径最大异或（吊打 O(B² log n) 倍增）",
             ])),
    ],
    cover="覆盖：带权贪心 / 前缀线性基 / 选型对比",
    think=[
        ("前缀线性基插入 (x, id) 时，若发现已有基的下标 pos[i] < id，交换后为什么要把被换出的旧基继续向低位消元插入，而不是直接覆盖丢弃？",
         "结论：若直接丢弃旧基，会破坏更长区间（左端点 l ≤ 旧 pos[i]）的张成空间导致 WA。理由：旧基向量虽然下标较小，但它在更低位仍可能贡献独立的线性方向；把它换出后用新基消去第 i 位再继续往下插入，既把更大下标留在了高位、又不丢失旧元素在低位能提供的任何独立信息。常见错路：交换后直接 return，导致包含旧下标的长区间答案偏小。"),
    ],
))

SEC.append(DERIVE(
    "带权贪心与前缀交换的正确性证明",
    [P("问题：按权降序贪心插入为什么不会错过更优组合？前缀线性基只取 <code>pos[i] ≥ l</code> 的基向量为什么不多也不少，恰好张成 [l, r]？")],
    [("① 拟阵交换性证明带权贪心最优",
      [P("向量空间中所有线性无关子集构成一个<b>线性拟阵</b>：若两组无关集满足 |I<sub>1</sub>| &lt; |I<sub>2</sub>|，则必存在 v ∈ I<sub>2</sub> \\ I<sub>1</sub> 使 I<sub>1</sub> ∪ {v} 仍线性无关。"
         "反证：设按权降序贪心选出集合 G，某最优解 O 与 G 在前 k-1 大元素选择一致，而在第 k 步贪心选了 x 而 O 未选 x。"
         "因为 x 不能被前 k-1 个已选元素表出，把 x 加入 O 后必产生唯一线性相关回路，且该回路中至少含一个排在 x 之后（权值 ≤ w<sub>x</sub>）的元素 y。"
         "用 x 替换 y 后仍是合法无关集且总权值不降，反复替换即证 G 必为最大权基。")],
      [P("验证：若 3 个向量为 (id=1,w=10)、(id=2,w=8)、(id=3,w=9)，降序依次插入 1(成功+10)、3(成功+9)、2(2=1^3 失败)，得 19，优于先插 1 和 2 得到的 18。")]),
     ("② 前缀线性基的「无污染 + 全覆盖」不变量",
      [P("观察 <code>insert_prefix</code> 的每一步消元：无论是否发生交换，执行 <code>x ^= p[i]</code> 时，被修改的向量 <code>x</code> 的下标 <code>id</code> <b>永远小于等于</b> <code>pos[i]</code>。"
         "由此立得两条不变量：① 任意满足 <code>pos[i] ≥ l</code> 的基向量，历史上只和下标 ≥ l 的向量异或过，绝不含 [1, l-1] 的污染成分；"
         "② 任意下标在 [l, r] 内的原元素，插入时只会与下标 ≥ l 的基向量互相消元，若无法落位说明已被 <code>pos[i] ≥ l</code> 的基线性表出。")],
      [P("验证：对树上根到 u 的路径维护深度 pos[u][i]，取 l = dep[lca(u, v)]，上述两条不变量原样成立，直接给出路径 w → u 的精确线性基。")])],
    [P("结论：按权降序贪心必得最大权线性无关组；按最大下标/深度交换下推维护的前缀线性基，严格无污染地覆盖任意后缀区间 [l, r]。")],
    cover="覆盖：拟阵贪心证明 / 前缀线性基不变量",
))

SEC.append(WALK(
    "用法 · 带权贪心线性基落地",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4570" target="_blank" rel="noopener">洛谷 P4570 [BJWC2011] 元素</a> <span class="badge diff">提高+/省选-</span> —— 给出 n (n ≤ 1000) 块矿石，每块有序号 id (≤ 10<sup>18</sup>) 与魔力值 val，要求选出若干块矿石使任意非空子集的序号异或和均不为 0，求最大魔力值总和。')],
    [("① 按魔力值降序排序并贪心插入",
      [C(r'''sort(a.begin(), a.end(), [](const Stone &x, const Stone &y) {
    return x.val > y.val;
});
long long ans = 0;
for (const auto &s : a) {
    if (insert(s.id)) ans += s.val;
}''', "按权降序尝试插入线性基")],
      [P("「任意非空子集异或和均不为 0」等价于所选序号向量在 F<sub>2</sub> 上线性无关，直接套用拟阵按权降序贪心定理即可。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

struct Stone {
    unsigned long long id;
    long long val;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    vector<Stone> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i].id >> a[i].val;
    sort(a.begin(), a.end(), [](const Stone &x, const Stone &y) {
        return x.val > y.val;
    });

    unsigned long long p[64] = {};
    long long ans = 0;
    for (const auto &s : a) {
        unsigned long long x = s.id;
        bool ok = false;
        for (int i = 62; i >= 0; --i) {
            if (!((x >> i) & 1ULL)) continue;
            if (!p[i]) {
                p[i] = x;
                ok = true;
                break;
            }
            x ^= p[i];
        }
        if (ok) ans += s.val;
    }
    cout << ans << '\n';
    return 0;
}''', "洛谷 P4570 完整可编译代码（C++17）")],
      [P("时间复杂度 O(n log n + n log V)，n = 1000 时瞬间跑完；序号可达 10<sup>18</sup> &lt; 2<sup>60</sup>，扫描位从 62 到 0 留足余量。")])],
    [P("竞赛用法：见到「任意非空子集异或和不为 0」且带点权极值，立刻翻译为「求最大权线性无关组」，排序 + 线性基 15 行搞定。")],
    cover="覆盖：带权贪心线性基 / 洛谷 P4570",
    tags=["模型：最大权无关组", "O(n log n + n log V)", "坑：序号10¹⁸用ULL"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（位移溢出）：</b>写 <code>1 &lt;&lt; i</code> 而非 <code>1ULL &lt;&lt; i</code> 或 <code>(x &gt;&gt; i) &amp; 1ULL</code>，只要值域超过 2<sup>30</sup> 立刻发生 UB 与 WA。",
    "<b>错 2（第 k 小未对角化或漏判 zero）：</b>直接用普通上三角线性基按 k 的二进制位异或会导致顺序错乱；忘记在 <code>zero == true</code> 时执行 <code>--k</code> 会导致所有排名偏移 1。",
    "<b>错 3（最高位上界开小）：</b>例如 10<sup>18</sup> 需要用到第 59 位（2<sup>60</sup> &gt; 10<sup>18</sup>），把 B 习惯性写成 30 或 50 会直接丢失最高位。",
    "<b>错 4（前缀线性基交换后直接返回）：</b>把旧基从 <code>p[i]</code> 换出后必须继续消元并往低位插入，若直接 <code>return</code> 会丢掉低位独立基向量。",
]))

SEC.append(REPRO(
    "关掉页面默写线性基完整结构体（含 insert、query_max、rebuild、kth 与 merge），并用 n ≤ 18 的暴力枚举子集程序对拍 1000 组随机数据。",
    "再独立默写前缀线性基，对拍验证随机序列的 500 次任意区间 [l, r] 最大异或查询，并刻意注释掉交换后的下推逻辑观察反例。",
))

M = MATH("数学补给：线性基的秩、合并代价与空间估算", [
    P("<b>1. 维数上界：</b>F<sub>2</sub><sup>B+1</sup> 空间的维数为 B+1，因此无论原集合有多少个数（哪怕 n = 10<sup>6</sup>），其极大线性无关组至多包含 B+1 个向量（64 位整数至多 63 个）。"),
    P("<b>2. 合并与树上查询复杂度：</b>两个大小至多为 B 的线性基合并耗时 O(B<sup>2</sup>)（实际常数因空位和提前 break 往往不到 B<sup>2</sup>/4）。"
      "在树上路径查询题（如 P3292，n = 2×10<sup>4</sup>, q = 2×10<sup>5</sup>, B = 60）中，若用倍增套线性基每次查询合并 O(log n) 个基需 O(qB<sup>2</sup> log n) 易卡常；"
      "改用树上深度前缀线性基后，每个节点只存一份从根出发的基，单次查询只需求 LCA 后合并两份基，复杂度降至 O(q(log n + B<sup>2</sup>))，速度提升一个量级。"),
    P("<b>3. 空间估算：</b>树上深度前缀线性基存 20005 个节点的 61 位 <code>p</code>（8B）与 <code>pos</code>（4B），总内存仅约 15 MB。"),
])

CHECK = [
    "能不看页面口述线性基的三条性质，并独立证明「张成不变性」与「从高位到低位贪心求最大异或」的正确性。",
    "能独立写出对角化重建与第 k 小异或和查询，并准确处理 zero 偏移与 k ≥ 2^sz 越界。",
    "能把「任意非空子集异或不为 0」转化为拟阵带权贪心，并能写出区间/树上前缀线性基。",
]

CH1 = CH(
    "[CQOI2013] 新Nim游戏", "P4301", "提高+/省选-",
    "https://www.luogu.com.cn/problem/P4301",
    [P("有 k (1 ≤ k ≤ 100) 堆火柴，第 i 堆有 a<sub>i</sub> (1 ≤ a<sub>i</sub> ≤ 10<sup>9</sup>) 根。"
       "第一回合先手可拿走若干整堆（可不拿，但不能全拿光），第二回合后手也可拿走若干整堆（不能全拿光），之后双方按标准 Nim 规则轮流取火柴。"
       "先手希望必胜且第一回合拿走的火柴总数尽量少，求最少拿走多少根（若无法必胜输出 -1）。")],
    sample="输入：\n6\n5 5 6 6 5 5\n\n输出：\n21",
    hint=[
        "回顾标准 Nim 必胜条件：轮到某方操作时所有堆异或和为 0 则必败。后手在第二回合能任意挑选留下的非空子集！",
        "因此先手第一回合结束后，剩下的火柴堆中绝对不能存在任何非空子集异或和为 0——等价于留下的集合线性无关。",
    ],
    idea=[
        "只要第一回合留下的火柴堆中存在一个非空子集异或和为 0，后手在第二回合就可以把该子集之外的堆全部拿走，把异或和为 0 的必败态留给先手。",
        "反之，若先手留下的火柴堆任意非空子集异或和均不为 0（即线性无关），那么无论后手在第二回合留下哪几个非空堆，异或和都必然非零，先手在随后的标准 Nim 中必胜。",
        "最小化拿走的火柴总数等价于最大化留下的线性无关子集的火柴总数：把 a<sub>i</sub> 按降序排序后贪心插入 30 位线性基，插入失败的堆全部累加到答案（因 a<sub>i</sub> ≥ 1，至少最大堆能插入，必不会全拿光）。",
        "时间复杂度 O(k log k + k log V)，空间 O(k)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int k;
    if (!(cin >> k)) return 0;
    vector<long long> a(k);
    for (int i = 0; i < k; ++i) cin >> a[i];
    sort(a.begin(), a.end(), greater<long long>());

    long long p[32] = {};
    long long removed = 0;
    for (long long v : a) {
        long long x = v;
        bool ok = false;
        for (int i = 30; i >= 0; --i) {
            if (!((x >> i) & 1LL)) continue;
            if (!p[i]) {
                p[i] = x;
                ok = true;
                break;
            }
            x ^= p[i];
        }
        if (!ok) removed += v;
    }
    cout << removed << '\n';
    return 0;
}''',
    explain=[
        ("sort(a.begin(), a.end(), greater<long long>());", "按火柴数降序排序，优先把大堆保留进线性无关组"),
        ("if (!ok) removed += v;", "无法插入线性基的堆必须被先手在第一回合拿走，用 long long 防累加溢出"),
    ],
    pitfalls=[
        "把答案 removed 定义成 int，虽然单堆 ≤ 10^9，但 k = 100 堆总和可达 10^11 导致溢出。",
        "忘记排降序就直接插入线性基，导致保留了小堆而拿走了大堆。",
    ],
)

CH2 = CH(
    "[SCOI2016] 幸运数字", "P3292", "省选-",
    "https://www.luogu.com.cn/problem/P3292",
    [P("给出一棵 n (1 ≤ n ≤ 20000) 个点的树，每个点有幸运数字 G<sub>i</sub> (0 ≤ G<sub>i</sub> ≤ 2<sup>60</sup>)。"
       "有 q (1 ≤ q ≤ 200000) 次询问，每次给出两点 x, y，求 x 到 y 简单路径上任选若干节点权值能得到的最大异或和。")],
    sample="输入：\n4 2\n11 5 7 9\n1 2\n1 3\n1 4\n2 3\n1 4\n\n输出：\n14\n11",
    hint=[
        "如果用倍增 LCA 同时在每个 2^k 步上维护线性基，单次查询要合并 O(log n) 个基、复杂度 O(q · 60² · log n) 容易卡常。",
        "改用树上深度前缀线性基：每个点 u 只维护从根到 u 路径的线性基，按节点深度 dep 贪心把更深的点留在高位！",
    ],
    idea=[
        "以 1 为根做 BFS（避免递归栈风险），维护倍增祖先表 up[u][k] 与深度 dep[u]，同时把父节点的前缀线性基 (p[fa], pos[fa]) 复制给 u 并插入 (G[u], dep[u])。",
        "插入时若遇到 pos[u][i] < depth，就交换 (p[u][i], pos[u][i]) 与 (x, depth)，再令 x ^= p[u][i] 继续向低位消元。",
        "回答询问 (x, y) 时，先 O(log n) 求出 w = lca(x, y) 及深度 d = dep[w]：x 处所有满足 pos[x][i] ≥ d 的基恰好张成路径 w→x，y 处所有满足 pos[y][i] ≥ d 的基恰好张成路径 w→y。",
        "将这两组有效基合并进临时线性基 cur（仅需一次 O(B²) 合并，重复计入 w 不影响张成空间），最后 O(B) 贪心求最大异或即可；总时间 O((n + q) log n + qB²)。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 20005;
const int LOGN = 16;
const int B = 60;

long long g[MAXN];
long long p[MAXN][B + 1];
int pos[MAXN][B + 1];
int up[MAXN][LOGN], dep[MAXN];
vector<int> adj[MAXN];

void insert_node(int u, long long x, int depth) {
    for (int i = B; i >= 0; --i) {
        if (!((x >> i) & 1LL)) continue;
        if (!p[u][i]) {
            p[u][i] = x;
            pos[u][i] = depth;
            return;
        }
        if (pos[u][i] < depth) {
            swap(p[u][i], x);
            swap(pos[u][i], depth);
        }
        x ^= p[u][i];
    }
}

int lca(int u, int v) {
    if (dep[u] < dep[v]) swap(u, v);
    int diff = dep[u] - dep[v];
    for (int k = 0; k < LOGN; ++k)
        if ((diff >> k) & 1) u = up[u][k];
    if (u == v) return u;
    for (int k = LOGN - 1; k >= 0; --k) {
        if (up[u][k] != up[v][k]) {
            u = up[u][k];
            v = up[v][k];
        }
    }
    return up[u][0];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (!(cin >> n >> q)) return 0;
    for (int i = 1; i <= n; ++i) cin >> g[i];
    for (int i = 1; i < n; ++i) {
        int u, v;
        cin >> u >> v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }

    queue<int> que;
    dep[1] = 1;
    insert_node(1, g[1], 1);
    que.push(1);
    while (!que.empty()) {
        int u = que.front();
        que.pop();
        for (int v : adj[u]) {
            if (v == up[u][0]) continue;
            up[v][0] = u;
            dep[v] = dep[u] + 1;
            for (int k = 1; k < LOGN; ++k)
                up[v][k] = up[up[v][k - 1]][k - 1];
            memcpy(p[v], p[u], sizeof(p[u]));
            memcpy(pos[v], pos[u], sizeof(pos[u]));
            insert_node(v, g[v], dep[v]);
            que.push(v);
        }
    }

    while (q--) {
        int x, y;
        cin >> x >> y;
        int w = lca(x, y);
        int d = dep[w];
        long long cur[B + 1] = {};
        for (int i = 0; i <= B; ++i)
            if (pos[x][i] >= d) cur[i] = p[x][i];
        for (int i = 0; i <= B; ++i) {
            if (pos[y][i] < d) continue;
            long long val = p[y][i];
            for (int j = i; j >= 0; --j) {
                if (!((val >> j) & 1LL)) continue;
                if (!cur[j]) { cur[j] = val; break; }
                val ^= cur[j];
            }
        }
        long long ans = 0;
        for (int i = B; i >= 0; --i)
            if ((ans ^ cur[i]) > ans) ans ^= cur[i];
        cout << ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("if (pos[u][i] < depth) { swap(p[u][i], x); swap(pos[u][i], depth); }", "优先把更深节点留在高位，确保任意深度 ≥ d 的子集无污染且完整张成路径 w → u"),
        ("for (int j = i; j >= 0; --j)", "p[y][i] 的最高位恰为 i，合并时直接从第 i 位开始消元可减半常数"),
        ("dep[1] = 1;", "令根节点深度从 1 起算，从而默认初始值 pos=0 天然小于任意合法 d=dep[w]"),
    ],
    pitfalls=[
        "令根节点深度 dep[1] = 0，导致空基槽的 pos=0 满足 pos >= dep[1]，把 0 当成有效基（虽不影响结果但语义混乱，且某些变体计数会错）。",
        "合并 y 的基到 cur 时忘记按 pos[y][i] >= d 过滤，把 LCA 之上祖先节点的值混入路径答案。",
    ],
)

LESSONS = [LESSON(
    54, "线性基",
    "掌握异或线性基的构造与最大异或和、对角化重建求第 k 小与方案计数，以及带权拟阵贪心和前缀/树上线性基。",
    75, ["线性基", "异或最值", "第k小异或"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 线性基", "《算法竞赛进阶指南》高斯消元与线性空间"],
)]
