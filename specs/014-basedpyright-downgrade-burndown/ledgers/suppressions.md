# 抑制与收窄账本（suppressions）

与源码中的规则级忽略注记、带依据的 `cast` 收窄点一一对应（规格 FR-005 / FR-006 /
SC-004）。格式与更新规则见 contracts/ledgers.md。存量一律 `origin = legacy`。

核对口径（B0 建立）：源码中 `# pyright: ignore` 出现 16 处、`cast(` 调用 91 处
（检索命中 92 处，剔除 `GoldRankBroadcast(` 的非调用命中 1 处）。

## 规则级忽略注记（kind = suppress）

| kind | location | rules / 目标类型 | category | basis | origin |
|---|---|---|---|---|---|
| suppress | bilibili_api/bangumi.py:1070 | reportAttributeAccessIssue | design | Episode.set_aid 与父类属性赋值形态不一致：私有双实现经属性别名暴露，签名无法无损对齐 | legacy |


| suppress | bilibili_api/bangumi.py:1376 | reportAttributeAccessIssue | design | Episode.set_bvid 同上（属性别名暴露私有双实现） | legacy |


| suppress | bilibili_api/bangumi.py:1375 | reportIncompatibleMethodOverride | design | Episode 与 Video 的同步 / 异步签名无法无损对齐（父类同步、子类异步为历史设计） | legacy |


| suppress | bilibili_api/bangumi.py:1398 | reportIncompatibleMethodOverride | design | 同上：get_aid 父类同步、子类异步 | legacy |


| suppress | bilibili_api/bangumi.py:1412 | reportIncompatibleMethodOverride | design | 同上：get_danmakus 参数与返回形态差异 | legacy |


| suppress | bilibili_api/bangumi.py:1605 | reportIncompatibleMethodOverride | design | 同上：get_history_danmaku_index 返回形态差异 | legacy |


| suppress | bilibili_api/bangumi.py:1628 | reportIncompatibleMethodOverride | design | 同上：send_danmaku 返回形态差异 | legacy |


| suppress | bilibili_api/bangumi.py:1642 | reportIncompatibleMethodOverride | design | 同上：recall_danmaku 返回形态差异 | legacy |


| suppress | bilibili_api/bangumi.py:1656 | reportIncompatibleMethodOverride | design | 同上：get_ai_conclusion 参数形态差异 | legacy |


| suppress | bilibili_api/login_v2.py:21 | reportArgumentType | design | PIL Image.save 对路径类型存根比运行时更严格（路径含中文时的既有运行形态） | legacy |


| suppress | bilibili_api/_live_danmaku.py:612 | reportAttributeAccessIssue | design | Credential.dedeuserid 为可选属性，断线清理时对未登录凭据置 0 属既有容错形态 | legacy |


| suppress | bilibili_api/_live_danmaku.py:794 | reportAttributeAccessIssue | design | 同上（重连路径的 dedeuserid 置 0） | legacy |


| suppress | bilibili_api/_live_danmaku.py:814 | reportArgumentType | design | ws_send 的 data 形参存根为 bytes，心跳常量与文本消息的既有传参形态一致 | legacy |


| suppress | bilibili_api/_live_danmaku.py:893 | reportArgumentType | design | 同上（弹幕发送路径） | legacy |


| suppress | bilibili_api/tools/ivitools/player.py:294 | reportAttributeAccessIssue | design | 类外写入 InteractiveVariable 名称重整私有值槽，工具存根不可见（mimosa-ignore） | legacy |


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


| cast | bilibili_api/game.py:213 | bytes | narrow | byte=True 契约收窄（同上） | legacy |


| cast | bilibili_api/garb.py:139 | int | narrow | get_info() 保证 __lottery_id 已赋值；await 之后属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/interactive_video.py:341 | int | narrow | 复核结论（T045）：受限求值可返回 bool / int / float，互动变量赋值场景按 InteractiveVariable(var_value: int) 既有契约收窄为 int（float 载荷为上游脚本自由度，运行时透传不变） | legacy |


| cast | bilibili_api/interactive_video.py:404 | dict | narrow | get_edge_info 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


