#!/usr/bin/env python3
"""Builds notebooks/mapbiomas_c51/mapbiomas_c51_oscar_tests.ipynb from the cell texts below and mb_oscar.py (embedded
with %%writefile so that the notebook runs alone in Colab). Usage: python build_mapbiomas_c51_nb.py [OUT.ipynb]"""
import sys
from pathlib import Path
import nbformat as nbf

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "mapbiomas_c51_oscar_tests.ipynb"
MB = (HERE / "mb_oscar.py").read_text(encoding="utf-8")
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r"""
# FINN and MapBiomas Fire Collection 5.1 in Santa Catarina: small and managed fires

**FINN_SC · `notebooks/mapbiomas_c51/mapbiomas_c51_oscar_tests.ipynb`** (11 Dec 2026). Written for the co-author
comment on the aim of the ES&T manuscript: Santa Catarina as a *test case for regions where small, managed fires
prevail, in comparison with the burned area mapped by MapBiomas Fogo*. The manuscript already compares the annual
FINN area with MapBiomas Fire Collection 4 (2012-2024, state and municipalities) and checks its crop masks. This
notebook adds four tests with MapBiomas Fire **Collection 5.1** (1985-2025):

1. **Annual series to 2025 and Collection 4 vs 5.1.** State and municipal burned area of both collections; FINN/MapBiomas
   ratios, correlations and Serrana shares for 2012-2025. First reproduces the published Collection 4 totals.
2. **Scar size.** Burned area of each year split into scars (8-connected pixels, vectorised here) and their size
   distribution, by mesoregion and land cover, with classes set by the nominal FINN detection areas (VIIRS 0.14 km2 =
   14 ha; MODIS 1 km2 = 100 ha; Wiedinmyer et al. 2023). Cross-checked with the MapBiomas scar-size product.
3. **Season.** Month of burning in MapBiomas (monthly product) against the month of the FINN records, by mesoregion.
4. **Spatial agreement.** Distance from each FINN record to the nearest burned pixel of the same year, of the same year
   within one month, and of the map two years earlier (control for places that burn often); and, for each scar, the
   distance to the nearest FINN record of the same year, by scar size.

**What these tests can and cannot show.** They describe the fires that MapBiomas maps (scars above its minimum mapping
unit of 1.4 ha, outside the masked classes) and how FINN relates to them. They do not measure the true burned area:
MapBiomas misses part of the small grassland fires (manuscript, Burned-Area Term), so the scar sizes are those of the
mapped scars and the shares of FINN records far from any scar mix FINN commission and MapBiomas omission.

**Assets** (MapBiomas Fogo pages, checked 11 Dec 2026): Collection 5.1 annual
`projects/mapbiomas-public/assets/brazil/fire/collection5_1/mapbiomas_fire_collection51_annual_burned_v1` (bands
`burned_area_<year>`), monthly `.../mapbiomas_fire_collection51_monthly_burned_v1` (bands `burned_monthly_<year>`,
values 1-12 = month of the image with the lowest NBR of the year), scar size
`.../mapbiomas_fire_collection51_annual_burned_scar_size_range_v1` (classes 1-8: < 10, 10-250, 250-500, 500-5,000,
5,000-10,000, 10,000-50,000, 50,000-100,000, >= 100,000 ha); Collection 4 annual (as in `gee/mapbiomas_fogo_col4_
municipal.js`); land cover `projects/mapbiomas-public/assets/brazil/lulc/v1` (latest collection found, same year or the
nearest earlier year). ATBD Collection 5: patches of 1.4 ha or less removed (Section 2.4); Atlantic Forest masks on water,
urban, rice, mining, beaches and, in regions 6 and 7, soybean and temporary crops (Section 2.6); month from the
minimum-NBR image (Section 3.2). Band names are matched by year, not hard-coded.

**How to run.** Google Colab with the Earth Engine project of the other notebooks. Inputs in
`MyDrive/FINN_SC_validation_inputs/` (the folder prepared for the validation notebook, plus `mapbiomas_state.csv`).
Earth Engine work runs as export tasks to `MyDrive/FINN_SC_mapbiomas_c51/` (42 tasks: 14 years x 3); rerunning the
export cells starts only the tasks whose file is not on Drive yet. When the tasks finish, run the cells from "Read the
exports" on. `MOCK = True` runs the analysis on synthetic exports (no Earth Engine) to check the code.
""")

code(r"""
# 1. Packages (Colab)
%pip install -q earthengine-api geemap geopandas pandas scipy
""")

code(r"""
# 2. Parameters. Every choice that is an assumption is named here.
from pathlib import Path
import sys, glob, math, time, json
MOCK = False
PROJECT = "ee-jessicajcss"                    # Earth Engine Cloud project
DRIVE_FOLDER = "FINN_SC_mapbiomas_c51"
IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    from google.colab import drive
    drive.mount("/content/drive")
    IN_DIR = Path("/content/drive/MyDrive/FINN_SC_validation_inputs")
    OUT_DIR = Path("/content/drive/MyDrive") / DRIVE_FOLDER
else:                                          # inside the repository (notebooks/mapbiomas_c51/) or a local folder
    ROOT = Path.cwd().resolve().parents[1] if (Path.cwd().resolve().parents[1] / "config").is_dir() else Path.cwd()
    IN_DIR = ROOT
    OUT_DIR = Path.cwd() / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
def inp(rel):
    p = IN_DIR / rel                           # repository layout first, flat folder second
    return p if p.exists() else IN_DIR / Path(rel).name

YEARS = list(range(2012, 2026))                # FINN v2.5 (2012-2021) and v2.5.1 (2022-2025), MODIS+VIIRS
OTHER_YEAR_LAG = 2                             # control map: MapBiomas burned area of year - 2
FIRE4 = "projects/mapbiomas-public/assets/brazil/fire/collection4/mapbiomas_fire_collection4_annual_burned_v1"
C51 = "projects/mapbiomas-public/assets/brazil/fire/collection5_1/"
FIRE51 = C51 + "mapbiomas_fire_collection51_annual_burned_v1"
MONTH51 = C51 + "mapbiomas_fire_collection51_monthly_burned_v1"
SCAR51 = C51 + "mapbiomas_fire_collection51_annual_burned_scar_size_range_v1"
LULC = "projects/mapbiomas-public/assets/brazil/lulc/v1"
NEIGH_PX = 70                                  # distance search radius in 30 m pixels (2.1 km); larger = '>= 2.1 km'
THRESH_M = [500, 1000, 2000]                   # distances reported (m); 'own' = nominal FINN radius sqrt(AREA/pi)
PTS_CHUNK = 1500                               # FINN records per export task (whole years ran out of memory)
N_STRIPS = 6                                   # longitude strips for the scar vectorisation of the heavy years
SCAR_STRIP_YEARS = [2016, 2019, 2020, 2021]    # whole-state scar tasks of these years ran out of memory (11-12 Dec)
SCAR_CHECK_YEAR = 2017                         # a year vectorised both ways, to measure the effect of the strips
SEASON = (7, 8, 9)                             # end of winter, when traditional pasture burning is described
KINDS = ("mun", "pts", "scars")                # export kinds started by cell 5 (e.g. ("scars",) to redo one kind)
print("MOCK =", MOCK, "| inputs:", IN_DIR, "| outputs:", OUT_DIR)
""")

