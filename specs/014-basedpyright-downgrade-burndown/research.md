# Research: 清零 Basedpyright 降档表存量（特性 014）

**Date**: 2026-12-05 | **Spec**: [spec.md](spec.md) | **检查器**: basedpyright 1.40.2（固定）

全部计数与结论来自 2026-12-05 的本机实测。除特别注明外，测量在仓库外的
临时副本上进行（副本基线与仓库基线逐规则一致：基础包 12,942 / 适配器
313，即 34 条目标规则加 `reportImportCycles` 名下 15 条，后者在规划阶段
转为保留例外），受版本控制的文件零改动。副本实验用的脚本与原始
输出不入库。

## 测量口径

- **强制全量测量**：把降档表中的目标规则临时提升为 error，以
  `--outputjson` 逐规则统计；`reportAny` / `reportExplicitAny` /
  `reportImportCycles` 三条保留规则不计入。
- **清零范围**：34 条规则、13,240 条诊断（基础包 12,927 / 适配器 313）。
- **下界性质**：基线是下界。签名尚未补全类型时，检查器会跳过其中一部分
  检查，修复后会新报出诊断（见 R7）。批次规模 MUST 按实测留余量，每批次
  收尾重新测量。

## R1 存量的级联结构（副本实验）

**Decision**: 技术路线定为"先修源头、再扫残余"——地基批次先补全容器类型
参数与请求链路签名，利用级联一次性消除大头，再按规则逐条收尾。

**Rationale（实测）**:

| 阶段（副本上逐层叠加） | 目标诊断 | 说明 |
|---|---|---|
| 基线 | 13,240 | 34 条规则 / 107 个文件 |
| ① 机械补全 650 处容器类型参数 | 3,890（−70%） | `dict` 占绝大多数（603 / 648） |
| ② 再给 242 个参数补注解（上界实验：一律 `Any`） | ≈2,610（−80%） | 仅用于估算级联上限，不是实现方案 |
| ③ 再提供可选依赖的类型信息（PyQt6 + fastapi） | ≈2,000（−85%） | 见 R4 |

逐文件对比最能说明级联：`user.py` 1,249 → 67 → 10、`video.py` 894 → 56 →
16、`live.py` 864 → 43 → 5、`creative_center.py` 482 → 23 → 0、`rank.py`
290 → 15 → 0。约 45 个业务模块（900+ 接口的封装函数）几乎只需要①。

①之后残余的未知类型诊断集中在第二层源头：`Api.update_params` /
`update_data` 的未类型化 `**kwargs`（占残余未知成员诊断的 403 条）、
`AsyncEvent.dispatch` 的未类型化 `*args/**kwargs`（103 条）、`get_api` 的
未类型化 `*args`、以及 `list[Unknown]` 上的 `.append` / `.get`。这些源头
集中在 `utils/_api.py`、`utils/AsyncEvent.py`、`utils/utils.py` 三个文件。

三层之后约 2,000 条残余的构成：未知类型类约 960、声明类（未注解类属性
235 + 实例变量未初始化 59，另有 240 个参数需换成真实类型）、可疑信号类
约 290、覆写 151、忽略注记 166、设计约定约 77、弃用用法 5，以及修复引发
的连锁诊断约 40（见 R7）。

**Alternatives considered**:
- 按模块逐文件清扫（特性 005 的做法）——每个模块都要重复处理同样的源头
  问题，且在源头修复前无法判断真实残余；被否，改为"源头 → 规则"。
- 先做非类型类规则（`@override`、可疑信号）——这些规则的数量会随源头修复
  自然变化，先做会重复劳动；排在地基之后。

## R2 开放 JSON 数据的类型口径（`Any` 的使用范围）

**Decision**: `Any` 仅用于承接开放结构的 JSON 数据，即 B 站接口的元信息、
请求参数与响应载荷，以及 `json.loads()` 的结果和事件回调收到的载荷。库
自有类型可写明之处（`Credential`、`Picture`、枚举、`int` / `str` 等）一律
写明；禁止 `cast(Any, …)`，禁止以 `Any` 注解替代可写明的类型。容器统一
写作 `dict[str, Any]` / `list[Any]`。完整口径见
[contracts/annotation-conventions.md](contracts/annotation-conventions.md)。

