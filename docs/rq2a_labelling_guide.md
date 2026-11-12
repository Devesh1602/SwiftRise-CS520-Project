# RQ2a manual validation: labelling guide

**Goal.** For a sample of PRs, decide whether each *extra* changed code file (a file the spec's task list did not name) was needed to implement what the spec describes. This tests whether "extra files" measure scope creep or just normal implementation breadth (plan, Risk 2). It is **not** a judgement of code quality.

**Files** (both written by notebook 02, §10; the notebook never overwrites a sheet that already has labels):
- `outputs/manual_validation_sample.csv`: one row per PR (55 PRs): link, tool, spec length, the referenced files, hit rate.
- `outputs/manual_validation_files.csv`: **the sheet you label**, one row per extra file (≤ 10 sampled per PR, 374 rows).

## Procedure
1. Before labelling, both labellers read this guide and label **3 practice PRs together** (any PRs with `double_label = 0`) and agree on any edge cases. Add the agreed rulings to the "Rulings" section below.
2. **Double-labelled PRs (`double_label = 1`, 20 PRs / 140 files):** two people label **independently** (`label_a` and `label_b`) without discussing. Run the agreement cell (§10, last cell) and report raw agreement and Cohen's κ. Aim for κ ≥ 0.6; if it is lower, refine the guide and relabel.
3. Then resolve disagreements by discussion (write the final label in `label_a`, note it in `notes`). The remaining PRs need only `label_a` (split them between labellers).
4. For each PR open `url` (it goes to the PR's *Files changed* tab). Read the spec change (proposal / tasks / design) in the same PR or in the referenced change folder and the PR description, then look at each extra file's diff.

## Labels (`label_a`, `label_b`)
| Label | Use when |
|---|---|
| `necessary` | The change in this file is required for, or directly supports, what the spec describes, even though the spec didn't name it. |
| `not_necessary` | The change is unrelated to the spec's described change: a separate feature or fix, an opportunistic refactor, formatting-only churn, a drive-by change. |
| `unclear` | You cannot tell within ~2 minutes, or the spec is too vague to judge. Prefer this to guessing. |

## Category (`category`): pick the closest
| Category | Typical label | Examples |
|---|---|---|
| `test` | necessary | tests or fixtures for the spec'd behaviour |
| `wiring` | necessary | call sites, imports/exports, routing, DI registration, index/barrel files, CLI command registration |
| `types_schema` | necessary | shared types, interfaces, DTOs, DB migrations or schema the feature needs |
| `config_build` | necessary or unclear | build scripts, CI, config needed to ship the change |
| `refactor` | not_necessary (unless the spec asks for it, or it is a prerequisite) | renames, moves, cleanup in untouched areas |
| `other_feature` | not_necessary | a different feature or bug fix bundled in the PR |
| `formatting` | not_necessary | whitespace or formatter-only diffs |
| `other` | any | explain in `notes` |

## Rules of thumb
- Judge against **what the spec describes**, not only the files it lists: task lists rarely name every file.
- A test for spec'd behaviour is `necessary`, even when the spec never mentions tests.
- If the spec explicitly says "refactor X" or "update all callers", changes in that area are `necessary`.
- Merge/rebase noise (a file that only appears because the branch picked up `main`) is `not_necessary`, with `notes: merge noise`.
- Don't let PR size bias you: judge each file on its own.
- Wording in the paper: "*n%* of sampled extra files were judged necessary". Never say extra files "cause" or "are" scope creep.

## Rulings (agreed edge cases)
_Add here as you go, with date and initials._
