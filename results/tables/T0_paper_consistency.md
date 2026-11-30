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
