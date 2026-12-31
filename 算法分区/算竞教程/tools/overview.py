# -*- coding: utf-8 -*-
"""生成《算竞教程》学习总览页（overview.html）：自顶向下的前置依赖树状图。

特性：
  · 无需基础的第 01 节作为根节点置于最顶层，逐层自上而下展开全部 162 节；
  · 每节与全部前置章节连线（Sugiyama 重心排序 + 弹性对齐减少交叉）；
  · 实时读取 localStorage 学习进度，已完成章节高亮绿色，已解锁章节清晰标注；
  · 支持拖拽平移、滚轮缩放、适应全屏、按专题/状态筛选、关键词定位、点击节点查看前置/后续并直接勾选已学或跳转。
"""
import html
import json
import os

import curriculum

NODE_W = 168
NODE_H = 54
GAP_X = 18
LAYER_H = 132
PAD_X = 80
PAD_Y = 64

BRANCHES = [
    (1, 21, "基础与思想", "#2563eb"),
    (22, 28, "搜索", "#0891b2"),
    (29, 38, "字符串", "#7c3aed"),
    (39, 58, "数学", "#d97706"),
    (59, 87, "图论", "#0d9488"),
    (88, 110, "数据结构", "#4f46e5"),
    (111, 118, "进阶思想", "#0284c7"),
    (119, 138, "动态规划", "#db2777"),
    (139, 143, "博弈论", "#9333ea"),
    (144, 150, "计算几何", "#ea580c"),
    (151, 162, "回顾与模拟赛", "#64748b"),
]


def _branch_of(lid):
    for a, b, name, color in BRANCHES:
        if a <= lid <= b:
            return name, color
    return "其他", "#64748b"


def _compute_layout(all_lessons):
    """计算 162 节自顶向下分层坐标（重心法降交叉 + 无重叠对齐）。"""
    by_id = {m["id"]: m for m in all_lessons}
    prereqs = {m["id"]: list(m.get("prereqs") or []) for m in all_lessons}
    children = {m["id"]: [] for m in all_lessons}
    for lid, ps in prereqs.items():
        for p in ps:
            if p in children:
                children[p].append(lid)

    # 1. 最长路径分层：无前置章节（根）= 第 0 层，自上而下递增
    layer = {}

    def depth(u):
        if u in layer:
            return layer[u]
        ps = prereqs.get(u) or []
        d = 0 if not ps else max(depth(p) for p in ps) + 1
        layer[u] = d
        return d

    for m in all_lessons:
        depth(m["id"])

    max_lv = max(layer.values()) if layer else 0
    layers = [[] for _ in range(max_lv + 1)]
    for m in all_lessons:
        layers[layer[m["id"]]].append(m["id"])

    # 2. Sugiyama 重心法排序（多轮上下扫描减少边交叉）
    pos = {}
    for lv_nodes in layers:
        n = max(1, len(lv_nodes))
        for idx, u in enumerate(lv_nodes):
            pos[u] = (idx + 0.5) / n

    for _ in range(10):
        # 自顶向下
        for lv in range(1, max_lv + 1):
            cur = layers[lv]
            cur.sort(key=lambda u: (
                sum(pos[p] for p in prereqs[u]) / len(prereqs[u]) if prereqs[u] else pos[u],
                u,
            ))
            n = max(1, len(cur))
            for idx, u in enumerate(cur):
                pos[u] = (idx + 0.5) / n
        # 自底向上
        for lv in range(max_lv - 1, -1, -1):
            cur = layers[lv]
            cur.sort(key=lambda u: (
                sum(pos[c] for c in children[u]) / len(children[u]) if children[u] else pos[u],
                u,
            ))
            n = max(1, len(cur))
            for idx, u in enumerate(cur):
                pos[u] = (idx + 0.5) / n

    # 3. 分配物理 X/Y 坐标，保证同层节点绝不重叠且尽量对齐父子重心
    max_cols = max(len(lv) for lv in layers)
    step_x = NODE_W + GAP_X
    canvas_w = max_cols * step_x - GAP_X + 2 * PAD_X
    canvas_h = (max_lv + 1) * LAYER_H + 2 * PAD_Y
    mid_x = canvas_w / 2.0

    coords = {}
    # 初值：每层均匀居中分布
    for lv, lv_nodes in enumerate(layers):
        row_w = len(lv_nodes) * step_x - GAP_X
        start_x = (canvas_w - row_w) / 2.0 + NODE_W / 2.0
        y = PAD_Y + lv * LAYER_H + NODE_H / 2.0
        for idx, u in enumerate(lv_nodes):
            coords[u] = [start_x + idx * step_x, y]

    def relax_row(lv_nodes, targets):
        """按目标横坐标靠拢，并保证相邻节点间距 >= step_x 且不越界。"""
        k = len(lv_nodes)
        if k == 0:
            return
        xs = [targets[u] for u in lv_nodes]
        min_x = PAD_X + NODE_W / 2.0
        max_x = canvas_w - PAD_X - NODE_W / 2.0
        # 左到右推开重叠
        xs[0] = max(min_x, min(max_x, xs[0]))
        for i in range(1, k):
            xs[i] = max(xs[i], xs[i - 1] + step_x)
        # 若右端越界则整体左压
        if xs[-1] > max_x:
            xs[-1] = max_x
            for i in range(k - 2, -1, -1):
                xs[i] = min(xs[i], xs[i + 1] - step_x)
        # 居中微调（仅单节点层如根节点直接放正中或父子重心）
        for i, u in enumerate(lv_nodes):
            coords[u][0] = round(xs[i], 1)

    for _ in range(4):
        # 向下拉向父节点重心
        for lv in range(1, max_lv + 1):
            t = {}
            for u in layers[lv]:
                ps = prereqs[u]
                t[u] = sum(coords[p][0] for p in ps) / len(ps) if ps else coords[u][0]
            relax_row(layers[lv], t)
        # 向上拉向子节点重心（根节点保持在正中附近）
        for lv in range(max_lv - 1, 0, -1):
            t = {}
            for u in layers[lv]:
                cs = children[u]
                if cs:
                    t[u] = 0.65 * (sum(coords[c][0] for c in cs) / len(cs)) + 0.35 * coords[u][0]
                else:
                    t[u] = coords[u][0]
            relax_row(layers[lv], t)
        # 第 0 层（无前置根节点）严格水平居中
        if len(layers[0]) == 1:
            coords[layers[0][0]][0] = round(mid_x, 1)

    # 4. 组装前端数据（含主干父节点，便于可选切换）
    nodes = []
    edges = []
    for m in all_lessons:
        lid = m["id"]
        bname, bcolor = _branch_of(lid)
        ps = prereqs[lid]
        primary = None
        if ps:
            primary = max(ps, key=lambda p: (layer[p], 1 if _branch_of(p)[0] == bname else 0, -abs(lid - p)))
        nodes.append({
            "id": lid,
            "t": m["title"],
            "s": curriculum.short_title(m["title"]),
            "lv": m.get("level", ""),
            "g": m.get("group", ""),
            "b": bname,
            "bc": bcolor,
            "k": m.get("kind", "lesson"),
            "min": m.get("minutes", 60),
            "f": m["file"],
            "d": layer[lid],
            "x": coords[lid][0],
            "y": coords[lid][1],
            "p": ps,
            "c": sorted(children[lid]),
            "pp": primary,
        })
        for p in ps:
            edges.append({
                "u": p,
                "v": lid,
                "main": (p == primary),
            })

    return {
        "width": round(canvas_w),
        "height": round(canvas_h),
        "nodeW": NODE_W,
        "nodeH": NODE_H,
        "layerH": LAYER_H,
        "padY": PAD_Y,
        "layers": len(layers),
        "branches": [[name, color] for _, _, name, color in BRANCHES],
        "nodes": nodes,
        "edges": edges,
    }


