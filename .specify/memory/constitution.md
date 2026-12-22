# bilibili-api-python Constitution

<!-- Sync Impact Report
- Version change: 1.5.2 → 1.5.3
- 定级 PATCH：仅与仓库现状作事实性同步，未新增原则或章节，未放宽任何
  仍适用的约束（先例：v1.5.2 条款随约束对象消失而清理）。
- Modified principles / sections:
  - II. 声明式 API 定义：Rationale 接口数量 900+ → 800+
    （`data/api/*.json` 现有 835 条，与 README 徽章"API 数量 800+"一致）
  - III. 质量门禁：「重跑实测」点名 `scripts/type_gate_audit.py` 为测量
    工具（义务不变，仅使条款可验证）
  - 开发工作流 §1：过渡条款「`dev` 远端分支建立前」改述为「远端 `dev`
    已建立」（`origin/dev` 已存在；AGENTS.md 已于 41fef55 同步）。原
    「建立前外部贡献先通过 Issue 沟通」为限期条款，随前提成就而失效；
    如需保留为长期规则，请在评审时提出。
- Added sections: 无
- Removed sections: 无
- Follow-up TODOs:
  - README.md:222 仍写「dev 分支建立前，可先通过 Issue 沟通」，与本节
    改述后不一致，需单独 `docs:` 提交同步（本命令不改 README）
  - 远端 `main` 尚未启用分支保护（Governance 既有 SHOULD，文本未改）
（本报告为修订评审临时材料，提交前 MUST 移除。）
-->

## Core Principles

### I. 异步优先（Async-First Library）

本项目是纯异步 Python 库，不是 CLI 应用或服务。

- 所有 API 调用函数 MUST 为 `async def`；同步执行辅助仅允许通过
  `utils/sync.py` 的 `sync()` 函数提供（调用式包装，非装饰器）。
- 库代码中 MUST NOT 出现 `asyncio.run()`——事件循环由调用方负责启动。
- 异步路径中 MUST NOT 使用同步阻塞操作（`time.sleep`、`requests.get` 等）。
- HTTP 访问 MUST 经由 `BiliAPIClient` 抽象层；内置客户端集合为 `aiohttp`
  与 `httpx`，按 `aiohttp > httpx` 优先级自动选择。移除内置客户端或调整
  选择优先级 MUST 按破坏性变更流程处理；新增内置客户端 MUST 同步更新依赖
  声明、README 与测试。
- 用户自定义客户端 MUST 经 `utils/_session.py` 的 `register_client()` 注册；
  MUST NOT 绕过抽象层直接依赖具体客户端。

Rationale：统一的事件模型与客户端抽象是多客户端支持和下游易用性的根基。

### II. 声明式 API 定义（Declarative API Definitions）

API 元信息（URL、HTTP 方法、参数、是否需要登录）MUST 集中声明在
`bilibili_api/data/api/*.json` 中，运行时经 `get_api()` 加载。

- 接口信息的主要来源 MUST 是项目根目录下的 `bilibili-api-registry/`
  （独立嵌套 git 仓库，抽取自 bilibili-API-collect 文档）；该目录
  MUST NOT 作为子模块或普通目录纳入本仓库追踪。
- registry 缺失或未初始化时，MUST 先按 `AGENTS.md` 的获取流程恢复并固定
  已知可用基线；MUST NOT 以手工编辑 `data/api/*.json` 作为长期替代。
- 新增 API 的标准次序 MUST 为：先查 registry 对应条目的 URL / method /
  params / 鉴权说明；运行 `scripts/sync_api_registry.py`（先 `--dry-run`
  预览）纯增量同步缺失条目；再在对应模块编写异步方法调用。
- 仅当 registry 未覆盖该接口时，才允许手工编辑 `data/api/*.json`，且
  SHOULD 优先补齐 registry 后再同步。
- 同步 MUST 保持纯增量：已存在接口一律不动；gRPC（本项目无运行时支持）
  与 `method=OTHER` 条目 MUST 跳过；registry 的 `doc_source` / `notes`
  等元数据 MUST NOT 进入 JSON（`Api(**api)` 不接受未知键）。
- 请求 MUST 走 `Api(**api).update_params(**params).result` 统一链路，
  以自动注入 Wbi 签名、buvid、bili_ticket 等反爬参数。
- 调用 API 函数 MUST 使用关键字参数，MUST NOT 使用位置参数。
- 登录态 MUST 由 `Credential` 类封装传递，MUST NOT 在库代码中硬编码凭据。

Rationale：registry 以可回溯的 `doc_source` 提供接口单一事实源，纯增量
同步让当前 800+ 接口可审计、可批量维护；统一调用链路保证反爬参数注入
不遗漏。（接口数量以 `data/api/*.json` 实际条目为准。）

