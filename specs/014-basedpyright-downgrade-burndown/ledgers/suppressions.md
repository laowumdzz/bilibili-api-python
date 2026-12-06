# 抑制与收窄账本（suppressions）

与源码中的规则级忽略注记、带依据的 `cast` 收窄点一一对应（规格 FR-005 / FR-006 /
SC-004）。格式与更新规则见 contracts/ledgers.md。存量一律 `origin = legacy`。

核对口径（B0 建立）：源码中 `# pyright: ignore` 出现 16 处、`cast(` 调用 91 处
（检索命中 92 处，剔除 `GoldRankBroadcast(` 的非调用命中 1 处）。

核对口径（2026-12-06，T078 扩展）：终态实测 suppress 232 处 / cast 109 处
（`cast(` 以 tokenize 识别调用位置计数，检索式计数含非调用命中不可用）；核对
不止于位置集合与条数——逐位置比对注记规则名与账本 `rules` 列一致（一行多
规则按集合比对）。2026-12-06 按此口径复跑核对通过（更正过程见文末更正节）。

核对口径（2026-12-06，T084 扩展）：在 T078 口径上再逐位置比对 cast 目标类型
与就地依据。目标类型取源码该位置 `cast(第一实参)` 的表达式文本（同一行存在
嵌套 cast 时任取一一匹配），账本可用完整表达式、根类型或"根类型 + 联合后缀"
缩写（如 `dict`、`dict | None`）。依据取该语句的就地锚点（紧邻上方注释块、
语句内注释、紧邻上一同类语句的共用注释块、所在函数 docstring），账本 `basis`
与锚点须同指一个收窄点（归一化后互相包含，或相似度 ≥ 0.5）；未达阈值的 6 对
经逐条人工裁决为同一收窄点的不同措辞，裁决清单见文末「更正行（2026-12-06，
T084 / T085）」节。核对工具为仓库外临时脚本（tokenize 识别注记与 `cast(`
调用位置、ast 解析 cast 第一实参），不入库。

2026-12-06 按 T084 / T085 口径复跑结果：**suppress 232 处 / cast 109 处，位置
集合差集 0、条数差集 0、suppress 规则名不一致 0、cast 目标类型不一致 0、依据
错挂 0**（109 处中 103 处经自动比对通过、6 处经人工裁决同指一个收窄点）。

## 规则级忽略注记（kind = suppress）

| kind | location | rules / 目标类型 | category | basis | origin |
|---|---|---|---|---|---|
| suppress | bilibili_api/bangumi.py:1070 | reportUninitializedInstanceVariable | design | 动态属性填充（__dict__.update / 外部构造），有意设计 | added |






| suppress | bilibili_api/bangumi.py:1398 | reportIncompatibleMethodOverride | design | Episode 与 Video 的同步 / 异步签名无法无损对齐：get_bvid 父类同步、子类异步 | legacy |


| suppress | bilibili_api/bangumi.py:1412 | reportIncompatibleMethodOverride | design | 同上：get_aid 父类同步、子类异步 | legacy |


| suppress | bilibili_api/bangumi.py:1605 | reportIncompatibleMethodOverride | design | 同上：get_danmakus 参数与返回形态差异 | legacy |


| suppress | bilibili_api/bangumi.py:1628 | reportIncompatibleMethodOverride | design | 同上：get_history_danmaku_index 返回形态差异 | legacy |


| suppress | bilibili_api/bangumi.py:1642 | reportIncompatibleMethodOverride | design | 同上：send_danmaku 返回形态差异 | legacy |


| suppress | bilibili_api/bangumi.py:1656 | reportIncompatibleMethodOverride | design | 同上：recall_danmaku 返回形态差异 | legacy |


| suppress | bilibili_api/login_v2.py:21 | reportMissingTypeStubs | third-party | qrcode_terminal 无 py.typed 且 PyPI 无存根包（research.md R5）；使用点就地最小包装 | added |


| suppress | bilibili_api/_live_danmaku.py:612 | reportUninitializedInstanceVariable | design | 动态属性填充（__dict__.update / 外部构造），有意设计 | added |


| suppress | bilibili_api/_live_danmaku.py:794 | reportAttributeAccessIssue | design | Credential.dedeuserid 注解为 str \| None，匿名哨兵 0 为既有的跨类型哨兵用法（未提供登录凭据时的匿名连接） | legacy |


| suppress | bilibili_api/_live_danmaku.py:814 | reportAttributeAccessIssue | design | 同上（获取用户信息失败回退的匿名哨兵 0） | legacy |


| suppress | bilibili_api/_live_danmaku.py:894 | reportArgumentType | design | ws_send 形参存根为 int 连接编号，__ws 声明为 int \| None；心跳任务仅在连接建立后启动，None 形态运行时不可达（就地理由见源码注释） | legacy |


| suppress | bilibili_api/tools/ivitools/player.py:294 | reportUninitializedInstanceVariable | design | Qt GUI 生命周期：播放进度由进度回调延迟赋值，类层声明仅为类型提示 | added |


| suppress | bilibili_api/tools/ivitools/__main__.py:35 | reportUnusedImport | design | PyQt6 可用性探测导入（仅 try/except 判存在，不引用）；真修为 importlib 探测会改变运行时形态，属有意设计 | added |


| suppress | bilibili_api/_pyinstaller/hook-bilibili_api.py:2 | reportMissingModuleSource | third-party | PyInstaller 为可选依赖且不引入开发环境，导入缺失为预期形态 | legacy |



## cast 收窄点（kind = cast）

| kind | location | rules / 目标类型 | category | basis | origin |
|---|---|---|---|---|---|
| cast | bilibili_api/article.py:569 | Tag | narrow | 构造时内容包于 `<div>` 中，root 必存在 | legacy |


| cast | bilibili_api/audio_uploader.py:559 | dict | narrow | 该端点响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |


| cast | bilibili_api/audio_uploader.py:588 | dict | narrow | JSON 对象收窄（同上） | legacy |


| cast | bilibili_api/audio_uploader.py:716 | int | narrow | 端点 data 恒为歌曲 id（int），此处为唯一收窄点 | legacy |


| cast | bilibili_api/audio_uploader.py:763 | str | narrow | 端点 data 恒为歌词上传后的回显 URL（str），此处为唯一收窄点 | legacy |


| cast | bilibili_api/audio_uploader.py:798 | str | narrow | 端点 data 恒为封面 URL（str），此处为唯一收窄点 | legacy |


| cast | bilibili_api/bangumi.py:1113 | dict | narrow | __fetch_raw() 保证 __up_info 为 dict；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/bangumi.py:1408 | str | narrow | __fetch_bangumi() 保证 __ep_bvid 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/bangumi.py:1422 | int | narrow | __fetch_bangumi() 保证 __ep_aid 已赋值（JSON int）；await 之后收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/bangumi.py:1498 | Bangumi | narrow | __fetch_bangumi() 保证 self.bangumi 已构造；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/bangumi.py:1586 | bytes | narrow | byte=True 时 request() 按契约返回原始字节流，联合返回类型无法表达该模式约束，此处为唯一收窄点 | legacy |


| cast | bilibili_api/bangumi.py:1696 | dict | narrow | 声明与父类保持一致；字幕缺失时上游 .get 返回 None 为既有运行时形态，此处为唯一收窄点 | legacy |


