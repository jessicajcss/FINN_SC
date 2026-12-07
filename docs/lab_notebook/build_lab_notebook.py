#!/usr/bin/env python3
"""build_lab_notebook.py - writes the FINN_SC lab notebook in English and Brazilian Portuguese:

    docs/lab_notebook.md, docs/lab_notebook.pt-BR.md     the notebook (GitHub renders it)
    docs/lab_notebook/fig/*.svg                           its figures, one standalone SVG per figure and language
    docs/lab_notebook/LAB_NOTEBOOK_FINN_SC_en.pdf, _pt.pdf  with --pdf

Every number of the text is read here from a file of this repository (results/tables/, results/FINN_check/,
results/brain_2019/, results/brain_2020/, data/external/) and the file is named next to the number in the text. Dates
and facts that are not in a table (NCAR README entries, FINN wiki, download date of the 2024 near-real-time files) are
quoted from docs/finn_2024_2025_check.md.

Usage, from the repository root:
    python docs/lab_notebook/build_lab_notebook.py          # Markdown and SVG (standard library only)
    python docs/lab_notebook/build_lab_notebook.py --pdf    # also the PDFs (needs the packages markdown and weasyprint)
"""
import csv
import datetime as dt
import html
import math
import re
import statistics
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent      # docs/lab_notebook
DOCS = HERE.parent                          # docs
ROOT = DOCS.parent                          # repository root
FIGDIR = HERE / 'fig'
T = ROOT / 'results' / 'tables'
FC = ROOT / 'results' / 'FINN_check'
E = html.escape


