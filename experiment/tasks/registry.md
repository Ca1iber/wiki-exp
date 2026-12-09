# 题目总表（registry）

覆盖框架：**B1 已按每格 2 题完成（18 题）；自 B2 起每格 1 题（每批 9 题）**。B2–B7 共 6×9 = 54 题，另加 54 题（跨阶段 / 多跳·表格·指针 / 边界·陷阱）。
总题数 = 18（B1）+ 54（B2–B7）+ 54（额外）= **126 题**；两臂 × 2 轮 = **504 次运行**（B1 已跑 72 次，其余 432 次）。

题目的唯一登记处是本文件；每批实际运行的题面清单在 `experiment/runs/tasks/batch-<能力>.jsonl`。

## 批次

| 批次 | 能力 | 目标题数 | 运行清单 | 状态 |
|---|---|---|---|---|
| B1 | 概念解释 | 18 | `runs/tasks/batch-concept.jsonl` | 已跑 2 轮（每格 2 题） |
| B2 | 命令/参数 | 9 | `runs/tasks/batch-command.jsonl` | 9 题已跑 2 轮 |
| B3 | 流程步骤 | 9 | `runs/tasks/batch-procedure.jsonl` | 9 题已跑 2 轮 |
| B4 | 前置约束 | 9 | `runs/tasks/batch-precondition.jsonl` | 已有 1 题，待补 8 |
| B5 | 跨层映射 | 9 | `runs/tasks/batch-mapping.jsonl` | 已有 1 题，待补 8 |
| B6 | 报错排查 | 9 | `runs/tasks/batch-troubleshoot.jsonl` | 已有 2 题，待补 7 |
| B7 | API 用法 | 9 | `runs/tasks/batch-api.jsonl` | 未开始 |
| B8 | 额外难度 | 54 | `runs/tasks/batch-extra.jsonl` | 未开始 |

> 每批允许 N/A：某 stage 没有合适材料时标空，不硬凑题；缺额补到同能力下更合适的 stage。
> B1 已按 2 题/格跑完；自 B2 起每格 1 题。已有 pilot 题计入对应批次，不重复出题。

## 题目登记

