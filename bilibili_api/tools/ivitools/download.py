"""
ivitools.download

下载互动视频
"""

from typing import Any

from bilibili_api import interactive_video, sync, video


def download_interactive_video(bvid: str, out: str):
    ivideo = interactive_video.InteractiveVideo(bvid)
    downloader = interactive_video.InteractiveVideoDownloader(
        ivideo,
        out,
        stream_detecting_params={"codecs": [video.VideoCodecs.AVC]},
    )

    @downloader.on("START")
    async def on_start(data: Any):  # pyright: ignore[reportUnusedParameter]  下载事件回调签名由下载器事件分发协议决定，占位参数必须保留
        pass

    @downloader.on("GET")
    async def on_get(data: Any):  # pyright: ignore[reportUnusedParameter]  下载事件回调签名由下载器事件分发协议决定，占位参数必须保留
        pass

    @downloader.on("PREPARE_DOWNLOAD")
    async def on_prepare_download(data: Any):  # pyright: ignore[reportUnusedParameter]  下载事件回调签名由下载器事件分发协议决定，占位参数必须保留
        pass

    @downloader.on("DOWNLOAD_PART")
    async def on_download_part(data: Any):  # pyright: ignore[reportUnusedParameter]  下载事件回调签名由下载器事件分发协议决定，占位参数必须保留
        pass

    @downloader.on("DOWNLOAD_SUCCESS")
    async def on_download_success(adta: Any):  # pyright: ignore[reportUnusedParameter]  同上：下载事件分发协议占位参数
        pass

    @downloader.on("PACKAGING")
    async def on_packaing(data: Any):  # pyright: ignore[reportUnusedParameter]  下载事件回调签名由下载器事件分发协议决定，占位参数必须保留
        pass

    @downloader.on("SUCCESS")
    async def on_success(data: Any):  # pyright: ignore[reportUnusedParameter]  下载事件回调签名由下载器事件分发协议决定，占位参数必须保留
        pass

    try:
        sync(downloader.start())
    except KeyboardInterrupt:
        sync(downloader.abort())
    except Exception as e:
        raise e
