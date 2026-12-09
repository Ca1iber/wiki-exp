# answer-author 工作笔记

> 只记经验，不记具体题目的答案。一条一行，新的加在末尾。

- （初始化）答案必须由 raw 裁定；key point 的 quote 必须是连续逐字文本。
- （初始化）表格内容引单元格文本；不要把整张表塞进一条 quote。
- raw 是扁平的 topic 数字文件名（如 91571.htm），不能用 docs.jsonl 的 rel 当 raw 路径；要用 frontmatter.source_topic 映射。
- 在 15000+ 文件的 raw 目录直接 rg 会超时；先用 docs.jsonl 的 title/first_para 过滤出候选 rel，再读对应 topic 文件。
- span/kbd/filepath 包裹的词在去标签后会在标点前留下空格，quote 要么避开标签边界，要么按校验器归一化结果取连续片段。
- 同一页 Note 与 Rules 对同一事实的措辞可能不同（如 backward/downward compatible），语义一致就记 notes，不要硬造两条矛盾 key point。
- 文档示例里的版本号与路径可能对不上，属于笔误，记 notes 即可，不当 key point。
- 分类总览页往往只列名称，各类含义分散在 Subtopics 子页；先读总览页拿类目，再逐个子页取定义与后果。
- 同一错误类别在总览、子页标题、启动流程页可能措辞不同（如 hardware compatibility error / Hardware error），语义一致就记 notes，不造矛盾 key point。
- 跨页推断（如“某类错误不是数字错误码”）必须标 inference，quote 只能取支撑依据那一页，并在 notes 写明推理链。
- 英文原文的重复词笔误（either either）要原样保留在 quote 里，不要顺手改。
- 分类清单里纯链接文字去标签后会连成一句，可作为一条连续 quote 同时承载类目数量与类名。
- 同一工具的总览页与概述页可能给出不同的分类数量（如四类 vs 三类），并列记录并在 notes 说明以哪页为准，不要只取其一。
- 带 `<a>`/`<code>` 的句子在句号前会多出空格（如「Testflow file .」），按校验器归一化结果引用即可通过 strict，不要手改成正常标点。
- 同名主题（如 flags）会散落在多个章节，先确认哪些页属于目标工具的目录树，避免把另一章节的变量分类当成该工具的 flag 分类。
- utility line 类题：明确的 static/dynamic 定义常集中在一页（SmarTest 7 dependencies），而“怎么访问”分散在 Sequencer-controlled utility lines 与 Setting up sequencer control 两页，跨 2-3 页属正常。
- 同一文档在 02_System_reference 与 03_Use_cases_and_application_papers 下有内容重复的 raw 副本（-1 / 非 -1），引用统一取 02_System_reference 版本并在 notes 说明。
- 含 U+2011 连字符（sequencer‑controlled）和带标签生成空格的词组，直接手打 quote 易匹配失败；用脚本按起止短语从归一化文本切连续片段最稳。
- 查 02.10 Data Logging 这类子树时，先按 rel 前缀从 docs.jsonl 抽出 source_topic 列表，再逐个读文件搜关键词；比直接 rg 全 raw 快且不会超时。
- 属性类型页（02.10.01.06.05.*）的字段表是「字段—数据类型」对应关系的主要来源，但会用 double/long/unsigned long long 等 EDF data types 清单外的写法，与清单冲突时并列记录、不选边。
- 多行表格的 quote 在去标签归一化后是连续文本（原表格分隔符消失），可以跨多行取连续片段，strict 能过。
- 同一事实在多页重复时，quote 选信息更全的一页，另一页写进 notes，不要重复造 key point。
- 类型清单类题目按族拆 key point（有符号整型/无符号整型/浮点/字符串），比一条塞整张表更利于按点评分。
概念对比题优先找 "X and Y sets" 这类 overview 页（如 Waveform and timing sets），它比单概念命令页更完整地列出各自内容。
同一主题分属两套组织体系时（固件/运行期 vs equation-based 源数据），按体系分组写 key point，未明说的跨体系关系用 inference 并写进 uncovered。
同一事实在不同页措辞不同（waveform shapes 放进 waveform set vs 放进 wavetable）时，各留一条 doc-fact 并在 notes 说明，不要强行合并或判为矛盾。
raw 里 <span> 包裹的术语常在逗号/句号前留空格（如 "wavetable ,"），quote 要么避开标点边界，要么原样带空格。
列表型内容（For all pins together: ... Per pin: ...）去标签后是连续文本可整体引用，但一条 key point 只取其中一组。
- 错误码题先用 docs.jsonl 的 title 定位 error messages 单页，再用 rel/title 找诊断索引/运维页；错误码原文往往只出现在一张表里。
- 表格单元格 quote 跨段落/换行可以过 strict（标签替换为空格后归一化）；但 em 标签边界会在句号前留空格，quote 要么避开句尾标点，要么去掉句号。
- 表内 Workaround 句子可能被源文档截断（如缺代替对象），引用到断点处并在 notes 说明，不要补全。
- FAQ 与错误码表描述同一 hostid 问题时报错文案可能不同（激活场景 vs 错误码），不能当成同一条事实，也不要互相当作修复办法。
- focus 类题目先按 docs.jsonl 的 title 锁定 command reference、Site Control/state、API、HpFwTask 四类页；只读概念页会漏掉“未设 focus 会怎样”的直接答案。
- 逐命令适用性表（如 site focus 表）去标签后表头与行文本混成一段，quote 取单句或单元格文本，不要整表。
- 同一概念可能有 query focus / site focus / result focus 多个词，先看 title 和 first_para 再交叉读，术语是否同义写 uncovered。
- 一页说 "most X disregard it (but not A/B)"、另一页说 "all X disregard it" 是真实矛盾，按规矩并列两条 doc-fact，在 notes 说明。
- “未先设 focus 的后果”常藏在 HpFwTask 这类直接执行 API 页，用 rg 搜 "without ... site focus" 比读概念页更快。
- TMLimits/编号题要把三层分开读：Structure 页定文件键列、TMLimits 类页定 API lookup key、master file 页定键冲突；只看结构页会漏掉「编号可作 lookup key」。
- 文件键与 API 查找键是不同层次（Structure 的 Key columns 不含 Test number，但 setLookupKey 允许任意列），不是矛盾，写 notes 区分，不要并列成两条 doc-fact 冲突。
- API 页的函数签名、flag 名（LIMIT_NO_DUPLICATE_TEST_WARNING）本身就是连续原文，可直接作 quote；表格单元格里的 code 词去标签后仍连续。
- 跨页问题里“新增测试怎么编号”往往只有操作交叉引用句（For a description ... see ...），需要再去读被引用的 GUI 生成页取实际设置，否则答案空洞。
- 题目里的仪器缩写可能整个 raw 语料都不存在；先按字节扫全部 *.htm 确认，再把该词写进 uncovered，不要把形近缩写（PPMU/SPMU）直接当成同义词。
- 一个概念在 raw 里可能只某一页用一句话定义（如 DC set 的定义在某个 API 页首段），定义页与机制页分开找。
- 同一主题的 object 既可能用 firmware 命令页描述、又可能用 test method API 页描述，两处若指向同一对象，是互补不是矛盾。
- 模型文件类页面（如 DMM section）可能有新旧两版，口径一个说必需、一个说可选，先判断是否同一视角，不要机械记成矛盾。
- 上标数字去标签后会变成 "257 th" 这种带空格的形态，含上标的 quote 要么整段照收，要么避开。
文件类概念题（.technology）：定义/位置常在 Technology file for a device 与 Editing technology data，读/写时机与固件命令的关系要另去该命令页（DSCP 首段），跨页是正常。
同一文件的位置被两页分别写成 root folder of the device 与 main directory of every device / Each device directory contains，属互补措辞，不要造矛盾 key point。
表格里单独的列定义句（如 DSCP command: The corresponding parameter ...）可作 quote；与前一列句子拼接会因 </li><li> 在句号前留空格而 strict 失败。
流程类段落（Change the device / Load all setup data / Execute TAT）跨多个 <p>，去标签后是连续文本，可整段引用。
源文档标题笔误（Changing the .technolog file）照原样引用，不要手动改字。
- 概念对比题先找成对的 "Data Organization of X" 页；总览页（Concepts of ...）常常只有 Subtopics 链接，真正定义和对比句在子页。
- 同一 level setup 主题在 02.06 Command Reference 与 02.08 Setup and Result Tools 有重复副本（topic id 不同），引用统一取 02.06 版本并在 notes 说明。
- discontinued / recommend 类 Note 常同时出现在定义页与命令操作页，措辞一致时按同一事实处理，不当矛盾。
- 把两种方式写成“常量 vs 表达式”前先看有没有“表达式可退化为固定值”这类句子，否则会把差异说过头。
- 适用场景题若文档只给淘汰/推荐而没有正面场景，正面场景只能写 inference，并在 uncovered 写明文档未覆盖。
- 标题同时列两个概念的页（如 Vector and protocol programming）正文可能只讲其中一个；按 rel 前缀列兄弟页找另一个的正文页，不要以为标题页会覆盖两者。
- 工具总览页的 class 列表（smartVec() class: ... / protocol() class: ...）是证明“两套独立 API”的最短原文，比概念页更直接。
- 比较表单元格去标签后是连续文本但看不出列序；quote 只取单元格序列，并在 notes 写明列序（先 protocol() 后 smartVec()），不要自行插表头。
- 同一事实在总览函数表与单函数详情页可能动词形态不同（Specify vs Specifies）；quote 必须按所引 source 那一页的原文取，跨页套用会 strict 失败。
- 同一工具文档里可能有同名的第二套机制（protocol() vs RA 库 protocol class 模板）；题干只指其一时，另一套写进 uncovered/notes，不要混成一条 key point。
- 概念三元关系题（pattern/vector/sequencer construct）要跨 "The structure of labels""The vectors""Addressing the vector areas" 等多页拼层级；raw 没有单页把三者合述，整体关系用 inference key point 表达。
- label = pattern 这类同义关系可能只出现在某页的 Note 或正文一句里（如 "The terms label and vector label are often used as a synonym for pattern"），先按 title 含 Pattern (Label) 的页面找。
- 紧邻 </em> 的句号在归一化后变成 "area ."；quote 可在标签边界前截断，或原样保留空格。
- "A consists of three main components:" 后接 <ul><li> 的列表，去标签归一化后各项连成一段，可以整段引用并通过 strict。
- 带 <span class="keyword"> 的枚举（MAIN, SVEC, BRST, MPBU）逗号前会留空格，引用枚举要么带空格要么避开。

