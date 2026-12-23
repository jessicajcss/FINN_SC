"""Checks of 23 Dec 2026: python/analysis/a32_presubmission_checks.py (model version by year, joined detection sources,
exact p values of the Spearman coefficients, climate and response in the same months, recurrence within Serrana) and
notebooks/validation/review_round4_checks.py (MapBiomas share with a joint interval, Part A share, TROPOMI days with a
FINN file)."""
import itertools
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from finn_sc.stats import holm, spearman_exact_p, spearman_null_distribution

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "results" / "tables"
VAL = ROOT / "notebooks" / "validation"


def r(x, k):
    return round(float(x), k)


# ------------------------------------------------------------------ exact distribution of Spearman's rho
def test_exact_distribution_against_enumeration():
    n = 7
    pmf, dmax = spearman_null_distribution(n)
    counts = np.zeros(dmax + 1, int)
    for p in itertools.permutations(range(n)):
        counts[sum((i - j) ** 2 for i, j in enumerate(p))] += 1
    assert counts.sum() == math.factorial(n)
    assert np.allclose(pmf, counts / math.factorial(n), rtol=0, atol=1e-15)


def test_exact_distribution_published_value():
    # P(D <= 36) with n = 10: 0.005265377 in the documentation of the R package pspearman (exact distribution)
    pmf, dmax = spearman_null_distribution(10)
    assert dmax == 330 and abs(pmf.sum() - 1) < 1e-12
    assert abs(pmf[:37].sum() - 0.005265377) < 5e-10


def test_exact_p_simple_cases():
    assert spearman_exact_p(1.0, 5) == pytest.approx(2 / 120)
    assert spearman_exact_p(-1.0, 5) == pytest.approx(2 / 120)
    assert spearman_exact_p(0.0, 5) == 1.0                    # D at the centre of the distribution
    with pytest.raises(ValueError):
        spearman_exact_p(0.123, 10)                           # not a coefficient of untied ranks


def test_exact_p_table():
    X = pd.read_csv(TAB / "spearman_exact_p.csv")
    assert len(X) == 514 and X.source.nunique() == 12
    assert (X.p_exact > 0).all() and (X.p_exact <= 1).all()
    for row in X.sample(40, random_state=1).itertuples():
        assert spearman_exact_p(row.rho, row.n) == pytest.approx(row.p_exact, rel=1e-12)
    g = lambda src, key, q: X[(X.source == src) & (X.key == key) & (X.quantity == q)].iloc[0]
    a = g("climate_correlations.csv", "eventos | precip_mm_fs", "levels")
    assert (r(a.rho, 4), r(a.p_approx, 4), r(a.p_exact, 4), r(a.holm_exact, 4)) == (-0.6835, 0.0070, 0.0088, 0.0440)
    fam = X[(X.source == "climate_correlations.csv") & (X.quantity == "levels") & X.key.str.startswith("CO2 | ")]
    assert len(fam) == 5 and np.allclose(holm(fam.p_exact.values), fam.holm_exact.values)
    assert r(g("climate_correlations.csv", "CO2 | precip_mm_fs", "levels").holm_exact, 4) == 0.0292
    m = "Mesoregion totals vs own precipitation | "
    reg = [r(g("climate_mesoregion_correlations.csv", m + k, "all years").holm_exact, 3) for k in (
        "Norte Catarinense events | Norte Catarinense | Jul-Nov", "Norte Catarinense FINN area | Norte Catarinense | Jul-Nov",
        "Norte Catarinense CO2 | Norte Catarinense | Jul-Nov", "Serrana FINN area | Serrana | Jul-Nov",
        "Serrana FINN area | Serrana | Jul-Sep", "Oeste Catarinense CO2 | Oeste Catarinense | Jul-Sep")]
    assert reg == [0.007, 0.021, 0.056, 0.060, 0.043, 0.056]
    gf = X[X.source == "gfas_vs_finn_summary.csv"]
    assert len(gf) == 16 and gf.p_exact.max() < 1e-5
    ia = X[X.source == "gfas_implied_area.csv"]
    assert [r(v, 3) for v in ia.p_exact] == [0.020, 0.020]


def test_one_family_of_15_tests():
    F = pd.read_csv(TAB / "spearman_exact_p_family_of_15.csv").set_index("key")
    assert len(F) == 15 and np.allclose(holm(F.p_exact.values), F.holm_exact_15.values)
    assert [r(F.loc[k + " | precip_mm_fs", "holm_exact_15"], 3) for k in ("eventos", "area_FINN", "CO2")] == [0.106, 0.088, 0.088]


# ------------------------------------------------------------------ model version by year
def test_version_ratio_by_year():
    V = pd.read_csv(TAB / "finn15_v25_ratio_by_year.csv").set_index("year")
    assert list(V.index) == list(range(2012, 2021))
    assert [r(x, 3) for x in V.ratio_all_over_v25_modis] == [1.470, 1.589, 1.237, 1.302, 2.372, 2.676, 3.050, 2.722, 2.823]
    assert np.allclose(V.factor_detections * V.factor_CO2_per_detection * V.factor_continuations, V.ratio_all_over_v25_modis)
    assert np.allclose(V.CO2_v15_all_t / V.CO2_v25_modis_t, V.ratio_all_over_v25_modis)
    assert (r(V.factor_detections.loc[:2015].min(), 2), r(V.factor_detections.loc[:2015].max(), 2)) == (0.46, 0.58)
    assert (r(V.factor_detections.loc[2016:].min(), 2), r(V.factor_detections.loc[2016:].max(), 2)) == (0.94, 1.01)
    assert (r(V.ratio_all_over_v25_modis_viirs.min(), 2), r(V.ratio_all_over_v25_modis_viirs.max(), 2)) == (0.79, 1.99)
    assert r(V.CO2_v15_all_t[2016] / V.CO2_v15_all_t[2015], 2) == 4.95
    assert r(V.CO2_v25_modis_t[2016] / V.CO2_v25_modis_t[2015], 2) == 2.72
    # the 2020 row repeats the decomposition of the 2020 records
    D = pd.read_csv(TAB / "finn15_v25_2020_decomposition.csv")
    assert r(V.CO2_v15_all_t[2020] / 1e6, 2) == r(D.CO2_t.iloc[0] / 1e6, 2) == 12.88
    assert int(V.v15_originals[2020]) == 2716 and int(V.v25_modis_detections[2020]) == 2689


