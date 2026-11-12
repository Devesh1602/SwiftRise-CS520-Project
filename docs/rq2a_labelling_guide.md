# RQ2a manual validation: labelling guide

> **Status (2026-11-12): not performed for this submission.** The validation is reported as a limitation in `docs/results_rq2a.md` §4. This guide, the sample and the app are kept so it can be run later.

**Goal.** For a sample of PRs, decide whether each *extra* changed code file (a file the spec's task list did not name) was needed to implement what the spec describes. This tests whether "extra files" measure scope creep or just normal implementation breadth (plan, Risk 2). It is **not** a judgement of code quality.

**The sample** (written by notebook 02, §10; the notebook never resamples once labels exist):
- `outputs/manual_validation_sample.csv`: one row per PR (55 PRs): link, tool, spec length, the referenced files, hit rate.
- `outputs/manual_validation_files.csv`: one row per extra file to label (≤ 10 sampled per PR, 374 rows).

## Setup: the labelling app (each labeller, once)
```bash
gh auth login                                              # if not done yet
.venv/bin/python scripts/rq2a_fetch_label_context.py       # ~5 min: PR diffs + spec documents -> data/ (not committed)
.venv/bin/python scripts/rq2a_label_server.py --who a      # labeller B uses --who b
```
Open http://127.0.0.1:8765. For each PR the app shows the title and description, the spec documents (proposal, tasks, design, spec), the files the spec names, and every sampled extra file's diff with label buttons. Names of extra files are highlighted in the spec text, and each file says whether the spec mentions it. Every click saves to `outputs/manual_labels_<a|b>.csv`. Keys: `1`/`2`/`3` label the selected file, `j`/`k` move between files, `←`/`→` between PRs. The app remembers where you stopped.

The default filter, **My PRs**, shows the 20 double-labelled PRs plus the PRs assigned to you (the other 35 alternate between A and B).

## Procedure
1. Before labelling, both labellers read this guide and label **3 practice PRs together** (any PRs with `double_label = 0`) and agree on any edge cases. Add the agreed rulings to the "Rulings" section below.
2. **Double-labelled PRs (badge "double", 20 PRs / 140 files):** each person labels them **independently**, without discussing, each in their own app (`--who a` / `--who b`).
3. Commit your own `outputs/manual_labels_<a|b>.csv` (each person only touches their own file, so there are no merge conflicts). With both files present, run the agreement cell (notebook 02, §10, last cell) and report raw agreement and Cohen's κ. Aim for κ ≥ 0.6; if it is lower, refine the guide and relabel.
4. **Resolve disagreements together:** `.venv/bin/python scripts/rq2a_label_server.py --who final` shows only the files where A and B differ, with both labels side by side. The agreed label is saved to `outputs/manual_labels_final.csv`; A's and B's original labels stay unchanged, so κ is not affected.
5. Label your assigned PRs (only one person labels each), then rerun the last cell of notebook 02 for the final summary.
6. If the app's diff is cut off or missing (very large, renamed or binary files), use the file's **on GitHub** link.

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