- equation-based level 类题的三要素常分散在 02.08.04.14.02.03 的 Structure/Glossary 与 02.06.05.01.04 的模块页；先读 glossary 拿短语定义，再逐模块页取声明/赋值机制。
- raw 中 spec 一词兼指 spec variable 与 spec set/SPECSET；按问题语境选定一种解释，并在 notes/uncovered 说明另一层含义。
- DPS set 是否可选存在真实矛盾：16878 写 optional DPS set，56943 把 DPS module 列入 required modules；按规矩并列两条 doc-fact，不选边。
- 02.06_Command_Reference 与 02.08_Setup_and_Result_Tools 下常有内容重复的平行副本（如 16859/56938、16878/56943、56942/56942_2）；引用按页取用，不把副本当矛盾。
- 说清“组合出电平”的两句核心原文：Level sets are created when a specset ... references an equation set；Level Specset Allocates level sets ... by applying spec values to the logical assignments。
- specset 的值赋值页（16893/56957）与 equation system 页（56948）要分开取；前者定义 equation set 引用 + 值赋值，后者定义 equation variables 的求解。
- 结构页的组件清单若同时包含“optional DPS”与“level sets”，quote 必须整段连续引用，不能跳过 DPS 去拼接 level sets。
- 概念对比题（parallel/concurrent/multi-site）的定义分散在 03.02（multi-site）、03.03（multiport）、03.01 cookbook 三个章节，只搜一个关键词会漏掉另一体系的页面；按 docs.jsonl 的 title+first_para 三路搜更稳。
- 术语页标题常不含 "test"（Parallel Tester Setup、What is Multi-Port Testing），按 "parallel test" 搜 title 会漏，要搜 "parallel"。
- 同一英文词在 raw 里有多种用法时，拆成两条 doc-fact 并列记录用法，并在 notes 说明是用法差异而非矛盾。
- 步骤列表（A test is configured ... in three steps: ...）去标签后是连续文本，可整段作一条 quote。
- 概念定义页可能只是一句话（Why Multisite 首段），机制页在别处（Parallel Tester Setup / Parallel Execution），定义与实现要分开找。
- workspace/项目/目录/文件这类资源模型题，核心定义常只在总览页首段；个别词（device folder/file）没有独立定义，需要把层级页与目录清单页交叉推断并标 inference。
- 同一术语（device folder）可能在同一手册不同章节分别指设备目录本身和项目下子目录，属词义不统一，写 notes/uncovered 并允许两种答案，不要硬判为严格矛盾。
- 表格式目录清单的 quote 可跨多行连续取（标签替换后单元格连成一段），但一条 key point 只覆盖能连续引到的行，其余例子放 accept/notes。
- device directory 与 device project 是同一目录的两种视角（文件系统目录 vs Eclipse 项目）；题目问关系时把“激活后成为项目、不改路径、只加 .project”作为核心后果。
- 概念机制题（如 ORE）：定义/用途在总览页首段，"Concept of ..." 页给注入层级与判定分工，各路径细节在 Digital/Parametric/analog 子页；跨 3-4 页是正常结构。
- 同一注入层级可能在概念页与 setup file 页用不同层级名（lowest level/test level vs test method level/firmware level），按规矩并列 doc-fact 并在 notes 说明，不选边。
- 否定边界句（It is not possible to directly inject ...）是回答“注入了什么/不是什么”的最强原文，优先单列 key point。
- 源文档用一句原文同时对比两条路径时，做成一条对比 key point 比强行拆成两句 quote 更稳（拆句会触发连续引文限制）。
- `<li>` 列表型规则去标签后以空格相连、无句末标点，可整段作为一条连续 quote。
- testflow/suite/method 三元关系题：Introduction 页给 testflow 定义，Testflow components 页把 Test suites 列为组件，各概念子页给定义，Testflow methodologies 页一句 Each test suite contains a test method 给出关键边；整体层级 raw 无单页合述，需 inference 并写 uncovered。
- 题目提示里的术语（如 test instance）可能整个 raw 都不作为概念存在；先全量搜一遍再决定，找不到就写 uncovered，不要为了迎合提示硬造 doc-fact。
- 概念定义页的组件列表（The components of a testflow include: ...）去标签后可用 include: Test suites 这种短连续片段作 quote，既能证明包含关系又避开列表干扰。
- method=class、suite=object 这类实现层关系可能藏在 SmartCalc test program structure 这类标题不含 testflow 的页面，需按 first_para/关键词交叉搜。
- 一个 test method 被多个 suite 共用的事实可能只在 clone 功能页（Cloning nodes）里用 linked test suites / clones 表述，标题不含 suite，别按标题漏掉。
- testflow 文件位置句与 master file 拆分句分属两页（Testflow file / Testflow master file），位置句可作 key point，拆分句放 accept/notes，避免同题要点过密。
- EDF/STDF 类章节页（Event Data Logging Format (EDF)、Standard Test Data Format (STDF) Overview）正文常为空、只有 Subtopics；定义要去子页或兄弟页取。
- 术语 EDF 是格式名、EDL 是事件数据日志流/文件；题干用 EDF 泛指时在 notes/uncovered 说明，不要造矛盾 key point。
- </em> 后的句号在归一化后留空格（DRLErrorMapAttr .），引用该字段名时截到词组结尾、不带句号。
- 概念三元关系题 raw 往往没有单页对比；用 inference 综合各页，并在 uncovered 明写“无单页对比”。
- 工具页（Error Map Tool）只有工具定义，真正的概念定义在其子页（Error Map，topic 55750），要顺着 Subtopics 再读一层。
- “数据在硬件里、需上传”这类后果可取自功能页（Hidden Error Map Upload）的直述句，比概念页更容易找到原文。
- ganging 类概念题在 raw 里有多个同名/近义分支（DPS 通道并联、utility block 串接、PS5000/PVI8 各自实现），先按 docs.jsonl 的 title+first_para 分流，再按题干线索（DDIC/跨卡）选分支并写入 scope/notes。
- 同一概念的定义页与操作页常分开：定义在总览页，前置命令顺序在具体 setup tasks 页；只读定义页会漏掉 DDIC→DFPS 的先后。
- 同名命令在 02.06 下常有 topic 与 topic_2 重复副本，引用统一取一个版本并在 notes 说明。
- 含标签的句号可能留下 "card ." 这样的空格，原样引用可通过 strict。
- 文档用 Alternatively 引出的第二条路径不能写成唯一前置，key point 要限定“在该方式内”。
- fixed vs equation-based timing 这类对比题，最省力的入口是 Timing Setup Commands 总览页（10585）的三句对比：标准是 equation based / equation-based 用 wavetable+equation set+timing specification / fixed 逐条 firmware 命令且整块下载；细节再回各自 Data organization 子页取。
- 02.06_Command_Reference 的 timing setup 子树与 02.08_Setup_and_Result_Tools/02.08.04.34 大量平行重复（10595/10595_2 等）；Structure_of_an_equation_based_timing_setup 与 Waveform_and_timing_sets 只在 02.08，引用时按 rel 取。
- 同一套 equation-based 数据集合在不同页分别叫 specifications / specification sets / specification set within a timing specification，是层级与措辞差异，不要并列成矛盾；102060 的 "equations sets" 是原文 typo，quote 照抄。
- GUI 层 Waveform and timing sets 页把 waveform set 说成 system memory 里的逻辑实体，并未给出它与 wavetable 的源/下载对应；遇到“两套容器”题不要把二者写成层次关系。
- fixed timing 用 logical waveform（WFDS），而同章 Defining waveform shapes 的 functional changes 写 SmarTest 6.5.2 起 logical waveforms 不再支持；文档未解释，记 notes/uncovered，不要据此断言 fixed timing 已废弃。
- UTM/类生命周期题的核心定义（class/project/library 三层）集中在 "Universal test method concept" 一页，先分清层级再取 key point，别把 test method library 当成 class。
- device 目录与 Eclipse project 的关系在 01.01.05 SmarTest project configuration，不在 02.07 Test Method Reference；跨章找关系页。
- 同一页既说 class "always contains the following methods" 又说 postParameterChange 是 optional，属措辞张力，并列记录并在 notes 解释，不要硬判矛盾。
- 模板代码注释里的 "recommended approach" 标 suggestion，不能当成框架强制生命周期回调。
- 题干提示的 init/setup/execute 可能和 raw 的 initialize()/run() 对不上；先在 raw 确认实际方法名，未文档化的写 uncovered。
- 代码注释里的星号会留在归一化文本中，引用含注释装饰的句子要原样带星号才能 strict 通过。
- 方法标题（initialize()、run()、getComment()）在归一化文本中与正文相连，可把标题一并纳入 quote，明确函数归属。
- 命令页在 02.06 下可能有 5 个内容相同副本（topic、topic_2..5），只需核对 topic 原件并统一引用 02.06.02 版本，在 notes 写明副本。
- 命令页语法 pre 内的 <a> 链接会让方括号与参数名之间出现空格（DSCP [ device_cycle ]），quote 必须原样带空格，point 里再写正常语法。
- 命令页与概念/文件页对同一机制的默认值可能不一致（默认参数行、上限数字、参数个数），题目不要求默认值时记 notes 不选边，不硬造 key point。
- .technology 参数表的 “DSCP command” 列映射常有改名（m_sets→pmu_set、pdc_sets→devicecycle_set），不要假设同名；单数/复数笔误（device_cycles vs device_cycle）记 notes。
- 表格脚注上标（3)）会留在归一化文本里，引用含脚注的行要原样保留。
- 命令页回答“何时调用/值从哪来”，文件页回答“GUI 自动写文件 vs 手改文件后手动发命令”，调用时机题必须两页都读。
- 命令参考类题先按 docs.jsonl 的 title 搜命令名：同名命令常在 02.06 的两个子树各有一份 topic/topic_2 副本，字节常完全相同，引用取 02.06.02 那份并在 notes 说明。
- <pre> 里的语法行是原样连续文本，可直接整行作 quote；参数表里 <var> 包裹的变量名同样可连续引用。
- 表格单元格里 <a>/<span> 后紧跟标点会留出空格（如 'DDIC .'、'DFPN ;'），quote 截到标签边界前的词组即可，不要为了带句号而保留怪空格。
- 同一前置条件（如 sequencer 必须 OFF）会在命令页与多张 assignment/操作页重复，措辞一致时只做一条 key point，其余页面放 accept。
- 页内张力（同一单元格先说参数 currently not used、随后又详述其用途）写进 uncovered/notes，不拆成两条 doc-fact 矛盾；跨页只是主语不同（DFPN=PMU vs DFPN 或 DFPS）也不算矛盾。
- 命令行题里“错误条件列表”往往是最直接的后果原文，单列一条 key point 比只引定义句更能支撑 rubric 的后果完整项。
- 固定 timing 命令题的定义在各命令页首段，顺序要靠 Prerequisites/Postdependencies/Postrequisites 段拼，数据组织页只给分类清单。
- 命令页首段常把命令也用于 equation based timing 的 runtime 定义，题目问 fixed timing 时把该用法放 accept/notes，不混入主定义。
- WFDS/WFDF/WAVE/ETDS 在 02.06 与 02.08 各有 _2/_3 副本，引用统一取 02.06 版本并在 notes 说明。
- 迁移章节的语句级废弃说明（WFDF statement 不能用）不等于固件命令废弃，放 notes/uncovered，不要写成命令定义。
- 含 span 标签的枚举在逗号/句号前留空格（DD2 , / ED2 .），按原文引用可通过 strict，不要手改标点。
- 单命令题（如 APDV）一页即可自足：Syntax/Parameters/Predependencies/Postdependencies/Errors 全在同页；但 Predependencies 与 Parameters 对可接受指令集合的措辞可能不同（多列一个指令），按各段原文分别记录，不当矛盾。
- 命令页常有 topic 与 topic_2 两个平行副本，先 diff 确认内容一致，再统一取 02.06.02.02 版本并在 notes 说明。
- 命令语法在 pre 块内用 span 包裹参数时，归一化后花括号内会多出空格（APDV { cmd_No }, { vect_length }），quote 必须按归一化文本取，不要手写成紧凑形式。
- 题干预设的“关联某指令集”可能比文档窄；一切以 raw 的 Predependencies/Errors 为准，参数表漏项写 uncovered。
- level 三件套命令（driver/receiver/clamp）除命令页外还有 "Set fixed ... levels" 短说明页；省略参数后的行为常只写在短说明页，命令页只给方括号语法。
- 02.06 下同名 level 命令常同时有 02.06.02.02.* 与 02.06.05.02.* 两份副本（含 _2），内容一致；quote 统一取一份并在 notes 说明。
- 同一族 level 命令的 ALL/PRM 句子措辞可能不同（有的写 except level set 0，有的不写）；只按各页原文陈述，不强行统一成矛盾。
- 同族命令里 @ 的含义按 pin 方向区分（input/output/all），引用时逐页取原句，不要用一句概括全部。
- 参数表里 "This parameter is currently not available" / "This parameter is no longer used" 常紧跟参数说明，属限制背景，可写 notes 不必单列 key point。
- 命令缩写名被标签包裹时，去标签后会在括号前留空格（如 CLMP (CLaMP level)）；quote 按归一化文本原样写。

