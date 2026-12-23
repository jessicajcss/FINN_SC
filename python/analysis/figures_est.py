#!/usr/bin/env python3
"""figures_est - Figures 2, 3, 4, 5, 6 and 8 of the ES&T manuscript, in one script.

Every text is 8 pt or more, in DejaVu Sans. Outputs, in results/figures unless a folder is given:

  EST_Fig02_annual_series.png          annual series of fire events, area and emissions (four panels)
  EST_Fig03_climate.png                fire events and fire-season climate
  EST_Fig04_maps_2025.png              fire events, kernel density and emissions of 2025
  EST_Fig05_recurrence_landcover.png   recurrence and land cover
  EST_Fig06_area.png                   FINN and MapBiomas areas
  EST_Fig08_choices_log_scale.png      methodological choices on a logarithmic scale

Figure 1 is drawn by tools/study_area_map_est.py, Figure 7 by
notebooks/validation/partC_results/scripts/fig7_partC.py and the TOC graphic by toc_graphic_est.py.

Inputs (read only): results/tables/series_state_all_products.csv, municipal_events_by_year.csv, municipal_<year>.csv,
kde_<year>_grid.csv, recurrence_grid_2km.csv, recurrence_by_landcover.csv, recurrence_robustness.csv,
climate_correlations.csv, mapbiomas_state.csv, sensitivity_factors.csv, forest_class_scenario_annual.csv,
finn15_v25_ratio_by_year.csv; notebooks/validation/partC_results/reteste_B/results/C_label_sets_ratio.csv; the records and
the climate table of config (inputs.records, inputs.climate); the municipal mesh and the mesoregions of config
(inputs.municipalities_shp, municipalities).
Usage: python figures_est.py [out_dir]   (default: results/figures)"""
import math, os, sys
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
from scipy import stats
from scipy.stats import spearmanr
from _setup import CFG, TAB, FIG, path, load_records
from finn_sc import figcheck
from finn_sc.stats import holm, spearman_exact_p

