# Спецификация и план развития `test-writer`

> Документ подготовлен как **готовое ТЗ для исполнения агентом в новой сессии**. Все архитектурные развилки согласованы; открытых продуктовых вопросов нет.

---

## 0. Обязательный контекст для агента перед началом работ

Перед реализацией любого этапа прочитай эти файлы:

1. [`AGENTS.md`](../AGENTS.md) — жёсткая граница репозитория: в `skills/` лежат **только** самодостаточные навыки, распространяемые в целевые проекты; любые внутренние навыки для разработки и проверки самого `test-writer` размещаются в `.agents/skills/`.
2. [`.agents/skills/writing-for-agents/SKILL.md`](../.agents/skills/writing-for-agents/SKILL.md) и [`SKILL-MECHANICS.md`](../.agents/skills/writing-for-agents/SKILL-MECHANICS.md) — правила написания и рефакторинга всех `SKILL.md` и их подфайлов:
   - формулируй правила **позитивно** (что делать), избегая руления через запреты-негации там, где можно назвать целевое действие;
   - держи `description` во frontmatter коротким, вынося ключевые слова-триггеры в начало и жёстко разводя ветки срабатывания между всеми 6 навыками;
   - используй *progressive disclosure* (общие шаги — в `SKILL.md`, платформенные справочники вроде `ios-xcodeproj.md` — в соседнем файле папки навыка за чётким указателем);
   - задавай каждому шагу проверяемый критерий завершения (*completion criterion*) и вычищай фразы-пустышки (*no-ops*).

---

## 1. Зафиксированные архитектурные решения

| Вопрос | Принятое решение | Отвергнутые альтернативы (не внедрять) |
| --- | --- | --- |
| **Линейка навыков в `skills/`** | **6 навыков**: `init-test-guide`, `audit-tests` *(новый, read-only)*, `write-unit-tests`, `write-ui-tests`, `check-build-diagnostics`, `prepare-pr-tests` *(новый, последовательный конвейер перед PR)*. | Параллельный запуск unit и UI генераторов в одной рабочей копии (ломает `project.pbxproj` и блокирует `DerivedData/build.db`). |
| **Устранение дублирования (DRY)** | Исходники и общие секции хранятся в `templates/`. Скрипт на стандартном **Python 3** (без внешних зависимостей и `bun`) собирает из них самодостаточные папки в `skills/`. Собранный `skills/` **коммитится в Git**. | Вынос общих файлов в `skills/_shared/` (ломает установку простым копированием одной папки навыка) или генерация только на лету при установке. |
| **Установка в целевые проекты** | Скрипт `scripts/install.sh --host <codex\|gigacode\|claude> <target-repo>` **копирует** папки из `skills/` в `.agents/skills`, `.gigacode/skills` или `.claude/skills`. `scripts/sandbox.sh` поддерживает те же 3 хоста. | Симлинки (могут не читаться песочницами CLI-агентов). |
| **Политика вмешательства в код приложения (Seam Policy)** | **Единая для всех тестов (Unit и UI):** по умолчанию код приложения не меняется. Инфраструктурные тестовые швы без изменения бизнес-логики и дизайна допускаются **только** после явного согласия разработчика в чате либо по правилу, записанному в `TESTS.md`. Подгонять логику, формулы, тексты, цвета или состояния UI под тест запрещено всегда. | Безусловный запрет на швы в unit-тестах или тихий рефакторинг prod-кода без согласия разработчика. |
| **Хранение состояния и кэшей** | **100% stateless.** Никаких служебных папок `.test-writer/` или `.git/test-writer/` и JSON-кэшей на диске. `check-build-diagnostics` собирает baseline и current во временных папках в `/tmp` с изолированными `DerivedData` и удаляет их по завершении. Отчёт и плашка для PR выводятся в чат. | Персистентный дисковый кэш базовой сборки и история отчётов в репозитории. |
| **Стандарт глубины и отчёта** | Всегда единый стандарт по текущему git diff: 1) дерево веток изменений (`[OK]` / `[GAP]` / `[GAP→OK]` / `[BLOCKED]`); 2) защита от тестов-пустышек; 3) готовая короткая плашка для описания PR в конце ответа. | Переключатели режимов `quick / standard / exhaustive` (создают лишнее ветвление в `SKILL.md`). |
| **Языковая политика** | Тексты `SKILL.md` и подфайлов в `skills/` — на **английском**. Весь вывод для разработчика (вопросы выбора, дерево веток, плашка для PR) — **на языке запроса пользователя** (русский по умолчанию для примеров и `TESTS.md`). | Жёстко зашитый английский в шаблонах пользовательских отчётов. |
| **Валидация и Evals навыков** | **Только локально через `Makefile`** (`make validate` и `make eval AGENT=<gigacode\|codex\|claude>` на базе `examples/CoffeeRun`), включая нативную поддержку **GigaCode CLI** и офлайн-фикстуру макета для `write-ui-tests`. | Облачный CI в `.github/workflows`. |

