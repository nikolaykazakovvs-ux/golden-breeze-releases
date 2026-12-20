# Установка и первый запуск

**Язык / Мова / Language:** **Русский** · [Українська (docs/uk/first-start.md)](./uk/first-start.md) · [English (docs/en/first-start.md)](./en/first-start.md)

<!-- showcase:release-overview -->
Установщики FirstInstall в канале `stable` — [v0.29.1-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha) · [v0.30.0-alpha · macOS (Apple Silicon)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha) · [v0.29.0-alpha · macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha)
<!-- /showcase:release-overview -->

[Витрина](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [Возможности и дорожная карта](./roadmap.md) · [История изменений (EN)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/blob/main/CHANGELOG.md)

## 1. Установка на Windows

<!-- showcase:windows-installer -->
1. Откройте [выпуск v0.29.1-alpha в разделе Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha) и ознакомьтесь с заметками к выпуску.
2. Скачайте автономный установщик **[GoldenBreeze-FirstInstall-0.29.1-alpha.exe](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.29.1-alpha/GoldenBreeze-FirstInstall-0.29.1-alpha.exe)** (`409 487 912` байт / `390,5 МиБ`) и файл контрольной суммы **[GoldenBreeze-FirstInstall-0.29.1-alpha.exe.sha256](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.29.1-alpha/GoldenBreeze-FirstInstall-0.29.1-alpha.exe.sha256)**.
   - *Примечание:* архивы `Source code (zip / tar.gz)`, автоматически создаваемые GitHub, содержат только файлы информационной витрины и не являются установщиком программы.
3. Перед запуском проверьте контрольную сумму `SHA-256` в Windows PowerShell (она подтверждает побайтовое совпадение скачанного файла с доверенным артефактом выпуска):

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.29.1-alpha.exe -Algorithm SHA256
```

Сверьте результат с контрольной суммой ниже. Если значения расходятся, скачайте файл заново.

Эталонное значение `SHA-256` для `v0.29.1-alpha` (Windows):
`abe2fb6d7a5c8c9b796cf4f38277504f9c21992643664503dc8d4bae8812e1b0`

4. **Подпись исполняемого файла и защитник Windows:** Исполняемый файл `.exe` сейчас не подписан платным сертификатом издателя Windows **Authenticode** (его покупка отложена до выхода продукта на прибыль). Поэтому при первом запуске установщика Windows SmartScreen может показать предупреждение о неизвестном издателе. При совпадении контрольной суммы `SHA-256` подтвердите запуск вручную: **«Подробнее» → «Выполнить в любом случае»**. На установках Windows 11 с включённым режимом *Smart App Control* ручной обход для неподписанных файлов системой не предусмотрен — решение об отключении этого режима пользователь принимает самостоятельно.
5. Запустите установщик и следуйте указаниям на экране.
<!-- /showcase:windows-installer -->

### Установка на macOS

<!-- showcase:macos-releases -->
Заметки к выпуску — [v0.30.0-alpha · macOS (Apple Silicon)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha) · [v0.29.0-alpha · macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha)
<!-- /showcase:macos-releases -->

<!-- showcase:macos-installers -->
Требуется macOS 14.0 (Sonoma) или новее. Откройте меню Apple → «Об этом Mac»: чип Apple (M1 или новее) означает Apple Silicon, процессор Intel — Intel.

- **Apple Silicon (`mac-arm64`):** macOS 14.0 (Sonoma) или новее — [`GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.30.0-alpha/GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg) (`612 831 923` байт / `584,4 МиБ`)
- **SHA-256 (`mac-arm64`):** `1b58e21a044d19eb9519fb4299899aee0284bc64c36e172847e263787f2a9cb5`
- **Файл контрольной суммы:** [`GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg.sha256`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.30.0-alpha/GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg.sha256)

