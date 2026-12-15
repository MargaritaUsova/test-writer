# test-writer

test-writer — набор навыков для подготовки тестов перед pull request или merge request. Укажите базовую ветку, и ваш агент подберёт проверки для изменённого поведения с учётом того, как в вашем проекте уже пишут тесты.

## Навыки

| Навык | Что делает |
| --- | --- |
| [init-test-guide](skills/init-test-guide/SKILL.md) | Создаёт или обновляет `TESTS.md` с правилами для агента (фреймворк, структура каталогов, политика тестовых швов, команды запуска) и настраивает недостающий юнит-тестовый таргет (а UI-таргет — по явному запросу). |
| [audit-tests](skills/audit-tests/SKILL.md) | Read-only аудит ветки без изменения файлов: строит дерево веток diff'а (`[OK]` / `[GAP]` / `[BLOCKED]`), подсвечивает риски и жёсткие зависимости и подсказывает, какие тесты стоит дописать. |
| [write-unit-tests](skills/write-unit-tests/SKILL.md) | Собирает затронутый модуль, строит дерево веток изменений и добавляет или обновляет юнит-тесты с учётом `TESTS.md` и единой Seam Policy. В конце выдаёт отчёт и плашку `Проверки для PR`. |
| [write-ui-tests](skills/write-ui-tests/SKILL.md) | Собирает затронутый модуль и добавляет или обновляет UI-тесты по макету Pixso для пользовательских изменений с учётом `TESTS.md` и единой Seam Policy. Отмечает расхождения с макетом и выдаёт плашку `Проверки для PR`. |
| [design-review](skills/design-review/SKILL.md) | Read-only визуальная сверка скриншотов симулятора/эмулятора с макетом Pixso (цвета, градиенты, отступы, обрезка текста), игнорируя динамические данные (например, город) и системный UI ОС. |
| [check-build-diagnostics](skills/check-build-diagnostics/SKILL.md) | Собирает текущую и базовую версии проекта в изолированных временных каталогах `/tmp`, запускает настроенные анализаторы и сравнивает результаты, выделяя новые ошибки и предупреждения. |
| [prepare-pr-tests](skills/prepare-pr-tests/SKILL.md) | Запускает единый **последовательный** pre-PR конвейер: один анализ diff'а, проверка `TESTS.md` и сборка → юнит-тесты → UI-тесты (если менялся UI и есть или подтверждена ссылка на Pixso) → опционально `check-build-diagnostics` → сводная плашка `Проверки для PR`. |

### Как вызвать навык

Введите команду в строке ввода агента и отправьте её. В Codex CLI наберите `$`, чтобы выбрать навык из списка. В GigaCode CLI список открывается командой `/skills`. В Claude Code навыки вызываются через `/`.

| Навык | Codex CLI | GigaCode CLI | Claude Code |
| --- | --- | --- | --- |
| `init-test-guide` | `$init-test-guide` | `/skills init-test-guide` | `/init-test-guide` |
| `audit-tests` | `$audit-tests` | `/skills audit-tests` | `/audit-tests` |
| `write-unit-tests` | `$write-unit-tests` | `/skills write-unit-tests` | `/write-unit-tests` |
| `write-ui-tests` | `$write-ui-tests` | `/skills write-ui-tests` | `/write-ui-tests` |
| `design-review` | `$design-review` | `/skills design-review` | `/design-review` |
| `check-build-diagnostics` | `$check-build-diagnostics` | `/skills check-build-diagnostics` | `/check-build-diagnostics` |
| `prepare-pr-tests` | `$prepare-pr-tests` | `/skills prepare-pr-tests` | `/prepare-pr-tests` |

Для обычного запуска достаточно выбрать навык. Для проверки всего PR укажите базовую ветку, например `origin/main`.

**Какие изменения проверяют `audit-tests`, `write-unit-tests`, `write-ui-tests` и `prepare-pr-tests`**

| Что вы указали | Что попадёт в проверку |
| --- | --- |
| Базовую ветку PR | Коммиты вашей ветки и локальные правки, включая новые файлы. |
| Без базовой ветки, есть локальные изменения | Изменённые и новые файлы, в том числе подготовленные к коммиту. |
| Без базовой ветки, рабочее дерево чистое | Последний коммит. |

## Тесты по аналитике из Confluence

Подключите Confluence MCP к агенту и передайте ссылку через `--confluence <URL>`. Для юнит-тестов агент сначала определит затронутое поведение по Git diff, затем найдёт на странице требования к этим сценариям. Можно передать ссылку на конкретный раздел. Если ожидаемый результат неясен, агент укажет, какое требование нужно уточнить.

```text
$write-unit-tests --confluence https://example.atlassian.net/wiki/spaces/SHOP/pages/123/Checkout Сравни с origin/master
```

Модуль или сценарий можно указать после ссылки. Для сверки без правок добавьте «Сверь реализацию с требованиями и перечисли расхождения. Файлы не меняй».

## Установка

Установите все навыки (или один конкретный через `--skill`) в целевой проект скриптом [scripts/install.sh](scripts/install.sh):

```sh
./scripts/install.sh --host codex /path/to/your-project      # копирует в .agents/skills/
./scripts/install.sh --host gigacode /path/to/your-project   # копирует в .gigacode/skills/
./scripts/install.sh --host claude /path/to/your-project     # копирует в .claude/skills/
```

Либо скопируйте нужные папки из [skills/](skills/) целиком в каталог навыков вашего агента вручную.

## Песочница Coffee Run

Запустите команду из корня репозитория. Она создаст временную копию [Coffee Run](examples/CoffeeRun/README.md) и откроет оболочку в её каталоге. Чтобы вернуться, введите `exit`.

| Команда | Что делает |
| --- | --- |
| `make sandbox` | Открывает песочницу для Codex CLI с навыками в `.agents/skills/` |
| `make sandbox gigacode` | Открывает песочницу для GigaCode CLI с навыками в `.gigacode/skills/` |
| `make sandbox claude` | Открывает песочницу для Claude Code с навыками в `.claude/skills/` |
| `make validate` | Проверяет frontmatter и внутренние ссылки всех навыков в `skills/` |

Макет Coffee Run в Pixso для проверки `write-ui-tests`: https://pixso.net/app/design/dAqKh1E8lik5dIBGDOZv4w?icon_type=1&page-id=0%3A1

### Песочница Coffee Run (Android)

Для проверки навыков на Android используйте [Coffee Run (Android)](examples/CoffeeRunAndroid/README.md) (требуются JDK 17, Android SDK 35 и эмулятор для UI-тестов). Создайте временную копию, инициализируйте Git и установите в неё навыки через `scripts/install.sh`:

```sh
trial_dir=$(mktemp -d)/CoffeeRunAndroid
cp -R examples/CoffeeRunAndroid/. "$trial_dir/"
git -C "$trial_dir" init -q -b main && git -C "$trial_dir" add . && git -C "$trial_dir" commit -qm "Start Coffee Run Android"
./scripts/install.sh --host codex "$trial_dir"   # или --host gigacode / --host claude
cd "$trial_dir"
```

Откройте `$trial_dir` в Android Studio (или запустите юнит-/UI-тесты через Gradle: `gradle :app:testDebugUnitTest` и `gradle :app:connectedDebugAndroidTest`) и вызывайте навыки так же, как для iOS.
