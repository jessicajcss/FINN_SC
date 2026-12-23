#!/usr/bin/env python3
"""a28_review_round2 - checks asked by the second round of adversarial reviews of the ES&T manuscript (18 Dec 2026).
Written after the results; no earlier table is changed.

  1. FINN v1.5 versus FINN v2.5 MODIS, 2020: flow of the same-day matching of the original FINN v1.5 detections and the
     FINN v2.5 MODIS detections at 0.5, 1 and 2 km (each side with a match, distinct detections hit, reciprocal nearest
     pairs, matched shares of CO2 and area), as in a17_v72_review.py.  -> finn15_v25_2020_match_flow.csv
  2. Municipal CO2 of 2020 (FINN v2.5 MODIS+VIIRS) with and without the fire events flagged as persistent thermal
     anomalies (R = 1 km, a01): ranks and the ten largest.  -> municipal_2020_screening_ranks.csv
  3. Ten largest municipal emitters of 2020 in each FINN version (a17): names in common and Jaccard index.
     -> top10_overlap_2020_versions.csv
  4. Years: Spearman correlation of the annual CO2 of this inventory with the scenarios with the mapped area (S23) and the
     year of the maximum.  -> year_ranks_mapped_area_scenarios.csv
  5. Two detection sources x ten years (FINN v2.5, 2012-2021): share of the sum of squares of ln E by year and source,
     median increase with VIIRS and median absolute change of ln E between consecutive years (MODIS+VIIRS), for CO2,
     CO, PM2.5 and NOx.  -> sensor_year_ln_decomposition.csv
  6. Factorial ensemble of a27 (detection source x forest class x area term, 2012-2021) with a second set of area
     levels, FINN and FINN / 1.76 (the ratio of the Sentinel-2 check of Section S32, applied to every year), for CO2, CO
     and PM2.5.  -> factorial_variance_shares_sentinel2_level.csv
Usage: python a28_review_round2.py            (repository paths)
       python a28_review_round2.py --flat DIR --out DIR   (all inputs in one folder; used for the cloud check)"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import spearmanr

ap = argparse.ArgumentParser()
ap.add_argument("--flat", default=None)
ap.add_argument("--out", default=None)
args = ap.parse_args()
if args.flat:
    F = Path(args.flat)
    TAB = Path(args.out); TAB.mkdir(parents=True, exist_ok=True)
    REC = pd.read_csv(F / "finn_sc_records_2003_2025.csv.gz")
    REC = REC[REC.version.isin(["v2.5", "v2.5.1"])].reset_index(drop=True)
    IN = F
    lines = []
    L = lambda *a: (print(" ".join(map(str, a))), lines.append(" ".join(map(str, a))))
    save_log = lambda: (TAB / "a28_review_round2.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
else:
    from _setup import TAB, Log, load_records
    REC = load_records(); IN = TAB
    L = Log("a28_review_round2"); save_log = L.save

RK = 6371.0088
SLV = 1.76                                     # FINN area / Sentinel-2 burned area, main group, 2020-2022 (S32)


def xyz(lon, lat):
    lo, la = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)] * RK


def same_day(A, B, tol):
    hit, idx = np.zeros(len(A), bool), np.full(len(A), -1)
    for d in np.unique(A.DAY):
        a = np.nonzero(A.DAY.values == d)[0]; b = np.nonzero(B.DAY.values == d)[0]
        if len(b) == 0:
            continue
        dist, j = cKDTree(xyz(B.LONGI.values[b], B.LATI.values[b])).query(xyz(A.LONGI.values[a], A.LATI.values[a]))
        hit[a], idx[a] = dist <= tol, np.where(dist <= tol, b[j], -1)
    return hit, idx


# ---------------------------------------------------------------- 1. matching flow
v15 = pd.read_csv(IN / "finn15_v25_2020_records.csv")
o = v15[v15.role == "original"].reset_index(drop=True)
m = REC[(REC.year == 2020) & (REC.sensor == "MODIS") & (REC.version == "v2.5")]
det = m.groupby(["DAY", "FIREID"]).agg(LONGI=("LONGI", "first"), LATI=("LATI", "first"), AREA=("AREA", "sum"),
                                      CO2=("CO2", "sum")).reset_index()
rows = []
for tol in (0.5, 1.0, 2.0):
    h_o, j_o = same_day(o, det, tol); h_d, j_d = same_day(det, o, tol)
    u = np.unique(j_o[h_o])
    recip = sum(1 for i in np.nonzero(h_o)[0] if h_d[j_o[i]] and j_d[j_o[i]] == i)
    rows.append(dict(radius_km=tol, v15_originals=len(o), v15_with_v25=int(h_o.sum()), v25_detections=len(det),
                     v25_with_v15=int(h_d.sum()), v25_hit_by_v15=len(u), reciprocal_pairs=recip,
                     co2_v15_pct=100 * o.CO2.values[h_o].sum() / o.CO2.sum(),
                     co2_v25_pct=100 * det.CO2.values[u].sum() / det.CO2.sum(),
                     area_v15_pct=100 * o.AREA.values[h_o].sum() / o.AREA.sum(),
                     area_v25_pct=100 * det.AREA.values[u].sum() / det.AREA.sum()))
FL = pd.DataFrame(rows); FL.to_csv(TAB / "finn15_v25_2020_match_flow.csv", index=False)
L("1. matching flow, 2020\n" + FL.round(1).to_string(index=False))

# ---------------------------------------------------------------- 2. municipal ranks without the flagged events
fl = pd.read_csv(IN / "screening_flagged_detections.csv")
mv = REC[(REC.year == 2020) & (REC.sensor == "MODIS+VIIRS") & (REC.version == "v2.5")].copy()
ev = set(map(tuple, fl[(fl.year == 2020) & (fl.sensor == "MODIS+VIIRS") & fl.flag][["DAY", "POLYID"]].drop_duplicates().values))
mv["flagged"] = [(d, p) in ev for d, p in zip(mv.DAY, mv.POLYID)]
a = mv.groupby("NM_MUN").CO2.sum() / 1e3
s = (mv[~mv.flagged].groupby("NM_MUN").CO2.sum() / 1e3).reindex(a.index).fillna(0.0)
R = pd.DataFrame({"CO2_kt": a, "CO2_kt_without_flagged": s})
R["rank"] = R.CO2_kt.rank(ascending=False, method="min").astype(int)
R["rank_without_flagged"] = R.CO2_kt_without_flagged.rank(ascending=False, method="min").astype(int)
R.sort_values("rank").to_csv(TAB / "municipal_2020_screening_ranks.csv")
t1, t2 = set(R.nsmallest(10, "rank").index), set(R.nsmallest(10, "rank_without_flagged").index)
L(f"2. 2020 MODIS+VIIRS: flagged events {len(ev)}, {100 * mv[mv.flagged].CO2.sum() / mv.CO2.sum():.2f}% of the CO2; "
  f"top 10 in common {len(t1 & t2)}; leaving {sorted(t1 - t2)}; entering {sorted(t2 - t1)}")
for nm in sorted(t1 - t2):
    L(f"   {nm}: {R.loc[nm, 'CO2_kt']:.1f} -> {R.loc[nm, 'CO2_kt_without_flagged']:.1f} kt, rank {R.loc[nm, 'rank']} -> "
      f"{R.loc[nm, 'rank_without_flagged']}")

# ---------------------------------------------------------------- 3. top-10 overlap between versions
T13 = pd.read_csv(IN / "municipal_top_2020_versions.csv")
S = {p: set(g.municipality) for p, g in T13.groupby("product")}
ks = sorted(S); rows = []
for i in range(len(ks)):
    for j in range(i + 1, len(ks)):
        c = len(S[ks[i]] & S[ks[j]])
        rows.append(dict(a=ks[i], b=ks[j], common=c, jaccard=c / len(S[ks[i]] | S[ks[j]])))
TO = pd.DataFrame(rows); TO.to_csv(TAB / "top10_overlap_2020_versions.csv", index=False)
L("3. top-10 overlap, 2020\n" + TO.round(3).to_string(index=False))

# ---------------------------------------------------------------- 4. years: ranks and maximum
ES = pd.read_csv(IN / "emission_scenario_mapped_area_municipal.csv")
rows = []
for col, lab in (("CO2_mb_state_scale_t", "MapBiomas Fire area"), ("CO2_mcd_state_scale_t", "MCD64A1 area")):
    for y0, y1 in ((2012, 2024), (2012, 2021)):
        d = ES[ES.year.between(y0, y1)]
        rows.append(dict(scenario=lab, years=f"{y0}-{y1}", spearman=spearmanr(d.CO2_finn_t, d[col])[0],
                         max_year_inventory=int(d.loc[d.CO2_finn_t.idxmax(), "year"]),
                         max_year_scenario=int(d.loc[d[col].idxmax(), "year"])))
YR = pd.DataFrame(rows); YR.to_csv(TAB / "year_ranks_mapped_area_scenarios.csv", index=False)
L("4. years\n" + YR.round(3).to_string(index=False))

# ---------------------------------------------------------------- 5. detection source x year
G = REC[(REC.version == "v2.5") & REC.year.between(2012, 2021)]
G = G.groupby(["year", "sensor"])[["CO2", "CO", "PM25", "NOXasNO"]].sum()
rows = []
for sp in ["CO2", "CO", "PM25", "NOXasNO"]:
    W = G[sp].unstack("sensor"); X = np.log(W); g0 = X.values.mean(); tot = ((X.values - g0) ** 2).sum()
    ssy = 2 * ((X.mean(axis=1) - g0) ** 2).sum(); sss = 10 * ((X.mean(axis=0) - g0) ** 2).sum()
    rows.append(dict(species=sp, median_increase_pct=100 * np.median(W["MODIS+VIIRS"] / W["MODIS"] - 1),
                     median_ln_shift=np.median(X["MODIS+VIIRS"] - X["MODIS"]),
                     median_abs_dln_consecutive_years=np.median(np.abs(np.diff(X["MODIS+VIIRS"].values))),
                     year_ss_pct=100 * ssy / tot, source_ss_pct=100 * sss / tot,
                     interaction_ss_pct=100 * (1 - (ssy + sss) / tot),
                     spearman_years=spearmanr(W["MODIS"], W["MODIS+VIIRS"])[0]))
SY = pd.DataFrame(rows); SY.to_csv(TAB / "sensor_year_ln_decomposition.csv", index=False)
L("5. detection source x year\n" + SY.round(3).to_string(index=False))

# ---------------------------------------------------------------- 6. factorial ensemble with a Sentinel-2 area level
r25 = REC[(REC.version == "v2.5") & REC.year.between(2012, 2021)]
g = r25.groupby(["year", "sensor"]).agg(CO2=("CO2", "sum"), CO=("CO", "sum"), PM25=("PM25", "sum"), A=("AREA", "sum")).reset_index()
g4 = r25[r25.GENVEG == 4].groupby(["year", "sensor"]).agg(CO2_4=("CO2", "sum"), CO_4=("CO", "sum"), PM25_4=("PM25", "sum")).reset_index()
g = g.merge(g4, on=["year", "sensor"], how="left").fillna(0.0); g["A"] /= 1e6
# k_s = (26,755 / 7,400) x EF_s(tropical forest) / EF_s(temperate forest), Wiedinmyer et al. 2023, Tables 2 and 4, exactly
# as in a27 (which reads them from emission_factor_check.csv, column ef_table4, GENVEG 3 and 4)
EF4 = {"CO2": (1643.0, 1510.0), "CO": (93.0, 122.0), "PM25": (9.9, 15.0)}
efc = IN / "emission_factor_check.csv"
if efc.exists():
    _e = pd.read_csv(efc).set_index(["species", "GENVEG"]).ef_table4
    assert all(_e[(s, 3)] == v[0] and _e[(s, 4)] == v[1] for s, v in EF4.items())
K = {s: 26755.0 / 7400.0 * v[0] / v[1] for s, v in EF4.items()}
assert ["%.4f" % K[s] for s in ("CO2", "CO", "PM25")] == ["3.9340", "2.7561", "2.3863"]   # a27 log
ESi = ES.set_index("year")
MBk = (ESi.mb_area_km2).to_dict(); MCk = (ESi.mcd_area_km2).to_dict()


def ensemble(sp, levels):
    X = []
    for _, r in g.iterrows():
        for forest in ("temperate", "tropical"):
            E = r[sp] + ((K[sp] - 1) * r[sp + "_4"] if forest == "tropical" else 0.0)
            for lab, fn in levels.items():
                X.append(dict(year=r.year, det=r.sensor, forest=forest, area=lab, lnE=np.log(E * fn(r))))
    X = pd.DataFrame(X); g0 = X.lnE.mean(); tot = ((X.lnE - g0) ** 2).sum(); out = {}
    for f in ("year", "det", "forest", "area"):
        mm = X.groupby(f).lnE.agg(["mean", "size"]); out[f] = 100 * (mm["size"] * (mm["mean"] - g0) ** 2).sum() / tot
    out["interactions"] = 100 - sum(out.values())
    spread = X.groupby("year").lnE.agg(lambda v: np.exp(v.max() - v.min()))
    return out, len(X), spread


mapped = {"FINN": lambda r: 1.0, "MapBiomas": lambda r: MBk[r.year] / r.A, "MCD64A1": lambda r: MCk[r.year] / r.A}
s2 = {"FINN": lambda r: 1.0, "FINN/1.76": lambda r: 1 / SLV}
rows = []
for sp in ("CO2", "CO", "PM25"):
    for lab, lv in (("FINN, MapBiomas Fire, MCD64A1", mapped), ("FINN, FINN/1.76", s2), ("FINN only", {"FINN": lambda r: 1.0})):
        o_, n_, spr = ensemble(sp, lv)
        rows.append(dict(species=sp, area_levels=lab, values=n_, within_year_min=spr.min(), within_year_max=spr.max(),
                         **{k: v for k, v in o_.items()}))
FS = pd.DataFrame(rows); FS.to_csv(TAB / "factorial_variance_shares_sentinel2_level.csv", index=False)
L("6. factorial ensemble (share of the total sum of squares of ln E, %)\n" + FS.round(1).to_string(index=False))
save_log()