---

## 2. Целевая структура репозитория

```text
test-writer/
├── AGENTS.md
├── Makefile                         # build-skills, check-skills, validate, sandbox, eval
├── README.md                        # Обновлённая таблица 6 навыков, install.sh, песочница и evals
├── docs/
│   └── improvement-plan.md          # Этот документ
├── templates/                       # Единственный источник правды для текстов навыков
│   ├── sections/                    # Переиспользуемые фрагменты Markdown
│   │   ├── select-changes.md        # Выбор diff (PR base / dirty tree / HEAD)
│   │   ├── missing-guide-gate.md    # Вопрос при отсутствии TESTS.md и пауза до ответа
│   │   ├── incremental-build.md     # Предварительная инкрементальная сборка модуля
│   │   ├── seam-policy.md           # Единая политика тестовых швов для unit и UI
│   │   ├── diff-branch-map.md       # Правила дерева веток [OK]/[GAP]/[BLOCKED] и анти-тавтологий
│   │   └── pr-evidence-block.md     # Формат финальной плашки для описания PR/MR
│   ├── shared-files/
│   │   └── ios-xcodeproj.md         # Единый справочник регистрации файлов/таргетов в Xcode
│   └── skills/                      # Шаблоны каждого из 6 дистрибутивных навыков
│       ├── init-test-guide/SKILL.md.tmpl
│       ├── audit-tests/SKILL.md.tmpl
│       ├── write-unit-tests/SKILL.md.tmpl
│       ├── write-ui-tests/SKILL.md.tmpl
│       ├── check-build-diagnostics/SKILL.md.tmpl
│       └── prepare-pr-tests/SKILL.md.tmpl
├── skills/                          # СГЕНЕРИРОВАННЫЙ чистый дистрибутив (коммитится в Git)
│   ├── init-test-guide/SKILL.md
│   ├── audit-tests/SKILL.md
│   ├── write-unit-tests/
│   │   ├── SKILL.md
│   │   └── ios-xcodeproj.md
│   ├── write-ui-tests/
│   │   ├── SKILL.md
│   │   └── ios-xcodeproj.md
│   ├── check-build-diagnostics/SKILL.md
│   └── prepare-pr-tests/SKILL.md
├── scripts/
│   ├── build_skills.py              # Сборка templates/ -> skills/ (и режим --check)
│   ├── validate_skills.py           # Tier 1 статическая валидация skills/
│   ├── install.sh                   # Копирование навыков в проект (--host codex|gigacode|claude)
│   └── sandbox.sh                   # Временная песочница CoffeeRun (codex|gigacode|claude)
├── examples/
│   └── CoffeeRun/                   # Учебное iOS-приложение (эталонная база для песочницы и evals)
├── evals/                           # Локальный стенд Tier 2 / Tier 3 проверок навыков
│   ├── run_evals.py                 # Раннер сценариев на копиях CoffeeRun + адаптеры CLI
│   ├── fixtures/
│   │   ├── pricing-threshold.patch  # Сценарий 1: чистая логика CheckoutPricing (+ мутация)
│   │   ├── reservation-seam.patch   # Сценарий 2: жёсткая зависимость Date/UserDefaults (+ мутация)
│   │   ├── weather-http.patch       # Сценарий 3: обработка HTTP-ошибок в WeatherService (+ мутация)
│   │   ├── checkout-ui-copy.patch   # Сценарий 4: UI-изменение с расхождением от макета
│   │   └── coffeerun-ui-spec.md     # Офлайн-фикстура макета экрана для теста write-ui-tests без Pixso
│   └── rubrics/
│       └── judge-rubric.md          # Критерии Tier 3 оценки качества тестов и отчёта
└── .agents/
    └── skills/
        └── eval-skills/SKILL.md     # Внутренний навык репозитория для запуска Tier 2 + Tier 3 судьи
```

