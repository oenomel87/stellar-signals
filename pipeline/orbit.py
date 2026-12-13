"""Fit TESS timings and use those predictions to measure Gaia eclipse depth."""

import numpy as np
from search import rows

base = "objects/TIC-219338901/"
r = rows(base + "timing.csv")
assert len(r) == 34
n, k, t, s = np.array(
    [[float(z[c]) for c in ("cycle", "secondary", "time", "sigma_min")] for z in r]
).T
X = np.column_stack([np.ones(len(n)), n, k])
epoch, period, delay = np.linalg.lstsq(X / s[:, None], t / s, rcond=None)[0]
print("BTJD, period (d), secondary phase", epoch, period, delay / period)
assert abs(period - 11.775296574) < 1e-7
gaia = rows(base + "gaia_phases.csv")
for b in ("g", "bp", "rp"):
    t, y, w, h = np.array(
        [
            [float(z[c]) for c in ("btjd", "light_loss_pct", "template", "secondary_h")]
            for z in gaia
            if z["band"] == b
        ]
    ).T
    phase = (t - epoch - delay) / period
    assert np.allclose(h, (phase - np.rint(phase)) * period * 24, atol=1e-4)
    d = y @ w / (w @ w)
    ref = next(z for z in rows(base + "gaia_depth.csv") if z["band"] == b)
    assert abs(d - float(ref["d"])) < 1e-5
    print(b, len(t), round(d, 3), "%")
