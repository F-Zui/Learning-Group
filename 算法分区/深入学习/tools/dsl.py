# -*- coding: utf-8 -*-
"""深入学习 · 内容 DSL。

写一节内容只需要 import 本文件里的短函数，返回 dict 交给 tools/gen.py 渲染。
所有 `text` 字段都按 **HTML 片段** 处理（和算竞教程一致）：
  · 普通文字直接写；
  · 行内代码写 <code>...</code>；
  · 数学符号直接写 Unicode（O(n log n)、2³¹−1）；
  · 代码块请用 C(...)，不要手写 <pre>，否则转义容易出错。

最短示例：

    from dsl import *
    SECTION = LESSON(
        id=1, title="前缀和与差分", level="CF1500–1700",
        summary="...", minutes=150, tags=["前缀和", "差分"],
        intro=[P("这一节练什么...")],
        derives=[DERIVE("...", [P("...")], [("第一步", [P("...")], [P("...")])], [P("...")])],
        walk=WALK("...", [P("...")], [("...", [C("...")], [P("...")])], [P("...")], tags=["..."]),
        problems=[PROB(name="...", pid="1398C", rating=1600, ...)],
        warn=["..."], math=MATH("...", [P("...")]), reproduce=["..."],
        think=[("问题", "结论 / 理由 / 常见错路")],
    )
"""


# ------------------------------------------------------------------ 正文块
def P(text):
    """段落，text 可含行内 HTML。"""
    return {"kind": "p", "text": text}


def Q(text):
    """绿色左边框的一句话结论。"""
    return {"kind": "quote", "text": text}


def L(items, ordered=False):
    """列表；items 里每项可含行内 HTML。"""
    return {"kind": "list", "ordered": ordered, "items": list(items)}


def T(head, rows):
    """表格。rows 的每个单元格可含行内 HTML。"""
    return {"kind": "table", "head": list(head), "rows": [list(r) for r in rows]}


def NOTE(level, title, lines):
    """提示盒：level = tip / warn / ok / info。"""
    return {"kind": "note", "level": level, "title": title, "lines": list(lines)}


TIP = lambda title, lines: NOTE("tip", title, lines)
WARN = lambda title, lines: NOTE("warn", title, lines)
OK = lambda title, lines: NOTE("ok", title, lines)
INFO = lambda title, lines: NOTE("info", title, lines)


def C(code, caption=None):
    """代码块（自动转义 + 语法高亮）。code 用 r'''...''' 写，保留换行。"""
    return {"kind": "code", "code": code, "caption": caption}


def DIAG(kind, cap="", **kw):
    """图解。kind:
        flow   items=[str | {"c":代码,"t":说明} | {"q":判断,"yes":...,"no":...}]
        steps  items=["阶段1", ...]
        array  cells=[...], idx=True/False, hl=[下标], marks={下标:"l"}, note=""
        matrix rows=[[...]], head_row=[...], head_col=[...], hl=[(i,j)], offset=[...], note=""
        tree   root={"t":"...","kids":[...]}
        btree  root={"t":"[1,9]","cells":["1",...],"kids":[...]}   (SVG，真二叉树)
        mtree  root={"t":"ab","e":"b","kids":[...]}                (SVG，多叉树)
        stack  items=[...], top=下标, hl=[...]
        queue  items=[...], head=0, tail=...
        rangebars n=8, items=[("t[1]",1,1,"a1"), ...]
        compare left=("标题",[..]), right=("标题",[..])
    """
    d = {"kind": "diagram", "dtype": kind, "cap": cap}
    d.update(kw)
    return d


