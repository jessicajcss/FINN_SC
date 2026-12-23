#!/usr/bin/env python3
"""a25 - FINN against CAMS GFAS v1.2 on the same 0.1 degree cells and days, 2012-2025 (test of the area term).

GFAS derives the dry matter burned from MODIS fire radiative power, without a burned-area term (ADS dataset
cams-global-fire-emissions-gfas, version 1.2: MODIS Terra and Aqua, 1 Jan 2003 to 31 Dec 2025, daily, 0.1 deg,
kg m-2 s-1; ECMWF GFAS v1.2 documentation). Its conversion factors were fitted to GFED3.1 (Kaiser et al., 2012), so
the comparison is a partly independent test of the FINN area term.

Input: data/external/raw/gfas_v12_SC/box/gfas_v12_SC_box_YYYYMM.nc, written by
notebooks/gfas_check/GFAS_SC_2012_2025.ipynb (run by the authors): daily fields of the 38 x 59 cells of the SC box
(the box of the FINN gridded check, results/FINN_check/grid/), dated by UTC day (ADS time stamps corrected by the offset measured in the notebook).
Variables: CO2, CO, PM25, DM_rate (GFAS combustion rate), optionally OC, BC, C_burnt, FRP, frac_observed.

Method
- Cells: a FINN record belongs to the cell [edge, edge + 0.1 deg) that holds its coordinate, computed in integer
  thousandths of a degree (the coordinates are given to 0.001 deg), so points on a cell edge go to the cell to their
  north / east. Interior cells lie entirely inside SC; their fractions come from results/FINN_check/grid/
  grid_cells_SC.csv (ESRI:102033 equal-area intersection with the IBGE 2024 mesh), recomputed if the GFAS grid differs.
- State totals: GFAS = sum of flux x cell area (sphere, R = 6371 km) x area fraction in SC x 86400 s; FINN = all
  records inside SC (point in polygon), as in the State series.
- Same cells: interior cells only (exact for both products).
- Same days: only days with a GFAS field; for 2024-2025 also only days with an NRT file (results/FINN_check/out/
  nrt_coverage.csv). GFAS fields are means of the UTC day; the time reference of the FINN field DAY is not stated in
  the FINN v2.5 README (Wiedinmyer and Emmons, 2024), so the day of a fire detected near midnight can differ by one
  day between the two products; monthly and annual sums are not affected beyond the first and last day.
- Dry matter: FINN DM = AREA x BMASS; GFAS DM = DM_rate, used as dry matter only if the GFAS CO2/DM_rate ratio lies
  within 10% of the FINN CO2/DM ratio of the same year (CO2 emitted per kg of dry matter); otherwise DM is reported as
  not comparable.
- Detection source: GFAS v1.2 uses MODIS only, so FINN MODIS (2012-2023) is the like-for-like detection source and
  FINN MODIS+VIIRS is the inventory.
Outputs: results/tables/gfas_vs_finn_annual.csv, gfas_vs_finn_monthly.csv, gfas_vs_finn_summary.csv;
log results/logs/a25_gfas_vs_finn.txt.
"""
import re
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr
from _setup import ROOT, TAB, Log, load_records

L = Log("a25_gfas_vs_finn")
RAW = ROOT / "data" / "external" / "raw" / "gfas_v12_SC"
GRID_CSV = ROOT / "results" / "FINN_check" / "grid" / "grid_cells_SC.csv"
NRT_COV = ROOT / "results" / "FINN_check" / "out" / "nrt_coverage.csv"
R_EARTH = 6371000.0
SPECIES = {"CO2": "CO2", "CO": "CO", "PM25": "PM25", "DM": "DM_rate"}     # FINN column -> GFAS variable
EQUAL_AREA = "+proj=aea +lat_1=-5 +lat_2=-42 +lat_0=-32 +lon_0=-60 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs"


def cell_area_m2(lat_c, d=0.1):
    la1, la2 = np.radians(lat_c - d / 2), np.radians(lat_c + d / 2)
    return R_EARTH ** 2 * np.radians(d) * np.abs(np.sin(la2) - np.sin(la1))


def cell_of(lat, lon):
    """Centre (rounded to 0.01) of the 0.1 deg cell [edge, edge + 0.1) holding each point."""
    lc = np.floor(np.rint(np.asarray(lat) * 1000) / 100)
    oc = np.floor(np.rint(np.asarray(lon) * 1000) / 100)
    return np.round(lc / 10 + 0.05, 2), np.round(oc / 10 + 0.05, 2)


