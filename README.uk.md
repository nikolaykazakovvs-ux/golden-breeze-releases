# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <strong>Українська</strong> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — мультиагентна платформа для трейдингу](assets/brand/golden-breeze-banner-en.svg)

**Мультиагентна платформа для трейдингу на Windows і macOS.**

Налаштовуйте агентів і стратегії для рахунків MetaTrader 5. З Пульта можна запускати й зупиняти торгові сесії, бачити рішення агентів, позиції та стан рахунку.

[Вебвітрина (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Web Showcase (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Вебвітрина (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [Історія змін (EN)](CHANGELOG.md) · [Перший запуск](docs/uk/first-start.md) · [Стан і розвиток](docs/uk/roadmap.md) · [Зворотний зв'язок і партнерство](#зворотний-звязок-і-партнерство)

## Завантажити

<!-- showcase:installers -->
Пакети FirstInstall у каналі `stable` — [v0.29.1-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha) · [v0.30.0-alpha · macOS (Apple Silicon)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha) · [v0.29.0-alpha · macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha)

| Платформа | Інсталятор | Розмір | Дата випуску |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.29.1-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.29.1-alpha/GoldenBreeze-FirstInstall-0.29.1-alpha.exe) | 390,5 МіБ (409 487 912 байтів) | 19.12.2026 |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) або новіша | [`GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.30.0-alpha/GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg) | 584,4 МіБ (612 831 923 байтів) | 20.12.2026 |
| macOS — Intel, macOS 14.0 (Sonoma) або новіша | [`GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.29.0-alpha/GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg) | 625,4 МіБ (655 810 658 байтів) | 16.12.2026 |

```text
GoldenBreeze-FirstInstall-0.29.1-alpha.exe
abe2fb6d7a5c8c9b796cf4f38277504f9c21992643664503dc8d4bae8812e1b0

GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg
1b58e21a044d19eb9519fb4299899aee0284bc64c36e172847e263787f2a9cb5

GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg
4acd9f54fa30e1a096ce69da0c49789f7d615c882fea9f388152850bbac7637a
```
<!-- /showcase:installers -->

Не знаєте, який у вас Mac? Відкрийте меню Apple → «Про цей Mac»: чип Apple (M1 і новіше) — це Apple Silicon, процесор Intel — Intel. Архіви **Source code**, які автоматично створює GitHub, не є інсталятором програми.

Після першого встановлення застосунок сам знаходить нові версії та оновлюється за кнопкою **«Оновити»** із перевіркою криптографічного підпису. Якщо програма на macOS не запропонувала оновлення, просто завантажте свіжий `.dmg` із таблиці вище.

## Перевірка справжності

Перед запуском звірте `SHA-256` завантаженого файлу з блоком контрольних сум під таблицею завантаження вище — він підтверджує побайтовий збіг з опублікованим пакетом.

Windows (PowerShell):

<!-- showcase:verification-commands -->
```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.29.1-alpha.exe -Algorithm SHA256
```

macOS (Термінал):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.30.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.29.0-alpha-mac-x64.dmg
```
<!-- /showcase:verification-commands -->

**Windows:** інсталятор `.exe` не підписано платним сертифікатом Authenticode, тому Windows SmartScreen може показати попередження. Якщо `SHA-256` збігся, натисніть *«Докладніше» → «Усе одно виконати»*. У Windows 11 з активним *Smart App Control* непідписані файли блокуються системою.

**macOS:** образ `.dmg` не має підпису коду, а застосунок підписано власним сертифікатом проєкту без Apple Developer ID та нотаризації Apple. Під час першого запуску закрийте попередження, відкрийте «Системні налаштування» → «Конфіденційність і безпека» та натисніть **«Усе одно відкрити»**.

## Швидкий старт

<!-- showcase:start -->
1. **Встановіть застосунок.** На Windows запустіть `.exe` (окремий Python не потрібен). На macOS відкрийте `.dmg`, скопіюйте `Golden Breeze.app` до теки «Програми» й підтвердьте перший запуск.
2. **Підготуйте MetaTrader 5 (якщо плануєте торгувати).** На Windows інсталятор уже містить усе потрібне для запуску програми — підключіть рахунок MT5 (Demo або Real) у налаштуваннях. На macOS встановіть настільний MetaTrader 5 із сайту MetaQuotes або брокера (версія з App Store не підходить), один раз увійдіть у рахунок і за потреби встановіть Rosetta (`softwareupdate --install-rosetta` для Apple Silicon).
3. **Підключіть ШІ-ядро.** У розділі **Налаштування → Ядра** підключіть зручного провайдера (Claude CLI, Codex CLI, Antigravity CLI, Kimi CLI, API OpenAI/Claude/Gemini/OpenRouter або локальну Ollama).
4. **Підключіть рахунок і налаштуйте агента.** Додайте рахунок MT5 (Demo або Real), оберіть інструмент, стратегію й ліміти ризику в **Агент-студії** та застосуйте конфігурацію.
5. **Запустіть роботу.** У **Пульті** за бажанням виконайте «Разовий розбір ринку (без угод)», перевірте готовність і натисніть **«Запустити»**. Саме встановлення та запуск програми ніколи не відкривають угоди автоматично.
<!-- /showcase:start -->

[Докладна інструкція зі встановлення та першого запуску →](docs/uk/first-start.md)

## Як зупинити

<!-- showcase:stop-intro -->
У Пульті розділено звичайну зупинку, керування позиціями та аварійне вимкнення:
<!-- /showcase:stop-intro -->

<!-- showcase:stop -->
- **«Зупинити»** припиняє пошук нових входів, але зберігає захист і підтягування стопу (`trailing-stop`) для вже відкритих позицій, доки брокер не підтвердить, що позицій немає.
- **«Зняти допуск до ордерів»** та **«Закрити позиції»** виконуються як окремі явні дії.
- **Аварійна зупинка ядра** потребує двох підтверджень. Коли Пульт підтверджує зупинку, ядро припиняє активний супровід, зокрема ковзний стоп. Відкриті позиції та вже виставлені у брокера стоп-лос і тейк-профіт залишаються.
<!-- /showcase:stop -->

## Що вміє

<!-- showcase:features -->
- **Графічний Пульт керування:** живий графік свічок MT5 із лініями стратегії, позначками сигналів, рішень ШІ та угод брокера, розбір ланцюжка «Стратегія → Ядро → Брокер», баланс, еквіті та стрічка подій.
- **Паралельні торгові агенти:** кілька агентів працюють одночасно, кожен рахунок має власний фоновий термінал MT5, а агенти на одному рахунку ділять спільний контроль ризику.
- **Агент-студія та каталог стратегій:** вбудовані й авторські стратегії з версіями, архівом, налаштуваннями ризику, правилами проп-компаній (FTMO) і перевіркою сигналів на збереженій історії **Replay**.
- **Діалог з агентом і Бібліотека знань:** робота на будь-якому підключеному ШІ-ядрі, вкладення (зображення, `PDF`, `DOCX`, таблиці, короткі відео), вбудована бібліотека документів із цитуванням, вебпошук і генерація стратегій на Python із додаванням до каталогу однією кнопкою.
- **Інтерфейс та обслуговування:** перемикання мов (`RU` · `UA` · `EN`), світла й темна теми, фонове оновлення за кнопкою **«Оновити»** з відкатом у разі збою та надсилання знеособленого діагностичного звіту (`#GB-XXXXXX`) із вікна «Про програму».
- **Перевірка чернетки з ATLAS.** У чаті торгового агента попросіть ATLAS відредагувати чернетку в Студії та перевірити її сигнали на збережених ринкових даних. Чинна стратегія під час перевірки залишається без змін.
<!-- /showcase:features -->

## Що нового в поточному випуску

<!-- showcase:release-notes -->
[Нотатки до випуску · v0.29.1-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.1-alpha)

[Нотатки до випуску · v0.30.0-alpha · macOS (Apple Silicon)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.30.0-alpha)

[Нотатки до випуску · v0.29.0-alpha · macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.29.0-alpha)
<!-- /showcase:release-notes -->

Повна історія версій із `v0.16.0-alpha` — у [CHANGELOG.md (EN)](CHANGELOG.md) та на сторінці [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## Обмеження

<!-- showcase:requirements -->
- **Статус Alpha:** продукт активно розвивається; формат даних, інтерфейс і склад можливостей можуть змінюватися.
- **Вимоги macOS для торгівлі:** потрібен настільний MetaTrader 5 від MetaQuotes і Rosetta для Apple Silicon.
- **Replay — не бектест:** перевірка Replay рахує лише сигнали стратегії на історії й не моделює виконання угод, прибуток або дохідність.
- **Режим паперової торгівлі:** вбудований режим паперової торгівлі в інтерфейсі програми поки недоступний.
- **Сумісність даних:** після переходу на `v0.18` і новіше для повернення до `v0.17.3` та раніших версій потрібно відновити резервну копію, зроблену до оновлення.
<!-- /showcase:requirements -->

*Результати аналізу історії або роботи на демо-рахунку не гарантують аналогічних результатів на реальному рахунку. Golden Breeze не гарантує прибутковість.*

## Куди розвиваємося

<!-- showcase:roadmap -->
- **Портфельне керування агентами:** координація кількох торгових агентів за різними інструментами й сесіями, розподіл капіталу та наскрізний контроль просідання.
- **Нові торгові платформи:** розширення каталогу брокерів і проп-компаній, включно з окремою інтеграцією **TradeLocker** (наразі робочий конектор — MetaTrader 5 та контур FTMO).
- **Збережені робочі процеси:** повторювані багатокрокові сценарії перевірки готовності, аналізу ринку й контролю ризику.
- **Рівні доступу та ліцензування:** проєктування ключів доступу для майбутніх режимів (`Free` / `Pro` / `Tester`); тарифи й умови ще не затверджено.
- **Відкладено на пізніший етап:** вбудований редактор коду в Студії, рушій глибоких історичних бектестів і купівля платних сертифікатів підпису.
- **Перевірка підключення TradeLocker (Заплановано).** Для TradeLocker плануємо перевіряти зв’язок із платформою, доступність даних рахунку та ринкових котирувань, а також дозволені торгові операції.
<!-- /showcase:roadmap -->

[Докладна карта можливостей і розвитку →](docs/uk/roadmap.md)

## Зворотний зв'язок і партнерство

Знайшли помилку, маєте запитання чи пропозицію? Напишіть у [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Вкажіть точну версію, платформу, очікувану й фактичну поведінку; не додавайте до знімків екрана паролі, API-ключі та номери рахунків.

Ми відкриті до співпраці навколо конкретних етапів розвитку платформи:
- **Інтеграції та дані:** конектори до торгових платформ, брокерів, проп-компаній і джерел котирувань.
- **Практичні сценарії:** запропонуйте приклади роботи з кількома агентами, торговими сесіями й правилами ризику рахунку.
- **Підтримка модулів і навчання:** цільова підтримка напрямів дорожньої карти та методичні матеріали з налаштування агентів і ризику.

[Обговорити партнерство або поставити запитання в GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
