"""Adjudication pages of Part C (protocol section 8). For each year, the cells of the check sample where interpreter A
(AI) and interpreter B (first author) differ at one or more points. The page shows the same frames as C_check_<year>.html,
the answers of A and B at every differing point, the code of A for the point and the note of A for the cell. The
adjudicator sets the final answer (0, 1, 9) and a reason for every differing point. Export: C_adjudication_<year>.csv
(year, k, point, answer_A, answer_B, final, reason). Points where A and B agree keep the common answer and are not shown.
Usage: python make_adjudication_pages.py CHECK_DIR A_DIR B_DIR OUT_DIR [REVIEW_CSV]
With REVIEW_CSV (year, k, point), only those points are shown, on review pages C_adjudication_review_<year>.html that
export C_adjudication_review_<year>.csv and keep their own browser storage.
v2 (14 Dec 2026): a reason whose value differs from the final answer is not accepted (the reason is cleared when the
answer changes, the whole-cell reason button skips such points, and such a point counts as open)."""
import csv, json, re, sys
from pathlib import Path
check, adir, bdir, out = map(Path, sys.argv[1:5]); out.mkdir(exist_ok=True)
REVIEW = None
if len(sys.argv) > 5:
    REVIEW = {(int(r["year"]), int(r["k"]), int(r["point"])) for r in csv.DictReader(open(sys.argv[5]))}
