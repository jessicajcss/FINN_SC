#!/usr/bin/env python3
"""Builds notebooks/validation/validation_S2_TROPOMI.ipynb from the cell texts below and valmath.py (embedded with
%%writefile so that the notebook runs alone in Colab). Usage: python build_validation_nb.py [OUT.ipynb]"""
import sys
from pathlib import Path
import nbformat as nbf

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "validation_S2_TROPOMI.ipynb"
VALMATH = (HERE / "valmath.py").read_text(encoding="utf-8")
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r"""
# Independent checks of the FINN inventory of Santa Catarina: Sentinel-2 burned area and TROPOMI CO

This notebook answers the two requests of the adversarial reviews that the inventory itself cannot answer:

* **Part A, Sentinel-2.** How much of the area that FINN assigns to its detections is burned land, and how often
  does MapBiomas Fire add or miss burned land? Random points inside a stratified sample of FINN records and a random
  sample of MapBiomas burned pixels are labelled blind on the Sentinel-2 images (20 m) around their dates.
* **Part C, Sentinel-2 in 1 km cells (13 Dec 2026).** How much land burned in the fire season, against the FINN
  area of the same cells? Systematic points in a stratified random sample of 1 km cells are labelled blind on daily
  Sentinel-2 mosaics from May to December. Part C replaces the FINN part of Part A (see the note there).
* **Part B, TROPOMI CO.** Is the CO column downwind of the highland grasslands of Serrana consistent with the CO
  emissions of FINN and of GFAS v1.2? An upwind/downwind mass balance of a wind-aligned box (Jacob et al. 2016;
  cross-sectional flux, Varon et al. 2018) converts the TROPOMI column difference into an emission rate at the
  time of the overpass, and the same relation converts each inventory into the column difference it implies.

**What the results can and cannot show.** Part A rests on visual interpretation of Sentinel-2 images, which is closer to the
scars than MODIS or Landsat products but is not ground truth, especially for brief, low-severity grassland fires
between two clear images. Part B is a constraint under stated transport assumptions (steady state,
boundary-layer-mean wind, no loss of CO over a few hours), not a transport-model inversion. Days whose expected
signal is below the noise of the column difference cannot test an inventory; the notebook reports how many days
are informative before it reports any scaling factor.

**How to run.** Google Colab with an Earth Engine Cloud project (ERA5 is read from the Earth Engine catalog, so no
Copernicus Climate Data Store account is needed). Earth Engine work is sent as export tasks to Google Drive, because
interactive requests over many images time out; after the tasks finish, rerun the reading cells. `MOCK = True` runs every step on
synthetic data with a known answer (no account needed) and checks that the code recovers it.

Inputs (from the FINN_SC repository; put them in `IN_DIR` on Drive, or run inside the repository):
`data/derived/finn_sc_records_2003_2025.csv.gz`, `results/tables/recurrence_grid_2km.csv`,
`data/external/gfas_v12_CO_daily_cells_2018_2025.csv.gz`, `data/external/sc_municipios_2024_atributos.csv`,
`gee/SC_municipios_2024_simplified.gpkg`, `results/tables/mapbiomas_state.csv`.

References: Pasquarella et al. (2023), CVPR Workshops, doi:10.1109/CVPRW59228.2023.00206 (Cloud Score+); Cochran (1977),
Sampling Techniques; Olofsson et al. (2014), Remote Sens. Environ. 148, 42; Landgraf et al. (2016), Atmos. Meas.
Tech. 9, 4955 (TROPOMI CO); Jacob et al. (2016), Atmos. Chem. Phys. 16, 14371; Varon et al. (2018), Atmos. Meas.
Tech. 11, 5673; Kaiser et al. (2012), Biogeosciences 9, 527 (GFAS); Hersbach et al. (2020), Q. J. R. Meteorol. Soc.
146, 1999, doi:10.1002/qj.3803 (ERA5).
""")

code(r"""
# 1. Packages (Colab). Skip when they are installed.
%pip install -q earthengine-api pyproj geopandas scipy
""")

code(r"""
# 2. Parameters. Every choice that is an assumption is named here and printed with the results.
from pathlib import Path
import os, sys, json, datetime as dt
MOCK = False                       # True: synthetic inputs with a known answer, no Earth Engine access
PROJECT = "ee-jessicajcss"         # Earth Engine Cloud project
DRIVE_FOLDER = "FINN_SC_validation"
IN_COLAB = "google.colab" in sys.modules
if IN_COLAB and not MOCK:
    from google.colab import drive
    drive.mount("/content/drive")
    IN_DIR = Path("/content/drive/MyDrive/FINN_SC_validation_inputs")
    OUT_DIR = Path("/content/drive/MyDrive") / DRIVE_FOLDER
else:                               # inside the repository (notebooks/validation/) or a local folder
    ROOT = Path.cwd().resolve().parents[1] if (Path.cwd().resolve().parents[1] / "config").is_dir() else Path.cwd()
    IN_DIR = ROOT
    OUT_DIR = Path.cwd() / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

def inp(rel):
    # repository layout first, flat folder second
    p = IN_DIR / rel
    return p if p.exists() else IN_DIR / Path(rel).name

# --- Part A: Sentinel-2 (design v3, 12 Dec 2026: visual check of FINN records and MapBiomas pixels)
YEARS_A = [2019, 2020, 2021, 2022, 2023]   # FINN v2.5 (2019-2021) and v2.5.1 (2022-2023)
SEED = 20261211
N_FINN = 20                        # FINN records sampled per land-cover group and year (15 strata: 300 points)
N_MB = 40                          # MapBiomas Fire C5.1 burned pixels sampled per year over the State (200 points)
WIN_BEFORE, WIN_AFTER = 30, 45     # days of Sentinel-2 images shown before and after the date of each point
MAX_FRAMES = 18                    # at most this many clear images per filmstrip (in time order)
CS_THR = 0.60                      # Cloud Score+ cs_cdf of the point (40 m around it) for an image to be shown
N_BOOT = 1000                      # bootstrap replicates inside strata
C51 = "projects/mapbiomas-public/assets/brazil/fire/collection5_1/"
FIRE51 = C51 + "mapbiomas_fire_collection51_annual_burned_v1"        # bands burned_area_<year>
MONTH51 = C51 + "mapbiomas_fire_collection51_monthly_burned_v1"      # bands burned_monthly_<year>, month 1-12
LC_GROUPS = {"grassland": "grassland", "agriculture": "crops and pasture", "pasture": "crops and pasture",
             "forest": "forest and plantation", "plantation": "forest and plantation"}   # 'other' is left out

# --- Part C: Sentinel-2 burned area in 1 km cells over the fire season (design of 13 Dec 2026, replaces the FINN part
# of Part A, whose circles did not match the footprint of the detections)
YEARS_C = [2020, 2021, 2022]       # FINN v2.5 (2020, 2021) and v2.5.1 (2022)
SEASON_C = (6, 11)                 # June to November: FINN area and new scars are counted in these months
IMG_C = ("05-01", "12-15")         # images shown: May as reference before the season, early December after it
CELL_M, MARGIN_M, GRID_N = 1000, 200, 5   # 1 km cells (UTM 22S, EPSG:31982), 200 m margin in the images, 5 x 5 points
NEAR_CELLS = 2                     # S4b: cells within 2 cells of a cell with FINN area or MapBiomas burned area
# cells sampled per stratum and year (decided 13 Dec from the C3 counts: about 90 per year, 60 of them in the cells with
# FINN area and the cells next to them, S1, S2, S3a, S4a, which carry the main comparison; at least 6 per stratum)
N_C = {"S1": 12, "S2": 16, "S3a": 8, "S4a": 24, "S3b": 6, "S4b": 8, "S5g": 6, "S5o": 10}
CS_THR_C = 0.60                    # Cloud Score+ cs_cdf, mean over the cell, for a daily mosaic to count as clear
MAX_FRAMES_C = 36                  # clear days shown per cell; more are thinned to evenly spaced days
FRAMES_PER_PNG, PX_C, RING_M = 12, 240, 20   # frames per PNG, frame size (px, about 5.8 m), radius of the point rings (m)
MIN_POINTS_C = 13                  # a cell enters the estimates when at least 13 of its 25 points are labelled 0 or 1
MAX_GAP_C = 20                     # sensitivity: cells whose longest gap between clear days in the season is <= 20 days
SEED_C = 20261213

# --- Part B: TROPOMI CO
YEARS_B = list(range(2019, 2026))  # TROPOMI OFFL L3 CO starts 2018-06-28
MONTHS_B = [6, 7, 8, 9, 10, 11]    # fire season with June and November for days without fire
MESO_B = "Serrana"                 # box centred on the CO-weighted centroid of its FINN records (Jul-Oct)
L_KM, W_KM, STRIP_KM, MARGIN_KM = 120.0, 120.0, 30.0, 40.0
GRID_DEG = 0.1                     # TROPOMI cells averaged on this grid (pixels are about 5.5 x 7 km)
U_MIN = 2.0                        # assumption: no mass balance below 2 m s-1 (direction and steady state unreliable)
MIN_STRIP_FRAC = 0.5               # at least half of the grid cells of each strip must hold a valid column
OUT_SC_MAX = 0.10                  # days with more than 10% of the GFAS CO of the box outside the state are dropped
NULL_FRAC = 0.02                   # null days: both inventories below 2% of their fire-season 90th percentile
DETECT_K = 2.0                     # informative day: expected column difference > 2 x SD of the null days
WIND_LEVEL = "pbl"                 # "pbl": boundary-layer mean of the 100 m and 850 hPa winds; "100m": sensitivity check
GOES_YEARS = [2019, 2020, 2021, 2022, 2023, 2024]   # GOES-16 FDCF ends 2025-04-07 (replaced by GOES-19)
GOES_MONTHS = (7, 10)
FIRE_CODES = [10, 11, 13, 14, 30, 31, 33, 34]       # processed, saturated, high and medium probability (and filtered)
print("MOCK =", MOCK, "| inputs:", IN_DIR, "| outputs:", OUT_DIR)
""")

code("%%writefile valmath.py\n" + VALMATH)

code(r"""
# 3. Imports and a self-check of the mass balance on a synthetic plume (the full checks are tests/test_valmath.py)
import importlib, numpy as np, pandas as pd
import valmath as vm
importlib.reload(vm)
from pyproj import Transformer
_lo, _la = np.meshgrid(np.arange(-52.8, -47.8, 0.05), np.arange(-30.3, -25.3, 0.05))
_x, _y = vm.local_xy_km(_lo.ravel(), _la.ravel(), -50.3, -27.8)
_s, _n = vm.wind_frame(_x, _y, 3.0, -4.0)
_q = 150.0 / (L_KM * 1e3 * W_KM * 1e3)
_col = np.where(np.abs(_n) <= W_KM / 2, _q * np.clip(_s + L_KM / 2, 0, L_KM) * 1e3 / 5.0, 0.0) / vm.M_CO
_r = vm.mass_balance(0.035 + _col, _s, _n, 5.0, L_KM, W_KM, STRIP_KM, MARGIN_KM)
assert abs(_r["E_kg_s"] / 150.0 - 1) < 0.03, _r
print("mass balance recovers 150 kg/s:", round(_r["E_kg_s"], 1))
""")

code(r"""
# 4. Inputs
import geopandas as gpd
rng = np.random.default_rng(SEED)
if MOCK:
    exec(open("mock_inputs.py").read())          # writes synthetic inputs in the same formats (see mock_inputs.py)
REC = pd.read_csv(inp("data/derived/finn_sc_records_2003_2025.csv.gz"))
REC = REC[(REC.sensor == "MODIS+VIIRS") & REC.version.isin(["v2.5", "v2.5.1"])].copy()
REC["date"] = pd.to_datetime(REC.year.astype(str) + "-01-01") + pd.to_timedelta(REC.DAY - 1, unit="D")
MUN = pd.read_csv(inp("data/external/sc_municipios_2024_atributos.csv"))
REC = REC.merge(MUN[["CD_MUN", "mesorregiao"]], on="CD_MUN", how="left")
GRID = pd.read_csv(inp("results/tables/recurrence_grid_2km.csv"))
GFAS = pd.read_csv(inp("data/external/gfas_v12_CO_daily_cells_2018_2025.csv.gz"), parse_dates=["date"])
SC = gpd.read_file(inp("gee/SC_municipios_2024_simplified.gpkg")).to_crs(4326)
SC_UNION = SC.union_all() if hasattr(SC, "union_all") else SC.unary_union
print(f"FINN MODIS+VIIRS records {len(REC):,}; 2 km cells {len(GRID):,}; GFAS cell-days {len(GFAS):,}")
# FINN records hold emissions in tonnes per record and AREA in m2 (repository docs/provenance.md, section 1);
# the README of the FINN files does not state the time reference of DAY, read here as a UTC day.
""")

md(r"""
## Part A. Does the FINN area burn? A visual check of FINN records and MapBiomas pixels with Sentinel-2

**Why this design.** The first two versions mapped burned area automatically in sampled 2 km cells (largest drop of
NBR in the year above 0.10). On the real data they flagged 23-94% of the cells as burned (11-12 Dec 2026), because
harvests, seasonal change, haze and terrain also lower NBR, so the map could not serve even as a stratifier. This
version uses no automatic map: an analyst labels sampled points on the Sentinel-2 images themselves.

**Two samples.** (1) *FINN records*: the MODIS+VIIRS records of 2019-2023 that fall in the 2 km cells of the
recurrence frame (dominant MapBiomas class of 2019; cells dominated by other classes left out), stratified by
land-cover group x year, `N_FINN` records per stratum (simple random sampling without replacement). Inside each
record, one point uniformly distributed in the circle whose area is the FINN area of the record (radius
sqrt(AREA/pi)), so the label of the point is an unbiased estimate of the burned share of that circle.
(2) *MapBiomas Fire Collection 5.1*: `N_MB` burned pixels per year drawn at random over the State.

**Reference.** The clear Sentinel-2 images (20 m, false colour B12-B8A-B4, Cloud Score+ at the point >= 0.60) from 30
days before to 45 days after the FINN detection date or the middle of the MapBiomas month, in time order. Label 1 if a
burn scar appears at the point inside the window, 0 if the point does not change or a scar was already there in the
first image, blank if clouds or too few images prevent a decision. The file mixes the two samples in random order and
hides their source and the MapBiomas class (blind labelling).

**Estimates.** (a) Share of the FINN area that burned inside the window: combined ratio estimator (Cochran 1977,
sec. 6.11) of sum(AREA x label) over sum(AREA), strata weighted by their number of records. (b) MapBiomas user's
accuracy: share of mapped pixels that show a scar, years weighted by the MapBiomas area (Collection 4 totals of
`mapbiomas_state.csv`, within 2.4% of Collection 5.1). (c) MapBiomas omission inside the FINN circles: share of the
burned FINN area whose point MapBiomas did not map that year. Intervals: bootstrap inside strata. Points that cannot
be labelled are left out and counted (assumed missing at random).

**What it can and cannot show.** It measures how much of the area that FINN assigns to its detections is burned land,
and how often MapBiomas misses or adds burned land, on probability samples. It does not estimate burned area that
FINN did not detect.
""")

