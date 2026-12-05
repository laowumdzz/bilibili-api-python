# Data Model: 清零 Basedpyright 降档表存量

**Feature**: 014-basedpyright-downgrade-burndown | **Date**: 2026-12-05
**依据**: [spec.md](spec.md)（实体定义）、[research.md](research.md)（实测计数）

本特性不引入运行时数据存储。所涉及的"数据"是**过程台账**与**配置状态**：
降档条目的退役状态、被压制诊断存量、批次、抑制与收窄账本、处置记录、测量
记录，以及把它们固化为断言的守卫用例。本文档定义这些实体的字段、状态机与
存储位置。

## 实体

### RuleEntry（降档条目）

两处 `[tool.basedpyright]` 配置中的规则放宽条目。两条配置的条目集合 MUST
完全一致（规格 FR-004），因此一个 RuleEntry 同时代表两处。

| 字段 | 说明 | 示例 |
|---|---|---|
| rule | 规则名 | reportUnusedImport |
| default_severity | recommended 档默认严重度 | warning / error |
| baseline | 2026-12-05 强制全量测量计数（基础包 + 适配器） | 1 |
| state | 见状态机 | DOWNGRADED |
| reason | 降档理由（存在时）或保留理由（明示例外） | — |
| retired_in | 退役所在批次 | B1 |

状态机：

```text
DOWNGRADED ──(两处配置下诊断均为 0；同批次移除两处条目)──► RETIRED
DOWNGRADED ──(规格明示例外：reportAny / reportExplicitAny / reportImportCycles)──► RETAINED
RETIRED   : 规则以默认严重度生效，任何新诊断直接阻断门禁
RETAINED  : 长期保留的全局降档，配置注释 MUST 载明终态实测计数与理由
```

约束（规格 FR-003 / FR-004 / SC-001）：
- 任一时刻每条规则 MUST 处于三态之一（`RETAINED` 是规格 FR-004"条目存在"态
  的子态，仅供明示例外登记；对外仍是条目存在 / 已移除两态）；RETIRED MUST NOT
  回到 DOWNGRADED（新增条目即违规，由守卫用例拦截）。
- "诊断为 0"与"条目移除"成对，MUST NOT 跨批次（`PENDING` 态不存在）。
- 两处配置条目数：启动 37 → 终态 3；逐批不增。

### DiagnosticInstance（诊断实例）

验收计数的原子单位，由强制全量测量产生。

| 字段 | 说明 |
|---|---|
| rule | 规则名 |
| unit | 检查单元：base（基础包）/ adapter（适配器） |
| file / line | 位置（`reportImportCycles` 为文件级、无行号，不在清零范围） |
| hidden_by | `none` / `bare-ignore`（被裸行级忽略注记压制）/ `partial-signature`（被尚未补全类型的签名掩盖） |

约束：基线只包含 `hidden_by = none` 的实例，因此是下界（research.md R7、
R8）。每批次 MUST 重新测量，不得沿用上一批的数字。`partial-signature` 的实例在源头签名补全后转入 `none` 并计入所在批次的后测，由此产生的未退役规则计数回升按规格登记；`bare-ignore` 的实例在常规口径下不可见，只在收编该行注记时显形。

### Batch（批次）

一次独立可合入的交付单元（规格 Key Entities）。

| 字段 | 说明 |
|---|---|
| id | B0–B8 |
| scope | 覆盖的规则与文件范围 |
| rules_targeted | 本批计划退役的规则集合 |
| expected_delta | 预期下降量（依实测分布估算，允许修正） |
| carry | 同批成对完成的退役动作 |
| real_bugs | 批内发现并拆分处置的缺陷（引用独立提交） |
| evidence | 验收证据：审计脚本输出、门禁与离线测试结果、探针更新 |

### SuppressionEntry / NarrowingEntry（抑制与收窄账本）

逐处规则级忽略注记与带依据的 `cast` 收窄点的清单，与源码一一对应（规格
FR-005 / FR-006 / SC-004）。

| 字段 | 说明 |
|---|---|
| kind | `suppress`（规则级忽略注记）/ `cast`（带依据的收窄） |
| location | 文件:行 |
| rules | 被抑制的规则（`suppress`）/ 收窄的目标类型（`cast`） |
| category | `design`（有意设计）/ `third-party`（第三方类型信息缺失或工具限制）/ `narrow`（有依据的收窄） |
| basis | 理由或依据（与源码内注释一致） |
| origin | `legacy`（特性 013 留存）/ `converted`（由裸注记收编）/ `added`（本特性新增，MUST 落在启动基线已有站点上） |

