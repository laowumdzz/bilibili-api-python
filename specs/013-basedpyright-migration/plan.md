# Implementation Plan: 将类型检查器从 Pyrefly 迁移到 Basedpyright

**Branch**: `013-basedpyright-migration` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/013-basedpyright-migration/spec.md`

## Summary

以 Basedpyright 1.40.2（uv dev 依赖精确固定，`==`）整体承接 Pyrefly 的全量
类型检查职责：根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 各建
`[tool.basedpyright]` 配置节（recommended 档 + `enableTypeIgnoreComments = true`
承接 110 处裸 `# type: ignore` + 规则降档表：28 条较轻规则降 hint、9 条
error 级规则逐条留痕放宽）；15 处 pyrefly 注记逐处置换为新码并保留设计意图
注释；72 处存量 error 在注解 / cast / 局部收窄边界内修复归零；pyrefly 及其
棘轮脚本从活动工具链完全移除；治理文档（AGENTS.md、宪章 III）、CI、
install.py、CHANGELOGS/UNRELEASED 同步改述。运行时行为零变化，离线测试
基线 531 通过 / 1 跳过不变。全部计数实测锚定（research.md），零容忍语义由
recommended 档默认全量启用 + 降档表"只减不增"治理承接。

## Technical Context

**Language/Version**: Python ≥ 3.10（兼容 CPython 3.10，禁用更高版本特性）

**Primary Dependencies**: 迁移对象为开发工具链——basedpyright==1.40.2
（uv dev 依赖，Node 经 nodejs-wheel-binaries wheel 随装）；doc_gen 固定
mypy==1.18.2 管线保持原状（FR-011）；ruff / pytest 等其余门禁环节不变

**Storage**: N/A（无数据存储变更）

**Testing**: pytest 离线子集 `uv run pytest -m "not integration"`（基线
531 通过 / 1 跳过，SC-006）；门禁 `uv run python scripts/lint.py`

**Target Platform**: 本地 + CI（GitHub Actions ubuntu-latest，Python 3.10 与
3.13 双端矩阵）；库本身跨平台

**Project Type**: Python 异步库（含 nonebot-adapter 独立发行包子项目，uv
workspace 成员）

**Performance Goals**: SC-005 记录性指标——迁移前后完整门禁总耗时实测记录
（单步实测 basedpyright base 6.0 s / adapter 3.3 s vs pyrefly 2.6 s / 1.3 s，
均为秒级）；无其他性能目标

**Constraints**: 运行时行为零变化（FR-012，修复限于注解 / cast / 局部收窄 /
注记）；公共 API 签名语义不变；`BILIBILI_API_VERSION` 不变（FR-014）；
specs/ 与 CHANGELOGS/ 历史记录不改写；零容忍不降档（除逐条留痕的降档表）

**Scale/Scope**: 受检 116 文件（基础包）+ 24 文件（适配器）；涉及配置 2 处、
门禁脚本 1 个、注记 19 处（15 置换 + 4 新增）、存量修复 53 处（8 簇，
research.md R8 实测锚定）、治理文档 4 类

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| 原则 | 评估 | 结论 |
|---|---|---|
| I 异步优先 | 修复限于注解 / cast / 注记，不触碰 `async def` 结构、事件循环、客户端抽象层 | PASS |
| II 声明式 API 定义 | 不触碰 `data/api/*.json`、registry、API 调用链路 | PASS |
| III 质量门禁 | 本特性即门禁工具链改造：链路改述、零容忍语义重述、宪章 III 同步修订（独立提交，1.2.1 → 1.3.0 MINOR）。宪章"不得恢复 pyrefly 豁免表 / 不得上调棘轮基线"条文针对旧机制；新机制的对应约束（降档表只减不增、MUST NOT 新增放宽不留痕）在修订中同等落地。**设计后复评**：see below | PASS（修订随本特性交付） |
| IV 分层测试 | 不新增需凭据用例；离线子集行为不变；无凭据 / 请求预算影响 | PASS |
| V 兼容性与破坏性变更 | 无公共 API 签名语义变化；无 BREAKING CHANGE；一提交一事；Conventional Commits | PASS |
| 版本语义 | 纯工具链变化不 bump `BILIBILI_API_VERSION`（FR-014）；变更记入 UNRELEASED | PASS |
| 凭据安全 | 无凭据接触面 | PASS |

