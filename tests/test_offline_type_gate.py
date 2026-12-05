"""类型门禁守卫用例（特性 014，contracts/type-gate-config.md「守卫用例契约」）。

三部分，全部离线（仅启动本地检查器进程，不触网、不用凭据）：

1. **配置守卫**：解析两处 ``[tool.basedpyright]`` 规则行，断言两处集合相等，
   且恰好等于本模块登记的"尚未退役规则集合"常量 :data:`ACTIVE_RULES`。
   该常量是 RuleEntry 状态的载体：每退役一条规则，从中删除一个名字，
   与两处配置的条目移除同一提交。
2. **拦截探针**：:data:`PROBE_FILES` 为全部 34 条目标规则各备一组最小违规
   片段文件（违规行含 ``# VIOLATION`` 行标记）；对每条**不在**
   :data:`ACTIVE_RULES` 中的规则（即已退役），用项目真实配置检查探针文件，
   断言输出含该规则的文件、行号与规则名；基础包与适配器两个检查单元各跑一次。
3. **杂散文件防护**：仓库根与 ``nonebot-adapter/`` 下不存在
   ``pyrightconfig.json`` 与审计脚本的临时配置文件名。

防呆：检查器无法启动或输出不可解析时用例失败（而非跳过）。
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

import pytest

from scripts.type_gate_audit import RETAINED_RULES, TARGET_RULES, parse_rule_entries

REPO_ROOT = Path(__file__).resolve().parent.parent
UNIT_ROOTS: dict[str, Path] = {
    "base": REPO_ROOT,
    "adapter": REPO_ROOT / "nonebot-adapter",
}
TEMP_CONFIG_NAME = "basedpyright.audit.tmp.toml"

# "尚未退役规则集合"（RuleEntry 状态载体）：初值为特性启动时两处配置的
# 37 条规则名（3 条保留 + 34 条目标）。每退役一条规则移入 :data:`RETIRED_RULES`，
# 与两处配置的条目移除同一提交。
RETIRED_RULES: frozenset[str] = frozenset(
    {
        # B0
        "reportUntypedBaseClass",  # 开发依赖 PyQt6 / fastapi 就位后实测两单元为 0
        "reportFunctionMemberAccess",  # 启动时即为 0（"死条目"；签名补全后由 B2 真修）
        # B4
        "reportUnknownArgumentType",
        "reportUnknownMemberType",
        "reportUnknownVariableType",
        "reportUnknownParameterType",
        # B3
        "reportUnannotatedClassAttribute",
        "reportUninitializedInstanceVariable",
        "reportMissingParameterType",
        "reportUntypedFunctionDecorator",
        "reportMissingTypeStubs",
        # B2
        "reportMissingTypeArgument",  # 地基批次：全量容器类型参数补全后两单元实测归零
        # B1
        "reportUnusedImport",
        "reportDeprecated",
        "reportRedeclaration",
        "reportUnnecessaryCast",
        "reportImplicitStringConcatenation",
        "reportInvalidCast",
        "reportCallInDefaultInitializer",
        # B5
        "reportImplicitOverride",  # B5 全量补 @override 与 super().__init__() 后两单元实测归零
        "reportMissingSuperCall",  # B5 补调 super().__init__()（限无运行时语义风险的既有覆写）
        "reportSelfClsParameterName",  # B5 全量归一 self 首参命名后两单元实测归零
        "reportPrivateUsage",  # B5 私有符号跨模块使用点逐一给出设计依据或改名后实测归零
        "reportPrivateLocalImportUsage",  # B5 反爬层内私有导入给出「反爬集中管理」依据后实测归零
        "reportUnsafeMultipleInheritance",  # B5 适配器异常层次 MRO 复核后实测归零（既有设计）
        "reportImplicitAbstractClass",  # B5 适配器抽象基类补 ABC 声明后实测归零
        # B6
        "reportUnusedCallResult",  # B6 135 处协议性返回值统一显式丢弃（_ = f()）后两单元实测归零
        "reportUnnecessaryComparison",  # B6 恒真判定三分处置（缺陷修复 / 注解如实化 / 防御保留）后归零
        "reportUnnecessaryIsInstance",  # B6 同上三分处置后归零
        "reportUnreachable",  # B6 不可达死分支移除 + 注解外输入守卫保留入账后归零
        "reportUnusedParameter",  # B6 缺陷修复（pn/ps、credential 透传）+ 回调占位逐处入账后归零
        "reportUnusedFunction",  # B6 死代码删除（3 处）+ 跨模块分析盲区逐处入账后归零
        # B7
        "reportUnnecessaryTypeIgnoreComment",  # B7 全部裸注记收编 / 删除后总开关关闭，规则名下归零
        "reportIgnoreCommentWithoutRule",  # B7 同上：收编后源码不再存在不带规则名的忽略注记
    }
)
ACTIVE_RULES: frozenset[str] = (frozenset(RETAINED_RULES) | frozenset(TARGET_RULES)) - RETIRED_RULES

# B7 关闭行级忽略总开关（enableTypeIgnoreComments = false）后，这两条规则的
# 检测对象（`# type: ignore` 形态注记）对检查器完全失效——规则结构性恒 0，
# 其探针按设计不再报出（配置守卫仍确保条目只减不增）。
STRUCTURALLY_DEAD_RULES: frozenset[str] = frozenset(
    {
        "reportUnnecessaryTypeIgnoreComment",
        "reportIgnoreCommentWithoutRule",
    }
)

# 探针片段：规则名 → {相对路径: 文件内容}；恰有一个文件含 ``# VIOLATION``
# 行内标记，探针行号由标记行位置推导。片段只存放于本模块，运行时写入
# pytest 临时目录，不落为仓库内 .py 文件（会被 ruff 检查）。
PROBE_FILES: dict[str, dict[str, str]] = {
    "reportMissingTypeArgument": {
        "probe.py": """d: dict = {}  # VIOLATION