**Rationale（实测）**: 三种写法在同一份代码上的行为：

| 写法 | 结果 |
|---|---|
| 裸 `dict` | 7 条未知类型诊断 + 1 条缺类型参数 |
| `dict[str, Any]` | 未知类型诊断消失；产生 4 条 `Any` 诊断（规则已保留，不可见） |
| 不含 `Any` 的 JSON 联合类型 | 每次下标访问成为真实类型错误（`reportIndexIssue` 等 16 条），下游使用者同样如此 |

`dict[str, Any]` 是唯一既不产生未知类型、又不破坏下游静态检查的写法。

**Alternatives considered**:
- 逐接口精确建模响应——对应退役两条 `Any` 规则，已在规格澄清中否决。
- `dict[str, object]` 加逐访问收窄——对下游是类型收窄（其 `info["data"]`
  开始报错），且引入大量运行时判断；被否。

## R3 请求链路签名（地基的源头）

**Decision**: `utils/_api.py`、`utils/utils.py`、`utils/AsyncEvent.py` 三个
文件的十余处签名按 R2 口径补全类型，作为地基批次的第一步：

| 签名 | 目标注解 |
|---|---|
| `get_api(field, *args)` | `*args: Any`、`-> dict[str, Any]` |
| `Api.update_data` / `update_params` / `update_files` / `update_headers` | `**kwargs: Any` |
| `Api._prepare_request` | `-> dict[str, Any]` |
| `Api.request` / `request_with_cookies` / `result` | 联合成员中的 `dict` → `dict[str, Any]` |
| `Api.result_dict` / `result_list` | `-> dict[str, Any]` / `-> list[Any]` |
| `AsyncEvent.dispatch(name, *args, **kwargs)` | `*args: Any`、`**kwargs: Any` |

**Rationale**: 这十余处签名是 425 处 `Api(...)` 调用点与全部事件派发的类型
源头；实测①之后残余的未知成员诊断中，`update_params`（273）、`update_data`
（125）、`dispatch`（103）三者合计约占四成，全部出自这三处签名。运行时零
变化（仅注解）。

**Alternatives considered**: 把接口元信息建成 TypedDict——`Api(**api)` 的
实参类型会被逐一校验，与元信息 JSON 的实际形状不一致时反而产生新诊断，
且元信息是开放结构；被否，采用 R2 口径。

## R4 可选依赖的类型信息（PyQt6 / fastapi 作为开发依赖）

**Decision**: 把 `PyQt6` 与 `fastapi` 加入开发依赖组（`uv add --dev`），仅
用于类型解析，不进入运行时依赖。随之删除 3 处因此变得多余的可选依赖导入
忽略注记（`tools/ivitools/__main__.py`、`tools/ivitools/player.py`、
`tools/parser/app.py`）；`_pyinstaller/hook-bilibili_api.py` 的
`reportMissingModuleSource` 注记保留（PyInstaller 不引入）。

**Rationale（实测）**: 临时安装两者后，基础包诊断 2,404 → 1,810：
`tools/ivitools/player.py` 680 → 99（其中 609 条未知类型诊断源于 PyQt6
名称无法解析），`tools/parser/app.py` 14 → 2，`reportUntypedBaseClass`
1 → 0。不安装则 `player.py` 的数百条未知类型诊断没有任何合规修法（`Any`
不适用，排除受检范围被规格禁止）。

**Alternatives considered**:
- 排除 `tools/ivitools/` 或 `player.py`——受检范围缩水，违反规格 FR-002 /
  FR-004；被否。
- 手写最小桩——维护面大且随 PyQt6 版本失真；被否。
- 不处理——该文件无法满足未知类型规则；被否。

**代价**: 开发环境多下载约百余 MB；CI 的 `uv sync` 变慢（数量级为数十秒）。
版本由 `uv.lock` 固定，本地与 CI 一致。

## R5 无类型信息的第三方库

