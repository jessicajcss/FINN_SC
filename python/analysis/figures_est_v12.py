#!/usr/bin/env python3
"""figures_est_v12.py - round 12 (18 Nov 2026): figures_est_v10.py plus fig_maps_s4(), main Figure 4 redrawn in the
style of SI Figure S4 (authors' request: same 4 panels, Fisher-Jenks classes, one ColorBrewer ramp per variable,
hatched municipalities without records, legends as in S4); output Fig_EST_v12_maps2025_S4style.png.
figures_est_v10.py - three figures moved from the Supporting Information to the ES&T main text (18 Nov 2026), drawn
from the FINN_SC result tables with the code of a10_figures.py (same data, classes and styles), at 400 dpi and 6.5 in
wide (the width at which they are placed in the manuscript; ES&T double column: up to 7 in), with no text
smaller than 8 pt at that size (ES&T guide):
  Fig_EST_v10_climate.png   = SI Figure S2 (fire events vs July-November precipitation and ONI), main Figure 3
  Fig_EST_v10_maps2025.png  = main Figure 4: (a) fire events per municipality (SI Figure S4), (b) kernel density of the
                              fire events (SI Figure S6), (c) CO2 and (d) PM2.5 per municipality (panels of SI Figure S8)
  Fig_EST_v10_area.png      = SI Figure S1 (FINN vs MapBiomas Fire areas), main Figure 6
The FINN_SC result files are only read. Usage: FINN_SC=<repo> python3 figures_est_v10.py <out_dir> [maps,climate,area]"""
import os, sys, math
FINN = os.environ['FINN_SC']
sys.path.insert(0, os.path.join(FINN, 'python', 'analysis')); sys.path.insert(0, os.path.join(FINN, 'python'))
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.backend_bases as _mbb
_mbb.FigureCanvasBase.draw_idle = lambda self, *a, **k: None   # speed, as in a10_figures.py (FIG_NOTES=0)
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter
from pyproj import Transformer
import shapely
from scipy import stats
from scipy.stats import spearmanr
from _setup import CFG, TAB, path, read_shapefile, municipalities
from finn_sc import figcheck
from finn_sc.cartography import rose_above_bar

OUT = sys.argv[1]
WHICH = sys.argv[2].split(',') if len(sys.argv) > 2 else ['maps', 'climate', 'area']
os.makedirs(OUT, exist_ok=True)
YEAR = CFG['analysis']['report_year']
DPI = 400
num = lambda v, d=0: (f'{v:,.{d}f}').replace('-', '−')  # noqa: E731
LAT0 = -27.6
COSL = math.cos(math.radians(LAT0))
INK, MUTED, ORANGE, BLUE = '#0b0b0b', '#52514e', '#eb6834', '#2a78d6'

# ------------------------------------------------------------------ geography (as in a10_figures.py)
mun = read_shapefile().to_crs(4674)
# the full-resolution mesh (40 MB) is simplified as a coverage (shared borders kept) at 0.0005 degree (about 50 m),
# far below the resolution of a 7-in figure; the data values are unchanged
mun['geometry'] = shapely.coverage_simplify(mun.geometry.values, 0.0005)
meso = municipalities().set_index('NM_MUN').mesorregiao
mun['meso'] = mun.NM_MUN.map(meso)
assert mun.meso.notna().all()
state = mun.dissolve()
mesog = mun.dissolve(by='meso').reset_index()
SC = state.geometry.iloc[0]
MESO_LINES = shapely.union_all([g.boundary for g in mesog.geometry]).difference(SC.boundary.buffer(0.003))


def palette(n):
    cm = plt.get_cmap('magma_r')
    return ['#eeeeee'] + [cm(x) for x in np.linspace(0.10, 0.92, n)]


def frame(ax):
    ax.set_xlim(-54, -48); ax.set_ylim(-29.5, -25.8); ax.set_aspect(1 / COSL); ax.axis('off')


def lines(ax):
    for g in getattr(MESO_LINES, 'geoms', [MESO_LINES]):
        x, y = g.xy; ax.plot(x, y, color='0.40', lw=0.35)
    state.boundary.plot(ax=ax, color='0.15', lw=0.5)


