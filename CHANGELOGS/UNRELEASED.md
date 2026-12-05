# 未发布（Unreleased）

> 本节记录已入库但尚未发布版本的变更；发布时再定版本号，并将本节内容并入对应版本的 CHANGELOGS 文件。

## 开发工具链

- refactor(types): 清零 basedpyright 降档表存量（特性 014，`specs/014-basedpyright-downgrade-burndown`，批次 B0–B7）。降档表由启动基线 37 条降档条目清零至 3 条明示保留例外（`reportAny` 7,932 / `reportExplicitAny` 964：开放结构 JSON 载荷的 Any 语义；`reportImportCycles` 15：延迟导入破环），34 条目标规则在基础包与适配器两个检查单元逐批真修 / 入账后成对退役并恢复默认严重度，启动基线 13,240 条被压制诊断清零（终态非目标 error 级诊断 0）。配套新增：`scripts/type_gate_audit.py` 强制全量测量（目标规则提升 error / 保留规则提升 warning 的临时配置副本口径，支持 `--detail` / `--unmasked`）与 `tests/test_offline_type_gate.py` 守卫用例（配置枚举 + 34 组拦截探针 + 杂散配置防护，探针按规则名逐条校准）；`specs/.../ledgers/` 抑制与收窄账本、处置记录与源码严格集合一致（suppress 225 / cast 109）。忽略注记收编：114 处裸 `# type: ignore` 逐处转换 / 删除后关闭行级忽略总开关（`enableTypeIgnoreComments = false`），忽略注记唯一形态为 `# pyright: ignore[规则, …]` + 一行理由。治理文档：AGENTS.md 常驻命令与编码规范同步终态；宪章 III 修订文案与版本定级建议已留档 `specs/.../verification.md`（维护者按流程直接提交 `dev`）。开发依赖：PyQt6 / fastapi 就位以提供可选代码路径类型信息（6d44162）。批内行为修复（各有独立提交与离线回归）：ivitools player 变量赋值命令尾空格（fb8454e）、Danmaku.send_time / new_sessions.begin_ts 缺省调用时求值（0147d48）、vote remove_choice 误用 list.remove（B3）、_api 多行导入忽略绑定行（45cf520）、用户关注 Tag 分页参数与 parse_episode 凭据透传恢复生效（6d35581）、番剧索引 SCORE+ASC 组合校验失效（4b73d10）、has_liked_danmaku 的 ids 序列化必然 TypeError（bba1fd4）。运行时行为与 `BILIBILI_API_VERSION` 不变（纯类型修复不改版本）；离线测试基线 545 通过。

- build(deps): 声明 `typing-extensions>=4.6.0` 为基础包直接依赖（特性 014，research.md R6）：`bilibili_api/utils/credential_store.py` 与 `credential_store_sqlite.py` 已直接导入 `typing_extensions.Self` 而此前仅由传递依赖提供；4.4.0 / 4.5.0 在 Python 3.12 上导入即崩溃，4.6.0 起可用。适配器发行包 `nonebot-adapter/setup.py` 的 `install_requires` 同步追加（适配器随特性 014 的 `@override` 补标直接导入）。`typing-extensions` 已在传递依赖中，安装集合不变。

- build: 类型检查器由 Pyrefly 迁移至 basedpyright（特性 013，`specs/013-basedpyright-migration`）。类型门禁职责由 basedpyright（uv dev 依赖精确固定 `==1.40.2`）整体承接：根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 各建 `[tool.basedpyright]` 配置节（recommended 档 + `enableTypeIgnoreComments = true` 承接存量裸 `# type: ignore`，较轻规则降 hint 与个别放宽条目构成的降档表封闭枚举、只减不增、逐条留痕）；72 处存量 error 在注解 / cast / 局部收窄边界内修复归零，15 处局部忽略注记逐处置换为等价码并保留设计意图注释。零容忍语义不变：任何新增类型错误仍会被 `scripts/lint.py` 直接拦截。配套退役：`scripts/type_ratchet.py` 棘轮与 pyrefly 依赖、配置节、CI / 安装脚本引用全部移除；宪章 III 修订至 v1.3.0。运行时行为零变化，`BILIBILI_API_VERSION` 不变；离线测试基线 531 通过 / 1 跳过维持。

