"""Independent check of run_partC.py: cell values and two-phase totals recomputed from the raw label files with plain
Python (no valmath, no pandas groupby), then compared with results_partC/. Usage: python check_partC_independent.py DIR [RESULTS_DIR] [ADJ]   (ADJ default "adj")"""
import csv, sys, os, math
DIR = sys.argv[1]
SUBDIRS = ("", "labels", "inputs", "design", "adj_final", "adjB", "B", "check")


def _find(root, *parts):
    """Path of a named input in either layout: the working folder (adjB/, B/, check/, design/, adj_final/) or the
    repository folder notebooks/validation/partC_results (labels/, inputs/, design/). File names are unique."""
    name = parts[-1]
    hits = [os.path.join(root, s, name) for s in SUBDIRS if os.path.exists(os.path.join(root, s, name))]
    if len(hits) != 1:
        raise FileNotFoundError(f"{name}: found {len(hits)} copies under {root}")
    return hits[0]
rd = lambda *a: list(csv.DictReader(open(_find(DIR, *a), newline="", encoding="utf-8")))
YEARS = (2020, 2021, 2022)
key = {(int(r["year"]), int(r["k"])): r for r in rd("design", "C_cells_key_v2.csv")}
N = {(int(r["year"]), r["stratum"]): int(r["N"]) for r in rd("design", "C_population_v2.csv")}
FINN = {(int(r["year"]), r["stratum"]): float(r["finn_km2"]) for r in rd("design", "C_population_v2.csv")}
in2 = {(int(r["year"]), int(r["k"])) for r in rd("check", "C_check_sample.csv") if r["in_check"] == "True"}

def cellvals(files):
    pts = {}
    for f in files:
        for r in rd(*f):
            pts.setdefault((int(r["year"]), int(r["k"])), []).append(int(r["answer"]))
    out = {}
    for c, a in pts.items():
        assert len(a) == 25
        n01 = sum(x in (0, 1) for x in a)
        out[c] = (sum(x == 1 for x in a) / n01) if n01 >= 13 else None
    return out
a1 = cellvals([(f"C_labels_AI_{y}.csv",) for y in YEARS])
ADJ = sys.argv[3] if len(sys.argv) > 3 else "adj"
a2 = cellvals([("adj_final", f"C_labels_{y}_{ADJ}.csv") for y in YEARS])

def total(strata, years, v2=a2):
    T_A = D = 0.0
    for y in years:
        c1 = [c for c in key if c[0] == y and a1[c] is not None]
        c2 = [c for c in c1 if c in in2 and v2.get(c) is not None]
        n1y, n2y = len(c1), len(c2)
        for h in strata:
            ch = [c for c in c1 if key[c]["stratum"] == h]
            if not ch:
                continue
            T_A += N[(y, h)] * sum(a1[c] for c in ch) / len(ch)
            D += (n1y / n2y) * (N[(y, h)] / len(ch)) * sum(v2[c] - a1[c] for c in c2 if key[c]["stratum"] == h)
    return T_A, D, T_A + D

GROUPS = {"FINN cells and next cells (S1, S2, S3a, S4a)": ["S1", "S2", "S3a", "S4a"], "FINN cells (S1, S2)": ["S1", "S2"],
          "other cells near fires (S3b, S4b)": ["S3b", "S4b"], "far cells (S5g, S5o)": ["S5g", "S5o"],
          "all cells": ["S1", "S2", "S3a", "S3b", "S4a", "S4b", "S5g", "S5o"]}
RES_DIR = sys.argv[2] if len(sys.argv) > 2 else os.path.join(DIR, "results_partC")
res = {(r["group"], r["year"]): r for r in csv.DictReader(open(os.path.join(RES_DIR, "C_results_two_phase.csv"), newline="", encoding="utf-8"))}
worst = 0.0
for g, hs in GROUPS.items():
    for yr in [*YEARS, "all"]:
        ys = YEARS if yr == "all" else (yr,)
        TA, D, T = total(hs, ys)
        r = res[(g, str(yr))]
        F = sum(FINN[(y, h)] for y in ys for h in hs)
        for mine, theirs in ((TA, r["T_A"]), (D, r["D"]), (T, r["T"]), (F, r["finn_km2"])):
            worst = max(worst, abs(mine - float(theirs)))
        print(f"{g[:28]:28s} {str(yr):4s} T_A {TA:10.3f}  D {D:+9.3f}  T {T:10.3f}  FINN/T {F / T if T else math.inf:8.3f}")
print("largest absolute difference from run_partC.py:", worst)
assert worst < 1e-6
print("cells without an A value:", sorted(c for c in a1 if a1[c] is None))
print("frames shown per year (protocol Section 2: 2,243, 2,081, 1,999):",
      {y: sum(int(r["n_images"]) for r in rd("design", "C_cells_dates.csv") if r["cid"].startswith(str(y))) for y in YEARS})
