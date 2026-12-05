# 未发布（Unreleased）

> 本节记录已入库但尚未发布版本的变更；发布时再定版本号，并将本节内容并入对应版本的 CHANGELOGS 文件。

## 开发工具链

- build(deps): 声明 `typing-extensions>=4.6.0` 为基础包直接依赖（特性 014，research.md R6）：`bilibili_api/utils/credential_store.py` 与 `credential_store_sqlite.py` 已直接导入 `typing_extensions.Self` 而此前仅由传递依赖提供；4.4.0 / 4.5.0 在 Python 3.12 上导入即崩溃，4.6.0 起可用。适配器发行包 `nonebot-adapter/setup.py` 的 `install_requires` 同步追加（适配器随特性 014 的 `@override` 补标直接导入）。`typing-extensions` 已在传递依赖中，安装集合不变。

- build: 类型检查器由 Pyrefly 迁移至 basedpyright（特性 013，`specs/013-basedpyright-migration`）。类型门禁职责由 basedpyright（uv dev 依赖精确固定 `==1.40.2`）整体承接：根 `pyproject.toml` 与 `nonebot-adapter/pyproject.toml` 各建 `[tool.basedpyright]` 配置节（recommended 档 + `enableTypeIgnoreComments = true` 承接存量裸 `# type: ignore`，较轻规则降 hint 与个别放宽条目构成的降档表封闭枚举、只减不增、逐条留痕）；72 处存量 error 在注解 / cast / 局部收窄边界内修复归零，15 处局部忽略注记逐处置换为等价码并保留设计意图注释。零容忍语义不变：任何新增类型错误仍会被 `scripts/lint.py` 直接拦截。配套退役：`scripts/type_ratchet.py` 棘轮与 pyrefly 依赖、配置节、CI / 安装脚本引用全部移除；宪章 III 修订至 v1.3.0。运行时行为零变化，`BILIBILI_API_VERSION` 不变；离线测试基线 531 通过 / 1 跳过维持。
