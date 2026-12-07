# notebooks/finn_check: checks of the 2024–2025 FINN files (17 Nov 2026; second notebook updated on 18 Nov 2026)

Two Google Colab notebooks, built by Python scripts so that the cells can be regenerated and reviewed as code. Both
were run by J. C. S. Silva in Colab on 17 November 2026; the executed copies keep the outputs of that run. Full
description, results and the list of what was not checked: [`docs/finn_2024_2025_check.md`](../../docs/finn_2024_2025_check.md)
(PT: [`docs/finn_2024_2025_check.pt-BR.md`](../../docs/finn_2024_2025_check.pt-BR.md)).

| File | What it is |
|---|---|
| `FINN_2024_2025_check_colab.ipynb` | Rebuilds the 2024–2025 Santa Catarina records from the NCAR near-real-time daily files and compares them with FINN_SC; lists the missing days; reads the final January–April 2024 files |
| `FINN_2024_2025_check_colab_executed.ipynb` | The same notebook with the outputs of the Colab run (outputs in `results/FINN_check/out/`) |
| `build_nb.py` | Builder of `FINN_2024_2025_check_colab.ipynb` |
| `FINN_2024_2025_NRT_vs_v291_colab.ipynb` | Compares the NRT records with the final FINNv2.9.1 files of NCAR GDEX (d312009): the per-fire records (route T) and the 0.1° grids (route G); checks the gridded route against FINN_SC for 2012–2023, and compares three products for January–April 2024. Version of 18 Nov 2026: reads the FINNv2.9.1 per-fire `.tgz` archives of GDEX (the six MODIS+VIIRS archives of 2024–2025 are listed in the settings), chooses the speciation file from the header of each archive (`MECH_PREFERENCE = "auto"`) and writes its outputs to `MyDrive/FINN_check/out_v291_perfire/`. Tested on synthetic data only; not yet run on GDEX |
| `FINN_2024_2025_NRT_vs_v291_colab_executed.ipynb` | The notebook as run in Colab at 23:19 on 17 Nov 2026 (outputs in `results/FINN_check/out_v291/`); this run compared the FINNv2.9.1 grids (route G) and skipped route T |
| `build_nb3.py` | Builder of `FINN_2024_2025_NRT_vs_v291_colab.ipynb` (version of 18 Nov 2026) |
| `tests/` | Offline tests of the second notebook on synthetic data, including the `.tgz` archives (numbers in its logs are not results) |

To run again: open the notebook in Colab, put the inputs listed in its introduction in `MyDrive/FINN_check/inputs/` (or
let it clone this repository, once the repository is public), and, for the second notebook, keep the outputs of the
first one in `MyDrive/FINN_check/out/` (the NRT records are reused from there) and, if the GDEX folder listing fails,
save the GDEX download lists generated on https://gdex.ucar.edu/datasets/d312009/ (Data Access) in `MyDrive/FINN_check/`.
`RUN_GRIDDED = False` skips the 0.1° grids (route G) when only the per-fire records are needed.


**FINNv2.9.1 (2024–2025): use with care.** NSF NCAR also released emissions of 2024–2025 computed from final detections with the FINNv2.9.1 code (NCAR GDEX, dataset d312009: daily 0.1° grids and yearly per-fire archives). This pipeline does not read them; `notebooks/finn_check/FINN_2024_2025_NRT_vs_v291_colab.ipynb` and the R package open.burning.finnr (`finn_catalogue(version = "v2.9.1")`) do. FINNv2.9.1 is not a continuation of the files of 2012–2023 or of the NRT files: (1) its model code is newer, described by NCAR as very similar to FINN v2.5, and over Santa Catarina, for January–April 2024, it gave 0.84 times the CO2 of the final FINN v2.5.1 files computed from the same detections, an effect as large as that of the detections (final FINN v2.5.1 / NRT: 0.86); (2) it has no GEOS-Chem speciation file (MOZART, SAPRC or base_FRP); (3) its columns and units were not checked against the FINN v2.5 README. Report the change of version whenever FINNv2.9.1 values are set beside or joined with other years (`docs/finn_2024_2025_check.md`; `results/FINN_check/v9_analysis/`).