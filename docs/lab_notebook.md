# FINN_SC lab notebook

> 🌐 **English** · [Português (pt-BR)](lab_notebook.pt-BR.md) · PDF: [`LAB_NOTEBOOK_FINN_SC_en.pdf`](lab_notebook/LAB_NOTEBOOK_FINN_SC_en.pdf)

**How the biomass-burning records of Santa Catarina were built, analysed and checked, written as a tutorial.**

This notebook records the questions asked while the FINN inventory of Santa Catarina (Brazil) was built, in the order a
new reader needs them: what was run to answer each question, how to run it again, what it showed and how to read the
result. The [tutorial](../TUTORIAL_FINN_SC_en.pdf) teaches how to run the code, and [`results_map.md`](results_map.md)
lists the script behind each published number; this notebook explains why each step exists and what it found. Every
number below is read from a file of this repository when the notebook is built (`docs/lab_notebook/build_lab_notebook.py`),
and the file is named next to the number. Paths are relative to the repository root.

**Who ran what.** The scripts in `python/` and `R/` run on any computer. The notebooks in `gee/`,
`notebooks/BRAIN_FINN_comparison_SC.ipynb` and `notebooks/finn_check/` were run by the authors in Google Colab, and
their executed copies keep the outputs. The offline tests of `notebooks/finn_check/tests/` use synthetic data, and the
numbers in their logs are not results.

**Contents.** 1. Ideas you need first · 2. The workflow of the repository · 3. Lab entries (ten questions) · 4. What
remains open · 5. Glossary · 6. Sources

## 1. Ideas you need first

### 1.1 From a hot pixel to tonnes of CO₂

Satellites do not measure smoke in tonnes; they detect heat. Several times a day, the MODIS and VIIRS sensors flag
pixels that are much hotter than their surroundings. FINN gives each flagged pixel an area, looks up the vegetation
burning there and its fuel load, estimates the biomass burned and multiplies it by an emission factor, the grams of each
gas or particle released per kilogram of that vegetation (Wiedinmyer et al., 2011, 2023).

![Figure 1](lab_notebook/fig/fig01_pipeline_en.svg)

*Figure 1. The FINN chain. Each step is an assumption; Entries 3, 5 and 8 measure how much the detection source, the
area given to each detection and the model version change the totals.*

### 1.2 Three ways to count one fire

![Figure 2](lab_notebook/fig/fig02_units_en.svg)

*Figure 2. Records, detections and fire events. The published tables count fire events after the persistent heat
sources are removed (screened events). In 2025, counting records instead would add 67.6%, counting
detections 7.2%, and keeping the persistent heat sources 0.8%
(`results/tables/state_counts.csv`).*

### 1.3 Why the area term matters most

FINN gives each detection a fixed area: 1 km² for a MODIS pixel and 0.14 km² for a VIIRS pixel. A small burn that
touches a pixel inherits that area, whereas burn scars mapped from images record only what burned. From 2012 to
2024, the FINN area was a median 17.2 times the MapBiomas Fire area (13.3 to
37.7; `results/tables/mapbiomas_state.csv`) and 34.4 times the MODIS MCD64A1 area
(17.1 to 76.3; `results/tables/mcd64a1_comparison_state.csv`). The annual FINN and
MapBiomas areas still rose and fell together (Pearson r = 0.77, Spearman ρ = 0.75,
n = 13 years). For this reason the results rest more on differences between years and between places than on
absolute totals.

### 1.4 Provisional and final files

NCAR first publishes daily near-real-time (NRT) files, built within days from provisional detections, and later
recomputes the emissions from the archived detections. FINN_SC used the NRT files for 2024 and 2025; the 2024 files were
downloaded on 30 May 2025. Final products for 2024–2025 appeared before and after that date (Figure 3), and the NRT
repository has no file for 40 days of 2024 and 2 days of 2025 (Figure 4). Entry 10 describes how
this was found and what it changes.

![Figure 3](lab_notebook/fig/fig03_timeline_en.svg)

*Figure 3. FINN products for 2024–2025 and the dates of this work. Sources: README of the NCAR folder `finn_emis_txt`
(entries of 1 January 2024, 30 January 2025, 22 March 2025 and 16 September 2025), FINN wiki page "Emissions for
2024-2025" (last updated 30 October 2026) and [`finn_2024_2025_check.md`](finn_2024_2025_check.md).*

