"""Metrics. Binary metrics treat 'attack' (label 1) as the positive class."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix, f1_score,
                             matthews_corrcoef, precision_score, recall_score, roc_auc_score,
                             roc_curve)

from . import config as C


def precision_at_base_rate(tpr: float, fpr: float, prevalence: float) -> float:
    """Expected precision when attacks make up `prevalence` of traffic (Arp et al. P8)."""
    num = tpr * prevalence
    den = num + fpr * (1 - prevalence)
    return float(num / den) if den > 0 else float("nan")


def tpr_at_fpr(y, score, target: float) -> float:
    fpr, tpr, _ = roc_curve(y, score)
    ok = fpr <= target
    return float(tpr[ok].max()) if ok.any() else 0.0


def binary_metrics(y, pred, score=None) -> dict:
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    tpr = tp / max(tp + fn, 1)
    fpr = fp / max(fp + tn, 1)
    m = dict(
        accuracy=accuracy_score(y, pred),
        precision=precision_score(y, pred, zero_division=0),
        recall=recall_score(y, pred, zero_division=0),
        f1=f1_score(y, pred, zero_division=0),
        mcc=matthews_corrcoef(y, pred),
        fpr=fpr, tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp),
        n_test=int(len(y)), attack_share=float(np.mean(y)),
    )
    for pi in C.BASE_RATES:
        m[f"precision_at_pi_{pi:g}"] = precision_at_base_rate(tpr, fpr, pi)
    if score is not None and len(np.unique(y)) == 2:
        m["roc_auc"] = roc_auc_score(y, score)
        m["pr_auc"] = average_precision_score(y, score)
        for f in C.LOW_FPRS:
            m[f"tpr_at_fpr_{f:g}"] = tpr_at_fpr(y, score, f)
    return {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in m.items()}


def multiclass_metrics(y, pred, class_names: list[str], normal_index: int) -> dict:
    labels = list(range(len(class_names)))
    rec = recall_score(y, pred, labels=labels, average=None, zero_division=0)
    prec = precision_score(y, pred, labels=labels, average=None, zero_division=0)
    m = dict(
        accuracy=accuracy_score(y, pred),
        macro_precision=precision_score(y, pred, labels=labels, average="macro", zero_division=0),
        macro_recall=recall_score(y, pred, labels=labels, average="macro", zero_division=0),
        macro_f1=f1_score(y, pred, labels=labels, average="macro", zero_division=0),
        weighted_f1=f1_score(y, pred, labels=labels, average="weighted", zero_division=0),
        mcc=matthews_corrcoef(y, pred),
        n_test=int(len(y)),
        confusion=confusion_matrix(y, pred, labels=labels).tolist(),
        support={c: int((y == i).sum()) for i, c in enumerate(class_names)},
    )
    for i, c in enumerate(class_names):
        m[f"recall_{c}"] = float(rec[i])
        m[f"precision_{c}"] = float(prec[i])
    # binary view: anything that is not 'normal' counts as an attack
    yb, pb = (y != normal_index).astype(int), (pred != normal_index).astype(int)
    bm = binary_metrics(yb, pb)
    for k in ["accuracy", "precision", "recall", "f1", "mcc", "fpr"]:
        m[f"bin_{k}"] = bm[k]
    return {k: (float(v) if isinstance(v, (np.floating,)) else v) for k, v in m.items()}
