"""Builds FINN_2024_2025_check_colab.ipynb (independent check of the FINN 2024-2025 files for Santa Catarina)."""
import json, sys

cells = []


def md(s):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": s.strip("\n").splitlines(True)})


def code(s):
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                  "source": s.strip("\n").splitlines(True)})


md(r"""
# Independent check of the FINN 2024–2025 files for Santa Catarina

This notebook rebuilds, from the NCAR files and without the FINN_SC code, the daily, monthly and yearly fire emissions of
Santa Catarina for 2024 and 2025, and compares them with the values archived in FINN_SC (manuscript v8).

**What it checks**

1. **Coverage of the daily NRT files** (`FINNv2.5.1_modvrs_nrt_GEOSCHEM_YYYYMMDD.txt.gz`): which days exist in each NCAR folder,
   which days are missing, and whether copies of the same day in two folders are identical.
2. **Dates inside the files**: whether the `DAY` field of every record equals the date in the file name (a record dated
   outside its file would move emissions between months or years).
3. **Duplicates**: identical rows repeated within or across daily files.
4. **Units**: gases in mol/day converted with their molar masses; `NMOC`, `NMHC`, `NOXasNO` and aerosols in kg/day
   converted to tonnes (Wiedinmyer and Emmons, 2022; FINN_SC `config/config.yml`).
5. **Clipping**: point in polygon on the IBGE 2024 municipal grid (295 municipalities).
6. **Counting units**: records (rows), detections (year, DAY, FIREID), fire events (year, DAY, POLYID), and events after the
   persistent-anomaly screening (≥ 16 distinct days with detections within 1 km in the same year).
7. **Monthly and yearly totals**, compared with the FINN_SC tables and, record by record, with the archived FINN_SC records.
8. **NRT against final detections** for January–April 2024: NCAR's README (`finn_emis_txt/1README.txt`, entry of
   2025-03-22) says that FINNv2.5 emissions from final archived fire detections for January–April 2024 are in
   `2024_FINNv2final/eachfire_txt/`. The notebook processes them the same way and compares the months.
9. **Optional**: any other FINN text files you download by hand (for example the 2024–2025 files computed from final
   detections with FINNv2.9.1 and announced on the FINN wiki for NCAR GDEX, dataset d312009), placed in a Drive folder.

**Inputs from the FINN_SC repository** (put them in `MyDrive/FINN_check/inputs/`, or let the notebook clone the repository
if it is public):

| File in FINN_SC | Needed for |
|---|---|
| `data/inputs/SC_Municipios_2024.shp`, `.shx`, `.dbf`, `.prj` | clipping (required) |
| `data/external/sc_municipios_2024_atributos.csv` | mesoregion totals (optional) |
| `data/derived/finn_sc_records_2003_2025.csv.gz` | record-by-record comparison (optional, recommended) |
| `results/tables/table2_state_emissions_2012_2025.csv`, `results/tables/state_counts.csv` | comparison of totals (optional; the 2024–2025 values are also written below) |

Run the cells in order (Runtime → Run all). The full download is about 730 daily files of 1–10 MB each; the raw files are
deleted after reading unless `KEEP_RAW = True`. All outputs go to `/content/finn_check/out/` and are copied to
`MyDrive/FINN_check/out/`.
""")

