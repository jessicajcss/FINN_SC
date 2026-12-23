# Independent checks: Sentinel-2 burned area and TROPOMI CO (`validation_S2_TROPOMI.ipynb`)

Written in December 2026 to give the ES&T manuscript a high-resolution burned-area reference and an atmospheric
constraint. The authors ran the notebook from 12 Dec 2026 on, and the dated sections below keep the record of each
step.

**Where the results are reported (ES&T manuscript and Supporting Information).** Part A:
Section S31 (user's accuracy of MapBiomas Fire and agreement between interpreters at sampled points). Part C: Methods
and Results "Sentinel-2 Check", Figure 7 and Section S32 (FINN area against the burned area in 1 km cells). Part B:
Section S33 (TROPOMI CO columns, reported as a detection limit). Files behind each table: `docs/results_map.md`.
A handbook that explains each concept and each check, with the results, is in `docs/validation_handbook.html`.

* **Part A** (design v3 since 12 Dec 2026; the automatic Sentinel-2 map of the first two designs is described in the
  dated sections below) labels, blind, points inside a stratified sample of FINN records and a sample of MapBiomas Fire
  C5.1 burned pixels on filmstrips of the clear Sentinel-2 images around their dates, and estimates the share of the
  FINN area that burned, the MapBiomas user's accuracy and the share of the burned FINN area MapBiomas did not map.
* **Part B** compares TROPOMI CO columns upwind and downwind of a wind-aligned box over Serrana with the column
  difference implied by FINN and by GFAS v1.2 (mass balance with the ERA5 boundary-layer-mean wind, read from the
  Earth Engine catalog since 12 Dec 2026; flat and
  GOES-16 FRP diurnal profiles). It first estimates the noise on days without fire and reports how many days are
  informative; a scaling factor is reported only for inventories with at least 10 informative days.
* **Part C** (since 13 Dec 2026) compares the FINN area with the burned area seen on the clear Sentinel-2 images of
  June–November in a stratified sample of 1 km cells (90 per year, 2020–2022), with 25 labeled points per cell and a
  two-phase estimator (`partC_results/`).

## Files

| File | Role |
|---|---|
| `validation_S2_TROPOMI.ipynb` | the notebook (Colab; Earth Engine exports to Drive, ERA5 included) |
| `valmath.py` | every formula (indices, stratified and Olofsson estimators, boundary-layer wind, mass balance, overpass timing); the notebook writes the same text with `%%writefile` |
| `mock_inputs.py` | synthetic inputs with a known answer, used when `MOCK = True` |
| `build_validation_nb.py` | rebuilds the notebook from its cell texts and `valmath.py` |
| `run_mock.py` | runs the notebook cells with `MOCK = True` outside Jupyter |
| `../../tests/test_valmath.py` | checks of `valmath.py` against synthetic cases (24 on 22 Dec 2026; the first 13: plume and area-source mass balance recovered within 3%, stratified ratio unbiased, Olofsson area unbiased, boundary-layer wind, overpass timing, units) |

## Inputs (repository paths; copy them to `FINN_SC_validation_inputs/` on Drive for Colab)

`data/derived/finn_sc_records_2003_2025.csv.gz`, `results/tables/recurrence_grid_2km.csv`,
`data/external/gfas_v12_CO_daily_cells_2018_2025.csv.gz` (written by `tools/gfas_box_co_cells.py` from the a25 GFAS
box files), `data/external/sc_municipios_2024_atributos.csv`, `gee/SC_municipios_2024_simplified.gpkg`.

## Mock run (11 Dec 2026, Python 3.13, pandas, xarray; no Earth Engine)

`python run_mock.py validation_S2_TROPOMI.ipynb` in a folder holding `valmath.py` and `mock_inputs.py`:
all cells run. With record CO scaled up (`MOCK_CO_SCALE_T=300`), the TROPOMI part recovered the scaling used to
build the synthetic columns: FINN slope 0.51 (95% 0.44-0.56) for a true 0.5, GFAS 1.44 (1.18-1.64) for a true
0.5/0.35 = 1.43, flat profile. With the default scaling the synthetic signal stays below the noise and no day is
informative, which is the behaviour expected for small fires. The Sentinel-2 part recovered the synthetic truth
within its intervals (FINN/Sentinel-2 1.04, 95% 0.70-1.89, truth 1.22).

## Choices that are assumptions (all set in the parameter cell)

dNBR threshold 0.10 and 30-day reference (Key and Benson 2006 give scene-dependent ranges); reference NBR >= 0.10;
Cloud Score+ `cs_cdf` >= 0.60; box 120 x 120 km with 30 km strips and 40 km margins; wind >= 2 m/s; strips at least
half covered; days with > 10% of the box GFAS CO outside the state removed; null days below 2% of the fire-season
90th percentile of both inventories; informative if the implied difference exceeds 2 SD of the null days; FINN DAY
read as a UTC day (its time reference is not documented).

## Earth Engine memory fix (11 Dec 2026, afternoon)

The first real run failed in A2 with "User memory limit exceeded" (tasks A_s2_cells_2019-2023). That limit is Earth
Engine's memory per computation; it has nothing to do with space on Google Drive. All sampled cells of a year were
computed as one image (one Sentinel-2 collection for the whole state, a 30-day median for every image, one quality
mosaic). Now:

* A2 computes each 2 km cell on its own (`FeatureCollection.map`), from the Sentinel-2 images that cover that cell
  only, with `reduceRegion(tileScale=4)`, and exports 30 cells per task (`A_s2_cells_<year>_<k>.csv`); rerunning the
  cell starts only the tasks whose file is not yet on Drive. Empty collections are handled with a fully masked image,
  so a cell without clear observations gives zero burned area and n_obs = 0 instead of an error.
* A4 draws the labelling points with export tasks (`A_label_points_<year>_<group>.csv`) from a mosaic of the
  per-cell maps; a second run of the cell writes `A_labels_to_fill.csv`.
* B4 computes the GOES-16 hourly FRP sums with one export task per year (`B_goes16_hourly_<year>.csv`) instead of 48
  interactive requests over about 4,000 images each.

Method, parameters and estimators are unchanged; the mock run and `tests/test_valmath.py` (13 passed) still pass.

## Sentinel-2 map rule v2 and ERA5 queue (12 Dec 2026)

* The first real run of Part A (rule v1: each image against the median of the 30 days before it, largest drop of the
  year above 0.10) flagged about 85-90% of the sampled area as burned in every year (A5: e.g. 2019, 85,000 km2 against
  1,000-2,000 km2 in FINN and 100-300 km2 in MapBiomas). The largest of about a hundred noisy single-image differences
  almost always exceeds 0.10 (haze, residual clouds, harvests). Its files (`A_s2_cells_*`, `A_label_points_*`,
  `A_labels_to_fill.csv`) are not used.
* Rule v2 (`MAP_RULE = "v2"`, file names carry the tag): for each image date, the median NBR of the 30 days before it
  against the median of the 30 days from it on (composites rather than single scenes; Parks et al. 2018, Remote Sens.
  10, 879, doi:10.3390/rs10060879), at least two clear observations in each window, threshold 0.10, burned patches of
  fewer than 4 pixels dropped. A pilot of two cells per stratum runs interactively before the export tasks and stops the
  run if the map flags more than 10% of the forest and crop pilot cells; A3 prints the mapped share by group.
* B3 submits all ERA5 requests at once (`ecmwf.datastores.Client.submit`) and keeps their ids in
  `era5/era5_requests.json`; asked one after another, each request had waited about two hours in the queue.

## Part A, design v3 (12 Dec 2026, afternoon)

The pilot of rule v2 (two cells per stratum, 2021) still mapped 23-94% of the cells as burned (MapBiomas: 0-0.35%):
the largest 30-day drop of NBR in a year responds to harvests, seasonal change and terrain as well as fire, so no
automatic Sentinel-2 map is used any more. Part A now labels points directly on the Sentinel-2 images:

* FINN sample: MODIS+VIIRS records of 2019-2023 in the frame cells, 20 per land-cover group and year (300), one point
  uniformly distributed in each record's nominal circle (`valmath.point_in_circle`).
* MapBiomas sample: 40 MapBiomas Fire Collection 5.1 burned pixels per year (200), export tasks `A_mb_points_<year>`.
* Filmstrips of the clear images (Cloud Score+ at the point >= 0.60) from 30 days before to 45 days after the date,
  labels 1 / 0 / blank, both samples mixed and blind (`A_labels_v3_to_fill.csv` -> `A_labels_v3.csv`).
* Estimates: share of the FINN area that burned (combined ratio estimator), MapBiomas user's accuracy (years weighted
  by MapBiomas area), share of the burned FINN area not mapped by MapBiomas; bootstrap inside strata
  (`A_results_v3.csv`). Mock run recovers the synthetic truth (0.275 for 0.26; 0.837 for 0.85; 0.699 for 0.70);
  `tests/test_valmath.py` 15 passed.

