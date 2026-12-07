"""Builds FINN_2024_2025_NRT_vs_v291_colab.ipynb: FINN v2.5.1 NRT (NCAR ACOM) against FINNv2.9.1 final (NCAR GDEX d312009)
for Santa Catarina, 2024-2025, with the January-April 2024 three-way comparison and an optional overlap year."""
import json
import textwrap
import sys

cells = []


def md(s):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": s.strip("\n").splitlines(True)})


def code(s):
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                  "source": s.strip("\n").splitlines(True)})




def gcode(s):
    # record-level cell: runs only when FINNv2.9.1 text (each fire) files were found
    b = textwrap.indent(s.strip("\n"), "    ")
    code("if HAVE_TXT:\n" + b + "\nelse:\n    print('skipped: no FINNv2.9.1 text (each fire) file was found (section 5)')")


md(r"""
# FINN 2024–2025 in Santa Catarina: daily NRT files (FINN v2.5.1) against the final files (FINNv2.9.1)

**Why.** The inventory, the article v8 and FINN_SC use, for 2024 and 2025, the daily near-real-time (NRT) files
`FINNv2.5.1_modvrs_nrt_GEOSCHEM_YYYYMMDD.txt.gz` of the NCAR ACOM folder. The check of 17 Nov 2026
(`FINN_2024_2025_check_colab.ipynb`) reproduced FINN_SC exactly from those files, but showed that no NRT file exists for
40 days of 2024 (24 Feb; 9–18 Jul; 25 Jul–1 Aug; 7–9 Aug; 9–15 and 26–30 Sep; 4–9 Nov) and 2 days of 2025 (29 Apr,
14 Nov), and that, for January–April 2024, the files computed from final detections (FINNv2.5.1, `2024_FINNv2final`)
gave 12.6% less CO₂ than the NRT files. The FINN wiki page *Emissions for 2024-2025* (L. Emmons, updated 30 Oct 2026)
states that "Emissions for 2024-2025 have been calculated from final fire detections with the FINNv2.9.1 code, which is
very similar to FINNv2.5", and that "Txt and 0.1x0.1 nc files (in the same format as v2.5) are now available on the NCAR
GDEX repository with the v2.5 files" (dataset d312009, https://gdex.ucar.edu/datasets/d312009/).

**Two routes.**

* **Route T, text files ("each fire", sections 6–13).** The same records as FINN_SC: point-in-polygon clipping on the
  IBGE 2024 grid, detections, fire events, screening, area, municipalities and emissions. It needs the FINNv2.9.1 text
  files of 2024–2025.
* **Route G, gridded files (section 14).** The 0.1° × 0.1° netCDF files, one per species and year, at
  `https://osdf-director.osg-htc.org/ncar/gdex/d312009/modisviirs_<year>/`: `FINNv2.9.1_modvrs_<SPECIES>_0.1x0.1_<year>0101_<year>1231.nc`
  for 2024–2025 and `emissions-finnv2.5modvrs_<SPECIES>_bb_surface_daily_<year>0101-<year>1231_0.1x0.1.nc` for 2012–2023
  (address and names taken from the download lists that GDEX generated for d312009 on 17 Nov 2026; the lists hold only
  netCDF files). The 2012–2023 files are compared with the FINN_SC records of the same years on the same cells: they
  check the unit conversion and the gridding of route G against data already known, before route G is used for
  2024–2025, and they give a 2012–2025 series built only from final files. They give
  emissions only (no detections, events, area or municipalities). To compare like with like, the NRT records are summed
  on the same 0.1° cells, and the comparison uses the cells that lie entirely inside Santa Catarina ("interior cells"),
  where every record is inside the State; the State total of v2.9.1 is also estimated by weighting each cell by the
  fraction of its area inside the State (an approximation at the border).

**Questions** (Q1–Q3 are answered by both routes; Q4 by both for emissions; Q5–Q8 need route T):

| # | Question | Route T | Route G |
|---|---|---|---|
| Q1 | Which days do the FINNv2.9.1 files cover, and do they fill the 42 days without an NRT file? | 7 | 14 |
| Q2 | How much fire activity fell on those days in 2024 (measured, not estimated from other years)? | 9 | 14 |
| Q3 | How different are v2.9.1 and NRT, on all days and on the days both cover? | 9 | 14 |
| Q4 | Jan–Apr 2024: detections (NRT → final, code v2.5.1) against code (final v2.5.1 → final v2.9.1) | 10 | 14 |
| Q5 | Are the detections the same? (point matching day by day) | 10, 11 | – |
| Q6 | Same columns, units, ID convention and emission factors? | 8 | units, 14 |
| Q7 | Does v2.9.1 reproduce the files used for 2012–2023 in a year present in both? (series break) | 12 | – |
| Q9 | Do the gridded v2.5 files reproduce the FINN_SC records of 2012–2023 (check of route G), and what is the 2012–2025 series from final files? | – | 14 |
| Q8 | Which statements of the texts change? | 13 | 14 (emissions) |

**FINNv2.9.1: use with care.** FINNv2.9.1 is not a continuation of the FINN files used for 2012–2023 or of the NRT files of 2024–2025. (1) *Model code*: a newer code, described by NCAR as very similar to FINN v2.5; over Santa Catarina, for January–April 2024, FINNv2.9.1 gave 0.84 times the CO2 of the final FINN v2.5.1 files computed from the same detections, an effect as large as that of the detections (final FINN v2.5.1 / NRT: 0.86). (2) *Detections*: final, like 2012–2023; the NRT files use provisional detections. (3) *Speciation*: no GEOS-Chem file (MOZART, SAPRC or base_FRP); the speciation file is expected to change only the organic compounds, which this notebook checks through the archive headers and the implied emission factors. (4) *Grids*: the PM2.5, OC and BC fields are in molecules per unit area without a molecular weight. Report the change of version whenever FINNv2.9.1 values are set beside or joined with other years (article v9, Section 4.4; FINN_SC `results/FINN_check/v9_analysis/`).

**Where the files come from (section 5).** Every FINN link found in a GDEX download list placed in `MyDrive/FINN_check/`
(`gdex*.ipynb` or `gdex*.py`, as generated by GDEX → *Data Access*, or `gdex*.txt`), in `MANUAL_URLS`, in the folders listed at run
time, or already in Drive (`gdex_v291/` for text files, `gdex_v291_nc/` for netCDF). The netCDF links of the 10 species
used here and the six per-fire archives of 2024–2025 (MODIS+VIIRS) are also written in the settings. **Route T (version of 18 Nov 2026).** The folder listing of the run of
17 Nov 2026 showed the FINNv2.9.1 text files of 2024 and 2025 as one `.tgz` archive per year, sensor and speciation
(`<year>_eachfire_modisviirs/FINNv2.9.1_modvrs_{MOZART,SAPRC,base_FRP}_<year>.tgz`; no GEOS-Chem archive). The run of
17 Nov looked only for `.txt` and `.txt.gz` names and skipped route T. This version also takes `.tgz`, `.tar.gz` and
`.tar` archives, extracts their text files and reads them. With `MECH_PREFERENCE = "auto"` it first reads the header
of each archive (only its first bytes) and takes the speciation file that holds every species of the article in both
years, in the order GEOS-Chem, `base_FRP` (in the NCAR NRT folder, files with that name hold the non-VOC species and the
fire radiative power), MOZART, SAPRC; the headers are saved in `v291_archive_headers_2024_2025.csv`. Species absent from the
files are listed and left out of the comparisons. The outputs go to `MyDrive/FINN_check/out_v291_perfire/`, so the
outputs of the 17 Nov 2026 run (`out_v291/`) stay as they are.

**Inputs** (`MyDrive/FINN_check/inputs/`, or cloned from FINN_SC if the repository is reachable): the IBGE 2024 municipal
grid `SC_Municipios_2024.shp/.shx/.dbf/.prj` (required), `sc_municipios_2024_atributos.csv` (mesoregions),
`finn_sc_records_2003_2025.csv.gz` (sections 12 and 14), and, optionally, `table2_state_emissions_2012_2025.csv`,
`state_counts.csv`, `mapbiomas_state.csv` and `municipal_events_by_year.csv` (their 2023–2025 values are also written in
the settings). The SC records of the NRT files rebuilt on 17 Nov 2026 (`MyDrive/FINN_check/out/nrt_SC_records_2024_2025.csv.gz`,
with `nrt_coverage.csv` and `nrt_file_stats.csv`) are reused when present; set `REUSE_NRT_RECORDS = False` to download
the 689 NRT files again (about 10 minutes).

Outputs: `/content/finn_v291/out/`, copied to `MyDrive/FINN_check/out_v291_perfire/`, with `SUMMARY.md` at the end.
""")
md("## 1. Settings")
code(r"""
YEARS = [2024, 2025]

USE_DRIVE = True
DRIVE_DIR = "/content/drive/MyDrive/FINN_check"
INPUT_DIR = DRIVE_DIR + "/inputs"
PREVIOUS_OUT = DRIVE_DIR + "/out"          # outputs of FINN_2024_2025_check_colab.ipynb (17 Nov 2026)
OUT_DRIVE = DRIVE_DIR + "/out_v291_perfire"   # new folder: the outputs of the 17 Nov 2026 run (out_v291) stay as they are
FINN_SC_GIT = "https://github.com/jessicajcss/FINN_SC.git"   # tried only if an input is missing from INPUT_DIR

# --- FINN v2.5.1 NRT, NCAR ACOM ---
REUSE_NRT_RECORDS = True
BASE = "https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt"
NRT_LOCATIONS = {"FINN2nrt_2024": f"{BASE}/FINN2nrt_2024/", "FINN2nrt_2025": f"{BASE}/FINN2nrt_2025/",
                 "2024_FINNv2_txt": f"{BASE}/2024_FINNv2_txt/", "root": f"{BASE}/"}
NRT_NAME = r"^FINNv2\.5\.1_modvrs_nrt_GEOSCHEM_(\d{8})\.txt\.gz$"
# FINNv2.5.1 from final detections, January-April 2024 (README entry of 2025-03-22; names seen on 17 Nov 2026)
FINAL_2024_DIR = f"{BASE}/2024_FINNv2final/eachfire_txt/"
FINAL_2024_NAME = r"^FINNv2\.5\.1_modvrs_GEOSCHEM_(\d{8})_c\d{8}\.txt\.gz$"
RUN_JAN_APR_2024 = True

# --- FINNv2.9.1 from final detections, NCAR GDEX d312009 ---
# Download address and folder names from the download notebook generated by GDEX for d312009 (17 Nov 2026)
GDEX_OSDF = "https://osdf-director.osg-htc.org/ncar/gdex/d312009/"
GDEX_LIST_GLOBS = [DRIVE_DIR + "/gdex*.ipynb", DRIVE_DIR + "/gdex*.py", DRIVE_DIR + "/gdex*.txt"]   # GDEX download lists
# per-fire archives of FINNv2.9.1 (MODIS+VIIRS), names and folders as listed by GDEX_OSDF in the run of 17 Nov 2026
# (out_v291/gdex_catalog.csv); kept here so route T works even if the folder listing fails. Add other links if needed.
MANUAL_URLS = [GDEX_OSDF + f"{y}_eachfire_modisviirs/FINNv2.9.1_modvrs_{m}_{y}.tgz"
               for y in (2024, 2025) for m in ("base_FRP", "MOZART", "SAPRC")]
# folder listing is also tried (OSDF may not list folders; the lists above are the reliable source)
GDEX_BASES = [GDEX_OSDF, "https://data.gdex.ucar.edu/d312009/", "https://osdf-data.gdex.ucar.edu/ncar/gdex/d312009/",
              "https://data-osdf.rda.ucar.edu/ncar/rda/d312009/"]
GDEX_FOLDER_TEMPLATES = ["modisviirs_{year}/", "{year}_eachfire_modisviirs/", "eachfire_modisviirs_{year}/"]
GDEX_SCAN_YEARS = list(range(2012, 2026))   # which years hold v2.9.1 files (for section 12)
V291_PATTERN = r"FINNv2\.9"                  # version in the file name
SENSOR_PATTERN = r"_modvrs_"                 # MODIS+VIIRS, as the NRT files
MECH_PREFERENCE = "auto"   # "auto": reads the header of each archive (only its first bytes) and takes the speciation
#   file that holds all SPECIES in every year, in the order GEOS-Chem, base_FRP, MOZART, SAPRC (else the one with most
#   species); or a list such as ["GEOS", "base", "MOZ", "SAPRC", ""] to choose by name only
ARCHIVE_RE = r"\.(?:tgz|tar\.gz|tar)$"     # per-fire files distributed as archives (GDEX, 2024-2025)
MEMBER_RE = r"\.(?:txt|txt\.gz|csv|csv\.gz)$"   # text files kept from an archive
V291_LOCAL_DIR = DRIVE_DIR + "/gdex_v291"    # text files downloaded by hand
OVERLAP_YEARS = "auto"   # "auto": the most recent year <= 2023 with v2.9.1 text files; [] to skip; or e.g. [2023]

# --- route G: 0.1-degree netCDF files (one per species and year) ---
# names from the GDEX download lists of d312009 (17 Nov 2026): FINNv2.9.1 for 2024-2025 and FINN v2.5 for 2012-2023
RUN_GRIDDED = True
GRID_SPECIES = ["CO2", "CO", "CH4", "NH3", "SO2", "NO", "NO2", "PM25", "OC", "BC"]   # 2024-2025; ["CO2"] for a quick run
HISTORY_YEARS = list(range(2012, 2024))      # v2.5 gridded files compared with the FINN_SC records (check of route G)
HISTORY_SPECIES = ["CO2"]                    # add species if wanted (NH3 is MOZART-NH3 in the v2.5 files)
NC_PATTERNS = [
    r"^emissions-finnv(?P<ver>[\d.]+)modvrs_(?P<sp>.+?)_bb_surface_daily_(?P<d0>\d{8})-(?P<d1>\d{8})_0\.1x0\.1\.nc$",
    r"^FINNv(?P<ver>[\d.]+)_modvrs_(?P<sp>.+?)_0\.1x0\.1_(?P<d0>\d{8})_(?P<d1>\d{8})\.nc$",
]
NC_URLS = ([f"{GDEX_OSDF}modisviirs_{y}/FINNv2.9.1_modvrs_{sp}_0.1x0.1_{y}0101_{y}1231.nc"
            for y in YEARS for sp in GRID_SPECIES]
           + [f"{GDEX_OSDF}modisviirs_{y}/emissions-finnv2.5modvrs_{'MOZART-NH3' if sp == 'NH3' else sp}"
              f"_bb_surface_daily_{y}0101-{y}1231_0.1x0.1.nc" for y in HISTORY_YEARS for sp in HISTORY_SPECIES])
NC_LOCAL_DIR = DRIVE_DIR + "/gdex_v291_nc"   # netCDF files downloaded by hand
KEEP_NC = False
EARTH_RADIUS_M = 6371000.0                   # sphere for the cell areas
# South America Albers equal-area conic (ESRI:102033 parameters), for the area of each cell inside the State
EQUAL_AREA = "+proj=aea +lat_1=-5 +lat_2=-42 +lat_0=-32 +lon_0=-60 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs"

N_WORKERS = 8         # NCAR ACOM
N_WORKERS_GDEX = 3    # GDEX limits each user to 10 concurrent download streams (GDEX FAQ)
KEEP_RAW = False
CHUNK_ROWS = 1_000_000
BBOX_MARGIN_DEG = 0.1
SCREEN_RADIUS_KM, SCREEN_MIN_DAYS = 1.0, 16
MATCH_RADIUS_KM = 0.2   # same-day point matching between products (coordinates are given to 0.001 degree)

# FINN_SC config/config.yml (conversion section)
MOLAR_MASS = {"CO2": 44.01, "CO": 28.01, "CH4": 16.04, "H2": 2.016, "SO2": 64.07, "NH3": 17.03, "NO": 30.01,
              "NO2": 46.01, "ACET": 58.08, "ALD2": 44.05, "ALK4": 58.12, "BENZ": 78.11, "C2H2": 26.04,
              "C2H4": 28.05, "C2H6": 30.07, "C3H8": 44.10, "CH2O": 30.03, "GLYC": 60.05, "GLYX": 58.04,
              "HAC": 74.08, "MEK": 72.11, "MGLY": 72.06, "PRPE": 42.08, "TOLU": 92.14, "XYLE": 106.17}
MASS_KG = ["BC", "OC", "PM25", "PM10", "NOXasNO", "NMOC", "NMHC", "TPM", "TPC"]
SPECIES = ["CO2", "CO", "PM25", "OC", "NOXasNO", "CH4", "NH3", "NMOC", "BC", "SO2"]   # Table 2 of the article

# FINN_SC values used if the tables are not supplied (results/tables/*.csv of FINN_SC, v8)
FINN_SC_2023 = dict(CO2=3325478.180364, CO=210361.9302385, PM25=25161.99954, events_screened=4940, area_km2=2114.27041)
MAPBIOMAS_SC_KM2 = {2023: 111.54378885034885, 2024: 175.17015280723916}       # mapbiomas_state.csv
MUN_CHECK = {(2024, "Lages"): 626, (2024, "São Joaquim"): 429,                # municipal_events_by_year.csv
             (2025, "Lages"): 429, (2025, "São Joaquim"): 340}
# share of the annual total on the 40 calendar dates missing in 2024, in 2012-2023 and 2025
# (FINN_SC_pipeline_v2/results/FINN_check/gap_analysis/gap_summary.csv, 17 Nov 2026)
GAP_CLIMATOLOGY_PCT = {"CO2": dict(min=6.88, q25=12.11, median=20.92, q75=23.82, max=37.30),
                       "events": dict(min=9.03, q25=11.23, median=19.40, q75=24.39, max=35.42),
                       "area_km2": dict(min=6.96, q25=12.70, median=21.08, q75=24.35, max=37.30)}
""")

