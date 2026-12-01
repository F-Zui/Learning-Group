# -*- coding: utf-8 -*-
"""从完整 bank.json 生成渲染用的瘦身版（不含 official tests）。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
bank = json.load(open(os.path.join(HERE, "bank.json"), encoding="utf-8"))
slim = {}
for pid, b in bank.items():
    slim[pid] = {k: b[k] for k in ("id", "contest_id", "index", "title", "rating",
                                   "tags", "examples", "link")}
json.dump(slim, open(os.path.join(HERE, "bank_slim.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(slim), os.path.getsize(os.path.join(HERE, "bank_slim.json")))
