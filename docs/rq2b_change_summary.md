# RQ2b Change Summary

**Date:** 2026-11-10  
**Scope:** RQ2b word-level specification analysis in `notebooks/03_rq2b_word_analysis.ipynb`

## Code and analysis changes

- Fixed the formula namespace collision: the config dictionary no longer uses the name `C`, and the model treats the string-valued `tool` field as categorical without explicitly calling Patsy's `C()` helper.
- Fixed the extension heatmap calculation by converting the sparse matrix product to a dense array before adding the smoothing value.
- Fixed the elastic-net coefficient display so both positive and negative word lists include their word labels with the installed pandas version.
- Excluded tokens made only of digits after numbered labels such as `024` and `025` appeared as significant results. This decision is recorded in `docs/decisions.md`.
- Standardized RQ2b output paths with an `rq2b_` prefix.

## File inventory

### Modified project files

| File | Change |
|---|---|
| `notebooks/03_rq2b_word_analysis.ipynb` | Runtime fixes, numeric-token filter, and RQ2b-prefixed output paths. |
| `docs/decisions.md` | Logged the numeric-only token exclusion. |
| `docs/results_rq2b.md` | Summarized the analysis, final results, limitations, and output references. |

### New presentation and report outputs

| File | Purpose |
|---|---|
| `outputs/rq2b_word_lift_code_churn.csv` | Adjusted word associations with code churn. |
| `outputs/rq2b_word_lift_n_code_files.csv` | Adjusted word associations with number of code files changed. |
| `outputs/rq2b_word_lift_top_bootstrap.csv` | Repository-bootstrap intervals and robustness flags for top churn terms. |
| `outputs/rq2b_word_totals.csv` | Frequency-driven total and mean churn by word; secondary to adjusted lift. |
| `outputs/rq2b_word_extension_heatmap.png` | Exploratory association between words and changed-code file extensions. |

### Local intermediate files

| File | Purpose |
|---|---|
| `outputs/rq2b_spec_tokens.parquet` | Cached token counts by spec. |
| `outputs/rq2b_word_change.parquet` | Long-form word-to-PR-outcome dataset. |

The Parquet files are machine-local intermediate data and should not be committed. The renamed files replace the old generic names (`spec_tokens.parquet`, `word_change.parquet`, and the unprefixed word CSVs).

## Notebook 00 status

`notebooks/00_setup_and_extract.ipynb` was not changed in source. Configuring it for execution temporarily updated its kernel metadata; that metadata has been restored to the original committed values. Its final worktree diff is empty. The extraction itself produced local data and database outputs, but no notebook-code edit was made.

## Final run and validation

Notebook 03 was run through its export cell after the fixes. The default filters produced **1,323 PR/spec units from 159 repositories**. Tokenization yielded **18,284 distinct terms**, and the vocabulary filters retained **2,620 terms** after removing **116 tool-level boilerplate terms**. The clean full run completed all code cells and wrote the files listed above. Its repository bootstrap intervals were above zero for all 15 displayed top churn terms.

## Remaining confirmation

The downloaded sample README labels the data v1.0, while its data dictionary says v1.1. Confirm the dataset version with the team before final citation or submission.
