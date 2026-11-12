# RQ2a Results: Nonlinearity and Implementation Breadth

**Project:** From Verbosity to Bloat: Mining Specification–Implementation Relationships
**Course:** CS520 Fall 2026 · MSR 2027 Mining Challenge (SpecMine)
**Dataset:** SpecMine v1.1, official 500-repository sample
**Analysis notebook:** `notebooks/02_rq2a_nonlinearity_breadth.ipynb`

## Research question

**RQ2a: Is the association between specification verbosity and the downstream code-change footprint nonlinear, and do longer specifications go with more changed files beyond the ones they reference?**

All results are observational associations, not causal effects. "Extra files" means **implementation breadth**, not scope creep: a file a spec does not name may still be needed (see §4).

## 1. Methods in brief

- **Population:** 4,298 code-touching PRs from 222 repositories, the same population as RQ1 (`pr_df`, `touches_code = 1`). Spec words are summed over each PR's linked specs.
- **Curve comparison:** `log(1 + y) ~ f(log words)` for `y` = code churn and code files changed, using four shapes: linear, quadratic, GAM spline (8 basis functions), and a piecewise-linear change-point (breakpoint grid-searched between the 10th and 90th percentiles). Every model uses the same Gaussian AIC, `n·log(RSS/n) + 2k`, where the GAM uses effective degrees of freedom and the breakpoint counts as a parameter. ΔAIC < −2 versus linear counts as support for curvature.
- **Samples:** (a) all PRs; (b) all PRs plus `log(n_specs)`, because RQ1 showed this control matters; (c) single-spec PRs; (d) Spec Kit and OpenSpec separately (with the control).
- **Uncertainty:** 200 repo-cluster bootstrap resamples give 95% CIs for the change-point location and both slopes.
- **Count-scale check:** a negative-binomial model with `log words` linear versus a natural cubic spline (df = 4), using RQ1's adjusted covariates (`log n_specs`, `log_stars`, tool), repo-clustered SEs, and a likelihood-ratio test.
- **Breadth:** compares the code files a spec names with the code files the PR changed (§3).

In a log-log fit, a slope of 1 means footprint grows in proportion to spec length. **A slope above 1 would mean disproportionately larger footprints for longer specs.**

## 2. Nonlinearity

**Table 1.** Curve comparison (ΔAIC versus linear; negative is better) and change-point estimates. Source: `outputs/rq2a_curve_fits.csv`.

| Outcome | Sample | PRs | ΔAIC quad | ΔAIC GAM | ΔAIC change-pt | R² lin → GAM | Change-point, words [95% CI] | Slope before [CI] | Slope after [CI] |
|---|---|---:|---:|---:|---:|---|---|---|---|
| Churn | all PRs | 4,298 | +1.5 | **−20.5** | −7.0 | 0.093 → 0.099 | 10,300 [502, 13,084] | 0.39 [0.24, 0.86] | 0.70 [0.19, 1.09] |
| Churn | + log n_specs | 4,298 | −3.5 | **−19.8** | −14.4 | 0.106 → 0.112 | 1,249 [459, 9,535] | 0.52 [0.22, 0.91] | 0.19 [0.02, 0.75] |
| Churn | single-spec | 2,007 | −32.3 | **−41.3** | −40.9 | 0.046 → 0.069 | 1,740 [751, 2,892] | 0.64 [0.42, 0.95] | −0.12 [−0.44, 0.14] |
| Churn | Spec Kit (+ ctrl) | 1,187 | −42.7 | **−52.1** | −42.8 | 0.093 → 0.137 | 3,166 | 0.98 | −0.31 |
| Churn | OpenSpec (+ ctrl) | 2,920 | +1.6 | **−17.8** | −4.2 | 0.180 → 0.186 | 7,237 | 0.13 | 0.38 |
| Files | all PRs | 4,298 | −24.6 | **−38.3** | −36.6 | 0.099 → 0.109 | 8,853 [426, 13,084] | 0.23 [−0.03, 0.30] | 0.59 [0.17, 0.92] |
| Files | + log n_specs | 4,298 | +1.9 | **−8.4** | +1.2 | 0.137 → 0.140 | 8,853 [447, 11,216] | 0.14 [−0.05, 0.29] | 0.25 [−0.01, 0.58] |
| Files | single-spec | 2,007 | −4.2 | **−20.2** | −13.5 | 0.028 → 0.041 | 2,371 [340, 4,354] | 0.27 [−0.14, 0.40] | −0.06 [−0.30, 0.35] |
| Files | Spec Kit (+ ctrl) | 1,187 | −11.6 | **−20.6** | −11.0 | 0.083 → 0.104 | 3,166 | 0.47 | −0.01 |
| Files | OpenSpec (+ ctrl) | 2,920 | −1.8 | **−10.5** | −4.9 | 0.252 → 0.256 | 7,237 | 0.03 | 0.20 |

