"""Builds GFAS_SC_2012_2025.ipynb (CAMS GFAS v1.2 daily fluxes for Santa Catarina, 2012-2025).

Facts used (checked on 9 Dec 2026):
- ADS dataset id and request form: https://ads.atmosphere.copernicus.eu/api/catalogue/v1/collections/
  cams-global-fire-emissions-gfas/form.json -> fields variable, date (range), time, temporal_aggregation
  (hourly/daily), data_format (grib/netcdf "experimental"), licence CC-BY. No area field.
  Version 1.2 = 1 Jan 2003 to 31 Dec 2025, MODIS Terra + Aqua, daily; version 1.4.2 from 1 Jan 2026
  (VIIRS + MODIS); "The two versions are not directly comparable" (form text).
- ADS how-to-api: cdsapi >= 0.7.7; url https://ads.atmosphere.copernicus.eu/api; personal access token;
  licence accepted by hand on the dataset page.
- GFAS v1.2 documentation (ECMWF Confluence CKB page 88247734): 0.1 deg, kg m-2 s-1, "a 24-hour average
  of the last whole day valid for 00-23 UTC"; the GRIB to NetCDF converter "uses the end of the period which
  makes it look like there is a 24 hour offset".
Embedded data (FINN_SC repository):
- results/FINN_check/grid/grid_cells_SC.csv (sha256 a29210fa...e50): cells of the 0.1 deg SC box with
  their area fraction inside SC (ESRI:102033 equal-area), rows with frac_SC > 0.
- data/derived/finn_sc_records_2003_2025.csv.gz: annual FINN sums 2012-2025 by sensor (CO2, CO, PM25 in kt;
  DM = sum(AREA * BMASS) in kt).
"""
import json, sys, os, nbformat as nbf

HERE = os.path.dirname(os.path.abspath(__file__))
GRID = open(os.path.join(HERE, "grid_frac_embed.csv")).read().strip()
FINN = open(os.path.join(HERE, "finn_annual_embed.csv")).read().strip()
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "GFAS_SC_2012_2025.ipynb")

cells = []
def md(s): cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
def code(s): cells.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r'''
# CAMS GFAS v1.2 over Santa Catarina, 2012–2025

**Purpose.** GFAS derives the biomass burned from fire radiative power (FRP), with no burned-area term. This notebook
downloads the daily GFAS v1.2 fluxes, keeps only a 0.1° box around Santa Catarina (SC), and gives State totals next to
the FINN totals of the inventory. The repository script `python/analysis/a25_gfas_vs_finn.py` then compares GFAS and
FINN on the same 0.1° cells.

**What GFAS v1.2 is** (checked on 9 Dec 2026, sources in the last cell):
- Atmosphere Data Store (ADS) dataset `cams-global-fire-emissions-gfas`, 0.1° × 0.1°, daily fluxes in kg m⁻² s⁻¹.
- Version 1.2 uses MODIS (Terra and Aqua) FRP and covers 1 January 2003 to 31 December 2025. Version 1.4.2 (VIIRS +
  MODIS) starts on 1 January 2026, and the ADS states that the two versions "are not directly comparable". This
  notebook therefore stops at 2025.
- Each daily field is the 24-h average of the UTC day. The netCDF converter stamps the end of the period, which looks
  like a one-day offset. Section 3 measures the offset on a test download and corrects it.
- The ADS request form has **no area field**: every request returns global fields. The notebook downloads one month
  at a time, cuts the SC box and deletes the global file.

**Outputs** (folder `OUT_DIR`, default `MyDrive/GFAS_check/gfas_v12_SC/`):
`box/gfas_v12_SC_box_YYYYMM.nc` (daily fields of the 38 × 59 cells), `request_log.csv`, `test_info.json`,
`gfas_v12_SC_daily_state.csv`, `gfas_v12_SC_annual_vs_finn.csv`, `SUMMARY.md`.

**Run order:** sections 1–3, read the size estimate printed by section 3, then section 4 (long; it resumes where it
stopped if Colab disconnects), then sections 5–6.
''')

