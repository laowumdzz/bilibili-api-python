# Verification: 清零 Basedpyright 降档表存量

**Feature**: 014-basedpyright-downgrade-burndown | **检查器**: basedpyright 1.40.2（固定）
**命令**: `uv run python scripts/type_gate_audit.py`（测量契约见 contracts/type-gate-config.md）

格式依据 contracts/ledgers.md「`verification.md`」。历史行不改写，计数变化追加新行。

## 环境与起点（T001）

| 项 | 值 |
|---|---|
| 功能分支 | `014-basedpyright-downgrade-burndown`（自 `dev` 切出，首个提交 `d48ed98` 入库本特性设计产物） |
| 检查器版本 | basedpyright 1.40.2（based on pyright 1.1.414） |
| `uv run python scripts/lint.py` | 全绿（exit 0；含 docs/modules/ 无漂移与打包边界校验） |
| `uv run pytest -m "not integration"` | 531 passed, 1 skipped, 290 deselected（28.37s） |
| 设计产物入库提交 | `d48ed98` docs(spec): 入库特性 014 清零 Basedpyright 降档表存量的规格与规划工件 |

## B0-start 启动基线（T003，2026-12-05）

- 与 spec.md 基线表逐规则核对一致：34 条目标规则合计 **13,240**（基础包 12,927 / 适配器 313）；
  `reportMissingTypeArgument` 648、`reportUnknownArgumentType` 6,557（两个检查单元之和）；
  3 条保留规则 699 / 165 / 15；非目标 error 级诊断 0。
- `reportFunctionMemberAccess` 启动时即为 0（与规格"死条目"判断一致，B0 退役）。
- `reportUntypedBaseClass` = 1（开发依赖 PyQt6 / fastapi 就位后预期降为 0，B0 退役）。
- 退出码 0；运行后 `git status --short` 无临时配置残留。

### MeasurementRecord（B0-start）

- batch: B0-start | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- unit = base：耗时 5.7s，诊断总数 13,235（37 条规则全集口径，含保留规则）
- unit = adapter：耗时 2.7s，诊断总数 884
- counts（规则 → base / adapter / 合计）：

| 规则 | base | adapter | 合计 | 组 |
|---|---:|---:|---:|---|
| reportUnknownArgumentType | 6476 | 81 | 6557 | 目标 |
| reportUnknownMemberType | 2372 | 52 | 2424 | 目标 |
| reportUnknownVariableType | 1803 | 76 | 1879 | 目标 |
| reportUnknownParameterType | 658 | 9 | 667 | 目标 |
| reportMissingParameterType | 100 | 0 | 100 | 目标 |
| reportUnannotatedClassAttribute | 216 | 19 | 235 | 目标 |
| reportUnusedCallResult | 133 | 19 | 152 | 目标 |
| reportImplicitOverride | 134 | 17 | 151 | 目标 |
| reportUnnecessaryComparison | 27 | 1 | 28 | 目标 |
| reportUnnecessaryIsInstance | 17 | 2 | 19 | 目标 |
| reportUnreachable | 15 | 0 | 15 | 目标 |
| reportPrivateUsage | 13 | 1 | 14 | 目标 |
| reportPrivateLocalImportUsage | 4 | 0 | 4 | 目标 |
| reportUntypedFunctionDecorator | 9 | 0 | 9 | 目标 |
| reportUntypedBaseClass | 1 | 0 | 1 | 目标（B0 预期退役） |
| reportRedeclaration | 3 | 0 | 3 | 目标 |
| reportImplicitStringConcatenation | 4 | 9 | 13 | 目标 |
| reportMissingTypeStubs | 3 | 1 | 4 | 目标 |
| reportCallInDefaultInitializer | 3 | 0 | 3 | 目标 |
| reportUnnecessaryCast | 0 | 1 | 1 | 目标 |
| reportUnnecessaryTypeIgnoreComment | 47 | 0 | 47 | 目标 |
| reportIgnoreCommentWithoutRule | 113 | 0 | 113 | 目标 |
| reportDeprecated | 5 | 0 | 5 | 目标 |
| reportUnusedFunction | 5 | 0 | 5 | 目标 |
| reportUnusedImport | 1 | 0 | 1 | 目标 |
| reportUnusedParameter | 18 | 0 | 18 | 目标 |
| reportMissingTypeArgument | 633 | 15 | 648 | 目标 |
| reportUninitializedInstanceVariable | 59 | 0 | 59 | 目标 |
| reportMissingSuperCall | 29 | 3 | 32 | 目标 |
| reportSelfClsParameterName | 23 | 0 | 23 | 目标 |
| reportFunctionMemberAccess | 0 | 0 | 0 | 目标（B0 预期退役） |
| reportInvalidCast | 3 | 3 | 6 | 目标 |
| reportImplicitAbstractClass | 0 | 1 | 1 | 目标 |
| reportUnsafeMultipleInheritance | 0 | 3 | 3 | 目标 |
| reportAny | 210 | 489 | 699 | 保留 |
| reportExplicitAny | 83 | 82 | 165 | 保留 |
| reportImportCycles | 15 | 0 | 15 | 保留 |

- totals: 目标规则 13,240（base 12,927 / adapter 313）｜保留规则 879｜非目标 error 级诊断 0
- unmasked_counts: 未测（B4 / B7 收尾按需测量）

## Phase 2 记录

### T004 / T005（2026-12-05）

- T004：`uv add --dev PyQt6 fastapi` 完成（pyqt6 6.12.1 / fastapi 0.162.5 进入 dev 组与
  uv.lock）；`find_spec` 验证 True True；两者不在 `[project] dependencies`；
  `scripts/check_packaging.py` 通过（提交 6d44162）。
- T005：删除 3 处 `reportMissingImports` 忽略注记并改述失真说明
  （ivitools/__main__.py:34、ivitools/player.py:13、parser/app.py:5；
  提交 2adfe2c，含 R7 要求的就地真修——PyQt6 类型信息显形的 player.py 2 处
  error 级签名问题：`ButtonLabel.__init__` parent 参数补 `| None`（纯注解）与
  `mouseReleaseEvent` 闭包对齐存根签名（补 None 早退守卫，Qt 实际不传入 None，
  运行时惰性））；`_pyinstaller/hook-bilibili_api.py:2` 的
  `reportMissingModuleSource` 注记按规格保留。
- 验收：两个检查单元 `uv run basedpyright` 均 0 error / 0 warning；
  未新增 `reportMissingTypeStubs`（base 3 / adapter 1 不变）。

### T006 守卫用例（2026-12-05）

- `tests/test_offline_type_gate.py` 就位：配置守卫（两处一致 + 恰等于 ACTIVE_RULES
  37 条）、拦截探针（34 组片段，运行时写入 pytest 临时目录）、杂散文件防护、防呆
  （检查器缺失即失败）。
- R11 探针校准：34 段片段在"目标规则强制为 error"的审计口径下 **34/34 命中**
  （首版 28/34；校准 6 段——`reportRedeclaration` 标记移至首个声明行、
  `reportUnreachable` 改 return 后语句、`reportUninitializedInstanceVariable` 改
  非 `__init__` 方法内赋值、`reportPrivateLocalImportUsage` 改自包含最小包转导入、
  `reportUntypedFunctionDecorator` 改裸 `Callable` 返回的装饰器工厂、
  `reportUnnecessaryCast` 改 `cast(Any, 已为 Any 的表达式)`；
  `reportUnnecessaryComparison` 与 `reportUntypedFunctionDecorator` 的标记行按
  实际报出行对齐）。
- `uv run pytest tests/test_offline_type_gate.py`：7 passed（2.0s）。
- 变异验证：向根配置临时加入伪造条目 `reportFakeProbeRule = "hint"` → 配置守卫
  失败（1 failed）；还原后恢复通过（1 passed）。

### B0 后测与成对退役（T008，2026-12-05）

### MeasurementRecord（B0-post）

- batch: B0-post | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- 前置变化：开发依赖 PyQt6 / fastapi 就位 + player.py 两处签名真修（T004 / T005）
- `reportFunctionMemberAccess`：0 / 0（启动时即为 0 的"死条目"）
- `reportUntypedBaseClass`：0 / 0（开发依赖就位后由 1 → 0，research.md R4 预期一致）
- totals: 目标规则 12,660（较 B0-start 13,240 下降 580：reportUntypedBaseClass 1 +
  PyQt6 类型信息就位消解的未知类型诊断 579）｜非目标 error 级诊断 0
