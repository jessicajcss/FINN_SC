"""Part C labelling aid (13 Dec 2026). From the three blind pages C_labelling_<year>.html (only k and frames inside):
writes the frames as JPEG (frames/<year>/<k>/<nn>_<date>.jpg, bytes exactly as in the page) and a table of the
false-colour values at the 25 points (mean of the 3 x 3 pixels at the point, inside the yellow ring):
series.csv: year, k, frame, date, in_season, point, R (B12), G (B8A), B (B4), nbrp = (G - R) / (G + R), nodata (every
channel below 15: no data at a swath edge, also open water; nbrp left empty) and bright = mean of R, G, B."""
import base64, io, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image
src = Path(sys.argv[1]); out = Path("frames"); rows = []
G, M, C, W = 5, 200, 1000, 1400
for y in (2020, 2021, 2022):
    s = (src / f"C_labelling_{y}.html").read_text(encoding="utf-8")
    items = json.loads(re.search(r"const ITEMS = (\[.*?\]), YEAR = ", s, re.S).group(1))
    for t in items:
        d = out / str(y) / f"{t['k']:02d}"; d.mkdir(parents=True, exist_ok=True)
        for n, f in enumerate(t["f"]):
            raw = base64.b64decode(f["i"]); (d / f"{n:02d}_{f['d']}.jpg").write_bytes(raw)
            a = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"), float); h, w, _ = a.shape
            assert h == w, (y, t["k"], n, a.shape)
            for j in range(G * G):
                col, row = j % G, j // G
                cx, cy = int((M + (col + .5) * C / G) / W * w), int((M + (row + .5) * C / G) / W * h)
                v = a[cy - 1:cy + 2, cx - 1:cx + 2].reshape(-1, 3).mean(0)
                rows.append(dict(year=y, k=t["k"], frame=n, date=f["d"], in_season=int(f["s"]), point=j + 1,
                                 R=round(v[0], 1), G=round(v[1], 1), B=round(v[2], 1),
                                 nbrp=round((v[1] - v[0]) / (v[1] + v[0]), 4) if v[1] + v[0] > 0 else np.nan))
    print(y, len(items), "cells", flush=True)
S = pd.DataFrame(rows)
S["nodata"] = (S[["R", "G", "B"]].max(axis=1) < 15).astype(int)
S["bright"] = S[["R", "G", "B"]].mean(axis=1).round(1)
S.loc[S.nodata == 1, "nbrp"] = np.nan
S.to_csv("series.csv", index=False)
print(len(S), "rows; frame size", w)
