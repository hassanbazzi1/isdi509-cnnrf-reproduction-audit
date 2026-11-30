"""Loading, cleaning, splitting and pre-processing of KDD Cup 99 and UNSW-NB15.

Pre-processing follows the paper (Method section and Evaluation section):
  * categorical features -> one-hot encoding
  * numeric features -> Min-Max scaling to [0, 1]
  * KDD99 -> exact duplicate records removed
By default every fitted step (encoder, scaler, re-sampling) sees the TRAINING part only.
The `leak` switch of E1 deliberately breaks that rule.
"""
from __future__ import annotations

import gzip
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder

from . import config as C

# ----------------------------------------------------------------------------------------------
# KDD Cup 99
# ----------------------------------------------------------------------------------------------
KDD_COLS = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes", "land",
    "wrong_fragment", "urgent", "hot", "num_failed_logins", "logged_in", "num_compromised",
    "root_shell", "su_attempted", "num_root", "num_file_creations", "num_shells",
    "num_access_files", "num_outbound_cmds", "is_host_login", "is_guest_login", "count",
    "srv_count", "serror_rate", "srv_serror_rate", "rerror_rate", "srv_rerror_rate",
    "same_srv_rate", "diff_srv_rate", "srv_diff_host_rate", "dst_host_count",
    "dst_host_srv_count", "dst_host_same_srv_rate", "dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate", "dst_host_srv_diff_host_rate", "dst_host_serror_rate",
    "dst_host_srv_serror_rate", "dst_host_rerror_rate", "dst_host_srv_rerror_rate",
]
KDD_CAT = ["protocol_type", "service", "flag"]

# Attack type -> family (standard DARPA / KDD mapping). Types marked * occur only in `corrected`.
KDD_FAMILY = {
    "normal": "normal",
    # DoS
    "back": "dos", "land": "dos", "neptune": "dos", "pod": "dos", "smurf": "dos",
    "teardrop": "dos", "apache2": "dos", "mailbomb": "dos", "processtable": "dos",
    "udpstorm": "dos",
    # Probe
    "ipsweep": "probe", "nmap": "probe", "portsweep": "probe", "satan": "probe",
    "mscan": "probe", "saint": "probe",
    # R2L
    "ftp_write": "r2l", "guess_passwd": "r2l", "imap": "r2l", "multihop": "r2l", "phf": "r2l",
    "spy": "r2l", "warezclient": "r2l", "warezmaster": "r2l", "named": "r2l", "sendmail": "r2l",
    "snmpgetattack": "r2l", "snmpguess": "r2l", "worm": "r2l", "xlock": "r2l", "xsnoop": "r2l",
    "httptunnel": "r2l",
    # U2R
    "buffer_overflow": "u2r", "loadmodule": "u2r", "perl": "u2r", "rootkit": "u2r",
    "ps": "u2r", "sqlattack": "u2r", "xterm": "u2r",
}
KDD_NOVEL = {"apache2", "mailbomb", "processtable", "udpstorm", "mscan", "saint", "named",
             "sendmail", "snmpgetattack", "snmpguess", "worm", "xlock", "xsnoop", "httptunnel",
             "ps", "sqlattack", "xterm"}  # 17 types absent from the training data


def _kdd_finish(df: pd.DataFrame) -> pd.DataFrame:
    df["attack_type"] = df["attack_type"].astype(str).str.strip().str.rstrip(".")
    df["family"] = df["attack_type"].map(KDD_FAMILY)
    if df["family"].isna().any():
        unknown = sorted(df.loc[df["family"].isna(), "attack_type"].unique())
        raise ValueError(f"unmapped KDD attack types: {unknown}")
    df["binary"] = (df["attack_type"] != "normal").astype(np.int8)
    return df


def load_kdd_train(dedup: bool = True) -> pd.DataFrame:
    """Full KDD Cup 99 training data (4,898,431 records); exact duplicates removed if dedup."""
    cache = C.DATA_PROC / f"kdd_train{'_dedup' if dedup else ''}.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    with gzip.open(C.DATA_RAW / "kdd99" / "kddcup.data.gz", "rt") as fh:
        df = pd.read_csv(fh, header=None, names=KDD_COLS + ["attack_type"])
    df = _kdd_finish(df)
    if dedup:
        df = df.drop_duplicates(subset=KDD_COLS + ["attack_type"]).reset_index(drop=True)
    C.DATA_PROC.mkdir(parents=True, exist_ok=True)
    df.to_parquet(cache, index=False)
    return df


def load_kdd_corrected(dedup: bool = True) -> pd.DataFrame:
    """Official labelled KDD99 test set `corrected` (311,029 records, later capture, 17 new types)."""
    cache = C.DATA_PROC / f"kdd_corrected{'_dedup' if dedup else ''}.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    parts = sorted((C.DATA_RAW / "kdd99_corrected").glob("*.parquet"))
    df = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
    df = df.rename(columns={"result": "attack_type"})
    df = df[KDD_COLS + ["attack_type"]]
    df = _kdd_finish(df)
    if dedup:
        df = df.drop_duplicates(subset=KDD_COLS + ["attack_type"]).reset_index(drop=True)
    C.DATA_PROC.mkdir(parents=True, exist_ok=True)
    df.to_parquet(cache, index=False)
    return df


