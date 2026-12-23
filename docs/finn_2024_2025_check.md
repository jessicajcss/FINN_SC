# 2024–2025: near-real-time files, missing days and the final files of January–April 2024

Check of 17 November 2026, edited on 10 December 2026. Notebook in `notebooks/finn_check/`; outputs in
`results/FINN_check/`. The tables, logs and manifest of the pipeline did not change (no pipeline code changed).

## Why this check was run

The 2024 and 2025 records of FINN_SC come from the daily near-real-time (NRT) files of FINN v2.5.1
(`FINNv2.5.1_modvrs_nrt_GEOSCHEM_YYYYMMDD.txt.gz`, https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/); the
2024 files were downloaded on 30 May 2025. A reviewer (P. Teles, 12 Nov 2026) noted that final files for January–April
2024 existed (README entry of the NCAR folder of 22 March 2025, before the 2024 NRT files were downloaded). Three
questions followed:

1. Did FINN_SC process the NRT files correctly?
2. Are the NRT files complete?
3. How different are the final files of January–April 2024?

## What was run

| Notebook or script | Where it ran | What it does |
|---|---|---|
| `FINN_2024_2025_check_colab.ipynb` (builder `build_nb.py`) | Google Colab, J. C. S. Silva, 17 Nov 2026; executed copy `FINN_2024_2025_check_colab_executed.ipynb` | Lists the NCAR NRT folders, downloads every daily file of 2024–2025, rebuilds the Santa Catarina records with the FINN_SC rules (units, point in polygon, detections, events, screening) and compares them record by record with `data/derived/finn_sc_records_2003_2025.csv.gz`; reads the final January–April 2024 files (`2024_FINNv2final/eachfire_txt/`) |
| `results/FINN_check/gap_analysis/gap_2024_2025.py` | 17 Nov 2026, on `out/nrt_coverage.csv` and the FINN_SC records | Share of the annual totals of the other years (2012–2023, 2025) on the calendar dates missing in 2024 |
| `python/analysis/a21_v9_nrt_gaps.py` | 18 Nov 2026 (edited 10 Dec 2026) | Missing days by month, totals expected with the missing days filled, changes 2023–2025, trend tests and January–April 2024 ratios (`results/FINN_check/v9_analysis/`) |

## Results

**1. The processing is exact.** The 689 daily NRT files rebuild the 17,567 records of 2024 (8,986) and 2025 (8,581) used
by FINN_SC with no record on one side only and zero difference in every count and species (`out/yearly_vs_FINN_SC.csv`,
`records_only_*.csv` empty). Every record's DAY equals its file date.

**2. The NRT files are incomplete.** No NRT file exists for 40 days of 2024 (24 February; 9–18 July; 25 July–1 August;
7–9 August; 9–15 and 26–30 September; 4–9 November) or for 2 days of 2025 (29 April; 14 November)
(`out/nrt_coverage.csv`, empty `locations`). The README of the NCAR folder recorded on 30 January 2025 that the
FINNv2.5 NRT emissions had not been produced for some time; it does not list the days. The Python downloader of FINN_SC
prints `skipped (not available / too small)` for such a file and continues, so the gap was not visible in the tables.
From the other years, a median of 20.9% of the 2024 CO2 would have fallen on the 40 missing dates (interquartile range
12.1–23.8%; `gap_analysis/gap_summary.csv`); the totals expected with the missing days filled are in
`v9_analysis/expected_totals_2024_2025.csv`.

**3. The final files of January–April 2024 give less.** The final FINN v2.5.1 files of January–April 2024 (same model
version, final detections), processed like the NRT files and assigned to the state, gave 0.874 times the NRT CO2, 0.950
times the detections, 0.942 times the events and 0.925 times the area; by month, 0.81, 0.81, 0.86 and 0.96 times the CO2
(`out/final_vs_nrt_2024_jan_apr.csv`; `v9_analysis/jan_apr_2024_final_over_nrt_records.csv`).

**Gridded FINN v2.5 files.** On the same day, a second Colab notebook of the authors, not kept in this repository,
gridded the FINN_SC records on the 0.1° cells of the final gridded FINN v2.5 files of 2012–2023. On the 753 cells
entirely inside the state, the gridded CO2 was 1.000–1.003 times the FINN_SC records, and the state totals, with each of
the 253 border cells weighted by the fraction of its area inside the state (South America Albers equal-area; 95,891 km²
in total), were 0.995–1.014 times the FINN_SC totals (`grid/gridded_check_2012_2023.csv`). The cell fractions
(`grid/grid_cells_SC.csv`) are also used by the comparison with GFAS (`python/analysis/a25_gfas_vs_finn.py`).

Final 2024–2025 emissions, labeled FINNv2.9.1, were later released in dataset d312009 of NCAR GDEX, but access to these
files was intermittent at the time of writing, so they were not used.

## What this means for the deliverables

The 2024–2025 values of the manuscripts and of the inventory report stay NRT-based. The ES&T manuscript reports
them as values from near-real-time files and gives the days without a file, their weight and the expected totals as a
limitation (Supporting Information, Section S27). The 2012–2023 series is unaffected.

## Not checked (future work)

- Detections, fire events, burned area and municipal values of 2024–2025 from final detections (only January–April 2024
  were checked, through the final FINN v2.5.1 files).
- `2024_FINNv2.6/` (January–April 2024, emission factors updated from the NEIVA database; README entry of 16 Sep 2025).
- The NCAR ACOM folder listed on 18 November 2026 also holds `2024_FINNv2.7/` and `FINN2.9/`. Its README has no entry
  about them, and their contents were not inspected.

## Files

```
notebooks/finn_check/
  FINN_2024_2025_check_colab.ipynb            notebook (as built)
  FINN_2024_2025_check_colab_executed.ipynb   run of 17 Nov 2026 (Colab)
  build_nb.py                                 builder of the notebook above
results/FINN_check/
  out/            outputs of the notebook (NRT coverage, record comparison, final Jan-Apr 2024)
  gap_analysis/   gap_2024_2025.py and its tables
  v9_analysis/    outputs of python/analysis/a21_v9_nrt_gaps.py
  grid/           cell fractions of the 0.1° grid and the check of the gridded FINN v2.5 files (17 Nov 2026)
```
