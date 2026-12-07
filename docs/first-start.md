# Установка и первый запуск

**Язык / Мова / Language:** **Русский** · [Українська (docs/uk/first-start.md)](./uk/first-start.md) · [English (docs/en/first-start.md)](./en/first-start.md)

Предварительные выпуски в канале `stable`: **[v0.24.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.24.0-alpha)** для Windows 10/11 x64 и **[v0.24.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.24.0-alpha)** для macOS (Apple Silicon и Intel). Для первой установки скачайте пакет `FirstInstall` для своего компьютера.

[Витрина](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [Возможности и дорожная карта](./roadmap.md) · [История изменений (EN)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/blob/main/CHANGELOG.md)

## 1. Установка на Windows

1. Откройте [выпуск v0.24.0-alpha в разделе Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.24.0-alpha) и ознакомьтесь с заметками к выпуску.
2. Скачайте автономный установщик **[GoldenBreeze-FirstInstall-0.24.0-alpha.exe](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.24.0-alpha/GoldenBreeze-FirstInstall-0.24.0-alpha.exe)** (`408 799 927` байт / `389,9 МиБ`) и файл контрольной суммы **[GoldenBreeze-FirstInstall-0.24.0-alpha.exe.sha256](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.24.0-alpha/GoldenBreeze-FirstInstall-0.24.0-alpha.exe.sha256)**.
   - *Примечание:* архивы `Source code (zip / tar.gz)`, автоматически создаваемые GitHub, содержат только файлы информационной витрины и не являются установщиком программы.
3. Перед запуском проверьте контрольную сумму `SHA-256` в Windows PowerShell (она подтверждает побайтовое совпадение скачанного файла с доверенным артефактом выпуска):

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.24.0-alpha.exe -Algorithm SHA256
```

Сверьте результат с контрольной суммой ниже. Если значения расходятся, скачайте файл заново.

Эталонное значение `SHA-256` для `v0.24.0-alpha` (Windows):
`42e27a0d05e29fa48db6e33d822b4923a604b7d180246d064ca6fa57a407cb88`

4. **Подпись исполняемого файла и защитник Windows:**
   - Исполняемый файл `.exe` сейчас не подписан платным сертификатом издателя Windows **Authenticode** (его покупка отложена до выхода продукта на прибыль).
   - Поэтому при первом запуске установщика Windows SmartScreen может показать предупреждение о неизвестном издателе. При совпадении контрольной суммы `SHA-256` подтвердите запуск вручную: **«Подробнее» → «Выполнить в любом случае»**.
   - На установках Windows 11 с включённым режимом *Smart App Control* ручной обход для неподписанных файлов системой не предусмотрен — решение об отключении этого режима пользователь принимает самостоятельно.

5. Запустите установщик и следуйте указаниям на экране.

### Установка на macOS

Пакеты macOS берутся из [выпуска v0.24.0-alpha в разделе Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.24.0-alpha).

Требуется macOS 14.0 (Sonoma) или новее. Откройте меню Apple → «Об этом Mac»: чип Apple (M1 или новее) означает Apple Silicon, процессор Intel — Intel.

- **Apple Silicon (`mac-arm64`):** macOS 14.0 (Sonoma) или новее — [`GoldenBreeze-FirstInstall-0.24.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.24.0-alpha/GoldenBreeze-FirstInstall-0.24.0-alpha-mac-arm64.dmg) (`614 590 064` байт / `586,1 МиБ`)
- **SHA-256 (`mac-arm64`):** `4bc6e6f2fd979c1bac8cf7d12266b972126f01caf0e24effbb08968d299cb082`
- **Файл контрольной суммы:** [`GoldenBreeze-FirstInstall-0.24.0-alpha-mac-arm64.dmg.sha256`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.24.0-alpha/GoldenBreeze-FirstInstall-0.24.0-alpha-mac-arm64.dmg.sha256)