OVERVIEW_CSS = r"""
html,body{height:100%}
body.ov-page{margin:0;overflow:hidden;display:flex;flex-direction:column;background:var(--bg);color:var(--fg)}
.ov-page .topbar{flex:0 0 auto}
.ov-page .topbar .inner{max-width:none;padding:9px 20px}
.ov-bar{flex:0 0 auto;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;
  padding:10px 20px;background:#fff;border-bottom:1px solid var(--line);font-size:13px;z-index:20;
  transition:margin-left .22s ease}
.ov-stats{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-right:auto}
.ov-pill{display:inline-flex;align-items:center;gap:5px;padding:3px 10px;border-radius:999px;
  border:1px solid var(--line);background:#f7f9fd;color:var(--fg);font-size:12.5px}
.ov-pill b{font-variant-numeric:tabular-nums}
.ov-dot{width:9px;height:9px;border-radius:50%;display:inline-block}
.ov-dot.done{background:#129968}
.ov-dot.ready{background:#1f5fd0}
.ov-dot.todo{background:#94a3b8}
.ov-ctl{display:flex;flex-wrap:wrap;align-items:center;gap:7px}
.ov-input,.ov-sel,.ov-btn{height:32px;border-radius:8px;border:1px solid var(--line);
  background:#fff;color:var(--fg);font-size:12.5px;padding:0 10px;font-family:inherit}
.ov-input{width:170px}
.ov-input:focus,.ov-sel:focus{outline:none;border-color:var(--brand)}
.ov-btn{cursor:pointer;display:inline-flex;align-items:center;gap:4px;font-weight:600;
  transition:background .15s,border-color .15s}
.ov-btn:hover{background:#f3f7ff;border-color:#b9cdf0;color:var(--brand)}
.ov-btn.active{background:var(--brand);border-color:var(--brand);color:#fff}

.ov-stage{position:relative;flex:1 1 auto;overflow:hidden;cursor:grab;
  background-color:#f8fafd;
  background-image:radial-gradient(#d7e0ef 1px,transparent 1px);
  background-size:24px 24px;user-select:none;transition:margin-left .22s ease}
@media(min-width:1180px){
  body.ov-page .topbar .inner{margin-left:332px;max-width:none}
  body.ov-page .ov-bar,body.ov-page .ov-stage{margin-left:332px}
  body.ov-page.sb-collapsed .topbar .inner,
  body.ov-page.sb-collapsed .ov-bar,
  body.ov-page.sb-collapsed .ov-stage{margin-left:0;max-width:none}
}
.ov-stage.dragging{cursor:grabbing}
.ov-world{position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform}
.ov-svg{position:absolute;left:0;top:0;overflow:visible;pointer-events:none}
.ov-band{fill:rgba(31,95,208,.025)}
.ov-band-lbl{font-size:12px;font-weight:700;fill:#8a96aa;font-family:"JetBrains Mono",Consolas,sans-serif}

.ov-edge{fill:none;stroke:#b7c5dc;stroke-width:1.45;opacity:.55}
.ov-edge.e-done{stroke:#28a977;opacity:.72;stroke-width:1.75}
.ov-edge.e-dim{opacity:.08}
.ov-edge.e-up{stroke:#1f5fd0;stroke-width:2.6;opacity:.95}
.ov-edge.e-up.e-done{stroke:#0f9d76}
.ov-edge.e-down{stroke:#d97706;stroke-width:2.35;opacity:.92}
.ov-edge.e-hidden{display:none}

.ov-nodes{position:absolute;left:0;top:0}
.ov-node{position:absolute;border-radius:10px;background:#fff;border:1.5px solid #d5dfef;
  box-shadow:0 1px 4px rgba(15,23,42,.05);padding:7px 9px 6px 11px;cursor:pointer;
  display:flex;flex-direction:column;justify-content:center;gap:3px}
.ov-node::before{content:"";position:absolute;left:0;top:6px;bottom:6px;width:3.5px;
  border-radius:0 3px 3px 0;background:var(--bc,#2563eb)}
.ov-node:hover{border-color:var(--brand);box-shadow:0 6px 18px rgba(31,95,208,.18);z-index:12}
.ov-node.is-root{border-width:2px;border-color:#1f5fd0;box-shadow:0 4px 14px rgba(31,95,208,.16)}
.ov-node.is-ready{border-color:#78a6f0;background:#fbfdff}
.ov-node.is-done{background:#eefaf3;border-color:#28a977;box-shadow:0 2px 8px rgba(15,157,118,.14)}
.ov-node.is-done::before{background:#0f9d76}
.ov-node.is-done .ov-nt{color:#0b5d44}
.ov-node.is-done .ov-no{color:#0b7f5f}
.ov-node.is-dim{opacity:.18}
.ov-node.is-hidden{display:none}
.ov-node.is-focus{border-color:#1f5fd0;border-width:2.2px;box-shadow:0 0 0 4px rgba(31,95,208,.22);z-index:18}
.ov-node.is-up{border-color:#1f5fd0;box-shadow:0 0 0 2px rgba(31,95,208,.18);z-index:14}
.ov-node.is-up.is-done{border-color:#0f9d76;box-shadow:0 0 0 2px rgba(15,157,118,.22)}
.ov-node.is-down{border-color:#d97706;box-shadow:0 0 0 2px rgba(217,119,6,.18);z-index:14}

.ov-top{display:flex;align-items:center;gap:5px;font-size:11px;line-height:1}
.ov-no{font-family:"JetBrains Mono",Consolas,monospace;font-weight:800;color:#4a6085}
.ov-lv{font-size:10px;padding:1px 5px;border-radius:4px;background:#eef3fb;color:#3d5885;
  margin-left:auto;white-space:nowrap}
.ov-node.is-done .ov-lv{background:#d7f2e3;color:#0b6b4f}
.ov-mk{font-size:11.5px;line-height:1}
.ov-nt{font-size:12.5px;font-weight:700;color:#1d2330;white-space:nowrap;overflow:hidden;
  text-overflow:ellipsis;line-height:1.25}

.ov-hint{position:absolute;left:18px;bottom:74px;z-index:15;background:rgba(255,255,255,.92);
  backdrop-filter:blur(6px);border:1px solid var(--line);border-radius:9px;padding:7px 12px;
  font-size:12px;color:var(--muted);pointer-events:none;box-shadow:0 4px 14px rgba(15,23,42,.06)}
.ov-zoom{position:absolute;right:18px;bottom:22px;z-index:25;display:flex;align-items:center;gap:5px;
  background:rgba(255,255,255,.95);backdrop-filter:blur(6px);border:1px solid var(--line);
  border-radius:10px;padding:5px 7px;box-shadow:0 4px 16px rgba(15,23,42,.08)}
.ov-zoom button{width:28px;height:28px;border:1px solid var(--line);border-radius:7px;
  background:#fff;color:var(--fg);font-weight:700;cursor:pointer;font-size:14px}
.ov-zoom button:hover{border-color:var(--brand);color:var(--brand)}
.ov-zoom span{min-width:44px;text-align:center;font-size:12px;font-weight:700;
  color:var(--muted);font-variant-numeric:tabular-nums}

/* 节点详情抽屉卡片 */
.ov-card{position:absolute;right:18px;top:16px;width:330px;max-width:calc(100vw - 36px);
  max-height:calc(100% - 96px);overflow-y:auto;z-index:30;background:#fff;
  border:1px solid var(--line);border-radius:13px;padding:14px 16px;
  box-shadow:0 12px 32px rgba(15,23,42,.14);font-size:13.5px}
.ov-card[hidden]{display:none}
.ov-ch{display:flex;align-items:flex-start;gap:8px}
.ov-ch h3{margin:0;font-size:15.5px;line-height:1.35;flex:1;color:var(--fg)}
.ov-cx{border:none;background:#f1f4f9;color:#5b6577;width:26px;height:26px;border-radius:50%;
  font-size:16px;line-height:1;cursor:pointer;flex:0 0 auto}
.ov-cmeta{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 10px;font-size:12px;color:var(--muted)}
.ov-cmeta span{padding:2px 8px;border-radius:6px;background:#f3f6fc;border:1px solid var(--line)}
.ov-cact{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 12px}
.ov-go{flex:1;display:inline-flex;align-items:center;justify-content:center;gap:5px;
  height:34px;padding:0 12px;border-radius:8px;background:var(--brand);color:#fff;
  font-weight:700;font-size:13px;text-decoration:none}
.ov-go:hover{background:#184fb5;text-decoration:none}
.ov-chk{display:inline-flex;align-items:center;gap:5px;height:34px;padding:0 10px;
  border-radius:8px;border:1px solid var(--line);background:#fff;cursor:pointer;font-size:12.5px}
.ov-chk input{margin:0;accent-color:#0f9d76}
.ov-csec{margin-top:10px;padding-top:9px;border-top:1px dashed var(--line)}
.ov-csec-t{font-size:12px;font-weight:700;color:var(--muted);margin-bottom:6px}
.ov-chips{display:flex;flex-wrap:wrap;gap:5px}
.ov-chip{display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:999px;
  border:1px solid #d5e0f2;background:#f7faff;color:#264069;font-size:12px;cursor:pointer;
  text-decoration:none}
.ov-chip:hover{border-color:var(--brand);background:#eaf2ff}
.ov-chip.done{background:#eefaf3;border-color:#bfe8d3;color:#0d6b52}
.ov-chip.done::after{content:"✓";font-size:10.5px;font-weight:700}

/* 深色主题 */
[data-theme="dark"] .ov-bar{background:#161b22;border-color:var(--line)}
[data-theme="dark"] .ov-pill{background:#1e2630;border-color:var(--line);color:var(--ink-2)}
[data-theme="dark"] .ov-input,[data-theme="dark"] .ov-sel,[data-theme="dark"] .ov-btn{
  background:#1e2630;border-color:var(--line);color:var(--fg)}
[data-theme="dark"] .ov-btn:hover{background:#263140;border-color:var(--brand);color:#9dc0f5}
[data-theme="dark"] .ov-btn.active{background:var(--brand);border-color:var(--brand);color:#fff}
[data-theme="dark"] .ov-stage{background-color:#0f141b;
  background-image:radial-gradient(#243040 1px,transparent 1px)}
[data-theme="dark"] .ov-band{fill:rgba(141,182,216,.04)}
[data-theme="dark"] .ov-band-lbl{fill:#6c7a90}
[data-theme="dark"] .ov-edge{stroke:#46556c;opacity:.48}
[data-theme="dark"] .ov-edge.e-done{stroke:#2bb67d;opacity:.68}
[data-theme="dark"] .ov-edge.e-up{stroke:#6ea8fe;opacity:.96}
[data-theme="dark"] .ov-edge.e-up.e-done{stroke:#3dd69b}
[data-theme="dark"] .ov-edge.e-down{stroke:#f59e0b;opacity:.92}
[data-theme="dark"] .ov-node{background:#18202a;border-color:#2f3c4e;box-shadow:0 2px 8px rgba(0,0,0,.35)}
[data-theme="dark"] .ov-node.is-ready{background:#1a2535;border-color:#446ca8}
[data-theme="dark"] .ov-node.is-done{background:#132a1f;border-color:#2c9e70}
[data-theme="dark"] .ov-node.is-done .ov-nt,[data-theme="dark"] .ov-node.is-done .ov-no{color:#8fceac}
[data-theme="dark"] .ov-no{color:#8fa6c8}
[data-theme="dark"] .ov-nt{color:#e6edf7}
[data-theme="dark"] .ov-lv{background:#232e3d;color:#9eb3d1}
[data-theme="dark"] .ov-node.is-done .ov-lv{background:#1a3d2d;color:#8fceac}
[data-theme="dark"] .ov-hint,[data-theme="dark"] .ov-zoom,[data-theme="dark"] .ov-card{
  background:rgba(22,27,34,.95);border-color:var(--line);color:var(--fg)}
[data-theme="dark"] .ov-zoom button{background:#1f2732;border-color:var(--line);color:var(--fg)}
[data-theme="dark"] .ov-cx{background:#232b35;color:var(--ink-2)}
[data-theme="dark"] .ov-cmeta span,[data-theme="dark"] .ov-chk{background:#1f2732;border-color:var(--line);color:var(--ink-2)}
[data-theme="dark"] .ov-chip{background:#1d2633;border-color:#304057;color:#a9c2e6}
[data-theme="dark"] .ov-chip.done{background:#142b20;border-color:#2a5841;color:#8fceac}
.ov-cbanner{display:flex;align-items:center;justify-content:space-between;gap:8px;
  margin:8px 0 10px;padding:6px 10px;border-radius:8px;font-size:12px;
  background:#eef5ff;border:1px solid #cddff8;color:#244880}
.ov-cbanner button{border:1px solid #b9cdf0;background:#fff;color:#1f5fd0;border-radius:6px;
  padding:2px 8px;font-size:11.5px;font-weight:700;cursor:pointer}
.ov-cbanner button:hover{background:#1f5fd0;color:#fff;border-color:#1f5fd0}
[data-theme="dark"] .ov-cbanner{background:#1a283a;border-color:#2d4563;color:#9dc0f5}
[data-theme="dark"] .ov-cbanner button{background:#233247;border-color:#3a567a;color:#9dc0f5}
[data-theme="dark"] .ov-cbanner button:hover{background:#3b82f6;border-color:#3b82f6;color:#fff}
@media(max-width:720px){
  .ov-hint{display:none}
  .ov-input{width:130px}
}
"""

