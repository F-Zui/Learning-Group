# -*- coding: utf-8 -*-
"""抓取并解析本课程用到的 Codeforces 题面与样例。

只做两件事：把页面缓存到 data/pages/，再解析成 data/problems.json。
缓存存在时直接解析，不重复联网。
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PAGES = os.path.join(DATA, "pages")
os.makedirs(PAGES, exist_ok=True)

# 每节的题目；顺序就是页面里的顺序（由易到难）
SECTIONS = {
    1: ["1398C", "1748C", "1779C", "1660E"],
    2: ["1792C", "1774B", "1730B", "1798C"],
    3: ["1833E", "1873H", "1365D", "1805D"],
    4: ["1741E", "1695C", "1783C", "1862F"],
    5: ["1542C", "1753B", "1792D", "1770C"],
    6: ["1760F", "1856C", "1843E", "1923D"],
    7: ["1850H", "1833G", "1843F1", "1971G"],
    8: ["1946C", "1774E", "1914F", "1856E1"],
    9: ["1798D", "1801B", "1845D", "1801C"],
    10: ["1849D", "1779D", "1744F", "1795E"],
    11: ["1899G", "1986F", "1862G", "1797E"],
    12: ["2014E", "1810E", "1801D", "1842D"],
    13: ["1931G", "1778D", "2008F", "1788D"],
    14: ["1987D", "1733D2", "1927G", "1975D"],
    15: ["1762D", "1763C", "1948E", "1918D"],
}
VPS = {
    1: 2031,
    2: 2020,
    3: 2028,
}

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


def split_pid(pid):
    i = 0
    while i < len(pid) and pid[i].isdigit():
        i += 1
    return int(pid[:i]), pid[i:]


def fetch(cid, idx, force=False):
    path = os.path.join(PAGES, "%d_%s.html" % (cid, idx))
    if os.path.exists(path) and os.path.getsize(path) > 20000 and not force:
        return path
    url = "https://codeforces.com/problemset/problem/%d/%s" % (cid, idx)
    for attempt in range(3):
        r = subprocess.run(["curl.exe", "-sL", "--max-time", "60",
                            "-A", UA, url, "-o", path],
                           capture_output=True)
        if os.path.exists(path) and os.path.getsize(path) > 20000:
            return path
        time.sleep(2 + attempt * 2)
    raise RuntimeError("下载失败 %s" % url)


def text_of(node):
    t = node.text_content()
    t = t.replace("\r\n", "\n").replace("\xa0", " ")
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def parse_problem(path, cid, idx):
    from lxml import html as LH
    raw = open(path, encoding="utf-8", errors="replace").read()
    tree = LH.fromstring(raw)
    stmt = tree.xpath('//div[contains(@class,"problem-statement")]')
    if not stmt:
        raise RuntimeError("找不到 problem-statement: %s/%s" % (cid, idx))
    stmt = stmt[0]

    title_nodes = stmt.xpath('.//div[contains(@class,"header")]//div[contains(@class,"title")]')
    title = text_of(title_nodes[0]) if title_nodes else ""
    # 去掉 "C. " 前缀
    title = re.sub(r"^[A-Z]\d?\.\s*", "", title).strip()

    def section(cls):
        ns = stmt.xpath('./div[contains(@class,"%s")]' % cls)
        if not ns:
            return ""
        body = ns[0]
        # 去掉 section-title
        for t in body.xpath('.//div[contains(@class,"section-title")]'):
            t.getparent().remove(t)
        return text_of(body)

    # 正文：problem-statement 下第一个没有 class 的 div（题面描述）
    desc = ""
    for d in stmt.xpath('./div'):
        cls = (d.get("class") or "").strip()
        if not cls:
            desc = text_of(d)
            break
    inp = section("input-specification")
    out = section("output-specification")
    note = section("note")

    samples = []
    for pair in stmt.xpath('.//div[contains(@class,"sample-test")]/div[contains(@class,"input")]'):
        pre = pair.xpath('.//pre')
        if not pre:
            continue
        s_in = pre[0].get("data-content")
        if s_in is None:
            s_in = pre[0].text_content()
        s_in = s_in.replace("\r\n", "\n").strip("\n")
        # 对应的 output 是下一个兄弟
        nxt = pair.getnext()
        s_out = ""
        if nxt is not None:
            pre2 = nxt.xpath('.//pre')
            if pre2:
                s_out = pre2[0].get("data-content")
                if s_out is None:
                    s_out = pre2[0].text_content()
                s_out = s_out.replace("\r\n", "\n").strip("\n")
        samples.append({"input": s_in, "output": s_out})

    return {
        "contestId": cid, "index": idx, "pid": "%d%s" % (cid, idx),
        "title": title, "url": "https://codeforces.com/problemset/problem/%d/%s" % (cid, idx),
        "description": desc, "input": inp, "output": out, "note": note,
        "samples": samples,
    }


def main():
    force = "--force" in sys.argv
    meta = json.load(open(os.path.join(DATA, "meta.json"), encoding="utf-8"))
    M = {(m["contestId"], m["index"]): m for m in meta}
    out = {}
    total = sum(len(v) for v in SECTIONS.values()) + len(VPS) * 5
    n = 0
    for sid, pids in SECTIONS.items():
        for pid in pids:
            cid, idx = split_pid(pid)
            n += 1
            print("[%d/%d] %s" % (n, total, pid), flush=True)
            p = parse_problem(fetch(cid, idx, force), cid, idx)
            m = M.get((cid, idx), {})
            p["rating"] = m.get("rating")
            p["tags"] = m.get("tags", [])
            out[pid] = p
    for vp, cid in VPS.items():
        for idx in "ABCDE":
            n += 1
            print("[%d/%d] %d%s" % (n, total, cid, idx), flush=True)
            p = parse_problem(fetch(cid, idx, force), cid, idx)
            m = M.get((cid, idx), {})
            p["rating"] = m.get("rating")
            p["tags"] = m.get("tags", [])
            out["%d%s" % (cid, idx)] = p
    with open(os.path.join(DATA, "problems.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("写出 %d 题" % len(out))


if __name__ == "__main__":
    main()
