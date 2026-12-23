"""Prints, for one cell and some points, the NBR proxy x100 per frame (. = no data, * = bright frame), and R,G of a frame.
python pts.py YEAR K P1 P2 ..."""
import sys, pandas as pd
y, k, ps = int(sys.argv[1]), int(sys.argv[2]), [int(a) for a in sys.argv[3:]]
S = pd.read_csv("series.csv"); s = S[(S.year == y) & (S.k == k)]
fr = s.drop_duplicates("frame")[["frame", "date", "in_season"]].sort_values("frame")
print("frame " + " ".join(f"{f:>4d}" for f in fr.frame))
print("date  " + " ".join(f"{d[5:7]}{d[8:]:>2}" for d in fr.date))
for p in ps:
    q = s[s.point == p].set_index("frame")
    cells = []
    for f in fr.frame:
        r = q.loc[f]
        cells.append("   ." if r.nodata else (f"{int(round(r.nbrp * 100)):>3d}" + ("*" if r.bright >= 190 else " ")))
    print(f"p{p:<4d} " + " ".join(cells))