# ----------------------------------------------------------------------------------------------
# UNSW-NB15
# ----------------------------------------------------------------------------------------------
UNSW_CAT = ["proto", "service", "state"]
UNSW_DROP = ["id", "attack_cat", "label"]
UNSW_TTL = ["sttl", "dttl", "ct_state_ttl"]


def _unsw_clean_cat(s: pd.Series) -> pd.Series:
    s = s.fillna("Normal").astype(str).str.strip()
    s = s.replace({"": "Normal", "Backdoors": "Backdoor"})
    return s


def load_unsw_partition() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Official UNSW-NB15 partition: training set (175,341) and testing set (82,332).

    The Hugging Face mirror we use swapped the file names; files are therefore identified by size.
    """
    d = C.DATA_RAW / "unsw_nb15_partition"
    frames = [pd.read_csv(p, encoding="utf-8-sig") for p in sorted(d.glob("*.csv"))]
    frames.sort(key=len, reverse=True)
    train, test = frames
    assert len(train) == 175_341 and len(test) == 82_332, (len(train), len(test))
    for df in (train, test):
        df["attack_cat"] = _unsw_clean_cat(df["attack_cat"])
        df["family"] = df["attack_cat"]
        df["binary"] = df["label"].astype(np.int8)
    return train, test


def unsw_feature_cols(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c not in UNSW_DROP + ["family", "binary"]]


UNSW_FULL_ID_COLS = ["srcip", "sport", "dstip", "dsport", "stime", "ltime"]


def load_unsw_full() -> pd.DataFrame:
    """The 49-column UNSW-NB15 release (with IPs, ports, timestamps), from a public mirror."""
    cache = C.DATA_PROC / "unsw_full.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    parts = sorted((C.DATA_RAW / "unsw_nb15_full").glob("*.parquet"))
    df = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns={"ct_src_ ltm": "ct_src_ltm"})
    df["attack_cat"] = _unsw_clean_cat(df["attack_cat"])
    df["family"] = df["attack_cat"]
    df["binary"] = df["label"].astype(np.int8)
    for c in ["sport", "dsport"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(-1).astype(np.int64)
    for c in ["ct_flw_http_mthd", "is_ftp_login", "ct_ftp_cmd"]:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    C.DATA_PROC.mkdir(parents=True, exist_ok=True)
    df.to_parquet(cache, index=False)
    return df


# ----------------------------------------------------------------------------------------------
# Pre-processing
# ----------------------------------------------------------------------------------------------
@dataclass
class Preprocessor:
    """One-hot for categoricals + Min-Max for numerics, fitted on whatever frame `fit` receives."""
    cat_cols: list[str]
    num_cols: list[str]
    enc: OneHotEncoder | None = None
    scaler: MinMaxScaler | None = None
    out_groups: list[str] = field(default_factory=list)   # original feature of every output column

    def fit(self, df: pd.DataFrame) -> "Preprocessor":
        if self.cat_cols:
            self.enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False, dtype=np.float32)
            self.enc.fit(df[self.cat_cols].astype(str))
        self.scaler = MinMaxScaler()
        self.scaler.fit(df[self.num_cols].astype(np.float64))
        groups = []
        if self.cat_cols:
            for col, cats in zip(self.cat_cols, self.enc.categories_):
                groups += [col] * len(cats)
        groups += list(self.num_cols)
        self.out_groups = groups
        return self

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        parts = []
        if self.cat_cols:
            parts.append(self.enc.transform(df[self.cat_cols].astype(str)))
        num = self.scaler.transform(df[self.num_cols].astype(np.float64)).astype(np.float32)
        parts.append(num)
        return np.hstack(parts).astype(np.float32)


def split_random(n: int, y: np.ndarray, seed: int):
    """Stratified 80 / 10 / 10 split of row indices [paper Table 5]."""
    idx = np.arange(n)
    tr, rest = train_test_split(idx, test_size=C.VAL_FRAC + C.TEST_FRAC, stratify=y, random_state=seed)
    va, te = train_test_split(rest, test_size=C.TEST_FRAC / (C.VAL_FRAC + C.TEST_FRAC),
                              stratify=y[rest], random_state=seed)
    return tr, va, te


def split_train_val(n: int, y: np.ndarray, seed: int, val_frac: float = 0.1):
    idx = np.arange(n)
    tr, va = train_test_split(idx, test_size=val_frac, stratify=y, random_state=seed)
    return tr, va


def resample_indices(y: np.ndarray, seed: int, cap: int = C.RESAMPLE_CAP,
                     floor: int = C.RESAMPLE_FLOOR) -> np.ndarray:
    """Random under-sampling of classes > cap and random over-sampling of classes < floor.

    Returns row indices into the input (with repetitions for over-sampled classes).
    """
    rng = np.random.default_rng(seed)
    out = []
    for cls in np.unique(y):
        rows = np.flatnonzero(y == cls)
        if len(rows) > cap:
            rows = rng.choice(rows, size=cap, replace=False)
        elif len(rows) < floor:
            extra = rng.choice(rows, size=floor - len(rows), replace=True)
            rows = np.concatenate([rows, extra])
        out.append(rows)
    out = np.concatenate(out)
    rng.shuffle(out)
    return out