md("## 1. Settings")
code(r"""
YEARS = [2024, 2025]

BASE = "https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt"
# Folders where NCAR keeps the FINNv2.5.1 NRT daily files (checked on 16 Nov 2026: FINN2nrt_2024/, FINN2nrt_2025/,
# 2024_FINNv2_txt/ with January-March 2024, and the root, which held the current year in earlier months).
NRT_LOCATIONS = {
    "FINN2nrt_2024": f"{BASE}/FINN2nrt_2024/",
    "FINN2nrt_2025": f"{BASE}/FINN2nrt_2025/",
    "2024_FINNv2_txt": f"{BASE}/2024_FINNv2_txt/",
    "root": f"{BASE}/",
}
NRT_NAME = r"^FINNv2\.5\.1_modvrs_nrt_GEOSCHEM_(\d{8})\.txt\.gz$"
FINAL_2024_DIR = f"{BASE}/2024_FINNv2final/eachfire_txt/"   # README entry of 2025-03-22 (January-April 2024)
RUN_FINAL_2024 = True
FINAL_NAME_FILTER = r"GEOS"        # GEOS-Chem speciation, as the NRT files; the listing is printed if nothing matches

USE_DRIVE = True
DRIVE_DIR = "/content/drive/MyDrive/FINN_check"
INPUT_DIR = DRIVE_DIR + "/inputs"
FINN_SC_GIT = "https://github.com/jessicajcss/FINN_SC.git"   # tried only if an input is missing from INPUT_DIR
# Other FINN text files to compare, downloaded by hand: {"label": "folder with .txt or .txt.gz files"}
EXTRA_DIRS = {}   # e.g. {"FINNv2.9.1 final (GDEX d312009)": DRIVE_DIR + "/gdex_2024_2025"}

COMPARE_DUPLICATE_COPIES = True    # download every copy of a day found in two folders and compare them
KEEP_RAW = False
N_WORKERS = 8
BBOX_MARGIN_DEG = 0.1
SCREEN_RADIUS_KM, SCREEN_MIN_DAYS = 1.0, 16

# FINN_SC config/config.yml (conversion section)
MOLAR_MASS = {"CO2": 44.01, "CO": 28.01, "CH4": 16.04, "H2": 2.016, "SO2": 64.07, "NH3": 17.03, "NO": 30.01,
              "NO2": 46.01, "ACET": 58.08, "ALD2": 44.05, "ALK4": 58.12, "BENZ": 78.11, "C2H2": 26.04,
              "C2H4": 28.05, "C2H6": 30.07, "C3H8": 44.10, "CH2O": 30.03, "GLYC": 60.05, "GLYX": 58.04,
              "HAC": 74.08, "MEK": 72.11, "MGLY": 72.06, "PRPE": 42.08, "TOLU": 92.14, "XYLE": 106.17}
MASS_KG = ["BC", "OC", "PM25", "PM10", "NOXasNO", "NMOC", "NMHC", "TPM", "TPC"]
SPECIES = ["CO2", "CO", "PM25", "OC", "NOXasNO", "CH4", "NH3", "NMOC", "BC", "SO2"]   # Table 2 of the article

# FINN_SC values (results/tables/table2_state_emissions_2012_2025.csv and state_counts.csv), used if those files are
# not supplied. Emissions in t yr-1.
ARCHIVED_FALLBACK = {
    2024: dict(records=8986, detections=5748, events=5406, events_screened=5365, CO2=3676750.169967,
               CO=231745.7202198, PM25=27741.36862, OC=13457.75185, NOXasNO=4953.91363, CH4=10129.32091992,
               NH3=4221.229792104, NMOC=104198.0345, BC=1417.418988, SO2=2310.1274780082),
    2025: dict(records=8581, detections=5489, events=5160, events_screened=5121, CO2=3554770.808484,
               CO=226367.90475312, PM25=27070.07674, OC=13153.216476, NOXasNO=4710.73701, CH4=9944.314547796,
               NH3=4151.1701667254, NMOC=102018.95704, BC=1367.750081, SO2=2239.7166360495),
}
""")

md("## 2. Environment and inputs")
code(r"""
import subprocess, sys
try:
    import geopandas  # noqa: F401
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "geopandas"], check=True)

import os, re, io, gzip, hashlib, shutil, time, datetime as dt, concurrent.futures as cf
from pathlib import Path
import numpy as np, pandas as pd, requests, geopandas as gpd
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree

WORK = Path("/content/finn_check"); RAW = WORK / "raw"; OUT = WORK / "out"
for p in (RAW, OUT):
    p.mkdir(parents=True, exist_ok=True)
if USE_DRIVE:
    try:
        from google.colab import drive
        drive.mount("/content/drive")
        Path(INPUT_DIR).mkdir(parents=True, exist_ok=True)
    except Exception as e:  # not in Colab
        print("Drive not mounted:", e)
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 40)
try:
    display
except NameError:  # outside IPython
    display = print
""")

