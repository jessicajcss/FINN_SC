#!/usr/bin/env python3
"""a27 - two further checks asked after the adversarial reviews of the ES&T manuscript (11 Dec 2026).

No new data. Inputs: results/tables/events.csv.gz (a01), recurrence_grid_2km.csv (a13), series_state_all_products.csv,
mapbiomas_state.csv, emission_scenario_mapped_area.csv, emission_factor_check.csv and the archived records.

A. Recurrence without the incomplete year 2024 (its near-real-time files lack 40 days, 33 of them in July-September).
   Same 2 km cells (EPSG:31982, origin at multiples of 2 km, >= 50% classified land, dominant class of the 2019 MapBiomas
   map) and events (MODIS+VIIRS, persistent thermal anomalies excluded) as a13. R13 = number of years of 2012-2025 except
   2024 with an event; high recurrence = R13 >= 7 (at least half of the 13 years); also 2012-2023 with R12 >= 6.
   Selection ratio = share of a class among high-recurrence cells / its share among all cells; 95% interval from a block
   bootstrap with blocks of 20 km (as a14), 999 replicates, seed 20261211.
B. Factorial structural ensemble. For each year and species s (CO2, CO, PM2.5), every combination of
   detection source d (MODIS, MODIS+VIIRS) x forest class c (temperate as in FINN v2.5, tropical scenario)
   x area term a (FINN, MapBiomas Fire, MCD64A1):
       E(y,d,c,a) = E_FINN(y,d) * f_c(y,d) * f_a(y,d)
   f_c = 1 + p_TF(y,d) * (k_s - 1), p_TF = share of emission s from temperate-forest records (GENVEG 4),
   k_s = (26,755 / 7,400) * EF_s(tropical) / EF_s(temperate) (Wiedinmyer et al. 2023, Tables 2 and 4; implied EFs checked in
   emission_factor_check.csv); f_a = A_map(y) / A_FINN(y,d), keeping the FINN emission per unit area (Table S23 logic).
   Both scenario factors multiply, because E = area x emission per unit area and the class scenario changes only the
   emission per unit area. The ensemble is a balanced full factorial with one value per cell, so the total sum of squares
   of ln E splits exactly into main effects and interactions (inclusion-exclusion of marginal means). Shares are reported
   for 2012-2021 (one model version) and 2012-2023. The shares depend on the levels chosen; they describe this ensemble,
   not a probability distribution of the true emissions.
Outputs: results/tables/recurrence_without_2024.csv, factorial_ensemble.csv, factorial_variance_shares.csv;
log results/logs/a27_review_extensions.txt.
"""
from itertools import combinations
import numpy as np
import pandas as pd
from pyproj import Transformer
from _setup import TAB, Log, load_records

L = Log("a27_review_extensions")
TO_UTM = Transformer.from_crs(4326, 31982, always_xy=True)
ORDER = ["forest", "grassland", "pasture", "agriculture", "plantation", "other"]

# ---------------------------------------------------------------- A. recurrence without 2024
G = pd.read_csv(TAB / "recurrence_grid_2km.csv")
E = pd.read_csv(TAB / "events.csv.gz")
mv = E[(E.sensor == "MODIS+VIIRS") & E.year.between(2012, 2025) & (~E.flag)]
x, y = TO_UTM.transform(mv.lon.values, mv.lat.values)
ev = pd.DataFrame({"ix": np.floor(x / 2000).astype(np.int64), "iy": np.floor(y / 2000).astype(np.int64),
                   "year": mv.year.values})