FS = 8                                          # smallest text size, in points, at the size of the figure
RC_BARS = {"font.family": "DejaVu Sans", "font.size": FS, "axes.titlesize": FS, "savefig.dpi": 400,
           "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42}
PROV = (2024, 2025)                             # years from the near-real-time (NRT) files
TITLE_KW = dict(title_fontproperties={"size": FS, "weight": "bold"}, alignment="left")   # every key: bold title, left


def fig2(out=FIG):
    matplotlib.rcdefaults(); plt.rcParams.update(RC_BARS)
    S = pd.read_csv(TAB / "series_state_all_products.csv")
    S = S[~((S.sensor == "MODIS") & (S.version == "v2.5.1"))]
    groups = [("MODIS", "v2.5", "MODIS (2003–2021)", "#9ecae1"), ("MODIS+VIIRS", "v2.5", "MODIS+VIIRS (2012–2021)", "#08519c"),
              ("MODIS+VIIRS", "v2.5.1", "archived files (2022–2023)", "#e6550d")]
    panels = [("events", "a) Fire events", 1), ("area_km2", "b) FINN area (km²)", 1), ("CO2", "c) CO₂ (Mt yr⁻¹)", 1e6),
              ("PM25", "d) PM₂.₅ (kt yr⁻¹)", 1e3)]
    num = lambda v: f"{v:,.0f}".replace("-", "−")  # noqa: E731
    fmt = FuncFormatter(lambda v, _: num(v) if v >= 100 else f"{v:g}")
    years = np.arange(2003, 2026); w = 0.4
    fig, axes = plt.subplots(4, 1, figsize=(6.3, 7.2), sharex=True)
    for ax, (col, title, sc) in zip(axes, panels):
        for sen, ver, lab, colr in groups:
            d = S[(S.sensor == sen) & (S.version == ver)].set_index("year")[col] / sc
            off = -w / 2 if sen == "MODIS" else (w / 2 if ver == "v2.5" else 0)
            wid = w if ver == "v2.5" else 0.6
            fin = d[~d.index.isin(PROV)] if ver == "v2.5.1" else d
            ax.bar(fin.index + off, fin.values, width=wid, color=colr, edgecolor="none")
            if ver == "v2.5.1":
                pv = d[d.index.isin(PROV)]
                ax.bar(pv.index + off, pv.values, width=wid, facecolor="white", edgecolor=colr, hatch="////", lw=0.8)
        ax.set_title(title, loc="left")
        ax.yaxis.set_major_formatter(fmt); ax.grid(axis="y", color="0.9", lw=0.6); ax.set_axisbelow(True)
    # key in two titled groups, by FINN version; within each, by detection source or by kind of file
    h25 = [Patch(color=c, label=l) for _, v, l, c in groups if v == "v2.5"]
    h251 = [Patch(color=c, label=l) for _, v, l, c in groups if v == "v2.5.1"] + [
        Patch(facecolor="white", edgecolor="#e6550d", hatch="////", label="near-real-time files (2024–2025)")]
    axes[-1].set_xticks(years); axes[-1].set_xticklabels(years, rotation=90, fontsize=FS)
    fig.tight_layout(rect=(0, 0.085, 1, 1))
    x0 = axes[-1].get_position().x0                 # the keys start at the left edge of the axes, under the panels
    kw = dict(frameon=False, ncol=1, fontsize=FS, borderaxespad=0, borderpad=0, labelspacing=0.3, handlelength=1.8,
              loc="lower left", **TITLE_KW)
    fig.legend(handles=h25, title="FINN v2.5, archived files", bbox_to_anchor=(x0, 0.004), **kw)
    fig.legend(handles=h251, title="FINN v2.5.1, MODIS+VIIRS", bbox_to_anchor=(x0 + 0.40, 0.004), **kw)
    p = Path(out) / "EST_Fig02_annual_series.png"
    fig.savefig(p, bbox_inches="tight")
    return fig, p


def fig8(out=FIG):
    matplotlib.rcdefaults(); plt.rcParams.update(RC_BARS)
    REC = load_records()[["year", "sensor", "version", "CO2"]]
    CRES = Path(HERE).resolve().parents[1] / "notebooks/validation/partC_results/reteste_B/results" / "C_label_sets_ratio.csv"
    # ---------------------------------------------------------------- values
    F = pd.read_csv(TAB / "sensitivity_factors.csv"); FC = pd.read_csv(TAB / "forest_class_scenario_annual.csv")
    F = pd.concat([F, pd.DataFrame({"item": "forest_class", "year": FC.year, "value": FC.scenario_vs_reported})])
    # FINN v1.5 over FINN v2.5 in each year of 2012-2020 (a32), with MODIS detections in both and against MODIS+VIIRS
    VR = pd.read_csv(TAB / "finn15_v25_ratio_by_year.csv")
    m25 = REC[(REC.year == 2020) & (REC.sensor == "MODIS") & (REC.version == "v2.5")].CO2.sum()
    assert abs(VR.set_index("year").CO2_v25_modis_t[2020] - m25) < 1e-6 * m25
    F = F[~F.item.isin(["finn_v15", "finn_v15_modis"])]
    F = pd.concat([F, pd.DataFrame({"item": "finn_v15_modis", "year": VR.year, "value": VR.ratio_all_over_v25_modis}),
                   pd.DataFrame({"item": "finn_v15", "year": VR.year, "value": VR.ratio_all_over_v25_modis_viirs})])
    CR = pd.read_csv(CRES).set_index("label_set").finn_over_T    # main group, 2020-2022, one ratio per label set
    r_prim = float(CR["final labels (primary)"])
    oth = CR.drop("final labels (primary)")
    r_lo, r_hi = float(oth.min()), float(oth.max())              # 9 counted as burned; A alone
    assert ("%.2f %.2f %.2f" % (r_prim, r_lo, r_hi)) == "1.76 1.41 2.29" and oth.idxmax() == "1. A alone"
    s2 = {"primary": 1 / r_prim, "lowest ratio": 1 / r_lo, "A alone": 1 / r_hi}
    iv = F[F.item == "interannual"].value; span = iv.max() / iv.min()
    assert "%.2f" % span == "2.88"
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
    fig, ax = plt.subplots(figsize=(6.5, 4.75))
    fig.subplots_adjust(left=0.385, right=0.865, top=0.941, bottom=0.262)   # same axes size in inches as v25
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
        ax.text(4.4, y, txt, va="center", ha="left", color="0.15", fontsize=FS)
    ax.set_yticks(range(n)); ax.set_yticklabels([r[1] for r in rows][::-1], fontsize=FS)
    ax.set_xscale("log"); ax.set_xlim(0.01, 4.0)
    ax.xaxis.set_major_locator(FixedLocator(ticks)); ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xticklabels([f"{t:g}" for t in ticks], fontsize=FS)
    ax.set_xlabel("CO$_2$ relative to this inventory (log scale)", fontsize=FS)
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.text(1.0, n - 0.45, "2.88-fold range\nbetween years", ha="center", va="bottom", color="0.3", fontsize=FS)
    ax.text(4.4, n - 0.45, "range", ha="left", va="bottom", color="0.3", fontsize=FS, fontweight="bold")
    # two titled keys under the axis: what the colours stand for, and what the symbols stand for
    kw = dict(frameon=False, fontsize=FS, borderaxespad=0, labelspacing=0.3, **TITLE_KW)
    hcol = [Line2D([], [], marker="o", ls="-", lw=2.0, color=c, ms=5, label=l) for c, l in
            ((GREY, "interannual variability"), (BLUE, "FINN configuration"), (SCEN, "scenario of this study"))]
    k1 = fig.legend(handles=hcol, title="Source of the difference", loc="upper left", bbox_to_anchor=(0.045, 0.158),
                    ncol=1, handlelength=1.6, **kw)
    hsym = [Line2D([], [], marker="o", ls="", color="0.3", ms=5, label="median or main estimate"),
            Line2D([], [], marker="o", ls="", mfc="white", mec="0.3", ms=4, label="single year"),
            Line2D([], [], marker="s", ls="", mfc="white", mec="0.3", ms=4, label="year from NRT files (2024–2025)"),
            Line2D([], [], marker="D", ls="", mfc="white", mec="0.3", ms=3.5, label="other Sentinel-2 label sets")]
    k2 = fig.legend(handles=hsym, title="Symbols", loc="upper left", bbox_to_anchor=(0.385, 0.158), ncol=2,
                    handletextpad=0.3, columnspacing=1.4, **kw)
    ax.set_ylim(-0.6, n + 0.15)
    p = Path(out) / "EST_Fig08_choices_log_scale.png"
    fig.savefig(p)
    return fig, p


# ------------------------------------------------------------- Figures 3 and 6
DPI = 400
num = lambda v, d=0: (f'{v:,.{d}f}').replace('-', '\u2212')  # noqa: E731
INK, MUTED, ORANGE, BLUE = '#0b0b0b', '#52514e', '#eb6834', '#2a78d6'


def label_points(ax, r, xy, texts, avoid_boxes=(), marker_px=5.0, fontsize=8, color='0.32'):
    """figcheck.place_point_labels first; each label it cannot place is moved along rings of 14 to 46 points around
    its point, to the first free position (no overlap with markers, labels, the given boxes or the axes edge), and
    joined to its point by a thin leader line. Returns the number of labels still without a free position."""
    from shapely.geometry import Point as _P
    arts, placed, markers, failed = figcheck.place_point_labels(ax, r, xy, texts, avoid_boxes=avoid_boxes,
                                                                marker_px=marker_px, fontsize=fontsize, color=color)
    bad = {f.split('"')[1] for f in failed}
    frame = figcheck.bbox(ax, r, pad=0)
    left = 0
    for a in list(arts):
        if a.get_text() not in bad:
            continue
        i = [t for t in texts].index(a.get_text())
        k = arts.index(a); a.remove(); placed.pop(k); arts.pop(k)
        p = xy[i]; ok = None
        for rad in (14, 18, 22, 26, 30, 36, 42, 46):
            for ang in range(0, 360, 15):
                dx, dy = rad * math.cos(math.radians(ang)), rad * math.sin(math.radians(ang))
                ha = 'left' if dx > 2 else ('right' if dx < -2 else 'center')
                va = 'bottom' if dy > 2 else ('top' if dy < -2 else 'center')
                t = ax.annotate(texts[i], p, xytext=(dx, dy), textcoords='offset points', fontsize=fontsize,
                                color=color, ha=ha, va=va,
                                arrowprops=dict(arrowstyle='-', color='0.55', lw=0.5, shrinkA=0, shrinkB=3))
                g = figcheck.bbox(t, r, pad=0.8)
                if (frame.contains(g) and not any(g.intersects(m) for m in markers)
                        and not any(g.intersects(q) for q in placed) and not any(g.intersects(q) for q in avoid_boxes)):
                    ok = (t, g); break
                t.remove()
            if ok:
                break
        if ok is None:
            left += 1
            ok = (ax.annotate(texts[i], p, xytext=(4, 3), textcoords='offset points', fontsize=fontsize, color=color),
                  None)
        else:
            placed.append(ok[1])
        arts.append(ok[0])
    return left


def _style():
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.edgecolor': '#b5b4ae', 'axes.labelcolor': INK,
                         'xtick.color': MUTED, 'ytick.color': MUTED})      # font of the other figures of the manuscript


