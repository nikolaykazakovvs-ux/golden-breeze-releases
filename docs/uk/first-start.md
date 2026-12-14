# Встановлення та перший запуск

**Мова / Language:** **Українська** · [Русский (docs/first-start.md)](../first-start.md) · [English (docs/en/first-start.md)](../en/first-start.md)

<!-- showcase:release-overview -->
Пакети FirstInstall у каналі `stable` — [v0.28.0-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha) · [v0.28.1-alpha · macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.1-alpha)
<!-- /showcase:release-overview -->

[Вебвітрина](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Можливості та дорожня карта](./roadmap.md) · [Історія змін (EN)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/blob/main/CHANGELOG.md)

## 1. Встановлення на Windows

<!-- showcase:windows-installer -->
1. Відкрийте [випуск v0.28.0-alpha в розділі Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha) та ознайомтеся з нотатками до випуску.
2. Завантажте автономний інсталятор **[GoldenBreeze-FirstInstall-0.28.0-alpha.exe](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha.exe)** (`409 443 581` байт / `390,5 МіБ`) і файл контрольної суми **[GoldenBreeze-FirstInstall-0.28.0-alpha.exe.sha256](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha.exe.sha256)**.
   - *Примітка:* архіви `Source code (zip / tar.gz)`, що автоматично створюються GitHub, містять лише файли інформаційної вітрини та не є інсталятором програми.
3. Перед запуском перевірте контрольну суму `SHA-256` у Windows PowerShell (вона підтверджує побайтовий збіг завантаженого файлу з довіреним артефактом випуску):

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.28.0-alpha.exe -Algorithm SHA256
```

Звірте результат із контрольною сумою нижче. Якщо значення різняться, завантажте файл знову.

Еталонне значення `SHA-256` для `v0.28.0-alpha` (Windows):
`ec89a743c51e1673142056c2aa236badb90ce9541ccd646a42757bcd332d63a9`

4. **Підпис виконуваного файлу та захисник Windows:** Виконуваний файл `.exe` наразі не підписаний платним сертифікатом видавця Windows **Authenticode** (його купівлю відкладено до виходу продукту на прибуток). Тому під час першого запуску інсталятора Windows SmartScreen може показати попередження про невідомого видавця. Якщо контрольна сума `SHA-256` збігається, підтвердьте запуск вручну: **«Докладніше» → «Виконати в будь-якому разі»**. На системах Windows 11 з увімкненим режимом *Smart App Control* ручний обхід для непідписаних файлів системою не передбачено — рішення про вимкнення цього режиму користувач ухвалює самостійно.
5. Запустіть інсталятор і дотримуйтеся вказівок на екрані.
<!-- /showcase:windows-installer -->

### Встановлення на macOS

<!-- showcase:macos-releases -->
Нотатки до випуску — [v0.28.1-alpha · macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.1-alpha)
<!-- /showcase:macos-releases -->

<!-- showcase:macos-installers -->
Потрібна macOS 14.0 (Sonoma) або новіша. Відкрийте меню Apple → «Про цей Mac»: чип Apple (M1 або новіший) означає Apple Silicon, процесор Intel — Intel.

- **Apple Silicon (`mac-arm64`):** macOS 14.0 (Sonoma) або новіша — [`GoldenBreeze-FirstInstall-0.28.1-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.1-alpha/GoldenBreeze-FirstInstall-0.28.1-alpha-mac-arm64.dmg) (`615 789 455` байт / `587,3 МіБ`)
- **SHA-256 (`mac-arm64`):** `27b79082e6ef1c94338dddeb65eab60347035c7c2ef3afef331a0e5eab17fe75`
- **Файл контрольної суми:** [`GoldenBreeze-FirstInstall-0.28.1-alpha-mac-arm64.dmg.sha256`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.1-alpha/GoldenBreeze-FirstInstall-0.28.1-alpha-mac-arm64.dmg.sha256)

