"""Checks of notebooks/validation/valmath.py against synthetic cases with a known answer."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebooks" / "validation"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import valmath as vm  # noqa: E402


def test_burn_indices():
    assert vm.nbr(0.30, 0.10) == pytest.approx(0.5)
    assert vm.dnbr(0.5, 0.1) == pytest.approx(0.4)
    assert vm.rbr(0.4, 0.5) == pytest.approx(0.4 / 1.501)


def test_stratified_total_exact_when_census():
    df = pd.DataFrame({"h": ["a"] * 4 + ["b"] * 3, "y": [1, 2, 3, 4, 10, 20, 30.]})
    tot, var = vm.stratified_total(df, "h", "y", {"a": 4, "b": 3})
    assert tot == pytest.approx(70) and var == pytest.approx(0)


def test_stratified_ratio_unbiased_and_covers():
    rng = np.random.default_rng(7)
    pop = []
    for h, (n, mu) in {"g": (800, 3.0), "a": (1500, 1.0), "f": (600, 0.5)}.items():
        x = rng.gamma(2.0, mu, n)
        y = 0.06 * x * rng.lognormal(0, 0.5, n) + rng.normal(0, 0.02, n)
        pop.append(pd.DataFrame({"h": h, "x": x, "y": y}))
    pop = pd.concat(pop, ignore_index=True)
    N = pop.h.value_counts().to_dict()
    R_true = pop.y.sum() / pop.x.sum()
    est, cover = [], 0
    for r in range(1500):
        s = pop.groupby("h").sample(40, random_state=int(rng.integers(1e9)))
        R, V = vm.stratified_ratio(s, "h", "y", "x", N)
        est.append(R)
        cover += abs(R - R_true) <= 1.96 * np.sqrt(V)
    assert np.mean(est) == pytest.approx(R_true, rel=0.01)
    # the linearized variance slightly under-covers with skewed data and 40 units per stratum (small-sample bias);
    # observed 0.917 for this population, so the notebook also reports stratified bootstrap intervals
    assert 0.90 <= cover / 1500 <= 0.975


def test_olofsson_recovers_true_area():
    rng = np.random.default_rng(3)
    A = 10000                                   # pixels; map: 0 unburned, 1 burned
    truth = rng.random(A) < 0.05
    mapped = np.where(truth, rng.random(A) < 0.7, rng.random(A) < 0.01)     # omission 30%, commission rate 1%
    areas = np.array([(~mapped).sum(), mapped.sum()], float)
    est = []
    for _ in range(400):
        counts = np.zeros((2, 2))
        for i, m in enumerate([~mapped, mapped]):
            idx = rng.choice(np.nonzero(m)[0], 150, replace=False)
            for j in (0, 1):
                counts[i, j] = (truth[idx] == bool(j)).sum()
        est.append(vm.olofsson_area(counts, areas)["area"][1])
    assert np.mean(est) == pytest.approx(truth.sum(), rel=0.03)


def test_pbl_mean_wind_uniform_and_cut():
    p = np.array([1000, 975, 950, 925, 900, 850, 800, 700.])
    h = np.array([110, 320, 540, 760, 990, 1460, 1950, 3010.])     # m above sea level
    z = h * vm.G0
    u, v, k = vm.pbl_mean_wind(p, z, np.full(8, 4.0), np.full(8, -3.0), 0.0, 1013.0, 1200.0)
    assert (u, v) == (pytest.approx(4.0), pytest.approx(-3.0)) and k == 5
    # wind only above the PBL top must not enter
    uu = np.where(h > 1200, 50.0, 2.0)
    u2, _, _ = vm.pbl_mean_wind(p, z, uu, np.zeros(8), 0.0, 1013.0, 1200.0)
    assert u2 == pytest.approx(2.0)
    # elevated surface (900 m): levels below ground dropped, lowest level returned if the PBL is shallow
    u3, _, k3 = vm.pbl_mean_wind(p, z, np.arange(8.0), np.zeros(8), 900 * vm.G0, 915.0, 50.0)
    assert k3 == 1 and u3 == pytest.approx(4.0)


def test_pbl_mean_wind_two_levels_deep_pbl():
    # two levels (100 m and 850 hPa) in a scale-height atmosphere, boundary layer above both: the top pressure is
    # extrapolated (here exactly p_sfc exp(-blh/H)) and the upper level stands for the layer above the midpoint
    H, psf, zs = 8400.0, 905.0, 900 * vm.G0
    dz850 = H * np.log(psf / 850.0)
    p = np.array([psf * np.exp(-100 / H), 850.0]); z = zs + np.array([100.0, dz850]) * vm.G0
    u, _, k = vm.pbl_mean_wind(p, z, np.array([2.0, 6.0]), np.zeros(2), zs, psf, 1500.0)
    p_top = psf * np.exp(-1500 / H)
    mid = (p[0] + 850.0) / 2
    assert k == 2 and dz850 < 1500
    assert u == pytest.approx((2.0 * (psf - mid) + 6.0 * (mid - p_top)) / (psf - p_top))


def _grid(lon0, lat0, half_deg=2.5, step=0.05):
    lo = np.arange(lon0 - half_deg, lon0 + half_deg + 1e-9, step)
    la = np.arange(lat0 - half_deg, lat0 + half_deg + 1e-9, step)
    LO, LA = np.meshgrid(lo, la)
    return LO.ravel(), LA.ravel()


@pytest.mark.parametrize("wind_deg", [0.0, 37.0, 200.0])
def test_mass_balance_recovers_area_source(wind_deg):
    lon0, lat0 = -50.3, -27.8
    lon, lat = _grid(lon0, lat0)
    x, y = vm.local_xy_km(lon, lat, lon0, lat0)
    U = 6.0
    u, v = U * np.sin(np.radians(wind_deg)), U * np.cos(np.radians(wind_deg))
    s, n = vm.wind_frame(x, y, u, v)
    L, W, strip, margin = 120.0, 120.0, 30.0, 40.0
    E = 150.0                                               # kg s-1 spread uniformly over the box
    q = E / (L * 1e3 * W * 1e3)                             # kg m-2 s-1
    inside_n = np.abs(n) <= W / 2
    col_kg = np.where(inside_n, q * np.clip(s + L / 2, 0, L) * 1e3 / U, 0.0)   # steady state, no crosswind mixing
    omega = 0.035 + col_kg / vm.M_CO                        # background + enhancement, mol m-2
    r = vm.mass_balance(omega, s, n, U, L, W, strip, margin)
    assert r["E_kg_s"] == pytest.approx(E, rel=0.03)
    # noise and a uniform background gradient across the box leave the estimate unbiased on average
    rng = np.random.default_rng(11)
    est = [vm.mass_balance(omega + rng.normal(0, 4e-4, omega.size), s, n, U, L, W, strip, margin)["E_kg_s"]
           for _ in range(300)]
    assert np.mean(est) == pytest.approx(E, rel=0.03)


def test_mass_balance_gaussian_plume_point_source():
    lon0, lat0 = -50.3, -27.8
    lon, lat = _grid(lon0, lat0, step=0.02)
    x, y = vm.local_xy_km(lon, lat, lon0, lat0)
    U, E = 5.0, 40.0
    s, n = vm.wind_frame(x, y, 0.0, U)
    sig = np.maximum(0.25 * np.clip(s, 0, None), 1.0) * 1e3        # m, widening downwind
    col = np.where(s > 0, E / (U * np.sqrt(2 * np.pi) * sig) * np.exp(-(n * 1e3) ** 2 / (2 * sig ** 2)), 0.0)
    omega = 0.03 + col / vm.M_CO
    r = vm.mass_balance(omega, s, n, U, 60.0, 60.0, 25.0, 60.0)
    assert r["E_kg_s"] == pytest.approx(E, rel=0.03)
    assert vm.expected_delta_omega(E, U, 60.0 + 120.0) == pytest.approx(r["delta_omega"], rel=0.03)


def test_overpass_rate_flat_and_profile():
    t = pd.Timestamp("2020-08-15 16:50")
    src = pd.DataFrame({"date": pd.to_datetime(["2020-08-15", "2020-08-15", "2020-08-14"]),
                        "s_km": [-30.0, 10.0, -30.0], "D_kg": [86400.0, 172800.0, 1e9]})
    flat = np.full(24, 1 / 24)
    r = vm.overpass_emission_rate(src, t, 5.0, 60.0, flat)
    assert r == pytest.approx(1.0 + 2.0)                 # 86400/86400 + 172800/86400; previous-day row excluded
    prof = np.zeros(24); prof[12] = 1.0                   # all emission between 12:00 and 13:00 UTC
    # source at -30 km: transit (90 km / 5 m s-1) = 5 h -> emitted at 11:50 -> hour 11 -> zero
    # source at +10 km: transit 50 km / 5 = 2.78 h -> 14:03 -> hour 14 -> zero
    assert vm.overpass_emission_rate(src, t, 5.0, 60.0, prof) == pytest.approx(0.0)
    prof2 = np.zeros(24); prof2[11] = 1.0
    assert vm.overpass_emission_rate(src, t, 5.0, 60.0, prof2) == pytest.approx(86400.0 / 3600.0)


def test_units_expected_delta_omega():
    assert vm.expected_delta_omega(1.0, 5.0, 100.0) == pytest.approx(1 / (5 * 1e5 * 0.02801))


def test_robust_sd_normal():
    x = np.random.default_rng(2).normal(0, 2.0, 200000)
    assert vm.robust_sd(x) == pytest.approx(2.0, rel=0.01)


def test_block_bootstrap_slope():
    rng = np.random.default_rng(5)
    x = rng.random(300); y = 0.4 * x + rng.normal(0, 0.05, 300)
    est, lo, hi, n = vm.block_bootstrap_slope(x, y, np.arange(300) // 7, n_boot=500)
    assert lo < 0.4 < hi and est == pytest.approx(0.4, abs=0.03) and n == 300


def test_point_in_circle_uniform():
    rng = np.random.default_rng(3)
    n = 200000
    x, y = vm.point_in_circle(np.zeros(n), np.zeros(n), np.full(n, 100.0), rng.random(n), rng.uniform(0, 2 * np.pi, n))
    d = np.hypot(x, y)
    assert d.max() <= 100.0
    assert abs((d <= 50).mean() - 0.25) < 0.005          # area fraction inside half the radius
    assert abs(d.mean() - 200 / 3) < 0.3                 # mean distance 2r/3 for a uniform disc
    assert abs(x.mean()) < 0.5 and abs(y.mean()) < 0.5


def test_stratified_ratio_burned_area_fraction():
    # two strata of records; burned fraction of FINN area 0.2 and 0.5, stratum totals known
    rng = np.random.default_rng(4)
    rows = []
    for h, p, n in (("a", 0.2, 400), ("b", 0.5, 400)):
        area = rng.uniform(1e5, 1e6, n)
        lab = (rng.random(n) < p).astype(float)
        rows.append(pd.DataFrame({"h": h, "yv": area * lab, "xv": area}))
    df = pd.concat(rows, ignore_index=True)
    R, V = vm.stratified_ratio(df, "h", "yv", "xv", {"a": 4000, "b": 4000})
    assert abs(R - 0.35) < 0.04 and V > 0


def test_grid_points_layout():
    j, x, y = vm.grid_points(10, 20, 1000.0, 5)
    assert len(j) == 25 and j[0] == 1 and j[-1] == 25
    assert (x[0], y[0]) == (10100.0, 20900.0)          # north-west point
    assert (x[4], y[4]) == (10900.0, 20900.0)          # end of the first row
    assert (x[24], y[24]) == (10900.0, 20100.0)        # south-east point
    assert np.allclose(np.diff(np.unique(x)), 200.0) and np.allclose(np.diff(np.unique(y)), 200.0)


def test_cell_burned_fraction_nines_and_minimum():
    pts = pd.DataFrame({"k": [1] * 25 + [2] * 25 + [3] * 25,
                        "answer": [1] * 5 + [0] * 20 + [9] * 13 + [1] * 12 + [9] * 12 + [1] * 13})
    out = vm.cell_burned_fraction(pts, "k", "answer", 13).set_index("k")
    assert out.loc[1, "p"] == 0.2 and out.loc[1, "n01"] == 25
    assert np.isnan(out.loc[2, "p"]) and out.loc[2, "n01"] == 12
    assert out.loc[3, "p"] == 1.0 and out.loc[3, "n01"] == 13


def test_max_gap_days():
    assert vm.max_gap_days(["2021-06-10", "2021-07-01"], "2021-06-01", "2021-11-30") == 152
    assert vm.max_gap_days([], "2021-06-01", "2021-11-30") == 182
    assert vm.max_gap_days(["2021-05-20", "2021-06-05", "2021-12-10"], "2021-06-01", "2021-11-30") == 178


def test_stratified_cells_total_unbiased():
    """Stratified random sample of cells with point-sampled burned fractions recovers the population total."""
    rng = np.random.default_rng(5)
    sizes = {"S1": 300, "S2": 3000, "S3": 200, "S4": 6000, "S5": 80000}
    ptrue = {"S1": 0.25, "S2": 0.06, "S3": 0.10, "S4": 0.01, "S5": 0.0005}
    cells = pd.concat([pd.DataFrame({"stratum": h, "p": rng.beta(0.5, 0.5 / ptrue[h] - 0.5, N)}) for h, N in sizes.items()],
                      ignore_index=True)
    truth = cells.p.sum()
    nsamp = {"S1": 12, "S2": 12, "S3": 10, "S4": 10, "S5": 16}
    est = []
    for _ in range(400):
        s = pd.concat([cells[cells.stratum == h].sample(n, random_state=int(rng.integers(1e9))) for h, n in nsamp.items()])
        s["phat"] = rng.binomial(25, s.p) / 25.0              # 25 systematic points per cell
        est.append(vm.stratified_total(s, "stratum", "phat", sizes)[0])
    assert abs(np.mean(est) / truth - 1) < 0.05


def test_clopper_pearson():
    lo, hi = vm.clopper_pearson(0, 6)
    assert lo == 0.0 and abs(hi - (1 - 0.025 ** (1 / 6))) < 1e-9          # closed form when x = 0
    lo, hi = vm.clopper_pearson(5, 10)
    assert abs(lo - 0.1871) < 1e-3 and abs(hi - 0.8129) < 1e-3          # tabulated exact interval
    assert vm.clopper_pearson(6, 6)[1] == 1.0


def test_cohen_kappa():
    po, k = vm.cohen_kappa([1, 1, 0, 0], [1, 0, 0, 0])
    assert po == 0.75 and abs(k - 0.5) < 1e-12
    assert vm.cohen_kappa([0, 1, 0, 1], [0, 1, 0, 1])[1] == 1.0


def test_chebyshev_dilate():
    gx, gy = np.meshgrid(np.arange(10, 17), np.arange(-5, 2))
    ix, iy = gx.ravel(), gy.ravel()
    mask = (ix == 13) & (iy == -2)                       # centre of a 7 x 7 block
    d1 = vm.chebyshev_dilate(mask, ix, iy, 1)
    assert d1.sum() == 9 and set(zip(ix[d1], iy[d1])) == {(x, y) for x in (12, 13, 14) for y in (-3, -2, -1)}
    assert vm.chebyshev_dilate(mask, ix, iy, 2).sum() == 25
    corner = (ix == 10) & (iy == -5)                     # no wrap-around at the edges of the block
    assert set(zip(ix[vm.chebyshev_dilate(corner, ix, iy, 1)], iy[vm.chebyshev_dilate(corner, ix, iy, 1)])) == \
        {(10, -5), (11, -5), (10, -4), (11, -4)}


def _two_phase_population(rng):
    rows = []
    for y in (1, 2):
        for h, (Nh, p_fire) in {"a": (300, 0.6), "b": (3000, 0.05)}.items():
            fire = rng.random(Nh) < p_fire
            true = np.where(fire, rng.uniform(0.05, 1.0, Nh), 0.0)
            # imperfect phase-1 reading: misses 30% of the burned area and adds rare false scars
            ai = np.clip(0.7 * true + (rng.random(Nh) < 0.02) * 0.2, 0, 1)
            rows.append(pd.DataFrame({"year": y, "stratum": h, "a2": true, "a1": ai}))
    return pd.concat(rows, ignore_index=True)


def test_two_phase_total_census_and_exact_cases():
    rng = np.random.default_rng(1)
    P = _two_phase_population(rng)
    N = P.groupby(["year", "stratum"]).size().to_dict()
    full = P.assign(in2=True)                            # both phases are a census: T_A + D is the true total exactly
    TA, D, T = vm.two_phase_total(full, N)
    assert T == pytest.approx(P.a2.sum()) and TA == pytest.approx(P.a1.sum())
    TA, D, T = vm.two_phase_total(full, N, strata=["a"])
    assert T == pytest.approx(P[P.stratum == "a"].a2.sum())


def test_two_phase_total_unbiased():
    rng = np.random.default_rng(7)
    P = _two_phase_population(rng)
    N = P.groupby(["year", "stratum"]).size().to_dict()
    n1 = {"a": 30, "b": 30}
    est, est_a1 = [], []
    for r in range(1500):
        s = pd.concat([g.sample(n1[h], random_state=int(rng.integers(1e9))) for (y, h), g in P.groupby(["year", "stratum"])])
        s["in2"] = False
        for y, g in s.groupby("year"):
            s.loc[g.sample(20, random_state=int(rng.integers(1e9))).index, "in2"] = True
        s.loc[~s.in2, "a2"] = np.nan
        TA, D, T = vm.two_phase_total(s, N)
        est.append(T); est_a1.append(TA)
    truth = P.a2.sum()
    se = np.std(est) / len(est) ** 0.5
    assert abs(np.mean(est) - truth) < 3 * se            # the corrected total is unbiased for the phase-2 measure
    assert np.mean(est_a1) < truth - 10 * se             # the phase-1 total alone is biased low here


def test_two_phase_bootstrap_brackets_estimate():
    rng = np.random.default_rng(3)
    P = _two_phase_population(rng)
    N = P.groupby(["year", "stratum"]).size().to_dict()
    s = pd.concat([g.sample(30, random_state=1) for _, g in P.groupby(["year", "stratum"])])
    s["in2"] = False
    for y, g in s.groupby("year"):
        s.loc[g.sample(20, random_state=2).index, "in2"] = True
    s.loc[~s.in2, "a2"] = np.nan
    T = vm.two_phase_total(s, N)[2]
    lo, hi, draws = vm.two_phase_bootstrap(s, N, n_boot=300, seed=5)
    assert lo < T < hi and np.isfinite(draws).mean() > 0.95