## ERA5 from Earth Engine (12 Dec 2026, evening)

The Climate Data Store did not deliver the ERA5 pressure levels in useful time: asked one after another, each monthly
request waited about two hours in the queue; asked together, most were rejected and the loop of B3 kept resubmitting
them (run of 12 Dec: 75 rejected, 1 accepted, 8 of 84 files after several hours). B3 now reads ERA5 from the Earth
Engine catalog (`ECMWF/ERA5/HOURLY`, 1940 onwards, 27,830 m pixels; `ECMWF/ERA5/HOURLY_PRESSURE_LEVELS` starts only
in June 2026), one export task per year (`B_era5_<year>.csv`, box means over the 60 km circle at the two whole hours
around the overpass). No CDS account or token is needed and the queue is gone.

* Change of method: that catalog holds winds at 10 m, 100 m, 850 hPa and 500 hPa only. The boundary-layer mean wind
  is now the pressure-weighted mean of the 100 m and 850 hPa winds up to the ERA5 boundary-layer height
  (`valmath.pbl_mean_wind`, unchanged weighting), against twelve levels (1000-700 hPa) before. The height of 850 hPa
  above ground comes from the hypsometric equation (scale height from the mean of the 2 m and 850 hPa temperatures);
  the level is dropped when below ground. `pbl_mean_wind` now extrapolates ln p above the highest level when the
  boundary layer reaches above it (new test; `tests/test_valmath.py` 16 passed).
* Field means first, then the boundary-layer mean (before: the mean was taken over the grid points' own
  boundary-layer winds).
* Sensitivity check: `WIND_LEVEL = "100m"` uses the 100 m wind alone; outputs carry the suffix `_100m`.
* Mock run (synthetic ERA5 table in the export layout): all cells run; with `MOCK_CO_SCALE_T=300` the FINN slope is
  0.52 (95% 0.47-0.59) for a true 0.5, flat profile.
* The `era5_*.nc` files already downloaded from the CDS are not used.

## A3 rerun fix (12 Dec 2026, 15:30)

Running A3 a second time in the same session (to resume the filmstrip URLs, as the cell invites) merged the land cover
into the MapBiomas points twice (`lc_x`, `lc_y`) and stopped with `AttributeError: 'DataFrame' object has no attribute
'lc'`. A3 now drops `lc` before the merge (`validate="m:1"`). Mock run with A3 executed twice gives the same estimates.
With the previous notebook, running A2 again before A3 has the same effect (A2 reads the points from Drive again).

## A3 filmstrip fix (12 Dec 2026, 15:40)

First real run of the A3 loop: `AttributeError: 'Feature' object has no attribute 'visualize'`. In the Python client,
`Collection.distinct` is declared to return a `FeatureCollection` (earthengine-api 1.7.56, `ee/collection.py`), so the
following `map` handed `ee.Feature` objects to the lambda. A3 now casts the result back
(`ee.ImageCollection(col.distinct("day"))`); `sort` and `limit` keep the class. The mock does not reach Earth Engine,
so this line was checked against the client source only.

## Filmstrips saved as PNG, labelling page (12 Dec 2026, evening)

Check of the first complete A3 runs (the first author's notebooks "(5)" and "(6)", Drive folder downloaded to
`INVENTORY/wildfire/notebooks/outputs/validation/`):

* 492 points (300 FINN, 20 per land-cover group and year; 192 MapBiomas). Eight of the 200 exported MapBiomas points
  fall in cells dominated by 'other' (2020: 4, 2022: 1, 2023: 3) and are left out by design; the log said "0 of 192"
  because A3 had run twice. A3 now starts from the exported points every time (`PM_RAW`), so the log is right on reruns.
* FINN points lie inside their nominal circles (max distance/radius 1.00; mean of (d/r)^2 0.515, 0.5 expected for a
  uniform point). FINN anchors equal the record dates.
* Clear images per point: median 8 (1-18); one point (FINN, crops and pasture, 2021) has fewer than two.
* The two `A_labels_v3_to_fill` files (two runs) hold the same points, order, dates and image counts; only the URLs
  differ. One URL of each set, opened a few hours after the runs, answered HTTP 401 "Invalid token":
  the thumbnail URLs stopped working within hours (the API page does not state a lifetime), so a CSV of URLs cannot
  carry several hours of labelling.
