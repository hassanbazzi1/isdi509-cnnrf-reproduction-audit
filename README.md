# ISDI 509 – Reproducibility and ML pitfall audit

**Paper (Paper 2 of the provided list).** Azizi Doost et al., *A new intrusion detection method using
ensemble classification and feature selection*, Scientific Reports 15, 13642 (2025),
doi:10.1038/s41598-025-98604-w. Method: a neural network reduces the features (41 → 18 on KDD99,
49 → 22 on UNSW-NB15) and a Random Forest classifies.

**Audit framework.** Arp et al., *Dos and Don'ts of Machine Learning in Computer Security*, USENIX
Security 2022 (pitfalls P1–P10).

## Results at a glance

| | Paper | Reproduced (paper's protocol: random split) | Pitfall-corrected |
|---|---|---|---|
| KDD99 CNN-RF accuracy / F1 | 97.36 / 96.27 | 99.85 / 99.70 | 92.62 / 89.55 (test on `corrected`) |
| UNSW-NB15 CNN-RF accuracy / F1 | 89.12 / 91.02 | 92.52 / 94.13 | 81.86 / 85.57 (official test, no TTL fields) |

- Plain Random Forest on all features (the paper's own RF settings) beats CNN-RF on both datasets and predicts 10–16× faster.
- The paper's UNSW-NB15 numbers match the official train → test partition (implied 54–56 % attack share), not a random split.
- Pitfalls confirmed experimentally: P1, P3 (temporal split, duplicates, leaky re-sampling), P4 (source TTL alone gives 87 %), P6, P7/P8 (3–34 % real alarms at 1 % prevalence), P9, P10 (a TTL change evades 24 % of detections). P2 partly present; P5 unclear.
- Claims: 2 of 8 hold with qualifications, 6 do not (`audit/04_part_c_revised_claims.md`).

All tables: `results/tables/ALL_TABLES.md`. All figures: `figures/`.

## Repository layout

```
audit/
  01_paper_analysis.md        Task 1 – problem, method, set-up, numbered claims C1–C8, inconsistencies
  02_part_a_desk_audit.md     Task 4A – frozen desk audit (written before any experiment)
  03_part_b_preregistration.md Task 4B – hypotheses written before running the pitfall tests
  04_part_c_revised_claims.md Task 4C – after-experiment column, claim verdicts, recommendations
docs/
  open_choices.md             Task 2 – every choice the paper leaves open and what we chose
  reproducibility_analysis.md Task 3 – gaps between paper and reproduction, and their causes
src/
  config.py                   all fixed values (paper) and open choices (ours)
  data.py                     download-free loaders, de-duplication, split, one-hot + Min-Max, re-sampling
  models.py                   CNN reducer (reading A), saliency selection (B), 13-unit MLP (C), RF, baselines
  metrics.py                  binary/multiclass metrics, MCC, TPR@low FPR, precision at a base rate
  run.py                      runs ONE configuration for several seeds -> results/raw/<tag>/seed<k>.json
  paper_consistency.py        checks the paper's reported metrics for internal consistency (Task 3)
  label_conflicts.py          counts identical feature vectors with conflicting labels (P2)
run_all.py                    registry of every experiment (one flag set per pitfall test) + report
make_report.py                tables (results/tables/*.md|csv) and figures (figures/*.png) from raw results
download_data.py              fetches the public datasets into data/raw/
notebooks/colab_run_all.ipynb same pipeline on Google Colab (GPU)
```

The reproduction pipeline is the configuration with no pitfall flag. Each pitfall test differs from it
by exactly the flags listed in `run_all.py`:

| Test | Pitfall | Flags |
|---|---|---|
| E1 | P3 test snooping | `--resample` vs `--resample --leak` |
| E2 | P3 temporal snooping / P1 | `--split official` (KDD99 `corrected`, UNSW official test), `--split temporal` (UNSW capture day 2) |
| E3 | P4 spurious correlations | `--only sttl`, `--drop sttl dttl ct_state_ttl`, `--with-ids` |
| E4 | P6 baselines | extra `--models` in the reproduction runs |
| E5 | P7 / P8 | computed from every binary run (MCC, FPR, TPR@FPR, precision at π) |
| E6 | P9 | timings and model size logged in every run |
| E7 | P10 | `--evasion` (TTL manipulation against our own model) |

## How to run

```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt                      # for a GPU, install torch from pytorch.org first
python download_data.py                              # ~300 MB of public data into data/raw/
python run_all.py                                    # all experiments, 5 seeds, then tables + figures
python run_all.py --only repro                       # just the reproduction
python run_all.py --seeds 0 1 2 --extra --reducer-max-train 0   # 3 seeds, reducer on all rows (GPU)
python make_report.py                                # rebuild tables/figures from results/raw
```

Runs are resumable: a seed with an existing JSON result is skipped (use `--force` in `src.run` to redo).

## Data sources

| Dataset | Source used here | Notes |
|---|---|---|
| KDD Cup 99 `kddcup.data` (4,898,431 records) | figshare file 5976045 (the URL used by `sklearn.datasets.fetch_kddcup99`) | UCI's own server returned 403 |
| KDD Cup 99 `corrected` (311,029 records) | Hugging Face `akahana/kdd-cup-1999` (test split) | row count verified |
| UNSW-NB15 official partition (175,341 + 82,332) | Hugging Face `Mireu-Lab/UNSW-NB15` | the mirror's file names are swapped; files are identified by row count |
| UNSW-NB15 full 49-column release | Hugging Face `Mouwiya/UNSW-NB15` | 2,280,090 records in the mirror (the original release has 2,540,044); used only for E2/E3c |

UNSW-NB15: Moustafa & Slay, MilCIS 2015. KDD Cup 99: UCI KDD Archive (1999). Both are free for academic
research.

## Environment and compute

Python 3.13, PyTorch 2.15 (CPU build), scikit-learn 1.9, pandas 3.1, NumPy 2.5, Matplotlib 3.11 (pinned in
`requirements.txt`). The reported runs used an Intel i7-13650HX (20 threads), CPU only. To fit about 100
network trainings into CPU time, the reducer was trained with batch 1,024 and at most 30 epochs (the paper:
128 and 100). It used ≤ 200,000 training rows on KDD99, and a small CNN. Check E0 (`results/tables/T12_e0_budget.md`)
re-runs the paper's budget and changes no conclusion. On a GPU, pass
`--extra --batch-size 128 --max-epochs 100 --reducer-max-train 0` to `run_all.py`.

`slides_source/` holds the presentation's slide files (also published as a Slides artifact).
