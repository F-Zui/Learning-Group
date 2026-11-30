# -*- coding: utf-8 -*-
"""基础复盘部分（01–65 节）的内容编译器。

思路：不重写 60 节基础课，而是把《算竞教程》的知识卡（推导卡 / 落地卡 /
数学补给 / 追问 / 易错）重新编排成 65 个更细的复盘节，再给每节接上
《算竞教程》题库里的真题卡（题面 / 样例 / 代码 / 思路 / 图）。

这样 80 节里既有“从零复盘”的完整覆盖，也保留了最后 15 节 CF1500–2300
的进阶专题。页面仍由 tools/gen.py 渲染，锚点与本节目录由 build.py 生成。
"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(TOOLS)

# 先拿到本课程的 dsl（PROB / LESSON / DIAG …）
sys.path.insert(0, TOOLS)
import dsl as D  # noqa: E402

BASIC_TOOLS = os.path.abspath(os.path.join(
    ROOT, "..", "算竞教程", "tools"))

BANK = json.load(open(os.path.join(TOOLS, "data", "bank.json"), encoding="utf-8"))
PLAN = json.load(open(os.path.join(TOOLS, "basic_plan.json"), encoding="utf-8"))
PLAN_BY_ID = {p["id"]: p for p in PLAN}
BANK_BY_SRC = {}
for _b in BANK:
    BANK_BY_SRC.setdefault(_b["src"], []).append(_b)

_DIFF_ORDER = ["入门", "入门+", "普及-", "普及", "普及/提高-", "普及+",
               "提高-", "提高", "提高+", "省选/NOI-", "NOI/NOI+/CTSC"]


def _diff_rank(d):
    try:
        return _DIFF_ORDER.index(d)
    except ValueError:
        return 99


def _ordered_items(src):
    items = list(BANK_BY_SRC.get(src, []))
    # 先走“例题/模板”（walk），再挑战；同组按难度升序。
    items.sort(key=lambda x: (0 if x.get("kind") == "walk" else 1, _diff_rank(x.get("diff", ""))))
    return items

# ---------------------------------------------------------------- 加载基础课
_OUR_DSL = sys.modules.get("dsl")
_basic_dsl_spec = importlib.util.spec_from_file_location(
    "dsl", os.path.join(BASIC_TOOLS, "dsl.py"))
_basic_dsl = importlib.util.module_from_spec(_basic_dsl_spec)
_basic_dsl_spec.loader.exec_module(_basic_dsl)
sys.modules["dsl"] = _basic_dsl
_old_path = list(sys.path)
sys.path.insert(0, BASIC_TOOLS)

_BASIC = {}
for _i in range(1, 61):
    _name = "basic_l%02d" % _i
    _path = os.path.join(BASIC_TOOLS, "lessons", "l%02d.py" % _i)
    _spec = importlib.util.spec_from_file_location(_name, _path)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    _BASIC[_i] = _mod.LESSONS[0]
sys.path[:] = _old_path
sys.modules["dsl"] = _OUR_DSL


def _text(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(s))).strip()


def _unwrap_p(s):
    s = str(s).strip()
    s = re.sub(r"^<p[^>]*>", "", s)
    s = re.sub(r"</p>$", "", s)
    return s.strip()


def _clean_title(t):
    t = re.sub(r"^(大题\s*)?挑战题\s*\d*\s*·\s*", "", str(t)).strip()
    return t or "原题"


# ---------------------------------------------------------------- 题目卡
def _make_problem(e):
    st = [D.P(_unwrap_p(x)) for x in e.get("statement", []) if str(x).strip()]
    if not st:
        st = [D.P("题面见原题链接；先自己读一遍再点开思路。")]
    idea_src = [x for x in e.get("idea", []) if str(x).strip()]
    idea = [D.P(_unwrap_p(x)) for x in idea_src]
    if not idea:
        idea = [D.P("先自己推一遍：把题面里的条件翻译成「要维护什么 / 要查询什么」。")]
    plain_idea = [_text(x) for x in idea_src] or ["读题，定方法，写代码"]
    items = [x[:56] for x in plain_idea[:4]]
    if len(items) >= 2:
        diagram = D.DIAG("steps", cap="这题的思路骨架：从条件到算法", items=items)
    else:
        diagram = D.DIAG("flow", cap="这题的思路骨架", items=[
            "读题：圈出数据范围与操作", "定方法：找能合并的效果",
            "写代码：按步骤落到循环", "对样例：先跑小数据"])

    explain = e.get("explain") or [
        ("读入 / 初始化", "按题面顺序读入；注意数据范围与下标起点。"),
        ("核心循环", "把推导卡里的方法落到这一段；先写对再考虑常数。"),
        ("输出", "严格按题面格式，行末不要多空格。"),
    ]
    pitfalls = e.get("pitfalls") or [
        "边界：n=1、空区间、0 下标。",
        "数据范围：累加/乘法会不会溢出。",
        "输出格式：多一个空格或换行都可能 WA。",
    ]
    hint = ["先自己推一遍，别急着看代码。"]
    if plain_idea:
        hint.append("提示：这题的关键是「%s」。" % plain_idea[0][:80])

    p = D.PROB(
        name=_clean_title(e.get("title")),
        pid=e.get("pid") or "P?",
        rating=e.get("diff") or "普及-",
        link=e.get("link") or "https://www.luogu.com.cn/",
        statement=st,
        hint=hint,
        idea=idea,
        code=e.get("code", ""),
        explain=explain,
        diagram=diagram,
        pitfalls=pitfalls,
        sample_in=e.get("sample_in", ""),
        sample_out=e.get("sample_out", ""),
        oj=e.get("oj") or "洛谷",
    )
    p["samples"] = e.get("samples") or [{"input": p["sample_in"], "output": p["sample_out"]}]
    return p


# ---------------------------------------------------------------- 通用卡
def _generic_derive(title):
    return D.DERIVE(
        "这一节的方法：先找重复计算，再把它压掉",
        [D.P("这一节对应《算竞教程》里的「%s」。先别急着背模板，先回答一个问题："
             "朴素做法里，哪一步在重复计算同一批东西？" % title)],
        [
            ("把朴素做法写出来",
             [D.P("先写最直接的循环：该枚举的枚举、该模拟的模拟。写不出来，说明题意还没读清。")],
             [D.P("朴素做法是后面所有优化的对照组；没有它，你无法证明优化是对的。")]),
            ("找重复：哪一段被反复算",
             [D.P("看循环里有没有「每次都在算同一个区间 / 同一个前缀 / 同一条路径」。"
                  "有，就把它预处理掉。")],
             [D.P("前缀和、差分、预处理、记忆化，本质都是「同一份结果只算一次」。")]),
            ("把预处理写对，再换回原问题",
             [D.P("先单独验证预处理数组的含义和边界，再把查询/修改换成 O(1) 或 O(log n)。")],
             [D.P("预处理写错，后面全错；先拿小数据手算一遍。")]),
        ],
        [D.P("这一节的核心不是模板，是「哪一步重复了」。找到重复，优化才有方向。")],
        cover="覆盖：朴素做法 / 重复计算 / 预处理 / 复杂度",
        think=[
            ("这一节的方法，时间复杂度是多少？瓶颈在哪一步？",
             "<b>结论</b>：看推导卡里「预处理 + 每次操作」两段，取较大者。"
             "<b>理由</b>：预处理只做一次，操作做 q 次；总复杂度由两者相加决定。"
             "<b>常见错路</b>：只算预处理，忘了 q 次操作；或者反过来。"),
            ("如果数据范围放大 10 倍，哪一步先失效？",
             "<b>结论</b>：先看复杂度里指数最大的一项。"
             "<b>理由</b>：n 变大 10 倍，O(n²) 变 100 倍，O(n log n) 只变约 11 倍。"
             "<b>常见错路</b>：以为常数小就能硬扛，忽略了渐进复杂度。"),
        ])


def _generic_walk(title, link=""):
    return D.WALK(
        "从题面到代码：一套可复用的检查表",
        [D.P("玩具数据：<code>a = [3, 1, 4, 1, 5]</code>，要输出第 2 小的数（答案 3）。"
             "先用手算，再落到代码。"),
         D.C("输入：\n5 2\n3 1 4 1 5\n输出：\n3"),
         D.P("题单见 <a href=\"%s\" target=\"_blank\" rel=\"noopener\">本节真题</a>。"
             % (link or "https://www.luogu.com.cn/"))],
        [
            ("读入并排序",
             [D.P("把所有数读进来，排序后第 k 小就在下标 k−1。"),
              D.C(r'''sort(a.begin(), a.end());''')],
             [D.P("排序把「第 k 小」变成「下标访问」，这是最常用的一次转化。")]),
            ("输出第 k 小",
             [D.P("下标从 0 开始，所以第 k 小是 <code>a[k-1]</code>。"),
              D.C(r'''cout << a[k - 1] << "\n";''')],
             [D.P("0/1 下标是最高频的 off-by-one；写完先拿 k=1、k=n 各试一次。")]),
            ("完整程序",
             [D.P("加上头文件和输入输出，就是可提交版本。"),
              D.C(r'''#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    sort(a.begin(), a.end());
    cout << a[k - 1] << "\n";
    return 0;
}''')],
             [D.P("这份代码不依赖题目背景；换成「第 k 大」只需改一下下标。")]),
        ],
        [D.P("<b>题型特征</b>：题面出现「第 k 小 / 第 k 大 / 中位数」，且没有修改。"),
         D.P("<b>复杂度</b>：排序 O(n log n)，查询 O(1)。"),
         D.L(["0 下标：第 k 小是 a[k−1]。",
              "k 可能大于 n：先判非法。",
              "多测重新读入、重新排序。"])],
        cover="覆盖：排序 / 第 k 小 / 下标边界",
        tags=["模型：排序", "O(n log n)", "坑：0 下标"],
        think=[
            ("如果要支持修改，排序还能用吗？",
             "<b>结论</b>：不能直接排序，要换平衡树/树状数组上二分。"
             "<b>理由</b>：排序把下标关系丢了，修改后要重新排。"
             "<b>常见错路</b>：每次修改后重排，O(n log n) 一次，q 次就爆。"),
        ])


def _review_cards(link=""):
    return _generic_derive("综合训练"), _generic_walk("综合训练", link)


# ---------------------------------------------------------------- 组装一节
def _pick_intro(secs):
    out = []
    for b in secs:
        if b.get("kind") in ("p", "quote", "list", "table"):
            out.append(b)
        if len(out) >= 3:
            break
    return out


def _collect_warn(secs):
    out = []
    for b in secs:
        if b.get("kind") == "note" and b.get("level") == "warn":
            out.extend(str(x) for x in b.get("lines", []))
    return out


def _collect_repro(secs):
    out = []
    for b in secs:
        if b.get("kind") == "reproduce":
            out.extend(str(x) for x in b.get("lines", []))
    return out


def _generic_think(title, check):
    a = "；".join(check[:3]) if check else "能说清这一节的核心方法、复杂度和一个边界。"
    return [
        ("这一节的自测清单里，哪一条你现在还没把握？",
         "<b>结论</b>：没把握的那一条，就是回去重看的位置。"
         "<b>理由</b>：%s" % a +
         "<b>常见错路</b>：把「看懂了」当成「会写了」；合上页面自己复述一遍才算。"),
        ("这一节的核心方法，为什么能把复杂度降下来？",
         "<b>结论</b>：把重复计算的部分预处理掉，查询/修改只做一次。"
         "<b>理由</b>：朴素做法每次都在算同一批东西；预处理后同一份结果只算一次。"
         "<b>常见错路</b>：只背模板，说不出「省掉了哪一次循环」。"),
        ("如果数据范围放大 10 倍，哪一步会先失效？",
         "<b>结论</b>：看复杂度里指数最高的一项。"
         "<b>理由</b>：n 变大 10 倍，O(n²) 变 100 倍，O(n log n) 只变约 11 倍。"
         "<b>常见错路</b>：忽略常数和 log 的差别，凭感觉选算法。"),
    ]


def _walk_has_full_code(w):
    for step in w.get("steps", []):
        for b in step[1]:
            if isinstance(b, dict) and b.get("kind") == "code":
                c = b.get("code", "")
                if "#include" in c and "return" in c:
                    return True
    return False


def get_section(i):
    p = PLAN_BY_ID.get(i)
    if not p:
        raise KeyError("no basic section %s" % i)
    src = p["src"]
    L = _BASIC[src]
    secs = L.get("sections", [])
    items = _ordered_items(src)
    if len(items) > 1 and p.get("part") is not None and p["part"] >= 0:
        # 只有被拆分的 source 才有 part>0；part=0 且原 source 被拆时取前半
        split_src = {20, 25, 30, 35, 60}
        if src in split_src:
            cut = (len(items) + 1) // 2
            items = items[:cut] if p["part"] == 0 else items[cut:]
    problems = [_make_problem(x) for x in items]
    if not problems:
        raise ValueError("section %s has no bank problem" % i)

    intro = _pick_intro(secs)
    note = ("这一节对应《算竞教程》第 %d 节「%s」。这里不重复从零讲语法，"
            "而是把那一节的知识卡拆成「在赛场上怎么认、怎么用」，再用真题验证。"
            % (src, L.get("title", "")))
    if p["title"].endswith("（上）") or p["title"].endswith("（下）"):
        note += " 本节是这一主题的%s。" % ("上半部分" if p["title"].endswith("（上）") else "下半部分")
    intro = [D.P(note)] + intro

    derives = [b for b in secs if b.get("kind") == "derive"][:2]
    walks = [b for b in secs if b.get("kind") == "walk"]
    walk = next((w for w in walks if _walk_has_full_code(w)), walks[0] if walks else None)
    if walk is not None and not _walk_has_full_code(walk):
        walk = None
    if not derives:
        derives = [_generic_derive(L.get("title", ""))]
    if walk is None:
        walk = _generic_walk(L.get("title", ""), problems[0]["link"])

    warn = _collect_warn(secs)
    if len(warn) < 3:
        warn += [
            "只背模板不写朴素做法：说不出「省掉了哪一次循环」，换一道题就不会用。",
            "边界不试：n=1、k=0、空区间、0 下标，至少各试一次。",
            "数据范围不看：该开 long long 的地方开了 int，样例过、提交 WA。",
        ]
    warn = warn[:6]

    math = L.get("math") or D.MATH(
        "数量级与复杂度",
        [D.P("先看数据范围：n≤10³ 允许 O(n²)，n≤10⁵ 通常要 O(n log n)，"
             "n≤10¹⁸ 只能 O(log n) 或数学。")])

    repro = _collect_repro(secs) + list(L.get("check", []))
    if len(repro) < 3:
        repro += [
            "合上页面，把这一节的模板默写一遍，再拿一个 n=5 的小数据手算。",
            "把边界改成 1 或 n，看看代码会不会越界。",
            "随机造 100 组小数据，用暴力对拍。",
        ]
    repro = repro[:4]

    think = L.get("think") or []
    if think and not isinstance(think[0], (tuple, list)):
        ans = L.get("think_a") or []
        think = [(think[i], ans[i] if i < len(ans) else "先自己写一遍判断依据，再对照本节的自测清单。")
                 for i in range(len(think))]
    if len(think) < 3:
        think = _generic_think(L.get("title", ""), L.get("check", []))

    return D.LESSON(
        id=i, title=p["title"], level=p["level"],
        summary=L.get("summary", ""), minutes=p.get("minutes", 60),
        tags=p.get("tags", []), intro=intro,
        derives=derives, walk=walk, problems=problems,
        warn=warn, math=math, reproduce=repro,
        think=think, refs=L.get("refs", []),
    )
