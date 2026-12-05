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
