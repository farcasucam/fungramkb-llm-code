"""Share of yes/no items whose Dense context contains the whole derivation (same criterion as translation_and_evidence.py).

    PYTHONPATH=<fungramkb-llm-code>/src python dense_evidence.py KB.json BENCH.jsonl DENSE_CONTEXTS.json main.jsonl

DENSE_CONTEXTS.json maps item id -> [system, prompt, tokens], built with ContextBuilder.build("R1", item) and the E5 encoder.
"""
import collections, json, sys
from fgkb_llm.bench.deep import proof
from fgkb_llm.bench.schema import read_jsonl
from fgkb_llm.conditions.prompts import ContextBuilder
from fgkb_llm.corel.facts import Prop
from fgkb_llm.corel.nlg import sentence
from fgkb_llm.corel.verbalize import _HEDGE, verbalise_fact, verbalise_isa
from fgkb_llm.kb.loaders import load_json

kb, bench, contexts, main = sys.argv[1:5]
ctx = ContextBuilder(load_json(kb), budget_tokens=1500)
text = json.load(open(contexts, encoding="utf-8"))
ok = collections.defaultdict(dict)
for r in map(json.loads, open(main, encoding="utf-8")):
    if r["condition"] in ("R1", "G2"):
        ok[r["model"], r["condition"]][r["item_id"]] = r["pred"] == r["gold"]
full, support, n = set(), set(), set()
for it in read_jsonl(bench):
    if it.id not in next(iter(ok.values())) or it.gold == "undetermined":
        continue
    cb = ctx.for_item(it)
    prop = Prop(*it.meta["prop"])
    steps = proof(cb.reasoner, it.focus_concepts[0], prop)["steps"]
    chain = {verbalise_isa(cb.kb, s[1], s[2], it.lang) for s in steps if s[0] == "isa" and not s[2].startswith("#")}
    anc = next(s for s in steps if s[0] == "postulate")[1]
    f = next(f for f in cb.reasoner.facts_by_concept[anc] if f.prop.key == prop.key)
    post = (sentence(cb.kb, f.concept, f.prop, negated=f.negated, lang=it.lang, hedge=_HEDGE[(it.lang, f.strict)])
            if f.prop.subj_role else verbalise_fact(cb.kb, f, it.lang))
    lines = set(text[it.id][1].split("\n"))
    n.add(it.id)
    if post in lines:
        support.add(it.id)
        if chain <= lines:
            full.add(it.id)
print(f"items {len(n)}, supporting postulate {len(support) / len(n):.3f}, whole derivation {len(full) / len(n):.3f}")
for (m, c), v in sorted(ok.items()):
    acc = lambda s: sum(v[i] for i in s) / max(1, len(s))
    print(m, c, f"with derivation in Dense {acc(full):.3f} (n={len(full)}), without {acc(n - full):.3f} (n={len(n - full)})")
