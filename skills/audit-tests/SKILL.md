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

Run `git status --short --untracked-files=all` and check the scope size with `git diff --stat` before reading full patches:

- If the developer supplies a PR base, compare the merge base of that ref and `HEAD` with the working tree, including relevant untracked files.
- Otherwise, with local changes, inspect staged and unstaged diffs alongside relevant untracked files.
- Otherwise, with a clean working tree, inspect the latest commit with `git show HEAD --stat` and `git show HEAD`.

Limit the audit to the module, screen, or scenario the user requested, if any.

Exclude non-behavioral noise from branch mapping — generated files (`*.generated.*`, `*.pb.swift`, protobuf/OpenAPI output), lockfiles, snapshots, binary assets, auto-generated `project.pbxproj` / build-metadata churn, and pure formatting or import-order edits — and summarize them in one line as skipped noise.

## Inspect project test context

Keep repository reads targeted so the audit stays fast and within context limits on large multi-module repositories:

1. Locate `TESTS.md` by walking upward from each affected file to its module root, then checking the repository root. Note if no test guide exists or if `TESTS.md` appears out of sync with existing targets.
2. Locate covering unit and UI tests **targetedly** using paths from `TESTS.md`, sibling test directories, or targeted filename/symbol searches (`git grep` scoped to test directories). Avoid scanning the entire repository or reading huge generated project files (such as multi-megabyte `project.pbxproj`).
3. Classify changed outcomes into:
   - **Unit-testable logic** (calculations, state transitions, validation, error handling, persistence, networking), and
   - **User-visible UI behavior** (copy, visibility, states, navigation, layout, interactive controls).
4. If the diff changes a public or shared contract in a core/shared module, flag downstream blast-radius risk for dependent modules without reading the entire monorepo.

## Build the coverage audit tree

- **Small and medium diffs (up to ~15 behavioral files):** map every changed function, model, service, and screen into a concise ASCII branch tree covering happy paths, boundaries (`<` vs `<=`, empty inputs), and error paths.
- **Large diffs (many files or multiple modules):** group findings **by module**, build full ASCII branch trees for high- and medium-impact logic and UI changes, and collapse mechanical or low-risk edits (renames, trivial wiring, boilerplate) into a one-line summary per module.

Tag each branch:

- `[OK]` — already verified by an existing test (name the test and file);
- `[GAP]` — missing or outdated test coverage (describe the concrete scenario to add or update);
- `[BLOCKED]` — blocked by a hardcoded dependency or missing testability seam (for example, direct `Date()`, `UserDefaults.standard`, private inline services, missing `accessibilityIdentifier`, or missing auth-bypass `launchArguments`).

Prioritize `[GAP]` items by user impact (such as billing errors, data loss, crashes, or broken primary flows). Flag any existing test that appears tautological (for example, echoing production formulas or asserting mock return values without exercising the changed code) or outdated against the new behavior.

## Report

Present the audit in the user's language (Russian by default), keeping the repository strictly unmodified:

1. **Scope and guide status:** selected diff range, affected modules, skipped noise files (if any), cross-module API risks (if any), and whether `TESTS.md` / test targets are configured.
2. **ASCII branch tree:** `[OK]` / `[GAP]` / `[BLOCKED]` tree for logic and UI changes (grouped by module on large diffs, with mechanical edits summarized).
3. **Prioritized gaps & seam risks:** top missing scenarios ordered by user impact, plus any hardcoded dependencies that would need a minimal test seam. Whenever illustrating a proposed code change (such as a minimal seam), visually separate it from prose using a callout header with the file path and a fenced `diff` block:
   > 🔧 **Предлагаемое изменение в коде:** `path/to/File.swift`
   ```diff
   - init() {
   + init(defaults: UserDefaults = .standard) {
   ```
4. **Recommended next steps:** state which skills to run next based on findings — for example [init-test-guide](../init-test-guide/SKILL.md) (if targets or `TESTS.md` are missing), [write-unit-tests](../write-unit-tests/SKILL.md) (for logic gaps), [write-ui-tests](../write-ui-tests/SKILL.md) (for user-visible UI gaps with a Pixso link), or [prepare-pr-tests](../prepare-pr-tests/SKILL.md) (for the full sequential pre-PR run). When asking the user to pick a next step or choose a module to drill into on a large PR, use the client's native multiple-choice / button tool when available (recommended option first with `(Рекомендуется)`), or fall back to numbered questions with a recommended answer:
   ```markdown
   ❓ **Q1 — <Заголовок>:** <вопрос и пронумерованные варианты>

   ➡️ **Рекомендуемый ответ:** <вариант и краткое «почему»>
   ```
