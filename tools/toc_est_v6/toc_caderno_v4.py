"""TOC graphic, notebook-sketch style, version 4 (ES&T, 7 Dec 2026): each value carries a short grey note saying which two
estimates it compares (version 3 had longer, coloured notes).
Horizontal 3.25 x 1.75 in (drawn at 6.5 x 3.5 in, 300 dpi = 1950 x 1050 px; saved at 600 dpi).
Values (manuscript abstract and Results): CO2 range between years 6.63 / 2.30 Mt = 2.9 (2012-2025, MODIS+VIIRS);
MODIS+VIIRS / MODIS CO2 1.40-1.56 (2012-2021); CO2 with the tropical / temperate forest class 2.42-2.74 (2012-2025);
FINN v1.5 / v2.5 CO2 for nearly the same 2020 MODIS detections 12.88 / 4.56 Mt = 2.8; FINN area / mapped burned area,
medians 17.2 (MapBiomas Fire, Landsat) and 34.4 (MCD64A1, MODIS), 2012-2024. State outline: IBGE 2024 municipal mesh.
Usage: python toc_caderno_v3.py OUT.png <outline.json | gee/SC_municipios_2024_simplified.gpkg> [--paper]
(default: transparent background; --paper: ruled notebook paper)."""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Ellipse
from matplotlib import font_manager as fm

OUT = sys.argv[1]
if sys.argv[2].endswith(".json"):
    G = json.load(open(sys.argv[2]))
else:
    import geopandas as gpd
    g = gpd.read_file(sys.argv[2]).to_crs(4326)
    def _rings(geom):
        polys = [geom] if geom.geom_type == "Polygon" else sorted(geom.geoms, key=lambda p: -p.area)
        return [list(map(list, p.exterior.coords)) for p in polys[:3]]
    G = {"state": _rings(g.dissolve().geometry.iloc[0].simplify(0.01)),
         "serrana": _rings(g[g.mesorregiao == "Serrana"].dissolve().geometry.iloc[0].simplify(0.01))}
PAPER = "--paper" in sys.argv
plt.xkcd(scale=0.6, length=150, randomness=1.2)
for f in fm.findSystemFonts():
    if "ComicRelief" in f:
        fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Comic Relief", "path.effects": [], "axes.unicode_minus": False})
PEN, GREY, BLUE, RED, ORANGE = "#2b2b2b", "#555555", "#2f5d8a", "#c0392b", "#e67e22"
fig = plt.figure(figsize=(6.5, 3.5), dpi=300)
fig.patch.set_facecolor("#fbf7ec" if PAPER else "none")
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 6.5); ax.set_ylim(0, 3.5); ax.axis("off")
if PAPER:
    with plt.rc_context({"path.sketch": None}):
        for y in np.arange(0.18, 3.5, 0.215):
            ax.plot([0, 6.5], [y, y], color="#c9dcec", lw=0.6, zorder=0)
        ax.plot([0.30, 0.30], [0, 3.5], color="#e9a3a3", lw=0.9, zorder=0)
ax.text(0.35, 3.16, "method choices vs. year-to-year change", fontsize=16, color=PEN, va="center")
ax.plot([0.35, 4.75], [2.95, 2.93], color=ORANGE, lw=1.8, alpha=0.85)
# --- left: Santa Catarina, Serrana grasslands and fires
lon0, lat0, sx = -53.9, -29.45, 0.34
def mp(c):
    c = np.asarray(c)
    return np.c_[0.30 + (c[:, 0] - lon0) * sx, 0.30 + (c[:, 1] - lat0) * sx * 1.13]
ax.add_patch(Polygon(mp(G["state"][0]), closed=True, facecolor="#eef3e4", edgecolor=PEN, lw=1.3, zorder=3))
ax.add_patch(Polygon(mp(G["serrana"][0]), closed=True, facecolor="#f6dfa8", edgecolor="#8a6d1f", lw=1.0, hatch="///",
                     zorder=4, alpha=0.95))
def flame(x, y, s=0.1):
    t = np.linspace(0, 1, 30)
    left = np.c_[x - s * 0.38 * np.sin(np.pi * t) * (1 - 0.6 * t), y + s * t * 1.45]
    right = np.c_[x + s * 0.38 * np.sin(np.pi * t) * (1 - 0.6 * t), y + s * t * 1.45][::-1]
    ax.add_patch(Polygon(np.r_[left, right], closed=True, facecolor=ORANGE, edgecolor=RED, lw=0.9, zorder=6))
    for k in range(2):
        tt = np.linspace(0, 1, 25)
        ax.plot(x + 0.02 * k + 0.04 * np.sin(7 * tt + k), y + s * 1.6 + 0.18 * tt, color="#9a9a9a", lw=0.9, alpha=0.75, zorder=6)
