# answer-author 工作笔记

> 只记经验，不记具体题目的答案。一条一行，新的加在末尾。

- （初始化）答案必须由 raw 裁定；key point 的 quote 必须是连续逐字文本。
- （初始化）表格内容引单元格文本；不要把整张表塞进一条 quote。
- raw 是扁平的 topic 数字文件名（如 91571.htm），不能用 docs.jsonl 的 rel 当 raw 路径；要用 frontmatter.source_topic 映射。
- 在 15000+ 文件的 raw 目录直接 rg 会超时；先用 docs.jsonl 的 title/first_para 过滤出候选 rel，再读对应 topic 文件。
- span/kbd/filepath 包裹的词在去标签后会在标点前留下空格，quote 要么避开标签边界，要么按校验器归一化结果取连续片段。
- 同一页 Note 与 Rules 对同一事实的措辞可能不同（如 backward/downward compatible），语义一致就记 notes，不要硬造两条矛盾 key point。
- 文档示例里的版本号与路径可能对不上，属于笔误，记 notes 即可，不当 key point。
