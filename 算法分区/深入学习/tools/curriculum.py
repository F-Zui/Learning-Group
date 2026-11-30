# -*- coding: utf-8 -*-
"""《深入学习 · 算法竞赛专题》课程结构：唯一数据源。

80 节：
  01–65  基础复盘（按《算竞教程》1–60 节的知识点重组；每节 1~4 道真题）
  66–80  进阶专题（CF1500–2300，每节 4 道真题）

结构数据来自 tools/basic_plan.json（基础复盘）与 tools/data/cur_meta.json
（原 15 节进阶专题），改这里或改 JSON 都可以；build.py 会整体重建。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 模块身份
MODULE = {
    "title": "深入学习 · 算法竞赛专题",
    "subtitle": "Deep Learning for Competitive Programming",
    "storePrefix": "lg-algo-deep-v2",      # v2：80 节新结构，避免与旧 15 节进度串
    "rtocKey": "lg-algo-deep-v2.rtoc",
    "footer": "深入学习 · 算法竞赛专题 · 由 tools/build.py 生成 · 题目版权归各命题方所有",
    "sidebarTitle": "全部 80 节 · 3 场 VP",
    "legend": "⭐ 已学　·　难度参考原题标签　·　基础复盘 1~4 题 / 进阶专题 4 题",
    "heroTitle": "深入学习 · 从复盘到赛场",
    "heroSub": ("80 节：01–65 把《算竞教程》的知识点逐块复盘并接上真题，"
                "66–80 是 CF1500–2300 的进阶专题；每节都有本节目录，题解默认折叠。"),
}

CH2_FROM = 81          # 本课程没有「挑战 2」；设成大于总节数即可

_BASIC = json.load(open(os.path.join(HERE, "basic_plan.json"), encoding="utf-8"))
_ADV = json.load(open(os.path.join(HERE, "data", "cur_meta.json"), encoding="utf-8"))


def _basic_group_name(name):
    return name.replace("第一组", "第一部分", 1) if name.startswith("第一组") else \
           name.replace("组", "部分", 1)


def _build_groups():
    groups = []
    index = {}
    for it in _BASIC:
        gname = _basic_group_name(it["group"])
        if gname not in index:
            index[gname] = {"name": gname, "items": []}
            groups.append(index[gname])
        index[gname]["items"].append({
            "id": it["id"], "title": it["title"], "level": it["level"],
            "kind": it.get("kind", "lesson"), "star": False,
            "tags": it.get("tags", []),
        })
    # 原 15 节进阶专题 → 66–80，按原三章分组
    adv_group_names = [
        "第十三部分 · 进阶专题：CF1500–1700，把基础拼成连招",
        "第十四部分 · 进阶专题：CF1700–2000，多一步转化",
        "第十五部分 · 进阶专题：CF2000–2300，提高组的结构组合",
    ]
    old_groups = []
    for it in _ADV:
        if it["group"] not in old_groups:
            old_groups.append(it["group"])
    for gi, gname in enumerate(old_groups):
        items = []
        for it in _ADV:
            if it["group"] != gname:
                continue
            items.append({
                "id": it["id"] + 65, "title": it["title"], "level": it["level"],
                "kind": "lesson", "star": False, "tags": it.get("tags", []),
            })
        groups.append({"name": adv_group_names[gi] if gi < len(adv_group_names) else gname,
                       "items": items})
    return groups


GROUPS = _build_groups()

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