- 退役动作：`reportUntypedBaseClass`、`reportFunctionMemberAccess` 从根
  `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 同时移除，守卫常量同步
  （RETIRED_RULES 记 B0）；两处条目数 37 → 35 一致。
- 拦截验证：守卫探针对两条新退役规则在 base / adapter 两单元均报出标记行
  （`pytest tests/test_offline_type_gate.py` 7 passed）。

### B0 验收记录与基线快照（T009，2026-12-05）

- 门禁：条目移除后 `uv run python scripts/lint.py` 全绿（exit 0）。
- 负向抽测（quickstart 场景 4，落在基础包检查单元）：向 `bilibili_api/ass.py`
  注入函数对象挂成员 `_neg_probe.x = 1` → `uv run python scripts/lint.py`
  非零退出（exit 1），精确报出 `bilibili_api/ass.py:686:12 - error:
  无法为 "FunctionType" 类的 "x" 属性赋值（reportFunctionMemberAccess）`；
  还原后恢复全绿。首次注入因行尾格式未过 ruff format 拦截（门禁链条更早
  失败），修正格式后复测命中目标规则。
- 离线测试：`uv run pytest -m "not integration"` 全绿（基线 531 通过 / 1 跳过
  + 守卫用例 7 项）。
- 门禁耗时（记录性指标）：`time uv run python scripts/lint.py` 总耗时
  **36.1s**（B0，含 ruff check / format、阻断检查、两单元 basedpyright、
  docs 漂移校验与打包边界校验）。
- 对外签名基线快照：1041 个公开可调用签名 + 10 个 dataclass 字段集合，
  导出至仓库外临时文件（`type_gate_signatures_b0.json`，不入库；可从启动
  提交经 `git worktree` 重新导出）。后续批次做差集核对。
- 缺陷（B0 随 T004 暴露）：`pytest -m "not integration"` 首次运行曾失败 1 项
  （test_player_condition_and_command，此前因缺 PyQt6 恒被跳过）：player.py
  变量赋值命令变量名未 rstrip 导致赋值静默失效，独立行为修复提交 fb8454e，
  回归用例随附；处置见 ledgers/dispositions.md。修复后离线测试全绿
  （539 passed, 1 skipped——基线 531 + 新增守卫 7 + 修复后转通过的 PyQt6 用例 1）。




## B1（小规则试点，2026-12-05）

### MeasurementRecord（B1 前测 / 后测）

- batch: B1 | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- 前测：目标规则合计 **12,660**（本批 7 条规则名下 32 条：reportDeprecated 5、
  reportImplicitStringConcatenation 13、reportInvalidCast 6、reportUnnecessaryCast 1、
  reportRedeclaration 3、reportCallInDefaultInitializer 3、reportUnusedImport 1）；
  非目标 error 级 0。
- 后测：目标规则合计 **12,626**；本批 7 条规则在两个检查单元均为 **0**；
  非目标 error 级 0；未退役目标规则的计数不增（逐规则对照前测摘录一致）。

### 本批处置与退役

- 处置记录：ledgers/dispositions.md B1 各行（7 条规则全部定性）；逐处忽略与
  cast 变更见 ledgers/suppressions.md（新增 added 行 1 处；object-hop 改写
  不改变收窄点位置）。
- 兼容性（S3）：doc_gen 再生仅 session.md 与 bilibili_api.md 两个预期文件；
  对外签名快照差集 = 2 处，均为 T014 缺陷修复的默认值表示变化
  （`new_sessions.begin_ts`：导入时刻 int → None 哨兵；`Danmaku.__init__.send_time`：
  同上），随独立 fix 提交登记评审；其余 1,596 个签名与 15 个 dataclass 零差异。
- 退役动作：reportDeprecated、reportImplicitStringConcatenation、reportInvalidCast、
  reportUnnecessaryCast、reportRedeclaration、reportCallInDefaultInitializer、
  reportUnusedImport 从两处配置同时移除并同步守卫常量（RETIRED_RULES 记 B1）；
  两处条目数 35 → 28 一致。

### B1 门禁、拦截验证与补记（S7 / T018）

- `uv run python scripts/lint.py` 全绿（exit 0）；`uv run pytest -m "not integration"`
  全绿：**541 passed**（基线 531 + 守卫 7 + 默认时间戳回归 2 + PyQt6 解锁 1）。
- 守卫探针：9 条已退役规则（B0 2 条 + B1 7 条）的探针在 base / adapter 两单元
  全部报出标记行（tests/test_offline_type_gate.py 7 passed）。
- 负向抽测（本轮落在**适配器**检查单元；与 B0 的基础包抽测轮换）：向
  `nonebot-adapter/.../scheduler.py` 注入 `cast(Any, 已为 Any 的表达式)` →
  `uv run python scripts/lint.py` 非零退出（exit 1），精确报出
  `scheduler.py:533:9 - warning: 当前已为 "Any" 类型，不需要调用 cast
  (reportUnnecessaryCast)`；还原后恢复全绿。同一条抽测违规与守卫探针
  （reportUnnecessaryCast 探针片段）报出同一规则与位置（门禁路径与探针路径
  等价，规格 FR-010）。
- 备注：B1 提交期间曾因 game.py 嵌套 cast 未过 ruff format 使首次提交被
  pre-commit 拦截，格式修正后按原定拆分重新提交（无内容差异）。

## B2（地基：容器类型参数 + 请求链路签名，2026-12-05）

### MeasurementRecord（B2 前测 / 后测）

- batch: B2 | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- 前测：目标规则合计 **12,626**；`reportMissingTypeArgument` 646（base 631 / adapter 15），
  逐文件分布 68 个文件（摘录：user.py 54、video.py 41、live.py 39、video_uploader.py 39、
  dynamic.py 36……）。
- 后测：目标规则合计 **1,893**（较前测下降 10,733，约 −85%）；`reportMissingTypeArgument`
  **0 / 0**；非目标 error 级诊断 **0**。
- 级联消退（research.md R1 预判兑现）：地基后未退役规则中 reportUnknownArgumentType/
  reportUnknownMemberType/reportUnknownVariableType 等大幅回落（裸 `dict` 参数化后
  Unknown 级联消失）；保留规则合计由 879 升至 8,539（reportAny / reportExplicitAny 随
  `dict[str, Any]` 注解的诚实呈现而上升——这两条为规格明示例外，不计入目标合计，
  research.md R2 已预期该形态）。
- 被掩盖诊断显形（R7）：计划内的 `utils/danmaku2ass.py` 连锁（约 36 条）**实测未显形**
  ——该文件在审计口径下现为零诊断（`reportAttributeAccessIssue` 0、
  `reportFunctionMemberAccess` 0）；`reportAssignmentType` 新显形 1 处
  （utils/AsyncEvent.py:136 的 `args = [{}]` 赋 list 给 tuple 形参）已就地真修为
  `args = ({},)`（解包调用语义逐位一致，零运行时变化）；audip_uploader 的
  Task 参数化补回 `| None` 后 0 error。`tests/test_offline_danmaku2ass.py` 回归快照
  随全量离线测试通过。
- 改写方式：仓库外临时 AST 工具按 UTF-8 字节偏移改写注解语境与 cast 首参
  （research.md R14），仅触碰类型表达式；请求链路源头签名（get_api / Api.update_* /
  request* / result* / AsyncEvent.dispatch，共 16 处）逐处手改。
- 兼容性（S3）：doc_gen 再生零漂移（docs/modules 的参数表类型源自 docstring 而非
  注解）；对外签名快照与 B1 差集为**空**（1,598 函数 / 15 dataclass 逐位一致）；
  `uv run pytest -m "not integration"` 541 passed。

### B2 收尾（S4–S7 / T029）

- 中间态断言核对：条目 28 → 27（两处一致）；目标规则合计 12,626 → 1,893 下降；
  `reportMissingTypeArgument` 0 / 0 后成对退役（RETIRED_RULES 记 B2）；非目标
  error 级诊断 0；已退役规则（B0/B1 共 9 条）恒为 0。
- 未退役规则计数回升登记（US2 场景 3）：`reportUnusedCallResult` 152 → 163
  （+11，地基后被掩盖调用结果显形，处置批次 **B6**）；`reportMissingParameterType`
  100 → 93、`reportUnusedParameter` 18 → 18（规划预估的回升未发生，实测以
  计数下降呈现——被掩盖参数缺注解显形的同时，源头签名补全消解了更多），
  处置批次维持 B3 / B6 不变；`reportUntypedFunctionDecorator` 等 9 处维持原值。
- 负向抽测（落在**基础包**检查单元）：向 `bilibili_api/emoji.py` 注入裸
  `-> dict:` 注解 → lint 非零退出（exit 1），精确报出
  `emoji.py:91:24 - error: "dict" 泛型类应有类型参数 (reportMissingTypeArgument)`；
  还原后恢复全绿。该规则已入守卫探针集（9 + 1 = 10 条已退役规则探针
  base / adapter 双单元报出）。
- 门禁：`uv run python scripts/lint.py` 全绿（exit 0）；离线测试全绿。

## B3（声明补全，2026-12-05）

### MeasurementRecord（B3 前测 / 后测）

- batch: B3 | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- 前测：目标规则合计 **1,483**；本批 5 条规则名下 391 条
  （reportUnannotatedClassAttribute 235、reportUninitializedInstanceVariable 59、
  reportMissingParameterType 93、reportMissingTypeStubs 4、reportUntypedFunctionDecorator 9——
  后者经 B2 的 Callable 参数化已提前归零，本批确认后按"就早不就晚"退役）。
- 后测：目标规则合计 **1,190**；本批 5 条规则两个检查单元均为 **0**；非目标
  error 级诊断 0。
- 兼容性（S3）：doc_gen 再生零漂移；签名快照差集为空（参数注解不在快照口径内）。
- 随批缺陷：VoteChoices.remove_choice 误用 list.remove（见 dispositions.md B3 行），
  回归用例随附；`uv run pytest -m "not integration"` 542 passed。
- 台账核对：源码 78 处规则级忽略 / 92 处 cast 与账本逐行一致（含 B1 消除的
  cast(Any) 行移除与 B2 宽化收窄点补记）。

### B3 收尾（S4–S7 / T039）

- 成对退役：reportUnannotatedClassAttribute、reportUninitializedInstanceVariable、
  reportMissingParameterType、reportUntypedFunctionDecorator、reportMissingTypeStubs
  （RETIRED_RULES 记 B3）；两处条目 27 → 22 一致；守卫探针 17 条已退役规则
  base / adapter 双单元报出（tests/test_offline_type_gate.py 7 passed）。
- 负向抽测（落在**适配器**检查单元）：向 packet.py 注入 `import brotli` →
  lint 非零退出，精确报出 `packet.py:288:8 - warning: 找不到 "brotli" 的存根文件
  (reportMissingTypeStubs)`；还原后门禁恢复全绿（exit 0）、离线测试 542 passed。
- 备注：首次两次注入因行尾格式被 ruff format 拦截（门禁链条更早失败），
  预格式化后复测命中目标规则。

## T069 宪章修订文案建议（实现代理起草，由维护者直接提交在 `dev`）

现文（原则 III 第 2 段）：

> 类型检查自 2026-11 特性 013（specs/013-basedpyright-migration）起由
> basedpyright 承接，版本 MUST 在 dev 组精确固定（`==`）；升级检查器
> 版本即显式变更，MUST 重跑实测并复核零容忍基线与降档表。检查锁定
> `recommended` 档（默认全量启用），`enableTypeIgnoreComments = true`
> 承接存量裸 `# type: ignore` 的行级抑制语义。