def scale_bar(ax, x1=-48.42, lat_sb=-29.38, fs=8):
    dlon = 100 / (111.32 * math.cos(math.radians(lat_sb)))
    x0, h = x1 - dlon, 0.045
    ax.add_patch(Rectangle((x0, lat_sb), dlon / 2, h, facecolor='k', edgecolor='k', lw=0.3))
    ax.add_patch(Rectangle((x0 + dlon / 2, lat_sb), dlon / 2, h, facecolor='w', edgecolor='k', lw=0.3))
    for xk, lab in ((x0, '0'), (x1, '100 km')):     # at 8 pt a middle '50' label would touch '100 km'
        ax.annotate(lab, (xk, lat_sb + h), xytext=(0, 1.5), textcoords='offset points', ha='center', va='bottom',
                    fontsize=fs)
    rose_above_bar(ax, x1, lat_sb + h + 0.13, fs, size=11, align='right')


def legend(ax, cols, labels, counts, title):
    hs = [Patch(facecolor=c, edgecolor='0.5', lw=0.3, label=f'{l} ({n})' if n is not None else l)
          for c, l, n in zip(cols, labels, counts)]
    ax.legend(handles=hs, title=title, loc='lower left', bbox_to_anchor=(-0.01, -0.02), frameon=False, fontsize=8,
              title_fontsize=8, handlelength=1.1, handleheight=0.8, labelspacing=0.12, alignment='left')


def choropleth(ax, values, bins, labels, title, ltitle):
    v = np.asarray(values, float)
    c = np.zeros(len(v), int)
    for i in range(len(bins) - 1):
        c[(v > 0) & (v >= bins[i]) & (v < bins[i + 1])] = i + 1
    c[v >= bins[-1]] = len(bins)
    cols = palette(len(labels) - 1)
    g = mun.assign(_c=c)
    for k in range(len(labels)):
        sub = g[g._c == k]
        if len(sub):
            sub.plot(ax=ax, color=cols[k], edgecolor=cols[k], lw=0.1)
    lines(ax); frame(ax)
    legend(ax, cols, labels, [int((c == k).sum()) for k in range(len(labels))], ltitle)
    ax.set_title(title, loc='left', fontsize=8.5, pad=2)
    return [int((c == k).sum()) for k in range(len(labels))]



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

# ------------------------------------------------------------------ main Figure 4: 2025 maps (2 x 2)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8})