![Figure 4](lab_notebook/fig/fig04_calendar_en.svg)

*Figure 4. Days without an NRT file, checked on 17 November 2026 (`results/FINN_check/out/nrt_coverage.csv`). Several
fall in July–September, when 60.0% of the 2012–2025 events occurred (`results/logs/a03_municipal_mesoregion.txt`).*

### 1.5 Grids, interior cells and border cells

Some products are distributed as grids, with the emissions summed on regular cells (here 0.1°, about 11 km) instead of
listed fire by fire. A grid and the FINN_SC records can be compared exactly only on the 753 cells
entirely inside the state. For state totals, each of the 253 border cells counts by the fraction of its
area inside the state.

![Figure 5](lab_notebook/fig/fig05_cells_en.svg)

*Figure 5. Interior and border cells (schematic). Tested on 2012–2023 with the gridded FINN v2.5 CO₂: interior cells
1.000 to 1.003 times the FINN_SC records, state totals 0.995 to 1.014
(`results/FINN_check/out_v291/gridded_check_2012_2023.csv`).*

### 1.6 How a number is checked

![Figure 6](lab_notebook/fig/fig06_checks_en.svg)

*Figure 6. The ladder of checks used in this repository. The lower rungs catch coding errors, such as a wrong unit
conversion or a changed output; the upper rungs catch wrong assumptions about what a file or another product contains.*

## 2. The workflow of the repository

FINN_SC has two routes (Figure 7). Route A downloads the FINN files from NSF NCAR and builds the Santa Catarina records
(`python/00` to `02` and `06`). Route B starts from the archived records (`data/derived/finn_sc_records_2003_2025.csv.gz`)
and the external tables of `data/external/`, and recomputes every table, statistic and figure (`python/run_analysis.py`).
The Earth Engine notebooks of `gee/` produced the external tables, and the notebooks of `notebooks/` compare the FINN_SC
records with other products.

![Figure 7](lab_notebook/fig/fig07_workflow_en.svg)

*Figure 7. Inputs, routes, outputs and checks.*

```bash
python python/run_analysis.py --no-r                   # route B without R
python -m pytest -q tests                              # expected: 96 passed
python tools/verify_manifest.py                        # expected: 107 files: OK 107
python python/analysis/a09_emission_factor_check.py    # any script of route B also runs alone
```

`tools/verify_manifest.py` compares your outputs with the published copies by SHA-256 (`results/MANIFEST.sha256`).

The walkthrough notebooks `notebooks/FINN_SC_Python.ipynb` and `notebooks/FINN_SC_R.ipynb` run route A step by step.
Their cell "0b. Choose the FINN product" lists the products by period and selects, with `USE_NRT`, the daily NRT files
of FINN v2.5.1 MODIS+VIIRS for any year from 2024 on, including the current year.

## 3. Lab entries

Each entry has the same five parts: the question, what was done, how to run it again, what it showed and how to read it.

### Entry 1. Are the FINN units what the README says?

**Question.** The README that NSF NCAR distributes with FINN v2.5 gives the gas-phase species in mol day⁻¹. Are all
fields of the files in moles?

**What was done.** For every record, the emission factor implied by the file (mass of the species divided by the
biomass burned, from the `AREA` and `BMASS` fields) was compared with Table 4 of Wiedinmyer et al. (2023), species by
species and vegetation type by vegetation type.

**Run it again.** `python python/analysis/a09_emission_factor_check.py`

**What it showed.** With the conversion used by FINN_SC (gases in mol day⁻¹, except `NOXasNO`, `NMOC` and `NMHC`, read as
kg day⁻¹), the median implied factors are 0.9986 to 1.0026 times the published ones in all
66 species and vegetation pairs checked (`results/tables/emission_factor_check.csv`). Read as moles, `NOXasNO`
would be about 33 times too low and `NMHC` about 14 times too low (README of this repository).

**How to read it.** The files are internally consistent, and the unit given in the README is wrong for three aggregate
fields. `python/finn_sc/convert_units.py` treats them as masses.