for lo, la in [(-50.3, -27.75), (-49.9, -28.25), (-50.75, -27.95), (-49.55, -27.95), (-51.6, -26.9)]:
    x, y = mp([[lo, la]])[0]
    flame(x, y, 0.10 if lo > -51 else 0.075)
ax.text(0.35, 2.55, "Santa Catarina", fontsize=13, color=PEN)
ax.text(0.35, 2.32, "FINN, 2012–2025", fontsize=10.5, color=GREY)
xs, ys = mp([[-50.9, -28.15]])[0]
ax.annotate("highland\ngrasslands", xy=(xs, ys), xytext=(0.35, 0.42), fontsize=10.5, color="#7a5c10",
            arrowprops=dict(arrowstyle="->", color="#7a5c10", lw=1.1, connectionstyle="arc3,rad=0.25"), zorder=8)
sx0, sy0 = 2.15, 2.45
ax.add_patch(Rectangle((sx0, sy0), 0.14, 0.10, facecolor="#dfe6ee", edgecolor=PEN, lw=1, zorder=8))
for dx in (-0.18, 0.14):
    ax.add_patch(Rectangle((sx0 + dx, sy0 + 0.02), 0.18, 0.06, facecolor="#9bb7d4", edgecolor=PEN, lw=0.8, zorder=8))
ax.plot([sx0 + 0.04, 1.25], [sy0 - 0.02, 1.45], color=BLUE, lw=1.0, ls=(0, (3, 3)), zorder=8)
ax.plot([sx0 + 0.10, 1.62], [sy0 - 0.02, 1.15], color=BLUE, lw=1.0, ls=(0, (3, 3)), zorder=8)
# --- right: ratios between two estimates on a hand-drawn log ruler
X0, X1 = 2.78, 5.55
def fx(v):
    return X0 + (X1 - X0) * np.log10(v) / np.log10(40)
yA = 0.50
ax.annotate("", xy=(X1 + 0.18, yA), xytext=(X0 - 0.08, yA), arrowprops=dict(arrowstyle="->", lw=1.5, color=PEN))
for v, lab in [(1, "×1"), (3, "×3"), (10, "×10"), (30, "×30")]:
    ax.plot([fx(v), fx(v)], [yA - 0.06, yA + 0.06], color=PEN, lw=1.2)
    ax.text(fx(v), yA - 0.24, lab, ha="center", fontsize=10.5, color=PEN)
ax.text((X0 + X1) / 2, 0.04, "ratio between two estimates (log scale)", fontsize=9, color=GREY, ha="center")
with plt.rc_context({"path.sketch": (0.6, 150, 1.2)}):
    ax.add_patch(Rectangle((fx(1), 0.62), fx(2.88) - fx(1), 2.2, facecolor="#fff176", edgecolor="none", alpha=0.8, zorder=2))
def label(x, y, main, sub, c, ha="left"):
    ax.text(x, y, main, fontsize=12, color=c, ha=ha, zorder=9)
    ax.text(x, y - 0.16, sub, fontsize=7.5, color="#6f6f6f", ha=ha, zorder=9)
label(fx(1.03), 2.62, "years: 2.9×", "CO$_2$: highest ÷ lowest year", "#6b5d00")
rows = [("+ VIIRS: 1.4–1.6×", "CO$_2$: with ÷ without VIIRS", 1.40, 1.56, 2.22, BLUE),
        ("tropical forest: 2.4–2.7×", "CO$_2$: tropical-forest scenario ÷ base", 2.42, 2.74, 1.84, "#2e7d32"),
        ("FINN v1.5: 2.8×", "CO$_2$: v1.5 ÷ v2.5, 2020", 2.82, 2.82, 1.46, "#6a1b9a")]
for main, sub, lo, hi, y, c in rows:
    if hi > lo:
        ax.plot([fx(lo), fx(hi)], [y + 0.05, y + 0.05], color=c, lw=5, solid_capstyle="round", zorder=9)
    else:
        ax.plot([fx(lo)], [y + 0.05], "o", ms=8, color=c, zorder=9)
    label(fx(hi) + 0.13, y, main, sub, c)
ax.plot([fx(17.2), fx(34.4)], [0.68, 0.68], color=RED, lw=1.2, ls=(0, (2, 2)), zorder=8)
ax.plot([fx(17.2), fx(34.4)], [0.68, 0.68], "o", ms=8, color=RED, zorder=9)
for v in (17.2, 34.4):
    ax.plot([fx(v), fx(v)], [0.56, 0.64], color=RED, lw=0.9, ls=(0, (1.5, 2)), zorder=8)
label(fx(34.4) + 0.20, 1.03, "burned area: 17× and 34×", "area: FINN ÷ mapped, medians", RED, ha="right")
fig.savefig(OUT, dpi=300, facecolor=fig.get_facecolor(), transparent=not PAPER)
print("saved", OUT)
