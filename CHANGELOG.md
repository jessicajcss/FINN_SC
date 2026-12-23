# Changelog

## 2026-12-23 (second entry): checks before submission

Changes that followed a pre-submission review of the manuscript. The earlier results keep their values, except one
estimate of the Sentinel-2 point check (third item).

* `python/analysis/a32_presubmission_checks.py`, with six tables and its log: the ratio between FINN v1.5 and FINN v2.5
  with MODIS detections in each year of 2012–2020 and its three factors (`finn15_v25_ratio_by_year.csv`; 1.24 to 3.05);
  the detection sources joined at each possible date, also with the MODIS values multiplied by 1.25
  (`splice_date_test.csv`); the exact p values of the 514 Spearman coefficients between annual series
  (`spearman_exact_p.csv`, `spearman_exact_p_family_of_15.csv`); the July–November precipitation against the CO2 of the
  same months and of the other months (`climate_matched_season.csv`); and the grassland recurrence within Serrana and
  with thresholds of 6 and 8 years (`recurrence_within_serrana.csv`).
* `python/finn_sc/stats.py`: `spearman_null_distribution` and `spearman_exact_p`, the exact permutation distribution of
  Spearman's ρ for series without ties (2 to 16 values).
* Sentinel-2 point check (cell A4 of the validation notebook, `partA_results/run_partA.py`): the share of the burned
  land inside the FINN circles that MapBiomas Fire mapped now uses every labelled point of the 15 strata. Final set:
  8.9% (2.4–19.9%); before, 9.0% (2.1–18.4%). The six `A_results_v3.csv` were written again; only this row changed.
* `notebooks/validation/review_round4_checks.py`: joint bootstrap interval of the share of the burned area that
  MapBiomas Fire mapped, with the two-phase estimator (9.8%, 5.5–16.0%, in the main group); contribution of each check
  cell to the correction of the second phase; TROPOMI screening with the 626 days that have a FINN file as the main
  case.
* Figures 3 and 8 and the TOC graphic drawn again (`figures_est.py`, `toc_graphic_est.py`): exact p values in Figure 3,
  the version ratio of each year in Figure 8 and its range in the TOC graphic.
* 11 new tests (`tests/test_presubmission_checks.py`; 156 in all) and the manifest with the seven new tables and logs
  (157 files).
* `docs/results_map`, `docs/analysis`, `docs/lab_notebook`, the README files of `notebooks/validation/` and the handbook
  page (`docs/validation_handbook.html`) follow the revised text.
* `README.md`, `README.pt-BR.md` and `CITATION.cff` cite the Zenodo DOI of all versions (10.5281/zenodo.24960338),
  which resolves to the latest release.

## 2026-12-23: update for the manuscript prepared for Environmental Science & Technology

Everything added since the first public release, in one entry. The repository now also reproduces the tables, statistics
and figures of the manuscript *Methodological choices rival interannual variability in satellite-based fire emission
estimates for a subtropical region of southern Brazil* and of its Supporting Information; `docs/results_map.md` maps
each of them to its script, output file and test. The results of the first release keep their values.

* Analysis scripts `a11` to `a31` (`python/analysis/`), each with its question, inputs and outputs in the opening
  comment: seasonality and density by mesoregion, the inventories of 2020 side by side, MCD64A1 and MapBiomas Fire
  against the FINN area, recurrence of fire events and land cover with fixed and annual MapBiomas maps, exact trend
  tests, FINN v1.5 against FINN v2.5 record by record and the next-day continuations of FINN v1.5, the near-real-time
  files of 2024 and 2025 and their missing days, counting units by FINN version, FINN against CAMS GFAS v1.2 on the
  same cells and days, the methodological choices on one logarithmic scale with a factorial ensemble, emission ratios
  by species, and the association with ENSO with the traditional and the relative Oceanic Niño Index.
  `python/run_analysis.py` runs a01 to a20 and a22 to a25; the others run one by one.
* Validation notebooks and their results (`notebooks/validation/`): Sentinel-2 check at sampled points (Part A),
  TROPOMI CO columns around Serrana (Part B) and Sentinel-2 check of the FINN area in 1 km cells (Part C), with the
  protocols, the labels of the interpreters, the estimates and the code that recomputes them.
* Other notebooks: comparison with the BRAIN fire emissions of 2020 (`notebooks/BRAIN_FINN_comparison_SC.ipynb`,
  outputs in `results/brain_2020/`), CAMS GFAS v1.2 (`notebooks/gfas_check/`, `notebooks/GFAS_run/`), MapBiomas Fire
  Collection 5.1 (`notebooks/mapbiomas_c51/`) and the check of the 2024-2025 FINN files (`notebooks/finn_check/`,
  `docs/finn_2024_2025_check.md`).