* Blinding: the point ids in `A_labels_v3_to_fill.csv` start with F (FINN) or M (MapBiomas), so labelling in that file
  would show the source.

Changes: A3 saves every filmstrip as a PNG in `A_filmstrips_v3/` right after Earth Engine makes it, and makes again
only the PNGs that are missing (with the existing `A_labels_v3_to_fill.csv`, all of them, about 3-4 s per point); if
the clear dates of a point changed, the table is updated so frames and dates match. New cell A3b writes
`A_labelling_v3.html`, one self-contained page: frames laid out in rows with the date under each, a running number
instead of the point id, keys 1 / 0 / 9 (cannot tell) and arrows, answers kept in the browser, Export CSV
(`A_labels_v3.csv`: point_id, label 1/0/blank, answer 1/0/9/blank) and Import to resume. A4 checks that labels are 1,
0 or blank. Mock: synthetic PNGs in both layouts; page tested in headless Chromium (keys, reload, export, import; no
point id visible). Part B outputs recomputed independently from `B_days.csv` (same null days, SD and counts).

## Part A results (13 Dec 2026)

Labels of the two interpreters, adjudication, final label sets, scripts and outputs of Part A are in `partA_results/`
(see its README). They feed Section S31 of the Supporting Information.

## Part C, 1 km cells over the fire season (13 Dec 2026)

**Why.** On 13 Dec the first author pointed out that a detection of 375 m (VIIRS) to 1 km (MODIS) cannot be checked with one point
inside a circle of the record's area. The data confirm it. FINN v2.5 splits each daily polygon of overlapping detections
into Voronoi pieces, one per detection, and then by land cover (Wiedinmyer et al. 2023, sect. 2.2). Of the sampled
records, 71% are pieces of a larger polygon (median 2 pieces, up to 36), and in 62% of the polygons with more than one
record all pieces share one coordinate, so the circle is not where FINN puts its area. The FINN share of Part A (0.104;
FINN area / burned land in the circles 9.6) is withdrawn. Its MapBiomas results (user's accuracy 0.651; burned land
mapped by MapBiomas 0.090) and the agreement between interpreters stand. Design chosen by the first author: 1 km cells over June to
November, 2020, 2021 and 2022. A note at the start of Part A says the same; cells A1-A4 are unchanged.

**Cells.** C1: 1 km cells of UTM 22S entirely inside the State and the FINN area of each cell in the season (census).
C2: Earth Engine export of the MapBiomas Fire C5.1 burned fraction of each cell in the season (`C_mb_cells_<year>.csv`;
the cell centre comes from the exported geometry and the cell stops if a point is not a centre). C3: stratum of every
cell (S1 FINN and MapBiomas, S2 FINN only, S3 MapBiomas only, S4 within 2 cells of S1-S3, S5g far grassland or pasture,
S5o far other) in `C_strata_<year>.csv.gz` and `C_population.csv`. C3b: random sample of `N_C` cells per stratum and year
in random order (`C_cells_key.csv`, `C_design.json`), drawn once. C4: daily Sentinel-2 mosaics with Cloud Score+ over
the cell >= 0.60, drawn in UTM with the cell outline and 25 points (5 x 5, 200 m apart), saved as PNG
(`C_filmstrips/`), dates in `C_cells_dates.csv`, MapBiomas month at the points in `C_points_mb.csv`. C4b: one labelling
page per year (`C_labelling_<year>.html`; click a point to cycle 0, 1, 9; export `C_labels_<year>.csv`). C5: burned
fraction of each cell, stratified totals of burned area (all cells; S1-S2; S3-S4; S5), FINN area / Sentinel-2 burned
area by year and for the three years, per-stratum table with the exact interval of the share of cells with any burned
point, MapBiomas omission and commission at the points, sensitivity to the longest gap between clear days
(`C_results.csv`, `C_by_stratum.csv`, `C_mapbiomas_errors.csv`, `C_results_gap.csv`, `C_cells_estimates.csv`). C6:
agreement with a second interpreter (`C_labels_<year>_B.csv`) and totals with those labels. An adjudicated file
`C_labels_<year>_adj.csv` replaces the first interpreter's file in C5 when it exists.

**Run order in Colab.** Cells 1-4, C1, C2 (starts three export tasks), C2 again when the tasks finish, C3 (prints N per
stratum), set `N_C`, C3b, C4 (long, resumable), C4b, labelling, C5, C6.

**Checks (container, 13 Dec).** `tests/test_valmath.py`: 22 passed, also on the authors' computer (new tests for
`grid_points`, `cell_burned_fraction`, `max_gap_days`, the stratified total of cells, `clopper_pearson`,
`cohen_kappa`). Whole notebook on the mock (`run_mock.py`; Part C on synthetic 2020-2021 cells). Labelling page in
headless Chromium: click cycle, done, all 0, export, import; page marks drawn with the same geometry as the rings sit
on them. Monte Carlo on the mock (`mc_partC.py`, the notebook's own C3b and C5 code, new sample and labels in each
redraw, 200 bootstrap replicates): with the default allocation (S4 10, S5g 10, S5o 6 cells per year; 200 redraws)
the mean estimate was 454.8 km2 (Monte Carlo SE 9.7) for an expected 455.4 in 2020 and 415.9 (8.7) for 410.0 in 2021,
but the 95% interval held the expected value in only 87% and 85% of the redraws, because S4 (many cells, rare scars)
often had no burned point among its 10 cells. With S4 25, S5g 15 and S5o 15 (150 redraws) the means were 454.5 (6.8)
and 408.6 (6.6) and the intervals held the expected value in 95% and 93% of the redraws. The mock draws points
independently at fixed rates, so these numbers show the mechanism; real scars cluster, which widens the intervals.

**Not checked without Earth Engine.** The thumbnail `crs` parameter (C4 prints the frame size of the first PNG and warns
when frames are not square), the export geometry of C2 (checked by an assertion when the files are read), and the daily
mosaic with the Cloud Score+ link.

## Part C strata split and allocation (13 Dec 2026, evening)

