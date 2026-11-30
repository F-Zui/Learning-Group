# -*- coding: utf-8 -*-
"""课程统计：题数、难度分布、代码/图/字数。

    python tools/stats.py
"""
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, ".."))
CORPUS = json.load(open(os.path.join(HERE, "data", "problems.json"), encoding="utf-8"))


def strip_tags(h):
    return re.sub(r"<[^>]+>", " ", h)


def cn_count(text):
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def main():
    total_problems = 0
    ratings = []
    code_blocks = 0
    diagrams = 0
    chars = 0
    pids = []
    for i in range(1, 16):
        s = importlib.import_module("content.s%02d" % i).SECTION
        total_problems += len(s["problems"])
        for p in s["problems"]:
            pids.append(p["pid"])
            ratings.append(CORPUS.get(p["pid"], {}).get("rating") or p["rating"])
            code_blocks += 1
            if p.get("diagram"):
                diagrams += 1
            diagrams += sum(1 for b in p.get("idea", [])
                            if isinstance(b, dict) and b.get("kind") == "diagram")
            text = " ".join([p.get("statement", "") and " ".join(
                b.get("text", "") if isinstance(b, dict) else str(b) for b in p["statement"]),
                " ".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in p.get("idea", [])),
                " ".join(p.get("pitfalls", []))])
            chars += cn_count(strip_tags(text))
        # 推导卡 / walk / 追问 / 易错
        code_blocks += 1  # walk 的完整程序
        for d in s["derives"]:
            text = " ".join(str(b.get("text", "")) if isinstance(b, dict) else str(b)
                            for b in d.get("problem", []))
            chars += cn_count(strip_tags(text))
        text = " ".join(str(b.get("text", "")) if isinstance(b, dict) else str(b)
                        for b in s["intro"])
        chars += cn_count(strip_tags(text))
        text = " ".join(str(x) for x in s["warn"])
        chars += cn_count(strip_tags(text))
        text = " ".join(str(x) for x in s["reproduce"])
        chars += cn_count(strip_tags(text))
        text = " ".join(q + " " + a for q, a in s["think"])
        chars += cn_count(strip_tags(text))

    # VP
    vp_prob = vp_sol = 0
    for i in (1, 2, 3):
        vp = importlib.import_module("vp.vp%d" % i).VP
        vp_prob += len(vp["problems"])
        vp_sol += len(vp["solutions"])
        code_blocks += len(vp["solutions"])
        text = " ".join(" ".join(str(b.get("text", "")) if isinstance(b, dict) else str(b)
                                 for b in p["statement"]) for p in vp["problems"])
        chars += cn_count(strip_tags(text))
        text = " ".join(" ".join(str(b.get("text", "")) if isinstance(b, dict) else str(b)
                                 for b in s["idea"]) for s in vp["solutions"])
        chars += cn_count(strip_tags(text))

    from collections import Counter
    dist = Counter()
    for r in ratings:
        if r < 1600:
            dist["CF1500–1599"] += 1
        elif r < 1800:
            dist["CF1600–1799"] += 1
        elif r < 2000:
            dist["CF1800–1999"] += 1
        elif r < 2200:
            dist["CF2000–2199"] += 1
        else:
            dist["CF2200–2300"] += 1

    print("节数           15")
    print("例题            %d（去重 %d）" % (total_problems, len(set(pids))))
    print("难度分布        %s" % dict(sorted(dist.items())))
    print("VP             3 场 / %d 题面 / %d 题解" % (vp_prob, vp_sol))
    print("完整程序        %d 份（含 walk 与 VP 题解）" % code_blocks)
    print("题目内结构图    %d 张" % diagrams)
    print("正文汉字        ≈ %d" % chars)


if __name__ == "__main__":
    main()
