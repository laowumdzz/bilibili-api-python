"""T077（特性 014 B7）回归：``Video.has_liked_danmakus`` 的 ``ids`` 须序列化为字符串。

``ids`` 的签名与 docstring 均为 ``list[int]``，历史实现直接 ``",".join(ids)``：
传入整数弹幕 ID 时运行时必抛 ``TypeError``，该缺陷此前被不带规则名的行级忽略
注记掩盖。修复后须逐项 ``str`` 化后再拼接。
"""

import asyncio

import pytest

from bilibili_api import Credential
from bilibili_api.video import Video


def _capture_request_params(monkeypatch: pytest.MonkeyPatch) -> dict[str, object]:
    """以桩替换 ``Api.result_dict``，截获最终下发的请求参数（不触网）。"""
    captured: dict[str, object] = {}

    async def fake_result_dict(self, *args, **kwargs):
        captured.update(self.params)
        return {}

    monkeypatch.setattr("bilibili_api.utils._api.Api.result_dict", fake_result_dict, raising=True)
    return captured


def test_has_liked_danmakus_serializes_int_ids(monkeypatch: pytest.MonkeyPatch) -> None:
    """整数 id 列表须拼接为逗号分隔的字符串下发，而非抛出 TypeError。"""
    captured = _capture_request_params(monkeypatch)
    video = Video(bvid="BV1xx411c7mD", credential=Credential(sessdata="s", bili_jct="j", buvid3="b"))
    asyncio.run(video.has_liked_danmakus(ids=[111, 222, 333], cid=123456))
    assert captured["oid"] == 123456
    assert captured["ids"] == "111,222,333"


def test_has_liked_danmakus_accepts_str_ids(monkeypatch: pytest.MonkeyPatch) -> None:
    """str 形态与 int / str 混合形态的拼接结果保持等价。"""
    captured = _capture_request_params(monkeypatch)
    video = Video(bvid="BV1xx411c7mD", credential=Credential(sessdata="s", bili_jct="j", buvid3="b"))
    asyncio.run(video.has_liked_danmakus(ids=["111", 222], cid=123456))
    assert captured["ids"] == "111,222"
