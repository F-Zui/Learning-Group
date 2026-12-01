# -*- coding: utf-8 -*-
"""从 open-r1/codeforces 数据集里选 80 节 / 320 题。

只选：rating 落在 200 分档内、有 editorial / examples / official_tests、
stdio、无 checker、可执行。每个档位按主题序列切 4 题一组。
"""
import json
import os
import sys
from collections import Counter

import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SHARDS = [
    os.path.join(os.environ.get("TEMP", ""), "cf_train3.parquet"),
    os.path.join(os.environ.get("TEMP", ""), "cf_train9.parquet"),
    os.path.join(os.environ.get("TEMP", ""), "cf_train0.parquet"),
]

TOPICS = {
    "greedy": ("贪心与交换论证", ["greedy"]),
    "math": ("数学与数论", ["math", "number theory"]),
    "dp": ("动态规划", ["dp"]),
    "ds": ("数据结构", ["data structures", "dsu"]),
    "binary": ("二分与双指针", ["binary search", "two pointers"]),
    "graph": ("图论与树", ["graphs", "dfs and similar", "shortest paths", "trees"]),
    "constructive": ("构造与实现", ["constructive algorithms", "implementation"]),
    "sortbrute": ("排序与暴力", ["sortings", "brute force"]),
    "comb": ("组合计数", ["combinatorics"]),
    "strings": ("字符串", ["strings", "hashing"]),
    "bitmask": ("位运算", ["bitmasks"]),
    "geometry": ("几何", ["geometry"]),
    "all": ("综合训练", []),
}

BANDS = [
    (1500, 20, ["greedy"] * 4 + ["math"] * 4 + ["dp"] * 3 + ["ds"] * 2 +
     ["binary"] * 2 + ["graph"] * 2 + ["constructive"] + ["sortbrute"] + ["comb"]),
    (1700, 19, ["greedy"] * 3 + ["math"] * 4 + ["dp"] * 4 + ["ds"] * 2 +
     ["binary"] * 2 + ["graph"] * 2 + ["constructive"] + ["sortbrute"]),
    (1900, 16, ["greedy"] * 3 + ["dp"] * 4 + ["ds"] * 3 + ["math"] * 2 +
     ["graph"] * 2 + ["binary"] + ["constructive"]),
    (2100, 12, ["dp"] * 3 + ["ds"] * 3 + ["greedy"] * 2 + ["math"] * 2 +
     ["graph"] + ["binary"]),
    (2300, 7, ["dp"] * 2 + ["ds"] * 2 + ["math"] + ["graph"] + ["greedy"]),
    (2500, 3, ["dp", "ds", "math"]),
    (2700, 2, ["ds", "dp"]),
    (2900, 1, ["all"]),
]


def load_rows():
    rows = []
    for p in SHARDS:
        if not os.path.exists(p):
            raise SystemExit("缺少数据集分片：%s" % p)
        rows += pq.read_table(p).to_pylist()
    seen = set()
    out = []
    for r in rows:
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        out.append(r)
    return out


def usable(r):
    return (r["rating"] and 1500 <= r["rating"] <= 3500
            and r["editorial"] and r["examples"] and r["official_tests"]
            and r["executable"] and r["input_mode"] == "stdio"
            and not r["generated_checker"])


def slim(r):
    return {
        "id": r["id"],
        "contest_id": r["contest_id"],
        "index": r["index"],
        "title": r["title"],
        "rating": r["rating"],
        "tags": r["tags"],
        "description": r["description"],
        "input_format": r["input_format"],
        "output_format": r["output_format"],
        "examples": r["examples"],
        "editorial": r["editorial"],
        "official_tests": r["official_tests"],
        "official_tests_complete": r["official_tests_complete"],
        "testset_size": r["testset_size"],
        "link": "https://codeforces.com/problemset/problem/%s/%s" % (r["contest_id"], r["index"]),
    }


def main():
    rows = load_rows()
    pool = [r for r in rows if usable(r)]
    print("strict usable", len(pool))
    by_band = {}
    for r in pool:
        lo = 1500 + ((r["rating"] - 1500) // 200) * 200
        by_band.setdefault(lo, []).append(r)

    used = set()
    plan = []
    sid = 0
    for lo, nsec, seq in BANDS:
        band = [r for r in by_band.get(lo, []) if lo <= r["rating"] < lo + 200]
        band.sort(key=lambda r: (-int(bool(r["official_tests_complete"])),
                                 -int(r["testset_size"]), r["rating"], r["id"]))
        # 本档实际可用题数必须够
        if len(band) < nsec * 4:
            raise SystemExit("档 %d 只有 %d 题，不够 %d 节" % (lo, len(band), nsec))
        counters = Counter()
        band_used = 0
        for topic in seq:
            sid += 1
            tname, tags = TOPICS[topic]
            cand = [r for r in band if r["id"] not in used
                    and (not tags or set(r["tags"]) & set(tags))]
            if len(cand) < 4:
                # 该主题不够一组，补同档综合题
                extra = [r for r in band if r["id"] not in used and r not in cand]
                cand += extra
            sel = cand[:4]
            if len(sel) < 4:
                raise SystemExit("第 %d 节只凑到 %d 题" % (sid, len(sel)))
            for r in sel:
                used.add(r["id"])
            band_used += 4
            counters[tname] += 1
            title = "CF%d · %s" % (lo, tname)
            if counters[tname] > 1:
                title += "（%s）" % "一二三四五六七八九十"[counters[tname] - 1]
            plan.append({
                "id": sid,
                "band": lo,
                "level": ("CF2900+" if lo == 2900 else "CF%d–%d" % (lo, lo + 199)),
                "topic": tname,
                "title": title,
                "problems": [r["id"] for r in sel],
            })
        print("band", lo, "sections", nsec, "used", band_used, "available", len(band))

    if len(plan) != 80:
        raise SystemExit("节数 %d != 80" % len(plan))
    if len(used) != 320:
        raise SystemExit("题数 %d != 320" % len(used))

    bank = {r["id"]: slim(r) for r in pool if r["id"] in used}
    os.makedirs(os.path.join(HERE, "tasks"), exist_ok=True)
    json.dump(bank, open(os.path.join(HERE, "bank.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(plan, open(os.path.join(HERE, "plan.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    for sec in plan:
        probs = [bank[x] for x in sec["problems"]]
        task = {
            "section": sec["id"], "title": sec["title"], "band": sec["level"],
            "topic": sec["topic"],
            "problems": [{k: p[k] for k in ("id", "title", "rating", "tags",
                                             "description", "input_format",
                                             "output_format", "examples",
                                             "editorial", "link")} for p in probs],
        }
        json.dump(task, open(os.path.join(HERE, "tasks", "s%02d.json" % sec["id"]),
                             "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("sections 80, problems 320, bank", len(bank))
    for sec in plan:
        rs = [bank[x]["rating"] for x in sec["problems"]]
        print("%02d %-30s %s" % (sec["id"], sec["title"], rs))


if __name__ == "__main__":
    main()
