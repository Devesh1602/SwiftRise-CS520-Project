# Decisions log

Add one line per decision (date, who, what, why). Reviewers will ask for these.

| Date | Who | Decision                                                                                   | Reason                                                                                 |
| ---- | --- | ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
|      |     | Dataset version / DOI used: _fill in_                                                      |                                                                                        |
|      |     | "Code file" = `is_code` AND path not matching `GEN_RE` (config.py)                         | lockfiles/vendored dirs inflate churn                                                  |
|      |     | Word analysis: min 30 specs and 10 repos per word; drop words in >=90% of one tool's specs | avoid single-repo artifacts and template boilerplate                                   |
| 2026-11-10 | Omkar | Exclude tokens made only of digits from word analysis | numbered identifiers (e.g. 024, 025) ranked as words but are not semantic vocabulary |
|      |     | Word analysis default: single-spec PRs with stable spec text                               | PR outcome cannot be split cleanly over several specs; stored spec text is last-commit |
|      |     | Spec→code link = co-change in same PR (dataset heuristic)                                  | limitation: specs implemented in later PRs are invisible                               |

pr_files stores a PR once per tool, so it’s de-duplicated on (repo, PR, file): 288,267 rows to 287,117.
Spec linking uses an archive-normalized path. 89% of non-removed spec rows link (23,488 pairs from 26,365 rows).
The unresolved ~2,900 rows are probably specs deleted or reorganized before the snapshot. This is a missing-not-at-random limitation.
The sample contains only merged PRs (is_merged is 1 for all 5,335).
The word-analysis sample is single-spec, stable, fully linked, and excludes archive moves (1,323 PRs from 159 repos).
Tool-level claims are limited to Spec Kit and OpenSpec.