# TESS · Sector 1

[Manifest](manifest.csv) · [MAST](https://archive.stsci.edu/tess/) · [TARS](https://archive.stsci.edu/hlsp/tars) · [TESSCut](https://mast.stsci.edu/tesscut/)

Each manifest row identifies one SPOC light curve with its MAST URL, byte count and SHA-256. The digest identifies the analyzed snapshot. FITS internal checksum discrepancies occurred in the initial sample even after repeat downloads. File identity and scientific correctness are distinct checks.

Run from the root after installing requirements. The full run downloads about 4 GB. Existing local files must have their manifest filenames in a single directory. Files with changed fingerprints stop the run.

```sh
python pipeline/search.py 219338901 269883650 300013489 --download
python pipeline/search.py --all --download --workers 4
python pipeline/preview.py
```

Use --inputs PATH with either script for a different input directory. Results go to work/. The search checks numerical columns and windows against the archive. External catalog matches and manual selections are frozen. Additional sectors use TARS photometry for 28, 68, 95, 96 and background-subtracted TESSCut photometry for 102–105. Follow-up pixel reductions and physical fits are archived results, outside the Sector 1 rerun.

전체 실행은 약 4 GB의 원본을 사용합니다. 대상별 출처와 파일 지문을 보존하며 대용량 FITS는 Git에 넣지 않습니다.