def fig_maps():
    ev = pd.read_csv(TAB / 'municipal_events_by_year.csv'); ev25 = ev[ev.year == YEAR].set_index('mun_event').events
    mt = pd.read_csv(TAB / f'municipal_{YEAR}.csv').set_index('municipio')
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 4.85), dpi=DPI)
    plt.subplots_adjust(left=0.005, right=0.995, top=0.965, bottom=0.005, wspace=0.03, hspace=0.07)
    evv = mun.NM_MUN.map(ev25).fillna(0)
    assert int(evv.sum()) == int(ev25.sum())
    ca = choropleth(axs[0, 0], evv, [1, 10, 25, 50, 100, 200], ['0', '1–9', '10–24', '25–49', '50–99', '100–199', '≥ 200'],
                    'a) Fire events per municipality', 'Fire events\n(no. of municipalities)')
    # (b) kernel density (grid of R/analysis/kde_events.R, as in a10_figures.py)
    G = pd.read_csv(TAB / f'kde_{YEAR}_grid.csv')
    xs = np.sort(G.x.unique()); ys = np.sort(G.y.unique())
    dx = np.median(np.diff(xs)); dy = np.median(np.diff(ys))
    xf = np.arange(xs.min() - dx, xs.max() + 2 * dx, dx); yf = np.arange(ys.min() - dy, ys.max() + 2 * dy, dy)
    Z = np.full((len(yf), len(xf)), np.nan)
    ix = np.rint((G.x.values - xf[0]) / dx).astype(int); iy = np.rint((G.y.values - yf[0]) / dy).astype(int)
    Z[iy, ix] = G.ev_100km2.values
    XX, YY = np.meshgrid(xf, yf)
    LON, LAT = Transformer.from_crs(31982, 4674, always_xy=True).transform(XX, YY)
    ax = axs[0, 1]
    levels = [0, 1, 2, 4, 8, 16, 32, 64]
    print('kde: max %.1f events/100 km2; cells above 64: %d' % (np.nanmax(Z), int(np.nansum(Z > 64))))
    kcols = [plt.get_cmap('magma_r')(x) for x in np.linspace(0.03, 0.92, 7)]   # one colour per class, as in a, c, d
    cs = ax.contourf(LON, LAT, Z, levels=levels, colors=kcols)
    lines(ax); frame(ax)
    ax.plot([-49.442], [-28.586], marker='X', color='white', mec='black', ms=6, mew=0.6, zorder=5)
    legend(ax, kcols, ['0–1', '1–2', '2–4', '4–8', '8–16', '16–32', '≥ 32'], [None] * 7, 'Events per 100 km²')
    ax.set_title('b) Kernel density of the fire events', loc='left', fontsize=8.5, pad=2)
    cc = choropleth(axs[1, 0], mun.NM_MUN.map(mt.CO2).fillna(0) / 1000, [0.000001, 1, 5, 10, 25, 50, 100],
                    ['0', '< 1', '1–5', '5–10', '10–25', '25–50', '50–100', '≥ 100'], 'c) CO$_2$ per municipality',
                    'CO$_2$ (kt yr$^{-1}$;\nno. of municipalities)')
    cp = choropleth(axs[1, 1], mun.NM_MUN.map(mt.PM25).fillna(0), [0.000001, 5, 25, 50, 100, 250, 500],
                    ['0', '< 5', '5–25', '25–50', '50–100', '100–250', '250–500', '≥ 500'], 'd) PM$_{2.5}$ per municipality',
                    'PM$_{2.5}$ (t yr$^{-1}$;\nno. of municipalities)')
    scale_bar(axs[1, 1])
    fig.savefig(os.path.join(OUT, 'Fig_EST_v10_maps2025.png'), dpi=DPI)
    plt.close(fig)
    print('maps 2025: event classes', ca, '| CO2 classes', cc, '| PM2.5 classes', cp, '| KDE max', round(float(np.nanmax(Z)), 1))

# ------------------------------------------------------------------ main Figure 3: climate (SI Figure S2)
def fig_climate():
    plt.rcParams.update({'font.size': 8, 'axes.edgecolor': '#b5b4ae', 'axes.labelcolor': INK, 'xtick.color': MUTED,
                         'ytick.color': MUTED})
    S = pd.read_csv(TAB / 'series_state_all_products.csv')
    S = S[~((S.sensor == 'MODIS') & (S.version == 'v2.5.1'))]
    D = pd.read_csv(path('climate')).set_index('year')
    y0, y1 = CFG['analysis']['series_years']; D = D.loc[y0:y1]
    CR = pd.read_csv(TAB / 'climate_correlations.csv')
    evs = S[S.sensor == 'MODIS+VIIRS'].set_index('year').events
    fig, axs = plt.subplots(1, 2, figsize=(6.5, 3.8), dpi=DPI)
    x1 = D.precip_mm_fs; x2 = D.ONI_fs; yv = evs.loc[D.index]
    boxes_txt = {}
    for ax, x, xl, col, key in ((axs[0], x1, 'July–November precipitation (mm)', BLUE, 'precip_mm_fs'),
                                (axs[1], x2, 'Mean ONI (JAS, ASO, and SON)', ORANGE, 'ONI_fs')):
        ax.scatter(x, yv, s=26, color=col, edgecolor='white', linewidth=1.0, zorder=3)
        c = CR[(CR.resposta == 'eventos') & (CR.preditor == key)].iloc[0]
        keep = [y for y in D.index if y not in (2015, 2023)]
        r12, p12 = spearmanr(yv.loc[keep], x.loc[keep])
        boxes_txt[ax] = ax.text(0.02, 0.02, f'ρ = {num(c.rho, 2)} (p = {num(c.p, 3)}; Holm: {num(c.p_holm, 3)})\n'
                                f'first differences: ρ = {num(c.rho_dif, 2)}\nwithout 2015, 2023: ρ = {num(r12, 2)} '
                                f'(p = {num(p12, 3)})', transform=ax.transAxes, ha='left', va='bottom', fontsize=8,
                                color=INK, linespacing=1.25)
        ax.set_xlabel(xl); ax.set_ylabel('Fire events (n)'); ax.set_ylim(2700, 8700)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v, 1 if abs(v) < 10 else 0)))
        ax.grid(color='#ecebe6', lw=0.5)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)
    axs[0].set_title('a) Fire-season precipitation', loc='left', fontsize=8.5)
    axs[1].set_title('b) El Niño–Southern Oscillation', loc='left', fontsize=8.5)
    fig.tight_layout(w_pad=1.5)
    r = figcheck.renderer(fig)
    MK = (math.sqrt(26) / 2 + 0.5) * fig.dpi / 72
    fails = 0
    for ax, x in ((axs[0], x1), (axs[1], x2)):
        fails += label_points(ax, r, list(zip(x.values, yv.values)), [str(y) for y in D.index],
                              avoid_boxes=[figcheck.bbox(boxes_txt[ax], r, pad=2)], marker_px=MK, fontsize=8,
                              color=MUTED)
    fig.savefig(os.path.join(OUT, 'Fig_EST_v10_climate.png'), dpi=DPI)
    plt.close(fig)
    print('climate: unplaced year labels', fails, '| rho events-precip', round(float(CR[(CR.resposta == 'eventos') & (CR.preditor == 'precip_mm_fs')].rho.iloc[0]), 2))

