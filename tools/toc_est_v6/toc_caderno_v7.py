"""TOC graphic, notebook-sketch style, version 7 (ES&T, 7 Dec 2026): version 6 with the ratio-panel heading
right-aligned and set lower, away from the orange rule. Version 6: layout of version 5 rearranged at the authors'
request (maps moved up, burned area of 2025 below them; title "Open burning emission inventory", with "method choices
vs. year-to-year change" as the heading of the ratio panel) and set in Inter (FONT). Version 5 added study-area facts: location in southern Brazil (inset of the Brazilian states, South region and Santa Catarina; IBGE BR_UF_2024,
FINN_SC data/external/ibge_br_uf_2024_simplified.geojson), State area (95,730.685 km2 summed from the AREA_KM2 field of
the IBGE 2024 municipal mesh; "about 95,700 km2" in the manuscript) and the burned area of 2025: 161 km2 mapped by
MapBiomas Fire, Collection 5 (RAF 2025; manuscript ref. 49), and 2,242 km2 in FINN v2.5.1 (sum of daily areas,
MODIS+VIIRS; manuscript Table 1). "FINN, 2012-2025" moved to the title line.
Horizontal 3.25 x 1.75 in (drawn at 6.5 x 3.5 in, 300 dpi = 1950 x 1050 px; saved at 600 dpi).
Values (manuscript abstract and Results): CO2 range between years 6.63 / 2.30 Mt = 2.9 (2012-2025, MODIS+VIIRS);
MODIS+VIIRS / MODIS CO2 1.40-1.56 (2012-2021); CO2 with the tropical / temperate forest class 2.42-2.74 (2012-2025);
FINN v1.5 / v2.5 CO2 for nearly the same 2020 MODIS detections 12.88 / 4.56 Mt = 2.8; FINN area / mapped burned area,
medians 17.2 (MapBiomas Fire, Landsat) and 34.4 (MCD64A1, MODIS), 2012-2024. State outline: IBGE 2024 municipal mesh.
Usage: python toc_caderno_v7.py OUT.png <outline.json | gee/SC_municipios_2024_simplified.gpkg> <br_inset.json | data/external/ibge_br_uf_2024_simplified.geojson> [--paper]
(default: transparent background; --paper: ruled notebook paper)."""
import json, os, sys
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
if sys.argv[3].endswith(".geojson"):   # data/external/ibge_br_uf_2024_simplified.geojson of the FINN_SC repository
    import geopandas as gpd
    u = gpd.read_file(sys.argv[3]).to_crs(4326)
    def _r(geom, n, tol):
        g = geom.simplify(tol)
        polys = [g] if g.geom_type == "Polygon" else sorted(g.geoms, key=lambda p: -p.area)
        return [list(map(list, p.exterior.coords)) for p in polys[:n]]
    BR = {"brazil": _r(u.dissolve().geometry.iloc[0], 3, 0.08),
          "south": _r(u[u.SIGLA_UF.isin(["PR", "SC", "RS"])].dissolve().geometry.iloc[0], 3, 0.05),
          "sc_inset": _r(u[u.SIGLA_UF == "SC"].geometry.iloc[0], 2, 0.03),
          "uf_lines": [r for g in u.geometry for r in _r(g, 1, 0.08)]}
else:                                   # the same rings exported to JSON
    BR = json.load(open(sys.argv[3]))
PAPER = "--paper" in sys.argv
FONT = "Inter"
plt.xkcd(scale=0.6, length=150, randomness=1.2)
for f in fm.findSystemFonts():
    if os.path.basename(f).startswith(FONT.replace(" ", "")):
        fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": FONT, "path.effects": [], "axes.unicode_minus": False,
                     "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.it": FONT + ":italic",
                     "mathtext.bf": FONT + ":bold"})
PEN, GREY, BLUE, RED, ORANGE = "#2b2b2b", "#555555", "#2f5d8a", "#c0392b", "#e67e22"
fig = plt.figure(figsize=(6.5, 3.5), dpi=300)
fig.patch.set_facecolor("#fbf7ec" if PAPER else "none")
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 6.5); ax.set_ylim(0, 3.5); ax.axis("off")
if PAPER:
    with plt.rc_context({"path.sketch": None}):
        for y in np.arange(0.18, 3.5, 0.215):
            ax.plot([0, 6.5], [y, y], color="#c9dcec", lw=0.6, zorder=0)
        ax.plot([0.30, 0.30], [0, 3.5], color="#e9a3a3", lw=0.9, zorder=0)
