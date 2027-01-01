# Golden Breeze

<p align="center">
  <strong>English</strong> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Multi-Agent Trading Platform](assets/brand/golden-breeze-banner-en.svg)

**Multi-agent trading platform for Windows and macOS.**

Set up agents and strategies for MetaTrader 5 accounts. In the Control Desk, you can start and stop trading sessions and see agent decisions, positions, and account status.

[Web Showcase (EN)](https://golden-breeze.cognitorops.com/en/) · [Вебвітрина (UA)](https://golden-breeze.cognitorops.com/uk/) · [Веб-витрина (RU)](https://golden-breeze.cognitorops.com/) · [Historic GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [Changelog (EN)](CHANGELOG.md) · [First Start Guide](docs/en/first-start.md) · [Status & Roadmap](docs/en/roadmap.md) · [Feedback & Partnership](#feedback-and-partnership)

## Download

[Official installer downloads](https://golden-breeze.cognitorops.com/en/#download)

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
One press of **Stop** in the Control Desk stops every agent of the program, not only the selected one:
<!-- /showcase:stop-intro -->

<!-- showcase:stop -->
- New entries are refused at once, the agents' pending entry orders are cancelled at the broker, and the trading loops end. If the broker has not confirmed the cancellation, the Control Desk shows a warning.
- **Position management ends too, including `trailing-stop`.** Open positions stay at the broker with the stop at its last level and the last take-profit. To close a position, use MetaTrader 5.
- If the core does not answer within 30 seconds, the app ends its processes by force. Manual orders and orders of other programs are left alone.
- This applies from version 0.30.0. In 0.29.0 and 0.29.1, **Stop** stops only the selected agent and keeps managing open positions; the core has a separate emergency stop.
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

Full release history since `v0.16.0-alpha` is available in [CHANGELOG.md (EN)](CHANGELOG.md). [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) covers versions up to `v0.31.0-alpha`.

## Limitations

<!-- showcase:requirements -->
- **Alpha status:** the product is in active development; data formats, UI, and features may evolve.
- **macOS requirements:** a Mac with Apple Silicon (M1 or later) and macOS 14.0 or later. Trading also requires desktop MetaTrader 5 from MetaQuotes and Rosetta. Intel Macs are no longer supported.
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