建议改为（措辞同步，零容忍语义不变）：

> 类型检查自 2026-11 特性 013（specs/013-basedpyright-migration）起由
> basedpyright 承接，版本 MUST 在 dev 组精确固定（`==`）；升级检查器
> 版本即显式变更，MUST 重跑实测并复核零容忍基线与降档表。检查锁定
> `recommended` 档（默认全量启用）；行级忽略注记已于 2026-12 特性 014
> （specs/014-basedpyright-downgrade-burndown）全部收编为规则级
> `# pyright: ignore[规则]` 并附理由，`enableTypeIgnoreComments = false`。

同段之下的降档表表述建议同步为：

> 类型零容忍由「recommended 档全量启用 + 规则降档表封闭枚举」承接：
> 降档表仅余 3 条明示例外（`reportAny` / `reportExplicitAny` /
> `reportImportCycles`），只减不增——移除条目（重新启用规则）为收紧可
> 随时进行；新增或放宽条目 MUST 在 PR 中附实测计数与理由并复核零容忍
> 基线，MUST NOT 无留痕放宽。

版本定级建议：**PATCH**（v1.5.0 → v1.5.1，措辞同步与澄清，无原则增删）。
提交信息形如 `docs: amend constitution to v1.5.1 行级忽略注记收编后的原则 III 措辞同步`；
评审期 Sync Impact Report 须在提交前移除；时点不晚于 B7 合入 `dev`。

补充建议（2026-12-06，T074 裁决为保留排除）：原则 III 可在同次修订中写明 vendored
第三方文件的范围边界，例如在类型零容忍条目末尾加一句：

> 受检范围以两处配置的 include / exclude 声明界定；vendored 第三方脚本（文件头
> 声明上游来源者）可经规格 Clarifications 裁决后显式排除，不计入豁免机制，其
> 运行时行为由离线回归快照保护。当前仅 `bilibili_api/utils/danmaku2ass.py` 一处。

是否纳入该句，以及纳入后的版本定级（仍为 PATCH，或因新增约束升为 MINOR），由
维护者决定。

## B4（未知类型收尾，2026-12-05）

### MeasurementRecord（B4 前测 / 后测）

- batch: B4 | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- 前测：目标规则合计 **1,190**；本批 4 条规则名下 548 条
  （reportUnknownArgumentType 133、reportUnknownMemberType 212、
  reportUnknownVariableType 195、reportUnknownParameterType 8）。
- 后测：目标规则合计 **580**；4 条规则两个检查单元均为 **0**；非目标
  error 级诊断 0。
- unmasked 口径（T046，B7 输入）：关闭行级忽略总开关后两口径差值
  **681** 条（全部规则集合），为 B7 收编批次的输入（后续批次数值变化
  不改写本行）。
- 修复手段概要：空容器与私有属性注解、TypeGuard 收窄助手、缺省返回类型
  补注解、无类型 / 存根退化第三方库（betterproto / AES / PyJWT / Pillow /
  qrcode_terminal / apscheduler）使用点的最小 Protocol 与单点 cast
  （13 处新增收窄点均附依据并入账）。新增 cast 见
  ledgers/suppressions.md 的 origin=added 行。
- 兼容性（S3）：doc_gen 再生零漂移；`uv run pytest -m "not integration"`
  542 passed（danmaku2ass 回归快照随测）。

### B4 收尾（S4–S7 / T046）

- 成对退役：reportUnknownArgumentType / reportUnknownMemberType /
  reportUnknownVariableType / reportUnknownParameterType
  （RETIRED_RULES 记 B4）；两处条目 22 → 18 一致；守卫探针 21 条已退役
  规则 base / adapter 双单元报出。
- 负向抽测（落在**基础包**检查单元）：向 emoji.py 注入未注解函数被调用
  场景 → lint 非零退出，报出 `emoji.py:96:12 - warning: 返回类型未知
  (reportUnknownVariableType)`；还原后门禁全绿、离线测试 542 passed。
- T045 存量 cast 复核完成：event.py 的 cast(Any, Casing.SNAKE) 收紧为
  cast(Casing, …)（betterproto 枚举成员值恰为函数，pyright 推断为值
  类型）；interactive_video.py 的 cast(int, restricted_eval) 复核结论
  入账（float 载荷为上游脚本自由度，运行时透传不变）。两处"待复核"
  标记清零。

## B5（覆写与设计约定，2026-12-06）

### MeasurementRecord（B5 前测 / 后测）

- batch: B5 | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- 前测：目标规则合计 **580**（即 B4 后测；本批 7 条规则启动基线名下
  207 条：reportImplicitOverride 134、reportMissingSuperCall 29、
  reportSelfClsParameterName 23、reportPrivateUsage 13、
  reportPrivateLocalImportUsage 4、reportUnsafeMultipleInheritance 3、
  reportImplicitAbstractClass 1）。
- 后测：目标规则合计 **380**；7 条规则两个检查单元均为 **0**
  （reportUnusedCallResult 135、reportIgnoreCommentWithoutRule 109、
  reportUnnecessaryTypeIgnoreComment 49、reportUnnecessaryComparison 30、
  reportUnnecessaryIsInstance 19、reportUnreachable 15、
  reportUnusedParameter 18、reportUnusedFunction 5）；非目标 error 级
  诊断 0。保留规则合计 8,901（reportAny 7,927、reportExplicitAny 959、
  reportImportCycles 15）。
- 修复手段概要：全库 151 处 `@override` 补标（typing_extensions.override，
  R6）；article.py（25）/ note.py（3）补 `super().__init__()`；伪枚举
  `_video_appeal` 23 个首参方法保留 cls 命名并逐处附依据
  （df15907）；适配器异常层次多继承逐处复核后保留既有设计并入账
  （778aa2c）；反爬层 `_api` ←→ `_anti_spider` 私有签名导入按宪章
  「反爬集中管理」逐行绑定双规则抑制（1f50af7，见下「修正」）。
- 兼容性（S3）：`Picture.to_biliapifile()` 公开别名新增（T052，3 处
  内部调用点改走公开名）；签名快照 b5 与登记的公开 API 变更一致；
  `uv run pytest -m "not integration"` 542 passed。

