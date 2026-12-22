"""bilibili_api._live_danmaku — 直播弹幕 WebSocket 协议（帧打包/解包、心跳、事件分发与协议字解析）。"""

import asyncio
import base64
import json
import logging
import struct
from typing import TYPE_CHECKING, Any

from .exceptions import LiveException
from .utils._third_party_wrappers import brotli_decompress
from .utils.AsyncEvent import AsyncEvent
from .utils.BytesReader import BytesReader
from .utils.network import (
    HEADERS,
    Api,
    BiliWsMsgType,
    Credential,
    get_buvid,
    get_client,
)
from .utils.utils import get_api, raise_for_statement

if TYPE_CHECKING:
    # 仅供类型检查：运行时 LiveRoom 在 __main 内导入（破解 live ↔ _live_danmaku 循环依赖）
    from .live import LiveRoom

API = get_api("live")


def parse_user_info(bt6: bytes) -> dict[str, Any]:
    def parse_base(bt7: bytes) -> dict[str, Any]:
        ret7: dict[str, Any] = {}
        br7 = BytesReader(stream=bt7)
        while not br7.has_end():
            type7 = br7.varint() >> 3
            if type7 == 1:
                ret7["name"] = br7.string()
            elif type7 == 2:
                ret7["face"] = br7.string()
            elif type7 == 3:
                ret7["name_color"] = br7.varint()
            elif type7 == 4:
                ret7["is_mystery"] = br7.bool()
            elif type7 == 5:
                ret7["risk_ctrl_info"] = {}
                br114514 = BytesReader(stream=br7.bytes_string())
                while not br114514.has_end():
                    if (br114514.varint() >> 3) == 1:
                        ret7["risk_ctrl_info"]["name"] = br114514.string()
                    elif (br114514.varint() >> 3) == 2:
                        ret7["risk_ctrl_info"]["face"] = br114514.string()
            elif type7 == 6:
                ret7["account_info"] = {}
                br114514 = BytesReader(stream=br7.bytes_string())
                while not br114514.has_end():
                    if (br114514.varint() >> 3) == 1:
                        ret7["account_info"]["name"] = br114514.string()
                    elif (br114514.varint() >> 3) == 2:
                        ret7["account_info"]["face"] = br114514.string()
            elif type7 == 7:
                ret7["official_info"] = {}
                br114514 = BytesReader(stream=br7.bytes_string())
                while not br114514.has_end():
                    if (br114514.varint() >> 3) == 1:
                        ret7["official_info"]["role"] = br114514.varint()
                    elif (br114514.varint() >> 3) == 2:
                        ret7["official_info"]["title"] = br114514.string()
                    elif (br114514.varint() >> 3) == 2:
                        ret7["official_info"]["desc"] = br114514.string()
                    elif (br114514.varint() >> 3) == 2:
                        ret7["official_info"]["type"] = br114514.varint()
            elif type7 == 8:
                ret7["name_color_str"] = br7.string()
        return ret7

    def parse_level(bt7: bytes) -> dict[str, Any]:
        ret7: dict[str, Any] = {}
        br7 = BytesReader(stream=bt7)
        while not br7.has_end():
            type7 = br7.varint() >> 3
            if type7 == 1:
                ret7["name"] = br7.string()
            elif type7 == 2:
                ret7["level"] = br7.varint()
            elif type7 == 3:
                ret7["color_start"] = br7.varint()
            elif type7 == 4:
                ret7["color_end"] = br7.varint()
            elif type7 == 5:
                ret7["color_border"] = br7.varint()
            elif type7 == 6:
                ret7["color"] = br7.varint()
            elif type7 == 7:
                ret7["id"] = br7.varint()
            elif type7 == 8:
                ret7["have_medal_type"] = br7.varint()
            elif type7 == 9:
                ret7["is_light"] = br7.varint()
            elif type7 == 10:
                ret7["ruid"] = br7.varint()
            elif type7 == 11:
                ret7["guard_level"] = br7.varint()
            elif type7 == 12:
                ret7["score"] = br7.varint()
            elif type7 == 13:
                ret7["guard_icon"] = br7.string()
            elif type7 == 14:
                ret7["honor_icon"] = br7.string()
            elif type7 == 15:
                ret7["v2_medal_color_start"] = br7.string()
            elif type7 == 16:
                ret7["v2_medal_color_end"] = br7.string()
            elif type7 == 17:
                ret7["v2_medal_color_border"] = br7.string()
            elif type7 == 18:
                ret7["v2_medal_color_text"] = br7.string()
            elif type7 == 19:
                ret7["v2_medal_color_level"] = br7.string()
            elif type7 == 20:
                ret7["user_receive_count"] = br7.varint()
        return ret7

    def parse_wealth(bt7: bytes) -> dict[str, Any]:
        ret7: dict[str, Any] = {}
        br7 = BytesReader(stream=bt7)
        while not br7.has_end():
            type7 = br7.varint() >> 3
            if type7 == 1:
                ret7["level"] = br7.varint()
            elif type7 == 2:
                ret7["dm_icon_key"] = br7.string()
        return ret7

    def parse_title(bt7: bytes) -> dict[str, Any]:
        ret7: dict[str, Any] = {}
        br7 = BytesReader(stream=bt7)
        while not br7.has_end():
            type7 = br7.varint() >> 3
            if type7 == 1:
                ret7["old_title_css_id"] = br7.string()
            elif type7 == 2:
                ret7["title_css_id"] = br7.string()
        return ret7

    def parse_guard(bt7: bytes) -> dict[str, Any]:
        ret7: dict[str, Any] = {}
        br7 = BytesReader(stream=bt7)
        while not br7.has_end():
            type7 = br7.varint() >> 3
            if type7 == 1:
                ret7["level"] = br7.varint()
            elif type7 == 2:
                ret7["expired_str"] = br7.string()
        return ret7

    def parse_user_head_frame(bt7: bytes) -> dict[str, Any]:
        ret7: dict[str, Any] = {}
        br7 = BytesReader(stream=bt7)
        while not br7.has_end():
            type7 = br7.varint() >> 3
            if type7 == 1:
                ret7["id"] = br7.varint()
            elif type7 == 2:
                ret7["frame_img"] = br7.string()
        return ret7

    def parse_guard_leader(bt7: bytes) -> dict[str, Any]:
        ret7: dict[str, Any] = {}
        br7 = BytesReader(stream=bt7)
        while not br7.has_end():
            type7 = br7.varint() >> 3
            if type7 == 1:
                ret7["is_guard_leader"] = br7.bool()
        return ret7

    ret6: dict[str, Any] = {}
    br6 = BytesReader(stream=bt6)
    while not br6.has_end():
        type6 = br6.varint() >> 3
        if type6 == 1:
            ret6["uid"] = br6.varint()
        elif type6 == 2:
            ret6["base"] = parse_base(br6.bytes_string())
        elif type6 == 3:
            ret6["medal"] = parse_level(br6.bytes_string())
        elif type6 == 4:
            ret6["wealth"] = parse_wealth(br6.bytes_string())
        elif type6 == 5:
            ret6["title"] = parse_title(br6.bytes_string())
        elif type6 == 6:
            ret6["guard"] = parse_guard(br6.bytes_string())
        elif type6 == 7:
            ret6["user_head_frame"] = parse_user_head_frame(br6.bytes_string())
        elif type6 == 8:
            ret6["parse_guard_leader"] = parse_guard_leader(br6.bytes_string())
    return ret6