def fig3(out=FIG):
    matplotlib.rcdefaults(); _style()
    S = pd.read_csv(TAB / 'series_state_all_products.csv')
    S = S[~((S.sensor == 'MODIS') & (S.version == 'v2.5.1'))]
    D = pd.read_csv(path('climate')).set_index('year')
    y0, y1 = CFG['analysis']['series_years']; D = D.loc[y0:y1]
    CR = pd.read_csv(TAB / 'climate_correlations.csv')
    evs = S[S.sensor == 'MODIS+VIIRS'].set_index('year').events
    fig, axs = plt.subplots(1, 2, figsize=(6.5, 4.10), dpi=DPI)
    x1 = D.precip_mm_fs; x2 = D.ONI_fs; yv = evs.loc[D.index]
    prov = D.index.isin(PROV)
    boxes_txt = {}
    for ax, x, xl, col, key in ((axs[0], x1, 'July\u2013November precipitation (mm)', BLUE, 'precip_mm_fs'),
                                (axs[1], x2, 'Mean ONI (JAS, ASO, and SON)', ORANGE, 'ONI_fs')):
        ax.scatter(x[~prov], yv[~prov], s=26, color=col, edgecolor='white', linewidth=1.0, zorder=3)
        ax.scatter(x[prov], yv[prov], s=26, facecolor='white', edgecolor=col, linewidth=1.2, zorder=3)
        # p values from the exact permutation distribution of rho (14 and 12 years without ties); Holm adjustment
        # across the five predictors of a06
        ce = CR[CR.resposta == 'eventos'].reset_index(drop=True)
        pe = np.array([spearman_exact_p(r_, int(n_)) for r_, n_ in zip(ce.rho, ce.n)]); he = holm(pe)
        c = ce[ce.preditor == key].iloc[0]; k_ = int(ce.index[ce.preditor == key][0])
        keep = [y for y in D.index if y not in (2015, 2023)]
        r12 = spearmanr(yv.loc[keep], x.loc[keep])[0]; p12 = spearman_exact_p(r12, len(keep))
        boxes_txt[ax] = ax.text(0.02, 0.02, f'\u03c1 = {num(c.rho, 2)} (p = {num(pe[k_], 3)}; Holm: {num(he[k_], 3)})\n'
                                f'first differences: \u03c1 = {num(c.rho_dif, 2)}\nwithout 2015, 2023:\n\u03c1 = {num(r12, 2)} '
                                f'(p = {num(p12, 3)})', transform=ax.transAxes, ha='left', va='bottom', fontsize=8,
                                color=INK, linespacing=1.25)
        ax.set_xlabel(xl); ax.set_ylabel('Fire events (n)'); ax.set_ylim(2700, 8700)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v, 1 if abs(v) < 10 else 0)))
        ax.grid(color='#ecebe6', lw=0.5)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)
    axs[0].set_title('a) Fire-season precipitation', loc='left', fontsize=8.5)
    axs[1].set_title('b) El Ni\u00f1o\u2013Southern Oscillation', loc='left', fontsize=8.5)
    keyh = [Line2D([], [], ls='', marker='o', ms=5, mfc=MUTED, mec='white', mew=1.0, label='archived files (2012\u20132023)'),
            Line2D([], [], ls='', marker='o', ms=5, mfc='white', mec=MUTED, mew=1.2,
                   label='near-real-time files (2024\u20132025)')]
    fig.tight_layout(w_pad=1.5, rect=(0, 0.127, 1, 1))
    fig.legend(handles=keyh, title='FINN MODIS+VIIRS files', loc='lower left', ncol=1, frameon=False, fontsize=FS,
               bbox_to_anchor=(axs[0].get_position().x0, 0.010), handletextpad=0.3, labelspacing=0.3, borderaxespad=0,
               borderpad=0, **TITLE_KW)                     # from the left edge of the axes of panel (a)
    r = figcheck.renderer(fig)
    MK = (math.sqrt(26) / 2 + 0.5) * fig.dpi / 72
    fails = 0
    for ax, x in ((axs[0], x1), (axs[1], x2)):
        # panel (a): the years of the near-real-time files are labelled first. The points of 2022 and 2025 almost touch,
        # and in the earlier files the label "2022" stood beside the open point of 2025.
        o = sorted(range(len(D)), key=lambda i: (D.index[i] not in PROV, i)) if ax is axs[0] else list(range(len(D)))
        fails += label_points(ax, r, [(x.values[i], yv.values[i]) for i in o], [str(D.index[i]) for i in o],
                              avoid_boxes=[figcheck.bbox(boxes_txt[ax], r, pad=2)], marker_px=MK, fontsize=8,
                              color=MUTED)
    p = os.path.join(out, 'EST_Fig03_climate.png')
    fig.savefig(p, dpi=DPI)
    print('climate: unplaced year labels', fails)
    return fig, p


