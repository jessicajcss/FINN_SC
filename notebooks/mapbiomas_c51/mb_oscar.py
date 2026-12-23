"""mb_oscar.py - formulas of the notebook mapbiomas_c51_oscar_tests.ipynb (FINN x MapBiomas Fire Collection 5.1).
Pure pandas/numpy; every function is tested in tests/test_mb_oscar.py on synthetic data with a known answer."""
import numpy as np
import pandas as pd

VIIRS_HA = 14.0    # nominal area of a VIIRS 375 m detection in FINN v2.5, 0.14 km2 (Wiedinmyer et al. 2023)
MODIS_HA = 100.0   # nominal area of a MODIS 1 km detection in FINN v2.5, 1 km2 (Wiedinmyer et al. 2023)
MMU_HA = 1.4       # MapBiomas Fire removes burned patches of 1.4 ha or less (ATBD Collection 5, Section 2.4)
SIZE_EDGES = [0.0, VIIRS_HA, MODIS_HA, np.inf]
SIZE_LABELS = ["< 14 ha (smaller than a VIIRS pixel)", "14-100 ha (between the VIIRS and MODIS pixels)",
               ">= 100 ha (larger than a MODIS pixel)"]
PRODUCT_CLASSES = {1: "< 10 ha", 2: "10-250 ha", 3: "250-500 ha", 4: "500-5,000 ha", 5: "5,000-10,000 ha",
                   6: "10,000-50,000 ha", 7: "50,000-100,000 ha", 8: ">= 100,000 ha"}   # MapBiomas scar-size page
LULC_GROUPS = {3: "forest formation", 9: "forest plantation", 12: "grassland", 15: "pasture", 21: "mosaic of uses",
               39: "soybean (masked)", 19: "temporary crops (masked)", 20: "sugarcane (masked)",
               41: "other temporary crops (masked)", 40: "rice (masked)", 24: "urban area (masked)",
               33: "water (masked)", 31: "aquaculture (masked)", 30: "mining (masked)", 23: "beach, dune (masked)"}


def lulc_group(code):
    """MapBiomas class code -> name used in the tables ('other' for the remaining classes, 'no class' for 0)."""
    code = int(code) if pd.notna(code) else 0
    if code == 0:
        return "no class"
    return LULC_GROUPS.get(code, "other")


def size_class(area_ha, edges=SIZE_EDGES, labels=SIZE_LABELS):
    """Size class of each scar; left-closed intervals [a, b)."""
    return pd.cut(pd.Series(area_ha, dtype=float), bins=edges, labels=labels, right=False)


def weighted_median(values, weights):
    """Smallest value v such that the weights of values <= v reach half of the total weight."""
    v = np.asarray(values, float); w = np.asarray(weights, float)
    o = np.argsort(v); v, w = v[o], w[o]
    c = np.cumsum(w)
    return float(v[np.searchsorted(c, 0.5 * c[-1])])


def scar_size_table(scars, by=None):
    """Shares of scar number and burned area by size class; area-weighted and plain median scar size (ha).
    scars: DataFrame with area_ha (and the columns in `by`)."""
    s = scars.copy()
    s["size_class"] = size_class(s.area_ha)
    keys = ([by] if isinstance(by, str) else list(by or []))
    rows = []
    for k, g in (s.groupby(keys) if keys else [((), s)]):
        tot_a, tot_n = g.area_ha.sum(), len(g)
        row = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        row.update(scars=tot_n, burned_km2=tot_a / 100, median_ha=float(g.area_ha.median()),
                   area_weighted_median_ha=weighted_median(g.area_ha, g.area_ha))
        for lab in SIZE_LABELS:
            m = g.size_class == lab
            row[f"area_% {lab}"] = 100 * g.area_ha[m].sum() / tot_a if tot_a > 0 else np.nan
            row[f"scars_% {lab}"] = 100 * m.sum() / tot_n if tot_n > 0 else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def monthly_shares(df, value, month="month", by=None):
    """Share (%) of `value` in each calendar month, within each group of `by`; months without value get 0."""
    keys = ([by] if isinstance(by, str) else list(by or []))
    t = df.groupby(keys + [month])[value].sum().unstack(month, fill_value=0.0) if keys else \
        df.groupby(month)[value].sum().to_frame().T
    t = t.reindex(columns=range(1, 13), fill_value=0.0)
    return 100 * t.div(t.sum(axis=1), axis=0)


def season_summary(shares, months=(7, 8, 9)):
    """Peak month and share of the given months for each row of a monthly-share table."""
    return pd.DataFrame({"peak_month": shares.idxmax(axis=1),
                         f"share_% months {months[0]}-{months[-1]}": shares[list(months)].sum(axis=1)})


def colocation_table(pts, thresholds_m, dist_cols=("d_year_m", "d_win_m", "d_other_m"), by=None, weight=None,
                     own_radius="r_nom_m"):
    """Share (%) of FINN records (or of FINN area, with weight='AREA') within each distance of a burned pixel mapped by
    MapBiomas: same year (d_year_m), same year within one month (d_win_m), and the map of another year as a control
    (d_other_m). 'own' uses each record's nominal radius sqrt(AREA/pi)."""
    keys = ([by] if isinstance(by, str) else list(by or []))
    rows = []
    for k, g in (pts.groupby(keys) if keys else [((), pts)]):
        w = g[weight].to_numpy(float) if weight else np.ones(len(g))
        row = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        row["records"] = len(g)
        if weight:
            row[f"{weight}_total"] = w.sum()
        for col in dist_cols:
            for t in ["own"] + list(thresholds_m):
                r = g[own_radius].to_numpy(float) if t == "own" else float(t)
                hit = g[col].to_numpy(float) <= r
                row[f"{col} <= {t}"] = 100 * w[hit].sum() / w.sum() if w.sum() > 0 else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def scar_detection_table(scars, thresholds_m, by="size_class"):
    """Share (%) of scars and of mapped burned area with a FINN record of the same year within each distance."""
    s = scars.copy()
    if by == "size_class" and "size_class" not in s:
        s["size_class"] = size_class(s.area_ha)
    rows = []
    for k, g in s.groupby(by, observed=True):
        row = {by: k, "scars": len(g), "burned_km2": g.area_ha.sum() / 100}
        for t in thresholds_m:
            hit = g.finn_d_m <= t
            row[f"scars_% FINN <= {t} m"] = 100 * hit.mean()
            row[f"area_% FINN <= {t} m"] = 100 * g.area_ha[hit].sum() / g.area_ha.sum()
        rows.append(row)
    return pd.DataFrame(rows)


def scar_control_table(scars, thresholds_m, same="finn_dc_same_m", other="finn_dc_other_m", by="size_class"):
    """Share (%) of scars whose centroid has a FINN record of the same year within each distance, the same share with
    the FINN records of another year (control: places where fires recur), and the excess (same - other)."""
    s = scars.copy()
    if by == "size_class" and "size_class" not in s:
        s["size_class"] = size_class(s.area_ha)
    rows = []
    for k, g in s.groupby(by, observed=True):
        row = {by: k, "scars": len(g)}
        for t in thresholds_m:
            a, b = 100 * (g[same] <= t).mean(), 100 * (g[other] <= t).mean()
            row[f"same year <= {t} m"], row[f"other year <= {t} m"], row[f"excess {t} m"] = a, b, a - b
        rows.append(row)
    return pd.DataFrame(rows)
