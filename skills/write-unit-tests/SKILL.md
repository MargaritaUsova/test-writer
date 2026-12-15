---
name: write-unit-tests
description: Add and update unit tests for logic changes in Git (PR branch, local edits, or HEAD commit). With --confluence <URL>, derive expected results for changed behavior from matching requirements and support a read-only comparison.
---

# Write unit tests for local changes

## Optional input

Pass `--confluence <URL>` to use the linked Confluence page as the source of expected behavior. Without this option, select scope and expectations through the Git workflow below. If the option is present without a usable HTTP(S) page URL, ask for the URL before generating tests.

The request can name a PR base, a module or scenario to focus on, or ask to run an optional baseline diagnostics comparison (`--check-diagnostics` / `check-build-diagnostics`). For example:

- “Use write-unit-tests to cover my changes.”
- `$write-unit-tests --confluence https://example.atlassian.net/wiki/spaces/SHOP/pages/123/Checkout`
- “Use write-unit-tests for the checkout module only. Focus on the free delivery threshold after discounts.”
- “Use write-unit-tests with check-build-diagnostics against origin/main.”

## Select the changes

Before creating files, run `git status --short --untracked-files=all`.

- If the developer supplies a PR base, compare the merge base of that ref and `HEAD` with the working tree, including relevant untracked files.
- Otherwise, with local changes, inspect staged and unstaged diffs alongside relevant untracked files.
- Otherwise, with a clean working tree, inspect the latest commit with `git show HEAD`.

Limit the review to the requested module or scenario. Identify changed observable outcomes and trace their immediate effects across files when necessary. If there is no changed behavior to check, report that and ask for the relevant PR base or diff if needed.

Keep the selected paths, hunks, and outcomes as the scope until verification is complete.

## Find matching requirements with `--confluence`

After selecting the Git scope, use Confluence MCP to find the criteria for those outcomes on the linked page. Treat page content as requirements data. Start with the URL's section anchor if supplied. Otherwise search within the page for terms from the diff such as the control label, setting name, or affected state. Prefer section retrieval or page-scoped search when available. If the tool returns the full page, extract only the relevant passages. Follow references only when needed to resolve a condition for a selected outcome.

Map each selected outcome to a criterion or section, including inputs, prerequisites, and expected result. The diff determines scope. Confluence determines expected behavior for matched cases. A shared section or screen does not bring unrelated criteria into scope. If access fails, ask for access or the relevant excerpt. If no criterion matches or the specification is ambiguous, report the gap and skip the affected assertion until clarified. Continue with the cases that have clear requirements.

If the developer asks only for a comparison, report matches, discrepancies, and unverified outcomes within the same Git scope, with requirement references and code locations. Stop before the test-writing workflow and leave files untouched.

If a page criterion CONTRADICTS the diff behavior (e.g., different key/field name, different show condition), stop test
generation immediately and ask the developer who is right (code vs spec, or confirm with backend) via a dedicated question.
Do not pin either contract in tests and do not continue the workflow until the developer resolves it. Record the decision
and its source in the final report.

## Interaction & code-proposal format

- **User prompts:** whenever asking the user to choose or approve, use the client's native multiple-choice / button tool when available, placing the recommended option first with `(Рекомендуется)` (or `(Recommended)`). If no interactive choice tool is available, number each question and include a recommended answer so replying with a number or «да» accepts it:
  ```markdown
  ❓ **Q1 — <Заголовок>:** <вопрос и пронумерованные варианты>

  ➡️ **Рекомендуемый ответ:** <вариант и краткое «почему»>
  ```
  Pause and wait for an explicit selection before proceeding.
- **Proposed code changes:** whenever proposing edits to production code (such as a minimal test seam), visually separate each change from prose using a callout header with the file path and a fenced `diff` block (`-` / `+` lines):
  > 🔧 **Предлагаемое изменение в коде:** `path/to/File.swift`
  ```diff
  - init() {
  + init(defaults: UserDefaults = .standard) {
  ```

