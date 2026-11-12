"""Fetch everything a labeller needs to judge the RQ2a extra files, into data/rq2a_label_context.json.

For every PR in outputs/manual_validation_sample.csv:
  * PR title, description, merge commit
  * the spec documents the PR touched (tasks / proposal / design / spec / plan), at the merge commit
  * the diff (patch) of every sampled extra file, from outputs/manual_validation_files.csv

Needs the GitHub CLI logged in (`gh auth login`) and notebook 00 already run (reads specmine.duckdb).
Usage (repo root):  .venv/bin/python scripts/rq2a_fetch_label_context.py
Re-running skips PRs already fetched; pass --refresh to fetch everything again.
"""
import argparse, base64, json, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import OUT, DATA, get_con          # noqa: E402

import pandas as pd                             # noqa: E402

CTX = DATA / "rq2a_label_context.json"
GH = shutil.which("gh") or "/opt/homebrew/bin/gh"
DOC_ORDER = ["proposal.md", "tasks.md", "design.md", "spec.md", "plan.md", "requirements.md"]
MAX_DOCS, MAX_DOC_CHARS, MAX_PATCH_LINES = 8, 12000, 400
ARCHIVE = re.compile(r"/archive/[0-9]{4}-[0-9]{2}-[0-9]{2}-")
CHANGE_DIR = re.compile(r"(.*openspec/changes/[^/]+)/")


def gh(path, paginate=False, tries=5):
    cmd = [GH, "api", "-H", "Accept: application/vnd.github+json", path]
    if paginate:
        cmd[2:2] = ["--paginate", "--slurp"]
    for i in range(tries):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            out = json.loads(r.stdout)
            return [x for page in out for x in page] if paginate else out
        err = r.stderr.strip()
        if "404" in err or "Not Found" in err:
            raise FileNotFoundError(err)
        time.sleep(2 * (i + 1))          # network hiccup or secondary rate limit: back off and retry
    raise RuntimeError(f"gh api {path} failed after {tries} tries: {err}")


def _change_dir(path):
    m = CHANGE_DIR.match(ARCHIVE.sub("/", path))
    return m.group(1) if m else None


def spec_paths(con, repo, pr, gh_files):
    """Candidate spec documents: the OpenSpec change folder's proposal/tasks/design (where the file references
    come from, even when the PR did not touch them), spec documents the PR changed, and linked spec files.
    Each candidate is a list of path variants (as touched, archived, un-archived) tried in order."""
    db = con.execute("SELECT path, status FROM pr_files_dedup WHERE repo = ? AND pr = ? AND is_spec = 1",
                     [repo, pr]).fetchall()
    cands = {}                                          # normalised path -> (status, [path variants])
    def add(path, status):
        if status == "removed":
            return
        key = ARCHIVE.sub("/", path)
        st, variants = cands.setdefault(key, (status, []))
        for v in (path, key):
            if v not in variants:
                variants.append(v)
    for path, status in db:
        add(path, status)
    for f in gh_files:
        if f["filename"].rsplit("/", 1)[-1].lower() in DOC_ORDER:
            add(f["filename"], f["status"])
    dirs = {d for d in (_change_dir(p) for p, _ in db) if d} | \
           {d for d in (_change_dir(f["filename"]) for f in gh_files) if d}
    if dirs:
        arts = con.execute("SELECT DISTINCT artifact_path FROM openspec_code_refs WHERE repo_name = ?", [repo]).fetchall()
        real_dirs = {a.rsplit("/", 1)[0] for (a,) in arts if _change_dir(a) in dirs} | dirs
        for d in sorted(real_dirs):
            for name in ["proposal.md", "tasks.md", "design.md"]:
                add(f"{d}/{name}", "not in PR")
    rank = lambda p: next((i for i, n in enumerate(DOC_ORDER) if p.lower().endswith(n)), len(DOC_ORDER))
    ordered = sorted(cands.items(), key=lambda kv: (rank(kv[0]), kv[0]))
    return [(k, st, v) for k, (st, v) in ordered], len(db)