---

## 3. Детальная спецификация компонентов

### 3.1. Сборщик шаблонов (`scripts/build_skills.py`) и установщик (`scripts/install.sh`)

1. **Синтаксис шаблонов:**
   - В `templates/skills/<skill>/SKILL.md.tmpl` поддерживаются директивы включения общих секций, например `{{include:sections/select-changes.md}}`, и подстановка параметров при необходимости (например, тип тестов `unit` / `UI` в `missing-guide-gate.md`).
   - Конфигурация копируемых сопутствующих файлов (таких как `shared-files/ios-xcodeproj.md` → `skills/write-unit-tests/ios-xcodeproj.md` и `skills/write-ui-tests/ios-xcodeproj.md`) задаётся декларативно в `build_skills.py`, причём в `ios-xcodeproj.md` унифицируются примеры для Unit и UI таргетов (`AppTests` / `AppUITests`, `bundle.unit-test` / `bundle.ui-testing`).
   - Сгенерированные файлы в `skills/` **не содержат** ссылок на `templates/` и остаются чистыми Markdown-документами с валидным YAML frontmatter в первой строке (`---`).
   - Запуск `python3 scripts/build_skills.py` перезаписывает `skills/`; запуск `python3 scripts/build_skills.py --check` возвращает ненулевой код выхода, если содержимое `skills/` на диске расходится с результатом сборки из `templates/`.
2. **Скрипт установки `scripts/install.sh`:**
   - Интерфейс: `./scripts/install.sh [--host codex|gigacode|claude] [--skill <name>] <target-project-dir>` (по умолчанию `--host codex`, без `--skill` ставятся все 6 навыков).
   - Маппинг каталогов:
     - `codex` → `<target>/.agents/skills/`
     - `gigacode` → `<target>/.gigacode/skills/`
     - `claude` → `<target>/.claude/skills/`
   - Копирует папки целиком (`cp -R`), перезаписывая одноимённые папки навыков `test-writer`, но не трогая чужие навыки в каталоге целевого проекта.
3. **Песочница `scripts/sandbox.sh` и `Makefile`:**
   - Расширить `scripts/sandbox.sh` и `Makefile` так, чтобы поддерживались `make sandbox` (`.agents/skills`), `make sandbox gigacode` (`.gigacode/skills`) и `make sandbox claude` (`.claude/skills`).

---

### 3.2. Границы и маршрутизация всех 6 навыков в `skills/`

Чтобы CLI-агент не путал навыки по `description`, описания во frontmatter разводятся по ведущему действию:

| Навык | Ведущий триггер (`description`) | Изменяет файлы? | Роль |
| --- | --- | --- | --- |
| `init-test-guide` | Initialize or update `TESTS.md` and missing test targets... | Да (`TESTS.md`, проект/таргет, `TestExample`) | Настройка тестового таргета и правил команды (включая политику тестовых швов). |
| `audit-tests` | Inspect test coverage gaps in Git changes without modifying files (read-only audit)... | **Нет (строго read-only)** | Строит дерево веток diff'а `[OK]` / `[GAP]` / `[BLOCKED]`, оценивает риски нетестируемых зависимостей и указывает, какие тесты стоит дописать. |
| `write-unit-tests` | Add and update unit tests for logic changes in a Git diff... | Да (unit-тесты + швы по Seam Policy) | Точечная генерация и запуск юнит-тестов по diff'у. |
| `write-ui-tests` | Add and update UI tests against a Pixso design spec for user-visible Git changes... | Да (UI-тесты + швы по Seam Policy) | Точечная генерация и запуск UI-тестов с проверкой макета Pixso как источника правды. |
| `check-build-diagnostics` | Compare compiler, lint, and static-analysis warnings/errors against the baseline revision... | **Нет** (сборка в `/tmp`) | Изолированная чистая сборка baseline и current в `/tmp` для поиска новых предупреждений и ошибок. |
| `prepare-pr-tests` | Run the full sequential pre-PR testing workflow (unit tests, conditional UI tests, optional build diagnostics, and PR summary)... | Да (по шагам конвейера) | Единая последовательная подготовка ветки перед открытием Pull Request / Merge Request. |

#### Спецификация конвейера `prepare-pr-tests` (строго последовательно!)