md("## 2. Environment and inputs")
code(r"""
import subprocess, sys
try:
    import geopandas  # noqa: F401
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "geopandas"], check=True)

import os, re, glob, gzip, shutil, time, datetime as dt, concurrent.futures as cf
from pathlib import Path
from urllib.parse import urlparse, unquote
import numpy as np, pandas as pd, requests, geopandas as gpd
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree

WORK = Path("/content/finn_v291"); RAW = WORK / "raw"; OUT = WORK / "out"
for p in (RAW, OUT):
    p.mkdir(parents=True, exist_ok=True)
if USE_DRIVE:
    try:
        from google.colab import drive
        drive.mount("/content/drive")
        Path(INPUT_DIR).mkdir(parents=True, exist_ok=True)
    except Exception as e:  # not in Colab
        print("Drive not mounted:", e)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 200)
try:
    display
except NameError:  # outside IPython
    display = print
SUMMARY = []   # lines of SUMMARY.md


def note(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    SUMMARY.append(s)
""")

code(r"""
REPO = WORK / "FINN_SC"


def find_input(name):
    # Looks for a file by name in INPUT_DIR, then in a clone of FINN_SC (cloned on first need).
    root = Path(INPUT_DIR)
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
assert shp is not None, "Put SC_Municipios_2024.shp, .shx, .dbf and .prj (FINN_SC data/inputs/) in " + INPUT_DIR
MUN = gpd.read_file(shp, encoding="cp1252")[["CD_MUN", "NM_MUN", "geometry"]]   # the .dbf has no .cpg (cp1252)
MUN["CD_MUN"] = MUN.CD_MUN.astype(str)
attr = find_input("sc_municipios_2024_atributos.csv")
if attr is not None:
    MUN = MUN.merge(pd.read_csv(attr, dtype={"CD_MUN": str})[["CD_MUN", "mesorregiao"]], on="CD_MUN", how="left")
MESO = dict(zip(MUN.NM_MUN, MUN.mesorregiao)) if "mesorregiao" in MUN else {}
minx, miny, maxx, maxy = MUN.to_crs(4326).total_bounds
BBOX = (minx - BBOX_MARGIN_DEG, miny - BBOX_MARGIN_DEG, maxx + BBOX_MARGIN_DEG, maxy + BBOX_MARGIN_DEG)
print(len(MUN), "municipalities; CRS", MUN.crs, "; bbox", np.round(BBOX, 3))

ARCH_REC_PATH = find_input("finn_sc_records_2003_2025.csv.gz")
T2_PATH = find_input("table2_state_emissions_2012_2025.csv")
SC_PATH = find_input("state_counts.csv")
MB_PATH = find_input("mapbiomas_state.csv")
MUNEV_PATH = find_input("municipal_events_by_year.csv")
if T2_PATH is not None:
    t2 = pd.read_csv(T2_PATH).set_index("year")
    FINN_SC_2023.update({k: float(t2.loc[2023, k]) for k in ("CO2", "CO", "PM25") if k in t2})
if SC_PATH is not None:
    s = pd.read_csv(SC_PATH)
    s = s[(s.sensor == "MODIS+VIIRS") & (s.year == 2023)]
    if len(s):
        FINN_SC_2023["events_screened"] = int(s.events_screened.iloc[0])
if MB_PATH is not None:
    m = pd.read_csv(MB_PATH)
    MAPBIOMAS_SC_KM2.update(dict(zip(m.year, m.mb)))
    FINN_SC_2023["area_km2"] = float(m.loc[m.year == 2023, "finn"].iloc[0])
if MUNEV_PATH is not None:
    m = pd.read_csv(MUNEV_PATH)
    MUN_CHECK.update({(int(r.year), r.mun_event): int(r.events) for r in m[m.year.isin(YEARS)].itertuples()
                      if r.mun_event in ("Lages", "São Joaquim")})
print("archived records:", ARCH_REC_PATH)
print("FINN_SC 2023:", FINN_SC_2023)
""")

