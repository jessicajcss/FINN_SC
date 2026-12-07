"""TOC graphic 1 (ES&T, 7 Dec 2026): notebook-sketch style, horizontal 3.25 x 1.75 in (drawn at 6.5 x 3.5 in, 300 dpi =
1950 x 1050 px). Numbers from the abstract of the manuscript: interannual range of CO2 2.9-fold; VIIRS +40-56% CO2;
FINN v1.5 / v2.5 2.8x; tropical forest class 2.4-2.7x; FINN area / mapped area 17x (Landsat) and 34x (MODIS).
State outline: IBGE 2024 municipal mesh (simplified, 0.01 deg); Serrana mesoregion shaded.
Usage: python toc_caderno.py OUT.png gee/SC_municipios_2024_simplified.gpkg [--no-paper]
(--no-paper: transparent background without the ruled paper). Font: Comic Relief (SIL OFL) if installed."""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch, Ellipse
from matplotlib import font_manager as fm

OUT = sys.argv[1]
if sys.argv[2].endswith(".json"):           # outline already extracted
    G = json.load(open(sys.argv[2]))
else:                                        # gee/SC_municipios_2024_simplified.gpkg of the repository
    import geopandas as gpd
    g = gpd.read_file(sys.argv[2]).to_crs(4326)
    def _rings(geom):
        polys = [geom] if geom.geom_type == "Polygon" else sorted(geom.geoms, key=lambda p: -p.area)
        return [list(map(list, p.exterior.coords)) for p in polys[:3]]
    G = {"state": _rings(g.dissolve().geometry.iloc[0].simplify(0.01)),
         "serrana": _rings(g[g.mesorregiao == "Serrana"].dissolve().geometry.iloc[0].simplify(0.01))}
PAPER = "--no-paper" not in sys.argv          # --no-paper: transparent background, no ruled lines, margin or holes
rng = np.random.default_rng(7)
plt.xkcd(scale=0.6, length=150, randomness=1.2)
for f in fm.findSystemFonts():
    if "ComicRelief" in f:
        fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Comic Relief", "path.effects": [], "axes.unicode_minus": False})
PEN, BLUE, RED, ORANGE = "#2b2b2b", "#2f5d8a", "#c0392b", "#e67e22"
fig = plt.figure(figsize=(6.5, 3.5), dpi=300)
fig.patch.set_facecolor("#fbf7ec" if PAPER else "none")
fig.patch.set_alpha(1.0 if PAPER else 0.0)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 6.5); ax.set_ylim(0, 3.5); ax.axis("off")
# ruled notebook paper: blue lines, red margin, punch holes
with plt.rc_context({"path.sketch": None}):
    for y in (np.arange(0.18, 3.5, 0.215) if PAPER else []):
        ax.plot([0, 6.5], [y, y], color="#c9dcec", lw=0.6, zorder=0)
    if PAPER:
        ax.plot([0.42, 0.42], [0, 3.5], color="#e9a3a3", lw=0.9, zorder=0)
    for y in ((0.55, 1.75, 2.95) if PAPER else ()):
        ax.add_patch(Ellipse((0.18, y), 0.16, 0.16, facecolor="#e9e2cf", edgecolor="#d3cab2", lw=0.6, zorder=1))
# title (handwritten)
ax.text(0.62, 3.13, "method choices vs. year-to-year change", fontsize=17, color=PEN, va="center")
ax.plot([0.62, 5.3], [2.92, 2.9], color=ORANGE, lw=1.8, alpha=0.85)
# --- left: Santa Catarina with the Serrana grasslands and fires
lon0, lat0, sx = -53.9, -29.45, 0.40
def mp(c):
    c = np.asarray(c)
    return np.c_[0.58 + (c[:, 0] - lon0) * sx, 0.30 + (c[:, 1] - lat0) * sx * 1.13]
for ring in G["state"][:1]:
    ax.add_patch(Polygon(mp(ring), closed=True, facecolor="#eef3e4", edgecolor=PEN, lw=1.4, zorder=3))
for ring in G["serrana"][:1]:
    ax.add_patch(Polygon(mp(ring), closed=True, facecolor="#f6dfa8", edgecolor="#8a6d1f", lw=1.0, hatch="///",
                         zorder=4, alpha=0.95))
def flame(x, y, s=0.12):
    t = np.linspace(0, 1, 30)
    left = np.c_[x - s * 0.38 * np.sin(np.pi * t) * (1 - 0.6 * t), y + s * t * 1.45]
    right = np.c_[x + s * 0.38 * np.sin(np.pi * t) * (1 - 0.6 * t), y + s * t * 1.45][::-1]
    ax.add_patch(Polygon(np.r_[left, right], closed=True, facecolor=ORANGE, edgecolor=RED, lw=0.9, zorder=6))
    for k in range(2):                       # wisps of smoke above the flame
        tt = np.linspace(0, 1, 25)
        ax.plot(x + 0.02 * k + 0.05 * np.sin(7 * tt + k), y + s * 1.6 + 0.22 * tt, color="#9a9a9a", lw=0.9,
                alpha=0.75, zorder=6)