# ------------------------------------------------------------------ main Figure 6: FINN vs MapBiomas (SI Figure S1)
def fig_area():
    plt.rcParams.update({'font.size': 8, 'axes.edgecolor': '#b5b4ae', 'axes.labelcolor': INK, 'xtick.color': MUTED,
                         'ytick.color': MUTED})
    C4 = pd.read_csv(TAB / 'mapbiomas_state.csv', index_col=0)
    pr, sr = stats.pearsonr(C4.finn, C4.mb), stats.spearmanr(C4.finn, C4.mb)
    c2 = C4.drop(index=2012); pr2, sr2 = stats.pearsonr(c2.finn, c2.mb), stats.spearmanr(c2.finn, c2.mb)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.1), dpi=DPI, gridspec_kw={'width_ratios': [1.35, 1]})
    yrs = C4.index.values
    fi = C4.finn / C4.finn.mean() * 100; mi = C4.mb / C4.mb.mean() * 100
    a1.axhline(100, color='#d9d8d2', lw=0.7, zorder=0)
    a1.plot(yrs, fi, '-o', color=ORANGE, lw=1.6, ms=3.8, label='FINN (sum of daily areas)', zorder=3)
    a1.plot(yrs, mi, '-o', color=BLUE, lw=1.6, ms=3.8, label='MapBiomas Fire, Collection 4', zorder=3)
    a1.set_xlim(2011.5, 2024.5); a1.set_xticks(yrs[::2])
    a1.set_ylabel('Annual area (% of the 2012–2024 mean)')
    a1.set_title('a) Interannual variation', loc='left', fontsize=8.5, color=INK)
    a1.set_ylim(35, 232); a1.legend(frameon=False, fontsize=8, loc='upper left', borderaxespad=0.2); a1.grid(axis='y', color='#ecebe6', lw=0.5)
    a2.scatter(C4.mb, C4.finn, s=26, color=ORANGE, edgecolor='white', linewidth=1.0, zorder=3)
    a2.set_xlabel('MapBiomas, Collection 4 (km²)'); a2.set_ylabel('FINN (km²)'); a2.set_ylim(600, 4400)
    a2.set_title('b) Annual area: FINN × MapBiomas', loc='left', fontsize=8.5, color=INK)
    fmt2 = FuncFormatter(lambda v, _: num(v))
    a2.xaxis.set_major_formatter(fmt2); a2.yaxis.set_major_formatter(fmt2); a2.grid(color='#ecebe6', lw=0.5)
    stats_b = a2.text(0.98, 0.03, f'r = {num(pr[0], 2)}; ρ = {num(sr[0], 2)} (n = {len(C4)})\nwithout 2012: r = {num(pr2[0], 2)}; '
                      f'ρ = {num(sr2[0], 2)}\nmedian FINN/MapBiomas ratio = {num(C4.ratio.median(), 1)}',
                      transform=a2.transAxes, ha='right', va='bottom', fontsize=8, color=INK)
    for ax in (a1, a2):
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)
    fig.tight_layout(w_pad=1.5)
    r = figcheck.renderer(fig)
    MK = (math.sqrt(26) / 2 + 0.5) * fig.dpi / 72
    sel = (2012, 2015, 2016, 2019, 2020, 2023, 2024)
    failed = [None] * label_points(a2, r, list(zip(C4.mb, C4.finn)), [str(y) if y in sel else None for y in yrs],
                                   avoid_boxes=[figcheck.bbox(stats_b, r, pad=2)], marker_px=MK, fontsize=8,
                                   color=MUTED)
    fig.savefig(os.path.join(OUT, 'Fig_EST_v10_area.png'), dpi=DPI)
    plt.close(fig)
    print('area: r', round(pr[0], 2), 'rho', round(sr[0], 2), 'median ratio', round(C4.ratio.median(), 1), '| unplaced', len(failed))



