# -*- coding: utf-8 -*-
"""VP 页结构自检。

    python tools/check_vp.py           # 三场 VP
    python tools/check_vp.py vp1.html
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))


def check(path):
    errs, warns = [], []
    h = open(path, encoding="utf-8").read()
    name = os.path.basename(path)
    if not re.search(r'<h1>VP \d+ · ', h):
        errs.append("h1 应为「VP N · 比赛名」")
    if 'class="sub"' not in h:
        errs.append("缺 .sub")
    if 'class="meta"' not in h:
        errs.append("缺 .meta")
    if "怎么打这场 VP" not in h:
        errs.append("缺「怎么打这场 VP」说明")
    probs = re.findall(r'<div class="prob">(.*?)</div>\s*</div>', h, re.S)
    if len(re.findall(r'<div class="prob">', h)) != 5:
        errs.append("题面卡应为 5 道（A–E），实际 %d" % len(re.findall(r'<div class="prob">', h)))
    for i, p in enumerate(re.findall(r'<div class="prob">.*?(?=<div class="prob">|<h2>)', h, re.S), 1):
        if 'class="csample"' not in p:
            errs.append("第 %d 道题面缺样例块 .csample" % i)
        if not re.search(r'<a href="https://codeforces\.com/contest/', p):
            errs.append("第 %d 道题面缺比赛外链" % i)
    if "赛后题解" not in h:
        errs.append("缺「赛后题解」分节")
    sols = re.findall(r'<div class="challenge">', h)
    if len(sols) != 3:
        errs.append("题解卡应为 3 道（C/D/E），实际 %d" % len(sols))
    for i, d in enumerate(re.findall(r"<details\b[^>]*>(.*?)</details>", h, re.S), 1):
        if "<summary>" not in d:
            errs.append("第 %d 个 details 缺 summary" % i)
    for i, b in enumerate(re.findall(r"<pre[^>]*>(.*?)</pre>", h, re.S), 1):
        if "<code>" not in b:
            warns.append("第 %d 个 pre 没包 code" % i)
        if re.search(r"<(?![/a-zA-Z!])", b):
            errs.append("第 %d 个代码块有未转义 <" % i)
        if re.search(r"&(?!(amp|lt|gt|quot|#\d+|#x[0-9a-fA-F]+);)", b):
            errs.append("第 %d 个代码块有未转义 &" % i)
    if not re.search(r"<pre[^>]*>.*?#include.*?return.*?</pre>", h, re.S):
        errs.append("题解里没有完整程序（#include 到 return）")
    ids = re.findall(r'\sid="(b\d+)"', h)
    if len(ids) < 10:
        warns.append("锚点只有 %d 个，先跑 build.py" % len(ids))
    txt = re.sub(r"<pre.*?</pre>", " ", h, flags=re.S)
    txt = re.sub(r"<[^>]+>", " ", txt)
    cn = len(re.findall(r"[\u4e00-\u9fff]", txt))
    if cn < 3000:
        warns.append("中文仅 %d 字，题面翻译可能过薄" % cn)
    for bad in ("TODO", "FIXME", "这里写"):
        if bad in h:
            errs.append("疑似占位内容：%s" % bad)
    return errs, warns, cn


def main():
    files = sys.argv[1:] or ["vp1.html", "vp2.html", "vp3.html"]
    bad = 0
    for f in files:
        p = f if os.path.isabs(f) else os.path.join(ROOT, f)
        e, w, cn = check(p)
        if e:
            bad += 1
            print("FAIL", os.path.basename(p))
            for x in e:
                print("   x", x)
        else:
            print("OK  ", os.path.basename(p), "中文", cn)
        for x in w:
            print("   -", x)
    print("\n%d/%d 通过" % (len(files) - bad, len(files)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
