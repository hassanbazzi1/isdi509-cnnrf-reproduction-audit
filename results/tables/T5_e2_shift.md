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
