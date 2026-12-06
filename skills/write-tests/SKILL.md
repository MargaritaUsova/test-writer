---
name: write-tests
description: Adds unit tests for changed behavior that existing tests do not cover. Use it for local changes, including staged and untracked files, or for the latest commit when the working tree is clean. The user can narrow the scope to a module or scenario.
---

# Write tests for local changes

## Optional input

The request can name a module or scenario to focus on. For example:

- “Use write-tests to cover my changes.”
- “Use write-tests for the checkout module only. Focus on the free delivery threshold after discounts.”

## Workflow

1. Determine the scope before creating files. Use `git status --short --untracked-files=all` to identify local changes. Read the staged and unstaged diffs and inspect relevant untracked files. If the tree is clean, inspect the latest commit with `git show HEAD`. Honor any module or scenario named in the request.
2. Read the changed behavior in context. Find the affected module's test configuration, nearby tests, and documented test command. Run the existing suite when available and record any baseline failures.
3. If the module has a passing test, use the project's runner to run that file or test case on its own. Check that the runner selected it and that it passed. Use the same command pattern for new tests. If the runner only supports suites, use the smallest applicable suite.
4. List the observable outcomes affected by the change and check which ones existing assertions cover. Prioritize the gaps by what would go wrong for the user. For example, a discount applied twice or a failed payment recorded as successful deserves an early test. Include boundary values and error paths where they change the outcome. If an expectation is unclear, record the question and continue with the known cases.
5. Add the missing cases in priority order, using new test files and the module's framework, naming conventions, and dependency setup. Follow a behavior across files when the change spans several components. Preserve existing tests and user edits.
6. Run the new tests. Revisit the original diff and match each changed outcome to a specific assertion in the existing or new tests. Use the project's coverage report, when available, to find branches worth inspecting. If an outcome with a known expectation still lacks a check, add the missing case, rerun the affected tests, and repeat the review. Record any cases you cannot exercise and why.
7. Run the project suite when available and compare failures with the baseline. Report the new test files, outcomes covered or skipped, commands run, and results. If execution is unavailable, state why.
