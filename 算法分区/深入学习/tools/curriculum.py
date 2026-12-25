# -*- coding: utf-8 -*-
"""CF 难度分章课程结构（80 节）。

1500 起每 200 分一章；每节 4 道同档 CF 真题。结构数据在 tools/cf/plan.json。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(open(os.path.join(HERE, "cf", "plan.json"), encoding="utf-8"))

MODULE = {
    "title": "深入学习 · CF 难度分章",
    "subtitle": "Deep Learning by Codeforces Rating",
    "storePrefix": "lg-cf-bands-v1",
    "rtocKey": "lg-cf-bands-v1.rtoc",
    "footer": "深入学习 · CF 难度分章 · 由 tools/build.py 生成 · 题目版权归 Codeforces 与命题人所有",
    "sidebarTitle": "全部 80 节 · 8 个难度章",
    "legend": "每节 4 道同档 CF 真题 · 前置知识仅首次出现时展开 · 题解默认折叠",
    "heroTitle": "CF 难度分章 · 从 1500 到 2900+",
    "heroSub": ("80 节，按 CF rating 每 200 分一章：1500/1700/1900/2100/2300/2500/2700/2900+。"
                "已去除重复模板内容，65 个算法前置知识模块仅在其首次出现的那道题之前展开一次。"),
}

CH2_FROM = 81

_GROUP_NAMES = {
    1500: "第一章 · CF1500–1699：先把手感找回来",
    1700: "第二章 · CF1700–1899：多一步转化",
    1900: "第三章 · CF1900–2099：结构开始出现",
    2100: "第四章 · CF2100–2299：两个工具拼起来",
    2300: "第五章 · CF2300–2499：难题的入口",
    2500: "第六章 · CF2500–2699：组合与优化",
    2700: "第七章 · CF2700–2899：高难专题",
    2900: "第八章 · CF2900+：不设上限",
}


def _groups():
    groups = []
    index = {}
    for sec in PLAN:
        band = sec["band"]
        if band not in index:
            index[band] = {"name": _GROUP_NAMES[band], "items": []}
            groups.append(index[band])
        index[band]["items"].append({
            "id": sec["id"], "title": sec["title"], "level": sec["level"],
            "kind": "lesson", "star": False, "tags": [sec["topic"]],
        })
    return groups


GROUPS = _groups()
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