### B5 过程修正与文档链

- doc_gen 漏掉 360 行：mypy 缓存把 `@override` / `@property` 方法序列化为
  Decorator 节点（装饰器名不保留、`is_overload` 键存在且为 False），旧分支
  仅按 FuncDef 处理。修复为 `is_overload is not True` 的 Decorator 分支
  （61e4642）；文档先截断（ffe3564）后经 revert 链全量恢复（199ec67）。
- `_api` 多行导入的规则级忽略曾绑在语句行（不生效，假绿：hint 档在
  outputjson 口径不可见），改为绑定符号引用行（67b2018）。
- 台账修正（1f50af7）：HEAD 台账中 `_api.py` 的规则↔行号交叉错位
  （19/21 uninitialized ↔ 179/180 privateLocal 写反）按源码实况纠正；
  同时将两行忽略扩为
  `[reportPrivateLocalImportUsage, reportPrivateUsage]`（退役前语句级
  注记曾同时压住两规则，绑定行迁移后需显式并列）。账本核对脚本升级为
  `\|` 转义感知解析：suppress 122 / cast 105 与源码严格集合相等。

### B5 收尾（S4–S7 / T054）

- 成对退役：reportImplicitOverride / reportMissingSuperCall /
  reportSelfClsParameterName / reportPrivateUsage /
  reportPrivateLocalImportUsage / reportUnsafeMultipleInheritance /
  reportImplicitAbstractClass（RETIRED_RULES 记 B5）；两处条目
  18 → 11 一致；守卫探针 26 条已退役规则 base / adapter 双单元报出。
- 负向抽测：`test_retired_rules_probes_fire[base]`（含
  reportImplicitOverride 缺 @override 探针）与
  `[adapter]`（含 reportUnsafeMultipleInheritance 双继承探针）在真实
  配置下全部报出——7 passed；退役后 lint 全绿（两单元 0 errors /
  0 warnings / 0 notes）、离线测试 542 passed、docs 无漂移、打包边界
  校验通过。

## B6（可疑信号定性，2026-12-06）

### MeasurementRecord（B6 前测 / 后测）

- batch: B6 | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- 前测：目标规则合计 **380**（即 B5 后测；本批 6 条规则 B5 后测名下
  223 条：reportUnusedCallResult 135、reportIgnoreCommentWithoutRule
  与 reportUnnecessaryTypeIgnoreComment 为 B7 输入不计入、
  reportUnnecessaryComparison 30、reportUnnecessaryIsInstance 19、
  reportUnreachable 15、reportUnusedParameter 18、reportUnusedFunction 5）。
- 后测：目标规则合计 **157**；6 条规则两个检查单元均为 **0**
  （reportIgnoreCommentWithoutRule 108、reportUnnecessaryTypeIgnoreComment
  49，为 B7 输入）；非目标 error 级诊断 0。保留规则合计 8,900
  （reportAny 7,927、reportExplicitAny 958、reportImportCycles 15）。
- real_bugs（data-model.md Batch.real_bugs，均为独立提交 + 离线回归）：
  1. `User.get_user_fav_tag(pn, ps)` 分页参数被注释静默失效；端点
     官方支持分页 → 恢复下发（提交 ecfdce4，回归
     tests/test_offline_unused_param_fixes.py）。
  2. `parse_episode` EP / SS 两路径丢弃调用方 credential（同模块其余
     解析器均透传）→ 修复透传（提交 ecfdce4，回归同上）。
  3. `get_index_info` SCORE+ASC 非法组合校验失效（枚举与 `.value`
     字面值比较恒假，ValueError 从未触发）→ 修复为枚举比较（提交
     59713fa，回归 tests/test_offline_bangumi_index_guard.py）。
- dead-private 删除（全仓检索确认零引用后各自独立提交）：
  interactive_video.py 重复 var2dict（a250a1b）、user.py
  `__get_self_info` 连同 `__self_info` 缓存位（c80dc75）、
  _anti_spider.py 嵌套 gen_b_lsid（6c61092）；`_enc_dm` / `_enc_sign`
  按 R10 查证结论（dispositions.md B5 行）保留并逐处忽略（fae4a23）。
- redundant 显式丢弃：135 处协议性返回值统一 `_ = f()`（f8f0d00 基础包
  116 处 / dfa3b97 适配器 19 处；逐处复核未发现真实缺陷与注解校正点，
  dispositions.md B6 行汇总定性）。
- annotation 签名如实化：article img_el → `Tag | None`、ass page ×2、
  video page_index ×2、user get_self_coins credential、upload_cover
  cover → `Picture | str`、message.py 或链冗余 isinstance 移除
  （a38f90a + docs 4eebf4b）。
- design 守卫保留：39 + 2 处防御性判定逐处附依据入账；dynamic.py 两处
  不可达分支移除（零行为变化，作用域说明注释就地补充）（016d983）。
- 兼容性（S3）：签名放宽均为非破坏性（接受更多输入形态）；doc_gen
  再生零漂移；`uv run pytest -m "not integration"` 545 passed
  （新增 5 个回归用例）。

### B6 收尾（S4–S7 / T059）

- 成对退役：reportUnusedCallResult / reportUnnecessaryComparison /
  reportUnnecessaryIsInstance / reportUnreachable / reportUnusedParameter /
  reportUnusedFunction（RETIRED_RULES 记 B6）；两处条目 11 → 5 一致；
  守卫探针 34 条已退役规则 base / adapter 双单元报出。
- 负向抽测：`test_retired_rules_probes_fire[base]` / `[adapter]` 全部
  报出（含 base 的 reportUnusedCallResult / adapter 的
  reportUnusedParameter 探针）——7 passed；退役后 lint 全绿（两单元
  0 errors / 0 warnings / 0 notes）、离线测试 545 passed、docs 无漂移、
  打包边界校验通过。



## B7（忽略注记收编，2026-12-06）

### MeasurementRecord（B7 前测 / 后测）

- batch: B7 | checker: 1.40.2 | command: `uv run python scripts/type_gate_audit.py`
- 前测：目标规则合计 **157**（即 B6 后测；裸注记压制存量经 unmasked 口径
  逐行实测为 99 条——含已退役 unknown 家族 12 条与 retired 规则 4 条，
  高于规划估算的 86 条，见下「机制修正」）。
- 后测：目标规则合计 **0**——34 条目标规则两个检查单元全部为 0，
  降档表仅存 3 条保留规则（reportAny 7,932、reportExplicitAny 964、
  reportImportCycles 15，合计 8,911）；非目标 error 级诊断 0。
- 收编口径：`grep -rnE "#\s*type:\s*ignore" bilibili_api nonebot-adapter/nonebot`
  命中 **0**（收编前 111 处裸注记 + 3 处 mypy 规则名注记）。
- 账本一致核对：`# pyright: ignore` 源码 225 处 = suppress 行数 225；
  `cast(` 源码 109 处（去重按行）= cast 行数 109（B7 净变化：+4 新增
  收窄点入账，ass.py:165 既有收窄点行号平移）。

### 机制修正与真修（T060 清单）

- **行级忽略的语句级语义**：裸 `# type: ignore` 为 mypy 语义的整语句
  抑制——函数定义行上的裸注记会压制整个函数体内多行语句的诊断。T060
  按"诊断起报行 ∩ 注记行"的口径只测得 99 条，关闭总开关后另显形约
  771 条（集中在单一文件，见下条）。此偏差已按规格边缘情形
  "清单之外新报出的诊断 MUST 真修"处置，未扩充任何注记。
- **danmaku2ass.py 显形与排除**：该 vendored 上游脚本（文件头声明
  "update to the latest version"）自迁移前即持文件级裸注记，其"受检"
  自始为零诊断的等效不检查（R7 规划的约 36 条连锁在 B2 实测"未显形"
  即此因）。总开关关闭后整文件 36 err + 735 warn 显形；按有效范围
  等价原则改由根配置 `exclude` 显式排除（运行时行为由
  tests/test_offline_danmaku2ass.py 回归快照保护），配置内附说明注释。
- **清单内真修 12 行**（提交 8a5cedf；其中 video.py 行为修复为独立提交 41e6b8f；及批内修正，详见证
  ledgers/dispositions.md B7 行）：geetest 补 DocHandler.urlhandler /
  DocServer.base/.handler 类级注解（动态类属性注入）+ write 显式丢弃；
  video.py has_liked_danmaku 的 `",".join(ids)` 收 int 列表运行时必然
  TypeError——**行为修复**为逐项 str 化（回归
  tests/test_offline_unused_param_fixes.py 同批模式）；article bs4 循环
  变量 cast(Tag, e) 收窄（连锁消除 reportUnreachable / unknown）、
  figcaption 重复注解合并、typeshed Match.__getitem__ 不精确单点 cast；
  ass 请求载荷按契约收窄；session Event.content 补类级声明（B3 家族）
  并修 WELCOME 分支隐式 None 联合。
