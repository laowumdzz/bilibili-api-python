# Requires Python 3.10+

import importlib
import inspect
import json
import logging
import os
import re
import subprocess
import sys

sys.path.append(os.path.join(os.path.abspath(os.path.dirname(__file__)), ".."))

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("doc_gen")

# doc_gen 的公开符号清单来自 mypy 的 JSON 缓存；mypy 1.19+ 已改为 SQLite 缓存，
# 需用 1.18.x 生成。stubgen 既生成 .doc_cache/，也会写入 doc_gen 所需的
# .mypy_cache/<Python 版本>/bilibili_api/*.data.json（普通 mypy check 不写根包条目）。
MYPY_CACHE_PACKAGE_DIR = os.path.join(
    ".mypy_cache", f"{sys.version_info.major}.{sys.version_info.minor}", "bilibili_api"
)
# 缓存存在也要重跑 stubgen：否则新增公开符号不会进入本次生成的符号清单。
try:
    subprocess.run(
        ["stubgen", "bilibili_api", "-o", ".doc_cache/", "--include-docstrings"],
        check=False,
    )
except FileNotFoundError:
    logger.warning("未找到 stubgen，跳过 mypy 缓存刷新；本次生成使用现有缓存（可能遗漏新增公开符号）。")
if not os.path.isfile(os.path.join(MYPY_CACHE_PACKAGE_DIR, "__init__.data.json")):
    logger.error(
        '找不到 mypy 缓存 %s。请先运行：uv run --with "mypy==1.18.2" python scripts/doc_gen.py'
        "（由 stubgen 生成 JSON 缓存；mypy 1.19+ 的缓存格式与 doc_gen 不兼容）",
        MYPY_CACHE_PACKAGE_DIR,
    )
    sys.exit(1)

all_funcs = []
funcs = []

ignored_classes = [
    "AnchorNode",
    "ArticleCardNode",
    "BangumiCardNode",
    "BlockquoteNode",
    "BoldNode",
    "CodeNode",
    "ColorNode",
    "ComicCardNode",
    "DelNode",
    "FontSizeNode",
    "HeadingNode",
    "ImageNode",
    "ItalicNode",
    "LatexNode",
    "LiNode",
    "LiveCardNode",
    "MusicCardNode",
    "Node",
    "OlNode",
    "ParagraphNode",
    "SeparatorNode",
    "ShopCardNode",
    "TextNode",
    "UlNode",
    "UnderlineNode",
    "VideoCardNode",
    "node_info",
    "ServerThreadModel",
    "Datapack",
]

ignored_funcs = [
    "export_ass_from_json",
    "export_ass_from_srt",
    "export_ass_from_xml",
    "json2srt",
    "app_signature",
    "encrypt",
    "id_",
    "photo",
    "is_destroy",
    "login_key",
    "make_qrcode",
    "parse_credential_url",
    "parse_tv_resp",
    "photo",
    "qrcode_image",
    "update_qrcode_data",
    "update_tv_qrcode_data",
    "verify_tv_login_status",
    "generate_clickPosition",
    "BAD_FOR_YOUNGS",
    "CANNOT_CHARGE",
    "CLICKBAIT",
    "COVID_RUMORS",
    "GAMBLED_SCAMS",
    "ILLEGAL",
    "LEAD_WAR",
    "OTHER",
    "PERSONAL_ATTACK",
    "POLITICAL_RUMORS",
    "PRON",
    "SOCIAL_RUMORS",
    "UNREAL_EVENT",
    "VIOLENT",
    "VULGAR",
    "set_aid_e",
    "set_bvid_e",
    "get_geetest",
    "get_safecenter_geetest",
    "login_with_key",
    "parse_online_rank_v3",
    "parse_interact_word_v2",
    "parse_user_info",
]

