"""Run one experiment configuration for a list of seeds and write one JSON file per seed.

Examples
--------
python -m src.run --tag repro --dataset kdd --task binary --split random
python -m src.run --tag p3_leak --dataset kdd --task multiclass --resample --leak
python -m src.run --tag p4_no_ttl --dataset unsw --drop sttl dttl ct_state_ttl
"""
from __future__ import annotations

import argparse
import copy
import json
import pickle
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import time
from pathlib import Path

import numpy as np
import pandas as pd
try:
    import torch
except ImportError:
    torch = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as C                      # noqa: E402
from src import data as D                        # noqa: E402
from src import metrics as M                     # noqa: E402
from src import models as MD                     # noqa: E402

ALL_MODELS = ["CNN-RF", "CNN-RF-select", "MLP13-RF", "CNN-softmax", "RF-paper-all",
              "RF-default-all", "DecisionTree", "LogReg", "GaussianNB", "HistGB", "Stump", "Boxplot"]


# ----------------------------------------------------------------------------------------------
def load_frames(a):
    """Return (frame_a, frame_b, cat_cols, num_cols). frame_b is the fixed test frame or None."""
    if a.dataset == "kdd":
        tr = D.load_kdd_train(dedup=not a.no_dedup)
        te = D.load_kdd_corrected(dedup=not a.no_dedup) if a.split == "official" else None
        cat, num = list(D.KDD_CAT), [c for c in D.KDD_COLS if c not in D.KDD_CAT]
    elif a.dataset == "unsw":
        p_tr, p_te = D.load_unsw_partition()
        if a.split == "official":
            tr, te = p_tr, p_te
        else:
            tr, te = pd.concat([p_tr, p_te], ignore_index=True), None
        feats = D.unsw_feature_cols(tr)
        cat, num = list(D.UNSW_CAT), [c for c in feats if c not in D.UNSW_CAT]
    elif a.dataset == "unsw_full":
        full = D.load_unsw_full()
        if a.split == "temporal":
            # capture session 1 (22-23 Jan 2015) -> train, session 2 (17-18 Feb 2015) -> test
            sess1 = (pd.to_datetime(full["stime"], unit="s").dt.month == 1).to_numpy()
            tr, te = full[sess1].reset_index(drop=True), full[~sess1].reset_index(drop=True)
        else:
            tr, te = full, None
        base = [c for c in full.columns if c not in D.UNSW_FULL_ID_COLS +
                ["attack_cat", "label", "family", "binary"]]
        cat = [c for c in ["proto", "service", "state"] if c in base]
        num = [c for c in base if c not in cat]
        if a.with_ids:
            cat += ["srcip", "dstip"]
            num += ["sport", "dsport", "stime", "ltime"]
    else:
        raise KeyError(a.dataset)
    if a.drop:
        cat = [c for c in cat if c not in a.drop]
        num = [c for c in num if c not in a.drop]
    if a.only:
        cat = [c for c in cat if c in a.only]
        num = [c for c in num if c in a.only]
    return tr, te, cat, num


def targets(df, a, classes):
    if a.task == "binary":
        return df["binary"].to_numpy().astype(np.int64)
    return df["family"].map({c: i for i, c in enumerate(classes)}).to_numpy().astype(np.int64)