### Entry 2. What is a fire, and what is counted?

**Question.** A FINN file has one line per piece of burned polygon. Which unit should the inventory count, and what
should it do with places that are hot on many days for other reasons?

**What was done.** Records, detections (day + `FIREID`) and fire events (day + `POLYID`) were counted for every year and
product. Locations with detections on 16 or more days of a calendar year within 1 km (the criterion of the MODIS
product; Giglio et al., 2021) were flagged as persistent heat sources, removed from counts and maps and kept in the
emission totals.

**Run it again.** `python python/analysis/a01_events_screening.py`

**What it showed.** In 2025, 8,581 records, 5,489 detections, 5,160 events and
5,121 screened events. From 2012 to 2025 the screening removed 0 to 61
events per year, most in 2021 (`results/tables/state_counts.csv`). Figure 2 shows how much the choice of
unit changes the count.

**How to read it.** The fire event is the FINN unit closest to "a fire". Counting records would inflate the 2025 count
by about two thirds.

### Entry 3. How did fire activity change from 2012 to 2025?

**Question.** Is there a trend, and how much does the satellite sensor matter?

**What was done.** Annual series of screened events, FINN area and emissions for MODIS+VIIRS (the main product) and for
MODIS only; Mann–Kendall tests with Sen slopes; ratios between the two products year by year.

**Run it again.** `python python/analysis/a02_series_trends.py`

**What it showed.** Screened events ranged from 3,549 (2015) to 8,296
(2016) with no monotonic trend (Mann–Kendall p ≥ 0.58 for events, area, CO₂ and
PM₂.₅ over 2012–2025; `results/tables/mann_kendall.csv`). Adding VIIRS multiplied the events by 3.6 to
4.8 and raised the CO₂ by 39.6% to 56.2% in 2012–2021
(FINN v2.5; `results/tables/viirs_effect.csv`).

![Figure 8](../results/figures/Fig02_annual_series_en.png)

*Figure 8. Annual series, 2003–2025 (`results/figures/Fig02_annual_series_en.png`, drawn by
`python/analysis/a10_figures.py`).*

**How to read it.** Fire activity varies from year to year without a clear direction. The choice of sensor multiplies
the event count by about four, more than the spread between years (the largest count is 2.3
times the smallest), so MODIS-only and MODIS+VIIRS values should not be mixed in one series.

### Entry 4. Where does burning concentrate?

**Question.** Which municipalities and mesoregions hold the fires and the emissions?

**What was done.** Each event was assigned to the municipality holding most of its area (IBGE 2024 grid), and events
and emissions were summed by municipality and by mesoregion; the 2025 events were also mapped as a kernel density.

**Run it again.** `python python/analysis/a03_municipal_mesoregion.py`; with R, `Rscript R/analysis/kde_events.R`

**What it showed.** In 2025 the Serrana mesoregion emitted 46.5% of the state CO₂, and the Serrana and
the Oeste Catarinense together 72.9% (`results/tables/mesoregion_2025.csv`). The Serrana holds
97.7% of the grassland of the state and the Oeste Catarinense 45.3% of its
temporary crops (MapBiomas 2019; `results/tables/landcover2019_mesoregion.csv`).

![Figure 9](../results/figures/Fig03_events_municipal_2025_en.png)

*Figure 9. Fire events per municipality, 2025 (`results/figures/Fig03_events_municipal_2025_en.png`).*

**How to read it.** Burning concentrates in the highland grasslands of the Serrana and in the farmland of the west.

### Entry 5. Is the FINN area realistic?

**Question.** The FINN area comes from fixed pixel areas. How does it compare with burn scars mapped from images?

**What was done.** Annual and municipal FINN areas were compared with MapBiomas Fire (Collection 4) and with MODIS
MCD64A1 (500 m), both summed per municipality in Google Earth Engine (`gee/mapbiomas_fogo_col4_municipal.js`,
`gee/mcd64a1_municipal_2012_2024.ipynb`).

**Run it again.** `python python/analysis/a05_mapbiomas_comparison.py` and
`python python/analysis/a12_gee_review_outputs.py`; to rerun the Earth Engine part, see the README section "Google Colab
and Earth Engine".

