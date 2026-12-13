"""Regenerate the web previews from verified FITS. Optional local curve cache."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from astropy.io import fits
from search import ROOT, rows


def load(r):
    if args.cache:
        with np.load(args.cache / (r["tic"] + ".npz")) as a:
            assert str(json.loads(str(a["row"]))["tic"]) == r["tic"]
            return a["x"], a["z"].astype(float)
    p = args.inputs / r["filename"]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
    d = fits.getdata(p)
    t, y = d["TIME"], d["PDCSAP_FLUX"].astype(float)
    good = (d["QUALITY"] == 0) & np.isfinite(t + y)
    t, y = t[good], y[good]
    j = np.floor((t - t[0]) * 144).astype(int)
    n = np.bincount(j)
    return [
        np.bincount(j, z)[n >= 3] / n[n >= 3] for z in (t, 100 * (y / np.median(y) - 1))
    ]


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--inputs", type=Path, default=ROOT / "work/fits")
parser.add_argument("--cache", type=Path)
args = parser.parse_args()
dest = ROOT / "docs/curves"
dest.mkdir(exist_ok=True, parents=True)
batch = {}
for i, r in enumerate(rows("surveys/TESS/manifest.csv")):
    x, y = load(r)
    assert min(x) >= 1325 and max(x) < 1354
    key = r["tic"]
    j = np.floor((x - 1325) * 6).astype(int)
    low, high = np.full(174, np.inf), np.full(174, -np.inf)
    np.minimum.at(low, j, y)
    np.maximum.at(high, j, y)
    batch[key] = [
        [round(a, 4), round(b, 4)] if np.isfinite(a) else None
        for a, b in zip(low, high)
    ]
    if key == "219338901":
        (dest.parent / "signal.json").write_text(
            json.dumps(np.c_[x, y].round(5).tolist(), separators=(",", ":"))
        )
    if len(batch) == 50 or i == 1999:
        (dest / f"{i // 50}.json").write_text(
            json.dumps(batch, separators=(",", ":"), allow_nan=False)
        )
        batch = {}
