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
