# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <strong>简体中文</strong>
</p>

![Golden Breeze — 多智能体交易平台](assets/brand/golden-breeze-banner-en.svg)

**面向 Windows 和 macOS 的多智能体交易平台。**

为 MetaTrader 5 账户配置智能体和策略。在控制台中，您可以启动或停止交易会话，查看智能体决策、持仓和账户状态。

[网页展台（英文）](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [网页展台（乌克兰文）](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [网页展台（俄文）](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [版本 v0.25.2-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha) · [版本 v0.26.1-alpha · macOS](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha) · [更新日志（EN）](CHANGELOG.md) · [快速上手指南（英文）](docs/en/first-start.md) · [状态与路线图（英文）](docs/en/roadmap.md) · [反馈与合作](#反馈与合作)

## 下载

当前预览版已在 `stable` 通道发布：Windows x64 为 **[v0.25.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha)**，macOS（Apple Silicon 和 Intel）为 **[v0.26.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha)**。

| 平台 | 安装包 | 大小 |
|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.25.2-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.25.2-alpha/GoldenBreeze-FirstInstall-0.25.2-alpha.exe) | 389.9 MiB（408,837,340 字节） |
| macOS — Apple Silicon (M1+)，macOS 14.0（Sonoma）或更高版本 | [`GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.1-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg) | 586.4 MiB（614,835,011 字节） |
| macOS — Intel，macOS 14.0（Sonoma）或更高版本 | [`GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.1-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg) | 624.7 MiB（655,006,125 字节） |

```text
GoldenBreeze-FirstInstall-0.25.2-alpha.exe
48cfcb8abc20377abb9ced7a6e78992f6a023ca95e8b60d8ed081d729970fd48

GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg
115b7ef8949d05e93fb4fc07289bf22df7cf9b775ad81a01c8681be2fd4c7b94

GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg
6d40e6a79b46431979d6fd583437ed33cfd763347e869c1fa2752c24657a8f09
```

不确定您的 Mac 类型？打开左上角 Apple 菜单 →“关于本机”：Apple 芯片（M1 及更新型号）选择 Apple Silicon，Intel 处理器选择 Intel。GitHub 自动生成的 **Source code** 压缩包不是程序安装包。

首次安装后，程序会自动发现新版本，并可通过**“更新”**按钮在校验加密签名后完成更新。如果 macOS 上的程序未提示更新，请直接从上表下载最新的 `.dmg`。

## 校验真实性

运行安装包前，请将已下载文件的 `SHA-256` 与上方下载表下的校验和区块核对，以确认文件与已发布安装包逐字节一致。

Windows（PowerShell）：

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.25.2-alpha.exe -Algorithm SHA256
```

macOS（终端）：

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg
```

**Windows：** `.exe` 安装包尚未使用付费 Authenticode 证书签名，因此 Windows SmartScreen 可能弹出提示。核对 `SHA-256` 一致后，点击*“更多信息” → “仍要运行”*。在启用 *Smart App Control* 的 Windows 11 上，系统会阻止未签名文件。

**macOS：** `.dmg` 镜像本身不含代码签名，应用使用项目自有证书签名，尚无 Apple Developer ID 和 Apple 公证。首次打开时请关闭警告，进入“系统设置” → “隐私与安全性”，点击**“仍要打开”**。

## 快速上手

1. **安装应用。** Windows 用户直接运行 `.exe`（无需另行安装 Python）。macOS 用户打开 `.dmg`，将 `Golden Breeze.app` 拖入“应用程序”文件夹并确认首次打开。
2. **准备 MetaTrader 5（如需交易）。** Windows 安装包已包含运行应用所需的全部组件，在设置中连接您的 MT5 账户（Demo 或 Real）即可。macOS 用户请从 MetaQuotes 或经纪商官网安装桌面版 MetaTrader 5（App Store 中的移动版不适用），登录一次账户；Apple Silicon 机型还需安装 Rosetta（`softwareupdate --install-rosetta`）。
3. **连接 AI 内核。** 在**设置 → 内核**中连接常用提供商（Claude CLI、Codex CLI、Antigravity CLI、Kimi CLI、OpenAI/Claude/Gemini/OpenRouter API 或本地 Ollama）。
4. **连接账户并配置智能体。** 添加 MT5 账户（Demo 或 Real），在**智能体工作室（Agent Studio）**中选择品种、策略与风控上限并应用配置。
5. **开始运行。** 在**控制台（Control Desk）**中可先执行“单次市场分析（不交易）”，确认就绪后点击**“启动”**。安装或打开程序本身绝不会自动下单。

[详细安装与首次启动指南（英文） →](docs/en/first-start.md)

## 如何停止

控制台将常规停止、持仓管理与紧急停机清晰分开：

- **“停止”**仅停止新的开仓信号，同时继续为已开仓位提供保护与移动止损（`trailing-stop`），直到经纪商确认无未平仓位。
- **撤销下单许可**与**平仓**均为独立且需要手动确认的操作。
- **内核紧急停止**（需两步确认）会立即停止内核运行，包括 `trailing-stop` 监控。该操作不会平仓，已在经纪商端挂出的止损与止盈订单会继续保留。

## 核心功能

- **图形化控制台：** 来自 MT5 的实时 K 线图，叠加策略线条与信号、AI 决策及经纪商成交标记，提供“策略 → 内核 → 经纪商”决策拆解、余额净值与事件流。
- **多智能体并行：** 多个交易智能体同时运行，每个账户拥有独立的后台 MT5 终端，同一账户下的智能体共享统一风控。
- **智能体工作室与策略目录：** 内置与自研版本化策略、归档管理、风控参数、自营公司规则（FTMO）以及基于历史快照的 **Replay** 信号检验。
- **智能体对话与知识库：** 支持任意已连接 AI 内核、多模态附件（图片、`PDF`、`DOCX`、表格、短视频）、带引用的内置知识库、实时网页搜索，以及对话内生成 Python 策略并一键加入目录。
- **界面与维护：** 三语界面（`RU` · `UA` · `EN`）、浅色与深色主题、通过**“更新”**按钮后台更新并在失败时回滚，以及在“关于”窗口一键发送匿名诊断报告（`#GB-XXXXXX`）。

## 当前版本更新

**v0.26.1-alpha · macOS（Apple Silicon 和 Intel）**

- macOS：程序启动的 MetaTrader 5 终端副本不再显示为带白角的黑色窗口。终端现在以普通的非激活窗口启动；已保存窗口状态为最小化的副本，会在启动前被放到主工作区的正常位置。用户自己设置的窗口位置不会被改动。

**v0.26.0-alpha · macOS（Apple Silicon 和 Intel）**

- 控制台重构为两列可拖动卡片（账户与控制、实时报价、市场与交易时段背景、持仓与委托、智能体工作与决策、事件日志）；交易智能体移至左侧菜单的第二级。
- 记忆按所选智能体显示（智能体记忆、总览、未绑定归档），包含日期、时区、交易编号和每项决策的原因；与智能体的对话只读取该智能体的决策，直到明确指定其他智能体。
- 图表卡片在没有数据时会给出准确原因并提供操作；LLM 提供商卡片显示“已连接”（绿色）或“未连接”及原因（红色）。
- 修复：“启动”不再重置已确认的就绪状态；状态未知的智能体显示“无数据”而非“就绪”；MT5 终端更新后的重新绑定校验更严格；记忆中的经纪商错误文本会隐藏账号和路径。
- macOS 还可识别 Wine 11.7 下运行中的 MetaTrader 5 终端以及更新后的官方 MetaTrader 5 软件包。

**v0.25.2-alpha · Windows x64**

- 设置与 Studio → 内核根据实测结果（质量、是否符合周期预算、配额状态）显示 CLI 模型推荐，并提供明确的“测量”按钮；不会自动替换您选择的模型。
- 启动持续观察时会使用所选智能体，即使此前选中的智能体已被删除；未选择智能体时请求会被拒绝，观察不等于授权交易。

**v0.24.0-alpha · Windows x64 · macOS（Apple Silicon 和 Intel）**

- 设置 → 核心 → OpenRouter API 新增 `openrouter/free` 免费起步选项（需要 API 密钥，不会暗中替换为付费模型）。
- FTMO MT5 账户在已确认的休市时段和计划维护窗口期间保留已收盘 K 线，同时拒绝交易时段内的异常缺口。
- 安全停止会在执行更新前检查所有已连接账户的受管持仓。
- Windows 更新与版本回退窗口采用无边框应用卡片样式，macOS 和 Windows 的回退校验与可靠性进一步增强。

**v0.23.0-alpha · Windows x64 与 macOS**

- 控制台的实时图表支持从 M1 到 D1 的周期、八种图表类型、技术指标和全屏模式。每个智能体的图表设置都会保存在本机。切换图表周期后，策略仍按原有周期运行。
- 在聊天中编写的新策略会根据自身规则在图表上绘图。策略图层开关可以显示或隐藏这些图形，交易标记始终可见。

- Windows 用户从 0.22.6 更新后，也能使用先前版本中的改进。代理运行期间可以添加其他账户。回退时，窗口会持续显示哪个程序正在占用安装目录。

**v0.22.9-alpha（2026 年 12 月 4 日，macOS）：**

- **运行中的智能体不再阻塞其他账户和智能体：** 智能体交易期间，可以添加并连接其他交易账户、编辑没有智能体运行的账户、在设置中创建新智能体，并为所选智能体开启新的验收活动。运行中智能体的工作、密码和权限不受影响。运行中智能体所用的账户仍受保护，为同一券商账户再添加一行仍会被拒绝。任何智能体运行期间，模型提供方的通用设置暂时仍处于锁定状态。
- **聊天时限随思考等级变化：** Antigravity CLI 内核上的聊天回合现在按模型名称中的思考等级设定时限；`…-xhigh` 模型每次调用为 420 秒，而不是 180 秒。此前，智能体撰写策略的调用可能因超时被中断。
- **回退窗口不再变空白：** “正在恢复旧版本”窗口在应用关闭前不再变空；关于数据无法读取的提示会显示在已打开的页面上，无需重新加载页面。

**v0.22.8-alpha（2026 年 12 月 3 日，macOS）：**

- **回退页面可见：** “正在恢复旧版本”页面现在至少会在屏幕上停留 1.5 秒，快速回退时不再来不及看清就关闭。
- **恢复窗口提示更准确：** 更新后，若仅失败一次，不再提示“连续三次启动失败”。启动早期中止时建议恢复上一版本；回退未完成时显示“请重试回退”；若电脑上没有旧版本，则如实说明且不再建议回退。
- **包含 v0.22.7-alpha 变更：** 该版本未单独发布。应用内会显示“正在恢复旧版本”，回退成功后自动打开旧版本。订单备注不再显示账户类型。若应用关闭后回退失败，重新打开 Golden Breeze，再在恢复窗口中重试。

**v0.22.6-alpha（2026 年 12 月 2 日，Windows x64 与 macOS）：**

- **通过 MT5 执行订单：** 点击**“启动”**开启智能体会话。策略生成订单后，订单通过绑定的 Demo 或 Real 账户发送。账户类型会显示在智能体旁边。原先以“MT5 Demo”模式保存的智能体可继续运行。
- **清晰的经纪商拒单信息：** 当经纪商拒绝订单时，控制台日志会显示具体原因与拒绝代码。
- **终端会话快速恢复：** 终端失去响应后，程序会在数秒内停止该账户交易并自动重建会话，且不会自行恢复交易；关闭空闲终端窗口后会立即显示“终端已关闭”。
- **macOS 更新与回滚修复：** 改进了经符号链接路径识别运行中应用的能力，并支持可重复执行带数据恢复的回滚。
- **Windows 用户说明：** 由于 `v0.22.4-alpha` 和 `v0.22.5-alpha` 仅面向 macOS 发布，其改进（终端会话监控、MT5 登录失败原因、Microsoft Store 版 Codex CLI、工作室“风险”标签页及更新等待状态）随 `v0.22.6-alpha` 一并到达 Windows。

自 `v0.16.0-alpha` 起的完整版本记录请见 [CHANGELOG.md（EN）](CHANGELOG.md) 与 [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases)。

## 已知限制

- **Alpha 阶段：** 产品仍在快速迭代，数据格式、界面和功能可能会调整。
- **macOS 交易要求：** 需要 MetaQuotes 桌面版 MetaTrader 5，以及 Apple Silicon 机型上的 Rosetta。
- **Replay 并非回测：** Replay 仅统计历史 K 线上的策略信号，不模拟成交、盈亏或收益率。
- **模拟盘模式：** 应用界面中暂未提供内置模拟盘（Paper Trading）模式。
- **数据兼容性：** 升级到 `v0.18` 及以上版本后，如需退回 `v0.17.3` 或更早版本，必须恢复升级前创建的备份。

*历史分析结果或模拟账户表现不保证真实账户能获得类似结果。Golden Breeze 不承诺或保证任何收益。*

## 发展方向

- **多智能体投资组合治理：** 跨品种与跨交易时段协调多个专业智能体，实现资金分配与组合级回撤控制。
- **更多交易平台：** 扩展经纪商与自营公司适配器目录，包括独立的 **TradeLocker** 接入（当前支持 MetaTrader 5 与 FTMO）。
- **可复用工作流：** 保存多步骤例程，用于启动前检查、市场分析与定期风控复核。
- **访问等级与授权：** 设计未来分层模式（`Free` / `Pro` / `Tester`）的访问密钥方案，定价与条款尚未确定。
- **延后事项：** 工作室内置代码编辑器、深度历史回测引擎以及付费代码签名证书。

[详细状态与路线图（英文） →](docs/en/roadmap.md)

## 反馈与合作

遇到问题、有疑问或改进建议？请在 [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues) 提交。请注明准确版本（Windows 为 `0.25.2-alpha`，macOS 为 `0.26.1-alpha`）、操作系统、预期行为与实际表现，截图中请勿包含密码、API 密钥或账户号码。

我们欢迎围绕具体产品里程碑开展合作：
- **交易接入与行情数据：** 交易平台、经纪商、自营交易公司连接器以及市场数据源。
- **使用场景：** 欢迎分享多智能体协作、交易会话管理和账户风控的实际需求。
- **路线图赞助与指南：** 定向支持路线图模块，以及智能体配置与风控实践文档。

[在 GitHub Issues 探讨合作或提问 →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
