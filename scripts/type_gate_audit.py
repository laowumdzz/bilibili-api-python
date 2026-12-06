"""basedpyright 降档表强制全量测量脚本（特性 014）。

对两个检查单元（仓库根基础包 base、nonebot-adapter/ 适配器 adapter）各运行
一次全量类型检查并输出逐规则计数，作为批次前测 / 后测的统一测量口径
（规格 FR-009；contracts/type-gate-config.md「测量契约」）。

行为：

- 逐行解析两处 ``pyproject.toml`` 的 ``[tool.basedpyright]`` 规则行
  （兼容 Python 3.10，不依赖 ``tomllib``）；
- 对每个检查单元生成 ``pyproject.toml`` 的同级临时副本（非默认文件名，
  ``finally`` 中删除）：仍在配置节的目标规则提升为 ``error``、3 条保留规则
  提升为 ``warning``（单列登记），已退役规则按默认严重度原样计数；
- 以检查单元根目录为工作目录运行
  ``basedpyright --project <临时副本> --outputjson``，解析输出并逐规则计数；
- 输出逐规则计数表（规则 × 检查单元）与三组合计——目标规则合计、保留规则
  合计、非目标 error 级诊断合计（含无规则名的诊断）；
- ``--detail``：额外输出逐文件明细（规则 → 文件 → 数量，降序），供批次内
  定位站点，不影响计数表与退出码；
- ``--unmasked``：另以关闭行级忽略总开关的口径（临时副本中
  ``enableTypeIgnoreComments = false``）各测一遍，逐规则并列输出两种计数及
  其差值（即被裸 ``# type: ignore`` 压制的存量；规则级
  ``# pyright: ignore[…]`` 不受该开关影响）。

测量完成退出码为 0（审计脚本是度量工具，不是门禁）；basedpyright 命令
缺失或输出不可解析时非零退出并给出提示。

用法：``uv run python scripts/type_gate_audit.py [--detail] [--unmasked]``
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

REPO_ROOT = Path(__file__).resolve().parent.parent

# 两个检查单元：base = 仓库根（include = ["bilibili_api"]）、
# adapter = nonebot-adapter/（include = ["nonebot"]）。
UNIT_ROOTS: dict[str, Path] = {
    "base": REPO_ROOT,
    "adapter": REPO_ROOT / "nonebot-adapter",
}

TEMP_CONFIG_NAME = "basedpyright.audit.tmp.toml"

# 特性启动时（2026-12-05，basedpyright 1.40.2）降档表全集的 37 条规则名；
# 规则全集固定，已退役规则从配置移除后仍按默认严重度在此计数，
# 使"已退役规则恒为 0"在退役之后仍可逐批核对。
RETAINED_RULES: tuple[str, ...] = (
    "reportAny",
    "reportExplicitAny",
    "reportImportCycles",
)
TARGET_RULES: tuple[str, ...] = (
    # 较轻规则降 hint 组（28 条中的 26 条目标 + 2 条保留已单列）
    "reportUnknownArgumentType",
    "reportUnknownMemberType",
    "reportUnknownVariableType",
    "reportUnknownParameterType",
    "reportMissingParameterType",
    "reportUnannotatedClassAttribute",
    "reportUnusedCallResult",
    "reportImplicitOverride",
    "reportUnnecessaryComparison",
    "reportUnnecessaryIsInstance",
    "reportUnreachable",
    "reportPrivateUsage",
    "reportPrivateLocalImportUsage",
    "reportUntypedFunctionDecorator",
    "reportUntypedBaseClass",
    "reportRedeclaration",
    "reportImplicitStringConcatenation",
    "reportMissingTypeStubs",
    "reportCallInDefaultInitializer",
    "reportUnnecessaryCast",
    "reportUnnecessaryTypeIgnoreComment",
    "reportIgnoreCommentWithoutRule",
    "reportDeprecated",
    "reportUnusedFunction",
    "reportUnusedImport",
    "reportUnusedParameter",
    # 个别放宽组（9 条中的 8 条目标 + reportImportCycles 保留已单列）
    "reportMissingTypeArgument",
    "reportUninitializedInstanceVariable",
    "reportMissingSuperCall",
    "reportSelfClsParameterName",
    "reportFunctionMemberAccess",
    "reportInvalidCast",
    "reportImplicitAbstractClass",
    "reportUnsafeMultipleInheritance",
)
ALL_RULES: tuple[str, ...] = tuple(RETAINED_RULES) + tuple(TARGET_RULES)

_RULE_LINE_RE = re.compile(r'^(report[A-Za-z]+)\s*=\s*"([a-z]+)"\s*(?:#.*)?$')
_IGNORE_SWITCH_RE = re.compile(r"^(enableTypeIgnoreComments\s*=\s*)(true|false)\s*$")


@dataclass
class RunResult:
    """单次 basedpyright 运行的统计结果。

    Attributes:
        counts: 规则名 → 诊断数量（含全部严重度）；无规则名的诊断计入
            ``"<none>"`` 键。
        non_target_error: 规则不在全集（或无规则名）的 error 级诊断数量，
            MUST 为 0。
        per_file: 规则名 → (文件相对路径 → 数量) 的逐文件索引。
        version: 检查器版本串（来自 outputjson 的 ``version`` 字段）。
        elapsed: 本次运行耗时（秒）。
    """

    counts: Counter[str] = field(default_factory=Counter)
    non_target_error: int = 0
    per_file: dict[str, Counter[str]] = field(default_factory=dict)
    version: str = "未知"
    elapsed: float = 0.0


def parse_rule_entries(pyproject_path: Path) -> dict[str, str]:
    """逐行解析 ``[tool.basedpyright]`` 配置节中的规则降档条目。

    Args:
        pyproject_path: ``pyproject.toml`` 路径。

    Returns:
        规则名 → 严重度字面量（如 ``{"reportAny": "hint"}``）的字典，
        仅含 ``reportXxx`` 形式的规则行。

    Raises:
        OSError: 配置文件无法读取。
    """
    entries: dict[str, str] = {}
    in_section = False
    with open(pyproject_path, encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if line.startswith("[") and line.endswith("]"):
                in_section = line == "[tool.basedpyright]"
                continue
            if not in_section:
                continue
            match = _RULE_LINE_RE.match(line)
            if match:
                entries[match.group(1)] = match.group(2)
    return entries


def build_temp_config_text(pyproject_path: Path, *, unmasked: bool) -> str:
    """由原 ``pyproject.toml`` 生成临时配置副本的文本。

    目标规则提升为 ``error``、保留规则提升为 ``warning``；``unmasked`` 为真时
    另将 ``enableTypeIgnoreComments`` 置为 ``false``（关闭行级忽略总开关口径）。
    仅 ``[tool.basedpyright]`` 节内的规则行被改写，其余内容逐行保留。

    Args:
        pyproject_path: 原始 ``pyproject.toml`` 路径。
        unmasked: 是否同时关闭行级忽略总开关。

    Returns:
        临时配置副本的完整文本。

    Raises:
        OSError: 配置文件无法读取。
    """
    override = dict.fromkeys(TARGET_RULES, "error")
    override.update(dict.fromkeys(RETAINED_RULES, "warning"))
    out_lines: list[str] = []
    in_section = False
    with open(pyproject_path, encoding="utf-8") as f:
        for raw_line in f:
            stripped = raw_line.strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                in_section = stripped == "[tool.basedpyright]"
                out_lines.append(raw_line)
                continue
            if in_section:
                rule_match = _RULE_LINE_RE.match(stripped)
                if rule_match and rule_match.group(1) in override:
                    out_lines.append(f'{rule_match.group(1)} = "{override[rule_match.group(1)]}"\n')
                    continue
                switch_match = _IGNORE_SWITCH_RE.match(stripped)
                if unmasked and switch_match:
                    out_lines.append(f"{switch_match.group(1)}false\n")
                    continue
            out_lines.append(raw_line)
    return "".join(out_lines)


def run_basedpyright(unit_root: Path, config_name: str) -> tuple[dict, float]:
    """以检查单元根目录为工作目录运行一次 basedpyright 全量检查。

    Args:
        unit_root: 检查单元根目录（临时配置与其 ``pyproject.toml`` 同级）。
        config_name: 临时配置文件名（经 ``--project`` 显式传入）。

    Returns:
        ``(outputjson 解析结果, 耗时秒)`` 二元组。

    Raises:
        RuntimeError: basedpyright 命令缺失、非正常退出或输出不可解析。
    """
    cmd = ["basedpyright", "--project", config_name, "--outputjson"]
    if shutil.which("uv"):
        argv = ["uv", "run", *cmd]
    else:
        argv = [sys.executable, "-m", *cmd]
    started = time.perf_counter()
    try:
        proc = subprocess.run(argv, cwd=unit_root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError as exc:
        raise RuntimeError(
            f"basedpyright 命令缺失（工作目录 {unit_root}）：{exc}。请先 `uv sync` 安装开发依赖。"
        ) from exc
    elapsed = time.perf_counter() - started
    if proc.returncode not in (0, 1):
        # basedpyright 以 1 表示"发现诊断"，其余退出码视为命令层失败
        raise RuntimeError(
            f"basedpyright 在 {unit_root} 以退出码 {proc.returncode} 结束，输出不可信：\n"
            f"{(proc.stderr or proc.stdout)[-2000:]}"
        )
    try:
        return json.loads(proc.stdout), elapsed
    except json.JSONDecodeError as exc:
        tail = (proc.stdout or proc.stderr)[-2000:]
        raise RuntimeError(f"basedpyright 输出不可解析（--outputjson）：{exc}\n输出末尾：\n{tail}") from exc


def summarize_payload(payload: dict, elapsed: float) -> RunResult:
    """从 ``--outputjson`` 解析结果统计计数、error 级非全集诊断与逐文件索引。

    Args:
        payload: ``basedpyright --outputjson`` 的解析结果。
        elapsed: 本次运行耗时（秒）。

    Returns:
        聚合后的 :class:`RunResult`。

    Raises:
        RuntimeError: 输出缺少 generalDiagnostics 字段（结构不可解析）。
    """
    diagnostics = payload.get("generalDiagnostics")
    if not isinstance(diagnostics, list):
        raise RuntimeError("basedpyright 输出缺少 generalDiagnostics 字段，结构不可解析")
    result = RunResult(version=str(payload.get("version", "未知")), elapsed=elapsed)
    all_rules = set(ALL_RULES)
    for diag in diagnostics:
        rule = diag.get("rule")
        rule_name = rule if isinstance(rule, str) and rule else "<none>"
        result.counts[rule_name] += 1
        if diag.get("severity") == "error" and rule_name not in all_rules:
            result.non_target_error += 1
        file_path = diag.get("file")
        if isinstance(file_path, str) and file_path:
            result.per_file.setdefault(rule_name, Counter())[file_path] += 1
    return result


def measure_unit(unit_root: Path, *, unmasked: bool) -> tuple[RunResult, RunResult | None]:
    """对单个检查单元执行一次（或含 unmasked 口径的两次）测量。

    临时配置写入该单元 ``pyproject.toml`` 的同级目录并在 ``finally`` 中删除，
    异常退出后仓库内不残留临时配置。

    Args:
        unit_root: 检查单元根目录。
        unmasked: 是否额外运行关闭行级忽略总开关的口径。

    Returns:
        ``(常规口径结果, unmasked 口径结果或 None)`` 元组。

    Raises:
        RuntimeError: basedpyright 命令缺失或输出不可解析。
    """
    pyproject_path = unit_root / "pyproject.toml"
    temp_config = unit_root / TEMP_CONFIG_NAME
    try:
        payload, elapsed = _run_with_temp(pyproject_path, temp_config, unmasked=False)
        result = summarize_payload(payload, elapsed)
        unmasked_result: RunResult | None = None
        if unmasked:
            payload2, elapsed2 = _run_with_temp(pyproject_path, temp_config, unmasked=True)
            unmasked_result = summarize_payload(payload2, elapsed2)
        return result, unmasked_result
    finally:
        temp_config.unlink(missing_ok=True)


def _run_with_temp(pyproject_path: Path, temp_config: Path, *, unmasked: bool) -> tuple[dict, float]:
    """写入临时配置副本并运行一次检查（供 measure_unit 复用）。

    Args:
        pyproject_path: 原始 ``pyproject.toml`` 路径。
        temp_config: 临时配置副本路径（非默认文件名）。
        unmasked: 是否以关闭行级忽略总开关的口径生成副本。

    Returns:
        ``(outputjson 解析结果, 耗时秒)`` 二元组。

    Raises:
        RuntimeError: basedpyright 命令缺失或输出不可解析。
    """
    temp_config.write_text(build_temp_config_text(pyproject_path, unmasked=unmasked), encoding="utf-8")
    return run_basedpyright(temp_config.parent, TEMP_CONFIG_NAME)


def _format_counts(rule: str, results: dict[str, RunResult], unmasked_results: dict[str, RunResult] | None) -> str:
    """格式化单条规则的计数行（各检查单元 + 合计，可选 unmasked 差值）。

    Args:
        rule: 规则名。
        results: 检查单元 → 常规口径结果。
        unmasked_results: 检查单元 → unmasked 口径结果（未启用为 None）。

    Returns:
        对齐后的表格行文本。
    """
    total = sum(results[unit].counts.get(rule, 0) for unit in UNIT_ROOTS)
    line = f"{rule:<44}" + "".join(f"{results[unit].counts.get(rule, 0):>9}" for unit in UNIT_ROOTS)
    line += f"{total:>9}"
    if unmasked_results is not None:
        unmasked_total = sum(unmasked_results[unit].counts.get(rule, 0) for unit in UNIT_ROOTS)
        line += f"{unmasked_total:>10}{unmasked_total - total:>+9}"
    return line


def print_report(
    results: dict[str, RunResult],
    unmasked_results: dict[str, RunResult] | None,
    detail: bool,
) -> None:
    """输出逐规则计数表、三组合计与可选的逐文件明细。

    Args:
        results: 检查单元 → 常规口径测量结果。
        unmasked_results: 检查单元 → unmasked 口径结果（未启用为 None）。
        detail: 是否输出逐文件明细。
    """
    print()
    print(
        "== 逐规则计数（目标规则提升为 error、保留规则提升为 warning）"
        + ("，并列关闭行级忽略总开关口径 ==" if unmasked_results is not None else " ==")
    )
    header = f"{'规则':<44}" + "".join(f"{unit:>9}" for unit in UNIT_ROOTS) + f"{'合计':>9}"
    if unmasked_results is not None:
        header += f"{'unmasked':>10}{'差值':>9}"
    print(header)
    target_total = 0
    retained_total = 0
    for rule in TARGET_RULES:
        print(_format_counts(rule, results, unmasked_results))
        target_total += sum(results[unit].counts.get(rule, 0) for unit in UNIT_ROOTS)
    # 已退役规则：规则仍在 TARGET_RULES 全集中、但已不再出现在任一检查单元的
    # 配置节（条目移除即退役，恢复默认严重度）。其计数已由上方目标块按默认
    # 严重度输出，此处仅作归档展示，避免误读为"恒为 0 的存量条目"。
    present_rules: set[str] = set()
    for unit_root in UNIT_ROOTS.values():
        present_rules.update(parse_rule_entries(unit_root / "pyproject.toml"))
    retired = [rule for rule in TARGET_RULES if rule not in present_rules]
    print("—— 已退役规则（已从两处配置移除，恢复默认严重度；计数见上方目标块，此处归档展示）——")
    if not retired:
        print("（尚未有规则退役）")
    else:
        for rule in retired:
            print(_format_counts(rule, results, unmasked_results))
    print("—— 保留规则（单列，不计入目标合计）——")
    for rule in RETAINED_RULES:
        print(_format_counts(rule, results, unmasked_results))
        retained_total += sum(results[unit].counts.get(rule, 0) for unit in UNIT_ROOTS)
    non_target_error_total = sum(results[unit].non_target_error for unit in UNIT_ROOTS)
    print()
    print(
        f"合计: 目标规则 {target_total:,} / 保留规则 {retained_total:,} / 非目标 error 级诊断 {non_target_error_total:,}"
    )
    if unmasked_results is not None:
        diff_total = sum(
            sum(unmasked_results[unit].counts.get(rule, 0) for rule in ALL_RULES)
            - sum(results[unit].counts.get(rule, 0) for rule in ALL_RULES)
            for unit in UNIT_ROOTS
        )
        print(f"被裸 # type: ignore 压制的诊断（全集规则，两口径差值）: {diff_total:,}")
    if detail:
        print()
        print("== 逐文件明细（规则 → 文件 → 数量，降序；仅计数 > 0 的规则） ==")
        for unit, result in results.items():
            print(f"—— {unit} ——")
            for rule in (*TARGET_RULES, *RETAINED_RULES, "<none>"):
                per_file = result.per_file.get(rule)
                if not per_file:
                    continue
                print(f"  {rule} ({sum(per_file.values())}):")
                for file_path, count in sorted(per_file.items(), key=lambda kv: (-kv[1], kv[0])):
                    print(f"    {file_path}: {count}")


def measure_all(detail: bool, unmasked: bool) -> int:
    """执行全量测量并输出报告（脚本主入口逻辑）。

    Args:
        detail: 是否输出逐文件明细。
        unmasked: 是否额外运行关闭行级忽略总开关的口径。

    Returns:
        进程退出码：测量完成 0；命令缺失或输出不可解析非 0。
    """
    results: dict[str, RunResult] = {}
    unmasked_results: dict[str, RunResult] | None = {} if unmasked else None
    mode = "常规" + (" + unmasked" if unmasked else "") + (" + detail" if detail else "")
    print(f"开始全量测量（口径：{mode}）...")
    try:
        for unit, root in UNIT_ROOTS.items():
            result, unmasked_result = measure_unit(root, unmasked=unmasked)
            results[unit] = result
            if unmasked_results is not None:
                assert unmasked_result is not None
                unmasked_results[unit] = unmasked_result
            elapsed_desc = f"{result.elapsed:.1f}s"
            if unmasked_result is not None:
                elapsed_desc += f" + {unmasked_result.elapsed:.1f}s"
            print(
                f"[{unit}] 完成：耗时 {elapsed_desc}，检查器 {result.version}，诊断总数 {sum(result.counts.values()):,}"
            )
    except RuntimeError as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 2
    print_report(results, unmasked_results, detail)
    return 0


def main() -> int:
    """命令行入口：解析参数并执行全量测量。

    Returns:
        进程退出码（0 = 测量完成）。
    """
    parser = argparse.ArgumentParser(description="basedpyright 降档表强制全量测量（特性 014）")
    parser.add_argument("--detail", action="store_true", help="额外输出逐文件明细（规则 → 文件 → 数量）")
    parser.add_argument("--unmasked", action="store_true", help="另测关闭行级忽略总开关口径，输出被裸注记压制的存量")
    args = parser.parse_args()
    return measure_all(detail=args.detail, unmasked=args.unmasked)


if __name__ == "__main__":
    sys.exit(main())