md(r"""
**Note of 13 Dec 2026: the FINN part of Part A is superseded by Part C.** The circle drawn around each FINN record does not
reproduce where FINN places its area. In FINN v2.5 each detection is a square of 0.14 km2 (VIIRS) or 1 km2 (MODIS),
overlapping detections form a daily polygon, and the polygon is split by Voronoi into one piece per detection and then
by land cover (Wiedinmyer et al. 2023, GMD 16, 3873, sect. 2.2). A record is one land-cover piece of a detection; 71% of
the sampled records were pieces of a larger polygon, and in 62% of the polygons with more than one record all pieces
share one coordinate. A scar anywhere
in the 375 m to 1 km footprint can therefore fall outside the circle, so the burned share of the circles mixes the size
of the FINN area with the position of the fire inside the footprint and is not reported. The MapBiomas results of Part A
(user's accuracy at sampled MapBiomas pixels, omission at burned points) and the agreement between interpreters compare
fine-resolution products at the same point and remain valid. Cells A1-A4 are kept unchanged so that their outputs can be
reproduced.
""")

code(r"""
# A1. FINN records in the frame, stratified sample of records and one random point inside each record's circle
to_utm = Transformer.from_crs(4326, 31982, always_xy=True)
to_geo = Transformer.from_crs(31982, 4326, always_xy=True)
F = GRID[GRID.dominant.isin(LC_GROUPS)][["ix", "iy", "dominant"]].copy()
F["lc"] = F.dominant.map(LC_GROUPS)
def to_cells(lon, lat):
    x, y = to_utm.transform(np.asarray(lon, float), np.asarray(lat, float))
    return x, y, np.floor(x / 2000).astype(int), np.floor(y / 2000).astype(int)
RA = REC[REC.year.isin(YEARS_A)].copy()
RA["x"], RA["y"], RA["ix"], RA["iy"] = to_cells(RA.LONGI, RA.LATI)
RA = RA.merge(F[["ix", "iy", "lc"]], on=["ix", "iy"], how="left")
print(f"FINN area outside the frame ('other' cells or unclassified): {100 * RA.AREA[RA.lc.isna()].sum() / RA.AREA.sum():.1f}%")
RA = RA[RA.lc.notna()].reset_index(drop=True)
RA["date"] = pd.to_datetime(RA.year.astype(str) + "-01-01") + pd.to_timedelta(RA.DAY - 1, unit="D")
RA["stratum"] = RA.lc + " | " + RA.year.astype(str)
N_REC = RA.groupby("stratum").size().to_dict()                      # records per stratum (population)
rs = np.random.default_rng(SEED)
PF = pd.concat([g.sample(min(N_FINN, len(g)), random_state=int(rs.integers(1e9))) for _, g in RA.groupby("stratum")],
               ignore_index=True)
px, py = vm.point_in_circle(PF.x, PF.y, np.sqrt(PF.AREA / np.pi), rs.random(len(PF)), rs.uniform(0, 2 * np.pi, len(PF)))
PF["lon"], PF["lat"] = to_geo.transform(px, py)
PF["point_id"] = ["F%03d" % i for i in range(len(PF))]
PF["source"], PF["anchor"] = "FINN", PF.date
print(RA.groupby(["lc", "year"]).agg(records=("AREA", "size"), finn_km2=("AREA", lambda a: a.sum() / 1e6)).round(1)
      .unstack("year"))
print(f"{len(PF)} FINN points; nominal circle radius {np.sqrt(PF.AREA / np.pi).min():.0f}-{np.sqrt(PF.AREA / np.pi).max():.0f} m")
""")

code(r"""
# A2. Earth Engine: MapBiomas Fire C5.1 class and month at the FINN points (one interactive request per year) and
# export tasks that draw N_MB MapBiomas burned pixels per year (A_mb_points_<year>.csv)
import glob
def band_of(names, year):
    hits = [b for b in names if b.endswith("_" + str(year))]
    assert len(hits) == 1, (year, hits)
    return hits[0]
if MOCK:
    PF, PM = mock_a3(PF, YEARS_A, GRID, LC_GROUPS)               # defined in mock_inputs.py
else:
    import ee
    try:
        ee.Initialize(project=PROJECT)
    except Exception:
        ee.Authenticate(); ee.Initialize(project=PROJECT)
    fire51, mon51 = ee.Image(FIRE51), ee.Image(MONTH51)
    NF, NMo = fire51.bandNames().getInfo(), mon51.bandNames().getInfo()
    def mb_bands(y):
        return ee.Image.cat([fire51.select(band_of(NF, y)).gt(0).unmask(0).rename("mb_burned"),
                             mon51.select(band_of(NMo, y)).unmask(0).rename("mb_month")])
    if "mb_burned" not in PF:
        rows = []
        for y, g in PF.groupby("year"):
            fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([r.lon, r.lat]), {"point_id": r.point_id})
                                       for r in g.itertuples()])
            res = mb_bands(y).sampleRegions(collection=fc, properties=["point_id"], scale=30).getInfo()
            rows += [f["properties"] for f in res["features"]]
        PF = PF.merge(pd.DataFrame(rows), on="point_id", how="left", validate="1:1")
        PF[["mb_burned", "mb_month"]] = PF[["mb_burned", "mb_month"]].fillna(0).astype(int)
    print(f"FINN points on MapBiomas burned pixels of the same year: {PF.mb_burned.sum()} of {len(PF)}")
    sc_geom = ee.Geometry(SC_UNION.simplify(0.005).__geo_interface__)
    have = {Path(p).stem for p in glob.glob(str(OUT_DIR / "A_mb_points_*.csv"))}
    for y in YEARS_A:
        name = f"A_mb_points_{y}"
        if name in have:
            continue
        pts = (mb_bands(y).addBands(ee.Image.pixelLonLat())
               .stratifiedSample(numPoints=0, classBand="mb_burned", region=sc_geom, scale=30, seed=SEED + y,
                                 classValues=[1], classPoints=[N_MB], tileScale=16, geometries=False))
        task = ee.batch.Export.table.toDrive(collection=pts, description=name, folder=DRIVE_FOLDER, fileFormat="CSV",
                                             selectors=["mb_month", "longitude", "latitude"])
        task.start(); print("started", name)
    files = sorted(glob.glob(str(OUT_DIR / "A_mb_points_*.csv")))
    if len(files) == len(YEARS_A):
        PM = pd.concat([pd.read_csv(f).assign(year=int(Path(f).stem.split("_")[-1])) for f in files], ignore_index=True)
        PM = PM.rename(columns={"longitude": "lon", "latitude": "lat"})
    else:
        PM = None
        print("Wait for the A_mb_points tasks (Earth Engine Tasks tab), then run A2 again.")
PM_RAW = None if PM is None else PM.copy()                    # A3 always starts from these
PF.to_csv(OUT_DIR / "A_finn_points.csv", index=False)
""")

code(r"""
# A3. Labelling material: MapBiomas points placed in the frame, both samples mixed in random order, and one filmstrip of
# the clear Sentinel-2 images per point (the yellow ring, 60 m wide, marks the point). Each filmstrip is saved as a PNG
# in A_filmstrips_v3/ right after Earth Engine makes it, because the thumbnail URLs stop working within hours (12 Dec:
# both URL sets answered 401 'Invalid token' a few hours later). About 3-4 s per point; the cell saves its progress, can
# be rerun, and makes again only the PNGs that are missing.
import io, time
LABEL_FILE, TO_FILL = OUT_DIR / "A_labels_v3.csv", OUT_DIR / "A_labels_v3_to_fill.csv"
KEY_FILE, PART_FILE = OUT_DIR / "A_labels_v3_key.csv", OUT_DIR / "A_labels_v3_urls_partial.csv"
FS_DIR = OUT_DIR / "A_filmstrips_v3"
if PM_RAW is not None:
    PM = PM_RAW.copy()                                          # always from the exported points (A3 can be rerun)
    PM["x"], PM["y"], PM["ix"], PM["iy"] = to_cells(PM.lon, PM.lat)
    PM = PM.merge(F[["ix", "iy", "lc"]], on=["ix", "iy"], how="left", validate="m:1")
    print(f"MapBiomas points outside the frame (cells dominated by 'other', left out): {PM.lc.isna().sum()} of {len(PM)}")
    PM = PM[PM.lc.notna()].reset_index(drop=True)
    PM["point_id"] = ["M%03d" % i for i in range(len(PM))]
    PM["source"], PM["mb_burned"] = "MapBiomas", 1
    PM["anchor"] = pd.to_datetime(dict(year=PM.year, month=PM.mb_month.clip(1, 12), day=15))
    cols = ["point_id", "source", "year", "lc", "lon", "lat", "anchor", "mb_burned", "mb_month"]
    ALL = pd.concat([PF[cols + ["AREA", "stratum"]], PM[cols]], ignore_index=True)
    ALL = ALL.sample(frac=1, random_state=SEED).reset_index(drop=True)           # random order (blind)
    ALL[["point_id", "source", "year", "lc", "mb_burned", "mb_month", "AREA", "stratum"]].to_csv(KEY_FILE, index=False)
    FS_DIR.mkdir(exist_ok=True)

def s2_filmstrip(r):
    # clear Sentinel-2 images at the point between anchor - WIN_BEFORE and anchor + WIN_AFTER: (dates, URL or "")
    pt = ee.Geometry.Point([float(r.lon), float(r.lat)])
    t0 = (r.anchor - pd.Timedelta(days=WIN_BEFORE)).strftime("%Y-%m-%d")
    t1 = (r.anchor + pd.Timedelta(days=WIN_AFTER)).strftime("%Y-%m-%d")
    col = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(pt).filterDate(t0, t1)
           .linkCollection(CSP, ["cs_cdf"])
           .map(lambda im: im.set({"cs_pt": im.select("cs_cdf").reduceRegion(ee.Reducer.mean(), pt.buffer(40), 20)
                                   .get("cs_cdf"), "day": im.date().format("YYYY-MM-dd")}))
           .filter(ee.Filter.gte("cs_pt", CS_THR)))
    # distinct() returns a FeatureCollection in the Python client (earthengine-api, ee/collection.py), so the result
    # is cast back to an ImageCollection; without the cast, map() hands Features to visualize()
    col = ee.ImageCollection(col.distinct("day")).sort("system:time_start").limit(MAX_FRAMES)
    days = col.aggregate_array("day").getInfo()
    if len(days) < 2:
        return days, ""
    ring = ee.Image().byte().paint(ee.FeatureCollection([ee.Feature(pt.buffer(30))]), 1, 2).visualize(palette=["ffff00"])
    vis = col.map(lambda im: im.visualize(bands=["B12", "B8A", "B4"], min=0, max=4000).blend(ring))
    return days, vis.getFilmstripThumbURL({"region": pt.buffer(600).bounds(), "dimensions": 200, "format": "png"})

def save_png(url, path):
    import requests
    for k in range(4):
        try:
            resp = requests.get(url, timeout=180)
            if resp.status_code == 200 and resp.content[:4] == b"\x89PNG":
                path.write_bytes(resp.content)
                return True
        except Exception:
            pass
        time.sleep(5 * (k + 1))
    return False

if MOCK and PM is not None:
    mock_filmstrips(ALL, FS_DIR, TO_FILL, MAX_FRAMES)            # defined in mock_inputs.py
elif PM is not None:
    CSP = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
    if not TO_FILL.exists():
        done = pd.read_csv(PART_FILE) if PART_FILE.exists() else pd.DataFrame(columns=["point_id"])
        rows, seen = done.to_dict("records"), set(done.point_id)
        for r in ALL.itertuples():
            if r.point_id in seen:
                continue
            days, url = s2_filmstrip(r)
            if url:
                save_png(url, FS_DIR / f"{r.point_id}.png")
            rows.append(dict(point_id=r.point_id, n_images=len(days), dates=" ".join(days), url=url, label=""))
            if len(rows) % 25 == 0:
                pd.DataFrame(rows).to_csv(PART_FILE, index=False); print(len(rows), "of", len(ALL), flush=True)
        LB = pd.DataFrame(rows).set_index("point_id").loc[ALL.point_id].reset_index()
        LB.to_csv(TO_FILL, index=False)
    LB = pd.read_csv(TO_FILL, keep_default_na=False).set_index("point_id")
    todo = [p for p in LB.index[LB.n_images >= 2] if not (FS_DIR / f"{p}.png").exists()]
    if todo:
        print(f"making the {len(todo)} filmstrip PNGs that are missing", flush=True)
        AI = ALL.set_index("point_id")
        for j, p in enumerate(todo, 1):
            days, url = s2_filmstrip(AI.loc[p])
            if " ".join(days) != LB.at[p, "dates"]:                  # the PNG and the table must hold the same frames
                print(f"  {p}: clear dates changed since the first pass ({len(LB.at[p, 'dates'].split())} -> {len(days)})")
                LB.loc[p, ["n_images", "dates"]] = [len(days), " ".join(days)]
            LB.at[p, "url"] = url
            if url:
                save_png(url, FS_DIR / f"{p}.png")
            if j % 25 == 0 or j == len(todo):
                LB.reset_index().to_csv(TO_FILL, index=False); print(" ", j, "of", len(todo), flush=True)
if PM is not None:
    LB = pd.read_csv(TO_FILL, keep_default_na=False)
    have = sum((FS_DIR / f"{p}.png").exists() for p in LB.point_id[LB.n_images >= 2])
    print(f"{len(LB)} points; {(LB.n_images >= 2).sum()} with at least two clear images; filmstrip PNGs on Drive: {have}")
""")

