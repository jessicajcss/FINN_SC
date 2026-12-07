# 2024–2025: near-real-time files against the final FINNv2.9.1 emissions

Check of 17 November 2026, with an update of 18 November 2026 on the FINNv2.9.1 per-fire archives (section
"Update of 18 November 2026"). Notebooks in `notebooks/finn_check/`; outputs in `results/FINN_check/`. The tables,
logs and manifest of the pipeline did not change (no pipeline code changed).

## Why this check was run

The 2024 and 2025 records of FINN_SC come from the daily near-real-time (NRT) files of FINN v2.5.1
(`FINNv2.5.1_modvrs_nrt_GEOSCHEM_YYYYMMDD.txt.gz`, https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/); the
2024 files were downloaded on 30 May 2025. In November 2026 the FINN wiki page "Emissions for 2024-2025" (L. Emmons, last updated 30 October 2026) announced emissions
for 2024–2025 calculated from final fire detections with the FINNv2.9.1 code, "very similar to FINNv2.5", as text and
0.1° netCDF files on NCAR GDEX (dataset d312009). A reviewer (P. Teles, 12 Nov 2026) also noted that final files for
January–April 2024 existed (README entry of the NCAR folder of 22 March 2025, before the 2024 NRT files were
downloaded). Three questions followed:

1. Did FINN_SC process the NRT files correctly?
2. Are the NRT files complete?
3. How different are the final emissions?

## What was run

| Notebook | Where it ran | What it does |
|---|---|---|
| `FINN_2024_2025_check_colab.ipynb` (builder `build_nb.py`) | Google Colab, J. C. S. Silva, 17 Nov 2026; executed copy `FINN_2024_2025_check_colab_executed.ipynb` | Lists the NCAR NRT folders, downloads every daily file of 2024–2025, rebuilds the Santa Catarina records with the FINN_SC rules (units, point in polygon, detections, events, screening) and compares them record by record with `data/derived/finn_sc_records_2003_2025.csv.gz`; reads the final January–April 2024 files (`2024_FINNv2final/eachfire_txt/`) |
| `FINN_2024_2025_NRT_vs_v291_colab.ipynb` (builder `build_nb3.py`) | Google Colab, J. C. S. Silva, 17 Nov 2026 (23:19); executed copy `FINN_2024_2025_NRT_vs_v291_colab_executed.ipynb` | Reads the FINNv2.9.1 0.1° daily grids of 2024–2025 and the gridded FINN v2.5 CO2 of 2012–2023 from GDEX (download lists generated on the GDEX page by J. C. S. Silva); grids the NRT and final v2.5.1 records on the same cells; compares them on the 753 cells entirely inside the state |
| `results/FINN_check/gap_analysis/gap_2024_2025.py` | Claude, 17 Nov 2026, on `out/nrt_coverage.csv` and the FINN_SC records | Share of the annual totals of the other years (2012–2023, 2025) on the calendar dates missing in 2024 |
| `tests/` of this folder (`make_data.py`, `make_nc.py`, `make_tgz.py`, `run_nb.py`, logs) | Claude, offline, synthetic NCAR and GDEX trees served on a local HTTP port | Runs every code cell of the notebook on synthetic data with known answers before the real run; the numbers in these logs are synthetic and are not results |

Unit conversion of the grids: value (molecules cm⁻² s⁻¹) × cell area (cm²) × 86,400 s ÷ Avogadro × molar mass. State
totals weight each cell by the fraction of its area inside the state (South America Albers equal-area; 95,891 km² in
total). Mesoregion totals use the fraction inside each mesoregion.

## Results

**1. The processing is exact.** The 689 daily NRT files rebuild the 17,567 records of 2024 (8,986) and 2025 (8,581) used
by FINN_SC with no record on one side only and zero difference in every count and species (`out/yearly_vs_FINN_SC.csv`,
`records_only_*.csv` empty). Every record's DAY equals its file date.

