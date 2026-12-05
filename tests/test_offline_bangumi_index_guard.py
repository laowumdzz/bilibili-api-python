"""T058（特性 014 B6）回归：番剧索引 SCORE + ASC 组合校验须真实生效。

历史实现将枚举参数与 ``.value`` 字面值比较（``Enum == str`` 恒为假），
``order == SCORE 且 sort == ASC`` 的非法组合校验从未触发。修复后按枚举
相等比较，非法组合在发起网络请求前即抛 ``ValueError``。
"""

import asyncio

import pytest

from bilibili_api.bangumi import IndexFilter, get_index_info


def test_index_info_rejects_score_asc_combo() -> None:
    """SCORE + ASC 为文档禁止的排序组合，必须抛 ValueError（不发请求）。"""
    with pytest.raises(ValueError, match=r"SORT\.ASC"):
        asyncio.run(
            get_index_info(
                order=IndexFilter.Order.SCORE,
                sort=IndexFilter.Sort.ASC,
            )
        )