code(r"""
# A3b. Labelling page (A_labelling_v3.html, one self-contained file). Each filmstrip is cut into its frames and laid out
# in rows with the image date under each frame. The page shows a running number only (no point id, so the source stays
# hidden), keeps the answers in the browser while you work, and exports A_labels_v3.csv for A4 (point_id; label 1, 0 or
# blank; answer 1, 0, 9 or blank, which the page can import again to resume).
# Keys: 1 = new burn scar at the ring, 0 = no new scar, 9 = cannot tell, arrows = previous / next.
import base64, json as _json
LABEL_PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FINN SC labelling v3</title>
<style>
:root{--ink:#1d1d1f;--muted:#5f6368;--line:#d9d9de;--bg:#f6f6f4;--card:#ffffff;--yes:#b3261e;--no:#1e6b3a;--na:#5f6368;--accent:#1a5fb4}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{position:sticky;top:0;background:var(--card);border-bottom:1px solid var(--line);padding:10px 16px;z-index:2}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
h1{font-size:16px;margin:0 12px 0 0}
.bar{flex:1;min-width:160px;height:8px;background:#e8e8ec;border-radius:4px;overflow:hidden}.bar>i{display:block;height:100%;background:var(--accent);width:0}
main{max-width:1320px;margin:0 auto;padding:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}
#pos{font-size:20px;font-weight:600}#state{font-weight:600}
.imgwrap{overflow:auto;margin:12px 0;border:1px solid var(--line);border-radius:6px;background:#fff}
.imgwrap img{display:block;image-rendering:pixelated;width:100%;max-width:1400px;height:auto}
.none{padding:40px;text-align:center;color:var(--muted)}
button{font:inherit;border:1px solid var(--line);background:#fff;border-radius:8px;padding:9px 14px;cursor:pointer}
button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.yes{background:var(--yes);color:#fff;border-color:var(--yes)}.no{background:var(--no);color:#fff;border-color:var(--no)}.na{background:var(--na);color:#fff;border-color:var(--na)}
.big{font-size:17px;padding:12px 20px}
.hint{color:var(--muted);font-size:13px}#msg{color:var(--accent);font-weight:600;min-height:1.4em}
kbd{border:1px solid var(--line);border-bottom-width:2px;border-radius:4px;padding:0 5px;font-size:12px;background:#fafafa;color:var(--ink)}
</style></head><body>
<header><div class="row"><h1>FINN SC, Sentinel-2 labels (v3)</h1><div class="bar"><i id="fill"></i></div><span id="count"></span>
<button id="exp">Export CSV</button><label class="hint"><input type="file" id="imp" accept=".csv"> import CSV</label></div></header>
<main><div class="card">
<div class="row"><span id="pos"></span><span id="state"></span></div>
<p class="hint">Look at the yellow ring. Label 1 if a burn scar appears at the ring in a later frame and was not there in the earlier frames; 0 if no new scar appears; 9 if you cannot tell (clouds, smoke, too few frames). Frames run in time order, left to right and top to bottom, with the image date under each.</p>
<div class="imgwrap" id="wrap"></div>
<div class="row">
<button class="yes big" id="b1"><kbd>1</kbd> burn scar at the ring</button>
<button class="no big" id="b0"><kbd>0</kbd> no new scar</button>
<button class="na big" id="b9"><kbd>9</kbd> cannot tell</button>
<span style="flex:1"></span>
<button id="prev"><kbd>&larr;</kbd> previous</button><button id="next">next <kbd>&rarr;</kbd></button><button id="todo">next unlabelled</button>
</div><p id="msg"></p></div></main>
<script>
const ITEMS = __ITEMS__;
const N = __N__, KEY = "__KEY__";
let L = {};
try { L = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { L = {}; }
let i = 0;
const $ = id => document.getElementById(id);
function save(){ try { localStorage.setItem(KEY, JSON.stringify(L)); } catch (e) {} }
function done(){ return ITEMS.filter(t => t.id in L).length; }
function nextTodo(from){ for (let s = 1; s <= N; s++){ const j = (from + s) % N; if (!(ITEMS[j].id in L)) return j; } return -1; }
function show(){
  const t = ITEMS[i];
  $("pos").textContent = "Point " + t.k + " of " + N;
  const v = L[t.id];
  $("state").textContent = v === undefined ? "not labelled" : v === "1" ? "labelled 1 (burn scar)" : v === "0" ? "labelled 0 (no new scar)" : "labelled 9 (cannot tell)";
  $("wrap").innerHTML = t.img ? '<img alt="Sentinel-2 frames around point ' + t.k + '" src="data:image/jpeg;base64,' + t.img + '">'
                              : '<div class="none">Fewer than two clear images (' + t.n + '). Label 9.</div>';
  const d = done(); $("count").textContent = d + " of " + N + " labelled"; $("fill").style.width = (100 * d / N) + "%";
}
function answer(v){
  L[ITEMS[i].id] = v; save();
  const j = nextTodo(i);
  if (j < 0){ $("msg").textContent = "All points labelled. Press Export CSV."; show(); return; }
  $("msg").textContent = ""; i = (i + 1 < N && !(ITEMS[i + 1].id in L)) ? i + 1 : j; show();
}
function exportCsv(){
  const miss = N - done();
  const lines = ["point_id,label,answer"].concat(ITEMS.map(t => t.id + "," + (L[t.id] === "1" || L[t.id] === "0" ? L[t.id] : "") + "," + (L[t.id] || "")));
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], {type: "text/csv"}));
  a.download = "A_labels_v3.csv"; document.body.appendChild(a); a.click(); a.remove();
  $("msg").textContent = miss ? "Exported, but " + miss + " points are not labelled yet (they go out blank)." : "Exported A_labels_v3.csv.";
}
function importCsv(file){
  file.text().then(txt => {
    let n = 0; const ids = new Set(ITEMS.map(t => t.id));
    const rows = txt.trim().split(/\r?\n/); const head = rows[0].split(",").map(h => h.trim()); const c = head.indexOf("answer");
    rows.slice(1).forEach(line => { const f = line.split(","); const v = (c >= 0 ? f[c] : f[1] || "").trim();
      if (ids.has(f[0]) && ["1", "0", "9"].includes(v)){ L[f[0]] = v; n++; } });
    save(); $("msg").textContent = "Imported " + n + " answers."; show();
  });
}
$("b1").onclick = () => answer("1"); $("b0").onclick = () => answer("0"); $("b9").onclick = () => answer("9");
$("prev").onclick = () => { i = (i - 1 + N) % N; show(); }; $("next").onclick = () => { i = (i + 1) % N; show(); };
$("todo").onclick = () => { const j = nextTodo(i); if (j >= 0){ i = j; show(); } };
$("exp").onclick = exportCsv; $("imp").onchange = e => { if (e.target.files[0]) importCsv(e.target.files[0]); };
document.addEventListener("keydown", e => {
  if (e.target.tagName === "INPUT") return;
  if (e.key === "1") answer("1"); else if (e.key === "0") answer("0"); else if (e.key === "9") answer("9");
  else if (e.key === "ArrowLeft") $("prev").click(); else if (e.key === "ArrowRight") $("next").click();
});
const j0 = nextTodo(N - 1); i = j0 < 0 ? 0 : j0; show();
</script></body></html>
'''
from PIL import Image, ImageDraw
SHEET = OUT_DIR / "A_labelling_v3.html"

def frames_grid(png, dates, per_row=6):
    im = Image.open(png).convert("RGB"); w, h = im.size; n = len(dates)
    if h >= w:                                                  # frames stacked vertically
        fh = h / n; fr = [im.crop((0, round(i * fh), w, round((i + 1) * fh))) for i in range(n)]
    else:                                                       # frames side by side
        fw = w / n; fr = [im.crop((round(i * fw), 0, round((i + 1) * fw), h)) for i in range(n)]
    fw_, fh_ = fr[0].size; cap = 18; rows_ = int(np.ceil(n / per_row))
    out = Image.new("RGB", (per_row * (fw_ + 6), rows_ * (fh_ + cap + 6)), "white")
    d = ImageDraw.Draw(out)
    for i, (f, day) in enumerate(zip(fr, dates)):
        x0, y0 = (i % per_row) * (fw_ + 6), (i // per_row) * (fh_ + cap + 6)
        out.paste(f.resize((fw_, fh_)), (x0, y0)); d.text((x0 + 4, y0 + fh_ + 3), day, fill="black")
    buf = io.BytesIO(); out.save(buf, "JPEG", quality=88)
    return base64.b64encode(buf.getvalue()).decode(), (fw_, fh_)

if PM is not None and TO_FILL.exists():
    LB = pd.read_csv(TO_FILL, keep_default_na=False)
    items, sizes = [], []
    for k, r in enumerate(LB.itertuples(), 1):
        png = FS_DIR / f"{r.point_id}.png"
        dates = r.dates.split() if r.dates else []
        if r.n_images >= 2 and png.exists():
            img, sz = frames_grid(png, dates); sizes.append(sz)
        else:
            img = ""
        items.append(dict(k=k, id=r.point_id, n=int(r.n_images), img=img))
    print(f"frame size (px): {pd.Series(sizes).value_counts().head(3).to_dict()}; points without a filmstrip: "
          f"{sum(1 for i in items if not i['img'])}")
    page = (LABEL_PAGE.replace("__ITEMS__", _json.dumps(items)).replace("__N__", str(len(items)))
            .replace("__KEY__", f"finn_sc_labels_v3_{len(items)}"))
    SHEET.write_text(page, encoding="utf-8")
    print(f"{SHEET.name}: {SHEET.stat().st_size / 1e6:.1f} MB. Download it from Drive, open it in Chrome, label, press "
          f"'Export CSV', and put the file in the Drive folder as {LABEL_FILE.name}; then run A4.")
""")

code(r"""
# A4. Estimates (after labelling)
if MOCK:
    LAB = mock_a3_labels(pd.read_csv(KEY_FILE))                   # defined in mock_inputs.py
elif LABEL_FILE.exists():
    LAB = pd.read_csv(LABEL_FILE)[["point_id", "label"]].merge(pd.read_csv(KEY_FILE), on="point_id", validate="1:1")
else:
    LAB = None
    print("no labels yet: Part A stops here")
if LAB is not None:
    LAB["label"] = pd.to_numeric(LAB.label, errors="coerce")
    assert LAB.label.dropna().isin([0, 1]).all(), "labels must be 1, 0 or blank"
    print(f"labels: {int((LAB.label == 1).sum())} burned, {int((LAB.label == 0).sum())} not burned, "
          f"{int(LAB.label.isna().sum())} blank, of {len(LAB)}")
    print("labelled points:", LAB.groupby("source").label.apply(lambda s: f"{s.notna().sum()} of {len(s)}").to_dict())
    L = LAB[LAB.label.isin([0, 1])].copy()
    LF = L[L.source == "FINN"].assign(yv=lambda d: d.AREA * d.label, xv=lambda d: d.AREA,
                                      miss=lambda d: d.AREA * d.label * (1 - d.mb_burned))
    def finn_share(d, by=None):
        out = {}
        for k, g in ([("all", d)] if by is None else d.groupby(by)):
            small = g.stratum.value_counts()[lambda c: c < 2].index
            if len(small):
                print(f"  {k}: strata with fewer than two labelled points left out: {list(small)}")
                g = g[~g.stratum.isin(small)]
            if g.empty:
                continue
            N = {h: N_REC[h] for h in g.stratum.unique()}
            R, _ = vm.stratified_ratio(g, "stratum", "yv", "xv", N)
            lo, hi, _ = vm.stratified_bootstrap(g, "stratum", lambda b: vm.stratified_ratio(
                b, "stratum", "yv", "xv", {h: N_REC[h] for h in b.stratum.unique()})[0], n_boot=N_BOOT, seed=SEED)
            out[k] = dict(estimate=R, lo95=lo, hi95=hi, points=len(g))
        return pd.DataFrame(out).T
    T_F = pd.concat([finn_share(LF), finn_share(LF, "lc")])
    print("share of the FINN area that burned inside the window (area-weighted):\n", T_F.round(3))
    # every labelled point enters both totals: a point judged unburned adds zero to the burned area and to the part of
    # it that MapBiomas did not map, so each stratum weighs by how often its points burned
    B = LF.assign(yv=lambda d: d.miss, xv=lambda d: d.AREA * d.label)
    T_O = finn_share(B) if (LF.label == 1).any() else None
    if T_O is not None:
        print("share of the burned FINN area that MapBiomas did not map that year:\n", T_O.round(3))
    MBY = pd.read_csv(inp("results/tables/mapbiomas_state.csv")).set_index("year").mb       # km2, weights only
    LM = L[L.source == "MapBiomas"].assign(stratum=lambda d: d.year.astype(str), one=1.0)
    NM_ = {str(y): int(MBY[y] * 1e6 / 900) for y in YEARS_A}                                # pixels, weights only
    ua = vm.stratified_ratio(LM, "stratum", "label", "one", NM_)[0]
    lo, hi, _ = vm.stratified_bootstrap(LM, "stratum", lambda b: vm.stratified_ratio(b, "stratum", "label", "one", NM_)[0],
                                        n_boot=N_BOOT, seed=SEED)
    T_M = pd.DataFrame({"estimate": [ua], "lo95": [lo], "hi95": [hi], "points": [len(LM)]}, index=["MapBiomas UA"])
    print("MapBiomas Fire C5.1 user's accuracy (share of mapped pixels that show a scar):\n", T_M.round(3))
    TAB_A = pd.concat([T_F.assign(quantity="share of FINN area burned"),
                       (T_O.assign(quantity="share of burned FINN area not mapped by MapBiomas") if T_O is not None else None),
                       T_M.assign(quantity="MapBiomas user's accuracy")])
    TAB_A.to_csv(OUT_DIR / "A_results_v3.csv")
    f, flo, fhi = T_F.loc["all", ["estimate", "lo95", "hi95"]]
    if f > 0:
        print(f"\nFINN area / burned area inside the FINN circles = {1 / f:.1f} (95% {1 / fhi:.1f}-"
              f"{(1 / flo) if flo > 0 else float('inf'):.1f})")
    if MOCK:
        print("mock truth:", MOCK_TRUTH_A)
""")

