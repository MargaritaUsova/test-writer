---
name: init-test-guide
description: Initialize or update TESTS.md and missing unit (or explicitly requested UI) test targets with project testing conventions.
---

# Document a module's testing conventions

Write `TESTS.md` for the coding agent that will add, update, and run tests. Use the heading “Правила написания тестов”. Address the agent directly with imperative rules. Document reusable conventions for the whole project or module, using existing tests as evidence. Keep individual test cases, links to test cases, product scenarios, sample test implementations, coverage plans, and test inventories out of the guide.

In Russian guides for Xcode, use “тестовый таргет” for a test target, “юнит-тесты” for unit tests, and “UI-тесты” for UI tests. Keep module and target identifiers exactly as spelled in the project configuration. For example: “Добавляй юнит-тесты модуля `CoffeeRun` в тестовый таргет `CoffeeRunTests`.” Substitute the project's actual names.

## Optional input

The request can target a specific module or explicitly request setting up a UI test target as well. By default, create only a missing unit test target; create a UI test target only when explicitly requested.

## Find the modules

Start at the repository root. Use the build configuration, targets, and test suites to match test files to modules. Include nested modules and tests stored outside source directories while excluding dependencies and build output. Report any paths you cannot assign to a module.

Write a guide in the root of each module with tests. If the project has no tests of its own, write one guide at the repository root using the same content rules.

## How to ask the user

Whenever this workflow needs a user decision (existing `TESTS.md`, ambiguous framework, or missing build definition):

- **Interactive buttons first:** use the client's native multiple-choice question tool when available in the current session, passing structured options so the user can pick with a click or keyboard. Put the recommended option first and mark it `(Рекомендуется)` (or `(Recommended)` in English).
- **Text fallback (when no interactive choice tool is available):** present numbered questions with a clear recommended answer so the user can reply with the option number or «да» to accept:

```markdown
❓ **Q1 — <Заголовок вопроса>:** <вопрос и пронумерованные варианты>

➡️ **Рекомендуемый ответ:** <вариант и краткое «почему»>
```

Wait for an explicit selection before editing; a dismissed menu or unanswered prompt leaves files untouched.

## Choose how to write each guide

Apply this rule to each destination `TESTS.md`, including a guide at the repository root. Create a missing or blank file (including whitespace-only content) directly from the project evidence.

For a non-empty guide, ask in the user's language following **How to ask the user** above. For Russian, ask “В `TESTS.md` уже есть правила. Что с ними сделать?” Use the actual relative path for a nested guide.

| Option label | Option description |
| --- | --- |
| Обновить правила (Рекомендуется) | Исправлю устаревшие сведения и ссылки. Заметки команды сохраню. |
| Написать заново | Заменю весь файл. Записи, которые есть только в нём, будут потеряны. |

Show Update first as the recommended choice. If the question tool has no description field, include the consequences in the option text.

On Update, recheck the framework against the current target and correct stale generated guidance. Preserve explicit team rules and flag any conflict with the code. On Regenerate, rebuild the guide from the current project. For several non-empty guides, identify each by path and allow a separate choice for each.

## Set up test targets

Inspect the selected module's build configuration, including schemes, test plans, source sets, and existing unit and UI targets. Reuse existing unit or UI test targets even if they have no test files. If the project has no application, library, or build definition, ask which module and stack to initialize.

Determine the framework before creating files. Inspect the sources that belong to the selected unit test target (and the existing UI test target, if present): imports, test declarations or base classes, and assertions. A starter test file counts. Check the target's runner and dependencies when the sources are inconclusive. Keep unit and UI targets separate. If frameworks differ by target or suite, document each scope separately. If a single unit test target mixes frameworks, list both and preserve the framework of an existing suite when extending it. For a new file, follow an explicit team rule or an established convention for its component. If neither resolves the choice, ask the team once and record its answer in `TESTS.md`. File counts alone do not establish a team preference. For a target with no framework evidence, consult comparable test targets and ask if the project gives no direction.

When the module lacks a **unit test target**, create the smallest runnable unit test setup by default before documenting it:

- **Xcode app:** Add a hosted unit testing bundle (`com.apple.product-type.bundle.unit-test`) for the app. Follow the project's generator if it uses one. For a directly maintained Xcode project, use a project editor such as the Ruby `xcodeproj` library (including a copy bundled with CocoaPods). Create the sources group and target, set the bundle product name (normally `PRODUCT_NAME = $(TARGET_NAME)`), add the app dependency, configure the test host and bundle loader for each build configuration, and include the bundle in the app scheme's Test action or its active test plan. Preserve existing actions and testables. If compilation needs a source file, add the placeholder described below.
- **Swift package:** Add a `.testTarget` depending on the selected library and a compilable test source under the package's test root.
- **Android Gradle module:** Reuse the Android plugin's local unit-test task and source set. Create the test source root if needed and configure the test framework through the project's dependency conventions. Use the existing variant and Gradle wrapper.

Create a missing **UI test target** only when the user explicitly requests UI test setup:

