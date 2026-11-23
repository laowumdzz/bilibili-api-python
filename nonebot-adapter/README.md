# bilibili-api-python-nonebot

`bilibili-api-python` 的 NoneBot 直播适配器，作为**独立可选发行包**交付：

- 基础包 `bilibili-api-python` **不包含**适配器代码，也不安装 `nonebot2` / `betterproto`；
- 只有显式安装本发行包，才会获得 `nonebot.adapters.bilibili_live`。

## 安装

先安装基础包，再安装本适配器包（本包依赖基础包且版本必须一致）：

```bash
# 1. 基础包（git）
pip install git+https://github.com/laowumdzz/bilibili-api-python.git@main

# 2. 适配器（同仓库子项目）
pip install "bilibili-api-python-nonebot @ git+https://github.com/laowumdzz/bilibili-api-python.git@main#subdirectory=nonebot-adapter"
```

从 GitHub Releases 构建产物安装时，把两个 wheel 放在同一条命令里安装即可：

```bash
pip install ./bilibili_api_python-<版本>-py3-none-any.whl \
            ./bilibili_api_python_nonebot-<版本>-py3-none-any.whl
```

`nonebot2>=2.5.0` 与 `betterproto>=1.2.5,<2` 由本包声明并自动安装。

## 版本

本包版本由 `setup.py` 从基础包的 `BILIBILI_API_VERSION` 派生，发布时与基础包
保持同一版本号；不单独维护版本，也不发布到 PyPI。

## 许可

GPL-3.0-or-later。融合自 `nonebot-adapter-bilibili-live` 0.2.6（MIT）部分的
归属与许可全文见仓库根 `THIRD_PARTY_NOTICES.md`。