- **Intel (`mac-x64`):** macOS 14.0 (Sonoma) або новіша — [`GoldenBreeze-FirstInstall-0.28.1-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.1-alpha/GoldenBreeze-FirstInstall-0.28.1-alpha-mac-x64.dmg) (`655 794 223` байт / `625,4 МіБ`)
- **SHA-256 (`mac-x64`):** `a8f64d1f671cee1f01c301c288f71dac4f3baaac474019dca20ee3b39842a581`
- **Файл контрольної суми:** [`GoldenBreeze-FirstInstall-0.28.1-alpha-mac-x64.dmg.sha256`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.1-alpha/GoldenBreeze-FirstInstall-0.28.1-alpha-mac-x64.dmg.sha256)

Звірка `SHA-256` у Терміналі macOS перед відкриттям образу (підставте ім'я завантаженого файлу; значення має збігтися з наведеним вище):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.28.1-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.28.1-alpha-mac-x64.dmg
```
<!-- /showcase:macos-installers -->

**Порядок встановлення на macOS**

<!-- showcase:mac-requirements -->
1. Завантажте образ `.dmg` для своєї архітектури та звірте SHA-256, перш ніж відкривати його. Сам образ не має підпису коду.
2. Відкрийте образ і скопіюйте `Golden Breeze.app` до теки «Програми».
3. **Перший запуск.** Застосунок підписано сертифікатом проєкту, без Apple Developer ID і нотаризації Apple. Спробуйте відкрити Golden Breeze й закрийте попередження. У розділі «Системні налаштування → Конфіденційність і безпека» натисніть «Усе одно відкрити» поруч із повідомленням про Golden Breeze та підтвердьте запуск.
4. Під час першого підключення рахунку macOS може показати системний запит доступу — дозвольте його.
5. **Для торгівлі** потрібен MetaTrader 5 для macOS від MetaQuotes (із сайту MetaQuotes або брокера; версія з App Store — мобільна й не підходить): встановіть його, один раз запустіть і ввійдіть у рахунок — далі Golden Breeze готує власні копії терміналу сам. На Mac з Apple Silicon також потрібна Rosetta: `softwareupdate --install-rosetta`.
<!-- /showcase:mac-requirements -->

## 2. Налаштування та перший запуск агента

<!-- showcase:setup -->
1. Відкрийте Golden Breeze. Мову інтерфейсу (RU, UA або EN) можна вибрати у верхній панелі. Інсталятор містить усе потрібне для запуску програми.
2. У розділі «Налаштування → Ядра» підключіть провайдера ШІ. Для роботи через Codex CLI можна увійти через ChatGPT без API-ключа.
3. Підключіть рахунок MetaTrader 5 (MT5) у налаштуваннях. Підтримуються Demo і Real. Пульт показує тип рахунку, який повідомляє брокер. Якщо увійти до кабінету FTMO, до рахунку застосовуються правила ризику програми FTMO.
4. У Студії виберіть стратегію, інструмент, рахунок і ліміти ризику агента. Застосуйте налаштування й відкрийте Пульт.
5. Щоб переглянути ринок без надсилання ордерів, натисніть **«Разовий розбір ринку (без угод)»**. Він працює на закритих свічках і доступний, коли ринок закритий.
6. Натисніть **«Підготувати до запуску»**. Якщо запуск недоступний, Пульт покаже причину й підкаже, що зробити. Коли все готово, натисніть **«Запустити»**. Агент зможе надсилати брокеру ордери з рахунку, вибраного для цього агента.
<!-- /showcase:setup -->

### Як зупинити

<!-- showcase:stop -->
Натисніть **«Зупинити»**, щоб припинити відкривати нові позиції. Відкриті позиції залишаються під захистом, зокрема під ковзним стопом, до повторної перевірки у брокера після зупинки, яка підтвердить відсутність відкритих позицій. Для закриття позиції скористайтеся окремою дією.

**Аварійна зупинка ядра** потребує двох підтверджень. Коли Пульт підтверджує зупинку, ядро припиняє активний супровід, зокрема ковзний стоп. Відкриті позиції та вже виставлені у брокера стоп-лос і тейк-профіт залишаються.
<!-- /showcase:stop -->

## 3. Як оновити

<!-- showcase:update-instructions -->
Програма завантажує оновлення у фоновому режимі. Коли воно готове, натисніть **«Оновити»** в сповіщенні або у вікні **«Про програму»**. Програма дочекається безпечного моменту й перезапуститься. Профілі агентів, підключені рахунки та історія чату зберігаються. Програма перевіряє підпис маніфесту й цілісність пакета перед встановленням.

Якщо виникне помилка оновлення, програма повернеться до попередньої версії. Якщо оновлення не пропонується, відкрийте [список випусків](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases). Повертаючись до 0.17.3-alpha або давнішої версії, відновіть резервну копію, зроблену перед оновленням.

**Оновлення до `v0.27.0-alpha`.**

> **Перед запуском агента після оновлення.** Коли ви натискаєте «Запустити», агент починає торгівлю через прив’язаний рахунок, навіть якщо його було збережено в режимі «Моніторинг і аналіз · без угод» або «Виконання вимкнено». Агент може надсилати ордери на цей рахунок. Після оновлення агент залишається зупиненим до ручного запуску. Перевірки рахунку й ліміти ризику надалі діють.

Повертаючись із `v0.27.0-alpha` до `v0.26.1-alpha`, відновіть резервну копію даних, зроблену перед оновленням.
<!-- /showcase:update-instructions -->

## 4. Зворотний зв'язок

Запитання, звіти про помилки та пропозиції щодо співпраці приймаються в розділі [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Вказуйте точну версію програми, операційну систему, крок відтворення та додавайте знімки екрана без паролів, API-ключів і номерів рахунків.