ax.text(0.35, 3.24, "Open burning emission inventory", fontsize=16, color=PEN, va="center")
ax.plot([0.35, 6.15], [3.04, 3.02], color=ORANGE, lw=1.8, alpha=0.85)
ax.text(6.15, 3.21, "FINN, 2012–2025", fontsize=10.5, color=GREY, ha="right", va="center")
ax.text(6.15, 2.79, "method choices vs. year-to-year change", fontsize=11, color=PEN, ha="right", va="baseline")
# --- left: Santa Catarina, Serrana grasslands and fires
lon0, lat0, sx, DY = -53.9, -29.45, 0.34, 0.55   # DY: maps moved up (version 6)
def mp(c):
    c = np.asarray(c)
    return np.c_[0.30 + (c[:, 0] - lon0) * sx, 0.30 + DY + (c[:, 1] - lat0) * sx * 1.13]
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
ax.text(0.35, 2.58, "Santa Catarina", fontsize=13, color=PEN)
ax.text(0.35, 2.38, "southern Brazil, 95,700 km$^2$", fontsize=9, color=GREY)
ax.text(0.35, 0.66, "burned area in 2025:", fontsize=9, color=RED)
ax.text(0.35, 0.47, "161 km$^2$ mapped", fontsize=9, color=GREY)
ax.text(0.35, 0.28, "2,242 km$^2$ in FINN", fontsize=9, color=GREY)
xs, ys = mp([[-50.6, -28.2]])[0]
ax.annotate("highland\ngrasslands", xy=(xs, ys), xytext=(1.78, 0.30), fontsize=10, color="#7a5c10",
            arrowprops=dict(arrowstyle="->", color="#7a5c10", lw=1.1, connectionstyle="arc3,rad=0.15"), zorder=8)
# inset: Brazil (states), South region and Santa Catarina
BX0, BY0, BW = 0.30, 0.92, 0.70
def mb(c):
    c = np.asarray(c)
    return np.c_[BX0 + (c[:, 0] + 74.2) * BW / 45.6, BY0 + (c[:, 1] + 34.0) * BW / 45.6 * 1.04]
with plt.rc_context({"path.sketch": (0.25, 60, 1.0)}):
    for r in BR["brazil"]:
        ax.add_patch(Polygon(mb(r), closed=True, facecolor="#f4f1e6", edgecolor=PEN, lw=0.8, zorder=3))
    for r in BR["uf_lines"]:
        ax.add_patch(Polygon(mb(r), closed=True, facecolor="none", edgecolor="#b8b2a0", lw=0.35, zorder=3))
    for r in BR["south"]:
        ax.add_patch(Polygon(mb(r), closed=True, facecolor="#dfe9cf", edgecolor="#6b7d4f", lw=0.6, zorder=4))
    for r in BR["sc_inset"]:
        ax.add_patch(Polygon(mb(r), closed=True, facecolor=RED, edgecolor=RED, lw=0.8, zorder=5))
ax.text(BX0 + 0.50, BY0 + 0.02, "Brazil", fontsize=7.5, color="#6f6f6f", ha="left", zorder=6)
sx0, sy0 = 2.40, 2.45
ax.add_patch(Rectangle((sx0, sy0), 0.14, 0.10, facecolor="#dfe6ee", edgecolor=PEN, lw=1, zorder=8))
for dx in (-0.18, 0.14):
    ax.add_patch(Rectangle((sx0 + dx, sy0 + 0.02), 0.18, 0.06, facecolor="#9bb7d4", edgecolor=PEN, lw=0.8, zorder=8))
ax.plot([sx0 + 0.04, 1.25], [sy0 - 0.02, 1.45 + DY], color=BLUE, lw=1.0, ls=(0, (3, 3)), zorder=8)
ax.plot([sx0 + 0.10, 1.62], [sy0 - 0.02, 1.15 + DY], color=BLUE, lw=1.0, ls=(0, (3, 3)), zorder=8)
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
    ax.add_patch(Rectangle((fx(1), 0.62), fx(2.88) - fx(1), 2.10, facecolor="#fff176", edgecolor="none", alpha=0.8, zorder=2))
def label(x, y, main, sub, c, ha="left"):
    ax.text(x, y, main, fontsize=12, color=c, ha=ha, zorder=9)
    ax.text(x, y - 0.16, sub, fontsize=7.5, color="#6f6f6f", ha=ha, zorder=9)
label(fx(1.03), 2.55, "years: 2.9×", "CO$_2$: highest ÷ lowest year", "#6b5d00")
rows = [("+ VIIRS: 1.4–1.6×", "CO$_2$: with ÷ without VIIRS", 1.40, 1.56, 2.18, BLUE),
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