Per-tool rows have no bootstrap; read them descriptively.

**Table 2.** Negative-binomial check (RQ1 covariates). Source: `outputs/rq2a_nb_spline.csv`.

| Outcome | β log words (linear) | p | ΔAIC spline vs linear | LR test p |
|---|---:|---:|---:|---:|
| Code churn | 0.214 (SE 0.114) | 0.060 | +3.2 | 0.67 |
| Code files | 0.089 (SE 0.082) | 0.279 | −0.7 | 0.094 |

These linear coefficients reproduce RQ1's adjusted estimates (0.225 and 0.094), which is a consistency check between the two notebooks.

**Figure 1.** `outputs/rq2a_nonlinear.png`: fitted curves on all code-touching PRs.

### Interpretation
1. **There is statistically detectable curvature, but it is small.** The GAM has the lowest AIC in every sample and outcome, but it adds at most about 0.04 R² over a straight line, and all models explain only 3–26% of variance. On the count scale with RQ1's covariates, a spline does not beat a linear term (LR p = 0.67 for churn, 0.094 for files).
2. **There is no evidence of disproportionate growth.** No slope before or after a change-point is credibly above 1. The largest upper CI bound is 1.09 (pooled churn), and only 6% of bootstrap draws put that slope above 1. Footprint grows **less than proportionally** with spec length.
3. **The shape depends on how words are aggregated.** In the pooled sample the curve *steepens* after roughly 9–10k words. Those PRs are mostly multi-spec PRs whose summed word counts are large. Once the number of specs is held fixed, or only single-spec PRs are used, the curve *flattens*: churn rises up to about 1.2k–1.7k words and then levels off (single-spec slope after the change-point −0.12 [−0.44, 0.14]). The apparent acceleration is therefore associated with PRs that touch many specs, not with any single spec being long.
4. **The change-point location is imprecise.** Pooled-sample CIs span roughly 450 to 13,000 words, so no particular word threshold should be reported as a "tipping point". Single-spec estimates are tighter (about 750–2,900 words for churn).
5. **Tool families differ** (descriptive, consistent with RQ1's interaction result). Spec Kit shows a steep rise and then saturation (churn slope 0.98 → −0.31 at about 3.2k words). OpenSpec is nearly flat at first and rises mildly later (0.13 → 0.38).

## 3. Implementation breadth

### Measurement
- **References:**
  - OpenSpec: `openspec_code_refs`, which are file paths named in `tasks.md`. They are attached to a PR when the PR touches any file in the same `openspec/changes/<name>/` folder, after normalising the archive prefix. The path resolved against the repo tree (`resolved_path`, 73% of refs) is used, falling back to the raw path.
  - Other tools: `spec_links` with `rel = 'code'`.
  - Only references that look like a code file are kept (98%).
- **Changed files:** code files not matching `GEN_RE`, as in RQ1.
- **Matching:** a reference matches a changed file by exact path; failing that, by path suffix (`pages/approvals.go` matches `internal/cli/cockpit/pages/approvals.go`); failing that, by bare filename. Suffix and filename matches count only when exactly one changed file qualifies.
- **Why the matching changed:** the earlier draft used exact paths only. That under-counted hits because task lists often give partial paths: only 34% of references matched exactly, against 64% by suffix. The strict exact-only version is kept as a sensitivity check.
- **Measures:**
  - `hit_rate`: share of referenced files the PR changed.
  - `extra_files`: changed code files no reference matches.
  - `extra_share`: `extra_files` divided by the number of changed code files.

### Coverage
**1,854 PRs (43.1% of code-touching PRs, 129 repositories) have measurable references, and 99.3% of them are OpenSpec.** 63% of OpenSpec code-touching PRs are measurable, against 13 of 1,187 Spec Kit PRs (1.1%) and none from other tools. **Breadth results therefore describe OpenSpec only.**

**Table 3.** Breadth summary. Source: `outputs/rq2a_breadth_summary.csv`.

| Sample | PRs | Median refs | Median changed | Mean / median hit rate | Hit none | Median extra files | Median extra share |
|---|---:|---:|---:|---|---:|---:|---:|
| All measurable | 1,854 | 5 | 11 | 0.78 / 0.94 | 5.2% | 5 | 0.55 |
| Excl. archive-move PRs | 1,484 | 5 | 11.5 | 0.79 / 0.96 | 4.9% | 6 | 0.56 |
| Single-spec PRs | 299 | 4 | 7 | 0.79 / 1.00 | 6.7% | 4 | 0.57 |
| Strict exact matching (all) | 1,854 | 5 | 11 | median 0.81 | | 6 | |

- PRs usually change most of the files their task list names: the median PR changes 94% of them.
- Yet **about half the changed code files are not named in the spec** (median extra share 0.55).
- The results are stable when archive-move PRs are excluded, when only single-spec PRs are used, and when matching is exact-only.

### Relation to spec length
**Table 4.** Breadth by spec-length quintile. Source: `outputs/rq2a_breadth_by_length.csv`; Figure 2: `outputs/rq2a_breadth_by_length.png`.

| Quintile | Median words | Median refs | Median changed | Median extra files | Mean extra share | Mean hit rate |
|---|---:|---:|---:|---:|---:|---:|
| Q1 | 565 | 3 | 6 | 3 | 0.49 | 0.85 |
| Q2 | 1,310 | 4 | 8 | 4 | 0.50 | 0.78 |
| Q3 | 2,486 | 5 | 10 | 5 | 0.51 | 0.78 |
| Q4 | 4,473 | 6 | 12 | 6 | 0.52 | 0.77 |
| Q5 | 12,858 | 14 | 29 | 16 | 0.60 | 0.72 |

**Table 5.** Adjusted models (repo-clustered SEs, n = 1,854). Source: `outputs/rq2a_breadth_models.csv`.

| Model | log words β [95% CI], p | log(1 + n_ref) β, p | log n_specs β, p |
|---|---|---|---|
| NB: extra files | 0.046 [−0.27, 0.36], p = 0.77 | 0.454, p < 0.001 | 0.339, p = 0.062 |
| Fractional logit: extra share | −0.031 [−0.19, 0.13], p = 0.71 | −0.280, p < 0.001 | 0.420, p < 0.001 |
| Fractional logit: hit rate | −0.020 [−0.21, 0.17], p = 0.84 | −0.401, p < 0.001 | −0.014, p = 0.93 |

### Interpretation
6. **Unadjusted, longer specs go with more extra files** (Spearman ρ = 0.31; median 3 in Q1 against 16 in Q5), a slightly higher extra share (0.49 → 0.60) and a lower hit rate (0.85 → 0.72).
7. **This association is explained by how many files the spec names and how many specs the PR touches.** With `n_ref` and `n_specs` held fixed, spec length is not associated with extra files (p = 0.77), extra share (p = 0.71) or hit rate (p = 0.84). Longer task lists name more files and come with larger PRs. Unmatched files grow with them.
8. **PRs touching more specs have a larger unreferenced share** (β = 0.42, p < 0.001). This matches the nonlinearity result, where the multi-spec aggregation drives the pooled pattern.
9. **The extra-file curve is concave on the log scale.** Controlling for `n_ref`, the GAM is again preferred (ΔAIC −47.9). The slope rises from 0.11 to 0.70 after about 6.7k words, and that slope's CI is [0.32, 0.97], below 1, so there is no disproportionate growth here either. The change-point location is again imprecise (586–11,826 words). Source: `outputs/rq2a_breadth_curve.csv`.

## 4. Manual validation (not performed)

The project plan (Risk 2) called for checking a stratified sample of extra files by hand, to see whether they were necessary for the spec'd change. **This validation was not carried out**, so the breadth results are not validated.

- **What was prepared:**
  - A stratified sample of 55 PRs and 374 extra files (`outputs/manual_validation_sample.csv`, `outputs/manual_validation_files.csv`).
  - A labelling guide (`docs/rq2a_labelling_guide.md`).
  - A labelling app (`scripts/rq2a_label_server.py`).
  - An agreement and summary cell in notebook 02, §10.
- **What it means for interpretation:**
  - `extra_files` and `extra_share` are reported strictly as **implementation breadth**: changed code files that the spec's task list did not name.
  - We make **no claim** about how many extra files were unnecessary, i.e. scope creep. Task lists rarely name every file a change needs, such as tests, call sites, shared types and configuration. The roughly 55% unreferenced share is therefore an upper bound on unplanned work, not an estimate of it.
- **Future work:** the sample, guide and tooling are in the repository, so the validation can be run later without changes. The design calls for two independent labellers on 20 PRs (140 files) to measure agreement with Cohen's κ.

## 5. Main findings (draft for the paper)
1. The verbosity–footprint association has detectable but small curvature. Linear models are adequate approximations, and the count-scale spline check is not significant.
2. There is no evidence that longer specs are associated with disproportionately larger footprints: post-change-point slopes are below 1 in every analysis.
3. The pooled "steepening" after about 10k words reflects PRs that touch many specs. Per spec, or holding the number of specs fixed, the footprint levels off beyond roughly 1–2k words.
4. Tool families differ in shape: Spec Kit saturates, OpenSpec rises mildly.
5. Breadth can only be measured for OpenSpec task lists. These PRs implement most named files (median hit rate 0.94), but about half the changed code files are not named.
6. Longer specs have more extra files only because they name more files and span more specs. Spec length itself is not associated with breadth once those are held fixed.
7. Extra files are a measure of breadth only. Without the manual validation (§4), we cannot say how many were unnecessary, so the results do not show scope creep.

## 6. Limitations
- **Observational design:** spec length may proxy for task complexity, so these are associations only.
- **No manual validation of extra files:** the planned check of whether extra files were necessary was not performed (§4). Extra files measure breadth, not unnecessary scope, and part of the unreferenced share is expected to be necessary work (tests, wiring, shared types) that task lists don't name.
- **Breadth coverage:** results describe OpenSpec PRs with task-list file references (43% of code-touching PRs), not specs in general.
- **Reference attachment:** a change folder's task list is attached to every PR touching that folder. Multi-PR changes therefore lower `hit_rate` for early PRs, because files are implemented later.
- **Matching:** suffix and filename matching can still mis-assign same-named files. Only unique matches are counted, and the strict exact-only results agree qualitatively.
- **Aggregation:** words are summed over a PR's specs. Single-spec and `n_specs`-controlled results are the cleaner per-spec evidence.
- **Imprecise change-points:** report the CI, not a threshold.
- **Model fit:** R² is low (≤ 0.26). Most footprint variation is unrelated to spec length.
- **Sample:** the 500-repo curated sample. Rerun on the full dataset before final claims.
