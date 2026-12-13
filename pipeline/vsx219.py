"""Build a review packet for TIC 219338901. Never contacts VSX."""

import argparse
import csv
import hashlib
import json
import urllib.request
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy import units as u
from astropy.coordinates import SkyCoord, get_body_barycentric
from astropy.io import fits
from astropy.time import Time
from astropy.utils import iers

iers.conf.auto_download = False
root = Path(__file__).resolve().parents[1]
out = root / "objects/TIC-219338901/vsx"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--inputs", type=Path, default=root / "work/fits")
parser.add_argument("--download", action="store_true")
args = parser.parse_args()


def rows(f):
    with f.open() as z:
        return list(csv.DictReader(z))


def save(name, data):
    with (out / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=data[0], lineterminator="\n")
        w.writeheader()
        w.writerows(data)


target = "6489290727754963072"
field = rows(out / "field.csv")
a = next(r for r in field if r["source_id"] == target)


def coord(r):
    return SkyCoord(float(r["ra"]), float(r["dec"]), unit="deg")


c = coord(a)
j2000 = SkyCoord(
    c.ra,
    c.dec,
    pm_ra_cosdec=float(a["pmra"]) * u.mas / u.yr,
    pm_dec=float(a["pmdec"]) * u.mas / u.yr,
    distance=324.7 * u.pc,
    radial_velocity=0 * u.km / u.s,
    obstime=Time("J2017.5"),
).apply_space_motion(new_obstime=Time("J2000"))
print(j2000.to_string("hmsdms", precision=3), j2000.ra.deg, j2000.dec.deg)
# Fit BJD TDB times, then remove Sun's barycentric projection and express in UTC.
r = rows(out.parent / "timing.csv")
n, s, t, err = np.array(
    [[float(z[k]) for k in ["cycle", "secondary", "time", "sigma_min"]] for z in r]
).T
x = np.column_stack([np.ones(len(t)), n, s]) / err[:, None]
epoch, p, delay = np.linalg.lstsq(x, t / err, rcond=None)[0]
sig = np.sqrt(np.diag(np.linalg.inv(x.T @ x))) / 1440
bjd = Time(2457000.0, epoch, format="jd", scale="tdb")
sun = get_body_barycentric("sun", bjd).dot(c.cartesian).to_value(u.au) / 173.144632674
hjd = bjd.utc.jd - sun
print(epoch, p, delay / p, sig, hjd)
g, bp, rp = 16.072700, 17.055515, 15.090256
color = bp - rp
v = g - np.polynomial.polynomial.polyval(color, [-0.02704, 0.01424, -0.2156, 0.01426])
print("V", v)
files = [
    next(r for r in rows(root / "surveys/TESS/manifest.csv") if r["tic"] == "219338901")
] + json.loads((out / "tars.json").read_text())[1:]
times = []
sectors = []
flux = []
for f in files:
    name = f["url"].split("/")[-1]
    path = args.inputs / name
    if not path.exists() and args.download:
        path.parent.mkdir(exist_ok=True, parents=True)
        with urllib.request.urlopen(f["url"], timeout=90) as response:
            raw = response.read()
        if hashlib.sha256(raw).hexdigest() != f["sha256"]:
            raise ValueError(name)
        path.write_bytes(raw)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == f["sha256"]
    d = fits.getdata(path)
    sec = 1 if "filename" in f else int(name.split("_s")[1][:4])
    y = d["PDCSAP_FLUX" if sec == 1 else "FLUX"].astype(float)
    t = d["TIME"]
    good = np.isfinite(t + y) & (y > 0)
    if sec == 1:
        good &= d["QUALITY"] == 0
    t, y = t[good], y[good]
    ph = ((t - epoch) / p + 0.25) % 1 - 0.25
    ref = (np.abs(ph - np.round(ph)) > 0.012) & (abs(ph - delay / p) > 0.012)
    times.extend(t)
    flux.extend(y / np.median(y[ref]))
    sectors.extend([sec] * len(t))
t, y, sec = map(np.array, [times, flux, sectors])
assert sorted(set(sec)) == [1, 28, 68, 95, 96]
phase = ((t - epoch) / p + 0.25) % 1 - 0.25


def dm(x):
    return -2.5 * np.log10(x)


def depth(mask, center, width):
    h = ((phase - center + 0.5) % 1 - 0.5) * p * 24
    inside = mask & (abs(h) < width)
    side = mask & (abs(h) > 2.15) & (abs(h) < 5)
    return dm(np.median(y[inside]) / np.median(y[side]))


data = []
for k in sorted(set(sec)):
    sel = sec == k
    data.append(
        dict(
            sector=k,
            points=int(sel.sum()),
            primary_mag=depth(sel, 0, 0.5),
            secondary_mag=depth(sel, delay / p, 0.5),
            narrow_mag=depth(sel, 0, 0.25),
            wide_mag=depth(sel, 0, 0.75),
        )
    )