def fig6(out=FIG):
    matplotlib.rcdefaults(); _style()
    C4 = pd.read_csv(TAB / 'mapbiomas_state.csv', index_col=0)
    pr, sr = stats.pearsonr(C4.finn, C4.mb), stats.spearmanr(C4.finn, C4.mb)
    c2 = C4.drop(index=2012); pr2, sr2 = stats.pearsonr(c2.finn, c2.mb), stats.spearmanr(c2.finn, c2.mb)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.55), dpi=DPI, gridspec_kw={'width_ratios': [1.25, 1]})
    yrs = C4.index.values; prov = np.isin(yrs, PROV)
    fi = C4.finn / C4.finn.mean() * 100; mi = C4.mb / C4.mb.mean() * 100
    a1.axhline(100, color='#d9d8d2', lw=0.7, zorder=0)
    hprod = []
    for s_, col, lab, nrt in ((fi, ORANGE, 'FINN (sum of daily areas)', prov),
                              (mi, BLUE, 'MapBiomas Fire, Collection 4', np.zeros(len(yrs), bool))):
        # open marker only where the value comes from near-real-time FINN files (FINN, 2024); MapBiomas Fire has none
        a1.plot(yrs, s_, '-', color=col, lw=1.6, zorder=2)
        a1.plot(yrs[~nrt], s_.values[~nrt], 'o', color=col, ms=3.8, zorder=3)
        a1.plot(yrs[nrt], s_.values[nrt], 'o', mfc='white', mec=col, mew=1.2, ms=3.8, zorder=3)
        hprod.append(Line2D([], [], color=col, lw=1.6, marker='o', ms=3.8, label=lab))
    a1.set_xlim(2011.5, 2024.5); a1.set_xticks(yrs[::2])
    a1.set_ylabel('Annual area (% of the 2012\u20132024 mean)')
    a1.set_title('a) Interannual variation', loc='left', fontsize=8.5, color=INK)
    a1.set_ylim(35, 265); a1.grid(axis='y', color='#ecebe6', lw=0.5)
    a2.scatter(C4.mb[~prov], C4.finn[~prov], s=26, color=ORANGE, edgecolor='white', linewidth=1.0, zorder=3)
    a2.scatter(C4.mb[prov], C4.finn[prov], s=26, facecolor='white', edgecolor=ORANGE, linewidth=1.2, zorder=3)
    a2.set_xlabel('MapBiomas, Collection 4 (km\u00b2)'); a2.set_ylabel('FINN (km\u00b2)'); a2.set_ylim(600, 4400)
    a2.set_title('b) Annual area: FINN \u00d7 MapBiomas', loc='left', fontsize=8.5, color=INK)
    fmt2 = FuncFormatter(lambda v, _: num(v))
    a2.xaxis.set_major_formatter(fmt2); a2.yaxis.set_major_formatter(fmt2); a2.grid(color='#ecebe6', lw=0.5)
    stats_b = a2.text(0.98, 0.03, f'r = {num(pr[0], 2)}; \u03c1 = {num(sr[0], 2)} (n = {len(C4)})\nwithout 2012: r = {num(pr2[0], 2)}; '
                      f'\u03c1 = {num(sr2[0], 2)}\nmedian FINN/MapBiomas ratio = {num(C4.ratio.median(), 1)}',
                      transform=a2.transAxes, ha='right', va='bottom', fontsize=8, color=INK)
    for ax in (a1, a2):
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)
    keyh = [Line2D([], [], ls='', marker='o', ms=5, mfc=MUTED, mec='white', mew=1.0, label='archived files (2012\u20132023)'),
            Line2D([], [], ls='', marker='o', ms=5, mfc='white', mec=MUTED, mew=1.2, label='near-real-time files (2024)')]
    fig.tight_layout(w_pad=1.5, rect=(0, 0.141, 1, 1))
    x0 = a1.get_position().x0                              # both keys start at the left edge of the axes of panel (a)
    kw = dict(loc='lower left', ncol=1, frameon=False, fontsize=FS, labelspacing=0.3, borderaxespad=0, borderpad=0, **TITLE_KW)
    fig.legend(handles=hprod, title='Burned-area product', bbox_to_anchor=(x0, 0.010), handlelength=1.8, **kw)
    fig.legend(handles=keyh, title='FINN files', bbox_to_anchor=(x0 + 0.40, 0.010), handletextpad=0.3, **kw)
    r = figcheck.renderer(fig)
    MK = (math.sqrt(26) / 2 + 0.5) * fig.dpi / 72
    sel = (2012, 2015, 2016, 2019, 2020, 2023, 2024)
    failed = label_points(a2, r, list(zip(C4.mb, C4.finn)), [str(y) if y in sel else None for y in yrs],
                          avoid_boxes=[figcheck.bbox(stats_b, r, pad=2)], marker_px=MK, fontsize=8, color=MUTED)
    p = os.path.join(out, 'EST_Fig06_area.png')
    fig.savefig(p, dpi=DPI)
    print('area: r', round(pr[0], 2), 'rho', round(sr[0], 2), 'median ratio', round(C4.ratio.median(), 1), '| unplaced', failed)
    return fig, p


