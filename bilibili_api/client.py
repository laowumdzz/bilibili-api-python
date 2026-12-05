"""
bilibili_api.client

IP 终端相关
"""

from typing import Any

from .utils.network import Api
from .utils.utils import get_api

API = get_api("client")


async def get_zone() -> dict[str, Any]:
    """
    通过 IP 获取地理位置

    Returns:
        dict: 调用 API 返回的结果
    """
    api = API["zone"]
    return await Api(**api).result_dict()


# async def get_client_info() -> dict:
#     """
#     获取 IP 信息

#     Returns:
#         dict: 调用 API 返回的结果
#     """
#     api = API["info"]
#     return await Api(**api).result_dict()


async def get_zone_live() -> dict[str, Any]:
    """
    通过 IP 获取地理位置 (直播接口)

    Returns:
        dict: 调用 API 返回的结果
    """
    api = API["live_zone"]
    return await Api(**api).result_dict()
