"""
bilibili_api.login_v2

登录
"""

import base64
from collections.abc import Callable
import enum
import json
import os
import tempfile
import time
from typing import Any, cast

from Cryptodome.Cipher import PKCS1_v1_5
from Cryptodome.PublicKey import RSA
import qrcode

# qrcode_terminal 无 py.typed 且 PyPI 无存根包（research.md R5）；使用点就地最小包装
import qrcode_terminal  # pyright: ignore[reportMissingTypeStubs]
from typing_extensions import override
import yarl

from .exceptions import ArgsException, GeetestException, LoginError
from .utils._types import BiliAPIResponse
from .utils.geetest import Geetest, GeetestType
from .utils.network import Api, Credential, get_buvid, get_client
from .utils.picture import Picture
from .utils.utils import get_api, raise_for_statement, to_form_urlencoded

API = get_api("login")


def encrypt(_hash: str, key: str, password: str) -> str:
    encryptor = PKCS1_v1_5.new(RSA.importKey(bytes(key, "utf-8")))
    return str(base64.b64encode(encryptor.encrypt(bytes(_hash + password, "utf-8"))), "utf-8")


def _json_object(resp: BiliAPIResponse) -> dict[str, Any]:
    """
    将响应体解析为 JSON 对象（dict）。

    本模块各登录端点响应恒为 JSON 对象（code / data / message 结构），而
    BiliAPIResponse.json() 面向任意端点诚实地返回 object，本函数是模块内
    统一的形状收窄点（spec 005 FR-004 的中心收窄，替代散落 cast）。

    Args:
        resp (BiliAPIResponse): 响应。

    Returns:
        dict: 解析后的 JSON 对象。
    """
    return cast(dict[str, Any], resp.json())


async def login_with_password(username: str, password: str, geetest: Geetest) -> "Credential | LoginCheck":
    """
    密码登录。

    Args:
        username (str): 用户手机号、邮箱

        password (str): 密码

        geetest  (Geetest): 极验验证码实例，须完成。验证码类型应为 `GeetestType.LOGIN`

    Returns:
        Union[Credential, LoginCheck]: 如果需要验证，会返回 `LoginCheck` 类，否则返回 `Credential` 类。
    """
    if geetest.get_test_type() != GeetestType.LOGIN:
        raise GeetestException("验证码类型错误。请使用 GeetestType.LOGIN")
    if not geetest.has_done():
        raise GeetestException("未完成验证。")
    api_token = API["password"]["get_token"]
    token_data = await Api(**api_token).result_dict()
    hash_ = token_data["hash"]
    key = token_data["key"]
    final_password = encrypt(hash_, key, password)
    login_api = API["password"]["login"]
    data = {
        "username": username,
        "password": final_password,
        "keep": True,
        "token": geetest.key,
        "challenge": geetest.challenge,
        "validate": geetest.validate,
        "seccode": geetest.seccode,
    }
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
        "Referer": "https://passport.bilibili.com/login",
    }
    client = get_client()
    resp = await client.request(
        method="POST",
        url=login_api["url"],
        data=data,
        headers=headers,
        cookies={"buvid3": (await get_buvid())[0]},
    )
    login_data = _json_object(resp)
    if login_data["code"] == 0:
        if login_data["data"]["status"] == 1:
            return LoginCheck(login_data["data"]["url"])
        elif login_data["data"]["status"] == 2:
            return LoginCheck(login_data["data"]["url"])
        return Credential(
            sessdata=str(resp.cookies["SESSDATA"]),
            bili_jct=str(resp.cookies["bili_jct"]),
            dedeuserid=str(resp.cookies["DedeUserID"]),
            ac_time_value=login_data["data"]["refresh_token"],
        )
    else:
        raise LoginError(login_data["message"])


captcha_id = None


def get_countries_list() -> list[dict[str, Any]]:
    """
    获取国际地区代码列表

    Returns:
        List[dict]: 地区列表
    """
    with open(
        os.path.join(os.path.dirname(__file__), "data/countries_codes.json"),
        encoding="utf8",
    ) as f:
        codes_list = json.loads(f.read())
    countries: list[dict[str, Any]] = []
    for country in codes_list:
        name = country["cname"]
        id_ = country["country_id"]
        code = country["id"]
        countries.append({"name": name, "id": code, "code": int(id_)})
    return countries


