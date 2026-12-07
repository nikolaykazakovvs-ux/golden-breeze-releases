# Changelog

User-facing release history for published Golden Breeze releases from `v0.16.0-alpha` through `v0.24.0-alpha` (`stable` channel). Dates reflect public GitHub Releases publication dates.

Full release packages and checksums are available on [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## [v0.24.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.24.0-alpha) — 2026-12-07

*Platforms: Windows x64, macOS (Apple Silicon, Intel).*

### Added
- Settings -> Cores -> OpenRouter API now lists `openrouter/free` as the zero-cost model option (requiring a free key, without paid model fallback).

### Changed
- The Windows update and rollback window uses a frameless card matching the Golden Breeze light theme with step progress and full DPI redraw.

### Fixed
- On FTMO MT5 accounts, market-data projection, readiness checks, and strategy validators preserve pre-break closed bars across confirmed session breaks and scheduled maintenance windows while rejecting unexpected gaps during trading hours.
- Safe stop verifies managed positions across every connected account before permitting an update.
- Rollback checks and error reporting are strengthened on both macOS and Windows, and `gb-swap.exe` retries transient file locks when writing `journal.json`.

## [v0.23.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.23.1-alpha) — 2026-12-05

*Platforms: Windows x64, macOS (Apple Silicon, Intel).*

### Fixed
- Checking a running account in Settings keeps the agent's active connection.
- The rollback window now shows the full text and progress bar.

## [v0.23.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.23.0-alpha) — 2026-12-04

*Platforms: Windows x64, macOS (Apple Silicon, Intel).*

### Added
- The live chart in the Control Desk now has timeframes from M1 to D1, eight chart types, indicators and full-screen mode. Each agent remembers its chart settings on this computer. Changing the chart timeframe keeps the strategy on its own timeframe.
- New strategies written in chat include a drawing generated from their rules. The Strategy layers switch shows or hides that drawing while trade markers remain visible.
- Updating Windows from 0.22.6 also brings improvements from earlier versions. You can add another account while an agent is running, and the rollback window keeps showing which program is holding the installation folder.

## [v0.22.9-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.9-alpha) — 2026-12-04

*Platforms: macOS (Apple Silicon, Intel).*

### Fixed
- A running agent no longer blocks adding and connecting other trading accounts, editing accounts where no agent is running, creating new agents in Settings, or opening a new acceptance campaign for the selected agent. The work, passwords and permissions of running agents are not affected; the account of a running agent and its matching broker account stay protected, and adding another row for the same broker account is still rejected. Shared model-provider settings stay locked while any agent is running.
- A chat turn on the Antigravity CLI core now gets a time limit based on the thinking level in the model name: `…-xhigh` models get 420 seconds per call instead of 180. Previously a call in which the agent writes a strategy could be cut off by time.
- The “Restoring the previous version” window no longer turns empty before the app closes: the message about unreadable data appears on the already shown page without reloading it.

## [v0.22.8-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.8-alpha) — 2026-12-03

*Platforms: macOS (Apple Silicon, Intel).*

### Fixed
- The “Restoring the previous version” page now stays on screen for at least 1.5 seconds; on a fast rollback the app could previously close within a few dozen milliseconds of the page loading, before it could be seen.
- After an update, the recovery window no longer says “Three launches in a row failed” when only one attempt failed. When the launch stops before the server, the window recommends restoring the previous version; when the rollback did not complete, it says “Repeat the rollback”; if there is no previous version on the computer, it says so and does not suggest a rollback.
- *Note:* `v0.22.7-alpha` was not published, so its macOS user-facing changes arrive with this release: the rollback runs in the program's own “Restoring the previous version” window and the previous version reopens by itself, instead of the app disappearing; the order comment no longer names the account type. Known limitation: if the helper fails after the app has closed, the app does not reopen by itself; opening Golden Breeze then shows the recovery window, which offers to repeat the rollback.

## [v0.22.6-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.6-alpha) — 2026-12-02

*Platforms: Windows x64, macOS (Apple Silicon, Intel).*

### Changed
- Renamed the Control Desk trading launch button to **“Start”**.
- Unified MetaTrader 5 order execution for both `Demo` and `Real` accounts: use **“Start”** to run the agent on its bound account. When the strategy generates an order, the agent sends it through that account session, while the broker-reported account type is shown as a badge. Existing agents saved with “MT5 Demo” mode work without recreation.

### Fixed
- Broker order rejections now display the broker's reason and rejection code in the Control Desk log.
- When an account terminal session stops responding, the app stops trading on that account within seconds and restores the session automatically without auto-resuming trading; **Connect** rebuilds the session and **Disconnect** completes cleanly.
- Closing an idle account's terminal window immediately updates the Control Desk status to “Terminal closed”.
- Fixed risk-profile binding for second and subsequent connected accounts, and updated Donchian/ATR strategies to work regardless of account type badge.
- Fixed macOS updater and rollback handling when the app path passes through a symbolic link, and made repeatable rollback with data restoration work cleanly.
- *Windows x64 note:* since `v0.22.4-alpha` and `v0.22.5-alpha` were macOS-only, their changes also arrive on Windows in this release (including first-time MT5 setup on a new PC, Microsoft Store Codex CLI detection, and the Studio “Risk” tab).

## [v0.22.5-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.5-alpha) — 2026-12-02

*Platforms: macOS (Apple Silicon, Intel).*

### Fixed
- Automatically detects unexpected MetaTrader 5 terminal restarts within a second, halts trading, restores the connection, and checks open positions on the new session without resuming trading automatically.
- Shows clear status messages while a session is lost or recovering, with **Reconnect** and **Disconnect** actions available during recovery.
- Displays the actual MetaTrader refusal reason when an account login fails.
- Prevented Control Desk freezes while an account terminal is connecting and stopped the chart from restarting on a closed terminal.
- Removed full account numbers and balances from application logs.

## [v0.22.4-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.4-alpha) — 2026-12-01

*Platforms: macOS (Apple Silicon, Intel).*

### Fixed
- The account card in Settings now updates automatically when an MT5 terminal session ends instead of keeping stale “Connected” status and balance.
- While an update waits for a safe stop, the Control Desk clearly indicates that an update is in progress and blocks starting agents until it finishes.
- The update window immediately shows preparation progress after clicking **“Update”**, and installed logs record fuller service events for support.

## [v0.22.3-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.3-alpha) — 2026-11-30

*Platforms: Windows x64, macOS (Apple Silicon, Intel).*

### Added
- **Settings → Cores** now displays a masked view of each connected API key (Claude SDK, Gemini SDK, OpenAI API, OpenRouter), its storage location, and provider verification status (“accepted by the provider”, “saved, not verified”, or “rejected by the provider”).

### Fixed
- **Refresh models** and **Save and verify** report concrete HTTP refusal reasons and no longer save keys that fail verification.
- Agent Studio reflects the same key status and no longer offers cores with rejected keys as connected.

## [v0.22.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.2-alpha) — 2026-11-29

*Platforms: Windows x64, macOS (Apple Silicon, Intel).*

### Changed
- Background market reading starts as soon as an account is connected and an agent configuration is applied, so candles are ready immediately when opening the Control Desk.
- Switching sections, minimizing the window, or starting and stopping trading no longer resets the chart, zoom, or visible range; missed candles backfill automatically.

### Fixed
- On macOS, an open disk image (such as an installer `.dmg`) no longer blocks market reading or leaves the chart stuck on “Starting market reading…”.
- The chart distinguishes between “history is not ready yet” and “no fresh quotes”, showing “Ticks stopped” only when the market is open and no tick arrives for over a minute.

## [v0.22.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.1-alpha) — 2026-11-29

*Platforms: Windows x64.*

### Fixed
- Automatically detects when an account's MetaTrader 5 window is closed and updates the account card status instead of staying “Connected”.
- Replaced generic expired-demo guesses on MT5 login refusal with a clear prompt to verify account number, password, and server.
- One-click updates now proceed smoothly even when the local server is busy, with a banner showing what it is waiting for.
- Preserved algorithmic trading permission in managed MT5 copies after account reconnection, and marked stale readiness checks for re-verification.

## [v0.22.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.0-alpha) — 2026-11-28

*Platforms: macOS (Apple Silicon, Intel).*

### Added
- First public macOS packages (`mac-arm64` and `mac-x64`, requiring **macOS 14.0 (Sonoma) or later**), bundling the desktop runtime, macOS menu bar and shortcuts, background tray indicator, safe-stop on quit, and built-in verified update and rollback.
- Support for running MetaTrader 5 accounts on macOS via the official desktop `MetaTrader 5.app` from MetaQuotes (with Rosetta on Apple Silicon) and automatic discovery of installed provider CLIs.

## [v0.21.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.21.1-alpha) — 2026-11-26

*Platforms: Windows x64. First public release of v0.21 content (`v0.21.0-alpha` was not published to users).*

### Added
- The built-in “Breakout with multi-timeframe confirmation” strategy now supports broker-suffixed gold symbols (such as `XAUUSD.a` or `XAUUSDm`, M5 timeframe).
- Built-in strategies are listed in Agent Studio immediately after installation before an account is connected.
- The main chat agent can read platform data (strategy catalog, authored strategy code/parameters, agent settings, decisions, and closed trades) in read-only mode, showing what it read in a “Platform data” card without ever trading or launching agents.

### Changed
- Simplified the chat interface, added a **Stop** button during generation, collapsible conversation list, auto-growing input field, and non-destructive Studio-to-chat prompts.

### Fixed
- New agent drafts preselect the base strategy automatically.
- Chat works on any connected AI core without false “Claude CLI not found” warnings, extends wait limits for deeper thinking levels (up to 10 minutes), and reports concrete error reasons.

## [v0.20.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.20.0-alpha) — 2026-11-26

*Platforms: Windows x64.*

### Fixed
- Knowledge Library source cards under chat answers now cite the exact document sections the agent actually read, listing search hits that were not opened separately.
- Included server-side foundations for a future paper-trading simulator (not yet exposed as a user-facing mode in the UI).

## [v0.19.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.19.2-alpha) — 2026-11-26

*Platforms: Windows x64.*

### Fixed
- Account capability checks now read accounts connected through their own background MT5 process instead of reporting “broker disconnected”.
- Refreshed account-type checks and Demo/Real labels immediately after reconnecting an account.
- Included commission reserve in the repeated pre-order risk check before sending an order.
- Displayed user-written strategy calculations in the Control Desk live chart “1. Strategy” breakdown and bound Service Checks and execution permissions to the selected agent.

## [v0.19.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.19.1-alpha) — 2026-11-25

*Platforms: Windows x64. First public release of v0.19 (`v0.19.0-alpha` was not published separately).*

### Added
- **Graphical Control Desk:** live MetaTrader 5 candle chart with zoom and history scrolling, strategy overlays, marks for signals, AI core decisions, and broker-confirmed trades, open-position lines with `trailing-stop` steps, and a “Strategy → Core → Broker” decision breakdown.
- **Live Quote**, **Market & Session Context** (auto-refreshing), and **Event Feed** cards, plus a session-oriented Control Desk layout with targeted agent stop controls.

### Fixed
- Restored broker order delivery for account-bound agents by recalculating risk from fresh quotes before sending, and fixed readiness and account-mode checks for accounts running on their own background MT5 process.

## [v0.18.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.18.1-alpha) — 2026-11-24

*Platforms: Windows x64.*

### Fixed
- Corrected recognition of paid FTMO evaluation stages and distinguished provider error pages from network outages in the sign-in window.
- Prevented an ordinary **Stop** requested during agent startup from being lost, and kept provider settings and diagnostics accessible while open positions remain under protection.
- Fixed strategy cards to display actual passed check counts and exact version names.

## [v0.18.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.18.0-alpha) — 2026-11-23

*Platforms: Windows x64.*

### Added
- Parallel trading cycles for multiple agents, each with its own account snapshot and a pinned running-agents strip in the Control Desk.
- Shared risk control across agents operating on the same account, and dedicated background MT5 instances per account that do not interfere with the user's own MT5 terminal.

### Changed
- **Data format note:** upgrading to `v0.18.0-alpha` or later updates the local data format; returning to `v0.17.3-alpha` or earlier requires restoring a pre-update backup.

## [v0.17.3-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.17.3-alpha) — 2026-11-22

*Platforms: Windows x64.*

### Added
- Displayed connected account balance and equity in the Control Desk.
- Added a **Create API key** button on API provider cards (opens the provider's official page in the browser) and **Refresh models** for API providers and Ollama.

### Fixed
- Fixed Claude API operation in Agent Chat and the trading cycle.

## [v0.17.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.17.2-alpha) — 2026-11-20

*Platforms: Windows x64.*

### Fixed
- Eliminated flashing console windows during background CLI calls on Windows.

## [v0.17.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.17.1-alpha) — 2026-11-20

*Platforms: Windows x64.*

### Changed
- Streamlined the Control Desk layout: kept action messages inside the action panel, folded readiness checks under “Details (N/N)”, enabled on-demand MT5 connection from Settings, and moved emergency core stop into a separate block with two-step confirmation.

## [v0.17.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.17.0-alpha) — 2026-11-19

*Platforms: Windows x64.*

### Added
- Main Agent Chat now supports any enabled AI core from Settings (**Claude CLI**, **Codex CLI**, **Antigravity CLI**, **Kimi CLI**, **OpenAI / Claude / Gemini / OpenRouter APIs**, or local **Ollama**) with a split “Core / Model / Thinking” selector and isolated CLI execution.
- Decision memory split into four categories (accepted trades, HOLD/waiting, rejected by risk, core errors) with a bot activity log in Memory and recent events in the Control Desk.
- Removed the manual “Behavior Review” step for strategies on FTMO accounts (an internal app admission rule).

## [v0.16.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.16.0-alpha) — 2026-11-18

*Platforms: Windows x64.*

### Added
- **About** window in the Control Desk showing build version, short revision, channel, build date, update controls, bundled “What's new”, and server/memory connectivity checks.
- One-click anonymized diagnostic report (`#GB-XXXXXX`) available from the About window and from startup/update failure recovery windows, automatically masking personal paths, usernames, keys, passwords, and account numbers.

### Changed
- Replaced the full-screen update overlay with background download progress in the left menu, a once-per-session **Update / Later** prompt, and seamless restart during normal updates.
- Redesigned the FTMO sign-in window into a compact single-column view with reliable two-phase session verification and theme-synced startup and recovery screens.
