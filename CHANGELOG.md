# Changelog

User-facing release history for published Golden Breeze releases since `v0.16.0-alpha` (`stable` channel). Dates are publication dates: GitHub Releases up to `v0.31.0-alpha`, the download page from `v0.31.1-alpha`.

Current installers and checksums are on the [official download page](https://golden-breeze.cognitorops.com/en/#download). [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) keeps the notes of versions up to `v0.31.0-alpha` and the packages published there.

## v0.31.3-alpha — 2026-12-30

*Platforms: Windows x64, macOS (Apple Silicon).*

<!-- showcase-release-details -->
The rules of an FTMO account are checked by the agent's own AI core, so a new agent no longer stops at “provider not connected” while its core is connected. The check also repeats by itself.

[Read the release notes](https://golden-breeze.cognitorops.com/downloads/v0.31.3-alpha/release-notes.html#en).
<!-- /showcase-release-details -->

## v0.31.2-alpha — 2026-12-30

*Platforms: Windows x64, macOS (Apple Silicon).*

<!-- showcase-release-details -->
The app opens without waiting for a slow account connection, connected accounts reconnect after a restart, and the macOS update no longer stops at a Keychain question.

[Read the release notes](https://golden-breeze.cognitorops.com/downloads/v0.31.2-alpha/release-notes.html#en).
<!-- /showcase-release-details -->

## v0.31.1-alpha — 2026-12-23

*Platforms: Windows x64, macOS (Apple Silicon).*

<!-- showcase-release-details -->
The Windows installer checks that every file was unpacked before the first launch. MetaTrader 5 setup on macOS and FTMO sign-in are more reliable.

[Read the release notes](https://golden-breeze.cognitorops.com/downloads/v0.31.1-alpha/release-notes.html#en).
<!-- /showcase-release-details -->

## [v0.31.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.31.0-alpha) — 2026-12-21

*Platforms: macOS (Apple Silicon).*

<!-- showcase-release-details -->
[Read the release notes](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.31.0-alpha).
<!-- /showcase-release-details -->

## [v0.30.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha) — 2026-12-20

*Platforms: Windows x64, macOS (Apple Silicon).*

<!-- showcase-release-details -->
[Read the release notes](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha).
<!-- /showcase-release-details -->

## [v0.29.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha) — 2026-12-19

*Platforms: Windows x64.*

<!-- showcase-release-details -->
[Read the release notes](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha).
<!-- /showcase-release-details -->

## [v0.29.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha) — 2026-12-16

*Platforms: Windows x64, macOS (Apple Silicon), macOS (Intel).*

<!-- showcase-release-details -->
[Read the release notes](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha).
<!-- /showcase-release-details -->

## [v0.28.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.2-alpha) — 2026-12-16

*Platforms: Windows x64, macOS (Apple Silicon), macOS (Intel).*

[Read the release notes](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.2-alpha).

## [v0.28.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.1-alpha) — 2026-12-14

*Platforms: macOS (Apple Silicon), macOS (Intel).*

[Read the release notes](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.1-alpha).

## [v0.28.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha) — 2026-12-13

*Platforms: Windows x64, macOS (Apple Silicon), macOS (Intel).*

[Read the release notes](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha).

## [v0.27.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.27.0-alpha) — 2026-12-11

*Platforms: Windows x64 and macOS (Apple Silicon, Intel).*

> **Before starting an agent after updating.** When you click **Start**, the agent trades through its linked account, even if it was previously saved in **Monitoring and analysis · no orders** or **Execution off**. It can submit orders on that account. The agent remains stopped after updating until you start it manually. Account checks and risk limits still apply.

### Added

- Studio has a **Create a strategy** card above the strategy list. It opens the selected agent’s conversation and fills in the instrument and timeframe. You can edit the request before sending it. For an agent with an older identifier, the card explains why a separate conversation is unavailable.
- Regular broker accounts can use the built-in **Standard account (5% daily / 10% total)** risk profile. It limits risk to 0.25% per trade and one open position, with martingale and pyramiding disabled. The daily limit uses the account balance at 00:00 UTC. When the broker data needed to establish that balance is unavailable, the Control Desk names the reason and blocks new entries. Protection of open positions continues.

### Changed

- The Control Desk list puts running agents first, including agents that are protecting positions. Its chart now has **Wide** and **Chart only** modes. Press Esc to return from Chart only.
- Studio’s Passport tab groups the instrument, timeframe and broker symbol. Studio shows the instrument catalog’s status next to **Apply**. The server verifies the instrument for the configuration’s account before making the configuration active. **Save draft** keeps the draft and shows the check result. You can publish a version without applying it from **Versions**.
- Agents trade through the linked account shown in Studio’s Passport. The public agent and account responses omit the retired `execution_mode` field. Older clients can still send it in requests.
- Model pickers in Studio and Settings put recommendations first for the trading agent and the main agent, respectively. Timing estimates are marked separately. The app keeps the model you selected. In Agent Chat, the reasoning control explains whether the provider reports selectable levels or the connection does not support manual selection.

### Fixed

- The Control Desk and Settings distinguish an MT5 connection from permission to trade. An expired account, denied trading permissions or a missing broker confirmation blocks new trades and shows the reason.
- When MT5 finishes connecting after the first request times out, the Control Desk and Settings recognise the result for that account. You can cancel a pending connection. A confirmed session can be reused, and a refusal retains its reason.
- When an agent stops on its own, the Control Desk records the time and reason. A session loss on one account leaves agents on other accounts running.
- **Emergency Core Stop** cancels pending starts and blocks new entries in its scope. When the Control Desk confirms the core stopped, active management, including trailing stops, ends. Open positions and existing broker-side stop-loss and take-profit orders remain in place. If the selected agent cannot be identified, the Control Desk reports an unconfirmed stop. The fallback revokes entry permission for known agents and keeps their position protection running.
- After you click **Stop**, the agent checks its positions with the broker again. Protection ends when that check confirms that no positions remain.
- If a broker response is lost, Golden Breeze checks the broker’s order marker and trade history to identify positions that belong to that send.
- The Control Desk refreshes its agent list automatically. Its decision history shows decisions from earlier versions of the selected agent on the selected account. The latest decision in the summary belongs to the current configuration.
- Agent Chat accounts for other running agents when it reports whether the local session is busy.
- The risk card and program details show the same figures and observation time. Stale readings are labelled. After reconnecting, the Control Desk waits for a reading from the current connection before showing current risk figures.
- Studio and Agent Chat automatically confirm an exact broker-symbol match when there is only one. When the connection is unavailable, they explain why the saved binding cannot be checked.
- Replay keeps the strategy draft’s account and instrument and shows the result or error next to the Start button. Select **Read available broker range** to use a range based on the broker’s history. A strategy created in Agent Chat can be checked and applied when other agents already exist.
- Reapplying the same published Studio version across a daylight saving time change preserves the agent’s existing decision history and position tracking.
- The sidebar’s **Add agent** button opens creation from Studio and other sections. The chat shortcut returns to the main conversation. Fast switches keep the latest selection, and a failed history load can be retried without losing the draft.
- The Control Desk event log now names a timeout when the agent’s model takes too long to reply. Navigating from Prop Firms to Settings asks once before discarding unsaved changes.
- Settings lists unconfirmed daily risk calculations among the data removed when you delete a broker account.

### Updating an existing installation

- The update adds the standard risk profile. Older manually linked prop accounts whose login and server were never recorded can be confirmed in Prop Firms. The previous app version cannot open the migrated data. If you roll back, restore the backup made before the update.

## [v0.26.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha) — 2026-12-09

*Platforms: Windows x64 and macOS (Apple Silicon, Intel).*

Windows users upgrading from `v0.25.2-alpha` also receive the Control Desk and agent memory changes described under `v0.26.0-alpha` below.

### Fixed
- On macOS, Golden Breeze restores a minimized MT5 window before launching the terminal under Wine. The terminal opens without taking focus and no longer shows a black window with a white corner. Other saved window positions are preserved.

## [v0.26.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.0-alpha) — 2026-12-09

*Platforms: macOS (Apple Silicon, Intel).*

### Added
- The Control Desk is rebuilt from two columns of draggable cards: Account and control, Live quote, Market and session context, Positions and orders, Agent work and decisions, and Event log. Trading agents sit in a second-level menu on the left.
- Memory is shown for the selected agent in three areas (Agent memory, General overview, Unassigned archive), with one row of counters and compact entries showing date, time and time zone, trade number, the reason for the decision and, separately, the reason for execution or refusal; older entries load on demand.
- A chat with a trading agent reads that agent's decisions and results only, until another agent is named explicitly.
- When there is no data, the chart card names the exact reason and offers an action: wait, reconnect the account, or open settings.
- The server gives the Control Desk the agent's work phase (starting, running, stopping, position protection only), a risk summary for any account and the moment of the account snapshot.
- Decision reasons in Memory, the state of the one-off market review and the reasons in the readiness row are shown in words in three languages; the original server text stays in the tooltip and in Details.

### Changed
- The Account and control card is compact: a one-line header, a Balance / Equity / Open PnL / Daily limit grid, a single readiness row with a list of checks (the time of the last check comes first) and two buttons, Prepare and Start; after launch only Stop remains. Operation results moved to the decisions card.
- Studio has a single execution mode, trading through the connected account, and no mode selector. An agent saved earlier in observation mode or with execution switched off keeps showing its previous mode and moves to trading only through an explicit button.
- The chart header no longer shows the strategy name or the Beginner / Pro switch; it has two menus, Layers and indicators and Chart view, and a separate Full screen button.
- LLM provider cards in Settings are green when connected and red with a plain-language reason when not. A key that is saved but not verified does not count as connected.
- MT5 account fields in Settings and the market selection block in Studio share one grid and stay aligned on narrow widths and when the language changes.

### Fixed
- Pressing Start no longer resets confirmed readiness to not ready, and a completed Prepare step no longer asks for repetition because of a stale cache; the launch itself still re-checks the conditions live. A lost account session immediately cancels a completed Prepare step.
- An agent whose status could not be computed is shown as no data, not as ready.
- The reason market reading stopped is no longer lost: after the observer fails, the pause names the last reason.
- Re-binding the MT5 terminal after its update accepts only the same generation with all fields equal, or the next generation with a changed terminal file. The terminal and data directory paths must stay as saved; a hard link, symbolic link or reparse point is refused. After a refusal the account process does not stay connected to the terminal and its session is treated as lost.
- Reconnecting after an accepted terminal update no longer fails with a configuration conflict, and a chart session refresh no longer queues behind a trading call.
- Polling the Control Desk while the agent is stopped no longer reads the terminal or writes risk state on every request; the risk summary is built from the current account connection and does not show numbers from a previous one.
- Broker error texts in decision memory hide account numbers and paths, including paths with spaces; the message after a path stays readable.
- The Memory feed no longer loses or duplicates entries during background refresh and does not bring back the Load more button after the end of the feed.
- An LLM provider card follows the fresh server answer: red right after signing out of the CLI, green after signing in.
- macOS: the updated official MetaTrader 5 package is recognised and the terminal is verified to start after LiveUpdate before a new account terminal is prepared.
- macOS: with the Wine 11.7 of MetaTrader 5.app, a running terminal copy is recognised, so the check that exactly one terminal of the account is running no longer fails for a terminal that is running and readable.
- *Note:* `v0.25.0-alpha`, `v0.25.1-alpha` and `v0.25.2-alpha` were not published for macOS, so their macOS user-facing changes arrive with this release.

## [v0.25.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha) — 2026-12-09

*Platforms: Windows x64.*

### Added
- Settings and Studio → Core show CLI model recommendations with an explanation based on measured results (quality on reference scenarios, fit to the timeframe budget and quota state) and an explicit Measure button; the model you selected is never replaced automatically.

### Fixed
- Starting continuous observation uses the selected agent, even after a previously selected agent is deleted. If no agent is selected, the request is refused. Observation does not authorize trading.
- *Note:* `v0.25.0-alpha` and `v0.25.1-alpha` were not published, so their Windows user-facing changes arrive with this release.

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
