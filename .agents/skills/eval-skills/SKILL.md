---
name: eval-skills
description: Run local Tier 1–3 evaluations of test-writer skills on CoffeeRun and grade artifacts against the judge rubric.
---

# Evaluate test-writer skills locally

Use this internal repository skill to verify changes to `skills/` before releasing or merging.

## Step 1: Tier 1 static validation and fixture check

Run:

```sh
make validate
make eval-check
```

Stop and fix any broken links, frontmatter issues, or patch/mutation mismatches before running LLM evaluations.

## Step 2: Tier 2 functional and mutation evaluation

Run the local harness on `examples/CoffeeRun` with `--keep-tmp` so workspaces and agent logs remain available for Tier 3 inspection:

```sh
python3 evals/run_evals.py --agent auto --scenario all --keep-tmp
```

To target a specific CLI or scenario, pass `--agent gigacode` (or `codex` / `claude`) and `--scenario <name>`. Record the pass/fail result and mutation outcome for every scenario.

## Step 3: Tier 3 LLM-as-a-Judge review

For each preserved temporary workspace reported by `run_evals.py`:

1. Read `evals/rubrics/judge-rubric.md`.
2. Inspect `agent-stdout.log`, `git diff`, and the generated test files inside the workspace.
3. Grade all five criteria in `evals/rubrics/judge-rubric.md` with concrete evidence (file paths, assertion snippets, and log excerpts).
4. Clean up the temporary `/tmp/test-writer-eval-*` directories after reporting.

## Report

Summarize Tier 1, Tier 2 (including mutation kill rate), and Tier 3 scores in a compact table, listing any regressions and the exact skill instructions to tighten.