约束：
- `added` 的 `suppress` MUST NOT 落在修复过程中新出现的诊断上（规格
  FR-005）；`converted` 的规则集合 MUST NOT 大于收编前该行实际被压制的
  规则集合。
- 账本条目数 MUST 等于源码中的注记 / 收窄点数（SC-004）。

### DispositionRecord（处置记录）

对"代码行为可疑"诊断逐条定性的结果（规格 FR-007 / 用户故事 4）。

| 字段 | 说明 |
|---|---|
| location | 文件:行 |
| rule | 规则名 |
| class | 见下方取值 |
| action | 处置：消除信号 / 独立修复提交哈希 / 入账引用 |
| compat_impact | 无 / 类型层纠错 / 行为修复（附兼容评估） |

`class` 取值：`cascade`（随源头修复消失）、`annotation`（注解校正即可）、
`redundant`（冗余代码，零行为变化消除）、`dead-private`（删除私有死代码，
独立提交）、`defect`（真实缺陷，独立修复 + 离线回归用例）、`design`（有意
设计，逐处忽略入账）、`signature-compat`（公开签名上的占位，保留并入账）。

### MeasurementRecord（测量记录）

| 字段 | 说明 |
|---|---|
| batch | 批次号（基线记为 B0-start） |
| unit | base / adapter |
| counts | 规则 → 数量（目标规则强制为 error；3 条保留规则单列为 warning） |
| totals | 目标规则合计；非目标 error 级诊断合计 MUST 为 0 |
| checker | basedpyright 版本（特性期间恒为 1.40.2） |
| command | `uv run python scripts/type_gate_audit.py` |
| unmasked_counts（可选） | 临时关闭行级忽略总开关口径（`enableTypeIgnoreComments = false`）的逐规则计数；与 `counts` 的差值即被裸注记压制的存量（`DiagnosticInstance.hidden_by = bare-ignore`） |

约束：同一批次内"后"相对"前"：目标规则合计下降、已退役
规则保持为 0、未退役目标规则的计数不增；因签名补全而显形的被掩盖诊断
（`DiagnosticInstance.hidden_by = partial-signature`）所导致的回升除外，
须登记规则、数量与处置批次（规格 FR-009、US2 独立测试与场景 3）。

### ProbeSnippet（拦截探针）

守卫用例中每条可退役规则对应的最小违规片段。

| 字段 | 说明 |
|---|---|
| rule | 规则名 |
| snippet | 片段文本（以字符串形式存放于用例模块，运行时写入临时目录） |
| expect_line | 预期报出的行号 |
| restored | 该规则是否已退役（= 是否不在"尚未退役规则集合"中） |

约束：`restored = true` 的每条规则，探针 MUST 报出文件、行号与规则名（规格
FR-010 / SC-003）；`restored = false` 的规则不参与断言（仍为 hint，不报出）。

### RetainedException（明示例外）

终态保留的 3 条条目，RuleEntry 的 `RETAINED` 态视图。

| 规则 | 保留理由 | 启动基线 | 终态计数 |
|---|---|---|---|
| reportAny | 开放结构响应用 `Any` 承接 | 699 | 终态实测后填写 |
| reportExplicitAny | 同上 | 165 | 终态实测后填写 |
| reportImportCycles | 循环导入为有意架构，且该诊断无法逐处抑制 | 15 | 终态实测后填写 |

## 批次总览

规则与基线计数取自 spec.md 基线表（34 条规则、13,240 条诊断）。任一规则在
任一批次实测为 0 即在该批次退役（就早不就晚）。

