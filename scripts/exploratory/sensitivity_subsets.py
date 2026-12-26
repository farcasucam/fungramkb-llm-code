"""Repeats the main contrasts on subsets of the analysis set. Needs only released files.

    python sensitivity_subsets.py main_long.csv BENCH.jsonl REVIEW_RATER1.xlsx REVIEW_RATER2.xlsx

An item depends on a concept when the concept occurs in its stored derivation (IS-A chain or supporting postulate).
Export only: yes/no items that depend on no concept authored for the study.
Not rejected: items that depend on no concept whose taxonomy, postulate or lemmas were rejected by either author.
"""
import json, re, sys
import numpy as np
import openpyxl
import pandas as pd
from scipy import stats

long = pd.read_csv(sys.argv[1])
ids = set(long.item_id)
items = {b["id"]: b for b in map(json.loads, open(sys.argv[2], encoding="utf-8")) if b["id"] in ids}
sheets = [list(openpyxl.load_workbook(p)["concepts"].iter_rows(values_only=True))[1:] for p in sys.argv[3:5]]
authored = {r[0] for r in sheets[0] if r[0]}  # the review sheet lists every concept authored for the study
bad = {r[0] for s in sheets for r in s if any(str(v) == "0" for v in r[9:12])}
used = {k: set(re.findall(r"[+$#][A-Z0-9_]+", " ".join(b["meta"]["required_facts"]))) for k, b in items.items()}
size = long.groupby("pair_id").item_id.nunique()
prop = {k: "|".join(map(str, b["meta"]["prop"])) for k, b in items.items()}
wide = long.pivot_table(index=["model", "item_id", "pair_id", "lang", "block", "pilot_overlap"], columns="condition", values="correct",
                        dropna=True).reset_index()
wide["prop"] = wide.item_id.map(prop)
sub = {
    "all": wide.item_id.notna(),
    "not in the pilot": ~wide.item_id.map(lambda k: items[k]["meta"]["pilot_overlap"] in ("dev", "test", True)),
    "export only (yes/no)": wide.item_id.map(lambda k: items[k]["gold"] != "undetermined" and not used[k] & authored),
    "not rejected": wide.item_id.map(lambda k: not used[k] & bad),
    "both languages in the cluster": wide.pair_id.map(size) == 2,
    "without exceptions": wide.block != "exceptions",
    "English": wide.lang == "en",
    "Spanish": wide.lang == "es",
}
PAIRS = [("G2", "B1"), ("G2", "G1"), ("G2", "G3"), ("G2", "G4"), ("G2", "R1"), ("N1P2", "G2")]


def show(name, q, by="pair_id"):
    print(f"\n== {name}: {q.item_id.nunique()} items")
    for m, d in q.groupby("model"):
        out = []
        for a, b in PAIRS:
            x = (d[a] - d[b]).groupby(d[by]).mean().values
            lo, hi = np.percentile(np.random.default_rng(0).choice(x, (2000, len(x))).mean(1), [2.5, 97.5])
            p = stats.ttest_1samp(x, 0, alternative="two-sided" if a == "N1P2" else "greater").pvalue
            out.append(f"{a}-{b} {100 * x.mean():+.1f} [{100 * lo:.1f}, {100 * hi:.1f}] p={p:.2g}")
        print(" ", m.split("-")[0], "; ".join(out))


for name, mask in sub.items():
    show(name, wide[mask])
show("grouped by queried property", wide, "prop")
