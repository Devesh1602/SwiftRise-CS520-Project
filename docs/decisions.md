# Decisions log

One line per decision (date, who, what, why). Reviewers will ask for these.
"Sample" = SpecMine's official 500-repo sample (prototype / mid-project run, `outputs/`). "Full" = the full dataset (final run, `outputs_full/`).

| Date | Who | Decision | Reason |
| ---- | --- | -------- | ------ |
| 2026-12-06 | Nia | Dataset: SpecMine version 1.0 (released Aug 26, 2026; July 2026 snapshot), Zenodo version DOI 10.5281/zenodo.22102780 (all-versions DOI 10.5281/zenodo.22102779 resolves to the latest); tables read from Hugging Face `ShyAgarwal/specmine` via DuckDB, spec text from the Zenodo `specmine.zip` (`specs.jsonl.gz`) | reproducible without bulk-downloading everything; spec text is not in the Parquet mirror |
|  | Nia | "Code file" = `is_code` AND path not matching `GEN_RE` (config.py) | lockfiles/vendored dirs inflate churn |
|  | Gargi | Word analysis: min 30 specs and 10 repos per word; drop words in >=90% of one tool's specs | avoid single-repo artifacts and template boilerplate (carried unchanged from sample to full) |
|  | Devesh | RQ1 primary models: negative binomial regression of `n_code_files` and `code_churn` on log(words), log(1+stars) and tool, with repo-clustered SEs; both a baseline and a model adjusted for log(1+n_specs) are reported | outcomes are overdispersed counts; PRs within a repo are not independent; the number of specs per PR is a major confounder of spec length |
|  | Devesh | RQ1 sensitivity set: stable specs only, drop top 1% churn, single-spec PRs, exclude archive moves, fully linked specs only, exclude top 5 repos; all rows reported, none selected | show the adjusted result is not driven by one subset; fixed in advance, not chosen after seeing results |
|  | Devesh | RQ1 per-tool models and tool × length interaction limited to Spec Kit and OpenSpec; a PR touching several tools is assigned its most common tool (13 PRs) | other tools have too few PRs for stable estimates |
|  | Devesh | RQ1 change shape: spec-length quintiles with mean added/modified/removed files; Spearman correlations for size and style features | descriptive view of how the mix of changes shifts with spec length, without model assumptions |
| 2026-11-10 | Gargi | Exclude tokens made only of digits from word analysis | numbered identifiers (e.g. 024, 025) ranked as words but are not semantic vocabulary |
| 2026-11-12 | Omkar | RQ2a curve comparison: all models use the same Gaussian AIC n·log(RSS/n)+2k (GAM: effective d.o.f.; change-point counts the breakpoint) | statsmodels and pygam report AIC on different scales; the draft compared them directly |
| 2026-11-12 | Omkar | RQ2a: fit curves on all PRs, with log(n_specs) control, on single-spec PRs, and per tool; change-point CIs from 200 repo-cluster bootstrap resamples | RQ1 showed the n_specs control changes the verbosity effect; PRs within a repo are not independent |
| 2026-11-12 | Omkar | RQ2a NB check: dispersion from full-ML fit (BFGS, Nelder-Mead fallback), then fixed-alpha NB GLMs for linear vs spline; covariates as in RQ1 adjusted model | statsmodels' Newton method returned NaN while reporting convergence; fixed alpha makes the LR test well defined |
| 2026-11-12 | Omkar | Breadth references: OpenSpec = `openspec_code_refs` (resolved_path, else code_path) attached via the PR's change folder; other tools = `spec_links` rel='code'; code-file-like refs only | resolved paths raise exact matches from 32% to 51%; `spec_links` has almost no non-OpenSpec code refs (full data: 1,715 for all Spec Kit specs vs about 1.2M for OpenSpec) |
| 2026-11-12 | Omkar | Breadth matching: exact path, else unique path-suffix match, else unique bare-filename match; exact-only kept as sensitivity | task lists often give partial paths; uniqueness stops `mod.rs`-style names absorbing many files |
| 2026-12-06 | Devesh | Full run: `fit_count_model` uses centred predictors, Poisson start values, BFGS, a validity check (converged, finite, 0 < alpha < 50) and a Poisson fallback | four sensitivity NB fits diverged (NaN SEs, absurd coefficients); coefficients are comparable to the sample run because centring only moves the intercept |
| 2026-12-06 | Gargi | Full run: RQ2b adds a split-half-by-repo stability check (200 splits) and a sample-vs-unseen-PR check | the sample's top words may be noise; the checks show the pattern replicates but individual words are unstable |
| 2026-12-06 | Omkar | RQ2a is reported as an OpenSpec result; no claim about other tools | the link table names code files almost only for OpenSpec |
| 2026-12-06 | Nia | Results docs report sample vs full side by side and state that the sample is largely contained in the full data | the comparison shows how stable the prototype was; it is not an independent replication |
|  | Gargi | Word analysis default: single-spec PRs with stable spec text, fully linked, excluding archive moves | PR outcome cannot be split cleanly over several specs; stored spec text is last-commit |
|  | Nia | Spec→code link = co-change in same PR (dataset heuristic) | limitation: specs implemented in later PRs are invisible |
| 2026-12-06 | Nia | Privacy: the local DuckDB contains commit author names/logins; it is git-ignored and never exported | MSR prohibits personal data in submissions |

## Facts about the data (full run unless stated)
- `pr_files` stores a PR once per tool, so it is de-duplicated on (repo, PR, file) before analysis.
- 5,992 PR-tool rows, 5,979 distinct PRs, 5,971 analysed, 581 repos; 4,878 PRs (544 repos) change code. Sample: 5,316 PRs, 229 repos, 4,298 code-touching (222 repos).
- Spec linking uses an archive-normalised path. Rows that cannot be linked (about 11% in the sample) are probably specs deleted or reorganised before the snapshot: a missing-not-at-random limitation.
- All analysed PRs are merged (`is_merged` = 1), so merge status is not a control.
- The word-analysis set is single-spec, stable, fully linked, and excludes archive moves (sample: 1,323 PRs / 159 repos; full: 1,595 PRs / 331 repos; 1,321 shared).
- Tool-level claims are limited to Spec Kit and OpenSpec (other tools have too few PRs).
- Repository concentration: the top 10 repos supply 27.8% of code-touching PRs (sample: 31.5%); clustered SEs and bootstrap are used throughout.

