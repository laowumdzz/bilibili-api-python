---
description: "Task list for feature 014-basedpyright-downgrade-burndown"
---

# Tasks: 清零 Basedpyright 降档表存量

**Input**: Design documents from `/specs/014-basedpyright-downgrade-burndown/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md (实测锚定), data-model.md (实体 / 状态机 / 批次总览), contracts/type-gate-config.md (终态配置、测量与守卫契约), contracts/annotation-conventions.md (写法口径), contracts/public-api-compatibility.md (对外接口不变式), contracts/ledgers.md (台账格式), quickstart.md (验证场景)

**Tests**: 规格点名的测试只有两类，均已落入任务：守卫用例 `tests/test_offline_type_gate.py`（规格 FR-004 / FR-010 / SC-003 的可重复证据，Phase 2）与"定性为真实缺陷"的离线回归用例（规格 FR-007 / SC-005，随各缺陷修复任务交付）。不新增集成用例；离线基线为 531 通过 / 1 跳过，另加守卫用例与回归用例。

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each feature slice. 本特性的交付单元是批次（规格 FR-003 与 Key Entities"批次"），阶段按批次推进顺序排列，每个阶段对应"以该用户故事为主要交付"的批次；US1（拦截力）与 US2（批次棘轮）横跨全部批次，由下方"批次固定流程"在每批次内落地。

| 阶段 | 批次 | 用户故事 | 阶段结束时的降档条目数 |
|---|---|---|---|
| Phase 1 Setup | B0（测量口径） | — | 启动基线留存（37） |
| Phase 2 Foundational | B0（守卫 / 依赖 / 账本） | — | 37 → 35 |
| Phase 3 | B1 小规则试点 | US1（P1）🎯 MVP | 35 → 28 |
| Phase 4 | B2 地基 | US2（P1） | 28 → 27 |
| Phase 5 | B3 声明补全 + B4 未知类型收尾 + B5 覆写与设计约定 | US3（P2） | 27 → 11 |
| Phase 6 | B6 可疑信号定性 | US4（P2） | 11 → 5 |
| Phase 7 | B7 忽略注记收编 | US5（P3） | 5 → 3 |
| Phase 8 Polish | B8 收尾 | — | 终态 3 |

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- 单仓 + uv workspace：基础包 `bilibili_api/`，适配器子项目 `nonebot-adapter/nonebot/adapters/bilibili_live/`，门禁与脚本 `scripts/`，离线用例 `tests/`
- 类型检查配置为根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 两处 `[tool.basedpyright]` 节；过程台账在本特性目录的 `ledgers/` 与 `verification.md`
- 本特性不新建源码目录；新增的开发期工具只有 `scripts/type_gate_audit.py` 与 `tests/test_offline_type_gate.py`

## 批次固定流程（B1–B7 每批次必经）

依据 quickstart.md 场景 2 与 contracts/type-gate-config.md"中间态断言"。各批次的开工任务执行 S1，收尾任务执行 S4–S7。

- **S1 前测**（批次开工第一步，任何改动之前）：`uv run python scripts/type_gate_audit.py`，逐规则计数摘录写入 `specs/014-basedpyright-downgrade-burndown/verification.md` 本批次一节的"前测量"（data-model.md `MeasurementRecord.batch`、`MeasurementRecord.unit`、`MeasurementRecord.counts`、`MeasurementRecord.totals`）。
- **S2 修复**：按批次任务修复；逐处忽略与 `cast` 同步写入 `specs/014-basedpyright-downgrade-burndown/ledgers/suppressions.md`，可疑诊断的定性同步写入 `specs/014-basedpyright-downgrade-burndown/ledgers/dispositions.md`；类型修复、死代码删除、行为修复各自独立提交（规格 FR-015）。
- **S3 文档与兼容**（触及公共签名时）：`uv run --with "mypy==1.18.2" python scripts/doc_gen.py`，随后 `git status --short docs/` 只应出现本批次预期内的再生文件；对外签名快照与 B0 基线做差集（quickstart.md 场景 5），差集为空或逐条登记并对应到独立评审过的修复提交。
- **S4 后测**：再次运行审计脚本，核对中间态断言——条目数较上一批不增；目标规则合计较上一批次下降；未退役目标规则的计数不增——因签名补全而显形的被掩盖诊断（data-model.md `DiagnosticInstance.hidden_by = partial-signature`）所导致的回升除外，须在 `specs/014-basedpyright-downgrade-burndown/verification.md` 登记规则、数量与处置批次，其余回升在本批查明消除（规格 FR-009、US2 场景 3）；已退役规则恒为 0；非目标 error 级诊断为 0（签名补全新报出的 error 级诊断在本批清零，research.md R7）。
- **S5 记账并提交台账**：`verification.md` 本批次一节写全（前后测量、本批退役规则及退役前最后一次实测计数、处置与入账索引），连同两个账本先提交（contracts/ledgers.md"更新规则"）。
- **S6 成对退役**：两个检查单元均为 0 的规则，从根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 同时移除条目，并从 `tests/test_offline_type_gate.py` 的"尚未退役规则集合"删除同名条目（同一提交；data-model.md `RuleEntry.state` 由 DOWNGRADED 转 RETIRED、`RuleEntry.retired_in` 记本批次、`Batch.carry`；计划退役集合见批次总览的 `Batch.rules_targeted`）。连带归零的规则一并退役（就早不就晚）；仅一个检查单元为 0 的条目两处都保留，并在 `verification.md` 记"待另一检查单元清零"。
- **S7 门禁、拦截验证与补记**：`uv run python scripts/lint.py` 全绿；`uv run pytest -m "not integration"` 全绿且守卫探针对本批退役规则报出；负向抽测（quickstart.md 场景 4，规格 FR-010）对本批至少一条规则、在基础包与适配器两个检查单元间轮换覆盖；结果补记入 `verification.md` 并在同一批次内提交。

**全程约束**：修复手段受 `Any` / `cast` / 逐处忽略三重边界约束并入账（规格 FR-005）；公共 API 零破坏（规格 FR-008，contracts/public-api-compatibility.md）；新增写法限于 Python 3.10 可用集合（contracts/annotation-conventions.md 第 8 节）；MUST NOT 新增或放宽降档条目、MUST NOT 引入基线文件或缩小受检范围（规格 FR-004）；受版本控制的文件只做本地提交，是否推送与发起 PR 由维护者决定（AGENTS.md）。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 任何改动之前建立测量口径并留存启动基线（规格 FR-009；research.md R12）。审计脚本 MUST 先于开发依赖就位——规格基线表是加入 PyQt6 / fastapi 之前的实测，顺序颠倒则无法复现（quickstart.md 场景 1）。

- [X] T001 从 `dev` 切出功能分支并固化起点（规格 Assumptions"工作分支"）：`git switch -c 014-basedpyright-downgrade-burndown dev`；确认起点状态——`uv run basedpyright --version` 为 1.40.2、`uv run python scripts/lint.py` 全绿、`uv run pytest -m "not integration"` 为 531 通过 / 1 跳过；把本特性目录 `specs/014-basedpyright-downgrade-burndown/` 的设计产物作为分支首个提交入库；结果记入 `specs/014-basedpyright-downgrade-burndown/verification.md`（T003 建立）的"环境与起点"。
- [X] T002 新增强制全量测量脚本 `scripts/type_gate_audit.py`（contracts/type-gate-config.md"测量契约"；规格 FR-009）：逐行解析根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 的 `[tool.basedpyright]` 规则行（兼容 Python 3.10，不依赖 `tomllib`）；规则全集为启动降档表的 37 条规则名（脚本内常量）；对两个检查单元各生成 `pyproject.toml` 的同级临时副本（非默认文件名，如 `basedpyright.audit.tmp.toml`）——仍在配置节的 34 条目标规则提升为 `error`、3 条保留规则提升为 `warning`——以检查单元根目录为工作目录运行 `basedpyright --project <临时副本文件名> --outputjson`，并在 `finally` 中删除临时副本；输出逐规则计数表（规则、检查单元——base / adapter，即 data-model.md `DiagnosticInstance.unit`——数量）与三组合计（目标规则合计、保留规则合计、非目标 error 级诊断合计；data-model.md `MeasurementRecord.totals`），另提供可选的逐文件明细输出供批次内定位站点，以及可选的"关闭行级忽略总开关"口径（临时副本中 `enableTypeIgnoreComments = false`）计数，用于暴露被裸 `# type: ignore` 压制的诊断（data-model.md `MeasurementRecord.unmasked_counts`；规则级 `# pyright: ignore[…]` 不受该开关影响）；记录检查器版本与 `timeInSec`（`MeasurementRecord.checker`；`MeasurementRecord.command` 即 `uv run python scripts/type_gate_audit.py`）；退出码——测量完成为 0，命令缺失或输出不可解析为非零并给出提示；在根 `pyproject.toml` 的 `[tool.ruff.lint.per-file-ignores]` 为该脚本登记 `T201` 豁免（与既有脚本同款式），并把 `scripts/lint.py` 第 32 行注释中的"四个脚本"同步为实际数量；验收：`uv run ruff check ./scripts/` 通过，脚本运行后 `git status --short` 无临时配置残留。
- [X] T003 复现并留存启动基线（B0-start；quickstart.md 场景 1）：在未加开发依赖的当前状态运行 `uv run python scripts/type_gate_audit.py`，逐规则核对 spec.md 基线表——34 条目标规则合计基础包 12,927 / 适配器 313（`reportMissingTypeArgument` 648、`reportUnknownArgumentType` 6,557 均为两个检查单元之和），3 条保留规则单列；创建 `specs/014-basedpyright-downgrade-burndown/verification.md`（格式见 contracts/ledgers.md），写入"环境与起点"与 B0-start 测量记录；任何不一致先查明口径差异再继续。

**Checkpoint**: 审计脚本就位并复现规格基线（12,927 / 313）；退出码 0；仓库内无临时配置残留。

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 守卫（配置枚举 + 拦截探针）、账本与开发依赖是全部用户故事的共同前提（data-model.md"存储映射"）。未就位前任何退役动作都没有可重复的证据。

⚠️ CRITICAL: 用户故事任务开始前必须完成本阶段

