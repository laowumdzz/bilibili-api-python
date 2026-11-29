# Verification: 013-basedpyright-migration

> 验收记录（SC-005 耗时对比 + 终态断言核对）。由 T001 创建，T028 追加迁移后
> 数据，T030 追加 FR-012 留痕。

## 1. 迁移前基线（T001，SC-005 前值）

- **日期**：2026-11-29
- **状态**：HEAD = `3cb77cb`（工作区仅含与本特性无关的未提交变更；`uv.lock` 按任务
  规程 stash 后使用已提交锁定，pyrefly==1.2.0）
- **环境**：Windows 11 (10.0.26340 x64) / Git Bash / uv；venv CPython **3.12.13**；
  计时命令 `time (uv run python scripts/lint.py)`
- **结果**：门禁全绿（退出码 0），两次实测总耗时 **18.9 s / 17.9 s**（mypy 缓存温热）。
- **注意事项**：
  - 首次测量时发现 `.mypy_cache/3.12/bilibili_api/` 存在陈旧条目 `config.data.json`
    （2026-11-01 遗留，对应已不存在的模块），`doc_gen.py` 按 `os.listdir` 枚举缓存时
    崩溃（`AttributeError: module 'bilibili_api' has no attribute 'config'`），并在
    `docs/modules/` 留下空的未跟踪 `config.md`。已删除该陈旧缓存条目与空文档后重测；
    两者均为 gitignored / 未跟踪的本地产物，不影响仓库状态。此为本地缓存卫生问题，
    与本特性迁移内容无关。
  - `mypy` 缓存落后 9 个源文件的提示为非严格模式通告（本地未设 `DOCS_DRIFT_STRICT=1`），
    不影响判定。

## 2. 实现期实测更正：规则级忽略注记形态（T010 / T014–T016）

设计文档（research.md R7、data-model.md 实体 3）原拟定规则级注记为
`# basedpyright: ignore[<码>]`。实现期实测（basedpyright 1.40.2，合成用例 +
全仓跑测）证实该形态**不抑制任何诊断**；官方 comments 文档亦只记载
`# pyright: ignore[<规则名>]` 语法。全部注记（4 处新增导入注记 + 15 处置换）
统一采用实测生效的 `# pyright: ignore[...]` 形态，data-model.md 实体 3、
research.md R5/R7 与 tasks.md 相应表述已同步更正。规则名映射、逐处保留设计
意图注释等其余处置不变。

## 3. 迁移后终态验收（T026–T029，2026-11-29）

### 耗时对比（T028，SC-005 记录性指标）

| 阶段 | 完整门禁总耗时（`time (uv run python scripts/lint.py)`） | 环境 |
|---|---|---|
| 迁移前（§1） | 18.9 s / 17.9 s | Windows 11，CPython 3.12.13 venv，pyrefly==1.2.0 |
| 迁移后（终态） | 22.3 s | 同机同环境，basedpyright==1.40.2 |

结论：总耗时约 +4 s（约 1.2 倍），与 R11 单步实测趋势一致（basedpyright
base 6.0 s / adapter 3.3 s vs pyrefly 2.6 s / 1.3 s），主要来自新检查器
recommended 档全量规则集；占完整门禁总时长比例小，无显著劣化，无需
进一步说明。

### 终态断言逐条核对（contracts/gate-tooling.md 1–6 与 quickstart §1–§8）

1. `uv run basedpyright`（根与 nonebot-adapter 两口径）均退出码 0、
   0 error / 0 warning（基线 72 → 0；适配器 2 → 0）。
2. `uv run python scripts/lint.py` 全绿（退出码 0）：链路 ruff check →
   format --check → tests/scripts 阻断检查 → basedpyright（基础包）→
   basedpyright（适配器，独立步骤独立判定）→ 文档漂移校验 →
   打包边界检查；日志无 pyrefly 字样、无棘轮步骤。