code(r"""
REPO = WORK / "FINN_SC"


def find_input(name):
    # Looks for a file by name in INPUT_DIR, then in a clone of FINN_SC (cloned on first need).
    for root in [Path(INPUT_DIR)]:
        hits = list(root.rglob(name)) if root.exists() else []
        if hits:
            return hits[0]
    if not REPO.exists():
        r = subprocess.run(["git", "clone", "--depth", "1", FINN_SC_GIT, str(REPO)], capture_output=True, text=True)
        if r.returncode != 0:
            print("FINN_SC could not be cloned (private repository?):", r.stderr.strip()[:200])
            REPO.mkdir(parents=True, exist_ok=True)
    hits = list(REPO.rglob(name))
    return hits[0] if hits else None


shp = find_input("SC_Municipios_2024.shp")
assert shp is not None, ("Put SC_Municipios_2024.shp, .shx, .dbf and .prj (FINN_SC data/inputs/) in " + INPUT_DIR)
MUN = gpd.read_file(shp, encoding="cp1252")[["CD_MUN", "NM_MUN", "geometry"]]   # the .dbf has no .cpg (cp1252)
MUN["CD_MUN"] = MUN.CD_MUN.astype(str)
attr = find_input("sc_municipios_2024_atributos.csv")
if attr is not None:
    MUN = MUN.merge(pd.read_csv(attr, dtype={"CD_MUN": str})[["CD_MUN", "mesorregiao"]], on="CD_MUN", how="left")
minx, miny, maxx, maxy = MUN.to_crs(4326).total_bounds
BBOX = (minx - BBOX_MARGIN_DEG, miny - BBOX_MARGIN_DEG, maxx + BBOX_MARGIN_DEG, maxy + BBOX_MARGIN_DEG)
print(len(MUN), "municipalities; CRS", MUN.crs, "; bbox", np.round(BBOX, 3))

ARCH_REC_PATH = find_input("finn_sc_records_2003_2025.csv.gz")
T2_PATH = find_input("table2_state_emissions_2012_2025.csv")
SC_PATH = find_input("state_counts.csv")
print("archived records:", ARCH_REC_PATH, "\ntable 2:", T2_PATH, "\nstate counts:", SC_PATH)
""")