The first C3 run (first author, 13 Dec) gave 93,944 cells per year, 90% of them in S4 and S5o, and 74-77% of the
season's FINN area in S2 (cells without MapBiomas burned area). With the allocation of the afternoon one burned point
would weigh 201 km2 (S4) and 230 km2 (S5o) in the State total. Decided with the first author before any cell was drawn:
the main comparison is the FINN area against the land burned in the cells with FINN area and the cells next to them
(where the scar of a detection near a cell edge can lie); the State total is secondary; about 90 cells per year. C3 now
splits S3 and S4 by adjacency to a cell with FINN area (S3a, S3b, S4a, S4b; `valmath.chebyshev_dilate`), writes `_v2`
files and checks that S3a + S3b and S4a + S4b give the first run's S3 and S4. `N_C` = S1 12, S2 16, S3a 8, S4a 24, S3b 6,
S4b 8, S5g 6, S5o 10 (60 of 90 cells in the main group). C5 reports the main group (S1, S2, S3a, S4a), the FINN cells
alone, the other cells near fires (S3b, S4b), the far cells (S5g, S5o) and all cells.

Monte Carlo on the mock (`mc_partC.py`, 120 redraws, expected value of each group from the mock rates): means within
1.5 Monte Carlo SE of the expected value in every group. The 95% interval held the expected value in 92-94% of the
redraws for the main group, 91-93% for the FINN cells and 92-93% for all cells, and in only 53-60% for the other cells
near fires and 37-43% for the far cells, whose small samples often hold no burned point. Those two groups are therefore
reported with the exact bounds of the share of cells with any burned point (`C_by_stratum.csv`), not as precise totals.

**C4 and the Earth Engine memory limit (13 Dec 2026, night).** In the first real run one 2022 cell stopped C4 with
"User memory limit exceeded" while its clear days were listed. C4 now scores each day as a Feature (),
lists the clear days month by month when Earth Engine refuses the whole period, builds the thumbnails from the chosen
days only, and leaves a failing cell for the next run instead of stopping. Done cells are kept.

## Part C labels of interpreter A (13 Dec 2026, night)

The AI model labeled the 270 cells under `partC_results/labeling_protocol_partC.md` and relabeled 27 of them (agreement
672 of 675 points, kappa 0.96; same session, so an upper bound). Its labels are sealed in `partC_results/sealed_A/` until
the first author exports her labels of the 60 check cells (`C_check_<year>.html`, one CSV per year). The SHA-256 hashes
in `sealed_A/SHA256SUMS.txt` and in CHANGELOG.md (2026-12-13 f) fix the labels before her check. The labeling tools are
in `partC_results/scripts/`.

*Erratum (17 Dec 2026).* The archive and its hashes were written at 22:40, one minute after her labels arrived
(22:39), so they show only that the labels of A did not change after 22:40; that A had finished before her
labels arrived rests on the recorded times (section-14 log, entry of 17 Dec 2026).

## Part C results (14 Dec 2026)

**Adjudication.** The first author adjudicated the 566 points where A and B differ (`labels/C_adjudication_<year>.csv`;
4 points re-decided by message, `labels/C_adjudication_corrections.csv`; 9 on review pages,
`labels/C_adjudication_review_<year>.csv`). `scripts/merge_adjudication.py` merges them (review over correction over the
first export) into `labels/C_adjudication.csv` and `labels/C_labels_<year>_adj.csv` and stops if a final answer differs
from the value of its reason. The final answer equals A's at 544 points, B's at 18 and neither at 4. Of the 97 points
with A 0 and B 1, the final answer is 0 at 91, 1 at 2 and 9 at 4. Of the 447 points with A 0 and B 9, it is 0 at 434.
The 8 points with A 1 and B 0 end as 1. On points labeled 0 or 1 by both (`labels/agreement_after_adjudication.txt`), A agrees
with the final labels at 99.9% (kappa 0.985) and B at 90.4% (kappa 0.51). The adjudicator is interpreter B and saw the
answers and notes of A, so the agreement of A with the final labels is not an independent measure of the accuracy of A.

**Inputs from the notebook run** (`design/`, sent by the first author on 14 Dec): `C_cells_key_v2.csv`,
`C_design_v2.json`, `C_population_v2.csv`, `C_cells_dates.csv` and `C_points_mb.csv`. N sums to 93,944 cells per year.
FINN area June-November 2,766.0, 2,565.9 and 1,573.8 km2 (2020, 2021, 2022), all in S1 and S2. MapBiomas Fire C5.1
190.1, 158.7 and 116.9 km2. The frames per year in `C_cells_dates.csv` (2,243, 2,081, 1,999) equal those of the pages.

**Estimates** (`scripts/run_partC.py`, protocol sections 9 and 10, `valmath.py` md5 ace573bf...; outputs in `results/`).
All 270 cells and all 60 check cells have at least 13 points labeled 0 or 1. Sentinel-2 burned area June-November (km2),
two-phase estimate (A in 270 cells, adjudicated labels in 60) with the 95% interval of 1,000 bootstrap replicates, and
the FINN area of the same cells:

| Group | Year | Burned area | 95% interval | FINN area | FINN / burned (95%) |
|---|---|---|---|---|---|
| FINN cells and next cells (S1, S2, S3a, S4a) | 2020 | 1,475 | 763-2,392 | 2,766.0 | 1.87 (1.16-3.62) |
| | 2021 | 1,208 | 719-1,749 | 2,565.9 | 2.12 (1.47-3.57) |
| | 2022 | 561 | 291-888 | 1,573.8 | 2.81 (1.77-5.41) |
| | 2020-2022 | 3,244 | 2,359-4,266 | 6,905.6 | 2.13 (1.62-2.93) |
| FINN cells (S1, S2) | 2020-2022 | 1,064 | 763-1,403 | 6,905.6 | 6.49 (4.92-9.05) |
| All cells | 2020-2022 | 3,445 | 2,561-4,446 | 6,905.6 | 2.00 (1.55-2.70) |

The two-phase correction adds 223 km2 to the 3,021 km2 of A alone in the main group, 201 km2 of it in 2021. Three check
cells of 2021 carry it: k = 38 (S4a, one point more, about 147 km2), k = 85 (S3a, 37 km2) and k = 11 (S1, 16 km2). One
point of a phase-2 cell weighs 4.5 N_yh / (25 n1_yh) km2, which is 118 to 170 km2 in S4a.

**Sensitivity analyses** (main group, 2020-2022; `results/C_results_sensitivity.csv` holds every group and year):

| Analysis | Burned area (95%) | FINN / burned (95%) |
|---|---|---|
| Primary | 3,244 (2,359-4,266) | 2.13 (1.62-2.93) |
| 1. A alone | 3,021 (2,164-4,011) | 2.29 (1.72-3.19) |
| 2. A, check cells replaced by adjudicated labels | 3,070 (2,222-4,061) | 2.25 (1.70-3.11) |
| 3. Two-phase with the labels of B | 8,079 (4,345-13,187) | 0.85 (0.52-1.59) |
| 4. Answers 9 as 0 | 3,084 (2,234-4,090) | 2.24 (1.69-3.09) |
| 4. Answers 9 as 1 | 4,114 (3,085-5,390) | 1.68 (1.28-2.24) |
| 5. Longest gap <= 20 days | 2,318 (373-4,929) | 2.98 (1.40-18.5) |

