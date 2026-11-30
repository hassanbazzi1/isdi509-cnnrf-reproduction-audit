# Task 4, Part A – Desk audit (frozen before any reproduction result)

**Status: FROZEN.** Written from the paper's text, tables, figures and statements only. No experiment had been
run when this table was fixed. Later changes go **only** into the "after experiments" column of Part C
(`audit/04_part_c_revised_claims.md`). This table is never edited.

Scale (Arp et al., 2022, §3): **Present**, **Partly present**, **Not present**, **Does not apply**,
**Unclear from text**. The suffix *(but discussed)* means the authors acknowledge the issue. Following Arp et
al., ties between two levels go to the author's benefit (the milder level).

Claims C1–C8 are defined in `audit/01_paper_analysis.md` §4.

## Joint desk-audit table

| ID | Pitfall | Classification | Evidence (where in the paper) | Claims affected | Impact |
|---|---|---|---|---|---|
| P1 | Sampling bias | **Present** *(but discussed)* | Both datasets are lab captures, not traffic from a real network. KDD99 comes from the 1998 DARPA testbed simulation; UNSW-NB15 from an IXIA traffic generator in a cyber range (§4 calls it "captured from real-world traffic", R11). Class ratios are changed on purpose ("oversampling … undersampling … where necessary", §4). The KDD99 attack share (~80 % raw) is far from any real network. The conclusion admits that KDD99 "may not reflect modern attacks" and that the model "excels in controlled settings". | C1, C3, C5, C7, C8 | High |
| P2 | Label inaccuracy | **Unclear from text** | Labels are taken as shipped with the datasets. Label provenance and quality are never discussed. KDD99 labelling has been criticised in the literature (McHugh 2000). UNSW-NB15 labels come from the generator's ground-truth table. No label checks or noise-robust training are mentioned. | C1–C5 | Medium |
| P3 | Data snooping | **Partly present** | Arp et al. Table 8 checklist, item by item below. *Temporal snooping* is present: a random 80/10/10 split / stratified 5-fold CV over time-ordered captures (Table 5), and the official, later-collected KDD99 test set (`corrected`, with 17 unseen attack types) is not used. *Aging dataset*: KDD99 (1999) is among the most-studied IDS datasets. *Test snooping* is unclear: Min-Max scaling and "homogenisation" are applied to "Training and Testing Data" (§3) with no statement that they were fitted on training data only; the order of re-sampling vs. splitting is not given; the data used to train the feature-reducing network is not stated. | C1, C2, C3, C5, C7 | High |
| P4 | Spurious correlations | **Unclear from text** | The 18 / 22 selected features are never named, and no explanation or importance analysis is given. UNSW-NB15 is described as having 49 features (§3.1). The full 49-column version contains `srcip`, `sport`, `dstip`, `dsport`, `stime`, `ltime`: identifiers and timestamps that can act as shortcuts. Whether they were removed is not stated (Table 10 uses "43 features", R2). Known capture artifacts (e.g. TTL values in UNSW-NB15) are not discussed. | C1, C2, C3, C5 | High |
| P5 | Biased parameter selection | **Unclear from text** | The RF was "fine-tuned using a grid search" and the 13 hidden neurons were picked by "trial and error … best experimental findings" (§3). A 10 % validation split exists (Table 5), which is good, but the text never says it was used for tuning. The γ sweeps in Figs. 10–11 are evaluated on test ROC curves. | C1, C2, C3 | Medium |
| P6 | Inappropriate baseline | **Present** | Baselines are mostly older or loosely defined methods (NBFS, NBTree, C4.5, SVM). Their implementations and hyper-parameters are not given, citations point to unrelated work (R10), and the numbers may be copied rather than re-run on the same split. *Credit*: plain RF without reduction (RFO) and PCA / GA reducers are included (Table 12). However, RFO's 89 % accuracy on KDD99 suggests an untuned or differently evaluated baseline, since tree ensembles usually exceed 99 % on de-duplicated KDD99 in the literature. There is no non-learning baseline (signature rule or simple threshold). Table 8 compares numbers from different datasets (KDD'99 vs. NSL-KDD). | C2, C3, C4 | High |
| P7 | Inappropriate performance measures | **Partly present** | *Credit*: precision, recall and F1 are reported. But accuracy is the headline (abstract, conclusion). The averaging (binary / macro / weighted) is not stated. The proposed method has no FPR, MCC, PR curve or TPR at low FPR. MAE / RMSE / SSE are used for a classifier (Table 7, internally inconsistent, R6). The only ROC curves (Figs. 10–11) belong to a different model (R8). | C1, C3, C6 | Medium |
| P8 | Base rate fallacy | **Present** | False positives are never related to a realistic attack prevalence. Test sets keep the datasets' attack-heavy class ratios (KDD99 ~80 % attacks raw; UNSW-NB15 partitions ~64 % attacks). The Fig. 10 text calls an FPR "less than 12 %" the "desired level", an alarm rate that would swamp an operator at realistic base rates. | C1, C6, C8 | High |
| P9 | Lab-only evaluation | **Present** *(but discussed)* | *Credit*: run times are reported (Tables 6, 12, 14; Fig. 9). But data sizes, throughput (flows/s), memory and hardware context per measurement are missing. There is no evaluation over time or under drift, yet the conclusion claims the model adapts "to evolving traffic patterns" and keeps "consistent performance in distributed environments". The conclusion acknowledges that scalability "in dynamic, real-world environments … requires further exploration". | C4, C7, C8 | High |
| P10 | Inappropriate threat model | **Present** | No threat model and no evasion or poisoning test against the detector. Robustness to "noisy data", "hostile interference" and poisoning is asserted (Introduction; refs. 23, 29) but not evaluated. Arp et al. note that models using few features may be easier to evade, which matters here because the method deliberately reduces features. | C8 | Medium |

