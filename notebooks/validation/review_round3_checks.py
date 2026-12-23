#!/usr/bin/env python3
"""review_round3_checks.py - checks of Parts B and C asked by the third round of adversarial reviews (18 Dec 2026).
Written after the results; it changes no estimate and no file of run_partC.py or of Part B.

Part C (labels and design of partC_results):
  1. paired diagnostics of the main group (S1, S2, S3a, S4a; 2020-2022): the two-phase total with the final labels and
     with the labels of B on the same check cells and on the same points, to separate the effect of the interpreter
     from the effect of the cells that enter the second phase;
  2. positive and negative specific agreement of A and B at the points both labeled 0 or 1 (Cicchetti and Feinstein
     1990): 2a / (2a + b + c) and 2d / (2d + b + c);
  3. MapBiomas Fire at the points: burned, mapped and overlap totals, omission (1 - overlap / burned) and commission
     (1 - overlap / mapped) with the first-phase ratio estimator of Section S32 (as published) and with the two-phase
     estimator, for all cells and for the main group, against the census MapBiomas area of the sampled strata.
Part B (partB_results):
  4. days without a near-real-time FINN file among the 646 valid days, the noise and threshold without them, and the
     minimum CO emission rate at the overpass that the mass balance detects, E_min = threshold x U x W x M_CO, against
     the rate implied by FINN (flat profile).

Run from notebooks/validation/:
    python review_round3_checks.py
Outputs: partC_results/review_round3/ (C_paired_diagnostics.csv, C_specific_agreement.csv, C_mapbiomas_estimators.csv)
and partB_results/review_round3/ (B_detection_limit.csv, B_missing_file_days.csv), with review_round3_summary.txt."""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--partc", default="partC_results")
ap.add_argument("--partb", default="partB_results")
ap.add_argument("--nrt", default="../../results/FINN_check/out/nrt_coverage.csv")
ap.add_argument("--valmath-dir", default=".")
args = ap.parse_args()
sys.path.insert(0, os.path.abspath(args.valmath_dir))
import valmath as vm  # noqa: E402

J = os.path.join
OC, OB = J(args.partc, "review_round3"), J(args.partb, "review_round3")
os.makedirs(OC, exist_ok=True); os.makedirs(OB, exist_ok=True)
lines = []


def L(*a):
    s = " ".join(map(str, a)); print(s); lines.append(s)


YEARS, MAIN, MIN_POINTS = [2020, 2021, 2022], ["S1", "S2", "S3a", "S4a"], 13
KC = pd.read_csv(J(args.partc, "design", "C_cells_key_v2.csv"))
POP = pd.read_csv(J(args.partc, "design", "C_population_v2.csv"))
N = {(int(r.year), r.stratum): int(r.N) for r in POP.itertuples()}
CHK = pd.read_csv(J(args.partc, "inputs", "C_check_sample.csv"))
CHK = CHK[CHK.in_check.astype(str) == "True"][["year", "k"]].assign(in2=True)
LA = pd.concat([pd.read_csv(J(args.partc, "labels", f"C_labels_AI_{y}.csv")) for y in YEARS])[["year", "k", "point", "answer"]]
LB = pd.concat([pd.read_csv(J(args.partc, "labels", f"C_labels_{y}_B.csv")) for y in YEARS])[["year", "k", "point", "answer"]]
LF = pd.concat([pd.read_csv(J(args.partc, "labels", f"C_labels_{y}_adj_third_reader_confirmed.csv"))
                for y in YEARS])[["year", "k", "point", "answer"]]
assert len(LA) == 6750 and len(LB) == 1500 and len(LF) == 1500 and len(CHK) == 60
F_MAIN = float(POP[POP.stratum.isin(MAIN)].finn_km2.sum())


def frac(Lab):
    Lab = Lab.copy(); Lab["cell"] = Lab.year.astype(str) + "_" + Lab.k.astype(str)
    f = vm.cell_burned_fraction(Lab, "cell", "answer", MIN_POINTS)
    f["year"] = f.cell.str[:4].astype(int); f["k"] = f.cell.str[5:].astype(int); f["km2"] = f.p
    return f[["year", "k", "km2"]]


def cells(L2):
    C = KC[["year", "k", "stratum"]].merge(CHK, on=["year", "k"], how="left")
    C["in2"] = C.in2.fillna(False).astype(bool)
    C = C.merge(frac(LA).rename(columns={"km2": "a1"}), on=["year", "k"], how="left")
    return C.merge(frac(L2).rename(columns={"km2": "a2"}), on=["year", "k"], how="left")