_ = d
"""
    },
    "reportUnknownArgumentType": {
        "probe.py": """def take(a: int) -> None:
    pass


d: dict = {}
take(d["k"])  # VIOLATION
"""
    },
    "reportUnknownMemberType": {
        "probe.py": """d: dict = {}
m = d.get  # VIOLATION
_ = m
"""
    },
    "reportUnknownVariableType": {
        "probe.py": """d: dict = {}
v = d["k"]  # VIOLATION
_ = v
"""
    },
    "reportUnknownParameterType": {"probe.py": "def g(p: list) -> None:  # VIOLATION\n    pass\n"},
    "reportMissingParameterType": {"probe.py": "def g(p) -> None:  # VIOLATION\n    pass\n"},
    "reportUnannotatedClassAttribute": {"probe.py": "class C:\n    attr = 42  # VIOLATION\n"},
    "reportUninitializedInstanceVariable": {
        # 该规则仅在"实例变量未在类体或 __init__ 中初始化"（在其余方法内赋值）时报出
        "probe.py": """class C:
    def setup(self) -> None:
        self.x = 1  # VIOLATION
"""
    },
    "reportUnusedCallResult": {
        "probe.py": """def make() -> int:
    return 1


make()  # VIOLATION
"""
    },
    "reportImplicitOverride": {
        "probe.py": """class A:
    def foo(self) -> None:
        pass


class B(A):
    def foo(self) -> None:  # VIOLATION
        pass
"""
    },
    "reportUnnecessaryComparison": {
        "probe.py": """x: int = 1
r = x == "1"  # VIOLATION
_ = r
"""
    },
    "reportUnnecessaryIsInstance": {"probe.py": "x: int = 1\nr = isinstance(x, int)  # VIOLATION\n_ = r\n"},
    "reportUnreachable": {
        "probe.py": """def f() -> int:
    return 1
    print("never")  # VIOLATION
"""
    },
    "reportPrivateUsage": {
        "probe.py": """class C:
    def __init__(self) -> None:
        self._secret = 1


