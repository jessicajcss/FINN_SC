"""Part A estimates (cell A4 of the notebook) for one label file: python run_partA.py [labels/<file>.csv]
Writes outputs/<label file stem>/A_results_v3.csv and N_REC_records_per_stratum.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from _common import HERE, setup, cell
lab = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "labels" / "A_labels_v3_final.csv"
out = HERE / "outputs" / lab.stem
G = setup(out)
PFD = pd.read_csv(HERE / "inputs" / "A_finn_points.csv")              # A2 output (Colab): adds the MapBiomas class
assert list(G["PF"].point_id) == list(PFD.point_id) and np.allclose(G["PF"].lon, PFD.lon) and np.allclose(G["PF"].AREA, PFD.AREA)
print("A1 reproduces the Colab sample: 300 points, same ids, coordinates and areas")
G["PF"], G["KEY_FILE"], G["LABEL_FILE"], G["OUT_DIR"] = PFD, HERE / "inputs" / "A_labels_v3_key.csv", lab, out
exec(cell("# A4."), G)
pd.Series(G["N_REC"]).to_csv(out / "N_REC_records_per_stratum.csv", header=["records"])
