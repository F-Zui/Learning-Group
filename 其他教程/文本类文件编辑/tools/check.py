# -*- coding: utf-8 -*-
"""Markdown 教程单节自检。

用法:
    python tools/check.py                    # 检查 sections/ 全部
    python tools/check.py sections/6-2.html  # 只检查指定文件

在标准模板的结构检查之上，本课程额外检查：源码/渲染对照图、例题解答、
提示块标签、本地文件与页内锚点是否可达。
"""
import glob
import html as _html
import os
import re
import sys
from urllib.parse import unquote, urlsplit

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MIN_FIG, MIN_EX, MIN_EXS, MIN_THINK, MIN_CN = 2, 2, 3, 1, 600
TAGGED = ("def", "thm", "prf", "insight", "warn", "why", "note")


def strip_tags(h):
    return re.sub(r"<[^>]+>", " ", h)


def without_code(h):
    """去掉注释、脚本、样式、pre 与 code，只留下会被 Markdown/MathJax 看到的正文。"""
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    return re.sub(r"<(pre|code|script|style)\b[^>]*>.*?</\1>", "", h, flags=re.S | re.I)


def check(path):
    errs, warns = [], []
    if not os.path.exists(path):
        return ["文件不存在: %s" % path], []
    h = open(path, encoding="utf-8").read()

    m = re.search(r'data-sec="([\d.]+)"', h)
    if not m:
        errs.append("缺少 body data-sec")
    else:
        sid = m.group(1)
        if os.path.basename(path) != sid.replace(".", "-") + ".html":
            errs.append("文件名应为 %s.html" % sid.replace(".", "-"))
        if f"<title>{sid} " not in h:
            errs.append("<title> 应以「%s 」开头" % sid)

    for ref, tip in (("../assets/style.css", "公共样式表"), ("../assets/course.css", "课程样式表"),
                     ("../assets/app.js", "app.js"), ("../assets/theme.js", "theme.js"),
                     ("../assets/toc.js", "toc.js")):
        if ref not in h:
            errs.append("缺少%s引用：%s" % (tip, ref))

    if '<header class="sec-head">' not in h:
        errs.append('缺少 <header class="sec-head">')
    if 'class="lede"' not in h:
        errs.append("缺少 .lede 导语（右栏「本节」概述取它）")
    if '<div class="meta">' not in h:
        errs.append('缺少 <div class="meta"> 元信息')
    else:
        if "难度" not in h:
            warns.append("meta 里没有「难度」")
        if "关键词：" not in h:
            errs.append("meta 里没有「关键词」（全站检索的标签命中取它）")

    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    if len(h1) != 1:
        errs.append("h1 数量应为 1，实际 %d" % len(h1))
    h2 = re.findall(r'<h2[^>]*id="(s\d+)"[^>]*>', h)
    if len(h2) < 3:
        errs.append("h2 至少 3 个（知识展开 + 练习/小结，右栏大纲用），实际 %d" % len(h2))
    if len(set(h2)) != len(h2):
        errs.append("h2 id 有重复")
    nums = [int(x[1:]) for x in h2]
    if nums != list(range(1, len(nums) + 1)):
        errs.append("h2 的 id 必须 s1…sN 连续，实际 %s" % ", ".join(h2))

    figs = re.findall(r"<figure\b.*?</figure>", h, re.S)
    if len(figs) < MIN_FIG:
        errs.append("图不足：需要 >=%d，实际 %d" % (MIN_FIG, len(figs)))
    io = re.findall(r'<figure class="io">', h)
    if not io:
        errs.append('缺少 <figure class="io"> 源码/渲染对照图')
    for i, f in enumerate(figs, 1):
        cap = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", f, re.S)
        if not cap or len(strip_tags(cap.group(1)).strip()) < 8:
            errs.append("第 %d 幅图缺图注或图注过短（写清看图能对照出什么）" % i)

    for cls in TAGGED:
        for blk in re.findall(r'<div class="%s">(.*?)</div>' % cls, h, re.S):
            if 'class="tag"' not in blk:
                errs.append("有 .%s 缺少 <span class=\"tag\"> 标签" % cls)
                break

    n_ex = len(re.findall(r'<div class="ex">', h))
    if n_ex < MIN_EX:
        errs.append("例题不足：需要 >=%d，实际 %d" % (MIN_EX, n_ex))
    if len(re.findall(r'<div class="ex-h">', h)) < n_ex:
        errs.append("例题缺 .ex-h 标题行")
    if len(re.findall(r'class="sol"', h)) < n_ex:
        errs.append("每个例题都要有 .sol 解答")
    if not re.search(r"<pre\b", h) and "<code>" not in h:
        errs.append("教程节至少要有一处可复制的代码/源码示例")

    exs = re.findall(r'<ol class="exs">(.*?)</ol>', h, re.S)
    if not exs:
        errs.append('缺少 <ol class="exs"> 习题列表')
    else:
        lis = re.findall(r"<li[^>]*>(.*?)</li>", exs[0], re.S)
        if len(lis) < MIN_EXS:
            errs.append("习题不足：需要 >=%d，实际 %d" % (MIN_EXS, len(lis)))
        for i, li in enumerate(lis, 1):
            if 'class="idea"' not in li:
                errs.append("习题 %d 缺 .idea（思路）" % i)
            if 'class="ans"' not in li:
                errs.append("习题 %d 缺 .ans（答案）" % i)

    if len(re.findall(r'<div class="think">', h)) < MIN_THINK:
        errs.append("至少需要 %d 个思考点 .think" % MIN_THINK)
    if '<div class="tq">' not in h or '<div class="ta">' not in h:
        errs.append("思考点需要 .tq（问）与 .ta（引导）")
    if 'class="keybox"' not in h:
        errs.append("缺少 .keybox 小结（一页纸）")
    if 'class="kb-h"' not in h:
        errs.append(".keybox 缺 .kb-h 标题")

    for sm in re.findall(r"<summary[^>]*>(.*?)</summary>", h, re.S):
        if not strip_tags(sm).strip():
            errs.append("有空的 <summary>")

    # 公式只检查正文：pre/code 里展示的 LaTeX 源码不参与定界符配对
    vis = without_code(h)
    vis_no_escaped = re.sub(r"\\\$", "", vis)
    if len(re.findall(r"(?<!\\)\$\$", vis_no_escaped)) % 2:
        errs.append("$$ 定界符不成对（代码块外）")
    single = re.sub(r"\$\$.*?\$\$", "", vis_no_escaped, flags=re.S)
    if len(re.findall(r"(?<!\\)\$", single)) % 2:
        errs.append("$ 定界符不成对（代码块外）")
    for mm in re.finditer(r"\$\$(.+?)\$\$|(?<!\\)\$([^$\n]+?)\$", vis, re.S):
        body = mm.group(1) or mm.group(2) or ""
        if re.search(r"(?<![\\a-zA-Z])<(?![a-zA-Z/!])", body):
            errs.append("公式里有未转义的 < ：%s" % body[:48].replace("\n", " "))
        if re.search(r"(?<![\\a-zA-Z])>(?![a-zA-Z/])", body):
            errs.append("公式里有未转义的 > ：%s" % body[:48].replace("\n", " "))
        if re.search(r"&(?!(amp|lt|gt|#\d+|#x[0-9a-fA-F]+);)", body):
            errs.append("公式里的 & 要写成 &amp;（HTML 源码规则）：%s" % body[:48].replace("\n", " "))

    # 本地文件链接、图片与页内锚点。
    # 只在真正的 HTML 标记里查找；pre/code 里的源码示例即使写成 &lt;a href="..."&gt;
    # 经正则仍可能看似属性，不能拿来检查文件是否存在或 id 是否重复。
    markup_only = re.sub(r"<!--.*?-->|<(pre|code|script|style)\b[^>]*>.*?</\1>", "", h, flags=re.S | re.I)
    ids = set(re.findall(r'\bid="([^"]+)"', markup_only))
    for attr in ("href", "src"):
        for raw_u in re.findall(r'\b%s="([^"]+)"' % attr, markup_only):
            u = _html.unescape(raw_u)
            parts = urlsplit(u)
            if parts.scheme in ("http", "https", "mailto", "data", "javascript"):
                continue
            if not parts.path:
                if parts.fragment and unquote(parts.fragment) not in ids:
                    errs.append("页内锚点不存在: #%s" % unquote(parts.fragment))
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(path), unquote(parts.path)))
            if not os.path.exists(target):
                warns.append("本地%s目标不存在: %s" % ("链接" if attr == "href" else "图片", raw_u))
            if attr == "href" and parts.fragment and target.endswith(".html"):
                t = open(target, encoding="utf-8", errors="replace").read()
                if unquote(parts.fragment) not in set(re.findall(r'\bid="([^"]+)"', t)):
                    warns.append("跨页锚点可能不存在: %s" % raw_u)

    all_ids = re.findall(r'\bid="([^"]+)"', markup_only)
    dup = sorted({x for x in all_ids if all_ids.count(x) > 1})
    if dup:
        errs.append("id 重复：%s" % ", ".join(dup))

    prose = without_code(h)
    prose = re.sub(r"\$\$.*?\$\$|\$[^$]*\$", "", prose, flags=re.S)
    txt = strip_tags(prose)
    cn = len(re.findall(r"[\u4e00-\u9fff]", txt))
    if cn < MIN_CN:
        warns.append("正文汉字仅 %d，内容可能过薄（目标 >=%d）" % (cn, MIN_CN))
    return errs, warns


def main():
    args = sys.argv[1:]
    files = []
    for a in args:
        files.extend(glob.glob(a))
    if not files:
        files = sorted(glob.glob(os.path.join(ROOT, "sections", "*.html")))
    bad = 0
    for f in files:
        e, w = check(f)
        if e:
            bad += 1
            print("FAIL", os.path.basename(f))
            for x in e:
                print("   x", x)
        else:
            print("OK  ", os.path.basename(f))
        for x in w:
            print("   -", x)
    print("\n%d/%d 通过" % (len(files) - bad, len(files)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
