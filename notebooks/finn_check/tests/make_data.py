"""Synthetic NCAR ACOM and GDEX trees for an offline test of FINN_2024_2025_NRT_vs_v291_colab.ipynb.
The SC records are the archived FINN_SC records (converted back to raw units); global rows are random points outside SC."""
import gzip, shutil, sys
from pathlib import Path
import numpy as np, pandas as pd

T = Path(sys.argv[1]); SRC = Path("/tmp/claude-0/c20/FINN_SC/data")
rng = np.random.default_rng(1)
MM = {"CO2": 44.01, "CO": 28.01, "CH4": 16.04, "SO2": 64.07, "NH3": 17.03}
KG = ["BC", "OC", "PM25", "PM10", "NOXasNO", "NMOC"]
COLS = ["DAY", "POLYID", "FIREID", "GENVEG", "LATI", "LONGI", "AREA", "BMASS", "CO2", "CO", "CH4", "NMOC", "NOXasNO",
        "SO2", "NH3", "PM25", "PM10", "OC", "BC"]

# synthetic "archived" SC records 2023-2025 inside the 16 test rectangles (lon -53..-49, lat -29..-25.67)
rows = []
pid = fid = 0
EF = {"CO2": 1686, "CO": 63, "CH4": 2, "NMOC": 28, "NOXasNO": 3.9, "SO2": 0.9, "NH3": 0.56, "PM25": 7.2, "PM10": 8.5,
      "OC": 2.6, "BC": 0.37}
for y in (2023, 2024, 2025):
    for day in range(1, (366 if y == 2024 else 365) + 1):
        lam = 8 + 30 * np.exp(-((day - 225) / 30.0) ** 2)
        for _ in range(rng.poisson(lam)):
            pid += 1
            lon0, lat0 = rng.uniform(-52.95, -49.05), rng.uniform(-28.95, -25.7)
            if rng.random() < 0.05:
                lon0, lat0 = -50.0 + 0.0005 * rng.standard_normal(), -27.5 + 0.0005 * rng.standard_normal()  # static source
            for _d in range(rng.integers(1, 4)):
                fid += 1
                lon, lat = round(lon0 + 0.004 * _d, 3) + 0.0003, round(lat0 + 0.003 * _d, 3) - 0.0003   # never on a 0.1-degree or rectangle edge
                for gv in rng.choice([1, 2, 3, 4, 9], size=rng.integers(1, 3), replace=False):
                    area = rng.uniform(5e4, 7e5); bm = {1: 0.55, 2: 1.9, 3: 1.7, 4: 1.5, 9: 0.6}[int(gv)]
                    r = dict(year=y, DAY=day, POLYID=pid, FIREID=fid, GENVEG=int(gv), LONGI=lon, LATI=lat, AREA=area,
                             BMASS=bm)
                    for k, e in EF.items():
                        r[k] = e * area * bm / 1e6     # t
                    rows.append(r)
ar = pd.DataFrame(rows)
ar["sensor"], ar["version"] = "MODIS+VIIRS", "v2.5.1"
ar = ar[~((ar.year == 2024) & (pd.to_datetime("2024-01-01") + pd.to_timedelta(ar.DAY - 1, unit="D")).isin(
    pd.to_datetime(["2024-02-24"] + [f"2024-07-{d:02d}" for d in range(9, 19)])))]   # nothing on part of the NRT gap

def raw(df, f=1.0):
    d = df[COLS].copy()
    for c, m in MM.items():
        d[c] = d[c] * f * 1e6 / m
    for c in KG:
        d[c] = d[c] * f * 1000
    return d


def glob_rows(day, n=60):
    g = pd.DataFrame({c: rng.random(n) for c in COLS})
    g["DAY"] = day; g["POLYID"] = rng.integers(10**6, 2 * 10**6, n); g["FIREID"] = rng.integers(10**6, 2 * 10**6, n)
    g["GENVEG"] = rng.integers(1, 6, n); g["LATI"] = rng.uniform(-10, 0, n); g["LONGI"] = rng.uniform(-70, -60, n)
    g["AREA"] = rng.uniform(1e4, 1e6, n); g["BMASS"] = rng.uniform(0.3, 2, n)
    return g