c = C()
print(c._secret)  # VIOLATION
"""
    },
    "reportPrivateLocalImportUsage": {
        # 自包含最小包：middle.py 从 definer 转导入 Thing 但未导出，probe.py 经 middle
        # 导入即报"未从模块导出"（与 parse_link.py 经 ..user 转导入 ChannelSeries 同型）
        "pkg/__init__.py": "",
        "pkg/definer.py": "class Thing:\n    pass\n",
        "pkg/middle.py": "from .definer import Thing\n\n_ = Thing\n",
        "pkg/probe.py": "from .middle import Thing  # VIOLATION\n\n_ = Thing\n",
    },
    "reportUntypedFunctionDecorator": {
        # 与 _live_danmaku.py 的 @self.on("TIMEOUT") 同型：装饰器工厂返回裸 Callable
        # （类型参数未知），应用时遮蔽被装饰函数的类型（报在被装饰函数行）
        "probe.py": """from collections.abc import Callable


class Emitter:
    def on(self, name: str) -> Callable:

        def wrap(fn):
            return fn

        return wrap


e = Emitter()


@e.on("x")  # VIOLATION
def handler(data):
    _ = data
"""
    },
    "reportUntypedBaseClass": {
        "probe.py": """from totally_missing_pkg_xyz import Base as _Base


class C(_Base):  # VIOLATION
    pass
"""
    },
    "reportRedeclaration": {
        # 该规则报在首个声明处（"x" 已被重新声明）
        "probe.py": """x: int = 1  # VIOLATION
x: str = "a"
_ = x
"""
    },
    "reportImplicitStringConcatenation": {
        "probe.py": """s = "a" "b"  # VIOLATION
_ = s
"""
    },
    "reportMissingTypeStubs": {"probe.py": "import brotli  # VIOLATION\n\n_ = brotli\n"},
    "reportCallInDefaultInitializer": {
        "probe.py": """import time


def f(t: float = time.time()) -> None:  # VIOLATION
    _ = t
"""
    },
    "reportUnnecessaryCast": {
        # 与 NoneBotClient.py 同型：源表达式已为 Any，cast(Any, …) 即多余
        "probe.py": """from typing import Any, cast

x: Any = {}
y = cast(Any, x)  # VIOLATION
_ = y
"""
    },
    "reportUnnecessaryTypeIgnoreComment": {"probe.py": "x: int = 1  # type: ignore  # VIOLATION\n_ = x\n"},
    "reportIgnoreCommentWithoutRule": {"probe.py": "x: int = 1  # type: ignore  # VIOLATION\n_ = x\n"},
    "reportDeprecated": {
        "probe.py": """from typing import Union

x: Union[int, str]  # VIOLATION
_ = x
"""
    },
    "reportUnusedFunction": {"probe.py": "def _never_called() -> None:  # VIOLATION\n    pass\n"},
    "reportUnusedImport": {"probe.py": "import json  # VIOLATION\n"},
    "reportUnusedParameter": {"probe.py": "def f(unused: int) -> None:  # VIOLATION\n    pass\n"},
    "reportMissingSuperCall": {
        "probe.py": """class Base2:
    def __init__(self) -> None:
        self.loaded = True


class Child(Base2):
    def __init__(self) -> None:  # VIOLATION
        self.ready = True
"""
    },
    "reportSelfClsParameterName": {
        "probe.py": """class C:
    def method(cls) -> None:  # VIOLATION
        _ = cls
"""
    },
    "reportFunctionMemberAccess": {
        "probe.py": """def fn() -> None:
    pass


fn.custom_attr = 1  # VIOLATION
"""
    },
    "reportInvalidCast": {
        "probe.py": """from typing import cast

x: int = 1
y = cast(str, x)  # VIOLATION
_ = y
"""
    },
    "reportImplicitAbstractClass": {
        "probe.py": """from abc import ABC, abstractmethod


class Base3(ABC):
    @abstractmethod
    def send(self) -> None: ...


class Incomplete(Base3):  # VIOLATION
    pass
"""
    },
    "reportUnsafeMultipleInheritance": {
        "probe.py": """class Left:
    def __init__(self) -> None:
        self.left = 1


