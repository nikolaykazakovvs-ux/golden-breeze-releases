# Golden Breeze

<p align="center">
  <strong>English</strong> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Multi-Agent Trading Platform](assets/brand/golden-breeze-banner-en.svg)

**Multi-agent trading platform for Windows and macOS.**

Set up agents and strategies for MetaTrader 5 accounts. In the Control Desk, you can start and stop trading sessions and see agent decisions, positions, and account status.

[Web Showcase (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Вебвітрина (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Веб-витрина (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [Changelog (EN)](CHANGELOG.md) · [First Start Guide](docs/en/first-start.md) · [Status & Roadmap](docs/en/roadmap.md) · [Feedback & Partnership](#feedback-and-partnership)

## Download

<!-- showcase:installers -->
FirstInstall packages on the `stable` channel — [v0.27.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.27.0-alpha)

| Platform | Installer | Size | Release date |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.27.0-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha.exe) | 390.4 MiB (409,386,264 bytes) | 2026-12-11 |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) or later | [`GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg) | 587.1 MiB (615,609,561 bytes) | 2026-12-11 |
| macOS — Intel, macOS 14.0 (Sonoma) or later | [`GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg) | 625.3 MiB (655,646,701 bytes) | 2026-12-11 |

```text
GoldenBreeze-FirstInstall-0.27.0-alpha.exe
6e8d59728fbf554e0239055218db417576aa10dbc59c05506486277af8865cf0

GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg
e9bfa2a1d7343e3ae744817b3f81a0778e15ab3cc9c0dbaa4f1df3f12109843a

GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg
a3da159a1a50f60d0da4b56ba15c5a6a0c7f945fbba1d09bff9c8231ccc9ea70
```
<!-- /showcase:installers -->

Not sure which Mac you have? Open Apple menu → About This Mac: an Apple chip (M1 or newer) needs Apple Silicon; an Intel processor needs Intel. The **Source code** archives generated automatically by GitHub are not application installers.

After initial installation, the app finds new versions automatically and installs them via the **“Update”** button with cryptographic signature verification. If the macOS app does not offer an update, download the latest `.dmg` from the table above.

## Verify Authenticity

Before running the installer, verify its `SHA-256` checksum against the checksum block under the download table above to confirm the file matches the published package byte for byte.

Windows (PowerShell):

<!-- showcase:verification-commands -->
```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.27.0-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg
```
<!-- /showcase:verification-commands -->

**Windows:** the `.exe` installer is not signed with a paid Authenticode certificate, so Windows SmartScreen may show a warning. Once `SHA-256` matches, choose *“More info” → “Run anyway”*. On Windows 11 with *Smart App Control* enabled, unsigned executables are blocked by the OS.

**macOS:** the `.dmg` image has no code signature, and the app uses the project's own certificate without an Apple Developer ID or Apple notarization. On first launch, dismiss the warning, open System Settings → Privacy & Security, and click **“Open Anyway”**.

## Quick Start

<!-- showcase:start -->
1. **Install the app.** On Windows, run the `.exe` (no separate Python needed). On macOS, open the `.dmg`, copy `Golden Breeze.app` to Applications, and confirm first launch.
2. **Prepare MetaTrader 5 (for trading).** On Windows, the installer includes everything needed to run the app—connect your MT5 account (Demo or Real) in Settings. On macOS, install desktop MetaTrader 5 from MetaQuotes or your broker (the App Store mobile version does not work), sign in once, and install Rosetta on Apple Silicon (`softwareupdate --install-rosetta`).
3. **Connect an AI core.** In **Settings → Cores**, connect your preferred provider (Claude CLI, Codex CLI, Antigravity CLI, Kimi CLI, OpenAI/Claude/Gemini/OpenRouter APIs, or local Ollama).
4. **Connect an account and configure an agent.** Add an MT5 account (Demo or Real), choose your symbol, strategy, and risk limits in **Agent Studio**, and apply the configuration.
5. **Start trading.** In the **Control Desk**, optionally run “One-shot market check (no trades)”, review readiness, and click **“Start”**. Installing or opening the app never opens trades automatically.
<!-- /showcase:start -->

[Detailed Installation & First Start Guide →](docs/en/first-start.md)

## How to Stop

<!-- showcase:stop-intro -->
The Control Desk separates normal stopping, position management, and emergency shutdown:
<!-- /showcase:stop-intro -->

<!-- showcase:stop -->
- **“Stop”** halts new entries while keeping protection and `trailing-stop` active on open positions until the broker confirms zero open positions.
- **Revoking order permission** and **closing positions** are separate explicit actions.
- **Emergency Core Stop** takes two confirmations. Once the Control Desk confirms the core stopped, active position management, including trailing stops, ends. Open positions and existing broker-side stop-loss and take-profit orders remain in place.
<!-- /showcase:stop -->

## What It Can Do

<!-- showcase:features -->
- **Graphical Control Desk:** live MT5 candle chart with strategy overlays, marks for signals, AI decisions, and broker trades, a “Strategy → Core → Broker” decision breakdown, balance, equity, and an event feed.
- **Parallel trading agents:** multiple agents run simultaneously, each account uses its own background MT5 terminal, and agents on the same account share unified risk control.
- **Agent Studio & strategy catalog:** built-in and custom versioned strategies with archiving, risk settings, prop-firm rules (FTMO), and **Replay** signal checks on saved history.
- **Agent Chat & Knowledge Library:** works with any connected AI core, supports attachments (images, `PDF`, `DOCX`, tables, short videos), a built-in Knowledge Library with citations, live web search, and one-click Python strategy generation into the catalog.
- **Interface & maintenance:** trilingual UI (`RU` · `UA` · `EN`), light and dark themes, background updates via **“Update”** with rollback on failure, and one-click anonymized diagnostic reports (`#GB-XXXXXX`) from the About window.
<!-- /showcase:features -->

## What's New in This Release

<!-- showcase:release-notes -->
**[v0.27.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.27.0-alpha)**

> **Before starting an agent after updating.** When you click **Start**, the agent trades through its linked account, even if it was previously saved in **Monitoring and analysis · no orders** or **Execution off**. It can submit orders on that account. The agent remains stopped after updating until you start it manually. Account checks and risk limits still apply.

- The Control Desk’s **Wide** and **Chart only** modes give the chart more room. Studio’s **Create a strategy** card opens the selected agent’s conversation with its instrument and timeframe. Replay keeps the linked account. Select **Read available broker range** to use a range based on the broker’s history. Regular broker accounts can use the built-in **Standard account (5% daily / 10% total)** risk profile. The Control Desk and Settings show the MT5 connection and trading permissions separately. When an agent stops on its own, the Control Desk shows when and why.
- The Control Desk refreshes its agent list automatically. The history shows decisions from the selected agent on its account, including decisions made under older configurations. The summary shows the latest decision for the active configuration. The risk card and details display the same figures and timestamp, with a label when the data is stale. After you click **Stop**, the agent checks its positions with the broker again. Protection ends when that check confirms that no positions remain.
<!-- /showcase:release-notes -->

Full release history since `v0.16.0-alpha` is available in [CHANGELOG.md (EN)](CHANGELOG.md) and on [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## Limitations

<!-- showcase:requirements -->
- **Alpha status:** the product is in active development; data formats, UI, and features may evolve.
- **macOS trading requirements:** requires desktop MetaTrader 5 from MetaQuotes and Rosetta on Apple Silicon.
- **Replay is not a backtest:** Replay counts strategy signals on historical bars only and does not simulate order fills, profit, or returns.
- **Paper-trading mode:** a user-facing paper-trading mode is not yet available in the app.
- **Data compatibility:** after upgrading to `v0.18` or newer, returning to `v0.17.3` or earlier requires restoring a backup made before the update.
<!-- /showcase:requirements -->

*Historical analysis or demo-account performance does not guarantee similar results on a real account. Golden Breeze does not guarantee profitability.*

## Roadmap

<!-- showcase:roadmap -->
- **Multi-agent portfolio governance:** coordinating specialized trading agents across symbols and sessions, capital allocation, and portfolio-wide drawdown control.
- **More trading platforms:** expanding broker and prop-firm adapters, including a dedicated **TradeLocker** integration (currently MetaTrader 5 and FTMO are supported).
- **Saved agent workflows:** reusable multi-step routines for readiness checks, market analysis, and ongoing risk reviews.
- **Access tiers & licensing:** designing access keys for future tiers (`Free` / `Pro` / `Tester`); pricing and terms are not finalized.
- **Deferred for later:** a built-in Studio code editor, a deep historical backtest engine, and paid code-signing certificates.
<!-- /showcase:roadmap -->

[Detailed Status & Roadmap →](docs/en/roadmap.md)

## Feedback and Partnership

Found a bug, have a question, or want to suggest an improvement? Open an issue on [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Include the exact version, platform, expected behavior, and actual behavior; keep passwords, API keys, and account numbers out of screenshots.

We welcome collaboration around concrete product milestones:
- **Integrations & data:** connectors to trading platforms, brokers, prop firms, and market data feeds.
- **Use cases:** bring examples of working with several agents, trading sessions, and account risk rules.
- **Module sponsorship & guides:** targeted support for roadmap modules and practical guides on agent setup and risk governance.

[Discuss partnership or ask a question in GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