**2. The NRT files are incomplete.** No NRT file exists for 40 days of 2024 (24 February; 9–18 July; 25 July–1 August;
7–9 August; 9–15 and 26–30 September; 4–9 November) or for 2 days of 2025 (29 April; 14 November)
(`out/nrt_coverage.csv`, empty `locations`). The README of the NCAR folder recorded on 30 January 2025 that the
FINNv2.5 NRT emissions had not been produced for some time; it does not list the days. The Python downloader of FINN_SC
prints `skipped (not available / too small)` for such a file and continues, so the gap was not visible in the tables.

**3. The final emissions differ.** On the 753 interior cells (90.2% of the NRT CO2 of 2024 and 90.9% in 2025):

| Quantity | 2024 | 2025 |
|---|---|---|
| Share of the FINNv2.9.1 CO2 on the days without an NRT file | 15.0% | 0.9% |
| FINNv2.9.1 / NRT CO2, days with an NRT file | 0.813 | 0.834 |
| FINNv2.9.1 / NRT CO2, all days | 0.957 | 0.842 |
| State CO2, NRT (FINN_SC) | 3.677 Mt | 3.555 Mt |
| State CO2, FINNv2.9.1 (cells weighted by area) | 3.542 Mt | 2.992 Mt |
| State CO, NRT / FINNv2.9.1 | 231.7 / 219.6 kt | 226.4 / 189.2 kt |
| Change in CO2 from the previous year, NRT / gridded | +10.6% / +6.2%* | −3.3% / −15.5% |
| Serrana share of the CO2, NRT / FINNv2.9.1 | 50.1% / 49.2% | 46.5% / 47.4% |

\* FINN v2.5 grid in 2023 and FINNv2.9.1 grid in 2024.

Before the grids were read, the share of the 2024 CO2 expected on the 40 missing dates was estimated from the other
years: median 20.9%, interquartile range 12.1–23.8% (`gap_analysis/gap_summary.csv`). The measured 15.0% falls inside
that range.

**Accuracy of the gridded route.** For 2012–2023, the gridded FINN v2.5 CO2 on the interior cells was 1.000–1.003 times
the FINN_SC records on the same cells, and the area-weighted state totals were 0.995–1.014 times the FINN_SC totals
(`out_v291/gridded_check_2012_2023.csv`).

**January–April 2024, three products** (interior cells, days with an NRT file): final v2.5.1 / NRT 0.864 (effect of the
final detections, same code); FINNv2.9.1 / final v2.5.1 0.844 (effect of the code); FINNv2.9.1 / NRT 0.730
(`out_v291/gridded_jan_apr_2024_three_products.csv`). As records assigned to municipalities, final / NRT = 0.874
(`out/final_vs_nrt_2024_jan_apr.csv`).

## What this means for the deliverables

The 2024–2025 values of the article (v8.1), the Supplementary Material (v3.9.1, Section S26), the ES&T version (v8.1,
Section S27 of the SI) and the inventory report (Rev 08, Section 3.7) stay NRT-based and are marked as provisional; the
comparisons above are reported as a limitation. The 2012–2023 series is unaffected.

## Update of 18 November 2026: the FINNv2.9.1 per-fire archives

FINNv2.9.1 was released in 2026, after the NRT files used by FINN_SC had been downloaded (the 2024 files on 30 May
2025). The comparison of 17 November 2026 used its grids (route G). The GDEX folder listing saved by that run
(`results/FINN_check/out_v291/gdex_catalog.csv`) shows that the FINNv2.9.1 per-fire files of 2024 and 2025 are
distributed as one `.tgz` archive per year, sensor and speciation, with no GEOS-Chem archive:

```
2024_eachfire_modisviirs/FINNv2.9.1_modvrs_MOZART_2024.tgz
2024_eachfire_modisviirs/FINNv2.9.1_modvrs_SAPRC_2024.tgz
2024_eachfire_modisviirs/FINNv2.9.1_modvrs_base_FRP_2024.tgz
2024_eachfire_modis/FINNv2.9.1_mod_{MOZART,SAPRC,base_FRP}_2024.tgz
2025_eachfire_modisviirs/, 2025_eachfire_modis/   the same names for 2025
```

