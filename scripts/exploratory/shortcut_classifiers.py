"""Question-only classifiers on the analysis set, cross-validated by concept, with and without the queried concept masked.

    PYTHONPATH=<fungramkb-llm-code>/src python shortcut_classifiers.py KB.json BENCH.jsonl main_long.csv
"""
import re, sys
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC
from fgkb_llm.bench.schema import read_jsonl
from fgkb_llm.kb.loaders import load_json

kb = load_json(sys.argv[1])
ids = set(pd.read_csv(sys.argv[3]).item_id)
items = [i for i in read_jsonl(sys.argv[2]) if i.id in ids]


def mask(i):
    """Replaces the queried concept, real or invented, wherever it is named."""
    c = i.focus_concepts[0]
    names = list(kb.lemmas(c, i.lang)) if c in kb else [re.sub(r"^\W+|_\d+$", "", c).replace("_", " ")]
    text = i.question
    for n in sorted(names, key=len, reverse=True):
        text = re.sub(rf"\b{re.escape(n)}\b", "CONCEPT", text, flags=re.I)
    return text


word = lambda: TfidfVectorizer(ngram_range=(1, 3), sublinear_tf=True)
char = lambda: TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)
models = {"svm-word": lambda: make_pipeline(word(), LinearSVC()), "svm-char": lambda: make_pipeline(char(), LinearSVC()),
          "forest-word": lambda: make_pipeline(word(), RandomForestClassifier(300, random_state=0, n_jobs=6))}
for lang in ("en", "es"):
    q = [i for i in items if i.lang == lang]
    y = np.array([i.gold for i in q])
    g = [i.focus_concepts[0] for i in q]
    ex = np.array([i.meta["block"] == "exceptions" for i in q])
    print(lang, len(q), "majority", round(max(np.mean(y == c) for c in set(y)), 3))
    for masked in (False, True):
        x = [mask(i) if masked else i.question for i in q]
        for name, m in models.items():
            ok = cross_val_predict(m(), x, y, groups=g, cv=GroupKFold(5)) == y
            print(" ", "masked" if masked else "full", name, "all %.3f, exceptions %.3f, rest %.3f" % (ok.mean(), ok[ex].mean(), ok[~ex].mean()))
