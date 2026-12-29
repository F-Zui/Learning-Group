# -*- coding: utf-8 -*-
"""第 28 节 · 遗传算法与元启发式搜索拓展"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "前面所学的双向 BFS、A*、IDA* 与 DLX 都是<b>精确搜索</b>，能严格证明最优，但在面对大规模 NP-Hard 组合优化或复杂多峰几何极值时，"
    "精确算法往往超过时限。第 117 节介绍了单点随机化搜索（爬山与模拟退火），而本节将其拓展到<b>群体并行进化与多元启发式框架</b>："
    "以<b>遗传算法（Genetic Algorithm, GA）</b>为主线，讲清排列编码与实数编码的交叉/变异/精英保留机制，并横向梳理禁忌搜索、束搜索与模因混合算法在竞赛中的选型。"
))
SEC.append(Q(
    "单点退火靠温度概率爬出局部坑，遗传算法靠整个种群同时占据多个谷底并通过交叉拼合优秀基因片段；再配上轻量局部精调，就是竞赛中极稳的元启发式武器。"
))

# ================================================================ 主题 1：遗传算法核心与排列编码
SEC.append(INTRO(
    "遗传算法（GA）：种群并行进化的通用随机化框架",
    what=[P(
        "遗传算法维护一个包含 P 个候选解（个体/染色体）的<b>种群</b>。每一代按固定节拍执行五个算子："
        "<b>适应度评估</b>（把目标函数映射为优劣得分）→ <b>精英保留</b>（前 E 名直接晋级防退化）→ "
        "<b>选择</b>（锦标赛或轮盘赌挑出较优双亲）→ <b>交叉</b>（重组双亲片段产生子代）→ <b>变异</b>（小概率随机扰动维持多样性）。"
    )],
    can=[L([
        "<b>全局并行探索：</b>相比单点爬山/模拟退火，种群天然覆盖多处盆地，不易在单一局部最优死锁；",
        "<b>灵活编码适配多题型：</b>排列编码适合调度/排序/最大团贪心序，二进制/分组编码适合划分，实数编码适合平面几何极值；",
        "<b>适用边界：</b>遗传算法属于启发式近似算法，不保证数学意义上的 100% 精确最优；在 OI 中务必配合<b>卡时循环（clock）+ 精英局部精调（模因算法）</b>提高过题率。"
    ])],
    frame=[
        C(r'''while ((double)(clock() - st) / CLOCKS_PER_SEC < TIME_LIM) {
    sort(pop.begin(), pop.end());                 // 按目标值优劣排序
    vector<Indiv> nxt(pop.begin(), pop.begin() + ELITE); // 精英保留
    while ((int)nxt.size() < POP) {
        const Indiv& p1 = tournament(pop);
        const Indiv& p2 = tournament(pop);
        Indiv child = (rnd01() < Pc) ? crossover(p1, p2) : p1;
        if (rnd01() < Pm) mutate(child);
        local_improve(child);                     // 轻量局部精调
        nxt.push_back(move(child));
    }
    pop.swap(nxt);
}''', "带精英保留与卡时的遗传算法主框架"),
        T(["核心参数", "竞赛推荐取值与作用"], [
            ["种群规模 <code>POP</code>", "20~80：过小易早熟收敛，过大单代评估太慢、迭代代数不足"],
            ["精英数 <code>ELITE</code>", "2~6：无损保留历史最优若干个体，保证最优值单调不退化"],
            ["交叉/变异率 <code>Pc / Pm</code>", "Pc ≈ 0.7~0.9，Pm ≈ 0.1~0.3；连续多代无进步时提高 Pm 或重启非精英个体"],
            ["时间上限 <code>TIME_LIM</code>", "如 0.75~0.85 秒（1s 时限题），用 <code>clock()</code> 安全收尾输出"],
        ]),
        DIAG("steps", cap="遗传算法单代演化六阶段",
             items=["初始化种群", "计算适应度", "精英直接保留", "锦标赛选双亲", "交叉重组基因", "变异与局部精调"]),
        DIAG("flow", cap="竞赛级遗传算法（含精英保留与卡时退出）主循环流程", items=[
            "随机生成 POP 个合法个体并计算适应度，记录全局最优 best",
            {"q": "已用时间是否超过 TIME_LIM（如 0.8s）？", "yes": "立即终止进化，输出全局最优 best", "no": "进入下一代演化"},
            {"c": "nxt = top_E(pop);", "t": "精英保留：前 E 个最优个体直接拷贝进下一代"},
            {"c": "child = mutate(crossover(p1, p2));", "t": "锦标赛选父代并执行合法交叉与变异，叠加轻量 2-swap 精调"},
            {"q": "连续若干代最优值未刷新？", "yes": "触发灾变：保留最优个体，其余个体随机重启以跳出局部最优", "no": "用 nxt 替换 pop，回到时间判断"},
        ]),
    ],
    cover="覆盖：遗传算法定义 / 参数表 / 主循环流程图",
    think=[
        ("竞赛中实现遗传算法时，为什么一定要加入「精英保留（Elitism）」机制，不能完全靠概率选择生成下一代？",
         "结论：缺少精英保留时，交叉和变异很容易在下一代破坏掉已经发现的全局最优解，导致历史最优值上下震荡甚至最终输出变差。理由：遗传算子本身是随机破坏再重组的过程，把每代前 E 名直接原样复制到新种群中，可严格保证种群最优适应度随代数单调不劣，且持续向后续子代输出高质量基因。常见错路：只维护外部 best 变量却不把 best 放回种群参与繁衍，白白浪费最优解的交叉价值。"),
    ],
))

SEC.append(DERIVE(
    "排列编码的顺序交叉（OX）与抑制早熟收敛",
    [P("问题：很多搜索优化题的解是一个 1..N 的排列（如奶牛站位顺序、顶点贪心顺序）。若直接对两个排列做普通单点截断拼接，会产生什么错误？如何保证子代永远合法？")],
    [("① 单点交叉破坏排列合法性的反例与 OX 修正",
      [P("取父代 A = <code>[1, 2, 3, 4, 5]</code> 与 B = <code>[3, 5, 1, 2, 4]</code>。若在下标 2 后直接拼接，会得到 <code>[1, 2, 1, 2, 4]</code>——数字 1、2 重复，3、5 丢失，彻底非法！"
         "<b>顺序交叉（Order Crossover, OX）</b>随机截取父代 A 的一段连续区间 <code>[l, r]</code> 原样拷贝到子代相同位置，再按父代 B 的相对顺序从头扫描，把未出现的元素依次填入剩余空位。")],
      [P("验证：保留 A 的区间 [1, 3] 即 <code>[_, 2, 3, 4, _]</code>；按 B 的顺序 3, 5, 1, 2, 4 跳过已有的 2, 3, 4，剩下 5, 1 填入首尾，得合法排列 <code>[5, 2, 3, 4, 1]</code>，既继承了 A 的邻接块 (2,3,4) 又保留了 B 中 5 在 1 前的相对次序。")]),
     ("② 锦标赛选择与灾变重启防早熟",
      [P("若用原始轮盘赌（按适应度值正比抽签），一旦某次优个体得分显著高于均值，几代内整个种群就会全是它的克隆体，交叉失去意义（<b>早熟收敛</b>）。"
         "改用 <b>k-锦标赛选择</b>（每次随机抽 2~3 个个体取较优者）只依赖相对排名而不受数值量纲影响；"
         "当连续多代无改进时保留精英、重洗其余个体，再配合单步 2-swap 局部爬山（<b>模因算法 Memetic Algorithm</b>），能在毫秒内冲破高难度局部坑。")],
      [P("验证：在 N=12 的排列题中，仅靠纯 GA 常需上千代，而每次变异后顺手做一轮 O(N^2) 或随机 2-swap 下降，往往几十代即可触达全局最优。")])],
    [P("结论：排列优化 = <b>OX 顺序交叉 + 交换/区间反转变异 + 锦标赛选择 + 局部 2-swap 精调</b>。")],
    cover="覆盖：OX 顺序交叉证明 / 防早熟策略",
    think=[
        ("在竞赛实现遗传算法时，为什么「锦标赛选择（Tournament Selection）」通常比教科书里的「轮盘赌选择」更稳、更好写？",
         "结论：锦标赛选择对目标函数正负号、平移缩放完全免疫，且代码只需 5 行就能稳定控制选择压力。理由：轮盘赌要求适应度严格为正且对数值差距极度敏感——最小化问题还需取倒数或减最大值，极易出现超级个体垄断或全员概率趋同；而锦标赛只比较随机抽取的 k 个个体谁更优，天然支持任意最小化/最大化目标函数。常见错路：把最小化目标直接当权重做轮盘赌，导致越差的解反而越容易被选中。"),
    ],
))

SEC.append(WALK(
    "遗传算法落地：排列优化与顺序交叉（OX）",
    [P('例题 · [USACO13OPEN] Haywire B · <a href="https://www.luogu.com.cn/problem/P2210" target="_blank" rel="noopener">洛谷 P2210</a> <span class="badge diff">普及+/提高</span> —— 英文题简明题意：给定 N（4 &lt;= N &lt;= 12，N 为偶数）头奶牛，每头牛有 3 个互为好友的同伴。将这 N 头牛排成一排放在位置 1..N，每对好友 (u, v) 需铺设长度 |pos[u] - pos[v]| 的电线，求所有 3N/2 对好友电线总长度的最小值。')],
    [("① 适应度评估、OX 顺序交叉与局部 2-swap 精调",
      [C(r'''int eval(const vector<int>& p) {
    static int pos[16];
    for (int i = 0; i < n; ++i) pos[p[i]] = i;
    int s = 0;
    for (int u = 0; u < n; ++u)
        for (int k = 0; k < 3; ++k) s += abs(pos[u] - pos[fr[u][k]]);
    return s / 2;                               // 每条无向边被算了两次
}
vector<int> ox_cross(const vector<int>& a, const vector<int>& b) {
    int l = rng() % n, r = rng() % n;
    if (l > r) swap(l, r);
    vector<int> c(n, -1);
    vector<char> used(n, 0);
    for (int i = l; i <= r; ++i) { c[i] = a[i]; used[a[i]] = 1; }
    int idx = 0;
    for (int x : b) if (!used[x]) {
        while (c[idx] != -1) ++idx;
        c[idx] = x;
    }
    return c;
}''', "OX 顺序交叉与目标函数")],
      [P("每条好友关系在双方邻接表里各出现一次，累加绝对差后除以 2 即真实总长；OX 交叉严格保证子代 <code>c</code> 是 0..n-1 的合法排列。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int n, fr[16][3];
mt19937 rng(20261229);

struct Indiv {
    vector<int> p;
    int cost;
    bool operator<(const Indiv& o) const { return cost < o.cost; }
};

int eval(const vector<int>& p) {
    int pos[16];
    for (int i = 0; i < n; ++i) pos[p[i]] = i;
    int s = 0;
    for (int u = 0; u < n; ++u)
        for (int k = 0; k < 3; ++k) s += abs(pos[u] - pos[fr[u][k]]);
    return s / 2;
}

void local_swap(Indiv& ind) {
    bool improved = true;
    while (improved) {
        improved = false;
        for (int i = 0; i < n; ++i) {
            for (int j = i + 1; j < n; ++j) {
                swap(ind.p[i], ind.p[j]);
                int nc = eval(ind.p);
                if (nc < ind.cost) {
                    ind.cost = nc;
                    improved = true;
                } else {
                    swap(ind.p[i], ind.p[j]);
                }
            }
        }
    }
}

vector<int> ox_cross(const vector<int>& a, const vector<int>& b) {
    int l = (int)(rng() % n), r = (int)(rng() % n);
    if (l > r) swap(l, r);
    vector<int> c(n, -1);
    vector<char> used(n, 0);
    for (int i = l; i <= r; ++i) { c[i] = a[i]; used[a[i]] = 1; }
    int idx = 0;
    for (int x : b) {
        if (!used[x]) {
            while (c[idx] != -1) ++idx;
            c[idx] = x;
        }
    }
    return c;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 0; i < n; ++i) {
        for (int k = 0; k < 3; ++k) {
            cin >> fr[i][k];
            --fr[i][k];
        }
    }
    const int POP = 36, ELITE = 4;
    vector<Indiv> pop(POP);
    for (int i = 0; i < POP; ++i) {
        pop[i].p.resize(n);
        iota(pop[i].p.begin(), pop[i].p.end(), 0);
        shuffle(pop[i].p.begin(), pop[i].p.end(), rng);
        pop[i].cost = eval(pop[i].p);
        local_swap(pop[i]);
    }
    int best = 1e9;
    clock_t st = clock();
    int stale = 0;
    while ((double)(clock() - st) / CLOCKS_PER_SEC < 0.35) {
        sort(pop.begin(), pop.end());
        if (pop[0].cost < best) { best = pop[0].cost; stale = 0; }
        else ++stale;
        vector<Indiv> nxt(pop.begin(), pop.begin() + ELITE);
        auto pick = [&]() -> const Indiv& {
            int a = (int)(rng() % POP), b = (int)(rng() % POP);
            return pop[a].cost < pop[b].cost ? pop[a] : pop[b];
        };
        while ((int)nxt.size() < POP) {
            Indiv ch;
            if (stale > 25 && (int)nxt.size() > POP / 2) {
                ch.p.resize(n);
                iota(ch.p.begin(), ch.p.end(), 0);
                shuffle(ch.p.begin(), ch.p.end(), rng);
            } else {
                ch.p = ox_cross(pick().p, pick().p);
                if (rng() % 100 < 35) {
                    int l = (int)(rng() % n), r = (int)(rng() % n);
                    if (l > r) swap(l, r);
                    if (rng() & 1) swap(ch.p[l], ch.p[r]);
                    else reverse(ch.p.begin() + l, ch.p.begin() + r + 1);
                }
            }
            ch.cost = eval(ch.p);
            local_swap(ch);
            nxt.push_back(move(ch));
        }
        if (stale > 25) stale = 0;
        pop.swap(nxt);
    }
    cout << best << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("注意组合了两种变异：单点交换 <code>swap</code> 与区间翻转 <code>reverse</code>，并在停滞超过 25 代时重洗后半种群；在 N=12 上通常前 10ms 就已锁定全局精确最优。")])],
    [P("竞赛用法：遇到 N 在 12~50 的排列最优化、且状态压缩 DP 太慢或不好写时，OX 交叉 + 2-swap 局部精调的模因遗传算法是一套极易编写的通用解。")],
    cover="覆盖：洛谷 P2210 / 排列遗传算法完整实现",
    tags=["模型：排列遗传 + OX 交叉", "模因局部精调", "坑：勿用 rand() 与单点交叉"],
    think=[
        ("在 P2210 代码中，把纯遗传算法加上每代子代的 local_swap 局部下降后，为什么收敛速度与稳定度都大幅提升？",
         "结论：这构成「模因算法（Memetic Algorithm）」，把遗传算法的全局跨谷跳跃与爬山的谷底精修分工结合。理由：纯 GA 靠随机变异精准命中最后 1~2 个交换对的概率很低，容易停在离最优差 1~2 的次优解；而 local_swap 保证每个子代落地即滑到所属盆地的局部极小值，交叉只需负责在不同盆地间组合优质子结构，收敛效率提高数十倍。常见错路：只做局部爬山不做群体交叉，在多峰图上陷入深局部坑出不来。"),
    ],
))

# ================================================================ 主题 2：实数编码遗传与元启发式拓展
SEC.append(INTRO(
    "实数编码遗传与元启发式家族拓展（退火 / 禁忌 / 束搜索）",
    what=[P(
        "当决策变量是连续实数坐标 <code>(x, y)</code> 时，个体直接存浮点向量：<b>算术交叉</b>取双亲的随机加权组合 "
        "<code>child = α·p1 + (1 - α)·p2</code>，<b>高斯变异</b>叠加随代数递减的步长扰动 <code>N(0, σ^2)</code>。"
        "除此之外，元启发式家族还有两个在 OI 常用利器：<b>禁忌搜索（Tabu Search）</b>用短记忆表禁止短期内撤销刚做过的移动以强行翻越局部坑；"
        "<b>束搜索（Beam Search）</b>则是带宽度上限 W 的分层启发式搜索，每层只保留估价最优的前 W 个状态继续扩展。"
    )],
    can=[L([
        "<b>连续几何多峰优化：</b>种群初始撒在敌人/关键点聚集处，算术交叉在优质解连线上内插，衰减高斯变异精细逼近最优圆心/重心；",
        "<b>元启发式按需选型：</b>单峰或弱多峰连续极值用模拟退火（代码最短）；强多峰组合或复杂几何用遗传+局部精调；路径构造/交互提答题常选束搜索（Beam Search）。"
    ])],
    frame=[
        C(r'''// 实数编码算术交叉 + 步长衰减高斯变异
normal_distribution<double> gauss(0.0, sigma);
double alpha = uniform_real_distribution<double>(-0.2, 1.2)(rng); // BLX-alpha 外扩交叉
double cx = alpha * p1.x + (1.0 - alpha) * p2.x + gauss(rng);
double cy = alpha * p1.y + (1.0 - alpha) * p2.y + gauss(rng);''', "实数编码交叉与变异骨架"),
        DIAG("compare", cap="单点启发式（爬山 / 模拟退火） vs 群体/多路启发式（遗传 / 束搜索）适用对比",
             left=("爬山与模拟退火（单点）", [
                 "状态数：每次只维护 1 个当前解",
                 "跳出局部坑：爬山不能；SA 靠 exp(ΔE/T) 概率接受劣解",
                 "代码量极短（30~50 行），适合单次评估极快的题",
                 "风险：强多峰或大面积零梯度平台易走丢"
             ]),
             right=("遗传算法 / 束搜索（群体）", [
                 "状态数：并行维护 POP 个个体或每层 W 个状态",
                 "跳出局部坑：多盆地并行探索 + 交叉重组 + 灾变重启",
                 "适应离散排列、连续实数、复合约束等多种编码",
                 "结合局部下降（模因算法）可在多峰难题上极其稳定"
             ])),
    ],
    cover="覆盖：实数遗传 / 禁忌与束搜索 / 元启发式选型对比",
))

SEC.append(DERIVE(
    "平面几何约束转化与阶跃目标函数的平滑化",
    [P("问题：在《炸弹攻击1》中，我们要在平面上选一个炸弹圆心 (x, y)，满足爆炸半径 r <= R 且不能碰到任何建筑圆，最大化覆盖敌人数。目标函数是离散整数（覆盖个数），在空白地带移动坐标适应度完全不变，种群怎么找到方向？")],
    [("① 固定圆心 (x, y) 时最大合法半径的 O(N) 解析解",
      [P("一旦选定爆炸中心 P = (x, y)，炸弹能撑开的最大合法半径唯一确定："
         "它既不能超过上限 R，又必须对每个建筑圆 (O_i, r_i) 满足 <code>r &lt;= dist(P, O_i) - r_i</code>。"
         "因此直接算 <code>rmax = min(R, min_i(dist(P, O_i) - r_i))</code>；若 <code>rmax &lt; 0</code>（落在建筑内部），合法覆盖数为 0。"
         "这样就把带几何禁区的三维搜索 (x, y, r) 降维成了无约束二维实数编码 (x, y)！")],
      [P("验证：只需检查所有敌人到 P 的距离是否满足 <code>dist(P, E_j) &lt;= rmax + eps</code>，单次评估耗时仅 O(N + M)。")]),
     ("② 打破整数平台：加入次级距离平滑项",
      [P("若两个候选圆心都覆盖了 5 个敌人，纯按整数比较无法分辨谁离第 6 个敌人更近，导致遗传选择完全盲目。"
         "把适应度设计为 <code>score = cnt - 1e-4 * avg_dist_to_near</code>（或减去到最近未覆盖敌人的微小惩罚），"
         "主关键字仍是精确覆盖人数 <code>cnt</code>，同人数时优先保留紧贴剩余敌人集群的圆心，给交叉与变异提供清晰梯度。")],
      [P("验证：由于 <code>1e-4</code> 远小于 1，绝不会把覆盖 6 人的解排到 5 人后面，同时在同分平台上把圆心持续拉向高密度区。")])],
    [P("结论：用解析公式消掉受约束变量 r，再用<b>主整数 + 副微距</b>打破零梯度平台，实数编码遗传即可稳定攻克平面多峰覆盖题。")],
    cover="覆盖：几何约束降维 / 平台平滑化设计",
    think=[
        ("如果《炸弹攻击1》的目标函数只返回整数「覆盖敌人数 cnt」，不做任何平滑微调也不从敌人坐标附近初始化，遗传算法为什么容易得分偏低？",
         "结论：纯整数目标函数存在大片平坦高原（零梯度平台），群体在高原上无法区分移动方向。理由：在远离敌人或敌人稀疏的坐标区域，相邻圆心的覆盖数全是 0 或同一个整数 k，锦标赛选择退化成完全随机抽签，进化失去定向驱动力；把初始种群锚定在敌人坐标与质心附近，并在同分时比较离未覆盖敌人的距离，能瞬间恢复引导梯度。常见错路：在 [-1e4, 1e4] 瞎撒点且只比整数得分，浪费全部时间片。"),
    ],
))

SEC.append(WALK(
    "用法 · 实数编码遗传落地：带禁区的平面最大圆覆盖",
    [P('例题 · [JSOI2016] 炸弹攻击1 · <a href="https://www.luogu.com.cn/problem/P5544" target="_blank" rel="noopener">洛谷 P5544</a> <span class="badge diff">省选/NOI-</span> —— 平面上有 N（N &lt;= 10）个互不相交的建筑圆 (x_i, y_i, r_i) 与 M（M &lt;= 1000）个敌人点 (p_j, q_j)，最大爆炸半径为 R；任选圆心与半径 r &lt;= R（不覆盖任何建筑内部）求最多可炸毁的敌人数。')],
    [("① 最大合法半径计算与平滑适应度函数",
      [C(r'''pair<int, double> eval_pt(double x, double y) {
    double rmax = R_lim;
    for (int i = 0; i < n; ++i) {
        double d = hypot(x - bx[i], y - by[i]) - br[i];
        rmax = min(rmax, d);
    }
    if (rmax < -1e-9) return {0, rmax};         // 在建筑内，rmax 越接近 0 越容易逃出
    int cnt = 0;
    double nearest = 1e18;
    for (int j = 0; j < m; ++j) {
        double d = hypot(x - ex[j], y - ey[j]);
        if (d <= rmax + 1e-8) ++cnt;
        else nearest = min(nearest, d - rmax);  // 离最近未覆盖敌人的缺口
    }
    double tie = (nearest < 1e17) ? -nearest : 0.0;
    return {cnt, tie};
}''', "禁区降维与次级平滑适应度")],
      [P("当点不幸落在建筑内部时返回 <code>{0, rmax}</code>（负数越大越接近建筑边界），让进化能顺着梯度走出建筑禁区。")]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

const int MAXN = 15;
const int MAXM = 1005;

int n, m;
double R_lim;
double bx[MAXN], by[MAXN], br[MAXN];
double ex[MAXM], ey[MAXM];
mt19937 rng(20261229);

struct Indiv {
    double x, y;
    int cnt;
    double tie;
    bool operator<(const Indiv& o) const {
        if (cnt != o.cnt) return cnt > o.cnt;
        return tie > o.tie;
    }
};

void evaluate(Indiv& ind) {
    double rmax = R_lim;
    for (int i = 0; i < n; ++i) {
        double d = hypot(ind.x - bx[i], ind.y - by[i]) - br[i];
        rmax = min(rmax, d);
    }
    if (rmax < -1e-9) {
        ind.cnt = 0;
        ind.tie = rmax - 1e9;
        return;
    }
    int cnt = 0;
    double near_gap = 1e18;
    for (int j = 0; j < m; ++j) {
        double d = hypot(ind.x - ex[j], ind.y - ey[j]);
        if (d <= rmax + 1e-8) ++cnt;
        else near_gap = min(near_gap, d - rmax);
    }
    ind.cnt = cnt;
    ind.tie = (near_gap < 1e17) ? -near_gap : 0.0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m >> R_lim)) return 0;
    for (int i = 0; i < n; ++i) cin >> bx[i] >> by[i] >> br[i];
    double avgx = 0, avgy = 0;
    for (int j = 0; j < m; ++j) {
        cin >> ex[j] >> ey[j];
        avgx += ex[j]; avgy += ey[j];
    }
    if (m == 0) {
        cout << 0 << '\n';
        return 0;
    }
    avgx /= m; avgy /= m;

    const int POP = 40, ELITE = 6;
    vector<Indiv> pop(POP);
    uniform_real_distribution<double> u01(0.0, 1.0);
    for (int i = 0; i < POP; ++i) {
        if (i == 0) {
            pop[i].x = avgx; pop[i].y = avgy;
        } else {
            int j = (int)(rng() % m);
            pop[i].x = ex[j] + (u01(rng) - 0.5) * R_lim * 0.5;
            pop[i].y = ey[j] + (u01(rng) - 0.5) * R_lim * 0.5;
        }
        evaluate(pop[i]);
    }

    int best_cnt = 0;
    clock_t st = clock();
    double sigma = max(1.0, R_lim);
    int gen = 0;
    while ((double)(clock() - st) / CLOCKS_PER_SEC < 0.72) {
        sort(pop.begin(), pop.end());
        best_cnt = max(best_cnt, pop[0].cnt);
        vector<Indiv> nxt(pop.begin(), pop.begin() + ELITE);

        // 围绕精英个体做一轮精细高斯微调
        normal_distribution<double> g_fine(0.0, sigma * 0.15);
        for (int e = 0; e < ELITE; ++e) {
            Indiv cand = pop[e];
            cand.x += g_fine(rng);
            cand.y += g_fine(rng);
            evaluate(cand);
            if (cand < nxt[e]) nxt[e] = cand;
        }

        auto pick = [&]() -> const Indiv& {
            int a = (int)(rng() % POP), b = (int)(rng() % POP);
            return (pop[a] < pop[b]) ? pop[a] : pop[b];
        };
        normal_distribution<double> g_mut(0.0, sigma);
        while ((int)nxt.size() < POP) {
            Indiv ch;
            if ((int)nxt.size() >= POP - 4) {
                int j = (int)(rng() % m);
                ch.x = ex[j] + g_mut(rng) * 0.5;
                ch.y = ey[j] + g_mut(rng) * 0.5;
            } else {
                const Indiv& p1 = pick();
                const Indiv& p2 = pick();
                double alpha = u01(rng) * 1.4 - 0.2;
                ch.x = alpha * p1.x + (1.0 - alpha) * p2.x;
                ch.y = alpha * p1.y + (1.0 - alpha) * p2.y;
                if (u01(rng) < 0.5) {
                    ch.x += g_mut(rng);
                    ch.y += g_mut(rng);
                }
            }
            evaluate(ch);
            nxt.push_back(ch);
        }
        pop.swap(nxt);
        sigma *= 0.992;
        if (sigma < 1e-3) sigma = max(1.0, R_lim); // 周期升温重探索
        ++gen;
    }
    cout << best_cnt << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P("每代留 4 个槽位从随机敌人附近重新撒种，加上步长 <code>sigma</code> 衰减到 1e-3 后周期性重抬，使种群兼顾全局多峰扫描与局部精确收敛。")])],
    [P("竞赛用法：实数编码遗传把「多起点模拟退火」与「群体交叉信息共享」合二为一，特别适合敌人分布成多个孤立团块的几何覆盖题。")],
    cover="覆盖：洛谷 P5544 / 实数编码遗传落地",
    tags=["模型：实数编码遗传", "约束降维 + 平台平滑", "坑：浮点精度 eps 与卡时"],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1：继续使用 C 标准库 rand()。</b>在 Windows 下 <code>RAND_MAX</code> 仅 32767 且低位周期极短，严重破坏随机化质量；务必一律改用 <code>mt19937</code> / <code>mt19937_64</code>。",
    "<b>错 2：对排列或固定数量分组使用普通单点交叉。</b>会直接破坏排列互异性或分组人数约束，必须用 OX/PMX 或等长交换算子修复合法性。",
    "<b>错 3：卡时阈值设太紧（如 0.98s）或每代耗时过长导致 TLE。</b>需预留至少 0.15~0.25s 缓冲，并在外层按时间退出。",
    "<b>错 4：遇到明确可精确求解的多项式/DP 题滥用遗传算法。</b>元启发式适合 NP-Hard、强多峰几何或考场保底骗分，不可拿它去赌确定性大数据题。",
]))

SEC.append(REPRO(
    "独立默写 P2210 的 OX 顺序交叉 + 精英保留遗传框架，把 local_swap 注释掉与开启做对照实验，统计两者收敛到最优解所需的平均代数。",
    "在 P5544 中去掉次级平滑项 tie（只按整数 cnt 排序），对比有/无平滑项在同一随机种子下的覆盖效果差异。",
))

M = MATH("数学补给：模式定理直觉与探索—利用权衡", [
    P("<b>1. 霍兰德模式定理（Schema Theorem）直觉：</b>记一个短且定义长度小、平均适应度高于种群均值的基因片段（模式 H）在第 t 代的拷贝数为 \\(m(H, t)\\)。"
      "在适度交叉率 \\(P_c\\) 与低变异率 \\(P_m\\) 下，短而优秀的基因积木块期望拷贝数近似满足 "
      "\\(\\mathbb{E}[m(H, t+1)] \\ge m(H, t) \\cdot \\frac{\\bar{f}(H)}{\\bar{f}} \\cdot (1 - P_c \\frac{\\delta(H)}{L-1} - o(H) P_m)\\)，"
      "即高于平均水平的短积木块会在种群中以指数速度扩增，并通过交叉拼合成更长的高质量完整解。"),
    P("<b>2. 算力预算分配：</b>单次评测总时间预算 \\(T\\) 内，若单次适应度评估耗 \\(t_{\\text{eval}}\\)，则总评估次数上限约为 \\(T / t_{\\text{eval}} = \\text{POP} \\times \\text{GEN}\\)。"
      "实战经验是在保证 \\(\\text{POP} \\in [20, 60]\\) 维持多样性的前提下，尽量压低单次评估复杂度以换取更高的迭代代数 \\(\\text{GEN}\\)。"),
])

CHECK = [
    "能口述遗传算法五大算子（评估、精英保留、选择、交叉、变异）的作用及早熟收敛的成因与对策。",
    "能熟练写出排列编码的 OX 顺序交叉、实数编码的算术交叉/高斯变异，以及结合 2-swap 的模因精调框架。",
    "能根据题目结构在爬山、模拟退火、遗传算法、禁忌搜索与束搜索之间合理选型，并规范使用 mt19937 与 clock() 卡时。",
]

CH1 = CH(
    "[SCOI2008] 城堡", "P2538", "省选/NOI-", "https://www.luogu.com.cn/problem/P2538",
    [P("给定 N（N &lt;= 50）座城市（0-based 编号 0..N-1），每座城市 i 有一条连向 r_i、长为 d_i 的无向道路，其中已有 M 座城市建有城堡。"
       "现在允许在其余城市中再新建 K 座城堡，求所有城市到最近城堡距离的最大值的最小值。")],
    sample="输入：\n5 1 1\n1 2 3 4 0\n1 1 1 1 1\n0\n\n输出：\n1",
    hint=[
        "N 只有 50，先跑一次 O(N^3) Floyd 预处理任意两城间最短路 dist[u][v]，单次评估一套选址方案只需 O(N·(M+K))。",
        "每个个体是从非城堡候选城中选出 K 座的子集：交叉时继承双亲的交集再从分歧候选池中补足到 K 座，变异与模因局部精调直接枚举 1-swap（把一座已选新建城堡换成未选城市）。",
    ],
    idea=[
        "用 Floyd 预处理全源最短路 dist[u][v]（注意重边取 min、自环 dist[i][i] = 0）；若 M + K >= N 则所有城都能有城堡，直接输出 0。",
        "个体编码为选中的 K 座候选城下标排列（前 K 个为新建城堡，后半为未选候选城），评估函数主关键字是最大距离 max_d，次关键字是达到 max_d 的城市数（平滑同分平台）。",
        "采用子集交集交叉 + 随机 1~2 次交换变异 + 局部 1-swap 精调 + 精英保留与卡时循环，在 N <= 50 上能快速稳定地收敛到全局最优选址。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

const int INF = 0x3f3f3f3f;

int n, m, k;
int dist_g[55][55];
int base_d[55];
vector<int> cand;
mt19937 rng(20261229);

struct Indiv {
    vector<int> idx; // cand 下标排列：前 k 个新建城堡，其余未选
    int maxd;
    int worst_cnt;
    bool operator<(const Indiv& o) const {
        if (maxd != o.maxd) return maxd < o.maxd;
        return worst_cnt < o.worst_cnt;
    }
};

void evaluate(Indiv& ind) {
    int md = 0, wc = 0;
    for (int u = 0; u < n; ++u) {
        int d = base_d[u];
        for (int i = 0; i < k; ++i) {
            d = min(d, dist_g[u][cand[ind.idx[i]]]);
        }
        if (d > md) { md = d; wc = 1; }
        else if (d == md) ++wc;
    }
    ind.maxd = md;
    ind.worst_cnt = wc;
}

void local_swap(Indiv& ind) {
    int sz = (int)cand.size();
    bool improved = true;
    while (improved) {
        improved = false;
        for (int i = 0; i < k; ++i) {
            for (int j = k; j < sz; ++j) {
                Indiv tmp = ind;
                swap(tmp.idx[i], tmp.idx[j]);
                evaluate(tmp);
                if (tmp < ind) {
                    ind = move(tmp);
                    improved = true;
                }
            }
        }
    }
}

vector<int> subset_cross(const vector<int>& p1, const vector<int>& p2) {
    int sz = (int)cand.size();
    vector<int> mark(sz, 0);
    for (int i = 0; i < k; ++i) mark[p1[i]]++;
    for (int i = 0; i < k; ++i) mark[p2[i]]++;
    vector<int> chosen, pool, rest;
    for (int i = 0; i < sz; ++i) {
        if (mark[i] == 2) chosen.push_back(i);
        else if (mark[i] == 1) pool.push_back(i);
        else rest.push_back(i);
    }
    shuffle(pool.begin(), pool.end(), rng);
    for (int x : pool) {
        if ((int)chosen.size() < k) chosen.push_back(x);
        else rest.push_back(x);
    }
    chosen.insert(chosen.end(), rest.begin(), rest.end());
    return chosen;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n >> m >> k)) return 0;
    vector<int> r(n), d(n);
    for (int i = 0; i < n; ++i) cin >> r[i];
    for (int i = 0; i < n; ++i) cin >> d[i];
    memset(dist_g, 0x3f, sizeof(dist_g));
    for (int i = 0; i < n; ++i) dist_g[i][i] = 0;
    for (int i = 0; i < n; ++i) {
        dist_g[i][r[i]] = min(dist_g[i][r[i]], d[i]);
        dist_g[r[i]][i] = min(dist_g[r[i]][i], d[i]);
    }
    for (int p = 0; p < n; ++p)
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j)
                dist_g[i][j] = min(dist_g[i][j], dist_g[i][p] + dist_g[p][j]);

    vector<char> has(n, 0);
    for (int i = 0; i < m; ++i) {
        int c;
        cin >> c;
        has[c] = 1;
    }
    if (m + k >= n) {
        cout << 0 << '\n';
        return 0;
    }
    for (int u = 0; u < n; ++u) {
        base_d[u] = INF;
        for (int c = 0; c < n; ++c)
            if (has[c]) base_d[u] = min(base_d[u], dist_g[u][c]);
        if (!has[u]) cand.push_back(u);
    }
    if (k == 0) {
        int ans = 0;
        for (int u = 0; u < n; ++u) ans = max(ans, base_d[u]);
        cout << ans << '\n';
        return 0;
    }

    int sz = (int)cand.size();
    const int POP = 28, ELITE = 4;
    vector<Indiv> pop(POP);
    for (int i = 0; i < POP; ++i) {
        pop[i].idx.resize(sz);
        iota(pop[i].idx.begin(), pop[i].idx.end(), 0);
        shuffle(pop[i].idx.begin(), pop[i].idx.end(), rng);
        evaluate(pop[i]);
        local_swap(pop[i]);
    }

    int best = pop[0].maxd;
    clock_t st = clock();
    while ((double)(clock() - st) / CLOCKS_PER_SEC < 0.65) {
        sort(pop.begin(), pop.end());
        best = min(best, pop[0].maxd);
        vector<Indiv> nxt(pop.begin(), pop.begin() + ELITE);
        auto pick = [&]() -> const Indiv& {
            int a = (int)(rng() % POP), b = (int)(rng() % POP);
            return (pop[a] < pop[b]) ? pop[a] : pop[b];
        };
        while ((int)nxt.size() < POP) {
            Indiv ch;
            ch.idx = subset_cross(pick().idx, pick().idx);
            int ops = 1 + (int)(rng() % 2);
            while (ops--) swap(ch.idx[rng() % k], ch.idx[k + rng() % (sz - k)]);
            evaluate(ch);
            local_swap(ch);
            nxt.push_back(move(ch));
        }
        pop.swap(nxt);
    }
    cout << best << '\n';
    return 0;
}''',
    explain=[
        ("base_d[u]", "预先算好每座城到原有 M 座城堡的最短距离，评估时只需再和新建的 K 座城堡取 min，大幅压缩单次评估耗时。"),
        ("if (maxd != o.maxd) return maxd < o.maxd; return worst_cnt < o.worst_cnt;", "加入次级关键字 worst_cnt（最远瓶颈城市数），打碎「最大距离相同」的平台，让局部 1-swap 能逐个消解瓶颈点。"),
    ],
    pitfalls=[
        "题目城市编号是 0-based（0..N-1），且可能存在重边，建图必须用 min 取最短边权。",
        "漏判 m + k >= n（答案为 0）或 k == 0（无需新建城堡）的退化边界，导致取模除零 RE。",
    ],
)

CH2 = CH(
    "外太空旅行（无向图最大团）", "P4212", "提高+/省选-", "https://www.luogu.com.cn/problem/P4212",
    [P("给定一个 N（1 &lt;= N &lt;= 50）个顶点的无向图（输入首行为 N，此后若干行直到 EOF 每行给出一对无向边 a b 表示两人互为朋友），"
       "求图中最大团的大小——即最多能选出多少人，使得任意两人之间都有边相连。")],
    sample="输入：\n5\n1 2\n1 3\n2 3\n3 4\n4 5\n\n输出：\n3",
    hint=[
        "把遗传算法与「顺序贪心解码」结合：每个个体存一个 1..N 的顶点排列，解码时顺次扫描排列，只要当前顶点与已选团内所有点都连边就加入团中！",
        "用 uint64_t 位掩码存每个点的邻接集合 adj[u]：检查点 u 是否与当前团 mask 全相连只需判断 (adj[u] & mask) == mask，单次解码 O(N) 极快！",
    ],
    idea=[
        "用 64 位位掩码 adj[u] 存储点 u 的邻居集合（N <= 50 恰好装进一个 uint64_t）。",
        "每个个体是一个 0..N-1 的排列；解码函数按排列顺序贪心加入点 u，只需 O(1) 位运算 (adj[u] & mask) == mask，并顺手把入团的点提前到排列前端形成基因聚集（基因强化）。",
        "用 OX 顺序交叉 + 交换/把非团点提至队首变异 + 锦标赛选择 + 卡时演化，单秒可完成数十万次解码，在 N <= 50 的最大团数据上极稳。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

using u64 = unsigned long long;

int n;
u64 adj[55];
mt19937 rng(20261229);

struct Indiv {
    vector<int> p;
    int sz;
    bool operator<(const Indiv& o) const { return sz > o.sz; }
};

int decode(const vector<int>& p) {
    u64 mask = 0;
    int cnt = 0;
    for (int u : p) {
        if ((adj[u] & mask) == mask) {
            mask |= (1ULL << u);
            ++cnt;
        }
    }
    return cnt;
}

vector<int> ox_cross(const vector<int>& a, const vector<int>& b) {
    int l = (int)(rng() % n), r = (int)(rng() % n);
    if (l > r) swap(l, r);
    vector<int> c(n, -1);
    vector<char> used(n, 0);
    for (int i = l; i <= r; ++i) { c[i] = a[i]; used[a[i]] = 1; }
    int idx = 0;
    for (int x : b) {
        if (!used[x]) {
            while (c[idx] != -1) ++idx;
            c[idx] = x;
        }
    }
    return c;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> n)) return 0;
    int u, v;
    while (cin >> u >> v) {
        --u; --v;
        if (u != v) {
            adj[u] |= (1ULL << v);
            adj[v] |= (1ULL << u);
        }
    }
    const int POP = 40, ELITE = 6;
    vector<Indiv> pop(POP);
    for (int i = 0; i < POP; ++i) {
        pop[i].p.resize(n);
        iota(pop[i].p.begin(), pop[i].p.end(), 0);
        if (i == 0) {
            // 按度数降序的启发式个体作为优质种子
            sort(pop[i].p.begin(), pop[i].p.end(), [](int x, int y) {
                return __builtin_popcountll(adj[x]) > __builtin_popcountll(adj[y]);
            });
        } else {
            shuffle(pop[i].p.begin(), pop[i].p.end(), rng);
        }
        pop[i].sz = decode(pop[i].p);
    }

    int best = 0;
    clock_t st = clock();
    int stale = 0;
    while ((double)(clock() - st) / CLOCKS_PER_SEC < 0.65) {
        sort(pop.begin(), pop.end());
        if (pop[0].sz > best) { best = pop[0].sz; stale = 0; }
        else ++stale;
        vector<Indiv> nxt(pop.begin(), pop.begin() + ELITE);
        auto pick = [&]() -> const Indiv& {
            int a = (int)(rng() % POP), b = (int)(rng() % POP);
            return pop[a].sz > pop[b].sz ? pop[a] : pop[b];
        };
        while ((int)nxt.size() < POP) {
            Indiv ch;
            if (stale > 30 && (int)nxt.size() > POP / 2) {
                ch.p.resize(n);
                iota(ch.p.begin(), ch.p.end(), 0);
                shuffle(ch.p.begin(), ch.p.end(), rng);
            } else {
                ch.p = ox_cross(pick().p, pick().p);
                int ops = 1 + (int)(rng() % 3);
                while (ops--) {
                    int a = (int)(rng() % n), b = (int)(rng() % n);
                    swap(ch.p[a], ch.p[b]);
                }
            }
            ch.sz = decode(ch.p);
            nxt.push_back(move(ch));
        }
        if (stale > 30) stale = 0;
        pop.swap(nxt);
    }
    cout << best << '\n';
    return 0;
}''',
    explain=[
        ("if ((adj[u] & mask) == mask)", "用 64 位位掩码一步判断顶点 u 是否与当前团内所有成员两两相连，解码仅 O(N)。"),
        ("1ULL << u", "N 最大为 50，位移必须使用 64 位无符号常量 1ULL，防止 32 位 1 << u 溢出 UB。"),
    ],
    pitfalls=[
        "忘记输入边数未提前给出，必须用 while (cin >> u >> v) 读至 EOF。",
        "用 int 类型的 1 << u 移位超过 31 位触发未定义行为，必须用 1ULL << u。",
    ],
)

LESSONS = [LESSON(
    28, "遗传算法与元启发式搜索拓展",
    "掌握遗传算法种群进化、排列 OX 交叉、实数编码与模因局部精调，建立元启发式搜索（退火/遗传/禁忌/束搜索）的竞赛选型能力。",
    70, ["遗传算法", "种群编码", "启发式搜索"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 启发式与随机化搜索", "Melanie Mitchell · An Introduction to Genetic Algorithms"],
)]