- [X] T004 开发依赖加入 PyQt6 与 fastapi（research.md R4；规格 FR-013）：`uv add --dev PyQt6 fastapi`（根 `pyproject.toml` 的 `[dependency-groups] dev` 与 `uv.lock`），仅为可选代码路径提供类型信息；验收：`uv run python -c "import importlib.util as u; print(u.find_spec('PyQt6') is not None, u.find_spec('fastapi') is not None)"` 输出 `True True`；两者不出现在 `[project] dependencies`；`uv run python scripts/check_packaging.py` 通过；CI 无需改动（`.github/workflows/ci.yml` 的 `uv sync` 默认含 dev 组）。
- [X] T005 删除因可选依赖类型信息就位而多余的 3 处导入忽略注记（research.md R4）：`bilibili_api/tools/ivitools/__main__.py:34`、`bilibili_api/tools/ivitools/player.py:13`、`bilibili_api/tools/parser/app.py:5` 的 `# pyright: ignore[reportMissingImports]`，并改述已失真的说明注释（`player.py:12` 与 `app.py:4` 的"故抑制导入缺失检查"）；`bilibili_api/_pyinstaller/hook-bilibili_api.py:2` 的 `reportMissingModuleSource` 注记保留（PyInstaller 不引入）；验收：两个检查单元 `uv run basedpyright` 仍为 0 error / 0 warning，且未新增 `reportMissingTypeStubs`；独立提交。
- [X] T006 [P] 新增守卫用例 `tests/test_offline_type_gate.py`（contracts/type-gate-config.md"守卫用例契约"；research.md R11；规格 FR-004 / FR-010 / SC-003）：(1) 配置守卫——解析两处 `[tool.basedpyright]` 规则行，断言两处集合相等且恰好等于用例内登记的"尚未退役规则集合"常量（初值为启动时两处配置的 37 条规则名；该常量是 data-model.md `RuleEntry.state` 的状态载体，每退役一条规则从中删除一个名字，与配置改动同提交）；(2) 拦截探针——为全部 34 条目标规则各写一段最小违规片段（data-model.md `ProbeSnippet.rule`、`ProbeSnippet.snippet`、`ProbeSnippet.expect_line`、`ProbeSnippet.restored`；片段以字符串存放于用例模块、运行时写入 `tmp_path`，不落为仓库内 `.py` 文件），以检查单元根目录为工作目录、用项目真实配置配合 `--outputjson` 检查探针文件，对 `ProbeSnippet.restored` 为真的每条规则断言输出含该规则的文件、行号与规则名，基础包与适配器两个检查单元各跑一次；research.md R11 首版未命中的 4 段（`reportUntypedFunctionDecorator`、`reportPrivateLocalImportUsage`、`reportUnnecessaryCast`、`reportUninitializedInstanceVariable`）逐条校准，并确认 34 段在"目标规则强制为 error"的口径下全部命中（结果记入 `specs/014-basedpyright-downgrade-burndown/verification.md`）；(3) 杂散文件防护——仓库根与 `nonebot-adapter/` 下不存在 `pyrightconfig.json` 与审计脚本的临时配置文件名；(4) 防呆——检查器无法启动或输出不可解析时用例失败而非跳过；文件名须保持 `test_offline_` 前缀（`tests/conftest.py` 据此区分离线与集成）；提交前执行 `uv run ruff format tests/test_offline_type_gate.py` 并通过 `uv run ruff check ./tests/`；验收：`uv run pytest tests/test_offline_type_gate.py` 通过，并做一次变异验证——向任一配置节临时加入一条伪造降档条目时配置守卫失败、还原后恢复。
- [X] T007 建立台账骨架（contracts/ledgers.md；规格 FR-006 / SC-004）：创建 `specs/014-basedpyright-downgrade-burndown/ledgers/suppressions.md` 与 `specs/014-basedpyright-downgrade-burndown/ledgers/dispositions.md`。抑制与收窄账本逐条登记 T005 之后源码中的全部规则级忽略注记（预期 16 处：`bilibili_api/bangumi.py` 9、`bilibili_api/_live_danmaku.py` 4、`bilibili_api/login_v2.py:488`、`bilibili_api/tools/ivitools/player.py:583`、`bilibili_api/_pyinstaller/hook-bilibili_api.py:2`）与全部存量 `cast(` 收窄点（检索命中 91 处，逐条核对并剔除非调用命中），字段为 data-model.md `SuppressionEntry.kind`、`SuppressionEntry.location`、`SuppressionEntry.rules`、`SuppressionEntry.category`、`SuppressionEntry.basis`、`SuppressionEntry.origin`（`NarrowingEntry` 与之同表；存量一律 `origin = legacy`）；`basis` 与源码内注释一致——约 13 处 `cast` 无相邻依据注释的，读码后写明依据并在源码补一行依据注释（纯注释改动，与账本同一提交）；依据存疑的在 `basis` 栏前缀"待复核"，由 T045 清零。处置记录建立表头与空表；验收：账本条目数等于源码检索数（`# pyright: ignore` 16、`cast(` 91）。
- [X] T008 B0 成对退役（规格 FR-003 / FR-004）：运行审计脚本取 B0 后测并写入 `specs/014-basedpyright-downgrade-burndown/verification.md`，连同台账提交；对两个检查单元均为 0 的条目——预期 `reportFunctionMemberAccess`（启动时即为 0 的条目）与 `reportUntypedBaseClass`（开发依赖就位后为 0，research.md R4）——从根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 同时移除，并从 `tests/test_offline_type_gate.py` 的"尚未退役规则集合"删除同名条目（同一提交；data-model.md `RuleEntry.retired_in` = B0、`Batch.carry`）；以实测为准，连带归零者一并退役；验收：两处条目数一致（预期 37 → 35），守卫用例对两条新退役规则的探针报出，`uv run python scripts/lint.py` 全绿。
- [X] T009 B0 验收记录与基线快照：在 `specs/014-basedpyright-downgrade-burndown/verification.md` 补记 B0 节的门禁与离线测试结果行（data-model.md `Batch.evidence`）；负向抽测（quickstart.md 场景 4）——在基础包引入一处函数对象挂成员访问（`reportFunctionMemberAccess`），确认 `uv run python scripts/lint.py` 非零退出并报出文件、行号、规则名，还原后恢复全绿；记录门禁耗时（`time uv run python scripts/lint.py` 总耗时与两个检查单元的 `timeInSec`；规格 Assumptions"门禁耗时"，记录性指标）；导出对外签名基线快照（quickstart.md 场景 5；research.md R15：遍历 `bilibili_api` 全部公开可调用对象的 `inspect.signature`——参数名、种类、默认值，不含注解——与各 dataclass 的字段名集合；脚本与快照为仓库外临时工具，不入库，快照可随时从启动提交经 `git worktree` 重新导出）。

**Checkpoint**: 守卫用例与审计脚本可用；账本与源码一致；条目 37 → 35 且两处一致；门禁与离线测试（基线 + 守卫用例）全绿。

---

## Phase 3: User Story 1 - 贡献者的类型门禁恢复全额拦截 (Priority: P1) 🎯 MVP

**Goal**: 用 7 条计数小、风险低的规则（合计约 32 条诊断）走通"清零 → 两处成对退役 → 守卫常量与探针更新 → 负向抽测"的完整闭环（批次 B1）。每退役一条即独立生效；其余目标规则的退役随 Phase 4–7 的各批次完成，Phase 8 终态核对。

**Independent Test**: 任选一条本批小规则（如 `reportDeprecated`，5 处）清零并从两处配置移除后，在任一检查单元故意引入一处同类问题，`uv run python scripts/lint.py` 必须非零退出并精确报出文件行号；即使其余规则尚未处理也独立成立（spec US1）。

### Implementation for User Story 1

> 开工第一步：执行流程 S1（B1 前测）。本批每条诊断逐条定性并登记 `specs/014-basedpyright-downgrade-burndown/ledgers/dispositions.md`（data-model.md `DispositionRecord.location`、`DispositionRecord.rule`、`DispositionRecord.class`、`DispositionRecord.action`、`DispositionRecord.compat_impact`）；逐处忽略与 `cast` 登记 `specs/014-basedpyright-downgrade-burndown/ledgers/suppressions.md`。定性为真实缺陷的，修复 MUST 独立提交并附离线回归用例（规格 FR-007 / FR-015、US3 验收场景 2）。

- [X] T010 [P] [US1] 清零 `reportDeprecated`（5 处）：`bilibili_api/login_v2.py:13, 53, 311` 与 `bilibili_api/watchroom.py:11, 87` 的 `typing.Union[A, B]` 改为 `A | B`（纯注解级等价改写，contracts/public-api-compatibility.md"允许的变更"第 2 条），随之无引用的 `Union` 导入一并删除；验收：审计输出中该规则为 0。
- [X] T011 [P] [US1] 清零 `reportImplicitStringConcatenation`（13 处）：`bilibili_api/utils/credential_store_sqlite.py:115, 120, 348, 376` 与适配器 `nonebot-adapter/nonebot/adapters/bilibili_live/` 下的 `NoneBotClient.py:88`、`accounts.py:60`、`adapter.py:131, 213`、`config.py:180, 187, 231`、`scheduler.py:305, 495`；逐处定性——相邻字面量本应是一个字符串：改为显式拼接（`+`），运行时值逐字节不变（`class = redundant`）；相邻字面量本应是两个独立元素（漏逗号）：真实缺陷，独立修复提交 + 离线回归用例（`class = defect`）；验收：该规则在两个检查单元为 0。
- [X] T012 [US1] 清零 `reportInvalidCast`（6 处）与 `reportUnnecessaryCast`（1 处）：`bilibili_api/game.py:211`、`bilibili_api/utils/_api.py:470, 492`、`nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:432, 474, 581`（InvalidCast）与 `NoneBotClient.py:477`（UnnecessaryCast，`cast(Any, …)`）；优先以 `isinstance` 收窄或精确注解真修；确属"类型已在别处得到保证"的收窄按 contracts/annotation-conventions.md 第 3 节写法（不重叠时先转 `object` 再 `cast`）+ 依据注释 + 入账（`category = narrow`）；`cast(Any, …)` 一律消除；收窄在运行时实际不成立的按真实缺陷处理。
- [X] T013 [US1] 清零 `reportRedeclaration`（3 处）：`bilibili_api/live.py:138`（`credential`）、`bilibili_api/utils/_api.py:316`（`resp_data`）、`bilibili_api/video_uploader.py:306`（`__info`）——核对同名遮蔽是否丢信息：纯命名冲突的改内层局部变量名（非公共接口，`class = redundant`）；遮蔽导致外层值被意外覆盖或读取的按真实缺陷处理。
- [X] T014 [P] [US1] 定性并处置 `reportCallInDefaultInitializer`（3 处）：`bilibili_api/session.py:65`（同行两个参数）与 `bilibili_api/utils/danmaku.py:66`（`send_time: float = time.time()`）——research.md R10：默认值仅在模块导入时求值一次，之后所有调用拿到同一时间戳；先确认所在类是否 dataclass / pydantic（contracts/annotation-conventions.md 第 5 节）；定性为缺陷 → 独立修复提交：默认值改为 `None` 哨兵并在实例化时求值（dataclass 经 `__post_init__`），附离线回归用例（断言两次实例化各自取到当次时间），兼容性评估（默认值表示的变化，contracts/public-api-compatibility.md"已知雷区"）写入 `specs/014-basedpyright-downgrade-burndown/verification.md`，确属破坏性变更时以 `BREAKING CHANGE` footer 标注并单独评审；定性为有意设计 → 逐处忽略入账（`category = design`）。
- [X] T015 [P] [US1] 处置 `reportUnusedImport`（1 处）：`bilibili_api/tools/ivitools/__main__.py:34` 的 `import PyQt6` 是可用性探测导入（仅用于 try / except 判定，不引用），真修（改 `importlib.util.find_spec`）会改运行时行为，属有意设计 → 行尾 `# pyright: ignore[reportUnusedImport]` + 一行理由注释并入账（`category = design`、`origin = added`，落在启动基线已有站点上，满足 data-model.md `SuppressionEntry.origin` 约束）。
- [X] T016 [US1] B1 文档与兼容性核对（流程 S3）：`uv run --with "mypy==1.18.2" python scripts/doc_gen.py` 后 `git status --short docs/` 仅出现本批预期内的再生文件（规格 FR-012）；对外签名快照与 B0 基线做差集，差集为空或逐条登记并对应到独立评审过的修复提交；触及 pydantic 模型字段的，相关离线用例覆盖校验与实例化路径（contracts/public-api-compatibility.md"验证方式"）。
- [X] T017 [US1] B1 成对退役（流程 S4–S6；规格 FR-003 / FR-004；US1 验收场景 1–3、US2 验收场景 1–2）：后测核对中间态断言后，把两个检查单元均为 0 的规则从根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 同时移除，并从 `tests/test_offline_type_gate.py` 的"尚未退役规则集合"删除同名条目（同一提交；`RuleEntry.retired_in` = B1）——预期 7 条（条目 35 → 28），连带归零者一并退役；`reportCallInDefaultInitializer` 若因缺陷修复待评审而未清零，按规格 FR-004 留在两处配置并在 `specs/014-basedpyright-downgrade-burndown/verification.md` 登记待决。
- [X] T018 [US1] B1 验收与记账（流程 S7）：`uv run python scripts/lint.py` 全绿；`uv run pytest -m "not integration"` 全绿且守卫探针对本批退役规则报出；负向抽测至少覆盖本批一条规则且落在适配器检查单元（如 `reportUnnecessaryCast` 或适配器的隐式字符串拼接），确认非零退出并报出文件、行号、规则名；对同一条抽测违规再跑一次守卫探针，核对两者报出同一规则与位置（规格 FR-010 的门禁路径与探针路径等价）；补记 `specs/014-basedpyright-downgrade-burndown/verification.md` B1 节并核对账本与源码一致。

