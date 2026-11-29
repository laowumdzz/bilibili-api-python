# Verification: 013-basedpyright-migration

> 验收记录（SC-005 耗时对比 + 终态断言核对）。由 T001 创建，T028 追加迁移后数据。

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
