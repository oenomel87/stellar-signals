"""Recompute a Sector 1 summary and A/B/C diagnostics from one MAST light curve."""

import csv
import hashlib
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares, LombScargle
from scipy.ndimage import median_filter

ROOT = Path(__file__).resolve().parents[1]


def smoothed(y, n):
    return np.median(
        np.lib.stride_tricks.sliding_window_view(
            np.pad(y, n, mode="reflect"), 2 * n + 1
        ),
        axis=1,
    )


def analyze(job):
    index, tic, path = job
    with fits.open(path) as h:
        head = h[0].header
        assert tic == int(head["TICID"]) and head["SECTOR"] == 1
        a = h[1].data
        t, y = a["TIME"], a["PDCSAP_FLUX"].astype(float)
        good = (a["QUALITY"] == 0) & np.isfinite(t + y)
        t, y = t[good], y[good]
        if len(t) < 3000 or np.median(y) <= 0:
            print("insufficient", tic, len(t), flush=True)
            return
        y = (y / np.median(y) - 1) * 100
        k = np.floor((t - t[0]) * 144).astype(int)
        n = np.bincount(k)
        x, z = [np.bincount(k, v)[n >= 3] / n[n >= 3] for v in (t, y)]
        f = np.arange(1 / 12, 50, 0.002)
        m = abs(z - np.median(z)) < 8 * mad(z)

        def peak(mask):
            if mask.sum() < 200:
                return 0.0, 0.0
            power = LombScargle(x[mask], z[mask]).power(f, method="fast")
            i = np.argmax(power)
            return float(f[i]), float(power[i])

        nu, power = peak(m)
        first, _ = peak(m & (x < 1339.5))
        last, _ = peak(m & (x >= 1339.5))
        p5, p95 = np.percentile(z, [5, 95])
        row = dict(
            index=index,
            tic=tic,
            camera=head["CAMERA"],
            ccd=head["CCD"],
            valid=len(t),
            bins=len(z),
            spread_pct=round(p95 - p5, 6),
            peak_days=round(1 / nu, 7),
            ls_power=round(power, 6),
            first_freq=round(first, 6),
            last_freq=round(last, 6),
            stable=int(
                first > 0 and last > 0 and abs(first - last) < 0.08 and power > 0.1
            ),
            min_pct=round(z.min(), 6),
            max_pct=round(z.max(), 6),
            faint_btjd=round(x[z.argmin()], 5),
            bright_btjd=round(x[z.argmax()], 5),
        )
        for key in ("TESSMAG", "RADIUS", "TEFF"):
            v = head.get(key)
            row[key.lower()] = (
                float(v) if isinstance(v, (int, float)) and np.isfinite(v) else None
            )
    # Preserve negative dips. Reject extreme positive spikes in the box search only.
    seg = []
    for idx in np.split(np.arange(len(x)), np.where(np.diff(x) > 0.1)[0] + 1):
        if len(idx) < 60:
            continue
        seg.append([x[idx], z[idx] - smoothed(z[idx], 72)])
    u, v = np.hstack(seg)
    scale = mad(v)
    ok = v < 6 * scale
    u, v = u[ok], v[ok]
    periods = np.exp(np.arange(np.log(0.7), np.log(8), 0.00045))
    res = BoxLeastSquares(u, v).power(
        periods, np.array([1.0, 2.0, 3.0, 4.0]) / 24, oversample=6
    )
    i = np.argmax(res.power)
    p, d, t0 = [float(q[i]) for q in (res.period, res.duration, res.transit_time)]
    cycle = np.rint((u - t0) / p).astype(int)
    phase = (u - t0 - cycle * p) / d
    events = []
    for j in np.unique(cycle[abs(phase) < 0.5]):
        mask = cycle == j
        xx, vv = phase[mask], v[mask]
        cells = [
            vv[(xx > l) & (xx < r)] for l, r in [(-1.5, -0.6), (-0.5, 0.5), (0.6, 1.5)]
        ]
        if min(map(len, cells)) < 0.45 * d * 144:
            continue
        l, c, r = cells
        events.append((j, t0 + j * p, (np.mean(l) + np.mean(r)) / 2 - np.mean(c)))
    depths = np.array([ev[2] for ev in events])
    dep = np.median(depths) if len(depths) else 0.0
    row.update(
        box_days=round(p, 7),
        duration_h=round(d * 24, 3),
        epoch=round(t0, 6),
        events=len(events),
        dips=int(sum(depths > 0)),
        depth_pct=round(dep, 6),
        scatter_pct=round(scale, 6),
        relative_depth=round(dep / scale, 3),
    )
    return row, x, z.astype("f4").astype(float)