md(r"""
## Part C. Sentinel-2 burned area in 1 km cells over the fire season, against the FINN area

**Question.** Is the FINN area of the State larger than the land that burned? FINN derives its area from the nominal
footprint of each detection (0.14 km2 VIIRS, 1 km2 MODIS) and counts it again on each day a fire is detected
(Wiedinmyer et al. 2023). A comparison at the scale of single detections depends on where the fire lies inside the
footprint. A comparison of totals over cells does not, and it also covers repeated detections and fires that FINN missed.
The main comparison is the FINN area against the land that burned in the cells with FINN area and in the cells next to
them, where the scar of a detection placed near a cell edge can lie (a 1 km MODIS footprint spans up to four cells).
The burned land of the whole State is a secondary estimate: 90% of the cells have neither FINN nor MapBiomas burned
area, so a sample of a few dozen of them gives a wide interval.

**Units and population.** Square cells of 1 km in UTM zone 22S (EPSG:31982, edges at multiples of 1000 m) that lie
entirely inside the State (simplified municipal boundaries, gaps narrower than 100 m closed), in the fire season (June to
November) of `YEARS_C`. FINN area of a cell-season: sum of the AREA of the MODIS+VIIRS records whose coordinates fall in
the cell and whose date falls in the season (census). MapBiomas Fire Collection 5.1: share of the cell's 30 m pixels
whose month of burning falls in the season (census, Earth Engine export).

**Strata (per year).** S1: FINN area > 0 and MapBiomas burned area > 0; S2: FINN area > 0 and no MapBiomas; S3a:
MapBiomas only, next to a cell with FINN area (one of its 8 neighbours); S3b: MapBiomas only, the rest; S4a: neither,
next to a cell with FINN area; S4b: neither, within `NEAR_CELLS` cells of S1-S3 and not in S4a; S5g: neither, farther,
2 km cell of the recurrence frame dominated by grassland or pasture (MapBiomas Collection 10, 2019); S5o: the rest.
The split of S3 and S4 by adjacency to FINN cells was decided on 13 Dec 2026 from the stratum sizes, before any cell was
drawn. `N_C` cells are drawn at random
without replacement in each stratum (seed `SEED_C`) and put in random order. C3 prints the number of cells per
stratum (N_h); `N_C` is set from these sizes before C3b draws the sample, so the allocation never depends on labels.

**Reference.** For each sampled cell, one Sentinel-2 L2A mosaic per day (Harmonized collection) from 1 May to 14
December, kept when the Cloud Score+ cs_cdf averaged over the cell is at least `CS_THR_C` (Pasquarella et al. 2023);
when more than `MAX_FRAMES_C` days are clear, evenly spaced days are shown. Each frame covers the cell and a 200 m
margin in UTM (false colour B12-B8A-B4), with the cell outline (white) and 25 systematic points (5 x 5, 200 m apart,
yellow rings). Frames outside June-November are reference only.

**Rule (fixed before labelling).** A point is 1 (burned in the season) if, in a frame dated 1 June to 30 November, it
lies inside a dark (black to dark brown) or red-brown patch with a sharp edge that was absent at the point in an earlier
clear frame. 0: nothing new at the point in the season (unchanged; gradual browning without an edge; a field that turns
tan or light brown, as after harvest or tillage; a scar already present in May that does not newly appear). 9: the point
cannot be judged (cloud, shadow, smoke or haze over the point in the deciding frames; a dark change confined to a
rectangular field without a black phase). The page shows a running number only (no cell id, stratum, FINN or MapBiomas
value). A second interpreter labels the same pages blind (`C_labels_<year>_B.csv`); the estimates use the first
interpreter's labels, or the adjudicated file `C_labels_<year>_adj.csv` when it exists (points where the two disagree,
reviewed against this rule), and C6 reports the agreement.

**Estimates.** Burned fraction of a cell = points labelled 1 / points labelled 0 or 1 (cells with fewer than
`MIN_POINTS_C` labelled points are missing). Burned area of the population: stratified estimator of a total (Cochran
1977, ch. 5), the sum over strata of N_h times the mean burned area of the sampled cells, for the main group (cells
with FINN area and the cells next to them: S1, S2, S3a, S4a), for the cells with FINN area alone (S1-S2), for the other
cells near fires (S3b, S4b), for the far cells (S5g, S5o) and for all cells. Intervals: 95% percentiles of 1,000 bootstrap
replicates of cells within strata. FINN area / Sentinel-2 burned area, by year and for the years together. For a stratum
whose sampled cells show no burned point, the bootstrap interval is zero, so the notebook also gives the exact 95%
interval (Clopper and Pearson 1934) of the share of its cells with any burned point. MapBiomas at the points: share of
the burned land not mapped in the season (omission) and share of the mapped points that did not burn (commission),
combined ratio estimators over year x stratum. Sensitivity: cells whose longest gap between clear days in the season is
at most `MAX_GAP_C` days.

**What it can and cannot show.** It estimates the land that burned in the season, from visual interpretation of 10-20 m
images at systematic points, and compares it with the FINN area of the same cells and months, without depending on
where a fire lies inside a detection footprint. Scars that appear and fade between two clear images, or leave no visible
mark, are missed, so the burned area is a lower estimate where clear images are sparse. The far strata hold most cells
and few fires, so their small samples set the upper end of the interval of the total. There, one burned point weighs
N_h / (25 n_h) km2 of the total, so a false 1 in a far cell matters most; the second interpreter and the adjudication
look at these points first.

References: Cochran (1977), Sampling Techniques, 3rd ed.; Clopper and Pearson (1934), Biometrika 26, 404-413,
doi:10.2307/2331986; Cohen (1960), Educ. Psychol. Meas. 20, 37-46; Pasquarella et al. (2023), CVPR Workshops,
doi:10.1109/CVPRW59228.2023.00206; Wiedinmyer et al. (2023), Geosci. Model Dev. 16, 3873-3891.
""")

code(r"""
# C1. 1 km cells inside the State (UTM 22S) and FINN area of each cell in the season (records placed by their coordinates)
import shapely
to_utm = Transformer.from_crs(4326, 31982, always_xy=True); to_geo = Transformer.from_crs(31982, 4326, always_xy=True)
if MOCK:                                                     # the synthetic frame of mock_inputs.py
    SC_C = shapely.box(GRID.ix.min() * 2000, GRID.iy.min() * 2000, (GRID.ix.max() + 1) * 2000, (GRID.iy.max() + 1) * 2000)
else:
    SC_C = gpd.GeoSeries([SC_UNION], crs=4326).to_crs(31982).iloc[0].buffer(50).buffer(-50)   # closes gaps < 100 m
shapely.prepare(SC_C)
_b = SC_C.bounds
_gx, _gy = np.meshgrid(np.arange(int(_b[0] // CELL_M), int(_b[2] // CELL_M) + 1),
                       np.arange(int(_b[1] // CELL_M), int(_b[3] // CELL_M) + 1))
_gx, _gy = _gx.ravel(), _gy.ravel()
_in = shapely.contains(SC_C, shapely.box(_gx * CELL_M, _gy * CELL_M, (_gx + 1) * CELL_M, (_gy + 1) * CELL_M))
CELLS = pd.DataFrame({"ix": _gx[_in], "iy": _gy[_in]})
CELLS["ix2"], CELLS["iy2"] = CELLS.ix // 2, CELLS.iy // 2       # the 2 km cell of the recurrence frame
CELLS = CELLS.merge(GRID[["ix", "iy", "dominant"]].rename(columns={"ix": "ix2", "iy": "iy2"}), on=["ix2", "iy2"],
                    how="left").fillna({"dominant": "other"})
RC = REC[REC.year.isin(YEARS_C) & REC.date.dt.month.between(*SEASON_C)].copy()
RC["x"], RC["y"] = to_utm.transform(RC.LONGI.to_numpy(float), RC.LATI.to_numpy(float))
RC["ix"], RC["iy"] = np.floor(RC.x / CELL_M).astype(int), np.floor(RC.y / CELL_M).astype(int)
FC = RC.groupby(["year", "ix", "iy"]).AREA.sum().div(1e6).rename("finn_km2").reset_index()
_inner = FC.merge(CELLS[["ix", "iy"]], on=["ix", "iy"])
print(f"{len(CELLS):,} cells of 1 km entirely inside the State ({len(CELLS) * CELL_M ** 2 / SC_C.area:.1%} of its area)")
for y in YEARS_C:
    print(f"  {y}: FINN area June-November {FC[FC.year == y].finn_km2.sum():,.1f} km2, of which "
          f"{_inner[_inner.year == y].finn_km2.sum() / FC[FC.year == y].finn_km2.sum():.1%} in these cells; "
          f"{(_inner.year == y).sum():,} cells with FINN area")
""")

code(r"""
# C2. Earth Engine: MapBiomas Fire C5.1 burned fraction of each 1 km cell in the season, one export task per year
# (C_mb_cells_<year>.csv, cells with burned area only; the geometry is the centre of the 1 km cell). Rerun after the tasks.
import glob
def band_of(names, year):
    hits = [b for b in names if b.endswith("_" + str(year))]
    assert len(hits) == 1, (year, hits)
    return hits[0]
MBC = {}
if MOCK:
    MBC = mock_c_mb(CELLS, FC, YEARS_C)                       # mock_inputs.py
else:
    import ee
    try:
        ee.Initialize(project=PROJECT)
    except Exception:
        ee.Authenticate(); ee.Initialize(project=PROJECT)
    mon51 = ee.Image(MONTH51); NMo = mon51.bandNames().getInfo()
    P1K = ee.Projection("EPSG:31982", [CELL_M, 0, 0, 0, -CELL_M, 0])
    sc_geom_c = ee.Geometry(SC_UNION.simplify(0.005).__geo_interface__)
    for y in YEARS_C:
        f = OUT_DIR / f"C_mb_cells_{y}.csv"
        if f.exists():
            g = pd.read_csv(f)
            xy = np.array([json.loads(s)["coordinates"] for s in g[".geo"]])
            g["x"], g["y"] = to_utm.transform(xy[:, 0], xy[:, 1])            # centre of the 1 km cell
            MBC[y] = g[["x", "y", "mb_frac"]]; continue
        m = mon51.select(band_of(NMo, y)).unmask(0)
        b = m.gte(SEASON_C[0]).And(m.lte(SEASON_C[1])).rename("b")
        frac = b.reduceResolution(reducer=ee.Reducer.mean(), maxPixels=4096).reproject(P1K).rename("mb_frac")
        tab = (frac.sample(region=sc_geom_c, projection=P1K, tileScale=16, geometries=True)
               .filter(ee.Filter.gt("mb_frac", 0)))
        task = ee.batch.Export.table.toDrive(collection=tab, description=f"C_mb_cells_{y}", folder=DRIVE_FOLDER,
                                             fileFormat="CSV", selectors=["mb_frac", ".geo"])
        task.start(); print("started", f"C_mb_cells_{y}")
    if len(MBC) < len(YEARS_C):
        print("Wait for the C_mb_cells tasks (Earth Engine Tasks tab), then run C2 again.")
for y, M in MBC.items():
    _off = ((M.x % CELL_M) - CELL_M / 2).abs().max(), ((M.y % CELL_M) - CELL_M / 2).abs().max()
    assert max(_off) < 5, f"{y}: exported points are not at the centres of the 1 km cells ({_off} m)"
    print(f"  {y}: MapBiomas C5.1 burned area June-November {M.mb_frac.sum() * CELL_M ** 2 / 1e6:,.1f} km2 in {len(M):,} cells")
""")

code(r"""
# C3. Stratum of every cell (per year): cells in C_strata_v2_<year>.csv.gz, population table in C_population_v2.csv
# (v2: S3 and S4 split by adjacency to cells with FINN area; the v1 files of the first run are left as they are).
# Prints N, FINN and MapBiomas area per stratum and the weight of one burned point with N_C; check them before C3b.
KEY_C, POP_C = OUT_DIR / "C_cells_key_v2.csv", OUT_DIR / "C_population_v2.csv"
STRATA_C = {y: OUT_DIR / f"C_strata_v2_{y}.csv.gz" for y in YEARS_C}
if len(MBC) == len(YEARS_C) and not (POP_C.exists() and all(f.exists() for f in STRATA_C.values())):
    pops = []
    for y in YEARS_C:
        M = MBC[y].assign(ix=lambda d: np.floor(d.x / CELL_M).astype(int), iy=lambda d: np.floor(d.y / CELL_M).astype(int))
        P = (CELLS.merge(FC[FC.year == y][["ix", "iy", "finn_km2"]], on=["ix", "iy"], how="left")
                  .merge(M.groupby(["ix", "iy"]).mb_frac.sum().reset_index(), on=["ix", "iy"], how="left")
                  .fillna({"finn_km2": 0.0, "mb_frac": 0.0}))
        P["year"], P["mb_km2"] = y, P.mb_frac * CELL_M ** 2 / 1e6
        ix_, iy_ = P.ix.to_numpy(), P.iy.to_numpy()
        F_, M_ = (P.finn_km2 > 0).to_numpy(), (P.mb_km2 > 0).to_numpy()
        fire = F_ | M_
        nextF = vm.chebyshev_dilate(F_, ix_, iy_, 1) & ~F_         # one of the 8 neighbours has FINN area
        near = vm.chebyshev_dilate(fire, ix_, iy_, NEAR_CELLS) & ~fire
        P["stratum"] = np.select([F_ & M_, F_, M_ & nextF, M_, nextF, near, P.dominant.isin(["grassland", "pasture"])],
                                 ["S1", "S2", "S3a", "S3b", "S4a", "S4b", "S5g"], "S5o")
        P[["year", "ix", "iy", "dominant", "finn_km2", "mb_km2", "stratum"]].to_csv(STRATA_C[y], index=False)
        pops.append(P.groupby("stratum").agg(N=("ix", "size"), finn_km2=("finn_km2", "sum"), mb_km2=("mb_km2", "sum"))
                     .reset_index().assign(year=y))
    pd.concat(pops)[["year", "stratum", "N", "finn_km2", "mb_km2"]].to_csv(POP_C, index=False)
if POP_C.exists():
    POPC = pd.read_csv(POP_C)
    for v, t in (("N", "cells (N)"), ("finn_km2", "FINN area (km2)"), ("mb_km2", "MapBiomas C5.1 area (km2)")):
        print(f"{t} by stratum:\n", POPC.pivot(index="stratum", columns="year", values=v).round(1).to_string())
    assert set(POPC.stratum) <= set(N_C), f"N_C has no entry for {set(POPC.stratum) - set(N_C)}"
    W_ = POPC.assign(n=POPC.stratum.map(N_C), km2_per_burned_point=lambda d: d.N / (GRID_N ** 2 * d.n))
    print(f"cells to draw per year: {sum(N_C.values())}; weight of one burned point in the total (km2) with N_C:\n",
          W_.pivot(index="stratum", columns="year", values="km2_per_burned_point").round(1).to_string())
    if (OUT_DIR / "C_population.csv").exists():                 # first run (v1 strata): S3 = S3a + S3b, S4 = S4a + S4b
        g2 = lambda d: d.assign(h=d.stratum.str[:2]).groupby(["year", "h"]).N.sum()     # S1, S2, S3, S4, S5
        same = g2(pd.read_csv(OUT_DIR / "C_population.csv")).equals(g2(POPC))
        print("v1 strata recovered by v2 (S3 = S3a + S3b, S4 = S4a + S4b, same S1, S2, S5):", same)
""")

code(r"""
# C3b. Random sample of N_C[stratum] cells per stratum and year, in random order (k), drawn once and written to
# C_cells_key_v2.csv (kept out of the pages) with the design in C_design_v2.json. Set N_C before running this cell.
import json as _js
if MOCK and POP_C.exists():
    for y in YEARS_C:
        mock_c_truth(pd.read_csv(STRATA_C[y]), y)
if POP_C.exists() and not KEY_C.exists():
    rs = np.random.default_rng(SEED_C)
    keys = []
    for y in YEARS_C:
        P = pd.read_csv(STRATA_C[y])
        s = pd.concat([g.sample(min(N_C[h], len(g)), random_state=int(rs.integers(1e9))) for h, g in P.groupby("stratum")])
        s = s.sample(frac=1, random_state=int(rs.integers(1e9))).reset_index(drop=True)          # random order (blind)
        s["k"] = np.arange(1, len(s) + 1)
        keys.append(s)
    KC = pd.concat(keys, ignore_index=True)
    KC["cid"] = KC.year.astype(str) + "_" + KC.ix.astype(str) + "_" + KC.iy.astype(str)
    KC[["year", "k", "cid", "ix", "iy", "stratum", "dominant", "finn_km2", "mb_km2"]].to_csv(KEY_C, index=False)
    (OUT_DIR / "C_design_v2.json").write_text(_js.dumps(dict(N_C=N_C, SEED_C=SEED_C, YEARS_C=YEARS_C, SEASON_C=SEASON_C,
        CELL_M=CELL_M, GRID_N=GRID_N, NEAR_CELLS=NEAR_CELLS, CS_THR_C=CS_THR_C, drawn=str(dt.datetime.now())), indent=1))
if KEY_C.exists():
    KC = pd.read_csv(KEY_C)
    print("sampled cells:\n", KC.groupby(["stratum", "year"]).size().unstack().to_string())
    used = _js.loads((OUT_DIR / "C_design_v2.json").read_text())["N_C"]
    if used != N_C:
        print(f"NOTE: the sample was drawn with N_C = {used}; the N_C of the parameters ({N_C}) is not used.")
""")