3. `scripts/type_ratchet.py` 已删除（提交 46d609a）；根与适配器
   `[tool.pyrefly]` 配置节、dev 组 pyrefly 依赖、其 ruff per-file-ignores
   豁免条目均已移除（提交 754e272）；`uv run pyrefly check` 报
   program not found。
4. 拦截力（终态复测）：注入 `x: int = "a"` 后门禁退出码 1，输出定位
   `bilibili_api\__init__.py:340:10 - error`；还原后门禁恢复全绿
   （退出码 0）。
5. 防呆（FR-008，T013 实测）：临时移除 venv 的 basedpyright 入口后
   门禁以退出码 2 明确失败（`Failed to spawn: basedpyright /
   program not found`），未被解释为零错误放行；还原后恢复。
6. 旧工具残留（SC-004）：`pyrefly` 大小写不敏感检索活动工具链与治理
   文档（两处 pyproject、scripts/、install.py、.github/workflows/、
   AGENTS.md、宪章、bilibili_api/、nonebot-adapter/nonebot/）命中 0；
   `specs/` 与 `CHANGELOGS/` 历史命中保留不改写。

### 其他终态核对

- 离线测试基线（SC-006 / FR-012）：`uv run pytest -m "not integration"`
  = **531 passed / 1 skipped**，与迁移前一致。
- `BILIBILI_API_VERSION` = "21.0.0"，未变（FR-014）；迁移条目已记入
  `CHANGELOGS/UNRELEASED.md`。
- AGENTS.md 与宪章（v1.3.0，独立提交）门禁链表述均为 basedpyright 且
  零容忍语义在场（T020 / T021）。
- doc_gen 文档漂移管线（FR-011）：`mypy==1.18.2` 固定管线零改动，
  lint.py 内漂移校验步骤全绿。

## 4. FR-012 留痕：适配器上传分支退化输入路径的行为差异（T030，2026-11-29）

**位置**：`nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py:413`
（`NoneBotClient.request()` 上传分支；T019 修复，提交 `b2b1482`）。

**变更内容**：`form = dict(data or {})` →
`form = dict(data) if isinstance(data, dict) else {}`（代码内注释已述理由）。

**行为差异**：仅在退化输入路径上存在——`files` 非空且 `data` 为 `bytes`
时，原实现于 `dict(bytes)` 处抛 `TypeError`（运行时崩溃；崩溃点位于请求
发出之前，且在文件句柄的 `try/finally` 之前，句柄只能等 GC 回收），现归一
为空表单继续构造请求。契约内输入逐值等价：`data=None` 与 `data=dict` 的
表单结果与原实现一致；`data: str` 与 `files` 同传在更早处（第 406-407 行）
由 `NotImplementedError` 守卫，未涉及本行。

**与 FR-012 的关系**：FR-012 字面边界为"注解 / 局部收窄 / 忽略注记"
（spec.md FR-012），要求运行时行为零变化。本修复采用了真实类型收窄
（`isinstance`），但附带上述退化路径的失败模式差异，超出 FR-012 字面的
"零运行时变化"口径，须留痕评审。

**接受理由**：按 docstring 约定（`str` / `bytes` 走 `content`，`dict` 走
表单），`bytes` 与 `files` 同传属无意义组合；原行为是发出请求前的必然崩溃，
不存在任何被依赖的可用行为，归一为空表单仅改变失败模式（异常 → 降级），
不改变任何可用路径的行为。相比 `cast(dict, bytes)` 式纯注解收窄（类型断言
失真、保留崩溃语义），`isinstance` 收窄与真实类型一致且更安全。

**处置**：留痕供 FR-012 评审确认接受（$speckit-converge 判定的 LOW 级
缺口）。若评审不接受，替代方案为改回纯注解收窄形式：保留原
`form = dict(data or {})` 表达式与崩溃语义，以 `cast` /
`# pyright: ignore[...]` 注记消除报错 per FR-012 (partial)。
