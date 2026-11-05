# SwiftRise-CS520-Project
**From Verbosity to Bloat: Mining Specification → Implementation Relationships**
CS520 Fall 2026 · MSR 2027 Mining Challenge (SpecMine)

Team: Devesh Singh · Gargi Rane · Nia Sanjeev · Omkar Phadke

Original SpecMine dataset git link:https://github.com/shyamagarwal13/specmine-official

## Research questions
- **RQ1** How are spec files (size, structure) associated with the size and shape of downstream code changes (files added / modified / removed, additions, deletions, churn)?
- **RQ2a** Is the verbosity → footprint relationship nonlinear, and do longer specs touch extra files beyond the code they reference?
- **RQ2b** Which words in a spec are associated with the largest code changes? (regex tokenization → word × code-change dataset)

All results are **associations, not causal effects**. Say "associated with", never "causes".

## Status
| Notebook | Status | Owner |
|---|---|---|
| `00_setup_and_extract.ipynb` | **Done** (Nia). Everyone runs it once, nobody edits it. | Nia |
| `01_rq1_spec_vs_code_changes.ipynb` | To do | ___ |
| `02_rq2a_nonlinearity_breadth.ipynb` | To do (+ manual validation sample) | ___ |
| `03_rq2b_word_analysis.ipynb` | To do | ___ |
| Write-up (results + limitations) | To do | ___ |

---

## Getting started (everyone, once)

**0. Prerequisites:** Python 3.10+, **Git** (`git --version` must work), VS Code with the **Python** and **Jupyter** extensions, and acceptance of the GitHub invitation to this private repo.

**1. Clone and set up**
```powershell
git clone https://github.com/NiaSanjeev/SwiftRise-CS520-Project.git
cd SwiftRise-CS520-Project
Get-ChildItem -Recurse | Unblock-File        # Windows: clears the "downloaded from internet" flag
.\scripts\setup.ps1                          # creates .venv, installs packages, kernel, nbstripout
```
macOS/Linux: `bash scripts/setup.sh`.
If PowerShell still blocks scripts: `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1`.

**2. Open VS Code on the project folder** → open any notebook → **Select Kernel → Python Environments → `.venv`** (if it is missing: `Ctrl+Shift+P` → *Developer: Reload Window*).

**3. Build your own local copy of the data (run notebook 00 once)**
The data, the DuckDB database and `outputs/*.parquet` are **not in git** (too big / machine-specific), so every person builds their own.

1. Open `notebooks/00_setup_and_extract.ipynb`.
2. Run the cells **one by one top to bottom**. **Do not use "Run All"**: the last cell closes the database connection.
3. Expect this (it should match):
   - `288,267 pr_file rows -> 287,117 after de-duplication`
   - `23,488 (PR, spec) pairs ... 22,515 exact-path, 973 via archive-normalised path`
   - `pr_df` shape `(5316, 33)`, share touching code `0.809`
   - `RQ2b sample ... 1323 PRs from 159 repos`
4. Run the **last cell (`con.close()`)**, then **close that notebook's kernel** (or restart VS Code). Notebooks 01-03 open the database read-only and fail if 00 still holds it.

If the numbers differ, stop and tell the team before analysing anything.

---

## Daily workflow (read this before you touch anything)
```powershell
git checkout main
git pull                                   # always pull first
git checkout -b rq1-models                 # one branch per task; name it after your work
# ... work in YOUR notebook ...
git add notebooks/01_rq1_spec_vs_code_changes.ipynb outputs/*.csv outputs/*.png
git commit -m "RQ1: NB models and sensitivity table"
git push                                   # first push sets upstream automatically
```
Then open a **Pull Request** into `main` on GitHub, ask a teammate to review, and merge.

