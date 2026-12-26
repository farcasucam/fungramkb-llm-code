"""Sensitivity to the 100 clusters whose twin item is in the dev split.

    PYTHONPATH=<fungramkb-llm-code>/src;scripts python one_language_clusters.py KB.json BENCH.jsonl main_long.csv
"""
import sys
import numpy as np, pandas as pd
from scipy import stats
from fgkb_llm.bench.schema import read_jsonl
from fgkb_llm.pipeline.neurosymbolic import NeuroSymbolic
from fgkb_llm.conditions.prompts import ContextBuilder
from fgkb_llm.kb.loaders import load_json
from rulequery import RuleQuery

kb, bench, main_long = sys.argv[1:4]
long = pd.read_csv(main_long)
n = long.groupby("pair_id").item_id.nunique()
one = set(n[n == 1].index)
wide = long.pivot_table(index=["model", "item_id", "pair_id"], columns="condition", values="correct").reset_index()
print(len(one), "one-language clusters")
for model, q in wide[~wide.pair_id.isin(one)].groupby("model"):
    for a, b in (("G2", "B1"), ("G2", "G1"), ("G2", "G3"), ("G2", "G4"), ("G2", "R1"), ("N1P2", "G2")):
        d = (q[a] - q[b]).groupby(q.pair_id).mean()
        print(model, f"{a}-{b} {100 * d.mean():+.1f}, two-sided p={stats.ttest_1samp(d, 0).pvalue:.3g}")
rq = RuleQuery(NeuroSymbolic(ContextBuilder(load_json(kb), budget_tokens=1500), None, verify_loop=False, broad=True))
ids = set(long.item_id)
ok = {i.id: (rq.answer(i)[0] == i.gold, i.pair_id in one) for i in read_jsonl(bench) if i.id in ids}
print("RuleQuery: all %.3f, complete clusters %.3f, one-language clusters %.3f" % (
    np.mean([v for v, _ in ok.values()]), np.mean([v for v, o in ok.values() if not o]), np.mean([v for v, o in ok.values() if o])))
