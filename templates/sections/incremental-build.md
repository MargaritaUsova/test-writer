## Build the current application

Before generating tests, run the project's normal incremental build on the affected application or module in the current working copy (independently of whether a test target exists). This catches missing imports, unresolved symbols, and compilation errors immediately without rebuilding a baseline checkout.

Include the build status and any compile errors or blocking diagnostics in a separate section of the final report. If the current build fails, report the failure; continue independent test generation only where compilation allows, or stop if the failure blocks test execution.

Run [check-build-diagnostics](../check-build-diagnostics/SKILL.md) only when the developer explicitly requests a baseline warning/diagnostic comparison (for example `--check-diagnostics` or requesting new warnings vs. base). If the current build fails and it is unclear whether the diff introduced the error, note that `check-build-diagnostics` can verify the baseline.
