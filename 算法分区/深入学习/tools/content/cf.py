# -*- coding: utf-8 -*-
"""80 节 CF 难度分章课程的内容编译器。

数据链：
  tools/cf/plan.json          80 节 / 320 题
  tools/cf/bank.json          题面 / 样例 / official tests / editorial
  tools/cf/solutions/sXX.json 中文题意 / 思路 / C++17
  tools/cf/topics.py          每类主题的 2 推导 + 1 落地卡

页面由 tools/gen.py 渲染，build.py 注入锚点/本节目录。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
CF = os.path.join(TOOLS, "cf")
sys.path.insert(0, TOOLS)
sys.path.insert(0, CF)
import dsl as D  # noqa: E402
import topics as TOPIC  # noqa: E402

PLAN = json.load(open(os.path.join(CF, "plan.json"), encoding="utf-8"))
BANK = json.load(open(os.path.join(CF, "bank_slim.json"), encoding="utf-8"))
PLAN_BY_ID = {x["id"]: x for x in PLAN}


def _plain(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(s))).strip()


def _unwrap(s):
    s = str(s).strip()
    s = re.sub(r"^<p[^>]*>", "", s)
    s = re.sub(r"</p>$", "", s)
    return s


def _load_sol(sid):
    path = os.path.join(CF, "solutions", "s%02d.json" % sid)
    if not os.path.exists(path):
        raise FileNotFoundError("还缺 %s" % path)
    return json.load(open(path, encoding="utf-8"))


def _make_problem(pid, sol):
    b = BANK[pid]
    idea = [D.P(_unwrap(x)) for x in sol.get("idea", [])]
    if not idea:
        idea = [D.P("先读题，再对照 editorial 自己推一遍。")]
    items = [_plain(x) for x in sol.get("idea", [])][:4]
    if len(items) < 2:
        items = ["读题：圈出数据范围与操作", "定方法：找可合并的转化",
                 "写代码：先暴力后优化", "对拍：小数据验证"]
    diagram = D.DIAG("steps", cap="这题的思路骨架", items=[x[:56] for x in items])
    p = D.PROB(
        name=sol.get("name_zh") or b["title"],
        pid=pid,
        rating=b["rating"],
        link=b["link"],
        statement=[D.P(_unwrap(x)) for x in sol.get("zh", [])] or [D.P("见原题链接。")],
        hint=sol.get("hint", ["先自己推一遍。"]),
        idea=idea,
        code=sol.get("code", ""),
        explain=sol.get("explain", []),
        diagram=diagram,
        pitfalls=sol.get("pitfalls", []),
        sample_in=b["examples"][0]["input"] if b.get("examples") else "",
        sample_out=b["examples"][0]["output"] if b.get("examples") else "",
        oj="CF",
    )
    p["samples"] = [{"input": e["input"], "output": e["output"]} for e in b.get("examples", [])]
    if pid == "1776/G":
        p["sample_note"] = ("本题输出不唯一：样例给的是合法值 2；代码按题解给出另一个合法值 3。"
                            "验证脚本对本题只编译运行，不逐字节比较。")
    return p


def _short_idea(s, n=88):
    s = _plain(s)
    m = re.match(r"(.{8,}?[。！？])", s)
    if m:
        s = m.group(1)
    return s[:n] + ("…" if len(s) > n else "")


def _section_think(sec, problems, by_id):
    """本组四题的专属追问：直接引用每题的中文思路第一句。"""
    lines = []
    for p in problems:
        s = by_id.get(p["pid"], {})
        idea = s.get("idea") or []
        first = _short_idea(idea[0]) if idea else "先读题，把对象和操作各写一行。"
        lines.append("<b>%s</b>（%s，%s）：%s"
                     % (p["name"], p["pid"], p["rating"], first))
    a1 = "<br>".join(lines)

    hard = max(enumerate(problems), key=lambda x: (x[1]["rating"], x[0]))[1]
    hs = by_id.get(hard["pid"], {})
    hard_idea = _short_idea((hs.get("idea") or ["先复现关键转化。"])[0])
    a2 = ("选 <b>%s</b>（%s，%s）：它是本组 rating 最高的一题（或并列里最后一道），转化最综合。"
          "二刷先不看题解，重点复现「%s」。" % (hard["name"], hard["pid"], hard["rating"], hard_idea))

    easy = min(enumerate(problems), key=lambda x: (x[1]["rating"], x[0]))[1]
    a3 = ("先开 <b>%s</b>（%s，%s）：同档里它排在前面/最低档，先拿分、建立手感；"
          "读完 10 分钟没思路就先跳，别在一题上耗死。"
          % (easy["name"], easy["pid"], easy["rating"]))
    return [
        ("本组四题各自的第一反应是什么？", a1),
        ("哪一道最值得二刷？为什么？", a2),
        ("比赛里先开哪一道？", a3),
    ]


def get_section(i):
    sec = PLAN_BY_ID.get(i)
    if not sec:
        raise KeyError("no CF section %s" % i)
    sol = _load_sol(i)
    by_id = {x["id"]: x for x in sol.get("problems", [])}
    problems = []
    for pid in sec["problems"]:
        if pid not in by_id:
            raise ValueError("第 %d 节缺少 %s 的题解" % (i, pid))
        problems.append(_make_problem(pid, by_id[pid]))

    t = TOPIC.TOPICS.get(sec["topic"]) or TOPIC.TOPICS["综合训练"]
    cards = TOPIC.blocks(sec["topic"], sec["level"])
    cards["walk"]["req"].append(
        D.P('本组真题：<a href="%s" target="_blank" rel="noopener">%s</a>（%s）'
            % (problems[0]["link"], problems[0]["pid"], problems[0]["name"])))
    links = []
    for p in problems:
        links.append("%s · <a href=\"%s\" target=\"_blank\" rel=\"noopener\">%s</a>（%s）"
                     % (p["name"], p["link"], p["pid"], p["rating"]))
    intro = [
        D.P("本章是 <b>%s</b>。这一节 4 道题都落在这一档，练的是同一种难度下的"
            "识别与转化，而不是背某个模板。" % sec["level"]),
        D.P("本组四题：%s。" % "；".join(links)),
        D.P("先读题，卡住 20 分钟再看提示；提示不够再点开思路。每道题都给出了"
            "完整 C++17 与易错点，代码跑过原题官方测试。"),
    ]
    summary = ("%s · %s。4 道同档 CF 真题：%s"
               % (sec["level"], sec["topic"], "、".join(p["pid"] for p in problems)))
    warn = list(cards["warn"]) + [
        "这组题都在 %s 档：先保证暴力/边界正确，再谈优化。" % sec["level"],
    ]
    return D.LESSON(
        id=i, title=sec["title"], level=sec["level"],
        summary=summary, minutes=120,
        tags=[sec["topic"], sec["level"]],
        intro=intro,
        derives=cards["derives"],
        walk=cards["walk"],
        problems=problems,
        warn=warn[:5],
        math=cards["math"],
        reproduce=[
            "合上题解，先写出每题的暴力，并说明复杂度。",
            "给每题造一组 n=1 和一组全相同的小数据。",
            "对拍的 1000 组随机数据里，至少覆盖 2 种边界。",
        ],
        think=cards["think"] + _section_think(sec, problems, by_id),
        refs=["Codeforces 原题链接（每题卡上可点）",
              "难度分章：CF1500 起，每 200 分一章。"],
    )
