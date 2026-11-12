"""Local labelling app for the RQ2a manual validation (no extra packages needed).

    .venv/bin/python scripts/rq2a_label_server.py --who a        # labeller A
    .venv/bin/python scripts/rq2a_label_server.py --who b        # labeller B (on their own machine)
    .venv/bin/python scripts/rq2a_label_server.py --who final    # after both are done: resolve disagreements

Then open http://127.0.0.1:8765 in a browser. Every click is saved immediately to
outputs/manual_labels_<who>.csv (one file per labeller, so A and B never see or overwrite each other's labels).

* Double-labelled PRs (double_label = 1) are labelled by BOTH A and B, independently.
* The other PRs are split: alternating PRs are assigned to A and B (shown as "assigned to you").
* `--who final` shows A's and B's labels side by side and records the agreed label for every file A and B
  disagree on. The pre-discussion labels in manual_labels_a/b.csv stay untouched, so Cohen's kappa is
  computed on the independent labels.

Needs data/rq2a_label_context.json: run scripts/rq2a_fetch_label_context.py first.
"""
import argparse, csv, json, os, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import OUT, DATA          # noqa: E402

CTX = DATA / "rq2a_label_context.json"
UI = Path(__file__).with_name("rq2a_label_ui.html")
FIELDS = ["sample_id", "extra_file", "label", "category", "notes", "updated_at"]
LABELS = {"necessary", "not_necessary", "unclear", ""}
CATEGORIES = {"test", "wiring", "types_schema", "config_build", "refactor", "other_feature", "formatting", "other", ""}
LOCK = threading.Lock()


def labels_path(who):
    return OUT / f"manual_labels_{who}.csv"


def read_labels(who):
    p = labels_path(who)
    if not p.exists():
        return {}
    with p.open(newline="", encoding="utf-8") as f:
        return {(r["sample_id"], r["extra_file"]): r for r in csv.DictReader(f)}


def write_labels(who, rows):
    p = labels_path(who)
    fd, tmp = tempfile.mkstemp(dir=p.parent, suffix=".tmp")
    with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for k in sorted(rows):
            w.writerow({c: rows[k].get(c, "") for c in FIELDS})
    os.replace(tmp, p)          # atomic: a crash never leaves a half-written file


def build_payload(who):
    ctx = json.loads(CTX.read_text())["prs"]
    prs = sorted(ctx.values(), key=lambda p: p["sample_id"])
    single = [p["sample_id"] for p in prs if not int(p.get("double_label") or 0)]
    for p in prs:
        if int(p.get("double_label") or 0):
            p["assigned"] = ["a", "b"]
        else:
            p["assigned"] = ["a"] if single.index(p["sample_id"]) % 2 == 0 else ["b"]
    pack = lambda rows: {f'{k[0]}\t{k[1]}': {c: v.get(c, "") for c in ("label", "category", "notes")}
                         for k, v in rows.items()}
    payload = {"who": who, "prs": prs, "labels": pack(read_labels(who))}
    if who == "final":
        payload["a"] = pack(read_labels("a")); payload["b"] = pack(read_labels("b"))
    return payload


class Handler(BaseHTTPRequestHandler):
    who = "a"

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, UI.read_bytes(), "text/html")
        if self.path == "/api/data":
            return self._send(200, build_payload(self.who))
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/label":
            return self._send(404, {"error": "not found"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            key = (str(body["sample_id"]), str(body["extra_file"]))
            label, cat = body.get("label", ""), body.get("category", "")
            if label not in LABELS or cat not in CATEGORIES:
                return self._send(400, {"error": f"bad label/category: {label!r} {cat!r}"})
            with LOCK:
                rows = read_labels(self.who)
                rows[key] = dict(sample_id=key[0], extra_file=key[1], label=label, category=cat,
                                 notes=str(body.get("notes", ""))[:2000], updated_at=time.strftime("%Y-%m-%d %H:%M:%S"))
                if not (label or cat or rows[key]["notes"]):
                    rows.pop(key)
                write_labels(self.who, rows)
            self._send(200, {"ok": True})
        except (KeyError, ValueError) as e:
            self._send(400, {"error": str(e)})

    def log_message(self, fmt, *args):      # keep the terminal quiet
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--who", required=True, choices=["a", "b", "final"])
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    if not CTX.exists():
        sys.exit(f"{CTX.relative_to(ROOT)} not found: run scripts/rq2a_fetch_label_context.py first.")
    Handler.who = args.who
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Labeller {args.who.upper()}: open http://127.0.0.1:{args.port}  "
          f"(saving to {labels_path(args.who).relative_to(ROOT)}; Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
