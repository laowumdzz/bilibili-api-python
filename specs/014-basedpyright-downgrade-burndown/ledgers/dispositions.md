# 处置记录（dispositions）

对"代码行为可疑"诊断逐条定性的结果（规格 FR-007 / 用户故事 4）。
格式与更新规则见 contracts/ledgers.md；`class` 取值：`cascade` / `annotation` /
`redundant` / `dead-private` / `defect` / `design` / `signature-compat`。

| rule | location | class | action | compat_impact | batch |
|---|---|---|---|---|---|
| n/a（测试暴露，非诊断） | bilibili_api/tools/ivitools/player.py:216 | defect | 行为修复（提交 fb8454e）；回归用例 tests/test_offline_interactive_video.py::test_player_condition_and_command（因 PyQt6 开发依赖就位首次实际运行而暴露：变量赋值命令的变量名未去除尾部空格，赋值静默失效） | 行为修复：带空格的赋值命令从"静默不生效"恢复为按 interactive_video 同名类语义生效 | B0 |
| reportDeprecated | bilibili_api/login_v2.py:53,311 与 bilibili_api/watchroom.py:87（含 2 处导入行） | annotation | 纯注解级等价改写 Union[A, B] → A \| B（refactor(types) B1 提交）；无引用 Union 导入删除 | 无 | B1 |
| reportImplicitStringConcatenation | credential_store_sqlite.py:116,121,349,377 与适配器 NoneBotClient.py:89、accounts.py:60-62、adapter.py:132,214、config.py:181,188,232、scheduler.py:306,496 共 13 处 | redundant | 相邻字面量本应为一个字符串：改显式 + 拼接，运行时值逐字节不变（refactor(types) B1 提交） | 无 | B1 |
| reportInvalidCast | utils/_api.py:471,493、game.py:211、适配器 NoneBotClient.py:433,476,587 共 6 处 | annotation | 类型已在别处得到保证的收窄：按 contracts/annotation-conventions.md 第 3 节先转 object 再 cast（refactor(types) B1 提交） | 无 | B1 |
| reportUnnecessaryCast | 适配器 NoneBotClient.py:480 | annotation | 源表达式已为 Any：cast(Any, …) 一律消除，直接以声明类型承接（refactor(types) B1 提交） | 无 | B1 |
| reportRedeclaration | live.py:138、utils/_api.py:316、video_uploader.py:306 | redundant | 分支内重复注解改为声明一次；类级裸注解与 __init__ 注解重复者删除（refactor(types) B1 提交）；同名遮蔽均未丢失信息 | 无 | B1 |
| reportCallInDefaultInitializer | session.py:66、utils/danmaku.py:67 | defect | 行为修复（fix 提交）+ 回归用例 tests/test_offline_default_eval_time.py：默认值改为 None 哨兵并在调用时求值 | 行为修复：缺省调用从"导入时刻的同一时间戳"恢复为按次取当前时间；签名默认值表示 int → None（快照差集已登记） | B1 |
| reportUnusedImport | tools/ivitools/__main__.py:35 | design | 入账（suppressions.md 对应行）：PyQt6 可用性探测导入属有意设计 | 无 | B1 |
| n/a（随批暴露） | bilibili_api/vote.py:60 | defect | 行为修复（B3 refactor(types) 同批独立说明；回归用例 tests/test_offline_vote_choices.py）：remove_choice(index) 误用 list.remove(value)，运行时必抛 ValueError，修正为 del choices[index] | 行为修复：按索引移除从"必抛异常"恢复为按 docstring 语义工作 | B3 |
| reportUnusedFunction（R10 前置查证，诊断处置归 T055） | bilibili_api/utils/_anti_spider.py:439,461 | design | 查证结论（T052 登记）：`_enc_dm` / `_enc_sign` 在 `bilibili_api/utils/_api.py:257,280,282` 实际使用（dm 风控字段补全与 APP sign 签名链路），reportUnusedFunction 的报出与实际使用相悖——检查器未把跨模块使用点计入，属分析盲区而非死代码；T055 须按工具限制逐处忽略（suppressions.md `category = third-party`），MUST NOT 删除函数 | 无 | B5 |
| reportUnusedParameter | bilibili_api/user.py:273（get_user_fav_tag 的 pn / ps） | defect | 行为修复（提交 6d35581；回归用例 tests/test_offline_unused_param_fixes.py）：端点 `x/space/tag/sub/list` 官方定义支持 `pn` / `ps`（data/api/user.json），历史实现将两参数注释掉静默忽略，分页永不生效；修复后原样下发 | 行为修复：分页参数从"静默失效"恢复为按 docstring 语义下发端点 | B6 |
| reportUnusedParameter | bilibili_api/utils/parse_link.py:434（parse_episode 的 credential，EP / SS 两路径） | defect | 行为修复（提交 6d35581；回归用例 tests/test_offline_unused_param_fixes.py）：同模块其余解析器（Bangumi / FavoriteList / Opus / DLC）均透传 credential，唯 parse_episode 构造 Episode 时丢弃；修复后透传调用方凭据 | 行为修复：番剧链接解析产物从"凭据被静默丢弃（回落未登录凭据）"恢复为携带调用方凭据 | B6 |
| reportUnusedParameter | bilibili_api/utils/_api.py:505（bili_simple_download 的 intro）与 bilibili_api/utils/parse_link.py:734（parse_nianshizhiwang 的 url） | signature-compat | 两处公开函数的历史形参保留并逐处忽略入账（suppressions.md design 行）：intro 为公开下载函数历史签名（移除即破坏兼容，实现无简述展示形态）；parse_nianshizhiwang 为公开解析器历史占位（全仓零调用方，nianshizhiwang 链接已由 parse_bnj 识别，保留导出兼容） | 无 | B6 |
| reportUnusedParameter | _live_danmaku.py:618,645、ivitools/download.py:21–45（7 处）、ivitools/player.py:399,633、utils/geetest.py:246 共 12 处 | design | 回调 / Qt 覆写 / 生成器约定的签名占位参数逐处忽略入账；其中 geetest content_type 一处与任务清单前提不同：ServerThread 将处理器类型定为 `Callable[[str, str], str]`（geetest.py:98），content_type 受回调协议约束、不可单独删除，故按设计保留（任务清单曾列为"无签名约束可删"，以源码实况为准） | 无 | B6 |
| reportUnusedCallResult | 基础包 116 处（31 文件）+ 适配器 19 处（5 文件） | redundant | 全量逐处复核后定性为"有意丢弃的协议性返回值"：文件写入 / dict.pop / task.cancel / stream.seek / protobuf 未知字段跳过读取 / 缓存预热（get_all、get_info、get_room_play_info、get_tag_info、_get_wbi_keys、request_ass_data_json）/ builder 链式返回 / Qt connect / sqlite execute / fire-and-forget 任务与探速 POST / result_dict() 仅作错误检查通道（await 保证异常传播，载荷不使用）。统一以 `_ = f()` 显式丢弃表达（零运行时变更，提交 fe8b828 基础包 / 7dec99a 适配器）；逐条三分未发现返回值本应使用的真实缺陷，也无返回注解不准需校正者 | 无 | B6 |