### III. 质量门禁（NON-NEGOTIABLE）

`uv run python scripts/lint.py` 是合入前的强制门禁，MUST 全绿通过。

- 门禁链路：`ruff check` → `ruff format --check` → tests/scripts 阻断检查
  → `basedpyright check`（根 `pyproject.toml` 的 `[tool.basedpyright]`
  配置节）→ 文档漂移校验。
- 类型检查自 2026-11 特性 013（specs/013-basedpyright-migration）起由
  basedpyright 承接，版本 MUST 在 dev 组精确固定（`==`）；升级检查器
  版本即显式变更，MUST 经 `scripts/type_gate_audit.py` 重跑实测并
  复核零容忍基线与降档表。检查锁定
  `recommended` 档（默认全量启用）；行级忽略注记已于 2026-12 特性 014
  （specs/014-basedpyright-downgrade-burndown）全部收编为规则级
  `# pyright: ignore[规则, …]` 并附理由，`enableTypeIgnoreComments` 已
  置 `false`，裸 `# type: ignore` 形态失效。
- 类型零容忍由「recommended 档全量启用 + 规则降档表封闭枚举」承接：
  降档表经 2026-12 特性 014 清零后仅余 3 条明示例外（`reportAny` /
  `reportExplicitAny` / `reportImportCycles`），只减不增——移除条目
  （重新启用规则）为收紧可随时进行；新增或放宽条目 MUST 在 PR 中附
  实测计数与理由并复核零容忍基线，MUST NOT 无留痕放宽。受检范围以
  `[tool.basedpyright]` 配置的 include / exclude 声明界定；vendored 第三方
  脚本（文件头声明上游来源者）可经规格 Clarifications 裁决后显式排除，不计入
  豁免机制，其运行时行为由离线回归快照保护。当前仅
  `bilibili_api/utils/danmaku2ass.py` 一处。
- 类型豁免机制已于 2026-09 特性 005 整体退役，其旧载体（旧检查器的
  豁免表配置节与存量计数棘轮脚本）随特性 013 移除后 MUST NOT 以任何
  形式回置；任何新增类型错误 MUST 就地修复（注解 / cast / 局部收窄 /
  规则级忽略注记）而非豁免。
- 新增或修改公共函数 MUST 提供完整中文 docstring（Args / Returns /
  Raises）并附全面类型注解；随后 MUST 以固定版本重新生成文档：
  `uv run --with "mypy==1.18.2" python scripts/doc_gen.py`
  （doc_gen 依赖 mypy 1.18.x 的 JSON 缓存，1.19+ 的缓存格式不兼容）。
- `docs/` 下的 API 文档 MUST NOT 手工编辑。
- CI 的文档漂移校验 MUST 设置 `DOCS_DRIFT_STRICT=1`；mypy JSON 缓存缺失时，
  门禁 MUST 以固定 `mypy==1.18.2` 自动重建后继续，MUST NOT 静默跳过漂移
  校验。
- MUST NOT 忽略 ruff / basedpyright 报错或跳过门禁脚本。

Rationale：文档与类型由工具链从源码单一事实源生成，任何手工漂移都会
被门禁阻断；规则的放宽必须逐条留痕、只减不增，零容忍语义不因更换
检查器而降低；vendored 脚本以明示范围边界加离线回归快照承接，不构成
豁免。

### IV. 分层测试（Test Layering）

全部测试 MUST 统一由 pytest 运行；测试按对网络、凭据与账号状态的依赖
分层，各层边界 MUST 严格遵守。

- 离线用例（`tests/test_offline_*.py`）：MUST NOT 触发外网请求、使用
  真实凭据或执行任何改变账号状态的操作。绑定本机回环地址
  （`127.0.0.1`）的测试服务器属本机进程间通信，不视为网络请求，
  但 MUST NOT 离开本机、MUST NOT 触碰 bilibili 服务端或任何外部服务。
- 只读集成用例（`readonly` 标记）：仅允许 GET 式读请求与反爬参数获取，
  MUST NOT 包含写操作；缺凭据时自动降级为警告而不阻塞。该标记可与
  cred0 / cred1 并存。
- 需凭据用例 MUST 恰好声明一个等级标记（cred0–cred3 之一）；漏标或
  错标由 `tests/conftest.py` 收集期防护发现，`BILI_STRICT_TIERS=1`
  时 MUST 升级为收集错误。
  - `cred0` 核心冒烟：只读、接口稳定；整层 ≤ 30 请求；单账号验收
    MUST 全绿。
  - `cred1` 核心读回归：只读核心读路径；cred0 + cred1 合计 ≤ 400 请求。
  - `cred2` 自清理写生命周期：仅限可逆写（存在配对恢复 API 且恢复有
    断言）与"自身状态类"白名单操作；会话结束 MUST 六态零残留
    （关注 / 收藏 / 点赞 / 评论 / 弹幕 / 稍后再看）。
  - `cred3` 高危显式门控：资源消耗类、无清理可能的公开发布类、
    破坏性类、账号身份特定类；默认收集期即排除，MUST NOT 在常规验收
    与 CI 中执行，仅显式 `-m cred3` 运行。
