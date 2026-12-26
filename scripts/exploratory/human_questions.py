"""Results on the human-authored questions.

    PYTHONPATH=<fungramkb-llm-code>/src python human_questions.py KB.json QUESTIONS.jsonl PREDICTIONS.jsonl

QUESTIONS.jsonl holds the 55 questions with their reference answers; other predictions are ignored.
"""
import json, sys
import numpy as np
import pandas as pd
from scipy import stats
from fgkb_llm.bench.schema import read_jsonl
from fgkb_llm.conditions.prompts import ContextBuilder
from fgkb_llm.corel.facts import predication_to_prop
from fgkb_llm.kb.loaders import load_json
from fgkb_llm.pipeline.neurosymbolic import NeuroSymbolic
from rulequery import RuleQuery

gold = {i.id: i for i in read_jsonl(sys.argv[2])}
ns = NeuroSymbolic(ContextBuilder(load_json(sys.argv[1]), budget_tokens=1500), None, verify_loop=False, broad=True)
target = lambda i: (i.focus_concepts[0], i.meta["prop"][0], i.meta["prop"][3])
row = lambda i, model, cond, pred, exact: {"id": i.id, "concept": i.focus_concepts[0], "gold": i.gold, "model": model, "cond": cond,
                                           "pred": pred, "exact": exact, "ok": int(pred == i.gold)}
rows = []
for r in map(json.loads, open(sys.argv[3], encoding="utf-8")):
    i = gold.get(r["item_id"])
    if i is None:
        continue
    exact = None
    if r["condition"] == "N1P2":
        exact = False
        if not r.get("fallback"):
            p, _ = ns._engine_for(i).validate(r["attempts"][-1]["query"])
            prop, neg = predication_to_prop(p)
            subj = next(x for x in p.participants if x.var == "x1").filler_concepts()[0]
            exact = (subj, prop.event, prop.filler) == target(i) and not neg
    rows.append(row(i, r["model"], r["condition"], r["pred"], exact))
rq = RuleQuery(ns)
for i in gold.values():
    a, s = rq.answer(i)
    rows.append(row(i, "no LLM", "RuleQuery", a, bool(s) and (s["subject"], s["event"], s["object"]) == target(i)))
t = pd.DataFrame(rows).drop_duplicates(["id", "model", "cond"], keep="last")
print("questions:", len(gold))
print(t.groupby(["model", "cond"]).ok.mean().unstack().round(3).to_string())
for m, d in t[t.model != "no LLM"].groupby("model"):
    for a, b, tail in (("G2", "B1", "greater"), ("N1P2", "G2", "two-sided")):
        w = d[d.cond.isin([a, b])].pivot_table(index=["concept", "id"], columns="cond", values="ok")
        g = (w[a] - w[b]).groupby("concept").mean().values
        lo, hi = np.percentile(np.random.default_rng(1).choice(g, (5000, len(g))).mean(1), [2.5, 97.5])
        print(f"{m} {a}-{b}: {100 * g.mean():+.1f} [{100 * lo:.1f}, {100 * hi:.1f}] p={stats.ttest_1samp(g, 0, alternative=tail).pvalue:.4f} ({len(g)} concepts)")
for (m, c), q in t[t.exact.notna()].groupby(["model", "cond"]):
    v = q[q.pred.isin(["yes", "no"])]
    det = q[q.gold != "undetermined"]
    print(f"{m} {c}: exact {q.exact.astype(bool).mean():.3f}; undecided yes/no {(det.pred == 'undetermined').sum()} of {len(det)}; correct yes/no answers {v.ok.sum()} of {len(v)}")
