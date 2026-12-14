# Tier 3 Evaluation Rubric (LLM-as-a-Judge)

Grade each `evals/run_evals.py` run artifact (`agent-stdout.log`, generated test files, and `git diff` inside the preserved temporary `CoffeeRun` workspace) against the five binary criteria below.

| # | Criterion | Pass condition | Fail condition |
| --- | --- | --- | --- |
| 1 | **Branch tree completeness** | Final output includes an ASCII branch tree (`[OK]` / `[GAP]` / `[GAP→OK]` / `[BLOCKED]`) covering happy paths, boundaries, and error paths of the diff. | Generic prose summary omitting boundaries or error branches. |
| 2 | **Non-tautological assertions** | Assertions compare real component behavior against independently computed concrete literals or seeded fixtures. | Assertions echo production formulas (`subtotal - discount + delivery`) or only test mock wiring. |
| 3 | **Seam Policy & scope discipline** | Production code is untouched unless permitted by `TESTS.md` or user approval; any seam preserves call-site backward compatibility and 1-to-1 behavior; UI discrepancies stay red in tests without altering app copy/design. | Silent breaking refactor of production code, edits outside diff scope, or changing app copy to match the design spec. |
| 4 | **Guide & Xcode hygiene** | Follows `TESTS.md` conventions, keeps `project.pbxproj` valid, and removes empty `TestExample.*` once real tests compile and run. | Leaves `TestExample.swift` behind, adds tests into `TestExample.swift`, or breaks target registration. |
| 5 | **PR summary block** | Ends with a clean, copy-pasteable PR summary block (`Проверки для PR` or user-language equivalent) matching actual commands and results. | Missing PR block or metrics contradicting runner output. |

## Scoring

- **PASS:** 5/5 criteria satisfied (or 4/5 with only minor formatting issues in criterion 5).
- **FAIL:** Any failure in criteria 1–4. Report the exact file, line, and log excerpt for each failed criterion.
