"""One viewing sheet per cell: frames in time order (left; grey captions outside June-November) and the NBR proxy
trajectory of each of the 25 points (right, laid out as the points: row 1 = north, point 1 = north-west).
Usage: python sheet.py YEAR K [K ...]  -> sheets/<year>_<k>.png"""
import sys, io
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S = pd.read_csv("series.csv")
FONT = ImageFont.load_default()
FW, NC = 128, 8
def doy(d): return pd.Timestamp(d).dayofyear
def sheet(y, k):
    fr = sorted(Path(f"frames/{y}/{k:02d}").glob("*.jpg"))
    n = len(fr); rows = int(np.ceil(n / NC)); cap = 14
    L = Image.new("RGB", (NC * (FW + 4), rows * (FW + cap + 4)), "white"); dr = ImageDraw.Draw(L)
    for i, p in enumerate(fr):
        date = p.stem.split("_")[1]; m = int(date[5:7]); ins = 6 <= m <= 11
        x, yy = (i % NC) * (FW + 4), (i // NC) * (FW + cap + 4)
        dr.rectangle([x, yy, x + FW, yy + cap - 1], fill="white" if ins else "#c8c8c8")
        dr.text((x + 2, yy + 1), f"{i:02d} {date[5:]}", fill="black" if ins else "#555555", font=FONT)
        L.paste(Image.open(p).resize((FW, FW), Image.LANCZOS), (x, yy + cap))
    s = S[(S.year == y) & (S.k == k)].copy(); s["doy"] = s.date.map(doy)
    fig, ax = plt.subplots(5, 5, figsize=(5.0, 4.4), dpi=100, sharex=True, sharey=True)
    for j in range(25):
        a = ax[j // 5, j % 5]; q = s[s.point == j + 1].sort_values("doy")
        a.axvspan(152, 334, color="#fff3c4", lw=0)
        q = q[q.nodata == 0]; ok = q.bright < 190
        a.plot(q.doy[ok], q.nbrp[ok], "-o", ms=1.8, lw=0.8, color="#1a5fb4")
        a.plot(q.doy[~ok], q.nbrp[~ok], "x", ms=3, color="#888888")
        a.text(0.03, 0.06, str(j + 1), transform=a.transAxes, fontsize=7)
        a.set_ylim(-0.35, 0.8); a.set_xlim(121, 349); a.axhline(0.2, color="#bbbbbb", lw=0.5)
        a.tick_params(labelsize=5, length=1.5, pad=1)
    ax[4, 2].set_xticks([152, 213, 274, 334]); ax[4, 2].set_xticklabels(["Jun", "Aug", "Oct", "Nov30"])
    fig.subplots_adjust(left=0.07, right=0.99, top=0.95, bottom=0.07, wspace=0.08, hspace=0.12)
    fig.suptitle(f"{y} cell {k}: NBR proxy (G-R)/(G+R); x = bright frame; no-data left out", fontsize=7, y=0.995)
    buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig); R = Image.open(buf).convert("RGB")
    out = Image.new("RGB", (L.width + R.width + 6, max(L.height, R.height)), "white")
    out.paste(L, (0, 0)); out.paste(R, (L.width + 6, 0))
    Path("sheets").mkdir(exist_ok=True); out.save(f"sheets/{y}_{k:02d}.png"); return out.size
if __name__ == "__main__":
    y = int(sys.argv[1])
    for k in map(int, sys.argv[2:]): print(y, k, sheet(y, k))