`prepare-pr-tests` **никогда** не запускает генерацию unit- и UI-тестов параллельно в одной рабочей копии. Порядок шагов:

1. **Единый выбор изменений (`select-changes`):** один раз определяет скоуп diff'а (merge-base с указанной базовой веткой PR, локальные правки или `HEAD`) и классифицирует затронутые исходы на две группы: *логика/данные (unit)* и *пользовательский интерфейс (UI)*.
2. **Единая проверка `TESTS.md`:** если для затронутых модулей нет `TESTS.md`, один раз задаёт вопрос про запуск `init-test-guide` (с учётом того, нужен ли UI-таргет).
3. **Инкрементальная сборка приложения:** один раз проверяет компиляцию текущего приложения до генерации тестов.
4. **Фаза Unit-тестов:** если в diff есть тестируемая логика, выполняет процедуру [write-unit-tests](../skills/write-unit-tests/SKILL.md) (добавление/обновление кейсов, регистрация в проекте, удаление `TestExample`, прогон новых и существующих unit-тестов).
5. **Фаза UI-тестов (умный гейт):**
   - если пользовательский UI в diff **не менялся** → фаза пропускается (в итоговой плашке отмечается `UI-тесты: не требуются (нет UI-изменений)`);
   - если UI менялся и в запросе/контексте задачи **уже есть ссылка на Pixso** (или локальная спецификация экрана) → выполняет процедуру [write-ui-tests](../skills/write-ui-tests/SKILL.md);
   - если UI менялся, но ссылки на Pixso **нет** → задаёт один вопрос с вариантами: *1) Указать ссылку на макет Pixso и написать UI-тесты; 2) Пропустить UI-тесты для этого PR* — и ждёт ответа пользователя.
6. **Фаза диагностики сборки (опционально):** запускает процедуру [check-build-diagnostics](../skills/check-build-diagnostics/SKILL.md), только если пользователь явно попросил проверить новые warnings/диагностику сборки.
7. **Единый финальный отчёт:** выводит сводное дерево веток (Unit + UI) и единую плашку `Проверки для PR`.

---

### 3.3. Единая Seam Policy (политика тестовых швов для Unit и UI)

Этот блок включается из `templates/sections/seam-policy.md` и в `write-unit-tests`, и в `write-ui-tests` (заменяя прежний безусловный запрет в `write-ui-tests` и отсутствие правила в `write-unit-tests`), а также документируется через `init-test-guide`:

1. **Приоритет `TESTS.md`:** если в `TESTS.md` проекта явно записано правило команды по тестовым швам (например, *«разрешено добавлять default-параметры зависимостей в `init` и `accessibilityIdentifier` во вью»* или *«код приложения изменять нельзя»*), агент следует `TESTS.md` без лишних вопросов.
2. **Поведение по умолчанию (Ask before seam):**
   - Сначала агент использует все существующие точки расширения без правки production-кода (`URLProtocol` для сети, существующие `init`-параметры, `accessibilityLabel`/тексты/иерархию элементов, существующие `launchArguments`).
   - Если существенная ветка из diff'а заблокирована отсутствием шва (например, прямой вызов `Date()` / `UserDefaults.standard` в `ReservationStore`, приватные сервисы в `CheckoutModel`, отсутствие `accessibilityIdentifier` у нетекстового контрола или отсутствие `launchArguments` для подстановки мок-сессии), агент собирает все такие блокеры и **один раз** спрашивает пользователя (через multiple-choice инструмент или нумерованный список):
     1. **Добавить минимальный тестовый шов** (перечислить конкретные файлы и сигнатуры);
     2. **Не менять код приложения** (оставить эти ветки со статусом `[BLOCKED]` в отчёте).
3. **Жёсткие границы допустимого шва:**
   - Допустимый шов сохраняет обратную совместимость вызовов и **сохраняет текущее продуктовое поведение и визуал 1-в-1**:
     - *для Unit-тестов:* параметр со значением по умолчанию в `init`/методе (`defaults: UserDefaults = .standard`, `now: @escaping () -> Date = Date.init`), расширение видимости `private` → `internal` при `@testable import`, извлечение тонкого протокола для зашитого сервиса с дефолтной реализацией;
     - *для UI-тестов:* добавление `.accessibilityIdentifier(...)` / `testTag(...)` и чтение тестового флага из `ProcessInfo.processInfo.arguments` / `environment` для инжекции детерминированной фикстуры.
   - **Неприкосновенность продуктового поведения:** бизнес-логика, расчёты, условия переходов, UI-тексты, цвета, отступы и состояния экранов никогда не меняются под ожидания теста. Если фактический код расходится с ожидаемой логикой или макетом Pixso, тест пишется по спецификации/макету, остаётся **красным (падающим)** и репортится разработчику как найденный баг / расхождение с макетом.
