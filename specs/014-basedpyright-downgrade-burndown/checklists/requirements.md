# Specification Quality Checklist: 清零 Basedpyright 降档表存量

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-12-05
**Feature**: [spec.md](../spec.md)

## Content Quality

- [x] No implementation details (languages, frameworks, APIs)
- [x] Focused on user value and business needs
- [x] Written for non-technical stakeholders
- [x] All mandatory sections completed

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain
- [x] Requirements are testable and unambiguous
- [x] Success criteria are measurable
- [x] Success criteria are technology-agnostic (no implementation details)
- [x] All acceptance scenarios are defined
- [x] Edge cases are identified
- [x] Scope is clearly bounded
- [x] Dependencies and assumptions identified

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria
- [x] User scenarios cover primary flows
- [x] Feature meets measurable outcomes defined in Success Criteria
- [x] No implementation details leak into specification

## Notes

- 本特性为类型门禁治理：Basedpyright 规则名、降档表、行级忽略总开关、门禁与
  测试命令是特性自身的领域对象与验收口径（同特性 005、013 的规格先例），
  出现在背景、需求与验收标准中属有意为之，不视为"实现细节泄漏"。HOW 层
  内容——`Any` 的具体使用范围约定、存根包选型、逐站点采用何种修复手段、
  批次划分与账本文件形态——已全部留待规划阶段。
- 无 [NEEDS CLARIFICATION] 标记。范围与关键决策已于 2026-12-05 澄清会话
  锁定（5 问，见 spec.md Clarifications）：2 条 `Any` 规则保留为明示例外、
  其余 35 条退役；有意设计站点零破坏 + 逐处忽略；未使用符号删私有死代码、
  公开的保留；`cast` 仅限有依据的收窄；允许声明已在传递依赖中的库。规划
  阶段补充第 6 问：`reportImportCycles` 的诊断为文件级、无法逐处抑制，同样
  保留全局降档（降档表终态 37 → 3，清零范围 34 条 / 13,240 条）。未
  提问的默认仍记录在 Assumptions，其中"行级忽略总开关随裸注记清零一并
  关闭"沿用特性 013 契约的既有口径，属低影响项。
- 背景计数为 2026-12-05 实测（检查器固定版本 1.40.2）：把两处配置的 37 条
  降档条目临时提升为阻断级别后，以机器可读输出逐规则统计；测量在临时副本
  上进行，受版本控制的配置未被改动。表内合计经脚本复核（全部 37 行，
  13,235 + 884 = 14,119；清零范围 34 行，12,927 + 313 = 13,240）。
- 引用事实已对仓库或实验核实：`CHANGELOGS/v19.md`"真实 bug 修复"节恰为
  9 条（对应用户故事 4 的先例陈述）；检查器文本输出含规则名（支撑 SC-003
  与 FR-010 的"报出文件、行号与规则名"）；本地同名 `override` 垫片不被
  检查器认可、仅 `typing_extensions.override` 有效（支撑 FR-013 与"直接
  依赖声明补全"边缘情形）；`pb/` 生成模块的诊断全部落在保留的
  `reportAny` 名下（266 条）；`reportFunctionMemberAccess` 当前为 0 但并非
  真死——`danmaku2ass` 的签名补全类型后会报出 9 条（仓库外副本实验）。
- 离线测试基线 531 通过 / 1 跳过为 2026-12-05 本机实测。
- 验证于 2026-12-05：specify 阶段第 1 轮全部通过（仅一处措辞校正："290
  条需凭据用例"改为"290 条集成用例"）；澄清会话（5 问）后复检，16 项状态
  无变化（16/16 → 16/16）。集成澄清答案时另做了几处一致性修正、未经提问：
  "降档表逐批严格递减"改为"不增"（级联型规则可分批推进，并非每批都有
  规则退役）；批次回升判据改为"较启动基线"（保留的两条规则计数预期上升）；
  术语统一为"检查单元"与"抑制与收窄账本"；生成代码边缘情形按实测改述。