**What it showed.** Median ratios of 17.2 (MapBiomas) and 34.4 (MCD64A1), with annual
FINN and MapBiomas series that move together (r = 0.77; section 1.3).

**How to read it.** The FINN area is a count of detections times a fixed area, an index of fire activity rather than a
burned area in km². Its changes between years follow the mapped scars better than its totals do.

### Entry 6. Does weather explain the differences between years?

**Question.** Are the years with more fire the drier ones?

**What was done.** For the fire season (July–November), the ERA5-Land precipitation (sum), soil moisture, temperature
and vapour-pressure deficit (means) and the Oceanic Niño Index were correlated with events, FINN area and CO₂ (Spearman,
Holm correction, n = 14 years; inputs built by `gee/era5land_oni_fire_season.py`).

**Run it again.** `python python/analysis/a06_climate_drivers.py`

**What it showed.** Wetter fire seasons had fewer events (ρ = −0.68) and less FINN area and CO₂
(ρ = −0.71), with Holm-adjusted p from 0.022 to 0.035
(`results/tables/climate_correlations.csv`).

**How to read it.** Weather shapes the differences between years. With 14 years, only strong associations can
be detected.

### Entry 7. Which landscapes burn again and again?

**Question.** Is fire spread over all land covers, or does it return to the same places?

**What was done.** MapBiomas land-cover shares of all 295 municipalities (`gee/mapbiomas_lulc_fractions_all295.ipynb`)
were correlated with event density. Recurrence was counted on a 2 km grid as the number of years of 2012–2025 with at
least one event, by the land cover that dominates each cell.

**Run it again.** `python python/analysis/a07_landcover.py` and `python python/analysis/a13_recurrence_landcover.py`

**What it showed.** Event density rose with the share of forest plantation (ρ = 0.42) and fell with the
share of forest (ρ = −0.25) (`results/tables/landcover_spearman.csv`). Of the grassland-dominated
cells, 53.6% had events in 7 or more of the 14 years, against 4.0% of the
forest-dominated cells (`results/tables/recurrence_by_landcover.csv`).

**How to read it.** In most grassland-dominated cells, fire returns in at least half of the years; forest-dominated cells
rarely burn that often.

### Entry 8. How do FINN versions compare, and does the 2020 state inventory match?

**Question.** The earlier state inventory of 2020 (LCQAR, 2022) used FINN v1.5. Does FINN_SC reproduce it, and why does
FINN v2.5 give a different total?

**What was done.** The FINN v1.5 records of 2020 inside the state were compared with the values of the LCQAR report.
The FINN v1.5 next-day continuations (each MODIS detection between about 30° N and 30° S repeated on the next day at
half its emissions unless detected again; Wiedinmyer et al., 2011) were identified for 2002–2020.

**Run it again.** `python python/analysis/a17_v72_review.py` and `python python/analysis/a20_finn15_correction.py`
(their docstrings list the FINN v1.5 inputs).

**What it showed.** The FINN v1.5 records of 2020 give 12.88 Mt of CO₂, against 12.91 Mt
in the LCQAR report (`data/external/legacy_finn15_lcqar_2020.csv`). The next-day continuations hold 27.0%
to 32.4% of the yearly FINN v1.5 CO₂ (`results/tables/finn15_2002_2020_correction.csv`). FINN v2.5
MODIS+VIIRS gives 6.63 Mt for 2020 (`results/tables/series_state_all_products.csv`).

**How to read it.** FINN_SC reproduces the earlier inventory when it uses the same FINN version, so the gap to FINN v2.5
reflects the model version and the detection source.

### Entry 9. Does another inventory built on FINN agree?

**Question.** BRAIN (Hoinaski et al., 2024) distributes fire emissions based on FINN for air-quality modelling in Brazil.
How do its fire emissions compare with FINN_SC?

**What was done.** The daily BRAIN fire files of 2019 and 2020 and the FINN_SC records were put on the same 4 km grid;
totals, days, cells and municipalities were compared (`notebooks/BRAIN_FINN_comparison_SC.ipynb`, run by the authors in
Colab with `YEAR = 2019` and `YEAR = 2020`; cell-day check by `tools/brain_cells_and_finn15_check.py`).

**Run it again.** Open the notebook in Colab, set `YEAR` and run all cells.

