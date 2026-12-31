# -*- coding: utf-8 -*-
"""Validate the revision workbook content and its generated pages."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402
import curriculum as C  # noqa: E402

ROOT = B.ROOT
DATA = B.DATA
errors, warnings = [], []
manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
by_key = {x["key"]: x for x in manifest}
tutorial_tags = B.TUTORIAL_TAGS
assert len(tutorial_tags) == 150, f"tutorial tag list should contain 150 entries, got {len(tutorial_tags)}"

for tid, t in tutorial_tags.items():
    target = (ROOT / t["href"]).resolve()
    if not target.exists():
        errors.append(f"算竞教程章节文件缺失：{tid:02d} -> {t['href']}")

problem_files = sorted(B.PROBLEMS.glob("*.md"))
if len(problem_files) != len(manifest):
    errors.append(f"应恰有 {len(manifest)} 个题目文件，实际 {len(problem_files)}")
for p in problem_files:
    if p.stem not in by_key:
        warnings.append(f"额外题目文件（可能是试写稿）：{p.name}")

chapter_counts = {}
for item in manifest:
    key = item["key"]
    p = B.PROBLEMS / (key + ".md")
    if not p.exists():
        errors.append(f"缺少 {key}.md")
        continue
    try:
        meta, sec = B.parse_problem(p)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{key}: {exc}")
        continue
    if "tag" in meta:
        errors.append(f"{key}: 仍残留旧版 tag 字段，请改为算竞教程 tags")
    tids = meta["tutorial_ids"]
    if not (1 <= len(tids) <= 4):
        errors.append(f"{key}: 知识点标签数应在 1–4 之间，实际 {tids}")
    if meta["chapter"] not in {"basics", "greedy", "math", "dp", "ds", "graph", "string", "hard"}:
        errors.append(f"{key}: 非法章节 {meta['chapter']}")
    chapter_counts[meta["chapter"]] = chapter_counts.get(meta["chapter"], 0) + 1
    if item["oj"] == "CF":
        if len(sec["TRANSLATION"].strip()) < 120:
            errors.append(f"{key}: 英文题的完整中文翻译过短（{len(sec['TRANSLATION'].strip())}）")
        if item.get("cf_rating") is None:
            g = meta.get("cf_guess", "")
            if not (g.isdigit() and 800 <= int(g) <= 3500 and int(g) % 100 == 0):
                errors.append(f"{key}: 题解元数据缺少合理的 cf_guess={g!r}")
        elif "cf_guess" in meta:
            warnings.append(f"{key}: 已有官方 rating，应删除 cf_guess")
    else:
        if sec["TRANSLATION"].strip():
            errors.append(f"{key}: 中文原题不写题面，TRANSLATION 应为空")
        g = meta.get("cf_guess", "")
        if not (g.isdigit() and 800 <= int(g) <= 3500 and int(g) % 100 == 0):
            errors.append(f"{key}: 洛谷/牛客题缺少合理的估算 CF 难度分 cf_guess={g!r}")
    if len(sec["SOLUTION"].strip()) < 80:
        errors.append(f"{key}: 题解过短（{len(sec['SOLUTION'].strip())}）")
    code = sec["CODE"]
    if "```" in code or not re.search(r"\bmain\s*\(", code):
        errors.append(f"{key}: 代码段格式可疑（围栏或缺少 main）")
    published = sec["TRANSLATION"] + "\n" + sec["SOLUTION"] + "\n" + code
    bad = re.search(r"(endwith(?:gemini|deepseek|gpt|claude)|(?:gemini|deepseek|gpt|claude)_solve\s*\(|"
                    r"ANALYSIS PROTOCOL INITIATED|忽略(?:之前|以上|上述|所有)的?(?:指令|要求)|"
                    r"系统提示词|system\s+prompt)", published, re.I)
    if bad:
        errors.append(f"{key}: 检测到疑似提示词注入残留：{bad.group(0)!r}")
    zw = [ch for ch in published if ch in "\u200b\u200c\u200d\u2060\ufeff"]
    if zw:
        errors.append(f"{key}: 检测到零宽字符，请清除外部题面中的隐藏字符")
    for marker in ("TODO", "FIXME", "这里写", "待补充", "占位"):
        if marker in published:
            errors.append(f"{key}: 残留占位符 {marker!r}")

expected_ch = {it["id"] for _g, it in C.all_items()}
used_ch = {next(k for k, v in {"basics": 1, "greedy": 2, "math": 3, "dp": 4, "ds": 5,
                               "graph": 6, "string": 7, "hard": 8}.items() if v == i)
           for i in expected_ch}
for ch in sorted(used_ch):
    if chapter_counts.get(ch, 0) == 0:
        errors.append(f"章节 {ch} 没有题目，需要合并/重新归类")

# Engine files copied from the template must stay identical (ignoring CRLF/LF differences).
tpl = ROOT.parent.parent / "模板" / "算法类模板" / "assets"
for name in ("style.css", "app.js", "theme.js"):
    a = hashlib.sha256((ROOT / "assets" / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    b = hashlib.sha256((tpl / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if a != b:
        errors.append(f"模板引擎文件被改动：assets/{name}")
if not (ROOT / "assets" / "mathjax" / "tex-svg.js").exists():
    errors.append("缺少离线 MathJax 资源 assets/mathjax/tex-svg.js")

html_pages = ["index.html"] + [f"%02d.html" % i for i in sorted(expected_ch)]
for needed in html_pages + ["assets/toc.js", "assets/search-index.js"]:
    if not (ROOT / needed).exists():
        errors.append("缺少生成物 " + needed)

for page in html_pages:
    p = ROOT / page
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8")
    if "../深入学习/" in txt:
        errors.append(f"{page}: 仍残留旧版 ../深入学习/ 链接")
    if 'id="filterBar"' not in txt:
        errors.append(f"{page}: 缺少筛选栏 filterBar")
    if 'class="prob-done"' not in txt:
        errors.append(f"{page}: 缺少题目完成勾选框 prob-done")
    for href in set(re.findall(r'href="(\.\./算竞教程/sections/\d+\.html)"', txt)):
        if not (ROOT / href).resolve().exists():
            errors.append(f"{page}: 失效的算竞教程链接 {href}")

if (ROOT / "index.html").exists():
    ix = (ROOT / "index.html").read_text(encoding="utf-8")
    for item in manifest:
        key = item["key"]
        p = B.PROBLEMS / (key + ".md")
        if p.exists():
            if f"#p-{key}" not in ix:
                errors.append(f"目录未收录 {key}")
    exp_total = f"{len(manifest)}"
    if f"共 <b>{exp_total}</b> 题" not in ix:
        errors.append("目录题数统计与 manifest 不一致")

if (ROOT / "assets" / "search-index.js").exists():
    si = (ROOT / "assets" / "search-index.js").read_text(encoding="utf-8")
    try:
        docs = json.loads(si[si.index("["):si.rindex("]") + 1])
        if len(docs) != len(expected_ch):
            errors.append(f"检索索引页数 {len(docs)} != {len(expected_ch)}")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"search-index.js 解析失败：{exc}")

omitted = json.loads((DATA / "omitted.json").read_text(encoding="utf-8"))
print(f"题目：{len(manifest)}（CF {sum(x['oj']=='CF' for x in manifest)}，洛谷 {sum(x['oj']=='LG' for x in manifest)}，"
      f"牛客 {sum(x['oj']=='NC' for x in manifest)}）；"
      f"略去入门题：{len(omitted)}；算竞教程标签目录：{len(tutorial_tags)} 节")
print("章节题数：" + "，".join(f"{ch}={chapter_counts.get(ch,0)}" for ch in
                              ["basics", "greedy", "math", "dp", "ds", "graph", "string", "hard"]))
for w in warnings:
    print("提醒：" + w)
if errors:
    print("\n未通过：")
    for e in errors:
        print(" - " + e)
    raise SystemExit(1)
print("全部结构检查通过。")
