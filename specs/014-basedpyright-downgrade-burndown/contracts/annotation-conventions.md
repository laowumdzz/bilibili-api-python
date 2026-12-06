# Contract: 类型注解约定（本特性期间及之后的写法口径）

**Feature**: 014-basedpyright-downgrade-burndown | **Kind**: 编码约定契约

本约定是 spec FR-005（修复手段边界）与 FR-008（兼容性）在"怎么写注解"
层面的落地，适用于本特性的全部改动，并在特性完成后作为常驻约定。依据见
[research.md](../research.md) R2、R3、R5、R6、R13、R14。

## 1. `Any` 的使用范围

`Any` ONLY 允许用于承接**开放结构的 JSON 数据**：

| 允许 | 示例 |
|---|---|
| B 站接口元信息 | `def get_api(field: str, *args: Any) -> dict[str, Any]` |
| 请求参数与请求体 | `def update_params(self, **kwargs: Any) -> "Api"` |
| 响应载荷 | `-> dict[str, Any]`、`-> list[Any]` |
| `json.loads()` 的结果、事件回调收到的载荷 | `data: Any` |

MUST NOT：以 `Any` 注解替代可写明的库自有类型（`Credential`、`Picture`、
枚举、`int` / `str` 等）；`cast(Any, …)`；用 `Any` 规避其余规则的诊断。

判定顺序：能写出库自有类型 → 写明；元素类型是 B 站返回的开放数据 →
`Any`；两者都不是（如回调签名占位）→ 按第 6 节逐处忽略入账。

存量显式 `Any`（基础包 83 处、适配器 82 处）不在清零范围；改动到所在行
时 MUST 顺带对齐本约定。

## 2. 容器类型参数

裸泛型（`dict`、`list`、`set`、`tuple`、`Callable` 等）MUST 补全类型参数：

| 裸写法 | 口径 |
|---|---|
| `dict`（JSON 对象） | `dict[str, Any]` |
| `list`（JSON 数组） | `list[Any]`；元素类型可写明时写明（如 `list[str]`） |
| `tuple` | `tuple[Any, ...]`；定长元组写明各成员类型 |
| `Callable` | 从 `collections.abc` 导入（ruff UP035）；能写明签名时写明 |
| `asyncio.Task` / `asyncio.Future` | 按结果类型参数化（如 `asyncio.Task[None]`） |

`Any` / `cast` / `ClassVar` 等一律经 `from typing import …` 导入，沿用仓库
既有风格（56 个文件均为该写法，无 `import typing` 先例）；批量改写 MUST NOT
引入 `import typing` + `typing.Any` 写法。

## 3. `cast` 仅限有依据的收窄

- `cast` ONLY 用于类型已在别处得到保证的收窄，典型是解码出口处对客户端
  返回的 `object` 收窄一次、或对无类型依赖的返回值收窄。
- 每处 `cast` MUST 附依据注释，并登记入抑制与收窄账本。
- MUST NOT 以批量 `cast` 作为通用消音手段。
- 联合类型间的收窄用 `isinstance`；确需 `cast` 且类型不完全重叠时，先转
  `object` 再 `cast`（`reportInvalidCast` 的提示写法）。

## 4. `@override`

- 统一 `from typing_extensions import override`（在全部受支持版本上可用；
  `typing.override` 自 3.12 才有，本地同名垫片不被检查器认可）。
- 依赖声明：基础包 `pyproject.toml` 声明 `typing-extensions>=4.6.0`；
  适配器因直接导入而同步声明。版本下限依据：4.4.0 / 4.5.0 在 Python 3.12
  上导入即崩溃，4.6.0 起可导入且带 `override`。
- 该声明属"已在传递依赖中的库的声明补全"，MUST 独立提交并记入变更记录
  （规格 FR-013、SC-009）。

## 5. 类层注解（按类的种类区分）

补 `reportUnannotatedClassAttribute` / `reportUninitializedInstanceVariable`
之前 MUST 确认类的种类——这两类构造在运行时读取 `__annotations__`：

| 类的种类 | 写法 | 原因 |
|---|---|---|
| 普通类 | `attr: int = 0` / `attr: int`（仅注解不赋值） | 注解语句不创建类属性，零运行时变化 |
| `@dataclass` | 类常量写作 `attr: ClassVar[int] = 0` | 裸注解会被当作字段，改变 `__init__` 签名与相等语义 |
| pydantic `BaseModel` | 注解即字段定义；改动 MUST 有离线测试证明校验与实例化行为不变 | 注解直接参与运行时校验 |

禁止以 `@final` 装饰类来消除诊断（阻止下游继承，属破坏性变更）。

## 6. 无类型信息的第三方库

`brotli`、`qrcode_terminal`、`apscheduler` 无 `py.typed` 也无存根包：

- 导入行：`# pyright: ignore[reportMissingTypeStubs]` + 一行理由，入账
  （类别 `third-party`）。
- 使用点：引入带返回类型的最小包装（必要时配最小 `Protocol` 加单点
  `cast`），避免未知类型向调用方扩散。
- 可选依赖（PyQt6、fastapi）已进入开发依赖组，MUST NOT 对其导入使用忽略
  注记。

## 7. 忽略注记

- 唯一形态：`# pyright: ignore[规则, …]` + 理由注释。收编完成后
  `# type: ignore` 不再有任何效果。
- 仅用于两类站点：启动时即存在、经确认属有意设计且真修会改变运行时行为
  或公共接口的站点（`design`）；经确认的第三方类型信息缺失或工具限制
  站点（`third-party`）。
- MUST NOT 用于修复过程中新出现的诊断；MUST NOT 扩大既有注记的规则集合。

## 8. Python 3.10 兼容

允许：`X | Y` 注解、`collections.abc.Callable`、`typing.ClassVar`、
`typing_extensions.override`、`ParamSpec` / `TypeVar`（`typing`）。
MUST NOT 使用 3.11+ 独有特性（`typing.Self`、`typing.Never`、`typing.override`
须改经 `typing_extensions` 或避免）。

## 9. 实现期工具注意事项

- AST 的 `col_offset` / `end_col_offset` 是 **UTF-8 字节偏移**；本仓库大量
  签名行在注解前含中文字符串字面量，脚本改写 MUST 按字节切片。
- `import typing` 之类的补导入 MUST 放在模块文档字符串与
  `from __future__ import annotations` 之后，否则 future 导入失效、全文件
  类型语义改变。
