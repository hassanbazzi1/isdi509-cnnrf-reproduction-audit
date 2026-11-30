"""Paths and constants shared by the whole pipeline.

Every value that the paper fixes is marked [paper]. Every value the paper leaves open is marked [open]
and documented in docs/open_choices.md.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROC = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
RAW_RESULTS = RESULTS / "raw"
TABLES = RESULTS / "tables"
FIGURES = ROOT / "figures"

SEEDS = [0, 1, 2, 3, 4]                       # [open] the paper gives no seeds

# --- Random Forest [paper: Random forest section and Table 4] ---
RF_PARAMS = dict(n_estimators=50, max_depth=20, max_leaf_nodes=1500,
                 min_samples_split=2, min_samples_leaf=1, criterion="gini")

# --- Neural feature reducer [paper: Table 5, unless marked open] ---
CNN_BATCH = 128            # [paper]
CNN_BATCH_RUN = 1024       # [open, compute] batch actually used on our CPU; E0 checks 128 vs 1024
CNN_LR = 1e-3              # [paper] Adam
CNN_MAX_EPOCHS = 100       # [paper]
CNN_MAX_EPOCHS_RUN = 30    # [open, compute] epoch cap actually used on our CPU; E0 runs the paper's 100 at batch 128
CNN_PATIENCE = 10          # [paper] early stopping on validation loss
N_REDUCED = {"kdd": 18, "unsw": 22}   # [paper] 41 -> 18 and 49 -> 22 features
MLP_HIDDEN = 13            # [paper] Table 4, one hidden layer with 13 neurons (reading C)
REDUCER_MAX_TRAIN = 200_000  # [open, compute] reducer trained on <= this many rows (0 = all rows)

# --- Split [paper: Table 5] ---
TRAIN_FRAC, VAL_FRAC, TEST_FRAC = 0.8, 0.1, 0.1

# --- Re-sampling used in E1 [open] ---
RESAMPLE_CAP = 100_000     # classes above this are under-sampled to it
RESAMPLE_FLOOR = 10_000    # classes below this are over-sampled to it

# --- Base rates used for the P8 analysis ---
BASE_RATES = [0.10, 0.01, 0.001]
LOW_FPRS = [0.01, 0.001]
