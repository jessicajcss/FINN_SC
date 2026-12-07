#!/usr/bin/env python3
"""a21 - 2024-2025 near-real-time (NRT) files: missing days, expected complete totals, and comparison with the final
FINNv2.9.1 emissions (article v9, SM v4.0, ES&T v9, inventory report Rev 09; 18 Nov 2026).

Inputs (all already in the repository; nothing is downloaded):
  data/derived/finn_sc_records_2003_2025.csv.gz and results/tables/events.csv.gz (screened events, a01)
  results/FINN_check/out/nrt_coverage.csv            days of 2024-2025 with / without a GEOS-Chem NRT file at NCAR
  results/FINN_check/out/final_vs_nrt_2024_jan_apr.csv   final FINN v2.5.1 vs NRT records, January-April 2024
  results/FINN_check/out_v291/gridded_*.csv          FINNv2.9.1 0.1-degree grids vs NRT (Colab run of 17 Nov 2026)
  results/tables/mapbiomas_state.csv                  MapBiomas Fire state area (a05)

Two estimates of the 2024 and 2025 totals with the missing days filled, both written as observed / (1 - share):
  (1) climatological share: the share of the annual total that fell on the same calendar dates in each of the other 13
      years of the MODIS+VIIRS series (2012-2023 and the other year of 2024-2025); summarised by its minimum, quartiles,
      median and maximum. Assumes that 2024 distributed its fire activity over the calendar like those years.
  (2) same-year share: the share of the FINNv2.9.1 2024 (2025) emissions, on the 753 grid cells entirely inside the
      state, that fell on the days without an NRT file. Assumes that the ratio between NRT and FINNv2.9.1 emissions on
      the missing days equals its value on the days with a file. Only for the gases present in the grids (CO2, CO, CH4,
      NH3, SO2); the grids hold no events, detections or area, and their PM2.5, OC and BC fields were not converted.
Neither estimate is a measurement of the missing days.

Outputs: results/FINN_check/v9_analysis/*.csv and results/logs/a21_v9_nrt_gaps.txt
"""
from _setup import ROOT, TAB, Log, load_records, screened_events
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from finn_sc.stats import mann_kendall
try:
    import pymannkendall as pmk
except ImportError:
    pmk = None

L = Log("a21_v9_nrt_gaps")
CHK = ROOT / "results" / "FINN_check"
OUT = CHK / "v9_analysis"
OUT.mkdir(parents=True, exist_ok=True)
SP = ["CO2", "CO", "PM25", "OC", "NOXasNO", "CH4", "NH3", "NMOC", "BC", "SO2"]
GRID_SP = ["CO2", "CO", "CH4", "NH3", "SO2"]

# ---------------------------------------------------------------- missing days
cov = pd.read_csv(CHK / "out" / "nrt_coverage.csv", parse_dates=["date"])
miss = cov.loc[cov["locations"].fillna("").str.strip() == "", "date"]
MISS = {y: sorted(miss[miss.dt.year == y].dt.strftime("%m-%d")) for y in (2024, 2025)}
assert len(MISS[2024]) == 40 and len(MISS[2025]) == 2, {k: len(v) for k, v in MISS.items()}
bym = miss.groupby([miss.dt.year.rename("year"), miss.dt.month.rename("month")]).size().rename("missing_days")
bym.reset_index().to_csv(OUT / "missing_days_by_month.csv", index=False)
L("missing NRT days by year and month:", bym.to_dict())
L("2024 missing days in July-September:", int(bym.loc[2024].loc[7:9].sum()), "of", len(MISS[2024]))

# ---------------------------------------------------------------- climatological shares
rec = load_records()
rec = rec[rec.sensor == "MODIS+VIIRS"].copy()
rec["md"] = (pd.to_datetime(rec.year.astype(str) + "-01-01") + pd.to_timedelta(rec.DAY - 1, unit="D")).dt.strftime("%m-%d")
ev = screened_events()
ev = ev[(ev.sensor == "MODIS+VIIRS") & ~ev.flag].copy()
ev["md"] = (pd.to_datetime(ev.year.astype(str) + "-01-01") + pd.to_timedelta(ev.DAY - 1, unit="D")).dt.strftime("%m-%d")
VARS = ["events", "area_km2"] + SP