code(r"""
# C4. Daily Sentinel-2 mosaics of the sampled cells (clear when Cloud Score+ over the cell >= CS_THR_C), drawn in UTM over
# the cell and a 200 m margin with the cell outline (white) and its 25 points (yellow rings), saved as PNG right away
# (C_filmstrips/<cid>_<part>.png, FRAMES_PER_PNG frames each; thumbnail URLs expire within hours). MapBiomas month of
# burning at the 25 points of every sampled cell (C_points_mb.csv). Saves its progress; rerun to finish or to remake
# missing PNGs. A cell whose clear days exceed the Earth Engine memory limit is redone month by month; a cell that still
# fails is listed and left for the next run.
import io, time
FS_C, DATES_C, PTS_C = OUT_DIR / "C_filmstrips", OUT_DIR / "C_cells_dates.csv", OUT_DIR / "C_points_mb.csv"

def c_parts(cid, n):
    return [f"{cid}_{q}.png" for q in range(int(np.ceil(n / FRAMES_PER_PNG)))] if n >= 2 else []

if KEY_C.exists():
    FS_C.mkdir(exist_ok=True)
    _rows = []
    for r in KC.itertuples():
        j, x, y_ = vm.grid_points(r.ix, r.iy, CELL_M, GRID_N)
        lo, la = to_geo.transform(x, y_)
        _rows += [dict(year=r.year, k=r.k, cid=r.cid, j=int(a), x=float(b), y=float(c), lon=float(d), lat=float(e))
                  for a, b, c, d, e in zip(j, x, y_, lo, la)]
    PTS = pd.DataFrame(_rows)
    if MOCK:
        if not DATES_C.exists():
            mock_c_filmstrips(KC, FS_C, DATES_C, PTS, PTS_C)
    else:
        S2C = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        CSPC = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
        UTM = "EPSG:31982"

        def c_sequence(r):
            # all clear days of the cell, the days shown (thinned to MAX_FRAMES_C) and one thumbnail URL per part
            x0, y0 = float(r.ix * CELL_M), float(r.iy * CELL_M)          # Python floats: numpy ints do not serialize
            cell = ee.Geometry.Rectangle([x0, y0, x0 + CELL_M, y0 + CELL_M], UTM, False)
            reg = ee.Geometry.Rectangle([x0 - MARGIN_M, y0 - MARGIN_M, x0 + CELL_M + MARGIN_M, y0 + CELL_M + MARGIN_M], UTM, False)
            start, end = f"{r.year}-{IMG_C[0]}", f"{r.year}-{IMG_C[1]}"
            col = (S2C.filterBounds(cell).filterDate(start, end)
                   .linkCollection(CSPC, ["cs_cdf"]).map(lambda im: im.set("day", im.date().format("YYYY-MM-dd"))))

            def clear_days(a, b):
                # days (UTC) from a to b whose mosaic has a mean Cloud Score+ cs_cdf over the cell >= CS_THR_C
                c2 = col.filterDate(a, b)
                def score(d):
                    m = c2.filter(ee.Filter.eq("day", d)).mosaic().select("cs_cdf")
                    return ee.Feature(None, {"day": d, "cs_cell": m.reduceRegion(reducer=ee.Reducer.mean(), geometry=cell,
                                                                                 scale=20, tileScale=4).get("cs_cdf")})
                fc = ee.FeatureCollection(c2.aggregate_array("day").distinct().map(score))
                return fc.filter(ee.Filter.gte("cs_cell", CS_THR_C)).aggregate_array("day").getInfo()

            try:
                clear = clear_days(start, end)
            except ee.EEException as e:                      # e.g. "User memory limit exceeded": same days, month by month
                print(f"  {r.cid}: {str(e)[:80]}; clear days computed month by month", flush=True)
                cuts = [start] + [d.strftime("%Y-%m-%d") for d in pd.date_range(start, end, freq="MS")
                                  if d.strftime("%Y-%m-%d") > start] + [end]
                clear = [d for a, b in zip(cuts[:-1], cuts[1:]) for d in clear_days(a, b)]
            clear = sorted(set(clear))
            days = clear
            if len(days) > MAX_FRAMES_C:
                days = [days[i] for i in sorted(set(np.round(np.linspace(0, len(days) - 1, MAX_FRAMES_C)).astype(int)))]
            if len(days) < 2:
                return clear, days, []
            _, gx, gy = vm.grid_points(r.ix, r.iy, CELL_M, GRID_N)
            pts = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([float(a), float(b)], UTM).buffer(RING_M))
                                        for a, b in zip(gx, gy)])
            frame = ee.Image().byte().paint(ee.FeatureCollection([ee.Feature(cell)]), 1, 1).visualize(palette=["ffffff"])
            rings = ee.Image().byte().paint(pts, 1, 1).visualize(palette=["ffff00"])
            urls = []
            def frame_of(d):                                  # the daily mosaic shown, built only for the days chosen
                return (col.filter(ee.Filter.eq("day", d)).mosaic()
                        .visualize(bands=["B12", "B8A", "B4"], min=0, max=4000).blend(frame).blend(rings)
                        .set("system:time_start", ee.Date(d).millis()))
            for a in range(0, len(days), FRAMES_PER_PNG):
                part = ee.ImageCollection([frame_of(d) for d in days[a:a + FRAMES_PER_PNG]]).sort("system:time_start")
                urls.append(part.getFilmstripThumbURL({"region": reg, "dimensions": PX_C, "crs": UTM, "format": "png"}))
            return clear, days, urls

        def save_png_c(url, path):
            import requests
            for t in range(4):
                try:
                    resp = requests.get(url, timeout=300)
                    if resp.status_code == 200 and resp.content[:4] == b"\x89PNG":
                        path.write_bytes(resp.content); return True
                except Exception:
                    pass
                time.sleep(5 * (t + 1))
            return False

        old = pd.read_csv(DATES_C, keep_default_na=False).to_dict("records") if DATES_C.exists() else []
        rec = {d["cid"]: d for d in old}
        checked, failed = False, []
        for r in KC.itertuples():
            if r.cid in rec and all((FS_C / p).exists() for p in str(rec[r.cid]["parts"]).split()):
                continue
            try:
                clear, days, urls = c_sequence(r)
            except Exception as e:                           # left for the next run of C4; the loop goes on
                failed.append(r.cid); print(f"{r.cid}: not done in this run ({type(e).__name__}: {str(e)[:100]})", flush=True)
                continue
            parts = c_parts(r.cid, len(days))
            ok = [save_png_c(u, FS_C / p) for u, p in zip(urls, parts)]
            if ok and ok[0] and not checked:                # the frames must be square (UTM region drawn as asked)
                from PIL import Image
                w, h = Image.open(FS_C / parts[0]).size; n0 = min(FRAMES_PER_PNG, len(days))
                fw, fh = (w, h / n0) if h >= w else (w / n0, h)
                print(f"frame size {fw:.0f} x {fh:.0f} px" + ("" if abs(fw - fh) <= 2 else
                      "  WARNING: frames are not square, so the page marks will not sit on the yellow rings"))
                checked = True
            rec[r.cid] = dict(cid=r.cid, n_clear=len(clear), n_images=len(days), clear_dates=" ".join(clear),
                              dates=" ".join(days), parts=" ".join(parts))
            pd.DataFrame(list(rec.values())).to_csv(DATES_C, index=False)
            print(r.cid, len(clear), "clear days,", len(days), "shown,", sum(ok), "of", len(parts), "PNG", flush=True)
        if failed:
            print(f"{len(failed)} cells not done in this run: {failed}. Run C4 again (done cells are kept).")
        if not PTS_C.exists():
            mon51 = ee.Image(MONTH51); NMo = mon51.bandNames().getInfo(); out = []
            for y, g in PTS.groupby("year"):
                for a in range(0, len(g), 500):                # 500 points per request
                    fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([r.lon, r.lat]), {"cid": r.cid, "j": int(r.j)})
                                               for r in g.iloc[a:a + 500].itertuples()])
                    res = (mon51.select(band_of(NMo, int(y))).unmask(0).rename("mb_month")
                           .sampleRegions(collection=fc, properties=["cid", "j"], scale=30).getInfo())
                    out += [f["properties"] for f in res["features"]]
            PM_ = PTS.merge(pd.DataFrame(out), on=["cid", "j"], how="left", validate="1:1")
            PM_["mb_month"] = PM_.mb_month.fillna(0).astype(int)
            PM_.to_csv(PTS_C, index=False)
    DC = pd.read_csv(DATES_C, keep_default_na=False)
    DC["gap"] = [vm.max_gap_days(str(d).split(), f"{c[:4]}-06-01", f"{c[:4]}-11-30") for c, d in zip(DC.cid, DC.clear_dates)]
    print(f"{len(DC)} of {len(KC)} cells done; clear days per cell: median {DC.n_clear.median():.0f} "
          f"({DC.n_clear.min()}-{DC.n_clear.max()}); longest gap June-November: median {DC.gap.median():.0f} days, "
          f"{(DC.gap <= MAX_GAP_C).mean():.0%} of cells <= {MAX_GAP_C} days; cells with fewer than 2 clear days: "
          f"{(DC.n_images < 2).sum()}; cells thinned to {MAX_FRAMES_C} days: {(DC.n_clear > DC.n_images).sum()}")
""")