def fractions(lat, lon):
    g = pd.read_csv(GRID_CSV)
    g["lat"], g["lon"] = g.lat.round(2), g.lon.round(2)
    LA, LO = np.meshgrid(np.round(lat, 2), np.round(lon, 2), indexing="ij")
    k = pd.DataFrame({"lat": LA.ravel(), "lon": LO.ravel()}).merge(g[["lat", "lon", "interior", "frac_SC"]],
                                                                    on=["lat", "lon"], how="left")
    if k.frac_SC.isna().any() or len(g) != k.frac_SC.notna().sum():
        L("GFAS grid differs from grid_cells_SC.csv: fractions recomputed from the IBGE 2024 mesh")
        import geopandas as gpd
        from shapely.geometry import box
        from _setup import read_shapefile
        mun = read_shapefile().to_crs(4326)
        sc = mun.union_all() if hasattr(mun, "union_all") else mun.unary_union
        sce = gpd.GeoSeries([sc], crs=4326).to_crs(EQUAL_AREA).iloc[0]
        ce = gpd.GeoSeries([box(x - 0.05, y - 0.05, x + 0.05, y + 0.05) for y, x in zip(LA.ravel(), LO.ravel())],
                           crs=4326).to_crs(EQUAL_AREA)
        inside = ce.within(sce).values
        frac = np.where(inside, 1.0, 0.0)
        edge = ce.intersects(sce).values & ~inside
        frac[edge] = ce[edge].intersection(sce).area.values / ce[edge].area.values
        k["interior"], k["frac_SC"] = inside, frac
    return (k.frac_SC.values.reshape(LA.shape), k.interior.astype(bool).values.reshape(LA.shape), LA, LO)


# ---------------------------------------------------------------- GFAS
import xarray as xr
files = sorted(RAW.glob("box/gfas_v12_SC_box_*.nc"))
if not files:
    raise SystemExit(f"no GFAS box files in {RAW / 'box'}; run notebooks/gfas_check/GFAS_SC_2012_2025.ipynb first")
L(f"GFAS box files: {len(files)} ({files[0].name} to {files[-1].name})")
rows, cells = [], None
for f in files:
    with xr.open_dataset(f) as ds:
        if cells is None:
            frac, inter, LA, LO = fractions(ds.lat.values, ds.lon.values)
            area = cell_area_m2(LA)
            cells = dict(lat=ds.lat.values, lon=ds.lon.values)
            L(f"box {LA.shape[0]} x {LA.shape[1]} cells; {int(inter.sum())} interior; "
              f"area inside SC from the fractions {float((frac * area).sum()) / 1e6:,.0f} km2")
        days = pd.DatetimeIndex(ds.time.values)
        for v in [v for v in SPECIES.values() if v in ds]:
            x = ds[v].values.astype("float64") * 86400.0 * area           # kg per cell and day
            ok = ~np.isnan(x).all(axis=(1, 2))
            st = np.nansum(x * frac, axis=(1, 2)) / 1000.0                   # t
            it = np.nansum(x * inter, axis=(1, 2)) / 1000.0
            for t, a, b, o in zip(days, st, it, ok):
                rows.append(dict(date=t.normalize(), var=v, gfas_State=a if o else np.nan,
                                 gfas_interior=b if o else np.nan))
G = pd.DataFrame(rows).pivot_table(index="date", columns="var", values=["gfas_State", "gfas_interior"])
G.columns = [f"{a}_{b}" for a, b in G.columns]
gdays = G.index[G[f"gfas_State_{SPECIES['CO2']}"].notna()]
L(f"GFAS days with data: {len(gdays)}; by year: {pd.Series(gdays.year).value_counts().sort_index().to_dict()}")

# ---------------------------------------------------------------- FINN
miss = pd.Series(dtype="datetime64[ns]")
if NRT_COV.is_file():
    cov = pd.read_csv(NRT_COV, parse_dates=["date"])
    miss = cov.loc[cov["locations"].fillna("").str.strip() == "", "date"]
L(f"NRT days without a file (excluded in 2024-2025): {len(miss)}")
interior_set = set(zip(np.round(LA[inter], 2), np.round(LO[inter], 2)))


def finn_daily(product):
    r = load_records(product)
    r = r[r.year.between(2012, 2025)].copy()
    r["DM"] = r.AREA * r.BMASS / 1000.0                                      # t
    r["date"] = pd.to_datetime(r.year.astype(str) + "-01-01") + pd.to_timedelta(r.DAY - 1, unit="D")
    la, lo = cell_of(r.LATI.values, r.LONGI.values)
    r["interior"] = [(a, b) in interior_set for a, b in zip(la, lo)]
    sp = list(SPECIES)
    st = r.groupby("date")[sp].sum().add_prefix(f"{product}_State_")
    it = r[r.interior].groupby("date")[sp].sum().add_prefix(f"{product}_interior_")
    return st.join(it, how="outer").fillna(0.0)