save("amplitude.csv", data)
print(data)
for key in list(data[0])[2:]:
    print(key, np.median([d[key] for d in data]))
blue = "#123650"
red = "#ad4228"
green = "#066f70"
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": blue,
        "text.color": blue,
        "axes.titleweight": "bold",
    }
)
fig = plt.figure(figsize=(10, 6.4), layout="constrained")
gs = fig.add_gridspec(2, 2, height_ratios=[1.4, 1])
bins = []
for ax, label, center in [
    (fig.add_subplot(gs[0, :]), "Full cycle", None),
    (fig.add_subplot(gs[1, 0]), "Primary minimum", 0),
    (fig.add_subplot(gs[1, 1]), "Secondary minimum", delay / p),
]:
    full = center is None
    xx = phase if full else (phase - center) * 24 * p
    edges = np.linspace(-0.25, 0.75, 501) if full else np.linspace(-3, 3, 49)
    pts = []
    for l, r in zip(edges[:-1], edges[1:]):
        ok = (xx >= l) & (xx < r)
        if ok.sum() < 4:
            continue
        val = dm(y[ok])
        med = np.median(val)
        scatter = 1.4826 * np.median(abs(val - med))
        pts.append([(l + r) / 2, med, 1.253 * scatter / np.sqrt(len(val))])
        bins.append(
            dict(
                panel=label,
                center=pts[-1][0],
                n=len(val),
                median_mag=med,
                mad_mag=scatter,
            )
        )
    u0, z, se = np.array(pts).T
    color = blue if full else red if center == 0 else green
    if full:
        ax.scatter(
            np.r_[u0, u0[u0 < 0.25] + 1], np.r_[z, z[u0 < 0.25]], s=9, color=color
        )
        for h in [0, delay / p, 1]:
            ax.axvline(h, ls=":", color=green if h == delay / p else red, zorder=0)
        ax.set(xlim=(-0.25, 1.25), xlabel="Orbital phase", ylim=(0.175, -0.04))
        ax.set_title(
            f"TIC 219338901    |    TESS S1, 28, 68, 95, 96\nP = {p:.7f} d    •    Min I = HJD {hjd:.4f}",
            fontsize=12,
        )
    else:
        ax.errorbar(u0, z, yerr=se, fmt=".", color=color, ecolor="#93adb8", capsize=2)
        ax.set(xlim=(-3, 3), xlabel="Hours from predicted center")
        ax.invert_yaxis()
        ax.set_title(f"{label}    •    phase {center:.4f}", fontsize=11)
    ax.set_ylabel("Relative TESS mag")
    ax.grid(axis="y", alpha=0.23)
fig.savefig(out / "phase.png", dpi=165)
save("phase_bins.csv", bins)
fig, ax = plt.subplots(figsize=(7.2, 7.4), layout="constrained")
neighbors = []
for r in field:
    q = coord(r)
    dx, dy = c.spherical_offsets_to(q)
    x, y = -dx.arcsec, dy.arcsec
    mag = float(r["phot_g_mean_mag"] or 22)
    ax.scatter(x, y, s=max(7, 190 * 10 ** (-0.23 * (mag - 15))), color=blue)
    if r != a:
        neighbors.append(
            dict(source_id=r["source_id"], arcsec=c.separation(q).arcsec, G=mag)
        )
neighbors.sort(key=lambda r: r["arcsec"])
save("neighbors.csv", neighbors)
print(neighbors[:3])
for i, r in enumerate(neighbors[:3], 1):
    q = coord(next(f for f in field if f["source_id"] == r["source_id"]))
    dx, dy = c.spherical_offsets_to(q)
    ax.annotate(
        str(i),
        (-dx.arcsec, dy.arcsec),
        xytext=(5, 5),
        textcoords="offset points",
        color=green,
        weight="bold",
    )
ax.plot([0, 0, np.nan, 4, 12], [4, 12, np.nan, 0, 0], color=red, lw=2)
ax.text(3, 9, "TIC 219338901", color=red, weight="bold")
ax.plot([41, 71], [-65, -65], color=blue, lw=2)
ax.text(56, -62, "30″", ha="center")
ax.set(
    aspect="equal",
    xlim=(-75, 75),
    ylim=(-75, 75),
    xlabel="East  ←     offset (arcsec)     →  West",
    ylabel="South  ←     offset (arcsec)     →  North",
)
ax.set_title(
    "2MASS J23385108−5910454   •   TIC 219338901\nGaia DR4   /   epoch 2017.5   /   2.5′ × 2.5′",
    pad=12,
)
fig.savefig(out / "finder.png", dpi=160)
