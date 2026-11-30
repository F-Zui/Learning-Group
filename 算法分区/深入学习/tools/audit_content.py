# -*- coding: utf-8 -*-
"""内容源审计：不渲染页面，直接检查 15 个 SECTION 的结构与题目身份。

    python tools/audit_content.py
    python tools/audit_content.py 1 2 3
"""
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, ".."))

PLAN = {
    1: ["1398C", "1748C", "1779C", "1660E"],
    2: ["1792C", "1774B", "1730B", "1798C"],
    3: ["1833E", "1873H", "1365D", "1805D"],
    4: ["1741E", "1695C", "1783C", "1862F"],
    5: ["1542C", "1753B", "1792D", "1770C"],
    6: ["1760F", "1856C", "1843E", "1923D"],
    7: ["1850H", "1833G", "1843F1", "1971G"],
    8: ["1946C", "1774E", "1914F", "1856E1"],
    9: ["1798D", "1801B", "1845D", "1801C"],
    10: ["1849D", "1779D", "1744F", "1795E"],
    11: ["1899G", "1986F", "1862G", "1797E"],
    12: ["2014E", "1842D", "1801D", "1810E"],
    13: ["2008F", "1931G", "1788D", "1778D"],
    14: ["1975D", "1987D", "1733D2", "1927G"],
    15: ["1918D", "1763C", "1948E", "1762D"],
}

CORPUS = json.load(open(os.path.join(HERE, "data", "problems.json"), encoding="utf-8"))


def walk_code(walk):
    for step in walk.get("steps", []):
        for b in step[1]:
            if isinstance(b, dict) and b.get("kind") == "code":
                c = b["code"]
                if "#include" in c and "return" in c:
                    return c
    return None


def check(i):
    errs = []
    mod = importlib.import_module("content.s%02d" % i)
    s = mod.SECTION
    if s["id"] != i:
        errs.append("id=%s 与文件名不一致" % s["id"])
    if len(s["problems"]) != 4:
        errs.append("例题数 %d（应 4）" % len(s["problems"]))
    pids = [p["pid"] for p in s["problems"]]
    if pids != PLAN[i]:
        errs.append("题目列表 %s != 计划 %s" % (pids, PLAN[i]))
    if len(s["derives"]) < 1:
        errs.append("缺推导卡")
    if len(s["walk"].get("steps", [])) not in (3, 4, 5):
        errs.append("walk 步数 %d（应 3~5）" % len(s["walk"].get("steps", [])))
    if not walk_code(s["walk"]):
        errs.append("walk 没有完整程序")
    if not (2 <= len(s["walk"].get("tags", [])) <= 4):
        errs.append("walk tags 数 %d（应 2~4）" % len(s["walk"].get("tags", [])))
    if len(s["think"]) < 3:
        errs.append("独立追问 %d（应 ≥3）" % len(s["think"]))
    if len(s["warn"]) < 4:
        errs.append("warn %d（应 ≥4）" % len(s["warn"]))
    if len(s["reproduce"]) < 3:
        errs.append("reproduce %d（应 ≥3）" % len(s["reproduce"]))
    for j, p in enumerate(s["problems"], 1):
        tag = "第 %d 题 %s" % (j, p["pid"])
        if p["pid"] not in CORPUS:
            errs.append("%s 不在题面语料里" % tag)
        if p["pid"] not in re.sub(r"[^0-9A-Za-z]", "", p["link"]):
            errs.append("%s 的链接可疑：%s" % (tag, p["link"]))
        for key in ("statement", "hint", "idea"):
            if not p.get(key):
                errs.append("%s 缺 %s" % (tag, key))
        if "#include" not in p.get("code", "") or "return" not in p.get("code", ""):
            errs.append("%s 代码不完整" % tag)
        if len(p.get("explain", [])) < 3:
            errs.append("%s explain %d（应 ≥3）" % (tag, len(p.get("explain", []))))
        has_diag = bool(p.get("diagram")) or any(
            isinstance(b, dict) and b.get("kind") == "diagram" for b in p.get("idea", []))
        if not has_diag:
            errs.append("%s 缺 diagram" % tag)
        elif p.get("diagram") and p["diagram"].get("dtype") not in (
                "flow", "steps", "array", "matrix", "tree", "btree", "mtree",
                "stack", "queue", "rangebars", "compare"):
            errs.append("%s diagram 类型未知：%s" % (tag, p["diagram"].get("dtype")))
        if len(p.get("pitfalls", [])) < 3:
            errs.append("%s pitfalls %d（应 ≥3）" % (tag, len(p.get("pitfalls", []))))
        if p["pid"] in CORPUS:
            d = CORPUS[p["pid"]]
            if d.get("samples") and p.get("sample_in", "").strip():
                if p["sample_in"].strip() != d["samples"][0]["input"].strip():
                    errs.append("%s sample_in 与语料不一致" % tag)
                if p["sample_out"].strip() != d["samples"][0]["output"].strip():
                    errs.append("%s sample_out 与语料不一致" % tag)
    return errs


def main():
    ids = [int(x) for x in sys.argv[1:]] or list(range(1, 16))
    bad = 0
    for i in ids:
        try:
            e = check(i)
        except Exception as ex:  # noqa: BLE001
            print("[%02d] 读取失败：%s" % (i, ex))
            bad += 1
            continue
        if e:
            bad += 1
            print("[%02d] FAIL" % i)
            for x in e:
                print("   x", x)
        else:
            print("[%02d] OK  4 题 / %d 张推导 / walk %d 步 / 追问 %d"
                  % (i, len(importlib.import_module("content.s%02d" % i).SECTION["derives"]),
                     len(importlib.import_module("content.s%02d" % i).SECTION["walk"]["steps"]),
                     len(importlib.import_module("content.s%02d" % i).SECTION["think"])))
    print("\n%d/%d 通过" % (len(ids) - bad, len(ids)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
