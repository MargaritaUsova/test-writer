---
name: write-tests
description: Adds missing unit tests for Git changes and offers Pixo-based UI tests for changed user-visible behavior. Uses the latest commit when the working tree is clean.
---

# Write tests for local changes

## Optional input

The request can name a module or scenario to focus on. For example:

- “Use write-tests to cover my changes.”
- “Use write-tests for the checkout module only. Focus on the free delivery threshold after discounts.”

## Select the changes

Before creating files, run `git status --short --untracked-files=all`.

- If the developer supplies a PR base, compare the merge base of that ref and HEAD with the working tree, including relevant untracked files.
- Otherwise, with local changes, read the staged and unstaged diffs and inspect relevant untracked files.
- Otherwise, with a clean working tree, inspect the latest commit with `git show HEAD`.

Limit the review to the module or scenario the user requested, if any.

Keep the selected paths, hunks and outcomes as the scope for both kinds of tests, even after generating files.

## Build the application and compare diagnostics

Before generating tests, build the affected application and compare its diagnostics using [the build comparison procedure](build-diagnostics.md). Do this independently of UI test consent and of whether a test target exists. Include the build status and newly introduced diagnostics in a separate section of the final report.

## Decide whether to include UI tests

Identify user-visible changes, including changes driven by logic outside view files. If there are none, or the developer asked for unit tests only, proceed with unit tests. If the developer explicitly requested UI tests, use that as confirmation. Otherwise name the changed interaction or state and ask once, for example “Добавить UI-тест на новый результат оформления заказа? Если да, пришли ссылку на соответствующий макет Pixo.” A design link alone does not confirm UI testing.

Continue the unit workflow independently unless the developer requested UI tests only. Read [UI test instructions](ui-tests.md) and start UI work only after confirmation. A refusal or an unanswered prompt leaves UI tests skipped. Apply the remaining sections to unit tests and include both workflows' results in the final report.

## Check how the module runs tests

Read the module's test configuration, nearby tests, and documented test command. Run the existing suite if available. Record any failures before adding tests.

Try the command on one known passing test file or case. Confirm that the runner selected it and that it passed. Use the same command pattern for new tests. If the runner only supports suites, choose the smallest applicable suite.

## Add missing cases

1. List the observable outcomes affected by the change, following the behavior across files if needed. Include boundaries and error paths that affect the result.
2. Match each outcome to an existing assertion. Prioritize gaps by their impact on the user, such as charging for a failed payment. Record unclear expectations and continue with the known cases.
3. Add missing cases in priority order, using new test files. Follow the module's framework, naming conventions, and dependency setup. Preserve existing tests and user edits.

## Verify the result

Run the new tests. Go back to the original diff and identify the assertion that checks each changed outcome. Use the project's coverage report, if available, to find branches worth inspecting.

If a known outcome still lacks a check, add it, rerun the affected tests, and repeat the review. Record any case you cannot exercise and why.

Run the project suite if available and compare failures with the initial run. Report new test files, outcomes covered or skipped, commands, and results. If you could not run the tests, explain why.
