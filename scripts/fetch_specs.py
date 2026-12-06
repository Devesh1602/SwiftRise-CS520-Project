"""Download the spec text (specs.jsonl.gz, about 1 GB) from the SpecMine v1.0 Zenodo record into data/hf/.
Run from anywhere:  python scripts/fetch_specs.py   (needs `remotezip`, see requirements.txt)
Skips the download if the file is already there."""
import shutil, pathlib
from remotezip import RemoteZip

ROOT = pathlib.Path(__file__).resolve().parent.parent
url = "https://zenodo.org/records/22102780/files/specmine.zip?download=1"     # version 1.0
dst = ROOT / "data" / "hf"; dst.mkdir(parents=True, exist_ok=True)

if any(dst.glob("specs.jsonl*")):
    print("specs.jsonl* already in", dst, "- nothing to do (delete it to download again).")
else:
    with RemoteZip(url) as z:
        names = [i.filename for i in z.infolist()]
        print([n for n in names if "specs.jsonl" in n or "DATA_DICTIONARY" in n])
        for n in names:
            if n.endswith("specs.jsonl.gz") or n.endswith("DATA_DICTIONARY.md"):
                with z.open(n) as src, open(dst / pathlib.Path(n).name, "wb") as out:
                    shutil.copyfileobj(src, out)
                print("saved", n)