code("%%writefile mb_oscar.py\n" + MB)

code(r"""
# 3. Inputs: FINN records (MODIS+VIIRS), municipalities and mesoregions, published Collection 4 totals
import importlib, numpy as np, pandas as pd, geopandas as gpd
from scipy import stats
import mb_oscar as mo
importlib.reload(mo)
REC = pd.read_csv(inp("data/derived/finn_sc_records_2003_2025.csv.gz"))
REC = REC[(REC.sensor == "MODIS+VIIRS") & REC.version.isin(["v2.5", "v2.5.1"]) & REC.year.isin(YEARS)].copy()
REC = REC.reset_index(drop=True)
REC["rid"] = np.arange(len(REC))
REC["month"] = (pd.to_datetime(REC.year.astype(str) + "-01-01") + pd.to_timedelta(REC.DAY - 1, unit="D")).dt.month
REC["r_nom_m"] = np.sqrt(REC.AREA / np.pi)      # radius of a circle with the nominal FINN area of the record
MUN = pd.read_csv(inp("data/external/sc_municipios_2024_atributos.csv"))
REC = REC.merge(MUN[["CD_MUN", "mesorregiao"]], on="CD_MUN", how="left", validate="m:1")
assert REC.mesorregiao.notna().all()
mun_s = gpd.read_file(inp("gee/SC_municipios_2024_simplified.gpkg")).to_crs(4326)
mun_s["CD_MUN"] = mun_s.CD_MUN.astype("int64")
assert len(mun_s) == 295 and mun_s.mesorregiao.notna().all()
MBS = pd.read_csv(inp("results/tables/mapbiomas_state.csv")).set_index("year")     # published C4 comparison (a05)
FINN_Y = REC.groupby("year").AREA.sum() / 1e6
chk = (FINN_Y.loc[MBS.index] / MBS.finn - 1).abs().max()
print(f"FINN records: {len(REC):,}; FINN area reproduces mapbiomas_state.csv within {100 * chk:.4f}%")
assert chk < 1e-4
print(REC.groupby("year").agg(records=("rid", "size"), finn_km2=("AREA", lambda a: a.sum() / 1e6)).round(1).T)
""")

md(r"""
## Earth Engine exports

Three kinds of export task per year (folder `FINN_SC_mapbiomas_c51` on Drive):

* `M51_mun_<year>`: burned area (km2) per municipality of Collection 5.1 and Collection 4 (to 2024), of each month of the
  Collection 5.1 monthly product, and of each class of the scar-size product; on the 30 m grid of Collection 5.1.
* `M51_pts_<year>`: for each FINN record, the distance (m) to the nearest Collection 5.1 burned pixel of the same year,
  of the same year with a mapped month within one month of the record, and of the map two years earlier, plus the land
  cover class under the record. Distances are computed on a 30 m grid in SIRGAS 2000 / UTM 22S (EPSG:31982) up to
  `NEIGH_PX` pixels; larger distances are reported as that limit.
* `M51_scars_<year>`: every scar (8-connected burned pixels of the year): area (m2), distance to the nearest FINN record of
  the same year, modal month, modal land cover class, centroid.

The month window ignores the turn of the year (a December scar does not match a January record); fires are rare in
those months in Santa Catarina.
""")

