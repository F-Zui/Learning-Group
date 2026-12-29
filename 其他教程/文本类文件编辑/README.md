# Markdown 使用与编辑教程

《Markdown 使用与编辑教程》是一份可离线阅读的交互式学习模块，位于 `其他教程/文本类文件编辑/`。它把 Markdown 按**功能的实现方式与输入格式**拆成 4 个部分、8 章、16 节：每一节先给出可复制的源码，再展示本页实时渲染结果，最后说明方言边界、常见错误与练习。

- 打开方式：双击 [`index.html`](index.html)，或运行 `python -m http.server` 后访问本目录。
- 入口导航：[其他教程分区页](../index.html) · [Learning Group 总目录](../../index.html)。
- 公式引擎：本地 MathJax（`assets/mathjax/tex-svg.js`），不请求外部网络；配置为 `$...$` 行内、`$$...$$` 行间。

## 内容结构

| 部分 | 章 | 节 | 核心 |
|---|---|---|---|
| I 文本基础 | 1 开始写作 | 1.1 从 .md 到页面 | 纯文本、解析器、方言、编辑闭环 |
| | 2 文本的块与行内格式 | 2.1 标题、段落与换行 | ATX 标题、空行分段、硬换行、分隔线 |
| | | 2.2 强调、转义与行内写法 | 粗斜体、删除线、反斜杠转义、实体 |
| | | 2.3 列表、引用与任务清单 | 嵌套与续行、引用、GFM 任务 |
| II 结构化与资源 | 3 表格与扩展块 | 3.1 表格、脚注与 HTML 扩展 | 对齐、管道转义、脚注、details |
| | 4 链接与锚点 | 4.1 链接语法 | 行内、引用式、自动链接 |
| | | 4.2 路径与锚点 | 相对路径、URL 编码、标题锚点、自定义 id |
| | 5 文件、图片与媒体 | 5.1 图片、替代文本与图注 | alt/title、引用式图片、HTML figure |
| | | 5.2 附件、下载与文件嵌入 | 普通链接、download、PDF、音视频、资源管理 |
| III 代码与公式 | 6 代码 | 6.1 行内代码与转义 | 反引号计数、边界空格、字面显示 |
| | | 6.2 围栏代码块与语言标记 | 围栏嵌套、波浪线、高亮、diff/Mermaid |
| | 7 LaTeX 数学公式 | 7.1 公式定界符 | 行内与行间、货币符号歧义 |
| | | 7.2 符号、上下标与分式 | 分组、根式、希腊字母、运算符、字体 |
| | | 7.3 矩阵、分段函数与多行对齐 | matrix、cases、aligned、编号 |
| | | 7.4 公式进阶与排错 | 括号、重音、间距、宏、引擎差异 |
| IV 交付 | 8 交付与维护 | 8.1 从草稿到交付 | 项目树、YAML front matter、版本与验收 |

预期读者：需要写课程笔记、项目 README、技术文档或实验报告的初学者与自学者。默认读者会使用键盘与文本编辑器，不需要编程基础；第 6、7 章适合作为查阅手册。

## 方言范围

教程内容明确区分三类能力，不把平台特性冒充为 Markdown 标准：

1. **CommonMark 核心**：标题、段落、强调、列表、引用、链接、图片、行内代码、围栏代码块、转义、实体、原生 HTML 等。
2. **GFM 扩展**：表格、任务清单、删除线、脚注、自动链接字面量；不同平台支持程度不同。
3. **数学扩展**：`$...$`、`$$...$$` 由 MathJax 渲染；本页未启用 `\(...\)`、`\[...\]`，也未加载 Mermaid、mhchem 等插件。正文在必要处说明这些边界与降级写法。

HTML 页面的源码规则与纯 `.md` 不同：手写本教程的 `sections/*.html` 时，公式或示例里的 `<`、`>`、`&` 必须按 HTML 规则转义；写成纯 `.md` 时按 Markdown/TeX 规则书写。第 7.3、7.4 节专门辨析了这一点。

## 目录

