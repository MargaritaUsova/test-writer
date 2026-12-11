---
name: generate-test-guide
description: Documents each module's testing conventions in TESTS.md with links to real tests, refreshes outdated guides on request, and creates a starter guide for projects without tests.
---

# Document a module's testing conventions

## Optional input

The request can target a specific module or pass `--refresh` (or ask to update existing `TESTS.md` files).

## Find the modules

Start at the repository root. Use the build configuration, targets, and test suites to match test files to modules. Include nested modules and tests stored outside source directories. Exclude dependencies and build output. Report any paths you cannot assign to a module.

If the project has no tests of its own, follow “Projects without tests” below.

## Write a guide for each module with tests

Check whether the module root already contains a non-empty `TESTS.md`:

- If it exists, is non-empty, and the user did **not** request `--refresh` / an update: skip editing it, but check whether documented targets, frameworks, or example links are broken or outdated. Report any detected drift and note that running with `--refresh` updates the guide.
- If `TESTS.md` is missing, empty, or `--refresh` / an update was requested: read each suite's tests and configuration, then create or update `TESTS.md` in the module root around the questions a test author needs to answer:

- Where does a new test belong? Which target or suite runs it?
- Which framework and naming conventions does the suite use?
- How do tests supply dependencies and use test doubles? Describe practices you can show in the code.
- What does the author need to know about the architecture or about waiting for asynchronous results?

When refreshing an existing `TESTS.md`, update outdated targets, frameworks, practices, and broken links while preserving any custom team rules or manual notes already in the file.

State shared conventions once. When practices differ, name the components or suites that use each one. For each observed practice, link to a representative test using a relative Markdown link. Verify each link from the guide. Cite the configuration or project instruction that makes a rule mandatory.

Report which guides you created, which ones you refreshed, and which modules you skipped (along with any detected staleness).

## Projects without tests

Create one `TESTS.md` at the repository root. If a non-empty `TESTS.md` already exists and `--refresh` / an update was not requested, skip it and report that (checking whether tests have since been added). If it is missing, empty, or refresh was requested while tests still do not exist, write or update it. If tests have since been added and refresh was requested, replace or update the starter guide into module guides as described above.

Use the heading “Стартовые правила написания тестов”. Read the project instructions and build configuration to determine where the first unit test belongs and how to run it.

- If a suite is configured, give its directory, target, and framework. Link to the configuration.
- If no suite is configured, label the proposed directory and framework as recommendations for the detected stack.
- If the stack is unknown, give general guidance only.

Adapt these starter conventions to the project's explicit rules:

- Check one observable scenario per test. Name the action, condition, and expected result.
- Separate setup, action, and verification (Arrange–Act–Assert).
- Use controllable test doubles for external dependencies. Await asynchronous results using the framework's waiting mechanism instead of fixed delays.

Produce only the guide. Links to examples can be added once the project has tests.
