"""
bilibili_api.clients.httpx

HTTPXClient 实现
"""

import asyncio
from collections import OrderedDict
from collections.abc import AsyncIterator
from typing import Any, cast

import httpx  # pylint: disable=E0401
from typing_extensions import override

from ..exceptions import ApiException
from ..utils.network import (
    BiliAPIClient,
    BiliAPIFile,
    BiliAPIResponse,
    BiliWsMsgType,
    request_log,
)


class HTTPXClient(BiliAPIClient):
    """
    httpx 模块请求客户端
    """

    # 按代理缓存的辅助会话容量上限：代理轮换场景下防止连接池/句柄无界增长，
    # 超出时关闭并淘汰最旧（最先插入）条目。
    PROXY_SESSION_CAPACITY: int = 8

    def __init__(
        self,
        proxy: str = "",
        timeout: float = 0.0,
        verify_ssl: bool = True,
        trust_env: bool = True,
        http2: bool = False,
        chunk_size: int = 262144,
        session: httpx.AsyncClient | None = None,
    ) -> None:
        """
        Args:
            proxy (str, optional): 代理地址. Defaults to "".
            timeout (float, optional): 请求超时时间（秒），`<= 0` 表示不限时. Defaults to 0.0.
            verify_ssl (bool, optional): 是否验证 SSL. Defaults to True.
            trust_env (bool, optional): `trust_env`. Defaults to True.
            http2 (bool, optional): 是否使用 HTTP2. Defaults to False.
            chunk_size (int, optional): 下载分块大小（字节）. Defaults to 262144.
            session (object, optional): 会话对象. Defaults to None.

        Note: 仅当用户只提供 `session` 参数且用户中途未调用 `set_xxx` 函数才使用用户提供的 `session`。
        """
        self.__proxy = proxy
        self.__timeout = timeout
        self.__verify_ssl = verify_ssl
        self.__trust_env = trust_env
        self.__http2 = http2
        self.__chunk_size = chunk_size
        if session:
            self.__session = session
        else:
            self.__session = self.__create_session()
        # httpx 不支持单请求级代理参数，为不同代理维护实例级辅助 AsyncClient 缓存，
        # 同一代理的后续请求复用连接池，不触碰主会话与全局配置。
        # 用 OrderedDict 维护插入顺序，配合容量上限做最旧淘汰；
        # 任何配置变更（set_xxx）会清空该缓存，避免辅助会话持旧配置。
        self.__proxy_sessions: OrderedDict[str, httpx.AsyncClient] = OrderedDict()
        self.__downloads: dict[int, httpx.Response] = {}
        self.__download_iter: dict[int, AsyncIterator[bytes]] = {}
        self.__download_cnt: int = 0

    @staticmethod
    def __normalize_timeout(timeout: float) -> float | None:
        """
        归一化超时配置：`<= 0` 统一表示不限时。
        httpx 原生语义中 `0.0` 是“立即超时”，与库约定的“0 = 不限时”相反，
        因此必须转换为 `None`（httpx 的无限时表示）后才能传给 AsyncClient。

        Args:
            timeout (float): 原始超时配置（秒）

        Returns:
            float | None: 归一化后的超时配置，`None` 表示不限时
        """
        return None if timeout <= 0 else timeout

    def __create_session(self, proxy: str | None = None) -> httpx.AsyncClient:
        """
        按当前配置创建新的 AsyncClient（主会话与按代理缓存的辅助会话共用同一归一化逻辑）。

        Args:
            proxy (str | None, optional): 指定代理地址；为 None 时使用客户端当前配置的代理. Defaults to None.

        Returns:
            httpx.AsyncClient: 新会话
        """
        effective_proxy = self.__proxy if proxy is None else proxy
        return httpx.AsyncClient(
            timeout=self.__normalize_timeout(self.__timeout),
            proxy=effective_proxy if effective_proxy != "" else None,
            verify=self.__verify_ssl,
            trust_env=self.__trust_env,
            http2=self.__http2,
            # 连接池参数：总连接数上限 100，保活连接上限 20（与 httpx 默认值一致，显式声明便于调优）
            limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
        )

    def __recreate_session(self) -> None:
        """
        重建会话并异步关闭旧会话，避免连接泄漏。
        """
        old_session = self.__session
        self.__session = self.__create_session()
        try:
            _ = asyncio.get_running_loop().create_task(old_session.aclose())
        except RuntimeError:
            # 当前无运行中的事件循环时无法异步关闭，交由 GC 处理
            pass

    def __drop_proxy_sessions(self) -> None:
        """
        处置全部按代理缓存的辅助会话：异步关闭并清空缓存。

        配置变更（超时 / SSL 验证 / trust_env / http2 / 代理）后辅助会话仍持旧配置，
        必须整体作废；下次请求时按新配置惰性重建。
        """
        if not self.__proxy_sessions:
            return
        old_sessions = list(self.__proxy_sessions.values())
        self.__proxy_sessions.clear()
        try:
            for session in old_sessions:
                _ = asyncio.get_running_loop().create_task(session.aclose())
        except RuntimeError:
            # 当前无运行中的事件循环时无法异步关闭，交由 GC 处理（与 __recreate_session 一致）
            pass

    async def __evict_proxy_sessions_over_capacity(self) -> None:
        """
        超出容量上限时关闭并淘汰最旧（最先插入）的辅助会话，避免代理轮换场景下无界增长。
        """
        while len(self.__proxy_sessions) > self.PROXY_SESSION_CAPACITY:
            _, oldest = self.__proxy_sessions.popitem(last=False)
            await oldest.aclose()

    @override
    def get_wrapped_session(self) -> httpx.AsyncClient:
        """
        获取封装的第三方会话对象

        Returns:
            httpx.AsyncClient: 第三方会话对象
        """
        return self.__session

    @override
    def set_proxy(self, proxy: str = "") -> None:
        """
        设置代理地址

        Args:
            proxy (str, optional): 代理地址. Defaults to "".
        """
        self.__proxy = proxy
        self.__recreate_session()
        # 主会话代理变更后，既有辅助会话的代理/配置组合全部失效，一并作废
        self.__drop_proxy_sessions()

    @override
    def set_timeout(self, timeout: float = 0.0) -> None:
        """
        设置请求超时时间（秒），`<= 0` 表示不限时。

        Args:
            timeout (float, optional): 请求超时时间. Defaults to 0.0.
        """
        self.__timeout = timeout
        # httpx 中 0.0 是“立即超时”，需归一化为 None 才是“不限时”
        self.__session.timeout = self.__normalize_timeout(timeout)
        # 辅助会话的超时在创建时固化，无法随主会话原地更新，作废后按新配置惰性重建
        self.__drop_proxy_sessions()

    @override
    def set_verify_ssl(self, verify_ssl: bool = True) -> None:
        """
        设置是否验证 SSL

        Args:
            verify_ssl (bool, optional): 是否验证 SSL. Defaults to True.
        """
        self.__verify_ssl = verify_ssl
        self.__recreate_session()
        # 辅助会话持旧验证配置（如关闭验证后经代理的请求仍在验证证书），作废重建
        self.__drop_proxy_sessions()

    @override
    def set_trust_env(self, trust_env: bool = True) -> None:
        """
        设置 `trust_env`

        Args:
            trust_env (bool, optional): `trust_env`. Defaults to True.
        """
        self.__trust_env = trust_env
        # httpx 的 trust_env 为只读属性，通过重建会话生效（与 set_verify_ssl 等一致）
        self.__recreate_session()
        self.__drop_proxy_sessions()

    def set_http2(self, http2: bool = False) -> None:
        """
        设置是否使用 http2.

        Args:
            http2 (bool, optional): 是否使用 http2. Defaults to False.
        """
        self.__http2 = http2
        self.__recreate_session()
        self.__drop_proxy_sessions()

    def set_chunk_size(self, chunk_size: int = 262144) -> None:
        """
        设置下载分块大小

        Args:
            chunk_size (int, optional): 下载分块大小（字节）. Defaults to 262144.
        """
        self.__chunk_size = chunk_size

    @override
    async def request(
        self,
        method: str = "",
        url: str = "",
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | str | bytes | None = None,
        files: dict[str, BiliAPIFile] | None = None,
        headers: dict[str, Any] | None = None,
        cookies: dict[str, Any] | None = None,
        allow_redirects: bool = True,
        proxy: str | None = None,
    ) -> BiliAPIResponse:
        """
        进行 HTTP 请求

        Args:
            method (str, optional): 请求方法. Defaults to "".
            url (str, optional): 请求地址. Defaults to "".
            params (dict | None, optional): 请求参数. Defaults to None（等价于 {}）.
            data (Union[dict, str, bytes] | None, optional): 请求数据. Defaults to None（等价于 {}）.
            files (Dict[str, BiliAPIFile] | None, optional): 请求文件. Defaults to None（等价于 {}）.
            headers (dict | None, optional): 请求头. Defaults to None（等价于 {}）.
            cookies (dict | None, optional): 请求 Cookies. Defaults to None（等价于 {}）.
            allow_redirects (bool, optional): 是否允许重定向. Defaults to True.
            proxy (str | None, optional): 本次请求使用的代理地址. Defaults to None.

        Returns:
            BiliAPIResponse: 响应对象

        Note: 无需实现 data 为 str 且 files 不为空的情况。
            httpx 不支持单请求级代理参数（实测 0.28），因此显式传入与客户端配置不同的代理时，
            改用按代理地址缓存的实例级辅助 AsyncClient（复用连接池，不重建主会话、不动全局配置）。
        """
        params = {} if params is None else params
        data = {} if data is None else data
        files = {} if files is None else files
        headers = {} if headers is None else headers
        cookies = {} if cookies is None else cookies
        self._log_request(method, url, params, data, files, headers, cookies, allow_redirects)
        if proxy is not None and proxy != self.__proxy:
            session = self.__proxy_sessions.get(proxy)
            if session is None:
                session = self.__create_session(proxy=proxy)
                self.__proxy_sessions[proxy] = session
                await self.__evict_proxy_sessions_over_capacity()
        else:
            session = self.__session
        if files != {}:
            files, opened_files = self._open_request_files(files)
        else:
            opened_files = []
        try:
            # ABC 契约的 data 为 dict | str | bytes（httpx 运行时均支持，存根仅声明 Mapping），
            # files 已由 _open_request_files 转换为 requests 风格元组字典，两处均为唯一收窄点
            resp: httpx.Response = await session.request(
                method=method,
                url=url,
                params=params,
                data=cast("dict[str, Any] | None", data),
                files=cast(dict[str, Any], files),
                headers=headers,
                cookies=cookies,
                follow_redirects=allow_redirects,
            )
        finally:
            self._close_request_files(opened_files)
        resp_header_items = resp.headers.multi_items()
        resp_headers: dict[str, Any] = {}
        for item in resp_header_items:
            resp_headers[item[0]] = item[1]
        resp_cookies: dict[str, Any] = {}
        for cookie in resp.cookies.jar:
            resp_cookies[cookie.name] = cookie.value
        bili_api_resp = BiliAPIResponse(
            code=resp.status_code,
            headers=resp_headers,
            cookies=resp_cookies,
            raw=resp.content,
            url=str(resp.url),
        )
        self._log_response(bili_api_resp)
        return bili_api_resp

    @override
    async def download_create(
        self,
        url: str = "",
        headers: dict[str, Any] | None = None,
    ) -> int:
        """
        开始下载文件

        Args:
            url     (str, optional) : 请求地址. Defaults to "".
            headers (dict | None, optional): 请求头. Defaults to None（等价于 {}）.

        Returns:
            int: 下载编号，用于后续操作。
        """
        headers = {} if headers is None else headers
        self.__download_cnt += 1
        request_log.dispatch(
            "DWN_CREATE",
            "开始下载",
            {
                "id": self.__download_cnt,
                "url": url,
                "headers": headers,
            },
        )
        req = self.__session.build_request(method="GET", url=url, headers=headers)
        self.__downloads[self.__download_cnt] = await self.__session.send(req, stream=True, follow_redirects=True)
        self.__download_iter[self.__download_cnt] = self.__downloads[self.__download_cnt].aiter_bytes(self.__chunk_size)
        return self.__download_cnt

    @override
    async def download_chunk(self, cnt: int) -> bytes:
        """
        下载部分文件

        Args:
            cnt    (int): 下载编号

        Returns:
            bytes: 字节
        """
        iter = self.__download_iter[cnt]
        data = await anext(iter)
        request_log.dispatch(
            "DWN_PART",
            "收到部分下载数据",
            {"id": cnt, "length": len(data)},
        )
        return data

    @override
    def download_content_length(self, cnt: int) -> int:
        """
        获取下载总字节数

        Args:
            cnt    (int): 下载编号

        Returns:
            int: 下载总字节数
        """
        resp = self.__downloads[cnt]
        return int(resp.headers.get("content-length", "0"))

    @override
    async def download_close(self, cnt: int) -> None:
        """
        结束下载

        Args:
            cnt    (int): 下载编号
        """
        resp = self.__downloads[cnt]
        await resp.aclose()
        del self.__downloads[cnt]
        del self.__download_iter[cnt]
        request_log.dispatch(
            "DWN_CLOSE",
            "结束下载",
            {"id": cnt},
        )

    @override
    async def ws_create(
        self, url: str = "", params: dict[str, Any] | None = None, headers: dict[str, Any] | None = None
    ) -> int:
        """
        httpx 库暂未实现 WebSocket。相关讨论：<https://github.com/encode/httpx/issues/304>
        """
        raise ApiException("httpx 库暂未实现 WebSocket。相关讨论：<https://github.com/encode/httpx/issues/304>")

    @override
    async def ws_send(self, *args: Any, **kwargs: Any) -> None:
        """
        httpx 库暂未实现 WebSocket。相关讨论：<https://github.com/encode/httpx/issues/304>
        """
        raise ApiException("httpx 库暂未实现 WebSocket。相关讨论：<https://github.com/encode/httpx/issues/304>")

    @override
    async def ws_recv(self, cnt: int) -> tuple[bytes, BiliWsMsgType]:
        """
        httpx 库暂未实现 WebSocket。相关讨论：<https://github.com/encode/httpx/issues/304>
        """
        raise ApiException("httpx 库暂未实现 WebSocket。相关讨论：<https://github.com/encode/httpx/issues/304>")

    @override
    async def ws_close(self, *args: Any, **kwargs: Any) -> None:
        """
        httpx 库暂未实现 WebSocket。相关讨论：<https://github.com/encode/httpx/issues/304>
        """
        raise ApiException("httpx 库暂未实现 WebSocket。相关讨论：<https://github.com/encode/httpx/issues/304>")

    @override
    async def close(self) -> None:
        """
        关闭请求客户端，即关闭封装的第三方会话对象（含按代理缓存的辅助会话）
        """
        await self.__session.aclose()
        for proxy_session in self.__proxy_sessions.values():
            await proxy_session.aclose()
        self.__proxy_sessions.clear()
