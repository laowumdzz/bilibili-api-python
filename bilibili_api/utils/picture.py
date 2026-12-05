from collections.abc import Callable
from dataclasses import dataclass
import os
from pathlib import Path
import re
import tempfile
from typing import Any, cast

from PIL import Image
from typing_extensions import override
from yarl import URL

from .network import BiliAPIFile, Credential, get_client
from .utils import img_auto_scheme


def _sanitize_image_type(imgtype: str) -> str:
    """
    过滤进入临时文件路径的图片后缀。

    后缀可能来自远程图片 URL 的最后一段（load_url），仅保留字母数字并限长，
    防止路径分隔符等字符借 URL 后缀把临时文件写到临时目录之外。

    Args:
        imgtype (str): 原始后缀

    Returns:
        str: 安全后缀；非法输入回退为 "png"（Pillow 依文件内容识别格式，回退不影响解析）
    """
    safe = re.sub(r"[^A-Za-z0-9]", "", imgtype)[:10]
    return safe if safe else "png"


@dataclass
class Picture:
    """
    (@dataclasses.dataclass)

    图片类，包含图片链接、尺寸以及下载操作。

    Args:
        height    (int)  : 高度

        imageType (str)  : 格式，例如: png

        size      (Any)  : 大小。单位 KB

        url       (str)  : 图片链接

        width     (int)  : 宽度

        content   (bytes): 图片内容

    可以不实例化，用 `load_url`, `from_content` 或 `from_file` 加载图片。
    """

    height: int = -1
    imageType: str = ""
    size: Any = ""
    url: str = ""
    width: int = -1
    content: bytes = b""

    @override
    def __str__(self) -> str:
        return f"Picture(height='{self.height}', width='{self.width}', imageType='{self.imageType}', size={self.size}, url='{self.url}')"

    @override
    def __repr__(self) -> str:
        # no content...
        return f"Picture(height='{self.height}', width='{self.width}', imageType='{self.imageType}', size={self.size}, url='{self.url}')"

    def __set_picture_meta_from_bytes(self, imgtype: str) -> None:
        imgtype = _sanitize_image_type(imgtype)
        tmp_dir = tempfile.gettempdir()
        img_path = os.path.join(tmp_dir, "test." + imgtype)
        # 后缀已 _sanitize_image_type 白名单过滤
        # mimosa-ignore
        with open(img_path, "wb+") as file:
            _ = file.write(self.content)
        img = Image.open(img_path)
        self.size = int(round(os.path.getsize(img_path) / 1024, 0))
        self.height = img.height
        self.width = img.width
        self.imageType = imgtype

    @staticmethod
    async def load_url(url: str) -> "Picture":
        """
        加载网络图片。(async 方法)

        Args:
            url (str): 图片链接

        Returns:
            Picture: 加载后的图片对象
        """
        if URL(url).scheme == "":
            url = "https:" + url
        obj = Picture()
        session = get_client()
        resp = await session.request(
            method="GET",
            url=url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36 Edg/116.0.1938.54",
                "Referer": url,
            },
        )
        obj.content = resp.raw
        obj.url = url
        obj.__set_picture_meta_from_bytes(url.split("/")[-1].split(".")[-1].split("?")[0])
        return obj

    @staticmethod
    def from_file(path: str) -> "Picture":
        """
        加载本地图片。

        Args:
            path (str): 图片地址

        Returns:
            Picture: 加载后的图片对象
        """
        obj = Picture()
        with open(path, "rb") as file:
            obj.content = file.read()
        obj.url = "file://" + path
        obj.__set_picture_meta_from_bytes(os.path.basename(path).split(".")[-1])
        return obj

    @staticmethod
    def from_content(content: bytes, format: str) -> "Picture":
        """
        加载字节数据

        Args:
            content (str): 图片内容

            format  (str): 图片后缀名，如 `webp`, `jpg`, `ico`

        Returns:
            Picture: 加载后的图片对象
        """
        obj = Picture()
        obj.content = content
        obj.url = "bytes://" + content.decode("utf-8", errors="ignore")
        obj.__set_picture_meta_from_bytes(format)
        return obj

    def _to_biliapifile(self) -> BiliAPIFile:
        tmp_dir = tempfile.gettempdir()
        img_path = os.path.join(tmp_dir, "test." + _sanitize_image_type(self.imageType))
        # 后缀已 _sanitize_image_type 白名单过滤
        # mimosa-ignore
        with open(img_path, "wb") as file:
            _ = file.write(self.content)
        img = Image.open(img_path)
        mime_type = img.get_format_mimetype()
        return BiliAPIFile(path=img_path, mime_type=mime_type)

    def to_biliapifile(self) -> BiliAPIFile:
        """转换为 BiliAPIFile（公开别名，委托 _to_biliapifile，零行为差异）。

        Returns:
            BiliAPIFile: 可用于上传的文件描述字典。
        """
        return self._to_biliapifile()

    async def upload(self, credential: Credential) -> "Picture":
        """
        上传图片至 B 站。

        Args:
            credential (Credential): 凭据类。

        Returns:
            Picture: `self`
        """
        from ..dynamic import upload_image

        res = await upload_image(self, credential)
        self.height = res["image_height"]
        self.width = res["image_width"]
        self.url = res["image_url"]
        self.size = res["img_size"]
        self.content = (await self.load_url(self.url)).content
        return self

    async def upload_by_note(self, credential: Credential) -> "Picture":
        """
        通过笔记接口上传图片至 B 站。

        Args:
            credential (Credential): 凭据类。

        Returns:
            Picture: `self`
        """
        from ..note import upload_image

        res = await upload_image(self, credential)
        self = await self.load_url("https:" + res["location"])
        return self

    def convert_format(self, new_format: str) -> "Picture":
        """
        将图片转换为另一种格式。

        Args:
            new_format (str): 新的格式。例：`png`, `ico`, `webp`.

        Returns:
            Picture: `self`
        """
        tmp_dir = tempfile.gettempdir()
        img_path = os.path.join(tmp_dir, "test." + _sanitize_image_type(self.imageType))
        _ = Path(img_path).write_bytes(self.content)
        img = Image.open(img_path)
        new_img_path = os.path.join(tmp_dir, "test." + _sanitize_image_type(new_format))
        img.save(new_img_path)
        with open(new_img_path, "rb") as file:
            self.content = file.read()
        self.__set_picture_meta_from_bytes(new_format)
        return self

    def resize(self, width: int, height: int) -> "Picture":
        """
        调整大小

        Args:
            width  (int): 宽度
            height (int): 高度

        Returns:
            Picture: `self`
        """
        tmp_dir = tempfile.gettempdir()
        img_path = os.path.join(tmp_dir, "test." + _sanitize_image_type(self.imageType))
        _ = Path(img_path).write_bytes(self.content)
        img = Image.open(img_path)
        # cast 依据（约定第 6 节第三方单点收窄）：当前 Pillow 存根的 resize 形参含
        # 依赖 numpy 的联合成员（本环境不可解析），运行时契约即接受 (width, height) 元组
        img_resize: Callable[..., Image.Image] = cast("Callable[..., Image.Image]", img.resize)
        img = img_resize((width, height))
        new_img_path = os.path.join(tmp_dir, "test." + _sanitize_image_type(self.imageType))
        img.save(new_img_path)
        with open(new_img_path, "rb") as file:
            self.content = file.read()
        self.__set_picture_meta_from_bytes(self.imageType)
        return self

    def to_file(self, path: str) -> "Picture":
        """
        下载图片至本地。

        Args:
            path (str): 下载地址。

        Returns:
            Picture: `self`
        """
        tmp_dir = tempfile.gettempdir()
        img_path = os.path.join(tmp_dir, "test." + _sanitize_image_type(self.imageType))
        _ = Path(img_path).write_bytes(self.content)
        img = Image.open(img_path)
        img.save(path, save_all=(True if self.imageType in ["webp", "gif"] else False))
        self.url = "file://" + path
        return self

    def to_json(self) -> list[dict[str, Any]]:
        """
        转换为 bilibili api 中的 json 格式，提供图片链接/长宽/大小

        Returns:
            List[dict]: 图片链接/长宽/大小
        """
        return [
            {
                "img_src": self.url,
                "img_width": self.width,
                "img_height": self.height,
                "img_size": self.size,
            }
        ]


async def load_pictures(images_raw_info: list[dict[str, Any]]) -> list[Picture]:
    """
    根据图片原始信息列表批量加载图片并转为 Picture 类。

    Args:
        images_raw_info (list[dict]): 图片原始信息列表，每项需含 `url` 字段。

    Returns:
        list[Picture]: Picture 类的列表。
    """
    result: list[Picture] = []
    for image in images_raw_info:
        result.append(await Picture().load_url(url=img_auto_scheme(image["url"])))
    return result