ignored_vars = [
    "API",
    "API_USER",
    "API_video",
    "countries_list",
    "cheese_video_meta_cache",
    "fes_id",
    "credential",
    "API_rank",
    "DATAPACK_TYPE_HEARTBEAT",
    "DATAPACK_TYPE_HEARTBEAT_RESPONSE",
    "DATAPACK_TYPE_NOTICE",
    "DATAPACK_TYPE_VERIFY",
    "DATAPACK_TYPE_VERIFY_SUCCESS_RESPONSE",
    "PROTOCOL_VERSION_BROTLI_JSON",
    "PROTOCOL_VERSION_HEARTBEAT",
    "PROTOCOL_VERSION_RAW_JSON",
    "STATUS_CLOSED",
    "STATUS_CLOSING",
    "STATUS_CONNECTING",
    "STATUS_ERROR",
    "STATUS_ESTABLISHED",
    "STATUS_INIT",
    "err_reason",
    "logger",
    "max_retry",
    "retry_after",
    "room_display_id",
    "app_signature",
    "captcha_key",
    "check_url",
    "geetest_result",
    "tmp_token",
    "yarl_url",
    "captcha_id",
    "API_audio",
    "API_ARTICLE",
    "handler",
    "logger",
    "LINES_INFO",
    "watch_room_bangumi_cache",
]


def parse(data: dict, indent: int = 0, root: bool = False):
    if data.get("cross_ref") and not root:
        return
    elif data.get("cross_ref"):
        # 单段引用（如标准库模块 importlib）无法按“模块.成员”解析，直接跳过。
        if "." not in data["cross_ref"]:
            return
        file = "/".join(data["cross_ref"].split(".")[:-1])
        jsons = json.load(
            open(
                os.path.join(".mypy_cache", f"{sys.version_info.major}.{sys.version_info.minor}")
                + "/"
                + file
                + ".data.json"
            )
        )
        parse(jsons["names"][data["cross_ref"].split(".")[-1]], indent, root=True)
        return
    if data["node"][".class"] == "TypeInfo":
        if data["node"]["defn"]["name"] in ignored_classes:
            return
        if not data["node"]["defn"]["name"].startswith("Request"):
            funcs.append(
                [
                    data["node"]["defn"]["name"],
                    data["node"]["defn"]["fullname"],
                    "class",
                    data["node"]["bases"][0],
                    indent,
                ]
            )
            if data["node"]["metadata"].get("dataclass"):
                funcs[-1][3] = "@dataclasses.dataclass"
    elif data["node"][".class"] == "FuncDef":
        if data["node"]["name"] in ignored_funcs:
            return
        funcs.append(
            [
                data["node"]["name"],
                data["node"]["fullname"],
                "async def" if "is_coroutine" in data["node"]["flags"] else "def",
                "",
                indent,
            ]
        )
    elif data["node"][".class"] == "Decorator" and "is_static" in data["node"]["func"]["flags"]:
        funcs.append(
            [
                data["node"]["func"]["name"],
                data["node"]["func"]["fullname"],
                ("async def" if "is_coroutine" in data["node"]["func"]["flags"] else "def"),
                "@staticmethod",
                indent,
            ]
        )
    elif data["node"][".class"] == "Decorator" and data["node"].get("is_overload") is not True:
        # 非静态 Decorator 节点（@override / @property 等）：mypy 缓存不保留装饰器名
        # （decorators 序列化为空），无法按装饰器分派；统一按普通方法生成文档章节。
        # @override（typing_extensions.override，恒等函数）标的方法仍是类自有实现，
        # 其 docstring 必须保留；@property 此前被本分支遗漏，现一并补全（特性 014 B5）。
        funcs.append(
            [
                data["node"]["func"]["name"],
                data["node"]["func"]["fullname"],
                ("async def" if "is_coroutine" in data["node"]["func"]["flags"] else "def"),
                "",
                indent,
            ]
        )
    elif data["node"][".class"] == "Var" and "is_suppressed_import" not in data["node"]["flags"]:
        if data["node"]["name"] in ignored_vars:
            return
        if indent != 1:
            return
        funcs.append(
            (
                data["node"]["name"],
                data["node"]["fullname"],
                "const",
                "",
                indent,
            )
        )
    else:
        return
    if "names" not in data["node"]:
        return
    if data["node"]["bases"][0] == "enum.Enum":
        return
    for key in data["node"]["names"].keys():
        if (not str(key).startswith("_") and key != ".class") or str(key) == "__init__":
            parse(data["node"]["names"][key], indent + 1)