def totals(r, e):
    t = {"events": len(e), "area_km2": r.AREA.sum() / 1e6}
    t.update({s: r[s].sum() for s in SP})
    return t


annual = {y: totals(r, ev[ev.year == y]) for y, r in rec.groupby("year")}
rows = []
for y in sorted(annual):
    r, e = rec[rec.year == y], ev[ev.year == y]
    for gy in (2024, 2025):
        m = totals(r[r.md.isin(MISS[gy])], e[e.md.isin(MISS[gy])])
        rows.append({"year": y, "gap_of": gy, **{v: 100 * m[v] / annual[y][v] for v in VARS}})
SH = pd.DataFrame(rows)
SH.to_csv(OUT / "gap_share_by_reference_year.csv", index=False)

# same-year shares from the FINNv2.9.1 grids (interior cells)
gy_ = pd.read_csv(CHK / "out_v291" / "gridded_yearly_2024_2025.csv")
same = {(int(r.year), r.species): r.pct_v291_on_days_without_nrt for r in gy_.itertuples()}

exp = []
for gy in (2024, 2025):
    ref = SH[(SH.gap_of == gy) & (SH.year != gy)]
    assert len(ref) == 13
    for v in VARS:
        s = ref[v]
        q = {"min": s.min(), "q25": s.quantile(.25), "median": s.median(), "q75": s.quantile(.75), "max": s.max()}
        obs = annual[gy][v]
        row = {"year": gy, "variable": v, "observed": obs, **{f"clim_share_{k}_pct": x for k, x in q.items()},
               **{f"clim_expected_{k}": obs / (1 - x / 100) for k, x in q.items()}}
        if (gy, v) in same:
            row["sameyear_share_pct"] = same[(gy, v)]
            row["sameyear_expected"] = obs / (1 - same[(gy, v)] / 100)
        exp.append(row)
EXP = pd.DataFrame(exp)
EXP.to_csv(OUT / "expected_totals_2024_2025.csv", index=False)
L("calendar share of the 2024 missing dates: %.1f%%" % (100 * 40 / 366))
L(EXP[["year", "variable", "observed", "clim_share_median_pct", "clim_share_q25_pct", "clim_share_q75_pct",
       "clim_expected_median", "clim_expected_q25", "clim_expected_q75", "sameyear_share_pct", "sameyear_expected"]]
  .round(3).to_string(index=False))


def ex(year, v, k):
    r = EXP[(EXP.year == year) & (EXP.variable == v)].iloc[0]
    return r["observed"] if k == "observed" else r[k]


# changes 2023 -> 2024 -> 2025 under each estimate (2025 filled with the same statistic, as 2024)
chg = []
for v in VARS:
    keys = ["observed", "clim_expected_min", "clim_expected_q25", "clim_expected_median", "clim_expected_q75",
            "clim_expected_max"] + (["sameyear_expected"] if (2024, v) in same else [])
    for k in keys:
        a, b, c = annual[2023][v], ex(2024, v, k), ex(2025, v, k)
        chg.append({"variable": v, "estimate": k, "v2023": a, "v2024": b, "v2025": c,
                    "chg_2023_2024_pct": 100 * (b / a - 1), "chg_2024_2025_pct": 100 * (c / b - 1)})
CHG = pd.DataFrame(chg)
CHG.to_csv(OUT / "expected_changes_2023_2025.csv", index=False)
L(CHG[CHG.variable.isin(["events", "area_km2", "CO2", "CO", "PM25"])].round(2).to_string(index=False))