Rules (full version in `CONTRIBUTING.md`):
1. **One owner per notebook.** Need a change in someone else's notebook? Ask them, or open a PR.
2. **Never edit notebook 00.** If something in it is wrong, tell Nia (or open an issue).
3. Fix column names or filters in **`config.py`** via a PR, never inside a notebook, and announce it.
4. Log every analysis decision (filter, threshold, definition) in **`docs/decisions.md`**.
5. Commit small results only (`.csv`, `.png`). Never commit `data/`, `*.duckdb`, or large `.parquet` files.
6. `nbstripout` strips notebook outputs on commit (installed by the setup script). Outputs you want to keep must be saved as files in `outputs/` or pasted into the write-up.

---

## What the data looks like
Built by notebook 00 from the 500-repo SpecMine sample (v1.x). One row per PR in `outputs/pr_df.parquet` (`pr_df`, 5,316 PRs, 229 repos).

| Column(s) | Meaning |
|---|---|
| `repo`, `pr`, `tool` | PR identity; `tool` = majority SDD tool of the PR's specs |
| `n_code_files`, `n_added`, `n_modified`, `n_removed`, `n_renamed` | Code files changed (lockfiles/vendored/minified removed via `GEN_RE`) |
| `code_add`, `code_del`, `code_churn` | Lines added / deleted / total on those files |
| `*_raw` | Same without the generated-file filter (sensitivity checks) |
| `n_specs`, `n_spec_rows`, `link_rate` | Specs linked to the PR; **`link_rate` = 1.0 means every spec file in the PR was linked to its text** |
| `share_renamed` | Share of the PR's specs that were only renamed (≥0.5 ≈ OpenSpec archive-move PR) |
| `all_stable` | Spec text unchanged since the PR (single commit or added in this PR) |
| `n_words`, `n_lines`, `n_headings`, `n_code_fences`, `n_list_items`, `n_checkboxes`, `n_shall`, `has_ears`, `has_gherkin` | Spec features, **summed/maxed over the PR's specs** |
| `stars`, `lang`, `merged`, `touches_code` | Repo/PR context |

Key facts to keep in mind (all in `docs/decisions.md`):
- `pr_files` stores a PR once **per tool**, so notebook 00 de-duplicates it. Always use the `pr_files_dedup` view, never `all_pr_files`, for file-level queries.
- **All PRs are merged** (`merged` = 1 everywhere), so it is not a usable control.
- Spec text lives in the `spec_contents` table (from `specs.jsonl.gz`), not in `spec_files`.
- ~11% of spec rows could not be linked (specs deleted/reorganised before the snapshot); this is a limitation, not noise.
- Usable populations: 4,298 PRs touch code; **1,323** PRs for the word analysis (single spec, stable, fully linked, not an archive move; 904 Spec Kit, 355 OpenSpec, other tools < 30).
- Only **Spec Kit and OpenSpec** have enough PRs for per-tool results. Pool the rest as "other".
- PRs from one repo are not independent: the top 10 repos supply 31% of PRs. Use the clustered models / bootstrap already in the notebooks.

---

## Notebook instructions

Always start a notebook the same way: pull `main`, make your branch, select the `.venv` kernel, run the first (header) cell, then continue. Each notebook loads `outputs/pr_df.parquet` and opens `specmine.duckdb` read-only, so **notebook 00 must have been run on your machine and its kernel closed.**

### Notebook 01: RQ1 spec features vs code changes
Run it top to bottom, then:
- [ ] Record the Spearman heatmap and the negative-binomial coefficient on `log_words` (for `n_code_files` and `code_churn`), including the "1% longer spec ≈ x% change" line.
- [ ] Compare the **sensitivity table** (baseline / stable only / drop top 1% / single-spec / exclude archive-move / fully linked). Does the sign and size of the coefficient hold? Report it either way.
- [ ] Add **`n_specs`** as a control and re-fit (long specs may just mean many specs).
- [ ] Add a "drop the 5 biggest repos" check and per-tool fits for Spec Kit and OpenSpec.
- [ ] Interpret the added / modified / removed composition by spec-length quintile ("altering the files").
- [ ] Save figures to `outputs/` and write 5-8 bullet findings in `docs/results_rq1.md`.

