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
FirstInstall packages on the `stable` channel — [v0.28.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha)

| Platform | Installer | Size | Release date |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.28.0-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha.exe) | 390.5 MiB (409,443,581 bytes) | 2026-12-13 |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) or later | [`GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg) | 587.3 MiB (615,843,912 bytes) | 2026-12-13 |
| macOS — Intel, macOS 14.0 (Sonoma) or later | [`GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg) | 625.3 MiB (655,720,570 bytes) | 2026-12-13 |

```text
GoldenBreeze-FirstInstall-0.28.0-alpha.exe
ec89a743c51e1673142056c2aa236badb90ce9541ccd646a42757bcd332d63a9

GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg
36c570c646668bd13282856446a60cf1b4c57f5c5dd19a428894444bb5f458c8

GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg
e123e2b19255288106098fd855c040c01aced1aa7658ef0216eb8404bc3a1a84
```
<!-- /showcase:installers -->

Not sure which Mac you have? Open Apple menu → About This Mac: an Apple chip (M1 or newer) needs Apple Silicon; an Intel processor needs Intel. The **Source code** archives generated automatically by GitHub are not application installers.

After initial installation, the app finds new versions automatically and installs them via the **“Update”** button with cryptographic signature verification. If the macOS app does not offer an update, download the latest `.dmg` from the table above.

## Verify Authenticity

Before running the installer, verify its `SHA-256` checksum against the checksum block under the download table above to confirm the file matches the published package byte for byte.

Windows (PowerShell):

<!-- showcase:verification-commands -->
```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.28.0-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg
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
**[v0.28.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha)**

- In a conversation about a specific trading agent, the lead agent ATLAS can now read its settings and diagnostics, edit its draft in Studio, and test that draft on historical data. Checking a draft leaves the active strategy unchanged.
- On Windows, you can install Claude Code, Codex, Antigravity, and Kimi Code directly from Settings and confirm sign-in with the provider. On startup, Golden Breeze fetches Antigravity models in the background, keeps your saved selection, and prompts you to refresh the list if it becomes outdated.
- During market analysis, the agent passes up to three relevant excerpts from verified trading library imports to the model. The local log records the IDs of the excerpts sent and separately highlights references to them in the model reasoning.
- Each conversation keeps its own unsent text, reuses the original request ID when retrying after a connection drop, and shows response progress, waiting, and cancellation in chat. ATLAS distinguishes between context trimming and stopping at a provider limit, and logs when part of the context did not fit into the request.
- On the Control Desk, refreshing a connected account no longer clears balance and equity or switches the Prepare button to Connect Account, while disconnecting keeps the Market card size and expanded Checks open. You can narrow the window down to 640 logical pixels to fit half of a 1280-pixel workspace, with long library titles and links wrapping cleanly and search and buttons remaining accessible even when the menu is open.
- Database backups now include the installation ID so your library and conversations stay accessible after moving to an empty profile. Restoring a backup over another owner's profile is blocked.
- If the local server crashes on startup, the app automatically retries launching it once, keeping manual launch and a report with the exit code available if it fails again. Empty logs no longer overwrite the previous server log, request logs hide session verification parameters, and reports mask Windows computer and user names including shortened paths.
- On Windows, the MT5 worker checks group shutdown before starting its own terminal and clears stale records of exited terminals on disconnect and next launch without affecting user terminals. In Settings, MT5 preparation and account status refresh in a single request, Claude sign-in checks once for both status and account details, and background polling pauses while the window is hidden.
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