md("## 3. Functions")
code(r"""
ALIASES = {"LAT": "LATI", "LATITUDE": "LATI", "LON": "LONGI", "LONG": "LONGI", "LONGITUDE": "LONGI"}
KEYCOLS = ["DAY", "POLYID", "FIREID", "GENVEG", "LATI", "LONGI", "AREA", "BMASS"]
NEED = {"DAY", "POLYID", "FIREID", "GENVEG", "LATI", "LONGI", "AREA"}
PERIOD_RE = re.compile(r"_((?:19|20)\d{2})(\d{2})?(\d{2})?(?:_c\d{8})?\.txt(?:\.gz)?$")


def norm_cols(cols):
    out = []
    for c in cols:
        u = str(c).strip()
        if u.upper() in ALIASES:
            u = ALIASES[u.upper()]
        elif u.upper() in KEYCOLS:
            u = u.upper()
        out.append(u)
    return out


RANGE_RE = re.compile(r"_((?:19|20)\d{6})_((?:19|20)\d{6})(?:_c\d{8})?\.(?:txt(?:\.gz)?|nc)$")


def file_info(name):
    # version, sensor, year, month, day, granularity and creation date from a FINN file name
    y = mo = d = gran = None
    r = RANGE_RE.search(name)
    m = PERIOD_RE.search(name)
    if r:                                   # e.g. ..._20240101_20241231.txt.gz
        d0, d1 = r.groups()
        y = int(d0[:4])
        if d0 == d1:
            mo, d, gran = int(d0[4:6]), int(d0[6:]), "daily"
        elif d0[4:] == "0101" and d1[4:] == "1231" and d0[:4] == d1[:4]:
            gran = "annual"
        elif d0[:6] == d1[:6] and d0[6:] == "01":
            mo, gran = int(d0[4:6]), "monthly"
        else:
            gran = "range"
    elif m:
        y = int(m.group(1)); mo = int(m.group(2)) if m.group(2) else None; d = int(m.group(3)) if m.group(3) else None
        gran = "daily" if d else ("monthly" if mo else "annual")
    else:                                   # archive, e.g. FINNv2.9.1_modvrs_base_FRP_2024.tgz
        a = re.search(r"_((?:19|20)\d{2})(?:_c\d{8})?\.(?:tgz|tar\.gz|tar)$", name)
        if a:
            y, gran = int(a.group(1)), "annual"
    v = re.search(r"FINNv(\d+(?:\.\d+)*)", name)
    c = re.search(r"_c(\d{8})", name)
    return dict(version=v.group(1) if v else None,
                sensor="MODIS+VIIRS" if "_modvrs_" in name else ("MODIS" if "_mod_" in name else None),
                year=y, month=mo, day=d, granularity=gran, cdate=c.group(1) if c else "")


def list_dir(url, timeout=120):
    # (status, files, subfolders) of a web directory index; status is the HTTP code or the error text
    try:
        r = requests.get(url, timeout=timeout)
    except Exception as e:
        return repr(e)[:120], [], []
    if r.status_code != 200:
        return r.status_code, [], []
    path = urlparse(url).path
    files, dirs = set(), set()
    for h in re.findall(r'href="([^"?#]+)"', r.text):
        h = unquote(h)
        if h.startswith(("http://", "https://")):
            hp = urlparse(h)
            if hp.netloc != urlparse(url).netloc:
                continue
            h = hp.path
        if h.startswith("/"):
            if not h.startswith(path) or h == path:
                continue
            h = h[len(path):]
        if not h or h.startswith(("..", "mailto", "?", "#")):
            continue
        if h.endswith("/"):
            if h.count("/") == 1:
                dirs.add(h)
        elif "/" not in h:
            files.add(h)
    return 200, sorted(files), sorted(dirs)


def fetch(url, dest, tries=4):
    # Downloads url to dest (cached); a .gz file must start with the gzip signature and decompress to the end.
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    err = None
    for k in range(tries):
        try:
            with requests.get(url, timeout=900, stream=True) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            if dest.name.endswith(".gz"):
                with open(tmp, "rb") as f:
                    head = f.read(200)
                if head[:2] != b"\x1f\x8b":
                    raise ValueError("the server did not return a gzip file (login page or error?): "
                                     + head.decode("latin-1", "replace")[:120])
                with gzip.open(tmp, "rb") as g:
                    while g.read(1 << 24):
                        pass
            tmp.rename(dest)
            return dest
        except ValueError:
            raise
        except requests.HTTPError as e:   # 4xx: the file is not there or not allowed; no retry
            if e.response is not None and e.response.status_code < 500:
                raise RuntimeError(f"{url}: HTTP {e.response.status_code}")
            err = e
            time.sleep(5 * (k + 1))
        except requests.exceptions.ProxyError as e:
            raise RuntimeError(f"{url}: {e}")
        except Exception as e:  # network error or truncated file
            err = e
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"{url}: {err}")


def iter_chunks(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", errors="replace") as f:
        for ch in pd.read_csv(f, skipinitialspace=True, chunksize=CHUNK_ROWS, low_memory=False):
            ch.columns = norm_cols(ch.columns)
            yield ch


def in_bbox(df):
    x, y = pd.to_numeric(df.LONGI, errors="coerce"), pd.to_numeric(df.LATI, errors="coerce")
    return df[(x >= BBOX[0]) & (x <= BBOX[2]) & (y >= BBOX[1]) & (y <= BBOX[3])].copy()


def process_file(path, label, year=None, file_date=None):
    # Reads one file in chunks; keeps the records in the SC box (raw units); counts global rows per DAY.
    path = Path(path)
    year = year or file_info(path.name)["year"]
    if year is None:
        raise ValueError(f"{path.name}: no year in the file name")
    subs, n, header, dc = [], 0, None, {}
    for ch in iter_chunks(path):
        if header is None:
            header = list(ch.columns)
            miss = NEED - set(header)
            if miss:
                raise ValueError(f"{path.name}: missing columns {sorted(miss)}; header: {header[:20]}")
        day = pd.to_numeric(ch.DAY, errors="coerce")
        n += len(ch)
        for k, v in day.value_counts().items():
            dc[int(k)] = dc.get(int(k), 0) + int(v)
        s = in_bbox(ch)
        if len(s):
            subs.append(s)
    sub = pd.concat(subs, ignore_index=True) if subs else pd.DataFrame(columns=header or [])
    sub.insert(0, "file", path.name); sub.insert(0, "label", label); sub.insert(0, "year", year)
    st = dict(file=path.name, label=label, year=year, rows_global=n, rows_bbox=len(sub),
              day_min=min(dc) if dc else None, day_max=max(dc) if dc else None, header="|".join(header or []))
    if file_date is not None:
        st.update(file_date=file_date, rows_day_not_file_date=n - dc.get(file_date.timetuple().tm_yday, 0))
    days = pd.DataFrame({"label": label, "year": year, "DAY": list(dc), "rows_global": list(dc.values())})
    return sub, st, days


def process_many(jobs, label, workers):
    # jobs: dict(url, dest) or dict(path), with year and file_date when known
    subs, stats, errors, days = [], [], [], []

    def one(j):
        p = Path(j["path"]) if "path" in j else fetch(j["url"], j["dest"])
        try:
            return process_file(p, label, j.get("year"), j.get("file_date"))
        finally:
            if ("url" in j and not KEEP_RAW) or j.get("tmp"):
                p.unlink(missing_ok=True)

    with cf.ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(one, j): j for j in jobs}
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                s, st, d = f.result()
                subs.append(s); stats.append(st); days.append(d)
            except Exception as e:
                errors.append(dict(job=str(futs[f].get("url", futs[f].get("path"))), error=str(e)[:400]))
            if k % 50 == 0 or k == len(jobs):
                print(f"  {label}: {k}/{len(jobs)} files")
    sub = pd.concat([s for s in subs if len(s)], ignore_index=True) if any(len(s) for s in subs) else pd.DataFrame()
    days = pd.concat(days, ignore_index=True) if days else pd.DataFrame(columns=["label", "year", "DAY", "rows_global"])
    return sub, pd.DataFrame(stats), pd.DataFrame(errors), days


def to_tonnes(df):
    out = df.copy()
    for c in MASS_KG:
        if c in out:
            out[c] = pd.to_numeric(out[c], errors="coerce") / 1000.0
    for c, m in MOLAR_MASS.items():
        if c in out:
            out[c] = pd.to_numeric(out[c], errors="coerce") * m / 1e6
    return out


def clip_sc(sub):
    # Point in polygon (predicate "within", as FINN_SC) on the IBGE 2024 grid
    g = gpd.GeoDataFrame(sub, geometry=gpd.points_from_xy(pd.to_numeric(sub.LONGI), pd.to_numeric(sub.LATI)),
                         crs=4326).to_crs(MUN.crs)
    j = gpd.sjoin(g, MUN, how="inner", predicate="within")
    return pd.DataFrame(j.drop(columns=["geometry", "index_right"], errors="ignore"))


def add_dates(rec):
    rec = rec.copy()
    rec["DAY"] = pd.to_numeric(rec.DAY).astype(int)
    rec["date"] = pd.to_datetime(rec.year.astype(int).astype(str) + "-01-01") + pd.to_timedelta(rec.DAY - 1, unit="D")
    rec["month"] = rec.date.dt.month
    return rec


def build_records(sub):
    # box subset (raw units) -> SC records in tonnes with dates; exact duplicate rows removed (as FINN_SC)
    if sub is None or not len(sub):
        return pd.DataFrame(), 0
    sub = sub.copy()
    for c in KEYCOLS:
        if c in sub:
            sub[c] = pd.to_numeric(sub[c], errors="coerce").astype(float)
    rec = add_dates(clip_sc(to_tonnes(sub)))
    cols = [c for c in rec.columns if c not in ("file", "label")]
    dup = rec.duplicated(cols, keep="first")
    return rec[~dup].copy(), int(dup.sum())


def id_convention(rec):
    # FINN_SC found FIREID = one detection (one coordinate) and POLYID = the daily polygon, the reverse of the README.
    r = rec.assign(_la=rec.LATI.round(4), _lo=rec.LONGI.round(4))
    f = r.groupby(["year", "DAY", "FIREID"])[["_la", "_lo"]].nunique().max(axis=1)
    p = r.groupby(["year", "DAY", "POLYID"])[["_la", "_lo"]].nunique().max(axis=1)
    sf, sp = 100 * (f == 1).mean(), 100 * (p == 1).mean()
    conv = "FIREID=detection" if sf >= 99.9 else ("POLYID=detection" if sp >= 99.9 else "unclear")
    return conv, round(sf, 3), round(sp, 3)


def harmonize_ids(rec, label):
    # checked year by year; FIREID and POLYID are swapped in a year whose files follow the README convention
    parts = []
    for y, r in rec.groupby("year", sort=True):
        conv, sf, sp = id_convention(r)
        note(f"{label} {y}: ID convention {conv} (single coordinate per FIREID {sf}%, per POLYID {sp}%)")
        if conv == "POLYID=detection":
            note(f"  {label} {y}: FIREID and POLYID swapped so that detections and events are counted as in FINN_SC")
            r = r.rename(columns={"FIREID": "POLYID", "POLYID": "FIREID"})
        elif conv == "unclear":
            note(f"  WARNING {label} {y}: detections and events are not comparable with FINN_SC; use 'points' and area")
        parts.append(r)
    return pd.concat(parts, ignore_index=True) if parts else rec


def _xyz(lon, lat):
    lo, la = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def screen(rec):
    # Persistent thermal anomalies (FINN_SC events.py): >= SCREEN_MIN_DAYS distinct days with detections within
    # SCREEN_RADIUS_KM in the same year; returns the flagged events (year, DAY, POLYID).
    if not len(rec):
        return pd.DataFrame(columns=["year", "DAY", "POLYID"])
    r = rec.sort_values(["year", "DAY", "POLYID", "FIREID", "GENVEG"], kind="mergesort")
    det = (r.groupby(["year", "DAY", "FIREID"], sort=True)
             .agg(lon=("LONGI", "first"), lat=("LATI", "first"), POLYID=("POLYID", "first")).reset_index())
    chord = 2.0 * np.sin(SCREEN_RADIUS_KM / (2.0 * 6371.0))
    out = []
    for _, g in det.groupby("year"):
        g = g.copy()
        nb = cKDTree(_xyz(g.lon, g.lat)).query_ball_point(_xyz(g.lon, g.lat), r=chord * (1 + 1e-12))
        d = g.DAY.values
        g["ndays"] = [len(np.unique(d[i])) for i in nb]
        out.append(g)
    det = pd.concat(out, ignore_index=True)
    return det[det.ndays >= SCREEN_MIN_DAYS][["year", "DAY", "POLYID"]].drop_duplicates()


def _nuniq(rec, by, keys):
    cols = list(dict.fromkeys(list(by) + ["year"] + keys))
    return rec[cols].drop_duplicates().groupby(by).size()


def summarize(rec, by, flagged=None):
    # records, detections (DAY, FIREID), events (DAY, POLYID), points (DAY, coordinates), screened events, area, species
    rec = rec.copy()
    rec["AREA"] = pd.to_numeric(rec.AREA)
    rec["_la"], rec["_lo"] = rec.LATI.round(4), rec.LONGI.round(4)
    g = rec.groupby(by)
    out = pd.DataFrame({"records": g.size(), "detections": _nuniq(rec, by, ["DAY", "FIREID"]),
                        "events": _nuniq(rec, by, ["DAY", "POLYID"]), "points": _nuniq(rec, by, ["DAY", "_la", "_lo"]),
                        "area_km2": g.AREA.sum() / 1e6})
    if flagged is not None:
        fl = rec.merge(flagged.assign(_f=1), on=["year", "DAY", "POLYID"], how="left")
        out["events_screened"] = _nuniq(fl[fl._f.isna()], by, ["DAY", "POLYID"]).reindex(out.index).fillna(0).astype(int)
    for s in SPECIES:
        if s in rec:
            out[s] = g[s].sum()
    return out.reset_index()


def event_municipality(rec):
    # each event to the municipality holding most of its AREA; ties by name (FINN_SC events.py)
    share = (rec.groupby(["year", "DAY", "POLYID", "NM_MUN"]).AREA.sum().rename("a").reset_index()
             .sort_values(["a", "NM_MUN"], ascending=[False, True], kind="mergesort"))
    return share.drop_duplicates(["year", "DAY", "POLYID"])[["year", "DAY", "POLYID", "NM_MUN"]].rename(
        columns={"NM_MUN": "mun_event"})


def municipal_events(rec, flagged):
    ev = event_municipality(rec).merge(flagged.assign(_f=1), on=["year", "DAY", "POLYID"], how="left")
    ev = ev[ev._f.isna()]
    ev["month"] = (pd.to_datetime(ev.year.astype(str) + "-01-01") + pd.to_timedelta(ev.DAY - 1, unit="D")).dt.month
    ev["mesorregiao"] = ev.mun_event.map(MESO)
    return ev


def implied_ef(rec, label):
    # median emission per unit of biomass burned (g/kg) by FINN vegetation class: species / (AREA x BMASS)
    if "BMASS" not in rec:
        return pd.DataFrame()
    r = rec[(rec.AREA > 0) & (rec.BMASS > 0)]
    bm = r.AREA * r.BMASS
    df = pd.DataFrame({s: r[s] * 1e6 / bm for s in SPECIES if s in r})
    df["GENVEG"] = r.GENVEG.values
    out = df.groupby("GENVEG").median()
    out.insert(0, "n_records", r.groupby("GENVEG").size())
    out.insert(0, "product", label)
    return out.reset_index()


def det_points(rec):
    r = rec.assign(lat=rec.LATI.round(4), lon=rec.LONGI.round(4))
    return r.groupby(["year", "DAY", "lat", "lon"]).agg(AREA=("AREA", "sum"), CO2=("CO2", "sum")).reset_index()


def match_points(a, b, radius_km=MATCH_RADIUS_KM):
    # for each point of a, the nearest point of b of the same (year, DAY) within radius_km
    chord = 2.0 * np.sin(radius_km / (2.0 * 6371.0))
    bg = {k: g for k, g in b.groupby(["year", "DAY"])}
    res = []
    for k, ga in a.groupby(["year", "DAY"]):
        ga = ga.copy()
        gb = bg.get(k)
        ga["matched"], ga["AREA_b"], ga["CO2_b"] = False, np.nan, np.nan
        if gb is not None and len(gb):
            d, i = cKDTree(_xyz(gb.lon, gb.lat)).query(_xyz(ga.lon, ga.lat), distance_upper_bound=chord * (1 + 1e-9))
            ok = np.isfinite(d)
            ga["matched"] = ok
            ii = np.where(ok, i, 0)
            ga["AREA_b"] = np.where(ok, gb.AREA.values[ii], np.nan)
            ga["CO2_b"] = np.where(ok, gb.CO2.values[ii], np.nan)
        res.append(ga)
    return pd.concat(res, ignore_index=True) if res else a.assign(matched=False, AREA_b=np.nan, CO2_b=np.nan)


def match_summary(a, b, la, lb, by=None):
    # share of the points (and of their CO2) of each product found in the other; ratio over the matched points
    ma, mb = match_points(a, b), match_points(b, a)
    rows = []
    groups = [(None, ma, mb)] if by is None else [
        (k, ma[ma[by] == k], mb[mb[by] == k]) for k in sorted(set(ma[by]) | set(mb[by]))]
    for k, xa, xb in groups:
        m = xa[xa.matched]
        rows.append({**({by: k} if by else {}),
                     f"points_{la}": len(xa), f"points_{lb}": len(xb),
                     f"pct_{la}_points_found_in_{lb}": 100 * xa.matched.mean() if len(xa) else np.nan,
                     f"pct_{lb}_points_found_in_{la}": 100 * xb.matched.mean() if len(xb) else np.nan,
                     f"pct_{la}_CO2_on_matched_points": 100 * xa.CO2[xa.matched].sum() / xa.CO2.sum() if len(xa) else np.nan,
                     f"pct_{lb}_CO2_on_matched_points": 100 * xb.CO2[xb.matched].sum() / xb.CO2.sum() if len(xb) else np.nan,
                     f"CO2_{lb}_over_{la}_matched_points": xb.CO2[xb.matched].sum() / xa.CO2[xa.matched].sum() if m.size else np.nan,
                     f"median_point_CO2_ratio_{lb}_over_{la}": float(np.median(m.CO2_b / m.CO2)) if len(m) else np.nan,
                     f"median_point_area_ratio_{lb}_over_{la}": float(np.median(m.AREA_b / m.AREA)) if len(m) else np.nan})
    return pd.DataFrame(rows)


def ratio_table(a, b, la, lb, on, cols):
    j = a.merge(b, on=on, how="outer", suffixes=(f"_{la}", f"_{lb}")).fillna(0)
    for c in cols:
        if f"{c}_{la}" in j and f"{c}_{lb}" in j:
            with np.errstate(divide="ignore", invalid="ignore"):
                j[f"{c}_{lb}_over_{la}"] = j[f"{c}_{lb}"] / j[f"{c}_{la}"]
    return j


def pct(a, b):
    return 100.0 * (a / b - 1.0)


def expand_archive(path, dest_dir):
    # extracts the text files of a .tgz/.tar.gz/.tar archive (no absolute paths, no "..") and returns their paths
    import tarfile
    out = []
    dest_dir = Path(dest_dir); dest_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(path, "r:*") as tf:
        names = [m.name for m in tf.getmembers()]
        for m in tf.getmembers():
            n = m.name.replace("\\", "/")
            if not m.isfile() or n.startswith("/") or ".." in n.split("/") or not re.search(MEMBER_RE, n):
                continue
            target = dest_dir / Path(n).name
            with tf.extractfile(m) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst, 1 << 20)
            out.append(target)
    if not out:
        raise RuntimeError(f"{Path(path).name}: no text file inside; members: {names[:10]}")
    return sorted(out)


def jobs_from(files, sub):
    j = []
    for r in files.itertuples():
        if re.search(ARCHIVE_RE, r.name):
            p = Path(r.url) if r.base == "local" else fetch(r.url, RAW / sub / r.name)
            members = expand_archive(p, RAW / sub / (r.name + "_files"))
            note(f"{r.name}: {len(members)} text file(s) extracted, e.g. {members[0].name}")
            for m in members:
                info = file_info(m.name)
                fd = (dt.date(info["year"], info["month"], info["day"]) if info["granularity"] == "daily" and info["year"]
                      else None)
                j.append(dict(path=str(m), year=int(r.year), file_date=fd, tmp=not KEEP_RAW))
            if r.base != "local" and not KEEP_RAW:
                p.unlink(missing_ok=True)
        elif r.base == "local":
            j.append(dict(path=r.url, year=int(r.year)))
        else:
            j.append(dict(url=r.url, dest=RAW / sub / r.name, year=int(r.year)))
    return j


def urls_in(path):
    # every http(s) link written in a file (a GDEX download notebook, a text list...)
    t = Path(path).read_text(encoding="utf-8", errors="replace")
    return sorted(set(re.findall(r"https?://[^\s\"'<>\[\]\\,]+", t)))
""")

