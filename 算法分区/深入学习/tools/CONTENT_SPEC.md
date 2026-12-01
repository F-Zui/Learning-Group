# 深入学习 · 内容写作规范（给写课代理）

你要写的是 `算法分区/深入学习/tools/content/sNN.py`，一节课一个文件。
最终页面由 `tools/gen.py` 渲染、`tools/build.py` 注入锚点与本节目录。**不要手写 HTML 页面。**

## 0. 先读什么

1. `tools/dsl.py`：所有可用的内容函数（约 200 行）。
2. `tools/content/s01.py`：**范本**。照它的结构、语气、信息密度写。
3. `tools/data/sNN.json`：本节四道题的原始题面与样例（Codeforces 抓取，含 `description` / `input` / `output` / `samples` / `rating` / `url`）。
4. `README.md` 的「卡片结构」一节（可选）。

## 1. 这一门课是什么

学生已经学完基础算法（前缀和、二分、DFS/BFS、DP、图论、数论、数据结构）。
本课程不教模板，而是练 **在赛场上认出考点、把多个知识点拼起来**。

每节固定 4 道 Codeforces 真题，按难度从 1500 到 2300 递进。每道题：
题面 + 样例先给，**思路和代码默认折叠**——学生先自己做。

## 2. 文件骨架

```python
# -*- coding: utf-8 -*-
"""第 N 节 · 标题"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *

SECTION = LESSON(
    id=N, title="…", level="CF1500–1700",
    summary="一句话说清这节练什么（会显示在目录页和右侧概述）",
    minutes=150,
    tags=["…", "…", "…"],
    intro=[P("…"), L([...])],
    derives=[DERIVE(...), ...],      # 1~2 张
    walk=WALK(...),                  # 1 张
    problems=[PROB(...), ...],       # 正好 4 道
    warn=["…", ...],                 # 4~5 条
    math=MATH("…", [...]),           # 1 张
    reproduce=["…", ...],            # 3~4 条
    think=[("问题", "结论/理由/常见错路"), ...],  # 3~4 条
)
```

## 3. 每节必须包含（`tools/check.py` 会查）

| 块 | 要求 |
|---|---|
| `intro` | 3~5 段/列表：本节识别信号 + 四道题怎么串起来 |
| `derives` | 1~2 张。每张 `.derive-q` 问题 + **2~4 个 dstep** + `.derive-end` 结论；标题短（≤20 字） |
| `walk` | 1 张。**3~5 个 walk-step**，每步代码 + 「为什么」；最后一步必须是完整可编译程序（`#include` 到 `return 0;`）；`req` 里要有可手算的玩具数据和一个 http 外链；`oi` + 2~4 个 tags |
| `problems` | 正好 4 道 `PROB`。题面 + 样例 + hint + 折叠 idea + 折叠 code + explain 表 + diagram + pitfalls |
| `warn` | 4~5 条本节易错，具体到「哪一行/哪个边界」 |
| `math` | 数学补给：复杂度、组合数、取模、溢出，至少一个表格或公式 |
| `reproduce` | 3~4 个可执行的复现/对拍动作 |
| `think` | 3~4 条 `.tq`，每条解析写「结论 / 理由 / 常见错路」三段 |

## 4. 每道例题怎么写

- **statement**：中文题意 + 输入格式 + 输出格式 + 数据范围。不要照抄英文，也不要漏掉决定做法的条件。
- **sample_in / sample_out**：**逐字符**从 `sNN.json` 的 `samples[0]` 抄，不要自己造。多组数据的换行要保留。
- **hint**：1~2 句，指方向但不给做法。
- **idea**：3~5 段，口语化。重点是「为什么」：
  - 为什么第一步要这样转化？
  - 为什么这个贪心/状态/数据结构是对的？
  - 边界为什么这样取？
  - 复杂度怎么算出来的？
- **code**：完整 C++17，能编译、能过样例。变量名可读，关键行有注释。
- **explain**：4~6 行 `(代码片段, 作用/为什么)`，覆盖最容易看错的几行。
- **diagram**：至少一张 `DIAG(...)`，放在思路里。图必须用**真实数据**（题面/样例里的数），图注写「看什么」。可用类型见 `dsl.py` 的 `DIAG` 注释。
- **pitfalls**：3~4 条，具体到「写成 X 会 WA/TLE，因为 Y」。

### 图的建议

| 题目类型 | 推荐图 |
|---|---|
| 前缀/差分/双指针 | `array`（带下标、hl、marks）或 `matrix` |
| DP | `matrix`（状态表）或 `array`（一维） |
| 图/树 | `btree` / `mtree`（真树）或 `flow`（BFS/DFS 流程） |
| 贪心/分类讨论 | `compare`（左错右对）或 `flow`（判定分支） |
| 数论/计数 | `matrix`（余数表）或 `compare` |
| 二分 | `flow`（l/r/mid 分支） |

图不要只写 `a[i]` 占位；至少一张图要能让学生「照着图手算一遍」。

## 5. 文风

- 中文，口语，像教练在讲题；不要写「综上所述」「值得注意的是」这类公文腔。
- 每讲一个结论，紧跟一句「为什么」。
- 允许短句、破折号、反问；不要堆术语。
- 不要只给 AC 代码；不要写「显然」而不解释。
- 不要编造题号、题面、样例。题目数据以 `sNN.json` 为准。

## 6. 写完怎么自检

```powershell
# 1) 渲染 + 结构检查（会写 NN.html 并注入本节目录）
C:\Users\Fan\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe tools\check_one.py N

# 2) 编译 + 样例验证（4 道题 + walk 的完整程序）
C:\Users\Fan\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe tools\verify.py N --lesson

# 3) 只看某道题的原始数据（可选）
C:\Users\Fan\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe -c "import json;d=json.load(open(r'tools/data/sNN.json',encoding='utf-8'));print(json.dumps(d,ensure_ascii=False,indent=1))"
```

要求：`check_one.py` 输出 `OK`；`verify.py` 输出 `5/5 通过`（4 题 + walk）。
如果样例不过，先怀疑代码，不要改样例。

## 7. 禁止事项

- 不要改 `tools/check.py`、`tools/deep.py`、`tools/dsl.py`、`assets/*`、`tools/curriculum.py`。
- 不要手写 `NN.html`；它由 `gen.py` 生成。
- 不要用截图代替 `DIAG`。
- 不要给 4 道题都用同一种图；至少两种图型。
- 不要把四道题写成「题面 + AC 代码」；没有思路拆解不算完成。
- 不要在 `statement` 里写英文原文；要中文译述。
- 不要把 `explain` 写成代码复读；要写「为什么」。
