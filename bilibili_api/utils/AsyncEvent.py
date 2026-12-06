"""
bilibili_api.utils.AsyncEvent

发布-订阅模式异步事件类支持。
"""

import asyncio
from collections.abc import Callable, Coroutine
import logging
from typing import Any, cast


class AsyncEvent:
    """
    发布-订阅模式异步事件类支持。

    特殊事件：__ALL__ 所有事件均触发
    """

    def __init__(self):
        self.__handlers: dict[str, list[Callable[..., Any] | Coroutine[Any, Any, Any]]] = {}
        self.__ignore_events: list[str] = []
        self.__tasks: set[asyncio.Task[Any]] = set()
        # 任务事件名映射：替代直接向 Task 挂动态属性
        self.__task_event_names: dict[asyncio.Task[Any], str] = {}

    def add_event_listener(self, name: str, handler: Callable[..., Any] | Coroutine[Any, Any, Any]) -> None:
        """
        注册事件监听器。

        Args:
            name    (str)              :            事件名。
            handler (Union[Callable, Coroutine]):   回调函数。
        """
        name = name.upper()
        if name not in self.__handlers:
            self.__handlers[name] = []
        self.__handlers[name].append(handler)

    def on(self, event_name: str) -> Callable[..., Any]:
        """
        装饰器注册事件监听器。

        Args:
            event_name (str): 事件名。
        """

        def decorator(func: Callable[..., Any] | Coroutine[Any, Any, Any]):
            self.add_event_listener(event_name, func)
            return func

        return decorator

    def remove_all_event_listener(self) -> None:
        """
        移除所有事件监听函数
        """
        self.__handlers = {}

    def remove_event_listener(self, name: str, handler: Callable[..., Any] | Coroutine[Any, Any, Any]) -> bool:
        """
        移除事件监听函数。

        Args:
            name                  (str):            事件名。
            handler (Union[Callable, Coroutine]):   要移除的函数。

        Returns:
            bool: 是否移除成功。
        """
        name = name.upper()
        if name in self.__handlers:
            if handler in self.__handlers[name]:
                self.__handlers[name].remove(handler)
                return True
        return False

    def ignore_event(self, name: str) -> None:
        """
        忽略指定事件

        Args:
            name (str): 事件名。
        """
        name = name.upper()
        self.__ignore_events.append(name)

    def remove_ignore_events(self) -> None:
        """
        移除所有忽略事件
        """
        self.__ignore_events = []

    def __on_task_done(self, task: asyncio.Task[Any]) -> None:
        """
        asyncio.Task完成后的回调函数
        1、立刻从self.__tasks中移除任务
        2、如果任务抛出异常，分发特殊异常事件，避免Task exception was never retrieved
        """
        self.__tasks.discard(task)
        _ = self.__task_event_names.pop(task, None)

        if task.cancelled():
            return

        logger: logging.Logger | None = getattr(self, "logger", None)
        event_name = self.__task_event_names.get(task)

        try:
            e = task.exception()
            if e:
                if event_name != "__TASK_EXCEPTION__":
                    # dispatch一个__TASK_EXCEPTION__事件使用户可以订阅
                    self.dispatch("__TASK_EXCEPTION__", e)
                if logger and hasattr(logger, "error"):
                    logger.error(f"dispatched task raised an exception: {e}")
        except Exception as ee:
            if logger and hasattr(logger, "error"):
                logger.error(f"an error occurred while handling task exception: {ee}", exc_info=ee)

    def dispatch(self, name: str, *args: Any, **kwargs: Any) -> None:
        """
        异步发布事件。

        Args:
            name (str):       事件名。
            *args, **kwargs (Any):  要传递给函数的参数。
        """
        # 快速路径：无任何监听器时直接返回，避免热路径上的参数构建与分发开销
        if not self.__handlers:
            return
        name = name.upper()
        if name in self.__ignore_events:
            return
        if len(args) == 0 and len(kwargs.keys()) == 0:
            # 元组而非列表：args 为 *args 形参（tuple），解包调用语义与列表版逐位一致
            args = ({},)

        if name in self.__handlers:
            for callableorcoroutine in self.__handlers[name]:
                # cast 依据：监听器契约即「可调用或协程对象」，协程对象运行时同样
                # 可调用（返回其自身），此处收窄为 Callable 以统一调用形态。
                obj = cast("Callable[..., Any]", callableorcoroutine)(*args, **kwargs)
                if isinstance(obj, Coroutine):
                    task = asyncio.create_task(obj)
                    self.__task_event_names[task] = name  # 通过检查event_name避免异常被循环dispatch
                    task.add_done_callback(self.__on_task_done)
                    self.__tasks.add(task)  # 保持对task的引用状态

        # __ALL__事件应排除__TASK_EXCEPTION__以保证不破坏旧代码行为
        if name != "__ALL__" and name != "__TASK_EXCEPTION__":
            kwargs.update({"name": name, "data": args})
            self.dispatch("__ALL__", kwargs)
