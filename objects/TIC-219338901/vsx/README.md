# TIC 219338901 · VSX review packet

**Prepared 2026-12-13 · Not submitted.** [한국어 검토표](README.ko.md) · [Form fields](form.csv) · [Study](../README.md)

The [VSX position query](https://vsx.aavso.org/vsx/index.php?view=api.list&ra=354.71283&dec=-59.17928&radius=0.016667&format=json) returned no public match within about 60″ on the preparation date. Recheck the identifiers, position, queue eligibility and prior work before submitting. This is a proposed classification of a previously flagged object.

## New Star working copy

| Field | Proposed entry |
|---|---|
| Name | 2MASS J23385108-5910454 |
| Other identifiers | TIC 219338901, Gaia DR3 6489290727754963072, Gaia DR4 6489290727754963072 |
| J2000.0 | 23 38 51.08 −59 10 45.4 |
| Type | EA, mark uncertain |
| Period | 11.7752966 d |
| Epoch of primary minimum | 2458327.7683 HJD (UTC) |
| Maximum | 16.80 V, estimated mean, mark uncertain |
| Minimum | 0.14, select **Minimum is an amplitude**, custom passband **TESS**, mark uncertain |

**Remark**

> Secondary minimum at phase 0.434, about 0.035 mag deep in TESS. Nearby Gaia DR4 6489290826538325504 (G = 17.36, 29.8 arcsec) may dilute the TESS amplitude. No additional deblending applied.

**Supporting information**

> EA morphology, period and epoch from TESS photometry in nine sectors. Amplitude from S1, 28, 68, 95 and 96. Estimated mean V from Gaia DR3 colors. Gaia DR4 position propagated to J2000.0. Previously flagged as a possible eclipsing binary by Planet Hunters TESS volunteers in 2018.

## Attachments

![Folded TESS photometry and eclipse detail](phase.png)

[Phase plot](phase.png) · [Plotted bins](phase_bins.csv) · [Sector amplitudes](amplitude.csv)

![Gaia field with the target at the red corner](finder.png)

[Finding chart](finder.png) · [Neighbors in order of separation](neighbors.csv) · [Gaia DR4 field](field.csv)

The chart is a catalog rendering, north up and east left. The red corner marks the target. Labels 1–3 identify the nearest sources at 25.8, 29.8 and 41.9 arcsec. Symbol size follows G brightness. [TESS difference positions](../positions.csv) and [Gaia secondary photometry](../gaia_epoch.png) support the association. Unresolved blends remain possible.

## Separate references for review

Use the reference fields for the following sources. Preserve volunteer credit even though the proposed ephemeris is a later analysis.

| Reference | Bibcode or link |
|---|---|
| Ricker, G. R. et al. (2014), Transiting Exoplanet Survey Satellite (TESS) | 2014SPIE.9143E..20R |
| Boyle et al. (2026), TARS light curves | [MAST](https://archive.stsci.edu/hlsp/tars) · [10.17909/2sff-fn29](https://doi.org/10.17909/2sff-fn29) |
| Brasseur et al. (2019), TESSCut | [MAST TESSCut](https://mast.stsci.edu/tesscut/) |
| Gaia Collaboration (2022), Gaia DR3 Part 1 Main source | 2022yCat.1355....0G |
| Gaia Collaboration (2026), Gaia DR4 positions and epoch photometry | [ESA archive](https://gea.esac.esa.int/archive/documentation/GDR4/) |
| Planet Hunters TESS (2018), prior EB suggestion | [Subject 28432713](https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/subjects/28432713) · [Subject 28432715](https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/subjects/28432715) |
| Earlier automated classifications of the two S1 detections | [Osborn et al. 2020](https://doi.org/10.1051/0004-6361/201935345) · [Valizadegan et al. 2025](https://doi.org/10.3847/1538-3881/ae03a4) |

## Calculation record

- [34 timings](../timing.csv) from 18 primary and 16 secondary eclipses, with one additional boundary fit excluded. Weighted linear fit with a free secondary offset gives BJD TDB 2458327.769084 and P = 11.775296574 d. Formal uncertainties are 0.00091 d and 0.0000051 d. Conversion to HJD UTC removes the Sun's barycentric projection and changes time scale. Phase calculations retain the original BJD TDB system. Do not paste BTJD into the [VSX epoch field](https://vsx.aavso.org/vsx/_images/Manual.pdf#page=27).
- Gaia DR4 J2017.5 proper motion (+81.134, −7.011 mas/yr) propagated to 2000.0. The [field query](field.csv) used gaiadr4.gaia_source within 0.03 degrees of (354.713605, −59.179313). Gaia DR3 G, BP, RP = 16.072700, 17.055515, 15.090256. [ESA Table 5.7](https://gea.esac.esa.int/archive/documentation/GEDR3/Data_processing/chap_cu5pho/cu5pho_sec_photSystem/cu5pho_ssec_photRelations.html) gives G − V = −0.02704 + 0.01424x − 0.2156x² + 0.01426x³ for x = BP − RP. The estimated V is a mean proxy. Do not add the TESS amplitude to V to infer a V minimum. See [AAVSO passband guidance](https://archive.aavso.org/passband-tess-data/) and [VSX FAQ](https://vsx.aavso.org/vsx/index.php?view=about.faq).
- S1 uses quality-zero SPOC PDCSAP. S28, 68, 95 and 96 use TARS FLUX. Each sector is normalized outside both eclipses. S102–105 cutouts contribute timings only because their sky backgrounds are less stable. Per sector, compare median flux within ±30 min of minimum to the median 2.15–5 h on either side, then apply −2.5 log10 to the ratio. Median across sectors gives 0.1384 and 0.0349 mag. Primary windows of ±15 and ±45 min give 0.1543 and 0.1400 mag. S1 CROWDSAP is 0.8314. Do not apply another generic crowding correction to PDCSAP.
- Full phase bins are 0.002 cycles wide. The repeated segment is for display only. Detail bins are 7.5 min wide with at least four points. Bars use 1.253 times scaled MAD divided by √N, excluding correlated systematics.
- From the repository root, install [requirements](../../../requirements.txt) plus matplotlib==3.9.4 and run `python pipeline/vsx219.py --download`. The [script](../../../pipeline/vsx219.py) verifies [S1](../../../surveys/TESS/manifest.csv) and [TARS](tars.json) file hashes and regenerates charts and numerical tables from the archived timings and field. It makes no VSX submission.
