# Data Model: 013-basedpyright-migration

**Date**: 2026-11-29 | **上游依据**: [research.md](research.md)（全部计数实测锚定）

本特性为工具链迁移，"数据模型"即迁移后工具链的权威状态账本：两处类型检查
配置、局部忽略注记总账、规则降档表、门禁链步骤表与治理文档条目清单。

## 实体 1：类型检查配置（根 `pyproject.toml`）

```toml
[tool.basedpyright]
# 检查器版本精确固定为 basedpyright==1.40.2（dev 组），本节语义与该版本绑定；
# 升级版本 = 显式变更，须重跑实测复核零容忍基线与降档表（spec FR-013）。
typeCheckingMode = "recommended"
# basedpyright 默认档即为 recommended；显式写出以便审计与后续版本对照
#（澄清会话 2026-11-29 锁定）。
include = ["bilibili_api"]
exclude = ["**/tests/**", "**/docs/**", "**/scripts/**"]
# FR-003：受检范围与迁移前等价（排除目录经 include 已天然隔离，显式保留以防
# include 未来扩展时范围失守）。
enableTypeIgnoreComments = true
# 承接存量 110 处裸 `# type: ignore` 的行级抑制语义（pyrefly 等价行为，
# research.md R4）；后续如逐处转换为规则级注记，方可考虑关闭本项。

# —— 较轻规则降 hint（澄清会话口径："较轻者降为 hint 不阻断"）——
# 以下 28 条为 recommended 档实测 fire 的 warning 级规则；其中代码卫生类
# （unused import / unused variable / unnecessary cast / unreachable /
# deprecated）已由 ruff（F / UP / B）硬性把关，不重复拦截。
reportUnknownArgumentType = "hint"
reportUnknownMemberType = "hint"
reportUnknownVariableType = "hint"
reportUnknownParameterType = "hint"
reportAny = "hint"
reportExplicitAny = "hint"
reportMissingParameterType = "hint"
reportUnannotatedClassAttribute = "hint"
reportUnusedCallResult = "hint"
reportImplicitOverride = "hint"
reportUnnecessaryComparison = "hint"
reportUnnecessaryIsInstance = "hint"
reportUnreachable = "hint"
reportPrivateUsage = "hint"
reportPrivateLocalImportUsage = "hint"
reportUntypedFunctionDecorator = "hint"
reportUntypedBaseClass = "hint"
reportRedeclaration = "hint"
reportImplicitStringConcatenation = "hint"
reportMissingTypeStubs = "hint"
reportCallInDefaultInitializer = "hint"
reportUnnecessaryCast = "hint"
reportUnnecessaryTypeIgnoreComment = "hint"
reportIgnoreCommentWithoutRule = "hint"
reportDeprecated = "hint"
reportUnusedFunction = "hint"
reportUnusedImport = "hint"
reportUnusedParameter = "hint"

# —— 个别放宽（error 级 → hint；FR-005"逐条显式配置并写明理由"，只减不增）——
reportMissingTypeArgument = "hint"        # 627：裸泛型存量注解风格，泛型化属独立重构
reportUninitializedInstanceVariable = "hint"  # 58：类层属性注解风格存量
reportMissingSuperCall = "hint"           # 29：补调 super().__init__ 有运行时语义风险（FR-012）
reportSelfClsParameterName = "hint"       # 23：上游首参命名存量，改名影响下游
reportImportCycles = "hint"               # 15：循环导入为有意设计（延迟导入破环）
reportFunctionMemberAccess = "hint"       # 9：danmaku2ass 函数对象挂缓存属性
reportInvalidCast = "hint"                # 3：联合返回类型的有意收窄
reportImplicitAbstractClass = "hint"      # 1（适配器）：补 ABC 改变 MRO，违反 FR-012
reportUnsafeMultipleInheritance = "hint"  # 3（适配器）：适配器异常层次既有设计
```

（表头注释中的实测计数为 2026-11-29 / basedpyright 1.40.2 基线；治理规则见
[contracts/gate-tooling.md](contracts/gate-tooling.md)。）

## 实体 2：类型检查配置（`nonebot-adapter/pyproject.toml`）

与根配置同一张降档表、同一批开关，仅项目根与导入根不同（FR-004 独立检查）：

```toml
[tool.basedpyright]
typeCheckingMode = "recommended"
include = ["nonebot"]
exclude = ["**/tests/**", "**/docs/**", "**/scripts/**"]
# 基础包源码位于父目录；workspace/editable 安装的 finder 不被检查器识别，
# 显式给出导入根（pyrefly 时代 search-path 的等价键）。
extraPaths = [".."]
enableTypeIgnoreComments = true
# 降档表：与根配置逐条一致（28 条较轻规则 + 9 条个别放宽），注释同根配置。
```

## 实体 3：局部忽略注记总账

迁移完成后源码内忽略注记构成（设计意图注释一律原样保留）：

| 类别 | 数量 | 处置 |
|---|---|---|
| pyrefly 注记置换 | 15 | `# pyrefly: ignore[<码>]` → `# pyright: ignore[<码>]`，映射见 research.md R5；逐处核对规则仍触发（无一可删）。注：实现期实测 basedpyright 1.40.2 的规则级注记仅支持 `# pyright: ignore[...]` 形态（官方文档同口径），设计期拟定的 `# basedpyright: ignore[...]` 不生效，已更正（见 verification.md §2） |
| 新增可选依赖导入注记 | 4 | `# pyright: ignore[reportMissingImports]`（3 处）/ `reportMissingModuleSource`（1 处）+ 一行意图注释（research.md R7） |
| 裸 `# type: ignore` | 110 | 原样保留；抑制语义由 `enableTypeIgnoreComments = true` 承接（research.md R4） |
| 说明性注释 | 2 | `AioHTTPClient.py`：pyrefly 推断怪癖已消失 → 删除 `cast` 与注释（零运行时变化）；`utils/_api.py`：纯历史 spec 名引用 → 改述为"特性 005"表述保留 |
| 不必要的裸 ignore | 47 | 实测已不必要（basedpyright 推断）；本次原样保留（pyrefly 时代同样不可见），列后续可选收紧项 |