# ------------------------------------------------------------------ 两种卡
def DERIVE(title, problem, steps, end, sub="需求 → 尝试 → 验证 → 定理",
           cover="", think=None):
    """推导卡：问题 → 尝试 → 验证 → 落结论。

    problem : [blocks] 现在遇到什么困难
    steps   : [(小标题, [blocks], [验证 blocks] 或 None), ...]  2~4 步
    end     : [blocks] 「于是我们得到……」
    think   : [(问题, 解析), ...] 可省略，但整节合计要 ≥3 道
    """
    return {"kind": "derive", "title": title, "problem": problem,
            "steps": steps, "end": end, "sub": sub, "cover": cover,
            "think": think or []}


def WALK(title, req, steps, oi, cover="", tags=None, think=None):
    """方法落地卡：玩具数据 → 拆步（每步代码 + 为什么）→ 竞赛用法。

    req   : [blocks] 需求（一段能手算的玩具数据；末尾用 <a href=...> 指到本节题单）
    steps : [(小标题, [blocks], [为什么 blocks]), ...]  3~5 步，最后一步放完整程序
    oi    : [blocks] 竞赛用法：识别信号 / 复杂度 / 坑
    tags  : 2~4 个短标签
    think : [(问题, 解析), ...]
    """
    return {"kind": "walk", "title": title, "req": req, "steps": steps,
            "oi": oi, "cover": cover, "tags": tags or [], "think": think or []}


# ------------------------------------------------------------------ 题目与整节
def PROB(name, pid, rating, link, statement, hint, idea, code,
         explain=None, diagram=None, pitfalls=None, sample_in="", sample_out="",
         oj="CF", sample_note=""):
    """一道例题。题面与样例先展示，思路 / 代码 / 图全部折叠。

    statement : [blocks] 中文题意 + 输入输出格式 + 数据范围
    hint      : str 或 [str] 先只看这里，不剧透做法
    idea      : [blocks] 完整思路，重点写「为什么」
    code      : 完整可编译 C++17（从 #include 到 return 0;）
    explain   : [(代码片段, 含义与理由), ...]
    diagram   : DIAG(...) 或 None；放在「思路」折叠里
    pitfalls  : [str] 这题最容易错的地方
    """
    if isinstance(hint, str):
        hint = [hint]
    return {"kind": "problem", "name": name, "pid": pid, "rating": rating,
            "link": link, "statement": statement, "hint": hint, "idea": idea,
            "code": code, "explain": explain or [], "diagram": diagram,
            "pitfalls": pitfalls or [], "sample_in": sample_in,
            "sample_out": sample_out, "oj": oj, "sample_note": sample_note}


def MATH(title, blocks):
    return {"title": title, "body": blocks}


def LESSON(id, title, level, summary, minutes, tags, intro, derives, walk,
           problems, warn, math, reproduce, think, refs=None):
    """一整节。intro 会渲染成开头的「本节训练目标」信息盒。"""
    return {"id": id, "title": title, "level": level, "summary": summary,
            "minutes": minutes, "tags": tags, "intro": intro,
            "derives": derives, "walk": walk, "problems": problems,
            "warn": warn, "math": math, "reproduce": reproduce,
            "think": think, "refs": refs or []}


# ------------------------------------------------------------------ VP 页
def VP_PROB(letter, name, rating, link, statement, sample_in="", sample_out="",
            note=""):
    """VP 页的题面（不带题解）。"""
    return {"letter": letter, "name": name, "rating": rating, "link": link,
            "statement": statement, "sample_in": sample_in,
            "sample_out": sample_out, "note": note}


def VP_SOL(letter, name, rating, idea, code, explain=None, diagram=None,
           pitfalls=None):
    """VP 页的赛后题解。"""
    return {"letter": letter, "name": name, "rating": rating, "idea": idea,
            "code": code, "explain": explain or [], "diagram": diagram,
            "pitfalls": pitfalls or []}


def VP(contest_id, title, url, start, duration, level, intro, problems,
       solutions, note=""):
    return {"contest_id": contest_id, "title": title, "url": url,
            "start": start, "duration": duration, "level": level,
            "intro": intro, "problems": problems, "solutions": solutions,
            "note": note}