- **收编**：47 处仍在压制诊断的裸注记转为
  `# pyright: ignore[规则, …]` + 一行理由（origin = converted，规则
  集合 ⊆ 收编前清单）；53 处已无诊断的删除；mypy 规则名注记
  credential_store.py:25 → reportReturnType（转换）、cache_pool.py:161
  与 :204 → 一删一转（pyright 侧 :204 实有 reportAttributeAccessIssue）。
- **收编尾差**（退役触发显形的二阶清理，提交 92470b4）：规则退役后
  reportUnnecessaryTypeIgnoreComment 显形 12 处失效注记——其中
  bangumi:1375/1376、ass:85、geetest:83、parse_link:339 共 5 处确已无
  压制对象，注记与账本行一并删除；其余 7 处为该规则对"列表内个别
  多余成员"的按规则告警（def 行注记的语句级绑定使部分成员
  （reportExplicitAny / reportPrivateLocalImportUsage）确属多余）——
  就地收窄规则列表，保留实际压制成员。
- **负向抽测**：`# type: ignore` 形态在总开关关闭后结构性失效（注入
  探针无任何诊断报出，即"裸注记死亡"的验收本身）；规则级裸注记
  （`# pyright: ignore` 不带规则名）注入 upos.py 探针 → lint 非零退出
  并报出 reportIgnoreCommentWithoutRule；还原后恢复。
- **守卫说明**：两条忽略注记规则的探针在总开关关闭后按设计不再报出
  （检测对象失效），tests/test_offline_type_gate.py 以
  STRUCTURALLY_DEAD_RULES 常量显式豁免并注释缘由；配置守卫继续确保
  条目只减不增。

### B7 收尾（S4–S7 / T066）

- 成对退役：reportIgnoreCommentWithoutRule /
  reportUnnecessaryTypeIgnoreComment（RETIRED_RULES 记 B7）；两处条目
  5 → 3 一致；"尚未退役规则集合"恰为 3 条保留规则（reportAny /
  reportExplicitAny / reportImportCycles）；守卫探针 32 条已退役规则
  base / adapter 双单元报出（另 2 条结构性死规则豁免，见上）。
- 门禁：两检查单元 `uv run basedpyright` 均为 **0 error / 0 warning /
  0 notes**（enableTypeIgnoreComments = false）；ruff 全绿；
  `uv run pytest -m "not integration"` 545 passed；docs 无漂移；打包
  边界校验通过。

## B8（终态核对与治理文档，2026-12-06）

### T067 / T068 / T070 治理文档同步

- 保留条目注释刷新：根与适配器配置的 `reportAny`（7,932 = base 7,333 +
  adapter 599）、`reportExplicitAny`（964 = base 866 + adapter 98）、
  `reportImportCycles`（15）三行行尾注释载明终态实测计数与理由；两处
  配置节分组注释改述为终态（34 条目标规则退役史 + 封闭枚举只减不增 +
  检查器升级复核要求）。
- AGENTS.md：常驻命令登记 `scripts/type_gate_audit.py`（含检查器升级
  重跑要求）；「编码规范」类型检查条目改述终态（仅余 3 条明示例外、
  行级忽略总开关已关闭、注记唯一形态 `# pyright: ignore[规则, …]` +
  理由并入账）；零容忍语义不变。
- CHANGELOGS/UNRELEASED.md：新增特性 014 条目（降档表 37 → 3、34 条
  规则恢复默认、13,240 条被压制诊断清零、配套脚本与守卫用例、账本
  终态、忽略注记收编与总开关关闭、批内行为修复清单引用独立提交、
  运行时行为与 BILIBILI_API_VERSION 不变）。
- T069（维护者任务）：修订文案与版本定级建议（PATCH）已留档本文件
  「T069 宪章修订文案建议」节；按宪章开发工作流由维护者直接提交 `dev`，
  不在本功能分支序列内。

### T071 终态核对表

配置不变式（contracts/type-gate-config.md）：

- [x] 两处 `[tool.basedpyright]` 降档条目逐条一致，恰为 3 条保留例外
  （reportAny / reportExplicitAny / reportImportCycles）；
- [x] 受检范围与排除项除 vendored 第三方文件 `danmaku2ass.py` 的明示排除外不变
  （include 两单元各自源码根；该排除经规格 Clarifications 2026-12-06 裁定，见文末
  「Phase 9 收敛处置」）；
- [x] 无文件级严格度注释（受检源码无 `# pyright: strict` 等注释）；
- [x] 无基线文件（`git status --short` 仅有本批治理文档改动与不入库的
  registry 嵌套仓库）；
- [x] 检查器版本仍为 basedpyright==1.40.2（uv dev 组精确固定）；
- [x] `enableTypeIgnoreComments = false`（两处一致）。

终态断言：

- [x] `uv run python scripts/type_gate_audit.py`：34 条目标规则两个
  检查单元均为 **0**；非目标 error 级诊断 **0**；3 条保留规则终态计数
  单列（reportAny 7,932 / reportExplicitAny 964 / reportImportCycles 15）；
- [x] 两个检查单元 `uv run basedpyright` 均 **0 error / 0 warning /
  0 notes**；
- [x] `tests/test_offline_type_gate.py` 的"尚未退役规则集合"（ACTIVE_RULES）
  恰为 3 条保留规则（配置守卫通过，7 passed）；
- [x] `grep -rnE "#\s*type:\s*ignore" bilibili_api nonebot-adapter/nonebot`
  命中 **0**；
- [x] 审计可选口径（--unmasked，关闭行级忽略总开关）与常规口径逐规则
  差值 **0**（两口径合计一致：目标 0 / 保留 8,911）；
- [x] 账本与源码一致：`# pyright: ignore` 源码 225 处 = suppress 行 225，
  `cast(` 源码按行去重 109 处 = cast 行 109（集合严格相等）；
- [x] 运行时安装集合较启动基线无新增包（`uv lock` 解析 77 包、
  `uv lock --check` 通过、uv.lock 与已提交版本无差异；唯一声明变化为
  `typing-extensions` 由传递依赖转为直接依赖，安装集合不变）。

### T072 终态耗时（记录性指标）

| 指标 | B0（2026-12-05） | B8 终态（2026-12-06） |
|---|---|---|
| `time uv run python scripts/lint.py` 总耗时 | 36.1s | 36.7s |
| 审计 base 单元 timeInSec | 5.7s | 8.5s |
| 审计 adapter 单元 timeInSec | 2.7s | 3.6s |

说明：lint 总耗时基本持平（+0.6s）；审计两单元耗时的上升与诊断总数
下降并不矛盾——B0 时大量代码经 Any / 裸注记短路了类型推导，检查器
跳过了相应分析；终态全量代码真实参与推导（含 betterproto / bs4 边界
的局部展开），单次分析工作量增加属预期（记录性指标，非硬门槛）。

### T073 quickstart 场景 2–7 执行情况

- 场景 2（批次验收循环）：B1–B7 每批次的四步循环（审计测量 → 修复 /
  处置 → 成对退役 + 负向抽测 → 记账）均已在各批次节执行并留痕；
- 场景 3（终态验证）：五条命令全部按预期（见 T071 终态核对表）；
- 场景 4（负向抽测）：B0–B7 每批次各覆盖本批退役规则至少一条，base /
  adapter 双单元跨批次累计全覆盖（各批次节有记录）；B7 的规则级裸注记
  探针（upos.py 注入 → lint 非零 → 还原）见 B7 节；
- 场景 5（签名快照）：批次间快照 b0–b5 已留存于仓库外临时文件
  （工具不入库），差异均已逐条登记（B1 缺省值 None 哨兵、B5
  Picture.to_biliapifile 新增公开别名，各对应独立评审过的提交）；
- 场景 6（B7 专项）：收编前逐行实测 / 收编后规则集合 ⊆ 清单 / 关开关
  后两单元 0-0 / 探针报出，四步均已在 B7 节留痕；
- 场景 7（耗时记录）：见 T072 表；
- `uv run pytest -m "not integration"`：**545 passed**（B0 基线 531 + 7
  守卫用例 + 7 个批内回归用例；跳过数随凭据可用性，离线集合全绿）。

### B8 收尾（T067–T073）

- 治理文档、变更记录、账本与源码一致；两处配置各恰 3 条明示例外；
  终态核对表 12 项全部勾选。

## Phase 9 收敛处置（2026-12-06）

