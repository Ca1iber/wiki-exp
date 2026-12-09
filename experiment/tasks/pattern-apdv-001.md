# pattern-apdv-001

## 问题

`APDV` 命令的语法是什么？`cmd_No` 和 `vect_length` 参数分别表示什么？

## 考察的能力 / 阶段

- capability：命令/参数
- stage：pattern
- difficulty：单页

## 允许的来源

- 出题员：raw（仅 raw）
- 被测 agent：仅该臂 wiki

## 输出要求

- 给出 `APDV` 的语法；
- 解释 `cmd_No` 与 `vect_length` 参数；
- 说明使用前提（如 `TSTL` 激活 label、关联 GENV/RPTV 等）；
- 引用支撑页面。

## 评分点提示（可选）

- 是否给出正确语法 `APDV {cmd_No}, {vect_length}`；
- 是否说清 `cmd_No` 指向 sequencer construct；
- 是否提到追加 vector 的前提。