- 账号安全判定 MUST 遵循五类操作判定表（可逆写 / 自身状态类 /
  资源消耗类 / 公开发布类 / 破坏性及身份特定类）；权威映射见
  `specs/007-credential-test-tiers/data-model.md`。无法对号入座或未完成
  举证的操作 MUST 从严归入 cred3。
- cred2 的公开发布类写操作 MUST 以账号自有内容为对象，运行时动态解析
  （`get_self_info` → `User(mid).get_videos()`），MUST NOT 硬编码他人
  mid / aid；"自身状态类"白名单为封闭枚举，新增成员 MUST 逐条给出
  仅自身可见证据、六态清单对照与无对外发布形态核查。
- 集成用例 MUST 经 `tests/conftest.py` 的 `credential` fixture 获取登录态；
  凭据 MUST NOT 硬编码或提交（`.bilibili.cookie` 已加入 `.gitignore`，
  严禁入库）。
- 集成用例 MUST 控制请求频率：`BILI_RATELIMIT` 缺省 1.5 秒，循环遍历型
  用例 MUST 在循环体内额外节流；`BILI_COUNT_REQUESTS=1` 时以服务端视角
  计数，层预算以该读数为准。
- 会话级失败判据 MUST 生效：`BILI_REQUEST_BUDGET=<n>` 隐式启用计数，
  总请求数超限即判会话失败；`BILI_ABORT_ON_RISK=1` 时首个 412 类风控响应
  MUST 中止整个会话，且 412 计数非零同样判会话失败；cred2 teardown 清理
  失败 MUST 登记为会话级残留，存在残留即判会话失败（六态零残留为硬验收）。
- 定时集成 CI MUST 强制启用 `BILI_COUNT_REQUESTS=1`、
  `BILI_ABORT_ON_RISK=1` 与 `BILI_REQUEST_BUDGET=400`（400 为含 cred2 的
  全会话保守上限）；PR 的集成验证 MUST 仅运行 `readonly` 只读子集。

Rationale：分层让无凭据环境也能获得可信的快速反馈，同时以最小请求预算
与自清理约束保护共享测试账号，避免触发 412 风控或留下账号残留。

### V. 兼容性与破坏性变更控制（Compatibility & Breaking Changes）

- 代码 MUST 兼容 CPython 3.10，MUST NOT 使用更高版本独有的语言特性。
- 新增参数 SHOULD 提供默认值以避免破坏性变更；无法避免的破坏性变更
  MUST 在 commit message 中以 `BREAKING CHANGE` footer 标注。
- 错误处理 MUST 使用 `bilibili_api/exceptions/` 自定义异常体系，
  MUST NOT 直接 `raise Exception`。
- 一个提交只做一件事：修 bug 与加功能 MUST 拆分为两个提交。

Rationale：作为被下游广泛依赖的库，接口稳定性即是契约。

## 技术与安全约束

- **语言与运行时**：Python ≥ 3.10；依赖与环境统一由 uv 管理
  （`uv sync` / `uv add`），MUST NOT 用 `pip install` 直接装包。
- **许可证与用途**：GPL-3.0-or-later；本库仅用于学习与测试，MUST NOT
  用于非法用途或滥用行为（恶意刷屏、辱骂黄暴等社区破坏行为）。
- **Fork 归属与分发**：本仓库是上游 `nemo2011/bilibili-api` 的 fork；
  README MUST 在首屏保留 fork 来源（上游仓库 URL 与来源 commit SHA）、
  维护方式声明、GPL-3.0-or-later 许可声明与上游致谢；分发 MUST 经本仓库
  （git 安装或 GitHub Release 构建资产），MUST NOT 上传 PyPI，MUST NOT
  将上游 PyPI 包表述为本项目安装渠道。
- **凭据安全**：SESSDATA、bili_jct 等凭据 MUST NOT 出现在任何提交内容、
  提示、错误或日志输出中；`.bilibili.cookie` 与 TEMP 登录缓存等任何形式的
  凭据缓存 MUST NOT 入库。
- **反爬集中管理**：Wbi 签名、buvid、bili_ticket 逻辑集中在
  `utils/_api.py`、`utils/_anti_spider.py` 与 `utils/_wbi.py`；反爬失效时
  MUST 优先在该层排查修复，MUST NOT 在业务模块散落补丁。