# ------------------------------------------------------------------ main Figure 4 in the style of SI Figure S4 (round 12)
# ramps of a10_figures.py (Figure S4) for CO2 and PM2.5; ColorBrewer YlOrBr and OrRd (5 classes) for events and density
RAMPS = {'events': ['#ffffd4', '#fed98e', '#fe9929', '#d95f0e', '#993404'],
         'kde': ['#fef0d9', '#fdcc8a', '#fc8d59', '#e34a33', '#b30000'],
         'CO2': ['#fff5f0', '#fcbea5', '#fb7050', '#d32020', '#67000d'],
         'PM25': ['#fafafa', '#bdbdbd', '#808080', '#424242', '#050505']}


def lab6(x, first=False):
    """class limits as in Figure S4 (a10_figures.lab6, English): integers without thousands separator, one decimal
    below 10, the lowest limit as an integer"""
    if first:
        return '0' if x < 0.5 else f'{x:.0f}'
    return f'{x:.1f}' if x < 10 else f'{x:.0f}'


def fisher_jenks_weighted(x, w, k=5):
    """exact Fisher (1958) optimal partition of the sorted distinct values x (weights w = counts) into k classes,
    minimising the weighted within-class sum of squares; returns the k upper limits"""
    x = np.asarray(x, float); w = np.asarray(w, float); m = len(x)
    cw = np.concatenate([[0], np.cumsum(w)]); cx = np.concatenate([[0], np.cumsum(w * x)])
    cxx = np.concatenate([[0], np.cumsum(w * x * x)])
    def ssd(i, j):        # values i..j-1
        W = cw[j] - cw[i]; S = cx[j] - cx[i]
        return cxx[j] - cxx[i] - S * S / W
    INF = np.inf
    D = np.full((k + 1, m + 1), INF); B = np.zeros((k + 1, m + 1), int); D[0, 0] = 0
    for c in range(1, k + 1):
        for j in range(c, m + 1):
            best, arg = INF, -1
            for i in range(c - 1, j):
                v = D[c - 1, i] + ssd(i, j)
                if v < best:
                    best, arg = v, i
            D[c, j], B[c, j] = best, arg
    ub, j = [], m
    for c in range(k, 0, -1):
        ub.append(x[j - 1]); j = B[c, j]
    return ub[::-1]