def write(df, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt") as f:
        f.write(", ".join(COLS) + "\n")
        for row in df[COLS].itertuples(index=False):
            f.write(",".join(("%d" % v) if k < 4 else ("%.10g" % v) for k, v in enumerate(row)) + "\n")


miss = (["2024-02-24"] + [f"2024-07-{d:02d}" for d in range(9, 19)] + [f"2024-07-{d:02d}" for d in range(25, 32)]
        + ["2024-08-01", "2024-08-07", "2024-08-08", "2024-08-09"] + [f"2024-09-{d:02d}" for d in range(9, 16)]
        + [f"2024-09-{d:02d}" for d in range(26, 31)] + [f"2024-11-{d:02d}" for d in range(4, 10)]
        + ["2025-04-29", "2025-11-14"])
miss = set(pd.to_datetime(miss))
acom = T / "www/acom/finn_emis_txt"
for y in (2024, 2025):
    a = ar[ar.year == y]
    for d in pd.date_range(f"{y}-01-01", f"{y}-12-31"):
        if d in miss:
            continue
        doy = d.dayofyear
        df = pd.concat([raw(a[a.DAY == doy]), glob_rows(doy)], ignore_index=True)
        name = f"FINNv2.5.1_modvrs_nrt_GEOSCHEM_{d:%Y%m%d}.txt.gz"
        write(df, acom / f"FINN2nrt_{y}" / name)
        if y == 2024 and d.month <= 3 and d.day <= 5:
            shutil.copy(acom / f"FINN2nrt_{y}" / name, (acom / "2024_FINNv2_txt").mkdir(parents=True, exist_ok=True)
                        or acom / "2024_FINNv2_txt" / name)
# final v2.5.1 Jan-Apr 2024: x0.87, 3% of rows dropped, 24 Feb = copy of 23 Feb
a = ar[(ar.year == 2024) & (ar.DAY <= 121)]
a = a[rng.random(len(a)) > 0.03]
for d in pd.date_range("2024-01-01", "2024-04-30"):
    doy = d.dayofyear
    src = a[a.DAY == (doy - 1 if d == pd.Timestamp("2024-02-24") else doy)].assign(DAY=doy)
    write(pd.concat([raw(src, 0.87), glob_rows(doy, 20)], ignore_index=True),
          acom / "2024_FINNv2final/eachfire_txt" / f"FINNv2.5.1_modvrs_GEOSCHEM_{d:%Y%m%d}_c20250318.txt.gz")
    if doy == 1:
        write(glob_rows(1, 5), acom / "2024_FINNv2final/eachfire_txt" / f"FINNv2.5.1_modvrs_MOZART_{d:%Y%m%d}_c20250318.txt.gz")
# GDEX: v2.9.1 2024 annual (x0.9 + the 2025 records of the missing dates; FIREID/POLYID swapped), 2025 monthly (x1.05),
# 2023 annual (x0.95); a MOZART file and an .nc to be ignored
gd = T / "www/gdex/d312009"
a24 = ar[ar.year == 2024]
a25 = ar[ar.year == 2025].copy()
a25["date"] = pd.to_datetime("2025-01-01") + pd.to_timedelta(a25.DAY - 1, unit="D")
add = a25[a25.date.dt.strftime("%m-%d").isin({d.strftime("%m-%d") for d in miss if d.year == 2024})].copy()
add["DAY"] = pd.to_datetime("2024-" + add.date.dt.strftime("%m-%d")).dt.dayofyear
v24 = pd.concat([raw(a24, 0.9), raw(add, 0.9)] + [glob_rows(k, 30) for k in range(1, 367)], ignore_index=True)
v24 = v24.rename(columns={"FIREID": "POLYID", "POLYID": "FIREID"})
write(v24, gd / "2024_eachfire_modisviirs/FINNv2.9.1_modvrs_GEOSCHEM_2024_c20261020.txt.gz")
write(glob_rows(1, 5), gd / "2024_eachfire_modisviirs/FINNv2.9.1_modvrs_MOZART_2024_c20261020.txt.gz")
(gd / "2024_eachfire_modisviirs/FINNv2.9.1_modvrs_2024_0.1deg.nc").write_bytes(b"x")
for mth in range(1, 13):
    days = pd.date_range(f"2025-{mth:02d}-01", periods=pd.Timestamp(f"2025-{mth:02d}-01").days_in_month)
    sub = ar[(ar.year == 2025) & ar.DAY.isin(days.dayofyear)]
    write(pd.concat([raw(sub, 1.05)] + [glob_rows(k, 30) for k in days.dayofyear], ignore_index=True),
          gd / f"2025_eachfire_modisviirs/FINNv2.9.1_modvrs_GEOSCHEM_2025{mth:02d}_c20261020.txt.gz")
write(pd.concat([raw(ar[ar.year == 2023], 0.95)] + [glob_rows(k, 10) for k in range(1, 366)], ignore_index=True),
      gd / "2023_eachfire_modisviirs/FINNv2.9.1_modvrs_GEOSCHEM_2023_c20261020.txt.gz")
# inputs
inp = T / "drive/FINN_check/inputs"; inp.mkdir(parents=True, exist_ok=True)
for p in (SRC / "inputs").glob("SC_Municipios_2024.*"):
    if p.suffix != ".cpg":
        shutil.copy(p, inp / p.name)
ar.to_csv(inp / "finn_sc_records_2003_2025.csv.gz", index=False)
import geopandas as gpd
mun = gpd.read_file(inp / "SC_Municipios_2024.shp", encoding="cp1252")[["CD_MUN", "NM_MUN"]]
names = ["Serrana", "Oeste Catarinense", "Norte Catarinense", "Vale do Itajaí", "Grande Florianópolis", "Sul Catarinense"]
mun["mesorregiao"] = [names[int(c) % 6] for c in mun.CD_MUN]
mun.loc[[0, 1], "NM_MUN"] = ["Lages", "São Joaquim"]
mun.loc[[0, 1], "mesorregiao"] = "Serrana"
g = gpd.read_file(inp / "SC_Municipios_2024.shp", encoding="cp1252")
g.loc[[0, 1], "NM_MUN"] = ["Lages", "São Joaquim"]
g.to_file(inp / "SC_Municipios_2024.shp", encoding="cp1252")
mun.to_csv(inp / "sc_municipios_2024_atributos.csv", index=False)
print("done")
