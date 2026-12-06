# RQ1: spec size and structure vs code-change size and shape
## 500-repo sample (earlier run) vs full SpecMine dataset (final run)

Dataset: SpecMine, July 2026 snapshot (paper v1.0). Notebook `01_rq1_spec_vs_code_changes.ipynb`. Sample numbers come from the earlier run on the 500-repo sample (`outputs/`); full-data numbers from `outputs_full/`.
Method (both runs): negative binomial regression of `n_code_files` and `code_churn` on `log(words)`, `log(1+stars)` and tool, repo-clustered standard errors; "adjusted" adds `log(1+n_specs)`. All statements are associations.

**How to read this:** the sample is SpecMine's official 500-repo sample, which we used as a prototype and for the mid-project report; the full run is the whole dataset. The two are not independent replications, because the sample's 4,298 code-touching PRs are about 88% of the full 4,878 (the full run adds 580 PRs from 322 more repos). So the comparison shows how much the results move when the remaining repos are added, and whether the prototype conclusions survive.

## Summary: what held and what moved
| | Verdict |
|---|---|
| Longer specs go with bigger changes (unadjusted) | **Held**, almost identical (0.40 → 0.37 files, 0.49 → 0.44 churn). |
| Most of it is the number of specs per PR | **Held**: adjusted coefficients are small and not significant in both runs. |
| The association is a Spec Kit effect, not OpenSpec | **Held** (Spec Kit 0.47 → 0.40 files, 0.69 → 0.65 churn; OpenSpec about 0). |
| Tool × length interaction significant | **Held**, a little weaker (p 0.014 → 0.024, 0.0015 → 0.004). |
| Strongest when specs are unchanged since the PR | **Held** (churn 0.59 → 0.52, p < 0.0001 in both). |
| Adjusted association in pooled and other subsets | **Weaker with more data**: the pooled adjusted churn coefficient fell from 0.225 (p = 0.063) to 0.136 (p = 0.23), and five subset results that were significant in the sample (single-spec files and churn, drop-top-1%-churn, exclude-archive-move churn, exclude-top-5 churn) are not in the full data. |

Reading: the qualitative story is unchanged, but the sample slightly overstated the adjusted association outside the stable-spec subset. The pooled adjusted effect is small and not distinguishable from zero in the full data.

## Population
| | Sample | Full |
|---|---|---|
| Repositories with spec-touching PRs | 229 | 581 |
| Analysed PRs | 5,316 | 5,971 |
| Code-touching PRs (used here) / repos | 4,298 / 222 | 4,878 / 544 |
| Tool groups (OpenSpec / Spec Kit / other) | 2,920 / 1,186 / 192 | 3,203 / 1,431 / 244 |
| Share of PRs from the 10 largest repos | 31.5% | 27.8% |

## Descriptive profile (code-touching PRs)
| Measure | Sample mean | Sample median | Sample max | Full mean | Full median | Full max |
|---|---:|---:|---:|---:|---:|---:|
| Spec words per PR (`n_words`) | 5,606.7 | 2,046 | 350,831 | 5,317.2 | 1,978 | 350,831 |
| Specs per PR (`n_specs`) | 4.61 | 2 | 609 | 4.57 | 2 | 609 |
| Code files changed | 31.33 | 11 | 2,742 | 33.19 | 11 | 2,742 |
| Lines added | 2,271.5 | 606 | 252,121 | 2,529.7 | 649.5 | 252,306 |
| Lines deleted | 947.5 | 38 | 562,832 | 1,119.6 | 39 | 894,426 |
| Code churn | 3,218.9 | 735 | 570,460 | 3,649.3 | 782.5 | 902,061 |

All distributions are strongly right-skewed, and the variance of both count outcomes far exceeds their means (sample: files variance 13,098 vs mean 31.3; churn variance 271 million vs mean 3,219; full run: files variance 14,093 vs mean 33.2; churn variance 435 million vs mean 3,649). This overdispersion is why we use negative binomial models. The sample is curated and star-selected, so it is not representative of all repositories.

## Spearman correlation with code-change size (words, the main size feature)
| | Sample | Full |
|---|---|---|
| words vs files / churn | 0.275 / 0.278 | 0.273 / 0.275 |
| list items vs files / churn | 0.312 / 0.314 | 0.310 / 0.309 |
| lines vs files / churn | 0.290 / 0.293 | 0.289 / 0.291 |
| headings vs files / churn | 0.246 / 0.241 | 0.239 / 0.231 |
| "shall", checkboxes, code fences vs files | 0.077, 0.056, 0.044 | 0.067, 0.052, 0.035 |

Size features are moderately associated with change size; style features are barely associated. Identical in both runs.

## Primary models (β on log words; clustered SE; p)
| Outcome / model | Sample (n = 4,298; 222 repos) | Full (n = 4,878; 544 repos) |
|---|---|---|
| files, baseline | 0.399 (0.053); p < 0.001; IRR 1.49 | 0.372 (0.048); p < 0.001; IRR 1.45 |
| files, + n_specs | 0.095 (0.090); p = 0.29 | 0.049 (0.081); p = 0.55 |
| churn, baseline | 0.489 (0.064); p < 0.001; IRR 1.63 | 0.436 (0.059); p < 0.001; IRR 1.55 |
| churn, + n_specs | 0.225 (0.121); p = 0.063 | 0.136 (0.114); p = 0.23 |

A 1% longer spec goes with about 0.37% more files and 0.44% more churn in the full data (0.40% and 0.49% in the sample); IRRs are per e-fold (2.7×) increase in length. The number of specs is strongly associated with size in both runs (interaction model: 0.82 vs 0.81 for files).

