"""Aggregate results/raw/*/seed*.json into tables (results/tables) and figures (figures/).

Every table cell is mean ± standard deviation over seeds. Missing experiments are skipped.
"""
from __future__ import annotations

import json
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src import config as C  # noqa: E402

C.TABLES.mkdir(parents=True, exist_ok=True)
C.FIGURES.mkdir(parents=True, exist_ok=True)

# ---- palette (dataviz reference palette, light mode) ----
BLUE, ORANGE, AQUA, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#898781"
INK, INK2, GRID, AXIS = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
    "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
    "legend.frameon": False, "axes.titlesize": 10, "axes.titlecolor": INK,
})

# ---- numbers reported in the paper (percent) ----
PAPER = {
    "kdd_cnnrf_t12": dict(accuracy=97.36, precision=98.46, recall=95.62, f1=96.27),
    "kdd_rfo_t12": dict(accuracy=89.0, precision=90.21, recall=88.16, f1=89.32),
    "kdd_pca_t12": dict(accuracy=91.20, precision=94.05, recall=90.58, f1=92.47),
    "kdd_ga_t12": dict(accuracy=93.41, precision=92.84, recall=89.38, f1=90.09),
    "kdd_t13_test": dict(accuracy=84.36, precision=78.27, recall=98.44, f1=88.65),
    "unsw_t10_test": dict(accuracy=89.12, precision=84.92, recall=97.23, f1=91.02),
    "unsw_t13_test": dict(accuracy=82.7, precision=76.61, recall=96.78, f1=86.99),
    "unsw_t11_test": dict(accuracy=67.03, precision=80.32, recall=67.00, f1=52.36),
}

# ----------------------------------------------------------------------------------------------
def load() -> pd.DataFrame:
    rows = []
    for f in sorted(C.RAW_RESULTS.glob("*/seed*.json")):
        r = json.loads(f.read_text())
        tag = f.parent.name
        for model, m in r["models"].items():
            row = dict(tag=tag, seed=r["seed"], model=model)
            row.update({k: v for k, v in m.items() if isinstance(v, (int, float)) or v is None})
            row["_info"] = r["info"]
            row["_extra"] = {k: v for k, v in m.items() if not isinstance(v, (int, float))}
            rows.append(row)
        for model, ev in (r.get("evasion") or {}).items():
            rows.append(dict(tag=tag + "#evasion", seed=r["seed"], model=model, **ev))
    return pd.DataFrame(rows)


DF = load()
if DF.empty:
    sys.exit("no results yet")
OUT_MD: list[str] = []


def sel(tag, model=None):
    d = DF[DF.tag == tag]
    return d if model is None else d[d.model == model]


def ms(tag, model, metric, pct=True, seeds=None):
    d = sel(tag, model)
    if seeds is not None:
        d = d[d.seed.isin(seeds)]
    if d.empty or metric not in d or d[metric].isna().all():
        return None
    v = d[metric].astype(float) * (100 if pct else 1)
    return float(v.mean()), float(v.std(ddof=1)) if len(v) > 1 else 0.0, len(v)


def fmt(x, digits=2):
    if x is None:
        return "–"
    mean, std, n = x
    return f"{mean:.{digits}f} ± {std:.{digits}f}"


