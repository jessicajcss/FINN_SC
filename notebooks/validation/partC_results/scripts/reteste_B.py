#!/usr/bin/env python3
"""reteste_B.py - second labeling session of interpreter B on the 60 check cells of Part C (19 Dec 2026; step 3 of the
labeling sequence of the manuscript and of the SI, 21 Dec 2026).

The first author labeled the check sample on 13 Dec 2026 from pages that showed the labeling rule without the eight
operational definitions of protocol Section 4 (labels/C_labels_<year>_B.csv). After reading the illustrated guide to the
rule she labeled the 60 cells again on reteste_B/C_reteste_B_60.html (60 items in a random order, no cell identity, no
earlier label). The rule fixed in the Section-14 log on 18 Dec 2026 12:55, before that page was sent, sets these labels
in place of those of 13 Dec as the labels of B (sensitivity set 3 of protocol Section 10); the final labels and the
primary estimate are unchanged. Log entry of 19 Dec 14:17: receipt, checks, and the note on the guide.

This script
  1. checks the export and the sealed key (SHA-256 written in the log before the session; key rebuilt from the seed);
  2. writes labels/C_labels_<year>_B_repeat.csv (year, k, point, answer);
  3. crosses the answers of A, of B (both sessions) and the final labels at the 1,500 check points: tables, agreement,
     Cohen's kappa, positive and negative specific agreement (Cicchetti and Feinstein 1990);
  4. computes sensitivity set 3 with the labels of the second session, with the estimator, the seed and the 1,000
     bootstrap replicates of run_partC.py, after reproducing the set-3 values of the first session delivered on 17 Dec;
  5. leaves one check cell out at a time, and repeats the paired diagnostics of review_round3_checks.py;
  6. follows the three steps of the labeling at the check points (manuscript and SI): step 1, labels of A;
     step 2, blind labels of B (13 Dec); step 3, with the guide, the third reader at the points where A and B differed
     between 0 and 1 and the repeat labeling of B. It counts, at the points where A and B differed in step 2, how the
     final labels and the labels of B of step 3 compare with each earlier answer.

Run from notebooks/validation/partC_results:   python scripts/reteste_B.py
Outputs: labels/C_labels_<year>_B_repeat.csv and reteste_B/results/ (tables and reteste_B_summary.txt)."""
import hashlib
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                                   # partC_results
sys.path.insert(0, os.path.dirname(ROOT))                      # notebooks/validation (valmath.py)
import valmath as vm  # noqa: E402

J = os.path.join
OUT = J(ROOT, "reteste_B", "results")
os.makedirs(OUT, exist_ok=True)
YEARS = [2020, 2021, 2022]
SEED, N_BOOT, MIN_POINTS = 20261213, 1000, 13                  # as in run_partC.py
GROUPS = {"FINN cells and next cells (S1, S2, S3a, S4a)": ["S1", "S2", "S3a", "S4a"],
          "FINN cells (S1, S2)": ["S1", "S2"],
          "other cells near fires (S3b, S4b)": ["S3b", "S4b"],
          "far cells (S5g, S5o)": ["S5g", "S5o"],
          "all cells": ["S1", "S2", "S3a", "S3b", "S4a", "S4b", "S5g", "S5o"]}
