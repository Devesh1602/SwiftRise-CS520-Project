# RQ1 Results: Specification Verbosity and Implementation Size

**Project:** From Verbosity to Bloat: Mining Specification–Implementation Relationships  
**Course:** CS520 Fall 2026 · MSR 2027 Mining Challenge (SpecMine)  
**Dataset:** SpecMine v1.1, official 500-repository sample  
**Analysis notebook:** `notebooks/01_rq1_spec_vs_code_changes.ipynb`

## Research question

**RQ1: How is specification verbosity associated with the size of downstream code changes?**

This analysis examines PR-level associations between specification length and two implementation-size outcomes: the number of code files changed (`n_code_files`) and code churn (`code_add + code_del`). These are observational associations, not causal effects.

## 1. Analysis population and descriptive profile

The extracted PR-level dataset contains **5,316 PRs across 229 repositories**. Of these, **4,298 PRs touch code**, spanning **222 repositories**. The primary RQ1 models use this code-touching population.

| Measure | Mean | Median | Maximum |
|---|---:|---:|---:|
| Specification words per PR (`n_words`) | 5,606.70 | 2,046 | 350,831 |
| Specifications per PR (`n_specs`) | 4.61 | 2 | 609 |
| Code files changed (`n_code_files`) | 31.33 | 11 | 2,742 |
| Lines added (`code_add`) | 2,271.46 | 606 | 252,121 |
| Lines deleted (`code_del`) | 947.47 | 38 | 562,832 |
| Code churn (`code_churn`) | 3,218.93 | 735 | 570,460 |

The distributions are highly right-skewed. The variance of both count outcomes substantially exceeds their means (`n_code_files`: variance 13,098 versus mean 31.33; `code_churn`: variance 271,056,664 versus mean 3,218.93). This overdispersion motivates negative-binomial count models. The top 10 repositories contribute approximately **31.5%** of code-touching PRs, so models use repository-clustered standard errors. The sample is curated and star-selected, not representative of all repositories.

## 2. Correlation analysis

Spearman rank correlations show modest positive associations between specification features and implementation-size outcomes.

| Specification feature | Code files changed | Code churn | Lines added | Lines deleted |
|---|---:|---:|---:|---:|
| Word count (`n_words`) | 0.275 | 0.278 | 0.274 | 0.214 |
| Lines (`n_lines`) | 0.290 | 0.293 | 0.289 | 0.216 |
| Headings (`n_headings`) | 0.246 | 0.241 | 0.238 | 0.207 |
| List items (`n_list_items`) | 0.312 | 0.314 | 0.312 | 0.234 |
| Code fences (`n_code_fences`) | 0.044 | 0.059 | 0.057 | 0.018 |
| Checkboxes (`n_checkboxes`) | 0.056 | 0.067 | 0.062 | 0.003 |
| “Shall” occurrences (`n_shall`) | 0.077 | 0.066 | 0.066 | 0.097 |

List-item count has the strongest correlations in this set (ρ = 0.312 with files changed and ρ = 0.314 with churn). Code fences and checkboxes have very weak correlations. These are bivariate rank associations and do not account for PR or repository characteristics.

**Figure 1.** Spearman correlation heatmap of specification features and implementation outcomes.  
*Insert the saved heatmap from `outputs/`.*

## 3. Negative-binomial regression: overall association

Negative-binomial models were fitted to 4,298 code-touching PRs from 222 repositories. The predictor is log specification word count.

| Outcome | Model | β for `log_words` | Clustered SE | p-value | IRR | Approx. change for 1% longer spec |
|---|---|---:|---:|---:|---:|---:|
| Code files changed | Baseline | 0.3996 | 0.0529 | <0.001 | 1.4912 | +0.3984% |
| Code files changed | Adjusted for `log_n_specs` | 0.0937 | 0.0904 | 0.3002 | 1.0982 | +0.0933% |
| Code churn | Baseline | 0.4897 | 0.0640 | <0.001 | 1.6318 | +0.4885% |
| Code churn | Adjusted for `log_n_specs` | 0.2246 | 0.1215 | 0.0645 | 1.2519 | +0.2238% |

