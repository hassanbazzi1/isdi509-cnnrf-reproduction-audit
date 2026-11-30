"""Download the public datasets into data/raw/ (skips files that already exist).

    python download_data.py            # everything (~300 MB)
    python download_data.py --no-full  # skip the 230 MB full UNSW-NB15 release (only E2/E3c need it)
"""
import argparse
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent / "data" / "raw"
HF = "https://huggingface.co/datasets"
FILES = {
    "kdd99/kddcup.data.gz": "https://ndownloader.figshare.com/files/5976045",
    "kdd99_corrected/test-00000-of-00002.parquet": f"{HF}/akahana/kdd-cup-1999/resolve/main/data/test-00000-of-00002.parquet",
    "kdd99_corrected/test-00001-of-00002.parquet": f"{HF}/akahana/kdd-cup-1999/resolve/main/data/test-00001-of-00002.parquet",
    "unsw_nb15_partition/mireu_test.csv": f"{HF}/Mireu-Lab/UNSW-NB15/resolve/main/test.csv",
    "unsw_nb15_partition/mireu_train.csv": f"{HF}/Mireu-Lab/UNSW-NB15/resolve/main/train.csv",
    "unsw_nb15_full/NUSW-NB15_features.csv": f"{HF}/Mouwiya/UNSW-NB15/resolve/main/NUSW-NB15_features.csv",
}
FULL = {
    "unsw_nb15_full/train-00000-of-00002.parquet": f"{HF}/Mouwiya/UNSW-NB15/resolve/main/data/train-00000-of-00002.parquet",
    "unsw_nb15_full/train-00001-of-00002.parquet": f"{HF}/Mouwiya/UNSW-NB15/resolve/main/data/train-00001-of-00002.parquet",
}


def fetch(rel, url):
    dst = RAW / rel
    if dst.exists() and dst.stat().st_size > 0:
        print(f"ok    {rel}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    print(f"get   {rel}  <- {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r, open(dst.with_suffix(dst.suffix + ".part"), "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    dst.with_suffix(dst.suffix + ".part").rename(dst)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--no-full", action="store_true")
    a = p.parse_args()
    for rel, url in {**FILES, **({} if a.no_full else FULL)}.items():
        fetch(rel, url)