yrs_cell = ev.groupby(["ix", "iy"]).year.agg(lambda s: frozenset(s))
G = G.join(yrs_cell.rename("yrs"), on=["ix", "iy"])
G["yrs"] = G.yrs.apply(lambda s: s if isinstance(s, frozenset) else frozenset())
G["R_chk"] = G.yrs.apply(len)
assert (G.R_chk == G.R).all(), "R not reproduced"
L(f"cells {len(G)}; R reproduced from events.csv.gz in all cells")
G["R13"] = G.yrs.apply(lambda s: len(s - {2024}))
G["R12"] = G.yrs.apply(lambda s: len(s - {2024, 2025}))
G["bx"] = np.floor(G.x_c / 20000).astype(int); G["by"] = np.floor(G.y_c / 20000).astype(int)
blocks = G.groupby(["bx", "by"]).indices
bkeys = list(blocks)
rng = np.random.default_rng(20261211)
rows = []
for lab, col, thr, ny in (("2012-2025 (main text)", "R", 7, 14), ("without 2024", "R13", 7, 13),
                          ("2012-2023", "R12", 6, 12)):
    hi = (G[col] >= thr).values
    dom = G.dominant.values
    for g in ("grassland", "forest", "plantation", "agriculture", "pasture"):
        isg = dom == g
        sr = (isg[hi].mean()) / isg.mean()
        bs = []
        for _ in range(999):
            pick = rng.integers(0, len(bkeys), len(bkeys))
            idx = np.concatenate([blocks[bkeys[k]] for k in pick])
            h, s = hi[idx], isg[idx]
            if h.sum() and s.sum():
                bs.append(s[h].mean() / s.mean())
        lo, up = np.percentile(bs, [2.5, 97.5])
        rows.append(dict(years=lab, n_years=ny, threshold=thr, cls=g, cells_class=int(isg.sum()),
                         pct_cells_high=100 * hi.mean(), pct_class_cells_high=100 * hi[isg].mean(),
                         pct_of_high_cells=100 * isg[hi].mean(), selection_ratio=sr, sr_lo95=lo, sr_hi95=up))
        if g == "grassland":
            L(f"{lab}: R >= {thr} of {ny}: {100 * hi.mean():.1f}% of cells; grassland-dominated cells with high "
              f"recurrence {100 * hi[isg].mean():.1f}%; grassland share of high cells {100 * isg[hi].mean():.1f}%; "
              f"selection ratio {sr:.2f} (95% {lo:.2f}-{up:.2f})")
RT = pd.DataFrame(rows)
RT.to_csv(TAB / "recurrence_without_2024.csv", index=False)
for lab in RT.years.unique():
    s = RT[RT.years == lab].set_index("cls")
    L(f"  {lab}: SR forest {s.loc['forest', 'selection_ratio']:.2f} ({s.loc['forest', 'sr_lo95']:.2f}-"
      f"{s.loc['forest', 'sr_hi95']:.2f}); plantation {s.loc['plantation', 'selection_ratio']:.2f} "
      f"({s.loc['plantation', 'sr_lo95']:.2f}-{s.loc['plantation', 'sr_hi95']:.2f})")

# ---------------------------------------------------------------- B. factorial structural ensemble
EF = pd.read_csv(TAB / "emission_factor_check.csv").set_index(["species", "GENVEG"]).ef_table4
FUEL = 26755.0 / 7400.0
K = {s: FUEL * EF[(s, 3)] / EF[(s, 4)] for s in ("CO2", "CO", "PM25")}
L("k (tropical / temperate per temperate-forest record): " + ", ".join(f"{s} {v:.4f}" for s, v in K.items()))
S = pd.read_csv(TAB / "series_state_all_products.csv")
S = S[(S.version.isin(["v2.5", "v2.5.1"])) & S.year.between(2012, 2023)].set_index(["year", "sensor"])
mb = pd.read_csv(TAB / "mapbiomas_state.csv").set_index("year")
mc = pd.read_csv(TAB / "emission_scenario_mapped_area.csv").set_index("year")
recs = {"MODIS": load_records("MODIS"), "MODIS+VIIRS": load_records("MV")}
YRS = list(range(2012, 2024))
DET = ["MODIS", "MODIS+VIIRS"]; CLS = ["temperate", "tropical"]; AREA = ["FINN", "MapBiomas", "MCD64A1"]
ens = []
for d in DET:
    r = recs[d]
    r = r[r.year.between(2012, 2023)]
    tot = r.groupby("year")[["CO2", "CO", "PM25", "AREA"]].sum()
    tf = r[r.GENVEG == 4].groupby("year")[["CO2", "CO", "PM25"]].sum()
    for yy in YRS:
        aF = S.loc[(yy, d), "area_km2"]
        assert abs(tot.loc[yy, "AREA"] / 1e6 / aF - 1) < 1e-9
        for s in ("CO2", "CO", "PM25"):
            e0 = S.loc[(yy, d), s]
            assert abs(tot.loc[yy, s] / e0 - 1) < 1e-9
            p = tf.loc[yy, s] / tot.loc[yy, s]
            for c in CLS:
                fc = 1.0 if c == "temperate" else 1 + p * (K[s] - 1)
                for a in AREA:
                    fa = 1.0 if a == "FINN" else (mb.loc[yy, "mb"] if a == "MapBiomas" else mc.loc[yy, "mcd_area_km2"]) / aF
                    ens.append(dict(year=yy, species=s, detection=d, forest_class=c, area_term=a, E_t=e0 * fc * fa,
                                    f_class=fc, f_area=fa))
