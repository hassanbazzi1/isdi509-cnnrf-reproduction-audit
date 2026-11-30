# Task 1 – Paper analysis

**Paper.** P. Azizi Doost, S. Sarhani Moghadam, E. Khezri, A. Basem, M. Trik, "A new intrusion detection
method using ensemble classification and feature selection", *Scientific Reports* 15, 13642 (2025).
DOI 10.1038/s41598-025-98604-w. Open-access copy: PMC12009975.

Section and table numbers below refer to the published article.

## 1. Problem and motivation

Network intrusion detection systems (IDS) must separate malicious from benign connections. The authors say
that existing ML-based IDS either use every raw feature (so the classifier also learns from noisy, irrelevant
attributes) or rely on deep models that cost too much for real-time use. They also point to class imbalance
in benchmark data such as KDD99 as a source of biased classifiers (Related works, last paragraph).

## 2. Proposed method (as described)

A two-stage "hybrid" pipeline (Fig. 2):

1. **Pre-processing** (Method, bullet list; Evaluation, first paragraph)
   * "Homogenisation": categorical features (`protocol_type`, `service`, `flag`) become numbers.
     One-hot encoding is named in Section 4, while Section 3 only says "replacing alphabetical characters with
     numerical values".
   * "Standardisation": Min-Max scaling to [0, 1].
   * KDD99: duplicate and redundant records are removed.
   * "Oversampling of minority attack types and undersampling of majority classes … where necessary".
2. **Feature reduction with a neural network.** The text calls it both a "conventional" and a "convolutional"
   neural network (CNN). It is said to reduce KDD99 from 41 to **18** features and UNSW-NB15 from 49 to **22**
   features (Feature reduction section). Elsewhere UNSW-NB15 goes from 43 to **21** features (text above
   Table 10). Equations 1–8 describe a fully connected network with **one hidden layer of 13 sigmoid neurons**,
   trained by back-propagation on a squared-error loss (Table 4: 1 hidden layer, 13 neurons, max. 100
   iterations). Table 5 instead lists Adam (lr = 0.001), batch 128, and 100 epochs with early stopping
   (patience 10). The paper never says *how* the network output becomes an 18- or 22-feature set: a learned
   embedding (feature extraction) or a ranked subset of the original columns (feature selection).
3. **Random Forest classification** of the reduced features into "contaminated" and "uncontaminated" traffic.
   The hyper-parameters, chosen by grid search, are n_estimators = 50, max_depth = 20,
   max_leaf_nodes = 1500, min_samples_split = 2, min_samples_leaf = 1, Gini criterion (Random forest section;
   Table 4).

## 3. Experimental set-up

| Item | What the paper states |
|---|---|
| Datasets | KDD Cup 99 (4,898,431 records, 41 features, normal + 4 attack families) and UNSW-NB15 (2,540,044 records, 49 features, 9 attack families). Table 9 also gives 4,998,295 records for KDD99 and 580,000 for UNSW-NB15. |
| Task | The confusion matrix is 2 × 2 (Table 3), so the headline results are binary (attack vs normal). Table 10 is labelled "single classification" and Table 11 "ensemble classification". |
| Split | 80 % training, 10 % validation, 10 % testing, **and** 5-fold stratified cross-validation (Table 5). Which of the two produced the reported numbers is not stated. |
| Metrics | Accuracy, precision, recall, F1 (Eqs. 10–13). Also MAE/RMSE/MSE/SSE (Table 7), a "detection rate" (Table 13), and ROC curves (Figs. 10–11). |
| Baselines | NBFS, NBTree, C4.5 (Figs. 5–8, Tables 6, 7, 10, 11, 14); SVM (Table 10); SVM, Naïve Bayes and gradient-boosted trees for run time (Fig. 9); RF without pre-processing ("RFO"), GA and PCA feature reduction (Table 12); a literature table (Table 8). |
| Environment | Python 3.9, TensorFlow 2.9, scikit-learn 1.1, i7-12700, RTX 3060 (Table 5). |
| Code / data | No code. Data "available from the corresponding author on reasonable request" (both datasets are public). |

## 4. The authors' claims

The claims are numbered so that the pitfall audit (Task 4) can refer to them.