def parse_interact_word_v2(bt: bytes) -> dict[str, Any]:
    def parse_fans_medal_info(bt2: bytes) -> dict[str, Any]:
        ret2: dict[str, Any] = {}
        br2 = BytesReader(stream=bt2)
        while not br2.has_end():
            type2 = br2.varint() >> 3
            if type2 == 1:
                ret2["target_id"] = br2.varint()
            elif type2 == 2:
                ret2["medal_level"] = br2.varint()
            elif type2 == 3:
                ret2["medal_name"] = br2.string()
            elif type2 == 4:
                ret2["medal_color"] = br2.varint()
            elif type2 == 5:
                ret2["medal_color_start"] = br2.varint()
            elif type2 == 6:
                ret2["medal_color_end"] = br2.varint()
            elif type2 == 7:
                ret2["medal_color_border"] = br2.varint()
            elif type2 == 8:
                ret2["is_lighted"] = br2.varint()
            elif type2 == 9:
                ret2["guard_level"] = br2.varint()
            elif type2 == 10:
                ret2["special"] = br2.string()
            elif type2 == 11:
                ret2["icon_id"] = br2.varint()
            elif type2 == 12:
                ret2["anchor_roomid"] = br2.varint()
            elif type2 == 13:
                ret2["score"] = br2.varint()
        return ret2

    def parse_contribution_info(bt3: bytes) -> dict[str, Any]:
        ret3: dict[str, Any] = {}
        br3 = BytesReader(stream=bt3)
        while not br3.has_end():
            type3 = br3.varint() >> 3
            if type3 == 1:
                ret3["grade"] = br3.varint()
        return ret3

    def parse_contribution_info_v2(bt4: bytes) -> dict[str, Any]:
        ret4: dict[str, Any] = {}
        br4 = BytesReader(stream=bt4)
        while not br4.has_end():
            type4 = br4.varint() >> 3
            if type4 == 1:
                ret4["grade"] = br4.varint()
            elif type4 == 2:
                ret4["rank_type"] = br4.string()
            elif type4 == 3:
                ret4["text"] = br4.string()
        return ret4

    def parse_group_medal_brief(bt5: bytes) -> dict[str, Any]:
        ret5: dict[str, Any] = {}
        br5 = BytesReader(stream=bt5)
        while not br5.has_end():
            type5 = br5.varint() >> 3
            if type5 == 1:
                ret5["medal_id"] = br5.varint()
            elif type5 == 2:
                ret5["name"] = br5.string()
            elif type5 == 3:
                ret5["is_lighted"] = br5.varint()
        return ret5

    def parse_user_anchor_relation(bt8: bytes) -> dict[str, Any]:
        ret8: dict[str, Any] = {}
        br8 = BytesReader(stream=bt8)
        while not br8.has_end():
            type8 = br8.varint() >> 3
            if type8 == 1:
                ret8["tail_icon"] = br8.string()
            elif type8 == 2:
                ret8["tail_guide_text"] = br8.string()
            elif type8 == 3:
                ret8["tail_type"] = br8.varint()
        return ret8

    ret: dict[str, Any] = {}
    br = BytesReader(stream=bt)
    while not br.has_end():
        type_ = br.varint() >> 3
        if type_ == 1:
            ret["uid"] = br.varint()
        elif type_ == 2:
            ret["uname"] = br.string()
        elif type_ == 3:
            ret["uname_color"] = br.string()
        elif type_ == 4:
            identities: list[int] = ret.get("identities") or []
            ret["identities"] = identities
            identities.append(br.varint())
        elif type_ == 5:
            ret["msg_type"] = br.varint()
        elif type_ == 6:
            ret["room_id"] = br.varint()
        elif type_ == 7:
            ret["timestamp"] = br.varint()
        elif type_ == 8:
            ret["score"] = br.varint()
        elif type_ == 9:
            ret["fans_medal_info"] = parse_fans_medal_info(br.bytes_string())
        elif type_ == 10:
            ret["is_spread"] = br.varint()
        elif type_ == 11:
            ret["spread_info"] = br.string()
        elif type_ == 12:
            ret["contribution_info"] = parse_contribution_info(br.bytes_string())
        elif type_ == 13:
            ret["spread_desc"] = br.string()
        elif type_ == 14:
            ret["tail_icon"] = br.varint()
        elif type_ == 15:
            ret["trigger_time"] = br.varint()
        elif type_ == 16:
            ret["privilege_type"] = br.varint()
        elif type_ == 17:
            ret["core_user_type"] = br.varint()
        elif type_ == 18:
            ret["tail_text"] = br.string()
        elif type_ == 19:
            ret["contribution_info_v2"] = parse_contribution_info_v2(br.bytes_string())
        elif type_ == 20:
            ret["group_medal_brief"] = parse_group_medal_brief(br.bytes_string())
        elif type_ == 21:
            ret["is_mystery"] = br.bool()
        elif type_ == 22:
            ret["user_info"] = parse_user_info(br.bytes_string())
        elif type_ == 23:
            ret["user_anchor_relation"] = parse_user_anchor_relation(br.bytes_string())
    return ret


