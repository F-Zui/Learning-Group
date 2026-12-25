# -*- coding: utf-8 -*-
"""深入学习 · 页面渲染器。

输入 tools/content/sNN.py 里的 SECTION / tools/vp/vpN.py 里的 VP，
输出课程根目录下的 NN.html / vpN.html。锚点、右侧本节目录、目录页与检索索引
仍然交给模板的 tools/build.py 统一生成。
"""
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diagrams  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, ".."))
SITE = "深入学习 · 算法竞赛专题"
TOTAL = 80

# 原始题面里的样例是「一份输入/输出可能有多组样例块」，页面和验证都以它为准。
_CORPUS_PATH = os.path.join(HERE, "data", "problems.json")
CORPUS = json.load(open(_CORPUS_PATH, encoding="utf-8")) if os.path.exists(_CORPUS_PATH) else {}

# ------------------------------------------------------------------ 转义与代码
def esc(s):
    return html.escape(str(s), quote=False)


def esc_code(s):
    """用于 <code> 内：先反转义一次，再统一转义，避免 &amp;gt; 双转义。"""
    t = html.unescape(str(s))
    return html.escape(t, quote=False)


def esc_attr(s):
    return html.escape(str(s), quote=True)


KEYWORDS = set("""alignas alignof and and_eq asm auto bitand bitor bool break case catch char
char8_t char16_t char32_t class compl concept const consteval constexpr constinit const_cast
continue co_await co_return co_yield decltype default delete do double dynamic_cast else enum
explicit export extern false float for friend goto if inline int long mutable namespace new
noexcept not not_eq nullptr operator or or_eq private protected public register reinterpret_cast
requires return short signed sizeof static static_assert static_cast struct switch template this
thread_local throw true try typedef typeid typename union unsigned using virtual void volatile
wchar_t while xor xor_eq size_t string vector map set queue stack pair priority_queue greater
less sort unique lower_bound upper_bound reverse max min abs sqrt printf scanf memset memcpy
fill swap push_back pop_back begin end size empty first second cin cout endl getline ios
sync_with_stdio tie INT_MAX LLONG_MAX""".split())


def hl(code):
    """极简 C++ 高亮：注释、字符串、字符、数字、关键字、Common 函数名。"""
    out = []
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if code.startswith("//", i):
            j = code.find("\n", i)
            j = n if j < 0 else j
            out.append('<span class="c">%s</span>' % esc(code[i:j]))
            i = j
            continue
        if code.startswith("/*", i):
            j = code.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append('<span class="c">%s</span>' % esc(code[i:j]))
            i = j
            continue
        if c in "\"'":
            q = c
            j = i + 1
            while j < n:
                if code[j] == "\\":
                    j += 2
                    continue
                if code[j] == q:
                    j += 1
                    break
                if code[j] == "\n":
                    break
                j += 1
            out.append('<span class="s">%s</span>' % esc(code[i:j]))
            i = j
            continue
        if c == "#" and (i == 0 or code[i - 1] == "\n"):
            j = code.find("\n", i)
            j = n if j < 0 else j
            out.append('<span class="k">%s</span>' % esc(code[i:j]))
            i = j
            continue
        if c.isdigit():
            j = i
            while j < n and (code[j].isalnum() or code[j] in "._'"):
                j += 1
            out.append('<span class="n">%s</span>' % esc(code[i:j]))
            i = j
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (code[j].isalnum() or code[j] == "_"):
                j += 1
            w = code[i:j]
            if w in KEYWORDS:
                out.append('<span class="k">%s</span>' % esc(w))
            elif j < n and code[j] == "(":
                out.append('<span class="f">%s</span>' % esc(w))
            else:
                out.append(esc(w))
            i = j
            continue
        out.append(esc(c))
        i += 1
    return "".join(out)


def code_block(code, caption=None):
    h = []
    if caption:
        h.append('<div class="cap">%s</div>' % esc(caption))
    h.append("<pre><code>%s</code></pre>" % hl(code.rstrip("\n")))
    return "".join(h)