**Checkpoint**: 条目 35 → 28（两处一致）；9 条规则已退役且守卫探针全部报出；门禁与离线测试全绿；文档零漂移。

---

## Phase 4: User Story 2 - 维护者按批次推进，目标规则只减不增直至清零 (Priority: P1)

**Goal**: 以地基批次（B2）把"级联型大规则按根因拆批"落地：先补全请求链路的十余处源头签名，再机械补全约 650 处容器类型参数，让约 70% 的存量经级联消退（research.md R1），`reportMissingTypeArgument`（648）清零退役，连带归零的规则同批退役。批次固定流程自本批起适用于全部后续批次；US2 的终局（34 条全部退役、条目 37 → 3、逐批不增）在 Phase 7 结束时达成、Phase 8 核对。

**Independent Test**: 审计前后对照——目标规则合计较 B1 后大幅下降（规划实测这一步约 −70%）、未退役目标规则的计数较上一批次不增（被掩盖诊断显形导致的回升除外，须登记规则、数量与处置批次）、已退役规则恒为 0、两处条目数一致且不高于上一批；`uv run python scripts/lint.py` 全绿；文档零漂移；对外签名快照差集为空（spec US2）。

### Implementation for User Story 2

> 开工第一步：执行流程 S1（B2 前测）。容器类型参数的口径见 contracts/annotation-conventions.md 第 2 节（`dict` → `dict[str, Any]`、`list` → `list[Any]`、`tuple` → `tuple[Any, ...]`、`Callable` 从 `collections.abc` 导入；`Any` 经 `from typing import Any` 导入）。批量改写如借助脚本，脚本是仓库外的临时工具、不入库；列偏移 MUST 按 UTF-8 字节处理，补导入 MUST 放在模块文档字符串与 `from __future__ import annotations` 之后（同契约第 9 节；research.md R14）。下列各组文件互不重叠，可并行；括号内为 2026-12-05 实测的 `reportMissingTypeArgument` 分布。

- [X] T019 [US2] 补全请求链路源头签名（research.md R3 目标注解表；本文件 22 处容器类型参数一并补全）：`bilibili_api/utils/_api.py`（`Api.update_data` / `update_params` / `update_files` / `update_headers` 的 `**kwargs: Any`、`_prepare_request`、`request` / `request_with_cookies` / `result` 联合成员、`result_dict` / `result_list`）；同为源头的 `bilibili_api/utils/utils.py`（`get_api`：`*args: Any`、`-> dict[str, Any]`；5 处）与 `bilibili_api/utils/AsyncEvent.py`（`dispatch`：`*args: Any`、`**kwargs: Any`；9 处）；运行时零变化（仅注解）。
- [X] T020 [P] [US2] 容器类型参数 A 组：`bilibili_api/user.py`（54）、`bilibili_api/video.py`（41）、`bilibili_api/live.py`（39），共 134 处。
- [X] T021 [P] [US2] 容器类型参数 B 组：`bilibili_api/dynamic.py`（36）、`bilibili_api/bangumi.py`（26）、`bilibili_api/creative_center.py`（24）、`bilibili_api/favorite_list.py`（17），共 103 处。
- [X] T022 [P] [US2] 容器类型参数 C 组：`bilibili_api/video_uploader.py`（40）、`bilibili_api/_live_danmaku.py`（17）、`bilibili_api/session.py`（15）、`bilibili_api/note.py`（14）、`bilibili_api/rank.py`（14）、`bilibili_api/audio_uploader.py`（5），共 105 处。
- [X] T023 [P] [US2] 容器类型参数 D 组（核心工具与客户端）：`bilibili_api/utils/_session.py`（16）、`bilibili_api/clients/AioHTTPClient.py`（10）、`bilibili_api/clients/HTTPXClient.py`（9）、`bilibili_api/utils/_anti_spider.py`（8）、`bilibili_api/utils/upos.py`（7）、`bilibili_api/utils/_credential.py`、`bilibili_api/utils/_types.py`、`bilibili_api/utils/sync.py`（各 4）、`bilibili_api/utils/_wbi.py`、`bilibili_api/utils/cache_pool.py`、`bilibili_api/utils/initial_state.py`（各 3）、`bilibili_api/client.py`、`bilibili_api/utils/picture.py`（各 2）、`bilibili_api/exceptions/ResponseCodeException.py`（1），共 76 处。
- [X] T024 [P] [US2] 容器类型参数 E 组（内容与社区模块）：`bilibili_api/interactive_video.py`（11）、`bilibili_api/comment.py`（10）、`bilibili_api/video_zone.py`（10）、`bilibili_api/article.py`、`bilibili_api/audio.py`、`bilibili_api/cheese.py`、`bilibili_api/garb.py`、`bilibili_api/live_area.py`（各 9）、`bilibili_api/game.py`（8）、`bilibili_api/article_category.py`、`bilibili_api/channel_series.py`、`bilibili_api/login_v2.py`、`bilibili_api/search.py`（各 7），共 112 处。
- [X] T025 [P] [US2] 容器类型参数 F 组（其余小模块）：`bilibili_api/black_room.py`、`bilibili_api/homepage.py`、`bilibili_api/opus.py`、`bilibili_api/topic.py`（各 6）、`bilibili_api/hot.py`、`bilibili_api/watchroom.py`（各 5）、`bilibili_api/ass.py`、`bilibili_api/emoji.py`、`bilibili_api/show.py`、`bilibili_api/video_tag.py`（各 4）、`bilibili_api/manga.py`、`bilibili_api/vote.py`（各 3）、`bilibili_api/activity.py`（2）及其余单处文件，共 68 处（以审计脚本的逐文件明细为准）。
- [X] T026 [P] [US2] 容器类型参数·适配器：`nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py`（8）、`nonebot-adapter/nonebot/adapters/bilibili_live/bot.py`（6），共 14 处。
- [X] T027 [US2] 连锁真修 `bilibili_api/utils/danmaku2ass.py`（在 T019–T026 之后；research.md R7；规格边缘情形"修复引发连锁"）：签名补全后新报出的 `reportAttributeAccessIssue`（24 处，如 `comment.childNodes[0].wholeText` 需收窄到文本节点）、零星 3 条（`reportUnusedVariable`、`reportOptionalMemberAccess`、`reportArgumentType` 各 1）与 `reportFunctionMemberAccess`（9 处，函数对象挂缓存属性 `GetZoomFactor.Cached_Size` 等，即启动基线"死条目"名下被掩盖的诊断），合计约 36 条，在本批就地真修；MUST NOT 以新增降档、逐处忽略或批量 `cast` 消解新增诊断（data-model.md `DiagnosticInstance.hidden_by = partial-signature` 的实例在此显形）；连锁诊断的规则与数量登记到 `specs/014-basedpyright-downgrade-burndown/verification.md` B2 节；离线用例 `tests/test_offline_danmaku2ass.py` 的回归快照保持通过。
- [X] T028 [US2] B2 文档与兼容性核对（流程 S3；触及数百处公共签名）：`uv run --with "mypy==1.18.2" python scripts/doc_gen.py`——首次确认 doc_gen 管线能解析新注解形态（plan.md Constitution Check 之后的待确认项），`git status --short docs/` 仅出现再生文件；对外签名快照与 B0 基线做差集，差集为空或逐条登记；`uv run pytest -m "not integration"` 全绿。
- [X] T029 [US2] B2 收尾（流程 S4–S7；US2 验收场景 1–3）：后测核对中间态断言（预期 `reportMissingParameterType`、`reportUnusedCallResult`、`reportUnusedParameter` 因被掩盖的诊断显形而较上一批次回升：在 `specs/014-basedpyright-downgrade-burndown/verification.md` 登记规则、数量与处置批次，处置批次分别为 B3、B6、B6）；两个检查单元均为 0 的规则从两处配置移除并同步守卫常量（预期 `reportMissingTypeArgument`，条目 28 → 27；连带归零者一并退役）；负向抽测落在基础包检查单元；补记 `specs/014-basedpyright-downgrade-burndown/verification.md` B2 节并核对账本。

**Checkpoint**: 条目 28 → 27；类型精度类最大的一条规则退役，门禁对裸泛型恢复拦截；文档零漂移；签名快照差集为空。

---

## Phase 5: User Story 3 - 下游使用者获得准确类型提示且行为零变化 (Priority: P2)

**Goal**: 三个批次把"准确注解"补完并保持零破坏：B3 声明补全（类属性、实例变量、参数、装饰器、无类型依赖）、B4 未知类型收尾、B5 覆写与设计约定（含 `typing-extensions` 依赖声明）。结束时清零范围内的类型精度类规则（8 条，另 2 条 `Any` 规则为保留例外）与设计约定类规则（7 条）全部退役，有意设计站点以逐处忽略入账。

**Independent Test**: `uv run pytest -m "not integration"` 全绿；对外签名快照差集为空（或逐条登记并对应独立评审的修复提交）；`typing-extensions>=4.6.0` 已声明为直接依赖且 `uv lock` 解析出的运行时包集合无新增包（spec US3、SC-009）。

### B3 声明补全

> 开工第一步：执行流程 S1（B3 前测）。补类层注解前 MUST 确认类的种类（contracts/annotation-conventions.md 第 5 节；research.md R13）：普通类直接加注解；`@dataclass` 上的类常量用 `ClassVar[...]`；pydantic `BaseModel` 的注解改动须有离线测试证明校验与实例化行为不变，无法证明的不动注解并逐处忽略 + 理由入账（规格边缘情形"运行时会求值的注解"）；MUST NOT 以 `@final` 消音。括号内为 2026-12-05 实测分布；地基之后被掩盖的缺口会显形，以本批前测为准。