MAIN = "FINN cells and next cells (S1, S2, S3a, S4a)"
KEY_SHA = "2942124f14fc3054b6ce90a173d6941c2372408f2d78d117eaaa7480eb2c1a8d"   # Section-14 log, 18 Dec 12:55
CSV_SHA = "455a2888ba1e000a048143d53d1342d97c6fc3c80703606d6c029f08d5c59124"   # Section-14 log, 19 Dec 14:17
lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    lines.append(s)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# ---------------------------------------------------------------- 1. export and key
F_RT, F_KEY = J(ROOT, "reteste_B", "C_reteste_B_60.csv"), J(ROOT, "reteste_B", "sealed", "C_reteste_B_60_key.csv")
assert sha(F_RT) == CSV_SHA and sha(F_KEY) == KEY_SHA
RT, KEY = pd.read_csv(F_RT), pd.read_csv(F_KEY)
assert list(RT.columns) == ["item", "point", "answer"] and len(RT) == 1500 and set(RT.item) == set(range(1, 61))
assert RT.groupby("item").point.apply(lambda s: sorted(s) == list(range(1, 26))).all() and RT.answer.isin([0, 1, 9]).all()
CHK = pd.read_csv(J(ROOT, "inputs", "C_check_sample.csv"))
CHK = CHK[CHK.in_check.astype(str) == "True"][["year", "k"]].assign(in2=True)
assert len(CHK) == 60
cells_sorted = sorted(map(tuple, CHK[["year", "k"]].values.tolist()))
perm = np.random.default_rng(20261218).permutation(60)
assert [tuple(x) for x in KEY[["year", "k"]].values.tolist()] == [cells_sorted[j] for j in perm]
say("Second session of B: export and sealed key match the SHA-256 of the log; 60 items x 25 points; key rebuilt from the seed")

# ---------------------------------------------------------------- 2. labels of the second session
B2 = RT.merge(KEY[["item", "year", "k"]], on="item")[["year", "k", "point", "answer"]].sort_values(["year", "k", "point"])
B2 = B2.reset_index(drop=True)
for y in YEARS:
    B2[B2.year == y].to_csv(J(ROOT, "labels", f"C_labels_{y}_B_repeat.csv"), index=False)
rd = lambda pat: pd.concat([pd.read_csv(J(ROOT, "labels", pat.format(y))) for y in YEARS], ignore_index=True)[
    ["year", "k", "point", "answer"]]
LA, B1, LF = rd("C_labels_AI_{}.csv"), rd("C_labels_{}_B.csv"), rd("C_labels_{}_adj_third_reader_confirmed.csv")
assert len(LA) == 6750 and len(B1) == 1500 and len(LF) == 1500
P = (B1.rename(columns={"answer": "B1"}).merge(B2.rename(columns={"answer": "B2"}), on=["year", "k", "point"])
     .merge(LA.rename(columns={"answer": "A"}), on=["year", "k", "point"])
     .merge(LF.rename(columns={"answer": "F"}), on=["year", "k", "point"]))
assert len(P) == 1500
P.to_csv(J(OUT, "C_reteste_points_joined.csv"), index=False)

# ---------------------------------------------------------------- 3. tables and agreement
say("Answers 0/1/9 at the 1,500 check points: " + "; ".join(
    "%s %d/%d/%d" % (n, *[int((P[c] == v).sum()) for v in (0, 1, 9)])
    for n, c in (("A", "A"), ("B first session", "B1"), ("B second session", "B2"), ("final", "F"))))


def table(a, b, name):
    t = pd.crosstab(P[a], P[b]).reindex(index=[0, 1, 9], columns=[0, 1, 9], fill_value=0)
    t["Total"] = t.sum(axis=1)
    t.loc["Total"] = t.sum(axis=0)
    t.index.name, t.columns.name = a, b
    t.to_csv(J(OUT, name))
    return t


TAB = table("A", "B2", "C_table_A_by_B_second_session.csv")
table("B1", "B2", "C_table_B_first_by_second_session.csv")
table("F", "B2", "C_table_final_by_B_second_session.csv")
say("A (rows) by B second session (columns), 0/1/9/total: " + "; ".join(
    " ".join(str(int(v)) for v in TAB.loc[i]) for i in (0, 1, 9, "Total")))


def agree(a, b):
    m = P[a].isin([0, 1]) & P[b].isin([0, 1])
    x, y = P.loc[m, a], P.loc[m, b]
    po = float((x == y).mean())
    pe = float(x.mean() * y.mean() + (1 - x.mean()) * (1 - y.mean()))
    n11, n10 = int(((x == 1) & (y == 1)).sum()), int(((x == 1) & (y == 0)).sum())
    n01, n00 = int(((x == 0) & (y == 1)).sum()), int(((x == 0) & (y == 0)).sum())
    k_vm = vm.cohen_kappa(x.values, y.values)[1]
    assert abs(k_vm - (po - pe) / (1 - pe)) < 1e-9
    return dict(points=int(m.sum()), both_1=n11, first_1_second_0=n10, first_0_second_1=n01, both_0=n00,
                overall_pct=100 * po, kappa=(po - pe) / (1 - pe), positive_specific_pct=100 * 2 * n11 / (2 * n11 + n10 + n01),
                negative_specific_pct=100 * 2 * n00 / (2 * n00 + n10 + n01))


