"""Screening aid (not a label): points whose NBR proxy drops by >= 0.15 below the median of the previous 3 usable frames
in a frame dated June-November (largest such drop per point; ! = drop >= 0.30) and stays down (<= baseline - 0.10) in the next usable frame (or is the last usable frame).
Usable = not no data and mean of R, G, B < 190. python cand.py YEAR K [K ...]"""
import sys, pandas as pd, numpy as np
S = pd.read_csv("series.csv"); y = int(sys.argv[1])
for k in map(int, sys.argv[2:]):
    s = S[(S.year == y) & (S.k == k)]; out = []
    for p, q in s.groupby("point"):
        q = q[(q.nodata == 0) & (q.bright < 190)].sort_values("frame")
        v, f, ins, d = q.nbrp.to_numpy(), q.frame.to_numpy(), q.in_season.to_numpy(), q.date.to_numpy()
        best = None
        for i in range(1, len(v)):
            if not ins[i]: continue
            base = np.median(v[max(0, i - 3):i])
            if base - v[i] >= 0.15 and (i == len(v) - 1 or base - v[i + 1] >= 0.10):
                if best is None or base - v[i] > best[0]:
                    best = (base - v[i], f"{'!' if base - v[i] >= 0.3 else ''}p{p}@f{f[i]}({d[i][5:]}) {base:.2f}->{v[i]:.2f}"
                            + ("" if i == len(v) - 1 else f"->{v[i+1]:.2f}") + ("" if i < len(v) - 1 else " last"))
        if best: out.append(best[1])
    nf = s.frame.nunique()
    print(f"{y} k{k} ({nf} frames): " + ("; ".join(out) if out else "no candidate"))