- [X] T030 [P] [US3] 异常体系声明补全：`bilibili_api/exceptions/_simple.py`（未注解类属性 10、缺参数类型 7）、`bilibili_api/exceptions/ResponseCodeException.py`（类属性 3）、`bilibili_api/exceptions/NetworkException.py`（2）、`bilibili_api/exceptions/ApiException.py`、`bilibili_api/exceptions/CookiesRefreshException.py`、`bilibili_api/exceptions/CredentialStoreCorruptException.py`（各 1）；改动不得触及异常面的公开行为（相关离线用例如 `tests/test_offline_exceptions_compat.py` 保持通过）。
- [X] T031 [P] [US3] `bilibili_api/bangumi.py` 类属性注解补全（42 处）与实例变量声明补全（1 处）。
- [X] T032 [P] [US3] `bilibili_api/article.py` 类属性注解补全（30 处）。
- [X] T033 [P] [US3] `bilibili_api/tools/ivitools/player.py` 类属性（28）与未初始化实例变量（29）声明补全；`bilibili_api/tools/ivitools/download.py` 未标返回值类型的函数装饰器（`download.py:18–42`，7 处）补返回类型注解。
- [X] T034 [P] [US3] `bilibili_api/utils/danmaku.py` 类属性（20）、`bilibili_api/session.py` 类属性（7）与未初始化实例变量（10）、`bilibili_api/_live_danmaku.py` 类属性（15）与实例变量（1）及未标返回值类型的函数装饰器（`_live_danmaku.py:618, 645`）、`bilibili_api/utils/geetest.py` 类属性（15）与实例变量（2）声明补全。
- [X] T035 [P] [US3] 基础包其余模块的类属性与实例变量长尾（约 59 处；`bilibili_api/video_uploader.py`、`bilibili_api/channel_series.py`、`bilibili_api/login_v2.py`、`bilibili_api/_video_monitor.py`、`bilibili_api/interactive_video.py` 等，不含 T030–T034 已覆盖的文件），以审计脚本的逐文件明细为准。
- [X] T036 [P] [US3] 适配器声明补全：`nonebot-adapter/nonebot/adapters/bilibili_live/scheduler.py`（类属性 10）、`accounts.py`（3）、`config.py`（2）、`exception.py`（2）。
- [X] T037 [US3] 无类型信息的第三方库最小包装（在 T034 之后；research.md R5；contracts/annotation-conventions.md 第 6 节）：brotli（`bilibili_api/_live_danmaku.py:10`、`nonebot-adapter/nonebot/adapters/bilibili_live/packet.py:21`）、`qrcode_terminal`（`bilibili_api/login_v2.py:18`）、`apscheduler.schedulers.asyncio`（`bilibili_api/session.py:17`）——导入行 `# pyright: ignore[reportMissingTypeStubs]` + 一行理由并入账（`category = third-party`、`origin = added`），使用点引入带返回类型的最小包装（必要时配最小 `Protocol` 加单点 `cast` 并入账），避免未知类型向调用方扩散；不得以排除文件或手写桩目录替代（research.md R5 的备选已否）。
- [X] T038 [US3] 参数类型注解补全（`reportMissingParameterType`；地基后实测约 240 处；在 T030–T037 之后串行以避免同文件冲突）：热点为 `bilibili_api/ass.py`、`bilibili_api/utils/BytesReader.py`、`bilibili_api/utils/utils.py`、`bilibili_api/tools/ivitools/player.py`、`bilibili_api/tools/ivitools/download.py`、`bilibili_api/clients/AioHTTPClient.py`、`bilibili_api/clients/HTTPXClient.py`、`bilibili_api/login_v2.py` 等，以审计明细为准；按 contracts/annotation-conventions.md 第 1 节判定顺序写明类型——库自有类型优先，开放 JSON 数据才用 `Any`，回调签名占位按第 6 节逐处忽略入账。
- [X] T039 [US3] B3 收尾（流程 S3–S7）：文档再生与签名快照对比（触及公共签名）；退役 `reportUninitializedInstanceVariable`、`reportUnannotatedClassAttribute`、`reportMissingParameterType`、`reportUntypedFunctionDecorator`、`reportMissingTypeStubs`（预期 5 条，条目 27 → 22；连带归零者一并退役）；负向抽测在适配器检查单元至少覆盖一条（如 `reportMissingTypeStubs`）；记账到 `specs/014-basedpyright-downgrade-burndown/verification.md` B3 节。

### B4 未知类型收尾

> 开工第一步：执行流程 S1（B4 前测）。规划实测地基之后未知类型类残余约 950 条（research.md R1），下列热点为副本实验的分布，以本批前测为准，可按实测重新分组但 MUST NOT 缩小范围；先修被多方调用的源头函数（`bilibili_api/utils/utils.py`、`bilibili_api/utils/_danmaku_parse.py`、`bilibili_api/utils/AsyncEvent.py` 等），每完成一组重跑审计，连带消退的站点不单独处理；修复需要改动他组文件时，先完成该文件所属任务再串行。本批的"均为 0"以常规口径（行级忽略总开关仍开启）为准，不含被裸 `# type: ignore` 压制的隐藏诊断（规划实测约 38 条未知类型类）——那部分在 B7 收编时真修；本批收尾用审计脚本的可选口径测出并登记，作为 B7 的输入。

- [X] T040 [P] [US3] 适配器 `nonebot-adapter/nonebot/adapters/bilibili_live/event.py` 未知类型热点（规划实测约 132 条：未知实参类型 63、未知成员类型 22、未知变量类型 47）。
- [X] T041 [P] [US3] `bilibili_api/article.py`（约 144 条）、`bilibili_api/opus.py`（约 28 条）、`bilibili_api/note.py` 的未知类型残余。
- [X] T042 [P] [US3] 弹幕链路未知类型残余：`bilibili_api/utils/danmaku2ass.py`（约 67 条）、`bilibili_api/_live_danmaku.py`（约 66 条）、`bilibili_api/utils/_danmaku_parse.py`（约 28 条）；`tests/test_offline_danmaku2ass.py` 回归快照保持通过。
- [X] T043 [P] [US3] `bilibili_api/dynamic.py`（约 63 条）、`bilibili_api/utils/utils.py`（约 44 条）、`bilibili_api/utils/geetest.py`（约 33 条）的未知类型残余。
- [X] T044 [US3] 未知类型长尾清零（在 T040–T043 之后）：其余文件按审计脚本的逐文件明细逐处修复，直至 `reportUnknownArgumentType`、`reportUnknownMemberType`、`reportUnknownVariableType`、`reportUnknownParameterType` 在两个检查单元均为 0；`Any` ONLY 承接开放 JSON 数据（contracts/annotation-conventions.md 第 1 节），MUST NOT 以 `Any` 替代可写明的库自有类型。
- [X] T045 [US3] 存量 `cast` 收窄点复核（`specs/014-basedpyright-downgrade-burndown/ledgers/suppressions.md` 中 `origin = legacy` 的 `cast` 行，约 91 处）：清除 T007 标记的"待复核"——仍有必要且依据成立的保留（就地依据注释齐备）；已无必要的删除（`reportUnnecessaryCast` 已在 B1 恢复拦截）；属批量消音的改为精确注解或 `isinstance` 收窄；账本随源码同步增删。
- [X] T046 [US3] B4 收尾（流程 S3–S7）：以审计脚本可选口径（关闭行级忽略总开关）测一次被裸注记压制的目标规则存量并登记到 B4 节，作为 B7 的输入；退役四条未知类型规则（预期 4 条，条目 22 → 18；连带归零者一并退役）；文档再生与签名快照对比；负向抽测落在基础包检查单元；记账到 `specs/014-basedpyright-downgrade-burndown/verification.md` B4 节。

### B5 覆写与设计约定

> 开工第一步：执行流程 S1（B5 前测）。有意设计站点指"启动时即存在、经确认属有意设计、且真修会改变运行时行为或公共接口"的站点（规格 FR-005、US3 验收场景 3）；能以纯类型手段真修的一律真修，MUST NOT 为图省事归入此类。

- [X] T047 [US3] 声明 `typing-extensions>=4.6.0` 为直接依赖（规格 FR-013、US3 验收场景 4、SC-009；research.md R6；独立提交）：根 `pyproject.toml` 执行 `uv add "typing-extensions>=4.6.0"`；`nonebot-adapter/setup.py` 的 `install_requires` 同步追加（适配器直接导入）；基础包已有两处直接导入而未声明（`bilibili_api/utils/credential_store.py:7`、`bilibili_api/utils/credential_store_sqlite.py:26` 的 `Self`），本提交一并补全；验收：`uv lock` 后运行时包集合较启动基线无新增包（`typing-extensions` 4.16.0 已在传递依赖中），`uv run python scripts/check_packaging.py` 通过，`CHANGELOGS/UNRELEASED.md` 记入该声明。
- [X] T048 [P] [US3] `@override` 补标·主体（research.md R6；contracts/annotation-conventions.md 第 4 节）：`bilibili_api/article.py`（50）、`bilibili_api/bangumi.py`（16）、`bilibili_api/clients/AioHTTPClient.py`（15）、`bilibili_api/clients/HTTPXClient.py`（15）、`nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py`（15）——统一 `from typing_extensions import override`（ruff 归入第三方导入块；本地同名垫片与 `typing.override` 均不可用）。
- [X] T049 [P] [US3] `@override` 补标·长尾：其余 18 个文件 40 处（`bilibili_api/interactive_video.py` 6、`bilibili_api/note.py` 5、`bilibili_api/tools/ivitools/player.py` 4、`bilibili_api/utils/credential_store_sqlite.py` 4、`bilibili_api/utils/geetest.py` 3、`bilibili_api/watchroom.py` 3 等，以审计明细为准）。
- [X] T050 [US3] 处置 `reportMissingSuperCall`（32 处；在 T048–T049 之后，`article.py` / `note.py` / `utils/geetest.py` 同文件）：`bilibili_api/article.py` 25 处（684–1404 行；基类 `Node.__init__` 函数体仅文档字符串——补调 `super().__init__()` 属行为中性真修，逐处核对）、`bilibili_api/note.py:421, 453, 473`、`bilibili_api/utils/geetest.py:72`、`nonebot-adapter/nonebot/adapters/bilibili_live/bot.py:339`、`nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:40, 67`——逐处核对基类构造逻辑：无逻辑者补调；有逻辑且有意不调者逐处忽略 + 理由入账（`category = design`、`origin = added`）。
- [X] T051 [P] [US3] 处置 `reportSelfClsParameterName`（23 处；在 T048–T050 之后，与 T052 / T053 并行）：`bilibili_api/_video_appeal.py` 实例方法首参命名为 `cls`——改名属公共签名变更（contracts/public-api-compatibility.md"已知雷区"），保留原名，逐处 `# pyright: ignore[reportSelfClsParameterName]` + 理由入账（`category = design`、`origin = added`）。
- [X] T052 [P] [US3] 处置 `reportPrivateUsage`（14 处）与 `reportPrivateLocalImportUsage`（4 处；在 T049–T050 之后，`note.py` 同文件；与 T051 / T053 并行）：`bilibili_api/_video_download.py:221–224, 396–399`（`VideoQuality._8K` 等带下划线前缀的公开枚举成员——上游命名存量，保留原名并逐处忽略入账，`category = design`）；`bilibili_api/audio_uploader.py:798`、`bilibili_api/dynamic.py:180`、`bilibili_api/note.py:40`（模块外使用 `_to_biliapifile`）、`bilibili_api/utils/_api.py:19–20`（导入 `_enc_dm` / `_enc_sign`）、`nonebot-adapter/nonebot/adapters/bilibili_live/adapter.py:479`（`_handle_event`）、`bilibili_api/utils/parse_link.py`（私有本地导入 4 处）——库内自有的私有符号优先真修（提供非私有别名或公开辅助函数，零运行时行为变化），真修会改变公共接口的逐处忽略 + 理由入账；`_enc_dm` / `_enc_sign` 先查清被判未使用的原因（research.md R10），查证结论登记 `specs/014-basedpyright-downgrade-burndown/ledgers/dispositions.md` 供 T055 使用。
- [X] T053 [P] [US3] 适配器设计约定站点（在 T049–T050 之后，同改 `bot.py` / `exception.py`；与 T051 / T052 并行）：`reportUnsafeMultipleInheritance`（`nonebot-adapter/nonebot/adapters/bilibili_live/exception.py:57, 61, 80`，适配器异常层次的多继承）与 `reportImplicitAbstractClass`（`nonebot-adapter/nonebot/adapters/bilibili_live/bot.py:68`，`Bot` 未实现抽象方法 `send`）——规格 US3 验收场景 3 与边缘情形"有意设计站点"：逐处 `# pyright: ignore[…]` + 理由入账（`category = design`、`origin = added`）；MUST NOT 以补 `ABC` 改 MRO 等改变运行时行为的手段消音。
- [X] T054 [US3] B5 收尾（流程 S4–S7）：退役 `reportImplicitOverride`、`reportMissingSuperCall`、`reportSelfClsParameterName`、`reportPrivateUsage`、`reportPrivateLocalImportUsage`、`reportUnsafeMultipleInheritance`、`reportImplicitAbstractClass`（预期 7 条，条目 18 → 11；连带归零者一并退役）；负向抽测在两个检查单元各覆盖一条（如基础包 `reportImplicitOverride`、适配器 `reportUnsafeMultipleInheritance`）；记账到 `specs/014-basedpyright-downgrade-burndown/verification.md` B5 节；离线测试全绿。