AG = pd.DataFrame({"A vs B second session": agree("A", "B2"), "A vs B first session": agree("A", "B1"),
                   "B first vs second session": agree("B1", "B2"), "final vs B second session": agree("F", "B2")}).T
AG.round(4).to_csv(J(OUT, "C_reteste_agreement.csv"))
for n, r in AG.iterrows():
    say("   %-28s points %4d  1/1 %3d  1/0 %3d  0/1 %3d  0/0 %4d  overall %.1f%%  kappa %.2f  specific +%.1f%% -%.1f%%" % (
        n, r.points, r.both_1, r.first_1_second_0, r.first_0_second_1, r.both_0, r.overall_pct, r.kappa,
        r.positive_specific_pct, r.negative_specific_pct))
pc = P.groupby(["year", "k"]).agg(**{f"{s}_{v}": (s, (lambda v: lambda x: int((x == v).sum()))(v))
                                     for s in ("A", "B1", "B2", "F") for v in (0, 1, 9)}).reset_index()
pc.to_csv(J(OUT, "C_reteste_per_cell.csv"), index=False)
KCs = pd.read_csv(J(ROOT, "design", "C_cells_key_v2.csv"))[["year", "k", "stratum", "finn_km2", "mb_km2"]]
cc = pc.merge(KCs, on=["year", "k"]).merge(KEY[["year", "k", "item"]], on=["year", "k"])
cc["B2_minus_F"] = cc.B2_1 - cc.F_1                                   # burned points, second session minus final labels
cc["group"] = np.where(cc.stratum.isin(GROUPS[MAIN]), "main", "outside main")
cc.to_csv(J(OUT, "C_reteste_cells_compare.csv"), index=False)
say("   burned points in the main group / outside it: " + "; ".join("%s %d/%d" % (
    n, int(cc.loc[cc.group == "main", c + "_1"].sum()), int(cc.loc[cc.group != "main", c + "_1"].sum()))
    for n, c in (("A", "A"), ("B first", "B1"), ("B second", "B2"), ("final", "F"))))
for s, n in (("B1", "first"), ("B2", "second")):
    say("   B %s session: cells all 0 %d, all 9 %d, with fewer than %d points 0/1 %d" % (
        n, int((pc[f"{s}_0"] == 25).sum()), int((pc[f"{s}_9"] == 25).sum()), MIN_POINTS,
        int((25 - pc[f"{s}_9"] < MIN_POINTS).sum())))
say("   of the %d answers 9 of the first session, %d became 0 in the second; of its %d answers 1, %d became 0" % (
    int((P.B1 == 9).sum()), int(((P.B1 == 9) & (P.B2 == 0)).sum()), int((P.B1 == 1).sum()),
    int(((P.B1 == 1) & (P.B2 == 0)).sum())))

# ---------------------------------------------------------------- 4. sensitivity set 3 (estimator of run_partC.py)
KC = pd.read_csv(J(ROOT, "design", "C_cells_key_v2.csv"))
POP = pd.read_csv(J(ROOT, "design", "C_population_v2.csv"))
N = {(int(r.year), r.stratum): int(r.N) for r in POP.itertuples()}


def frac(L):
    L = L.copy()
    L["cell"] = L.year.astype(str) + "_" + L.k.astype(str)
    f = vm.cell_burned_fraction(L, "cell", "answer", MIN_POINTS)
    f["year"] = f.cell.str[:4].astype(int)
    f["k"] = f.cell.str[5:].astype(int)
    f["km2"] = f.p
    return f[["year", "k", "n01", "b", "p", "km2"]]


