# Agreement between the two interpreters, adjudication summary and SI tables of Part A (13 Dec 2026).
# Inputs: labels/ (AI model, first author, adjudicated, final), ../FINN_SC_validation/A_labels_v3_key.csv,
# labels/A_labels_v3_to_fill_copy.csv (clear images per point). Outputs: outputs/agreement/*.csv and stdout.
import numpy as np, pandas as pd
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs" / "agreement"; OUT.mkdir(parents=True, exist_ok=True)
key = pd.read_csv(HERE / "inputs" / "A_labels_v3_key.csv")
rd = lambda f: pd.read_csv(HERE / "labels" / f)
C, J, A, FN = rd("A_labels_v3.csv"), rd("A_labels_v3_jess.csv"), rd("A_labels_v3_adjudicated.csv"), rd("A_labels_v3_final.csv")
FS = rd("A_labels_v3_final_S_zero_nine_blank.csv")
img = pd.read_csv(HERE / "inputs" / "A_labels_v3_to_fill.csv")[["point_id", "n_images"]]
d = (key.merge(C[["point_id", "answer"]].rename(columns={"answer": "ai"}), on="point_id", validate="1:1")
        .merge(J[["point_id", "answer"]].rename(columns={"answer": "jess"}), on="point_id", validate="1:1")
        .merge(FN[["point_id", "answer", "origin"]].rename(columns={"answer": "final"}), on="point_id", validate="1:1")
        .merge(FS[["point_id", "answer"]].rename(columns={"answer": "final_S"}), on="point_id", validate="1:1")
        .merge(img, on="point_id", validate="1:1"))
assert len(d) == 492 and d[["ai", "jess", "final", "final_S"]].isin([0, 1, 9]).all().all()
print("clear images per point: median", int(d.n_images.median()), "range", d.n_images.min(), "-", d.n_images.max(),
      "| points with < 2 clear images:", int((d.n_images < 2).sum()))
ct = pd.crosstab(d.ai, d.jess, margins=True); ct.to_csv(OUT / "crosstab_ai_jess.csv"); print(ct)
def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b); po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return po, (po - pe) / (1 - pe)
rng = np.random.default_rng(20261213); NB = 2000
rows = []
for name, g in [("all", d), ("FINN", d[d.source == "FINN"]), ("MapBiomas", d[d.source == "MapBiomas"])]:
    g = g[g.ai.isin([0, 1]) & g.jess.isin([0, 1])]
    po, k = kappa(g.ai, g.jess)
    bs = [kappa(*g[["ai", "jess"]].values[rng.integers(0, len(g), len(g))].T)[1] for _ in range(NB)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    rows.append(dict(subset=name, points_both_0_1=len(g), agreement=po, kappa=k, kappa_lo95=lo, kappa_hi95=hi,
                     ai_burned=int(g.ai.sum()), jess_burned=int(g.jess.sum())))
K = pd.DataFrame(rows); K.to_csv(OUT / "kappa.csv", index=False); print(K.round(3).to_string(index=False))
adj = d[d.origin == "adjudicated"]
T = pd.crosstab([adj.ai, adj.jess], adj.final, margins=True); T.to_csv(OUT / "adjudication.csv"); print(T)
print(pd.crosstab(d.origin, d.final, margins=True))
F = pd.crosstab([d.source, d.year], d.final); F.to_csv(OUT / "final_by_source_year.csv")
S = d[d.source == "FINN"].groupby(["lc", "year"]).agg(sampled=("point_id", "size"),
        labelled=("final", lambda s: int(s.isin([0, 1]).sum())), burned=("final", lambda s: int((s == 1).sum())),
        on_mb_burned=("mb_burned", "sum"), radius_min=("AREA", lambda a: np.sqrt(a.min() / np.pi)),
        radius_max=("AREA", lambda a: np.sqrt(a.max() / np.pi)))
S.to_csv(OUT / "finn_points_by_stratum.csv"); print(S.round(0))
M = d[d.source == "MapBiomas"].groupby("year").agg(sampled=("point_id", "size"),
        labelled=("final", lambda s: int(s.isin([0, 1]).sum())), new_scar=("final", lambda s: int((s == 1).sum())))
M.to_csv(OUT / "mapbiomas_points_by_year.csv"); print(M)
fb = d[(d.source == "FINN") & (d.final == 1)]
print("burned FINN points:", len(fb), "| on MapBiomas burned pixels:", int(fb.mb_burned.sum()))
print("FINN points on MapBiomas burned pixels:", int(d[d.source == "FINN"].mb_burned.sum()),
      "| their final labels:", d[(d.source == "FINN") & (d.mb_burned == 1)].final.value_counts().to_dict())