**Checkpoint**: 条目 18 → 11；清零范围内的类型精度类 8 条与设计约定类 7 条规则全部退役（累计 26 条）；`typing-extensions` 直接依赖声明入库且安装集合不变；离线测试全绿。

---

## Phase 6: User Story 4 - 修复中暴露的真实缺陷得到独立修复 (Priority: P2)

**Goal**: 对"代码行为可疑"的六条规则（地基后合计约 263 条）逐条定性并记录处置：真实缺陷独立修复 + 回归用例、冗余以零行为变化消除信号、私有死代码独立提交删除、有意设计逐处忽略入账（规格 FR-007）。

**Independent Test**: 抽取 `specs/014-basedpyright-downgrade-burndown/ledgers/dispositions.md` 中 `class = defect` 的条目，逐条核对存在独立的修复提交与离线回归用例；抽取 `class = redundant` 的条目，核对改动未触及可观测的运行时行为；`class = dead-private` 的条目各自对应独立的删除提交（spec US4）。

### Implementation for User Story 4

> 开工第一步：执行流程 S1（B6 前测）。下列四条修复任务的文件互有重叠，按编号串行。计数为地基之后副本实验的实测分布，以本批前测为准。

- [X] T055 [US4] 处置 `reportUnusedFunction`（5 处；US4 验收场景 4–5）：`bilibili_api/interactive_video.py:1071`（`var2dict` 重复定义，无调用）、`bilibili_api/user.py:265`（`__get_self_info`）、`bilibili_api/utils/_anti_spider.py:145`（`gen_b_lsid`）——删除前以全仓检索确认未被 `__all__` 或公共路径导出且无任何引用，随后各自独立提交删除（`class = dead-private`，不留忽略注记）；`bilibili_api/utils/_anti_spider.py:439`（`_enc_dm`）、`bilibili_api/utils/_anti_spider.py:461`（`_enc_sign`）——沿用 T052 的查证结论：属工具限制的逐处忽略 + 理由入账（`category = third-party`）。
- [X] T056 [US4] 处置 `reportUnusedParameter`（地基后约 19 处）：回调 / Qt 覆写签名要求的占位参数 12 处（`bilibili_api/tools/ivitools/download.py:19–43`、`bilibili_api/tools/ivitools/player.py:391, 622`、`bilibili_api/_live_danmaku.py:620, 647`）保留并逐处忽略入账（`class = design`，与 contracts/ledgers.md 的示例一致）；公开函数上被忽略的参数 5 处（`bilibili_api/user.py:288` 的 `pn` / `ps`、`bilibili_api/utils/_api.py:503` 的 `intro`、`bilibili_api/utils/parse_link.py:434` 的 `credential`、`bilibili_api/utils/parse_link.py:734` 的 `url`）逐条定性——参数本应生效的按真实缺陷独立修复 + 回归用例（`class = defect`），为签名兼容而有意保留的逐处忽略入账（`class = signature-compat`）；私有方法上的 2 处（`bilibili_api/utils/_wbi.py:165` 的 `orig`、`bilibili_api/utils/geetest.py:240` 的 `content_type`）无签名约束，删除该参数并同步全部调用点。
- [X] T057 [US4] 处置 `reportUnusedCallResult`（地基后约 177 处 / 36 文件；`bilibili_api/article.py` 31、`bilibili_api/utils/_danmaku_parse.py` 17、`bilibili_api/tools/ivitools/player.py` 14、`bilibili_api/utils/danmaku2ass.py` 14、`bilibili_api/dynamic.py` 11、`bilibili_api/ass.py` 10、`bilibili_api/utils/credential_store_sqlite.py` 10、`nonebot-adapter/nonebot/adapters/bilibili_live/adapter.py` 7、`nonebot-adapter/nonebot/adapters/bilibili_live/scheduler.py` 7 等）：逐条三分——返回值本应被使用的按真实缺陷独立修复 + 回归用例（`class = defect`）；有意丢弃的以 `_ = f()` 显式表达或校正被调方的返回注解并说明（`class = redundant`）；因返回注解不准导致的先校正注解（`class = annotation`）。
- [X] T058 [US4] 处置 `reportUnnecessaryComparison`（约 28 处）、`reportUnnecessaryIsInstance`（约 19 处）、`reportUnreachable`（约 15 处）：逐条定性——恒假条件、不可达代码、被类型声明否定的检查可能隐藏真实缺陷，先判断分支意图：确属缺陷的独立修复 + 回归用例（`class = defect`）；防御性判断（注解声明非可选、代码却检查 `is not None`）MUST NOT 直接删检查（调用方可能传 `None`），应校正注解为 `| None` 或保留并说明（research.md R10；`class = annotation` / `redundant`）；冗余判断与不可达代码以零行为变化的方式消除信号。
- [X] T059 [US4] B6 收尾（流程 S4–S7）：缺陷修复、死代码删除、类型修复各自独立提交，`specs/014-basedpyright-downgrade-burndown/verification.md` B6 节引用各修复提交（data-model.md `Batch.real_bugs`）；退役 `reportUnusedCallResult`、`reportUnnecessaryComparison`、`reportUnnecessaryIsInstance`、`reportUnreachable`、`reportUnusedParameter`、`reportUnusedFunction`（预期 6 条，条目 11 → 5；连带归零者一并退役）；负向抽测；记账；离线测试全绿（基线 + 守卫用例 + 新增回归用例）。

**Checkpoint**: 条目 11 → 5；每条可疑诊断在处置记录中有定性；缺陷均有独立修复提交与离线回归用例。

---

## Phase 7: User Story 5 - 忽略注记收编，抑制可追溯 (Priority: P3)

**Goal**: 源码中 114 处不带规则名的行级忽略注记与 2 处 mypy 规则名注记逐处收编：仍在压制诊断的转为 `# pyright: ignore[规则, …]` + 理由并入账，已无诊断的删除；随后关闭行级忽略总开关并退役两条忽略注记规则（批次 B7；research.md R8）。

**Independent Test**: `grep -rnE "#\s*type:\s*ignore" bilibili_api nonebot-adapter/nonebot` 命中 0；逐处核对保留的规则级注记均附理由，且规则集合不大于收编前该行实际被压制的规则集合；`enableTypeIgnoreComments = false` 后两个检查单元 `uv run basedpyright` 为 0 error / 0 warning；守卫探针对两条忽略注记规则报出（spec US5、SC-007）。

### Implementation for User Story 5

> 开工第一步：执行流程 S1（B7 前测）。收编必须在其余目标规则全部退役之后进行（本阶段起点即满足），否则后续退役的规则会在这些行上新报出诊断，而规格禁止把它们追加进既有注记（research.md R8）。各文件组互不重叠，可并行。逐处规则：先判断能否以纯类型手段真修，能则真修；只有"真修会改变运行时行为或公共接口的有意设计站点"（`category = design`）与"第三方类型信息缺失或工具限制站点"（`category = third-party`）才转为 `# pyright: ignore[规则, …]` + 一行理由并入账（`origin = converted`；规则集合等于收编前清单记录，不得更大——data-model.md `SuppressionEntry.origin` 约束）；所在行已无诊断的删除注记；清单中属目标规则的诊断（规划实测约 38 条未知类型类，B4 收尾已登记）与清单之外新报出的诊断 MUST 真修，MUST NOT 追加进注记（规格边缘情形"裸忽略注记下的隐藏诊断"）。

- [X] T060 [US5] 生成收编前清单（quickstart.md 场景 6 步骤 1）：在仓库外副本中去掉全部 116 处 `# type: ignore` 形态注记后按审计口径测量（逐规则计数可直接取审计脚本关闭行级忽略总开关的可选口径），再按行归集"该行当时实际被压制的规则"（data-model.md `DiagnosticInstance.hidden_by = bare-ignore` 的实例在此显形；规划实测 37 处仍在压制、合计 86 条诊断），清单写入 `specs/014-basedpyright-downgrade-burndown/verification.md` B7 节。
- [X] T061 [P] [US5] 收编 `bilibili_api/utils/parse_link.py`（46 处）。
- [X] T062 [P] [US5] 收编 `bilibili_api/article.py`（17 处）与 `bilibili_api/interactive_video.py`（11 处）。
- [X] T063 [P] [US5] 收编 `bilibili_api/ass.py`（8 处）、`bilibili_api/utils/geetest.py`（7 处）、`bilibili_api/video_uploader.py`（6 处）、`bilibili_api/session.py`（6 处）。
- [X] T064 [P] [US5] 收编长尾 15 处：`bilibili_api/utils/upos.py`（2）、`bilibili_api/tools/ivitools/player.py`（2）、`bilibili_api/login_v2.py`（2）、`bilibili_api/_live_danmaku.py`（2）、`bilibili_api/video.py`、`bilibili_api/utils/danmaku2ass.py`、`bilibili_api/live.py`、`bilibili_api/channel_series.py`、`bilibili_api/_video_monitor.py`（各 1），以及 2 处 mypy 规则名注记 `bilibili_api/utils/credential_store.py:25`（`# type: ignore[return-value]`）与 `bilibili_api/utils/cache_pool.py:161`（`# type: ignore[attr-defined]`）。
- [X] T065 [US5] 关闭行级忽略总开关（规格 FR-011；US5 验收场景 3）：确认 `grep -rnE "#\s*type:\s*ignore" bilibili_api nonebot-adapter/nonebot` 命中 0 后，把根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 的 `enableTypeIgnoreComments` 置为 `false`，并改述两处配置节中"承接存量裸 `# type: ignore`"的说明注释（对齐 contracts/type-gate-config.md"终态配置"）；开关关闭后 `# type: ignore[…]` 形态完全失效（research.md R8）；验收：两个检查单元 `uv run basedpyright` 均为 0 error / 0 warning。
- [X] T066 [US5] B7 收尾（流程 S4–S7；US5 验收场景 1–3）：退役 `reportIgnoreCommentWithoutRule` 与 `reportUnnecessaryTypeIgnoreComment`（预期 2 条，条目 5 → 3），此时 `tests/test_offline_type_gate.py` 的"尚未退役规则集合"恰为 3 条保留规则；负向抽测——在受检源码写入一处裸 `# type: ignore`，确认 `uv run python scripts/lint.py` 非零退出并报出 `reportIgnoreCommentWithoutRule`，还原后恢复；账本与源码一致核对（`# pyright: ignore` 出现次数等于账本 `suppress` 行数、`cast(` 出现次数等于 `cast` 行数）；以审计脚本复核被裸注记压制的存量为 0（开关已关闭，常规口径即真实存量）；记账到 `specs/014-basedpyright-downgrade-burndown/verification.md` B7 节；B7 合入 `dev` 的同一维护动作内，由维护者完成 T069（宪章修订，直接提交在 `dev`）。

