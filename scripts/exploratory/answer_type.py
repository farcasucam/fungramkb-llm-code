"""Breakdown by type of gold answer (exploratory).

    python answer_type.py results/main_long.csv data/processed/fgkb_reason_main.jsonl results/main_n1p3.jsonl

N1P2 predictions are recovered from the N1P3 file: N1P3 only re-reads queries that N1P2 left undetermined.
"""
import collections, csv, json, random, sys

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
ids = {r["item_id"] for r in rows}
gold = {}
for line in open(sys.argv[2], encoding="utf-8"):
    r = json.loads(line)
    if r["id"] in ids:
        gold[r["id"]] = r["gold"]
n1p3 = [r for r in map(json.loads, open(sys.argv[3], encoding="utf-8")) if r["item_id"] in ids]


def boot(model, a, b, keep):
    cl = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if r["model"] == model and keep(gold[r["item_id"]]) and r["condition"] in (a, b):
            cl[r["pair_id"]][0] += int(r["correct"]) * (1 if r["condition"] == a else -1)
            cl[r["pair_id"]][1] += r["condition"] == a
    v = list(cl.values())
    d = lambda x: 100 * sum(i[0] for i in x) / sum(i[1] for i in x)
    random.seed(1)
    s = sorted(d(random.choices(v, k=len(v))) for _ in range(2000))
    return f"{d(v):+.1f} [{s[49]:.1f}, {s[1949]:.1f}]"


for m in sorted({r["model"] for r in rows}):
    print(m)
    for name, keep in (("yes/no", lambda g: g != "undetermined"), ("undetermined", lambda g: g == "undetermined")):
        for c in ("B1", "G2", "N1P2"):
            v = [int(r["correct"]) for r in rows if r["model"] == m and r["condition"] == c and keep(gold[r["item_id"]])]
            print(f"  {name:13s}{c:5s}{sum(v) / len(v):.3f}  (n={len(v)})")
        print("  N1P2 - G2", boot(m, "N1P2", "G2", keep))
    p = [("undetermined" if r.get("normalised") else r["pred"], r["gold"]) for r in n1p3 if r["model"] == m]
    verdicts = [x for x in p if x[0] != "undetermined"]
    print(f"  N1P2 verdict precision {sum(a == g for a, g in verdicts) / len(verdicts):.3f} ({len(verdicts)} verdicts)")
