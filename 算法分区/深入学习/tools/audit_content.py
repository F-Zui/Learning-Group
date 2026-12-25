# -*- coding: utf-8 -*-
"""CF 难度分章课程内容审计（80 节 × 4 题 + 去重前置算法模块）。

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


def check(i, seen_global=None):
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
    for j, p in enumerate(s["problems"], 1):
        tag = "第 %d 题 %s" % (j, p["pid"])
        if not p.get("link", "").startswith("http"):
            errs.append("%s 缺外链" % tag)
        if not p.get("algo_refs"):
            errs.append("%s 缺前置算法映射" % tag)
        for key, mod in (p.get("new_algos") or []):
            if seen_global is not None:
                if key in seen_global:
                    errs.append("%s 前置知识模块 %s 重复展开（已在第 %02d 节展开）"
                                % (tag, key, seen_global[key]))
                seen_global[key] = i
            if len(mod.get("features") or []) < 2:
                errs.append("%s 模块 %s 题型特征不足" % (tag, key))
            if len(mod.get("approach") or []) < 2:
                errs.append("%s 模块 %s 解题思路不足" % (tag, key))
            if len(mod.get("pitfalls") or []) < 2:
                errs.append("%s 模块 %s 常见坑点不足" % (tag, key))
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
        if len(p.get("pitfalls", [])) < 3:
            errs.append("%s pitfalls %d" % (tag, len(p.get("pitfalls", []))))
    return errs, s["new_mod_count"]


def main():
    ids = [int(x) for x in sys.argv[1:]] or list(range(1, 81))
    bad = 0
    seen_global = {}
    total_mods = 0
    for i in ids:
        try:
            e, nm = check(i, seen_global if len(ids) == 80 else None)
            total_mods += nm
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
            print("[%02d] OK  4 题  新增前置模块=%d" % (i, nm))
    print("\n%d/%d 通过 · 累计首次展开前置知识模块 %d 个" % (len(ids) - bad, len(ids), total_mods))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