md(r'''
## 0. Before running (once)
1. Log in to the ADS (https://ads.atmosphere.copernicus.eu) with your ECMWF account.
2. Open the dataset page *CAMS global biomass burning emissions based on fire radiative power (GFAS)*, tab *Download*,
   and accept the **CC-BY licence** at the bottom of the form. Requests fail until the licence is accepted.
3. Copy your **personal access token** from your ADS profile page.
4. In Colab, store it as a secret named `ADS_KEY` (key icon on the left, notebook access on). Otherwise section 2 asks
   for it. The token is kept in memory only; no file is written and nothing is printed.
''')

md("## 1. Settings")
code(r'''
import os, sys, json, time, shutil, zipfile, io, glob, datetime as dt

DATASET = "cams-global-fire-emissions-gfas"
URL = "https://ads.atmosphere.copernicus.eu/api"
YEARS = list(range(2012, 2026))          # GFAS v1.2 ends on 31 Dec 2025
MONTHS = list(range(1, 13))

# canonical key -> ADS variable name (ADS request form, 9 Dec 2026)
CORE = {
    "CO2": "wildfire_flux_of_carbon_dioxide",
    "CO": "wildfire_flux_of_carbon_monoxide",
    "PM25": "wildfire_flux_of_particulate_matter_d_2_5_µm",   # micro sign, as in the ADS form
    "DM_rate": "wildfire_combustion_rate",
}
EXTRA = {
    "OC": "wildfire_flux_of_organic_carbon",
    "BC": "wildfire_flux_of_black_carbon",
    "C_burnt": "wildfire_overall_flux_of_burnt_carbon",
    "FRP": "wildfire_radiative_power",
    "frac_observed": "wildfire_fraction_of_area_observed",
}
ADD_EXTRA = False        # True adds the five EXTRA variables (more data to download)
DATA_FORMAT = "netcdf"   # "grib" if the netCDF conversion fails (section 1b installs cfgrib + eccodes)

# SC with a margin: cell centres kept; the same 38 x 59 cells as the FINN gridded check (results/FINN_check/grid/)
BOX = dict(lat_min=-29.6, lat_max=-25.8, lon_min=-54.0, lon_max=-48.1)
TEST_DATES = ("2020-08-01", "2020-08-03")  # three days of the 2020 fire season for the test download
MAX_TRIES = 3
SLEEP_S = 60

# environment overrides (offline test only)
if os.environ.get("GFAS_YEARS"):
    YEARS = [int(y) for y in os.environ["GFAS_YEARS"].split(",")]
if os.environ.get("GFAS_MONTHS"):
    MONTHS = [int(m) for m in os.environ["GFAS_MONTHS"].split(",")]

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    from google.colab import drive
    drive.mount("/content/drive")
    OUT_DIR = "/content/drive/MyDrive/GFAS_check/gfas_v12_SC"
    TMP_DIR = "/content/gfas_tmp"
else:
    OUT_DIR = os.environ.get("GFAS_OUT_DIR", os.path.abspath("gfas_v12_SC"))
    TMP_DIR = os.environ.get("GFAS_TMP_DIR", os.path.abspath("gfas_tmp"))
os.makedirs(OUT_DIR + "/box", exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)

VARS = dict(CORE, **(EXTRA if ADD_EXTRA else {}))
SUM_KEYS = [k for k in VARS if k not in ("FRP", "frac_observed")]   # fluxes in kg m-2 s-1, summed to kg
print("variables:", ", ".join(VARS))
print("years:", YEARS[0], "to", YEARS[-1], "| months:", MONTHS)
print("outputs:", OUT_DIR)
''')

md("### 1b. Packages")
code(r'''
import subprocess, importlib
def need(mod, pkg):
    try:
        importlib.import_module(mod)
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg], check=True)

need("cdsapi", "cdsapi>=0.7.7")
need("xarray", "xarray")
need("netCDF4", "netCDF4")
if DATA_FORMAT == "grib":
    need("cfgrib", "cfgrib")
    need("eccodes", "eccodes")
import importlib.metadata as _m
from packaging.version import Version
assert Version(_m.version("cdsapi")) >= Version("0.7.7"), "cdsapi >= 0.7.7 is required (ADS how-to-api)"
import numpy as np, pandas as pd, xarray as xr
print("cdsapi", _m.version("cdsapi"), "| xarray", xr.__version__, "| numpy", np.__version__)
''')

