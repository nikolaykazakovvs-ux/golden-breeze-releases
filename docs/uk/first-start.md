# Встановлення та перший запуск

**Мова / Language:** **Українська** · [Русский (docs/first-start.md)](../first-start.md) · [English (docs/en/first-start.md)](../en/first-start.md)

Попередні випуски в каналі `stable`: **[v0.25.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha)** для Windows 10/11 x64 і **[v0.26.0-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.0-alpha)** для macOS (Apple Silicon та Intel). Для першого встановлення завантажте пакет `FirstInstall` для свого комп’ютера.

[Вебвітрина](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Можливості та дорожня карта](./roadmap.md) · [Історія змін (EN)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/blob/main/CHANGELOG.md)

## 1. Встановлення на Windows

1. Відкрийте [випуск v0.25.2-alpha в розділі Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha) та ознайомтеся з нотатками до випуску.
2. Завантажте автономний інсталятор **[GoldenBreeze-FirstInstall-0.25.2-alpha.exe](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.25.2-alpha/GoldenBreeze-FirstInstall-0.25.2-alpha.exe)** (`408 837 340` байт / `389,9 МіБ`) і файл контрольної суми **[GoldenBreeze-FirstInstall-0.25.2-alpha.exe.sha256](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.25.2-alpha/GoldenBreeze-FirstInstall-0.25.2-alpha.exe.sha256)**.
   - *Примітка:* архіви `Source code (zip / tar.gz)`, що автоматично створюються GitHub, містять лише файли інформаційної вітрини та не є інсталятором програми.
3. Перед запуском перевірте контрольну суму `SHA-256` у Windows PowerShell (вона підтверджує побайтовий збіг завантаженого файлу з довіреним артефактом випуску):

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.25.2-alpha.exe -Algorithm SHA256
```

Звірте результат із контрольною сумою нижче. Якщо значення різняться, завантажте файл знову.

Еталонне значення `SHA-256` для `v0.25.2-alpha` (Windows):
`48cfcb8abc20377abb9ced7a6e78992f6a023ca95e8b60d8ed081d729970fd48`

4. **Підпис виконуваного файлу та захисник Windows:**
   - Виконуваний файл `.exe` наразі не підписаний платним сертифікатом видавця Windows **Authenticode** (його купівлю відкладено до виходу продукту на прибуток).
   - Тому під час першого запуску інсталятора Windows SmartScreen може показати попередження про невідомого видавця. Якщо контрольна сума `SHA-256` збігається, підтвердьте запуск вручну: **«Докладніше» → «Виконати в будь-якому разі»**.
   - На системах Windows 11 з увімкненим режимом *Smart App Control* ручний обхід для непідписаних файлів системою не передбачено — рішення про вимкнення цього режиму користувач ухвалює самостійно.

5. Запустіть інсталятор і дотримуйтеся вказівок на екрані.

### Встановлення на macOS

Пакети macOS беруться з [випуску v0.26.0-alpha у розділі Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.0-alpha).

Потрібна macOS 14.0 (Sonoma) або новіша. Відкрийте меню Apple → «Про цей Mac»: чип Apple (M1 або новіший) означає Apple Silicon, процесор Intel — Intel.

- **Apple Silicon (`mac-arm64`):** macOS 14.0 (Sonoma) або новіша — [`GoldenBreeze-FirstInstall-0.26.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.0-alpha/GoldenBreeze-FirstInstall-0.26.0-alpha-mac-arm64.dmg) (`614 997 935` байт / `586,5 МіБ`)
- **SHA-256 (`mac-arm64`):** `b0512dda538a618f1c21bc340e9dd5dcc30704fe4a9127c0e2556b9ae506c63e`
- **Файл контрольної суми:** [`GoldenBreeze-FirstInstall-0.26.0-alpha-mac-arm64.dmg.sha256`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.0-alpha/GoldenBreeze-FirstInstall-0.26.0-alpha-mac-arm64.dmg.sha256)