| cast | bilibili_api/cheese.py:193 | int | narrow | __fetch_meta() 保证 __aid 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/cheese.py:205 | int | narrow | __fetch_meta() 保证 __cid 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/cheese.py:217 | dict | narrow | __fetch_meta() 保证 __meta 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/cheese.py:229 | CheeseList | narrow | __fetch_meta() 保证 cheese 已构造；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/cheese.py:303 | bytes | narrow | byte=True 时 request() 按契约返回原始字节流，此处为唯一收窄点 | legacy |


| cast | bilibili_api/cheese.py:357 | int | narrow | to_seg 缺省时已由 meta 的 duration 整除赋值（int），None 分支上方已被兜底，此处为唯一收窄点 | legacy |


| cast | bilibili_api/cheese.py:371 | bytes | narrow | byte=True 契约收窄（同上） | legacy |


| cast | bilibili_api/cheese.py:385 | dict | narrow | raw=True 时 request() 按契约返回完整 JSON 响应体（本端点恒为 JSON 对象），此处为唯一收窄点 | legacy |


| cast | bilibili_api/cheese.py:546 | bytes | narrow | byte=True 契约收窄（同上） | legacy |


| cast | bilibili_api/clients/AioHTTPClient.py:218 | dict | narrow | files 场景下 data 契约上为表单字段字典（唯一收窄点） | legacy |


| cast | bilibili_api/clients/HTTPXClient.py:291 | dict \| None | narrow | ABC 契约的 data 为 dict \| str \| bytes（httpx 运行时均支持，存根仅声明 Mapping），两处均为唯一收窄点 | legacy |


| cast | bilibili_api/clients/HTTPXClient.py:292 | dict | narrow | files 已由 _open_request_files 转换为 requests 风格元组字典（同上） | legacy |


| cast | bilibili_api/dynamic.py:101 | dict | narrow | name2uid 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


| cast | bilibili_api/favorite_list.py:154 | int | narrow | 校验后 __media_id 必非 None，该事实无法经 raise_for_statement 向类型层传导 | legacy |


| cast | bilibili_api/favorite_list.py:183 | int | narrow | 校验后 __media_id 必非 None，该事实无法经 raise_for_statement 向类型层传导 | legacy |


| cast | bilibili_api/game.py:211 | list | narrow | opensearch 端点返回 JSON 数组，raw=True 契约收窄（唯一收窄点） | legacy |


| cast | bilibili_api/game.py:213 | object | narrow | 不重叠联合（request() 诚实联合类型）的 object 中转收窄，contracts/annotation-conventions.md 第 3 节写法（B1 随 reportInvalidCast 清零加入） | added |


| cast | bilibili_api/garb.py:139 | int | narrow | get_info() 保证 __lottery_id 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/interactive_video.py:341 | int | narrow | 复核结论（T045）：受限求值可返回 bool / int / float，互动变量赋值场景按 InteractiveVariable(var_value: int) 既有契约收窄为 int（float 载荷为上游脚本自由度，运行时透传不变） | legacy |


| cast | bilibili_api/interactive_video.py:404 | dict | narrow | get_edge_info 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


| cast | bilibili_api/interactive_video.py:589 | dict | narrow | get_edge_info 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


| cast | bilibili_api/interactive_video.py:756 | dict | narrow | get_edge_info 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


| cast | bilibili_api/interactive_video.py:1177 | node_info | narrow | 既有实现假定比较对象必为 node_info；保持该行为，仅收窄类型 | legacy |


| cast | bilibili_api/live.py:223 | int | narrow | 属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/login_v2.py:54 | dict | narrow | 统一的形状收窄点（spec 005 FR-004 的中心收窄，替代散落 cast；见所在函数 docstring） | legacy |


| cast | bilibili_api/login_v2.py:452 | Credential | narrow | raise_for_statement 向类型层传导，此处为唯一收窄点 | legacy |


| cast | bilibili_api/login_v2.py:497 | Callable[[str], str] | narrow | qrcode_terminal 无类型信息（research.md R5），qr_terminal_str(s) 运行时契约即 str → str；第三方单点收窄（B4） | added |


| cast | bilibili_api/login_v2.py:532 | dict | narrow | poll 的 data 字段恒为 JSON 对象（含 code / refresh_token 等），此处统一收窄为 dict | legacy |


| cast | bilibili_api/search.py:274 | dict | narrow | raw=True 契约收窄：该模式返回完整 JSON 对象而非提取 data 字段（唯一收窄点） | legacy |


| cast | bilibili_api/session.py:408 | Picture | narrow | raise_for_statement 校验后 content 必为 Picture，该事实无法向类型层传导，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/geetest.py:194 | GeetestType | narrow | test_generated() 为真即 test_type 已赋值，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/geetest.py:321 | str | narrow | 服务启动后 url 必已赋值；thread 属性收窄经布尔判定成立，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/initial_state.py:87 | bytes | narrow | byte=True 契约收窄：该模式返回原始字节流（唯一收窄点） | legacy |


| cast | bilibili_api/utils/parse_link.py:482 | dict | narrow | get_list_raw 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


| cast | bilibili_api/utils/upos.py:279 | dict | narrow | upos 提交接口响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/_anti_spider.py:103 | dict | narrow | spi 端点响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/_anti_spider.py:426 | dict | narrow | 激活接口响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/_anti_spider.py:510 | dict | narrow | bili_ticket 端点响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/_api.py:181 | dict[str, BiliAPIFile] | narrow | 占位清空：仅保留键，真实文件字典经 update_files 恢复 | legacy |


| cast | bilibili_api/utils/_api.py:473 | dict | narrow | result() 按"声明返回 dict 的端点契约"收窄（research.md R2 备选项 ③ 单独评估的既定结论） | legacy |


| cast | bilibili_api/utils/_api.py:495 | list | narrow | 按"声明返回 list 的端点契约"收窄，保持零运行时变更 | legacy |


| cast | bilibili_api/utils/_credential.py:394 | dict | narrow | 刷新接口响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/_wbi.py:149 | dict | narrow | nav 接口响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:173 | Awaitable[str] | narrow | 子类（如 Episode）会以 async 覆写同名方法；同步声明下协程分支需显式收窄 | legacy |


| cast | bilibili_api/video.py:180 | Awaitable[int] | narrow | 子类（如 Episode）会以 async 覆写同名方法；同步声明下协程分支需显式收窄 | legacy |


| cast | bilibili_api/video.py:228 | str | narrow | 番剧信息的 redirect_url 恒为跳转链接字符串，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:483 | bool | narrow | 端点 data 恒为 bool（是否已点赞），联合返回类型无法表达端点形状契约，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:614 | bytes | narrow | byte=True 时 request() 按契约返回原始字节流，联合返回类型无法表达该模式约束，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:682 | int | narrow | to_seg 未命中时为 None：cid 取自 __get_cid_by_index，与 pages 中的 cid 必匹配，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:696 | bytes | narrow | byte=True 契约收窄（同上） | legacy |


| cast | bilibili_api/video.py:723 | bytes | narrow | byte=True 契约收窄（同上） | legacy |


| cast | bilibili_api/video.py:899 | bytes | narrow | byte=True 契约收窄（同上） | legacy |


| cast | bilibili_api/video.py:957 | int | narrow | cid 与 page_index 至少提供其一为调用约束；get_cid 需要必填 int，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:1068 | int | narrow | 端点 data 恒为 int（分享后的分享总数），此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:1196 | dict | narrow | 声明 dict；字幕缺失时上游 .get 返回 None 为既有运行时形态，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:1380 | dict | narrow | raw=True 时 request() 按契约返回完整 JSON 响应体（本端点恒为 JSON 对象），此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:1440 | dict | narrow | raw=True 时 request() 按契约返回完整 JSON 响应体（本端点恒为 JSON 对象），此处为唯一收窄点 | legacy |