F = finn_daily("MV").join(finn_daily("MODIS"), how="outer")
D = G.join(F, how="left").fillna({c: 0.0 for c in F.columns})
D = D[D.index.isin(gdays)]
nrt_years = D.index.year >= 2024
D = D[~(nrt_years & D.index.isin(pd.DatetimeIndex(miss)))]
for c in [c for c in D.columns if c.startswith("MODIS_")]:
    D.loc[D.index.year >= 2024, c] = np.nan                                # no MODIS-only FINN after 2023
D["year"], D["month"] = D.index.year, D.index.month

# ---------------------------------------------------------------- annual and monthly tables
def table(by):
    agg = D.groupby(by).sum(min_count=1)
    agg.insert(0, "days", D.groupby(by).size())
    for sp, gv in SPECIES.items():
        for scope in ("State", "interior"):
            g = agg.get(f"gfas_{scope}_{gv}")
            if g is None:
                continue
            for prod in ("MV", "MODIS"):
                agg[f"ratio_FINN_{prod}_over_GFAS_{scope}_{sp}"] = agg[f"{prod}_{scope}_{sp}"] / g
    if f"gfas_State_{SPECIES['DM']}" in agg:
        agg["GFAS_CO2_per_DM"] = agg[f"gfas_State_{SPECIES['CO2']}"] / agg[f"gfas_State_{SPECIES['DM']}"]
        agg["FINN_MV_CO2_per_DM"] = agg.MV_State_CO2 / agg.MV_State_DM
    return agg


A = table("year")
M = table(["year", "month"])
dm_ok = None
if "GFAS_CO2_per_DM" in A:
    rel = (A.GFAS_CO2_per_DM / A.FINN_MV_CO2_per_DM - 1).abs()
    dm_ok = bool((rel < 0.10).all())
    L(f"CO2 per kg of dry matter: GFAS {A.GFAS_CO2_per_DM.min():.3f}-{A.GFAS_CO2_per_DM.max():.3f}, "
      f"FINN {A.FINN_MV_CO2_per_DM.min():.3f}-{A.FINN_MV_CO2_per_DM.max():.3f}; GFAS combustion rate read as dry matter: "
      f"{dm_ok}")
    if not dm_ok:
        for t in (A, M):
            t.drop(columns=[c for c in t.columns if c.endswith("_DM")], inplace=True)
A.to_csv(TAB / "gfas_vs_finn_annual.csv")
M.to_csv(TAB / "gfas_vs_finn_monthly.csv")

# ---------------------------------------------------------------- summary
full = A.index[A.days >= 365 - 40]      # years with most days (2024 loses its 40 NRT days)
S = []
for sp in SPECIES:
    if sp == "DM" and not dm_ok:
        continue
    for prod, yrs in (("MV", [y for y in full if y <= 2025]), ("MODIS", [y for y in full if y <= 2023])):
        for scope in ("State", "interior"):
            c = f"ratio_FINN_{prod}_over_GFAS_{scope}_{sp}"
            if c not in A or not yrs:
                continue
            r = A.loc[yrs, c]
            row = dict(species=sp, finn=prod, scope=scope, years=f"{min(yrs)}-{max(yrs)}", n_years=len(yrs),
                       ratio_median=r.median(), ratio_min=r.min(), ratio_max=r.max())
            a, b = A.loc[yrs, f"{prod}_{scope}_{sp}"], A.loc[yrs, f"gfas_{scope}_{SPECIES[sp]}"]
            row["spearman_annual"], row["spearman_annual_p"] = spearmanr(a, b)
            mm = M[M.index.get_level_values(0).isin(yrs)]
            a, b = mm[f"{prod}_{scope}_{sp}"], mm[f"gfas_{scope}_{SPECIES[sp]}"]
            row["spearman_monthly"], row["spearman_monthly_p"] = spearmanr(a, b)
            row["pearson_log_monthly"] = pearsonr(np.log10(a + 1e-3), np.log10(b + 1e-3))[0]
            dd = D[D.year.isin(yrs)]
            a, b = dd[f"{prod}_{scope}_{sp}"], dd[f"gfas_{scope}_{SPECIES[sp]}"]
            k = (a > 0) | (b > 0)
            row["daily_days_with_fire"] = int(k.sum())
            row["spearman_daily"] = spearmanr(a[k], b[k])[0]
            S.append(row)
S = pd.DataFrame(S)
S.to_csv(TAB / "gfas_vs_finn_summary.csv", index=False)
pd.set_option("display.width", 220)
L(S.round(3).to_string(index=False))
L("\nannual ratios FINN/GFAS, State, CO2 (MV; MODIS):")
cols = [c for c in ("days", "ratio_FINN_MV_over_GFAS_State_CO2", "ratio_FINN_MODIS_over_GFAS_State_CO2",
                    "ratio_FINN_MV_over_GFAS_interior_CO2", "ratio_FINN_MV_over_GFAS_State_DM",
                    "ratio_FINN_MODIS_over_GFAS_State_DM") if c in A]
L(A[cols].round(3).to_string())
L.save()
