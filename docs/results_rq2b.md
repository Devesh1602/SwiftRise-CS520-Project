# RQ2b Results: Specification Words and Code Changes

**Project:** From Verbosity to Bloat: Mining Specification-Implementation Relationships  
**Course:** CS520 Fall 2026 - MSR 2027 Mining Challenge (SpecMine)  
**Dataset:** SpecMine 500-repository GitHub sample. The sample README identifies v1.0 (July 2026), while its data dictionary says v1.1; confirm the version with the team before final submission. DOI: 10.5281/zenodo.22102779.  
**Analysis notebook:** `notebooks/03_rq2b_word_analysis.ipynb`

## Research question

**RQ2b: Which words in a specification are associated with larger or smaller code changes?**

The analysis links specification terms to code outcomes in the same pull request (PR). The results are observational associations, not causal effects.

## Analysis population and method

The default analysis includes code-changing PRs with exactly one linked specification, stable specification text, complete spec-text links, and no mostly-renamed archive move. This yields **1,323 PR/spec units across 159 repositories**: 904 Spec Kit, 355 OpenSpec, and 64 from other tools. The data are dominated by Spec Kit and OpenSpec; results should not be generalized to all tools or repositories.

The tokenizer removes fenced code, common stop words, and tokens made only of digits. The numeric-token exclusion was added after numbered identifiers such as `024` and `025` appeared among the strongest initial results. After the vocabulary filters (at least 30 specs and 10 repositories per term; remove terms appearing in at least 90% of a tool's specs), the analysis contains **2,620 terms**; 116 terms were removed as tool-level boilerplate. The token cache contains more terms than the analysis vocabulary because filtering occurs when it is loaded.

For each word, the main analysis compares the adjusted outcomes for specs that contain it with specs that do not. Outcomes are `log(1 + code_churn)` and `log(1 + n_code_files)`. The adjustment model accounts for log spec length (including a squared term), tool, and repository stars. The reported `lift` is a difference in adjusted log-outcome residuals; it is **not** a raw number of lines or files. P-values are adjusted across words using the Benjamini-Hochberg procedure; report `q` values.

## Main word associations

Several words are associated with higher-than-expected code churn after the length/tool/stars adjustment:

| Word | Specs containing word | Adjusted lift on churn | FDR-adjusted q |
|---|---:|---:|---:|
| `rollback` | 42 | 1.023 | 0.0172 |
| `crud` | 34 | 1.018 | <0.001 |
| `rpc` | 41 | 1.006 | <0.001 |
| `versioned` | 34 | 0.929 | 0.0098 |
| `canvas` | 34 | 0.843 | 0.0030 |

Terms associated with lower-than-expected churn include `prose` (lift -1.314, q = 0.0013), `changelog` (-1.127, q = 0.0016), and `taxonomy` (-0.994, q = 0.0155). These are word-level patterns in this sample, not evidence that the words themselves change implementation size.

For number of code files, the strongest positive examples include `rollback` (lift 0.805, q = 0.0203), `utilities` (0.796, q < 0.001), and `rpc` (0.667, q = 0.0057). See the complete output tables for all eligible terms.

## Robustness and additional checks

The elastic-net model jointly considered the 3,000 most frequent eligible terms to account for correlated vocabulary. Cross-validation selected alpha = 0.001618 and l1 ratio = 0.5; 786 terms had nonzero coefficients. Examples among the highest positive coefficients include `selected`, `canvas`, `rollback`, and `rpc`. This is a multivariate prediction check, not a causal model.

A repository-clustered bootstrap resampled repositories for the 15 highest positive adjusted-churn terms. In the clean full run, **all 15 of 15** had intervals entirely above zero. The bootstrap cell uses the seeded notebook generator; rerun the notebook from the beginning for reproducible intervals.

The implementation-word share and intent-word share have modest positive Spearman correlations with adjusted churn residuals (0.159 and 0.111, respectively). In the descriptive verb check, modified files make up the largest share for every displayed verb; for example, `fix` is associated with a file mix that is 25.2% added, 72.5% modified, and 2.3% removed. These percentages describe co-changing files and are not tests that a verb predicts file composition.

Raw spec word count has a Spearman correlation of 0.411 with raw log churn; the number of unique retained vocabulary terms has a correlation of 0.365. These are descriptive correlations and do not establish that verbosity causes larger changes.

The extension heatmap compares the prevalence of the 12 most common changed-code extensions when selected words occur against each extension's baseline prevalence. It is exploratory; it does not establish that a word directs implementation into a file type.

## Figures and output files

- `outputs/rq2b_word_lift_code_churn.csv`: complete adjusted word results for code churn, including lift, p, and q.
- `outputs/rq2b_word_lift_n_code_files.csv`: complete adjusted word results for number of code files.
- `outputs/rq2b_word_lift_top_bootstrap.csv`: top adjusted-churn words with repository-bootstrap intervals and robustness flags.
- `outputs/rq2b_word_totals.csv`: frequency-driven total and mean churn by word; use as a comparison, not the primary ranking.
- `outputs/rq2b_word_extension_heatmap.png`: exploratory word-to-extension figure.
- `outputs/rq2b_word_change.parquet` and `outputs/rq2b_spec_tokens.parquet`: local analysis datasets/caches; large intermediate files, not presentation figures or git deliverables.

## Limitations and interpretation cautions

- **Same-PR co-change:** the dataset links specs to files changed in the same PR. It can miss implementation that happens in later PRs and cannot establish that the code implements the spec.
- **Observational design:** words can proxy for task type, complexity, templates, or repository practices. Do not say that words cause larger or smaller code changes.
- **Restricted sample:** the single-spec, stable, fully linked sample is useful for interpretable word comparisons, but it does not represent every spec or repository in SpecMine.
- **Repository dependence:** the bootstrap addresses clustering for the top 15 churn terms; it does not remove all repository-level confounding.
- **Vocabulary choices:** minimum support, boilerplate removal, tokenization, and numeric-token exclusion affect which terms can be tested. Keep those rules visible in any presentation.
- **Dataset version:** resolve the v1.0/v1.1 disagreement in the sample documentation before final citation.

## Main takeaway

In this PR-linked sample, some specification terms are associated with larger or smaller code changes after adjusting for spec length, tool, and stars. Several leading positive associations also remain positive under repository resampling. These findings are exploratory associations from a selected sample, not causal effects or evidence of scope creep.
