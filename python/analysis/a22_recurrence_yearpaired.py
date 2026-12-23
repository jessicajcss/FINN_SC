#!/usr/bin/env python3
"""a22 - fire recurrence and land cover with annual MapBiomas maps paired by year (2026-12-07).

Question (ES&T revision, comment of Jessica on "the 2019 MapBiomas map", 2026-12-07; Oscar's comment C4 of 2026-10-18):
does the association between fire recurrence and land cover (a13, one map: Collection 10, 2019) hold with the most
recent MapBiomas collection and with the land cover of the same year as each event?

Data
  events      results/tables/events.csv.gz (a01): FINN MODIS+VIIRS events 2012-2025, persistent thermal anomalies
              excluded (flag); event position = centroid of its detections (as in a13).
  cells       results/tables/recurrence_grid_2km.csv (a13): the 2 km cells of the main analysis (same cells, same R).
  land cover  data/external/mapbiomas_<TAG>_lulc<year>_SC_120m.npz for every year 2012-2025 (TAG = c11 by default,
              written by gee/mapbiomas_lulc_annual_2012_2025.ipynb; same format as the Collection 10 files of a13).
Designs (land-cover groups, pixel areas and dominant-class rule of a13)
  A  fixed map of 2019 of the new collection: a13 with the new collection only (isolates the collection change);
  B  fixed map of the most recent year (2025);
  C  modal class: the dominant group of each cell in each of the 14 annual maps, and the most frequent of them
     (ties: the class of the most recent map among the tied ones); R >= 7 selection ratio as in a13;
  D  year-paired cell-years: each cell-year is "burned" when it holds at least one event centroid of that year and takes
     the dominant group of that year's map; selection ratio = share of the burned cell-years in a group / share of all
     cell-years in that group.
  Intervals: spatial block bootstrap with 20 km blocks and 999 replicates (a14), resampling whole blocks (with all
  their cell-years in D). Stability: share of cells whose dominant group changed at least once from 2012 to 2025.
  Spatial error model of a13 (empirical logit of R) with the 2012-2025 mean of the annual fractions.
Outputs (results/tables/, or the folder in the environment variable A22_OUT)
  recurrence_yearpaired_by_landcover.csv, recurrence_yearpaired_cells.csv.gz, recurrence_yearpaired_sem.csv,
  results/logs/a22_recurrence_yearpaired.txt
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
from _setup import TAB, Log
import a13_recurrence_landcover as a13

TAG = os.environ.get("A22_TAG", "c11")
EXT = Path(os.environ.get("A22_EXT", str(a13.EXT)))
OUT = Path(os.environ.get("A22_OUT", str(TAB)))
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261207
YEARS = list(range(a13.Y0, a13.Y1 + 1))
ORDER = a13.ORDER
L = Log("a22_recurrence_yearpaired")


def pixels(year):
    """a13.landcover_pixels for the file of another collection"""
    f = EXT / f"mapbiomas_{TAG}_lulc{year}_SC_120m.npz"
    if not f.is_file():
        raise SystemExit(f"missing {f}: run gee/mapbiomas_lulc_annual_2012_2025.ipynb first")
    z = np.load(f)                   # same code as a13.landcover_pixels, for the file of another collection
    a, inside, t = z["a"], z["inside"], z["transform"]
    rr, cc = np.nonzero(inside & (a > 0))
    lon = t[2] + (cc + 0.5) * t[0]
    lat = t[5] + (rr + 0.5) * t[4]
    R = 6371007.2
    dl, dp = np.radians(t[0]), np.radians(-t[4])
    area = (R ** 2) * dl * (np.sin(np.radians(lat) + dp / 2) - np.sin(np.radians(lat) - dp / 2))
    lut = np.full(256, len(ORDER) - 1, dtype=np.int8)
    for k, g in enumerate(ORDER[:-1]):
        lut[a13.GROUPS[g]] = k
    grp = lut[a[rr, cc]]
    x, y = a13.TO_UTM.transform(lon, lat)
    return x, y, area, grp


def fractions(year, cells, size_m=2000.0):
    """group fractions of each retained cell in the map of one year"""
    x, y, area, grp = pixels(year)
    ix = np.floor(x / size_m).astype(np.int64); iy = np.floor(y / size_m).astype(np.int64)
    A = pd.DataFrame({"ix": ix, "iy": iy, "g": grp, "a": area})
    tab = A.pivot_table(index=["ix", "iy"], columns="g", values="a", aggfunc="sum", fill_value=0.0)
    tab.columns = [ORDER[c] for c in tab.columns]
    for g in ORDER:
        if g not in tab:
            tab[g] = 0.0
    tab = tab[ORDER]
    frac = tab.div(tab.sum(axis=1), axis=0)
    frac = cells.set_index(["ix", "iy"])[[]].join(frac, how="left")
    miss = frac[ORDER].isna().all(axis=1)
    frac = frac.fillna(0.0)
    frac["dominant"] = frac[ORDER].idxmax(axis=1)
    frac.loc[miss, "dominant"] = "none"
    return frac.reset_index(), int(miss.sum())


def summarise(design, dom, hit, blk, unit, n=999):
    """selection ratios and 20 km block-bootstrap intervals (blocks resampled with replacement; computed from the
    class counts of each block, which gives the same replicates as concatenating the sampled blocks)"""
    blocks, bi = np.unique(blk, return_inverse=True)
    gi = np.array([ORDER.index(g) if g in ORDER else -1 for g in dom])
    ok = gi >= 0
    Na = np.zeros((len(blocks), len(ORDER))); Nh = np.zeros((len(blocks), len(ORDER)))
    np.add.at(Na, (bi[ok], gi[ok]), 1); np.add.at(Nh, (bi[ok & hit], gi[ok & hit]), 1)
    def ratio(w):
        a = w @ Na; h = w @ Nh
        with np.errstate(invalid="ignore", divide="ignore"):
            return (h / h.sum()) / (a / a.sum())
    base = ratio(np.ones(len(blocks)))
    rng = np.random.default_rng(SEED)
    B = np.array([ratio(np.bincount(rng.integers(0, len(blocks), len(blocks)), minlength=len(blocks)))
                  for _ in range(n)])
    rows = []
    for k, g in enumerate(ORDER):
        rows.append(dict(design=design, unit=unit, dominant=g, n=int((dom == g).sum()),
                         pct_all=100 * (dom == g).mean(), pct_hit=100 * (dom[hit] == g).mean(),
                         selection_ratio=base[k], lo95=np.nanpercentile(B[:, k], 2.5),
                         hi95=np.nanpercentile(B[:, k], 97.5), blocks=len(blocks), replicates=n))
    T = pd.DataFrame(rows)
    L(f"\n{design} ({unit}; hit = {'R >= 7' if unit == 'cells' else 'event in that year'}; {int(hit.sum())} of {len(hit)}):")
    L(T[["dominant", "n", "pct_all", "pct_hit", "selection_ratio", "lo95", "hi95"]].round(3).to_string(index=False))
    return T


def main():
    G = pd.read_csv(TAB / "recurrence_grid_2km.csv")
    cells = G[["ix", "iy", "x_c", "y_c", "R", "events"]].copy()
    L(f"cells of the a13 main grid: {len(cells)}; land cover: MapBiomas {TAG}, {YEARS[0]}-{YEARS[-1]}")
    E = pd.read_csv(TAB / "events.csv.gz")
    mv = E[(E.sensor == "MODIS+VIIRS") & E.year.between(YEARS[0], YEARS[-1]) & (~E.flag)].copy()
    ex, ey = a13.TO_UTM.transform(mv.lon.values, mv.lat.values)
    ev = pd.DataFrame({"ix": np.floor(ex / 2000).astype(np.int64), "iy": np.floor(ey / 2000).astype(np.int64),
                       "year": mv.year.values}).drop_duplicates()
    hit_cy = set(zip(ev.ix, ev.iy, ev.year))
    R_chk = ev.groupby(["ix", "iy"]).year.nunique()
    r = cells.set_index(["ix", "iy"]).R
    assert (R_chk.reindex(r.index).fillna(0).astype(int) == r).all(), "recurrence differs from a13"
    doms, fr_sum, missing = {}, None, {}
    for y in YEARS:
        F, miss = fractions(y, cells)
        doms[y] = F.dominant.values
        missing[y] = miss
        fr = F[ORDER].values
        fr_sum = fr if fr_sum is None else fr_sum + fr
        L(f"{y}: dominant groups " + "; ".join(f"{g} {100 * (F.dominant == g).mean():.1f}%" for g in ORDER) +
          (f"; cells without classified pixels {miss}" if miss else ""))
    D = pd.DataFrame(doms)
    cells["blk"] = (np.floor(cells.x_c / 20000).astype(int).astype(str) + "_" +
                    np.floor(cells.y_c / 20000).astype(int).astype(str))
    blk = cells.blk.values
    hi = cells.R.values >= 7
    tabs = []
    # A and B: fixed maps of the new collection
    for yy, name in ((2019, f"A fixed map {TAG} 2019"), (YEARS[-1], f"B fixed map {TAG} {YEARS[-1]}")):
        tabs.append(summarise(name, D[yy].values, hi, blk, "cells"))
    # C: modal class over the 14 maps (ties: most recent tied class)
    def modal(row):
        c = row.value_counts()
        top = c[c == c.max()].index
        for yy in YEARS[::-1]:
            if row[yy] in top:
                return row[yy]
    mode = D.apply(modal, axis=1).values
    tabs.append(summarise(f"C modal class {TAG} {YEARS[0]}-{YEARS[-1]}", mode, hi, blk, "cells"))
    changed = (D.nunique(axis=1) > 1).values
    L(f"\ncells whose dominant group changed at least once in {YEARS[0]}-{YEARS[-1]}: {100 * changed.mean():.1f}%; "
      "by modal group: " + "; ".join(f"{g} {100 * changed[mode == g].mean():.1f}%" for g in ORDER if (mode == g).any()))
    # D: year-paired cell-years
    cy_dom = np.concatenate([D[y].values for y in YEARS])
    cy_hit = np.concatenate([np.fromiter(((i, j, y) in hit_cy for i, j in zip(cells.ix, cells.iy)), bool, len(cells))
                             for y in YEARS])
    cy_blk = np.concatenate([blk for _ in YEARS])
    cell_set = set(zip(cells.ix, cells.iy))
    assert cy_hit.sum() == sum((k[0], k[1]) in cell_set for k in hit_cy)
    tabs.append(summarise(f"D year-paired cell-years {TAG}", cy_dom, cy_hit, cy_blk, "cell-years"))
    T = pd.concat(tabs, ignore_index=True)
    T.to_csv(OUT / "recurrence_yearpaired_by_landcover.csv", index=False)
    # spatial error model with the 2012-2025 mean fractions
    M = cells.copy()
    mf = fr_sum / len(YEARS)
    for k, g in enumerate(ORDER):
        M[g] = mf[:, k]
    if os.environ.get("A22_SEM", "1") == "0":       # quick test runs only
        L.save(); return
    n0 = len(a13.L.lines)
    sem = a13.sem_fit(M, f"2 km | events all | mean of the annual {TAG} maps {YEARS[0]}-{YEARS[-1]}")
    for line in a13.L.lines[n0:]:
        L.lines.append(line)
    pd.DataFrame(sem).to_csv(OUT / "recurrence_yearpaired_sem.csv", index=False)
    cells.assign(modal=mode, changed=changed, **{f"dom_{y}": D[y].values for y in YEARS}).drop(columns="blk").to_csv(
        OUT / "recurrence_yearpaired_cells.csv.gz", index=False)
    try:
        shown = OUT.resolve().relative_to(TAB.resolve().parents[1]).as_posix()     # relative to the repository
    except ValueError:
        shown = str(OUT)
    L(f"\nsaved in {shown}")
    L.save()


if __name__ == "__main__":
    main()
