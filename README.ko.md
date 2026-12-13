# Stellar Signals

[English](README.md) · [웹 카탈로그](https://oenomel87.github.io/stellar-signals/) · [분석 방법](methodology/README.md) · [연구 이력](publications/README.md)

반복해서 어두워지는 별을 찾고, 어느 별에서 신호가 나왔는지 확인합니다. 배경광 때문에 생긴 신호도 기록해 이후 탐색에서 같은 오류를 줄입니다.

**TESS Sector 1 표적 2,000개 · 유효 2분 관측 36,270,554개 · 정밀 검토 대상 10개**

| 연구 대상 | 관측 결과 | 2026년 12월 13일 기준 |
|---|---|---|
| [TIC 219338901](objects/TIC-219338901/) | 9개 구역에서 식 35회, Gaia G 부식 깊이 2.97% | 주기 신호 검증, 식쌍성 유력 |
| [TIC 300013485](objects/TIC-300013485/) | TIC 300013489 측광 영역에서 5.21452일 신호 | VSX 심사 요청, 변광원 불확실 |
| [TIC 269883650](objects/TIC-269883650/) | 이동하는 배경광 띠가 0.274% 감소를 설명 | 해당 사건 제외 |

![TIC 219338901 주식과 부식 및 시각 잔차](objects/TIC-219338901/fit.png)

[전체 탐색표](catalog/stars.csv)와 [후속 판정](catalog/candidates.csv)을 분리했습니다. 자동으로 찾은 주기는 실제 공전주기와 다를 수 있습니다. 목록 미일치만으로 최초 발견을 판단하지 않습니다. [TIC 300013485 기존 저장소](https://github.com/oenomel87/tess-tic-300013485)는 독립적으로 보존합니다.

## 분석 재현

Python 3.9~3.11 환경에서 저장소 루트를 기준으로 실행합니다. 첫 검사는 표준 라이브러리만 사용합니다. 마지막 명령은 MAST에서 FITS 한 개를 내려받습니다.

```sh
python3 pipeline/check.py
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python pipeline/orbit.py
python pipeline/search.py 219338901 --download
```

[TESS 자료](surveys/TESS/README.md) · [Gaia 자료](surveys/Gaia/README.md) · [웹사이트 관리](website/README.md) · [VSX 제출 이력](catalog/submissions.csv)

[TIC 219338901 VSX 제출 전 검토표](objects/TIC-219338901/vsx/README.ko.md) · 미제출
