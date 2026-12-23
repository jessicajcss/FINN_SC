"""Part C estimates, as fixed in labeling_protocol_partC.md (md5 2c1ba00a...), Sections 9 and 10.

Inputs (DIR):
  design/C_cells_key_v2.csv, design/C_population_v2.csv      notebook cells C3 and C3b (first author's Colab run)
  design/C_cells_dates.csv, design/C_points_mb.csv           notebook cell C4 (optional: gap sensitivity, MapBiomas)
  C_labels_AI_<year>.csv                                     interpreter A, all 270 cells (first pass)
  adj_final/C_labels_<year>_<ADJ>.csv                        adjudicated labels of the 60 check cells (ADJ default "adj";
                                                             "adj_third_reader" for the labels with the third reader)
  B/C_labels_<year>_B.csv                                    interpreter B, 60 check cells
  check/C_check_sample.csv                                   phase-2 membership
Code of the estimators: valmath.py (md5 ace573bf..., the version named in the protocol).
Usage: python run_partC.py DIR VALMATH_DIR OUT_DIR [ADJ]   (DIR: working folder or partC_results/, see _find)
"""
import sys, os, json
import numpy as np, pandas as pd

DIR, VM, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ADJ = sys.argv[4] if len(sys.argv) > 4 else "adj"
sys.path.insert(0, VM)
import valmath as vm

YEARS = [2020, 2021, 2022]
SEED, N_BOOT, MIN_POINTS, CELL_KM2, SEASON, MAX_GAP = 20261213, 1000, 13, 1.0, (6, 11), 20
GROUPS = {"FINN cells and next cells (S1, S2, S3a, S4a)": ["S1", "S2", "S3a", "S4a"],
          "FINN cells (S1, S2)": ["S1", "S2"],
          "other cells near fires (S3b, S4b)": ["S3b", "S4b"],
          "far cells (S5g, S5o)": ["S5g", "S5o"],
          "all cells": ["S1", "S2", "S3a", "S3b", "S4a", "S4b", "S5g", "S5o"]}
SUBDIRS = ("", "labels", "inputs", "design", "adj_final", "adjB", "B", "check")


def _find(root, *parts):
    """Path of a named input in either layout: the working folder (adjB/, B/, check/, design/, adj_final/) or the
    repository folder notebooks/validation/partC_results (labels/, inputs/, design/). File names are unique."""
    name = parts[-1]
    hits = [os.path.join(root, s, name) for s in SUBDIRS if os.path.exists(os.path.join(root, s, name))]
    if len(hits) != 1:
        raise FileNotFoundError(f"{name}: found {len(hits)} copies under {root}")
    return hits[0]
P = lambda *a: _find(DIR, *a)
os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(OUT, "run_partC_log.txt"), "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); log.write(s + "\n")

# ---------------- inputs ----------------
KC = pd.read_csv(P("design", "C_cells_key_v2.csv"))
POP = pd.read_csv(P("design", "C_population_v2.csv"))
assert len(KC) == 270 and set(POP.stratum) == set(GROUPS["all cells"]) and len(POP) == 24
N = {(int(r.year), r.stratum): int(r.N) for r in POP.itertuples()}
CHK = pd.read_csv(P("check", "C_check_sample.csv"))
CHK = CHK[CHK.in_check.astype(str) == "True"][["year", "k"]].assign(in2=True)
assert len(CHK) == 60
LA = pd.concat([pd.read_csv(P(f"C_labels_AI_{y}.csv")) for y in YEARS], ignore_index=True)[["year", "k", "point", "answer"]]
LF = pd.concat([pd.read_csv(P("adj_final", f"C_labels_{y}_{ADJ}.csv")) for y in YEARS], ignore_index=True)[["year", "k", "point", "answer"]]
LB = pd.concat([pd.read_csv(P("B", f"C_labels_{y}_B.csv")) for y in YEARS], ignore_index=True)[["year", "k", "point", "answer"]]
assert len(LA) == 6750 and len(LF) == 1500 and len(LB) == 1500
for L in (LA, LF, LB):
    assert L.answer.isin([0, 1, 9]).all() and not L.duplicated(["year", "k", "point"]).any()
assert set(map(tuple, LF[["year", "k"]].drop_duplicates().values)) == set(map(tuple, CHK[["year", "k"]].values))

def frac(L, recode9=None):
    """Burned area (km2) of each cell from its 25 point labels (protocol Section 9, cell values)."""
    L = L.copy()
    if recode9 is not None:
        L["answer"] = L.answer.replace(9, recode9)
    L["cell"] = L.year.astype(str) + "_" + L.k.astype(str)
    f = vm.cell_burned_fraction(L, "cell", "answer", MIN_POINTS)
    f["year"] = f.cell.str[:4].astype(int); f["k"] = f.cell.str[5:].astype(int)
    f["km2"] = f.p * CELL_KM2
    return f[["year", "k", "n01", "b", "p", "km2"]]

