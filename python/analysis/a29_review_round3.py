#!/usr/bin/env python3
"""a29_review_round3 - checks asked by the third round of adversarial reviews of the ES&T manuscript (18 Dec 2026).
Written after the results; no earlier table is changed.

  1. Detection-source switch, FINN v2.5 2012-2021: direction (sign) of the change between consecutive years within the
     MODIS series, within the MODIS+VIIRS series, and from a MODIS year to the next MODIS+VIIRS year (what a series
     spliced at the switch would show), for CO2, CO, PM2.5 and NOx.  -> detection_source_switch_signs.csv
  2. Table S17b: sums over the 2,268 matched FINN v1.5 originals of the CO2 and area of the nearest FINN v2.5 detection,
     as shares of the FINN v2.5 MODIS totals of 2020 (15 FINN v2.5 detections are the nearest of two originals and
     are counted twice in these sums; Table S17e gives the shares of distinct detections).
  3. Years with the mapped-area scenarios (S23) restricted to 2012-2023, without the 2024-2025 values of the near-real-time files: Spearman
     correlation with the annual CO2 of this inventory and year of the maximum.  -> appended to the log
  4. 2020 municipal CO2 with and without the flagged events (a28): Spearman correlation with five decimals.
Usage: python a29_review_round3.py            (repository paths)
       python a29_review_round3.py --flat DIR --out DIR   (all inputs in one folder; used for the cloud check)"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ap = argparse.ArgumentParser()
ap.add_argument("--flat", default=None)
ap.add_argument("--out", default=None)
args = ap.parse_args()
if args.flat:
    IN = Path(args.flat)
    TAB = Path(args.out); TAB.mkdir(parents=True, exist_ok=True)
    lines = []
    L = lambda *a: (print(" ".join(map(str, a))), lines.append(" ".join(map(str, a))))
    save_log = lambda: (TAB / "a29_review_round3.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
else:
    from _setup import TAB, Log
    IN = TAB
    L = Log("a29_review_round3"); save_log = L.save

S = pd.read_csv(IN / "series_state_all_products.csv")

# ---------------------------------------------------------------- 1. detection-source switch
V25 = S[(S.version == "v2.5") & S.year.between(2012, 2021)]
rows = []
for sp, lab in (("CO2", "CO2"), ("CO", "CO"), ("PM25", "PM2.5"), ("NOXasNO", "NOx")):
    W = V25.pivot(index="year", columns="sensor", values=sp)
    M, V = W["MODIS"], W["MODIS+VIIRS"]
    for t in range(2013, 2022):
        mm, vv, mv = M[t] / M[t - 1] - 1, V[t] / V[t - 1] - 1, V[t] / M[t - 1] - 1
        same = bool(np.sign(mm) == np.sign(vv))
        rows.append(dict(species=lab, year=t, change_modis_pct=100 * mm, change_modis_viirs_pct=100 * vv,
                         change_modis_to_modis_viirs_pct=100 * mv, same_direction_within_sources=same,
                         reversed_by_switch=bool(same and np.sign(mv) != np.sign(mm))))
SW = pd.DataFrame(rows)
SW.round(3).to_csv(TAB / "detection_source_switch_signs.csv", index=False)
g = SW.groupby("species", sort=False)
L("1. FINN v2.5 2012-2021, 9 pairs of consecutive years")
L("   same direction within MODIS and within MODIS+VIIRS:", g.same_direction_within_sources.sum().to_dict())
L("   direction reversed from a MODIS year to the next MODIS+VIIRS year:", g.reversed_by_switch.sum().to_dict())
co2 = SW[SW.species == "CO2"]
dec = co2[(co2.change_modis_pct < 0) & (co2.change_modis_viirs_pct < 0)]
L("   CO2: declines in both series %d; of them shown as increases across the switch %d (%s); still a decline: %s" % (
    len(dec), int((dec.change_modis_to_modis_viirs_pct > 0).sum()),
    ", ".join(str(y) for y in dec[dec.change_modis_to_modis_viirs_pct > 0].year),
    ", ".join("%d (%.2f%%)" % (r.year, r.change_modis_to_modis_viirs_pct) for r in dec[dec.change_modis_to_modis_viirs_pct < 0].itertuples())))
assert g.same_direction_within_sources.sum().tolist() == [9, 9, 9, 9]
assert g.reversed_by_switch.sum().tolist() == [5, 4, 4, 6]

# ---------------------------------------------------------------- 2. Table S17b sums
G = pd.read_csv(IN / "finn15_v25_2020_genveg_matched.csv")
tot = S[(S.version == "v2.5") & (S.year == 2020) & (S.sensor == "MODIS")].iloc[0]
FL = pd.read_csv(IN / "finn15_v25_2020_match_flow.csv").set_index("radius_km").loc[2.0]
L("2. Table S17b: n %d; FINN v2.5 CO2 of the matches %.0f t = %.2f%% of %.0f t; area %.1f km2 = %.2f%% of %.1f km2; "
  "distinct FINN v2.5 detections %d, so %d counted twice; shares of distinct detections (Table S17e) %.1f%% and %.1f%%" % (
      G.n.sum(), G.CO2_v25_t.sum(), 100 * G.CO2_v25_t.sum() / tot.CO2, tot.CO2, G.area_v25_km2.sum(),
      100 * G.area_v25_km2.sum() / tot.area_km2, tot.area_km2, FL.v25_hit_by_v15, G.n.sum() - FL.v25_hit_by_v15,
      FL.co2_v25_pct, FL.area_v25_pct))
assert int(G.n.sum()) == 2268 and int(FL.v25_hit_by_v15) == 2253

# ---------------------------------------------------------------- 3. mapped-area scenarios, 2012-2023
ES = pd.read_csv(IN / "emission_scenario_mapped_area_municipal.csv")
d = ES[ES.year.between(2012, 2023)]
for col, lab in (("CO2_mb_state_scale_t", "MapBiomas Fire"), ("CO2_mcd_state_scale_t", "MCD64A1")):
    L("3. %s scenario, 2012-2023 (%d years): Spearman with this inventory %.3f; maximum %d (scenario) and %d (inventory)" % (
        lab, len(d), spearmanr(d.CO2_finn_t, d[col])[0], d.loc[d[col].idxmax(), "year"], d.loc[d.CO2_finn_t.idxmax(), "year"]))

# ---------------------------------------------------------------- 4. municipal ranks with and without flagged events
MR = pd.read_csv(IN / "municipal_2020_screening_ranks.csv", index_col=0)
L("4. 2020 municipal CO2 with and without the flagged events: Spearman %.5f over %d municipalities" % (
    spearmanr(MR.CO2_kt, MR.CO2_kt_without_flagged)[0], len(MR)))
save_log()