In analysis 3, 23 of the 33 check cells of the main group keep at least 13 points labeled 0 or 1 by B. For all cells,
analysis 3 gives 18,064 km2 (9,034-30,452) and a ratio of 0.38 (0.23-0.76). Analysis 5 keeps 54 of the 270 cells (32
of 180 in the main group) and leaves some strata without a cell in a year (S3a in 2021 and 2022), so its totals cannot
be compared with the others. No label of A outside the check sample was reviewed (analysis 6).

**MapBiomas Fire C5.1 at the points** (final label set: A outside the check sample, adjudicated inside; combined ratio
over year x stratum; `results/C_mapbiomas_errors.csv`): share of the burned land not mapped in June-November 0.883
(0.821-0.936; 360 of 444 burned points); share of the points mapped in the season that did not burn 0.165 (0.079-0.289;
15 of 99 points). **By stratum** (`results/C_by_stratum.csv`): share of cells with any burned point and its exact 95%
interval; no burned point in S4b (8 cells) or S5o (10 cells) in any year (upper bounds 36.9% and 30.8%).

**Check.** `scripts/check_partC_independent.py` recomputes the cell values and the two-phase totals from the label files
in plain Python; the largest difference from `run_partC.py` is 9e-13 km2. A rerun of the three scripts on a copy of this
folder reproduces every output file byte for byte.

Notebook cell C5 predates the protocol: it computes a one-phase stratified total and would read the 60-cell adjudicated
files as if they covered all 90 cells of a year. Do not use it for Part C.

To rerun (from `notebooks/validation/`):

    python partC_results/scripts/merge_adjudication.py partC_results partC_results/labels .
    python partC_results/scripts/run_partC.py partC_results . partC_results/results
    python partC_results/scripts/check_partC_independent.py partC_results partC_results/results

## Part C third reader (14 Dec 2026, afternoon)

The estimates of Part C depend on the interpreter (FINN area / burned area in the main group 2.13 with the adjudicated
labels, 0.85 with the labels of B), and the adjudicator (B) kept A's answer at 544 of 566 points after seeing A's answers.
Section 11 of the protocol allows a third reader; the first author chose one (P.T.O.S.) and fixed the use of the readings
before the page was opened (section-14 log, entry of 14 Dec 14:15). At the 105 points where A and B differ between 0
and 1, the answer of the third reader becomes the final answer and the two-phase estimate with it becomes the primary
estimate; the estimate with B's adjudication becomes sensitivity analysis 7.

* `scripts/make_third_reader_page.py` builds `C_third_reader.html` (md5 in `inputs/third_reader_page_md5.txt`; not
  stored, rebuild it from the check pages): 31 cells renumbered 1-31, 145 points (the 105 disputed points and 40
  controls where A and B agree, 20 with 1 and 20 with 0, drawn with `default_rng(20261216)`), no answer, code or note
  of A or B. The page opens with a guide in Portuguese and English: the rule of section 4 verbatim with a translation,
  the steps, the usual confusions and eight examples.
* `scripts/guide_strip.py` draws the example figures (`third_reader/guide_images/`) from the frames extracted by
  `extract.py`; the sources of each example are listed in the section-14 log.
* `third_reader/third_reader_key.csv` maps item to year and k and gives the type of each point. It is for the
  authors; the third reader should not open this folder.
* The reader exports `C_third_reader.csv` (item, point, answer, conf, comment) with all 145 points.

## Part C results with the third reader (17 Dec 2026)

**Readings.** The third reader's file (`third_reader/C_third_reader.csv`, received 16 Dec, SHA-256 8adc9ec5...) holds
all 145 points once (answers 0 at 94, 1 at 44, 9 at 7). `scripts/merge_third_reader.py` puts the reader's answer at
the 105 points where A and B differ between 0 and 1 (`labels/C_adjudication_third_reader.csv`,
`labels/C_labels_<year>_adj_third_reader.csv`); the other 461 differing points keep the adjudication by B. At the 98
disputed points the reader answered 0 or 1, the answer equals A's at 81 (82.7%, kappa 0.41) and B's at 17. Against the
adjudication by B, 28 of 105 final answers changed (0 to 1 at 16, 0 to 9 at 7, 9 to 0 at 4, 1 to 0 at 1). The reader
kept the common answer at 39 of 40 controls (`third_reader/agreement_third_reader.txt`).

**Primary estimate** (`results_third_reader/`, `scripts/run_partC.py ... adj_third_reader`). Sentinel-2 burned area
June-November (km2), two-phase estimate with the 95% interval of 1,000 bootstrap replicates, and the FINN area of the
same cells:

| Group | Year | Burned area | 95% interval | FINN area | FINN / burned (95%) |
|---|---|---|---|---|---|
| FINN cells and next cells (S1, S2, S3a, S4a) | 2020 | 1,898 | 1,132-2,857 | 2,766.0 | 1.46 (0.97-2.44) |
| | 2021 | 1,436 | 838-2,107 | 2,565.9 | 1.79 (1.22-3.06) |
| | 2022 | 693 | 368-1,107 | 1,573.8 | 2.27 (1.42-4.28) |
| | 2020-2022 | 4,027 | 3,018-5,192 | 6,905.6 | 1.71 (1.33-2.29) |
| FINN cells (S1, S2) | 2020-2022 | 1,399 | 960-1,883 | 6,905.6 | 4.94 (3.67-7.19) |
| All cells | 2020-2022 | 4,258 | 3,203-5,444 | 6,905.6 | 1.62 (1.27-2.16) |

The two-phase correction adds 1,006 km2 to the 3,021 km2 of A alone in the main group.

**Sensitivity analyses** (main group, 2020-2022; every group and year in
`results_third_reader/C_results_summary_all_estimates.csv`):

| Analysis | Burned area (95%) | FINN / burned (95%) |
|---|---|---|
| Primary (adjudication with the third reader) | 4,027 (3,018-5,192) | 1.71 (1.33-2.29) |
| 1. A alone | 3,021 (2,164-4,011) | 2.29 (1.72-3.19) |
| 2. A, check cells replaced by the final labels | 3,245 (2,420-4,250) | 2.13 (1.62-2.85) |
| 3. Two-phase with the labels of B | 8,079 (4,345-13,187) | 0.85 (0.52-1.59) |
| 4. Answers 9 as 0 | 3,885 (2,872-5,020) | 1.78 (1.38-2.40) |
| 4. Answers 9 as 1 | 4,990 (3,799-6,367) | 1.38 (1.08-1.82) |
| 5. Longest gap <= 20 days (8 check cells, not comparable) | 2,891 (835-5,434) | 2.39 (1.27-8.27) |
| 7. Two-phase with the adjudication by B | 3,244 (2,359-4,266) | 2.13 (1.62-2.93) |