md("### Functions for the gridded files (route G)")
code(r"""
AVOGADRO = 6.02214076e23
NC_SIGNATURES = (b"\x89HDF\r\n\x1a\n", b"CDF")


def fetch_nc(url, dest, tries=4):
    # Downloads a netCDF file (cached); it must start with the HDF5 (netCDF-4) or classic netCDF signature.
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    err = None
    for k in range(tries):
        try:
            with requests.get(url, timeout=1800, stream=True, allow_redirects=True) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 22):
                        f.write(chunk)
            with open(tmp, "rb") as f:
                head = f.read(8)
            if not head.startswith(NC_SIGNATURES):
                raise ValueError("the server did not return a netCDF file (login page or error?): "
                                 + head.decode("latin-1", "replace"))
            tmp.rename(dest)
            return dest
        except ValueError:
            raise
        except requests.HTTPError as e:   # 4xx: the file is not there or not allowed; no retry
            if e.response is not None and e.response.status_code < 500:
                raise RuntimeError(f"{url}: HTTP {e.response.status_code}")
            err = e
            time.sleep(10 * (k + 1))
        except requests.exceptions.ProxyError as e:
            raise RuntimeError(f"{url}: {e}")
        except Exception as e:  # network error
            err = e
            time.sleep(10 * (k + 1))
    raise RuntimeError(f"{url}: {err}")


def nc_parse(name):
    # version, species and period of a gridded FINN file name (v2.5 and v2.9.1 patterns of d312009)
    for pat in NC_PATTERNS:
        m = re.match(pat, name)
        if m:
            d = m.groupdict()
            d["prefixed"] = "-" in d["sp"]                    # e.g. MOZART-NH3
            d["species"] = d["sp"].split("-", 1)[1] if d["prefixed"] else d["sp"]
            d["year"] = int(d["d0"][:4])
            return d
    return None


def nc_axes(ds):
    names = {k.lower(): k for k in list(ds.coords) + list(ds.dims)}
    pick = lambda opts: next((names[k] for k in opts if k in names), None)
    return pick(("lat", "latitude", "y")), pick(("lon", "longitude", "x")), pick(("time", "t", "date", "day"))


def nc_var(ds, sp, lat, lon):
    # the data variable of species sp (exact name first)
    cands = [v for v in ds.data_vars if lat in ds[v].dims and lon in ds[v].dims and v.lower() not in ("area", "cell_area")]
    tests = (lambda v: v.lower() == sp.lower(),
             lambda v: v.lower().endswith("_" + sp.lower()) or v.lower().startswith(sp.lower() + "_"),
             lambda v: re.search(r"(^|[^a-z0-9])" + re.escape(sp.lower()) + r"([^a-z0-9]|$)", v.lower()) is not None)
    for t in tests:
        h = [v for v in cands if t(v)]
        if len(h) == 1:
            return h[0]
    return cands[0] if len(cands) == 1 else None


def unit_factors(units, sp, attrs):
    # How to turn a stored value into grams per cell per time step: amount (molecules, mol, g, kg, t), area (cm2, m2,
    # km2 or per cell) and time (per s, per day, per hour or per step) read from the units attribute.
    u = (units or "").lower().replace(" ", "").replace("^", "").replace("**", "")
    if u.startswith("molec"):
        kind = "molecules"
    elif u.startswith("mol"):
        kind = "mol"
    elif u.startswith("kg"):
        kind = "kg"
    elif u.startswith(("tonne", "ton/", "t/")):
        kind = "t"
    elif u.startswith("g"):
        kind = "g"
    else:
        return None, f"units '{units}' not recognized"
    src = "-"
    if kind in ("molecules", "mol"):
        mw, src = MOLAR_MASS.get(sp), "molar mass table"
        if mw is None:
            for k in ("molecular_weight", "mw", "molwt", "molar_mass"):
                if k in attrs:
                    mw = float(attrs[k]); mw = mw * 1000 if mw < 1 else mw; src = f"attribute {k}"
                    break
        if mw is None:
            return None, f"units '{units}' without a molecular weight for {sp}"
        g = mw / AVOGADRO if kind == "molecules" else mw
    else:
        g = {"kg": 1e3, "g": 1.0, "t": 1e6}[kind]
    area = ("cm2" if ("cm2" in u or "cm-2" in u) else "km2" if ("km2" in u or "km-2" in u)
            else "m2" if ("m2" in u or "m-2" in u) else None)
    if re.search(r"(/s$|/s/|s-1|/sec)", u):
        per = 1.0
    elif re.search(r"(/day|/d$|d-1|day-1)", u):
        per = 1 / 86400
    elif re.search(r"(/h$|/hr|h-1|/hour)", u):
        per = 1 / 3600
    else:
        per = None
    f = dict(g=g, area=area, per_second=per)
    return f, (f"'{units}': {kind} ({src}), per {area or 'cell'}, "
               + ("per time step" if per is None else f"rate x seconds of the step x {per:g}"))


def area_scale(f, area_m2):
    return area_m2 * {"cm2": 1e4, "m2": 1.0, "km2": 1e-6}[f["area"]] if f["area"] else np.ones_like(area_m2)


def cell_area_m2(lat_c, dlat, dlon):
    la1 = np.radians(np.clip(lat_c - dlat / 2, -90, 90)); la2 = np.radians(np.clip(lat_c + dlat / 2, -90, 90))
    return EARTH_RADIUS_M ** 2 * np.radians(dlon) * np.abs(np.sin(la2) - np.sin(la1))


def nc_times(ds, tim, n, start=None):
    # dates of the time steps: the time coordinate, or a date variable (YYYYMMDD); if neither gives dates in the year of
    # the file, daily steps from the first date in the file name
    dates = None
    if tim is not None:
        for cand in (tim, "date", "DATE"):
            if cand in ds.variables and ds[cand].dims[:1] == (tim,):
                try:
                    d = pd.to_datetime([str(x)[:19] for x in ds[cand].values])
                except Exception:
                    continue
                if start is None or (d.year == start.year).mean() > 0.9:
                    dates = d
                    break
    if dates is None:
        if start is None:
            raise ValueError("no usable time axis")
        dates = pd.date_range(start, periods=n, freq="D")
        note(f"time axis rebuilt from the file name: {n} daily steps from {start:%Y-%m-%d}")
    if len(dates) > 1:
        sec = np.diff(dates.values).astype("timedelta64[s]").astype(float)
        sec = np.append(sec, sec[-1])
    else:
        sec = np.array([86400.0])
    return pd.DatetimeIndex(dates).normalize(), sec


def read_nc(path, sp, want_global=False, start=None):
    # Reads one species file: values in the SC box converted to tonnes per cell per time step, the dates, and (for
    # want_global) the global total of each step.
    import xarray as xr
    ds = xr.open_dataset(path)
    lat, lon, tim = nc_axes(ds)
    v = nc_var(ds, sp, lat, lon)
    if v is None:
        raise ValueError(f"{Path(path).name}: no variable for {sp} among {list(ds.data_vars)}")
    da = ds[v]
    extra = [d for d in da.dims if d not in (tim, lat, lon)]
    if extra:
        note(f"WARNING {Path(path).name}: extra dimensions {extra} summed")
        da = da.sum(extra)
    da = da.transpose(tim, lat, lon) if tim else da.expand_dims("_t").transpose("_t", lat, lon)
    la, lo = ds[lat].values.astype(float), ds[lon].values.astype(float)
    dlat, dlon = float(np.median(np.abs(np.diff(la)))), float(np.median(np.abs(np.diff(lo))))
    lon360 = lo.max() > 180
    x0, x1 = (BBOX[0] % 360, BBOX[2] % 360) if lon360 else (BBOX[0], BBOX[2])
    iy = np.where((la >= BBOX[1] - dlat) & (la <= BBOX[3] + dlat))[0]
    ix = np.where((lo >= x0 - dlon) & (lo <= x1 + dlon))[0]
    ys, xs = slice(iy.min(), iy.max() + 1), slice(ix.min(), ix.max() + 1)
    nt = da.shape[0]
    dates, sec = nc_times(ds, tim, nt, start)
    units = da.attrs.get("units", "")
    f, desc = unit_factors(units, sp, da.attrs)
    glob_t = None
    if want_global:
        sub = np.empty((nt, ys.stop - ys.start, xs.stop - xs.start))
        rowA = cell_area_m2(la, dlat, dlon)
        glob_t = np.full(nt, np.nan)
        for t in range(nt):
            a = np.nan_to_num(np.asarray(da[t].values, dtype=float))
            sub[t] = a[ys, xs]
            if f:
                tf = sec[t] * f["per_second"] if f["per_second"] else 1.0
                glob_t[t] = float(np.sum(a.sum(axis=1) * area_scale(f, rowA))) * tf * f["g"] / 1e6
    else:
        sub = np.nan_to_num(np.asarray(da[:, ys, xs].values, dtype=float))
    lat_c = la[ys]
    lon_c = lo[xs] - (360.0 if lon360 else 0.0)
    tonnes = None
    if f:
        tf = sec * f["per_second"] if f["per_second"] else np.ones(nt)
        tonnes = sub * (f["g"] / 1e6) * area_scale(f, cell_area_m2(lat_c, dlat, dlon))[None, :, None] * tf[:, None, None]
    attrs = {k: str(v)[:80] for k, v in da.attrs.items()}
    ds.close()
    return dict(var=v, units=units, desc=desc, attrs=attrs, lat=lat_c, lon=lon_c, dlat=dlat, dlon=dlon, dates=dates,
                sec=sec, t=tonnes, glob=glob_t, nlat=len(la), nlon=len(lo))


def cell_weights(lat_c, lon_c, dlat, dlon):
    # each 0.1-degree cell of the SC box: fraction of its area inside the State and in each mesoregion, and whether it
    # lies entirely inside the State
    from shapely.geometry import box
    J, I = np.meshgrid(np.arange(len(lat_c)), np.arange(len(lon_c)), indexing="ij")
    J, I = J.ravel(), I.ravel()
    geoms = [box(lon_c[i] - dlon / 2, lat_c[j] - dlat / 2, lon_c[i] + dlon / 2, lat_c[j] + dlat / 2) for j, i in zip(J, I)]
    cells = gpd.GeoDataFrame({"j": J, "i": I, "lat": lat_c[J], "lon": lon_c[I]}, geometry=geoms, crs=4326)
    ce = cells.to_crs(EQUAL_AREA).geometry
    m4 = MUN.to_crs(4326)
    sc = m4.union_all() if hasattr(m4, "union_all") else m4.unary_union
    sce = gpd.GeoSeries([sc], crs=4326).to_crs(EQUAL_AREA).iloc[0]
    inside = ce.within(sce).values
    touch = ce.intersects(sce).values
    frac = np.where(inside, 1.0, 0.0)
    edge = touch & ~inside
    frac[edge] = ce[edge].intersection(sce).area.values / ce[edge].area.values
    cells["interior"], cells["frac_SC"] = inside, frac
    if MESO:
        mz = m4.dissolve("mesorregiao").to_crs(EQUAL_AREA)
        for name, g in mz.geometry.items():
            fr = np.zeros(len(cells))
            t = ce.intersects(g).values
            fr[t] = ce[t].intersection(g).area.values / ce[t].area.values
            cells["frac_" + name] = fr
    return cells


def cell_index(lat, lon, G):
    j = np.rint((lat - G["lat"][0]) / (G["lat"][1] - G["lat"][0])).astype(int)
    i = np.rint((lon - G["lon"][0]) / (G["lon"][1] - G["lon"][0])).astype(int)
    ok = (j >= 0) & (j < len(G["lat"])) & (i >= 0) & (i < len(G["lon"]))
    return j, i, ok


def records_daily(rec, G, species, label):
    # daily sums of SC records: all records (point in polygon) and the records in interior cells
    j, i, ok = cell_index(rec.LATI.values.astype(float), rec.LONGI.values.astype(float), G)
    inter = np.zeros(len(rec), bool)
    inter[ok] = G["interior"][j[ok], i[ok]]
    out = {}
    for s in species:
        if s in rec:
            v = pd.to_numeric(rec[s], errors="coerce").fillna(0).values
            out[f"{label}_all_{s}"] = pd.Series(v, index=rec.date.values).groupby(level=0).sum()
            out[f"{label}_int_{s}"] = pd.Series(np.where(inter, v, 0.0), index=rec.date.values).groupby(level=0).sum()
    d = pd.DataFrame(out)
    d.index.name = "date"
    return d.reset_index()
""")

md("## 4. FINN v2.5.1 NRT (NCAR ACOM): records of Santa Catarina")
code(r"""
prev = Path(PREVIOUS_OUT)
if REUSE_NRT_RECORDS and (prev / "nrt_SC_records_2024_2025.csv.gz").exists():
    nrt = pd.read_csv(prev / "nrt_SC_records_2024_2025.csv.gz", dtype={"CD_MUN": str}, low_memory=False)
    nrt = add_dates(nrt.drop(columns=["month", "date"], errors="ignore"))
    nrt_cov = pd.read_csv(prev / "nrt_coverage.csv")
    fs = pd.read_csv(prev / "nrt_file_stats.csv")
    nrt_days = pd.DataFrame({"date": pd.to_datetime(fs.file_date), "rows_global": fs.rows_global})
    print("NRT records reused from", prev)
else:
    avail = []
    for loc, url in NRT_LOCATIONS.items():
        st, names, _ = list_dir(url)
        if st != 200:
            print(f"{loc}: listing failed ({st})")
        for n in names:
            m = re.match(NRT_NAME, n)
            if m:
                d = dt.datetime.strptime(m.group(1), "%Y%m%d").date()
                if d.year in YEARS:
                    avail.append(dict(date=d, location=loc, url=url + n, name=n))
    avail = pd.DataFrame(avail)
    assert len(avail), "no NRT file found: check NRT_LOCATIONS"
    alld = pd.DataFrame({"date": [d.date() for y in YEARS for d in pd.date_range(f"{y}-01-01", f"{y}-12-31")]})
    nrt_cov = alld.merge(avail.groupby("date").location.apply(lambda s: ";".join(sorted(s))).rename("locations"),
                         on="date", how="left")
    pref = {loc: k for k, loc in enumerate(["FINN2nrt_2024", "FINN2nrt_2025", "2024_FINNv2_txt", "root"])}
    avail["rank"] = avail.apply(lambda r: -1 if r.location == f"FINN2nrt_{r.date.year}" else pref[r.location], axis=1)
    primary = avail.sort_values(["date", "rank"]).drop_duplicates("date")
    jobs = [dict(url=r.url, dest=RAW / "nrt" / r.name, year=r.date.year, file_date=r.date) for r in primary.itertuples()]
    print(len(jobs), "NRT daily files")
    nrt_sub, nrt_stats, nrt_err, _ = process_many(jobs, "NRT", N_WORKERS)
    if len(nrt_err):
        display(nrt_err)
    nrt, nd = build_records(nrt_sub)
    print("exact duplicate rows removed:", nd)
    nrt_days = pd.DataFrame({"date": pd.to_datetime(nrt_stats.file_date), "rows_global": nrt_stats.rows_global})
    nrt.drop(columns=["date"]).to_csv(OUT / "nrt_SC_records_2024_2025.csv.gz", index=False)
    nrt_cov.to_csv(OUT / "nrt_coverage.csv", index=False)
    nrt_stats.to_csv(OUT / "nrt_file_stats.csv", index=False)
nrt_cov["date"] = pd.to_datetime(nrt_cov.date)
NRT_MISSING = set(nrt_cov.loc[nrt_cov.locations.fillna("").str.strip() == "", "date"])
nrt = harmonize_ids(nrt, "NRT")
nrt_flag = screen(nrt)
print("NRT SC records by year:", nrt.groupby("year").size().to_dict(), "(FINN_SC: 8,986 and 8,581)")
note(f"Days without an NRT file: {len(NRT_MISSING)} ("
     + ", ".join(f"{y}: {sum(d.year == y for d in NRT_MISSING)}" for y in YEARS) + ")")
""")