code(r"""
# 4. Earth Engine: assets, band names, grids and value checks
if not MOCK:
    import ee, geemap
    try:
        ee.Initialize(project=PROJECT)
    except Exception:
        ee.Authenticate(); ee.Initialize(project=PROJECT)
    fire4, fire51, mon51, scar51 = (ee.Image(a) for a in (FIRE4, FIRE51, MONTH51, SCAR51))
    N4, N51, NM, NS = (img.bandNames().getInfo() for img in (fire4, fire51, mon51, scar51))
    def band_of(names, year):
        hits = [b for b in names if b.endswith("_" + str(year))]
        return hits[0] if len(hits) == 1 else None
    FB4 = {y: band_of(N4, y) for y in YEARS if band_of(N4, y)}
    FB51 = {y: band_of(N51, y) for y in YEARS + [y - OTHER_YEAR_LAG for y in YEARS]}
    MB51 = {y: band_of(NM, y) for y in YEARS}
    SB51 = {y: band_of(NS, y) for y in YEARS if band_of(NS, y)}
    assert all(FB51.values()) and all(MB51.values()), (FB51, MB51)
    print("C4 years:", min(FB4), "-", max(FB4), "| C5.1 annual and monthly:", YEARS[0], "-", YEARS[-1],
          "| scar size years:", (min(SB51), max(SB51)) if SB51 else None)
    print("scar-size bands (first, last):", NS[:2], NS[-2:])
    P51 = fire51.select(FB51[2020]).projection().getInfo()
    for name, img, b in (("C4", fire4, FB4.get(2020)), ("C5.1 monthly", mon51, MB51[2020]),
                         ("C5.1 scar size", scar51, SB51.get(2020))):
        if b:
            p = img.select(b).projection().getInfo()
            same = p["crs"] == P51["crs"] and all(abs(a - c) < 1e-9 for a, c in zip(p["transform"], P51["transform"]))
            print(f"{name} grid same as C5.1 annual: {same}")
    print("C5.1 grid:", P51["crs"], [round(v, 9) for v in P51["transform"]])
    test_box = ee.Geometry.Rectangle([-50.3, -28.4, -49.9, -28.0])       # Serrana, native 30 m grid
    def hist(img, b):
        return img.select(b).reduceRegion(ee.Reducer.frequencyHistogram(), test_box, crs=P51["crs"],
                                          crsTransform=P51["transform"], maxPixels=1e9).get(b).getInfo()
    h_ann, h_mon = hist(fire51, FB51[2020]), hist(mon51, MB51[2020])
    print("C5.1 annual 2020 values (Serrana box):", h_ann)
    print("C5.1 monthly 2020 values (Serrana box):", h_mon)
    assert set(int(float(k)) for k in h_mon) <= set(range(0, 13)), "monthly values outside 1-12"
    SCAR_OK = bool(SB51)
    if SCAR_OK:
        h_sc = hist(scar51, SB51[2020])
        print("scar-size 2020 values (Serrana box):", h_sc)
        SCAR_OK = set(int(float(k)) for k in h_sc) <= set(range(0, 9))
    print("scar-size product used as a cross-check:", SCAR_OK)
    lcol = ee.ImageCollection(LULC)
    LC_ID = max(lcol.aggregate_array("collection_id").distinct().getInfo())
    LC_YEARS = sorted(lcol.filter(ee.Filter.eq("collection_id", LC_ID)).aggregate_array("year").distinct().getInfo())
    LULC_YEAR = {y: max(v for v in LC_YEARS if v <= y) for y in YEARS}
    print(f"land cover: collection {LC_ID}, years {LC_YEARS[0]}-{LC_YEARS[-1]}; 2025 uses {LULC_YEAR[2025]}")
    def lulc_img(y):
        return ee.Image(lcol.filter(ee.Filter.eq("collection_id", LC_ID)).filter(ee.Filter.eq("year", LULC_YEAR[y]))
                        .sort("version", False).first()).select("classification")
    mun_ee = geemap.geopandas_to_ee(mun_s[["CD_MUN", "NM_MUN", "mesorregiao", "geometry"]])
    state = mun_s[["geometry"]].dissolve()
    state["geometry"] = state.geometry.simplify(0.0005)
    sc_geom = geemap.geopandas_to_ee(state).geometry()
    MAXD = NEIGH_PX * 30.0
    assert max(THRESH_M) < MAXD
""")