```text
其他教程/文本类文件编辑/
├── index.html                 入口：目录、检索、进度、主题（由 build.py 生成）
├── README.md                  本说明
├── sections/                  16 节正文，一文件一节
│   ├── 1-1.html … 8-1.html
├── assets/
│   ├── style.css / app.js / theme.js   公共引擎，保持标准模板原样
│   ├── course.css             本课程新增：源码/渲染对照、代码块、行内代码等
│   ├── favicon.svg            站点图标
│   ├── demo-blueprint.svg     第 5 章真实图片示例
│   ├── toc.js / search-index.js        由 build.py 生成
│   └── mathjax/tex-svg.js     本地 MathJax
├── examples/
│   ├── 公式速查.md            可打开的真实 Markdown 示例
│   └── 示例附件.txt           下载与附件链接的真实目标
└── tools/
    ├── curriculum.py          唯一结构数据源
    ├── build.py               生成 index.html、toc.js、search-index.js，并回填检索锚点
    ├── searchindex.py         模板自带：正文锚点与索引提取
    └── check.py               本课程自检：结构、对照图、例题、公式定界符、链接与锚点
```

## 新增或修改一节

1. 在 `tools/curriculum.py` 的 `CHAPTERS` 中登记 `(编号, 标题, 一句话核心, 难度)`；编号决定文件名。
2. 在 `sections/` 新建 `<编号>.html`（点换连字符），遵循下列骨架与组件。
3. 运行构建与自检：

```powershell
python tools/build.py
python tools/check.py
```

不要手改 `index.html`、`assets/toc.js`、`assets/search-index.js`，它们由 `tools/build.py` 重建。不要修改 `assets/style.css`、`assets/app.js`、`assets/theme.js`；本课程需要的样式只写在 `assets/course.css`。

## 节页面骨架

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>2.1 节标题 · Markdown 使用与编辑教程</title>
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<script src="../assets/theme.js"></script>
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../assets/course.css">
<script src="../assets/toc.js"></script>
<script defer src="../assets/app.js"></script>
</head>
<body data-sec="2.1">
<main class="content">
<header class="sec-head">
  <h1>节标题</h1>
  <p class="lede">一句话说明本节解决什么问题。</p>
  <div class="meta">
    <span>第 2 章 · 章名</span><span>难度 <b>●○○</b></span>
    <span>前置：…</span><span>关键词：<b>关键词一</b> · <b>关键词二</b></span>
  </div>
</header>
<h2 id="s1"><span class="num">一</span>标题</h2>
...
<ol class="exs">…至少三题，每题 .idea 与 .ans…</ol>
<div class="keybox"><div class="kb-h">一页纸</div><ul>…</ul></div>
</main>
</body>
</html>
```

要求：`h2` 的 id 必须 `s1…sN` 连续；`title`、文件名、`data-sec` 三处编号一致；每节至少 2 幅带有效图注的 `<figure>`（其中至少一幅是本课程的源码对照 `figure.io`）、2 个 `.ex` 例题（各有 `.ex-h` 与 `.sol`）、3 道习题、1 个 `.think` 思考点、1 个 `.keybox` 一页纸。正文目标不少于 600 个汉字。

目前 16 节每节均有 2–4 个 `.ex` 例题、3–4 道习题；多数节有 2–4 幅源码/渲染对照图，第 8.1 节为 1 幅对照图加 1 幅手绘 SVG 流程图，第 1、6 章另有手绘 SVG 结构或流程图。`build.py` 会把每节的正文块、标题、重点标签写入检索索引。

## 本课程专用组件（`assets/course.css`）

### 1. 源码 / 渲染对照图 `figure.io`

```html
<figure class="io">
  <div class="io-bar"><span class="io-tag">输入</span>说明</div>
<pre class="md-src"><code>## 这里是 Markdown 源码，&lt; 与 &amp; 要按 HTML 转义</code></pre>
  <div class="io-bar out"><span class="io-tag">输出</span>说明</div>
  <div class="io-out">
    <p>此处放渲染后的真实 HTML；行内公式写 $x^2$，行间公式写 $$…$$。</p>
  </div>
  <figcaption>图注必须写清“对照哪一处、能看出什么”。</figcaption>
