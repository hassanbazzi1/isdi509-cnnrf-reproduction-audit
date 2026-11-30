### T0 – Internal consistency of the paper's reported numbers

| Source | Method | Acc | Prec | Rec | F1 reported | F1 = 2PR/(P+R) | Implied attack share of test set |
|---|---|---|---|---|---|---|---|
| Figs. 5-8 (KDD99) | Proposed CNN-RF | 97.20 | 99.30 | 92.12 | 94.99 | 95.58 ⚠ | 32.8 % |
| Figs. 5-8 (KDD99) | NBFS | 95.10 | 97.01 | 51.98 | 67.69 | 67.69 | 9.9 % |
| Figs. 5-8 (KDD99) | C4.5 | 86.29 | 97.20 | 78.00 | 86.55 | 86.55 | 56.5 % |
| Figs. 5-8 (KDD99) | NBTree | 82.02 | 91.30 | 75.00 | 82.35 | 82.35 | 55.9 % |
| Table 12 (KDD99) | Proposed CNN-RF | 97.36 | 98.46 | 95.62 | 96.27 | 97.02 ⚠ | 44.9 % |
| Table 12 (KDD99) | RFO (RF, no pre-processing) | 89.00 | 90.21 | 88.16 | 89.32 | 89.17 | 51.4 % |
| Table 12 (KDD99) | GA | 93.41 | 92.84 | 89.38 | 90.09 | 91.08 ⚠ | 37.6 % |
| Table 12 (KDD99) | PCA | 91.20 | 94.05 | 90.58 | 92.47 | 92.28 | 58.1 % |
| Table 13 (KDD99, test) | Proposed CNN-RF | 84.36 | 78.27 | 98.44 | 88.65 | 87.20 ⚠ | 54.1 % |
| Table 13 (UNSW-NB15, test) | Proposed CNN-RF | 82.70 | 76.61 | 96.78 | 86.99 | 85.52 ⚠ | 52.8 % |
| Table 10 (UNSW-NB15, test) | Proposed | 89.12 | 84.92 | 97.23 | 91.02 | 90.66 | 54.3 % |
| Table 10 (UNSW-NB15, test) | NBFS | 87.81 | 82.55 | 98.08 | 89.25 | 89.65 | 53.8 % |
| Table 10 (UNSW-NB15, test) | C4.5 | 80.61 | 74.33 | 98.41 | 85.23 | 84.69 ⚠ | 54.5 % |
| Table 10 (UNSW-NB15, test) | NBTree | 84.19 | 80.16 | 95.21 | 87.24 | 87.04 | 55.8 % |
| Table 10 (UNSW-NB15, test) | SVM | 63.52 | 61.20 | 89.26 | 72.19 | 72.61 | 54.2 % |
| Table 11 (UNSW-NB15, test) | Proposed | 67.03 | 80.32 | 67.00 | 52.36 | 73.06 ⚠ | 66.7 % |

⚠ = reported F1 differs from the harmonic mean of the reported precision and recall by more than 0.5 points. The implied attack share assumes binary attack-class metrics on a single test set; different shares within one figure or table mean the rows cannot share a test set (or the metrics are averaged in an unstated way).

### T1 – Reproduction on KDD99 (binary, random 80/10/10, de-duplicated)

