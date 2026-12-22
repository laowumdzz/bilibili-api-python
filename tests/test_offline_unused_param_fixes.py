"""T056（特性 014 B6）回归：被静默忽略的参数须真实生效。

两处缺陷修复的防回归：

1. ``User.get_user_fav_tag(pn, ps)``：端点 ``x/space/tag/sub/list`` 官方支持
   ``pn`` / ``ps``，历史上被注释掉导致分页参数静默失效；修复后须原样下发。
2. ``parse_episode(url, credential)``：EP / SS 两条解析路径历史上构造
   ``Episode(epid=…)`` 时丢弃调用方的 ``credential``；修复后须透传。
"""

import asyncio

from yarl import URL

from bilibili_api import Credential
from bilibili_api.bangumi import Episode
from bilibili_api.user import User
from bilibili_api.utils import parse_link


def test_get_user_fav_tag_sends_pn_ps(monkeypatch) -> None:
    """pn / ps 必须进入请求参数（端点官方支持分页）。"""
    captured: dict = {}

    async def fake_result_dict(self, *args, **kwargs):
        captured.update(self.params)
        return {}

    monkeypatch.setattr("bilibili_api.utils._api.Api.result_dict", fake_result_dict, raising=True)
    user = User(uid=12345)
    asyncio.run(user.get_user_fav_tag(pn=2, ps=5))
    assert captured["vmid"] == 12345
    assert captured["pn"] == 2
    assert captured["ps"] == 5


def test_parse_episode_passes_credential() -> None:
    """EP 链接解析出的 Episode 必须携带调用方的 credential（同一对象）。"""
    cred = Credential(sessdata="s", bili_jct="j", buvid3="b")
    result = asyncio.run(parse_link.parse_episode(URL("https://www.bilibili.com/bangumi/play/ep12345"), cred))
    assert isinstance(result, Episode)
    assert result.credential is cred