**Decision**: 三个库（`brotli`、`qrcode_terminal`、`apscheduler`）在导入行
以逐处规则级忽略承接 `reportMissingTypeStubs`（类别：第三方限制），并在
使用点引入带返回类型的最小包装（必要时配最小 `Protocol` 加单点 `cast`），
避免未知类型向调用方扩散。`cast` 入抑制与收窄账本。

**Rationale（实测）**: 三者都没有 `py.typed`；PyPI 上无对应存根包
（`types-brotli`、`types-apscheduler`、`types-qrcode_terminal` 等均返回
404）。使用点：`_live_danmaku.py`（`brotli.decompress`）、适配器
`packet.py`（同）、`login_v2.py`（`qrcode_terminal`）、`session.py`
（`AsyncIOScheduler` 的 `add_job` / `remove_job` 等）。

**Alternatives considered**: 本地桩目录——为三个库各写桩文件，随上游漂移
失真，且使用面很小；被否。

## R6 `@override` 的写法与依赖声明

**Decision**: 统一 `from typing_extensions import override`（151 处，其中
适配器 17 处）；`typing-extensions>=4.6.0` 声明为直接运行时依赖（基础包
`pyproject.toml`，适配器因直接导入同步声明）。`Callable` 一律从
`collections.abc` 导入。

**Rationale（实测）**:
- 检查器只认 `typing.override` / `typing_extensions.override`：本地同名
  垫片（空操作函数）不被认可，仍报"覆写未标 `@override`"。
- `typing.override` 自 3.12 才进入标准库，项目须兼容 3.10。
- 版本下限：`typing_extensions` 4.4.0 / 4.5.0 在 Python 3.12 上导入即崩溃
  （`TypeError: type 'typing.TypeVar' is not an acceptable base type`）；
  4.6.0 起可导入且带 `override`。当前锁文件解析为 4.16.0（pydantic 2.14.4
  的下限所致）。
- ruff（项目配置）把 `typing_extensions` 归入第三方导入块；`override` 在
  运行时是恒等函数，零行为变化。

**Alternatives considered**:
- 按版本分支导入（3.12+ 用 `typing`）——多一层分支，无收益；被否。
- 保留该规则降档——151 处有零成本真修；被否。

## R7 修复引发的连锁（被未补全签名掩盖的诊断）

**Decision**: 每批次收尾重新测量；因签名补全而新报出的、本就在 error 级
的诊断，MUST 在同一批次就地真修。已知最大的一簇在 `utils/danmaku2ass.py`。

**Rationale（实测）**: 仅做①之后，`danmaku2ass.py` 新报出
`reportAttributeAccessIssue` 24 条（如 `comment.childNodes[0].wholeText`
需收窄到文本节点）、`reportFunctionMemberAccess` 9 条（函数对象挂缓存属性
`GetZoomFactor.Cached_Size` 等），另有零星 3 条（`reportUnusedVariable`、`reportOptionalMemberAccess`、`reportArgumentType` 各 1），合计 36 条、全部在该文件。这 9 条解释了基线中的
"死条目"：它当前为 0 只是因为签名尚未补全类型，检查器跳过了这部分检查。
同理，目标规则名下被掩盖的诊断也会显形：`reportMissingParameterType` 在①之后
从 100 升到 240；地基与开发依赖就位后，`reportUnusedCallResult` 由 152 升到
177、`reportUnusedParameter` 由 18 升到 19。这类回升按规格"级联放大与计数
口径"登记并排定批次，不计为违规。

**Alternatives considered**: 预估精确的逐批数字——下界性质决定了做不到；
改为"实测 + 留余量"。

## R8 忽略注记收编的机制

**Decision**: 收编放在最后一个技术批次：114 处裸 `# type: ignore` 逐处
转为 `# pyright: ignore[规则, …]` 并附理由，或（所在行已无诊断）删除；同一
批次内把两处配置的 `enableTypeIgnoreComments` 置为 false，并退役两条忽略
注记规则。

**Rationale（实测）**:
- 开关开启时：裸注记被 `reportIgnoreCommentWithoutRule` 标记；所在行无
  诊断的被 `reportUnnecessaryTypeIgnoreComment` 标记；`# type: ignore[规则]`
  与 `# pyright: ignore[规则]` 都能正常抑制。