md("## 3. Functions")
code(r"""
def list_dir(url):
    # File names of an Apache directory index.
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    names = re.findall(r'href="([^"?#]+)"', r.text)
    return sorted({requests.utils.unquote(n) for n in names
                   if not n.startswith(("/", "http", "..", "mailto")) and not n.endswith("/")})


def fetch(url, dest, tries=4):
    # Downloads url to dest (cached); checks that a .gz file decompresses to the end.
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    err = None
    for k in range(tries):
        try:
            with requests.get(url, timeout=600, stream=True) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            if tmp.name.endswith(".gz.part"):
                with gzip.open(tmp, "rb") as g:
                    while g.read(1 << 24):
                        pass
            tmp.rename(dest)
            return dest
        except Exception as e:  # network or truncated file
            err = e
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"{url}: {err}")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_finn(path):
    # FINN v2.5 text file (comma-separated, header on the first line, padded names) -> DataFrame.
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", errors="replace") as f:
        df = pd.read_csv(f, skipinitialspace=True, low_memory=False)
    df.columns = [str(c).strip() for c in df.columns]
    return df


def to_tonnes(df):
    out = df.copy()
    for c in MASS_KG:
        if c in out:
            out[c] = pd.to_numeric(out[c], errors="coerce") / 1000.0
    for c, m in MOLAR_MASS.items():
        if c in out:
            out[c] = pd.to_numeric(out[c], errors="coerce") * m / 1e6
    return out


def in_bbox(df):
    x, y = pd.to_numeric(df.LONGI, errors="coerce"), pd.to_numeric(df.LATI, errors="coerce")
    return df[(x >= BBOX[0]) & (x <= BBOX[2]) & (y >= BBOX[1]) & (y <= BBOX[3])].copy()


def process_file(path, year, label, file_date=None):
    # Reads one file, keeps the records in the SC bounding box (in raw units) and returns (subset, stats).
    df = read_finn(path)
    need = {"DAY", "POLYID", "FIREID", "GENVEG", "LATI", "LONGI", "AREA"}
    miss = need - set(df.columns)
    if miss:
        raise ValueError(f"{path.name}: missing columns {sorted(miss)}")
    day = pd.to_numeric(df.DAY, errors="coerce")
    st = dict(file=Path(path).name, label=label, year=year, rows_global=len(df), md5=md5(path),
              day_min=day.min(), day_max=day.max())
    if file_date is not None:
        doy = file_date.timetuple().tm_yday
        st.update(file_date=file_date, file_doy=doy, rows_day_not_file_date=int((day != doy).sum()))
    sub = in_bbox(df)
    sub.insert(0, "file", Path(path).name); sub.insert(0, "label", label); sub.insert(0, "year", year)
    st["rows_bbox"] = len(sub)
    return sub, st


def clip_sc(sub):
    # Point in polygon (predicate "within", as FINN_SC) on the IBGE 2024 grid; adds CD_MUN, NM_MUN (and mesoregion).
    g = gpd.GeoDataFrame(sub, geometry=gpd.points_from_xy(pd.to_numeric(sub.LONGI), pd.to_numeric(sub.LATI)),
                         crs=4326).to_crs(MUN.crs)
    j = gpd.sjoin(g, MUN, how="inner", predicate="within")
    return pd.DataFrame(j.drop(columns=["geometry", "index_right"], errors="ignore"))


def add_dates(rec):
    rec = rec.copy()
    rec["DAY"] = pd.to_numeric(rec.DAY).astype(int)
    rec["date"] = pd.to_datetime(rec.year.astype(str) + "-01-01") + pd.to_timedelta(rec.DAY - 1, unit="D")
    rec["month"] = rec.date.dt.month
    return rec


def drop_exact_duplicates(rec, cols_ignore=("file", "label")):
    cols = [c for c in rec.columns if c not in cols_ignore]
    dup = rec.duplicated(cols, keep="first")
    return rec[~dup].copy(), int(dup.sum())


def distinct_days_within(lon, lat, day, radius_km):
    lo, la = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    xyz = np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    chord = 2.0 * np.sin(radius_km / (2.0 * 6371.0))
    nb = cKDTree(xyz).query_ball_point(xyz, r=chord * (1 + 1e-12))
    day = np.asarray(day)
    return np.array([len(np.unique(day[i])) for i in nb], dtype=int)


def screen(rec):
    # Persistent thermal anomalies: detections with >= SCREEN_MIN_DAYS distinct days with detections within
    # SCREEN_RADIUS_KM in the same year; returns the flagged events (year, DAY, POLYID).
    r = rec.sort_values(["year", "DAY", "POLYID", "FIREID", "GENVEG"], kind="mergesort")
    det = (r.groupby(["year", "DAY", "FIREID"], sort=True)
             .agg(lon=("LONGI", "first"), lat=("LATI", "first"), POLYID=("POLYID", "first")).reset_index())
    out = []
    for _, g in det.groupby("year"):
        g = g.copy()
        g["ndays"] = distinct_days_within(g.lon, g.lat, g.DAY, SCREEN_RADIUS_KM)
        out.append(g)
    det = pd.concat(out, ignore_index=True)
    return det[det.ndays >= SCREEN_MIN_DAYS][["year", "DAY", "POLYID"]].drop_duplicates()


def summarize(rec, by):
    # Totals by `by` (e.g. ["year"] or ["year", "month"]): records, detections, events, area and emissions (t).
    rec = rec.copy()
    rec["AREA"] = pd.to_numeric(rec.AREA)
    g = rec.groupby(by)
    out = pd.DataFrame({"records": g.size(),
                        "detections": g.apply(lambda d: d[["DAY", "FIREID"]].drop_duplicates().shape[0]),
                        "events": g.apply(lambda d: d[["DAY", "POLYID"]].drop_duplicates().shape[0]),
                        "area_km2": g.AREA.sum() / 1e6})
    for s in SPECIES:
        if s in rec:
            out[s] = g[s].sum()
    return out.reset_index()


def rel_diff(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(b == 0, np.where(a == 0, 0.0, np.inf), a / b - 1.0)


def process_many(jobs, label):
    # jobs: list of dict(url or path, year, file_date, dest). Downloads (if needed), reads, keeps the bbox subset.
    subs, stats, errors = [], [], []

    def one(j):
        p = Path(j["path"]) if "path" in j else fetch(j["url"], j["dest"])
        try:
            return process_file(p, j["year"], label, j.get("file_date"))
        finally:
            if "url" in j and not KEEP_RAW and j.get("delete", True):
                p.unlink(missing_ok=True)

    with cf.ThreadPoolExecutor(N_WORKERS) as ex:
        futs = {ex.submit(one, j): j for j in jobs}
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                s, st = f.result(); subs.append(s); stats.append(st)
            except Exception as e:
                errors.append(dict(job=str(futs[f].get("url", futs[f].get("path"))), error=str(e)[:300]))
            if k % 50 == 0 or k == len(jobs):
                print(f"  {label}: {k}/{len(jobs)} files")
    sub = pd.concat(subs, ignore_index=True) if subs else pd.DataFrame()
    return sub, pd.DataFrame(stats), pd.DataFrame(errors)


def build_records(sub):
    # bbox subset (raw units) -> SC records in tonnes, with dates; exact duplicates across files removed.
    sub = sub.copy()
    for c in ["DAY", "POLYID", "FIREID", "GENVEG", "LATI", "LONGI", "AREA", "BMASS"]:
        if c in sub:
            sub[c] = pd.to_numeric(sub[c], errors="coerce").astype(float)
    rec = add_dates(clip_sc(to_tonnes(sub)))
    rec, ndup = drop_exact_duplicates(rec)
    return rec, ndup
""")

