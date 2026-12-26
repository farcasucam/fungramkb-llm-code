"""Postulates against Dense cut to a similar length (at most 128 tokens).

    PYTHONPATH=<fungramkb-llm-code>/src:<fungramkb-llm-code>/scripts python dense_matched_length.py main_long.csv dense_matched_length.jsonl
"""
import json, sys
import pandas as pd
from pilot_analysis import _paired

m = pd.read_csv(sys.argv[1]).pivot_table(index=["model", "item_id", "pair_id"], columns="condition", values="correct").reset_index()
d = pd.DataFrame([{"model": r["model"], "item_id": r["item_id"], "short": int(r["pred"] == r["gold"]), "tokens": r["ctx_tokens"]}
                  for r in map(json.loads, open(sys.argv[2], encoding="utf-8"))])
w = m.merge(d, on=["model", "item_id"], validate="one_to_one")
print("mean tokens:", round(w.tokens.mean(), 1))
for k, q in w.groupby("model"):
    t = _paired(dict(zip(q.item_id, q.short)), dict(zip(q.item_id, q.G2)), dict(zip(q.item_id, q.pair_id)))
    print(k, "matched-length Dense", round(q.short.mean(), 3), "Postulates", round(q.G2.mean(), 3), t)
