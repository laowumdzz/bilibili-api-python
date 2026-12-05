"""
bilibili_api.utils.parse_link

链接资源解析。
"""

# 注解延迟求值：函数签名中的子模块类名（Video/Episode 等）不在导入期求值，
# 配合 _ensure_submodules 的惰性导入破解包级循环依赖
from __future__ import annotations

from enum import Enum
from typing import Any, Literal, TYPE_CHECKING, cast

from yarl import URL

from ..exceptions import NetworkException, ResponseCodeException
from .initial_state import get_initial_state
from .network import Api, Credential
from .short import get_real_url
from .utils import get_api

if TYPE_CHECKING:
    from ..article import Article, ArticleList
    from ..audio import Audio, AudioList
    from ..bangumi import Bangumi, Episode
    from ..black_room import BlackRoom
    from ..cheese import CheeseList, CheeseVideo
    from ..dynamic import Dynamic
    from ..favorite_list import FavoriteList, FavoriteListType
    from ..game import Game
    from ..garb import DLC
    from ..interactive_video import InteractiveVideo
    from ..live import LiveRoom
    from ..manga import Manga
    from ..note import Note, NoteType
    from ..opus import Opus
    from ..topic import Topic
    from ..channel_series import ChannelSeries, ChannelSeriesType
    from ..user import User
    from ..user import get_self_info as get_self_info
    from ..video import Video

# 功能子模块惰性导入：本模块被包 __init__ 急切导入，若在顶层导入这些子模块会令
# bilibili_api 的惰性导出失效并形成循环引用，故延迟到首次调用解析函数时加载。
# 可变标志用小写模块私有变量承载（全大写名会被视为常量，禁止二次赋值）。
_submodules_imported = False


def _ensure_submodules() -> None:
    """
    惰性导入解析所需的功能子模块并把类名填充到模块命名空间。

    仅首次调用时执行实际导入，后续调用为标志位检查，开销可忽略。
    """
    global _submodules_imported
    if _submodules_imported:
        return
    from ..article import Article as _Article
    from ..article import ArticleList as _ArticleList
    from ..audio import Audio as _Audio
    from ..audio import AudioList as _AudioList
    from ..bangumi import Bangumi as _Bangumi
    from ..bangumi import Episode as _Episode
    from ..black_room import BlackRoom as _BlackRoom
    from ..cheese import CheeseList as _CheeseList
    from ..cheese import CheeseVideo as _CheeseVideo
    from ..dynamic import Dynamic as _Dynamic
    from ..favorite_list import FavoriteList as _FavoriteList
    from ..favorite_list import FavoriteListType as _FavoriteListType
    from ..game import Game as _Game
    from ..garb import DLC as _DLC
    from ..interactive_video import InteractiveVideo as _InteractiveVideo
    from ..live import LiveRoom as _LiveRoom
    from ..manga import Manga as _Manga
    from ..note import Note as _Note
    from ..note import NoteType as _NoteType
    from ..opus import Opus as _Opus
    from ..topic import Topic as _Topic
    from ..user import ChannelSeries as _ChannelSeries  # pyright: ignore[reportPrivateLocalImportUsage]  # 惰性导入架构：parse_link 被包 __init__ 急切导入，运行时经 ..user 转导入为既有加载时序设计（TYPE_CHECKING 块已真修为定义模块）
    from ..user import ChannelSeriesType as _ChannelSeriesType  # pyright: ignore[reportPrivateLocalImportUsage]  # 同上：惰性导入架构约束
    from ..user import User as _User
    from ..user import get_self_info as _get_self_info
    from ..video import Video as _Video

    globals().update(
        {
            "Article": _Article,
            "ArticleList": _ArticleList,
            "Audio": _Audio,
            "AudioList": _AudioList,
            "Bangumi": _Bangumi,
            "Episode": _Episode,
            "BlackRoom": _BlackRoom,
            "CheeseList": _CheeseList,
            "CheeseVideo": _CheeseVideo,
            "Dynamic": _Dynamic,
            "FavoriteList": _FavoriteList,
            "FavoriteListType": _FavoriteListType,
            "Game": _Game,
            "DLC": _DLC,
            "InteractiveVideo": _InteractiveVideo,
            "LiveRoom": _LiveRoom,
            "Manga": _Manga,
            "Note": _Note,
            "NoteType": _NoteType,
            "Opus": _Opus,
            "Topic": _Topic,
            "ChannelSeries": _ChannelSeries,
            "ChannelSeriesType": _ChannelSeriesType,
            "User": _User,
            "get_self_info": _get_self_info,
            "Video": _Video,
        }
    )
    _submodules_imported = True


