# Data and code behind the paper

Everything needed to check the reported figures, except the FunGramKB export, which must be requested from the
FunGramKB project (<https://fungramkb.ucam.edu>). Files ending in `.gz` are gzip-compressed JSON Lines or CSV.

## Condition names

| Paper | Code | | Paper | Code |
|---|---|---|---|---|
| NoKB | `B1` | | Dense | `R1` |
| Taxonomy | `G1` | | FullQuery | `N1R` |
| Postulates | `G2` | | SlotQuery | `N1P2` |
| WordNet | `G3` | | RuleQuery | `scripts/exploratory/rulequery.py` |
| Shuffled | `G4` | | | |

## Code version

The main study ran at tag `main-run-v1`; the ablations, the matched-length Dense run and the human-authored questions ran at
commit `d48c06c`. Later commits verbalise some postulates differently (benchmark v1.1), so use one of those two versions to rebuild the
prompts, with `PYTHONHASHSEED=0`. Benchmark v1.0 was generated without a fixed hash seed: the released file is the reference and
regenerating it may give a different order or sample.

## Benchmark (`data/benchmark/`)

| File | Content |
|---|---|
| `fgkb_reason_main_v1.0.jsonl.gz` | 22,825 generated items. The analysis set is the 1,484 items that occur in `main_long.csv.gz`. SHA-256 of the uncompressed file: `ae08acd5d57fd6266803f3f02355b18caf8cf3e16e4108921236c9ee33f7b4dc` |
| `fgkb_reason_main_wordings.jsonl.gz` | Wordings W2 (1,758) and W3 (1,308) |
| `fgkb_reason_human_written.jsonl` | The 58 human-authored questions as given to the models, without reference answers |
| `fgkb_reason_human.jsonl` | The 55 questions kept for the analysis, with their reference answers. Excluded before obtaining any model answer: `human-EN3-A12`, `human-EN3-A19`, `human-EN3-A26` |

The fields are described in `docs/DATA_FORMAT.md`.

## Predictions (`data/predictions/`)

| File | Rows | Content |
|---|---|---|
| `main.jsonl.gz` | 35,616 | Main study: 3 models x 8 conditions x 1,484 items |
| `wordings.jsonl.gz` | 31,044 | NoKB, WordNet, Postulates and SlotQuery on W2 and W3 |
| `slotquery_queries.jsonl.gz` | 12,213 | SlotQuery queries in the three wordings. `pred` includes a later deterministic re-reading of undecided queries (`N1P3`), which the paper does not use: where `normalised` is not null, the SlotQuery answer is `undetermined` |
| `ablations_qwen.jsonl.gz`, `ablations_llama_olmo.jsonl.gz` | 4,452 + 8,904 | Component ablations. `-hedges`: without always/typically; `-fillers`: without role concepts; `+postulates`: without frames and scripts |
| `dense_matched_length.jsonl.gz` | 4,452 | Dense limited to 128 tokens |
| `main_rerun2048.jsonl.gz` | 91 | Truncated Llama answers regenerated with 2,048 tokens |
| `human_questions.jsonl.gz` | 1,392 | 3 models x 8 conditions x 58 questions |
| `manifests.jsonl` | | Date, code commit, SHA-256 of inputs, models and generation settings of each run. Server addresses were replaced by `localhost`; `config_hash` refers to the original files |

## Where each result comes from

"KB" marks the scripts that need the FunGramKB export; the others run on the released files alone.

| Result | Script | KB |
|---|---|---|
| Accuracy: main, by block, by answer type, by wording | `scripts/exploratory/check_tables.py` | |
| Prespecified contrasts, secondary metrics, evidence sensitivity | `scripts/main_analysis.py`; output in `data/analysis/main_analysis.json` | |
| Mixed-effects models | `scripts/main_glmm.R`; output in `docs/main_glmm.txt` | |
| Intervals by answer type | `scripts/exploratory/answer_type.py` | |
| Component ablations, precision intervals | `scripts/exploratory/ablations_three_models.py` | |
| Matched-length Dense | `scripts/exploratory/dense_matched_length.py` | |
| Sensitivity by subset of items | `scripts/exploratory/sensitivity_subsets.py` | |
| Clusters with a generation error | `scripts/nlg_sensitivity.py`, `docs/nlg_sensitivity_report.md` | yes |
| Quality of the translation, RuleQuery, evidence in the context | `scripts/exploratory/translation_and_evidence.py` | yes |
| Evidence in the Dense context | `scripts/exploratory/build_dense_contexts.py`, then `dense_evidence.py` | yes |
| Clusters with one language | `scripts/exploratory/one_language_clusters.py` | yes |
| Question-only classifiers | `scripts/exploratory/shortcut_classifiers.py` | yes |
| Human-authored questions | `scripts/exploratory/human_questions.py` | yes |
| Search in public corpora | `scripts/contamination_check.py`, `docs/contamination_report.md` | yes |

Quick check, without the knowledge base or a GPU:

```bash
python scripts/exploratory/check_tables.py data/predictions data/benchmark/fgkb_reason_main_v1.0.jsonl.gz
```

The other scripts read uncompressed files (`gunzip -k`).

## Expert annotations (`docs/`)

| File | Content |
|---|---|
| `review_authored_concepts.xlsx`, `review_authored_concepts_rater2.xlsx` | Review of the 134 added concepts by each author. Agreement: `python scripts/make_review_sheet.py --summarise FILE1 --second FILE2` |
| `nlg_audit_sample_main.xlsx`, `nlg_audit_sample_main_rater2.xlsx` | Audit of 120 generated questions by each author; the 70 questions of the blocks used in the paper come first |
| `nlg_faithfulness_rater1.xlsx`, `nlg_faithfulness_rater2.xlsx` | Faithfulness of those 70 questions |
| `w3_audit_sample.tsv` | Audit of the free paraphrases |

Checksums of the files in `data/`: `sha256sum -c data/SHA256SUMS`.

Code: Apache-2.0. Data, annotations and predictions: CC BY 4.0.
