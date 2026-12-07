#!/usr/bin/env python3
"""figures_gap_v12.py - round 12 (18 Nov 2026): figure of the 2024-2025 near-real-time (NRT) data gap and of the
product versions, redrawn from the Colab outputs of the FINN_SC check (results/FINN_check; files only read):
  (a), (b) daily CO2 of 2024 and 2025 on the 753 cells of 0.1 degree entirely inside Santa Catarina: NRT records of
      this inventory (FINN v2.5.1) and final FINNv2.9.1 grids (GDEX d312009); grey: days without an NRT file
      (out_v291/gridded_daily.csv: nrt_int_CO2, grid_int_CO2, nrt_file);
  (c) annual CO2 of the state, 2012-2025: this inventory (FINN_SC records) and the final gridded files (FINN v2.5 to
      2023, FINNv2.9.1 2024-2025; cells weighted by their area fraction inside the state)
      (out_v291/gridded_series_2012_2025.csv), with the 2024 and 2025 totals expected with the missing days filled
      (v9_analysis/expected_totals_2024_2025.csv: median and interquartile range of the share of the same dates in
      the other years; same-year FINNv2.9.1 share).
6.5 in wide, 400 dpi, no text below 8 pt. Usage: FINN_SC=<repo> python3 figures_gap_v12.py <out_dir> en|pt|ems"""
import os, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

CHK = os.path.join(os.environ['FINN_SC'], 'results', 'FINN_check')
OUT, LANG = sys.argv[1], sys.argv[2]
PT = LANG == 'pt'
EMS = LANG == 'ems'   # EM&S paper: the records are named after the FINN_SC repository, not 'this inventory'
L = lambda en, pt: pt if PT else (en.replace('This inventory', 'FINN_SC records') if (EMS and isinstance(en, str)) else en)  # noqa: E731
dec = lambda v, d: (f'{v:.{d}f}'.replace('.', ',') if PT else f'{v:.{d}f}')  # noqa: E731
INK, MUTED, ORANGE, BLUE, GREY = '#0b0b0b', '#52514e', '#eb6834', '#2a78d6', '#d9d8d2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.edgecolor': '#b5b4ae', 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.titlesize': 8.5})

D = pd.read_csv(os.path.join(CHK, 'out_v291', 'gridded_daily.csv'), parse_dates=['date'])
S = pd.read_csv(os.path.join(CHK, 'out_v291', 'gridded_series_2012_2025.csv'))
S = S[S.species == 'CO2'].set_index('year')
E = pd.read_csv(os.path.join(CHK, 'v9_analysis', 'expected_totals_2024_2025.csv'))
E = E[E.variable == 'CO2'].set_index('year')
A = pd.read_csv(os.path.join(CHK, 'v9_analysis', 'nrt_vs_v291_daily_agreement.csv')).set_index('year')
MON = L(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'])

fig = plt.figure(figsize=(6.5, 6.9), dpi=400)
gs = fig.add_gridspec(3, 1, height_ratios=[1, 1, 1.25], hspace=0.42)
checks = {}
for k, y in enumerate((2024, 2025)):
    ax = fig.add_subplot(gs[k])
    d = D[D.year == y].sort_values('date')
    miss = d[~d.nrt_file].date
    for t in miss:
        ax.axvspan(t - pd.Timedelta(hours=12), t + pd.Timedelta(hours=12), color=GREY, lw=0, zorder=0)
    ax.plot(d.date, d.grid_int_CO2 / 1e3, color=BLUE, lw=0.8, zorder=2)
    ax.plot(d.date, d.nrt_int_CO2.where(d.nrt_file) / 1e3, color=ORANGE, lw=0.8, zorder=3)
    ax.set_xlim(pd.Timestamp(f'{y}-01-01'), pd.Timestamp(f'{y}-12-31'))
    ax.set_ylim(0, 200)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: MON[mdates.num2date(v).month - 1]))
    ax.set_ylabel(L('CO$_2$ (kt day$^{-1}$)', 'CO$_2$ (mil t dia$^{-1}$)'))
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    ax.grid(axis='y', color='#ecebe6', lw=0.5)
    n_miss = len(miss)
    share = 100 * d[~d.nrt_file].grid_int_CO2.sum() / d.grid_int_CO2.sum()
    r = np.corrcoef(d[d.nrt_file].nrt_int_CO2, d[d.nrt_file].grid_int_CO2)[0, 1]
    checks[y] = (n_miss, round(share, 1), round(r, 3))
    assert abs(r - A.loc[y, 'pearson_daily']) < 1e-9 and n_miss == A.loc[y, 'days_without']
    title = (L('a) 2024: daily CO$_2$ on the 753 cells of 0.1° entirely inside Santa Catarina',
               'a) 2024: CO$_2$ diário nas 753 células de 0,1° inteiramente dentro de Santa Catarina') if k == 0 else
             L('b) 2025: the same cells', 'b) 2025: as mesmas células'))
    ax.set_title(title, loc='left', color=INK)
    days_txt = L(f'{n_miss} days without an NRT file ({dec(share, 1)}% of the FINNv2.9.1 CO$_2$)\n'
                 f'daily r = {dec(r, 3)} on the {int(A.loc[y, "days_with_nrt_file"])} days with a file',
                 f'{n_miss} dias sem arquivo NRT ({dec(share, 1)}% do CO$_2$ do FINNv2.9.1)\n'
                 f'r diário = {dec(r, 3)} nos {int(A.loc[y, "days_with_nrt_file"])} dias com arquivo')
    if n_miss == 1:
        days_txt = days_txt.replace('days', 'day').replace('dias sem', 'dia sem')
    ax.text(0.008, 0.97, days_txt, transform=ax.transAxes, ha='left', va='top', color=INK, linespacing=1.3)
    if k == 0:
        hs = [Line2D([], [], color=ORANGE, lw=1.2, label=L('This inventory (NRT files, FINN v2.5.1)',
                                                             'Este inventário (arquivos NRT, FINN v2.5.1)')),
              Line2D([], [], color=BLUE, lw=1.2, label=L('FINNv2.9.1 (final grids)', 'FINNv2.9.1 (grades finais)')),
              Patch(facecolor=GREY, edgecolor='none', label=L('No NRT file', 'Sem arquivo NRT'))]
        ax.legend(handles=hs, loc='lower left', bbox_to_anchor=(0.0, 1.13), ncol=3, frameon=False, handlelength=1.6,
                  borderaxespad=0, columnspacing=1.2)

