"""Changes written labels of one cell under protocol section 6, with a reason, and logs every change.
python fix.py YEAR K "reason" P=ANSWER[CONF][@FRAME][:code] ..."""
import csv, re, sys, datetime as dt
from pathlib import Path
y, k, reason = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
L = Path(f"C_labels_AI_{y}.csv"); rows = list(csv.DictReader(open(L))); cols = list(rows[0].keys())
log = Path("C_label_changes_AI.csv"); new = not log.exists()
with open(log, "a", newline="") as f:
    w = csv.writer(f)
    if new: w.writerow(["time", "year", "k", "point", "old", "new", "reason"])
    for spec in sys.argv[4:]:
        m = re.fullmatch(r"(\d+)=([019])([hl]?)(?:@(\d+))?(?::([a-z,]+))?", spec); assert m, spec
        j = m.group(1)
        r = [r for r in rows if int(r["year"]) == y and int(r["k"]) == k and r["point"] == j]; assert len(r) == 1
        r = r[0]; old = f'{r["answer"]}{r["conf"]}@{r["emerge_frame"]}:{r["code"]}'
        r.update(answer=m.group(2), conf=m.group(3), emerge_frame=m.group(4) or "", code=m.group(5) or "")
        w.writerow([dt.datetime.now().strftime("%Y-%m-%d %H:%M"), y, k, j, old, spec, reason])
with open(L, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print("changed", sys.argv[4:])