code(r'''
# C4b. Labelling pages, one per year (C_labelling_<year>.html, self-contained). Each cell shows its frames in time order;
# click a yellow ring (a point) to cycle 0 (no new scar) -> 1 (burned in the season) -> 9 (cannot tell) -> 0.
# Keys: Enter = done; 0 = every point 0 and done; 9 = every point 9 and done; arrows = previous / next; m = hide marks;
# z = larger frames. Export C_labels_<year>.csv (year, k, point, answer) into the Drive folder; the page can import it again.
import base64, json as _json
from PIL import Image
PAGE_C = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FINN SC cells __YEAR__</title>
<style>
:root{--ink:#1d1d1f;--muted:#5f6368;--line:#d9d9de;--bg:#f6f6f4;--card:#fff;--accent:#1a5fb4}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{position:sticky;top:0;background:var(--card);border-bottom:1px solid var(--line);padding:10px 16px;z-index:3}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}h1{font-size:16px;margin:0 12px 0 0}
.bar{flex:1;min-width:160px;height:8px;background:#e8e8ec;border-radius:4px;overflow:hidden}.bar>i{display:block;height:100%;background:var(--accent);width:0}
main{max-width:1600px;margin:0 auto;padding:16px}.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}
#pos{font-size:20px;font-weight:600}#state{font-weight:600}
.frames{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px;margin:12px 0}
.frames.big{grid-template-columns:repeat(auto-fill,minmax(500px,1fr))}
.fr{position:relative;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#000}
.fr img{display:block;width:100%;height:auto;image-rendering:pixelated}.fr svg{position:absolute;left:0;top:0;width:100%;aspect-ratio:1/1}
.cap{font-size:13px;padding:3px 6px;background:#fff}.out .cap{background:#e8e8ec;color:var(--muted)}
circle.p{fill:transparent;stroke:transparent;stroke-width:.6;cursor:pointer;pointer-events:all}circle.p:hover{stroke:#fff}
circle.p.b{stroke:#ff3b30;stroke-width:1.1}circle.p.n{stroke:#c0c4c8;stroke-width:.9;stroke-dasharray:1.2 .8}
.nomarks circle.p.b,.nomarks circle.p.n{stroke:transparent}
button{font:inherit;border:1px solid var(--line);background:#fff;border-radius:8px;padding:9px 14px;cursor:pointer}
button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}.main{background:var(--accent);color:#fff;border-color:var(--accent)}
.hint{color:var(--muted);font-size:13px}#msg{color:var(--accent);font-weight:600;min-height:1.4em}
.sw{display:inline-block;width:12px;height:12px;border-radius:50%;border:2px solid;vertical-align:-1px;margin-right:4px}
kbd{border:1px solid var(--line);border-bottom-width:2px;border-radius:4px;padding:0 5px;font-size:12px;background:#fafafa;color:var(--ink)}
</style></head><body>
<header><div class="row"><h1>FINN SC, Sentinel-2 cells __YEAR__</h1><div class="bar"><i id="fill"></i></div><span id="count"></span>
<button id="exp">Export CSV</button><label class="hint"><input type="file" id="imp" accept=".csv"> import CSV</label></div></header>
<main><div class="card">
<div class="row"><span id="pos"></span><span id="state"></span><span class="hint" id="sum"></span></div>
<p class="hint">Each frame shows the 1 km cell (white outline) and its 25 points (yellow rings), in time order. Click a ring once for <span class="sw" style="border-color:#ff3b30"></span>1: the point lies inside a dark (black to dark brown) or red-brown patch with a sharp edge that appears in a frame dated 1 June to 30 November and was not at the point in an earlier frame. Click again for <span class="sw" style="border-color:#c0c4c8;border-style:dashed"></span>9: the point cannot be judged (cloud, shadow, smoke over it in the deciding frames; a dark change only inside a rectangular field without a black phase). Click again to return to 0: nothing new at the point (unchanged, gradual browning, harvest or tillage, a scar already there in May). Grey captions: outside the season, reference only.</p>
<div class="row"><button class="main" id="done"><kbd>Enter</kbd> done</button><button id="all0"><kbd>0</kbd> no new scar anywhere, done</button>
<button id="all9"><kbd>9</kbd> cannot tell anywhere, done</button><button id="marks"><kbd>m</kbd> hide marks</button><button id="zoom"><kbd>z</kbd> larger frames</button>
<span style="flex:1"></span><button id="prev"><kbd>&larr;</kbd> previous</button><button id="next">next <kbd>&rarr;</kbd></button><button id="todo">next not done</button></div>
<div class="frames" id="wrap"></div><p id="msg"></p></div></main>
<script>
const ITEMS = __ITEMS__, YEAR = __YEAR__, N = ITEMS.length, KEY = "__KEY__", G = __G__, M = __M__, C = __C__, RR = __R__;
let S = {}; try { S = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { S = {}; }
let i = 0; const $ = id => document.getElementById(id);
function save(){ try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
function st(k){ if (!S[k]) S[k] = {p: Array(G * G).fill(0), done: false}; return S[k]; }
function ndone(){ return ITEMS.filter(t => S[t.k] && S[t.k].done).length; }
function nextTodo(from){ for (let s = 1; s <= N; s++){ const j = (from + s) % N; if (!(S[ITEMS[j].k] && S[ITEMS[j].k].done)) return j; } return -1; }
function pos(j){ const col = j % G, row = Math.floor(j / G), W = C + 2 * M, s = C / G;
  return [100 * (M + (col + .5) * s) / W, 100 * (M + (row + .5) * s) / W]; }
const OVER = (() => { let h = ""; const r = 100 * 2.2 * RR / (C + 2 * M);
  for (let j = 0; j < G * G; j++){ const [x, y] = pos(j); h += '<circle class="p" data-j="' + j + '" cx="' + x.toFixed(3) + '" cy="' + y.toFixed(3) + '" r="' + r.toFixed(3) + '"><title>point ' + (j + 1) + '</title></circle>'; }
  return '<svg viewBox="0 0 100 100" preserveAspectRatio="none">' + h + '</svg>'; })();
function paint(){ const s = st(ITEMS[i].k); document.querySelectorAll("circle.p").forEach(c => { const v = s.p[+c.dataset.j];
  c.classList.toggle("b", v === 1); c.classList.toggle("n", v === 9); });
  const b = s.p.filter(v => v === 1).length, n9 = s.p.filter(v => v === 9).length;
  $("sum").textContent = b + " burned, " + n9 + " cannot tell, " + (G * G - b - n9) + " no new scar";
  $("state").textContent = s.done ? "done" : "not done"; }
function show(){ const t = ITEMS[i]; $("pos").textContent = "Cell " + t.k + " of " + N + " (" + t.f.length + " frames)";
  $("wrap").innerHTML = t.f.length > 1 ? t.f.map(f => '<div class="fr' + (f.s ? '' : ' out') + '"><img alt="Sentinel-2, ' + f.d + '" src="data:image/jpeg;base64,' + f.i + '">' + OVER + '<div class="cap">' + f.d + (f.s ? '' : ' (reference)') + '</div></div>').join("")
    : '<p class="hint">Fewer than two clear images: press 9 (cannot tell anywhere).</p>';
  document.querySelectorAll("circle.p").forEach(c => c.onclick = () => { const s = st(t.k), j = +c.dataset.j;
    s.p[j] = s.p[j] === 0 ? 1 : s.p[j] === 1 ? 9 : 0; s.done = false; save(); paint(); });
  const d = ndone(); $("count").textContent = d + " of " + N + " done"; $("fill").style.width = (100 * d / N) + "%"; paint(); window.scrollTo(0, 0); }
function finish(){ const s = st(ITEMS[i].k); s.done = true; save(); const j = nextTodo(i);
  if (j < 0){ $("msg").textContent = "All cells done. Press Export CSV."; show(); return; } $("msg").textContent = ""; i = j; show(); }
function fill(v){ st(ITEMS[i].k).p = Array(G * G).fill(v); finish(); }
function exportCsv(){ const lines = ["year,k,point,answer"]; let miss = 0;
  ITEMS.forEach(t => { const s = S[t.k]; if (!(s && s.done)){ miss++; return; } s.p.forEach((v, j) => lines.push(YEAR + "," + t.k + "," + (j + 1) + "," + v)); });
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], {type: "text/csv"}));
  a.download = "C_labels_" + YEAR + ".csv"; document.body.appendChild(a); a.click(); a.remove();
  $("msg").textContent = miss ? "Exported; " + miss + " cells are not done yet and were left out." : "Exported C_labels_" + YEAR + ".csv."; }
function importCsv(file){ file.text().then(txt => { const rows = txt.trim().split(/\r?\n/).slice(1); const ks = new Set(ITEMS.map(t => String(t.k))); let n = 0;
  rows.forEach(line => { const f = line.split(","); if (f[0] !== String(YEAR) || !ks.has(f[1])) return; const v = +f[3], j = +f[2] - 1;
    if ([0, 1, 9].includes(v) && j >= 0 && j < G * G){ const s = st(+f[1]); s.p[j] = v; s.done = true; n++; } }); save(); $("msg").textContent = "Imported " + n + " answers."; show(); }); }
$("done").onclick = finish; $("all0").onclick = () => fill(0); $("all9").onclick = () => fill(9);
$("marks").onclick = () => document.body.classList.toggle("nomarks"); $("zoom").onclick = () => $("wrap").classList.toggle("big");
$("prev").onclick = () => { i = (i - 1 + N) % N; show(); }; $("next").onclick = () => { i = (i + 1) % N; show(); };
$("todo").onclick = () => { const j = nextTodo(i); if (j >= 0){ i = j; show(); } };
$("exp").onclick = exportCsv; $("imp").onchange = e => { if (e.target.files[0]) importCsv(e.target.files[0]); };
document.addEventListener("keydown", e => { if (e.target.tagName === "INPUT") return;
  if (e.key === "Enter") finish(); else if (e.key === "0") fill(0); else if (e.key === "9") fill(9);
  else if (e.key === "m") $("marks").click(); else if (e.key === "z") $("zoom").click();
  else if (e.key === "ArrowLeft") $("prev").click(); else if (e.key === "ArrowRight") $("next").click(); });
const j0 = nextTodo(N - 1); i = j0 < 0 ? 0 : j0; show();
</script></body></html>
"""

def c_frames(cid, n_shown, dates):
    # cuts each PNG of the cell into its frames (stacked or side by side), in the order of the dates
    fr = []
    for q, p in enumerate(c_parts(cid, n_shown)):
        sub = dates[q * FRAMES_PER_PNG:(q + 1) * FRAMES_PER_PNG]
        if not (FS_C / p).exists():
            print(f"  {cid}: {p} is missing; rerun C4"); continue
        im = Image.open(FS_C / p).convert("RGB"); w, h = im.size; n = len(sub)
        boxes = ([(0, round(a * h / n), w, round((a + 1) * h / n)) for a in range(n)] if h >= w else
                 [(round(a * w / n), 0, round((a + 1) * w / n), h) for a in range(n)])
        for bx, d in zip(boxes, sub):
            buf = io.BytesIO(); im.crop(bx).save(buf, "JPEG", quality=85)
            fr.append(dict(d=d, i=base64.b64encode(buf.getvalue()).decode(), s=bool(SEASON_C[0] <= int(d[5:7]) <= SEASON_C[1])))
    return fr

if KEY_C.exists() and DATES_C.exists():
    DCI = pd.read_csv(DATES_C, keep_default_na=False).set_index("cid")
    for y in YEARS_C:
        items = []
        for r in KC[KC.year == y].sort_values("k").itertuples():
            dates = DCI.loc[r.cid, "dates"].split() if r.cid in DCI.index else []
            items.append(dict(k=int(r.k), f=c_frames(r.cid, len(dates), dates) if len(dates) >= 2 else []))
        page = (PAGE_C.replace("__ITEMS__", _json.dumps(items)).replace("__YEAR__", str(y))
                .replace("__KEY__", f"finn_sc_cells_{y}_{len(items)}").replace("__G__", str(GRID_N))
                .replace("__M__", str(MARGIN_M)).replace("__C__", str(CELL_M)).replace("__R__", str(RING_M)))
        out = OUT_DIR / f"C_labelling_{y}.html"; out.write_text(page, encoding="utf-8")
        print(f"{out.name}: {len(items)} cells, {sum(len(t['f']) for t in items)} frames, {out.stat().st_size / 1e6:.1f} MB")
    print("Open each page in Chrome, label every cell, press Export CSV and put C_labels_<year>.csv in the Drive folder; then run C5.")
''')

code(r"""
# C5. Estimates (after labelling): Sentinel-2 burned area of the State's cells in the season against the FINN area;
# MapBiomas Fire omission and commission at the points
def read_labels_c(tag=""):
    fs = {y: (OUT_DIR / f"C_labels_{y}_adj.csv" if not tag and (OUT_DIR / f"C_labels_{y}_adj.csv").exists()
              else OUT_DIR / f"C_labels_{y}{tag}.csv") for y in YEARS_C}
    have = {y: f for y, f in fs.items() if f.exists()}
    if not have:
        return None
    print("label files:", {y: f.name for y, f in have.items()})
    L = pd.concat([pd.read_csv(f) for f in have.values()], ignore_index=True)
    assert L.answer.isin([0, 1, 9]).all(), "answers must be 0, 1 or 9"
    assert not L.duplicated(["year", "k", "point"]).any(), "a point appears twice"
    return L

LABC = mock_c_labels(KC) if MOCK else read_labels_c()
if LABC is None:
    print("no labels yet: Part C stops here")
else:
    DC = pd.read_csv(DATES_C, keep_default_na=False)
    DC["gap"] = [vm.max_gap_days(str(d).split(), f"{c[:4]}-06-01", f"{c[:4]}-11-30") for c, d in zip(DC.cid, DC.clear_dates)]
    PMB = pd.read_csv(PTS_C).rename(columns={"j": "point"})
    PMB["mapped"] = PMB.mb_month.between(*SEASON_C).astype(int)

    def cell_table(lab):
        L = lab.merge(KC[["year", "k", "cid"]], on=["year", "k"], validate="m:1")
        L = L.merge(PMB[["cid", "point", "mapped"]], on=["cid", "point"], how="left", validate="1:1")
        CB = vm.cell_burned_fraction(L, "cid", "answer", MIN_POINTS_C).merge(KC, on="cid", how="right", validate="1:1")
        L01 = L[L.answer.isin([0, 1])].assign(bu=lambda d: (d.answer == 1) & (d.mapped == 0),
                                               mu=lambda d: (d.answer == 0) & (d.mapped == 1))
        per = L01.groupby("cid").agg(n01_=("answer", "size"), bu=("bu", "sum"), m=("mapped", "sum"), mu=("mu", "sum"))
        CB = CB.merge(per.reset_index(), on="cid", how="left").merge(DC[["cid", "n_clear", "gap"]], on="cid", how="left")
        for c in ("bu", "m", "mu"):
            CB[c + "_f"] = CB[c] / CB.n01_                  # fractions of the cell (labelled points)
        CB["ba_km2"] = CB.p * CELL_M ** 2 / 1e6
        return CB

    GROUPS = {"FINN cells and next cells (S1, S2, S3a, S4a)": ["S1", "S2", "S3a", "S4a"],
              "FINN cells (S1, S2)": ["S1", "S2"], "other cells near fires (S3b, S4b)": ["S3b", "S4b"],
              "far cells (S5g, S5o)": ["S5g", "S5o"], "all cells": ["S1", "S2", "S3a", "S3b", "S4a", "S4b", "S5g", "S5o"]}

    def totals(CB, seed_add=0, gap_max=None):
        rows, boots = [], {}
        for y in YEARS_C:
            d = CB[(CB.year == y) & CB.p.notna()]
            if gap_max is not None:
                d = d[d.gap <= gap_max]
            Nh = POPC[POPC.year == y].set_index("stratum").N.to_dict()
            for gname, hs in GROUPS.items():
                dg = d[d.stratum.isin(hs)]; hs_pop = [h for h in hs if h in Nh]
                small = [h for h in hs_pop if (dg.stratum == h).sum() < 2]
                if small:
                    print(f"  {y}, {gname}: strata with fewer than two labelled cells, not estimated: {small}"); continue
                N_ = {h: Nh[h] for h in hs_pop}
                T, V = vm.stratified_total(dg, "stratum", "ba_km2", N_)
                lo, hi, bs = vm.stratified_bootstrap(dg, "stratum", lambda b: vm.stratified_total(b, "stratum", "ba_km2", N_)[0],
                                                     n_boot=N_BOOT, seed=SEED_C + y + seed_add)
                F = POPC[(POPC.year == y) & POPC.stratum.isin(hs)].finn_km2.sum()
                MBt = POPC[(POPC.year == y) & POPC.stratum.isin(hs)].mb_km2.sum()
                boots[(y, gname)] = bs
                rows.append(dict(year=y, group=gname, cells=len(dg), N=sum(N_.values()), s2_burned_km2=T, lo95=lo, hi95=hi,
                                 se=V ** 0.5, finn_km2=F, mb_km2=MBt))
        for gname in GROUPS:
            ys = [y for y in YEARS_C if (y, gname) in boots]
            if len(ys) == len(YEARS_C):
                bs = np.sum([boots[(y, gname)] for y in ys], axis=0); r_ = [r for r in rows if r["group"] == gname]
                lo, hi = np.nanpercentile(bs, [2.5, 97.5])
                rows.append(dict(year="all", group=gname, cells=sum(r["cells"] for r in r_), N=sum(r["N"] for r in r_),
                                 s2_burned_km2=sum(r["s2_burned_km2"] for r in r_), lo95=lo, hi95=hi,
                                 se=sum(r["se"] ** 2 for r in r_) ** 0.5, finn_km2=sum(r["finn_km2"] for r in r_),
                                 mb_km2=sum(r["mb_km2"] for r in r_)))
        T = pd.DataFrame(rows)
        if len(T):
            T["finn_over_s2"] = T.finn_km2 / T.s2_burned_km2
            T["finn_over_s2_lo"] = T.finn_km2 / T.hi95
            T["finn_over_s2_hi"] = np.where(T.lo95 > 0, T.finn_km2 / T.lo95.where(T.lo95 > 0), np.inf)
            T["mb_over_s2"] = T.mb_km2 / T.s2_burned_km2
        return T

    def by_stratum(CB):
        rows = []
        for (y, h), g in CB[CB.p.notna()].groupby(["year", "stratum"]):
            Nh = int(POPC[(POPC.year == y) & (POPC.stratum == h)].N.iloc[0])
            x = int((g.b > 0).sum()); lo, hi = vm.clopper_pearson(x, len(g))
            se = (Nh ** 2 * (1 - len(g) / Nh) * g.ba_km2.var(ddof=1) / len(g)) ** 0.5 if len(g) > 1 else np.nan
            rows.append(dict(year=y, stratum=h, N=Nh, cells=len(g), cells_with_burned_point=x, share_lo95=lo, share_hi95=hi,
                             mean_burned_fraction=g.p.mean(), s2_burned_km2=Nh * g.ba_km2.mean(), se=se,
                             finn_km2=float(POPC[(POPC.year == y) & (POPC.stratum == h)].finn_km2.iloc[0]),
                             median_clear_days=g.n_clear.median(), median_gap_days=g.gap.median()))
        return pd.DataFrame(rows)

    def mb_errors(CB):
        d = CB[CB.p.notna() & CB.n01_.notna()].assign(ys=lambda z: z.year.astype(str) + "|" + z.stratum)
        NN = {f"{r.year}|{r.stratum}": r.N for r in POPC.itertuples()}
        out = []
        for name, yv, xv in (("burned land not mapped by MapBiomas in the season (omission)", "bu_f", "p"),
                             ("MapBiomas-mapped points not burned (commission)", "mu_f", "m_f")):
            keep = d.groupby("ys")[xv].transform("size") >= 2
            dd = d[keep]
            if dd[xv].sum() == 0:
                print(f"  {name}: no cell with {xv} > 0, not estimated"); continue
            R_, _ = vm.stratified_ratio(dd, "ys", yv, xv, NN)
            lo, hi, _ = vm.stratified_bootstrap(dd, "ys", lambda b: vm.stratified_ratio(b, "ys", yv, xv, NN)[0],
                                                n_boot=N_BOOT, seed=SEED_C)
            out.append(dict(quantity=name, estimate=R_, lo95=lo, hi95=hi, cells=len(dd),
                            cells_contributing=int((dd[xv] > 0).sum())))
        return pd.DataFrame(out)

    CB = cell_table(LABC)
    print(f"labelled cells (>= {MIN_POINTS_C} points labelled 0 or 1): {int(CB.p.notna().sum())} of {len(KC)}; "
          f"answers: {LABC.answer.value_counts().to_dict()}")
    TAB_C = totals(CB)
    STR_C = by_stratum(CB)
    MBE_C = mb_errors(CB)
    GAP_C = totals(CB, seed_add=7, gap_max=MAX_GAP_C).assign(sensitivity=f"gap <= {MAX_GAP_C} days")
    TAB_C.to_csv(OUT_DIR / "C_results.csv", index=False); STR_C.to_csv(OUT_DIR / "C_by_stratum.csv", index=False)
    MBE_C.to_csv(OUT_DIR / "C_mapbiomas_errors.csv", index=False); GAP_C.to_csv(OUT_DIR / "C_results_gap.csv", index=False)
    CB.to_csv(OUT_DIR / "C_cells_estimates.csv", index=False)
    pd.set_option("display.width", 200)
    def show_c(T, cols):
        return T[cols].round(2).to_string(index=False) if len(T) else "(no estimate)"
    print("\nSentinel-2 burned area June-November (km2) and FINN area of the same cells:\n",
          show_c(TAB_C, ["year", "group", "cells", "s2_burned_km2", "lo95", "hi95", "finn_km2", "finn_over_s2",
                         "finn_over_s2_lo", "finn_over_s2_hi", "mb_km2"]))
    print("\nby stratum (share of cells with any burned point: exact 95% interval):\n", STR_C.round(3).to_string(index=False))
    print("\nMapBiomas Fire C5.1 at the points:\n", MBE_C.round(3).to_string(index=False))
    print(f"\nsensitivity, cells with a longest gap <= {MAX_GAP_C} days:\n",
          show_c(GAP_C, ["year", "group", "cells", "s2_burned_km2", "lo95", "hi95", "finn_over_s2"]))
    if MOCK:                                       # one synthetic draw; tests/test_valmath.py checks the bias over 400
        for y, t in MOCK_TRUTH_C.items():
            r = TAB_C[(TAB_C.year == y) & (TAB_C.group == "all cells")]
            if len(r):
                r = r.iloc[0]
                print(f"mock {y}: expected burned area {t['burned_km2']:.1f} km2, estimate {r.s2_burned_km2:.1f} "
                      f"({r.lo95:.1f}-{r.hi95:.1f}); FINN area {t['finn_km2']:.1f} (census {r.finn_km2:.1f})")
""")

