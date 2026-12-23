"""Checks of mb_oscar.py on synthetic data with a known answer."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent / "notebooks" / "mapbiomas_c51"):
    sys.path.insert(0, str(p))
import mb_oscar as mo


def test_size_class_edges():
    c = mo.size_class([1.5, 13.99, 14.0, 99.9, 100.0, 5000.0])
    assert list(c.cat.codes) == [0, 0, 1, 1, 2, 2]


def test_weighted_median():
    assert mo.weighted_median([1, 2, 3], [1, 1, 1]) == 2
    assert mo.weighted_median([1, 100], [1, 100]) == 100      # area-weighted: the big scar holds most of the area
    assert mo.weighted_median([5, 1, 3], [1, 1, 10]) == 3


def test_scar_size_table_known_shares():
    s = pd.DataFrame({"area_ha": [2.0] * 50 + [50.0] * 4 + [200.0], "meso": ["A"] * 55})
    t = mo.scar_size_table(s).iloc[0]
    assert t.scars == 55 and abs(t.burned_km2 - 5.0) < 1e-12
    assert abs(t["area_% " + mo.SIZE_LABELS[0]] - 20.0) < 1e-9          # 100 of 500 ha
    assert abs(t["area_% " + mo.SIZE_LABELS[1]] - 40.0) < 1e-9
    assert abs(t["area_% " + mo.SIZE_LABELS[2]] - 40.0) < 1e-9
    assert abs(t["scars_% " + mo.SIZE_LABELS[0]] - 100 * 50 / 55) < 1e-9
    assert t.median_ha == 2.0 and t.area_weighted_median_ha == 50.0
    g = mo.scar_size_table(s.assign(y=[2020] * 30 + [2021] * 25), by="y")
    assert list(g.y) == [2020, 2021] and g.scars.sum() == 55


def test_monthly_shares_and_season():
    df = pd.DataFrame({"month": [8, 8, 9, 1], "v": [2.0, 2.0, 4.0, 2.0], "g": ["A", "A", "A", "B"]})
    sh = mo.monthly_shares(df, "v", by="g")
    assert list(sh.columns) == list(range(1, 13))
    assert abs(sh.loc["A", 8] - 50) < 1e-12 and abs(sh.loc["A", 9] - 50) < 1e-12 and sh.loc["B", 1] == 100
    assert np.allclose(sh.sum(axis=1), 100)
    ss = mo.season_summary(sh, (8, 9))
    assert ss.loc["A", "peak_month"] == 8 and ss.loc["A", "share_% months 8-9"] == 100 and ss.loc["B", "share_% months 8-9"] == 0


def test_colocation_table_known_answer():
    rng = np.random.default_rng(1)
    n = 10000
    d_year = np.where(rng.random(n) < 0.3, rng.uniform(0, 400, n), rng.uniform(3000, 6000, n))   # 30% within 400 m
    pts = pd.DataFrame({"d_year_m": d_year, "d_win_m": d_year * 2, "d_other_m": np.full(n, 5000.0),
                        "r_nom_m": np.full(n, 450.0), "AREA": np.ones(n)})
    t = mo.colocation_table(pts, [500, 1000]).iloc[0]
    assert abs(t["d_year_m <= own"] - 30) < 1.5 and abs(t["d_year_m <= 500"] - 30) < 1.5
    assert t["d_other_m <= 1000"] == 0
    assert abs(t["d_win_m <= 1000"] - 30) < 1.5 and t["d_win_m <= 500"] < t["d_win_m <= 1000"]
    w = mo.colocation_table(pts.assign(AREA=np.where(d_year < 500, 3.0, 1.0)), [500], weight="AREA").iloc[0]
    assert abs(w["d_year_m <= 500"] - 100 * 0.3 * 3 / (0.3 * 3 + 0.7)) < 2


def test_scar_detection_table():
    s = pd.DataFrame({"area_ha": [5.0, 5.0, 200.0, 200.0], "finn_d_m": [100.0, 5000.0, 0.0, 300.0]})
    t = mo.scar_detection_table(s, [500]).set_index("size_class")
    assert t.loc[mo.SIZE_LABELS[0], "scars_% FINN <= 500 m"] == 50
    assert t.loc[mo.SIZE_LABELS[2], "area_% FINN <= 500 m"] == 100


def test_lulc_group():
    assert mo.lulc_group(12) == "grassland" and mo.lulc_group(39).endswith("(masked)")
    assert mo.lulc_group(0) == "no class" and mo.lulc_group(np.nan) == "no class" and mo.lulc_group(4) == "other"


def test_scar_control_table():
    s = pd.DataFrame({"area_ha": [5.0] * 4 + [200.0] * 2, "finn_dc_same_m": [100, 100, 100, 5000, 0, 0],
                      "finn_dc_other_m": [100, 5000, 5000, 5000, 0, 5000]})
    t = mo.scar_control_table(s, [1000]).set_index("size_class")
    assert t.loc[mo.SIZE_LABELS[0], "same year <= 1000 m"] == 75 and t.loc[mo.SIZE_LABELS[0], "other year <= 1000 m"] == 25
    assert t.loc[mo.SIZE_LABELS[0], "excess 1000 m"] == 50 and t.loc[mo.SIZE_LABELS[2], "excess 1000 m"] == 50
