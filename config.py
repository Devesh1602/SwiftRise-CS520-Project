"""Shared project configuration for SwiftRise-CS520-Project.

EVERY team member imports this file from the notebooks (`from config import *`).
If you discover a wrong column name, fix it HERE, commit, and tell the team.
"""
from pathlib import Path
import os

# ----------------------------------------------------------------- paths
ROOT = Path(__file__).resolve().parent
# ---- ONE switch. False = 500-repo GitHub sample; True = full SpecMine (Hugging Face Parquet mirror, read in place).
# Full runs use a separate database and output folder, so the sample results are never overwritten.
USE_FULL = os.environ.get("SPECMINE_USE_FULL", "1") != "0"   # default: full dataset; set SPECMINE_USE_FULL=0 for the old 500-repo sample
HF_BASE = "hf://datasets/ShyAgarwal/specmine"   # full Parquet mirror, queried remotely by DuckDB (no bulk download)
DATA = ROOT / "data"            # gitignored: each person downloads their own copy
OUT = ROOT / ("outputs_full" if USE_FULL else "outputs")   # small result files (csv/png) are committed; big parquet is not
DB = ROOT / ("specmine_full.duckdb" if USE_FULL else "specmine.duckdb")   # gitignored: local, single-writer database
SEED = 520

# ----------------------------------------------------------------- data source
# Folder holding the tables. After reading data/official/README.md you may need to point this at a sub-folder.
# Full run: data/hf/ only needs to hold specs.jsonl.gz (spec text, RQ2b). Everything else is read from HF_BASE.
SOURCE_DIR = DATA / ("hf" if USE_FULL else "official")

# ----------------------------------------------------------------- column names (GUESSES from the paper; verify!)
CFG = dict(
    # --- table names ---
    t_spec_files="spec_files",
    t_features="spec_content_features",
    t_commits="spec_file_commits",
    t_links="spec_links",
    t_contents="spec_contents",         # created by notebook 00 (section 3b) from specs.jsonl.gz
    t_prs="pull_requests",
    # --- PR file table columns (<tool>_pr_files or pr_files) ---
    pf_repo="repo_name",
    pf_pr="pr_number",
    pf_path="file_path",
    pf_is_code="is_code",
    pf_is_spec="is_spec",
    pf_status="change_status",          # added / modified / removed
    pf_adds="additions",
    pf_dels="deletions",
    # --- pull_requests columns ---
    p_repo="repo_name",
    p_pr="pr_number",
    p_merged="is_merged",
    # --- spec_files columns ---
    sf_id="file_url_sha16",
    sf_repo="repo_name",
    sf_path="file_path",
    sf_content="content",               # lives in spec_contents, NOT spec_files
    sf_total_commits="file_total_commits",
    sf_tool="spec_tool",
    sf_stars="repo_stars",
    sf_lang="repo_language",
    # --- spec_content_features columns (Appendix D of the paper) ---
    feat_cols=["n_words", "n_lines", "n_headings", "n_code_fences", "n_list_items",
               "n_checkboxes", "n_shall", "has_ears", "has_gherkin"],
    # --- spec_links (for RQ2a breadth) ---
    ln_spec="spec_url_sha16",
    ln_rel="rel",
    ln_target="target" if USE_FULL else "target_path",   # the full mirror calls it 'target'
)

# Files excluded from "code change" counts: lockfiles, vendored, minified, snapshots
GEN_RE = (r"(package-lock|yarn\.lock|pnpm-lock|poetry\.lock|Cargo\.lock|go\.sum|composer\.lock"
          r"|\.min\.|/dist/|/vendor/|node_modules|\.snap$)")


def get_con(read_only: bool = True):
    """Open the local DuckDB. Only notebook 00 should use read_only=False."""
    import duckdb
    return duckdb.connect(str(DB), read_only=read_only)