# ------------------------------------------------------------------------------------------------------------ numbers
def rows(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return sab / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def numbers():
    n = {}
    sc = [r for r in rows(T / 'state_counts.csv') if r['sensor'] == 'MODIS+VIIRS' and 2012 <= int(r['year']) <= 2025]
    r25 = next(r for r in sc if r['year'] == '2025')
    for k in ('records', 'detections', 'events', 'events_screened'):
        n[k] = int(r25[k])
    scr = {int(r['year']): int(r['events_screened']) for r in sc}
    n['scr_min_y'] = min(scr, key=scr.get)
    n['scr_max_y'] = max(scr, key=scr.get)
    n['scr_min'], n['scr_max'] = scr[n['scr_min_y']], scr[n['scr_max_y']]
    fl = {int(r['year']): int(r['flagged_events']) for r in sc}
    n['flag_max_y'] = max(fl, key=fl.get)
    n['flag_max'], n['flag_min'] = fl[n['flag_max_y']], min(fl.values())
    s = n['events_screened']
    n['pct_records'] = 100 * (n['records'] / s - 1)
    n['pct_detections'] = 100 * (n['detections'] / s - 1)
    n['pct_unscreened'] = 100 * (n['events'] / s - 1)
    mk = [r for r in rows(T / 'mann_kendall.csv') if r['period'] == '2012-2025']
    n['mk_pmin'] = min(float(r['p']) for r in mk)
    ve = [r for r in rows(T / 'viirs_effect.csv') if r['version'] == 'v2.5']
    n['vi_y0'], n['vi_y1'] = min(int(r['year']) for r in ve), max(int(r['year']) for r in ve)
    ev, co = [float(r['events_ratio']) for r in ve], [float(r['CO2_inc_pct']) for r in ve]
    n['vi_ev0'], n['vi_ev1'], n['vi_co0'], n['vi_co1'] = min(ev), max(ev), min(co), max(co)
    me = {r['mesorregiao']: float(r['CO2']) for r in rows(T / 'mesoregion_2025.csv')}
    tot = sum(me.values())
    n['serrana'] = 100 * me['Serrana'] / tot
    n['serrana_oeste'] = 100 * (me['Serrana'] + me['Oeste Catarinense']) / tot
    lc = {(r['group'], r['mesorregiao']): float(r['pct_of_group']) for r in rows(T / 'landcover2019_mesoregion.csv')}
    n['serrana_grass'], n['oeste_crop'] = lc['grass', 'Serrana'], lc['crop', 'Oeste Catarinense']
    mb = rows(T / 'mapbiomas_state.csv')
    ra = [float(r['ratio']) for r in mb]
    n['mb_med'], n['mb_min'], n['mb_max'], n['mb_n'] = statistics.median(ra), min(ra), max(ra), len(mb)
    n['mb_y0'], n['mb_y1'] = min(int(r['year']) for r in mb), max(int(r['year']) for r in mb)
    fa, ma = [float(r['finn']) for r in mb], [float(r['mb']) for r in mb]
    n['mb_r'], n['mb_rho'] = pearson(fa, ma), pearson(ranks(fa), ranks(ma))
    mc = rows(T / 'mcd64a1_comparison_state.csv')
    rc = [float(r['finn_over_mcd']) for r in mc]
    n['mc_med'], n['mc_min'], n['mc_max'] = statistics.median(rc), min(rc), max(rc)
    n['mc_y0'], n['mc_y1'] = min(int(r['year']) for r in mc), max(int(r['year']) for r in mc)
    cc = {(r['resposta'], r['preditor']): r for r in rows(T / 'climate_correlations.csv')}
    n['cl_events'] = float(cc['eventos', 'precip_mm_fs']['rho'])
    n['cl_area'] = float(cc['area_FINN', 'precip_mm_fs']['rho'])
    n['cl_co2'] = float(cc['CO2', 'precip_mm_fs']['rho'])
    ph = [float(cc[k, 'precip_mm_fs']['p_holm']) for k in ('eventos', 'area_FINN', 'CO2')]
    n['cl_holm0'], n['cl_holm1'] = min(ph), max(ph)
    n['cl_n'] = int(cc['eventos', 'precip_mm_fs']['n'])
    ef = rows(T / 'emission_factor_check.csv')
    er = [float(r['ratio']) for r in ef]
    n['ef_min'], n['ef_max'], n['ef_n'] = min(er), max(er), len(ef)
    rl = {r['dominant']: r for r in rows(T / 'recurrence_by_landcover.csv')}
    n['rc_grass'], n['rc_forest'] = float(rl['grassland']['pct_R_ge7']), float(rl['forest']['pct_R_ge7'])
    ls = {(r['resposta'], r['cobertura']): float(r['rho']) for r in rows(T / 'landcover_spearman.csv')}
    n['lc_silv'], n['lc_forest'] = ls['ev_1225_100km2_yr', 'silviculture'], ls['ev_1225_100km2_yr', 'forest']
    lq = {r['source']: float(r['CO2_t']) for r in rows(ROOT / 'data' / 'external' / 'legacy_finn15_lcqar_2020.csv')}
    n['lq_finn15'], n['lq_lcqar'] = lq['finn15_sc_records'] / 1e6, lq['lcqar_2022_report'] / 1e6
    fc = rows(T / 'finn15_2002_2020_correction.csv')
    sh = [float(r['CO2_continuation_share']) for r in fc]
    n['fc_min'], n['fc_max'] = 100 * min(sh), 100 * max(sh)
    n['fc_y0'], n['fc_y1'] = min(int(r['year']) for r in fc), max(int(r['year']) for r in fc)
    ss = next(r for r in rows(T / 'series_state_all_products.csv') if r['year'] == '2020' and r['sensor'] == 'MODIS+VIIRS')
    n['v25_2020'] = float(ss['CO2']) / 1e6
    for y in (2019, 2020):
        a = {r['']: r for r in rows(ROOT / 'results' / f'brain_{y}' / 'tables' / 'annual_totals_and_ratios.csv')}
        n[f'br{y}'] = float(a['FINN v2.5 MODIS+VIIRS / BRAIN | R2']['CO'])
        m = next(r for r in rows(ROOT / 'results' / f'brain_{y}' / 'tables' / 'municipal_statistics.csv')
                 if r['product'] == 'FINN v2.5 MODIS+VIIRS' and r['species'] == 'CO')
        n[f'brm{y}'] = float(m['spearman'])
    pc = next(r for r in rows(ROOT / 'results' / 'brain_2019' / 'tables' / 'processing_checks.csv')
              if r['dataset'] == 'FINN v1.5 annual file')
    n['br_cd'], n['br_cd_brain'], n['br_factor'] = int(pc['cell_days_both']), int(pc['cell_days_BRAIN']), float(pc['ratio_median'])
    # checks of the 2024-2025 files (notebooks/finn_check)
    miss = sorted(r['date'] for r in rows(FC / 'out' / 'nrt_coverage.csv') if not (r['locations'] or '').strip())
    n['missing'] = miss
    n['miss24'], n['miss25'] = sum(d.startswith('2024') for d in miss), sum(d.startswith('2025') for d in miss)
    n['n_nrt'] = 366 + 365 - len(miss)
    with open(FC / 'out' / 'yearly_vs_FINN_SC.csv', encoding='utf-8', newline='') as f:
        yv = list(csv.reader(f))
    rec = {row[0]: row for row in yv if row[1] == 'records'}
    n['rec24'], n['rec25'] = int(float(rec['rebuilt'][2])), int(float(rec['rebuilt'][3]))
    assert all(float(row[2]) == 0 and float(row[3]) == 0 for row in yv if row[0] == 'rel_diff_%')
    g = {(r['year'], r['species']): r for r in rows(FC / 'out_v291' / 'gridded_yearly_2024_2025.csv')}
    for y in ('2024', '2025'):
        n['sh' + y] = float(g[y, 'CO2']['pct_v291_on_days_without_nrt'])
        n['r' + y] = float(g[y, 'CO2']['v291_over_nrt_days_with_nrt'])
        n['v291_' + y] = float(g[y, 'CO2']['v291_SC_cell_fraction']) / 1e6
        n['nrt_' + y] = float(g[y, 'CO2']['nrt_SC_point_in_polygon']) / 1e6
    n['chg_v291'] = 100 * (n['v291_2025'] / n['v291_2024'] - 1)
    ic = {(r['variable'], r['share_statistic_2024']): r for r in rows(FC / 'gap_analysis' / 'gap_implied_changes.csv')}
    n['chg_nrt'] = float(ic['CO2', 'observed']['change_2024_2025_pct'])
    gs = {(r['gap_of'], r['variable']): r for r in rows(FC / 'gap_analysis' / 'gap_summary.csv')}
    n['gap_med'], n['gap_q25'], n['gap_q75'] = (float(gs['2024', 'CO2'][k]) for k in
                                               ('share_median_pct', 'share_q25_pct', 'share_q75_pct'))
    chk = rows(FC / 'out_v291' / 'gridded_check_2012_2023.csv')
    gi, gst = [float(r['grid_over_FINN_SC_interior']) for r in chk], [float(r['grid_State_over_FINN_SC']) for r in chk]
    n['gi0'], n['gi1'], n['gs0'], n['gs1'] = min(gi), max(gi), min(gst), max(gst)
    ja = {(r['days'], r['species']): r for r in rows(FC / 'out_v291' / 'gridded_jan_apr_2024_three_products.csv')}
    k = ('days with an NRT file', 'CO2')
    n['ja1'], n['ja2'], n['ja3'] = (float(ja[k][c]) for c in ('final251_over_NRT', 'v291_over_final251', 'v291_over_NRT'))
    ms = {(r['year'], r['mesorregiao']): r for r in rows(FC / 'out_v291' / 'gridded_mesoregion_2024_2025.csv')}
    n['serr_nrt'], n['serr_v291'] = float(ms['2025', 'Serrana']['nrt_pct']), float(ms['2025', 'Serrana']['v291_pct'])
    gc = rows(FC / 'out_v291' / 'grid_cells_SC.csv')
    n['n_interior'] = sum(r['interior'] == 'True' for r in gc)
    n['n_border'] = sum(r['interior'] != 'True' and float(r['frac_SC']) > 0 for r in gc)
    return n


# ------------------------------------------------------------------------------------------------------------ format
def fi(x, lang):
    s = f'{int(round(x)):,}'
    return s.replace(',', '.') if lang == 'pt' else s


def fd(x, nd, lang, sign=False):
    s = f'{abs(x):,.{nd}f}'
    if lang == 'pt':
        s = s.replace(',', ' ').replace('.', ',').replace(' ', '.')
    if x < 0 and round(abs(x), nd) != 0:
        s = '−' + s
    elif sign and x > 0:
        s = '+' + s
    return s


def floor2(x):
    return math.floor(x * 100) / 100


# ------------------------------------------------------------------------------------------------------------ SVG
C = dict(ink='#1f2933', mute='#52606d', line='#9aa5b1', fire='#c2410c', ember='#f59e0b', grass='#65a30d',
         forest='#166534', crop='#ca8a04', sky='#0369a1', paper='#fffdf8', soft='#fef3e7', gap='#dc2626', ok='#cbd2d9')
SVG_CSS = (".t{font-family:'DejaVu Sans',Helvetica,Arial,sans-serif;fill:#1f2933}.b{font-weight:700;font-size:16px}"
           ".s{font-size:15px}.xs{font-size:12px}.mute{fill:#52606d}.w{fill:#ffffff;font-weight:700}")
MARKER = (f'<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
          f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{C["fire"]}"/></marker>')


def doc(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{E(label)}"><title>{E(label)}</title><style>{SVG_CSS}</style><defs>{MARKER}</defs>'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>' + ''.join(body) + '</svg>\n')


def wrap(t, n):
    out, cur = [], ''
    for wd in t.split():
        if cur and len(cur) + 1 + len(wd) > n:
            out.append(cur)
            cur = wd
        else:
            cur = (cur + ' ' + wd).strip()
    if cur:
        out.append(cur)
    return out


def tx(x, y, t, n, cls='t s', lh=19, anchor='start', maxl=9):
    ls = wrap(t, n)
    assert len(ls) <= maxl, t
    sp = ''.join(f'<tspan x="{x}" dy="{0 if i == 0 else lh}">{E(l)}</tspan>' for i, l in enumerate(ls))
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{sp}</text>', len(ls)


def fig_pipeline(L):
    boxes = L['pipe']
    bw, gap, y = 150, 20, 100
    s = []
    for i, (t, a) in enumerate(boxes):
        x = 10 + i * (bw + gap)
        s.append(f'<rect x="{x}" y="{y}" width="{bw}" height="205" rx="12" fill="{C["paper"]}" stroke="{C["line"]}"/>')
        s.append(tx(x + 10, y + 26, t, 14, 't b', 19, maxl=2)[0])
        s.append(tx(x + 10, y + 72, a, 17, 't s', 19, maxl=7)[0])
        if i < len(boxes) - 1:
            s.append(f'<path d="M{x + bw + 2} {y + 88} l{gap - 6} 0" stroke="{C["fire"]}" stroke-width="3" marker-end="url(#ar)"/>')
    cx = 10 + bw / 2
    s.append(f'<g transform="translate({cx - 30},12)"><rect x="18" y="14" width="24" height="18" rx="3" fill="{C["sky"]}"/>'
             f'<rect x="-6" y="18" width="22" height="10" fill="#7dd3fc"/><rect x="44" y="18" width="22" height="10" fill="#7dd3fc"/>'
             f'<path d="M30 34 L18 76 M30 34 L42 76" stroke="{C["ember"]}" stroke-dasharray="4 3"/></g>')
    cx = 10 + (bw + gap) + bw / 2
    s.append(f'<g transform="translate({cx - 36},16)">' + ''.join(
        f'<rect x="{c * 18}" y="{r * 18}" width="16" height="16" fill="{C["fire"] if (r, c) == (1, 2) else "#e4e7eb"}"/>'
        for r in range(4) for c in range(4)) + '</g>')
    cx = 10 + 2 * (bw + gap) + bw / 2
    s.append(f'<g transform="translate({cx - 36},16)">' + ''.join(
        f'<rect x="{c * 18}" y="{r * 18}" width="16" height="16" fill="{C["fire"] if (r, c) in ((1, 1), (1, 2), (2, 2)) else "#e4e7eb"}"/>'
        for r in range(4) for c in range(4)) +
        f'<path d="M17 17 h36 v36 h-18 v-18 h-18 z" fill="none" stroke="{C["ink"]}" stroke-width="2.5"/></g>')
    cx = 10 + 3 * (bw + gap) + bw / 2
    s.append(f'<g transform="translate({cx - 40},20)"><path d="M10 64 l12 -44 l12 44 z" fill="{C["forest"]}"/>'
             f'<path d="M36 64 q4 -22 8 0 q4 -26 8 0 q4 -18 8 0" fill="none" stroke="{C["grass"]}" stroke-width="3"/>'
             f'<rect x="62" y="48" width="18" height="16" fill="{C["crop"]}"/></g>')
    cx = 10 + 4 * (bw + gap) + bw / 2
    s.append(f'<g transform="translate({cx - 18},14)"><path d="M18 70 C0 54 8 34 18 12 C22 30 36 36 30 56 C34 50 36 44 34 38 '
             f'C44 52 38 68 18 70 z" fill="{C["fire"]}"/><path d="M18 68 C10 60 14 50 18 42 C22 52 28 56 18 68 z" fill="{C["ember"]}"/></g>')
    cx = 10 + 5 * (bw + gap) + bw / 2
    s.append(f'<g transform="translate({cx - 46},18)"><ellipse cx="46" cy="38" rx="44" ry="28" fill="#e4e7eb"/>'
             f'<text x="46" y="44" class="t b" text-anchor="middle">{E(L["gases"])}</text></g>')
    return doc(1010, 318, s, L['pipe_label'])


def fig_units(L, n, lang):
    s = []
    ox, oy, cs = 30, 30, 44
    for r in range(5):
        for c in range(6):
            s.append(f'<rect x="{ox + c * cs}" y="{oy + r * cs}" width="{cs - 2}" height="{cs - 2}" fill="#f1f3f5"/>')
    for r, c in [(1, 1), (1, 2), (2, 2)]:
        s.append(f'<rect x="{ox + c * cs}" y="{oy + r * cs}" width="{cs - 2}" height="{cs - 2}" fill="{C["fire"]}" opacity="0.85"/>')
    s.append(f'<path d="M{ox + cs} {oy + cs} h{2 * cs - 2} v{2 * cs - 2} h-{cs} v-{cs} h-{cs - 2} z" fill="none" stroke="{C["ink"]}" stroke-width="3"/>')
    s.append(f'<path d="M{ox + cs} {oy + 1.5 * cs} h{3 * cs}" stroke="{C["grass"]}" stroke-width="4" stroke-dasharray="7 5"/>')
    s.append(tx(ox, oy + 5 * cs + 26, L['units_cap'], 40, maxl=2)[0])
    y = 40
    for col, (t, a) in zip((C['fire'], C['ink'], C['grass']), L['units']):
        s.append(f'<rect x="340" y="{y - 15}" width="16" height="16" fill="{col}"/><text x="366" y="{y}" class="t b">{E(t)}</text>')
        el, k = tx(366, y + 22, a, 70, maxl=4)
        s.append(el)
        y += 22 + k * 19 + 22
    line = L['units_2025'].format(r=fi(n['records'], lang), d=fi(n['detections'], lang), e=fi(n['events'], lang),
                                  s=fi(n['events_screened'], lang))
    el, k = tx(340, y + 4, line, 64, 't s b', maxl=3)
    s.append(el)
    return doc(1000, max(330, y + 30 + k * 19), s, L['units_label'])


def fig_timeline(L):
    ev = L['timeline']
    h = 150 + len(ev) * 30 + 10
    s = []
    x0, x1 = 40, 960
    d0, d1 = dt.date(2024, 1, 1), dt.date(2026, 12, 31)

    def X(d):
        return x0 + (x1 - x0) * (d - d0).days / (d1 - d0).days
    s.append(f'<line x1="{x0}" y1="90" x2="{x1}" y2="90" stroke="{C["ink"]}" stroke-width="2"/>')
    for y in (2024, 2025, 2026):
        xx = X(dt.date(y, 1, 1))
        s.append(f'<line x1="{xx}" y1="82" x2="{xx}" y2="98" stroke="{C["ink"]}"/><text x="{xx + 4}" y="114" class="t s b">{y}</text>')
    s.append(f'<rect x="{X(dt.date(2024, 1, 1))}" y="58" width="{X(dt.date(2025, 12, 31)) - X(dt.date(2024, 1, 1))}" height="18" fill="{C["ember"]}" opacity="0.5"/>')
    for m in L['_missing']:
        s.append(f'<rect x="{X(dt.date.fromisoformat(m))}" y="58" width="1.8" height="18" fill="{C["gap"]}"/>')
    s.append(f'<text x="{X(dt.date(2024, 1, 1))}" y="48" class="t s">{E(L["timeline_bar"])}</text>')
    for i, (d, who, t) in enumerate(ev):
        d = dt.date.fromisoformat(d)
        col = C['sky'] if who == 'ncar' else C['fire']
        s.append(f'<circle cx="{X(d)}" cy="90" r="9" fill="{col}"/><text x="{X(d)}" y="94" class="t xs w" text-anchor="middle">{i + 1}</text>')
        y = 150 + i * 30
        s.append(f'<circle cx="52" cy="{y - 5}" r="9" fill="{col}"/><text x="52" y="{y - 1}" class="t xs w" text-anchor="middle">{i + 1}</text>'
                 f'<text x="70" y="{y}" class="t s"><tspan font-weight="700">{E(L["date"](d))}</tspan>: {E(t)}</text>')
    s.append(f'<circle cx="790" cy="18" r="7" fill="{C["sky"]}"/><text x="802" y="23" class="t xs">{E(L["who"][0])}</text>'
             f'<circle cx="860" cy="18" r="7" fill="{C["fire"]}"/><text x="872" y="23" class="t xs">{E(L["who"][1])}</text>')
    return doc(1000, h + 6, s, L['timeline_label'])


def fig_calendar(L):
    miss = {dt.date.fromisoformat(x) for x in L['_missing']}
    cs, rh, ox, oy = 14, 18, 46, 34
    span = 31 * cs + 56
    s = []
    for k, y in enumerate((2024, 2025)):
        x0 = ox + k * span
        s.append(f'<text x="{x0}" y="{oy - 12}" class="t b">{y}</text>')
        cnt = 0
        for m in range(1, 13):
            s.append(f'<text x="{x0 - 6}" y="{oy + (m - 1) * rh + 12}" class="t xs" text-anchor="end">{L["months"][m - 1]}</text>')
            d = dt.date(y, m, 1)
            while d.month == m:
                cnt += d in miss
                s.append(f'<rect x="{x0 + (d.day - 1) * cs}" y="{oy + (m - 1) * rh}" width="{cs - 2}" height="{rh - 4}" rx="2" '
                         f'fill="{C["gap"] if d in miss else C["ok"]}"/>')
                d += dt.timedelta(days=1)
        s.append(f'<text x="{x0}" y="{oy + 12 * rh + 22}" class="t s"><tspan fill="{C["gap"]}" font-weight="700">'
                 f'{E(L["days"].format(cnt))}</tspan> {E(L["without"])}</text>')
    return doc(ox + 2 * span, oy + 12 * rh + 44, s, L['calendar_label'])


def fig_cells(L, n, lang):
    cx, cy, cs = 180, 150, 30
    pts = []
    for k in range(40):
        a = 2 * math.pi * k / 40
        r = 105 + 18 * math.sin(3 * a) + 10 * math.cos(5 * a)
        pts.append((cx + 1.35 * r * math.cos(a), cy + 0.95 * r * math.sin(a)))

    def inside(x, y):
        c = False
        for i in range(len(pts)):
            (x1, y1), (x2, y2) = pts[i], pts[i - 1]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
        return c
    s = []
    for i in range(12):
        for j in range(9):
            x, y = i * cs, 15 + j * cs
            corners = [inside(x + a, y + b) for a in (1, cs - 1) for b in (1, cs - 1)]
            col = '#bbf7d0' if all(corners) else ('#fde68a' if any(corners) else '#ffffff')
            s.append(f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" fill="{col}" stroke="#d9dde2"/>')
    s.append('<path d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + f' Z" fill="none" stroke="{C["ink"]}" stroke-width="2.5"/>')
    y = 50
    for col, (a, b) in zip(('#bbf7d0', '#fde68a', '#ffffff'), L['cells']):
        a = a.format(i=fi(n['n_interior'], lang), b=fi(n['n_border'], lang))
        s.append(f'<rect x="400" y="{y - 16}" width="20" height="20" fill="{col}" stroke="{C["line"]}"/><text x="432" y="{y}" class="t b">{E(a)}</text>')
        el, k = tx(432, y + 22, b, 62, maxl=3)
        s.append(el)
        y += 22 + k * 19 + 26
    s.append(tx(400, y + 6, L['cells_note'], 70, 't s mute', maxl=3)[0])
    return doc(1000, 300, s, L['cells_label'])


def fig_checks(L):
    rungs = L['checks']
    s = [f'<line x1="40" y1="10" x2="40" y2="{20 + len(rungs) * 66}" stroke="{C["mute"]}" stroke-width="5"/>'
         f'<line x1="110" y1="10" x2="110" y2="{20 + len(rungs) * 66}" stroke="{C["mute"]}" stroke-width="5"/>']
    for i, (a, b) in enumerate(reversed(rungs)):
        y = 36 + i * 66
        s.append(f'<line x1="40" y1="{y}" x2="110" y2="{y}" stroke="{C["fire"]}" stroke-width="6"/>'
                 f'<text x="132" y="{y - 4}" class="t b">{E(a)}</text>')
        s.append(tx(132, y + 17, b, 98, maxl=2)[0])
    return doc(1000, 30 + len(rungs) * 66 + 10, s, L['checks_label'])


def fig_workflow(L):
    W = L['wf']
    s = []
    top = [W['in'], W['a'], W['rec'], W['b'], W['out'], W['chk']]
    bw, gap, y = 148, 20, 30
    for i, (t, a) in enumerate(top):
        x = 10 + i * (bw + gap)
        fill = C['soft'] if i in (2, 4) else C['paper']
        s.append(f'<rect x="{x}" y="{y}" width="{bw}" height="150" rx="12" fill="{fill}" stroke="{C["line"]}"/>')
        s.append(tx(x + 10, y + 24, t, 15, 't b', 18, maxl=2)[0])
        s.append(tx(x + 10, y + 66, a, 18, 't xs', 16, maxl=6)[0])
        if i < len(top) - 1:
            s.append(f'<path d="M{x + bw + 2} {y + 75} l{gap - 6} 0" stroke="{C["fire"]}" stroke-width="3" marker-end="url(#ar)"/>')
    y2 = 230
    for t, a, x in ((*W['nb'], 10 + (bw + gap)), (*W['gee'], 10 + 3 * (bw + gap))):
        s.append(f'<rect x="{x}" y="{y2}" width="{2 * bw + gap}" height="114" rx="12" fill="#f0f9ff" stroke="{C["line"]}"/>')
        s.append(tx(x + 10, y2 + 24, t, 34, 't b', 18, maxl=1)[0])
        s.append(tx(x + 10, y2 + 50, a, 44, 't xs', 16, maxl=4)[0])
    xr = 10 + 2 * (bw + gap) + bw / 2        # records -> notebooks
    s.append(f'<path d="M{xr} {y + 152} L{xr} {y2 - 4}" fill="none" stroke="{C["sky"]}" stroke-width="2.5" marker-end="url(#ar)"/>')
    xb = 10 + 3 * (bw + gap) + bw / 2        # gee tables -> route B
    s.append(f'<path d="M{xb} {y2 - 2} L{xb} {y + 156}" fill="none" stroke="{C["sky"]}" stroke-width="2.5" marker-end="url(#ar)"/>')
    s.append(tx(10, y2 + 144, W['note'], 120, 't xs mute', 16, maxl=2)[0])
    return doc(1010, y2 + 176, s, L['wf_label'])


def fig_logic(L):
    rows_ = L['logic']
    rh = 76
    s = []
    for i, (a, b, c) in enumerate(rows_):
        y = 10 + i * rh
        head = i == 0
        for k, (t, x, wdt) in enumerate(((a, 10, 300), (b, 340, 300), (c, 670, 320))):
            fill = C['soft'] if head else (C['paper'] if k < 2 else '#ecfdf5')
            s.append(f'<rect x="{x}" y="{y}" width="{wdt}" height="{rh - 12}" rx="10" fill="{fill}" stroke="{C["line"]}"/>')
            s.append(tx(x + 12, y + 24, t, 34 if k < 2 else 37, 't b' if head else 't s', 18, maxl=3)[0])
            if k < 2 and not head:
                s.append(f'<path d="M{x + wdt + 4} {y + 30} l18 0" stroke="{C["fire"]}" stroke-width="2.5" marker-end="url(#ar)"/>')
    y = 10 + len(rows_) * rh
    s.append(f'<rect x="10" y="{y}" width="980" height="78" rx="10" fill="#fff7ed" stroke="{C["fire"]}"/>')
    s.append(tx(24, y + 24, L['logic_decision'], 112, 't s', 20, maxl=3)[0])
    return doc(1000, y + 90, s, L['logic_label'])


# ------------------------------------------------------------------------------------------------------------ labels
def date_en(d):
    return d.strftime('%d %b %Y').lstrip('0')


MESES = 'jan fev mar abr mai jun jul ago set out nov dez'.split()


def date_pt(d):
    return f'{d.day} {MESES[d.month - 1]}. {d.year}'


def labels(n, lang):
    I = lambda x: fi(x, lang)  # noqa: E731
    D = lambda x, nd, sign=False: fd(x, nd, lang, sign)  # noqa: E731
    if lang == 'en':
        return dict(
            date=date_en, _missing=n['missing'],
            pipe=[('1. A satellite sees heat', 'MODIS (1 km) and VIIRS (375 m) flag hot pixels'),
                  ('2. Detection', 'one hot pixel on one day'),
                  ('3. Fire event', 'detections of the same day merged into a polygon; 1 km² per MODIS and 0.14 km² per VIIRS detection'),
                  ('4. What burned?', 'land cover (forest, grassland, crops) and its fuel load'),
                  ('5. Biomass burned', 'area × fuel load × fraction that burns'),
                  ('6. Emissions', 'biomass × emission factor = tonnes of CO₂, CO, PM₂.₅')],
            gases='CO₂ · CO · PM', pipe_label='From a hot pixel to tonnes of CO2',
            units=[('Detection', 'One hot pixel on one day (year + day + FIREID). Here: 3 detections.'),
                   ('Fire event', 'The daily polygon of touching detections (year + day + POLYID). Here: 1 event, the unit counted in the published tables.'),
                   ('Record', 'One line of the FINN file: the piece of a polygon in one vegetation type. The dashed line splits this event between two types, so it takes more than one line.')],
            units_cap='One day, one place: three hot pixels.',
            units_2025='In 2025: {r} records → {d} detections → {e} events → {s} events after removing persistent heat sources.',
            units_label='Records, detections and fire events',
            timeline=[('2024-01-01', 'ncar', 'NCAR README: daily FINN v2.5 near-real-time (NRT) files begin'),
                      ('2025-01-30', 'ncar', 'NCAR README: NRT production resumed after a pause'),
                      ('2025-03-22', 'ncar', 'final per-fire files for January–April 2024 (2024_FINNv2final/)'),
                      ('2025-05-30', 'us', 'the 2024 NRT files are downloaded for FINN_SC'),
                      ('2025-09-16', 'ncar', 'FINNv2.6 files for January–April 2024 (NEIVA emission factors)'),
                      ('2026-10-30', 'ncar', 'FINN wiki (last update): FINNv2.9.1 for 2024–2025 on NCAR GDEX'),
                      ('2026-11-17', 'us', 'checks in Google Colab (notebooks/finn_check/)'),
                      ('2026-11-18', 'us', 'notebooks updated: NRT option from 2024 on; reader of the FINNv2.9.1 per-fire archives')],
            timeline_bar='NRT files used by FINN_SC for 2024–2025; red ticks: days without a file',
            who=('NCAR', 'this work'), timeline_label='FINN products for 2024-2025 and the dates of this work',
            months='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), days='{} days', without='without a file',
            calendar_label='Days without a near-real-time file in 2024 and 2025',
            cells=[('Interior cell ({i} in Santa Catarina)', 'Entirely inside the state: grid and records are compared exactly.'),
                   ('Border cell ({b})', 'Partly outside: state totals count only the fraction of its area inside.'),
                   ('Outside cell', 'Not used.')],
            cells_note='Schematic. The real grid has 0.1° cells, about 11 km wide.', cells_label='Interior and border cells',
            checks=[('Unit and regression tests', 'python -m pytest -q tests (the README lists the expected result: 96 passed)'),
                    ('Published outputs fixed by fingerprint', 'tools/verify_manifest.py compares 107 outputs with results/MANIFEST.sha256'),
                    ('Raw files rebuild the records', f'tests/test_route_a.py: 2,341 records of 1 Jan to 28 May 2025; finn_check: {I(n["rec24"] + n["rec25"])} of {I(n["rec24"] + n["rec25"])} records of 2024–2025'),
                    ('Model constants come back out of the files', f'implied emission factors = Wiedinmyer et al. (2023), Table 4, within {D(n["ef_min"], 4)}–{D(n["ef_max"], 4)}'),
                    ('Other products agree where they should', f'gridded FINN v2.5 = FINN_SC records ({D(n["gi0"], 3)}–{D(n["gi1"], 3)}); 2020 state inventory = FINN v1.5 records ({D(n["lq_lcqar"], 2)} and {D(n["lq_finn15"], 2)} Mt CO₂)')],
            checks_label='Ladder of checks',
            wf=dict(**{'in': ('Inputs', 'FINN files of NSF NCAR; IBGE 2024 municipal grid (data/inputs/)'),
                       'a': ('Route A', 'python/00 to 02 and 06 (R/00 to 05 in R): download, units, clip, records'),
                       'rec': ('Records', 'data/derived/ finn_sc_records_ 2003_2025.csv.gz'),
                       'b': ('Route B', 'python/ run_analysis.py runs the scripts of python/ analysis/ and R/analysis/'),
                       'out': ('Outputs', 'results/tables/, results/figures/, results/logs/'),
                       'chk': ('Checks', 'tests/ (pytest) and tools/ verify_manifest.py')},
                    gee=('gee/ (Earth Engine, Colab)', 'MapBiomas, MCD64A1, ERA5-Land and ONI tables written to data/external/, read by route B'),
                    nb=('notebooks/ (Colab)', 'BRAIN comparison (results/brain_2019/, brain_2020/) and finn_check (results/FINN_check/), reading the records'),
                    note='Route A rebuilds the records from the raw FINN files; route B reproduces every published table, statistic and figure offline from the archived records.'),
            wf_label='Workflow of the repository',
            logic=[('Question', 'Test', 'Answer'),
                   ('Did FINN_SC read the NRT files correctly?', f'Rebuild 2024–2025 from the {I(n["n_nrt"])} daily files', f'Yes: {I(n["rec24"] + n["rec25"])} of {I(n["rec24"] + n["rec25"])} records identical'),
                   ('Are the NRT files complete?', 'List every day in every NCAR folder', f'No: {n["miss24"]} days of 2024 and {n["miss25"]} of 2025 have no file'),
                   ('Can the final grids be compared with the records?', 'Grid FINN v2.5 for 2012–2023 and compare with the records', f'Yes: {D(n["gi0"], 3)}–{D(n["gi1"], 3)} on interior cells'),
                   ('How different are the final 2024–2025 emissions?', 'FINNv2.9.1 grids against the NRT records on the same cells',
                    f'{D(n["sh2024"], 1)}% of the 2024 CO₂ on the missing days; {D(n["r2024"], 2)} to {D(n["r2025"], 2)} times the NRT CO₂ on the other days'),
                   ('What does it change?', 'State totals from area-weighted cells', f'2025: {D(n["v291_2025"], 2)} against {D(n["nrt_2025"], 2)} Mt; 2024 to 2025: {D(n["chg_v291"], 1)}% instead of {D(n["chg_nrt"], 1)}%')],
            logic_decision=('Decision (17 Nov 2026): the manuscripts and the report keep the NRT values, mark 2024–2025 as '
                            'provisional and list what could not be checked. FINNv2.9.1, released in 2026 after the NRT files had been '
                            'downloaded, also has per-fire files (yearly archives on GDEX), left for future work.'),
            logic_label='Logic of the 2024-2025 check')
    return dict(
        date=date_pt, _missing=n['missing'],
        pipe=[('1. O satélite vê calor', 'MODIS (1 km) e VIIRS (375 m) marcam pixels quentes'),
              ('2. Detecção', 'um pixel quente em um dia'),
              ('3. Evento de fogo', 'detecções do mesmo dia unidas em polígono; 1 km² por detecção MODIS e 0,14 km² por VIIRS'),
              ('4. O que queimou?', 'cobertura da terra (floresta, campo, lavoura) e sua carga de combustível'),
              ('5. Biomassa queimada', 'área × carga de combustível × fração que queima'),
              ('6. Emissões', 'biomassa × fator de emissão = toneladas de CO₂, CO, MP₂,₅')],
        gases='CO₂ · CO · MP', pipe_label='Do pixel quente às toneladas de CO2',
        units=[('Detecção', 'Um pixel quente em um dia (ano + dia + FIREID). Aqui, 3 detecções.'),
               ('Evento de fogo', 'O polígono diário de detecções vizinhas (ano + dia + POLYID). Aqui, 1 evento, a unidade contada nas tabelas publicadas.'),
               ('Registro', 'Uma linha do arquivo do FINN, o pedaço de um polígono em um tipo de vegetação. A linha tracejada divide este evento entre dois tipos, e ele ocupa mais de uma linha.')],
        units_cap='Um dia, um lugar e três pixels quentes.',
        units_2025='Em 2025, {r} registros → {d} detecções → {e} eventos → {s} eventos após a retirada das fontes de calor persistentes.',
        units_label='Registros, detecções e eventos de fogo',
        timeline=[('2024-01-01', 'ncar', 'README do NCAR: começam os arquivos diários NRT do FINN v2.5'),
                  ('2025-01-30', 'ncar', 'README do NCAR: a produção NRT volta depois de uma pausa'),
                  ('2025-03-22', 'ncar', 'arquivos finais por fogo de janeiro a abril de 2024 (2024_FINNv2final/)'),
                  ('2025-05-30', 'us', 'download dos arquivos NRT de 2024 para o FINN_SC'),
                  ('2025-09-16', 'ncar', 'arquivos do FINNv2.6 de janeiro a abril de 2024 (fatores de emissão da base NEIVA)'),
                  ('2026-10-30', 'ncar', 'wiki do FINN (última atualização): FINNv2.9.1 de 2024 e 2025 no NCAR GDEX'),
                  ('2026-11-17', 'us', 'verificações no Google Colab (notebooks/finn_check/)'),
                  ('2026-11-18', 'us', 'notebooks atualizados: opção NRT a partir de 2024; leitura dos arquivos por fogo do FINNv2.9.1')],
        timeline_bar='Arquivos NRT usados pelo FINN_SC em 2024 e 2025; traços vermelhos marcam dias sem arquivo',
        who=('NCAR', 'este trabalho'), timeline_label='Produtos do FINN para 2024 e 2025 e as datas deste trabalho',
        months='jan fev mar abr mai jun jul ago set out nov dez'.split(), days='{} dias', without='sem arquivo',
        calendar_label='Dias sem arquivo em tempo quase real em 2024 e 2025',
        cells=[('Célula interna ({i} em Santa Catarina)', 'Inteira dentro do Estado, onde grade e registros se comparam com exatidão.'),
               ('Célula de borda ({b})', 'Em parte fora do Estado; os totais estaduais contam só a fração da área dentro dele.'),
               ('Célula externa', 'Não usada.')],
        cells_note='Esquema. A grade real tem células de 0,1°, com cerca de 11 km de lado.', cells_label='Células internas e de borda',
        checks=[('Testes de unidade e de regressão', 'python -m pytest -q tests (o README indica o resultado esperado, 96 passed)'),
                ('Resultados publicados fixados por impressão digital', 'tools/verify_manifest.py compara 107 resultados com results/MANIFEST.sha256'),
                ('Os arquivos brutos refazem os registros', f'tests/test_route_a.py, 2.341 registros de 1º de janeiro a 28 de maio de 2025; finn_check, {I(n["rec24"] + n["rec25"])} de {I(n["rec24"] + n["rec25"])} registros de 2024 e 2025'),
                ('As constantes do modelo voltam a sair dos arquivos', f'fatores de emissão implícitos = Wiedinmyer et al. (2023), Tabela 4, entre {D(n["ef_min"], 4)} e {D(n["ef_max"], 4)}'),
                ('Outros produtos concordam onde devem concordar', f'FINN v2.5 em grade = registros do FINN_SC ({D(n["gi0"], 3)} a {D(n["gi1"], 3)}); inventário estadual de 2020 = registros do FINN v1.5 ({D(n["lq_lcqar"], 2)} e {D(n["lq_finn15"], 2)} Mt de CO₂)')],
        checks_label='Escada de verificações',
        wf=dict(**{'in': ('Insumos', 'arquivos do FINN do NSF NCAR; malha municipal do IBGE de 2024 (data/inputs/)'),
                   'a': ('Rota A', 'python/00 a 02 e 06 (R/00 a 05 em R): download, unidades, recorte, registros'),
                   'rec': ('Registros', 'data/derived/ finn_sc_records_ 2003_2025.csv.gz'),
                   'b': ('Rota B', 'python/ run_analysis.py roda os scripts de python/ analysis/ e R/analysis/'),
                   'out': ('Resultados', 'results/tables/, results/figures/, results/logs/'),
                   'chk': ('Verificações', 'tests/ (pytest) e tools/ verify_manifest.py')},
                gee=('gee/ (Earth Engine, Colab)', 'tabelas de MapBiomas, MCD64A1, ERA5-Land e ONI gravadas em data/external/ e lidas pela rota B'),
                nb=('notebooks/ (Colab)', 'comparação com o BRAIN (results/brain_2019/, brain_2020/) e finn_check (results/FINN_check/), a partir dos registros'),
                note='A rota A refaz os registros a partir dos arquivos brutos do FINN; a rota B reproduz sem internet todas as tabelas, estatísticas e figuras publicadas a partir dos registros arquivados.'),
        wf_label='Fluxo de trabalho do repositório',
        logic=[('Pergunta', 'Teste', 'Resposta'),
               ('O FINN_SC leu corretamente os arquivos NRT?', f'Refazer 2024 e 2025 a partir dos {I(n["n_nrt"])} arquivos diários', f'Sim, {I(n["rec24"] + n["rec25"])} de {I(n["rec24"] + n["rec25"])} registros idênticos'),
               ('Os arquivos NRT estão completos?', 'Listar cada dia em cada pasta do NCAR', f'Faltam arquivos para {n["miss24"]} dias de 2024 e {n["miss25"]} de 2025'),
               ('As grades finais podem ser comparadas com os registros?', 'Pôr o FINN v2.5 de 2012 a 2023 em grade e comparar com os registros', f'Sim, {D(n["gi0"], 3)} a {D(n["gi1"], 3)} nas células internas'),
               ('Quanto diferem as emissões finais de 2024 e 2025?', 'Grades do FINNv2.9.1 contra os registros NRT nas mesmas células',
                f'{D(n["sh2024"], 1)}% do CO₂ de 2024 nos dias sem arquivo; {D(n["r2024"], 2)} a {D(n["r2025"], 2)} vez o CO₂ NRT nos demais dias'),
               ('O que muda?', 'Totais estaduais com células ponderadas pela área', f'2025 com {D(n["v291_2025"], 2)} contra {D(n["nrt_2025"], 2)} Mt; de 2024 para 2025, {D(n["chg_v291"], 1)}% em vez de {D(n["chg_nrt"], 1)}%')],
        logic_decision=('Decisão (17 nov. 2026). Os manuscritos e o relatório mantêm os valores NRT, tratam 2024 e 2025 como '
                        'provisórios e listam o que ficou sem verificação. O FINNv2.9.1, divulgado em 2026 depois do download dos '
                        'arquivos NRT, também tem arquivos por fogo (compactados anuais no GDEX), deixados para trabalhos futuros.'),
        logic_label='Lógica da verificação de 2024 e 2025')


FIGS = [('fig01_pipeline', lambda L, n, g: fig_pipeline(L)), ('fig02_units', lambda L, n, g: fig_units(L, n, g)),
        ('fig03_timeline', lambda L, n, g: fig_timeline(L)), ('fig04_calendar', lambda L, n, g: fig_calendar(L)),
        ('fig05_cells', lambda L, n, g: fig_cells(L, n, g)), ('fig06_checks', lambda L, n, g: fig_checks(L)),
        ('fig07_workflow', lambda L, n, g: fig_workflow(L)), ('fig08_logic_2024_2025', lambda L, n, g: fig_logic(L))]


# ------------------------------------------------------------------------------------------------------------ text
def text_en(n):
    I = lambda x: fi(x, 'en')  # noqa: E731
    D = lambda x, nd, sign=False: fd(x, nd, 'en', sign)  # noqa: E731
    f = lambda k: f'lab_notebook/fig/{k}_en.svg'  # noqa: E731
    rec = n['rec24'] + n['rec25']
    return f"""# FINN_SC lab notebook

**How the biomass-burning records of Santa Catarina were built, analysed and checked, written as a tutorial.**

This notebook records the questions asked while the FINN inventory of Santa Catarina (Brazil) was built, in the order a
new reader needs them: what was run to answer each question, how to run it again, what it showed and how to read the
result. The [tutorial](../TUTORIAL_FINN_SC_en.pdf) teaches how to run the code, and [`results_map.md`](results_map.md)
lists the script behind each published number; this notebook explains why each step exists and what it found. Every
number below is read from a file of this repository when the notebook is built (`docs/lab_notebook/build_lab_notebook.py`),
and the file is named next to the number. Paths are relative to the repository root.

**Who ran what.** The scripts in `python/` and `R/` run on any computer. The notebooks in `gee/`,
`notebooks/BRAIN_FINN_comparison_SC.ipynb` and `notebooks/finn_check/` were run by the authors in Google Colab, and
their executed copies keep the outputs. The offline tests of `notebooks/finn_check/tests/` use synthetic data, and the
numbers in their logs are not results.

**Contents.** 1. Ideas you need first · 2. The workflow of the repository · 3. Lab entries (ten questions) · 4. What
remains open · 5. Glossary · 6. Sources

## 1. Ideas you need first

### 1.1 From a hot pixel to tonnes of CO₂

Satellites do not measure smoke in tonnes; they detect heat. Several times a day, the MODIS and VIIRS sensors flag
pixels that are much hotter than their surroundings. FINN gives each flagged pixel an area, looks up the vegetation
burning there and its fuel load, estimates the biomass burned and multiplies it by an emission factor, the grams of each
gas or particle released per kilogram of that vegetation (Wiedinmyer et al., 2011, 2023).

![Figure 1]({f('fig01_pipeline')})

*Figure 1. The FINN chain. Each step is an assumption; Entries 3, 5 and 8 measure how much the detection source, the
area given to each detection and the model version change the totals.*

### 1.2 Three ways to count one fire

![Figure 2]({f('fig02_units')})

*Figure 2. Records, detections and fire events. The published tables count fire events after the persistent heat
sources are removed (screened events). In 2025, counting records instead would add {D(n['pct_records'], 1)}%, counting
detections {D(n['pct_detections'], 1)}%, and keeping the persistent heat sources {D(n['pct_unscreened'], 1)}%
(`results/tables/state_counts.csv`).*

### 1.3 Why the area term matters most

FINN gives each detection a fixed area: 1 km² for a MODIS pixel and 0.14 km² for a VIIRS pixel. A small burn that
touches a pixel inherits that area, whereas burn scars mapped from images record only what burned. From {n['mb_y0']} to
{n['mb_y1']}, the FINN area was a median {D(n['mb_med'], 1)} times the MapBiomas Fire area ({D(n['mb_min'], 1)} to
{D(n['mb_max'], 1)}; `results/tables/mapbiomas_state.csv`) and {D(n['mc_med'], 1)} times the MODIS MCD64A1 area
({D(n['mc_min'], 1)} to {D(n['mc_max'], 1)}; `results/tables/mcd64a1_comparison_state.csv`). The annual FINN and
MapBiomas areas still rose and fell together (Pearson r = {D(n['mb_r'], 2)}, Spearman ρ = {D(n['mb_rho'], 2)},
n = {n['mb_n']} years). For this reason the results rest more on differences between years and between places than on
absolute totals.

### 1.4 Provisional and final files

NCAR first publishes daily near-real-time (NRT) files, built within days from provisional detections, and later
recomputes the emissions from the archived detections. FINN_SC used the NRT files for 2024 and 2025; the 2024 files were
downloaded on 30 May 2025. Final products for 2024–2025 appeared before and after that date (Figure 3), and the NRT
repository has no file for {n['miss24']} days of 2024 and {n['miss25']} days of 2025 (Figure 4). Entry 10 describes how
this was found and what it changes.

![Figure 3]({f('fig03_timeline')})

*Figure 3. FINN products for 2024–2025 and the dates of this work. Sources: README of the NCAR folder `finn_emis_txt`
(entries of 1 January 2024, 30 January 2025, 22 March 2025 and 16 September 2025), FINN wiki page "Emissions for
2024-2025" (last updated 30 October 2026) and [`finn_2024_2025_check.md`](finn_2024_2025_check.md).*

![Figure 4]({f('fig04_calendar')})

*Figure 4. Days without an NRT file, checked on 17 November 2026 (`results/FINN_check/out/nrt_coverage.csv`). Several
fall in July–September, when 60.0% of the 2012–2025 events occurred (`results/logs/a03_municipal_mesoregion.txt`).*

### 1.5 Grids, interior cells and border cells

Some products are distributed as grids, with the emissions summed on regular cells (here 0.1°, about 11 km) instead of
listed fire by fire. A grid and the FINN_SC records can be compared exactly only on the {I(n['n_interior'])} cells
entirely inside the state. For state totals, each of the {I(n['n_border'])} border cells counts by the fraction of its
area inside the state.

![Figure 5]({f('fig05_cells')})

*Figure 5. Interior and border cells (schematic). Tested on 2012–2023 with the gridded FINN v2.5 CO₂: interior cells
{D(n['gi0'], 3)} to {D(n['gi1'], 3)} times the FINN_SC records, state totals {D(n['gs0'], 3)} to {D(n['gs1'], 3)}
(`results/FINN_check/out_v291/gridded_check_2012_2023.csv`).*

### 1.6 How a number is checked

![Figure 6]({f('fig06_checks')})

*Figure 6. The ladder of checks used in this repository. The lower rungs catch coding errors, such as a wrong unit
conversion or a changed output; the upper rungs catch wrong assumptions about what a file or another product contains.*

## 2. The workflow of the repository

FINN_SC has two routes (Figure 7). Route A downloads the FINN files from NSF NCAR and builds the Santa Catarina records
(`python/00` to `02` and `06`). Route B starts from the archived records (`data/derived/finn_sc_records_2003_2025.csv.gz`)
and the external tables of `data/external/`, and recomputes every table, statistic and figure (`python/run_analysis.py`).
The Earth Engine notebooks of `gee/` produced the external tables, and the notebooks of `notebooks/` compare the FINN_SC
records with other products.

![Figure 7]({f('fig07_workflow')})

*Figure 7. Inputs, routes, outputs and checks.*

```bash
python python/run_analysis.py --no-r                   # route B without R
python -m pytest -q tests                              # expected: 96 passed
python tools/verify_manifest.py                        # expected: 107 files: OK 107
python python/analysis/a09_emission_factor_check.py    # any script of route B also runs alone
```

`tools/verify_manifest.py` compares your outputs with the published copies by SHA-256 (`results/MANIFEST.sha256`).

The walkthrough notebooks `notebooks/FINN_SC_Python.ipynb` and `notebooks/FINN_SC_R.ipynb` run route A step by step.
Their cell "0b. Choose the FINN product" lists the products by period and selects, with `USE_NRT`, the daily NRT files
of FINN v2.5.1 MODIS+VIIRS for any year from 2024 on, including the current year.

## 3. Lab entries

Each entry has the same five parts: the question, what was done, how to run it again, what it showed and how to read it.

### Entry 1. Are the FINN units what the README says?

**Question.** The README that NSF NCAR distributes with FINN v2.5 gives the gas-phase species in mol day⁻¹. Are all
fields of the files in moles?

**What was done.** For every record, the emission factor implied by the file (mass of the species divided by the
biomass burned, from the `AREA` and `BMASS` fields) was compared with Table 4 of Wiedinmyer et al. (2023), species by
species and vegetation type by vegetation type.

**Run it again.** `python python/analysis/a09_emission_factor_check.py`

**What it showed.** With the conversion used by FINN_SC (gases in mol day⁻¹, except `NOXasNO`, `NMOC` and `NMHC`, read as
kg day⁻¹), the median implied factors are {D(n['ef_min'], 4)} to {D(n['ef_max'], 4)} times the published ones in all
{n['ef_n']} species and vegetation pairs checked (`results/tables/emission_factor_check.csv`). Read as moles, `NOXasNO`
would be about 33 times too low and `NMHC` about 14 times too low (README of this repository).

**How to read it.** The files are internally consistent, and the unit given in the README is wrong for three aggregate
fields. `python/finn_sc/convert_units.py` treats them as masses.

### Entry 2. What is a fire, and what is counted?

**Question.** A FINN file has one line per piece of burned polygon. Which unit should the inventory count, and what
should it do with places that are hot on many days for other reasons?

**What was done.** Records, detections (day + `FIREID`) and fire events (day + `POLYID`) were counted for every year and
product. Locations with detections on 16 or more days of a calendar year within 1 km (the criterion of the MODIS
product; Giglio et al., 2021) were flagged as persistent heat sources, removed from counts and maps and kept in the
emission totals.

**Run it again.** `python python/analysis/a01_events_screening.py`

**What it showed.** In 2025, {I(n['records'])} records, {I(n['detections'])} detections, {I(n['events'])} events and
{I(n['events_screened'])} screened events. From 2012 to 2025 the screening removed {n['flag_min']} to {n['flag_max']}
events per year, most in {n['flag_max_y']} (`results/tables/state_counts.csv`). Figure 2 shows how much the choice of
unit changes the count.

**How to read it.** The fire event is the FINN unit closest to "a fire". Counting records would inflate the 2025 count
by about two thirds.

### Entry 3. How did fire activity change from 2012 to 2025?

**Question.** Is there a trend, and how much does the satellite sensor matter?

**What was done.** Annual series of screened events, FINN area and emissions for MODIS+VIIRS (the main product) and for
MODIS only; Mann–Kendall tests with Sen slopes; ratios between the two products year by year.

**Run it again.** `python python/analysis/a02_series_trends.py`

**What it showed.** Screened events ranged from {I(n['scr_min'])} ({n['scr_min_y']}) to {I(n['scr_max'])}
({n['scr_max_y']}) with no monotonic trend (Mann–Kendall p ≥ {D(floor2(n['mk_pmin']), 2)} for events, area, CO₂ and
PM₂.₅ over 2012–2025; `results/tables/mann_kendall.csv`). Adding VIIRS multiplied the events by {D(n['vi_ev0'], 1)} to
{D(n['vi_ev1'], 1)} and raised the CO₂ by {D(n['vi_co0'], 1)}% to {D(n['vi_co1'], 1)}% in {n['vi_y0']}–{n['vi_y1']}
(FINN v2.5; `results/tables/viirs_effect.csv`).

![Figure 8](../results/figures/Fig02_annual_series_en.png)

*Figure 8. Annual series, 2003–2025 (`results/figures/Fig02_annual_series_en.png`, drawn by
`python/analysis/a10_figures.py`).*

**How to read it.** Fire activity varies from year to year without a clear direction. The choice of sensor multiplies
the event count by about four, more than the spread between years (the largest count is {D(n['scr_max'] / n['scr_min'], 1)}
times the smallest), so MODIS-only and MODIS+VIIRS values should not be mixed in one series.

### Entry 4. Where does burning concentrate?

**Question.** Which municipalities and mesoregions hold the fires and the emissions?

**What was done.** Each event was assigned to the municipality holding most of its area (IBGE 2024 grid), and events
and emissions were summed by municipality and by mesoregion; the 2025 events were also mapped as a kernel density.

**Run it again.** `python python/analysis/a03_municipal_mesoregion.py`; with R, `Rscript R/analysis/kde_events.R`

**What it showed.** In 2025 the Serrana mesoregion emitted {D(n['serrana'], 1)}% of the state CO₂, and the Serrana and
the Oeste Catarinense together {D(n['serrana_oeste'], 1)}% (`results/tables/mesoregion_2025.csv`). The Serrana holds
{D(n['serrana_grass'], 1)}% of the grassland of the state and the Oeste Catarinense {D(n['oeste_crop'], 1)}% of its
temporary crops (MapBiomas 2019; `results/tables/landcover2019_mesoregion.csv`).

![Figure 9](../results/figures/Fig03_events_municipal_2025_en.png)

*Figure 9. Fire events per municipality, 2025 (`results/figures/Fig03_events_municipal_2025_en.png`).*

**How to read it.** Burning concentrates in the highland grasslands of the Serrana and in the farmland of the west.

### Entry 5. Is the FINN area realistic?

**Question.** The FINN area comes from fixed pixel areas. How does it compare with burn scars mapped from images?

**What was done.** Annual and municipal FINN areas were compared with MapBiomas Fire (Collection 4) and with MODIS
MCD64A1 (500 m), both summed per municipality in Google Earth Engine (`gee/mapbiomas_fogo_col4_municipal.js`,
`gee/mcd64a1_municipal_2012_2024.ipynb`).

**Run it again.** `python python/analysis/a05_mapbiomas_comparison.py` and
`python python/analysis/a12_gee_review_outputs.py`; to rerun the Earth Engine part, see the README section "Google Colab
and Earth Engine".

**What it showed.** Median ratios of {D(n['mb_med'], 1)} (MapBiomas) and {D(n['mc_med'], 1)} (MCD64A1), with annual
FINN and MapBiomas series that move together (r = {D(n['mb_r'], 2)}; section 1.3).

**How to read it.** The FINN area is a count of detections times a fixed area, an index of fire activity rather than a
burned area in km². Its changes between years follow the mapped scars better than its totals do.

### Entry 6. Does weather explain the differences between years?

**Question.** Are the years with more fire the drier ones?

**What was done.** For the fire season (July–November), the ERA5-Land precipitation (sum), soil moisture, temperature
and vapour-pressure deficit (means) and the Oceanic Niño Index were correlated with events, FINN area and CO₂ (Spearman,
Holm correction, n = {n['cl_n']} years; inputs built by `gee/era5land_oni_fire_season.py`).

**Run it again.** `python python/analysis/a06_climate_drivers.py`

**What it showed.** Wetter fire seasons had fewer events (ρ = {D(n['cl_events'], 2)}) and less FINN area and CO₂
(ρ = {D(n['cl_co2'], 2)}), with Holm-adjusted p from {D(n['cl_holm0'], 3)} to {D(n['cl_holm1'], 3)}
(`results/tables/climate_correlations.csv`).

**How to read it.** Weather shapes the differences between years. With {n['cl_n']} years, only strong associations can
be detected.

### Entry 7. Which landscapes burn again and again?

**Question.** Is fire spread over all land covers, or does it return to the same places?

**What was done.** MapBiomas land-cover shares of all 295 municipalities (`gee/mapbiomas_lulc_fractions_all295.ipynb`)
were correlated with event density. Recurrence was counted on a 2 km grid as the number of years of 2012–2025 with at
least one event, by the land cover that dominates each cell.

**Run it again.** `python python/analysis/a07_landcover.py` and `python python/analysis/a13_recurrence_landcover.py`

**What it showed.** Event density rose with the share of forest plantation (ρ = {D(n['lc_silv'], 2)}) and fell with the
share of forest (ρ = {D(n['lc_forest'], 2)}) (`results/tables/landcover_spearman.csv`). Of the grassland-dominated
cells, {D(n['rc_grass'], 1)}% had events in 7 or more of the 14 years, against {D(n['rc_forest'], 1)}% of the
forest-dominated cells (`results/tables/recurrence_by_landcover.csv`).

**How to read it.** In most grassland-dominated cells, fire returns in at least half of the years; forest-dominated cells
rarely burn that often.

### Entry 8. How do FINN versions compare, and does the 2020 state inventory match?

**Question.** The earlier state inventory of 2020 (LCQAR, 2022) used FINN v1.5. Does FINN_SC reproduce it, and why does
FINN v2.5 give a different total?

**What was done.** The FINN v1.5 records of 2020 inside the state were compared with the values of the LCQAR report.
The FINN v1.5 next-day continuations (each MODIS detection between about 30° N and 30° S repeated on the next day at
half its emissions unless detected again; Wiedinmyer et al., 2011) were identified for {n['fc_y0']}–{n['fc_y1']}.

**Run it again.** `python python/analysis/a17_v72_review.py` and `python python/analysis/a20_finn15_correction.py`
(their docstrings list the FINN v1.5 inputs).

**What it showed.** The FINN v1.5 records of 2020 give {D(n['lq_finn15'], 2)} Mt of CO₂, against {D(n['lq_lcqar'], 2)} Mt
in the LCQAR report (`data/external/legacy_finn15_lcqar_2020.csv`). The next-day continuations hold {D(n['fc_min'], 1)}%
to {D(n['fc_max'], 1)}% of the yearly FINN v1.5 CO₂ (`results/tables/finn15_2002_2020_correction.csv`). FINN v2.5
MODIS+VIIRS gives {D(n['v25_2020'], 2)} Mt for 2020 (`results/tables/series_state_all_products.csv`).

**How to read it.** FINN_SC reproduces the earlier inventory when it uses the same FINN version, so the gap to FINN v2.5
reflects the model version and the detection source.

### Entry 9. Does another inventory built on FINN agree?

**Question.** BRAIN (Hoinaski et al., 2024) distributes fire emissions based on FINN for air-quality modelling in Brazil.
How do its fire emissions compare with FINN_SC?

**What was done.** The daily BRAIN fire files of 2019 and 2020 and the FINN_SC records were put on the same 4 km grid;
totals, days, cells and municipalities were compared (`notebooks/BRAIN_FINN_comparison_SC.ipynb`, run by the authors in
Colab with `YEAR = 2019` and `YEAR = 2020`; cell-day check by `tools/brain_cells_and_finn15_check.py`).

**Run it again.** Open the notebook in Colab, set `YEAR` and run all cells.

**What it showed.** In 2019 BRAIN equals the FINN v1.5 annual file times {D(n['br_factor'], 2)} in {I(n['br_cd'])} of
{I(n['br_cd_brain'])} cell-days (`results/brain_2019/tables/processing_checks.csv`). For the whole state, FINN_SC (FINN
v2.5 MODIS+VIIRS) gives {D(n['br2019'], 2)} (2019) and {D(n['br2020'], 2)} (2020) times the BRAIN CO, and the municipal
rankings agree (Spearman ρ = {D(n['brm2019'], 2)} and {D(n['brm2020'], 2)}; `results/brain_2019/tables/`,
`results/brain_2020/tables/`).

**How to read it.** The comparison measures the change of FINN version and detection source. It shows coherence between
FINN versions and is not an independent validation.

### Entry 10. Are the 2024–2025 values final?

**Question.** FINN_SC used NRT files for 2024 and 2025. Were they read correctly, are they complete, and how different are
the final emissions?

**What was done.** Two notebooks of `notebooks/finn_check/` were run by the authors in Colab on 17 November 2026
(Figure 10). The first rebuilds the 2024–2025 records from the {I(n['n_nrt'])} daily NRT files and compares them record
by record with FINN_SC. The second reads the final FINNv2.9.1 0.1° grids of NCAR GDEX (dataset d312009), checks the
gridded route against FINN_SC for 2012–2023 (section 1.5) and compares the products on the interior cells.

**Run it again.** Open each notebook in Colab; the inputs and the GDEX download lists are described in
[`notebooks/finn_check/README.md`](../notebooks/finn_check/README.md).

**What it showed.**

- The processing is exact: {I(rec)} records rebuilt ({I(n['rec24'])} in 2024, {I(n['rec25'])} in 2025) with zero
  difference (`results/FINN_check/out/yearly_vs_FINN_SC.csv`).
- No NRT file exists for {n['miss24']} days of 2024 and {n['miss25']} of 2025 (Figure 4).
- On the interior cells, FINNv2.9.1 puts {D(n['sh2024'], 1)}% of its 2024 CO₂ on the missing days, and on the other days
  it gives {D(n['r2024'], 3)} (2024) and {D(n['r2025'], 3)} (2025) times the NRT CO₂
  (`results/FINN_check/out_v291/gridded_yearly_2024_2025.csv`). From the other years, {D(n['gap_med'], 1)}% had been
  expected on those dates (interquartile range {D(n['gap_q25'], 1)}–{D(n['gap_q75'], 1)}%;
  `results/FINN_check/gap_analysis/gap_summary.csv`).
- State CO₂ is {D(n['v291_2024'], 3)} Mt (2024) and {D(n['v291_2025'], 3)} Mt (2025) with FINNv2.9.1, against
  {D(n['nrt_2024'], 3)} and {D(n['nrt_2025'], 3)} Mt in FINN_SC, and the change from 2024 to 2025 becomes
  {D(n['chg_v291'], 1)}% instead of {D(n['chg_nrt'], 1)}%.
- In January–April 2024, the final FINN v2.5.1 files gave {D(n['ja1'], 3)} times the NRT CO₂ (same code, final
  detections), and FINNv2.9.1 gave {D(n['ja2'], 3)} times the final v2.5.1
  (`results/FINN_check/out_v291/gridded_jan_apr_2024_three_products.csv`).
- The spatial pattern holds: the Serrana had {D(n['serr_nrt'], 1)}% of the 2025 CO₂ in the NRT files and
  {D(n['serr_v291'], 1)}% with FINNv2.9.1 (`results/FINN_check/out_v291/gridded_mesoregion_2024_2025.csv`).

![Figure 10]({f('fig08_logic_2024_2025')})

*Figure 10. How the 2024–2025 check was reasoned, test by test.*

![Figure 11](../results/FINN_check/out_v291/gridded_series_CO2.png)

*Figure 11. State CO₂ per year from the FINN_SC records (NRT files for 2024–2025) and from the final gridded files
(FINN v2.5, and FINNv2.9.1 for 2024–2025), cells weighted by their area inside the state
(`results/FINN_check/out_v291/gridded_series_CO2.png`).*

**How to read it.** Two errors pull in opposite directions in 2024: the missing days remove emissions, and on the other
days the NRT files give more CO₂ than the final ones. In 2025 only the second error acts. The manuscripts and the report
keep the NRT values and describe 2024–2025 as provisional.

**Update of 18 November 2026.** FINNv2.9.1, released in 2026 after the NRT files had been downloaded (the 2024 files
on 30 May 2025), also distributes per-fire files, as one `.tgz` archive per year, sensor and speciation on GDEX
(`<year>_eachfire_modisviirs/FINNv2.9.1_modvrs_{{MOZART,SAPRC,base_FRP}}_<year>.tgz`). The second notebook can now use
these archives for its per-fire route; it was tested on synthetic data, and recalculating the events, area and
municipal values of 2024–2025 with them is future work ([`finn_2024_2025_check.md`](finn_2024_2025_check.md)).

## 4. What remains open

- Read the per-fire FINNv2.9.1 archives with the updated notebook, recompute the detections, events, area and municipal
  values of 2024–2025, and decide whether the series continues with FINNv2.9.1, after comparing it with FINN v2.5 where
  both exist.
- Obtain PM₂.₅, OC and BC of FINNv2.9.1 in mass units (the grids give molecules cm⁻² s⁻¹ without a molecular weight).
- Measure the effect of the FINNv2.9.1 code over a full fire season (so far only January–April 2024), and inspect
  FINNv2.6 (January–April 2024, NEIVA emission factors) and the folders `2024_FINNv2.7/` and `FINN2.9/` of the NCAR ACOM
  folder.
- Validate the estimates independently, against inventories based on other models and against air-quality observations
  (Entry 9).
- For regions between about 23.5° N and 23.5° S, FINN v2.5 counts fires for two days, and the counts of this code
  include those repetitions (README).

## 5. Glossary

| Term | Meaning |
|---|---|
| FINN | Fire INventory from NCAR, a model that turns satellite fire detections into daily emissions of each fire |
| MODIS, VIIRS | Satellite sensors that detect active fires; VIIRS pixels (375 m) are smaller than MODIS pixels (1 km) |
| Record | One line of a FINN file, the piece of a polygon in one vegetation type |
| Detection | One hot pixel on one day (day + `FIREID`) |
| Fire event | The daily FINN polygon (day + `POLYID`), assigned to the municipality holding most of its area |
| Persistent heat source | A location with detections on 16 or more days of a year within 1 km; removed from counts and maps |
| NRT | Near-real-time files, built within days from provisional detections |
| FINNv2.9.1 | The code used by NCAR for the final 2024–2025 emissions released in 2026 |
| Gridded file | Emissions summed on a regular grid (here 0.1°) instead of listed fire by fire |
| Interior cell | A grid cell entirely inside the state |
| Emission factor | Grams of a species released per kilogram of biomass burned, by vegetation type |
| Route A, route B | Rebuild the records from raw FINN files (A); reproduce the results from the archived records (B) |

## 6. Sources

Repository files: `README.md`, `CHANGELOG.md`, [`results_map.md`](results_map.md),
[`finn_2024_2025_check.md`](finn_2024_2025_check.md), the tables of `results/tables/`, `results/FINN_check/`,
`results/brain_2019/`, `results/brain_2020/` and `data/external/legacy_finn15_lcqar_2020.csv`. Full references are in
[`REFERENCES.md`](../REFERENCES.md).

- Giglio, L., Schroeder, W., Hall, J. V., and Justice, C. O. (2021). MODIS Collection 6 and Collection 6.1 Active Fire
  Product User's Guide, version 1.0.
- Hoinaski, L., Will, R., and Ribeiro, C. B. (2024). Brazilian Atmospheric Inventories – BRAIN: a comprehensive database
  of air quality in Brazil. *Earth System Science Data*, 16(5), 2385–2405. https://doi.org/10.5194/essd-16-2385-2024
- Wiedinmyer, C., Akagi, S. K., Yokelson, R. J., Emmons, L. K., Al-Saadi, J. A., Orlando, J. J., and Soja, A. J. (2011).
  The Fire INventory from NCAR (FINN). *Geoscientific Model Development*, 4(3), 625–641.
  https://doi.org/10.5194/gmd-4-625-2011
- Wiedinmyer, C., et al. (2023). The Fire Inventory from NCAR version 2.5. *Geoscientific Model Development*, 16(13),
  3873–3891. https://doi.org/10.5194/gmd-16-3873-2023
- LCQAR (2022): the 2020 state inventory report; its values are transcribed, with their table, in
  `data/external/legacy_finn15_lcqar_2020.csv`.
- NCAR ACOM, README of https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/, and the FINN wiki page "Emissions for
  2024-2025" (L. Emmons, last updated 30 October 2026), as quoted in [`finn_2024_2025_check.md`](finn_2024_2025_check.md).
"""


def text_pt(n):
    I = lambda x: fi(x, 'pt')  # noqa: E731
    D = lambda x, nd, sign=False: fd(x, nd, 'pt', sign)  # noqa: E731
    f = lambda k: f'lab_notebook/fig/{k}_pt.svg'  # noqa: E731
    rec = n['rec24'] + n['rec25']
    return f"""# Caderno de laboratório do FINN_SC

**Como os registros de queima de biomassa de Santa Catarina foram construídos, analisados e verificados, em formato de
tutorial.**

Este caderno registra as perguntas feitas durante a construção do inventário FINN de Santa Catarina, na ordem em que um
leitor novo precisa delas. Para cada pergunta, mostra o que foi rodado, como repetir, o que apareceu e como ler o
resultado. O [tutorial](../TUTORIAL_FINN_SC_pt.pdf) ensina a rodar o código, e o
[`results_map.pt-BR.md`](results_map.pt-BR.md) aponta o script de cada número publicado. Aqui o foco está no motivo de
cada etapa e no que ela encontrou. Cada número abaixo é lido de um arquivo deste repositório quando o caderno é gerado
(`docs/lab_notebook/build_lab_notebook.py`), e o arquivo aparece ao lado do número. Os caminhos partem da raiz do
repositório.

**Quem rodou o quê.** Os scripts de `python/` e `R/` rodam em qualquer computador. Os notebooks de `gee/`, o
`notebooks/BRAIN_FINN_comparison_SC.ipynb` e os de `notebooks/finn_check/` foram executados pelos autores no Google
Colab, e as cópias executadas guardam os resultados. Os testes sem internet de `notebooks/finn_check/tests/` usam dados
sintéticos, e os números dos seus logs não são resultados.

**Conteúdo.** 1. Ideias para começar · 2. O fluxo de trabalho do repositório · 3. Registros do caderno (dez perguntas) ·
4. O que segue em aberto · 5. Glossário · 6. Fontes

## 1. Ideias para começar

### 1.1 Do pixel quente às toneladas de CO₂

Os satélites detectam calor, e a fumaça em toneladas é uma estimativa feita depois. Várias vezes por dia, os sensores
MODIS e VIIRS marcam pixels muito mais quentes que o entorno. O FINN atribui uma área a cada pixel marcado, identifica a
vegetação que queima ali e sua carga de combustível, estima a biomassa queimada e a multiplica por um fator de emissão,
os gramas de cada gás ou partícula liberados por quilograma daquela vegetação (Wiedinmyer et al., 2011, 2023).

![Figura 1]({f('fig01_pipeline')})

*Figura 1. A cadeia do FINN. Cada etapa é uma premissa, e os registros 3, 5 e 8 medem quanto a fonte de detecção, a área
dada a cada detecção e a versão do modelo mudam os totais.*

### 1.2 Três maneiras de contar um fogo

![Figura 2]({f('fig02_units')})

*Figura 2. Registros, detecções e eventos de fogo. As tabelas publicadas contam eventos de fogo depois da retirada das
fontes de calor persistentes (eventos triados). Em 2025, contar registros acrescentaria {D(n['pct_records'], 1)}%, contar
detecções {D(n['pct_detections'], 1)}%, e manter as fontes persistentes {D(n['pct_unscreened'], 1)}%
(`results/tables/state_counts.csv`).*

### 1.3 Por que a área pesa mais

O FINN dá a cada detecção uma área fixa, 1 km² para um pixel MODIS e 0,14 km² para um pixel VIIRS. Uma queima pequena
que toca um pixel herda essa área, enquanto as cicatrizes mapeadas em imagens registram apenas o que queimou. De
{n['mb_y0']} a {n['mb_y1']}, a área do FINN foi, em mediana, {D(n['mb_med'], 1)} vezes a área do MapBiomas Fogo
({D(n['mb_min'], 1)} a {D(n['mb_max'], 1)}; `results/tables/mapbiomas_state.csv`) e {D(n['mc_med'], 1)} vezes a do
MODIS MCD64A1 ({D(n['mc_min'], 1)} a {D(n['mc_max'], 1)}; `results/tables/mcd64a1_comparison_state.csv`). As áreas
anuais do FINN e do MapBiomas subiram e desceram juntas (r de Pearson = {D(n['mb_r'], 2)}, ρ de Spearman =
{D(n['mb_rho'], 2)}, n = {n['mb_n']} anos). Por isso os resultados se apoiam mais nas diferenças entre anos e entre
lugares do que nos totais absolutos.

### 1.4 Arquivos provisórios e finais

O NCAR publica primeiro arquivos diários em tempo quase real (NRT), feitos em poucos dias com detecções provisórias, e
depois recalcula as emissões com as detecções arquivadas. O FINN_SC usou os arquivos NRT em 2024 e 2025, e os de 2024
foram baixados em 30 de maio de 2025. Produtos finais para 2024 e 2025 surgiram antes e depois dessa data (Figura 3), e
o repositório NRT não tem arquivo para {n['miss24']} dias de 2024 e {n['miss25']} dias de 2025 (Figura 4). O registro 10
conta como isso foi descoberto e o que muda.

![Figura 3]({f('fig03_timeline')})

*Figura 3. Produtos do FINN para 2024 e 2025 e as datas deste trabalho. Fontes: README da pasta `finn_emis_txt` do NCAR
(registros de 1º de janeiro de 2024, 30 de janeiro de 2025, 22 de março de 2025 e 16 de setembro de 2025), página
"Emissions for 2024-2025" da wiki do FINN (atualizada em 30 de outubro de 2026) e
[`finn_2024_2025_check.pt-BR.md`](finn_2024_2025_check.pt-BR.md).*

![Figura 4]({f('fig04_calendar')})

*Figura 4. Dias sem arquivo NRT, verificados em 17 de novembro de 2026 (`results/FINN_check/out/nrt_coverage.csv`).
Vários caem entre julho e setembro, meses que concentraram 60,0% dos eventos de 2012 a 2025
(`results/logs/a03_municipal_mesoregion.txt`).*

### 1.5 Grades, células internas e células de borda

Alguns produtos são distribuídos em grade, com as emissões somadas em células regulares (aqui de 0,1°, cerca de 11 km)
em vez de listadas fogo a fogo. Uma grade e os registros do FINN_SC só se comparam com exatidão nas
{I(n['n_interior'])} células inteiramente dentro do Estado. Nos totais estaduais, cada uma das {I(n['n_border'])}
células de borda entra com a fração da sua área que fica dentro do Estado.

![Figura 5]({f('fig05_cells')})

*Figura 5. Células internas e de borda (esquema). No teste com o CO₂ do FINN v2.5 em grade de 2012 a 2023, as células
internas deram {D(n['gi0'], 3)} a {D(n['gi1'], 3)} vez os registros do FINN_SC, e os totais estaduais {D(n['gs0'], 3)}
a {D(n['gs1'], 3)} (`results/FINN_check/out_v291/gridded_check_2012_2023.csv`).*

### 1.6 Como um número é verificado

![Figura 6]({f('fig06_checks')})

*Figura 6. A escada de verificações usada neste repositório. Os degraus de baixo pegam erros de código, como uma
conversão de unidade errada ou um resultado que mudou. Os de cima pegam premissas erradas sobre o conteúdo de um arquivo
ou de outro produto.*

## 2. O fluxo de trabalho do repositório

O FINN_SC tem duas rotas (Figura 7). A rota A baixa os arquivos do FINN no NSF NCAR e monta os registros de Santa
Catarina (`python/00` a `02` e `06`). A rota B parte dos registros arquivados (`data/derived/finn_sc_records_2003_2025.csv.gz`)
e das tabelas externas de `data/external/` e recalcula todas as tabelas, estatísticas e figuras
(`python/run_analysis.py`). Os notebooks de Earth Engine de `gee/` geraram as tabelas externas, e os de `notebooks/`
comparam os registros do FINN_SC com outros produtos.

![Figura 7]({f('fig07_workflow')})

*Figura 7. Insumos, rotas, resultados e verificações.*

```bash
python python/run_analysis.py --no-r                   # rota B sem R
python -m pytest -q tests                              # esperado: 96 passed
python tools/verify_manifest.py                        # esperado: 107 files: OK 107
python python/analysis/a09_emission_factor_check.py    # cada script da rota B também roda sozinho
```

O `tools/verify_manifest.py` compara os seus resultados com as cópias publicadas por SHA-256
(`results/MANIFEST.sha256`).

Os notebooks `notebooks/FINN_SC_Python.ipynb` e `notebooks/FINN_SC_R.ipynb` percorrem a rota A passo a passo. A célula
"0b. Choose the FINN product" lista os produtos por período e seleciona, com `USE_NRT`, os arquivos diários NRT do
FINN v2.5.1 MODIS+VIIRS para qualquer ano a partir de 2024, inclusive o ano corrente.

## 3. Registros do caderno

Cada registro tem as mesmas cinco partes, com a pergunta, o que foi feito, como repetir, o que mostrou e como ler.

### Registro 1. As unidades do FINN são as do README?

**Pergunta.** O README que o NSF NCAR distribui com o FINN v2.5 dá as espécies gasosas em mol dia⁻¹. Todos os campos dos
arquivos estão em mols?

**O que foi feito.** Para cada registro, o fator de emissão implícito no arquivo (massa da espécie dividida pela
biomassa queimada, a partir dos campos `AREA` e `BMASS`) foi comparado com a Tabela 4 de Wiedinmyer et al. (2023),
espécie por espécie e tipo de vegetação por tipo de vegetação.

**Como repetir.** `python python/analysis/a09_emission_factor_check.py`

**O que mostrou.** Com a conversão usada pelo FINN_SC (gases em mol dia⁻¹, com `NOXasNO`, `NMOC` e `NMHC` lidos em
kg dia⁻¹), as medianas dos fatores implícitos ficam entre {D(n['ef_min'], 4)} e {D(n['ef_max'], 4)} vez os publicados
nos {n['ef_n']} pares de espécie e vegetação verificados (`results/tables/emission_factor_check.csv`). Lidos como mols,
o `NOXasNO` ficaria cerca de 33 vezes baixo demais e o `NMHC` cerca de 14 vezes (README deste repositório).

**Como ler.** Os arquivos são coerentes entre si, e a unidade do README está errada para três campos agregados. O
`python/finn_sc/convert_units.py` trata esses campos como massas.

### Registro 2. O que é um fogo, e o que se conta?

**Pergunta.** Um arquivo do FINN tem uma linha por pedaço de polígono queimado. Que unidade o inventário deve contar, e
o que fazer com lugares quentes em muitos dias por outros motivos?

**O que foi feito.** Registros, detecções (dia + `FIREID`) e eventos de fogo (dia + `POLYID`) foram contados para cada
ano e produto. Locais com detecções em 16 ou mais dias de um ano civil num raio de 1 km (o critério do produto MODIS;
Giglio et al., 2021) foram marcados como fontes de calor persistentes, retirados das contagens e dos mapas e mantidos nos
totais de emissão.

**Como repetir.** `python python/analysis/a01_events_screening.py`

**O que mostrou.** Em 2025, {I(n['records'])} registros, {I(n['detections'])} detecções, {I(n['events'])} eventos e
{I(n['events_screened'])} eventos triados. De 2012 a 2025, a triagem retirou de {n['flag_min']} a {n['flag_max']}
eventos por ano, com o máximo em {n['flag_max_y']} (`results/tables/state_counts.csv`). A Figura 2 mostra quanto a
escolha da unidade muda a contagem.

**Como ler.** O evento de fogo é a unidade do FINN mais próxima de "um fogo". Contar registros inflaria a contagem de
2025 em cerca de dois terços.

### Registro 3. Como a atividade de fogo variou de 2012 a 2025?

**Pergunta.** Há tendência, e quanto pesa o sensor do satélite?

**O que foi feito.** Séries anuais de eventos triados, área do FINN e emissões para MODIS+VIIRS (o produto principal) e
só MODIS, testes de Mann–Kendall com inclinação de Sen e razões entre os dois produtos ano a ano.

**Como repetir.** `python python/analysis/a02_series_trends.py`

**O que mostrou.** Os eventos triados variaram de {I(n['scr_min'])} ({n['scr_min_y']}) a {I(n['scr_max'])}
({n['scr_max_y']}), sem tendência monotônica (Mann–Kendall com p ≥ {D(floor2(n['mk_pmin']), 2)} para eventos, área,
CO₂ e MP₂,₅ em 2012–2025; `results/tables/mann_kendall.csv`). O VIIRS multiplicou os eventos por {D(n['vi_ev0'], 1)} a
{D(n['vi_ev1'], 1)} e elevou o CO₂ em {D(n['vi_co0'], 1)}% a {D(n['vi_co1'], 1)}% em {n['vi_y0']}–{n['vi_y1']}
(FINN v2.5; `results/tables/viirs_effect.csv`).

![Figura 8](../results/figures/Fig02_annual_series.png)

*Figura 8. Séries anuais de 2003 a 2025 (`results/figures/Fig02_annual_series.png`, desenhada por
`python/analysis/a10_figures.py`).*

**Como ler.** A atividade de fogo muda de um ano para outro sem direção clara. A escolha do sensor multiplica a
contagem de eventos por cerca de quatro, mais que a variação entre anos (a maior contagem é {D(n['scr_max'] / n['scr_min'], 1)}
vezes a menor), e por isso valores só MODIS e MODIS+VIIRS devem ficar em séries separadas.

### Registro 4. Onde a queima se concentra?

**Pergunta.** Quais municípios e mesorregiões concentram os fogos e as emissões?

**O que foi feito.** Cada evento foi atribuído ao município com a maior parte da sua área (malha do IBGE de 2024), e
eventos e emissões foram somados por município e por mesorregião. Os eventos de 2025 também foram mapeados como
densidade de kernel.

**Como repetir.** `python python/analysis/a03_municipal_mesoregion.py`; com R, `Rscript R/analysis/kde_events.R`

**O que mostrou.** Em 2025, a mesorregião Serrana emitiu {D(n['serrana'], 1)}% do CO₂ do Estado, e Serrana e Oeste
Catarinense juntas, {D(n['serrana_oeste'], 1)}% (`results/tables/mesoregion_2025.csv`). A Serrana tem
{D(n['serrana_grass'], 1)}% dos campos do Estado, e o Oeste Catarinense {D(n['oeste_crop'], 1)}% das lavouras
temporárias (MapBiomas 2019; `results/tables/landcover2019_mesoregion.csv`).

![Figura 9](../results/figures/Fig03_events_municipal_2025.png)

*Figura 9. Eventos de fogo por município em 2025 (`results/figures/Fig03_events_municipal_2025.png`).*

**Como ler.** A queima se concentra nos campos de altitude da Serrana e nas áreas agrícolas do oeste.

### Registro 5. A área do FINN é realista?

**Pergunta.** A área do FINN vem de áreas fixas por pixel. Como ela se compara com as cicatrizes mapeadas em imagens?

**O que foi feito.** As áreas anuais e municipais do FINN foram comparadas com o MapBiomas Fogo (Coleção 4) e com o
MODIS MCD64A1 (500 m), ambos somados por município no Google Earth Engine (`gee/mapbiomas_fogo_col4_municipal.js`,
`gee/mcd64a1_municipal_2012_2024.ipynb`).

**Como repetir.** `python python/analysis/a05_mapbiomas_comparison.py` e
`python python/analysis/a12_gee_review_outputs.py`; para refazer a parte de Earth Engine, veja a seção "Google Colab e
Earth Engine" do README.

**O que mostrou.** Razões medianas de {D(n['mb_med'], 1)} (MapBiomas) e {D(n['mc_med'], 1)} (MCD64A1), com séries
anuais do FINN e do MapBiomas que andam juntas (r = {D(n['mb_r'], 2)}; seção 1.3).

**Como ler.** A área do FINN resulta de uma contagem de detecções vezes uma área fixa e funciona como índice de
atividade de fogo, sem equivaler à área queimada em km². As variações entre anos seguem as cicatrizes mapeadas melhor que
os totais.

### Registro 6. O clima explica as diferenças entre anos?

**Pergunta.** Os anos com mais fogo são os mais secos?

**O que foi feito.** Na estação de queimadas (julho a novembro), a precipitação (soma), a umidade do solo, a
temperatura e o déficit de pressão de vapor (médias) do ERA5-Land e o Índice Oceânico do Niño foram correlacionados com
eventos, área do FINN e CO₂ (Spearman, correção de Holm, n = {n['cl_n']} anos; insumos gerados por
`gee/era5land_oni_fire_season.py`).

**Como repetir.** `python python/analysis/a06_climate_drivers.py`

**O que mostrou.** Estações mais chuvosas tiveram menos eventos (ρ = {D(n['cl_events'], 2)}) e menos área do FINN e CO₂
(ρ = {D(n['cl_co2'], 2)}), com p ajustado por Holm de {D(n['cl_holm0'], 3)} a {D(n['cl_holm1'], 3)}
(`results/tables/climate_correlations.csv`).

**Como ler.** O clima molda as diferenças entre anos. Com {n['cl_n']} anos, só associações fortes podem ser detectadas.

### Registro 7. Quais paisagens queimam de novo e de novo?

**Pergunta.** O fogo se espalha por todas as coberturas da terra ou volta aos mesmos lugares?

**O que foi feito.** As frações de cobertura da terra do MapBiomas nos 295 municípios
(`gee/mapbiomas_lulc_fractions_all295.ipynb`) foram correlacionadas com a densidade de eventos. A recorrência foi contada
numa grade de 2 km como o número de anos de 2012 a 2025 com pelo menos um evento, segundo a cobertura que domina cada
célula.

**Como repetir.** `python python/analysis/a07_landcover.py` e `python python/analysis/a13_recurrence_landcover.py`

**O que mostrou.** A densidade de eventos subiu com a fração de silvicultura (ρ = {D(n['lc_silv'], 2)}) e caiu com a de
floresta (ρ = {D(n['lc_forest'], 2)}) (`results/tables/landcover_spearman.csv`). Entre as células dominadas por campo,
{D(n['rc_grass'], 1)}% tiveram eventos em 7 ou mais dos 14 anos, contra {D(n['rc_forest'], 1)}% das dominadas por
floresta (`results/tables/recurrence_by_landcover.csv`).

**Como ler.** Na maioria das células dominadas por campo, o fogo volta em pelo menos metade dos anos, frequência rara
nas células dominadas por floresta.

### Registro 8. Como as versões do FINN se comparam, e o inventário estadual de 2020 confere?

**Pergunta.** O inventário estadual anterior, de 2020 (LCQAR, 2022), usou o FINN v1.5. O FINN_SC o reproduz, e por que o
FINN v2.5 dá outro total?

**O que foi feito.** Os registros do FINN v1.5 de 2020 dentro do Estado foram comparados com os valores do relatório do
LCQAR. As continuações do dia seguinte do FINN v1.5 (cada detecção MODIS entre cerca de 30° N e 30° S repetida no dia
seguinte com metade das emissões, salvo nova detecção; Wiedinmyer et al., 2011) foram identificadas de {n['fc_y0']} a
{n['fc_y1']}.

**Como repetir.** `python python/analysis/a17_v72_review.py` e `python python/analysis/a20_finn15_correction.py` (as
docstrings listam os insumos do FINN v1.5).

**O que mostrou.** Os registros do FINN v1.5 de 2020 somam {D(n['lq_finn15'], 2)} Mt de CO₂, contra {D(n['lq_lcqar'], 2)}
Mt no relatório do LCQAR (`data/external/legacy_finn15_lcqar_2020.csv`). As continuações do dia seguinte respondem por
{D(n['fc_min'], 1)}% a {D(n['fc_max'], 1)}% do CO₂ anual do FINN v1.5 (`results/tables/finn15_2002_2020_correction.csv`).
O FINN v2.5 MODIS+VIIRS dá {D(n['v25_2020'], 2)} Mt em 2020 (`results/tables/series_state_all_products.csv`).

**Como ler.** O FINN_SC reproduz o inventário anterior quando usa a mesma versão do FINN, e a distância para o FINN v2.5
reflete a versão do modelo e a fonte de detecção.

### Registro 9. Outro inventário feito com o FINN concorda?

**Pergunta.** O BRAIN (Hoinaski et al., 2024) distribui emissões de fogo baseadas no FINN para a modelagem da qualidade
do ar no Brasil. Como essas emissões se comparam com o FINN_SC?

**O que foi feito.** Os arquivos diários de fogo do BRAIN de 2019 e 2020 e os registros do FINN_SC foram postos na mesma
grade de 4 km, e totais, dias, células e municípios foram comparados (`notebooks/BRAIN_FINN_comparison_SC.ipynb`,
executado pelos autores no Colab com `YEAR = 2019` e `YEAR = 2020`; verificação por célula e dia em
`tools/brain_cells_and_finn15_check.py`).

**Como repetir.** Abra o notebook no Colab, defina `YEAR` e rode todas as células.

**O que mostrou.** Em 2019, o BRAIN é igual ao arquivo anual do FINN v1.5 vezes {D(n['br_factor'], 2)} em
{I(n['br_cd'])} de {I(n['br_cd_brain'])} células-dia (`results/brain_2019/tables/processing_checks.csv`). Para o Estado
inteiro, o FINN_SC (FINN v2.5 MODIS+VIIRS) dá {D(n['br2019'], 2)} (2019) e {D(n['br2020'], 2)} (2020) vez o CO do
BRAIN, e as ordens municipais concordam (ρ de Spearman = {D(n['brm2019'], 2)} e {D(n['brm2020'], 2)};
`results/brain_2019/tables/`, `results/brain_2020/tables/`).

**Como ler.** A comparação mede a mudança de versão do FINN e de fonte de detecção. Ela mostra coerência entre versões
do FINN e fica aquém de uma validação independente.

### Registro 10. Os valores de 2024 e 2025 são finais?

**Pergunta.** O FINN_SC usou arquivos NRT em 2024 e 2025. Eles foram lidos corretamente, estão completos, e quanto
diferem as emissões finais?

**O que foi feito.** Dois notebooks de `notebooks/finn_check/` foram executados pelos autores no Colab em 17 de novembro
de 2026 (Figura 10). O primeiro refaz os registros de 2024 e 2025 a partir dos {I(n['n_nrt'])} arquivos diários NRT e
os compara, registro a registro, com o FINN_SC. O segundo lê as grades finais de 0,1° do FINNv2.9.1 no NCAR GDEX
(conjunto d312009), verifica a rota em grade contra o FINN_SC de 2012 a 2023 (seção 1.5) e compara os produtos nas
células internas.

**Como repetir.** Abra cada notebook no Colab. Os insumos e as listas de download do GDEX estão descritos em
[`notebooks/finn_check/README.md`](../notebooks/finn_check/README.md).

**O que mostrou.**

- O processamento é exato, com {I(rec)} registros refeitos ({I(n['rec24'])} em 2024 e {I(n['rec25'])} em 2025) e
  diferença zero (`results/FINN_check/out/yearly_vs_FINN_SC.csv`).
- Faltam arquivos NRT para {n['miss24']} dias de 2024 e {n['miss25']} de 2025 (Figura 4).
- Nas células internas, o FINNv2.9.1 põe {D(n['sh2024'], 1)}% do seu CO₂ de 2024 nos dias sem arquivo e, nos demais dias,
  dá {D(n['r2024'], 3)} (2024) e {D(n['r2025'], 3)} (2025) vez o CO₂ NRT
  (`results/FINN_check/out_v291/gridded_yearly_2024_2025.csv`). Pelos demais anos, esperavam-se {D(n['gap_med'], 1)}%
  nessas datas (intervalo interquartil de {D(n['gap_q25'], 1)}% a {D(n['gap_q75'], 1)}%;
  `results/FINN_check/gap_analysis/gap_summary.csv`).
- O CO₂ do Estado fica em {D(n['v291_2024'], 3)} Mt (2024) e {D(n['v291_2025'], 3)} Mt (2025) com o FINNv2.9.1, contra
  {D(n['nrt_2024'], 3)} e {D(n['nrt_2025'], 3)} Mt no FINN_SC, e a variação de 2024 para 2025 passa a
  {D(n['chg_v291'], 1)}% em vez de {D(n['chg_nrt'], 1)}%.
- De janeiro a abril de 2024, os arquivos finais do FINN v2.5.1 deram {D(n['ja1'], 3)} vez o CO₂ NRT (mesmo código,
  detecções finais), e o FINNv2.9.1 deu {D(n['ja2'], 3)} vez o v2.5.1 final
  (`results/FINN_check/out_v291/gridded_jan_apr_2024_three_products.csv`).
- O padrão espacial se mantém, com a Serrana em {D(n['serr_nrt'], 1)}% do CO₂ de 2025 nos arquivos NRT e
  {D(n['serr_v291'], 1)}% com o FINNv2.9.1 (`results/FINN_check/out_v291/gridded_mesoregion_2024_2025.csv`).

![Figura 10]({f('fig08_logic_2024_2025')})

*Figura 10. O raciocínio da verificação de 2024 e 2025, teste a teste.*

![Figura 11](../results/FINN_check/out_v291/gridded_series_CO2.png)

*Figura 11. CO₂ do Estado por ano a partir dos registros do FINN_SC (arquivos NRT em 2024 e 2025) e das grades finais
(FINN v2.5, e FINNv2.9.1 em 2024 e 2025), com células ponderadas pela área dentro do Estado (rótulos em inglês;
`results/FINN_check/out_v291/gridded_series_CO2.png`).*

**Como ler.** Dois erros puxam em sentidos opostos em 2024. Os dias faltantes retiram emissões, e nos demais dias os
arquivos NRT dão mais CO₂ que os finais. Em 2025 só o segundo erro age. Os manuscritos e o relatório mantêm os valores
NRT e tratam 2024 e 2025 como provisórios.

**Atualização de 18 de novembro de 2026.** O FINNv2.9.1, divulgado em 2026 depois do download dos arquivos NRT (os de
2024 em 30 de maio de 2025), também traz arquivos por fogo, em um arquivo `.tgz` por ano, sensor e especiação no GDEX
(`<ano>_eachfire_modisviirs/FINNv2.9.1_modvrs_{{MOZART,SAPRC,base_FRP}}_<ano>.tgz`). O segundo notebook agora consegue
usar esses arquivos na rota por fogo. Ele foi testado com dados sintéticos, e recalcular eventos, área e valores
municipais de 2024 e 2025 com esses arquivos fica para trabalhos futuros
([`finn_2024_2025_check.pt-BR.md`](finn_2024_2025_check.pt-BR.md)).

## 4. O que segue em aberto

- Ler os arquivos compactados por fogo do FINNv2.9.1 com o notebook atualizado, recalcular detecções, eventos, área e
  valores municipais de 2024 e 2025 e decidir se a série continua com o FINNv2.9.1, depois de compará-lo ao FINN v2.5
  onde os dois existem.
- Obter MP₂,₅, OC e BC do FINNv2.9.1 em unidades de massa (as grades estão em moléculas cm⁻² s⁻¹, sem massa molar).
- Medir o efeito do código FINNv2.9.1 numa estação de queimadas completa (até agora só de janeiro a abril de 2024) e
  examinar o FINNv2.6 (janeiro a abril de 2024, fatores de emissão da base NEIVA) e as pastas `2024_FINNv2.7/` e
  `FINN2.9/` da pasta ACOM do NCAR.
- Validar as estimativas de forma independente, com inventários baseados em outros modelos e com observações de
  qualidade do ar (registro 9).
- Em regiões entre cerca de 23,5° N e 23,5° S, o FINN v2.5 conta os fogos por dois dias, e as contagens deste código
  incluem essas repetições (README).

## 5. Glossário

| Termo | Significado |
|---|---|
| FINN | Fire INventory from NCAR, modelo que transforma detecções de fogo por satélite em emissões diárias de cada fogo |
| MODIS, VIIRS | Sensores de satélite que detectam fogo ativo; os pixels do VIIRS (375 m) são menores que os do MODIS (1 km) |
| Registro | Uma linha de um arquivo do FINN, o pedaço de um polígono em um tipo de vegetação |
| Detecção | Um pixel quente em um dia (dia + `FIREID`) |
| Evento de fogo | O polígono diário do FINN (dia + `POLYID`), atribuído ao município com a maior parte da sua área |
| Fonte de calor persistente | Local com detecções em 16 ou mais dias de um ano num raio de 1 km, retirado das contagens e dos mapas |
| NRT | Arquivos em tempo quase real, feitos em poucos dias com detecções provisórias |
| FINNv2.9.1 | O código usado pelo NCAR nas emissões finais de 2024 e 2025 divulgadas em 2026 |
| Arquivo em grade | Emissões somadas numa grade regular (aqui de 0,1°) em vez de listadas fogo a fogo |
| Célula interna | Célula da grade inteiramente dentro do Estado |
| Fator de emissão | Gramas de uma espécie liberados por quilograma de biomassa queimada, por tipo de vegetação |
| Rota A, rota B | Refazer os registros a partir dos arquivos brutos do FINN (A); reproduzir os resultados a partir dos registros arquivados (B) |

## 6. Fontes

Arquivos do repositório: `README.pt-BR.md`, `CHANGELOG.md`, [`results_map.pt-BR.md`](results_map.pt-BR.md),
[`finn_2024_2025_check.pt-BR.md`](finn_2024_2025_check.pt-BR.md), as tabelas de `results/tables/`, `results/FINN_check/`,
`results/brain_2019/`, `results/brain_2020/` e `data/external/legacy_finn15_lcqar_2020.csv`. As referências completas
estão em [`REFERENCES.md`](../REFERENCES.md).

- Giglio, L., Schroeder, W., Hall, J. V., and Justice, C. O. (2021). MODIS Collection 6 and Collection 6.1 Active Fire
  Product User's Guide, version 1.0.
- Hoinaski, L., Will, R., and Ribeiro, C. B. (2024). Brazilian Atmospheric Inventories – BRAIN: a comprehensive database
  of air quality in Brazil. *Earth System Science Data*, 16(5), 2385–2405. https://doi.org/10.5194/essd-16-2385-2024
- Wiedinmyer, C., Akagi, S. K., Yokelson, R. J., Emmons, L. K., Al-Saadi, J. A., Orlando, J. J., and Soja, A. J. (2011).
  The Fire INventory from NCAR (FINN). *Geoscientific Model Development*, 4(3), 625–641.
  https://doi.org/10.5194/gmd-4-625-2011
- Wiedinmyer, C., et al. (2023). The Fire Inventory from NCAR version 2.5. *Geoscientific Model Development*, 16(13),
  3873–3891. https://doi.org/10.5194/gmd-16-3873-2023
- LCQAR (2022), relatório do inventário estadual de 2020; os valores estão transcritos, com a tabela de origem, em
  `data/external/legacy_finn15_lcqar_2020.csv`.
- NCAR ACOM, README de https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/, e página "Emissions for 2024-2025" da
  wiki do FINN (L. Emmons, atualizada em 30 de outubro de 2026), como citados em
  [`finn_2024_2025_check.pt-BR.md`](finn_2024_2025_check.pt-BR.md).
"""


# ------------------------------------------------------------------------------------------------------------ PDF
CSS = """
@page{size:A4;margin:17mm 15mm 18mm 15mm;@bottom-center{content:counter(page);font:8.5pt 'DejaVu Sans',sans-serif;color:#7b8794}}
body{font:10pt/1.5 'DejaVu Serif',Georgia,serif;color:#1f2933}
h1{font:700 21pt/1.2 'DejaVu Sans',sans-serif;margin:0 0 6pt;color:#1f2933}
h2{font:700 14.5pt/1.25 'DejaVu Sans',sans-serif;margin:20pt 0 6pt;padding-top:6pt;border-top:2pt solid #c2410c;break-after:avoid}
h3{font:700 11.5pt/1.3 'DejaVu Sans',sans-serif;margin:14pt 0 4pt;color:#c2410c;break-after:avoid}
p{margin:0 0 6pt} ul{margin:0 0 6pt 14pt;padding:0} li{margin:0 0 3pt}
figure{margin:6pt 0 12pt;break-inside:avoid} figure img{max-width:100%;max-height:150mm;width:auto;height:auto;display:block;margin:0 auto;border:0.5pt solid #d9dde2}
figcaption{font:8.5pt/1.4 'DejaVu Sans',sans-serif;color:#52606d;margin-top:4pt}
table{border-collapse:collapse;width:100%;font-size:8.5pt;margin:4pt 0 10pt}
th,td{border:0.5pt solid #d9dde2;padding:3pt 5pt;vertical-align:top;text-align:left} th{background:#fef3e7;font-family:'DejaVu Sans',sans-serif}
code{font:8pt 'DejaVu Sans Mono',monospace;background:#f1f3f5;padding:0 2pt;overflow-wrap:anywhere}
pre{background:#f1f3f5;padding:6pt 8pt;border-radius:3pt;white-space:pre-wrap;break-inside:avoid} pre code{background:none;padding:0}
a{color:#0369a1;text-decoration:none}
"""


def to_pdf(md_text, lang, out):
    import markdown
    from weasyprint import HTML
    body = markdown.markdown(md_text, extensions=['tables', 'fenced_code', 'sane_lists'])
    cap = 'Figure' if lang == 'en' else 'Figura'
    body = re.sub(r'<p><img alt="[^"]*" src="([^"]+)" ?/?></p>\s*<p><em>(' + cap + r' \d+\..*?)</em></p>',
                  lambda m: f'<figure><img src="{m.group(1)}" alt=""/><figcaption>{m.group(2)}</figcaption></figure>',
                  body, flags=re.S)
    assert '<p><img' not in body, 'figure without caption'
    title = 'FINN_SC lab notebook' if lang == 'en' else 'Caderno de laboratório do FINN_SC'
    page = (f'<!doctype html><html lang="{"en" if lang == "en" else "pt-BR"}"><head><meta charset="utf-8">'
            f'<title>{E(title)}</title><style>{CSS}</style></head><body>{body}</body></html>')
    HTML(string=page, base_url=str(DOCS) + '/').write_pdf(out)


def main():
    n = numbers()
    FIGDIR.mkdir(parents=True, exist_ok=True)
    for lang in ('en', 'pt'):
        L = labels(n, lang)
        for name, fn in FIGS:
            svg = fn(L, n, lang)
            ET.fromstring(svg)                           # well-formed XML
            assert '—' not in svg
            (FIGDIR / f'{name}_{lang}.svg').write_text(svg, encoding='utf-8')
    head = {'en': '> 🌐 **English** · [Português (pt-BR)](lab_notebook.pt-BR.md) · PDF: '
                  '[`LAB_NOTEBOOK_FINN_SC_en.pdf`](lab_notebook/LAB_NOTEBOOK_FINN_SC_en.pdf)\n\n',
            'pt': '> 🌐 [English](lab_notebook.md) · **Português (pt-BR)** · PDF: '
                  '[`LAB_NOTEBOOK_FINN_SC_pt.pdf`](lab_notebook/LAB_NOTEBOOK_FINN_SC_pt.pdf)\n\n'}
    out = {}
    for lang, fn, md in (('en', text_en, 'lab_notebook.md'), ('pt', text_pt, 'lab_notebook.pt-BR.md')):
        t = fn(n)
        assert '—' not in t and '{' not in t.replace('{MOZART,SAPRC,base_FRP}', ''), lang
        title, rest = t.split('\n', 1)
        (DOCS / md).write_text(title + '\n\n' + head[lang] + rest.lstrip('\n'), encoding='utf-8')
        out[lang] = t
        for m in re.findall(r'\]\(([^)]+\.(?:svg|png|md|pdf))\)', t):
            assert (DOCS / m).exists() or m.endswith('.pdf'), m
        print('wrote', DOCS / md)
    if '--pdf' in sys.argv:
        for lang in ('en', 'pt'):
            p = HERE / f'LAB_NOTEBOOK_FINN_SC_{lang}.pdf'
            to_pdf(out[lang], lang, p)
            print('wrote', p)
    keys = ['records', 'detections', 'events', 'events_screened', 'n_interior', 'n_border', 'miss24', 'miss25', 'n_nrt',
            'rec24', 'rec25', 'mb_med', 'mc_med', 'mb_r', 'mb_rho', 'ef_min', 'ef_max', 'ef_n', 'br2019', 'br2020',
            'brm2019', 'brm2020', 'br_cd', 'br_factor', 'chg_v291', 'chg_nrt', 'v291_2024', 'v291_2025', 'nrt_2024',
            'nrt_2025', 'sh2024', 'r2024', 'r2025', 'ja1', 'ja2', 'serr_nrt', 'serr_v291', 'gi0', 'gi1', 'gs0', 'gs1']
    print({k: (round(n[k], 4) if isinstance(n[k], float) else n[k]) for k in keys})


if __name__ == '__main__':
    main()