def search_countries(keyword: str) -> list[dict[str, Any]]:
    """
    搜索一个地区及其国际地区代码

    Args:
        keyword (str): 关键词

    Returns:
        List[dict]: 地区列表
    """
    list_ = get_countries_list()
    countries: list[dict[str, Any]] = []
    code_keyword = keyword.lstrip("+")
    for country in list_:
        if keyword in country["name"] or (code_keyword and str(country["code"]).startswith(code_keyword)):
            countries.append(country)
    return countries


def have_country(keyword: str) -> bool:
    """
    是否有地区

    Args:
        keyword (str): 关键词

    Returns:
        bool: 是否存在
    """
    list_ = get_countries_list()
    for country in list_:
        if country["name"] == keyword:
            return True
    return False


def have_code(code: str | int) -> bool:
    """
    是否存在地区代码

    Args:
        code(Union[str, int]): 代码

    Returns:
        bool: 是否存在
    """
    list_ = get_countries_list()
    if isinstance(code, str):
        code = code.lstrip("+")
        try:
            int_code = int(code)
        except ValueError as e:
            raise ValueError("地区代码参数错误") from e
    elif isinstance(code, int):  # pyright: ignore[reportUnnecessaryIsInstance]  # str / int 联合收窄后看似恒真；末尾 return False 保留对注解外输入的拒绝路径
        int_code = code
    else:
        return False  # pyright: ignore[reportUnreachable]  # str / int 联合穷尽后按注解不可达；保留对注解外输入的拒绝返回
    for country in list_:
        if country["code"] == int_code:
            return True
    return False


def get_code_by_country(country: str) -> int:
    """
    获取地区对应代码

    Args:
        country(str): 地区名

    Returns:
        int: 对应的代码，没有返回 -1
    """
    list_ = get_countries_list()
    for country_ in list_:
        if country_["name"] == country:
            return country_["code"]
    return -1


def get_id_by_code(code: int) -> int:
    """
    获取地区码对应的地区 id

    Args:
        code(int): 地区吗

    Returns:
        int: 对应的代码，没有返回 -1
    """
    list_ = get_countries_list()
    for country_ in list_:
        if country_["code"] == code:
            return country_["id"]
    return -1


class PhoneNumber:
    """
    手机号类
    """

    def __init__(self, number: str, country: str | int = "+86"):
        """
        Args:
            number(str): 手机号

            country(str): 地区/地区码，如 +86
        """
        number = number.replace("-", "")
        if not have_country(country):  # pyright: ignore[reportArgumentType]  # 接口载荷多形态直传的既有运行形态
            if not have_code(country):
                raise ValueError("地区代码或地区名错误")
            else:
                code = country if isinstance(country, int) else int(country.lstrip("+"))
        else:
            code = get_code_by_country(country)  # pyright: ignore[reportArgumentType]  # 接口载荷多形态直传的既有运行形态
        self.number: str = number
        self.code: int = code
        self.id_: int = get_id_by_code(self.code)

    @override
    def __str__(self):
        return f"+{self.code} {self.number} (bilibili 地区 id {self.id_})"


async def send_sms(phonenumber: PhoneNumber, geetest: Geetest) -> str:
    """
    发送验证码

    Args:
        phonenumber (PhoneNumber): 手机号类
        geetest     (Geetest)    : 极验验证码实例，须完成。验证码类型应为 `GeetestType.LOGIN`

    Returns:
        str: captcha_id，需传入 `login_with_sms`
    """
    if geetest.get_test_type() != GeetestType.LOGIN:
        raise GeetestException("验证码类型错误。请使用 GeetestType.LOGIN")
    if not geetest.has_done():
        raise GeetestException("未完成验证。")
    api = API["sms"]["send"]
    data = to_form_urlencoded(
        {
            "source": "main-fe-header",
            "tel": phonenumber.number,
            "cid": phonenumber.code,
            "validate": geetest.validate,
            "token": geetest.key,
            "seccode": geetest.seccode,
            "challenge": geetest.challenge,
        }
    )
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
        "Referer": "https://www.bilibili.com",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    client = get_client()
    res = await client.request(
        method="POST",
        url=api["url"],
        data=data,
        headers=headers,
        cookies={"buvid3": (await get_buvid())[0]},
    )
    return_data = _json_object(res)
    if return_data["code"] == 0:
        return return_data["data"]["captcha_key"]
    else:
        raise LoginError(return_data["message"])