| task_id | 批次 | stage | capability | difficulty | 题目 | 状态 | key |
|---|---|---|---|---|---|---|---|
| project-constraint-001 | B4 | project | 前置约束 | 单页 | 多个用户/会话能否共用 workspace；使用与命名限制；跨大版本怎么办 | final | `keys/final/project-constraint-001.json` |
| testflow-flag-001 | B1 | testflow | 概念解释 | 跨 2–3 页 | Testflow flag 分几类、各做什么、何时生效 | run | `keys/final/testflow-flag-001.json` |
| timing-waveform-001 | B1 | timing | 概念解释 | 单页 | waveform set / timing set / wavetable 的区别与内容 | run | `keys/final/timing-waveform-001.json` |
| run-sitefocus-001 | B2 | run | 命令/参数 | 跨 2–3 页 | 多 site 时 firmware 查询/设置针对哪个 site，如何切换 | run | `keys/final/run-sitefocus-001.json` |
| project-dscp-001 | B2 | project | 命令/参数 | 跨 2–3 页 | `DSCP` 的作用、语法/参数、与 `.technology` 的对应 | run | `keys/final/project-dscp-001.json` |
| pin-dfpn-001 | B2 | pin | 命令/参数 | 跨 2–3 页 | `DFPN` 的语法/参数与 sequencer 前置状态 | run | `keys/final/pin-dfpn-001.json` |
| level-drlv-001 | B2 | level | 命令/参数 | 跨 2–3 页 | `DRLV`/`RCLV`/`CLMP` 设置的资源与参数 | run | `keys/final/level-drlv-001.json` |
| timing-wfds-001 | B2 | timing | 命令/参数 | 跨 2–3 页 | `WFDS`/`WFDF`/`WAVE`/`ETDS` 的作用与顺序 | run | `keys/final/timing-wfds-001.json` |
| pattern-apdv-001 | B2 | pattern | 命令/参数 | 单页 | `APDV` 的语法与 `cmd_No`/`vect_length` | run | `keys/final/pattern-apdv-001.json` |
| testmethod-fwtask-001 | B2 | testmethod | 命令/参数 | 跨 2–3 页 | `FW_TASK` 的入口、用法与参数 | run | `keys/final/testmethod-fwtask-001.json` |
| testflow-pact-001 | B2 | testflow | 命令/参数 | 跨 2–3 页 | testflow 执行中的 `PACT`/`SVLR` | run | `keys/final/testflow-pact-001.json` |
| results-dcmap-001 | B2 | results | 命令/参数 | 跨 2–3 页 | `DCGM`/`DCRP`/`DCRM`/`DCRT` 的配置内容与参数 | run | `keys/final/results-dcmap-001.json` |
| project-setup-001 | B3 | project | 流程步骤 | 跨 2–3 页 | 最小可用 project 配置步骤 | run | `keys/final/project-setup-001.json` |
| pin-multisite-001 | B3 | pin | 流程步骤 | 跨 2–3 页 | 多 site pin 分配的步骤与顺序 | run | `keys/final/pin-multisite-001.json` |
| level-fixedflow-001 | B3 | level | 流程步骤 | 跨 2–3 页 | fixed level set 的创建流程 | run | `keys/final/level-fixedflow-001.json` |
| timing-fixedflow-001 | B3 | timing | 流程步骤 | 跨 2–3 页 | fixed timing setup 的完整步骤 | run | `keys/final/timing-fixedflow-001.json` |
| pattern-sequencer-001 | B3 | pattern | 流程步骤 | 跨 2–3 页 | 从定义 label 到 sequencer 执行 pattern | run | `keys/final/pattern-sequencer-001.json` |
| testmethod-dctest-001 | B3 | testmethod | 流程步骤 | 跨 2–3 页 | 用 PPMU 执行 DC 测试的编程步骤 | run | `keys/final/testmethod-dctest-001.json` |
| testflow-editrun-001 | B3 | testflow | 流程步骤 | 跨 2–3 页 | 创建/编辑/运行 testflow 的步骤 | run | `keys/final/testflow-editrun-001.json` |
| run-startdebug-001 | B3 | run | 流程步骤 | 跨 2–3 页 | 启动 testflow 运行并调试的步骤 | run | `keys/final/run-startdebug-001.json` |
| results-read-001 | B3 | results | 流程步骤 | 跨 2–3 页 | 读取结果/Error Map/日志的步骤 | run | `keys/final/results-read-001.json` |
| run-flexlm-001 | B6 | run | 报错排查 | 单页 | FlexLM -15 / -9 的含义与处理 | final | `keys/final/run-flexlm-001.json` |
| project-modelfile-001 | B6 | project | 报错排查 | 单页 | model file 被拒时的 IOCHANNEL 错误类别 | final | `keys/final/project-modelfile-001.json` |
| results-edf-001 | B1 | results | 概念解释 | 单页 | EDF 数据类型、宽度、字节序 | run | `keys/final/results-edf-001.json` |
| results-tmlimits-001 | B5 | results | 跨层映射 | 跨 2–3 页 | 测试编号与 TMLimits 键/列的关系 | final | `keys/final/results-tmlimits-001.json` |
| pin-utilitylines-001 | B1 | pin | 概念解释 | 跨 2–3 页 | utility line 静态/动态访问与 sequencer 控制 | run | `keys/final/pin-utilitylines-001.json` |
| testmethod-dc-001 | B1 | testmethod | 概念解释 | 跨 2–3 页 | DC set / measurement set，PPMU·DPS·DMM 场景 | run | `keys/final/testmethod-dc-001.json` |
| project-deviceobjects-001 | B1 | project | 概念解释 | 跨 2–3 页 | device project / device folder / device file 的关系 | run | `keys/final/project-deviceobjects-001.json` |
| project-technology-001 | B1 | project | 概念解释 | 跨 2–3 页 | `.technology` 是什么、何时读写、与 DSCP 的关系 | run | `keys/final/project-technology-001.json` |
| level-equation-001 | B1 | level | 概念解释 | 跨 2–3 页 | equation set / spec / level set 如何组合出电平 | run | `keys/final/level-equation-001.json` |
| level-fixedequation-001 | B1 | level | 概念解释 | 跨 2–3 页 | fixed vs equation-based level setup | run | `keys/final/level-fixedequation-001.json` |
| pattern-vector-001 | B1 | pattern | 概念解释 | 跨 2–3 页 | pattern / vector / sequencer construct 的关系 | run | `keys/final/pattern-vector-001.json` |
| pattern-smartrdi-001 | B1 | pattern | 概念解释 | 跨 2–3 页 | SmartRDI vector vs protocol programming | run | `keys/final/pattern-smartrdi-001.json` |
| run-parallelconcurrent-001 | B1 | run | 概念解释 | 跨 2–3 页 | parallel / concurrent / multi-site 的区别 | run | `keys/final/run-parallelconcurrent-001.json` |
| run-ore-001 | B1 | run | 概念解释 | 跨 2–3 页 | ORE 注入哪一层数据、如何判定 | run | `keys/final/run-ore-001.json` |
| pin-ganging-001 | B1 | pin | 概念解释 | 跨 2–3 页 | ganging / 跨卡 ganging 的前置条件 | run | `keys/final/pin-ganging-001.json` |
| timing-fixedequation-001 | B1 | timing | 概念解释 | 跨 2–3 页 | fixed vs equation-based timing 的数据组织 | run | `keys/final/timing-fixedequation-001.json` |
| testmethod-utm-001 | B1 | testmethod | 概念解释 | 跨 2–3 页 | UTM 类的结构与生命周期 | run | `keys/final/testmethod-utm-001.json` |
| testflow-relation-001 | B1 | testflow | 概念解释 | 跨 2–3 页 | testflow / test suite / test method 的关系 | run | `keys/final/testflow-relation-001.json` |
| results-errorstdf-001 | B1 | results | 概念解释 | 跨 2–3 页 | Error Map / STDF / EDF 的关系 | run | `keys/final/results-errorstdf-001.json` |

## 状态口径

- `planned`：题目已登记，规格未写；
- `spec`：题面已写，未出键；
- `draft`：有 draft key；
- `review`：有 review；
- `final`：有 final key，可进入运行；
- `run`：已跑过至少一轮；
- `N/A`：该格没有合适材料，不补题。

## 加题流程

1. 在对应批次下写 `experiment/tasks/<task_id>.md`；
2. 把题目追加到 `experiment/runs/tasks/batch-<能力>.jsonl`；
3. 本表新增一行，状态从 `spec` 开始；
4. 走 author → reviewer → 校验 → final；
5. 跑完后把状态改成 `run`。