md("## 2. ADS client (token kept in memory)")
code(r'''
import getpass
if os.environ.get("GFAS_NB_OFFLINE_TEST"):
    sys.path.insert(0, os.environ["GFAS_NB_OFFLINE_TEST"])
    from fake_ads import FakeClient
    client = FakeClient()
    print("OFFLINE TEST: synthetic ADS client")
else:
    import cdsapi
    _key = os.environ.get("ADS_KEY")
    if not _key and IN_COLAB:
        try:
            from google.colab import userdata
            _key = userdata.get("ADS_KEY")
        except Exception:
            _key = None
    if not _key:
        _key = getpass.getpass("ADS personal access token: ").strip()
    client = cdsapi.Client(url=URL, key=_key, quiet=False, progress=False)   # quiet=False shows the ADS queue status
    del _key
    print("ADS client ready:", URL)
''')

md(r'''
## 3. Test download: format, grid, time stamp, names, size
Part A requests CO2 for three days. Part B requests each other variable for one day, so that every name in the files
is tied to the ADS variable that was asked for. The cell stops if the grid, the time stamp or the units differ from
what the documentation describes. Read the size estimate before running section 4.
''')
code(r'''
def request(variables, d0, d1):
    return {"variable": list(variables), "date": [f"{d0}/{d1}"], "time": ["00:00"],
            "temporal_aggregation": ["daily"], "data_format": DATA_FORMAT}

def retrieve(variables, d0, d1, target):
    last = None
    for k in range(MAX_TRIES):
        try:
            t0 = time.time()
            client.retrieve(DATASET, request(variables, d0, d1), target)
            return time.time() - t0
        except Exception as e:
            last = e
            msg = str(e)
            if "licen" in msg.lower():
                raise RuntimeError("accept the CC-BY licence on the dataset page (section 0), then rerun") from e
            if any(s in msg.lower() for s in ("cost", "too large", "limit")):
                raise
            print(f"  try {k + 1}/{MAX_TRIES} failed: {msg[:200]}")
            time.sleep(SLEEP_S)
    raise last

def sniff(path):
    with open(path, "rb") as f:
        h = f.read(8)
    if h[:2] == b"PK":
        return "zip"
    if h[:4] == b"\x89HDF" or h[:3] == b"CDF":
        return "netcdf"
    if h[:4] == b"GRIB":
        return "grib"
    return "unknown"

def files_of(path):
    kind = sniff(path)
    if kind == "zip":
        dest = path + "_unzipped"
        with zipfile.ZipFile(path) as z:
            z.extractall(dest)
        out = sorted(p for p in glob.glob(dest + "/**/*", recursive=True) if os.path.isfile(p))
        return [(p, sniff(p)) for p in out], dest
    return [(path, kind)], None

def open_all(path):
    # list of xarray datasets in the download (zip members, GRIB messages grouped by cfgrib)
    fl, tmpdir = files_of(path)
    dss = []
    for p, kind in fl:
        if kind == "netcdf":
            dss.append(xr.open_dataset(p))
        elif kind == "grib":
            import cfgrib
            dss += cfgrib.open_datasets(p, backend_kwargs={"indexpath": ""})
        else:
            raise ValueError(f"{os.path.basename(p)}: unknown file type")
    return dss, tmpdir

def _name(ds, cands):
    for c in cands:
        if c in ds.coords or c in ds.dims:
            return c
    raise KeyError(f"none of {cands} in {list(ds.coords)}")

def time_coord(ds):
    # the 1-D datetime coordinate along which days vary (valid_time first), or a scalar one
    for c in ("valid_time", "time"):
        if c in ds.coords and np.issubdtype(ds[c].dtype, np.datetime64):
            if ds[c].ndim == 1:
                return c, ds[c].dims[0], pd.DatetimeIndex(ds[c].values)
            if ds[c].ndim == 0:
                return c, None, pd.DatetimeIndex([ds[c].values])
    raise KeyError(f"no datetime coordinate in {list(ds.coords)}")

def cut_box(ds):
    # SC box of every data variable: dict name -> (times, lat, lon, array[t, lat, lon] float32, attrs)
    latn, lonn = _name(ds, ["latitude", "lat"]), _name(ds, ["longitude", "lon"])
    tname, tdim, times = time_coord(ds)
    lat = ds[latn].values.astype(float)
    lon = ds[lonn].values.astype(float)
    lon_e = np.where(lon > 180, lon - 360, lon)
    jj = np.where((lat >= BOX["lat_min"]) & (lat <= BOX["lat_max"]))[0]
    ii = np.where((lon_e >= BOX["lon_min"]) & (lon_e <= BOX["lon_max"]))[0]
    sub = ds.isel({latn: jj, lonn: ii})
    jo, io_ = np.argsort(lat[jj]), np.argsort(lon_e[ii])
    out = {}
    for v in sub.data_vars:
        da = sub[v]
        if latn not in da.dims or lonn not in da.dims:
            continue
        for d in [d for d in da.dims if d not in (latn, lonn, tdim)]:
            if da.sizes[d] != 1:
                raise ValueError(f"{v}: extra dimension {d} of size {da.sizes[d]}")
            da = da.isel({d: 0})
        if tdim is None:
            arr = da.transpose(latn, lonn).values[None]
        else:
            arr = da.transpose(tdim, latn, lonn).values
        arr = np.asarray(arr, dtype="float32")[:, jo][:, :, io_]
        out[v] = (times, lat[jj][jo], lon_e[ii][io_], arr, dict(da.attrs), dict(grid_lat=lat, grid_lon=lon))
    return out

def read_box(path):
    dss, tmpdir = open_all(path)
    out = {}
    for ds in dss:
        out.update(cut_box(ds))
        ds.close()
    if tmpdir:
        shutil.rmtree(tmpdir, ignore_errors=True)
    return out

# ---- Part A: CO2, three days
info = {"created_utc": dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"), "data_format": DATA_FORMAT,
        "dataset": DATASET, "box": BOX}
tA = os.path.join(TMP_DIR, "test_A")
secA = retrieve([CORE["CO2"]], *TEST_DATES, tA)
sizeA = os.path.getsize(tA)
kindA = sniff(tA)
boxA = read_box(tA)
assert len(boxA) == 1, f"expected one variable, got {list(boxA)}"
nameA, (tA_times, latA, lonA, arrA, attrsA, gridA) = next(iter(boxA.items()))
glat, glon = gridA["grid_lat"], gridA["grid_lon"]
dlat = float(np.median(np.abs(np.diff(glat))))
dlon = float(np.median(np.abs(np.diff(glon))))
print(f"Part A: {kindA}, {sizeA / 1e6:.1f} MB, {secA:.0f} s; variable '{nameA}', units '{attrsA.get('units')}'")
print(f"  global grid {len(glat)} x {len(glon)}, step {dlat:.4f} x {dlon:.4f} deg; "
      f"lat {glat[0]:.2f}..{glat[-1]:.2f}, lon {glon[0]:.2f}..{glon[-1]:.2f}")
centre_ok = np.allclose(np.round((np.abs(latA) * 10) % 1, 3), 0.5) and np.allclose(np.round((np.abs(lonA) * 10) % 1, 3), 0.5)
print(f"  SC box {arrA.shape[1]} x {arrA.shape[2]} cells; centres at x.x5 deg: {centre_ok}")
assert abs(dlat - 0.1) < 1e-3 and abs(dlon - 0.1) < 1e-3, "grid step is not 0.1 deg"

req = pd.date_range(*TEST_DATES, freq="D")
got = tA_times.normalize()
print("  requested days:", [d.strftime("%Y-%m-%d") for d in req])
print("  time stamps   :", [str(t) for t in tA_times])
offs = sorted(set((got - req[: len(got)]).days)) if len(got) == len(req) else None
assert offs is not None and len(offs) == 1 and offs[0] in (0, 1), \
    "time stamps do not match the requested days with a 0 or 1 day offset; stop and report this output"
OFFSET_DAYS = int(offs[0])
print(f"  offset: stamps = UTC day + {OFFSET_DAYS} day(s); corrected by -{OFFSET_DAYS} below")
units_ok = str(attrsA.get("units", "")).replace("**", "").replace(" ", "") in ("kgm-2s-1",)
print("  units kg m-2 s-1:", units_ok)
assert units_ok, "unexpected units for CO2; stop and report this output"
info.update(offset_days=OFFSET_DAYS, grid_step=[dlat, dlon], grid_shape=[len(glat), len(glon)],
            centres_x05=bool(centre_ok), box_shape=list(arrA.shape[1:]),
            names={"CO2": nameA}, attrs={"CO2": {k: str(v) for k, v in attrsA.items()}},
            bytes_per_field={"CO2": sizeA / len(req)}, seconds={"CO2": secA})

# ---- Part B: one day of each other variable
for key, ads in VARS.items():
    if key == "CO2":
        continue
    tB = os.path.join(TMP_DIR, f"test_B_{key}")
    sec = retrieve([ads], TEST_DATES[0], TEST_DATES[0], tB)
    bx = read_box(tB)
    assert len(bx) == 1, f"{key}: expected one variable, got {list(bx)}"
    nm, (tt, _, _, arr, at, _) = next(iter(bx.items()))
    info["names"][key] = nm
    info["attrs"][key] = {k: str(v) for k, v in at.items()}
    info["bytes_per_field"][key] = os.path.getsize(tB)
    info["seconds"][key] = sec
    print(f"Part B {key:13s} -> '{nm}', units '{at.get('units')}', {os.path.getsize(tB) / 1e6:.1f} MB, {sec:.0f} s")
    if key in SUM_KEYS:
        assert str(at.get("units", "")).replace("**", "").replace(" ", "") == "kgm-2s-1", \
            f"{key}: unexpected units; stop and report this output"
    os.remove(tB)
os.remove(tA)

# ---- size estimate for section 4
ndays = sum(pd.Timestamp(y, m, 1).days_in_month for y in YEARS for m in MONTHS)
per_day = sum(info["bytes_per_field"][k] for k in VARS)
est_gb = per_day * ndays / 1e9
nreq = len(YEARS) * len(MONTHS)
print(f"\nEstimate for section 4: {nreq} monthly requests, {ndays} days x {len(VARS)} variables, "
      f"about {est_gb:.1f} GB to download (deleted after each month), "
      f"about {per_day * 31 / 1e9:.2f} GB on disk at a time; queue time at the ADS not included.")
free_gb = shutil.disk_usage(TMP_DIR).free / 1e9
print(f"Free space in {TMP_DIR}: {free_gb:.0f} GB")
info["estimate_GB"] = est_gb
json.dump(info, open(OUT_DIR + "/test_info.json", "w"), indent=1)
print("saved", OUT_DIR + "/test_info.json")
''')

