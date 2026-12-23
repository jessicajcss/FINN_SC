"""valmath - formulas of the validation notebook (FINN_SC, notebooks/validation/validation_S2_TROPOMI.ipynb).

Part A (Sentinel-2): burn indices and design-based estimators for a stratified random sample of 2 km cells.
Part C (Sentinel-2, 1 km cells): systematic points of a cell, burned fraction of a cell, longest gap between clear
images, exact binomial interval, Cohen's kappa and the Chebyshev neighbourhood of cells.
Part B (TROPOMI CO): planetary-boundary-layer (PBL) mean wind, wind-aligned box geometry, upwind/downwind mass balance,
emission rate seen at the satellite overpass, and the column enhancement an inventory implies.

Every function is pure numpy/pandas and is checked against synthetic cases with a known answer in
tests/test_valmath.py. Units are SI unless the name says otherwise (_km, _hpa, _kg, _t).

References
- Key, C.H. and Benson, N.C. (2006). Landscape Assessment (LA). In: FIREMON, USDA Forest Service Gen. Tech. Rep.
  RMRS-GTR-164-CD (NBR, dNBR; Table LA-2: unburned -0.100 to +0.099, low severity from +0.100; ranges are
  "scene-pair dependent").
- Parks, S.A., Dillon, G.K. and Miller, C. (2014). A new metric for quantifying burn severity: the relativized burn
  ratio. Remote Sensing 6(3), 1827-1844, doi:10.3390/rs6031827 (RBR = dNBR / (NBR_pre + 1.001)).
- Cochran, W.G. (1977). Sampling Techniques, 3rd ed. Wiley (stratified estimators, combined ratio estimator).
- Olofsson, P. et al. (2014). Good practices for estimating area and assessing accuracy of land change. Remote
  Sensing of Environment 148, 42-57 (area-adjusted map accuracy and standard errors).
- Jacob, D.J. et al. (2016). Satellite observations of atmospheric methane and their value for quantifying methane
  emissions. Atmos. Chem. Phys. 16, 14371-14396 (mass-balance inversion of column enhancements).
- Varon, D.J. et al. (2018). Quantifying methane point sources from fine-scale satellite observations of
  atmospheric methane plumes. Atmos. Meas. Tech. 11, 5673-5686 (cross-sectional flux).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

M_CO = 28.010e-3          # kg mol-1
G0 = 9.80665              # m s-2, standard gravity (geopotential -> geopotential height)


# ============================================================== Part A: burn indices
def nbr(nir, swir2):
    """Normalized Burn Ratio (Key and Benson 2006): (NIR - SWIR2) / (NIR + SWIR2); Sentinel-2: B8A and B12."""
    nir = np.asarray(nir, float); swir2 = np.asarray(swir2, float)
    return (nir - swir2) / (nir + swir2)


def dnbr(nbr_pre, nbr_post):
    """dNBR = NBR before - NBR after (positive where the vegetation burned)."""
    return np.asarray(nbr_pre, float) - np.asarray(nbr_post, float)


def rbr(dnbr_value, nbr_pre):
    """Relativized burn ratio (Parks et al. 2014, eq. 4)."""
    return np.asarray(dnbr_value, float) / (np.asarray(nbr_pre, float) + 1.001)


# ============================================================== Part A: stratified estimators
def stratified_total(df: pd.DataFrame, stratum: str, y: str, N: dict) -> tuple[float, float]:
    """Estimated population total of y and its variance (Cochran 1977, ch. 5) from a stratified random sample
    without replacement: T = sum_h N_h ybar_h, V = sum_h N_h^2 (1 - n_h/N_h) s_h^2 / n_h.
    A stratum with one sampled unit contributes no variance estimate (s_h^2 undefined) and raises."""
    tot, var = 0.0, 0.0
    for h, g in df.groupby(stratum):
        n, Nh = len(g), N[h]
        if n > Nh:
            raise ValueError(f"stratum {h}: sample larger than population")
        if n < 2:
            raise ValueError(f"stratum {h}: at least two sampled units are needed for a variance")
        tot += Nh * g[y].mean()
        var += Nh ** 2 * (1 - n / Nh) * g[y].var(ddof=1) / n
    return tot, var


def stratified_ratio(df: pd.DataFrame, stratum: str, y: str, x: str, N: dict) -> tuple[float, float]:
    """Combined ratio estimator R = Y_hat / X_hat (Cochran 1977, sec. 6.11) and its linearized variance
    V(R) = (1 / X_hat^2) sum_h N_h^2 (1 - n_h/N_h) s_dh^2 / n_h, with d_i = y_i - R x_i."""
    Y, _ = stratified_total(df, stratum, y, N)
    X, _ = stratified_total(df, stratum, x, N)
    R = Y / X
    d = df.assign(_d=df[y] - R * df[x])
    _, vd = stratified_total(d, stratum, "_d", N)
    return R, vd / X ** 2


def stratified_bootstrap(df: pd.DataFrame, stratum: str, stat, n_boot: int = 2000, seed: int = 1,
                         alpha: float = 0.05) -> tuple[float, float, np.ndarray]:
    """Percentile interval of stat(df) by resampling units with replacement inside each stratum."""
    rng = np.random.default_rng(seed)
    groups = [g for _, g in df.groupby(stratum)]
    out = np.empty(n_boot)
    for b in range(n_boot):
        out[b] = stat(pd.concat([g.iloc[rng.integers(0, len(g), len(g))] for g in groups]))
    lo, hi = np.nanpercentile(out, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return lo, hi, out


def olofsson_area(counts: np.ndarray, map_area: np.ndarray) -> dict:
    """Area-adjusted estimates from a sample stratified by map class (Olofsson et al. 2014).
    counts[i, j]: number of sample units mapped as class i whose reference label is class j.
    map_area[i]: mapped area of class i. Returns the estimated area of each reference class, its standard error,
    and the user's and producer's accuracies.
      W_i = A_i / A;  p_ij = W_i n_ij / n_i.;  area_j = A sum_i p_ij;
      SE(p_.j) = sqrt( sum_i W_i^2 (n_ij/n_i.)(1 - n_ij/n_i.) / (n_i. - 1) )."""
    n = np.asarray(counts, float); A_i = np.asarray(map_area, float)
    A = A_i.sum(); W = A_i / A; ni = n.sum(axis=1)
    if (ni < 2).any():
        raise ValueError("every map class needs at least two sample units")
    p = W[:, None] * n / ni[:, None]
    area = A * p.sum(axis=0)
    f = n / ni[:, None]
    se = A * np.sqrt((W[:, None] ** 2 * f * (1 - f) / (ni[:, None] - 1)).sum(axis=0))
    ua = np.diag(n) / ni
    pa = np.diag(p) / p.sum(axis=0)
    return dict(area=area, se=se, users_accuracy=ua, producers_accuracy=pa, p=p)


# ============================================================== Part B: geometry and wind
def local_xy_km(lon, lat, lon0: float, lat0: float):
    """Azimuthal equidistant coordinates (km) centred at (lon0, lat0); pyproj, WGS84 ellipsoid."""
    from pyproj import Transformer
    tr = Transformer.from_crs("EPSG:4326", f"+proj=aeqd +lat_0={lat0} +lon_0={lon0} +datum=WGS84 +units=m",
                              always_xy=True)
    x, y = tr.transform(np.asarray(lon, float), np.asarray(lat, float))
    return np.asarray(x) / 1e3, np.asarray(y) / 1e3


def wind_frame(x_km, y_km, u: float, v: float):
    """Along-wind (s) and cross-wind (n) coordinates, km: s = (x u + y v)/U, n = (-x v + y u)/U."""
    U = float(np.hypot(u, v))
    if U == 0:
        raise ValueError("zero wind")
    x = np.asarray(x_km, float); y = np.asarray(y_km, float)
    return (x * u + y * v) / U, (-x * v + y * u) / U


def pbl_mean_wind(p_hpa, z_geopot_m2s2, u, v, z_sfc_geopot_m2s2: float, p_sfc_hpa: float, blh_m: float):
    """Pressure-weighted mean wind between the surface and the top of the boundary layer.
    p_hpa, z (geopotential, m2 s-2), u, v: values on the pressure levels at one location and time.
    Heights above ground h_k = (z_k - z_sfc)/g. Levels below ground (p_k > p_sfc) are dropped. The layer
    [p_sfc, p_top] is cut at interfaces midway between the kept levels; p_top is the pressure at h = blh,
    interpolated linearly in ln p against height (extrapolated from the two highest points when the boundary layer
    reaches above the highest level, as happens with few levels). If no level lies inside the boundary layer, the
    lowest level above ground is returned. Returns (u_mean, v_mean, n_levels_used)."""
    p = np.asarray(p_hpa, float); h = (np.asarray(z_geopot_m2s2, float) - z_sfc_geopot_m2s2) / G0
    u = np.asarray(u, float); v = np.asarray(v, float)
    o = np.argsort(-p)                                     # surface first
    p, h, u, v = p[o], h[o], u[o], v[o]
    above = (p <= p_sfc_hpa) & (h >= 0)
    p, h, u, v = p[above], h[above], u[above], v[above]
    if len(p) == 0:
        raise ValueError("no pressure level above ground")
    inside = h <= blh_m
    if not inside.any():
        return float(u[0]), float(v[0]), 1
    # pressure at the PBL top (ln p linear in height), using the surface and all levels above ground
    hh = np.r_[0.0, h]; lp = np.log(np.r_[p_sfc_hpa, p])
    if blh_m > hh[-1] and hh[-1] > hh[-2]:
        lp_top = lp[-1] + (lp[-1] - lp[-2]) / (hh[-1] - hh[-2]) * (blh_m - hh[-1])
    else:
        lp_top = np.interp(blh_m, hh, lp)
    p_top = float(np.exp(lp_top))
    pk, uk, vk = p[inside], u[inside], v[inside]
    inter = np.r_[p_sfc_hpa, (pk[:-1] + pk[1:]) / 2, p_top]
    w = inter[:-1] - inter[1:]
    if (w <= 0).any():
        raise ValueError("non-positive layer thickness")
    return float((w * uk).sum() / w.sum()), float((w * vk).sum() / w.sum()), int(inside.sum())


# ============================================================== Part B: mass balance
def strips(s_km, n_km, L_km: float, W_km: float, strip_km: float, margin_km: float):
    """Masks of the upwind and downwind strips of a box of length L (along wind) and width W centred at the origin;
    both strips are strip_km thick and W + 2 margin wide."""
    s = np.asarray(s_km, float); n = np.asarray(n_km, float)
    wide = np.abs(n) <= W_km / 2 + margin_km
    up = wide & (s >= -L_km / 2 - strip_km) & (s < -L_km / 2)
    down = wide & (s > L_km / 2) & (s <= L_km / 2 + strip_km)
    return up, down


def mass_balance(omega_mol_m2, s_km, n_km, U_ms: float, L_km: float, W_km: float, strip_km: float,
                 margin_km: float, min_points: int = 5) -> dict:
    """Upwind/downwind mass balance of a box (steady state, no chemical loss over the transit time, wind U along s):
        E = U * W_strip * (mean column in the downwind strip - mean column in the upwind strip) * M_CO   [kg s-1],
    where W_strip = W + 2 margin is the width over which the downwind strip intercepts the plume. The mean over a
    regularly sampled strip times its width equals the cross-wind integral of the column (cross-sectional flux,
    Varon et al. 2018) when the plume lies inside the strip. CO lifetime (weeks to months) is much longer than the
    transit time (hours), so loss is neglected."""
    om = np.asarray(omega_mol_m2, float)
    up, down = strips(s_km, n_km, L_km, W_km, strip_km, margin_km)
    ok_up, ok_dn = up & np.isfinite(om), down & np.isfinite(om)
    res = dict(n_up=int(ok_up.sum()), n_down=int(ok_dn.sum()), n_up_all=int(up.sum()), n_down_all=int(down.sum()))
    if res["n_up"] < min_points or res["n_down"] < min_points:
        res.update(delta_omega=np.nan, E_kg_s=np.nan)
        return res
    d = float(om[ok_dn].mean() - om[ok_up].mean())
    res.update(delta_omega=d, E_kg_s=U_ms * (W_km + 2 * margin_km) * 1e3 * d * M_CO)
    return res


def expected_delta_omega(E_kg_s, U_ms, W_strip_km):
    """Column difference (mol m-2) between the downwind and upwind strips implied by an emission rate E inside the box:
    delta_omega = E / (U W_strip M_CO), the inverse of mass_balance."""
    return np.asarray(E_kg_s, float) / (np.asarray(U_ms, float) * W_strip_km * 1e3 * M_CO)


def overpass_emission_rate(src: pd.DataFrame, t_obs_utc: pd.Timestamp, U_ms: float, s_ref_km: float,
                           profile_utc: np.ndarray) -> float:
    """Emission rate (kg s-1) whose CO reaches the downwind reference line s_ref at the time of the overpass.
    src: one row per source and UTC day with columns date (datetime64, day), s_km, D_kg (daily emission).
    A parcel crossing s_ref at t_obs left a source at s_i < s_ref at t_e = t_obs - (s_ref - s_i)/U. The source then
    emitted D(day of t_e) * profile[hour of t_e] / 3600 kg s-1, with profile = fraction of the daily emission in each
    UTC hour (24 values summing to 1). Sources at s_i >= s_ref are not counted."""
    prof = np.asarray(profile_utc, float)
    if prof.shape != (24,) or abs(prof.sum() - 1) > 1e-6 or (prof < 0).any():
        raise ValueError("profile must hold 24 non-negative hourly fractions summing to 1")
    s = src["s_km"].to_numpy(float)
    keep = s < s_ref_km
    if not keep.any():
        return 0.0
    tau = (s_ref_km - s[keep]) * 1e3 / U_ms
    te = pd.Timestamp(t_obs_utc) - pd.to_timedelta(tau, unit="s")
    same_day = te.normalize().values == pd.to_datetime(src["date"].to_numpy()[keep]).normalize().values
    rate = src["D_kg"].to_numpy(float)[keep] * prof[te.hour.values] / 3600.0
    return float(rate[same_day].sum())


def robust_sd(x) -> float:
    """1.4826 x median absolute deviation (consistent with the SD for a normal distribution)."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(1.4826 * np.median(np.abs(x - np.median(x))))


