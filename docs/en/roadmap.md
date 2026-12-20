# Golden Breeze capabilities and roadmap

**Language / Мова / Язык:** **English** · [Українська (docs/uk/roadmap.md)](../uk/roadmap.md) · [Русский (docs/roadmap.md)](../roadmap.md)

Golden Breeze is a trading platform where multiple AI agents can analyze markets, make trading decisions, send orders, and manage positions within user-defined risk limits.

[Installation and first start](./first-start.md) · [Changelog (EN)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/blob/main/CHANGELOG.md)

<!-- showcase:release-overview -->
FirstInstall packages on the `stable` channel — [v0.29.1-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha) · [v0.30.0-alpha · macOS (Apple Silicon)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha) · [v0.29.0-alpha · macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha)

## Available capabilities
<!-- /showcase:release-overview -->

<!-- showcase:available -->
- **MT5 chart and decision details.** Version 0.23.0 lets you switch timeframes from M1 to D1, add indicators and toggle the strategy’s drawing.
- **Trading agents.** Set the strategy, instrument, account, and risk limits in Studio. In the Control Desk, select **Start** to let an agent send orders through its assigned account. MetaTrader 5 (MT5) Demo and Real accounts are supported. Signing in to FTMO applies the program’s risk rules.
- **Agents running in parallel.** Each agent has its own trading cycle. Agents on the same account share risk limits. The app runs a separate background MT5 instance for each account. If a connection drops and is restored, start trading again manually.
- **Market and decisions.** The Control Desk shows live MT5 candles, the active strategy’s levels, signals, agent decisions, trades, and positions. The one-shot market check analyzes closed candles without sending orders.
- **Strategies.** In Studio you can choose a built-in strategy or a version from your catalog. Chat can help write a Python strategy. Replay shows how signals behave on saved market data. Run Replay successfully to make your strategy available for selection in Studio if it uses the new format. Calculating historical trade performance requires a separate tool.
- **Chat and research.** Chat works with a connected AI core, files, the knowledge library, and web search. Sources and platform data used are shown beneath responses. The trading agent running in the Control Desk makes execution decisions.
- **App.** The interface is available in English, Ukrainian, and Russian. Updates download in the background. In the About window, you can see the version, install an update, or create an anonymized diagnostic report.
- **Review a draft with ATLAS.** In a trading agent’s chat, ask ATLAS to edit the draft in Studio and check its signals on saved market data. The check leaves the active strategy in place.
<!-- /showcase:available -->

## Planned

<!-- showcase:planned -->
- **Portfolio and capital management.** Coordinate agents across instruments and sessions, allocate capital, and limit portfolio drawdown.
- **More platforms.** Add a dedicated TradeLocker connection and expand the catalog of trading platforms and prop firms.
- **Saved workflows.** Repeat sequences of actions for agent setup, market research, and risk management.
- **TradeLocker readiness checks.** For TradeLocker, we plan to check connectivity, the availability of account and market data, and which trading operations are permitted.
<!-- /showcase:planned -->

## In design

<!-- showcase:in-design -->
- **Licensing.** Free, Pro, and Tester access levels, keys, and device binding. Pricing and sales terms are pending approval.
<!-- /showcase:in-design -->

## Deferred

<!-- showcase:deferred -->
- A built-in Studio code editor and a historical backtesting engine with dataset management.
- A Windows Authenticode publisher certificate and a custom domain.
<!-- /showcase:deferred -->

[Propose a partnership or leave feedback](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