md("## 4. Daily NRT files: availability in the NCAR folders")
code(r"""
avail = []
for loc, url in NRT_LOCATIONS.items():
    try:
        names = list_dir(url)
    except Exception as e:
        print(f"{loc}: listing failed ({e})")
        continue
    for n in names:
        m = re.match(NRT_NAME, n)
        if m:
            d = dt.datetime.strptime(m.group(1), "%Y%m%d").date()
            if d.year in YEARS:
                avail.append(dict(date=d, location=loc, url=url + n, name=n))
avail = pd.DataFrame(avail)
assert len(avail), "no NRT file found: check NRT_LOCATIONS (NCAR may have moved the files)"
all_days = pd.DataFrame({"date": [d.date() for y in YEARS for d in pd.date_range(f"{y}-01-01", f"{y}-12-31")]})
cov = all_days.merge(avail.groupby("date").location.apply(lambda s: ";".join(sorted(s))).rename("locations"),
                     on="date", how="left")
missing = cov[cov.locations.isna()].date.tolist()
print(avail.groupby("location").date.agg(["count", "min", "max"]))
for y in YEARS:
    my = [d for d in missing if d.year == y]
    print(f"{y}: {len(my)} days without a GEOS-Chem NRT file:", ", ".join(str(d) for d in my[:60]))
cov.to_csv(OUT / "nrt_coverage.csv", index=False)
""")

code(r"""
# One primary copy per day: the folder of its own year first, then 2024_FINNv2_txt, then the root.
pref = {loc: k for k, loc in enumerate(["FINN2nrt_2024", "FINN2nrt_2025", "2024_FINNv2_txt", "root"])}
avail["rank"] = avail.apply(lambda r: -1 if r.location == f"FINN2nrt_{r.date.year}" else pref[r.location], axis=1)
avail = avail.sort_values(["date", "rank"])
primary = avail.drop_duplicates("date")
jobs = [dict(url=r.url, dest=RAW / r.location / r.name, year=r.date.year, file_date=r.date) for r in primary.itertuples()]
print(len(jobs), "primary daily files to read")
t0 = time.time()
nrt_sub, nrt_stats, nrt_err = process_many(jobs, "NRT")
print(f"done in {(time.time() - t0) / 60:.1f} min; errors: {len(nrt_err)}")
nrt_stats.to_csv(OUT / "nrt_file_stats.csv", index=False)
if len(nrt_err):
    display(nrt_err)
""")