**Checkpoint**: 裸行级忽略注记 0 处；`enableTypeIgnoreComments = false`；条目 5 → 3；两个检查单元 0 error / 0 warning。B7 合入 `dev` 前，维护者须完成 T069（宪章修订，直接提交在 `dev`）。

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: 保留条目与治理文档同步到终态、变更记录、终态测量与核对表（批次 B8；规格 FR-001 / FR-012 / FR-014）。其中 T069 是维护者任务：宪章修订直接提交在 `dev`，不在功能分支序列内。

- [X] T067 刷新保留条目注释并改述两处配置节（规格 FR-001；data-model.md `RetainedException`、`RuleEntry.reason`）：以审计脚本终态输出填写根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 中 `reportAny`、`reportExplicitAny`、`reportImportCycles` 三行行尾注释的终态实测计数与理由；两处配置节的分组注释改述为终态（根配置中"较轻规则降 hint"与"个别放宽"两组清单的说明，现位于第 196–201、231 行，及适配器配置的对应注释，现位于第 46、76 行），对齐 contracts/type-gate-config.md"终态配置"；逐条核对"配置不变式"6 条（两处逐条一致、受检范围与排除项不变、无文件级严格度注释、无基线文件、检查器版本仍为 1.40.2）。
- [X] T068 [P] 改述 `AGENTS.md`（规格 FR-012；research.md R17）："常驻命令"段登记 `uv run python scripts/type_gate_audit.py`（强制全量测量；检查器升级须重跑并复核保留条目）；"编码规范"中"类型检查零容忍"条目改述降档表现状（仅余 3 条明示例外：两条 `Any` 规则与 `reportImportCycles`；行级忽略总开关已关闭，忽略注记的唯一形态为 `# pyright: ignore[规则]` + 理由）；零容忍语义不变。
- [X] T069 修订项目宪章 `.specify/memory/constitution.md` 原则 III（规格 FR-012；**维护者任务，不在功能分支上执行**——按宪章"开发工作流"第 1 条，宪章修订 MUST 直接提交在 `dev`：独立提交且只含宪章文件，提交信息形如 `docs: amend constitution to vX.Y.Z ...`，评审期的 Sync Impact Report 须在提交前移除，修订程序与版本策略见宪章 Governance；时点不晚于 B7（T065 关闭行级忽略总开关）合入 `dev`，避免合入后宪章原文与配置不符；实现代理只把修订文案与版本定级建议写入 `specs/014-basedpyright-downgrade-burndown/verification.md`，不在功能分支上提交宪章）：现文"`enableTypeIgnoreComments = true` 承接存量裸 `# type: ignore` 的行级抑制语义"在开关关闭后失真，改述为"行级忽略注记已全部收编为规则级 `# pyright: ignore[…]`，`enableTypeIgnoreComments = false`"；降档表述同步为"仅余 3 条明示例外、只减不增"；MUST NOT 改变零容忍语义；版本按语义化策略定级（措辞同步预计为 PATCH）。
- [X] T070 [P] 变更记录：`CHANGELOGS/UNRELEASED.md` 新增本特性条目（规格 FR-014；措辞对齐既有条目风格）：降档表 37 → 3、34 条规则恢复默认严重度、13,240 条被压制诊断清零；新增 `scripts/type_gate_audit.py` 与 `tests/test_offline_type_gate.py`；开发依赖 PyQt6 / fastapi 与 `typing-extensions` 直接依赖声明；忽略注记收编并关闭行级忽略总开关；缺陷修复清单（引用各独立提交）；宪章修订；运行时行为与 `BILIBILI_API_VERSION` 不变（纯类型修复不改版本）。
- [X] T071 终态测量与终态核对表（规格 FR-002、SC-001 / SC-002 / SC-003 / SC-004 / SC-005 / SC-006 / SC-007 / SC-008 / SC-009；contracts/type-gate-config.md"终态断言"6 条）：`uv run python scripts/type_gate_audit.py`——34 条目标规则在两个检查单元均为 0、非目标 error 级诊断为 0、3 条保留规则终态计数单列；两个检查单元 `uv run basedpyright` 为 0 error / 0 warning；`tests/test_offline_type_gate.py` 的"尚未退役规则集合"恰为 3 条保留规则；运行时安装集合对比（`uv lock` 解析结果较启动基线无新增包，仅 `typing-extensions` 由传递依赖变为直接依赖声明）；`git status --short` 无基线文件与临时配置；在 `specs/014-basedpyright-downgrade-burndown/verification.md` 文末完成"终态核对表"（配置不变式 6 条、终态断言 6 条逐项勾选，附三条保留条目的终态计数）。
- [X] T072 终态耗时记录（规格 Assumptions"门禁耗时"；quickstart.md 场景 7）：`time uv run python scripts/lint.py` 总耗时与两个检查单元的 `timeInSec`，对比 B0 记录写入 `specs/014-basedpyright-downgrade-burndown/verification.md`；显著劣化须附说明（记录性指标，非硬门槛）。
- [X] T073 按 `specs/014-basedpyright-downgrade-burndown/quickstart.md` 场景 2–7 逐节执行终态验证并回填结果（场景 1 的基线复现以 B0 留存记录为证）；`uv run pytest -m "not integration"` 全绿。

**Checkpoint**: 两处配置各恰 3 条明示例外；终态核对表 12 项全部勾选；治理文档、变更记录与源码一致。

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 无依赖；T002 → T003 串行，且 MUST 先于 T004（规格基线是加入开发依赖之前的实测）。
- **Foundational (Phase 2)**: 依赖 Phase 1；T004 → T005 → T007 → T008 → T009 串行；T006 只依赖 T002，可与 T004–T005 并行。
- **US1 (Phase 3)**: 依赖 Phase 2；T010 / T011 / T014 / T015 互不重叠可并行；T012 在 T011 之后（同改适配器 `NoneBotClient.py`）；T013 在 T012 之后（同改 `bilibili_api/utils/_api.py`）；T016 → T017 → T018 顺序收尾。
- **US2 (Phase 4)**: 依赖 Phase 3；T019 先行（源头签名决定其余组的新报出诊断）；T020–T026 并行；T027 在 T019–T026 之后；T028 → T029 顺序收尾。
- **US3 (Phase 5)**: 依赖 Phase 4；B3：T030–T036 并行，T037 在 T034 之后，T038 在 T030–T037 之后，T039 收尾；B4：T040–T043 并行，T044 → T045 → T046；B5：T047 先行，T048 / T049 并行，随后 T050（与 T048 / T049 同改 `article.py` / `note.py` / `utils/geetest.py`）；T051 / T052 / T053 在 T048–T050 之后并行（三者文件互不重叠；T052 与 T049 / T050 同改 `note.py`，T053 与 T050 同改适配器 `bot.py` / `exception.py`），T054 收尾。B3 → B4 → B5 不可交换（research.md R16）。
- **US4 (Phase 6)**: 依赖 Phase 5；T055 → T056 → T057 → T058 → T059 串行（文件互有重叠）。
- **US5 (Phase 7)**: 依赖 Phase 6（其余目标规则须已退役，research.md R8）；T060 → T061–T064 并行 → T065 → T066。
- **Polish (Phase 8)**: 依赖全部用户故事完成；T067 → T068 / T070（不同文件，可并行）→ T071 → T072 → T073（三者依次写入同一份验收记录或依赖其结果，串行）。T069 不在这条功能分支序列内：由维护者直接提交在 `dev`，时点不晚于 B7 合入 `dev`。

### User Story Dependencies

- **US1（P1，核心）**: 机制（守卫用例 + 配置枚举）在 Phase 2 建立，闭环在 B1 验证；34 条的全部退役依赖 Phase 4–7 的各批次，Phase 8 终态核对。
- **US2（P1）**: 批次固定流程在 B1 首次运转、在 B2 承受级联消退的检验，此后每批次重复；终局（条目 37 → 3、逐批不增）在 Phase 7 结束时达成。
- **US3（P2）**: 依赖 B2 地基（research.md R16：地基完成后被掩盖的声明缺口才全部显形）；三批次内部不可交换。
- **US4（P2）**: 排在地基之后——可疑信号的数量随源头修复自然下降（research.md R16）；T055 依赖 T052 的查证结论。
- **US5（P3）**: 必须最后进行（research.md R8）。

### Parallel Opportunities

- T006（守卫用例）与 T004–T005（开发依赖、忽略注记删除）——不同文件
- T010 / T011 / T014 / T015（B1 小规则，不同文件）
- T020–T026（B2 七组容器类型参数，互不重叠的文件组）
- T030–T036（B3 声明补全，互不重叠的文件组）；T040–T043（B4 未知类型热点，互不重叠的文件组）
- T048 / T049（B5 `@override` 主体与长尾）；T051 / T052 / T053（B5 设计约定站点，均在 T048–T050 之后）
- T061–T064（B7 忽略注记收编，不同文件）
- T068 / T070（治理文档、变更记录——各自独立提交）；宪章修订 T069 由维护者直接提交在 `dev`，不在并行组内

### Commit 粒度（规格 FR-015；宪章 V"一个提交只做一件事"）

| 改动 | 提交形态 |
|---|---|
| 设计产物入库 | `docs(spec): ...` |
| 审计脚本（含其 `T201` 豁免登记） | `chore(scripts): ...` |
| 守卫用例 | `test: ...` |
| 开发依赖 / 直接依赖声明 | `build(deps): ...`（各自独立提交） |
| 类型修复（按批次分组） | `refactor(types): ...` |
| 文档再生 | `docs: ...` |
| 行为修复（含回归用例） | `fix(<scope>): ...`（独立提交，与类型修复分开） |
| 死代码删除 | `refactor(<scope>): ...`（每个符号独立提交） |
| 台账与验收记录 | `docs(spec): ...`（先于同批次的条目移除提交） |
| 条目移除（两处配置 + 守卫常量） | `build(types): ...` |
| 治理文档 / 宪章 / 变更记录 | `docs: ...`（宪章修订独立提交且只含宪章文件，由维护者直接提交在 `dev`） |

