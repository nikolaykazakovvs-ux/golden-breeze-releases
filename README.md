# Golden Breeze

<p align="center">
  <strong>English</strong> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Multi-Agent Trading Platform](assets/brand/golden-breeze-banner-en.svg)

**Multi-agent trading platform for Windows and macOS.**

Set up agents and strategies for MetaTrader 5 accounts. In the Control Desk, you can start and stop trading sessions and see agent decisions, positions, and account status.

[Web Showcase (EN)](https://golden-breeze.cognitorops.com/en/) · [Вебвітрина (UA)](https://golden-breeze.cognitorops.com/uk/) · [Веб-витрина (RU)](https://golden-breeze.cognitorops.com/) · [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [Changelog (EN)](CHANGELOG.md) · [First Start Guide](docs/en/first-start.md) · [Status & Roadmap](docs/en/roadmap.md) · [Feedback & Partnership](#feedback-and-partnership)

## Download

[Official installer downloads](https://golden-breeze.cognitorops.com/en/#download). The versions and links below are an archive of GitHub Releases, not the current installer list.

<!-- showcase:installers -->
FirstInstall packages on the `stable` channel — [v0.29.1-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha) · [v0.30.0-alpha · macOS (Apple Silicon)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha) · [v0.29.0-alpha · macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha)

| Platform | Installer | Size | Release date |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.29.1-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.29.1-alpha/GoldenBreeze-FirstInstall-0.29.1-alpha.exe) | 390.5 MiB (409,487,912 bytes) | 2026-12-19 |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) or later | [`GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.30.0-alpha/GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg) | 584.4 MiB (612,831,923 bytes) | 2026-12-20 |
| macOS — Intel, macOS 14.0 (Sonoma) or later | [`GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.29.0-alpha/GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg) | 625.4 MiB (655,810,658 bytes) | 2026-12-16 |

```text
GoldenBreeze-FirstInstall-0.29.1-alpha.exe
abe2fb6d7a5c8c9b796cf4f38277504f9c21992643664503dc8d4bae8812e1b0

GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg
1b58e21a044d19eb9519fb4299899aee0284bc64c36e172847e263787f2a9cb5

GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg
4acd9f54fa30e1a096ce69da0c49789f7d615c882fea9f388152850bbac7637a
```
<!-- /showcase:installers -->

Not sure which Mac you have? Open Apple menu → About This Mac: an Apple chip (M1 or newer) needs Apple Silicon; an Intel processor needs Intel. The **Source code** archives generated automatically by GitHub are not application installers.

After initial installation, the app finds new versions automatically and installs them via the **“Update”** button with cryptographic signature verification. If the macOS app does not offer an update, download the latest `.dmg` from the table above.

## Verify Authenticity

Before running the installer, verify its `SHA-256` checksum against the checksum block under the download table above to confirm the file matches the published package byte for byte.

Windows (PowerShell):

<!-- showcase:verification-commands -->
```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.29.1-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg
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
- **Review a draft with ATLAS.** In a trading agent’s chat, ask ATLAS to edit the draft in Studio and check its signals on saved market data. The check leaves the active strategy in place.
<!-- /showcase:features -->

## What's New in This Release

<!-- showcase:release-notes -->
[Release notes · v0.29.1-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha)

[Release notes · v0.30.0-alpha · macOS (Apple Silicon)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha)

[Release notes · v0.29.0-alpha · macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha)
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
- **TradeLocker readiness checks (Planned).** For TradeLocker, we plan to check connectivity, the availability of account and market data, and which trading operations are permitted.
<!-- /showcase:roadmap -->

[Detailed Status & Roadmap →](docs/en/roadmap.md)

## Feedback and Partnership

Found a bug, have a question, or want to suggest an improvement? Open an issue on [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Include the exact version, platform, expected behavior, and actual behavior; keep passwords, API keys, and account numbers out of screenshots.

We welcome collaboration around concrete product milestones:
- **Integrations & data:** connectors to trading platforms, brokers, prop firms, and market data feeds.
- **Use cases:** bring examples of working with several agents, trading sessions, and account risk rules.
- **Module sponsorship & guides:** targeted support for roadmap modules and practical guides on agent setup and risk governance.

[Discuss partnership or ask a question in GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
