# RQ2a: nonlinearity and extra files beyond the spec's references
## 500-repo sample (earlier run) vs full SpecMine dataset (final run)

Dataset: SpecMine, July 2026 snapshot (paper v1.0). Notebook `02_rq2a_nonlinearity_breadth.ipynb`. Sample numbers come from the earlier run (`outputs/`); full-data numbers from `outputs_full/`. All statements are associations.
"Sample" is the official 500-repo sample used as our prototype (mid-project run). It overlaps heavily with the full data, so this is a check of how the prototype results move, not an independent replication (see RQ1 file).

## Summary: what held and what moved
| | Verdict |
|---|---|
| Evidence for nonlinearity is weak and model-dependent | **Held.** OLS/GAM on log outcomes prefers a curve; in the count model with controls a spline adds nothing (full: churn p = 0.21, files p = 0.51; sample: 0.67 and 0.09). Change points are unstable in both runs. |
| Typical PR hits almost everything the spec names | **Held** (median hit rate 0.937 → 0.938). |
| Typical PR changes about 5 to 6 files the spec does not name, more than half of changed files | **Held** (median 5 → 6; share 54.5% → 55.6%). |
| Spec length is not associated with extra files after controls | **Held** (β 0.046, p = 0.77 → 0.018, p = 0.90). |
| Number of specs is associated with extra files | **Strengthened**: p = 0.062 → 0.015. |
| Exploratory threshold for extra files near 5,000 to 6,700 words | **Held directionally** (6,745 → 5,390 words; slope after 0.70 → 0.66), but unconfirmed. |
| Result applies to OpenSpec only | **Held** (99% of measurable PRs in both runs). |

## Coverage (PRs with code files named by the spec)
| | Sample | Full |
|---|---|---|
| Measurable PRs / repos | 1,854 / 129 | 2,051 / 261 |
| Share of code-touching PRs | 43.1% | 42.0% |
| OpenSpec measurable / all OpenSpec code PRs | 1,841 / 2,920 (63.0%) | 2,034 / 3,203 (63.5%) |
| All non-OpenSpec tools, measurable PRs / repos | 13 / 5 | 17 / 8 |
| of which Spec Kit | 13 of 1,186 (1.1%) | 16 of 1,431 (1.1%) |
| Raw references / PRs | 25,842 / 2,136 | 28,514 / 2,353 |
| OpenSpec references that resolve to a file | 73.0% | 72.7% |

The link table has almost no `code` links for Spec Kit (1,715 across all Spec Kit specs in the full data), so the breadth result is an OpenSpec result and is not generalised to other tools. The full run doubles the repo count (129 → 261).

## Breadth: hit rate and extra files
| | Sample (1,854 PRs) | Full (2,051 PRs) |
|---|---|---|
| Median references / changed files | 5 / 11 | 5 / 11 |
| Mean / median hit rate | 0.778 / 0.937 | 0.777 / 0.938 |
| Share with hit rate 0 | 5.2% | 5.3% |
| Median / mean extra files | 5 / 29.6 | 6 / 29.9 |
| Median share of changed files that are extra | 0.545 | 0.556 |
| Exact-path hit rate (median) | 0.814 | 0.818 |
| OpenSpec only: median hit rate / extra files | 0.938 / 5 | 0.938 / 5 |
| Single-spec PRs (299 → 345): hit rate / extra | 1.00 / 4 | 1.00 / 4 |
| Excluding archive moves (1,484 → 1,679): hit rate / extra | 0.964 / 6 | 0.96 / 6 |

**By spec length (quintiles; sample about 371, full about 410 PRs each).** Median extra files: sample 3, 4, 5, 6, 16; full 3, 4, 4.5, 6, 17. Mean hit rate: sample 0.85, 0.78, 0.78, 0.77, 0.72; full 0.85, 0.78, 0.77, 0.76, 0.73. Spearman with words: extra files 0.312 → 0.306, extra share 0.104 → 0.093, hit rate -0.206 → -0.211.

**After controlling for what the spec names** (negative binomial for extra files; clustered SEs):
| Term | Sample | Full |
|---|---|---|
| log words | 0.046 (p = 0.77) | 0.018 (p = 0.90) |
| log referenced files | 0.454 (p < 0.001) | 0.408 (p < 0.001) |
| log number of specs | 0.339 (p = 0.062) | 0.398 (p = 0.015) |
| extra share (fractional logit), log words | -0.031 (p = 0.71) | -0.043 (p = 0.56) |
| hit rate (fractional logit), log words | -0.020 (p = 0.84) | -0.034 (p = 0.69) |

Longer specs touch more extra files only because they name more files and cover more specs; length itself adds nothing.

**Exploratory threshold (GAM / change point on log extra files).** Sample: 6,745 words (95% CI 586 to 11,826), slope 0.11 before, 0.70 after (CI 0.32 to 0.97), GAM ΔAIC -47.9. Full: 5,390 words (CI 679 to 8,195), slope 0.09 before, 0.66 after (CI 0.39 to 0.91), GAM ΔAIC -55.2. Found after looking at the data and not visible in the linear count model, so it needs confirming.

## Nonlinearity of overall code-change size
ΔAIC of the GAM versus a linear fit on log outcomes (negative = better):
| Model | Sample run | Full run |
|---|---|---|
| churn: all PRs | -20.5 | -12.2 |
| churn: + n_specs | -19.8 | -10.4 |
| churn: single-spec | -41.3 | -39.6 |
| churn: Spec Kit | -51.7 | -58.2 |
| churn: OpenSpec | -17.8 | -16.0 |
| files: all PRs | -38.3 | -38.4 |
| files: + n_specs | -8.4 | -3.1 |
| files: single-spec | -20.2 | -15.2 |
| files: Spec Kit | -20.7 | -23.2 |
| files: OpenSpec | -10.5 | -10.0 |

**Spline in the count model (+ n_specs control, likelihood ratio test):** churn p = 0.67 (sample), 0.21 (full); files p = 0.095 (sample), 0.51 (full). Linear coefficients: churn 0.214 (p = 0.060) → 0.155 (p = 0.17); files 0.089 (p = 0.28) → 0.053 (p = 0.49).

**Change points (churn, 95% CI in words; slope before → after):**
| | Sample | Full |
|---|---|---|
| all PRs | 10,300 (502 to 13,084); 0.39 → 0.70 | 9,860 (443 to 12,073); 0.38 → 0.68 |
| + n_specs | 1,249 (459 to 9,535); 0.52 → 0.19 | 1,411 (437 to 9,525); 0.45 → 0.20 |
| single-spec | 1,740 (751 to 2,892); 0.64 → -0.12 | 1,903 (666 to 3,095); 0.60 → -0.15 |

The locations vary between specifications and CIs are wide in both runs, and the direction flips once n_specs is controlled. **Conclusion: curvature exists in simple fits but there is no stable threshold for size overall.**

## Limitations
- OpenSpec only. "Extra" means unnamed in the task list, not unnecessary.
- Matching is by exact path, then unique file name; ambiguous names are not counted as hits.
- Associations only; PRs within a repo are correlated (clustered SEs used).

Files (`outputs_full/`): `rq2a_curve_fits.csv`, `rq2a_nb_spline.csv`, `rq2a_nonlinear.png`, `rq2a_breadth_summary.csv`, `rq2a_breadth_by_length.csv/.png`, `rq2a_breadth_models.csv`, `rq2a_breadth_curve.csv`, `breadth.parquet`.