md("## 5. FINNv2.9.1 on NCAR GDEX (d312009): find the files")
code(r"""
rows, log = [], []
list_files = [p for pat in GDEX_LIST_GLOBS for p in sorted(glob.glob(pat))]
for p in list_files:
    u = [x for x in urls_in(p) if "finn" in x.lower()]
    print(f"{p}: {len(u)} FINN links")
    rows += [dict(base="list", folder="", url=x) for x in u]
rows += [dict(base="manual", folder="", url=x) for x in MANUAL_URLS]
if RUN_GRIDDED:
    rows += [dict(base="default", folder="", url=x) for x in NC_URLS]
for base in GDEX_BASES:   # folder listing, if the server provides it
    st, files, dirs = list_dir(base)
    log.append(dict(url=base, status=st, files=len(files), folders=len(dirs)))
    folders = set(dirs) | {t.format(year=y) for y in GDEX_SCAN_YEARS for t in GDEX_FOLDER_TEMPLATES}
    found = [dict(base=base, folder="", url=base + n) for n in files]
    for fo in sorted(folders):
        st2, files2, _ = list_dir(base + fo)
        log.append(dict(url=base + fo, status=st2, files=len(files2), folders=None))
        found += [dict(base=base, folder=fo, url=base + fo + n) for n in files2]
    rows += found
    if found:
        print("files listed at", base)
        break
for d in (V291_LOCAL_DIR, NC_LOCAL_DIR):
    if Path(d).exists():
        rows += [dict(base="local", folder=d, url=str(p)) for p in sorted(Path(d).glob("*")) if p.is_file()]
log = pd.DataFrame(log)
log.to_csv(OUT / "gdex_listing_log.csv", index=False)
print("folder listing: HTTP 200 for", int((log.status == 200).sum()), "of", len(log), "addresses")

catalog = pd.DataFrame(rows, columns=["base", "folder", "url"])
catalog["name"] = [unquote(urlparse(u).path.rsplit("/", 1)[-1]) if "://" in u else Path(u).name for u in catalog.url]
catalog["kind"] = np.select([catalog.name.str.contains(r"\.txt(?:\.gz)?$", regex=True), catalog.name.str.endswith(".nc"),
                             catalog.name.str.contains(ARCHIVE_RE, regex=True)], ["txt", "nc", "tar"], "other")
catalog["src_rank"] = catalog.base.map({"local": 0, "list": 1, "manual": 1, "default": 3}).fillna(2)
catalog = catalog.sort_values("src_rank", kind="mergesort").drop_duplicates("name").reset_index(drop=True)
catalog = pd.concat([catalog, pd.DataFrame([file_info(n) for n in catalog.name], index=catalog.index,
                                           columns=["version", "sensor", "year", "month", "day", "granularity", "cdate"])],
                    axis=1)
catalog.to_csv(OUT / "gdex_catalog.csv", index=False)
txt = catalog[catalog.kind.isin(["txt", "tar"])]
if len(txt):
    print("Text files and archives of text files found, by version and year:")
    display(txt.pivot_table(index="version", columns="year", values="name", aggfunc="count", fill_value=0))


MECHS = ["GEOS", "base", "MOZ", "SAPRC"]


def mech_of(name):
    return next((m for m in MECHS if m in name), "")


def archive_header(src):
    # first text member of an archive, or a text file: (member name, normalised column names). An address is streamed
    # and closed after the first member, so only the start of the archive is downloaded.
    import tarfile, zlib

    def first_line(fobj, gz):
        raw = fobj.read(262144)
        if gz:
            raw = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw)
        return raw.decode("utf-8", "replace").splitlines()[0]
    r = requests.get(src, stream=True, timeout=120) if "://" in src else None
    if r is not None:
        r.raise_for_status()
    fobj = r.raw if r is not None else open(src, "rb")
    try:
        if not re.search(ARCHIVE_RE, src):
            return Path(src).name, norm_cols(first_line(fobj, src.endswith(".gz")).split(","))
        with tarfile.open(fileobj=fobj, mode="r|*") as tf:
            for m in tf:
                if m.isfile() and re.search(MEMBER_RE, m.name):
                    return m.name, norm_cols(first_line(tf.extractfile(m), m.name.endswith(".gz")).split(","))
        return None, []
    finally:
        (r.close() if r is not None else fobj.close())


def select_v291(cat, years):
    c = cat[cat.kind.isin(["txt", "tar"]) & cat.name.str.contains(V291_PATTERN, regex=True)
            & cat.name.str.contains(SENSOR_PATTERN, regex=True) & cat.year.isin(years)].copy()
    if not len(c):
        return c
    if MECH_PREFERENCE == "auto":   # choose the speciation file from the columns it holds
        c["mech"] = [mech_of(n) for n in c.name]
        heads = []
        for _, r in c.drop_duplicates("name").iterrows():
            try:
                member, cols = archive_header(r.url)
            except Exception as e:
                member, cols = None, []
                note("header not read:", r["name"], str(e)[:200])
            heads.append(dict(name=r["name"], year=int(r.year), mech=r.mech, member=member, n_columns=len(cols),
                              n_species=sum(s in cols for s in SPECIES),
                              missing_species="|".join(s for s in SPECIES if s not in cols), columns="|".join(cols)))
        H = pd.DataFrame(heads)
        hfile = "v291_archive_headers_" + "_".join(str(y) for y in sorted(H.year.unique())) + ".csv"
        H.to_csv(OUT / hfile, index=False)
        display(H.drop(columns="columns"))
        ny = H.year.nunique()
        cover = H[H.n_columns > 0].groupby("mech").agg(years=("year", "nunique"), worst=("n_species", "min"))
        cover = cover[cover.years == ny]
        full = [m for m in MECHS if m in cover.index and cover.loc[m, "worst"] == len(SPECIES)]
        pick = full[0] if full else (max(cover.index, key=lambda m: (cover.loc[m, "worst"], -MECHS.index(m)))
                                     if len(cover) else "")
        note(f"Route T: speciation file chosen from the archive headers ({hfile}):", pick or "none",
             "| holds all species in every year:", bool(full))
        c = c[c.mech == pick] if pick else c.iloc[0:0]
    else:
        for mech in MECH_PREFERENCE:   # one chemical mechanism (the totals used here do not depend on it)
            h = c[c.name.str.contains(mech, regex=False)] if mech else c
            if len(h):
                c = h
                break
    if not len(c):
        return c
    c = c.sort_values(["src_rank", "cdate"], ascending=[True, False]).drop_duplicates("name")
    keep = []
    for y, g in c.groupby("year"):
        for gran in ("annual", "range", "monthly", "daily"):   # one granularity per year: nothing counted twice
            h = g[g.granularity == gran]
            if len(h):
                h = h.sort_values("cdate", ascending=False).drop_duplicates(["year", "month", "day"])
                keep.append(h)
                if gran in ("monthly", "daily"):
                    n_exp = 12 if gran == "monthly" else len(pd.date_range(f"{y}-01-01", f"{y}-12-31"))
                    if len(h) < n_exp:
                        note(f"WARNING: v2.9.1 {y}: {len(h)} {gran} files of {n_exp}")
                break
    return pd.concat(keep, ignore_index=True)


v291_files = select_v291(catalog, YEARS)
HAVE_TXT = len(v291_files) > 0

ncc = catalog[catalog.kind == "nc"].copy()
pp = [nc_parse(n) for n in ncc.name]
ncc = ncc[[q is not None for q in pp]].copy()
for k in ("ver", "sp", "species", "prefixed", "year", "d0"):
    ncc[k] = [q[k] for q in pp if q is not None]
if len(ncc):
    print("netCDF files known, by year and version:")
    display(ncc.pivot_table(index="year", columns="ver", values="name", aggfunc="count", fill_value=0))
want = ((ncc.year.isin(YEARS) & ncc.species.isin(GRID_SPECIES))
        | (ncc.year.isin(HISTORY_YEARS) & ncc.species.isin(HISTORY_SPECIES)))
nc_files = (ncc[want].sort_values(["prefixed", "src_rank"], kind="mergesort").drop_duplicates(["year", "species"])
            if RUN_GRIDDED else ncc.iloc[0:0])
if not HAVE_TXT and not len(nc_files):
    raise RuntimeError(
        "No FINNv2.9.1 file for 2024-2025 was found (gdex_listing_log.csv, gdex_catalog.csv). Generate the download "
        "list on https://gdex.ucar.edu/datasets/d312009/ -> Data Access and save it in " + DRIVE_DIR + " (gdex*.ipynb or gdex*.py), "
        "or put the files in " + V291_LOCAL_DIR + " / " + NC_LOCAL_DIR + ", then run again from section 5.")
if HAVE_TXT:
    display(v291_files[["base", "folder", "name", "year", "granularity", "cdate"]])
    note("Route T: FINNv2.9.1 text files selected for 2024-2025:", len(v291_files), "-", ", ".join(v291_files.name))
else:
    note("Route T skipped: no FINNv2.9.1 text (each fire) file for 2024-2025 was found. Sections 6-13 and 15 do not run; "
         "the emissions are compared with the gridded files (section 14). For detections, events, area and "
         "municipalities, save the GDEX download list of the text files in " + DRIVE_DIR + ".")
note("Route G: netCDF files to read:", len(nc_files), "|", ", ".join(
    f"{y}: {'/'.join(sorted(g.species))} (v{g.ver.iloc[0]})" for y, g in nc_files.groupby("year")) if len(nc_files) else "")
txt291 = catalog[catalog.kind.isin(["txt", "tar"]) & catalog.name.str.contains(V291_PATTERN, regex=True)
                 & catalog.name.str.contains(SENSOR_PATTERN, regex=True)]
older = sorted(txt291[txt291.year <= 2023].year.dropna().astype(int).unique())
OVERLAP = [int(x) for x in older[-1:]] if OVERLAP_YEARS == "auto" else list(OVERLAP_YEARS)
note("Years <= 2023 with v2.9.1 text files:", older, "| overlap year(s) for section 12:", OVERLAP)
""")

md("## 6. FINNv2.9.1: records of Santa Catarina, 2024–2025 (route T)")
gcode(r"""
t0 = time.time()
v_sub, v_stats, v_err, v_days = process_many(jobs_from(v291_files, "v291"), "v2.9.1", N_WORKERS_GDEX)
print(f"done in {(time.time() - t0) / 60:.1f} min; errors: {len(v_err)}")
v_stats.to_csv(OUT / "v291_file_stats.csv", index=False)
if len(v_err):
    display(v_err)
    assert len(v_stats), "no v2.9.1 file could be read"
v291, nd = build_records(v_sub)
note(f"v2.9.1 SC records: {len(v291):,}; exact duplicate rows removed: {nd}; by year:",
     v291.groupby("year").size().to_dict())
bad_year = int((v291.date.dt.year != v291.year).sum())
if bad_year:
    note(f"WARNING: {bad_year} v2.9.1 records have a DAY outside the year of their file")
v291 = harmonize_ids(v291, "v2.9.1")
absent = [s for s in SPECIES if s not in v291.columns or v291[s].isna().all()]
if absent:
    note("Species absent from the FINNv2.9.1 text files, left out of the comparisons:", absent)
    SPECIES = [s for s in SPECIES if s not in absent]
v291_flag = screen(v291)
v291.drop(columns=["date"]).to_csv(OUT / "v291_SC_records_2024_2025.csv.gz", index=False)
""")

md("## 7. Q1 – Daily coverage of the two products (route T)")
gcode(r"""
alld = pd.DataFrame({"date": [d for y in YEARS for d in pd.date_range(f"{y}-01-01", f"{y}-12-31")]})
alld["year"], alld["DAY"] = alld.date.dt.year, alld.date.dt.dayofyear
vd = v_days.groupby(["year", "DAY"]).rows_global.sum().rename("v291_rows_global").reset_index()
cov = (alld.merge(nrt_days.rename(columns={"rows_global": "nrt_rows_global"}), on="date", how="left")
           .merge(vd, on=["year", "DAY"], how="left"))
cov["nrt_file"] = ~cov.date.isin(NRT_MISSING)
for lab, rec in (("nrt", nrt), ("v291", v291)):
    d = rec.groupby(["year", "DAY"]).agg(**{f"{lab}_SC_records": ("CO2", "size"), f"{lab}_SC_CO2": ("CO2", "sum")})
    cov = cov.merge(d.reset_index(), on=["year", "DAY"], how="left")
cov = cov.fillna({c: 0 for c in cov.columns if c.endswith(("_rows_global", "_SC_records", "_SC_CO2"))})
cov.to_csv(OUT / "coverage_daily_nrt_vs_v291.csv", index=False)
for y in YEARS:
    c = cov[cov.year == y]
    empty = c[c.v291_rows_global == 0].date.dt.strftime("%m-%d").tolist()
    note(f"{y}: v2.9.1 has global records on {int((c.v291_rows_global > 0).sum())} of {len(c)} days; "
         f"days without any v2.9.1 record worldwide: {len(empty)} {empty[:40]}")
    g = c[~c.nrt_file]
    if len(g):
        note(f"{y}: on the {len(g)} days without an NRT file, v2.9.1 has global records on "
             f"{int((g.v291_rows_global > 0).sum())} days (median {g.v291_rows_global.median():,.0f} rows/day, against "
             f"{c[c.nrt_file].v291_rows_global.median():,.0f} on the other days), and {int(g.v291_SC_records.sum())} SC "
             f"records with {g.v291_SC_CO2.sum() / 1e3:,.1f} kt CO2")
""")

md("## 8. Q6 – Columns, ID convention, units and emission factors (route T)")
gcode(r"""
h_nrt = set(nrt.columns)
h_v = set(v_stats.header.iloc[0].split("|")) if len(v_stats) else set()
raw_nrt_cols = {c for c in h_nrt if c not in ("year", "label", "file", "CD_MUN", "NM_MUN", "mesorregiao", "date", "month")}
print("columns only in NRT:", sorted(raw_nrt_cols - h_v))
print("columns only in v2.9.1:", sorted(h_v - raw_nrt_cols))
print("v2.9.1 header:", v_stats.header.iloc[0].replace("|", ", ")[:600] if len(v_stats) else None)

ef = pd.concat([implied_ef(nrt, "NRT v2.5.1"), implied_ef(v291, "v2.9.1")], ignore_index=True)
ef.to_csv(OUT / "implied_emission_factors_g_per_kg.csv", index=False)
a = ef[ef["product"] == "NRT v2.5.1"].set_index("GENVEG")
b = ef[ef["product"] == "v2.9.1"].set_index("GENVEG")
efr = (b[[s for s in SPECIES if s in b]] / a[[s for s in SPECIES if s in a]]).round(3)
efr.insert(0, "n_v291", b.n_records); efr.insert(0, "n_NRT", a.n_records)
print("Median implied emission factor (species / biomass burned), v2.9.1 over NRT, by FINN vegetation class:")
display(efr)
efr.to_csv(OUT / "implied_EF_ratio_v291_over_nrt.csv")
off = efr[[s for s in SPECIES if s in efr]].stack()
off = off[(off < 0.8) | (off > 1.25)]
if len(off):
    note("WARNING: implied emission factors differ by more than 20-25% for:", off.round(3).to_dict(),
         "- a ratio near 44, 28 or 1000 (or their inverses) means different units; otherwise different emission factors")
else:
    note("Implied emission factors of v2.9.1 within 0.8-1.25 of NRT for every species and vegetation class: "
         "same units and similar emission factors")
""")

