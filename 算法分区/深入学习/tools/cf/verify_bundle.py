# -*- coding: utf-8 -*-
"""验证一个 section 的 4 份代码：编译 + 跑该题所有官方测试。

    python tools/cf/verify_bundle.py 1
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
GPP = r"D:\software\CLion 2026.2.2\bin\mingw\bin\g++.exe"
MINGW = os.path.dirname(GPP)
sys.path.insert(0, os.path.join(ROOT, "tools"))

_ENV = os.environ.copy()
_ENV["PATH"] = MINGW + os.pathsep + _ENV.get("PATH", "")


def norm(s):
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    lines = [x.rstrip() for x in s.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def run_one(pid, code, data, idx):
    with tempfile.TemporaryDirectory(prefix="cf_") as td:
        cpp = os.path.join(td, "a.cpp")
        exe = os.path.join(td, "a.exe")
        open(cpp, "w", encoding="utf-8").write(code)
        r = subprocess.run([GPP, "-std=c++17", "-O2", "-pipe", cpp, "-o", exe],
                           capture_output=True, timeout=120, env=_ENV)
        if r.returncode:
            return False, "编译失败: " + r.stderr.decode("utf-8", "replace")[:500]
        try:
            p = subprocess.run([exe], input=data["input"].encode(),
                               capture_output=True, timeout=10, env=_ENV)
        except subprocess.TimeoutExpired:
            return False, "测试 %d 超时" % idx
        got = p.stdout.decode("utf-8", "replace")
        exp = data["output"]
        if norm(got) != norm(exp):
            return False, ("测试 %d 输出不一致\n期望:\n%s\n实际:\n%s"
                           % (idx, exp[:300], got[:300]))
        return True, ""


def main():
    sid = int(sys.argv[1])
    bank = json.load(open(os.path.join(HERE, "bank.json"), encoding="utf-8"))
    sol = json.load(open(os.path.join(HERE, "solutions", "s%02d.json" % sid),
                         encoding="utf-8"))
    plan = json.load(open(os.path.join(HERE, "plan.json"), encoding="utf-8"))
    sec = next(x for x in plan if x["id"] == sid)
    by_id = {p["id"]: p for p in sol["problems"]}
    bad = 0
    for pid in sec["problems"]:
        if pid not in by_id:
            print("MISSING", pid)
            bad += 1
            continue
        p = by_id[pid]
        tests = bank[pid]["official_tests"]
        ok = True
        for i, t in enumerate(tests, 1):
            good, msg = run_one(pid, p["code"], t, i)
            if not good:
                print("%s test %d/%d FAIL: %s" % (pid, i, len(tests), msg))
                ok = False
                bad += 1
                break
        if ok:
            print("%s OK  %d tests  %d bytes" % (pid, len(tests), len(p["code"])))
    print("\n%s" % ("ALL OK" if not bad else "FAIL %d" % bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