# ---------------------------------------------------------------------------------------------- maps (Figures 4 and 5)
LAT0 = -27.6


def _geography(simplify=None):
    """municipal mesh in SIRGAS 2000 with the mesoregion of each municipality; state and mesoregion outlines"""
    import shapely
    from _setup import read_shapefile, municipalities
    mun = read_shapefile().to_crs(4674)
    if simplify:        # coverage simplification (shared borders kept); the values do not change
        mun['geometry'] = shapely.coverage_simplify(mun.geometry.values, simplify)
    mun['meso'] = mun.NM_MUN.map(municipalities().set_index('NM_MUN').mesorregiao)
    assert mun.meso.notna().all()
    return mun, mun.dissolve(), mun.dissolve(by='meso').reset_index()


def _scale_bar(ax, x1=-48.42, lat_sb=-29.38, h=0.045, rose=11, quarters=2, end='center', rose_dx=-0.62):
    """100 km scale bar ending at x1 with the north rose above its right end; every text at FS points. end='right': the
    label of the right end finishes at the end of the bar (maps with a frame close to the bar). The rose stands 1.5 pt
    above the labels of the bar; rose_dx (in rose sizes) places its centre left (negative) or right of the end of the bar"""
    from matplotlib.patches import Rectangle
    from finn_sc.cartography import north_rose
    dlon = 100 / (111.32 * math.cos(math.radians(lat_sb)))
    x0 = x1 - dlon
    arts = [ax.add_patch(Rectangle((x0 + k * dlon / quarters, lat_sb), dlon / quarters, h, facecolor='k' if k % 2 == 0 else 'w',
                                   edgecolor='k', lw=0.3)) for k in range(quarters)]
    for xk, lab, ha in ((x0, '0', 'center'), (x1, '100 km', end)):     # at 8 pt a middle '50' label would touch '100 km'
        arts.append(ax.annotate(lab, (xk, lat_sb + h), xytext=(0, 1.5), textcoords='offset points', ha=ha,
                                va='bottom', fontsize=FS))
    # as finn_sc.cartography.rose_above_bar(align='right'), with the "N" at FS points instead of 0.55 x the rose size
    for name, a in north_rose(ax, x1, lat_sb + h, size=rose, dy=1.5 + 1.25 * FS + 1.5 + 0.62 * rose,
                              dx=rose_dx * rose, fontsize=FS):
        if name == 'north N':
            a.xyann = (a.xyann[0], a.xyann[1] + 1.0)       # a little more room between the rose and the 8 pt letter
        arts.append(a)
    return arts