# FINN / MapBiomas area ratio in 2024
mb = pd.read_csv(TAB / "mapbiomas_state.csv").set_index("year")
mbr = [{"estimate": k, "finn_area_km2": ex(2024, "area_km2", k), "mapbiomas_km2": mb.loc[2024, "mb"],
        "ratio": ex(2024, "area_km2", k) / mb.loc[2024, "mb"],
        "finn_chg_2023_2024_pct": 100 * (ex(2024, "area_km2", k) / mb.loc[2023, "finn"] - 1),
        "mb_chg_2023_2024_pct": 100 * (mb.loc[2024, "mb"] / mb.loc[2023, "mb"] - 1)}
       for k in ("observed", "clim_expected_q25", "clim_expected_median", "clim_expected_q75")]
pd.DataFrame(mbr).to_csv(OUT / "mapbiomas_ratio_2024_expected.csv", index=False)
L(pd.DataFrame(mbr).round(2).to_string(index=False))
assert abs(mb.loc[2024, "finn"] - annual[2024]["area_km2"]) < 1e-6

# ---------------------------------------------------------------- municipalities (screened events, 2024)
mrow = []
e24 = ev[ev.year == 2024].groupby("mun_event").size()
e25 = ev[ev.year == 2025].groupby("mun_event").size()
for mun, n24 in e24.items():
    sh = []
    for y in sorted(annual):
        if y == 2024:
            continue
        e = ev[(ev.year == y) & (ev.mun_event == mun)]
        if len(e):
            sh.append(100 * e.md.isin(MISS[2024]).sum() / len(e))
    med = float(np.median(sh)) if sh else 0.0
    mrow.append({"municipality": mun, "events_2024": int(n24), "events_2025": int(e25.get(mun, 0)),
                 "ref_years_with_events": len(sh), "median_share_pct": med,
                 "q25_share_pct": float(np.quantile(sh, .25)) if sh else 0.0,
                 "q75_share_pct": float(np.quantile(sh, .75)) if sh else 0.0,
                 "expected_2024_median": n24 / (1 - med / 100)})
MU = pd.DataFrame(mrow).sort_values("events_2024", ascending=False)
MU.to_csv(OUT / "municipal_events_2024_expected.csv", index=False)
L(MU.head(12).round(1).to_string(index=False))
L("municipalities with >= 100 screened events: 2024 observed", int((MU.events_2024 >= 100).sum()),
  "| 2024 expected (median share)", int((MU.expected_2024_median >= 100).sum()),
  "| 2025 observed", int((e25 >= 100).sum()))

# ---------------------------------------------------------------- Mann-Kendall with 2024-2025 filled or removed
yrs = list(range(2012, 2026))
base = {v: pd.Series({y: annual[y][v] for y in yrs}) for v in ("events", "area_km2", "CO2", "PM25")}
v291_state = gy_.set_index(["year", "species"]).v291_SC_cell_fraction
scen = {"observed 2012-2025": lambda v, s: s,
        "2012-2023 (without the NRT years)": lambda v, s: s.loc[2012:2023]}
for k in ("clim_expected_q25", "clim_expected_median", "clim_expected_q75", "clim_expected_max"):
    scen[f"2024-2025 filled ({k})"] = (lambda kk: lambda v, s: s.where(~s.index.isin([2024, 2025]),
                                        pd.Series({2024: ex(2024, v, kk), 2025: ex(2025, v, kk)})))(k)
scen["2024-2025 filled (same-year FINNv2.9.1 share; CO2 only)"] = lambda v, s: (
    s.where(~s.index.isin([2024, 2025]), pd.Series({2024: ex(2024, v, "sameyear_expected"),
                                                     2025: ex(2025, v, "sameyear_expected")})) if v == "CO2" else None)
scen["2024-2025 replaced by FINNv2.9.1 grids (CO2 only)"] = lambda v, s: (
    s.where(~s.index.isin([2024, 2025]), pd.Series({2024: v291_state[(2024, "CO2")], 2025: v291_state[(2025, "CO2")]}))
    if v == "CO2" else None)
