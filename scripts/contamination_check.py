"""Contamination check: does FunGramKB material occur in OLMo's open training data?

OLMo is the one model family in the study whose training data are open. This script counts exact occurrences of
FunGramKB-specific strings in the training corpora indexed by the infini-gram API (https://api.infini-gram.io),
then asks whether OLMo answers better without knowledge (B1) on items whose concepts were found.

Probes (all exact strings, counted per index):
  resource   -- names of the resource and its formalism ("FunGramKB", "COREL", ...)
  concept_id -- every concept identifier used by the analysis items ("+THIEF_00", "$LAYERING_00")
  postulate  -- the first predication of each such concept's meaning postulate, as written in COREL

Concept identifiers and COREL predications do not occur in ordinary text, so a hit means the corpus contains
FunGramKB material (the resource website, papers or the export itself). Natural-language questions are not
probed: their n-grams occur in ordinary text and would measure frequency, not contamination.

The API needs network access (run it where api.infini-gram.io is reachable). Answers are cached in
``--cache`` so the run can be resumed. The first call lists the indexes the API offers; pass ``--indexes`` to
choose (an OLMo 3 / Dolma 3 index, if offered, should come first).

    python scripts/contamination_check.py --list-indexes
    python scripts/contamination_check.py --results results/main.jsonl \\
        --out results/contamination.json --report docs/contamination_report.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from main_analysis import _paired, analysis_items, load_rows

from fgkb_llm.kb.loaders import load_json

API = "https://api.infini-gram.io/"
DEFAULT_INDEXES = ["v4_olmo-mix-1124_llama", "v4_dolma-v1_7_llama", "v4_dclm-baseline_llama",
                   "v4_olmo-2-0325-32b-instruct_llama"]
# "COREL" and "ARTEMIS" alone are left out: they match unrelated text (CorelDRAW, the NASA programme).
RESOURCE = ["FunGramKB", "Functional Grammar Knowledge Base", "Conceptual Representation Language",
            "COREL meaning postulate", "meaning postulate", "Lexical Constructional Model", "Cognicon",
            "Onomasticon", "+HUMAN_00", "+BE_00", "(x1)Theme"]
CONCEPT_RE = re.compile(r"[+$#][A-Z0-9_]+_\d\d")
OLMO = "olmo"


def _post(payload: dict, retries: int = 6) -> dict:
    data = json.dumps(payload).encode()
    for k in range(retries):
        try:
            req = urllib.request.Request(API, data=data, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as fh:
                return json.loads(fh.read().decode())
        except (urllib.error.URLError, TimeoutError) as e:
            if k == retries - 1:
                return {"error": str(e)}
            time.sleep(2 ** k)
    return {"error": "unreachable"}


def list_indexes() -> str:
    """The API reports the valid index names when asked for an unknown one."""
    return json.dumps(_post({"index": "__unknown__", "query_type": "count", "query": "FunGramKB"}), indent=1)


class Counter:
    def __init__(self, cache: str, pause: float):
        self.path, self.pause = Path(cache), pause
        self.cache = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def count(self, index: str, query: str):
        key = f"{index}\t{query}"
        if key not in self.cache or isinstance(self.cache[key], dict):  # retry earlier errors (e.g. 403 rate limit)
            r = _post({"index": index, "query_type": "count", "query": query})
            self.cache[key] = r.get("count") if "error" not in r else {"error": r["error"]}
            time.sleep(self.pause)
            if len(self.cache) % 50 == 0:
                self.save()
        return self.cache[key]

    def save(self):
        self.path.write_text(json.dumps(self.cache), encoding="utf-8")


def first_predication(mp: str) -> str | None:
    """'+(e1: +BE_00 (x1: +THIEF_00)Theme (x2: +CRIMINAL_00)Referent) +(e2: ...)' -> first predication."""
    if not mp:
        return None
    depth, start = 0, None
    for k, ch in enumerate(mp):
        if ch == "(":
            depth += 1
            start = k if start is None else start
        elif ch == ")":
            depth -= 1
            if depth == 0 and start is not None:
                j = k + 1
                return mp[max(0, start - 1):j].strip()
    return None


def item_concepts(item) -> set[str]:
    used = set(item.focus_concepts)
    for f in item.meta.get("required_facts") or []:
        used |= set(CONCEPT_RE.findall(f))
    return {c for c in used if c[:1] in "+$"}


def run(a):
    kb = load_json(a.kb)
    items = analysis_items(a.bench)
    concepts = sorted(set().union(*(item_concepts(i) for i in items)) & set(kb.concepts))
    counter = Counter(a.cache, a.pause)
    hits = {"resource": {}, "concept_id": {}, "postulate": {}}
    for idx in a.indexes:
        for q in RESOURCE:
            hits["resource"].setdefault(q, {})[idx] = counter.count(idx, q)
        for k, cid in enumerate(concepts):
            hits["concept_id"].setdefault(cid, {})[idx] = counter.count(idx, cid)
            fp = first_predication(kb.concepts[cid].meaning_postulate or "")
            if fp:
                hits["postulate"].setdefault(cid, {"probe": fp})[idx] = counter.count(idx, fp)
            if k % 50 == 0:
                print(f"{idx}: {k}/{len(concepts)} concepts", flush=True)
        counter.save()

    def found(entry: dict) -> bool:
        return any(isinstance(v, int) and v > 0 for k, v in entry.items() if k != "probe")

    exposed_concepts = {c for c, e in hits["postulate"].items() if found(e)} | \
                       {c for c, e in hits["concept_id"].items() if found(e)}
    errors = sum(isinstance(v, dict) for e in hits["concept_id"].values() for v in e.values())
    out = {"indexes": a.indexes, "n_concepts": len(concepts), "query_errors": errors, "hits": hits,
           "exposed_concepts": sorted(exposed_concepts),
           "n_postulates_found": sum(found(e) for e in hits["postulate"].values()),
           "n_ids_found": sum(found(e) for e in hits["concept_id"].values())}

    # Exploratory: is OLMo's no-knowledge accuracy (B1) higher on items that use an exposed concept?
    if a.results:
        cluster = {i.id: i.pair_id or i.id for i in items}
        exposed_items = {i.id for i in items if item_concepts(i) & exposed_concepts}
        rows = [r for r in load_rows(a.results) if OLMO in r["model"].lower()]
        corr = defaultdict(dict)
        for r in rows:
            if r["item_id"] in cluster:
                corr[r["condition"]][r["item_id"]] = int(r["pred"] == r["gold"])
        by_exp = {}
        for c in ("B1", "G2"):
            if c in corr:
                e = [v for i, v in corr[c].items() if i in exposed_items]
                n = [v for i, v in corr[c].items() if i not in exposed_items]
                by_exp[c] = {"exposed": [float(np.mean(e)) if e else None, len(e)],
                             "not_exposed": [float(np.mean(n)) if n else None, len(n)]}
        if "B1" in corr and "G2" in corr:
            keep = {i for i in cluster if i not in exposed_items}
            by_exp["H1 on non-exposed items"] = _paired({i: v for i, v in corr["B1"].items() if i in keep},
                                                        {i: v for i, v in corr["G2"].items() if i in keep}, cluster)
        out["olmo_by_exposure"] = by_exp
        out["n_exposed_items"] = len(exposed_items)
    return out


def report(res: dict) -> str:
    idx = res["indexes"]
    lines = ["# Contamination check (infini-gram)", "",
             f"Indexes: {', '.join(idx)}. Concepts probed: {res['n_concepts']}. Query errors: {res['query_errors']}.",
             "", "## Resource names", "", "| probe | " + " | ".join(idx) + " |", "|---|" + "---|" * len(idx)]
    for q, e in res["hits"]["resource"].items():
        lines.append(f"| `{q}` | " + " | ".join(str(e.get(i)) for i in idx) + " |")
    lines += ["", f"Concept identifiers found in at least one index: {res['n_ids_found']} / {res['n_concepts']}.",
              f"First COREL predications found: {res['n_postulates_found']} / {len(res['hits']['postulate'])}.", ""]
    found = [(c, e) for c, e in res["hits"]["postulate"].items()
             if any(isinstance(v, int) and v > 0 for k, v in e.items() if k != "probe")]
    if found:
        lines += ["| concept | probe | " + " | ".join(idx) + " |", "|---|---|" + "---|" * len(idx)]
        lines += [f"| {c} | `{e['probe']}` | " + " | ".join(str(e.get(i)) for i in idx) + " |" for c, e in found]
        lines.append("")
    ids = [(c, e) for c, e in res["hits"]["concept_id"].items()
           if any(isinstance(v, int) and v > 0 for v in e.values())]
    if ids:
        lines += ["Concept identifiers with hits: "
                  + ", ".join(f"{c} ({max(v for v in e.values() if isinstance(v, int))})" for c, e in ids), ""]
    if "olmo_by_exposure" in res:
        lines += [f"## OLMo accuracy by exposure ({res['n_exposed_items']} items use an exposed concept)", ""]
        for k, v in res["olmo_by_exposure"].items():
            lines.append(f"- {k}: {json.dumps(v)}")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--list-indexes", action="store_true")
    ap.add_argument("--indexes", nargs="+", default=DEFAULT_INDEXES)
    ap.add_argument("--kb", default="data/processed/fungramkb.json")
    ap.add_argument("--bench", default="data/processed/fgkb_reason_main.jsonl")
    ap.add_argument("--results", nargs="*", default=["results/main.jsonl"])
    ap.add_argument("--cache", default="results/contamination_cache.json")
    ap.add_argument("--pause", type=float, default=0.2, help="seconds between API calls")
    ap.add_argument("--out", default="results/contamination.json")
    ap.add_argument("--report", default="docs/contamination_report.md")
    a = ap.parse_args(argv)
    if a.list_indexes:
        print(list_indexes())
        return
    res = run(a)
    Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    Path(a.report).write_text(report(res), encoding="utf-8")
    print(report(res))


if __name__ == "__main__":
    main()