def parse_online_rank_v3(bt: bytes) -> dict[str, Any]:
    def parse_gold_rank_broadcast_item(ht: bytes) -> dict[str, Any]:
        item: dict[str, Any] = {}
        reader = BytesReader(stream=ht)
        while not reader.has_end():
            t = reader.varint() >> 3
            if t == 1:
                item["uid"] = reader.varint()
            elif t == 2:
                item["face"] = reader.string()
            elif t == 3:
                item["score"] = reader.string()
            elif t == 4:
                item["uname"] = reader.string()
            elif t == 5:
                item["rank"] = reader.varint()
            elif t == 6:
                item["guard_level"] = reader.varint()
            elif t == 7:
                item["is_mystery"] = reader.bool()
            elif t == 8:
                item["user_info"] = parse_user_info(reader.bytes_string())
        return item

    ret: dict[str, Any] = {}
    br = BytesReader(stream=bt)
    while not br.has_end():
        type_ = br.varint() >> 3
        if type_ == 1:
            ret["rank_type"] = br.varint()
        elif type_ == 2:
            rank_list: list[dict[str, Any]] = ret.get("list") or []
            ret["list"] = rank_list
            rank_list.append(parse_gold_rank_broadcast_item(br.bytes_string()))
        elif type_ == 3:
            online_list: list[dict[str, Any]] = ret.get("online_list") or []
            ret["online_list"] = online_list
            online_list.append(parse_gold_rank_broadcast_item(br.bytes_string()))
    return ret


