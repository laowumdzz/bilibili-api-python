"""校验基础包与 NoneBot 适配器独立发行包的安装边界。

构建基础包 wheel/sdist 与适配器 wheel 后断言：

- 基础包 `bilibili-api-python` 不包含任何适配器文件（wheel 与 sdist），也不声明
  `nonebot2` / `betterproto` 依赖或 `nonebot` extra；
- 适配器包 `bilibili-api-python-nonebot` 只包含 `nonebot.adapters.bilibili_live`
  及其子包，版本与基础包一致，并精确依赖同版本基础包。

该脚本由 `scripts/lint.py` 调用；任何一条不满足即以非零状态退出。
"""

from __future__ import annotations

import ast
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_PACKAGE = "bilibili-api-python"
ADDON_PACKAGE = "bilibili-api-python-nonebot"


def read_base_version() -> str:
    """读取基础包版本号。

    Returns:
        str: `BILIBILI_API_VERSION` 的字面值。
    """
    source = (REPO_ROOT / "bilibili_api" / "__init__.py").read_text(encoding="utf-8")
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(
            getattr(target, "id", "") == "BILIBILI_API_VERSION" for target in node.targets
        ):
            return str(ast.literal_eval(node.value))
    raise RuntimeError("未找到 BILIBILI_API_VERSION")


def build_wheel(package: str, out_dir: Path) -> Path:
    """构建指定 workspace 成员 wheel，返回产物路径。

    Args:
        package: 发行包名称。
        out_dir: 输出目录。

    Returns:
        Path: wheel 路径。
    """
    result = subprocess.run(
        ["uv", "build", "--wheel", "--package", package, "--out-dir", str(out_dir)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        errors="replace",
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)
        raise RuntimeError(f"{package} wheel 构建失败")
    normalized = package.replace("-", "_")
    wheels = sorted(out_dir.glob(f"{normalized}-*.whl"))
    if len(wheels) != 1:
        raise RuntimeError(f"{package} wheel 产物数量异常：{wheels}")
    return wheels[0]


def build_sdist(package: str, out_dir: Path) -> Path:
    """构建指定 workspace 成员 sdist，返回产物路径。

    Args:
        package: 发行包名称。
        out_dir: 输出目录。

    Returns:
        Path: sdist 路径。
    """
    result = subprocess.run(
        ["uv", "build", "--sdist", "--package", package, "--out-dir", str(out_dir)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        errors="replace",
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)
        raise RuntimeError(f"{package} sdist 构建失败")
    normalized = package.replace("-", "_")
    sdists = sorted(out_dir.glob(f"{normalized}-*.tar.gz"))
    if len(sdists) != 1:
        raise RuntimeError(f"{package} sdist 产物数量异常：{sdists}")
    return sdists[0]


def read_metadata(zf: zipfile.ZipFile) -> str:
    """读取 wheel 的 METADATA 文本。

    Args:
        zf: wheel 压缩包。

    Returns:
        str: METADATA 内容。
    """
    metadata = next(name for name in zf.namelist() if name.endswith(".dist-info/METADATA"))
    return zf.read(metadata).decode("utf-8")


def main() -> int:
    """执行打包边界校验。

    Returns:
        int: 0 表示全部通过，1 表示存在违规。
    """
    version = read_base_version()
    errors: list[str] = []

    # setuptools 会复用 build/lib；清理避免已移出 packages 的旧文件残留在 wheel 中。
    for build_dir in (REPO_ROOT / "build", REPO_ROOT / "nonebot-adapter" / "build"):
        shutil.rmtree(build_dir, ignore_errors=True)

    with tempfile.TemporaryDirectory(prefix="bili-packaging-") as raw_tmp:
        out_dir = Path(raw_tmp)
        base_wheel = build_wheel(BASE_PACKAGE, out_dir)
        base_sdist = build_sdist(BASE_PACKAGE, out_dir)
        addon_wheel = build_wheel(ADDON_PACKAGE, out_dir)

        with tarfile.open(base_sdist) as tf:
            sdist_names = tf.getnames()
            sdist_adapter = [
                name
                for name in sdist_names
                if "nonebot-adapter/" in name or "bilibili_api/nonebot/" in name or name.endswith("NoneBotClient.py")
            ]
            if sdist_adapter:
                errors.append(f"基础包 sdist 包含适配器源码：{sdist_adapter[:5]}")

        with zipfile.ZipFile(base_wheel) as zf:
            names = zf.namelist()
            metadata = read_metadata(zf)
            requirements = [line for line in metadata.splitlines() if line.startswith("Requires-Dist:")]
            extras = [line for line in metadata.splitlines() if line.startswith("Provides-Extra:")]
            if "bilibili_api/__init__.py" not in names:
                errors.append("基础包缺少 bilibili_api/__init__.py")
            if "bilibili_api/clients/NoneBotClient.py" in names:
                errors.append("基础包包含 NoneBot 驱动桥接 NoneBotClient.py")
            adapter_files = [name for name in names if name.startswith(("bilibili_api/nonebot/", "nonebot/"))]
            if adapter_files:
                errors.append(f"基础包包含适配器文件：{adapter_files[:5]}")
            if any("nonebot2" in line or "betterproto" in line for line in requirements):
                errors.append("基础包 METADATA 声明了 NoneBot 适配器依赖")
            if any("nonebot" in line for line in extras):
                errors.append("基础包仍声明 nonebot extra")
            if f"Version: {version}" not in metadata.splitlines():
                errors.append(f"基础包版本与 BILIBILI_API_VERSION 不一致（期望 {version}）")

        with zipfile.ZipFile(addon_wheel) as zf:
            names = zf.namelist()
            metadata = read_metadata(zf)
            requirements = [line for line in metadata.splitlines() if line.startswith("Requires-Dist:")]
            required = [
                "nonebot/adapters/bilibili_live/__init__.py",
                "nonebot/adapters/bilibili_live/NoneBotClient.py",
                "nonebot/adapters/bilibili_live/event.py",
                "nonebot/adapters/bilibili_live/models/__init__.py",
                "nonebot/adapters/bilibili_live/pb/__init__.py",
            ]
            for name in required:
                if name not in names:
                    errors.append(f"适配器 wheel 缺少 {name}")
            if "nonebot/__init__.py" in names:
                errors.append("适配器 wheel 不得自带 nonebot/__init__.py")
            unexpected = [name for name in names if name.startswith("bilibili_api/")]
            if unexpected:
                errors.append(f"适配器 wheel 不应写入基础包命名空间：{unexpected[:5]}")
            if f"Version: {version}" not in metadata.splitlines():
                errors.append(f"适配器版本与基础包不一致（期望 {version}）")
            joined = "\n".join(requirements)
            for requirement in (f"bilibili-api-python=={version}", "nonebot2>=2.5.0", "betterproto"):
                if requirement not in joined:
                    errors.append(f"适配器 METADATA 缺少依赖：{requirement}")

    if errors:
        print("打包边界校验失败：")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(f"打包边界校验通过：基础包不含适配器，适配器包版本 {version} 且依赖同版本基础包。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