| Model | Acc | Prec | Rec | F1 | MCC | FPR |
|---|---|---|---|---|---|---|
| *Paper: CNN-RF, Table 12* | 97.36 | 98.46 | 95.62 | 96.27 | – | – |
| *Paper: RF w/o pre-processing (RFO), Table 12* | 89.00 | 90.21 | 88.16 | 89.32 | – | – |
| *Paper: CNN-RF, Table 13 test* | 84.36 | 78.27 | 98.44 | 88.65 | – | – |
| CNN-RF (reading A, embedding) | 99.85 ± 0.02 | 99.86 ± 0.02 | 99.54 ± 0.07 | 99.70 ± 0.04 | 0.9960 ± 0.0005 | 0.05 ± 0.01 |
| CNN-RF (reading B, saliency subset) | 99.95 ± 0.02 | 99.93 ± 0.04 | 99.85 ± 0.04 | 99.89 ± 0.04 | 0.9985 ± 0.0005 | 0.02 ± 0.01 |
| MLP13-RF (reading C, Eqs. 1–8) | 99.89 ± 0.00 | 99.91 ± 0.01 | 99.63 ± 0.03 | 99.77 ± 0.01 | 0.9970 ± 0.0001 | 0.03 ± 0.00 |
| CNN alone (softmax head) | 99.74 ± 0.02 | 99.77 ± 0.10 | 99.17 ± 0.13 | 99.47 ± 0.05 | 0.9930 ± 0.0006 | 0.07 ± 0.03 |
| RF, paper hyper-params, all features | 99.97 ± 0.01 | 99.98 ± 0.01 | 99.88 ± 0.02 | 99.93 ± 0.01 | 0.9991 ± 0.0001 | 0.01 ± 0.00 |
| RF, sklearn default | 99.98 ± 0.00 | 99.98 ± 0.01 | 99.92 ± 0.01 | 99.95 ± 0.01 | 0.9993 ± 0.0001 | 0.01 ± 0.00 |
| Hist. gradient boosting | 99.99 ± 0.00 | 99.98 ± 0.01 | 99.96 ± 0.02 | 99.97 ± 0.01 | 0.9996 ± 0.0001 | 0.01 ± 0.00 |
| Decision tree | 99.97 ± 0.00 | 99.94 ± 0.01 | 99.92 ± 0.01 | 99.93 ± 0.00 | 0.9991 ± 0.0000 | 0.02 ± 0.00 |
| Logistic regression | 99.57 ± 0.02 | 99.49 ± 0.05 | 98.73 ± 0.03 | 99.10 ± 0.03 | 0.9882 ± 0.0004 | 0.16 ± 0.02 |
| Gaussian Naïve Bayes | 96.12 ± 0.05 | 98.68 ± 0.10 | 85.24 ± 0.17 | 91.47 ± 0.12 | 0.8938 ± 0.0015 | 0.37 ± 0.03 |
| Single-threshold stump | 97.88 ± 0.04 | 98.87 ± 0.08 | 92.34 ± 0.11 | 95.50 ± 0.09 | 0.9420 ± 0.0012 | 0.34 ± 0.02 |
| Boxplot rule (non-learning) | 96.79 ± 0.06 | 92.47 ± 0.23 | 94.53 ± 0.06 | 93.49 ± 0.12 | 0.9137 ± 0.0016 | 2.48 ± 0.08 |

Seeds [0, 1, 2, 3, 4]; train 859,993 / val 107,499 / test 107,500 records; 122 inputs after one-hot. Percent except MCC.

### T2 – Reproduction on UNSW-NB15 (binary, random 80/10/10 of the pooled official partition)

| Model | Acc | Prec | Rec | F1 | MCC | FPR |
|---|---|---|---|---|---|---|
| *Paper: CNN-RF, Table 10 test* | 89.12 | 84.92 | 97.23 | 91.02 | – | – |
| *Paper: CNN-RF, Table 13 test* | 82.70 | 76.61 | 96.78 | 86.99 | – | – |
| CNN-RF (reading A, embedding) | 92.52 ± 0.20 | 94.39 ± 0.48 | 93.89 ± 0.58 | 94.13 ± 0.16 | 0.8384 ± 0.0042 | 9.89 ± 0.96 |
| CNN-RF (reading B, saliency subset) | 94.06 ± 0.13 | 94.70 ± 0.15 | 96.09 ± 0.17 | 95.39 ± 0.10 | 0.8707 ± 0.0028 | 9.52 ± 0.28 |
| MLP13-RF (reading C, Eqs. 1–8) | 92.42 ± 0.22 | 93.60 ± 0.31 | 94.60 ± 0.22 | 94.10 ± 0.17 | 0.8350 ± 0.0050 | 11.46 ± 0.60 |
| CNN alone (softmax head) | 92.02 ± 0.09 | 93.62 ± 0.80 | 93.92 ± 1.00 | 93.76 ± 0.12 | 0.8269 ± 0.0016 | 11.36 ± 1.62 |
| RF, paper hyper-params, all features | 94.34 ± 0.17 | 95.27 ± 0.33 | 95.91 ± 0.13 | 95.59 ± 0.13 | 0.8771 ± 0.0039 | 8.44 ± 0.63 |
| RF, sklearn default | 95.05 ± 0.18 | 96.16 ± 0.22 | 96.09 ± 0.08 | 96.13 ± 0.14 | 0.8927 ± 0.0040 | 6.79 ± 0.40 |
| Hist. gradient boosting | 94.30 ± 0.12 | 96.18 ± 0.25 | 94.85 ± 0.17 | 95.51 ± 0.09 | 0.8772 ± 0.0028 | 6.68 ± 0.46 |
| Decision tree | 93.69 ± 0.19 | 95.25 ± 0.26 | 94.86 ± 0.13 | 95.06 ± 0.15 | 0.8635 ± 0.0043 | 8.38 ± 0.48 |
| Logistic regression | 89.86 ± 0.17 | 88.23 ± 0.23 | 97.09 ± 0.06 | 92.45 ± 0.12 | 0.7795 ± 0.0037 | 22.95 ± 0.52 |
| Gaussian Naïve Bayes | 50.47 ± 0.10 | 99.98 ± 0.04 | 22.51 ± 0.16 | 36.74 ± 0.21 | 0.3079 ± 0.0013 | 0.01 ± 0.01 |
| Single-threshold stump | 87.09 ± 0.16 | 83.32 ± 0.17 | 99.77 ± 0.01 | 90.81 ± 0.10 | 0.7299 ± 0.0033 | 35.36 ± 0.43 |
| Boxplot rule (non-learning) | 72.38 ± 0.23 | 91.74 ± 0.39 | 62.40 ± 0.21 | 74.28 ± 0.20 | 0.5081 ± 0.0056 | 9.95 ± 0.51 |