code(r"""
# 5. Export tasks. Rerunning starts only what is missing: tasks whose CSV is not in OUT_DIR and that are not waiting,
#    running or finished in Earth Engine. FINN records go in chunks of PTS_CHUNK records. Scars are vectorised for the
#    whole state, except in the years of SCAR_STRIP_YEARS and in years whose whole-state task failed: there, in
#    N_STRIPS longitude strips (a scar crossing a strip edge is split in two; the check year measures the effect).
TASKS = []
def ops_by_name():
    try:
        ops = ee.data.listOperations()
    except Exception:
        return {}
    out = {}
    for o in ops:
        m_ = o.get("metadata", {})
        out.setdefault(m_.get("description"), set()).add(m_.get("state"))
    return out
def busy_or_done(name):
    return (OUT_DIR / f"{name}.csv").exists() or bool(OPS.get(name, set()) & {"PENDING", "RUNNING", "SUCCEEDED"})
def start(fc, name, selectors):
    kind = name.split("_")[1]
    if (kind not in KINDS and not (kind == "scarcheck" and "scars" in KINDS)) or busy_or_done(name):
        return
    t = ee.batch.Export.table.toDrive(collection=fc, description=name, folder=DRIVE_FOLDER, fileFormat="CSV",
                                      selectors=selectors)
    t.start(); TASKS.append(t); print("started", name)
PTS_SEL = ["rid", "d_year_m", "d_win_m", "d_other_m", "lulc"]
SCAR_SEL = ["year", "area_m2", "finn_d_m", "month", "lulc", "lon", "lat"]
x0_, y0_, x1_, y1_ = mun_s.total_bounds
EDGES = np.linspace(x0_, x1_, N_STRIPS + 1)

if not MOCK:
    OPS = ops_by_name()
    area_km2 = ee.Image.pixelArea().divide(1e6)

    def dist_m(img):
        # distance (m) to the nearest non-zero pixel, on a 30 m UTM grid; capped at MAXD
        d = (img.unmask(0).gt(0).reproject(crs="EPSG:31982", scale=30).fastDistanceTransform(NEIGH_PX)
             .sqrt().multiply(30))
        return d.min(MAXD).unmask(MAXD)

    def pts_fc(df):
        return ee.FeatureCollection([ee.Feature(ee.Geometry.Point([float(r.LONGI), float(r.LATI)]),
                                                {"rid": int(r.rid), "month": int(r.month)}) for r in df.itertuples()])

    def pts_task(sub, y):
        pts = pts_fc(sub)
        d_year = dist_m(fire51.select(FB51[y]).gt(0))
        d_other = dist_m(fire51.select(FB51[y - OTHER_YEAR_LAG]).gt(0))
        mon = mon51.select(MB51[y]).unmask(0)
        lc = lulc_img(y).unmask(0).rename("lulc")
        parts = []
        for m in sorted(sub.month.unique()):
            win = mon.gte(int(m) - 1).And(mon.lte(int(m) + 1)).And(mon.gt(0))
            img = ee.Image.cat([d_year.rename("d_year_m"), dist_m(win).rename("d_win_m"),
                                d_other.rename("d_other_m"), lc])
            parts.append(img.sampleRegions(collection=pts.filter(ee.Filter.eq("month", int(m))), properties=["rid"],
                                           scale=30, projection=ee.Projection("EPSG:31982"), tileScale=16))
        return ee.FeatureCollection(parts).flatten()

    # all reducers unweighted: Earth Engine cannot combine weighted (mode) and unweighted reducers; each scar pixel
    # counts whole, so weighting would not change the result
    RED = (ee.Reducer.sum().unweighted().setOutputs(["area_m2"])
           .combine(ee.Reducer.min().unweighted().setOutputs(["finn_d_m"]))
           .combine(ee.Reducer.mode().unweighted().setOutputs(["month"]))
           .combine(ee.Reducer.mode().unweighted().setOutputs(["lulc"])))

    def scars_task(y, region, ry):
        lab = fire51.select(FB51[y]).gt(0).selfMask().toInt().rename("label")
        finn_d = dist_m(ee.Image(0).byte().paint(pts_fc(ry), 1))
        img = ee.Image.cat([lab, ee.Image.pixelArea().rename("a"), finn_d.rename("d"),
                            mon51.select(MB51[y]).unmask(0).rename("mo"), lulc_img(y).unmask(0).rename("lc")])
        vec = img.reduceToVectors(reducer=RED, geometry=region, crs=P51["crs"], crsTransform=P51["transform"],
                                  geometryType="centroid", eightConnected=True, labelProperty="label",
                                  maxPixels=1e13, tileScale=16)
        return vec.map(lambda f, y=y: f.set({"year": y,
                                             "lon": f.geometry().transform("EPSG:4326", 1).coordinates().get(0),
                                             "lat": f.geometry().transform("EPSG:4326", 1).coordinates().get(1)}))

    def strip(k):
        # longitude strip k of the state; neighbouring strips share an edge, so every pixel falls in one strip
        rect = ee.Geometry.Rectangle([float(EDGES[k]), float(y0_) - 0.01, float(EDGES[k + 1]), float(y1_) + 0.01],
                                     "EPSG:4326", False)
        return rect.intersection(sc_geom, ee.ErrorMargin(1))

    def scars_in_strips(y, prefix):
        ry = REC[REC.year == y]
        for k in range(N_STRIPS):
            mg = MAXD / 90000.0                                   # degrees of longitude beyond the strip (> MAXD)
            rk = ry[(ry.LONGI >= EDGES[k] - mg) & (ry.LONGI <= EDGES[k + 1] + mg)]
            start(scars_task(y, strip(k), rk), f"{prefix}_{y}_s{k:02d}", SCAR_SEL)

    for y in YEARS:
        # (a) municipal table
        b51 = fire51.select(FB51[y]).gt(0).unmask(0)
        bands, cols = [area_km2.multiply(b51).rename("mb51_km2")], ["mb51_km2"]
        if y in FB4:
            bands.append(area_km2.multiply(fire4.select(FB4[y]).gt(0).unmask(0)).rename("mb4_km2")); cols.append("mb4_km2")
        mon = mon51.select(MB51[y]).unmask(0)
        bands += [area_km2.multiply(mon.eq(m)).rename(f"m{m:02d}_km2") for m in range(1, 13)]
        cols += [f"m{m:02d}_km2" for m in range(1, 13)]
        if SCAR_OK and y in SB51:
            sz = scar51.select(SB51[y]).unmask(0)
            bands += [area_km2.multiply(sz.eq(k)).rename(f"sz{k}_km2") for k in range(1, 9)]
            cols += [f"sz{k}_km2" for k in range(1, 9)]
        fc = ee.Image.cat(bands).reduceRegions(collection=mun_ee, reducer=ee.Reducer.sum(), crs=P51["crs"],
                                               crsTransform=P51["transform"], tileScale=16)
        fc = fc.map(lambda f, cols=cols, y=y: ee.Feature(None, f.toDictionary(["CD_MUN", "NM_MUN", "mesorregiao"] + cols))
                    .set("year", y))
        start(fc, f"M51_mun_{y}", ["CD_MUN", "NM_MUN", "mesorregiao", "year"] + cols)

        # (b) FINN records in chunks (a year whose whole-year file exists is skipped)
        if not (OUT_DIR / f"M51_pts_{y}.csv").exists():
            ry = REC[REC.year == y].sort_values(["month", "rid"])
            for k, i0 in enumerate(range(0, len(ry), PTS_CHUNK)):
                start(pts_task(ry.iloc[i0:i0 + PTS_CHUNK], y), f"M51_pts_{y}_c{k:02d}", PTS_SEL)

        # (c) scars: whole state, or strips
        whole = f"M51_scars_{y}"
        failed = "FAILED" in OPS.get(whole, set()) and not busy_or_done(whole)
        if y in SCAR_STRIP_YEARS or failed:
            if not (OUT_DIR / f"{whole}.csv").exists():
                scars_in_strips(y, "M51_scars")
        else:
            start(scars_task(y, sc_geom, REC[REC.year == y]), whole, SCAR_SEL)
    if SCAR_CHECK_YEAR:                                           # same year whole and in strips, to measure the split
        scars_in_strips(SCAR_CHECK_YEAR, "M51_scarcheck")
    print(len(TASKS), "tasks started; files already on Drive and tasks already in Earth Engine were skipped")
""")

code(r"""
# 6. Wait for the tasks (rerun if the runtime restarted; the Earth Engine Tasks tab shows the same)
if not MOCK and TASKS:
    while True:
        st = [t.status() for t in TASKS]
        states = [s["state"] for s in st]
        print(time.strftime("%H:%M"), {s: states.count(s) for s in sorted(set(states))})
        if all(s in ("COMPLETED", "FAILED", "CANCELLED") for s in states):
            break
        time.sleep(180)
    for s in st:
        if s["state"] != "COMPLETED":
            print(s["description"], s["state"], s.get("error_message", ""))
    print("Tasks that failed: rerun cell 5 (scars of a failed year are then redone in strips; add the year to "
          "SCAR_STRIP_YEARS in cell 2 to force it).")
""")