| cast | bilibili_api/interactive_video.py:589 | dict | narrow | get_edge_info 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


| cast | bilibili_api/interactive_video.py:756 | dict | narrow | get_edge_info 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


| cast | bilibili_api/interactive_video.py:1177 | node_info | narrow | 既有实现假定比较对象必为 node_info；保持该行为，仅收窄类型 | legacy |


| cast | bilibili_api/live.py:223 | int | narrow | 属性收窄失效，此处为唯一收窄点 | legacy |


| cast | bilibili_api/login_v2.py:54 | dict | narrow | 统一的形状收窄点（spec 005 FR-004 的中心收窄，替代散落 cast；见所在函数 docstring） | legacy |


| cast | bilibili_api/login_v2.py:452 | Credential | narrow | raise_for_statement 向类型层传导，此处为唯一收窄点 | legacy |


| cast | bilibili_api/login_v2.py:497 | dict | narrow | poll 的 data 字段恒为 JSON 对象（含 code / refresh_token 等），此处统一收窄为 dict | legacy |


| cast | bilibili_api/login_v2.py:532 | dict | narrow | TV 轮询响应体恒为 JSON 对象（含 code 与 data.cookie_info），此处统一收窄为 dict | legacy |


| cast | bilibili_api/search.py:274 | dict | narrow | raw=True 契约收窄：该模式返回完整 JSON 对象而非提取 data 字段（唯一收窄点） | legacy |


| cast | bilibili_api/session.py:408 | Picture | narrow | raise_for_statement 校验后 content 必为 Picture，该事实无法向类型层传导，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/geetest.py:192 | GeetestType | narrow | test_generated() 为真即 test_type 已赋值，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/geetest.py:319 | str | narrow | 服务启动后 url 必已赋值；thread 属性收窄经布尔判定成立，此处为唯一收窄点 | legacy |


| cast | bilibili_api/utils/initial_state.py:87 | bytes | narrow | byte=True 契约收窄：该模式返回原始字节流（唯一收窄点） | legacy |


| cast | bilibili_api/utils/parse_link.py:480 | dict | narrow | get_list_raw 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict | legacy |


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


| cast | bilibili_api/_video_download.py:451 | list[VideoQuality] | narrow | detect_all 推断返回不含 None 的窄列表；list 不变，显式对齐本方法声明的宽类型 | legacy |


| cast | nonebot-adapter/nonebot/adapters/bilibili_live/bot.py:307 | Event | narrow | 派发到本适配器的事件恒为自有 Event 子类（adapter 内部构造），reply 逻辑仅在其上可用 | legacy |



| cast | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:440 | HTTPClientMixin | narrow | 构造期已对 __driver 运行时校验 HTTPClientMixin（isinstance），该事实无法向类型层传导；不重叠联合按约定第 3 节先转 object 再 cast | legacy |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:484 | HTTPClientMixin | narrow | 构造期已对 __driver 运行时校验 HTTPClientMixin（isinstance），该事实无法向类型层传导；不重叠联合按约定第 3 节先转 object 再 cast | legacy |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:563 | Callable[[], Awaitable[None]] | narrow | handle.chunks 为异步生成器，getattr 取得的 aclose 恒为该形态，此处为唯一收窄点 | legacy |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:601 | WebSocketClientMixin | narrow | ensure_websocket_support 已运行时校验 __driver 实现 WebSocketClientMixin，该事实无法向类型层传导；不重叠联合按约定第 3 节先转 object 再 cast | legacy |





| suppress | bilibili_api/utils/_third_party_wrappers.py:10 | reportMissingTypeStubs | third-party | brotli 无 py.typed 且 PyPI 无存根包（research.md R5）；共享最小包装模块统一承接 | added |


| suppress | bilibili_api/login_v2.py:493 | reportMissingTypeStubs | third-party | qrcode_terminal 无 py.typed 且 PyPI 无存根包（research.md R5）；使用点就地最小包装 | added |


| suppress | bilibili_api/session.py:18 | reportMissingTypeStubs | third-party | apscheduler 无 py.typed 且 PyPI 无存根包（research.md R5）；使用点 AsyncIOScheduler 直接注解 | added |


