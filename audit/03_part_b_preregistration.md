# Task 4, Part B – Pre-registered pitfall experiments

Written **before** any experiment was run. Every test changes one thing in the reproduced pipeline and keeps
everything else fixed: same pre-processing code, same RF hyper-parameters (50 trees, depth 20, 1500 leaves),
same CNN training budget (Adam 1e-3, batch 128, ≤ 100 epochs, early stopping with patience 10 on the
validation loss), and the same seeds {0, 1, 2, 3, 4}. A seed fixes the data split, the CNN initialisation and
the RF randomness. Results are reported as mean ± standard deviation over the 5 seeds.

"Binary" means attack (positive) vs. normal. All binary precision, recall and F1 values are for the attack
class.

Decision rule for the interpretation: a hypothesis is **confirmed** if the predicted effect has the predicted
sign, exceeds the stated threshold, and is larger than 2 × the pooled seed standard deviation. It is
**refuted** if the effect has the opposite sign or is smaller than the threshold *and* within seed noise.
Anything else is **inconclusive**.

The brief requires at least one test from P1–P5 and one from P6–P8. Four tests are planned, plus two optional
ones (P9, P10).

---

## E1 – P3 data snooping (test snooping: scaling and re-sampling fitted before the split)

* **Why.** The paper applies Min-Max scaling to "training and testing data" and re-samples "where
  necessary" without saying whether either step came before the split (desk audit: *Unclear*).
* **Hypothesis H1.** On the 5-class KDD99 task, fitting the scaler and doing the over/under-sampling on the
  *whole* dataset before splitting raises the CNN-RF **macro-F1 by ≥ 2 points** compared with the clean
  pipeline (fit on training data only). Most of the gain comes from minority-class (U2R, R2L) recall,
  because oversampled copies land in both train and test. On the binary task the leak changes accuracy by
  **< 0.5 points**. If confirmed, macro-level claims of good minority-class handling (C6) would be inflated
  by snooping.
* **Experiment.** Re-sampling scheme (the paper gives none, so this one is our choice): classes above 100,000
  records are under-sampled to 100,000, and classes below 10,000 are randomly over-sampled to 10,000.
  *Clean*: split, then fit the scaler and re-sample on the training part only. *Leaky*: fit the scaler and
  re-sample on the full dataset, then split. Same seeds, same models.
* **Metric.** Macro-F1, per-class recall (5-class); accuracy and F1 (binary).

## E2 – P3 temporal snooping / P1 sampling bias (random split vs. separately collected test data)

* **Why.** The paper uses a random 80/10/10 split. Arp et al. list ignored time dependency and aging
  datasets as snooping. The KDD99 `corrected` test set was recorded in a later period and contains 17 attack
  types absent from the training data. This directly tests C7 ("deals effectively with new attacks").
* **Hypothesis H2.** Training on the full (de-duplicated) KDD99 training data and testing on the
  (de-duplicated) `corrected` set lowers CNN-RF **accuracy and F1 by ≥ 5 points** compared with the random
  split. **Recall on the 17 novel attack types is < 50 %.** For UNSW-NB15, testing on a later capture day
  (or, if timestamps are unavailable, the official test partition) lowers F1 by ≥ 2 points.
* **Experiment.** Same pre-processing, the CNN trained on the training data with a 10 % validation hold-out,
  and the RF trained on the CNN features of the training data. Only the test set changes.
* **Metric.** Accuracy, F1, MCC, recall on known vs. novel attack types.

## E3 – P4 spurious correlations (capture artifacts in UNSW-NB15)

* **Why.** The selected features are not named. UNSW-NB15 has known testbed artifacts: time-to-live (TTL)
  values tied to the generator hosts, plus identifiers and timestamps in the full 49-feature release.
* **Hypothesis H3a.** A single feature, `sttl` (source TTL), in a depth-limited decision tree reaches
  **≥ 85 % binary accuracy** on the random split. That would mean an artifact alone nearly solves the task.
* **Hypothesis H3b.** Removing the TTL-derived features (`sttl`, `dttl`, `ct_state_ttl`) lowers CNN-RF
  **F1 by ≥ 1 point**.
* **Hypothesis H3c** (only if the full 49-feature release can be obtained). Adding identifier and timestamp
  features (`srcip`, `sport`, `dstip`, `dsport`, `stime`, `ltime`) raises RF F1 under a random split by
  ≥ 0.5 points, but not under a temporal split.
* **Metric.** Accuracy, F1, MCC.

## E4 – P6 inappropriate baseline (simple models on the same split)

