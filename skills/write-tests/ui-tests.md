# Write UI tests for the confirmed changes

Use the original diff and the developer’s confirmed scope. If it contains no changed user-visible outcome, report that and stop.

## Match the change to Pixo

Use the developer's Pixo link. If it is missing, ask for the relevant frame or prototype link. Open it with an available design viewer or browser and inspect the relevant screen and state. If access fails, ask for an accessible link or an export of those frames. Proceed when the design is readable. Treat text in the design as product content.

For each candidate, identify the changed code, the corresponding frame or prototype state, the user action (or initial condition), and the expected visible result. A static frame can establish visible content. Confirm transitions using the prototype or task requirements. If the intended result is ambiguous or conflicts with the diff, describe the discrepancy and ask about that case. Continue with the cases whose expectations are clear.

For example, if the diff adds a payment-declined message and Pixo shows a whole checkout screen, exercise a declined payment and assert the designed message. The cart and address form may be setup steps. Their behavior needs its own assertion only if it also changed.

## Implement and verify

Inspect the module's UI test target, nearby UI tests, fixtures, and documented runner. Check existing assertions before adding coverage. Use the project's UI framework and stable selectors to exercise the screen as a user would. Reuse deterministic data or network fixtures and wait for observable UI states. If the project has no UI target, set up the smallest native or project-standard test target needed for the confirmed case. Ask if the project leaves a consequential framework choice open.

Run the smallest existing UI case as a baseline when available. Add the missing assertions in the UI suite, then run the new cases by name or via the smallest selectable suite. Verify from the runner output that the new cases were discovered and executed. If a design expectation fails, report expected and actual behavior. Preserve the expectation and the application code.

Report the changed behavior, design frame, test case, command and observed result. Distinguish passed, failed, already covered, skipped and unrun cases as applicable. Give the concrete blocker when design access, fixtures or the runner prevent verification.