ENS = pd.DataFrame(ens)
chk = ENS[(ENS.species == "CO2") & (ENS.detection == "MODIS+VIIRS") & (ENS.area_term == "FINN") &
          (ENS.forest_class == "tropical")].set_index("year").f_class
fca = pd.read_csv(TAB / "forest_class_scenario_annual.csv").set_index("year").scenario_vs_reported
assert np.allclose(chk.values, fca.loc[YRS].values), "class factor does not reproduce Table S17d"
L("tropical-class factors (CO2, MODIS+VIIRS) reproduce forest_class_scenario_annual.csv")
ENS.to_csv(TAB / "factorial_ensemble.csv", index=False)


def decompose(X, names):
    """exact SS decomposition of a balanced full factorial (one value per cell) into all effects"""
    dims = list(range(X.ndim)); gm = X.mean(); tot = ((X - gm) ** 2).sum()
    marg = {}
    for k in range(0, X.ndim + 1):
        for T in combinations(dims, k):
            other = tuple(i for i in dims if i not in T)
            marg[T] = X.mean(axis=other, keepdims=True) if other else X
    out = {}
    for k in range(1, X.ndim + 1):
        for Sset in combinations(dims, k):
            eff = 0
            for j in range(0, k + 1):
                for T in combinations(Sset, j):
                    eff = eff + (-1) ** (k - j) * marg[T]
            out[" x ".join(names[i] for i in Sset)] = float((np.broadcast_to(eff, X.shape) ** 2).sum())
    assert abs(sum(out.values()) - tot) < 1e-9 * max(tot, 1)
    return tot, out


shares = []
for s in ("CO2", "CO", "PM25"):
    for per, ys in (("2012-2021", list(range(2012, 2022))), ("2012-2023", YRS)):
        for design, alev in (("detection x class x area (FINN, MapBiomas, MCD64A1)", AREA),
                             ("detection x class x area (FINN, MapBiomas)", AREA[:2]),
                             ("detection x class (FINN area)", AREA[:1])):
            sub = ENS[(ENS.species == s) & ENS.year.isin(ys) & ENS.area_term.isin(alev)]
            X = np.empty((len(ys), 2, 2, len(alev)))
            for i, yy in enumerate(ys):
                for j, d in enumerate(DET):
                    for k, c in enumerate(CLS):
                        for m, a in enumerate(alev):
                            X[i, j, k, m] = np.log(sub[(sub.year == yy) & (sub.detection == d) & (sub.forest_class == c)
                                                       & (sub.area_term == a)].E_t.iloc[0])
            names = ["year", "detection", "forest class", "area term"]
            if len(alev) == 1:
                X = X[..., 0]; names = names[:3]
            tot, out = decompose(X, names)
            for eff, ss in out.items():
                shares.append(dict(species=s, years=per, design=design, effect=eff, ss=ss, share_pct=100 * ss / tot,
                                   ss_total=tot, n_values=X.size))
            main = {e: 100 * v / tot for e, v in out.items() if " x " not in e}
            inter = 100 * sum(v for e, v in out.items() if " x " in e) / tot
            L(f"{s} {per} | {design}: " + "; ".join(f"{e} {v:.1f}%" for e, v in main.items()) +
              f"; interactions {inter:.1f}%")
SH = pd.DataFrame(shares)
SH.to_csv(TAB / "factorial_variance_shares.csv", index=False)
# spread of the ensemble within each year against the interannual range
c2 = ENS[(ENS.species == "CO2") & ENS.year.between(2012, 2021)]
w = c2.groupby("year").E_t.agg(lambda v: v.max() / v.min())
ref = c2[(c2.detection == "MODIS+VIIRS") & (c2.forest_class == "temperate") & (c2.area_term == "FINN")].set_index("year").E_t
L(f"CO2 2012-2021: max/min across the 12 configurations within a year {w.min():.0f}-{w.max():.0f}; without the mapped "
  f"areas {c2[c2.area_term == 'FINN'].groupby('year').E_t.agg(lambda v: v.max() / v.min()).min():.2f}-"
  f"{c2[c2.area_term == 'FINN'].groupby('year').E_t.agg(lambda v: v.max() / v.min()).max():.2f}; "
  f"interannual max/min of this inventory {ref.max() / ref.min():.2f}")
L.save()
