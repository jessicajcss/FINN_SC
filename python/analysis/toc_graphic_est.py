#!/usr/bin/env python3
"""toc_graphic_est - TOC graphic of the ES&T manuscript (3.25 x 1.75 in): the factor by which each choice changes the
CO2 of this inventory, against the 2.9-fold range between years. The model version shows the range of the nine years
with both versions (2012-2020, a32). The area term comes from the Sentinel-2 check in the cells with FINN area and
their neighbors (FINN area divided by 1.76; 1.41 to 2.29 with the other label sets of Table S32c).

The first block prepares the values that the graphic shares with Figure 8 and lays that figure out without saving it;
Figure 8 is drawn and saved by figures_est.py.
Output: results/figures/EST_TOC_graphic.png.
Inputs: sensitivity_factors.csv, forest_class_scenario_annual.csv, finn15_v25_ratio_by_year.csv (results/tables), the
archived records (load_records) and C_label_sets_ratio.csv (notebooks/validation/partC_results/reteste_B/results).
Usage: python toc_graphic_est.py   or   python toc_graphic_est.py --flat DIR --out DIR"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.lines import Line2D                               # noqa: E402
from matplotlib.ticker import FixedLocator, NullLocator           # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--flat", default=None)
ap.add_argument("--out", default=None)
args = ap.parse_args()
if args.flat:
    IN, FIG = Path(args.flat), Path(args.out); FIG.mkdir(parents=True, exist_ok=True)
    REC = pd.read_csv(IN / "finn_sc_records_2003_2025.csv.gz", usecols=["year", "sensor", "version", "CO2"])
    CRES = IN / "C_label_sets_ratio.csv"
else:
    from _setup import TAB as IN, FIG, load_records
    REC = load_records()
    CRES = Path(__file__).resolve().parents[2] / "notebooks/validation/partC_results/reteste_B/results" / \
        "C_label_sets_ratio.csv"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 8, "savefig.dpi": 400,
                     "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
PROV = (2024, 2025)

# ---------------------------------------------------------------- values
F = pd.read_csv(IN / "sensitivity_factors.csv"); FC = pd.read_csv(IN / "forest_class_scenario_annual.csv")
F = pd.concat([F, pd.DataFrame({"item": "forest_class", "year": FC.year, "value": FC.scenario_vs_reported})])
VR = pd.read_csv(IN / "finn15_v25_ratio_by_year.csv")          # FINN v1.5 over FINN v2.5, 2012-2020 (a32)
m25 = REC[(REC.year == 2020) & (REC.sensor == "MODIS") & (REC.version == "v2.5")].CO2.sum()
assert abs(VR.set_index("year").CO2_v25_modis_t[2020] - m25) < 1e-6 * m25
F = F[~F.item.isin(["finn_v15", "finn_v15_modis"])]
F = pd.concat([F, pd.DataFrame({"item": "finn_v15_modis", "year": VR.year, "value": VR.ratio_all_over_v25_modis}),
               pd.DataFrame({"item": "finn_v15", "year": VR.year, "value": VR.ratio_all_over_v25_modis_viirs})])
ver = F[F.item == "finn_v15_modis"].value
CR = pd.read_csv(CRES).set_index("label_set").finn_over_T    # main group, 2020-2022, one ratio per label set
r_prim = float(CR["final labels (primary)"])
oth = CR.drop("final labels (primary)")
r_lo, r_hi = float(oth.min()), float(oth.max())              # 9 counted as burned; A alone
assert ("%.2f %.2f %.2f" % (r_prim, r_lo, r_hi)) == "1.76 1.41 2.29" and oth.idxmax() == "1. A alone"
s2 = {"primary": 1 / r_prim, "lowest ratio": 1 / r_lo, "A alone": 1 / r_hi}
iv = F[F.item == "interannual"].value; span = iv.max() / iv.min()
BLUE, SCEN, GREY = "#2a78d6", "#b35806", "#7a7a7a"

# ---------------------------------------------------------------- Figure 8
rows = [("interannual", "Interannual variability\n(annual CO$_2$ / 2012–2025 mean)", GREY),
        ("modis_only", "MODIS only instead of MODIS+VIIRS\n(2012–2023)", BLUE),
        ("finn_v15_modis", "FINN v1.5 instead of v2.5,\nboth MODIS (2012–2020)", BLUE),
        ("finn_v15", "FINN v1.5 (MODIS) instead of\nv2.5 MODIS+VIIRS (2012–2020)", BLUE),
        ("forest_class", "Scenario: tropical forest class\n(FINN v2.5 parameters, 2012–2025)", SCEN),
        ("sentinel2", "Scenario: FINN area / 1.76, from the\nSentinel-2 check (2020–2022 cells)", SCEN),
        ("mapbiomas_area", "Scenario: MapBiomas Fire area\ninstead of FINN area (2012–2024)", SCEN),
        ("mcd64a1_area", "Scenario: MCD64A1 area\ninstead of FINN area (2012–2024)", SCEN)]
n = len(rows); ticks = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 3]
fig, ax = plt.subplots(figsize=(6.3, 3.95))
fig.subplots_adjust(left=0.355, right=0.865, top=0.935, bottom=0.18)
ax.axvspan(1 / span, span, color="#ececec", zorder=0, lw=0)
ax.plot([1.0, 1.0], [-0.6, n - 0.55], color="0.1", lw=0.9, zorder=1)      # stops below the label of the band
for k, (it, lab, col) in enumerate(rows):
    y = n - 1 - k
    if it == "sentinel2":
        lo, hi = min(s2.values()), max(s2.values())
        ax.plot([lo, hi], [y, y], color=col, lw=2.0, solid_capstyle="round", zorder=2)
        ax.scatter([s2["lowest ratio"], s2["A alone"]], [y, y], s=14, marker="D", color="white", edgecolor=col, lw=0.8,
                   zorder=3)
        ax.scatter([s2["primary"]], [y], s=30, color=col, zorder=4)
        txt = f"{lo:.2f}–{hi:.2f}"
    else:
        d = F[F.item == it]; x = d.value.values; yrs = d.year.values
        if len(x) > 1:
            ax.plot([x.min(), x.max()], [y, y], color=col, lw=2.0, solid_capstyle="round", zorder=2)
            pv = np.isin(yrs, PROV)
            ax.scatter(x[~pv], np.full((~pv).sum(), y), s=10, color="white", edgecolor=col, lw=0.8, zorder=3)
            if pv.any():
                ax.scatter(x[pv], np.full(pv.sum(), y), s=14, marker="s", color="white", edgecolor=col, lw=0.8, zorder=3)
            ax.scatter([np.median(x)], [y], s=30, color=col, zorder=4)
            txt = f"{x.min():.3f}–{x.max():.3f}" if x.max() < 0.1 else f"{x.min():.2f}–{x.max():.2f}"
        else:
            ax.scatter(x, [y], s=30, color=col, zorder=4); txt = f"{x[0]:.2f}"
    ax.text(4.4, y, txt, va="center", ha="left", color="0.15", fontsize=7)
ax.set_yticks(range(n)); ax.set_yticklabels([r[1] for r in rows][::-1], fontsize=7)
ax.set_xscale("log"); ax.set_xlim(0.01, 4.0)
ax.xaxis.set_major_locator(FixedLocator(ticks)); ax.xaxis.set_minor_locator(NullLocator())
ax.set_xticklabels([f"{t:g}" for t in ticks], fontsize=7)
ax.set_xlabel("CO$_2$ relative to this inventory (log scale)", fontsize=7.5)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.text(1.0, n - 0.45, "2.88-fold range\nbetween years", ha="center", va="bottom", color="0.3", fontsize=7)
ax.text(4.4, n - 0.45, "range", ha="left", va="bottom", color="0.3", fontsize=7, fontweight="bold")
leg = [Line2D([], [], marker="o", ls="", mfc="white", mec="0.3", ms=4, label="year"),
       Line2D([], [], marker="s", ls="", mfc="white", mec="0.3", ms=4, label="2024–2025, provisional"),
       Line2D([], [], marker="D", ls="", mfc="white", mec="0.3", ms=3.5, label="other Sentinel-2 labels"),
       Line2D([], [], marker="o", ls="", color="0.3", ms=5, label="median or main estimate")]
ax.legend(handles=leg, loc="upper left", bbox_to_anchor=(-0.50, -0.13), ncol=4, frameon=False, fontsize=7,
          handletextpad=0.3, columnspacing=1.0)
ax.set_ylim(-0.6, n + 0.1)
plt.close(fig)                                                    # Figure 8 is saved by figures_est.py

# ---------------------------------------------------------------- TOC graphic
vi = F[F.item == "modis_only"]
vi = vi[vi.year.between(2012, 2021)].value
add_viirs = (1 / vi.max(), 1 / vi.min())                       # MODIS+VIIRS / MODIS, 2012-2021
fo = F[F.item == "forest_class"].value
toc = [("Between years\n(max/min CO$_2$, 2012–2025)", (span, span), "×2.9", "#6b6b6b"),
       ("Adding VIIRS to MODIS\n(2012–2021)", add_viirs, "×1.4–1.6", "#08519c"),
       ("FINN v1.5 instead of v2.5\n(2012–2020, MODIS)", (ver.min(), ver.max()), "×1.2–3.1", "#e6550d"),
       ("Tropical forest class\n(2012–2025)", (fo.min(), fo.max()), "×2.4–2.7", "#31a354"),
       ("Area term from Sentinel-2\n(FINN cells and neighbors)", (s2["primary"], s2["primary"]), "÷1.76 (1.41–2.29)",
        "#a63603")]
assert ["%.2f" % add_viirs[0], "%.2f" % add_viirs[1], "%.2f" % ver.min(), "%.2f" % ver.max(), "%.2f" % fo.min(), "%.2f" % fo.max()] == \
    ["1.40", "1.56", "1.24", "3.05", "2.42", "2.74"], (add_viirs, ver.min(), ver.max(), fo.min(), fo.max())
fig, ax = plt.subplots(figsize=(3.25, 1.75))
fig.subplots_adjust(left=0.385, right=0.98, top=0.86, bottom=0.2)
fig.text(0.02, 0.965, "FINN CO$_2$ emissions, Santa Catarina (Brazil): choices vs. years", fontsize=6.2,
         fontweight="bold", va="top")
m = len(toc)
for k, (lab, (a, b), txt, col) in enumerate(toc):
    y = m - 1 - k
    lo_, hi_ = (1, a) if a >= 1 else (a, 1)
    ax.barh(y, hi_ - lo_, left=lo_, height=0.62, color=col, lw=0)
    if b > a:
        ax.barh(y, b - a, left=a, height=0.62, color=col, alpha=0.35, lw=0)
    if a < 1:                                                 # Sentinel-2 row: other label sets as a whisker
        ax.plot([s2["A alone"], s2["lowest ratio"]], [y, y], color="0.15", lw=0.7, zorder=3)
        for xv in (s2["A alone"], s2["lowest ratio"]):
            ax.plot([xv, xv], [y - 0.17, y + 0.17], color="0.15", lw=0.7, zorder=3)
        ax.text(1.27, y, txt, va="center", ha="left", fontsize=5.6, fontweight="bold", color="0.13")
    else:
        ax.text(max(a, b) * 1.07, y, txt, va="center", ha="left", fontsize=5.6, fontweight="bold", color="0.13")
ax.axvline(1, color="0.1", lw=0.7)
ax.set_xscale("log"); ax.set_xlim(0.35, 9)
tk = [0.5, 1, 2, 3, 5]
ax.xaxis.set_major_locator(FixedLocator(tk)); ax.xaxis.set_minor_locator(NullLocator())
ax.set_xticklabels([f"{t:g}" for t in tk], fontsize=5.2)
ax.set_xlabel("Change in CO$_2$ (factor, log scale; 1 = no change)", fontsize=5.4, labelpad=1.5)
ax.set_yticks(range(m)); ax.set_yticklabels([t[0] for t in toc][::-1], fontsize=5.2, linespacing=1.0)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0, pad=2); ax.tick_params(axis="x", length=2, pad=1)
ax.set_ylim(-0.55, m - 0.45)
fig.savefig(FIG / "EST_TOC_graphic.png", dpi=600); plt.close(fig)
print(f"interannual max/min {span:.3f}; FINN v1.5 / v2.5 MODIS {ver.min():.3f}-{ver.max():.3f} (2020: {ver.iloc[-1]:.3f}); Sentinel-2 anchors "
      f"{s2['A alone']:.3f} {s2['primary']:.3f} {s2['lowest ratio']:.3f}; VIIRS {add_viirs[0]:.3f}-{add_viirs[1]:.3f}")
