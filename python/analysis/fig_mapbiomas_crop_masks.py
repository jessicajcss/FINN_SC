#!/usr/bin/env python3
"""Figure: where MapBiomas Fire Collection 4 maps burned soybean and other temporary crops in Santa Catarina, and the FINN
area on these crops (Supporting Information of the ES&T manuscript: Section S3, Table S3d and Figure S1).

(a) municipalities by the 2012-2023 burned area that MapBiomas Fire mapped on soybean and other temporary crops (MapBiomas
    Collection 9 class of the same year; gee/mapbiomas_fire_c4_mask_check.ipynb, run on 2026-12-08), with the municipalities
    without any such pixel split by how much there was to compare (>= 20 km2 of these crops in 2019 and >= 1 km2 burned);
(b) MapBiomas Fire burned area per year and (c) FINN area per year, on the same scale, and (d, e) the share of each year (MODIS+VIIRS, all records; record coordinates on the 2019
    MapBiomas map, Collection 10), both stacked in the same three parts for a direct comparison: soybean and other temporary
    crops in the municipalities without burned crop pixels (zero in MapBiomas by definition), the same crops in the other
    municipalities, and every other class (2024 MapBiomas crops crossed with the 2023 map and not split by municipality).
Inputs: data/external/mapbiomas_fire_c4_SC_municipal_crop_burned_2012_2023.csv, results/tables/mapbiomas_crop_masks_by_year.csv
(a24 block B), gee/SC_municipios_2024_simplified.gpkg. Output: results/figures/EST_FigS1_mapbiomas_crop_masks.png.

The keys are organised by kind of feature and each has a title; the hatched bar of 2024 has its own row in the key
under the panels. The map of panel (a) is 4.5 in wide and the figure is 7.0 x 8.6 in.
Colours: one orange and one blue, the blue as a two-step ordinal ramp; every pair was checked for separation under
colour-vision deficiency (orange and light blue have a contrast below 3:1 on white, hence the legend and Table S3d)."""
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from _setup import ROOT, TAB, FIG
from finn_sc.cartography import rose_above_bar

INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
FOUND, NONE_STRONG, NONE_WEAK = "#f47230", "#257de0", "#84b9f3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": AXIS, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK})

mun = gpd.read_file(ROOT / "gee" / "SC_municipios_2024_simplified.gpkg").to_crs(4326)
mun["CD_MUN"] = mun.CD_MUN.astype("int64")
M = pd.read_csv(ROOT / "data" / "external" / "mapbiomas_fire_c4_SC_municipal_crop_burned_2012_2023.csv")
mun = mun.merge(M[["CD_MUN", "burned_km2", "crop_burned_km2", "crop_area_2019_km2"]], on="CD_MUN", how="left")
assert mun.burned_km2.notna().all() and len(mun) == 295
found = mun.crop_burned_km2 > 0
strong = ~found & (mun.crop_area_2019_km2 >= 20) & (mun.burned_km2 >= 1)
mun["cat"] = np.where(found, "found", np.where(strong, "none_strong", "none_weak"))
n = mun.cat.value_counts()
Y = pd.read_csv(TAB / "mapbiomas_crop_masks_by_year.csv")

fig = plt.figure(figsize=(7.0, 8.6))
gs = fig.add_gridspec(3, 2, height_ratios=[2.03, 1.0, 0.84], hspace=0.27, wspace=0.12, left=0.085, right=0.99, top=0.972,
                      bottom=0.172)
ax = fig.add_subplot(gs[0, :])
for k, c in (("found", FOUND), ("none_strong", NONE_STRONG), ("none_weak", NONE_WEAK)):
    mun[mun.cat == k].plot(ax=ax, color=c, edgecolor="white", linewidth=0.25)
meso = mun.dissolve("mesorregiao")
meso.boundary.plot(ax=ax, color="#3d3d3d", linewidth=0.7)
LBL = {"Oeste Catarinense": (-52.35, -26.95), "Serrana": (-50.25, -27.95), "Norte Catarinense": (-49.75, -26.18),
       "Vale do Itajaí": (-49.35, -27.05), "Grande Florianópolis": (-48.95, -27.62), "Sul Catarinense": (-49.55, -28.6)}
for k, (x, y) in LBL.items():
    ax.text(x, y, k, fontsize=7.5, color=INK, ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75))
ax.set_xlim(-54.0, -47.9); ax.set_ylim(-29.55, -25.85); ax.set_aspect(1 / np.cos(np.radians(27.7)))
ax.set_axis_off()
# scale bar (100 km at 29.3 S) and north rose, bottom right
lat_sb, x1 = -29.35, -48.25
dlon = 100 / (111.32 * np.cos(np.radians(lat_sb)))
for i, fc in enumerate(("#3d3d3d", "white")):
    ax.add_patch(plt.Rectangle((x1 - dlon + i * dlon / 2, lat_sb), dlon / 2, 0.035, fc=fc, ec="#3d3d3d", lw=0.6, zorder=7))
for xx, t in ((x1 - dlon, "0"), (x1 - dlon / 2, "50"), (x1, "100 km")):
    ax.text(xx, lat_sb - 0.04, t, fontsize=7, ha="center", va="top", color=INK)
rose_above_bar(ax, x1, lat_sb + 0.035, 7, size=14, align="right")
hs = [Patch(fc=FOUND, ec="none", label=f"Found ({n.get('found', 0)} municipalities)"),
      Patch(fc=NONE_STRONG, ec="none", label=f"None, with ≥ 20 km² of these crops\nand ≥ 1 km² burned ({n.get('none_strong', 0)})"),
      Patch(fc=NONE_WEAK, ec="none", label=f"None, fewer crops or burns ({n.get('none_weak', 0)})")]