**What it showed.** In 2019 BRAIN equals the FINN v1.5 annual file times 1.01 in 7,474 of
7,474 cell-days (`results/brain_2019/tables/processing_checks.csv`). For the whole state, FINN_SC (FINN
v2.5 MODIS+VIIRS) gives 0.61 (2019) and 0.69 (2020) times the BRAIN CO, and the municipal
rankings agree (Spearman ρ = 0.90 and 0.91; `results/brain_2019/tables/`,
`results/brain_2020/tables/`).

**How to read it.** The comparison measures the change of FINN version and detection source. It shows coherence between
FINN versions and is not an independent validation.

### Entry 10. Are the 2024–2025 values final?

**Question.** FINN_SC used NRT files for 2024 and 2025. Were they read correctly, are they complete, and how different are
the final emissions?

**What was done.** Two notebooks of `notebooks/finn_check/` were run by the authors in Colab on 17 November 2026
(Figure 10). The first rebuilds the 2024–2025 records from the 689 daily NRT files and compares them record
by record with FINN_SC. The second reads the final FINNv2.9.1 0.1° grids of NCAR GDEX (dataset d312009), checks the
gridded route against FINN_SC for 2012–2023 (section 1.5) and compares the products on the interior cells.

**Run it again.** Open each notebook in Colab; the inputs and the GDEX download lists are described in
[`notebooks/finn_check/README.md`](../notebooks/finn_check/README.md).

**What it showed.**

- The processing is exact: 17,567 records rebuilt (8,986 in 2024, 8,581 in 2025) with zero
  difference (`results/FINN_check/out/yearly_vs_FINN_SC.csv`).
- No NRT file exists for 40 days of 2024 and 2 of 2025 (Figure 4).
- On the interior cells, FINNv2.9.1 puts 15.0% of its 2024 CO₂ on the missing days, and on the other days
  it gives 0.813 (2024) and 0.834 (2025) times the NRT CO₂
  (`results/FINN_check/out_v291/gridded_yearly_2024_2025.csv`). From the other years, 20.9% had been
  expected on those dates (interquartile range 12.1–23.8%;
  `results/FINN_check/gap_analysis/gap_summary.csv`).
- State CO₂ is 3.542 Mt (2024) and 2.992 Mt (2025) with FINNv2.9.1, against
  3.677 and 3.555 Mt in FINN_SC, and the change from 2024 to 2025 becomes
  −15.5% instead of −3.3%.
- In January–April 2024, the final FINN v2.5.1 files gave 0.864 times the NRT CO₂ (same code, final
  detections), and FINNv2.9.1 gave 0.844 times the final v2.5.1
  (`results/FINN_check/out_v291/gridded_jan_apr_2024_three_products.csv`).
- The spatial pattern holds: the Serrana had 46.5% of the 2025 CO₂ in the NRT files and
  47.4% with FINNv2.9.1 (`results/FINN_check/out_v291/gridded_mesoregion_2024_2025.csv`).

![Figure 10](lab_notebook/fig/fig08_logic_2024_2025_en.svg)

*Figure 10. How the 2024–2025 check was reasoned, test by test.*

![Figure 11](../results/FINN_check/out_v291/gridded_series_CO2.png)

*Figure 11. State CO₂ per year from the FINN_SC records (NRT files for 2024–2025) and from the final gridded files
(FINN v2.5, and FINNv2.9.1 for 2024–2025), cells weighted by their area inside the state
(`results/FINN_check/out_v291/gridded_series_CO2.png`).*

**How to read it.** Two errors pull in opposite directions in 2024: the missing days remove emissions, and on the other
days the NRT files give more CO₂ than the final ones. In 2025 only the second error acts. The manuscripts and the report
keep the NRT values and describe 2024–2025 as provisional.

**Update of 18 November 2026.** FINNv2.9.1, released in 2026 after the NRT files had been downloaded (the 2024 files
on 30 May 2025), also distributes per-fire files, as one `.tgz` archive per year, sensor and speciation on GDEX
(`<year>_eachfire_modisviirs/FINNv2.9.1_modvrs_{MOZART,SAPRC,base_FRP}_<year>.tgz`). The second notebook can now use
these archives for its per-fire route; it was tested on synthetic data, and recalculating the events, area and
municipal values of 2024–2025 with them is future work ([`finn_2024_2025_check.md`](finn_2024_2025_check.md)).

