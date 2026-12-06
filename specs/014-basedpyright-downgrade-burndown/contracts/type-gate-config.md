# Contract: 类型门禁配置与测量（本特性交付后的终态契约）

**Feature**: 014-basedpyright-downgrade-burndown | **Kind**: 配置/工具链契约
**前身**: specs/013-basedpyright-migration/contracts/gate-tooling.md（迁移终态）

本契约是 spec FR-001 / FR-002 / FR-003 / FR-004 / FR-009 / FR-010 / FR-011 与
SC-001 / SC-002 / SC-003 的可执行化表述。实体与状态机见
[data-model.md](../data-model.md)，测量依据见 [research.md](../research.md)。

## 终态配置（两处逐条一致）

根 `pyproject.toml`：

```toml
[tool.basedpyright]
# 检查器版本精确固定为 basedpyright==1.40.2（dev 组），本节语义与该版本绑定；
# 升级版本 = 显式变更，须用 scripts/type_gate_audit.py 重跑实测并复核保留条目。
typeCheckingMode = "recommended"
include = ["bilibili_api"]
# vendored 第三方脚本的明示范围边界（规格 Clarifications 2026-12-06，见配置不变式 3）
exclude = ["**/tests/**", "**/docs/**", "**/scripts/**", "bilibili_api/utils/danmaku2ass.py"]
enableTypeIgnoreComments = false
# 行级忽略注记已全部收编为 `# pyright: ignore[规则]`；关闭本开关后裸 `# type: ignore`
# 不再产生任何抑制效果。

# —— 明示例外（封闭枚举，只减不增；计数为终态实测，由审计脚本产出）——
reportAny = "hint"           # <终态实测>：开放结构响应用 Any 承接
reportExplicitAny = "hint"   # <终态实测>：同上
reportImportCycles = "hint"  # <终态实测>：循环导入为有意架构，且该诊断无法逐处抑制
```

`nonebot-adapter/pyproject.toml`：`include = ["nonebot"]`、
`extraPaths = [".."]`、`enableTypeIgnoreComments = false` 与同样 3 条明示
例外；其余键与根配置一致。

## 配置不变式（MUST）

1. 降档条目**恰为** 3 条：`reportAny`、`reportExplicitAny`、
   `reportImportCycles`。每条行尾注释 MUST 载明终态实测计数与保留理由。
2. 两处配置的规则行**逐条一致**（同进同退）。
3. `typeCheckingMode`、`include`、`exclude`、`extraPaths` 与特性 013 交付
   终态一致，唯一例外是 vendored 第三方文件 `bilibili_api/utils/danmaku2ass.py`
   （规格 Clarifications 2026-12-06：在根配置 `exclude` 中显式声明并附理由注释，
   适配器配置不变）；MUST NOT 以排除文件 / 目录的方式缩小受检范围，vendored
   第三方文件经 Clarifications 裁决者除外。
4. 源码中 MUST NOT 出现文件级严格度注释（如 `# pyright: basic` 或
   `# pyright: reportXxx=false`）或目录级 `executionEnvironments` 规则关闭。
5. MUST NOT 存在 basedpyright 基线文件（`--writebaseline` 产物）或任何计数
   豁免机制。
6. 检查器版本保持 `basedpyright==1.40.2`；确需升级即显式变更，MUST 重跑
   审计脚本并复核 3 条保留条目的计数与理由。

## 测量契约（`scripts/type_gate_audit.py`）

**输入**：两处 `[tool.basedpyright]` 配置节的规则行（逐行解析，兼容
Python 3.10，不依赖 `tomllib`）。

**行为**：
- 对两个检查单元（仓库根、`nonebot-adapter/`）各运行一次
  `basedpyright --project <临时配置> --outputjson`；
- 临时配置由原配置节派生：不在"保留清单"（`reportAny`、`reportExplicitAny`、
  `reportImportCycles`）中的降档条目提升为 `error`，保留清单中的条目提升为
  `warning`（用于单列登记，不计入目标合计）；
- 脚本的规则全集为特性启动时的 37 条规则名（脚本内常量）：仍在配置节的
  条目按上项提升；已从配置移除的规则（已退役）在输出中按默认严重度原样
  计入，使"已退役规则恒为 0"在退役之后仍可逐批核对；
