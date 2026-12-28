# 2026 冬季补题清单

Codeforces × 洛谷 × 牛客的**纯题解册**，以 `模板/算法类模板` 为版式基础：只保留每题的中文题意与题解，省去推导卡、落地卡、复现、自测等教学模块。全部操作在 `cf-bands` 分支。

## 内容

- **112 题**：Codeforces 69 题 + 洛谷 36 题 + 牛客 7 题；
- **8 章**：按主要题型与难度粗分，章内由易到难排列；
- 每题只标 **一个**「前置知识」标签，取自 `深入学习` 的 65 个前置知识模块索引，并可直接点回原模块；
- Codeforces 英文题给完整中文翻译（含输入输出、约束、样例）；洛谷/牛客中文原题不重复贴题面，只留原题链接；
- 每题都有思路、关键正确性说明、复杂度和完整 C++17 代码；代码默认折叠；
- 静态离线可用，保留模板的左侧章节栏、右侧本节目录、全文检索、⭐ 章节进度、深浅色切换；数学公式用随课附带的 MathJax 离线渲染。

### 来源与去重

覆盖用户列出的 7 场洛谷比赛、13 场 Codeforces 比赛与 1 场牛客比赛；`311136` 只取 C、D；`2300` 不取 A、B；牛客 `145932` 不取 A、C、E、G、H、L、M；其余 Codeforces 按指定题号略去 A/B/C 等。

- 同题只留一张卡：`2280 C–F` 与 `2279 A–D` 相同；`2302 A/B/C/D1` 与 `2304 D/F2/H/G2` 相同（题卡上写明同题号）。
- 经用户许可略去 **8 道来源难度为入门的题**：CF rating 800 的 4 题（`2283A/B`、`2284A1/A2`）与洛谷难度 1 的 4 题（`379520A/B`、`378653A/B`）。
- 完整逐场清单在 `tools/data/coverage.json`；题目元数据在 `tools/data/manifest.json`。

## 打开方式

直接双击本目录的 `index.html`。不依赖服务器；题目外链需联网，其余内容与 MathJax 都在本地。

## 文件结构

```text
补题专区/
├─ index.html                  目录 + 112 题总清单 + 检索/进度（生成物）
├─ 01.html … 08.html           八个章节页（生成物）
├─ assets/
│  ├─ style.css / app.js / theme.js   模板引擎（与模板逐字节一致）
│  ├─ workbook.css             题解册追加样式
│  ├─ mathjax/tex-svg.js       离线公式渲染
│  ├─ toc.js / search-index.js 生成物
├─ tools/
│  ├─ curriculum.py            8 章结构、站点身份
│  ├─ build.py                 从题目 Markdown 生成章节页、目录与索引
│  ├─ tplbuild.py              模板原有扫描/锚点/本节目录/检索生成函数
│  ├─ check.py                 内容、标签、生成物、引擎未被改动等自检
│  ├─ verify.py                全部代码 C++17 编译检查
│  └─ data/
│     ├─ manifest.json         112 题元数据（题号、链接、来源、rating/难度）
│     ├─ omitted.json          略去的 8 道入门题
│     ├─ coverage.json         21 场来源的收录/略去/同题合并记录
│     ├─ algo_tags.json        65 个前置知识模块及回链
│     └─ problems/<key>.md     逐题源稿（唯一需要维护的正文）
└─ README.md
```

## 源稿格式

每个 `tools/data/problems/<key>.md` 只有四段（机器分隔行必须顶格）：

```text
@@META
title_zh=中文短标题
tag=65 个前置知识模块之一（逐字）
chapter=basics|greedy|math|dp|ds|graph|string|hard
cf_guess=仅未知 rating 的 CF 题填写预估分
@@TRANSLATION
英文题的完整中文题意；洛谷中文原题此段留空
@@SOLUTION
中文题解（Markdown，可用 $...$ / $$...$$）
@@CODE
完整 C++17 源码
```

章节代码对应：`basics` 基础与普及、`greedy` 贪心与构造、`math` 数学与计数、`dp` 动态规划、`ds` 数据结构、`graph` 图论与树、`string` 字符串、`hard` 高难综合。

## 重新生成与自检

```powershell
cd 算法分区/补题专区
python tools/build.py       # 生成 8 个章节页、index.html、toc.js、search-index.js
python tools/check.py       # 内容、标签、生成物与引擎一致性
python tools/verify.py      # 逐题 g++ -std=c++17 编译检查
```

`tools/check.py` 会检查：题目齐全、编码格式、65 标签白名单、章节非空、英文题翻译与中文题留空、未知 CF 题有估值、无占位符/隐藏提示残留、模板三引擎文件哈希未变、目录与检索索引完整。`tools/verify.py` 只检查编译；交互题与特殊评测题不按普通样例直接运行。

## 说明

题意是中文译述；题解结合公开题面与官方 editorial 整理，代码为完整 C++17。少数近期比赛尚无公开 rating 的 Codeforces 题，`cf_guess` 是为章节排序和难度徽标给出的**预估值**，页面会标 `≈`；已有官方 rating 的题显示原评分，不猜测。牛客比赛不公开逐题 rating，7 道牛客题的难度徽标是按题面、算法与现场通过情况给出的编辑估计（标 `估`），只用于分章排序。