T = lambda C: vm.two_phase_total(C, N, MAIN)[2]
n2 = lambda C: int((C.in2 & C.a2.notna() & C.a1.notna()).sum())

# ---------------------------------------------------------------- 1. paired diagnostics
P = (LB.rename(columns={"answer": "B"}).merge(LA.rename(columns={"answer": "A"}), on=["year", "k", "point"])
     .merge(LF.rename(columns={"answer": "F"}), on=["year", "k", "point"]))
assert len(P) == 1500
both = P.A.isin([0, 1]) & P.B.isin([0, 1])
Cf, Cb = cells(LF), cells(LB)
elig_b = Cb.set_index(["year", "k"]).a2.notna()
Cf45 = Cf.copy()
Cf45.loc[~Cf45.set_index(["year", "k"]).index.map(elig_b).fillna(False).values & Cf45.in2.values, "a2"] = np.nan
LFj = P.assign(answer=np.where(both, P.F, 9))[["year", "k", "point", "answer"]]
LBj = P.assign(answer=np.where(both, P.B, 9))[["year", "k", "point", "answer"]]
Cfj, Cbj = cells(LFj), cells(LBj)
assert (Cfj.a2.notna() == Cbj.a2.notna()).all()
LF450 = P.assign(answer=np.where((P.B == 9) & P.A.isin([0, 1]), 9, P.F))[["year", "k", "point", "answer"]]
C450 = cells(LF450)
rows = []
for name, C in (("final labels, 60 check cells (primary)", Cf), ("labels of B", Cb),
                ("final labels on the check cells usable with the labels of B", Cf45),
                ("final labels, points labeled 0 or 1 by both A and B", Cfj),
                ("labels of B, points labeled 0 or 1 by both A and B", Cbj),
                ("final labels, points that B could not judge left unlabeled", C450)):
    t = T(C); rows.append(dict(estimate=name, phase2_cells=n2(C), T_km2=t, finn_km2=F_MAIN, finn_over_T=F_MAIN / t))
PD = pd.DataFrame(rows); PD.round(4).to_csv(J(OC, "C_paired_diagnostics.csv"), index=False)
L("Part C, main group (FINN area %.1f km2)" % F_MAIN)
for r in PD.itertuples():
    L("   %-62s phase-2 cells %2d  T %7.1f km2  FINN/T %.2f" % (r.estimate, r.phase2_cells, r.T_km2, r.finn_over_T))
assert [round(x, 2) for x in PD.finn_over_T] == [1.76, 0.85, 1.79, 1.74, 0.86, 1.66]
L("   check cells usable with the labels of B, per year:",
  Cb[Cb.in2 & Cb.a2.notna() & Cb.a1.notna()].groupby("year").size().to_dict())
L("   final label equal to the label of A at %.1f%% of the 1,500 check points" % (100 * (P.F == P.A).mean()))

# ---------------------------------------------------------------- 2. specific agreement
Jb = P[both]
a = int(((Jb.A == 1) & (Jb.B == 1)).sum()); b = int(((Jb.A == 1) & (Jb.B == 0)).sum())
c = int(((Jb.A == 0) & (Jb.B == 1)).sum()); d = int(((Jb.A == 0) & (Jb.B == 0)).sum())
SA = pd.DataFrame([dict(points=len(Jb), both_burned=a, A_burned_B_unburned=b, A_unburned_B_burned=c, both_unburned=d,
                        overall_pct=100 * (a + d) / len(Jb), positive_specific_pct=100 * 2 * a / (2 * a + b + c),
                        negative_specific_pct=100 * 2 * d / (2 * d + b + c))])
SA.round(2).to_csv(J(OC, "C_specific_agreement.csv"), index=False)
L("   A and B at %d points labeled 0 or 1 by both: a=%d b=%d c=%d d=%d; overall %.1f%%, positive specific %.1f%%, "
  "negative specific %.1f%%" % (len(Jb), a, b, c, d, SA.overall_pct[0], SA.positive_specific_pct[0], SA.negative_specific_pct[0]))
assert (a, b, c, d) == (60, 8, 97, 871)

# ---------------------------------------------------------------- 3. MapBiomas Fire at the points
PM = pd.read_csv(J(args.partc, "design", "C_points_mb.csv")).rename(columns={"j": "point"})
PM["mapped"] = PM.mb_month.between(6, 11).astype(int)


