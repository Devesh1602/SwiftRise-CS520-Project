# Decisions log

Add one line per decision (date, who, what, why). Reviewers will ask for these.

| Date | Who | Decision | Reason |
|------|-----|----------|--------|
|      |     | Dataset version / DOI used: _fill in_ | |
|      |     | "Code file" = `is_code` AND path not matching `GEN_RE` (config.py) | lockfiles/vendored dirs inflate churn |
|      |     | Word analysis: min 30 specs and 10 repos per word; drop words in >=90% of one tool's specs | avoid single-repo artifacts and template boilerplate |
|      |     | Word analysis default: single-spec PRs with stable spec text | PR outcome cannot be split cleanly over several specs; stored spec text is last-commit |
|      |     | Spec→code link = co-change in same PR (dataset heuristic) | limitation: specs implemented in later PRs are invisible |