def s4_panel(ax, values, ramp, ltitle, title):
    """municipal choropleth exactly as a panel of Figure S4: five Fisher-Jenks classes of the municipalities with
    values > 0 (class i holds (ub[i-1], ub[i]]), no municipal outlines, municipalities without records hatched"""
    import mapclassify
    v = np.asarray(values, float)
    pos = v[v > 0]
    ub = list(mapclassify.FisherJenks(pos, k=5).bins)
    cls = np.full(len(v), -1)
    cls[v > 0] = np.searchsorted(ub, v[v > 0], side='left')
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
    hs = [Patch(facecolor=ramp[k], edgecolor='0.45', lw=0.4, label=f'{lab6(lows[k], first=(k == 0))} - {lab6(ub[k])}')
          for k in range(5)]
    ax.legend(handles=hs, title=ltitle, loc='lower left', bbox_to_anchor=(-0.02, -0.03), frameon=False, fontsize=8,
              title_fontsize=8.5, handlelength=1.6, handleheight=0.9, labelspacing=0.22, alignment='left')
    ax.set_title(title, loc='left', fontsize=8.5, pad=2)
    return [round(float(b), 2) for b in ub], [int((cls == k).sum()) for k in range(5)], int((cls < 0).sum())


def fig_maps_s4():
    ev = pd.read_csv(TAB / 'municipal_events_by_year.csv'); ev25 = ev[ev.year == YEAR].set_index('mun_event').events
    mt = pd.read_csv(TAB / f'municipal_{YEAR}.csv').set_index('municipio')
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 4.85), dpi=DPI)
    plt.subplots_adjust(left=0.005, right=0.995, top=0.965, bottom=0.005, wspace=0.03, hspace=0.07)
    evv = mun.NM_MUN.map(ev25).fillna(0)
    assert int(evv.sum()) == int(ev25.sum())
    ra = s4_panel(axs[0, 0], evv.values, RAMPS['events'], 'Fire events (no.)', 'a) Fire events per municipality')
    # (b) kernel density: five natural-breaks classes of the 1 km pixels (exact weighted Fisher-Jenks on the values
    # rounded to 0.1 event per 100 km2), filled contours as in SI Figure S1 (former S3/S6)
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
    ub = fisher_jenks_weighted(u, cnt, 5)
    levels = [0] + [float(b) + 0.05 for b in ub[:-1]] + [float(np.nanmax(Z)) + 1]
    ax = axs[0, 1]
    ax.contourf(LON, LAT, Z, levels=levels, colors=RAMPS['kde'])
    state.boundary.plot(ax=ax, color='0.1', lw=0.8)
    frame(ax)
    ax.plot([-49.442], [-28.586], marker='X', color='white', mec='black', ms=6, mew=0.6, zorder=5)
    lows = [0] + ub[:-1]
    hs = [Patch(facecolor=RAMPS['kde'][k], edgecolor='0.45', lw=0.4,
                label=f'{lab6(lows[k], first=(k == 0))} - {lab6(ub[k])}') for k in range(5)]
    ax.legend(handles=hs, title='Events per 100 km²', loc='lower left', bbox_to_anchor=(-0.02, -0.03), frameon=False,
              fontsize=8, title_fontsize=8.5, handlelength=1.6, handleheight=0.9, labelspacing=0.22, alignment='left')
    ax.set_title('b) Kernel density of the fire events', loc='left', fontsize=8.5, pad=2)
    rc = s4_panel(axs[1, 0], mun.NM_MUN.map(mt.CO2).fillna(0).values, RAMPS['CO2'], 'CO$_2$ (t yr$^{-1}$)',
                  'c) CO$_2$ per municipality')
    rp = s4_panel(axs[1, 1], mun.NM_MUN.map(mt.PM25).fillna(0).values, RAMPS['PM25'], 'PM$_{2.5}$ (t yr$^{-1}$)',
                  'd) PM$_{2.5}$ per municipality')
    scale_bar(axs[1, 1])
    fig.savefig(os.path.join(OUT, 'Fig_EST_v12_maps2025_S4style.png'), dpi=DPI)
    plt.close(fig)
    print('S4-style maps: events', ra, '| KDE upper limits', [round(float(b), 1) for b in ub], 'pixels', len(vals),
          'max', round(float(np.nanmax(Z)), 1), '| CO2', rc, '| PM2.5', rp)


for _w, _f in (("maps", fig_maps), ("climate", fig_climate), ("area", fig_area), ("maps_s4", fig_maps_s4)):
    if _w in WHICH:
        _f()
