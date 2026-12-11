# Write UI tests for the confirmed changes

Use the original diff and the developer’s confirmed scope. If it contains no changed user-visible outcome, report that and stop.

## Match the change to Pixo

Use the developer's Pixo link. If it is missing, ask for the relevant frame or prototype link. Open it with an available design viewer or browser and inspect the relevant screen and state. If access fails, ask for an accessible link or an export of those frames. Proceed when the design is readable.

For each candidate, identify the changed code, the corresponding frame or prototype state, the user action (or initial condition), and the expected visible result. A static frame can establish fixed UI copy, such as a field label. Confirm transitions using the prototype or task requirements. If the intended result is ambiguous or conflicts with the diff, describe the discrepancy and ask about that case. Continue with the cases whose expectations are clear.

Trace displayed values to their source in the changed flow. When the change concerns data from a profile, location, API or other runtime input, supply a known input through a fixture and assert the corresponding visible value. Prefer an input different from the design sample so the test catches hardcoded sample text. For a city field showing «Москва» in Pixo, seed a profile with «Казань» and assert that the city field displays «Казань». If the diff only changes a nearby button, leave the city value out of the assertions.

For example, if the diff adds a payment-declined message and Pixo shows a whole checkout screen, exercise a declined payment and assert the designed message. The cart and address form may be setup steps. Their behavior needs its own assertion only if it also changed.

## Implement and verify

Inspect the module's `TESTS.md` (if present), UI test target, nearby UI tests, fixtures, and documented runner. Check existing assertions before adding or updating coverage. Use the project's UI framework and stable selectors to exercise the screen as a user would. Reuse deterministic data or network fixtures and wait for observable UI states. If the project has no UI target, set up the smallest native or project-standard test target needed for the confirmed case. Ask if the project leaves a consequential framework choice open.

Run the smallest existing UI case as a baseline when available. Add missing cases or update existing UI assertions in the **existing UI test file** for that screen or flow when one exists; create a new file only for a new screen or flow without existing tests. Update obsolete UI tests when user-visible behavior intentionally changed to match the Pixo design, and preserve existing tests for unchanged behavior. Then run the new and updated cases by name or via the smallest selectable suite. Verify from the runner output that they were discovered and executed. If a design expectation fails, report expected and actual behavior. Preserve the expectation and the application code.

Report the changed behavior, design frame, test case, command and observed result. Distinguish passed, failed, already covered, skipped and unrun cases as applicable. Give the concrete blocker when design access, fixtures or the runner prevent verification.