---

## Parallel Example: 地基批次

```text
# Phase 4（B2 地基）：T019 完成后，七组容器类型参数互不重叠，可并行推进：
Task: "容器类型参数 A 组：user.py / video.py / live.py（T020）"
Task: "容器类型参数 B 组：dynamic.py / bangumi.py / creative_center.py / favorite_list.py（T021）"
Task: "容器类型参数 C 组：video_uploader.py / _live_danmaku.py / session.py / note.py / rank.py / audio_uploader.py（T022）"
Task: "容器类型参数 D 组：核心工具与客户端（T023）"
Task: "容器类型参数 E 组：内容与社区模块（T024）"
Task: "容器类型参数 F 组：其余小模块（T025）"
Task: "容器类型参数·适配器（T026）"
# 全部组完成后串行：T027（danmaku2ass 连锁真修）→ T028（文档再生与签名快照）→ T029（收尾）

# Phase 7（B7 收编）：T060 清单完成后，四组文件并行：
Task: "收编 parse_link.py（T061）"
Task: "收编 article.py / interactive_video.py（T062）"
Task: "收编 ass.py / utils/geetest.py / video_uploader.py / session.py（T063）"
Task: "收编长尾 15 处（T064）"
```

---

## Implementation Strategy

### MVP First（Phase 1–3）

1. Phase 1：审计脚本就位，启动基线留存（复现 12,927 / 313）
2. Phase 2：守卫用例、账本、开发依赖就位；条目 37 → 35
3. Phase 3：B1 小规则闭环；条目 35 → 28
4. **STOP and VALIDATE**: 负向注入被拦截、守卫探针报出、门禁与离线测试全绿、文档零漂移——即使在此停下，仓库也处于"门禁绿 + 降档表比启动少 9 条"的合法状态（规格 Assumptions"范围"）

### Incremental Delivery

1. Phase 4（B2）→ 条目 27：类型精度类最大的一条规则退役
2. Phase 5（B3–B5）→ 条目 11：清零范围内的类型精度类与设计约定类规则全部退役
3. Phase 6（B6）→ 条目 5：可疑信号逐条定性，缺陷独立修复
4. Phase 7（B7）→ 条目 3：忽略注记收编，只剩 3 条明示例外
5. Phase 8：终态核对与治理文档同步

### 风险提示（实现时注意）

- 全部修复 MUST 落在 `Any` / `cast` / 逐处忽略三重边界内（规格 FR-005）；出现必须改运行时行为才能修复的诊断时，行为修复拆独立提交并单独评审，不得与类型修复混在同一提交。
- 基线是下界（research.md R7 / R8）：签名补全会让被掩盖的诊断显形，每批次 MUST 重新测量，不得沿用上一批的数字；批次规模以实测为准，可调整分组但 MUST NOT 缩小范围。显形导致的未退役规则计数回升按规格登记规则、数量与处置批次（US2 场景 3），不计为违规；被裸注记压制的诊断只在 B7 收编时显形。
- 批次内中间态不要求门禁全绿，但每个批次收尾 MUST `uv run python scripts/lint.py` 与离线测试全绿（规格 SC-008）。
- `reportCallInDefaultInitializer` 的缺陷修复若待评审，对应条目按规格 FR-004 暂留两处配置，不阻塞其余规则的退役。
- 适配器生成代码（`nonebot-adapter/nonebot/adapters/bilibili_live/pb/`）若需修改，MUST 留可复现说明（规格边缘情形"生成代码"）。
- MUST NOT 改写特性 013 的规格与变更历史（规格 FR-012）；宪章修订只做措辞同步，零容忍语义不变，且由维护者直接提交在 `dev`、不晚于 B7 合入。
- 推送远端与发起 PR 仅在维护者明确要求时执行（AGENTS.md）。

## Notes

- **[P]**：不同文件、不依赖未完成任务的并行任务
- **[Story]**：任务所属的用户故事，用于可追溯性
- 实测计数的权威出处为 spec.md 基线表、research.md 与 data-model.md；任务内的分布数字用于分组与估算（data-model.md `Batch.expected_delta`，允许按实测修正），一律以批次前测的审计输出为准
- 每个批次收尾在对应 Checkpoint 处独立验证后再进入下一批次

---

## Phase 9: Convergence

**Purpose**: `$speckit-converge`（2026-12-06）对照 spec / plan / tasks 与项目宪章对当前代码的核验结果。实测已满足的部分不再列出：审计脚本 34 条目标规则两单元均为 0、保留规则 7,932 / 964 / 15、`--unmasked` 口径差值 0；两检查单元 0 error / 0 warning / 0 notes；`uv run pytest -m "not integration"` 545 passed；重建 mypy 缓存后 `DOCS_DRIFT_STRICT=1` 门禁全绿；`uv lock --check` 通过；对外签名快照对比 dev 基线，公开符号移除 0，枚举 / dataclass / pydantic 字段集合零变化。下列为仍需处置的缺口，按严重度排序。执行约束：T074 / T075 须维护者裁决，T076 须维护者直接提交在 `dev`，T081 须在 T074–T080 定论后进行；全部完成后 `uv run python scripts/lint.py` 与离线测试 MUST 全绿。

