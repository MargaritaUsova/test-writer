---
name: audit-tests
description: Audit test coverage gaps and testability blockers for Git changes without modifying any files (read-only).
---

# Audit test coverage for local changes (read-only)

Inspect the selected Git changes and existing tests to identify uncovered branches, missing UI checks, and testability blockers. Leave the working tree, project files, and test files completely untouched.

## Optional input

The request can name a PR base or focus on a specific module, screen, or scenario. For example:

- “Use audit-tests to inspect my changes.”
- “Use audit-tests against origin/main for the checkout module.”

## Select the changes

Run `git status --short --untracked-files=all`.

- If the developer supplies a PR base, compare the merge base of that ref and `HEAD` with the working tree, including relevant untracked files.
- Otherwise, with local changes, inspect staged and unstaged diffs alongside relevant untracked files.
- Otherwise, with a clean working tree, inspect the latest commit with `git show HEAD`.

Limit the audit to the module, screen, or scenario the user requested, if any.

## Inspect project test context

1. Check for `TESTS.md` in each affected module root and in the repository root. Note if no test guide exists or if `TESTS.md` appears out of sync with existing targets.
2. Locate the unit and UI test targets and existing test files covering the changed components or screens.
3. Classify changed outcomes into:
   - **Unit-testable logic** (calculations, state transitions, validation, error handling, persistence, networking), and
   - **User-visible UI behavior** (copy, visibility, states, navigation, layout, interactive controls).

## Build the coverage audit tree

Map every changed function, model, service, and screen in the diff into a concise ASCII branch tree covering happy paths, boundaries (`<` vs `<=`, empty inputs), and error paths. Tag each branch:

- `[OK]` — already verified by an existing test (name the test and file);
- `[GAP]` — missing or outdated test coverage (describe the concrete scenario to add or update);
- `[BLOCKED]` — blocked by a hardcoded dependency or missing testability seam (for example, direct `Date()`, `UserDefaults.standard`, private inline services, missing `accessibilityIdentifier`, or missing auth-bypass `launchArguments`).

Prioritize `[GAP]` items by user impact (such as billing errors, data loss, crashes, or broken primary flows). Flag any existing test that appears tautological (for example, echoing production formulas or asserting mock return values without exercising the changed code) or outdated against the new behavior.

## Report

Present the audit in the user's language (Russian by default), keeping the repository strictly unmodified:

1. **Scope and guide status:** selected diff range, affected modules, and whether `TESTS.md` / test targets are configured.
2. **ASCII branch tree:** complete `[OK]` / `[GAP]` / `[BLOCKED]` tree for logic and UI changes.
3. **Prioritized gaps & seam risks:** top missing scenarios ordered by user impact, plus any hardcoded dependencies that would need a minimal test seam.
4. **Recommended next commands:** state which skills to run next based on findings — for example [init-test-guide](../init-test-guide/SKILL.md) (if targets or `TESTS.md` are missing), [write-unit-tests](../write-unit-tests/SKILL.md) (for logic gaps), [write-ui-tests](../write-ui-tests/SKILL.md) (for user-visible UI gaps with a Pixso link), or [prepare-pr-tests](../prepare-pr-tests/SKILL.md) (for the full sequential pre-PR run).
