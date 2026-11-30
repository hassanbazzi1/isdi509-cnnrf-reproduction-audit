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