code(r"""
# 7. Read the exports and check them
if MOCK:
    import mock_mb51
    mock_mb51.write(REC, mun_s, OUT_DIR, YEARS, parts_years=SCAR_STRIP_YEARS, pts_chunk=PTS_CHUNK,
                    edges=EDGES, check_year=SCAR_CHECK_YEAR)            # synthetic exports, same formats and parts
def read_all(prefix, n_parts=None, years=YEARS):
    # one file per year (M51_<kind>_<year>.csv) or, for a year done in parts, all its parts (M51_<kind>_<year>_<part>.csv);
    # a year with a whole-year file never mixes it with parts
    by_year = {}
    for f in sorted(glob.glob(str(OUT_DIR / f"{prefix}_*.csv"))):
        p_ = Path(f).stem.split("_")
        by_year.setdefault(int(p_[2]), {"whole": [], "parts": []})["whole" if len(p_) == 3 else "parts"].append(f)
    missing = sorted(set(years) - set(by_year))
    assert not missing, f"{prefix}: no file for {missing}; wait for the tasks or rerun cell 5"
    out, in_parts = [], []
    for y in years:
        fl = by_year[y]["whole"] or by_year[y]["parts"]
        if not by_year[y]["whole"]:
            in_parts.append(y)
            if n_parts is not None:
                assert len(fl) == n_parts(y), f"{prefix} {y}: {len(fl)} of {n_parts(y)} parts; wait or rerun cell 5"
        out += [pd.read_csv(f) for f in fl]
    if in_parts:
        print(f"{prefix}: years exported in parts: {in_parts}")
    return pd.concat(out, ignore_index=True), in_parts
n_pts = lambda y: math.ceil((REC.year == y).sum() / PTS_CHUNK)
(MUNT, _), (PTS, _) = read_all("M51_mun"), read_all("M51_pts", n_pts)
SCARS, STRIP_YEARS = read_all("M51_scars", lambda y: N_STRIPS)
SCARS["area_ha"] = SCARS.area_m2 / 1e4
ST = MUNT.groupby("year")[[c for c in ("mb51_km2", "mb4_km2") if c in MUNT]].sum(min_count=1)
ST["finn_km2"] = FINN_Y
# (i) Collection 4 totals reproduce the published comparison (a05, municipal mesh asset; here the simplified mesh)
if "mb4_km2" in ST:
    d4 = 100 * (ST.mb4_km2.reindex(MBS.index) / MBS.mb - 1)
    print("C4 state totals vs mapbiomas_state.csv (%):", d4.round(2).to_dict())
    if d4.abs().max() > 2:
        print("WARNING: C4 totals differ by more than 2% from the published values; check the asset and the mesh")
# (ii) monthly product covers the annual burned area
mon_cols = [f"m{m:02d}_km2" for m in range(1, 13)]
ST["monthly_sum_km2"] = MUNT.groupby("year")[mon_cols].sum().sum(axis=1)
print("monthly / annual C5.1 (%):", (100 * ST.monthly_sum_km2 / ST.mb51_km2).round(2).to_dict())
# (iii) scars add up to the annual burned area (state outline vs municipal mesh: small differences expected)
ST["scars_km2"] = SCARS.groupby("year").area_m2.sum() / 1e6
print("scars / annual C5.1 (%):", (100 * ST.scars_km2 / ST.mb51_km2).round(2).to_dict())
# (iv) every FINN record has distances
miss = len(set(REC.rid) - set(PTS.rid))
print(f"FINN records without distances: {miss} of {len(REC)}"); assert PTS.rid.is_unique
assert miss <= 0.001 * len(REC), "more than 0.1% of the records were not sampled"
""")

md(r"""
## Test 1. Annual series 2012-2025 and Collection 4 vs 5.1
""")

code(r"""
# 8. Annual and municipal comparison
T1 = ST[["finn_km2", "mb51_km2"] + (["mb4_km2"] if "mb4_km2" in ST else [])].copy()
T1["ratio_finn_c51"] = T1.finn_km2 / T1.mb51_km2
if "mb4_km2" in T1:
    T1["ratio_finn_c4"] = T1.finn_km2 / T1.mb4_km2
    T1["c51_vs_c4_%"] = 100 * (T1.mb51_km2 / T1.mb4_km2 - 1)
mser = MUNT.groupby(["year", "mesorregiao"]).mb51_km2.sum().unstack()
fser = REC.groupby(["year", "mesorregiao"]).AREA.sum().unstack() / 1e6
T1["serrana_%_c51"] = 100 * mser["Serrana"] / mser.sum(axis=1)
T1["serrana_%_finn"] = 100 * fser["Serrana"] / fser.sum(axis=1)
print(T1.round(2).to_string())
r = T1.ratio_finn_c51
print(f"\nFINN / C5.1: {r.min():.1f}-{r.max():.1f} (median {r.median():.1f}) in 2012-2025; 2025: {r.loc[2025]:.1f}")
if "ratio_finn_c4" in T1:
    r4 = T1.ratio_finn_c4.dropna()
    print(f"FINN / C4:   {r4.min():.1f}-{r4.max():.1f} (median {r4.median():.1f}) in 2012-2024")
    print(f"C5.1 vs C4 (2012-2024): {T1['c51_vs_c4_%'].min():+.1f}% to {T1['c51_vs_c4_%'].max():+.1f}% "
          f"(total {100 * (T1.mb51_km2.loc[:2024].sum() / T1.mb4_km2.sum() - 1):+.1f}%)")
pr, sr = stats.pearsonr(T1.finn_km2, T1.mb51_km2), stats.spearmanr(T1.finn_km2, T1.mb51_km2)
print(f"annual FINN vs C5.1 (n = {len(T1)}): Pearson r = {pr[0]:.2f} (p = {pr[1]:.3f}); Spearman rho = {sr[0]:.2f} "
      f"(p = {sr[1]:.3f})")
print(f"Serrana share 2012-2025: C5.1 {100 * mser['Serrana'].sum() / mser.values.sum():.1f}%, "
      f"FINN {100 * fser['Serrana'].sum() / fser.values.sum():.1f}%; 2025: C5.1 {T1['serrana_%_c51'].loc[2025]:.1f}%, "
      f"FINN {T1['serrana_%_finn'].loc[2025]:.1f}%")
fm = (REC.groupby(["year", "CD_MUN"]).AREA.sum() / 1e6).rename("finn_km2").reset_index()
M1 = MUNT[["year", "CD_MUN", "mb51_km2"]].merge(fm, on=["year", "CD_MUN"], how="left").fillna({"finn_km2": 0.0})
def _sp(g):
    r_ = stats.spearmanr(g.finn_km2, g.mb51_km2)
    return pd.Series({"rho": r_[0], "p": r_[1], "n": len(g)})
SP = pd.DataFrame({y: _sp(g) for y, g in M1.groupby("year")}).T
print("\nmunicipal Spearman (n = 295 per year):", SP.rho.round(2).to_dict())
T1.to_csv(OUT_DIR / "oscar_T1_annual_state.csv"); SP.to_csv(OUT_DIR / "oscar_T1_municipal_spearman.csv")
""")

