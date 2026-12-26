# Definitional knowledge for LLM reasoning: FunGramKB as context or as a reasoner

[![Code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23271854.svg)](https://doi.org/10.5281/zenodo.23271854)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)

Should a language model be **given** formal knowledge and left to reason with it, or should it only **translate** the
question and let a symbolic reasoner do the inference? This repository compares both options with the same source of
knowledge: the meaning postulates of [FunGramKB](https://fungramkb.ucam.edu), a multilingual lexico-conceptual knowledge base.

It contains the code, the FGKB-Reason benchmark, the model predictions, the expert annotations and the analyses of the paper
(manuscript in preparation).

**Contents:** [Results](#results) · [An example](#an-example) · [The two routes](#the-two-routes) · [Benchmark](#the-fgkb-reason-benchmark) ·
[Conditions](#conditions) · [Limitations](#scope-and-limitations) · [Quick start](#quick-start-no-gpu-toy-knowledge-base) ·
[Reproduction](#reproducing-the-main-study) · [Data](#data-availability)

## Results

Three open-weight models, 1,484 test items in English and Spanish, eight prespecified conditions.

| Accuracy (%) | Qwen2.5-7B | Llama-3.1-8B | OLMo-3-7B |
|---|:---:|:---:|:---:|
| No external knowledge (NoKB) | 47.6 | 40.6 | 45.5 |
| Verbalised postulates in the prompt (Postulates) | 71.4 | 55.2 | 68.2 |
| LLM fills a query, the reasoner answers (SlotQuery) | **86.8** | **85.5** | **80.1** |

| Precision of the *yes*/*no* answers (%) | Qwen2.5-7B | Llama-3.1-8B | OLMo-3-7B |
|---|:---:|:---:|:---:|
| Postulates | 70.3 | 59.2 | 68.9 |
| SlotQuery | **99.7** | **99.3** | **97.7** |

- **Definitional knowledge helps.** Postulates add 15–24 points over no knowledge, also on invented concepts, and beat the
  taxonomy alone, WordNet and postulates assigned to the wrong concepts.
- **Structured retrieval delivers more complete evidence.** The context contains the whole derivation in 99.1 % of the *yes*/*no* items,
  against 87.1 % with dense retrieval, and is shorter (an estimated 118 tokens on average, against 426). The study does not establish how much of the
  difference in accuracy is due to this, nor which formal feature of the postulates is responsible for the gain.
- **Symbolic execution is precise but leaves more questions open.** For Qwen and OLMo, Postulates is more accurate on the
  *yes*/*no* items (by 9.0 and 5.6 points). The overall advantage of SlotQuery grows with the share of undetermined items, 37 % here.
- **Semantic parsing is a major bottleneck.** On free paraphrases, exact query matches fall by 38–45 points and answer accuracy by 17–22.
- **A right answer can hide a wrong query.** An unmatched query often yields *undetermined*, which may be correct by accident. Queries
  should be evaluated together with answers.
- **On fixed templates no LLM is needed.** A deterministic parser (RuleQuery, exploratory) reaches 91.6 %, but drops to 48.7 % on free
  paraphrases, where the LLMs score 59.2–70.7 %.

## An example

*Is blackmail violent?* Nothing in the definition of blackmail says so. The answer follows from the properties of its ancestors:

```mermaid
flowchart BT
    BL["Blackmail"] -->|IS-A| CO["Corruption"]
    CO -->|IS-A| PC["Property crime"]
    PC -->|IS-A| CR["Crime"]
    PC ---|strict| NV(["not violent"])
    CR ---|strict| NL(["not legal"])
    BL -.->|inherits| NV
    BL -.->|inherits| NL
    classDef concept fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1;
    classDef prop fill:#fff3e0,stroke:#fb8c00,color:#7f3f00;
    class BL,CO,PC,CR concept;
    class NV,NL prop;
```

Meaning postulates are written in COREL. This is the one that defines property crime:

```
+(e1: +BE_00 (x1: +PROPERTY_CRIME_00)Theme (x2: +CRIME_00)Referent)
+(e2: n +BE_01 (x1)Theme (x3: +VIOLENT_00)Attribute)
*(e3: +OBTAIN_00 (x4: +HUMAN_00)Theme (x5)Referent (f1: x1)Result)
```

`+` marks a strict predication, `*` a defeasible one (inherited unless a more specific concept says otherwise) and `n` a negation.
The reasoner gives three answers under an open-world reading:

| Answer | Meaning |
|---|---|
| *yes* | the knowledge base supports the property |
| *no* | the knowledge base supports its negation |
| *undetermined* | it supports neither |

## The two routes

```mermaid
flowchart TD
    Q["Question"] --> LK["Concept linking"]
    KB[("FunGramKB<br/>taxonomy + postulates")]
    LK --> SEL
    LK --> SLOT
    KB --> SEL
    KB --> ASP
    subgraph R1["Route 1 · knowledge as context (Postulates)"]
        SEL["Select and verbalise<br/>relevant postulates"] --> LLM1["LLM reasons<br/>over the text"]
    end
    subgraph R2["Route 2 · knowledge as a reasoner (SlotQuery)"]
        SLOT["LLM fills the slots<br/>of a formal query"] --> ASP["ASP reasoner<br/>(clingo)"]
    end
    LLM1 --> A1["Answer"]
    ASP --> A2["Answer, with the derivation<br/>of every yes or no"]
```

| | Knowledge as context | Knowledge as a reasoner |
|---|---|---|
| Role of the LLM | reads the premises and infers | translates the question |
| Role of FunGramKB | text in the prompt | executable facts and rules |
| Strength | covers more *yes*/*no* items for Qwen and OLMo; loses at most 6.1 points on free paraphrases | precise, traceable *yes*/*no* answers |
| Weakness | 30–41 % of its *yes*/*no* answers are wrong | a poor translation looks like missing knowledge |

In SlotQuery the LLM only chooses among candidate concepts; the reasoner decides:

```mermaid
sequenceDiagram
    participant Q as Question
    participant L as Linker
    participant M as LLM (JSON schema)
    participant R as ASP reasoner
    Q->>L: Is it true that a blackmail is violent?
    L->>M: candidate subjects, events and objects
    M->>R: subject +BLACKMAIL_00, event +BE_01, object +VIOLENT_00
    R->>R: Blackmail IS-A Corruption IS-A Property crime
    R-->>Q: no, by strict postulate e2 of +PROPERTY_CRIME_00
```

If the query cannot be validated, the system falls back to the answer of Postulates (39 OLMo items in the main study).

## The FGKB-Reason benchmark

```mermaid
flowchart LR
    EX["FunGramKB export<br/>+ added concepts"] --> J["Canonical KB"]
    J --> F["Facts<br/>IS-A, strict, defeasible"]
    F --> R["ASP reasoner"]
    J --> G["Question templates<br/>EN / ES"]
    R -->|reference answers<br/>and derivations| B["FGKB-Reason"]
    G --> B
    B --> W["Rewordings and<br/>free paraphrases"]
```

| Block | Items | What it tests |
|---|:---:|---|
| Real inheritance | 208 | properties inherited through 1–5 IS-A steps |
| Novel concepts | 244 | invented concepts defined in the question |
| Exceptions | 231 | defaults overridden by more specific information |
| Counterfactuals | 155 | premises that contradict the knowledge base |
| Ablation | 214 | the supporting postulate has been removed |
| Undetermined | 221 | properties the knowledge base does not settle |
| One-step control | 211 | one-step questions that should be easy |

- **Reference answers come from the reasoner, not from an LLM.** Each *yes* or *no* is stored with its derivation.
- **Bilingual twins.** The English and Spanish versions of an item share a cluster and are analysed together.
- **Balanced by queried property**, so that the property does not reveal the answer. Classifiers that see only the question, with the queried
  concept masked, reach at most .46 (English) and .50 (Spanish), against .47 for the majority answer.

## Conditions

| Paper | Code | What it adds | What it tests |
|---|---|---|---|
| NoKB | `B1` | nothing: the question only | baseline |
| Taxonomy | `G1` | IS-A chains of the concepts | is the taxonomy enough? |
| Postulates | `G2` | IS-A chains and verbalised postulates | does definitional knowledge help? (H1) |
| WordNet | `G3` | WordNet knowledge about the same words | is any lexical knowledge enough? (H2) |
| Shuffled | `G4` | postulates of other concepts | does the content matter? (H2) |
| Dense | `R1` | verbalised postulates retrieved by similarity | does structured selection matter? (H2) |
| FullQuery | `N1R` | the LLM writes the whole COREL query | symbolic execution |
| SlotQuery | `N1P2` | the LLM fills four slots of the query | execution instead of prompting (H3) |

The knowledge blocks share an upper limit of 1,500 tokens, but not the same length.

## Scope and limitations

- One domain (crime) and its upper levels, closed answers, and models of 7–8 billion parameters.
- The questions are generated from the same knowledge base that the reasoner uses. The test with human-authored questions is small (55).
- The authors, who develop FunGramKB, added 134 concepts and reviewed them. They disagreed on more than half of the added postulates; the main
  conclusions hold without the disputed items.
- The reasoner covers the taxonomic inheritance fragment of FunGramKB over a simplified form of its postulates.

---

## Repository layout

```
src/fgkb_llm/
  kb/          FunGramKB data model and canonical JSON loader
  corel/       COREL grammar (Lark), AST, fact extraction, verbalisation (EN/ES), GBNF
  reasoner/    ASP (clingo) reasoner: strict/defeasible inheritance, exceptions, proofs = gold source
  graph/       budgeted linearisation of the knowledge subgraph (G1/G2/G4 contexts)
  linking/     text → concept linking with sense disambiguation
  retrieval/   dense (multilingual-e5) and TF-IDF retrieval over verbalised postulates (R1)
  controls/    G3 WordNet knowledge, G4 corrupted knowledge base
  bench/       FGKB-Reason generator, concept splits, contrast subset, wordings W2/W3
  conditions/  prompt builder and ablation switches
  pipeline/    neuro-symbolic pipelines (FullQuery, SlotQuery)
  llm/         backends: mock, OpenAI-compatible (vLLM server), vLLM offline, transformers
  eval/, analysis/   parsing, metrics, bootstrap, McNemar, Holm, kappa, LaTeX tables
configs/       experiment configs (main_*.yaml = main study; exploratory/ = later runs)
data/          released benchmark, model predictions, analysis outputs and authored concepts
scripts/       conversion, benchmark, run and analysis scripts (catalogue: docs/CATALOGO_SCRIPTS.md)
docs/          analysis plan + amendments, reports, expert-review sheets, data format
tests/         pytest suite on an illustrative toy knowledge base
```

## Quick start (no GPU, toy knowledge base)

```bash
pip install -e ".[dev,analysis]"
python tests/fixtures/make_toy_kb.py
pytest -q
fgkb check-kb --kb tests/fixtures/toy_kb.json
fgkb bench    --kb tests/fixtures/toy_kb.json --out results/toy_bench.jsonl
fgkb run      --config configs/dryrun.yaml        # mock backend: the numbers are meaningless
```

The toy knowledge base is illustrative only; never report results on it.

## Reproducing the main study

```mermaid
flowchart LR
    A["1 · convert export"] --> B["2 · generate benchmark"] --> C["3 · validate offline"]
    C --> D["4 · serve models<br/>(vLLM)"] --> E["5 · run conditions"] --> F["6 · analyse"]
```

```bash
# 1. FunGramKB export (not distributed here) in data/raw/  ->  canonical knowledge base
python scripts/convert_export.py --extension data/extension/core_extension.json \
    --extension data/extension/lexicon_stubs.json --out data/processed/fungramkb.json
# 2-3. benchmark (the paper uses the released file, not a new one) and offline validation (gold re-derivation, artefact tests, power)
python scripts/make_main_bench.py --kb data/processed/fungramkb.json --out data/processed/fgkb_reason_main.jsonl
python scripts/validate_offline.py --bench data/processed/fgkb_reason_main.jsonl \
    --kb data/processed/fungramkb.json --out results/validation_main.json --report docs/validation_report.md
# 4. models on a GPU server (DGX Spark in the paper): scripts/spark_main_up.sh
# 5-6. runs + prespecified analysis (Windows client; resumable)
powershell -ExecutionPolicy Bypass -File scripts\run_main_windows.ps1
```

Each run writes a manifest with the SHA-256 of the knowledge base, benchmark, configuration and code. The analysis
plan was frozen at git tag `prereg-v1` (`docs/analysis_plan.md`); later changes are listed in
`docs/analysis_plan_amendments.md`. The main study ran at tag `main-run-v1`; check it out to rebuild the
prompts of the paper, because later commits verbalise some postulates differently (see
[`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md)). The plan was not deposited in an external registry, so the paper calls these
analyses *prespecified*.

| Analysis | Script |
|---|---|
| H1–H3, prespecified sensitivity analyses, diagnostics | `scripts/main_analysis.py` |
| Mixed-effects models (lme4) | `scripts/main_glmm.R` |
| Robustness to wording (W1/W2/W3) | `scripts/wording_analysis.py` |
| Component ablations | `scripts/ablation_analysis.py`, `scripts/exploratory/ablations_three_models.py` |
| Exploratory analyses | `scripts/exploratory/` |
| Expert reviews and NLG audit | `scripts/make_review_sheet.py`, `scripts/make_nlg_audit_sheet.py`, `scripts/nlg_sensitivity.py` |
| Contamination check (OLMo training data) | `scripts/contamination_check.py` |
| Paper tables | `scripts/paper_tables.py` |

## Benchmark versions

* **v1.0** — the benchmark evaluated in the paper: `data/benchmark/fgkb_reason_main_v1.0.jsonl.gz`.
* **v1.1** — corrected verbalisation, in preparation. The approved lexicon fixes are in `data/extension/lexicon_fixes_v1_1.json`.

## Data availability

The benchmark, the human-authored questions, the predictions of the three models and the expert annotations are in
`data/` and `docs/`. [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md) describes every file and the script behind each result
of the paper. The accuracy figures can be checked without the knowledge base or a GPU:

```bash
python scripts/exploratory/check_tables.py data/predictions data/benchmark/fgkb_reason_main_v1.0.jsonl.gz
```

The FunGramKB export is **not** included (`data/raw/` and `data/processed/` are git-ignored); it can be requested
from the FunGramKB project at <https://fungramkb.ucam.edu>. Concepts authored for this study are in `data/extension/`.

## Citation

This section will point to the paper once it is published. Until then, please cite the archive, [doi:10.5281/zenodo.23271854](https://doi.org/10.5281/zenodo.23271854) — GitHub's *Cite this
repository* button gives the full reference from `CITATION.cff`.

## Licence

* **Code:** [Apache-2.0](LICENSE).
* **Data** (`docs/`, `data/`): [CC BY 4.0](LICENSE-DATA).
* The FunGramKB export itself is not included and is not covered by these licences.
