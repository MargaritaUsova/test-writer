---
name: write-tests
description: Adds and updates unit tests for Git changes and offers Pixo-based UI tests for changed user-visible behavior. Uses the latest commit when the working tree is clean.
---

# Write tests for local changes

## Optional input

The request can name a module or scenario to focus on, or ask to run an optional baseline diagnostics comparison (`--check-diagnostics` / `check-build-diagnostics`). For example:

- “Use write-tests to cover my changes.”
- “Use write-tests for the checkout module only. Focus on the free delivery threshold after discounts.”
- “Use write-tests with check-build-diagnostics against origin/main.”

## Select the changes

Before creating files, run `git status --short --untracked-files=all`.

- If the developer supplies a PR base, compare the merge base of that ref and HEAD with the working tree, including relevant untracked files.
- Otherwise, with local changes, read the staged and unstaged diffs and inspect relevant untracked files.
- Otherwise, with a clean working tree, inspect the latest commit with `git show HEAD`.

Limit the review to the module or scenario the user requested, if any.

Keep the selected paths, hunks and outcomes as the scope for both kinds of tests, even after generating files.

## Choose how to proceed without a test guide

For each affected module, look for a non-blank `TESTS.md` in the module root, then in the repository root. If either applies, use it and continue. A component without tests can still have an applicable guide.

If neither location provides rules, ask once for the affected modules: “Для этих изменений нет правил в TESTS.md. Как написать тесты?” Use the client's native multiple-choice tool when available; otherwise offer the same numbered choices in chat. Present only this question, then pause the workflow until the user actually chooses. If the tool returns while the answer is pending, yield to the user. An unanswered, preselected, or dismissed prompt leaves the workflow paused. Do not start another skill, run the build, or ask about frameworks or UI tests while waiting.

1. **Сначала создать TESTS.md** — run [init-test-guide](../init-test-guide/SKILL.md) for the affected modules, let it finish, including any necessary framework choice, then read the resulting guide and resume this workflow for the originally selected changes.
2. **Сразу написать тесты** — continue directly using the project's build configuration and nearby tests. Skip guide creation.

## Build the current application

Before generating tests, run the project's normal incremental build on the affected application or module in the current working copy (independently of UI test consent and of whether a test target exists). This catches missing imports, unresolved symbols, and compilation errors immediately without rebuilding a baseline checkout.

Include the build status and any compile errors or blocking diagnostics in a separate section of the final report. If the current build fails, report the failure; continue independent test generation only where compilation allows, or stop if the failure blocks test execution.

Do not run a full isolated baseline build by default. Run [check-build-diagnostics](../check-build-diagnostics/SKILL.md) only if the developer explicitly asks for baseline warning/diagnostic comparison (for example `--check-diagnostics` or requesting new warnings vs. base). If the current build fails and it is unclear whether the error was introduced by the diff or already existed on the baseline, note that `check-build-diagnostics` can verify the baseline.

## Decide whether to include UI tests

Identify user-visible changes, including changes driven by logic outside view files. If there are none, or the developer asked for unit tests only, proceed with unit tests. If the developer explicitly requested UI tests, use that as confirmation. Otherwise name the changed interaction or state and ask once, for example “Добавить UI-тест на новый результат оформления заказа? Если да, пришли ссылку на соответствующий макет Pixo.” A design link alone does not confirm UI testing.

Continue the unit workflow independently unless the developer requested UI tests only. Read [UI test instructions](ui-tests.md) and start UI work only after confirmation. A refusal or an unanswered prompt leaves UI tests skipped. Apply the remaining sections to unit tests and include both workflows' results in the final report.

## Check how the module runs tests

When a guide is available, use it as the primary guide for test location, target or suite, framework, naming conventions, dependency injection / test doubles, asynchronous waiting, and the documented test command.

Read the module's test configuration and inspect nearby tests (or the component's existing test file) as needed to confirm concrete patterns and locate where new or updated assertions belong. If `TESTS.md` conflicts with the actual configuration or existing tests (for example, after a framework or target change), follow the actual configuration and tests, note the mismatch in the final report, and recommend refreshing `TESTS.md` with [init-test-guide](../init-test-guide/SKILL.md) and choosing **Update**.

Run the existing suite if available. Record any failures before adding or updating tests.

If a known passing test exists, try the command on that file or case. Confirm that the runner selected it and that it passed. Use the same command pattern for new and updated tests. If the runner only supports suites, choose the smallest applicable suite.

## Add and update test cases

1. List the observable outcomes affected by the change, following the behavior across files if needed. Include boundaries and error paths that affect the result.
2. Match each outcome to existing tests and assertions. Prioritize gaps by their impact on the user, such as charging for a failed payment.
   - If the diff changes existing logic and an existing test asserts the old behavior, update that existing test (or remove obsolete assertions) to match the new behavior when the intended behavior is clear from the diff, requirements, or design. Only skip and flag the conflict if the change looks like an accidental regression or the expected behavior is genuinely ambiguous.
   - Preserve existing tests for unchanged behavior and respect the developer's uncommitted edits.
3. Add missing cases in priority order into the **existing test file** for the affected component or feature. Create a new test file only when no test file exists for that component/feature yet (or when `TESTS.md` / the existing suite requires separate files). Follow the conventions documented in `TESTS.md` (when accurate) and the module's framework, naming conventions, and dependency setup. For iOS/Xcode projects, whenever you create a new `.swift` test file (or need a missing test target), follow [the Xcode registration procedure](ios-xcodeproj.md) so the file is compiled into the target before running tests.
4. Treat `TestExample.swift` / `TestExample.m` in a test target as the placeholder created by `init-test-guide`. Never add tests to it; put the first real tests in a properly named file for the component. After that file compiles and its tests run, delete the placeholder and unregister it ([removal procedure](ios-xcodeproj.md#5-removing-the-testexample-placeholder)). Keep it if the developer has added any test cases or other code to it, and mention that in the report.

## Verify the result

Run the new tests. Go back to the original diff and identify the assertion that checks each changed outcome. Use the project's coverage report, if available, to find branches worth inspecting.

If a known outcome still lacks a check, add it, rerun the affected tests, and repeat the review. Record any case you cannot exercise and why.

Run the project suite if available and compare failures with the initial run. Report created and updated test files, updated or removed assertions, outcomes covered or skipped, commands, and results. If you could not run the tests, explain why.