class ResourceType(Enum):
    """
    链接类型类。

    + VIDEO: 视频
    + BANGUMI: 番剧
    + EPISODE: 番剧剧集
    + FAVORITE_LIST: 视频收藏夹
    + CHEESE: 课程
    + CHEESE_VIDEO: 课程视频
    + AUDIO: 音频
    + AUDIO_LIST: 歌单
    + ARTICLE: 专栏
    + USER: 用户
    + LIVE: 直播间
    + CHANNEL_SERIES: 合集与列表
    + BLACK_ROOM: 小黑屋
    + GAME: 游戏
    + TOPIC: 话题
    + MANGA: 漫画
    + NOTE: 笔记
    + OPUS: 图文
    + DLC: 收藏集
    + FAILED: 错误
    """

    VIDEO = "video"
    INTERACTIVE_VIDEO = "interactive_video"
    BANGUMI = "bangumi"
    EPISODE = "episode"
    FAVORITE_LIST = "favorite_list"
    CHEESE_VIDEO = "cheese_video"
    AUDIO = "audio"
    AUDIO_LIST = "audio_list"
    ARTICLE = "article"
    USER = "user"
    LIVE = "live"
    CHANNEL_SERIES = "channel_series"
    ARTICLE_LIST = "article_list"
    DYNAMIC = "dynamic"
    BLACK_ROOM = "black_room"
    GAME = "game"
    TOPIC = "topic"
    MANGA = "manga"
    NOTE = "note"
    OPUS = "opus"
    DLC = "dlc"
    FAILED = "failed"