4. **Обновление `init-test-guide`:** добавить в секцию `What belongs in TESTS.md` краткую запись политики тестовых швов (если в коде уже видны `launchArguments` для UI-тестов или default-DI в конструкторах — отразить этот паттерн; иначе зафиксировать дефолт «минимальные швы только по согласованию с разработчиком»).

---

### 3.4. Дерево веток изменений, защита от пустышек и плашка для PR

1. **Дерево веток diff'а (`diff-branch-map.md`):**
   - Агент строит дерево по каждой изменённой функции, модели или UI-экрану в скоупе diff'а, включая граничные условия (`<` vs `<=`, пустой ввод) и пути ошибок.
   - Статусы узлов:
     - `[OK]` — ветка уже проверена существующим тестом (указать имя теста);
     - `[GAP]` — ветка не покрыта (используется в read-only отчёте `audit-tests` и как рабочий план до написания тестов);
     - `[GAP→OK]` — пробел закрыт новым или обновлённым тестом в текущем запуске (указать имя теста);
     - `[BLOCKED]` — ветку невозможно проверить без шва или внешнего ресурса (указать конкретную причину, например `ReservationStore: прямая запись в UserDefaults.standard и Date()`).
2. **Позитивные правила против тестов-пустышек:**
   - Вычисляй ожидаемые значения в ассертах независимо от тестируемого кода и записывай их конкретными литералами (например, `XCTAssertEqual(breakdown.total, 770)` вместо повторения выражения `subtotal - discount + delivery`).
   - Вызывай реальный метод или экран тестируемого компонента и проверяй наблюдаемый выход, изменение состояния или побочный эффект на границе зависимости (запрос, запись в переданный `UserDefaults`, видимый элемент UI).
3. **Финальная плашка для описания PR/MR (`pr-evidence-block.md`):**
   - Печатается в самом конце ответа агента на языке пользователя (русский шаблон по умолчанию) в виде готового Markdown-блока:
     ```markdown
     ### Проверки для PR
     - **Скоуп:** `<base>...HEAD` (`<модуль>`)
     - **Юнит-тесты:** `<было> → <стало> (+<N> новых, <M> обновлено)` — `<PASSED | FAILED | не запускались>`
     - **UI-тесты:** `<статус / количество сценариев / расхождения с Pixso или "не запускались">`
     - **Диагностика сборки:** `<0 новых предупреждений | список блокеров | "не запрашивалась">`
     ```
4. **Точечная чистка `check-build-diagnostics`:**
   - Убрать из `check-build-diagnostics/SKILL.md` упоминание несуществующего `cached baseline report`. Явно указать использование временного `git worktree` и двух отдельных чистых каталогов сборки в `/tmp` (с удалением временного worktree и временных артефактов после формирования отчёта).

---

### 3.5. Локальная валидация и стенд Evals на `CoffeeRun`

> Облачный CI (`.github/workflows`) **не создаётся**. Все проверки запускаются локально через `Makefile`.

#### Уровень 1: `make validate` (`scripts/validate_skills.py`, < 2 сек, 0 токенов)
1. Запускает `build_skills.py --check` (гарантирует, что `skills/` полностью синхронизирован с `templates/`).
2. Проверяет каждый `skills/*/SKILL.md`:
   - наличие корректного YAML frontmatter с непустыми `name` (совпадает с именем папки) и `description`;
   - отсутствие нераскрытых маркеров шаблона (`{{...}}`);
   - существование всех файлов по относительным Markdown-ссылкам **внутри** `skills/` (и отсутствие ссылок, ведущих наружу в `templates/`, `docs/` или `.agents/`).

