"""Runs the code cells of validation_S2_TROPOMI.ipynb with MOCK = True in one namespace (no Earth Engine, no CDS)."""
import json, sys, os, time
nb = json.load(open(sys.argv[1]))
ns = {"__name__": "__main__"}
if os.environ.get("MOCK_CO_SCALE_T"):
    ns["MOCK_CO_SCALE_T"] = float(os.environ["MOCK_CO_SCALE_T"])
os.environ["MPLBACKEND"] = "Agg"
for k, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    src = "".join(c["source"])
    if src.startswith("%%writefile"):
        continue
    src = "\n".join(l for l in src.split("\n") if not l.lstrip().startswith("%"))
    src = src.replace("MOCK = False", "MOCK = True", 1)
    t0 = time.time()
    exec(compile(src, f"cell{k}", "exec"), ns)
    print(f"--- cell {k} ok ({time.time() - t0:.1f} s)", flush=True)