async def parse_link(
    url: str, credential: Credential | None = None
) -> (
    tuple[Video, Literal[ResourceType.VIDEO]]
    | tuple[InteractiveVideo, Literal[ResourceType.INTERACTIVE_VIDEO]]
    | tuple[Bangumi, Literal[ResourceType.BANGUMI]]
    | tuple[Episode, Literal[ResourceType.EPISODE]]
    | tuple[FavoriteList, Literal[ResourceType.FAVORITE_LIST]]
    | tuple[CheeseVideo, Literal[ResourceType.CHEESE_VIDEO]]
    | tuple[Audio, Literal[ResourceType.AUDIO]]
    | tuple[AudioList, Literal[ResourceType.AUDIO_LIST]]
    | tuple[Article, Literal[ResourceType.ARTICLE]]
    | tuple[User, Literal[ResourceType.USER]]
    | tuple[LiveRoom, Literal[ResourceType.LIVE]]
    | tuple[ChannelSeries, Literal[ResourceType.CHANNEL_SERIES]]
    | tuple[ArticleList, Literal[ResourceType.ARTICLE_LIST]]
    | tuple[Dynamic, Literal[ResourceType.DYNAMIC]]
    | tuple[BlackRoom, Literal[ResourceType.BLACK_ROOM]]
    | tuple[Game, Literal[ResourceType.GAME]]
    | tuple[Topic, Literal[ResourceType.TOPIC]]
    | tuple[Manga, Literal[ResourceType.MANGA]]
    | tuple[Note, Literal[ResourceType.NOTE]]
    | tuple[Literal[-1], Literal[ResourceType.FAILED]]
):
    """
    调用 yarl 解析 bilibili url 的函数。

    Args:
        url(str)              : 链接

        credential(Credential): 凭据类

    Returns:
        Tuple[obj, ResourceType]: (对象，类型) 或 -1,-1 表示出错
    """
    _ensure_submodules()
    credential = credential if credential else Credential()
    url = url.replace("\\", "/")  # 说多了都是泪
    try:
        obj = None

        # 排除 bvxxxxxxxxxx 等缩写
        sobj = await check_short_name(url, credential)
        if sobj != -1:
            sobj[0].credential = credential
            return sobj

        # 删去首尾部空格
        url = url.strip()
        # 添加 https: 协议头
        if url.removeprefix("https:") == url:
            url = "https:" + url

        # 转换为 yarl（此后 url 变为 yarl.URL，str 阶段仅存在于其前）
        parsed_url = URL(url)

        # 排除小黑屋
        black_room = parse_black_room(parsed_url, credential)
        if not black_room == -1:
            obj = (black_room, ResourceType.BLACK_ROOM)
            return obj  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态

        # 过滤 https://space.bilibili.com/
        if (parsed_url.host == "space.bilibili.com" and parsed_url.path == "/") or parsed_url.path == "":
            try:
                info = await get_self_info(credential)
            except (NetworkException, ResponseCodeException):
                return (-1, ResourceType.FAILED)
            else:
                return (User(info["mid"], credential=credential), ResourceType.USER)

        channel = parse_season_series(
            parsed_url,
            credential,
        )  # 不需要 real_url，提前处理
        if channel != -1:
            return (channel, ResourceType.CHANNEL_SERIES)  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态

        parsed_url = await get_real_url(str(parsed_url))
        parsed_url = URL(parsed_url)

        fl_space = await parse_space_favorite_list(parsed_url, credential)
        if fl_space != -1:
            return fl_space  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态
        game = parse_game(parsed_url, credential)
        if game != -1:
            game.credential = credential  # pyright: ignore[reportAttributeAccessIssue]  # 动态属性的既有运行形态
            return (game, ResourceType.GAME)  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态
        topic = parse_topic(parsed_url, credential)
        if topic != -1:
            topic.credential = credential  # pyright: ignore[reportAttributeAccessIssue]  # 动态属性的既有运行形态
            return (topic, ResourceType.TOPIC)  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态
        festival_video = await parse_festival(parsed_url, credential)
        if festival_video != -1:
            festival_video.credential = credential  # pyright: ignore[reportAttributeAccessIssue]  # 动态属性的既有运行形态
            return (festival_video, ResourceType.VIDEO)  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态
        note = parse_note(parsed_url, credential)
        if note != -1:
            return (note, ResourceType.NOTE)  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态

        obj = None
        video = await parse_video(parsed_url, credential)
        if not video == -1:
            obj = video  # auto_convert_video 会判断类型
        bangumi = parse_bangumi(parsed_url, credential)
        if not bangumi == -1:
            obj = (bangumi, ResourceType.BANGUMI)
        episode = await parse_episode(parsed_url, credential)
        if not episode == -1:
            obj = (episode, ResourceType.EPISODE)
        favorite_list = parse_favorite_list(parsed_url, credential)
        if not favorite_list == -1:
            obj = (favorite_list, ResourceType.FAVORITE_LIST)
        cheese_video = await parse_cheese_video(parsed_url, credential)
        if not cheese_video == -1:
            obj = (cheese_video, ResourceType.CHEESE_VIDEO)
        audio = parse_audio(parsed_url, credential)
        if not audio == -1:
            obj = (audio, ResourceType.AUDIO)
        audio_list = parse_audio_list(parsed_url, credential)
        if not audio_list == -1:
            obj = (audio_list, ResourceType.AUDIO_LIST)
        article = parse_article(parsed_url, credential)
        if not article == -1:
            obj = (article, ResourceType.ARTICLE)
        article_list = parse_article_list(parsed_url, credential)
        if not article_list == -1:
            obj = (article_list, ResourceType.ARTICLE_LIST)
        user = parse_user(parsed_url, credential)
        if not user == -1:
            obj = (user, ResourceType.USER)
        live = parse_live(parsed_url, credential)
        if not live == -1:
            obj = (live, ResourceType.LIVE)
        dynamic = parse_dynamic(parsed_url, credential)
        if not dynamic == -1:
            obj = (dynamic, ResourceType.DYNAMIC)
        manga = parse_manga(parsed_url, credential)
        if not manga == -1:
            obj = (manga, ResourceType.MANGA)
        opus_dynamic = parse_opus_dynamic(parsed_url, credential)
        if not opus_dynamic == -1:
            obj = (opus_dynamic, ResourceType.OPUS)
        garb = parse_garb(parsed_url, credential)
        if not garb == -1:
            obj = (garb, ResourceType.DLC)

        if obj is None or obj[0] is None:  # pyright: ignore[reportUnnecessaryComparison]  # 解析产物元组元素的可空防御（各解析器返回形态不一），保留
            return (-1, ResourceType.FAILED)
        else:
            obj[0].credential = credential  # pyright: ignore[reportAttributeAccessIssue]  # 动态属性的既有运行形态
            return obj  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态
    except (NetworkException, ResponseCodeException) as e:
        raise e
        # return (-1, ResourceType.FAILED)