md(r'''
## 4. Download month by month (resumable)
Months already saved in `box/` are skipped, so rerun this cell after a disconnection. If the ADS refuses a month with
all variables in one request (size or cost limit), the month is requested one variable at a time. Days missing in a
month are logged, never filled.
''')
code(r'''
info = json.load(open(OUT_DIR + "/test_info.json"))
OFFSET_DAYS = info["offset_days"]
NAME2KEY = {v: k for k, v in info["names"].items()}
missing_names = [k for k in VARS if k not in info["names"]]
assert not missing_names, f"run section 3 again with these variables: {missing_names}"
LOG = OUT_DIR + "/request_log.csv"

def save_month(y, m, parts, d0, d1):
    days = pd.date_range(d0, d1, freq="D")
    data, attrs, lat, lon, notes = {}, {}, None, None, []
    for nm, (times, la, lo, arr, at, _) in parts.items():
        key = NAME2KEY.get(nm)
        if key is None:
            notes.append(f"unexpected variable '{nm}' dropped")
            continue
        utc_day = times.normalize() - pd.Timedelta(days=OFFSET_DAYS)
        full = np.full((len(days), len(la), len(lo)), np.nan, dtype="float32")
        pos = days.get_indexer(utc_day)
        ok = pos >= 0
        full[pos[ok]] = arr[ok]
        if (~ok).any():
            notes.append(f"{key}: {int((~ok).sum())} stamps outside the month dropped")
        miss = int(np.isnan(full).all(axis=(1, 2)).sum())
        if miss:
            notes.append(f"{key}: {miss} day(s) missing")
        data[key], attrs[key] = full, dict(at, ads_variable=VARS[key], file_variable=nm)
        lat, lon = la, lo
    absent = [k for k in VARS if k not in data]
    if absent:
        notes.append("absent: " + ",".join(absent))
    ds = xr.Dataset({k: (("time", "lat", "lon"), v) for k, v in data.items()},
                    coords=dict(time=days.values, lat=lat, lon=lon))
    for k in data:
        ds[k].attrs = {a: str(b) for a, b in attrs[k].items()}
    ds.attrs = dict(title="CAMS GFAS v1.2 daily fluxes, Santa Catarina 0.1 deg box", source=f"ADS {DATASET}",
                    time_note=f"time = UTC day of the 24-h average; ADS stamps shifted by -{OFFSET_DAYS} day",
                    created_utc=dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"))
    enc = {k: {"zlib": True, "complevel": 4} for k in data}
    tmp = OUT_DIR + f"/box/.gfas_v12_SC_box_{y}{m:02d}.nc.part"
    ds.to_netcdf(tmp, encoding=enc)
    os.replace(tmp, OUT_DIR + f"/box/gfas_v12_SC_box_{y}{m:02d}.nc")
    return notes

def log(row):
    df = pd.DataFrame([row])
    df.to_csv(LOG, mode="a", header=not os.path.exists(LOG), index=False)

t_start, done_now = time.time(), 0
todo = [(y, m) for y in YEARS for m in MONTHS
        if not os.path.exists(OUT_DIR + f"/box/gfas_v12_SC_box_{y}{m:02d}.nc")]
print(f"{len(todo)} month(s) to download")
for n, (y, m) in enumerate(todo, 1):
    d0 = dt.date(y, m, 1)
    d1 = dt.date(y, m, pd.Timestamp(y, m, 1).days_in_month)
    need_gb = sum(info["bytes_per_field"][k] for k in VARS) * 31 * 3 / 1e9
    if shutil.disk_usage(TMP_DIR).free / 1e9 < need_gb:
        print("not enough free disk space; stopped"); break
    parts, size, sec, mode, err = {}, 0, 0.0, "all", ""
    try:
        target = os.path.join(TMP_DIR, f"gfas_{y}{m:02d}")
        try:
            sec = retrieve(list(VARS.values()), d0, d1, target)
            size = os.path.getsize(target)
            parts = read_box(target)
            os.remove(target)
        except Exception as e:
            if not any(s in str(e).lower() for s in ("cost", "too large", "limit")):
                raise
            mode = "per variable"
            for key, ads in VARS.items():
                tv = target + "_" + key
                sec += retrieve([ads], d0, d1, tv)
                size += os.path.getsize(tv)
                parts.update(read_box(tv))
                os.remove(tv)
        notes = save_month(y, m, parts, d0, d1)
        status = "ok" if not notes else "ok, see notes"
    except Exception as e:
        notes, status, err = [], "FAILED", str(e)[:300]
    log(dict(year=y, month=m, status=status, mode=mode, MB=round(size / 1e6, 1), seconds=round(sec),
             notes="; ".join(notes), error=err, utc=dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")))
    done_now += status != "FAILED"
    el = (time.time() - t_start) / 60
    eta = el / max(done_now, 1) * (len(todo) - n)
    print(f"{y}-{m:02d} {status} ({mode}, {size / 1e6:.0f} MB, {sec:.0f} s) {'; '.join(notes)} {err} "
          f"| {el:.0f} min elapsed, about {eta:.0f} min left")
''')

