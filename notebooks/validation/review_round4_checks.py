#!/usr/bin/env python3
"""review_round4_checks.py - checks of Parts A and C asked by the pre-submission review of 23 Dec 2026.
Written after the results; it changes no label and no estimate of run_partC.py.

Part C (labels and design of partC_results):
  1. interval of the share of the burned area that MapBiomas Fire mapped, with the two-phase estimator. The burned
     area, the area mapped at the points and their overlap are estimated from the same resample of the phase-1 cells
     (cells resampled with replacement within year x stratum, each keeping its phase-2 status and values, as in
     valmath.two_phase_bootstrap), so the interval of the ratio overlap / burned is joint; 20,000 replicates.
     The commission, 1 - overlap / mapped, is reported with the number of replicates in which the estimated overlap
     exceeded the estimated mapped area;
  2. how the second-phase correction of the main group is distributed among the check cells
     (review_round2/C_check_cell_influence.csv).
Part A (partA_results/outputs): the share of the burned land inside the FINN circles that MapBiomas Fire mapped, read
from the outputs of run_partA.py for each set of labels. Since 23 Dec 2026 cell A4 uses every labeled point of every
stratum in the two totals (a point judged unburned adds zero to both); before, it used the burned points only, with
the record counts of the strata as weights, and left out the strata with fewer than two burned points.
Part B (partB_results): the screening with the days that have a FINN file as the main case. A day without a
near-real-time FINN file has no FINN record, so its FINN emission is missing, not zero. The percentiles that define the
null days, the noise of the null days, the threshold, the implied differences and the smallest detectable emission are
all computed again on the days with a file.

Run from notebooks/validation/:
    python review_round4_checks.py
Outputs: partC_results/review_round4/ (C_mapbiomas_share_interval.csv, C_correction_by_cell.csv,
A_mapped_share_by_label_set.csv, review_round4_summary.txt) and partB_results/review_round4/
(B_days_with_finn_file.csv, with a copy of the summary)."""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--partc", default="partC_results")
ap.add_argument("--parta", default="partA_results")
ap.add_argument("--partb", default="partB_results")
ap.add_argument("--nrt", default="../../results/FINN_check/out/nrt_coverage.csv")
ap.add_argument("--valmath-dir", default=".")
ap.add_argument("--replicates", type=int, default=20000)
args = ap.parse_args()
sys.path.insert(0, os.path.abspath(args.valmath_dir))
import valmath as vm  # noqa: E402

J = os.path.join
OC = J(args.partc, "review_round4")
OB = J(args.partb, "review_round4")
os.makedirs(OC, exist_ok=True)
os.makedirs(OB, exist_ok=True)
lines = []


def L(*a):
    s = " ".join(map(str, a)); print(s); lines.append(s)


SEED = 20261223
YEARS, MAIN, MIN_POINTS = [2020, 2021, 2022], ["S1", "S2", "S3a", "S4a"], 13
KC = pd.read_csv(J(args.partc, "design", "C_cells_key_v2.csv"))
POP = pd.read_csv(J(args.partc, "design", "C_population_v2.csv"))
N = {(int(r.year), r.stratum): int(r.N) for r in POP.itertuples()}
CHK = pd.read_csv(J(args.partc, "inputs", "C_check_sample.csv"))
CHK = CHK[CHK.in_check.astype(str) == "True"][["year", "k"]].assign(in2=True)
LA = pd.concat([pd.read_csv(J(args.partc, "labels", f"C_labels_AI_{y}.csv")) for y in YEARS])[["year", "k", "point", "answer"]]
LF = pd.concat([pd.read_csv(J(args.partc, "labels", f"C_labels_{y}_adj_third_reader_confirmed.csv"))
                for y in YEARS])[["year", "k", "point", "answer"]]
assert len(LA) == 6750 and len(LF) == 1500 and len(CHK) == 60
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


# ---------------------------------------------------------------- 1. joint interval of the mapped share
CA, CF2 = per_cell(LA), per_cell(LF)
CC = KC[["year", "k", "stratum"]].merge(CHK, on=["year", "k"], how="left"); CC["in2"] = CC.in2.fillna(False).astype(bool)
QS = ("b", "m", "bm")
for qn in QS:
    CC = CC.merge(CA[["year", "k"]].assign(**{qn + "1": CA[qn] / CA.n01}), on=["year", "k"], how="left")
    CC = CC.merge(CF2[["year", "k"]].assign(**{qn + "2": CF2[qn] / CF2.n01}), on=["year", "k"], how="left")