- 可选参数（如 `--unmasked`）另以临时关闭行级忽略总开关的口径（临时配置中
  `enableTypeIgnoreComments = false`）各测一遍，暴露被裸 `# type: ignore` 压制
  的诊断；规则级 `# pyright: ignore[…]` 不受该开关影响，仍按账本生效；
- 临时配置 MUST 使用非默认文件名（不得为 `pyrightconfig.json`），并在
  `finally` 中删除；脚本异常退出后仓库内 MUST NOT 残留临时配置。

**输出**：逐规则计数表（规则、检查单元、数量），以及三组合计——
目标规则合计、保留规则合计、非目标 error 级诊断合计。另提供可选的逐文件
明细输出，供批次内定位站点（不影响计数表与退出码）。启用可选口径时，逐规则
并列输出两种计数及其差值（即被裸注记压制的存量）。

**退出码**：测量完成即 0（审计脚本是度量工具，不是门禁）；命令缺失或
输出不可解析 MUST 非零退出并给出提示（对齐门禁防呆语义）。

## 守卫用例契约（`tests/test_offline_type_gate.py`）

离线用例，随 `uv run pytest -m "not integration"` 执行，属宪章 IV 的离线层
（仅启动本地进程，不触网）。

1. **配置守卫**：解析两处配置节的规则行，断言 (a) 两处集合相等；
   (b) 集合恰好等于用例内登记的"尚未退役规则集合"常量；集合是封闭枚举：
   每退役一条规则，从常量中删除一个名字，与配置改动同批次提交。
2. **拦截探针**：对每条**不在**"尚未退役规则集合"中的规则，用项目真实
   配置检查对应的最小违规片段，断言输出含该规则的文件、行号与规则名；
   两个检查单元 MUST 各覆盖一次。
3. **杂散文件防护**：断言仓库根与 `nonebot-adapter/` 下不存在
   `pyrightconfig.json` 与审计脚本的临时配置文件名。
4. **防呆**：检查器不可用（无法启动或输出不可解析）时用例 MUST 失败，
   MUST NOT 跳过。
5. 片段以字符串形式存放于用例模块，运行时写入 `tmp_path`；MUST NOT 把
   片段落为仓库内的 `.py` 文件（会被 ruff 检查）。

每条规则对应一段片段，片段写法在实现时逐条校准（research.md R11 首版
30 / 34 命中）。探针 MUST 覆盖全部 34 条目标规则
（每条一段，含 `reportFunctionMemberAccess`）。

## 中间态断言（每批次）

1. 条目数较上一批不增；已退役规则在该批次及之后的常规口径测量中恒为 0
   （B7 关闭行级忽略总开关后，常规口径即关闭口径）。
2. MeasurementRecord 前后对照：目标规则合计较上一批次下降；未退役目标规则
   的计数不增——因签名补全而显形的被掩盖诊断所导致的回升除外，须登记
   规则、数量与处置批次（规格 FR-009、US2 独立测试与场景 3）。
3. `uv run python scripts/lint.py` 全绿；`uv run pytest -m "not integration"`
   全绿；`docs/modules/` 零漂移。
4. 本批次退役的规则：探针已能报出，"尚未退役规则集合"已同步删除。
5. 因签名补全而新报出的 error 级诊断 MUST 在同批次清零（research.md R7）。
6. 被裸注记压制的诊断（可选口径的差值）在 B4 收尾与 B7 收尾各测一次：
   前者登记为 B7 的输入，后者 MUST 为 0（B7 关闭总开关后，常规口径即可核对）。

## 终态断言（验收）

1. 两处配置各恰有 3 条降档条目，行尾注释载明终态实测计数与理由；
   `enableTypeIgnoreComments = false`。
2. 审计脚本：34 条目标规则在两个检查单元均为 0；非目标 error 级诊断为 0
   （行级忽略总开关已关闭，该计数不含任何被裸注记压制的诊断）。
3. 终态配置下两个检查单元 0 error、0 warning：`uv run basedpyright`（仓库
   根与 `nonebot-adapter/`）退出码 0。
4. 守卫用例通过："尚未退役规则集合"恰为 3 条保留规则。
5. 受检源码中不带规则名的行级忽略注记为 0 处。
6. `uv run python scripts/lint.py` 全绿；离线测试全绿（基线 531 通过 /
   1 跳过，加本特性新增用例）。
