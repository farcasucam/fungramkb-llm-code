"""Recomputes the accuracy figures of the paper from the released predictions alone (no knowledge base, no GPU).

    python check_tables.py PREDICTIONS_DIR BENCH.jsonl[.gz]
"""
import collections, gzip, json, sys
from pathlib import Path

op = lambda p: (gzip.open if str(p).endswith(".gz") else open)(p, "rt", encoding="utf-8")
d = Path(sys.argv[1])
rows = lambda n: map(json.loads, op(d / f"{n}.jsonl.gz"))
MODELS = ["qwen2.5-7b-instruct-bf16", "llama3.1-8b-instruct-bf16", "olmo3-7b-instruct-bf16"]
main = {(r["model"], r["condition"], r["item_id"]): r for r in rows("main")}
ids = {k[2] for k in main}
bench = {b["id"]: b for b in map(json.loads, op(sys.argv[2])) if b["id"] in ids}
assert all(r["gold"] == bench[r["item_id"]]["gold"] for r in main.values())
acc = lambda m, c, keep: [main[m, c, i]["pred"] == bench[i]["gold"] for i in ids if keep(bench[i])]
mean = lambda v: f"{sum(v) / len(v):.3f}"
print("Accuracy on the analysis set,", len(ids), "items")
for m in MODELS:
    print(" ", m, " ".join(f"{c}={mean(acc(m, c, lambda b: True))}" for c in ("B1", "G1", "G3", "G4", "R1", "G2", "N1R", "N1P2")))
print("Accuracy by block (B1, G2, N1P2)")
block = lambda b: b["meta"]["block"] + ("" if "factual_gold" not in b["meta"] else ":control" if b["meta"]["factual_gold"] == b["gold"] else ":affected")
for k, n in sorted(collections.Counter(map(block, bench.values())).items()):
    print(f"  {k} ({n})", " | ".join(" ".join(mean(acc(m, c, lambda b: block(b) == k)) for c in ("B1", "G2", "N1P2")) for m in MODELS))
print("By reference answer: accuracy yes/no, accuracy undetermined, coverage yes/no, precision")
for m in MODELS:
    for c in ("B1", "G2", "N1P2"):
        r = [main[m, c, i] for i in ids]
        det = [x for x in r if x["gold"] != "undetermined"]
        v = [x for x in r if x["pred"] in ("yes", "no")]
        print(" ", m, c, mean([x["pred"] == x["gold"] for x in det]), mean([x["pred"] == x["gold"] for x in r if x["gold"] == "undetermined"]),
              mean([x["pred"] in ("yes", "no") for x in det]), mean([x["pred"] == x["gold"] for x in v]))
w = {(r["model"], r["condition"], r["item_id"]): r["pred"] == r["gold"] for r in rows("wordings")}
w3 = {k[2].split("@")[0] for k in w if k[2].endswith("w3")}
common = sorted(w3 & ids)
print("Accuracy by wording (W1, W2, W3),", len(common), "items")
for m in MODELS:
    for c in ("B1", "G3", "G2", "N1P2"):
        print(" ", m, c, mean([main[m, c, i]["pred"] == main[m, c, i]["gold"] for i in common]), *(mean([w[m, c, f"{i}@{x}"] for i in common]) for x in ("w2", "w3")))