| cast | bilibili_api/video.py:1469 | dict | narrow | raw=True 契约收窄（同上） | legacy |


| cast | bilibili_api/video_tag.py:53 | int | narrow | get_tag_info() 保证 __tag_id 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video_tag.py:65 | str | narrow | get_tag_info() 保证 __tag_name 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video_uploader.py:100 | dict | narrow | 全部线路测速失败时 fastest_line 维持既有 None 返回形态，声明沿用 dict | legacy |


| cast | bilibili_api/video_uploader.py:654 | int | narrow | __init__ 已将 datetime 归一为 int 时间戳，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video_uploader.py:738 | str | narrow | cover 参数为 str \| Picture：Picture 分支已由 isinstance 排除，剩余分支恒为 str | legacy |


| cast | bilibili_api/video_uploader.py:755 | dict | narrow | _preupload 仅在 start() 之后执行，self.line 已被 _choose_line 返回值覆盖为 dict，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video_uploader.py:785 | dict | narrow | 该端点响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |


| cast | bilibili_api/video_uploader.py:817 | dict | narrow | JSON 对象收窄（同上） | legacy |


| cast | bilibili_api/video_uploader.py:1086 | dict | narrow | 上传目标 URL；self.line 已被 start() 中的 _choose_line 返回值覆盖为 dict（唯一收窄点） | legacy |


| cast | bilibili_api/video_uploader.py:1179 | dict | narrow | self.line 已被 start() 中的 _choose_line 返回值覆盖为 dict（唯一收窄点） | legacy |


| cast | bilibili_api/video_uploader.py:1203 | dict | narrow | JSON 对象收窄（同上） | legacy |


| cast | bilibili_api/watchroom.py:169 | int | narrow | __fetch_meta() 保证 __season_id 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/watchroom.py:181 | int | narrow | __fetch_meta() 保证 __episode_id 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/_video_download.py:451 | list[VideoStreamDownloadURL \| AudioStreamDownloadURL \| FLVStreamDownloadURL \| MP4StreamDownloadURL \| None] | narrow | detect_all 推断返回不含 None 的窄列表；list 不变，显式对齐本方法声明的宽类型 | legacy |


| cast | nonebot-adapter/nonebot/adapters/bilibili_live/bot.py:307 | Event | narrow | 派发到本适配器的事件恒为自有 Event 子类（adapter 内部构造），reply 逻辑仅在其上可用 | legacy |



| cast | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:440 | HTTPClientMixin | narrow | 构造期已对 __driver 运行时校验 HTTPClientMixin（isinstance），该事实无法向类型层传导；不重叠联合按约定第 3 节先转 object 再 cast | legacy |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:484 | HTTPClientMixin | narrow | 构造期已对 __driver 运行时校验 HTTPClientMixin（isinstance），该事实无法向类型层传导；不重叠联合按约定第 3 节先转 object 再 cast | legacy |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:563 | Callable[[], Awaitable[None]] | narrow | handle.chunks 为异步生成器，getattr 取得的 aclose 恒为该形态，此处为唯一收窄点 | legacy |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:601 | WebSocketClientMixin | narrow | ensure_websocket_support 已运行时校验 __driver 实现 WebSocketClientMixin，该事实无法向类型层传导；不重叠联合按约定第 3 节先转 object 再 cast | legacy |





| suppress | bilibili_api/utils/_third_party_wrappers.py:10 | reportMissingTypeStubs | third-party | brotli 无 py.typed 且 PyPI 无存根包（research.md R5）；共享最小包装模块统一承接 | added |


| suppress | bilibili_api/login_v2.py:493 | reportArgumentType | design | PIL Image.save 对路径类型存根比运行时更严格（路径含中文时的既有运行形态） | legacy |


| suppress | bilibili_api/session.py:18 | reportMissingTypeStubs | third-party | apscheduler 无 py.typed 且 PyPI 无存根包（research.md R5）；使用点 AsyncIOScheduler 直接注解 | added |


| suppress | bilibili_api/_live_danmaku.py:915 | reportArgumentType | design | 同上（文本消息路径 __send，仅在 ws_create 之后被调用，None 形态运行时不可达；就地理由见源码注释） | legacy |


| suppress | bilibili_api/_video_monitor.py:148 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/_video_monitor.py:156 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/_video_monitor.py:161 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/_video_monitor.py:162 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/audio_uploader.py:595 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/audio_uploader.py:728 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/bangumi.py:1766 | reportIncompatibleMethodOverride | design | 同上：get_ai_conclusion 参数形态差异 | added |


| suppress | bilibili_api/interactive_video.py:1169 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/interactive_video.py:1170 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/interactive_video.py:1171 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/interactive_video.py:1172 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:286 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:287 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:288 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:289 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:290 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:291 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:292 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:293 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/session.py:531 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:309 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:310 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:313 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:315 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:316 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:319 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:324 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:327 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:330 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:333 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:342 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:345 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:351 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:354 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:357 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:361 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:364 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:383 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:384 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:385 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:386 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:387 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:388 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:391 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:392 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:393 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:395 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:396 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |








| suppress | bilibili_api/utils/geetest.py:124 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/video.py:135 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/video.py:136 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/video_uploader.py:565 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/video_uploader.py:633 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:595 | reportAttributeAccessIssue | design | 类外写入 InteractiveVariable 名称重整私有值槽，工具存根不可见（mimosa-ignore） | legacy |


| cast | bilibili_api/game.py:229 | bytes | narrow | byte=True 契约收窄（同上） | legacy |

| cast | bilibili_api/session.py:540 | Callable[..., Any] | narrow | apscheduler 无类型信息（research.md R5），scheduled_job 运行时契约即 trigger 位置参数 + kwargs → 类装饰器；第三方单点收窄（B4） | added |

| suppress | bilibili_api/_video_appeal.py:53 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:57 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:61 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:65 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:69 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:73 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:77 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:81 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:85 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:89 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:93 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:97 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:101 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:105 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:109 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:113 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:117 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:121 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:125 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:129 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:133 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:137 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | bilibili_api/_video_appeal.py:141 | reportSelfClsParameterName | design | 伪枚举成员方法（调用即返回常量值），无 self 为既有公共形态；改名属公共签名变更（contracts/public-api-compatibility.md 已知雷区） | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:41 | reportMissingSuperCall | design | 自定义异常不调 Exception.__init__ 以保持 args 与 str(e) 的既有可观测行为（补调属行为变更） | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:58 | reportUnsafeMultipleInheritance | design | nonebot 适配器异常层次的多继承为既有设计（与 nonebot 内置适配器一致），补 ABC 改变 MRO 属破坏性变更 | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:62 | reportUnsafeMultipleInheritance | design | 同上：适配器异常层次既有设计 | added |

| cast | bilibili_api/ass.py:167 | dict[str, Any] | narrow | to_ass 约定在 request_ass_data_json() 成功后调用，__json_subtitle_data 运行时必为 dict（未请求时原实现在取值处即抛 TypeError）；仅类型收窄，运行时不变（B4） | added |

| cast | bilibili_api/dynamic.py:412 | str | narrow | base_split 调用方恒以纯文本列表起始，被弹出的末位片段运行时必为 str（dict 仅被追加、从不被弹出）（B4） | added |

| cast | bilibili_api/login_v2.py:557 | dict | narrow | TV 轮询响应体恒为 JSON 对象（含 code 与 data.cookie_info），此处统一收窄为 dict | legacy |