Seeds [0, 1, 2, 3, 4]; train 206,138 / val 25,767 / test 25,768 records; 195 inputs after one-hot. Percent except MCC.

### T2b – UNSW-NB15 with the official training → testing partition

| Model | Acc | Prec | Rec | F1 | MCC | FPR |
|---|---|---|---|---|---|---|
| *Paper: CNN-RF, Table 10 test* | 89.12 | 84.92 | 97.23 | 91.02 | – | – |
| *Paper: CNN-RF, Table 13 test* | 82.70 | 76.61 | 96.78 | 86.99 | – | – |
| CNN-RF (reading A, embedding) | 84.55 ± 0.25 | 78.53 ± 0.31 | 99.03 ± 0.11 | 87.59 ± 0.16 | 0.7110 ± 0.0039 | 33.18 ± 0.65 |
| MLP13-RF (reading C, Eqs. 1–8) | 83.98 ± 0.09 | 78.62 ± 0.16 | 97.40 ± 0.12 | 87.01 ± 0.05 | 0.6938 ± 0.0012 | 32.46 ± 0.34 |
| RF, paper hyper-params, all features | 86.23 ± 0.04 | 80.50 ± 0.07 | 98.95 ± 0.08 | 88.78 ± 0.03 | 0.7401 ± 0.0007 | 29.37 ± 0.16 |
| Hist. gradient boosting | 87.30 ± 0.13 | 82.07 ± 0.13 | 98.44 ± 0.08 | 89.51 ± 0.10 | 0.7572 ± 0.0026 | 26.35 ± 0.21 |
| Decision tree | 86.33 ± 0.12 | 82.38 ± 0.10 | 95.62 ± 0.12 | 88.51 ± 0.10 | 0.7309 ± 0.0026 | 25.05 ± 0.15 |
| Single-threshold stump | 76.63 ± 0.00 | 70.24 ± 0.00 | 99.87 ± 0.00 | 82.48 ± 0.00 | 0.5794 ± 0.0000 | 51.83 ± 0.00 |
| Boxplot rule (non-learning) | 75.35 ± 0.00 | 69.07 ± 0.00 | 100.00 ± 0.00 | 81.71 ± 0.00 | 0.5584 ± 0.0000 | 54.86 ± 0.00 |

Seeds [0, 1, 2, 3, 4]; train 157,806 / val 17,535 / test 82,332 records; 192 inputs after one-hot. Percent except MCC.

### T3 – Multiclass reproduction (cf. paper Table 11)

| Dataset | Model | Acc | Macro-F1 | Weighted-F1 | MCC |
|---|---|---|---|---|---|
| KDD99 (5 classes) | CNN-RF (reading A, embedding) | 99.85 ± 0.01 | 86.23 ± 1.95 | 99.85 ± 0.01 | 0.9959 ± 0.0002 |
| KDD99 (5 classes) | RF, paper hyper-params, all features | 99.97 ± 0.01 | 89.80 ± 4.18 | 99.97 ± 0.01 | 0.9991 ± 0.0002 |
| UNSW-NB15 (10 classes) | CNN-RF (reading A, embedding) | 79.76 ± 1.27 | 45.69 ± 1.21 | 77.02 ± 1.14 | 0.7388 ± 0.0177 |
| UNSW-NB15 (10 classes) | RF, paper hyper-params, all features | 82.46 ± 0.32 | 49.26 ± 0.73 | 79.55 ± 0.34 | 0.7760 ± 0.0041 |

Paper Table 11 (UNSW-NB15, 21 features): test accuracy 67.03 %, precision 80.32 %, recall 67.00 %, F1 52.36 %.

### T4 – E1 (P3 test snooping): scaler + re-sampling fitted before vs. after the split

