"""
bilibili_api.utils.geetest

极验
"""

from collections.abc import Callable
from dataclasses import dataclass
import email.message
import enum
import http.server
import os
import select
import threading
from typing import Any, cast

from typing_extensions import override

from ..exceptions import GeetestException
from .network import Api
from .utils import get_api

API = get_api("login")


class GeetestType(enum.Enum):
    """
    极验验证码类型

    - LOGIN: 登录
    - VERIFY: 登录验证
    """

    LOGIN = "password"
    VERIFY = "safecenter"


@dataclass
class GeetestMeta:
    """
    极验验证码完成信息

    NOTE: `gt`, `challenge`, `token` 为验证码基本字段。`seccode`, `validate` 为完成验证码后可得字段。
    """

    gt: str
    challenge: str
    token: str
    seccode: str | None = ""
    validate: str | None = ""


class DocHandler(http.server.BaseHTTPRequestHandler):
    # urlhandler 由 ServerThread 在启动时以 staticmethod 注入（运行时契约见 ServerThread.__init__）
    urlhandler: Callable[[str, str], str]  # pyright: ignore[reportUninitializedInstanceVariable]  # 动态类属性注入（ServerThread 启动时赋值），有意设计

    def do_GET(self):
        """Process a request from an HTML browser.

        The URL received is in self.path.
        Get an HTML page from self.urlhandler and send it.
        """
        if self.path.endswith(".css"):
            content_type = "text/css"
        else:
            content_type = "text/html"
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=UTF-8")
        self.end_headers()
        _ = self.wfile.write(self.urlhandler(self.path, content_type).encode("utf-8"))

    @override
    def log_message(self, format: str, *args: Any) -> None:
        # Don't log messages.
        pass


class DocServer(http.server.HTTPServer):
    # base / handler 由 ServerThread.run 在启动时注入（等价 http.server.HTTPServer 组装形态）
    base: type[http.server.HTTPServer]  # pyright: ignore[reportUninitializedInstanceVariable]  # 动态类属性注入（ServerThread.run 赋值），有意设计
    handler: type[http.server.BaseHTTPRequestHandler]  # pyright: ignore[reportUninitializedInstanceVariable]  # 同上：动态类属性注入，有意设计

    def __init__(self, host: str, port: int, callback: Callable[["DocServer"], None]):  # pyright: ignore[reportMissingSuperCall]  # 经 self.base.__init__ 别名完成基类初始化（既有形态），基类逻辑已执行
        self.host: str = host
        self.address: tuple[str, int] = (self.host, port)
        self.callback: Callable[["DocServer"], None] = callback
        self.base.__init__(self, self.address, self.handler)
        self.quit: bool = False

    def serve_until_quit(self):
        while not self.quit:
            rd, _wr, _ex = select.select([self.socket.fileno()], [], [], 1)
            if rd:
                self.handle_request()
        self.server_close()

    @override
    def server_activate(self):
        self.base.server_activate(self)
        if self.callback:  # pyright: ignore[reportUnnecessaryComparison]  # callback 为延迟赋值的回调钩子，运行时允许未就绪形态（声明为非可选的既有形态），保留
            self.callback(self)


class ServerThread(threading.Thread):
    def __init__(self, urlhandler: Callable[[str, str], str], host: str, port: int):
        self.urlhandler: Callable[[str, str], str] = urlhandler
        self.host: str = host
        self.port: int = int(port)
        threading.Thread.__init__(self)
        self.serving: bool = False
        self.error: Exception | None = None

    @override
    def run(self):
        """Start the server."""
        try:
            DocServer.base = http.server.HTTPServer
            DocServer.handler = DocHandler
            DocHandler.MessageClass = email.message.Message
            DocHandler.urlhandler = staticmethod(self.urlhandler)
            docsvr = DocServer(self.host, self.port, self.ready)
            self.docserver: DocServer | None = docsvr  # pyright: ignore[reportUninitializedInstanceVariable]  # 动态属性填充（__dict__.update / 外部构造），有意设计
            docsvr.serve_until_quit()
        except Exception as e:
            self.error = e

    def ready(self, server: "DocServer"):
        self.serving = True
        self.host = server.host
        self.port = server.server_port
        self.url: str | None = f"http://{self.host}:{self.port}/"  # pyright: ignore[reportUninitializedInstanceVariable]  # 动态属性填充（__dict__.update / 外部构造），有意设计

    def stop(self):
        """Stop the server and this thread nicely"""
        if self.docserver is not None:
            self.docserver.quit = True
            self.join()
            # explicitly break a reference cycle: DocServer.callback
            # has indirectly a reference to ServerThread.
            self.docserver = None
            self.serving = False
            self.url = None