| cast | bilibili_api/session.py:583 | dict[Any, Event] | narrow | 撤回事件的 content 携带被撤回消息 msg_key（int / str 不定），与 str 键字典的既有宽松查找形态保持一致，此处仅作类型层收放（运行时不变） | added |

| cast | bilibili_api/session.py:640 | Callable[[str], None] | narrow | 同 run() 的 scheduled_job（apscheduler 无类型信息），remove_job(job_id) 运行时契约；第三方单点收窄（B4） | added |

| cast | bilibili_api/utils/AsyncEvent.py:143 | Callable[..., Any] | narrow | 监听器契约即「可调用或协程对象」，协程对象运行时同样可调用（返回其自身），收窄为 Callable 统一调用形态（B4） | added |

| cast | bilibili_api/utils/_third_party_wrappers.py:15 | Callable[[bytes], bytes] | narrow | brotli 无类型信息的 C 扩展模块（research.md R5），decompress 运行时签名即 bytes → bytes；getattr 模块级单点收窄（B4） | added |

| cast | bilibili_api/utils/_third_party_wrappers.py:16 | Callable[[Any], bytes] | narrow | brotli 无类型信息的 C 扩展模块（research.md R5），compress 运行时签名即 (bytes/str, ...) → bytes；getattr 模块级单点收窄（B4） | added |

| cast | bilibili_api/utils/credential_store_sqlite.py:422 | Callable[..., Any] | narrow | 当前 pycryptodome 存根的 AES.new 重载含无法解析的 CTR counter 字典形态；GCM 分支运行时契约即 (key, MODE_GCM, nonce=…) → cipher 对象；第三方单点收窄（B4） | added |

| cast | bilibili_api/utils/credential_store_sqlite.py:460 | Callable[..., Any] | narrow | 同 _encode_record（AES.new 存根退化，GCM 分支单点收窄）（B4） | added |

| cast | bilibili_api/utils/picture.py:245 | Callable[..., Image.Image] | narrow | 当前 Pillow 存根的 resize 形参含依赖 numpy 的联合成员（本环境不可解析）；运行时契约即接受 (width, height) 元组并返回缩放后 Image；第三方单点收窄（B4） | added |

| cast | bilibili_api/utils/user_render_data.py:35 | Callable[..., dict[str, Any]] | narrow | 当前 PyJWT 存根的 decode 形参联合含无法解析的密钥形态；本调用不验签，运行时契约即 jwt + options → dict[str, Any]；第三方单点收窄（B4） | added |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/event.py:1752 | _ProtoMessageToDict | narrow | betterproto Message.to_dict 存根返回裸 dict（类型参数缺失）；经最小协议在调用点单点收窄，其 JSON 序列化契约恒返回字典（B4） | added |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/event.py:1755 | Casing | narrow | betterproto Casing 枚举的成员值恰为函数（SNAKE = snakecase），pyright 将成员类型推断为值类型；运行时恒为 Casing 枚举成员，T045 复核后由 cast(Any) 收紧为精确类型（单点） | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:68 | reportMissingSuperCall | design | 自定义异常不调 Exception.__init__ 以保持 args 与 str(e) 的既有可观测行为（补调属行为变更） | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:82 | reportUnsafeMultipleInheritance | design | 同上：适配器异常层次既有设计（锚定 :58） | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/bot.py:68 | reportImplicitAbstractClass | design | 沿用 nonebot 适配器形态：Bot 不显式声明抽象基类，补 ABC 改变 MRO 属破坏性变更 | added |

| suppress | bilibili_api/utils/geetest.py:133 | reportUninitializedInstanceVariable | design | 动态属性填充（__dict__.update / 外部构造），有意设计 | added |

| suppress | bilibili_api/utils/parse_link.py:79 | reportPrivateLocalImportUsage | design | 惰性导入架构：parse_link 被包 __init__ 急切导入，运行时经 ..user 转导入为既有加载时序设计（TYPE_CHECKING 块已真修为定义模块） | added |

| suppress | bilibili_api/utils/parse_link.py:80 | reportPrivateLocalImportUsage | design | 同上：惰性导入架构约束 | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/adapter.py:479 | reportPrivateUsage | third-party | nonebot Bot 的私有派发方法（第三方边界），适配器必须经其完成事件处理 | added |

| suppress | bilibili_api/_video_download.py:221 | reportPrivateUsage | design | VideoQuality / AudioQuality 的带下划线前缀公开枚举成员（上游命名存量，改名即破坏） | added |

| suppress | bilibili_api/_video_download.py:222 | reportPrivateUsage | design | VideoQuality / AudioQuality 的带下划线前缀公开枚举成员（上游命名存量，改名即破坏） | added |

| suppress | bilibili_api/_video_download.py:223 | reportPrivateUsage | design | VideoQuality / AudioQuality 的带下划线前缀公开枚举成员（上游命名存量，改名即破坏） | added |

| suppress | bilibili_api/_video_download.py:224 | reportPrivateUsage | design | VideoQuality / AudioQuality 的带下划线前缀公开枚举成员（上游命名存量，改名即破坏） | added |

| suppress | bilibili_api/utils/_anti_spider.py:431 | reportUnusedFunction | third-party | `_enc_dm` 在 utils/_api.py:257 实际使用（dm 风控字段补全链路）；检查器未把跨模块使用点计入，属分析盲区（dispositions.md B5 行 / research.md R10），不删除函数 | added |

| suppress | bilibili_api/utils/_anti_spider.py:453 | reportUnusedFunction | third-party | `_enc_sign` 在 utils/_api.py:280,282 实际使用（APP sign 签名链路）；同上分析盲区（dispositions.md B5 行 / research.md R10），不删除函数 | added |

| suppress | bilibili_api/_video_download.py:396 | reportPrivateUsage | design | VideoQuality / AudioQuality 的带下划线前缀公开枚举成员（上游命名存量，改名即破坏） | added |

| suppress | bilibili_api/_video_download.py:397 | reportPrivateUsage | design | VideoQuality / AudioQuality 的带下划线前缀公开枚举成员（上游命名存量，改名即破坏） | added |

| suppress | bilibili_api/_video_download.py:398 | reportPrivateUsage | design | VideoQuality / AudioQuality 的带下划线前缀公开枚举成员（上游命名存量，改名即破坏） | added |

| suppress | bilibili_api/_video_download.py:399 | reportPrivateUsage | design | VideoQuality / AudioQuality 的带下划线前缀公开枚举成员（上游命名存量，改名即破坏） | added |

| suppress | bilibili_api/utils/_api.py:176 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |

| suppress | bilibili_api/utils/_api.py:177 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |

| suppress | bilibili_api/_live_danmaku.py:618 | reportUnusedParameter | design | 事件回调签名由弹幕连接的事件分发协议决定，占位参数必须保留 | added |
| suppress | bilibili_api/_live_danmaku.py:645 | reportUnusedParameter | design | 同上：事件分发协议占位参数 | added |
| suppress | bilibili_api/tools/ivitools/download.py:21 | reportUnusedParameter | design | 下载事件回调签名由下载器事件分发协议决定，占位参数必须保留 | added |
| suppress | bilibili_api/tools/ivitools/download.py:25 | reportUnusedParameter | design | 同上：下载事件分发协议占位参数 | added |
| suppress | bilibili_api/tools/ivitools/download.py:29 | reportUnusedParameter | design | 同上：下载事件分发协议占位参数 | added |
| suppress | bilibili_api/tools/ivitools/download.py:33 | reportUnusedParameter | design | 同上：下载事件分发协议占位参数 | added |
| suppress | bilibili_api/tools/ivitools/download.py:37 | reportUnusedParameter | design | 同上：下载事件分发协议占位参数 | added |
| suppress | bilibili_api/tools/ivitools/download.py:41 | reportUnusedParameter | design | 同上：下载事件分发协议占位参数 | added |
| suppress | bilibili_api/tools/ivitools/download.py:45 | reportUnusedParameter | design | 同上：下载事件分发协议占位参数 | added |
| suppress | bilibili_api/tools/ivitools/player.py:399 | reportUnusedParameter | design | Qt timerEvent 覆写签名由 Qt 事件协议决定（*args / **kwargs 为协议占位，同注释行覆盖两条诊断） | added |
| suppress | bilibili_api/tools/ivitools/player.py:633 | reportUnusedParameter | design | Qt Designer 生成的 retranslateUi 形参为生成器约定形态 | added |
| suppress | bilibili_api/utils/geetest.py:255 | reportUnusedParameter | design | content_type 为本机验证服务器回调协议（ServerThread 要求 Callable[[str, str], str]）的固定形参，删除需更改回调协议 | added |
| suppress | bilibili_api/utils/_api.py:505 | reportUnusedParameter | design | 历史公开签名保留（移除即破坏兼容）；当前实现无简述展示形态，如需展示由调用方自行处理 | added |
| suppress | bilibili_api/utils/parse_link.py:736 | reportUnusedParameter | design | 公开解析器的历史占位（无调用方；nianshizhiwang 链接已由 parse_bnj 识别），保留导出兼容 | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/bot.py:340 | reportMissingSuperCall | design | 开放平台形态未支持：__init__ 总是抛出 ArgsException，基类初始化为不可达路径 | added |

| suppress | bilibili_api/article.py:134 | reportUnnecessaryComparison | design | 防御性判定：属性不变量为非 None（构造期 None 已归一为匿名凭据），保留以容忍运行期属性被注入 None 的极端形态 | added |
| suppress | bilibili_api/interactive_video.py:704 | reportUnnecessaryComparison | design | 防御性判定：属性不变量为非 None（构造期 None 已归一为匿名凭据），保留以容忍运行期属性被注入 None 的极端形态 | added |
| suppress | bilibili_api/bangumi.py:1153 | reportUnnecessaryComparison | design | 防御性判定：属性不变量为非 None（构造期 None 已归一为匿名凭据），保留以容忍运行期属性被注入 None 的极端形态 | added |
| suppress | bilibili_api/bangumi.py:1175 | reportUnnecessaryComparison | design | 防御性判定：属性不变量为非 None（构造期 None 已归一为匿名凭据），保留以容忍运行期属性被注入 None 的极端形态 | added |
| suppress | bilibili_api/bangumi.py:1201 | reportUnnecessaryComparison | design | 防御性判定：属性不变量为非 None（构造期 None 已归一为匿名凭据），保留以容忍运行期属性被注入 None 的极端形态 | added |
| suppress | bilibili_api/bangumi.py:1240 | reportUnnecessaryComparison | design | 防御性判定：属性不变量为非 None（构造期 None 已归一为匿名凭据），保留以容忍运行期属性被注入 None 的极端形态 | added |
| suppress | bilibili_api/bangumi.py:1270 | reportUnnecessaryComparison | design | 防御性判定：属性不变量为非 None（构造期 None 已归一为匿名凭据），保留以容忍运行期属性被注入 None 的极端形态 | added |
| suppress | bilibili_api/bangumi.py:1283 | reportUnnecessaryComparison | design | 防御性判定：属性不变量为非 None（构造期 None 已归一为匿名凭据），保留以容忍运行期属性被注入 None 的极端形态 | added |

| suppress | bilibili_api/audio_uploader.py:478 | reportUnnecessaryComparison | design | SongMeta 为结构化字典（TypedDict 语义），运行时允许未合规构造，校验必须保留 | added |
| suppress | bilibili_api/audio_uploader.py:479 | reportUnnecessaryComparison | design | 同上：SongMeta 结构化字典的运行时防呆校验 | added |
| suppress | bilibili_api/audio_uploader.py:482 | reportUnnecessaryComparison | design | 同上：SongMeta 结构化字典的运行时防呆校验 | added |
| suppress | bilibili_api/audio_uploader.py:483 | reportUnnecessaryComparison | design | 同上：SongMeta 结构化字典的运行时防呆校验 | added |
| suppress | bilibili_api/audio_uploader.py:505 | reportUnnecessaryComparison | design | 同上：SongMeta 结构化字典的运行时防呆校验 | added |
| suppress | bilibili_api/audio_uploader.py:507 | reportUnnecessaryComparison | design | 同上：SongMeta 结构化字典的运行时防呆校验 | added |
| suppress | bilibili_api/channel_series.py:79 | reportUnnecessaryComparison | design | 运行时可选值的防呆校验（声明为非可选的既有形态），保留 | added |
| suppress | bilibili_api/utils/geetest.py:102 | reportUnnecessaryComparison | design | callback 为延迟赋值的回调钩子，运行时允许未就绪形态（声明为非可选的既有形态），保留 | added |
| suppress | bilibili_api/utils/geetest.py:203 | reportUnnecessaryComparison | design | key 运行时可能未就绪，is not None 为对外可验证的状态检查（声明为非可选），保留 | added |
| suppress | bilibili_api/utils/parse_link.py:315 | reportUnnecessaryComparison | design | 解析产物元组元素的可空防御（各解析器返回形态不一），保留 | added |
| suppress | bilibili_api/utils/parse_link.py:603 | reportUnnecessaryComparison | design | API 可能返回 null data 的防御检查（result_dict 声明非可选），保留 | added |
| suppress | bilibili_api/video_uploader.py:452 | reportUnnecessaryComparison | design | 入参防呆：None 明确拒绝并给出 ValueError（None 非合法入参，注解不放宽） | added |
| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/accounts.py:354 | reportUnnecessaryComparison | design | 锁内复查：等待锁期间其他协程可能已将账号标记 DEAD，枚举字面量收窄跨 await / 锁边界不成立 | added |
| suppress | bilibili_api/ass.py:587 | reportUnnecessaryIsInstance | design | 联合类型经前分支收窄后看似恒真；else 路径保留对超出注解联合的运行时输入的 ArgsException 显式拒绝，检查不可删 | added |
| suppress | bilibili_api/ass.py:667 | reportUnnecessaryIsInstance | design | 同上：保留对注解外输入的显式拒绝路径 | added |
| suppress | bilibili_api/login_v2.py:196 | reportUnnecessaryIsInstance | design | str / int 联合收窄后看似恒真；末尾 return False 保留对注解外输入的拒绝路径 | added |
| suppress | bilibili_api/search.py:235 | reportUnnecessaryIsInstance | design | 联合收窄后看似恒真；else 路径保留对运行时 str 形态的透传，检查不可删 | added |
| suppress | bilibili_api/audio_uploader.py:480 | reportUnnecessaryIsInstance | design | SongMeta 为结构化字典（TypedDict 语义），运行时允许未合规构造，校验必须保留 | added |
| suppress | bilibili_api/utils/_api.py:262 | reportUnnecessaryIsInstance | design | data 声明为 dict 但运行时允许多形态请求体（str / bytes / list），isinstance 为实际生效的运行时防御 | added |
| suppress | bilibili_api/video_uploader.py:445 | reportUnnecessaryIsInstance | design | 上传参数运行时防呆：按声明外形态调用时跳过赋值并交给后续校验，isinstance 路由必须保留 | added |
| suppress | bilibili_api/video_uploader.py:447 | reportUnnecessaryIsInstance | design | 同上：上传参数运行时防呆校验 | added |
| suppress | bilibili_api/video_uploader.py:459 | reportUnnecessaryIsInstance | design | 同上：上传参数运行时防呆校验 | added |
| suppress | bilibili_api/video_uploader.py:466 | reportUnnecessaryIsInstance | design | 同上：上传参数运行时防呆校验 | added |
| suppress | bilibili_api/video_uploader.py:472 | reportUnnecessaryIsInstance | design | 同上：上传参数运行时防呆校验 | added |
| suppress | bilibili_api/video_uploader.py:475 | reportUnnecessaryIsInstance | design | 同上：上传参数运行时防呆校验 | added |
| suppress | bilibili_api/video_uploader.py:480 | reportUnnecessaryIsInstance | design | 同上：上传参数运行时防呆校验（注解外形态回退默认值） | added |
| suppress | bilibili_api/video_uploader.py:483 | reportUnnecessaryIsInstance | design | 同上：上传参数运行时防呆校验 | added |
| suppress | bilibili_api/video_uploader.py:644 | reportUnnecessaryIsInstance | design | 运行时防御：_check_topic_to_mission 返回形态以实际为准（int / bool），isinstance 路由必须保留 | added |
| suppress | bilibili_api/watchroom.py:93 | reportUnnecessaryIsInstance | design | 联合收窄后看似恒真；末尾 raise TypeError 保留对注解外输入的显式拒绝，检查不可删 | added |
| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:660 | reportUnnecessaryIsInstance | design | aiohttp 运行时可回传 bytes 帧（存根注解未覆盖），bytes 分支为实际生效路径 | added |
| suppress | bilibili_api/ass.py:591 | reportUnreachable | design | 联合穷尽后按注解不可达；保留对超出注解联合的运行时输入的显式拒绝 / 回退路径 | added |
| suppress | bilibili_api/ass.py:671 | reportUnreachable | design | 同上：保留对注解外输入的显式拒绝 | added |
| suppress | bilibili_api/login_v2.py:199 | reportUnreachable | design | str / int 联合穷尽后按注解不可达；保留对注解外输入的拒绝返回 | added |
| suppress | bilibili_api/note.py:94 | reportUnreachable | design | NoteType 两成员分支穷尽后按注解不可达；保留对运行时非法取值的显式拒绝 | added |
| suppress | bilibili_api/search.py:238 | reportUnreachable | design | 联合穷尽后按注解不可达；保留对运行时 str 形态的透传回退 | added |
| suppress | bilibili_api/video_uploader.py:453 | reportUnreachable | design | tags 声明为非可选后按注解不可达；保留对运行时 None 形态的显式拒绝 | added |
| suppress | bilibili_api/watchroom.py:95 | reportUnreachable | design | 联合穷尽后按注解不可达；保留对注解外输入的显式拒绝 | added |