async def auto_convert_video(
    video: Video, credential: Credential | None = None
) -> tuple[Video | Episode | InteractiveVideo, ResourceType]:
    # check interactive video
    _ensure_submodules()
    video_info = await video.get_info()
    if video_info["rights"]["is_stein_gate"] == 1:
        return (
            InteractiveVideo(video.get_bvid(), credential=credential),
            ResourceType.INTERACTIVE_VIDEO,
        )

    # check episode
    if "redirect_url" in video_info:
        reparse_link = await parse_link(await get_real_url(video_info["redirect_url"]), credential=credential)  # pyright: ignore[reportAny]  # 同上：Any 载荷直传的既有运行形态
        return reparse_link  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态

    # return video
    return (video, ResourceType.VIDEO)


async def check_short_name(
    name: str, credential: Credential
) -> (
    tuple[Video, Literal[ResourceType.VIDEO]]
    | tuple[Episode, Literal[ResourceType.EPISODE]]
    | tuple[CheeseVideo, Literal[ResourceType.CHEESE_VIDEO]]
    | tuple[FavoriteList, Literal[ResourceType.FAVORITE_LIST]]
    | tuple[User, Literal[ResourceType.USER]]
    | tuple[Article, Literal[ResourceType.ARTICLE]]
    | tuple[Audio, Literal[ResourceType.AUDIO]]
    | tuple[AudioList, Literal[ResourceType.AUDIO_LIST]]
    | tuple[ArticleList, Literal[ResourceType.ARTICLE_LIST]]
    | Literal[-1]
):
    """
    解析:
      - mlxxxxxxxxxx
      - uidxxxxxxxxx
      - cvxxxxxxxxxx
      - auxxxxxxxxxx
      - amxxxxxxxxxx
      - rlxxxxxxxxxx
    """
    _ensure_submodules()
    if name[:2].upper() == "AV":
        v = Video(aid=int(name[2:]), credential=credential)
        return await auto_convert_video(v, credential=credential)  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态
    elif name[:2].upper() == "BV":
        v = Video(bvid=name, credential=credential)
        return await auto_convert_video(v, credential=credential)  # pyright: ignore[reportReturnType]  # 解析链联合返回的既有形态
    elif name[:2].upper() == "ML":
        return (
            FavoriteList(FavoriteListType.VIDEO, int(name[2:]), credential=credential),
            ResourceType.FAVORITE_LIST,
        )
    elif name[:3].upper() == "UID":
        return (User(int(name[3:]), credential=credential), ResourceType.USER)
    elif name[:2].upper() == "CV":
        return (Article(int(name[2:]), credential=credential), ResourceType.ARTICLE)
    elif name[:2].upper() == "AU":
        return (Audio(int(name[2:]), credential=credential), ResourceType.AUDIO)
    elif name[:2].upper() == "AM":
        return (
            AudioList(int(name[2:]), credential=credential),
            ResourceType.AUDIO_LIST,
        )
    elif name[:2].upper() == "RL":
        return (
            ArticleList(int(name[2:]), credential=credential),
            ResourceType.ARTICLE_LIST,
        )
    else:
        return -1


async def parse_video(
    url: URL, credential: Credential
) -> tuple[Video | Episode | InteractiveVideo, ResourceType] | Literal[-1]:
    """
    解析视频,如果不是返回 -1，否则返回对应类
    """
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 3 and url.parts[1] == "video":
        raw_video_id = url.parts[2]
        if raw_video_id[:2].upper() == "AV":
            aid = int(raw_video_id[2:])
            v = Video(aid=aid, credential=credential)
        elif raw_video_id[:2].upper() == "BV":
            v = Video(bvid=raw_video_id, credential=credential)
        else:
            return -1
        return await auto_convert_video(v, credential=credential)
    else:
        return -1


def parse_bangumi(url: URL, credential: Credential) -> Bangumi | int:
    """
    解析番剧,如果不是返回 -1，否则返回对应类
    """
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 4:
        if url.parts[:3] == ("/", "bangumi", "media"):
            media_id = int(url.parts[3][2:])
            return Bangumi(media_id=media_id, credential=credential)
    return -1