def cells(LB, LFIN=LF):
    C = KC[["year", "k", "cid", "stratum", "finn_km2", "mb_km2"]].merge(CHK, on=["year", "k"], how="left")
    C["in2"] = C.in2.fillna(False).astype(bool)
    for L, name in ((LA, "a1"), (LFIN, "a2"), (LB, "b2")):
        f = frac(L).rename(columns={"km2": name, "n01": "n01_" + name, "b": "b_" + name})
        C = C.merge(f[["year", "k", name, "n01_" + name, "b_" + name]], on=["year", "k"], how="left", validate="1:1")
    return C


def estimate(C, groups, years, tag):
    rows = []
    for g in groups:
        hs = GROUPS[g]
        for yr in years:
            d = C if yr == "all" else C[C.year == yr]
            ys = YEARS if yr == "all" else [yr]
            Ny = {k: v for k, v in N.items() if k[0] in ys}
            TA, D, T = vm.two_phase_total(d, Ny, hs, a2="b2")
            lo, hi, _ = vm.two_phase_bootstrap(d, Ny, hs, n_boot=N_BOOT, seed=SEED, a2="b2")
            pop = POP[POP.year.isin(ys) & POP.stratum.isin(hs)]
            g1 = d[d.stratum.isin(hs) & d.a1.notna()]
            Fk = float(pop.finn_km2.sum())
            rows.append(dict(estimate=tag, group=g, year=yr, N=int(pop.N.sum()), n1=len(g1),
                             n2=int((g1.in2 & g1.b2.notna()).sum()), T_A=TA, D=D, T=T, lo95=lo, hi95=hi, finn_km2=Fk,
                             finn_over_T=Fk / T if T > 0 else np.inf, finn_over_T_lo=Fk / hi if hi > 0 else np.inf,
                             finn_over_T_hi=Fk / lo if lo > 0 else np.inf))
    return pd.DataFrame(rows)


REF = pd.read_csv(J(ROOT, "results_third_reader_confirmed", "C_results_summary_all_estimates.csv"))
ref = REF[(REF.group == MAIN) & (REF.year.astype(str) == "all")].set_index("estimate")
r3 = ref.loc["3. two-phase with B in place of the adjudicated labels"]
C1, C2 = cells(B1), cells(B2)
e1 = estimate(C1, [MAIN], ["all"], "3. labels of B, first session (13 Dec)").iloc[0]
assert np.allclose([e1["T"], e1.lo95, e1.hi95], [r3["T"], r3.lo95, r3.hi95]), "first session does not reproduce the delivered set 3"
E2 = estimate(C2, list(GROUPS), YEARS + ["all"], "3. labels of B, second session (19 Dec)")
E2.to_csv(J(OUT, "C_set3_repeat_estimates.csv"), index=False)
m2 = E2[(E2.group == MAIN) & (E2.year.astype(str) == "all")].iloc[0]
F_MAIN = float(m2.finn_km2)
say("Set 3, main group 2020-2022 (FINN area %.1f km2), two-phase total with the labels of B in the second phase" % F_MAIN)
say("   first session : check cells %2d  T %7.1f (%7.1f-%8.1f) km2  FINN/T %.2f (%.2f-%.2f)  [= delivered 17 Dec]" % (
    e1.n2, e1["T"], e1.lo95, e1.hi95, e1.finn_over_T, e1.finn_over_T_lo, e1.finn_over_T_hi))
say("   second session: check cells %2d  T %7.1f (%7.1f-%8.1f) km2  FINN/T %.2f (%.2f-%.2f)" % (
    m2.n2, m2["T"], m2.lo95, m2.hi95, m2.finn_over_T, m2.finn_over_T_lo, m2.finn_over_T_hi))
for r in E2[(E2.group == MAIN) & (E2.year.astype(str) != "all")].itertuples():
    say("      %s: T %7.1f (%6.1f-%7.1f)  FINN/T %.2f (%.2f-%.2f)" % (r.year, r.T, r.lo95, r.hi95, r.finn_over_T,
                                                                       r.finn_over_T_lo, r.finn_over_T_hi))