md("## 5. Checks on the daily files")
code(r"""
bad = nrt_stats[nrt_stats.rows_day_not_file_date > 0]
print("files with records whose DAY differs from the file date:", len(bad))
if len(bad):
    display(bad[["file", "file_date", "file_doy", "day_min", "day_max", "rows_day_not_file_date", "rows_global"]])

if COMPARE_DUPLICATE_COPIES:
    extra = avail[~avail.index.isin(primary.index)]
    print(len(extra), "days with a second copy in another folder")
    if len(extra):
        jobs2 = [dict(url=r.url, dest=RAW / r.location / r.name, year=r.date.year, file_date=r.date)
                 for r in extra.itertuples()]
        dup_sub, dup_stats, dup_err = process_many(jobs2, "second copies")
        cmp = (nrt_stats[["file", "md5", "rows_global", "rows_bbox"]]
               .merge(dup_stats[["file", "md5", "rows_global", "rows_bbox"]], on="file", suffixes=("_primary", "_copy")))
        cmp["identical_file"] = cmp.md5_primary == cmp.md5_copy
        print("identical copies:", int(cmp.identical_file.sum()), "of", len(cmp))
        display(cmp[~cmp.identical_file])
        cmp.to_csv(OUT / "nrt_duplicate_copies.csv", index=False)

nrt, ndup = build_records(nrt_sub)
print(f"SC records: {len(nrt):,}; exact duplicate rows removed across files: {ndup}")
key = ["year", "DAY", "POLYID", "FIREID", "GENVEG"]
print("rows sharing (year, DAY, POLYID, FIREID, GENVEG) with different values (kept, as in FINN_SC):",
      int(nrt.duplicated(key, keep=False).sum()))
print("records whose DAY falls outside its product year:", int((nrt.date.dt.year != nrt.year).sum()))
""")

md("## 6. Monthly and yearly totals (NRT, rebuilt here)")
code(r"""
flag = screen(nrt)
ev_flag = flag.groupby("year").size().rename("flagged_events")
year_tab = summarize(nrt, ["year"]).merge(ev_flag, on="year", how="left").fillna({"flagged_events": 0})
year_tab["events_screened"] = year_tab.events - year_tab.flagged_events
month_tab = summarize(nrt, ["year", "month"])
year_tab.to_csv(OUT / "nrt_yearly.csv", index=False); month_tab.to_csv(OUT / "nrt_monthly.csv", index=False)
display(year_tab)
display(month_tab)
if "mesorregiao" in nrt:
    meso = summarize(nrt, ["year", "mesorregiao"])
    meso.to_csv(OUT / "nrt_mesoregion.csv", index=False)
    display(meso)
""")

md("## 7. Comparison with FINN_SC")
code(r"""
arch = pd.DataFrame([dict(year=y, **v) for y, v in ARCHIVED_FALLBACK.items()]).set_index("year")
if T2_PATH is not None:
    t2 = pd.read_csv(T2_PATH).set_index("year")
    arch.update(t2.loc[t2.index.isin(YEARS), [c for c in SPECIES if c in t2]])
if SC_PATH is not None:
    sc = pd.read_csv(SC_PATH)
    sc = sc[(sc.sensor == "MODIS+VIIRS") & sc.year.isin(YEARS)].set_index("year")
    arch.update(sc[["records", "detections", "events", "events_screened"]])
cols = ["records", "detections", "events", "events_screened"] + SPECIES
mine = year_tab.set_index("year")[cols]
comp = pd.concat({"rebuilt": mine, "FINN_SC": arch[cols]}, axis=1)
for c in cols:
    comp[("rel_diff_%", c)] = 100 * rel_diff(mine[c], arch[c])
display(comp.T)
comp.T.to_csv(OUT / "yearly_vs_FINN_SC.csv")
""")