async def parse_episode(url: URL, credential: Credential) -> Episode | int:
    """
    解析番剧剧集,如果不是返回 -1，否则返回对应类
    """
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 3:
        if url.parts[1] == "bangumi" and url.parts[2] == "play":
            video_short_id = url.parts[3]

            if video_short_id[:2].upper() == "EP":
                epid = int(video_short_id[2:])
                return Episode(epid=epid, credential=credential)
            elif video_short_id[:2].upper() == "SS":
                bangumi = Bangumi(ssid=int(video_short_id[2:]))
                epid = (await bangumi.get_episodes())[0].get_epid()
                return Episode(epid=epid, credential=credential)
    return -1


def parse_favorite_list(url: URL, credential: Credential) -> FavoriteList | int:
    """
    解析收藏夹,如果不是返回 -1，否则返回对应类
    """
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 4:
        if url.parts[:3] == ("/", "medialist", "detail"):
            media_id = int(url.parts[3][2:])
            return FavoriteList(media_id=media_id, credential=credential)
    return -1


async def parse_cheese_video(url: URL, credential: Credential) -> CheeseVideo | int:
    """
    解析课程视频,如果不是返回 -1，否则返回对应类
    """
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 4:
        if url.parts[1] == "cheese" and url.parts[2] == "play":
            if url.parts[3][:2].upper() == "EP":
                epid = int(url.parts[3][2:])
                return CheeseVideo(epid=epid, credential=credential)
            elif url.parts[3][:2].upper() == "SS":
                clid = int(url.parts[3][2:])
                cl = CheeseList(season_id=clid, credential=credential)
                return CheeseVideo(
                    # get_list_raw 未标注返回类型，推断为响应联合类型；此处按 API 契约收窄为 dict
                    epid=cast("dict[str, Any]", await cl.get_list_raw())["items"][0]["id"],
                    credential=credential,
                )
    return -1


def parse_audio(url: URL, credential: Credential) -> Audio | int:
    """
    解析音频,如果不是返回 -1，否则返回对应类
    """
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 3 and url.parts[1] == "audio":
        if url.parts[2][:2].upper() == "AU":
            auid = int(url.parts[2][2:])
            return Audio(auid=auid, credential=credential)
    return -1


def parse_audio_list(url: URL, credential: Credential) -> AudioList | int:
    """
    解析歌单,如果不是返回 -1，否则返回对应类
    """
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 3 and url.parts[1] == "audio":
        if url.parts[2][:2].upper() == "AM":
            amid = int(url.parts[2][2:])
            return AudioList(amid=amid, credential=credential)
    return -1


def parse_article(url: URL, credential: Credential) -> Article | int:
    """
    解析专栏，如果不是返回 -1，否则返回对应类
    """
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 3:
        if url.parts[1] == "read" and url.parts[2][:2].upper() == "CV":
            cvid = int(url.parts[2][2:])
            return Article(cvid=cvid, credential=credential)
    return -1


def parse_user(url: URL, credential: Credential) -> User | int:
    _ensure_submodules()
    if url.host == "space.bilibili.com":
        if len(url.parts) >= 2:
            uid = url.parts[1]
            return User(uid=int(uid), credential=credential)
    return -1


def parse_live(url: URL, credential: Credential) -> LiveRoom | int:
    _ensure_submodules()
    if url.host == "live.bilibili.com":
        if len(url.parts) >= 2:
            room_display_id = int(url.parts[1])
            return LiveRoom(room_display_id=room_display_id, credential=credential)
    return -1


def parse_season_series(url: URL, credential: Credential) -> ChannelSeries | int:
    _ensure_submodules()
    if url.host == "space.bilibili.com":
        if len(url.parts) >= 2:  # path 存在 uid
            try:
                uid = int(url.parts[1])
            except Exception:
                pass  # uid 无效
            else:
                if len(url.parts) >= 4:  # path 存在 collectiondetail 或者 seriesdetail
                    if url.parts[3] == "collectiondetail":
                        # https://space.bilibili.com/51537052/channel/collectiondetail?sid=22780&ctype=0
                        if url.query.get("sid") is not None:
                            sid = int(url.query["sid"])
                            return ChannelSeries(
                                uid,
                                ChannelSeriesType.SEASON,
                                id_=sid,
                                credential=credential,
                            )
                    elif url.parts[3] == "seriesdetail":
                        # https://space.bilibili.com/558830935/channel/seriesdetail?sid=2972810&ctype=0
                        if url.query.get("sid") is not None:
                            sid = int(url.query["sid"])
                            return ChannelSeries(
                                uid,
                                ChannelSeriesType.SERIES,
                                id_=sid,
                                credential=credential,
                            )
    elif url.host == "www.bilibili.com" and len(url.parts) >= 2:
        if url.parts[1] == "list":
            # https://www.bilibili.com/list/660303135?sid=2908236 旧版合集，不需要 real_url
            if len(url.parts) >= 3:
                uid = int(url.parts[2])
                if "sid" in url.query:
                    sid = int(url.query["sid"])
                    return ChannelSeries(uid, ChannelSeriesType.SERIES, id_=sid, credential=credential)
        # https://www.bilibili.com/medialist/play/660303135?business=space 新版合集
        elif url.parts[1] == "medialist" and url.parts[2] == "play":
            if len(url.parts) >= 4:
                uid = int(url.parts[3])
                if "business_id" in url.query:
                    sid = int(url.query["business_id"])
                    return ChannelSeries(uid, ChannelSeriesType.SERIES, id_=sid, credential=credential)
    return -1


