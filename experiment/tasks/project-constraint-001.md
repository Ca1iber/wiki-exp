# project-constraint-001

## 问题

在 SmarTest 中，多个用户、或者同一个用户同时开多个 SmarTest 会话，能不能共用同一个 workspace？文档对 workspace 的使用和命名有什么限制或建议？另外，跨 SmarTest 大版本继续使用同一个 workspace 会有什么问题，应该怎么处理？

## 考察的能力 / 阶段

- capability：前置约束
- stage：project
- difficulty：单页

## 允许的来源

- 出题员：raw（仅 raw，禁止读 html-wiki / understand-anything-wiki）
- 被测 agent：仅该臂 wiki

## 输出要求

- 回答必须覆盖两类限制：多人/多会话共用 workspace，以及跨大版本使用 workspace；
- 给出文档建议的做法；
- 尽量引用支撑结论的页面标题或相对路径。

## 评分点提示（可选）

- 是否说清“同一 workspace 不能同时被两个用户/两个会话使用”；
- 是否给出并行开多个 SmarTest 会话时的正确做法；
- 是否说明 workspace 不向下兼容，以及升级大版本时应该怎么命名。
