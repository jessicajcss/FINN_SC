#!/usr/bin/env python3
"""a26 - further checks for the ES&T manuscript (11 Dec 2026).

No new data. Every value is computed from tables already in results/tables/ or from the archived records.

1. One metric for Figure 7. Each choice and the interannual variability are expressed as |ln(ratio)|:
   - interannual span: ln(max/min) of the annual MODIS+VIIRS CO2, 2012-2025 and 2012-2021 (FINN v2.5 only),
     and the standard deviation of ln(annual CO2) over the same years;
   - each alternative: |ln(alternative/inventory)| per year (sensitivity_factors.csv, forest_class_scenario_annual.csv),
     FINN v1.5 against FINN v2.5 MODIS and MODIS+VIIRS for 2020 (inventory_comparison_2020.csv).
2. Area implied by GFAS. GFAS v1.2 has no burned-area term. If the FINN dry matter per km2 of FINN area were right,
   the GFAS dry matter would correspond to an area A_GFAS = A_FINN / (DM_FINN / DM_GFAS). The ratio A_GFAS / A_mapped
   = (A_FINN / A_mapped) / (DM_FINN / DM_GFAS) is computed per year, 2012-2023 (complete years), with MODIS+VIIRS and
   with MODIS (the detection source of GFAS), against MapBiomas Fire and MCD64A1. This is a consistency check under that
   assumption, not a measurement of the burned area: the FINN/GFAS ratio mixes the area term with the fuel loadings, and
   the GFAS conversion factors were fitted to GFED3.1 (Kaiser et al., 2012). Dry matter in gfas_vs_finn_annual.csv is in t,
   so the columns *_kt are kt (per km2: kt km-2 = kg m-2).
3. Climate association without the incomplete year 2024 (near-real-time files lack 40 days) and with 2024 filled with
   the expected median (results/FINN_check/v9_analysis/expected_totals_2024_2025.csv). Spearman, events, FINN area and
   CO2 against July-November precipitation.
4. FINN v1.5 / FINN v2.5 ratios of CO and PM2.5 in 2020, next to CO2 (records of both versions).
Outputs: results/tables/review_log_metric.csv, gfas_implied_area.csv, climate_without_2024.csv,
finn15_v25_species_ratios_2020.csv; log results/logs/a26_review_checks.txt.
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from _setup import ROOT, TAB, Log, load_records, path

L = Log("a26_review_checks")

# ---------------------------------------------------------------- 1. one metric
sf = pd.read_csv(TAB / "sensitivity_factors.csv")
t2 = pd.read_csv(TAB / "table2_state_emissions_2012_2025.csv").set_index("year")
co2 = t2["CO2"]
rows = []
for lab, yrs in (("2012-2025", range(2012, 2026)), ("2012-2021", range(2012, 2022))):
    x = np.log(co2.loc[list(yrs)])
    rows.append(dict(item=f"interannual span ln(max/min), {lab}", n=len(x), min=x.max() - x.min(),
                     median=x.max() - x.min(), max=x.max() - x.min(), sd_ln_co2=x.std(ddof=1)))
    L(f"interannual {lab}: CO2 {co2.loc[list(yrs)].min()/1e6:.3f}-{co2.loc[list(yrs)].max()/1e6:.3f} Mt; "
      f"ln(max/min) = {x.max()-x.min():.3f}; SD ln = {x.std(ddof=1):.3f}")
sd_ref = rows[1]["sd_ln_co2"]          # 2012-2021, one model version and detection source

def add(item, v):
    a = np.abs(np.log(np.asarray(v, float)))
    rows.append(dict(item=item, n=len(a), min=a.min(), median=np.median(a), max=a.max(), sd_ln_co2=np.nan))
    L(f"{item}: |ln| {a.min():.3f}-{a.max():.3f}, median {np.median(a):.3f} "
      f"(factor {np.exp(np.median(a)):.2f}; {np.median(a)/sd_ref:.1f} SD of ln CO2 2012-2021)")

add("MODIS only vs MODIS+VIIRS (2012-2023)", sf.loc[sf.item == "modis_only", "value"])
f15 = pd.read_csv(path("finn15_2020_records"))
ser = pd.read_csv(TAB / "series_state_all_products.csv")
s20 = ser[(ser.year == 2020) & (ser.version == "v2.5")].set_index("sensor")
add("FINN v1.5 vs v2.5 MODIS (2020)", [f15["CO2"].sum() / s20.loc["MODIS", "CO2"]])
add("FINN v1.5 vs v2.5 MODIS+VIIRS (2020)", sf.loc[sf.item == "finn_v15", "value"])
fca = pd.read_csv(TAB / "forest_class_scenario_annual.csv")
add("tropical forest class (2012-2025)", fca["scenario_vs_reported"])
add("MapBiomas Fire area (2012-2024)", sf.loc[sf.item == "mapbiomas_area", "value"])
add("MCD64A1 area (2012-2024)", sf.loc[sf.item == "mcd64a1_area", "value"])
for it in ("mapbiomas_area", "mcd64a1_area", "modis_only"):
    v = sf.loc[sf.item == it, "value"]
    L(f"  {it}: factor {v.min():.4f}-{v.max():.4f} (years {int(sf.loc[v.idxmin(),'year'])}, {int(sf.loc[v.idxmax(),'year'])})")
pd.DataFrame(rows).to_csv(TAB / "review_log_metric.csv", index=False)

# ---------------------------------------------------------------- 2. area implied by GFAS
g = pd.read_csv(TAB / "gfas_vs_finn_annual.csv").set_index("year")
mb = pd.read_csv(TAB / "mapbiomas_state.csv").set_index("year")
sc = pd.read_csv(TAB / "emission_scenario_mapped_area.csv").set_index("year")
rec = load_records("MODIS")
a_mod = rec[rec.year.between(2012, 2023)].groupby("year")["AREA"].sum() / 1e6   # m2 -> km2
recmv = load_records("MV")
a_mv_chk = recmv[recmv.year.between(2012, 2023)].groupby("year")["AREA"].sum() / 1e6
yrs = list(range(2012, 2024))
d = pd.DataFrame(index=yrs)
d["finn_area_MV_km2"] = mb.loc[yrs, "finn"]
d["check_MV_area_from_records"] = a_mv_chk.loc[yrs] / d["finn_area_MV_km2"]
d["finn_area_MODIS_km2"] = a_mod.loc[yrs]
d["mb_km2"] = mb.loc[yrs, "mb"]
d["mcd_km2"] = sc.loc[yrs, "mcd_area_km2"]
d["dm_ratio_MV"] = g.loc[yrs, "ratio_FINN_MV_over_GFAS_State_DM"]
d["dm_ratio_MODIS"] = g.loc[yrs, "ratio_FINN_MODIS_over_GFAS_State_DM"]
d["finn_DM_per_km2_MV_kt"] = g.loc[yrs, "MV_State_DM"] / d["finn_area_MV_km2"] / 1e3
d["finn_DM_per_km2_MODIS_kt"] = g.loc[yrs, "MODIS_State_DM"] / d["finn_area_MODIS_km2"] / 1e3
d["gfas_DM_kt"] = g.loc[yrs, "gfas_State_DM_rate"] / 1e3
for s in ("MV", "MODIS"):
    d[f"area_gfas_{s}_km2"] = d[f"finn_area_{s}_km2"] / d[f"dm_ratio_{s}"]
    d[f"area_gfas_{s}_over_mb"] = d[f"area_gfas_{s}_km2"] / d["mb_km2"]
    d[f"area_gfas_{s}_over_mcd"] = d[f"area_gfas_{s}_km2"] / d["mcd_km2"]
d["finn_MV_over_mb"] = d["finn_area_MV_km2"] / d["mb_km2"]
d["finn_MODIS_over_mb"] = d["finn_area_MODIS_km2"] / d["mb_km2"]
d["gfas_DM_per_mb_km2_kt"] = d["gfas_DM_kt"] / d["mb_km2"]
d.index.name = "year"
d.to_csv(TAB / "gfas_implied_area.csv")
L("MV area from records / mapbiomas_state finn: min %.6f max %.6f" % (d.check_MV_area_from_records.min(), d.check_MV_area_from_records.max()))
for c in ("finn_MV_over_mb", "finn_MODIS_over_mb", "dm_ratio_MV", "dm_ratio_MODIS", "area_gfas_MV_over_mb",
          "area_gfas_MODIS_over_mb", "area_gfas_MV_over_mcd", "area_gfas_MODIS_over_mcd",
          "finn_DM_per_km2_MV_kt", "finn_DM_per_km2_MODIS_kt", "gfas_DM_per_mb_km2_kt"):
    L(f"{c}: {d[c].min():.2f}-{d[c].max():.2f}, median {d[c].median():.2f}")
L("rho(area_gfas_MV, mb) = %.2f; rho(area_gfas_MODIS, mb) = %.2f" % (
    spearmanr(d.area_gfas_MV_km2, d.mb_km2)[0], spearmanr(d.area_gfas_MODIS_km2, d.mb_km2)[0]))

ev_all = pd.read_csv(TAB / "series_state_all_products.csv")
e = ev_all[(ev_all.sensor == "MODIS+VIIRS") & ev_all.year.between(2012, 2025)]["events"]
L("events 2012-2025: variance/mean (ddof 1) = %.1f; chi2 = (n-1) x VMR = %.0f, n = %d" % (e.var() / e.mean(), (len(e) - 1) * e.var() / e.mean(), len(e)))

# ---------------------------------------------------------------- 3. climate without 2024
cl = pd.read_csv(path("climate")).set_index("year")
area = mb["finn"].reindex(range(2012, 2026))
ev = pd.read_csv(TAB / "series_state_all_products.csv")
ev = ev[ev.sensor == "MODIS+VIIRS"].set_index("year")["events"]
area.loc[2025] = recmv[recmv.year == 2025]["AREA"].sum() / 1e6
resp = pd.DataFrame({"events": ev, "area_FINN": area, "CO2": co2}).loc[2012:2025]
exp = pd.read_csv(ROOT / "results/FINN_check/v9_analysis/expected_totals_2024_2025.csv")
exp = exp[exp.year == 2024].set_index("variable")["clim_expected_median"]
out = []
cases = {"all 2012-2025": list(range(2012, 2026)),
         "without 2024": [y for y in range(2012, 2026) if y != 2024],
         "2012-2023": list(range(2012, 2024)),
         "2024 filled (expected median)": list(range(2012, 2026))}
for case, ys in cases.items():
    for v in ("events", "area_FINN", "CO2"):
        y = resp.loc[ys, v].astype(float).copy()
        if case.startswith("2024 filled"):
            y.loc[2024] = exp[{"events": "events", "area_FINN": "area_km2", "CO2": "CO2"}[v]]
        r, p = spearmanr(y, cl.loc[ys, "precip_mm_fs"])
        out.append(dict(case=case, response=v, n=len(ys), rho=r, p=p))
        L(f"climate {case}: {v} rho = {r:.3f}, p = {p:.4f}, n = {len(ys)}")
pd.DataFrame(out).to_csv(TAB / "climate_without_2024.csv", index=False)

# ---------------------------------------------------------------- 4. FINN v1.5 / v2.5 by species, 2020
s = s20
sp = []
for spc in ("CO2", "CO", "PM25"):
    for sen in ("MODIS", "MODIS+VIIRS"):
        sp.append(dict(species=spc, finn25_sensor=sen, finn15_t=f15[spc].sum(), finn25_t=s.loc[sen, spc],
                       ratio=f15[spc].sum() / s.loc[sen, spc]))
        L(f"FINN v1.5 / v2.5 {sen}, {spc}: {sp[-1]['ratio']:.3f}")
pd.DataFrame(sp).to_csv(TAB / "finn15_v25_species_ratios_2020.csv", index=False)
L.save()