async def parse_space_favorite_list(
    url: URL, credential: Credential
) -> tuple[FavoriteList, ResourceType] | tuple[ChannelSeries, ResourceType] | Literal[-1]:
    _ensure_submodules()
    if url.host == "space.bilibili.com":
        uid = url.parts[1]  # 获取 uid
        if len(url.parts) >= 3:  # path 存在 favlist
            if url.parts[2] == "favlist":
                if len(url.parts) == 3 and url.query.get("fid") is None:  # query 中不存在 fid 则返回默认收藏夹
                    api = get_api("favorite-list")["info"]["list_list"]
                    params = {"up_mid": uid, "type": 2}
                    favorite_lists = await Api(**api, credential=credential).update_params(**params).result_dict()

                    if favorite_lists is None:  # pyright: ignore[reportUnnecessaryComparison]  # API 可能返回 null data 的防御检查（result_dict 声明非可选），保留
                        return -1
                    else:
                        default_favorite_id = int(favorite_lists["list"][0]["id"])
                        return (
                            FavoriteList(media_id=default_favorite_id, credential=credential),
                            ResourceType.FAVORITE_LIST,
                        )

                elif len(url.query) != 0:
                    fid = url.query.get("fid")  # 未知数据类型
                    ctype = url.query.get("ctype")
                    try:  # 尝试转换为 int 类型并设置 fid_is_int
                        fid = int(fid)  # pyright: ignore[reportArgumentType]  # 地址段 str / int 双形态直传构造（历史解析形态）
                        fid_is_int = True
                    except Exception:
                        fid_is_int = False
                    if ctype is None and fid_is_int:
                        # 我的视频收藏夹
                        fid = int(fid)  # pyright: ignore[reportArgumentType]  # 地址段 str / int 双形态直传构造（历史解析形态）
                        return (FavoriteList(media_id=fid), ResourceType.FAVORITE_LIST)
                    elif fid_is_int:
                        if int(ctype) == 11:  # pyright: ignore[reportArgumentType]  # 地址段 str / int 双形态直传构造（历史解析形态）
                            fid = int(fid)  # 转换为 int 类型  # pyright: ignore[reportArgumentType]  # 地址段 str / int 双形态直传构造（历史解析形态）
                            fid_is_int = True
                            return (
                                FavoriteList(media_id=fid, credential=credential),
                                ResourceType.FAVORITE_LIST,
                            )
                        elif int(ctype) == 21:  # pyright: ignore[reportArgumentType]  # 地址段 str / int 双形态直传构造（历史解析形态）
                            fid = int(fid)  # pyright: ignore[reportArgumentType]  # 地址段 str / int 双形态直传构造（历史解析形态）
                            fid_is_int = True
                            return (
                                ChannelSeries(
                                    id_=fid,
                                    type_=ChannelSeriesType.SEASON,
                                    credential=credential,
                                ),
                                ResourceType.CHANNEL_SERIES,
                            )
                    elif not fid_is_int:
                        # ctype 不存在且 fid 非 int 类型
                        if fid == FavoriteListType.ARTICLE.value:
                            return (
                                FavoriteList(FavoriteListType.ARTICLE, credential=credential),
                                ResourceType.FAVORITE_LIST,
                            )
                        elif fid == FavoriteListType.CHEESE.value:
                            return (
                                FavoriteList(FavoriteListType.CHEESE, credential=credential),
                                ResourceType.FAVORITE_LIST,
                            )
    return -1


