# Contract: 台账格式（抑制与收窄账本、处置记录、测量记录）

**Feature**: 014-basedpyright-downgrade-burndown | **Kind**: 过程数据契约

本契约定义三个台账文件的格式与更新规则。实体字段见
[data-model.md](../data-model.md)；它们是 spec FR-005 / FR-006 / FR-007 /
FR-009 与 SC-004 / SC-005 的可核查载体。

## 文件

| 台账 | 路径（本目录下） | 建立于 |
|---|---|---|
| 抑制与收窄账本 | `ledgers/suppressions.md` | B0 |
| 处置记录 | `ledgers/dispositions.md` | B0 |
| 测量与验收记录 | `verification.md` | B0 |

三个文件随批次更新，与同批次的代码改动一并提交。历史行不改写；计数变化
追加新行。

## `ledgers/suppressions.md`

与源码中的规则级忽略注记、带依据的 `cast` 收窄点一一对应。

```markdown
| kind | location | rules / 目标类型 | category | basis | origin |
|---|---|---|---|---|---|
| suppress | bilibili_api/bangumi.py:1393 | reportIncompatibleMethodOverride | design | Episode 与 Video 的同步 / 异步签名无法无损对齐 | legacy |
| cast | bilibili_api/utils/_anti_spider.py:434 | object → dict[str, Any] | narrow | 激活接口响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点 | legacy |
```

- `kind`：`suppress` / `cast`。
- `category`：`design` / `third-party` / `narrow`。
- `origin`：`legacy`（特性 013 留存）/ `converted`（由裸注记收编）/
  `added`（本特性新增）。
- 约束：`basis` 与源码内注释一致；条目数 MUST 等于源码中的对应注记数
  （可用检索核对：`# pyright: ignore` 的出现次数、`cast(` 的出现次数）。

## `ledgers/dispositions.md`

对"代码行为可疑"诊断逐条定性的结果。

```markdown
| rule | location | class | action | compat_impact | batch |
|---|---|---|---|---|---|
| reportUnusedFunction | bilibili_api/utils/_anti_spider.py:145 | dead-private | 删除（提交 <hash>） | 无 | B6 |
| reportCallInDefaultInitializer | bilibili_api/utils/danmaku.py:66 | defect | 行为修复（提交 <hash>）+ 回归用例 | 行为修复：默认时间戳改为调用时求值 | B1 |
| reportUnusedParameter | bilibili_api/tools/ivitools/download.py:19 | design | 入账（suppressions.md 对应行） | 无 | B6 |
```

- `class` 取值：`cascade` / `annotation` / `redundant` / `dead-private` /
  `defect` / `design` / `signature-compat`。
- `cascade` 类条目随源头修复消失，登记时只记规则与数量，不必逐行。
- `defect` 类 MUST 引用独立的修复提交与离线回归用例。

## `verification.md`

每个批次一节，含：

1. **前后测量**（审计脚本输出摘录）：规则 → 前数量 / 后数量，两个检查单元；
   目标规则合计、保留规则合计、非目标 error 级诊断合计。
2. **本批退役规则**：规则名、退役前最后一次实测计数。
3. **拦截验证**：守卫用例通过；人工抽测记录（quickstart 场景 4）。
4. **门禁与测试**：`scripts/lint.py`、离线测试的结果行。
5. **兼容性**：对外签名快照差集（为空，或逐条登记的差异）。
6. **耗时**：类型检查步骤前后耗时（记录性指标）。

文末维护"终态核对表"：配置不变式 6 条、终态断言 6 条逐项勾选，附三条保留
条目的终态计数。

## 更新规则

- 每批次收尾 MUST 先提交台账（处置 / 入账条目与前测、后测记录），再提交
  "条目移除"提交：台账是退役动作的证据。门禁复跑与负向抽测在条目移除之后
  进行，其结果随后补记入 `verification.md` 并在同一批次内提交。
- 账本与源码不一致（多记、漏记）视为该批次未完成。
- 评审以台账为入口：任意一条忽略 / 收窄都能按 `location` 定位到源码。
