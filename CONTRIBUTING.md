# How we work

1. **Never commit to `main` directly.** Create a branch per task: `rq1-models`, `rq2b-tokens`, `fix-config-columns`.
2. Open a **pull request** and get one teammate to review before merging.
3. **One owner per notebook** (table in README). If you need a change in someone else's notebook, ask or open a PR.
4. Shared definitions live in `config.py` and `docs/decisions.md`. Change them via PR and announce it.
5. Commit small result files (csv, png). Never commit `data/`, `*.duckdb` or large parquet files.
6. Before committing a notebook, make sure `nbstripout` is installed (setup script does it) so outputs are not committed.
7. Rebase/pull `main` often: `git pull --rebase origin main`.
8. Use the words "associated with", never "causes", in anything we write.
