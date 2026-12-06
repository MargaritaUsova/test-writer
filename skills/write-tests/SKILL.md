---
name: write-tests
description: Adds missing unit tests for local Git changes. Uses the latest commit when the working tree is clean.
---

# Write tests for local changes

## Optional input

The request can name a module or scenario to focus on. For example:

- “Use write-tests to cover my changes.”
- “Use write-tests for the checkout module only. Focus on the free delivery threshold after discounts.”

## Select the changes

Before creating files, run `git status --short --untracked-files=all`.

- With local changes, read the staged and unstaged diffs and inspect relevant untracked files.
- With a clean working tree, inspect the latest commit with `git show HEAD`.

Limit the review to the module or scenario the user requested, if any.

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
