"""P2 evidence: identical feature vectors that carry different labels (label noise or under-specified features).

    python -m src.label_conflicts   -> results/tables/T11_label_conflicts.md
"""
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd  # noqa: E402
from src import config as C, data as D  # noqa: E402


def conflicts(df, feats, label):
    h = pd.util.hash_pandas_object(df[feats], index=False)
    g = pd.DataFrame({"h": h.values, "y": df[label].values})
    n_lab = g.groupby("h")["y"].nunique()
    bad = n_lab[n_lab > 1].index
    rows = g["h"].isin(bad)
    return len(df), int(g["h"].nunique()), int(len(bad)), float(rows.mean())


out = ["### T11 – P2: identical feature vectors with conflicting labels", "",
       "| Dataset | Label | Records | Distinct feature vectors | Vectors with > 1 label | Records affected |",
       "|---|---|---|---|---|---|"]
kdd = D.load_kdd_train(dedup=True)
for lab in ["binary", "family"]:
    n, u, b, r = conflicts(kdd, D.KDD_COLS, lab)
    out.append(f"| KDD99 (de-duplicated) | {lab} | {n:,} | {u:,} | {b:,} | {100*r:.2f} % |")
tr, te = D.load_unsw_partition()
pool = pd.concat([tr, te], ignore_index=True)
feats = D.unsw_feature_cols(pool)
for lab in ["binary", "family"]:
    n, u, b, r = conflicts(pool, feats, lab)
    out.append(f"| UNSW-NB15 partition (pooled) | {lab} | {n:,} | {u:,} | {b:,} | {100*r:.2f} % |")
out += ["", "A record is affected when another record has exactly the same feature values but a different label. "
        "No classifier can be right on both, so these records bound the achievable accuracy and show that the "
        "labels (or the features) are not fully reliable.", ""]
C.TABLES.mkdir(parents=True, exist_ok=True)
(C.TABLES / "T11_label_conflicts.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
