"""Monte Carlo check of Part C on the mock: redraws the cell sample (C3b) and the labels many times and runs the C5
estimator functions of the notebook itself. Usage: python mc_partC.py NB.ipynb N_REP [N_C as JSON]"""
import json, sys, os, io, contextlib
import numpy as np, pandas as pd
nb = json.load(open(sys.argv[1])); nrep = int(sys.argv[2])
ns = {"__name__": "__main__"}
codes = []
for c in nb["cells"]:
    if c["cell_type"] != "code":
        continue
    src = "".join(c["source"])
    if src.startswith("%%writefile"):
        continue
    codes.append("\n".join(l for l in src.split("\n") if not l.lstrip().startswith("%")).replace("MOCK = False", "MOCK = True", 1))
idx = {k: i for i, s in enumerate(codes) for k in ("# C3b.", "# C5.") if s.startswith(k)}
with contextlib.redirect_stdout(io.StringIO()):
    for s in codes[:idx["# C5."] + 1]:
        exec(s, ns)
ns["N_BOOT"] = 200
if len(sys.argv) > 3:
    ns["N_C"] = json.loads(sys.argv[3])
print("N_C =", ns["N_C"])
truth = {}                                         # expected burned area of each group of strata, from the mock rates
for y in ns["YEARS_C"]:
    P = pd.read_csv(ns["STRATA_C"][y])
    P["p"] = [ns["_c_ptrue"](h, f) for h, f in zip(P.stratum, P.finn_km2)]
    for g, hs in ns["GROUPS"].items():
        truth[(y, g)] = P[P.stratum.isin(hs)].p.sum() * ns["CELL_M"] ** 2 / 1e6
rows = []
for r in range(nrep):
    ns["KEY_C"].unlink(); ns["SEED_C"] = 1000 + r
    with contextlib.redirect_stdout(io.StringIO()):
        exec(codes[idx["# C3b."]], ns)
        T = ns["totals"](ns["cell_table"](ns["mock_c_labels"](ns["KC"])))
    for t in T[T.year != "all"].itertuples():
        rows.append(dict(rep=r, year=t.year, group=t.group, est=t.s2_burned_km2, lo=t.lo95, hi=t.hi95,
                         truth=truth[(t.year, t.group)]))
D = pd.DataFrame(rows)
D["cover"] = (D.lo <= D.truth) & (D.truth <= D.hi)
print(D.groupby(["group", "year"]).agg(truth=("truth", "first"), mean_est=("est", "mean"), se_mc=("est", lambda e: e.std() / len(e) ** 0.5),
                            coverage=("cover", "mean"), reps=("est", "size")).round(3).to_string())