`$speckit-converge` 核验结论与 Phase 9 任务（T074–T083，见 tasks.md）的处置记录；本节只追加，不改写上文各批次的历史记录。核验时已复现：审计脚本 34 条目标规则两单元均为 0、保留规则 7,932 / 964 / 15、`--unmasked` 口径差值 0；两检查单元 0 error / 0 warning / 0 notes；离线测试 545 passed；重建 mypy 缓存后 `DOCS_DRIFT_STRICT=1` 门禁全绿。注意：切分支后 mypy 缓存会因 mtime 变化而落后，`scripts/lint.py` 在非严格模式下只提示不失败，漂移校验实际只覆盖 docstring 级——本地验证文档相关结论须带 `DOCS_DRIFT_STRICT=1`。

### T074 裁决：vendored 脚本的范围边界（路径 b）

- 裁决人：维护者（2026-12-06）。处置：保留根配置 `exclude` 对 `bilibili_api/utils/danmaku2ass.py` 的显式排除，经规格 Clarifications（2026-12-06）明示为 vendored 第三方文件的范围边界，按范围边界而非豁免机制管理。规格 FR-002(c) / FR-004、边缘情形"范围缩水诱惑" / "修复引发连锁" / "裸忽略注记下的隐藏诊断"与 `contracts/type-gate-config.md` 终态配置、配置不变式 3 已同步（提交 e1c1972）；根配置的说明注释改为引用本次裁决，规则行与受检范围声明未变。
- 依据复测：该文件的仓库外副本以真实配置检查报出 771 条诊断（36 error：`reportAttributeAccessIssue` 24、`reportFunctionMemberAccess` 9、`reportArgumentType` / `reportMissingTypeArgument` / `reportOptionalMemberAccess` 各 1；735 warning，其中 734 条落在 6 条已退役目标规则名下）。直接以显式路径检查仓库内的被排除文件会得到 0（显式路径并不绕过 exclude）。启动基线 13,240 条不含该文件（基线时即被文件级裸注记压制），SC-001 / SC-002 口径不变。
- 记录更正：B2 节"计划内的 `utils/danmaku2ass.py` 连锁实测未显形"实为被文件级裸注记遮蔽，并非不存在；T027"就地真修"的前提由本次裁决取代，其勾选按裁决后的规格理解。T071 核对表"受检范围与排除项"一项已改为如实表述（T081 第 (1)(2) 项随之了结）。

### T075 裁决：行为修复拆为独立提交（路径 a）

- 裁决人：维护者（2026-12-06）。处置：改写功能分支历史，把两处混装于类型提交的行为修复拆为独立提交。拆分点（`b50b74f`）之前的 22 个提交对象未变；改写后 `dev` 之上共 66 个提交（原 64 + 拆出的 2 笔）；最终树与改写前相比仅新增 `tests/test_offline_has_liked_danmakus.py`。改写前的完整历史留存于本地引用 `backup/014-pre-split-20261206`（不入远端）。
- `fix(vote)` d6d03b1：`VoteChoices.remove_choice` 按索引删除，附回归用例 `tests/test_offline_vote_choices.py`（在该提交的父提交上运行以 `ValueError` 失败，修复后通过）。原混装于 B3 声明补全提交（旧 ce66363 → 新 ba7a98b，仅余类型修复，保留原作者时间）。
- `fix(video)` 41e6b8f：`Video.has_liked_danmakus` 的 `ids` 逐项 str 化，附回归用例 `tests/test_offline_has_liked_danmakus.py`（在父提交上两条用例均以 `TypeError` 失败，修复后通过）。原混装于 B7 隐藏诊断真修提交（旧 bba1fd4 → 新 8a5cedf，余下 11 处类型层真修）。
- 提交引用已同步：本文件、`ledgers/dispositions.md`、`CHANGELOGS/UNRELEASED.md` 与 tasks.md 中仍开放的条目一律改引新 hash（行的定性未变）；tasks.md 的 T075 条目保留旧 hash，因其记述的是改写前的历史事实。
- 记录更正：B7 节"`has_liked_danmaku` 回归见 `tests/test_offline_unused_param_fixes.py` 同批模式"不实（该文件由另一提交创建、不含此例），以 T077 为准。`CHANGELOGS/UNRELEASED.md`"批内行为修复"清单已改为与事实一致（T081 第 (5) 项随之了结）。

### T077 回归用例

- 新增 `tests/test_offline_has_liked_danmakus.py`（2 条，离线、不触网、不用凭据）：整数 id 列表下发的 `ids` 为 `"111,222,333"` 且 `oid` 取自 `cid`；int / str 混合形态拼接结果等价。随 `fix(video)` 41e6b8f 交付。

### 改写后复验

- `DOCS_DRIFT_STRICT=1 uv run python scripts/lint.py`：全绿（先以 `mypy==1.18.2` 的 stubgen 重建缓存），两检查单元 0 error / 0 warning / 0 notes，`docs/modules/` 无漂移，打包边界校验通过。
- `uv run pytest -m "not integration"`：**547 passed**（545 + T077 新增 2 条），290 deselected。
- `uv run python scripts/type_gate_audit.py`：34 条目标规则两单元均为 0；保留规则 7,932 / 964 / 15；非目标 error 级诊断 0。

### 提交历史改写对照（旧 → 新）

`b50b74f` 及更早的 22 个提交对象未变，不在此列。另：B0 节原引 `c828de1` 为早先一次变基遗留的失效引用（不在任何引用可达的历史内），按 patch-id 与作者时间对应现役提交 `2adfe2c`，一并更正。

| 旧 hash | 新 hash | 提交 |
|---|---|---|
| （拆出） | d6d03b1 | fix(vote): VoteChoices.remove_choice 以索引误用 list.remove 导致必抛 ValueError |
| ce66363 | ba7a98b（类型层余项）/ d6d03b1（行为修复） | refactor(types): B3 声明补全——类属性、实例变量、参数类型与无类型依赖包装 |
| a545ba7 | 5f51da6 | docs(spec): B3 台账（前后测量、缺陷处置与账本核对） |
| ea5592f | 43b6ae4 | build(types): B3 成对退役 5 条声明类规则条目 |
| 275fc23 | 4a4cf2d | build(deps): 声明 typing-extensions>=4.6.0 为直接依赖 |
| b0cab95 | df15907 | refactor(types): B5 设计约定处置——_video_appeal 伪枚举成员方法首参保留 |
| 8cf53d4 | 778aa2c | refactor(types): B5 设计约定处置——适配器异常多继承逐处忽略 |
| 0b32711 | ebe89e6 | docs(spec): 起草 T069 宪章修订文案与版本定级建议 |
| c9db3d7 | ff13e4a | refactor(types): B4 未知类型收尾——四条规则两检查单元清零 |
| f29c462 | ff9e84f | refactor(types): T045 存量 cast 收窄点复核——待复核条目清零 |
| 8740208 | 5cddfa1 | build(types): B4 成对退役 4 条未知类型规则条目 |
| 9b023c8 | a9aa983 | docs(spec): 勾选 B4 任务清单（T040-T046） |
| 62507d3 | bc2aaeb | refactor(types): B5 覆写与设计约定——七条规则两检查单元清零 |
| cea29c9 | ffe3564 | docs: B5 docstring 与公开别名变更后重新生成 API 文档 |
| ce02b2b | 61e4642 | fix(scripts): doc_gen 支持非静态 Decorator 节点的文档生成 |
| 40f4917 | 199ec67 | docs: B5 @override 补标与 Picture.to_biliapifile 后重新生成 API 文档 |
| 45cf520 | 67b2018 | fix(types): _api 多行导入忽略注记绑定至符号引用行并同步台账 |
| d6d7ca9 | 1f50af7 | fix(types): _api 私有签名导入补 reportPrivateUsage 抑制并纠正台账规则错位 |
| 950045c | 92537f2 | build(types): B5 成对退役 7 条覆写与设计约定条目 |
| 7d4b5bf | c0d6835 | docs(spec): B5 台账与验收记账，勾选任务清单（T047-T054） |
| 217108a | 8debe59 | docs(spec): B5 处置账本登记 R10 查证结论（供 T055 使用） |
| f56f8dc | a250a1b | refactor: 删除 interactive_video 未使用的重复 var2dict 定义 |
| 4c67be2 | c80dc75 | refactor: 删除 User 未使用的私有缓存方法 __get_self_info |
| b51d357 | 6c61092 | refactor: 删除 _anti_spider 未使用的 gen_b_lsid 嵌套函数 |
| dc602a4 | fae4a23 | docs(spec): T055 台账补记——_enc 工具盲区忽略入账与删除后行号同步 |
| 6d35581 | ecfdce4 | fix: 用户关注 Tag 分页参数与 parse_episode 凭据透传恢复生效 |
| 718b34d | 781912b | refactor(types): B6 T056 未使用参数处置——缺陷修复入账与回调占位逐处忽略 |
| fe8b828 | f8f0d00 | refactor(types): B6 T057 协议性返回值显式丢弃——基础包 116 处 |
| 7dec99a | dfa3b97 | refactor(types): B6 T057 协议性返回值显式丢弃——适配器 19 处 |
| 565fabe | e9a4cba | docs(spec): T057 处置记录——135 处协议性返回值定性为有意丢弃 |
| 4b73d10 | 59713fa | fix: 番剧索引 SCORE+ASC 组合校验失效（枚举与字面值比较恒假） |
| 73dcea0 | a38f90a | refactor(types): B6 T058 防御性 None 判定的签名如实化——6 处注解校正 |
| 6780363 | 4eebf4b | docs: B6 签名如实化（page / page_index / credential 可空性）后重新生成 API 文档 |
| 89fd77b | 016d983 | refactor(types): B6 T058 恒真判定处置与不可达守卫保留 |
| d06c29b | faca110 | docs(spec): T058 台账与处置记录——比较 / isinstance / 不可达三分定性 |
| d25deb1 | 4c676e3 | build(types): B6 成对退役 6 条可疑信号规则条目 |
| f722d8a | 2f09fd1 | docs(spec): B6 验收记账与任务清单勾选（T055-T059） |
| （拆出） | 41e6b8f | fix(video): has_liked_danmakus 的 ids 为整数列表时拼接必抛 TypeError |
| bba1fd4 | 8a5cedf（类型层余项）/ 41e6b8f（行为修复） | fix(types): B7 裸忽略注记下的隐藏诊断真修——geetest 类属性声明、ids 序列化等 12 处 |
| 1b83ba6 | ed1e47f | refactor(types): B7 收编——裸忽略注记转规则级注记并关闭行级忽略总开关 |
| 41bfac3 | 92470b4 | build(types): B7 成对退役最后 2 条忽略注记规则条目（条目 5 -> 3） |
| 77ce075 | a167678 | docs(spec): B7 验收记账与任务清单勾选（T060-T066） |
| 5a2ebf7 | 6d686bc | docs: B8 终态治理——保留条目注释、AGENTS.md、变更记录与终态核对表 |
| 95f54ca | e741c05 | docs(spec): 追加 Phase 9 收敛任务（T074–T083） |
| c828de1 | 2adfe2c | 早先变基遗留的失效引用，按 patch-id 对应现役提交 |

