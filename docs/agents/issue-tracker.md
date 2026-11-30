# Local Markdown issue tracker

Keep each feature in `.scratch/<feature-slug>/`. To publish a spec or ticket, create its directory as needed.

- Write the spec in `spec.md`.
- Write each implementation ticket in `issues/<NN>-<slug>.md`, numbering from `01`.
- Record triage in a `Status:` line near the top of the ticket. Use the values in `triage-labels.md`.
- Append discussion under `## Comments` in chronological order.

To fetch a ticket, open its referenced path or look up its number in the feature’s `issues/` directory.

## Wayfinder

Keep the effort map in `.scratch/<effort>/map.md` with sections for Notes, Decisions-so-far, and Fog.

- Give each question its own numbered ticket under the effort’s `issues/` directory. Write the question in the body and set `Type:` to `research`, `prototype`, `grilling`, or `task`.
- List dependencies near the top as `Blocked by: NN, NN`. A ticket is unblocked when all its dependencies are resolved.
- Choose the lowest-numbered open, unblocked, unclaimed ticket. Save `Status: claimed` before starting work.
- To resolve the ticket, append the answer under `## Answer` and set `Status: resolved`. Add a one-line summary and a link to the ticket under Decisions-so-far in the map.
