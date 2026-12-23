#!/usr/bin/env python3
"""bootstrap_mc_check.py - Monte Carlo error, cross-checks and coverage of the 95% bootstrap intervals of the Part C
two-phase estimate, main group (cells with FINN area and the cells next to them: strata S1, S2, S3a, S4a), 2020-2022.

The pre-registered intervals (protocol section 9; run_partC.py) are percentiles of 1,000 bootstrap replicates
(valmath.two_phase_bootstrap, seed 20261213), which resample the phase-1 cells within year x stratum, each cell keeping
its phase-2 status. This script was written after the results (17 Dec 2026) to measure how much those endpoints depend
on the Monte Carlo draw and how well intervals of this kind cover the total. It changes no estimate and no file of
run_partC.py.

  1. reproduces the pre-registered interval of the main group (valmath, seed 20261213, 1,000 replicates);
  2. checks that the vectorised bootstrap used below gives the same replicate totals as valmath for the same draws;
  3. draws 20,000 replicates: their percentile interval, and the spread of the two endpoints over 20 consecutive
     sets of 1,000 replicates;
  4. an analytic normal interval: stratified phase-1 variance with the AI values standing in for the final values,
     plus the variance of the phase-2 expansion of the weighted differences (simple random subsample of the year);
  5. a rescaled bootstrap: in each stratum the replicate deviations of the mean and of the difference sum are
     multiplied by sqrt(n/(n-1)), which removes the factor (n-1)/n of the naive bootstrap variance of a mean;
  6. coverage: ten synthetic populations built from the sample (per year and stratum, N final values drawn with
     replacement from the final values of the sampled cells; AI values = final minus a difference drawn from the 20
     check-cell differences of that year, clipped to 0-1 km2), each sampled 1,000 times with the design of the study
     (90 cells per year with the allocation of protocol section 2, 20 check cells by simple random sampling); share of
     the 95% intervals (bootstrap, rescaled bootstrap, analytic) that contain the population total.

Run from partC_results/ (paths can be changed with the options):
    python scripts/bootstrap_mc_check.py
Outputs in bootstrap_check/: C_bootstrap_mc_check.csv (one value per row), C_bootstrap_mc_check.txt (summary),
C_bootstrap_coverage_by_population.csv (step 6, one row per synthetic population) and C_bootstrap_draws_20000.csv (the
20,000 replicate totals of step 3, km2).
"""
import argparse
import os
import sys
import time

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--cells", default="results_third_reader_confirmed/C_cells_values.csv")
ap.add_argument("--population", default="design/C_population_v2.csv")
ap.add_argument("--two-phase", default="results_third_reader_confirmed/C_results_two_phase.csv")
ap.add_argument("--valmath-dir", default="..")
ap.add_argument("--out", default="bootstrap_check")
ap.add_argument("--samples", type=int, default=1000, help="synthetic samples per population (step 6)")
ap.add_argument("--populations", type=int, default=10, help="synthetic populations (step 6)")
args = ap.parse_args()
sys.path.insert(0, os.path.abspath(args.valmath_dir))
import valmath as vm  # noqa: E402

SEED_PRE, SEED_EQ, SEED_BIG, SEED_RES, SEED_POP = 20261213, 20261213, 20261218, 20261219, 20261220
YEARS = [2020, 2021, 2022]
STRATA = ["S1", "S2", "S3a", "S3b", "S4a", "S4b", "S5g", "S5o"]
MAIN = ["S1", "S2", "S3a", "S4a"]
ALLOC = {"S1": 12, "S2": 16, "S3a": 8, "S3b": 6, "S4a": 24, "S4b": 8, "S5g": 6, "S5o": 10}
GROUP = "FINN cells and next cells (S1, S2, S3a, S4a)"
t_start = time.time()

C = pd.read_csv(args.cells)
POP = pd.read_csv(args.population)
TP = pd.read_csv(args.two_phase)
N = {(int(y), h): int(n) for y, h, n in POP[["year", "stratum", "N"]].itertuples(index=False)}
FINN = float(POP[POP.stratum.isin(MAIN)].finn_km2.sum())
C["in2"] = C.in2.astype(bool)
assert len(C) == 270 and C.a1.notna().all()
assert (C[C.in2].groupby("year").size() == 20).all() and C[C.in2].a2.notna().all()
for y in YEARS:
    assert C[C.year == y].groupby("stratum").size().to_dict() == ALLOC