def cells(recode9=None):
    """One row per phase-1 cell: a1 (A), a2 (adjudicated, check cells only), b2 (interpreter B, check cells only)."""
    C = KC[["year", "k", "cid", "stratum", "finn_km2", "mb_km2"]].merge(CHK, on=["year", "k"], how="left")
    C["in2"] = C.in2.fillna(False).astype(bool)
    for L, name in ((LA, "a1"), (LF, "a2"), (LB, "b2")):
        f = frac(L, recode9).rename(columns={"km2": name, "n01": "n01_" + name, "b": "b_" + name})
        C = C.merge(f[["year", "k", name, "n01_" + name, "b_" + name]], on=["year", "k"], how="left", validate="1:1")
    return C

def estimate(C, a1="a1", a2="a2", tag="", seed=SEED):
    rows = []
    for gname, hs in GROUPS.items():
        for yr in YEARS + ["all"]:
            d = C if yr == "all" else C[C.year == yr]
            ys = YEARS if yr == "all" else [yr]
            Ny = {k: v for k, v in N.items() if k[0] in ys}
            TA, D, T = vm.two_phase_total(d, Ny, hs, a1=a1, a2=a2)
            lo, hi, _ = vm.two_phase_bootstrap(d, Ny, hs, n_boot=N_BOOT, seed=seed, a1=a1, a2=a2)
            pop = POP[POP.year.isin(ys) & POP.stratum.isin(hs)]
            g1 = d[d.stratum.isin(hs) & d[a1].notna()]
            g2 = g1[g1.in2 & g1[a2].notna()]
            F, MB = float(pop.finn_km2.sum()), float(pop.mb_km2.sum())
            rows.append(dict(estimate=tag, group=gname, year=yr, N=int(pop.N.sum()), n1=len(g1), n2=len(g2),
                             T_A=TA, D=D, T=T, lo95=lo, hi95=hi, finn_km2=F, mb_km2=MB,
                             finn_over_T=F / T if T > 0 else np.inf, finn_over_T_lo=F / hi if hi > 0 else np.inf,
                             finn_over_T_hi=F / lo if lo > 0 else np.inf, mb_over_T=MB / T if T > 0 else np.inf))
    return pd.DataFrame(rows)

say("Part C estimates (protocol Sections 9-10). valmath", os.path.basename(vm.__file__))
C = cells()
say(f"phase-1 cells with an A value (>= {MIN_POINTS} points 0/1): {int(C.a1.notna().sum())} of 270; "
    f"phase-2 cells with A and adjudicated values: {int((C.in2 & C.a1.notna() & C.a2.notna()).sum())} of 60")
say("cells without an A value:", C[C.a1.isna()][["year", "k", "stratum", "n01_a1"]].to_dict("records"))
say("check cells without an adjudicated value:", C[C.in2 & C.a2.isna()][["year", "k", "stratum", "n01_a2"]].to_dict("records"))
C.to_csv(os.path.join(OUT, "C_cells_values.csv"), index=False)

primary = estimate(C, tag="primary: two-phase, A + adjudicated")
primary.to_csv(os.path.join(OUT, "C_results_two_phase.csv"), index=False)

# ---------------- sensitivity analyses (Section 10) ----------------
sens = []
sens.append(estimate(C, a2="a1", tag="1. A alone (phase-1 total)"))
C2 = C.assign(a1r=np.where(C.in2 & C.a2.notna(), C.a2, C.a1))
sens.append(estimate(C2, a1="a1r", a2="a1r", tag="2. A with the check cells replaced by adjudicated labels"))
sens.append(estimate(C, a2="b2", tag="3. two-phase with B in place of the adjudicated labels"))
for v in (0, 1):
    sens.append(estimate(cells(recode9=v), tag=f"4. answers 9 counted as {v}"))
gap_note = "not run: C_cells_dates.csv missing"
if any(os.path.exists(os.path.join(DIR, s, "C_cells_dates.csv")) for s in SUBDIRS):
    DC = pd.read_csv(P("design", "C_cells_dates.csv"), keep_default_na=False)
    DC["gap"] = [vm.max_gap_days(str(d).split(), f"{c[:4]}-06-01", f"{c[:4]}-11-30") for c, d in zip(DC.cid, DC.clear_dates)]
    G = C.merge(DC[["cid", "n_clear", "gap"]], on="cid", how="left", validate="1:1")
    assert G.gap.notna().all()
    G.loc[G.gap > MAX_GAP, ["a1", "a2"]] = np.nan
    sens.append(estimate(G, tag=f"5. cells with longest gap <= {MAX_GAP} days"))
    gap_note = f"cells with gap <= {MAX_GAP} days: {int((G.gap <= MAX_GAP).sum())} of 270"
    C = C.merge(DC[["cid", "n_clear", "gap"]], on="cid", how="left")
