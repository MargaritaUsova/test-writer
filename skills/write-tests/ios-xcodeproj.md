# Registering test files and targets in iOS / Xcode projects

On iOS, creating a `.swift` file on disk is not enough for classic Xcode projects: `xcodebuild` only compiles and runs files registered in the test target's sources phase.

## 1. Prefer existing test files

Adding or updating tests inside a `.swift` file that is already part of the test target requires no `.xcodeproj` changes.

## 2. Registering a new `.swift` test file

When you create a new test file on disk, check how the project manages target membership before running tests:

1. **Swift Package (`Package.swift`):** Place the file under `Tests/<TestTarget>/...`. No project file edit is needed.
2. **Project generator (`project.yml` for XcodeGen, `Project.swift` for Tuist, `BUILD` for Bazel):** Place the file in the target's configured source directory and run the generator (`xcodegen generate` or `tuist generate`). Never hand-edit a generated `project.pbxproj`.
3. **Classic or synchronized `.xcodeproj`:** Run the bundled helper script (located in this skill's `scripts/` directory) from the repository root:

```sh
python3 <skill-dir>/scripts/register_xcode_test_file.py \
  --project path/to/App.xcodeproj \
  --target <TestTargetName> \
  --file path/to/NewTests.swift
```

- If the target uses Xcode 16+ `PBXFileSystemSynchronizedRootGroup` covering that file's directory, the script detects it and exits cleanly without touching `project.pbxproj`.
- If the target uses classic `PBXGroup` + `PBXSourcesBuildPhase`, the script adds the `PBXFileReference`, `PBXBuildFile`, group child, and `Sources` entry deterministically and validates with `plutil -lint` (rolling back automatically on any syntax error).
- Never hand-edit object IDs or raw sections in `project.pbxproj`.

## 3. When no test target exists yet

Create a **UI test target** only after the developer confirms UI testing (by default, only unit tests are created/initialized).

- If the repository uses `project.yml` (XcodeGen) or `Project.swift` (Tuist), add the smallest standard unit or UI test target there and regenerate the `.xcodeproj`.
- If it is a classic `.xcodeproj` without a generator, do not hand-write raw `PBXNativeTarget` / `XCBuildConfiguration` blocks in `project.pbxproj`. Use a project-manipulation library such as the Ruby `xcodeproj` gem (including a copy bundled with CocoaPods) if available:
  - For a **unit test target** (`com.apple.product-type.bundle.unit-test`), configure `TEST_HOST`, `BUNDLE_LOADER`, app target dependency, and add it to the app scheme's Test action (or active test plan).
  - For a **UI test target** (`com.apple.product-type.bundle.ui-testing`), configure `USES_XCTRUNNER = YES`, `TEST_TARGET_NAME` pointing to the app target, app dependency, and add it to the app scheme's Test action (or active test plan).
  - If no project-manipulation tool is available, report the missing target and exact setup step to the developer so they can add/confirm it in Xcode.

## 4. Verify discovery

After registering a new file or target, run `xcodebuild test` (or `build-for-testing`) and confirm in the runner output that the new file compiled and its test cases were discovered and executed.