def table(title, header, rows, name, note=None):
    md = [f"### {title}", "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    md += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    if note:
        md += ["", note]
    md.append("")
    (C.TABLES / f"{name}.md").write_text("\n".join(md), encoding="utf-8")
    pd.DataFrame(rows, columns=header).to_csv(C.TABLES / f"{name}.csv", index=False)
    OUT_MD.extend(md)


def seeds_of(tag):
    return sorted(sel(tag).seed.unique().tolist())


# ----------------------------------------------------------------------------------------------
# T1/T2 reproduction + baselines (E4)
BIN = [("accuracy", "Acc"), ("precision", "Prec"), ("recall", "Rec"), ("f1", "F1"),
       ("mcc", "MCC"), ("fpr", "FPR")]
ORDER = ["CNN-RF", "CNN-RF-select", "MLP13-RF", "CNN-softmax", "RF-paper-all", "RF-default-all",
         "HistGB", "DecisionTree", "LogReg", "GaussianNB", "Stump", "Boxplot"]
LABEL = {"CNN-RF": "CNN-RF (reading A, embedding)", "CNN-RF-select": "CNN-RF (reading B, saliency subset)",
         "MLP13-RF": "MLP13-RF (reading C, Eqs. 1–8)", "CNN-softmax": "CNN alone (softmax head)",
         "RF-paper-all": "RF, paper hyper-params, all features", "RF-default-all": "RF, sklearn default",
         "HistGB": "Hist. gradient boosting", "DecisionTree": "Decision tree", "LogReg": "Logistic regression",
         "GaussianNB": "Gaussian Naïve Bayes", "Stump": "Single-threshold stump",
         "Boxplot": "Boxplot rule (non-learning)"}


def repro_table(tag, name, title, paper_rows):
    if sel(tag).empty:
        return
    rows = []
    for key, lab in paper_rows:
        p = PAPER[key]
        rows.append([f"*Paper: {lab}*"] + [f"{p[m]:.2f}" if m in p else "–" for m, _ in BIN])
    for mdl in ORDER:
        if sel(tag, mdl).empty:
            continue
        rows.append([LABEL[mdl]] + [fmt(ms(tag, mdl, m, pct=(m != "mcc")), 2 if m != "mcc" else 4)
                                    for m, _ in BIN])
    info = sel(tag).iloc[0]["_info"]
    note = (f"Seeds {seeds_of(tag)}; train {info['n_train']:,} / val {info['n_val']:,} / test "
            f"{info['n_test']:,} records; {info['d_in']} inputs after one-hot. Percent except MCC.")
    table(title, ["Model"] + [h for _, h in BIN], rows, name, note)


repro_table("repro_kdd_binary", "T1_repro_kdd_binary",
            "T1 – Reproduction on KDD99 (binary, random 80/10/10, de-duplicated)",
            [("kdd_cnnrf_t12", "CNN-RF, Table 12"), ("kdd_rfo_t12", "RF w/o pre-processing (RFO), Table 12"),
             ("kdd_t13_test", "CNN-RF, Table 13 test")])
repro_table("repro_unsw_binary", "T2_repro_unsw_binary",
            "T2 – Reproduction on UNSW-NB15 (binary, random 80/10/10 of the pooled official partition)",
            [("unsw_t10_test", "CNN-RF, Table 10 test"), ("unsw_t13_test", "CNN-RF, Table 13 test")])
repro_table("p3t_unsw_official", "T2b_unsw_official_split",
            "T2b – UNSW-NB15 with the official training → testing partition",
            [("unsw_t10_test", "CNN-RF, Table 10 test"), ("unsw_t13_test", "CNN-RF, Table 13 test")])

# T3 multiclass
rows = []
for tag, ds in [("repro_kdd_multiclass", "KDD99 (5 classes)"), ("repro_unsw_multiclass", "UNSW-NB15 (10 classes)")]:
    for mdl in ["CNN-RF", "RF-paper-all"]:
        if sel(tag, mdl).empty:
            continue
        rows.append([ds, LABEL[mdl], fmt(ms(tag, mdl, "accuracy")), fmt(ms(tag, mdl, "macro_f1")),
                     fmt(ms(tag, mdl, "weighted_f1")), fmt(ms(tag, mdl, "mcc", False), 4)])
if rows:
    table("T3 – Multiclass reproduction (cf. paper Table 11)", ["Dataset", "Model", "Acc", "Macro-F1",
          "Weighted-F1", "MCC"], rows, "T3_multiclass",
          "Paper Table 11 (UNSW-NB15, 21 features): test accuracy 67.03 %, precision 80.32 %, recall 67.00 %, F1 52.36 %.")

# ----------------------------------------------------------------------------------------------
# E1 snooping
def classes_of(tag):
    d = sel(tag)
    return d.iloc[0]["_info"]["classes"] if not d.empty else []


rows = []
for clean, leak, ds in [("p3_clean_kdd_multiclass", "p3_leak_kdd_multiclass", "KDD99 5-class"),
                        ("p3_clean_unsw_multiclass", "p3_leak_unsw_multiclass", "UNSW-NB15 10-class")]:
    if sel(clean).empty or sel(leak).empty:
        continue
    cls = classes_of(clean)
    minority = [c for c in cls if c.lower() in ("u2r", "r2l", "worms", "shellcode", "backdoor", "analysis")]
    for mdl in ["CNN-RF", "RF-paper-all"]:
        for tag, lab in [(clean, "clean"), (leak, "leaky")]:
            copy = sel(tag).iloc[0]["_info"].get("test_rows_with_copy_in_train", 0.0)
            rows.append([ds, LABEL[mdl], lab, fmt(ms(tag, mdl, "macro_f1")), fmt(ms(tag, mdl, "accuracy"))]
                        + [", ".join(f"{c} {fmt(ms(tag, mdl, 'recall_' + c), 1)}" for c in minority)]
                        + [f"{100 * copy:.1f} %"])
if rows:
    table("T4 – E1 (P3 test snooping): scaler + re-sampling fitted before vs. after the split",
          ["Dataset", "Model", "Pipeline", "Macro-F1", "Acc", "Minority-class recall", "Test rows with an exact copy in train"],
          rows, "T4_e1_snooping")
rows = []
for clean, leak in [("p3_clean_kdd_binary", "p3_leak_kdd_binary")]:
    for mdl in ["CNN-RF", "RF-paper-all"]:
        for tag, lab in [(clean, "clean"), (leak, "leaky")]:
            if sel(tag, mdl).empty:
                continue
            rows.append(["KDD99 binary", LABEL[mdl], lab, fmt(ms(tag, mdl, "accuracy")), fmt(ms(tag, mdl, "f1"))])
if rows:
    table("T4b – E1 on the binary task", ["Dataset", "Model", "Pipeline", "Acc", "F1"], rows, "T4b_e1_binary")

# E1b duplicates
rows = []
for tag, lab in [("repro_unsw_binary", "with duplicates (paper protocol)"), ("p3_unsw_dedup", "duplicates removed before split")]:
    for mdl in ["CNN-RF", "RF-paper-all"]:
        if sel(tag, mdl).empty:
            continue
        S3 = [0, 1, 2]
        copy = sel(tag).iloc[0]["_info"].get("test_rows_with_copy_in_train")
        rows.append([lab, LABEL[mdl], fmt(ms(tag, mdl, "accuracy", seeds=S3)), fmt(ms(tag, mdl, "f1", seeds=S3)),
                     fmt(ms(tag, mdl, "mcc", False, seeds=S3), 4), f"{100 * copy:.1f} %" if copy is not None else "–"])
if rows:
    table("T4c – E1b (P3/P1): UNSW-NB15 random split with and without duplicate records",
          ["Data", "Model", "Acc", "F1", "MCC", "Test rows whose feature vector occurs in train (seed 0)"], rows, "T4c_e1b_duplicates",
          "Seeds 0–2. After de-duplication the remaining overlap is identical feature vectors with a different attack category (see T11).")

# E0 training budget
rows = []
for ref, e0, ds in [("repro_unsw_binary", "e0_batch128_unsw", "UNSW-NB15"), ("repro_kdd_binary", "e0_batch128_kdd", "KDD99")]:
    if sel(e0, "CNN-RF").empty:
        continue
    common = sorted(set(sel(e0, "CNN-RF").seed) & set(sel(ref, "CNN-RF").seed))
    r = [ds, ", ".join(map(str, common))]
    for m in ["accuracy", "f1"]:
        a, b = ms(ref, "CNN-RF", m, seeds=common), ms(e0, "CNN-RF", m, seeds=common)
        r += [fmt(a), fmt(b), f"{b[0] - a[0]:+.2f}"]
    r += [fmt(ms(ref, "RF-paper-all", "f1", seeds=common)), fmt(ms(e0, "CNN-RF", "reducer_epochs", False, seeds=common), 1)]
    rows.append(r)
if rows:
    table("T12 – E0: our training budget (batch 1,024, ≤ 30 epochs) vs. the paper's (batch 128, ≤ 100 epochs), CNN-RF",
          ["Dataset", "Seeds", "Acc ours", "Acc paper budget", "Δ", "F1 ours", "F1 paper budget", "Δ",
           "RF all features F1 (reference)", "Epochs used (paper budget)"], rows, "T12_e0_budget")

# ----------------------------------------------------------------------------------------------
# E2 shift
rows = []
for ref, shift, ds in [("repro_kdd_binary", "p3t_kdd_official", "KDD99: random → `corrected`"),
                       ("repro_unsw_binary", "p3t_unsw_official", "UNSW-NB15: random → official test partition"),
                       ("p3t_unswfull_random", "p3t_unswfull_temporal", "UNSW-NB15 full: random → day 2")]:
    for mdl in ["CNN-RF", "MLP13-RF", "RF-paper-all", "HistGB", "DecisionTree", "Stump", "Boxplot"]:
        if sel(shift, mdl).empty:
            continue
        r = [ds, LABEL[mdl]]
        common = sorted(set(sel(shift, mdl).seed) & set(sel(ref, mdl).seed))
        for m in ["accuracy", "f1"]:
            a, b = ms(ref, mdl, m, seeds=common), ms(shift, mdl, m, seeds=common)
            r += [fmt(a), fmt(b), f"{b[0] - a[0]:+.2f}" if a and b else "–"]
        r += [fmt(ms(shift, mdl, "mcc", False), 4), fmt(ms(shift, mdl, "recall_novel_types"))]
        rows.append(r)
if rows:
    table("T5 – E2 (P3 temporal snooping / P1): random split vs. separately collected test data",
          ["Setting", "Model", "Acc random", "Acc shift", "Δ", "F1 random", "F1 shift", "Δ", "MCC shift",
           "Recall on 17 novel KDD attack types"], rows, "T5_e2_shift")

# ----------------------------------------------------------------------------------------------
# E3 P4
rows = []
for tag, lab in [("repro_unsw_binary", "all 42 features"), ("p4_unsw_no_ttl", "without sttl, dttl, ct_state_ttl"),
                 ("p4_unsw_only_sttl", "sttl only"), ("p3t_unswfull_random", "full release, no IDs, random split"),
                 ("p4_unswfull_ids_random", "full release + IPs/ports/timestamps, random split"),
                 ("p3t_unswfull_temporal", "full release, no IDs, temporal split"),
                 ("p4_unswfull_ids_temporal", "full release + IPs/ports/timestamps, temporal split")]:
    for mdl in ["CNN-RF", "RF-paper-all", "DecisionTree", "Stump"]:
        if sel(tag, mdl).empty:
            continue
        short = {"RF-paper-all": "RF (paper hyper-params)"}.get(mdl, LABEL[mdl])
        S3 = [0, 1, 2]   # pitfall tests share seeds 0-2
        rows.append([lab, short, fmt(ms(tag, mdl, "accuracy", seeds=S3)), fmt(ms(tag, mdl, "f1", seeds=S3)),
                     fmt(ms(tag, mdl, "mcc", False, seeds=S3), 4)])
if rows:
    table("T6 – E3 (P4 spurious correlations) on UNSW-NB15", ["Feature set", "Model", "Acc", "F1", "MCC"],
          rows, "T6_e3_spurious", "Seeds 0–2 for every row.")

# top features of the paper-RF (explanation)
rows = []
for tag, ds in [("repro_kdd_binary", "KDD99"), ("repro_unsw_binary", "UNSW-NB15")]:
    d = sel(tag, "RF-paper-all")
    if d.empty:
        continue
    agg = {}
    for ex in d["_extra"]:
        for f, v in ex.get("top_features", []):
            agg.setdefault(f, []).append(v)
    top = sorted(agg.items(), key=lambda t: -np.mean(t[1]))[:8]
    rows.append([ds, ", ".join(f"{f} ({100 * np.mean(v):.1f} %)" for f, v in top)])
    stump = sel(tag, "Stump")
    if not stump.empty:
        rows.append([ds + " – stump feature", ", ".join(sorted({e.get("stump_feature") for e in stump["_extra"]}))])
    box = sel(tag, "Boxplot")
    if not box.empty:
        rows.append([ds + " – boxplot-rule feature", ", ".join(sorted({e.get("rule_feature") for e in box["_extra"]}))])
    sl = sel(tag, "CNN-RF-select")
    if not sl.empty:
        rows.append([ds + " – reading B selected features (seed 0)", ", ".join(sl.iloc[0]["_extra"].get("selected_features", []))])
if rows:
    table("T6b – What the models rely on (Gini importance of the paper-RF, mean over seeds)",
          ["Dataset", "Features"], rows, "T6b_feature_reliance")

# ----------------------------------------------------------------------------------------------
# E5 base rate
rows = []
for tag, ds in [("repro_kdd_binary", "KDD99 random"), ("p3t_kdd_official", "KDD99 `corrected`"),
                ("repro_unsw_binary", "UNSW random"), ("p3t_unsw_official", "UNSW official test"),
                ("p3t_unswfull_temporal", "UNSW full, day 2")]:
    for mdl in ["CNN-RF", "RF-paper-all"]:
        if sel(tag, mdl).empty:
            continue
        rows.append([ds, LABEL[mdl], fmt(ms(tag, mdl, "attack_share"), 1), fmt(ms(tag, mdl, "recall")),
                     fmt(ms(tag, mdl, "fpr"), 3), fmt(ms(tag, mdl, "precision")),
                     fmt(ms(tag, mdl, "precision_at_pi_0.1")), fmt(ms(tag, mdl, "precision_at_pi_0.01")),
                     fmt(ms(tag, mdl, "precision_at_pi_0.001")), fmt(ms(tag, mdl, "tpr_at_fpr_0.001")),
                     fmt(ms(tag, mdl, "pr_auc"))])
if rows:
    table("T7 – E5 (P7/P8): precision at realistic attack prevalence π",
          ["Test set", "Model", "Attack share in test", "TPR", "FPR", "Precision (test ratio)",
           "Prec. π=10 %", "Prec. π=1 %", "Prec. π=0.1 %", "TPR @ FPR=0.1 %", "PR-AUC"], rows, "T7_e5_base_rate")

# ----------------------------------------------------------------------------------------------
# E6 run time
rows = []
for tag, ds in [("repro_kdd_binary", "KDD99"), ("repro_unsw_binary", "UNSW-NB15")]:
    for mdl in ["CNN-RF", "MLP13-RF", "RF-paper-all", "HistGB", "DecisionTree", "LogReg"]:
        d = sel(tag, mdl)
        if d.empty:
            continue
        n = d["n_test"].mean()
        pt = ms(tag, mdl, "predict_time_s", False)
        cpu = ms(tag, mdl, "predict_time_cpu_s", False)
        rows.append([ds, LABEL[mdl], fmt(ms(tag, mdl, "fit_time_s", False), 1), fmt(pt, 2),
                     f"{n / pt[0]:,.0f}" if pt else "–",
                     f"{d['model_bytes'].mean() / 1e6:.1f}" if "model_bytes" in d and d["model_bytes"].notna().any() else "–",
                     fmt(ms(tag, mdl, "reducer_epochs", False), 1)])
if rows:
    table("T8 – E6 (P9): cost in operation on the same machine (i7-13650HX, 20 threads, CPU only)",
          ["Dataset", "Model", "Training time (s)", "Inference time on test set (s)", "Flows/s",
           "Model size (MB)", "Reducer epochs"], rows, "T8_e6_runtime")

# ----------------------------------------------------------------------------------------------
# E7 evasion
rows = []
ev = DF[DF.tag == "repro_unsw_binary#evasion"]
for mdl in ["CNN-RF", "RF-paper-all"]:
    d = ev[ev.model == mdl]
    if d.empty:
        continue
    f = lambda c: f"{100 * d[c].mean():.2f} ± {100 * d[c].std(ddof=1):.2f}"
    rows.append([LABEL[mdl], f("recall_clean"), f("recall_sttl"), f("recall_sttl+ct_state_ttl")])
if rows:
    table("T9 – E7 (P10): attacker sets the IP TTL of its own flows to the most common benign value (UNSW-NB15)",
          ["Model", "Attack recall, unmodified", "sttl set to benign mode", "sttl + ct_state_ttl set to benign mode"],
          rows, "T9_e7_evasion")

# ----------------------------------------------------------------------------------------------
# Three-column table (Part C)
def tri(ds, metric, paper_key, repro_tag, corr_tag, corr_label):
    p = PAPER[paper_key].get(metric)
    r = ms(repro_tag, "CNN-RF", metric, pct=(metric != "mcc"))
    c = ms(corr_tag, "CNN-RF", metric, pct=(metric != "mcc"))
    return [ds, metric, f"{p:.2f}" if p is not None else "not reported", fmt(r, 2 if metric != "mcc" else 4),
            fmt(c, 2 if metric != "mcc" else 4), corr_label]


rows = []
for metric in ["accuracy", "precision", "recall", "f1", "mcc", "fpr", "precision_at_pi_0.01"]:
    rows.append(tri("KDD99", metric, "kdd_cnnrf_t12", "repro_kdd_binary", "p3t_kdd_official",
                    "train full KDD99 → test `corrected`"))
for metric in ["accuracy", "precision", "recall", "f1", "mcc", "fpr", "precision_at_pi_0.01"]:
    corr = "corrected_unsw_official_nottl" if not sel("corrected_unsw_official_nottl").empty else "p3t_unsw_official"
    rows.append(tri("UNSW-NB15", metric, "unsw_t10_test", "repro_unsw_binary", corr,
                    "official train → test, TTL features removed" if corr.startswith("corrected") else "official train → test"))
if not sel("repro_kdd_binary").empty:
    table("T10 – Part C: reported vs. reproduced vs. pitfall-corrected (CNN-RF, binary)",
          ["Dataset", "Metric", "Reported (paper)", "Reproduced (random split)", "Pitfall-corrected", "Correction applied"],
          rows, "T10_three_column")

extra = [C.TABLES / "T0_paper_consistency.md", C.TABLES / "T11_label_conflicts.md"]
pre = [f.read_text(encoding="utf-8") for f in extra if f.exists()]
(C.TABLES / "ALL_TABLES.md").write_text("\n".join(pre[:1] + OUT_MD + pre[1:]), encoding="utf-8")
print(f"wrote {len(list(C.TABLES.glob('*.md')))} tables to {C.TABLES}")

# ==============================================================================================
# Figures
# ==============================================================================================
def save(fig, name):
    fig.savefig(C.FIGURES / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# F1: paper vs reproduced vs corrected
def fig_three_col():
    pairs = [("KDD99", "kdd_cnnrf_t12", "repro_kdd_binary", "p3t_kdd_official"),
             ("UNSW-NB15", "unsw_t10_test", "repro_unsw_binary",
              "corrected_unsw_official_nottl" if not sel("corrected_unsw_official_nottl").empty else "p3t_unsw_official")]
    if sel("repro_kdd_binary").empty:
        return
    mets = [("accuracy", "Accuracy"), ("precision", "Precision"), ("recall", "Recall"), ("f1", "F1")]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
    for ax, (ds, pk, rt, ct) in zip(axes, pairs):
        x = np.arange(len(mets)); w = 0.26
        for j, (lab, col, getter) in enumerate([
                ("Reported (paper)", BLUE, lambda m: (PAPER[pk][m], 0)),
                ("Reproduced, random split", ORANGE, lambda m: (ms(rt, "CNN-RF", m) or (np.nan, 0, 0))[:2]),
                ("Pitfall-corrected", AQUA, lambda m: (ms(ct, "CNN-RF", m) or (np.nan, 0, 0))[:2])]):
            vals = [getter(m) for m, _ in mets]
            ax.bar(x + (j - 1) * w, [v[0] for v in vals], w * 0.92, yerr=[v[1] for v in vals],
                   color=col, label=lab, error_kw=dict(ecolor=INK2, lw=0.8, capsize=2))
        ax.set_xticks(x, [l for _, l in mets]); ax.set_ylim(0, 105); ax.set_title(ds)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("%")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=3, fontsize=8)
    fig.suptitle("CNN-RF: paper vs. our reproduction vs. pitfall-corrected evaluation", color=INK, fontsize=10, y=1.04)
    save(fig, "F1_reported_reproduced_corrected")


# F2: baselines dot plot (F1 and MCC)
def fig_baselines():
    for tag, ds, ref in [("repro_kdd_binary", "KDD99", ("kdd_cnnrf_t12", "Table 12")),
                         ("repro_unsw_binary", "UNSW-NB15", ("unsw_t10_test", "Table 10"))]:
        if sel(tag).empty:
            continue
        mdls = [m for m in ORDER if not sel(tag, m).empty]
        fig, axes = plt.subplots(1, 2, figsize=(9, 0.32 * len(mdls) + 1.0), sharey=True)
        for ax, (metric, lab, pct) in zip(axes, [("f1", "F1 (%)", True), ("mcc", "MCC", False)]):
            vals = [ms(tag, m, metric, pct) for m in mdls]
            y = np.arange(len(mdls))[::-1]
            cols = [BLUE if m.startswith(("CNN-RF", "MLP13")) else GREY for m in mdls]
            ax.errorbar([v[0] for v in vals], y, xerr=[v[1] for v in vals], fmt="none", ecolor=INK2, lw=0.8)
            ax.scatter([v[0] for v in vals], y, s=36, c=cols, zorder=3, edgecolors="#fcfcfb", linewidths=1.5)
            ax.set_xlabel(lab); ax.grid(axis="y", visible=False)
            if metric == "f1":
                pv = PAPER[ref[0]]["f1"]
                ax.axvline(pv, color=ORANGE, lw=1.5, ls="--", zorder=1)
                ax.annotate(f"paper's CNN-RF F1 ({ref[1]}): {pv:.2f}", (pv, len(mdls) - 0.45),
                            xytext=(-6, 0), textcoords="offset points", ha="right", fontsize=7.5, color=ORANGE)
            for yy, v in zip(y, vals):
                ax.annotate(f"{v[0]:.2f}" if pct else f"{v[0]:.3f}", (v[0], yy), xytext=(5, 3),
                            textcoords="offset points", fontsize=7, color=INK2)
        axes[0].set_yticks(np.arange(len(mdls))[::-1], [LABEL[m] for m in mdls])
        fig.suptitle(f"{ds}: the paper's method (blue) vs. simple baselines (grey), same split and seeds",
                     color=INK, fontsize=10)
        save(fig, f"F2_baselines_{ds.replace('-', '').lower()}")


# F3: shift
def fig_shift():
    sets = [("KDD99\nrandom → corrected", "repro_kdd_binary", "p3t_kdd_official"),
            ("UNSW-NB15\nrandom → official test", "repro_unsw_binary", "p3t_unsw_official"),
            ("UNSW-NB15 full\nrandom → day 2", "p3t_unswfull_random", "p3t_unswfull_temporal")]
    sets = [s for s in sets if not sel(s[2], "CNN-RF").empty]
    if not sets:
        return
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    for ax, (metric, lab, pct) in zip(axes, [("f1", "F1 (%)", True), ("mcc", "MCC", False)]):
        x = np.arange(len(sets)); w = 0.36
        for j, (name, col, idx) in enumerate([("Random split (paper protocol)", ORANGE, 1),
                                               ("Separately collected test data", BLUE, 2)]):
            vals = [ms(s[idx], "CNN-RF", metric, pct) or (np.nan, 0, 0) for s in sets]
            ax.bar(x + (j - 0.5) * w, [v[0] for v in vals], w * 0.92, yerr=[v[1] for v in vals], color=col,
                   label=name, error_kw=dict(ecolor=INK2, lw=0.8, capsize=2))
        ax.set_xticks(x, [s[0] for s in sets], fontsize=8); ax.set_ylabel(lab); ax.grid(axis="x", visible=False)
        ax.set_ylim(0, 105 if pct else 1.05)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=8)
    fig.suptitle("E2: CNN-RF under a random split vs. test data collected separately", color=INK, fontsize=10)
    save(fig, "F3_shift")