code(r"""
# C6. Agreement between interpreters (when C_labels_<year>_B.csv exist): points labelled 0 or 1 by both, Cohen's kappa,
# burned fraction of the cells, and the totals of C5 with the second interpreter's labels
if MOCK and LABC is not None:
    _g = np.random.default_rng(SEED_C)
    LAB_B = LABC.copy(); _f = (_g.random(len(LAB_B)) < 0.08) & LAB_B.answer.isin([0, 1])
    LAB_B.loc[_f, "answer"] = 1 - LAB_B.loc[_f, "answer"]
else:
    LAB_B = read_labels_c("_B")
if LABC is None or LAB_B is None:
    print("no second interpreter yet")
else:
    J = LABC.merge(LAB_B, on=["year", "k", "point"], suffixes=("_a", "_b"), validate="1:1")
    both = J[J.answer_a.isin([0, 1]) & J.answer_b.isin([0, 1])]
    po, kap = vm.cohen_kappa(both.answer_a, both.answer_b)
    print(f"points labelled by both: {len(J):,}; both 0 or 1: {len(both):,}; agreement {po:.1%}; Cohen's kappa {kap:.2f}")
    print(pd.crosstab(J.answer_a, J.answer_b, rownames=["first"], colnames=["second"]).to_string())
    CBB = cell_table(LAB_B)
    cmp_ = CB[["cid", "p"]].merge(CBB[["cid", "p"]], on="cid", suffixes=("_a", "_b")).dropna()
    print(f"cells: burned fraction correlation {cmp_.p_a.corr(cmp_.p_b):.2f}; mean difference (second - first) "
          f"{(cmp_.p_b - cmp_.p_a).mean():+.3f}")
    TB = totals(CBB, seed_add=11)
    print("totals with the second interpreter:\n",
          show_c(TB, ["year", "group", "s2_burned_km2", "lo95", "hi95", "finn_over_s2"]))
    TB.to_csv(OUT_DIR / "C_results_interpreter_B.csv", index=False)
    J.to_csv(OUT_DIR / "C_labels_both.csv", index=False)
""")

md(r"""
## Part B. TROPOMI CO downwind of Serrana: mass balance and the signal each inventory implies

**Box.** A square of side 120 km centred on the CO-weighted centroid of the July-October FINN records of Serrana,
rotated each day so that one axis follows the boundary-layer-mean wind. Mean TROPOMI columns are taken in a strip
30 km thick just upwind and just downwind of the box, each 120 + 2 x 40 km wide.

**Mass balance.** In steady state, without loss of CO over the transit time (hours; the CO lifetime is weeks to
months) and with a uniform wind U along the box, the CO emitted inside the box leaves through the downwind side:
E = U x W_strip x (mean column downwind - mean column upwind) x M_CO. Inverting the same relation gives the column
difference an inventory implies: delta = E_inv / (U x W_strip x M_CO).

**Timing.** A parcel crossing the downwind strip at the overpass (13:30 local solar time, about 16:50 UTC at the
box) left a source at along-wind distance s at t_obs - (s_ref - s)/U, so each source contributes its daily emission
times the fraction emitted in that hour. Two diurnal profiles are used: flat (an assumption of no diurnal cycle) and
the mean fire radiative power of GOES-16 over the state by UTC hour (July-October 2019-2024), which samples the
diurnal cycle of the larger fires.

**Wind.** ERA5 hourly fields from the Earth Engine catalog (`ECMWF/ERA5/HOURLY`; Hersbach et al. 2020), averaged
over the circle of 60 km around the centre and interpolated linearly in time to the overpass. The catalog holds winds
at 10 m, 100 m, 850 hPa and 500 hPa only, so the boundary-layer mean wind is the pressure-weighted mean of the 100 m
and 850 hPa winds between the surface and the ERA5 boundary-layer height (the 850 hPa level enters when it lies
above ground and inside the boundary layer; its height comes from the hypsometric equation with the mean of the 2 m
and 850 hPa temperatures). This replaces the twelve pressure levels (1000-700 hPa) of the Climate Data Store, whose
queue made the download impractical (11-12 Dec 2026). With `WIND_LEVEL = "100m"` the 100 m wind alone is used, as a
check of how much the result depends on this choice.

**Tests, in this order.** (1) Noise: SD of the column difference on days without fire in either inventory.
(2) Detectability: share of days on which each inventory implies a difference larger than 2 SD. (3) Only then, the
Theil-Sen slope of the observed on the implied difference (1 = consistent; below 1 = inventory higher than the
column suggests), with intervals from resampling whole weeks.
""")

code(r"""
# B1. Box centre and the 0.1 degree grid of TROPOMI cells
ser = REC[(REC.mesorregiao == MESO_B) & REC.date.dt.month.between(7, 10) & REC.year.isin(YEARS_B)]
LON0, LAT0 = float(np.average(ser.LONGI, weights=ser.CO)), float(np.average(ser.LATI, weights=ser.CO))
half = (L_KM / 2 + STRIP_KM + MARGIN_KM + 30) / 100.0          # degrees, generous (1 deg > 100 km)
glon = np.round(np.arange(LON0 - half, LON0 + half, GRID_DEG), 4)
glat = np.round(np.arange(LAT0 - half, LAT0 + half, GRID_DEG), 4)
CELLS = pd.DataFrame([(i, j, lo + GRID_DEG / 2, la + GRID_DEG / 2) for i, lo in enumerate(glon) for j, la in enumerate(glat)],
                     columns=["i", "j", "lon", "lat"])
CELLS["cell"] = CELLS.i.astype(str) + "_" + CELLS.j.astype(str)
CELLS["x"], CELLS["y"] = vm.local_xy_km(CELLS.lon, CELLS.lat, LON0, LAT0)
T_OBS_H = 13.5 - LON0 / 15.0                                 # UTC hour of 13:30 local solar time at the centre
print(f"centre {LAT0:.3f}, {LON0:.3f}; {len(CELLS)} grid cells; overpass about {int(T_OBS_H)}:{int(60 * (T_OBS_H % 1)):02d} UTC")
""")

code(r"""
# B2. Earth Engine: mean TROPOMI CO column and number of 1.1 km L3 pixels per grid cell, for every orbit image
if not MOCK:
    import ee
    try:
        ee.Initialize(project=PROJECT)
    except Exception:
        ee.Authenticate(); ee.Initialize(project=PROJECT)
    fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Rectangle([r.lon - GRID_DEG / 2, r.lat - GRID_DEG / 2,
                                                                 r.lon + GRID_DEG / 2, r.lat + GRID_DEG / 2]),
                                          {"cell": r.cell}) for r in CELLS.itertuples()])
    red = ee.Reducer.mean().combine(ee.Reducer.count(), sharedInputs=True)
    try:                                                       # tasks already waiting, running or finished
        busy = {o.get("metadata", {}).get("description") for o in ee.data.listOperations()
                if o.get("metadata", {}).get("state") in ("PENDING", "RUNNING", "SUCCEEDED")}
    except Exception:
        busy = set()
    n_started = 0
    for y in YEARS_B:
        for m in MONTHS_B:
            name = f"B_tropomi_{y}_{m:02d}"
            if (OUT_DIR / f"{name}.csv").exists() or name in busy:
                continue                                       # rerunning the cell starts only what is missing
            col = (ee.ImageCollection("COPERNICUS/S5P/OFFL/L3_CO").select("CO_column_number_density")
                   .filterDate(ee.Date.fromYMD(y, m, 1), ee.Date.fromYMD(y, m, 1).advance(1, "month"))
                   .filterBounds(fc.geometry()))
            tab = col.map(lambda img: img.reduceRegions(fc, red, 1113.2).map(
                lambda f: f.set("t_ms", img.get("system:time_start")))).flatten().filter(ee.Filter.notNull(["mean"]))
            task = ee.batch.Export.table.toDrive(collection=tab, description=name,
                                                 folder=DRIVE_FOLDER, fileFormat="CSV",
                                                 selectors=["cell", "t_ms", "mean", "count"])
            task.start(); n_started += 1
    print(f"{n_started} TROPOMI export tasks started (files already on Drive skipped); when they finish, run B6.")
""")

code(r"""
# B3. ERA5 from Earth Engine (ECMWF/ERA5/HOURLY): winds at 100 m and 850 hPa, boundary-layer height, surface pressure,
# 2 m and 850 hPa temperature and surface geopotential, averaged over the circle of radius L_KM/2 around the box centre,
# at the two whole hours around the overpass. One export task per year (B_era5_<year>.csv); rerunning the cell starts
# only the missing tasks and reads the files when all are on Drive.
import glob
H0 = int(np.floor(T_OBS_H)); FRAC = T_OBS_H - H0
ERA_BANDS = ["u_component_of_wind_100m", "v_component_of_wind_100m", "u_component_of_wind_850hPa",
             "v_component_of_wind_850hPa", "boundary_layer_height", "surface_pressure", "temperature_2m",
             "temperature_850hPa", "geopotential"]
if MOCK:
    ERA = mock_era5_table(H0)                                  # defined in mock_inputs.py
else:
    import ee
    try:
        ee.Initialize(project=PROJECT)
    except Exception:
        ee.Authenticate(); ee.Initialize(project=PROJECT)
    era = ee.ImageCollection("ECMWF/ERA5/HOURLY")
    missing = sorted(set(ERA_BANDS) - set(era.first().bandNames().getInfo()))
    assert not missing, f"bands not in ECMWF/ERA5/HOURLY: {missing}"
    circle = ee.Geometry.Point([LON0, LAT0]).buffer(L_KM * 500)        # radius L_KM/2 in metres
    try:
        busy = {o.get("metadata", {}).get("description") for o in ee.data.listOperations()
                if o.get("metadata", {}).get("state") in ("PENDING", "RUNNING", "SUCCEEDED")}
    except Exception:
        busy = set()
    for y in YEARS_B:
        name = f"B_era5_{y}"
        if (OUT_DIR / f"{name}.csv").exists() or name in busy:
            continue
        col = (era.filterDate(f"{y}-{min(MONTHS_B):02d}-01", ee.Date.fromYMD(y, max(MONTHS_B), 1).advance(1, "month"))
               .filter(ee.Filter.calendarRange(H0, H0 + 1, "hour")).select(ERA_BANDS))
        fc = col.map(lambda im: ee.Feature(None, im.reduceRegion(ee.Reducer.mean(), circle, 27830))
                     .set("t_ms", im.get("system:time_start")))
        task = ee.batch.Export.table.toDrive(collection=fc, description=name, folder=DRIVE_FOLDER, fileFormat="CSV",
                                             selectors=["t_ms"] + ERA_BANDS)
        task.start(); print("started", name)
    files = [OUT_DIR / f"B_era5_{y}.csv" for y in YEARS_B]
    have = [f for f in files if f.exists()]
    if len(have) < len(files):
        raise RuntimeError(f"{len(have)} of {len(files)} B_era5 files on Drive: wait for the tasks (a few minutes), "
                           "then run B3 again")
    ERA = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
ERA["time"] = pd.to_datetime(ERA.t_ms, unit="ms")
ERA = ERA[ERA.time.dt.month.isin(MONTHS_B)].drop_duplicates("t_ms").reset_index(drop=True)
assert ERA[ERA_BANDS].notna().all().all(), "missing ERA5 values"
print(f"ERA5 hours: {len(ERA)} ({ERA.time.min():%Y-%m-%d} to {ERA.time.max():%Y-%m-%d}, hours {sorted(ERA.time.dt.hour.unique())} UTC)")
""")