def build(a, seed, log):
    tr_df, te_df, cat, num = load_frames(a)
    if a.task == "binary":
        classes = ["normal", "attack"]
    else:
        fam = pd.concat([tr_df["family"]] + ([te_df["family"]] if te_df is not None else []))
        classes = sorted(fam.unique(), key=lambda c: (c.lower() != "normal", c))
    info = dict(cat_cols=cat, num_cols=num, classes=classes)

    if a.dedup:
        n0 = len(tr_df)
        tr_df = tr_df.drop_duplicates(subset=cat + num + ["family"]).reset_index(drop=True)
        info["dedup_removed"] = n0 - len(tr_df)
    strat_tr = tr_df["family"].to_numpy()
    if a.leak:
        # E1: every fitted step sees the whole dataset BEFORE the split (deliberate snooping).
        pre = D.Preprocessor(cat, num).fit(tr_df)
        y_all = targets(tr_df, a, classes)
        res = D.resample_indices(y_all, seed) if a.resample else np.arange(len(tr_df))
        tr_i, va_i, te_i = D.split_random(len(res), strat_tr[res], seed)
        orig_tr, orig_te = set(res[tr_i].tolist()), res[te_i]
        info["test_rows_with_copy_in_train"] = float(np.mean([r in orig_tr for r in orig_te]))
        X_all = pre.transform(tr_df)
        sets = {k: (X_all[res[idx]], y_all[res[idx]], tr_df.iloc[res[idx]])
                for k, idx in [("tr", tr_i), ("va", va_i), ("te", te_i)]}
    else:
        if te_df is None:
            tr_i, va_i, te_i = D.split_random(len(tr_df), strat_tr, seed)
            parts = {"tr": tr_df.iloc[tr_i], "va": tr_df.iloc[va_i], "te": tr_df.iloc[te_i]}
        else:
            tr_i, va_i = D.split_train_val(len(tr_df), strat_tr, seed)
            parts = {"tr": tr_df.iloc[tr_i], "va": tr_df.iloc[va_i], "te": te_df}
        if a.resample:
            ytr0 = targets(parts["tr"], a, classes)
            parts["tr"] = parts["tr"].iloc[D.resample_indices(ytr0, seed)]
            info["test_rows_with_copy_in_train"] = 0.0
        pre = D.Preprocessor(cat, num).fit(parts["tr"])
        sets = {k: (pre.transform(f), targets(f, a, classes), f) for k, f in parts.items()}
        if not a.resample:
            # share of test rows whose feature vector also occurs in the training data
            h_tr = set(pd.util.hash_pandas_object(parts["tr"][cat + num], index=False).tolist())
            h_te = pd.util.hash_pandas_object(parts["te"][cat + num], index=False)
            info["test_rows_with_copy_in_train"] = float(h_te.isin(h_tr).mean())
    info.update(n_train=len(sets["tr"][1]), n_val=len(sets["va"][1]), n_test=len(sets["te"][1]),
                d_in=int(sets["tr"][0].shape[1]),
                train_class_counts=np.bincount(sets["tr"][1], minlength=len(classes)).tolist(),
                test_class_counts=np.bincount(sets["te"][1], minlength=len(classes)).tolist())
    log(f"  data: train {info['n_train']:,}  val {info['n_val']:,}  test {info['n_test']:,}  "
        f"d={info['d_in']}  classes={classes}")
    return sets, pre, info


# ----------------------------------------------------------------------------------------------
def evaluate(a, y, pred, proba, classes, te_frame=None):
    if a.task == "binary":
        m = M.binary_metrics(y, pred, proba)
        if a.dataset == "kdd" and te_frame is not None and a.split == "official":
            novel = te_frame["attack_type"].isin(D.KDD_NOVEL).to_numpy()
            known = (te_frame["attack_type"] != "normal").to_numpy() & ~novel
            m["recall_known_types"] = float(pred[known].mean()) if known.any() else None
            m["recall_novel_types"] = float(pred[novel].mean()) if novel.any() else None
            m["n_novel"], m["n_known"] = int(novel.sum()), int(known.sum())
        return m
    normal_index = [c.lower() for c in classes].index("normal")
    return M.multiclass_metrics(y, pred, classes, normal_index)


def attack_score(proba):
    return proba[:, 1] if proba is not None and proba.shape[1] == 2 else None


