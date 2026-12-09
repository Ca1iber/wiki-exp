# run-flexlm-001

## 问题

运行 device test 时出现 FlexLM 错误码 -15 和 -9，分别代表什么？文档给出的处理办法是什么？

## 考察的能力 / 阶段

- capability：报错排查
- stage：run
- difficulty：单页

## 允许的来源

- 出题员：raw（仅 raw）
- 被测 agent：仅该臂 wiki

## 输出要求

- 分别解释 -15 和 -9 的含义；
- 说明文档给出的处理/排查办法；
- 明确哪些处理是文档写的、哪些是推断；
- 引用支撑页面。

## 评分点提示（可选）

- -15 是否答成「连不上 license server」并提到 lmgrd/port@host/license file；
- -9 是否答成 hostid 不匹配；
- 是否避免把 -14 的 workaround 误套到 -15/-9。
