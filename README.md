# SwiftRise-CS520-Project
**From Verbosity to Bloat: Mining Specification → Implementation Relationships** (CS520 Fall 2026, MSR 2027 Mining Challenge, SpecMine)

Team: Devesh Singh · Gargi Rane · Nia Sanjeev · Omkar Phadke

## Research questions
- **RQ1** How are spec files (size, structure) associated with the size and shape of downstream code changes (files added / modified / removed, additions, deletions, churn)?
- **RQ2a** Is the verbosity → footprint relationship nonlinear, and do longer specs touch extra files beyond those they reference?
- **RQ2b** Which words in a spec are associated with the largest code changes? (regex tokenization → word × code-change dataset)

All results are **associations**, not causal effects.

## Quick start (every team member, once)

```bash
git clone https://github.com/<org-or-user>/SwiftRise-CS520-Project.git
cd SwiftRise-CS520-Project
```
**Windows (PowerShell):** `.\scripts\setup.ps1`   (if blocked: `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`)
**macOS / Linux:** `bash scripts/setup.sh`

This creates `.venv`, installs `requirements.txt`, registers a Jupyter kernel and installs `nbstripout`.

Then in VS Code: open the folder → open a notebook → **Select Kernel → Python Environments → `.venv`**.
Git must be installed (`git --version`); the data download uses `git clone`.

## Run order
| # | Notebook | Owner | What it does |
|---|----------|-------|--------------|
| 00 | `notebooks/00_setup_and_extract.ipynb` | _TBD_ | Downloads data, loads DuckDB, validates counts, builds `pr_df.parquet` |
| 01 | `notebooks/01_rq1_spec_vs_code_changes.ipynb` | _TBD_ | RQ1 correlations, count models, sensitivity checks |
| 02 | `notebooks/02_rq2a_nonlinearity_breadth.ipynb` | _TBD_ | RQ2a curves/change-point, breadth vs referenced files, manual-validation sample |
| 03 | `notebooks/03_rq2b_word_analysis.ipynb` | _TBD_ | Word × code-change dataset, adjusted word lift, relationship tests |

1. Run **00 first** (slow parts run once). It ends by closing the DuckDB connection.
2. Close 00's kernel, then run 01–03 in any order. They open the database **read-only**.
3. Everyone works on the **500-repo sample** (`USE_FULL = False` in `config.py`). Only one person runs the full dataset, then shares the small result files.

## First thing to do after cloning
Open `config.py`. The column names in `CFG` are **guesses** from the SpecMine paper. After notebook 00 prints the real schema, fix `CFG` and `SOURCE_DIR` in `config.py` (one fix for everyone), commit via PR, and re-run the "check" cells until they say `OK`.

## Repo layout
```
config.py        shared paths, column names, filters  (edit here, not in notebooks)
requirements.txt
notebooks/       00..03 (one owner each)
outputs/         small results (csv/png) are committed; big parquet is ignored
data/            NOT committed (see data/README.md)
docs/decisions.md  every filter/definition we choose
scripts/         setup.ps1, setup.sh
```

## Rules
See `CONTRIBUTING.md`. Short version: branch per task, PR + one review, never commit data or `.duckdb`, log decisions in `docs/decisions.md`.

## Data
SpecMine (MSR 2027 Mining Challenge). Cite the dataset paper and record the exact version/DOI in `docs/decisions.md`.
