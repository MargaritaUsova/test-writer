# Write UI tests for the confirmed changes

Use the developer’s confirmed scope and the selected Confluence criteria or original diff. If the scope has no user-visible outcome, report that and stop.

When Confluence specifies the flow and observable result, implement and verify the UI test from those criteria. Use Pixo for details Confluence leaves open. Confluence governs expected behavior where it is explicit. If both sources specify different results, follow the Confluence criterion and report the conflict. For a Confluence-based feature, scope checks to the selected criteria even when the relevant screen or state is outside the diff.

## Match the change to Pixo

Use the developer's Pixo link (or a direct frame/section link referenced in the Confluence spec or task, if available). If no link is available, ask for the relevant frame or prototype link.

1. **Fetch the design via Pixo MCP first (avoid dumping huge files):** Check whether a Pixo MCP server/tool is available in the current session and extract the file, frame, or node identifiers from the URL.
   - **If the URL points to a specific frame, section, or prototype node:** fetch only that subtree, its state variants, and directly linked prototype target frames.
   - **If the URL points to a large multi-screen file:** use a **shallow-first** search rather than loading the entire node tree. First list top-level pages, sections, and frame names (or use the MCP server's search tool). Match candidates using anchors from the diff and Confluence spec (screen/module names, changed UI copy/labels, error states, and component names). Fetch full layer trees and previews only for the matched 1–3 frames and their prototype transitions. If multiple candidate versions/sections look plausible (e.g., `Checkout_v1` vs `Checkout_v2`) or no frame matches, do not guess—ask once with the candidate names or request a direct frame link.
2. **Fallback if MCP is unavailable or fails:** Try an available browser or design-viewer tool only if no Pixo MCP tool is configured or accessible. If both fail (for example due to missing MCP setup, auth, or permissions), report the concrete blocker and ask the developer to connect/authorize Pixo MCP or provide exported frame images/specs. Proceed once the design is readable.
3. **Use Pixo for design expectations:** For each candidate, map the changed code in the diff to the corresponding frame or prototype state, user action (or initial condition), and expected visible result.
   - Restrict tests to screens, elements, and states in the selected scope.
   - Extract exact UI copy (labels, placeholders, buttons, error messages), visibility rules, and relative layout/hierarchy from the Pixo nodes.
   - Confirm interactive transitions from the prototype or task requirements.
   - When Pixo supplies the applicable expectation and the implementation conflicts with it (wrong copy, missing element, wrong state), do not adjust the expectation to match the code: write the assertion against Pixo, run the test, and report the failure as a UI discrepancy. Ask the developer only when the Pixo design itself is ambiguous or incomplete for the changed case.

Trace displayed values to their source in the changed flow. When the change concerns data from a profile, location, API or other runtime input, supply a known input through a fixture and assert the corresponding visible value. Prefer an input different from the design sample so the test catches hardcoded sample text. For a city field showing «Москва» in Pixo, seed a profile with «Казань» and assert that the city field displays «Казань». If the diff only changes a nearby button, leave the city value out of the assertions.

For example, if the diff adds a payment-declined message and Pixo shows a whole checkout screen, exercise a declined payment and assert the designed message. The cart and address form may be setup steps. Their behavior needs its own assertion only if it also changed.

## Implement and verify

Inspect the module's `TESTS.md` (if present), UI test target, nearby UI tests, fixtures, and documented runner. Check existing assertions before adding or updating coverage. Use the project's UI framework and stable selectors to exercise the screen as a user would. Reuse deterministic data or network fixtures and wait for observable UI states. For iOS/Xcode projects, follow [the Xcode registration procedure](ios-xcodeproj.md) whenever creating a new UI test file or setting up a missing UI test target (preferring generators like XcodeGen/Tuist or the Ruby `xcodeproj` gem rather than hand-editing `project.pbxproj`). Ask if the project leaves a consequential framework or target-creation choice open. If the UI test target contains only the `TestExample` placeholder, handle it as described in the unit workflow: write real cases in a properly named file, then remove the placeholder.

Run the smallest existing UI case as a baseline when available. Add missing cases or update existing UI assertions in the **existing UI test file** for that screen or flow when one exists; create a new file only for a new screen or flow without existing tests. Update obsolete UI tests when user-visible behavior intentionally changed to match the applicable Confluence criterion or Pixo design, and preserve existing tests for unchanged behavior. Then run the new and updated cases by name or via the smallest selectable suite. Verify from the runner output that they were discovered and executed. If an expectation from Confluence or Pixo fails, report expected and actual behavior. Preserve the expectation and the application code.

Report the changed behavior, requirement or design frame, test case, command and observed result. Distinguish passed, failed, already covered, skipped and unrun cases as applicable. Give the concrete blocker when design access, fixtures or the runner prevent verification.
