---
description: "Task list for feature 013-basedpyright-migration"
---

# Tasks: 将类型检查器从 Pyrefly 迁移到 Basedpyright

**Input**: Design documents from `/specs/013-basedpyright-migration/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md (实测锚定), data-model.md (配置账本), contracts/gate-tooling.md (终态契约), quickstart.md (验证场景)

**Tests**: 未请求新增测试用例；各任务验证消费命令级检查（basedpyright / lint.py / pytest 离线子集）与 quickstart.md 场景。运行时行为零变化（FR-012）意味着不新增测试文件，基线 531 通过 / 1 跳过不变（SC-006）。

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each feature slice.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- 单仓 + uv workspace：基础包 `bilibili_api/`，适配器子项目 `nonebot-adapter/`，门禁与脚本 `scripts/`
- 本特性不新建目录；类型检查配置以根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 两处 `[tool.basedpyright]` 节为载体

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 基线留存与依赖引入（旧检查器暂留——门禁仍由 pyrefly 执行，US1 末尾移除）

- [X] T001 在迁移首个提交前记录迁移前基线：按 quickstart.md §7 在 HEAD 状态测完整门禁总耗时（`git stash push -- uv.lock` 后 `uv sync` 恢复已提交锁定 pyrefly==1.2.0，`time (uv run python scripts/lint.py)`，随后 `git stash pop` 并 `uv sync` 还原工作区锁定），创建验收记录 `specs/013-basedpyright-migration/verification.md` 并写入耗时与环境说明（SC-005 前值）
- [X] T002 切换开发依赖声明：`pyproject.toml` dev 组 `pyrefly>=0.1` → `basedpyright==1.40.2`（精确固定，FR-013；对齐 doc_gen `mypy==1.18.2` 先例），执行 `uv sync` 更新 uv.lock；本任务暂不移除 pyrefly（T012 统一移除）；顺带吸收工作区既有 uv.lock 漂移（research.md R9）

**Checkpoint**: `uv run basedpyright --version` 输出 1.40.2；pyrefly 仍在 dev 组（门禁未切换）

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 两处 `[tool.basedpyright]` 配置节是全部用户故事的共同载体（data-model.md 实体 1 / 实体 2）；未就位前任何修复任务无判定基准

⚠️ CRITICAL: 用户故事任务开始前必须完成本阶段

- [X] T003 建立根配置节：在 `pyproject.toml` 新增 `[tool.basedpyright]`，内容逐项按 data-model.md 实体 1（`typeCheckingMode = "recommended"`、`include = ["bilibili_api"]`、`exclude` 三目录、`enableTypeIgnoreComments = true`、28 条较轻规则降 hint、9 条 error 级个别放宽降 hint，每条注释带 data-model.md 实体 1 所载实测计数与理由）；既有 `[tool.pyrefly]` 节本任务暂不删除（门禁在 T011 前仍由 pyrefly 执行，节删除移至 T012 与依赖移除同批，避免无配置运行窗口）；验收：`uv run basedpyright`（仓库根、无路径参数）报 72 errors / 0 warnings（复现 research.md R3 拟定配置基线）
- [X] T004 建立适配器配置节：在 `nonebot-adapter/pyproject.toml` 新增 `[tool.basedpyright]`（既有 `[tool.pyrefly]` 节暂保留至 T012，同 T003），内容逐项按 data-model.md 实体 2（同张降档表逐条一致；`include = ["nonebot"]`、`extraPaths = [".."]`、`enableTypeIgnoreComments = true`）；验收：`cd nonebot-adapter && uv run basedpyright` 报 2 errors / 0 warnings（仅剩 NoneBotClient.py:413 一行两错，research.md R3）

**Checkpoint**: 两处配置就位；basedpyright 基线 = 基础包 72 / 适配器 2，warning 均为 0；退出码语义二值（contracts/gate-tooling.md 行为语义节）

---

## Phase 3: User Story 1 - 门禁类型检查无缝切换且零容忍保持 (Priority: P1) 🎯 MVP

**Goal**: 类型检查职责由 basedpyright 承接并经 `scripts/lint.py` 单命令入口执行；存量 error 在注解 / cast / 局部收窄边界内修复归零（除 US2 注记站点与 US3 适配器修复）；负向拦截力与防呆语义验证

**Independent Test**: `uv run basedpyright` 基础包仅剩 15 处注记站点 error（US2 归零）；故意引入类型错误时门禁非零退出并指明位置，还原后恢复（spec US1 验收场景 2-3）

### Implementation for User Story 1

> 约束（全簇适用，FR-012）：修复限于注解、`cast()`、局部类型收窄与忽略注记；不改公共 API 签名语义、不引入 BREAKING CHANGE；涉及 docstring 变更时随后以固定版本重生成文档（`uv run --with "mypy==1.18.2" python scripts/doc_gen.py`）。逐簇清单与手段见 research.md R8；修复约束的权威定义见 data-model.md 实体 7。

- [X] T005 [P] [US1] 修复 `bilibili_api/interactive_video.py` 存量错误簇（31 处，research.md R8 §3 与 data-model.md 实体 7：339、396、579×4、580×5、585-589、593×2、596×6、745×7 行联合类型下标与成员访问，以局部变量注解 + `cast(dict, ...)` / `cast(Any, ...)` 收窄）；验收：`uv run basedpyright bilibili_api/interactive_video.py` 0 error
- [X] T006 [P] [US1] 修复 `bilibili_api/utils/parse_link.py`（7 条诊断，research.md R8 §4 与 data-model.md 实体 7：477 行×6 下标收窄；113 行 `_SUBMODULES_IMPORTED` 常量重定义改为模块私有局部变量承载可变标志，零运行时语义变化）；验收：该文件 0 error
- [X] T007 [P] [US1] 修复 `bilibili_api/dynamic.py`（7 条诊断 / 3 行，research.md R8 §5 与 data-model.md 实体 7：83 行×5、86、88 行 `res["uid_list"]` 等联合类型下标，局部收窄）；验收：该文件 0 error
- [X] T008 [P] [US1] 修复 `bilibili_api/video.py`（3 处，research.md R8 §6 与 data-model.md 实体 7：171/177 行 `Never` 上 await 与 204 行 `URL` 实参，局部收窄 / 注记）；验收：该文件 0 error
- [X] T009 [P] [US1] 修复散点（research.md R8 §7 与 data-model.md 实体 7，共 5 文件 5 处）：`bilibili_api/cheese.py:356` None 运算收窄、`bilibili_api/_video_download.py:449` 返回类型收窄、`bilibili_api/utils/utils.py:156` deepCheckData 未绑定路径收窄、`bilibili_api/tools/parser/app.py:70` fastapi 实参收窄并在同文件 `bilibili_api/tools/parser/app.py:3` 加 `# basedpyright: ignore[reportMissingImports]` + 一行意图注释（data-model.md 实体 3 第 2 行）、`bilibili_api/tools/ivitools/player.py:542` `MPlayer.last_position` 类层注解；验收：五个文件 0 error
- [X] T010 [P] [US1] 可选依赖导入注记（data-model.md 实体 3 第 2 行；research.md R7）：`bilibili_api/tools/ivitools/__main__.py:33` 与 `bilibili_api/tools/ivitools/player.py:12` 加 `# pyright: ignore[reportMissingImports]`、`bilibili_api/_pyinstaller/hook-bilibili_api.py:1` 加 `# pyright: ignore[reportMissingModuleSource]`，各附一行意图注释（注：实测 basedpyright 1.40.2 仅支持 `# pyright: ignore[...]` 注记形态，设计文档原拟 `# basedpyright: ignore[...]` 不生效，已按实测更正，见 verification.md §2）；验收：FR-003 满足——可选依赖未安装时导入缺失类误报为 0
- [X] T011 [US1] 门禁脚本切换：`scripts/lint.py` 两处类型检查调用 `pyrefly check` → `basedpyright check`（根配置裸调用 + cwd=nonebot-adapter，注释同步改述，保持 `ret != 0` 阻断语义）；整段删除棘轮调用步骤；删除 `scripts/type_ratchet.py` 文件与 `pyproject.toml` ruff per-file-ignores 中其 T201 豁免条目（FR-002 门禁调用面 / FR-007 棘轮退役；data-model.md 实体 5 步骤 4-6）；验收：lint.py 链路含两次 basedpyright 步骤且无 pyrefly / 棘轮字样
- [X] T012 [US1] 移除 pyrefly 活动依赖面（FR-002 前半）：`pyproject.toml` dev 组删除 `pyrefly`，并删除根与 `nonebot-adapter/pyproject.toml` 的 `[tool.pyrefly]` 配置节（T003/T004 起暂保留至本任务），执行 `uv sync`；验收：`uv run pyrefly check` 命令不再可用，`uv.lock` 与两处 pyproject 均无 pyrefly 条目
- [X] T013 [US1] 拦截力与防呆验证（US1 验收场景 2-3 / FR-008；quickstart.md §4）：向任一受检文件注入一处类型错误（如 `x: int = "a"`），`uv run python scripts/lint.py` 必须非零退出且输出指明文件与行号；还原后门禁步骤恢复；另验证防呆——临时使 basedpyright 不可用（改 PATH），lint.py 明确失败而非按零错误放行，验证后还原

