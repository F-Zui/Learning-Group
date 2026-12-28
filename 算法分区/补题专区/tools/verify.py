# -*- coding: utf-8 -*-
"""Compile-check every complete C++17 program in tools/data/problems."""
import concurrent.futures
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402


def check(item):
    key = item["key"]
    p = B.PROBLEMS / (key + ".md")
    if not p.exists():
        return key, "missing"
    try:
        _meta, sec = B.parse_problem(p)
    except Exception as exc:  # noqa: BLE001
        return key, "parse: " + str(exc)
    import subprocess
    try:
        r = subprocess.run(
            ["g++", "-std=c++17", "-O2", "-fsyntax-only", "-x", "c++", "-"],
            input=sec["CODE"].encode("utf-8"), stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=45,
        )
    except subprocess.TimeoutExpired:
        return key, "compile timeout"
    if r.returncode != 0:
        return key, r.stderr.decode("utf-8", "replace")[-1600:]
    return key, ""


def main():
    manifest = json.loads((B.DATA / "manifest.json").read_text(encoding="utf-8"))
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for key, err in pool.map(check, manifest):
            print(("ok   " if not err else "FAIL ") + key, flush=True)
            if err:
                failures.append((key, err))
    print(f"\n编译检查：{len(manifest) - len(failures)} / {len(manifest)} 通过")
    for key, err in failures:
        print("\n### " + key + "\n" + err)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
