# Регламент актуализации публичной витрины

Единственная публичная витрина Golden Breeze находится на [golden-breeze.cognitorops.com](https://golden-breeze.cognitorops.com/). Русский — `/`, украинский — `/uk/`, английский — `/en/`. Новые установщики, описания версий и контрольные суммы на этой витрине сверяются на VPS независимо по каждой платформе. Обновления продуктового клиента используют свой канал и не меняются при правках витрины.

## Где что хранится

| Материал | Назначение |
|---|---|
| Витрина VPS | Единственное место для выбора актуальной версии. Windows и Apple Silicon могут иметь разные версии. Mac с Intel не поддерживается. |
| GitHub Releases и CHANGELOG.md | История выпусков, теги и прежние прямые ссылки. Сохранение файла не подтверждает его актуальность или функциональную приёмку. |
| README на EN/UK/RU/ES/PT-BR/ZH-CN | Ссылки на каноническую витрину и на справочные материалы. Таблицы конкретных GitHub-артефактов помечены архивными. |
| Markdown в docs/ | Инструкции и дорожная карта в репозитории. Старые HTML/CSS/JS, sitemap и метаданные сохранены как архив, не как обслуживаемый сайт. |
| archive/github-pages-automation/ | Исторические сценарии GitHub Actions, вынесенные из активного каталога. Они не запускаются и не заменяют обновление VPS. |

## Как обновлять

1. Для каждой платформы сверить принятый выпуск, установщик, размер, `SHA-256` и маркировку Alpha. Не называть опубликованный артефакт функционально принятым без отдельной проверки.
2. Поддерживать паритет RU, UK и EN на VPS. Не переносить новые версии в архивные таблицы просто из-за очередного выпуска. Для ссылок на GitHub использовать конкретный тег или список `/releases`; не использовать `/releases/latest`, исключающий предварительные выпуски.
3. Содержимое VPS и его метаданные canonical, hreflang и sitemap проверять отдельно от изменений этого репозитория. Изменения README и справки идут только через независимое ревью PR. Релизы и автообновление не меняются.
4. Проверку ссылок и локальной статики выполнять без скачивания установщиков и без запуска продуктовых сценариев. Архивные команды публикации не запускать; рабочая проверка PR не пишет в репозиторий и не развёртывает сайт.

Однократное снятие прежнего сайта оформлено в [инструкции GitHub Pages](github-pages.md).

### Evidence and approval for a VPS showcase change

An independently reviewed change must start with the approved snapshot from
the product repository. Verify its signature using the trusted public key from
the base checkout and reject a changed payload at the same revision or a
revision older than the already accepted snapshot. Review the projection against
the snapshot and actual provenance for each architecture; check RU, UK, and EN,
hashes/package URLs, and stale links before separately approving the VPS
deployment. Do not commit credentials or private signing keys. A signed
snapshot or a green repository check is not evidence that the VPS was updated.