def block_bootstrap_slope(x, y, blocks, n_boot: int = 2000, seed: int = 1, alpha: float = 0.05):
    """Theil-Sen slope of y on x with a percentile interval from resampling whole blocks (e.g. weeks) with
    replacement, which keeps the serial dependence inside a block."""
    from scipy.stats import theilslopes
    x = np.asarray(x, float); y = np.asarray(y, float); b = np.asarray(blocks)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y, b = x[ok], y[ok], b[ok]
    est = theilslopes(y, x)[0]
    ub = np.unique(b); idx = {k: np.nonzero(b == k)[0] for k in ub}
    rng = np.random.default_rng(seed); out = []
    for _ in range(n_boot):
        pick = np.concatenate([idx[k] for k in rng.choice(ub, len(ub), replace=True)])
        if np.ptp(x[pick]) > 0:
            out.append(theilslopes(y[pick], x[pick])[0])
    lo, hi = np.percentile(out, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(est), float(lo), float(hi), len(x)


def point_in_circle(x, y, r, u, theta):
    """Point uniformly distributed inside a circle of centre (x, y) and radius r, from two uniform draws u, theta/2pi
    in [0, 1): radius r*sqrt(u) (the area inside radius rho grows as rho^2), angle theta in radians."""
    rho = np.asarray(r, float) * np.sqrt(np.asarray(u, float))
    return np.asarray(x, float) + rho * np.cos(theta), np.asarray(y, float) + rho * np.sin(theta)


# ============================================================== Part C: 1 km cells and systematic points
def grid_points(ix, iy, cell_m: float = 1000.0, n: int = 5):
    """Projected coordinates of the n x n systematic points of the square cell (ix, iy) of side cell_m (cell corner at
    ix * cell_m, iy * cell_m), placed at the centres of its n x n sub-squares and numbered j = 1..n*n row by row from
    the north-west corner, the order of the labelling page. Returns the arrays j, x, y."""
    s = cell_m / n
    col = np.tile(np.arange(n), n)
    row = np.repeat(np.arange(n), n)
    x = ix * cell_m + (col + 0.5) * s
    y = (iy + 1) * cell_m - (row + 0.5) * s
    return np.arange(1, n * n + 1), x, y


def cell_burned_fraction(points: pd.DataFrame, cell: str, answer: str = "answer", min_points: int = 13) -> pd.DataFrame:
    """Per cell: points labelled 0 or 1 (n01), burned points (b) and the burned fraction p = b / n01, which is NaN when
    n01 < min_points (the cell is then treated as missing). Answers 9 (cannot tell) and blanks are not labels."""
    a = pd.to_numeric(points[answer], errors="coerce")
    d = points.assign(_l=a.where(a.isin([0, 1])))
    g = d.groupby(cell)["_l"].agg(n01="count", b="sum")
    g["p"] = np.where(g.n01 >= min_points, g.b / g.n01.where(g.n01 > 0), np.nan)
    return g.reset_index()


def max_gap_days(dates, start, end) -> int:
    """Longest interval in days between consecutive clear images inside [start, end], with start and end as bounds,
    so that a season without any clear image returns end - start."""
    t0, t1 = pd.Timestamp(start), pd.Timestamp(end)
    t = sorted(d for d in pd.to_datetime(list(dates)) if t0 <= d <= t1)
    t = [t0] + t + [t1]
    return int(max((b - a).days for a, b in zip(t[:-1], t[1:])))


def clopper_pearson(x: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact two-sided 1 - alpha interval of a binomial proportion x / n (Clopper and Pearson 1934, Biometrika 26,
    404-413): beta quantiles, lower 0 when x = 0 and upper 1 when x = n."""
    from scipy.stats import beta
    lo = 0.0 if x == 0 else float(beta.ppf(alpha / 2, x, n - x + 1))
    hi = 1.0 if x == n else float(beta.ppf(1 - alpha / 2, x + 1, n - x))
    return lo, hi


def cohen_kappa(a, b) -> tuple[float, float]:
    """Observed agreement and Cohen's (1960) kappa of two raters' labels on the same items (any categories)."""
    a, b = np.asarray(a), np.asarray(b)
    po = float((a == b).mean())
    cats = np.union1d(a, b)
    pe = float(sum((a == c).mean() * (b == c).mean() for c in cats))
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def chebyshev_dilate(mask, ix, iy, d: int) -> np.ndarray:
    """For cells given by integer indices (ix, iy), True where a cell with mask True lies within d cells (Chebyshev
    distance, so d = 1 is the cell and its 8 neighbours). Only cells listed in ix, iy are returned."""
    mask, ix, iy = np.asarray(mask, bool), np.asarray(ix, int), np.asarray(iy, int)
    ox, oy = ix.min() - d, iy.min() - d
    A = np.zeros((iy.max() - oy + d + 1, ix.max() - ox + d + 1), bool)
    A[iy[mask] - oy, ix[mask] - ox] = True
    D = np.zeros_like(A)
    for dy in range(-d, d + 1):
        for dx in range(-d, d + 1):
            D |= np.roll(np.roll(A, dy, 0), dx, 1)        # margins of d empty cells: nothing wraps around
    return D[iy - oy, ix - ox]


def two_phase_total(cells: pd.DataFrame, N: dict, strata=None, year="year", stratum="stratum", a1="a1", a2="a2",
                    in2="in2") -> tuple[float, float, float]:
    """Two-phase (double sampling) estimate of a population total with an imperfect phase-1 measurement.
    Phase 1: stratified random sample of cells (strata = year x stratum), measured by a1 (e.g. burned area from the AI
    interpreter's labels); phase 2: simple random subsample of the phase-1 cells of each year, measured by a2 (labels
    after adjudication). Returns (T_A, D, T_A + D):
        T_A = sum_yh N_yh * mean(a1 over phase-1 cells of yh),
        D   = sum_y (n1_y / n2_y) * sum_{i in phase 2 of y} (N_yh(i) / n1_yh(i)) * (a2_i - a1_i),
    the double-expansion estimator of the total of a2 - a1 (each phase-2 cell weighted by the inverse of its phase-1
    and phase-2 inclusion probabilities). Cells with a1 missing are left out of phase 1 (n1 counts the rest), cells of
    phase 2 with a1 or a2 missing are left out of phase 2 (n2 counts the rest). `strata` restricts both sums to a group
    of strata; n1_y and n2_y always count the whole year, because phase 2 was drawn from all cells of the year."""
    c = cells[cells[a1].notna()]
    n1h = c.groupby([year, stratum]).size()
    n1y = c.groupby(year).size()
    p2 = c[c[in2].astype(bool) & c[a2].notna()]
    n2y = p2.groupby(year).size()
    sel = (lambda d: d) if strata is None else (lambda d: d[d[stratum].isin(strata)])
    TA = 0.0
    for (y, h), g in sel(c).groupby([year, stratum]):
        TA += N[(y, h)] * g[a1].mean()
    D = 0.0
    for (y, h), g in sel(p2).groupby([year, stratum]):
        D += (n1y[y] / n2y[y]) * (N[(y, h)] / n1h[(y, h)]) * (g[a2] - g[a1]).sum()
    return float(TA), float(D), float(TA + D)


def two_phase_bootstrap(cells: pd.DataFrame, N: dict, strata=None, n_boot: int = 1000, seed: int = 0, **kw):
    """Percentile 95% interval of T_A + D by resampling the phase-1 cells with replacement within year x stratum (each
    cell keeps its phase-2 status and values), as an approximation to the two-phase design. Returns (lo, hi, draws)."""
    year, stratum = kw.get("year", "year"), kw.get("stratum", "stratum")
    rng = np.random.default_rng(seed); groups = [g for _, g in cells.groupby([year, stratum])]
    out = np.empty(n_boot)
    for b in range(n_boot):
        bs = pd.concat([g.iloc[rng.integers(0, len(g), len(g))] for g in groups], ignore_index=True)
        try:
            out[b] = two_phase_total(bs, N, strata, **kw)[2]
        except (KeyError, ZeroDivisionError):
            out[b] = np.nan
    lo, hi = np.nanpercentile(out, [2.5, 97.5])
    return float(lo), float(hi), out
