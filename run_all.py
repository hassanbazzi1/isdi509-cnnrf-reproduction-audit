"""Run every experiment of the project (reproduction + pitfall tests), then build tables and figures.

    python run_all.py                 # everything (skips seeds that already have results)
    python run_all.py --only repro    # experiments whose tag starts with "repro"
    python run_all.py --list          # show the registry
    python run_all.py --seeds 0 1 2   # fewer seeds (the brief requires >= 3)

Each entry is one configuration flag set passed to `python -m src.run`. The reproduction pipeline is
the entry with no pitfall flag; every pitfall test differs from it by the flags shown.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

ALL = ["CNN-RF", "CNN-RF-select", "MLP13-RF", "CNN-softmax", "RF-paper-all", "RF-default-all",
       "DecisionTree", "LogReg", "GaussianNB", "HistGB", "Stump", "Boxplot"]
CORE = ["CNN-RF", "RF-paper-all"]
PITFALL_SEEDS = ["0", "1", "2"]   # pitfall tests and multiclass: 3 seeds (the brief's minimum)
FULL_SEED_TAGS = {"repro_kdd_binary", "repro_unsw_binary"}   # main reproduction: all 5 seeds

REGISTRY = [
    # ---- Task 2: reproduction (+ E4 baselines, E6 run time, E7 evasion share these runs) -------
    ("repro_kdd_binary",       "Reproduction, KDD99, binary, random 80/10/10",
     ["--dataset", "kdd", "--task", "binary", "--models", *ALL]),
    ("repro_unsw_binary",      "Reproduction, UNSW-NB15, binary, random 80/10/10 (+E7 evasion)",
     ["--dataset", "unsw", "--task", "binary", "--evasion", "--models", *ALL]),
    ("repro_kdd_multiclass",   "Reproduction, KDD99, 5 classes",
     ["--dataset", "kdd", "--task", "multiclass", "--models", *CORE]),
    ("repro_unsw_multiclass",  "Reproduction, UNSW-NB15, 10 classes",
     ["--dataset", "unsw", "--task", "multiclass", "--models", *CORE]),
    # ---- E1: P3 test snooping (scaler + re-sampling before the split) ------------------------
    ("p3_clean_kdd_multiclass", "E1 clean: re-sample training data only",
     ["--dataset", "kdd", "--task", "multiclass", "--resample", "--models", *CORE]),
    ("p3_leak_kdd_multiclass",  "E1 leaky: scaler + re-sampling on all data before split",
     ["--dataset", "kdd", "--task", "multiclass", "--resample", "--leak", "--models", *CORE]),
    ("p3_clean_unsw_multiclass", "E1 clean (UNSW-NB15)",
     ["--dataset", "unsw", "--task", "multiclass", "--resample", "--models", *CORE]),
    ("p3_leak_unsw_multiclass",  "E1 leaky (UNSW-NB15)",
     ["--dataset", "unsw", "--task", "multiclass", "--resample", "--leak", "--models", *CORE]),
    ("p3_clean_kdd_binary",    "E1 clean, binary",
     ["--dataset", "kdd", "--task", "binary", "--resample", "--models", *CORE]),
    ("p3_leak_kdd_binary",     "E1 leaky, binary",
     ["--dataset", "kdd", "--task", "binary", "--resample", "--leak", "--models", *CORE]),
    ("p3_unsw_dedup",          "E1b UNSW-NB15: duplicate records removed before the random split",
     ["--dataset", "unsw", "--task", "binary", "--dedup", "--models", *CORE]),
    # ---- E2: P3 temporal snooping / P1 (separately collected test data) ----------------------
    ("p3t_kdd_official",       "E2 KDD99: train on kddcup.data, test on later `corrected` set",
     ["--dataset", "kdd", "--task", "binary", "--split", "official",
      "--models", "CNN-RF", "MLP13-RF", "RF-paper-all", "HistGB", "DecisionTree", "Stump", "Boxplot"]),
    ("p3t_unsw_official",      "E2 UNSW-NB15: official training -> testing partition",
     ["--dataset", "unsw", "--task", "binary", "--split", "official",
      "--models", "CNN-RF", "MLP13-RF", "RF-paper-all", "HistGB", "DecisionTree", "Stump", "Boxplot"]),
    ("p3t_unswfull_random",    "E2 UNSW-NB15 full release, random split (reference for temporal)",
     ["--dataset", "unsw_full", "--task", "binary", "--split", "random", "--models", *CORE]),
    ("p3t_unswfull_temporal",  "E2 UNSW-NB15 full release: train on the January capture, test on the February capture",
     ["--dataset", "unsw_full", "--task", "binary", "--split", "temporal", "--models", *CORE]),
    # ---- E3: P4 spurious correlations -----------------------------------------------------------
    ("p4_unsw_only_sttl",      "E3a UNSW-NB15: source TTL as the only feature",
     ["--dataset", "unsw", "--task", "binary", "--only", "sttl",
      "--models", "Stump", "DecisionTree", "RF-paper-all"]),
    ("p4_unsw_no_ttl",         "E3b UNSW-NB15: TTL-derived features removed",
     ["--dataset", "unsw", "--task", "binary", "--drop", "sttl", "dttl", "ct_state_ttl",
      "--models", *CORE]),
    ("p4_unswfull_ids_random", "E3c UNSW-NB15 full: + IPs, ports, timestamps, random split",
     ["--dataset", "unsw_full", "--task", "binary", "--split", "random", "--with-ids",
      "--models", "RF-paper-all"]),
    # ---- Part C: pitfall-corrected pipeline (clean fit + separate test data + no TTL artifact) -----
    ("corrected_unsw_official_nottl", "Part C UNSW-NB15: official train -> test, TTL features removed",
     ["--dataset", "unsw", "--task", "binary", "--split", "official",
      "--drop", "sttl", "dttl", "ct_state_ttl", "--models", *CORE]),
    ("e0_batch128_unsw",       "E0 sensitivity: paper training budget (batch 128, <= 100 epochs) instead of ours (1024, <= 30)",
     ["--dataset", "unsw", "--task", "binary", "--batch-size", "128", "--max-epochs", "100", "--models", "CNN-RF"]),
    ("e0_batch128_kdd",        "E0 sensitivity (KDD99): paper training budget (batch 128, <= 100 epochs)",
     ["--dataset", "kdd", "--task", "binary", "--batch-size", "128", "--max-epochs", "100", "--models", "CNN-RF"]),
    ("p4_unswfull_ids_temporal", "E3c UNSW-NB15 full: + IPs, ports, timestamps, temporal split",
     ["--dataset", "unsw_full", "--task", "binary", "--split", "temporal", "--with-ids",
      "--models", "RF-paper-all"]),
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--only", nargs="*", default=None, help="tag prefixes to run")
    p.add_argument("--skip", nargs="*", default=[], help="tag prefixes to skip")
    p.add_argument("--seeds", nargs="+", default=None)
    p.add_argument("--list", action="store_true")
    p.add_argument("--no-report", action="store_true")
    p.add_argument("--extra", nargs=argparse.REMAINDER, default=[],
                   help="flags forwarded to src.run, e.g. --extra --reducer-max-train 0")
    a = p.parse_args()
    for tag, desc, args in REGISTRY:
        if a.list:
            print(f"{tag:28s} {desc}\n{'':28s} {' '.join(args)}")
            continue
        if a.only and not any(tag.startswith(o) for o in a.only):
            continue
        if any(tag.startswith(s) for s in a.skip):
            continue
        cmd = [sys.executable, "-m", "src.run", "--tag", tag, *args]
        seeds = a.seeds or (None if tag in FULL_SEED_TAGS else PITFALL_SEEDS)
        if seeds:
            cmd += ["--seeds", *seeds]
        cmd += a.extra
        print(">>", " ".join(cmd), flush=True)
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode != 0:
            print(f"!! {tag} failed with exit code {r.returncode}", flush=True)
    if not a.list and not a.no_report:
        subprocess.run([sys.executable, "-m", "src.paper_consistency"], cwd=ROOT)   # T0 (Task 3)
        subprocess.run([sys.executable, "-m", "src.label_conflicts"], cwd=ROOT)     # T11 (P2)
        subprocess.run([sys.executable, "make_report.py"], cwd=ROOT)


if __name__ == "__main__":
    main()