OVERVIEW_JS = r"""
(function () {
  'use strict';
  var G = window.OVERVIEW_GRAPH;
  if (!G) return;

  var stage = document.getElementById('ovStage');
  var world = document.getElementById('ovWorld');
  var svg = document.getElementById('ovSvg');
  var nodesBox = document.getElementById('ovNodes');
  var card = document.getElementById('ovCard');
  var searchInput = document.getElementById('ovSearch');
  var branchSel = document.getElementById('ovBranch');
  var stateSel = document.getElementById('ovState');
  var zoomLbl = document.getElementById('ovZoomPct');

  var byId = {};
  G.nodes.forEach(function (n) { byId[n.id] = n; });

  var scale = 1, tx = 0, ty = 0;
  var lockedId = null;
  var hoverId = null;
  var filterBranch = '';
  var filterState = 'all';

  var nodeEls = {};
  var edgeEls = [];
  var extraEdges = [];
  var extraGroup = null;
  var hasExtra = false;

  function isDone(id) {
    return !!(window.__ac && window.__ac.isLearned(id));
  }
  function isCh2(id) {
    return !!(window.__ac && window.__ac.isCh2(id));
  }
  function isReady(n) {
    if (isDone(n.id)) return false;
    for (var i = 0; i < n.p.length; i++) {
      if (!isDone(n.p[i])) return false;
    }
    return true;
  }

  function applyTransform() {
    world.style.transform = 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) scale(' + scale.toFixed(4) + ')';
    if (zoomLbl) zoomLbl.textContent = Math.round(scale * 100) + '%';
  }

  function buildScene() {
    world.style.width = G.width + 'px';
    world.style.height = G.height + 'px';
    svg.setAttribute('width', G.width);
    svg.setAttribute('height', G.height);
    svg.setAttribute('viewBox', '0 0 ' + G.width + ' ' + G.height);

    var svgParts = [];
    svgParts.push(
      '<defs>' +
      '<marker id="arr-base" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">' +
      '<path d="M0,1 L7,4 L0,7 z" fill="#9fb0ca"/></marker>' +
      '<marker id="arr-done" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">' +
      '<path d="M0,1 L7,4 L0,7 z" fill="#28a977"/></marker>' +
      '<marker id="arr-up" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">' +
      '<path d="M0,1 L7,4 L0,7 z" fill="#1f5fd0"/></marker>' +
      '<marker id="arr-down" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">' +
      '<path d="M0,1 L7,4 L0,7 z" fill="#d97706"/></marker>' +
      '</defs>'
    );

    // 层级背景带（自上而下）
    for (var lv = 0; lv < G.layers; lv++) {
      var by = G.padY + lv * G.layerH - 18;
      if (lv % 2 === 1) {
        svgParts.push('<rect class="ov-band" x="0" y="' + by + '" width="' + G.width + '" height="' + G.layerH + '"/>');
      }
      var lbl = lv === 0 ? 'L0 · 零基础根' : ('L' + lv);
      svgParts.push('<text class="ov-band-lbl" x="18" y="' + (G.padY + lv * G.layerH + G.nodeH / 2 + 4) + '">' + lbl + '</text>');
    }

    // 仅渲染主干树连线（161 条），避免全依赖密集连线导致渲染卡顿
    var halfH = G.nodeH / 2;
    function edgePath(e) {
      var u = byId[e.u], v = byId[e.v];
      if (!u || !v) return '';
      var x1 = u.x, y1 = u.y + halfH;
      var x2 = v.x, y2 = v.y - halfH - 2;
      var dy = Math.max(36, (y2 - y1) * 0.48);
      return 'M' + x1 + ',' + y1 + ' C' + x1 + ',' + (y1 + dy) + ' ' + x2 + ',' + (y2 - dy) + ' ' + x2 + ',' + y2;
    }

    var mainEdges = [];
    extraEdges = [];
    G.edges.forEach(function (e) {
      if (e.main) {
        var idx = mainEdges.length;
        mainEdges.push(e);
        var d = edgePath(e);
        if (d) svgParts.push('<path id="oe' + idx + '" class="ov-edge" d="' + d + '" marker-end="url(#arr-base)"/>');
      } else {
        extraEdges.push({ u: e.u, v: e.v, d: edgePath(e) });
      }
    });
    svgParts.push('<g id="ovExtraEdges"></g>');
    svg.innerHTML = svgParts.join('');
    edgeEls = mainEdges.map(function (e, idx) { return { e: e, el: document.getElementById('oe' + idx) }; });
    extraGroup = document.getElementById('ovExtraEdges');

    // 章节节点
    var frag = document.createDocumentFragment();
    G.nodes.forEach(function (n) {
      var el = document.createElement('div');
      el.className = 'ov-node' + (n.d === 0 ? ' is-root' : '');
      el.style.left = (n.x - G.nodeW / 2) + 'px';
      el.style.top = (n.y - G.nodeH / 2) + 'px';
      el.style.width = G.nodeW + 'px';
      el.style.height = G.nodeH + 'px';
      el.style.setProperty('--bc', n.bc);
      el.setAttribute('data-id', n.id);
      el.title = (n.id < 10 ? '0' + n.id : n.id) + ' · ' + n.t + '（' + n.g + '）';
      el.innerHTML =
        '<div class="ov-top">' +
          '<span class="ov-no">' + (n.id < 10 ? '0' + n.id : n.id) + '</span>' +
          '<span class="ov-mk" data-mk></span>' +
          '<span class="ov-lv">' + esc(n.lv) + '</span>' +
        '</div>' +
        '<div class="ov-nt">' + esc(n.s) + '</div>';

      el.addEventListener('mouseenter', function () {
        if (lockedId === null) { hoverId = n.id; paintHighlight(); }
      });
      el.addEventListener('mouseleave', function () {
        if (lockedId === null && hoverId === n.id) { hoverId = null; paintHighlight(); }
      });
      el.addEventListener('click', function (ev) {
        ev.stopPropagation();
        selectNode(n.id);
      });
      el.addEventListener('dblclick', function (ev) {
        ev.stopPropagation();
        location.href = n.f;
      });

      nodeEls[n.id] = el;
      frag.appendChild(el);
    });
    nodesBox.appendChild(frag);
  }

  function esc(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function collectAncestors(id) {
    var set = {}, stack = [id];
    while (stack.length) {
      var u = stack.pop();
      var n = byId[u];
      if (!n) continue;
      for (var i = 0; i < n.p.length; i++) {
        var p = n.p[i];
        if (!set[p]) { set[p] = true; stack.push(p); }
      }
    }
    return set;
  }

  function collectDirectDown(id) {
    var set = {};
    var n = byId[id];
    if (n) n.c.forEach(function (c) { set[c] = true; });
    return set;
  }

  function matchesFilter(n) {
    if (filterBranch && n.b !== filterBranch) return false;
    if (filterState === 'done' && !isDone(n.id)) return false;
    if (filterState === 'ready' && !isReady(n)) return false;
    if (filterState === 'todo' && isDone(n.id)) return false;
    return true;
  }

  function paintStates() {
    var doneCnt = 0, readyCnt = 0, todoCnt = 0;
    G.nodes.forEach(function (n) {
      var el = nodeEls[n.id];
      var d = isDone(n.id), c2 = isCh2(n.id), r = isReady(n);
      if (d) doneCnt++;
      else if (r) readyCnt++;
      else todoCnt++;
      el.classList.toggle('is-done', d);
      el.classList.toggle('is-ready', r);
      var mk = el.querySelector('[data-mk]');
      if (mk) mk.textContent = (d && c2) ? '🌟' : (d ? '⭐' : '');
    });
    var sd = document.getElementById('ovDone');
    var sr = document.getElementById('ovReady');
    var st = document.getElementById('ovTodo');
    if (sd) sd.textContent = doneCnt + ' / ' + G.nodes.length;
    if (sr) sr.textContent = readyCnt;
    if (st) st.textContent = todoCnt;

    paintHighlight();
    if (lockedId !== null) renderCard(lockedId);
  }

  function paintHighlight() {
    var locked = lockedId !== null;
    var active = locked ? lockedId : hoverId;
    var anc = active !== null ? collectAncestors(active) : null;
    var down = active !== null ? collectDirectDown(active) : null;
    var filtering = !!(filterBranch || filterState !== 'all');

    G.nodes.forEach(function (n) {
      var el = nodeEls[n.id];
      var focus = (active === n.id);
      var up = !!(anc && anc[n.id]);
      var dn = !!(down && down[n.id]);
      var hide = false;
      var dim = false;
      if (locked) {
        // 选中节点：只展示本节点、其全部前置节点及其直接相连的子节点，隐藏其他上级节点的无关下级节点
        hide = !(focus || up || dn);
      } else if (active !== null) {
        // 悬停预览：高亮本节点、前置链路及其直接相连的子节点
        dim = !(focus || up || dn);
      } else if (filtering) {
        dim = !matchesFilter(n);
      }
      el.classList.toggle('is-focus', focus);
      el.classList.toggle('is-up', up);
      el.classList.toggle('is-down', dn);
      el.classList.toggle('is-hidden', hide);
      el.classList.toggle('is-dim', dim);
    });

    edgeEls.forEach(function (item) {
      var e = item.e, el = item.el;
      if (!el) return;

      var bothDone = isDone(e.u) && isDone(e.v);
      var isUp = false, isDown = false, isDim = false, hide = false;
      if (locked) {
        // 仅保留「前置祖先 -> 选中节点」与「选中节点 -> 直接子节点」的边
        isUp = !!(anc[e.u] && (e.v === lockedId || anc[e.v]));
        isDown = !!(e.u === lockedId && down[e.v]);
        hide = !(isUp || isDown);
      } else if (active !== null) {
        isUp = !!(anc[e.u] && (e.v === active || anc[e.v]));
        isDown = !!(e.u === active && down[e.v]);
        isDim = !(isUp || isDown);
      } else if (filtering) {
        isDim = !(matchesFilter(byId[e.u]) && matchesFilter(byId[e.v]));
      }
      el.classList.toggle('e-hidden', hide);
      if (hide) return;
      el.classList.toggle('e-done', bothDone);
      el.classList.toggle('e-up', isUp);
      el.classList.toggle('e-down', isDown);
      el.classList.toggle('e-dim', isDim);

      var mk = isUp ? (bothDone ? 'arr-done' : 'arr-up')
        : (isDown ? 'arr-down' : (bothDone ? 'arr-done' : 'arr-base'));
      el.setAttribute('marker-end', 'url(#' + mk + ')');
    });

    // 按需补画少量跨分支连线：选中时补画前置链路与直接子节点边；悬停时仅补画直接子节点边
    if (extraGroup) {
      if (active !== null) {
        var extraHtml = [];
        for (var k = 0; k < extraEdges.length; k++) {
          var ex = extraEdges[k];
          var exUp = locked && !!(anc[ex.u] && (ex.v === lockedId || anc[ex.v]));
          var exDown = !!(ex.u === active && down[ex.v]);
          if (exUp) {
            var exDone = isDone(ex.u) && isDone(ex.v);
            extraHtml.push('<path class="ov-edge e-up' + (exDone ? ' e-done' : '') +
              '" d="' + ex.d + '" marker-end="url(#' + (exDone ? 'arr-done' : 'arr-up') + ')"/>');
          } else if (exDown) {
            extraHtml.push('<path class="ov-edge e-down" d="' + ex.d + '" marker-end="url(#arr-down)"/>');
          }
        }
        extraGroup.innerHTML = extraHtml.join('');
        hasExtra = extraHtml.length > 0;
      } else if (hasExtra) {
        extraGroup.innerHTML = '';
        hasExtra = false;
      }
    }
  }

  function renderCard(id) {
    var n = byId[id];
    if (!n) return;
    var done = isDone(id), ch2 = isCh2(id);
    var ancCount = Object.keys(collectAncestors(id)).length;
    var no = id < 10 ? '0' + id : '' + id;
    var preHtml = n.p.length
      ? n.p.map(function (pid) {
          var pm = byId[pid];
          return '<button type="button" class="ov-chip' + (isDone(pid) ? ' done' : '') +
            '" data-jump="' + pid + '">' + (pid < 10 ? '0' + pid : pid) + ' ' + esc(pm.s) + '</button>';
        }).join('')
      : '<span class="ov-chip done">零基础起步 · 根节点</span>';
    var nextHtml = n.c.length
      ? n.c.map(function (cid) {
          var cm = byId[cid];
          return '<button type="button" class="ov-chip' + (isDone(cid) ? ' done' : '') +
            '" data-jump="' + cid + '">' + (cid < 10 ? '0' + cid : cid) + ' ' + esc(cm.s) + '</button>';
        }).join('')
      : '<span style="font-size:12px;color:var(--muted)">已是该学习分支的终点章节</span>';

    card.innerHTML =
      '<div class="ov-ch">' +
        '<h3>' + no + ' · ' + esc(n.t) + '</h3>' +
        '<button type="button" class="ov-cx" id="ovCardClose" title="关闭并恢复全图">×</button>' +
      '</div>' +
      '<div class="ov-cbanner">' +
        '<span>已聚焦：<b>' + ancCount + '</b> 个前置 · <b>' + n.c.length + '</b> 个直接子节点</span>' +
        '<button type="button" id="ovResetAll">恢复全图</button>' +
      '</div>' +
      '<div class="ov-cmeta">' +
        '<span>' + esc(n.b) + '</span>' +
        '<span>' + esc(n.lv) + '</span>' +
        '<span>第 ' + n.d + ' 层</span>' +
        '<span>约 ' + n.min + ' 分钟</span>' +
      '</div>' +
      '<div class="ov-cact">' +
        '<a class="ov-go" href="' + n.f + '">进入本节 →</a>' +
        '<label class="ov-chk"><input type="checkbox" id="ovChkL"' + (done ? ' checked' : '') + '>已学 ⭐</label>' +
        '<label class="ov-chk"><input type="checkbox" id="ovChkC"' + (ch2 ? ' checked' : '') + '>挑战2 🌟</label>' +
      '</div>' +
      '<div class="ov-csec"><div class="ov-csec-t">直接前置章节（' + n.p.length + '）</div><div class="ov-chips">' + preHtml + '</div></div>' +
      '<div class="ov-csec"><div class="ov-csec-t">学完可解锁后续章节（' + n.c.length + '）</div><div class="ov-chips">' + nextHtml + '</div></div>';
    card.hidden = false;

    function clearSelection() {
      lockedId = null; card.hidden = true; paintHighlight();
    }
    document.getElementById('ovCardClose').addEventListener('click', clearSelection);
    document.getElementById('ovResetAll').addEventListener('click', clearSelection);
    document.getElementById('ovChkL').addEventListener('change', function (e) {
      if (window.__ac && window.__ac.toggle) window.__ac.toggle(id, 'learned', e.target.checked);
    });
    document.getElementById('ovChkC').addEventListener('change', function (e) {
      if (window.__ac && window.__ac.toggle) window.__ac.toggle(id, 'ch2', e.target.checked);
    });
    Array.prototype.forEach.call(card.querySelectorAll('[data-jump]'), function (btn) {
      btn.addEventListener('click', function () {
        var tid = parseInt(btn.getAttribute('data-jump'), 10);
        selectNode(tid);
        centerOn(tid, Math.max(scale, 0.85));
      });
    });
  }

  function selectNode(id) {
    lockedId = id;
    hoverId = null;
    paintHighlight();
    renderCard(id);
  }

  function centerOn(id, targetScale) {
    var n = byId[id];
    if (!n) return;
    var rect = stage.getBoundingClientRect();
    if (targetScale) scale = Math.max(0.18, Math.min(1.8, targetScale));
    tx = rect.width / 2 - n.x * scale;
    ty = rect.height * 0.32 - n.y * scale;
    applyTransform();
  }

  function fitAll() {
    var rect = stage.getBoundingClientRect();
    if (lockedId !== null) {
      var anc = collectAncestors(lockedId);
      var down = collectDirectDown(lockedId);
      var minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
      G.nodes.forEach(function (n) {
        if (n.id !== lockedId && !anc[n.id] && !down[n.id]) return;
        minX = Math.min(minX, n.x - G.nodeW / 2);
        maxX = Math.max(maxX, n.x + G.nodeW / 2);
        minY = Math.min(minY, n.y - G.nodeH / 2);
        maxY = Math.max(maxY, n.y + G.nodeH / 2);
      });
      var bw = Math.max(G.nodeW, maxX - minX + 80);
      var bh = Math.max(G.nodeH, maxY - minY + 80);
      scale = Math.max(0.22, Math.min(1.05, Math.min((rect.width - 60) / bw, (rect.height - 60) / bh)));
      tx = rect.width / 2 - ((minX + maxX) / 2) * scale;
      ty = rect.height / 2 - ((minY + maxY) / 2) * scale;
      applyTransform();
      return;
    }
    var sx = (rect.width - 40) / G.width;
    var sy = (rect.height - 40) / G.height;
    scale = Math.max(0.18, Math.min(1.0, Math.min(sx, sy)));
    tx = (rect.width - G.width * scale) / 2;
    ty = Math.max(16, (rect.height - G.height * scale) / 2);
    applyTransform();
  }

  function focusRoot() {
    var root = G.nodes[0];
    if (!root) return;
    var rect = stage.getBoundingClientRect();
    scale = 0.85;
    tx = rect.width / 2 - root.x * scale;
    ty = 26 - (root.y - G.nodeH / 2) * scale;
    applyTransform();
  }

  function zoomAt(factor, cx, cy) {
    var next = Math.max(0.18, Math.min(1.8, scale * factor));
    var ratio = next / scale;
    tx = cx - (cx - tx) * ratio;
    ty = cy - (cy - ty) * ratio;
    scale = next;
    applyTransform();
  }

  // 拖拽平移 + 滚轮缩放
  var dragging = false, sx0 = 0, sy0 = 0, tx0 = 0, ty0 = 0, moved = false;
  stage.addEventListener('mousedown', function (e) {
    if (e.button !== 0) return;
    if (e.target.closest && (e.target.closest('.ov-card') || e.target.closest('.ov-zoom'))) return;
    dragging = true; moved = false;
    sx0 = e.clientX; sy0 = e.clientY; tx0 = tx; ty0 = ty;
    stage.classList.add('dragging');
  });
  window.addEventListener('mousemove', function (e) {
    if (!dragging) return;
    var dx = e.clientX - sx0, dy = e.clientY - sy0;
    if (Math.abs(dx) > 3 || Math.abs(dy) > 3) moved = true;
    tx = tx0 + dx; ty = ty0 + dy;
    applyTransform();
  });
  window.addEventListener('mouseup', function () {
    if (!dragging) return;
    dragging = false;
    stage.classList.remove('dragging');
  });
  stage.addEventListener('click', function () {
    if (moved) return;
    if (lockedId !== null) { lockedId = null; card.hidden = true; paintHighlight(); }
  });
  stage.addEventListener('wheel', function (e) {
    e.preventDefault();
    var rect = stage.getBoundingClientRect();
    var factor = e.deltaY < 0 ? 1.12 : 0.89;
    zoomAt(factor, e.clientX - rect.left, e.clientY - rect.top);
  }, { passive: false });

  // 工具栏交互
  document.getElementById('ovZoomIn').addEventListener('click', function () {
    var r = stage.getBoundingClientRect(); zoomAt(1.2, r.width / 2, r.height / 2);
  });
  document.getElementById('ovZoomOut').addEventListener('click', function () {
    var r = stage.getBoundingClientRect(); zoomAt(0.83, r.width / 2, r.height / 2);
  });
  document.getElementById('ovFit').addEventListener('click', fitAll);
  document.getElementById('ovRoot').addEventListener('click', focusRoot);

  branchSel.addEventListener('change', function () {
    filterBranch = branchSel.value;
    lockedId = null; card.hidden = true;
    paintHighlight();
  });
  stateSel.addEventListener('change', function () {
    filterState = stateSel.value;
    lockedId = null; card.hidden = true;
    paintHighlight();
  });

  function locateQuery() {
    var q = (searchInput.value || '').trim().toLowerCase();
    if (!q) return;
    var num = /^\d{1,3}$/.test(q) ? parseInt(q, 10) : -1;
    var hit = null;
    if (num > 0 && byId[num]) hit = byId[num];
    if (!hit) {
      for (var i = 0; i < G.nodes.length; i++) {
        var n = G.nodes[i];
        if (n.t.toLowerCase().indexOf(q) >= 0 || n.s.toLowerCase().indexOf(q) >= 0) {
          hit = n; break;
        }
      }
    }
    if (hit) {
      selectNode(hit.id);
      centerOn(hit.id, 0.92);
    }
  }
  searchInput.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { e.preventDefault(); locateQuery(); }
  });
  document.getElementById('ovFind').addEventListener('click', locateQuery);

  window.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && lockedId !== null) {
      lockedId = null; card.hidden = true; paintHighlight();
    }
  });

  // 初始化
  buildScene();
  window.__acOnChange = paintStates;
  paintStates();
  // 默认先聚焦顶层根节点（自上而下清晰可见），支持一键「适应全屏」看完整 162 节全景
  focusRoot();
  requestAnimationFrame(focusRoot);
  window.addEventListener('resize', function () { applyTransform(); });
})();
"""


