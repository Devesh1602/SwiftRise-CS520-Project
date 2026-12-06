"""Load the spec text into the local DuckDB (table spec_contents). Run after notebook 00 and fetch_specs.py:
    python scripts/load_specs.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import *

assert USE_FULL, "This loads the full dataset: unset SPECMINE_USE_FULL (or set it to 1) and rerun."
found = list(SOURCE_DIR.glob("specs.jsonl*"))
if not found:
    sys.exit(f"No specs.jsonl* in {SOURCE_DIR}: run  python scripts/fetch_specs.py  first.")
jsonl = found[0]
con = get_con(read_only=False)

con.execute(f"""
  CREATE OR REPLACE TABLE {CFG['t_contents']} AS
  SELECT file_url_sha16, content
  FROM read_json_auto('{jsonl.as_posix()}', format='newline_delimited',
                      maximum_object_size=268435456)
  WHERE file_url_sha16 IN (SELECT spec_id FROM spec_pr_link)""")

tot = con.execute(f"SELECT count(*), count(DISTINCT file_url_sha16), sum(length(content)) "
                  f"FROM {CFG['t_contents']}").fetchone()
print(f"{CFG['t_contents']}: {tot[0]:,} rows, {tot[1]:,} distinct specs, {tot[2]/1e6:.1f} MB of text")

missing = con.execute(f"""SELECT count(DISTINCT spec_id) FROM spec_pr_link
                          WHERE spec_id NOT IN (SELECT file_url_sha16 FROM {CFG['t_contents']})""").fetchone()[0]
print("linked specs with no text in the JSONL:", missing)
con.close()