# F4: base rate curve
def fig_base_rate():
    curves = [("repro_kdd_binary", "KDD99, random split", ORANGE, "-"),
              ("p3t_kdd_official", "KDD99, `corrected` test set", ORANGE, "--"),
              ("repro_unsw_binary", "UNSW-NB15, random split", BLUE, "-"),
              ("p3t_unsw_official", "UNSW-NB15, official test", BLUE, "--")]
    curves = [c for c in curves if not sel(c[0], "CNN-RF").empty]
    if not curves:
        return
    pis = np.logspace(-4, np.log10(0.5), 200)
    fig, ax = plt.subplots(figsize=(6, 3.4))
    for tag, lab, col, ls in curves:
        d = sel(tag, "CNN-RF")
        tpr, fpr = d["recall"].mean(), d["fpr"].mean()
        prec = tpr * pis / (tpr * pis + fpr * (1 - pis))
        ax.plot(pis * 100, prec * 100, color=col, ls=ls, lw=2, label=f"{lab} (TPR {100*tpr:.1f} %, FPR {100*fpr:.2f} %)")
    for p in [0.1, 1, 10]:
        ax.axvline(p, color=AXIS, lw=0.8, zorder=0)
    ax.set_xscale("log"); ax.set_xlabel("Attack prevalence in monitored traffic (%)  [log scale]")
    ax.set_ylabel("Expected precision of alarms (%)"); ax.set_ylim(0, 102)
    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    ax.set_title("E5: share of CNN-RF alarms that are real attacks, as attacks become rare", loc="left")
    save(fig, "F4_base_rate")


