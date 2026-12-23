"""Values of the ES&T manuscript and of its Supporting Information: python/analysis/a23_est_v6_review.py and later scripts."""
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


def test_mapbiomas_fire_masks():
    """FINN area on the classes masked by MapBiomas Fire Collection 4 (a24; ES&T Burned-Area Term, SI S3)."""
    T = pd.read_csv(TAB / "finn_area_on_mapbiomas_masked_classes.csv")
    MB = pd.read_csv(ROOT / "data" / "external" / "mapbiomas_fogo_col4_SC_municipal_km2_2012_2024.csv") \
        .groupby("year").burned_km2.sum()
    for my, whole, reg in ((2019, 2.4, 10.8), (2023, 2.9, 10.5)):
        p = T[(T.map_year == my) & T.year.between(2012, 2024)]
        tot = p.finn_area_km2.sum()
        assert [r(100 * p.masked_whole_biome_km2.sum() / tot, 1), r(100 * p.masked_regions_6_7_km2.sum() / tot, 1)] == [whole, reg]
    p = T[(T.map_year == 2019) & T.year.between(2012, 2024)].set_index("year")
    assert [r(p.masked_whole_biome_pct.min(), 1), r(p.masked_whole_biome_pct.max(), 1)] == [1.2, 6.1]
    assert [r(p.masked_regions_6_7_pct.min(), 1), r(p.masked_regions_6_7_pct.max(), 1)] == [8.6, 12.6]
    ratios = [(p.finn_area_km2 / MB).median(), ((p.finn_area_km2 - p.masked_whole_biome_km2) / MB).median(),
              ((p.finn_area_km2 - p.masked_whole_biome_km2 - p.masked_regions_6_7_km2) / MB).median()]
    assert [r(x, 1) for x in ratios] == [17.2, 16.7, 15.3]


def test_mapbiomas_crop_masks_location():
    """Where the MapBiomas Fire crop masks apply (Earth Engine check of 2026-12-08; a24 block B; SI Table S3d)."""
    SB = pd.read_csv(ROOT / "data" / "external" / "mapbiomas_fire_c4_SC_burned_by_lulc9_class_2012_2024.csv")
    MM = pd.read_csv(ROOT / "data" / "external" / "mapbiomas_fire_c4_SC_municipal_crop_burned_2012_2023.csv")
    assert SB[SB.cls.isin([33, 31, 24, 40, 30, 23])].burned_km2.sum() == 0             # control: whole-biome classes
    crop = SB[SB.cls.isin([39, 19, 20, 41])].groupby("year").burned_km2.sum()
    yr = SB.groupby("year").burned_km2.sum()
    p = crop[crop.index <= 2023]
    assert [r(p.min(), 2), r(p.max(), 2), r(p.sum(), 2), r(crop[2024], 2)] == [0.19, 4.58, 16.97, 3.97]
    assert r(100 * p.sum() / yr[yr.index <= 2023].sum(), 2) == 0.87
    zero = MM[MM.crop_burned_km2 <= 0]
    assert len(zero) == 210 and MM.control_burned_km2.sum() == 0
    assert [round(zero.crop_area_2019_km2.sum()), round(MM.crop_area_2019_km2.sum())] == [9325, 11205]
    T = pd.read_csv(TAB / "mapbiomas_crop_masks_by_mesoregion.csv").set_index("mesorregiao")
    assert T.loc["Oeste Catarinense", "with_burned_crop"] == 0 and T.loc["Oeste Catarinense", "municipalities"] == 118
    assert [int(T.loc[m, "with_burned_crop"]) for m in ("Serrana", "Norte Catarinense", "Sul Catarinense",
                                                         "Vale do Itajaí", "Grande Florianópolis")] == [3, 9, 38, 30, 5]
    assert [round(T.loc["Santa Catarina", "finn_area_km2"]), round(T.loc["Santa Catarina", "finn_area_on_crops_km2"])] == \
        [34317, 3735]
    log = (ROOT / "results" / "logs" / "a24_mapbiomas_fire_masks.txt").read_text(encoding="utf-8")
    assert "of which 9.0% in the municipalities without burned crop pixels and 1.8% in the others" in log
    assert "without burned crop pixels: 15.5 (yearly 11.9-32.0); all records 17.2" in log


def test_mapbiomas_crop_masks_by_year():
    """Per-year table behind the figure EST_FigS1_mapbiomas_crop_masks.png (a24 block B)."""
    Y = pd.read_csv(TAB / "mapbiomas_crop_masks_by_year.csv")
    assert Y.year.tolist() == list(range(2012, 2025)) and Y.lulc_year.tolist()[-2:] == [2023, 2023]
    p = Y[Y.year <= 2023]
    assert [r(p.mapbiomas_crop_burned_km2.sum(), 2), r(Y.mapbiomas_crop_burned_km2.iloc[-1], 2)] == [16.97, 3.97]
    z, o, t = Y.finn_crop_area_zero_mun_km2.sum(), Y.finn_crop_area_other_mun_km2.sum(), Y.finn_area_km2.sum()
    assert [r(100 * z / t, 1), r(100 * o / t, 1)] == [9.0, 1.8]


