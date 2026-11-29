# PyInstaller 为可选依赖（仅打包钩子使用），未安装时不影响库本体，故抑制源码解析检查
from PyInstaller.utils.hooks import (  # pyright: ignore[reportMissingModuleSource]
    collect_data_files,
    collect_submodules,
)

datas: list[tuple[str, str]] = collect_data_files("bilibili_api")
# 包内功能子模块为惰性导入（PEP 562），静态分析无法追踪，需显式收集全部子模块
hiddenimports: list[str] = collect_submodules("bilibili_api")
