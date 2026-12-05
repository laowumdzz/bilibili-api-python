# Implementation Plan: 清零 Basedpyright 降档表存量

**Branch**: `014-basedpyright-downgrade-burndown` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/014-basedpyright-downgrade-burndown/spec.md`

## Summary

把两处 `[tool.basedpyright]` 配置中的 37 条降档条目退役到只剩 3 条明示例外
（`reportAny`、`reportExplicitAny`、`reportImportCycles`），对应 34 条规则名下
13,240 条被压制诊断清零，使 recommended 档对这些规则在全部受检代码上全额
生效。

研究阶段（[research.md](research.md)）的核心发现：存量不是 13,240 个孤立
问题，而是**三层级联**。在仓库外副本上实测——仅机械补全约 650 处容器类型
参数（`dict` 占 93%）就消除 70%；再补全请求链路的十余处签名与参数注解，
消除 80%；提供可选依赖 PyQt6 / fastapi 的类型信息后约 85%。约 45 个业务
模块几乎只需第一步；真正的手工工作集中在约 2,000 条残余：类属性与参数的
声明补全、需要逐条定性的可疑信号、`@override`，以及少数有意设计站点。

技术路线据此定为：**守卫与测量先行 → 小规则试点验证闭环 → 源头地基 →
声明补全 → 未知类型收尾 → 覆写与设计约定 → 可疑信号定性 → 忽略注记收编
→ 收尾**，共 9 个批次。每条规则只有"整条降档"与"已退役"两态，清零与退役
成对发生；新增一个离线守卫用例（配置枚举 + 拦截探针）和一个测量脚本，
使"不新增条目""退役规则确实拦截""统一口径计数"在每批次都有可重复的证据。
全程零破坏：公共 API 的参数与运行时行为不变，修复手段受 `Any` / `cast` /
逐处忽略三重边界约束并入账。

## Technical Context

**Language/Version**: Python ≥ 3.10（CI 矩阵 3.10 与 3.13）。新增写法限于
3.10 可用集合：`X | Y`、`collections.abc.Callable`、`typing.ClassVar`、
`typing_extensions.override`（[contracts/annotation-conventions.md](contracts/annotation-conventions.md) 第 8 节）。

**Primary Dependencies**: 检查器 `basedpyright==1.40.2`（dev 组精确固定，
特性期间不升级）。新增**开发依赖** `PyQt6`、`fastapi`（仅为可选代码路径
提供类型信息，research.md R4）。新增**直接运行时依赖声明**
`typing-extensions>=4.6.0`（已在传递依赖中，安装集合不变，research.md R6）。
无类型依赖 `brotli` / `qrcode_terminal` / `apscheduler` 无存根可用，以逐处
忽略 + 最小包装承接（research.md R5）。

**Storage**: N/A（无运行时存储）。过程台账为本特性目录下的 markdown
（`ledgers/suppressions.md`、`ledgers/dispositions.md`、`verification.md`）；
配置状态为两处 `[tool.basedpyright]` 与守卫用例常量。

**Testing**: pytest 离线层（基线 531 通过 / 1 跳过）。新增
`tests/test_offline_type_gate.py`（配置守卫 + 拦截探针，单次运行约 1 秒）
与 `scripts/type_gate_audit.py`（强制全量测量）。不新增集成用例。

**Target Platform**: 任意 Python 3.10+ 平台（类型层修复，无平台差异）；
工具链须同时适配 Windows 本机与 ubuntu CI。

**Project Type**: library（`bilibili_api`）+ 适配器子项目
（`nonebot-adapter/`，独立检查单元）。

**Performance Goals**: 无运行时性能目标。门禁耗时为记录性指标（B0 与 B8
各记录一次）。

**Constraints**: 公共 API 零破坏（[contracts/public-api-compatibility.md](contracts/public-api-compatibility.md)）；
降档条目只减不增、两处一致、每条规则两态；`Any` 仅承接开放 JSON 数据；
`cast` 仅限有依据的收窄；逐处忽略仅限有意设计与第三方 / 工具限制站点且
入账；受检范围不缩水；禁止文件级 / 目录级降低严格度与基线文件；基线计数
是下界，批次规模按实测留余量；批次验收以"目标规则合计较上一批次下降、未退役规则计数较上一批次不增（被掩盖诊断显形导致的回升须登记规则、数量与处置批次）"为准。

**Scale/Scope**: 34 条规则 / 13,240 条诊断 / 107 个文件 / 9 个批次（B0–B8，
见 [data-model.md](data-model.md) 批次总览）。批次体量差异很大：B1 约 32
条诊断，B2 约 650 处改动并触发全量文档再生。

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | 宪章原则 | 状态 | 说明 |
|---|----------|------|------|
| I | 异步优先 | ✅ 通过 | 纯类型层修复；库代码不新增 `asyncio.run()`、同步阻塞或绕过 `BiliAPIClient` 的访问；审计脚本与守卫用例是开发期离线工具，不属于库代码 |
| II | 声明式 API 定义 | ✅ 通过 | 不改 `data/api/*.json`；`get_api()` 与 `Api` 链路仅完善注解，`Api(**api).update_params(**params).result` 调用链形态与运行时不变 |
| III | 质量门禁 | ✅ 通过 | 本特性即宪章 III 降档表治理的执行：条目只减不增，清零与退役成对；每批次 `lint.py` 全绿；守卫用例纳入离线测试；新增脚本进入 `scripts/`（ruff 检查范围）并按既有脚本惯例加 `T201` 豁免；依赖变更经 uv；涉及公共签名后以固定版本重跑 doc_gen。宪章 III"降档表只减不增"的表述在保留 3 条明示例外时仍准确；但该条明文载有 `enableTypeIgnoreComments = true` 承接存量裸注记，B7 关闭开关后该句失真，须按修订程序作措辞修订（零容忍语义不变）；按宪章"开发工作流"第 1 条，该修订由维护者直接提交在 `dev`、不经功能分支，时点不晚于 B7 合入 `dev` |
| IV | 分层测试 | ✅ 通过 | 仅离线用例（新增守卫用例只启动本地检查器进程，不触网、不用凭据）；不触碰 cred0–cred3 任何一层 |
| V | 兼容性与破坏性变更控制 | ✅ 通过（有看护点） | 零破坏目标；dataclass / pydantic / 枚举成员 / 公开签名占位参数等雷区已识别并有预案（contracts/public-api-compatibility.md）；缺陷修复按"一事一提交"拆分 |
| — | 技术与安全约束 | ✅ 通过 | 3.10 语法约束已固化；不涉及凭据；无 `print()` 调试（CLI 脚本的命令行输出属既有脚本惯例）；新增依赖仅开发组与声明补全 |
| — | 开发工作流 | ✅ 通过 | 功能分支从 `dev` 切出，批次内按"一事一提交"拆分；宪章修订按第 1 条由维护者直接提交在 `dev`，不经功能分支；是否推送远端由维护者决定 |

**Phase 1 设计后复检**：新增面共四处——审计脚本（规格 FR-009 的统一测量
口径）、守卫用例（FR-010 与 SC-003 的可重复证据）、两项开发依赖（受检范围
不得缩水的前提条件）、一项直接依赖声明（澄清会话第 5 问授权）。四者均为
规格要求的落地手段，不改变门禁链路、不新增运行时安装包、不缩小受检范围。
**无违规，无需 Complexity Tracking 豁免论证。**

需在实现期确认的一项兼容性：doc_gen 管线（`mypy==1.18.2` 缓存）能解析
新引入的注解形态（`typing_extensions.override`、`ClassVar` 等）——B2 首次
大面积触及公共签名时即会暴露，门禁的漂移校验可拦截。

## Project Structure

### Documentation (this feature)

```text
specs/014-basedpyright-downgrade-burndown/
├── plan.md                  # 本文件（$speckit-plan 输出）
├── research.md              # Phase 0 输出：17 项决策与实测依据
├── data-model.md            # Phase 1 输出：实体、状态机、批次总览
├── quickstart.md            # Phase 1 输出：验证场景
├── contracts/               # Phase 1 输出
│   ├── type-gate-config.md         # 终态配置、测量、守卫用例、中间态与终态断言
│   ├── annotation-conventions.md   # Any / cast / override / 类层注解等写法口径
│   ├── public-api-compatibility.md # 对外接口不变式与已知雷区
│   └── ledgers.md                  # 三个台账的格式与更新规则
├── ledgers/                 # B0 建立，随批次更新
│   ├── suppressions.md      # 抑制与收窄账本
│   └── dispositions.md      # 处置记录
├── verification.md          # B0 建立：测量与验收记录
└── tasks.md                 # Phase 2 输出（$speckit-tasks，非本命令创建）
```

### Source Code (repository root)

```text
bilibili_api/
├── utils/_api.py                 # B2 地基：请求链路签名（update_*、request、result_*）
├── utils/utils.py                # B2 地基：get_api 返回类型
├── utils/AsyncEvent.py           # B2 地基：dispatch 签名；B3：装饰器类型
├── user.py / video.py / live.py / rank.py / …   # B2：约 45 个业务模块的容器类型参数（机械）
├── article.py                    # B2 连锁；B3 类属性；B5 @override 与 super 调用
├── tools/ivitools/player.py      # B0 之后才可处理（依赖 PyQt6 类型信息）
├── tools/ivitools/download.py    # B3 装饰器类型；B6 占位参数入账
├── utils/danmaku2ass.py          # B2：签名补全后新报出的约 36 条连锁诊断真修（27 条本就阻断 + 9 条 reportFunctionMemberAccess）
├── utils/danmaku.py / session.py # B1：默认值中的函数调用（缺陷候选）
├── _video_appeal.py              # B5：首参命名，逐处忽略入账
├── _video_download.py            # B5：公开枚举成员，逐处忽略入账
├── _live_danmaku.py / login_v2.py  # B3：无类型依赖的最小包装
└── exceptions/_simple.py         # B3：类属性注解

nonebot-adapter/
├── nonebot/adapters/bilibili_live/NoneBotClient.py  # B5 @override；B3 声明补全
├── nonebot/adapters/bilibili_live/exception.py      # B5：多继承与缺父类调用，入账
├── nonebot/adapters/bilibili_live/packet.py         # B3：brotli 包装
├── pyproject.toml                                     # 降档表同步至 3 条
└── setup.py                                           # install_requires 追加 typing-extensions（适配器依赖为 dynamic）

pyproject.toml                    # 降档表 37 → 3；dev 组加 PyQt6 / fastapi；typing-extensions 直接依赖
scripts/type_gate_audit.py        # 新增（B0）：强制全量测量
tests/test_offline_type_gate.py   # 新增（B0）：配置守卫 + 拦截探针
docs/modules/                     # doc_gen 再生产物（禁手编）
AGENTS.md                         # B8：登记审计脚本、改述降档表现状
.specify/memory/constitution.md   # 原则 III 的 enableTypeIgnoreComments 表述修订（维护者直接提交在 dev，不晚于 B7 合入）
CHANGELOGS/UNRELEASED.md          # B8：变更记录
```

**Structure Decision**: 单项目结构，库本体原地修复，不新增源码目录。仅有的
两个新文件都是开发期工具：测量脚本放在 `scripts/`（与 `check_packaging.py`
等维护脚本同级，受 ruff 检查），守卫用例放在 `tests/`（遵循
`test_offline_*.py` 命名）。类型收窄与包装就近放在使用模块内；无类型依赖
的最小包装如被多处共用，归入 `utils/` 下对应的私有模块。

## 实施路线（批次）

| 批次 | 内容 | 退役条数 | 条目数 |
|---|---|---|---|
| B0 | 审计脚本、守卫用例、开发依赖、账本骨架；退役实测为 0 的条目 | 2 | 37 → 35 |
| B1 | 小规则试点，验证闭环 | 7 | 35 → 28 |
| B2 | 地基：容器类型参数 + 请求链路签名 + 连锁真修 | 1 | 28 → 27 |
| B3 | 声明补全：类属性、实例变量、参数、装饰器、无类型依赖 | 5 | 27 → 22 |
| B4 | 未知类型收尾 | 4 | 22 → 18 |
| B5 | 覆写与设计约定（含 `typing-extensions` 声明） | 7 | 18 → 11 |
| B6 | 可疑信号定性（含缺陷修复独立提交） | 6 | 11 → 5 |
| B7 | 忽略注记收编 + 关闭行级忽略总开关 | 2 | 5 → 3 |
| B8 | 收尾：保留条目注释、治理文档、变更记录、终态测量（宪章修订另由维护者直接提交在 `dev`） | — | 3 |

排序依据与逐批规则清单见 research.md R16 与 data-model.md 批次总览。任一
规则在任一批次实测为 0 即在该批次退役。

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

无违规。本特性为存量削减型工作，不引入运行时复杂度。新增的两个开发期
工具（测量脚本、守卫用例）是规格 FR-009 / FR-010 的落地手段，其中测量脚本
在特性完成后仍服务于"检查器升级须重跑实测"的既有义务（宪章 III）。
