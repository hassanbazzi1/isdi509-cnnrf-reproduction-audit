<!-- Exported from the shared report doc; numbers regenerate with `python run_all.py`. -->
# Reproducing and auditing a CNN–Random Forest intrusion detector

Nov 30, 2026 · [Partner A] · [Partner B]

ISDI 509 – Data Security and Privacy, final project (Paper 2). Azizi Doost et al., *A new intrusion detection method using ensemble classification and feature selection*, Scientific Reports 15, 13642 (2025).

## Abstract

**We reproduced the paper's results and then some, but its claims do not survive an audit.** The paper reports that a neural network feeding a Random Forest detects intrusions with 97 % accuracy and over 98 % precision on KDD99.

We re-implemented the method (no code is released) under three readings of its under-specified network and ran it on KDD99 and UNSW-NB15 with five seeds. On the paper's protocol, a random split, our CNN-RF reaches 99.85 % accuracy on KDD99. On UNSW-NB15 the paper's numbers match the official train → test partition, not the random split it describes.

We then audited the paper against the ten pitfalls of Arp et al. and tested nine pre-registered hypotheses.

- The network never helps: plain RF on all features is better on both datasets and 10–16× faster at prediction.
- On separately collected test data, accuracy falls by 7–8 points, and fewer than half of unseen attack types are caught.
- A single testbed artifact, the source TTL, gives 87 % accuracy on UNSW-NB15. An attacker who changes it evades a quarter of detections.
- At a realistic 1 % attack rate, only 3–34 % of alarms are real.

Two of the eight claims hold with qualifications, six do not, and many of the paper's own numbers are mutually inconsistent.

## 1. Paper summary

The paper proposes a two-stage network intrusion detector. A neural network first compresses each connection record into a few features (41 → 18 on KDD Cup 99, 49 → 22 on UNSW-NB15), then a Random Forest (50 trees, depth 20, at most 1,500 leaves) labels the record as attack or normal. The authors argue that dropping irrelevant attributes removes noise, so the forest becomes both more accurate and faster.

**Why it matters for data security.** An IDS that is reported as 97 % accurate but fails in practice gives false assurance and floods analysts with false alarms. The paper's results are only useful if they hold on data the model has not seen in disguise, at realistic attack rates, and against an attacker who knows the detector.

**Pre-processing.** Categorical fields are one-hot encoded and numeric fields are Min-Max scaled to \[0, 1\]. Duplicate KDD99 records are removed, and classes are re-sampled "where necessary". Training uses Adam (learning rate 0.001), batch 128, and up to 100 epochs with early stopping (patience 10) on an 80/10/10 split. The paper also mentions 5-fold stratified cross-validation, without saying which protocol produced which number.

**What is left undefined.** The text calls the network both "conventional" and "convolutional", gives equations for a one-hidden-layer sigmoid MLP with 13 neurons, and never says how its output becomes 18 or 22 features. No code is released, and the data are "available on request" although both datasets are public.

### Numbered claims

| ID | Claim | Where |
| --- | --- | --- |
| C1 | On KDD99, CNN-RF reaches 97.36 % accuracy, 98.46 % precision, 95.62 % recall and 96.27 % F1 (abstract: 97 % / > 98 %). | Abstract, Table 12 |
| C2 | CNN feature reduction improves RF over RF without pre-processing (RFO, 89 %), PCA (91.20 %) and GA (93.41 %). | §3.1, Table 12 |
| C3 | CNN-RF beats NBFS, C4.5 and NBTree on all four metrics, with > 10 points more accuracy than NBTree and C4.5. On UNSW-NB15 it is best with 89.12 % accuracy and 91.02 % F1. | Figs. 5–8, Table 10 |
| C4 | The method is computationally efficient: lowest test time (2.72 s), faster than SVM, NB and GBT, and only slightly slower than plain RF. | Tables 6, 12, 14; Fig. 9 |
| C5 | The approach carries over to UNSW-NB15: 96.72 % test detection rate and 86.99 % F1. | Table 13 |
| C6 | The pipeline handles class imbalance and lowers false-positive and false-negative rates. | Contributions, §3 |
| C7 | The model deals effectively with new (unknown) attacks. | §4 text, Fig. 10 |
| C8 | The model is practical for real deployments: scalable, robust to noisy data, and adapting to evolving traffic. | Conclusion |

**What the authors did well.** They report precision, recall and F1 beside accuracy. They include a plain-RF ablation and two alternative reducers. They de-duplicate KDD99, list the RF hyper-parameters and the hardware, and acknowledge that KDD99 is outdated.

## 2. Methodology and implementation

We re-implemented the pipeline from the text, because no code is released. Every value the paper fixes is used as given; every value it leaves open is recorded with our choice in `docs/open_choices.md` (18 items). One code path serves the reproduction and all pitfall tests; each test differs only by a command-line flag (`run_all.py`).

### Data

| Dataset | Version used | Records | Inputs after one-hot | Attack share |
| --- | --- | --- | --- | --- |
| KDD Cup 99 | full `kddcup.data`, exact duplicates removed | 4,898,431 → 1,074,992 | 122 | 80.1 % raw → 24.4 % unique |
| KDD Cup 99 `corrected` | official later test set, de-duplicated (E2 only) | 311,029 → 77,291 | 122 | 38.0 % unique; 4,022 records of 17 unseen attack types |
| UNSW-NB15 | official partition (training 175,341 + testing 82,332), pooled | 257,673 | 196 | 68.1 % / 55.1 % |
| UNSW-NB15 full release | 49-column version with IPs, ports and timestamps (E2/E3 only) | 2,280,090 (mirror) | – | – |

