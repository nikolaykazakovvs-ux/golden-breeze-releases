# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <strong>简体中文</strong>
</p>

![Golden Breeze — 多智能体交易平台](assets/brand/golden-breeze-banner-en.svg)

**面向 Windows 和 macOS 的多智能体交易平台。**

为 MetaTrader 5 账户配置智能体和策略。在控制台中，您可以启动或停止交易会话，查看智能体决策、持仓和账户状态。

[网页展台（英文）](https://golden-breeze.cognitorops.com/en/) · [网页展台（乌克兰文）](https://golden-breeze.cognitorops.com/uk/) · [网页展台（俄文）](https://golden-breeze.cognitorops.com/) · [GitHub 历史版本](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [更新日志（EN）](CHANGELOG.md) · [快速上手指南（英文）](docs/en/first-start.md) · [状态与路线图（英文）](docs/en/roadmap.md) · [反馈与合作](#反馈与合作)

## 下载

[官方下载（英文）](https://golden-breeze.cognitorops.com/en/#download)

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
在控制台按一次 **“停止”**，会停止程序中的所有智能体，而不仅是当前选中的智能体：
<!-- /showcase:stop-intro -->

<!-- showcase:stop -->
- 立即拒绝新的开仓，在经纪商端撤销智能体的挂单，并结束交易循环。如果经纪商尚未确认撤单，控制台会显示警告。
- **持仓管理也会结束，包括 `trailing-stop`**。未平仓位保留在经纪商端，止损停在最后的价位，止盈保持最后的设置。如需平仓，请使用 MetaTrader 5。
- 如果内核在 30 秒内没有响应，程序会强制结束其进程。手动订单和其他程序的订单不受影响。
- 以上行为自 0.30.0 版本起适用。在 0.29.0 和 0.29.1 中，**“停止”** 只停止当前选中的智能体，并继续管理未平仓位；内核另有单独的紧急停止。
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

自 `v0.16.0-alpha` 起的完整版本记录请见 [CHANGELOG.md（EN）](CHANGELOG.md)。[GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) 收录截至 `v0.31.0-alpha` 的版本。

## 已知限制

<!-- showcase:requirements -->
- **Alpha 阶段：** 产品仍在快速迭代，数据格式、界面和功能可能会调整。
- **macOS 要求：** 需要搭载 Apple Silicon（M1 或更新）的 Mac 和 macOS 14.0 或更高版本。交易还需要 MetaQuotes 桌面版 MetaTrader 5 和 Rosetta。不再支持搭载 Intel 处理器的 Mac。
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
