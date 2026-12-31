# -*- coding: utf-8 -*-
"""《2026 冬季补题清单》的结构数据（章节唯一数据源）。"""

MODULE = {
    "title": "2026 冬季补题清单",
    "subtitle": "Codeforces × 洛谷 × 牛客 · 中文题解册",
    "storePrefix": "lg-cf-bands-revision-2026winter",
    "rtocKey": "lg-cf-bands-revision-2026winter.rtoc",
    "footer": "2026 冬季补题清单 · 按题型与难度分章 · 题目版权归各命题方所有",
    "sidebarTitle": "全部 8 章",
    "legend": "⭐ 已补完（章）",
    "heroTitle": "2026 冬季补题清单 · 只留题意与题解",
    "heroSub": ("从 13 场 Codeforces、7 场洛谷与 1 场牛客比赛中按指定题号去重、略去入门题，"
                "按主要题型和难度粗分为 8 章。每题统一标注 Codeforces 难度分（未定分及洛谷/牛客题给出估算分），"
                "附带可跳转到《算竞教程》对应章节的知识点标签，支持逐题勾选完成状态并按难度与完成状态筛选。"),
}

# 模板的挑战 2 / 打卡双复选框不适用于题解册；设成大于章节总数即可。
CH2_FROM = 999

GROUPS = [
    {
        "name": "按主要题型与难度划分 · 共 8 章",
        "items": [
            {"id": 1, "title": "基础与普及：模拟、枚举与基本性质", "level": "普及−～普及",
             "kind": "lesson", "star": False, "tags": ["模拟", "枚举", "基础", "简单数学", "排序"]},
            {"id": 2, "title": "贪心与构造：排序、交换与操作策略", "level": "普及～省选",
             "kind": "lesson", "star": False, "tags": ["贪心", "构造", "交换论证", "字典序", "博弈"]},
            {"id": 3, "title": "数学与计数：数论、组合与概率", "level": "普及～省选",
             "kind": "lesson", "star": False, "tags": ["数论", "组合计数", "概率期望", "几何", "多项式"]},
            {"id": 4, "title": "动态规划：状态设计与转移优化", "level": "普及+～省选",
             "kind": "lesson", "star": False, "tags": ["动态规划", "背包", "树形DP", "状压DP", "计数DP"]},
            {"id": 5, "title": "数据结构：区间、集合与树上信息", "level": "普及+～NOI",
             "kind": "lesson", "star": False, "tags": ["数据结构", "线段树", "树状数组", "Trie", "集合"]},
            {"id": 6, "title": "图论与树：路径、连通与树上计数", "level": "普及+～省选",
             "kind": "lesson", "star": False, "tags": ["图论", "树", "最短路", "生成树", "连通性"]},
            {"id": 7, "title": "字符串：匹配、哈希、周期与自动机", "level": "普及～NOI",
             "kind": "lesson", "star": False, "tags": ["字符串", "哈希", "KMP", "周期", "回文"]},
            {"id": 8, "title": "高难综合：交互、跨专题与压轴", "level": "省选～NOI",
             "kind": "lesson", "star": False, "tags": ["交互", "通信", "综合", "高难", "压轴"]},
        ],
    },
]

EXTRA = []


def all_items():
    for g in GROUPS:
        for it in g["items"]:
            yield g, it


def item_by_id(i):
    for _g, it in all_items():
        if it["id"] == i:
            return it
    return None
