# wiki 对照实验 · 工作区

两个常驻 subagent 负责出题答案键与独立校对；主会话只做派活和校验。

> **启动位置**：从 `F:\master-dev` 启动 Claude Code（`CLAUDE.md` 与 `.claude/agents/` 所在目录）。
> 从子目录启动不会加载这两个 agent 定义。

## 角色

| 角色 | 定义 | 读 | 写 |
|---|---|---|---|
| `answer-author` | `F:\master-dev\.claude\agents\answer-author.md` | raw、任务规格、自己的 NOTES | `keys/draft/` |
| `answer-reviewer` | `F:\master-dev\.claude\agents\answer-reviewer.md` | raw、draft、任务规格、自己的 NOTES | `keys/review/` |
| 人工/裁决 | — | 全部 | `keys/final/` |

## 一次任务怎么走

1. 在 `tasks/` 写任务规格（照 `_template.md`）；
2. 派 `answer-author` 出 draft（agent 交回前已自检）；
3. 主会话重跑 `validate_key.py` 独立确认；
4. 派 `answer-reviewer` 出 review（agent 交回前已自检）；
5. 主会话重跑 `validate_key.py` 校验 review；
6. 人工处理 `dispute`，定稿到 `keys/final/`；
7. 任务冻结，进入实验运行。

## 命令

```bash
# 校验 answer key
python F:\master-dev\wiki-experiment\experiment\validate_key.py ^
  F:\master-dev\wiki-experiment\experiment\keys\draft\<task_id>.json

# 严格模式：quote 对不上也算错
python F:\master-dev\wiki-experiment\experiment\validate_key.py ^
  F:\master-dev\wiki-experiment\experiment\keys\draft\<task_id>.json --strict

# 校验 review
python F:\master-dev\wiki-experiment\experiment\validate_key.py ^
  F:\master-dev\wiki-experiment\experiment\keys\review\<task_id>.json
```

## 独立性约定

- 作者与校对员不共享对话、不共享 NOTES；
- 校对员看 draft，但不看作者的推理过程和身份；
- 两边都不读两臂 wiki；
- 交接只通过冻结的文件。