| Dataset | Model | Pipeline | Macro-F1 | Acc | Minority-class recall | Test rows with an exact copy in train |
|---|---|---|---|---|---|---|
| KDD99 5-class | CNN-RF (reading A, embedding) | clean | 85.20 ± 2.80 | 99.86 ± 0.03 | r2l 92.7 ± 0.6, u2r 73.3 ± 23.1 | 0.0 % |
| KDD99 5-class | CNN-RF (reading A, embedding) | leaky | 99.69 ± 0.03 | 99.79 ± 0.04 | r2l 100.0 ± 0.0, u2r 100.0 ± 0.0 | 8.6 % |
| KDD99 5-class | RF, paper hyper-params, all features | clean | 92.94 ± 2.93 | 99.97 ± 0.01 | r2l 95.0 ± 1.7, u2r 80.0 ± 20.0 | 0.0 % |
| KDD99 5-class | RF, paper hyper-params, all features | leaky | 99.83 ± 0.12 | 99.92 ± 0.05 | r2l 99.4 ± 0.8, u2r 100.0 ± 0.0 | 8.6 % |
| UNSW-NB15 10-class | CNN-RF (reading A, embedding) | clean | 49.45 ± 1.60 | 79.43 ± 0.93 | Analysis 12.6 ± 5.3, Backdoor 9.4 ± 3.7, Shellcode 58.9 ± 8.3, Worms 58.8 ± 11.8 | 0.0 % |
| UNSW-NB15 10-class | CNN-RF (reading A, embedding) | leaky | 62.32 ± 0.33 | 77.59 ± 0.40 | Analysis 17.6 ± 2.4, Backdoor 17.7 ± 3.4, Shellcode 89.3 ± 2.4, Worms 100.0 ± 0.0 | 13.5 % |
| UNSW-NB15 10-class | RF, paper hyper-params, all features | clean | 54.61 ± 0.62 | 81.90 ± 0.14 | Analysis 14.1 ± 5.6, Backdoor 21.0 ± 2.6, Shellcode 89.8 ± 1.0, Worms 74.5 ± 18.0 | 0.0 % |
| UNSW-NB15 10-class | RF, paper hyper-params, all features | leaky | 65.46 ± 0.22 | 80.33 ± 0.05 | Analysis 15.5 ± 0.6, Backdoor 28.9 ± 2.9, Shellcode 95.2 ± 1.0, Worms 100.0 ± 0.0 | 13.5 % |

### T4b – E1 on the binary task

| Dataset | Model | Pipeline | Acc | F1 |
|---|---|---|---|---|
| KDD99 binary | CNN-RF (reading A, embedding) | clean | 99.81 ± 0.06 | 99.60 ± 0.12 |
| KDD99 binary | CNN-RF (reading A, embedding) | leaky | 99.75 ± 0.06 | 99.75 ± 0.06 |
| KDD99 binary | RF, paper hyper-params, all features | clean | 99.96 ± 0.01 | 99.92 ± 0.01 |
| KDD99 binary | RF, paper hyper-params, all features | leaky | 99.95 ± 0.01 | 99.95 ± 0.01 |

### T4c – E1b (P3/P1): UNSW-NB15 random split with and without duplicate records

| Data | Model | Acc | F1 | MCC | Test rows whose feature vector occurs in train (seed 0) |
|---|---|---|---|---|---|
| with duplicates (paper protocol) | CNN-RF (reading A, embedding) | 92.59 ± 0.13 | 94.20 ± 0.09 | 0.8394 ± 0.0033 | 45.2 % |
| with duplicates (paper protocol) | RF, paper hyper-params, all features | 94.37 ± 0.22 | 95.61 ± 0.16 | 0.8776 ± 0.0050 | 45.2 % |
| duplicates removed before split | CNN-RF (reading A, embedding) | 88.26 ± 1.03 | 87.60 ± 0.99 | 0.7647 ± 0.0203 | 6.6 % |
| duplicates removed before split | RF, paper hyper-params, all features | 91.82 ± 0.37 | 91.39 ± 0.37 | 0.8360 ± 0.0074 | 6.6 % |

Seeds 0–2. After de-duplication the remaining overlap is identical feature vectors with a different attack category (see T11).

### T12 – E0: our training budget (batch 1,024, ≤ 30 epochs) vs. the paper's (batch 128, ≤ 100 epochs), CNN-RF

| Dataset | Seeds | Acc ours | Acc paper budget | Δ | F1 ours | F1 paper budget | Δ | RF all features F1 (reference) | Epochs used (paper budget) |
|---|---|---|---|---|---|---|---|---|---|
| UNSW-NB15 | 0, 1, 2 | 92.59 ± 0.13 | 93.53 ± 0.09 | +0.94 | 94.20 ± 0.09 | 94.91 ± 0.07 | +0.71 | 95.61 ± 0.16 | 76.7 ± 20.4 |
| KDD99 | 0, 1, 2 | 99.84 ± 0.02 | 99.91 ± 0.02 | +0.07 | 99.68 ± 0.04 | 99.82 ± 0.03 | +0.13 | 99.94 ± 0.01 | 68.7 ± 14.3 |

### T5 – E2 (P3 temporal snooping / P1): random split vs. separately collected test data