- **Intel (`mac-x64`):** macOS 14.0 (Sonoma) или новее — [`GoldenBreeze-FirstInstall-0.24.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.24.0-alpha/GoldenBreeze-FirstInstall-0.24.0-alpha-mac-x64.dmg) (`654 828 583` байт / `624,5 МиБ`)
- **SHA-256 (`mac-x64`):** `58ec6359efab4423b607a10943521ca12fe32d5675ae065a6ef3138d92103d41`
- **Файл контрольной суммы:** [`GoldenBreeze-FirstInstall-0.24.0-alpha-mac-x64.dmg.sha256`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.24.0-alpha/GoldenBreeze-FirstInstall-0.24.0-alpha-mac-x64.dmg.sha256)

Сверка `SHA-256` в Терминале macOS перед открытием образа (подставьте имя скачанного файла; значение должно совпасть с указанным выше):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.24.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.24.0-alpha-mac-x64.dmg
```

**Порядок установки на macOS**

1. Скачайте образ `.dmg` своей архитектуры и сверьте SHA-256 перед открытием. У самого образа нет подписи кода.
2. Откройте образ и скопируйте `Golden Breeze.app` в папку «Программы».
3. **Первый запуск.** Приложение подписано сертификатом проекта, без Apple Developer ID и нотаризации Apple. Попробуйте открыть Golden Breeze и закройте предупреждение. В «Системных настройках → Конфиденциальность и безопасность» нажмите «Всё равно открыть» рядом с сообщением о Golden Breeze и подтвердите запуск.
4. При первом подключении счёта macOS может показать системный запрос доступа — разрешите его.
5. **Для торговли** нужен MetaTrader 5 для macOS от MetaQuotes (с сайта MetaQuotes или брокера; версия из App Store — мобильная и не подходит): установите его, один раз запустите и войдите в счёт — дальше Golden Breeze готовит собственные копии терминала сам. На Mac с Apple Silicon также нужна Rosetta: `softwareupdate --install-rosetta`.

## 2. Настройка и первый запуск агента

1. Откройте Golden Breeze. Язык интерфейса (RU, UA или EN) выбирается в верхней панели. Установщик включает всё необходимое для запуска программы.
2. В «Настройки → Ядра» подключите провайдера ИИ. Для работы через Codex CLI можно войти через ChatGPT без API-ключа.
3. Подключите счёт MetaTrader 5 (MT5) в настройках. Поддерживаются Demo и Real. Пульт показывает тип счёта, который сообщает брокер. При подключении к кабинету FTMO к счёту привязываются правила риска программы FTMO.
4. В Студии выберите стратегию, инструмент, счёт и лимиты риска агента. Примените настройки и откройте Пульт.
5. Чтобы посмотреть рынок без отправки ордеров, нажмите **«Разовый разбор рынка (без сделок)»**. Он работает по закрытым свечам и доступен, когда рынок закрыт.
6. Нажмите **«Проверить готовность»**. Если запуск недоступен, Пульт покажет причину и подскажет, что сделать. Когда всё готово, нажмите **«Запустить»**. Агент сможет отправлять ордера брокеру со счёта, выбранного для этого агента.

### Как остановить

Нажмите **«Остановить»**, чтобы прекратить открытие новых позиций. Открытые позиции остаются под защитой, включая следящий стоп, пока брокер не подтвердит, что позиций больше нет. Для закрытия позиции используйте отдельное действие.

**Аварийная остановка ядра** требует двух подтверждений и сразу прекращает работу ядра, включая сопровождение следящим стопом. Уже выставленные у брокера стоп-лосс и тейк-профит сохраняются. Позиции остаются открытыми.

## 3. Как обновить

Программа загружает обновление в фоне. Когда оно готово, нажмите **«Обновить»** в уведомлении или в окне **«О программе»**. Приложение дождётся безопасного момента и перезапустится. Профили агентов, подключённые счета и история чата сохраняются. Программа проверяет подпись манифеста и целостность пакета перед установкой.

Если обновление завершится ошибкой, программа вернётся к предыдущей версии. Если обновление не предлагается, откройте [список выпусков](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases). При возврате к 0.17.3-alpha или более ранней версии восстановите резервную копию, сделанную перед обновлением.

## 4. Обратная связь

Вопросы, отчёты об ошибках и предложения по сотрудничеству принимаются в разделе [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Указывайте точную версию приложения (`0.24.0-alpha` на Windows или `0.24.0-alpha` на macOS), шаг воспроизведения и прикладывайте снимки экрана без паролей, API-ключей и номеров счетов.
