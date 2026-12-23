"""Offline test of GFAS_SC_2012_2025.ipynb with the synthetic ADS client (tests/fake_ads.py).
Usage: python run_offline_test.py <notebook> <workdir> <finn_records.csv.gz> <years> <months> [cost_limit]"""
import os, sys, shutil, json
import nbformat
from nbclient import NotebookClient
nbp, work, finn, years, months = sys.argv[1:6]
cost = len(sys.argv) > 6 and sys.argv[6] == "cost_limit"
shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
os.environ.update(GFAS_NB_OFFLINE_TEST=os.path.dirname(os.path.abspath(__file__)), GFAS_FAKE_FINN=finn,
                  GFAS_YEARS=years, GFAS_MONTHS=months, GFAS_OUT_DIR=work + "/out", GFAS_TMP_DIR=work + "/tmp",
                  MPLBACKEND="Agg")
if cost:
    os.environ["GFAS_FAKE_COST_LIMIT"] = "1"
nb = nbformat.read(nbp, as_version=4)
NotebookClient(nb, timeout=3000, kernel_name="python3", resources={"metadata": {"path": work}}).execute()
nbformat.write(nb, work + "/executed.ipynb")
for c in nb.cells:
    if c.cell_type == "code":
        for o in c.get("outputs", []):
            t = o.get("text") or o.get("data", {}).get("text/plain", "")
            if t:
                print("".join(t)[-2500:])
print("ALL CELLS OK")