# plain recomputation of the total, without valmath
c = C2[C2.a1.notna()]
n1h, n1y = c.groupby(["year", "stratum"]).size(), c.groupby("year").size()
p2 = c[c.in2 & c.b2.notna()]
n2y = p2.groupby("year").size()
T_plain = sum(N[(y, h)] * g.a1.mean() for (y, h), g in c[c.stratum.isin(GROUPS[MAIN])].groupby(["year", "stratum"]))
T_plain += sum((n1y[y] / n2y[y]) * (N[(y, h)] / n1h[(y, h)]) * float((g.b2 - g.a1).sum())
               for (y, h), g in p2[p2.stratum.isin(GROUPS[MAIN])].groupby(["year", "stratum"]))
assert abs(T_plain - m2["T"]) < 1e-9
# range across the label sets of Table S32c (set 5 leaves strata empty and is not comparable)
sets = {"final labels (primary)": float(ref.loc[ref.index.str.startswith("primary")].finn_over_T.iloc[0]),
        "1. A alone": float(ref.loc["1. A alone (phase-1 total)"].finn_over_T),
        "2. A, check cells replaced by the final labels": float(
            ref.loc["2. A with the check cells replaced by adjudicated labels"].finn_over_T),
        "3. labels of B (second session)": float(m2.finn_over_T),
        "4. answers 9 counted as 0": float(ref.loc["4. answers 9 counted as 0"].finn_over_T),
        "4. answers 9 counted as 1": float(ref.loc["4. answers 9 counted as 1"].finn_over_T)}
pd.DataFrame({"label_set": list(sets), "finn_over_T": list(sets.values())}).round(4).to_csv(
    J(OUT, "C_label_sets_ratio.csv"), index=False)
say("   FINN/T across the label sets: " + "; ".join("%s %.2f" % kv for kv in sets.items()))
say("   range across the label sets: %.2f-%.2f" % (min(sets.values()), max(sets.values())))

# ---------------------------------------------------------------- 5. leave one check cell out; paired diagnostics
Tm = lambda C, a2="b2": vm.two_phase_total(C, N, GROUPS[MAIN], a2=a2)[2]
rows = []
p2m = p2[p2.stratum.isin(GROUPS[MAIN])]
for i in C2.index[C2.in2]:
    r = C2.loc[i]
    Cm = C2.copy()
    Cm.loc[i, "in2"] = False
    w = (n1y[r.year] / n2y[r.year]) * (N[(r.year, r.stratum)] / n1h[(r.year, r.stratum)])
    main = r.stratum in GROUPS[MAIN]
    rows.append(dict(year=int(r.year), k=int(r.k), stratum=r.stratum, main_group=main, km2_A=r.a1, km2_B_second=r.b2,
                     weight=w, contribution=w * (r.b2 - r.a1) if main else 0.0, T_without_cell=Tm(Cm)))
LOO = pd.DataFrame(rows)
LOO.to_csv(J(OUT, "C_set3_repeat_leave_one_out.csv"), index=False)
assert abs(LOO.contribution.sum() - m2.D) < 1e-6
top = LOO.loc[LOO.contribution.idxmax()]
say("   one check cell left out: T %.1f-%.1f km2, FINN/T %.2f-%.2f; largest contribution %.1f km2 (%d k %d, %s, weight %.1f)" % (
    LOO.T_without_cell.min(), LOO.T_without_cell.max(), F_MAIN / LOO.T_without_cell.max(), F_MAIN / LOO.T_without_cell.min(),
    top.contribution, top.year, top.k, top.stratum, top.weight))
both = P.A.isin([0, 1]) & P.B2.isin([0, 1])
lab = lambda col, mask: P.assign(answer=np.where(mask, P[col], 9))[["year", "k", "point", "answer"]]
PD = pd.DataFrame([
    dict(estimate="final labels, 60 check cells (primary)", T_km2=Tm(C2, "a2")),
    dict(estimate="labels of B, second session", T_km2=float(m2["T"])),
    dict(estimate="final labels, points labeled 0 or 1 by both A and B", T_km2=Tm(cells(lab("F", both)))),
    dict(estimate="labels of B, points labeled 0 or 1 by both A and B", T_km2=Tm(cells(lab("B2", both)))),
    dict(estimate="final labels, points that B could not judge left unlabeled",
         T_km2=Tm(cells(P.assign(answer=np.where((P.B2 == 9) & P.A.isin([0, 1]), 9, P.F))[["year", "k", "point", "answer"]])))])
