"""Values added to the ES&T manuscript v6 and Supporting Information v3 (2026-12-07): python/analysis/a23_est_v6_review.py."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "results" / "tables"


def r(x, k):
    return round(float(x), k)


def test_units_by_version():
    U = pd.read_csv(TAB / "units_by_version.csv")
    assert U.detections.sum() == 96536 and U.events.sum() == 83512
    assert U.fireids_with_more_than_one_coordinate.sum() == 0
    assert U.polyids_with_more_than_one_fireid.sum() == 9287 and U.max_fireids_per_polyid.max() == 17
    assert U.detections_in_more_than_one_polyid.sum() == 0                     # record < detection < event
    assert [U.fireids_on_more_than_one_day.sum(), U.polyids_on_more_than_one_day.sum()] == [385, 320]
    assert r(100 * (U.detections.sum() / U.events.sum() - 1), 1) == 15.6           # README reading
    v25, v251 = U[U.version == "v2.5"], U[U.version == "v2.5.1"]
    assert [r(v25.detections_per_event.min(), 2), r(v25.detections_per_event.max(), 2)] == [1.16, 1.21]
    assert [r(v251.detections_per_event.min(), 2), r(v251.detections_per_event.max(), 2)] == [1.06, 1.06]


def test_screening_by_municipality():
    F = pd.read_csv(TAB / "screening_by_municipality.csv")
    s = F[F.mun_event == "Siderópolis"].sort_values("year")
    assert s.year.tolist() == [2021, 2022, 2023, 2024, 2025] and s.events.tolist() == [28, 21, 20, 41, 39]
    assert [r(s.share_of_annual_CO2_pct.min(), 2), r(s.share_of_annual_CO2_pct.max(), 2)] == [0.05, 0.11]
    f = F[F.year == 2020].set_index("mun_event").share_of_annual_CO2_pct
    assert r(f.sum(), 1) == 2.5
    assert [r(f["Ponte Alta do Norte"], 2), r(f["Timbó Grande"], 2), r(f["Campo Belo do Sul"], 2)] == [1.97, 0.35, 0.18]


def test_co_may_dec():
    C = pd.read_csv(TAB / "co_may_dec_by_year.csv")
    m = C[(C.sensor == "MODIS") & (C.version == "v2.5") & C.year.between(2003, 2018)]
    assert len(m) == 16
    assert [r(m.CO_kt_may_dec.min() / 1e3, 2), r(m.CO_kt_may_dec.max() / 1e3, 2)] == [0.08, 0.62]


def test_climate_mesoregions():
    R = pd.read_csv(TAB / "climate_mesoregion_correlations.csv")
    assert len(R) == 84
    s = R[(R.response == "State events") & (R.period == "Jul-Nov")].set_index("precipitation").rho
    assert [r(s["Santa Catarina"], 2), r(s["Serrana"], 2)] == [-0.68, -0.63]     # Table S19
    o = R[(R.analysis == "Mesoregion totals vs own precipitation") & (R.period == "Jul-Nov") &
          (R.response == "Norte Catarinense events")].iloc[0]
    assert r(o.rho, 2) == -0.79 and o.p_holm < 0.01


def test_raf2025_and_other_tables():
    V = pd.read_csv(ROOT / "data" / "external" / "mapbiomas_fogo_raf2025_values.csv").set_index("item").value
    assert r(100 * V["SC_burned_2025_ha"] / V["AF_burned_2025_ha"], 1) == 7.4
    assert r(100 * V["SC_burned_2025_ha"] / V["BR_burned_2025_ha"], 2) == 0.13
    assert r(100 * (V["AF_burned_2023_ha"] / V["AF_burned_2020_ha"] - 1), 0) == -28
    assert r(100 * (V["BR_burned_2023_ha"] / V["BR_burned_2020_ha"] - 1), 0) == -22
    S = pd.read_csv(TAB / "mcd64a1_comparison_summary.csv").set_index("metric").value
    assert [r(100 * S["mcd_over_mb_min"], 0), r(100 * S["mcd_over_mb_max"], 0), r(S["state_pearson_mcd_mb"], 2)] == [32, 78, 0.87]
    A = pd.read_csv(TAB / "max_area_2020.csv").iloc[0]
    assert A.municipality == "Lages" and r(A.finn_area_km2, 0) == 407 and r(A.share_pct, 1) == 9.8
