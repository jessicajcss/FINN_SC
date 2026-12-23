#!/usr/bin/env python3
"""a24 - share of the FINN area on the land-cover classes that MapBiomas Fire removes after classification
(ES&T manuscript, Burned-Area Term; SI Section S18).

MapBiomas Fire Collection 4 (ATBD, Section 2.6; MapBiomas, 2025) removes, after classification, the pixels classified
as burned within some land use and land cover classes of MapBiomas Collection 9. In the Atlantic Forest these are
  - in the whole biome: water (33, 31), urban area (24), rice (40), mining (30), beach, dune and sand spot (23);
  - in its classification regions 6 and 7 only: soybean (39), temporary crops (19), sugarcane (20) and other
    temporary crops (41).
The ATBD does not number the regions on its map (Figure 2), so whether Santa Catarina lies in regions 6 or 7 is not
documented; the two groups are therefore reported separately.

Each FINN record (MODIS+VIIRS, all records, as in the annual area compared with the maps) is given the MapBiomas class
of the 120 m pixel that holds its coordinate, in the Collection 10 map of 2019 (main, as in a13) and the Collection 10.1
map of 2023 (sensitivity) archived in data/external/. The FINN detections (375 m to 1 km) are larger than these pixels,
so the shares describe where the detection centres lie, not the area of each class inside a detection.
Output: results/tables/finn_area_on_mapbiomas_masked_classes.csv; log results/logs/a24_mapbiomas_fire_masks.txt.

Block B (2026-12-09): where the crop masks apply. gee/mapbiomas_fire_c4_mask_check.ipynb (run by the authors on
2026-12-08) crossed the MapBiomas Fire Collection 4 burned layer with the Collection 9 class of the same year at 30 m:
data/external/mapbiomas_fire_c4_SC_burned_by_lulc9_class_2012_2024.csv (State, year, class) and
data/external/mapbiomas_fire_c4_SC_municipal_crop_burned_2012_2023.csv (municipal totals of 2012-2023; raw exports in
data/external/raw/mapbiomas_fire_c4_mask_check/). The whole-biome classes never burned (control), and burned soybean and
other temporary crops appear only in part of the State, so the FINN area on these crops is split between the
municipalities where MapBiomas Fire mapped no burned crop pixel in 2012-2023 and the others.
Output: results/tables/mapbiomas_crop_masks_by_mesoregion.csv and mapbiomas_crop_masks_by_year.csv (figure
python/analysis/fig_mapbiomas_crop_masks.py)."""
import numpy as np
import pandas as pd
from _setup import ROOT, TAB, Log, load_records

L = Log("a24_mapbiomas_fire_masks")
EXT = ROOT / "data" / "external"
WHOLE = {33: "water", 31: "water", 24: "urban", 40: "rice", 30: "mining", 23: "beach_dune_sand"}
REG67 = {39: "soybean", 19: "temporary_crops", 20: "sugarcane", 41: "other_temporary_crops"}

rec = load_records("MV")
rec = rec[rec.year.between(2012, 2025)].reset_index(drop=True)
rows = []
for map_year in (2019, 2023):
    z = np.load(EXT / f"mapbiomas_c10_lulc{map_year}_SC_120m.npz")
    a, inside, t = z["a"], z["inside"], z["transform"]
    col = np.floor((rec.LONGI.values - t[2]) / t[0]).astype(int)
    row = np.floor((rec.LATI.values - t[5]) / t[4]).astype(int)
    ok = (row >= 0) & (row < a.shape[0]) & (col >= 0) & (col < a.shape[1])
    cls = np.zeros(len(rec), dtype=int)
    cls[ok] = a[row[ok], col[ok]]
    r = rec.assign(cls=cls, km2=rec.AREA / 1e6)
    r["group"] = np.where(r.cls.isin(list(WHOLE)), "masked_whole_biome",
                          np.where(r.cls.isin(list(REG67)), "masked_regions_6_7",
                                   np.where(r.cls == 0, "unclassified_or_outside", "not_masked")))
    for y, g in r.groupby("year"):
        tot = g.km2.sum()
        d = dict(year=y, map_year=map_year, finn_area_km2=tot)
        for grp in ("masked_whole_biome", "masked_regions_6_7", "unclassified_or_outside", "not_masked"):
            d[f"{grp}_km2"] = g.km2[g.group == grp].sum()
            d[f"{grp}_pct"] = 100 * d[f"{grp}_km2"] / tot
        for c, name in {**{40: "rice", 24: "urban", 33: "water"}, **{39: "soybean", 41: "other_temporary_crops"}}.items():
            d[f"{name}_pct"] = 100 * g.km2[g.cls == c].sum() / tot
        rows.append(d)
