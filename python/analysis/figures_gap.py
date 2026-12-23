#!/usr/bin/env python3
"""figures_gap.py - figure of the 2024-2025 near-real-time (NRT) data gap (Figure S6 of the Supporting Information of
the ES&T manuscript). Each of the two keys has a title, and both are under panel (c), one under the other, from the
left edge of the axes, with one entry per line.
Drawn from the files of this inventory only:
  (a), (b) daily CO2 of Santa Catarina in 2024 and 2025 from the NRT records of this inventory (FINN v2.5.1;
      data/derived/finn_sc_records_2003_2025.csv.gz, MODIS+VIIRS); grey: days without an NRT file in
      the NCAR repository (results/FINN_check/out/nrt_coverage.csv, checked on 17 Nov 2026);
  (c) annual CO2 of the state, 2012-2025 (results/tables/series_state_all_products.csv, MODIS+VIIRS), with the 2024
      and 2025 totals expected with the missing days filled: median and interquartile range of the share of the same
      dates in the other years (results/FINN_check/v9_analysis/expected_totals_2024_2025.csv).
6.5 in wide, 400 dpi, no text below 8 pt. Usage: FINN_SC=<repo> python3 figures_gap.py <out_dir> [en|ems]
(ems: wording for another paper, where the records are named after the FINN_SC repository)"""
import os, sys
import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

R = os.environ['FINN_SC']
OUT = sys.argv[1]
LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
WHO = 'FINN_SC records' if LANG == 'ems' else 'This inventory'
INK, MUTED, ORANGE, GREY = '#0b0b0b', '#52514e', '#eb6834', '#d9d8d2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.edgecolor': '#b5b4ae', 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.titlesize': 8.5})
rec = pd.read_csv(os.path.join(R, 'data', 'derived', 'finn_sc_records_2003_2025.csv.gz'),
                  usecols=['year', 'sensor', 'version', 'DAY', 'CO2'])
rec = rec[(rec.sensor == 'MODIS+VIIRS') & rec.year.isin([2024, 2025])]
rec['date'] = pd.to_datetime(rec.year.astype(str) + '-01-01') + pd.to_timedelta(rec.DAY - 1, unit='D')
daily = rec.groupby('date').CO2.sum()
cov = pd.read_csv(os.path.join(R, 'results', 'FINN_check', 'out', 'nrt_coverage.csv'), parse_dates=['date'])
cov['nrt_file'] = cov.locations.fillna('').str.strip() != ''
S = pd.read_csv(os.path.join(R, 'results', 'tables', 'series_state_all_products.csv'))
S = S[(S.sensor == 'MODIS+VIIRS') & S.year.between(2012, 2025)].set_index('year')
E = pd.read_csv(os.path.join(R, 'results', 'FINN_check', 'v9_analysis', 'expected_totals_2024_2025.csv'))
E = E[E.variable == 'CO2'].set_index('year')
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
# checks against the tables of the manuscript
assert abs(daily[daily.index.year == 2024].sum() - S.CO2[2024]) < 1 and abs(daily[daily.index.year == 2025].sum() - S.CO2[2025]) < 1
assert daily.index.isin(cov.loc[~cov.nrt_file, 'date']).sum() == 0          # no record on a day without a file