md(r"""
## Test 2. Scar size

Classes set by the nominal area that FINN gives each detection: a scar smaller than 14 ha is smaller than one VIIRS
detection, and one smaller than 100 ha is smaller than one MODIS detection. Shares of burned area are the relevant
quantity for the area term; shares of scars describe how many fires are small. Scars are the mapped ones: those of
1.4 ha or less were removed by MapBiomas, and scars that Landsat missed are absent.
""")

code(r"""
# 9. Scar size distribution (own vectorisation, 8-connected) and the MapBiomas scar-size product
pts_sc = gpd.GeoDataFrame(SCARS, geometry=gpd.points_from_xy(SCARS.lon, SCARS.lat), crs=4326).to_crs(31982)
j = gpd.sjoin_nearest(pts_sc, mun_s[["CD_MUN", "mesorregiao", "geometry"]].to_crs(31982), how="left")
j = j[~j.index.duplicated(keep="first")]                 # a scar centroid on a border keeps one municipality
SC2 = SCARS.assign(mesorregiao=j.mesorregiao.values, lc_group=SCARS.lulc.map(mo.lulc_group))
T2_all = mo.scar_size_table(SC2.assign(period="2012-2025"), by="period")
T2_year = mo.scar_size_table(SC2, by="year")
T2_meso = mo.scar_size_table(SC2, by="mesorregiao")
T2_lc = mo.scar_size_table(SC2, by="lc_group")
T2_2025 = mo.scar_size_table(SC2[SC2.year == 2025], by="mesorregiao")
pd.set_option("display.width", 250)
for name, t in (("all years", T2_all), ("by year", T2_year), ("by mesoregion", T2_meso),
                ("by land cover", T2_lc), ("2025 by mesoregion", T2_2025)):
    print(f"\n{name}:\n", t.round(1).to_string(index=False))
a = T2_all.iloc[0]
print(f"\n2012-2025: {a.scars:,} scars, {a.burned_km2:.0f} km2; median scar {a.median_ha:.1f} ha, area-weighted median "
      f"{a.area_weighted_median_ha:.1f} ha; {a['area_% ' + mo.SIZE_LABELS[0]]:.1f}% of the burned area in scars < 14 ha "
      f"and {a['area_% ' + mo.SIZE_LABELS[0]] + a['area_% ' + mo.SIZE_LABELS[1]]:.1f}% in scars < 100 ha")
own = pd.cut(SC2.area_ha, [0, 10, 250, np.inf], right=False, labels=["< 10 ha", "10-250 ha", ">= 250 ha"])
own_sh = 100 * SC2.groupby(own, observed=False).area_ha.sum() / SC2.area_ha.sum()
sz_cols = [c for c in MUNT if c.startswith("sz")]
if sz_cols:
    prod = MUNT[sz_cols].sum()
    prod_sh = pd.Series({"< 10 ha": prod.get("sz1_km2", 0), "10-250 ha": prod.get("sz2_km2", 0),
                         ">= 250 ha": prod[[c for c in sz_cols if c not in ("sz1_km2", "sz2_km2")]].sum()})
    prod_sh = 100 * prod_sh / prod.sum()
    print("\nshare of burned area by MapBiomas size class, own vectorisation vs scar-size product (%):")
    print(pd.DataFrame({"own (8-connected)": own_sh, "MapBiomas product": prod_sh}).round(1).to_string())
for nm, t in (("year", T2_year), ("meso", T2_meso), ("landcover", T2_lc), ("2025_meso", T2_2025), ("all", T2_all)):
    t.to_csv(OUT_DIR / f"oscar_T2_scars_by_{nm}.csv", index=False)
# effect of the strips: the check year vectorised for the whole state and in strips
if STRIP_YEARS:
    print(f"\nyears whose scars were vectorised in {N_STRIPS} strips: {STRIP_YEARS}")
    chk_files = sorted(glob.glob(str(OUT_DIR / f"M51_scarcheck_{SCAR_CHECK_YEAR}_s*.csv")))
    if SCAR_CHECK_YEAR and len(chk_files) == N_STRIPS and SCAR_CHECK_YEAR not in STRIP_YEARS:
        cs = pd.concat([pd.read_csv(f) for f in chk_files], ignore_index=True).assign(
            area_ha=lambda d: d.area_m2 / 1e4)
        both = pd.concat([mo.scar_size_table(SC2[SC2.year == SCAR_CHECK_YEAR].assign(v="whole state"), by="v"),
                          mo.scar_size_table(cs.assign(v=f"{N_STRIPS} strips"), by="v")])
        print(f"strip check, {SCAR_CHECK_YEAR}:\n", both.round(2).to_string(index=False))
        both.to_csv(OUT_DIR / "oscar_T2_strip_check.csv", index=False)
    else:
        print("strip check not available yet: the M51_scarcheck files are missing")
""")

md(r"""
## Test 3. Season of burning

MapBiomas dates each burned pixel by the month of the Landsat image with the lowest NBR of the year, which comes after
the fire (16-day revisit per satellite, clouds), so its peak can be shifted towards later months than the FINN
detections.
""")