ref = TP[(TP.group == GROUP) & (TP.year.astype(str) == "all")].iloc[0]
T_HAT = float(ref["T"])
rows = []


def put(q, v):
    rows.append((q, float(v)))


# ---- groups in the order valmath uses (groupby year, stratum)
GR = []
for (y, h), g in C.groupby(["year", "stratum"]):
    a2 = np.where(g.in2.values, g.a2.values, np.nan)
    GR.append(dict(y=int(y), h=h, a1=g.a1.values.astype(float), a2=a2.astype(float), N=N[(int(y), h)], n=len(g)))


def totals(idx, groups=GR, rescale=False, strata=MAIN):
    """Two-phase totals (km2) of the bootstrap samples given by idx[j] (B x n_j indices into group j); the same
    arithmetic as valmath.two_phase_total on the resampled cells."""
    B = idx[0].shape[0]
    T = np.zeros(B)
    for y in sorted({g["y"] for g in groups}):
        js = [j for j, g in enumerate(groups) if g["y"] == y]
        n1y = sum(groups[j]["n"] for j in js)
        parts, n2y = [], np.zeros(B)
        for j in js:
            g = groups[j]
            ok = np.isfinite(g["a2"])
            d = np.where(ok, g["a2"] - g["a1"], 0.0)
            m1 = g["a1"][idx[j]].mean(1)
            ds = d[idx[j]].sum(1)
            if rescale and g["n"] > 1:
                k = np.sqrt(g["n"] / (g["n"] - 1))
                m1 = g["a1"].mean() + k * (m1 - g["a1"].mean())
                ds = d.sum() + k * (ds - d.sum())
            n2y += ok[idx[j]].sum(1)
            parts.append((g, m1, ds))
        for g, m1, ds in parts:
            if g["h"] in strata:
                T += g["N"] * m1 + np.where(n2y > 0, n1y / np.where(n2y > 0, n2y, 1), 0.0) * (g["N"] / g["n"]) * ds
    return T


def point(groups, strata=MAIN):
    return float(totals([np.arange(g["n"])[None, :] for g in groups], groups, False, strata)[0])


def analytic_sd(groups, strata=MAIN):
    V = 0.0
    for y in sorted({g["y"] for g in groups}):
        gy = [g for g in groups if g["y"] == y]
        n1y = sum(g["n"] for g in gy)
        wd = []
        for g in gy:
            if g["h"] in strata:
                V += g["N"] ** 2 * (1 - g["n"] / g["N"]) * g["a1"].var(ddof=1) / g["n"]
            ok = np.isfinite(g["a2"])
            w = g["N"] / g["n"] if g["h"] in strata else 0.0
            wd += list(w * (g["a2"][ok] - g["a1"][ok]))
        wd = np.array(wd)
        n2y = len(wd)
        V += n1y ** 2 * (1 - n2y / n1y) * wd.var(ddof=1) / n2y
    return float(np.sqrt(V))


def draw(groups, B, rng):
    return [rng.integers(0, g["n"], (B, g["n"])) for g in groups]


# ---- 1. pre-registered interval
lo_pre, hi_pre, draws_pre = vm.two_phase_bootstrap(C, N, MAIN, n_boot=1000, seed=SEED_PRE)
assert abs(lo_pre - ref.lo95) < 1e-6 and abs(hi_pre - ref.hi95) < 1e-6, (lo_pre, hi_pre, ref.lo95, ref.hi95)
assert abs(point(GR) - T_HAT) < 1e-6
put("estimate_T_km2", T_HAT); put("finn_km2", FINN)
put("preregistered_1000_lo_km2", lo_pre); put("preregistered_1000_hi_km2", hi_pre)

# ---- 2. same draws as valmath -> same replicate totals
rng = np.random.default_rng(SEED_EQ)
B_EQ = 300
idx = [np.empty((B_EQ, g["n"]), dtype=np.int64) for g in GR]
for b in range(B_EQ):
    for j, g in enumerate(GR):
        idx[j][b] = rng.integers(0, g["n"], g["n"])
diff = np.nanmax(np.abs(totals(idx) - draws_pre[:B_EQ]))
assert diff < 1e-8, diff
put("equivalence_max_abs_diff_km2_first_300", diff)

