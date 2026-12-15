---
name: prepare-pr-tests
description: "Run the full sequential pre-PR testing workflow: unit tests, conditional Pixso UI tests, optional build diagnostics, and a unified PR summary."
---

# Prepare tests before a Pull Request

Run the end-to-end pre-PR testing pipeline **strictly sequentially** in a single working copy. Execute each stage one after another so project files (`project.pbxproj`), build databases (`DerivedData`), and user prompts stay conflict-free.

## Optional input

The request can supply a PR base branch, a Pixso design or prototype link, a module focus, or a request to compare build diagnostics (`--check-diagnostics` / `check-build-diagnostics`). For example:

- “Use prepare-pr-tests against origin/main.”
- “Use prepare-pr-tests against origin/main with `<Pixso link>`.”
- “Use prepare-pr-tests against origin/main with check-build-diagnostics.”

## Step 1: Select changes once and classify scope

Run `git status --short --untracked-files=all`.

- If the developer supplies a PR base, compare the merge base of that ref and `HEAD` with the working tree, including relevant untracked files.
- Otherwise, with local changes, inspect staged and unstaged diffs alongside relevant untracked files.
- Otherwise, with a clean working tree, inspect the latest commit with `git show HEAD`.

Limit the pipeline to the requested module or scenario, if any. Classify affected outcomes into:
- **Logic outcomes (Unit):** business rules, models, services, validation, error paths;
- **User-visible outcomes (UI):** copy, element visibility, screen states, interactive controls, flows.

## Interaction & code-proposal format

- **User prompts:** for every decision point in this pipeline, use the client's native multiple-choice / button tool when available, placing the recommended option first with `(Рекомендуется)` (or `(Recommended)`). If no interactive choice tool is available, number each question and include a recommended answer so replying with a number or «да» accepts it:
  ```markdown
  ❓ **Q1 — <Заголовок>:** <вопрос и пронумерованные варианты>

  ➡️ **Рекомендуемый ответ:** <вариант и краткое «почему»>
  ```
  Pause and wait for an explicit selection before proceeding.
- **Proposed code changes:** whenever any stage proposes an edit to application code (such as a test seam), visually separate it from prose with a `> 🔧 **Предлагаемое изменение в коде:** \`<path>\`` callout and a fenced `diff` block (`-` / `+` lines).

## Step 2: Check `TESTS.md` once

For each affected module, look for a non-blank `TESTS.md` in the module root, then in the repository root.

If neither location provides rules, ask **once** for the affected modules in the user's language (Russian: “Для этих изменений нет правил в TESTS.md. Как подготовить тесты?”) following **Interaction & code-proposal format** above, then pause until the user selects:

1. **Сначала создать TESTS.md (Рекомендуется)** — run [init-test-guide](../init-test-guide/SKILL.md) for the affected modules (requesting a UI test target as well only when the developer already asked for UI tests or provided a Pixso link), read the resulting guide, and continue this pipeline.
2. **Сразу перейти к тестам** — continue using the project's build configuration and nearby tests.

## Step 3: Build the current application once

Run the project's normal incremental build on the affected application or module before generating tests. Record build status and any compile errors. If compilation fails in a way that blocks test execution, stop and report the failure (noting that [check-build-diagnostics](../check-build-diagnostics/SKILL.md) can check whether the error existed on the baseline).

## Step 4: Unit-test phase (when logic changed)

When the diff affects testable logic, execute the full workflow of [write-unit-tests](../write-unit-tests/SKILL.md) on the already-selected scope (skipping redundant diff selection, `TESTS.md` prompting, and initial app build):

- map logic branches into `[OK]` / `[GAP]` / `[BLOCKED]`,
- apply the unified Seam Policy (ask once before introducing any minimal backward-compatible test seam unless `TESTS.md` already allows it),
- add or update non-tautological unit tests, register new files in the project, remove empty `TestExample` placeholders once real tests run, and run the affected unit tests and suite.

Skip this phase only if the diff has no logic changes.

## Step 5: UI-test phase (conditional gate)

Evaluate user-visible changes only after Step 4 completes:

- **No user-visible UI changes in the diff:** skip this phase silently and record `UI-тесты: не требуются (нет UI-изменений)` in the final PR summary.
- **UI changed and a Pixso link (or local design spec) is already available** in the request or task context: execute [write-ui-tests](../write-ui-tests/SKILL.md) on the already-selected UI scope (reusing the existing build and applying the unified Seam Policy). If the diff changes colors, themes, or visual styling not covered by snapshot tests, optionally run [design-review](../design-review/SKILL.md) on the changed screen states when requested.
- **UI changed, but no Pixso link was provided:** ask **once** in the user's language (Russian: “В ветке есть изменения UI. Как поступить с UI-тестами?”) following **Interaction & code-proposal format** above, and pause for the answer:
  1. **Указать ссылку на Pixso и написать UI-тесты (Рекомендуется)** — wait for the link, then execute [write-ui-tests](../write-ui-tests/SKILL.md);
  2. **Пропустить UI-тесты для этого PR** — continue directly to Step 6 and note that UI tests were skipped by choice.

## Step 6: Build diagnostics phase (optional)

Execute [check-build-diagnostics](../check-build-diagnostics/SKILL.md) against the same baseline **only** when the developer explicitly requested a baseline warning/diagnostic comparison (`--check-diagnostics` or asking for new warnings vs. base).

## Step 7: Unified final report

Present one consolidated report in the user's language (Russian by default):

1. **Unified ASCII branch tree** combining Logic (Unit) and User-visible (UI) outcomes (`[OK]` / `[GAP→OK]` / `[BLOCKED]`).
2. **Summary of changes:** created/updated test files, approved test seams (if any), build diagnostics findings (if requested), commands, and results. For every failing test, explicitly separate **`[APP BUG]`** (code contradicts Pixso/requirements, citing expected vs. actual and exact app `file:line`) from **`[TEST ISSUE]`** (test/fixture/runner blocker).
3. **Copy-pasteable PR summary block** at the very end of the response:

```markdown
### Проверки для PR
- **Скоуп:** `<base>...HEAD` (`<модуль>`)
- **Юнит-тесты:** `<было> → <стало> (+<N> новых, <M> обновлено) — PASSED | FAILED | не требуются`
- **UI-тесты:** `<было> → <стало> (+<N> новых, <M> обновлено) — PASSED | N расхождений с макетом Pixso | не требуются | пропущены>`
- **Диагностика сборки:** `<0 новых предупреждений | список блокеров | не запрашивалась>`
```
