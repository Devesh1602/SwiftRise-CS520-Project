# data/

Nothing in this folder is committed. The analysis reads the tables directly from Hugging Face with DuckDB (no bulk download); only the spec text is fetched separately.

- Full run (default): run `notebooks/00_setup_and_extract_full.ipynb`, then `python scripts/fetch_specs.py` and `python scripts/load_specs.py`. Files go to `data/hf/`.
- Earlier 500-repo prototype run (`SPECMINE_USE_FULL=0`, notebook `00_setup_and_extract.ipynb`): the sample from the GitHub mirror goes to `data/official/`. Rerunning it is not needed.

Sources (SpecMine paper, arXiv 2608.25202):
- Zenodo, version 1.0 (released Aug 26, 2026): DOI 10.5281/zenodo.22102780 (the all-versions DOI 10.5281/zenodo.22102779 resolves to the latest version)
- Parquet mirror: https://huggingface.co/datasets/ShyAgarwal/specmine
- GitHub mirror + 500-repo sample: https://github.com/shyamagarwal13/specmine-official

The dataset version used is recorded in `docs/decisions.md`. The local database contains commit author names and logins: never commit it or export those columns.
