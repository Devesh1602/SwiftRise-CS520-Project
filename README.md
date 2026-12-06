# From Verbosity to Bloat: Mining Specification → Implementation Relationships

**SwiftRise** · CS520 Fall 2026 · MSR 2027 Mining Challenge (SpecMine)
Devesh Singh · Gargi Rane · Nia Sanjeev · Omkar Phadke

Spec-driven development (SDD) tools such as **OpenSpec** and **Spec Kit** ask developers to write a specification before an AI coding agent writes the code. We use the **SpecMine** dataset to ask whether longer, more detailed specifications are associated with bigger code changes ("verbosity" vs "bloat"). Everything here is an **association, not a causal effect**.

## Research questions and headline findings

We first prototyped on SpecMine's official **500-repo sample** (229 repositories with spec-touching PRs, 5,316 PRs; 4,298 change code in 222 repos), then reran everything on the **full dataset** (581 repositories, 5,979 distinct spec-touching pull requests; 5,971 analysed, 4,878 of them change code in 544 repos). Each cell below reads **sample → full**. The sample is largely contained in the full data, so this shows how stable the prototype results were, not an independent replication. Details: [`docs/results_rq1.md`](docs/results_rq1.md), [`results_rq2a.md`](docs/results_rq2a.md), [`results_rq2b.md`](docs/results_rq2b.md).