### P3 detail – Arp et al. Table 8 checklist

| Snooping type | Finding | Evidence |
|---|---|---|
| Test – preparatory work (feature selection on the whole dataset) | Unclear | The data used to train the feature-reducing network is not specified. |
| Test – k-fold CV used for tuning and reporting | Unclear | 5-fold stratified CV *and* a grid search are both mentioned (§3.2, Table 5) without saying which data guided tuning. |
| Test – normalisation on the complete dataset | Unclear | Min-Max scaling is applied to "Training and Testing Data" (§3). |
| Test – embeddings learned on the complete dataset | Unclear | If the network output is used as an embedding, its training data is unstated. |
| Temporal – time dependency ignored | **Present** | Random splits of captures collected over weeks (KDD99) and over two sessions (UNSW-NB15). |
| Temporal – aging datasets | **Present** | KDD99 is a 25-year-old, heavily reused benchmark. The authors acknowledge its age. |
| Selective – cherry-picking | Not evident | – |
| Selective – survivorship bias | Not evident | De-duplication is a legitimate clean-up, not a filter that uses future knowledge. |
| (extra) Re-sampling before the split | Unclear | Over- and under-sampling "where necessary"; the order relative to the split is not given. |

## Partner agreement (to be completed by the pair)

The brief asks each partner to audit **independently** before merging. That step has to be done by the two of
you; it cannot be filled in for you. Suggested procedure:

1. Each partner fills in the column below without looking at the other's (or at the joint table above).
2. Count identical classifications out of 10 and give a one-line reason for each disagreement.

| ID | Partner A | Partner B | Same? | One-line reason for disagreement |
|---|---|---|---|---|
| P1 | | | | |
| P2 | | | | |
| P3 | | | | |
| P4 | | | | |
| P5 | | | | |
| P6 | | | | |
| P7 | | | | |
| P8 | | | | |
| P9 | | | | |
| P10 | | | | |

**Identical before discussion: __ / 10.**