def parse_article_list(url: URL, credential: Credential) -> ArticleList | int:
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 3:
        if url.parts[:3] == ("/", "read", "readlist"):
            rlid = int(url.parts[3][2:])
            return ArticleList(rlid=rlid, credential=credential)
    return -1


def parse_dynamic(url: URL, credential: Credential) -> Dynamic | int:
    _ensure_submodules()
    if url.host == "t.bilibili.com":
        if len(url.parts) >= 2:
            dynamic_id = int(url.parts[1])
            return Dynamic(dynamic_id, credential=credential)
    return -1


def parse_black_room(url: URL, credential: Credential) -> BlackRoom | int:
    _ensure_submodules()
    if len(url.parts) >= 3:
        if url.parts[:3] == ("/", "blackroom", "ban"):
            if len(url.parts) >= 4:  # 存在 id
                return BlackRoom(int(url.parts[3]), credential=credential)
    return -1


def parse_game(url: URL, credential: Credential) -> Game | int:
    _ensure_submodules()
    if (
        url.host == "www.biligame.com"
        and len(url.parts) >= 2
        and url.parts[1] == "detail"
        and url.query.get("id") is not None
    ):
        return Game(int(url.query["id"]), credential=credential)
    return -1


def parse_topic(url: URL, credential: Credential) -> Topic | int:
    _ensure_submodules()
    if url.host == "www.bilibili.com" and len(url.parts) >= 4:
        if url.parts[:4] == ("/", "v", "topic", "detail") and url.query.get("topic_id") is not None:
            return Topic(int(url.query["topic_id"]), credential=credential)
    return -1


def parse_manga(url: URL, credential: Credential) -> Manga | int:
    _ensure_submodules()
    if url.host == "manga.bilibili.com" and len(url.parts) >= 3 and url.parts[1] == "detail":
        return Manga(int(url.parts[2][2:]), credential=credential)
    return -1


async def parse_festival(url: URL, credential: Credential) -> Video | int:
    _ensure_submodules()
    bvid = url.query.get("bvid")
    if bvid is not None:  # get bvid if provided
        return Video(bvid, credential=credential)

    if (
        url.host == "www.bilibili.com" and len(url.parts) >= 2 and url.parts[1] == "festival"
    ):  # use __initial_state__ to fetch
        content, _content_type = await get_initial_state(url=str(url), credential=credential)
        return Video(content["videoSections"][0]["episodes"][0]["bvid"], credential=credential)  # 返回当前第一个视频
    return -1


def parse_note(url: URL, credential: Credential) -> Note | int:
    # https://www.bilibili.com/h5/note-app/view?cvid=21385583
    _ensure_submodules()
    if url.host == "www.bilibili.com" and url.parts[1:4] == ("h5", "note-app", "view"):
        if url.query.get("cvid") is None:
            return -1
        return Note(cvid=int(url.query.get("cvid")), note_type=NoteType.PUBLIC, credential=credential)  # pyright: ignore[reportArgumentType]  # 地址段 str / int 双形态直传构造（历史解析形态）
    return -1


def parse_nianshizhiwang(url: URL) -> None:  # pyright: ignore[reportUnusedParameter]  公开解析器的历史占位（无调用方；nianshizhiwang 链接已由 parse_bnj 识别），保留导出兼容
    # https://www.bilibili.com/festival/nianshizhiwang?bvid=BV1yt4y1Q7SS&spm_id_from=trigger_reload
    _ensure_submodules()
    pass
    # 貌似 parse_bnj 已经可以判断了


def parse_opus_dynamic(url: URL, credential: Credential) -> Dynamic | Opus | int:
    # https://www.bilibili.com/opus/767674573455884292
    _ensure_submodules()
    if url.host == "www.bilibili.com" and url.parts[:2] == ("/", "opus"):
        return Opus(opus_id=int(url.parts[-1]), credential=credential)
    return -1


def parse_garb(url: URL, credential: Credential) -> DLC | int:
    # https://www.bilibili.com/blackboard/activity-Mz9T5bO5Q3.html?id=154&type=dlc&f_source=ogv&from=video.task
    _ensure_submodules()
    if url.host == "www.bilibili.com" and url.parts[:3] == ("/", "blackboard", "activity-Mz9T5bO5Q3.html"):
        return DLC(act_id=int(url.query["id"]), credential=credential)
    return -1