mk = []
for name, f in scen.items():
    for v, s in base.items():
        y = f(v, s.copy())
        if y is None:
            continue
        m = mann_kendall(y.values)
        m.update(scenario=name, variable=v,
                 p_hamed_rao=pmk.hamed_rao_modification_test(y.values).p if pmk else np.nan)
        mk.append(m)
MK = pd.DataFrame(mk)[["scenario", "variable", "n", "S", "tau", "z", "p", "sen", "sen_pct_mean", "p_hamed_rao"]]
MK.to_csv(OUT / "mann_kendall_sensitivity.csv", index=False)
L(MK.round(3).to_string(index=False))

# ---------------------------------------------------------------- NRT vs FINNv2.9.1, day by day (interior cells)
g = pd.read_csv(CHK / "out_v291" / "gridded_daily.csv", parse_dates=["date"])
g = g[g.year.isin([2024, 2025])].copy()
ag = []
for y, d in g.groupby("year"):
    f = d[d.nrt_file.astype(bool)]
    a, b = f.nrt_int_CO2.values, f.grid_int_CO2.values
    n = len(f)
    k = int(np.ceil(0.1 * n))
    top_a = set(f.nlargest(k, "nrt_int_CO2").date)
    top_b = set(f.nlargest(k, "grid_int_CO2").date)
    both = (a > 0) & (b > 0)
    rat = b[both] / a[both]
    mo = f.groupby(f.date.dt.month)[["nrt_int_CO2", "grid_int_CO2"]].sum()
    mo_all = d.groupby(d.date.dt.month)[["grid_int_CO2"]].sum()
    ag.append({"year": y, "days_with_nrt_file": n, "days_without": int((~d.nrt_file.astype(bool)).sum()),
               "v291_over_nrt_total": b.sum() / a.sum(),
               "pearson_daily": pearsonr(a, b)[0], "spearman_daily": spearmanr(a, b)[0],
               "pearson_monthly": pearsonr(mo.nrt_int_CO2, mo.grid_int_CO2)[0],
               "peak_month_nrt": int(mo.nrt_int_CO2.idxmax()), "peak_month_v291_file_days": int(mo.grid_int_CO2.idxmax()),
               "peak_month_v291_all_days": int(mo_all.grid_int_CO2.idxmax()),
               "top_decile_days": k, "top_decile_overlap": len(top_a & top_b),
               "days_both_positive": int(both.sum()),
               "daily_ratio_median": np.median(rat), "daily_ratio_q25": np.quantile(rat, .25),
               "daily_ratio_q75": np.quantile(rat, .75),
               "days_nrt_pos_v291_zero": int(((a > 0) & (b == 0)).sum()),
               "days_v291_pos_nrt_zero": int(((b > 0) & (a == 0)).sum()),
               "nrt_CO2_on_days_v291_zero_pct": 100 * a[(a > 0) & (b == 0)].sum() / a.sum()})
AG = pd.DataFrame(ag)
AG.to_csv(OUT / "nrt_vs_v291_daily_agreement.csv", index=False)
L(AG.round(3).T.to_string())

# ---------------------------------------------------------------- January-April 2024, final v2.5.1 vs NRT records
fj = pd.read_csv(CHK / "out" / "final_vs_nrt_2024_jan_apr.csv")
jr = {c: fj[f"{c}_final"].sum() / fj[f"{c}_NRT"].sum() for c in ("records", "detections", "events", "area_km2", "CO2",
                                                                  "CO", "PM25")}
pd.DataFrame([jr]).to_csv(OUT / "jan_apr_2024_final_over_nrt_records.csv", index=False)
L("Jan-Apr 2024, final v2.5.1 / NRT (records):", {k: round(v, 3) for k, v in jr.items()})
L("Jan-Apr 2024, final v2.5.1 / NRT CO2 by month:", (fj.CO2_final / fj.CO2_NRT).round(3).tolist())
t3 = pd.read_csv(CHK / "out_v291" / "gridded_jan_apr_2024_three_products.csv")
L(t3[t3.species == "CO2"].round(3).to_string(index=False))
L.save()