# ---- 3. 20,000 replicates and the Monte Carlo spread of the endpoints of 1,000-replicate intervals
big = totals(draw(GR, 20000, np.random.default_rng(SEED_BIG)))
lo20, hi20 = np.percentile(big, [2.5, 97.5])
put("bootstrap_20000_lo_km2", lo20); put("bootstrap_20000_hi_km2", hi20)
put("bootstrap_20000_ratio_lo", FINN / hi20); put("bootstrap_20000_ratio_hi", FINN / lo20)
put("bootstrap_20000_sd_km2", big.std(ddof=1))
los, his = [], []
for i in range(20):
    a, b = np.percentile(big[i * 1000:(i + 1) * 1000], [2.5, 97.5]); los.append(a); his.append(b)
los, his = np.array(los), np.array(his)
put("sets1000_lo_sd_km2", los.std(ddof=1)); put("sets1000_hi_sd_km2", his.std(ddof=1))
put("sets1000_lo_min_km2", los.min()); put("sets1000_lo_max_km2", los.max())
put("sets1000_hi_min_km2", his.min()); put("sets1000_hi_max_km2", his.max())
put("sets1000_ratio_upper_min", FINN / los.max()); put("sets1000_ratio_upper_max", FINN / los.min())
put("sets1000_ratio_lower_min", FINN / his.max()); put("sets1000_ratio_lower_max", FINN / his.min())

# ---- 4. analytic interval
sd = analytic_sd(GR)
put("analytic_sd_km2", sd)
put("analytic_lo_km2", T_HAT - 1.96 * sd); put("analytic_hi_km2", T_HAT + 1.96 * sd)
put("analytic_ratio_lo", FINN / (T_HAT + 1.96 * sd)); put("analytic_ratio_hi", FINN / (T_HAT - 1.96 * sd))

# ---- 5. rescaled bootstrap
res = totals(draw(GR, 20000, np.random.default_rng(SEED_RES)), rescale=True)
rlo, rhi = np.percentile(res, [2.5, 97.5])
put("rescaled_20000_lo_km2", rlo); put("rescaled_20000_hi_km2", rhi)
put("rescaled_20000_ratio_lo", FINN / rhi); put("rescaled_20000_ratio_hi", FINN / rlo)

# ---- 6. coverage on synthetic populations built from the sample (several populations, to show how much the
#         coverage depends on the random population itself)
C["p"] = np.where(C.in2, C.a2, C.a1)
labels = [(h, i) for h in STRATA for i in range(ALLOC[h])]
per_pop = []
for ip in range(args.populations):
    rs = np.random.default_rng(SEED_POP + ip)
    pop = {}
    for y in YEARS:
        dy = (C[(C.year == y) & C.in2].a2 - C[(C.year == y) & C.in2].a1).values
        for h in STRATA:
            Nh = N[(y, h)]
            p = rs.choice(C[(C.year == y) & (C.stratum == h)].p.values, Nh)
            a1 = np.clip(p - rs.choice(dy, Nh), 0.0, 1.0)
            pop[(y, h)] = (a1, p)
    truth = sum(pop[(y, h)][1].sum() for y in YEARS for h in MAIN)
    cov = {"bootstrap": 0, "rescaled": 0, "analytic": 0}
    ests = []
    for s in range(args.samples):
        groups = []
        for y in YEARS:
            pick = {labels[j] for j in rs.choice(90, 20, replace=False)}
            for h in STRATA:
                a1, p = pop[(y, h)]
                ix = rs.choice(len(a1), ALLOC[h], replace=False)
                a2 = np.array([p[ix][i] if (h, i) in pick else np.nan for i in range(ALLOC[h])])
                groups.append(dict(y=y, h=h, a1=a1[ix], a2=a2, N=N[(y, h)], n=ALLOC[h]))
        e = point(groups); ests.append(e)
        q = np.percentile(totals(draw(groups, 1000, rs), groups), [2.5, 97.5])
        cov["bootstrap"] += q[0] <= truth <= q[1]
        q = np.percentile(totals(draw(groups, 1000, rs), groups, rescale=True), [2.5, 97.5])
        cov["rescaled"] += q[0] <= truth <= q[1]
        sdv = analytic_sd(groups)
        cov["analytic"] += e - 1.96 * sdv <= truth <= e + 1.96 * sdv
    ests = np.array(ests)
    per_pop.append(dict(population=ip + 1, seed=SEED_POP + ip, total_km2=truth, mean_estimate_km2=ests.mean(),
                        relative_bias=ests.mean() / truth - 1, sd_estimates_km2=ests.std(ddof=1),
                        **{f"coverage_{k}": v / args.samples for k, v in cov.items()}))