**Checkpoint**: `uv run basedpyright` 基础包仅剩 15 处注记站点 error（bangumi 9 / _live_danmaku 4 / login_v2 1 / player 1，US2 归零）；适配器剩 2 error（US3 归零）；负向注入被阻断

---

## Phase 4: User Story 2 - 既有局部忽略注记语义等价迁移 (Priority: P2)

**Goal**: 15 处 pyrefly 注记逐处换为 basedpyright 等价码，设计意图注释原样保留；两处提及旧工具名的说明性注释相应处置；无一处静默丢失豁免或被全局豁免吞掉

**Independent Test**: 源码检索 `pyrefly: ignore` 命中 0；15 处逐处核对（规则仍触发 + 注释在场）；基础包 0 error（spec US2 验收场景 1-2）

### Implementation for User Story 2

> 置换映射权威表：research.md R5（逐处实测）；注记总账：data-model.md 实体 3。规则：仅换注记工具码与码名，设计意图注释一字不改；无一处可删（映射规则均仍触发）。

- [X] T014 [P] [US2] 置换 `bilibili_api/bangumi.py` 9 处注记（research.md R5 表与 data-model.md 实体 3 第 1 行：1371/1372 `bad-assignment` → `reportAttributeAccessIssue`；1393/1406/1593/1615/1628/1641/1746 `bad-override` → `reportIncompatibleMethodOverride`；形如 `# basedpyright: ignore[reportIncompatibleMethodOverride]`）
- [X] T015 [P] [US2] 置换 `bilibili_api/_live_danmaku.py` 4 处注记（research.md R5 表与 data-model.md 实体 3 第 1 行：795/815 → `reportAttributeAccessIssue`；894/914 → `reportArgumentType`）
- [X] T016 [US2] 置换 `bilibili_api/login_v2.py:488`（→ `reportArgumentType`）与 `bilibili_api/tools/ivitools/player.py:573`（→ `reportAttributeAccessIssue`；research.md R5 表与 data-model.md 实体 3 第 1 行；player.py 与 T010 同文件不同行，须在其后串行执行）
- [X] T017 [US2] 处置两处说明性注释（data-model.md 实体 3 第 4 行；research.md R5）：`bilibili_api/clients/AioHTTPClient.py:376-380` 删除失效 `cast`（basedpyright 下被报 reportUnnecessaryCast，`cast()` 运行时为恒等调用，删除属零运行时变化）并改述注释；`bilibili_api/utils/_api.py:450` 将 "spec 005-pyrefly-type-debt FR-004" 改述为"特性 005 FR-004"（历史引用保留编号）
- [X] T018 [US2] 注记迁移终验（US2 验收场景 1-2）：`grep -rn "pyrefly" bilibili_api/ nonebot-adapter/nonebot/` 命中 0；`uv run basedpyright` 基础包 0 error / 0 warning；15 处逐处核对设计意图注释原样在场（无批量吸收、无全局豁免）

