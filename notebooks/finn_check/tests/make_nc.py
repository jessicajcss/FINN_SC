"""Synthetic FINNv2.9.1 0.1-degree netCDF files gridded from the synthetic v2.9.1 text files (lat descending, lon 0-360,
gases in molecules/cm2/s, PM25 and OC in kg m-2 s-1, BC in molecules/cm2/s with a molecular_weight attribute), and a
GDEX-style download notebook listing them."""
import gzip, json, sys
from pathlib import Path
import numpy as np, pandas as pd, netCDF4

T = Path(sys.argv[1]); port = sys.argv[2]
AV = 6.02214076e23; R = 6371000.0
MM = {"CO2": 44.01, "CO": 28.01, "CH4": 16.04, "SO2": 64.07, "NH3": 17.03}
KG = ["BC", "OC", "PM25", "PM10", "NOXasNO", "NMOC"]
lat = np.round(np.arange(-20.05, -35.0, -0.1), 4)          # descending
lon = np.round(np.arange(300.05, 318.0, 0.1), 4)           # 0-360
dl = 0.1
A = R ** 2 * np.radians(dl) * np.abs(np.sin(np.radians(lat + dl / 2)) - np.sin(np.radians(lat - dl / 2)))   # m2 per row
gd = T / "www/gdex/d312009"
links = []
jobs = []
for y in (2024, 2025):
    files = sorted((gd / f"{y}_eachfire_modisviirs").glob("FINNv2.9.1_modvrs_GEOSCHEM_*.txt.gz"))
    df = pd.concat([pd.read_csv(gzip.open(f, "rt"), skipinitialspace=True) for f in files], ignore_index=True)
    df.columns = [c.strip() for c in df.columns]
    for c, m in MM.items():
        df[c] = df[c] * m / 1e6
    for c in KG:
        df[c] = df[c] / 1000.0
    jobs.append((y, df, lambda sp, y: f"FINNv2.9.1_modvrs_{sp}_0.1x0.1_{y}0101_{y}1231.nc"))
ar = pd.read_csv(T / "drive/FINN_check/inputs/finn_sc_records_2003_2025.csv.gz")
jobs.append((2023, ar[ar.year == 2023].copy(),
             lambda sp, y: f"emissions-finnv2.5modvrs_{'MOZART-NH3' if sp == 'NH3' else sp}_bb_surface_daily_{y}0101-{y}1231_0.1x0.1.nc"))
for y, df, namef in jobs:
    j = np.rint((df.LATI.values - lat[0]) / (lat[1] - lat[0])).astype(int)
    i = np.rint((df.LONGI.values % 360 - lon[0]) / (lon[1] - lon[0])).astype(int)
    ok = (j >= 0) & (j < len(lat)) & (i >= 0) & (i < len(lon))
    df = df[ok].assign(j=j[ok], i=i[ok])
    nd = 366 if y == 2024 else 365
    out = gd / f"modisviirs_{y}"; out.mkdir(parents=True, exist_ok=True)
    for sp in ["CO2", "CO", "CH4", "NH3", "SO2", "NO", "NO2", "PM25", "OC", "BC"]:
        arr = np.zeros((nd, len(lat), len(lon)), dtype="f8")
        if sp in df:
            g = df.groupby(["DAY", "j", "i"])[sp].sum()
            d, jj, ii = (np.array(x) for x in zip(*g.index))
            arr[d - 1, jj, ii] = g.values
        if sp in ("PM25", "OC"):
            flux, units, mw = arr * 1e3 / A[None, :, None] / 86400, "kg m-2 s-1", None
        else:
            m = 12.011 if sp == "BC" else {"NO": 30.01, "NO2": 46.01}.get(sp, MM.get(sp))
            flux, units, mw = arr * 1e6 / m * AV / (A[None, :, None] * 1e4) / 86400, "molecules/cm2/s", (12.011 if sp == "BC" else None)
        name = namef(sp, y)
        with netCDF4.Dataset(out / name, "w") as nc:
            nc.createDimension("time", nd); nc.createDimension("lat", len(lat)); nc.createDimension("lon", len(lon))
            t = nc.createVariable("time", "f8", ("time",)); t.units = f"days since {y}-01-01 00:00:00"; t[:] = np.arange(nd)
            v = nc.createVariable("lat", "f8", ("lat",)); v.units = "degrees_north"; v[:] = lat
            v = nc.createVariable("lon", "f8", ("lon",)); v.units = "degrees_east"; v[:] = lon
            v = nc.createVariable(sp, "f4", ("time", "lat", "lon"), zlib=True, complevel=4)
            v.units = units
            if mw:
                v.molecular_weight = mw
            v[:] = flux.astype("f4")
        links.append(f"http://127.0.0.1:{port}/gdex/d312009/modisviirs_{y}/{name}")
# GDEX-style download script (.py, as the user's list of all years) and notebook
py = open("/mnt/user-data/attachments/205bd0e1-853a-5c2c-b6b9-36306d93baf9/8ceaea9d-gdex-download__1_.py").read()
i0, i1 = py.index("filelist = ["), py.index("]", py.index("filelist = ["))
py = py[:i0] + "filelist = [\n" + "".join(f"  '{u}',\n" for u in links if "finnv2.5" in u) + py[i1:]
d = T / "drive/FINN_check"; d.mkdir(parents=True, exist_ok=True)
open(d / "gdex-download__1_.py", "w").write(py)
links = [u for u in links if "finnv2.5" not in u]
# GDEX-style download notebook: the user's file with the links replaced
nb = json.load(open("/mnt/user-data/attachments/205bd0e1-853a-5c2c-b6b9-36306d93baf9/fe4b9483-gdex-download.ipynb"))
src = "filelist = [ " + ",\n ".join(f'"{u}"' for u in links) + ",\n ]"
nb["cells"][2]["source"] = src.splitlines(True)
d = T / "drive/FINN_check"; d.mkdir(parents=True, exist_ok=True)
json.dump(nb, open(d / "gdex-download.ipynb", "w"), indent=1)
print(len(links), "nc files")
