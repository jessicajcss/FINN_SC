"""Repeat pass (protocol section 7): writes the 25 labels of one cell to C_labels_AI_repeat.csv and refuses to overwrite a written cell.
python rec.py YEAR K "note of the cell" [P=ANSWER[CONF][@FRAME][:code] ...]; points not given are 0.
Example: python rec.py 2020 1 "scar SE, Sep" 23=1h@16 24=0l:edge 5=9h:haze"""
import csv, re, sys, datetime as dt
from pathlib import Path
y, k, note = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
lab = {j: dict(answer=0, conf="", emerge="", code="") for j in range(1, 26)}
for spec in sys.argv[4:]:
    m = re.fullmatch(r"(\d+)=([019])([hl]?)(?:@(\d+))?(?::([a-z,]+))?", spec)
    assert m, spec
    j = int(m.group(1)); assert 1 <= j <= 25
    lab[j] = dict(answer=int(m.group(2)), conf=m.group(3), emerge=m.group(4) or "", code=m.group(5) or "")
    if lab[j]["answer"] == 1: assert lab[j]["emerge"] and lab[j]["conf"], f"point {j}: a 1 needs confidence and frame"
    if lab[j]["answer"] == 9: assert lab[j]["conf"], f"point {j}: a 9 needs confidence"
L, Nf = Path("C_labels_AI_repeat.csv"), Path("C_notes_AI_repeat.csv")
if L.exists():
    done = {int(r["k"]) for r in csv.DictReader(open(L)) if int(r["year"]) == y}
    assert k not in done, f"{y} k={k} already written; change only under protocol section 6"
new = not L.exists()
with open(L, "a", newline="") as f:
    w = csv.writer(f)
    if new: w.writerow(["year", "k", "point", "answer", "conf", "emerge_frame", "code"])
    for j in range(1, 26):
        r = lab[j]; w.writerow([y, k, j, r["answer"], r["conf"], r["emerge"], r["code"]])
newn = not Nf.exists()
with open(Nf, "a", newline="") as f:
    w = csv.writer(f)
    if newn: w.writerow(["year", "k", "time", "n1", "n9", "note"])
    w.writerow([y, k, dt.datetime.now().strftime("%Y-%m-%d %H:%M"), sum(r["answer"] == 1 for r in lab.values()),
                sum(r["answer"] == 9 for r in lab.values()), note])
print(y, k, "written:", {j: r["answer"] for j, r in lab.items() if r["answer"]})