point = {grp: {qn: vm.two_phase_total(CC, N, st, a1=qn + "1", a2=qn + "2")[2] for qn in QS}
         for grp, st in (("all cells", None), ("main group", MAIN))}
old = pd.read_csv(J(args.partc, "review_round3", "C_mapbiomas_estimators.csv"))
old = old[old.estimator.str.startswith("two-phase")].set_index("group")
for grp in point:
    assert abs(point[grp]["b"] - old.burned_km2[grp]) < 1e-3 and abs(point[grp]["bm"] - old.overlap_km2[grp]) < 1e-3, grp

# vectorized replicates: the same resampled cells give the three totals
groups = [(y, h, g.reset_index(drop=True)) for (y, h), g in CC.groupby(["year", "stratum"])]
rng = np.random.default_rng(SEED)
Bn = args.replicates
valid = {(y, h): g.b1.notna().values for y, h, g in groups}            # cells that enter phase 1 (same for b, m, bm)
for y, h, g in groups:
    assert (g.b1.notna() == g.m1.notna()).all() and (g.b1.notna() == g.bm1.notna()).all()
idx = {(y, h): rng.integers(0, len(g), (Bn, len(g))) for y, h, g in groups}
n1h = {k: valid[k][idx[k]].sum(1) for k in idx}
n1y = {y: sum(n1h[k] for k in idx if k[0] == y) for y in YEARS}
p2 = {(y, h): (g.in2.values & g.b1.notna().values & g.b2.notna().values) for y, h, g in groups}
n2y = {y: sum(p2[k][idx[k]].sum(1) for k in idx if k[0] == y) for y in YEARS}


def replicate_totals(qn, strata):
    T = np.zeros(Bn)
    for y, h, g in groups:
        if strata is not None and h not in strata:
            continue
        k = (y, h); a1 = np.where(valid[k], g[qn + "1"].values, 0.0); d = np.where(p2[k], (g[qn + "2"] - g[qn + "1"]).values, 0.0)
        with np.errstate(divide="ignore", invalid="ignore"):
            mean1 = a1[idx[k]].sum(1) / n1h[k]
            T += N[k] * mean1 + (n1y[y] / n2y[y]) * (N[k] / n1h[k]) * d[idx[k]].sum(1)
    return T


rows = []
for grp, st in (("all cells", None), ("main group", MAIN)):
    R = {qn: replicate_totals(qn, st) for qn in QS}
    # the unresampled design gives back the point estimates
    share = R["bm"] / R["b"]; com = 1 - R["bm"] / R["m"]
    ok = np.isfinite(share) & np.isfinite(com)
    rows.append(dict(group=grp, burned_km2=point[grp]["b"], mapped_points_km2=point[grp]["m"], overlap_km2=point[grp]["bm"],
                     mapped_share_pct=100 * point[grp]["bm"] / point[grp]["b"],
                     mapped_share_lo95_pct=100 * np.percentile(share[ok], 2.5), mapped_share_hi95_pct=100 * np.percentile(share[ok], 97.5),
                     commission_pct=100 * (1 - point[grp]["bm"] / point[grp]["m"]),
                     commission_lo95_pct=100 * np.percentile(com[ok], 2.5), commission_hi95_pct=100 * np.percentile(com[ok], 97.5),
                     replicates=int(ok.sum()), replicates_overlap_above_mapped=int((R["bm"][ok] > R["m"][ok]).sum()),
                     burned_lo95_km2=np.percentile(R["b"][ok], 2.5), burned_hi95_km2=np.percentile(R["b"][ok], 97.5)))
MS = pd.DataFrame(rows)
MS.round(4).to_csv(J(OC, "C_mapbiomas_share_interval.csv"), index=False)
L("Part C: MapBiomas Fire at the points, two-phase estimator, joint bootstrap (%d replicates, seed %d)" % (Bn, SEED))
for r in MS.itertuples():
    L("   %-10s burned %7.2f km2 (%.0f-%.0f) | overlap %6.2f km2 | mapped share %.2f%% (%.2f-%.2f) | commission %.2f%% (%.2f to %.2f); "
      "overlap above the mapped area in %d of %d replicates"
      % (r.group, r.burned_km2, r.burned_lo95_km2, r.burned_hi95_km2, r.overlap_km2, r.mapped_share_pct, r.mapped_share_lo95_pct,
         r.mapped_share_hi95_pct, r.commission_pct, r.commission_lo95_pct, r.commission_hi95_pct, r.replicates_overlap_above_mapped, r.replicates))