def test_joined_detection_sources():
    S = pd.read_csv(TAB / "splice_date_test.csv")
    assert len(S) == 9 and S.same_sign_two_series.all()
    assert int(S.joined_reverses.sum()) == 5 and int(S.joined_scaled_reverses.sum()) == 2
    assert list(S.loc[S.joined_scaled_reverses, "year_to"]) == [2013, 2017]


# ------------------------------------------------------------------ climate in the same months; recurrence
def test_matched_season():
    M = pd.read_csv(TAB / "climate_matched_season.csv").set_index(["years", "response"])
    assert r(M.loc[("2012-2025", "CO2 of July-November"), "rho"], 3) == -0.710
    assert r(M.loc[("2012-2025", "CO2 of the other months"), "rho"], 3) == -0.121
    assert r(M.loc[("2012-2025", "CO2 of July-November"), "p_exact"], 4) == 0.0058
    assert r(M.loc[("2012-2023", "CO2 of July-November"), "rho"], 3) == -0.692
    a = M.loc[("2012-2025", "CO2 of July-November")]
    assert (r(a.season_share_median_pct, 1), r(a.season_share_min_pct, 1), r(a.season_share_max_pct, 1)) == (70.3, 52.7, 85.6)
    b = M.loc[("2012-2021 (FINN v2.5)", "CO2 of July-November")]
    assert (r(b.rho, 2), r(M.loc[("2012-2021 (FINN v2.5)", "CO2 of the other months"), "rho"], 2)) == (-0.54, -0.48)


def test_recurrence_within_serrana():
    R = pd.read_csv(TAB / "recurrence_within_serrana.csv").set_index(["domain", "threshold_years"])
    sc, se = R.loc[("Santa Catarina", 7)], R.loc[("Serrana", 7)]
    assert (int(sc.cells), int(sc.grassland_cells), int(sc.grassland_at_threshold), int(sc.cells_at_threshold)) == (23806, 1445, 775, 1868)
    assert r(sc.selection_ratio, 2) == 6.84
    assert (int(se.cells), int(se.grassland_cells), int(se.grassland_at_threshold), int(se.cells_at_threshold)) == (5559, 1433, 771, 1108)
    assert (r(se.grassland_rate_pct, 1), r(se.all_rate_pct, 1), r(se.selection_ratio, 2)) == (53.8, 19.9, 2.70)
    assert se.lo95_20km < se.selection_ratio < se.hi95_20km and (r(se.lo95_20km, 1), r(se.hi95_20km, 1)) == (2.2, 3.5)
    assert [r(R.loc[("Serrana", t), "selection_ratio"], 2) for t in (6, 7, 8)] == [2.40, 2.70, 2.87]


# ------------------------------------------------------------------ validation checks
def test_mapbiomas_share_interval():
    C = pd.read_csv(VAL / "partC_results" / "review_round4" / "C_mapbiomas_share_interval.csv").set_index("group")
    m = C.loc["main group"]
    assert (r(m.mapped_share_pct, 2), r(m.mapped_share_lo95_pct, 2), r(m.mapped_share_hi95_pct, 2)) == (9.84, 5.54, 15.96)
    assert r(C.loc["all cells"].mapped_share_pct, 2) == 10.31
    K = pd.read_csv(VAL / "partC_results" / "review_round4" / "C_correction_by_cell.csv")
    assert r(K.contribution_final.sum(), 2) == 906.92 and int((K.contribution_final != 0).sum()) == 12
    A = pd.read_csv(VAL / "partC_results" / "review_round4" / "A_mapped_share_by_label_set.csv").set_index("label_set")
    assert [r(x, 2) for x in A.mapped_share_pct] == [8.85, 8.58, 11.68, 11.75, 3.46]
    assert list(A.points) == [275, 234, 182, 279, 257]


def test_tropomi_days_with_finn_file():
    B = pd.read_csv(VAL / "partB_results" / "review_round4" / "B_days_with_finn_file.csv").set_index("case")
    m, a = B.loc["days with a FINN file (main)"], B.loc["all days with a valid mass balance"]
    assert (int(m.days), int(m.null_days), int(a.days), int(a.null_days)) == (626, 301, 646, 313)
    assert (r(m.threshold * 1e3, 3), r(a.threshold * 1e3, 3)) == (3.238, 3.288)
    assert [int(m["informative_" + c]) for c in ("FINN_flat", "FINN_GOES-16 FRP", "GFAS_flat", "GFAS_GOES-16 FRP")] == [1, 0, 0, 0]
    assert m.informative_dates_FINN_flat == a.informative_dates_FINN_flat == "2019-08-29"
    assert (r(m.emin_p50, 1), r(m.emin_p50_kt_day, 2), r(100 * m.finn_over_emin_p50, 2)) == (89.9, 7.76, 0.53)
