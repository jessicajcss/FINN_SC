"""Part C: final adjudication and adjudicated labels of the check sample (protocol Section 8).

Inputs (as received, never edited):
  C_adjudication_<year>.csv          export of the adjudication pages by the first author (14 Dec 2026, 12:40)
  C_adjudication_corrections.csv     4 points she re-decided in chat (14 Dec 2026, 12:45) because reason and answer differed
  C_adjudication_review_<year>.csv   9 points she re-decided on the review pages (14 Dec 2026, 13:02)
  C_labels_AI_<year>.csv, C_labels_<year>_B.csv, C_check_sample.csv
Precedence for a point: review > correction > first export. Points where A and B agree keep the common answer.
Outputs: C_adjudication.csv (all years), C_labels_<year>_adj.csv, agreement_after_adjudication.txt.
Usage: python merge_adjudication.py LAB_DIR OUT_DIR VALMATH_DIR   (LAB_DIR: working folder or partC_results/)
"""
import csv, sys, os
from collections import Counter
import numpy as np, pandas as pd

LAB, OUT, VM = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, VM)
import valmath as vm

YEARS = (2020, 2021, 2022)
REASON_VALUE = {
    "inside a new dark or red-brown patch with a sharp edge (June-November)": 1,
    "nothing new at the point (unchanged or gradual browning)": 0,
    "a patch passes beside the point; the ring centre stays outside it": 0,
    "the scar or bare patch was already there in May (before the season)": 0,
    "harvest, tillage or bare soil in a field, light or May-bare tone": 0,
    "water or pond, nothing new": 0,
    "cloud, shadow or haze over the point in the deciding frames": 9,
    "dark change only inside a field, without a black phase": 9,
    "too few clear frames to judge the point": 9,
}
SUBDIRS = ("", "labels", "inputs", "design", "adj_final", "adjB", "B", "check")


def _find(root, *parts):
    """Path of a named input in either layout: the working folder (adjB/, B/, check/, design/, adj_final/) or the
    repository folder notebooks/validation/partC_results (labels/, inputs/, design/). File names are unique."""
    name = parts[-1]
    hits = [os.path.join(root, s, name) for s in SUBDIRS if os.path.exists(os.path.join(root, s, name))]
    if len(hits) != 1:
        raise FileNotFoundError(f"{name}: found {len(hits)} copies under {root}")
    return hits[0]
p = lambda *a: _find(LAB, *a)
rd = lambda f: list(csv.DictReader(open(f, newline="", encoding="utf-8")))
key = lambda r: (int(r["year"]), int(r["k"]), int(r["point"]))

A, B = {}, {}
for y in YEARS:
    for r in rd(p(f"C_labels_AI_{y}.csv")): A[key(r)] = int(r["answer"])
    for r in rd(p("B", f"C_labels_{y}_B.csv")): B[key(r)] = int(r["answer"])
check = {(int(r["year"]), int(r["k"])) for r in rd(p("check", "C_check_sample.csv")) if r["in_check"] == "True"}
assert len(check) == 60 and {(y, k) for y, k, _ in B} == check and len(B) == 1500

diff = {t for t in B if A[t] != B[t]}
adj = {}
for y in YEARS:
    for r in rd(p("adjB", f"C_adjudication_{y}.csv")):
        t = key(r); assert t not in adj
        adj[t] = dict(final=int(r["final"]), reason=r["reason"], source="adjudication page export, 14 Dec 2026 12:40")
assert set(adj) == diff, "first export does not hold exactly the differing points"
n_corr = 0
for r in rd(p("adjB", "C_adjudication_corrections.csv")):
    t = key(r); assert t in adj and adj[t]["final"] == int(r["old_final"]) and adj[t]["reason"] == r["old_reason"]
    adj[t] = dict(final=int(r["new_final"]), reason=r["new_reason"], source="correction in chat, 14 Dec 2026 12:45"); n_corr += 1
n_rev = 0
for y in (2020, 2022):
    for r in rd(p("adjB", f"C_adjudication_review_{y}.csv")):
        t = key(r); assert t in adj and int(r["answer_A"]) == A[t] and int(r["answer_B"]) == B[t]
        adj[t] = dict(final=int(r["final"]), reason=r["reason"], source="review page, 14 Dec 2026 13:02"); n_rev += 1