- [x] T074 **[CRITICAL]** 裁决并闭环 `bilibili_api/utils/danmaku2ass.py` 被移出受检范围的问题：根 `pyproject.toml` 第 196 行的 `exclude` 在 B7 新增了该文件，与规格"受检范围与排除项不变、MUST NOT 缩小受检范围"及宪章 III"任何新增类型错误 MUST 就地修复而非豁免"相悖。实测证据：该文件的仓库外副本以真实配置检查报出 771 条诊断（36 error：`reportAttributeAccessIssue` 24、`reportFunctionMemberAccess` 9、`reportArgumentType` / `reportMissingTypeArgument` / `reportOptionalMemberAccess` 各 1；735 warning，其中 734 条落在 6 条已退役目标规则名下），即 SC-002 的"0"以该文件不在受检范围为前提；research.md R7 预估的正是这一簇，T027 已勾选但未按"本批就地真修"完成。缓和事实：该文件为上游 vendored 脚本，dev 基线第 14–15 行即有 `# pylint: skip-file` 与文件级裸 `# type: ignore`（此前等效未被检查），但规格以配置声明界定受检范围。MUST 由维护者二选一并留痕：(a) 从 `exclude` 移除该文件，按 T027 就地真修（error 级真修，warning 逐处补注解，对 vendored 文件的改动留可复现说明）；(b) 保留排除，但经 `$speckit-clarify` 追加 Clarifications 并同步修订 FR-002(c) / FR-004、`contracts/type-gate-config.md` 配置不变式 3 与规格边缘情形"范围缩水诱惑"，写明 vendored 第三方文件的范围边界及其与宪章 III 的相容理由（如需，并入 T076 的宪章修订措辞）。两条路径下均 MUST 在 `CHANGELOGS/UNRELEASED.md` 如实记录受检范围变化 per Constitution III, FR-002(c), FR-004, T027 (contradicts)
- [x] T075 **[CRITICAL]** 处置两处行为修复未按"一事一提交"独立交付的问题：提交 `ce66363`（`refactor(types): B3 声明补全……`）内含 `VoteChoices.remove_choice` 的行为修复（`bilibili_api/vote.py`：`self.choices.remove(index)` → `del self.choices[index]`）及其回归用例；提交 `bba1fd4`（`fix(types): B7 …… 12 处`）内含 `Video.has_liked_danmakus` 的行为修复（`bilibili_api/video.py`：`",".join(ids)` → `",".join(str(i) for i in ids)`），与另外 11 处类型层修复混装且提交说明为空；`ledgers/dispositions.md` 将二者均登记为 `defect`（其一自述"B3 refactor(types) 同批独立说明"）。规格要求行为修复独立提交且提交说明写明行为变化，宪章 V 要求一个提交只做一件事。MUST 由维护者裁决：(a) 改写历史拆出两笔独立的 `fix` 提交（功能分支已在远端 `origin/014-basedpyright-downgrade-burndown`，须强推，仅在维护者明确授权时执行）；或 (b) 保留现有历史，在 `ledgers/dispositions.md` 追加偏差登记（注明所在提交与混装事实），并把 `CHANGELOGS/UNRELEASED.md` 中"批内行为修复（各有独立提交与离线回归）"改为与事实一致的表述。裁决结论与后续动作 MUST 经维护者确认 per Constitution V, FR-015, FR-007, US4/AC1, SC-005 (contradicts)
- [x] T076 完成 T069 所载的宪章 III 措辞修订（与 T069 为同一事项，此处仅作收敛登记，不重复计工）：`.specify/memory/constitution.md` 原则 III 仍写"`enableTypeIgnoreComments = true` 承接存量裸 `# type: ignore`"，而两处配置已是 `false`；按"与其他文档冲突时以宪章为准"，合入前宪章原文与门禁配置不一致。MUST 由维护者直接提交在 `dev`（不在功能分支执行）：独立提交且只含宪章文件，提交信息形如 `docs: amend constitution to v1.5.1 行级忽略注记收编后的原则 III 措辞同步`，提交前移除 Sync Impact Report，零容忍语义不变；修订文案与 PATCH 定级见 `specs/014-basedpyright-downgrade-burndown/verification.md`「T069 宪章修订文案建议」节；时点不晚于功能分支（含 B7）合入 `dev` 的同一维护动作；若 T074 裁决为保留排除，一并写明 vendored 文件的范围边界 per FR-012, T069 (missing)
- [x] T077 为 `Video.has_liked_danmakus` 的 ids 序列化修复补离线回归用例并更正处置记录：`tests/` 中检索不到 `has_liked_danmaku`（实测 0 处命中），`verification.md` B7 节所称"回归 tests/test_offline_unused_param_fixes.py 同批模式"不实（该文件由提交 `ecfdce4` 创建，仅覆盖 `get_user_fav_tag` 与 `parse_episode`）。新增离线用例（放入 `tests/test_offline_*.py`，不触网、不用凭据）：以整数 id 列表调用时请求参数 `ids` 为逗号拼接的字符串而非抛出 `TypeError`，int / str 混合形态结果等价；若 T075 裁决为拆分历史，用例随独立的 `fix(video)` 提交交付；在 `ledgers/dispositions.md` 与 `verification.md` 追加更正行（不改写历史行） per US4/AC1, SC-005, FR-007, contracts/ledgers.md (missing)
- [x] T078 纠正 `specs/014-basedpyright-downgrade-burndown/ledgers/suppressions.md` 中规则 / 依据与位置交叉错位的 14 行（账本行号 → `location` → 账本规则 ≠ 源码该行实际注记）：L13 `bangumi.py:1070` `reportAttributeAccessIssue` ≠ `reportUninitializedInstanceVariable`；L38 `login_v2.py:21` `reportArgumentType` ≠ `reportMissingTypeStubs`；L41 `_live_danmaku.py:612` `reportAttributeAccessIssue` ≠ `reportUninitializedInstanceVariable`；L47 `_live_danmaku.py:814` `reportArgumentType` ≠ `reportAttributeAccessIssue`；L53 `tools/ivitools/player.py:294` `reportAttributeAccessIssue` ≠ `reportUninitializedInstanceVariable`；L338 `login_v2.py:493` `reportMissingTypeStubs` ≠ `reportArgumentType`；L344 `_live_danmaku.py:913` `reportUninitializedInstanceVariable` ≠ `reportArgumentType`；L365 `bangumi.py:1766` `reportUninitializedInstanceVariable` ≠ `reportIncompatibleMethodOverride`；L512 `player.py:595` `reportUninitializedInstanceVariable` ≠ `reportAttributeAccessIssue`；L565 适配器 `exception.py:41` `reportUnsafeMultipleInheritance` ≠ `reportMissingSuperCall`；L601 `exception.py:82` `reportMissingSuperCall` ≠ `reportUnsafeMultipleInheritance`；L603 `bot.py:68` `reportMissingSuperCall` ≠ `reportImplicitAbstractClass`；L605 `utils/geetest.py:133` `reportMissingSuperCall` ≠ `reportUninitializedInstanceVariable`；L652 `bot.py:340` `reportImplicitAbstractClass` ≠ `reportMissingSuperCall`。其中 L13、L605 所载规则在对应文件中已不存在（过期行）。现状是位置集合与条数一致（suppress 232 / cast 109 与源码逐一对应）但属性错挂，"账本与源码一一对应"对这 14 行不成立。逐行按源码实况更正规则 / 依据 / 类别，删除或标注过期行（历史行不改写，追加更正行）；同时为 `_live_danmaku.py:893` 与 `:913` 的 `reportArgumentType` 注记补上与之对应的就地理由（现相邻注释解释的是 `__ws` 初始化时序，与被抑制规则无关）；把账本核对口径扩展为"逐位置比对规则名"而不只是位置集合与条数，复跑核对并登记结果 per FR-006, SC-004, contracts/ledgers.md (partial)
- [x] T079 重新校准两条忽略注记规则的守卫探针并移除 `STRUCTURALLY_DEAD_RULES` 豁免：`tests/test_offline_type_gate.py` 对 `reportIgnoreCommentWithoutRule` 与 `reportUnnecessaryTypeIgnoreComment` 的探针片段均为 `x: int = 1  # type: ignore`，并据此断言"总开关关闭后探针按设计不再报出"。实测（真实配置，base / adapter 两单元一致）：失效的只是 `# type: ignore` 这一种写法，两条规则本身仍会报出——`y = undefined_name  # pyright: ignore` → `reportIgnoreCommentWithoutRule`；`w: int = 1  # pyright: ignore[reportUndefinedVariable]` → `reportUnnecessaryTypeIgnoreComment`。把两段片段改为上述写法（`# VIOLATION` 标记随行），删除 `STRUCTURALLY_DEAD_RULES` 常量及 `test_retired_rules_probes_fire` 中的跳过分支，更正模块 docstring 与 `RETIRED_RULES` 注释中"按设计不再报出 / 检测对象失效"的说明；验收：`uv run pytest tests/test_offline_type_gate.py` 通过且 34 条已退役规则的探针在两个检查单元全部报出，`uv run python scripts/lint.py` 全绿 per FR-010, contracts/type-gate-config.md 守卫用例契约, T066 (partial)
- [x] T080 回退或登记 `get_self_coins` 的 `credential` 默认值变更：提交 `a38f90a`（`refactor(types): B6 T058 …… 6 处注解校正`）把 `bilibili_api/user.py` 的 `get_self_coins(credential: Credential)` 改为 `get_self_coins(credential: Credential | None = None)`，即由必填变为带默认值——这是运行时可见的公共签名变化，超出 T058 所授权的"校正注解为 `| None`"，也未在 `verification.md` 的签名快照差集中逐条登记（B6 仅笼统写"签名放宽均为非破坏性"）。独立签名快照对比（dev 基线 vs 分支）显示这是 T014 两处已登记默认值之外唯一的公开默认值变化。优先处置：去掉 `= None`，保留 `credential: Credential | None` 的必填形态；若维护者确认要保留默认值，则 MUST 在 `verification.md` 逐条登记为经评审的签名变更并在 `CHANGELOGS/UNRELEASED.md` 写明。完成后运行 `uv run pytest -m "not integration"` 与 `uv run python scripts/lint.py` per FR-008, contracts/public-api-compatibility.md 不变式 2, T058 (contradicts)
- [x] T081 追加更正记录，使 `verification.md` 与 `CHANGELOGS/UNRELEASED.md` 与事实一致（在 T074–T080 定论后执行；历史行不改写，只追加更正行）：(1) T071 终态核对表"受检范围与排除项不变"一项在勾选的同时注明新增了 `danmaku2ass.py` exclude，自相矛盾，按 T074 的裁决改为如实表述；(2) B2 节"`danmaku2ass.py` 连锁实测未显形"实为被文件级裸注记遮蔽，T027 的勾选依据须更正；(3) T073 所称 quickstart 场景 6 第 4 步"探针报出"对两条忽略注记规则不成立，随 T079 完成后据实补记；(4) 抑制注记条数已由 225 变为 232（B7 节、T071 核对表与 CHANGELOG 均为旧值），按实测追加新行；(5) CHANGELOG 中"批内行为修复（各有独立提交与离线回归）"及把 `67b2018`（注记绑定行修正，非行为修复）列入行为修复清单的表述，按 T075 / T077 的结论改正；门禁与离线测试结果行随最终状态补记 per FR-009, FR-014, contracts/ledgers.md (partial)
- [x] T082 为适配器配置的 3 条保留条目补行尾注释：`nonebot-adapter/pyproject.toml` 第 48–52 行的 `reportAny` / `reportExplicitAny` / `reportImportCycles` 三行没有行尾注释，计数与理由仅见于根配置；契约要求两处配置每条行尾注释均载明终态实测计数与保留理由。按实测填写（`reportAny` 7,932 = base 7,333 / adapter 599；`reportExplicitAny` 964 = base 866 / adapter 98；`reportImportCycles` 15）并写明理由，保持与根配置逐条一致；`uv run pytest tests/test_offline_type_gate.py` 通过 per T067, contracts/type-gate-config.md 配置不变式 1 / 终态断言 1 (partial)
- [x] T083 修正 `scripts/type_gate_audit.py` 的"已退役规则"输出：`print_report` 中的 `retired` 列表由 `ALL_RULES`（恒等于保留 3 条 + 目标 34 条）剔除保留与目标规则得到，结构性恒为空，因而在 34 条规则已退役的终态仍打印"已退役规则（恒为 0；当前无）……（尚未有规则退役）"，与事实相反，会误导日后升级检查器后的复核。改为按"规则在 `TARGET_RULES` 中且已不在配置节出现"推导已退役集合（已退役规则已在上方目标块按默认严重度计数，此处仅作归档展示），或删除该死分支并更正标题；`uv run ruff check ./scripts/` 通过，脚本运行后 `git status --short` 无临时配置残留 per T002, contracts/type-gate-config.md 测量契约 (partial)

---

## Phase 10: Convergence

**Purpose**: `$speckit-converge`（2026-12-06，第二次运行）对照 spec / plan / tasks 与项目宪章对当前代码的核验结果。实测已满足的部分不再列出：审计脚本 34 条目标规则两单元均为 0、保留规则 7,932（base 7,333 / adapter 599）/ 964（866 / 98）/ 15、非目标 error 级诊断 0；两检查单元 0 error / 0 warning / 0 notes；`uv run pytest -m "not integration"` 547 passed；`DOCS_DRIFT_STRICT=1` 门禁全绿（docs/modules 无漂移、打包边界通过）；`uv lock --check` 通过，运行时包集合较 dev 基线无新增（仅 `typing-extensions` 转直接声明）；公开签名对 dev 基线移除 0、默认值变化仅 T014 登记 2 处、枚举 / dataclass / pydantic 字段集合零变化；suppress 232 处逐位置规则名 0 差异、裸 `# type: ignore` 0 处；T074–T083 各项处置与文档更正均已落地（宪章 v1.5.1 已在 `dev` 提交 c046662）。下列为仍需处置的缺口。全部完成后账本仍须与源码一一对应，且 `uv run python scripts/lint.py` 与离线测试 MUST 全绿。

- [x] T084 **[HIGH]** 更正抑制与收窄账本中 8 行 cast 目标类型 / 依据错挂，并把核对口径扩展到 cast 目标类型与依据的一致性：账本 cast 段的位置集合（109）与源码逐一对应，但逐行比对「源码 cast 目标表达式 + 就地注释」发现属性错挂——`game.py:213` 账本载 `bytes` /「byte=True 契约收窄」，源码该行为 `cast(object, …)` 中转（`cast(bytes, …)` 在 `:229`），`game.py:229` 账本载 `object`，源码为 `cast(bytes, …)`（两行目标与依据互换）；`login_v2.py:497` 账本载 `dict` /「poll 的 data 字段…」，源码为 `cast("Callable[[str], str]", qrcode_terminal…)`，`login_v2.py:532` 账本载「TV 轮询响应体…」依据，源码为 poll 轮询（目标同为 `dict`），`login_v2.py:557` 账本载 `Callable[[str], str]` / qrcode 依据，源码为 TV 轮询 `dict`（三行依据 / 目标轮转）；`session.py:540` 账本载 `dict[Any, Event]` / 撤回事件依据，源码为 `cast("Callable[..., Any]", self.sched.scheduled_job)`，`session.py:583` 账本载 `Callable[..., Any]` / apscheduler 依据，源码为 `cast("dict[Any, Event]", self.events)`（两行互换）；`_video_download.py:451` 账本目标载 `list[VideoQuality]`，源码目标为 `list[VideoStreamDownloadURL | AudioStreamDownloadURL | FLVStreamDownloadURL | MP4StreamDownloadURL | None]`（依据行文不变）。按 T078 先例逐行按源码实况更正（历史原文留档于账本文末「更正行」节，不改写历史），并把核对口径从「位置集合 + 条数 + suppress 规则名」扩展为「逐位置比对 cast 目标类型与就地依据」；复跑后把「suppress 232 / cast 109 位置集合、条数、规则 / 目标类型、依据」四项 0 差异的结果登记于 `ledgers/suppressions.md` 核对口径节与 `verification.md`。不得改动源码 per FR-006, SC-004, contracts/ledgers.md, T078 (partial)
- [x] T085 为 `bilibili_api/ass.py:84` 的 cast 补就地依据注释并消除悬空「同上」：该处 `cast("dict[str, Any]", await Api(url=url, method="GET").request(raw=True))` 为 B7 新增收窄点（账本 origin = added），源码该行及相邻上下文无对应依据注释；下一行 `:85` 的「同上：Any 载荷直传的既有运行形态」在全文件无锚点（检索仅此一处，「同上」无所指）。按账本现有依据（字幕数据接口 raw=True 响应恒为 JSON 对象、client 层诚实返回联合、唯一收窄点）补一行就地注释并保持账本 `basis` 与之一致；若措辞调整则账本同步。完成后复跑账本核对（与 T084 的扩展口径一致）per FR-005, contracts/ledgers.md (partial)