async def login_with_sms(phonenumber: PhoneNumber, code: str, captcha_id: str) -> "Credential | LoginCheck":
    """
    验证码登录

    Args:
        phonenumber (str): 手机号类
        code        (str): 验证码
        captcha_id  (str): captcha_id，为 `send_sms` 调用返回结果

    Returns:
        Union[Credential, LoginCheck]: 如果需要验证，会返回 `LoginCheck` 类，否则返回 `Credential` 类。
    """
    api = API["sms"]["login"]
    data = {
        "tel": phonenumber.number,
        "cid": phonenumber.code,
        "code": code,
        "source": "main_web",
        "captcha_key": captcha_id,
        "keep": "true",
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
        "Referer": "https://www.bilibili.com",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    client = get_client()
    res = await client.request(
        method="POST",
        url=api["url"],
        data=data,
        headers=headers,
        cookies={"buvid3": (await get_buvid())[0]},
    )
    return_data = _json_object(res)
    if return_data["code"] == 0 and return_data["data"]["status"] != 5:
        url = return_data["data"]["url"]
        cookies_list = url.split("?")[1].split("&")
        sessdata = ""
        bili_jct = ""
        dede = ""
        for cookie in cookies_list:
            if cookie[:8] == "SESSDATA":
                sessdata = cookie[9:]
            if cookie[:8] == "bili_jct":
                bili_jct = cookie[9:]
            if cookie[:11].upper() == "DEDEUSERID=":
                dede = cookie[11:]
        c = Credential(
            sessdata=sessdata,
            bili_jct=bili_jct,
            dedeuserid=dede,
            ac_time_value=return_data["data"]["refresh_token"],
        )
        return c
    elif return_data["code"] == 0 and return_data["data"]["status"] == 5:
        return LoginCheck(return_data["data"]["url"])
    else:
        raise LoginError(return_data["message"])


class QrCodeLoginChannel(enum.Enum):
    """
    二维码登录渠道

    - WEB: 网页端
    - TV: TV
    """

    WEB = "web"
    TV = "tv"


class QrCodeLoginEvents(enum.Enum):
    """
    二维码登录状态枚举

    + SCAN: 未扫描二维码
    + CONF: 未确认登录
    + TIMEOUT: 二维码过期
    + DONE: 成功
    """

    SCAN = "scan"
    CONF = "confirm"
    TIMEOUT = "timeout"
    DONE = "done"


class QrCodeLogin:
    """
    二维码登录类

    支持网页端/TV端
    """

    def __init__(self, platform: QrCodeLoginChannel = QrCodeLoginChannel.WEB) -> None:
        """
        Args:
            platform (QrCodeLoginChannel, optional): 平台. (web/tv) Defaults to QrCodeLoginChannel.WEB.
        """
        self.__platform: QrCodeLoginChannel = platform
        self.__qr_link: str = ""
        self.__qr_terminal: str = ""
        self.__qr_picture: Picture | None = None
        self.__qr_key: str = ""
        self.__credential: Credential | None = None

    def has_qrcode(self) -> bool:
        """
        是否已有已生成的二维码

        Returns:
            bool: 是否已有二维码
        """
        return self.__qr_link != ""

    def has_done(self) -> bool:
        """
        是否已经成功登录

        Returns:
            bool: 是否已经成功登录
        """
        return bool(self.__credential)

    def get_credential(self) -> Credential:
        """
        获取登录成功后得到的凭据

        Returns:
            Credential: 凭据
        """
        raise_for_statement(self.has_done())
        # has_done() 为真即已成功登录，__credential 必已赋值；该事实无法经
        # raise_for_statement 向类型层传导，此处为唯一收窄点
        return cast(Credential, self.__credential)

    def get_qrcode_picture(self) -> Picture | None:
        """
        获取二维码的 Picture 类

        Returns:
            Picture | None: 二维码，尚未调用 generate_qrcode() 生成时为 None。
        """
        return self.__qr_picture

    def get_qrcode_terminal(self) -> str:
        """
        获取二维码的终端字符串

        Returns:
            str: 二维码的终端字符串
        """
        return self.__qr_terminal

    async def generate_qrcode(self) -> None:
        """
        生成二维码
        """
        if self.__platform == QrCodeLoginChannel.TV:
            api = API["qrcode"]["tv"]["get_qrcode_and_auth_code"]
            data = {"local_id": 0, "ts": int(time.time())}
            resp = await Api(credential=Credential(), no_csrf=True, **api).update_data(**data).result_dict()
            self.__qr_link = resp["url"]
            self.__qr_key = resp["auth_code"]
        else:
            api = API["qrcode"]["web"]["get_qrcode_and_token"]
            data = await Api(credential=Credential(), **api).result_dict()
            self.__qr_link = data["url"]
            self.__qr_key = data["qrcode_key"]
        qr = qrcode.QRCode()
        qr.add_data(self.__qr_link)
        img = qr.make_image()
        img_dir = os.path.join(tempfile.gettempdir(), "qrcode.png")
        # pypng 的 Image.save 运行时同样接受文件名字符串（内部自动转二进制流），
        # qrcode 存根仅声明流形态，属工具误报，局部忽略（spec 005 FR-004）
        img.save(img_dir)  # pyright: ignore[reportArgumentType]
        self.__qr_picture = Picture.from_file(img_dir)
        # cast 依据（约定第 6 节第三方单点收窄）：qrcode_terminal 无类型信息，
        # qr_terminal_str(s) 的运行时契约即 str → str
        qr_terminal_str = cast("Callable[[str], str]", qrcode_terminal.qr_terminal_str)
        qr_terminal: str = qr_terminal_str(self.__qr_link)
        self.__qr_terminal = qr_terminal

    async def check_state(self) -> QrCodeLoginEvents:
        """
        检查二维码登录状态

        WEB 通道登录成功时，凭据从本响应 Set-Cookie 下发的 Cookie 中构造。

        Returns:
            QrCodeLoginEvents: 二维码登录状态

        Raises:
            ArgsException: WEB 通道登录成功响应缺少构造凭据所必需的字段（仅 SESSDATA / bili_jct / DedeUserID 任一缺失或为空串时抛出）；ac_time_value（refresh_token）为可选字段，缺失或为空时凭据该字段为空串、不报错。
        """
        if self.__platform == QrCodeLoginChannel.WEB:
            api = API["qrcode"]["web"]["get_events"]
            params = {
                "qrcode_key": self.__qr_key,
                "source": "main-fe-header",
                "web_location": 333.1007,
                "x-bili-locale-json": {"c_locale": {"language": "zh", "script": "Hans"}, "always_translate": True},
                "x-bili-redirect": 1,
                "x-bili-device-req-json": {
                    "platform": "web",
                    "device": "pc",
                    "spmid": "333.1007",
                    "mobi_app": "web_cn",
                },
            }
            events_raw, cookies = (
                await Api(credential=Credential(), **api).update_params(**params).request_with_cookies()
            )
            # poll 的 data 字段恒为 JSON 对象（含 code / refresh_token 等），此处统一收窄为 dict
            events = cast(dict[str, Any], events_raw)
            code = events["code"]
            if code == 86101:
                return QrCodeLoginEvents.SCAN
            elif code == 86090:
                return QrCodeLoginEvents.CONF
            elif code == 86038:
                return QrCodeLoginEvents.TIMEOUT
            else:
                # 登录 Cookie 由本响应 Set-Cookie 下发；响应体 url 已是不含 Cookie 的跳转链接，不可解析。
                kwargs: dict[str, str] = {"ac_time_value": str(events.get("refresh_token") or "")}
                for name, value in cookies.items():
                    field = name.lower()
                    if field in ("sessdata", "bili_jct", "dedeuserid", "buvid3", "buvid4"):
                        kwargs[field] = value
                missing = [field for field in ("sessdata", "bili_jct", "dedeuserid") if not kwargs.get(field)]
                if missing:
                    raise ArgsException(f"二维码登录响应缺少必要字段: {', '.join(missing)}")
                self.__credential = Credential(**kwargs)
                return QrCodeLoginEvents.DONE
        else:
            api = API["qrcode"]["tv"]["get_events"]
            data = {"auth_code": self.__qr_key, "ts": int(time.time()), "local_id": 0}
            events_raw = await Api(credential=Credential(), no_csrf=True, **api).update_data(**data).request(raw=True)
            # TV 轮询响应体恒为 JSON 对象（含 code 与 data.cookie_info），此处统一收窄为 dict
            events = cast(dict[str, Any], events_raw)
            code = events["code"]
            if code == 86039:
                return QrCodeLoginEvents.SCAN
            elif code == 86038:
                return QrCodeLoginEvents.TIMEOUT
            else:
                kwargs = {"ac_time_value": events["data"]["refresh_token"]}
                for cookie in events["data"]["cookie_info"]["cookies"]:
                    kwargs[cookie["name"].lower().replace("__", "_")] = cookie["value"]
                self.__credential = Credential(**kwargs)
                return QrCodeLoginEvents.DONE


class LoginCheck:
    """
    验证类，如果密码登录需要验证会返回此类
    """

    def __init__(self, check_url: str):
        """
        Args:
            check_url (str): 验证链接
        """
        self.__url = check_url
        self.__yarl = yarl.URL(self.__url)
        self.__token = self.__yarl.query["tmp_token"]
        self.__id = self.__yarl.query.get("request_id")
        self.__captcha_key: str | None = None

    async def fetch_info(self) -> dict[str, Any]:
        """
        获取验证信息

        Returns:
            dict: 调用 API 返回的结果
        """
        api = API["safecenter"]["check_info"]
        params = {"tmp_code": self.__token}
        return await Api(**api).update_params(**params).result_dict()

    async def send_sms(self, geetest: Geetest) -> None:
        """
        发送验证码

        Args:
            geetest  (Geetest): 极验验证码实例，须完成。验证码类型应为 `GeetestType.VERIFY`
        """
        if geetest.get_test_type() != GeetestType.VERIFY:
            raise GeetestException("验证码类型错误。请使用 GeetestType.LOGIN")
        if not geetest.has_done():
            raise GeetestException("未完成验证。")
        api = API["safecenter"]["send"]
        data = {
            "sms_type": "loginTelCheck" if self.__id else "secLogin",
            "tmp_code": self.__token,
            "recaptcha_token": geetest.key,
            "gee_challenge": geetest.challenge,
            "gee_gt": geetest.gt,
            "gee_validate": geetest.validate,
            "gee_seccode": geetest.seccode,
        }
        res = await Api(**api, no_csrf=True).update_data(**data).result_dict()
        self.__captcha_key = res["captcha_key"]

    async def complete_check(self, code: str) -> Credential:
        """
        完成验证

        Args:
            code (str): 验证码

        Returns:
            Credential: 凭据类
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
            "Referer": self.__url,
        }
        if self.__captcha_key is None:
            raise LoginError("尚未发送验证码。")
        if self.__id:
            api = API["safecenter"]["get_exchange"]
            data = {
                "type": "loginTelCheck",
                "code": code,
                "tmp_code": self.__token,
                "request_id": self.__id,
                "captcha_key": self.__captcha_key,
            }
        else:
            api = API["safecenter"]["get_exchange_no_request_id"]
            data = {
                "verify_type": "sms",
                "tmp_code": self.__token,
                "captcha_key": self.__captcha_key,
                "code": code,
            }
        exchange_code = (await Api(**api, no_csrf=True, headers=headers).update_data(**data).result_dict())["code"]
        exchange_url = API["safecenter"]["get_cookies"]["url"]
        exchange_data = {"code": exchange_code}
        if self.__id is None:
            exchange_data["go_url"] = (
                "https://passport.bilibili.com/pc/passport/risk/secTip?gourl=https%3A%2F%2Fwww.bilibili.com%2F&bind_tel=1"
            )
        resp = await get_client().request(
            method="POST",
            url=exchange_url,
            data=exchange_data,
            headers=headers,
        )
        credential = Credential(
            sessdata=resp.cookies["SESSDATA"],
            bili_jct=resp.cookies["bili_jct"],
            buvid3=None,
            dedeuserid=resp.cookies["DedeUserID"],
            ac_time_value=_json_object(resp)["data"]["refresh_token"],
        )
        return credential