- 开关关闭后：`# type: ignore[…]` 形态**完全失效**，被压制的诊断全部重新
  出现。因此必须先全部转为 `# pyright: ignore[…]` 形态，才能关开关。
- 114 处中有 37 处仍在压制真实诊断（去掉注记后实测共 86 条：未知类型类
  38 条，其余 48 条为 error 级或其他规则），其余删除。按文件：
  `utils/parse_link.py` 46、`article.py` 17、`interactive_video.py` 11、
  `ass.py` 8、`utils/geetest.py` 7、`session.py` 6、`video_uploader.py` 6，
  另 9 个文件共 13 处。
- 放在最后的理由：届时其余 32 条目标规则已全部恢复，"该行实际被压制的规则"
  的清单是完整的；若提前收编，后续规则退役时还会在这些行上新报出诊断，
  而规格禁止把它们追加进既有注记。

**Alternatives considered**: 提前收编（先解决两条忽略注记规则）——会与
"抑制范围只减不增"冲突，后退役的规则在这些行上的诊断无法处理；被否。

## R9 循环导入规则（保留全局降档）

**Decision**: `reportImportCycles` 不退役，作为第三个明示例外保留
（2026-12-05 规划阶段澄清，已写回规格）。

**Rationale（实测）**: 该诊断是文件级诊断，没有行号，挂在闭环链的第一个
文件上。在 import 行加 `# pyright: ignore[reportImportCycles]` 不起作用，
反而被判为"多余的忽略注记"。`TYPE_CHECKING` 守卫下的导入、函数内的延迟
导入都仍然计入循环；只有 `importlib.import_module` 这类动态导入能让检查
器看不到这条边。15 条循环涉及 10 个文件，共需改约 10 处闭环边，全在
`parse_link → article`、`_credential → _api` 这类核心延迟导入上；改后跨
这些边的静态类型退化为 `Any`，静态分析也看不到这些导入，且此后项目每在
环上新增一处普通 import 都会被门禁拦住。

**Alternatives considered**:
- 真修（动态导入）——类型退化、工具链回退、长期与既定架构对立；被否。
- 允许 10 个涉环文件用文件级注释关闭该规则——需给规格 FR-004 的禁令开口
  子，且这些文件今后新增的循环也不会被发现；被否。

## R10 未使用符号与可疑信号的事实底数

**Decision**: 按规格 FR-007 逐条定性。下列事实供实现期直接使用。

**事实（实测 + 源码核对）**:
- 被判"未使用"的 5 个函数：`gen_b_lsid`（嵌套函数，无调用）、
  `interactive_video.var2dict`（第 1071 行的重复定义，无调用）、
  `user.__get_self_info`（无调用的私有方法）属私有死代码；`_enc_dm` /
  `_enc_sign`（`utils/_anti_spider.py:439, 461`）被 `utils/_api.py:19–20`
  导入却被判未使用，原因留待实现期查清，初步按工具限制（类别 b）处理。
- 未使用参数 18 个：12 个是事件回调与 Qt 覆写的占位参数（保留 + 忽略）；
  5 个落在 4 个公开函数上（`get_user_fav_tag(pn, ps)`、
  `bili_simple_download(intro)`、`parse_episode(credential)`、
  `parse_nianshizhiwang(url)`）——声明了却不使用，是缺陷候选；1 个在
  `utils/geetest.py` 的私有方法上。地基批次的副本实验后为 19 处（另增
  `utils/_wbi.py:165` 的 `orig`，同属私有方法）。
- 缺陷候选（"默认值中的函数调用"，3 条）：`utils/danmaku.py:66`
  `send_time: float = time.time()` 与 `session.py:66`
  `begin_ts: int = int(time.time() * 1000000)`——默认值只在导入时求值
  一次，之后所有调用拿到同一个时间戳。真修需要把默认值改为 `None` 哨兵，
  这会改动公开签名中的默认值表示，须按规格 FR-007 / FR-008 单独评审。