* Figures of the manuscript: `python/analysis/figures_est.py` (Figures 2 to 6 and 8), `tools/study_area_map_est.py`
  (Figure 1), `notebooks/validation/partC_results/scripts/fig7_partC.py` (Figure 7), `python/analysis/toc_graphic_est.py`
  (TOC graphic), `python/analysis/fig_mapbiomas_crop_masks.py` and `figures_gap.py` (Figures S1 and S6). Their pictures
  are `results/figures/EST_*.png` and `notebooks/validation/partC_results/figure/EST_Fig07_sentinel2_check.png`.
* 145 automated tests (`python -m pytest -q tests`) and the checksum manifest of the 150 published tables and logs
  (`results/MANIFEST.sha256`, `python tools/verify_manifest.py`).
* Machine paths: the absolute paths of the computers that ran the code were replaced by paths relative to the
  repository, without a rerun, in the last line of `results/logs/a22_recurrence_yearpaired.txt`, in three keys of
  `results/brain_2020/logs/run_metadata.json` and in the first line of the three `run_partC_log.txt` of
  `notebooks/validation/partC_results/`. `a22_recurrence_yearpaired.py` and `run_partC.py` now print these relative
  paths, and the manifest holds the new checksum of that one log. No number changed.
* Documents in English and Portuguese (`README`, `docs/`): provenance of every input, analysis steps, data dictionary,
  reproducibility notes and lab notebook, and a handbook of the validation checks in one HTML page
  (`docs/validation_handbook.html`).

The development history between the two entries (revision rounds of the manuscript and of its figures) is not part of
the public record.

## Records of the Part C labeling protocol

The labeling protocol of the Sentinel-2 check in 1 km cells (`notebooks/validation/partC_results/`), its Section-14 log
and the README files of that folder cite this changelog as the dated record of the freeze of the protocol and of
the sealing of the labels. Those entries are kept here word for word, under their dates. The erratum of 17 Dec is
one item of a longer entry, whose other items concerned the text of the manuscript.

### 2026-12-17 (e): audit of the Part C calculations; erratum on the archive of A

* Erratum to the entries 2026-12-13 (f) and (g), to the section-14 log entries of 22:40 and 22:39, to
  `sealed_A/README.md`, to item 2 of `partC_labelling_share/README.md` and to the validation README: they say that the
  SHA-256 hashes fixed the labels of A before B labeled. The archive and its hashes were written at 22:40, one minute
  after the complete files of B arrived (22:39; header-only files at 22:36). The hashes show only that the files of A
  did not change after 22:40. That A had finished (21:23-22:29, repeat 22:30-22:34) before the labels of B arrived
  rests on the recorded times. The blinding of protocol section 8 held. The old entries are left as written; a dated
  erratum is added to each of those files (the section-14 log also in `partC_labelling_share/1_protocol/`, with
  `partC_labelling_share/MD5SUMS.txt` updated).

### 2026-12-13 (g): validation Part C, labels of the first author received; seal opened; adjudication pages

* 22:39 local: the first author sent `C_labels_<year>_B.csv` for the three years, 500 label rows each, with the cells
  of the check sample and only the answers 0, 1 and 9 (SHA-256 f827cb7e..., f3cac9ac..., e0bf66f4...; in
  `partC_results/labels/`). The seal was opened at 22:40 and every SHA-256 in `sealed_A/SHA256SUMS.txt` matched, so the
  labels of A are the ones fixed before her check. The labels, notes and repeat files of A and the section-14 log are now
  open in `partC_results/labels/` and `partC_results/labeling_protocol_partC_section14_log.md`.
* Agreement before adjudication (`partC_results/agreement_AB_before_adjudication.txt`): 1,500 points; on the 1,036
  points labeled 0 or 1 by both, agreement 89.9 % and Cohen's kappa 0.49 (2020 0.58, 2021 0.46, 2022 0.23). B labeled 9
  at 453 points and A at 14. Where they differ between 0 and 1, B has 1 and A 0 at 97 points, the reverse at 8. Over
  the 45 cells with a burned fraction from both, mean A 0.064, mean B 0.146 (Pearson r 0.76). 566 points in 53 cells
  differ.
* Adjudication pages `C_adjudication_<year>.html` (`scripts/make_adjudication_pages.py`; md5 in
  `inputs/adjudication_pages_md5.txt`): the frames of the check pages, the answers of A and B at each differing point,
  the code of A for the point and the note of A for the cell; a final answer and a reason for every differing point;
  export `C_adjudication_<year>.csv` (year, k, point, answer_A, answer_B, final, reason). Tested in headless Chromium
  (decisions, reasons, export with quoted text, reload, import). Backup `2026-12-13g_before_adjudication/`.

### 2026-12-13 (f): validation Part C, labels of the AI interpreter complete and sealed until the blind check