def run_seed(a, seed, log):
    sets, pre, info = build(a, seed, log)
    (Xtr, ytr, ftr), (Xva, yva, fva), (Xte, yte, fte) = sets["tr"], sets["va"], sets["te"]
    classes, k = info["classes"], C.N_REDUCED["kdd" if a.dataset == "kdd" else "unsw"]
    out = dict(config=vars(a), seed=seed, info=info, models={})
    models = a.models or ALL_MODELS
    if a.task != "binary":
        models = [m for m in models if m != "Boxplot"]
    cache = {}

    def record(name, pred, proba, fit_t, pred_t, extra=None):
        m = evaluate(a, yte, pred, attack_score(proba) if a.task == "binary" else None, classes, fte)
        m.update(fit_time_s=fit_t, predict_time_s=pred_t,
                 flows_per_s=len(yte) / pred_t if pred_t > 0 else None)
        if extra:
            m.update(extra)
        out["models"][name] = m
        key = "f1" if a.task == "binary" else "macro_f1"
        log(f"    {name:15s} acc={m['accuracy']:.4f} {key}={m[key]:.4f} "
            f"mcc={m['mcc']:.4f} fit={fit_t:.1f}s pred={pred_t:.2f}s")

    def reducer(kind):
        if kind not in cache:
            kk = C.MLP_HIDDEN if kind == "mlp" else k
            # Compute-driven deviation (no GPU available): the neural reducer is trained on a
            # stratified subsample of at most --reducer-max-train training rows. The RF is still
            # trained on the reduced features of the FULL training set. Use 0 to disable.
            sub = np.arange(len(ytr))
            if a.reducer_max_train and len(ytr) > a.reducer_max_train:
                from sklearn.model_selection import train_test_split
                sub, _ = train_test_split(sub, train_size=a.reducer_max_train, stratify=ytr,
                                          random_state=seed)
            net, tinfo = MD.train_reducer(kind, Xtr[sub], ytr[sub], Xva, yva, kk, len(classes), seed,
                                          batch=a.batch_size, max_epochs=a.max_epochs, log=log)
            tinfo["reducer_train_rows"] = int(len(sub))
            t0 = time.perf_counter(); Etr = MD.embed(net, Xtr); t_emb_tr = time.perf_counter() - t0
            t0 = time.perf_counter(); Ete = MD.embed(net, Xte); t_emb_te = time.perf_counter() - t0
            cache[kind] = (net, tinfo, Etr, Ete, t_emb_tr, t_emb_te)
        return cache[kind]

    for name in models:
        if name in ("CNN-RF", "MLP13-RF"):
            kind = "cnn" if name == "CNN-RF" else "mlp"
            net, tinfo, Etr, Ete, t_emb_tr, t_emb_te = reducer(kind)
            rf = MD.make_rf(seed)
            t0 = time.perf_counter(); rf.fit(Etr, ytr); t_rf = time.perf_counter() - t0
            t0 = time.perf_counter(); proba = rf.predict_proba(Ete); t_pr = time.perf_counter() - t0
            pred = rf.classes_[proba.argmax(1)]
            # CPU inference cost of the neural part (what an appliance without a GPU would pay)
            net_cpu = copy.deepcopy(net).to("cpu")
            t0 = time.perf_counter()
            with torch.no_grad():
                for i in range(0, len(Xte), 65536):
                    net_cpu.embed(torch.as_tensor(Xte[i:i + 65536]))
            t_cpu = time.perf_counter() - t0
            size = len(pickle.dumps(rf)) + sum(p.numel() * 4 for p in net.parameters())
            record(name, pred, proba, tinfo["train_time"] + t_emb_tr + t_rf, t_emb_te + t_pr,
                   dict(reducer_epochs=tinfo["epochs"], reducer_train_time_s=tinfo["train_time"],
                        reducer_batch=a.batch_size,
                        reducer_train_rows=tinfo["reducer_train_rows"],
                        rf_fit_time_s=t_rf, embed_test_time_s=t_emb_te, rf_predict_time_s=t_pr,
                        predict_time_cpu_s=t_cpu + t_pr, model_bytes=size,
                        n_reduced=int(Etr.shape[1])))
            if a.evasion and name == "CNN-RF":
                out["evasion"] = out.get("evasion", {})
                out["evasion"][name] = evasion(a, pre, ftr, fte, yte,
                                               lambda X: rf.predict(MD.embed(net, X)))
        elif name == "CNN-softmax":
            net, tinfo, *_ = reducer("cnn")
            t0 = time.perf_counter(); proba = MD.predict_proba_nn(net, Xte); t_pr = time.perf_counter() - t0
            record(name, proba.argmax(1), proba, tinfo["train_time"], t_pr)
        elif name == "CNN-RF-select":
            net, *_ = reducer("cnn")
            ranking = MD.saliency_ranking(net, Xva, yva, pre.out_groups, seed=seed)
            n_orig = len(info["cat_cols"]) + len(info["num_cols"])
            keep = ranking[:min(k, n_orig)]
            cols = [i for i, g in enumerate(pre.out_groups) if g in keep]
            rf = MD.make_rf(seed)
            t0 = time.perf_counter(); rf.fit(Xtr[:, cols], ytr); t_fit = time.perf_counter() - t0
            t0 = time.perf_counter(); proba = rf.predict_proba(Xte[:, cols]); t_pr = time.perf_counter() - t0
            record(name, rf.classes_[proba.argmax(1)], proba, t_fit, t_pr,
                   dict(selected_features=keep))
        elif name == "Boxplot":
            n_num = len(info["num_cols"])
            rule = MD.BoxplotRule().fit(Xtr[:, -n_num:], ytr, Xva[:, -n_num:], yva, info["num_cols"])
            t0 = time.perf_counter(); pred = rule.predict(Xte[:, -n_num:]); t_pr = time.perf_counter() - t0
            s = rule.score(Xte[:, -n_num:])
            record(name, pred, np.c_[-s, s], 0.0, t_pr, dict(rule_feature=rule.feature))
        else:
            clf = MD.make_baseline(name, seed)
            t0 = time.perf_counter(); clf.fit(Xtr, ytr); t_fit = time.perf_counter() - t0
            t0 = time.perf_counter(); proba = clf.predict_proba(Xte); t_pr = time.perf_counter() - t0
            extra = {}
            if name == "Stump":
                extra["stump_feature"] = pre.out_groups[int(clf.tree_.feature[0])]
            if name.startswith("RF"):
                extra["model_bytes"] = len(pickle.dumps(clf))
                imp = clf.feature_importances_
                agg = {}
                for g, v in zip(pre.out_groups, imp):
                    agg[g] = agg.get(g, 0.0) + float(v)
                extra["top_features"] = sorted(agg.items(), key=lambda t: -t[1])[:10]
            record(name, clf.classes_[proba.argmax(1)], proba, t_fit, t_pr, extra)
            if a.evasion and name == "RF-paper-all":
                out["evasion"] = out.get("evasion", {})
                out["evasion"][name] = evasion(a, pre, ftr, fte, yte, clf.predict)
    return out