PD["finn_over_T"] = F_MAIN / PD.T_km2
PD.round(4).to_csv(J(OUT, "C_set3_repeat_paired.csv"), index=False)
# the same diagnostics for the two sessions side by side (first session as in review_round3_checks.py)
rows = []
for nm, col in (("B1", "B1"), ("B2", "B2")):
    bt = P.A.isin([0, 1]) & P[col].isin([0, 1])
    Cb = cells(P[["year", "k", "point", col]].rename(columns={col: "answer"}))
    Cs = Cb.copy()
    Cs.loc[Cs.in2 & Cs.b2.isna(), "a2"] = np.nan                       # final labels on the cells usable with this session
    n2c = lambda C, a2: int((C.in2 & C[a2].notna() & C.a1.notna()).sum())
    Cfj, Cbj = cells(lab("F", bt)), cells(lab(col, bt))
    C9 = cells(P.assign(answer=np.where((P[col] == 9) & P.A.isin([0, 1]), 9, P.F))[["year", "k", "point", "answer"]])
    for name, C, a2 in (("final labels, 60 check cells (primary)", Cb, "a2"), (f"labels of {nm}", Cb, "b2"),
                        (f"final labels on the check cells usable with {nm}", Cs, "a2"),
                        (f"final labels, points 0/1 for A and {nm}", Cfj, "b2"), (f"{nm}, points 0/1 for A and {nm}", Cbj, "b2"),
                        (f"final labels, points {nm} could not judge unlabeled", C9, "b2")):
        t = Tm(C, a2)
        rows.append(dict(session=nm, estimate=name, phase2_cells=n2c(C, a2), T_km2=round(t, 1), finn_over_T=round(F_MAIN / t, 4)))
pd.DataFrame(rows).to_csv(J(OUT, "C_paired_diagnostics_B1_B2.csv"), index=False)
for r in PD.itertuples():
    say("   %-60s T %7.1f km2  FINN/T %.2f" % (r.estimate, r.T_km2, r.finn_over_T))

# ---------------------------------------------------------------- 6. the three steps at the check points
# Step 1: labels of A. Step 2: blind labels of B (13 Dec, B1). Step 3, with the guide: the third reader at the points where
# A and B1 differed between 0 and 1 (its confirmed answer is the final label F there) and the repeat labeling of B (B2).
# Where A or B1 answered 9, the final label is the decision that B made on 13-14 Dec, before the guide, seeing both answers.
z01 = [0, 1]
dif = P.A != P.B1
d01 = dif & P.A.isin(z01) & P.B1.isin(z01)
d9 = dif & ~d01
TRK = pd.read_csv(J(ROOT, "third_reader", "third_reader_key.csv"))
assert set(map(tuple, TRK.loc[TRK["type"] == "disputed 0-1", ["year", "k", "point"]].values.tolist())) == set(
    map(tuple, P.loc[d01, ["year", "k", "point"]].values.tolist())), "the third reader's 105 points are not the 0-1 differences"
TAB1 = table("A", "B1", "C_table_A_by_B_first_session.csv")
c019 = lambda x: "/".join(str(int((x == v).sum())) for v in (0, 1, 9))
rows = []
for name, msk in (("all check points", pd.Series(True, index=P.index)), ("step 2: A and B gave the same answer", ~dif),
                  ("step 2: A and B differed", dif), ("step 2: differed between 0 and 1", d01),
                  ("step 2: one of the two answered 9", d9), ("step 2: B answered 9 and A 0 or 1", d9 & (P.B1 == 9)),
                  ("step 2: A answered 9 and B 0 or 1", d9 & (P.A == 9))):
    d = P[msk]
    rows.append(dict(points=name, n=len(d), A_0_1_9=c019(d.A), B_step2_0_1_9=c019(d.B1), B_step3_0_1_9=c019(d.B2),
                     final_0_1_9=c019(d.F), final_eq_A=int((d.F == d.A).sum()), final_eq_B_step2=int((d.F == d.B1).sum()),
                     B_step3_eq_A=int((d.B2 == d.A).sum()), B_step3_eq_B_step2=int((d.B2 == d.B1).sum()),
                     B_step3_eq_final=int((d.B2 == d.F).sum())))
