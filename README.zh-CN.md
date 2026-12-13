# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <strong>简体中文</strong>
</p>

![Golden Breeze — 多智能体交易平台](assets/brand/golden-breeze-banner-en.svg)

**面向 Windows 和 macOS 的多智能体交易平台。**

为 MetaTrader 5 账户配置智能体和策略。在控制台中，您可以启动或停止交易会话，查看智能体决策、持仓和账户状态。

[网页展台（英文）](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [网页展台（乌克兰文）](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [网页展台（俄文）](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [更新日志（EN）](CHANGELOG.md) · [快速上手指南（英文）](docs/en/first-start.md) · [状态与路线图（英文）](docs/en/roadmap.md) · [反馈与合作](#反馈与合作)

## 下载

<!-- showcase:installers -->
`stable` 通道的 FirstInstall 安装包 — [v0.28.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha)

| 平台 | 安装包 | 大小 | 发布日 |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.28.0-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha.exe) | 390.5 MiB（409,443,581 字节） | 2026-12-13 |
| macOS — Apple Silicon (M1+)，macOS 14.0（Sonoma）或更高版本 | [`GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg) | 587.3 MiB（615,843,912 字节） | 2026-12-13 |
| macOS — Intel，macOS 14.0（Sonoma）或更高版本 | [`GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg) | 625.3 MiB（655,720,570 字节） | 2026-12-13 |

```text
GoldenBreeze-FirstInstall-0.28.0-alpha.exe
ec89a743c51e1673142056c2aa236badb90ce9541ccd646a42757bcd332d63a9

GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg
36c570c646668bd13282856446a60cf1b4c57f5c5dd19a428894444bb5f458c8

GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg
e123e2b19255288106098fd855c040c01aced1aa7658ef0216eb8404bc3a1a84
```
<!-- /showcase:installers -->

不确定您的 Mac 类型？打开左上角 Apple 菜单 →“关于本机”：Apple 芯片（M1 及更新型号）选择 Apple Silicon，Intel 处理器选择 Intel。GitHub 自动生成的 **Source code** 压缩包不是程序安装包。

首次安装后，程序会自动发现新版本，并可通过**“更新”**按钮在校验加密签名后完成更新。如果 macOS 上的程序未提示更新，请直接从上表下载最新的 `.dmg`。

## 校验真实性

运行安装包前，请将已下载文件的 `SHA-256` 与上方下载表下的校验和区块核对，以确认文件与已发布安装包逐字节一致。

Windows（PowerShell）：

<!-- showcase:verification-commands -->
```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.28.0-alpha.exe -Algorithm SHA256
```

macOS（终端）：

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg
```
<!-- /showcase:verification-commands -->

**Windows：** `.exe` 安装包尚未使用付费 Authenticode 证书签名，因此 Windows SmartScreen 可能弹出提示。核对 `SHA-256` 一致后，点击*“更多信息” → “仍要运行”*。在启用 *Smart App Control* 的 Windows 11 上，系统会阻止未签名文件。

**macOS：** `.dmg` 镜像本身不含代码签名，应用使用项目自有证书签名，尚无 Apple Developer ID 和 Apple 公证。首次打开时请关闭警告，进入“系统设置” → “隐私与安全性”，点击**“仍要打开”**。

## 快速上手

<!-- showcase:start -->
1. **安装应用。** Windows 用户直接运行 `.exe`（无需另行安装 Python）。macOS 用户打开 `.dmg`，将 `Golden Breeze.app` 拖入“应用程序”文件夹并确认首次打开。
2. **准备 MetaTrader 5（如需交易）。** Windows 安装包已包含运行应用所需的全部组件，在设置中连接您的 MT5 账户（Demo 或 Real）即可。macOS 用户请从 MetaQuotes 或经纪商官网安装桌面版 MetaTrader 5（App Store 中的移动版不适用），登录一次账户；Apple Silicon 机型还需安装 Rosetta（`softwareupdate --install-rosetta`）。
3. **连接 AI 内核。** 在**设置 → 内核**中连接常用提供商（Claude CLI、Codex CLI、Antigravity CLI、Kimi CLI、OpenAI/Claude/Gemini/OpenRouter API 或本地 Ollama）。
4. **连接账户并配置智能体。** 添加 MT5 账户（Demo 或 Real），在**智能体工作室（Agent Studio）**中选择品种、策略与风控上限并应用配置。
5. **开始运行。** 在**控制台（Control Desk）**中可先执行“单次市场分析（不交易）”，确认就绪后点击**“启动”**。安装或打开程序本身绝不会自动下单。
<!-- /showcase:start -->

[详细安装与首次启动指南（英文） →](docs/en/first-start.md)

## 如何停止

<!-- showcase:stop-intro -->
控制台将常规停止、持仓管理与紧急停机清晰分开：
<!-- /showcase:stop-intro -->

<!-- showcase:stop -->
- **“停止”**仅停止新的开仓信号，同时继续为已开仓位提供保护与移动止损（`trailing-stop`），直到经纪商确认无未平仓位。
- **撤销下单许可**与**平仓**均为独立且需要手动确认的操作。
- **内核紧急停止**需要两次确认。控制台确认内核已停止后，内核将停止主动管理持仓，包括移动止损。未平仓位及已在经纪商端挂出的止损和止盈订单会保留。
<!-- /showcase:stop -->

## 核心功能

<!-- showcase:features -->
- **图形化控制台：** 来自 MT5 的实时 K 线图，叠加策略线条与信号、AI 决策及经纪商成交标记，提供“策略 → 内核 → 经纪商”决策拆解、余额净值与事件流。
- **多智能体并行：** 多个交易智能体同时运行，每个账户拥有独立的后台 MT5 终端，同一账户下的智能体共享统一风控。
- **智能体工作室与策略目录：** 内置与自研版本化策略、归档管理、风控参数、自营公司规则（FTMO）以及基于历史快照的 **Replay** 信号检验。
- **智能体对话与知识库：** 支持任意已连接 AI 内核、多模态附件（图片、`PDF`、`DOCX`、表格、短视频）、带引用的内置知识库、实时网页搜索，以及对话内生成 Python 策略并一键加入目录。
- **界面与维护：** 三语界面（`RU` · `UA` · `EN`）、浅色与深色主题、通过**“更新”**按钮后台更新并在失败时回滚，以及在“关于”窗口一键发送匿名诊断报告（`#GB-XXXXXX`）。
- **使用 ATLAS 验证草稿：**在交易智能体的对话中，请 ATLAS 在工作室中编辑草稿，并用已保存的历史行情验证信号。验证过程会保留当前使用的策略。
<!-- /showcase:features -->

## 当前版本更新

<!-- showcase:release-notes -->
**[v0.28.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha)**

- 在针对特定交易代理的对话中，主代理 ATLAS 现在可以读取其设置和诊断信息，在工作室中编辑草稿并使用历史数据进行检验。检验草稿不会改动正在运行的策略。
- 在 Windows 上，用户现在可以直接在设置中安装 Claude Code、Codex、Antigravity 和 Kimi Code 并向服务商确认登录。启动时 Golden Breeze 会在后台获取 Antigravity 模型列表，保留用户已保存的选择，并在列表过期时提示更新。
- 分析市场时，代理会从经过验证的交易资料库导入内容中向模型传入最多三条相关片段。本地日志会记录已传入片段的标识符，并在模型的说明依据中单独标出对这些片段的引用。
- 每段对话都会各自保留未发送的输入内容，断线重试时会沿用原请求的标识符，同时聊天界面会显示回复进度、等待状态和取消操作。ATLAS 会区分上下文缩减与触及服务商限额后的请求停止，并在部分上下文未能装入请求时写入日志。
- 在控制台中，刷新已连接账户时余额和净值不再消失，准备按钮也不会变回连接账户，断开账户后市场卡片尺寸不变且已展开的检查项保持打开。窗口宽度可缩小至 640 逻辑像素以占满 1280 像素工作区的一半，资料库中的长标题和链接会自动换行，菜单打开时搜索和按钮依然可用。
- 数据库备份现已包含安装标识符，迁移到空白配置后资料库和对话仍可正常访问。系统会阻止将备份恢复到其他所有者的配置之上。
- 若本地服务器在启动时异常退出，应用会自动重试启动一次，再次失败时仍提供手动启动入口和附带退出码的报告。空白日志不再覆盖上一次的服务器日志，请求日志会隐藏会话校验参数，报告则会隐藏 Windows 计算机名和用户名及其缩写路径。
- 在 Windows 上，MT5 工作进程在启动自有终端前会检查进程组终止机制，并在断开连接及下次启动时清理已结束终端的过期记录，不会影响用户自有终端。在设置中，MT5 准备状态与账户状态会通过单次请求一并刷新，Claude 登录检查只执行一次即可获取状态和账户信息，窗口隐藏时后台轮询也会暂停。
<!-- /showcase:release-notes -->

自 `v0.16.0-alpha` 起的完整版本记录请见 [CHANGELOG.md（EN）](CHANGELOG.md) 与 [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases)。

## 已知限制

<!-- showcase:requirements -->
- **Alpha 阶段：** 产品仍在快速迭代，数据格式、界面和功能可能会调整。
- **macOS 交易要求：** 需要 MetaQuotes 桌面版 MetaTrader 5，以及 Apple Silicon 机型上的 Rosetta。
- **Replay 并非回测：** Replay 仅统计历史 K 线上的策略信号，不模拟成交、盈亏或收益率。
- **模拟盘模式：** 应用界面中暂未提供内置模拟盘（Paper Trading）模式。
- **数据兼容性：** 升级到 `v0.18` 及以上版本后，如需退回 `v0.17.3` 或更早版本，必须恢复升级前创建的备份。
<!-- /showcase:requirements -->

*历史分析结果或模拟账户表现不保证真实账户能获得类似结果。Golden Breeze 不承诺或保证任何收益。*

## 发展方向

<!-- showcase:roadmap -->
- **多智能体投资组合治理：** 跨品种与跨交易时段协调多个专业智能体，实现资金分配与组合级回撤控制。
- **更多交易平台：** 扩展经纪商与自营公司适配器目录，包括独立的 **TradeLocker** 接入（当前支持 MetaTrader 5 与 FTMO）。
- **可复用工作流：** 保存多步骤例程，用于启动前检查、市场分析与定期风控复核。
- **访问等级与授权：** 设计未来分层模式（`Free` / `Pro` / `Tester`）的访问密钥方案，定价与条款尚未确定。
- **延后事项：** 工作室内置代码编辑器、深度历史回测引擎以及付费代码签名证书。
- **TradeLocker 连接检查（已计划）：**我们计划检查 TradeLocker 的连接状态、账户数据和市场报价是否可用，以及允许执行哪些交易操作。
<!-- /showcase:roadmap -->

[详细状态与路线图（英文） →](docs/en/roadmap.md)

## 反馈与合作

遇到问题、有疑问或改进建议？请在 [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues) 提交。请注明准确版本、操作系统、预期行为与实际表现，截图中请勿包含密码、API 密钥或账户号码。

我们欢迎围绕具体产品里程碑开展合作：
- **交易接入与行情数据：** 交易平台、经纪商、自营交易公司连接器以及市场数据源。
- **使用场景：** 欢迎分享多智能体协作、交易会话管理和账户风控的实际需求。
- **路线图赞助与指南：** 定向支持路线图模块，以及智能体配置与风控实践文档。

[在 GitHub Issues 探讨合作或提问 →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
