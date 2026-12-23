"""Runs the code cells of mapbiomas_c51_oscar_tests.ipynb with MOCK = True in one namespace (no Earth Engine)."""
import json, sys, os, time
os.environ["MPLBACKEND"] = "Agg"
nb = json.load(open(sys.argv[1]))
ns = {"__name__": "__main__"}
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