| Setting | Model | Acc random | Acc shift | Δ | F1 random | F1 shift | Δ | MCC shift | Recall on 17 novel KDD attack types |
|---|---|---|---|---|---|---|---|---|---|
| KDD99: random → `corrected` | CNN-RF (reading A, embedding) | 99.84 ± 0.02 | 92.62 ± 0.34 | -7.23 | 99.68 ± 0.04 | 89.55 ± 0.54 | -10.13 | 0.8448 ± 0.0069 | 42.71 ± 8.95 |
| KDD99: random → `corrected` | MLP13-RF (reading C, Eqs. 1–8) | 99.89 ± 0.00 | 92.84 ± 0.23 | -7.05 | 99.77 ± 0.01 | 89.88 ± 0.36 | -9.88 | 0.8495 ± 0.0047 | 46.35 ± 4.24 |
| KDD99: random → `corrected` | RF, paper hyper-params, all features | 99.97 ± 0.01 | 92.98 ± 0.26 | -6.98 | 99.93 ± 0.01 | 89.96 ± 0.40 | -9.97 | 0.8540 ± 0.0053 | 28.08 ± 4.75 |
| KDD99: random → `corrected` | Hist. gradient boosting | 99.99 ± 0.00 | 93.89 ± 0.19 | -6.10 | 99.97 ± 0.01 | 91.34 ± 0.29 | -8.63 | 0.8727 ± 0.0039 | 39.88 ± 3.69 |
| KDD99: random → `corrected` | Decision tree | 99.97 ± 0.00 | 93.70 ± 0.15 | -6.27 | 99.93 ± 0.00 | 91.22 ± 0.23 | -8.71 | 0.8671 ± 0.0032 | 45.67 ± 3.85 |
| KDD99: random → `corrected` | Single-threshold stump | 97.88 ± 0.04 | 89.59 ± 0.00 | -8.28 | 95.50 ± 0.09 | 84.22 ± 0.00 | -11.28 | 0.7874 ± 0.0000 | 9.62 ± 0.00 |
| KDD99: random → `corrected` | Boxplot rule (non-learning) | 96.79 ± 0.06 | 89.91 ± 0.00 | -6.88 | 93.49 ± 0.12 | 85.08 ± 0.00 | -8.41 | 0.7902 ± 0.0000 | 24.22 ± 0.00 |
| UNSW-NB15: random → official test partition | CNN-RF (reading A, embedding) | 92.59 ± 0.13 | 84.55 ± 0.25 | -8.03 | 94.20 ± 0.09 | 87.59 ± 0.16 | -6.61 | 0.7110 ± 0.0039 | – |
| UNSW-NB15: random → official test partition | MLP13-RF (reading C, Eqs. 1–8) | 92.44 ± 0.23 | 83.98 ± 0.09 | -8.46 | 94.11 ± 0.17 | 87.01 ± 0.05 | -7.11 | 0.6938 ± 0.0012 | – |
| UNSW-NB15: random → official test partition | RF, paper hyper-params, all features | 94.34 ± 0.17 | 86.23 ± 0.04 | -8.11 | 95.59 ± 0.13 | 88.78 ± 0.03 | -6.81 | 0.7401 ± 0.0007 | – |
| UNSW-NB15: random → official test partition | Hist. gradient boosting | 94.30 ± 0.12 | 87.30 ± 0.13 | -7.00 | 95.51 ± 0.09 | 89.51 ± 0.10 | -5.99 | 0.7572 ± 0.0026 | – |
| UNSW-NB15: random → official test partition | Decision tree | 93.69 ± 0.19 | 86.33 ± 0.12 | -7.36 | 95.06 ± 0.15 | 88.51 ± 0.10 | -6.54 | 0.7309 ± 0.0026 | – |
| UNSW-NB15: random → official test partition | Single-threshold stump | 87.09 ± 0.16 | 76.63 ± 0.00 | -10.46 | 90.81 ± 0.10 | 82.48 ± 0.00 | -8.33 | 0.5794 ± 0.0000 | – |
| UNSW-NB15: random → official test partition | Boxplot rule (non-learning) | 72.38 ± 0.23 | 75.35 ± 0.00 | +2.97 | 74.28 ± 0.20 | 81.71 ± 0.00 | +7.43 | 0.5584 ± 0.0000 | – |
| UNSW-NB15 full: random → day 2 | CNN-RF (reading A, embedding) | 99.23 ± 0.06 | 98.12 ± 0.03 | -1.10 | 96.52 ± 0.25 | 95.30 ± 0.06 | -1.21 | 0.9421 ± 0.0007 | – |
| UNSW-NB15 full: random → day 2 | RF, paper hyper-params, all features | 99.48 ± 0.01 | 98.42 ± 0.03 | -1.06 | 97.66 ± 0.03 | 96.02 ± 0.07 | -1.64 | 0.9508 ± 0.0009 | – |