def fetch_doc(repo, variants, refs):
    for ref in refs:
        for path in variants:
            try:
                j = gh(f"repos/{repo}/contents/{path}" + (f"?ref={ref}" if ref else ""))
            except FileNotFoundError:
                continue
            if isinstance(j, dict) and j.get("type") == "file":
                text = base64.b64decode(j.get("content", "")).decode("utf-8", "replace")
                return path, (ref or "default branch"), text[:MAX_DOC_CHARS], len(text) > MAX_DOC_CHARS
    return variants[0], None, None, False


def trim_patch(patch):
    if patch is None:
        return None, False
    lines = patch.splitlines()
    return "\n".join(lines[:MAX_PATCH_LINES]), len(lines) > MAX_PATCH_LINES


def fetch_pr(con, row, extra_files):
    repo, pr = row.repo, int(row.pr)
    item = {k: (None if pd.isna(v) else v) for k, v in row.items()}
    item["pr"] = pr
    item["referenced"] = [x.strip() for x in str(row.referenced_files).split(";") if x.strip()]
    try:
        p = gh(f"repos/{repo}/pulls/{pr}")
    except FileNotFoundError:
        item["error"] = "PR not found on GitHub (repository deleted, renamed or made private)."
        item["files"] = [dict(extra_file=f, status=None, patch=None) for f in extra_files]
        item["spec_docs"] = []
        return item
    item.update(title=p.get("title"), body=(p.get("body") or "")[:8000], merged_at=p.get("merged_at"),
                author=(p.get("user") or {}).get("login"))
    gh_files = gh(f"repos/{repo}/pulls/{pr}/files?per_page=100", paginate=True)
    files = {f["filename"]: f for f in gh_files}
    item["files"] = []
    for f in extra_files:
        g = files.get(f)
        patch, cut = trim_patch(g.get("patch") if g else None)
        item["files"].append(dict(
            extra_file=f, status=g.get("status") if g else None,
            additions=g.get("additions") if g else None, deletions=g.get("deletions") if g else None,
            previous_filename=g.get("previous_filename") if g else None, patch=patch, patch_truncated=cut,
            note=None if g else "File not in GitHub's file list for this PR (GitHub lists at most 3,000 files)."
                 if patch is None and not g else None))
    docs, n_spec = spec_paths(con, repo, pr, gh_files)
    item["n_spec_files"] = n_spec
    item["spec_docs"] = []
    refs = [p.get("merge_commit_sha"), (p.get("head") or {}).get("sha"), None]
    for key, status, variants in docs:
        if len(item["spec_docs"]) >= MAX_DOCS:
            break
        path, ref, text, cut = fetch_doc(repo, variants, [r for i, r in enumerate(refs) if r or i == 2])
        if text is not None:
            item["spec_docs"].append(dict(path=path, status=status, ref=ref, text=text, truncated=cut))
    return item


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="refetch PRs already in the context file")
    args = ap.parse_args()
    sample = pd.read_csv(OUT / "manual_validation_sample.csv")
    files = pd.read_csv(OUT / "manual_validation_files.csv")
    extra = files.groupby("sample_id").extra_file.apply(list).to_dict()
    ctx = json.loads(CTX.read_text()) if CTX.exists() and not args.refresh else {"prs": {}}
    con = get_con(read_only=True)
    try:
        for i, row in enumerate(sample.itertuples(index=False), 1):
            row = pd.Series(row._asdict())
            if row.sample_id in ctx["prs"] and "error_fetch" not in ctx["prs"][row.sample_id]:
                continue
            print(f"[{i:2d}/{len(sample)}] {row.sample_id} {row.repo}#{row.pr}", flush=True)
            try:
                ctx["prs"][row.sample_id] = fetch_pr(con, row, extra.get(row.sample_id, []))
            except Exception as e:     # keep going; a rerun retries this PR
                print("   failed:", e)
                ctx["prs"][row.sample_id] = {"sample_id": row.sample_id, "error_fetch": str(e)}
            ctx["generated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
            CTX.parent.mkdir(exist_ok=True)
            CTX.write_text(json.dumps(ctx))
    finally:
        con.close()
    bad = [k for k, v in ctx["prs"].items() if "error_fetch" in v]
    print(f"\nSaved {CTX.relative_to(ROOT)}: {len(ctx['prs'])} PRs"
          + (f"; {len(bad)} failed ({', '.join(bad)}): run again to retry" if bad else ""))


if __name__ == "__main__":
    main()