class LiveDanmaku(AsyncEvent):
    """
    Websocket 实时获取直播弹幕

    Extends: AsyncEvent

    Logger: LiveDanmaku().logger

    Events:
    + DANMU_MSG: 用户发送弹幕
    + SEND_GIFT: 礼物
    + COMBO_SEND: 礼物连击
    + GUARD_BUY: 续费大航海
    + SUPER_CHAT_MESSAGE: 醒目留言(SC)
    + SUPER_CHAT_MESSAGE_JPN: 醒目留言(带日语翻译?)
    + SUPER_CHAT_MESSAGE_DELETE: 醒目留言删除
    + WELCOME: 老爷进入房间
    + WELCOME_GUARD: 房管进入房间
    + NOTICE_MSG: 系统通知（全频道广播之类的）
    + PREPARING: 直播准备中
    + LIVE: 直播开始
    + ROOM_REAL_TIME_MESSAGE_UPDATE: 粉丝数等更新
    + ENTRY_EFFECT: 进场特效
    + ROOM_RANK: 房间排名更新
    + INTERACT_WORD_V2: 用户进入直播间 (*)
    + ACTIVITY_BANNER_UPDATE_V2: 好像是房间名旁边那个 xx 小时榜
    + DM_INTERACTION: 交互信息合并
    + USER_TOAST_MSG: 用户庆祝消息
    + GIFT_STAR_PROCESS: 礼物星球点亮
    + SPECIAL_GIFT: 特殊礼物
    + ONLINE_RANK_V3: 直播间高能榜 (*)
    + LOG_IN_NOTICE: 未登录通知
    + ONLINE_RANK_TOP3: 用户到达直播间高能榜前三名的消息
    + POPULAR_RANK_CHANGED: 直播间在人气榜的排名改变
    + HOT_RANK_CHANGED / HOT_RANK_CHANGED_V2: 直播间限时热门榜排名改变
    + HOT_RANK_SETTLEMENT / HOT_RANK_SETTLEMENT_V2: 限时热门榜上榜信息
    + LIKE_INFO_V3_CLICK: 直播间用户点赞
    + LIKE_INFO_V3_UPDATE: 直播间点赞数更新
    + POPULARITY_RED_POCKET_START: 直播间发红包弹幕
    + POPULARITY_RED_POCKET_NEW: 直播间红包
    + POPULARITY_RED_POCKET_WINNER_LIST: 直播间抢到红包的用户
    + WATCHED_CHANGE: 直播间看过人数
    + ENTRY_EFFECT_MUST_RECEIVE: 必须接受的用户进场特效
    + FULL_SCREEN_SPECIAL_EFFECT: 全屏特效
    + AREA_RANK_CHANGED: 直播间在所属分区的排名改变
    + COMMON_NOTICE_DANMAKU: 广播通知弹幕信息
    + ROOM_CHANGE: 直播间信息更改
    + ROOM_CONTENT_AUDIT_REPORT: 直播间内容审核报告
    + SUPER_CHAT_ENTRANCE: 醒目留言按钮
    + WIDGET_BANNER: 顶部横幅
    + WIDGET_WISH_LIST: 礼物心愿单进度
    + WIDGET_WISH_INFO: 礼物星球信息
    + STOP_LIVE_ROOM_LIST: 下播的直播间
    + SYS_MSG: 系统信息
    + WARNING: 警告
    + CUT_OFF: 切断
    + CUT_OFF_V2: 切断V2
    + ANCHOR_ECOLOGY_LIVING_DIALOG: 直播对话框
    + CHANGE_ROOM_INFO: 直播间背景图片修改
    + ROOM_SKIN_MSG: 直播间皮肤变更
    + ROOM_SILENT_ON: 开启等级禁言
    + ROOM_SILENT_OFF: 关闭等级禁言
    + ROOM_BLOCK_MSG: 指定观众禁言
    + ROOM_ADMINS: 房管列表
    + room_admin_entrance: 设立房管
    + ROOM_ADMIN_REVOKE: 撤销房管
    + ANCHOR_LOT_CHECKSTATUS: 天选时刻合法检查
    + ANCHOR_LOT_START: 天选时刻开始
    + ANCHOR_LOT_END: 天选时刻结束
    + ANCHOR_LOT_AWARD: 天选时刻中奖者
    + ANCHOR_LOT_NOTICE: 天选时刻通知
    + VOICE_JOIN_SWITCH: 语音连麦开关
    + VIDEO_CONNECTION_JOIN_START: 邀请视频连线
    + VIDEO_CONNECTION_MSG: 视频连线信息
    + VIDEO_CONNECTION_JOIN_END: 结束视频连线
    + PLAY_TAG: 直播进度条节点标签
    + OTHER_SLICE_LOADING_RESULT: 直播剪辑
    + GOTO_BUY_FLOW: 有人购买主播推荐商品
    + HOT_BUY_NUM: 热抢提示
    + WEALTH_NOTIFY: 荣耀等级通知
    + MESSAGEBOX_USER_MEDAL_CHANGE: 粉丝勋章更新
    + MESSAGEBOX_USER_GAIN_MEDAL: 获得粉丝勋章
    + FANS_CLUB_POKE_GIFT_NOTICE: 粉丝团戳一戳礼物通知
    + ===========================
    + 本模块自定义事件：
    + ==========================
    + VIEW: 直播间人气更新
    + ALL: 所有事件
    + DISCONNECT: 断开连接（传入连接状态码参数）
    + TIMEOUT: 心跳响应超时
    + VERIFICATION_SUCCESSFUL: 认证成功

    (*: 包含 protobuf 格式数据的事件，模块将自动解析 protobuf 数据格式并连同原数据一同返回)
    """

    PROTOCOL_VERSION_RAW_JSON: int = 0
    PROTOCOL_VERSION_HEARTBEAT: int = 1
    PROTOCOL_VERSION_BROTLI_JSON: int = 3

    DATAPACK_TYPE_HEARTBEAT: int = 2
    DATAPACK_TYPE_HEARTBEAT_RESPONSE: int = 3
    DATAPACK_TYPE_NOTICE: int = 5
    DATAPACK_TYPE_VERIFY: int = 7
    DATAPACK_TYPE_VERIFY_SUCCESS_RESPONSE: int = 8

    STATUS_INIT: int = 0
    STATUS_CONNECTING: int = 1
    STATUS_ESTABLISHED: int = 2
    STATUS_CLOSING: int = 3
    STATUS_CLOSED: int = 4
    STATUS_ERROR: int = 5

    def __init__(
        self,
        room_display_id: int,
        debug: bool = False,
        credential: Credential | None = None,
        max_retry: int = 5,
        retry_after: float = 1,
        max_retry_for_credential: int = 5,
    ):
        """
        Args:
            room_display_id (int)                        : 房间展示 ID
            debug           (bool, optional)             : 调试模式，将输出更多信息。. Defaults to False.
            credential      (Credential | None, optional): 凭据. Defaults to None.
            max_retry       (int, optional)              : 连接出错后最大重试次数. Defaults to 5
            retry_after     (int, optional)              : 连接出错后重试间隔时间（秒）. Defaults to 1
            max_retry_for_credential (int, optional)     : 获取用户信息最大重试次数. Defaults to 5
        """
        super().__init__()

        self.credential: Credential = credential if credential is not None else Credential()
        self.room_display_id: int = room_display_id
        self.max_retry: int = max_retry
        self.retry_after: float = retry_after
        self.max_retry_for_credential: int = max_retry_for_credential
        self.__room_real_id = None
        self.__status = 0
        self.__ws: int | None = None
        self.__tasks: list[asyncio.Task[Any]] = []
        self.__debug = debug
        # 最近一次收到心跳响应的事件循环时刻（loop.time()），截止时间式心跳定时据此判定超时与重置发送节奏；
        # 0.0 表示尚未收到过响应（loop.time() 基于单调时钟，恒非负且随时间递增）
        self.__last_heartbeat_response_time = 0.0
        self.err_reason: str = ""
        self.room: "LiveRoom | None" = None

        # logging
        self.logger: logging.Logger = logging.getLogger(f"LiveDanmaku_{self.room_display_id}")
        self.logger.setLevel(logging.DEBUG if debug else logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter("[" + str(room_display_id) + "][%(asctime)s][%(levelname)s] %(message)s")
            )
            self.logger.addHandler(handler)

    def get_live_room(self) -> "LiveRoom | None":
        """
        获取对应直播间对象

        Returns:
            LiveRoom | None: 直播间对象，连接建立前为 None。
        """
        return self.room

    def get_status(self) -> int:
        """
        获取连接状态

        Returns:
            int: 0 初始化，1 连接建立中，2 已连接，3 断开连接中，4 已断开，5 错误
        """
        return self.__status

    async def connect(self) -> None:
        """
        连接直播间
        """
        if self.get_status() == self.STATUS_CONNECTING:
            raise LiveException("正在建立连接中")

        if self.get_status() == self.STATUS_ESTABLISHED:
            raise LiveException("连接已建立，不可重复调用")

        if self.get_status() == self.STATUS_CLOSING:
            raise LiveException("正在关闭连接，不可调用")

        await self.__main()

    async def disconnect(self) -> None:
        """
        断开连接
        """
        if self.get_status() != self.STATUS_ESTABLISHED:
            raise LiveException("尚未连接服务器")

        self.__status = self.STATUS_CLOSING
        self.logger.info("连接正在关闭")

        # 取消所有任务
        while len(self.__tasks) > 0:
            _ = self.__tasks.pop().cancel()

        self.__status = self.STATUS_CLOSED
        await self.__client.ws_close(self.__ws)  # pyright: ignore[reportArgumentType]  # 接口载荷多形态直传的既有运行形态

        self.logger.info("连接已关闭")

    async def __main(self) -> None:
        """
        入口
        """
        # 运行时导入，破解 live ↔ _live_danmaku 循环依赖
        from .live import LiveRoom

        self.__status = self.STATUS_CONNECTING

        self.room = LiveRoom(room_display_id=self.room_display_id, credential=self.credential)

        self.logger.info(f"准备连接直播间 {self.room_display_id}")
        # 获取真实房间号
        self.logger.debug("正在获取真实房间号")
        self.__room_real_id = await self.room.get_room_id()
        self.logger.debug(f"获取成功，真实房间号：{self.__room_real_id}")

        # 获取直播服务器配置
        self.logger.debug("正在获取聊天服务器配置")
        conf = await self.room.get_danmu_info()
        self.logger.debug("聊天服务器配置获取成功")

        # 连接直播间
        self.logger.debug("准备连接直播间")
        self.__client = get_client()  # pyright: ignore[reportUninitializedInstanceVariable]  # 动态属性填充（__dict__.update / 外部构造），有意设计
        available_hosts: list[dict[str, Any]] = conf["host_list"][::-1]
        retry = self.max_retry
        host = None

        @self.on("TIMEOUT")
        async def on_timeout(ev: Any):  # pyright: ignore[reportUnusedParameter]  事件回调签名由弹幕连接的事件分发协议决定，占位参数必须保留
            # 连接超时
            self.err_reason = "心跳响应超时"
            await self.__client.ws_close(self.__ws)  # pyright: ignore[reportArgumentType]  # 接口载荷多形态直传的既有运行形态

        while True:
            self.err_reason = ""
            # 重置心跳计时：清除历史响应时刻，新连接的心跳任务启动后会立即发送首次心跳包
            self.__last_heartbeat_response_time = 0.0
            if not available_hosts:
                self.err_reason = "已尝试所有主机但仍无法连接"
                break

            if host is None or retry <= 0:
                host = available_hosts.pop()
                retry = self.max_retry

            port = host["wss_port"]
            protocol = "wss"
            uri = f"{protocol}://{host['host']}:{port}/sub"
            self.__status = self.STATUS_CONNECTING
            self.logger.info(f"正在尝试连接主机： {uri}")

            try:
                self.__ws = await self.__client.ws_create(uri, headers=HEADERS.copy())

                @self.on("VERIFICATION_SUCCESSFUL")
                async def on_verification_successful(data: Any):  # pyright: ignore[reportUnusedParameter]  同上：事件分发协议占位参数
                    # 新建心跳任务
                    while len(self.__tasks) > 0:
                        _ = self.__tasks.pop().cancel()
                    self.__tasks.append(asyncio.create_task(self.__heartbeat()))
                    self.__tasks.append(asyncio.create_task(self.__heartbeat_web()))

                self.logger.debug("连接主机成功, 准备发送认证信息")
                await self.__send_verify_data(conf["token"])

                while True:
                    try:
                        data, flag = await self.__client.ws_recv(self.__ws)
                    except Exception:
                        self.__status = self.STATUS_ERROR
                        self.logger.error("出现错误")
                        break
                    if flag == BiliWsMsgType.BINARY:
                        self.logger.debug(f"收到原始数据：{data}")
                        await self.__handle_data(data)
                    elif flag == BiliWsMsgType.CLOSING:
                        self.logger.debug("连接正在关闭")
                        self.__status = self.STATUS_CLOSING
                    elif flag == BiliWsMsgType.CLOSED:
                        self.logger.info("连接已关闭")
                        self.__status = self.STATUS_CLOSED
                        break

                # 正常断开情况下跳出循环
                if self.__status != self.STATUS_CLOSED or self.err_reason:
                    # 非用户手动调用关闭，触发重连
                    self.logger.warning("非正常关闭连接" if not self.err_reason else self.err_reason)
                else:
                    break

            except Exception as e:
                self.logger.warning(e)
                self.__status = self.STATUS_ERROR

                if self.__ws:
                    await self.__client.ws_close(self.__ws)

                if retry <= 0 or len(available_hosts) == 0:
                    self.logger.error("无法连接服务器")
                    self.err_reason = "无法连接服务器"
                    break

                self.logger.warning(f"将在 {self.retry_after} 秒后重新连接...")
                retry -= 1
                await asyncio.sleep(self.retry_after)

    async def __handle_data(self, data: Any) -> None:
        """
        处理数据
        """
        data = self.__unpack(data)
        self.logger.debug(f"收到信息：{data}")

        for info in data:
            # 事件回调载荷：键集合与值类型随事件类型变化，为开放式 JSON 形状
            callback_info: dict[str, Any] = {
                "room_display_id": self.room_display_id,
                "room_real_id": self.__room_real_id,
            }
            # 依次处理并调用用户指定函数
            if info["datapack_type"] == LiveDanmaku.DATAPACK_TYPE_VERIFY_SUCCESS_RESPONSE:
                # 认证反馈
                if info["data"]["code"] == 0:
                    # 认证成功反馈
                    self.logger.info("连接服务器并认证成功")
                    self.__status = self.STATUS_ESTABLISHED
                    callback_info["type"] = "VERIFICATION_SUCCESSFUL"
                    callback_info["data"] = None
                    self.dispatch("VERIFICATION_SUCCESSFUL", callback_info)
                    self.dispatch("ALL", callback_info)

            elif info["datapack_type"] == LiveDanmaku.DATAPACK_TYPE_HEARTBEAT_RESPONSE:
                # 心跳包反馈，返回直播间人气
                self.logger.debug("收到心跳包反馈")
                # 重置心跳计时：记录本次响应时刻，心跳任务据此取消超时判定并在 30 秒后发送下一次心跳包
                self.__last_heartbeat_response_time = asyncio.get_running_loop().time()
                callback_info["type"] = "VIEW"
                callback_info["data"] = info["data"]["view"]
                self.dispatch("VIEW", callback_info)
                self.dispatch("ALL", callback_info)

            elif info["datapack_type"] == LiveDanmaku.DATAPACK_TYPE_NOTICE and "cmd" in info["data"]:
                # https://github.com/Nemo2011/bilibili-api/issues/913#issuecomment-2789372339
                # 直播间弹幕、礼物等信息
                callback_info["type"] = info["data"]["cmd"]

                # DANMU_MSG 事件名特殊：DANMU_MSG:4:0:2:2:2:0，需取出事件名，暂不知格式
                if callback_info["type"].find("RECALL_DANMU_MSG") > -1:
                    callback_info["type"] = "RECALL_DANMU_MSG"
                    info["data"]["cmd"] = "RECALL_DANMU_MSG"
                elif callback_info["type"].find("DANMU_MSG") > -1:
                    callback_info["type"] = "DANMU_MSG"
                    info["data"]["cmd"] = "DANMU_MSG"

                # https://github.com/Nemo2011/bilibili-api/issues/952
                # https://github.com/SocialSisterYi/bilibili-API-collect/issues/1332
                if callback_info["type"] == "INTERACT_WORD_V2":
                    pb = info["data"]["data"]["pb"]
                    pb_unbase64 = base64.b64decode(pb)
                    pb_decoded = {}
                    pb_decode_status = ""
                    try:
                        pb_decoded = parse_interact_word_v2(pb_unbase64)
                    except Exception:
                        pb_decode_status = "error"
                    else:
                        pb_decode_status = "success"
                    info["data"]["data"] = {
                        "dmscore": info["data"]["data"]["dmscore"],
                        "pb": info["data"]["data"]["pb"],
                        "pb_decoded": pb_decoded,
                        "pb_decode_message": pb_decode_status,
                    }
                if callback_info["type"] == "ONLINE_RANK_V3":
                    pb = info["data"]["data"]["pb"]
                    pb_unbase64 = base64.b64decode(pb)
                    pb_decoded = {}
                    pb_decode_status = ""
                    try:
                        pb_decoded = parse_online_rank_v3(pb_unbase64)
                    except Exception:
                        pb_decode_status = "error"
                    else:
                        pb_decode_status = "success"
                    info["data"]["data"] = {
                        "pb": info["data"]["data"]["pb"],
                        "pb_decoded": pb_decoded,
                        "pb_decode_message": pb_decode_status,
                    }

                callback_info["data"] = info["data"]
                self.dispatch(callback_info["type"], callback_info)
                self.dispatch("ALL", callback_info)

            else:
                self.logger.warning("检测到未知的数据包类型，无法处理")

    async def __send_verify_data(self, token: str) -> None:
        # 没传入 dedeuserid 可以试图 live.get_self_info
        if not self.credential.has_dedeuserid():
            if not self.credential.has_sessdata():
                self.logger.warning("未提供登录凭据，使用匿名身份连接")
                # 匿名哨兵：0 保持 falsy（未登录语义）且可被下方 int() 取出 uid=0；
                # Credential.dedeuserid 注解为 str | None，此为既有的跨类型哨兵用法
                self.credential.dedeuserid = 0  # pyright: ignore[reportAttributeAccessIssue]
            else:
                # 运行时导入，破解 live ↔ _live_danmaku 循环依赖
                from .live import get_self_info

                for attempt in range(self.max_retry_for_credential):
                    if self.credential.has_dedeuserid():
                        break
                    try:
                        info = await get_self_info(self.credential)
                        self.credential.dedeuserid = str(info.get("uid", 0))
                        if self.credential.has_dedeuserid():
                            break
                    except Exception as e:
                        self.logger.warning(
                            f"获取用户信息失败，重试中... ({attempt + 1}/{self.max_retry_for_credential})\n{e}"
                        )
                        await asyncio.sleep(self.retry_after)
                if not self.credential.has_dedeuserid():
                    # 同上：匿名哨兵 0
                    self.credential.dedeuserid = 0  # pyright: ignore[reportAttributeAccessIssue]
                    self.logger.warning("获取用户信息失败，使用匿名身份连接")

        verifyData = {
            # dedeuserid 此处必为非空 str 或匿名哨兵 0（前述分支保证），or 0 仅兜底 None 形态
            "uid": int(self.credential.dedeuserid or 0),
            "roomid": self.__room_real_id,
            "protover": 3,
            "platform": "web",
            "type": 2,
            "buvid": self.credential.buvid3,
            "key": token,
        }
        if not self.credential.has_buvid3():
            verifyData["buvid"] = (await get_buvid())[0]
        data = json.dumps(verifyData, separators=(",", ":")).encode()
        await self.__send(data, self.PROTOCOL_VERSION_HEARTBEAT, self.DATAPACK_TYPE_VERIFY)

    async def __heartbeat_web(self) -> None:
        """
        定时发送心跳包。

        采用截止时间式定时：按剩余秒数一次性 asyncio.sleep，
        而非每秒唤醒一次递减计数器，以大幅降低事件循环唤醒次数。
        发送节奏与原实现一致：连接后立即发送首次心跳包，此后每 60 秒发送一次。
        """
        loop = asyncio.get_running_loop()
        # 首次立即发送（等价于原实现连接时计数器重置为 0）
        next_send_at = loop.time()
        while True:
            now = loop.time()
            if now < next_send_at:
                await asyncio.sleep(next_send_at - now)
                continue
            self.logger.debug("发送 Web 端心跳包")
            api = API["operate"]["heartbeat_web"]
            params = {
                "pf": "web",
                "hb": str(
                    base64.b64encode(f"60|{self.__room_real_id}|1|0".encode()),
                    "utf-8",
                ),
            }
            await Api(**api, credential=self.credential).update_params(**params).result
            next_send_at = loop.time() + 60.0

    async def __heartbeat(self) -> None:
        """
        定时发送心跳包，并在超时窗口内无响应时触发 TIMEOUT 事件。

        采用截止时间式定时：按剩余秒数一次性 asyncio.sleep，
        而非每秒唤醒一次递减计数器，以大幅降低事件循环唤醒次数。
        语义与原实现一致：连接后立即发送首次心跳包；发出后开启 30 秒超时窗口，
        窗口内收到心跳响应则取消超时判定并在响应后 30 秒发送下一次心跳包，
        窗口内无响应则视为已异常断开连接，发布 TIMEOUT 事件并退出。
        """
        HEARTBEAT = self.__pack(
            b"[object Object]",
            self.PROTOCOL_VERSION_HEARTBEAT,
            self.DATAPACK_TYPE_HEARTBEAT,
        )
        loop = asyncio.get_running_loop()
        # 首次立即发送（等价于原实现连接时计数器重置为 0）
        next_send_at = loop.time()
        timeout_at: float | None = None  # 超时判定的截止时间，仅在等待心跳响应期间非 None
        while True:
            now = loop.time()
            if timeout_at is not None:
                if self.__last_heartbeat_response_time >= timeout_at - 30.0:
                    # 窗口内收到心跳响应，取消超时判定，下一次心跳在响应后 30 秒发送（等价于原实现计数器重置为 30）
                    next_send_at = self.__last_heartbeat_response_time + 30.0
                    timeout_at = None
                elif now >= timeout_at:
                    # 视为已异常断开连接，发布 TIMEOUT 事件（等价于原实现计数器递减到 -30）
                    self.dispatch("TIMEOUT")
                    break
            if timeout_at is None and now >= next_send_at:
                self.logger.debug("发送 WebSocket 心跳包")
                # reportArgumentType：ws_send 形参存根为 int 连接编号，__ws 声明为 int | None（建连前为 None）；
                # 心跳任务仅在连接建立（__ws 已创建）后启动，None 形态运行时不可达，跨方法时序类型层不可见
                await self.__client.ws_send(self.__ws, HEARTBEAT)  # pyright: ignore[reportArgumentType]
                sent_at = loop.time()
                timeout_at = sent_at + 30.0
                next_send_at = float("inf")  # 收到响应前不再发送下一次心跳包（等价于原实现计数器进入负值区间）
                continue
            wake_at = next_send_at if timeout_at is None else min(next_send_at, timeout_at)
            await asyncio.sleep(max(0.0, wake_at - now))

    async def __send(
        self,
        data: bytes,
        protocol_version: int,
        datapack_type: int,
    ) -> None:
        """
        自动打包并发送数据
        """
        data = self.__pack(data, protocol_version, datapack_type)
        self.logger.debug(f"发送原始数据：{data}")
        # reportArgumentType：ws_send 形参存根为 int 连接编号，__ws 声明为 int | None（建连前为 None）；
        # __send 仅在 ws_create 之后被调用，__ws 必已创建，None 形态运行时不可达，跨方法时序类型层不可见
        await self.__client.ws_send(self.__ws, data)  # pyright: ignore[reportArgumentType]

    @staticmethod
    def __pack(data: bytes, protocol_version: int, datapack_type: int) -> bytes:
        """
        打包数据
        """
        sendData = bytearray()
        sendData += struct.pack(">H", 16)
        # 原实现误将 LiveException 实例作为 msg 传入（异常类型不变，仍抛 StatementException），
        # 改为直接传消息字符串，异常文本完全一致
        raise_for_statement(0 <= protocol_version <= 2, "数据包协议版本错误，范围 0~2")
        sendData += struct.pack(">H", protocol_version)
        raise_for_statement(datapack_type in [2, 7], "数据包类型错误，可用类型：2, 7")
        sendData += struct.pack(">I", datapack_type)
        sendData += struct.pack(">I", 1)
        sendData += data
        sendData = struct.pack(">I", len(sendData) + 4) + sendData
        return bytes(sendData)

    @staticmethod
    def __unpack(data: bytes) -> list[Any]:
        """
        解包数据
        """
        ret: list[dict[str, Any]] = []
        offset = 0
        header = struct.unpack(">IHHII", data[:16])
        if header[2] == LiveDanmaku.PROTOCOL_VERSION_BROTLI_JSON:
            realData = brotli_decompress(data[16:])
        else:
            realData = data

        if (
            header[2] == LiveDanmaku.PROTOCOL_VERSION_HEARTBEAT
            and header[3] == LiveDanmaku.DATAPACK_TYPE_HEARTBEAT_RESPONSE
        ):
            realData = realData[16:]
            # 心跳包协议特殊处理
            recvData: dict[str, Any] = {
                "protocol_version": header[2],
                "datapack_type": header[3],
                "data": {"view": struct.unpack(">I", realData[0:4])[0]},
            }
            ret.append(recvData)
            return ret

        while offset < len(realData):
            header = struct.unpack(">IHHII", realData[offset : offset + 16])
            length = header[0]
            recvData = {
                "protocol_version": header[2],
                "datapack_type": header[3],
                "data": None,
            }
            chunkData = realData[(offset + 16) : (offset + length)]
            if header[2] == 0:
                recvData["data"] = json.loads(chunkData.decode())
            elif header[2] == 2:
                recvData["data"] = json.loads(chunkData.decode())
            elif header[2] == 1:
                if header[3] == LiveDanmaku.DATAPACK_TYPE_HEARTBEAT_RESPONSE:
                    recvData["data"] = {"view": struct.unpack(">I", chunkData)[0]}
                elif header[3] == LiveDanmaku.DATAPACK_TYPE_VERIFY_SUCCESS_RESPONSE:
                    recvData["data"] = json.loads(chunkData.decode())
            ret.append(recvData)
            offset += length
        return ret