* Interpreter A (the AI model) labeled the 270 cells (6,750 points) from 21:23 to 22:29 local time under the frozen
  protocol, then relabeled 27 cells (seed 20261215 + year) from 22:30 to 22:34 without opening the first labels. The two
  passes agree on 672 of 675 points (99.6 %), Cohen's kappa 0.96 on the answers 0, 1 and 9; no point moved between 0 and
  1. Both passes ran in the same session, so this is an upper bound on test-retest repeatability. The independent
  measure of reliability is the comparison with the first author (protocol section 8).
* Blinding: labels, notes, logged corrections, the repeat pass and the log of refinements of reading (protocol section
  14, which names cells) are in `notebooks/validation/partC_results/sealed_A/partC_labels_A_sealed.zip`, not to be
  opened before the three `C_labels_<year>_B.csv` exist. SHA-256 of the archive:
  `8524ad0f245a6cf8d5a945292a26c9f1a6d00d1262af3b3cfc53b421369afb92`; hashes of each file in `sealed_A/SHA256SUMS.txt`.
  They let any reader verify that the labels of A were fixed before B labeled.
* 22:36: the first author sent three `C_labels_<year>_B.csv` with the header only (no label). The check page exports
  only cells closed with Enter, 0 or 9; she was asked to reopen the pages in the same browser and export again. The
  labels of A stay sealed.
* Labeling tools added to `partC_results/scripts/`: `cand.py` (list of proxy drops, decides no label), `pts.py`,
  `zoom.py`, `crop.py` (display), `rec.py` (writes the 25 labels of one cell and refuses to rewrite it), `rec_rep.py`
  (repeat pass), `fix.py` (logged corrections). Backup `2026-12-13f_before_sealed_A/`.

### 2026-12-13 (e): validation Part C, labeling by the AI model with a blind check by the first author; protocol frozen

* Decided by the first author (13 Dec, 21:04): the AI model (Claude) labels all 270 cells and she checks them. Her
  answers to the design questions: 20 cells per year in the blind check; the two-phase corrected total as the primary
  estimate.
* Frozen before any label (21:18 local): `notebooks/validation/partC_results/labeling_protocol_partC.md` (md5
  2c1ba00a7c40ab348d5aac0df57f31b9), with the rule of the notebook, operational definitions, blinding, procedure,
  repeatability of the AI interpreter (27 cells), check sample (`inputs/C_check_sample.csv`, seed 20261214 + year, first
  20 of a permutation of k per year, drawn at 21:12 from k only), adjudication by the first author, estimation and
  sensitivity analyses. Labeling aids: `scripts/extract.py` (point values and NBR proxy from the pages,
  `aid/series.csv.gz`), `scripts/sheet.py` (frames and trajectories per cell), `scripts/make_check_pages.py`.
* `valmath.py`: `two_phase_total` (double-expansion estimate of the total difference between adjudicated and AI labels
  added to the phase-1 total) and `two_phase_bootstrap`; tests: exact when both phases are a census, unbiased over 1,500
  synthetic two-phase samples while the phase-1 total is biased, bootstrap interval brackets the estimate;
  `tests/test_valmath.py` 26 passed. Backup `2026-12-13e_before_partC_protocol/`.

## First public release (2026-11-01)

FINN_SC reproduces every table, statistic and figure of the article on the spatio-temporal variability of
biomass-burning emissions in Santa Catarina (2012-2025) and of the 2025 state inventory report.

Contents of this release:

* Route B (reproduction): `python/run_analysis.py` runs the analysis scripts `a01` to `a14`, the kernel density in R
  (`R/analysis/kde_events.R`, `kde_sensitivity_annual.R`), the study-area maps and the English figures, from the archived
  FINN records of Santa Catarina (`data/derived/`, 258,694 records, 2003-2025) and the archived external data
  (`data/external/`).
* Route A (replication): download, unit conversion, clipping, aggregation and maps of FINN emissions for any region,
  in R (`R/00` to `05`) and in Python (`python/00` to `06`), driven by `config/config.yml`, also as notebooks.
* Google Earth Engine recipes for the external data (`gee/`), with the executed copies of the notebooks.
* Comparison with the BRAIN fire emissions of 2019 (`notebooks/BRAIN_FINN_comparison_SC_2019.ipynb`, Google Colab),
  with the outputs of the published run in `results/brain_2019/`.
* 76 automated tests (`tests/`) and the checksum manifest of the published tables and logs
  (`results/MANIFEST.sha256`, `tools/verify_manifest.py`).
* Bilingual documentation (`docs/`) and an illustrated tutorial in Portuguese and English (`TUTORIAL_FINN_SC_pt.pdf`,
  `TUTORIAL_FINN_SC_en.pdf`; sources and the text-in-box check in `docs/tutorial/`), with a step-by-step run in Google
  Colab and the set-up of an Earth Engine project.

The development history before this release (internal revision rounds of the article, of the supplementary material
and of the report) is not part of the public record.