for (lo, la) in [(-50.3, -27.75), (-49.9, -28.25), (-50.75, -27.95), (-49.55, -27.95), (-51.6, -26.9)]:
    x, y = mp([[lo, la]])[0]
    flame(x, y, 0.12 if lo > -51 else 0.09)
ax.text(0.62, 2.48, "Santa Catarina", fontsize=14.5, color=PEN)
ax.text(0.62, 2.22, "FINN, 2012–2025", fontsize=11.5, color="#555555")
xs, ys = mp([[-50.9, -28.15]])[0]
ax.annotate("highland\ngrasslands", xy=(xs, ys), xytext=(0.62, 0.62), fontsize=11.5, color="#7a5c10",
            arrowprops=dict(arrowstyle="->", color="#7a5c10", lw=1.1, connectionstyle="arc3,rad=0.25"), zorder=8)
# satellite doodle
sx0, sy0 = 2.62, 2.42
ax.add_patch(Rectangle((sx0, sy0), 0.16, 0.11, facecolor="#dfe6ee", edgecolor=PEN, lw=1, zorder=8))
for dx in (-0.2, 0.16):
    ax.add_patch(Rectangle((sx0 + dx, sy0 + 0.02), 0.2, 0.07, facecolor="#9bb7d4", edgecolor=PEN, lw=0.8, zorder=8))
ax.plot([sx0 + 0.05, 1.5], [sy0 - 0.02, 1.62], color=BLUE, lw=1.0, ls=(0, (3, 3)), zorder=8)
ax.plot([sx0 + 0.11, 2.0], [sy0 - 0.02, 1.3], color=BLUE, lw=1.0, ls=(0, (3, 3)), zorder=8)
ax.text(sx0 + 0.08, sy0 + 0.2, "MODIS + VIIRS", fontsize=10.5, color=BLUE, ha="center")
# --- right: hand-drawn log ruler of the factors
X0, X1 = 3.3, 5.85
def fx(v):
    return X0 + (X1 - X0) * np.log10(v) / np.log10(40)
yA = 0.55
ax.annotate("", xy=(X1 + 0.15, yA), xytext=(X0 - 0.08, yA), arrowprops=dict(arrowstyle="->", lw=1.5, color=PEN))
for v, lab in [(1, "×1"), (3, "×3"), (10, "×10"), (30, "×30")]:
    ax.plot([fx(v), fx(v)], [yA - 0.06, yA + 0.06], color=PEN, lw=1.2)
    ax.text(fx(v), yA - 0.28, lab, ha="center", fontsize=11.5, color=PEN)
ax.text(X1 + 0.2, yA - 0.05, "CO$_2$", fontsize=11.5, color=PEN, va="center")
with plt.rc_context({"path.sketch": (0.6, 150, 1.2)}):
    ax.add_patch(Rectangle((fx(1), 0.68), fx(2.9) - fx(1), 1.95, facecolor="#fff176", edgecolor="none", alpha=0.8, zorder=2))
ax.text(fx(1.04), 2.42, "years: 2.9×", fontsize=13, color="#6b5d00", zorder=9)
rows = [("+ VIIRS: 1.4–1.6×", 1.40, 1.56, 2.03, BLUE),
        ("tropical forest: 2.4–2.7×", 2.42, 2.74, 1.66, "#2e7d32"),
        ("FINN v1.5: 2.8×", 2.8, 2.8, 1.29, "#6a1b9a")]
for lab, lo, hi, y, c in rows:
    if hi > lo:
        ax.plot([fx(lo), fx(hi)], [y, y], color=c, lw=5, solid_capstyle="round", zorder=9)
    else:
        ax.plot([fx(lo)], [y], "o", ms=8.5, color=c, zorder=9)
    ax.text(fx(hi) + 0.13, y - 0.07, lab, fontsize=12, color=c, zorder=9)
ax.plot([fx(17.2), fx(34.4)], [0.92, 0.92], color=RED, lw=1.3, ls=(0, (2, 2)), zorder=8)
ax.plot([fx(17.2), fx(34.4)], [0.92, 0.92], "o", ms=8.5, color=RED, zorder=9)
ax.text(fx(34.4) + 0.08, 1.02, "burned area: 17–34×", fontsize=12, color=RED, ha="right", zorder=9)
for v in (17.2, 34.4):
    ax.plot([fx(v), fx(v)], [0.62, 0.85], color=RED, lw=0.9, ls=(0, (1.5, 2)), zorder=8)
fig.savefig(OUT, dpi=300, facecolor=fig.get_facecolor(), transparent=not PAPER)
print("saved", OUT)