S3 = pd.DataFrame(rows).set_index("points")
S3.to_csv(J(OUT, "C_three_steps_points.csv"))
q105 = P[d01]
tr_j, b_j = q105[q105.F.isin(z01)], q105[q105.B2.isin(z01)]
both_j = q105[q105.F.isin(z01) & q105.B2.isin(z01)]
nd = P.B2 != P.F
nd01 = nd & P.B2.isin(z01) & P.F.isin(z01)
say("Three steps at the 1,500 check points (step 1, A; step 2, B blind; step 3, third reader and B with the guide)")
say("   step 2: A and B differed at %d points: %d between 0 and 1 (B alone burned %d, A alone burned %d) and %d with one answer 9 "
    "(B at %d, A at %d)" % (int(dif.sum()), int(d01.sum()), int(((q105.A == 0) & (q105.B1 == 1)).sum()),
                            int(((q105.A == 1) & (q105.B1 == 0)).sum()), int(d9.sum()), int((d9 & (P.B1 == 9)).sum()),
                            int((d9 & (P.A == 9)).sum())))
say("   step 3 at the %d points: third reader judged %d (= A %d, = B of step 2 %d; 9 at %d); B judged %d (= A %d, = her answer of "
    "step 2 %d; 9 at %d); both judged %d and agreed at %d" % (
        len(q105), len(tr_j), int((tr_j.F == tr_j.A).sum()), int((tr_j.F == tr_j.B1).sum()), int((q105.F == 9).sum()),
        len(b_j), int((b_j.B2 == b_j.A).sum()), int((b_j.B2 == b_j.B1).sum()), int((q105.B2 == 9).sum()), len(both_j),
        int((both_j.F == both_j.B2).sum())))
say("   B of step 3 = final label: %d of the %d points that differed in step 2 (%d of %d between 0 and 1; %d of %d with one "
    "answer 9: %d of %d where B answered 9, %d of %d where A did); = A at %d of the %d; changed from step 2 at %d" % (
        S3.loc["step 2: A and B differed", "B_step3_eq_final"], int(dif.sum()),
        S3.loc["step 2: differed between 0 and 1", "B_step3_eq_final"], int(d01.sum()),
        S3.loc["step 2: one of the two answered 9", "B_step3_eq_final"], int(d9.sum()),
        S3.loc["step 2: B answered 9 and A 0 or 1", "B_step3_eq_final"], int((d9 & (P.B1 == 9)).sum()),
        S3.loc["step 2: A answered 9 and B 0 or 1", "B_step3_eq_final"], int((d9 & (P.A == 9)).sum()),
        S3.loc["step 2: A and B differed", "B_step3_eq_A"], int(dif.sum()), int((P[dif].B2 != P[dif].B1).sum())))
say("   B of step 3 differs from the final label at %d of 1,500 points: %d between 0 and 1 (%d read by the third reader, %d not, "
    "in %d cells) and %d with a 9" % (int(nd.sum()), int(nd01.sum()), int((nd01 & d01).sum()), int((nd01 & ~d01).sum()),
                                      P[nd01 & ~d01].groupby(["year", "k"]).ngroups, int((nd & ~nd01).sum())))

# ---------------------------------------------------------------- values quoted in the manuscript and in the SI
a1 = AG.loc["A vs B first session"]
assert (int(a1.points), "%.1f" % a1.overall_pct, "%.2f" % a1.kappa, "%.1f" % a1.positive_specific_pct,
        "%.1f" % a1.negative_specific_pct) == (1036, "89.9", "0.49", "53.3", "94.3")