ax.legend(handles=hs, title="Burned pixels on soybean\nor other temporary crops\n(MapBiomas Fire\nCollection 4, 2012–2023)",
          loc="lower left", bbox_to_anchor=(-0.01, -0.01), frameon=False, fontsize=7,
          title_fontproperties={"size": 7, "weight": "bold"}, handlelength=1.2, handleheight=0.9, labelspacing=0.3,
          alignment="left")
ax.set_title("a) Burned crop pixels mapped by MapBiomas Fire, by municipality", loc="left", fontsize=8.5, pad=2)

def bars(ax):
    ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.set_xticks(Y.year[::2]); ax.tick_params(length=2)
    ax.set_xlim(2011.4, 2024.6)

OTHER = "#bdbdbd"                                           # neutral: every other class
w = 0.7
p23 = Y.year <= 2023
mb_crop = Y.mapbiomas_crop_burned_km2
PARTS = {"MapBiomas": (mb_crop * 0, mb_crop, Y.mapbiomas_burned_km2 - mb_crop),
         "FINN": (Y.finn_crop_area_zero_mun_km2, Y.finn_crop_area_other_mun_km2,
                  Y.finn_area_km2 - Y.finn_crop_area_zero_mun_km2 - Y.finn_crop_area_other_mun_km2)}

def stacked(ax, parts, scale=1.0, hatch_last=False):
    """same three parts, bottom to top, in every panel: crops in the 210 municipalities without burned crop pixels,
    crops in the 85 others, every other class"""
    z, o, r = (x * scale for x in parts)
    ax.bar(Y.year, z, width=w, color=NONE_STRONG, edgecolor="white", linewidth=0.5)
    b2 = ax.bar(Y.year, o, bottom=z, width=w, color=FOUND, edgecolor="white", linewidth=0.5)
    ax.bar(Y.year, r, bottom=z + o, width=w, color=OTHER, edgecolor="white", linewidth=0.5)
    if hatch_last:
        b2[-1].set_hatch("////"); b2[-1].set_facecolor("white"); b2[-1].set_edgecolor(FOUND)

ymax = max((sum(PARTS[k])).max() for k in PARTS) * 1.08
for col, (k, title) in enumerate((("MapBiomas", "b) MapBiomas Fire, burned area"), ("FINN", "c) FINN, area"))):
    axk = fig.add_subplot(gs[1, col]); bars(axk)
    stacked(axk, PARTS[k], hatch_last=(k == "MapBiomas"))
    axk.set_ylim(0, ymax); axk.set_title(title, loc="left", fontsize=8.5, pad=2)
    if col == 0:
        axk.set_ylabel("km²")
        axk.text(0.02, 0.97, "same scale in b and c", transform=axk.transAxes, ha="left", va="top", fontsize=6.8,
                 color=MUTED)
    else:
        axk.tick_params(labelleft=False)
for col, (k, title) in enumerate((("MapBiomas", "d) MapBiomas Fire, share of each year"), ("FINN", "e) FINN, share of each year"))):
    axk = fig.add_subplot(gs[2, col]); bars(axk)
    tot = sum(PARTS[k])
    stacked(axk, PARTS[k], scale=100 / tot, hatch_last=(k == "MapBiomas"))
    axk.set_ylim(0, 100); axk.set_yticks([0, 25, 50, 75, 100]); axk.set_title(title, loc="left", fontsize=8.5, pad=2)
    z, o, _ = PARTS[k]
    sz, so = 100 * z[p23].sum() / tot[p23].sum(), 100 * o[p23].sum() / tot[p23].sum()
    note = (f"crops, 2012–2023: {sz + so:.1f}%\n(all in the 85 municipalities)" if k == "MapBiomas" else
            f"crops, 2012–2023: {sz + so:.1f}%\n({sz:.1f}% in the 210 municipalities, {so:.1f}% in the 85)")
    axk.text(0.02, 0.96, note, transform=axk.transAxes, ha="left", va="top", fontsize=6.8, color=INK,
             bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    if col == 0:
        axk.set_ylabel("% of the annual area")
    else:
        axk.tick_params(labelleft=False)
fig.legend(handles=[Patch(fc=NONE_STRONG, label=f"soybean and other temporary crops, {(~found).sum()} municipalities "
                                                 "without burned crop pixels (zero in MapBiomas by definition)"),
                    Patch(fc=FOUND, label=f"soybean and other temporary crops, the other {found.sum()} municipalities"),
                    Patch(fc="white", ec=FOUND, hatch="////", label="soybean and other temporary crops of 2024 in MapBiomas Fire "
                                                                    "(2023 land-cover map; not split by municipality)"),
                    Patch(fc=OTHER, label="every other class")],
           title="Land cover class and municipality group (panels b to e)", title_fontproperties={"size": 7, "weight": "bold"},
           alignment="left", loc="lower left", bbox_to_anchor=(0.075, 0.056), ncol=1, frameon=False, fontsize=7,
           handlelength=1.1, handleheight=0.8, labelspacing=0.25)
fig.text(0.07, 0.012, "Crops: soybean and other temporary crops of MapBiomas Collection 9 of the same year (a, b; 2024 with the 2023 map)\n"
         "and of Collection 10, 2019 (c, at the FINN record coordinates). FINN v2.5 and v2.5.1, MODIS+VIIRS, all records.\n"
         "IBGE 2024 municipal mesh; geographic coordinates, SIRGAS 2000.", fontsize=6.3, color=MUTED, va="bottom")
out = FIG / "EST_FigS1_mapbiomas_crop_masks.png"
fig.savefig(out, dpi=300)
print("saved", out, dict(n))