**Phase 1 design 后复评（2026-11-29）**: 设计产物（research / data-model /
contracts / quickstart）落地后复核——门禁链终态 8 步（棘轮移除、basedpyright
双口径）与宪章 III 修订文本一致；降档表 37 条全部带实测计数与理由；
`enableTypeIgnoreComments = true` 经实测确认为 pyrefly 语义等价承接而非豁免
扩张（R4）；doc_gen mypy==1.18.2 管线零改动。无未决违规。

## Project Structure

### Documentation (this feature)

```text
specs/013-basedpyright-migration/
├── plan.md              # 本文件
├── research.md          # Phase 0：实测基线、规则映射、抑制策略
├── data-model.md        # Phase 1：配置账本、注记总账、降档表、门禁链步骤表
├── contracts/
│   └── gate-tooling.md  # Phase 1：终态契约（前身 = spec 005 同名契约）
├── quickstart.md        # Phase 1：端到端验证指南
└── tasks.md             # Phase 2 输出（$speckit-tasks，非本命令产物）
```

### Source Code (repository root)

```text
pyproject.toml                      # [tool.basedpyright] 新节；[tool.pyrefly] 删除；
                                    # dev 组 pyrefly → basedpyright==1.40.2；
                                    # ruff per-file-ignores 删 type_ratchet 条目
nonebot-adapter/pyproject.toml      # [tool.pyrefly] → [tool.basedpyright]（独立配置）
bilibili_api/                       # 15 处注记置换 + 4 处导入注记 + ~55 处存量修复
├── bangumi.py                      #   9 处置换（bad-assignment ×2 / bad-override ×7）
├── _live_danmaku.py                #   4 处置换
├── login_v2.py                     #   1 处置换
├── tools/ivitools/player.py        #   1 处置换 + 1 处修复 + 导入注记
├── tools/ivitools/__main__.py      #   导入注记
├── tools/parser/app.py             #   导入注记 + 1 处修复
├── _pyinstaller/hook-bilibili_api.py  # 导入注记（reportMissingModuleSource）
├── clients/AioHTTPClient.py        #   删除失效 cast 与 pyrefly 注释
├── utils/_api.py                   #   历史引用改述
├── interactive_video.py / parse_link.py / dynamic.py / video.py 等修复簇
nonebot-adapter/nonebot/adapters/bilibili_live/NoneBotClient.py  # 2 处修复
scripts/lint.py                     # 两处检查调用换 basedpyright；棘轮步骤删除
scripts/type_ratchet.py             # 删除（棘轮退役，FR-007）
install.py                          # 回退安装与完成提示改述
.github/workflows/ci.yml            # lint job 名称改述；触发策略不变
AGENTS.md                           # 门禁链 / 编码规范 / 不要做的事（3-4 处）
.specify/memory/constitution.md     # 宪章 III 改述（独立提交，v1.3.0）
CHANGELOGS/UNRELEASED.md            # 新增迁移条目
```

**Structure Decision**: 沿用现有单仓 + uv workspace 结构（基础包 +
nonebot-adapter 子项目），无新目录；配置以根 / 子项目两处
`[tool.basedpyright]` 节为检查边界载体（对齐既有 `[tool.pyrefly]` 双节格局）。

## Complexity Tracking

> 宪章 III 现行条文与本次迁移存在一处需要显式处理的张力，按复杂度账本留痕：

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| 规则降档表（37 条 hint 放宽）形似"类型豁免机制"回归 | 澄清会话锁定 recommended 档；该档下 754 处 error 落在 pyrefly 从未覆盖的类别，其中 627 处泛型化、15 处循环导入重构直接违反 FR-012 运行时零变化；FR-005 明确允许"逐条显式配置并写明理由"的承接方式 | 切 standard 档可零放宽，但属"全局降低严格度静默吸收"，被 FR-005 与澄清会话明文禁止；全量修复 827 处超出特性边界并触发文档全量再生成。降档表与旧豁免机制的本质差异：条目为规则级严重度（非错误计数基线）、封闭枚举、只减不增、每条带实测计数与理由，且由宪章 III 修订（随本特性）正式收编治理 |
