# Task 4, Part C – Revised claims

Numbers: `results/tables/T10_three_column.md` and the other `T*` tables (mean ± s.d. over seeds).

## 1. Reported vs. reproduced vs. pitfall-corrected (CNN-RF, binary)

*Pitfall-corrected* = pre-processing fitted on training data only, de-duplicated data, and a separately
collected test set (KDD99 `corrected`; UNSW-NB15 official testing partition). For UNSW-NB15 the TTL artifact
features (`sttl`, `dttl`, `ct_state_ttl`) are also removed. Seeds 0–2 for the corrected column, 0–4 otherwise.

| Dataset | Metric | Reported | Reproduced (random split) | Pitfall-corrected |
|---|---|---|---|---|
| KDD99 | Accuracy | 97.36 | 99.85 ± 0.02 | 92.62 ± 0.34 |
| KDD99 | Precision | 98.46 | 99.86 ± 0.02 | 96.90 ± 0.11 |
| KDD99 | Recall | 95.62 | 99.54 ± 0.07 | 83.24 ± 1.03 |
| KDD99 | F1 | 96.27 | 99.70 ± 0.04 | 89.55 ± 0.54 |
| KDD99 | MCC | – | 0.996 | 0.845 |
| KDD99 | FPR (%) | – | 0.05 | 1.63 |
| KDD99 | Precision at 1 % prevalence | – | 95.6 | 34.0 |
| UNSW-NB15 | Accuracy | 89.12 | 92.52 ± 0.20 | 81.86 ± 0.09 |
| UNSW-NB15 | Precision | 84.92 | 94.39 ± 0.48 | 76.13 ± 0.14 |
| UNSW-NB15 | Recall | 97.23 | 93.89 ± 0.58 | 97.68 ± 0.35 |
| UNSW-NB15 | F1 | 91.02 | 94.13 ± 0.16 | 85.57 ± 0.08 |
| UNSW-NB15 | MCC | – | 0.838 | 0.657 |
| UNSW-NB15 | FPR (%) | – | 9.9 | 37.5 |
| UNSW-NB15 | Precision at 1 % prevalence | – | 8.8 | 2.6 |

## 2. Audit table with the "after experiments" column

The first three columns are copied unchanged from the frozen desk audit (`02_part_a_desk_audit.md`).

| ID | Pitfall | Desk audit (frozen) | After experiments | Evidence |
|---|---|---|---|---|
| P1 | Sampling bias | Present (but discussed) | **Present** | E2: −7 to −8 accuracy points on separately collected data; E3: TTL fingerprint of the testbed |
| P2 | Label inaccuracy | Unclear from text | **Partly present** | T11: 15.7 % of UNSW-NB15 records share their feature vector with a different attack category (0.68 % opposite binary label); KDD99 negligible |
| P3 | Data snooping | Partly present | **Present** | E2 (temporal, −7.2 / −8.0); E1b (45 % of UNSW-NB15 test rows have a copy in train, +2.5 to +4.3); E1 (+12 to +15 macro-F1 if re-sampling precedes the split) |
| P4 | Spurious correlations | Unclear from text | **Present** | E3a: `sttl` alone 87.2 %; top Gini feature; full release: all attacks from one /24 subnet; E3b: removing TTL costs 0.3 F1 (redundant signal) |
| P5 | Biased parameter selection | Unclear from text | **Unclear (not testable)** | Tuning data not recoverable from the text |
| P6 | Inappropriate baseline | Present | **Present** | E4: RF on all features beats CNN-RF; stump 97.88 % > paper's 97.36 % |
| P7 | Inappropriate performance measures | Partly present | **Present** | E5: FPR 33 % hidden behind 84.6 % accuracy (UNSW official); TPR at 0.1 % FPR = 0 % (KDD99 corrected) |
| P8 | Base rate fallacy | Present | **Present** | E5: precision 34 % / 2.9 % at 1 % prevalence; 4.9 % / 0.3 % at 0.1 % |
| P9 | Lab-only evaluation | Present (but discussed) | **Present** | E6: 10–16× slower inference than plain RF; E2: drift |
| P10 | Inappropriate threat model | Present | **Present** | E7: TTL change cuts recall 93.9 → 69.7 % |

## 3. Verdict per claim

| Claim | Verdict | Justification |
|---|---|---|
| C1 | Holds with qualifications | Reproduced and exceeded on a random split (99.85 %); 92.6 % on separately collected data; 34 % alarm precision at 1 % prevalence. |
| C2 | Does not hold | RF on all features beats CNN-RF on both datasets under all three readings (+0.23 and +1.46 F1); the 89 % plain-RF baseline is not reproducible (99.97 %). PCA/GA not re-run. |
| C3 | Does not hold | Named baselines not reproducibly defined; decision tree, gradient boosting and RF all beat CNN-RF on both datasets. |
| C4 | Does not hold | 17× (KDD99) to 100× (UNSW-NB15) longer training and 10–16× slower inference than the forest without the network (same machine). |
| C5 | Holds with qualifications | Matched on the official partition (recall 99.0 %, F1 87.6 %) but with 33 % FPR and partly via a TTL artifact. |
| C6 | Does not hold | Rare classes poorly detected (Backdoor 9 %, Analysis 13 % recall; macro-F1 49 %); large minority gains only with leaky re-sampling (E1). |
| C7 | Does not hold | 42.7 ± 9.0 % recall on the 17 attack types unseen in training. |
| C8 | Does not hold | Precision collapses at realistic prevalence; drift; TTL evasion; 10–16× slower inference. |

## 4. Three recommendations (Arp et al. style "dos")

1. **Do evaluate on data the model could not have seen.** Use the official later test sets (KDD99 `corrected`, UNSW-NB15 testing partition) or a later capture. De-duplicate, fit every pre-processing and re-sampling step on training data only, and state which protocol produced each number.
2. **Do compare against simple, well-defined baselines on the same split, and publish what is needed to re-run.** At minimum: the forest on all features, a decision tree, and a one-feature threshold. An extra network stage must beat the forest it feeds. Release code, seeds and variance.
3. **Do report what an operator will experience.** Report FPR, MCC, TPR at low FPR and precision at realistic attack prevalence (≤ 1 %). Name the features the model relies on (here TTL and connection-rate fields) and test an adaptive attacker who controls them.