- 同一命令页常在多个章节有逐字相同副本（md5 相同）；引用前先按 md5 去重，统一取 02.06.02.02 版本并在 notes 说明。
- 命令参数表的单元格可单独引用；被 span 包裹的取值去标签后会在逗号前留空格（MASKED ,），按归一化文本原样保留。
- 命令页的 Application 段往往是“该命令为何出现在 testflow”的唯一直接原文（如 assign value node / Site Control window），不要只读定义段。
- 运行期改值命令的临时性（不写回 setup 值、下次修改覆盖前次）常写在首段 Note，应单列 key point，不要只当补充。
- site dependent firmware commands 总表可确认命令是否依赖 site focus，但行内单元格只有 Yes，不能单独作 quote，只能作旁证写 notes。
- DCxx 命令在 02.06.02.02.* 与 02.06.11.02.* 下各有一份逐字相同副本；引用取 02.06.02.02.*，并在 notes 说明。
- 命令名被 span 包裹时，逗号枚举去标签后会在逗号前留空格（DCGM , DCRM , DCRP , DCRT）；quote 必须带这些空格才能 strict 通过。
- “配置命令要在测试执行前发出”这类时序常在 raw 里没有强制句；只能用示例顺序（配置后 FTST?）加“下一次测试执行时生效”做 inference，并写进 uncovered。
- 同一命令的示例语法可能与命令页语法不一致（如 DCRP 示例多一个 EMAP 参数）；以命令页为准，示例只用于说明操作顺序。
- 同一 Error Map 事实可能在不同章节口径不同（overview 压缩按 2000+ 周期 vs 16 的倍数）；与题目无关时记 notes，不强行做成矛盾 key point。
- 参数表里个别说明会用近似参数名（ovem_pos_int 的说明写 emap_pos）；quote 照原文，不要替文档改名。
- 提示中的层级标签（如 L2 API）可能整个 raw 都不存在：先按词边界全量扫一遍，找不到就写 uncovered，不要为迎合提示硬造 doc-fact。
- 同一页 Application note 说 always 与某 API 一起使用、而该页示例并未这样写，属文本张力：记 uncovered/notes，不硬判矛盾。
- JSON 里表示固件命令终止符的字面 
 要写成 \n；手写引文时容易把 delimited with a newline ... or a semicolon 多写一个 by，务必按归一化原文核对。
