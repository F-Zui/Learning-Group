# -*- coding: utf-8 -*-
"""《深入学习 · 算法竞赛专题》课程结构：唯一数据源。

改这里，index.html / assets/toc.js / assets/search-index.js 一起重建。

15 节，按难度分三章：
    第一章  CF1500–1700  把基础拼成一套连招
    第二章  CF1700–2000  多一步转化，多一层结构
    第三章  CF2000–2300  提高组的结构组合
每 5 节后一场 VP（题面 + 赛后题解，见 EXTRA）。

每节 4~5 道真题，题解默认折叠：先自己做，再看思路。
每节页面结构：
    .box.info 本节训练目标
    .derive   识别信号 → 尝试 → 验证 → 落结论（1~2 张）
    .walk     方法落地（玩具数据 + 完整模板 + 拆步）
    .challenge 例题 ×4~5（题面 / 提示 / 折叠思路 / 折叠代码与图）
    .box.warn / .mathcard / .reproduce / .think
"""

# ---------------------------------------------------------------- 模块身份
MODULE = {
    "title": "深入学习 · 算法竞赛专题",
    "subtitle": "Deep Learning for Competitive Programming",
    "storePrefix": "lg-algo-deep",       # 进度存储键前缀，各课程必须不同
    "rtocKey": "lg-algo-deep.rtoc",     # 右侧本节目录展开状态
    "footer": "深入学习 · 算法竞赛专题 · 由 tools/build.py 生成 · 题目版权归各命题方所有",
    "sidebarTitle": "全部 15 节 · 3 场 VP",
    "legend": "⭐ 已学　·　难度参考 Codeforces rating　·　每节 4 道真题",
    "heroTitle": "深入学习 · 在赛场上认出考点",
    "heroSub": ("从 CF1500 到 CF2300：每节 4 道真题，先自己做，再点开思路；"
                "每五节一场 VP，题面全部译成中文，赛后逐题给题解。"),
}

# 本课程不再单列「挑战 2」；每节最后一题标为「挑战」。设成 16（大于总节数）即可。
CH2_FROM = 16

# ---------------------------------------------------------------- 课程结构
GROUPS = [
    {
        "name": "第一章 · 普及+ / CF1500–1700：把基础拼成一套连招",
        "items": [
            {"id": 1, "title": "前缀和与差分：把区间变成两个端点", "level": "CF1500–1700", "kind": "lesson",
             "star": False, "tags": ["前缀和", "差分", "贡献法", "map"]},
            {"id": 2, "title": "排序、双指针与离散化：用有序性换时间", "level": "CF1500–1700", "kind": "lesson",
             "star": False, "tags": ["排序", "双指针", "离散化", "贪心"]},
            {"id": 3, "title": "图论建模：把题面搭成点和边", "level": "CF1500–1700", "kind": "lesson",
             "star": False, "tags": ["BFS", "DFS", "网格图", "树"]},
            {"id": 4, "title": "线性 DP：状态、转移与「多记一维」", "level": "CF1500–1700", "kind": "lesson",
             "star": False, "tags": ["线性DP", "状态设计", "子集和", "前缀"]},
            {"id": 5, "title": "数论与计数：约数、同余、排列组合", "level": "CF1500–1700", "kind": "lesson",
             "star": False, "tags": ["gcd", "lcm", "同余", "组合计数"]},
        ],
    },
    {
        "name": "第二章 · CF1700–2000：多一步转化，多一层结构",
        "items": [
            {"id": 6, "title": "二分答案：单调性从哪来，check 怎么写", "level": "CF1700–2000", "kind": "lesson",
             "star": False, "tags": ["二分答案", "单调性", "check", "前缀和"]},
            {"id": 7, "title": "并查集与树：连通块、路径与离线", "level": "CF1700–2000", "kind": "lesson",
             "star": False, "tags": ["并查集", "带权并查集", "树", "连通性"]},
            {"id": 8, "title": "树形 DP 与换根：子树信息怎么汇总", "level": "CF1700–2000", "kind": "lesson",
             "star": False, "tags": ["树形DP", "换根", "直径", "贪心"]},
            {"id": 9, "title": "选择与构造：排序、贪心、子集和", "level": "CF1700–2000", "kind": "lesson",
             "star": False, "tags": ["贪心", "构造", "排序", "子集和"]},
            {"id": 10, "title": "区间贡献：单调栈、双指针与扫描", "level": "CF1700–2000", "kind": "lesson",
             "star": False, "tags": ["单调栈", "双指针", "贡献法", "区间"]},
        ],
    },
    {
        "name": "第三章 · CF2000–2300：提高组的结构组合",
        "items": [
            {"id": 11, "title": "数据结构与离线：DFS 序、树状数组、扫描线", "level": "CF2000–2300", "kind": "lesson",
             "star": False, "tags": ["DFS序", "树状数组", "离线", "扫描线"]},
            {"id": 12, "title": "图论进阶：最短路、分层图与连通性", "level": "CF2000–2300", "kind": "lesson",
             "star": False, "tags": ["Dijkstra", "分层图", "缩点", "连通性"]},
            {"id": 13, "title": "计数与期望：容斥、概率、期望的线性性", "level": "CF2000–2300", "kind": "lesson",
             "star": False, "tags": ["组合计数", "概率", "期望", "线性性"]},
            {"id": 14, "title": "博弈与决策 DP：先手到底赢在哪", "level": "CF2000–2300", "kind": "lesson",
             "star": False, "tags": ["博弈", "决策DP", "区间DP", "状态"]},
            {"id": 15, "title": "构造与交互：没有模板的题怎么下手", "level": "CF2000–2300", "kind": "lesson",
             "star": False, "tags": ["构造", "交互", "思维", "证明"]},
        ],
    },
]

EXTRA = [
    {"file": "vp1.html", "title": "VP 1 · Codeforces Round 987 (Div. 2)",
     "note": "A–E 中文题面 · C/D/E 题解", "level": "CF1300–2100"},
    {"file": "vp2.html", "title": "VP 2 · Codeforces Round 976 (Div. 2)",
     "note": "A–E 中文题面 · C/D/E 题解", "level": "CF1400–2000"},
    {"file": "vp3.html", "title": "VP 3 · Codeforces Round 986 (Div. 2)",
     "note": "A–E 中文题面 · C/D/E 题解", "level": "CF1600–2300"},
]


def all_items():
    for g in GROUPS:
        for it in g["items"]:
            yield g, it


def item_by_id(i):
    for _g, it in all_items():
        if it["id"] == i:
            return it
    return None
