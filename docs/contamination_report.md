# Contamination check (infini-gram)

Indexes: v4_olmo-mix-1124_llama, v4_dolma-v1_7_llama, v4_dclm-baseline_llama, v4_olmo-2-0325-32b-instruct_llama. Concepts probed: 218. Query errors: 53.

## Resource names

| probe | v4_olmo-mix-1124_llama | v4_dolma-v1_7_llama | v4_dclm-baseline_llama | v4_olmo-2-0325-32b-instruct_llama |
|---|---|---|---|---|
| `FunGramKB` | 803 | 471 | 705 | 803 |
| `Functional Grammar Knowledge Base` | 4 | 6 | 4 | 4 |
| `Conceptual Representation Language` | 0 | 0 | 0 | 0 |
| `COREL meaning postulate` | 0 | 0 | 0 | 0 |
| `meaning postulate` | 1624 | 407 | 1489 | 1632 |
| `Lexical Constructional Model` | 260 | 1547 | 239 | 260 |
| `Cognicon` | 22 | 46 | 14 | 22 |
| `Onomasticon` | 19713 | 7796 | 19543 | 19733 |
| `+HUMAN_00` | 2 | 1 | 1 | {'error': 'HTTP Error 403: Forbidden'} |
| `+BE_00` | 2 | 1 | 1 | {'error': 'HTTP Error 403: Forbidden'} |
| `(x1)Theme` | 7 | 3 | 5 | {'error': 'HTTP Error 403: Forbidden'} |

Concept identifiers found in at least one index: 7 / 218.
First COREL predications found: 0 / 216.

Concept identifiers with hits: +ANIMAL_00 (1), +CORPUSCULAR_00 (1), +CRIME_00 (2), +CUSTOMER_00 (1), +HAND_00 (3), +HUMAN_00 (2), +WRONGDOER_00 (1)

## OLMo accuracy by exposure (213 items use an exposed concept)

- B1: {"exposed": [0.4225352112676056, 213], "not_exposed": [0.46026750590086546, 1271]}
- G2: {"exposed": [0.6244131455399061, 213], "not_exposed": [0.6915814319433516, 1271]}
- H1 on non-exposed items: {"n_items": 1271, "clusters": 676, "acc_a": 0.46026750590086546, "acc_b": 0.6915814319433516, "diff": 0.22485207100591717, "ci95": [0.1849112426035503, 0.26627218934911245], "p_cluster_t": 2.232195220203273e-25, "p_mcnemar_en": 2.846607678760377e-21, "discordant_en": [80, 247]}