# F5: TTL artifact
def fig_ttl():
    try:
        from src import data as D
        tr, te = D.load_unsw_partition()
    except Exception as e:  # pragma: no cover
        print("skip F5:", e); return
    df = pd.concat([tr, te])
    fig, ax = plt.subplots(figsize=(6, 3))
    vals = sorted(df["sttl"].unique())
    share_n = df[df.binary == 0]["sttl"].value_counts(normalize=True)
    share_a = df[df.binary == 1]["sttl"].value_counts(normalize=True)
    top = sorted(set(share_n[share_n >= 0.01].index) | set(share_a[share_a >= 0.01].index))
    x = np.arange(len(top)); w = 0.38
    for j, (lab, col, b) in enumerate([("Normal", BLUE, 0), ("Attack", ORANGE, 1)]):
        share = df[df.binary == b]["sttl"].value_counts(normalize=True).reindex(top).fillna(0) * 100
        ax.bar(x + (j - 0.5) * w, share.values, w * 0.92, color=col, label=lab)
    ax.set_xticks(x, [str(int(v)) for v in top]); ax.set_xlabel("Source TTL value (sttl)")
    ax.set_ylabel("% of records in class"); ax.grid(axis="x", visible=False); ax.legend(fontsize=8)
    ax.set_title("UNSW-NB15: source TTL nearly separates the classes (testbed artifact)", loc="left")
    save(fig, "F5_ttl_artifact")


