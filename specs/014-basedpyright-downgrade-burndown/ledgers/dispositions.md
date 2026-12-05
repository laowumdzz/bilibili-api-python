# 处置记录（dispositions）

对"代码行为可疑"诊断逐条定性的结果（规格 FR-007 / 用户故事 4）。
格式与更新规则见 contracts/ledgers.md；`class` 取值：`cascade` / `annotation` /
`redundant` / `dead-private` / `defect` / `design` / `signature-compat`。

| rule | location | class | action | compat_impact | batch |
|---|---|---|---|---|---|
| n/a（测试暴露，非诊断） | bilibili_api/tools/ivitools/player.py:216 | defect | 行为修复（提交 fb8454e）；回归用例 tests/test_offline_interactive_video.py::test_player_condition_and_command（因 PyQt6 开发依赖就位首次实际运行而暴露：变量赋值命令的变量名未去除尾部空格，赋值静默失效） | 行为修复：带空格的赋值命令从"静默不生效"恢复为按 interactive_video 同名类语义生效 | B0 |
