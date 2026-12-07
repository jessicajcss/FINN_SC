#!/usr/bin/env python3
"""gap_2024_2025.py - size of the days without a FINN v2.5.1 NRT GEOS-Chem file (2024: 40 days; 2025: 2 days),
found by FINN_2024_2025_check_colab.ipynb (nrt_coverage.csv), estimated from the other years of the MODIS+VIIRS series.
For each year of 2012-2025, the share of the annual total that fell on the same calendar dates is computed; the 2024
total is then scaled as observed / (1 - share) for the median, quartiles, minimum and maximum share of the other years.
This is a climatological estimate that assumes 2024 distributed its fires over the calendar like the other years;
it is not a measurement of the missing days.
Usage (from the FINN_SC_pipeline_v2 folder): python3 results/FINN_check/gap_analysis/gap_2024_2025.py"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(HERE, '..', '..', '..', 'data', 'derived', 'finn_sc_records_2003_2025.csv.gz')
COV = os.path.join(HERE, '..', 'out', 'nrt_coverage.csv')

r = pd.read_csv(REC)
r = r[r.sensor == 'MODIS+VIIRS'].copy()
r['date'] = pd.to_datetime(r.year.astype(str) + '-01-01') + pd.to_timedelta(r.DAY - 1, unit='D')
r['md'] = r.date.dt.strftime('%m-%d')

cov = pd.read_csv(COV)
# days of 2024-2025 without a GEOS-Chem NRT file in any NCAR folder (empty 'locations' in nrt_coverage.csv)
md = pd.to_datetime(cov.loc[cov['locations'].fillna('').str.strip() == '', 'date'])
MISS = {y: sorted(md[md.dt.year == y].dt.strftime('%m-%d')) for y in (2024, 2025)}
assert len(MISS[2024]) == 40 and len(MISS[2025]) == 2, MISS

KEYS = ['events', 'detections', 'area_km2', 'CO2', 'CO', 'PM25']


def tot(d):
    return {'events': d[['DAY', 'POLYID']].drop_duplicates().shape[0],
            'detections': d[['DAY', 'FIREID']].drop_duplicates().shape[0],
            'area_km2': d.AREA.sum() / 1e6, 'CO2': d.CO2.sum(), 'CO': d.CO.sum(), 'PM25': d.PM25.sum()}


rows, annual = [], {}
for y, d in r.groupby('year'):
    T = tot(d)
    annual[y] = T
    for gy in (2024, 2025):
        M = tot(d[d.md.isin(MISS[gy])])
        rows.append({'year': y, 'gap_of': gy, 'dates': len(MISS[gy]),
                     'dates_with_records': d[d.md.isin(MISS[gy])].md.nunique(),
                     **{'share_%s_pct' % k: 100 * M[k] / T[k] for k in KEYS}})
S = pd.DataFrame(rows)
S.to_csv(os.path.join(HERE, 'gap_share_by_year.csv'), index=False)

summ = []
for gy in (2024, 2025):
    ref = S[(S.gap_of == gy) & (S.year != gy)]
    for k in KEYS:
        v = ref['share_%s_pct' % k]
        q = {'min': v.min(), 'q25': v.quantile(.25), 'median': v.median(), 'q75': v.quantile(.75), 'max': v.max()}
        obs = annual[gy][k]
        summ.append({'gap_of': gy, 'variable': k, 'n_ref_years': len(v), 'observed': obs,
                     **{'share_%s_pct' % a: b for a, b in q.items()},
                     **{'implied_total_%s' % a: obs / (1 - b / 100) for a, b in q.items()}})
G = pd.DataFrame(summ)
G.to_csv(os.path.join(HERE, 'gap_summary.csv'), index=False)

# changes 2023 -> 2024 and 2024 -> 2025, observed and with both years scaled by the same share statistic
chg = []
for k in KEYS:
    g24 = G[(G.gap_of == 2024) & (G.variable == k)].iloc[0]
    g25 = G[(G.gap_of == 2025) & (G.variable == k)].iloc[0]
    for a in ('observed', 'min', 'q25', 'median', 'q75', 'max'):
        v24 = g24['observed'] if a == 'observed' else g24['implied_total_' + a]
        v25 = g25['observed'] if a == 'observed' else g25['implied_total_median']
        chg.append({'variable': k, 'share_statistic_2024': a, 'value_2023': annual[2023][k], 'value_2024': v24,
                    'value_2025': v25, 'change_2023_2024_pct': 100 * (v24 / annual[2023][k] - 1),
                    'change_2024_2025_pct': 100 * (v25 / v24 - 1)})
C = pd.DataFrame(chg)
C.to_csv(os.path.join(HERE, 'gap_implied_changes.csv'), index=False)

# July-September days without any record, per year (a missing file shows as a run of empty days)
runs = []
for y, d in r.groupby('year'):
    days = set(d.DAY)
    a, b = pd.Timestamp('%d-07-01' % y).dayofyear, pd.Timestamp('%d-09-30' % y).dayofyear
    run = best = n0 = 0
    for k in range(a, b + 1):
        if k in days:
            run = 0
        else:
            run += 1; n0 += 1; best = max(best, run)
    runs.append({'year': y, 'jul_sep_days_without_records': n0, 'longest_run_days': best})
pd.DataFrame(runs).to_csv(os.path.join(HERE, 'julsep_days_without_records.csv'), index=False)

pd.set_option('display.width', 200)
print(S[S.gap_of == 2024][['year', 'dates_with_records', 'share_events_pct', 'share_area_km2_pct', 'share_CO2_pct']].round(1).to_string(index=False))
print(G[['gap_of', 'variable', 'observed', 'share_min_pct', 'share_q25_pct', 'share_median_pct', 'share_q75_pct', 'share_max_pct',
         'implied_total_median']].round(2).to_string(index=False))
print(C[C.variable.isin(['events', 'area_km2', 'CO2'])].round(1).to_string(index=False))
print(pd.DataFrame(runs).to_string(index=False))
