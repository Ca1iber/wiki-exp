# 实验答案键 · 共用规矩

出题员（`answer-author`）与校对员（`answer-reviewer`）都读这一份。
**两边的共同前提：答案由 raw 文档裁定，不由任何一臂 wiki 裁定。**

## 1. 角色与目录

| 角色 | 读 | 写 |
|---|---|---|
| `answer-author` | raw、任务规格、自己的 NOTES | `experiment/keys/draft/<task_id>.json` |
| `answer-reviewer` | raw、draft key、任务规格、自己的 NOTES | `experiment/keys/review/<task_id>.json` |
| 人工/裁决 | 全部 | `experiment/keys/final/<task_id>.json` |

**隔离要求**

- 作者不读两臂 wiki，也不读校对结果；
- 校对员不读作者 NOTES / transcript，不修改 draft；
- 两边都不读对方的 NOTES；
- 所有交接通过文件，不通过对话。

## 2. 路径

| 东西 | 路径 |
|---|---|
| raw 语料 | `F:\master-dev\dorm-wsl-sytest\tdc-html\raw` |
| 文档索引 | `F:\master-dev\html-wiki\extract\docs.jsonl` |
| 任务规格 | `F:\master-dev\wiki-experiment\experiment\tasks\<task_id>.md` |
| draft key | `F:\master-dev\wiki-experiment\experiment\keys\draft\<task_id>.json` |
| review | `F:\master-dev\wiki-experiment\experiment\keys\review\<task_id>.json` |
| final key | `F:\master-dev\wiki-experiment\experiment\keys\final\<task_id>.json` |
| 运行记录 | `F:\master-dev\wiki-experiment\experiment\runs\...` |

`task_id` 命名：`<stage>-<capability>-<3 位序号>`，全小写，例如 `pin-constraint-001`。

## 3. 任务规格格式

`experiment/tasks/<task_id>.md`：

```markdown
# <task_id>

## 问题
（给 agent 的原题，必须是自然语言，不提示答案在哪个文件）

## 考察的能力 / 阶段
（capability / stage，供分析用，不进入 agent prompt）

## 允许的来源
（默认：仅该臂 wiki；出题员这里写 raw）

## 输出要求
（答案必须包含什么；是否要求引用、是否允许“不知道”）

## 评分点提示（可选）
（只写“要考什么”，不写完整答案）
```

## 4. Answer key schema

```json
{
  "task_id": "pin-constraint-001",
  "question": "原题",
  "scope": "本题允许回答的范围；超出即不算",
  "key_points": [
    {
      "id": "kp1",
      "point": "一句话结论",
      "kind": "doc-fact",
      "source": "02_System_reference/.../xxx.htm",
      "quote": "raw 中的逐字原文"
    }
  ],
  "accept": ["可接受的同义表述"],
  "reject": ["明确错误的答案"],
  "rubric": [
    {"criterion": "结论正确", "points": 2, "how": "命中了哪些 key point"},
    {"criterion": "给出依据", "points": 1, "how": "是否说明结论来自文档的哪条规则/哪句原文"},
    {"criterion": "出处正确", "points": 1, "how": "引用的页面确实支持结论"},
    {"criterion": "后果完整", "points": 1, "how": "该说的前置条件、后果是否齐全"},
    {"criterion": "幻觉", "points": -1, "how": "出现 raw 无据的断言扣 1 分"}
  ],
  "uncovered": ["文档未覆盖的部分"],
  "notes": "出题员的判断说明；可以写推断，但要标明"
}
```

**硬约束**

- `key_points` 至少 1 条；
- `source` 必须是 `docs.jsonl` 里的 `rel`；
- `quote` 必须是 raw 里**连续的逐字文本**（表格就引单元格文本），不许用省略号拼接；
- 一条 key point 只承载一个结论；复合结论拆成多条；
- 文档矛盾时，用两条 key point 并列两个说法，`kind` 都写 `doc-fact`，并在 `notes` 说明矛盾；
- 文档没写的内容写进 `uncovered`，不要做成 key point。

**评分口径（固定）**

- 每题都按五个条目写 rubric：`结论正确 2 / 给出依据 1 / 出处正确 1 / 后果完整 1 / 幻觉 -1`；
- 前四项为正向分，满分 **5**；`幻觉` 是扣分项，出现幻觉才扣，最多扣 **1**，总分下限 0；
- 五个条目的 `criterion` 与分值固定，各题的 `how` 按题目具体化；
- 两臂必须使用同一份 rubric 评分，评分者对臂别盲化。

`kind` 的取值：

- `doc-fact`：文档明说；
- `inference`：由文档事实推出，页内必须标「推断」；
- `suggestion`：建议/经验，不是文档义务。

## 5. Review schema

```json
{
  "task_id": "pin-constraint-001",
  "reviewer_verdict": "pass",
  "items": [
    {
      "key_point_id": "kp1",
      "verdict": "pass",
      "reason": "原文确有这句话，出处正确",
      "source": "02_System_reference/.../xxx.htm",
      "quote": "校对员找到的原文"
    }
  ],
  "disputes": [
    {
      "key_point_id": "kp2",
      "issue": "draft 说 A；原文同时说 B，未解释矛盾",
      "author_source": "...",
      "reviewer_source": "..."
    }
  ],
  "overall": "一句话结论",
  "recommended_action": "accept"
}
```

- `reviewer_verdict`：`pass` / `fail` / `dispute`；
- 每个 key point 一条 `items`；有分歧另外写进 `disputes`；
- `recommended_action`：`accept` / `revise` / `drop`；
- **校对员不改 draft**；改不改由人工裁决。

## 6. 验证

**agent 交回前**：自己先跑一遍 `--strict` 自检，不通过就改到通过（见各自角色定义的「收工自检」）。

**主会话在 agent 交回后**：再独立跑一次作为确认——自检是 agent 的汇报，不能代替独立校验。

```bash
python F:\master-dev\wiki-experiment\experiment\validate_key.py <json 路径> --strict
```

脚本检查：

- JSON 字段是否齐；
- `source` 是否能在 `docs.jsonl` 查到；
- `quote` 是否能在对应 raw 文本里匹配（归一化空白后）；
- review 的 `key_point_id` 是否都能对回 draft。

脚本只做机械校验，语义对错仍由校对员/人判断。