### T078 抑制账本错挂更正与核对口径扩展

- 收敛核验发现 14 行账目位置正确但属性错挂（账本 `rules` ≠ 源码该行实际注记），其中 2 行（L13 `bangumi.py:1070`、L605 `geetest.py:133`）所载规则在对应文件中已不存在（过期行）。已逐行按源码实况更正规则 / 依据 / 类别 / origin（提交 52c85ec），过期行原文删除并留档于 `ledgers/suppressions.md` 文末「更正行」节；另 9 行"同上"依据链因锚点行更正而重新锚定（bangumi 覆写链 L20–L35 原以过期行 L13 为锚且方法名整体错位一位、L44 dedeuserid 哨兵锚、L50 ws_send 依据锚、L567 适配器多继承锚），定性不变。
- `_live_danmaku.py` 的 893 / 913 两处 `reportArgumentType` 注记补对应就地理由（原相邻注释仅解释 `__ws` 初始化时序）：原因确认为 `ws_send` 首参存根为 `int` 连接编号而 `__ws: int | None`（建连前为 None），调用点时序保证已建连；注记行随注释插入下移至 894 / 915，账本 location 同步。
- 核对口径扩展（T078 要求）：不止于位置集合与条数——逐位置比对注记规则名与账本 `rules` 列（tokenize 识别注记与 `cast(` 调用位置；检索式 `cast(` 计数含非调用命中不可用；核对脚本为仓库外临时工具，不入库）。2026-12-06 复跑核对：**suppress 232 处 / cast 109 处与源码一一对应，规则名不一致 0 处、位置差集 0**。账本头部登记新口径。
- 计数更正（T081 第 (4) 项）：B7 节"源码 225 处 = suppress 行数 225"、T071 核对表与 CHANGELOG 所载 225 均为旧值——按提交快照实测，B7 收编（ed1e47f）后账本 237 行、二阶清理（92470b4）删除 5 处失效注记后为 **232** 行，此后无净变化；225 与任一提交快照均不符，系记账时的过期实测。现行实测 232 处 / cast 109 处（逐位置核对通过），CHANGELOG 已按此更正（历史节按"只追加不改写"保留原文）。

### T079 忽略注记规则探针重新校准

- 收敛核验推翻 B7 节「守卫说明」的前提：`enableTypeIgnoreComments = false` 后失效的只是 `# type: ignore` 这一种写法，两条忽略注记规则本身仍会报出（实测，base / adapter 两单元一致：`y = undefined_name  # pyright: ignore` → reportIgnoreCommentWithoutRule；`w: int = 1  # pyright: ignore[reportUndefinedVariable]` → reportUnnecessaryTypeIgnoreComment）。`tests/test_offline_type_gate.py` 两段探针已改为上述仍会报出的写法（`# VIOLATION` 标记随行），`STRUCTURALLY_DEAD_RULES` 常量与跳过分支删除，"按设计不再报出 / 检测对象失效"的注释一并更正（提交 7713177）。
- 验收：`uv run pytest tests/test_offline_type_gate.py` **7 passed**——34 条已退役规则（含两条忽略注记规则）的探针在 base / adapter 两单元全部报出。B7 节"守卫探针 32 条报出（另 2 条结构性死规则豁免）"、"守卫说明"段与 T073 场景 6 第 4 步的历史表述按本节更正理解：当时探针确未报出，但原因为片段写法失效而非规则结构性恒 0；现探针全量报出，FR-010 的拦截验证对全部 34 条规则成立。

### T080 get_self_coins 签名回退

- 提交 a38f90a（B6 T058 签名如实化）把 `get_self_coins(credential: Credential)` 改为 `Credential | None = None`（必填 → 带默认值），超出"校正注解为 `| None`"的授权且未在签名快照差集逐条登记。按任务优先处置回退默认值（提交 c518e91）：现签名为 `get_self_coins(credential: Credential | None)`——必填形态恢复、可空性注解如实化与 None 分支处理保留。对外默认值表与 dev 基线一致：T014 已登记的 `Danmaku.__init__.send_time` / `new_sessions.begin_ts` 两处之外，公开默认值净变化 **0**。验收见下「Phase 9 收敛复验」。

### T082 适配器保留条目行尾注释补全

- `nonebot-adapter/pyproject.toml` 的 `reportAny` / `reportExplicitAny` / `reportImportCycles` 三行补行尾注释（提交 2be7251）：计数与理由与根配置逐条一致（7,932 = base 7,333 / adapter 599；964 = base 866 / adapter 98；15，均为 2026-12-06 终态实测），契约"两处配置每条行尾注释载明终态实测计数与保留理由"达成；配置守卫通过。

### T083 审计脚本"已退役规则"输出修正

- `print_report` 的 retired 列表原由 `ALL_RULES`（恒等于保留 + 目标全集）剔除得到，结构性恒空，34 条规则退役后的终态仍打印"（尚未有规则退役）"，与事实相反。改为按"规则在 `TARGET_RULES` 中且已不在任一检查单元配置节出现"推导（提交 70cffbf；计数已由上方目标块按默认严重度输出，该块仅作归档展示）。终态实测打印 34 条已退役规则、退出码 0；`uv run ruff check ./scripts/` 通过；脚本运行后 `git status --short` 无临时配置残留。

### Phase 9 收敛复验（T078–T083 完成后，2026-12-06）

- `uv run python scripts/type_gate_audit.py`：34 条目标规则两个检查单元均为 **0**；保留规则 reportAny **7,932**（base 7,333 / adapter 599）/ reportExplicitAny **964**（base 866 / adapter 98）/ reportImportCycles **15**；非目标 error 级诊断 **0**；退出码 0。
- `uv run pytest tests/test_offline_type_gate.py`：**7 passed**（配置守卫 + 34 条已退役规则探针双单元全量报出 + 杂散防护 + 防呆）。
- `uv run pytest -m "not integration"`：**547 passed, 290 deselected**（离线集合全绿，基线维持）。
- `uv run python scripts/lint.py`：**全绿（退出码 0）**——ruff format / check、两检查单元 basedpyright 0 error / 0 warning / 0 notes、docs/modules 无漂移（非严格模式的 mypy 缓存提示为已知现象，见本节开头说明）、打包边界校验通过。
- 账本逐位置核对（T078 扩展口径）：suppress 232 / cast 109，规则名不一致 0、位置差集 0。
- T076（宪章 III 措辞修订）仍开放：维护者任务，直接提交在 `dev`，修订文案见「T069 宪章修订文案建议」节。

### T069 / T076 宪章修订完成（v1.5.1，2026-12-06）

