"""Builds the Dense (R1) contexts of the analysis set, the input of dense_evidence.py. Needs the E5 encoder.

    PYTHONHASHSEED=0 PYTHONPATH=<fungramkb-llm-code>/src python build_dense_contexts.py KB.json BENCH.jsonl OUT.json
"""
import json, sys
from fgkb_llm.bench.contrast import contrast_subset
from fgkb_llm.bench.schema import read_jsonl
from fgkb_llm.conditions.prompts import ABLATIONS, ContextBuilder
from fgkb_llm.kb.loaders import load_json
from fgkb_llm.runner import make_encoder

kb, bench, out = sys.argv[1:4]
enc = make_encoder({"retriever": {"kind": "dense", "model": "intfloat/multilingual-e5-base", "device": "cpu"}})
ctx = ContextBuilder(load_json(kb), budget_tokens=1500, modules=dict(ABLATIONS["+cognicon"]), encoder=enc)
d = {}
for i in contrast_subset([i for i in read_jsonl(bench) if i.task == "deep"]):
    if i.split != "dev":
        system, prompt, info = ctx.build("R1", i)
        d[i.id] = [system, prompt, info.get("ctx_tokens", 0)]
json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False)
