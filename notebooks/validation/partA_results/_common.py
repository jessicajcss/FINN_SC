"""Shared set-up of the Part A scripts: runs the cells of ../validation_S2_TROPOMI.ipynb (parameters, valmath, imports,
inputs, A1) on the repository inputs, without Earth Engine. A2-A3b ran in Colab; their outputs are in inputs/."""
import json, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]                                   # FINN_SC repository root (inputs: data/, results/tables/)
NB = HERE.parent / "validation_S2_TROPOMI.ipynb"
cells = ["".join(c["source"]) for c in json.load(open(NB))["cells"] if c["cell_type"] == "code"]


def cell(prefix):
    hits = [c for c in cells if c.lstrip().startswith(prefix)]
    assert len(hits) == 1, prefix
    return hits[0]


def setup(out_dir):
    G = {"__name__": "__main__"}
    exec(cell("# 2. Parameters").replace('IN_COLAB = "google.colab" in sys.modules', "IN_COLAB = False"), G)
    G["IN_DIR"], G["OUT_DIR"] = ROOT, Path(out_dir)
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    (tmp / "valmath.py").write_text(cell("%%writefile valmath.py").split("\n", 1)[1])   # the notebook's own valmath
    sys.path.insert(0, str(tmp))
    exec(cell("# 3. Imports"), G); exec(cell("# 4. Inputs"), G); exec(cell("# A1."), G)
    return G
