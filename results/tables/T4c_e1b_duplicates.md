### T4c – E1b (P3/P1): UNSW-NB15 random split with and without duplicate records

| Data | Model | Acc | F1 | MCC | Test rows whose feature vector occurs in train (seed 0) |
|---|---|---|---|---|---|
| with duplicates (paper protocol) | CNN-RF (reading A, embedding) | 92.59 ± 0.13 | 94.20 ± 0.09 | 0.8394 ± 0.0033 | 45.2 % |
| with duplicates (paper protocol) | RF, paper hyper-params, all features | 94.37 ± 0.22 | 95.61 ± 0.16 | 0.8776 ± 0.0050 | 45.2 % |
| duplicates removed before split | CNN-RF (reading A, embedding) | 88.26 ± 1.03 | 87.60 ± 0.99 | 0.7647 ± 0.0203 | 6.6 % |
| duplicates removed before split | RF, paper hyper-params, all features | 91.82 ± 0.37 | 91.39 ± 0.37 | 0.8360 ± 0.0074 | 6.6 % |

Seeds 0–2. After de-duplication the remaining overlap is identical feature vectors with a different attack category (see T11).