# ------------------------------------------------------------------ 正文块
def render_blocks(blocks):
    out = []
    for b in blocks or []:
        if isinstance(b, str):
            out.append("<p>%s</p>" % b)
            continue
        k = b.get("kind")
        if k in ("p", "intro", "text"):
            out.append("<p>%s</p>" % b["text"])
        elif k == "quote":
            out.append('<div class="quote">%s</div>' % b["text"])
        elif k == "list":
            tag = "ol" if b.get("ordered") else "ul"
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % it for it in b["items"]), tag))
        elif k == "table":
            th = "".join("<th>%s</th>" % x for x in (b.get("head") or []))
            body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % x for x in row)
                           for row in b["rows"])
            out.append("<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (th, body))
        elif k == "note":
            lv = b.get("level", "info")
            lines = "".join("<p>%s</p>" % x for x in b.get("lines", []))
            out.append('<div class="box %s"><div class="t">%s</div>%s</div>'
                       % (lv, esc(b.get("title", "")), lines))
        elif k == "code":
            out.append(code_block(b["code"], b.get("caption")))
        elif k == "diagram":
            out.append(diagrams.build(b))
        elif k == "derive":
            out.append(render_derive(b))
        elif k == "walk":
            out.append(render_walk(b))
        else:
            out.append("<!-- unknown block %s -->" % esc(k))
    return "".join(out)


def _think_html(items, kind="derive"):
    if not items:
        return ""
    box = []
    for it in items:
        q, a = it[0], (it[1] if len(it) > 1 else "")
        box.append('<li><div class="tq">%s</div>'
                   '<details class="ta"><summary>想好了？点开核对思路与解析</summary>'
                   '<div class="dc">%s</div></details></li>' % (q, a))
    cls = "wthink" if kind == "walk" else "dthink"
    label = "追问 · 落到代码上再想一遍" if kind == "walk" else "追问 · 把这一步想透"
    return ('<div class="%s"><div class="dtk">%s</div><ol>%s</ol></div>'
            % (cls, label, "".join(box)))


def render_derive(b):
    head = ('<div class="derive"><div class="derive-h">'
            '<span class="dk">推导</span><b class="dtl">%s</b>%s<span class="dsub">%s</span></div>'
            % (esc(b.get("title", "")),
               ('<span class="dcover">%s</span>' % esc(b["cover"])) if b.get("cover") else "",
               esc(b.get("sub", ""))))
    q = '<div class="derive-q"><b>问题</b>%s</div>' % render_blocks(b.get("problem"))
    steps = []
    for i, item in enumerate(b.get("steps") or [], 1):
        h, body = item[0], item[1]
        chk = item[2] if len(item) > 2 else None
        s = ('<div class="dstep"><div class="dh"><span class="dnum">%d</span>'
             '<span class="dt">%s</span></div>%s' % (i, esc(h), render_blocks(body)))
        if chk:
            s += '<div class="dcheck"><b>验证 / 关键</b>%s</div>' % render_blocks(chk)
        steps.append(s + "</div>")
    end = '<div class="derive-end"><b>于是我们得到：</b>%s</div>' % render_blocks(b.get("end"))
    return head + q + "".join(steps) + end + _think_html(b.get("think"), "derive") + "</div>"


def render_walk(b):
    head = ('<div class="walk"><div class="walk-h">'
            '<span class="wk">方法落地</span><b class="wtl">%s</b>%s</div>'
            % (esc(b.get("title", "")),
               ('<span class="cover">%s</span>' % esc(b["cover"])) if b.get("cover") else ""))
    req = '<div class="walk-req"><b>需求</b>%s</div>' % render_blocks(b.get("req"))
    steps = []
    for i, item in enumerate(b.get("steps") or [], 1):
        h, body = item[0], item[1]
        why = item[2] if len(item) > 2 else None
        s = ('<div class="walk-step"><div class="ws-h"><span class="ws-n">%d</span>%s</div>%s'
             % (i, esc(h), render_blocks(body)))
        if why:
            s += '<div class="ws-why"><b>为什么</b>%s</div>' % render_blocks(why)
        steps.append(s + "</div>")
    tags = "".join('<span>%s</span>' % esc(t) for t in (b.get("tags") or []))
    oi = ('<div class="walk-oi"><b>竞赛用法</b>%s%s</div>'
          % (render_blocks(b.get("oi")), ('<div class="tags">%s</div>' % tags) if tags else ""))
    return head + req + "".join(steps) + oi + _think_html(b.get("think"), "walk") + "</div>"


# ------------------------------------------------------------------ 例题卡
def _samples_for(pid):
    d = CORPUS.get(str(pid))
    if d and d.get("samples"):
        return d["samples"]
    return None


def _sample_html(p, pid):
    samples = _samples_for(pid) or p.get("samples")
    if not samples:
        samples = [{"input": p.get("sample_in", ""), "output": p.get("sample_out", "")}]
    out = []
    for i, s in enumerate(samples):
        label = "样例" if len(samples) == 1 else "样例 %d" % (i + 1)
        txt = "输入：\n%s\n\n输出：\n%s" % (s.get("input", ""), s.get("output", ""))
        if i == 0 and (p.get("sample_note") or p.get("note")):
            txt += "\n\n" + (p.get("sample_note") or p["note"])
        out.append('<div class="cap">%s</div><div class="csample">%s</div>'
                   % (label, esc(txt)))
    return "".join(out)


def _fmt_inline(s):
    """安全渲染前置知识模块中的极简行内标记（**加粗** 与 `代码`）。"""
    import re as _re
    t = esc(s)
    t = _re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = _re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t


def render_algo_module(key, mod):
    """渲染独立的前置算法知识模块（仅在该算法全课首次出现时调用一次）。"""
    feats = "".join("<li>%s</li>" % _fmt_inline(x) for x in mod.get("features") or [])
    steps = "".join("<li>%s</li>" % _fmt_inline(x) for x in mod.get("approach") or [])
    tpl = ""
    if mod.get("template"):
        tpl = ('<div class="algo-sec"><div class="algo-st">核心骨架</div>%s</div>'
               % code_block(mod["template"]))
    pits = ""
    if mod.get("pitfalls"):
        pits = ('<div class="algo-sec algo-pit"><div class="algo-st">常见坑点</div><ul>%s</ul></div>'
                % "".join("<li>%s</li>" % _fmt_inline(x) for x in mod["pitfalls"]))
    return (
        '<div class="algo-mod" id="algo-{key}">'
        '<div class="algo-h">'
        '<span class="ak">前置知识</span>'
        '<b class="amt">{title}</b>'
        '<span class="acat">{cat}</span>'
        '<span class="anew">首次出现</span>'
        '</div>'
        '<div class="algo-body">'
        '<div class="algo-sec"><div class="algo-st">题型特征（什么时候想到它）</div><ul>{feats}</ul></div>'
        '<div class="algo-sec"><div class="algo-st">解题思路</div><ol>{steps}</ol></div>'
        '{tpl}{pits}'
        '</div></div>'
    ).format(
        key=esc_attr(key),
        title=esc(mod["title"]),
        cat=esc(mod["cat"]),
        feats=feats,
        steps=steps,
        tpl=tpl,
        pits=pits,
    )


def _algo_chips(refs):
    if not refs:
        return ""
    chips = []
    for r in refs:
        if r["is_new"]:
            chips.append('<a class="pchip new" href="%s" title="见本题上方的前置知识模块">%s · 本题前已讲</a>'
                         % (esc_attr(r["href"]), esc(r["title"])))
        else:
            chips.append('<a class="pchip seen" href="%s" title="点击跳转到首次出现位置">%s（见 %02d 节）</a>'
                         % (esc_attr(r["href"]), esc(r["title"]), r["first_sid"]))
    return '<div class="prereq-row"><span class="plab">所需知识：</span>%s</div>' % "".join(chips)


def render_problem(p, idx, label="例题"):
    h = []
    h.append('<div class="challenge" id="prob-%d">' % idx)
    h.append('<div class="ct">%s %d · %s</div>' % (label, idx, esc(p["name"])))
    h.append('<div class="ph" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">'
             '<span class="oi ochip">%s %s</span>'
             '<span class="badge diff">%s</span>'
             '<a href="%s" target="_blank" rel="noopener">去 %s 做这题 ↗</a></div>'
             % (esc(p.get("oj", "CF")), esc(p["pid"]), esc(str(p["rating"])),
                esc_attr(p["link"]), esc(p.get("oj", "CF"))))
    h.append(_algo_chips(p.get("algo_refs")))
    h.append('<div class="st">%s</div>' % render_blocks(p["statement"]))
    h.append(_sample_html(p, p["pid"]))
    if p.get("hint"):
        h.append('<div class="hintbox"><div class="ht">先只看提示（不剧透做法）</div>%s</div>'
                 % "".join("<p>%s</p>" % x for x in p["hint"]))
    idea = render_blocks(p.get("idea"))
    if p.get("diagram"):
        idea += diagrams.build(p["diagram"])
    h.append('<details><summary>想好了？点开完整思路</summary><div class="dc">%s</div></details>' % idea)
    inner = [code_block(p["code"], "参考代码（C++17）")]
    if p.get("explain"):
        rows = "".join("<tr><td><code>%s</code></td><td>%s</td></tr>"
                       % (esc_code(a), t) for a, t in p["explain"])
        inner.append('<div class="cap">关键片段拆解</div><table class="lines">'
                     '<thead><tr><th>片段</th><th>作用 / 为什么</th></tr></thead>'
                     '<tbody>%s</tbody></table>' % rows)
    if p.get("pitfalls"):
        inner.append('<div class="box warn"><div class="t">这题最容易错的地方</div><ul>%s</ul></div>'
                     % "".join("<li>%s</li>" % x for x in p["pitfalls"]))
    h.append('<details><summary>还是不会？点开代码与拆解</summary><div class="dc">%s</div></details>'
             % "".join(inner))
    h.append("</div>")
    return "".join(h)


# ------------------------------------------------------------------ 页面模板
def page_shell(title, desc, body, data_lesson, topbar_right, nav="", extra="",
               show_mark="⭐"):
    return """<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<script src="assets/theme.js"></script>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/deep.css">
</head><body data-lesson="{lid}">
<div class="topbar"><div class="inner">
  <a href="index.html">← 目录</a>
  <span class="spacer"></span>
  <span id="pageMark" class="page-mark">{mark}</span>
  <span>{right}</span>
  <span class="spacer"></span>
  <a href="index.html">全部 {total} 节</a>
  <button class="theme-btn" data-theme-toggle type="button" aria-label="切换深浅色" title="切换深浅色">◐</button>
</div></div>
<div class="wrap">
{body}
{nav}
<footer>{footer}<br>
题目版权归 Codeforces 及各命题方所有；本页为学习用途的中文译述与原创题解。</footer>
</div>
{extra}<script src="assets/toc.js"></script>
<script src="assets/app.js"></script>
<script src="assets/deep.js"></script>
</body></html>
""".format(title=esc(title), desc=esc_attr(desc), lid=data_lesson,
           right=topbar_right, total=TOTAL, body=body, nav=nav,
           footer=esc("深入学习 · 算法竞赛专题 · 由 tools/gen.py 生成"),
           extra=extra, mark=show_mark)


def render_section(s):
    lid = s["id"]
    prev_l = lid - 1 if lid > 1 else None
    next_l = lid + 1 if lid < TOTAL else None
    nav = []
    nav.append('<a href="%02d.html">← %02d %s</a>' % (prev_l, prev_l, "上一节")
               if prev_l else '<a class="disabled">← 已经是第一节</a>')
    nav.append('<a href="%02d.html">%02d %s →</a>' % (next_l, next_l, "下一节")
               if next_l else '<a class="disabled">已经是最后一节 →</a>')

    new_cnt = s.get("new_mod_count", 0)
    mod_badge = ('<span>新增 %d 个前置知识</span>' % new_cnt) if new_cnt else '<span>复习巩固（无新前置模块）</span>'

    body = []
    body.append('<h1>%02d · %s</h1>' % (lid, esc(s["title"])))
    body.append('<div class="sub">%s</div>' % esc(s["summary"]))
    body.append('<div class="meta"><span class="badge diff">%s</span>'
                '<span>预计 %d 分钟</span><span>%d 道真题</span>%s<span>%s</span></div>'
                % (esc(s["level"]), s.get("minutes", 120), len(s["problems"]),
                   mod_badge, esc(s.get("topic", ""))))

    # 紧凑的本节题目总览（仅列题号、难度与前置知识链接，不铺陈重复模板文字）
    rows = []
    for i, p in enumerate(s["problems"], 1):
        label = "挑战" if (i == len(s["problems"]) and len(s["problems"]) >= 3) else "例题"
        algo_links = "、".join(
            '<a href="%s">%s%s</a>' % (
                esc_attr(r["href"]),
                esc(r["title"]),
                " <em>（新）</em>" if r["is_new"] else "（%02d 节）" % r["first_sid"],
            )
            for r in (p.get("algo_refs") or [])
        )
        rows.append(
            '<tr><td><a href="#prob-%d">%s %d · %s</a></td>'
            '<td><span class="oi">%s</span> <span class="badge diff">%s</span></td>'
            '<td>%s</td></tr>'
            % (i, label, i, esc(p["name"]), esc(p["pid"]), esc(str(p["rating"])), algo_links)
        )
    body.append(
        '<div class="sec-overview">'
        '<div class="so-h">本节题目与前置知识一览</div>'
        '<table><thead><tr><th>题目</th><th>题号 / 难度</th><th>所需算法（点击直达）</th></tr></thead>'
        '<tbody>%s</tbody></table></div>' % "".join(rows)
    )

    # 逐题输出：若本题所需算法此前从未出现过，先在本题之前渲染独立的前置知识模块
    for i, p in enumerate(s["problems"], 1):
        for key, mod in (p.get("new_algos") or []):
            body.append(render_algo_module(key, mod))
        label = "挑战" if (i == len(s["problems"]) and len(s["problems"]) >= 3) else "例题"
        body.append(render_problem(p, i, label))

    # VP 提示：三个学习阶段结束时各一场
    if lid in (20, 45, 80):
        vp = {20: ("vp1.html", "VP 1 · Codeforces Round 987 (Div. 2)"),
              45: ("vp2.html", "VP 2 · Codeforces Round 976 (Div. 2)"),
              80: ("vp3.html", "VP 3 · Codeforces Round 986 (Div. 2)")}[lid]
        body.append('<div class="box tip"><div class="t">阶段测验 · 该打一场 VP 了</div>'
                    '<p>这一章结束，去 <a href="%s"><b>%s</b></a> 打一场限时 VP：'
                    '题面已经译成中文，先别看题解。做完再回来对答案。</p></div>' % (vp[0], vp[1]))

    nav_html = '<div class="nav">%s</div>' % "".join(nav)
    return page_shell("%02d · %s · %s" % (lid, s["title"], SITE), s["summary"],
                      "".join(body), lid, "第 %d / %d 节" % (lid, TOTAL), nav_html)


# ------------------------------------------------------------------ VP 页
def _vp_prob_card(p, cid):
    h = ['<div class="prob"><div class="ph" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">'
         '<span class="pn">%s · %s</span><span class="oi">CF %d%s</span>'
         '<span class="badge diff">%s</span>'
         '<a href="%s" target="_blank" rel="noopener">原题 ↗</a></div>'
         % (esc(p["letter"]), esc(p["name"]), cid, esc(p["letter"]), esc(str(p["rating"])),
            esc_attr(p["link"]))]
    h.append('<div class="st">%s</div>' % render_blocks(p["statement"]))
    h.append(_sample_html(p, "%d%s" % (cid, p["letter"])))
    h.append("</div>")
    return "".join(h)


def render_vp(vp):
    body = []
    body.append('<h1>%s</h1>' % esc(vp["title"]))
    body.append('<div class="sub">%s</div>' % vp["intro"])
    body.append('<div class="meta"><span class="badge diff">%s</span>'
                '<span>%s</span><span>%s</span>'
                '<a href="%s" target="_blank" rel="noopener">打开 Codeforces 比赛页 ↗</a></div>'
                % (esc(vp["level"]), esc(vp["duration"]), esc(vp["start"]), esc_attr(vp["url"])))
    body.append('<div class="box info"><div class="t">怎么打这场 VP</div><ul>'
                '<li>打开 <a href="%s" target="_blank" rel="noopener">比赛页</a>，点 '
                '<b>Virtual participation</b>，按原时长开始；</li>'
                '<li>下面五道题是完整中文题面，<b>没有题解</b>；先自己写，别往下翻；</li>'
                '<li>打完（或到时间）再拉到页面底部的「赛后题解」，按题号对答案；</li>'
                '<li>低于普及难度的 A/B 不提供题解——它们的作用是热身，不是本次训练目标。</li>'
                '</ul></div>' % esc_attr(vp["url"]))
    if vp.get("note"):
        body.append('<div class="box tip"><div class="t">说明</div><p>%s</p></div>' % vp["note"])

    body.append('<h2>题面 · 限时 VP 时只看这里</h2>')
    for p in vp["problems"]:
        body.append(_vp_prob_card(p, vp["contest_id"]))

    body.append('<h2>赛后题解 · 打完再往下翻</h2>')
    body.append('<div class="box tip"><div class="t">题解使用方式</div>'
                '<p>先自己复盘：哪一步没想到？再看题解里的「为什么」。'
                '代码只保留一份能直接提交的完整程序，关键片段另有拆解表。</p></div>')
    for s in vp["solutions"]:
        h = ['<div class="challenge"><div class="ct">%s · %s · 题解</div>'
             % (esc(s["letter"]), esc(s["name"]))]
        h.append('<div class="ph" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">'
                 '<span class="oi ochip">CF %d%s</span><span class="badge diff">%s</span></div>'
                 % (vp["contest_id"], esc(s["letter"]), esc(str(s["rating"]))))
        idea = render_blocks(s["idea"])
        if s.get("diagram"):
            idea += diagrams.build(s["diagram"])
        h.append('<details><summary>点开题解：思路 + 代码</summary><div class="dc">%s'
                 % idea)
        h.append(code_block(s["code"], "参考代码（C++17）"))
        if s.get("explain"):
            rows = "".join("<tr><td><code>%s</code></td><td>%s</td></tr>"
                           % (esc_code(a), t) for a, t in s["explain"])
            h.append('<div class="cap">关键片段拆解</div><table class="lines">'
                     '<thead><tr><th>片段</th><th>作用 / 为什么</th></tr></thead>'
                     '<tbody>%s</tbody></table>' % rows)
        if s.get("pitfalls"):
            h.append('<div class="box warn"><div class="t">这题最容易错的地方</div><ul>%s</ul></div>'
                     % "".join("<li>%s</li>" % x for x in s["pitfalls"]))
        h.append('</div></details></div>')
        body.append("".join(h))

    nav = '<div class="nav"><a href="index.html">← 回目录</a><a href="index.html">下一场 VP →</a></div>'
    # 注意：VP 页的 data-lesson 不带数字，避免侧栏把它当普通节。
    return page_shell("%s · %s" % (vp["title"], SITE), vp["intro"],
                      "".join(body), "vp%d" % vp["contest_id"], "比赛题解", nav)