md("## 5. Coverage check")
code(r'''
import re
files = sorted(glob.glob(OUT_DIR + "/box/gfas_v12_SC_box_*.nc"))
ym = lambda f: re.search(r"_(\d{6})\.nc$", f).group(1)
have = {ym(f) for f in files}
want = [f"{y}{m:02d}" for y in YEARS for m in MONTHS]
print(f"{len(have & set(want))} of {len(want)} months saved")
lack = [w for w in want if w not in have]
if lack:
    print("missing months (rerun section 4):", ", ".join(lack))
cov = []
for f in files:
    with xr.open_dataset(f) as ds:
        for k in ds.data_vars:
            v = ds[k].values
            cov.append(dict(month=ym(f), var=k, days=v.shape[0],
                            days_missing=int(np.isnan(v).all(axis=(1, 2)).sum())))
cov = pd.DataFrame(cov)
if len(cov):
    cov["year"] = cov.month.str[:4].astype(int)
    print(cov.groupby(["year", "var"]).agg(days=("days", "sum"), missing=("days_missing", "sum")).unstack("var").to_string())
''')

md(r'''
## 6. State totals and first comparison with FINN
State totals weight each cell by its area fraction inside SC (fractions of the FINN gridded check, ESRI:102033
equal-area; for the FINN gridded files this reproduced the point-in-polygon State totals within 0.995–1.014).
The FINN values are the annual sums of the inventory records (all records, as in the State series). Read the notes
printed under the table before using any ratio.
''')
code(r'''
GRID_CSV = """''' + GRID + r'''"""
FINN_CSV = """''' + FINN + r'''"""
grid = pd.read_csv(io.StringIO(GRID_CSV))
finn = pd.read_csv(io.StringIO(FINN_CSV))
R_EARTH = 6371000.0
def cell_area_m2(lat_c, d=0.1):
    la1, la2 = np.radians(lat_c - d / 2), np.radians(lat_c + d / 2)
    return R_EARTH ** 2 * np.radians(d) * np.abs(np.sin(la2) - np.sin(la1))

rows = []
for f in files:
    with xr.open_dataset(f) as ds:
        lat, lon = ds.lat.values, ds.lon.values
        LA, LO = np.meshgrid(np.round(lat, 2), np.round(lon, 2), indexing="ij")
        key = pd.DataFrame({"lat": LA.ravel(), "lon": LO.ravel()})
        g = key.merge(grid, on=["lat", "lon"], how="left")
        if g.frac_SC.notna().sum() != len(grid):
            raise ValueError("GFAS cells do not match the 0.1 deg SC grid of the FINN box; "
                             "the repository script recomputes the fractions")
        frac = g.frac_SC.fillna(0).values.reshape(LA.shape)
        inter = g.interior.fillna(False).astype(bool).values.reshape(LA.shape)
        area = cell_area_m2(LA)
        for k in [k for k in SUM_KEYS if k in ds]:
            v = ds[k].values.astype("float64") * 86400.0          # kg m-2 per day
            st = np.nansum(v * area * frac, axis=(1, 2))
            it = np.nansum(v * area * inter, axis=(1, 2))
            nan_day = np.isnan(v).all(axis=(1, 2))
            st[nan_day], it[nan_day] = np.nan, np.nan
            for t, a, b in zip(pd.DatetimeIndex(ds.time.values), st, it):
                rows.append(dict(date=t.date(), var=k, State_kg=a, interior_cells_kg=b))
daily = pd.DataFrame(rows)
daily.to_csv(OUT_DIR + "/gfas_v12_SC_daily_state.csv", index=False)

daily["year"] = pd.to_datetime(daily.date).dt.year
ann = daily.pivot_table(index="year", columns="var", values="State_kg", aggfunc="sum") / 1e6   # kt
nday = daily[daily["var"] == "CO2"].groupby("year").State_kg.apply(lambda s: s.notna().sum())
ann = ann.add_prefix("GFAS_").add_suffix("_kt")
ann["GFAS_days"] = nday
fm = finn.pivot_table(index="year", columns="sensor", values=["CO2", "CO", "PM25", "DM"])
fm.columns = [f"FINN_{s.replace('+', '')}_{sp}_kt" for sp, s in fm.columns]
T = ann.join(fm, how="left")
full_year = T.GFAS_days == [pd.Timestamp(y, 12, 31).dayofyear for y in T.index]
if (~full_year).any():
    print("incomplete GFAS years (no ratio):", ", ".join(map(str, T.index[~full_year])))
for sp, g in (("CO2", "CO2"), ("CO", "CO"), ("PM25", "PM25"), ("DM", "DM_rate")):
    if f"GFAS_{g}_kt" in T:
        T[f"ratio_FINN_MODISVIIRS_over_GFAS_{sp}"] = (T[f"FINN_MODISVIIRS_{sp}_kt"] / T[f"GFAS_{g}_kt"]).where(full_year)
        if f"FINN_MODIS_{sp}_kt" in T:
            T[f"ratio_FINN_MODIS_over_GFAS_{sp}"] = (T[f"FINN_MODIS_{sp}_kt"] / T[f"GFAS_{g}_kt"]).where(full_year)
if "GFAS_DM_rate_kt" in T:
    T["GFAS_CO2_per_DM"] = T.GFAS_CO2_kt / T.GFAS_DM_rate_kt
    T["FINN_CO2_per_DM"] = T.FINN_MODISVIIRS_CO2_kt / T.FINN_MODISVIIRS_DM_kt
T.to_csv(OUT_DIR + "/gfas_v12_SC_annual_vs_finn.csv")
show = [c for c in ("GFAS_days", "GFAS_CO2_kt", "FINN_MODISVIIRS_CO2_kt", "FINN_MODIS_CO2_kt",
                    "ratio_FINN_MODISVIIRS_over_GFAS_CO2", "ratio_FINN_MODIS_over_GFAS_CO2",
                    "ratio_FINN_MODISVIIRS_over_GFAS_DM", "GFAS_CO2_per_DM", "FINN_CO2_per_DM") if c in T]
pd.set_option("display.width", 200)
print(T[show].round(3).to_string())
print("""
Notes:
- GFAS v1.2 uses MODIS only; FINN MODIS (2012-2023) is the like-for-like detection source, FINN MODIS+VIIRS is the
  inventory.
- FINN 2024-2025 are near-real-time files that lack 40 days of 2024 and 2 of 2025 (SI); the 2024 ratio is low for this
  reason. The repository script compares the same days.
- GFAS days are UTC days; the FINN README does not state the time reference of DAY. Daily values can shift by one day; monthly and annual sums are
  not affected beyond the first and last day.
- DM: GFAS combustion rate is read as dry matter only if GFAS_CO2_per_DM is close to FINN_CO2_per_DM (CO2 emitted per
  kg of dry matter); a value near 3.3 would mean carbon instead.""")
''')