def render_overview(all_lessons, outdir):
    """生成 overview.html（学习总览 · 自顶向下依赖树状图）。"""
    graph = _compute_layout(all_lessons)
    branch_opts = ['<option value="">全部分支（162 节）</option>']
    for name, _color in graph["branches"]:
        branch_opts.append('<option value="%s">%s</option>' % (html.escape(name), html.escape(name)))

    page = """<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>学习总览 · 算竞教程</title>
<meta name="description" content="算竞教程 162 节自顶向下前置知识依赖树状图：零基础节点为根，已完成章节高亮绿色。">
<link rel="stylesheet" href="assets/style.css">
<style>{css}</style>
<script>(function () {{ try {{ var t = localStorage.getItem('ac.theme');
if (t === 'light' || t === 'dark') {{ document.documentElement.setAttribute('data-theme', t);
document.documentElement.style.colorScheme = t; }} }} catch (e) {{}} }})();</script>
</head><body class="ov-page" data-lesson="overview" data-root="">
<div class="topbar"><div class="inner">
  <a href="overview.html" style="font-weight:700;color:var(--brand)">🌳 学习总览</a>
  <span style="color:var(--line)">|</span>
  <a href="index.html">📑 课程目录</a>
  <span class="spacer"></span>
  <span>自顶向下知识依赖树 · 全部 {total} 节</span>
  <span class="spacer"></span>
  <a href="../index.html">算法分区</a>
  <button class="theme-btn" data-theme-toggle type="button" aria-label="切换深浅色" title="切换深浅色">◐</button>
</div></div>

<div class="ov-bar">
  <div class="ov-stats">
    <span class="ov-pill"><i class="ov-dot done"></i>已完成 <b id="ovDone">—</b></span>
    <span class="ov-pill"><i class="ov-dot ready"></i>前置已齐 <b id="ovReady">—</b></span>
    <span class="ov-pill"><i class="ov-dot todo"></i>待解锁 <b id="ovTodo">—</b></span>
    <span class="ov-pill">主干树 <b>{main_edges}</b> 条连线 · 共 <b>{layers}</b> 层</span>
  </div>
  <div class="ov-ctl">
    <input id="ovSearch" class="ov-input" type="search" placeholder="定位节号或标题，如 84 / LCT">
    <button type="button" class="ov-btn" id="ovFind">定位</button>
    <select id="ovBranch" class="ov-sel" aria-label="按专题分支筛选">{branch_opts}</select>
    <select id="ovState" class="ov-sel" aria-label="按完成状态筛选">
      <option value="all">全部状态</option>
      <option value="done">仅看已完成（绿）</option>
      <option value="ready">仅看当前可学</option>
      <option value="todo">仅看未完成</option>
    </select>
    <button type="button" class="ov-btn" id="ovRoot">回到根节点 01</button>
    <button type="button" class="ov-btn" id="ovFit">适应全屏</button>
  </div>
</div>

<div class="ov-stage" id="ovStage">
  <div class="ov-world" id="ovWorld">
    <svg class="ov-svg" id="ovSvg"></svg>
    <div class="ov-nodes" id="ovNodes"></div>
  </div>
  <div class="ov-card" id="ovCard" hidden></div>
  <div class="ov-hint">拖拽平移 · 滚轮缩放 · 悬停或单击节点展示其前置与直接子节点（点空白或 Esc 恢复）· 双击直达章节</div>
  <div class="ov-zoom">
    <button type="button" id="ovZoomOut" title="缩小">−</button>
    <span id="ovZoomPct">100%</span>
    <button type="button" id="ovZoomIn" title="放大">+</button>
  </div>
</div>

<script>window.OVERVIEW_GRAPH={graph_json};</script>
<script src="assets/toc.js"></script>
<script src="assets/app.js"></script>
<script>{js}</script>
</body></html>
""".format(
        css=OVERVIEW_CSS,
        total=len(all_lessons),
        main_edges=sum(1 for e in graph["edges"] if e["main"]),
        layers=graph["layers"],
        branch_opts="".join(branch_opts),
        graph_json=json.dumps(graph, ensure_ascii=False, separators=(",", ":")),
        js=OVERVIEW_JS,
    )

    out_path = os.path.join(outdir, "overview.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    print("  · 学习总览：%s（%d 节点 / %d 连线 / %d 层）"
          % (os.path.basename(out_path), len(graph["nodes"]), len(graph["edges"]), graph["layers"]))
    return out_path