def _origin_is_private(cross_ref: str) -> bool:
    """判断 cross_ref 的定义源是否位于私有（下划线前缀）模块。

    Args:
        cross_ref (str): mypy 缓存中的跨模块引用，如 "bilibili_api._video_download.VideoQuality"

    Returns:
        bool: 定义源的模块路径中任一层级为下划线前缀私有模块时返回 True。
    """
    parts = cross_ref.split(".")
    # 去掉包名（bilibili_api）与末尾符号名，中间为模块路径各层级。
    return any(part.startswith("_") for part in parts[1:-1])


modules = os.listdir(MYPY_CACHE_PACKAGE_DIR)
modules.sort()
for module in modules:
    if module.find("settings") != -1:
        continue
    if module.find("data.json") != -1 and module != "__init__.data.json":
        funcs = []
        data = json.load(
            open(
                os.path.join(
                    ".mypy_cache",
                    f"{sys.version_info.major}.{sys.version_info.minor}",
                    "bilibili_api",
                    module,
                )
            )
        )
        module_name = module[: -len(".data.json")]
        funcs.append((module_name, "bilibili_api." + module_name, "MODULE", 1))
        try:
            module_all = set(getattr(importlib.import_module(f"bilibili_api.{module_name}"), "__all__", None) or [])
        except Exception:
            module_all = set()
        for key in data["names"].keys():
            if key != ".class" and not key.startswith("_"):
                node = data["names"][key]
                if node.get("cross_ref") and key in module_all and _origin_is_private(node["cross_ref"]):
                    # 私有模块定义、经本模块 __all__ re-export 的公开符号：
                    # 私有模块本身不生成文档，故在其文档归属模块（re-export 所在模块）生成章节。
                    parse(node, 2, root=True)
                else:
                    parse(node, 2)
        all_funcs.append(funcs)

funcs = []
funcs.append(("bilibili_api", "bilibili_api", "MODULE", 1))
data = json.load(
    open(
        os.path.join(
            ".mypy_cache",
            f"{sys.version_info.major}.{sys.version_info.minor}",
            "bilibili_api",
            "__init__.data.json",
        )
    )
)
for key in data["names"].keys():
    if key != ".class" and not key.startswith("_"):
        if os.path.exists(
            os.path.join(
                ".mypy_cache",
                f"{sys.version_info.major}.{sys.version_info.minor}",
                "bilibili_api",
                key + ".data.json",
            )
        ):
            continue
        if key == "request_log":
            funcs.append(("request_log", "bilibili_api.request_log", "var", "AsyncEvent", 2))
            parse(
                json.load(
                    open(
                        os.path.join(
                            ".mypy_cache",
                            f"{sys.version_info.major}.{sys.version_info.minor}",
                            "bilibili_api",
                            "utils",
                            "_log.data.json",
                        )
                    )
                )["names"]["RequestLog"],
                2,
                root=True,
            )
        elif key == "request_settings":
            funcs.append(("request_settings", "bilibili_api.request_settings", "var", "builtins.object", 2))
            parse(
                json.load(
                    open(
                        os.path.join(
                            ".mypy_cache",
                            f"{sys.version_info.major}.{sys.version_info.minor}",
                            "bilibili_api",
                            "utils",
                            "_types.data.json",
                        )
                    )
                )["names"]["RequestSettings"],
                2,
                root=True,
            )
        elif key == "HEADERS":
            funcs.append(("HEADERS", "bilibili_api.HEADERS", "var", "builtins.object", 2))
        else:
            parse(data["names"][key], 2, root=True)
all_funcs.append(funcs)


