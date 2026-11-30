# -*- coding: utf-8 -*-
"""编译并样例验证所有题解代码。

    python tools/verify.py             # 全部：15 节 + 3 场 VP
    python tools/verify.py 1 2         # 只验证指定节
    python tools/verify.py --vp        # 只验证 VP

编译用 CLion 自带的 MinGW g++ 15.2；运行前把它的 bin 放进 PATH。
交互题（1762D）只编译、不跑样例。
"""
import importlib
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, ".."))
GXX = r"D:\software\CLion 2026.2.2\bin\mingw\bin\g++.exe"
MINGW = os.path.dirname(GXX)
BUILD = os.path.join(HERE, ".build")
os.makedirs(BUILD, exist_ok=True)

_CORPUS_PATH = os.path.join(HERE, "data", "problems.json")
CORPUS = json.load(open(_CORPUS_PATH, encoding="utf-8")) if os.path.exists(_CORPUS_PATH) else {}

INTERACTIVE = {"1762D"}
# 构造题 / 多解题：样例只是其中一种合法输出，不能逐字符比对。
SPECIAL = {"1762D", "1798D", "1948E", "1842D", "1845D", "2031C", "2020C",
           "P1238", "vp1C", "vp2C"}


def load_section(i):
    if i <= 65:
        from content import basic
        return basic.get_section(i)
    mod = importlib.import_module("content.s%02d" % i)
    return mod.SECTION


def load_vp(i):
    return importlib.import_module("vp.vp%d" % i).VP


def norm(s):
    s = (s or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.rstrip() for ln in s.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def find_walk_code(walk):
    for step in walk.get("steps", []):
        for b in step[1]:
            if isinstance(b, dict) and b.get("kind") == "code":
                c = b["code"]
                if "#include" in c and "return" in c:
                    return c
    return None


def compile_one(name, code):
    cpp = os.path.join(BUILD, name + ".cpp")
    exe = os.path.join(BUILD, name + ".exe")
    open(cpp, "w", encoding="utf-8").write(code)
    env = dict(os.environ)
    env["PATH"] = MINGW + os.pathsep + env.get("PATH", "")
    r = subprocess.run([GXX, "-std=c++17", "-O2", "-pipe", cpp, "-o", exe],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120, env=env)
    if r.returncode != 0:
        return False, "编译失败:\n" + (r.stderr or "")[-1800:], exe
    return True, "", exe


def run_one(exe, sample_in, sample_out):
    env = dict(os.environ)
    env["PATH"] = MINGW + os.pathsep + env.get("PATH", "")
    try:
        r = subprocess.run([exe], input=sample_in, capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           timeout=20, env=env)
    except subprocess.TimeoutExpired:
        return False, "运行超时（20s）"
    if r.returncode != 0:
        return False, "运行返回码 %d\n%s" % (r.returncode, (r.stderr or "")[-800:])
    got, exp = norm(r.stdout), norm(sample_out)
    if got != exp:
        gl, el = got.split("\n"), exp.split("\n")
        diff = []
        for i in range(max(len(gl), len(el))):
            g = gl[i] if i < len(gl) else "<缺行>"
            e = el[i] if i < len(el) else "<多行>"
            if g != e:
                diff.append("  第 %d 行:\n    期望: %s\n    实际: %s" % (i + 1, e, g))
            if len(diff) >= 6:
                break
        return False, "输出不一致\n" + "\n".join(diff)
    return True, ""


def check_problem(p):
    pid = p["pid"]
    ok, err, exe = compile_one("p_" + pid, p["code"])
    if not ok:
        return pid, False, err
    if pid in INTERACTIVE:
        return pid, True, "仅编译（交互题）"

    # 样例以原始题面为准：一道题可能有多个样例块，全部都要过。
    samples = p.get("samples")
    if not samples:
        d = CORPUS.get(str(pid))
        if d and d.get("samples"):
            samples = d["samples"]
    if not samples:
        samples = [{"input": p.get("sample_in", ""), "output": p.get("sample_out", "")}]
    if not any(s.get("input", "").strip() for s in samples):
        return pid, True, "仅编译（无样例）"

    if pid in SPECIAL:
        env = dict(os.environ)
        env["PATH"] = MINGW + os.pathsep + env.get("PATH", "")
        try:
            r = subprocess.run([exe], input=samples[0]["input"], capture_output=True,
                               text=True, encoding="utf-8", errors="replace",
                               timeout=20, env=env)
        except subprocess.TimeoutExpired:
            return pid, False, "运行超时（20s）"
        if r.returncode != 0:
            return pid, False, "运行返回码 %d\n%s" % (r.returncode, (r.stderr or "")[-800:])
        return pid, True, "仅运行（构造题多解，不比对样例）"

    for i, s in enumerate(samples, 1):
        ok, err = run_one(exe, s.get("input", ""), s.get("output", ""))
        if not ok:
            return pid, False, ("样例 %d/%d：%s" % (i, len(samples), err))
    return pid, True, ("OK（%d 个样例）" % len(samples)) if len(samples) > 1 else "OK"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only_vp = "--vp" in sys.argv
    only_lesson = "--lesson" in sys.argv
    ids = [int(x) for x in args] or list(range(1, 81))
    jobs = []
    if not only_vp:
        for i in ids:
            s = load_section(i)
            wc = find_walk_code(s["walk"])
            if wc:
                jobs.append(("walk" + str(i), wc, None))
            for p in s["problems"]:
                jobs.append((p["pid"], p["code"], p))
    if not only_lesson:
        vids = [int(x) for x in args] if only_vp and args else [1, 2, 3]
        for i in vids:
            vp = load_vp(i)
            pm = {p["letter"]: p for p in vp["problems"]}
            for s in vp["solutions"]:
                p = pm.get(s["letter"])
                real = "%d%s" % (vp["contest_id"], s["letter"])
                samples = (CORPUS.get(real) or {}).get("samples")
                jobs.append(("vp%d_%s" % (i, s["letter"]), s["code"],
                             {"pid": "vp%d%s" % (i, s["letter"]), "code": s["code"],
                              "samples": samples,
                              "sample_in": p["sample_in"] if p else "",
                              "sample_out": p["sample_out"] if p else ""}))

    # 去重（同一道题可能出现在不同地方）
    seen, uniq = set(), []
    for name, code, p in jobs:
        key = code.strip()
        if key in seen:
            continue
        seen.add(key)
        uniq.append((name, code, p))
    jobs = uniq

    def work(job):
        name, code, p = job
        if p is None:
            ok, err, _ = compile_one(name, code)
            return name, ("OK（编译）" if ok else err)
        pid, ok, err = check_problem(p)
        return name, ("OK" if ok else err)

    bad = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        for name, msg in ex.map(work, jobs):
            if msg.startswith("OK"):
                print("  %-10s %s" % (name, msg))
            else:
                bad += 1
                print("  %-10s FAIL\n%s" % (name, msg))
    print("\n%d/%d 通过" % (len(jobs) - bad, len(jobs)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
