# RQ2b: which spec words are associated with the largest code changes?
## 500-repo sample (earlier run) vs full SpecMine dataset (final run)

Dataset: SpecMine, July 2026 snapshot (paper v1.0), plus the spec text from the Zenodo record. Notebook `03_rq2b_word_analysis.ipynb`. Sample numbers come from the earlier run (`outputs/`); full-data numbers from `outputs_full/`. All statements are associations.
Both runs use the same method: one spec ↔ one PR (code-touching PRs with a single, stable, fully linked spec that is not an archive move); regex tokenisation (code fences removed, camelCase and snake_case split, lower-cased, stop words and tokens of 2 characters or less dropped); vocabulary of words in at least 30 specs and 10 repos minus template boilerplate (present in at least 90% of one tool's specs); each word's **adjusted lift** = mean residual with the word minus without it, after residualising log outcome on log length (and its square), tool and log stars (Welch t, Benjamini-Hochberg FDR). Lifts are in log units.
"Sample" is the official 500-repo sample used as our prototype (mid-project run). It is not independent of the full data: 1,321 of the full run's 1,595 units are also in the sample.

## Summary: what held and what moved
| | Verdict |
|---|---|
| The same kinds of words go with big changes | **Held.** 11 of the sample's top-15 churn words are in the full run's top 25 (*rollback, rpc, versioned, backoff, frameworks, utilities, organized, suitable, crud, canvas, concepts*); 8 of its 15 lowest-lift words are again in the full run's bottom 15 (*prose, closure, taxonomy, pin, pinned, threat, framing, bump*; of these, *closure* and *threat* do not pass the full-run bootstrap). |
| Top words are robust to resampling repositories | **Held** (15 of 15 → 14 of 15 have a bootstrap interval above zero). For the low-lift words 12 of 20 pass (only checked in the full run). |
| Joint (elastic net) model finds the same words | **Partly**: 7 of the top-15 and 5 of the bottom-15 coefficients overlap (*rollback, rpc, manager, involves, recovery, selected, entities*; *already, behavior, because, readme, fix*). |
| Implementation vs intent vocabulary, verbosity vs vocabulary | **Held** (almost identical correlations). |
| Individual words are stable | **New check, not stable**: see split-half below. |

Reading: the overall pattern and its word families replicate. The exact ranking of single words does not, so present specific words as illustrations.

## Data and vocabulary
| | Sample | Full |
|---|---|---|
| Spec ↔ PR units / repos | 1,323 / 159 | 1,595 / 331 |
| Tool mix (Spec Kit / OpenSpec / other) | 904 / 355 / 64 | 1,088 / 416 / 91 |
| (spec, token) rows / distinct tokens | 415,191 / 18,284 | 500,243 / 20,432 |
| Vocabulary / boilerplate words removed | 2,620 / 116 | 3,037 / 28 |

## Words associated with larger changes (adjusted lift on churn, q < 0.05)
| Sample, top 15 | lift | Full, top 15 | lift |
|---|---|---|---|
| rollback | 1.02 | rollback | 1.12 |
| crud | 1.01 | rpc | 1.01 |
| rpc | 1.00 | frameworks | 1.00 |
| versioned | 0.93 | backoff | 0.98 |
| canvas | 0.84 | reconnect | 0.98 |
| backoff | 0.82 | transcript | 0.98 |
| frameworks | 0.81 | unambiguous | 0.97 |
| organized | 0.80 | versioned | 0.96 |
| utilities | 0.80 | stakeholders | 0.95 |
| abstraction | 0.79 | utilities | 0.87 |
| areas | 0.75 | suitable | 0.84 |
| suitable | 0.75 | comprehensive | 0.84 |
| streaming | 0.74 | incrementally | 0.83 |
| csv | 0.73 | organized | 0.80 |
| concepts | 0.73 | estimate | 0.77 |

A lift of 1.0 is about 2.7× the churn of a spec of the same length, tool and popularity without the word.

## Words associated with smaller changes (churn)
| Sample, bottom 15 | lift | Full, bottom 15 | lift |
|---|---|---|---|
| prose | -1.32 | disclosure | -1.52 |
| changelog | -1.13 | architect | -1.08 |
| closure | -1.04 | prose | -1.08 |
| taxonomy | -1.00 | closure | -1.04 |
| bump | -0.90 | taxonomy | -1.01 |
| pin | -0.90 | pin | -0.95 |
| threat | -0.88 | asserting | -0.94 |
| readme | -0.86 | threat | -0.94 |
| yml | -0.86 | pinned | -0.90 |
| deliberate | -0.82 | tells | -0.89 |
| pinned | -0.82 | code's | -0.88 |
| land | -0.82 | adr | -0.87 |
| framing | -0.79 | framing | -0.86 |
| derives | -0.78 | bump | -0.85 |
| head | -0.78 | companion | -0.85 |

Low-lift words such as *fix*, *already*, *unchanged* look like descriptions of small changes, and *readme*, *changelog*, *yml* point at documentation or config changes.

## Robustness
| | Sample | Full |
|---|---|---|
| Top-15 words with repo-clustered bootstrap interval above zero (300 resamples) | 15 of 15 | 14 of 15 (*estimate*: -0.06 to 1.15) |
| Bottom-20 words with bootstrap interval entirely below zero | not run | 12 of 20 |
| Elastic net: alpha / words kept | 0.0013 / 907 | 0.0014 / 884 |
| Elastic net, largest positive | selected, canvas, rollback, manager, rpc, admin, unified, involves | rollback, rpc, manager, involves, cards, versioned, pipeline, recovery |
| Elastic net, largest negative | already, behavior, because, root, security, readme, unexpected | behavior, already, disclosure, because, readme, change, pin, fix |

## Relationships
| | Sample | Full |
|---|---|---|
| Spearman, implementation-word share vs churn residual | 0.159 | 0.148 |
| Spearman, intent-word share vs churn residual | 0.110 | 0.110 |
| Spearman, word count vs log churn | 0.412 | 0.407 |
| Spearman, distinct vocabulary vs log churn | 0.366 | 0.366 |
| Share of changed files that are *added* when the spec contains: create / refactor / fix / remove / delete / migrate | 0.37 / 0.33 / 0.25 / 0.32 / 0.36 / 0.35 | 0.39 / 0.33 / 0.28 / 0.33 / 0.38 / 0.38 |

*fix* has the lowest share of added files and the highest share of modified files (73% sample, 70% full) in both runs; *refactor* and *migrate* have the highest share of removed files (5 to 7%). The full run also includes *implement* (40% added) and *update* (36%).

## New in the full run: how stable are the words?
**Random repo splits (200).** Find the top and bottom 25 words in a random half of the repos (words with at least 15 specs per half), test them in the other half. Chance: ρ = 0, same sign 50%.
| | churn | files |
|---|---|---|
| Median Spearman ρ between halves' lifts (IQR) | 0.26 (0.24 to 0.28) | 0.24 (0.21 to 0.26) |
| Top-25 words keeping their sign | 80% | 80% |
| Bottom-25 words keeping their sign | 84% | 76% |
| Top-25 words significant (p < 0.05) in the other half | 24% | 28% |
| Bottom-25 words significant in the other half | 40% | 24% |

So the pattern replicates, but each half has only about 800 specs, so most individual words do not reach significance on their own.

**Word stability.** No word is in a random half's top 25 more than 72% of the time (churn: *provide* 0.72, *rpc* 0.64, *optionally* 0.61; files: *authenticated* 0.64, *involves* 0.63, *provide* 0.60). The most stable low-lift words are *guard* (0.88), *already* (0.86), *change* (0.82), *fix* (0.72), *because* (0.62), *unchanged* (0.60). So the "smaller change" vocabulary is more stable than the "bigger change" vocabulary.

**Sample vs unseen PRs.** Words found in the 1,321 sample units, tested on the 272 units (172 repos) that are not in the sample: ρ = 0.17 over 2,653 words; 88% of the sample's top-25 and 72% of its bottom-25 words keep their sign. This is a sign check only (small held-out set).

## Limitations
- Words are associations with change size, not causes.
- A few repositories can drive individual words. For the 20 strongest low-lift words we checked the share of a word's specs that come from its single largest repo (`top_repo_share`) and a repo-clustered bootstrap. 12 of the 20 have an interval entirely below zero (e.g. *pin* 13% from one repo, *pinned* 14%, *bump* 20%, *genuinely* 21%, *defect* 21%, *framing* 23%). The 8 that fail the bootstrap are mostly dominated by one repo: *architect* (78% from one repo), *companion* (71%), *adr* (69%), *threat* (64%), *code's* (50%), *taps* (45%), *closure* (36%), *changelog* (24%). Treat those eight, including *threat* and *closure* from our earlier shortlist, as repository artefacts or unconfirmed. *taxonomy* (49% from one repo) and *sits* (40%) pass the bootstrap but are also concentrated. *companion* is also the most frequent word in the split-half "smaller change" lists, together with *viewer*, *speckit* and *claude*, which we did not check individually. The same check on the top-15 high-lift words was computed but is not reported here.
- Only PRs with one stable, fully linked spec are included (1,595 of 4,878 code-touching PRs; 68% Spec Kit).
- Many words are tested (3,037); we report FDR-adjusted q and bootstrap intervals. The thresholds (30 specs, 10 repos, 90% boilerplate) were carried over unchanged from the sample run.
- The sample-vs-unseen check uses only 272 units.

Files (`outputs_full/`): `rq2b_word_lift_code_churn.csv`, `rq2b_word_lift_n_code_files.csv`, `rq2b_word_lift_top_bootstrap.csv`, `rq2b_word_totals.csv`, `rq2b_splithalf_*.csv`, `rq2b_stable_up_*.csv`, `rq2b_word_extension_heatmap.png`. The derived token tables (`rq2b_spec_tokens.parquet`, `rq2b_word_change.parquet`, about 1 MB each) are committed and are regenerated by the notebook if deleted.