def evasion(a, pre, ftr, fte, yte, predict):
    """E7: attacker sets the TTL of its own packets to the most common benign value."""
    benign = ftr[ftr["binary"] == 0]
    res = {}
    base = predict(pre.transform(fte))
    att = yte == 1
    res["recall_clean"] = float(base[att].mean())
    for variant, cols in [("sttl", ["sttl"]), ("sttl+ct_state_ttl", ["sttl", "ct_state_ttl"])]:
        mod = fte.copy()
        for c in cols:
            if c in mod.columns and c in pre.num_cols:
                mod.loc[mod["binary"] == 1, c] = benign[c].mode().iloc[0]
        p = predict(pre.transform(mod))
        res[f"recall_{variant}"] = float(p[att].mean())
        res[f"benign_value_{variant}"] = [float(benign[c].mode().iloc[0]) for c in cols if c in pre.num_cols]
    return res


# ----------------------------------------------------------------------------------------------
def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--tag", required=True)
    p.add_argument("--dataset", choices=["kdd", "unsw", "unsw_full"], required=True)
    p.add_argument("--task", choices=["binary", "multiclass"], default="binary")
    p.add_argument("--split", choices=["random", "official", "temporal"], default="random")
    p.add_argument("--seeds", type=int, nargs="+", default=C.SEEDS)
    p.add_argument("--models", nargs="+", default=None)
    p.add_argument("--drop", nargs="+", default=None)
    p.add_argument("--only", nargs="+", default=None)
    p.add_argument("--with-ids", action="store_true")
    p.add_argument("--resample", action="store_true")
    p.add_argument("--leak", action="store_true")
    p.add_argument("--no-dedup", action="store_true", help="KDD99: keep exact duplicate records")
    p.add_argument("--dedup", action="store_true", help="drop duplicate feature vectors before splitting")
    p.add_argument("--evasion", action="store_true")
    p.add_argument("--batch-size", type=int, default=C.CNN_BATCH_RUN)
    p.add_argument("--max-epochs", type=int, default=C.CNN_MAX_EPOCHS_RUN)
    p.add_argument("--reducer-max-train", type=int, default=C.REDUCER_MAX_TRAIN,
                   help="train the neural reducer on at most this many training rows (0 = all)")
    p.add_argument("--force", action="store_true", help="re-run seeds that already have a result")
    a = p.parse_args(argv)
    outdir = C.RAW_RESULTS / a.tag
    outdir.mkdir(parents=True, exist_ok=True)
    logf = open(outdir / "log.txt", "a", encoding="utf-8")

    def log(msg):
        print(msg, flush=True)
        logf.write(msg + "\n"); logf.flush()

    log(f"=== {a.tag}: {' '.join(sys.argv[1:] if argv is None else argv)}")
    requested = a.models or ALL_MODELS
    for s in a.seeds:
        f = outdir / f"seed{s}.json"
        old = json.loads(f.read_text()) if f.exists() and not a.force else None
        if old is not None:
            missing = [m for m in requested if m not in old["models"]
                       and not (m == "Boxplot" and a.task != "binary")]
            if a.evasion and "evasion" not in old and "CNN-RF" not in missing:
                missing = missing + ["CNN-RF"]
            if not missing:
                log(f"  seed {s}: complete, skipped"); continue
            log(f"  seed {s}: adding {missing}")
            a.models = missing
        else:
            log(f"  seed {s}")
            a.models = requested
        t0 = time.perf_counter()
        res = run_seed(a, s, log)
        res["wall_time_s"] = time.perf_counter() - t0
        if old is not None:                       # merge new models into the existing result
            old["models"].update(res["models"])
            if "evasion" in res:
                old.setdefault("evasion", {}).update(res["evasion"])
            old["wall_time_s"] = old.get("wall_time_s", 0) + res["wall_time_s"]
            old["config"].update({k: v for k, v in res["config"].items() if k != "models"})
            res = old
        res["config"]["models"] = list(res["models"].keys())
        f.write_text(json.dumps(res, indent=1, default=str))
    logf.close()


if __name__ == "__main__":
    main()