PP = pd.DataFrame(per_pop)
NS = args.samples * args.populations
put("sim_populations", args.populations); put("sim_samples_per_population", args.samples)
put("sim_relative_bias_mean", PP.relative_bias.mean())
put("sim_relative_bias_min", PP.relative_bias.min()); put("sim_relative_bias_max", PP.relative_bias.max())
for k in ("bootstrap", "rescaled", "analytic"):
    c = PP[f"coverage_{k}"]
    put(f"coverage_{k}", c.mean()); put(f"coverage_{k}_min", c.min()); put(f"coverage_{k}_max", c.max())
    put(f"coverage_{k}_mc_se_pooled", np.sqrt(c.mean() * (1 - c.mean()) / NS))
put("runtime_s", time.time() - t_start)

os.makedirs(args.out, exist_ok=True)
R = pd.DataFrame(rows, columns=["quantity", "value"])
R.to_csv(os.path.join(args.out, "C_bootstrap_mc_check.csv"), index=False)
PP.to_csv(os.path.join(args.out, "C_bootstrap_coverage_by_population.csv"), index=False)
pd.DataFrame({"replicate": np.arange(1, 20001), "T_km2": big}).to_csv(
    os.path.join(args.out, "C_bootstrap_draws_20000.csv"), index=False)
v = dict(rows)
txt = f"""Part C, main group 2020-2022: Monte Carlo error and coverage of the 95% bootstrap intervals
numpy {np.__version__}, pandas {pd.__version__}; seeds {SEED_PRE} (pre-registered), {SEED_BIG} (20,000), {SEED_RES} (rescaled), {SEED_POP}-{SEED_POP + args.populations - 1} (populations and samples)
estimate {v['estimate_T_km2']:,.0f} km2; FINN {v['finn_km2']:,.1f} km2; FINN/burned {FINN / T_HAT:.2f}
1. pre-registered (valmath, 1,000): {lo_pre:,.0f}-{hi_pre:,.0f} km2, ratio {FINN / hi_pre:.2f}-{FINN / lo_pre:.2f}
2. vectorised = valmath for the same draws: max difference {diff:.1e} km2 (first {B_EQ} replicates)
3. 20,000 replicates: {lo20:,.0f}-{hi20:,.0f} km2, ratio {FINN / hi20:.2f}-{FINN / lo20:.2f}
   20 sets of 1,000: lower end {los.min():,.0f}-{los.max():,.0f} (SD {los.std(ddof=1):.0f}), upper end {his.min():,.0f}-{his.max():,.0f} (SD {his.std(ddof=1):.0f}) km2
   ratio bounds over the 20 sets: lower {FINN / his.max():.2f}-{FINN / his.min():.2f}, upper {FINN / los.max():.2f}-{FINN / los.min():.2f}
4. analytic: SD {sd:.0f} km2, {T_HAT - 1.96 * sd:,.0f}-{T_HAT + 1.96 * sd:,.0f} km2, ratio {FINN / (T_HAT + 1.96 * sd):.2f}-{FINN / (T_HAT - 1.96 * sd):.2f}
5. rescaled bootstrap (20,000): {rlo:,.0f}-{rhi:,.0f} km2, ratio {FINN / rhi:.2f}-{FINN / rlo:.2f}
6. {args.populations} synthetic populations x {args.samples} samples: relative bias of the estimate {100 * PP.relative_bias.min():.1f}% to {100 * PP.relative_bias.max():.1f}%
   coverage of 95% intervals (mean over populations, range): bootstrap {PP.coverage_bootstrap.mean():.3f} ({PP.coverage_bootstrap.min():.3f}-{PP.coverage_bootstrap.max():.3f}), rescaled {PP.coverage_rescaled.mean():.3f} ({PP.coverage_rescaled.min():.3f}-{PP.coverage_rescaled.max():.3f}), analytic {PP.coverage_analytic.mean():.3f} ({PP.coverage_analytic.min():.3f}-{PP.coverage_analytic.max():.3f})
   binomial SE of the pooled bootstrap coverage over {NS} samples: {np.sqrt(PP.coverage_bootstrap.mean() * (1 - PP.coverage_bootstrap.mean()) / NS):.4f}; of one population ({args.samples} samples): {np.sqrt(PP.coverage_bootstrap.mean() * (1 - PP.coverage_bootstrap.mean()) / args.samples):.3f}
runtime {time.time() - t_start:.0f} s
"""
open(os.path.join(args.out, "C_bootstrap_mc_check.txt"), "w", encoding="utf-8").write(txt)
print(txt)