def _lab6(x, first=False):
    if first:
        return '0' if x < 0.5 else f'{x:.0f}'
    return f'{x:.1f}' if x < 10 else f'{x:.0f}'


def _fisher_jenks_weighted(x, w, k=5):
    """exact Fisher (1958) optimal partition of the sorted distinct values x (weights w = counts) into k classes,
    minimising the weighted within-class sum of squares; returns the k upper limits"""
    x = np.asarray(x, float); w = np.asarray(w, float); m = len(x)
    cw = np.concatenate([[0], np.cumsum(w)]); cx = np.concatenate([[0], np.cumsum(w * x)])
    cxx = np.concatenate([[0], np.cumsum(w * x * x)])
    def ssd(i, j):        # values i..j-1
        W = cw[j] - cw[i]; S = cx[j] - cx[i]
        return cxx[j] - cxx[i] - S * S / W
    D = np.full((k + 1, m + 1), np.inf); B = np.zeros((k + 1, m + 1), int); D[0, 0] = 0
    for c in range(1, k + 1):
        for j in range(c, m + 1):
            best, arg = np.inf, -1
            for i in range(c - 1, j):
                v = D[c - 1, i] + ssd(i, j)
                if v < best:
                    best, arg = v, i
            D[c, j], B[c, j] = best, arg
    ub, j = [], m
    for c in range(k, 0, -1):
        ub.append(x[j - 1]); j = B[c, j]
    return ub[::-1]


def _natural_breaks(pos, k=5):
    """upper limits of k Fisher-Jenks classes: mapclassify.FisherJenks; where mapclassify is
    not installed, the exact partition of the distinct values weighted by their counts, which is the same criterion"""
    try:
        import mapclassify
        return [float(b) for b in mapclassify.FisherJenks(pos, k=k).bins]
    except ImportError:
        u, cnt = np.unique(np.asarray(pos, float), return_counts=True)
        return [float(b) for b in _fisher_jenks_weighted(u, cnt, k)]