| ID | Claim | Where |
|---|---|---|
| **C1** | On KDD99 the CNN-RF model reaches **97.36 % accuracy, 98.46 % precision, 95.62 % recall and 96.27 % F1** (abstract: "accuracy of 97 % and a precision of over 98 %"). | Abstract, Table 12, Discussion |
| **C2** | Reducing the features with the CNN (41 → 18 on KDD99, 49 → 22 on UNSW-NB15) improves the Random Forest compared with RF without pre-processing (RFO, 89 % accuracy), PCA (91.20 %) and a genetic algorithm (93.41 %). | Feature reduction section, Table 12, Figs. 12–13 |
| **C3** | CNN-RF beats NBFS, C4.5 and NBTree in recall, precision, accuracy and F1, with "more than 10 %" higher accuracy than NBTree and C4.5. On UNSW-NB15 with 43 features it reaches 89.12 % test accuracy and 91.02 % F1, the best of all methods. | Figs. 5–8, Table 10 |
| **C4** | The method is computationally efficient: the lowest test time (2.72 s vs. 3.28–76.28 s, Table 6), faster than SVM, NB and GBT (Fig. 9), and only slightly slower than plain RF (14.21 s vs. 12.45 s, Table 12). | Tables 6, 12, 14; Fig. 9 |
| **C5** | The approach carries over to a second, more modern dataset: on UNSW-NB15 it keeps a **96.72 % test detection rate** and 86.99 % F1. | Table 13 |
| **C6** | The pipeline handles class imbalance (normalisation, CNN features, RF majority voting, re-sampling) and lowers false-positive and false-negative rates. | Contributions list; Feature reduction section |
| **C7** | The model detects **new / unknown attacks**: "capable of effectively dealing with new attacks, as its detection accuracy rate exceeds 97 %". The paper also reports a ~12-point higher detection rate on unknown attacks at FPR < 12 %. | Evaluation results; Fig. 10 and its text |
| **C8** | The model is practical for real deployments (cloud, IoT, industrial control): scalable, robust to noisy data, and adapting to evolving traffic patterns. | Conclusion; Related works |

## 5. Internal inconsistencies noted while reading

These affect reproducibility (Task 3) and are kept separate from the pitfall classification.

| # | Observation |
|---|---|
| R1 | "Conventional" and "convolutional" are used for the same network. The equations describe a one-hidden-layer sigmoid MLP. Fig. 3 is called a "CNN structure", but no convolution, kernel, filter or pooling parameters are given. |
| R2 | The reduced feature counts disagree: 18 (KDD99), 22 vs. 21 (UNSW-NB15). The hidden layer has 13 neurons. UNSW-NB15 is described with both 49 and 43 input features. |
| R3 | The mechanism that turns the network into a feature set is never given (embedding vs. ranked subset of original features). |
| R4 | Table 13 reports **84.36 % test accuracy** on KDD99, while Table 12 and the abstract report 97.36 %. The protocol behind each number is not explained. |
| R5 | Table 11: the proposed method reaches 67.03 % test accuracy with 21 features, below its own 89.12 % with 43 features (Table 10) and below NBFS. Its F1 (52.36 %) is not consistent with its precision (80.32 %) and recall (67.00 %), whose harmonic mean is 73.1 %. |
| R6 | Table 7: RMSE should equal √MSE, but it does not for any row (e.g. 0.54783² = 0.300 ≠ 0.54710). |
| R7 | Table 8: the "Proposed Method" row (SFLO, C4.5-GA-RBF, NSL-KDD, 10 features, 96.9 %) is identical to the NBFs row and describes neither the CNN nor the RF. |
| R8 | Figs. 10–11 and their text describe one-class SVMs on "decomposed regions", a decision tree, and a kernel parameter γ (also listed in Table 4 as γ ∈ [0.0002, 70]). None of these belongs to the CNN-RF method. |
| R9 | The complexity analysis mentions a "reservoir", a "spike-to-stream block" and an "NBTree readout layer", which are not part of the method. |
| R10 | Baseline citations point to unrelated papers (NBTree → ref. 62, a smartphone pupil-tracking paper; RFO → ref. 68, a mobile resource-allocation paper; GA → ref. 69, cellular-traffic generation). "NBFS with 155 neurons" and "NBTree with 4/10 neighbours" do not match the usual meaning of these algorithms. |
| R11 | UNSW-NB15 is said to be "created by the Australian Cyber Security Centre" and "captured from real-world traffic". It was generated in the UNSW Canberra Cyber Range with the IXIA PerfectStorm traffic generator: realistic normal traffic plus synthetic attacks. |
| R12 | Both the conclusion ("evaluated on the KDD99 dataset") and the abstract (KDD99 and UNSW-NB15) are used to frame the results. Table 13's train/test "success rates" have no stated protocol. |

## 6. What the authors did well

* They report precision, recall and F1 alongside accuracy, not accuracy alone.
* They include a plain Random Forest without feature reduction (RFO) and two alternative reducers (PCA, GA). This is the right kind of ablation, even though the numbers are surprising (see C2).
* They remove duplicate KDD99 records, a known flaw of that dataset.
* They give the RF hyper-parameters in full and list the hardware and software (Tables 4–5).
* They acknowledge that KDD99 is outdated and that real-world scalability needs more work (Conclusion).
