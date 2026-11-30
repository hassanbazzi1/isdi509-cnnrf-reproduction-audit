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
