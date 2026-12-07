"""Runs the notebook's code cells in one namespace with test settings (local HTTP server, no Drive)."""
import json, sys, os, time, traceback
os.environ["MPLBACKEND"] = "Agg"
nb_path, T, port, reuse = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "reuse"
local_gdex = len(sys.argv) > 5 and sys.argv[5] == "local"
U = f"http://127.0.0.1:{port}"
GB = [f"{U}/no_such/d312009/"] if local_gdex else [f"{U}/no_such/d312009/", f"{U}/gdex/d312009/"]
OVR = f'''
USE_DRIVE = False
DRIVE_DIR = "{T}/drive/FINN_check"
INPUT_DIR = DRIVE_DIR + "/inputs"
PREVIOUS_OUT = DRIVE_DIR + "/out"
OUT_DRIVE = DRIVE_DIR + "/out_v291"
FINN_SC_GIT = "{T}/no_such_repo"
REUSE_NRT_RECORDS = {reuse}
BASE = "{U}/acom/finn_emis_txt"
NRT_LOCATIONS = {{"FINN2nrt_2024": f"{{BASE}}/FINN2nrt_2024/", "FINN2nrt_2025": f"{{BASE}}/FINN2nrt_2025/",
                 "2024_FINNv2_txt": f"{{BASE}}/2024_FINNv2_txt/", "root": f"{{BASE}}/"}}
FINAL_2024_DIR = f"{{BASE}}/2024_FINNv2final/eachfire_txt/"
GDEX_BASES = {GB!r}
V291_LOCAL_DIR = DRIVE_DIR + "/gdex_v291"
NC_LOCAL_DIR = DRIVE_DIR + "/gdex_v291_nc"
GDEX_LIST_GLOBS = [DRIVE_DIR + "/gdex*.ipynb", DRIVE_DIR + "/gdex*.py", DRIVE_DIR + "/gdex*.txt"]
HISTORY_YEARS = [2023]
HISTORY_SPECIES = ["CO2", "NH3"]
MANUAL_URLS = [f"{U}/gdex/d312009/{{y}}_eachfire_modisviirs/FINNv2.9.1_modvrs_{{m}}_{{y}}.tgz" for y in (2024, 2025) for m in ("base_FRP", "MOZART", "SAPRC")]
NC_URLS = [u for u in NC_URLS if any(f'_{{y}}' in u for y in YEARS + HISTORY_YEARS)]
'''
nb = json.load(open(nb_path))
ns = {"__name__": "__main__"}
t0 = time.time()
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    src = "".join(c["source"]).replace("/content/finn_v291", f"{T}/work_{'reuse' if reuse else 'dl'}")
    print(f"\n######## cell {i} ({time.time() - t0:.0f}s)")
    try:
        exec(compile(src, f"cell{i}", "exec"), ns)
    except Exception:
        traceback.print_exc()
        sys.exit(1)
    if "YEARS = [2024, 2025]" in src and "GDEX_BASES" in src:
        exec(OVR, ns)
print("ALL CELLS OK", f"{time.time() - t0:.0f}s")