T = pd.DataFrame(rows)
T.to_csv(TAB / "finn_area_on_mapbiomas_masked_classes.csv", index=False)

L("a24 - FINN area (MODIS+VIIRS, all records) on the classes removed by MapBiomas Fire Collection 4 in the Atlantic Forest")
for my, g in T.groupby("map_year"):
    p = g[g.year.between(2012, 2024)]
    tot = p.finn_area_km2.sum()
    w = p.masked_whole_biome_km2.sum() / tot * 100
    r67 = p.masked_regions_6_7_km2.sum() / tot * 100
    L(f"  map {my}, 2012-2024: whole-biome classes {w:.1f}% of the FINN area (yearly {p.masked_whole_biome_pct.min():.1f}"
      f"-{p.masked_whole_biome_pct.max():.1f}%; rice {p.rice_pct.min():.1f}-{p.rice_pct.max():.1f}%, urban "
      f"{p.urban_pct.min():.1f}-{p.urban_pct.max():.1f}%, water {p.water_pct.min():.1f}-{p.water_pct.max():.1f}%); "
      f"regions 6-7 crop classes {r67:.1f}% (yearly {p.masked_regions_6_7_pct.min():.1f}-{p.masked_regions_6_7_pct.max():.1f}%; "
      f"soybean {p.soybean_pct.min():.1f}-{p.soybean_pct.max():.1f}%, other temporary crops "
      f"{p.other_temporary_crops_pct.min():.1f}-{p.other_temporary_crops_pct.max():.1f}%); "
      f"unclassified or outside {p.unclassified_or_outside_km2.sum() / tot * 100:.1f}%")
    both = (p.masked_whole_biome_km2.sum() + p.masked_regions_6_7_km2.sum()) / tot * 100
    L(f"    both groups together: {both:.1f}%")
# effect on the FINN / MapBiomas ratio (MapBiomas Fire Collection 4, state totals of 2012-2024): FINN area without the
# records on the removed classes, an upper bound of what the masks can explain
MB = pd.read_csv(EXT / "mapbiomas_fogo_col4_SC_municipal_km2_2012_2024.csv").groupby("year").burned_km2.sum()
for my, g in T.groupby("map_year"):
    p = g[g.year.between(2012, 2024)].set_index("year")
    r_all = p.finn_area_km2 / MB
    r_w = (p.finn_area_km2 - p.masked_whole_biome_km2) / MB
    r_b = (p.finn_area_km2 - p.masked_whole_biome_km2 - p.masked_regions_6_7_km2) / MB
    L(f"  map {my}: median FINN / MapBiomas {r_all.median():.1f} (all records), {r_w.median():.1f} (without the "
      f"whole-biome classes), {r_b.median():.1f} (without both groups); range without both {r_b.min():.1f}-{r_b.max():.1f}")

# ------------------------------------------------------------------ B. where the crop masks of regions 6 and 7 apply
SB = pd.read_csv(EXT / "mapbiomas_fire_c4_SC_burned_by_lulc9_class_2012_2024.csv")
MM = pd.read_csv(EXT / "mapbiomas_fire_c4_SC_municipal_crop_burned_2012_2023.csv")
yr = SB.groupby("year").burned_km2.sum()
ctrl = SB[SB.cls.isin(list(WHOLE))].groupby("year").burned_km2.sum().reindex(yr.index, fill_value=0)
crop = SB[SB.cls.isin(list(REG67))].groupby("year").burned_km2.sum().reindex(yr.index, fill_value=0)
p23 = yr.index <= 2023
L(f"B. MapBiomas Fire C4 x Collection 9 (same year; 2024 with the 2023 map): whole-biome classes {ctrl.sum():.3f} km2 "
  f"in 2012-2024; soybean and other temporary crops {crop[p23].min():.2f}-{crop[p23].max():.2f} km2 per year in 2012-2023 "
  f"({(100 * crop / yr)[p23].min():.2f}-{(100 * crop / yr)[p23].max():.2f}% of the burned area), {crop[p23].sum():.2f} km2 "
  f"in total ({100 * crop[p23].sum() / yr[p23].sum():.2f}%); 2024 {crop[2024]:.2f} km2 ({100 * crop[2024] / yr[2024]:.2f}%)")
zero = set(MM.CD_MUN[MM.crop_burned_km2 <= 0])
L(f"   municipalities without any burned crop pixel in 2012-2023: {len(zero)} of {len(MM)}; they hold "
  f"{MM.crop_area_2019_km2[MM.CD_MUN.isin(zero)].sum():.0f} of {MM.crop_area_2019_km2.sum():.0f} km2 of these crops "
  f"(2019) and {MM.burned_km2[MM.CD_MUN.isin(zero)].sum():.0f} of {MM.burned_km2.sum():.0f} km2 of the burned area")
