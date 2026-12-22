"""T014（特性 014）回归：默认时间戳须在实例化 / 调用时求值，而非模块导入时。

历史上 `Danmaku(send_time=time.time())` 与 `new_sessions(begin_ts=int(time.time()…))`
的默认值只在模块导入时求值一次，之后所有调用都拿到同一个时间戳。
修复后默认值改为 None 哨兵并在每次实例化 / 调用时求值。
"""

import inspect
import time

from bilibili_api.session import new_sessions
from bilibili_api.utils.danmaku import Danmaku


def test_danmaku_default_send_time_is_per_instance() -> None:
    """两次实例化各自取到当次时间，而非模块导入时刻。"""
    before = time.time()
    first = Danmaku("第一条")
    second = Danmaku("第二条")
    after = time.time()
    assert before <= first.send_time <= after
    assert before <= second.send_time <= after
    # 显式传入时按传入值原样保留
    assert Danmaku("显式", send_time=123.0).send_time == 123.0


def test_new_sessions_default_begin_ts_is_sentinel() -> None:
    """new_sessions 的 begin_ts 缺省为 None 哨兵（调用时求值），签名不再携带导入时刻。"""
    param = inspect.signature(new_sessions).parameters["begin_ts"]
    assert param.default is None