md("## 9. Q2, Q3 – Totals of the two products (route T)")
gcode(r"""
COLS = ["records", "detections", "events", "events_screened", "points", "area_km2"] + SPECIES
yr_n = summarize(nrt, ["year"], nrt_flag)
yr_v = summarize(v291, ["year"], v291_flag)
yr = ratio_table(yr_n, yr_v, "NRT", "v291", ["year"], COLS)
yr.to_csv(OUT / "yearly_nrt_vs_v291.csv", index=False)
display(yr.set_index("year").T)

# v2.9.1 split into the days with and without an NRT file
v291["nrt_file_day"] = ~v291.date.isin(NRT_MISSING)
nrt["nrt_file_day"] = True
split = summarize(v291, ["year", "nrt_file_day"], v291_flag)
tot = split.groupby("year")[["events_screened", "area_km2", "CO2", "CO", "PM25"]].transform("sum")
for c in ["events_screened", "area_km2", "CO2", "CO", "PM25"]:
    split[f"pct_of_year_{c}"] = 100 * split[c] / tot[c]
split.to_csv(OUT / "v291_split_by_nrt_file_days.csv", index=False)
display(split)
for y in YEARS:
    s = split[(split.year == y) & (~split.nrt_file_day)]
    if len(s):
        s = s.iloc[0]
        cl = GAP_CLIMATOLOGY_PCT["CO2"] if y == 2024 else None
        note(f"{y}: the days without an NRT file hold, in v2.9.1, {s.pct_of_year_CO2:.1f}% of the CO2, "
             f"{s.pct_of_year_events_screened:.1f}% of the screened events and {s.pct_of_year_area_km2:.1f}% of the area"
             + (f" (estimate from the other years: median {cl['median']}%, IQR {cl['q25']}-{cl['q75']}%, "
                f"range {cl['min']}-{cl['max']}%)" if cl else ""))

# NRT against v2.9.1 on the days covered by both
com = ratio_table(summarize(nrt, ["year"], nrt_flag), summarize(v291[v291.nrt_file_day], ["year"], v291_flag),
                  "NRT", "v291", ["year"], COLS)
com.to_csv(OUT / "yearly_common_days_nrt_vs_v291.csv", index=False)
for r in com.itertuples():
    note(f"{r.year}, days covered by both: v2.9.1/NRT = {r.CO2_v291_over_NRT:.3f} (CO2), "
         f"{r.events_screened_v291_over_NRT:.3f} (screened events), {r.area_km2_v291_over_NRT:.3f} (area), "
         f"{r.points_v291_over_NRT:.3f} (detection points)")
for r in yr.itertuples():
    note(f"{r.year}, all days: CO2 NRT {r.CO2_NRT / 1e6:.3f} Mt, v2.9.1 {r.CO2_v291 / 1e6:.3f} Mt "
         f"(ratio {r.CO2_v291_over_NRT:.3f}); screened events {int(r.events_screened_NRT)} vs {int(r.events_screened_v291)}; "
         f"area {r.area_km2_NRT:.1f} vs {r.area_km2_v291:.1f} km2")

mo = ratio_table(summarize(nrt, ["year", "month"], nrt_flag), summarize(v291, ["year", "month"], v291_flag),
                 "NRT", "v291", ["year", "month"], COLS)
mo.to_csv(OUT / "monthly_nrt_vs_v291.csv", index=False)
display(mo[["year", "month", "events_screened_NRT", "events_screened_v291", "CO2_NRT", "CO2_v291", "CO2_v291_over_NRT"]])

if MESO:
    me = []
    for lab, rec, fl in (("NRT", nrt, nrt_flag), ("v291", v291, v291_flag)):
        ev = municipal_events(rec, fl)
        co2 = rec.merge(event_municipality(rec), on=["year", "DAY", "POLYID"])
        co2["mesorregiao"] = co2.mun_event.map(MESO)
        t = ev.groupby(["year", "mesorregiao"]).size().rename("events_screened").to_frame().join(
            co2.groupby(["year", "mesorregiao"]).CO2.sum())
        t["pct_events"] = 100 * t.events_screened / t.groupby("year").events_screened.transform("sum")
        me.append(t.add_suffix("_" + lab))
    me = pd.concat(me, axis=1).reset_index()
    me.to_csv(OUT / "mesoregion_nrt_vs_v291.csv", index=False)
    display(me)
""")

md("## 10. Q4, Q5 – January–April 2024: NRT v2.5.1, final v2.5.1 and final v2.9.1")
code(r"""
fin = None
if RUN_JAN_APR_2024 and 2024 in YEARS:
    st, names, _ = list_dir(FINAL_2024_DIR)
    sel = [n for n in names if re.match(FINAL_2024_NAME, n)]
    print("final v2.5.1 Jan-Apr 2024:", st, len(names), "files listed,", len(sel), "selected")
    if sel:
        jobs = [dict(url=FINAL_2024_DIR + n, dest=RAW / "final2024" / n, year=2024,
                     file_date=dt.datetime.strptime(re.match(FINAL_2024_NAME, n).group(1), "%Y%m%d").date())
                for n in sel]
        f_sub, f_stats, f_err, _ = process_many(jobs, "final v2.5.1", N_WORKERS)
        f_stats.to_csv(OUT / "final2024_v251_file_stats.csv", index=False)
        fin, nd = build_records(f_sub)
        fin = harmonize_ids(fin, "final v2.5.1")
    else:
        print("no final v2.5.1 file selected; listing:", names[:20])
""")

gcode(r"""
if fin is not None:
    months = sorted(fin.month.unique())
    n4 = nrt[(nrt.year == 2024) & nrt.month.isin(months)]
    v4 = v291[(v291.year == 2024) & v291.month.isin(months)]
    cols = ["records", "detections", "events", "points", "area_km2", "CO2", "CO", "PM25"]
    a, b, c = (summarize(x, ["month"]) for x in (n4, fin, v4))
    three = a.merge(b, on="month", suffixes=("_NRT", "_final251")).merge(c.add_suffix("_v291").rename(
        columns={"month_v291": "month"}), on="month")
    tot = three.sum(numeric_only=True); tot["month"] = 0
    three = pd.concat([three, tot.to_frame().T], ignore_index=True)   # month 0 = January-April
    for x in cols:
        three[f"{x}_final251_over_NRT"] = three[f"{x}_final251"] / three[f"{x}_NRT"]
        three[f"{x}_v291_over_final251"] = three[f"{x}_v291"] / three[f"{x}_final251"]
        three[f"{x}_v291_over_NRT"] = three[f"{x}_v291"] / three[f"{x}_NRT"]
    three.to_csv(OUT / "jan_apr_2024_three_products.csv", index=False)
    display(three[["month"] + [c for c in three if "_over_" in c and c.split("_")[0] in ("points", "area", "CO2")]])
    t = three[three.month == 0].iloc[0]
    note(f"Jan-Apr 2024 CO2: final v2.5.1 / NRT = {t.CO2_final251_over_NRT:.3f} (detections: NRT -> final, same code); "
         f"v2.9.1 / final v2.5.1 = {t.CO2_v291_over_final251:.3f} (code, same final detections); "
         f"v2.9.1 / NRT = {t.CO2_v291_over_NRT:.3f}")
    pf, pv, pn = det_points(fin), det_points(v4), det_points(n4)
    m1 = match_summary(pf, pv, "final251", "v291")
    m2 = match_summary(pn, pf, "NRT", "final251")
    m1.to_csv(OUT / "jan_apr_2024_points_final251_vs_v291.csv", index=False)
    m2.to_csv(OUT / "jan_apr_2024_points_NRT_vs_final251.csv", index=False)
    display(m1.T); display(m2.T)
    r1, r2 = m1.iloc[0], m2.iloc[0]
    note(f"Jan-Apr 2024 points: {r1.pct_final251_points_found_in_v291:.1f}% of the final v2.5.1 points are in v2.9.1 "
         f"and {r1.pct_v291_points_found_in_final251:.1f}% of the v2.9.1 points are in final v2.5.1; on matched points "
         f"v2.9.1/final v2.5.1 CO2 = {r1.CO2_v291_over_final251_matched_points:.3f} "
         f"(median per point {r1.median_point_CO2_ratio_v291_over_final251:.3f})")
    note(f"Jan-Apr 2024 points: {r2.pct_NRT_points_found_in_final251:.1f}% of the NRT points are in final v2.5.1 and "
         f"{r2.pct_final251_points_found_in_NRT:.1f}% of the final v2.5.1 points are in NRT; on matched points "
         f"final/NRT CO2 = {r2.CO2_final251_over_NRT_matched_points:.3f} "
         f"(median per point {r2.median_point_CO2_ratio_final251_over_NRT:.3f})")
    efj = pd.concat([implied_ef(fin, "final v2.5.1"), implied_ef(v4, "v2.9.1 Jan-Apr")], ignore_index=True)
    efj.to_csv(OUT / "jan_apr_2024_implied_EF.csv", index=False)
else:
    print("final v2.5.1 files not read")
""")

md("## 11. Q5 – Detections of NRT and v2.9.1, 2024–2025 (days covered by both; route T)")
gcode(r"""
pn = det_points(nrt)
pv = det_points(v291[v291.nrt_file_day])
pn["month"] = (pd.to_datetime(pn.year.astype(str) + "-01-01") + pd.to_timedelta(pn.DAY - 1, unit="D")).dt.month
pv["month"] = (pd.to_datetime(pv.year.astype(str) + "-01-01") + pd.to_timedelta(pv.DAY - 1, unit="D")).dt.month
mp_y = match_summary(pn, pv, "NRT", "v291", by="year")
pn["ym"], pv["ym"] = pn.year * 100 + pn.month, pv.year * 100 + pv.month
mp_m = match_summary(pn, pv, "NRT", "v291", by="ym")
mp_y.to_csv(OUT / "points_nrt_vs_v291_yearly.csv", index=False)
mp_m.to_csv(OUT / "points_nrt_vs_v291_monthly.csv", index=False)
display(mp_y.T); display(mp_m)
for r in mp_y.itertuples():
    note(f"{r.year}: {r.pct_NRT_points_found_in_v291:.1f}% of the NRT detection points (with "
         f"{r.pct_NRT_CO2_on_matched_points:.1f}% of the NRT CO2) are in v2.9.1, and {r.pct_v291_points_found_in_NRT:.1f}% "
         f"of the v2.9.1 points are in NRT; on matched points v2.9.1/NRT CO2 = {r.CO2_v291_over_NRT_matched_points:.3f}")
""")

md("## 12. Q7 – Overlap year(s): v2.9.1 against the files used for 2012–2023 (route T)")
gcode(r"""
ov_tabs = []
if not OVERLAP:
    note("No v2.9.1 file for a year up to 2023 was found in the folders listed: the version effect can only be measured "
         "on January-April 2024 (section 10).")
elif ARCH_REC_PATH is None:
    note("Overlap year(s) found, but finn_sc_records_2003_2025.csv.gz was not supplied: section skipped.")
else:
    files = select_v291(catalog, OVERLAP)
    display(files[["name", "year", "granularity", "cdate"]])
    o_sub, o_stats, o_err, o_days = process_many(jobs_from(files, "overlap"), "v2.9.1 overlap", N_WORKERS_GDEX)
    if len(o_err):
        display(o_err)
    ov, _ = build_records(o_sub)
    ov = harmonize_ids(ov, "v2.9.1 overlap")
    ar = pd.read_csv(ARCH_REC_PATH, dtype={"CD_MUN": str}, low_memory=False)
    ar = ar[(ar.sensor == "MODIS+VIIRS") & ar.year.isin(OVERLAP)].copy()
    for c in KEYCOLS:
        if c in ar:
            ar[c] = pd.to_numeric(ar[c], errors="coerce").astype(float)
    ar = add_dates(ar)
    vers = ar.version.unique().tolist()
    COLS2 = ["records", "detections", "events", "events_screened", "points", "area_km2"] + SPECIES
    y2 = ratio_table(summarize(ar, ["year"], screen(ar)), summarize(ov, ["year"], screen(ov)), "FINN_SC", "v291",
                     ["year"], COLS2)
    m2 = ratio_table(summarize(ar, ["year", "month"]), summarize(ov, ["year", "month"]), "FINN_SC", "v291",
                     ["year", "month"], COLS2)
    pts = match_summary(det_points(ar), det_points(ov), "FINN_SC", "v291", by="year")
    y2.to_csv(OUT / "overlap_yearly_FINN_SC_vs_v291.csv", index=False)
    m2.to_csv(OUT / "overlap_monthly_FINN_SC_vs_v291.csv", index=False)
    pts.to_csv(OUT / "overlap_points_FINN_SC_vs_v291.csv", index=False)
    efo = pd.concat([implied_ef(ar, "FINN_SC " + "/".join(vers)), implied_ef(ov, "v2.9.1")], ignore_index=True)
    efo.to_csv(OUT / "overlap_implied_EF.csv", index=False)
    display(y2.set_index("year").T); display(pts.T)
    for r, p in zip(y2.itertuples(), pts.itertuples()):
        note(f"Overlap {r.year} (FINN_SC {'/'.join(vers)} vs v2.9.1): CO2 ratio {r.CO2_v291_over_FINN_SC:.3f}, screened "
             f"events {r.events_screened_v291_over_FINN_SC:.3f}, area {r.area_km2_v291_over_FINN_SC:.3f}; "
             f"{p.pct_FINN_SC_points_found_in_v291:.1f}% of the FINN_SC points are in v2.9.1, "
             f"{p.pct_v291_points_found_in_FINN_SC:.1f}% of the v2.9.1 points in FINN_SC")
""")

