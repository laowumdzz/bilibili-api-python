"""无类型信息第三方库的最小类型包装（特性 014 contracts/annotation-conventions.md 第 6 节）。

brotli 无 ``py.typed`` 且无存根包（research.md R5）：使用点经本模块的带返回类型
最小包装承接，避免未知类型向调用方扩散。包装为纯透传调用，运行时零变化。
"""

from collections.abc import Callable
from typing import Any, cast

import brotli  # pyright: ignore[reportMissingTypeStubs]  # brotli 无 py.typed 且 PyPI 无存根包（research.md R5）

# cast 依据（约定第 6 节的第三方单点收窄）：brotli 为无类型信息的 C 扩展模块，
# decompress / compress 的运行时签名即下方 Callable 形态；直接成员访问会让
# 未知类型向检查器扩散，经 getattr 在模块级收窄一次。
_brotli_decompress: Callable[[bytes], bytes] = cast("Callable[[bytes], bytes]", brotli.decompress)
_brotli_compress: Callable[[Any], bytes] = cast("Callable[[Any], bytes]", brotli.compress)


def brotli_decompress(data: bytes) -> bytes:
    """解压 brotli 数据（透传包装，仅补返回类型）。

    Args:
        data (bytes): brotli 压缩字节串。

    Returns:
        bytes: 解压后的字节串。
    """
    return _brotli_decompress(data)


def brotli_compress(data: Any) -> bytes:
    """压缩 brotli 数据（透传包装，仅补返回类型）。

    Args:
        data (Any): 待压缩数据（brotli 接受 bytes / str）。

    Returns:
        bytes: 压缩后的字节串。
    """
    return _brotli_compress(data)
