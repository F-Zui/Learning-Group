# -*- coding: utf-8 -*-
"""课程统计：直接扫生成的 80 节 + 3 场 VP 页面。

    python tools/stats.py
"""
import importlib
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, ".."))


def load_section(i):
    from content import cf
    return cf.get_section(i)


def page_stats(path):
    h = open(path, encoding="utf-8").read()
    cn = len(re.findall(r"[\u4e00-\u9fff]", re.sub(r"<pre.*?</pre>", " ", h, flags=re.S)))
    return {
        "cn": cn,
        "code": len(re.findall(r"<pre\b", h)),
        "dia": len(re.findall(r'<figure class="dia', h)),
        "tables": len(re.findall(r"<table\b", h)),
    }


def main():
    total_problems = 0
    pids = []
    levels = Counter()
    code = dia = tables = cn = 0
    for i in range(1, 81):
        s = load_section(i)
        total_problems += len(s["problems"])
        pids += [p["pid"] for p in s["problems"]]
        levels[s["level"]] += 1
        st = page_stats(os.path.join(ROOT, "%02d.html" % i))
        code += st["code"]
        dia += st["dia"]
        tables += st["tables"]
        cn += st["cn"]

    print("节数           80")
    print("例题            %d 道（去重 %d）" % (total_problems, len(set(pids))))
    print("代码块          %d 段（含 walk）" % code)
    print("结构图          %d 张" % dia)
    print("表格            %d 张" % tables)
    print("正文汉字        %d（渲染后、不含代码）" % cn)
    print("难度分布        %s" % dict(sorted(levels.items())))


if __name__ == "__main__":
    main()
