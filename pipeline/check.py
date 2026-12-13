"""Offline integrity checks and generation of the small browser index."""

import csv
import json
import re
import shutil
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def table(name):
    with (root / name).open() as f:
        return list(csv.DictReader(f))


stars = table("catalog/stars.csv")
screen = table("catalog/screening.csv")
manifest = table("surveys/TESS/manifest.csv")
keys = [r["tic"] for r in stars]
assert len(set(keys)) == len(keys) == 2000
assert sum(int(r["valid"]) for r in stars) == 36270554
assert sum(int(r["stable"]) for r in stars) == 552
for tab in [screen, manifest]:
    assert keys == [r["tic"] for r in tab]
for i, r in enumerate(manifest, 1):
    assert int(r["index"]) == i == int(stars[i - 1]["index"])
    assert re.fullmatch("[a-f0-9]{64}", r["sha256"]) and r["url"].endswith(
        r["filename"]
    )
free = [r for r in screen if not (r["known"] or r["eb"])]
assert len(free) == 1939 and [
    sum(int(r[k]) for r in free) for k in ["a", "control", "pair"]
] == [2, 0, 29]
short = {r["tic"]: r["group"] for r in table("catalog/shortlist.csv")}
assert Counter(short.values()) == {"A": 2, "B": 4, "C": 4}
assert set(short) <= set(keys)
assert Counter(r["tic"] for r in table("surveys/TESS/windows.csv")) == {
    k: 6 for k in keys
}
cases = table("catalog/candidates.csv")
for r in cases:
    assert (
        r["target_tic"] in short
        and (root / "objects" / ("TIC-" + r["source_tic"]) / "README.md").is_file()
    )
assert all(
    r["source_tic"] in {c["source_tic"] for c in cases}
    for r in table("catalog/submissions.csv")
)
dest = root / "docs"
for i in range(40):
    d = json.loads((dest / "curves" / f"{i}.json").read_text())
    assert list(d) == keys[i * 50 : i * 50 + 50] and all(
        len(v) == 174 for v in d.values()
    )
assert len(json.loads((dest / "signal.json").read_text())) == 3693
index = [
    dict(
        tic=r["tic"],
        mag=r["tessmag"],
        spread=r["spread_pct"],
        period=r["peak_days"],
        stable=int(r["stable"]),
        group=short.get(r["tic"], ""),
        batch=i // 50,
    )
    for i, r in enumerate(stars)
]
(dest / "index.json").write_text(json.dumps(index, separators=(",", ":")))
shutil.copyfile(root / "catalog/stars.csv", dest / "stars.csv")
for path in root.rglob("*.md"):
    if "work" in path.parts:
        continue
    for link in re.findall(r"\]\(([^)]+)\)", path.read_text()):
        if not link.startswith(("https://", "#")):
            assert (path.parent / link.split("#")[0]).exists(), (path, link)
print(
    "Verified 2,000 unique targets, 12,000 windows, 10 shortlist rows, case links and chart data."
)