- 参数表单元格（I/O、Description）去标签后连续，可整段引用；长表字段（Answer/BinaryDataLength/BinaryData）也能一次引完。
- 入口类题目先读 Executing Firmware Commands 概览页拿三 API 并列关系，再读各 API 页拿签名与返回值。
- 流程题先按 docs.jsonl 的 title 找 “Running a <X>”“Task N: Executing...” 这类步骤页，再由页内 Before you begin 与 Related information 追前置条件页（如 loading、changing device）。
- 步骤页正文里的 “Before you begin” 常是唯一明写的前置条件（如 Make sure the ... has been loaded），比步骤正文更适合单列 key point。
- 同一节内 “To run a full testflow” 这类子标题会把前后两句隔开，跨子标题的合并 quote 会 strict 失败；按标题边界拆成两条 key point。
- 菜单/按钮被 span/a 包裹时句号前会留空格（click Run . / Then click Finish .），按归一化原文引用，不要手写正常标点。
- 流程类题（创建/编辑/运行某对象）先读 Using/总览页拿子主题树：创建页常有完整 Procedure，运行页常有 Step 1/2/3，而 Editing 总页可能只是子主题索引，编辑步骤要下钻到子页。
- 同一菜单命令在不同页可能叫法不同（Run > Run configurations vs Run > Open Run Dialog），并列写 uncovered/notes，不选边。
- 题干提示的“编译/compile”若整棵子树都搜不到，写 uncovered，不要补成一步；按子树 topic 清单逐文件扫词比全 raw 搜快。
- 向导类 Procedure（插入节点/suite）的字段列表很长，去标签后仍连续，可整段引用过 strict；但 key point 结论要收在主操作上。
- 页面 Procedure 的列表项去标签后以空格相连，跨多个动作仍是一段连续文本；长 quote 能过校验，但要注意原文 typo（filed/elevant）照抄。
- 多 site pin 流程题：总流程句只在 02.06.03.01.09（A test is configured ... in three steps），命令页 PALS/PSTE 给职责与顺序约束，GUI 步骤在 02.08.04.18.02.07.04（Define Site / Apply / Save）；只读其中一层都会漏步骤或漏前置。
- 带 <ol> 的步骤清单（in three steps: Define ... Use ... Use ...）去标签后是连续文本，可整段作一条 quote。
- GUI 过程列表里夹 figure caption（The following figure shows ...）归一化后仍连续，可整段引用；但 Before you begin / What to do next 与过程列表不连续，要单独取。
- 流程页与命令页对顺序的约束可能互相拉扯（PSTE 在 PALS 前 vs PALS before any other setup command），约束对象不同，记 notes 不拆矛盾 key point。
- 同一操作页族里 site 数上限有新老两种文本（1-1024 / 1 to 256），属文档不一致，记 uncovered+notes，不做 key point。
- 同一命令在 02.06.02.02、02.06.03.02、03.02.03.04 三处常为 md5 相同的副本，引用统一取 02.06.02.02 并在 notes 说明。

