# Research: 013-basedpyright-migration

**Date**: 2026-11-29 | **Status**: Complete（全部 NEEDS CLARIFICATION 无遗留；档位维持澄清会话锁定的 recommended，实测锚定）

> 测量口径：basedpyright 1.40.2（based on pyright 1.1.414），经
> `uv run --with basedpyright basedpyright [-p <临时配置>] --outputjson` 实测，
> Windows 11 / CPython 3.13 / 单机，2026-11-29。所有计数为 `generalDiagnostics`
> 中对应 severity 的条目数（排除 15 条无 range 的 reportImportCycles 汇总条目
> 不影响 error 计数口径）。pyrefly 基线：HEAD uv.lock 固定 1.2.0（spec 005
> 口径）；工作区 uv.lock 已漂移至 1.5.0 并引入新报错（见 R9），不影响本特性
> 设计——pyrefly 将被整体移除。

## R1 工具事实：版本、分发与调用形态

**Decision**: `basedpyright==1.40.2`（2026-11-29 PyPI 最新版），uv 开发依赖精确
固定；CLI 裸调用（无子命令）即按所在目录配置全量检查；`python -m basedpyright`
可用（lint.py 回退路径成立）；Node 运行时经 `nodejs-wheel-binaries` Python
wheel 随装，无需独立 Node 环境。

**Rationale**: 实测 `uv run --with basedpyright basedpyright --version` 通过，
离线 CI 在 `uv sync` 后即可用；版本精确固定对齐 doc_gen `mypy==1.18.2` 先例
（spec FR-013）。配置经 `pyproject.toml` 的 `[tool.basedpyright]` 节生效（实测
`-p` 指向含该节的 toml 文件验证），与 pyrefly 的 `[tool.pyrefly]` 迁移路径同构。

**Alternatives considered**:
- pyright 官方 pip 包：规则集弱于 basedpyright（无 recommended 档扩展规则），
  且 pip 包需运行时下载 Node——被否。
- npm 全局安装：引入 uv 之外的运行时，违反 spec Assumption——被否。

## R2 退出码语义与门禁接入（实测，FR-008 关键）

**Decision**: 门禁保持 `run(["basedpyright"])` + `ret != 0` 阻断的原语义不变；
"warning 不阻断"经配置降档（R6）实现，而非包装退出码。

**Rationale（实测）**:
- 有任何被报告的诊断（含 warning）→ 退出码 1（合成用例：0 error + 2 warning →
  exit 1）；无诊断 → 0。`--level error` 实测不改变报告集也不改变退出码。
- recommended 档默认产生 13,184 条 warning → 若不降档，门禁恒红。
- 将非阻断规则降为 **hint** 后 CLI 不报告该类诊断（pyright 系 hint 不进入
  诊断输出）→ 实测拟定配置下 warningCount = 0、退出码恢复二值（0 / 1）。
- 防呆语义（FR-008）自然成立：命令缺失 → `subprocess` `FileNotFoundError` 非零
  退出；异常退出且有报错 → 正常阻断；二者均不可能被解释为"零错误放行"。

**Alternatives considered**:
- lint.py 内以 `--outputjson` 包装解析、按 errorCount 判定：引入解析代码与
  "退出码与报告口径分叉"的维护面，且手工运行与门禁行为不一致——被否。
- 报警规则统一设 "none"：比 hint 更弱（编辑器不可见），澄清会话口径为
  "降为 hint"——被否。

## R3 档位实测与锁档依据

**Decision**: 维持澄清会话锁定的 **recommended 档**；recommended-only 的新增
检查类别按 spec FR-005 边缘情形"逐条显式配置并写明理由"承接（R6 个别放宽表）。

