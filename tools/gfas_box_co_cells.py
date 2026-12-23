"""Extract the non-zero daily CAMS GFAS v1.2 CO fluxes of the 38 x 59 cells (0.1 deg) of the Santa Catarina box,
2018-06 to 2025-12, as kg per cell per UTC day (flux x spherical cell area x 86,400 s). Input: data/external/raw/
gfas_v12_SC/box/*.nc (a25). Output: data/external/gfas_v12_CO_daily_cells_2018_2025.csv.gz (input of the validation
notebook, part B)."""
import glob, numpy as np, pandas as pd, netCDF4 as nc
R = 6371000.0
rows = []
for f in sorted(glob.glob("data/external/raw/gfas_v12_SC/box/gfas_v12_SC_box_20*.nc")):
    ym = f[-9:-3]
    if ym < "201806":
        continue
    d = nc.Dataset(f)
    lat = d["lat"][:].astype(float); lon = d["lon"][:].astype(float)
    dlat = abs(np.diff(lat).mean()); dlon = abs(np.diff(lon).mean())
    assert abs(dlat - 0.1) < 1e-6 and abs(dlon - 0.1) < 1e-6
    area = (R ** 2) * np.radians(dlon) * (np.sin(np.radians(lat + dlat / 2)) - np.sin(np.radians(lat - dlat / 2)))
    t = nc.num2date(d["time"][:], d["time"].units)
    co = d["CO"][:].filled(0.0).astype(float)
    for k in range(co.shape[0]):
        ii, jj = np.nonzero(co[k] > 0)
        kg = co[k, ii, jj] * area[ii] * 86400.0
        day = f"{t[k].year:04d}-{t[k].month:02d}-{t[k].day:02d}"
        rows += [(day, round(lat[i], 3), round(lon[j], 3), v) for i, j, v in zip(ii, jj, kg)]
    d.close()
df = pd.DataFrame(rows, columns=["date", "lat", "lon", "CO_kg"])
df.to_csv("data/external/gfas_v12_CO_daily_cells_2018_2025.csv.gz", index=False, float_format="%.6g")
print(len(df), df.date.min(), df.date.max(), df.CO_kg.sum() / 1e6, "kt CO")