fig = plt.figure(figsize=(6.5, 6.4), dpi=400)
gs = fig.add_gridspec(3, 1, height_ratios=[1, 1, 1.25], hspace=0.42)
info = {}
for k, y in enumerate((2024, 2025)):
    ax = fig.add_subplot(gs[k])
    c = cov[cov.date.dt.year == y].set_index('date')
    d = daily.reindex(c.index, fill_value=0.0)
    miss = c.index[~c.nrt_file]
    for t in miss:
        ax.axvspan(t - pd.Timedelta(hours=12), t + pd.Timedelta(hours=12), color=GREY, lw=0, zorder=0)
    ax.plot(d.index, d.where(c.nrt_file) / 1e3, color=ORANGE, lw=0.8, zorder=3)
    ax.set_xlim(pd.Timestamp(f'{y}-01-01'), pd.Timestamp(f'{y}-12-31'))
    ax.set_ylim(0, 220)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: MON[mdates.num2date(v).month - 1]))
    ax.set_ylabel('CO$_2$ (kt day$^{-1}$)')
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    ax.grid(axis='y', color='#ecebe6', lw=0.5)
    jas = int(((miss.month >= 7) & (miss.month <= 9)).sum())
    info[y] = (len(miss), jas, round(d.sum() / 1e6, 3))
    ax.set_title(f'{"a" if k == 0 else "b"}) {y}: daily CO$_2$ of Santa Catarina', loc='left', color=INK)
    txt = f'{len(miss)} day{"s" if len(miss) != 1 else ""} without an NRT file'
    if y == 2024:
        txt += f' ({jas} from July to September)'
    ax.text(0.008, 0.97, txt, transform=ax.transAxes, ha='left', va='top', color=INK)
    if k == 0:
        hs = [Line2D([], [], color=ORANGE, lw=1.2, label=f'{WHO} (NRT files, FINN v2.5.1)'),
              Patch(facecolor=GREY, edgecolor='none', label='day without an NRT file')]
        hs_daily = hs                                   # drawn under panel (c), with the key of that panel
ax = fig.add_subplot(gs[2])
yrs = S.index.values
ax.axvspan(2023.5, 2025.5, color='#f4f3ef', lw=0, zorder=0)
ax.bar(yrs, S.CO2 / 1e6, width=0.6, color=ORANGE, zorder=2)
for y in (2024, 2025):
    e = E.loc[y]
    ax.errorbar([y], [e.clim_expected_median / 1e6],
                yerr=[[(e.clim_expected_median - e.clim_expected_q25) / 1e6], [(e.clim_expected_q75 - e.clim_expected_median) / 1e6]],
                fmt='o', color=INK, ms=3.5, capsize=2.5, lw=0.9, zorder=4)
ax.text(2024.5, 6.75, 'NRT years', ha='center', va='top', color=MUTED)
ax.set_xlim(2011.4, 2025.6); ax.set_ylim(0, 7.0); ax.set_xticks(yrs)
ax.set_ylabel('CO$_2$ (Mt yr$^{-1}$)')
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:.0f}'))
ax.set_title('c) Annual CO$_2$ of Santa Catarina', loc='left', color=INK)
for sp in ('top', 'right'):
    ax.spines[sp].set_visible(False)
ax.grid(axis='y', color='#ecebe6', lw=0.5)
hs = [Patch(facecolor=ORANGE, label=f'{WHO} (FINN v2.5 to 2021, v2.5.1 in 2022–2023, NRT in 2024–2025)'),
      Line2D([], [], color=INK, marker='o', ms=3.5, lw=0.9,
             label='Expected with the missing days filled: share of the same dates in the other years, median and IQR')]
kw = dict(loc='upper left', frameon=False, ncol=1, handlelength=1.6, labelspacing=0.3, borderaxespad=0, borderpad=0,
          alignment='left', title_fontproperties={'size': 8, 'weight': 'bold'})
k1 = ax.legend(handles=hs_daily, title='Daily CO$_2$ and NRT files (panels a and b)', bbox_to_anchor=(0.0, -0.165), **kw)
ax.add_artist(k1)
fig.canvas.draw()                                      # the second key starts under the first one
y1 = ax.transAxes.inverted().transform(k1.get_window_extent().p0)[1]
ax.legend(handles=hs, title='Annual CO$_2$ (panel c)', bbox_to_anchor=(0.0, y1 - 0.05), **kw)
name = 'EST_FigS6_nrt_gap_2024_2025.png' if LANG == 'en' else f'Fig_gap_2024_2025_{LANG}.png'
fig.savefig(os.path.join(OUT, name), dpi=400, bbox_inches='tight', pad_inches=0.03)
plt.close(fig)
print(name, '| (days without a file, of them Jul-Sep, CO2 Mt):', info,
      '| expected 2024 median and IQR (Mt):', round(E.loc[2024].clim_expected_median / 1e6, 2),
      round(E.loc[2024].clim_expected_q25 / 1e6, 2), round(E.loc[2024].clim_expected_q75 / 1e6, 2))
