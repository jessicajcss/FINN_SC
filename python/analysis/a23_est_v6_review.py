#!/usr/bin/env python3
"""a23 - values added to the ES&T manuscript v6 and Supporting Information v3 (review of 2026-12-07).

Each block writes one table and prints the values quoted in the manuscript (log results/logs/a23_est_v6_review.txt).
  A  counting units by FINN version: detections = distinct (DAY, FIREID), events = distinct (DAY, POLYID), per year and
     version (MODIS+VIIRS), with the coordinate check of the two identifiers -> units_by_version.csv
     (manuscript, Counting Units; SI opening note).
  B  persistent thermal anomalies by municipality: events and share of the annual CO2 (R = 1 km, a01 flag)
     -> screening_by_municipality.csv (manuscript, Counting Units; SI Section S6).
  C  CO from May to December per year and product -> co_may_dec_by_year.csv (manuscript, Interannual Variability:
     comparison with the Amazon CO of Naus et al. 2022, 2003-2018).
  D  fire-season precipitation of each mesoregion (ERA5-Land, data/external/era5land_SC_mesoregions_monthly_2012_2025.csv,
     gee/era5land_SC_mesoregions_monthly.ipynb) against the State and mesoregion totals, Spearman with Holm adjustment
     -> climate_mesoregion_correlations.csv (SI Section S19).
  E  values transcribed from the MapBiomas Fire annual report 2025 (data/external/mapbiomas_fogo_raf2025_values.csv)
     and the shares quoted in the manuscript (Interannual Variability).
  F  values already in other tables, repeated here with their source: MCD64A1 / MapBiomas (a12), largest FINN area of
     2020 (a11).
Inputs are archived in the repository; nothing is downloaded."""
import numpy as np
import pandas as pd
from scipy import stats
from _setup import ROOT, TAB, Log, load_records, mesoregion_of

L = Log("a23_est_v6_review")
EXT = ROOT / "data" / "external"


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); out = np.empty(m); run = 0.0
    for k, i in enumerate(o):
        run = max(run, (m - k) * p[i]); out[i] = min(1.0, run)
    return out


rec = load_records()
# ------------------------------------------------------------------ A. counting units by version
mv = rec[rec.sensor == "MODIS+VIIRS"]
rows = []
for (y, v), g in mv.groupby(["year", "version"]):
    det = g[["DAY", "FIREID"]].drop_duplicates()
    ev = g[["DAY", "POLYID"]].drop_duplicates()
    coords = g.groupby(["DAY", "FIREID"])[["LONGI", "LATI"]].nunique()
    multi_coord = int(((coords.LONGI > 1) | (coords.LATI > 1)).sum())
    per_poly = g.groupby(["DAY", "POLYID"]).FIREID.nunique()
    det_poly = g.groupby(["DAY", "FIREID"]).POLYID.nunique()
    rows.append(dict(year=y, version=v, records=len(g), detections=len(det), events=len(ev),
                     detections_per_event=len(det) / len(ev), fireids_with_more_than_one_coordinate=multi_coord,
                     polyids_with_more_than_one_fireid=int((per_poly > 1).sum()), max_fireids_per_polyid=int(per_poly.max()),
                     detections_in_more_than_one_polyid=int((det_poly > 1).sum()),
                     fireids_on_more_than_one_day=int((g.groupby("FIREID").DAY.nunique() > 1).sum()),
                     polyids_on_more_than_one_day=int((g.groupby("POLYID").DAY.nunique() > 1).sum()),
                     max_records_per_detection=int(g.groupby(["DAY", "FIREID"]).size().max())))
U = pd.DataFrame(rows)
EV = pd.read_csv(TAB / "events.csv.gz")
scr = EV[(EV.sensor == "MODIS+VIIRS") & (~EV.flag)].groupby(["year", "version"]).size().rename("events_screened")
U = U.merge(scr.reset_index(), on=["year", "version"], how="left")
U["detections_per_screened_event"] = U.detections / U.events_screened
U.to_csv(TAB / "units_by_version.csv", index=False)
L("A. counting units, MODIS+VIIRS records (events include the persistent thermal anomalies)")
L(U.round(3).to_string(index=False))
for v, g in U.groupby("version"):
    L(f"   {v}: detections per event {g.detections_per_event.min():.3f} to {g.detections_per_event.max():.3f} "
      f"({g.year.min()}-{g.year.max()})")
L(f"   all years: {U.detections.sum()} (DAY, FIREID) combinations, {U.fireids_with_more_than_one_coordinate.sum()} with more "
  f"than one coordinate; {U.events.sum()} (DAY, POLYID) combinations, {U.polyids_with_more_than_one_fireid.sum()} "
  f"({100 * U.polyids_with_more_than_one_fireid.sum() / U.events.sum():.1f}%) with 2 to {U.max_fireids_per_polyid.max()} FIREIDs")