| suppress | bilibili_api/_live_danmaku.py:584 | reportArgumentType | design | 接口载荷多形态直传的既有运行形态 | converted |
| suppress | bilibili_api/_live_danmaku.py:621 | reportArgumentType | design | 接口载荷多形态直传的既有运行形态 | converted |
| suppress | bilibili_api/_video_monitor.py:189 | reportArgumentType | design | 接口载荷多形态直传的既有运行形态 | converted |
| suppress | bilibili_api/article.py:362 | reportOptionalSubscript | design | 既有运行形态（B7 收编） | converted |
| suppress | bilibili_api/article.py:371 | reportOptionalSubscript | design | 既有运行形态（B7 收编） | converted |
| suppress | bilibili_api/article.py:463 | reportOptionalMemberAccess | third-party | bs4 find 可返回 None，沿既有运行形态 | converted |
| suppress | bilibili_api/article.py:469 | reportAttributeAccessIssue | third-party | bs4 无类型信息边界（find / attrs 取值）的既有运行形态 | converted |
| suppress | bilibili_api/article.py:475 | reportOptionalMemberAccess | third-party | bs4 find 可返回 None，沿既有运行形态 | converted |
| suppress | bilibili_api/article.py:481 | reportAttributeAccessIssue | third-party | bs4 无类型信息边界（find / attrs 取值）的既有运行形态 | converted |
| suppress | bilibili_api/article.py:488 | reportAssignmentType | third-party | 解析产物形态宽于节点属性声明的既有形态 | converted |
| suppress | bilibili_api/article.py:543 | reportAttributeAccessIssue | third-party | bs4 无类型信息边界（find / attrs 取值）的既有运行形态 | converted |
| suppress | bilibili_api/article.py:551 | reportArgumentType | third-party | 解析产物直传的既有形态 | converted |
| suppress | bilibili_api/article.py:556 | reportAttributeAccessIssue | third-party | bs4 无类型信息边界（find / attrs 取值）的既有运行形态 | converted |
| suppress | bilibili_api/article.py:673 | reportInconsistentOverload, reportNoOverloadImplementation | design | 重载联合收窄的既有运行形态 | converted |
| suppress | bilibili_api/channel_series.py:140 | reportReturnType | design | 联合返回的既有运行形态 | converted |
| suppress | bilibili_api/live.py:232 | reportReturnType | design | 联合返回的既有运行形态 | converted |
| suppress | bilibili_api/login_v2.py:253 | reportArgumentType | design | 接口载荷多形态直传的既有运行形态 | converted |
| suppress | bilibili_api/login_v2.py:259 | reportArgumentType | design | 接口载荷多形态直传的既有运行形态 | converted |
| suppress | bilibili_api/session.py:294 | reportUninitializedInstanceVariable | design | 既有运行形态（B7 收编） | converted |
| suppress | bilibili_api/tools/ivitools/player.py:233 | reportAttributeAccessIssue | third-party | Qt Designer 生成部件的动态属性形态 | converted |
| suppress | bilibili_api/utils/cache_pool.py:204 | reportAttributeAccessIssue | design | 动态属性的既有运行形态 | converted |
| suppress | bilibili_api/utils/credential_store.py:25 | reportReturnType | design | 联合返回的既有运行形态 | converted |
| suppress | bilibili_api/utils/geetest.py:55 | reportUninitializedInstanceVariable | design | 动态类属性注入（ServerThread 启动时赋值），有意设计 | added |
| suppress | bilibili_api/utils/geetest.py:80 | reportUninitializedInstanceVariable | design | 动态类属性注入（ServerThread 启动时赋值），有意设计 | added |
| suppress | bilibili_api/utils/geetest.py:81 | reportUninitializedInstanceVariable | design | 动态类属性注入（ServerThread 启动时赋值），有意设计 | added |
| suppress | bilibili_api/utils/parse_link.py:228 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:244 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:251 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:254 | reportAttributeAccessIssue | design | 动态属性的既有运行形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:255 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:258 | reportAttributeAccessIssue | design | 动态属性的既有运行形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:259 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:262 | reportAttributeAccessIssue | design | 动态属性的既有运行形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:263 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:266 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:318 | reportAttributeAccessIssue | design | 动态属性的既有运行形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:319 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:342 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:374 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:377 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:616 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:622 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:625 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:626 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:632 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:633 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:732 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| cast | bilibili_api/article.py:308 | Tag | narrow | NavigableString 已由上方分支 continue 排除，余下必为 Tag（bs4 PageElement 基类不携带 Tag 成员类型），单点收窄（B7） | added |
| cast | bilibili_api/article.py:362 | str | narrow | typeshed re.Match.__getitem__ 返回 str \| Any 的不精确；前缀分支已判存在 search 必命中，单点收窄（B7） | added |
| cast | bilibili_api/article.py:371 | str | narrow | 同上：typeshed __getitem__ 单点收窄（B7） | added |
| cast | bilibili_api/ass.py:85 | dict[str, Any] | narrow | 字幕数据接口 raw=True 响应恒为 JSON 对象，client 层诚实返回联合，唯一收窄点（B7） | added |