**Checkpoint**: 基础包 0 error；旧注记形态全仓源码 0 命中

---

## Phase 5: User Story 3 - 子项目独立检查与治理文档一致 (Priority: P2)

**Goal**: nonebot-adapter 以自己的配置被独立检查且归零；治理文档（AGENTS.md、项目宪章）门禁链表述全部改述为新工具并保留零容忍语义；历史记录不改写

**Independent Test**: 门禁日志中适配器按自己配置被独立检查；AGENTS.md 与宪章检索 `pyrefly` 为 0 且零容忍表述在场；`specs/` 与 `CHANGELOGS/` 原文不动（spec US3 验收场景 1-3）

### Implementation for User Story 3

- [X] T019 [US3] 修复适配器存量：`nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:413`（reportCallIssue + reportArgumentType，research.md R8 §8：dict / bytes 实参对构造调用的收窄，FR-012 约束同 US1）；验收：`cd nonebot-adapter && uv run basedpyright` 0 error / 0 warning
- [X] T020 [P] [US3] 改述 `AGENTS.md`（research.md R10；data-model.md 实体 6）：权威文档表下方门禁链描述（含 `scripts/type_ratchet.py` 引用清除）、编码规范"类型检查零容忍"条目（pyrefly 豁免退役 → recommended 档 + 降档表只减不增）、"不要做的事"中 ruff / pyrefly 条目，及常驻命令段相应表述；验收：`grep -in "pyrefly" AGENTS.md` 命中 0 且零容忍语义在场
- [X] T021 [US3] 修订项目宪章 `.specify/memory/constitution.md` 原则 III（独立提交，提交信息 `docs: amend constitution to v1.3.0 ...`；research.md R10；data-model.md 实体 6）：门禁链改述为 ruff check → ruff format --check → tests/scripts 阻断检查 → basedpyright check（基础包与适配器两节配置）→ 文档漂移校验；零容忍语义重述（recommended 档默认全量启用 + 降档表封闭枚举只减不增 + `enableTypeIgnoreComments = true` 承接裸 ignore + MUST NOT 新增不留痕放宽条目）；棘轮条文相应退役改述；版本 1.2.1 → 1.3.0（MINOR：实质性扩充既有约束）
- [X] T022 [US3] 适配器独立检查验证（US3 验收场景 1）：运行 `uv run python scripts/lint.py`，确认日志中 nonebot-adapter 按自己的 `[tool.basedpyright]` 被单独检查（独立步骤、独立退出判定），检查边界与迁移前等价

