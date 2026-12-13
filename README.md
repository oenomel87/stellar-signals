# Stellar Signals

[한국어](README.ko.md) · [Explore the catalog](https://oenomel87.github.io/stellar-signals/) · [Methods](methodology/README.md) · [Research log](publications/README.md)

Which dips repeat, which star produced them, and which disappear when we model the sky background? This citizen science archive follows those questions from the first TESS screening through independent checks.

**2,000 Sector 1 targets · 36,270,554 usable two-minute measurements · 10 detailed screening selections**

| Study | Evidence | Status on 2026-12-13 |
|---|---|---|
| [TIC 219338901](objects/TIC-219338901/) | 35 eclipse windows across nine sectors, with a 2.97% Gaia G secondary eclipse | Periodic signal verified. Probable eclipsing binary |
| [TIC 300013485](objects/TIC-300013485/) | 5.21452 d dips in the aperture of TIC 300013489 | VSX submission reported. Source uncertain |
| [TIC 269883650](objects/TIC-269883650/) | A moving background stripe explains a 0.274% dip | Event rejected |

![TESS eclipse profiles and timing residuals for TIC 219338901](objects/TIC-219338901/fit.png)

The [catalog](catalog/) contains the original screening outputs and a separate follow-up ledger. A box-search period can be a harmonic. Absence from a reference table does not establish novelty. The [original TIC 300013485 repository](https://github.com/oenomel87/tess-tic-300013485) remains the independent record for that object.

## Reproduce

From the repository root with Python 3.9–3.11, run the following. The first check requires only the standard library. The last command retrieves a single public FITS file.

```sh
python3 pipeline/check.py
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python pipeline/orbit.py
python pipeline/search.py 219338901 --download
```

See [TESS inputs](surveys/TESS/README.md), [Gaia inputs](surveys/Gaia/README.md), and [website maintenance](website/README.md). Please cite the underlying surveys and the commit used. No new discovery or registry acceptance is claimed.

[VSX preparation · TIC 219338901](objects/TIC-219338901/vsx/) — draft materials only.