code(r"""
# B3b. Boundary-layer mean wind at the overpass (u, v in m s-1) for every day. Levels: 100 m above ground and 850 hPa
# (height above ground from the hypsometric equation, scale height H = Rd T / g with T the mean of the 2 m and 850 hPa
# temperatures; dropped when below ground). vm.pbl_mean_wind weights the levels by pressure thickness up to the
# boundary-layer top; with the boundary layer above 850 hPa, the 850 hPa wind stands for the upper part of the layer.
RD = 287.05                                                     # J kg-1 K-1, dry air
rows = []
for r in ERA.itertuples():
    psf = r.surface_pressure / 100.0                             # Pa -> hPa
    H = RD * 0.5 * (r.temperature_2m + r.temperature_850hPa) / vm.G0
    h850 = H * np.log(psf / 850.0)                               # m above ground (negative: below ground)
    p_lev = np.array([psf * np.exp(-100.0 / H), 850.0])
    z_lev = r.geopotential + np.array([100.0, h850]) * vm.G0
    u_, v_, n_ = vm.pbl_mean_wind(p_lev, z_lev, np.array([r.u_component_of_wind_100m, r.u_component_of_wind_850hPa]),
                                  np.array([r.v_component_of_wind_100m, r.v_component_of_wind_850hPa]),
                                  r.geopotential, psf, r.boundary_layer_height)
    rows.append(dict(time=r.time, u=u_, v=v_, levels=n_, u100=r.u_component_of_wind_100m,
                     v100=r.v_component_of_wind_100m, blh=r.boundary_layer_height, h850=h850))
WIND = pd.DataFrame(rows)
WIND["date"] = WIND.time.dt.normalize()
w0 = WIND[WIND.time.dt.hour == H0].set_index("date"); w1 = WIND[WIND.time.dt.hour == H0 + 1].set_index("date")
WD = pd.DataFrame({c: (1 - FRAC) * w0[c] + FRAC * w1[c] for c in ("u", "v", "u100", "v100")}).dropna()
WD["U"], WD["U100"] = np.hypot(WD.u, WD.v), np.hypot(WD.u100, WD.v100)
print(f"days with wind: {len(WD)}; hours with both levels in the boundary layer: {(WIND.levels == 2).mean():.0%}; "
      f"median boundary-layer height {WIND.blh.median():.0f} m, 850 hPa at {WIND.h850.median():.0f} m above ground")
print(f"median wind: boundary-layer mean {WD.U.median():.1f} m/s, 100 m {WD.U100.median():.1f} m/s")
SUF = "" if WIND_LEVEL == "pbl" else "_" + WIND_LEVEL           # output files of the check: *_100m
if WIND_LEVEL == "100m":                                        # sensitivity check: rerun B3b-B8 with this setting
    WD = WD.assign(u=WD.u100, v=WD.v100, U=WD.U100)
elif WIND_LEVEL != "pbl":
    raise ValueError(WIND_LEVEL)
WD.to_csv(OUT_DIR / f"B_wind{SUF}.csv")
""")

code(r"""
# B4. Diurnal profiles (fraction of the daily emission in each UTC hour)
PROFILES = {"flat": np.full(24, 1 / 24)}
if MOCK:
    PROFILES["GOES-16 FRP"] = MOCK_GOES_PROFILE
else:
    # one export task per year (24 hourly sums each); computing them interactively would exceed Earth Engine's
    # memory and time limits for interactive requests
    import glob
    box = ee.Geometry.Rectangle(list(SC.total_bounds))
    def frp(img):
        m = img.select("Mask")
        fire = m.eq(FIRE_CODES[0])
        for c in FIRE_CODES[1:]:
            fire = fire.Or(m.eq(c))
        return img.select("Power").updateMask(fire).unmask(0)
    def hour_sums(y):
        goes = (ee.ImageCollection("NOAA/GOES/16/FDCF").filterDate(f"{y}-01-01", f"{y + 1}-01-01")
                .filter(ee.Filter.calendarRange(GOES_MONTHS[0], GOES_MONTHS[1], "month")))
        def one(h):
            ch = goes.filter(ee.Filter.calendarRange(h, h, "hour"))
            tot = ch.map(frp).sum().reduceRegion(ee.Reducer.sum(), box, scale=2000, maxPixels=1e10,
                                                 tileScale=4).get("Power")
            return ee.Feature(None, {"year": y, "hour": h, "frp_sum_MW": tot, "images": ch.size()})
        return ee.FeatureCollection([one(h) for h in range(24)])
    have = {Path(p).stem for p in glob.glob(str(OUT_DIR / "B_goes16_hourly_*.csv"))}
    todo = [y for y in GOES_YEARS if f"B_goes16_hourly_{y}" not in have]
    for y in todo:
        task = ee.batch.Export.table.toDrive(collection=hour_sums(y), description=f"B_goes16_hourly_{y}",
                                             folder=DRIVE_FOLDER, fileFormat="CSV",
                                             selectors=["year", "hour", "frp_sum_MW", "images"])
        task.start(); print("started", task.id, f"B_goes16_hourly_{y}")
    assert not todo, "wait for the B_goes16_hourly tasks (Earth Engine Tasks tab), then run this cell again"
    G = pd.concat([pd.read_csv(OUT_DIR / f"B_goes16_hourly_{y}.csv") for y in GOES_YEARS], ignore_index=True)
    G16 = G.groupby("hour", as_index=False)[["frp_sum_MW", "images"]].sum().sort_values("hour")
    assert len(G16) == 24 and (G16.images > 0).all(), G16
    G16["mean_frp_per_image"] = G16.frp_sum_MW / G16.images        # corrects for missing images
    G16.to_csv(OUT_DIR / "B_goes16_hourly_frp.csv", index=False)
    PROFILES["GOES-16 FRP"] = (G16.mean_frp_per_image / G16.mean_frp_per_image.sum()).to_numpy()
for k, p in PROFILES.items():
    assert abs(p.sum() - 1) < 1e-9 and (p >= 0).all()
    print(f"{k}: fraction emitted 15-18 UTC = {p[15:18].sum():.2f}")
""")

code(r"""
# B5. Inventory emissions inside the box and the rate seen at the overpass
in_sc = gpd.GeoSeries(gpd.points_from_xy(GFAS.lon, GFAS.lat), crs=4326).within(SC_UNION).to_numpy()
GF = GFAS.assign(in_sc=in_sc)
GF["x"], GF["y"] = vm.local_xy_km(GF.lon, GF.lat, LON0, LAT0)
FN = REC[REC.year.isin(YEARS_B)][["date", "LONGI", "LATI", "CO"]].copy()
FN["x"], FN["y"] = vm.local_xy_km(FN.LONGI, FN.LATI, LON0, LAT0)
FN["D_kg"] = FN.CO * 1000.0                                    # tonnes -> kg
GF["D_kg"] = GF.CO_kg
s_ref = L_KM / 2 + STRIP_KM / 2                               # centre of the downwind strip
inv = []
for d, w in WD.iterrows():
    if d.month not in MONTHS_B or w.U < U_MIN:
        continue
    t_obs = d + pd.to_timedelta(T_OBS_H, unit="h")
    rec_d = {}
    for name, src in (("FINN", FN), ("GFAS", GF)):
        sd = src[src.date.isin([d, d - pd.Timedelta(days=1)])].copy()
        sd["s_km"], sd["n_km"] = vm.wind_frame(sd.x, sd.y, w.u, w.v)
        box_ = sd[(sd.s_km.abs() <= L_KM / 2) & (sd.n_km.abs() <= W_KM / 2)]
        for pk, prof in PROFILES.items():
            rec_d[f"E_{name}_{pk}"] = vm.overpass_emission_rate(box_, t_obs, w.U, s_ref, prof)
        if name == "GFAS":
            today = box_[box_.date == d]
            rec_d["gfas_out_share"] = today.loc[~today.in_sc, "D_kg"].sum() / today.D_kg.sum() if today.D_kg.sum() > 0 else 0.0
    inv.append(dict(date=d, u=w.u, v=w.v, U=w.U, **rec_d))
INV = pd.DataFrame(inv)
print(f"days with wind >= {U_MIN} m/s in the months: {len(INV)}; days dropped for GFAS CO outside the state: "
      f"{(INV.gfas_out_share > OUT_SC_MAX).sum()}")
INV = INV[INV.gfas_out_share <= OUT_SC_MAX]
""")

code(r"""
# B6. Observed column difference and mass-balance emission for each day
if MOCK:
    TR = make_mock_tropomi(INV)                               # defined in mock_inputs.py
else:
    files = sorted(glob.glob(str(OUT_DIR / "B_tropomi_*.csv")))
    assert files, "no B_tropomi_*.csv: wait for the Earth Engine tasks"
    TR = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    TR = TR.drop_duplicates(["cell", "t_ms"])                 # a month exported twice is counted once
TR["date"] = pd.to_datetime(TR.t_ms, unit="ms").dt.normalize()
# several orbits on one day: pixel-count-weighted mean column per cell
TR = (TR.assign(w=TR["count"], wm=TR["mean"] * TR["count"]).groupby(["date", "cell"])[["w", "wm"]].sum()
      .assign(omega=lambda d: d.wm / d.w).reset_index())
cx = CELLS.set_index("cell")
obs = []
for r in INV.itertuples():
    t = TR[TR.date == r.date]
    if t.empty:
        continue
    s, n = vm.wind_frame(cx.loc[t.cell, "x"].values, cx.loc[t.cell, "y"].values, r.u, r.v)
    s_all, n_all = vm.wind_frame(CELLS.x.values, CELLS.y.values, r.u, r.v)
    up_all, dn_all = vm.strips(s_all, n_all, L_KM, W_KM, STRIP_KM, MARGIN_KM)
    mb = vm.mass_balance(t.omega.values, s, n, r.U, L_KM, W_KM, STRIP_KM, MARGIN_KM)
    cover = min(mb["n_up"] / max(up_all.sum(), 1), mb["n_down"] / max(dn_all.sum(), 1))
    obs.append(dict(date=r.date, delta_obs=mb["delta_omega"], E_obs=mb["E_kg_s"], cover=cover))
OBS = pd.DataFrame(obs).merge(INV, on="date")
OBS = OBS[(OBS.cover >= MIN_STRIP_FRAC) & OBS.delta_obs.notna()].copy()
WS = (W_KM + 2 * MARGIN_KM)
for c in [c for c in OBS.columns if c.startswith("E_FINN") or c.startswith("E_GFAS")]:
    OBS["dexp_" + c[2:]] = vm.expected_delta_omega(OBS[c], OBS.U, WS)
print(f"days with a valid mass balance: {len(OBS)}")
""")

code(r"""
# B7. Noise, detectability and scaling
season = OBS[OBS.date.dt.month.between(7, 10)]
p90 = {k: season[k].quantile(0.9) for k in OBS.columns if k.startswith("E_")}
null = OBS[(OBS["E_FINN_flat"] <= NULL_FRAC * p90["E_FINN_flat"]) & (OBS["E_GFAS_flat"] <= NULL_FRAC * p90["E_GFAS_flat"])]
MU0, SIG0 = float(null.delta_obs.median()), vm.robust_sd(null.delta_obs)
print(f"null days: {len(null)}; median column difference {MU0:.2e} mol/m2; robust SD {SIG0:.2e} mol/m2")
OBS["week"] = OBS.date.dt.strftime("%G-%V")
res = []
for c in [c for c in OBS.columns if c.startswith("dexp_")]:
    inv_name, prof = c[5:].split("_", 1)
    det = OBS[c] > DETECT_K * SIG0
    row = dict(inventory=inv_name, profile=prof, days=len(OBS), informative_days=int(det.sum()),
               informative_share=float(det.mean()))
    if det.sum() >= 10:
        est, lo, hi, n = vm.block_bootstrap_slope(OBS.loc[det, c], OBS.loc[det, "delta_obs"] - MU0, OBS.loc[det, "week"])
        row.update(slope_informative=est, lo95=lo, hi95=hi)
    est, lo, hi, n = vm.block_bootstrap_slope(OBS[c], OBS.delta_obs - MU0, OBS.week)
    row.update(slope_all=est, lo95_all=lo, hi95_all=hi)
    res.append(row)
TAB_B = pd.DataFrame(res)
print(TAB_B.round(3).to_string(index=False))
print("Slope = observed / implied column difference. A slope is reported for informative days only when at least 10 "
      "days pass the detectability test; with fewer, TROPOMI cannot test that inventory in this box.")
OBS.to_csv(OUT_DIR / f"B_days{SUF}.csv", index=False); TAB_B.to_csv(OUT_DIR / f"B_slopes{SUF}.csv", index=False)
json.dump(dict(center=[LAT0, LON0], L_km=L_KM, W_km=W_KM, strip_km=STRIP_KM, margin_km=MARGIN_KM, U_min=U_MIN,
               null_days=len(null), mu0=MU0, sigma0=SIG0, overpass_utc_h=T_OBS_H,
               wind=WIND_LEVEL), open(OUT_DIR / f"B_settings{SUF}.json", "w"),
          indent=1)
if MOCK:
    print("MOCK truth: observed columns were built from", MOCK_B_SCALE, "x FINN (flat profile)")
""")

code(r"""
# B8. Figure: observed against implied column difference (mol m-2), informative days filled
import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 2, figsize=(7, 3.2), sharey=True)
for ax, inv_name in zip(axs, ["FINN", "GFAS"]):
    c = f"dexp_{inv_name}_flat"
    det = OBS[c] > DETECT_K * SIG0
    ax.scatter(OBS.loc[~det, c], OBS.loc[~det, "delta_obs"] - MU0, s=8, facecolor="white", edgecolor="#6b6b6b", lw=0.6)
    ax.scatter(OBS.loc[det, c], OBS.loc[det, "delta_obs"] - MU0, s=10, color="#2a78d6")
    lim = np.nanmax([OBS[c].max(), (OBS.delta_obs - MU0).max(), 1e-4])
    ax.plot([0, lim], [0, lim], color="0.2", lw=0.8)
    ax.axhspan(-DETECT_K * SIG0, DETECT_K * SIG0, color="#ececec", zorder=0)
    ax.set_title(f"{inv_name} (flat diurnal profile)", fontsize=8, loc="left")
    ax.set_xlabel("implied downwind - upwind column (mol m$^{-2}$)", fontsize=7)
axs[0].set_ylabel("observed - null median (mol m$^{-2}$)", fontsize=7)
fig.tight_layout(); fig.savefig(OUT_DIR / f"B_observed_vs_implied{SUF}.png", dpi=300)
""")

md(r"""
## Interpretation and limits

* **Part A.** The share of the FINN area that burned answers whether the area term of FINN describes burned land:
  its inverse is the factor by which the FINN area exceeds the burned land inside the FINN circles, to compare with
  the 3.2-3.6 inferred in the manuscript (GFAS dry matter; Sentinel-2 omission of MapBiomas). A label refers to the
  window of 75 days around the date; a fire between two clear images that leaves no visible scar is labelled 0, so the
  share is a lower bound where grass recovers fast. The MapBiomas omission inside the FINN circles concerns land near
  detections only; burned land far from any detection is outside both samples.
* **Part B.** The mass balance assumes a steady state over the transit time, a wind uniform over the box, all CO
  inside the boundary layer, and columns sensitive to the boundary layer (clear sky). The boundary-layer wind rests
  on two ERA5 levels (100 m and 850 hPa); the run with `WIND_LEVEL = "100m"` shows how far the slopes move when the
  upper level is left out. The GEE L3 product keeps
  pixels with `CO_column_number_density_validity` > 50 and carries no averaging kernel, so cloudy-sky columns that
  are less sensitive below the cloud enter the average. The FINN time reference of DAY is not documented (read as
  UTC). Fires of Rio Grande do Sul inside the box are not in the FINN records of the state; days with more than
  10% of the GFAS CO of the box outside the state are removed. A slope near 1 is consistent with an inventory; a
  slope below 1 says that the column holds less CO than the inventory implies under these assumptions, and the
  ratio between the FINN and GFAS slopes cancels the transport assumptions that the two share.
* A transport-model evaluation (e.g., WRF-Chem or GEOS-Chem with both inventories against TROPOMI and surface CO)
  would remove most of these assumptions and is the next step if Part B finds informative days.
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3"},
                                                "language_info": {"name": "python"}})
nbf.write(nb, OUT)
print("written", OUT, len(cells), "cells")