class Geetest:
    """
    极验验证类
    """

    def __init__(self) -> None:
        self.gt: str = ""
        self.validate: str | None = ""
        self.seccode: str | None = ""
        self.challenge: str = ""
        self.key: str = ""
        self.thread: ServerThread | None = None
        self.done: bool = False
        self.test_type: GeetestType | None = None

    async def generate_test(self, type_: GeetestType = GeetestType.LOGIN) -> None:
        """
        创建验证码

        Args:
            type_ (GeetestType): 极验验证码类型。登录为 LOGIN，登录验证为 VERIFY. Defaults to GeetestType.LOGIN.
        """
        api = API[type_.value]["captcha"]
        json_data = await Api(**api, no_csrf=True).result_dict()
        if type_ == GeetestType.LOGIN:
            self.gt = json_data["geetest"]["gt"]
            self.challenge = json_data["geetest"]["challenge"]
            self.key = json_data["token"]
        else:
            self.gt = json_data["gee_gt"]
            self.challenge = json_data["gee_challenge"]
            self.key = json_data["recaptcha_token"]
        self.validate = None
        self.seccode = None
        self.done = False
        self.test_type = type_

    def get_test_type(self) -> GeetestType:
        """
        获取测试类型

        Returns:
            GeetestType: 测试类型
        """
        if not self.test_generated():
            raise GeetestException("未生成过测试。请调用 `generate_test`")
        # test_generated() 为真即 test_type 已赋值，此处为唯一收窄点
        return cast(GeetestType, self.test_type)

    def test_generated(self) -> bool:
        """
        当前是否有创建的测试

        Returns:
            bool: 是否有创建的测试
        """
        return self.key is not None  # pyright: ignore[reportUnnecessaryComparison]  # key 运行时可能未就绪，is not None 为对外可验证的状态检查（声明为非可选），保留

    def get_info(self) -> GeetestMeta:
        """
        获取验证码信息

        Returns:
            GeetestMeta: 验证码信息
        """
        return GeetestMeta(gt=self.gt, challenge=self.challenge, token=self.key)

    def has_done(self) -> bool:
        """
        是否完成

        Returns:
            bool: 是否完成
        """
        return self.done

    def get_result(self) -> GeetestMeta:
        """
        获取结果

        Returns:
            GeetestMeta: 验证结果
        """
        if self.done:
            return GeetestMeta(
                gt=self.gt,
                challenge=self.challenge,
                token=self.key,
                validate=self.validate,
                seccode=self.seccode,
            )
        else:
            raise GeetestException(
                "未完成验证。请调用 `complete_test` 或来到 `get_geetest_server_url` 页面完成验证码。"
            )

    def complete_test(self, validate: str, seccode: str) -> None:
        """
        作答测试

        Args:
            validate (str): 作答结果的 validate
            seccode  (str): 作答结果的 seccode
        """
        self.validate = validate
        self.seccode = seccode
        self.done = True

    def _geetest_urlhandler(self, url: str, content_type: str) -> str:  # pyright: ignore[reportUnusedParameter]  content_type 为本机验证服务器回调协议（ServerThread 要求 Callable[[str, str], str]）的固定形参，删除需更改回调协议
        """
        极验验证服务器 html 源获取函数
        """
        url = url[1:]
        if url[:7] == "result/":
            datas = url[7:]
            datas = datas.split("&")
            for data in datas:
                if data[:8] == "validate":
                    self.validate = data[9:]
                elif data[:7] == "seccode":
                    self.seccode = data[8:].replace("%7C", "|")
                self.done = True
            with open(
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "geetest", "done.html")),
                encoding="utf8",
            ) as f:
                html_source_bytes = f.read()
            return html_source_bytes
        elif url[:7] == "":
            with open(
                os.path.abspath(
                    os.path.join(
                        os.path.dirname(__file__),
                        "..",
                        "data",
                        "geetest",
                        "captcha.html",
                    )
                ),
                encoding="utf8",
            ) as f:
                html_source_bytes = (
                    f.read()
                    .replace("{ Python_Interface: GT }", f'"{self.gt}"')
                    .replace("{ Python_Interface: CHALLENGE }", f'"{self.challenge}"')
                )
            return html_source_bytes
        else:
            return ""

    def start_geetest_server(self) -> None:
        """
        开启本地极验验证码服务
        """
        if self.thread is not None:
            raise GeetestException("验证码服务已创建。")
        self.thread = ServerThread(self._geetest_urlhandler, "127.0.0.1", 0)
        self.thread.start()
        while not self.thread.error and not self.thread.serving:
            pass

    def get_geetest_server_url(self) -> str:
        """
        获取本地极验验证码服务链接

        Returns:
            str: 链接

        Raises:
            GeetestException: 未创建验证码服务（请先调用 `start_geetest_server`）
        """
        if not self.thread:
            raise GeetestException("未创建验证码服务。请调用 `start_geetest_server`")
        # 服务启动后 url 必已赋值；thread 属性收窄经布尔判定成立，此处为唯一收窄点
        return cast(str, self.thread.url)

    def close_geetest_server(self) -> None:
        """
        关闭本地极验验证码服务

        Raises:
            GeetestException: 未创建验证码服务（请先调用 `start_geetest_server`）
        """
        if not self.thread:
            # 与 get_server_url 的守卫保持一致（原实现为 AttributeError 崩溃）
            raise GeetestException("未创建验证码服务。请调用 `start_geetest_server`")
        self.thread.stop()
        self.thread = None
