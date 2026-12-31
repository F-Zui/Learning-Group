# -*- coding: utf-8 -*-
"""Render the revision workbook from tools/data/problems/*.md.

The copied template's page scanner/build helpers live in tplbuild.py.  This
driver keeps the same static assets, anchors, sidebar, progress and search
index format, while generating only the translation/solution cards requested
for this workbook.
"""
import html
import json
import os
import re
import sys
from pathlib import Path

import markdown

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curriculum as C  # noqa: E402
import tplbuild as T  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "tools" / "data"
PROBLEMS = DATA / "problems"
ALLOW_MISSING = "--allow-missing" in sys.argv

# Only for sorting inside a chapter; cards display the source-native rating.
LUOGU_SORT = {2: 1000, 3: 1300, 4: 1600, 5: 1900, 6: 2200, 7: 2600, 8: 3000}

ALGO_TAGS = {x["title"]: x["href"] for x in json.loads(
    (DATA / "algo_tags.json").read_text(encoding="utf-8"))}


def esc(s):
    return html.escape(str(s), quote=True)


def parse_problem(path):
    text = path.read_text(encoding="utf-8").strip()
    parts = re.split(r"^@@([A-Z]+)\s*$", text, flags=re.M)
    if len(parts) < 5 or parts[0].strip():
        raise ValueError(f"bad delimiter format: {path}")
    sections = {}
    for i in range(1, len(parts), 2):
        sections[parts[i]] = parts[i + 1].strip("\n")
    for need in ("META", "TRANSLATION", "SOLUTION", "CODE"):
        if need not in sections:
            raise ValueError(f"{path.name}: missing @@{need}")
    meta = {}
    for line in sections["META"].splitlines():
        if not line.strip():
            continue
        if "=" not in line:
            raise ValueError(f"{path.name}: meta line without '=': {line!r}")
        k, v = line.split("=", 1)
        meta[k.strip()] = v.strip()
    for need in ("title_zh", "tag", "chapter"):
        if not meta.get(need):
            raise ValueError(f"{path.name}: missing meta {need}")
    if meta["chapter"] not in {"basics", "greedy", "math", "dp", "ds", "graph", "string", "hard"}:
        raise ValueError(f"{path.name}: invalid chapter {meta['chapter']}")
    if not sections["SOLUTION"].strip():
        raise ValueError(f"{path.name}: empty solution")
    if "#include" not in sections["CODE"] or "return 0" not in sections["CODE"]:
        raise ValueError(f"{path.name}: incomplete code")
    return meta, sections


MATH_RE = re.compile(r"\$\$.*?\$\$|(?<!\\)\$.+?(?<!\\)\$", re.S)


def render_md(src):
    """Markdown with math spans shielded from underscore/asterisk mangling."""
    store = []

    def hide(m):
        store.append(m.group(0))
        return "MATHPLACEHOLDER%04dX" % (len(store) - 1)

    shielded = MATH_RE.sub(hide, src)
    out = markdown.markdown(shielded, extensions=["extra", "sane_lists"])
    for i, value in enumerate(store):
        out = out.replace("MATHPLACEHOLDER%04dX" % i, value)
    return out


def diff_text(item, meta):
    if item["oj"] == "CF":
        if item.get("cf_rating"):
            return "CF %s" % item["cf_rating"], item["cf_rating"]
        guess = meta.get("cf_guess")
        if guess and str(guess).isdigit():
            return "CF ≈ %s" % guess, int(guess)
        return "CF 未定", 0
    if item["oj"] == "NC":
        return "牛客 · %s" % item.get("nc_level", "难度未定"), item.get("nc_sort", 0)
    raw = item.get("luogu_level_raw") or 0
    return "洛谷难度 %s" % raw, LUOGU_SORT.get(raw, 0)