assert [int(v) for v in TAB1.loc[0]] == [871, 97, 447, 1415] and [int(v) for v in TAB1.loc[1]] == [8, 60, 3, 71]
assert [int(v) for v in TAB1.loc[9]] == [3, 8, 3, 14] and [int(v) for v in TAB1.loc["Total"]] == [882, 165, 453, 1500]
assert "%.0f" % (100 * 453 / 1500) == "30"
assert list(S3.n) == [1500, 934, 566, 105, 461, 450, 11]
assert (len(tr_j), int((tr_j.F == tr_j.A).sum()), int((tr_j.F == tr_j.B1).sum()), int((q105.F == 9).sum())) == (98, 80, 18, 7)
assert (len(b_j), int((b_j.B2 == b_j.A).sum()), int((b_j.B2 == b_j.B1).sum()), int((q105.B2 == 9).sum())) == (100, 75, 25, 5)
assert (len(both_j), int((both_j.F == both_j.B2).sum())) == (93, 76)
assert list(S3.B_step3_eq_final) == [1390, 894, 496, 76, 420, 418, 2] and list(S3.B_step3_eq_A)[2:5] == [504, 75, 429]
assert S3.loc["step 2: B answered 9 and A 0 or 1", ["final_eq_A", "final_0_1_9"]].tolist() == [437, "434/3/13"]
assert S3.loc["step 2: A answered 9 and B 0 or 1", "final_0_1_9"] == "2/1/8"
assert "%.1f" % (100 * S3.loc["all check points", "final_eq_A"] / 1500) == "97.3"
assert (int(nd.sum()), int(nd01.sum()), int((nd01 & ~d01).sum()), int((nd & ~nd01).sum())) == (110, 43, 26, 67)
a2 = AG.loc["A vs B second session"]
assert [int(v) for v in TAB.loc[0]] == [1331, 46, 38, 1415] and [int(v) for v in TAB.loc[1]] == [4, 67, 0, 71]
assert [int(v) for v in TAB.loc[9]] == [6, 8, 0, 14] and [int(v) for v in TAB.loc["Total"]] == [1341, 121, 38, 1500]
assert (int(a2.points), "%.1f" % a2.overall_pct, "%.2f" % a2.kappa, "%.1f" % a2.positive_specific_pct,
        "%.1f" % a2.negative_specific_pct) == (1448, "96.5", "0.71", "72.8", "98.2")
b12 = AG.loc["B first vs second session"]
assert (int(b12.points), "%.1f" % b12.overall_pct, "%.2f" % b12.kappa) == (1022, "90.6", "0.59")
fb = AG.loc["final vs B second session"]
assert (int(fb.points), "%.1f" % fb.overall_pct, "%.2f" % fb.kappa) == (1432, "97.0", "0.77")
assert ("%.0f %.0f %.0f" % (m2["T"], m2.lo95, m2.hi95), "%.2f %.2f %.2f" % (m2.finn_over_T, m2.finn_over_T_lo,
                                                                          m2.finn_over_T_hi)) == ("4054 3046 5249", "1.70 1.32 2.27")
assert int(m2.n2) == 33 and int(E2[(E2.group == "all cells") & (E2.year.astype(str) == "all")].n2.iloc[0]) == 60
assert ("%.2f %.2f %.2f" % (e1.finn_over_T, e1.finn_over_T_lo, e1.finn_over_T_hi)) == "0.85 0.52 1.59"
assert int((P.B1 == 9).sum()) == 453 and int((P.B2 == 9).sum()) == 38 and int((P.A == 9).sum()) == 14
assert int((25 - pc.B1_9 < MIN_POINTS).sum()) == 15 and int((25 - pc.B2_9 < MIN_POINTS).sum()) == 0
assert ("%.2f %.2f" % (min(sets.values()), max(sets.values()))) == "1.41 2.29"
assert ("%.0f %.0f" % (LOO.T_without_cell.min(), LOO.T_without_cell.max())) == "3897 4128"
assert ("%.2f %.2f" % (F_MAIN / LOO.T_without_cell.max(), F_MAIN / LOO.T_without_cell.min())) == "1.67 1.77"
open(J(OUT, "reteste_B_summary.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("written:", OUT)
