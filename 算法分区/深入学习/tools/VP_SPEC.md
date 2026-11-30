# VP 页写作规范（给写 VP 的代理）

你要写 `tools/vp/vpN.py`，由 `tools/gen.py` 渲染成 `vpN.html`。
VP 页是「限时比赛 + 赛后题解」：**上半页只有中文题面，没有题解；下半页才是题解**。

## 1. 先读

1. `tools/dsl.py` 末尾的 `VP_PROB` / `VP_SOL` / `VP`。
2. `tools/deep.py` 的 `render_vp`（看最终长什么样）。
3. `tools/data/vpN.json`：五道题（A–E）的原始英文题面、样例、rating、题号。
4. `tools/content/s01.py`：写法/语气参考（题解部分）。

## 2. 数据格式

```python
# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsl import *

VP = VP(
    contest_id=2031,
    title="VP 1 · Codeforces Round 987 (Div. 2)",
    url="https://codeforces.com/contest/2031",
    start="2024-11-?? 22:35 (UTC+8)",   # 填比赛实际开始时间；不确定就写「见比赛页」
    duration="2 小时",
    level="CF1300–2100",
    intro="一场 Div.2：A/B 热身，C/D/E 是本节阶段的训练目标。",
    problems=[VP_PROB(...), ...],       # 正好 5 道 A–E
    solutions=[VP_SOL(...), ...],       # C、D、E 三道
    note="A/B 低于普及难度，不提供题解。",
)
```

### VP_PROB
- `letter`：A/B/C/D/E
- `name`：英文题名（保留原名）
- `rating`：CF rating
- `link`：`https://codeforces.com/contest/<id>/problem/<letter>`
- `statement`：[P(...), ...] **完整中文翻译**：题意 + 输入格式 + 输出格式 + 数据范围。
  不要只写一句话大意；VP 时学生要靠这段题面独立做题。
- `sample_in` / `sample_out`：逐字符从 `vpN.json` 抄。
- `note`：可选的样例说明（没有就空字符串）。

### VP_SOL
- `letter` / `name` / `rating` 与题目对应。
- `idea`：[P(...), ...] 3~5 段，讲「为什么」。
- `code`：完整 C++17，能过样例。
- `explain`：4~6 行 `(片段, 作用/为什么)`。
- `diagram`：至少一张 `DIAG`（真实数据）。
- `pitfalls`：3~4 条。

## 3. 翻译要求

- 中文，准确，不漏条件；保留变量名/数学符号。
- 输入输出格式要写成学生能直接照着写的程度（「第一行一个整数 t」这种）。
- 多组数据、空行、交互格式都要说明。
- 不要翻译题解；题解只放在 `solutions`。
- 题目名保留英文；正文中文。

## 4. 题解要求

- 只写 C/D/E（A/B 低于普及，跳过）。
- 每道题：先说「这题考什么」→ 关键观察 → 为什么成立 → 复杂度 → 代码。
- 代码必须过样例；写完运行：
  ```powershell
  C:\Users\Fan\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe tools\check_one.py 1   # 可选，验证工具链
  C:\Users\Fan\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe tools\verify.py --vp
  ```
  `verify.py --vp` 会编译并跑三场 VP 的 C/D/E；你必须看到 `9/9 通过`（或至少你负责的三题通过）。
- 不要编造样例；以 `vpN.json` 为准。

## 5. 渲染 + 检查

```powershell
C:\Users\Fan\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe tools\gen.py --vp
```

然后打开 `vpN.html` 检查：
- 上半页 5 道题都有题面 + 样例；
- 下半页只有 C/D/E 三道题解；
- 每个 details 有 summary；
- 页面里没有英文原文大段照抄。

## 6. 禁止

- 不要改 `tools/deep.py` / `dsl.py` / `gen.py` / `assets/*`。
- 不要在上半页放任何题解/提示。
- 不要给 A/B 写题解（除非它的 rating ≥1500；本课程三场 VP 的 A/B 都低于 1500）。
- 不要手写 `vpN.html`。