</figure>
```

- `pre.md-src` 是深色源码条，内容在 HTML 中字面显示，不参与 MathJax（`pre`、`code` 被引擎跳过）。源码中的 `<` 必须写成 `&lt;`，`&` 写成 `&amp;`；要显示 `\\`、`\$` 等反斜杠组合直接照写。
- `.io-out` 是实际的 HTML 渲染结果，可以放 mock 标题 `.md-h .md-h1/.md-h2/.md-h3/.md-h4`、链接、表格 `.tbl`、任务列表 `.task-list`、`details.deep` 等。`figure.io` 自动参与全文图号。
- `.io-out` 内的公式用真实 `$...$` / `$$...$$`；只要 MathJax 的定界符成对即可，不要把公式放进 `<code>`，否则只显示源码。
- 不要在一个 `figure` 内嵌套另一个 `figure`；处理后的示例若需要图注，用 `.mini-fig` 的 `div` 结构。

### 2. 渲染后的代码块（高亮为手工示意）

```html
<div class="codeblock">
  <div class="codeblock-h"><span>python</span><span>说明</span></div>
  <pre class="out-code"><code><span class="t-kw">def</span> <span class="t-fn">add</span>(a, b):
    <span class="t-kw">return</span> a + b</code></pre>
</div>
```

- 可用着色类：`.t-kw`、`.t-fn`、`.t-num`、`.t-str`、`.t-cm`、`.t-ty`；diff 用 `.d-add`、`.d-del`、`.d-ctx`。
- 这是教学示意的手工着色，不是页面运行时高亮库；`python` 角标来自外层 `.codeblock-h`，代码本身仍是纯文本。
- Mermaid 在本课程未加载渲染插件，因此第 6.2 节明确展示其“降级为普通代码块”的实际结果，不可写成已渲染图表。

### 3. 其他

- 模板自带提示盒 `.def`、`.why`、`.insight`、`.warn`、`.note` 必须带 `<span class="tag">…</span>`。
- 普通正文里的 `.io-out` 以外公式直接写 `$...$`，并遵循 HTML 实体规则；代码块内的公式不渲染。
- 本课程额外增加 `assets/favicon.svg` 与 `.io` 的图注样式；未改动公共引擎。

## 真实性约定

- 可点击的本地示例必须指向真实存在的文件或锚点：`examples/公式速查.md`、`examples/示例附件.txt`、`assets/demo-blueprint.svg` 都是真实资产。`examples/` 同时是课程交付资源的示例。
- `check.py` 只检查真实 HTML 标记中的链接与 id；`pre`/`code` 中展示的模板源码（如 `href="附件路径"`）不会被误判为待检查链接。公式定界符同样只在代码环境之外统计。
- 第 5.2 节的音视频标签只是语法模板，未放置不存在的真实媒体，不伪装成已渲染播放器；第 6.2 节的 Mermaid 明确说明本页不渲染。
- 本课程不涉及其他分区课程的内容；`index.html` 与检索索引由工具生成，其他教程分区页与根目录总导航页为手工维护。

## 自检与验收

```text
python tools/build.py   → sections: 16 | index.html + toc.js + search-index.js written
python tools/check.py   → 16/16 通过
```

`check.py` 检查：编号/标题/主题引用、`h2` 顺序、至少两幅图与图注、对照图存在、例题与解答数量、提示块标签、习题思路与答案、思考点、一页纸、公式定界符与 HTML 转义、真实本地链接/图片/锚点、重复 id、正文汉字量（不足给出警告）。

浏览器验收建议：在浅色/深色与 390px 窄屏下打开目录和若干节，确认公式无红色错误、图片实际加载、目录/侧栏/检索可用。本课程交付时已在 Chromium 中逐页检查 16 节渲染、MathJax 容器数量与错误节点、侧栏与上下节导航、深浅主题、桌面与窄屏横向溢出。