In the NCAR near-real-time folder, files labelled `base_FRP` contain the non-VOC emissions (CO, CO2, NO, aerosols) and
the fire radiative power (README entry of 1 January 2024). The contents of the FINNv2.9.1 archives have not been
inspected yet.

`build_nb3.py` and `FINN_2024_2025_NRT_vs_v291_colab.ipynb` were extended on 18 November 2026 so that route T (per-fire
records) can use these archives; the version of 17 November handled per-fire files named `.txt` or `.txt.gz`. The
notebook now treats
`.tgz`, `.tar.gz` and `.tar` names as yearly files, downloads each archive, extracts its `.txt`, `.txt.gz`, `.csv` and
`.csv.gz` members (members with an absolute path or `..` are skipped), reads them like the other text files, and deletes
the archive and the extracted files unless `KEEP_RAW = True`. It takes one speciation, in the order GEOS-Chem,
`base_FRP`, MOZART, SAPRC, and lists and leaves out of the comparisons any species absent from the files. The executed
copy of 17 November keeps the code and the outputs of that run.

The updated notebook was tested offline only (`tests/make_tgz.py`, `tests/run_dl_tgz.log`, `tests/run_reuse_tgz.log`).
On synthetic archives (one annual member in 2024, twelve monthly gzip members in 2025, NMOC removed), route T read the
`base_FRP` archives, flagged NMOC as absent and gave a 2024 CO2 ratio to NRT (all days) of 1.223, against 1.222 with
route G; the download and the reuse paths gave the same results. These numbers are synthetic. The per-fire FINNv2.9.1
results for Santa Catarina will come from a run of this notebook on the GDEX archives.

## Not checked (future work)

- Detections, fire events, burned area and municipal values of 2024–2025 with FINNv2.9.1: they require the per-fire
  archives (see the update above), because the grids hold emissions only.
- PM2.5, OC and BC of FINNv2.9.1: the grids give molecules cm⁻² s⁻¹ without a molecular weight.
- Effect of the code over a complete fire season (measured only in January–April 2024).
- `2024_FINNv2.6/` (January–April 2024, emission factors updated from the NEIVA database; README entry of 16 Sep 2025).
- To continue the series with FINNv2.9.1: run the updated notebook on the GDEX archives, run `python/finn_sc` on the
  extracted text files with a new version label, and compare FINNv2.9.1 with FINN v2.5 over a period covered by both (in
  the files listed on 17 November 2026, January–April 2024, through the final v2.5.1 files).
- The NCAR ACOM folder listed on 18 November 2026 also holds `2024_FINNv2.7/` and `FINN2.9/`. Its README has no entry
  about them, and their contents were not inspected.

## Files

```
notebooks/finn_check/
  FINN_2024_2025_check_colab.ipynb            notebook (as built)
  FINN_2024_2025_check_colab_executed.ipynb   run of 17 Nov 2026 (Colab)
  build_nb.py                                 builder of the notebook above
  FINN_2024_2025_NRT_vs_v291_colab.ipynb      notebook (as built; version of 18 Nov 2026, reads the .tgz archives)
  FINN_2024_2025_NRT_vs_v291_colab_executed.ipynb  run of 17 Nov 2026, 23:19 (Colab)
  build_nb3.py                                builder of the notebook above
  tests/                                      offline test harness (synthetic data; make_tgz.py and the *_tgz.log
                                              files test the archives, 18 Nov 2026)
results/FINN_check/
  out/            outputs of the first notebook (NRT coverage, record comparison, final Jan-Apr 2024)
  out_v291/       outputs of the second notebook (SUMMARY.md, gridded comparisons, figures)
  gap_analysis/   gap_2024_2025.py and its tables
```
