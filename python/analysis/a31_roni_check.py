#!/usr/bin/env python3
"""a31 - the ENSO association of a06 with the Relative Oceanic Niño Index (RONI) in place of the ONI (check of 23 Dec 2026).

Question of the first author: the study uses the traditional Oceanic Niño Index (ONI); NOAA has used the relative index
(RONI) for the official monitoring of ENSO since 1 February 2026. Does the association between the fire-season ENSO
index and the annual fire responses change with the RONI?

Input: data/external/oni_roni_cpc_seasons_2012_2025.csv, the values of JAS, ASO and SON of 2012 to 2025 in the NOAA CPC
files oni.ascii.txt and RONI.ascii.txt (both computed with ERSST v6 and last modified on 3 Dec 2026; read on 23 Dec 2026).
The responses and the other predictors are those of a06 (same code). For each response: Spearman rho with the mean
RONI of the three seasons in levels and in first differences, without the El Niño years 2015 and 2023, the range of rho
when one year at a time is left out, and the Holm-adjusted p that the RONI would have in place of the ONI among the five
predictors of a06. The first block checks that the ONI of the climate file of a06 is the mean of the three seasons of
oni.ascii.txt.
Outputs: results/tables/climate_correlations_roni.csv; results/logs/a31_roni_check.txt
Usage: python a31_roni_check.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from _setup import CFG, TAB, ROOT, Log, load_records, screened_events, path  # noqa: E402
from finn_sc.stats import holm  # noqa: E402

L = Log("a31_roni_check")
y0, y1 = CFG["analysis"]["series_years"]
S = pd.read_csv(ROOT / "data/external/oni_roni_cpc_seasons_2012_2025.csv")
M = S.groupby("year")[["ONI", "RONI"]].mean().loc[y0:y1]
X = pd.read_csv(path("climate")).set_index("year").loc[y0:y1]
dif = (M.ONI - X.ONI_fs).abs()
L("ONI of the climate file of a06 against the mean of JAS, ASO and SON of oni.ascii.txt: largest difference %.4f" % dif.max())
L("fire-season means (ONI_fs: climate file; ONI and RONI: NOAA files):")
L(pd.concat([X.ONI_fs, M], axis=1).round(3).to_string())
L("RONI minus ONI: mean %.2f, from %.2f (%d) to %.2f (%d)" % ((M.RONI - M.ONI).mean(), (M.RONI - M.ONI).max(), (M.RONI - M.ONI).idxmax(),
                                                            (M.RONI - M.ONI).min(), (M.RONI - M.ONI).idxmin()))
L("seasons at or above +0.5: ONI %s | RONI %s" % (list(M.index[M.ONI.round(2) >= 0.5]), list(M.index[M.RONI.round(2) >= 0.5])))
L("seasons at or below -0.5: ONI %s | RONI %s" % (list(M.index[M.ONI.round(2) <= -0.5]), list(M.index[M.RONI.round(2) <= -0.5])))

rec = load_records("MV")
E = screened_events()
E = E[(E.sensor == "MODIS+VIIRS") & (~E.flag)]
mb = pd.read_csv(path("mapbiomas_fire"))
Y = pd.DataFrame({"eventos": E.groupby("year").size(),
                  "area_FINN": rec.groupby("year").AREA.sum() / 1e6,
                  "CO2": rec.groupby("year").CO2.sum(),
                  "area_MapBiomas": mb.groupby("year").burned_km2.sum()}).loc[y0:y1]
C6 = pd.read_csv(TAB / "climate_correlations.csv")
rows = []
for yv in Y.columns:
    for name, x in (("ONI_fs", X.ONI_fs), ("RONI_fs", M.RONI)):
        dd = pd.concat([Y[yv], x], axis=1).dropna()
        r, p = stats.spearmanr(dd.iloc[:, 0], dd.iloc[:, 1])
        fd = dd.diff().dropna()
        r1, p1 = stats.spearmanr(fd.iloc[:, 0], fd.iloc[:, 1])
        d2 = dd.drop(index=[2015, 2023], errors="ignore")
        r2, p2 = stats.spearmanr(d2.iloc[:, 0], d2.iloc[:, 1])
        loo = [stats.spearmanr(dd.drop(index=k).iloc[:, 0], dd.drop(index=k).iloc[:, 1])[0] for k in dd.index]
        others = C6[(C6.resposta == yv) & (C6.preditor != "ONI_fs")].p.tolist()
        rows.append(dict(resposta=yv, preditor=name, n=len(dd), rho=r, p=p, rho_dif=r1, p_dif=p1,
                         n_sem_2015_2023=len(d2), rho_sem_2015_2023=r2, p_sem_2015_2023=p2,
                         rho_loo_min=min(loo), rho_loo_max=max(loo), p_holm_5=holm(others + [p])[-1]))
C = pd.DataFrame(rows)
C.to_csv(TAB / "climate_correlations_roni.csv", index=False)
L(C.round(4).to_string(index=False))
chk = C[C.preditor == "ONI_fs"].merge(C6[C6.preditor == "ONI_fs"], on="resposta", suffixes=("", "_a06"))
L("ONI rows against a06: largest difference of rho %.2e, of the Holm-adjusted p %.2e" % ((chk.rho - chk.rho_a06).abs().max(), (chk.p_holm_5 - chk.p_holm).abs().max()))
L("Spearman rho between the ONI and the RONI of the fire season: %.3f" % stats.spearmanr(X.ONI_fs, M.RONI)[0])
L.save()
