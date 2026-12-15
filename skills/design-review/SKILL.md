---
name: design-review
description: Token-efficient visual review of changed screens by comparing simulator/emulator screenshots against Pixso designs without flagging dynamic runtime data or OS chrome differences.
---

# Visual design review against Pixso (read-only)

Compare rendered screenshots of changed screens or states on an iOS simulator or Android emulator against Pixso designs to catch color, styling, contrast, truncation, overlap, and layout bugs that `XCUITest` or Espresso cannot assert. Leave application code and test files untouched.

## Optional input

The request can supply a Pixso link, a PR base branch, a specific screen/state, or a target simulator/emulator. For example:

- “Use design-review against origin/main with `<Pixso link>`.”
- “Use design-review for CheckoutView across dark mode and AccessibilityL.”

## 1. Scope strictly to the diff (token-saving first step)

Never screenshot or inspect the entire app on a large repository:

1. Run `git status --short --untracked-files=all` and inspect only the selected diff (`merge-base` vs. working tree, local edits, or `HEAD`).
2. Identify the **1–3 changed screens or visual states** affected by the diff (views, themes, colors, spacing, typography, icons, or visibility conditions). If the diff has no user-visible visual changes, report that and stop.
3. Read `TESTS.md` (if present) or existing UI tests only for the target's launch command, auth-bypass `launchArguments` / deep link, and locale setup—do not scan unrelated modules.

## 2. Classify static design vs. dynamic runtime data

Before comparing images, read the changed view/model code so you know what is fixed vs. dynamic:

- **Static design (compare strictly against Pixso):** background/surface/accent colors, gradients, corner radii, borders, button/header copy, icons, spacing, alignment, element visibility, and text truncation or overlap.
- **Dynamic / runtime values (do NOT flag sample-value differences):** profile or location strings (for example, Pixso shows «Питер» while the app/fixture displays «Москва»), user names, dates, live weather, or calculated prices/counts driven by seeded test data. For dynamic fields, check only formatting, alignment, and absence of clipping/overflow.
- **OS & device chrome (ignore):** status bar time (`9:41` vs. simulator clock), battery/signal icons, Dynamic Island / notch / navigation bar geometry, and minor native system control rendering differences across iOS versions (`16`–`27+`) or Android API levels.

## 3. Fetch Pixso design minimally

Use the supplied Pixso link (or direct frame link from a Confluence spec):

1. **Metadata first via Pixso MCP (local or remote):** use `shallow-first` lookup (page/section/frame names or node search) to locate only the 1–3 matching frames. Read color tokens, text nodes, and layout styles from MCP first; request frame preview images **only** for those matched frames.
2. **Fallback:** if Pixso MCP is unavailable or fails (for example `401`/`403` on remote MCP), use an available browser/viewer tool or ask once for exported frame PNGs.

## 4. Capture minimal screenshots (one per changed state)

Reuse an already-booted simulator/emulator and an existing build when available (`xcodebuild test-without-building` / `xcrun simctl` / `adb`) to avoid full rebuilds and redundant runs:

- **iOS simulator:** navigate to the target screen (via `launchArguments` / deep link or a single focused UI test) and capture one PNG per changed state:
  ```sh
  xcrun simctl io booted screenshot /tmp/design-review-<state>.png
  ```
  *(Or attach one `XCUIScreenshot` inside a focused test run.)* Works across iOS versions without per-OS branching. Check multiple device sizes or Dynamic Type only when the diff changes responsive layout or the user asks—cap at 2 sizes (e.g., standard + compact or `AccessibilityL`), never loop over all simulators.
- **Android emulator:**
  ```sh
  adb exec-out screencap -p > /tmp/design-review-<state>.png
  ```
- **Token discipline:** capture at most 1 screenshot per changed state (max ~3 screenshots per run) and inspect each `(screenshot, Pixso frame)` pair once. Do not dump full `xcresult` logs or unrequested screens into context. Clean up `/tmp/design-review-*.png` when done.

## 5. Report visual findings

Compare each captured screenshot against its matched Pixso frame using the static-vs-dynamic rules from Step 2:

- **`[VISUAL BUG]`** — mismatch in static UI, colors, gradients, contrast, spacing, alignment, clipping/truncation, or missing/extra elements. State the Pixso expectation, what the screenshot shows, and the exact app `file:line` (for example, `CheckoutView.swift:56` uses a lavender-pink gradient where Pixso specifies solid pastel pink).
- **`[RUNTIME DATA OK]`** — dynamic values differ from Pixso sample text (e.g., «Москва» vs. «Питер») and render cleanly without clipping.
- **`[UNVERIFIED]`** — any state blocked by missing auth-bypass, missing simulator/emulator, or inaccessible Pixso frame.

Keep application and test code completely untouched.
