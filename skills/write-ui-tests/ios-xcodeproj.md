# Registering test files and targets in iOS / Xcode projects

On iOS, creating a `.swift`, `.m`, or `.h` file on disk is not enough for classic Xcode projects: `xcodebuild` only compiles and runs files registered in the test target's sources phase.

## 1. Prefer existing test files

Adding or updating tests inside a file that is already part of the unit or UI test target requires no `.xcodeproj` changes.

## 2. Registering a new test file

When you create a new unit or UI test file on disk, check how the project manages target membership before running tests:

1. **Swift Package (`Package.swift`, unit tests):** Place the file under `Tests/<TestTarget>/...`. No project file edit is needed.
2. **Project generator (`project.yml` for XcodeGen, `Project.swift` for Tuist, `BUILD` for Bazel):** Place the file in the target's configured source directory and run the generator (`xcodegen generate` or `tuist generate`). Leave generated `project.pbxproj` files untouched.
3. **Xcode 16+ synchronized group (`PBXFileSystemSynchronizedRootGroup` in `project.pbxproj`):** Placing the file inside the synchronized test folder registers it automatically (unless excluded by an exception set).
4. **Classic `.xcodeproj`:** Use the Ruby `xcodeproj` gem (the same tool used by `init-test-guide` and bundled with CocoaPods) instead of hand-editing UUIDs or raw sections in `project.pbxproj`.
   - Choose the Ruby invocation that matches the repository environment:
     - If `Gemfile` exists, run `bundle exec ruby ...`.
     - Otherwise run `ruby ...` (or Homebrew Ruby / CocoaPods' Ruby if `xcodeproj` is installed there).
   - If `require 'xcodeproj'` fails, report to the developer that the new file needs to be added to `<TestTargetName>` in Xcode (skip silent `gem install` or manual `project.pbxproj` edits).

Example (registering a `.swift` or `.m` test file into `AppTests` or `AppUITests`; add `.h` headers to the group only, outside `source_build_phase`):

```ruby
require 'xcodeproj'

project = Xcodeproj::Project.open('path/to/App.xcodeproj')
target_name = 'AppTests' # or 'AppUITests' for UI tests
target = project.targets.find { |t| t.name == target_name } || abort('Target not found')
group = project.main_group.find_subpath(target_name, true)
file_path = "#{target_name}/NewTests.swift"
file_ref = group.files.find { |f| f.real_path.to_s == File.expand_path(file_path) } ||
           group.new_file(file_path)

if ['.swift', '.m', '.mm'].include?(File.extname(file_ref.path))
  target.add_file_references([file_ref]) unless target.source_build_phase.files_references.include?(file_ref)
end

project.save
```

Validate with `plutil -lint path/to/App.xcodeproj/project.pbxproj` after saving.

## 3. When no test target exists yet

- If the repository uses `project.yml` (XcodeGen) or `Project.swift` (Tuist), add the smallest standard unit or UI test target there and regenerate the `.xcodeproj`.
- If it is a classic `.xcodeproj` without a generator, use the Ruby `xcodeproj` gem (`bundle exec ruby` when `Gemfile` is present) instead of hand-writing raw `PBXNativeTarget` / `XCBuildConfiguration` blocks:
  - **Unit test target (`com.apple.product-type.bundle.unit-test`):** Configure `PRODUCT_NAME = $(TARGET_NAME)`, `TEST_HOST`, `BUNDLE_LOADER`, app target dependency, and add it to the app scheme's Test action (or active test plan).
  - **UI test target (`com.apple.product-type.bundle.ui-testing`):** Configure `PRODUCT_NAME = $(TARGET_NAME)`, `USES_XCTRUNNER = YES`, `TEST_TARGET_NAME` pointing to the app target, add the app target dependency, and add it to the app scheme's Test action (or active test plan).
  - When creating or updating a shared `.xcscheme` via `xcodeproj`, preserve or set the app launch target (`scheme.set_launch_target(app_target)`) alongside `add_build_target(app_target)` and `add_test_target(...)` so `Cmd + R` in Xcode continues to launch the app.
  - If `xcodeproj` is unavailable, report the missing target and exact setup step to the developer so they can add and confirm it in Xcode.

## 4. Verify discovery

After registering a new file or test target, run `xcodebuild test` (or `build-for-testing`) and confirm in the runner output that the new file compiled and its test cases were discovered and executed.

## 5. Removing the `TestExample` placeholder

`init-test-guide` may leave `TestExample.swift` or `TestExample.m` in a new unit or UI test target so it compiles. Remove it only after the first real test file in the same target compiles and runs, and only if the placeholder still contains no test cases or other code.

1. Delete the file from disk.
2. Unregister it the same way it was registered:
   - Swift package or synchronized group: nothing else to do.
   - XcodeGen / Tuist: regenerate the project.
   - Classic `.xcodeproj`: remove the file reference and its build files via the Ruby `xcodeproj` gem, then validate with `plutil -lint`:

```ruby
require 'xcodeproj'

project = Xcodeproj::Project.open('path/to/App.xcodeproj')
target_name = 'AppTests' # or 'AppUITests' for UI tests
target = project.targets.find { |t| t.name == target_name } || abort('Target not found')
placeholder = project.files.find { |f| f.real_path.to_s == File.expand_path("#{target_name}/TestExample.swift") }

if placeholder
  target.source_build_phase.remove_file_reference(placeholder)
  placeholder.remove_from_project
  project.save
end
```

3. Rebuild the test target to confirm it still compiles.
