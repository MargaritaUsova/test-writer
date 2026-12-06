---
name: generate-test-guide
description: Creates TESTS.md when someone wants to document how a project writes tests. For each module with tests, it describes local conventions and links to examples. For a project without tests, it suggests starter conventions in a root TESTS.md.
---

# Document a module's testing conventions

1. Starting at the repository root, use build configuration, targets, and test suites to match test files to modules. Include nested modules and tests stored separately from source files. Exclude dependencies and build output. Report any paths whose ownership is unclear. If the repository has no tests of its own, follow “Projects without tests” below.
2. Visit every module that has tests. If the module root already contains a `TESTS.md`, skip it, even if the file is empty or appears outdated.
3. Read the tests and configuration for each suite in the module. Identify where new tests belong, which target or suite runs them, which framework they use, and how they are named. Describe dependency injection and test doubles where examples establish a practice. Include architecture and asynchronous behavior only where they affect how to write a test.
4. Write `TESTS.md` in the module root. Organize it around decisions the author of a new test must make. State each shared convention once. Support each observed practice with a relative Markdown link to a representative test and verify the link from the document. When approaches differ, identify which components or suites use each approach. Cite configuration or project instructions for any mandatory rule.
5. List the guides you created and the modules you skipped because a guide already existed.

## Projects without tests

Create one `TESTS.md` at the repository root. If it already exists, skip it and report that.

Use the heading “Стартовые правила написания тестов”. Read the project instructions and build configuration to determine where the first unit test belongs and how to run it. If a suite is configured, cite its configuration when naming the directory, target, and framework. If there is no configuration, label your proposed directory and framework as recommendations for the detected stack. If the stack is unknown, give general guidance only.

Adapt these starter conventions to the project's explicit rules:

- Check one observable scenario per test. Name the action, condition, and expected result.
- Separate setup, action, and verification (Arrange–Act–Assert).
- Use controllable test doubles for external dependencies. Await asynchronous results using the framework's waiting mechanism instead of fixed delays.

Produce only the guide. Links to examples can be added once the project has tests.