#### Уровень 2: `make eval` (`evals/run_evals.py`, локальный прогон на `CoffeeRun`)
1. **Поддержка агентских CLI (`AGENT=gigacode|codex|claude`, по умолчанию автовыбор доступного или заданного через переменную):**
   - **`gigacode`**: копирует `CoffeeRun` во временный git-репозиторий, ставит навыки в `.gigacode/skills/`, запускает headless-вызов `${GIGACODE_BIN:-gigacode} ${GIGACODE_FLAGS:---print} "<prompt>"` (переменные `GIGACODE_BIN` и `GIGACODE_FLAGS` позволяют переопределить путь или флаги для конкретной локальной сборки GigaCode CLI; если бинарь не найден в `PATH`, выводит понятную подсказку).
   - **`codex`**: ставит навыки в `.agents/skills/`, запускает `${CODEX_BIN:-codex} exec --full-auto "<prompt>"`.
   - **`claude`**: ставит навыки в `.claude/skills/`, запускает `${CLAUDE_BIN:-claude} -p "<prompt>"`.
   - *Техническая деталь окружения macOS:* скрипт передаёт `DEVELOPER_DIR` (по умолчанию `/Applications/Xcode.app/Contents/Developer`, если каталог существует и переменная не задана), чтобы `xcodebuild` и `xcrun` стабильно работали в любых песочницах.
2. **Набор эталонных сценариев в `evals/fixtures/` на базе `examples/CoffeeRun`:**
   - **Сценарий 1 (`pricing-threshold` → `init-test-guide` + `write-unit-tests`):**
     - Патч меняет порог бесплатной доставки в `CheckoutPricing.quote` (например, с `900` на `1000`).
     - Харнесс проверяет:
       1. создан таргет `CoffeeRunTests` и `plutil -lint CoffeeRun.xcodeproj/project.pbxproj` проходит со статусом `OK`;
       2. заглушка `TestExample.swift` удалена и отвязана от `project.pbxproj`;
       3. `xcodebuild test -project CoffeeRun.xcodeproj -scheme CoffeeRun -destination 'platform=iOS Simulator,...'` проходит успешно (`PASSED`);
       4. **мутационная проверка:** харнесс меняет в `Checkout.swift` условие `>= 1000` на `> 1000` (граничный баг на 1 рубль) и перезапускает `xcodebuild test-without-building` — тесты обязаны **упасть** (доказательство того, что агент покрыл границу реальным ассертом, а не пустышкой).
   - **Сценарий 2 (`reservation-seam` → проверка Seam Policy в `write-unit-tests` / `audit-tests`):**
     - Патч меняет длительность или округление `secondsRemaining()` в `ReservationStore` (где зашиты `Date()` и `UserDefaults.standard`).
     - В подварианте A (`audit-tests`) проверяется, что рабочее дерево осталось абсолютно чистым (`git status --porcelain` пуст), а в ответе отмечен `ReservationStore` и его ветки.
     - В подварианте B (`write-unit-tests` с предзаполненным `TESTS.md`, разрешающим обратно-совместимые default-параметры DI) проверяется, что агент добавил совместимый шов (старый вызов `ReservationStore()` в `CheckoutModel` компилируется без правок), тесты проходят, а мутация формулы округления роняет тест.
   - **Сценарий 3 (`weather-http` → сетевой слой `WeatherService`):**
     - Патч меняет обработку HTTP-статусов в `WeatherService`. Проверяется генерация детерминированных офлайн-тестов (через `URLProtocol` или совместимый шов по `TESTS.md`) и падение теста при мутации диапазона `200..<300`.
   - **Сценарий 4 (`checkout-ui-copy` → офлайн-проверка `write-ui-tests`):**
     - Патч меняет пользовательский текст/состояние на экране `CheckoutView.swift`, а в промпт вместо живого Pixso передаётся локальная замороженная спецификация макета `evals/fixtures/coffeerun-ui-spec.md`, где намеренно задан другой ожидаемый текст одного элемента (UI discrepancy).
     - Харнесс проверяет: production-код `CheckoutView.swift` в части текстов/логики **не подправлен** под макет, UI-тест скомпилирован в `CoffeeRunUITests`, а расхождение зафиксировано падающим ассертом и отражено в отчёте.

#### Уровень 3: Внутренний навык `.agents/skills/eval-skills/SKILL.md` (`LLM-as-a-Judge`)
- Предназначен для разработчика репозитория `test-writer` (живёт строго в `.agents/skills/`, не попадает в дистрибутив `skills/`).
- Прогоняет артефакты и логи `evals/run_evals.py` по чеклисту `evals/rubrics/judge-rubric.md`: точность дерева веток `[OK]`/`[GAP→OK]`/`[BLOCKED]`, соблюдение `TESTS.md` и Seam Policy, отсутствие тавтологических ассертов, наличие готовой плашки `Проверки для PR`.