- 维护者已在 `dev` 直接提交宪章修订（提交 c046662，独立提交且只含宪章文件，Sync Impact Report 按治理要求未入文件）：原则 III 第 2 段按「T069 宪章修订文案建议」改为行级忽略注记收编后的措辞（行级忽略注记经特性 014 全部收编为规则级 `# pyright: ignore[规则, …]` 并附理由，`enableTypeIgnoreComments` 已置 `false`，裸 `# type: ignore` 形态失效）；降档表表述同步为终态「仅余 3 条明示例外（`reportAny` / `reportExplicitAny` / `reportImportCycles`）、只减不增」；按 T074 裁决一并写入 vendored 第三方脚本范围边界（受检范围以两处配置 include / exclude 声明界定，当前仅 `bilibili_api/utils/danmaku2ass.py`，不计入豁免机制，运行时行为由离线回归快照保护）；原则 III Rationale 同步补 vendored 承接半句。
- 版本定级 PATCH（v1.5.0 → v1.5.1）：措辞同步与 T074 既有裁决的成文化，零容忍语义不变、无原则增删；「T069 宪章修订文案建议」补充建议中「或因新增约束升为 MINOR」未采纳——该句未创设新许可，仅把已裁决的范围边界入宪。
- 上一节末行「T076 仍开放」按本节更正理解；tasks.md 的 T069 / T076 复选框随本记录勾选（同一事项，不重复计工）。FR-012「合入前宪章原文与门禁配置不一致」缺口关闭：宪章 v1.5.1 与两处 `[tool.basedpyright]` 配置（`enableTypeIgnoreComments = false`、3 条保留例外、vendored exclude）一致。
- dev 提交前门禁实测（dev 规范环境，dev lockfile 不含 PyQt6 / fastapi）：`uv run python scripts/lint.py` 全绿——ruff、basedpyright 0 error、docs/modules 无漂移、打包边界通过。测量备注：共享 `.venv` / `.mypy_cache` 的跨分支残留会产生伪信号——PyQt6 stub 令 dev 树在 `tools/ivitools/player.py` 报出特性 014 已修复的 2 处 error（`reportArgumentType` / `reportAttributeAccessIssue`），feature 状态的 mypy 缓存令 doc_gen 在 `Picture.to_biliapifile`（B5 新增公开别名）上崩溃；显式 `uv sync` 剔除孤儿包并按 lint 流程重建 mypy 缓存后全绿，两处均为环境残留而非 dev 树问题。

### T084 / T085 账本 cast 目标类型与依据更正、就地依据补全（2026-12-06）

- T084：在 T078 口径（位置集合 / 条数 / suppress 规则名）之外，逐位置比对「源码 cast 目标表达式 + 就地注释」，发现 cast 段 8 行位置正确但目标类型 / 依据错挂：game.py 2 行目标与依据整体互换（:213 `object` 中转 / :229 `bytes`）、login_v2.py 3 行目标与依据轮转（:497 qrcode `Callable` / :532 WEB poll `dict` / :557 TV 轮询 `dict`）、session.py 2 行互换（:540 apscheduler `Callable` / :583 撤回事件 `dict[Any, Event]`）、`_video_download.py:451` 目标由 `list[VideoQuality]` 改为源码实际的宽联合列表。已逐行按源码实况更正，历史原文留档于 `ledgers/suppressions.md`「更正行（2026-12-06，T084 / T085）」节；origin 随收窄点归属同步（game.py:213 added / :229 legacy、login_v2.py:497 added / :557 legacy），session 两行均 added 仅对调目标 / 依据。
- 扩展口径下的附带更正 4 行：`session.py:640`、`utils/credential_store_sqlite.py:422`、`utils/picture.py:245`、`utils/user_render_data.py:35` 的收窄机制原写作 `getattr 单点收窄`，源码为直接成员访问、就地注释为"约定第 6 节第三方单点收窄"，逐行改为 `第三方单点收窄`；`utils/_third_party_wrappers.py:15` / `:16` 保留 `getattr` 措辞（就地注释原文如此，账本与注释一致；该注释与代码的直接成员访问形态不符属源码注释既有瑕疵，本任务不得改动源码）。
- T085：`bilibili_api/ass.py` 原 :84 的 B7 新增 cast 无就地依据注释、下一行尾随"同上：Any 载荷直传的既有运行形态"无锚点。已在 cast 上方补一行就地依据（字幕数据接口 raw=True 响应恒为 JSON 对象、client 层诚实返回联合、唯一收窄点），删除悬空"同上"尾注，账本 basis 与之一致（B7 标签保留）；注释行插入使 cast 与后续行下移 1 行，账本 location 同步（:84 → :85、:166 → :167、:586 → :587、:590 → :591、:666 → :667、:670 → :671）。改动仅为注释，无类型 / 运行时行为变化。复核补充：同一尾注短语在 `bilibili_api/utils/parse_link.py:341` 另有一处（挂于 `parse_link()` 调用、非 cast 收窄点），不属本任务范围，未改动。
- 核对口径扩展（T084 要求）：目标类型取源码 `cast(第一实参)` 归一化比对（账本可用完整表达式、根类型或"根类型 + 联合后缀"缩写）；依据取语句就地锚点（紧邻上方注释块、语句内注释、紧邻上一同类语句共用注释块、所在函数 docstring），账本 `basis` 与锚点须同指一个收窄点（归一化包含或相似度 ≥ 0.5），未达阈值者逐条人工裁决。核对工具为仓库外临时脚本（tokenize 识别注记与 `cast(` 调用位置、ast 解析 cast 第一实参），不入库。
- 复跑结果（四项 0 差异）：**suppress 232 处 / cast 109 处，位置集合差集 0、条数差集 0、suppress 规则名不一致 0、cast 目标类型不一致 0、依据错挂 0**——109 处依据中 103 处经自动比对通过，6 处经人工裁决为同一收窄点的不同措辞（article.py:362 / :371、game.py:213、login_v2.py:54、utils/_api.py:473、utils/_third_party_wrappers.py:16，裁决理由见账本更正节）。账本头部「核对口径」节已登记新口径与本次结果。
- 门禁与离线测试：`uv run python scripts/lint.py` **全绿（退出码 0）**——ruff format / check、两检查单元 basedpyright 0 error / 0 warning / 0 notes、docs/modules 无漂移（mypy 缓存因 ass.py 改动提示落后 1 个源文件，属已知现象，漂移校验实际仅覆盖 docstring 级；本次未改 docstring）、打包边界校验通过；`uv run pytest -m "not integration"` **547 passed, 290 deselected**（与 Phase 9 复验基线一致）。

### dev 同步与 Python 3.10 CI 维护修复（2026-12-06）

- 合并 `dev`（`f5c03dd`，无冲突）：c046662 宪章 v1.5.1、41fef55 AGENTS 远端 dev 现状修正、29fd496 适配器 `TypedDict` 改从 `typing_extensions` 导入、bc1c847 `GoldRankBroadcast` 自引用列表改直接类引用（生成后处理）、7b00364 `__wss` 显式 `[bool]` 注解（取代 88b9a0d 的 3.10 专用 cast）。
- Python 3.10 兼容问题与修复：`AioHTTPClient` 的裸 `ClientWebSocketResponse` 在 3.10 推断为 `[bool]`、与默认 `[Literal[True]]` 不兼容（lint 报 `reportArgumentType`），而 88b9a0d 的归一 cast 在 3.12+ 又被 `reportUnnecessaryCast` 判为多余——最终以 `__wss: dict[int, aiohttp.ClientWebSocketResponse[bool]]` 显式参数化，协变参数下两版本均可赋值，无需 cast 或逐处抑制（`__init__` 内属性注解不在运行时求值，行为零变化）。另两处为 main / dev 既有问题：pydantic 2.14 在 Python < 3.12 拒绝 `typing.TypedDict`（29fd496），betterproto 1.2.5 在 3.10 不解析 GenericAlias 内嵌字符串前向引用（bc1c847，生成后处理）；修复后 3.10 收集期错误与帧回放失败均消除。
- 账本：最终树无新增 cast，**suppress 232 / cast 109 不变**；逐位置核对（位置集合 / 条数 / suppress 规则名 / cast 目标类型与依据）四项 0 差异，复跑通过。
- 复验：`DOCS_DRIFT_STRICT=1 uv run python scripts/lint.py` **全绿（退出码 0）**（两检查单元 0 error / 0 warning / 0 notes、docs/modules 无漂移、打包边界通过）；`uv run pytest -m "not integration"` **3.12 547 passed**、**3.10 547 passed**（Windows 含 PyQt6；Linux CI 无 libEGL 时 `test_player_condition_and_command` 按 235fe9d 的条件 skip 语义处理）。
