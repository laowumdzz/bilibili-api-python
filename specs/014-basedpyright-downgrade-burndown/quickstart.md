# Quickstart: 清零 Basedpyright 降档表存量 — 验证指南

**Feature**: 014-basedpyright-downgrade-burndown | **Date**: 2026-12-05

本指南给出可执行的验证场景，证明特性按规格交付。契约细节见
[contracts/](contracts/)，批次与台账见 [data-model.md](data-model.md)，不在此
重复。

## 前置

```bash
uv sync                                                    # 含 dev 组：basedpyright==1.40.2
uv run basedpyright --version                              # 期望 1.40.2
git switch -c 014-basedpyright-downgrade-burndown dev      # 功能分支从 dev 切出
uv run pytest -m "not integration"                         # 基线：531 通过 / 1 跳过
```

B0 之后额外确认可选依赖的类型信息已就位：

```bash
uv run python -c "import importlib.util as u; print(u.find_spec('PyQt6') is not None, u.find_spec('fastapi') is not None)"
# 期望：True True
```

## 场景 1：复现基线

```bash
uv run python scripts/type_gate_audit.py
```

**预期**：34 条目标规则的逐规则计数与 spec.md 基线表一致——基础包合计
12,927、适配器 313；`reportMissingTypeArgument` 648、
`reportUnknownArgumentType` 6,557（两个检查单元之和）；3 条保留规则单列。
退出码 0。

**脚本就绪前的手工口径**（仅 B0 之前使用）：复制两处 `[tool.basedpyright]`
为仓库外的临时配置，把不在保留清单中的降档条目改为 `error`，以
`uv run basedpyright --project <临时配置> --outputjson` 运行并逐规则统计。
不得在仓库内留下 `pyrightconfig.json`。

## 场景 2：每批次验收（B1–B7 通用循环）

1. **前测**：`uv run python scripts/type_gate_audit.py`，输出存档。
2. **实现**：按批次范围修复；忽略注记与 `cast` 同步写入
   `ledgers/suppressions.md`，可疑诊断定性写入 `ledgers/dispositions.md`。
3. **后测**：再次运行审计脚本，与 `contracts/type-gate-config.md`
   "中间态断言"逐条核对：条目数不增；目标规则合计较上一批次下降；未退役规则计数不增（签名补全后
   显形的被掩盖诊断所导致的回升除外，须登记规则、数量与处置批次）；已退役
   规则恒为 0；非目标 error 级诊断为 0。
4. **文档**：触及公共签名时运行
   `uv run --with "mypy==1.18.2" python scripts/doc_gen.py`，随后
   `git status --short docs/` 只应出现本批次预期内的再生文件。
5. **门禁与测试**：

   ```bash
   uv run python scripts/lint.py
   uv run pytest -m "not integration"
   ```

   两者全绿；守卫用例 `tests/test_offline_type_gate.py` 通过。
6. **成对退役**：对实测已为 0 的规则，从两处配置同时移除条目，并从守卫
   用例的"尚未退役规则集合"中删除同名条目（同一批次）。
7. **兼容性**（触及公开签名的批次）：做场景 5 的签名快照对比。
8. **记账**：在 `verification.md` 追加本批次一节（格式见
   `contracts/ledgers.md`）。

## 场景 3：终态验证（B8）

```bash
uv run basedpyright                       # 仓库根：期望 0 error、0 warning，退出码 0
cd nonebot-adapter && uv run basedpyright # 适配器：同上
uv run python scripts/type_gate_audit.py  # 34 条目标规则均为 0
uv run python scripts/lint.py             # 全绿
uv run pytest -m "not integration"        # 全绿
```

逐项核对 `contracts/type-gate-config.md` 的"配置不变式"与"终态断言"：

- 两处配置各恰 3 条降档条目，行尾注释载明终态实测计数与理由；
  `enableTypeIgnoreComments = false`。
- 守卫用例的"尚未退役规则集合"恰为 `reportAny`、`reportExplicitAny`、
  `reportImportCycles`。
- `grep -rnE "#\s*type:\s*ignore" bilibili_api nonebot-adapter/nonebot` 命中 0。
- 审计脚本可选口径（关闭行级忽略总开关）与常规口径的逐规则差值均为 0：
  不存在仍被裸注记压制的诊断（B7 关闭总开关后两者本就一致）。
- 账本与源码一致：`ledgers/suppressions.md` 条目数等于源码中
  `# pyright: ignore` 与 `cast(` 的出现次数。
- `git status --short` 中不存在 basedpyright 基线文件。
- 运行时安装集合较启动基线无新增包（`uv lock` 解析结果对比），仅有
  `typing-extensions` 的直接依赖声明。

## 场景 4：负向抽测（人工，每批次对一条本批退役规则）

在受检目录故意引入一处该规则名下的问题（如 `x: int = "a"` 类的显式注解
错误，或本批规则对应的探针片段），运行：

```bash
uv run python scripts/lint.py
```

**预期**：非零退出，输出含文件、行号与规则名。还原后重跑恢复全绿。基础包
与适配器两个检查单元 MUST 都被抽测过（跨批次累计）。全量规则的逐条拦截
由守卫用例的探针覆盖，无需手工重复。

## 场景 5：对外签名快照对比（实现期临时工具，不入库）

1. 在批次开始前，用临时脚本遍历 `bilibili_api` 全部公开可调用对象，导出
   `inspect.signature`（参数名、种类、默认值，**不含注解**）与各 dataclass
   的字段名集合，保存为 JSON。
2. 批次结束后再次导出，做差集。
3. **预期**：差集为空。确有差异（如缺陷修复改变了默认值表示）MUST 逐条
   登记在 `verification.md` 并对应到独立评审过的修复提交。

注意：脚本须在导入库时避免触发网络与凭据读取（纯导入即可，不调用任何
接口函数）。

## 场景 6：忽略注记收编批次（B7）的专项检查

1. 收编前先记录每处裸注记所在行"当时实际被压制的规则"：在仓库外副本中
   去掉注记后用审计口径测量，按行归集（逐规则计数可直接取审计脚本关闭行级
   忽略总开关的可选口径）。
2. 收编后：逐处核对 `# pyright: ignore[…]` 的规则集合不大于第 1 步的记录
   （抑制范围只减不增）。
3. 开关关闭后 `uv run basedpyright`（两个检查单元）仍 0 error、0 warning。
4. `tests/test_offline_type_gate.py` 中两条忽略注记规则对应的探针片段已能
   报出。

## 场景 7：门禁耗时记录

在 B0 与 B8 各记录一次 `uv run python scripts/lint.py` 的总耗时与两个
检查单元的 `timeInSec`（审计脚本输出），写入 `verification.md`。记录性
指标，不作硬性门槛（规格 Assumptions）。