**Checkpoint**: 适配器 0 error；AGENTS.md / 宪章无 pyrefly 残留且零容忍语义保留；历史记录未触碰

---

## Phase 6: User Story 4 - 开发者入口与 CI 一致反映新工具 (Priority: P3)

**Goal**: 安装脚本回退项与完成提示、CI lint 作业命名反映新工具；触发策略与门禁语义与迁移前完全一致

**Independent Test**: 阅读 `install.py` 与 `.github/workflows/ci.yml`：无旧工具引用、新工具齐备、触发策略未变（spec US4 验收场景 1-2）

### Implementation for User Story 4

- [X] T023 [P] [US4] 改述 `install.py`（research.md R9）：回退安装行 `pip install ruff pyrefly` → `pip install ruff basedpyright`；完成提示行 `uv run pyrefly check ./bilibili_api/` → `uv run basedpyright`
- [X] T024 [P] [US4] 改述 CI：`.github/workflows/ci.yml` lint job `name: Lint (ruff + pyrefly, ...)` → `Lint (ruff + basedpyright, ...)`；核对触发策略（PR 仅 lint + 离线测试；周期集成任务口径）、步骤序列与 `DOCS_DRIFT_STRICT=1` 全部不变（FR-010）；验收：文件内 pyrefly 检索 0 命中
- [X] T025 [P] [US4] 变更记录：`CHANGELOGS/UNRELEASED.md` 新增迁移条目（工具链替换、零容忍语义承接、棘轮退役、版本号不变——FR-014），措辞对齐既有 CHANGELOGS 风格

