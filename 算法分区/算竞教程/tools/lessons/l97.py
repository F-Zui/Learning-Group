# -*- coding: utf-8 -*-
"""第 97 节 · 块状链表与序列分块维护"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 本节概述
SEC.append(P(
    "普通数组 <code>O(1)</code> 定位但中间插删 <code>O(n)</code>；链表 <code>O(1)</code> 断链但定位第 <code>k</code> 个需 <code>O(n)</code>。"
    "本节按两个主题展开根号维护：<b>① 块状链表</b>（块内数组 + 块间链表，靠 <code>split</code> 与 <code>maintain</code> 把定位与批量插删均衡到 <code>O(sqrt(n))</code>），"
    "<b>② 块内翻转懒标记与静态序列分块</b>（支持动态区间翻转，并延伸至静态区间加查排名与强制在线众数）。"
))
SEC.append(Q(
    "块状链表是「数组与链表的根号折中」：跳块只需 O(sqrt(n)) 步，块内搬移最多 O(sqrt(n)) 个元素，代码比平衡树直观且容易扩展。"
))

# ================================================================ 主题 1：块状链表与动态序列插删
SEC.append(INTRO(
    "块状链表：数组与链表的根号折中结构",
    what=[
        P("把长度为 <code>n</code> 的动态序列切成约 <code>sqrt(n)</code> 块：<b>块内用连续定长数组 <code>buf[u][CAP]</code> 存储，块间用单链表 <code>nxt[u]</code> 串联</b>，每块记录元素个数 <code>sz[u]</code>。"),
        P("固定 0 号块为空头哨兵（<code>sz[0] = 0</code>），并用静态空闲栈 <code>pool[]</code> 回收被删除与合并释放的块槽位。"),
    ],
    can=[
        L([
            "<code>O(sqrt(n))</code> 按位置定位第 <code>k</code> 个元素；",
            "<code>O(sqrt(n) + 段长)</code> 批量插入、批量删除、区间提取；",
            "给每块挂懒标记后可 <code>O(sqrt(n))</code> 区间翻转、区间加或区间最值。",
        ]),
    ],
    frame=[
        C(r'''const int B = 2000, CAP = 4005, MAXB = 4500;
char buf[MAXB][CAP];
int sz[MAXB], nxt[MAXB], pool[MAXB], top;

int new_blk() {
    int id = pool[--top];
    sz[id] = 0; nxt[id] = -1;
    return id;
}
void free_blk(int id) { pool[top++] = id; }''', "静态内存池与节点回收骨架"),
        T(["原子操作", "职责与代价"], [
            ["locate(k, u, off)", "从 0 号哨兵出发跳过整块直到落入目标块，O(块数) = O(sqrt(n))"],
            ["split(u, k)", "当 0 < k < sz[u] 时把后半截搬进新块，使切点成为块缝，O(B)"],
            ["块链修改", "插段挂新链 / 删段回收旧块 / 翻转倒转 nxt 指针并打 rev 标记"],
            ["maintain()", "顺链合并相邻且 sz[u] + sz[nxt[u]] <= B 的小块，回收内存防碎片爆炸"],
        ]),
        DIAG("array", cap="块状链表两层布局（B = 4）：块间指针跳跃，块内连续存取",
             cells=["HEAD(sz=0)", "块1: a b c (sz=3)", "块2: d e f g (sz=4)", "块3: h i (sz=2)", "END(-1)"],
             idx=False, hl=[1, 2], marks={1: "nxt→块2", 2: "nxt→块3"},
             note="查找第 6 个字符：跳过块1（剩 3），直接取块2下标 2 得 'f'"),
    ],
    cover="覆盖：块状链表结构 / 内存池 / 四大原子操作",
))

SEC.append(DERIVE(
    "块状链表如何用 split 与 maintain 守住 O(sqrt(n)) 不变量",
    [P("把序列切成块长约 <code>B</code> 的链表后，如果只插不拆会变成单块 <code>O(n)</code>，如果只删不并会产生 <code>O(n)</code> 个碎块。怎样用最短的维护逻辑锁死块数与块长？")],
    [("第一步：块长均衡与 split 切出整齐边界",
      [P("定位跳块最多 <code>O(n / B)</code> 步，块内拷贝最多 <code>O(B)</code>，令 <code>n / B = B</code> 得最优块长 <code>B = sqrt(n)</code>。"
         "无论插段、删段还是翻转，先用 <code>split(u, k)</code> 把操作位置变成<b>整块与整块之间的缝隙</b>，所有修改就只需改块间指针。"),
       C(r'''void split(int u, int k) {
    if (k <= 0 || k >= sz[u]) return;
    int v = new_blk();
    sz[v] = sz[u] - k;
    memcpy(buf[v], buf[u] + k, sz[v]);
    sz[u] = k;
    nxt[v] = nxt[u];
    nxt[u] = v;
}''', "块分裂核心 8 行")],
      [P("验证：若 <code>k == 0</code> 或 <code>k == sz[u]</code>，切点本就在块缝上，直接返回绝不产生空块。")]),
     ("第二步：maintain 合并相邻小块锁死总块数",
      [P("每次修改后顺着块链扫描：只要相邻两块满足 <code>sz[u] + sz[nxt[u]] &lt;= B</code>，就把 <code>nxt[u]</code> 拷贝到 <code>u</code> 尾部并把 <code>nxt[u]</code> 压回 <code>pool[]</code>。"),
       DIAG("compare", cap="普通数组 vs 双向链表 vs 块状链表（单次操作复杂度）",
            left=("单一线性结构（各有短板）", [
                "普通数组：定位 O(1)，但中间插删 O(n)",
                "双向链表：已知节点插删 O(1)，但按排名定位 O(n)",
                "面对「随机位置插删 + 区间查询」两者均退化到 O(nq)",
            ]),
            right=("块状链表（根号均衡 + 维护不变量）", [
                "按位置 locate 定位：O(sqrt(n))",
                "split + 批量插入/删除 + merge：O(sqrt(n) + 段长)",
                "配合块内 rev 懒标记可 O(sqrt(n)) 区间翻转",
            ]))],
      [P("验证：合并结束后任意相邻两块大小之和严格 <code>&gt; B</code>，两两配对可知总块数永远严格不超过 <code>2n / B + 1 = O(sqrt(n))</code>。")]),
    ],
    [P("于是得到块状链表核心结论：<b><code>locate</code> 定位 + <code>split</code> 造缝 + 块链修改 + <code>maintain</code> 控块数</b>，把定位与动态插删同时锁死在 <code>O(sqrt(n))</code>。")],
    cover="覆盖：块状链表不变量 / split 与 maintain / 复杂度对比",
    think=[
        ("为什么 maintain() 合并相邻两块的阈值通常设为 B（而不是 2*B）？",
         "结论：阈值设为 B 时合并后新块大小不超过 B，既保证任意相邻两块之和 > B（块数 <= 2n/B），又给后续少量插入留足安全缓冲，且无需在合并后立刻再次分裂。"
         "理由：若每块数组容量开到 2*B，而合并条件写成 <= 2*B，反复在临界点增删容易在单次操作里触发连锁分裂与合并。"
         "常见错路：只开大小为 B 的数组却允许合并到 2*B 导致数组越界 RE，或者忘记维护空闲块回收栈 pool[] 导致多次分裂删块后内存池耗尽。"),
        ("块状链表每次 maintain() 都从头扫一遍整个块链，会不会拖慢整体复杂度？",
         "结论：不会，因为块链长度始终保持在 O(sqrt(n))，扫一遍链表的代价恰好与一次 locate 同阶。"
         "理由：只有遇到 sz[u] + sz[nxt[u]] <= B 时才发生拷贝合并，每合并一次都会让总块数减少 1，而每次操作最多只增加 O(1) 个碎块（或 O(L/B) 个新块），均摊拷贝量仅为 O(sqrt(n))。"
         "常见错路：在合并一次后立刻让 u = nxt[u] 跳过新合并的块，如果连续三个极小块相邻会漏合并；正确写法是合并成功后停在原 u 继续检查新的 nxt[u]，不合并时才推进 u = nxt[u]。"),
    ],
))

SEC.append(WALK(
    "例题 · [NOI2003] 文本编辑器 · 块状链表光标插删",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P4008" target="_blank" rel="noopener">洛谷 P4008 [NOI2003] 文本编辑器</a> <span class="badge diff">提高+/省选-</span> —— '
       '维护初始为空的文本与光标 <code>cur</code>，支持 <code>t &le; 50000</code> 条命令：<code>Move k / Prev / Next</code> 移动光标、<code>Insert n</code> 插入 <code>n</code> 个 ASCII <code>[32, 126]</code> 字符（可能跨行）、<code>Delete n</code> 删除、<code>Get n</code> 提取；总插入长 <code>&le; 2×10⁶</code>，总输出长 <code>&le; 3×10⁶</code>。'),
     C("输入：\n15\nInsert 26\nabcdefghijklmnop\nqrstuvwx\nyz\nMove 15\nDelete 11\nMove 5\nInsert 1\n^\nNext\nInsert 1\n_\nNext\nNext\nInsert 1\n.\nGet 4\nPrev\nNext\nInsert 1\n/\nMove 0\nGet 22\n\n输出：\nghi.\nabcde^f_gh.i/jklmno", "样例")],
    [("① 定位 locate 与块链插删主流程",
      [C(r'''void locate(int k, int& u, int& off) {
    if (k == 0) { u = 0; off = 0; return; }
    u = nxt[0];
    while (u != -1 && k > sz[u]) {
        k -= sz[u];
        u = nxt[u];
    }
    off = k;
}''', "定位第 k 个字符所在块"),
       DIAG("flow", cap="块状链表核心操作（Insert / Delete）执行流程", items=[
           "调用 locate(cur, u, off) 找到光标所在块 u 与偏移 off",
           {"c": "split(u, off);", "t": "若 0 < off < sz[u]，把右半截拆到新块，使光标精确落在块尾"},
           {"q": "操作类型是 Insert 还是 Delete？",
            "yes": "Insert：按每块 B 字符建新链，挂入 u 与 nxt[u] 之间",
            "no": "Delete：逐块整删或末端 split 后删去恰好 n 个字符"},
           {"c": "maintain();", "t": "扫描块链，合并相邻且 sz[u] + sz[nxt[u]] <= B 的小块"},
       ])],
      [P("0 号空哨兵消除 <code>cur == 0</code> 的头指针特判；<code>Insert</code> 按每块至多 <code>B</code> 字符建新链直接接入 <code>u</code> 与 <code>nxt[u]</code> 之间，并用 <code>pool[]</code> 回收被删块防槽位耗尽。")]),
     ("② 跨行字符过滤读入",
      [C(r'''string s;
s.reserve(n);
while ((int)s.size() < n) {
    char c;
    if (!cin.get(c)) break;
    if (c >= 32 && c <= 126) s.push_back(c);   // 过滤 \r \n 等控制字符
}''', "严格读满 n 个可见字符")],
      [P("绝不能用 <code>cin &gt;&gt; s</code>（跳过空格且被换行截断），逐字节判断 <code>[32, 126]</code> 同时兼容 Linux <code>\\n</code> 与 Windows <code>\\r\\n</code>。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int B = 2000;
const int CAP = 4005;
const int MAXB = 4500;

char buf[MAXB][CAP];
int sz[MAXB], nxt[MAXB];
int pool[MAXB], top;

int new_blk() {
    int id = pool[--top];
    sz[id] = 0;
    nxt[id] = -1;
    return id;
}

void free_blk(int id) {
    pool[top++] = id;
}

void locate(int k, int& u, int& off) {
    if (k == 0) {
        u = 0;
        off = 0;
        return;
    }
    u = nxt[0];
    while (u != -1 && k > sz[u]) {
        k -= sz[u];
        u = nxt[u];
    }
    off = k;
}

void split(int u, int k) {
    if (k <= 0 || k >= sz[u]) return;
    int v = new_blk();
    sz[v] = sz[u] - k;
    memcpy(buf[v], buf[u] + k, sz[v]);
    sz[u] = k;
    nxt[v] = nxt[u];
    nxt[u] = v;
}

void maintain() {
    int u = nxt[0];
    while (u != -1 && nxt[u] != -1) {
        int v = nxt[u];
        if (sz[u] + sz[v] <= B) {
            memcpy(buf[u] + sz[u], buf[v], sz[v]);
            sz[u] += sz[v];
            nxt[u] = nxt[v];
            free_blk(v);
        } else {
            u = nxt[u];
        }
    }
}

void insert_str(int cur, const string& s) {
    int u, off;
    locate(cur, u, off);
    split(u, off);
    int after = nxt[u];
    int prev = u;
    int n = (int)s.size();
    for (int i = 0; i < n; i += B) {
        int len = min(B, n - i);
        int v = new_blk();
        memcpy(buf[v], s.data() + i, len);
        sz[v] = len;
        nxt[prev] = v;
        prev = v;
    }
    nxt[prev] = after;
    maintain();
}

void delete_len(int cur, int len) {
    int u, off;
    locate(cur, u, off);
    split(u, off);
    int v = nxt[u];
    while (v != -1 && len > 0) {
        if (len >= sz[v]) {
            len -= sz[v];
            int nx = nxt[v];
            free_blk(v);
            v = nx;
        } else {
            split(v, len);
            int nx = nxt[v];
            free_blk(v);
            v = nx;
            len = 0;
        }
    }
    nxt[u] = v;
    maintain();
}

void get_len(int cur, int len) {
    int u, off;
    locate(cur, u, off);
    int v = (off == sz[u]) ? nxt[u] : u;
    int pos = (off == sz[u]) ? 0 : off;
    string out;
    out.reserve(len);
    while (v != -1 && len > 0) {
        int take = min(len, sz[v] - pos);
        out.append(buf[v] + pos, take);
        len -= take;
        v = nxt[v];
        pos = 0;
    }
    cout << out << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    for (int i = MAXB - 1; i >= 1; --i) pool[top++] = i;
    sz[0] = 0;
    nxt[0] = -1;

    int t;
    if (!(cin >> t)) return 0;
    int cur = 0;
    string op;
    while (t--) {
        cin >> op;
        if (op == "Move") {
            cin >> cur;
        } else if (op == "Prev") {
            --cur;
        } else if (op == "Next") {
            ++cur;
        } else if (op == "Insert") {
            int n;
            cin >> n;
            string s;
            s.reserve(n);
            while ((int)s.size() < n) {
                char c;
                if (!cin.get(c)) break;
                if (c >= 32 && c <= 126) s.push_back(c);
            }
            insert_str(cur, s);
        } else if (op == "Delete") {
            int n;
            cin >> n;
            delete_len(cur, n);
        } else if (op == "Get") {
            int n;
            cin >> n;
            get_len(cur, n);
        }
    }
    return 0;
}''', "洛谷 P4008 完整代码")],
      [P("取 <code>B = 2000, MAXB = 4500</code> 仅占 18 MB，<code>memcpy</code> 触发 SIMD 拷贝，总复杂度 <code>O(t sqrt(N) + sum(Insert + Get))</code>。")]),
    ],
    [P("竞赛用法：文本编辑器类题（任意位置批量插删字符串、查询子串）是块状链表的绝对主场；相比 GNU 扩展 <code>rope</code>，手写块状链表内存可控且易挂自定义懒标记。")],
    cover="覆盖：洛谷 P4008 / 块状链表插删与内存回收池",
    tags=["模型：块状链表编辑器", "O(t sqrt(N))", "坑：跨行字符过滤与块回收"],
    think=[
        ("在 P4008 的 Insert 读入字符时，为什么判断条件是 c >= 32 && c <= 126 而不是 c != '\\n'？",
         "结论：评测机输入文件可能采用 Windows 的 CRLF 换行（\\r\\n），只过滤 \\n 会把回车符 \\r（ASCII 13）错当成正文字符读进去导致整段错位。"
         "理由：题面明确规定正文字符全部是 ASCII 32（空格）到 126（波浪号）之间的可打印字符，严格卡在这个闭区间内可以同时屏蔽 \\r、\\n 等所有控制字符。"
         "常见错路：用 getline 读完一行以为就读够了 n 个字符，或者只滤 \\n 导致在 Windows 生成的数据上 WA。"),
    ],
))

# ================================================================ 主题 2：块内懒标记与静态序列分块
SEC.append(INTRO(
    "块内翻转懒标记与静态序列分块选型",
    what=[
        P("在块状链表中为每块增加布尔标记 <code>rev[u]</code> 表示块内逻辑倒序：整块翻转只需 <code>rev[u] ^= 1</code> 与反转块间指针，仅在 <code>split</code>、<code>maintain</code> 或输出时调用 <code>pushdown(u)</code> 真正翻转数组。"),
        P("若题目序列长度固定（无插删），则无需分裂合并，直接退化为<b>静态序列分块</b>：按固定块长 <code>B</code> 划分，整块维护懒标记 / 有序副本 / 众数表，散块暴力扫描。"),
    ],
    can=[
        L([
            "块状链表 + <code>rev[u]</code>：<code>O(m sqrt(n))</code> 完成区间翻转，无需写平衡树旋转；",
            "块状链表 + <code>add / sum / mx</code>：同步支持区间加、区间求和、区间最值；",
            "静态序列分块：高效解决不可合并区间问题（如挑战题 P2801 区间加查 <code>&gt;= C</code>、P4168 在线区间众数）。",
        ]),
    ],
    frame=[
        C(r'''void pushdown(int u) {
    if (!rev[u]) return;
    reverse(a[u], a[u] + sz[u]);                 // 仅在拆块、并块或输出前下传
    rev[u] = false;
}''', "块内翻转懒标记下传"),
        DIAG("compare", cap="块状链表 vs 静态序列分块 适用场景对照",
             left=("块状链表（动态序列长度）", [
                 "支持任意位置批量 Insert / Delete 与区间翻转",
                 "依赖 split + maintain + 内存回收池维持 O(sqrt(n)) 块数",
                 "代表题：文本编辑器 P4008、文艺平衡树 P3391",
             ]),
             right=("静态序列分块（固定序列长度）", [
                 "只需按固定块长 B 划分，无需分裂合并",
                 "通过整块懒标记/有序副本/前缀众数表 + 散块暴力求解",
                 "代表题：教主的魔法 P2801、蒲公英 P4168",
             ])),
    ],
    cover="覆盖：块内翻转懒标记 / 块状链表与静态分块选型",
))

SEC.append(WALK(
    "用法 · 块状链表维护区间翻转：切块 + 倒序块链 + 块内翻转懒标记",
    [P('对应题目：<a href="https://www.luogu.com.cn/problem/P3391" target="_blank" rel="noopener">洛谷 P3391 【模板】文艺平衡树</a> <span class="badge diff">普及+/提高</span> —— '
       '对初始排列 <code>1..n</code>（<code>n, m &le; 10⁵</code>）执行 <code>m</code> 次区间翻转 <code>[l, r]</code> 并输出最终序列，块状链表 + <code>rev[u]</code> 即可 <code>O(m sqrt(n))</code> 通过。'),
     C("输入：\n5 3\n1 3\n1 3\n1 4\n输出：4 3 2 1 5", "样例")],
    [("① 拆块与合并前必须先 pushdown(u)",
      [C(r'''void split(int u, int k) {
    if (k <= 0 || k >= sz[u]) return;
    pushdown(u);                                 // 先还原真实顺序再切分
    int v = new_blk();
    sz[v] = sz[u] - k;
    memcpy(a[v], a[u] + k, sz[v] * sizeof(int)); // int 数组必乘 sizeof(int)
    sz[u] = k; nxt[v] = nxt[u]; nxt[u] = v;
}''', "带下传的块分裂")],
      [P("<code>locate</code> 跳块时无需 <code>pushdown</code>（翻转不改变 <code>sz[u]</code>），但 <code>split</code> 与 <code>maintain</code> 会读写底层元素，必须先下传标记。")]),
     ("② 区间翻转四步法：切左、切右、倒链异或 rev、合并",
      [DIAG("steps", cap="块状链表翻转区间 [l, r] 的四阶段流水线",
            items=[
                "在 l-1 处 split，记下区段前驱 uL 与段首 Lstart = nxt[uL]",
                "在 r 处 split，记下段尾 uR 与区段后继 Rafter = nxt[uR]",
                "反转 Lstart..uR 的块间 nxt 指针，且每块 rev[cur] ^= 1",
                "将 nxt[uL] 接向原段尾 uR，再调用 maintain() 合并碎块",
            ]),
       C(r'''void reverse_range(int l, int r) {
    if (l >= r) return;
    int uL, offL, uR, offR;
    locate(l - 1, uL, offL); split(uL, offL);
    locate(r, uR, offR);     split(uR, offR);
    int Lstart = nxt[uL], Rafter = nxt[uR];
    int prev = Rafter, cur = Lstart;
    while (cur != Rafter) {
        int nx = nxt[cur];
        nxt[cur] = prev;
        rev[cur] ^= 1;
        prev = cur;
        cur = nx;
    }
    nxt[uL] = prev;
    maintain();
}''', "块状链表区间翻转核心")],
      [P("先 <code>split(l - 1)</code> 后必须重新 <code>locate(r)</code>，因为第一次分裂可能恰好把包含第 <code>r</code> 个元素的块切开。")]),
     ("③ 完整可编译程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int B = 350;
const int CAP = 705;
const int MAXB = 1200;

int a[MAXB][CAP], sz[MAXB], nxt[MAXB];
bool rev[MAXB];
int pool[MAXB], top;

int new_blk() {
    int id = pool[--top];
    sz[id] = 0;
    nxt[id] = -1;
    rev[id] = false;
    return id;
}

void free_blk(int id) {
    pool[top++] = id;
}

void pushdown(int u) {
    if (!rev[u]) return;
    reverse(a[u], a[u] + sz[u]);
    rev[u] = false;
}

void locate(int k, int& u, int& off) {
    if (k == 0) {
        u = 0;
        off = 0;
        return;
    }
    u = nxt[0];
    while (u != -1 && k > sz[u]) {
        k -= sz[u];
        u = nxt[u];
    }
    off = k;
}

void split(int u, int k) {
    if (k <= 0 || k >= sz[u]) return;
    pushdown(u);
    int v = new_blk();
    sz[v] = sz[u] - k;
    memcpy(a[v], a[u] + k, sz[v] * sizeof(int));
    sz[u] = k;
    nxt[v] = nxt[u];
    nxt[u] = v;
}

void maintain() {
    int u = nxt[0];
    while (u != -1 && nxt[u] != -1) {
        int v = nxt[u];
        if (sz[u] + sz[v] <= B) {
            pushdown(u);
            pushdown(v);
            memcpy(a[u] + sz[u], a[v], sz[v] * sizeof(int));
            sz[u] += sz[v];
            nxt[u] = nxt[v];
            free_blk(v);
        } else {
            u = nxt[u];
        }
    }
}

void reverse_range(int l, int r) {
    if (l >= r) return;
    int uL, offL, uR, offR;
    locate(l - 1, uL, offL);
    split(uL, offL);
    locate(r, uR, offR);
    split(uR, offR);

    int Lstart = nxt[uL], Rafter = nxt[uR];
    int prev = Rafter, cur = Lstart;
    while (cur != Rafter) {
        int nx = nxt[cur];
        nxt[cur] = prev;
        rev[cur] ^= 1;
        prev = cur;
        cur = nx;
    }
    nxt[uL] = prev;
    maintain();
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    for (int i = MAXB - 1; i >= 1; --i) pool[top++] = i;
    sz[0] = 0;
    nxt[0] = -1;

    int n, m;
    if (!(cin >> n >> m)) return 0;
    int prev = 0;
    for (int i = 1; i <= n; i += B) {
        int v = new_blk();
        int ed = min(n, i + B - 1);
        for (int x = i; x <= ed; ++x) a[v][sz[v]++] = x;
        nxt[prev] = v;
        prev = v;
    }

    while (m--) {
        int l, r;
        cin >> l >> r;
        reverse_range(l, r);
    }

    bool first = true;
    for (int u = nxt[0]; u != -1; u = nxt[u]) {
        pushdown(u);
        for (int i = 0; i < sz[u]; ++i) {
            if (!first) cout << ' ';
            cout << a[u][i];
            first = false;
        }
    }
    cout << '\n';
    return 0;
}''', "洛谷 P3391 块状链表完整代码")],
      [P("对 <code>n = 10⁵</code> 取 <code>B = 350</code>（约 286 块），每次翻转仅倒转至多几百个块指针，轻松通过时限。")]),
    ],
    [P("竞赛用法：<code>n, m &le; 10⁵</code> 的序列翻转/插删综合题中，块状链表 <code>O(m sqrt(n))</code> 直观稳健；规模冲到 <code>5 × 10⁵</code> 以上再换第 54~55 节的 <code>O(m log n)</code> 平衡树。")],
    cover="覆盖：块状链表区间翻转 / 懒标记下传 / 洛谷 P3391",
    tags=["模型：块状链表翻转", "O(m sqrt(n))", "坑：合并与分裂前漏 pushdown"],
    think=[
        ("如果在 maintain() 合并块 u 和块 v 之前忘记调用 pushdown(u) 和 pushdown(v)，会出现什么错误？",
         "结论：会把两个尚未翻转的底层数组直接拼在一起，之后无论 rev[u] 取 true 还是 false，都不可能同时还原两块原本不同的翻转状态，导致序列彻底错乱。"
         "理由：例如 u 有 rev=1（实际应倒序）而 v 有 rev=0（实际正序），拼完后再统一反转或统一不反转都会弄反其中一整块。"
         "常见错路：只记得在 split 前 pushdown，忘了 maintain 合并也是修改底层数组，同样必须先 pushdown 两个参与合并的块。"),
        ("块状链表能否像静态分块那样，只通过修改 B 的大小在时间与空间之间权衡？块长设太小或太大分别会怎样？",
         "结论：设太小会导致块数过多、locate 和 maintain 变慢；设太大会导致块内 memcpy 和 reverse 变慢。"
         "理由：设每块大小 B，单次操作约执行 n/B 次指针跳转与 B 次数组拷贝，由均值不等式 n/B + B >= 2*sqrt(n)，当 B ≈ sqrt(n)（略偏向缓存友好的 1.5~2 倍 sqrt(n)）时实测最快。"
         "常见错路：拍脑袋把 B 设成 50 处理 n = 10^6，块数冲到 20000 既超时又爆 MAXB 池上限。"),
    ],
))

# ================================================================ 易错、复现、数学补给、自测与挑战
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：<code>memcpy</code> 拷贝 <code>int</code> 数组时第三个参数忘了乘 <code>sizeof(int)</code>。</b><code>memcpy</code> 按字节数拷贝，字符数组写 <code>len</code> 没问题，但 <code>int</code> 数组必须写 <code>len * sizeof(int)</code>，否则只拷了前四分之一元素！",
    "<b>错 2：<code>split</code> 或 <code>maintain</code> 之前忘记 <code>pushdown</code>。</b>带翻转或加法懒标记的块状链表，凡是要拆开或拼接块内数组，必须先下传标记。",
    "<b>错 3：未回收被删块导致静态池越界 RE。</b>必须用栈 <code>pool[]</code> 回收 <code>Delete</code> 与 <code>maintain</code> 释放掉的块编号。",
    "<b>错 4：静态序列分块查询时忘记处理「<code>l</code> 和 <code>r</code> 在同一块」的情况。</b>若直接无脑跑左散块 <code>[l .. R[bl]]</code> 和右散块 <code>[L[br] .. r]</code>，同块时会把整块多算两遍甚至算到区间外面，必须先特判 <code>bel[l] == bel[r]</code>！",
]))

SEC.append(REPRO(
    "独立默写 P3391 的块状链表翻转模板，构造 <code>n = 20, m = 500</code> 的随机区间翻转与 <code>std::reverse</code> 暴力对拍。",
    "将块状链表扩展为同时维护「区间加 + 区间最大值」：每块新增 <code>add[u]</code> 与 <code>mx[u]</code>，体会根号结构如何以极少代码支持复杂区间操作。",
))

M = MATH("块状链表势能分析与最优块长平衡", [
    P("设序列总长度为 <code>N</code>，块长阈值为 <code>B</code>。由于每次 <code>maintain()</code> 后任意相邻两块满足 <code>sz[u] + sz[nxt[u]] &gt; B</code>，"
      "把相邻块两两配对可知总块数 <code>K &lt;= ceil(2N / B) + 1</code>。另一方面，每次插入把新段切成每块大小 <code>&lt;= B</code>，每次合并确保新块 <code>&lt;= B</code>，"
      "因此每块大小始终 <code>&lt;= 2B</code>（本节写法下甚至恒 <code>&lt;= B</code>）。"),
    P("单次操作中，<code>locate</code> 和 <code>maintain</code> 的链表遍历耗时 <code>O(K) = O(N / B)</code>，<code>split</code> 拷贝与下传耗时 <code>O(B)</code>。"
      "由于 CPU 连续内存拷贝（<code>memcpy</code>）比链表随机指针跳转快数倍，实战中令 <code>B ≈ 1.5 * sqrt(N)</code> 到 <code>2 * sqrt(N)</code> 往往比精确 <code>sqrt(N)</code> 更快；"
      "在静态分块（如区间众数）里，预处理耗时 <code>O(N * K)</code>、单次查询耗时 <code>O(B)</code>，当 <code>N</code> 与 <code>M</code> 同阶时同样取 <code>B ≈ sqrt(N)</code> 达到总复杂度 <code>O((N + M) sqrt(N))</code>。"),
])

CHECK = [
    "能讲清块状链表如何用 split 与 maintain 把块数和块大小同时锁死在 O(sqrt(n))。",
    "能独立写出带空闲回收栈与 0 号头哨兵的块状链表模板，不漏掉 sizeof(int) 与 pushdown。",
    "能熟练写出静态序列分块的标准骨架：同块暴力特判 + 左右散块暴力 + 中间整块标记/预处理。",
]

CH1 = CH(
    "教主的魔法", "P2801", "普及+/提高", "https://www.luogu.com.cn/problem/P2801",
    [P("给定长度为 <code>N &lt;= 10^6</code> 的整数序列 <code>a[1..N]</code>，执行 <code>Q &lt;= 3000</code> 次操作："
       "<code>M l r W</code> 将区间 <code>[l, r]</code> 每个数加上 <code>W</code>（<code>1 &lt;= W &lt;= 1000</code>）；"
       "<code>A l r C</code> 询问区间 <code>[l, r]</code> 中有多少个数大于等于 <code>C</code>（<code>1 &lt;= C &lt;= 10^9</code>）。")],
    sample="输入：\n5 3\n1 2 3 4 5\nA 1 5 4\nM 3 5 1\nA 1 5 4\n\n输出：\n2\n3",
    hint=[
        "这是经典的静态序列分块：把长度为 N 的数组分成约 sqrt(N) 块，每块维护一个原数组副本并保持副本有序。",
        "整块修改只打加法懒标记 tag[b]（不影响块内相对顺序，无需重排！），散块修改后只重排这 1~2 块；整块查询直接对有序副本二分 lower_bound(C - tag[b])。",
    ],
    idea=[
        "取块长 <code>B = sqrt(N)</code>（约 <code>1000</code>），划分每块左右端点 <code>L[b], R[b]</code>，维护每块有序副本 <code>b[L[k]..R[k]]</code> 与整块加法标记 <code>tag[k]</code>。",
        "执行 <code>M l r W</code>：若 <code>l, r</code> 同块则直接改 <code>a[i] += W</code> 并重构该块有序副本；否则左右散块暴力加并各自重构副本，中间整块仅执行 <code>tag[k] += W</code>。",
        "执行 <code>A l r C</code>：散块逐个判 <code>a[i] + tag[bel[i]] &gt;= C</code>；整块在 <code>b[L[k]..R[k]]</code> 上用 <code>lower_bound</code> 找 <code>C - tag[k]</code>，计入后缀长度。单次操作 <code>O(sqrt(N) log sqrt(N))</code>，总计在 <code>Q = 3000</code> 下轻松通过。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
const int MAXB = 1050;

int n, q, B, cntB;
long long a[MAXN], b[MAXN], tag[MAXB];
int bel[MAXN], L[MAXB], R[MAXB];

void rebuild(int k) {
    for (int i = L[k]; i <= R[k]; ++i) b[i] = a[i];
    sort(b + L[k], b + R[k] + 1);
}

void range_add(int l, int r, long long w) {
    int bl = bel[l], br = bel[r];
    if (bl == br) {
        for (int i = l; i <= r; ++i) a[i] += w;
        rebuild(bl);
        return;
    }
    for (int i = l; i <= R[bl]; ++i) a[i] += w;
    rebuild(bl);
    for (int i = L[br]; i <= r; ++i) a[i] += w;
    rebuild(br);
    for (int k = bl + 1; k <= br - 1; ++k) tag[k] += w;
}

int range_query(int l, int r, long long c) {
    int bl = bel[l], br = bel[r], ans = 0;
    if (bl == br) {
        for (int i = l; i <= r; ++i)
            if (a[i] + tag[bl] >= c) ++ans;
        return ans;
    }
    for (int i = l; i <= R[bl]; ++i)
        if (a[i] + tag[bl] >= c) ++ans;
    for (int i = L[br]; i <= r; ++i)
        if (a[i] + tag[br] >= c) ++ans;
    for (int k = bl + 1; k <= br - 1; ++k) {
        long long need = c - tag[k];
        auto it = lower_bound(b + L[k], b + R[k] + 1, need);
        ans += (int)((b + R[k] + 1) - it);
    }
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n >> q)) return 0;
    for (int i = 1; i <= n; ++i) cin >> a[i];

    B = max(1, (int)sqrt(n));
    cntB = (n + B - 1) / B;
    for (int k = 1; k <= cntB; ++k) {
        L[k] = (k - 1) * B + 1;
        R[k] = min(n, k * B);
        for (int i = L[k]; i <= R[k]; ++i) bel[i] = k;
        rebuild(k);
    }

    while (q--) {
        char op;
        int l, r;
        long long x;
        cin >> op >> l >> r >> x;
        if (op == 'M') range_add(l, r, x);
        else cout << range_query(l, r, x) << '\n';
    }
    return 0;
}''',
    explain=[
        ("rebuild(k)", "只在修改散块时把原数组拷回 b[] 重排，整块加法只改 tag[k] 不重排。"),
        ("long long need = c - tag[k];", "块内真实值是 b[i] + tag[k]，因此判断 b[i] + tag[k] >= c 等价于查 b[i] >= c - tag[k]。"),
        ("if (bl == br)", "同块特判必不可少，防止左右散块循环扫出区间 [l, r]。"),
    ],
    pitfalls=[
        "散块查询时很容易忘了加上该块的整块懒标记 tag[bl] / tag[br]，导致漏算之前的整块加法。",
        "如果把 b[] 直接排序覆盖掉原数组 a[]，后续按位置单点修改就找不到原来的数了，必须分开保存 a[] 与 b[]。",
    ],
)

CH2 = CH(
    "[Violet] 蒲公英", "P4168", "省选/NOI-", "https://www.luogu.com.cn/problem/P4168",
    [P("给定长度为 <code>n &lt;= 40000</code> 的正整数序列 <code>a[1..n]</code>（<code>a[i] &lt;= 10^9</code>）与 <code>m &lt;= 50000</code> 次<b>强制在线</b>询问。"
       "每次读入加密参数 <code>l0, r0</code>，令 <code>l = (l0 + x - 1) % n + 1</code>，<code>r = (r0 + x - 1) % n + 1</code>（若 <code>l &gt; r</code> 则交换），"
       "其中 <code>x</code> 为上一次询问的答案（初始为 0）。求区间 <code>[l, r]</code> 中出现次数最多的数（次数相同时输出数值最小的那个）。")],
    sample="输入：\n6 3\n1 2 3 2 1 2\n1 5\n3 6\n1 5\n\n输出：\n1\n2\n1",
    hint=[
        "众数不满足区间可加性，线段树难以合并左右两半的众数；但对分块而言，区间 [l, r] 的众数只可能来自两个地方：中间整块的众数，或者左右两个散块里出现过的元素！",
        "先将原序列离散化到 1..U，预处理两张表：前 i 块中值 v 出现的总次数 cnt[i][v]，以及第 i 块到第 j 块的最小众数 mode[i][j]。",
    ],
    idea=[
        "对 <code>a[1..n]</code> 排序去重离散化到 <code>1..U</code>（<code>U &lt;= n &lt;= 40000</code>）。取块长 <code>B = 200</code>，共约 <code>200</code> 块。",
        "预处理前缀块频次 <code>cnt[k][v]</code>（前 <code>k</code> 块中值 <code>v</code> 出现次数，空间约 <code>205 * 40005 * 4 B ≈ 32 MB</code>），以及任意块区间 <code>[i, j]</code> 的最小众数 <code>mode[i][j]</code>，预处理总耗时 <code>O(n sqrt(n))</code>。",
        "回答查询 <code>[l, r]</code>：若 <code>bel[r] - bel[l] &lt;= 1</code> 直接暴力扫描 <code>[l, r]</code> 计数；否则令初选众数为 <code>mode[bl+1][br-1]</code>，用临时数组 <code>tmp[]</code> 统计左右散块中各元素频次，仅检查初选众数与散块中出现的至多 <code>2B</code> 个候选值（真实频次 = <code>cnt[br-1][v] - cnt[bl][v] + tmp[v]</code>），最后还原 <code>tmp[]</code> 为 0。单次查询 <code>O(sqrt(n))</code>。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 40005;
const int MAXB = 210;

int n, m, B, cntB, U;
int a[MAXN], raw[MAXN], disc[MAXN];
int bel[MAXN], L[MAXB], R[MAXB];
int cnt[MAXB][MAXN];
int mode_val[MAXB][MAXB];
int tmp[MAXN];

int query(int l, int r) {
    int bl = bel[l], br = bel[r];
    if (br - bl <= 1) {
        int best_v = 0, best_c = 0;
        for (int i = l; i <= r; ++i) {
            int v = a[i];
            int c = ++tmp[v];
            if (c > best_c || (c == best_c && v < best_v)) {
                best_c = c;
                best_v = v;
            }
        }
        for (int i = l; i <= r; ++i) tmp[a[i]] = 0;
        return disc[best_v];
    }

    for (int i = l; i <= R[bl]; ++i) ++tmp[a[i]];
    for (int i = L[br]; i <= r; ++i) ++tmp[a[i]];

    int best_v = mode_val[bl + 1][br - 1];
    int best_c = (cnt[br - 1][best_v] - cnt[bl][best_v]) + tmp[best_v];

    auto check_range = [&](int s, int t) {
        for (int i = s; i <= t; ++i) {
            int v = a[i];
            int c = (cnt[br - 1][v] - cnt[bl][v]) + tmp[v];
            if (c > best_c || (c == best_c && v < best_v)) {
                best_c = c;
                best_v = v;
            }
        }
    };
    check_range(l, R[bl]);
    check_range(L[br], r);

    for (int i = l; i <= R[bl]; ++i) tmp[a[i]] = 0;
    for (int i = L[br]; i <= r; ++i) tmp[a[i]] = 0;
    return disc[best_v];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n >> m)) return 0;
    for (int i = 1; i <= n; ++i) {
        cin >> raw[i];
        disc[i] = raw[i];
    }
    sort(disc + 1, disc + n + 1);
    U = (int)(unique(disc + 1, disc + n + 1) - (disc + 1));
    for (int i = 1; i <= n; ++i) {
        a[i] = (int)(lower_bound(disc + 1, disc + U + 1, raw[i]) - disc);
    }

    B = max(1, (int)sqrt(n));
    cntB = (n + B - 1) / B;
    for (int k = 1; k <= cntB; ++k) {
        L[k] = (k - 1) * B + 1;
        R[k] = min(n, k * B);
        for (int i = L[k]; i <= R[k]; ++i) bel[i] = k;
        memcpy(cnt[k], cnt[k - 1], (U + 1) * sizeof(int));
        for (int i = L[k]; i <= R[k]; ++i) ++cnt[k][a[i]];
    }

    for (int i = 1; i <= cntB; ++i) {
        int best_v = 0, best_c = 0;
        for (int j = i; j <= cntB; ++j) {
            for (int p = L[j]; p <= R[j]; ++p) {
                int v = a[p];
                int c = ++tmp[v];
                if (c > best_c || (c == best_c && v < best_v)) {
                    best_c = c;
                    best_v = v;
                }
            }
            mode_val[i][j] = best_v;
        }
        for (int p = L[i]; p <= n; ++p) tmp[a[p]] = 0;
    }

    int last_ans = 0;
    while (m--) {
        int l0, r0;
        cin >> l0 >> r0;
        int l = (int)((l0 + (long long)last_ans - 1) % n + 1);
        int r = (int)((r0 + (long long)last_ans - 1) % n + 1);
        if (l > r) swap(l, r);
        last_ans = query(l, r);
        cout << last_ans << '\n';
    }
    return 0;
}''',
    explain=[
        ("int best_c = (cnt[br - 1][best_v] - cnt[bl][best_v]) + tmp[best_v];", "中间整块众数本身也可能在散块里再次出现，必须把它的 tmp[best_v] 加上再与散块候选比较。"),
        ("if (br - bl <= 1)", "当 l 与 r 在同一块或紧邻两块时没有中间整块，直接暴力扫描 [l, r] 既快又省特判。"),
        ("(l0 + (long long)last_ans - 1) % n + 1", "last_ans 是离散化前的原值（最大 10^9），与 l0 相加可能接近 2e9，转 long long 防溢出。"),
    ],
    pitfalls=[
        "强制在线解密用的 last_ans 是离散化前的原始数值，而非离散化后的编号！",
        "查询完毕后只能把散块碰过的 tmp[a[i]] 清零，绝不能每次 memset(tmp, 0, sizeof(tmp))，否则单次查询退化到 O(n)。",
    ],
)

LESSONS = [LESSON(
    97, "块状链表与序列分块维护",
    "掌握块状链表的定位、分裂、合并与区间翻转懒标记，并贯通静态序列分块的整块维护与在线区间众数模型。",
    75, ["块状链表", "分裂合并", "序列维护"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 块状链表与分块思想", "《算法竞赛进阶指南》0x44 分块"],
)]
