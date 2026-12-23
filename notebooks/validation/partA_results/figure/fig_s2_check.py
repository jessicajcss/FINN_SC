"""Earlier figure, not used in the manuscript: Sentinel-2 check of the FINN area term and of MapBiomas Fire Collection 5.1.
(a) two FINN records as the interpreters saw them (frames of the filmstrips shown on the labelling page), with the
    nominal FINN circle drawn from the record and point coordinates (A_finn_points.csv);
(b) final estimates (adjudicated labels, A_labels_v3_final) with 95% bootstrap intervals;
(c) share of the FINN area that burned under each label set.
Inputs: data/A_labels_v3*.csv = outputs/<label set>/A_results_v3.csv of the Part A analysis (md5 checked below);
data/F281_3frames.png, F251_3frames.png = frames 1, 2, 4 of A_filmstrips_v3/F281.png and frames 5, 6, 7 of
A_filmstrips_v3/F251.png (original Earth Engine filmstrips, 200 x 200 px per frame; Drive export of 13 Dec 2026,
md5 71162307... and 44cf7967...), pasted side by side as RGB.
Style follows FINN_SC fig7_log_ratios_v13.py (7 pt DejaVu Sans, grey #6b6b6b, blue #2a78d6, 400 dpi)."""
import hashlib
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from PIL import Image

HERE = Path(__file__).resolve().parent
D = HERE / "data"
MD5 = {"A_labels_v3_final.csv": "ee33380f84503128edbcf181cf89d636",
       "A_labels_v3_final_S_zero_nine_blank.csv": "6e30991d5fb6022206aaa29277080636",
       "A_labels_v3.csv": "7923846a89c1c2f7d7933e57d62fb497",
       "A_labels_v3_jess.csv": "058d5ee339cbf6256f6da6b173eab6c2",
       "A_labels_v3_consensus.csv": "82d831a88923068102b5016adc1be974",
       "F281_3frames.png": "0ceffad3446c8ccd2c0cbec4ee4f8af8",
       "F251_3frames.png": "dabea8d2ca7f2e6339763a415f349e80"}
for f, m in MD5.items():
    assert hashlib.md5((D / f).read_bytes()).hexdigest() == m, f

GREY, BLUE, INK = "#6b6b6b", "#2a78d6", "0.15"
plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})


def res(name):
    t = pd.read_csv(D / name, index_col=0)
    t.index = [f"{i}|{q}" for i, q in zip(t.index, t.quantity)]
    return t


F = res("A_labels_v3_final.csv")
key = lambda i, q: F.loc[f"{i}|{q}"]
SH, NM, UA = "share of FINN area burned", "share of burned FINN area not mapped by MapBiomas", "MapBiomas user's accuracy"

fig = plt.figure(figsize=(7.0, 6.0))
top = fig.add_gridspec(2, 4, left=0.02, right=0.995, top=0.955, bottom=0.535, width_ratios=[1, 1, 1, 1.45],
                       wspace=0.04, hspace=0.22)
bot = fig.add_gridspec(1, 2, left=0.215, right=0.975, top=0.405, bottom=0.075, width_ratios=[1.55, 1.0], wspace=0.95)