| | Question | What we found |
|---|---|---|
| **RQ1** | How are spec size/structure associated with the size and shape of code changes? | A 1% longer spec goes with about **0.40% → 0.37%** more code files and **0.49% → 0.44%** more churn (negative binomial, repo-clustered SEs, p < 0.001 in both runs). Most of that comes from PRs that touch **more specs**: after adjusting for the number of specs it falls to 0.09 → 0.05 (p = 0.29 → 0.55) for files and 0.23 → 0.14 (p = 0.063 → 0.23) for churn, so the adjusted churn association that was borderline in the sample is not distinguishable from zero in the full data. The association is concentrated in **Spec Kit** (files 0.47 → 0.40, churn 0.69 → 0.65, all p ≤ 0.02) and absent for OpenSpec (about 0 → −0.07, n.s.); the tool × length interaction is significant in both (p = 0.014 → 0.024 files, 0.0015 → 0.004 churn). Among PRs whose specs are unchanged since the PR, the adjusted association stays clear (files 0.39 → 0.35, churn 0.59 → 0.52, p < 0.001 in both). Mean files changed rise from about 13 → 15 (shortest spec quintile) to 55 → 57 (longest). |
| **RQ2a** | Is the relationship nonlinear, and do longer specs touch extra files beyond those they name? | Evidence for nonlinearity is weak and depends on the model: a GAM beats a linear fit on log outcomes in both runs, but in the count model with controls a spline adds nothing (LR p = 0.67 → 0.21 churn, 0.09 → 0.51 files). For the PRs with measurable references (1,854 PRs/129 repos → 2,051 PRs/261 repos, **99% OpenSpec**), the median hit rate is 0.94 → 0.94 and a median of 5 → 6 changed files per PR is not named by the spec (about 55% → 56% of changed files). Spec length is not associated with extra files after controlling for the number of referenced files and specs (p = 0.77 → 0.90). An exploratory change point near 6,700 → 5,400 words needs confirming. |
| **RQ2b** | Which spec words are associated with the largest code changes? | After adjusting for length, tool and stars, words such as *rollback, rpc, versioned, backoff, frameworks, utilities* go with larger changes and *prose, taxonomy, pin, pinned, bump, framing* with smaller ones in both runs (FDR q < 0.05; 15 of 15 → 14 of 15 top words robust to a repo-clustered bootstrap; 11 of the sample's top-15 are in the full run's top-25). The pattern replicates across random repo splits in the full run (median Spearman ρ ≈ 0.26; about 80% of a half's top-25 words keep their sign in the other half), but **individual words are unstable** and several low-lift words come mostly from a single repository, so treat them as examples, not findings. 1,323 units/159 repos → 1,595 units/331 repos. |

Full tables and figures are in [`outputs_full/`](outputs_full/) (sample run: [`outputs/`](outputs/)). Every notebook is committed with its outputs, so results can be read without rerunning.

## Limitations (please read)
- **RQ2a is effectively an OpenSpec result.** Only OpenSpec specs list the code files they expect; the dataset's link table has almost none for Spec Kit (1,715 code links across all Spec Kit specs).
- PRs are not independent: the top 10 repositories supply 28% of PRs. We use repo-clustered standard errors and bootstrap throughout.
- About 11% of spec-file rows in PRs cannot be linked to spec text (specs deleted or moved before the snapshot).
- A PR touching several tools is assigned its most common spec tool (13 PRs).
- All analysed PRs are merged (`is_merged` = 1 for all), so merge status is not a usable control.

## Data
**SpecMine, version 1.0 (released Aug 26, 2026; July 2026 snapshot).** Zenodo DOI for this version [10.5281/zenodo.22102780](https://doi.org/10.5281/zenodo.22102780) (the all-versions DOI 10.5281/zenodo.22102779 always resolves to the latest version); Parquet mirror [`ShyAgarwal/specmine`](https://huggingface.co/datasets/ShyAgarwal/specmine) on Hugging Face; GitHub [`shyamagarwal13/specmine-official`](https://github.com/shyamagarwal13/specmine-official). Nothing large is stored in this repository. The tables are read directly from Hugging Face by DuckDB, and only the spec text (about 1 GB) is fetched separately from Zenodo.

The local database contains commit author names and logins from the dataset. It is git-ignored; never commit it or export those columns.

## Reproduce the results
Needs Python 3.10, VS Code with the Jupyter extension, an internet connection and about 4 GB of free disk.

```powershell
git clone https://github.com/NiaSanjeev/SwiftRise-CS520-Project.git
cd SwiftRise-CS520-Project
.\scripts\setup.ps1                 # macOS/Linux: bash scripts/setup.sh  (creates .venv, installs requirements)
```
Open the project in VS Code and select the `.venv` kernel, then:

1. Run `notebooks/00_setup_and_extract_full.ipynb` cell by cell, top to bottom. It builds `specmine_full.duckdb` (about 1.2 GB) and `outputs_full/pr_df.parquet`. Its first loader cell deletes and rebuilds the database, so do not rerun it later. **Close this notebook's kernel when done** (it holds the database lock).
2. Fetch and load the spec text (needed for RQ2b only):
   ```powershell
   python scripts/fetch_specs.py     # about 1 GB from Zenodo, a few minutes
   python scripts/load_specs.py
   ```
3. Run `01_rq1_spec_vs_code_changes.ipynb`, `02_rq2a_nonlinearity_breadth.ipynb`, `03_rq2b_word_analysis.ipynb` in order. Results go to `outputs_full/`.

`config.py` has one switch, `USE_FULL` (default on). Set the environment variable `SPECMINE_USE_FULL=0` to select the older 500-repo sample run (`outputs/`), which needs `data/official/`.

Check: notebook 00 should report 470,795 spec files, 780,335 spec commits, 468,307 feature rows, 5,992 PR-tool records and 581 repositories. If your numbers differ, stop and open an issue.

## Repository layout
```
config.py              shared paths, column names, filters (one switch: USE_FULL)
requirements.txt
notebooks/             00_setup_and_extract_full · 01 RQ1 · 02 RQ2a · 03 RQ2b
                       (00_setup_and_extract is the earlier 500-repo version)
scripts/               setup · fetch_specs.py · load_specs.py · peek_specs.py
outputs_full/          final results: .csv, .png, small .parquet
outputs/               results of the earlier 500-repo sample run
docs/                  decisions.md (every filter and definition) · results_*.md
```

## Team contributions
| Member | Work | Where |
|---|---|---|
| Nia Sanjeev | Initial project setup; full-dataset integration (Hugging Face/DuckDB loading, spec-text fetch from Zenodo, full-run configuration and the sample/full switch); rerun of all analyses on the full dataset; README and docs | `notebooks/00_setup_and_extract_full.ipynb`, `config.py`, `scripts/` (`setup`, `fetch_specs.py`, `load_specs.py`, `peek_specs.py`), `docs/`, `README.md` |
| Devesh Singh | RQ1: spec size and structure vs size and shape of code changes (correlations, negative binomial models, per-tool models, tool interaction, sensitivity checks, change composition) | `notebooks/01_rq1_spec_vs_code_changes.ipynb`, `docs/results_rq1.md` |
| Omkar Phadke | RQ2a: nonlinearity (GAM, change points, count-model spline test) and extra-file breadth beyond the files a spec names | `notebooks/02_rq2a_nonlinearity_breadth.ipynb`, `docs/results_rq2a.md` |
| Gargi Rane | RQ2b: word-level associations with code-change size (vocabulary, adjusted word lift, bootstrap, elastic net, stability checks) | `notebooks/03_rq2b_word_analysis.ipynb`, `docs/results_rq2b.md` |

## Contributing
Workflow, branching and notebook-ownership rules are in [`CONTRIBUTING.md`](CONTRIBUTING.md). Analysis decisions (filters, thresholds, definitions) are logged in [`docs/decisions.md`](docs/decisions.md).

## Troubleshooting
| Problem | Fix |
|---|---|
| "could not set lock" in notebooks 01-03 | Notebook 00's kernel is still open; close it |
| `pr_df.parquet` not found | Run notebook 00 first |
| `MISSING -> [...]` in a check cell | A column name differs: fix `config.py`, restart the kernel, rerun |
| A notebook hangs on its first cell | Restart the kernel; make sure no other Python process holds `specmine_full.duckdb` |
| `.venv` not in the kernel list | `Developer: Reload Window` in VS Code |

## Citation
If you use this analysis, please cite the SpecMine dataset paper and the Zenodo record (version 1.0, DOI 10.5281/zenodo.22102780, July 2026 snapshot).

```bibtex
@inproceedings{specmine2027,
  author    = {Agarwal, Shyam and Singhal, Anmol and Breaux, Travis and Vasilescu, Bogdan},
  title     = {SpecMine: A Large-Scale Corpus of Spec-Driven Development Artifacts},
  year      = {2027},
  publisher = {IEEE},
  address   = {Piscataway, NJ, USA},
  url       = {https://arxiv.org/abs/2608.25202},
  doi       = {10.48550/arXiv.2608.25202},
  booktitle = {Proceedings of the 24th International Conference on Mining Software Repositories},
  pages     = {To Appear},
  location  = {Dublin, Ireland},
  series    = {MSR '27}
}
```
