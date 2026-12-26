"""Exploratory analyses of the main study: RuleQuery, quality of the SlotQuery translations, prevalence,
combination of routes, evidence in the context and length of the knowledge blocks.

    PYTHONPATH=<fungramkb-llm-code>/src python translation_and_evidence.py KB.json BENCH.jsonl WORDINGS.jsonl main_long.csv main_n1p3.jsonl

RuleQuery was developed on the dev split only and applied once to the test items.
The evidence check of WordNet needs the NLTK corpora and is not included.
"""
import collections, json, sys
from pathlib import Path

import pandas as pd
from fgkb_llm.bench.deep import proof
from fgkb_llm.bench.schema import read_jsonl
from fgkb_llm.conditions.prompts import ContextBuilder
from fgkb_llm.corel.facts import Prop, predication_to_prop
from fgkb_llm.corel.nlg import sentence
from fgkb_llm.corel.verbalize import _HEDGE, verbalise_fact, verbalise_isa
from fgkb_llm.kb.loaders import load_json
from fgkb_llm.pipeline.neurosymbolic import NeuroSymbolic

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rulequery import RuleQuery

kb, bench, wordings, long_csv, n1p3 = sys.argv[1:6]
ctx = ContextBuilder(load_json(kb), budget_tokens=1500)
ns = NeuroSymbolic(ctx, None, verify_loop=False, broad=True)
long = pd.read_csv(long_csv)
ids = set(long.item_id)
items = {i.id: i for i in read_jsonl(bench) if i.id in ids}
items.update({i.id: i for i in read_jsonl(wordings) if i.split != "dev"})
wording = lambda it: it.meta.get("wording", "w1")
gold_query = lambda it: (it.focus_concepts[0], it.meta["prop"][0], it.meta["prop"][3])


rq = RuleQuery(ns)


def rule_answer(it):
    ans, s = rq.answer(it)
    return ans, bool(s) and (s["subject"], s["event"], s["object"]) == gold_query(it)


def row(it, parser, pred, exact, fallback=False):
    return {"id": it.id, "parser": parser, "w": wording(it), "gold": it.gold, "pred": pred, "exact": exact, "fallback": fallback}


rows = [row(it, "RuleQuery", *rule_answer(it)) for it in items.values()]

# ---------------------------------------------------------------- SlotQuery translations
for r in map(json.loads, open(n1p3, encoding="utf-8")):
    it = items.get(r["item_id"])
    if it is None:
        continue
    exact, fb = False, bool(r.get("fallback"))
    if not fb:
        p, _ = ns._engine_for(it).validate(r["attempts"][-1]["query"])
        prop, neg = predication_to_prop(p)
        subj = next(x for x in p.participants if x.var == "x1").filler_concepts()[0]
        exact = (subj, prop.event, prop.filler) == gold_query(it) and not neg
    rows.append(row(it, r["model"], "undetermined" if r.get("normalised") else r["pred"], exact, fb))
t = pd.DataFrame(rows)
t["right"], t["und"], t["det"] = t.pred == t.gold, t.pred == "undetermined", t.gold != "undetermined"
print("Table: quality of the translation")
for (w, p), q in t.groupby(["w", "parser"]):
    r = q[~q.fallback]
    print(w, p, dict(n=len(q), exact=round(r.exact.sum() / len(q), 3), accidental=int((~r.exact & r.und & ~r.det).sum()),
                     missed=int((~r.exact & r.und & r.det).sum()), wrong=int((~r.und & ~r.right).sum()),
                     accuracy=round(q.right.mean(), 3), both=round((r.exact & r.right).sum() / len(q), 3),
                     precision=round(r[~r.und].right.mean(), 3)))

# paired comparison: the same items in the three wordings, and correct yes/no answers from a mismatched query
t["base"] = t.id.str.split("@").str[0]
common = set(t[t.w == "w3"].base)
print("Exact and joint on the items with all wordings:", len(common))
for (p, w), q in t[t.base.isin(common)].groupby(["parser", "w"]):
    r = q[~q.fallback]
    print(p, w, dict(n=len(q), exact=round(r.exact.sum() / len(q), 3), joint=round((r.exact & r.right).sum() / len(q), 3),
                     accuracy=round(q.right.mean(), 3), det_right_mismatch=int((r.right & r.det & ~r.exact).sum())))

# ---------------------------------------------------------------- prevalence and combination of routes
wide = long.pivot_table(index=["model", "item_id"], columns="condition", values="correct").reset_index()
wide["det"] = [items[i].gold != "undetermined" for i in wide.item_id]
m = wide.merge(t[t.w == "w1"], left_on=["model", "item_id"], right_on=["parser", "id"], suffixes=("", "_t"))
for model, q in m.groupby("model"):
    a = (q.N1P2 - q.G2)[q.det].mean()
    b = (q.N1P2 - q.G2)[~q.det].mean()
    comb = q.G2.where(q.und, q.right.astype(int))
    print(model, "yes/no %+.3f, undetermined %+.3f, break-even share %.3f" % (a, b, -a / (b - a)),
          "| combination: all %.3f, yes/no %.3f, undetermined %.3f" % (comb.mean(), comb[q.det].mean(), comb[~q.det].mean()))

# ---------------------------------------------------------------- evidence and length
E = collections.defaultdict(list)
for it in items.values():
    if wording(it) != "w1":
        continue
    cb = ctx.for_item(it)
    need = None
    if it.gold != "undetermined":
        prop = Prop(*it.meta["prop"])
        pr = proof(cb.reasoner, it.focus_concepts[0], prop)
        need = {verbalise_isa(cb.kb, s[1], s[2], it.lang) for s in pr["steps"] if s[0] == "isa" and not s[2].startswith("#")}
        anc = next(s for s in pr["steps"] if s[0] == "postulate")[1]
        f = next(f for f in cb.reasoner.facts_by_concept[anc] if f.prop.key == prop.key)
        need.add(sentence(cb.kb, f.concept, f.prop, negated=f.negated, lang=it.lang, hedge=_HEDGE[(it.lang, f.strict)])
                 if f.prop.subj_role else verbalise_fact(cb.kb, f, it.lang))
    for c in ("G1", "G2", "G4"):
        text = cb.context(c, it)
        E[c, "tokens"].append(len(text) // 4)
        if need:
            E[c, "evidence"].append(need <= set(text.split("\n")))
for k, v in E.items():
    s = pd.Series(v).astype(float)
    print(*k, f"mean {s.mean():.3f}", "" if k[1] == "evidence" else f"median {s.median()} p95 {s.quantile(.95)} max {s.max()}")
