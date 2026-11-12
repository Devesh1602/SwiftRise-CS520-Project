# Decisions log

Add one line per decision (date, who, what, why). Reviewers will ask for these.

| Date | Who | Decision                                                                                   | Reason                                                                                 |
| ---- | --- | ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
|      |     | Dataset version / DOI used: _fill in_                                                      |                                                                                        |
|      |     | "Code file" = `is_code` AND path not matching `GEN_RE` (config.py)                         | lockfiles/vendored dirs inflate churn                                                  |
|      |     | Word analysis: min 30 specs and 10 repos per word; drop words in >=90% of one tool's specs | avoid single-repo artifacts and template boilerplate                                   |
| 2026-11-10 | Omkar | Exclude tokens made only of digits from word analysis | numbered identifiers (e.g. 024, 025) ranked as words but are not semantic vocabulary |
| 2026-11-12 | Gargi | RQ2a curve comparison: all models use the same Gaussian AIC n·log(RSS/n)+2k (GAM: effective d.o.f.; change-point counts the breakpoint) | statsmodels and pygam report AIC on different scales; the draft compared them directly |
| 2026-11-12 | Gargi | RQ2a: fit curves on all PRs, with log(n_specs) control, on single-spec PRs, and per tool; change-point CIs from 200 repo-cluster bootstrap resamples | RQ1 showed the n_specs control changes the verbosity effect; PRs within a repo are not independent |
| 2026-11-12 | Gargi | RQ2a NB check: dispersion from full-ML fit (BFGS, Nelder-Mead fallback), then fixed-alpha NB GLMs for linear vs spline; covariates as in RQ1 adjusted model | statsmodels' Newton method returned NaN while reporting convergence; fixed alpha makes the LR test well defined |
| 2026-11-12 | Gargi | Breadth references: OpenSpec = `openspec_code_refs` (resolved_path, else code_path) attached via the PR's change folder; other tools = `spec_links` rel='code'; code-file-like refs only | resolved paths raise exact matches from 32% to 51%; spec_links has almost no non-OpenSpec code refs |
| 2026-11-12 | Gargi | Breadth matching: exact path, else unique path-suffix match, else unique bare-filename match; exact-only kept as sensitivity | task lists often give partial paths (34% exact vs 64% suffix match); uniqueness stops `mod.rs`-style names absorbing many files |
| 2026-11-12 | Gargi | Manual validation: 55 PRs stratified by tool group × length tercile (15 OpenSpec/tercile, ≤5 other), ≤10 extra files per PR, 20 PRs double-labelled; PRs with >300 changed code files excluded | plan asks for 50–100 PRs and an agreement check; very large PRs are not labellable in reasonable time |
| 2026-11-12 | Gargi | Manual labels: one file per labeller (`manual_labels_a/b.csv`), disagreements resolved into `manual_labels_final.csv`; kappa uses only the independent A/B labels; non-double PRs alternate A/B | keeps labelling independent, avoids merge conflicts, and resolution cannot inflate agreement |
| 2026-11-12 | Gargi | RQ2a manual validation not performed; reported as a limitation (results_rq2a.md §4). Extra files are reported only as implementation breadth, with no claim about unnecessary scope | no second labeller was available, so the planned two-person validation could not be done; sample, guide and tooling kept for future work |
|      |     | Word analysis default: single-spec PRs with stable spec text                               | PR outcome cannot be split cleanly over several specs; stored spec text is last-commit |
|      |     | Spec→code link = co-change in same PR (dataset heuristic)                                  | limitation: specs implemented in later PRs are invisible                               |

pr_files stores a PR once per tool, so it’s de-duplicated on (repo, PR, file): 288,267 rows to 287,117.
Spec linking uses an archive-normalized path. 89% of non-removed spec rows link (23,488 pairs from 26,365 rows).
The unresolved ~2,900 rows are probably specs deleted or reorganized before the snapshot. This is a missing-not-at-random limitation.
The sample contains only merged PRs (is_merged is 1 for all 5,335).
The word-analysis sample is single-spec, stable, fully linked, and excludes archive moves (1,323 PRs from 159 repos).
Tool-level claims are limited to Spec Kit and OpenSpec.