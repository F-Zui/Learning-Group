# -*- coding: utf-8 -*-
"""单节渲染 + 注入锚点/本节目录 + 结构自检。

    python tools/check_one.py 1
写内容时用它快速迭代，不需要等其它节写完。
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, ".."))
import build  # noqa: E402
import check  # noqa: E402
import deep  # noqa: E402


def main():
    if len(sys.argv) < 2:
        raise SystemExit("用法：python tools/check_one.py <节号>")
    i = int(sys.argv[1])
    if i <= 65:
        from content import basic
        s = basic.get_section(i)
    else:
        mod = importlib.import_module("content.s%02d" % i)
        importlib.reload(mod)
        s = mod.SECTION
    html = deep.render_section(s)
    path = os.path.join(ROOT, "%02d.html" % i)
    open(path, "w", encoding="utf-8", newline="\n").write(html)
    build.build_page(path)
    errs, warns = check.check(path)
    if errs:
        print("FAIL %02d.html" % i)
        for e in errs:
            print("   x", e)
    else:
        print("OK   %02d.html" % i)
    for w in warns:
        print("   -", w)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
