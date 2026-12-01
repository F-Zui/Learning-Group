# -*- coding: utf-8 -*-
"""CF 难度分章课程内容审计（80 节 × 4 题）。

    python tools/audit_content.py
    python tools/audit_content.py 1 2 3
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PLAN = json.load(open(os.path.join(HERE, "cf", "plan.json"), encoding="utf-8"))
PLAN_BY_ID = {x["id"]: x for x in PLAN}


def walk_code(walk):
    for step in walk.get("steps", []):
        for b in step[1]:
            if isinstance(b, dict) and b.get("kind") == "code":
                c = b["code"]
                if "#include" in c and "return" in c:
                    return c
    return None


def check(i):
    from content import cf
    errs = []
    s = cf.get_section(i)
    if s["id"] != i:
        errs.append("id=%s" % s["id"])
    if len(s["problems"]) != 4:
        errs.append("例题数 %d（应 4）" % len(s["problems"]))
    pids = [p["pid"] for p in s["problems"]]
    if pids != PLAN_BY_ID[i]["problems"]:
        errs.append("题目列表 %s != 计划 %s" % (pids, PLAN_BY_ID[i]["problems"]))
    if len(s["derives"]) != 2:
        errs.append("推导卡 %d（应 2）" % len(s["derives"]))
    if len(s["walk"].get("steps", [])) not in (3, 4, 5):
        errs.append("walk 步数 %d" % len(s["walk"].get("steps", [])))
    if not walk_code(s["walk"]):
        errs.append("walk 缺完整程序")
    if len(s["think"]) < 3:
        errs.append("think %d" % len(s["think"]))
    if len(s["warn"]) < 3:
        errs.append("warn %d" % len(s["warn"]))
    if len(s["reproduce"]) < 3:
        errs.append("reproduce %d" % len(s["reproduce"]))
    for j, p in enumerate(s["problems"], 1):
        tag = "第 %d 题 %s" % (j, p["pid"])
        if not p.get("link", "").startswith("http"):
            errs.append("%s 缺外链" % tag)
        if len(p.get("statement", [])) < 3:
            errs.append("%s 题意段数 %d（应 ≥3）" % (tag, len(p.get("statement", []))))
        if len(p.get("hint", [])) < 2:
            errs.append("%s hint %d" % (tag, len(p.get("hint", []))))
        if len(p.get("idea", [])) < 3:
            errs.append("%s idea %d" % (tag, len(p.get("idea", []))))
        if "#include" not in p.get("code", "") or "return" not in p.get("code", ""):
            errs.append("%s 代码不完整" % tag)
        if len(p.get("explain", [])) < 3:
            errs.append("%s explain %d" % (tag, len(p.get("explain", []))))
        if not p.get("diagram"):
            errs.append("%s 缺 diagram" % tag)
        if len(p.get("pitfalls", [])) < 3:
            errs.append("%s pitfalls %d" % (tag, len(p.get("pitfalls", []))))
    return errs


def main():
    ids = [int(x) for x in sys.argv[1:]] or list(range(1, 81))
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
            s = __import__("content.cf", fromlist=["get_section"]).get_section(i)
            print("[%02d] OK  %s  %d 题  %d 推导" % (i, s["level"], len(s["problems"]), len(s["derives"])))
    print("\n%d/%d 通过" % (len(ids) - bad, len(ids)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