code(r"""
# 10. Monthly shares of burned area (MapBiomas C5.1) and of FINN area and records, by mesoregion, 2012-2025
import matplotlib.pyplot as plt
mon_long = MUNT.melt(id_vars=["year", "CD_MUN", "mesorregiao"], value_vars=mon_cols, var_name="m", value_name="km2")
mon_long["month"] = mon_long.m.str[1:3].astype(int)
R3 = REC.assign(one=1.0)
rows = {}
for lab, f in (("Santa Catarina", lambda d: d.assign(g="Santa Catarina")), ("meso", lambda d: d.assign(g=d.mesorregiao))):
    mb = mo.monthly_shares(f(mon_long), "km2", by="g")
    fa = mo.monthly_shares(f(R3), "AREA", by="g")
    fr = mo.monthly_shares(f(R3), "one", by="g")
    for g in mb.index:
        rows[g] = (mb.loc[g], fa.loc[g], fr.loc[g])
T3 = []
for g, (mb, fa, fr) in rows.items():
    rho = stats.spearmanr(mb.values, fa.values)[0]
    T3.append({"region": g, "peak_month_mapbiomas": int(mb.idxmax()), "peak_month_finn_area": int(fa.idxmax()),
               f"share_% {SEASON[0]}-{SEASON[-1]} mapbiomas": mb[list(SEASON)].sum(),
               f"share_% {SEASON[0]}-{SEASON[-1]} finn_area": fa[list(SEASON)].sum(),
               f"share_% {SEASON[0]}-{SEASON[-1]} finn_records": fr[list(SEASON)].sum(),
               "share_% Aug-Oct mapbiomas": mb[[8, 9, 10]].sum(), "share_% Aug-Oct finn_area": fa[[8, 9, 10]].sum(),
               "spearman_monthly_shares": rho})
T3 = pd.DataFrame(T3)
print(T3.round(1).to_string(index=False))
MS = pd.concat({g: pd.DataFrame({"mapbiomas_area_%": v[0], "finn_area_%": v[1], "finn_records_%": v[2]})
                for g, v in rows.items()}, names=["region", "month"])
MS.to_csv(OUT_DIR / "oscar_T3_monthly_shares.csv"); T3.to_csv(OUT_DIR / "oscar_T3_season_summary.csv", index=False)
fig, axs = plt.subplots(1, len(rows), figsize=(2.4 * len(rows), 2.6), sharey=True)
for ax, (g, (mb, fa, fr)) in zip(axs, rows.items()):
    ax.plot(range(1, 13), fa.values, color="#6b6b6b", lw=2, label="FINN area")
    ax.plot(range(1, 13), mb.values, color="#2a78d6", lw=2, label="MapBiomas C5.1")
    ax.set_title(g, fontsize=8); ax.set_xticks([1, 4, 7, 10]); ax.tick_params(labelsize=7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axs[0].set_ylabel("share of 2012-2025 total (%)", fontsize=8); axs[0].legend(fontsize=7, frameon=False)
fig.tight_layout(); fig.savefig(OUT_DIR / "oscar_T3_monthly_shares.png", dpi=200); plt.show()
""")

md(r"""
## Test 4. Spatial agreement

For each FINN record: is there a burned pixel mapped by MapBiomas within the nominal FINN radius (sqrt(AREA/pi): about
200 m for a VIIRS detection and 560 m for a MODIS detection), within 500 m, 1 km and 2 km, in the same year, in the same
year within one month, and in the map two years earlier? The last one is a control: burned land of another year is
near FINN records where fires recur, so only the excess of the same year over the control reflects the same fires.
For each mapped scar: is there a FINN record of the same year within these distances, and, as a control, a FINN record
of another year (distances from the scar centroid)? Records on masked classes
(soybean, temporary crops and others) cannot match a mapped scar and are listed apart.
""")

code(r"""
# 11. Distances FINN <-> MapBiomas C5.1
P4 = REC[["rid", "year", "month", "AREA", "r_nom_m", "GENVEG", "mesorregiao"]].merge(PTS, on="rid", how="inner")
P4["lc_group"] = P4.lulc.map(mo.lulc_group)
P4["masked_class"] = P4.lc_group.str.endswith("(masked)")
T4_rec = mo.colocation_table(P4.assign(period="2012-2025"), THRESH_M, by="period")
T4_area = mo.colocation_table(P4.assign(period="2012-2025"), THRESH_M, by="period", weight="AREA")
T4_meso = mo.colocation_table(P4, THRESH_M, by="mesorregiao")
T4_lc = mo.colocation_table(P4, THRESH_M, by="lc_group")
T4_year = mo.colocation_table(P4, THRESH_M, by="year")
T4_veg = mo.colocation_table(P4, THRESH_M, by="GENVEG")
for name, t in (("records", T4_rec), ("FINN area", T4_area), ("by mesoregion", T4_meso),
                ("by land cover under the record", T4_lc), ("by year", T4_year), ("by FINN GENVEG", T4_veg)):
    print(f"\n{name} (% within the distance):\n", t.round(1).to_string(index=False))
x = T4_rec.iloc[0]
for t in ["own"] + THRESH_M:
    print(f"within {t if t == 'own' else str(t) + ' m'}: same year {x[f'd_year_m <= {t}']:.1f}%, same year +-1 month "
          f"{x[f'd_win_m <= {t}']:.1f}%, map of year - {OTHER_YEAR_LAG} (control) {x[f'd_other_m <= {t}']:.1f}%, "
          f"excess {x[f'd_year_m <= {t}'] - x[f'd_other_m <= {t}']:.1f} points")
print(f"records on classes masked by MapBiomas: {100 * P4.masked_class.mean():.1f}% "
      f"(FINN area {100 * P4.AREA[P4.masked_class].sum() / P4.AREA.sum():.1f}%)")
SC2["size_class"] = mo.size_class(SC2.area_ha)
T4_scar = mo.scar_detection_table(SC2, THRESH_M)
# control for the scars: distance from each scar centroid to the nearest FINN record of the same year and of year - 2
# (year + 2 for the first two years). FINN records are dense where fires recur, so a record near a small scar can be
# chance; only the excess of the same year over the other year reflects detection of that fire.
from scipy.spatial import cKDTree
from pyproj import Transformer
tr_ = Transformer.from_crs(4326, 31982, always_xy=True)
rx_, ry_ = tr_.transform(REC.LONGI.to_numpy(), REC.LATI.to_numpy())
trees_ = {y: cKDTree(np.c_[rx_[REC.year.to_numpy() == y], ry_[REC.year.to_numpy() == y]]) for y in YEARS}
sx_, sy_ = tr_.transform(SC2.lon.to_numpy(), SC2.lat.to_numpy())
d_same_, d_other_ = np.full(len(SC2), np.nan), np.full(len(SC2), np.nan)
for y in YEARS:
    pos = np.nonzero(SC2.year.to_numpy() == y)[0]
    if len(pos) == 0:
        continue
    yo = y - OTHER_YEAR_LAG if (y - OTHER_YEAR_LAG) in trees_ else y + OTHER_YEAR_LAG
    xy = np.c_[sx_[pos], sy_[pos]]
    d_same_[pos], d_other_[pos] = trees_[y].query(xy)[0], trees_[yo].query(xy)[0]
SC2["finn_dc_same_m"], SC2["finn_dc_other_m"] = d_same_, d_other_
T4_scar_ctrl = mo.scar_control_table(SC2, THRESH_M)
print("\nscars with a FINN record within the distance of the scar centroid, same year vs another year (control):\n",
      T4_scar_ctrl.round(1).to_string(index=False))
T4_scar_meso = pd.concat({m_: mo.scar_detection_table(g, THRESH_M) for m_, g in SC2.groupby("mesorregiao")},
                         names=["mesorregiao"]).reset_index(level=0)
print("\nscars with a FINN record of the same year within the distance, by scar size:\n",
      T4_scar.round(1).to_string(index=False))
print("\nby mesoregion:\n", T4_scar_meso.round(1).to_string(index=False))
for nm, t in (("records", T4_rec), ("area", T4_area), ("meso", T4_meso), ("landcover", T4_lc), ("year", T4_year),
              ("genveg", T4_veg), ("scars", T4_scar), ("scars_meso", T4_scar_meso), ("scars_control", T4_scar_ctrl)):
    t.to_csv(OUT_DIR / f"oscar_T4_{nm}.csv", index=False)
""")