| suppress | bilibili_api/utils/_api.py:19 | reportPrivateUsage | design | 宪章「反爬集中管理」：_api 与 _anti_spider 同属反爬层，私有签名函数跨这两模块使用为设计边界（R10 查证：两函数在 _api.py 实际使用，非工具误报） | added |
| suppress | bilibili_api/utils/_api.py:20 | reportPrivateUsage | design | 同上：反爬层内部私有符号使用为设计边界 | added |
| suppress | bilibili_api/session.py:563 | reportArgumentType | design | content 多形态消息处理的既有形态（maxSeqno.get 的 int \| None 容错形态） | converted |
| suppress | bilibili_api/session.py:616 | reportReturnType | design | content 多形态消息处理的既有形态（reply 联合返回） | converted |
| suppress | bilibili_api/video_uploader.py:966 | reportReturnType | design | 上传链联合返回的既有形态（start 联合返回） | converted |
| suppress | bilibili_api/video_uploader.py:1464 | reportReturnType | design | 上传链联合返回的既有形态（start 联合返回） | converted |
| suppress | bilibili_api/article.py:678 | reportInconsistentOverload, reportNoOverloadImplementation | design | Any 载荷直传的既有运行形态（json 重载声明；reportExplicitAny 为保留 hint 规则，无需抑制） | converted |

## 更正行（2026-12-06，T078）

收敛核验（Phase 9）发现 14 行账目位置正确但属性错挂（账本 `rules` ≠ 源码该行
实际注记），其中 L13 / L605 所载规则在对应文件中已不存在（过期行，原文视为
删除并在本节留档）。上文表格行已按源码实况就地更正规则 / 依据 / 类别 /
origin，历史原文留档于本节；另 9 行"同上"依据链因锚点行更正而重新锚定（定
性不变）。就地更正的两处过期行原文如下：

- L13 原文：`| suppress | bilibili_api/bangumi.py:1070 | reportAttributeAccessIssue | design | Episode.set_aid 与父类属性赋值形态不一致：私有双实现经属性别名暴露，签名无法无损对齐 | legacy |`（bangumi.py 已无 `reportAttributeAccessIssue` 注记；实际注记为 B3 声明补全的 `reportUninitializedInstanceVariable`）
- L605 原文：`| suppress | bilibili_api/utils/geetest.py:133 | reportMissingSuperCall | design | 经 self.base.__init__ 别名完成基类初始化（既有形态），基类逻辑已执行 | added |`（geetest.py 已无 `reportMissingSuperCall` 注记，T050 已真修补调；实际注记为 B3 声明补全的 `reportUninitializedInstanceVariable`）

其余 12 行为属性错挂（位置与注记均实际存在）：

| 原行 | location | 原规则（错挂） | 更正后 | 说明 |
|---|---|---|---|---|
| L38 | bilibili_api/login_v2.py:21 | reportArgumentType | reportMissingTypeStubs | 与 L338 整行对调（两行规则与依据互换、位置未变） |
| L338 | bilibili_api/login_v2.py:493 | reportMissingTypeStubs | reportArgumentType | 与 L38 对调的另一半：PIL Image.save 存根严格（design / legacy） |
| L41 | bilibili_api/_live_danmaku.py:612 | reportAttributeAccessIssue | reportUninitializedInstanceVariable | B3 声明补全的动态属性填充忽略（added）；dedeuserid 依据移至 L44 / L47 |
| L47 | bilibili_api/_live_danmaku.py:814 | reportArgumentType | reportAttributeAccessIssue | dedeuserid 匿名哨兵 0（获取用户信息失败回退）；原"ws_send 的 data 形参存根为 bytes"与源码不符（ws_send 首参存根为 int 连接编号） |
| L53 | bilibili_api/tools/ivitools/player.py:294 | reportAttributeAccessIssue | reportUninitializedInstanceVariable | 与 L512 对调（两行规则与依据互换、位置未变） |
| L512 | bilibili_api/tools/ivitools/player.py:595 | reportUninitializedInstanceVariable | reportAttributeAccessIssue | 与 L53 对调的另一半：类外写入名称重整私有值槽（legacy） |
| L344 | bilibili_api/_live_danmaku.py:913 → 915 | reportUninitializedInstanceVariable | reportArgumentType | ws_send 文本消息路径；"延迟初始化"为错挂内容，origin added → legacy |
| L365 | bilibili_api/bangumi.py:1766 | reportUninitializedInstanceVariable | reportIncompatibleMethodOverride | get_ai_conclusion 覆写形态差异（B2 签名补全后显形）；"延迟初始化"为错挂内容 |
| L565 | exception.py:41 | reportUnsafeMultipleInheritance | reportMissingSuperCall | 41 行为不调 Exception.__init__ 的 `__init__`；多继承链锚点移至 L567（:58） |
| L601 | exception.py:82 | reportMissingSuperCall | reportUnsafeMultipleInheritance | 82 行为 NetworkError 多继承声明；"不调基类 __init__"依据属 41 行 |
| L603 | bot.py:68 | reportMissingSuperCall | reportImplicitAbstractClass | 68 行为 `Bot` 类声明（未实现抽象方法）；"开放平台 __init__ 总是抛出"依据属 340 行（L652） |
| L652 | bot.py:340 | reportImplicitAbstractClass | reportMissingSuperCall | 340 行为 `OpenBot.__init__`（总是抛出）；"补 ABC 改变 MRO"依据属 68 行（L603） |

重新锚定的依据链（定性不变，仅 basis 指向修正）：L20（1398 `get_bvid`，承接
bangumi 覆写链新锚，原链锚 L13 过期且方法名整体错位一位）、L23（1412
`get_aid`）、L26（1605 `get_danmakus`）、L29（1628
`get_history_danmaku_index`）、L32（1642 `send_danmaku`）、L35（1656
`recall_danmaku`）、L44（794 dedeuserid 匿名哨兵锚）、L50（894 ws_send 依据
锚，随源码注释行插入由 893 下移 1 行）、L567（58 适配器多继承链锚）。

另：`_live_danmaku.py:894`（原 893）与 `:915`（原 913）两处 `reportArgumentType`
注记的就地理由已补入源码注释（原相邻注释仅解释 `__ws` 初始化时序，与被抑制
规则无关），注记行随之各下移，账本 location 同步为 894 / 915。

更正后复跑核对（tokenize 识别注记与 `cast(` 调用、逐位置比对规则名）：
suppress 232 处 / cast 109 处与源码一一对应，规则名不一致 0 处，位置差集 0。

## 更正行（2026-12-06，T084 / T085）

收敛核验（Phase 10）在 T078 口径之外逐行比对「源码 cast 目标表达式 + 就地
注释」，发现 cast 段 8 行位置正确但目标类型 / 依据错挂（此前核对只看位置
集合、条数与 suppress 规则名，未覆盖目标与依据）。下文先留档更正前原文
（历史行不改写），再列逐行更正、附带更正与扩展口径复跑结果。