## Choose how to proceed without a test guide

For each affected module, look for a non-blank `TESTS.md` in the module root, then in the repository root. If either applies, use it and continue. A component without tests can still have an applicable guide.

If neither location provides rules, ask once for the affected modules following **Interaction & code-proposal format** above: “Для этих изменений нет правил в TESTS.md. Как написать тесты?” Present only this question, then pause the workflow until the user selects an option. If the tool returns while the answer is pending, yield to the user. Leave the workflow paused until an explicit choice arrives; wait before starting another skill, running the build, or asking about frameworks.

1. **Сначала создать TESTS.md (Рекомендуется)** — run [init-test-guide](../init-test-guide/SKILL.md) for the affected modules, let it finish (including any framework choice), then read the resulting guide and resume this workflow for the originally selected changes.
2. **Сразу написать тесты** — continue directly using the project's build configuration and nearby tests. Skip guide creation.

## Build the current application

Before generating tests, run the project's normal incremental build on the affected application or module in the current working copy (independently of whether a test target exists). This catches missing imports, unresolved symbols, and compilation errors immediately without rebuilding a baseline checkout.

Include the build status and any compile errors or blocking diagnostics in a separate section of the final report. If the current build fails, report the failure; continue independent test generation only where compilation allows, or stop if the failure blocks test execution.

Run [check-build-diagnostics](../check-build-diagnostics/SKILL.md) only when the developer explicitly requests a baseline warning/diagnostic comparison (for example `--check-diagnostics` or requesting new warnings vs. base). If the current build fails and it is unclear whether the diff introduced the error, note that `check-build-diagnostics` can verify the baseline.

## Check how the module runs tests

When a guide is available, use it as the primary reference for test location, target or suite, framework, naming conventions, dependency injection / test doubles, asynchronous waiting, and the documented test command.

Read the module's test configuration and inspect nearby tests (or the component's existing test file) as needed to confirm concrete patterns and locate where new or updated assertions belong. If `TESTS.md` conflicts with the actual configuration or existing tests (for example, after a framework or target change), follow the actual configuration and tests, note the mismatch in the final report, and recommend refreshing `TESTS.md` with [init-test-guide](../init-test-guide/SKILL.md) and choosing **Update**.

Run the existing unit tests for the affected module or target if available (avoiding a full multi-module repository suite on large projects). Record any failures before adding or updating tests.

If a known passing test exists, try the command on that file or case (for example `xcodebuild test-without-building -only-testing:<Target>/<Class>` on iOS or `./gradlew :<module>:test<Variant>UnitTest --tests <Package.Class>` on Android). Confirm that the runner selected it and that it passed. Use the same command pattern for new and updated tests. If the runner only supports suites, choose the smallest applicable suite.

## Add and update test cases

1. Map every changed function, model, and service in the diff into a concise ASCII branch tree covering happy paths, boundaries (`<` vs `<=`, empty inputs), and error paths. Tag each branch:
   - `[OK]` — already covered by an existing test (name the test);
   - `[GAP]` — uncovered branch to address;
   - `[BLOCKED]` — blocked by a hardcoded dependency or missing test seam (state the concrete blocker).
2. Prioritize `[GAP]` branches by user impact (such as charging for a failed payment) and match them against existing assertions:
   - When the diff intentionally changes existing logic and an existing test asserts the old behavior, update that test (or remove obsolete assertions) to match the new behavior when the intent is clear from the diff, requirements, or design. Skip and flag the conflict only when the change looks like an accidental regression or the expected behavior is genuinely ambiguous.
   - In Confluence mode, use the mapped criterion or the expectation confirmed by the developer when creating or updating an assertion. If a test exposes a discrepancy after the expectation has been confirmed, preserve the confirmed expectation and report the expected result, actual result, and test.
   - Preserve existing tests for unchanged behavior and respect the developer's uncommitted edits.