**Checkpoint**: 新贡献者初始化与 CI 视角均无旧工具残留

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: 全局一致性收尾与终态验收

- [X] T026 全域残留检索（SC-004；quickstart.md §5；含 T018 已验源码面）：`pyrefly` 大小写不敏感检索活动工具链与治理文档（`pyproject.toml`、`nonebot-adapter/pyproject.toml`、`scripts/`、`install.py`、`.github/workflows/`、`AGENTS.md`、`.specify/memory/constitution.md`、`bilibili_api/`、`nonebot-adapter/nonebot/`）命中 0；`specs/` 与 `CHANGELOGS/` 检索命中保留（历史记录不改写）
- [X] T027 离线测试基线验证（SC-006；FR-012）：`uv run pytest -m "not integration"` = 531 passed / 1 skipped，与迁移前一致
- [X] T028 迁移后耗时实测（SC-005）：`time (uv run python scripts/lint.py)` 记录总耗时，与 T001 基线对比写入 `specs/013-basedpyright-migration/verification.md`；显著劣化须附说明（记录性指标，非硬门槛）
- [X] T029 终态全流程验收：按 quickstart.md §1-§8 逐节执行并核对期望终态一览表；对照 contracts/gate-tooling.md 终态断言 1-6 逐条确认（含 `uv run --with "mypy==1.18.2" python scripts/doc_gen.py` 文档漂移管线不受影响的确认，FR-011）

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 无依赖，立即开始；T001 必须在任何工作区变更前执行（基线留存）
- **Foundational (Phase 2)**: 依赖 T002（依赖可用）；T003 → T004 可在 T002 后并行（不同文件）
- **US1 (Phase 3)**: 依赖 Phase 2；T005-T010 相互并行（不同文件；T009 含 `tools/parser/app.py` 的修复与导入注记两点）；T011 依赖 T003/T004（配置就位）；T012 依赖 T011；T013 依赖 T012
- **US2 (Phase 4)**: 依赖 Phase 2（T014-T015 可与 US1 的 T005-T010 并行——不同文件）；T016 与 T010 同改 `tools/ivitools/player.py`（12 行 / 573 行），须在 T010 之后串行；T017 涉及文件（AioHTTPClient.py / _api.py）独立，可与 T014-T016 并行；T018 依赖 T014-T017 与 US1 全部完成（基础包归零判定）
- **US3 (Phase 5)**: T019 依赖 T004；T020/T021/T022 可与 US1/US2 并行（不同文件）；T022 依赖 T011 与 T019
- **US4 (Phase 6)**: T023-T025 相互并行（不同文件），依赖 T012（dev 组稳定后改述入口）——严格上仅 T023 依赖 T012，T024/T025 可提前
- **Polish (Phase 7)**: 依赖全部用户故事完成；T026-T029 顺序执行（T027/T028 可并行）

### User Story Dependencies

- **US1（P1，核心）**: 终态零报错依赖 US2（15 处注记归零）与 US3（适配器 2 处归零）；US1 自身批次以"仅剩注记站点"为验收中间态（见 Phase 3 Checkpoint）
- **US2（P2）**: 仅依赖 Foundational 配置；可与 US1 修复簇并行
- **US3（P2）**: 仅依赖 T004 与 T011（独立检查验证）；治理文档任务完全独立
- **US4（P3）**: 依赖 T012；其余独立

