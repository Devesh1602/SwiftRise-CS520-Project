import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import *

con = get_con(read_only=True)
jsonl = next(SOURCE_DIR.glob("specs.jsonl*"))
print(con.execute(f"""DESCRIBE SELECT * FROM read_json_auto('{jsonl.as_posix()}',
      format='newline_delimited', maximum_object_size=268435456, sample_size=50)""").df())