- **解析与临时文件安全**：解析不受信数据（如弹幕 XML）MUST 使用
  `defusedxml` 等安全解析器；临时文件 MUST 使用 `tempfile` 生成且
  外部输入的后缀 MUST 经白名单过滤。
- **调试规范**：MUST NOT 用 `print()` 调试，统一使用 `logging`。

## 开发工作流

1. 分支模型：一切开发操作 MUST 落在 `dev`，`main` MUST 仅经 PR 合并更新。
   - `dev` 为唯一开发主线：功能开发 MUST 从 `dev` 切出新分支并以 PR
     合入 `dev`；维护者的维护性提交（chore / fix / docs 等，含紧急修复）
     与宪章修订 MUST 直接提交在 `dev`，MUST NOT 在 `main` 上提交。
   - `main` MUST NOT 接受任何直接提交或直接推送（含本地 `main` 上的
     直提交）；合入 `main` 的 PR 源分支 MUST 为 `dev`，且 MUST 通过 III 的
     质量门禁；MUST NOT 以 hotfix 等理由绕过 `dev` 直接改动 `main`。
   - 远端 `dev`（`origin/dev`）已建立：功能分支合入 `dev` 与 `dev` →
     `main` 的 PR 流程均已可用；外部贡献 MUST 经以 `dev` 为目标的 PR
     提交。
2. 完成后运行 `uv run python scripts/lint.py` 全量门禁；CI MUST 在
   Python 3.10 与 3.13 两端运行离线门禁与测试。
3. 新增功能后 MUST 运行
   `uv run --with "mypy==1.18.2" python scripts/doc_gen.py` 重新生成文档。
4. 提交信息遵循 Conventional Commits（Git Hook 强制校验，CI 对 PR 增量
   提交兜底校验），允许的 type：`build` `chore` `ci` `docs` `feat` `fix`
   `perf` `refactor` `release` `revert` `style` `test` `tests`。
5. 测试命令：离线 `uv run pytest -m "not integration"`；常规验证
   `uv run pytest`（cred3 收集期自动排除）；核心冒烟
   `uv run pytest -m cred0`；读回归 `uv run pytest -m "cred0 or cred1"`；
   高危层仅在显式需要时 `uv run pytest -m cred3`；PR 集成回路
   `uv run pytest -m readonly`；定时集成任务
   `uv run pytest -m "cred0 or cred1 or cred2"`（预算与风控环境变量
   口径见 IV）。
6. 跟进 b 站接口变更时，MUST 以 `bilibili-api-registry/` 为主要来源：
   先查条目 `doc_source` 回溯源文档，批量补齐运行
   `uv run python scripts/sync_api_registry.py`。
7. 新增或调整需凭据用例时，MUST 同步更新
   `specs/007-credential-test-tiers/data-model.md` 的层级映射与预算表
   （涉及"自身状态类"白名单时按 IV 项证据义务执行）。

## Governance

- 本宪章是项目开发实践的最高准则，与其他文档冲突时以本宪章为准；
  日常开发的运行时指引见 `AGENTS.md`。
- 凭据测试分层的权威映射表为
  `specs/007-credential-test-tiers/data-model.md`；宪章、`AGENTS.md` 与
  测试 marker 的层级描述 MUST 与该表保持一致。
- 分支模型为硬约束（见「开发工作流」第 1 条）：自 2026-12-05 起，`main`
  上的新提交 MUST 全部由已合并的 PR 引入；远端 `main` SHOULD 启用分支
  保护（要求 PR、禁止直推）作为服务端兜底；`AGENTS.md`、README 与贡献
  指南中的分支描述 MUST 与本宪章保持一致。
- 修订程序：修订 MUST 通过独立提交完成，提交信息以
  `docs: amend constitution to vX.Y.Z ...` 说明变更内容；评审期可在文件
  头部附 Sync Impact Report（版本变化、增删原则、迁移事项），该报告为
  临时材料，MUST 在提交前移除，持久变更记录由提交信息承载。
- 版本策略遵循语义化版本：原则删除或重新定义为 MAJOR；新增原则、章节或
  实质性扩充既有约束为 MINOR；措辞与澄清为 PATCH。
- `.github/workflows/` 中的 CI MUST 落实本宪章的质量门禁、测试分层与
  分支模型要求：MUST 覆盖对 `dev` 与 `main` 的推送及以二者为目标的
  PR；修改 CI 口径的 PR MUST 在描述中说明与宪章条款的对应关系。
- 合规审查：每次 PR review MUST 核对宪章合规性（尤其是质量门禁、
  分层测试与凭据安全三条不可协商红线）；复杂度引入 MUST 在 PR 描述中
  给出理由。

**Version**: 1.5.3 | **Ratified**: 2026-08-31 | **Last Amended**: 2026-12-19