# the vectorized totals equal valmath.two_phase_total on the same resampled cells (first ten replicates, three quantities)
for qn in QS:
    Rq = replicate_totals(qn, MAIN)
    for b in range(10):
        bs = pd.concat([g.iloc[idx[(y, h)][b]] for y, h, g in groups], ignore_index=True)
        assert abs(vm.two_phase_total(bs, N, MAIN, a1=qn + "1", a2=qn + "2")[2] - Rq[b]) < 1e-6, (qn, b)
L("   point estimates equal those of review_round3 (burned and overlap, both groups); the replicates equal "
  "valmath.two_phase_total on the same resampled cells (first ten, three quantities)")

# ---------------------------------------------------------------- 2. the correction by check cell
INF = pd.read_csv(J(args.partc, "review_round2", "C_check_cell_influence.csv"))
m = INF[INF.main_group.astype(str) == "True"].copy()
TA, D, T = vm.two_phase_total(CC, N, MAIN, a1="b1", a2="b2")
m = m.sort_values("contribution_final", ascending=False)
m[["year", "k", "stratum", "km2_A", "km2_final", "weight_final", "contribution_final"]].to_csv(J(OC, "C_correction_by_cell.csv"), index=False)
nz = int((m.contribution_final.abs() > 1e-9).sum()); top3 = m.contribution_final.head(3)
L("Part C: correction of the second phase in the main group: labels of the AI model alone %.2f km2, correction %.2f km2, total %.2f km2 "
  "(correction %.1f%% of the total)" % (TA, D, T, 100 * D / T))
L("   check cells of the main group: %d; with a contribution different from zero: %d; sum of the contributions %.2f km2"
  % (len(m), nz, m.contribution_final.sum()))
L("   three largest: %s = %.2f km2, %.1f%% of the correction and %.1f%% of the total"
  % ("; ".join("%d cell %d (%s) %.2f" % (r.year, r.k, r.stratum, r.contribution_final) for r in m.head(3).itertuples()),
     top3.sum(), 100 * top3.sum() / D, 100 * top3.sum() / T))

# ---------------------------------------------------------------- Part A: mapped share by label set
rowsA = []
for stem, name in (("A_labels_v3_final", "adjudicated (main)"), ("A_labels_v3_final_S_zero_nine_blank", "0 and 9 pairs left out"),
                   ("A_labels_v3_consensus", "both interpreters agreed"), ("A_labels_v3", "AI model alone"),
                   ("A_labels_v3_jess", "first author alone")):
    a = pd.read_csv(J(args.parta, "outputs", stem, "A_results_v3.csv"), index_col=0)
    r = a[a.quantity == "share of burned FINN area not mapped by MapBiomas"].iloc[0]
    rowsA.append(dict(label_set=name, file=stem, points=int(r.points), mapped_share_pct=100 * (1 - r.estimate),
                      lo95_pct=100 * (1 - r.hi95), hi95_pct=100 * (1 - r.lo95)))
PA = pd.DataFrame(rowsA)
PA.round(3).to_csv(J(OC, "A_mapped_share_by_label_set.csv"), index=False)
L("Part A: share of the burned land inside the FINN circles mapped by MapBiomas Fire (every labeled point of every stratum)")
for r in PA.itertuples():
    L("   %-26s points %3d  %.2f%% (%.2f-%.2f)" % (r.label_set, r.points, r.mapped_share_pct, r.lo95_pct, r.hi95_pct))

# ---------------------------------------------------------------- Part B: days with a FINN file as the main case
B = pd.read_csv(J(args.partb, "B_days.csv"), parse_dates=["date"])
BS = json.load(open(J(args.partb, "B_settings.json")))
cov = pd.read_csv(args.nrt, parse_dates=["date"])
miss = set(cov.loc[cov["locations"].fillna("").str.strip() == "", "date"])
B["finn_file"] = ~B.date.isin(miss)
COLS = ["dexp_FINN_flat", "dexp_FINN_GOES-16 FRP", "dexp_GFAS_flat", "dexp_GFAS_GOES-16 FRP"]
W_M, M_CO = (BS["L_km"] + 2 * BS["margin_km"]) * 1e3, 28.010e-3      # strip width (m) and molar mass of CO (kg mol-1)
assert W_M == 200e3 and len(B) == 646