def per_cell(Lab):
    x = (Lab.merge(KC[["year", "k", "cid", "stratum"]], on=["year", "k"])
         .merge(PM[["cid", "point", "mapped"]], on=["cid", "point"], how="left", validate="1:1"))
    assert x.mapped.notna().all()
    x = x[x.answer.isin([0, 1])].assign(bm=lambda q: ((q.answer == 1) & (q.mapped == 1)).astype(int))
    g = x.groupby(["year", "k", "stratum"]).agg(n01=("answer", "size"), b=("answer", "sum"), m=("mapped", "sum"),
                                                bm=("bm", "sum")).reset_index()
    return g[g.n01 >= MIN_POINTS]


# first phase as published (S32): final labels in the check cells, labels of A elsewhere; mean of cell fractions by
# year and stratum (strata with at least two cells) times N
LFIN = LA.merge(CHK, on=["year", "k"], how="left")
LFIN = pd.concat([LFIN[LFIN.in2.isna()][["year", "k", "point", "answer"]], LF])
per = per_cell(LFIN)
rowsM = []
for grp, st in (("all cells", None), ("main group", MAIN)):
    q = per if st is None else per[per.stratum.isin(st)]
    q = q[q.groupby(["year", "stratum"]).b.transform("size") >= 2]
    est = lambda col: sum(N[(y, h)] * (g_[col] / g_.n01).mean() for (y, h), g_ in q.groupby(["year", "stratum"]))
    B1, M1, O1 = est("b"), est("m"), est("bm")
    rowsM.append(dict(group=grp, estimator="first phase (final labels in check cells, A elsewhere)", burned_km2=B1,
                      mapped_points_km2=M1, overlap_km2=O1, omission=1 - O1 / B1, commission=1 - O1 / M1,
                      mapped_over_burned=O1 / B1))
# two-phase: labels of A in phase 1, final labels in phase 2, for each of burned, mapped and overlap
CA = per_cell(LA)
CF2 = per_cell(LF)
CC = KC[["year", "k", "stratum"]].merge(CHK, on=["year", "k"], how="left"); CC["in2"] = CC.in2.fillna(False).astype(bool)
for qn in ("b", "m", "bm"):
    CC = CC.merge(CA[["year", "k"]].assign(**{qn + "1": CA[qn] / CA.n01}), on=["year", "k"], how="left")
    CC = CC.merge(CF2[["year", "k"]].assign(**{qn + "2": CF2[qn] / CF2.n01}), on=["year", "k"], how="left")
for grp, st in (("all cells", None), ("main group", MAIN)):
    Tb, Tm, Tbm = (vm.two_phase_total(CC, N, st, a1=qn + "1", a2=qn + "2")[2] for qn in ("b", "m", "bm"))
    rowsM.append(dict(group=grp, estimator="two-phase (A in phase 1, final labels in phase 2)", burned_km2=Tb,
                      mapped_points_km2=Tm, overlap_km2=Tbm, omission=1 - Tbm / Tb, commission=1 - Tbm / Tm,
                      mapped_over_burned=Tbm / Tb))
MB = pd.DataFrame(rowsM)
MB["census_mapbiomas_km2"] = [POP.mb_km2.sum() if g_ == "all cells" else POP[POP.stratum.isin(MAIN)].mb_km2.sum()
                              for g_ in MB.group]
MB.round(4).to_csv(J(OC, "C_mapbiomas_estimators.csv"), index=False)
L("MapBiomas Fire at the points (June-November)")
for r in MB.itertuples():
    L("   %-10s %-55s burned %7.1f mapped %6.1f overlap %6.1f km2 | omission %.3f commission %.3f mapped/burned %.3f | "
      "census mapped %.1f km2" % (r.group, r.estimator, r.burned_km2, r.mapped_points_km2, r.overlap_km2, r.omission,
                                  r.commission, r.mapped_over_burned, r.census_mapbiomas_km2))
fp = MB[(MB.group == "all cells") & MB.estimator.str.startswith("first")].iloc[0]
assert (round(fp.omission, 3), round(fp.commission, 3)) == (0.886, 0.146)

# ---------------------------------------------------------------- 4. Part B: missing files and detection limit
B = pd.read_csv(J(args.partb, "B_days.csv"), parse_dates=["date"])
BS = json.load(open(J(args.partb, "B_settings.json")))
cov = pd.read_csv(args.nrt, parse_dates=["date"])
miss = set(cov.loc[cov["locations"].fillna("").str.strip() == "", "date"])
win = sorted(x for x in miss if 6 <= x.month <= 11)
B["nrt_missing"] = B.date.isin(miss)
se = B[B.date.dt.month.between(7, 10)]
p90F, p90G = se.E_FINN_flat.quantile(0.9), se.E_GFAS_flat.quantile(0.9)
nul = (B.E_FINN_flat <= 0.02 * p90F) & (B.E_GFAS_flat <= 0.02 * p90G)
cols = ["dexp_FINN_flat", "dexp_FINN_GOES-16 FRP", "dexp_GFAS_flat", "dexp_GFAS_GOES-16 FRP"]