code(r'''
import matplotlib.pyplot as plt
if "GFAS_CO2_kt" in T and T.GFAS_CO2_kt.notna().any():
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.plot(T.index, T.FINN_MODISVIIRS_CO2_kt / 1e3, "-o", color="#f47230", lw=2, ms=5, label="FINN MODIS+VIIRS (inventory)")
    if "FINN_MODIS_CO2_kt" in T:
        ax.plot(T.index, T.FINN_MODIS_CO2_kt / 1e3, "-o", color="#84b9f3", lw=2, ms=5, label="FINN MODIS only")
    ax.plot(T.index, T.GFAS_CO2_kt / 1e3, "-o", color="#257de0", lw=2, ms=5, label="GFAS v1.2 (MODIS FRP)")
    ax.set_ylabel("CO$_2$ (Mt per year)")
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#e7e7e7")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Santa Catarina, annual CO$_2$ from open burning", fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(OUT_DIR + "/gfas_vs_finn_CO2.png", dpi=200)
    plt.show()
''')

code(r'''
lines = ["# GFAS v1.2 over Santa Catarina: run summary", "",
         f"Run finished {dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat(timespec='minutes')} UTC; format {info['data_format']}; "
         f"time stamps corrected by -{info['offset_days']} day; global grid {info['grid_shape'][0]} x {info['grid_shape'][1]} "
         f"cells of {info['grid_step'][0]:.3f} x {info['grid_step'][1]:.3f} deg.",
         "Variables: " + ", ".join(k + " = " + info["names"][k] for k in VARS) + ".",
         f"Months saved: {len(files)} of {len(want)}." + (f" Missing: {', '.join(lack)}." if lack else ""), ""]
if os.path.exists(LOG):
    lg = pd.read_csv(LOG)
    lines.append(f"Requests: {len(lg)} logged, {int((lg.status == 'FAILED').sum())} failed, "
                 f"{lg.MB.sum() / 1e3:.1f} GB downloaded.")
lines += ["", "Annual table: gfas_v12_SC_annual_vs_finn.csv", "",
          "Send the whole folder (box/, CSV files, test_info.json, SUMMARY.md) and the executed notebook to the "
          "FINN_SC repository: data/external/raw/gfas_v12_SC/."]
open(OUT_DIR + "/SUMMARY.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
''')

md(r'''
### Sources (checked 9 Dec 2026)
- ADS dataset page and request form: https://ads.atmosphere.copernicus.eu/datasets/cams-global-fire-emissions-gfas
  (form fields, versions 1.2 and 1.4.2, licence CC-BY; DOI 10.24381/a05253c7).
- ADS API setup: https://ads.atmosphere.copernicus.eu/how-to-api (cdsapi >= 0.7.7, URL, personal access token).
- GFAS v1.2 documentation, ECMWF Confluence (CKB page 88247734): resolution, units, daily average of the UTC day,
  netCDF time stamp at the end of the period.
- Kaiser, J. W. et al. (2012), Biogeosciences 9, 527–554 (GFAS v1.0 method), cited in the manuscript.
''')

nb = nbf.v4.new_notebook(cells=cells)
nb.metadata = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
               "language_info": {"name": "python"}, "colab": {"provenance": []}}
nbf.write(nb, OUT)
print("written", OUT, len(cells), "cells")