置换后旧码形态（`# pyrefly: ignore`）全仓命中 MUST 为 0（SC-004 口径）。

## 实体 4：规则降档表（治理账本）

- **组成**：28 条较轻规则（warning 级，统一理由）+ 9 条个别放宽（error 级，
  逐条计数与理由），见实体 1 注释与 research.md R6。
- **状态机**：`条目存在（放宽）→ 移除条目（收紧，随时可做）`；
  `新增条目` 仅允许随"实测计数 + 理由"的 PR 进入，且 MUST 复核零容忍基线。
- **升级联动**：basedpyright 版本变更（`==` 声明修改）→ 重跑实测 → 复核
  fire 集与全表 → 基线计数刷新（FR-013）。
- **退役关联**：原零容忍棘轮（`scripts/type_ratchet.py`）随之退役；零容忍
  由 recommended 档默认全量启用 + 降档表封闭枚举承接。若迁移中途确需临时
  error 基线，使用 basedpyright 内建 baseline（`--writebaseline` /
  `--baselinefile`），并遵循"只减不增、归零退役"（FR-007）——拟定配置下
  **不需要**基线文件（终态 0 error）。

## 实体 5：门禁链步骤表（迁移前后）

`scripts/lint.py` 单命令入口，步骤语义迁移前后等价：

| # | 迁移前 | 迁移后 |
|---|---|---|
| 1 | ruff check（bilibili_api + nonebot-adapter） | 不变 |
| 2 | ruff format --check | 不变 |
| 3 | ruff check（tests/ + scripts/） | 不变 |
| 4 | `pyrefly check`（根配置） | `basedpyright check`（根配置；裸调用配置驱动） |
| 5 | `pyrefly check`（cwd=nonebot-adapter） | `basedpyright check`（cwd=nonebot-adapter） |
| 6 | `scripts/type_ratchet.py` 零容忍棘轮 | **删除**（recommended 档 + 降档表承接零容忍） |
| 7 | 文档漂移校验（mypy==1.18.2 缓存 + doc_gen） | 不变（FR-011 不属迁移范围） |
| 8 | 打包边界检查（scripts/check_packaging.py） | 不变 |

防呆语义（FR-008）：检查器无法运行（命令缺失 / 异常退出且无可解析错误输出）
必须明确失败；退出码语义经降档表恢复二值（0 = 无诊断，1 = 有 error）。

## 实体 6：治理与常驻文档条目清单

| 文档 | 条目 | 变更 |
|---|---|---|
| `AGENTS.md` | 权威文档表下方门禁链描述（含棘轮） | 改述为 basedpyright 两节配置检查，棘轮步骤移除 |
| `AGENTS.md` | 编码规范"类型检查零容忍" | 改述：recommended 档 + 降档表只减不增 |
| `AGENTS.md` | "不要做的事"ruff/pyrefly 条目 | pyrefly → basedpyright |
| 项目宪章 III | 门禁链路 / 零容忍两条 | 改写并保留零容忍语义；版本 1.2.1 → 1.3.0（MINOR），独立提交修订 |
| `.github/workflows/ci.yml` | lint job name | `Lint (ruff + basedpyright, ...)`；触发策略不变 |
| `install.py` | 回退安装 / 完成提示 | `pip install ruff basedpyright`；提示行 `uv run basedpyright` |
| `CHANGELOGS/UNRELEASED.md` | 新增条目 | 工具链迁移 + 零容忍语义；版本号不变（FR-014） |
| `specs/`、`CHANGELOGS/v18.md`、`v19.md` | 历史记录 | **不改写**（SC-004 除外口径） |

## 实体 7：修复清单（运行时零变化约束下的源码变更）

research.md R8 的 8 个簇（15 置换 + 4 导入注记 + interactive_video 31 +
parse_link 7 + dynamic 7 + video 3 + 散点 5 + 适配器 2，合计 72 error → 0；
逐簇实测行号见 R8）。
约束：仅注解 / `cast` / 局部收窄 / 注记；不改公共 API 签名语义；离线测试
基线 531 通过 / 1 跳过不变（SC-006）。
