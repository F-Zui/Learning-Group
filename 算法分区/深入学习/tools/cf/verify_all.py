# -*- coding: utf-8 -*-
"""批量验证所有已存在的 section bundle。"""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def main():
    ids = []
    for p in glob.glob(os.path.join(HERE, "solutions", "s*.json")):
        m = re.search(r"s(\d+)\.json$", p)
        if m:
            ids.append(int(m.group(1)))
    ids.sort()
    bad = []
    for sid in ids:
        r = subprocess.run([PY, os.path.join(HERE, "verify_bundle.py"), str(sid)],
                           capture_output=True, text=True, timeout=900)
        tail = (r.stdout or r.stderr).strip().splitlines()[-3:]
        ok = r.returncode == 0 and "ALL OK" in (r.stdout or "")
        print("[%02d] %s" % (sid, "OK" if ok else "FAIL"))
        if not ok:
            bad.append((sid, tail))
    print("\n%d/%d OK" % (len(ids) - len(bad), len(ids)))
    for sid, tail in bad:
        print("---- s%02d ----" % sid)
        for x in tail:
            print(x)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
