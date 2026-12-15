---
name: write-ui-tests
description: Add and update Pixso-based UI tests for user-visible changes in Git (PR branch, local edits, or HEAD commit).
---

# Write UI tests for local changes

## Optional input

The request can supply a Pixso design or prototype link, name a PR base, focus on a specific module, screen, or scenario, or ask to run an optional baseline diagnostics comparison (`--check-diagnostics` / `check-build-diagnostics`). For example:

- “Use write-ui-tests with `<Pixso link>` to cover my changes.”
- “Use write-ui-tests for the checkout screen against origin/main using `<Pixso link>`.”
- “Use write-ui-tests with check-build-diagnostics against origin/main.”

## Select the changes

Before creating files, run `git status --short --untracked-files=all`.

- If the developer supplies a PR base, compare the merge base of that ref and `HEAD` with the working tree, including relevant untracked files.
- Otherwise, with local changes, inspect staged and unstaged diffs alongside relevant untracked files.
- Otherwise, with a clean working tree, inspect the latest commit with `git show HEAD`.

Limit the review to the module, screen, or scenario the user requested, if any.

Identify user-visible changes, including changes driven by logic outside view files. If the selected diff contains no changed user-visible outcome, report that and stop.

Keep the selected paths, hunks, and user-visible outcomes as the scope until verification is complete.

## Interaction & code-proposal format

- **User prompts:** whenever asking the user to choose or approve (missing `TESTS.md`, candidate Pixso frames, test seams, or target/framework setup), use the client's native multiple-choice / button tool when available, placing the recommended option first with `(Рекомендуется)` (or `(Recommended)`). If no interactive choice tool is available, number each question and include a recommended answer so replying with a number or «да» accepts it:
  ```markdown
  ❓ **Q1 — <Заголовок>:** <вопрос и пронумерованные варианты>

  ➡️ **Рекомендуемый ответ:** <вариант и краткое «почему»>
  ```
  Pause and wait for an explicit selection before proceeding.
- **Proposed code changes:** whenever proposing edits to application code (such as `accessibilityIdentifier`, `testTag`, or `launchArguments` hooks), visually separate each change from prose using a callout header with the file path and a fenced `diff` block (`-` / `+` lines):
  > 🔧 **Предлагаемое изменение в коде:** `path/to/View.swift`
  ```diff
    Button("Оплатить") { ... }
  +   .accessibilityIdentifier("checkout.payButton")
  ```

## Choose how to proceed without a test guide

For each affected module, look for a non-blank `TESTS.md` in the module root, then in the repository root. If either applies, use it and continue. A screen or component without tests can still have an applicable guide.

If neither location provides rules, ask once for the affected modules following **Interaction & code-proposal format** above: “Для этих изменений нет правил в TESTS.md. Как написать UI-тесты?” Present only this question, then pause the workflow until the user selects an option. If the tool returns while the answer is pending, yield to the user. Leave the workflow paused until an explicit choice arrives; wait before starting another skill, running the build, or asking about frameworks or Pixso links.

1. **Сначала создать TESTS.md (Рекомендуется)** — run [init-test-guide](../init-test-guide/SKILL.md) for the affected modules and explicitly request setting up a UI test target as well, let it finish (including any framework choice), then read the resulting guide and resume this workflow for the originally selected changes.
2. **Сразу написать UI-тесты** — continue directly using the project's build configuration and nearby UI tests. Skip guide creation.

## Build the current application

Before generating tests, run the project's normal incremental build on the affected application or module in the current working copy (independently of whether a test target exists). This catches missing imports, unresolved symbols, and compilation errors immediately without rebuilding a baseline checkout.

Include the build status and any compile errors or blocking diagnostics in a separate section of the final report. If the current build fails, report the failure; continue independent test generation only where compilation allows, or stop if the failure blocks test execution.