# (c) annual series by product
ax = fig.add_subplot(gs[2])
yrs = S.index.values
w = 0.38
ax.axvspan(2023.5, 2025.5, color='#f4f3ef', lw=0, zorder=0)
ax.bar(yrs - w / 2, S.texts_State / 1e6, width=w, color=ORANGE, zorder=2)
ax.bar(yrs + w / 2, S.grid_State_cell_fraction / 1e6, width=w, color=BLUE, zorder=2)
for y in (2024, 2025):
    e = E.loc[y]
    ax.errorbar([y - w / 2], [e.clim_expected_median / 1e6],
                yerr=[[(e.clim_expected_median - e.clim_expected_q25) / 1e6], [(e.clim_expected_q75 - e.clim_expected_median) / 1e6]],
                fmt='o', color=INK, ms=3.5, capsize=2.5, lw=0.9, zorder=4)
    ax.plot([y - w / 2], [e.sameyear_expected / 1e6], marker='D', ms=4, mfc='white', mec=INK, mew=0.9, ls='none', zorder=5)
ax.text(2024.5, 6.75, L('NRT years', 'anos com NRT'), ha='center', va='top', color=MUTED)
ax.set_xlim(2011.4, 2025.6); ax.set_ylim(0, 7.0); ax.set_xticks(yrs)
ax.set_ylabel(L('CO$_2$ (Mt yr$^{-1}$)', 'CO$_2$ (milhões de t ano$^{-1}$)'))
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: dec(v, 0)))
ax.set_title(L('c) Annual CO$_2$ of Santa Catarina by product', 'c) CO$_2$ anual de Santa Catarina por produto'), loc='left', color=INK)
for sp in ('top', 'right'):
    ax.spines[sp].set_visible(False)
ax.grid(axis='y', color='#ecebe6', lw=0.5)
hs = [Patch(facecolor=ORANGE, label=L('This inventory (FINN v2.5 to 2021, v2.5.1 in 2022–2023, NRT in 2024–2025)',
                                      'Este inventário (FINN v2.5 até 2021, v2.5.1 em 2022–2023, NRT em 2024–2025)')),
      Patch(facecolor=BLUE, label=L('Final gridded files (FINN v2.5 to 2023, FINNv2.9.1 in 2024–2025)',
                                    'Arquivos finais em grade (FINN v2.5 até 2023, FINNv2.9.1 em 2024–2025)')),
      Line2D([], [], color=INK, marker='o', ms=3.5, lw=0.9,
             label=L('Expected with the missing days filled: other years, median and IQR',
                     'Esperado com os dias faltantes preenchidos: outros anos, mediana e IIQ')),
      Line2D([], [], color=INK, marker='D', ms=4, mfc='white', ls='none',
             label=L('Expected with the missing days filled: same-year FINNv2.9.1 share',
                     'Esperado com os dias faltantes preenchidos: parcela do FINNv2.9.1 no mesmo ano'))]
ax.legend(handles=hs, loc='upper left', bbox_to_anchor=(0.0, -0.11), frameon=False, ncol=1, handlelength=1.6,
          labelspacing=0.3, borderaxespad=0)
name = f'Fig_gap_2024_2025_{LANG}.png'
fig.savefig(os.path.join(OUT, name), dpi=400, bbox_inches='tight', pad_inches=0.03)
plt.close(fig)
print(name, '| missing days, share of FINNv2.9.1 CO2 (%), daily r:', checks)
print('state CO2 (Mt) inventory 2024/2025:', round(S.texts_State[2024] / 1e6, 2), round(S.texts_State[2025] / 1e6, 2),
      '| FINNv2.9.1:', round(S.grid_State_cell_fraction[2024] / 1e6, 2), round(S.grid_State_cell_fraction[2025] / 1e6, 2),
      '| expected 2024 median, IQR, same-year:', round(E.loc[2024].clim_expected_median / 1e6, 2),
      round(E.loc[2024].clim_expected_q25 / 1e6, 2), round(E.loc[2024].clim_expected_q75 / 1e6, 2),
      round(E.loc[2024].sameyear_expected / 1e6, 2))
