# mock_inputs.py - synthetic inputs with a known answer for validation_S2_TROPOMI.ipynb (MOCK = True).
# Executed with exec() inside the notebook, so it reads and sets the notebook's globals. Nothing here is data.
import numpy as _np, pandas as _pd, geopandas as _gpd
from shapely.geometry import box as _box
from pyproj import Transformer as _Tr

YEARS_A = [2020, 2021]; YEARS_B = [2020]; MONTHS_B = [7, 8, 9]
MOCK_B_SCALE = 0.5                      # observed columns are built from 0.5 x the FINN emissions
MOCK_CO_SCALE_T = globals().get("MOCK_CO_SCALE_T", 15.0)   # gamma scale of record CO (t); raise it to test recovery
_MUA, _MFNR = 0.9, 0.02                 # accuracy of the synthetic Sentinel-2 map (all land-cover groups)
_r = _np.random.default_rng(99)
IN_DIR = OUT_DIR / "mock_in"
for _sub in ("data/derived", "results/tables", "data/external", "gee"):
    (IN_DIR / _sub).mkdir(parents=True, exist_ok=True)
_lon0, _lat0 = -50.3, -27.8
_utm = _Tr.from_crs(4326, 31982, always_xy=True); _geo = _Tr.from_crs(31982, 4326, always_xy=True)
_x0, _y0 = _utm.transform(_lon0, _lat0)
_ix0, _iy0 = int(_x0 // 2000) - 40, int(_y0 // 2000) - 40
_cells = _pd.DataFrame([(i, j) for i in range(_ix0, _ix0 + 80) for j in range(_iy0, _iy0 + 80)], columns=["ix", "iy"])
_cells["dominant"] = _r.choice(["grassland", "agriculture", "pasture", "forest", "plantation", "other"], len(_cells),
                               p=[0.15, 0.3, 0.05, 0.3, 0.1, 0.1])
_cells["x_c"] = (_cells.ix + 0.5) * 2000; _cells["y_c"] = (_cells.iy + 0.5) * 2000
_cells.to_csv(IN_DIR / "results/tables/recurrence_grid_2km.csv", index=False)
_pd.DataFrame({"year": YEARS_A, "finn": 1.0, "mb": [150.0, 100.0][:len(YEARS_A)], "ratio": 1.0}).to_csv(
    IN_DIR / "results/tables/mapbiomas_state.csv", index=False)       # MapBiomas totals: weights of Part A only
_pd.DataFrame({"CD_MUN": [1, 2], "NM_MUN": ["A", "B"], "AREA_KM2": [1.0, 1.0],
               "mesorregiao": ["Serrana", "Oeste Catarinense"]}).to_csv(IN_DIR / "data/external/sc_municipios_2024_atributos.csv", index=False)
# fire records: fire days in the dry months, grassland cells more often; 2.5 records per fire day and cell on average
_recs = []
for _y in sorted(set(YEARS_A) | set(YEARS_B)):
    for _d in _pd.date_range(f"{_y}-01-01", f"{_y}-12-31"):
        if _d.month not in (6, 7, 8, 9, 10, 11) or _r.random() < 0.35:
            continue
        _k = _r.poisson(25 if _d.month in (8, 9) else 8)
        _c = _cells.sample(_k, weights=_np.where(_cells.dominant == "grassland", 5.0, 1.0), random_state=int(_r.integers(1e9)))
        for _row in _c.itertuples():
            _xx = (_row.ix + _r.random()) * 2000; _yy = (_row.iy + _r.random()) * 2000
            _lo, _la = _geo.transform(_xx, _yy)
            _recs.append(dict(year=_y, sensor="MODIS+VIIRS", version="v2.5", DAY=_d.dayofyear, LONGI=round(_lo, 4),
                              LATI=round(_la, 4), AREA=_r.choice([140625.0, 1e6]), CO=_r.gamma(2.0, MOCK_CO_SCALE_T), CD_MUN=1))
_R = _pd.DataFrame(_recs)
_R.to_csv(IN_DIR / "data/derived/finn_sc_records_2003_2025.csv.gz", index=False)
# GFAS: 0.35 x FINN CO aggregated to 0.1 degree cells
_g = _R.assign(date=_pd.to_datetime(_R.year.astype(str) + "-01-01") + _pd.to_timedelta(_R.DAY - 1, unit="D"),
               lat=(_np.floor(_R.LATI * 10) / 10 + 0.05).round(3), lon=(_np.floor(_R.LONGI * 10) / 10 + 0.05).round(3))
_g = _g.groupby(["date", "lat", "lon"]).CO.sum().mul(1000 * 0.35).rename("CO_kg").reset_index()
_g["date"] = _g.date.dt.strftime("%Y-%m-%d")
_g.to_csv(IN_DIR / "data/external/gfas_v12_CO_daily_cells_2018_2025.csv.gz", index=False)
_gpd.GeoDataFrame({"NM_MUN": ["box"]}, geometry=[_box(-56, -32, -45, -24)], crs=4326).to_file(
    IN_DIR / "gee/SC_municipios_2024_simplified.gpkg", driver="GPKG")


def _cell_rng(year, ix, iy):
    return _np.random.default_rng(abs(hash((int(year), int(ix), int(iy)))) % (2 ** 32))


def _s2_map(row):
    """mapped Sentinel-2 burned area of a cell (m2): 30% of the FINN area if detected, rare scars otherwise"""
    g = _cell_rng(row.year, row.ix, row.iy)
    if row.finn_area_m2 > 0:
        return min(0.3 * row.finn_area_m2 * g.lognormal(0, 0.4), 4e6)
    return g.gamma(2, 2e4) if g.random() < 0.05 else 0.0


def mock_a_stats(sample):
    d = sample.copy()
    d["s2_burned_m2"] = d.apply(_s2_map, axis=1)
    d["mb_burned_m2"] = d.s2_burned_m2 * 0.35
    d["cell_m2"] = 4e6
    d["nobs_x_m2"] = 12 * d.cell_m2
    return d[["cell_id", "s2_burned_m2", "mb_burned_m2", "nobs_x_m2", "cell_m2"]]


def mock_a_labels(s):
    rows = []
    for lc in s.lc.unique():
        for _ in range(120):
            rows.append(dict(lc=lc, map_burned=1, label=int(_r.random() < _MUA)))
            rows.append(dict(lc=lc, map_burned=0, label=int(_r.random() < _MFNR)))
    return _pd.DataFrame(rows)


def mock_a_truth(frame):
    f = frame.copy()
    m = f.apply(_s2_map, axis=1)
    tru = m * _MUA + (4e6 - m) * _MFNR
    return dict(finn_over_s2=round(f.finn_area_m2.sum() / tru.sum(), 3),
                mb_over_s2=round((0.35 * m).sum() / tru.sum(), 3),
                s2_share_without_finn=round(tru[~f.detected].sum() / tru.sum(), 3))


# Part A, design v3: a latent burned state for each FINN point (probability by land-cover group), MapBiomas mapping
# 30% of the burned FINN points and 2% of the unburned ones, MapBiomas points of which 85% show a scar, and 5% of the
# points that cannot be labelled. Known answers in MOCK_TRUTH_A (population values for the FINN share).
_P_BURN = {"grassland": 0.40, "crops and pasture": 0.15, "forest and plantation": 0.10}
_MOCK_LATENT = {}
MOCK_TRUTH_A = {}


def mock_a3(pf, years, grid, lc_groups):
    pf = pf.copy()
    u = _r.random(len(pf))
    burned = u < pf.lc.map(_P_BURN).to_numpy()
    _MOCK_LATENT.update(dict(zip(pf.point_id, burned.astype(int))))
    pf["mb_burned"] = np.where(burned, _r.random(len(pf)) < 0.30, _r.random(len(pf)) < 0.02).astype(int)
    pf["mb_month"] = np.where(pf.mb_burned == 1, pf.date.dt.month, 0)
    fr = grid[grid.dominant.isin(lc_groups)].sample(len(years) * N_MB, replace=True, random_state=1)
    lon, lat = to_geo.transform((fr.ix.to_numpy() + _r.random(len(fr))) * 2000, (fr.iy.to_numpy() + _r.random(len(fr))) * 2000)
    pm = _pd.DataFrame({"lon": lon, "lat": lat, "year": np.repeat(years, N_MB), "mb_month": _r.integers(7, 10, len(fr))})
    x = RA.groupby("stratum").AREA.sum()
    p = RA.groupby("stratum").lc.first().map(_P_BURN)
    MOCK_TRUTH_A.update(finn_share_burned=round(float((x * p).sum() / x.sum()), 3), mapbiomas_ua=0.85,
                        burned_finn_not_mapped=0.70)
    return pf, pm


def mock_a3_labels(key):
    k = key.copy()
    lab = np.where(k.source == "FINN", k.point_id.map(_MOCK_LATENT), (_r.random(len(k)) < 0.85).astype(int)).astype(float)
    lab[_r.random(len(k)) < 0.05] = np.nan
    k["label"] = lab
    return k


# A3 in mock mode: the labelling table and synthetic filmstrip PNGs (200 px frames, a yellow ring in the middle),
# half stacked vertically and half side by side, so A3b is tested on both layouts; some points have fewer than 2 images
def mock_filmstrips(all_, fs_dir, to_fill, max_frames):
    from PIL import Image as _Im, ImageDraw as _Dr
    fs_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for j, r in enumerate(all_.itertuples()):
        n = int(_r.integers(0, max_frames + 1)) if j % 10 == 0 else int(_r.integers(3, 13))
        days = sorted({(r.anchor + _pd.Timedelta(days=int(d))).strftime("%Y-%m-%d") for d in _r.integers(-30, 45, n)})
        n = len(days)
        if n >= 2:
            fr = []
            for k in range(n):
                im = _Im.new("RGB", (200, 200), tuple(int(c) for c in _r.integers(40, 200, 3)))
                _Dr.Draw(im).ellipse((95, 95, 105, 105), outline=(255, 255, 0), width=2)
                fr.append(im)
            vert = j % 2 == 0
            out = _Im.new("RGB", (200, 200 * n) if vert else (200 * n, 200))
            for k, im in enumerate(fr):
                out.paste(im, (0, 200 * k) if vert else (200 * k, 0))
            out.save(fs_dir / f"{r.point_id}.png")
        rows.append(dict(point_id=r.point_id, n_images=n, dates=" ".join(days), url="", label=""))
    _pd.DataFrame(rows).to_csv(to_fill, index=False)


# ERA5 table in the layout of the B_era5_<year>.csv exports (Earth Engine ECMWF/ERA5/HOURLY, box means): a wind of
# random direction and 3-8 m/s, the same at 100 m and 850 hPa, a boundary layer of 1200 m and a surface at 900 m
def mock_era5_table(h0):
    rows = []
    for _y in YEARS_B:
        _days = _pd.date_range(f"{_y}-01-01", f"{_y}-12-31")
        for _d in _days[_days.month.isin(MONTHS_B)]:
            _dir, _spd = _r.uniform(0, 360), _r.uniform(3, 8)
            _u, _v = _spd * _np.sin(_np.radians(_dir)), _spd * _np.cos(_np.radians(_dir))
            for _h in (h0, h0 + 1):
                rows.append(dict(t_ms=int((_d + _pd.Timedelta(hours=_h)).value // 10 ** 6),
                                 u_component_of_wind_100m=_u, v_component_of_wind_100m=_v,
                                 u_component_of_wind_850hPa=_u, v_component_of_wind_850hPa=_v,
                                 boundary_layer_height=1200.0, surface_pressure=1013.0 * _np.exp(-900 / 8000) * 100,
                                 temperature_2m=288.0, temperature_850hPa=284.0, geopotential=900 * 9.80665))
    return _pd.DataFrame(rows)


_p = _np.exp(-0.5 * ((_np.arange(24) - 17.0) / 2.5) ** 2); MOCK_GOES_PROFILE = _p / _p.sum()


def make_mock_tropomi(inv):
    """columns = background + noise + plumes of MOCK_B_SCALE x the FINN sources inside the box (flat profile);
    each plume is 20 km wide and carries its emission downwind, so its flux through any cross-section is exact"""
    rows = []
    for r in inv.itertuples():
        t_obs = r.date + _pd.to_timedelta(T_OBS_H, unit="h")
        sd = FN[FN.date.isin([r.date, r.date - _pd.Timedelta(days=1)])].copy()
        sd["s_km"], sd["n_km"] = vm.wind_frame(sd.x, sd.y, r.u, r.v)
        bx = sd[(sd.s_km.abs() <= L_KM / 2) & (sd.n_km.abs() <= W_KM / 2)]
        s, n = vm.wind_frame(CELLS.x.values, CELLS.y.values, r.u, r.v)
        om = 0.035 + 2e-6 * CELLS.x.values + _r.normal(0, 4e-4, len(CELLS))
        for src in bx.itertuples():
            tau = (L_KM / 2 + STRIP_KM / 2 - src.s_km) * 1e3 / r.U
            te = t_obs - _pd.Timedelta(seconds=tau)
            if te.normalize() != src.date:
                continue
            e = MOCK_B_SCALE * src.D_kg / 86400.0
            hit = (s > src.s_km) & (_np.abs(n - src.n_km) <= 10.0)
            om = om + _np.where(hit, e / (r.U * 20e3 * vm.M_CO), 0.0)
        keep = _r.random(len(CELLS)) > 0.2                                   # 20% of cells without a valid column
        rows.append(_pd.DataFrame({"cell": CELLS.cell.values[keep], "t_ms": int(t_obs.value // 1e6),
                                   "mean": om[keep], "count": 80}))
    return _pd.concat(rows, ignore_index=True)


print("MOCK inputs written to", IN_DIR, "| records", len(_R), "| GFAS cell-days", len(_g))


# Part C, 1 km cells in the season: MapBiomas burned fraction in 35% of the cells with FINN area and in 0.3% of the
# others, a latent burned fraction for every cell (by stratum, _c_ptrue), 25 points per sampled cell labelled from it,
# 5% of the answers 9. MOCK_TRUTH_C: expected burned area of the population (km2) and FINN area, per year.
YEARS_C = [2020, 2021]
MOCK_TRUTH_C = {}


def _c_ptrue(stratum, finn_km2):
    if stratum == "S2":
        return min(0.9, 0.04 + 0.15 * finn_km2)
    return {"S1": 0.20, "S3a": 0.12, "S3b": 0.08, "S4a": 0.02, "S4b": 0.005, "S5g": 0.003, "S5o": 0.0005}[stratum]


def mock_c_mb(cells, fc, years):
    out = {}
    for y in years:
        f = cells.merge(fc[fc.year == y][["ix", "iy", "finn_km2"]], on=["ix", "iy"], how="left").fillna({"finn_km2": 0.0})
        u = _r.random(len(f))
        m = f[np.where(f.finn_km2 > 0, u < 0.35, u < 0.003)]
        out[y] = _pd.DataFrame({"x": (m.ix + 0.5) * CELL_M, "y": (m.iy + 0.5) * CELL_M,
                                "mb_frac": _r.uniform(0.01, 0.2, len(m))})
    return out


def mock_c_truth(pop_cells, y):
    p = np.array([_c_ptrue(s, f) for s, f in zip(pop_cells.stratum, pop_cells.finn_km2)])
    MOCK_TRUTH_C[y] = dict(burned_km2=round(float(p.sum() * CELL_M ** 2 / 1e6), 2),
                           finn_km2=round(float(pop_cells.finn_km2.sum()), 2))


def mock_c_labels(kc):
    rows = []
    for r in kc.itertuples():
        lab = (_r.random(GRID_N ** 2) < _c_ptrue(r.stratum, r.finn_km2)).astype(int)
        rows += [dict(year=r.year, k=r.k, point=j, answer=9 if _r.random() < 0.05 else int(v)) for j, v in enumerate(lab, 1)]
    return _pd.DataFrame(rows)


def mock_c_filmstrips(kc, fs_dir, dates_file, pts, pts_file):
    from PIL import Image as _Im
    fs_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in kc.itertuples():
        n = int(_r.integers(1, 30))
        days = sorted({(_pd.Timestamp(f"{r.year}-05-01") + _pd.Timedelta(days=int(d))).strftime("%Y-%m-%d")
                       for d in _r.integers(0, 228, n)})
        parts = []
        if len(days) >= 2:
            for a in range(0, len(days), FRAMES_PER_PNG):
                sub = days[a:a + FRAMES_PER_PNG]
                out = _Im.new("RGB", (PX_C, PX_C * len(sub)))
                for q in range(len(sub)):
                    out.paste(_Im.new("RGB", (PX_C, PX_C), tuple(int(c) for c in _r.integers(40, 200, 3))), (0, PX_C * q))
                name = f"{r.cid}_{a // FRAMES_PER_PNG}.png"
                out.save(fs_dir / name); parts.append(name)
        rows.append(dict(cid=r.cid, n_clear=len(days), n_images=len(days), clear_dates=" ".join(days),
                         dates=" ".join(days), parts=" ".join(parts)))
    _pd.DataFrame(rows).to_csv(dates_file, index=False)
    pm = pts.copy()
    pm["mb_month"] = np.where(_r.random(len(pm)) < 0.03, 8, 0)
    pm.to_csv(pts_file, index=False)