def card(item, meta, sections):
    key = item["key"]
    diff, _rank = diff_text(item, meta)
    title_orig = item["title_original"]
    alias = ""
    if item.get("aliases"):
        alias = '<span class="meta-tag">同题：%s</span>' % esc(" / ".join(item["aliases"]))
    head = (
        '<section class="challenge problem-card" id="p-%s" data-key="%s">\n'
        '  <div class="problem-top"><span class="problem-id">%s</span>'
        '<span class="badge diff">%s</span><span class="meta-tag">前置：<a href="%s">%s</a></span>%s</div>\n'
        '  <h2 class="problem-title">%s <small>%s</small></h2>\n'
        '  <div class="problem-meta"><a href="%s" target="_blank" rel="noopener noreferrer">'
        '打开原题 ↗</a><span>%s</span><span class="meta-tag">来源：%s</span></div>\n'
    ) % (
        esc(key), esc(key), esc(item["display_id"]), esc(diff), esc(ALGO_TAGS.get(meta["tag"], "#")),
        esc(meta["tag"]), alias,
        esc(meta["title_zh"]), esc(title_orig) if item["language"] == "en" else "",
        esc(item["url"]), esc(item["contest"]), esc(item["contest"]),
    )
    if item["language"] == "zh" or not sections["TRANSLATION"].strip():
        trans = ('<div class="origin-note">中文原题，不重复贴题面；'
                 '请点击上方「打开原题」阅读。</div>')
    else:
        trans = ('<details class="translation" open><summary>题目翻译（中文）</summary>'
                 '<div class="dc">%s</div></details>') % render_md(sections["TRANSLATION"])
    solution = (
        '<details class="solution"><summary>查看题解：思路、正确性与复杂度</summary>'
        '<div class="dc solution-body">%s</div></details>'
    ) % render_md(sections["SOLUTION"])
    code = (
        '<details class="code-details"><summary>展开完整 C++17 代码</summary>'
        '<div class="dc"><div class="cap">完整代码</div><pre><code>%s</code></pre></div></details>'
    ) % esc(sections["CODE"])
    return head + trans + "\n" + solution + "\n" + code + "\n</section>\n"


def page_shell(it, cards, count, prev_it, next_it, cards_jump):
    total = sum(1 for _ in C.all_items())
    nxt = ('<a href="%02d.html">下一章：%s →</a>' % (next_it["id"], esc(next_it["title"]))
           if next_it else '<a class="disabled">已经是最后一章</a>')
    prv = ('<a href="%02d.html">← 上一章：%s</a>' % (prev_it["id"], esc(prev_it["title"]))
           if prev_it else '<a class="disabled">已经是第一章</a>')
    return """<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{no:02d} · {title} · {course}</title>
<meta name="description" content="{title}：本章 {count} 道题的中文题意与题解。">
<script src="assets/theme.js"></script>
<script>window.MathJax={{tex:{{inlineMath:[['$','$']],displayMath:[['$$','$$']],processEscapes:true}},svg:{{fontCache:'global',scale:0.98}},options:{{skipHtmlTags:['script','noscript','style','textarea','pre','code','svg']}}}};</script>
<script src="assets/mathjax/tex-svg.js" async></script>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/workbook.css">
</head><body data-lesson="{no}">
<div class="topbar"><div class="inner">
  <a href="index.html">← 目录</a><span class="spacer"></span>
  <span id="pageMark" class="page-mark">⭐</span>
  <span>第 {no} / {total} 章</span><span class="spacer"></span>
  <a href="index.html">全部 {total} 章</a>
  <button class="theme-btn" data-theme-toggle type="button" aria-label="切换深浅色" title="切换深浅色">◐</button>
</div></div>
<div class="wrap">
<h1>{no:02d} · {title}</h1>
<div class="sub">{level} · 本章 {count} 题。按难度从低到高排列；点开折叠区查看题解与完整代码。</div>
<div class="chapter-stats">本章共 <b>{count}</b> 题 ｜ 题解中的「前置」标签来自《深入学习》的前置知识模块索引，仅标最贴近的一个。</div>
<div class="chapter-index">{jump}</div>
{cards}
<div class="nav">{prv}{nxt}</div>
<footer>{footer}<br>根据公开题面与官方 editorial 整理；代码均为完整 C++17，交互题不按普通样例直接运行。</footer>
</div>
<script src="assets/toc.js"></script>
<script src="assets/app.js"></script>
<script src="assets/workbook.js"></script>
</body></html>
""".format(
        no=it["id"], title=esc(it["title"]), course=esc(C.MODULE["title"]), total=total,
        level=esc(it["level"]), count=count, jump="".join(
            '<a href="#p-%s"><span class="ci-id">%s</span>%s</a>' % (
                esc(k), esc(o["display_id"]), esc(t)) for k, o, t, _d in cards_jump),
        cards="".join(cards), prv=prv, nxt=nxt, footer=esc(C.MODULE["footer"]),
    )