TAG = "adjudication_review" if REVIEW else "adjudication"
REASONS = [
    ["in1", 1, "inside a new dark or red-brown patch with a sharp edge (June-November)", "inside a new scar"],
    ["nothing", 0, "nothing new at the point (unchanged or gradual browning)", "nothing new"],
    ["edge", 0, "a patch passes beside the point; the ring centre stays outside it", "patch beside, centre outside"],
    ["may", 0, "the scar or bare patch was already there in May (before the season)", "already there in May"],
    ["field0", 0, "harvest, tillage or bare soil in a field, light or May-bare tone", "field: harvest, tillage, bare soil"],
    ["water", 0, "water or pond, nothing new", "water or pond"],
    ["cloud", 9, "cloud, shadow or haze over the point in the deciding frames", "cloud, shadow or haze"],
    ["field9", 9, "dark change only inside a field, without a black phase", "dark change only inside a field"],
    ["few", 9, "too few clear frames to judge the point", "too few clear frames"],
    ["other", None, "other (write the reason in the text box)", "other (write it)"],
]
summary = []
for y in (2020, 2021, 2022):
    if REVIEW is not None and not any(t[0] == y for t in REVIEW):
        continue
    s = (check / f"C_check_{y}.html").read_text(encoding="utf-8")
    m = re.search(r"const ITEMS = (\[.*?\]), YEAR = ", s, re.S)
    items = {t["k"]: t for t in json.loads(m.group(1))}
    style = s[s.find("<style>"):s.find("</style>") + len("</style>")]
    A = {(int(r["k"]), int(r["point"])): r for r in csv.DictReader(open(adir / f"C_labels_AI_{y}.csv"))}
    notes = {int(r["k"]): r["note"] for r in csv.DictReader(open(adir / f"C_notes_AI_{y}.csv"))}
    B = {(int(r["k"]), int(r["point"])): int(r["answer"]) for r in csv.DictReader(open(bdir / f"C_labels_{y}_B.csv"))}
    cells = []
    for k in sorted(items):
        d = []
        for p in range(1, 26):
            a, b = int(A[(k, p)]["answer"]), B[(k, p)]
            if a != b and (REVIEW is None or (y, k, p) in REVIEW):
                d.append(dict(p=p, a=a, b=b, conf=A[(k, p)]["conf"], code=A[(k, p)]["code"]))
        if d:
            t = items[k]
            cells.append(dict(k=k, f=t["f"], note=notes[k], d=d,
                              agree=[[p, B[(k, p)]] for p in range(1, 26) if int(A[(k, p)]["answer"]) == B[(k, p)]]))
    npts = sum(len(c["d"]) for c in cells)
    summary.append((y, len(cells), npts))
    body = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FINN SC {TAG.replace('_', ' ')} {y}</title>
{style}
<style>
table{{border-collapse:collapse;width:100%;margin:8px 0}}td,th{{border-bottom:1px solid var(--line);padding:5px 6px;text-align:left;vertical-align:middle}}
tr.sel{{background:#eef4fd}}tr.ok td:first-child{{border-left:4px solid #2e7d32}}tr.todo td:first-child{{border-left:4px solid #e65100}}
.ans{{display:inline-block;min-width:22px;text-align:center;border-radius:4px;padding:1px 5px;font-weight:600}}
.a0{{background:#e8f5e9}}.a1{{background:#ffebee;color:#b71c1c}}.a9{{background:#eceff1;color:#455a64}}
.fin button{{padding:4px 10px;margin-right:3px}}.fin button.on{{background:var(--accent);color:#fff;border-color:var(--accent)}}
select{{font:inherit;max-width:420px}}input.txt{{font:inherit;width:220px}}
circle.p.q{{stroke:#ff9800;stroke-width:.45;stroke-opacity:.9}}circle.p.qs{{stroke:#00e5ff;stroke-width:1.0;stroke-opacity:1}}.nomarks circle.p.q:not(.qs){{stroke:transparent}}.nomarks text.lb{{display:none}}
text.lb{{font-size:3.2px;fill:#fff;paint-order:stroke;stroke:#000;stroke-width:.6px;pointer-events:none}}
.note{{background:#fafafa;border:1px solid var(--line);border-radius:8px;padding:8px 10px;font-size:14px}}
.split{{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(500px,1fr);gap:14px;align-items:start}}
.side{{position:sticky;top:64px;max-height:calc(100vh - 76px);overflow:auto}}
.split .frames{{grid-template-columns:repeat(auto-fill,minmax(200px,1fr));margin-top:0}}.split .frames.big{{grid-template-columns:repeat(auto-fill,minmax(420px,1fr))}}
@media (max-width:1100px){{.split{{grid-template-columns:1fr}}.side{{position:static;max-height:none}}}}
select{{max-width:200px}}input.txt{{width:120px}}.fin{{white-space:nowrap}}td,th{{padding:4px 4px}}.fin button{{padding:3px 8px}}
</style></head><body>
<header><div class="row"><h1>FINN SC, {TAG.replace('_', ' ')} {y} ({len(cells)} cells, {npts} points)</h1><div class="bar"><i id="fill"></i></div>
<span id="count"></span><button class="main" id="exp">Export CSV</button>
<label class="hint"><input type="file" id="imp" accept=".csv"> import CSV</label></div></header>
<main><div class="card">
<div class="row"><span id="pos"></span><span class="hint" id="sum"></span><span style="flex:1"></span>
<button id="prev"><kbd>&larr;</kbd> previous cell</button><button id="next">next cell <kbd>&rarr;</kbd></button><button id="todo">next cell with open points</button></div>
<p class="hint">Only the points where A (AI) and B (you) differ are listed. Orange rings mark them on the frames, the cyan ring is the
selected point, and the number next to a ring is the point number. For every listed point set the final answer by the rule of the
check pages (1 new dark or red-brown patch with a sharp edge, June-November; 0 nothing new; 9 cannot be judged) and choose a reason.
Choosing a reason with a value in brackets also sets that value. Keys for the selected point: <kbd>0</kbd> <kbd>1</kbd> <kbd>9</kbd>,
<kbd>a</kbd> take A, <kbd>b</kbd> take B, <kbd>&uarr;</kbd> <kbd>&darr;</kbd> other point, <kbd>m</kbd> show only the selected ring. Decisions are kept in this browser; Export
writes every decided point, whatever the state of the cell.</p>
<div class="split"><div><div class="frames" id="wrap"></div></div><div class="side"><div class="note" id="note"></div>
<table><thead><tr><th>point</th><th>A</th><th>A code</th><th>B</th><th>final</th><th>reason</th></tr></thead><tbody id="tb"></tbody></table>
<div class="row"><span class="hint">Whole cell:</span><button id="allA">all open points = A</button><button id="allB">all open points = B</button>
<select id="allR"></select><button id="applyR">apply this reason to all decided points without a reason</button></div>
<div class="row" style="margin-top:6px"><button id="zoom"><kbd>z</kbd> larger frames</button><button id="marks"><kbd>m</kbd> only the selected ring</button><span class="hint">Grey captions: outside the season, reference only.</span></div>
<p id="msg"></p></div></div></div></main>
<script>
const CELLS = {json.dumps(cells)}, YEAR = {y}, KEY = "finn_sc_{TAG}_{y}", TAG = "{TAG}", G = 5, M = 200, C = 1000, RR = 20;
const REASONS = {json.dumps(REASONS)};
let S = {{}}; try {{ S = JSON.parse(localStorage.getItem(KEY) || "{{}}") || {{}}; }} catch (e) {{ S = {{}}; }}
let i = 0, sel = 0; const $ = id => document.getElementById(id);
function save(){{ try {{ localStorage.setItem(KEY, JSON.stringify(S)); }} catch (e) {{}} }}
function key(k, p){{ return k + "_" + p; }}
function rec(k, p){{ const q = key(k, p); if (!S[q]) S[q] = {{final: null, reason: "", text: ""}}; return S[q]; }}
function decided(k, p){{ const r = S[key(k, p)]; if (!(r && r.final !== null && r.reason)) return false;
  const R = REASONS.find(q => q[0] === r.reason); if (!R) return false; return R[1] === null ? !!r.text.trim() : R[1] === r.final; }}
function setFinal(k, p, v){{ const r = rec(k, p); r.final = v; const R = REASONS.find(q => q[0] === r.reason); if (R && R[1] !== null && R[1] !== v) r.reason = ""; }}
function openPts(c){{ return c.d.filter(x => !decided(c.k, x.p)).length; }}
function ndec(){{ return CELLS.reduce((n, c) => n + c.d.filter(x => decided(c.k, x.p)).length, 0); }}
const NP = CELLS.reduce((n, c) => n + c.d.length, 0);
function pos(j){{ const col = j % G, row = Math.floor(j / G), W = C + 2 * M, s = C / G; return [100 * (M + (col + .5) * s) / W, 100 * (M + (row + .5) * s) / W]; }}
function over(c){{ let h = ""; const r = 100 * 2.2 * RR / (C + 2 * M);
  c.d.forEach((x, n) => {{ const [cx, cy] = pos(x.p - 1);
    h += '<circle class="p q' + (n === sel ? ' qs' : '') + '" data-n="' + n + '" cx="' + cx.toFixed(3) + '" cy="' + cy.toFixed(3) + '" r="' + r.toFixed(3) + '"><title>point ' + x.p + '</title></circle>';
    h += '<text class="lb" x="' + (cx + r + .4).toFixed(3) + '" y="' + (cy - r).toFixed(3) + '">' + x.p + '</text>'; }});
  return '<svg viewBox="0 0 100 100" preserveAspectRatio="none">' + h + '</svg>'; }}
function lab(v){{ return '<span class="ans a' + v + '">' + v + '</span>'; }}
function reasonOpts(cur){{ return '<option value="">choose a reason</option>' + REASONS.map(r => '<option value="' + r[0] + '" title="' + r[2] + '"' + (r[0] === cur ? ' selected' : '') + '>' + (r[1] === null ? '' : '(' + r[1] + ') ') + r[3] + '</option>').join(""); }}
function table(){{ const c = CELLS[i];
  $("tb").innerHTML = c.d.map((x, n) => {{ const r = rec(c.k, x.p);
    return '<tr data-n="' + n + '" class="' + (n === sel ? 'sel ' : '') + (decided(c.k, x.p) ? 'ok' : 'todo') + '"><td>' + x.p + '</td><td>' + lab(x.a) + (x.conf ? ' <span class="hint">' + x.conf + '</span>' : '') + '</td><td class="hint">' + (x.code || '') + '</td><td>' + lab(x.b) + '</td>' +
      '<td class="fin">' + [0, 1, 9].map(v => '<button data-v="' + v + '" class="' + (r.final === v ? 'on' : '') + '">' + v + '</button>').join("") + '<button data-v="A">= A</button><button data-v="B">= B</button></td>' +
      '<td><select>' + reasonOpts(r.reason) + '</select> <input class="txt" placeholder="text (needed for other)" value="' + (r.text || '').replace(/"/g, '&quot;') + '"></td></tr>'; }}).join("");
  $("tb").querySelectorAll("tr").forEach(tr => {{ const n = +tr.dataset.n, x = c.d[n];
    tr.onclick = e => {{ if (sel !== n){{ sel = n; refresh(false); }} }};
    tr.querySelectorAll(".fin button").forEach(bt => bt.onclick = e => {{ e.stopPropagation(); sel = n;
      const v = bt.dataset.v; setFinal(c.k, x.p, v === "A" ? x.a : v === "B" ? x.b : +v); save(); refresh(false); }});
    const se = tr.querySelector("select"); se.onclick = e => {{ e.stopPropagation(); sel = n; }};
    se.onchange = () => {{ const r = rec(c.k, x.p); r.reason = se.value; const R = REASONS.find(q => q[0] === se.value); if (R && R[1] !== null) r.final = R[1]; save(); refresh(false); }};
    const tx = tr.querySelector("input"); tx.onclick = e => {{ e.stopPropagation(); sel = n; }};
    tx.oninput = () => {{ rec(c.k, x.p).text = tx.value; save(); counts(); }};
    tx.onchange = () => refresh(false); }}); }}
function counts(){{ const d = ndec(); $("count").textContent = d + " of " + NP + " points decided"; $("fill").style.width = (100 * d / NP) + "%";
  const c = CELLS[i]; $("sum").textContent = c.d.length + " points differ, " + openPts(c) + " open; " + c.agree.length + " points agree and keep the common answer"; }}
function refresh(frames){{ const c = CELLS[i];
  $("pos").textContent = "Cell " + c.k + " (" + (i + 1) + " of " + CELLS.length + ", " + c.f.length + " frames)";
  $("note").innerHTML = "<b>Note of A for this cell:</b> " + c.note.replace(/</g, "&lt;");
  if (frames) $("wrap").innerHTML = c.f.map(f => '<div class="fr' + (f.s ? '' : ' out') + '"><img alt="Sentinel-2, ' + f.d + '" src="data:image/jpeg;base64,' + f.i + '"><div class="ov"></div><div class="cap">' + f.d + (f.s ? '' : ' (reference)') + '</div></div>').join("");
  const o = over(c); document.querySelectorAll(".ov").forEach(d => d.innerHTML = o);
  document.querySelectorAll("circle.p").forEach(ci => ci.onclick = () => {{ sel = +ci.dataset.n; refresh(false); }});
  table(); counts(); }}
function go(j){{ i = (j + CELLS.length) % CELLS.length; sel = 0; refresh(true); window.scrollTo(0, 0); }}
$("prev").onclick = () => go(i - 1); $("next").onclick = () => go(i + 1);
$("todo").onclick = () => {{ for (let s = 1; s <= CELLS.length; s++){{ const j = (i + s) % CELLS.length; if (openPts(CELLS[j])){{ go(j); return; }} }} $("msg").textContent = "No open points left. Press Export CSV."; }};
$("zoom").onclick = () => $("wrap").classList.toggle("big"); $("marks").onclick = () => $("wrap").classList.toggle("nomarks");
$("allA").onclick = () => {{ const c = CELLS[i]; c.d.forEach(x => {{ const r = rec(c.k, x.p); if (r.final === null) setFinal(c.k, x.p, x.a); }}); save(); refresh(false); }};
$("allB").onclick = () => {{ const c = CELLS[i]; c.d.forEach(x => {{ const r = rec(c.k, x.p); if (r.final === null) setFinal(c.k, x.p, x.b); }}); save(); refresh(false); }};
$("allR").innerHTML = reasonOpts("");
$("applyR").onclick = () => {{ const v = $("allR").value; if (!v) return; const c = CELLS[i];
  const RV = REASONS.find(q => q[0] === v)[1]; let skip = 0;
  c.d.forEach(x => {{ const r = rec(c.k, x.p); if (r.final !== null && !r.reason){{ if (RV === null || RV === r.final) r.reason = v; else skip++; }} }}); save(); refresh(false);
  $("msg").textContent = skip ? skip + " points kept without a reason because their answer differs from the value of this reason." : ""; }};
function csvq(t){{ return /[",\\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; }}
$("exp").onclick = () => {{ const L = ["year,k,point,answer_A,answer_B,final,reason"]; let open = 0;
  CELLS.forEach(c => c.d.forEach(x => {{ if (!decided(c.k, x.p)){{ open++; return; }} const r = S[key(c.k, x.p)];
    const R = REASONS.find(q => q[0] === r.reason), txt = (R ? R[2] : r.reason) + (r.text.trim() ? "; " + r.text.trim() : "");
    L.push([YEAR, c.k, x.p, x.a, x.b, r.final, csvq(txt)].join(",")); }}));
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([L.join("\\n") + "\\n"], {{type: "text/csv"}}));
  a.download = "C_" + TAG + "_" + YEAR + ".csv"; document.body.appendChild(a); a.click(); a.remove();
  $("msg").textContent = open ? "Exported " + (L.length - 1) + " decided points; " + open + " points are still open and were left out." : "Exported all " + (L.length - 1) + " points."; }};
$("imp").onchange = e => {{ const f = e.target.files[0]; if (!f) return; f.text().then(t => {{ const rows = t.trim().split(/\\r?\\n/).slice(1); let n = 0;
  rows.forEach(line => {{ const m = line.match(/^(\\d+),(\\d+),(\\d+),(\\d),(\\d),(\\d),(.*)$/); if (!m || +m[1] !== YEAR) return;
    let txt = m[7]; if (txt.startsWith('"')) txt = txt.slice(1, -1).replace(/""/g, '"');
    const R = REASONS.find(q => txt === q[2] || txt.startsWith(q[2] + "; "));
    const r = rec(+m[2], +m[3]); r.final = +m[6]; r.reason = R ? R[0] : "other"; r.text = R ? txt.slice(R[2].length).replace(/^; /, "") : txt; n++; }});
  save(); refresh(true); $("msg").textContent = "Imported " + n + " decisions."; }}); }};
document.addEventListener("keydown", e => {{ if (["INPUT", "SELECT"].includes(e.target.tagName)) return; const c = CELLS[i], x = c.d[sel];
  if (["0", "1", "9"].includes(e.key)){{ setFinal(c.k, x.p, +e.key); save(); refresh(false); }}
  else if (e.key === "a" || e.key === "b"){{ setFinal(c.k, x.p, e.key === "a" ? x.a : x.b); save(); refresh(false); }}
  else if (e.key === "ArrowDown"){{ sel = Math.min(sel + 1, c.d.length - 1); refresh(false); e.preventDefault(); }}
  else if (e.key === "ArrowUp"){{ sel = Math.max(sel - 1, 0); refresh(false); e.preventDefault(); }}
  else if (e.key === "ArrowRight") go(i + 1); else if (e.key === "ArrowLeft") go(i - 1); else if (e.key === "z") $("zoom").click(); else if (e.key === "m") $("marks").click(); }});
refresh(true);
</script></body></html>"""
    (out / f"C_{TAG}_{y}.html").write_text(body, encoding="utf-8")
for y, n, p in summary:
    print(y, "cells with differences:", n, "differing points:", p)
