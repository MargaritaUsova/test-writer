# Registering test files and targets in iOS / Xcode projects

On iOS, creating a `.swift`, `.m`, or `.h` file on disk is not enough for classic Xcode projects: `xcodebuild` only compiles and runs files registered in the test target's sources phase.

## 1. Prefer existing test files

Adding or updating tests inside a file that is already part of the test target requires no `.xcodeproj` changes.

## 2. Registering a new test file

When you create a new test file on disk, check how the project manages target membership before running tests:

1. **Swift Package (`Package.swift`):** Place the file under `Tests/<TestTarget>/...`. No project file edit is needed.
2. **Project generator (`project.yml` for XcodeGen, `Project.swift` for Tuist, `BUILD` for Bazel):** Place the file in the target's configured source directory and run the generator (`xcodegen generate` or `tuist generate`). Never hand-edit a generated `project.pbxproj`.
3. **Xcode 16+ synchronized group (`PBXFileSystemSynchronizedRootGroup` in `project.pbxproj`):** Placing the file inside the synchronized test folder registers it automatically (unless excluded by an exception set).
4. **Classic `.xcodeproj`:** Use the Ruby `xcodeproj` gem (the same tool used by `init-test-guide` and bundled with CocoaPods). Do not hand-edit UUIDs or raw sections in `project.pbxproj`.
   - Choose the Ruby invocation that matches the repository environment:
     - If `Gemfile` exists, run `bundle exec ruby ...`.
     - Otherwise run `ruby ...` (or Homebrew Ruby / CocoaPods' Ruby if `xcodeproj` is installed there).
   - If `require 'xcodeproj'` fails, do **not** run `gem install` silently or edit `project.pbxproj` by hand: report to the developer that the new file needs to be added to `<TestTargetName>` in Xcode.

Example (registering a `.swift` or `.m` test file; `.h` headers should be added to the group only, not `source_build_phase`):

```ruby
require 'xcodeproj'

project = Xcodeproj::Project.open('path/to/App.xcodeproj')
target = project.targets.find { |t| t.name == 'AppTests' } || abort('Target not found')
group = project.main_group.find_subpath('AppTests', true)
file_ref = group.files.find { |f| f.real_path.to_s == File.expand_path('AppTests/NewTests.swift') } ||
           group.new_file('AppTests/NewTests.swift')

if ['.swift', '.m', '.mm'].include?(File.extname(file_ref.path))
  target.add_file_references([file_ref]) unless target.source_build_phase.files_references.include?(file_ref)
end

project.save
```

Validate with `plutil -lint path/to/App.xcodeproj/project.pbxproj` after saving.

## 3. When no test target exists yet

Create a **UI test target** only after the developer confirms UI testing (by default, only unit tests are created/initialized).

- If the repository uses `project.yml` (XcodeGen) or `Project.swift` (Tuist), add the smallest standard unit or UI test target there and regenerate the `.xcodeproj`.
- If it is a classic `.xcodeproj` without a generator, do not hand-write raw `PBXNativeTarget` / `XCBuildConfiguration` blocks in `project.pbxproj`. Use the Ruby `xcodeproj` gem (`bundle exec ruby` when `Gemfile` is present):
  - For a **unit test target** (`com.apple.product-type.bundle.unit-test`), configure `TEST_HOST`, `BUNDLE_LOADER`, app target dependency, and add it to the app scheme's Test action (or active test plan).
  - For a **UI test target** (`com.apple.product-type.bundle.ui-testing`), configure `USES_XCTRUNNER = YES`, `TEST_TARGET_NAME` pointing to the app target, app dependency, and add it to the app scheme's Test action (or active test plan).
  - If `xcodeproj` is unavailable, report the missing target and exact setup step to the developer so they can add/confirm it in Xcode.

## 4. Verify discovery

After registering a new file or target, run `xcodebuild test` (or `build-for-testing`) and confirm in the runner output that the new file compiled and its test cases were discovered and executed.

## 5. Removing the `TestExample` placeholder

`init-test-guide` may leave `TestExample.swift` or `TestExample.m` in a new test target so it compiles. Remove it only after the first real test file in the same target compiles and runs, and only if the placeholder still contains no test cases or other code.

1. Delete the file from disk.
2. Unregister it the same way it was registered:
   - Swift package or synchronized group: nothing else to do.
   - XcodeGen / Tuist: regenerate the project.
   - Classic `.xcodeproj`: remove the file reference and its build files via the Ruby `xcodeproj` gem, then validate with `plutil -lint`:

```ruby
require 'xcodeproj'

project = Xcodeproj::Project.open('path/to/App.xcodeproj')
target = project.targets.find { |t| t.name == 'AppTests' } || abort('Target not found')
placeholder = project.files.find { |f| f.real_path.to_s == File.expand_path('AppTests/TestExample.swift') }

if placeholder
  target.source_build_phase.remove_file_reference(placeholder)
  placeholder.remove_from_project
  project.save
end
```

3. Rebuild the test target to confirm it still compiles.
