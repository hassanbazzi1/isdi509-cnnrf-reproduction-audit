"""Internal-consistency check of the numbers reported in the paper (Task 3).

For binary metrics computed on ONE test set, accuracy, precision and recall fix the attack share p:
    error = 1 - acc = p * [(1 - R) + R * (1 - P) / P]   ->   p = (1 - acc) / [(1 - R) + R (1 - P) / P]
and F1 must equal 2PR / (P + R). Rows of the same figure/table that imply different p cannot come from the
same test set (unless the metrics are macro-averaged, which the paper does not say).

    python -m src.paper_consistency      -> results/tables/T0_paper_consistency.md
"""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as C  # noqa: E402

ROWS = [  # source, method, accuracy, precision, recall, F1 (all %)
    ("Figs. 5-8 (KDD99)", "Proposed CNN-RF", 97.2, 99.3, 92.12, 94.99),
    ("Figs. 5-8 (KDD99)", "NBFS", 95.1, 97.01, 51.98, 67.69),
    ("Figs. 5-8 (KDD99)", "C4.5", 86.29, 97.2, 78.0, 86.55),
    ("Figs. 5-8 (KDD99)", "NBTree", 82.02, 91.3, 75.0, 82.35),
    ("Table 12 (KDD99)", "Proposed CNN-RF", 97.36, 98.46, 95.62, 96.27),
    ("Table 12 (KDD99)", "RFO (RF, no pre-processing)", 89.0, 90.21, 88.16, 89.32),
    ("Table 12 (KDD99)", "GA", 93.41, 92.84, 89.38, 90.09),
    ("Table 12 (KDD99)", "PCA", 91.20, 94.05, 90.58, 92.47),
    ("Table 13 (KDD99, test)", "Proposed CNN-RF", 84.36, 78.27, 98.44, 88.65),
    ("Table 13 (UNSW-NB15, test)", "Proposed CNN-RF", 82.7, 76.61, 96.78, 86.99),
    ("Table 10 (UNSW-NB15, test)", "Proposed", 89.12, 84.92, 97.23, 91.02),
    ("Table 10 (UNSW-NB15, test)", "NBFS", 87.81, 82.55, 98.08, 89.25),
    ("Table 10 (UNSW-NB15, test)", "C4.5", 80.61, 74.33, 98.41, 85.23),
    ("Table 10 (UNSW-NB15, test)", "NBTree", 84.19, 80.16, 95.21, 87.24),
    ("Table 10 (UNSW-NB15, test)", "SVM", 63.52, 61.20, 89.26, 72.19),
    ("Table 11 (UNSW-NB15, test)", "Proposed", 67.03, 80.32, 67.00, 52.36),
]


def implied_prevalence(acc, p, r):
    acc, p, r = acc / 100, p / 100, r / 100
    denom = (1 - r) + r * (1 - p) / p
    return (1 - acc) / denom if denom > 0 else float("nan")


def main():
    lines = ["### T0 – Internal consistency of the paper's reported numbers", "",
             "| Source | Method | Acc | Prec | Rec | F1 reported | F1 = 2PR/(P+R) | Implied attack share of test set |",
             "|---|---|---|---|---|---|---|---|"]
    for src, m, acc, p, r, f1 in ROWS:
        f1c = 200 * p * r / (p + r) / 100
        prev = implied_prevalence(acc, p, r)
        flag = " ⚠" if abs(f1c - f1) > 0.5 else ""
        lines.append(f"| {src} | {m} | {acc:.2f} | {p:.2f} | {r:.2f} | {f1:.2f} | {f1c:.2f}{flag} | {100 * prev:.1f} % |")
    lines += ["", "⚠ = reported F1 differs from the harmonic mean of the reported precision and recall by more "
              "than 0.5 points. The implied attack share assumes binary attack-class metrics on a single test "
              "set; different shares within one figure or table mean the rows cannot share a test set "
              "(or the metrics are averaged in an unstated way).", ""]
    C.TABLES.mkdir(parents=True, exist_ok=True)
    (C.TABLES / "T0_paper_consistency.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