## Sensitivity (adjusted for n_specs; β on log words, p in parentheses)
| Subset | Sample run: files | Sample run: churn | Full: files | Full: churn |
|---|---|---|---|---|
| all code-touching PRs | 0.095 (0.29) | 0.225 (0.063) | 0.049 (0.55) | 0.136 (0.23) |
| stable specs only | 0.394 (0.0001) | 0.586 (< 0.0001) | 0.346 (0.0002) | 0.515 (< 0.0001) |
| drop top 1% churn | 0.076 (0.34) | 0.163 (0.048) | 0.058 (0.41) | 0.125 (0.10) |
| single-spec PRs | 0.240 (0.049) | 0.362 (0.026) | 0.166 (0.16) | 0.257 (0.13) |
| exclude archive-move PRs | 0.129 (0.12) | 0.274 (0.012) | 0.078 (0.31) | 0.180 (0.097) |
| fully linked specs only | 0.140 (0.15) | 0.332 (0.006) | 0.099 (0.27) | 0.253 (0.039) |
| exclude top 5 repos | 0.121 (0.066) | 0.299 (0.002) | 0.070 (0.25) | 0.187 (0.051) |

Sizes (n) in the sample run: 4,298 / 2,516 / 4,255 / 2,007 / 3,849 / 3,420 / 3,407; in the full run: 4,878 / 2,981 / 4,829 / 2,344 / 4,417 / 3,901 / 3,987. Every adjusted coefficient is positive in both runs; all coefficients shrink in the full run except the stable-only subset, which stays large. We report all rows. (In the full run four churn fits first failed to converge; they were refitted with centred predictors and Poisson start values and are valid negative binomial fits.)

## Per tool (adjusted for n_specs)
| | Sample files β (p) | Sample churn β (p) | Full files β (p) | Full churn β (p) |
|---|---|---|---|---|
| Spec Kit (n 1,186 / 1,431; repos 79 / 204) | 0.468 (0.008) | 0.688 (0.0001) | 0.396 (0.020) | 0.654 (0.0007) |
| OpenSpec (n 2,920 / 3,203; repos 135 / 295) | -0.040 (0.61) | -0.001 (0.99) | -0.071 (0.33) | -0.071 (0.47) |

Spec Kit's repo base grows from 79 to 204 repos in the full run, so the tool-level estimate is now better supported.

## Tool × length interaction
| | Sample (n = 4,106; 210 repos) | Full (n = 4,634; 495 repos) |
|---|---|---|
| files | 0.467 (p = 0.0136); IRR ratio 1.59 | 0.401 (p = 0.024); IRR ratio 1.49 |
| churn | 0.656 (p = 0.0015); IRR ratio 1.93 | 0.625 (p = 0.004); IRR ratio 1.87 |

## Shape of the change by spec-length quintile (mean files per PR; Q1 = shortest)
| | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| Sample: total | 13.1 | 19.7 | 28.4 | 30.7 | 54.7 |
| Full: total | 15.5 | 21.8 | 31.5 | 30.6 | 56.7 |
| Sample: modified / added share | 73% / 24% | | | | 53% / 35% |
| Full: modified / added share | 67% / 28% | | | | 51% / 38% |

Both runs show the same pattern: files rise with length (not strictly monotone: Q3 to Q4 is flat), and longer specs shift the mix from modified files toward added files.

## How to read these results
- **Adjustment matters.** `n_words` is summed over all specs linked to a PR, so it is mechanically related to `n_specs`. The adjusted model is a conditional sensitivity analysis, not a causal adjustment; the number of specs is itself positively associated with both outcomes.
- **Single-spec PRs:** `n_specs` is constant there, so that row is a subset analysis, not a model with an estimable `n_specs` control.
- **Subset p-values are not tests of differences.** A coefficient being significant in one subset and not in another does not show that the subsets differ; the samples also differ in size and composition.
- **The interaction is a difference in log-log slopes.** Do not describe it as Spec Kit "producing 49% more files or 87% more churn" in absolute terms. Predictions hold other covariates at their medians, and shaded bands are confidence intervals for the mean response, not prediction intervals for individual PRs.
- **Changed files measure implementation size or breadth.** A larger count is not evidence that extra files were unnecessary or that an agent exceeded its spec.
- **Quintile pattern:** mean files rise with spec length but not strictly in every component (modified files dip from Q3 to Q4 in both runs). These are per-PR averages, not shares of all changes.

## Figures
Fig. 1 Spearman heatmap (`rq1_spearman.png`); Fig. 2 model-predicted files and churn by spec length, per tool (`rq1_tool_interaction_plot.png`); Fig. 3 stacked bars of added / modified / removed files by quintile (`rq1_composition.png`). Sample versions are in `outputs/`, full-run versions in `outputs_full/`.

## Limitations
- Associations only; the number of specs per PR confounds length; other confounders are possible.
- PRs from one repository are correlated (top 10 repos = 27.8%); clustered SEs reduce but do not remove this.
- A PR touching several tools is assigned its most common spec tool (13 PRs). Only Spec Kit and OpenSpec have enough PRs for per-tool results.
- The sample is curated and star-selected, not random; the full dataset covers only the 581 repositories with spec-touching PRs, not all repositories.
- About 11% of spec rows in the sample could not be linked to spec text (specs deleted or reorganised before the snapshot); failures may be systematic.
- All analysed PRs are merged, so merge status is not a control.

Files (full run, `outputs_full/`): `rq1_spearman.csv/.png`, `rq1_primary_models.csv`, `rq1_sensitivity.csv`, `rq1_per_tool_models.csv`, `rq1_tool_interaction_plot.png`, `rq1_composition.csv/.png`. Sample-run files are in `outputs/`.
