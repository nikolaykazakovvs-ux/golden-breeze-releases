# Installation & First Start

**Language / Мова / Язык:** **English** · [Українська (docs/uk/first-start.md)](../uk/first-start.md) · [Русский (docs/first-start.md)](../first-start.md)

[Official installer downloads](https://golden-breeze.cognitorops.com/en/#download)

[Product website](https://golden-breeze.cognitorops.com/en/) · [Capabilities and roadmap](./roadmap.md) · [Changelog (EN)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/blob/main/CHANGELOG.md)

## 1. Install on Windows

Open the official downloads and choose Windows x64. Verify the SHA-256 against the value published there before running the installer.

1. **Executable Signature & Windows Defender SmartScreen:** The `.exe` binary is not currently signed with a paid Windows **Authenticode** publisher certificate (purchasing it is deferred until the product reaches profitability). As a result, Windows SmartScreen may display an unknown publisher warning on first launch. Once you have confirmed the `SHA-256` checksum matches, confirm launch manually: **"More info" → "Run anyway"**. On Windows 11 systems with *Smart App Control* enforced, Windows does not provide a manual override for unsigned binaries — any decision to disable that OS mode rests solely with the user.
2. Run the installer and follow the on-screen instructions.

### Install on macOS

Open the official downloads. Choose Apple Silicon for a Mac with an Apple chip, or Intel for a Mac with an Intel processor. macOS 14.0 (Sonoma) or later is required. Verify the SHA-256 against the value published there before opening the image.

**Installing on macOS**

<!-- showcase:mac-requirements -->
1. Download the `.dmg` image for your architecture and check its SHA-256 before opening it. The disk image has no code signature.
2. Open the image and copy `Golden Breeze.app` to the Applications folder.
3. **First launch.** The app uses the project’s own certificate, without Apple Developer ID or notarization. Try opening Golden Breeze and dismiss the warning. In System Settings → Privacy & Security, select Open Anyway next to the Golden Breeze message and confirm.
4. When you first connect an account, macOS may show a system access prompt — allow it.
5. **For trading** you need MetaTrader 5 for macOS from MetaQuotes (from the MetaQuotes or your broker's website; the App Store version is the mobile one and does not fit): install it, start it once and sign in to your account — Golden Breeze then prepares its own terminal copies by itself. On an Apple Silicon Mac Rosetta is also required: `softwareupdate --install-rosetta`.
<!-- /showcase:mac-requirements -->

## 2. Set up and start an agent

<!-- showcase:setup -->
1. Open Golden Breeze. Choose RU, UA, or EN in the top bar. The installer includes everything the app needs to run.
2. Go to **Settings → Cores** and connect an AI provider. With Codex CLI, you can sign in through ChatGPT without an API key.
3. Connect a MetaTrader 5 (MT5) account in Settings. Demo and Real accounts are supported. The Control Desk shows the account type reported by your broker. Signing in to FTMO links that program’s risk rules to the account.
4. In Studio, select the agent’s strategy, instrument, account, and risk limits. Apply the settings and open the Control Desk.
5. For a look at the market without sending orders, select **One-shot market check (no trades)**. It uses closed candles and can run while the market is closed.
6. Select **Prepare**. If the agent can’t start, the Control Desk shows the reason and what to do. When ready, select **Start**. The agent can now send orders to the broker through the account assigned to it.
<!-- /showcase:setup -->

### How to stop

<!-- showcase:stop -->
One press of **Stop** in the Control Desk stops every agent of the program, not only the selected one. New entries are refused at once, the agents' pending entry orders are cancelled at the broker, and the trading loops end. If the broker has not confirmed the cancellation, the Control Desk shows a warning.

**Position management ends too, including `trailing-stop`.** Open positions stay at the broker with the stop at its last level and the last take-profit. To close a position, use MetaTrader 5.

If the core does not answer within 30 seconds, the app ends its processes by force. Manual orders and orders of other programs are left alone.

This applies from version 0.30.0. In 0.29.0 and 0.29.1, including the current macOS Intel installer (0.29.0), **Stop** stops only the selected agent and keeps managing open positions; the core has a separate emergency stop.
<!-- /showcase:stop -->

## 3. How to update

<!-- showcase:update-instructions -->
Golden Breeze downloads updates in the background. When the update is ready, select **Update** in the notification or the **About** window. The app waits for a safe moment to restart. Agent profiles, connected accounts, and chat history are preserved. Before installation, the app verifies the update manifest’s signature and the package checksum.

If an update fails, the app rolls back to the previous version. If the app offers no update, open the [Official installer downloads](https://golden-breeze.cognitorops.com/en/#download). When reverting to 0.17.3-alpha or earlier, restore the backup made before the update.

**Updating to `v0.27.0-alpha`.**

> **Before starting an agent after updating.** When you click **Start**, the agent trades through its linked account, even if it was previously saved in **Monitoring and analysis · no orders** or **Execution off**. It can submit orders on that account. The agent remains stopped after updating until you start it manually. Account checks and risk limits still apply.

When rolling back from `v0.27.0-alpha` to `v0.26.1-alpha`, restore the data backup made before updating.
<!-- /showcase:update-instructions -->

## 4. Feedback

Questions, bug reports, and partnership inquiries are welcome in [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Please include the exact application version, operating system, reproduction steps, and screenshots without passwords, API keys, or account numbers.
