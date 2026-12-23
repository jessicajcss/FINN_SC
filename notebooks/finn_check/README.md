# notebooks/finn_check: check of the 2024–2025 FINN files (17 Nov 2026)

A Google Colab notebook, built by a Python script so that the cells can be regenerated and reviewed as code. It was run
by J. C. S. Silva in Colab on 17 November 2026; the executed copy keeps the outputs of that run. Full description,
results and the list of what was not checked: [`docs/finn_2024_2025_check.md`](../../docs/finn_2024_2025_check.md)
(PT: [`docs/finn_2024_2025_check.pt-BR.md`](../../docs/finn_2024_2025_check.pt-BR.md)).

| File | What it is |
|---|---|
| `FINN_2024_2025_check_colab.ipynb` | Rebuilds the 2024–2025 Santa Catarina records from the NCAR near-real-time daily files and compares them with FINN_SC; lists the missing days; reads the final January–April 2024 files |
| `FINN_2024_2025_check_colab_executed.ipynb` | The same notebook with the outputs of the Colab run (outputs in `results/FINN_check/out/`) |
| `build_nb.py` | Builder of `FINN_2024_2025_check_colab.ipynb` |

To run again: open the notebook in Colab and put the inputs listed in its introduction in `MyDrive/FINN_check/inputs/`
(or let it clone this repository, once the repository is public).
