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
