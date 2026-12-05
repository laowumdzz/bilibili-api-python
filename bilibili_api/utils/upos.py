"""
bilibili_api.utils.upos
"""

import asyncio
from asyncio.tasks import create_task
from collections.abc import Callable, Coroutine
import json
import os
from typing import Any, cast

from ..exceptions.NetworkException import NetworkException
from ..exceptions.ResponseCodeException import ResponseCodeException
from .network import BiliAPIClient, get_client


def build_chunk_upload_params(
    upload_id: str,
    chunk_number: int,
    total_chunk_count: int,
    chunk_size: int,
    offset: int,
    total_size: int,
) -> dict[str, Any]:
    """
    构建 Upos 分块上传请求的查询参数。

    Args:
        upload_id         (str): 上传 ID。

        chunk_number      (int): 分块编号（从 0 开始）。

        total_chunk_count (int): 总分块数。

        chunk_size        (int): 当前分块实际字节数。

        offset            (int): 分块在文件中的起始位置。

        total_size        (int): 文件总字节数。

    Returns:
        dict: 分块上传请求参数。
    """
    return {
        "partNumber": str(chunk_number + 1),
        "uploadId": str(upload_id),
        "chunk": str(chunk_number),
        "chunks": str(total_chunk_count),
        "size": str(chunk_size),
        "start": str(offset),
        "end": str(offset + chunk_size),
        "total": total_size,
    }


async def upload_chunks_with_retry(
    file_size: int,
    chunk_size: int,
    threads: int,
    make_chunk_task: Callable[[int, int, int], Coroutine[Any, Any, dict[str, Any]]],
) -> int:
    """
    并发上传文件全部分块，失败的分块自动重试。

    Args:
        file_size       (int): 文件总字节数。

        chunk_size      (int): 分块大小（字节）。

        threads         (int): 并发上传线程数。

        make_chunk_task (Callable[[int, int, int], Coroutine[Any, Any, dict]]):
            接收 (offset, chunk_number, total_chunk_count) 并返回分块上传协程的工厂函数，
            协程需返回含 `ok` / `offset` / `chunk_number` 字段的 dict。

    Returns:
        int: 总分块数。
    """
    # 所有分块起始位置
    chunk_offset_list = list(range(0, file_size, chunk_size))
    # 分块总数
    total_chunk_count = len(chunk_offset_list)
    # 并发上传分块
    chunk_number = 0
    # 上传队列
    chunks_pending: list[Coroutine[Any, Any, dict[str, Any]]] = []

    for offset in chunk_offset_list:
        chunks_pending.insert(0, make_chunk_task(offset, chunk_number, total_chunk_count))
        chunk_number += 1

    while chunks_pending:
        tasks: list[asyncio.Task[dict[str, Any]]] = []

        while len(tasks) < threads and len(chunks_pending) > 0:
            tasks.append(create_task(chunks_pending.pop()))

        result = await asyncio.gather(*tasks)

        for r in result:
            if not r["ok"]:
                chunks_pending.insert(0, make_chunk_task(r["offset"], r["chunk_number"], total_chunk_count))

    return total_chunk_count


class UposFile:
    """
    Upos 文件对象
    """

    path: str
    size: int

    def __init__(self, path: str) -> None:
        self.path = path
        self.size = self._get_size()

    def _get_size(self) -> int:
        """
        获取文件大小

        Returns:
            int: 文件大小
        """

        return os.path.getsize(self.path)


class UposFileUploader:
    """
    Upos 文件上传
    """

    _upload_id: str
    _upload_url: str
    _session: BiliAPIClient

    def __init__(self, file: UposFile, preupload: dict[str, Any]) -> None:
        self.file: UposFile = file
        self.preupload: dict[str, Any] = preupload
        self._upload_id = preupload["upload_id"]
        self._upload_url = f"https:{preupload['endpoint']}/{preupload['upos_uri'].removeprefix('upos://')}"
        self._session = get_client()

    async def upload(self) -> dict[str, Any]:
        """
        上传文件

        Returns:
            dict: filename, cid
        """
        total_chunk_count = await upload_chunks_with_retry(
            file_size=self.file.size,
            chunk_size=self.preupload["chunk_size"],
            threads=self.preupload["threads"],
            make_chunk_task=self._upload_chunk,
        )

        data = await self._complete_file(total_chunk_count)

        return data

    async def _upload_chunk(
        self,
        offset: int,
        chunk_number: int,
        total_chunk_count: int,
    ) -> dict[str, Any]:
        """
        上传视频分块

        Args:
            offset (int): 分块起始位置

            chunk_number (int): 分块编号

            total_chunk_count (int): 总分块数


        Returns:
            dict: 上传结果和分块信息。
        """
        # 回调数据累加器：后续会追加 str 型 info 字段，故标注为开放形状
        chunk_event_callback_data: dict[str, Any] = {
            "offset": offset,
            "chunk_number": chunk_number,
            "total_chunk_count": total_chunk_count,
        }

        stream = open(self.file.path, "rb")
        _ = stream.seek(offset)
        chunk = stream.read(self.preupload["chunk_size"])
        stream.close()

        err_return = {
            "ok": False,
            "chunk_number": chunk_number,
            "offset": offset,
        }

        real_chunk_size = len(chunk)

        params = build_chunk_upload_params(
            upload_id=self._upload_id,
            chunk_number=chunk_number,
            total_chunk_count=total_chunk_count,
            chunk_size=real_chunk_size,
            offset=offset,
            total_size=self.file.size,
        )

        ok_return = {
            "ok": True,
            "chunk_number": chunk_number,
            "offset": offset,
        }

        try:
            resp = await self._session.request(
                method="PUT",
                url=self._upload_url,
                data=chunk,  # type: ignore
                params=params,
                headers={"x-upos-auth": self.preupload["auth"]},
            )
            if resp.code >= 400:
                chunk_event_callback_data["info"] = f"Status {resp.code}"
                return err_return

            data = resp.utf8_text()

            if data != "MULTIPART_PUT_SUCCESS" and data != "":
                chunk_event_callback_data["info"] = "分块上传失败"
                return err_return

        except NetworkException as e:
            chunk_event_callback_data["info"] = str(e)
            return err_return

        return ok_return

    async def _complete_file(self, chunks: int) -> dict[str, Any]:
        """
        提交文件

        Args:
            chunks (int): 分块数量

        Returns:
            dict: filename: 该分 P 的标识符，用于最后提交视频。cid: 分 P 的 cid
        """

        data = {"parts": [{"partNumber": x, "eTag": "etag"} for x in range(1, chunks + 1)]}

        params = {
            "output": "json",
            "name": os.path.basename(os.path.split(self.file.path)[1]),
            "profile": "ugcfx/bup",
            "uploadId": self._upload_id,
            "biz_id": self.preupload["biz_id"],
        }

        resp = await self._session.request(
            method="POST",
            url=self._upload_url,
            data=json.dumps(data),  # type: ignore
            headers={
                "x-upos-auth": self.preupload["auth"],
                "content-type": "application/json; charset=UTF-8",
            },
            params=params,
        )
        if resp.code >= 400:
            err = NetworkException(resp.code, "状态码错误，提交分 P 失败")
            raise err

        # upos 提交接口响应恒为 JSON 对象，client 层 json() 诚实地返回 object，此处为唯一收窄点
        data = cast(dict[str, Any], resp.json())

        if data["OK"] != 1:
            err = ResponseCodeException(-1, f"提交分 P 失败，原因: {data['message']}")
            raise err

        return data