class Right:
    def __init__(self) -> None:
        self.right = 2


class Joined(Left, Right):  # VIOLATION
    pass
"""
    },
}


def _probe_marker(probe_files: dict[str, str]) -> tuple[str, int]:
    """在探针文件组中定位 VIOLATION 标记，返回 (相对路径, 1-based 行号)。

    Args:
        probe_files: 规则的探针文件组（相对路径 → 内容）。

    Returns:
        标记所在文件的相对路径与行号。

    Raises:
        ValueError: 标记缺失或不唯一。
    """
    hits: list[tuple[str, int]] = []
    for rel_path, content in probe_files.items():
        for line_no, line in enumerate(content.splitlines(), start=1):
            if "# VIOLATION" in line:
                hits.append((rel_path, line_no))
    if len(hits) != 1:
        raise ValueError(f"探针文件组应恰有 1 处 VIOLATION 标记，实际 {len(hits)} 处")
    return hits[0]


def _run_basedpyright_outputjson(unit_root: Path, files: list[Path]) -> dict[str, Any]:
    """以检查单元真实配置运行一次 basedpyright --outputjson（探针口径）。

    Args:
        unit_root: 检查单元根目录（其 ``pyproject.toml`` 即真实配置）。
        files: 显式传入的探针文件路径列表。

    Returns:
        解析后的 outputjson 字典。

    Raises:
        AssertionError: 命令缺失或输出不可解析（防呆：失败而非跳过）。
    """
    file_args = [str(f) for f in files]
    if shutil.which("uv"):
        argv = ["uv", "run", "basedpyright", "--project", "pyproject.toml", "--outputjson", *file_args]
    else:
        argv = [sys.executable, "-m", "basedpyright", "--project", "pyproject.toml", "--outputjson", *file_args]
    proc = subprocess.run(argv, cwd=unit_root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode not in (0, 1):
        raise AssertionError(
            f"basedpyright 探针运行失败（exit={proc.returncode}，工作目录 {unit_root}）：\n"
            f"{(proc.stderr or proc.stdout)[-2000:]}"
        )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"basedpyright 探针输出不可解析：{exc}\n{(proc.stdout or proc.stderr)[-2000:]}") from exc


def _diagnostics_at(payload: dict[str, Any]) -> dict[tuple[str, str, int], list[str]]:
    """把 outputjson 的诊断归集为 (规则, 解析后文件绝对路径, 1-based 行号) → 严重度列表。

    Args:
        payload: ``--outputjson`` 解析结果。

    Returns:
        以 (规则名, 文件路径, 行号) 为键的严重度列表（无规则名或文件级诊断不入表）。
    """
    index: dict[tuple[str, str, int], list[str]] = {}
    for diag in payload.get("generalDiagnostics", []):
        rule = diag.get("rule")
        file_path = diag.get("file")
        line = diag.get("range", {}).get("start", {}).get("line")
        if isinstance(rule, str) and isinstance(file_path, str) and isinstance(line, int):
            index.setdefault((rule, str(Path(file_path).resolve()), line + 1), []).append(str(diag.get("severity")))
    return index


@pytest.fixture(scope="session")
def probe_setup(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[dict[str, dict[tuple[str, str, int], list[str]]], dict[str, tuple[Path, int]]]:
    """每个检查单元运行一次探针检查，返回（单元 → 诊断索引, 规则 → 标记位置）。

    探针文件组按规则写入会话级临时目录（目录名即规则名），两个检查单元各跑
    一次；检查器缺失或输出不可解析时直接失败（防呆语义）。

    Args:
        tmp_path_factory: pytest 会话级临时目录工厂。

    Returns:
        (检查单元名 → :func:`_diagnostics_at` 索引, 规则名 → (标记文件绝对路径, 行号))
        二元组。
    """
    probe_root = tmp_path_factory.mktemp("type_gate_probes")
    files: list[Path] = []
    markers: dict[str, tuple[Path, int]] = {}
    for rule, probe_files in PROBE_FILES.items():
        rule_dir = probe_root / rule
        rule_dir.mkdir()
        for rel_path, content in probe_files.items():
            target = rule_dir / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            files.append(target)
        marker_rel, marker_line = _probe_marker(probe_files)
        markers[rule] = (rule_dir / marker_rel, marker_line)
    results: dict[str, dict[tuple[str, str, int], list[str]]] = {}
    for unit, root in UNIT_ROOTS.items():
        payload = _run_basedpyright_outputjson(root, files)
        results[unit] = _diagnostics_at(payload)
    return results, markers


def test_config_guard_two_units_identical_and_matches_active_set() -> None:
    """两处 [tool.basedpyright] 条目一致，且恰为 ACTIVE_RULES（配置守卫）。"""
    base_entries = parse_rule_entries(REPO_ROOT / "pyproject.toml")
    adapter_entries = parse_rule_entries(UNIT_ROOTS["adapter"] / "pyproject.toml")
    assert set(base_entries) == set(adapter_entries), (
        f"两处配置的降档条目集合不一致：base 独有 {set(base_entries) - set(adapter_entries)}，"
        f"adapter 独有 {set(adapter_entries) - set(base_entries)}"
    )
    assert set(base_entries) == set(ACTIVE_RULES), (
        f"配置条目与尚未退役规则集合不符：多出 {set(base_entries) - set(ACTIVE_RULES)}，"
        f"缺失 {set(ACTIVE_RULES) - set(base_entries)}"
    )


def test_probe_files_cover_all_target_rules() -> None:
    """探针文件组覆盖全部 34 条目标规则且各恰有 1 处 VIOLATION 标记。"""
    assert set(PROBE_FILES) == set(TARGET_RULES)
    for probe_files in PROBE_FILES.values():
        _probe_marker(probe_files)


@pytest.mark.parametrize("unit", sorted(UNIT_ROOTS))
def test_retired_rules_probes_fire(
    probe_setup: tuple[dict[str, dict[tuple[str, str, int], list[str]]], dict[str, tuple[Path, int]]],
    unit: str,
) -> None:
    """对已退役规则（不在 ACTIVE_RULES 中的目标规则）断言探针报出文件、行号与规则名。

    Args:
        probe_setup: 会话级探针结果（诊断索引与标记位置表）。
        unit: 检查单元名。
    """
    results, markers = probe_setup
    index = results[unit]
    for rule, _probe_files in PROBE_FILES.items():
        if rule in ACTIVE_RULES:
            continue  # 尚未退役：不参与断言（仍为降档严重度，退役后本循环覆盖）
        if rule in STRUCTURALLY_DEAD_RULES:
            continue  # 总开关关闭后检测对象失效：探针按设计不报出（见常量处说明）
        marker_path, expect_line = markers[rule]
        hits = [line for (r, file_path, line) in index if r == rule and file_path == str(marker_path)]
        assert hits, f"[{unit}] 已退役规则 {rule} 的探针未在标记文件 {marker_path} 报出任何诊断"
        assert expect_line in hits, f"[{unit}] 已退役规则 {rule} 未在预期行 {expect_line} 报出（实际行 {hits}）"


@pytest.mark.parametrize("unit_root", sorted(UNIT_ROOTS.values(), key=lambda p: str(p)))
def test_no_stray_config_files(unit_root: Path) -> None:
    """仓库根与 nonebot-adapter/ 下不存在杂散检查配置文件（守卫契约第 3 条）。"""
    stray = [unit_root / "pyrightconfig.json", unit_root / TEMP_CONFIG_NAME]
    present = [str(p) for p in stray if p.exists()]
    assert not present, f"存在杂散检查配置文件：{present}"


def test_checker_available_or_fail() -> None:
    """防呆：basedpyright 不可用（命令缺失）时本用例失败而非跳过。"""
    if shutil.which("uv") is None and shutil.which("basedpyright") is None:
        raise AssertionError("basedpyright 与 uv 均不可用：类型门禁守卫无法运行（防呆失败，不允许跳过）")