**实测（bilibili_api/**，116 文件）**:

| 配置 | error | warning | 说明 |
|---|---|---|---|
| recommended 默认 | 947 | 13,184 | 裸 `# type: ignore` 不生效 |
| recommended + `enableTypeIgnoreComments = true` | 827 | ~12.5k | 裸 ignore 承接（R4） |
| standard（pyright 默认档） | 73 | 24 | pyrefly 同类别口径 |
| **拟定配置**（recommended + R4 + R6 两张表） | **72** | **0** | 修复清单 = R8 |

recommended 与 standard 的差值（754 处 error）全部落在 pyrefly 从未覆盖的类别：
reportMissingTypeArgument 627、reportUninitializedInstanceVariable 58、
reportMissingSuperCall 29、reportSelfClsParameterName 23、reportImportCycles 15、
reportFunctionMemberAccess 9、reportInvalidCast 3、reportInconsistentOverload 2、
reportNoOverloadImplementation 2 等。

**Rationale**: 切换 standard 档 = "全局降低严格度静默吸收"，违反 FR-005 与澄清
会话决定；全量修复 827 处中 627 处需泛型化公共注解、15 处需重构循环导入——
前者触发全量文档再生成，后者直接违反 FR-012 运行时零变化。逐条放宽 + 修复
真实错误（72 处）是唯一同时满足档位锁定与零变化边界的路径。

## R4 存量裸 `# type: ignore` 的语义等价承接

**Decision**: 根与适配器配置均设 `enableTypeIgnoreComments = true`，110 处裸
`# type: ignore` 保持 pyrefly 时代的行级整体抑制语义，源码零改动。

**Rationale（实测）**:
- pyright 系默认（basedpyright 改为 `enableTypeIgnoreComments` 默认 false）
  不识别裸 `# type: ignore`；默认配置下 article.py 17 处裸 ignore 行落 26 条
  诊断，全仓 110 处（parse_link 46 / article 17 / interactive_video 11 /
  geetest 7 / video_uploader 6 / session 6 / ass 8 / 其余散布）对应约 120 条
  被抑制的 error（947 → 827）。
- pyrefly 1.2.0 时代这些行本身不报错（CI 基线全绿佐证），故
  `enableTypeIgnoreComments = true` 是逐行等价的承接，而非豁免扩张。
- 实测其中 47 处在 basedpyright 推断下已不必要
  （reportUnnecessaryTypeIgnoreComment）；该规则降 hint 后不可见，与 pyrefly
  时代同等不可见，不属本次迁移义务。后续可单独重启用该规则做存量清理
  （只收紧方向，符合降档表治理）。

**Alternatives considered**: 逐处转换为规则级 `# basedpyright: ignore[rule]`
（110 处逐一核对）——收益是精确抑制与可审计，但 churn 巨大且部分站点依赖
pyrefly/pyright 推断差异，超出本特性边界；记为后续可选收紧项。

## R5 15 处 pyrefly 注记逐处映射（实测）

全部 15 处在新检查器下仍触发对应规则 → 处置均为"换注记形式、设计意图注释
原样保留"（FR-006），无一处可删（规则仍触发）、无一处需全局豁免：

| 位置 | pyrefly 码 | basedpyright 码 |
|---|---|---|
| `bangumi.py:1371` `set_aid` 赋值 | bad-assignment | reportAttributeAccessIssue |
| `bangumi.py:1372` `set_bvid` 赋值 | bad-assignment | reportAttributeAccessIssue |
| `bangumi.py:1393` `get_bvid` 覆写 | bad-override | reportIncompatibleMethodOverride |
| `bangumi.py:1406` `get_aid` 覆写 | bad-override | reportIncompatibleMethodOverride |
| `bangumi.py:1593` `get_danmakus` | bad-override | reportIncompatibleMethodOverride |
| `bangumi.py:1615` `get_history_danmaku_index` | bad-override | reportIncompatibleMethodOverride |
| `bangumi.py:1628` `send_danmaku` | bad-override | reportIncompatibleMethodOverride |
| `bangumi.py:1641` `recall_danmaku` | bad-override | reportIncompatibleMethodOverride |
| `bangumi.py:1746` `get_ai_conclusion` | bad-override | reportIncompatibleMethodOverride |
| `login_v2.py:488` `img.save(img_dir)` | bad-argument-type | reportArgumentType |
| `_live_danmaku.py:795` `dedeuserid = 0` | bad-assignment | reportAttributeAccessIssue |
| `_live_danmaku.py:815` `dedeuserid = 0` | bad-assignment | reportAttributeAccessIssue |
| `_live_danmaku.py:894` `ws_send(HEARTBEAT)` | bad-argument-type | reportArgumentType |
| `_live_danmaku.py:914` `ws_send(data)` | bad-argument-type | reportArgumentType |
| `player.py:573` 名称重整私有值槽 | missing-attribute | reportAttributeAccessIssue |

两处提及旧工具名的说明性注释（FR-006 后半）：
- `clients/AioHTTPClient.py:376-377`：注释描述 pyrefly 在 Python 3.10 目标下的
  推断怪癖；实测 basedpyright 1.1.414 下该 `cast` 被报
  reportUnnecessaryCast（warning）——推断怪癖已不存在。处置：删除该 `cast`
  （`cast()` 运行时为恒等调用，删除属零运行时变化）并改述/移除注释。
- `utils/_api.py:450`：`spec 005-pyrefly-type-debt FR-004` 为纯历史 spec 名
  引用 → 确认为历史引用后保留（SC-004 除外口径不含源码注释，但该字符串是
  规格文档名而非工具调用；为消除歧义将"pyrefly-type-debt"语境改述为
  "特性 005"表述即可，保留编号）。

## R6 规则降档表（拟定配置实测锚定，权威账本见 data-model.md）

**Decision**: 两级降档，全部写入 `[tool.basedpyright]` 并留痕：

1. **较轻规则降 hint（28 条，实测 fire 集）**——澄清会话"较轻者降为 hint
   不阻断"的落地。统一理由：recommended 档自动降为 warning 的较轻集合；其中
   代码卫生类（reportUnusedImport / reportUnusedVariable / reportUnnecessaryCast
   / reportUnreachable / reportDeprecated 等）已有 ruff F / UP / B 类规则硬性
   把关，无重复拦截价值。实测 fire 计数：reportUnknownArgumentType 6,724、
   reportUnknownMemberType 2,474、reportUnknownVariableType 1,943、
   reportUnknownParameterType 819、reportAny 272、reportMissingParameterType 240、
   reportUnannotatedClassAttribute 216、reportUnusedCallResult 148、
   reportImplicitOverride 134、reportExplicitAny 82、reportUnnecessaryComparison 27、
   reportUnreachable 16、reportPrivateUsage 13、reportUnusedParameter 18、
   reportUnnecessaryIsInstance 17、reportUntypedFunctionDecorator 9、
   reportPrivateLocalImportUsage 4、reportMissingTypeStubs 3、
   reportCallInDefaultInitializer 3、reportRedeclaration 4、
   reportImplicitStringConcatenation 4、reportUnusedFunction 5、reportDeprecated 5、
   reportUnnecessaryCast 1、reportUnusedImport 1、reportUntypedBaseClass 1、
   reportUnusedVariable 1、reportIgnoreCommentWithoutRule 113、
   reportUnnecessaryTypeIgnoreComment 47、
   reportIgnoreCommentWithoutRule 与 reportUnnecessaryTypeIgnoreComment 含于
   enableTypeIgnoreComments 生效后的实测集。
2. **个别放宽（error 级 → hint，逐条留痕）**——FR-005 "逐条显式配置并写明
   理由"的承接项：

| 规则 | 实测计数 | 理由（写入配置注释） |
|---|---|---|
| reportMissingTypeArgument | 627 | 裸 `dict`/`list` 为上游存量注解风格；泛型化涉及 600+ 处公共注解并触发文档全量再生成，超出"运行时零变化"边界 |
| reportUninitializedInstanceVariable | 58 | 实例属性类层注解属上游风格存量，补注解为纯风格翻新 |
| reportMissingSuperCall | 29 | 上游异常/数据类普遍不调 `super().__init__()`；补调存在运行时语义风险（违反 FR-012） |
| reportSelfClsParameterName | 23 | 上游枚举/容器方法首参命名存量（`_video_appeal.py` 等），改名影响文档与下游调用方 |
| reportImportCycles | 15 | 循环导入为有意设计（延迟导入破环，见 `__init__.py` ruff I001 豁免注释）；重构违反 FR-012 |
| reportFunctionMemberAccess | 9 | danmaku2ass 上游对函数对象挂缓存属性（`Cached_Size` 等） |
| reportInvalidCast | 3 | B 站联合返回类型的有意收窄；改写为先转 `object` 再 cast 属写法翻新 |
| reportImplicitAbstractClass | 1（仅适配器） | 补 `ABC` 基类改变 MRO 与实例化语义，违反 FR-012 |
| reportUnsafeMultipleInheritance | 3（仅适配器） | NoneBot 适配器异常层次既有设计 |

**治理（写入契约）**: 降档表条目**只减不增**——移除条目（重新启用规则）为
收紧可随时进行；新增条目 MUST 在 PR 中附实测计数与理由；检查器版本升级
（FR-013 显式变更）MUST 重跑实测并复核全表。该表是"豁免机制退役后"新检查器
时代的对应治理物，功能上对齐原棘轮的"只减不增"哲学。

**Alternatives considered**:
- 切 standard 档（73 error）：全局降档，被 FR-005 禁止——被否。
- 仅降 error 级规则、保留全部 warning：退出码恒 1（R2）——被否。
- lint.py 包装解析 JSON：见 R2——被否。

## R7 可选依赖导入抑制（4 处，FR-003）

**Decision**: 逐处局部注记 `# pyright: ignore[reportMissingImports]` /
`# pyright: ignore[reportMissingModuleSource]` + 一行意图注释，共 4 处：
`tools/ivitools/__main__.py:33`（PyQt6）、`tools/ivitools/player.py:12`（PyQt6）、
`tools/parser/app.py:3`（fastapi）、`_pyinstaller/hook-bilibili_api.py:1`
（PyInstaller.utils.hooks，报 reportMissingModuleSource）。
实现期实测更正：basedpyright 1.40.2 的规则级注记仅支持 `# pyright: ignore[...]`
形态（官方 comments 文档同口径），初稿拟定的 `# basedpyright: ignore[...]`
实测不抑制诊断，已按实测更正（见 verification.md §2）。

**Rationale**: pyright 系配置无 per-module 的 missing-import 抑制等价物
（pyrefly 的 `ignore-missing-imports` 无直接对应键）。逐处注记比
`executionEnvironments` 按目录关闭规则更窄、可审计，对齐既有 15 处注记的
治理惯例；可选依赖安装后注记仍不干扰（模块可解析时规则本就不触发）。

**Alternatives considered**:
- `executionEnvironments`（root = tools/、_pyinstaller/，reportMissingImports =
  "none"）：按目录关闭会把该目录下真实缺失导入也放行——过宽，被否。
- 本地 stub（stubPath 放最小桩）：模块真未安装（venv 中不存在），桩无意义，
  且维护面大——被否。

## R8 修复清单（72 处 error → 0，实测逐条）

修复手段限于：注解、`cast`、局部类型收窄、忽略注记置换（FR-012）。按簇：

1. **注记置换（15 处，R5 表）**——报错即由旧注记失效引起，置换即归零。
2. **可选依赖导入（4 处，R7）**——逐处注记。
3. **`interactive_video.py`（31 处，最大簇；339、396、579×4、580×5、585-589、593×2、596×6、745×7）**：`get_edge_info()` 等返回
   联合类型上的下标/成员访问与 `InteractiveVariable.__init__` 实参类型——
   以局部变量注解 + `cast(dict, ...)` / `cast(Any, ...)` 收窄；396/593 行
   返回值/实参同法。
4. **`parse_link.py`（7 条诊断：113×1、477×6）**：477 行同上收窄；113 行 `_SUBMODULES_IMPORTED`
   常量重定义——以局部变量承载可变标志（模块私有重命名，零运行时语义变化）。
5. **`dynamic.py`（7 条诊断：83×5、86、88）**：`res["uid_list"]` 等联合类型下标——
   局部收窄。
6. **`video.py`（3 处，171/177/204 行）**：`Never` 上的 await（`@sync` 描述符
   推断）与 `URL` 实参——局部收窄 / 注记。
7. **散点**：`_video_download.py:449` 返回类型收窄；`cheese.py:356` None 运算
   收窄；`utils/utils.py:156` deepCheckData 未绑定路径收窄；
   `tools/parser/app.py:70` fastapi 实参收窄；`tools/ivitools/player.py:542`
   `MPlayer.last_position` 类层注解。
8. **适配器（2 处）**：`NoneBotClient.py:413` dict/bytes 实参 → 构造调用收窄。

每处修复不改变公共 API 签名语义（FR-012）；涉及 docstring 者先过 doc_gen
漂移门禁。

## R9 依赖声明、版本固定与 CI / 安装入口

**Decision**:
- 根 `pyproject.toml` dev 组：`pyrefly>=0.1` → `basedpyright==1.40.2`；
  `uv.lock` 重锁。工作区 uv.lock 现存漂移（HEAD 固定 pyrefly==1.2.0，工作区
  已漂至 1.5.0 并引入新报错、退出码 1）随重锁一并收敛——恰为 FR-013 精确
  固定必要性的实证。
- `scripts/lint.py`：两处 pyrefly 调用换 basedpyright（裸调用，配置驱动，
  注释同步改述）；`scripts/type_ratchet.py` 调用步骤整段删除。
- `scripts/type_ratchet.py` 删除；`pyproject.toml` ruff per-file-ignores 中
  其 T201 豁免条目删除。
- `install.py`：回退安装 `pip install ruff basedpyright`；完成提示行
  `uv run pyrefly check ./bilibili_api/` → `uv run basedpyright`。
- CI（`.github/workflows/ci.yml`）：lint job 名称改
  `Lint (ruff + basedpyright, Python ${{ matrix.python-version }})`；步骤、
  触发策略、`DOCS_DRIFT_STRICT=1` 均不动。

## R10 治理文档与变更记录

**Decision**:
- **AGENTS.md**（4 处）：权威文档表与常驻命令的门禁链表述（含棘轮步骤移除）、
  编码规范"类型检查零容忍"条目、"不要做的事"中 ruff/pyrefly 表述。
- **项目宪章 III**：门禁链改写为
  `ruff check` → `ruff format --check` → tests/scripts 阻断检查 →
  `basedpyright check`（基础包 + 适配器两节配置）→ 文档漂移校验；零容忍语义
  重述（recommended 档 + 降档表只减不增 + `enableTypeIgnoreComments` 承接 +
  MUST NOT 新增放宽条目）。版本建议 1.2.1 → 1.3.0（实质性扩充既有约束，
  MINOR）；修订以独立提交完成（`docs: amend constitution to v1.3.0 ...`）。
- **CHANGELOGS/UNRELEASED.md**：新增条目（工具链迁移、零容忍语义、版本号
  不变）；`BILIBILI_API_VERSION` 不动（FR-014）。
- `specs/`、`CHANGELOGS/v18.md`、`v19.md` 历史记录不改写（SC-004 除外口径）。

## R11 耗时实测（SC-005 记录性指标）

本机（Windows 11 / uv run 含解析开销）单步对比：pyrefly（1.5.0 漂移版）
base ≈ 2.6 s / adapter ≈ 1.3 s；basedpyright 1.40.2 base 6.0 s / adapter 3.3 s。
单步均为秒级，占完整门禁（ruff + pytest + doc_gen + 漂移 + 打包）总时长比例
极小。迁移前后完整门禁总耗时在实现批次实测记录（quickstart.md 记录步骤），
显著劣化时在验收记录中说明。

## 未决项

无。所有 NEEDS CLARIFICATION 已由澄清会话 + 本轮实测解决。
