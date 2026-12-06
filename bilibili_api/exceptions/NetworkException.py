"""
bilibili_api.exceptions.NetworkException

网络错误。
"""

from typing_extensions import override

from .ApiException import ApiException


class NetworkException(ApiException):
    """
    网络错误。
    """

    def __init__(self, status: int, msg: str):
        """

        Args:
            status (int):   状态码。

            msg (str):      状态消息。
        """
        super().__init__(msg)
        self.status: int = status
        self.msg: str = f"网络错误，状态码：{status} - {msg}。"

    @override
    def __str__(self):
        return self.msg