Run [check-build-diagnostics](../check-build-diagnostics/SKILL.md) only when the developer explicitly requests a baseline warning/diagnostic comparison (for example `--check-diagnostics` or requesting new warnings vs. base). If the current build fails and it is unclear whether the diff introduced the error, note that `check-build-diagnostics` can verify the baseline.

## Match the change to Pixso

Use the developer's Pixso link (or a direct frame/section link referenced in the Confluence spec or task, if available). If no link is available, ask for the relevant frame or prototype link.

1. **Fetch the design via Pixso MCP first (keep payload small):** Check whether a local or remote Pixso MCP server/tool is available in the current session and extract the file, frame, or node identifiers from the URL.
   - **If the URL points to a specific frame, section, or prototype node:** fetch only that subtree, its state variants, and directly linked prototype target frames.
   - **If the URL points to a large multi-screen file:** use a **shallow-first** search rather than loading the entire node tree (especially important for remote MCP servers with network/response-size limits). First list top-level pages, sections, and frame names (or use the MCP server's search tool). Match candidates using anchors from the diff and Confluence spec (screen/module names, changed UI copy/labels, error states, and component names). Fetch full layer trees and previews only for the matched 1–3 frames and their prototype transitions. If multiple candidate versions/sections look plausible (e.g., `Checkout_v1` vs `Checkout_v2`) or no frame matches, ask once with the candidate names or request a direct frame link rather than guessing.
2. **Fallback if MCP is unavailable or fails:** Try an available browser or design-viewer tool only if no Pixso MCP tool is configured or accessible, or if a remote Pixso MCP call fails (for example `401`/`403`, expired OAuth token, timeout, or missing file permissions). If both fail, report the exact blocker (distinguishing unconfigured MCP vs. expired remote MCP auth/permissions) and ask the developer to reconnect/authorize Pixso MCP or provide exported frame images/specs. Proceed once the design is readable.
3. **Treat Pixso as the source of truth:** For each candidate, map the changed code in the diff to the corresponding frame or prototype state, user action (or initial condition), and expected visible result.
   - Restrict test scope to screens, elements, and states affected by the diff, leaving unrelated screens in the design file untouched.
   - Extract exact UI copy (labels, placeholders, buttons, error messages), visibility rules, and relative layout/hierarchy from the Pixso nodes.
   - Confirm interactive transitions from the prototype or task requirements.
   - Know framework limits: standard UI tests (`XCUITest`, Jetpack Compose UI Test, Espresso) verify copy, element presence, hierarchy, states, and bounds—**not** colors, gradients, fonts, or pixel styling. If the diff or Pixso change involves colors/styling, use snapshot tests (`swift-snapshot-testing`, Paparazzi, Roborazzi) if the project already has a snapshot suite; otherwise note visual/color differences as unverified by UI automation (and mention that [design-review](../design-review/SKILL.md) can check simulator/emulator screenshots against Pixso).
   - If the diff conflicts with the Pixso design (wrong copy, missing element, wrong state), keep the assertion aligned with Pixso, run the test, and report the failure as a UI discrepancy. Ask the developer only when the Pixso design itself is ambiguous or incomplete for the changed case.

Trace displayed values to their source in the changed flow. When the change concerns data from a profile, location, API, or other runtime input, supply a known input through a fixture and assert the corresponding visible value. Prefer an input different from the design sample so the test catches hardcoded sample text. For a city field showing «Москва» in Pixso, seed a profile with «Казань» and assert that the city field displays «Казань». If the diff only changes a nearby button, leave the city value out of the assertions.

For example, if the diff adds a payment-declined message and Pixso shows a whole checkout screen, exercise a declined payment and assert the designed message. The cart and address form may be setup steps; assert their behavior only when they also changed.

## Check how the module runs UI tests

Inspect the module's `TESTS.md` (if present), UI test target, nearby UI tests, fixtures, element selector conventions, and documented UI runner. If `TESTS.md` conflicts with the actual configuration or existing UI tests (for example, after a framework or target change, or after setting up a new UI test target), follow the actual configuration and tests, note the mismatch in the final report, and recommend refreshing `TESTS.md` with [init-test-guide](../init-test-guide/SKILL.md) and choosing **Update**.

Run the smallest existing UI test case as a baseline when available. Confirm that the runner discovered and executed it, and record any failures before adding or updating tests.

## Implement and verify

1. Map every changed screen, user-visible state, and interactive transition in the diff into a concise ASCII branch tree tagged with `[OK]` (already covered, name the test), `[GAP]` (uncovered), or `[BLOCKED]` (missing test seam, fixture, or design access).
2. **Seam policy (production code boundary):**
   - Follow any explicit seam rule recorded in `TESTS.md` without extra prompts.
   - By default (**ask before seam**), leave application code untouched and first use existing `accessibilityIdentifier` / `testTag` selectors, accessibility labels, localized copy, element hierarchy, and existing `launchArguments` / `launchEnvironment`, deep links, or mock-session helpers from `TESTS.md` or nearby UI tests.
   - If a significant UI branch from the diff is blocked by missing testability hooks (such as an unlabeled non-text control needing `accessibilityIdentifier` / `testTag`, or a gated screen needing a `launchArguments` fixture or auth-bypass hook), collect all such blockers, show each proposed hook visually using the `> 🔧 **Предлагаемое изменение в коде:**` callout + `diff` block from **Interaction & code-proposal format**, and ask the user **once** in their language using that prompt format:
     1. **Добавить минимальный тестовый шов (Рекомендуется)** — apply only the exact infrastructural diffs shown above;
     2. **Не менять код приложения** — leave those branches marked `[BLOCKED]` in the report.
   - Keep any approved seam strictly infrastructural (`accessibilityIdentifier` / `testTag`, `ProcessInfo.processInfo.arguments` / `environment` fixture hooks) with production behavior, copy, colors, layout, and screen states identical 1-to-1. Any mismatch between the app and Pixso stays untouched in app code and is reported as a failing UI discrepancy test.
3. Check existing UI assertions before adding or updating coverage:
   - **Handle composite rows & off-screen elements:**
     - On iOS/SwiftUI (`LabeledContent`, `Toggle`, grouped `HStack`s) where label and value merge into one accessibility node, match via `label CONTAINS` on `app.descendants(matching: .any)` when `staticTexts[...]` misses a visible value, and scroll (`app.swipeUp()`) before asserting elements below the fold.
     - On Android (Jetpack Compose / Espresso), pass `useUnmergedTree = true` (or use `testTag` / `onNodeWithText`) when parent semantics merge child text, and scroll off-screen nodes into view (`performScrollTo()` / `scrollTo()`) before asserting.
   - **Isolate test concerns:** Keep layout, scroll, toggle, and stepper tests independent of unrelated business numbers or prices (for example, check a stable label like `"Итого"` when testing pinned footer layout, or `"1 шт."` / `isEnabled` when testing quantity buttons, rather than hardcoding calculated totals). Keep exact Pixso copy/price assertions in dedicated design-match tests, and leave exhaustive input/edge-case permutations (such as whitespace/casing variations) to unit tests.
   - **Write device-resilient scroll/layout checks:** Use `swipeUp()` / `performScrollTo()` or standard scroll helpers rather than small fixed-pixel drags (such as `dy: -140`) that can bounce back or fail on larger screens, and account for screens where content fits without scrolling.
   - **Wait for state updates & manage focus/clean state:** Always use `waitForExistence(timeout:)` (iOS) or `waitUntil` / `IdlingResource` (Android) after taps, typing, animations, or timer/async updates instead of immediate existence checks. Dismiss the software keyboard (if opened) before tapping controls in the lower half of the screen, pin locale/language (`-AppleLanguages` / `-AppleLocale` on iOS, `Locale` / configuration in Android instrumentation) when asserting formatted numbers or localized Pixso copy, and reset any persisted state in setup so tests do not depend on execution order.
   - **Never invent launch arguments, extras, or `UserDefaults` overrides:** Only pass `launchArguments` / `launchEnvironment` (iOS) or `Intent` extras / `InstrumentationRegistry` arguments (Android) that are explicitly read by the app code (or documented in `TESTS.md` / nearby UI tests) with the exact value type the app expects (for example, command-line `UserDefaults` arguments pass strings/numbers/booleans, not `Date` objects).
   - **Write non-tautological assertions:** Assert concrete expected labels and states derived from Pixso or seeded fixtures rather than echoing production constants, and drive the real screen flow.
   - Reuse deterministic data or network fixtures and wait for observable UI states.
4. Add missing cases or update existing UI assertions in the **existing UI test file** for that screen or flow when one exists; create a new file only for a new screen or flow without existing tests (or when `TESTS.md` / the existing suite requires separate files).
   - Update obsolete UI tests when user-visible behavior intentionally changed to match the Pixso design, and preserve existing tests for unchanged behavior and the developer's uncommitted edits.
   - For iOS/Xcode projects, whenever you create a new UI test file or set up a missing UI test target, follow [the Xcode registration procedure](ios-xcodeproj.md) so the target and file are compiled before running tests. Ask if the project leaves a consequential framework or target-creation choice open.
5. Treat `TestExample.swift` / `TestExample.m` in a UI test target as the placeholder created by `init-test-guide`: leave it without tests and put the first real UI tests in a properly named file for the screen or flow. After that file compiles and its tests run, delete the placeholder and unregister it ([removal procedure](ios-xcodeproj.md#5-removing-the-testexample-placeholder)). Keep it if the developer has added any test cases or other code to it, and mention that in the report.
6. Run only the new and updated UI test cases (avoiding the full UI suite on large projects). Prefer a fast targeted run:
   - **iOS:** `xcodebuild build-for-testing` once followed by `xcodebuild test-without-building -only-testing:<UITarget>/<TestClass>` (or specific test methods).
   - **Android:** `./gradlew :<module>:connected<Variant>AndroidTest -Pandroid.testInstrumentationRunnerArguments.class=<Package.Class>` (requires a running emulator/device; use the module's JVM task instead if UI tests run via Robolectric).
   Verify from the runner output that they were discovered and executed.
   - If a design expectation fails (for example, the screen shows a blue button where Pixso specifies red), keep the UI test written against Pixso, leave the application code untouched, and report the expected vs. actual behavior as a UI discrepancy to the developer.

## Report

Present the report in the user's language (Russian by default), including:
- build status, changed user-visible behavior, and Pixso design frame,
- the final ASCII branch tree (`[OK]` / `[GAP→OK]` / `[BLOCKED]`),
- created and updated test files and cases, updated or removed assertions, approved seams (if any), commands, and observed results (distinguishing passed, failed, already covered, skipped, and unrun cases, plus any color or visual-styling changes from Pixso that UI automation cannot verify directly, and any concrete blockers),
- **explicit failure classification** for every failing test so the developer immediately sees whether to fix app code or the test:
  - **`[APP BUG]` (Расхождение кода с Pixso):** test matches Pixso, app differs — state Pixso expectation, actual app behavior, and the exact app `file:line` (for example, `CheckoutView.swift:196` uses `"Проверить погоду"`, while Pixso specifies `"Проверить"`).
  - **`[TEST ISSUE]` (Проблема в тесте / окружении):** selector, scroll, timing, or missing fixture/runner — fix test-side issues before finishing, or mark `[TEST ISSUE]` with the blocker if unresolvable.
- a copy-pasteable PR summary block at the end of the response:

```markdown
### Проверки для PR
- **Скоуп:** `<base>...HEAD` (`<модуль>`)
- **Юнит-тесты:** `не запускались`
- **UI-тесты:** `<было> → <стало> (+<N> новых, <M> обновлено)` — `<PASSED | N расхождений с макетом Pixso>`
- **Диагностика сборки:** `<0 новых предупреждений | список блокеров | не запрашивалась>`
```
