---
name: check-build-diagnostics
description: Compare compiler, lint, and static-analysis warnings and errors against the baseline revision.
---

# Compare build diagnostics against baseline

Use this skill when you want to verify whether local changes, a PR branch, or the latest commit introduced new compiler warnings, errors, or static-analysis findings compared to the baseline revision.

## Select the baseline and current state

1. Use the same baseline as the selected diff:
   - the merge base of the supplied PR base and `HEAD`,
   - `HEAD` when reviewing local staged/unstaged/untracked edits, or
   - `HEAD`'s first parent (`HEAD~1`) when reviewing the latest commit on a clean working tree.
2. Compare against the actual selected current state, including staged, unstaged, and relevant untracked inputs.
3. Build the baseline in an isolated temporary checkout (for example via `git worktree` under `/tmp`). Preserve the developer's checkout, index, and existing build products, and remove the temporary worktree and build outputs once reporting is complete.

## Run builds and analyzers

Use the project's normal application build and configured lint or static-analysis checks:

- For Xcode, use the same workspace or project, app scheme, configuration, SDK, destination, and Xcode version on both revisions.
- For Android Gradle, use the same module task, build variant, JDK, and Gradle wrapper on both revisions, and avoid comparing cached/incremental runs against fresh diagnostics (pass `--no-build-cache --rerun-tasks` when a clean comparison is required).
- Respect each revision's tracked source, settings, and dependency locks.
- Use two separate fresh temporary build output directories under `/tmp` (`DerivedData` for Xcode) so two full builds are compared cleanly without relying on incremental logs or persistent disk caches. Clean up both temporary build directories after comparing diagnostics.
- Capture each command's exit status and diagnostics even on failure.

## Match and filter diagnostics

Compare diagnostics across the entire affected build, including callers outside the diff:

1. Group repeated emissions for the same source occurrence and target.
2. Match occurrences one-to-one by tool, rule or diagnostic message, target, severity, and source context.
3. Normalize checkout paths and use Git rename and hunk mappings to align corresponding locations across revisions. Preserve separate occurrences of the same warning at different sites.
4. Report an unmatched current occurrence, or one promoted from warning to error, when the comparison supports that the change introduced it.

## Report the findings

Report:
- whether the current application built,
- the baseline revision and checks run, and
- each confirmed new finding with its current file and line when available.

Omit the backlog of matched pre-existing diagnostics. If the same error blocks both builds, identify the shared blocker once. If either build stops early, limit conclusions to the stages both reached. When a comparable baseline or check is unavailable, state which comparison is unverified and why.