PPMU/DC 编程步骤题：DC Test Programming with PPMU 页有显式 Procedure（测量参数/relay/测量模式/clamp → TASK_LIST.execute → 取结果 → 判定记录），而 DC set、measurement set 的定义分散在 DC set management 与 Using DC Sets Economically，跨 4-5 页合成流程属正常。
注意 "measurement set" 有两层：高层 DC task API 把每组设置实现为 DC set 内的 measurement set；低层 PMU 命令用 MSET 定义 sequencer program 也叫 measurement set，不要混成一条定义。
步骤页的标题去标签后会与正文连成一句（如 "Setting up the clamp voltage to set up the clamp voltage, define..."），可整段连续引用，strict 能过。
示例代码里的函数名笔误（judgeAbdLog_PpmuMeasure）不要当事实；以正文的 judgeAndLog_PpmuMeasure 为准并写 notes。
<code> 包裹的 flag 名去标签后会带引号内空格（" log_events_enable "），quote 必须原样保留才能匹配。
- fixed level 创建流程的“命令清单”页常一页列全命令，但各命令作用在子页；DPS 命令（PSLV）不在 level set 清单里，需去 DPS set 页确认归属，不要硬塞进 level set 步骤。
- raw 的示例 level 文件内部可能有拼写笔误（如 ReCeiver），quote 必须照抄原样，不能按正常拼写改。
- “文档未规定某顺序”这类否定结论只能做成 inference key point，并在 notes 写推理链；doc-fact 只承载有原句支撑的先后。
- 同一页首段与参数段对“上限由哪个命令定义”可能写法不同（CONF vs DSCP），并列记录到 notes/uncovered，不选边。
- fixed timing 流程题没有单一流程页：命令—元素映射在数据组织页一句里，顺序要靠各命令页的 Prerequisites/Postdependencies/Postrequisites 拼。
- 数据组织页的命令列举顺序与父页子主题顺序可能不同（如 ETDS/PCLK 对调），属列举差异，不是强制先后，写 uncovered。
- WAVE 的前置条件写 WFDS 或 WFDF，而 fixed timing 子主题页只提 WFDS；替代命令要回命令页确认。
- 某类 set 是否需单独创建，常只由另一条命令的自动新建句说明（如 PCLK 超过 TSUS/WSUS 上限时新建），不要凭空写 create 步骤。
- 命令页 Postdependencies 里的生效时机（下一次 functional test 重新激活）是后果完整项的直接原文。
流程类题目若 raw 无单页全流程，按“定义/创建页—执行页—控制命令表页”三组拼接，并在 notes/uncovered 明说无单页覆盖。
sequencer/label 流程题的核心叙述页集中在 02.06.07.01.07（编辑与执行 label）与 02.06.07.01.06.02（Controlling the sequencers），命令细节去 02.06.02.02 命令页取。
题干提示的步骤可能是编辑前置而非执行前置（TSTL 只与编辑命令绑定），先区分“编辑/构建”与“执行/启动”两阶段再定 key point。
编辑命令（APDV 等）的 TSTL 前置常写在命令页 Predependencies 段，单读概念页会漏。
命令页表格单元格短句（Serves to start and stop the sequencers）可单独作 quote 通过 strict；但表格前后标题文字会与单元格连成一句，取单元格本身即可。
命令页 Example 段的命令行与说明句去标签后连成连续文本（SQST RUN This example ...），可取整段证明命令效果。
命令页副本在 02.06.02.02 与 02.06.07.02 各一份时统一取前者，叙述页（10540/10552/59064 等）通常只在 02.06.07.01 下无副本。
- 最小配置/流程题 raw 常常没有单页编号步骤；要按 GUI 任务页（New Device wizard）+ 命令总览页（System preparation）+ 各命令页拼，完整顺序标 inference 并写 uncovered。
- 同一命令在总览页与命令页的参数清单可能不同（DSCP 的 analog sets vs period_res_prec），属真实不一致，记 notes/uncovered，不硬造矛盾 key point（题目不依赖该清单时）。
- New Device wizard 的 extra options（系统参数最大值）是 DSCP 上限参数的 GUI 入口；.technology 页的 "DSCP command" 列是把 GUI 字段映射到命令参数的桥，流程题要两页都读。
- 同一 Creating a new device 在 02.08.04.15.01 / 01.01.10.03.01 / 01.07.01.01 三处副本，引用统一取 02.08.04.15.01 并在 notes 说明。
- "change device" 页把 Device text box 说成输入 device project 的名称与完整路径，可作为 project=device directory 的旁证。
- 流程题先按页面自带的 Procedure 编号拆 key point；条件分支（如“范围外换 block 重复”）放 accept/后果项，不单独当主步骤。
- Error Map 类题要区分“打开工具查看”与“读取已有日志文件”：Error Map Tool 是用 Result > Execute 重新执行测试采集，不是从日志文件读。
- 日志类题把“生成”和“读取”分开：生成在 Datalog Control（Start Lot 对 following executions），读取在 Integrated Result Tool 的 Data Log Explorer 或命令行 STDFreader。
- Datalog Control 的适用范围（只用于 testflow，不用于 test program）常是题干没问但评分要的 caveat，单列一条。
- “设置从下次 testflow 执行生效”可用来推断“日志必须事前启动”；这类跨句推断标 inference 并写推理链。
- STDF/EDL/EDF 术语在不同页不统一（EDL file vs Event Data Logging Format），按各页原文引用，不造矛盾。
- Task 步骤表的 Software Tool 列在去标签后会丢失；quote 只取任务句，工具名写进 point，并回原表核对工具归属。
- 题干难度标注（跨 2-3 页）与三块主题实际页数可能不符：结果/Error Map/日志各有一套流程页，先按主题分组，再每组取核心页与细节页。
