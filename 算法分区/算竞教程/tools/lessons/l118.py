# -*- coding: utf-8 -*-
"""第 118 节 · 打表找规律、分段打表与常数优化"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "竞赛中常遇到两类棘手局面：一类是正面推公式毫无头绪，但小数据答案隐藏着极强的稀疏性或递推规律；"
    "另一类是理论复杂度刚好擦着时限边缘，需要用离线预处理或底层执行效率把耗时压进安全区。"
    "本节围绕<b>打表找规律</b>、<b>分段打表</b>与<b>常数优化</b>三条主线展开，建立「暴力探路 → 提炼性质/锚点 → 压榨执行常数」的实战闭环。"
))
SEC.append(Q(
    "打表不是投机取巧：本地暴力帮你看见解集结构，分段打表用空间和离线算力换在线时间，常数优化则把 CPU 缓存、I/O 与分支开销压到实处。"
))

# ================================================================ 主题 1：打表找规律
SEC.append(INTRO(
    "打表找规律：用小规模暴力暴露数学结构与稀疏解集",
    what=[P(
        "<b>打表找规律</b>是指先写一段绝对正确但复杂度较高的暴力程序，输出小规模输入（如 <code>n = 1..30</code>）的精确答案或合法解集，"
        "再通过差分、质因数分解、比值观察或规模统计，发现隐藏的单调性、周期性、递推式或「有效解极少」的结构特征，进而转化为高效正式算法。"
    )],
    can=[L([
        "<b>发现隐藏性质与剪枝条件</b>：例如打表反素数立刻看出质因子连续且指数非递增，从而把 <code>O(n)</code> 扫描压成几千节点的 DFS；",
        "<b>推导封闭公式或递推式</b>：对一维序列做一阶/二阶差分、前缀和或与常见数列（斐波那契、卡特兰、欧拉函数）对照；",
        "<b>构造对拍基准</b>：暴力表程序本身就是后续高效代码的现成对拍器，一举两得。"
    ])],
    frame=[
        C(r'''// 离线打表探路标准流程（示例：打印前 100 内的反素数及其质因数分解）
int bestDiv = 0;
for (int x = 1; x <= 100; ++x) {
    int d = count_divisors(x);
    if (d > bestDiv) {
        bestDiv = d;
        cout << x << " (d=" << d << "): ";
        print_factorization(x);   // 观察质因子与指数分布
    }
}''', "打表观察基本框架"),
        T(["观察手段", "最容易挖出的规律类型"], [
            ["一阶/二阶差分 <code>a[i]-a[i-1]</code>", "多项式通项、欧拉函数/素数前缀、分段线性规律"],
            ["质因数分解", "反素数、积性函数、完全平方数与幂次限制"],
            ["统计 <code>[1, 10⁶]</code> 内合法解个数", "判断解集是否极稀疏（适合反向构造或直接打整表）"],
            ["模小质数输出序列", "发现循环节长度（如 Pisano 周期、状态机循环）"],
        ]),
        DIAG("flow", cap="打表找规律与分段/卡常的实战工作流", items=[
            "写绝对正确的低效暴力程序",
            {"c": "输出 n = 1..50 的答案与结构特征", "t": "差分 / 质因数分解 / 统计密度"},
            {"q": "能否总结出严格数学定理或递推式？", "yes": "证明并改写为高效算法 / 剪枝搜索", "no": "改用分段打表（硬编码锚点）或常数优化"},
            "用原暴力程序对拍 1000 组小数据验证无误",
        ])
    ],
    cover="覆盖：打表方法论 / 观察清单 / 工作流",
    think=[
        ("看到前 10 项打表结果完全符合一个猜想公式，能不能直接提交而不做进一步验证？",
         "结论：风险极高，至少要扩大暴力验证范围并尝试反例证伪或补全证明。理由：竞赛题常在小数据出现巧合（例如前几项恰好是 2 的幂或小周期，到第 12 项出现进位或合数例外）；多花两分钟把暴力跑到 n = 30 或手推一步归纳证明，能避免整题 WA。常见错路：仅凭前 4~5 项盲猜规律直接交题。"),
    ],
))

SEC.append(DERIVE(
    "从反素数打表到「质因子连续且指数非递增」定理",
    [P(
        "问题：求不超过 <code>n</code>（<code>n ≤ 2 × 10⁹</code>）的约数个数最多的数中最小的一个（称为最大反素数）。"
        "直接枚举 <code>1..n</code> 求约数个数复杂度高达 <code>O(n√n)</code>，如何靠打表找出严格剪枝定理？"
    )],
    [("① 打表前 100 观察结构",
      [P(
          "运行暴力打印 <code>1..100</code> 的反素数序列，依次为："
          "<code>1, 2(2¹), 4(2²), 6(2¹3¹), 12(2²3¹), 24(2³3¹), 36(2²3²), 48(2⁴3¹), 60(2²3¹5¹)</code>。"
          "可以立刻发现两条惊人共性：质因子总是从 <code>2, 3, 5, ...</code> 连续取用，且指数满足 <code>e<sub>1</sub> ≥ e<sub>2</sub> ≥ e<sub>3</sub> ≥ ...</code>。"
      )],
      [P(
          "验证：为什么 <code>18 = 2¹3²</code> 不是反素数？它和 <code>12 = 2²3¹</code> 同为 <code>(1+1)(2+1) = 6</code> 个约数，但把更大指数放到更小底数 2 上数值严格更小（<code>12 &lt; 18</code>）。"
      )]),
     ("② 替换论证严格证明 + 搜索树规模估算",
      [P(
          "若某反素数 <code>x</code> 跳过素数 <code>p<sub>i</sub></code> 而用了更大的 <code>p<sub>j</sub></code>，或满足 <code>e<sub>i</sub> &lt; e<sub>j</sub></code>（<code>p<sub>i</sub> &lt; p<sub>j</sub></code>），"
          "交换两者的指数后约数个数 <code>∏(e<sub>k</sub> + 1)</code> 完全不变，但数值严格变小，与「同约数个数取最小」矛盾。"
          "此外 <code>2 × 3 × 5 × 7 × 11 × 13 × 17 × 19 × 23 × 29 = 6.47 × 10⁹ &gt; 2 × 10⁹</code>，故最多只需考虑前 10 个素数，且 <code>e<sub>1</sub> ≤ 30</code>。"
      )],
      [P(
          "验证：满足 <code>∏ p<sub>k</sub><sup>e<sub>k</sub></sup> ≤ 2 × 10⁹</code> 且 <code>e<sub>1</sub> ≥ e<sub>2</sub> ≥ ... ≥ e<sub>10</sub></code> 的状态总数在整棵搜索树中不到 2000 个节点，DFS 耗时不足 1 毫秒。"
      )])],
    [P(
        "结论：任何不超过 <code>2 × 10⁹</code> 的反素数只由前 10 个素数构成且指数单调非递增；先打表发现形态、再用交换论证落定理，直接把十亿规模压成千级搜索。"
    )],
    cover="覆盖：反素数打表观察 / 交换论证定理",
    think=[
        ("如果把题目范围扩大到 n ≤ 10^18，反素数 DFS 代码只需要改哪些地方？",
         "结论：需把素数表扩充到前 15 个素数（2 到 47，乘积已超过 10^18），把乘积判断改成 __int128 或除法防溢出，且把初始上界 lim 放宽到 60。理由：前 15 个素数连乘积约为 6.1×10^17，前 16 个（含 53）乘积超过 3×10^19 > 10^18，且 long long 直接相乘可能溢出 64 位符号上限。常见错路：仍只保留前 10 个素数或用 val * p <= n 判断导致乘法溢出变负数。"),
    ],
))

SEC.append(WALK(
    "打表找规律落地：反素数剪枝搜索",
    [P(
        '例题 · [POI 2001 / HAOI2007] 反素数 · '
        '<a href="https://www.luogu.com.cn/problem/P1463" target="_blank" rel="noopener">洛谷 P1463</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '给定正整数 <code>n</code>（<code>1 ≤ n ≤ 2 × 10⁹</code>），求不超过 <code>n</code> 的约数个数最多的数中最小的一个。'
    )],
    [("① 指数单调非递增的 DFS 剪枝核心",
      [C(r'''const int P[10] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29};
void dfs(int idx, ll val, ll divs, int lim) {
    if (divs > bestDiv || (divs == bestDiv && val < bestVal)) {
        bestDiv = divs;
        bestVal = val;
    }
    if (idx == 10) return;
    ll cur = val;
    for (int e = 1; e <= lim; ++e) {
        if (cur > n / P[idx]) break; // 除法判边界，杜绝溢出
        cur *= P[idx];
        dfs(idx + 1, cur, divs * (e + 1), e);
    }
}''', "核心剪枝 DFS")],
      [P(
          "参数 <code>lim</code> 强制下一位素数的指数不超过当前指数 <code>e</code>；循环从 <code>e = 1</code> 开始，意味着一旦某个素数指数取 0，后续更大素数自然不再扩展，同时保证质因子连续。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;
using ll = long long;

const int P[10] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29};
ll n, bestVal = 1, bestDiv = 1;

void dfs(int idx, ll val, ll divs, int lim) {
    if (divs > bestDiv || (divs == bestDiv && val < bestVal)) {
        bestDiv = divs;
        bestVal = val;
    }
    if (idx == 10) return;
    ll cur = val;
    for (int e = 1; e <= lim; ++e) {
        if (cur > n / P[idx]) break;
        cur *= P[idx];
        dfs(idx + 1, cur, divs * (e + 1), e);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    dfs(0, 1, 1, 31);
    cout << bestVal << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度由搜索树节点数决定（<code>n = 2 × 10⁹</code> 时仅遍历约 1600 个状态，耗时 &lt; 1ms），空间复杂度 <code>O(10)</code>；输入 <code>1000</code> 输出 <code>840</code>。"
      )])],
    [P(
        "竞赛用法：数论最值题先打表看最优解的素因子结构，常能直接提炼出单调性/连续性剪枝；注意更新答案时「约数更多优先，约数相同数值更小优先」的双关键字判定。"
    )],
    cover="覆盖：洛谷 P1463 / 反素数剪枝搜索",
    tags=["模型：打表性质剪枝", "O(千级状态)", "坑：溢出与双关键字更新"],
))

# ================================================================ 主题 2：分段打表
SEC.append(INTRO(
    "分段打表（Chunked Table）：离线锚点与在线余数补算的折中术",
    what=[P(
        "<b>分段打表</b>用于求解满足前缀可加性或状态可延续的大值域单点查询（如求 <code>[1, n]</code> 的答案，<code>n ≤ 10⁸ ~ 10⁹</code>）："
        "把值域按固定块长 <code>B</code> 划分为若干段，<b>本地离线</b>跑出每个整块右端点 <code>k · B</code> 处的前缀答案 <code>anchor[k]</code> 硬编码进源程序；"
        "提交评测时，在线只需读取锚点 <code>anchor[n / B]</code>，再补算长度不超过 <code>B</code> 的零散区间 <code>(⌊n / B⌋ · B, n]</code>。"
    )],
    can=[L([
        "<b>把在线时间从 O(N) 压到 O(B)</b>：同时把源码长度控制在 <code>O(N / B)</code> 字节，规避 OJ 源码 50KB/100KB 上限；",
        "<b>适用前提</b>：目标函数必须支持「从任意锚点 <code>k·B</code> 起步独立补算后面一小段」，例如区间筛素数、前缀计数、递推状态可保存的线性序列；",
        "<b>不适用场景</b>：若状态本身极大无法塞进源码（如每次需保存几万个 DP 值），或题目是多组大范围随机区间且无前缀可减性，则不宜分段打表。"
    ])],
    frame=[
        C(r'''// 分段打表在线查询通用骨架
const int B = 5000000;
const int ANCHOR[] = { 0, 348513, 664579, /* ... 本地离线生成 */ };

int solve(int n) {
    int k = n / B;                 // 找到左侧最近锚点
    int ans = ANCHOR[k];           // O(1) 取出前 k*B 的前缀结果
    int L = k * B + 1, R = n;      // 只需补算长度 < B 的零散段
    if (L <= R) ans += calc_range(L, R);
    return ans;
}''', "分段打表基本框架"),
        DIAG("array", cap="分段打表（B = 5×10⁶）查询 n = 12345678 的锚点与补算区间示意",
             cells=["0", "5×10⁶ (348513)", "10⁷ (664579)", "补算 (10⁷, 12345678]", "1.5×10⁷ (970704)"],
             idx=False, hl=[2, 3], marks={2: "锚点 k=2", 3: "在线区段"},
             note="前 10⁷ 的 664579 个素数直接查表 O(1) 拿到，在线仅对长度 2.34×10⁶ 的区间做一次区间埃氏筛。")
    ],
    cover="覆盖：分段打表原理 / 骨架 / 锚点区间图",
    think=[
        ("分段打表时，如果目标值很大导致每个锚点数字占 10 个字符，OJ 限制代码长度 50KB，块长 B 最小应怎么估算？",
         "结论：设上限 N = 10^9，每个锚点含逗号约占 12 字节，50KB 最多放约 4000 个锚点，因此块长 B 至少需取 N / 4000 = 2.5×10^5（实战常留安全余量取 10^6 ~ 5×10^6）。理由：代码体积与锚点个数 N/B 成正比，若 B 选太小会导致源码超过 OJ 字符限制无法提交；选太大又会让在线补算超时。常见错路：只算在线耗时不估算数组字符数，结果本地写完贴进评测机报代码过长。"),
    ],
))

SEC.append(DERIVE(
    "分段打表的块长平衡与区间补算加速",
    [P(
        "问题：统计 <code>1..n</code>（<code>n ≤ 10⁸</code>）内素数个数。全范围筛 <code>10⁸</code> 需开大数组并耗时较长；若用分段打表，怎样做到<b>源码极短（仅 21 个锚点）</b>且<b>在线内存 &lt; 2MB、耗时仅数毫秒</b>？"
    )],
    [("① 选定块长 B = 5 × 10⁶ 与锚点预计算",
      [P(
          "令 <code>B = 5 × 10⁶</code>，<code>[0, 10⁸]</code> 只需 <code>21</code> 个锚点（从 <code>anchor[0] = 0</code> 到 <code>anchor[20] = 5761455</code>），硬编码进源码不到 200 字节。"
          "在线补算区间 <code>[L, R] = [k·B + 1, n]</code> 的长度至多 <code>5 × 10⁶</code>。"
      )],
      [P(
          "验证：任何不超过 <code>10⁸</code> 的合数必有不超过 <code>√10⁸ = 10⁴</code> 的质因子。"
          "因此在线只需先用普通埃氏筛求出 <code>≤ 10⁴</code> 的 <code>1229</code> 个小素数，再用它们筛掉区间 <code>[L, R]</code> 内的所有合数即可。"
      )]),
     ("② 区间埃氏筛的起点定位公式",
      [P(
          "对每个小素数 <code>p ≤ √R</code>，它在区间 <code>[L, R]</code> 内第一个需要标记的合数是 "
          "<code>start = max(p · p, ⌈L / p⌉ · p) = max(p · p, ((L + p - 1) / p) · p)</code>。"
          "再以步长 <code>p</code> 标记到 <code>R</code>，数组下标平移为 <code>x - L</code>，仅需 <code>5 × 10⁶</code> 字节（约 5MB，用 <code>bitset</code> 更只需 0.6MB）。"
      )],
      [P(
          "验证：取 <code>L = 10⁷ + 1, p = 3</code>，<code>((10000001 + 2) / 3) * 3 = 10000002</code>，恰为区间内第一个 3 的倍数且大于 <code>3² = 9</code>；若 <code>L = 1, p = 3</code>，<code>max(9, 3) = 9</code> 避免把素数 3 自己筛掉。"
      )])],
    [P(
        "结论：21 个离线锚点 + <code>√R</code> 小素数区间筛，在线时间仅 <code>O(B log log R)</code>、内存不足 1MB，在零风险代码体积下把素数计数提速一个数量级。"
    )],
    cover="覆盖：块长权衡 / 区间筛起点公式",
))

SEC.append(WALK(
    "分段打表落地：亿级素数计数",
    [P(
        '例题 · 素数个数 · '
        '<a href="https://www.luogu.com.cn/problem/P3912" target="_blank" rel="noopener">洛谷 P3912</a> '
        '<span class="badge diff">普及-</span> —— '
        '给定整数 <code>n</code>（<code>1 ≤ n ≤ 10⁸</code>），输出 <code>1</code> 到 <code>n</code> 中素数的总个数。'
    )],
    [("① 21 个精确锚点与区间筛补算",
      [C(r'''const int B = 5000000;
const int ANCHOR[21] = {
    0, 348513, 664579, 970704, 1270607, 1565927,
    1857859, 2146775, 2433654, 2718160, 3001134,
    3282200, 3562115, 3840554, 4118064, 4394304,
    4669382, 4943731, 5216954, 5489749, 5761455
};
// 区间筛 [L, R] 内的合数
for (int p : smallPrimes) {
    if (1LL * p * p > R) break;
    long long st = max(1LL * p * p, (L + p - 1) / p * p);
    for (long long j = st; j <= R; j += p) isComp[j - L] = 1;
}''', "核心锚点与区间补算")],
      [P(
          "<code>ANCHOR[k]</code> 保存 <code>[1, k · 5×10⁶]</code> 的精确素数个数；<code>st</code> 用 <code>long long</code> 计算防止 <code>j += p</code> 接近 <code>10⁸</code> 或更大范围时溢出，若 <code>L == 1</code> 需把 <code>1</code> 手动标为合数。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int B = 5000000;
const int ANCHOR[21] = {
    0, 348513, 664579, 970704, 1270607, 1565927,
    1857859, 2146775, 2433654, 2718160, 3001134,
    3282200, 3562115, 3840554, 4118064, 4394304,
    4669382, 4943731, 5216954, 5489749, 5761455
};

bitset<B + 5> isComp;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (!(cin >> n)) return 0;
    int k = n / B;
    int ans = ANCHOR[k];
    long long L = 1LL * k * B + 1, R = n;
    if (L <= R) {
        int lim = (int)sqrt((double)R) + 1;
        vector<uint8_t> small(lim + 1, 0);
        vector<int> primes;
        for (int i = 2; i <= lim; ++i) {
            if (!small[i]) {
                primes.push_back(i);
                for (long long j = 1LL * i * i; j <= lim; j += i)
                    small[(int)j] = 1;
            }
        }
        if (L == 1) isComp[0] = 1;
        for (int p : primes) {
            if (1LL * p * p > R) break;
            long long st = max(1LL * p * p, (L + p - 1) / p * p);
            for (long long j = st; j <= R; j += p) isComp[(int)(j - L)] = 1;
        }
        for (long long x = L; x <= R; ++x)
            if (!isComp[(int)(x - L)]) ++ans;
    }
    cout << ans << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度 <code>O(B log log n)</code>（<code>n = 10⁸</code> 时在线最多筛 <code>5 × 10⁶</code> 个数，耗时约 15ms），空间仅 <code>0.6MB</code>；输入 <code>10</code> 输出 <code>4</code>，输入 <code>100000000</code> 直接 <code>O(1)</code> 输出 <code>5761455</code>。"
      )])],
    [P(
        "竞赛用法：凡是大值域单点前缀计数题（如区间素数、数位统计、单点阶乘取模）都可用分段打表压时间；切记本地打表程序必须和在线补算的边界口径严格一致（左开右闭 <code>(kB, n]</code> 切勿重算或漏算 <code>kB</code>）。"
    )],
    cover="覆盖：洛谷 P3912 / 分段打表与区间筛",
    tags=["模型：分段打表", "O(B log log n)", "坑：锚点边界 L=1 与溢出"],
))

# ================================================================ 主题 3：常数优化
SEC.append(INTRO(
    "常数优化（卡常）：压榨 I/O、缓存局部性与取模指令",
    what=[P(
        "<b>常数优化</b>指在算法渐近复杂度不变的前提下，针对计算机体系结构瓶颈（I/O 缓冲、CPU Cache 命中率、除法/取模延迟、分支预测失败、容器动态分配开销）做定点改造，常能把运行时间压缩 <b>2 ~ 10 倍</b>。"
    )],
    can=[L([
        "<b>I/O 加速</b>：<code>ios::sync_with_stdio(false); cin.tie(nullptr);</code> 搭配 <code>'\\n'</code>（禁 <code>endl</code>），百万级读入进一步用 <code>fread</code> 块缓冲快读可将 800ms 压到 40ms；",
        "<b>内存与缓存友好</b>：多维数组按行主序（内层连续下标）遍历；布尔大数组改用 <code>bitset</code> 或 <code>uint8_t</code>；邻接表用紧凑数组/预留 <code>reserve</code> 减少堆碎片；",
        "<b>算术指令降耗</b>：取模 <code>%</code> 与除法比加减法慢一个数量级，模加改 <code>if (a &gt;= MOD) a -= MOD</code>，循环中把 <code>i * p &lt;= n</code> 换成定界遍历。"
    ])],
    frame=[
        C(r'''// fread 块缓冲快读模板（百万整数输入必备，文件结束安全）
namespace FastIO {
    static char buf[1 << 20], *p1 = buf, *p2 = buf;
    inline char gc() {
        return p1 == p2 && (p2 = (p1 = buf) + fread(buf, 1, 1 << 20, stdin), p1 == p2) ? EOF : *p1++;
    }
    inline int read() {
        int x = 0, sgn = 1; char c = gc();
        while (c != EOF && (c < '0' || c > '9')) { if (c == '-') sgn = -1; c = gc(); }
        while (c >= '0' && c <= '9') { x = x * 10 + (c ^ 48); c = gc(); }
        return x * sgn;
    }
}''', "fread 快读基本框架"),
        DIAG("compare", cap="高收益常数优化 vs 常见无效/负优化对比",
             left=("高收益卡常（实测 2x~10x）", [
                 "fread 快读 + 缓冲快写（百万 I/O 提速 5x+）",
                 "矩阵/DP 改行主序遍历提升 Cache 命中率",
                 "大布尔表改 bitset / 奇偶压位减少访存 8x~16x",
                 "模加用减法替代 %，减少循环内除法指令",
             ]),
             right=("常见无效或负优化（避坑）", [
                 "现代 C++17 盲加 register（已被废弃/无效果）",
                 "用 endl 刷新缓冲区（百万行输出慢 20 倍）",
                 "unordered_map 不 reserve 且被卡哈希冲突",
                 "先不优化算法复杂度就乱加 inline 宏定义",
             ]))
    ],
    cover="覆盖：I/O / Cache / 算术卡常与避坑对比",
    think=[
        ("为什么在矩阵乘法中仅仅把循环顺序从 i-j-k 改成 i-k-j，代码一行逻辑没变却能快 3~5 倍？",
         "结论：改序后内层循环对 B[k][j] 和 C[i][j] 均为连续顺序访存，极大提升了 CPU L1/L2 Cache 命中率。理由：C++ 二维数组按行优先连续存放，i-j-k 写法在内层按列跳步读取 B[k][j]，几乎每次访问都触发 Cache Miss 去读主存；改为 i-k-j 后 A[i][k] 固定在寄存器，B[k][j] 与 C[i][j] 均顺序步进 1，硬件预取器全速命中。常见错路：只数循环次数都是 n^3，误以为运行时间必然相同。"),
    ],
))

SEC.append(WALK(
    "用法 · 常数优化综合落地：亿级线性筛与百万查询快读快写",
    [P(
        '对应题目：<a href="https://www.luogu.com.cn/problem/P3383" target="_blank" rel="noopener">洛谷 P3383 【模板】线性筛素数</a> '
        '<span class="badge diff">普及-</span> —— '
        '给定上限 <code>n ≤ 10⁸</code> 与 <code>q ≤ 10⁶</code> 次询问，每次询问第 <code>k</code> 小的素数。'
        '该题兼具「亿级筛法访存」与「百万次 I/O」两大经典卡常场景。'
    )],
    [("① bitset 压内存 + 奇偶特判降访存 + 块缓冲快写",
      [C(r'''bitset<100000001> vis;           // 仅占 12.5MB，比 bool 数组省 8 倍带宽
int primes[6000005], pcnt = 0;   // 10^8 内共 5,761,455 个素数
// 线性筛：仅枚举奇数可进一步把外层和访存减半
primes[pcnt++] = 2;
for (int i = 3; i <= n; i += 2) {
    if (!vis[i]) primes[pcnt++] = i;
    for (int j = 1; j < pcnt; ++j) {
        int p = primes[j];
        if (1LL * i * p > n) break;
        vis[i * p] = 1;
        if (i % p == 0) break;
    }
}''', "压位线性筛核心")],
      [P(
          "用 <code>bitset</code> 将 100MB 压缩到 12.5MB 大幅降低内存带宽压力；直接跳过所有偶数（仅保留 <code>2</code> 并从 <code>j = 1</code> 起枚举奇素数）令外层循环减半，内层用 <code>1LL * i * p &gt; n</code> 避免频繁除法。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

namespace FastIO {
    static char ibuf[1 << 20], *p1 = ibuf, *p2 = ibuf;
    static char obuf[1 << 20], *op = obuf;
    inline char gc() {
        return p1 == p2 && (p2 = (p1 = ibuf) + fread(ibuf, 1, 1 << 20, stdin), p1 == p2) ? EOF : *p1++;
    }
    inline int read() {
        int x = 0; char c = gc();
        while (c != EOF && (c < '0' || c > '9')) c = gc();
        while (c >= '0' && c <= '9') { x = x * 10 + (c ^ 48); c = gc(); }
        return x;
    }
    inline void flush() { fwrite(obuf, 1, op - obuf, stdout); op = obuf; }
    inline void pc(char c) {
        if (op == obuf + (1 << 20)) flush();
        *op++ = c;
    }
    inline void write(int x) {
        char s[12]; int t = 0;
        do { s[t++] = char('0' + x % 10); x /= 10; } while (x);
        while (t--) pc(s[t]);
        pc('\n');
    }
}

bitset<100000001> vis;
int primes[6000005], pcnt = 0;

int main() {
    int n = FastIO::read();
    int q = FastIO::read();
    if (n >= 2) primes[pcnt++] = 2;
    for (int i = 3; i <= n; i += 2) {
        if (!vis[i]) primes[pcnt++] = i;
        for (int j = 1; j < pcnt; ++j) {
            int p = primes[j];
            if (1LL * i * p > n) break;
            vis[i * p] = 1;
            if (i % p == 0) break;
        }
    }
    while (q--) {
        int k = FastIO::read();
        FastIO::write(primes[k - 1]);
    }
    FastIO::flush();
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度 <code>O(n + q)</code>，空间约 36MB（<code>bitset</code> 12.5MB + <code>primes</code> 23MB）；配合 <code>fread / fwrite</code> 缓冲，<code>n = 10⁸, q = 10⁶</code> 总耗时可压至 0.4 秒内。"
      )])],
    [P(
        "竞赛用法：当 <code>q ≥ 5 × 10⁵</code> 或数组规模达到 <code>10⁸</code> 时，优先从「快读快写 + bitset 压位 + 跳过偶数/无效分支」三处下手；务必在程序退出前调用 <code>FastIO::flush()</code> 刷出输出缓冲。"
    )],
    cover="覆盖：洛谷 P3383 / 压位筛与块缓冲快读快写",
    tags=["模型：常数优化综合", "O(n + q)", "坑：漏 flush 与下标偏移"],
    think=[
        ("使用 fread 快读后，还能在同一份程序里混用 scanf 或 cin 读入其余字符串吗？",
         "结论：绝对不能混用，否则后续读入会出现截断或读空。理由：fread 一次性把标准输入流的一大块（如 1MB）提前搬进自定义数组 ibuf，操作系统或 C 库底层文件指针已经被推到很后面，此时再调 cin/scanf 只能读到 1MB 之后的数据甚至直接 EOF。常见错路：只用快读读整数、遇到字符串随手换回 cin，结果本地测小文件直接读不到内容。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（分段打表边界重算/漏算）：</b>若 <code>ANCHOR[k]</code> 记录的是闭区间 <code>[1, k·B]</code> 的答案，在线补算必须从 <code>k·B + 1</code> 开始到 <code>n</code>；写成从 <code>k·B</code> 开始会把端点素数重复计数一次。",
    "<b>错 2（快写忘记最后 flush）：</b>使用 <code>fwrite</code> 输出缓冲区时，程序结束前漏调 <code>flush()</code> 会导致最后一批答案留在内存没输出，直接整题 WA。",
    "<b>错 3（fread 与 cin/scanf 混用）：</b><code>fread</code> 预读了整块输入流，混用标准流会导致读取错位；同一份代码必须统一输入通道。",
    "<b>错 4（盲目卡常不先查复杂度）：</b>用 <code>O(n²)</code> 暴力去套快读和位运算永远过不了 <code>n = 10⁵</code>；常数优化只在复杂度正确且耗时在时限 1~5 倍内时才真正有效。",
]))

SEC.append(REPRO(
    "独立编写一份本地暴力程序，验证反素数前 15 项并自己重新生成 P3912 的 21 个锚点数组，核对每一个锚点是否与文中完全一致。",
    "用一份 100 万行整数的测试文件分别测试 cin（带 endl）、关闭同步 cin（带 '\\n'）和 fread/fwrite 块缓冲的真实耗时差距。",
))

M = MATH("数学补给：素数密度估算与空间预算", [
    P(
        "<b>1. 素数定理与数组开多大：</b>不超过 <code>n</code> 的素数个数满足渐近公式 <code>π(n) ≈ n / ln(n)</code>。"
        "当 <code>n = 10⁸</code> 时，<code>10⁸ / ln(10⁸) ≈ 5.43 × 10⁶</code>，精确值为 <code>5,761,455</code>，因此 <code>primes</code> 数组开 <code>6 × 10⁶</code> 既不越界也不浪费内存。"
    ),
    P(
        "<b>2. 内存与字节估算：</b><code>bool[10⁸]</code> 占 <code>100MB</code>，而 <code>bitset&lt;10⁸&gt;</code> 按 1 bit 存储仅占 <code>12.5MB</code>；"
        "每个 <code>int</code> 占 4 字节，<code>6 × 10⁶</code> 个 <code>int</code> 约 <code>22.9MB</code>。"
        "分段打表场景下，<code>N = 10⁹</code> 若要求源码内表体积 &lt; 30KB，每个数平均 10 字节则最多放 3000 个锚点，块长 <code>B</code> 至少应取 <code>3.5 × 10⁵</code> 以上。"
    ),
])

CHECK = [
    "能针对未知规律题写出小数据暴力打表程序，并通过差分、质因数分解或密度统计定位隐藏结构。",
    "能独立设计分段打表的块长 B、离线生成锚点并在在线代码中无误补算余数区间。",
    "能默写 fread/fwrite 快读快写，并说清行主序缓存、bitset 压位与减少取模生效的底层原因。",
]

CH1 = CH(
    "[SDOI2008] 仪仗队", "P2158", "提高+/省选-", "https://www.luogu.com.cn/problem/P2158",
    [P(
        "给出 <code>n × n</code>（<code>1 ≤ n ≤ 40000</code>）的方阵，你站在左下角 <code>(0, 0)</code> 位置，方阵人员位于 <code>(x, y)</code>（<code>0 ≤ x, y &lt; n</code>）。"
        "视线被连线上的其他人遮挡时看不到后方，求你一共能看到多少人。"
    )],
    sample="输入：\n4\n\n输出：\n9",
    hint=[
        "先对 n = 1, 2, 3, 4, 5, 6 暴力判断 gcd(x, y) == 1 打表输出答案序列。",
        "观察相邻两项的差值 ans[n] - ans[n - 1]：依次是 3, 2, 4, 4, 8, 4……这正是 2 倍的哪个经典数论函数？",
        "注意特判 n = 1 时方阵里只有自己一个人，答案为 0。",
    ],
    idea=[
        "打表小数据得 <code>n = 1..6</code> 答案为 <code>0, 3, 5, 9, 13, 21</code>；除坐标轴上 <code>(1,0)、(0,1)</code> 与对角线 <code>(1,1)</code> 共 3 人外，其余可见点 <code>(x, y)</code> 充要条件为 <code>gcd(x, y) = 1</code>。",
        "按 <code>x &gt; y</code> 与 <code>x &lt; y</code> 对称统计：对每个 <code>x ∈ [2, n - 1]</code>，满足 <code>1 ≤ y &lt; x</code> 且 <code>gcd(x, y) = 1</code> 的 <code>y</code> 恰好有 <code>φ(x)</code> 个，故 <code>n ≥ 2</code> 时总数为 <code>3 + 2 ∑<sub>i=2..n-1</sub> φ(i)</code>。",
        "线性筛在 <code>O(n)</code> 内一次预处理全部欧拉函数 <code>φ(i)</code> 即可秒杀。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    if (n == 1) {
        cout << 0 << '\n';
        return 0;
    }
    vector<int> phi(n, 0), primes;
    vector<uint8_t> vis(n, 0);
    phi[1] = 1;
    for (int i = 2; i < n; ++i) {
        if (!vis[i]) {
            primes.push_back(i);
            phi[i] = i - 1;
        }
        for (int p : primes) {
            if (1LL * i * p >= n) break;
            vis[i * p] = 1;
            if (i % p == 0) {
                phi[i * p] = phi[i] * p;
                break;
            }
            phi[i * p] = phi[i] * (p - 1);
        }
    }
    long long ans = 3;
    for (int i = 2; i < n; ++i) ans += 2LL * phi[i];
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("if (n == 1) cout << 0", "方阵仅有 (0, 0) 自己一人，公式 3 + 2∑φ 仅适用于 n ≥ 2，必须特判。"),
        ("phi[i * p] = phi[i] * p / (p - 1)", "线性筛利用欧拉函数积性与质因子整除性质在 O(n) 内算出全部 φ(i)。"),
        ("ans += 2LL * phi[i]", "对称累加 x > y 与 x < y 两侧互质点对，用 long long 防止大 n 溢出。"),
    ],
    pitfalls=[
        "忘记特判 n = 1 输出 3 导致 WA。",
        "循环上限写成 i <= n 而不是 i < n，坐标范围是 0..n-1 而非 1..n。",
    ],
)

CH2 = CH(
    "魔法指纹", "P1822", "提高+/省选-", "https://www.luogu.com.cn/problem/P1822",
    [P(
        "定义变换 <code>f(x)</code> 为将正整数 <code>x</code> 相邻两位十进制数字作差的绝对值依次拼成的新整数（去掉前导零，全零则为 0）。"
        "若不断施加 <code>f</code> 最终能得到 <code>7</code>，则称 <code>x</code> 为幸运数。求闭区间 <code>[A, B]</code>（<code>1 ≤ A ≤ B ≤ 10⁹</code>）内幸运数的个数。"
    )],
    sample="输入：\n1 100\n\n输出：\n6",
    hint=[
        "先写暴力统计 [1, 10000] 内有多少个幸运数：你会惊讶地发现只有 121 个！整个 [1, 10^9] 内有效解其实非常稀疏。",
        "既然解极少且每个幸运数 x 变一步后仍是幸运数 y = f(x)，可以反过来从 7 出发，由 y 反向还原所有满足 f(x) = y 的原像 x。",
        "小心前导零！例如 f(1118) = 007 = 7，所以 x 的前若干位可能完全相同，对应 f(x) 开头被删掉的若干个 0。",
    ],
    idea=[
        "打表发现幸运数极其稀疏：<code>[1, 10⁹]</code> 内仅有 <code>160,218</code> 个幸运数（<code>10⁹</code> 本身变换得 <code>1</code> 非幸运，故所有解均不超过 9 位数）。",
        "使用反向 BFS + DFS 生成全部不超过 <code>B</code> 的幸运数：队列初始放 <code>7</code>；对队头 <code>L</code> 位数字 <code>y</code>，枚举原像 <code>x</code> 的首数字 <code>d<sub>0</sub> ∈ [1, 9]</code> 与连续重复次数（对应 <code>f(x)</code> 被抹去的前导 0 个数），随后按 <code>y</code> 的各位差值逐位向后扩展 <code>last ± d</code>。",
        "注意当某位差值 <code>d == 0</code> 时 <code>last + 0</code> 与 <code>last - 0</code> 相同，只能扩展一次避免重复计数；统计所有落在 <code>[A, B]</code> 内的生成数即可，耗时仅约 5ms（本题也支持离线分段打表，反向生成则兼具极简与零体积）。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

long long A, B, ans = 0;
int ds[12], L;
queue<int> q;

void dfs(long long cur, int idx) {
    if (cur > B) return;
    if (idx == L) {
        if (cur >= A) ++ans;
        if (cur < 100000000LL) q.push((int)cur);
        return;
    }
    int last = (int)(cur % 10);
    int d = ds[idx];
    if (d == 0) {
        dfs(cur * 10 + last, idx + 1);
    } else {
        if (last + d <= 9) dfs(cur * 10 + last + d, idx + 1);
        if (last - d >= 0) dfs(cur * 10 + last - d, idx + 1);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> A >> B;
    if (7 >= A && 7 <= B) ++ans;
    if (7 <= B) q.push(7);

    long long pw10[10] = {1};
    for (int i = 1; i <= 9; ++i) pw10[i] = pw10[i - 1] * 10;

    while (!q.empty()) {
        int y = q.front();
        q.pop();
        L = 0;
        for (int t = y; t; t /= 10) ds[L++] = t % 10;
        reverse(ds, ds + L);

        for (int d0 = 1; d0 <= 9; ++d0) {
            long long cur = d0;
            for (int totLen = L + 1; totLen <= 9; ++totLen) {
                if (cur * pw10[L] > B) break;
                dfs(cur, 0);
                cur = cur * 10 + d0;
            }
        }
    }
    cout << ans << '\n';
    return 0;
}''',
    explain=[
        ("for (int totLen = L + 1; totLen <= 9; ++totLen)", "枚举 f(x) 被剥离的前导零个数：totLen - L 个连续相同首数字 d0 产生 totLen - L - 1 个前导零。"),
        ("if (d == 0) dfs(cur * 10 + last, ...)", "差值为 0 时 +0 与 -0 是同一分支，必须单分支递归，否则答案翻倍。"),
        ("if (cur < 100000000LL) q.push(cur)", "不超过 8 位的幸运数才能继续反向扩展出 ≤ 9 位的合法原像，10^9 本身非幸运数。"),
    ],
    pitfalls=[
        "遗漏 f(x) 存在前导零的情况（如 118 → 07 → 7），少算大量幸运数。",
        "差值 d == 0 时写了两次递归分支导致同一数字被重复计入答案。",
    ],
)

LESSONS = [LESSON(
    118, "打表找规律、分段打表与常数优化",
    "学会用暴力打表挖掘稀疏解集与数论剪枝，掌握分段打表锚点平衡及 I/O、缓存与压位常数优化技巧。",
    65, ["打表", "分段打表", "常数优化"], "提高-",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 打表与常数优化", "《算法竞赛进阶指南》数论与搜索剪枝章节"],
)]