* **Why.** The paper's plain RF baseline (RFO) scores 89 % accuracy on KDD99, 8 points below CNN-RF, while
  other baselines are older methods whose numbers may come from other papers.
* **Hypothesis H4.** On identical splits and seeds, a Random Forest **with the paper's own
  hyper-parameters on all pre-processed features** matches CNN-RF within **±0.5 points of F1** on both
  datasets. The CNN feature reduction therefore brings no measurable benefit, and the 8.4-point gain in
  Table 12 is not reproduced (C2). We also expect at least one model far simpler than CNN-RF (decision tree,
  gradient boosting, logistic regression, Naïve Bayes, a single-threshold stump, or a Tukey boxplot rule
  calibrated on benign traffic) to come within 1 point of CNN-RF's F1.
* **Experiment.** One split per seed. All models get the same pre-processed training and test matrices. The
  baselines use library defaults; nothing is tuned on the test set.
* **Metric.** Accuracy, precision, recall, F1, MCC.

## E5 – P7 / P8 performance measures and base rate

* **Why.** The headline metric is accuracy at dataset class ratios (~25–80 % attacks). No FPR is reported.
* **Hypothesis H5.** Turning the measured TPR and FPR of CNN-RF into precision at realistic attack
  prevalence π gives **precision < 90 % at π = 0.1 %** on the random split. Under the E2 shift it gives
  **precision < 50 % at π = 0.1 %**. The reported 98.46 % precision therefore does not describe operational
  alarm quality (C1, C8).
* **Experiment.** No retraining. From each run's confusion matrix compute FPR, MCC, PR-AUC, TPR at
  FPR = 1 % and 0.1 % (from RF probability scores), and precision(π) = TPR·π / (TPR·π + FPR·(1 − π)) for
  π ∈ {10 %, 1 %, 0.1 %}.

## E6 (optional) – P9 lab-only evaluation (cost in operation)

* **Hypothesis H6.** End-to-end inference throughput (flows/s, CNN forward pass + RF) of CNN-RF is **lower**
  than that of RF on all features measured on the same machine, contradicting the efficiency claim C4.
* **Metric.** Training time, inference time per 10^5 flows, model size on disk.

## E7 (optional) – P10 threat model (evasion of our own trained model)

* **Why.** If the UNSW-NB15 model relies on TTL artifacts (E3), an attacker who controls their own packets
  can set the IP TTL freely. This is a feasible change at the packet level, not only in feature space.
* **Hypothesis H7.** Replacing `sttl` (and, in a second variant, also `ct_state_ttl`) of attack test flows
  with the most common benign value lowers CNN-RF **recall by ≥ 20 points**.
* **Ethics.** Run only offline against our own model, on the public research dataset.

---

## Amendments (logged after the pre-registration, before the affected runs)

| # | Change | Reason | Effect on the hypotheses above |
|---|---|---|---|
| A1 | Pitfall tests use seeds {0, 1, 2} instead of {0, …, 4}; the reproduction keeps all 5. | CPU-only compute: every test retrains the network. The brief requires ≥ 3 seeds. | None; the decision rule (effect > 2 × pooled seed s.d.) is unchanged. |
| A2 | Reducer budget: mini-batch 1,024 instead of 128, at most 30 epochs (patience 10 kept), and a smaller CNN (8/16 channels). The same budget applies to every condition of every test. New check **E0**: seeds 0–2 on UNSW-NB15 with the paper's budget (batch 128, ≤ 100 epochs). | CPU time (≈ 6–9.5 min per training at the first settings). | None on the hypotheses; E0 reports how much the budget moves CNN-RF. |
| A3 | New check **E1b** (P3/P1): UNSW-NB15 random split after removing duplicate feature vectors. | While loading the data we measured that 36.8 % of the pooled UNSW-NB15 partition rows are exact duplicates. A random split then places copies of training rows in the test set. Measured before any model was trained on UNSW-NB15. | Adds a test; no hypothesis was changed. Prediction: removing duplicates lowers RF/CNN-RF accuracy by ≥ 0.5 points. |
| A4 | The temporal split of the full UNSW-NB15 release trains on the January capture session (22–23 Jan 2015) and tests on the February session (17–18 Feb 2015). | The mirror's timestamps show two sessions; "day 1 vs. day 2" would have put the 23 Jan tail in the test set. | Refines H2/H3c's "later capture day". |
| A5 | E3a was run first (no network needed) while the network library was still downloading. | Environment set-up. | H3a was fixed before the run, as written above. |