### T6 – E3 (P4 spurious correlations) on UNSW-NB15

| Feature set | Model | Acc | F1 | MCC |
|---|---|---|---|---|
| all 42 features | CNN-RF (reading A, embedding) | 92.59 ± 0.13 | 94.20 ± 0.09 | 0.8394 ± 0.0033 |
| all 42 features | RF (paper hyper-params) | 94.37 ± 0.22 | 95.61 ± 0.16 | 0.8776 ± 0.0050 |
| all 42 features | Decision tree | 93.73 ± 0.26 | 95.08 ± 0.20 | 0.8642 ± 0.0059 |
| all 42 features | Single-threshold stump | 87.15 ± 0.19 | 90.85 ± 0.12 | 0.7311 ± 0.0039 |
| without sttl, dttl, ct_state_ttl | CNN-RF (reading A, embedding) | 92.15 ± 0.21 | 93.87 ± 0.13 | 0.8298 ± 0.0053 |
| without sttl, dttl, ct_state_ttl | RF (paper hyper-params) | 94.33 ± 0.25 | 95.59 ± 0.18 | 0.8768 ± 0.0055 |
| sttl only | RF (paper hyper-params) | 87.23 ± 0.21 | 90.90 ± 0.14 | 0.7328 ± 0.0044 |
| sttl only | Decision tree | 87.23 ± 0.21 | 90.90 ± 0.14 | 0.7328 ± 0.0044 |
| sttl only | Single-threshold stump | 87.15 ± 0.19 | 90.85 ± 0.12 | 0.7311 ± 0.0039 |
| full release, no IDs, random split | CNN-RF (reading A, embedding) | 99.23 ± 0.06 | 96.52 ± 0.25 | 0.9608 ± 0.0028 |
| full release, no IDs, random split | RF (paper hyper-params) | 99.48 ± 0.01 | 97.66 ± 0.03 | 0.9736 ± 0.0004 |
| full release + IPs/ports/timestamps, random split | RF (paper hyper-params) | 99.66 ± 0.01 | 98.46 ± 0.03 | 0.9827 ± 0.0003 |
| full release, no IDs, temporal split | CNN-RF (reading A, embedding) | 98.12 ± 0.03 | 95.30 ± 0.06 | 0.9421 ± 0.0007 |
| full release, no IDs, temporal split | RF (paper hyper-params) | 98.42 ± 0.03 | 96.02 ± 0.07 | 0.9508 ± 0.0009 |
| full release + IPs/ports/timestamps, temporal split | RF (paper hyper-params) | 96.93 ± 2.10 | 91.67 ± 6.26 | 0.8999 ± 0.0721 |

Seeds 0–2 for every row.

### T6b – What the models rely on (Gini importance of the paper-RF, mean over seeds)

| Dataset | Features |
|---|---|
| KDD99 | same_srv_rate (14.5 %), flag (12.7 %), diff_srv_rate (9.6 %), count (8.9 %), srv_serror_rate (8.0 %), dst_host_same_srv_rate (8.0 %), dst_host_srv_serror_rate (6.4 %), service (5.9 %) |
| KDD99 – stump feature | same_srv_rate |
| KDD99 – boxplot-rule feature | same_srv_rate |
| KDD99 – reading B selected features (seed 0) | same_srv_rate, service, dst_host_same_srv_rate, dst_host_count, dst_host_srv_count, flag, protocol_type, logged_in, dst_host_same_src_port_rate, is_guest_login, srv_rerror_rate, rerror_rate, dst_host_diff_srv_rate, hot, srv_serror_rate, diff_srv_rate, srv_diff_host_rate, serror_rate |
| UNSW-NB15 | sttl (11.4 %), ct_state_ttl (6.7 %), dload (5.7 %), state (5.2 %), dttl (4.6 %), sbytes (4.3 %), sload (4.3 %), rate (4.3 %) |
| UNSW-NB15 – stump feature | sttl |
| UNSW-NB15 – boxplot-rule feature | rate |
| UNSW-NB15 – reading B selected features (seed 0) | dttl, sttl, service, proto, swin, dwin, ct_state_ttl, smean, state, ct_srv_src, ackdat, synack, dmean, ct_dst_src_ltm, tcprtt, stcpb, dtcpb, rate, ct_dst_ltm, ct_src_dport_ltm, ct_flw_http_mthd, dur |

### T7 – E5 (P7/P8): precision at realistic attack prevalence π

