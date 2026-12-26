"""Component ablations of Postulates in the three models, and exact precision of the yes/no verdicts.

    python ablations_three_models.py main.jsonl main_s4.jsonl rev_s4.jsonl

Differences are means over twin clusters, with 95 % cluster-bootstrap intervals and two-sided t-tests.
"""
import json, sys
import numpy as np
import pandas as pd
from scipy import stats

B = 5000
KEYS = ("item_id", "model", "condition", "gold", "pred", "pair_id", "fallback")


def load(path):
    with open(path, encoding="utf-8") as f:
        return pd.DataFrame([{k: r.get(k) for k in KEYS} for r in map(json.loads, f)])


def contrast(q):
    x = 100 * (q.ok - q.full).groupby(q.pair_id).mean().values
    b = np.random.default_rng(0).choice(x, (B, len(x))).mean(1)
    lo, hi = np.percentile(b, [2.5, 97.5])
    return x.mean(), lo, hi, stats.ttest_1samp(x, 0).pvalue, len(x)


def holm(p):
    order, out, top = np.argsort(p), np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        top = max(top, min(1.0, (len(p) - rank) * p[i]))
        out[i] = top
    return out


main = load(sys.argv[1]).drop_duplicates(["model", "condition", "item_id"], keep="last")
main["ok"] = (main.pred == main.gold).astype(int)
abl = pd.concat([load(f) for f in sys.argv[2:]])
abl["ok"] = (abl.pred == abl.gold).astype(int)
abl[["base", "ablation"]] = abl.model.str.split("@", n=1, expand=True)
full = main[main.condition == "G2"][["model", "item_id", "ok"]].rename(columns={"model": "base", "ok": "full"})
w = abl.merge(full, on=["base", "item_id"], validate="many_to_one")
assert len(w) == len(abl)
w["block"] = w.item_id.str.extract(r"^main-([a-z_]+)-")[0]

rows = []
for (m, a), q in w.groupby(["base", "ablation"]):
    rows.append((m, a, "all", *contrast(q)))
    rows += [(m, a, k, *contrast(z)) for k, z in q.groupby("block")]
t = pd.DataFrame(rows, columns=["model", "ablation", "block", "diff", "lo", "hi", "p", "clusters"])
blocks = t.block != "all"
t.loc[blocks, "p_holm"] = holm(t.loc[blocks, "p"].values)
print(t.round(4).to_string(index=False))
print("smallest Holm-corrected p over", blocks.sum(), "block comparisons:", round(t.p_holm.min(), 3))

print("\nPrecision of the yes/no verdicts (fallback answers excluded)")
for (m, c), q in main[main.condition.isin(["G2", "N1P2", "N1R"])].groupby(["model", "condition"]):
    q = q[q.fallback != True]  # noqa: E712 (the column holds None as well)
    v = q.pred.isin(["yes", "no"])
    n = pd.DataFrame({"p": q.pair_id, "v": v.astype(int), "ok": (v & (q.pred == q.gold)).astype(int)}).groupby("p").sum().values
    b = n[np.random.default_rng(0).integers(0, len(n), (B, len(n)))].sum(1)
    lo, hi = np.percentile(b[:, 1] / b[:, 0], [2.5, 97.5])
    print(f"{m} {c}: {n[:, 1].sum()}/{n[:, 0].sum()} = {n[:, 1].sum() / n[:, 0].sum():.3f} [{lo:.3f}, {hi:.3f}]")