def mad(y):
    return max(1e-9, 1.4826 * np.median(abs(y - np.median(y))))


def flat(x, z):
    v = z.copy()
    for j in np.split(np.arange(len(x)), np.where(np.diff(x) > 0.08)[0] + 1):
        v[j] -= median_filter(
            z[j], size=min(145, 2 * (len(j) // 2) + 1), mode="reflect"
        )
    return v


def depth(x, y, t, d):
    ix = np.searchsorted(
        x, np.asarray(t)[:, None] + d * np.array([-1.55, -0.6, -0.5, 0.5, 0.6, 1.55])
    )
    n = ix[:, 1::2] - ix[:, ::2]
    c = np.r_[0, y.cumsum()]
    a, b, h = ((c[ix[:, 1::2]] - c[ix[:, ::2]]) / np.maximum(1, n)).T
    return np.where(n.min(axis=1) >= 0.7 * d * 144, (a + h) * 0.5 - b, np.nan)


def events(x, y, p, d, t):
    tt = t + p * np.arange(np.ceil((x.min() - t) / p), 1 + np.floor((x.max() - t) / p))
    a = depth(x, y, tt, d)
    ok = np.isfinite(a)
    return tt[ok], a[ok]


def summarize(x, v, p, d, t):
    tt, a = events(x, v, p, d, t)
    noise = mad_finite(depth(x, v, x[::3], d))
    m = np.median(a) if len(a) else 0
    return [len(a), int(sum(a > 0)), m, m * np.sqrt(len(a)) / noise]


def mad_finite(y):
    return mad(y[np.isfinite(y)])


def box(x, v):
    b = BoxLeastSquares(x, v).power(
        np.exp(np.arange(np.log(0.5), np.log(10.001), 0.00042)),
        np.array([1, 2, 3, 4, 6]) / 24,
        oversample=6,
    )
    i = b.power.argmax()
    return b.period[i], b.duration[i], b.transit_time[i]


def scan(job):
    idx, tic, f = job
    r, x, z = analyze(job)
    h = fits.getheader(f)
    meta = dict(
        tic=tic,
        idx=idx,
        ra=h["RA_OBJ"],
        dec=h["DEC_OBJ"],
        ls=r["ls_power"],
        ls_days=r["peak_days"],
        spread=r["spread_pct"],
        radius=r["radius"],
    )
    split = x < 1341.5
    train, test = [(x[m], flat(x[m], z[m])) for m in (split, ~split)]
    v = flat(x, z)
    p, d, t = box(x, v)
    a = dict(**meta, p=p, h=d * 24, t=t)
    a.update(zip(["n", "pos", "depth", "score"], summarize(x, v, p, d, t)))
    for sign, key in [(1, "dip"), (-1, "rise")]:
        p, d, t = box(train[0], train[1] * sign)
        a.update({key + "_p": p, key + "_h": 24 * d, key + "_t": t})
        for k, (u, y) in zip(["train", "test"], [train, test]):
            a.update(
                zip(
                    [key + "_" + k + "_" + q for q in ["n", "pos", "depth", "score"]],
                    summarize(u, y * sign, p, d, t),
                )
            )
    windows = []
    for hours in [0.5, 1, 2, 4, 6, 8, 10, 12]:
        dep = depth(x, z, x, hours / 24)
        score = dep / mad_finite(dep)
        for sign in [1, -1]:
            y = np.nan_to_num(sign * score, nan=-1e10)
            for _ in range(3):
                j = y.argmax()
                if y[j] <= 0:
                    break
                windows.append((y[j], x[j], hours, dep[j], sign))
                y[abs(x - x[j]) < max(0.6, hours / 16)] = -1e10
    w = []
    for sign in [1, -1]:
        selected = []
        for q, u, h, b, s in sorted(windows, reverse=True):
            if s != sign or any(abs(u - k) < 0.65 for k in selected):
                continue
            selected.append(u)
            w.append(
                dict(
                    tic=tic,
                    kind="dip" if s == 1 else "rise",
                    rank=len(selected),
                    btjd=u,
                    h=h,
                    depth=b,
                    score=q,
                )
            )
            if len(selected) == 3:
                break
    c = dict(
        **meta,
        max_pct=z.max(),
        max_time=x[z.argmax()],
        min_pct=z.min(),
        min_time=x[z.argmin()],
        noise=mad(v),
        spike=max(v) / mad(v),
        trough=-min(v) / mad(v),
    )
    return r, a, w, c


def fits_rule(r, k):
    g = lambda s: float(r[k + "_" + s])
    return (
        g("train_n") >= 3
        and g("test_n") >= 2
        and min(g("train_score"), g("test_score")) >= 4
        and 0.4 < g("train_depth") / g("test_depth") < 2.5
        and g("h") / 24 < 0.10 * g("p")
        and float(r["ls"]) < 0.2
    )


def run(job):
    tic, path, sha = job
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Input fingerprint differs for TIC {tic[1]}")
    r, a, w, c = scan((*tic, path))
    u, v = [q for q in w if q["kind"] == "dip"][:2]
    gap = abs(u["btjd"] - v["btjd"])
    b = dict(
        tic=tic[1],
        a=int(fits_rule(a, "dip")),
        control=int(fits_rule(a, "rise")),
        **{k: a[k] for k in ("p", "score", "n", "depth", "ls", "ls_days")},
        time=u["btjd"],
        hours=u["h"],
        single=u["score"],
        second=v["score"],
        gap=gap,
        pair=int(gap >= 10 and v["score"] >= 6 and 0.33 < u["depth"] / v["depth"] < 3),
        spike=c["spike"],
        maxpct=c["max_pct"],
        maxbtjd=c["max_time"],
    )
    return r, b, w


def rows(file):
    with (ROOT / file).open() as f:
        return list(csv.DictReader(f))


def verify(result):
    stars, screen, windows = result
    for records, file in [
        (stars, "catalog/stars.csv"),
        (screen, "catalog/screening.csv"),
        (windows, "surveys/TESS/windows.csv"),
    ]:
        key = lambda r: (str(r["tic"]), r.get("kind"), str(r.get("rank")))
        ref = {key(r): r for r in rows(file)}
        for r in records:
            for k, v in r.items():
                want = ref[key(r)][k]
                if ("" if v is None else str(v)) == want:
                    continue
                if not np.isclose(float(want), float(v), rtol=1e-5, atol=1e-6):
                    raise ValueError((key(r), k, v, want))


if __name__ == "__main__":
    import argparse
    import urllib.request
    from concurrent.futures import ProcessPoolExecutor

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tic", nargs="*", type=int)
    p.add_argument("--all", action="store_true")
    p.add_argument("--download", action="store_true")
    p.add_argument("--inputs", type=Path, default=ROOT / "work/fits")
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args()
    manifest = rows("surveys/TESS/manifest.csv")
    selected = set(args.tic)
    if args.all == bool(selected) or selected - {int(r["tic"]) for r in manifest}:
        p.error("Specify catalog TIC numbers or --all.")
    jobs = []
    for r in manifest:
        t = int(r["tic"])
        if not args.all and t not in selected:
            continue
        path = args.inputs / r["filename"]
        if not path.exists() and args.download:
            path.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(r["url"], timeout=90) as f:
                data = f.read()
            if hashlib.sha256(data).hexdigest() != r["sha256"]:
                raise ValueError(t)
            path.write_bytes(data)
        jobs.append(((int(r["index"]), t), path, r["sha256"]))
    with ProcessPoolExecutor(args.workers) as pool:
        stars, screen, windows = zip(*pool.map(run, jobs))
    tables = stars, screen, sum(windows, [])
    for name, records in zip(["stars", "screening", "windows"], tables):
        (ROOT / "work").mkdir(exist_ok=True)
        with (ROOT / "work" / f"{name}.csv").open("w") as f:
            writer = csv.DictWriter(f, fieldnames=records[0])
            writer.writeheader()
            writer.writerows(records)
    verify(tables)
    print("Verified", len(stars), "targets against the published snapshot.")
