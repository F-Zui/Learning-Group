# -*- coding: utf-8 -*-
"""把 tools/content/sNN.py 与 tools/vp/vpN.py 渲染成课程根目录的页面。

用法：
    python tools/gen.py              # 全部
    python tools/gen.py 1 2 3        # 只渲染指定节
    python tools/gen.py --vp         # 只渲染 VP 页
渲染完再跑 python tools/build.py 注入锚点、重建本节目录/目录页/检索索引。
"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, ".."))
import deep  # noqa: E402

CONTENT = os.path.join(HERE, "content")
VPDIR = os.path.join(HERE, "vp")


def load_section(i):
    if i <= 65:
        from content import basic
        s = basic.get_section(i)
    else:
        mod = importlib.import_module("content.s%02d" % i)
        importlib.reload(mod)
        s = mod.SECTION
    if s["id"] != i:
        raise SystemExit("第 %s 节 SECTION.id=%s，与编号不一致" % (i, s["id"]))
    return s


def load_vp(i):
    mod = importlib.import_module("vp.vp%d" % i)
    importlib.reload(mod)
    return mod.VP


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only_vp = "--vp" in sys.argv
    only_lesson = "--lesson" in sys.argv
    ids = [int(x) for x in args] or list(range(1, 81))
    if not only_vp:
        for i in ids:
            s = load_section(i)
            html = deep.render_section(s)
            p = os.path.join(ROOT, "%02d.html" % i)
            open(p, "w", encoding="utf-8", newline="\n").write(html)
            print("  %02d.html  %-28s 例题=%d  %d KB"
                  % (i, s["title"], len(s["problems"]), len(html) // 1024))
    if not only_lesson:
        vids = [int(x) for x in args] if only_vp and args else [1, 2, 3]
        for i in vids:
            vp = load_vp(i)
            html = deep.render_vp(vp)
            p = os.path.join(ROOT, "vp%d.html" % i)
            open(p, "w", encoding="utf-8", newline="\n").write(html)
            print("  vp%d.html  %-28s 题面=%d 题解=%d  %d KB"
                  % (i, vp["title"], len(vp["problems"]), len(vp["solutions"]),
                     len(html) // 1024))


if __name__ == "__main__":
    main()
