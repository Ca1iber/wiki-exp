# testmethod-fwtask-001

## 问题

在 test method 中执行 firmware command 的入口是什么？`FW_TASK` 的用法和参数是什么？

## 考察的能力 / 阶段

- capability：命令/参数
- stage：testmethod
- difficulty：跨 2–3 页

## 允许的来源

- 出题员：raw（仅 raw）
- 被测 agent：仅该臂 wiki

## 输出要求

- 说明 test method 中执行 firmware command 的入口；
- 说明 `FW_TASK` 的用法与参数（命令字符串、输出参数等）；
- 说明与 `BEGIN_EXTENSION`/`END_EXTENSION` 的关系（如文档有）；
- 引用支撑页面。

## 评分点提示（可选）

- 是否说清 `FW_TASK` 是 test method 内执行 firmware command 的入口；
- 是否给出调用示例或参数形式；
- 是否提到 extension block 或 `FLUSH` 的注意事项。
