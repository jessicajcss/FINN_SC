# `results/`: outputs of the analysis layer

Written by `python python/run_analysis.py` (the Python steps a01 to a20 and a22 to a25, `R/analysis/kde_events.R`,
`R/analysis/kde_sensitivity_annual.R`, `tools/study_area_map.py` and `tools/fig7_flowchart.py`) and by the scripts that
run one by one (a21, a26 to a30 and the figure scripts; see `../docs/results_map.md`):

* `tables/`: CSV tables (115 files; the `.csv.gz` files are compressed);
* `figures/`: PNG figures (92 files);
* `logs/`: plain-text logs with the numbers quoted in the manuscripts and in the report (33 files);
* `MANIFEST.sha256`: SHA-256 checksums of the tables and logs of the published run (148 files);
* `FINN_check/`: check of the 2024–2025 near-real-time files (`../docs/finn_2024_2025_check.md`; a21 writes
  `FINN_check/v9_analysis/`), outside the manifest;
* `brain_2019/`, `brain_2020/`: comparison with BRAIN (outputs of `notebooks/BRAIN_FINN_comparison_SC.ipynb` and of
  its 2019 run, outside the manifest; see the README of each folder).

The copies committed here are the outputs of the published run. After you run the analysis
yourself, check your copy with:

```bash
python -m pytest -q tests                 # 142 tests
python tools/verify_manifest.py           # byte-for-byte (or numerical) comparison with the published run
```

Which file supports which published number, and which file is which figure of the manuscript:
[`../docs/results_map.md`](../docs/results_map.md) ([Português](../docs/results_map.pt-BR.md)).