def index_html(items_by_chapter, total, omitted_count, dup_count):
    parts = []
    for _g, it in C.all_items():
        parts.append(
            '<div class="toc-item" data-id="{i}" data-k="{keys}">'
            '<a class="no" href="{f}" style="min-width:34px">{no:02d}</a>'
            '<a class="nm" href="{f}"><span class="stars"></span> {title}</a>'
            '<span class="badge diff">{lv}</span>'
            '<span class="toc-ctl"><label title="勾上表示这一章已补完（⭐）">'
            '<input type="checkbox" data-role="learned" data-id="{i}">⭐</label></span></div>'.format(
                i=it["id"], f="%02d.html" % it["id"], no=it["id"], keys=esc(" ".join([it["title"]] + it.get("tags", []))),
                title=esc(it["title"]), lv=esc(it["level"])))
    chapter_blocks = []
    for _g, it in C.all_items():
        rows = []
        for item, meta, diff, _rank in items_by_chapter.get(it["id"], []):
            rows.append(
                '<div class="idx-row"><span class="rid">{id}</span>'
                '<a class="rtitle" href="{f}#p-{key}">{title}</a>'
                '<span class="badge diff">{diff}</span>'
                '<a class="rtag" href="{taghref}">{tag}</a>'
                '<a class="rgo" href="{f}#p-{key}">题解 →</a></div>'.format(
                    id=esc(item["display_id"]), f="%02d.html" % it["id"], key=esc(item["key"]),
                    title=esc(meta["title_zh"]), diff=esc(diff), tag=esc(meta["tag"]),
                    taghref=esc(ALGO_TAGS.get(meta["tag"], "#"))))
        chapter_blocks.append(
            '<div class="idx-chapter" id="idx-ch{id}"><h3><a href="{f}">{no:02d} · {title}</a></h3>'
            '<div class="idx-sub">{lv} · {count} 题</div>{rows}</div>'.format(
                id=it["id"], f="%02d.html" % it["id"], no=it["id"], title=esc(it["title"]),
                lv=esc(it["level"]), count=len(rows), rows="".join(rows)))
    return """<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>目录 · {title}</title>
<meta name="description" content="{sub}">
<script src="assets/theme.js"></script>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/workbook.css">
</head><body data-lesson="index">
<div class="topbar"><div class="inner">
  <a href="../../index.html">← 总目录</a><a href="../index.html">算法分区</a><span class="spacer"></span>
  <span id="pageMark" class="page-mark"></span>
  <span>全部 8 章 · {total} 题</span><span class="spacer"></span><a href="index.html">{title}</a>
  <button class="theme-btn" data-theme-toggle type="button" aria-label="切换深浅色" title="切换深浅色">◐</button>
</div></div>
<div class="wrap">
<h1>{hero}</h1><div class="sub">{sub}</div>
<div class="progressbox"><b>我的进度</b>　<span id="idxProg">读表中…</span><div class="bar"><i id="idxBar" style="width:0%"></i></div>
<div style="font-size:13px;color:#5b6577;margin-top:6px">每补完一章，在下面勾上 ⭐；进度保存在本机浏览器，刷新不丢。</div></div>
<div class="legend"><b>本册范围</b>　共 <b>{total}</b> 题：Codeforces <b>{ncf}</b> 题 · 洛谷 <b>{nlg}</b> 题 · 牛客 <b>{nnc}</b> 题。<br>
同一道题出现在两场列出的比赛中时只保留一张卡，并写明同题号；按来源难度略去 <b>{omitted}</b> 道入门题。</div>
<form id="srForm" class="sr-bar" autocomplete="off"><input id="q" class="toc-search" type="search" placeholder="输入关键词后按回车检索，如：动态规划 / 线段树 / 反悔贪心"><button type="submit" class="sr-go">检索</button><button type="button" id="qClear" class="sr-clear" hidden title="退出检索">×</button></form>
<div class="sr-tip">回车检索 · Esc 退出 · 标题命中排在前面；正文命中会显示所在章节与上下文，点击直接跳到关键字处并自动展开折叠区。</div>
<div id="srWrap" class="sr-wrap" hidden></div>
<div class="toc-group">按主要题型与难度划分 · 共 8 章</div><div class="toc-list">{parts}</div>
<div class="box tip"><div class="t">怎么用这份补题清单</div>
<p>① 先按章节顺序补，同章内由易到难；② 英文题先看「题目翻译」，洛谷/牛客中文原题直接点外链；③ 自己思考并实现后再展开题解，最后对照完整 C++17 代码；④ 每个卡片顶部的「前置」是从《深入学习》65 个前置知识模块索引里选出的最贴近标签，可回到对应课程复习。</p>
<p>题解默认折叠；顶部检索可用题目名、题号、算法或正文关键词定位。页面不依赖网络，题目外链与 MathJax 所需脚本都已放在本地。</p></div>
<h2 id="all-problems">全部题目清单</h2>
{chapter_blocks}
<div class="nav"><a href="../index.html">← 返回算法分区</a><a href="../../index.html">返回总目录 →</a></div>
<footer>{footer}</footer>
</div>
<script src="assets/toc.js"></script><script src="assets/app.js"></script>
<script src="assets/workbook.js"></script>
</body></html>
""".format(title=esc(C.MODULE["title"]), sub=esc(C.MODULE["heroSub"]), hero=esc(C.MODULE["heroTitle"]),
           total=total, ncf=sum(x[0]["oj"] == "CF" for arr in items_by_chapter.values() for x in arr),
           nlg=sum(x[0]["oj"] == "LG" for arr in items_by_chapter.values() for x in arr),
           nnc=sum(x[0]["oj"] == "NC" for arr in items_by_chapter.values() for x in arr),
           omitted=omitted_count, parts="".join(parts), chapter_blocks="".join(chapter_blocks),
           footer=esc(C.MODULE["footer"]))


