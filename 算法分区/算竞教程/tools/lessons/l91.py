# -*- coding: utf-8 -*-
"""第 91 节 · 手写哈希表、链表与跳表"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P(
    "上一节使用了 STL 的 <code>set</code> 与 <code>map</code>，但竞赛中常遇到三类 STL 兜不住的场景："
    "① 需要在序列已知节点旁 <code>O(1)</code> 插删（甚至在二维稀疏网格按行按列跳过空洞）；"
    "② <code>unordered_map</code> 模数固定、易在构造数据下退化到 <code>O(n^2)</code>；"
    "③ 需要期望 <code>O(log n)</code> 的动态有序集合与第 <code>k</code> 小查询，又不想写平衡树复杂旋转。"
))
SEC.append(P(
    "本节按三组主题依次闭环：<b>① 数组双向链表与十字链表</b> → <b>② 手写链式哈希表（拉链法 + 防碰撞扰动）</b>"
    " → <b>③ 跳表（Skip List）</b>，补齐静态数组池下的底层线性与索引结构。"
))
SEC.append(Q(
    "用数组下标替代真实指针，既能消除动态 new/delete 的常数与内存碎片，又能把链表的 O(1) 改指针和哈希表的 O(1) 定位发挥到极致。"
))

# ================================================================ 主题 1：双向链表与十字链表
SEC.append(INTRO(
    "数组双向链表与十字链表：用静态下标替代动态指针",
    what=[P("用静态数组下标 <code>1..n</code> 表示节点编号，以 <code>L[x]</code> / <code>R[x]</code> 存前驱后继、<code>0</code> 号作环状头尾哨兵的线性结构叫<b>数组双向链表</b>；"
            "在此基础上增加纵向指针 <code>U[u]</code> / <code>D[u]</code> 并为每行每列配哨兵头节点，把行链表与列链表正交织在一起，即<b>十字链表（Orthogonal List）</b>。")],
    can=[L([
        "已知节点编号时，<code>O(1)</code> 在其左/右侧插入或删除节点，首尾无需 <code>if</code> 特判；",
        "十字链表可在 <code>O(非零元数)</code> 空间存储稀疏矩阵，支持按行/按列双向遍历与 <code>O(1)</code> 四向摘除、可逆回溯恢复（DLX 精确覆盖基石）；",
        "全程静态数组池，零动态内存分配，缓存局部性远优于 <code>std::list</code>。",
    ])],
    frame=[
        C("// 双向链表：把新节点 x 插到 pos 右侧 & 删除 x\n"
          "L[x] = pos; R[x] = R[pos];\n"
          "L[R[pos]] = x; R[pos] = x;\n"
          "R[L[x]] = R[x]; L[R[x]] = L[x];\n\n"
          "// 十字链表：四向摘除节点 u（保留自身指针以便回溯恢复）\n"
          "R[L[u]] = R[u]; L[R[u]] = L[u];\n"
          "D[U[u]] = D[u]; U[D[u]] = U[u];", "双向链表与十字链表最小框架"),
        T(["结构", "核心数组", "典型用途与复杂度"], [
            ["数组双向链表", "L[N], R[N], del[N]", "已知位置 O(1) 插删、顺序遍历；0 号作头尾环哨兵"],
            ["十字链表", "L/R/U/D[K], 行列头哨兵", "稀疏矩阵转置/行列删除、Dancing Links（DLX）精确覆盖"],
        ]),
        DIAG("matrix", cap="十字链表表示 3x4 稀疏矩阵：仅存 4 个非零元，行链与列链正交穿越空位",
             head_row=["列头0", "列头1", "列头2", "列头3"],
             head_col=["行头0", "行头1", "行头2"],
             rows=[
                 ["(0,0)=5", "", "(0,2)=8", ""],
                 ["", "", "(1,2)=3", "(1,3)=7"],
                 ["(2,0)=9", "", "", ""],
             ],
             hl=[(0, 0), (0, 2), (1, 2), (1, 3), (2, 0)],
             note="例如 (0,2)=8 的四指针：L=(0,0), R=行头0, U=列头2, D=(1,2)；删除节点只需同时断行链与列链"),
    ],
    cover="覆盖：双向链表 / 0 号哨兵 / 十字链表结构",
    think=[
        ("为什么十字链表在存储稀疏矩阵做转置或行/列删除时，比邻接表 vector<pair<int,int>> 更灵活？",
         "结论：普通邻接表只能按行（或只按列）快速遍历，无法同时从行、列两个方向 O(1) 定位并摘除同一个元素。"
         "理由：十字链表让每个非零元同时位于其所在行双向链表和所在列双向链表中，既能 O(非零元个数) 沿行扫又能沿列扫，还能直接断开四向指针。"
         "常见错路：分别维护「行 vector」和「列 vector」两份拷贝，删除一个元素时要在另一侧二分或线性查找，破坏了 O(1) 删除特性。"),
    ],
))

SEC.append(DERIVE(
    "为什么 0 号哨兵与改链顺序能让双向/十字链表零特判且可逆",
    [P("问题：普通链表在表头或表尾插删都要写一堆 <code>head == nullptr</code> 特判，稍不留神就断链；二维精确覆盖还要求删掉整行整列后能原位恢复，如何做到？")],
    [("第一步：0 号环状哨兵与「先连新节点、再改原邻居」",
      [P("让 <code>0</code> 号节点同时充当最左与最右哨兵：初始 <code>R[0] = L[0] = 0</code>，任何真实节点的前驱后继永远合法，删除统一为两行 <code>R[L[x]] = R[x]; L[R[x]] = L[x];</code>。"
         "插入节点 <code>x</code> 到 <code>k</code> 右侧时，必须先写 <code>L[x] = k; R[x] = R[k];</code> 再改 <code>L[R[k]] = x; R[k] = x;</code>。")],
      [P("验证：若先写 <code>R[k] = x</code> 再读 <code>R[k]</code>，会把 <code>R[x]</code> 错连成自己形成死循环；把“插到 k 左侧”写成“插到 <code>L[k]</code> 右侧”，只需维护一个插入函数。")]),
     ("第二步：十字链表摘除不清空自身指针，实现 O(1) 原位恢复",
      [P("摘除节点 <code>u</code> 时只改了四个邻居的指向，<code>u</code> 自身的 <code>L[u], R[u], U[u], D[u]</code> 原封不动记住老邻居。"
         "按删除的逆序回溯时，只需写 <code>R[L[u]] = L[R[u]] = u; D[U[u]] = U[D[u]] = u;</code> 即可原位接回。")],
      [P("验证：前提是回溯恢复必须严格按摘除的逆序执行，这样 <code>L[u]</code> 等邻居此刻已回到链上，这正是 DLX 每次恢复都逆序遍历行/列的原因。")])],
    [P("静态数组下标 + 0 号环哨兵消除全部空指针特判；保留被摘节点的旧指针，让十字链表天然具备 <code>O(1)</code> 可逆回溯能力。")],
    cover="覆盖：改链顺序 / 0 号哨兵 / 十字链表可逆恢复",
))

SEC.append(WALK(
    "队列安排：数组双向链表 O(1) 实现任意位置插删",
    [P('例题 · 队列安排 · <a href="https://www.luogu.com.cn/problem/P1160" target="_blank" rel="noopener">洛谷 P1160</a> <span class="badge diff">普及-</span> —— '
       '初始队列仅有 1 号同学，依次将 <code>2..N</code>（<code>N ≤ 10⁵</code>）号同学插到某同学左/右侧，再执行 <code>M ≤ N</code> 次按编号删除（重复删除需忽略），输出最终队列。'),
     C("输入：\n4\n1 0\n2 1\n1 0\n2\n3\n3\n\n输出：\n2 4 1", "样例")],
    [("① 建立 0 号环状哨兵与重复删除标记 del[]",
      [P("编号天然是 <code>1..N</code>，直接拿编号当下标；初始把 <code>1</code> 号插在 <code>0</code> 号旁，另开 <code>del[x]</code> 拦截重复删除。"),
       C("const int MAXN = 100005;\n"
         "int L[MAXN], R[MAXN];\n"
         "bool del[MAXN];\n\n"
         "void init() { L[0] = R[0] = 1; L[1] = R[1] = 0; }", "哨兵初始化")],
      [P("样例中 3 号被删两次：若不判 <code>del[x]</code>，第二次用旧的 <code>L[3]/R[3]</code> 改指针会把后来插在中间的新同学直接跳过导致 WA。")]),
     ("② 统一插入与安全删除",
      [P("插到 <code>k</code> 左侧等价于插到 <code>L[k]</code> 右侧，统一调用 <code>insert_right(p == 0 ? L[k] : k, i)</code>。"),
       C("void insert_right(int pos, int x) {\n"
         "    L[x] = pos; R[x] = R[pos];\n"
         "    L[R[pos]] = x; R[pos] = x;\n"
         "}\n"
         "void erase_node(int x) {\n"
         "    if (del[x]) return;\n"
         "    del[x] = true;\n"
         "    R[L[x]] = R[x]; L[R[x]] = L[x];\n"
         "}", "统一插入与安全删除"),
       DIAG("flow", cap="队列安排插入与删除改指针流程", items=[
           "读入同学 i 与目标 k、方向 p",
           {"q": "p == 0（插到 k 左侧）？", "yes": "令 pos = L[k]", "no": "令 pos = k"},
           {"c": "L[i]=pos; R[i]=R[pos]; L[R[pos]]=i; R[pos]=i;", "t": "四行 O(1) 接好双向指针"},
           {"q": "删除 x 时 del[x] 是否为真？", "yes": "已删过，直接忽略", "no": "置 del[x]=true，R[L[x]]=R[x]; L[R[x]]=L[x]"},
       ])],
      [P("<code>L[R[pos]] = x</code> 必须写在 <code>R[pos] = x</code> 之前，否则原右邻居指针会丢失。")]),
     ("③ 完整可编译程序（从 R[0] 遍历回 0）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int L[MAXN], R[MAXN];
bool del[MAXN];

void insert_right(int pos, int x) {
    L[x] = pos;
    R[x] = R[pos];
    L[R[pos]] = x;
    R[pos] = x;
}

void erase_node(int x) {
    if (del[x]) return;
    del[x] = true;
    R[L[x]] = R[x];
    L[R[x]] = L[x];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    L[0] = R[0] = 1;
    L[1] = R[1] = 0;

    for (int i = 2; i <= n; ++i) {
        int k, p;
        cin >> k >> p;
        insert_right(p == 0 ? L[k] : k, i);
    }

    int m;
    cin >> m;
    while (m--) {
        int x;
        cin >> x;
        erase_node(x);
    }

    bool first = true;
    for (int u = R[0]; u != 0; u = R[u]) {
        if (!first) cout << ' ';
        cout << u;
        first = false;
    }
    cout << '\n';
    return 0;
}''', "洛谷 P1160 完整代码")],
      [P("样例手推：<code>[1] → [2,1] → [2,3,1] → [2,3,4,1] → 删 3 两次得 [2,4,1]</code>。时间复杂度严格 <code>O(N + M)</code>。")])],
    [P("竞赛用法：元素有唯一编号且只需在已知节点旁 <code>O(1)</code> 插删、最后顺序遍历，优先数组双向链表。")],
    cover="覆盖：洛谷 P1160 / 数组双向链表与哨兵写法",
    tags=["模型：双向链表", "O(N + M)", "坑：重复删除破坏链表"],
    think=[
        ("如果题目不保证所有节点编号都在 1..N，而是每次动态新增带权节点，数组链表还适用吗？",
         "结论：完全适用，只需加一个节点池计数器 tot 和权值数组 val[tot] 即可。"
         "理由：用 ++tot 分配新下标来代表节点，再配 L[tot]、R[tot]、val[tot] 三个静态数组，同样无需 new/delete，且缓存局部性远优于 std::list。"
         "常见错路：以为数组模拟链表只能拿元素值当下标；实际上只有「按编号直接定位」才需要编号与下标一致，普通节点池随时可以动态分配。"),
    ],
))

# ================================================================ 主题 2：手写链式哈希表
SEC.append(INTRO(
    "手写链式哈希表：数组拉链法与防碰撞映射",
    what=[P("用静态质数桶数组 <code>head[MOD]</code> 加链式前向星节点池 <code>nxt[] / keys[] / vals[]</code> 实现的拉链法哈希表，"
            "配合 <code>splitmix64</code> 位混合函数将任意 64 位整数（含负数）均匀映射到 <code>[0, MOD - 1]</code>。")],
    can=[L([
        "期望 <code>O(1)</code> 完成大值域键的插入、查找与计数（装填因子 <code>α ≤ 0.5</code> 时平均仅 1.25 次比较）；",
        "比 <code>std::map</code> 快数倍，且免疫针对 <code>unordered_map</code> 固定模数的卡哈希构造数据；",
        "配合记录用过的桶数组 <code>used[]</code> 或时间戳 <code>stamp[]</code>，实现多组数据 <code>O(n)</code> 极速清空。",
    ])],
    frame=[
        C("const int MOD = 200003, MAXN = 100005;\n"
          "int head[MOD], nxt[MAXN], val[MAXN], tot;\n"
          "long long keys[MAXN];\n\n"
          "int hash_idx(long long x) {\n"
          "    uint64_t u = (uint64_t)x + 0x9e3779b97f4a7c15ULL;\n"
          "    u = (u ^ (u >> 30)) * 0xbf58476d1ce4e5b9ULL;\n"
          "    u = (u ^ (u >> 27)) * 0x94d049bb133111ebULL;\n"
          "    return (int)((u ^ (u >> 31)) % MOD);\n"
          "}", "防碰撞拉链法哈希表最小框架"),
        T(["设计要点", "推荐做法与原因"], [
            ["桶数 MOD", "取 ≥ 2n 的质数（如 n=10⁵ 取 200003），将装填因子压到 ≤ 0.5"],
            ["防负数越界", "先强转为无符号 uint64_t 再混合取模，彻底杜绝负下标 RE"],
            ["多测清空", "记录用过的桶 used[] 逐个置 head[h] = 0，避免 memset O(MOD) 超时"],
        ]),
        DIAG("array", cap="拉链法哈希表结构（MOD = 7）：冲突键 12 与 5 挂在 5 号桶链表下",
             cells=["0→∅", "1→[8]", "2→∅", "3→[10]", "4→∅", "5→[12]→[5]", "6→[20]"],
             idx=True, hl=[5], marks={5: "12%7=5, 5%7=5 冲突拉链"},
             note="装填因子 α = n / MOD 控制在 0.5~1.0 时，单次查链期望长度仅 1~2 步"),
    ],
    cover="覆盖：拉链法数组池 / splitmix64 / 多测 O(n) 清空",
    think=[
        ("手写链式哈希表在多组测试数据下，如果每组都 memset(head, 0, sizeof(head)) 为什么可能会超时？怎么解决？",
         "结论：若测试组数 T = 10^4 而桶数 MOD = 10^6，每组 memset 耗时 O(MOD)，总计 10^10 次写操作直接 TLE。"
         "理由：大多数测试组实际插入的 n 远小于 MOD，清空整个百万级桶数组做了大量无用功。"
         "常见错路：只记得把 tot = 0 忘了清 head，或无脑 memset；正确解法是记录每组修改过的桶下标数组 used[]，本组结束后逐个置 head[h] = 0，或者维护时间戳 stamp[h] == cur_case，单组清空仅 O(n)。"),
    ],
))

SEC.append(DERIVE(
    "朴素取模为什么会越界与退化：防碰撞扰动与拉链比对",
    [P("问题：直接写 <code>h = x % MOD</code> 建哈希表，在竞赛中会立刻踩中哪两个致命坑？")],
    [("第一步：负数取模 RE 与等差同余卡成 O(n²)",
      [P("C++ 对负数取模仍得负数，直接访问 <code>head[h]</code> 越界 RE；若只取 <code>(x % MOD + MOD) % MOD</code>，出题人只要构造公差为 <code>MOD</code> 的等差数列就能把全部键塞进 0 号桶，使每次查链退化为 <code>O(n)</code>。")],
      [P("验证：先转 <code>uint64_t</code> 再经 <code>splitmix64</code> 多轮异或与大奇数乘法打散高位低位，任何规律等差数列都会均匀分布到全部桶中。")]),
     ("第二步：哈希碰撞不可避免，查链必须比对原键 keys[e]",
      [P("根据抽屉原理，大值域压进 <code>MOD</code> 个桶必然存在不同键落入同一桶。节点池编号 <code>tot</code> 从 <code>1</code> 开始，使 <code>head[h] == 0</code> 天然代表空桶，遍历链表时必须核对 <code>keys[e] == k</code>。")],
      [P("验证：当 <code>MOD ≥ 2n</code> 时装填因子 <code>α ≤ 0.5</code>，即使全表插满，单次查链平均只比对 1.25 次原键。")])],
    [P("<code>uint64_t</code> 转无符号 + <code>splitmix64</code> 扰动 + 质数桶 <code>MOD ≥ 2n</code> + 查链核对原键，构成稳定 <code>O(1)</code> 的竞赛手写哈希表。")],
    cover="覆盖：防卡哈希 / 负数取模 / 装填因子",
))

SEC.append(WALK(
    "用法 · 手写链式哈希表：O(1) 完成大值域映射与防碰撞查询",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P1918" target="_blank" rel="noopener">洛谷 P1918 保龄球</a> <span class="badge diff">普及-</span> —— '
       '给出 <code>n ≤ 10⁵</code> 个位置互不相同的瓶子数 <code>a[i] ≤ 10⁹</code>，随后 <code>Q ≤ 10⁵</code> 次询问某瓶子数 <code>m</code> 所在位置编号（不存在输出 <code>0</code>）。'),
     C("输入：\n5\n1 2 4 3 5\n2\n4\n7\n\n输出：\n3\n0", "样例")],
    [("① 配置质数桶与防碰撞哈希函数",
      [P("取质数 <code>MOD = 200003</code>（约为 <code>n</code> 的 2 倍），用 <code>splitmix64</code> 打散键值再取模。"),
       C("const int MOD = 200003, MAXN = 100005;\n"
         "int head[MOD], nxt[MAXN], val[MAXN], tot;\n"
         "long long keys[MAXN];\n\n"
         "int hash_idx(long long x) {\n"
         "    uint64_t u = (uint64_t)x + 0x9e3779b97f4a7c15ULL;\n"
         "    u = (u ^ (u >> 30)) * 0xbf58476d1ce4e5b9ULL;\n"
         "    u = (u ^ (u >> 27)) * 0x94d049bb133111ebULL;\n"
         "    return (int)((u ^ (u >> 31)) % MOD);\n"
         "}", "拉链哈希表配置")],
      [P("<code>uint64_t</code> 与位混合一举解决负数越界与同余碰撞两大隐患。")]),
     ("② 插入与查找沿桶链表核对原键",
      [P("找到相同 <code>keys[e] == k</code> 即更新或返回，否则头插新节点 <code>++tot</code>。"),
       C("void insert_kv(long long k, int v) {\n"
         "    int h = hash_idx(k);\n"
         "    for (int e = head[h]; e; e = nxt[e])\n"
         "        if (keys[e] == k) { val[e] = v; return; }\n"
         "    ++tot; keys[tot] = k; val[tot] = v;\n"
         "    nxt[tot] = head[h]; head[h] = tot;\n"
         "}\n"
         "int find_kv(long long k) {\n"
         "    int h = hash_idx(k);\n"
         "    for (int e = head[h]; e; e = nxt[e])\n"
         "        if (keys[e] == k) return val[e];\n"
         "    return 0;\n"
         "}", "拉链法插入与查找")],
      [P("<code>tot</code> 从 1 起编，全局静态数组默认全 0 即为空表，无需额外初始化。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 200003;
const int MAXN = 100005;

int head[MOD], nxt[MAXN], val[MAXN], tot;
long long keys[MAXN];

int hash_idx(long long x) {
    uint64_t u = (uint64_t)x + 0x9e3779b97f4a7c15ULL;
    u = (u ^ (u >> 30)) * 0xbf58476d1ce4e5b9ULL;
    u = (u ^ (u >> 27)) * 0x94d049bb133111ebULL;
    return (int)((u ^ (u >> 31)) % MOD);
}

void insert_kv(long long k, int v) {
    int h = hash_idx(k);
    for (int e = head[h]; e; e = nxt[e]) {
        if (keys[e] == k) {
            val[e] = v;
            return;
        }
    }
    ++tot;
    keys[tot] = k;
    val[tot] = v;
    nxt[tot] = head[h];
    head[h] = tot;
}

int find_kv(long long k) {
    int h = hash_idx(k);
    for (int e = head[h]; e; e = nxt[e]) {
        if (keys[e] == k) return val[e];
    }
    return 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    for (int i = 1; i <= n; ++i) {
        long long a;
        cin >> a;
        insert_kv(a, i);
    }
    int q;
    cin >> q;
    while (q--) {
        long long m;
        cin >> m;
        cout << find_kv(m) << '\n';
    }
    return 0;
}''', "洛谷 P1918 完整代码")],
      [P("装填因子 <code>0.5</code>，时间复杂度期望 <code>O(n + Q)</code>，空间约 <code>2.8 MB</code>。")])],
    [P("竞赛用法：折半搜索、BSGS、莫队替代离散化、状态压缩 DP 记忆化等高频查表场景，直接默写这套 25 行拉链哈希表。")],
    cover="覆盖：手写拉链法哈希表 / splitmix64 / 洛谷 P1918",
    tags=["模型：手写链式哈希表", "期望 O(1)", "坑：负数取模与卡哈希"],
    think=[
        ("开放寻址法（线性探测）与拉链法手写哈希表各有什么优缺点？",
         "结论：线性探测缓存命中率更高、只需两组数组，但装填因子超过 0.5 后性能急剧下降且删除麻烦；拉链法允许较高装填因子且天然支持删除与多组时间戳清空。"
         "理由：线性探测冲突时会聚集形成长探测段，删除元素必须留墓碑标记；拉链法只在桶内独立成链，互不干扰。"
         "常见错路：线性探测表开得太紧（如 n = 10^5 只开 100003），导致末尾插入不断探测退化甚至死循环。"),
    ],
))

# ================================================================ 主题 3：跳表（Skip List）
SEC.append(INTRO(
    "跳表（Skip List）：无旋转的期望 O(log n) 有序集合",
    what=[P("在有序单链表上叠加多层稀疏索引指针 <code>nxt[u][i]</code>，新节点通过随机抛硬币决定向上晋升的层高；"
            "若同时记录每条指针跨越的底层节点数 <code>span[u][i]</code>，即可支持名次统计。Redis 有序集合 <code>ZSET</code> 底层正是跳表。")],
    can=[L([
        "无需任何树旋转，仅靠一层 <code>for + while</code> 循环，期望 <code>O(log n)</code> 完成插入、删除、前驱与后继；",
        "附加跨度数组 <code>span[][]</code> 后，期望 <code>O(log n)</code> 支持查询元素排名与第 <code>k</code> 小；",
        "期望指针总数线性 <code>O(n)</code>（<code>p = 1/2</code> 时约 <code>2n</code>）。",
    ])],
    frame=[
        C("const int MAXN = 100005, MAXL = 18;\n"
          "int nxt[MAXN][MAXL], span[MAXN][MAXL], val[MAXN], tot;\n"
          "mt19937 rng(20261228);\n\n"
          "int rand_level() {\n"
          "    int lv = 1;\n"
          "    while (lv < MAXL && (rng() & 1)) ++lv;\n"
          "    return lv;\n"
          "}", "跳表节点池与随机定层高"),
        T(["核心数组 / 操作", "含义与复杂度"], [
            ["0 号头哨兵", "权值视为 -INF，不计入集合；各层查找均从 u = 0 起跳"],
            ["nxt[u][i] / span[u][i]", "u 在第 i 层的后继编号，以及跨过的底层节点数；空指针时 span 置 0"],
            ["六大平衡树操作", "插、删、查排名、第 k 小、严格前驱、严格后继均期望 O(log n)"],
        ]),
        DIAG("steps", cap="跳表查找 25 的自顶向下定位过程",
             items=[
                 "顶层 L3：从头哨兵起跳，右方 30 > 25，停在头哨兵下沉到 L2",
                 "中层 L2：向右跳到 15（15 < 25），下一跳 30 > 25，下沉到 L1",
                 "底层 L1：从 15 向右经 20 到达 25，命中目标",
                 "顺便在每层记录前驱 update[i]，方便 O(log n) 改链插入",
             ]),
    ],
    cover="覆盖：跳表结构 / 随机层高 / span 跨度数组",
    think=[
        ("跳表如果用 rand() % 2 决定层高，在 Windows 的 MinGW 环境下有什么隐患？",
         "结论：MinGW 下 RAND_MAX 仅 32767，且 rand() 低位周期性差，建议统一使用 C++17 的 mt19937 随机数引擎。"
         "理由：虽然抛硬币只看 1~2 比特，但 mt19937 均匀性更好、跨平台一致，配合 (rng() & 3) == 0（即 p = 1/4）还能减少指针内存占用并降低期望比较次数。"
         "常见错路：忘记用固定或随机种子初始化，或把层高上限 MAXL 设得太小（如 MAXL = 8），导致 n = 10^5 时顶层仍有数百节点退化。"),
    ],
))

SEC.append(DERIVE(
    "跳表为什么不用旋转也能做到期望 O(log n) 平衡与第 k 小",
    [P("问题：有序单链表查找要 <code>O(n)</code>；如果动态插删时严格维持“每隔 2 个抽一层”代价太高，随机分层为什么既能省去旋转，又能支持第 <code>k</code> 小？")],
    [("第一步：抛硬币随机分层保持近似二分结构",
      [P("每个新节点以概率 <code>p = 1/2</code> 不断晋升层高（上限 <code>MAXL ≈ ⌈log2 n⌉</code>）。"
         "节点出现在第 <code>k</code> 层的概率为 <code>2^{-(k-1)}</code>，总指针数期望 <code>n(1 + 1/2 + 1/4 + ...) = 2n</code>，而查找时每层平均向右仅走 1 步即下沉。")],
      [P("验证：总层高以极高概率在 <code>log2 n + O(1)</code> 内，单次查找期望访问约 <code>2 log2 n</code> 个节点，完全不依赖输入顺序，无需旋转。")]),
     ("第二步：维护跨度 span[] 把排名与第 k 小统一进下沉循环",
      [P("查找第 <code>k</code> 小只需从最高层往下判断 <code>acc + span[u][i] &lt; k</code>：够跳过就向右并累加 <code>acc += span[u][i]</code>，否则下沉一层。"),
       C("int u = 0, acc = 0;\n"
         "for (int i = MAXL - 1; i >= 0; --i)\n"
         "    while (nxt[u][i] && acc + span[u][i] < k) {\n"
         "        acc += span[u][i]; u = nxt[u][i];\n"
         "    }\n"
         "int ans = val[nxt[u][0]];", "带 span 跨度的跳表查第 k 小")],
      [P("验证：插入层高为 <code>lv</code> 的新节点时，<code>i &lt; lv</code> 的层把原跨度一分为二，<code>i ≥ lv</code> 的高层只需把覆盖新位置的 <code>span[upd[i]][i]++</code>，跨度总和严格守恒。")])],
    [P("跳表用「随机抛硬币分层 + 跨度数组 <code>span</code>」换来了期望 <code>O(log n)</code> 的平衡树全套有序查询，调试成本远低于红黑树与 AVL。")],
    cover="覆盖：跳表随机分层 / 期望 O(log n) / span 跨度推导",
))

SEC.append(WALK(
    "用法 · 跳表（Skip List）：无旋转实现插入、删除、排名、第 k 小与前驱后继",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3369" target="_blank" rel="noopener">洛谷 P3369 【模板】普通平衡树</a> <span class="badge diff">普及+/提高</span> —— '
       '对可重整数集执行 <code>n ≤ 10⁵</code> 次操作：<code>1</code> 插入、<code>2</code> 删除单个、<code>3</code> 查排名、<code>4</code> 查第 <code>k</code> 小、<code>5</code> 严格前驱、<code>6</code> 严格后继。'),
     C("输入：\n10\n1 106465\n4 1\n1 317721\n1 460929\n1 644985\n1 84185\n1 89851\n6 81968\n1 492737\n5 493598\n\n输出：\n106465\n84185\n492737", "样例")],
    [("① 插入时同步记录每层前驱 upd[i] 与累计步数 rk[i]",
      [P("自顶向下找到每层最后一个严格小于 <code>x</code> 的节点 <code>upd[i]</code> 及其底层位置 <code>rk[i]</code>；新节点紧跟在 <code>upd[0]</code> 后（位置 <code>rk[0] + 1</code>），因此第 <code>i</code> 层新旧跨度拆分为 <code>d + 1</code> 与 <code>S - d</code>（<code>d = rk[0] - rk[i]</code>）。"),
       C("void insert_val(int x) {\n"
         "    int upd[MAXL], rk[MAXL], u = 0;\n"
         "    for (int i = MAXL - 1; i >= 0; --i) {\n"
         "        rk[i] = (i == MAXL - 1 ? 0 : rk[i + 1]);\n"
         "        while (nxt[u][i] && val[nxt[u][i]] < x) {\n"
         "            rk[i] += span[u][i]; u = nxt[u][i];\n"
         "        }\n"
         "        upd[i] = u;\n"
         "    }\n"
         "    int id = ++tot, lv = rand_level(); val[id] = x;\n"
         "    for (int i = 0; i < lv; ++i) {\n"
         "        nxt[id][i] = nxt[upd[i]][i]; nxt[upd[i]][i] = id;\n"
         "        int d = rk[0] - rk[i];\n"
         "        span[id][i] = nxt[id][i] ? (span[upd[i]][i] - d) : 0;\n"
         "        span[upd[i]][i] = d + 1;\n"
         "    }\n"
         "    for (int i = lv; i < MAXL; ++i)\n"
         "        if (nxt[upd[i]][i]) ++span[upd[i]][i];\n"
         "}", "带 span 维护的跳表插入")],
      [P("验算跨度守恒：<code>(d + 1) + (S - d) = S + 1</code>，且尾指针指向 0 时 <code>span</code> 必须置 0，高层无后续指针时不加 1。")]),
     ("② 按节点编号摘链删除与四类查询",
      [P("删除时定位唯一目标节点 <code>target = nxt[u][0]</code>，仅对指向 <code>target</code> 的层合并跨度并减 1，其余跨越它的非空层跨度减 1；查严格后继时循环条件改为 <code>&lt;= x</code> 跳过所有副本。"),
       C("void erase_val(int x) {\n"
         "    int upd[MAXL], u = 0;\n"
         "    for (int i = MAXL - 1; i >= 0; --i) {\n"
         "        while (nxt[u][i] && val[nxt[u][i]] < x) u = nxt[u][i];\n"
         "        upd[i] = u;\n"
         "    }\n"
         "    int target = nxt[u][0];\n"
         "    if (!target || val[target] != x) return;\n"
         "    for (int i = 0; i < MAXL; ++i) {\n"
         "        if (nxt[upd[i]][i] == target) {\n"
         "            nxt[upd[i]][i] = nxt[target][i];\n"
         "            span[upd[i]][i] = nxt[upd[i]][i] ? (span[upd[i]][i] + span[target][i] - 1) : 0;\n"
         "        } else if (nxt[upd[i]][i]) --span[upd[i]][i];\n"
         "    }\n"
         "}", "按节点编号精确删除单个副本")],
      [P("必须比对节点编号 <code>nxt[upd[i]][i] == target</code> 而非比较值，否则有重复元素时会误删其他副本的高层指针。")]),
     ("③ 完整可编译程序（支持全部 6 种操作）",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
const int MAXL = 18;

int nxt[MAXN][MAXL], span[MAXN][MAXL], val[MAXN], tot;
mt19937 rng(20261228);

int rand_level() {
    int lv = 1;
    while (lv < MAXL && (rng() & 1)) ++lv;
    return lv;
}

void insert_val(int x) {
    int upd[MAXL], rk[MAXL];
    int u = 0;
    for (int i = MAXL - 1; i >= 0; --i) {
        rk[i] = (i == MAXL - 1 ? 0 : rk[i + 1]);
        while (nxt[u][i] && val[nxt[u][i]] < x) {
            rk[i] += span[u][i];
            u = nxt[u][i];
        }
        upd[i] = u;
    }
    int id = ++tot, lv = rand_level();
    val[id] = x;
    for (int i = 0; i < lv; ++i) {
        nxt[id][i] = nxt[upd[i]][i];
        nxt[upd[i]][i] = id;
        int d = rk[0] - rk[i];
        span[id][i] = nxt[id][i] ? (span[upd[i]][i] - d) : 0;
        span[upd[i]][i] = d + 1;
    }
    for (int i = lv; i < MAXL; ++i) {
        if (nxt[upd[i]][i]) ++span[upd[i]][i];
    }
}

void erase_val(int x) {
    int upd[MAXL];
    int u = 0;
    for (int i = MAXL - 1; i >= 0; --i) {
        while (nxt[u][i] && val[nxt[u][i]] < x) u = nxt[u][i];
        upd[i] = u;
    }
    int target = nxt[u][0];
    if (!target || val[target] != x) return;
    for (int i = 0; i < MAXL; ++i) {
        if (nxt[upd[i]][i] == target) {
            nxt[upd[i]][i] = nxt[target][i];
            span[upd[i]][i] = nxt[upd[i]][i] ? (span[upd[i]][i] + span[target][i] - 1) : 0;
        } else if (nxt[upd[i]][i]) {
            --span[upd[i]][i];
        }
    }
}

int get_rank(int x) {
    int u = 0, acc = 0;
    for (int i = MAXL - 1; i >= 0; --i) {
        while (nxt[u][i] && val[nxt[u][i]] < x) {
            acc += span[u][i];
            u = nxt[u][i];
        }
    }
    return acc + 1;
}

int get_kth(int k) {
    int u = 0, acc = 0;
    for (int i = MAXL - 1; i >= 0; --i) {
        while (nxt[u][i] && acc + span[u][i] < k) {
            acc += span[u][i];
            u = nxt[u][i];
        }
    }
    return val[nxt[u][0]];
}

int get_prev(int x) {
    int u = 0;
    for (int i = MAXL - 1; i >= 0; --i) {
        while (nxt[u][i] && val[nxt[u][i]] < x) u = nxt[u][i];
    }
    return val[u];
}

int get_next(int x) {
    int u = 0;
    for (int i = MAXL - 1; i >= 0; --i) {
        while (nxt[u][i] && val[nxt[u][i]] <= x) u = nxt[u][i];
    }
    return val[nxt[u][0]];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    while (n--) {
        int op, x;
        cin >> op >> x;
        if (op == 1) insert_val(x);
        else if (op == 2) erase_val(x);
        else if (op == 3) cout << get_rank(x) << '\n';
        else if (op == 4) cout << get_kth(x) << '\n';
        else if (op == 5) cout << get_prev(x) << '\n';
        else cout << get_next(x) << '\n';
    }
    return 0;
}''', "洛谷 P3369 跳表完整代码")],
      [P("空间约 <code>14.4 MB</code>，六大操作均严格为单层 <code>for + while</code> 循环，单次期望 <code>O(log n)</code>。")])],
    [P("竞赛用法：需要动态排名/第 <code>k</code> 小且不想写旋转时，跳表是极易调试的平衡树替代品；需要区间翻转或分裂合并时再换 FHQ-Treap / Splay。")],
    cover="覆盖：跳表六大平衡树操作 / span 跨度维护 / 洛谷 P3369",
    tags=["模型：跳表有序集", "期望 O(n log n)", "坑：尾指针 span 归零"],
    think=[
        ("跳表删除元素时，如果目标值在集合里有多个相同副本，上面这份代码会全删还是只删一个？",
         "结论：严格只删最靠左的那一个副本。"
         "理由：查找循环的条件是 val[nxt[u][i]] < x，因此停下时 upd[0] 指向严格小于 x 的最后一个节点，target = nxt[upd[0]][0] 是唯一一个具体节点编号，删除只按节点编号 target 摘链。"
         "常见错路：在删除循环里写成 val[nxt[upd[i]][i]] == x 而不是比对节点编号 target，这会把高层恰好指向另一个同值副本的指针误删导致跨度彻底错乱。"),
    ],
))

# ================================================================ 易错与复现
SEC.append(DIAG("compare", cap="STL 默认容器 vs 本节手写底层结构对照",
                left=("STL 默认容器的竞赛短板", [
                    "unordered_map 在构造数据下易退化为 O(n^2)",
                    "std::list 动态分配节点，常数大且缓存不友好",
                    "std::set 无法 O(log n) 查询排名与第 k 小",
                ]),
                right=("数组池手写结构的优势", [
                    "双向链表与十字链表 O(1) 改指针，零动态内存分配",
                    "splitmix64 拉链法哈希表免疫卡哈希且支持 O(n) 清空",
                    "带 span 跨度跳表无旋转实现期望 O(log n) 平衡树功能",
                ])))
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：双向链表插入时先改了 <code>R[pos] = x</code> 再读 <code>R[pos]</code>。</b>这会覆盖原右邻居导致断链甚至自环，务必先填新节点的 <code>L[x]</code> 与 <code>R[x]</code>。",
    "<b>错 2：手写哈希表直接写 <code>x % MOD</code> 处理负数。</b>C++ 中负数取模结果为负，直接当数组下标访问 <code>head[h]</code> 会越界 RE；应先转为 <code>uint64_t</code> 做混合哈希再取模。",
    "<b>错 3：多组数据哈希表每组 <code>memset</code> 整个大桶数组导致 TLE。</b>必须记录修改过的桶下标逐个还原，或维护时间戳 <code>stamp[h]</code> 做到 <code>O(n)</code> 清空。",
    "<b>错 4：跳表在 <code>nxt[u][i] == 0</code>（指向末尾空位）时继续给 <code>span[u][i]</code> 加减 1。</b>空指针不代表任何后续节点，维护跨度时必须先判断 <code>if (nxt[u][i])</code>。",
]))

SEC.append(REPRO(
    "独立默写数组双向链表（P1160）与带 <code>splitmix64</code> 的拉链哈希表（P1918），并专门构造负数和等差数列测试防碰撞效果。",
    "用 1000 组随机操作给自己的跳表与 <code>vector</code> 暴力排序对拍，验证 <code>insert / erase / rank / kth / prev / next</code> 全部一致。",
))

# ================================================================ 数学补给
M = MATH("哈希表期望链长与跳表层高分析", [
    P("在独立均匀哈希假设下，将 <code>n</code> 个互异元素投入 <code>M</code> 个桶中，装填因子 <code>α = n / M</code>。"
      "任选一次不成功的查找，落入的桶内期望元素个数恰好为 <code>α</code>；成功查找的期望比较次数为 <code>1 + α / 2</code>。"
      "只要保证 <code>M &gt;= 2n</code>（即 <code>α &lt;= 0.5</code>），单次查找期望不到 <code>1.25</code> 次比较，时间复杂度严格 <code>O(1)</code>。"),
    P("跳表中令向上晋升概率为 <code>p = 1/2</code>：从目标节点逆向往上爬到起点哨兵，每一步要么向左走（当前节点未晋升，概率 <code>1 - p</code>），要么向上爬一层（概率 <code>p</code>）。"
      "每层向左走的期望步数为 <code>(1 - p) / p = 1</code> 步，而总层高以极高概率不超过 <code>log2(n) + O(1)</code>，故单次查找的期望访问节点数为 <code>2 log2(n)</code>。"
      "若改用 <code>p = 1/4</code>，层高缩半且平均指针数降至 <code>4n / 3</code>，在空间受限时尤为划算。"),
])

# ================================================================ 自测清单
CHECK = [
    "能徒手写出带 0 号哨兵的双向链表 4 行插入与 2 行删除，以及十字链表的 4 指针摘除。",
    "能写出防负数越界、防卡哈希、支持多组 O(n) 清空的数组拉链法哈希表。",
    "能讲清跳表 span 数组的含义，并用跳表完成排名、第 k 小与前驱后继查询。",
]

# ================================================================ 挑战题 1：P4305
CH1 = CH(
    "[JLOI2011] 不重复数字", "P4305", "普及-", "https://www.luogu.com.cn/problem/P4305",
    [P("给定 <code>T &lt;= 50</code> 组测试数据，每组给出 <code>n &lt;= 5 * 10^4</code> 个 32 位有符号整数（可为负数，甚至可达 <code>INT_MIN</code>）。"
       "要求保留每个数第一次出现的位置，按原顺序去重输出。")],
    sample="输入：\n2\n11\n1 2 18 3 3 19 2 3 6 5 4\n6\n1 2 3 4 5 6\n\n输出：\n1 2 18 3 19 6 5 4\n1 2 3 4 5 6",
    hint=[
        "必须按原顺序输出，所以不能排序去重；直接用 std::set 或 unordered_map 在 50 组大数据下常数偏大或易被卡。",
        "用手写拉链法哈希表 + 记录用过的桶下标清零，每组数据总清空耗时仅 O(n)。",
    ],
    idea=[
        "建立桶数为质数 <code>MOD = 100003</code> 的手写拉链哈希表，使用 <code>splitmix64</code> 扰动将任意 32 位有符号整数（含负数）安全映射到 <code>[0, MOD - 1]</code>。",
        "每插入一个新桶 <code>h</code> 时若 <code>head[h] == 0</code>，把 <code>h</code> 压入 <code>used[]</code> 列表；本组数据输出结束后只把 <code>used</code> 中的 <code>head[h]</code> 置 0 并令 <code>tot = 0</code>。",
        "配合快读（或关同步 <code>cin</code>）即可在极短时间内通过全部 50 组数据，总时间复杂度期望 <code>O(sum n)</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 100003;
const int MAXN = 50005;

int head[MOD], nxt[MAXN], tot;
int keys[MAXN];
int used[MAXN], ucnt;

int hash_idx(int x) {
    uint64_t u = (uint64_t)(uint32_t)x + 0x9e3779b97f4a7c15ULL;
    u = (u ^ (u >> 30)) * 0xbf58476d1ce4e5b9ULL;
    u = (u ^ (u >> 27)) * 0x94d049bb133111ebULL;
    return (int)((u ^ (u >> 31)) % MOD);
}

bool try_insert(int x) {
    int h = hash_idx(x);
    for (int e = head[h]; e; e = nxt[e]) {
        if (keys[e] == x) return false;
    }
    if (head[h] == 0) used[ucnt++] = h;
    ++tot;
    keys[tot] = x;
    nxt[tot] = head[h];
    head[h] = tot;
    return true;
}

void clear_table() {
    for (int i = 0; i < ucnt; ++i) head[used[i]] = 0;
    ucnt = 0;
    tot = 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n;
        cin >> n;
        bool first = true;
        for (int i = 0; i < n; ++i) {
            int x;
            cin >> x;
            if (try_insert(x)) {
                if (!first) cout << ' ';
                cout << x;
                first = false;
            }
        }
        cout << '\n';
        clear_table();
    }
    return 0;
}''',
    explain=[
        ("(uint64_t)(uint32_t)x", "先把有符号 int 转无符号再做混合哈希，彻底杜绝负数取模产生负下标。"),
        ("if (head[h] == 0) used[ucnt++] = h;", "只记录本组用过的桶，clear_table() 耗时严格 O(n) 而不是 O(MOD)。"),
        ("try_insert(x)", "去重与插入一次完成，返回 true 即立即输出，无需二次存数组。"),
    ],
    pitfalls=[
        "本题输入包含负数与大量重复数据，不可直接取绝对值当下标，也不能每组 memset 整个大桶数组。",
        "注意输出格式：每组数据末尾换行，数字间用单个空格隔开。",
    ],
)

# ================================================================ 挑战题 2：P3405
CH2 = CH(
    "[USACO16DEC] Cities and States S", "P3405", "普及-", "https://www.luogu.com.cn/problem/P3405",
    [P("给定 <code>N &lt;= 2 * 10^5</code> 座城市，每座城市用「城市名」与「两位大写字母州代码」表示。"
       "称两座来自<b>不同州</b>的城市 <code>(A, B)</code> 为特殊城市对，当且仅当城市 A 名字的前两个字母恰好等于城市 B 的州代码，且城市 B 名字的前两个字母恰好等于城市 A 的州代码。"
       "求特殊城市对的总数（无序对）。")],
    sample="输入：\n6\nMIAMI FL\nDALLAS TX\nFLINT MI\nCLEMSON SC\nBOSTON MA\nORLANDO FL\n\n输出：\n1",
    hint=[
        "每座城市只与「城市名前两字母 c」和「州代码 s」这两个 2 字母串有关，可把 4 个大写字母直接编码成 26 进制整数。",
        "一边读入一边累计配对数：当 c != s 时，答案加上此前已经出现过的 (s, c) 的个数，再把 (c, s) 计数加 1。",
    ],
    idea=[
        "将两个大写字母 <code>ab</code> 编码成 <code>(a - 'A') * 26 + (b - 'A')</code>（范围 <code>0..675</code>），于是每座城市的二元特征 <code>(c, s)</code> 可唯一编码为整数 <code>code = c * 676 + s</code>（或直接存入手写哈希表）。",
        "题目明确要求两座城市来自不同州，因此若某城市满足 <code>c == s</code>（如 <code>MI... MI</code>），它绝不能与同州城市配对，直接跳过即可。",
        "对于 <code>c != s</code> 的城市，先查询手写哈希表中键 <code>(s, c)</code> 已出现的次数累加进 <code>long long ans</code>，再将键 <code>(c, s)</code> 的计数加 1；这样每对无序对只会被后出现的城市统计恰好一次，无需除以 2。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MOD = 400009;
const int MAXN = 200005;

int head[MOD], nxt[MAXN], keys[MAXN], cnt[MAXN], tot;

int hash_idx(int k) {
    uint64_t u = (uint64_t)k + 0x9e3779b97f4a7c15ULL;
    u = (u ^ (u >> 30)) * 0xbf58476d1ce4e5b9ULL;
    return (int)((u ^ (u >> 27)) % MOD);
}

int query_cnt(int k) {
    int h = hash_idx(k);
    for (int e = head[h]; e; e = nxt[e]) {
        if (keys[e] == k) return cnt[e];
    }
    return 0;
}

void add_key(int k) {
    int h = hash_idx(k);
    for (int e = head[h]; e; e = nxt[e]) {
        if (keys[e] == k) {
            ++cnt[e];
            return;
        }
    }
    ++tot;
    keys[tot] = k;
    cnt[tot] = 1;
    nxt[tot] = head[h];
    head[h] = tot;
}

int enc2(char a, char b) {
    return (a - 'A') * 26 + (b - 'A');
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    long long ans = 0;
    for (int i = 0; i < n; ++i) {
        string city, state;
        cin >> city >> state;
        int c = enc2(city[0], city[1]);
        int s = enc2(state[0], state[1]);
        if (c == s) continue;
        ans += query_cnt(s * 676 + c);
        add_key(c * 676 + s);
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("if (c == s) continue;", "题面要求两城必须来自不同州，前两字母与州代码相同时无法和任何异州城匹配。"),
        ("ans += query_cnt(s * 676 + c);", "边读边配对，天然只统计 i < j 的无序对，免去去重和除 2。"),
        ("long long ans", "极端情况下 10^5 个 (A,B) 与 10^5 个 (B,A) 可产生 10^10 对，必须开 long long。"),
    ],
    pitfalls=[
        "忘记过滤 c == s 会把同州城市错误配对，是本题最高频 WA 点。",
        "答案最大可达 (N/2)^2 = 10^10，超过 32 位 int 上限，必须使用 long long。",
    ],
)

LESSONS = [LESSON(
    91, "手写哈希表、链表与跳表",
    "掌握数组模拟双向链表、十字链表、防碰撞拉链法哈希表与带跨度数组的跳表，补齐底层线性与索引结构。",
    70, ["手写哈希", "双向链表", "十字链表", "跳表"], "普及/提高-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 链表 / 哈希表 / 跳表", "《算法竞赛进阶指南》0x15~0x17 链表与哈希"],
)]