The paper quotes 49 UNSW-NB15 "features"; in the full release two of these are the labels (`attack_cat`, `Label`), and the commonly used partition has 42 features. KDD99 came from the figshare copy used by scikit-learn (UCI's server returned HTTP 403). The other files came from public Hugging Face mirrors; all row counts were checked against the published sizes.

### Pipeline

1. Split: stratified 80/10/10 random split (Table 5), repeated for seeds 0–4. The seed also fixes network initialisation and RF randomness.
2. Pre-process: one-hot encoding of `protocol_type`/`service`/`flag` (KDD99) or `proto`/`service`/`state` (UNSW-NB15), and Min-Max scaling. Both are fitted on the training split only.
3. Feature reducer: trained with Adam (1e-3) and early stopping on validation loss with patience 10 (Table 5), at batch 1,024 and at most 30 epochs (our compute budget; E0 checks the paper's batch 128 / 100 epochs).
4. Random Forest: 50 trees, max\_depth 20, max\_leaf\_nodes 1500, min\_samples\_split 2, min\_samples\_leaf 1, Gini (Table 4), trained on the reduced features.

**Three readings of the feature reducer.** The paper supports three incompatible readings, so we implemented all three and report each.

| Reading | What the network outputs | Basis in the paper |
| --- | --- | --- |
| A (main) | 1-D CNN (two conv + pool blocks, dense 64) whose penultimate layer has 18 / 22 tanh units; those activations feed the RF | "CNN extracts features", Fig. 3, the 18 / 22 counts |
| B | Same CNN; the 18 / 22 original features with the largest mean \|gradient × input\| on the validation set are kept | "feature selection", "identify relevant features" |
| C | One hidden layer of 13 sigmoid units (Eqs. 1–8); the 13 activations feed the RF | Table 4, Eqs. 1–8 |

### Deviations and why

- **Framework and hardware.** PyTorch on a CPU (Intel i7-13650HX, 20 threads), not TensorFlow 2.9 on an RTX 3060. The available bandwidth made the 2.5 GB GPU build impractical. Optimiser, learning rate and patience follow Table 5. To fit about 100 network trainings into CPU time, we used a smaller CNN (8/16 channels), batch 1,024 and at most 30 epochs. Check E0 re-runs three seeds with the paper's batch 128 and 100-epoch budget.
- **Reducer training size.** On KDD99 the reducer sees a stratified 200,000-row subsample of the 859,993 training rows; the RF still uses every row. The flag `--reducer-max-train 0` removes the cap on a GPU.
- **Baselines.** NBFS, NBTree and C4.5 are not defined precisely enough to re-implement (their citations point to unrelated papers). They are replaced by well-defined models run on the same split: CART decision tree, Gaussian Naïve Bayes, logistic regression, histogram gradient boosting, two RF variants, a single-threshold stump, and a non-learning Tukey boxplot rule (Arp et al. §4.4).
- **Re-sampling** is off in the reproduction, because the paper gives neither the method nor the ratios; it is tested in E1.

Everything is scripted: `python run_all.py` regenerates every number and figure in this report, and `notebooks/colab_run_all.ipynb` does the same on Colab.

## 3. Reproduction results

The method runs, and under the paper's stated protocol (random 80/10/10 split) our CNN-RF scores *higher* than the paper on KDD99 (99.85 % vs. 97.36 % accuracy). But in every setting the CNN step makes the forest slightly worse, not better. On UNSW-NB15, the paper's numbers match the official training → testing partition, not a random split.

### KDD99 (binary, random split, 5 seeds)

| Model | Accuracy | Precision | Recall | F1 | MCC | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| Paper, CNN-RF (Table 12) | 97.36 | 98.46 | 95.62 | 96.27 | – | – |
| Paper, RF without reduction "RFO" (Table 12) | 89.00 | 90.21 | 88.16 | 89.32 | – | – |
| Ours, CNN-RF reading A (embedding) | 99.85 ± 0.02 | 99.86 ± 0.02 | 99.54 ± 0.07 | 99.70 ± 0.04 | 0.996 | 0.05 |
| Ours, CNN-RF reading B (feature subset) | 99.95 ± 0.02 | 99.93 ± 0.04 | 99.85 ± 0.04 | 99.89 ± 0.04 | 0.999 | 0.02 |
| Ours, MLP13-RF reading C (Eqs. 1–8) | 99.89 ± 0.00 | 99.91 ± 0.01 | 99.63 ± 0.03 | 99.77 ± 0.01 | 0.997 | 0.03 |
| Ours, RF on all features (paper's RF settings) | 99.97 ± 0.01 | 99.98 ± 0.01 | 99.88 ± 0.02 | 99.93 ± 0.01 | 0.999 | 0.01 |

Percent, mean ± s.d. over seeds 0–4; 859,993 training and 107,500 test records. The paper's plain-RF baseline (89 %) is 11 points below our plain RF with the paper's own hyper-parameters, so the 8.4-point gain the paper attributes to the CNN does not appear.

### UNSW-NB15 (binary)

| Model and protocol | Accuracy | Precision | Recall | F1 | MCC | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| Paper, CNN-RF (Table 10, test) | 89.12 | 84.92 | 97.23 | 91.02 | – | – |
| Paper, CNN-RF (Table 13, test) | 82.70 | 76.61 | 96.78 | 86.99 | – | – |
| Ours, CNN-RF, random 80/10/10 split | 92.52 ± 0.20 | 94.39 ± 0.48 | 93.89 ± 0.58 | 94.13 ± 0.16 | 0.838 | 9.9 |
| Ours, RF on all features, random split | 94.34 ± 0.17 | 95.27 ± 0.33 | 95.91 ± 0.13 | 95.59 ± 0.13 | 0.877 | 8.4 |
| Ours, CNN-RF, official train → test partition | 84.55 ± 0.25 | 78.53 ± 0.31 | 99.03 ± 0.11 | 87.59 ± 0.16 | 0.711 | 33.2 |
| Ours, RF on all features, official partition | 86.23 ± 0.04 | 80.50 ± 0.07 | 98.95 ± 0.08 | 88.78 ± 0.03 | 0.740 | 29.4 |

The official partition reproduces the paper's pattern of high recall with lower precision. Our CNN-RF numbers fall between the paper's Tables 13 and 10. A random split gives scores 8 points higher with a balanced precision/recall profile, which the paper never reports.

### Baselines and multiclass

On the same splits, simple models match or beat CNN-RF. On KDD99, a decision tree (99.93 % F1), gradient boosting (99.97 %) and logistic regression (99.10 %) all beat the paper's 96.27 %. A single-threshold stump on `same_srv_rate` reaches 97.88 % accuracy, above the paper's headline. On UNSW-NB15 the forest, boosting and a plain decision tree all beat CNN-RF.

![Dot plot of F1 and MCC on KDD99 for the three CNN-RF readings and eight baselines, with the paper's reported CNN-RF F1 of 96.27 as a dashed line](../figures/F2_baselines_kdd99.png)

*Figure 1. KDD99, same split and seeds for every model (mean of 5 seeds). Blue: the paper's method under our three readings. The dashed line is the F1 the paper reports for CNN-RF.*

On the 5-class KDD99 task, CNN-RF reaches 99.85 % accuracy and 86.2 % macro-F1; RF on all features reaches 99.97 % and 89.8 %. On the 10-class UNSW-NB15 task, CNN-RF reaches 79.8 % accuracy and 45.7 % macro-F1; RF reaches 82.5 % and 49.3 %. The paper's Table 11 reports 67.03 % accuracy and an F1 of 52.36 %, which is inconsistent with its own precision and recall.

The three readings of the reducer agree on the conclusion. B (a CNN-ranked subset of 18 / 22 original features) comes closest to plain RF, and A (the embedding) is lowest.

## 4. Reproducibility analysis

The paper cannot be reproduced number-for-number, and no single protocol could produce all its numbers. The protocol behind most of them can still be identified, and our results agree with it where it can. Appendix A lists every gap with its likely cause. In short: the two UNSW-NB15 gaps (Tables 10 and 13) are explained by the evaluation protocol. The KDD99 headline (+2.5 points for us) and the run-time claim are partly explained. Three remain unexplained: the 89 % plain-RF baseline, KDD99 Table 13, and the 10-class Table 11.

### Internal consistency of the paper

For binary metrics on one test set, accuracy, precision and recall fix the test set's attack share. In Figs. 5–8, the four methods on the "same" KDD99 test set imply shares of 32.8 %, 9.9 %, 56.5 % and 55.9 %. In Table 12, the four rows imply 44.9 %, 51.4 %, 37.6 % and 58.1 %. Figs. 5–8 and Table 12 give different numbers for the same method on the same data (recall 92.12 % vs. 95.62 %). Seven of the 16 reported F1 values differ by more than 0.5 points from the harmonic mean of their own precision and recall (Table 11 by 20.7 points). These checks are scripted in `src/paper_consistency.py`. By contrast, all five rows of Table 10 imply a 54–56 % share, which is internally consistent and points to the official UNSW-NB15 test partition.

### Sensitivity to our own choices

- **Seeds:** s.d. ≤ 0.07 points (KDD99) and ≤ 0.6 points (UNSW-NB15) on every binary metric.
- **Reading of the reducer:** the three readings differ by ≤ 0.2 F1 points on KDD99 and ≤ 1.3 points on UNSW-NB15. None beats RF on all features.
- **Training budget:** our CPU budget is checked against the paper's batch 128 / 100 epochs in E0 (§5.2).
- **Reducer training size:** the KDD99 reducer sees 200,000 of 859,993 rows; the forest sees all of them.

### Transparency

The Random Forest is the only fully specified component. Missing or contradictory: the network architecture and how it yields 18 / 22 features; the split protocol (80/10/10 *and* 5-fold CV); the order of pre-processing relative to the split; the re-sampling; metric averaging; baseline implementations; seeds and variance; code. The data are public but marked "available on request". The full checklist is in `docs/reproducibility_analysis.md`.

## 5. ML pitfall audit (Arp et al., 2022)

### 5.1 Part A – Desk audit, frozen before the experiments

The desk audit found seven pitfalls Present or Partly present and three Unclear from text. After the experiments, nine are Present or Partly present and only P5 stays unclear. The "Desk audit" column was fixed from the paper alone before any model was trained (`audit/02_part_a_desk_audit.md`); the last column is the Part C update. Scale and the *(but discussed)* tag follow Arp et al. §3. The evidence behind each frozen classification is in Appendix B.

| ID | Pitfall | Desk audit (frozen) | Claims | Impact | After experiments |
| --- | --- | --- | --- | --- | --- |
| P1 | Sampling bias | Present *(but discussed)* | C1 C3 C5 C7 C8 | High | **Present:** −7 to −8 points on separately collected data; testbed TTL fingerprint (E2, E3) |
| P2 | Label inaccuracy | Unclear from text | C1–C5 | Medium | **Partly present:** 15.7 % of UNSW-NB15 records share their feature vector with another attack category |
| P3 | Data snooping | Partly present | C1 C2 C3 C5 C7 | High | **Present:** temporal split (−7.2 / −8.0); 45 % duplicate test rows (+2.5 to +4.3); leaky re-sampling would add +12 to +15 macro-F1 (E1, E1b, E2) |
| P4 | Spurious correlations | Unclear from text | C1 C2 C3 C5 | High | **Present:** source TTL alone gives 87.2 %; all attacks come from one /24 subnet; TTL removal costs only 0.3 F1 (E3) |
| P5 | Biased parameter selection | Unclear from text | C1 C2 C3 | Medium | **Unclear:** not testable from the text |
| P6 | Inappropriate baseline | Present | C2 C3 C4 | High | **Present:** plain RF beats CNN-RF; a one-threshold stump beats the headline (E4) |
| P7 | Inappropriate measures | Partly present | C1 C3 C6 | Medium | **Present:** accuracy hides a 33 % FPR; TPR at 0.1 % FPR is 0 % (E5) |
| P8 | Base rate fallacy | Present | C1 C6 C8 | High | **Present:** 34 % / 2.9 % real alarms at 1 % prevalence (E5) |
| P9 | Lab-only evaluation | Present *(but discussed)* | C4 C7 C8 | High | **Present:** 10–16× slower inference; drift (E2, E6) |
| P10 | Inappropriate threat model | Present | C8 | Medium | **Present:** a TTL change cuts recall 93.9 → 69.7 % (E7) |

**Partner agreement.** The two independent audits and the count of identical classifications before discussion are recorded in `audit/02_part_a_desk_audit.md`: \[\_\_ / 10 identical; one line per disagreement – to be completed by the pair\].

### 5.2 Part B – Empirical tests

Of nine tests (eight pre-registered, one added as an amendment), six confirmed their prediction, two did so only in part (E2, E4) and one was refuted (E3b). Every hypothesis and threshold was written down before its run (`audit/03_part_b_preregistration.md`, with five logged amendments). Each test changes one flag of the reproduction pipeline; splits, seeds, RF settings and network budget stay fixed. The decision rule: confirmed if the effect has the predicted sign, passes the threshold, and exceeds 2 × the seed s.d. Seeds 0–2 unless noted.

| Test | Pitfall | Pre-registered hypothesis | Result (mean ± s.d.) | Verdict | Claims |
| --- | --- | --- | --- | --- | --- |
| E1 | P3 test snooping | Fitting the scaler and re-sampling on all data before the split raises 5-class macro-F1 by ≥ 2 points; binary accuracy moves < 0.5 | KDD99 macro-F1 85.20 ± 2.80 → 99.69 ± 0.03 (+14.5); U2R recall 73 → 100 %. UNSW-NB15 49.45 → 62.32 (+12.9). Binary accuracy −0.06 | Confirmed | C6 |
| E1b | P3 / P1 duplicates | Removing duplicate records before the random split lowers accuracy by ≥ 0.5 | 45.2 % of UNSW-NB15 test rows have their exact feature vector in training. Removing duplicates: RF 94.37 → 91.82 (−2.6), CNN-RF 92.59 → 88.26 (−4.3) | Confirmed | C3, C5 |
| E2 | P3 temporal / P1 | On separately collected test data, accuracy and F1 drop ≥ 5 (KDD99) and F1 ≥ 2 (UNSW-NB15); recall on the 17 unseen KDD99 attack types < 50 % | KDD99 `corrected`: CNN-RF accuracy 99.84 → 92.62 (−7.2), F1 −10.1, unseen-type recall 42.7 ± 9.0 %. UNSW-NB15 official test: accuracy −8.0, F1 −6.6 | Partly: confirmed on KDD99 and the UNSW-NB15 official split; refuted for the UNSW-NB15 session split (−1.2 F1) | C1, C5, C7 |
| E3a | P4 artifact | Source TTL (`sttl`) alone gives ≥ 85 % accuracy | 87.23 ± 0.21 % accuracy, 90.90 F1, with one threshold | Confirmed | C1, C3, C5 |
| E3b | P4 artifact | Removing `sttl`, `dttl`, `ct_state_ttl` lowers CNN-RF F1 by ≥ 1 | CNN-RF −0.33, RF −0.02 F1 | Refuted | – |
| E4 | P6 baselines | RF on all features is within ±0.5 F1 of CNN-RF; a much simpler model is within 1 point | RF minus CNN-RF: +0.23 (KDD99), +1.46 (UNSW-NB15) F1, both > 2 s.d. A decision tree and gradient boosting beat CNN-RF on both. A one-threshold stump reaches 97.88 % on KDD99, above the paper's 97.36 % | Partly: no CNN benefit confirmed; on UNSW the CNN hurts | C2, C3 |
| E5 | P7 / P8 | Precision at 0.1 % attack prevalence < 90 % (random split) and < 50 % (shifted test) | KDD99: 68.5 ± 3.3 % random, 4.9 ± 0.2 % `corrected`. UNSW-NB15: 0.95 % random, 0.30 % official test | Confirmed | C1, C6, C8 |
| E6 | P9 | CNN-RF inference throughput is below RF on all features | KDD99: 95,500 vs 1,554,000 flows/s; UNSW-NB15: 87,000 vs 907,000 flows/s. Training 230 s vs 13.5 s (KDD99) | Confirmed | C4 |
| E7 | P10 | Setting attack flows' TTL to the most common benign value cuts CNN-RF recall by ≥ 20 points | `sttl` only: 93.9 → 77.4 ± 12.5 (−16.5). `sttl` + `ct_state_ttl`: → 69.7 ± 13.9 (−24.2). RF: 95.9 → 91.9 / 72.7 | Confirmed (2-feature variant); inconclusive (`sttl` only) | C8 |

**What the tests mean.**

- **Data (E1, E1b, E2).** The headline numbers depend on how the test set is drawn. A random split of the paper's data puts near-copies of training rows into the test set. Testing on separately collected traffic costs 7–10 points, and fewer than half of the unseen KDD99 attack types are caught. That is the opposite of claim C7.
- **Artifacts (E3, E7).** UNSW-NB15 labels can be read off the testbed's TTL values. E3b shows the model has other routes to the label once TTL is removed, so a refuted hypothesis here does not clear P4. E7 shows the dependence is real and exploitable: an attacker who sets TTL on their own packets evades a quarter of detections.
- **Evaluation (E4–E6).** The CNN adds cost (10–16× slower inference) and no accuracy over the forest it feeds. Operationally, accuracy hides alarm rates no analyst could work with: at 1 % prevalence, two thirds of KDD99 `corrected` alarms and 97 % of UNSW-NB15 alarms are false.

![Grouped bars of CNN-RF F1 and MCC under a random split vs. separately collected test data for KDD99, UNSW-NB15 and the full UNSW-NB15 release](../figures/F3_shift.png)

*Figure 2. E2: CNN-RF under the paper's random split (orange) and on separately collected test data (blue).*

![Line chart of expected alarm precision of CNN-RF against attack prevalence on a log scale](../figures/F4_base_rate.png)

*Figure 3. E5: share of CNN-RF alarms that are real attacks as attacks become rare, computed from each setting's measured TPR and FPR.*

**Full release and training budget (Appendix D).** On the full 2.28 M-flow UNSW-NB15 release, training on the January session and testing on February costs CNN-RF only 1.2 F1 points; this part of H2 is refuted, because both sessions come from the same testbed. Adding IPs, ports and timestamps helps a forest by +0.8 F1 on a random split but costs 4.4 points across sessions (H3c confirmed). Re-training with the paper's own budget (E0: batch 128, ≤ 100 epochs) gains +0.71 / +0.13 F1 and still leaves CNN-RF below plain RF.

### 5.3 Part C – Revised claims

Two claims survive with qualifications, six do not hold, and none holds as stated. Our reproduction even exceeds the paper's KDD99 numbers under its own protocol, but those numbers fall by 7–10 points once the pitfalls we confirmed are corrected.

**Reported vs. reproduced vs. pitfall-corrected (CNN-RF, binary).** *Pitfall-corrected* means: pre-processing fitted on training data only, de-duplicated data, and a separately collected test set (KDD99 `corrected`; UNSW-NB15 official testing partition). For UNSW-NB15 the TTL artifact features are also removed. Seeds 0–2 for the corrected column, 0–4 otherwise.

| Dataset | Metric | Reported | Reproduced (random split) | Pitfall-corrected |
| --- | --- | --- | --- | --- |
| KDD99 | Accuracy | 97.36 | 99.85 ± 0.02 | 92.62 ± 0.34 |
| KDD99 | F1 | 96.27 | 99.70 ± 0.04 | 89.55 ± 0.54 |
| KDD99 | Real alarms at 1 % attack prevalence | not reported | 95.6 | 34.0 |
| UNSW-NB15 | Accuracy | 89.12 | 92.52 ± 0.20 | 81.86 ± 0.09 |
| UNSW-NB15 | F1 | 91.02 | 94.13 ± 0.16 | 85.57 ± 0.08 |
| UNSW-NB15 | Real alarms at 1 % attack prevalence | not reported | 8.8 | 2.6 |

Precision, recall, MCC and FPR for all three columns are in Appendix E.

**Verdict per claim.**

| Claim | Verdict | Justification |
| --- | --- | --- |
| C1 – 97.36 % accuracy, 98.46 % precision on KDD99 | Holds with qualifications | Reproduced and exceeded on a random split (99.85 %). On separately collected test data accuracy falls to 92.6 %, and at 1 % prevalence only 34 % of alarms are attacks. |
| C2 – CNN feature reduction improves RF | Does not hold | RF on all features beats CNN-RF on both datasets under all three readings of the reducer (+0.23 and +1.46 F1). The paper's 89 % plain-RF baseline cannot be reproduced; we get 99.97 %. PCA and GA were not re-run. |
| C3 – beats NBFS, C4.5, NBTree; best on UNSW-NB15 | Does not hold | The named baselines are not reproducibly defined. A plain decision tree (C4.5's closest analogue), gradient boosting and RF all beat CNN-RF on both datasets. |
| C4 – computationally efficient | Does not hold | On one machine, CNN-RF trains 17× (KDD99) to 100× (UNSW-NB15) longer and predicts 10–16× slower than the forest without the network. |
| C5 – carries over to UNSW-NB15 (96.72 % DR, 86.99 % F1) | Holds with qualifications | Matched on the official partition (recall 99.0 %, F1 87.6 %), but with a 33 % false-positive rate, and partly by reading a testbed TTL artifact. |
| C6 – handles class imbalance, fewer false alarms | Does not hold | Rare classes stay poorly detected (UNSW-NB15 Backdoor 9 % and Analysis 13 % recall; 10-class macro-F1 49 %). Large minority-class gains appear only when re-sampling leaks into the test set (E1). |
| C7 – deals effectively with new attacks | Does not hold | Only 42.7 ± 9.0 % of the 17 attack types unseen in training are detected on KDD99 `corrected`. |
| C8 – practical for real deployment | Does not hold | Alarm precision collapses at realistic prevalence; performance drops on later data; a TTL change evades a quarter of detections; inference is 10–16× slower than plain RF. |

**Three recommendations to the authors**, in the style of Arp et al.'s "dos":

1. **Do evaluate on data the model could not have seen.** Use the official later test sets (KDD99 `corrected`, the UNSW-NB15 testing partition) or a later capture. Remove duplicates, fit every pre-processing and re-sampling step on training data only, and say which protocol produced each reported number.
2. **Do compare against simple, well-defined baselines on the same split, and publish what is needed to re-run.** At minimum: the forest on all features, a decision tree, and a one-feature threshold. An extra network stage must beat the forest it feeds. Release code, seeds and variance over runs.
3. **Do report what an operator will experience.** Report FPR, MCC, TPR at low FPR and precision at realistic attack prevalence (≤ 1 %). Name the features the model relies on (here TTL and connection-rate fields), and test an adaptive attacker who controls those features.

## 6. Extensions

Four additions go beyond the paper and the required pitfall tests. Each is scripted and separate from the reproduction pipeline.

1. **A consistency checker for reported metrics** (`src/paper_consistency.py`). From accuracy, precision and recall it recovers the attack share a binary test set must have had, and checks F1 against 2PR/(P + R). Applied to this paper, it shows that rows of one figure cannot share a test set, and it identified the UNSW-NB15 protocol (§4). It works on any paper that reports these four numbers.
2. **Three readings of an under-specified method.** Running the embedding, feature-subset and literal-equation readings side by side tests whether a conclusion depends on our interpretation. Here it does not: no reading beats the forest on all features.
3. **Label-conflict analysis for P2** (`src/label_conflicts.py`). Counting identical feature vectors with different labels turns "unclear" into a number. It also bounds achievable accuracy: 15.7 % of UNSW-NB15 records are affected at the attack-category level.
4. **A pitfall-corrected pipeline.** The flag set used for the corrected column of §5.3 is a reusable evaluation profile (`corrected_*` and `p3t_*` in `run_all.py`). It combines training-only fitting, de-duplication, a separately collected test set, artifact-feature removal and base-rate-aware metrics.

## 7. Conclusion and future work

The paper's numbers can be reproduced, and even exceeded, but they do not deserve to be believed as a description of a deployable detector. On a random split of de-duplicated KDD99, our CNN-RF reaches 99.85 % accuracy against the reported 97.36 %. On UNSW-NB15 the official partition reproduces the paper's pattern within a few points.

The audit shows what those numbers rest on. Random splits of lab captures, with duplicates crossing the split, inflate scores by 2.5 to 10 points. A testbed artifact (TTL) alone gives 87 % on UNSW-NB15, and changing it evades a quarter of detections. Plain Random Forest, with no network in front of it, is more accurate and an order of magnitude cheaper. At a realistic 1 % attack rate, most alarms would be false.

Of the eight claims, two hold with qualifications and six do not. Nine of the ten Arp et al. pitfalls are present after testing; only P5 remains unclear. Many of the paper's numbers are mutually inconsistent, so they cannot all come from one experiment.

**Future work.**

- Re-run the reproduction on a GPU with the paper's full training budget for every seed. E0 does this for three seeds.
- Test the corrected pipeline on a modern, temporally split dataset (e.g. CIC-IDS2017/2018 with the published label corrections).
- Mount a problem-space evasion and a training-data poisoning attack against the detector, beyond the feature-space TTL change tested here.
- Ask the authors for their code and test split, to explain the gaps we marked unexplained (plain RF at 89 %, Table 13).

## 8. Contributions and AI use

**Contributions** (to be completed by the pair):

| Task | Partner A | Partner B |
| --- | --- | --- |
| Paper analysis and claims (Task 1) | \[ \] | \[ \] |
| Independent desk audit (Part A) | \[own column\] | \[own column\] |
| Reproduction code and runs (Task 2) | \[ \] | \[ \] |
| Pitfall experiments (Part B) | \[ \] | \[ \] |
| Report and presentation | \[ \] | \[ \] |

**AI use.** We used an AI coding assistant (Claude, Anthropic) extensively. It located the open-access paper and datasets, wrote the pipeline (`src/`, `run_all.py`, `make_report.py`), ran the experiments, and drafted the audit tables, this report and the slides from our instructions. The two independent desk audits (Part A) and the agreement count were done by us without the assistant. We checked the code paths for leakage, re-derived the key numbers from the raw result files, and can explain every design choice and audit classification. \[Edit this paragraph so it describes exactly what each of you did and reviewed.\]

## References

1. P. Azizi Doost, S. Sarhani Moghadam, E. Khezri, A. Basem, M. Trik. A new intrusion detection method using ensemble classification and feature selection. *Scientific Reports* 15, 13642 (2025). [doi:10.1038/s41598-025-98604-w](https://doi.org/10.1038/s41598-025-98604-w); open-access copy [PMC12009975](https://europepmc.org/article/PMC/PMC12009975).
2. D. Arp, E. Quiring, F. Pendlebury, A. Warnecke, F. Pierazzi, C. Wressnegger, L. Cavallaro, K. Rieck. Dos and Don'ts of Machine Learning in Computer Security. *USENIX Security Symposium*, 2022. [arXiv:2010.09470](https://arxiv.org/abs/2010.09470).
3. KDD Cup 1999 Data, UCI KDD Archive (1999); full training file via [figshare 5976045](https://ndownloader.figshare.com/files/5976045) (the copy used by scikit-learn); `corrected` test set via [Hugging Face akahana/kdd-cup-1999](https://huggingface.co/datasets/akahana/kdd-cup-1999).
4. N. Moustafa, J. Slay. UNSW-NB15: a comprehensive data set for network intrusion detection systems. *MilCIS*, 2015. [Dataset page](https://research.unsw.edu.au/projects/unsw-nb15-dataset); files via Hugging Face mirrors [Mireu-Lab/UNSW-NB15](https://huggingface.co/datasets/Mireu-Lab/UNSW-NB15) and [Mouwiya/UNSW-NB15](https://huggingface.co/datasets/Mouwiya/UNSW-NB15).
5. M. Tavallaee, E. Bagheri, W. Lu, A. A. Ghorbani. A detailed analysis of the KDD CUP 99 data set. *IEEE CISDA*, 2009.
6. J. McHugh. Testing intrusion detection systems: a critique of the 1998 and 1999 DARPA intrusion detection system evaluations. *ACM TISSEC* 3(4), 2000.
7. F. Pedregosa et al. Scikit-learn: machine learning in Python. *JMLR* 12, 2011. A. Paszke et al. PyTorch: an imperative style, high-performance deep learning library. *NeurIPS*, 2019.

## Appendix

### A. Every gap between the paper and our reproduction (Task 3)

| Reported (paper) | Ours | Gap | Cause | Status |
| --- | --- | --- | --- | --- |
| KDD99 CNN-RF accuracy 97.36 % (Table 12) | 99.85 ± 0.02 % (random split) | +2.5 | The paper's metrics imply a 45 % attack share in its test set; a random split of de-duplicated KDD99 has 24 %. The test set differs, and the protocol is not given. | Partly explained |
| KDD99 plain RF "RFO" 89.00 % (Table 12) | 99.97 ± 0.01 % | +11.0 | No configuration of the stated forest on KDD99 that we tried gets below 99.9 %. The baseline must have been run differently or copied; its citation points to an unrelated paper. | Unexplained |
| KDD99 CNN-RF test accuracy 84.36 %, recall 98.44 % (Table 13) | 92.62 % / 83.2 % on the official `corrected` set (E2) | – | Its implied 54 % attack share fits neither our random split (24 %) nor `corrected` (38 %). It would fit NSL-KDD's test set (57 %), but that is an unverified hypothesis. | Unexplained |
| UNSW-NB15 CNN-RF 89.12 / 84.92 / 97.23 / 91.02 (Table 10) | Official partition: 84.55 / 78.53 / 99.03 / 87.59 | −3 to −6 | Protocol: all Table 10 rows imply a 54–56 % attack share, matching the official testing partition (55.1 %). The remaining gap is plausibly the unspecified network and our CPU training budget. | Explained (protocol); residual partly explained |
| UNSW-NB15 CNN-RF 82.70 / 76.61 / 96.78 / 86.99 (Table 13) | Official partition: 84.55 / 78.53 / 99.03 / 87.59 | +0.6 to +2.3 | Same protocol as above. | Explained |
| UNSW-NB15 10-class accuracy 67.03 %, F1 52.36 % (Table 11) | CNN-RF 79.76 % accuracy, 45.69 % macro-F1 | +12.7 acc | The paper's F1 is inconsistent with its own precision and recall (73.06 expected), and the averaging is not stated. | Unexplained |
| CNN-RF only slightly slower than RF: 14.21 s vs 12.45 s (Table 12) | KDD99: training 230 s vs 13.5 s, inference 16× slower (UNSW-NB15: 10×) | – | Different hardware (their GPU, our CPU) and an undefined timing protocol. With either, the network adds cost that plain RF does not have. | Partly explained |

### B. Desk audit with full evidence (Part A, frozen before the experiments)

| ID | Desk audit (frozen) | Evidence in the paper |
| --- | --- | --- |
| P1 Sampling bias | Present *(but discussed)* | Lab captures (DARPA 1998 testbed; IXIA generator, which the paper calls "real-world traffic"); class ratios re-sampled "where necessary"; \~80 % attacks in raw KDD99. The conclusion admits KDD99 is outdated and the model "excels in controlled settings". |
| P2 Label inaccuracy | Unclear from text | Labels taken as shipped with the datasets; no label checks, noise handling or discussion. |
| P3 Data snooping | Partly present | Random 80/10/10 split / 5-fold CV over time-ordered captures; the official later test sets are unused; Min-Max scaling on "training and testing data"; re-sampling order and the reducer's training data are not given (Arp et al. Table 8: temporal snooping and aging datasets present, test snooping unclear). |
| P4 Spurious correlations | Unclear from text | The 18 / 22 selected features are never named; the 49 UNSW-NB15 "features" include IPs, ports and timestamps; no explanation or importance analysis. |
| P5 Biased parameter selection | Unclear from text | Grid search and "trial and error" without saying which data; a validation split exists but is not said to guide tuning; γ sweeps read off test ROC curves. |
| P6 Inappropriate baseline | Present | Older, loosely defined baselines (NBFS, NBTree, C4.5, SVM) with unrelated citations; plain RF at 89 %; no non-learning baseline; Table 8 mixes KDD'99 and NSL-KDD numbers. Credit: plain RF, PCA and GA ablations are included. |
| P7 Inappropriate measures | Partly present | Accuracy headline; no FPR, MCC, PR curve or TPR at low FPR for the proposed method; MAE / RMSE / SSE for a classifier; averaging unstated. Credit: precision, recall and F1 are reported. |
| P8 Base rate fallacy | Present | False positives never set against a realistic prevalence; test sets keep 24–80 % attacks; "FPR < 12 %" called the desired level. |
| P9 Lab-only evaluation | Present *(but discussed)* | Run times without data size, throughput, memory or hardware context; drift and "adapts to evolving traffic" claims untested. The conclusion says real-world scalability needs more work. |
| P10 Inappropriate threat model | Present | No threat model; no evasion or poisoning test; robustness to noise and poisoning asserted, not evaluated. |

### C. Additional figures

![Bar chart of the share of UNSW-NB15 records per source TTL value for normal and attack traffic](../figures/F5_ttl_artifact.png)

*Figure A1. E3: the testbed fingerprint. Normal traffic mostly has source TTL 31; attacks almost only 254 or 62.*

![Bar chart of attack recall for CNN-RF and RF before and after the attacker sets the TTL fields to the most common benign value](../figures/F7_evasion.png)

*Figure A2. E7: attack recall when the attacker sets `sttl` (and `ct_state_ttl`) to the most common benign value (UNSW-NB15, seeds 0–4).*

![Grouped bars of accuracy, precision, recall and F1 for CNN-RF: reported by the paper, reproduced on a random split, and after pitfall corrections, for KDD99 and UNSW-NB15](../figures/F1_reported_reproduced_corrected.png)

*Figure A3. The Part C three-column comparison (§5.3) as a picture: reported (blue), reproduced on the paper's protocol (orange) and pitfall-corrected (green).*

### D. Full UNSW-NB15 release and the E0 training-budget check

**Full UNSW-NB15 release (2.28 M flows, seeds 0–2).** These runs train on the January capture session (978,482 flows, 2.0 % attacks) and test on the February session (1,192,887 flows, 19.3 % attacks).

| Test | Setting | Random split | January → February | Reading |
| --- | --- | --- | --- | --- |
| E2 (H2, UNSW part) | CNN-RF F1 | 96.52 ± 0.25 | 95.30 ± 0.06 | −1.2 points: below the pre-registered 2-point threshold, so refuted for this split. Both sessions come from the same testbed. |
| E2 | CNN-RF real alarms at 1 % prevalence | – | 33.4 ± 1.2 % | FPR 2.0 %: most alarms still false |
| E3c (H3c) | RF + IPs, ports, timestamps vs. without: F1 | 98.46 vs 97.66 (+0.80) | 91.67 ± 6.26 vs 96.02 (−4.35) | Confirmed: identifiers help only when train and test share hosts and time, and become harmful and unstable across sessions |

In the full release the forest's two most important features are `ct_state_ttl` and `sttl`, together 37 % of its Gini importance. Once identifiers are allowed, `srcip` and `dstip` join them at the top.

**E0 – our training budget vs. the paper's.** Retraining CNN-RF with batch 128 and up to 100 epochs, as in the paper's Table 5, improves F1 by +0.71 on UNSW-NB15 (94.91 ± 0.07) and +0.13 on KDD99 (99.82 ± 0.03), seeds 0–2, using 77 and 69 epochs on average. CNN-RF still stays below the forest on all features on the same seeds (95.61 and 99.94 F1). Our compute shortcut therefore does not change any verdict.

### E. Reported vs. reproduced vs. pitfall-corrected, all metrics

| Dataset | Metric | Reported | Reproduced (random split) | Pitfall-corrected |
| --- | --- | --- | --- | --- |
| KDD99 | Accuracy | 97.36 | 99.85 ± 0.02 | 92.62 ± 0.34 |
| KDD99 | Precision | 98.46 | 99.86 ± 0.02 | 96.90 ± 0.11 |
| KDD99 | Recall | 95.62 | 99.54 ± 0.07 | 83.24 ± 1.03 |
| KDD99 | F1 | 96.27 | 99.70 ± 0.04 | 89.55 ± 0.54 |
| KDD99 | MCC | not reported | 0.996 | 0.845 |
| KDD99 | FPR | not reported | 0.05 | 1.63 |
| KDD99 | Precision at 1 % attack prevalence | not reported | 95.6 | 34.0 |
| UNSW-NB15 | Accuracy | 89.12 | 92.52 ± 0.20 | 81.86 ± 0.09 |
| UNSW-NB15 | Precision | 84.92 | 94.39 ± 0.48 | 76.13 ± 0.14 |
| UNSW-NB15 | Recall | 97.23 | 93.89 ± 0.58 | 97.68 ± 0.35 |
| UNSW-NB15 | F1 | 91.02 | 94.13 ± 0.16 | 85.57 ± 0.08 |
| UNSW-NB15 | MCC | not reported | 0.838 | 0.657 |
| UNSW-NB15 | FPR | not reported | 9.9 | 37.5 |
| UNSW-NB15 | Precision at 1 % attack prevalence | not reported | 8.8 | 2.6 |