def parse_docstring(doc: str):
    if not doc:
        doc = ""
    doc = doc.replace("    ", "")
    doc = doc.lstrip("\n")
    info = ""
    table = []
    ret = ""
    note = ""
    state = 0
    for line in doc.split("\n"):
        if line.startswith("Attribute") or line.startswith("Args"):
            state = 1
        elif line.startswith("Return"):
            state = 2
        else:
            if state == 0:
                info += line + "\n"
            elif state == 1:
                if line == "":
                    continue
                arginfo = line.split(":")[1].lstrip()
                argname = line.split("(")[0].rstrip()
                argtype = line[len(argname) : len(line.split(":")[0])]
                argtype = argtype.lstrip(" ").rstrip(" ")[1:-1]
                argtype = (
                    argtype.replace("(", "[")
                    .replace(")", "]")
                    .replace("tuple", "Tuple")
                    .replace("list", "List")
                    .replace("dict", "Dict")
                    .replace("union", "Union")
                    .replace("|", "\\|")
                )
                # print(line)
                # assert argtype != ""
                table.append((argname, argtype, arginfo))
            elif state == 2:
                ret += line + "\n"
                state = 3
            else:
                note += line + "\n"
    if ret.replace(" ", "").replace("\n", "") != "":
        rettype = ret.split(":")[0]
        retdesc = "".join(ret.split(":")[1:])
        # print(ret.split(":"))
        # assert retdesc != ""
        ret = f"**Returns:** `{rettype}`: {retdesc}"
    else:
        ret = ""
    mdstring = f"{info}\n"
    if table != []:
        mdstring += "| name | type | description |\n| - | - | - |\n"
        for arg in table:
            mdstring += f"| `{arg[0]}` | `{arg[1]}` | {arg[2]} |\n"
    mdstring += f"\n{ret}\n{note}\n\n"
    return mdstring


def parse_docstring1(doc: str):
    if not doc:
        doc = ""
    doc = doc.replace("    ", "")
    doc = doc.lstrip("\n")
    info = ""
    table = []
    state = 0
    for line in doc.split("\n"):
        if line.startswith("Attribute") or line.startswith("Args"):
            state = 1
        else:
            if state == 0:
                info += line + "\n"
            elif state == 1:
                if line == "":
                    continue
                if line.find(":") == -1:
                    state = 0
                    info += line + "\n"
                    continue
                arginfo = line.split(":")[1].lstrip()
                argname = line.split("(")[0].rstrip()
                argtype = line[len(argname) : len(line.split(":")[0])]
                argtype = argtype.lstrip(" ").rstrip(" ")[1:-1]
                argtype = (
                    argtype.replace("(", "[")
                    .replace(")", "]")
                    .replace("tuple", "Tuple")
                    .replace("list", "List")
                    .replace("dict", "Dict")
                    .replace("union", "Union")
                    .replace("|", "\\|")
                )
                # print(line)
                # assert argtype != ""
                table.append((argname, argtype, arginfo))
    mdstring = f"{info}\n"
    if table != []:
        mdstring += "| name | type | description |\n| - | - | - |\n"
        for arg in table:
            mdstring += f"| `{arg[0]}` | `{arg[1]}` | {arg[2]} |\n"
    mdstring += "\n\n"
    return mdstring


import bilibili_api  # _symbol_doc 逐级 getattr 取符号 docstring，不可删除


def _symbol_doc(qualname: str) -> str | None:
    """按限定名（如 bilibili_api.video.Video）逐级 getattr 取 docstring。

    替代 eval 动态求值：符号名来自 .mypy_cache 缓存清单，
    走属性访问可在缓存被篡改时也不会把符号名当代码执行。

    返回前复现 CPython 3.13+ 编译器的 docstring 归一化（去公共缩进 +
    tab 展开，经 inspect.cleandoc 等价实现，首尾换行保持编译期形态）。
    ≤3.12 的 ``__doc__`` 保留源缩进原文，不归一化时同一 docstring 在
    3.10（CI 矩阵）与 3.13+（本地生成）会渲染出不同文档，漂移校验
    跨版本不可比；3.13+ 上本变换为恒等。
    """
    parts = qualname.split(".")
    if parts[0] == "bilibili_api":
        parts = parts[1:]
    obj: object = bilibili_api
    for part in parts:
        obj = getattr(obj, part)
    doc = obj.__doc__
    if not doc:
        return doc
    return "\n" + inspect.cleandoc(doc) + "\n"