The unadjusted models show positive associations between specification length and both outcomes. After controlling for the number of specifications per PR, the coefficients become smaller and are not statistically significant at the 0.05 level (files p = 0.3002; churn p = 0.0645).

This attenuation matters because `n_words` is summed across all specifications associated with a PR and is mechanically related to `n_specs`. The adjusted model is best interpreted as a conditional/sensitivity analysis, not a causal adjustment. The number of specifications itself is positively associated with both outcomes in the adjusted models.

## 4. Sensitivity analyses

The sensitivity analysis evaluates whether the adjusted association is stable across alternative subsets. Values below are the `log_words` coefficients from the corresponding models.

| Sample / sensitivity | N PRs | Repositories | Files β (SE) | Files p | Churn β (SE) | Churn p |
|---|---:|---:|---:|---:|---:|---:|
| Primary adjusted model | 4,298 | 222 | 0.0937 (0.0904) | 0.3002 | 0.2246 (0.1215) | 0.0645 |
| Stable specifications only | 2,516 | 213 | 0.3942 (0.0992) | 0.0001 | 0.5864 (0.1167) | <0.001 |
| Drop top 1% of churn | 4,255 | 220 | 0.0743 (0.0795) | 0.3499 | 0.1592 (0.0832) | 0.0556 |
| Single-specification PRs | 2,007 | 188 | 0.2396 (0.1219) | 0.0492 | 0.3619 (0.1627) | 0.0261 |
| Exclude archive moves | 3,849 | 221 | 0.1286 (0.0843) | 0.1272 | 0.2743 (0.1091) | 0.0119 |
| Fully linked specifications | 3,420 | 218 | 0.1387 (0.0972) | 0.1538 | 0.3324 (0.1208) | 0.0059 |
| Exclude top five repositories | 3,407 | 217 | 0.1204 (0.0664) | 0.0696 | 0.2991 (0.0956) | 0.0018 |

The coefficient remains positive in every listed subset, but magnitude and significance vary. Churn is statistically significant in the single-specification, archive-move-excluded, fully linked, and top-five-repositories-excluded subsets; file-count results are less consistent. The stable-specification subset has larger positive coefficients for both outcomes.

Differences in p-values across subsets do not, by themselves, establish statistically significant differences between coefficients. The samples also differ in composition and size. For single-specification PRs, `n_specs` is constant and cannot be estimated as a control; this row is a single-specification sensitivity analysis, not an adjusted model with an estimable `n_specs` coefficient.

## 5. Tool-specific models and interaction analysis

Only **Spec Kit** and **OpenSpec** have sufficient observations for tool-specific analysis.

| Tool | N PRs | Repositories | Outcome | β for `log_words` | SE | p-value | IRR |
|---|---:|---:|---|---:|---:|---:|---:|
| Spec Kit | 1,187 | 79 | Code files changed | 0.4674 | 0.1769 | 0.0082 | 1.5958 |
| Spec Kit | 1,187 | 79 | Code churn | 0.6886 | 0.1775 | 0.0001 | 1.9910 |
| OpenSpec | 2,920 | 135 | Code files changed | -0.0397 | 0.0783 | 0.6120 | 0.9611 |
| OpenSpec | 2,920 | 135 | Code churn | -0.0012 | 0.1100 | 0.9911 | 0.9988 |

Pooled models with a `log_words × tool` interaction formally test whether the verbosity association differs by tool. The interaction sample contains **4,107 PRs across 210 repositories** (2,920 OpenSpec and 1,187 Spec Kit).

| Outcome | Spec Kit × `log_words` interaction β | Clustered SE | p-value | 95% CI |
|---|---:|---:|---:|---:|
| Code files changed | 0.4654 | 0.1885 | 0.0136 | [0.0959, 0.8349] |
| Code churn | 0.6548 | 0.2059 | 0.0015 | [0.2512, 1.0583] |

Both interaction terms are positive and statistically significant. This indicates that the association between specification length and implementation size differs between Spec Kit and OpenSpec in this sample. The interaction is a difference in log-log slopes; it must not be described as Spec Kit producing 59% more files or 92% more churn in absolute terms.

