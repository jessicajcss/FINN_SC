#!/usr/bin/env python3
"""a32 - checks asked by the pre-submission review of 23 Dec 2026 (ES&T manuscript and Supporting Information).

Every block reads tables and records that the earlier scripts wrote and changes none of them.

A. Model version by year. CO2 of FINN v1.5 over FINN v2.5 with MODIS detections in each year of 2012-2020, as the
   product of three factors: original detections of v1.5 per detection of v2.5, CO2 per original detection of v1.5
   over CO2 per detection of v2.5, and the multiplier of the next-day continuations (all records over originals).
   Also the ratio to FINN v2.5 with MODIS and VIIRS detections and the span of the annual CO2 of each series.
B. Joining the detection sources. With the ten years of FINN v2.5 in both sources (2012-2021): the year-to-year
   changes of each series, the change that a series joined at each of the nine possible dates would show (MODIS in
   year t, MODIS+VIIRS in t + 1), the same after multiplying the MODIS value by 1.25 (the global increase of
   Wiedinmyer et al. 2023), and how far 1.25 x MODIS falls below the MODIS+VIIRS value of the same year.
C. Exact p values of the Spearman coefficients of the annual series. The coefficients of a06, a11, a12, a23, a26
   and a31 have 10 to 14 years and no ties; scipy gives their p values with a t approximation. Here each p comes
   from the exact permutation distribution of rho (finn_sc.stats.spearman_exact_p), and the Holm adjustment is
   repeated in the same families. The families are checked first: the Holm adjustment of the approximate p values
   must give back the adjusted values of the source tables. Coefficients of the annual burned-area series
   (FINN, MapBiomas Fire, MCD64A1) are recomputed from the state tables; those of the annual totals of GFAS and
   FINN come from the summary of a25, and those of the area implied by the GFAS dry matter are recomputed from the
   table of a26.
D. Climate and response in the same months. July-November precipitation against the CO2 of July-November and
   against the CO2 of the other months of the same year.
E. Recurrence within Serrana. Selection ratio of the grassland-dominated 2 km cells among the cells with events in
   at least 7 of the 14 years, in the state and within the Serrana mesoregion, with the spatial block bootstrap of
   a14 (20 km blocks, 999 replicates) and with 10 km and 40 km blocks; the same ratio with thresholds of 6 and 8
   years.
F. GFAS on a common period, and the check of the two-day rule of FINN v1.5 in the 2020 records.

Outputs (results/tables): finn15_v25_ratio_by_year.csv, splice_date_test.csv, spearman_exact_p.csv,
spearman_exact_p_family_of_15.csv, climate_matched_season.csv, recurrence_within_serrana.csv;
log results/logs/a32_presubmission_checks.txt
Usage: python a32_presubmission_checks.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from _setup import CFG, TAB, ROOT, Log, load_records, path  # noqa: E402
from finn_sc.stats import holm, spearman_exact_p  # noqa: E402

L = Log("a32_presubmission_checks")
SEED = 20261223
y0, y1 = CFG["analysis"]["series_years"]

# ------------------------------------------------------------------ A. model version by year
L("A. FINN v1.5 over FINN v2.5 (MODIS detections in both), CO2, 2012-2020")
C = pd.read_csv(TAB / "finn15_2002_2020_correction.csv").set_index("year")
rec = pd.read_csv(path("records"))
rec = rec[rec.version.isin(["v2.5", "v2.5.1"])]
mod = rec[(rec.sensor == "MODIS") & rec.year.between(2012, 2020)]
mv = rec[rec.sensor == "MODIS+VIIRS"]
det25 = mod.drop_duplicates(["year", "DAY", "FIREID"]).groupby("year").size()
co2_25 = mod.groupby("year").CO2.sum()
co2_mv = mv.groupby("year").CO2.sum()
orig = (C.records - C.continuations).loc[2012:2020]
A = pd.DataFrame({
    "v15_records": C.records.loc[2012:2020], "v15_originals": orig, "v25_modis_detections": det25,
    "CO2_v15_all_t": C.CO2_all_t.loc[2012:2020], "CO2_v15_originals_t": C.CO2_original_t.loc[2012:2020],
    "CO2_v25_modis_t": co2_25, "CO2_v25_modis_viirs_t": co2_mv.loc[2012:2020]})
A["ratio_all_over_v25_modis"] = A.CO2_v15_all_t / A.CO2_v25_modis_t
A["ratio_originals_over_v25_modis"] = A.CO2_v15_originals_t / A.CO2_v25_modis_t
A["ratio_all_over_v25_modis_viirs"] = A.CO2_v15_all_t / A.CO2_v25_modis_viirs_t
A["factor_detections"] = A.v15_originals / A.v25_modis_detections
A["factor_CO2_per_detection"] = (A.CO2_v15_originals_t / A.v15_originals) / (A.CO2_v25_modis_t / A.v25_modis_detections)
A["factor_continuations"] = A.CO2_v15_all_t / A.CO2_v15_originals_t
A["continuation_share_pct"] = 100 * (1 - A.CO2_v15_originals_t / A.CO2_v15_all_t)
assert np.allclose(A.factor_detections * A.factor_CO2_per_detection * A.factor_continuations, A.ratio_all_over_v25_modis)
assert np.allclose(A.ratio_all_over_v25_modis, C.CO2_all_over_finn25_modis.loc[2012:2020])
A.index.name = "year"
A.to_csv(TAB / "finn15_v25_ratio_by_year.csv")
L(A[["ratio_all_over_v25_modis", "ratio_originals_over_v25_modis", "ratio_all_over_v25_modis_viirs", "factor_detections",
     "factor_CO2_per_detection", "factor_continuations", "continuation_share_pct"]].round(3).to_string())
r = A.ratio_all_over_v25_modis
L("   all records over v2.5 MODIS: %.2f to %.2f, median %.2f; 2020 = %.3f, rank %d of 9 from the top; highest %d (%.3f)"
  % (r.min(), r.max(), r.median(), r[2020], int((r > r[2020]).sum()) + 1, r.idxmax(), r.max()))
L("   originals only: %.2f to %.2f, median %.2f | over v2.5 MODIS+VIIRS: %.2f to %.2f, median %.2f"
  % (A.ratio_originals_over_v25_modis.min(), A.ratio_originals_over_v25_modis.max(), A.ratio_originals_over_v25_modis.median(),
     A.ratio_all_over_v25_modis_viirs.min(), A.ratio_all_over_v25_modis_viirs.max(), A.ratio_all_over_v25_modis_viirs.median()))
for lab, yy in (("2012-2015", slice(2012, 2015)), ("2016-2020", slice(2016, 2020))):
    g = A.loc[yy]
    L("   %s: detections %.2f to %.2f | CO2 per detection %.2f to %.2f | continuations %.2f to %.2f | total %.2f to %.2f"
      % (lab, g.factor_detections.min(), g.factor_detections.max(), g.factor_CO2_per_detection.min(), g.factor_CO2_per_detection.max(),
         g.factor_continuations.min(), g.factor_continuations.max(), g.ratio_all_over_v25_modis.min(), g.ratio_all_over_v25_modis.max()))
L("   2015 to 2016: v1.5 CO2 x %.2f, v2.5 MODIS CO2 x %.2f" % (A.CO2_v15_all_t[2016] / A.CO2_v15_all_t[2015], co2_25[2016] / co2_25[2015]))
span_mv = co2_mv.loc[y0:y1].max() / co2_mv.loc[y0:y1].min()
span_mod = co2_25.max() / co2_25.min()
L("   span of the annual CO2 (largest over smallest): MODIS+VIIRS %d-%d %.3f; FINN v2.5 MODIS 2012-2020 %.3f" % (y0, y1, span_mv, span_mod))
L("   years with the version ratio above the MODIS+VIIRS span: %s" % list(r.index[r > span_mv]))
sd_ln = float(np.log(co2_mv.loc[2012:2021]).std(ddof=1))      # 2012-2021, one model version, as in a26 (Table S30a)
for lab, col in (("MODIS in both", "ratio_all_over_v25_modis"), ("against MODIS+VIIRS", "ratio_all_over_v25_modis_viirs")):
    a_ = np.abs(np.log(A[col]))
    L("   |ln ratio|, %s: median %.2f (%.2f to %.2f); median in units of the SD of ln CO2 (%.3f): %.1f; 2020: %.2f"
      % (lab, a_.median(), a_.min(), a_.max(), sd_ln, a_.median() / sd_ln, a_[2020]))
FL = pd.read_csv(TAB / "finn15_v25_2020_match_flow.csv").set_index("radius_km")
f2 = FL.loc[2.0]
L("   2020 match at 2 km: v2.5 with a v1.5 original %d of %d (%.1f%%); v1.5 originals with a v2.5 detection %d of %d (%.1f%%); "
  "reciprocal pairs %d (%.1f%% and %.1f%%); at 0.5 km %d"
  % (f2.v25_with_v15, f2.v25_detections, 100 * f2.v25_with_v15 / f2.v25_detections, f2.v15_with_v25, f2.v15_originals,
     100 * f2.v15_with_v25 / f2.v15_originals, f2.reciprocal_pairs, 100 * f2.reciprocal_pairs / f2.v15_originals,
     100 * f2.reciprocal_pairs / f2.v25_detections, FL.loc[0.5].reciprocal_pairs))

# ------------------------------------------------------------------ B. joining the detection sources
L("\nB. Joining MODIS and MODIS+VIIRS (FINN v2.5, 2012-2021)")
S = pd.read_csv(TAB / "series_state_all_products.csv")
S = S[S.version == "v2.5"].pivot(index="year", columns="sensor", values="CO2").loc[2012:2021]
M, V = S["MODIS"], S["MODIS+VIIRS"]
inc = V / M
L("   MODIS+VIIRS over MODIS in the same year: %.3f to %.3f, median %.3f; Spearman rho of the two series %.3f"
  % (inc.min(), inc.max(), inc.median(), stats.spearmanr(M, V)[0]))
rows = []
for t in range(2012, 2021):
    rows.append(dict(year_from=t, year_to=t + 1, change_modis_pct=100 * (M[t + 1] / M[t] - 1),
                     change_modis_viirs_pct=100 * (V[t + 1] / V[t] - 1),
                     change_joined_pct=100 * (V[t + 1] / M[t] - 1),
                     change_joined_scaled_pct=100 * (V[t + 1] / (1.25 * M[t]) - 1)))
B = pd.DataFrame(rows)
B["same_sign_two_series"] = np.sign(B.change_modis_pct) == np.sign(B.change_modis_viirs_pct)
B["joined_reverses"] = np.sign(B.change_joined_pct) != np.sign(B.change_modis_viirs_pct)
B["joined_scaled_reverses"] = np.sign(B.change_joined_scaled_pct) != np.sign(B.change_modis_viirs_pct)
B.to_csv(TAB / "splice_date_test.csv", index=False)
L(B.round(1).to_string(index=False))
under = 100 * (1 - 1.25 * M / V)
L("   same sign in the two series: %d of 9 | reversed by the join: %d of 9 | reversed with 1.25 x MODIS: %d of 9 (changes ending in %s)"
  % (B.same_sign_two_series.sum(), B.joined_reverses.sum(), B.joined_scaled_reverses.sum(),
     list(B.year_to[B.joined_scaled_reverses])))
L("   1.25 x MODIS below the MODIS+VIIRS value of the same year by %.1f%% to %.1f%% (2012-2021)" % (under.min(), under.max()))

# ------------------------------------------------------------------ C. exact p values
L("\nC. Exact p values of the Spearman coefficients of the annual series")
out = []


def add(source, key, quantity, n, rho, p_approx, family=None):
    out.append(dict(source=source, key=key, quantity=quantity, n=int(n), rho=float(rho), p_approx=float(p_approx),
                    p_exact=spearman_exact_p(rho, int(n)), family=family))


def check_family(d, pcol, hcol, by, label):
    """the Holm adjustment of the approximate p values in these families gives back the stored adjusted values"""
    again = d.groupby(by, sort=False)[pcol].transform(lambda s: holm(s.values))
    assert np.allclose(again, d[hcol], rtol=1e-9, atol=1e-12), label
    return d.groupby(by, sort=False).ngroup()


T = pd.read_csv(TAB / "climate_correlations.csv")
fam = check_family(T, "p", "p_holm", ["resposta"], "a06")
for (i, r_), f in zip(T.iterrows(), fam):
    k = "%s | %s" % (r_.resposta, r_.preditor)
    add("climate_correlations.csv", k, "levels", r_.n, r_.rho, r_.p, "a06:%d" % f)
    add("climate_correlations.csv", k, "first differences", r_.n - 1, r_.rho_dif, r_.p_dif)

T = pd.read_csv(TAB / "climate_correlations_sensitivity.csv")
fam = check_family(T, "p", "p_holm", ["excluded", "resposta"], "a11 sensitivity")
for (i, r_), f in zip(T.iterrows(), fam):
    add("climate_correlations_sensitivity.csv", "%s | %s | %s" % (r_.excluded, r_.resposta, r_.preditor), "levels", r_.n, r_.rho, r_.p, "sens:%d" % f)

T = pd.read_csv(TAB / "climate_serrana_correlations.csv")
fam = check_family(T, "p", "p_holm", ["response", "climate", "period"], "a12")
fam2 = check_family(T, "p_without_2015_2023", "p_holm_without_2015_2023", ["response", "climate", "period"], "a12 without")
for (i, r_), f in zip(T.iterrows(), fam):
    k = "%s | %s | %s | %s" % (r_.response, r_.climate, r_.period, r_.predictor)
    add("climate_serrana_correlations.csv", k, "all years", r_.n, r_.rho, r_.p, "ser:%d" % f)
    add("climate_serrana_correlations.csv", k, "without 2015 and 2023", r_.n_without_2015_2023, r_.rho_without_2015_2023,
        r_.p_without_2015_2023, "serw:%d" % f)

T = pd.read_csv(TAB / "climate_mesoregion_correlations.csv")
T["kind"] = T.response.str.replace(r"^.* (events|FINN area|CO2)$", r"\1", regex=True)
fam = check_family(T, "p", "p_holm", ["analysis", "kind", "period"], "a23")
check_family(T, "p_without_2015_2023", "p_holm_without_2015_2023", ["analysis", "kind", "period"], "a23 without")
for (i, r_), f in zip(T.iterrows(), fam):
    k = "%s | %s | %s | %s" % (r_.analysis, r_.response, r_.precipitation, r_.period)
    add("climate_mesoregion_correlations.csv", k, "all years", r_.n, r_.rho, r_.p, "meso:%d" % f)
    add("climate_mesoregion_correlations.csv", k, "without 2015 and 2023", r_.n_without_2015_2023, r_.rho_without_2015_2023,
        r_.p_without_2015_2023, "mesow:%d" % f)

T = pd.read_csv(TAB / "climate_without_2024.csv")
for i, r_ in T.iterrows():
    add("climate_without_2024.csv", "%s | %s" % (r_.case, r_.response), "levels", r_.n, r_.rho, r_.p)

T = pd.read_csv(TAB / "climate_per_event_spearman.csv")
for i, r_ in T.iterrows():
    add("climate_per_event_spearman.csv", "%s | %s" % (r_.response, r_.predictor), "levels", r_.n, r_.rho, r_.p)

T = pd.read_csv(TAB / "climate_version_robustness.csv")
for i, r_ in T[T.test.str.startswith("Spearman")].iterrows():
    add("climate_version_robustness.csv", "%s | %s | %s" % (r_.response, r_.predictor, r_.test), "levels", r_.n, r_.rho, r_.p)

T = pd.read_csv(TAB / "viirs_increment_independent.csv")
for i, r_ in T.iterrows():
    add("viirs_increment_independent.csv", "%s | %s | %s" % (r_.years, r_.x, r_.y), "levels", r_.n, r_.rho, r_.p)

T = pd.read_csv(TAB / "climate_correlations_roni.csv")
for i, r_ in T.iterrows():
    k = "%s | %s" % (r_.resposta, r_.preditor)
    add("climate_correlations_roni.csv", k, "levels", r_.n, r_.rho, r_.p)
    add("climate_correlations_roni.csv", k, "first differences", r_.n - 1, r_.rho_dif, r_.p_dif)
    add("climate_correlations_roni.csv", k, "without 2015 and 2023", r_.n_sem_2015_2023, r_.rho_sem_2015_2023, r_.p_sem_2015_2023)

# annual burned-area series (a05 and a12 report these coefficients in their logs)
mc = pd.read_csv(TAB / "mcd64a1_comparison_state.csv").set_index("year")
for lab, x_, y_ in (("FINN area | MapBiomas Fire area, 2012-2024", mc.finn_km2, mc.mb_km2),
                    ("FINN area | MapBiomas Fire area, 2013-2024", mc.finn_km2.loc[2013:], mc.mb_km2.loc[2013:]),
                    ("MCD64A1 area | MapBiomas Fire area, 2012-2024", mc.mcd_km2, mc.mb_km2),
                    ("MCD64A1 area | FINN area, 2012-2024", mc.mcd_km2, mc.finn_km2)):
    rr = stats.spearmanr(x_, y_)
    add("mcd64a1_comparison_state.csv", lab, "levels", len(x_), rr[0], rr[1])
# annual totals of GFAS and FINN (a25) and the area that the GFAS dry matter implies (a26)
T = pd.read_csv(TAB / "gfas_vs_finn_summary.csv")
for i, r_ in T.iterrows():
    add("gfas_vs_finn_summary.csv", "%s | %s | %s | %s" % (r_.species, r_.finn, r_.scope, r_.years), "annual totals",
        r_.n_years, r_.spearman_annual, r_.spearman_annual_p)
ga = pd.read_csv(TAB / "gfas_implied_area.csv").set_index("year")
for s_ in ("MV", "MODIS"):
    rr = stats.spearmanr(ga["area_gfas_%s_km2" % s_], ga.mb_km2)
    add("gfas_implied_area.csv", "area implied by the GFAS dry matter (%s) | MapBiomas Fire area, 2012-2023" % s_, "levels",
        len(ga), rr[0], rr[1])
E = pd.DataFrame(out)
E["holm_approx"] = np.nan; E["holm_exact"] = np.nan
for f, g in E[E.family.notna()].groupby("family", sort=False):
    E.loc[g.index, "holm_approx"] = holm(g.p_approx.values)
    E.loc[g.index, "holm_exact"] = holm(g.p_exact.values)
# the RONI in place of the ONI among the five predictors of a06 (column p_holm_5 of a31)
R6 = E[(E.source == "climate_correlations.csv") & (E.quantity == "levels")]
RN = pd.read_csv(TAB / "climate_correlations_roni.csv")
for i, r_ in RN.iterrows():
    resp = r_.resposta
    others = R6[R6.key.str.startswith(resp + " | ") & ~R6.key.str.endswith("ONI_fs")]
    me = E[(E.source == "climate_correlations_roni.csv") & (E.key == "%s | %s" % (resp, r_.preditor)) & (E.quantity == "levels")]
    assert len(others) == 4 and len(me) == 1
    ha = holm(np.r_[others.p_approx.values, me.p_approx.values])[-1]
    assert abs(ha - r_.p_holm_5) < 1e-9, (resp, r_.preditor)
    E.loc[me.index, "holm_approx"] = ha
    E.loc[me.index, "holm_exact"] = holm(np.r_[others.p_exact.values, me.p_exact.values])[-1]
E.drop(columns="family").to_csv(TAB / "spearman_exact_p.csv", index=False)
# the three FINN responses taken as one family of 15 tests (five predictors each); they are not independent,
# because FINN derives area and emissions from the same detections, so the adjustment per response is the one reported
F15 = E[(E.source == "climate_correlations.csv") & (E.quantity == "levels") & ~E.key.str.startswith("area_MapBiomas")].copy()
assert len(F15) == 15
F15["holm_exact_15"] = holm(F15.p_exact.values)
F15["holm_approx_15"] = holm(F15.p_approx.values)
F15[["key", "n", "rho", "p_approx", "p_exact", "holm_approx", "holm_exact", "holm_approx_15", "holm_exact_15"]].to_csv(
    TAB / "spearman_exact_p_family_of_15.csv", index=False)
L("   %d coefficients in %d tables; none with ties; p exact over p approximate: %.2f to %.2f (median %.2f)"
  % (len(E), E.source.nunique(), (E.p_exact / E.p_approx).min(), (E.p_exact / E.p_approx).max(), (E.p_exact / E.p_approx).median()))


L("   one family of 15 tests (events, FINN area, CO2 x five predictors), exact Holm p of precipitation: %s"
  % ", ".join("%s %.4f" % (k.split(" | ")[0], v) for k, v in zip(F15.key, F15.holm_exact_15) if k.endswith("precip_mm_fs")))


def show(mask, cols=("key", "quantity", "n", "rho", "p_approx", "p_exact", "holm_approx", "holm_exact")):
    L(E.loc[mask, list(cols)].round(4).to_string(index=False))


L("   state, five predictors per response (a06):")
show((E.source == "climate_correlations.csv") & (E.quantity == "levels"))
L("   state, first differences:")
show((E.source == "climate_correlations.csv") & (E.quantity == "first differences") & E.key.str.contains("precip"),
     ("key", "n", "rho", "p_approx", "p_exact"))
m = (E.source == "climate_mesoregion_correlations.csv") & E.key.str.startswith("Mesoregion") & (E.quantity == "all years")
L("   mesoregion totals against their own precipitation, six mesoregions per response and period: adjusted p below 0.05")
L("      approximate: %d (Jul-Nov) and %d (Jul-Sep); exact: %d and %d"
  % (((E.holm_approx < 0.05) & m & E.key.str.endswith("Jul-Nov")).sum(), ((E.holm_approx < 0.05) & m & E.key.str.endswith("Jul-Sep")).sum(),
     ((E.holm_exact < 0.05) & m & E.key.str.endswith("Jul-Nov")).sum(), ((E.holm_exact < 0.05) & m & E.key.str.endswith("Jul-Sep")).sum()))
show(m & ((E.holm_approx < 0.05) | (E.holm_exact < 0.05)))
mw = (E.source == "climate_mesoregion_correlations.csv") & E.key.str.startswith("Mesoregion") & (E.quantity == "without 2015 and 2023")
L("      without 2015 and 2023: smallest adjusted exact p %.3f" % E.loc[mw, "holm_exact"].min())
ms_ = (E.source == "climate_mesoregion_correlations.csv") & E.key.str.startswith("State") & (E.quantity == "all years")
L("   state totals against the precipitation of each region (eight series per response and period): adjusted exact p below 0.05: %d of %d"
  % ((E.loc[ms_, "holm_exact"] < 0.05).sum(), ms_.sum()))
show(ms_ & (E.holm_approx < 0.05))
L("   annual burned-area series:")
show(E.source == "mcd64a1_comparison_state.csv", ("key", "n", "rho", "p_approx", "p_exact"))
L("   VIIRS increase against measures of fire activity (a11):")
show(E.source == "viirs_increment_independent.csv", ("key", "n", "rho", "p_approx", "p_exact"))
L("   without 2024 (a26), per event (a12) and within the FINN v2.5 years (a23):")
show(E.source.isin(["climate_without_2024.csv", "climate_per_event_spearman.csv", "climate_version_robustness.csv"]),
     ("source", "key", "n", "rho", "p_approx", "p_exact"))
L("   RONI (a31):")
show(E.source == "climate_correlations_roni.csv", ("key", "quantity", "n", "rho", "p_approx", "p_exact", "holm_exact"))

# ------------------------------------------------------------------ D. climate and response in the same months
L("\nD. July-November precipitation against the CO2 of the same months and of the other months (MODIS+VIIRS records)")
X = pd.read_csv(path("climate")).set_index("year").loc[y0:y1]
r_mv = rec[(rec.sensor == "MODIS+VIIRS") & rec.year.between(y0, y1)].copy()
r_mv["month"] = (pd.to_datetime(r_mv.year.astype(str) + "-01-01") + pd.to_timedelta(r_mv.DAY - 1, unit="D")).dt.month
ann = r_mv.groupby("year").CO2.sum()
fs = r_mv[r_mv.month.between(7, 11)].groupby("year").CO2.sum()
rest = ann - fs
share = 100 * fs / ann
rows = []
for lab, yy in (("2012-2025", list(range(2012, 2026))), ("2012-2023", list(range(2012, 2024))), ("2012-2021 (FINN v2.5)", list(range(2012, 2022)))):
    for name, y_ in (("annual CO2", ann), ("CO2 of July-November", fs), ("CO2 of the other months", rest)):
        rho = stats.spearmanr(X.precip_mm_fs.loc[yy], y_.loc[yy])
        rows.append(dict(years=lab, response=name, n=len(yy), rho=rho[0], p_approx=rho[1], p_exact=spearman_exact_p(rho[0], len(yy)),
                         season_share_median_pct=share.loc[yy].median(), season_share_min_pct=share.loc[yy].min(),
                         season_share_max_pct=share.loc[yy].max()))
D = pd.DataFrame(rows)
D.to_csv(TAB / "climate_matched_season.csv", index=False)
L(D.round(4).to_string(index=False))
L("   share of the annual CO2 in July-November: median %.1f%%, %.1f%% (%d) to %.1f%% (%d)"
  % (share.median(), share.min(), share.idxmin(), share.max(), share.idxmax()))

# ------------------------------------------------------------------ E. recurrence within Serrana
L("\nE. Grassland recurrence in the state and within Serrana (2 km cells of a13)")
G = pd.read_csv(TAB / "recurrence_grid_2km.csv")


def ratio(d, thr, col="R"):
    g = d.dominant.values == "grassland"; h = d[col].values >= thr
    return dict(cells=len(d), grassland_cells=int(g.sum()), cells_at_threshold=int(h.sum()), grassland_at_threshold=int((g & h).sum()),
                grassland_rate_pct=100 * (g & h).sum() / g.sum(), all_rate_pct=100 * h.sum() / len(d),
                selection_ratio=((g & h).sum() / h.sum()) / (g.sum() / len(d)))


def boot(d, thr, size, n=999):
    rng = np.random.default_rng(SEED)
    blk = (np.floor(d.x_c / size).astype(int).astype(str) + "_" + np.floor(d.y_c / size).astype(int).astype(str)).values
    blocks = pd.unique(blk); idx = {b: np.nonzero(blk == b)[0] for b in blocks}
    g = d.dominant.values == "grassland"; h = d.R.values >= thr
    v = []
    for _ in range(n):
        ii = np.concatenate([idx[b] for b in rng.choice(blocks, size=len(blocks), replace=True)])
        pc = g[ii].mean(); ph = g[ii][h[ii]].mean() if h[ii].any() else np.nan
        v.append(ph / pc if pc > 0 else np.nan)
    return np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5), len(blocks)


SE = G[G.mesorregiao == "Serrana"].reset_index(drop=True)
rows = []
for dom, d in (("Santa Catarina", G), ("Serrana", SE)):
    for thr in (6, 7, 8):
        row = dict(domain=dom, threshold_years=thr, of_years=14, **ratio(d, thr))
        for size in (10000, 20000, 40000):
            lo, hi, nb = boot(d, thr, size)
            row["lo95_%dkm" % (size // 1000)] = lo; row["hi95_%dkm" % (size // 1000)] = hi; row["blocks_%dkm" % (size // 1000)] = nb
        rows.append(row)
Ef = pd.DataFrame(rows)
Ef.to_csv(TAB / "recurrence_within_serrana.csv", index=False)
L(Ef.round(2).to_string(index=False))
L("   grassland-dominated cells by mesoregion: %s" % G[G.dominant == "grassland"].mesorregiao.value_counts().to_dict())
L("   cells with events in at least 7 years by mesoregion: %s" % G[G.R >= 7].mesorregiao.value_counts().to_dict())

# ------------------------------------------------------------------ F. GFAS on a common period; two-day rule
L("\nF. GFAS on a common period and the two-day rule of FINN v1.5")
GA = pd.read_csv(TAB / "gfas_vs_finn_annual.csv").set_index("year")
a, b = GA.ratio_FINN_MV_over_GFAS_State_CO2, GA.ratio_FINN_MODIS_over_GFAS_State_CO2
L("   FINN MODIS+VIIRS over GFAS, CO2, median of the annual ratios: 2012-2025 %.3f (%.2f to %.2f); 2012-2023 %.3f (%.2f to %.2f)"
  % (a.loc[2012:2025].median(), a.loc[2012:2025].min(), a.loc[2012:2025].max(), a.loc[2012:2023].median(), a.loc[2012:2023].min(), a.loc[2012:2023].max()))
L("   FINN MODIS over GFAS, CO2, 2012-2023: %.3f (%.2f to %.2f)" % (b.loc[2012:2023].median(), b.loc[2012:2023].min(), b.loc[2012:2023].max()))
v = pd.read_csv(ROOT / "data/external/finn15_SC_records_2002_2020.csv")
y = v[v.year == 2020].copy()
y["k"] = y.LONGI.round(4).astype(str) + "_" + y.LATI.round(4).astype(str)
dup = int(y.duplicated(["k", "DAY"], keep=False).sum())
prev = y[["k", "DAY", "CO2"]].rename(columns={"CO2": "CO2_prev"}); prev["DAY"] += 1
m_ = y.merge(prev, on=["k", "DAY"], how="left"); q_ = m_.CO2 / m_.CO2_prev
L("   2020: %d records; %d repeat the coordinates of a record of the previous day; ratio to that record between 0.45 and 0.55 in %d, "
  "equal to 0.5 within 1e-6 in %d; other ratios %d; day and coordinate pairs repeated: %d"
  % (len(y), q_.notna().sum(), q_.between(0.45, 0.55).sum(), (abs(q_ - 0.5) < 1e-6).sum(), (q_.notna() & ~q_.between(0.45, 0.55)).sum(), dup))
m25 = rec[(rec.sensor == "MODIS") & (rec.year == 2020)]
L("   days of 2020 with records: v1.5 %d to %d; v2.5 MODIS %d to %d; records on day 366: v1.5 %d, v2.5 MODIS %d"
  % (y.DAY.min(), y.DAY.max(), m25.DAY.min(), m25.DAY.max(), (y.DAY == 366).sum(), (m25.DAY == 366).sum()))
CR = pd.read_csv(TAB / "finn15_2020_continuation_rule.csv")
L("   two-day rule (a19), columns: %s" % list(CR.columns))
L(CR.to_string(index=False))
L.save()