| Test set | Model | Attack share in test | TPR | FPR | Precision (test ratio) | Prec. π=10 % | Prec. π=1 % | Prec. π=0.1 % | TPR @ FPR=0.1 % | PR-AUC |
|---|---|---|---|---|---|---|---|---|---|---|
| KDD99 random | CNN-RF (reading A, embedding) | 24.4 ± 0.0 | 99.54 ± 0.07 | 0.046 ± 0.007 | 99.86 ± 0.02 | 99.59 ± 0.06 | 95.63 ± 0.64 | 68.54 ± 3.32 | 99.66 ± 0.06 | 99.97 ± 0.02 |
| KDD99 random | RF, paper hyper-params, all features | 24.4 ± 0.0 | 99.88 ± 0.02 | 0.006 ± 0.003 | 99.98 ± 0.01 | 99.94 ± 0.03 | 99.39 ± 0.34 | 94.29 ± 3.11 | 99.98 ± 0.01 | 100.00 ± 0.00 |
| KDD99 `corrected` | CNN-RF (reading A, embedding) | 38.0 ± 0.0 | 83.24 ± 1.03 | 1.632 ± 0.082 | 96.90 ± 0.11 | 85.01 ± 0.48 | 34.02 ± 0.85 | 4.86 ± 0.17 | 0.00 ± 0.00 | 96.30 ± 0.80 |
| KDD99 `corrected` | RF, paper hyper-params, all features | 38.0 ± 0.0 | 82.70 ± 0.67 | 0.711 ± 0.181 | 98.62 ± 0.34 | 92.84 ± 1.66 | 54.58 ± 5.96 | 10.83 ± 2.21 | 73.08 ± 0.82 | 99.05 ± 0.12 |
| UNSW random | CNN-RF (reading A, embedding) | 63.9 ± 0.0 | 93.89 ± 0.58 | 9.888 ± 0.965 | 94.39 ± 0.48 | 51.42 ± 2.18 | 8.80 ± 0.67 | 0.95 ± 0.08 | 71.23 ± 3.49 | 99.09 ± 0.04 |
| UNSW random | RF, paper hyper-params, all features | 63.9 ± 0.0 | 95.91 ± 0.13 | 8.441 ± 0.628 | 95.27 ± 0.33 | 55.85 ± 1.82 | 10.33 ± 0.69 | 1.13 ± 0.08 | 78.69 ± 1.99 | 99.47 ± 0.03 |
| UNSW official test | CNN-RF (reading A, embedding) | 55.1 ± 0.0 | 99.03 ± 0.11 | 33.181 ± 0.650 | 78.53 ± 0.31 | 24.91 ± 0.35 | 2.93 ± 0.05 | 0.30 ± 0.01 | 66.91 ± 4.50 | 98.13 ± 0.34 |
| UNSW official test | RF, paper hyper-params, all features | 55.1 ± 0.0 | 98.95 ± 0.08 | 29.369 ± 0.158 | 80.50 ± 0.07 | 27.24 ± 0.09 | 3.29 ± 0.02 | 0.34 ± 0.00 | 72.65 ± 2.92 | 98.68 ± 0.04 |
| UNSW full, day 2 | CNN-RF (reading A, embedding) | 19.3 ± 0.0 | 98.60 ± 0.34 | 1.993 ± 0.115 | 92.22 ± 0.39 | 84.62 ± 0.71 | 33.36 ± 1.23 | 4.73 ± 0.25 | 3.44 ± 5.96 | 97.93 ± 0.13 |
| UNSW full, day 2 | RF, paper hyper-params, all features | 19.3 ± 0.0 | 98.64 ± 0.14 | 1.634 ± 0.024 | 93.53 ± 0.09 | 87.02 ± 0.16 | 37.88 ± 0.34 | 5.70 ± 0.08 | 46.92 ± 4.87 | 98.58 ± 0.06 |

### T8 – E6 (P9): cost in operation on the same machine (i7-13650HX, 20 threads, CPU only)

| Dataset | Model | Training time (s) | Inference time on test set (s) | Flows/s | Model size (MB) | Reducer epochs |
|---|---|---|---|---|---|---|
| KDD99 | CNN-RF (reading A, embedding) | 230.3 ± 31.4 | 1.13 ± 0.28 | 95,531 | 7.8 | 30.0 ± 0.0 |
| KDD99 | MLP13-RF (reading C, Eqs. 1–8) | 38.3 ± 5.9 | 0.13 ± 0.04 | 849,730 | 5.3 | 30.0 ± 0.0 |
| KDD99 | RF, paper hyper-params, all features | 13.5 ± 0.5 | 0.07 ± 0.01 | 1,554,111 | 4.1 | – |
| KDD99 | Hist. gradient boosting | 8.1 ± 0.8 | 0.30 ± 0.08 | 357,535 | – | – |
| KDD99 | Decision tree | 36.0 ± 5.8 | 0.02 ± 0.00 | 6,102,587 | – | – |
| KDD99 | Logistic regression | 1.9 ± 0.3 | 0.01 ± 0.00 | 13,728,265 | – | – |
| UNSW-NB15 | CNN-RF (reading A, embedding) | 222.5 ± 29.2 | 0.30 ± 0.02 | 87,190 | 12.1 | 30.0 ± 0.0 |
| UNSW-NB15 | MLP13-RF (reading C, Eqs. 1–8) | 20.9 ± 6.7 | 0.06 ± 0.01 | 430,981 | 12.0 | 30.0 ± 0.0 |
| UNSW-NB15 | RF, paper hyper-params, all features | 2.1 ± 0.1 | 0.03 ± 0.00 | 907,458 | 12.0 | – |
| UNSW-NB15 | Hist. gradient boosting | 3.8 ± 0.2 | 0.04 ± 0.00 | 644,927 | – | – |
| UNSW-NB15 | Decision tree | 3.6 ± 0.0 | 0.00 ± 0.00 | 5,468,034 | – | – |
| UNSW-NB15 | Logistic regression | 2.1 ± 0.3 | 0.00 ± 0.00 | 9,973,371 | – | – |

