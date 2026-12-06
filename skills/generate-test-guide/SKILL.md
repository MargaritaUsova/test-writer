---
name: generate-test-guide
description: Documents each module's testing conventions in TESTS.md with links to real tests. Creates a starter guide for projects without tests.
---

# Document a module's testing conventions

## Find the modules

Start at the repository root. Use the build configuration, targets, and test suites to match test files to modules. Include nested modules and tests stored outside source directories. Exclude dependencies and build output. Report any paths you cannot assign to a module.

If the project has no tests of its own, follow “Projects without tests” below.

## Write a guide for each module with tests

If the module root already contains `TESTS.md`, skip that module, even if the guide is empty or outdated. Otherwise, read each suite's tests and configuration. Write `TESTS.md` in the module root around the questions a test author needs to answer:

- Where does a new test belong? Which target or suite runs it?
- Which framework and naming conventions does the suite use?
- How do tests supply dependencies and use test doubles? Describe practices you can show in the code.
- What does the author need to know about the architecture or about waiting for asynchronous results?

State shared conventions once. When practices differ, name the components or suites that use each one. For each observed practice, link to a representative test using a relative Markdown link. Verify each link from the guide. Cite the configuration or project instruction that makes a rule mandatory.

Report which guides you created and which modules you skipped because a guide already existed.

## Projects without tests

Create one `TESTS.md` at the repository root. If it already exists, skip it and report that.

Use the heading “Стартовые правила написания тестов”. Read the project instructions and build configuration to determine where the first unit test belongs and how to run it.

- If a suite is configured, give its directory, target, and framework. Link to the configuration.
- If no suite is configured, label the proposed directory and framework as recommendations for the detected stack.
- If the stack is unknown, give general guidance only.

Adapt these starter conventions to the project's explicit rules:

- Check one observable scenario per test. Name the action, condition, and expected result.
- Separate setup, action, and verification (Arrange–Act–Assert).
- Use controllable test doubles for external dependencies. Await asynchronous results using the framework's waiting mechanism instead of fixed delays.

Produce only the guide. Links to examples can be added once the project has tests.
