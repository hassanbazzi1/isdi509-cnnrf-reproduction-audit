# Task 3 – Reproducibility analysis

Numbers below come from `results/tables/` (mean ± s.d. over seeds) and the paper. Regenerate them with
`python make_report.py` and `python -m src.paper_consistency`.

## 1. Was enough information given to re-run the work?

| Item needed to re-run | Given in the paper? | Consequence |
|---|---|---|
| Code | No | Full re-implementation from the text |
| Data | Public datasets, but "available on request"; versions and subsets not stated | Version choice (KDD99 full vs. 10 %; UNSW-NB15 partition vs. full release) is ours |
| Feature-reducer architecture | No: "conventional"/"convolutional", Eqs. 1–8 for a 13-unit MLP, Fig. 3 without sizes | Three readings implemented (A, B, C) |
| How 41 → 18 / 49 → 22 features are obtained | No | Readings A (embedding) and B (subset) |
| Training hyper-parameters | Yes (Adam 1e-3, batch 128, 100 epochs, patience 10) | Followed; batch changed for compute (E0 checks it) |
| RF hyper-parameters | Yes, complete | Followed exactly |
| Split | Contradictory: 80/10/10 and 5-fold CV | 80/10/10 × 5 seeds |
| Pre-processing order (fit before/after split) | No | Fit on training data (E1 tests the alternative) |
| Re-sampling | "Where necessary", no method or ratio | Off; tested in E1 |
| Binary vs. multiclass, metric averaging | Not stated | Binary main task, attack class positive |
| Baseline implementations | No; citations point to unrelated papers | Replaced by standard models on the same split |
| Seeds, number of runs, variance | No | 5 seeds (3 for pitfall tests), mean ± s.d. |
| Hardware / software | Yes (Table 5) | Different hardware (CPU) |

**Verdict.** The paper does not give enough information to reproduce its numbers. The Random Forest is fully specified; everything upstream of it is not.

## 2. Are the reported numbers internally consistent?

`src/paper_consistency.py` checks each reported (accuracy, precision, recall, F1) row. For binary metrics on one test set, the first three fix the test set's attack share. F1 must equal 2PR/(P + R). Result (`results/tables/T0_paper_consistency.md`):

- **Figs. 5–8 (KDD99):** the four methods imply attack shares of 32.8 % (proposed), 9.9 % (NBFS), 56.5 % (C4.5) and 55.9 % (NBTree). They cannot have been evaluated on the same test set as binary metrics. The proposed method's F1 (94.99) is not the harmonic mean of its precision and recall (95.58).
- **Table 12 (KDD99):** implied shares of 44.9 %, 51.4 %, 37.6 % and 58.1 % for the four rows. The proposed method's F1 is 96.27, but its P and R give 97.02.
- **Figs. 5–8 vs. Table 12:** the same method on the same dataset is reported with recall 92.12 vs. 95.62 % and precision 99.30 vs. 98.46 %.
- **Table 13 vs. Table 12:** KDD99 test accuracy is 84.36 % vs. 97.36 %.
- **Table 11:** F1 52.36 is impossible with P = 80.32 and R = 67.00 (it should be 73.06).
- **Table 10 (UNSW-NB15):** all five rows imply a 53.8–55.8 % attack share. This is mutually consistent, and matches the official UNSW-NB15 *testing* partition (55.06 % attacks). A random 80/10/10 split of the pooled partition has 63.9 % attacks.

Exact reproduction of every reported number is therefore impossible in principle: no single protocol can produce all of them.

## 3. Practical challenges met

- UCI's KDD99 server returned HTTP 403, and UCI's archive zip contains broken links. The figshare copy used by scikit-learn and Hugging Face mirrors were used instead; row counts were verified (4,898,431; 311,029; 175,341 + 82,332).
- One UNSW-NB15 mirror swaps the train/test file names; files are identified by row count in code.
- No GPU build of the network library could be installed in the available time (≈ 150 KB/s link), so the network was trained on a CPU with a smaller CNN and batch 1,024 (E0 measures the effect).

## 4. Every gap between the paper and our reproduction

| Reported (paper) | Ours | Gap | Cause | Status |
|---|---|---|---|---|
| KDD99 CNN-RF accuracy 97.36 % (Table 12) | 99.85 ± 0.02 % (random split, T1) | +2.5 | The paper's metrics imply a 45 % attack share; our de-duplicated random split has 24 %. Different test set; protocol not given. | Partly explained |
| KDD99 plain RF "RFO" 89.00 % (Table 12) | 99.97 ± 0.01 % (T1) | +11.0 | Neither configuration of the stated forest we ran (paper settings, sklearn default) gets below 99.9 %. The baseline was run differently or copied; its citation is unrelated. | Unexplained |
| KDD99 CNN-RF test 84.36 % acc, 98.44 % recall (Table 13) | 92.62 % / 83.2 % on `corrected` (T5) | – | Implied 54 % attack share fits neither split we can build (24 %, 38 %). NSL-KDD's test set (57 %) would fit; unverified. | Unexplained |
| UNSW-NB15 CNN-RF 89.12 / 84.92 / 97.23 / 91.02 (Table 10) | Official partition 84.55 / 78.53 / 99.03 / 87.59 (T2b) | −3 to −6 | Table 10 rows imply a 54–56 % attack share = the official testing partition (55.1 %). Residual: unspecified network, CPU budget. | Explained (protocol), residual partly |
| UNSW-NB15 CNN-RF 82.70 / 76.61 / 96.78 / 86.99 (Table 13) | Official partition 84.55 / 78.53 / 99.03 / 87.59 (T2b) | +0.6 to +2.3 | Same protocol. | Explained |
| UNSW-NB15 10-class 67.03 % acc, F1 52.36 % (Table 11) | CNN-RF 79.76 % acc, 45.69 % macro-F1 (T3) | +12.7 acc | Paper's F1 inconsistent with its P and R; averaging unstated. | Unexplained |
| CNN-RF ≈ RF cost: 14.21 s vs 12.45 s (Table 12) | KDD99: training 230 s vs 13.5 s, inference 16× slower; UNSW-NB15: 10× slower (T8) | – | Different hardware (GPU vs CPU), undefined timing protocol. The network adds cost on any hardware. | Partly explained |

## 5. Sensitivity

- Seeds: s.d. ≤ 0.07 points (KDD99) and ≤ 0.6 points (UNSW-NB15) for every binary metric.
- Reading of the reducer (A/B/C): ≤ 0.2 F1 points apart on KDD99, ≤ 1.3 on UNSW-NB15; none beats RF on all features.
- Training budget: see E0 in `results/tables/T12_e0_budget.md`.