- `reportMissingSuperCall` 32 处：`article.py` 25 处的基类 `Node.__init__`
  函数体只有文档字符串，补调 `super().__init__()` 是行为中性的真修；适配器
  3 处与 `note.py` / `geetest.py` 4 处须逐处核对基类构造逻辑，有逻辑的按
  有意设计忽略。
- `reportPrivateUsage` 14 处的分布（实测）：8 处是 `_video_download.py` 使用
  `VideoQuality._8K` 这类带下划线前缀的公开枚举成员（上游命名存量）；3 处是
  模块外使用 `_to_biliapifile`（`audio_uploader.py` / `dynamic.py` /
  `note.py`）；2 处是 `utils/_api.py` 导入 `_enc_dm` / `_enc_sign`；1 处在
  适配器 `adapter.py`。
- `reportUnnecessaryComparison` 的典型是防御性判断：注解声明非可选，代码
  却检查 `is not None`。不得直接删检查（调用方可能传 `None`），应校正
  注解或保留并说明。

**Alternatives considered**: 在规划期逐条定性全部约 290 条可疑信号——
数量会随地基批次变化，规划期定性会作废；改为实现期按批次定性并记账。

## R11 门禁守卫测试（配置枚举 + 拦截探针）

**Decision**: 新增离线用例 `tests/test_offline_type_gate.py`，包含两部分：
(1) 配置守卫——断言两处 `[tool.basedpyright]` 的降档条目完全一致，且恰好
等于用例内登记的"尚未退役规则集合"；(2) 拦截探针——每条规则对应一段最小
违规片段，用项目真实配置跑一次检查器，断言每条已退役规则都报出文件、行号
与规则名。检查器缺失时用例失败而不是跳过（对齐门禁防呆语义）。

**Rationale（实测）**: 以显式文件路径调用检查器时，仓库配置照常生效，
且只检查给定文件：5 个探针文件耗时 0.3–0.4 秒。首版 34 段片段中 30 段
一次命中；未命中的 4 段（`reportUntypedFunctionDecorator`、
`reportPrivateLocalImportUsage`、`reportUnnecessaryCast`、
`reportUninitializedInstanceVariable`）属片段写法问题，实现时逐条校准。
片段以字符串形式放在用例内、运行时写入临时目录，避免被 ruff 检查。

该用例把规格 FR-004（不新增条目、两处一致、两态）、FR-010 与 SC-003
（退役规则确实拦截）固化为每次离线测试都执行的断言；每退役一条规则，
只需从集合里删掉一个名字。

**Alternatives considered**:
- 每批次手工做负向验证——34 条规则 × 两个检查单元，依赖人工且不可重复；
  作为批次验收的人工抽测保留（见 quickstart），日常由探针覆盖。
- 在 `scripts/lint.py` 中增加步骤——改变门禁链路，超出规格范围；被否。

## R12 测量脚本

**Decision**: 新增维护性脚本 `scripts/type_gate_audit.py`，实现"强制全量
测量"：读取两处配置的降档条目，在临时配置中把尚未退役的目标规则提升为
error、三条保留规则提升为 warning（单列登记），对两个检查单元各跑一次
检查器并输出逐规则计数表。临时配置使用非默认文件名并在 `finally` 中删除；可选参数另以临时关闭行级忽略总开关的口径各测一遍，用于暴露被裸注记压制的诊断（见 R8）。

**Rationale**: 规格 FR-009 要求每批次按统一口径测量并记账，手工流程
（复制配置、改级别、跑两次、统计）在近十个批次里容易出错。脚本在特性
完成后仍有价值：检查器升级时须重跑实测并复核保留条目（宪章 III）。
脚本须兼容 Python 3.10（以逐行解析读取配置节，不依赖 `tomllib`），加入
ruff 的 `T201` 豁免清单（与既有脚本一致），并在 AGENTS.md 登记。

**Alternatives considered**:
- 约定手工流程、不落脚本——不可重复、易错；被否。
- 把审计并入 `lint.py`——门禁链路变更，超出规格；被否。

## R13 运行时会读取注解的构造