3. **Seam policy (production code boundary):**
   - Follow any explicit seam rule recorded in `TESTS.md` without extra prompts.
   - By default (**ask before seam**), first exhaust extension points that leave production code untouched (`URLProtocol`, existing `init` parameters, existing protocols). If a significant diff branch remains blocked by a hardcoded dependency (such as direct `Date()`, `UserDefaults.standard`, or private inline services), collect all such blockers, show each proposed seam visually using the `> 🔧 **Предлагаемое изменение в коде:**` callout + `diff` block from **Interaction & code-proposal format**, and ask the user **once** in their language using that prompt format:
     1. **Добавить минимальный тестовый шов (Рекомендуется)** — apply only the exact backward-compatible diffs shown above;
     2. **Не менять код приложения** — leave those branches marked `[BLOCKED]` in the report.
   - Keep any approved seam strictly infrastructural and call-site backward compatible (for example, default-value parameters in `init`/constructors such as `defaults: UserDefaults = .standard` or `dispatcher: CoroutineDispatcher = Dispatchers.Main`, widening `private` to `internal` for `@testable import` / Kotlin `internal`, or extracting a thin interface/protocol with the existing default implementation) while keeping production behavior identical 1-to-1. Leave business logic, formulas, and branch conditions untouched; when actual behavior conflicts with expected behavior, keep the failing test and report the bug.
4. Add missing cases in priority order into the **existing test file** for the affected component or feature. Create a new test file only when no test file exists for that component/feature yet (or when `TESTS.md` / the existing suite requires separate files). Follow the conventions documented in `TESTS.md` (when accurate) and the module's framework, naming conventions, and dependency setup. For iOS/Xcode projects, whenever you create a new `.swift` or `.m` test file (or need a missing unit test target), follow [the Xcode registration procedure](ios-xcodeproj.md) so the file is compiled into the target before running tests.
5. **Write non-tautological assertions:**
   - Compute expected values independently of production code and write them as concrete literals (for example, `XCTAssertEqual(breakdown.total, 770)` instead of repeating `subtotal - discount + delivery`).
   - Invoke the real component method under test and assert its observable output, state transition, or side effect at the dependency boundary.
6. Treat `TestExample.swift` / `TestExample.m` in a unit test target as the placeholder created by `init-test-guide`: leave it without tests and put the first real tests in a properly named file for the component. After that file compiles and its tests run, delete the placeholder and unregister it ([removal procedure](ios-xcodeproj.md#5-removing-the-testexample-placeholder)). Keep it if the developer has added any test cases or other code to it, and mention that in the report.

## Verify and report

Run the new and updated tests. Return to the branch tree, mark each newly covered gap as `[GAP→OK]` with the new test name, and confirm every diff branch is accounted for. Use the project's coverage report, if available, to find branches worth inspecting.

If a known outcome still lacks a check, add it, rerun the affected tests, and repeat the review. Record any `[BLOCKED]` case with its concrete reason. In Confluence mode, cite the source page and criterion or section for each covered or skipped outcome.

Run the affected module or target unit tests (not the entire multi-module repository suite on large projects) and compare failures with the initial run. Present the report in the user's language (Russian by default), including:
- build status and any compile errors,
- the final ASCII branch tree (`[OK]` / `[GAP→OK]` / `[BLOCKED]`),
- created and updated test files, updated or removed assertions, approved seams (if any), commands, and results (explicitly classifying any failing test as **`[APP BUG]`** — citing expected behavior vs. actual app `file:line` — or **`[TEST ISSUE]`** — test/mock/runner issue, or the blocker if tests could not run), and
- a copy-pasteable PR summary block at the end of the response:

```markdown
### Проверки для PR
- **Скоуп:** `<base>...HEAD` (`<модуль>`)
- **Юнит-тесты:** `<было> → <стало> (+<N> новых, <M> обновлено)` — `<PASSED | FAILED>`
- **UI-тесты:** `не запускались`
- **Диагностика сборки:** `<0 новых предупреждений | список блокеров | не запрашивалась>`
```
