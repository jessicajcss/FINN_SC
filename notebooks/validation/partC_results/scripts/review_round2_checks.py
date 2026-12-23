#!/usr/bin/env python3
"""review_round2_checks.py - checks of the Part C estimate asked by the second round of adversarial reviews (18 Dec 2026).
Written after the results; it changes no estimate and no file of run_partC.py.

  1. answers of interpreters A (AI model) and B (first author) at the 1,500 check points (3 x 3 table, 0/1/9), Cohen's
     kappa on the points both labeled 0 or 1, and the final label of each type of disagreement with its origin
     (third reader for the 0-1 disagreements, adjudication by B for those with a 9);
  2. correction term of the main group (S1, S2, S3a, S4a; 2020-2022) when only one type of disagreement takes its final
     label and the other check points keep the labels of A;
  3. realized phase sizes: cells with at least 13 points labeled 0 or 1 in each phase, by year and stratum, for the
     final labels and for the labels of B;
  4. influence of each check cell: weight in the second phase, its contribution to the correction, and the change in
     the main-group total when it is dropped from the second phase (final labels and labels of B).

Run from partC_results/ (paths can be changed with the options):
    python scripts/review_round2_checks.py
Outputs in review_round2/: C_interpreter_table.csv, C_disagreements_final.csv, C_correction_by_type.csv,
C_phase_sizes.csv, C_check_cell_influence.csv, C_review_round2_summary.txt."""
import argparse
import os
import sys

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--labels", default="labels")
ap.add_argument("--design", default="design")
ap.add_argument("--check", default="inputs")
ap.add_argument("--valmath-dir", default="..")
ap.add_argument("--out", default="review_round2")
args = ap.parse_args()
sys.path.insert(0, os.path.abspath(args.valmath_dir))
import valmath as vm  # noqa: E402

YEARS = [2020, 2021, 2022]
MAIN = ["S1", "S2", "S3a", "S4a"]
MIN_POINTS, CELL_KM2 = 13, 1.0
os.makedirs(args.out, exist_ok=True)
J = lambda *a: os.path.join(*a)

KC = pd.read_csv(J(args.design, "C_cells_key_v2.csv"))
POP = pd.read_csv(J(args.design, "C_population_v2.csv"))
N = {(int(r.year), r.stratum): int(r.N) for r in POP.itertuples()}
CHK = pd.read_csv(J(args.check, "C_check_sample.csv"))
CHK = CHK[CHK.in_check.astype(str) == "True"][["year", "k"]].assign(in2=True)
LA = pd.concat([pd.read_csv(J(args.labels, f"C_labels_AI_{y}.csv")) for y in YEARS])[["year", "k", "point", "answer"]]
LB = pd.concat([pd.read_csv(J(args.labels, f"C_labels_{y}_B.csv")) for y in YEARS])[["year", "k", "point", "answer"]]
LF = pd.concat([pd.read_csv(J(args.labels, f"C_labels_{y}_adj_third_reader_confirmed.csv")) for y in YEARS])
assert len(LA) == 6750 and len(LB) == 1500 and len(LF) == 1500 and len(CHK) == 60

# ---------------------------------------------------------------- 1. interpreter table
P = (LB.rename(columns={"answer": "B"}).merge(LA.rename(columns={"answer": "A"}), on=["year", "k", "point"])
     .merge(LF[["year", "k", "point", "answer", "origin"]].rename(columns={"answer": "F"}), on=["year", "k", "point"]))
assert len(P) == 1500
T = pd.crosstab(P.A, P.B).reindex(index=[0, 1, 9], columns=[0, 1, 9], fill_value=0)
T.index.name, T.columns.name = "A", "B"
T.to_csv(J(args.out, "C_interpreter_table.csv"))
bb = P[P.A.isin([0, 1]) & P.B.isin([0, 1])]
po = float((bb.A == bb.B).mean()); pa, pb = bb.A.mean(), bb.B.mean(); pe = pa * pb + (1 - pa) * (1 - pb)
kappa = (po - pe) / (1 - pe)
dis = P[P.A != P.B].assign(type=lambda d: "A" + d.A.astype(str) + "_B" + d.B.astype(str))
DF = dis.groupby(["type", "origin"]).F.value_counts().unstack(fill_value=0).reindex(columns=[0, 1, 9], fill_value=0)
DF.columns = ["final_0", "final_1", "final_9"]
DF.reset_index().to_csv(J(args.out, "C_disagreements_final.csv"), index=False)
assert int((P[(P.A == P.B)].F != P[(P.A == P.B)].A).sum()) == 0      # agreements keep their answer


# ---------------------------------------------------------------- cell values and the estimator
def frac(L):
    L = L.copy(); L["cell"] = L.year.astype(str) + "_" + L.k.astype(str)
    f = vm.cell_burned_fraction(L, "cell", "answer", MIN_POINTS)
    f["year"] = f.cell.str[:4].astype(int); f["k"] = f.cell.str[5:].astype(int); f["km2"] = f.p * CELL_KM2
    return f[["year", "k", "n01", "km2"]]


def cells(L2):
    C = KC[["year", "k", "cid", "stratum"]].merge(CHK, on=["year", "k"], how="left")
    C["in2"] = C.in2.fillna(False).astype(bool)
    for L, n in ((LA, "a1"), (L2, "a2"), (LB, "b2")):
        C = C.merge(frac(L).rename(columns={"km2": n, "n01": "n01_" + n}), on=["year", "k"], how="left", validate="1:1")
    return C


C = cells(LF[["year", "k", "point", "answer"]])
TA, D0, T0 = vm.two_phase_total(C, N, MAIN)
TB = vm.two_phase_total(C, N, MAIN, a2="b2")[2]

