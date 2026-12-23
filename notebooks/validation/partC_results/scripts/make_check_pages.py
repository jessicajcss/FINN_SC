"""Check sample of Part C (13 Dec 2026): per year a random permutation of the running numbers k (seed 20261214), the
first M_CHECK cells form the sample the first author labels blind. Writes C_check_sample.csv and C_check_<year>.html
(the same page as C_labelling_<year>.html with only those cells, own browser storage, export C_labels_<year>_B.csv)."""
import json, re, sys
from pathlib import Path
import numpy as np
SEED, M_CHECK = 20261214, 20
src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(exist_ok=True)
rows = []
for y in (2020, 2021, 2022):
    s = (src / f"C_labelling_{y}.html").read_text(encoding="utf-8")
    m = re.search(r"const ITEMS = (\[.*?\]), YEAR = ", s, re.S)
    items = json.loads(m.group(1)); ks = [t["k"] for t in items]
    assert ks == list(range(1, len(ks) + 1))
    perm = np.random.default_rng(SEED + y).permutation(ks)
    rows += [dict(year=y, order=i + 1, k=int(k), in_check=i < M_CHECK) for i, k in enumerate(perm)]
    keep = sorted(int(k) for k in perm[:M_CHECK])
    sub = [t for t in items if t["k"] in keep]
    page = s[:m.start(1)] + json.dumps(sub) + s[m.end(1):]
    for a, b in ((f'KEY = "finn_sc_cells_{y}_{len(items)}"', f'KEY = "finn_sc_check_{y}_{M_CHECK}"'),
                 ('a.download = "C_labels_" + YEAR + ".csv"', 'a.download = "C_labels_" + YEAR + "_B.csv"'),
                 ('"Exported C_labels_" + YEAR + ".csv."', '"Exported C_labels_" + YEAR + "_B.csv."'),
                 (f"<title>FINN SC cells {y}</title>", f"<title>FINN SC check {y}</title>"),
                 (f"<h1>FINN SC, Sentinel-2 cells {y}</h1>", f"<h1>FINN SC, check sample {y} ({M_CHECK} cells)</h1>"),
                 ('$("pos").textContent = "Cell " + t.k + " of " + N + " (" + t.f.length + " frames)";',
                  '$("pos").textContent = "Cell " + t.k + " (" + (i + 1) + " of " + N + ", " + t.f.length + " frames)";')):
        assert page.count(a) == 1, a
        page = page.replace(a, b)
    (out / f"C_check_{y}.html").write_text(page, encoding="utf-8")
    print(y, "check cells (k):", keep)
import csv
with open(out / "C_check_sample.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["year", "order", "k", "in_check"]); w.writeheader(); w.writerows(rows)
