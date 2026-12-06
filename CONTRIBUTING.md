# How we work

1. **Never commit to `main` directly.** Create a branch per task: `rq1-models`, `rq2b-tokens`, `fix-config-columns`.
2. Open a **pull request** and get one teammate to review before merging.
3. **One owner per notebook** (see "Team contributions" in the README). If you need a change in someone else's notebook, ask or open a PR.
4. Shared definitions live in `config.py` and `docs/decisions.md`. Change them via PR and announce it.
5. Commit small result files (csv, png, small parquet). Never commit `data/`, `*.duckdb` (the local database contains commit author names and logins), or large files.
6. **Notebooks are committed with their outputs** so results can be read without rerunning. Do not install `nbstripout`; if it is installed, run `nbstripout --uninstall` before committing.
7. Final results go to `outputs_full/` (full dataset). `outputs/` holds the earlier 500-repo sample run and should not be overwritten. Set `SPECMINE_USE_FULL=0` only to reproduce the sample run.
8. Rebase/pull `main` often: `git pull --rebase origin main`.
9. Use the words "associated with", never "causes", in anything we write.