# F6: E1 per-class recall
def fig_e1():
    clean, leak = "p3_clean_kdd_multiclass", "p3_leak_kdd_multiclass"
    if sel(clean, "CNN-RF").empty or sel(leak, "CNN-RF").empty:
        return
    cls = classes_of(clean)
    fig, ax = plt.subplots(figsize=(6, 3))
    x = np.arange(len(cls)); w = 0.38
    for j, (tag, lab, col) in enumerate([(clean, "Clean: fit on training data only", BLUE),
                                         (leak, "Leaky: scaler + re-sampling before split", ORANGE)]):
        vals = [ms(tag, "CNN-RF", "recall_" + c) or (np.nan, 0, 0) for c in cls]
        ax.bar(x + (j - 0.5) * w, [v[0] for v in vals], w * 0.92, yerr=[v[1] for v in vals], color=col,
               label=lab, error_kw=dict(ecolor=INK2, lw=0.8, capsize=2))
    ax.set_xticks(x, cls); ax.set_ylabel("Recall (%)"); ax.set_ylim(0, 105); ax.grid(axis="x", visible=False)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    ax.set_title("E1: per-class recall of CNN-RF on KDD99 (5 classes)", loc="left")
    save(fig, "F6_e1_snooping")


# F7: evasion
def fig_evasion():
    ev = DF[DF.tag == "repro_unsw_binary#evasion"]
    if ev.empty:
        return
    conds = [("recall_clean", "Unmodified"), ("recall_sttl", "sttl → benign mode"),
             ("recall_sttl+ct_state_ttl", "sttl + ct_state_ttl\n→ benign mode")]
    fig, ax = plt.subplots(figsize=(6, 3))
    x = np.arange(len(conds)); w = 0.38
    for j, (mdl, col) in enumerate([("CNN-RF", BLUE), ("RF-paper-all", GREY)]):
        d = ev[ev.model == mdl]
        ax.bar(x + (j - 0.5) * w, [100 * d[c].mean() for c, _ in conds], w * 0.92,
               yerr=[100 * d[c].std(ddof=1) for c, _ in conds], color=col, label=LABEL[mdl],
               error_kw=dict(ecolor=INK2, lw=0.8, capsize=2))
    ax.set_xticks(x, [l for _, l in conds]); ax.set_ylabel("Attack recall (%)"); ax.set_ylim(0, 105)
    ax.grid(axis="x", visible=False); ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    ax.set_title("E7: evasion by changing the IP TTL of attack traffic (UNSW-NB15)", loc="left")
    save(fig, "F7_evasion")


for f in [fig_three_col, fig_baselines, fig_shift, fig_base_rate, fig_ttl, fig_e1, fig_evasion]:
    try:
        f()
    except Exception as e:
        print(f"figure {f.__name__} failed: {e}")
print(f"wrote {len(list(C.FIGURES.glob('*.png')))} figures to {C.FIGURES}")
