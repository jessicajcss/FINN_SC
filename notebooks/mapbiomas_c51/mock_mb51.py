"""mock_mb51.py - synthetic Earth Engine exports (same file names and columns as the notebook's tasks) with a known
answer, so that the analysis cells can be checked without Earth Engine. Known answers:
* Test 1: MapBiomas C5.1 = FINN area / 20 in every municipality and year (ratio 20 everywhere); C4 = C5.1 / 1.05.
* Test 2: scar areas drawn so that 50% of the burned area lies in scars < 14 ha and 80% in scars < 100 ha.
* Test 3: the MapBiomas month of each FINN month is one month later (peak one month after FINN).
* Test 4: 40% of the records lie 0-150 m from a scar of the same year, 10% from a scar of year - 2; all others
  1,500-2,100 m away. Scars >= 100 ha all have a FINN record within 300 m, scars < 14 ha one in four."""
import numpy as np
import pandas as pd


def write(REC, mun_s, out_dir, years, seed=1, parts_years=(), pts_chunk=1500, edges=None, check_year=None):
    rng = np.random.default_rng(seed)
    cent = mun_s.set_index("CD_MUN").geometry.representative_point()
    lc_codes = np.array([12, 15, 21, 3, 39])
    for y in years:
        r = REC[REC.year == y]
        fm = r.groupby("CD_MUN").AREA.sum() / 1e6
        mun = mun_s[["CD_MUN", "NM_MUN", "mesorregiao"]].copy()
        mun["year"] = y
        mun["mb51_km2"] = mun.CD_MUN.map(fm).fillna(0.0) / 20.0
        if y <= 2024:
            mun["mb4_km2"] = mun.mb51_km2 / 1.05
        mshare = (r.assign(m2=(r.month % 12) + 1).groupby(["CD_MUN", "m2"]).AREA.sum()
                  .unstack(fill_value=0.0).reindex(columns=range(1, 13), fill_value=0.0))
        mshare = mshare.div(mshare.sum(axis=1), axis=0)
        for m in range(1, 13):
            mun[f"m{m:02d}_km2"] = mun.mb51_km2 * mun.CD_MUN.map(mshare[m]).fillna(0.0)
        for k, f in zip(range(1, 9), [0.5, 0.45, 0.05, 0, 0, 0, 0, 0]):
            mun[f"sz{k}_km2"] = mun.mb51_km2 * f
        mun.to_csv(out_dir / f"M51_mun_{y}.csv", index=False)
        # scars: three size groups, areas per group set by the known shares
        rows = []
        for cd, a_km2 in mun.set_index("CD_MUN").mb51_km2.items():
            if a_km2 <= 0:
                continue
            a_ha = a_km2 * 100
            for share, lo, hi in ((0.5, 1.5, 13.9), (0.3, 14.0, 99.0), (0.2, 100.0, 400.0)):
                left = a_ha * share
                while left > 0:
                    s = min(rng.uniform(lo, hi), left) if left >= lo else left
                    big = lo >= 100
                    d = rng.uniform(0, 300) if (big or rng.random() < 0.25) else rng.uniform(1500, 2100)
                    p = cent.loc[cd]
                    rows.append(dict(year=y, area_m2=s * 1e4, finn_d_m=d, month=int(rng.integers(7, 10)),
                                     lulc=int(rng.choice(lc_codes)), lon=p.x + rng.normal(0, 0.005),
                                     lat=p.y + rng.normal(0, 0.005)))
                    left -= s
        sc = pd.DataFrame(rows)
        if y in parts_years or y == check_year:          # strips by longitude, as the notebook exports them
            k = np.clip(np.searchsorted(edges, sc.lon.values, side="right") - 1, 0, len(edges) - 2)
            pref = "M51_scars" if y in parts_years else "M51_scarcheck"
            for s_ in range(len(edges) - 1):
                sc[k == s_].to_csv(out_dir / f"{pref}_{y}_s{s_:02d}.csv", index=False)
        if y not in parts_years:
            sc.to_csv(out_dir / f"M51_scars_{y}.csv", index=False)
        u = rng.random(len(r))
        d_year = np.where(u < 0.4, rng.uniform(0, 150, len(r)), rng.uniform(1500, 2100, len(r)))
        d_other = np.where(u > 0.9, rng.uniform(0, 150, len(r)), rng.uniform(1500, 2100, len(r)))
        pt = pd.DataFrame({"rid": r.rid.values, "month": r.month.values, "d_year_m": d_year,
                           "d_win_m": np.where(rng.random(len(r)) < 0.5, d_year, 2100.0), "d_other_m": d_other,
                           "lulc": rng.choice(lc_codes, len(r))})
        cols = ["rid", "d_year_m", "d_win_m", "d_other_m", "lulc"]
        if y in parts_years:                             # chunks of pts_chunk records sorted by month and rid
            pt = pt.sort_values(["month", "rid"])
            for c, i0 in enumerate(range(0, len(pt), pts_chunk)):
                pt.iloc[i0:i0 + pts_chunk][cols].to_csv(out_dir / f"M51_pts_{y}_c{c:02d}.csv", index=False)
        else:
            pt[cols].to_csv(out_dir / f"M51_pts_{y}.csv", index=False)
