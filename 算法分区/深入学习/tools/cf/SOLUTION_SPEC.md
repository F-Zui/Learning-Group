# CF 题解 bundle 规范（给写作 agent）

每个 section 一个 JSON 文件：`tools/cf/solutions/sXX.json`，包含该节 4 道题。

## 文件结构

```json
{
  "section": 1,
  "problems": [
    {
      "id": "1767/D",
      "name_zh": "季后赛",
      "zh": [
        "第一段：用中文把题意讲清楚。",
        "第二段：输入格式与数据范围。",
        "第三段：输出格式。"
      ],
      "hint": [
        "提示 1：不直接给做法。",
        "提示 2：点出关键观察。"
      ],
      "idea": [
        "第一段：关键观察，为什么成立。",
        "第二段：怎么从观察得到算法。",
        "第三段：复杂度与实现要点。"
      ],
      "code": "#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    ...\n    return 0;\n}\n",
      "explain": [
        ["排序后相邻配对", "为什么这样配最优：交换论证。"],
        ["for (int i = 0; i < n; i += 2)", "每一步在做什么。"],
        ["long long", "哪里会溢出，为什么开 64 位。"]
      ],
      "pitfalls": [
        "边界：n=1 / 空输入 / 0 下标。",
        "多测要清空。",
        "输出格式：行末空格 / 换行。"
      ]
    }
  ]
}
```

## 内容要求

- `zh`：3~5 段中文，必须覆盖题意、输入、输出、关键约束；不要只写一句“见原题”。
- `hint`：2~3 条，先给方向，不直接贴代码。
- `idea`：3~6 段，解释“为什么这一步成立”，不是复述代码。
- `code`：完整 C++17，从 `#include` 到 `return 0;`；用 `long long` 防溢出；多测清空。
- `explain`：3 行「代码片段 / 作用与理由」。
- `pitfalls`：3 条，必须具体到这道题。
- `name_zh`：短题名，不要英文。
- 不要改 `id`；必须是 task 文件里的 4 个 id。
- 不要修改 task/bank/plan 或页面文件。

## 验证（必须做）

```powershell
cd 算法分区/深入学习
& "C:\Users\Fan\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" tools/cf/verify_bundle.py 1
```

脚本会编译 4 份代码并跑该题**所有官方测试**（不只是样例）。必须输出 `ALL OK`。
如果某题官方测试因浮点精度/多解无法通过：
- 先调整精度（`setprecision(10)`）或按题意修正；
- 仍不行，在最终消息里明确报告，不要伪造通过。