For all cells, answers 9 counted as 1 give 10,012 km2 (5,812-16,581) and a ratio of 0.69 (0.42-1.19): 12 answers 9 lie
in S4b and S5o cells, where one point weighs 131 to 179 km2 in phase 1 and 4.5 times as much in a check cell.

**MapBiomas Fire C5.1 at the points** (final label set): burned land not mapped in June-November 0.888 (0.828-0.937;
373 of 459 burned points); points mapped in the season that did not burn 0.151 (0.068-0.270; 14 of 100).

**Points to look at.** Four comments of the third reader may not fit the answer given (section-14 log, entry of
16 Dec). The answers are used as given. The one with weight is item 30 point 14 (2022, S4a), answered 1 with low
confidence; one point there weighs 118.1 km2 in the total.

**Check.** `scripts/check_partC_independent.py partC_results partC_results/results_third_reader adj_third_reader`
reproduces the totals (largest difference 9e-13 km2). A rerun of `merge_third_reader.py` and `run_partC.py` from a copy
of this folder's layout reproduces the label files and results byte for byte.

To rerun (from `notebooks/validation/`):

    python partC_results/scripts/merge_third_reader.py partC_results partC_results/labels .
    python partC_results/scripts/run_partC.py partC_results . partC_results/results_third_reader adj_third_reader
    python partC_results/scripts/check_partC_independent.py partC_results partC_results/results_third_reader adj_third_reader

The labelling pages, the guide and all label files are gathered for sharing in `partC_results/partC_labelling_share/`.

## Part C final estimate after the third reader's confirmation (17 Dec 2026)

The third reader confirmed four points whose comment did not fit the answer (`third_reader/C_third_reader_confirm.csv`;
rule fixed in the section-14 log at 08:50 before the page was sent). Three answers changed, all in 2022: two points
of S1 cells from 0 to 1 and one point of an S4a cell from 1 to 0. `scripts/merge_third_reader.py --confirm` writes
`labels/C_labels_<year>_adj_third_reader_confirmed.csv`; the results are in `results_third_reader_confirmed/`, which
supersedes `results_third_reader/` (kept as the version of 16 Dec, sensitivity 8).

Sentinel-2 burned area June-November (km2), two-phase estimate with the 95% interval of 1,000 bootstrap replicates,
and the FINN area of the same cells:

| Group | Year | Burned area | 95% interval | FINN area | FINN / burned (95%) |
|---|---|---|---|---|---|
| FINN cells and next cells (S1, S2, S3a, S4a) | 2020 | 1,898 | 1,132-2,857 | 2,766.0 | 1.46 (0.97-2.44) |
| | 2021 | 1,436 | 838-2,107 | 2,565.9 | 1.79 (1.22-3.06) |
| | 2022 | 594 | 325-921 | 1,573.8 | 2.65 (1.71-4.84) |
| | 2020-2022 | 3,928 | 2,935-5,092 | 6,905.6 | 1.76 (1.36-2.35) |
| FINN cells (S1, S2) | 2020-2022 | 1,418 | 980-1,914 | 6,905.6 | 4.87 (3.61-7.05) |
| All cells | 2020-2022 | 4,159 | 3,144-5,311 | 6,905.6 | 1.66 (1.30-2.20) |

Sensitivity analyses (main group, 2020-2022; all groups and years in
`results_third_reader_confirmed/C_results_summary_all_estimates.csv`):

| Analysis | Burned area (95%) | FINN / burned (95%) |
|---|---|---|
| Primary | 3,928 (2,935-5,092) | 1.76 (1.36-2.35) |
| 1. A alone | 3,021 (2,164-4,011) | 2.29 (1.72-3.19) |
| 2. A, check cells replaced by the final labels | 3,222 (2,368-4,251) | 2.14 (1.62-2.92) |
| 3. Two-phase with the labels of B | 8,079 (4,345-13,187) | 0.85 (0.52-1.59) |
| 4. Answers 9 as 0 | 3,785 (2,822-4,905) | 1.82 (1.41-2.45) |
| 4. Answers 9 as 1 | 4,890 (3,698-6,239) | 1.41 (1.11-1.87) |
| 5. Longest gap <= 20 days (8 check cells, not comparable) | 2,992 (884-5,513) | 2.31 (1.25-7.81) |
| 7. Two-phase with the adjudication by B | 3,244 (2,359-4,266) | 2.13 (1.62-2.93) |
| 8. Third reader before the confirmation (16 Dec) | 4,027 (3,018-5,192) | 1.71 (1.33-2.29) |

MapBiomas Fire C5.1 at the points (final label set): burned land not mapped in June-November 0.886 (0.827-0.936; 373
of 460 burned points); points mapped in the season that did not burn 0.146 (0.066-0.267; 13 of 100).
`scripts/check_partC_independent.py partC_results partC_results/results_third_reader_confirmed adj_third_reader_confirmed`
reproduces the totals (largest difference 9e-13 km2).

To rerun (from `notebooks/validation/`):

    python partC_results/scripts/merge_third_reader.py partC_results partC_results/labels . --confirm
    python partC_results/scripts/run_partC.py partC_results . partC_results/results_third_reader_confirmed adj_third_reader_confirmed

## Figure 7 of the manuscript

Figure 7 (`partC_results/figure/EST_Fig07_sentinel2_check.png`) shows the final Part C estimate. To redraw it, from
`partC_results/`:

    python scripts/extract.py <folder with C_labelling_2020.html, C_labelling_2021.html, C_labelling_2022.html>
    python scripts/reteste_B.py
    python scripts/fig7_partC.py frames figure/EST_Fig07_sentinel2_check.png

In the manuscript the check is in the Methods and Results paragraphs "Sentinel-2 Check", in Figure 7 and in Table 2.
In the Supporting Information it is Section S32 (population and strata, images and labels, interpreters, third reader,
estimator, results, sensitivity, limits; Tables S32a to S32e), and Section S31 holds the MapBiomas results of Part A.

## Audit of the Part C calculations (17 Dec 2026)