# FINN records on the crop classes (2019 map), by municipality group
z = np.load(EXT / "mapbiomas_c10_lulc2019_SC_120m.npz")
a, t = z["a"], z["transform"]
col = np.floor((rec.LONGI.values - t[2]) / t[0]).astype(int)
row = np.floor((rec.LATI.values - t[5]) / t[4]).astype(int)
ok = (row >= 0) & (row < a.shape[0]) & (col >= 0) & (col < a.shape[1])
cls = np.zeros(len(rec), dtype=int); cls[ok] = a[row[ok], col[ok]]
r = rec.assign(cls=cls, km2=rec.AREA / 1e6, zero_mun=rec.CD_MUN.isin(zero))
r = r[r.year.between(2012, 2024)]
tot = r.km2.sum()
crop_zero = r.km2[r.cls.isin(list(REG67)) & r.zero_mun].sum()
crop_other = r.km2[r.cls.isin(list(REG67)) & ~r.zero_mun].sum()
whole = r.km2[r.cls.isin(list(WHOLE))].sum()
L(f"   FINN area 2012-2024 (2019 map): on the crop classes {100 * (crop_zero + crop_other) / tot:.1f}%, of which "
  f"{100 * crop_zero / tot:.1f}% in the municipalities without burned crop pixels and {100 * crop_other / tot:.1f}% in "
  f"the others; on the whole-biome classes {100 * whole / tot:.1f}%")
g = r.groupby("year")
nc = g[["km2", "cls", "zero_mun"]].apply(lambda d: d.km2[d.cls.isin(list(WHOLE)) | (d.cls.isin(list(REG67)) & d.zero_mun)].sum())
ratio_nc = ((g.km2.sum() - nc) / MB).dropna()
L(f"   median FINN / MapBiomas without the FINN area on the whole-biome classes and on the crops of the municipalities "
  f"without burned crop pixels: {ratio_nc.median():.1f} (yearly {ratio_nc.min():.1f}-{ratio_nc.max():.1f}); all records "
  f"{(g.km2.sum() / MB).dropna().median():.1f}")
byyear = pd.DataFrame({"mapbiomas_burned_km2": yr, "mapbiomas_crop_burned_km2": crop})
byyear["finn_area_km2"] = g.km2.sum()
byyear["finn_crop_area_zero_mun_km2"] = g[["km2", "cls", "zero_mun"]].apply(lambda d: d.km2[d.cls.isin(list(REG67)) & d.zero_mun].sum())
byyear["finn_crop_area_other_mun_km2"] = g[["km2", "cls", "zero_mun"]].apply(lambda d: d.km2[d.cls.isin(list(REG67)) & ~d.zero_mun].sum())
byyear["lulc_year"] = [min(y, 2023) for y in byyear.index]
byyear.rename_axis("year").to_csv(TAB / "mapbiomas_crop_masks_by_year.csv")
mes = MM.groupby("mesorregiao").agg(municipalities=("CD_MUN", "size"),
                                    with_burned_crop=("crop_burned_km2", lambda x: int((x > 0).sum())),
                                    crop_area_2019_km2=("crop_area_2019_km2", "sum"),
                                    mapbiomas_burned_km2=("burned_km2", "sum"),
                                    mapbiomas_crop_burned_km2=("crop_burned_km2", "sum"))
rr = r[r.year <= 2023].merge(MM[["CD_MUN", "mesorregiao"]], on="CD_MUN", how="left")
mes["finn_area_km2"] = rr.groupby("mesorregiao").km2.sum()
mes["finn_area_on_crops_km2"] = rr[rr.cls.isin(list(REG67))].groupby("mesorregiao").km2.sum()
mes = mes.fillna(0)
mes.loc["Santa Catarina"] = mes.sum(numeric_only=True)
mes.to_csv(TAB / "mapbiomas_crop_masks_by_mesoregion.csv")
L("   by mesoregion, 2012-2023 (MapBiomas Fire; FINN MODIS+VIIRS, 2019 map):")
for k, v in mes.iterrows():
    L(f"     {k}: {int(v.with_burned_crop)} of {int(v.municipalities)} municipalities with burned crop pixels; crops "
      f"{v.crop_area_2019_km2:.0f} km2; MapBiomas burned {v.mapbiomas_burned_km2:.1f} km2, on crops "
      f"{v.mapbiomas_crop_burned_km2:.2f} km2; FINN {v.finn_area_km2:.0f} km2, on crops {v.finn_area_on_crops_km2:.0f} km2")
L.save()
