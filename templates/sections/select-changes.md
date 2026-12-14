## Select the changes

Before creating files, run `git status --short --untracked-files=all`.

- If the developer supplies a PR base, compare the merge base of that ref and `HEAD` with the working tree, including relevant untracked files.
- Otherwise, with local changes, inspect staged and unstaged diffs alongside relevant untracked files.
- Otherwise, with a clean working tree, inspect the latest commit with `git show HEAD`.

Limit the review to the {{scope_target}} the user requested, if any.{{extra_scope_line}}

Keep the selected paths, hunks, and {{outcomes_noun}} as the scope until verification is complete.