An independent check recomputed every Part C number of the manuscript and of the Supporting Information from the files of
`partC_results/`, `partA_results/` and `data/derived/finn_sc_records_2003_2025.csv.gz`. The final labels, the
two-phase totals by group and year, the sensitivity estimates, the MapBiomas omission and commission and the bootstrap
intervals (seed 20261213, 1,000 replicates) were reproduced. It led to these corrections of the text:

* the order of the archive of A and the labels of B (erratum above);
* MapBiomas omission (88.6%) and commission (14.6%) described as shares of area over the 270 sampled cells, with the
  raw point counts (373 of 460; 13 of 100) given apart;
* "lower bound" and "upper estimate" softened to tendencies, since tillage read as a scar acts the other way;
* the FINN subdivision described as in Wiedinmyer et al. (2023, sections 2.2 and 2.3): polygons of detections whose
  nominal rectangles overlap, a Voronoi tessellation, a land cover class for each piece;
* 7-36 clear images per cell (the Methods said all clear images of June-November);
* the main group holds the FINN area of the grid, 98.5-98.7% of the June-November FINN area of the state;
* a third possible cause for the 64% of the burned area found in the cells next to FINN cells (scars of detected fires
  extending into them);
* the Part A user's accuracy from 177 labeled pixels and the kappa of the MapBiomas points (0.65, 165 points);
* with the labels of B, one check cell (2021 k77, S4a) carries 1,953 of the 5,058 km2 correction.

The bootstrap intervals stay as pre-registered until the first author decides between a note on their Monte Carlo
error and a rerun with 20,000 replicates.

## Part C intervals: Monte Carlo error and coverage (17 Dec 2026)

The first author kept the pre-registered 1,000 bootstrap replicates (option A). `partC_results/scripts/
bootstrap_mc_check.py`, run from `partC_results/`, measures for the main group (2020-2022) how much the bounds depend
on the Monte Carlo draw and how well such intervals cover the total; it changes no estimate:

    python scripts/bootstrap_mc_check.py        # about one minute; outputs in bootstrap_check/

Results (bootstrap_check/C_bootstrap_mc_check.txt): pre-registered 2,935-5,092 km2 (ratio 1.36-2.35), reproduced;
SD of the bounds over 20 sets of 1,000 replicates 45 and 59 km2, upper bound of the ratio 2.34-2.49; 20,000
replicates 2,886-5,126 km2 (1.35-2.39); analytic 2,810-5,046 (1.37-2.46); rescaled bootstrap 2,832-5,126 (1.35-2.44);
coverage of 95% intervals in ten synthetic populations built from the sample (1,000 samples each): percentile
bootstrap 91.3% (88.8-92.2%), rescaled 92.0%, analytic 91.3%; estimator bias -1.2% to +0.4%. The intervals are
therefore probably slightly too narrow. SI, Section S32, paragraph "Intervals.", reports these values.

## Further Part C checks and Part B outputs (18 Dec 2026)

`partC_results/scripts/review_round2_checks.py`, run from `partC_results/`, answers the second round of adversarial
reviews without changing any estimate:

    python scripts/review_round2_checks.py      # outputs in review_round2/

It gives the 3 x 3 table of the answers of A and B at the 1,500 check points (kappa 0.49 on the 1,036 points both
labeled 0 or 1), the final label of each type of disagreement, the correction of the main group with one type at a
time (third reader 765.9 km2, A = 9 143.1 km2, B = 9 0.0 km2; all 906.9 km2), the realized phase sizes (all 270 and 60
cells with the final labels; 45 of the 60 check cells with the labels of B) and the influence of each check cell (one
left out: 3,771.9-3,950.8 km2, FINN/burned 1.75-1.83). SI, Section S32, paragraph "Review checks." and Table S32d.

`partB_results/` holds the Part B (TROPOMI) outputs of 12 Dec, copied from the Drive output folder: B_days.csv,
B_settings.json, B_slopes.csv, B_wind.csv, B_goes16_hourly_frp.csv and B_observed_vs_implied.png. The implied column
difference exceeded the detection threshold (2 robust SD of the 313 null days, 3.29e-3 mol m-2) on 1 of 646 days for
FINN with the flat profile and on none otherwise, so no slope is estimated. SI, Section S33.

## Further Part B and Part C checks (18 Dec 2026, second set)

`review_round3_checks.py`, run from `notebooks/validation/`, answers the third round of adversarial reviews without
changing any estimate:

    python review_round3_checks.py      # outputs in partC_results/review_round3/ and partB_results/review_round3/

Part C. With the labels of B on their 45 usable check cells the two-phase total of the main group gives FINN/burned
0.85; the final labels on the same 45 cells give 1.79, so the lower ratio comes from the interpreter and not from the
cells that enter the second phase (1.74 and 0.86 on the 44 cells with points both readers labeled; 1.66 with the points
B could not judge left unlabeled). A and B agree at 89.9% of the 1,036 points both labeled 0 or 1, 53.3% for burned
points (positive specific agreement, Cicchetti and Feinstein 1990) and 94.3% for unburned ones. The MapBiomas Fire
omission and commission are given with both estimators: first phase as published (all cells 88.6% and 14.6%) and
two-phase (main group 90.2% and 4.8%). SI, Section S32, paragraphs "Paired diagnostics." and "MapBiomas Fire
estimators.", Tables S32e and S32f.

Part B. 40 June-November days lack a near-real-time FINN file (39 in 2024, 1 in 2025); 20 of them are among the 646
valid days (12 null). Without them the threshold is 3.238e-3 mol m-2 (3.288e-3 as published) and the informative days do
not change. The mass balance detects CO emission rates at the overpass above 92.4 kg/s at the median (p10 50.0, p90
168.5; W = 200 km), whereas the FINN flat-profile rate has median 0.38 kg/s (p90 16.68, maximum 77.0). SI, Section
S33, paragraph "Missing files and detection limit."

## Part C second labeling session of B (19-20 Dec 2026)

The first author labeled the 60 check cells a second time, after reading the illustrated guide to the labeling rule that
opens `C_third_reader.html`. Page `partC_results/reteste_B/C_reteste_B_60.html`: the 60 cells in one random order,
numbered 1 to 60, without k, stratum, FINN or MapBiomas values, or any earlier label; export
`reteste_B/C_reteste_B_60.csv`; sealed item key in `reteste_B/sealed/`. A rule written in the Section-14 log on 18 Dec
(12:55), before the page was sent, sets these labels in place of those of 13 Dec as the labels of B, that is, as
sensitivity set 3. The final labels and the primary estimate do not change. The check pages of 13 Dec showed the rule of
protocol Section 4 without its operational definitions (a) to (h); the log entries of 19 Dec (14:17) and 20 Dec (23:35)
record the receipt, the checks and how the two sessions are reported.

    python scripts/reteste_B.py                                           # from partC_results; about 3 minutes

