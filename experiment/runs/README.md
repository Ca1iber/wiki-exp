# runs/ — 两臂 wiki 对照实验运行区

一次运行 = 一个独立的 `claude -p` 进程 + 固定的 `wiki-answerer` agent。

## 隔离怎么保证

1. 每次运行单独起进程，不共享会话、上下文或历史；
2. `cwd` 锁死在该臂的隔离工作区（`runs/data/arms/html` 或 `runs/data/arms/md`）；
3. `--restricted` 把文件工具限制在 cwd 内，`--permission-prompts none` 让越界读直接被拒；
4. 工作区里的 raw 只有**页面明确点名**的文件（文件级白名单），未点名的 raw 不在工作区；
5. runner 只在两臂之间传题目，从不把一臂的输出喂给另一臂；
6. 运行记录只写 `arm_label`（A/B），真实映射在 `arm-key.json`，评分结束后再解盲。

## 工作区怎么来

```bash
python prepare_arms.py --clean
```

- `data/arms/html/`：`html-wiki/wiki` 的副本；该臂没有 raw 指针，所以没有 `tdc-html/raw/`；
- `data/arms/md/`：`understand-anything-wiki/wiki` 的副本 + `tdc-html/raw/`，其中只包含 wiki 页面点名的 raw 文件（当前 1117 个）；
- 完整 raw 语料在工作区外，`--restricted` 下读不到；未被点名的 raw 文件也不存在。

agent 遇到 `详见 raw/X` 时，只能读 `tdc-html/raw/X` 这一个文件，并且 prompt 禁止 Grep/Glob 扫描 raw、禁止读页面未点名的 raw。

## 固定 prompt 在哪

```
experiment/runs/agents/wiki-answerer.md   答题 agent
experiment/runs/agents/wiki-grader.md     盲评 agent
```

runner / score 直接读这里的仓库内版本，保证提交后自包含。`F:\master-dev\.claude\agents\` 下的同名文件只供交互会话使用；改 prompt 时两边要同步。

## 用法

```bash
cd F:\master-dev\wiki-experiment\experiment\runs

# 先看计划，不调用模型
python runner.py --tasks tasks/pilot.jsonl --repeats 2 --dry-run

# pilot：1 题 × 2 臂 × 2 轮，每臂 2 并发
python runner.py --tasks tasks/pilot.jsonl --repeats 2 --jobs-per-arm 2

# 全量：126 题 × 2 臂 × 2 轮，每臂 4 并发（总 8）
python runner.py --tasks tasks/all.jsonl --repeats 2 --jobs-per-arm 4 --model deepseek-flash
```

`--jobs-per-arm N` 给两臂各起一个独立线程池，两臂同时推进；总并发 = 2N。
不写时退回 `--jobs N`（所有运行共用一个池）。

## 并行时会不会互相看见

不会。同一臂的两次重复、以及两臂之间，都是**独立进程**：

- 各自 cwd 不同，`--restricted` 把文件工具限制在自己的工作区内；
- 不共享会话、上下文、历史；
- 只读 wiki + 白名单 raw，不写文件；输出写到 `data/out/`，在 cwd 之外，agent 读不到；
- runner 只在启动时传题目，从不把任何一次运行的输出传给另一次。

并行只共享 CPU 和 API 配额，不共享任何实验状态。

题目文件是 JSONL，每行：

```json
{"task_id":"project-constraint-001","question":"..."}
```

## 评分链路

```bash
python extract.py          # data/out -> data/answers + data/packets（盲评包）
python mech_check.py       # 引用是否存在、key quote 能否逐字匹配
python score.py --jobs 4   # 纯 LLM 按五分制评分
python aggregate.py        # 用 arm-key 解盲并汇总
```

默认**纯 LLM 评分**。需要人工抽检时：

```bash
python score.py --audit-fraction 0.15 --jobs 4
```

会在 `data/audit/` 生成 15% 的空白评分表（不含 LLM 分数），供人工独立复评。

- 盲评包 `data/packets/` 去掉了 `arm_label` 和 `run_id`；
- `data/packets/anon-map.json` 是匿名对应表，评分结束后才用它解盲；
- 评分 agent 在空目录 `data/grader-sandbox/` 下运行、只给 `Read`，读不到 `arm-key.json`、答案或任何一臂的 wiki；
- `score.py` 会重算总分、拒绝非整数分值，并把机械检查结果一起交给评分 agent。

## token 消耗

每次运行的 `result` 事件里带 `usage`，runner 会存进 `data/out/<task_id>/<run_id>.json`：

```json
"usage": {
  "input_tokens": 29130,
  "cache_read_input_tokens": 67072,
  "output_tokens": 4046,
  "thinking_tokens": 1600,
  "cost_usd": 0.2803,
  "num_turns": 11
}
```

`aggregate` 会按臂汇总：

- 输入（未缓存）、缓存读、输出；
- 总 token = 输入 + 缓存读 + 输出；
- 成本均值/合计（来自 CLI 的 `total_cost_usd`）；
- 平均轮数、工具调用次数、Read/Grep 次数、去重读页数、raw 指针读次数；
- 细分：成功/失败的 Read 与 Grep、读页所在目录（stages/errors/mappings…）、Grep 的 output_mode、工具结果字符数、被拒调用数。

注意：缓存读 token 会算进“总 token”，但成本远低于未缓存输入；比较成本时看 `cost_usd` 更准。

## 目录布局

```
runs/
  runner.py prepare_arms.py extract.py mech_check.py score.py aggregate.py
  tasks/                 题面 JSONL
  README.md
  data/                  所有生成物，按题收编
    arms/                两臂隔离工作区
    out/<task_id>/       答题记录与 transcript
    answers/<task_id>/   抽取结果
    packets/<task_id>/   盲评包
    mech/<task_id>/      机械检查
    scores/<task_id>/    评分
    aggregate/<task_id>/ 逐题汇总
    aggregate/all/       全局汇总
    audit/<task_id>/     人工抽检（按需）
    packets/anon-map.json  全局匿名映射
    arm-key.json         盲化映射
```

## 产物

```
data/out/<task_id>/<run_id>.jsonl        stream-json 原始 transcript
data/out/<task_id>/<run_id>.json         结构化记录：答案、usage、拒绝记录、耗时、agent 哈希
data/out/<task_id>/<run_id>.stderr.txt   进程 stderr
data/answers/<task_id>/<run_id>.json     抽取后的 trace / 答案 / 引用 / 工具调用
data/packets/<task_id>/<anon_id>.json    盲评包（无臂标签）
data/packets/anon-map.json               anon_id -> run_id
data/mech/<task_id>/<run_id>.json        引用存在性、quote 匹配
data/scores/<task_id>/<anon_id>.json     逐项得分与证据
data/audit/<task_id>/<anon_id>.json      人工抽检表（按需生成）
data/aggregate/<task_id>/summary.json    逐题汇总（机器可读）
data/aggregate/<task_id>/summary.md      逐题汇总（人读）
data/aggregate/all/summary.json          全局汇总
data/aggregate/all/summary.md            全局汇总（人读）
data/arm-key.json                        task_id -> {A: 真实臂, B: 真实臂}
```

`run_id = <task_id>__<A|B>__r<repeat>`。断点续跑：已有 `status=ok` 的记录会自动跳过。
