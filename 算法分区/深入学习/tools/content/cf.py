# -*- coding: utf-8 -*-
"""80 节 CF 难度分章课程的内容编译器（去重 + 题前算法知识模块版）。

数据链：
  tools/cf/plan.json          80 节 / 320 题
  tools/cf/bank_slim.json     题面 / 样例 / rating / link
  tools/cf/solutions/sXX.json 中文题意 / 思路 / C++17 / 拆解 / 易错点
  tools/cf/algo_modules.py    65 个算法知识模块（全课仅首次出现时展开一次）
  tools/cf/problem_algos.py   320 道题 → 所需核心算法模块映射

页面由 tools/gen.py 渲染，build.py 注入锚点 / 本节目录 / 目录页 / 检索索引。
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
import algo_modules as AM  # noqa: E402
import problem_algos as PA  # noqa: E402

PLAN = json.load(open(os.path.join(CF, "plan.json"), encoding="utf-8"))
BANK = json.load(open(os.path.join(CF, "bank_slim.json"), encoding="utf-8"))
PLAN_BY_ID = {x["id"]: x for x in PLAN}


def _compute_first_seen():
    """按 01 → 80 节、每节 1..4 题顺序，计算每个算法模块首次出现的 (section_id, pid)。"""
    first = {}
    for sec in PLAN:
        sid = sec["id"]
        for pid in sec["problems"]:
            for key in PA.PROBLEM_ALGOS.get(pid, []):
                if key not in first:
                    first[key] = (sid, pid)
    return first


FIRST_SEEN = _compute_first_seen()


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


def _algo_refs(sid, pid):
    """返回 (new_modules, all_refs)。

    new_modules: 需要在本题**之前**完整渲染的算法知识模块 [(key, mod), ...]
    all_refs:    本题所需的全部算法引用（用于题卡头部与节首清单）
    """
    new_mods = []
    refs = []
    for key in PA.PROBLEM_ALGOS.get(pid, []):
        mod = AM.MODULES[key]
        first_sid, first_pid = FIRST_SEEN[key]
        is_new = (first_sid == sid and first_pid == pid)
        if is_new:
            href = "#algo-%s" % key
            new_mods.append((key, mod))
        elif first_sid == sid:
            href = "#algo-%s" % key
        else:
            href = "%02d.html#algo-%s" % (first_sid, key)
        refs.append({
            "key": key,
            "title": mod["title"],
            "cat": mod["cat"],
            "is_new": is_new,
            "first_sid": first_sid,
            "href": href,
        })
    return new_mods, refs


def _make_problem(sid, pid, sol):
    b = BANK[pid]
    idea = [D.P(_unwrap(x)) for x in sol.get("idea", [])]
    if not idea:
        idea = [D.P("先读题，再对照原题题解推一遍。")]
    new_mods, refs = _algo_refs(sid, pid)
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
        diagram=None,
        pitfalls=sol.get("pitfalls", []),
        sample_in=b["examples"][0]["input"] if b.get("examples") else "",
        sample_out=b["examples"][0]["output"] if b.get("examples") else "",
        oj="CF",
    )
    p["samples"] = [{"input": e["input"], "output": e["output"]} for e in b.get("examples", [])]
    p["new_algos"] = new_mods
    p["algo_refs"] = refs
    if pid == "1776/G":
        p["sample_note"] = ("本题输出不唯一：样例给的是合法值 2；代码按题解给出另一个合法值 3。"
                            "验证脚本对本题只编译运行，不逐字节比较。")
    return p


def get_section(i):
    sec = PLAN_BY_ID.get(i)
    if not sec:
        raise KeyError("no CF section %s" % i)
    sol = _load_sol(i)
    by_id = {x["id"]: x for x in sol.get("problems", [])}
    problems = []
    new_mod_count = 0
    for pid in sec["problems"]:
        if pid not in by_id:
            raise ValueError("第 %d 节缺少 %s 的题解" % (i, pid))
        prob = _make_problem(i, pid, by_id[pid])
        new_mod_count += len(prob["new_algos"])
        problems.append(prob)

    summary = ("%s · %s。%d 道真题：%s"
               % (sec["level"], sec["topic"], len(problems),
                  "、".join(p["pid"] for p in problems)))
    if new_mod_count:
        summary += "（新增 %d 个前置知识模块）" % new_mod_count
    else:
        summary += "（前置知识均已在前文出现）"

    return {
        "id": i,
        "title": sec["title"],
        "level": sec["level"],
        "topic": sec["topic"],
        "summary": summary,
        "minutes": 120,
        "tags": [sec["topic"], sec["level"]],
        "new_mod_count": new_mod_count,
        "problems": problems,
    }


def knowledge_index():
    """供 index.html 生成精简的「前置知识索引表」（仅标题与跳转链接，不重复正文）。"""
    out = []
    for key, (sid, pid) in FIRST_SEEN.items():
        mod = AM.MODULES[key]
        out.append({
            "key": key,
            "title": mod["title"],
            "cat": mod["cat"],
            "sid": sid,
            "pid": pid,
            "href": "%02d.html#algo-%s" % (sid, key),
        })
    return out