def screen(Bx, nm):
    mu = Bx.loc[nm, "delta_obs"].median(); sg = 1.4826 * np.median(np.abs(Bx.loc[nm, "delta_obs"] - mu))
    return dict(days=len(Bx), null_days=int(nm.sum()), mu0=mu, sigma0=sg, threshold=2 * sg,
                **{"informative_" + c_[5:]: int((Bx[c_] > 2 * sg).sum()) for c_ in cols})


r_all, r_k = screen(B, nul), screen(B[~B.nrt_missing], nul[~B.nrt_missing])
assert r_all["null_days"] == BS["null_days"] == 313 and abs(r_all["sigma0"] - BS["sigma0"]) < 1e-12
pd.DataFrame([dict(case="as published", **r_all), dict(case="without days lacking a near-real-time file", **r_k)]).to_csv(
    J(OB, "B_missing_file_days.csv"), index=False)
L("Part B: June-November days without a near-real-time FINN file %d (2024: %d, 2025: %d); among the 646 valid days %d, "
  "of which null days %d" % (len(win), sum(x.year == 2024 for x in win), sum(x.year == 2025 for x in win),
                             int(B.nrt_missing.sum()), int((B.nrt_missing & nul).sum())))
L("   as published: %d days, %d null, threshold %.3e mol m-2, informative days %s" % (
    r_all["days"], r_all["null_days"], r_all["threshold"], [r_all["informative_" + c_[5:]] for c_ in cols]))
L("   without those days: %d days, %d null, threshold %.3e mol m-2, informative days %s" % (
    r_k["days"], r_k["null_days"], r_k["threshold"], [r_k["informative_" + c_[5:]] for c_ in cols]))
W_M = (BS["L_km"] + 2 * BS["margin_km"]) * 1e3                 # strip width: side of the box plus a margin at each end (m)
M_CO = 28.010e-3                                                # kg mol-1
assert W_M == 200e3
pos = B.dexp_FINN_flat > 0                                      # the implied differences use the same width and molar mass
assert np.allclose(B.E_FINN_flat[pos], B.dexp_FINN_flat[pos] * B.U[pos] * W_M * M_CO, rtol=1e-3)
Emin = r_all["threshold"] * B.U * W_M * M_CO                    # kg s-1
qs = lambda s: np.percentile(s, [10, 50, 90])
DL = pd.DataFrame({"quantity": ["minimum detectable CO rate (kg/s)", "minimum detectable CO rate (kt/day)",
                                "FINN implied rate, flat profile (kg/s)", "FINN / minimum detectable"],
                   "p10": [qs(Emin)[0], qs(Emin)[0] * 0.0864, np.percentile(B.E_FINN_flat, 10), np.percentile(B.E_FINN_flat / Emin, 10)],
                   "p50": [qs(Emin)[1], qs(Emin)[1] * 0.0864, B.E_FINN_flat.median(), np.median(B.E_FINN_flat / Emin)],
                   "p90": [qs(Emin)[2], qs(Emin)[2] * 0.0864, B.E_FINN_flat.quantile(0.9), np.percentile(B.E_FINN_flat / Emin, 90)],
                   "max": [Emin.max(), Emin.max() * 0.0864, B.E_FINN_flat.max(), (B.E_FINN_flat / Emin).max()]})
DL.to_csv(J(OB, "B_detection_limit.csv"), index=False)
L("   minimum detectable CO rate at the overpass, kg/s (p10, p50, p90): %s = kt/day %s" % (
    np.round(qs(Emin), 1), np.round(qs(Emin) * 0.0864, 2)))
L("   FINN implied rate, flat profile, kg/s (p50, p90, max): %s; July-September median %.2f" % (
    np.round([B.E_FINN_flat.median(), B.E_FINN_flat.quantile(0.9), B.E_FINN_flat.max()], 2),
    B[B.date.dt.month.between(7, 9)].E_FINN_flat.median()))
L("   FINN / minimum detectable (p50, p90, max): %s" % np.round(
    [np.median(B.E_FINN_flat / Emin), np.percentile(B.E_FINN_flat / Emin, 90), (B.E_FINN_flat / Emin).max()], 3))
for p in (J(OC, "review_round3_summary.txt"), J(OB, "review_round3_summary.txt")):
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