### T9 – E7 (P10): attacker sets the IP TTL of its own flows to the most common benign value (UNSW-NB15)

| Model | Attack recall, unmodified | sttl set to benign mode | sttl + ct_state_ttl set to benign mode |
|---|---|---|---|
| CNN-RF (reading A, embedding) | 93.89 ± 0.58 | 77.35 ± 12.49 | 69.66 ± 13.86 |
| RF, paper hyper-params, all features | 95.91 ± 0.13 | 91.86 ± 1.70 | 72.65 ± 11.54 |

### T10 – Part C: reported vs. reproduced vs. pitfall-corrected (CNN-RF, binary)

| Dataset | Metric | Reported (paper) | Reproduced (random split) | Pitfall-corrected | Correction applied |
|---|---|---|---|---|---|
| KDD99 | accuracy | 97.36 | 99.85 ± 0.02 | 92.62 ± 0.34 | train full KDD99 → test `corrected` |
| KDD99 | precision | 98.46 | 99.86 ± 0.02 | 96.90 ± 0.11 | train full KDD99 → test `corrected` |
| KDD99 | recall | 95.62 | 99.54 ± 0.07 | 83.24 ± 1.03 | train full KDD99 → test `corrected` |
| KDD99 | f1 | 96.27 | 99.70 ± 0.04 | 89.55 ± 0.54 | train full KDD99 → test `corrected` |
| KDD99 | mcc | not reported | 0.9960 ± 0.0005 | 0.8448 ± 0.0069 | train full KDD99 → test `corrected` |
| KDD99 | fpr | not reported | 0.05 ± 0.01 | 1.63 ± 0.08 | train full KDD99 → test `corrected` |
| KDD99 | precision_at_pi_0.01 | not reported | 95.63 ± 0.64 | 34.02 ± 0.85 | train full KDD99 → test `corrected` |
| UNSW-NB15 | accuracy | 89.12 | 92.52 ± 0.20 | 81.86 ± 0.09 | official train → test, TTL features removed |
| UNSW-NB15 | precision | 84.92 | 94.39 ± 0.48 | 76.13 ± 0.14 | official train → test, TTL features removed |
| UNSW-NB15 | recall | 97.23 | 93.89 ± 0.58 | 97.68 ± 0.35 | official train → test, TTL features removed |
| UNSW-NB15 | f1 | 91.02 | 94.13 ± 0.16 | 85.57 ± 0.08 | official train → test, TTL features removed |
| UNSW-NB15 | mcc | not reported | 0.8384 ± 0.0042 | 0.6571 ± 0.0026 | official train → test, TTL features removed |
| UNSW-NB15 | fpr | not reported | 9.89 ± 0.96 | 37.52 ± 0.40 | official train → test, TTL features removed |
| UNSW-NB15 | precision_at_pi_0.01 | not reported | 8.80 ± 0.67 | 2.56 ± 0.02 | official train → test, TTL features removed |

### T11 – P2: identical feature vectors with conflicting labels

| Dataset | Label | Records | Distinct feature vectors | Vectors with > 1 label | Records affected |
|---|---|---|---|---|---|
| KDD99 (de-duplicated) | binary | 1,074,992 | 1,074,974 | 9 | 0.00 % |
| KDD99 (de-duplicated) | family | 1,074,992 | 1,074,974 | 9 | 0.00 % |
| UNSW-NB15 partition (pooled) | binary | 257,673 | 153,684 | 414 | 0.68 % |
| UNSW-NB15 partition (pooled) | family | 257,673 | 153,684 | 2,445 | 15.68 % |

A record is affected when another record has exactly the same feature values but a different label. No classifier can be right on both, so these records bound the achievable accuracy and show that the labels (or the features) are not fully reliable.
