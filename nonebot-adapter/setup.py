"""NoneBot 适配器独立发行包的构建入口。

版本与基础包依赖均从仓库根 `bilibili_api/__init__.py` 的
`BILIBILI_API_VERSION` 静态读取（AST 解析，不导入模块），保证单一版本源。
"""

import ast
from pathlib import Path

from setuptools import setup

BASE_INIT = Path(__file__).resolve().parent.parent / "bilibili_api" / "__init__.py"


def read_base_version() -> str:
    """读取基础包版本号。

    Returns:
        str: `BILIBILI_API_VERSION` 的字面值。

    Raises:
        RuntimeError: 基础包 `__init__.py` 中找不到版本常量。
    """
    source = BASE_INIT.read_text(encoding="utf-8")
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(
            getattr(target, "id", "") == "BILIBILI_API_VERSION" for target in node.targets
        ):
            return str(ast.literal_eval(node.value))
    raise RuntimeError(f"未在 {BASE_INIT} 中找到 BILIBILI_API_VERSION")


VERSION = read_base_version()

setup(
    version=VERSION,
    install_requires=[
        f"bilibili-api-python=={VERSION}",
        "nonebot2>=2.5.0",
        "betterproto>=1.2.5,<2",
        # 适配器直接导入 typing_extensions.override（特性 014 research.md R6）
        "typing-extensions>=4.6.0",
    ],
)
