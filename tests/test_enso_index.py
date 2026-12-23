"""The association with ENSO with the traditional and with the relative Oceanic Niño Index (a31; SI Section S7)."""
import pandas as pd
import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "results" / "tables"


@pytest.fixture(scope="module")
def roni():
    return pd.read_csv(TAB / "climate_correlations_roni.csv").set_index(["resposta", "preditor"])


def test_oni_of_the_climate_file_is_the_mean_of_three_seasons():
    s = pd.read_csv(ROOT / "data" / "external" / "oni_roni_cpc_seasons_2012_2025.csv")
    assert len(s) == 42 and sorted(s.season.unique()) == ["ASO", "JAS", "SON"]
    m = s.groupby("year")[["ONI", "RONI"]].mean()
    x = pd.read_csv(ROOT / "data" / "external" / "era5land_oni_SC_fire_season_2012_2025.csv").set_index("year")
    assert (m.ONI - x.ONI_fs).abs().max() < 1e-9
    d = m.RONI - m.ONI
    assert round(d.mean(), 2) == -0.29 and d.idxmin() == 2024 and round(d.min(), 2) == -0.55
    assert list(m.index[m.RONI.round(2) >= 0.5]) == [2015, 2023]


def test_oni_rows_reproduce_the_climate_table(roni):
    a06 = pd.read_csv(TAB / "climate_correlations.csv")
    a06 = a06[a06.preditor == "ONI_fs"].set_index("resposta")
    for y in a06.index:
        assert roni.loc[(y, "ONI_fs"), "rho"] == pytest.approx(a06.loc[y, "rho"], abs=1e-12)
        assert roni.loc[(y, "ONI_fs"), "p_holm_5"] == pytest.approx(a06.loc[y, "p_holm"], abs=1e-12)


def test_correlations_with_the_relative_index(roni):
    want = {"eventos": (-0.57, -0.52), "area_FINN": (-0.58, -0.53), "CO2": (-0.58, -0.51), "area_MapBiomas": (-0.62, -0.50)}
    for y, (r_roni, r_oni) in want.items():
        assert round(roni.loc[(y, "RONI_fs"), "rho"], 2) == r_roni
        assert round(roni.loc[(y, "ONI_fs"), "rho"], 2) == r_oni
    r = roni.xs("RONI_fs", level="preditor")
    assert round(r.p_holm_5.min(), 2) == 0.09 and round(r.p_holm_5.max(), 2) == 0.13
    assert round(r.rho_sem_2015_2023.min(), 2) == -0.47 and round(r.rho_sem_2015_2023.max(), 2) == -0.34
    assert r.p_sem_2015_2023.min() > 0.14
