#!/usr/bin/env python3
"""a30_species_ratio_2020 - why the FINN v1.5 / FINN v2.5 ratio of 2020 differs between CO2, CO and PM2.5
(22 Dec 2026).

The state totals of FINN v1.5 were 2.82 (CO2), 2.37 (CO) and 2.00 (PM2.5) times those of FINN v2.5 with MODIS
detections (results/tables/finn15_v25_species_ratios_2020.csv). This script repeats, for each species, the
decomposition that Table S17a of the Supporting Information gives for CO2:

    total v2.5 = total v1.5 x f(continuations) x f(detections) x f(area per detection) x f(emission per km2)

and then splits the last factor. Three of the four factors do not depend on the species (the records, detections and
areas are the same), so the species can differ only in the emission per unit area, that is, in the emission factors
applied to the biomass burned. The emission of each species per tonne of CO2 is a ratio of emission factors; it is
computed for each generic vegetation type and version, and the change of the state mean between the versions is split
into (a) the change of the vegetation type that holds the CO2 (types of v2.5 weighted by their CO2, with the within-
type ratios of v1.5) and (b) the change of the ratios within the types (remainder).

Inputs (read only): results/tables/finn15_v25_2020_records.csv (FINN v1.5 records of 2020 in Santa Catarina, classed
as original detections or next-day continuations by a11/a20) and the archived FINN v2.5 records (load_records).
Outputs: results/tables/finn15_v25_2020_species_decomposition.csv, finn15_v25_2020_species_by_vegetation.csv,
finn15_v25_2020_species_per_co2_split.csv and results/logs/a30_species_ratio_2020.txt.
Usage: python a30_species_ratio_2020.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd  # noqa: E402

from _setup import TAB, Log, load_records  # noqa: E402

L = Log("a30_species_ratio_2020")
SP = ["CO2", "CO", "PM25"]
NAMES = {1: "savanna and grassland", 2: "woody savanna and shrubland", 3: "tropical forest", 4: "temperate forest",
         5: "boreal forest", 6: "temperate evergreen forest", 9: "cropland"}

v15 = pd.read_csv(TAB / "finn15_v25_2020_records.csv")
rec = load_records()
v25 = rec[(rec.year == 2020) & (rec.sensor == "MODIS") & (rec.version == "v2.5")]
v25v = rec[(rec.year == 2020) & (rec.sensor == "MODIS+VIIRS") & (rec.version == "v2.5")]
o15 = v15[v15.role == "original"]
n15, n25 = len(o15), v25.groupby(["DAY", "FIREID"]).ngroups
a15, a25 = o15.AREA.sum() / 1e6, v25.AREA.sum() / 1e6
assert (len(v15), n15, n25) == (4609, 2716, 2689), (len(v15), n15, n25)
L(f"FINN v1.5: {len(v15)} records, {n15} original detections, {a15:.1f} km2 | FINN v2.5 MODIS: {len(v25)} records, "
  f"{n25} detections, {a25:.1f} km2")

# ---------------------------------------------------------------- 1. decomposition by species
rows = []
for s in SP:
    t_all, t_or, t25, t25v = v15[s].sum(), o15[s].sum(), v25[s].sum(), v25v[s].sum()
    f_cont, f_det = t_or / t_all, n25 / n15
    f_area = (a25 / n25) / (a15 / n15)
    f_int = (t25 / a25) / (t_or / a15)
    assert abs(t_all * f_cont * f_det * f_area * f_int - t25) < 1e-9 * t25
    rows.append(dict(species=s, finn15_all_records_t=t_all, finn15_original_detections_t=t_or, finn25_modis_t=t25,
                     finn25_modis_viirs_t=t25v, ratio_finn15_to_finn25_modis=t_all / t25,
                     ratio_finn15_to_finn25_modis_viirs=t_all / t25v, f_continuations=f_cont, f_detections=f_det,
                     f_area_per_detection=f_area, f_emission_per_km2=f_int, finn15_t_per_km2=t_or / a15,
                     finn25_t_per_km2=t25 / a25))
dec = pd.DataFrame(rows)
dec.to_csv(TAB / "finn15_v25_2020_species_decomposition.csv", index=False)
for r in rows:
    L(f"{r['species']:5s} v1.5/v2.5 MODIS {r['ratio_finn15_to_finn25_modis']:.3f} (MODIS+VIIRS "
      f"{r['ratio_finn15_to_finn25_modis_viirs']:.3f}) | continuations x{r['f_continuations']:.4f} | detections "
      f"x{r['f_detections']:.4f} | area per detection x{r['f_area_per_detection']:.4f} | emission per km2 "
      f"x{r['f_emission_per_km2']:.4f} ({r['finn15_t_per_km2']:.2f} -> {r['finn25_t_per_km2']:.2f} t km-2)")
d = dec.set_index("species")
assert ("%.2f %.2f %.2f" % tuple(d.ratio_finn15_to_finn25_modis)) == "2.82 2.37 2.00"
assert d.f_continuations.round(3).nunique() == 1 and d.f_detections.nunique() == 1 and d.f_area_per_detection.nunique() == 1
L("the first three factors are the same for the three species (to three decimals for the continuations)")


# ---------------------------------------------------------------- 2. species per tonne of CO2, by vegetation type
def by_type(df, version):
    g = df.groupby("GENVEG").agg(records=("CO2", "size"), area_km2=("AREA", lambda x: x.sum() / 1e6),
                                 CO2_t=("CO2", "sum"), CO_t=("CO", "sum"), PM25_t=("PM25", "sum"))
    g["area_share_pct"] = 100 * g.area_km2 / g.area_km2.sum()
    g["CO2_share_pct"] = 100 * g.CO2_t / g.CO2_t.sum()
    g["CO2_t_per_km2"] = g.CO2_t / g.area_km2
    g["CO_kg_per_t_CO2"] = 1e3 * g.CO_t / g.CO2_t
    g["PM25_kg_per_t_CO2"] = 1e3 * g.PM25_t / g.CO2_t
    g.insert(0, "version", version)
    g.insert(1, "generic_vegetation_type", [NAMES.get(i, str(i)) for i in g.index])
    return g.reset_index()


bt = pd.concat([by_type(o15, "FINN v1.5, original detections"), by_type(v25, "FINN v2.5, MODIS")], ignore_index=True)
bt.to_csv(TAB / "finn15_v25_2020_species_by_vegetation.csv", index=False)
for _, r in bt.iterrows():
    L(f"{r.version:32s} {r.generic_vegetation_type:28s} area {r.area_share_pct:5.1f}% | CO2 {r.CO2_share_pct:5.1f}% | "
      f"CO2 {r.CO2_t_per_km2:7.0f} t km-2 | CO {r.CO_kg_per_t_CO2:5.1f} and PM2.5 {r.PM25_kg_per_t_CO2:5.2f} kg per t CO2")

# ---------------------------------------------------------------- 3. split of the change in species per tonne of CO2
A = bt[bt.version.str.startswith("FINN v1.5")].set_index("GENVEG")
B = bt[bt.version.str.startswith("FINN v2.5")].set_index("GENVEG")
idx = sorted(set(A.index) | set(B.index))
wA = (A.CO2_share_pct.reindex(idx).fillna(0) / 100)
wB = (B.CO2_share_pct.reindex(idx).fillna(0) / 100)
out = []
for s, col in (("CO", "CO_kg_per_t_CO2"), ("PM25", "PM25_kg_per_t_CO2")):
    rA, rB = A[col].reindex(idx), B[col].reindex(idx)
    mA, mB = float((wA * rA.fillna(0)).sum()), float((wB * rB.fillna(0)).sum())
    assert rA.reindex(wB[wB > 0].index).notna().all(), "a type of v2.5 has no v1.5 records"
    m_mix = float((wB * rA.fillna(0)).sum())                 # v2.5 CO2 shares with the within-type ratios of v1.5
    assert abs(mA - 1e3 * o15[s].sum() / o15.CO2.sum()) < 1e-9 and abs(mB - 1e3 * v25[s].sum() / v25.CO2.sum()) < 1e-9
    out.append(dict(species=s, kg_per_t_CO2_finn15=mA, kg_per_t_CO2_finn25_modis=mB, ratio_finn25_to_finn15=mB / mA,
                    kg_per_t_CO2_finn25_types_with_finn15_ratios=m_mix,
                    share_from_vegetation_type_pct=100 * (m_mix - mA) / (mB - mA),
                    share_from_ratios_within_types_pct=100 * (mB - m_mix) / (mB - mA),
                    temperate_over_tropical_forest_finn25=float(rB[4] / rB[3]),
                    temperate_forest_finn25_kg_per_t_CO2=float(rB[4]), tropical_forest_finn15_kg_per_t_CO2=float(rA[3])))
    L(f"{s}: {mA:.2f} (v1.5) -> {mB:.2f} (v2.5 MODIS) kg per t CO2, x{mB / mA:.3f}; with the v2.5 types and the v1.5 "
      f"ratios {m_mix:.2f}; vegetation type {100 * (m_mix - mA) / (mB - mA):.1f}% of the change, ratios within types "
      f"{100 * (mB - m_mix) / (mB - mA):.1f}%")
sp = pd.DataFrame(out)
sp.to_csv(TAB / "finn15_v25_2020_species_per_co2_split.csv", index=False)
# the species ratios of the two versions follow from the CO2 ratio and the change in species per tonne of CO2 (the
# continuations hold almost the same share of each species, 27.0%, so their factor cancels to the fourth decimal)
for s in ("CO", "PM25"):
    k = float(sp.set_index("species").ratio_finn25_to_finn15[s])
    c = d.f_continuations["CO2"] / d.f_continuations[s]
    assert abs(d.ratio_finn15_to_finn25_modis["CO2"] * c / k - d.ratio_finn15_to_finn25_modis[s]) < 1e-9
    L(f"check: {d.ratio_finn15_to_finn25_modis['CO2']:.3f} / {k:.3f} x {c:.5f} = "
      f"{d.ratio_finn15_to_finn25_modis[s]:.3f} ({s})")
L(f"CO2 share of tropical forest in v1.5: {100 * wA[3]:.1f}% | of temperate forest in v2.5 MODIS: {100 * wB[4]:.1f}%")
L.save()