code(r"""
# Record by record and day by day, against the archived FINN_SC records (data/derived/finn_sc_records_2003_2025.csv.gz)
if ARCH_REC_PATH is not None:
    ar = pd.read_csv(ARCH_REC_PATH, dtype={"CD_MUN": str})
    ar = ar[(ar.sensor == "MODIS+VIIRS") & ar.year.isin(YEARS)].copy()
    for c in ["DAY", "POLYID", "FIREID", "GENVEG", "LATI", "LONGI", "AREA", "BMASS"]:
        ar[c] = pd.to_numeric(ar[c], errors="coerce").astype(float)
    ar = add_dates(ar)
    k = ["year", "DAY", "POLYID", "FIREID", "GENVEG"]
    m = nrt.merge(ar, on=k + ["LONGI", "LATI", "AREA"], how="outer", suffixes=("", "_arch"), indicator=True)
    print(m["_merge"].value_counts())
    both = m[m["_merge"] == "both"]
    for s in SPECIES:
        if s in both and s + "_arch" in both:
            d = np.nanmax(np.abs(rel_diff(both[s], both[s + "_arch"]))) if len(both) else np.nan
            print(f"{s:8s} largest relative difference in matched records: {d:.2e}")
    only_raw = m[m["_merge"] == "left_only"]; only_arch = m[m["_merge"] == "right_only"]
    only_raw.to_csv(OUT / "records_only_rebuilt.csv", index=False)
    only_arch.to_csv(OUT / "records_only_archived.csv", index=False)
    day_r = nrt.groupby(["year", "DAY"]).agg(rec_rebuilt=("CO2", "size"), CO2_rebuilt=("CO2", "sum"))
    day_a = ar.groupby(["year", "DAY"]).agg(rec_arch=("CO2", "size"), CO2_arch=("CO2", "sum"))
    dd = day_r.join(day_a, how="outer").fillna(0)
    dd["CO2_rel_diff_%"] = 100 * rel_diff(dd.CO2_rebuilt, dd.CO2_arch)
    diff_days = dd[(dd.rec_rebuilt != dd.rec_arch) | (dd["CO2_rel_diff_%"].abs() > 1e-6)]
    print("days that differ:", len(diff_days))
    display(diff_days.head(50))
    dd.reset_index().to_csv(OUT / "daily_vs_archived.csv", index=False)
    mon_a = summarize(ar, ["year", "month"])
    mon = month_tab.merge(mon_a, on=["year", "month"], how="outer", suffixes=("_rebuilt", "_arch")).fillna(0)
    for c in ["records", "CO2", "CO", "PM25"]:
        mon[c + "_rel_diff_%"] = 100 * rel_diff(mon[c + "_rebuilt"], mon[c + "_arch"])
    mon.to_csv(OUT / "monthly_vs_archived.csv", index=False)
    display(mon[["year", "month", "records_rebuilt", "records_arch", "CO2_rebuilt", "CO2_arch", "CO2_rel_diff_%"]])
else:
    print("archived records not supplied: record-level comparison skipped")
""")