say("sensitivity 5:", gap_note)
say("sensitivity 6: no review of A's labels outside the check sample was made")
S = pd.concat(sens, ignore_index=True)
S.to_csv(os.path.join(OUT, "C_results_sensitivity.csv"), index=False)

# ---------------- other outputs (Section 9) ----------------
# final label set: A outside the check sample, adjudicated inside
LFIN = pd.concat([LA.merge(CHK, on=["year", "k"], how="left").query("in2 != True")[["year", "k", "point", "answer"]], LF],
                 ignore_index=True)
assert len(LFIN) == 6750 and not LFIN.duplicated(["year", "k", "point"]).any()
LFIN.to_csv(os.path.join(OUT, "C_labels_final_set.csv"), index=False)
FF = frac(LFIN).merge(KC[["year", "k", "cid", "stratum"]], on=["year", "k"])
rows = []
for (y, h), g in FF[FF.p.notna()].groupby(["year", "stratum"]):
    x = int((g.b > 0).sum()); lo, hi = vm.clopper_pearson(x, len(g))
    rows.append(dict(year=y, stratum=h, N=N[(y, h)], cells=len(g), cells_with_burned_point=x, share=x / len(g),
                     share_lo95=lo, share_hi95=hi, mean_burned_fraction=g.p.mean(),
                     km2_per_burned_point=N[(y, h)] / (25 * len(g))))
BS = pd.DataFrame(rows); BS.to_csv(os.path.join(OUT, "C_by_stratum.csv"), index=False)

mb_note = "not run: C_points_mb.csv missing"
if any(os.path.exists(os.path.join(DIR, s, "C_points_mb.csv")) for s in SUBDIRS):
    PM = pd.read_csv(P("design", "C_points_mb.csv")).rename(columns={"j": "point"})
    PM["mapped"] = PM.mb_month.between(*SEASON).astype(int)
    L = LFIN.merge(KC[["year", "k", "cid", "stratum"]], on=["year", "k"]).merge(PM[["cid", "point", "mapped"]],
                                                                             on=["cid", "point"], how="left", validate="1:1")
    assert L.mapped.notna().all()
    L01 = L[L.answer.isin([0, 1])].assign(bu=lambda d: ((d.answer == 1) & (d.mapped == 0)).astype(int),
                                         mu=lambda d: ((d.answer == 0) & (d.mapped == 1)).astype(int))
    per = L01.groupby(["year", "k", "stratum"]).agg(n01=("answer", "size"), b=("answer", "sum"), m=("mapped", "sum"),
                                                     bu=("bu", "sum"), mu=("mu", "sum")).reset_index()
    per = per[per.n01 >= MIN_POINTS]
    for c in ("b", "m", "bu", "mu"):
        per[c + "_f"] = per[c] / per.n01
    per["ys"] = per.year.astype(str) + "|" + per.stratum
    NN = {f"{y}|{h}": v for (y, h), v in N.items()}
    out = []
    for name, yv, xv in (("burned land not mapped by MapBiomas in the season (omission)", "bu_f", "b_f"),
                         ("MapBiomas-mapped points not burned (commission)", "mu_f", "m_f")):
        dd = per[per.groupby("ys")[xv].transform("size") >= 2]
        R_, _ = vm.stratified_ratio(dd, "ys", yv, xv, {k: v for k, v in NN.items() if k in set(dd.ys)})
        lo, hi, _ = vm.stratified_bootstrap(dd, "ys", lambda b: vm.stratified_ratio(b, "ys", yv, xv,
                                            {k: v for k, v in NN.items() if k in set(dd.ys)})[0], n_boot=N_BOOT, seed=SEED)
        out.append(dict(quantity=name, estimate=R_, lo95=lo, hi95=hi, cells=len(dd), cells_contributing=int((dd[xv] > 0).sum()),
                        points_numerator=int(dd[yv.replace("_f", "")].sum()), points_denominator=int(dd[xv.replace("_f", "")].sum())))
    MBE = pd.DataFrame(out); MBE.to_csv(os.path.join(OUT, "C_mapbiomas_errors.csv"), index=False)
    mb_note = MBE.round(3).to_string(index=False)
say("MapBiomas at the points:", mb_note)

pd.set_option("display.width", 220)
cols = ["group", "year", "n1", "n2", "T_A", "D", "T", "lo95", "hi95", "finn_km2", "finn_over_T", "finn_over_T_lo", "finn_over_T_hi"]
say("\nPRIMARY (km2, June-November):\n" + primary[cols].round(3).to_string(index=False))
say("\nSENSITIVITY (T and interval):\n" + S[["estimate", "group", "year", "T", "lo95", "hi95", "finn_over_T"]].round(3).to_string(index=False))
say("\nBY STRATUM (final label set):\n" + BS.round(3).to_string(index=False))
log.close()
