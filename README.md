# Golden Breeze

<p align="center">
  <strong>English</strong> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Multi-Agent Trading Platform](assets/brand/golden-breeze-banner-en.svg)

**Multi-agent trading platform for Windows and macOS.**

Set up agents and strategies for MetaTrader 5 accounts. In the Control Desk, you can start and stop trading sessions and see agent decisions, positions, and account status.

[Web Showcase (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Вебвітрина (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Веб-витрина (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [Release v0.25.2-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha) · [Release v0.26.1-alpha · macOS](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha) · [Changelog (EN)](CHANGELOG.md) · [First Start Guide](docs/en/first-start.md) · [Status & Roadmap](docs/en/roadmap.md) · [Feedback & Partnership](#feedback-and-partnership)

## Download

Golden Breeze is available on the `stable` channel: **[v0.25.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha)** for Windows x64 and **[v0.26.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha)** for macOS (Apple Silicon and Intel).

| Platform | Installer | Size |
|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.25.2-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.25.2-alpha/GoldenBreeze-FirstInstall-0.25.2-alpha.exe) | 389.9 MiB (408,837,340 bytes) |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) or later | [`GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.1-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg) | 586.4 MiB (614,835,011 bytes) |
| macOS — Intel, macOS 14.0 (Sonoma) or later | [`GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.1-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg) | 624.7 MiB (655,006,125 bytes) |

```text
GoldenBreeze-FirstInstall-0.25.2-alpha.exe
48cfcb8abc20377abb9ced7a6e78992f6a023ca95e8b60d8ed081d729970fd48

GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg
115b7ef8949d05e93fb4fc07289bf22df7cf9b775ad81a01c8681be2fd4c7b94

GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg
6d40e6a79b46431979d6fd583437ed33cfd763347e869c1fa2752c24657a8f09
```

Not sure which Mac you have? Open Apple menu → About This Mac: an Apple chip (M1 or newer) needs Apple Silicon; an Intel processor needs Intel. The **Source code** archives generated automatically by GitHub are not application installers.

After initial installation, the app finds new versions automatically and installs them via the **“Update”** button with cryptographic signature verification. If the macOS app does not offer an update, download the latest `.dmg` from the table above.

## Verify Authenticity

Before running the installer, verify its `SHA-256` checksum against the checksum block under the download table above to confirm the file matches the published package byte for byte.

Windows (PowerShell):

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.25.2-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg
```

**Windows:** the `.exe` installer is not signed with a paid Authenticode certificate, so Windows SmartScreen may show a warning. Once `SHA-256` matches, choose *“More info” → “Run anyway”*. On Windows 11 with *Smart App Control* enabled, unsigned executables are blocked by the OS.

**macOS:** the `.dmg` image has no code signature, and the app uses the project's own certificate without an Apple Developer ID or Apple notarization. On first launch, dismiss the warning, open System Settings → Privacy & Security, and click **“Open Anyway”**.

## Quick Start

1. **Install the app.** On Windows, run the `.exe` (no separate Python needed). On macOS, open the `.dmg`, copy `Golden Breeze.app` to Applications, and confirm first launch.
2. **Prepare MetaTrader 5 (for trading).** On Windows, the installer includes everything needed to run the app—connect your MT5 account (Demo or Real) in Settings. On macOS, install desktop MetaTrader 5 from MetaQuotes or your broker (the App Store mobile version does not work), sign in once, and install Rosetta on Apple Silicon (`softwareupdate --install-rosetta`).
3. **Connect an AI core.** In **Settings → Cores**, connect your preferred provider (Claude CLI, Codex CLI, Antigravity CLI, Kimi CLI, OpenAI/Claude/Gemini/OpenRouter APIs, or local Ollama).
4. **Connect an account and configure an agent.** Add an MT5 account (Demo or Real), choose your symbol, strategy, and risk limits in **Agent Studio**, and apply the configuration.
5. **Start trading.** In the **Control Desk**, optionally run “One-shot market check (no trades)”, review readiness, and click **“Start”**. Installing or opening the app never opens trades automatically.

[Detailed Installation & First Start Guide →](docs/en/first-start.md)

## How to Stop

The Control Desk separates normal stopping, position management, and emergency shutdown:

- **“Stop”** halts new entries while keeping protection and `trailing-stop` active on open positions until the broker confirms zero open positions.
- **Revoking order permission** and **closing positions** are separate explicit actions.
- **Emergency Core Stop** (with two-step confirmation) stops the core immediately, including `trailing-stop` monitoring. It does not close open positions, and broker-side stop-loss and take-profit orders remain in place.

## What It Can Do

- **Graphical Control Desk:** live MT5 candle chart with strategy overlays, marks for signals, AI decisions, and broker trades, a “Strategy → Core → Broker” decision breakdown, balance, equity, and an event feed.
- **Parallel trading agents:** multiple agents run simultaneously, each account uses its own background MT5 terminal, and agents on the same account share unified risk control.
- **Agent Studio & strategy catalog:** built-in and custom versioned strategies with archiving, risk settings, prop-firm rules (FTMO), and **Replay** signal checks on saved history.
- **Agent Chat & Knowledge Library:** works with any connected AI core, supports attachments (images, `PDF`, `DOCX`, tables, short videos), a built-in Knowledge Library with citations, live web search, and one-click Python strategy generation into the catalog.
- **Interface & maintenance:** trilingual UI (`RU` · `UA` · `EN`), light and dark themes, background updates via **“Update”** with rollback on failure, and one-click anonymized diagnostic reports (`#GB-XXXXXX`) from the About window.

## What's New in This Release

**v0.26.1-alpha · macOS (Apple Silicon and Intel)**

- macOS: a MetaTrader 5 terminal copy started by the program no longer opens as a black window with a white corner. The terminal is now started with a normal, non-activating window, and a copy whose saved window state is minimized gets a normal placement on the primary work area before launch. A window placement set by the user is not touched.

**v0.26.0-alpha · macOS (Apple Silicon and Intel)**

- The Control Desk is rebuilt from two columns of draggable cards (account and control, live quote, market and session context, positions and orders, agent work and decisions, event log); trading agents sit in a second-level menu on the left.
- Memory is shown per selected agent (agent memory, general overview, unassigned archive) with date, time zone, trade number and the reason for each decision; the agent chat reads only that agent's decisions until another is named.
- The chart card names the exact reason when there is no data and offers an action; LLM provider cards show connected (green) or not connected with a reason (red).
- Fixes: Start no longer resets confirmed readiness, an agent with unknown status shows “no data” instead of “ready”, MT5 terminal rebinding after a terminal update is verified more strictly, and broker error texts in memory hide account numbers and paths.
- Also for macOS: a running MetaTrader 5 terminal under Wine 11.7 and the updated official MetaTrader 5 package are recognised.

**v0.25.2-alpha · Windows x64**

- Settings and Studio → Core show CLI model recommendations based on measured results (quality, fit to the timeframe budget, quota state) with an explicit “Measure” button; your chosen model is never replaced automatically.
- Starting continuous observation uses the selected agent even after a previously selected agent is deleted; with no agent selected the request is refused, and observation does not authorize trading.

**v0.24.0-alpha · Windows x64 · macOS (Apple Silicon and Intel)**

- Settings -> Cores -> OpenRouter API now includes `openrouter/free` for a zero-cost start (API key required; never falls back to a paid model).
- FTMO MT5 accounts preserve closed market bars across confirmed session breaks and scheduled maintenance windows while rejecting unexpected intraday gaps.
- Safe stop checks managed positions across every connected account before starting an update.
- On Windows, the update and rollback window uses the frameless app card theme, and rollback verification and journal lock handling are strengthened on macOS and Windows.

**v0.23.0-alpha · Windows x64 and macOS**

- The live chart in the Control Desk now has timeframes from M1 to D1, eight chart types, indicators and full-screen mode. Each agent remembers its chart settings on this computer. Changing the chart timeframe keeps the strategy on its own timeframe.
- New strategies written in chat include a drawing generated from their rules. The Strategy layers switch shows or hides that drawing while trade markers remain visible.

- Updating Windows from 0.22.6 also brings improvements from earlier versions. You can add another account while an agent is running, and the rollback window keeps showing which program is holding the installation folder.

**v0.22.9-alpha (December 4, 2026, macOS):**

- **A running agent no longer blocks other accounts and agents:** while an agent is trading, you can add and connect other trading accounts, edit accounts where no agent is running, create new agents in Settings, and open a new acceptance campaign for the selected agent. Running agents, their passwords and permissions are not affected. The account of a running agent stays protected, and adding another row for the same broker account is still rejected. Shared model-provider settings stay locked while any agent is running.
- **Chat time limit follows the thinking level:** a chat turn on the Antigravity CLI core now gets a time limit based on the thinking level in the model name; for `…-xhigh` models it is 420 seconds per call instead of 180. Previously a call in which the agent writes a strategy could be cut off by time.
- **Rollback window no longer goes blank:** the “Restoring the previous version” window no longer turns empty before the app closes; the message about unreadable data appears on the page that is already shown, without reloading it.

**v0.22.8-alpha (December 3, 2026, macOS):**

- **Rollback page stays visible:** the “Restoring the previous version” page now stays on screen for at least 1.5 seconds, so it no longer disappears before you can see it during a fast rollback.
- **Accurate recovery window:** after an update, the recovery window no longer reports three failed launches after a single failure. When startup fails early, it recommends restoring the previous version; if a rollback did not finish, it says “Repeat the rollback”; if no previous version is installed, it says so and does not suggest a rollback.
- **Included v0.22.7-alpha changes:** because v0.22.7-alpha was not published, macOS users updating from v0.22.6-alpha also get in-window rollback (“Restoring the previous version”) with automatic relaunch, and order comments no longer name the account type. If rollback fails after the app closes, opening Golden Breeze shows the recovery window to repeat the rollback.

**v0.22.6-alpha (December 2, 2026, Windows x64 and macOS):**

- **MT5 execution:** use **“Start”** to run the agent. When the strategy generates an order, the agent uses the bound Demo or Real account, whose type is shown next to the agent. Agents saved in “MT5 Demo” mode continue to work.
- **Clear broker rejections:** when the broker rejects an order, the Control Desk log shows the rejection reason and code.
- **Fast terminal session recovery:** if the terminal session stops responding, the app stops trading on that account within seconds and restores the session automatically without auto-resuming trading; closing an idle terminal immediately shows “Terminal closed”.
- **macOS updater and rollback fixes:** improved detection of a running app through symbolic links and repeatable rollback with data restoration.
- **For Windows users:** because `v0.22.4-alpha` and `v0.22.5-alpha` were macOS-only, their improvements (terminal session tracking, MT5 login refusal reasons, Microsoft Store Codex CLI support, Studio “Risk” tab, and update-waiting status) arrive on Windows in `v0.22.6-alpha`.

Full release history since `v0.16.0-alpha` is available in [CHANGELOG.md (EN)](CHANGELOG.md) and on [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## Limitations

- **Alpha status:** the product is in active development; data formats, UI, and features may evolve.
- **macOS trading requirements:** requires desktop MetaTrader 5 from MetaQuotes and Rosetta on Apple Silicon.
- **Replay is not a backtest:** Replay counts strategy signals on historical bars only and does not simulate order fills, profit, or returns.
- **Paper-trading mode:** a user-facing paper-trading mode is not yet available in the app.
- **Data compatibility:** after upgrading to `v0.18` or newer, returning to `v0.17.3` or earlier requires restoring a backup made before the update.

*Historical analysis or demo-account performance does not guarantee similar results on a real account. Golden Breeze does not guarantee profitability.*

## Roadmap

- **Multi-agent portfolio governance:** coordinating specialized trading agents across symbols and sessions, capital allocation, and portfolio-wide drawdown control.
- **More trading platforms:** expanding broker and prop-firm adapters, including a dedicated **TradeLocker** integration (currently MetaTrader 5 and FTMO are supported).
- **Saved agent workflows:** reusable multi-step routines for readiness checks, market analysis, and ongoing risk reviews.
- **Access tiers & licensing:** designing access keys for future tiers (`Free` / `Pro` / `Tester`); pricing and terms are not finalized.
- **Deferred for later:** a built-in Studio code editor, a deep historical backtest engine, and paid code-signing certificates.

[Detailed Status & Roadmap →](docs/en/roadmap.md)

## Feedback and Partnership

Found a bug, have a question, or want to suggest an improvement? Open an issue on [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Include the exact version (`0.25.2-alpha` on Windows or `0.26.1-alpha` on macOS), platform, expected behavior, and actual behavior; keep passwords, API keys, and account numbers out of screenshots.

We welcome collaboration around concrete product milestones:
- **Integrations & data:** connectors to trading platforms, brokers, prop firms, and market data feeds.
- **Use cases:** bring examples of working with several agents, trading sessions, and account risk rules.
- **Module sponsorship & guides:** targeted support for roadmap modules and practical guides on agent setup and risk governance.

[Discuss partnership or ask a question in GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