L(f"   every detection in exactly one POLYID: {U.detections_in_more_than_one_polyid.sum() == 0} "
  f"({U.detections_in_more_than_one_polyid.sum()} exceptions); identifiers reused on another day of the same year: "
  f"{U.fireids_on_more_than_one_day.sum()} FIREIDs, {U.polyids_on_more_than_one_day.sum()} POLYIDs (DAY must be in both keys); "
  f"up to {U.max_records_per_detection.max()} records per detection")
L(f"   reading of the README (each FIREID a fire): {U.detections.sum()} fires instead of {U.events.sum()} events "
  f"(+{100 * (U.detections.sum() / U.events.sum() - 1):.1f}%)")
for v, g in U.groupby("version"):
    L(f"   {v}: detections per screened event (the events of Table S1) {g.detections_per_screened_event.min():.3f} to "
      f"{g.detections_per_screened_event.max():.3f}")

# ------------------------------------------------------------------ B. persistent thermal anomalies by municipality
E = pd.read_csv(TAB / "events.csv.gz")
E = E[(E.sensor == "MODIS+VIIRS") & E.year.between(2012, 2025)]
tot = E.groupby("year").CO2.sum()
F = E[E.flag].groupby(["year", "mun_event"]).agg(events=("CO2", "size"), CO2_t=("CO2", "sum")).reset_index()
F["share_of_annual_CO2_pct"] = 100 * F.CO2_t / F.year.map(tot)
F.to_csv(TAB / "screening_by_municipality.csv", index=False)
L("\nB. persistent thermal anomalies (R = 1 km) by municipality of the event")
L(F.round(3).to_string(index=False))
s = F[F.mun_event == "Siderópolis"]
L(f"   Siderópolis {s.year.min()}-{s.year.max()}: {s.share_of_annual_CO2_pct.min():.2f}% to "
  f"{s.share_of_annual_CO2_pct.max():.2f}% of the annual CO2; events {s.events.tolist()}")
f20 = F[F.year == 2020]
L(f"   2020: {f20.share_of_annual_CO2_pct.sum():.2f}% in total; " +
  "; ".join(f"{m} {p:.2f}%" for m, p in zip(f20.mun_event, f20.share_of_annual_CO2_pct)))

# ------------------------------------------------------------------ C. CO from May to December
d = pd.to_datetime(rec.year.astype(str) + "-01-01") + pd.to_timedelta(rec.DAY - 1, unit="D")
C = (rec[d.dt.month.between(5, 12).values].groupby(["sensor", "version", "year"]).CO.sum() / 1e3).rename("CO_kt_may_dec")
C = C.reset_index()
C.to_csv(TAB / "co_may_dec_by_year.csv", index=False)
m = C[(C.sensor == "MODIS") & (C.version == "v2.5") & C.year.between(2003, 2018)]
L("\nC. CO from May to December (kt), FINN v2.5 MODIS, 2003-2018 (the months and years of Naus et al. 2022)")
L(m.set_index("year").CO_kt_may_dec.round(1).to_string())
L(f"   range {m.CO_kt_may_dec.min():.1f} kt ({int(m.loc[m.CO_kt_may_dec.idxmin(), 'year'])}) to "
  f"{m.CO_kt_may_dec.max():.1f} kt ({int(m.loc[m.CO_kt_may_dec.idxmax(), 'year'])}) = "
  f"{m.CO_kt_may_dec.min() / 1e3:.2f} to {m.CO_kt_may_dec.max() / 1e3:.2f} Tg")
mvc = C[(C.sensor == "MODIS+VIIRS") & C.year.between(2012, 2018)]
L(f"   MODIS+VIIRS 2012-2018 for reference: {mvc.CO_kt_may_dec.min():.1f} to {mvc.CO_kt_may_dec.max():.1f} kt")

# ------------------------------------------------------------------ D. precipitation of each mesoregion
clim = pd.read_csv(EXT / "era5land_SC_mesoregions_monthly_2012_2025.csv")
YEARS = list(range(2012, 2026)); KEEP = [y for y in YEARS if y not in (2015, 2023)]
meso = mesoregion_of()
E["meso"] = E.mun_event.map(meso)
assert E.meso.notna().all()
MESOS = sorted(E.meso.unique())


def responses(df):
    return {"events": df[~df.flag].groupby("year").size().reindex(YEARS, fill_value=0),
            "FINN area": (df.groupby("year").area_m2.sum() / 1e6).reindex(YEARS, fill_value=0),
            "CO2": (df.groupby("year").CO2.sum() / 1e6).reindex(YEARS, fill_value=0)}