| suppress | bilibili_api/_live_danmaku.py:913 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/_video_monitor.py:148 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/_video_monitor.py:156 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/_video_monitor.py:161 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/_video_monitor.py:162 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/audio_uploader.py:595 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/audio_uploader.py:728 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/bangumi.py:1766 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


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


| suppress | bilibili_api/utils/_api.py:19 | reportPrivateLocalImportUsage, reportPrivateUsage | design | 宪章「反爬集中管理」：_api 与 _anti_spider 同属反爬层，私有签名函数跨这两模块使用为设计边界（R10 查证：两函数在 _api.py 实际使用，非工具误报） | added |


| suppress | bilibili_api/utils/_api.py:20 | reportPrivateLocalImportUsage, reportPrivateUsage | design | 同上：反爬层内部私有符号使用为设计边界 | added |


| suppress | bilibili_api/utils/geetest.py:83 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/utils/geetest.py:122 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/video.py:135 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/video.py:136 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/video_uploader.py:565 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/video_uploader.py:633 | reportUninitializedInstanceVariable | design | 延迟初始化（有意设计） | added |


| suppress | bilibili_api/tools/ivitools/player.py:595 | reportUninitializedInstanceVariable | design | Qt GUI 生命周期：播放进度由进度回调延迟赋值，类层声明仅为类型提示 | added |


| cast | bilibili_api/game.py:229 | object | narrow | 不重叠联合（request() 诚实联合类型）的 object 中转收窄，contracts/annotation-conventions.md 第 3 节写法（B1 随 reportInvalidCast 清零加入） | added |

| cast | bilibili_api/session.py:540 | dict[Any, Event] | narrow | 撤回事件的 content 携带被撤回消息 msg_key（int / str 不定），与 str 键字典的既有宽松查找形态保持一致，此处仅作类型层收放（运行时不变） | added |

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

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:41 | reportUnsafeMultipleInheritance | design | nonebot 适配器异常层次的多继承为既有设计（与 nonebot 内置适配器一致），补 ABC 改变 MRO 属破坏性变更 | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:58 | reportUnsafeMultipleInheritance | design | 同上：适配器异常层次既有设计 | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:62 | reportUnsafeMultipleInheritance | design | 同上：适配器异常层次既有设计 | added |

| cast | bilibili_api/ass.py:166 | dict[str, Any] | narrow | to_ass 约定在 request_ass_data_json() 成功后调用，__json_subtitle_data 运行时必为 dict（未请求时原实现在取值处即抛 TypeError）；仅类型收窄，运行时不变（B4） | added |

| cast | bilibili_api/dynamic.py:412 | str | narrow | base_split 调用方恒以纯文本列表起始，被弹出的末位片段运行时必为 str（dict 仅被追加、从不被弹出）（B4） | added |

| cast | bilibili_api/login_v2.py:557 | Callable[[str], str] | narrow | qrcode_terminal 无类型信息（research.md R5），qr_terminal_str(s) 运行时契约即 str → str；getattr 单点收窄（B4） | added |

| cast | bilibili_api/session.py:583 | Callable[..., Any] | narrow | apscheduler 无类型信息（research.md R5），scheduled_job 运行时契约即 trigger 位置参数 + kwargs → 类装饰器；getattr 单点收窄（B4） | added |

| cast | bilibili_api/session.py:640 | Callable[[str], None] | narrow | 同 run() 的 scheduled_job（apscheduler 无类型信息），remove_job(job_id) 运行时契约；getattr 单点收窄（B4） | added |

| cast | bilibili_api/utils/AsyncEvent.py:143 | Callable[..., Any] | narrow | 监听器契约即「可调用或协程对象」，协程对象运行时同样可调用（返回其自身），收窄为 Callable 统一调用形态（B4） | added |

| cast | bilibili_api/utils/_third_party_wrappers.py:15 | Callable[[bytes], bytes] | narrow | brotli 无类型信息的 C 扩展模块（research.md R5），decompress 运行时签名即 bytes → bytes；getattr 模块级单点收窄（B4） | added |