md("## 13. Q8 – Statements of the texts under each product (route T)")
gcode(r"""
st_rows = []
for lab, t in (("NRT (texts v8)", yr_n), ("v2.9.1", yr_v)):
    t = t.set_index("year")
    row = {"product": lab}
    for c in ("CO2", "events_screened", "area_km2"):
        row[f"{c}_2024"], row[f"{c}_2025"] = t.loc[2024, c], t.loc[2025, c]
        row[f"{c}_change_2023_2024_pct"] = pct(t.loc[2024, c], FINN_SC_2023[c])
        row[f"{c}_change_2024_2025_pct"] = pct(t.loc[2025, c], t.loc[2024, c])
    if 2024 in MAPBIOMAS_SC_KM2:
        row["FINN_over_MapBiomas_2024"] = t.loc[2024, "area_km2"] / MAPBIOMAS_SC_KM2[2024]
        row["FINN_area_change_2023_2024_pct"] = pct(t.loc[2024, "area_km2"], FINN_SC_2023["area_km2"])
    st_rows.append(row)
stmt = pd.DataFrame(st_rows).set_index("product").T
stmt.to_csv(OUT / "statements_nrt_vs_v291.csv")
display(stmt)
if 2023 in MAPBIOMAS_SC_KM2:
    note(f"MapBiomas area 2023 -> 2024: {pct(MAPBIOMAS_SC_KM2[2024], MAPBIOMAS_SC_KM2[2023]):+.1f}%")
for lab in stmt.columns:
    s = stmt[lab]
    note(f"{lab}: CO2 2023->2024 {s.CO2_change_2023_2024_pct:+.1f}%, 2024->2025 {s.CO2_change_2024_2025_pct:+.1f}%; "
         f"screened events {s.events_screened_change_2023_2024_pct:+.1f}% and {s.events_screened_change_2024_2025_pct:+.1f}%; "
         f"FINN area 2023->2024 {s.get('FINN_area_change_2023_2024_pct', np.nan):+.1f}%; "
         f"FINN/MapBiomas 2024 {s.get('FINN_over_MapBiomas_2024', np.nan):.1f}")
note("Note: under v2.9.1 the 2023->2024 change compares v2.5.1 (2023) with v2.9.1 (2024); see sections 10 and 12.")

mun = []
for lab, rec, fl in (("NRT", nrt, nrt_flag), ("v291", v291, v291_flag)):
    ev = municipal_events(rec, fl)
    mun.append(ev.groupby(["mun_event", "year"]).size().unstack("year").add_prefix(f"{lab}_"))
mun = pd.concat(mun, axis=1).fillna(0).astype(int)
mun = mun.sort_values(f"NRT_{YEARS[-1]}", ascending=False)
mun.to_csv(OUT / "municipal_events_nrt_vs_v291.csv")
display(mun.head(15))
for (y, m), v in MUN_CHECK.items():
    if m in mun.index:
        print(f"check {m} {y}: NRT here {mun.loc[m, f'NRT_{y}']}, FINN_SC {v}")
for lab in ("NRT", "v291"):
    note(f"{lab}: municipalities with >= 100 screened events: "
         + ", ".join(f"{y}: {int((mun[f'{lab}_{y}'] >= 100).sum())}" for y in YEARS)
         + "; Lages " + " -> ".join(str(mun.loc['Lages', f'{lab}_{y}']) for y in YEARS if 'Lages' in mun.index)
         + "; São Joaquim " + " -> ".join(str(mun.loc['São Joaquim', f'{lab}_{y}']) for y in YEARS
                                         if 'São Joaquim' in mun.index))
for lab, rec, fl in (("NRT", nrt, nrt_flag), ("v291", v291, v291_flag)):
    ev = municipal_events(rec, fl)
    e = ev[ev.year == YEARS[-1]]
    if MESO:
        note(f"{lab} {YEARS[-1]}: Serrana {100 * (e.mesorregiao == 'Serrana').mean():.1f}% of the screened events; "
             f"July-September {100 * e.month.isin([7, 8, 9]).mean():.1f}%")
""")

md("## 14. Route G – gridded files (0.1°): check against FINN_SC 2012–2023, then FINNv2.9.1 against NRT in 2024–2025")
code(r"""
GRID_DONE = False
if RUN_GRIDDED and len(nc_files):
    try:
        import xarray as xr  # noqa: F401
        import netCDF4  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "xarray", "netCDF4"], check=True)
    sizes = {}
    for r in nc_files.itertuples():
        if r.base != "local":
            try:
                h = requests.head(r.url, allow_redirects=True, timeout=60)
                sizes[r.name] = round(int(h.headers.get("content-length", 0)) / 1e6, 1)
            except Exception as e:
                sizes[r.name] = repr(e)[:60]
    print("file sizes (MB):", sizes)

    G, info, parts, nc_err = None, [], {}, []
    # one file at a time: download, keep the SC box (and, for CO2, the global total of each day), delete
    for r in nc_files.sort_values(["year", "species"]).itertuples():
        t0 = time.time()
        try:
            p = Path(r.url) if r.base == "local" else fetch_nc(r.url, RAW / "nc" / r.name)
            res = read_nc(p, r.species, want_global=(r.species == "CO2"), start=pd.Timestamp(r.d0))
            if r.base != "local" and not KEEP_NC:
                p.unlink(missing_ok=True)
        except Exception as e:
            nc_err.append(dict(file=r.name, error=str(e)[:300]))
            print("ERROR", r.name, str(e)[:200])
            continue
        if G is None:
            G = dict(lat=res["lat"], lon=res["lon"], dlat=res["dlat"], dlon=res["dlon"])
            cells = cell_weights(G["lat"], G["lon"], G["dlat"], G["dlon"])
            shp2 = (len(G["lat"]), len(G["lon"]))
            G["interior"] = cells.interior.values.reshape(shp2)
            G["frac"] = cells.frac_SC.values.reshape(shp2)
            G["meso"] = {c[5:]: cells[c].values.reshape(shp2) for c in cells.columns
                         if c.startswith("frac_") and c != "frac_SC"}
            cells.drop(columns="geometry").to_csv(OUT / "grid_cells_SC.csv", index=False)
            sc_km2 = float((cells.frac_SC * cell_area_m2(cells.lat.values, G["dlat"], G["dlon"])).sum() / 1e6)
            note(f"Grid {G['dlat']:.3f} x {G['dlon']:.3f} deg, {res['nlat']} x {res['nlon']} cells; SC box {shp2[0]} x {shp2[1]}; "
                 f"{int(G['interior'].sum())} cells entirely inside SC, {int(((G['frac'] > 0) & ~G['interior']).sum())} on the "
                 f"border; area inside SC from the cell fractions {sc_km2:,.0f} km2 (IBGE: about 95,700 km2)")
        elif not (np.allclose(res["lat"], G["lat"]) and np.allclose(res["lon"], G["lon"])):
            nc_err.append(dict(file=r.name, error="grid differs from the first file"))
            continue
        info.append(dict(file=r.name, version=r.ver, species=r.species, year=r.year, variable=res["var"],
                         units=res["units"], conversion=res["desc"], steps=len(res["dates"]), first=res["dates"][0],
                         last=res["dates"][-1], seconds_per_step=float(np.median(res["sec"])),
                         minutes=round((time.time() - t0) / 60, 1), attrs=res["attrs"]))
        if res["t"] is None:
            note(f"WARNING {r.name}: {res['desc']}; not used")
            continue
        T = res["t"]
        d = pd.DataFrame({"date": res["dates"],
                          f"grid_int_{r.species}": (T * G["interior"]).sum((1, 2)),
                          f"grid_frac_{r.species}": (T * G["frac"]).sum((1, 2))})
        if res["glob"] is not None:
            d[f"grid_global_{r.species}"] = res["glob"]
        for m, w in G["meso"].items():
            d[f"grid_meso_{m}_{r.species}"] = (T * w).sum((1, 2))
        parts.setdefault(r.species, []).append(d.groupby("date").sum())
    nc_info = pd.DataFrame(info)
    nc_info.to_csv(OUT / "nc_file_info.csv", index=False)
    display(nc_info.drop(columns=["attrs"]) if len(nc_info) else nc_info)
    if nc_err:
        display(pd.DataFrame(nc_err))
    GS = [s for s in dict.fromkeys(GRID_SPECIES + HISTORY_SPECIES) if s in parts]
    if GS:
        for v, g in nc_info.groupby("version"):
            note(f"Route G units, v{v}:", "; ".join(sorted({f"{r.species}: {r.conversion}" for r in g.itertuples()})))
        gd = pd.concat([pd.concat(parts[s]).groupby(level=0).sum() for s in GS], axis=1).reset_index()
        gd = gd.rename(columns={gd.columns[0]: "date"})
        gd["date"] = pd.to_datetime(gd.date)
        gd["year"], gd["month"] = gd.date.dt.year, gd.date.dt.month
        ver_of = nc_info.groupby("year").version.first().to_dict()
        gd["grid_version"] = gd.year.map(ver_of)
        gd = gd.merge(records_daily(nrt, G, GS, "nrt"), on="date", how="left")
        if fin is not None:
            gd = gd.merge(records_daily(fin, G, GS, "fin"), on="date", how="left")
        arc = None
        hy = sorted(set(HISTORY_YEARS) & set(gd.year))
        if hy and ARCH_REC_PATH is not None:
            arc = pd.read_csv(ARCH_REC_PATH, dtype={"CD_MUN": str}, low_memory=False)
            arc = arc[(arc.sensor == "MODIS+VIIRS") & arc.year.isin(hy)].copy()
            for c in KEYCOLS:
                if c in arc:
                    arc[c] = pd.to_numeric(arc[c], errors="coerce").astype(float)
            arc = add_dates(arc)
            gd = gd.merge(records_daily(arc, G, GS, "arc"), on="date", how="left")
        elif hy:
            note("finn_sc_records_2003_2025.csv.gz not supplied: the 2012-2023 check of route G is skipped")
        rc = [c for c in gd.columns if c.startswith(("nrt_", "fin_", "arc_"))]
        gd[rc] = gd[rc].fillna(0.0)
        gd["nrt_file"] = ~gd.date.isin(NRT_MISSING)
        gd.to_csv(OUT / "gridded_daily.csv", index=False)
        GRID_DONE = True
""")

