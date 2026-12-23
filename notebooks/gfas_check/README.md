# gfas_check — CAMS GFAS v1.2 over Santa Catarina (2012–2025)

GFAS (Global Fire Assimilation System, CAMS/ECMWF) derives the dry matter burned from MODIS fire radiative power,
without a burned-area term. Its conversion factors were fitted to GFED3.1 (Kaiser et al., 2012), so GFAS gives a partly
independent test of the FINN area term. It is not a replacement for FINN here: it is a 0.1° daily grid (no fire
records, events or municipalities), it uses MODIS only up to 2025, and it has none of the FINN choices the paper tests.

| File | What it is |
|---|---|
| `GFAS_SC_2012_2025.ipynb` | Colab notebook (run by the authors): downloads the daily GFAS v1.2 fluxes from the ADS month by month, keeps the 38 × 59 cells of the SC box, and gives State totals next to the FINN totals. Resumable. |
| `build_gfas_nb.py` | Builds the notebook; embeds the SC cell fractions (`results/FINN_check/grid/grid_cells_SC.csv`, rows with `frac_SC` > 0) and the annual FINN sums of `data/derived/finn_sc_records_2003_2025.csv.gz` (`grid_frac_embed.csv`, `finn_annual_embed.csv`). |
| `tests/fake_ads.py`, `tests/run_offline_test.py` | Offline test with a synthetic ADS client: global netCDF files with the documented layout (time stamp at the end of the UTC day, short names, kg m⁻² s⁻¹), values = 0.5 × FINN on each cell; zip and cost-limit paths. |

Facts the notebook relies on (checked 9 Dec 2026): ADS dataset `cams-global-fire-emissions-gfas`; request fields
`variable`, `date`, `time`, `temporal_aggregation`, `data_format` and no area field; version 1.2 = MODIS Terra + Aqua,
1 Jan 2003 to 31 Dec 2025; version 1.4.2 (VIIRS + MODIS) from 1 Jan 2026, "not directly comparable"; cdsapi ≥ 0.7.7 with
the ADS URL and a personal access token; licence (CC-BY) accepted on the dataset page; daily fields are 24-h averages of
the UTC day and the netCDF converter stamps the end of the period (offset measured and corrected in section 3).

After the run, copy `MyDrive/GFAS_check/gfas_v12_SC/` to `data/external/raw/gfas_v12_SC/` and run
`python python/analysis/a25_gfas_vs_finn.py` (same cells and days; FINN MODIS+VIIRS and MODIS-only; dry matter).

Offline test (9 Dec 2026): 2020 July–August (zip path) and 2024 August (cost-limit path, NRT missing days): all cells
ran; a25 returned FINN/GFAS = 2.000 on the interior cells, as built into the synthetic data.

Run by the authors in Colab, finished on 2026-12-11 01:27 UTC (168 months, 0 failed requests, 3.9 GB; time stamps moved
back by one day as measured in section 3): executed copy `GFAS_SC_2012_2025_run_2026-12-10.ipynb`; outputs in
`data/external/raw/gfas_v12_SC/`; comparison in `results/tables/gfas_vs_finn_*.csv` (a25).