| cast | bilibili_api/utils/_third_party_wrappers.py:16 | Callable[[Any], bytes] | narrow | brotli 无类型信息的 C 扩展模块（research.md R5），compress 运行时签名即 (bytes/str, ...) → bytes；getattr 模块级单点收窄（B4） | added |

| cast | bilibili_api/utils/credential_store_sqlite.py:422 | Callable[..., Any] | narrow | 当前 pycryptodome 存根的 AES.new 重载含无法解析的 CTR counter 字典形态；GCM 分支运行时契约即 (key, MODE_GCM, nonce=…) → cipher 对象；getattr 单点收窄（B4） | added |

| cast | bilibili_api/utils/credential_store_sqlite.py:460 | Callable[..., Any] | narrow | 同 _encode_record（AES.new 存根退化，GCM 分支单点收窄）（B4） | added |

| cast | bilibili_api/utils/picture.py:245 | Callable[..., Image.Image] | narrow | 当前 Pillow 存根的 resize 形参含依赖 numpy 的联合成员（本环境不可解析）；运行时契约即接受 (width, height) 元组并返回缩放后 Image；getattr 单点收窄（B4） | added |

| cast | bilibili_api/utils/user_render_data.py:35 | Callable[..., dict[str, Any]] | narrow | 当前 PyJWT 存根的 decode 形参联合含无法解析的密钥形态；本调用不验签，运行时契约即 jwt + options → dict[str, Any]；getattr 单点收窄（B4） | added |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/event.py:1752 | _ProtoMessageToDict | narrow | betterproto Message.to_dict 存根返回裸 dict（类型参数缺失）；经最小协议在调用点单点收窄，其 JSON 序列化契约恒返回字典（B4） | added |

| cast | nonebot-adapter/nonebot/adapters/bilibili_live/event.py:1755 | Casing | narrow | betterproto Casing 枚举的成员值恰为函数（SNAKE = snakecase），pyright 将成员类型推断为值类型；运行时恒为 Casing 枚举成员，T045 复核后由 cast(Any) 收紧为精确类型（单点） | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:68 | reportMissingSuperCall | design | 自定义异常不调 Exception.__init__ 以保持 args 与 str(e) 的既有可观测行为（补调属行为变更） | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:82 | reportMissingSuperCall | design | 同上：不调基类 __init__ 保持异常可观测行为 | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/bot.py:68 | reportMissingSuperCall | design | 开放平台形态未支持：__init__ 总是抛出 ArgsException，基类初始化为不可达路径 | added |

| suppress | bilibili_api/utils/geetest.py:131 | reportMissingSuperCall | design | 经 self.base.__init__ 别名完成基类初始化（既有形态），基类逻辑已执行 | added |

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
| suppress | bilibili_api/utils/geetest.py:253 | reportUnusedParameter | design | content_type 为本机验证服务器回调协议（ServerThread 要求 Callable[[str, str], str]）的固定形参，删除需更改回调协议 | added |
| suppress | bilibili_api/utils/_api.py:505 | reportUnusedParameter | design | 历史公开签名保留（移除即破坏兼容）；当前实现无简述展示形态，如需展示由调用方自行处理 | added |
| suppress | bilibili_api/utils/parse_link.py:734 | reportUnusedParameter | design | 公开解析器的历史占位（无调用方；nianshizhiwang 链接已由 parse_bnj 识别），保留导出兼容 | added |

| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/bot.py:340 | reportImplicitAbstractClass | design | 沿用 nonebot 适配器形态：Bot 不显式声明抽象基类，补 ABC 改变 MRO 属破坏性变更 | added |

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
| suppress | bilibili_api/utils/geetest.py:100 | reportUnnecessaryComparison | design | callback 为延迟赋值的回调钩子，运行时允许未就绪形态（声明为非可选的既有形态），保留 | added |
| suppress | bilibili_api/utils/geetest.py:201 | reportUnnecessaryComparison | design | key 运行时可能未就绪，is not None 为对外可验证的状态检查（声明为非可选），保留 | added |
| suppress | bilibili_api/utils/parse_link.py:315 | reportUnnecessaryComparison | design | 解析产物元组元素的可空防御（各解析器返回形态不一），保留 | added |
| suppress | bilibili_api/utils/parse_link.py:601 | reportUnnecessaryComparison | design | API 可能返回 null data 的防御检查（result_dict 声明非可选），保留 | added |
| suppress | bilibili_api/video_uploader.py:452 | reportUnnecessaryComparison | design | 入参防呆：None 明确拒绝并给出 ValueError（None 非合法入参，注解不放宽） | added |
| suppress | nonebot-adapter/nonebot/adapters/bilibili_live/accounts.py:354 | reportUnnecessaryComparison | design | 锁内复查：等待锁期间其他协程可能已将账号标记 DEAD，枚举字面量收窄跨 await / 锁边界不成立 | added |
| suppress | bilibili_api/ass.py:586 | reportUnnecessaryIsInstance | design | 联合类型经前分支收窄后看似恒真；else 路径保留对超出注解联合的运行时输入的 ArgsException 显式拒绝，检查不可删 | added |
| suppress | bilibili_api/ass.py:666 | reportUnnecessaryIsInstance | design | 同上：保留对注解外输入的显式拒绝路径 | added |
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
| suppress | bilibili_api/ass.py:590 | reportUnreachable | design | 联合穷尽后按注解不可达；保留对超出注解联合的运行时输入的显式拒绝 / 回退路径 | added |
| suppress | bilibili_api/ass.py:670 | reportUnreachable | design | 同上：保留对注解外输入的显式拒绝 | added |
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
| suppress | bilibili_api/article.py:678 | reportExplicitAny, reportInconsistentOverload, reportNoOverloadImplementation | design | Any 载荷直传的既有运行形态 | converted |
| suppress | bilibili_api/ass.py:85 | reportAny | design | Any 载荷直传的既有运行形态 | converted |
| suppress | bilibili_api/channel_series.py:140 | reportReturnType | design | 联合返回的既有运行形态 | converted |
| suppress | bilibili_api/live.py:232 | reportReturnType | design | 联合返回的既有运行形态 | converted |
| suppress | bilibili_api/login_v2.py:253 | reportArgumentType | design | 接口载荷多形态直传的既有运行形态 | converted |
| suppress | bilibili_api/login_v2.py:259 | reportArgumentType | design | 接口载荷多形态直传的既有运行形态 | converted |
| suppress | bilibili_api/session.py:294 | reportUninitializedInstanceVariable | design | 既有运行形态（B7 收编） | converted |
| suppress | bilibili_api/session.py:563 | reportAny, reportArgumentType | design | content 多形态消息处理的既有形态 | converted |
| suppress | bilibili_api/session.py:616 | reportExplicitAny, reportReturnType | design | content 多形态消息处理的既有形态 | converted |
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
| suppress | bilibili_api/utils/parse_link.py:339 | reportAny | design | Any 载荷直传的既有运行形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:340 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:372 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:375 | reportReturnType | design | 解析链联合返回的既有形态 | converted |
| suppress | bilibili_api/utils/parse_link.py:614 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:620 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:623 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:624 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:630 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:631 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/utils/parse_link.py:730 | reportArgumentType | design | 地址段 str / int 双形态直传构造（历史解析形态） | converted |
| suppress | bilibili_api/video_uploader.py:966 | reportExplicitAny, reportReturnType | design | 上传链联合返回的既有形态 | converted |
| suppress | bilibili_api/video_uploader.py:1464 | reportExplicitAny, reportReturnType | design | 上传链联合返回的既有形态 | converted |
| cast | bilibili_api/article.py:308 | Tag | narrow | NavigableString 已由上方分支 continue 排除，余下必为 Tag（bs4 PageElement 基类不携带 Tag 成员类型），单点收窄（B7） | added |
| cast | bilibili_api/article.py:362 | str | narrow | typeshed re.Match.__getitem__ 返回 str \| Any 的不精确；前缀分支已判存在 search 必命中，单点收窄（B7） | added |
| cast | bilibili_api/article.py:371 | str | narrow | 同上：typeshed __getitem__ 单点收窄（B7） | added |
| cast | bilibili_api/ass.py:84 | dict[str, Any] | narrow | 字幕数据接口 raw=True 响应恒为 JSON 对象，client 层诚实返回联合，唯一收窄点（B7） | added |

