# Offline test of `FINN_2024_2025_NRT_vs_v291_colab.ipynb` (synthetic data)

Run by Claude on 17 and 18 Nov 2026, before the real run in Colab, in a sandbox without access to NCAR or GDEX. The
scripts are kept exactly as they were run, so two paths are hard-coded to that sandbox (see below).

| File | Role |
|---|---|
| `make_data.py T` | Writes a synthetic NCAR ACOM tree under `T/www/acom/finn_emis_txt/` (daily NRT files of 2024–2025 built from the FINN_SC records, without the 42 days missing in the real repository; a final January–April 2024 folder with known differences), a synthetic GDEX tree under `T/www/gdex/d312009/` (FINNv2.9.1 text files) and the FINN_SC inputs under `T/drive/FINN_check/inputs/`. Line 8 reads the FINN_SC `data/` folder from the sandbox path `/tmp/claude-0/c20/FINN_SC/data` |
| `make_nc.py T PORT` | Grids the synthetic FINNv2.9.1 records into 0.1° netCDF files (latitude descending, longitude 0–360, gases in molecules cm⁻² s⁻¹, PM2.5 and OC in kg m⁻² s⁻¹, BC with a `molecular_weight` attribute) and writes GDEX download lists in the format of the real ones (`gdex-download.ipynb`, `gdex-download__1_.py`), with links to `http://127.0.0.1:PORT/`. Lines 62 and 69 read the real GDEX lists from the sandbox attachments folder |
| `make_tgz.py T` | Added on 18 Nov 2026. Run after `make_nc.py`: packs the synthetic FINNv2.9.1 text files of 2024 and 2025 into the yearly archives found on GDEX (`<year>_eachfire_modisviirs/FINNv2.9.1_modvrs_{MOZART,SAPRC,base_FRP}_<year>.tgz`): 2024 with one annual member, 2025 with twelve monthly gzip members in a subfolder, NMOC removed from the `base_FRP` members, plus a MOZART archive (2024) and a SAPRC archive without text files (2025) to test the choice of speciation. No hard-coded path |
| `run_nb.py NOTEBOOK T PORT dl\|reuse [local]` | Executes every code cell of the notebook in one namespace, after overriding the Drive and server settings (local HTTP server serving `T/www`, no Google Drive). Version of 18 Nov 2026, second test round: one line added (`MANUAL_URLS = []`), because the notebook now lists the six GDEX archives by default and the sandbox cannot reach GDEX |
| `run_nb_nogrid_noovl.py` | `run_nb.py` with `RUN_GRIDDED = False` and `OVERLAP_YEARS = []` added (route T only, section 12 skipped) |
| `run_nb_manual.py` | `run_nb.py` with `MANUAL_URLS` pointing to the synthetic archives; run with `local`, so the folder listing fails and route T depends on `MANUAL_URLS` alone |
| `run_dl.log`, `run_reuse.log` | Logs of the version of 17 Nov 2026 (download and reuse paths; both end with `ALL CELLS OK`) |
| `run_dl_tgz.log`, `run_reuse_tgz.log` | Logs of the first version of 18 Nov 2026 (archives read; speciation chosen by name; both end with `ALL CELLS OK`) |
| `run_dl_v18b.log`, `run_reuse_v18b.log` | Logs of the second version of 18 Nov 2026 (speciation chosen from the archive headers, default archive links, outputs in `out_v291_perfire/`): download and reuse paths, both ending with `ALL CELLS OK` |
| `run_reuse_noovl.log` | Same version, reuse path, route G and section 12 switched off (`ALL CELLS OK`) |
| `run_dl_manual.log` | Same version, folder listing unavailable (HTTP 200 for 0 of 43 addresses), archives found through `MANUAL_URLS` (`ALL CELLS OK`) |

The numbers printed in the logs (for example "+3.2%") come from synthetic data and are **not results**. What the test
established: route G (gridded) reproduces route T (text files) on the synthetic data; the download and the reuse paths
give identical route G results; the notebook skips route T cleanly when no text files exist; 4xx and proxy errors are
not retried. With the archives (18 Nov 2026): route T picks the `base_FRP` archives, extracts 1 member (2024) and 12
members (2025), leaves NMOC out of the comparisons, gives the same CO2 ratio as route G within 0.1%, and the download and
reuse paths give the same results. Second version of 18 Nov 2026: the header of each archive is read from its first
bytes and saved in `v291_archive_headers_2024_2025.csv`; on the synthetic archives `base_FRP` was chosen for 2024–2025
(NMOC absent, noted in `SUMMARY.md`) and GEOS-Chem for the 2023 overlap; an archive that returns HTTP 404 or holds no
text file is recorded with zero columns and is not chosen; the download and reuse paths gave the same tables to within
floating-point rounding (largest relative difference 1.4 × 10⁻¹⁵); the run also ends cleanly with route G off, with
section 12 off, and with the folder listing unavailable.