- **Intel (`mac-x64`):** macOS 14.0 (Sonoma) или новее — [`GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.29.0-alpha/GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg) (`655 810 658` байт / `625,4 МиБ`)
- **SHA-256 (`mac-x64`):** `4acd9f54fa30e1a096ce69da0c49789f7d615c882fea9f388152850bbac7637a`
- **Файл контрольной суммы:** [`GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg.sha256`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.29.0-alpha/GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg.sha256)

Сверка `SHA-256` в Терминале macOS перед открытием образа (подставьте имя скачанного файла; значение должно совпасть с указанным выше):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg
```
<!-- /showcase:macos-installers -->

**Порядок установки на macOS**

<!-- showcase:mac-requirements -->
1. Скачайте образ `.dmg` своей архитектуры и сверьте SHA-256 перед открытием. У самого образа нет подписи кода.
2. Откройте образ и скопируйте `Golden Breeze.app` в папку «Программы».
3. **Первый запуск.** Приложение подписано сертификатом проекта, без Apple Developer ID и нотаризации Apple. Попробуйте открыть Golden Breeze и закройте предупреждение. В «Системных настройках → Конфиденциальность и безопасность» нажмите «Всё равно открыть» рядом с сообщением о Golden Breeze и подтвердите запуск.
4. При первом подключении счёта macOS может показать системный запрос доступа — разрешите его.
5. **Для торговли** нужен MetaTrader 5 для macOS от MetaQuotes (с сайта MetaQuotes или брокера; версия из App Store — мобильная и не подходит): установите его, один раз запустите и войдите в счёт — дальше Golden Breeze готовит собственные копии терминала сам. На Mac с Apple Silicon также нужна Rosetta: `softwareupdate --install-rosetta`.
<!-- /showcase:mac-requirements -->

## 2. Настройка и первый запуск агента

<!-- showcase:setup -->
1. Откройте Golden Breeze. Язык интерфейса (RU, UA или EN) выбирается в верхней панели. Установщик включает всё необходимое для запуска программы.
2. В «Настройки → Ядра» подключите провайдера ИИ. Для работы через Codex CLI можно войти через ChatGPT без API-ключа.
3. Подключите счёт MetaTrader 5 (MT5) в настройках. Поддерживаются Demo и Real. Пульт показывает тип счёта, который сообщает брокер. При подключении к кабинету FTMO к счёту привязываются правила риска программы FTMO.
4. В Студии выберите стратегию, инструмент, счёт и лимиты риска агента. Примените настройки и откройте Пульт.
5. Чтобы посмотреть рынок без отправки ордеров, нажмите **«Разовый разбор рынка (без сделок)»**. Он работает по закрытым свечам и доступен, когда рынок закрыт.
6. Нажмите **«Проверить готовность»**. Если запуск недоступен, Пульт покажет причину и подскажет, что сделать. Когда всё готово, нажмите **«Запустить»**. Агент сможет отправлять ордера брокеру со счёта, выбранного для этого агента.
<!-- /showcase:setup -->

### Как остановить

<!-- showcase:stop -->
Нажмите **«Остановить»**, чтобы прекратить открытие новых позиций. Открытые позиции остаются под защитой, включая следящий стоп, до свежей проверки у брокера после остановки, подтверждающей отсутствие открытых позиций. Для закрытия позиции используйте отдельное действие.

**Аварийная остановка ядра** требует двух подтверждений. Когда Пульт подтверждает остановку, ядро прекращает активное сопровождение, включая следящий стоп. Открытые позиции и уже выставленные у брокера стоп-лосс и тейк-профит сохраняются.
<!-- /showcase:stop -->

## 3. Как обновить

<!-- showcase:update-instructions -->
Программа загружает обновление в фоне. Когда оно готово, нажмите **«Обновить»** в уведомлении или в окне **«О программе»**. Приложение дождётся безопасного момента и перезапустится. Профили агентов, подключённые счета и история чата сохраняются. Программа проверяет подпись манифеста и целостность пакета перед установкой.

Если обновление завершится ошибкой, программа вернётся к предыдущей версии. Если обновление не предлагается, откройте [список выпусков](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases). При возврате к 0.17.3-alpha или более ранней версии восстановите резервную копию, сделанную перед обновлением.

**Переход на `v0.27.0-alpha`.**

> **Перед запуском агента после обновления.** Когда вы нажимаете «Запустить», агент начинает торговлю через привязанный счёт, даже если он был сохранён в режиме «Мониторинг и анализ · без сделок» или «Исполнение выключено». Агент может отправлять ордера на этот счёт. После обновления агент остаётся остановленным до ручного запуска. Проверки счёта и лимиты риска продолжают действовать.

При откате с `v0.27.0-alpha` на `v0.26.1-alpha` восстановите резервную копию данных, сделанную перед обновлением.
<!-- /showcase:update-instructions -->

## 4. Обратная связь

Вопросы, отчёты об ошибках и предложения по сотрудничеству принимаются в разделе [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Указывайте точную версию приложения, операционную систему, шаг воспроизведения и прикладывайте снимки экрана без паролей, API-ключей и номеров счетов.