- **Intel (`mac-x64`):** macOS 14.0 (Sonoma) або новіша — [`GoldenBreeze-FirstInstall-0.26.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.0-alpha/GoldenBreeze-FirstInstall-0.26.0-alpha-mac-x64.dmg) (`654 978 133` байт / `624,6 МіБ`)
- **SHA-256 (`mac-x64`):** `320c3281be9fa4a3e3fc13accf11053dc7e4e94de6622baa440e21f899d96b09`
- **Файл контрольної суми:** [`GoldenBreeze-FirstInstall-0.26.0-alpha-mac-x64.dmg.sha256`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.0-alpha/GoldenBreeze-FirstInstall-0.26.0-alpha-mac-x64.dmg.sha256)

Звірка `SHA-256` у Терміналі macOS перед відкриттям образу (підставте ім'я завантаженого файлу; значення має збігтися з наведеним вище):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.0-alpha-mac-x64.dmg
```

**Порядок встановлення на macOS**

1. Завантажте образ `.dmg` для своєї архітектури та звірте SHA-256, перш ніж відкривати його. Сам образ не має підпису коду.
2. Відкрийте образ і скопіюйте `Golden Breeze.app` до теки «Програми».
3. **Перший запуск.** Застосунок підписано сертифікатом проєкту, без Apple Developer ID і нотаризації Apple. Спробуйте відкрити Golden Breeze й закрийте попередження. У розділі «Системні налаштування → Конфіденційність і безпека» натисніть «Усе одно відкрити» поруч із повідомленням про Golden Breeze та підтвердьте запуск.
4. Під час першого підключення рахунку macOS може показати системний запит доступу — дозвольте його.
5. **Для торгівлі** потрібен MetaTrader 5 для macOS від MetaQuotes (із сайту MetaQuotes або брокера; версія з App Store — мобільна й не підходить): встановіть його, один раз запустіть і ввійдіть у рахунок — далі Golden Breeze готує власні копії терміналу сам. На Mac з Apple Silicon також потрібна Rosetta: `softwareupdate --install-rosetta`.

## 2. Налаштування та перший запуск агента

1. Відкрийте Golden Breeze. Мову інтерфейсу (RU, UA або EN) можна вибрати у верхній панелі. Інсталятор містить усе потрібне для запуску програми.
2. У розділі «Налаштування → Ядра» підключіть провайдера ШІ. Для роботи через Codex CLI можна увійти через ChatGPT без API-ключа.
3. Підключіть рахунок MetaTrader 5 (MT5) у налаштуваннях. Підтримуються Demo і Real. Пульт показує тип рахунку, який повідомляє брокер. Якщо увійти до кабінету FTMO, до рахунку застосовуються правила ризику програми FTMO.
4. У Студії виберіть стратегію, інструмент, рахунок і ліміти ризику агента. Застосуйте налаштування й відкрийте Пульт.
5. Щоб переглянути ринок без надсилання ордерів, натисніть **«Разовий розбір ринку (без угод)»**. Він працює на закритих свічках і доступний, коли ринок закритий.
6. Натисніть **«Підготувати до запуску»**. Якщо запуск недоступний, Пульт покаже причину й підкаже, що зробити. Коли все готово, натисніть **«Запустити»**. Агент зможе надсилати брокеру ордери з рахунку, вибраного для цього агента.

### Як зупинити

Натисніть **«Зупинити»**, щоб припинити відкривати нові позиції. Відкриті позиції залишаються під захистом, зокрема під ковзним стопом, доки брокер не підтвердить, що позицій більше немає. Для закриття позиції скористайтеся окремою дією.

**Аварійна зупинка ядра** потребує двох підтверджень і негайно припиняє роботу ядра, зокрема супровід ковзним стопом. Уже виставлені у брокера стоп-лос і тейк-профіт зберігаються. Позиції залишаються відкритими.

## 3. Як оновити

Програма завантажує оновлення у фоновому режимі. Коли воно готове, натисніть **«Оновити»** в сповіщенні або у вікні **«Про програму»**. Програма дочекається безпечного моменту й перезапуститься. Профілі агентів, підключені рахунки та історія чату зберігаються. Програма перевіряє підпис маніфесту й цілісність пакета перед встановленням.

Якщо виникне помилка оновлення, програма повернеться до попередньої версії. Якщо оновлення не пропонується, відкрийте [список випусків](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases). Повертаючись до 0.17.3-alpha або давнішої версії, відновіть резервну копію, зроблену перед оновленням.

## 4. Зворотний зв'язок

Запитання, звіти про помилки та пропозиції щодо співпраці приймаються в розділі [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Вказуйте точну версію програми (`0.25.2-alpha` на Windows або `0.26.0-alpha` на macOS), крок відтворення та додавайте знімки екрана без паролів, API-ключів і номерів рахунків.