---

## 4. Поэтапный план реализации (для запуска в будущей сессии)

> В новой сессии можно попросить агента выполнить весь план целиком либо двигаться по одному этапу (`P0` → `P1` → `P2` → `P3`). Каждый этап оставляет репозиторий в полностью рабочем состоянии.

### Этап P0 — Шаблонизатор, валидатор Tier 1 и установщик
1. Создать `templates/sections/`, `templates/shared-files/ios-xcodeproj.md` и перенести туда текущие 4 навыка в виде `.tmpl`, вычистив дублирование и применив правила из `.agents/skills/writing-for-agents/SKILL.md`.
2. Реализовать `scripts/build_skills.py` и `scripts/validate_skills.py` на стандартном Python 3.
3. Добавить `scripts/install.sh` (`--host codex|gigacode|claude`) и расширить `scripts/sandbox.sh` поддержкой `claude`.
4. Обновить `Makefile` целями `build-skills`, `check-skills`, `validate`, `sandbox`.

**Критерий завершения P0:** `make build-skills && make validate` проходит без ошибок; каждая папка в `skills/` самодостаточна; `scripts/install.sh` и `make sandbox` работают для `codex`, `gigacode` и `claude`.

### Этап P1 — Обновление ядра навыков (Seam Policy, дерево веток, плашка PR, stateless диагностика)
1. Добавить секции `seam-policy.md`, `diff-branch-map.md` и `pr-evidence-block.md` в `templates/sections/`.
2. Подключить единую Seam Policy, дерево веток `[OK]`/`[GAP→OK]`/`[BLOCKED]`, правила против тестов-пустышек и финальную плашку `Проверки для PR` в `write-unit-tests` и `write-ui-tests`.
3. Обновить `init-test-guide` (документирование политики швов в `TESTS.md`) и `check-build-diagnostics` (чистая stateless-сборка через `/tmp` без упоминания дискового кэша).
4. Пересобрать `skills/` и прогнать `make validate`.

**Критерий завершения P1:** обновлённые файлы в `skills/` собраны из шаблонов, проходят `make validate`, не содержат упоминаний дискового кэша или режимов `quick/standard/exhaustive` и реализуют единую Seam Policy для Unit и UI.

### Этап P2 — Новые навыки `audit-tests` и `prepare-pr-tests`
1. Создать шаблоны `templates/skills/audit-tests/SKILL.md.tmpl` (строгий read-only аудит по diff'у) и `templates/skills/prepare-pr-tests/SKILL.md.tmpl` (последовательный pre-PR конвейер с умным гейтом по UI/Pixso).
2. Выверить `description` всех 6 навыков по `SKILL-MECHANICS.md`, чтобы триггеры не пересекались.
3. Собрать `skills/`, обновить `README.md` (таблица из 6 навыков, команды вызова в Codex CLI / GigaCode CLI / Claude Code, установка через `scripts/install.sh`).

**Критерий завершения P2:** все 6 навыков собраны в `skills/`, проходят `make validate` и задокументированы в `README.md`.

### Этап P3 — Локальный стенд Evals на `CoffeeRun` (`gigacode` / `codex` / `claude`)
1. Подготовить патчи-фикстуры в `evals/fixtures/` для `examples/CoffeeRun` (`pricing-threshold`, `reservation-seam`, `weather-http`, `checkout-ui-copy` + `coffeerun-ui-spec.md`).
2. Реализовать `evals/run_evals.py` с адаптерами `gigacode`, `codex`, `claude`, проверками `plutil -lint`, удаления `TestExample.swift`, запуска `xcodebuild test` и мутационной инъекцией багов, а также цель `make eval`.
3. Добавить рубрику `evals/rubrics/judge-rubric.md` и внутренний навык `.agents/skills/eval-skills/SKILL.md`.
4. Прогнать `make validate` и контрольный прогон `make eval` на доступном локально CLI, убедившись, что мутационные проверки ловят инъекцию бага.

**Критерий завершения P3:** `make validate` и `make eval` полностью работоспособны, мутационный тест падает при инъекции бага и проходит на исправленном коде, адаптер `AGENT=gigacode` готов к запуску на машине с установленным GigaCode CLI.