def fig4(out=FIG):
    """Figure 4: municipal maps of the report year and kernel density"""
    from pyproj import Transformer
    matplotlib.rcdefaults(); plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': FS})
    YEAR = CFG['analysis']['report_year']
    RAMPS = {'events': ['#ffffd4', '#fed98e', '#fe9929', '#d95f0e', '#993404'],
             'kde': ['#fef0d9', '#fdcc8a', '#fc8d59', '#e34a33', '#b30000'],
             'CO2': ['#fff5f0', '#fcbea5', '#fb7050', '#d32020', '#67000d'],
             'PM25': ['#fafafa', '#bdbdbd', '#808080', '#424242', '#050505']}
    mun, state, _ = _geography(simplify=0.0005)

    def frame(ax):
        ax.set_xlim(-54, -48); ax.set_ylim(-29.5, -25.8); ax.set_aspect(1 / math.cos(math.radians(LAT0))); ax.axis('off')

    def panel(ax, values, ramp, ltitle, title, zero):
        v = np.asarray(values, float); pos = v[v > 0]
        ub = _natural_breaks(pos, 5)
        cls = np.full(len(v), -1); cls[v > 0] = np.searchsorted(ub, v[v > 0], side='left')
        g = mun.assign(_c=cls)
        for k in range(5):
            sub = g[g._c == k]
            if len(sub):
                sub.plot(ax=ax, color=ramp[k], edgecolor=ramp[k], lw=0.15)
        z = g[g._c < 0]
        if len(z):
            with plt.rc_context({'hatch.linewidth': 0.3}):
                z.plot(ax=ax, facecolor='white', edgecolor='0.55', hatch='////', lw=0)
        state.boundary.plot(ax=ax, color='0.1', lw=0.8)
        frame(ax)
        lows = [pos.min()] + ub[:-1]
        hs = [Patch(facecolor=ramp[k], edgecolor='0.45', lw=0.4, label=f'{_lab6(lows[k], first=(k == 0))} - {_lab6(ub[k])}')
              for k in range(5)]
        if len(z):          # the hatched municipalities are a row of the key
            with plt.rc_context({'hatch.linewidth': 0.3}):
                hs = [Patch(facecolor='white', edgecolor='0.55', hatch='////', lw=0.4, label=zero)] + hs
        ax.legend(handles=hs, title=ltitle, loc='lower left', bbox_to_anchor=(-0.02, -0.03), frameon=False, fontsize=FS,
                  handlelength=1.6, handleheight=0.9, labelspacing=0.22, **TITLE_KW)
        ax.set_title(title, loc='left', fontsize=8.5, pad=2)
        return [round(float(b), 2) for b in ub], [int((cls == k).sum()) for k in range(5)], int((cls < 0).sum())

    ev = pd.read_csv(TAB / 'municipal_events_by_year.csv'); ev25 = ev[ev.year == YEAR].set_index('mun_event').events
    mt = pd.read_csv(TAB / f'municipal_{YEAR}.csv').set_index('municipio')
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 4.85), dpi=400)
    plt.subplots_adjust(left=0.005, right=0.995, top=0.965, bottom=0.005, wspace=0.03, hspace=0.07)
    evv = mun.NM_MUN.map(ev25).fillna(0)
    assert int(evv.sum()) == int(ev25.sum())
    ra = panel(axs[0, 0], evv.values, RAMPS['events'], 'Fire events (no.)', 'a) Fire events per municipality', 'no events')
    G = pd.read_csv(TAB / f'kde_{YEAR}_grid.csv')
    xs = np.sort(G.x.unique()); ys = np.sort(G.y.unique())
    dx = np.median(np.diff(xs)); dy = np.median(np.diff(ys))
    xf = np.arange(xs.min() - dx, xs.max() + 2 * dx, dx); yf = np.arange(ys.min() - dy, ys.max() + 2 * dy, dy)
    Z = np.full((len(yf), len(xf)), np.nan)
    ix = np.rint((G.x.values - xf[0]) / dx).astype(int); iy = np.rint((G.y.values - yf[0]) / dy).astype(int)
    Z[iy, ix] = G.ev_100km2.values
    XX, YY = np.meshgrid(xf, yf)
    LON, LAT = Transformer.from_crs(31982, 4674, always_xy=True).transform(XX, YY)
    vals = np.round(G.ev_100km2.values[G.ev_100km2.values > 0], 1)
    u, cnt = np.unique(vals, return_counts=True)
    ub = _fisher_jenks_weighted(u, cnt, 5)
    levels = [0] + [float(b) + 0.05 for b in ub[:-1]] + [float(np.nanmax(Z)) + 1]
    ax = axs[0, 1]
    ax.contourf(LON, LAT, Z, levels=levels, colors=RAMPS['kde'])
    state.boundary.plot(ax=ax, color='0.1', lw=0.8)
    frame(ax)
    ax.plot([-49.442], [-28.586], marker='X', color='white', mec='black', ms=6, mew=0.6, zorder=5)
    lows = [0] + ub[:-1]
    hs = [Patch(facecolor=RAMPS['kde'][k], edgecolor='0.45', lw=0.4,
                label=f'{_lab6(lows[k], first=(k == 0))} - {_lab6(ub[k])}') for k in range(5)]
    ax.legend(handles=hs, title='Events per 100 km²', loc='lower left', bbox_to_anchor=(-0.02, -0.03), frameon=False,
              fontsize=FS, handlelength=1.6, handleheight=0.9, labelspacing=0.22, **TITLE_KW)   # the cross: see the caption
    ax.set_title('b) Kernel density of the fire events', loc='left', fontsize=8.5, pad=2)
    rc = panel(axs[1, 0], mun.NM_MUN.map(mt.CO2).fillna(0).values, RAMPS['CO2'], 'CO$_2$ (t yr$^{-1}$)',
               'c) CO$_2$ per municipality', 'no records')
    rp = panel(axs[1, 1], mun.NM_MUN.map(mt.PM25).fillna(0).values, RAMPS['PM25'], 'PM$_{2.5}$ (t yr$^{-1}$)',
               'd) PM$_{2.5}$ per municipality', 'no records')
    _scale_bar(axs[1, 1], rose_dx=0.0)       # rose centred on the end of the bar, off the coast and the islands
    p = Path(out) / 'EST_Fig04_maps_2025.png'
    fig.savefig(p, dpi=400)
    print('Figure 4: events', ra, '| KDE upper limits', [round(float(b), 1) for b in ub], 'pixels', len(vals),
          'max', round(float(np.nanmax(Z)), 1), '| CO2', rc, '| PM2.5', rp)
    return fig, p


