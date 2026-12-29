"""Check the R4 release and recalculate selected comparisons from saved observations."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

if not __debug__:
    raise SystemExit("Enable assertions before running this check.")

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--extract", type=Path, help="write verified audit files into a new directory")
dest = parser.parse_args().extract
if dest:
    dest.mkdir(parents=True, exist_ok=False)


def hashes(data, read):
    names = []
    for line in data.splitlines():
        expected, name = line.split("  ", 1)
        assert not Path(name).is_absolute() and ".." not in Path(name).parts
        assert sha256(read(name)).hexdigest() == expected, name
        names.append(name)
    return sorted(names)


hashes((root/"SHA256SUMS").read_text(), lambda name: (root/name).read_bytes())
files = sorted((root/"audit").glob("*.zip"))
assert len(files) == 10
count = 0
for path in files:
    with ZipFile(path) as archive:
        members = hashes(archive.read("SHA256SUMS").decode(), archive.read)
        assert sorted(members + ["SHA256SUMS"]) == sorted(archive.namelist())
        count += len(members)
        if dest:
            archive.extractall(dest/path.stem)
print(f"Verified {count} files in {len(files)} archives.")


def table(key, name):
    with ZipFile(root/"audit"/f"Gimbal-{key}-Audit.zip") as archive:
        return pd.read_csv(BytesIO(archive.read(name)), compression="gzip" if name.endswith(".gz") else None)


def check(label, actual, expected):
    np.testing.assert_allclose(actual, expected, atol=.0051, rtol=0, err_msg=label)
    print(label, np.round(actual, 2))


data = table("Polarity", "frames.csv")
obs = data[data.method == "60"].set_index("index0")
tracks = table("Polarity", "tracks.csv").set_index("index0")
assert len(data) == 9270 and list(obs.index) == [i for i in range(1031) if i != 371]


def window(x, start, n=60):
    return x.loc[start:start+n-1].median()


a = obs.area
check("Late area medians (pixels)", [window(a, 700), window(a, 971)], [239, 240.5])
check("Late changes in area, major and minor axes (%)",
      [100*(window(x, 971)/window(x, 700)-1) for x in (a, obs.major, obs.minor)], [.63, -5.92, 6.90])
check("Whole clip with transition correction (%)",
      100*(window(a, 971)/window(a, 0)*window(a, 341, 30)/window(a, 372, 30)-1), 15.44)
paths = ["PRI3", "adjusted", "jet24.7"]
models = tracks[paths]**-2
check("Late geometric predictions (%)", 100*(window(models, 971)/window(models, 700)-1),
      [23.29, 25.68, 2.54])

for start, last, expected in [(0, 370, [8.77, 5.33]), (372, 1030, [9.55, 2.36])]:
    scaled = models[["PRI3", "jet24.7"]]*window(a, start)/window(models[["PRI3", "jet24.7"]], start)
    errors = [abs(scaled.loc[i:i+29].median()/a.loc[i:i+29].median()-1)*100
              for i in range(start+60, last-13, 30)]
    check(f"Mean absolute area errors from frame {start} (%)", np.mean(errors, axis=0), expected)

grid = table("Ellipse-Review", "wide.csv.gz")
subset = grid[grid.closure.between(10, 20)]
assert (len(grid), len(subset)) == (96475, 6764)
check("Minimum late growth for retained paths (%)", subset.late.min(), 18.06)
local = table("Ellipse-Review", "response.csv").groupby("path").localarea.median()
check("Median late optical growth (%)", local.loc[["PRI3", "jet24.7"]], [7.39, .84])
s = table("Timing", "series.csv")
s = s[(s.start == 372) & s.model.str.startswith("point")].copy()
s["error"] = abs(100*(s.predicted/s.observed-1))
for start, wins in [(372, 8), (912, 3)]:
    scores = s[s.index0 >= start].groupby(["model", "path"]).error.mean().unstack()
    assert len(scores) == 8 and (scores.PRI3 < scores["jet24.7"]).sum() == wins
    if start == 372:
        check("Median black-hot point response errors (%)", scores[["PRI3", "jet24.7"]].median(), [2.87, 3.83])
cv = table("PRI5", "summary.csv").query("profile == 'primary' and law == 'PV'").set_index("key")
check("Held-out cloud errors (pixels)", cv.loc[["jet24.7", "line8.0"], "cv"], [2.57, 5.06])
print("Apparent size checks passed.")