code(r"""
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)
if GRID_DONE:
    # Q9: check of route G on 2012-2023: gridded v2.5 files against the FINN_SC records of the same years and cells
    hv = []
    for y in sorted(set(HISTORY_YEARS) & set(gd.year)):
        g = gd[gd.year == y]
        for s in GS:
            if f"arc_int_{s}" in g and f"grid_int_{s}" in g and g[f"grid_int_{s}"].sum() > 0:
                a_int, a_all = g[f"arc_int_{s}"].sum(), g[f"arc_all_{s}"].sum()
                hv.append(dict(year=y, species=s, grid_version=g.grid_version.iloc[0],
                               grid_interior=g[f"grid_int_{s}"].sum(), FINN_SC_interior=a_int,
                               grid_over_FINN_SC_interior=g[f"grid_int_{s}"].sum() / a_int,
                               days_differing_1pct=int((np.abs(g[f"grid_int_{s}"] - g[f"arc_int_{s}"])
                                                        > 0.01 * np.maximum(g[f"arc_int_{s}"], 1e-9)).sum()),
                               grid_State_cell_fraction=g[f"grid_frac_{s}"].sum(), FINN_SC_point_in_polygon=a_all,
                               grid_State_over_FINN_SC=g[f"grid_frac_{s}"].sum() / a_all,
                               FINN_SC_interior_share_pct=100 * a_int / a_all))
    hv = pd.DataFrame(hv)
    if len(hv):
        hv.to_csv(OUT / "gridded_check_2012_2023.csv", index=False)
        display(hv)
        for s, h in hv.groupby("species"):
            note(f"Route G check {s}, {h.year.min()}-{h.year.max()} (gridded v{h.grid_version.iloc[0]} files against the "
                 f"FINN_SC records): interior cells ratio {h.grid_over_FINN_SC_interior.min():.3f}-"
                 f"{h.grid_over_FINN_SC_interior.max():.3f}; State from the cell fractions over FINN_SC point in polygon "
                 f"{h.grid_State_over_FINN_SC.min():.3f}-{h.grid_State_over_FINN_SC.max():.3f}; interior cells hold "
                 f"{h.FINN_SC_interior_share_pct.min():.1f}-{h.FINN_SC_interior_share_pct.max():.1f}% of the FINN_SC CO2")

    # Q1: coverage, 2024-2025
    for y in YEARS:
        g = gd[gd.year == y]
        ndays = len(pd.date_range(f"{y}-01-01", f"{y}-12-31"))
        msg = f"Route G {y} (v{g.grid_version.iloc[0] if len(g) else '?'}): {len(g)} daily steps of {ndays} days"
        if "grid_global_CO2" in g:
            zero = g[g.grid_global_CO2 <= 0].date.dt.strftime("%m-%d").tolist()
            msg += f"; days with zero CO2 worldwide: {len(zero)} {zero[:30]}"
        note(msg)
        m = g[~g.nrt_file]
        if len(m) and "grid_int_CO2" in m:
            note(f"Route G {y}: on the {len(m)} days without an NRT file, v2.9.1 has CO2 in the interior cells of SC on "
                 f"{int((m.grid_int_CO2 > 0).sum())} days ({m.grid_int_CO2.sum() / 1e3:,.1f} kt)")

    # Q2, Q3: yearly totals 2024-2025; interior cells (exact comparison) and the State from the cell fractions
    rows = []
    for y in YEARS:
        g = gd[gd.year == y]
        c, m = g[g.nrt_file], g[~g.nrt_file]
        for s in GS:
            if f"grid_int_{s}" not in g or not len(g):
                continue
            row = dict(year=y, species=s, nrt_SC_point_in_polygon=g[f"nrt_all_{s}"].sum() if f"nrt_all_{s}" in g else np.nan,
                       nrt_interior=g[f"nrt_int_{s}"].sum() if f"nrt_int_{s}" in g else np.nan,
                       v291_interior=g[f"grid_int_{s}"].sum(), v291_interior_days_with_nrt=c[f"grid_int_{s}"].sum(),
                       v291_interior_days_without_nrt=m[f"grid_int_{s}"].sum(),
                       v291_SC_cell_fraction=g[f"grid_frac_{s}"].sum())
            row["nrt_interior_share_pct"] = 100 * row["nrt_interior"] / row["nrt_SC_point_in_polygon"]
            row["v291_over_nrt_days_with_nrt"] = row["v291_interior_days_with_nrt"] / row["nrt_interior"]
            row["v291_over_nrt_all_days"] = row["v291_interior"] / row["nrt_interior"]
            row["pct_v291_on_days_without_nrt"] = 100 * row["v291_interior_days_without_nrt"] / row["v291_interior"]
            rows.append(row)
    gy = pd.DataFrame(rows)
    gy.to_csv(OUT / "gridded_yearly_2024_2025.csv", index=False)
    display(gy)
    for r in gy[gy.species == "CO2"].itertuples():
        cl = GAP_CLIMATOLOGY_PCT["CO2"]
        note(f"Route G {r.year} CO2, interior cells ({r.nrt_interior_share_pct:.1f}% of the NRT SC CO2): v2.9.1/NRT = "
             f"{r.v291_over_nrt_days_with_nrt:.3f} on the days with an NRT file and {r.v291_over_nrt_all_days:.3f} on all "
             f"days; {r.pct_v291_on_days_without_nrt:.1f}% of the v2.9.1 CO2 fell on the days without an NRT file"
             + (f" (estimate from the other years: median {cl['median']}%, IQR {cl['q25']}-{cl['q75']}%)" if r.year == 2024 else ""))
        note(f"Route G {r.year} CO2, State: v2.9.1 {r.v291_SC_cell_fraction / 1e6:.3f} Mt (cells weighted by their area in "
             f"SC; see the check above for its accuracy) against NRT {r.nrt_SC_point_in_polygon / 1e6:.3f} Mt (texts v8)")
    for s in GS:
        r = gy[gy.species == s]
        if len(r):
            print(s, "v2.9.1/NRT (interior, days with NRT):", r.v291_over_nrt_days_with_nrt.round(3).tolist(),
                  "| share on days without NRT (%):", r.pct_v291_on_days_without_nrt.round(1).tolist())

    # monthly 2024-2025, interior cells
    g2 = gd[gd.year.isin(YEARS)].copy()
    g2["_c"] = g2.nrt_file.astype(float)
    gm = g2.groupby(["year", "month"]).agg(
        **{f"v291_int_{s}": (f"grid_int_{s}", "sum") for s in GS if f"grid_int_{s}" in g2},
        **{f"nrt_int_{s}": (f"nrt_int_{s}", "sum") for s in GS if f"nrt_int_{s}" in g2},
        days_without_nrt=("nrt_file", lambda x: int((~x).sum())))
    for s in GS:
        if f"nrt_int_{s}" in gm and f"grid_int_{s}" in g2:
            cs = (g2[f"grid_int_{s}"] * g2._c).groupby([g2.year, g2.month]).sum()
            gm[f"{s}_v291_over_nrt_days_with_nrt"] = cs / gm[f"nrt_int_{s}"]
    gm = gm.reset_index()
    gm.to_csv(OUT / "gridded_monthly_2024_2025.csv", index=False)
    if "v291_int_CO2" in gm:
        display(gm[["year", "month", "days_without_nrt", "v291_int_CO2", "nrt_int_CO2", "CO2_v291_over_nrt_days_with_nrt"]])

    # mesoregions 2024-2025: v2.9.1 with the cell fractions; NRT by the mesoregion of each record
    if G["meso"] and "grid_int_CO2" in gd:
        mz = []
        for y in YEARS:
            g = g2[g2.year == y]
            for m in G["meso"]:
                n = nrt[(nrt.year == y) & (nrt.get("mesorregiao", pd.Series(index=nrt.index, dtype=object)) == m)]
                mz.append(dict(year=y, mesorregiao=m, v291_CO2=g[f"grid_meso_{m}_CO2"].sum(), nrt_CO2=n.CO2.sum()))
        mz = pd.DataFrame(mz)
        mz["v291_pct"] = 100 * mz.v291_CO2 / mz.groupby("year").v291_CO2.transform("sum")
        mz["nrt_pct"] = 100 * mz.nrt_CO2 / mz.groupby("year").nrt_CO2.transform("sum")
        mz.to_csv(OUT / "gridded_mesoregion_2024_2025.csv", index=False)
        display(mz)

    # Q4: January-April 2024, interior cells
    if fin is not None and 2024 in YEARS:
        j4 = g2[(g2.year == 2024) & (g2.month <= 4)]
        rows = []
        for lab, sub in (("all days", j4), ("days with an NRT file", j4[j4.nrt_file])):
            for s in GS:
                if f"fin_int_{s}" in sub and f"nrt_int_{s}" in sub and f"grid_int_{s}" in sub:
                    a, b, c = sub[f"nrt_int_{s}"].sum(), sub[f"fin_int_{s}"].sum(), sub[f"grid_int_{s}"].sum()
                    rows.append(dict(days=lab, species=s, NRT=a, final_v251=b, v291=c, final251_over_NRT=b / a,
                                     v291_over_final251=c / b, v291_over_NRT=c / a))
        g4 = pd.DataFrame(rows)
        g4.to_csv(OUT / "gridded_jan_apr_2024_three_products.csv", index=False)
        display(g4)
        r = g4[(g4.species == "CO2") & (g4.days == "days with an NRT file")] if len(g4) else g4
        if len(r):
            r = r.iloc[0]
            note(f"Route G Jan-Apr 2024 CO2 (interior cells, days with an NRT file): final v2.5.1/NRT = "
                 f"{r.final251_over_NRT:.3f} (detections, same code); v2.9.1/final v2.5.1 = {r.v291_over_final251:.3f} "
                 f"(code, final detections); v2.9.1/NRT = {r.v291_over_NRT:.3f}")

    # Q8, Q9: series from the final gridded files (2012-2023 v2.5, 2024-2025 v2.9.1) next to the series of the texts
    ser = []
    for y, g in gd.groupby("year"):
        for s in ("CO2", "CO", "PM25"):
            if f"grid_frac_{s}" not in g or g[f"grid_frac_{s}"].sum() == 0:
                continue
            rec_all = g[f"arc_all_{s}"].sum() if (y in HISTORY_YEARS and f"arc_all_{s}" in g) else (
                g[f"nrt_all_{s}"].sum() if (y in YEARS and f"nrt_all_{s}" in g) else np.nan)
            rec_int = g[f"arc_int_{s}"].sum() if (y in HISTORY_YEARS and f"arc_int_{s}" in g) else (
                g[f"nrt_int_{s}"].sum() if (y in YEARS and f"nrt_int_{s}" in g) else np.nan)
            ser.append(dict(year=y, species=s, grid_version=g.grid_version.iloc[0],
                            grid_State_cell_fraction=g[f"grid_frac_{s}"].sum(), grid_interior=g[f"grid_int_{s}"].sum(),
                            texts_State=rec_all, texts_interior=rec_int,
                            texts_source="FINN_SC v2.5/v2.5.1" if y in HISTORY_YEARS else "NRT v2.5.1"))
    ser = pd.DataFrame(ser).sort_values(["species", "year"])
    for c in ("grid_State_cell_fraction", "grid_interior", "texts_State", "texts_interior"):
        ser[c + "_change_pct"] = ser.groupby("species")[c].transform(lambda x: 100 * x.pct_change())
    ser.to_csv(OUT / "gridded_series_2012_2025.csv", index=False)
    display(ser[ser.species == "CO2"])
    for y in YEARS:
        r = ser[(ser.species == "CO2") & (ser.year == y)]
        if len(r) and (y - 1) in set(ser.year):
            r = r.iloc[0]
            note(f"Route G CO2 {y - 1}->{y}: final gridded files {r.grid_interior_change_pct:+.1f}% (interior cells) and "
                 f"{r.grid_State_cell_fraction_change_pct:+.1f}% (State, cell fractions); texts v8 "
                 f"{r.texts_interior_change_pct:+.1f}% (interior cells) and {r.texts_State_change_pct:+.1f}% (State)")

    # figures
    if "grid_int_CO2" in gd:
        fig, axes = plt.subplots(len(YEARS), 1, figsize=(13, 3.3 * len(YEARS)))
        axes = np.atleast_1d(axes)
        for ax, y in zip(axes, YEARS):
            g = g2[g2.year == y]
            ax.plot(g.date.dt.to_pydatetime(), g.grid_int_CO2 / 1e3, lw=0.9, label="FINNv2.9.1 gridded (final detections)")
            ax.plot(g.date.dt.to_pydatetime(), g.nrt_int_CO2.where(g.nrt_file) / 1e3, lw=0.9,
                    label="FINN v2.5.1 NRT on the same cells")
            for d in g[~g.nrt_file].date:
                ax.axvspan((d - pd.Timedelta(hours=12)).to_pydatetime(), (d + pd.Timedelta(hours=12)).to_pydatetime(),
                           color="0.85", lw=0)
            ax.set_title(f"{y}, 0.1-degree cells entirely inside SC (grey: no NRT file)"); ax.set_ylabel("CO$_2$ (kt/day)")
        axes[0].legend(fontsize=8)
        plt.tight_layout(); plt.savefig(OUT / "gridded_daily_CO2_2024_2025.png", dpi=200); plt.show()
        s = ser[ser.species == "CO2"]
        if len(s):
            fig, ax = plt.subplots(figsize=(10, 3.8))
            ax.bar(s.year - 0.2, s.texts_State / 1e6, width=0.4, label="texts v8 (FINN_SC; NRT for 2024-2025)")
            ax.bar(s.year + 0.2, s.grid_State_cell_fraction / 1e6, width=0.4,
                   label="final gridded files (v2.5; v2.9.1 for 2024-2025), cell fractions")
            ax.set_xticks(s.year); ax.set_ylabel("CO$_2$ (Mt)"); ax.legend(fontsize=8)
            plt.tight_layout(); plt.savefig(OUT / "gridded_series_CO2.png", dpi=200); plt.show()
else:
    print("route G not run")
""")

md("## 15. Figures (route T)")
gcode(r"""
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
fig, axes = plt.subplots(len(YEARS), 1, figsize=(13, 3.3 * len(YEARS)))
axes = np.atleast_1d(axes)
for ax, y in zip(axes, YEARS):
    c = cov[cov.year == y]
    ax.plot(c.date, c.v291_SC_CO2 / 1e3, lw=0.9, label="FINNv2.9.1 (final detections)")
    ax.plot(c.date, c.nrt_SC_CO2.where(c.nrt_file) / 1e3, lw=0.9, label="FINN v2.5.1 NRT")
    for d in c[~c.nrt_file].date:
        ax.axvspan((d - pd.Timedelta(hours=12)).to_pydatetime(), (d + pd.Timedelta(hours=12)).to_pydatetime(),
                   color="0.85", lw=0)
    ax.set_title(f"{y} (grey: no NRT file)"); ax.set_ylabel("CO$_2$ (kt/day)")
axes[0].legend(fontsize=8)
plt.tight_layout(); plt.savefig(OUT / "daily_CO2_nrt_vs_v291.png", dpi=200); plt.show()

fig, axes = plt.subplots(1, len(YEARS), figsize=(6 * len(YEARS), 3.6), sharey=True)
axes = np.atleast_1d(axes)
for ax, y in zip(axes, YEARS):
    m = mo[mo.year == y].set_index("month").reindex(range(1, 13)).fillna(0)
    ax.bar(m.index - 0.2, m.CO2_NRT / 1e3, width=0.4, label="NRT v2.5.1")
    ax.bar(m.index + 0.2, m.CO2_v291 / 1e3, width=0.4, label="v2.9.1")
    ax.set_title(str(y)); ax.set_xticks(range(1, 13)); ax.set_xlabel("month")
axes[0].set_ylabel("CO$_2$ (kt)"); axes[0].legend(fontsize=8)
plt.tight_layout(); plt.savefig(OUT / "monthly_CO2_nrt_vs_v291.png", dpi=200); plt.show()

if fin is not None:
    t = three[three.month > 0]
    fig, ax = plt.subplots(figsize=(6, 3.4))
    for k, (c, lab) in enumerate((("CO2_NRT", "NRT v2.5.1"), ("CO2_final251", "final v2.5.1"), ("CO2_v291", "final v2.9.1"))):
        ax.bar(t.month + (k - 1) * 0.27, t[c] / 1e3, width=0.27, label=lab)
    ax.set_xticks([1, 2, 3, 4]); ax.set_xlabel("month of 2024"); ax.set_ylabel("CO$_2$ (kt)"); ax.legend(fontsize=8)
    plt.tight_layout(); plt.savefig(OUT / "jan_apr_2024_three_products.png", dpi=200); plt.show()
""")

md("## 16. Outputs and summary")
code(r"""
(OUT / "SUMMARY.md").write_text(
    "# FINN 2024-2025: NRT v2.5.1 against FINNv2.9.1 (final detections), Santa Catarina\n\n"
    f"Run of {dt.datetime.now():%Y-%m-%d %H:%M} (Colab). Files: gdex_catalog.csv, v291_file_stats.csv.\n\n"
    + "\n".join("- " + s for s in SUMMARY) + "\n", encoding="utf-8")
print((OUT / "SUMMARY.md").read_text(encoding="utf-8"))
if USE_DRIVE and Path(DRIVE_DIR).exists():
    dst = Path(OUT_DRIVE); dst.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*"):
        shutil.copy(p, dst / p.name)
    print("outputs copied to", dst)
print(sorted(p.name for p in OUT.glob("*")))
""")

md(r"""
## How to read the results

**Route G (gridded files; always runs when the netCDF files are reachable)**

- `nc_file_info.csv`: version, variable, units and conversion of each file; a file whose units are not recognized is
  reported and not used.
- `gridded_check_2012_2023.csv` (Q9) – **read this first.** The gridded v2.5 files against the FINN_SC records of the
  same years on the same cells. A ratio of about 1.000 on the interior cells validates the unit conversion and the
  gridding of route G with data already known; `grid_State_over_FINN_SC` shows how close the State totals from the cell
  fractions come to the point-in-polygon totals of the texts. If the ratios are far from 1, route G is not reliable and
  its 2024–2025 numbers must not be used.
- `gridded_daily.csv`: one row per day, with v2.9.1 on the interior cells, on all cells weighted by their area in SC, and
  worldwide (CO₂), and the NRT records (and the final v2.5.1 records, January–April 2024) on the same interior cells.
- `gridded_yearly_2024_2025.csv`: `pct_v291_on_days_without_nrt` is the measured share of each year on the days without an NRT file
  (Q2; replaces the estimate of 20.9% for 2024); `v291_over_nrt_days_with_nrt` compares the products on the same cells
  and days (Q3); `v291_SC_cell_fraction` is the approximate State total of v2.9.1.
- `gridded_jan_apr_2024_three_products.csv`: final v2.5.1/NRT isolates the detections (same code); v2.9.1/final v2.5.1
  isolates the code (final detections) (Q4).
- `gridded_series_2012_2025.csv`: the series from the final gridded files (v2.5 up to 2023, v2.9.1 for 2024–2025) next
  to the series of the texts (FINN_SC, NRT for 2024–2025), with the year-to-year changes. The version changes in 2024 in
  the gridded series; section 10/14 (January–April 2024) measures the code effect.
- The interior cells hold most, not all, of the State's emissions (`nrt_interior_share_pct`); ratios on those cells are
  exact comparisons, State totals from the cell fractions are approximations.

**Route T (text files; runs only when they are found)**

- `coverage_daily_nrt_vs_v291.csv`, `v291_split_by_nrt_file_days.csv`, `yearly_*`, `monthly_*`, `mesoregion_*`: as
  route G, but with records, detections, events, screened events and area, clipped point in polygon as in FINN_SC.
- `jan_apr_2024_three_products.csv` and the point-matching tables: whether the two final products have the same
  detections, so that the ratio v2.9.1/final v2.5.1 measures the code alone.
- `overlap_*.csv`: only if GDEX holds v2.9.1 text files for a year up to 2023 (series break, Q7).
- `statements_nrt_vs_v291.csv` and `municipal_events_nrt_vs_v291.csv`: the numbers quoted in the texts under each
  product; the NRT column must reproduce the v8 texts (check lines for Lages and São Joaquim).
""")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}, "colab": {"provenance": []}},
      "nbformat": 4, "nbformat_minor": 5}
json.dump(nb, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("written", sys.argv[1], len(cells), "cells")
