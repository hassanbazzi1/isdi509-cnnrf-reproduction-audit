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
