#!/usr/bin/env python3
"""fig7_log_ratios_v13.py - every methodological choice and the variability between years on one paired, dimensionless
scale (11 Dec 2026): the values of Table S30d of the Supporting Information of the ES&T manuscript and a draft picture.

x = natural logarithm. Between years: ln E_t - mean_t(ln E_t), 2012-2025 (deviation from the geometric mean).
Each alternative m: Delta_m,t = ln(E_m,t / E_ref,t), year by year, E_ref = this inventory (FINN v2.5/v2.5.1 MODIS+VIIRS).
Grey band: +/- 1 SD of ln E_t over 2012-2021 (one model version). Right column: S_m = median_t |Delta_m,t| / SD.
FINN v1.5 exists for 2020 only: filled dot = against FINN v2.5 with the same MODIS detections, open dot = against MODIS+VIIRS.
Inputs: table2_state_emissions_2012_2025.csv, series_state_all_products.csv, sensitivity_factors.csv,
finn15_v25_species_ratios_2020.csv, emission_factor_check.csv, archived records (temperate-forest shares, 2012-2025).
Output: results/figures/Fig07_log_ratios_draft_en.png and results/tables/fig7_log_ratios_values.csv.
Colours: neutral grey for the between-year reference, one blue for the alternatives (their separation was
checked for colour-vision deficiency and for normal vision; the grey is a neutral reference, not a categorical hue)."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from _setup import TAB, FIG, load_records

GREY, BLUE = "#6b6b6b", "#2a78d6"
SP = [("CO2", "CO$_2$"), ("CO", "CO"), ("PM25", "PM$_{2.5}$")]
t2 = pd.read_csv(TAB / "table2_state_emissions_2012_2025.csv").set_index("year")
ser = pd.read_csv(TAB / "series_state_all_products.csv")
ser = ser[ser.version.isin(["v2.5", "v2.5.1"])]
sf = pd.read_csv(TAB / "sensitivity_factors.csv")
spr = pd.read_csv(TAB / "finn15_v25_species_ratios_2020.csv")
EF = pd.read_csv(TAB / "emission_factor_check.csv").set_index(["species", "GENVEG"]).ef_table4
K = {s: 26755.0 / 7400.0 * EF[(s, 3)] / EF[(s, 4)] for s, _ in SP}
rec = load_records("MV")
rec = rec[rec.year.between(2012, 2025)]
tot = rec.groupby("year")[[s for s, _ in SP]].sum()
tf = rec[rec.GENVEG == 4].groupby("year")[[s for s, _ in SP]].sum()
vals = []
for s, _ in SP:
    lnE = np.log(t2.loc[2012:2025, s])
    sd = lnE.loc[2012:2021].std(ddof=1)
    for y, v in (lnE - lnE.mean()).items():
        vals.append(dict(species=s, row="between", year=y, x=v, sd=sd))
    mo = ser[ser.sensor == "MODIS"].set_index("year")[s]; mv = ser[ser.sensor == "MODIS+VIIRS"].set_index("year")[s]
    for y in range(2012, 2024):
        vals.append(dict(species=s, row="modis", year=y, x=np.log(mo[y] / mv[y]), sd=sd))
    for sen, row in (("MODIS", "v15_modis"), ("MODIS+VIIRS", "v15_mv")):
        r = spr[(spr.species == s) & (spr.finn25_sensor == sen)].ratio.iloc[0]
        vals.append(dict(species=s, row=row, year=2020, x=np.log(r), sd=sd))
    for y in range(2012, 2026):
        p = tf.loc[y, s] / tot.loc[y, s]
        vals.append(dict(species=s, row="tropical", year=y, x=np.log(1 + p * (K[s] - 1)), sd=sd))
    for it, row in (("mapbiomas_area", "mb"), ("mcd64a1_area", "mcd")):
        for _, r in sf[sf.item == it].iterrows():
            vals.append(dict(species=s, row=row, year=int(r.year), x=np.log(r.value), sd=sd))
V = pd.DataFrame(vals)
V.to_csv(TAB / "fig7_log_ratios_values.csv", index=False)
chk = V[(V.species == "CO2") & (V.row == "tropical")].set_index("year").x
fca = pd.read_csv(TAB / "forest_class_scenario_annual.csv").set_index("year").scenario_vs_reported
assert np.allclose(np.exp(chk.values), fca.loc[2012:2025].values)

ROWS = [("between", "Variation between years\n(2012–2025, around the geometric mean)"),
        ("modis", "MODIS detections only\n(2012–2023)"),
        ("v15", "FINN v1.5 instead of v2.5\n(2020; filled: same MODIS detections)"),
        ("tropical", "Tropical forest class\n(2012–2025; upper end within FINN)"),
        ("mb", "Area mapped by MapBiomas Fire\n(2012–2024; probable lower end)"),
        ("mcd", "Area mapped by MCD64A1\n(2012–2024; probable lower end)")]
plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})
fig, axs = plt.subplots(1, 3, figsize=(7.0, 3.6), sharey=True, gridspec_kw=dict(wspace=0.08))
xt = np.log([1 / 64, 1 / 16, 1 / 4, 1, 4])
for k, (ax, (s, lab)) in enumerate(zip(axs, SP)):
    v = V[V.species == s]; sd = v.sd.iloc[0]
    ax.axvspan(-sd, sd, color="#ececec", lw=0, zorder=0)
    ax.axvline(0, color="0.15", lw=0.8, zorder=1)
    for i, (row, _) in enumerate(ROWS):
        yv = len(ROWS) - 1 - i
        if row == "v15":
            a = v[v.row == "v15_modis"].x.iloc[0]; b = v[v.row == "v15_mv"].x.iloc[0]
            ax.plot([b, a], [yv, yv], color=BLUE, lw=1.0, zorder=2)
            ax.scatter([a], [yv], s=26, color=BLUE, zorder=4)
            ax.scatter([b], [yv], s=26, facecolor="white", edgecolor=BLUE, lw=1.0, zorder=4)
            sm = abs(a) / sd
        else:
            x = v[v.row == row].x.values; col = GREY if row == "between" else BLUE
            ax.plot([x.min(), x.max()], [yv, yv], color=col, lw=2.0, solid_capstyle="round", zorder=2, alpha=0.55)
            ax.scatter(x, np.full(len(x), yv), s=8, facecolor="white", edgecolor=col, lw=0.7, zorder=3)
            ax.scatter([np.median(x)], [yv], s=26, color=col, zorder=4)
            sm = np.median(np.abs(x)) / sd if row != "between" else None
        if sm is not None:
            ax.text(np.log(30), yv + 0.28, f"S = {sm:.1f}", va="center", ha="right", fontsize=6.2, color="0.2")
    ax.set_xlim(np.log(1 / 90), np.log(32))
    ax.set_xticks(xt); ax.set_xticklabels(["÷64", "÷16", "÷4", "×1", "×4"])
    ax.set_title(lab, fontsize=7.5, loc="left")
    ax.text(0, len(ROWS) - 0.45, "±1 SD", ha="center", va="bottom", fontsize=5.8, color="0.35")
    for sp_ in ("top", "right"):
        ax.spines[sp_].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="0.9", lw=0.4, zorder=0)
axs[0].set_yticks(range(len(ROWS))); axs[0].set_yticklabels([r[1] for r in ROWS][::-1], fontsize=6.2)
axs[1].set_xlabel("Ratio to this inventory, or to the geometric-mean year (natural-log axis)", fontsize=6.8)
fig.text(0.01, 0.01, "Small dots: years; large dot: median. Grey band: ±1 SD of ln annual emissions, 2012–2021 (one model "
         "version).\nS: median |ln ratio| / SD (for FINN v1.5, the filled dot). Draft for the authors.", fontsize=5.6, color="0.3")
fig.subplots_adjust(left=0.30, right=0.985, top=0.92, bottom=0.19)
fig.savefig(FIG / "Fig07_log_ratios_draft_en.png", dpi=400, facecolor="white")
print(V.groupby(["species", "row"]).x.agg(["min", "median", "max"]).round(3).to_string())
print({s: round(V[V.species == s].sd.iloc[0], 3) for s, _ in SP})