| 批次 | 内容 | 退役规则（基线条数） | 条目数 |
|---|---|---|---|
| B0 | 准备与守卫：审计脚本、守卫用例、开发依赖（PyQt6 / fastapi）、账本骨架 | reportFunctionMemberAccess（0，启动时即为 0 的条目）、reportUntypedBaseClass（1，开发依赖就位后实测为 0，research.md R4） | 37 → 35 |
| B1 | 小规则试点：验证"清零 + 退役 + 探针更新"闭环 | reportUnusedImport（1）、reportDeprecated（5）、reportRedeclaration（3）、reportUnnecessaryCast（1）、reportImplicitStringConcatenation（13）、reportInvalidCast（6）、reportCallInDefaultInitializer（3） | 35 → 28 |
| B2 | 地基：容器类型参数（约 650 处）+ 请求链路签名；含 `danmaku2ass` 连锁真修 | reportMissingTypeArgument（648） | 28 → 27 |
| B3 | 声明补全：类属性、实例变量、参数、装饰器、无类型依赖包装 | reportUninitializedInstanceVariable（59）、reportUnannotatedClassAttribute（235）、reportMissingParameterType（100，地基后实测约 240）、reportUntypedFunctionDecorator（9）、reportMissingTypeStubs（4） | 27 → 22 |
| B4 | 未知类型收尾：按实测残余逐处修复 | reportUnknownArgumentType（6,557）、reportUnknownMemberType（2,424）、reportUnknownVariableType（1,879）、reportUnknownParameterType（667） | 22 → 18 |
| B5 | 覆写与设计约定：`@override`（含 `typing-extensions` 依赖声明）；有意设计站点入账 | reportImplicitOverride（151）、reportMissingSuperCall（32）、reportSelfClsParameterName（23）、reportPrivateUsage（14）、reportPrivateLocalImportUsage（4）、reportUnsafeMultipleInheritance（3）、reportImplicitAbstractClass（1） | 18 → 11 |
| B6 | 可疑信号定性：含缺陷候选的独立修复 | reportUnusedCallResult（152，地基后实测约 177）、reportUnnecessaryComparison（28）、reportUnnecessaryIsInstance（19）、reportUnreachable（15）、reportUnusedParameter（18，地基后约 19）、reportUnusedFunction（5） | 11 → 5 |
| B7 | 忽略注记收编：114 处裸注记 + 关闭行级忽略总开关 | reportIgnoreCommentWithoutRule（113）、reportUnnecessaryTypeIgnoreComment（47） | 5 → 3 |
| B8 | 收尾：保留条目注释刷新、治理文档同步、变更记录、终态测量（宪章修订由维护者直接提交在 `dev`，不晚于 B7 合入） | （无） | 3 |

约束：
- 每批次合入前 MUST 通过 `uv run python scripts/lint.py` 与
  `uv run pytest -m "not integration"`（规格 FR-009），并有本批次的
  MeasurementRecord 前后对照。
- 类型修复、死代码删除、条目移除、行为修复、治理文档同步各自独立提交
  （规格 FR-015）；一个批次由若干提交构成。

## 实体关系

- `Batch` 0..* `RuleEntry` 退役动作（`carry`）；`RuleEntry` 至多在一个批次退役。
- `Batch` 1..* `MeasurementRecord`（前 / 后各一条，覆盖两个检查单元）。
- `Batch` *..* `DiagnosticInstance`（经前后测量差值体现）。
- `Batch` 0..* `SuppressionEntry` / `NarrowingEntry` / `DispositionRecord`。
- `ProbeSnippet` 1..1 `RuleEntry`（可退役规则）；守卫用例的"尚未退役规则
  集合"= 处于 `DOWNGRADED` 或 `RETAINED` 的 RuleEntry 集合。

## 存储映射

| 概念实体 | 物理载体 |
|---|---|
| RuleEntry（存在性） | 根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 两节 `[tool.basedpyright]` 中的规则行 |
| RuleEntry（状态） | 守卫用例 `tests/test_offline_type_gate.py` 中的"尚未退役规则集合"常量 |
| RuleEntry（计数与理由） | 配置节行尾注释（保留条目）；本目录 `verification.md` 的测量记录 |
| DiagnosticInstance / MeasurementRecord | `uv run python scripts/type_gate_audit.py` 的输出；摘录登记于 `verification.md` |
| Batch | git 提交序列（提交说明引用批次号） |
| SuppressionEntry / NarrowingEntry | `ledgers/suppressions.md` |
| DispositionRecord | `ledgers/dispositions.md` |
| ProbeSnippet | 守卫用例模块内的片段表 |
| RetainedException | 两处配置节的 3 条保留条目及其注释 |

`ledgers/` 与 `verification.md` 在 B0 建立，随后每批次更新；格式见
[contracts/ledgers.md](contracts/ledgers.md)。