## 4. What remains open

- Read the per-fire FINNv2.9.1 archives with the updated notebook, recompute the detections, events, area and municipal
  values of 2024–2025, and decide whether the series continues with FINNv2.9.1, after comparing it with FINN v2.5 where
  both exist.
- Obtain PM₂.₅, OC and BC of FINNv2.9.1 in mass units (the grids give molecules cm⁻² s⁻¹ without a molecular weight).
- Measure the effect of the FINNv2.9.1 code over a full fire season (so far only January–April 2024), and inspect
  FINNv2.6 (January–April 2024, NEIVA emission factors) and the folders `2024_FINNv2.7/` and `FINN2.9/` of the NCAR ACOM
  folder.
- Validate the estimates independently, against inventories based on other models and against air-quality observations
  (Entry 9).
- For regions between about 23.5° N and 23.5° S, FINN v2.5 counts fires for two days, and the counts of this code
  include those repetitions (README).

## 5. Glossary

| Term | Meaning |
|---|---|
| FINN | Fire INventory from NCAR, a model that turns satellite fire detections into daily emissions of each fire |
| MODIS, VIIRS | Satellite sensors that detect active fires; VIIRS pixels (375 m) are smaller than MODIS pixels (1 km) |
| Record | One line of a FINN file, the piece of a polygon in one vegetation type |
| Detection | One hot pixel on one day (day + `FIREID`) |
| Fire event | The daily FINN polygon (day + `POLYID`), assigned to the municipality holding most of its area |
| Persistent heat source | A location with detections on 16 or more days of a year within 1 km; removed from counts and maps |
| NRT | Near-real-time files, built within days from provisional detections |
| FINNv2.9.1 | The code used by NCAR for the final 2024–2025 emissions released in 2026 |
| Gridded file | Emissions summed on a regular grid (here 0.1°) instead of listed fire by fire |
| Interior cell | A grid cell entirely inside the state |
| Emission factor | Grams of a species released per kilogram of biomass burned, by vegetation type |
| Route A, route B | Rebuild the records from raw FINN files (A); reproduce the results from the archived records (B) |

## 6. Sources

Repository files: `README.md`, `CHANGELOG.md`, [`results_map.md`](results_map.md),
[`finn_2024_2025_check.md`](finn_2024_2025_check.md), the tables of `results/tables/`, `results/FINN_check/`,
`results/brain_2019/`, `results/brain_2020/` and `data/external/legacy_finn15_lcqar_2020.csv`. Full references are in
[`REFERENCES.md`](../REFERENCES.md).

- Giglio, L., Schroeder, W., Hall, J. V., and Justice, C. O. (2021). MODIS Collection 6 and Collection 6.1 Active Fire
  Product User's Guide, version 1.0.
- Hoinaski, L., Will, R., and Ribeiro, C. B. (2024). Brazilian Atmospheric Inventories – BRAIN: a comprehensive database
  of air quality in Brazil. *Earth System Science Data*, 16(5), 2385–2405. https://doi.org/10.5194/essd-16-2385-2024
- Wiedinmyer, C., Akagi, S. K., Yokelson, R. J., Emmons, L. K., Al-Saadi, J. A., Orlando, J. J., and Soja, A. J. (2011).
  The Fire INventory from NCAR (FINN). *Geoscientific Model Development*, 4(3), 625–641.
  https://doi.org/10.5194/gmd-4-625-2011
- Wiedinmyer, C., et al. (2023). The Fire Inventory from NCAR version 2.5. *Geoscientific Model Development*, 16(13),
  3873–3891. https://doi.org/10.5194/gmd-16-3873-2023
- LCQAR (2022): the 2020 state inventory report; its values are transcribed, with their table, in
  `data/external/legacy_finn15_lcqar_2020.csv`.
- NCAR ACOM, README of https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/, and the FINN wiki page "Emissions for
  2024-2025" (L. Emmons, last updated 30 October 2026), as quoted in [`finn_2024_2025_check.md`](finn_2024_2025_check.md).