md("## 8. NRT against final detections, January–April 2024")
code(r"""
fin = None
if RUN_FINAL_2024:
    try:
        names = list_dir(FINAL_2024_DIR)
    except Exception as e:
        names = []
        print("listing failed:", e)
    sel = [n for n in names if re.search(FINAL_NAME_FILTER, n, re.I) and re.search(r"\.txt(\.gz)?$", n)]
    print(len(names), "files listed;", len(sel), "selected:", sel[:10], "...")
    if not sel:
        print("No file matched FINAL_NAME_FILTER; listing:", names)
    else:
        jobs3 = [dict(url=FINAL_2024_DIR + n, dest=RAW / "final2024" / n, year=2024) for n in sel]
        fin_sub, fin_stats, fin_err = process_many(jobs3, "final 2024")
        fin_stats.to_csv(OUT / "final2024_file_stats.csv", index=False)
        fin, fndup = build_records(fin_sub)
        print(f"SC records (final): {len(fin):,}; exact duplicates removed: {fndup}; months:",
              sorted(fin.month.unique()))
        months = sorted(fin.month.unique())
        a = summarize(nrt[(nrt.year == 2024) & nrt.month.isin(months)], ["year", "month"])
        b = summarize(fin, ["year", "month"])
        cmpf = a.merge(b, on=["year", "month"], how="outer", suffixes=("_NRT", "_final")).fillna(0)
        for c in ["records", "detections", "events", "area_km2"] + SPECIES:
            cmpf[c + "_final_over_NRT"] = cmpf[c + "_final"] / cmpf[c + "_NRT"]
        cmpf.to_csv(OUT / "final_vs_nrt_2024_jan_apr.csv", index=False)
        display(cmpf[["month"] + [c for c in cmpf if c.endswith("_final_over_NRT")]])
""")

md("## 9. Optional: other FINN files placed in Drive (EXTRA_DIRS)")
code(r"""
extra_tabs = {}
for label, folder in EXTRA_DIRS.items():
    files = sorted([p for p in Path(folder).glob("*") if re.search(r"\.txt(\.gz)?$", p.name)])
    print(label, ":", len(files), "files")
    jobs4 = []
    for p in files:
        y = re.search(r"(20\d{2})", p.name)
        if y and int(y.group(1)) in YEARS:
            jobs4.append(dict(path=p, year=int(y.group(1))))
    if not jobs4:
        continue
    s, st, er = process_many(jobs4, label)
    r, _ = build_records(s)
    t = summarize(r, ["year", "month"])
    extra_tabs[label] = t
    t.to_csv(OUT / f"monthly_{re.sub(r'[^A-Za-z0-9]+', '_', label)}.csv", index=False)
    j = month_tab.merge(t, on=["year", "month"], how="outer", suffixes=("_NRT", "_" + label)).fillna(0)
    j["CO2_ratio"] = j["CO2_" + label] / j["CO2_NRT"]
    display(j[["year", "month", "records_NRT", "records_" + label, "CO2_NRT", "CO2_" + label, "CO2_ratio"]])
""")

md("## 10. Figures and outputs")
code(r"""
fig, axes = plt.subplots(1, len(YEARS), figsize=(6 * len(YEARS), 3.6), sharey=True)
axes = np.atleast_1d(axes)
for ax, y in zip(axes, YEARS):
    m = month_tab[month_tab.year == y].set_index("month").reindex(range(1, 13)).fillna(0)
    ax.bar(m.index - 0.2, m.CO2 / 1e3, width=0.4, label="NRT rebuilt here")
    if ARCH_REC_PATH is not None:
        ma = mon_a[mon_a.year == y].set_index("month").reindex(range(1, 13)).fillna(0)
        ax.bar(ma.index + 0.2, ma.CO2 / 1e3, width=0.4, label="FINN_SC archived")
    if fin is not None and y == 2024:
        mf = summarize(fin, ["year", "month"]).set_index("month")
        ax.plot(mf.index, mf.CO2 / 1e3, "ko", label="final detections (Jan-Apr)")
    ax.set_title(str(y)); ax.set_xticks(range(1, 13)); ax.set_xlabel("month")
axes[0].set_ylabel("CO$_2$ (kt)"); axes[0].legend(fontsize=8)
plt.tight_layout(); plt.savefig(OUT / "monthly_CO2.png", dpi=200); plt.show()

nrt.drop(columns=["date"]).to_csv(OUT / "nrt_SC_records_2024_2025.csv.gz", index=False)
if USE_DRIVE and Path(DRIVE_DIR).exists():
    dst = Path(DRIVE_DIR) / "out"; dst.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*"):
        shutil.copy(p, dst / p.name)
    print("outputs copied to", dst)
print(sorted(p.name for p in OUT.glob("*")))
""")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}, "colab": {"provenance": []}},
      "nbformat": 4, "nbformat_minor": 5}
json.dump(nb, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("written", sys.argv[1], len(cells), "cells")