### Parallel Opportunities

- T005-T010（US1 修复簇，不同文件）
- T014-T015（US2 置换，不同文件）——与 US1 修复簇并行；T016 须在 T010 后串行（同文件 player.py）
- T020/T021（US3 治理文档）——与 US1/US2 并行
- T023/T024/T025（US4，不同文件）

### Commit 粒度（宪法"一个提交只做一件事"）

- Setup：`build: 锁定 basedpyright 开发依赖`
- 配置：`build: 引入 basedpyright 双配置节`
- 修复簇：按文件簇各自 `fix` / `refactor` 提交（注解 / cast 边界内）
- 门禁切换 + 棘轮退役：`build: 门禁类型检查切换至 basedpyright` 与 `chore: 退役 pyrefly 棘轮机制`（可分两提交）
- 注记迁移：`refactor: 局部忽略注记迁移至 basedpyright 码`
- 治理文档：`docs: ...`（宪章修订为独立提交，见 T021）
- CI / 安装入口：`ci: ...` / `docs: ...`

---

## Parallel Example: 修复主战场

```text
# Phase 3 修复簇（互不同文件，可并行推进）：
Task: "修复 bilibili_api/interactive_video.py 存量错误簇（T005）"
Task: "修复 bilibili_api/utils/parse_link.py（T006）"
Task: "修复 bilibili_api/dynamic.py（T007）"
Task: "修复 bilibili_api/video.py（T008）"
Task: "修复散点四文件（T009）"

# Phase 4 置换簇（与修复簇并行）：
Task: "置换 bangumi.py 9 处注记（T014）"
Task: "置换 _live_danmaku.py 4 处注记（T015）"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1-2：基线留存 → 依赖 → 双配置节（basedpyright 基线复现 72/2）
2. Phase 3：修复簇 → 门禁切换 → pyrefly 依赖面移除 → 负向 / 防呆验证
3. **STOP and VALIDATE**: 基础包仅剩 15 处注记站点、负向注入被阻断——切换本身已可用（尚不满足零容忍终态）

### Incremental Delivery

1. US1 完成 → 门禁由新工具执行且拦截力验证通过
2. US2 完成 → 基础包 0 error（零容忍终态达成）
3. US3 完成 → 适配器 0 error + 治理文档一致
4. US4 完成 → 入口与 CI 一致
5. Polish → 全局检索、测试基线、耗时记录、终态验收

### 风险提示（实现时注意）

- 全部修复必须在 FR-012 边界内（注解 / cast / 收窄 / 注记）；`interactive_video.py` 簇最大，若出现必须改公共签名才能消除的站点，回退为 `# basedpyright: ignore[<码>]` + 意图注释（对齐 US2 注记治理），不得改签名
- T011 前门禁仍由 pyrefly 执行：批次中间态不要求门禁全绿，但每个批次收尾必须 `uv run pytest -m "not integration"` 全绿（contracts/gate-tooling.md 中间态断言 3）
- 不得改写 `specs/` 与 `CHANGELOGS/` 历史记录（SC-004 除外口径）

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- 所有实测计数（72 / 15 / 4 / 2 / 28 / 9 等）的权威出处为 research.md 与 data-model.md，任务内不再复述推导
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently

---

## Phase 8: Convergence

> $speckit-converge 追加（2026-11-29）。实现已终态达标（两口径 0 error、门禁全绿、离线测试 531/1、SC-001–006 全部满足）；仅余 1 项 LOW 级留痕缺口。

- [X] T030 在 `specs/013-basedpyright-migration/verification.md` 补记 `nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:413` 错误路径行为变化的说明与接受理由（bytes 与 files 同传时由原实现的运行时崩溃改为归一空表单，代码内注释已述理由）——FR-012 字面边界为"注解 / 局部收窄 / 忽略注记"，此退化输入路径的行为差异须留痕供 FR-012 评审确认接受，或经评审改回纯注解收窄形式 per FR-012 (partial)