# ---------------------------------------------------------------- (a) two FINN records
PX = 6.0                                                    # m per pixel: 1.2 km box (600 m buffer bounds) in 200 px
EX = [  # image, frames (row, col), dates, FINN circle (dx, dy east/north of the point, m; radius m), row title
    ("F281_3frames.png", [0, 1, 2], ["2 Aug", "17 Aug", "6 Sep"], (106.2, 114.4, 201.7),
     "Grassland, São Joaquim; FINN detection 15 Aug 2023", "Burned at the point"),
    ("F251_3frames.png", [0, 1, 2], ["20 Aug", "22 Aug", "1 Sep"], (61.1, -2.2, 157.0),
     "Grassland, Lages; FINN detection 23 Aug 2021", "Not burned at the point"),
]
for r, (img, cells, dates, (dx, dy, rad), title, verdict) in enumerate(EX):
    im = Image.open(D / img).convert("RGB")
    for c, (j, dt) in enumerate(zip(cells, dates)):
        ax = fig.add_subplot(top[r, c])
        fr = np.asarray(im.crop((j * 200, 0, j * 200 + 200, 200)))
        ax.imshow(fr, interpolation="nearest")
        ax.add_patch(Circle((100 + dx / PX, 100 - dy / PX), rad / PX, fill=False, ec="white", lw=1.0))
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
        ax.text(4, 192, dt, color="white", fontsize=6.3, va="bottom", ha="left", fontweight="bold")
        if c == 0:
            ax.set_title(title, fontsize=6.6, loc="left", pad=2.5, color=INK)
            if r == 0:
                ax.text(-0.02, 1.33, "a", transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")
        if c == 2:
            ax.add_patch(Rectangle((140, 180), 200 / PX, 4, color="white", lw=0))
            ax.text(140 + 100 / PX, 176, "200 m", color="white", fontsize=5.6, ha="center", va="bottom")
    axt = fig.add_subplot(top[r, 3]); axt.axis("off")
    axt.text(0.04, 0.78, verdict, fontsize=7, fontweight="bold", color=INK, va="top")
    note = ("A dark scar covers the yellow ring\ntwo days after the detection and\nfades within three weeks."
            if r == 0 else
            "Scars appear nearby, one day\nbefore the detection, but outside\nthe FINN circle; nothing new at the ring.")
    axt.text(0.04, 0.56, note, fontsize=6.2, color="0.25", va="top", linespacing=1.25)
    if r == 0:
        axt.text(0.04, 1.02, "White circle: area FINN assigns to the detection.\nYellow ring: random point inside the circle.",
                 fontsize=5.9, color="0.3", va="bottom", linespacing=1.3)

# ---------------------------------------------------------------- (b) final estimates
axb = fig.add_subplot(bot[0])
rows = [("All FINN area", key("all", SH), BLUE, True),
        ("  Grassland", key("grassland", SH), BLUE, False),
        ("  Crops and pasture", key("crops and pasture", SH), BLUE, False),
        ("  Forest and plantation", key("forest and plantation", SH), BLUE, False),
        ("Burned land in FINN circles\nmapped by MapBiomas Fire", None, GREY, True),
        ("MapBiomas burned pixels\nwith a new scar", key("MapBiomas UA", UA), GREY, True)]
nm = key("all", NM)
ys = [6.0, 5.0, 4.0, 3.0, 1.4, 0.0]
for (lab, v, col, big), y in zip(rows, ys):
    if v is None:                                           # mapped share = 1 - not-mapped share
        e, lo, hi, n = 1 - nm.estimate, 1 - nm.hi95, 1 - nm.lo95, int(nm.points)
    else:
        e, lo, hi, n = v.estimate, v.lo95, v.hi95, int(v.points)
    axb.plot([100 * lo, 100 * hi], [y, y], color=col, lw=1.2, solid_capstyle="round", zorder=2)
    axb.scatter([100 * e], [y], s=30 if big else 20, color=col, zorder=3, edgecolor="white", lw=0.8)
    axb.text(100 * hi + 2.0, y, f"{100 * e:.0f}%", va="center", fontsize=6.4, color=INK)
    axb.text(101.5, y, f"n = {n}", va="center", fontsize=5.6, color="0.45", ha="left")
axb.set_yticks(ys); axb.set_yticklabels([r[0] for r in rows], fontsize=6.4)
axb.set_ylim(-0.7, 6.8); axb.set_xlim(0, 100)
axb.set_xlabel("Percent (dot: estimate; line: 95% interval)", fontsize=6.6)
axb.grid(axis="x", color="0.9", lw=0.4, zorder=0)
for s in ("top", "right"):
    axb.spines[s].set_visible(False)
axb.spines["left"].set_color("0.6"); axb.spines["bottom"].set_color("0.6")
axb.tick_params(axis="both", colors="0.3", length=2)
axb.text(31, 6.0, "FINN area = 9.6 (6.6–16.0) times\nthe burned land inside its circles",
         fontsize=6.0, color=INK, va="center", ha="left", linespacing=1.2)
axb.text(-0.53, 1.04, "b", transform=axb.transAxes, fontsize=9, fontweight="bold", va="bottom")
axb.set_title("Sentinel-2 check, 2019–2023", fontsize=7.2, loc="left", pad=4)

# ---------------------------------------------------------------- (c) label sets
axc = fig.add_subplot(bot[1])
sets = [("AI model alone", "A_labels_v3.csv", GREY), ("Author alone", "A_labels_v3_jess.csv", GREY),
        ("Both agreed", "A_labels_v3_consensus.csv", GREY), ("Adjudicated (main)", "A_labels_v3_final.csv", BLUE),
        ("'0 vs cannot tell'\nleft out", "A_labels_v3_final_S_zero_nine_blank.csv", GREY)]
for y, (lab, f, col) in zip(range(len(sets) - 1, -1, -1), sets):
    v = res(f).loc[f"all|{SH}"]
    axc.plot([100 * v.lo95, 100 * v.hi95], [y, y], color=col, lw=1.2, solid_capstyle="round", zorder=2)
    axc.scatter([100 * v.estimate], [y], s=24, color=col, zorder=3, edgecolor="white", lw=0.8)
    axc.text(100 * v.hi95 + 1.2, y, f"{100 * v.estimate:.0f}%", va="center", fontsize=6.4, color=INK)
axc.set_yticks(range(len(sets) - 1, -1, -1)); axc.set_yticklabels([s[0] for s in sets], fontsize=6.4)
axc.set_xlim(0, 50); axc.set_ylim(-0.6, len(sets) - 0.4)
axc.set_xlabel("Share of the FINN area that burned (%)", fontsize=6.6)
axc.grid(axis="x", color="0.9", lw=0.4, zorder=0)
for s in ("top", "right"):
    axc.spines[s].set_visible(False)
axc.spines["left"].set_color("0.6"); axc.spines["bottom"].set_color("0.6")
axc.tick_params(axis="both", colors="0.3", length=2)
axc.text(-0.62, 1.04, "c", transform=axc.transAxes, fontsize=9, fontweight="bold", va="bottom")
axc.set_title("Same estimate, each set of labels", fontsize=7.2, loc="left", pad=4)

out = HERE / "Fig07_sentinel2_check_en.png"
fig.savefig(out, dpi=400, facecolor="white", bbox_inches="tight", pad_inches=0.04)
print(out, hashlib.md5(out.read_bytes()).hexdigest())