**Figure 2.** Model-predicted code files changed and code churn by specification length, with separate curves for OpenSpec and Spec Kit. Predictions hold other model covariates at their median values; shaded bands show 95% confidence intervals.  
*Insert `outputs/rq1_tool_interaction_plot.png`.*

Tool-specific results are observational. Tool choice may be associated with repository, task, team, or project characteristics not fully captured by the model.

## 6. File composition by specification-length quintile

The descriptive analysis compares mean added, modified, and removed code files per PR across specification-word-count quintiles.

| Word-count quintile | Added files / PR | Modified files / PR | Removed files / PR | Total files / PR |
|---|---:|---:|---:|---:|
| Q1 (shortest) | 3.11 | 9.59 | 0.37 | 13.07 |
| Q2 | 5.45 | 12.82 | 1.40 | 19.67 |
| Q3 | 7.87 | 19.49 | 1.07 | 28.43 |
| Q4 | 9.86 | 17.84 | 2.95 | 30.65 |
| Q5 (longest) | 19.18 | 28.88 | 6.59 | 54.65 |

PRs in Q5 changed an average of **54.65 code files**, compared with **13.07** in Q1 (about 4.18 times as many). Modified files are the largest component in every quintile. The pattern generally increases, but is not strictly monotonic for every component: mean modified files decline from Q3 to Q4.

These are descriptive per-PR averages, not percentages of all file changes, and they do not establish that verbosity causes a larger footprint.

**Figure 3.** Added, modified, and removed code files by specification-length quintile.  
*Insert the saved stacked-bar chart from `outputs/`.*

## 7. Main findings

1. Specification word count and structural features have modest positive Spearman associations with implementation size; list-item count has the strongest correlation among the examined features.
2. In unadjusted negative-binomial models, longer specifications are positively associated with both the number of code files changed and code churn.
3. Controlling for the number of specifications per PR substantially attenuates the overall verbosity coefficients; neither adjusted primary coefficient reaches the 0.05 significance threshold.
4. Sensitivity analyses retain positive coefficients, but effect sizes and significance vary. Churn is more consistently associated with verbosity than file count in several restricted samples.
5. Tool interaction models show statistically significant differences between Spec Kit and OpenSpec in the verbosity slopes for both code files changed and code churn.
6. The longest specification-length quintile has a substantially larger descriptive implementation footprint than the shortest quintile; modified files are the largest component in every quintile.
7. Overall, evidence supports an association between specification verbosity and implementation size, but the strength of that association depends on the number of specifications per PR, sample restrictions, and tool family.

## 8. Limitations and interpretation cautions

- **Observational design:** specification length may proxy for task complexity, project size, or other unobserved factors. No causal conclusion is warranted.
- **Curated sample:** the 500-repository sample is not a random or representative sample of all repositories.
- **Repository clustering:** clustered standard errors address within-repository dependence in the fitted models, but do not remove all confounding.
- **Specification aggregation:** `n_words` is aggregated across the specifications linked to a PR and is related to `n_specs`. The attenuation after adding `n_specs` is important.
- **Traceability and coverage:** approximately 11% of specification rows could not be linked to specification text in the snapshot. Link failures may be systematic, for example when specifications were deleted or reorganized.
- **Tool coverage:** per-tool conclusions are limited to Spec Kit and OpenSpec because other tools have too few observations for stable separate estimates.
- **No scope-creep inference:** a larger number of changed files is an implementation-size/breadth observation, not evidence that additional files were unnecessary or that an agent exceeded its specification.
- **Confidence bands:** the shaded regions in the interaction figure are confidence intervals for the estimated mean response, not prediction intervals for individual PRs.

## 9. Reproducibility checks before submission

- Confirm that saved figures in `outputs/` match the final notebook run and update figure paths above if filenames differ.
- Confirm the single-specification sensitivity row is labelled as a subset model where `n_specs` is constant, not as a model estimating an `n_specs` adjustment.
- Preserve repository-clustered standard errors and report sample sizes and repository counts alongside estimates.
- Use “associated with”; avoid causal wording such as “causes,” “leads to,” or “produces.”
- This report summarizes the current 500-repository sample analysis. If the team later switches to the full SpecMine dataset, rerun the analysis and distinguish full-dataset results from these sample-development results.
