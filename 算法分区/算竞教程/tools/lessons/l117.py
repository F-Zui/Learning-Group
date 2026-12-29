# -*- coding: utf-8 -*-
"""第 117 节 · 随机化算法：爬山算法与模拟退火"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *  # noqa

SEC = []

# ================================================================ 0. 本节概述
SEC.append(P(
    "面对高维连续极值、多峰非线性优化或小规模 NP-hard 组合最优化问题，确定性算法往往写起来极其繁琐或直接超时。"
    "本节按递进顺序讲清<b>爬山算法</b>与<b>模拟退火（Simulated Annealing, SA）</b>：前者靠局部贪心快速收敛到单峰极值，后者引入温度参数与 Metropolis 概率接受准则跳出局部最优，并用多轮卡时重启把成功概率推向工程稳定。"
))
SEC.append(Q(
    "爬山算法只向更优方向移动，适合单峰凸函数；模拟退火在高温允许大步接受劣解以逃离局部坑，低温退化为精细爬山，靠「温度衰减 + 多轮重启」在非凸空间里逼近全局最优。"
))

# ================================================================ 主题 1：爬山算法
SEC.append(INTRO(
    "爬山算法（Hill Climbing）：单峰优化的局部贪心迭代",
    what=[P(
        "<b>爬山算法</b>是一种局部搜索算法：从初始解 <code>x</code> 出发，维护一个逐步缩小的步长 <code>step</code>；"
        "每轮沿若干邻域方向（或加权梯度方向）试探新解 <code>nx</code>，若目标函数值更优就立刻接受并更新当前解，随后按衰减系数 <code>step *= alpha</code> 缩小搜索半径，直到步长低于精度阈值 <code>eps</code>。"
    )],
    can=[L([
        "<b>单峰/凸函数求极值</b>：在高维连续空间中免去手推解析式或高阶求导，迭代次数通常为 <code>O(log(R / eps))</code> 轮，单轮计算一次估价函数 <code>O(eval)</code>；",
        "<b>离散局部微调</b>：在已有较优解附近做交换、反转等微扰，快速消去明显不优的局部配置；",
        "<b>明确边界</b>：由于严格拒绝任何劣解，一旦目标函数存在多个局部极值（非凸/多峰），爬山算法会永久停留在初始点所在的局部峰顶，无法跨过低谷到达全局最优。"
    ])],
    frame=[
        C(r'''// 爬山算法最小骨架（最小化估价函数 f）
double step = T0;                   // 初始步长，通常覆盖值域跨度
while (step > 1e-7) {               // 达到目标精度停止
    State nx = perturb(cur, step);  // 沿邻域或误差加权方向生成候选解
    if (eval(nx) < eval(cur)) {     // 只接受严格更优的解
        cur = nx;
    }
    step *= 0.999;                  // 逐步缩小步长，从粗搜过渡到精修
}''', "爬山算法基本框架"),
        T(["核心参数", "含义与典型取值"], [
            ["初始解 <code>cur</code>", "优先选重心、均值或贪心解，避免从极偏远处起步"],
            ["初始步长 <code>step</code>", "取坐标值域同量级（或相对比例 0.5），保证初期能跨过全域"],
            ["衰减系数 <code>alpha</code>", "常见 <code>0.99 ~ 0.9995</code>；越接近 1 精度越高、耗时越长"],
            ["终止阈值 <code>eps</code>", "比题目要求小数位数再多 2~3 位（如保留 3 位取 <code>1e-7</code>）"],
        ]),
        DIAG("compare", cap="爬山算法与模拟退火的核心机制对比",
             left=("爬山算法（Hill Climbing）", [
                 "只接受更优解（ΔE < 0）",
                 "无温度与概率接受机制",
                 "单峰/严格凸函数收敛极快、精度高",
                 "多峰函数必然卡死在局部最优",
             ]),
             right=("模拟退火（Simulated Annealing）", [
                 "更优解必接受，劣解按 exp(-ΔE/T) 概率接受",
                 "高温大步跳出局部坑，低温退化为爬山",
                 "适合多峰连续优化与 NP-hard 组合优化",
                 "需配合多次重启与 clock() 卡时保稳",
             ]))
    ],
    cover="覆盖：爬山定义 / 适用边界 / 骨架与对比",
    think=[
        ("爬山算法把衰减系数从 0.999 改成 0.9 会怎样，是否一定只是变快？",
         "结论：不只变快，往往会直接导致答案精度不足而 WA。理由：每轮步长按指数衰减，衰减系数 0.9 时从 10000 降到 1e-7 仅约 240 步，高维空间中还没来得及沿各坐标轴充分微调就提前停机。常见错路：只看样例小坐标能过，忽略大坐标范围下步长收缩过快的问题。"),
    ],
))

SEC.append(DERIVE(
    "爬山算法的收敛直觉与高维球心的误差加权方向",
    [P(
        "问题：在 <code>n</code> 维空间里给出球面上的 <code>n + 1</code> 个点，求球心坐标。"
        "如果每次在 <code>n</code> 维随机盲猜方向，维度稍高（如 <code>n = 10</code>）随机撞中下降方向的概率极低；能否直接构造一个指向球心的确定性拉动方向？"
    )],
    [("① 把「等距条件」转化为凸目标与加权拉动",
      [P(
          "设当前猜测球心为 <code>O</code>，它到第 <code>i</code> 个点的欧氏距离为 <code>d<sub>i</sub> = ‖P<sub>i</sub> - O‖</code>，平均距离为 <code>avg = (∑ d<sub>i</sub>) / (n + 1)</code>。"
          "若 <code>d<sub>i</sub> &gt; avg</code>，说明 <code>O</code> 离点 <code>P<sub>i</sub></code> 太远，应把 <code>O</code> 朝 <code>P<sub>i</sub></code> 方向拉近；若 <code>d<sub>i</sub> &lt; avg</code>，则应推远。"
      )],
      [P(
          "验证：二维取三点 <code>(0,0)、(-1,1)、(1,0)</code>，初始取均值 <code>O = (0, 0.333)</code>。"
          "三点到 <code>O</code> 距离分别为 <code>0.333、1.202、1.054</code>，均值 <code>0.863</code>。"
          "点 1 距离小于均值被推远（向下拉），点 2、3 距离大于均值被拉近，合力直接把 <code>O</code> 推向真实球心 <code>(0.5, 1.5)</code>。"
      )]),
     ("② 尺度不变的步长更新与单峰收敛",
      [P(
          "将第 <code>i</code> 个点的单位方向 <code>(P<sub>i</sub> - O) / d<sub>i</sub></code> 乘上距离偏差 <code>(d<sub>i</sub> - avg)</code> 再求平均，得到修正向量 "
          "<code>ΔO = [∑ (d<sub>i</sub> - avg) · (P<sub>i</sub> - O) / d<sub>i</sub>] / (n + 1)</code>。"
          "这恰好对应目标函数 <code>F(O) = ½ ∑ (d<sub>i</sub> - avg)²</code> 的负梯度方向，且坐标整体放大 <code>K</code> 倍时 <code>ΔO</code> 同步放大 <code>K</code> 倍，具有尺度不变性。"
      )],
      [P(
          "验证：对球心唯一确定的非退化点集，<code>F(O) = 0</code> 仅在真实球心处取得且沿负梯度严格下降；令学习率 <code>step</code> 从 <code>0.8</code> 按 <code>0.9995</code> 衰减至 <code>1e-7</code>，约 3 万轮即可把误差压到 <code>1e-6</code> 以内。"
      )])],
    [P(
        "结论：当问题目标单峰且能直接算出误差加权方向时，用确定性爬山（梯度拉动 + 指数衰减步长）只需 <code>O(n² · iter)</code>，代码比高斯消元短一半且免去主元精度处理。"
    )],
    cover="覆盖：球心误差加权推导 / 尺度不变性",
    think=[
        ("如果把爬山算法的拉动方向改成完全随机方向，在 n = 10 维求球心时为什么很容易失准？",
         "结论：高维随机扰动几乎无法命中狭长下降谷底，极易提前停机导致精度不够。理由：在 10 维空间里，随机向量与负梯度方向夹角接近 90 度的概率占主导，绝大多数随机试探都会被拒绝，步长尚未把误差压到 1e-3 就耗尽迭代次数。常见错路：以为加大初始步长就能弥补维度灾难，实则应改用误差加权方向或解析方程。"),
    ],
))

SEC.append(WALK(
    "爬山算法落地：高维球心迭代逼近",
    [P(
        '例题 · [JSOI2008] 球形空间产生器 · '
        '<a href="https://www.luogu.com.cn/problem/P4035" target="_blank" rel="noopener">洛谷 P4035</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '给定 <code>n</code> 维空间（<code>n ≤ 10</code>）中位于同一球面上的 <code>n + 1</code> 个点坐标（绝对值不超过 20000），求唯一球心的 <code>n</code> 维坐标（保留 3 位小数）。'
    )],
    [("① 误差加权方向与单轮更新",
      [C(r'''double d[15], delta[15];
double avg = 0;
for (int i = 0; i <= n; ++i) {
    double s = 0;
    for (int j = 0; j < n; ++j) s += (p[i][j] - ans[j]) * (p[i][j] - ans[j]);
    d[i] = sqrt(s);
    avg += d[i];
}
avg /= (n + 1);
for (int j = 0; j < n; ++j) delta[j] = 0;
for (int i = 0; i <= n; ++i) {
    if (d[i] < 1e-12) continue;
    for (int j = 0; j < n; ++j)
        delta[j] += (d[i] - avg) * (p[i][j] - ans[j]) / d[i];
}
for (int j = 0; j < n; ++j) ans[j] += delta[j] / (n + 1) * step;''', "核心拉动步骤")],
      [P(
          "先算出所有点到当前解的距离与均值，再用 <code>(d[i] - avg) / d[i]</code> 加权累加修正向量；加入 <code>d[i] &lt; 1e-12</code> 防止重合除零，除以 <code>n + 1</code> 保证无论 <code>n</code> 多大、坐标量级多大，步长系数 <code>step</code> 都能稳定收敛。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int n;
double p[15][15], ans[15], d[15], delta[15];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 0; i <= n; ++i)
        for (int j = 0; j < n; ++j) {
            cin >> p[i][j];
            ans[j] += p[i][j];
        }
    for (int j = 0; j < n; ++j) ans[j] /= (n + 1);

    for (double step = 0.8; step > 1e-7; step *= 0.9996) {
        double avg = 0;
        for (int i = 0; i <= n; ++i) {
            double s = 0;
            for (int j = 0; j < n; ++j)
                s += (p[i][j] - ans[j]) * (p[i][j] - ans[j]);
            d[i] = sqrt(s);
            avg += d[i];
        }
        avg /= (n + 1);
        for (int j = 0; j < n; ++j) delta[j] = 0;
        for (int i = 0; i <= n; ++i) {
            if (d[i] < 1e-12) continue;
            for (int j = 0; j < n; ++j)
                delta[j] += (d[i] - avg) * (p[i][j] - ans[j]) / d[i];
        }
        for (int j = 0; j < n; ++j) ans[j] += delta[j] / (n + 1) * step;
    }

    cout << fixed << setprecision(3);
    for (int j = 0; j < n; ++j)
        cout << ans[j] << (j + 1 == n ? '\n' : ' ');
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "时间复杂度 <code>O(n² · log<sub>1/α</sub>(step<sub>0</sub> / eps))</code>，当 <code>n = 10</code>、约 4 万轮迭代时仅需十余毫秒，空间 <code>O(n²)</code>；样例 <code>(0,0), (-1,1), (1,0)</code> 输出 <code>0.500 1.500</code>。"
      )])],
    [P(
        "竞赛用法：看到「高维几何连续极值 / 等距中心 / 已知单峰凸函数且精度要求 1e-3~1e-5」时，优先考虑误差加权爬山；最易踩两个坑：一是未除 <code>d[i]</code> 或 <code>avg</code> 导致大坐标下步长爆炸（NaN），二是迭代衰减过快导致最后一位小数抖动。"
    )],
    cover="覆盖：洛谷 P4035 / 高维爬山落地",
    tags=["模型：高维单峰爬山", "O(n²·iter)", "坑：尺度与除零"],
))

# ================================================================ 主题 2：模拟退火
SEC.append(INTRO(
    "模拟退火（Simulated Annealing）：带温度与概率跳坑的全局启发式搜索",
    what=[P(
        "<b>模拟退火</b>源自金属退火物理过程的数学抽象：在局部搜索中维护当前温度 <code>T</code>、当前解 <code>cur</code>（能量 <code>E</code>）与全局最优解 <code>best</code>。"
        "每次在邻域内随机扰动生成新解 <code>nxt</code>（能量变化 <code>ΔE = E(nxt) - E(cur)</code>，以最小化为例）："
        "若 <code>ΔE &lt; 0</code> 则必然接受并更新全局最优；若 <code>ΔE ≥ 0</code>，仍以 <b>Metropolis 概率</b> <code>P = exp(-ΔE / T)</code> 接受该劣解，随后降温 <code>T *= alpha</code>。"
    )],
    can=[L([
        "<b>非凸多峰连续优化</b>：如费马点、带权平衡点、最小覆盖/选址问题，在 <code>O(R · iter · eval)</code> 内稳定逼近高精度解；",
        "<b>小规模 NP-hard 组合优化与考场拿分</b>：如分组划分、TSP、排列调度等，通过随机交换两个元素构造邻域，配合内层贪心估价常可拿到满分或极高部分分；",
        "<b>工程稳定性保障</b>：单次退火存在随机失败概率，竞赛标准写法是<b>独立跟踪全局最优 <code>best</code> + <code>clock()</code> 卡时多轮重启</b>。"
    ])],
    frame=[
        C(r'''mt19937_64 rng(20260701); // 固定种子方便调试与复现
uniform_real_distribution<double> u01(0.0, 1.0);

void sa_one_round() {
    State cur = best;                 // 可从当前最优或随机初始态重启
    double curE = eval(cur);
    for (double T = T0; T > Tk; T *= alpha) {
        State nxt = neighbor(cur, T); // 连续题步长与 T 成正比；离散题随机交换
        double nxtE = eval(nxt);
        double dE = nxtE - curE;      // 最小化目标：dE < 0 表示更优
        if (dE < 0) {
            cur = nxt; curE = nxtE;
            if (curE < bestE) { best = cur; bestE = curE; }
        } else if (exp(-dE / T) > u01(rng)) {
            cur = nxt; curE = nxtE;   // 劣解仅更新 cur，绝不覆盖 best
        }
    }
}
// 主函数卡时多轮重启（例如时限 1s，卡 0.82s）
while ((double)clock() / CLOCKS_PER_SEC < 0.82) sa_one_round();''', "模拟退火标准骨架（最小化问题）"),
        T(["参数 / 部件", "典型设置与调参原则"], [
            ["初温 <code>T0</code>", "与目标函数典型变动幅度 <code>ΔE</code> 同量级（如 <code>1000 ~ 5000</code>）"],
            ["末温 <code>Tk</code>", "连续题取 <code>1e-10 ~ 1e-14</code>，离散整数题可取 <code>1e-4 ~ 1e-6</code>"],
            ["降温系数 <code>alpha</code>", "常用 <code>0.995 ~ 0.999</code>；越大单轮越慢但越细，需与重启轮数权衡"],
            ["随机数引擎", "用 <code>mt19937_64</code> 替代 <code>rand()</code>（Windows 下 <code>RAND_MAX</code> 仅 32767）"],
        ]),
        DIAG("steps", cap="模拟退火单轮迭代的四个核心阶段",
             items=["高温初始化 T0 与当前态", "按温度尺度随机扰动生成邻域解", "Metropolis 准则判定是否接受", "指数降温 T *= alpha 直至 Tk"])
    ],
    cover="覆盖：SA 定义 / Metropolis 公式 / 卡时重启骨架",
    think=[
        ("当模拟退火以 exp(-ΔE / T) 概率接受了一个劣解时，能不能顺手把全局最优 best 也一起更新掉？",
         "结论：绝对不能，否则最终输出的可能是一次随机跳坏后的次优解。理由：模拟退火接受劣解的唯一目的是让探索指针 cur 翻过能量势垒去寻找更深的谷底，但低温后期仍可能偶尔接受微弱劣解；best 必须严格只记录历史见过的最小能量状态。常见错路：只维护一个当前解 cur 并在退火结束时直接输出 cur，结果在最后几步抖动丢分。"),
    ],
))

SEC.append(DERIVE(
    "Metropolis 接受准则与降温节奏的数学直觉",
    [P(
        "问题：为什么允许接受劣解不能用「固定概率 20% 接受」或「只在前一半时间瞎跳」，而必须写成 <code>exp(-ΔE / T)</code>？"
    )],
    [("① 为什么接受概率必须同时依赖 ΔE 和 T",
      [P(
          "设目标为最小化能量 <code>E</code>，新解变差了 <code>ΔE &gt; 0</code>。"
          "在 <code>P = exp(-ΔE / T)</code> 中：当温度 <code>T</code> 很高（<code>T ≫ ΔE</code>）时，<code>-ΔE / T ≈ 0</code>，<code>P ≈ 1</code>，算法几乎无视小山丘，在全域大范围漫游；"
          "当温度 <code>T</code> 很低（<code>T ≪ ΔE</code>）时，<code>-ΔE / T → -∞</code>，<code>P → 0</code>，算法退化为纯粹爬山，锁定谷底精修。"
          "同时在相同温度下，变差幅度 <code>ΔE</code> 越小越容易被接受，极大劣解几乎被直接拒绝。"
      )],
      [P(
          "验证：代入具体数值比较——若 <code>ΔE = 10</code>："
          "高温 <code>T = 1000</code> 时 <code>exp(-0.01) ≈ 0.990</code>（几乎必跳）；"
          "中温 <code>T = 10</code> 时 <code>exp(-1) ≈ 0.368</code>（适度探索）；"
          "低温 <code>T = 1</code> 时 <code>exp(-10) ≈ 0.000045</code>（几乎不接受劣解）。"
      )]),
     ("② 单轮长度与多轮重启的成功概率放大",
      [P(
          "若初温 <code>T0</code>、末温 <code>Tk</code>、降温系数 <code>α</code>，单轮迭代步数严格为 "
          "<code>M = ⌈ln(Tk / T0) / ln(α)⌉</code>。"
          "假设单轮退火命中全局最优的概率为 <code>p</code>（哪怕只有 <code>0.5</code>），相互独立地卡时运行 <code>R = 20</code> 轮后，全部失败的概率骤降为 "
          "<code>(1 - p)<sup>R</sup> = 0.5<sup>20</sup> &lt; 10<sup>-6</sup></code>。"
      )],
      [P(
          "验证：对 <code>T0 = 3000, Tk = 1e-12, α = 0.996</code>，<code>ln(1e-12 / 3000) / ln(0.996) ≈ 8884</code> 步。"
          "若单次估价 <code>n = 1000</code>，一轮约 <code>8.9 × 10⁶</code> 次运算（约 35ms），1 秒时限内足以稳跑 20 轮以上重启。"
      )])],
    [P(
        "结论：<code>exp(-ΔE / T)</code> 自动完成「高温全域探索 → 中温选择性翻山 → 低温局部精修」的平滑切换，再配合 <code>clock()</code> 多轮独立重启即可把失误率压至可忽略。"
    )],
    cover="覆盖：Metropolis 概率推导 / 重启失败率衰减",
    think=[
        ("如果题目是求「最大值」而不是求「最小值」，Metropolis 判据中的符号应该怎么改？",
         "结论：设 dE = nxtE - curE，求最大值时 dE > 0 必接受，劣解（dE < 0）按 exp(dE / T) > u01(rng) 接受。理由：指数里必须永远是负数「-变差量 / T」，才能保证概率落在 (0, 1) 且变差越多概率越小；若求最大值时仍照抄 exp(-dE / T)，劣解的 -dE 为正会导致 exp(-dE / T) > 1，从而 100% 接受一切劣解，彻底退化成随机游走。常见错路：直接套最小化模板忘了翻转 dE 符号。"),
    ],
))

SEC.append(WALK(
    "模拟退火落地：带权费马点（绳结平衡点）",
    [P(
        '例题 · [JSOI2004] 平衡点 / 吊打XXX · '
        '<a href="https://www.luogu.com.cn/problem/P1337" target="_blank" rel="noopener">洛谷 P1337</a> '
        '<span class="badge diff">提高+/省选-</span> —— '
        '平面上有 <code>n</code>（<code>n ≤ 1000</code>）个洞，第 <code>i</code> 个洞坐标 <code>(x<sub>i</sub>, y<sub>i</sub>)</code> 挂着重 <code>w<sub>i</sub></code> 的重物（<code>|x<sub>i</sub>|, |y<sub>i</sub>| ≤ 10000</code>），'
        '所有绳子在桌面打成一个结，求系统重力势能 <code>E(x, y) = ∑ w<sub>i</sub> · √((x - x<sub>i</sub>)² + (y - y<sub>i</sub>)²)</code> 最小时绳结的坐标（保留 3 位小数）。'
    )],
    [("① 估价函数与按温度缩放的二维扰动",
      [C(r'''double eval(double x, double y) {
    double sum = 0;
    for (int i = 0; i < n; ++i)
        sum += w[i] * hypot(x - px[i], y - py[i]);
    return sum;
}
// 单步邻域扰动：范围随当前温度 T 线性收缩
double nx = cx + (u01(rng) * 2.0 - 1.0) * T;
double ny = cy + (u01(rng) * 2.0 - 1.0) * T;
double nE = eval(nx, ny), dE = nE - cE;
if (dE < 0) {
    cx = nx; cy = ny; cE = nE;
    if (cE < bestE) { bx = cx; by = cy; bestE = cE; }
} else if (exp(-dE / T) > u01(rng)) {
    cx = nx; cy = ny; cE = nE;
}''', "核心势能估价与退火一步"),
       DIAG("flow", cap="洛谷 P1337 多轮卡时重启模拟退火主循环", items=[
           "读入 n 个点与权值，取算术中心 (bx, by) 初始化",
           {"q": "已用时间 < 0.80 秒？", "yes": "开启新一轮退火（T = 3000）", "no": "跳出循环并输出 (bx, by)"},
           {"c": "nx = cx + rand(-1,1)*T; dE = eval(nx,ny) - cE;", "t": "按温度 T 扰动并计算能量差"},
           {"q": "dE < 0 或 exp(-dE / T) > rand(0,1)？", "yes": "接受新状态 (cx,cy)，若更优同步更新 (bx,by)", "no": "保持原状态不变"},
           {"c": "T *= 0.996;", "t": "降温，若 T > 1e-13 继续本轮，否则回到计时判断"},
       ])],
      [P(
          "用 <code>hypot(dx, dy)</code> 计算欧氏距离稳健且可读；扰动幅度直接乘以 <code>T</code>，高温时能跨越整个 <code>[-10000, 10000]</code> 平面，低温 <code>T = 1e-6</code> 时自动只在小数点后 6 位精细微调。"
      )]),
     ("② 完整程序",
      [C(r'''#include <bits/stdc++.h>
using namespace std;

int n;
double px[1005], py[1005], w[1005];
double bx, by, bestE;
mt19937_64 rng(20260701);
uniform_real_distribution<double> u01(0.0, 1.0);

double eval(double x, double y) {
    double s = 0;
    for (int i = 0; i < n; ++i)
        s += w[i] * hypot(x - px[i], y - py[i]);
    return s;
}

void sa() {
    double cx = bx, cy = by, cE = bestE;
    for (double T = 3000.0; T > 1e-13; T *= 0.996) {
        double nx = cx + (u01(rng) * 2.0 - 1.0) * T;
        double ny = cy + (u01(rng) * 2.0 - 1.0) * T;
        double nE = eval(nx, ny);
        double dE = nE - cE;
        if (dE < 0) {
            cx = nx; cy = ny; cE = nE;
            if (cE < bestE) { bx = cx; by = cy; bestE = cE; }
        } else if (exp(-dE / T) > u01(rng)) {
            cx = nx; cy = ny; cE = nE;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n;
    for (int i = 0; i < n; ++i) {
        cin >> px[i] >> py[i] >> w[i];
        bx += px[i];
        by += py[i];
    }
    bx /= n; by /= n;
    bestE = eval(bx, by);

    while ((double)clock() / CLOCKS_PER_SEC < 0.80) sa();

    cout << fixed << setprecision(3) << bx << ' ' << by << '\n';
    return 0;
}''', "完整可编译代码（C++17）")],
      [P(
          "每轮迭代约 9400 步，每次 <code>eval</code> 耗时 <code>O(n)</code>；在 <code>0.80s</code> 卡时窗口内自动完成多轮独立精修，对 <code>n = 1000</code> 也能把坐标精度压到 <code>1e-5</code> 远超题目要求的 3 位小数。"
      )])],
    [P(
        "竞赛用法：遇到平面/空间选址、势能最小化、或难以写出解析解的几何最优化，模拟退火是极高性价比通解；切记用 <code>mt19937_64</code> 替代 <code>rand()</code>，并给 <code>clock()</code> 留足 <code>0.15 ~ 0.20s</code> 安全余量防止系统抖动 TLE。"
    )],
    cover="覆盖：洛谷 P1337 / 连续模拟退火模板",
    tags=["模型：连续模拟退火", "O(R·iter·n)", "坑：卡时余量与 rand 上限"],
    think=[
        ("在 P1337 中，连续多轮重启时每一轮从全局最优 (bx, by) 出发，与从随机位置出发各有什么利弊？",
         "结论：P1337 的势能函数是严格凸函数，从 (bx, by) 续跑相当于热重启继续精修，收敛更快更稳；但若面对真正的多峰非凸函数，从单一局部最优 (bx, by) 出发可能被困在同一深谷，需适当抬高初温 T0 或部分轮次从随机点重启。理由：凸函数不存在其他局部极小值，复用最优解只赚不亏；非凸函数则依赖高温大步或随机初态覆盖不同吸引盆。常见错路：对非凸组合题只用低温在旧最优解附近反复重启，始终无法跳到另一区域。"),
    ],
))

# ================================================================ 收尾
SEC.append(WARN("这一节最容易犯的 4 个错", [
    "<b>错 1（用 rand() 精度塌陷）：</b>Windows / MinGW 环境下 <code>RAND_MAX</code> 只有 <code>32767</code>，导致二维扰动分辨率粗糙、<code>exp(-dE / T) &gt; rand() / RAND_MAX</code> 概率判断失真；务必统一使用 <code>mt19937_64</code> 与 <code>uniform_real_distribution</code>。",
    "<b>错 2（最大化与最小化符号写反）：</b>Metropolis 接受劣解的指数必须是负数 <code>exp(-变差量 / T)</code>；求最大值若误写成 <code>exp(-dE / T)</code>（此时 <code>dE &lt; 0</code>），指数大于 1 会变成无条件接受劣解。",
    "<b>错 3（输出 cur 而非 best）：</b>退火末期偶尔仍可能接受微弱劣解或因重启覆盖状态，必须独立维护 <code>best / bestE</code> 并在最终输出 <code>best</code>。",
    "<b>错 4（卡时门槛贴近时限导致 TLE）：</b>评测机加载与 <code>clock()</code> 统计存在波动，1.0s 时限卡 <code>0.98s</code> 极易偶发 TLE；一般卡在时限的 <code>75% ~ 82%</code>（如 <code>0.80s</code>），多组数据时应把总时间均分给每组。",
]))

SEC.append(REPRO(
    "关掉页面按「模拟退火标准骨架」默写 P1337，并自行生成一组 n = 500、坐标在 [-10000, 10000] 的随机数据，连续运行 5 个不同随机种子验证输出小数点后 3 位是否完全一致。",
    "刻意把 P1337 中的降温系数从 0.996 改成 0.95、或把 best 删掉改输出 cur，观察同一组测试数据上结果误差放大了多少倍。",
))

M = MATH("数学补给：退火步数估算与随机重启概率", [
    P(
        "<b>1. 单轮步数精确公式：</b>设初始温度为 <code>T<sub>0</sub></code>、终止温度为 <code>T<sub>k</sub></code>、降温系数为 <code>α ∈ (0, 1)</code>，"
        "则单轮循环执行次数为 <code>M = ⌈ln(T<sub>k</sub> / T<sub>0</sub>) / ln(α)⌉</code>。"
        "由于 <code>α = 1 - δ</code>（<code>δ</code> 很小）时 <code>ln(α) ≈ -δ</code>，故 <code>M ≈ ln(T<sub>0</sub> / T<sub>k</sub>) / δ</code>。"
        "例如 <code>T<sub>0</sub> = 3000, T<sub>k</sub> = 10<sup>-12</sup></code> 时 <code>ln(3 × 10<sup>15</sup>) ≈ 35.64</code>，若 <code>α = 0.996</code>（<code>δ = 0.004</code>），一轮约 <code>8910</code> 步。"
    ),
    P(
        "<b>2. 预算分配与卡时估算：</b>C++ 开启 <code>-O2</code> 后每秒可执行约 <code>2 × 10<sup>8</sup> ~ 5 × 10<sup>8</sup></code> 次简单浮点运算。"
        "若单次估价复杂度为 <code>O(n)</code>，则 <code>R</code> 轮总运算量约 <code>R · M · n</code>。"
        "实际竞赛中通常优先保证每轮 <code>M ∈ [2000, 10000]</code>，再把剩余时间全部留给多轮重启（目标 <code>R ≥ 15</code>），以使失败概率 <code>(1 - p)<sup>R</sup></code> 指数级趋近于 0。"
    ),
])

CHECK = [
    "能不看页面说清爬山算法与模拟退火的核心区别，以及各自的适用与失效边界。",
    "能独立写出带 mt19937_64、独立 best 维护和 clock() 卡时重启的标准模拟退火框架。",
    "能根据题目是连续极值还是离散组合优化，设计合理的邻域扰动（按 T 缩放 vs 随机交换）并估算每轮步数。",
]

CH1 = CH(
    "[TJOI2010] 分金币", "P3878", "提高+/省选-", "https://www.luogu.com.cn/problem/P3878",
    [P(
        "多组测试数据（<code>T ≤ 20</code>）。每组给出 <code>n</code>（<code>1 ≤ n ≤ 30</code>）枚金币的价值 <code>v<sub>i</sub></code>（<code>1 ≤ v<sub>i</sub> ≤ 2<sup>30</sup></code>），"
        "将它们分成两堆使得两堆金币数量之差不超过 1，求两堆总价值之差的绝对值的最小值。"
    )],
    sample="输入：\n2\n4\n1 2 3 4\n3\n1 2 5\n\n输出：\n0\n2",
    hint=[
        "把前 <code>n / 2</code> 个元素视为第一堆、后 <code>n - n / 2</code> 个元素视为第二堆，任何合法划分都对应一个数组排列。",
        "离散模拟退火中，怎样用 O(1) 构造一次最小邻域扰动？如果直接撤销一次交换，不需要拷贝整个数组。",
        "别忘了特判 n = 1 的边界情况！",
    ],
    idea=[
        "设 <code>mid = n / 2</code>，维护数组 <code>a[0..n-1]</code>，前 <code>mid</code> 项和为 <code>s1</code>，后 <code>n - mid</code> 项和为 <code>s2</code>，估价函数 <code>E = |s1 - s2|</code>。",
        "每步在 <code>[0, mid - 1]</code> 随机挑下标 <code>x</code>，在 <code>[mid, n - 1]</code> 随机挑下标 <code>y</code>，交换 <code>a[x]</code> 与 <code>a[y]</code> 后 <code>O(1)</code> 算出新的 <code>|s1' - s2'|</code>；若 Metropolis 拒绝这次交换，直接再次 <code>swap(a[x], a[y])</code> 原地撤销。",
        "由于 <code>n ≤ 30</code>、<code>T ≤ 20</code>，每组数据跑约 80 轮独立模拟退火（单轮约 1500 步）仅需数毫秒，极其稳定。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;
using ll = long long;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T_case;
    cin >> T_case;
    mt19937_64 rng(20260701);
    uniform_real_distribution<double> u01(0.0, 1.0);

    while (T_case--) {
        int n;
        cin >> n;
        vector<ll> a(n);
        for (int i = 0; i < n; ++i) cin >> a[i];
        if (n == 1) {
            cout << a[0] << '\n';
            continue;
        }
        int mid = n / 2;
        ll best = LLONG_MAX;

        for (int round = 0; round < 100; ++round) {
            shuffle(a.begin(), a.end(), rng);
            ll s1 = 0, s2 = 0;
            for (int i = 0; i < mid; ++i) s1 += a[i];
            for (int i = mid; i < n; ++i) s2 += a[i];
            ll cur = llabs(s1 - s2);
            best = min(best, cur);

            for (double T = 1e6; T > 1e-4; T *= 0.985) {
                int x = rng() % mid;
                int y = mid + rng() % (n - mid);
                ll ns1 = s1 - a[x] + a[y];
                ll ns2 = s2 - a[y] + a[x];
                ll nxt = llabs(ns1 - ns2);
                ll dE = nxt - cur;
                if (dE < 0 || exp(-(double)dE / T) > u01(rng)) {
                    swap(a[x], a[y]);
                    s1 = ns1; s2 = ns2; cur = nxt;
                    if (cur < best) best = cur;
                }
            }
        }
        cout << best << '\n';
    }
    return 0;
}''',
    explain=[
        ("if (n == 1)", "当 n = 1 时 mid = 0，直接模 mid 会除以零 RE，必须单独特判输出 a[0]。"),
        ("ns1 = s1 - a[x] + a[y]", "O(1) 增量维护两堆之和，省去每次 O(n) 重算，让百轮退火在毫秒级完成。"),
        ("shuffle(a.begin(), a.end(), rng)", "每轮从完全随机的初始划分重启，避免陷入同一个局部极小。"),
    ],
    pitfalls=[
        "忘记特判 n = 1 导致 rng() % mid 触发除零错误（RE）。",
        "金币价值高达 2^30，总和会超过 32 位 int 上限，s1、s2、best 必须开 long long。",
    ],
)

CH2 = CH(
    "[HAOI2006] 均分数据", "P2503", "提高+/省选-", "https://www.luogu.com.cn/problem/P2503",
    [P(
        "给定 <code>n</code>（<code>n ≤ 20</code>）个正整数 <code>a<sub>1</sub>..a<sub>n</sub></code> 和组数 <code>m</code>（<code>m ≤ 6, m ≤ n</code>），"
        "把这 <code>n</code> 个数分成 <code>m</code> 组，最小化各组元素和的均方差 <code>σ = √(∑ (s<sub>i</sub> - avg)² / m)</code>（保留 2 位小数，其中 <code>avg = (∑ a<sub>i</sub>) / m</code>）。"
    )],
    sample="输入：\n6 3\n1 2 3 4 5 6\n\n输出：\n0.00",
    hint=[
        "如果把「所有数的排列顺序」当作状态，按排列顺序每次贪心把当前数塞进「当前总和最小的那一组」，就能得到一个划分。",
        "是否一定存在某种排列使得上述贪心产生全局最优划分？是的！把最优划分各组按元素交错或逆序排好即可构造出来。",
        "外层用模拟退火随机交换排列中的两个位置，内层用 O(nm) 贪心算方差，再卡时多轮重启。",
    ],
    idea=[
        "状态是一个长度为 <code>n</code> 的排列 <code>a[0..n-1]</code>；估价函数 <code>eval()</code> 初始化 <code>m</code> 个桶和为 0，依次将 <code>a[i]</code> 放入当前和最小的桶，最后计算平方误差和 <code>S = ∑ (bucket[j] - avg)²</code>。",
        "直接优化平方误差和 <code>S</code> 与优化均方差 <code>√(S / m)</code> 单调等价，省去循环内开根号。",
        "每轮模拟退火随机交换两个下标 <code>x, y</code>，用 Metropolis 准则决定接受或撤销；多组卡时（或固定 120 轮独立退火）即可高置信度命中全局最优。",
    ],
    code=r'''#include <bits/stdc++.h>
using namespace std;

int n, m;
double avg;
int a[25];

double eval() {
    double s[10] = {};
    for (int i = 0; i < n; ++i) {
        int pos = 0;
        for (int j = 1; j < m; ++j)
            if (s[j] < s[pos]) pos = j;
        s[pos] += a[i];
    }
    double sq = 0;
    for (int j = 0; j < m; ++j)
        sq += (s[j] - avg) * (s[j] - avg);
    return sq;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    double tot = 0;
    for (int i = 0; i < n; ++i) {
        cin >> a[i];
        tot += a[i];
    }
    avg = tot / m;

    mt19937_64 rng(20260701);
    uniform_real_distribution<double> u01(0.0, 1.0);
    double best = 1e30;

    while ((double)clock() / CLOCKS_PER_SEC < 0.78) {
        shuffle(a, a + n, rng);
        double cur = eval();
        best = min(best, cur);
        for (double T = 5000.0; T > 1e-4; T *= 0.992) {
            int x = rng() % n, y = rng() % n;
            if (x == y) continue;
            swap(a[x], a[y]);
            double nxt = eval();
            double dE = nxt - cur;
            if (dE < 0) {
                cur = nxt;
                if (cur < best) best = cur;
            } else if (exp(-dE / T) > u01(rng)) {
                cur = nxt;
            } else {
                swap(a[x], a[y]);
            }
        }
    }

    cout << fixed << setprecision(2) << sqrt(best / m) << '\n';
    return 0;
}''',
    explain=[
        ("eval() 贪心塞入最小桶", "把「指数级分组方案」压缩成「排列 + 贪心解码」，大幅缩小无效搜索空间。"),
        ("优化 sq 而非 sqrt(sq / m)", "平方误差和与均方差严格单调等价，放在最后输出时再开一次 sqrt 即可。"),
        ("else swap(a[x], a[y])", "拒绝新状态时原地撤销交换，避免数组拷贝。"),
    ],
    pitfalls=[
        "忘记在最后输出时除以 m 再开根号（直接输出 sqrt(best) 会放大 √m 倍）。",
        "忘记处理 x == y 或拒绝后漏掉撤销 swap，导致 cur 与数组真实状态不一致。",
    ],
)

LESSONS = [LESSON(
    117, "随机化算法：爬山算法与模拟退火",
    "掌握高维单峰爬山与带 Metropolis 准则、卡时重启的模拟退火框架，攻克连续极值与小规模组合最优化。",
    75, ["随机化", "爬山算法", "模拟退火"], "提高+",
    SEC, math=M, check=CHECK, challenge=CH1, challenge2=CH2,
    refs=["OI Wiki · 模拟退火 / 爬山算法", "《算法竞赛进阶指南》随机化专题"],
)]