### 错挂原文留档（8 行）

| location | 原目标类型 | 原 basis | 原 origin |
|---|---|---|---|
| bilibili_api/game.py:213 | bytes | byte=True 契约收窄（同上） | legacy |
| bilibili_api/game.py:229 | object | 不重叠联合（request() 诚实联合类型）的 object 中转收窄，contracts/annotation-conventions.md 第 3 节写法（B1 随 reportInvalidCast 清零加入） | added |
| bilibili_api/login_v2.py:497 | dict | poll 的 data 字段恒为 JSON 对象（含 code / refresh_token 等），此处统一收窄为 dict | legacy |
| bilibili_api/login_v2.py:532 | dict | TV 轮询响应体恒为 JSON 对象（含 code 与 data.cookie_info），此处统一收窄为 dict | legacy |
| bilibili_api/login_v2.py:557 | Callable[[str], str] | qrcode_terminal 无类型信息（research.md R5），qr_terminal_str(s) 运行时契约即 str → str；getattr 单点收窄（B4） | added |
| bilibili_api/session.py:540 | dict[Any, Event] | 撤回事件的 content 携带被撤回消息 msg_key（int / str 不定），与 str 键字典的既有宽松查找形态保持一致，此处仅作类型层收放（运行时不变） | added |
| bilibili_api/session.py:583 | Callable[..., Any] | apscheduler 无类型信息（research.md R5），scheduled_job 运行时契约即 trigger 位置参数 + kwargs → 类装饰器；getattr 单点收窄（B4） | added |
| bilibili_api/_video_download.py:451 | list[VideoQuality] | detect_all 推断返回不含 None 的窄列表；list 不变，显式对齐本方法声明的宽类型 | legacy |

### 更正结果（8 行）

| location | 更正后目标类型 | 更正后 basis（摘要） | origin |
|---|---|---|---|
| bilibili_api/game.py:213 | object | 不重叠联合的 object 中转收窄（取自原 :229 行） | added |
| bilibili_api/game.py:229 | bytes | byte=True 契约收窄（同上）（取自原 :213 行） | legacy |
| bilibili_api/login_v2.py:497 | Callable[[str], str] | qrcode 单点收窄（取自原 :557 行） | added |
| bilibili_api/login_v2.py:532 | dict | WEB poll 的 data 收窄（取自原 :497 行） | legacy |
| bilibili_api/login_v2.py:557 | dict | TV 轮询响应体收窄（取自原 :532 行） | legacy |
| bilibili_api/session.py:540 | Callable[..., Any] | apscheduler 单点收窄（取自原 :583 行） | added |
| bilibili_api/session.py:583 | dict[Any, Event] | 撤回事件收窄（取自原 :540 行） | added |
| bilibili_api/_video_download.py:451 | list[VideoStreamDownloadURL \| AudioStreamDownloadURL \| FLVStreamDownloadURL \| MP4StreamDownloadURL \| None] | 依据行文不变 | legacy |

- game 两行为目标与依据整体互换；origin 随收窄点归属同步：`cast(object, …)`
  中转由 B1 引入（added），`cast(bytes, …)` 为存量（legacy）。
- login_v2 三行为目标 / 依据轮转：qrcode 收窄（B4 引入）归 :497；WEB poll
  的 data 收窄归 :532（取自原 :497 依据）；TV 轮询响应体收窄归 :557（取自
  原 :532 依据）。后两者为 B2 之前即存在的 cast（B2 仅补容器类型参数），
  origin legacy。
- session 两行为目标与依据互换：apscheduler 收窄（B4 引入）归 :540，撤回
  事件收窄（B3 引入）归 :583；两者 origin 均 added，仅目标 / 依据对调。
- `_video_download.py:451` 目标由错误的 `list[VideoQuality]` 改为源码实际的
  宽联合列表；依据行文不变。

### 扩展口径下的附带更正（4 行）

依据比对发现下列行的收窄机制写作 `getattr 单点收窄`，而源码为直接成员
访问、就地注释写"约定第 6 节第三方单点收窄"，逐行改为 `第三方单点收窄`：
`bilibili_api/session.py:640`、`bilibili_api/utils/credential_store_sqlite.py:422`、
`bilibili_api/utils/picture.py:245`、`bilibili_api/utils/user_render_data.py:35`。
（`login_v2.py:557` 与 `session.py:583` 的同项措辞已随上节轮转 / 互换一并
更正，不重复计行。）
`utils/_third_party_wrappers.py:15` / `:16` 保留 `getattr` 措辞：其就地注释
原文即"经 getattr 在模块级收窄一次"，账本与注释一致；该注释与代码的直接
成员访问形态不符属源码注释既有瑕疵，不在本任务（不得改动源码）范围。

### T085：`ass.py` 首个 cast 的就地依据补全

`bilibili_api/ass.py` 原 :84 的 `cast("dict[str, Any]", await Api(...).request(raw=True))`
为 B7 新增收窄点，源码无就地依据注释，且下一行尾随"同上：Any 载荷直传的
既有运行形态"在全文件无锚点。已在 cast 上方补一行就地依据（"字幕数据接口
raw=True 响应恒为 JSON 对象，client 层诚实返回联合，唯一收窄点"），并删除
该悬空"同上"尾注；账本 basis 与之一致（B7 批次标签保留）。注释行插入使
cast 及后续行下移 1 行，账本 location 同步：`ass.py:84` → `:85`、`:166` →
`:167`、`:586` → `:587`、`:590` → `:591`、`:666` → `:667`、`:670` → `:671`。
复核补充：同一尾注短语在 `bilibili_api/utils/parse_link.py:341` 另有一处
（挂于 `parse_link()` 调用、非 cast 收窄点），不属本任务范围，未改动。

### 扩展口径复跑结果（2026-12-06）

- suppress：源码 232 处 = 账本 232 行，位置集合差集 0，条数差集 0，规则名
  不一致 0。
- cast：源码 109 处 = 账本 109 行，位置集合差集 0，条数差集 0。
- cast 目标类型：不一致 0（完整表达式精确匹配，或账本为源码根类型的缩写、
  含联合后缀缩写，如 `dict` / `dict | None`）。
- cast 依据：就地锚点覆盖率 109 / 109；自动比对通过 103 处，未达相似度
  阈值的 6 对经逐条人工裁决为同一收窄点（措辞差异，非错挂）：
  - `bilibili_api/article.py:362`：账本与注释同述 typeshed `__getitem__` 的
    单点收窄，仅语序与 `re.Match.` 前缀不同；
  - `bilibili_api/article.py:371`：依据"同上"锚定 :362 的同一就地注释
    （同文件有效锚点）；
  - `bilibili_api/game.py:213`：账本为约定第 3 节的 object 中转写法，就地
    注释为"先转 object 以通过不重叠校验"，同指该中转收窄；
  - `bilibili_api/login_v2.py:54`：账本显式指向所在函数 docstring，依据
    正文即 docstring 中的中心收窄说明；
  - `bilibili_api/utils/_api.py:473`：账本为中心收窄注释的摘要，同指
    `result_dict()` 的中心收窄点；
  - `bilibili_api/utils/_third_party_wrappers.py:16`：decompress / compress
    两个相邻收窄点共用上方同一注释块，账本按单个 cast 分别摘录。
- 结论：**依据错挂 0 处**（8 行错挂已按源码实况更正并留档，其余差异为同指
  不同措辞的人工裁决项）。