code(r"""
# 12. Summary for the manuscript and the reply to the co-author (numbers only; wording is the authors')
lines = []
lines.append(f"Test 1. FINN/MapBiomas C5.1 area {r.min():.1f}-{r.max():.1f} (median {r.median():.1f}), 2012-2025; "
             f"2025 {r.loc[2025]:.1f}; annual Pearson r {pr[0]:.2f}, Spearman {sr[0]:.2f}; municipal Spearman "
             f"{SP.rho.min():.2f}-{SP.rho.max():.2f}.")
if "c51_vs_c4_%" in T1:
    lines.append(f"Collection 5.1 vs 4, 2012-2024: {T1['c51_vs_c4_%'].min():+.1f}% to {T1['c51_vs_c4_%'].max():+.1f}% by year.")
lines.append(f"Test 2. {a['area_% ' + mo.SIZE_LABELS[0]]:.1f}% of the mapped burned area in scars < 14 ha, "
             f"{a['area_% ' + mo.SIZE_LABELS[0]] + a['area_% ' + mo.SIZE_LABELS[1]]:.1f}% in scars < 100 ha; median scar "
             f"{a.median_ha:.1f} ha (area-weighted {a.area_weighted_median_ha:.1f} ha); {a.scars:,} scars 2012-2025.")
s0 = T3[T3.region == "Santa Catarina"].iloc[0]
ts = T4_scar.set_index("size_class").reindex(mo.SIZE_LABELS)
lines.append(f"Test 3. State peak month MapBiomas {s0.peak_month_mapbiomas}, FINN area {s0.peak_month_finn_area}; "
             f"share in months {SEASON[0]}-{SEASON[-1]}: MapBiomas {s0[f'share_% {SEASON[0]}-{SEASON[-1]} mapbiomas']:.1f}%, "
             f"FINN area {s0[f'share_% {SEASON[0]}-{SEASON[-1]} finn_area']:.1f}%; Spearman of monthly shares "
             f"{s0.spearman_monthly_shares:.2f}.")
lines.append(f"Test 4. FINN records within their nominal radius of a scar of the same year {x['d_year_m <= own']:.1f}% "
             f"(control {x['d_other_m <= own']:.1f}%); within 1 km {x['d_year_m <= 1000']:.1f}% (control "
             f"{x['d_other_m <= 1000']:.1f}%). Scars < 14 ha with a FINN record within 1 km: "
             f"{ts.loc[mo.SIZE_LABELS[0], 'scars_% FINN <= 1000 m']:.1f}%; scars >= 100 ha: "
             f"{ts.loc[mo.SIZE_LABELS[2], 'scars_% FINN <= 1000 m']:.1f}%.")
tc = T4_scar_ctrl.set_index("size_class").reindex(mo.SIZE_LABELS)
lines.append(f"Test 4, scar control (centroid, 1 km): scars < 14 ha {tc.loc[mo.SIZE_LABELS[0], 'same year <= 1000 m']:.1f}% "
             f"vs {tc.loc[mo.SIZE_LABELS[0], 'other year <= 1000 m']:.1f}% with FINN records of year +-{OTHER_YEAR_LAG} "
             f"(excess {tc.loc[mo.SIZE_LABELS[0], 'excess 1000 m']:.1f} points); scars >= 100 ha "
             f"{tc.loc[mo.SIZE_LABELS[2], 'same year <= 1000 m']:.1f}% vs {tc.loc[mo.SIZE_LABELS[2], 'other year <= 1000 m']:.1f}% "
             f"(excess {tc.loc[mo.SIZE_LABELS[2], 'excess 1000 m']:.1f} points).")
txt = "\n".join(lines)
print(txt)
(OUT_DIR / "oscar_summary.txt").write_text(txt + "\n", encoding="utf-8")
print("\nfiles in", OUT_DIR, ":", sorted(p.name for p in OUT_DIR.glob("oscar_*")))
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}}
nbf.write(nb, OUT)
print("written", OUT, len(cells), "cells")