### Notebook 02: RQ2a nonlinearity and breadth
- [ ] Compare linear / quadratic / GAM / change-point fits (AIC, R²) for churn **and** file count; report the change-point (in words) and the log-log slope before/after.
- [ ] Breadth: check that the `spec_links` columns in `config.py` (`ln_spec`, `ln_rel`, `ln_target`) are right (the cell prints OK/MISSING). Report coverage: how many PRs have measurable references (mostly OpenSpec).
- [ ] Report `hit_rate` and `extra_files`, and how they relate to spec length.
- [ ] **Manual validation (required for the paper):** open `outputs/manual_validation_sample.csv` and label ~50-100 PRs (stratified by tool): for each "extra" changed file, necessary / not necessary / unclear. Agree a labelling guide first and have two people label ~20 PRs to check agreement. Extra files are **breadth, not proof of scope creep**.
- [ ] Write findings in `docs/results_rq2a.md`.

### Notebook 03: RQ2b word analysis
- [ ] Run the **tokenization cell once** (slow; saves `outputs/spec_tokens.parquet`, which is gitignored).
- [ ] Look at the **adjusted lift** tables (top and bottom words, q < 0.05), the elastic-net words, and the bootstrap table (`robust` = CI above 0).
- [ ] Sanity-check for **repo-specific or template vocabulary**: if top words look like project names or tool boilerplate, raise `MIN_REPOS`, add a per-repo cap, or rerun within one tool, and log the change in `decisions.md`.
- [ ] Interpret the four relationships: implementation vs intent vocabulary, word → file-extension heatmap, verb semantics (add/create vs remove/refactor), raw length vs unique vocabulary ("verbosity vs bloat").
- [ ] Remember the three rankings: total churn is frequency-driven; **adjusted lift is the primary result**.
- [ ] Write findings in `docs/results_rq2b.md`.

---

## Troubleshooting
| Problem | Fix |
|---|---|
| "running scripts is disabled" / "not digitally signed" | `Get-ChildItem -Recurse \| Unblock-File`, or `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1` |
| `git is not recognized` | Install Git for Windows, **restart VS Code** |
| `.venv` not in the kernel list | `Developer: Reload Window`; or `.\.venv\Scripts\python.exe -m ipykernel install --user --name swiftrise` |
| `Connection already closed` | You ran the `con.close()` cell; reopen with `con = get_con(read_only=False)` in 00, or restart the kernel |
| Lock / "could not set lock" error in 01-03 | Notebook 00's kernel is still open; close it |
| `pr_df.parquet` not found | You have not run notebook 00 on your machine yet |
| `MISSING -> [...]` in a check cell | A column name differs: fix `config.py`, restart kernel, rerun |
| Huge notebook diff in `git status` | `nbstripout` not installed in your clone: `.\.venv\Scripts\nbstripout.exe --install` |
| Merge conflict in a notebook | Stop; you edited someone else's notebook. Ask the owner, or keep one version and redo your edit |

## Repo layout
```
config.py            shared paths, column names, filters (edit here, via PR)
requirements.txt
notebooks/           00 (done) · 01 · 02 · 03
outputs/             results (.csv/.png committed); big parquet ignored
data/                NOT committed (see data/README.md)
docs/decisions.md    every filter/definition (keep updated)
docs/results_*.md    findings per RQ
scripts/             setup.ps1 · setup.sh
```

## Data and citation
SpecMine (MSR 2027 Mining Challenge): Zenodo DOI 10.5281/zenodo.22102779 · GitHub mirror `shyamagarwal13/specmine-official` · Parquet mirror `ShyAgarwal/specmine` on Hugging Face. Record the exact version used in `docs/decisions.md` and cite the dataset paper.
