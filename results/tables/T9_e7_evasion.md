### T9 – E7 (P10): attacker sets the IP TTL of its own flows to the most common benign value (UNSW-NB15)

| Model | Attack recall, unmodified | sttl set to benign mode | sttl + ct_state_ttl set to benign mode |
|---|---|---|---|
| CNN-RF (reading A, embedding) | 93.89 ± 0.58 | 77.35 ± 12.49 | 69.66 ± 13.86 |
| RF, paper hyper-params, all features | 95.91 ± 0.13 | 91.86 ± 1.70 | 72.65 ± 11.54 |