- **Xcode app:** Add a UI testing bundle (`com.apple.product-type.bundle.ui-testing`) using the project's generator or a project editor such as Ruby `xcodeproj`, set `PRODUCT_NAME = $(TARGET_NAME)`, `USES_XCTRUNNER = YES`, and `TEST_TARGET_NAME` pointing to the app target across build configurations, add the app dependency, and include the UI bundle in the app scheme's Test action or active test plan.
- **Android Gradle module:** Configure the `androidTest` source set and instrumentation test runner/dependencies (`testInstrumentationRunner`) according to the module's Gradle setup.

**Placeholder file `TestExample`.** When a newly created Xcode or Swift package test target (unit or UI) needs a source file to compile, add exactly one empty placeholder named `TestExample.swift` (or `TestExample.m` when the team writes tests for this target in Objective-C) in the target's test source root. It contains only the framework import and the comment `// Placeholder so the target compiles. Delete it after adding the first real test.` Leave test cases out of it and skip adding a placeholder to any target that already has source files. Android Gradle test source sets need no placeholder.

Verify any created or existing targets with the project's test build (for Xcode, run `xcodebuild build-for-testing` with the app scheme and a compatible simulator destination). Confirm that each selected target actually built (a skipped or no-source task leaves compilation unverified). Report setup failures precisely and skip generating sample business tests during initialization.

## What belongs in TESTS.md

Read the team instructions, build configuration, and any existing test layout. Write each convention as an instruction the agent can follow across the module:

- Specify the framework for new tests and the target or suite they belong to. Use the framework identified in the target inspection above.
- Describe the directory layout relative to the module root. Give paths for test files, mocks, stubs, and shared fixtures. Explain when a test double belongs alongside its suite and when it belongs in shared test support.
- Specify naming conventions for test files, suites, tests, and test doubles. Describe how to supply dependencies and wait for asynchronous work when a project-wide convention applies.
- Include the project's verified test command and any required scheme or target. Keep current setup problems in the response to the user.
- Document the team's test-seam policy for both unit and UI tests: if the codebase already uses default-parameter DI or `accessibilityIdentifier` / `launchArguments` test hooks, record that convention; otherwise record the default rule (“Минимальные инфраструктурные тестовые швы (default-параметры зависимостей, `accessibilityIdentifier`, `launchArguments`) вносятся только по согласованию с разработчиком; бизнес-логика и дизайн под тесты не меняются.”).
- If a target contains the `TestExample` placeholder, add the rule: “`TestExample.swift` — заглушка для сборки таргета. Не добавляй в неё тесты. Удали её, когда в таргете появится первый реальный тест.” Use the actual file name and extension.
- If a UI test target exists in the module (or was set up on explicit request), document UI test rules in a short dedicated subsection: the UI test target/suite and framework, UI runner command (including simulator/locale flags if required), element selector conventions (`accessibilityIdentifier`, `testTag`, or text matching), waiting practices, and how deterministic mocks or fixtures are passed into the app (such as `launchArguments`, `launchEnvironment`, or test fixtures). If no UI test target exists yet, note in one line that UI tests are not configured yet and are only set up on request.

## Show the target layout

Include a section titled “Структура тестов модуля <имя>” in `TESTS.md`, using the actual module name. Name the module under test, the test target (or suite), and its framework. Read their names from the build configuration where available. When the project has no existing layout, specify where to place new files using the platform conventions below. Document the target created or found during setup.

Show an annotated tree relative to the project root. Keep an established layout. Otherwise start with the build system's test source and resource directories. Put test files directly in the test source root or its component packages. Use this default for an Xcode app, substituting the module name:

```text
<Module>Tests/
├── <Component>Tests.swift   # Файл тестов компонента
├── TestDoubles/             # Общие моки, стабы и фейки
└── Resources/               # Файлы с тестовыми данными
```

For local JVM unit tests in an Android Gradle module, show the module's actual source set and package path. For example, a Kotlin module using the `java/` source root can use:

```text
<module>/src/test/
├── java/<package-path>/
│   ├── <Component>Test.kt   # Файл тестов компонента
│   └── doubles/             # Общие моки, стабы и фейки
└── resources/               # Файлы с тестовыми данными
```

Use `kotlin/` when it is the module's configured test source root, or `.java` for Java test files. If the module already has a UI test target (or one was created on explicit request), also show its UI test directory tree alongside the unit tree (for example `<Module>UITests/` on Xcode or `<module>/src/androidTest/` on Android) using the actual project paths. Render only the trees that apply to the module. In Russian, name the concrete kind (мок, стаб, фейк, шпион) when known. For the general concept use “тестовая замена зависимости”. Give the placement rule in concrete terms: “Если мок или стаб используется только в одном тестовом файле, храни его в этом файле или рядом с ним. Если он нужен нескольким наборам тестов, перенеси его в общий каталог”. Use the actual directory name in the last sentence. Explain target membership or resource loading when relevant. Create support and resource directories as they acquire files.

Report the guide path, the framework used to write tests, and whether the target was created or reused. State exactly what verification succeeded (build or test execution). Mention a diagnostic only when it blocks verification or requires a change to this test setup; explain its impact. Leave incidental compiler and linker warnings in the build log. A library named in a linker message does not establish which test API the project uses.