**Decision**: 补类层注解前 MUST 确认类的种类：普通类直接加注解；dataclass
上的类属性用 `ClassVar[...]` 注解（否则会被当作字段，改变 `__init__` 签名
与相等语义）；pydantic 模型上的注解改动 MUST 有离线测试证明校验与实例化
行为不变。仓库中 `@dataclass` 用于 15 个文件、pydantic `BaseModel` 用于
6 个文件。

**Rationale**: 这两类构造在运行时读取 `__annotations__`，注解不是纯静态
信息。`reportUnannotatedClassAttribute`（235 处）与
`reportUninitializedInstanceVariable`（59 处）的修法因此逐类而异。

## R14 自动改写须按 UTF-8 字节偏移

**Decision**: 如实现期使用脚本批量改写注解，列偏移 MUST 按 UTF-8 字节
处理（AST 的 `col_offset` / `end_col_offset` 是字节偏移）。

**Rationale（实测）**: 本仓库大量签名行在注解之前含中文字符串字面量
（如 `text: str = "转发动态" -> dict`），按字符偏移切片会切坏代码。副本
实验首轮即因此产生 6 个语法错误的文件。

## R15 对外签名兼容的验证手段

**Decision**: 每个触及公开签名的批次，前后各导出一次全部公开可调用对象的
`inspect.signature`（参数名、种类、默认值，不含注解）与各 dataclass 的字段
名集合，差集 MUST 为空；确有差异的逐条登记并单独评审。

**Rationale**: 规格 FR-008 要求不改参数名 / 数量 / 默认值，而地基批次会
改动数百处公开签名中的注解。人工抽查覆盖不了这个量级；该对比脚本属
实现期的临时工具，不入库。

**Alternatives considered**: 固化为离线用例（签名快照）——快照体积大且
与特性无关的日常改动都会触发更新；被否，特性完成后不保留。

## R16 批次顺序

**Decision**: 9 个批次，B0–B8（详见 [plan.md](plan.md) 与
[data-model.md](data-model.md)）。排序依据：

1. 守卫与测量先行（B0），之后每一步都有可重复的证据。
2. 可选依赖的类型信息先行（B0）——`player.py` 的一切修法都以它为前提。
3. 小规则先清（B1）——用最低成本验证"清零 + 退役 + 探针更新"的完整闭环。
4. 地基（B2）先于声明补全（B3），两者先于未知类型收尾（B4）——地基完成后
   被掩盖的声明缺口才全部显形（如未类型化参数从 100 处升到 240 处），声明
   补全只需做一遍；未知类型的残余量由这两者共同决定。
5. 可疑信号（B6）排在地基之后——其数量会随源头修复自然下降。
6. 忽略注记收编（B7）最后——理由见 R8。
7. 任一规则在任一批次实测为 0，即在该批次退役（就早不就晚）。

**Alternatives considered**: 单一大 PR——13,240 条诊断的改动无法评审；
被否。

## R17 文档与治理同步

**Decision**: 涉及公共签名的批次都须重跑 doc_gen（规格 FR-012）；终态
同步 AGENTS.md（登记审计脚本、改述降档表现状为"保留 3 条明示例外"）；
宪章 III 的表述（"降档表只减不增"）在保留 3 条的情况下仍然准确；但该条
明文载有 `enableTypeIgnoreComments = true` 承接存量裸注记，B7 关闭开关后
该句失真，须按修订程序作措辞修订（零容忍语义不变）；按宪章"开发工作流"第 1 条，该修订由维护者直接提交在 `dev`，时点不晚于 B7 合入 `dev`。

**Rationale**: `docs/modules/` 由 docstring 与签名生成，注解变化会造成
漂移，门禁会拦截；实现期须确认 doc_gen 管线（`mypy==1.18.2` 缓存）能解析
新引入的注解形态（`typing_extensions.override`、`ClassVar` 等）。

## 未决项

无阻塞性未决项。以下留待实现期按批次处理，不属规划决策：
- 4 段未命中的探针片段的校准写法（R11）。
- `_enc_dm` / `_enc_sign` 被判未使用的具体原因（R10）。
- 两处"默认值中调用函数"的缺陷候选是否确属缺陷、修复是否影响兼容（R10）。
- 基础设施批次内部的模块分组（地基批次体量大，`tasks.md` 细分）。