assert n_corr == 4 and n_rev == 9
bad = [t for t, v in adj.items() if v["final"] not in (0, 1, 9) or REASON_VALUE.get(v["reason"]) != v["final"]]
assert not bad, f"reason and final still differ at {bad}"

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "C_adjudication.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["year", "k", "point", "answer_A", "answer_B", "final", "reason", "source"])
    for t in sorted(adj):
        w.writerow([*t, A[t], B[t], adj[t]["final"], adj[t]["reason"], adj[t]["source"]])
FIN = {}
for y in YEARS:
    with open(os.path.join(OUT, f"C_labels_{y}_adj.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["year", "k", "point", "answer", "answer_A", "answer_B", "origin"])
        for t in sorted(x for x in B if x[0] == y):
            v, o = (A[t], "A and B agree") if t not in diff else (adj[t]["final"], "adjudicated")
            FIN[t] = v; w.writerow([*t, v, A[t], B[t], o])
assert len(FIN) == 1500

# ---------- agreement (protocol Section 9, "Agreement") ----------
T = sorted(FIN)
df = pd.DataFrame([dict(year=t[0], k=t[1], point=t[2], A=A[t], B=B[t], F=FIN[t]) for t in T])
df["cell"] = df.year.astype(str) + "_" + df.k.astype(str)
L = []
def block(x, y, name, sub=df):
    a, b = sub[x].to_numpy(), sub[y].to_numpy()
    m = np.isin(a, [0, 1]) & np.isin(b, [0, 1])
    po, ka = vm.cohen_kappa(a[m], b[m])
    ct = pd.crosstab(pd.Series(a, name=x), pd.Series(b, name=y))
    fa = vm.cell_burned_fraction(sub, "cell", x).set_index("cell")["p"]
    fb = vm.cell_burned_fraction(sub, "cell", y).set_index("cell")["p"]
    both = fa.notna() & fb.notna()
    r = float(np.corrcoef(fa[both], fb[both])[0, 1]) if both.sum() > 2 else float("nan")
    return dict(name=name, n=len(a), n01=int(m.sum()), po=po, kappa=ka, ct=ct, ncell=int(both.sum()),
                mean_x=float(fa[both].mean()), mean_y=float(fb[both].mean()), mdiff=float((fb[both] - fa[both]).mean()), r=r)
out = []
for x, y, name in (("A", "F", "A vs adjudicated"), ("B", "F", "B vs adjudicated"), ("A", "B", "A vs B (before adjudication)")):
    for yr in (None, *YEARS):
        s = df if yr is None else df[df.year == yr]
        out.append((yr, block(x, y, name, s)))
src = Counter(v["source"] for v in adj.values())
eqA = sum(adj[t]["final"] == A[t] for t in adj); eqB = sum(adj[t]["final"] == B[t] for t in adj)
with open(os.path.join(OUT, "agreement_after_adjudication.txt"), "w", encoding="utf-8") as f:
    f.write("Part C, check sample (60 cells, 1,500 points): agreement after adjudication (protocol Sections 8-9)\n\n")
    f.write(f"Differing points adjudicated: {len(adj)} (by source: " + "; ".join(f"{k}: {v}" for k, v in sorted(src.items())) + ")\n")
    f.write(f"Final equal to A: {eqA}; equal to B: {eqB}; equal to neither: {len(adj) - eqA - eqB}\n")
    for yr in YEARS:
        s = [t for t in adj if t[0] == yr]
        f.write(f"  {yr}: {len(s)} points; = A {sum(adj[t]['final'] == A[t] for t in s)}; = B {sum(adj[t]['final'] == B[t] for t in s)}\n")
    f.write("Final answers of the adjudicated points: " + str(dict(sorted(Counter(v['final'] for v in adj.values()).items()))) + "\n")
    f.write("Reasons: " + "; ".join(f"{k} [{n}]" for k, n in Counter(v['reason'] for v in adj.values()).most_common()) + "\n\n")
    for yr, b in out:
        f.write(f"{b['name']}, {'all years' if yr is None else yr}: points {b['n']}; both 0/1 {b['n01']}; "
                f"agreement {100 * b['po']:.1f}%; kappa {b['kappa']:.3f}; cells with both fractions {b['ncell']}; "
                f"mean fraction {b['mean_x']:.4f} vs {b['mean_y']:.4f} (difference {b['mdiff']:+.4f}); r {b['r']:.3f}\n")
        if yr is None:
            f.write(b["ct"].to_string() + "\n\n")
print(open(os.path.join(OUT, "agreement_after_adjudication.txt")).read())