# ---------------------------------------------------------------- 2. correction by type of disagreement
masks = {"none (labels of A in the check cells)": P.A < 0,
         "0-1 disagreements (third reader)": (P.A != P.B) & P.A.isin([0, 1]) & P.B.isin([0, 1]),
         "disagreements with B = 9 (adjudicated by B)": (P.A != P.B) & (P.B == 9) & P.A.isin([0, 1]),
         "disagreements with A = 9 (adjudicated by B)": (P.A != P.B) & (P.A == 9),
         "all (final labels)": P.A >= 0}
rows = []
for name, mk in masks.items():
    L2 = P[["year", "k", "point", "A"]].rename(columns={"A": "answer"}).copy()
    L2.loc[mk.values, "answer"] = P.loc[mk.values, "F"].values
    r = vm.two_phase_total(cells(L2), N, MAIN)
    rows.append(dict(labels=name, points=int(mk.sum()), T_A=r[0], D=r[1], T=r[2]))
CT = pd.DataFrame(rows); CT.to_csv(J(args.out, "C_correction_by_type.csv"), index=False)
assert abs(CT.iloc[-1]["T"] - T0) < 1e-9

# ---------------------------------------------------------------- 3. realized phase sizes
c1 = C[C.a1.notna()]
PS = pd.DataFrame({"sampled": C.groupby(["year", "stratum"]).size(), "phase1_valid": c1.groupby(["year", "stratum"]).size(),
                   "checked": C[C.in2].groupby(["year", "stratum"]).size(),
                   "phase2_valid_final": c1[c1.in2 & c1.a2.notna()].groupby(["year", "stratum"]).size(),
                   "phase2_valid_B": c1[c1.in2 & c1.b2.notna()].groupby(["year", "stratum"]).size()}).fillna(0).astype(int)
PS.reset_index().to_csv(J(args.out, "C_phase_sizes.csv"), index=False)

# ---------------------------------------------------------------- 4. influence of each check cell
n1y = c1.groupby("year").size(); n1h = c1.groupby(["year", "stratum"]).size()
rows = []
for i in C.index[C.in2]:
    r = C.loc[i]; Cm = C.copy(); Cm.loc[i, "in2"] = False
    yy = C[C.year == r.year]
    n2f, n2b = int((yy.in2 & yy.a2.notna()).sum()), int((yy.in2 & yy.b2.notna()).sum())
    w = lambda n2: (n1y[r.year] / n2) * (N[(r.year, r.stratum)] / n1h[(r.year, r.stratum)])
    main = r.stratum in MAIN
    rows.append(dict(year=int(r.year), k=int(r.k), stratum=r.stratum, main_group=main, points01_A=r.n01_a1,
                     points01_final=r.n01_a2, points01_B=r.n01_b2, km2_A=r.a1, km2_final=r.a2, km2_B=r.b2,
                     weight_final=w(n2f), weight_B=w(n2b) if pd.notna(r.b2) else np.nan,
                     contribution_final=w(n2f) * (r.a2 - r.a1) if main else 0.0,
                     contribution_B=w(n2b) * (r.b2 - r.a1) if (main and pd.notna(r.b2)) else 0.0,
                     dT_dropped_final=vm.two_phase_total(Cm, N, MAIN)[2] - T0,
                     dT_dropped_B=vm.two_phase_total(Cm, N, MAIN, a2="b2")[2] - TB))
INF = pd.DataFrame(rows); INF.to_csv(J(args.out, "C_check_cell_influence.csv"), index=False)
assert abs(INF.contribution_final.sum() - D0) < 1e-6

F = float(POP[POP.stratum.isin(MAIN)].finn_km2.sum())
lo, hi = T0 + INF.dT_dropped_final.min(), T0 + INF.dT_dropped_final.max()
top = INF.loc[INF.contribution_final.idxmax()]; topb = INF.loc[INF.contribution_B.idxmax()]
with open(J(args.out, "C_review_round2_summary.txt"), "w", encoding="utf-8") as fh:
    for line in [
        f"check points 1,500; both 0/1: {len(bb)}; agreement {po:.4f}; kappa {kappa:.4f}",
        "A x B (rows A, columns B; 0, 1, 9): " + "; ".join(" ".join(str(int(v)) for v in T.loc[a]) for a in (0, 1, 9)),
        f"disagreements {len(dis)}: 0-1 {int(masks['0-1 disagreements (third reader)'].sum())}, with a 9 "
        f"{len(dis) - int(masks['0-1 disagreements (third reader)'].sum())}",
        "correction of the main group by type: " + "; ".join(f"{r.labels}: D = {r.D:.1f} km2" for r in CT.itertuples()),
        f"phase 1: {len(c1)} of {len(C)} cells with >= {MIN_POINTS} points; phase 2 final "
        f"{int((c1.in2 & c1.a2.notna()).sum())} of 60; with the labels of B {int((c1.in2 & c1.b2.notna()).sum())} of 60",
        f"main-group total {T0:.1f} km2 (labels of B {TB:.1f}); one check cell dropped: {lo:.1f} to {hi:.1f} km2, "
        f"FINN/burned {F / hi:.2f} to {F / lo:.2f}",
        f"largest contribution (final): {int(top.year)} k{int(top.k)} {top.stratum}, {top.contribution_final:.1f} km2, "
        f"weight {top.weight_final:.1f}",
        f"largest contribution (B): {int(topb.year)} k{int(topb.k)} {topb.stratum}, {topb.contribution_B:.1f} of "
        f"{INF.contribution_B.sum():.1f} km2"]:
        print(line); fh.write(line + "\n")