def test_recurrence_collection11():
    """a22 with the 14 annual maps of MapBiomas Collection 11 (exported by the authors on 2026-12-07, downloaded
    2026-12-09): grassland-dominated cells stay over-represented among the high-recurrence cells (R >= 7) with the 2019
    map, the 2025 map and the modal class, and among the burned cell-years with the map of each year."""
    T = pd.read_csv(TAB / "recurrence_yearpaired_by_landcover.csv")
    g = T[T.dominant == "grassland"].set_index("design")
    sr = {d[0]: r(v, 2) for d, v in g.selection_ratio.items()}
    assert sr == {"A": 6.19, "B": 6.34, "C": 6.19, "D": 2.56}
    assert (g.lo95 > 1).all() and set(g.replicates) == {999}
    S = pd.read_csv(TAB / "recurrence_yearpaired_sem.csv").set_index("term")
    assert r(S.loc["grassland", "odds_ratio_10pp"], 3) == 1.352
    log = (ROOT / "results" / "logs" / "a22_recurrence_yearpaired.txt").read_text(encoding="utf-8")
    assert "cells whose dominant group changed at least once in 2012-2025: 13.0%" in log


def test_gfas_vs_finn():
    """a25: FINN against CAMS GFAS v1.2 (MODIS FRP, no burned-area term), 2012-2025, from the GFAS daily fields of the
    SC box downloaded by the authors on 2026-12-10 (notebooks/gfas_check/GFAS_SC_2012_2025.ipynb)."""
    S = pd.read_csv(TAB / "gfas_vs_finn_summary.csv")
    k = S.set_index(["species", "finn", "scope"])
    assert r(k.loc[("CO2", "MV", "State"), "ratio_median"], 2) == 3.06
    assert [r(k.loc[("CO2", "MV", "State"), v], 2) for v in ("ratio_min", "ratio_max")] == [2.36, 3.49]
    assert r(k.loc[("CO2", "MODIS", "State"), "ratio_median"], 2) == 2.13
    assert r(k.loc[("DM", "MODIS", "State"), "ratio_median"], 2) == 2.18
    assert r(k.loc[("CO2", "MV", "State"), "spearman_annual"], 2) == 0.93
    A = pd.read_csv(TAB / "gfas_vs_finn_annual.csv", index_col=0)
    assert A.index.tolist() == list(range(2012, 2026)) and int(A.days.sum()) == 5114 - 42
    assert r(A.GFAS_CO2_per_DM.min(), 3) == r(A.GFAS_CO2_per_DM.max(), 3) == 1.626


def test_review_checks():
    """a26: choices on a logarithmic scale, area implied by GFAS, climate without 2024 (SI S29 and S30)."""
    M = pd.read_csv(TAB / "review_log_metric.csv").set_index("item")
    assert r(M.loc["interannual span ln(max/min), 2012-2021", "median"], 2) == 1.06
    assert r(M.loc["interannual span ln(max/min), 2012-2021", "sd_ln_co2"], 2) == 0.32
    assert [r(M.loc[k, "median"], 2) for k in ("MODIS only vs MODIS+VIIRS (2012-2023)", "FINN v1.5 vs v2.5 MODIS (2020)",
            "tropical forest class (2012-2025)", "MapBiomas Fire area (2012-2024)", "MCD64A1 area (2012-2024)")] \
        == [0.38, 1.04, 0.97, 2.85, 3.54]
    G = pd.read_csv(TAB / "gfas_implied_area.csv", index_col=0)
    assert G.index.tolist() == list(range(2012, 2024))
    assert (G.check_MV_area_from_records.round(9) == 1).all()
    g = G.area_gfas_MV_over_mb
    assert [r(g.min(), 1), r(g.max(), 1), r(g.median(), 1)] == [4.2, 14.5, 5.7]
    assert r(G.dm_ratio_MV.median(), 1) == 3.2
    C = pd.read_csv(TAB / "climate_without_2024.csv")
    w = C[C.case == "without 2024"].rho
    assert [r(w.min(), 2), r(w.max(), 2)] == [-0.74, -0.71]
    a = C[C.case == "all 2012-2025"].set_index("response").rho
    assert [r(a["events"], 2), r(a["CO2"], 2)] == [-0.68, -0.71]
    S = pd.read_csv(TAB / "finn15_v25_species_ratios_2020.csv")
    assert [r(x, 2) for x in S.ratio] == [2.82, 1.94, 2.37, 1.65, 2.0, 1.4]


def test_review_extensions():
    """a27 and fig7_log_ratios_v13: recurrence without 2024, factorial ensemble and log ratios (SI S30)."""
    W = pd.read_csv(TAB / "recurrence_without_2024.csv")
    g = W[(W.years == "without 2024") & (W.cls == "grassland")].iloc[0]
    assert [r(g.pct_class_cells_high, 1), r(g.selection_ratio, 1), r(g.sr_lo95, 1), r(g.sr_hi95, 1)] == [45.6, 7.0, 5.9, 8.7]
    m = W[(W.years == "2012-2025 (main text)") & (W.cls == "grassland")].iloc[0]
    assert [r(m.pct_cells_high, 1), r(m.pct_class_cells_high, 1), r(m.pct_of_high_cells, 1)] == [7.8, 53.6, 41.5]
    F = pd.read_csv(TAB / "factorial_variance_shares.csv")
    f = F[(F.species == "CO2") & (F.years == "2012-2021")]
    full = f[f.design == "detection x class x area (FINN, MapBiomas, MCD64A1)"].set_index("effect").share_pct
    fin = f[f.design == "detection x class (FINN area)"].set_index("effect").share_pct
    assert [round(full[k]) for k in ("area term", "forest class", "year")] == [83, 9, 6]
    assert [round(fin[k]) for k in ("year", "detection", "forest class")] == [27, 10, 63]
    assert abs(f.groupby("design").share_pct.sum() - 100).max() < 1e-6
    V = pd.read_csv(TAB / "fig7_log_ratios_values.csv")
    assert r(V[V.species == "CO2"].sd.iloc[0], 2) == 0.32
