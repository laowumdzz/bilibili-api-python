from collections.abc import Callable, Coroutine
from enum import Enum
from inspect import isclass, iscoroutinefunction, isfunction, ismethod
import re
from typing import Any, TypeGuard

import bilibili_api

SENTENCES = re.compile(r"\w+(?:\([^\)]*\))?\.?")  # 将一条长指令分解成若干语句
FUNC = re.compile(r"[^\.\(]+")  # 从语句中获取要调用的函数或方法名
ARGS = re.compile(r"[^,\(\)]*[,\)]")  # 从语句中获取参数值或指名参数值


def _is_dict_like(value: Any) -> TypeGuard[dict[str, Any]]:
    """
    判别解析位置是否为 dict（TypeGuard 把 `Any` 收窄为 `dict[str, Any]`）。

    直接 `isinstance(value, dict)` 会让检查器把 `Any` 收窄成
    `dict[Unknown, Unknown]`，向分支内扩散未知类型；`TypeGuard` 的运行时
    行为与 `isinstance` 完全一致。

    Args:
        value (Any): 解析位置当前值。

    Returns:
        TypeGuard[dict[str, Any]]: 值为字典时为真，并在真分支收窄类型。
    """
    return isinstance(value, dict)


def _is_list_like(value: Any) -> TypeGuard[list[Any]]:
    """
    判别解析位置是否为 list（收窄口径同 `_is_dict_like`）。

    Args:
        value (Any): 解析位置当前值。

    Returns:
        TypeGuard[list[Any]]: 值为列表时为真，并在真分支收窄类型。
    """
    return isinstance(value, list)


class ParseError(Exception):
    """
    解析错误
    """

    def __init__(self, operations: list[dict[str, str | list[Any] | dict[str, Any]]]):
        super().__init__(operations[-1]["sentence"])
        self.operations: list[dict[str, str | list[Any] | dict[str, Any]]] = operations


def _get_attr(obj: Any, name: str, default: Any = None) -> Any:
    """
    getattr 的类型化透传包装。

    getattr 对动态属性名会让检查器返回 Unknown 并沿赋值链扩散；经本包装
    归一为声明的 `Any`，运行时即原样透传调用。

    Args:
        obj (Any): 被取属性的对象。
        name (str): 属性名。
        default (Any, optional): 属性不存在时的返回值. Defaults to None.

    Returns:
        Any: 属性值（不存在时为 `default`）。
    """
    return getattr(obj, name, default)


async def parse(path: str, params: dict[str, str] | None = None) -> Any:
    """
    解析字符串

    Args:
        path (str): 需要解析的字符串

        params (Dict[str, str], Optional): 自定义参数

    Returns:
        Any: 解析结果
    """
    # 常规解析
    if params is None:
        params = {}
    v = params.get(path, None)
    if v is not None:
        return v
    elif path.startswith("'") and path.endswith("'"):
        return path[1:-1]
    elif path.startswith('"') and path.endswith('"'):
        return path[1:-1]
    elif path == "None":
        return None
    elif path == "True":
        return True
    elif path == "False":
        return False
    elif path.removeprefix("-").isdigit():
        return int(path)
    elif path.removeprefix("-").replace(".", "", 1).isdigit() and path.count(".") < 2:
        return float(path)

    # 当前解析到的位置
    position: Any = bilibili_api  # 起始点
    # 操作集
    operations: list[dict[str, str | list[Any] | dict[str, Any]]] = []
    # 遍历指令
    for sentence in SENTENCES.findall(path):
        # 分解执行的函数名、参数、指名参数
        func: str = FUNC.findall(sentence)[0]
        flags: list[str] = ARGS.findall(sentence)
        args: list[Any] = []
        kwargs: dict[str, Any] = {}

        for flag in flags:
            # 去除句尾的逗号或小括号
            flag = flag[:-1]
            if flag == "":
                continue

            # 通过判断是否有等号存入参数列表或指名参数字典
            arg = flag.split("=")
            if len(arg) == 1:
                args.append(await parse(arg[0], params))
            else:
                kwargs[arg[0]] = await parse(arg[1], params)

        operations.append({"sentence": sentence, "func": func, "args": args, "kwargs": kwargs})

        # 开始转移。dict / list 经 TypeGuard 收窄为带类型参数的容器，
        # 避免 isinstance 把 `Any` 收窄成 dict[Unknown, Unknown] 向分支内扩散未知类型
        if _is_dict_like(position):
            position = position.get(func, None)
        elif _is_list_like(position):
            position = position[int(func)]
        else:
            position = _get_attr(position, func, None)

        # 函数调用或创建对象。协程分支先把收窄结果装回带完整返回类型的局部变量，
        # 避免 iscoroutinefunction 对 `Any` 的收窄把协程结果退化成 Unknown
        if iscoroutinefunction(position):
            coroutine_fn: Callable[..., Coroutine[Any, Any, Any]] = position
            position = await coroutine_fn(*args, **kwargs)
        elif isfunction(position) or ismethod(position):
            position = position(*args, **kwargs)
        elif isclass(position) and not issubclass(position, Enum):
            position = position(*args, **kwargs)

        # 当前位置为空则抛出操作集
        if position is None:
            raise ParseError(operations)
    return position