# _video_* / _live_danmaku 为本仓库内部私有模块，不单独生成文档；
# 其经公开模块 __all__ re-export 的符号已在 re-export 所在模块的文档中生成章节（见收集阶段的 root=True 解析）。
for module in all_funcs:
    if module[0][0] in [
        "_pyinstaller",
        "tools",
        "exceptions",
        "clients",
        "_video_appeal",
        "_video_download",
        "_video_monitor",
        "_live_danmaku",
    ]:
        continue
    # 模块名来自 .mypy_cache 目录清单，拼接输出路径前先白名单校验，防缓存被篡改时写出 docs/modules/ 之外
    if not re.fullmatch(r"[A-Za-z0-9_.]+", module[0][0]):
        raise ValueError(f"非法模块名，拒绝生成文档: {module[0][0]!r}")
    docs_dir = "./docs/modules/" + module[0][0] + ".md"
    # 显式 pin UTF-8：docsify 站点声明 charset=UTF-8，且编码不随运行环境 locale 变化
    # 才能保证 doc_gen 输出确定性（漂移校验依赖）。行尾显式写 CRLF，与 .gitattributes
    # 的 *.md text eol=crlf 全平台检出形态字节一致——默认换行转换在 Linux 上写 LF，
    # 会使 CI 端漂移校验对全部文件误报；入库时行尾经 text 属性归一化为 LF
    # 模块名已经白名单校验，输出固定落在 docs/modules/ 下
    # mimosa-ignore
    file = open(docs_dir, "w+", encoding="utf-8", newline="\r\n")
    logger.info("BEGIN %s", module[0][0])
    if module[0][0] != "bilibili_api":
        file.write(
            f"# Module {module[0][0]}.py\n\n{_symbol_doc(module[0][1])}\n\n``` python\nfrom bilibili_api import {module[0][0]}\n```\n\n"
        )
    else:
        file.write(
            f"# Module bilibili_api\n\n{_symbol_doc(module[0][1])}\n\n``` python\nfrom bilibili_api import ...\n```\n\n"
        )
    logger.info("GENERATING TOC")
    last_data_class = -114514
    for idx, func in enumerate(module[1:]):
        if idx == last_data_class + 1:
            # don't show __init__ of dataclass and ApiException
            continue
        if func[3] == "@dataclasses.dataclass" or func[1].count("exceptions") == 1 or func[0].startswith("request_"):
            last_data_class = idx
        escaped_name = func[0].replace("_", "\\_")
        var_suffix = "" if func[2] == "var" else "()"
        anchor_kind = func[2].replace(" ", "-")
        file.write("  " * (func[4] - 2) + f"- [{func[2]} {escaped_name}{var_suffix}](#{anchor_kind}-{escaped_name})\n")
    file.write("\n")
    last_data_class = -114514
    for idx, func in enumerate(module[1:]):
        if idx == last_data_class + 1:
            # don't show __init__ of dataclass and ApiException
            continue
        if func[1].count("exceptions") == 1:
            func[1] = ".".join(func[1].split(".")[:2] + func[1].split(".")[3:])
        logger.info("PROCESS %s", func[1])
        if func[4] == 2:
            file.write("---\n\n")
        if func[3].startswith("@"):
            file.write(f"**{func[3]}** \n\n")
        if func[3] == "@dataclasses.dataclass" or func[1].count("exceptions") == 1 or func[0].startswith("request_"):
            last_data_class = idx
        if func[0] == "__init__":
            func[0] = "\\_\\_init\\_\\_"
        var_suffix = "" if func[2] == "var" else "()"
        file.write("#" * func[4] + f" {func[2]} {func[0]}{var_suffix}\n\n")
        if func[0] == "HEADERS":
            continue
        if func[2] == "class" or func[2] == "var":
            if not func[3].startswith("@") and func[3] != "builtins.object":
                file.write(f"**Extend: {func[3]}**\n\n")
            if func[0] in ["request_log", "BiliAPIClient"]:
                doc = _symbol_doc(func[1])
                for line in doc.split("\n"):
                    file.write(line + "\n")
                file.write("\n\n")
            else:
                file.write(parse_docstring1(_symbol_doc(func[1])))
        else:
            if func[0] == "\\_\\_init\\_\\_":
                file.write(parse_docstring1(_symbol_doc(func[1])))
            else:
                file.write(parse_docstring(_symbol_doc(func[1])))
    file.close()
    logger.info("DONE %s", docs_dir)