RESP = {"State": responses(E), **{k: responses(E[E.meso == k]) for k in MESOS}}
w = E[~E.flag].groupby("meso").size(); w = w / w.sum()
rows = []
for per, months in (("Jul-Nov", range(7, 12)), ("Jul-Sep", (7, 8, 9))):
    P = clim[clim.month.isin(months)].groupby(["region", "year"]).precip_mm.sum().unstack(0)
    preds = {"Santa Catarina": P["Santa Catarina"], **{k: P[k] for k in MESOS},
             "State, event-weighted": (P[MESOS] * w.reindex(MESOS).values).sum(axis=1)}
    blocks = [("State totals vs regional precipitation", "State", r, preds) for r in ("events", "FINN area", "CO2")]
    blocks += [("Mesoregion totals vs own precipitation", None, r, None) for r in ("events", "FINN area", "CO2")]
    for analysis, who, rname, pr in blocks:
        items = list(pr.items()) if pr is not None else [(k, P[k]) for k in MESOS]
        blk = []
        for reg, x in items:
            y = RESP["State" if who else reg][rname]
            a = stats.spearmanr(y.reindex(YEARS), x.reindex(YEARS)); b = stats.spearmanr(y.reindex(KEEP), x.reindex(KEEP))
            blk.append(dict(analysis=analysis, response=f"{'State' if who else reg} {rname}", precipitation=reg, period=per,
                            n=len(YEARS), rho=a[0], p=a[1], n_without_2015_2023=len(KEEP), rho_without_2015_2023=b[0],
                            p_without_2015_2023=b[1]))
        for b_, p1, p2 in zip(blk, holm([b_["p"] for b_ in blk]), holm([b_["p_without_2015_2023"] for b_ in blk])):
            b_["p_holm"], b_["p_holm_without_2015_2023"] = p1, p2
        rows += blk
R = pd.DataFrame(rows)
R.to_csv(TAB / "climate_mesoregion_correlations.csv", index=False)
chk = pd.read_csv(TAB / "climate_serrana_correlations.csv")
L("\nD. fire-season precipitation of each mesoregion (ERA5-Land) and the annual totals; Holm within each response "
  "and period across the regions compared")
for reg in ("Santa Catarina", "Serrana"):
    old = chk[(chk.response == "State events") & (chk.climate == reg) & (chk.period == "Jul-Nov") &
              (chk.predictor == "precip_mm")].rho.iloc[0]
    new = R[(R.response == "State events") & (R.precipitation == reg) & (R.period == "Jul-Nov")].rho.iloc[0]
    L(f"   check against Table S19, State events vs {reg} July-November precipitation: {old:.3f} (archived) / {new:.3f}")
arch = pd.read_csv(EXT / "era5land_SC_serrana_monthly_2012_2025.csv").merge(clim, on=["region", "year", "month"])
L(f"   monthly precipitation of the State and Serrana against the archived file: max |difference| "
  f"{(arch.precip_mm_x - arch.precip_mm_y).abs().max():.2f} mm; temperature {(arch.Tc_x - arch.Tc_y).abs().max():.4f} degC")
L(R[["analysis", "response", "precipitation", "period", "rho", "p", "p_holm", "rho_without_2015_2023",
     "p_holm_without_2015_2023"]].round(3).to_string(index=False))

# ------------------------------------------------------------------ E. MapBiomas Fire annual report 2025
V = pd.read_csv(EXT / "mapbiomas_fogo_raf2025_values.csv")
g = lambda k: float(V.loc[V.item == k, "value"].iloc[0])
L("\nE. MapBiomas Fire, Collection 5 (RAF 2025, ref. 49), values transcribed in data/external/mapbiomas_fogo_raf2025_values.csv")
L(f"   Santa Catarina 2025: {g('SC_burned_2025_ha'):,.0f} ha = {g('SC_burned_2025_ha') / 100:.0f} km2; "
  f"{100 * g('SC_burned_2025_ha') / g('AF_burned_2025_ha'):.1f}% of the Atlantic Forest; "
  f"{100 * g('SC_burned_2025_ha') / g('BR_burned_2025_ha'):.2f}% of Brazil; rank {g('SC_rank_2025'):.0f} of 27; "
  f"{100 * (g('SC_burned_2025_ha') / g('SC_mean_1985_2025_ha') - 1):.0f}% against the 1985-2025 mean")
L(f"   2020 -> 2023: Atlantic Forest {100 * (g('AF_burned_2023_ha') / g('AF_burned_2020_ha') - 1):.1f}%; Brazil "
  f"{100 * (g('BR_burned_2023_ha') / g('BR_burned_2020_ha') - 1):.1f}%; Atlantic Forest 2024 {g('AF_burned_2024_ha'):,.0f} ha "
  f"(largest of 1985-2025: {g('AF_burned_2024_ha') >= g('AF_max_other_year_1985_2025_ha')})")

# ------------------------------------------------------------------ F. values from other tables
S = pd.read_csv(TAB / "mcd64a1_comparison_summary.csv").set_index("metric").value
L(f"\nF. MCD64A1 / MapBiomas area: {100 * S['mcd_over_mb_min']:.0f}% to {100 * S['mcd_over_mb_max']:.0f}% per year; "
  f"Pearson r {S['state_pearson_mcd_mb']:.2f} (a12_gee_review_outputs.py)")
A20 = pd.read_csv(TAB / "max_area_2020.csv").iloc[0]
L(f"   largest FINN area of 2020: {A20.municipality} {A20.finn_area_km2:.0f} km2 ({A20.share_pct:.1f}%)")
L.save()
