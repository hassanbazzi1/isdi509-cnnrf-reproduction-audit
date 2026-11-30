### T3 – Multiclass reproduction (cf. paper Table 11)

| Dataset | Model | Acc | Macro-F1 | Weighted-F1 | MCC |
|---|---|---|---|---|---|
| KDD99 (5 classes) | CNN-RF (reading A, embedding) | 99.85 ± 0.01 | 86.23 ± 1.95 | 99.85 ± 0.01 | 0.9959 ± 0.0002 |
| KDD99 (5 classes) | RF, paper hyper-params, all features | 99.97 ± 0.01 | 89.80 ± 4.18 | 99.97 ± 0.01 | 0.9991 ± 0.0002 |
| UNSW-NB15 (10 classes) | CNN-RF (reading A, embedding) | 79.76 ± 1.27 | 45.69 ± 1.21 | 77.02 ± 1.14 | 0.7388 ± 0.0177 |
| UNSW-NB15 (10 classes) | RF, paper hyper-params, all features | 82.46 ± 0.32 | 49.26 ± 0.73 | 79.55 ± 0.34 | 0.7760 ± 0.0041 |

Paper Table 11 (UNSW-NB15, 21 features): test accuracy 67.03 %, precision 80.32 %, recall 67.00 %, F1 52.36 %.
