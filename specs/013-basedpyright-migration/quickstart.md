# Quickstart: 013-basedpyright-migration

**Date**: 2026-11-29 | **目的**: 端到端验证迁移终态（spec SC-001 ~ SC-006）

前置：uv 环境（`uv sync` 已含 dev 组）；工作区干净或改动已提交时测量最准。
测量口径与计数依据见 [research.md](research.md)；契约断言见
[contracts/gate-tooling.md](contracts/gate-tooling.md)。

## 1. 依赖与配置就位

```bash
uv sync                     # dev 组含 basedpyright==1.40.2，不含 pyrefly
uv run basedpyright --version   # 期望：basedpyright 1.40.2（based on pyright 1.1.414）
```

## 2. 类型检查零报错（SC-002）

```bash
# 基础包（仓库根执行）
uv run basedpyright
# 期望：退出码 0，0 errors, 0 warnings（降档规则不进入报告）

# 适配器子项目（独立配置）
cd nonebot-adapter && uv run basedpyright && cd ..
# 期望：退出码 0，0 errors, 0 warnings
```

## 3. 单命令完整门禁全绿（SC-001）

```bash
uv run python scripts/lint.py
# 期望：依次输出 ruff check / format --check / tests+scripts 阻断检查 /
# basedpyright check（基础包与适配器两次）/ 文档漂移 / 打包边界，最终退出码 0
# 类型检查步骤的可辨识证据：日志中出现 basedpyright 输出（无 pyrefly 字样）
```

首次运行如提示 mypy 缓存缺失，脚本会用固定 `mypy==1.18.2` 自动重建后继续
（FR-011 管线不变）。

## 4. 负向测试：拦截力与恢复（SC-003）

```bash
# 引入一处类型错误（示例，任一受检目录均可）
printf 'x: int = "a"\n' >> bilibili_api/__init__.py   # 或在任意函数体内引入
uv run python scripts/lint.py
# 期望：basedpyright 步骤非零退出，输出指明文件与行号

git checkout -- bilibili_api/__init__.py              # 还原
uv run python scripts/lint.py                          # 期望：恢复全绿
```

防呆验证（FR-008，可选）：临时让 basedpyright 不可用（如改 PATH 或重命名
入口），门禁必须明确失败而非放行；验证后还原。

## 5. 旧工具残留检索（SC-004）

```bash
grep -ri "pyrefly" \
  pyproject.toml nonebot-adapter/pyproject.toml install.py \
  scripts/ bilibili_api/ nonebot-adapter/nonebot/ \
  .github/workflows/ AGENTS.md .specify/memory/constitution.md
# 期望：0 命中

grep -ri "pyrefly" specs/ CHANGELOGS/ | wc -l
# 期望：> 0（历史记录原文保留，不改写）
```

## 6. 离线测试基线不变（SC-006）

```bash
uv run pytest -m "not integration"
# 期望：531 passed, 1 skipped（与迁移前一致）
```

## 7. 耗时实测记录（SC-005，记录性指标）

```bash
# 迁移前基线：迁移提交前的父提交上执行同一计时
time (uv run python scripts/lint.py)
# 迁移后：本特性终态提交上执行同一计时
```

将两次总耗时（及本机环境说明）记入验收记录
`specs/013-basedpyright-migration/verification.md`（由 tasks.md T001 创建）；
不作硬性门槛，显著劣化须说明。

## 8. 治理文档与变更记录核对

- `AGENTS.md` 与项目宪章（`.specify/memory/constitution.md`）中门禁链表述为
  basedpyright 且零容忍语义保留（宪章修订为独立提交，版本 1.3.0）；
- `CHANGELOGS/UNRELEASED.md` 含迁移条目；`BILIBILI_API_VERSION` 未变。

## 期望终态一览

| 断言 | 读数 |
|---|---|
| 基础包 / 适配器 basedpyright | 0 error / 0 warning |
| 完整门禁 | 全绿退出 0 |
| 负向注入 | 非零退出 + 定位；还原后恢复 |
| 活动工具链 pyrefly 检索 | 0 命中（specs/CHANGELOGS 除外） |
| 离线测试 | 531 passed / 1 skipped |
| 版本号 | BILIBILI_API_VERSION 不变 |
