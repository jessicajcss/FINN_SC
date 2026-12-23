# FINN and MapBiomas Fire Collection 5.1: small and managed fires (`mapbiomas_c51_oscar_tests.ipynb`)

Written on 11 Dec 2026 for the co-author comment on the aim of the ES&T manuscript (Santa Catarina as a test case for
regions where small, managed fires prevail, in comparison with the burned area mapped by MapBiomas Fogo). Run by the
authors in Colab on 12 Dec 2026; the outputs are kept outside this repository, and the ES&T manuscript does not
report these four tests. Its Sentinel-2 checks use MapBiomas Fire Collection 5.1 through `notebooks/validation/`.

| Test | Question | Earth Engine export | Outputs |
|---|---|---|---|
| 1 | Annual series 2012-2025 with Collection 5.1; Collection 4 vs 5.1; ratios, correlations, Serrana shares, municipal Spearman | `M51_mun_<year>` | `oscar_T1_*.csv` |
| 2 | Size of the mapped scars (8-connected, vectorised here) by year, mesoregion and land cover; classes at the FINN nominal detection areas (14 ha VIIRS, 100 ha MODIS); cross-check with the MapBiomas scar-size product | `M51_scars_<year>`, `M51_mun_<year>` | `oscar_T2_*.csv` |
| 3 | Month of burning (MapBiomas monthly product) vs month of the FINN records, by mesoregion | `M51_mun_<year>` | `oscar_T3_*.csv`, `oscar_T3_monthly_shares.png` |
| 4 | Distance from each FINN record to the nearest mapped burned pixel (same year, same year within one month, year - 2 as control) and from each scar to the nearest FINN record, by scar size | `M51_pts_<year>`, `M51_scars_<year>` | `oscar_T4_*.csv` |

`oscar_summary.txt` collects the main numbers. Assets, assumptions and limits are in the first cell of the notebook.

## Files

| File | Role |
|---|---|
| `mapbiomas_c51_oscar_tests.ipynb` | the notebook (Colab; Earth Engine export tasks to `MyDrive/FINN_SC_mapbiomas_c51/`) |
| `mb_oscar.py` | the formulas (size classes, weighted median, monthly shares, distance shares); written by the notebook with `%%writefile` |
| `build_mapbiomas_c51_nb.py` | rebuilds the notebook from its cell texts and `mb_oscar.py` |
| `mock_mb51.py`, `run_mock_mb51.py` | synthetic exports with a known answer; runs every analysis cell with `MOCK = True` |
| `../../tests/test_mb_oscar.py` | 7 checks of `mb_oscar.py` |

## Inputs (copy to `MyDrive/FINN_SC_validation_inputs/` for Colab)

`data/derived/finn_sc_records_2003_2025.csv.gz`, `data/external/sc_municipios_2024_atributos.csv`,
`gee/SC_municipios_2024_simplified.gpkg`, `results/tables/mapbiomas_state.csv` (published Collection 4 comparison, a05,
used to check that the FINN area and the Collection 4 totals are reproduced).

## Mock run (11 Dec 2026, device VM, Python 3.10)

Every analysis cell ran (the Earth Engine cells are skipped with MOCK = True) on the real FINN records and synthetic exports. Recovered: FINN/MapBiomas ratio 20.0 in every
year (truth 20), Collection 5.1 vs 4 +5.0% (truth +5%), MapBiomas peak one month after FINN (truth), records within
500 m of a same-year scar 40.1% (truth 40%) and of the control map 10.0% (truth 10%); scar-size shares and scar-level
shares equal an independent recomputation from the synthetic files (63.2% of the area in scars < 14 ha; 36.5% of these
scars with a FINN record within 500 m).

## Exports in parts (12 Dec 2026)

The whole-year tasks of the heaviest years ran out of memory in Earth Engine. FINN records are exported in chunks of
`PTS_CHUNK` (1,500) records; scars of the years in `SCAR_STRIP_YEARS` (2016, 2019, 2020, 2021), and of any year whose
whole-state task failed, in `N_STRIPS` (6) longitude strips. A scar crossing a strip edge is split in two, which can
only shift area towards smaller scars; `SCAR_CHECK_YEAR` (2017) is vectorised both ways and the notebook prints the
scar-size table of both (`oscar_T2_strip_check.csv`) so that the effect is measured, not assumed.
