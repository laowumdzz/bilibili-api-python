# Contract: 类型门禁工具链（本特性交付后的终态契约）

**Feature**: 013-basedpyright-migration | **Kind**: 工具链/配置契约
**前身**: specs/005-pyrefly-type-debt/contracts/gate-tooling.md（pyrefly 时代）

本特性改造的类型门禁体系，交付终态须满足以下契约。这是 spec FR-001 /
FR-005 / FR-007 / FR-008 / FR-013 与 SC-001/002/003 的可执行化表述。
测量口径与计数依据见 [research.md](../research.md)；配置与账本见
[data-model.md](../data-model.md)。

## 测量口径（单一可信来源）

```bash
# 基础包（仓库根执行；配置驱动，不带显式路径）
uv run basedpyright

# 适配器子项目（独立配置与独立检查）
uv run basedpyright   # cwd = nonebot-adapter/
```

- 判定读数：退出码 0 = 零诊断；退出码 1 = 有 error（阻断）。
  降档表保证 warning 不进入报告（R2），退出码恢复二值。
- 需要机读明细时加 `--outputjson`（summary.errorCount / warningCount）。
- 版本口径：basedpyright **1.40.2**（dev 组精确固定），特性期间不升级；
  升级 = 显式变更并重新验证零容忍基线（FR-013）。

## 终态断言（验收）

1. 上述两条命令均 **退出码 0、0 error**（基线 72 → 0；适配器 2 → 0）。
2. `uv run python scripts/lint.py` 全绿：链路为
   ruff check → format --check → tests/scripts 阻断检查 →
   `basedpyright check`（基础包）→ `basedpyright check`（适配器）→
   文档漂移校验 → 打包边界检查；**无棘轮步骤**。
3. `scripts/type_ratchet.py` 文件删除；`pyproject.toml`
   （根与 nonebot-adapter）中 `[tool.pyrefly]` 配置节删除、
   `pyrefly` 开发依赖删除、其 ruff per-file-ignores 豁免条目删除。
4. 拦截力验证（负向测试，SC-003）：在任一受检目录引入一处类型错误
   （如 `x: int = "a"`），`uv run python scripts/lint.py` 非零退出并指出
   位置；还原后恢复全绿。
5. 防呆验证（FR-008）：临时重命名/移除 basedpyright 可执行入口模拟
   "命令缺失"，门禁必须以明确错误非零退出（不得解释为零错误放行）。
6. 旧工具残留检索（SC-004）：`pyrefly`（大小写不敏感）在活动工具链与治理
   文档（`pyproject.toml`、`nonebot-adapter/pyproject.toml`、
   `scripts/**`、`install.py`、`.github/workflows/**`、`AGENTS.md`、
   `.specify/memory/constitution.md`、源码注释）命中 **0 处**；
   `specs/` 与 `CHANGELOGS/` 历史记录原文保留。

## 配置契约（两处 [tool.basedpyright]，治理规则）

- 完整配置节（typeCheckingMode / include / exclude /
  enableTypeIgnoreComments / 降档表）以 [data-model.md 实体 1/2](../data-model.md)
  为权威模板，两处降档表逐条一致。
- **降档表只减不增**：移除条目（重新启用规则）为收紧，随时可做；新增或
  放宽条目 MUST 在 PR 中附实测计数与理由，并复核零容忍基线。
- `enableTypeIgnoreComments = true` 承接存量 110 处裸 `# type: ignore`；
  如后续逐处转换为规则级注记，可在对应站点清零后关闭本项（收紧方向）。
- 依赖声明：根 pyproject dev 组 `basedpyright==1.40.2`；修改该版本声明
  即为显式升级，MUST 重跑实测、复核降档表并刷新 research.md 计数。
- 运行时零变化：类型修复限于注解、cast、局部收窄与注记置换（FR-012）；
  离线测试基线 531 通过 / 1 跳过不变（SC-006）。

## 中间态断言（实现批次）

1. 每批次收尾时 `uv run basedpyright`（两口径）error 数较上一批次不增；
2. 注记置换批次：15 处逐处核对（规则仍触发 + 注释保留），无批量吸收；
3. 每批次 `uv run pytest -m "not integration"` 全绿（531 通过 / 1 跳过）；
4. 涉及 docstring 的批次过后，`docs/modules/` 漂移校验必须仍全绿
   （doc_gen 固定版本管线不变，FR-011）。

## 行为语义（门禁防呆，迁移前后一致）

- 检查器正常报错 → 阻断（非零退出 + 错误位置可读）；
- 检查器命令缺失 / 异常退出且无可解析错误输出 → 明确失败（FR-008）；
- hint / warning 不进入报告与退出码（降档表 + R2 实测语义）。

## 耗时记录（SC-005，记录性指标）

验收记录 MUST 呈现迁移前后完整门禁总耗时实测对比（quickstart.md 记录步骤）；
不作为硬性门槛，显著劣化须在验收记录中说明。