def main():
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    by_key = {x["key"]: x for x in manifest}
    meta_all = {}
    missing = []
    for item in manifest:
        p = PROBLEMS / (item["key"] + ".md")
        if not p.exists():
            missing.append(item["key"])
            continue
        meta, sections = parse_problem(p)
        meta_all[item["key"]] = (meta, sections)
    if missing and not ALLOW_MISSING:
        raise SystemExit("缺少题目文件：%s" % ", ".join(missing))
    print("题目内容：%d / %d，缺少 %d" % (len(meta_all), len(manifest), len(missing)))

    by_chapter = {}
    for item in manifest:
        if item["key"] not in meta_all:
            continue
        meta, sections = meta_all[item["key"]]
        by_chapter.setdefault(meta["chapter"], []).append((item, meta, sections))
    id_by_code = {"basics": 1, "greedy": 2, "math": 3, "dp": 4, "ds": 5, "graph": 6, "string": 7, "hard": 8}
    chapter_list = []
    for _g, it in C.all_items():
        code = next(k for k, v in id_by_code.items() if v == it["id"])
        arr = by_chapter.get(code, [])
        arr.sort(key=lambda x: (diff_text(x[0], x[1])[1], x[0]["number"]))
        chapter_list.append((it, arr, code))

    docs = []
    for pos, (it, arr, code) in enumerate(chapter_list):
        cards = []
        cards_jump = []
        for item, meta, sections in arr:
            diff, _rank = diff_text(item, meta)
            cards.append(card(item, meta, sections))
            cards_jump.append((item["key"], item, meta["title_zh"], diff))
        prev_it = chapter_list[pos - 1][0] if pos > 0 else None
        next_it = chapter_list[pos + 1][0] if pos + 1 < len(chapter_list) else None
        raw = page_shell(it, cards, len(arr), prev_it, next_it, cards_jump)
        path = ROOT / ("%02d.html" % it["id"])
        path.write_text(raw, encoding="utf-8", newline="\n")
        blocks, headings, titles = T.build_page(str(path))
        docs.append(T.lesson_doc(it, blocks, headings))
        print("  %02d.html  %2d 题  blocks=%d 本节目录=%d" % (it["id"], len(arr), len(blocks), len(titles)))

    items_by_chapter = {it["id"]: [(item, meta, diff_text(item, meta)[0], diff_text(item, meta)[1])
                                    for item, meta, _sections in arr]
                        for it, arr, _code in chapter_list}
    try:
        omitted_count = len(json.loads((DATA / "omitted.json").read_text(encoding="utf-8")))
    except Exception:
        omitted_count = 0
    (ROOT / "assets" / "toc.js").write_text(T.toc_js(), encoding="utf-8", newline="\n")
    (ROOT / "assets" / "search-index.js").write_text(T.search_js(docs), encoding="utf-8", newline="\n")
    (ROOT / "index.html").write_text(index_html(items_by_chapter, len(meta_all), omitted_count, 0),
                                     encoding="utf-8", newline="\n")
    print("生成 %d 页 · toc.js / search-index.js / index.html" % len(docs))


if __name__ == "__main__":
    main()