`reteste_B.py` checks the export and the key against the SHA-256 values of the log, rebuilds the key from the seed,
writes `labels/C_labels_<year>_B_repeat.csv`, reproduces the set-3 values of the first session delivered on 17 Dec, and
computes set 3 with the second session using the estimator, the seed and the 1,000 replicates of `run_partC.py`. Outputs
in `reteste_B/results/`: `C_reteste_points_joined.csv` (A, B first and second session, final label at the 1,500 points),
`C_table_A_by_B_second_session.csv` (Table S32d), `C_table_B_first_by_second_session.csv`,
`C_table_final_by_B_second_session.csv`, `C_reteste_agreement.csv`, `C_reteste_per_cell.csv`,
`C_reteste_cells_compare.csv`, `C_set3_repeat_estimates.csv`, `C_label_sets_ratio.csv` (the ratios of Table S32c, read by
`python/analysis/figures_est.py` and `toc_graphic_est.py`), `C_set3_repeat_leave_one_out.csv`, `C_set3_repeat_paired.csv`,
`C_paired_diagnostics_B1_B2.csv` and `reteste_B_summary.txt`.

Results. Answers 0/1/9: second session 1,341/121/38, first session 882/165/453, A 1,415/71/14. A and B (second session)
agree at 96.5% of the 1,448 points both labeled 0 or 1 (kappa 0.71; positive and negative specific agreement 72.8% and
98.2%); the two sessions of B agree at 90.6% of 1,022 points (kappa 0.59). Set 3, main group 2020-2022: burned area 4,054
km2 (3,046-5,249), FINN area / burned area 1.70 (1.32-2.27), with all 33 check cells of the main group (first session:
8,079 km2, 0.85 (0.52-1.59), 23 cells). One check cell left out: 1.67-1.77. Across the label sets of Table S32c the ratio
ranges from 1.41 to 2.29. SI, Section S32: paragraphs "Interpreters." and "Final labels.", Tables S32c and S32d;
the MapBiomas Fire estimators are Table S32e.

## Part C labeling in three steps (21 Dec 2026)

At the first author's instruction, the text tells the labeling in the order in which it was made. Step 1: the AI model
(A) labels the 270 cells. Step 2: the first author (B) labels the 60 check cells blind to A (13 Dec). Step 3, after A
wrote the guide: the third reader decides the 105 points where A and B differed between 0 and 1, and B, having read the
guide, labels the 60 check cells again (`reteste_B/`). No label and no estimate changes with this account.

    python scripts/reteste_B.py                                           # from partC_results; about 3 minutes

Section 6 of `reteste_B.py` follows the steps at the 1,500 check points and writes
`reteste_B/results/C_three_steps_points.csv` (for all points and for each kind of step-2 difference: answers 0/1/9 of A,
of B in steps 2 and 3 and of the final labels, and how often the final label and the label of B of step 3 equal each
earlier answer) and `C_table_A_by_B_first_session.csv` (A by B in step 2). It stops if any value quoted in the manuscript or in
the SI differs.

Results. Step 2: agreement of A and B 89.9% on 1,036 points (kappa 0.49; specific agreement 53.3% and 94.3%); 566
points differ, 105 between 0 and 1 and 461 with one answer 9; ratio with these labels of B 0.85 (0.52-1.59), reported in
one sentence of Section S32. Step 3 at the 105 points: the third reader judged 98 and sided with A at 80; B judged 100
and sided with A at 75; the two agreed at 76 of the 93 points both judged. B of step 3 equals the final label at 496 of
the 566 points (420 of the 461 with one answer 9). Panel (c) of Figure 7
counts the six comparable label sets of Table S32c (final labels, sets 1, 2 and 3, and the two of set 4).

## Checks before submission (23 Dec 2026)

`review_round4_checks.py`, run from `notebooks/validation/`, answers a pre-submission review. It changes no label and no
estimate of `run_partC.py`.

    python review_round4_checks.py      # outputs in partC_results/review_round4/ and partB_results/review_round4/

Part C. The share of the burned area that MapBiomas Fire mapped is now reported with one estimator, the two-phase
one, for the burned area and for the overlap with its burned pixels: 9.8% in the main group and 10.3% over all cells.
A bootstrap of 20,000 replicates (seed 20261223) resamples the first-phase cells within year and stratum and computes
the two totals from the same resample, which gives joint intervals of 5.5-16.0% and 6.1-16.3%. The replicates equal
`valmath.two_phase_total` on the same resampled cells. The commission is not reported as a rate: 4.8% (-2.9 to 14.5%)
in the main group, with the estimated overlap above the estimated mapped area in 2,195 of the 20,000 replicates.
`C_correction_by_cell.csv` lists the contribution of each check cell of the main group to the correction of the second
phase (906.9 km2 on 3,020.9 km2): 12 of the 33 cells contribute, and the three largest add 481.0 km2, 53.0% of the
correction and 12.2% of the total. SI, Section S32, paragraphs "Estimator.", "Results.", "Additional checks." and
"MapBiomas Fire estimators.".

Part A. Cell A4 of the notebook (and `partA_results/run_partA.py`) estimated the share of the burned land inside the
FINN circles that MapBiomas Fire mapped from the burned points only, with the record counts of the strata as weights,
and left out the strata with fewer than two burned points. It now uses every labeled point of the 15 strata in both
totals: a point judged unburned adds zero to the burned area and to its mapped part. Final set: 8.9% (2.4-19.9%), 275
points; before, 9.0% (2.1-18.4%), 43 burned points. The six `A_results_v3.csv` were written again, and only this row
changed. `A_mapped_share_by_label_set.csv` holds the five sets of Table S31d. SI, Section S31, paragraphs
"Estimators." and "Results.", Table S31d.

Part B. A day without a near-real-time FINN file has no FINN record, so its FINN emission is missing, not zero. The
626 days with a valid mass balance and a FINN file are now the main case, with the percentiles that define the null
days, the noise and the threshold computed on them: 301 null days, threshold 3.238e-3 mol m-2, one informative day for
FINN with the flat profile (29 Aug 2019) and none otherwise; smallest detectable CO emission 89.9 kg/s at the median
(p10 49.2, p90 165.7); FINN flat-profile rate 0.43 kg/s at the median (1.40 in July-September). With all 646 days the
values are those of the section of 18 Dec. `B_days_with_finn_file.csv` holds both cases. SI, Section S33.

`tests/test_presubmission_checks.py` reads the three output folders.
