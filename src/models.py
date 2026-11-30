"""Neural feature reducers (three readings of the paper), the RF, and the simple baselines."""
from __future__ import annotations

import copy
import time

import numpy as np
try:                                   # torch is only needed for the neural reducers
    import torch
    from torch import nn
except ImportError:                    # pragma: no cover - lets baseline-only runs work without torch
    torch = None

    class _NN:                         # minimal stand-in so the class definitions below still parse
        Module = object
    nn = _NN()
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier

from . import config as C

DEVICE = (torch.device("cuda" if torch.cuda.is_available() else "cpu")) if torch else None
if DEVICE is not None and DEVICE.type == "cpu":
    import os
    torch.set_num_threads(int(os.environ.get("TORCH_THREADS", "8")))


_no_grad = torch.no_grad if torch is not None else (lambda: (lambda f: f))


def set_seed(seed: int) -> None:
    np.random.seed(seed)
    if torch is None:
        return
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True


# ----------------------------------------------------------------------------------------------
# Reading A (main): 1-D CNN whose penultimate dense layer (k units) is the reduced feature set.
# The paper names a CNN (Fig. 3) but gives no layer sizes; the architecture below is our choice.
# ----------------------------------------------------------------------------------------------
class CNNReducer(nn.Module):
    def __init__(self, d_in: int, k: int, n_classes: int):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv1d(1, 8, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool1d(4),
            nn.Conv1d(8, 16, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool1d(4),
        )
        flat = 16 * ((d_in // 4) // 4)
        self.dense = nn.Sequential(
            nn.Flatten(), nn.Linear(flat, 64), nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(64, k), nn.Tanh(),            # <- the k "reduced features"
        )
        self.head = nn.Linear(k, n_classes)

    def embed(self, x):
        return self.dense(self.conv(x.unsqueeze(1)))

    def forward(self, x):
        return self.head(self.embed(x))


# ----------------------------------------------------------------------------------------------
# Reading C (literal equations 1-8 / Table 4): one hidden layer of 13 sigmoid neurons.
# The 13 hidden activations are the reduced features.
# ----------------------------------------------------------------------------------------------
class MLPReducer(nn.Module):
    def __init__(self, d_in: int, k: int, n_classes: int):
        super().__init__()
        self.hidden = nn.Sequential(nn.Linear(d_in, k), nn.Sigmoid())
        self.head = nn.Linear(k, n_classes)

    def embed(self, x):
        return self.hidden(x)

    def forward(self, x):
        return self.head(self.embed(x))


def train_reducer(kind: str, Xtr, ytr, Xva, yva, k: int, n_classes: int, seed: int,
                  batch: int = C.CNN_BATCH, max_epochs: int = C.CNN_MAX_EPOCHS,
                  patience: int = C.CNN_PATIENCE, log=print):
    """Adam(1e-3), batch 128, <= 100 epochs, early stopping on validation loss [paper Table 5]."""
    set_seed(seed)
    d = Xtr.shape[1]
    model = (CNNReducer if kind == "cnn" else MLPReducer)(d, k, n_classes).to(DEVICE)
    opt = torch.optim.Adam(model.parameters(), lr=C.CNN_LR)
    lossf = nn.CrossEntropyLoss()
    Xt = torch.as_tensor(Xtr, device=DEVICE)
    yt = torch.as_tensor(ytr, dtype=torch.long, device=DEVICE)
    Xv = torch.as_tensor(Xva, device=DEVICE)
    yv = torch.as_tensor(yva, dtype=torch.long, device=DEVICE)
    gen = torch.Generator(device=DEVICE).manual_seed(seed)
    best, best_state, bad, epochs = np.inf, None, 0, 0
    t0 = time.perf_counter()
    for ep in range(max_epochs):
        model.train()
        perm = torch.randperm(len(Xt), device=DEVICE, generator=gen)
        for i in range(0, len(Xt), batch):
            b = perm[i:i + batch]
            opt.zero_grad(set_to_none=True)
            loss = lossf(model(Xt[b]), yt[b])
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            vl = sum(lossf(model(Xv[i:i + 65536]), yv[i:i + 65536]).item() * len(yv[i:i + 65536])
                     for i in range(0, len(Xv), 65536)) / len(Xv)
        epochs = ep + 1
        if epochs % 10 == 0:
            log(f"      epoch {epochs}: val loss {vl:.5f} ({time.perf_counter() - t0:.0f}s)")
        if vl < best - 1e-6:
            best, best_state, bad = vl, copy.deepcopy(model.state_dict()), 0
        else:
            bad += 1
        if bad >= patience:
            break
    model.load_state_dict(best_state)
    model.eval()
    log(f"    {kind} reducer: {epochs} epochs, best val loss {best:.5f}, "
        f"{time.perf_counter() - t0:.1f}s on {DEVICE}")
    return model, dict(epochs=epochs, best_val_loss=best, train_time=time.perf_counter() - t0)


@_no_grad()
def embed(model, X, bs: int = 65536) -> np.ndarray:
    out = []
    for i in range(0, len(X), bs):
        out.append(model.embed(torch.as_tensor(X[i:i + bs], device=DEVICE)).cpu().numpy())
    return np.vstack(out)


@_no_grad()
def predict_proba_nn(model, X, bs: int = 65536) -> np.ndarray:
    out = []
    for i in range(0, len(X), bs):
        out.append(torch.softmax(model(torch.as_tensor(X[i:i + bs], device=DEVICE)), 1).cpu().numpy())
    return np.vstack(out)


def saliency_ranking(model, X, y, groups: list[str], n: int = 20000, seed: int = 0) -> list[str]:
    """Reading B: rank ORIGINAL features by mean |gradient x input| of the loss (one-hot columns summed)."""
    rng = np.random.default_rng(seed)
    rows = rng.choice(len(X), size=min(n, len(X)), replace=False)
    x = torch.as_tensor(X[rows], device=DEVICE).requires_grad_(True)
    t = torch.as_tensor(y[rows], dtype=torch.long, device=DEVICE)
    loss = nn.CrossEntropyLoss(reduction="sum")(model(x), t)
    loss.backward()
    sal = (x.grad * x).detach().abs().mean(0).cpu().numpy()
    score: dict[str, float] = {}
    for g, s in zip(groups, sal):
        score[g] = score.get(g, 0.0) + float(s)
    return sorted(score, key=score.get, reverse=True)


# ----------------------------------------------------------------------------------------------
# Classifiers
# ----------------------------------------------------------------------------------------------
def make_rf(seed: int) -> RandomForestClassifier:
    return RandomForestClassifier(**C.RF_PARAMS, n_jobs=-1, random_state=seed)


def make_baseline(name: str, seed: int):
    if name == "RF-paper-all":
        return make_rf(seed)
    if name == "RF-default-all":
        return RandomForestClassifier(n_estimators=100, n_jobs=-1, random_state=seed)
    if name == "DecisionTree":
        return DecisionTreeClassifier(random_state=seed)
    if name == "LogReg":
        return LogisticRegression(max_iter=300, random_state=seed)
    if name == "GaussianNB":
        return GaussianNB()
    if name == "HistGB":
        return HistGradientBoostingClassifier(random_state=seed)
    if name == "Stump":
        return DecisionTreeClassifier(max_depth=1, random_state=seed)
    raise KeyError(name)


class BoxplotRule:
    """Non-learning baseline in the spirit of Arp et al. Sec. 4.4.

    Tukey fences [Q1 - 1.5 IQR, Q3 + 1.5 IQR] are computed on BENIGN training traffic for every numeric
    feature; a flow is flagged as an attack if the chosen feature lies outside its fences. The single
    feature is chosen on the validation set (never on the test set).
    """

    def fit(self, Xtr, ytr, Xva, yva, names):
        ben = Xtr[ytr == 0]
        q1, q3 = np.percentile(ben, 25, axis=0), np.percentile(ben, 75, axis=0)
        iqr = q3 - q1
        self.lo, self.hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        out = (Xva < self.lo) | (Xva > self.hi)
        tp = (out & (yva[:, None] == 1)).sum(0)
        fp = (out & (yva[:, None] == 0)).sum(0)
        fn = ((~out) & (yva[:, None] == 1)).sum(0)
        f1 = 2 * tp / np.maximum(2 * tp + fp + fn, 1)
        self.j = int(np.argmax(f1))
        self.feature = names[self.j]
        return self

    def predict(self, X):
        x = X[:, self.j]
        return ((x < self.lo[self.j]) | (x > self.hi[self.j])).astype(int)

    def score(self, X):
        """Distance outside the fences (0 inside), used as a ranking score."""
        x = X[:, self.j]
        return np.maximum(self.lo[self.j] - x, 0) + np.maximum(x - self.hi[self.j], 0)