def fig5(out=FIG):
    """Figure 5: years with fire events in 2 km cells and dominant land cover of the cells (fig_v71.fig_recurrence)"""
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.collections import PolyCollection
    from matplotlib.transforms import blended_transform_factory
    from pyproj import Transformer
    matplotlib.rcdefaults(); plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': FS, 'pdf.fonttype': 42})
    ORDER = ['forest', 'grassland', 'pasture', 'agriculture', 'plantation', 'other']
    NAMES = {'forest': 'Forest\nformation', 'grassland': 'Grassland', 'pasture': 'Pasture',
             'agriculture': 'Agriculture\nand mosaic', 'plantation': 'Forest\nplantation', 'other': 'Other uses'}
    G = pd.read_csv(TAB / 'recurrence_grid_2km.csv')
    _, state, mesog = _geography()
    T = pd.read_csv(TAB / 'recurrence_by_landcover.csv').set_index('dominant').reindex(ORDER)
    B = pd.read_csv(TAB / 'recurrence_robustness.csv')
    B = B[B.check == 'selection_ratio_block_bootstrap'].set_index('term').reindex(ORDER)
    fig = plt.figure(figsize=(6.5, 3.5), dpi=400)
    ax = fig.add_axes([0.004, 0.015, 0.598, 0.915]); ax.set_anchor('N')
    axb = fig.add_axes([0.738, 0.325, 0.148, 0.515])
    bounds = [-0.5, 0.5, 2.5, 4.5, 6.5, 9.5, 14.5]
    cols = ['#f0f0f0', '#fee391', '#fec44f', '#fe9929', '#d95f0e', '#8c2d04']
    cmap = ListedColormap(cols); norm = BoundaryNorm(bounds, cmap.N)
    s = 2000.0
    to_geo = Transformer.from_crs(31982, 4674, always_xy=True)
    polys = []
    for ix, iy in zip(G.ix, G.iy):
        xs = np.array([ix, ix + 1, ix + 1, ix]) * s; ys = np.array([iy, iy, iy + 1, iy + 1]) * s
        lo, la = to_geo.transform(xs, ys)
        polys.append(np.c_[lo, la])
    pc = PolyCollection(polys, array=G.R.values, cmap=cmap, norm=norm, edgecolors='none')
    ax.add_collection(pc)
    mesog.boundary.plot(ax=ax, color='0.35', lw=0.4)
    state.boundary.plot(ax=ax, color='0.1', lw=0.6)
    ax.set_xlim(-54.0, -48.2); ax.set_ylim(-29.5, -25.8); ax.set_aspect(1 / math.cos(math.radians(LAT0)))
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(''); ax.set_ylabel('')
    for sp in ax.spines.values():
        sp.set_visible(False)                                   # no frame around the map
    ax.set_title('a) Recurrence: years with fire events (2012 to 2025)', loc='left', fontsize=FS, pad=3)
    ax.apply_aspect(); p = ax.get_position()
    cax = fig.add_axes([p.x0 + 0.035 * p.width, p.y0 + 0.215 * p.height, 0.47 * p.width, 0.028])
    cb = fig.colorbar(pc, cax=cax, orientation='horizontal', ticks=[0, 1.5, 3.5, 5.5, 8, 12])
    cb.ax.set_xticklabels(['0', '1–2', '3–4', '5–6', '7–9', '10–14'], fontsize=FS)
    cb.ax.tick_params(length=2, pad=2)
    cax.set_title('Years with at least\none fire event (2 km cells)', fontsize=FS, fontweight='bold', loc='left', pad=3,
                  linespacing=1.1)
    hb = [Line2D([], [], color='0.1', lw=0.9, label='state'), Line2D([], [], color='0.35', lw=0.5, label='mesoregion')]
    ax.legend(handles=hb, title='Boundaries', loc='upper left', bbox_to_anchor=(0.035, 0.128), ncol=2, frameon=False,
              fontsize=FS, borderaxespad=0, borderpad=0, handlelength=1.6, columnspacing=1.4, labelspacing=0.3, **TITLE_KW)
    _scale_bar(ax, x1=-48.42, lat_sb=-29.36, h=0.06, rose=12, end='right')
    yy = np.arange(len(ORDER))[::-1]
    axb.barh(yy + 0.18, T.pct_cells.values, height=0.34, color='#bdbdbd', label='all cells')
    axb.barh(yy - 0.18, T.pct_of_high_cells.values, height=0.34, color='#d95f0e', label='cells with events in\n7 or more years')
    axb.set_yticks(yy); axb.set_yticklabels([NAMES[g] for g in ORDER], fontsize=FS, linespacing=0.95)
    axb.tick_params(axis='y', length=0, pad=3); axb.tick_params(axis='x', labelsize=FS, length=2.5, pad=2)
    axb.set_xlabel('% of cells', fontsize=FS, labelpad=2)
    assert max(T.pct_cells.max(), T.pct_of_high_cells.max()) < 50
    axb.set_xlim(0, 50); axb.set_xticks([0, 25, 50])
    tr = blended_transform_factory(fig.transFigure, axb.transData)
    for y_, g in zip(yy, ORDER):
        b = B.loc[g]
        axb.text(0.995, y_, f'{b.estimate:.2f}\n({b.lo95:.2f}–{b.hi95:.2f})', fontsize=FS, va='center', ha='right',
                 transform=tr, clip_on=False, linespacing=1.1)
    axb.set_ylim(-0.6, len(ORDER) - 0.4)
    axb.text(0.995, len(ORDER) - 0.42, 'Selection ratio\n(95% interval)', fontsize=FS, va='bottom', ha='right',
             fontweight='bold', transform=tr, clip_on=False, linespacing=1.1)
    axb.legend(title='Cells (2 km)', frameon=False, fontsize=FS, loc='upper left', bbox_to_anchor=(-0.80, -0.215), ncol=1,
               borderaxespad=0, handlelength=1.3, labelspacing=0.35, **TITLE_KW)
    for s_ in ('top', 'right'):
        axb.spines[s_].set_visible(False)
    fig.text(0.622, p.y1 + 3 / 72 / 3.5, 'b) Dominant land cover of the cells', fontsize=FS, ha='left', va='baseline')
    pth = Path(out) / 'EST_Fig05_recurrence_landcover.png'
    fig.savefig(pth, dpi=400, facecolor='white')
    print('Figure 5: selection ratios', {g: '%.2f (%.2f-%.2f)' % (B.loc[g].estimate, B.loc[g].lo95, B.loc[g].hi95) for g in ORDER})
    return fig, pth


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else FIG
    out.mkdir(parents=True, exist_ok=True)
    for f in (fig2, fig3, fig4, fig5, fig6, fig8):
        fig, p = f(out); plt.close(fig)
        print('saved', p)