def screen(Bx):
    """null days, noise and threshold of a set of days; the percentiles are those of its own July-October days"""
    se = Bx[Bx.date.dt.month.between(7, 10)]
    nul = (Bx.E_FINN_flat <= 0.02 * se.E_FINN_flat.quantile(0.9)) & (Bx.E_GFAS_flat <= 0.02 * se.E_GFAS_flat.quantile(0.9))
    mu = Bx.loc[nul, "delta_obs"].median()
    sg = 1.4826 * np.median(np.abs(Bx.loc[nul, "delta_obs"] - mu))
    thr = 2 * sg
    emin = thr * Bx.U * W_M * M_CO                                    # smallest detectable CO emission, kg s-1
    out = dict(days=len(Bx), null_days=int(nul.sum()), mu0=mu, sigma0=sg, threshold=thr)
    for c_ in COLS:
        out["informative_" + c_[5:]] = int((Bx[c_] > thr).sum())
        out["max_over_threshold_" + c_[5:]] = Bx[c_].max() / thr
    out.update(median_implied_FINN_flat=Bx.dexp_FINN_flat.median(),
               p90_implied_FINN_flat=Bx.dexp_FINN_flat.quantile(0.90), p99_implied_FINN_flat=Bx.dexp_FINN_flat.quantile(0.99),
               max_implied_FINN_flat=Bx.dexp_FINN_flat.max(),
               median_implied_over_sigma0=Bx.dexp_FINN_flat.median() / sg,
               emin_p10=np.percentile(emin, 10), emin_p50=np.percentile(emin, 50), emin_p90=np.percentile(emin, 90),
               emin_p50_kt_day=np.percentile(emin, 50) * 0.0864,
               finn_rate_p50=Bx.E_FINN_flat.median(),
               finn_rate_p50_jul_sep=Bx[Bx.date.dt.month.between(7, 9)].E_FINN_flat.median(),
               finn_over_emin_p50=np.median(Bx.E_FINN_flat / emin), finn_over_emin_max=(Bx.E_FINN_flat / emin).max(),
               informative_dates_FINN_flat=";".join(str(x.date()) for x in Bx.loc[Bx.dexp_FINN_flat > thr, "date"]))
    return out


r_all, r_file = screen(B), screen(B[B.finn_file])
assert r_all["null_days"] == BS["null_days"] == 313 and abs(r_all["sigma0"] - BS["sigma0"]) < 1e-12
assert r_all["informative_dates_FINN_flat"] == r_file["informative_dates_FINN_flat"]
pd.DataFrame([dict(case="days with a FINN file (main)", **r_file), dict(case="all days with a valid mass balance", **r_all)]
             ).to_csv(J(OB, "B_days_with_finn_file.csv"), index=False)
L("Part B: days with a valid mass balance %d, of which with a FINN file %d" % (len(B), int(B.finn_file.sum())))
for name, r in (("days with a FINN file", r_file), ("all days", r_all)):
    L("   %s: %d days, %d null days, median %.2e and robust SD %.3e mol m-2, threshold %.3e mol m-2" % (
        name, r["days"], r["null_days"], r["mu0"], r["sigma0"], r["threshold"]))
    L("      informative days %s (FINN flat: %s); largest implied / threshold %s" % (
        [r["informative_" + c_[5:]] for c_ in COLS], r["informative_dates_FINN_flat"],
        [round(r["max_over_threshold_" + c_[5:]], 3) for c_ in COLS]))
    L("      median difference implied by FINN (flat) %.2e mol m-2 = %.2f%% of the robust SD" % (
        r["median_implied_FINN_flat"], 100 * r["median_implied_over_sigma0"]))
    L("      difference implied by FINN (flat), 90th and 99th percentiles and maximum: %.2e, %.2e, %.2e mol m-2" % (
        r["p90_implied_FINN_flat"], r["p99_implied_FINN_flat"], r["max_implied_FINN_flat"]))
    L("      smallest detectable CO emission, kg/s (p10, p50, p90): %.1f, %.1f, %.1f = %.2f kt/day at the median" % (
        r["emin_p10"], r["emin_p50"], r["emin_p90"], r["emin_p50_kt_day"]))
    L("      FINN rate, flat profile, kg/s: median %.2f (July-September %.2f); FINN / detectable: median %.4f, max %.3f" % (
        r["finn_rate_p50"], r["finn_rate_p50_jul_sep"], r["finn_over_emin_p50"], r["finn_over_emin_max"]))
for p_ in (J(OC, "review_round4_summary.txt"), J(OB, "review_round4_summary.txt")):
    open(p_, "w", encoding="utf-8").write("\n".join(lines) + "\n")
