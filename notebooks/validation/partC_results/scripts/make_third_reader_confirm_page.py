"""Confirmation page for the third reader (section-14 entry of 17 Dec 2026): the points where the reader's own comment
may not fit the answer. Built from C_third_reader.html (same frames, same guide) and the reader's own C_third_reader.csv.
The page shows the reader's earlier answer, confidence and comment for each point, and nothing of interpreters A or B.
Export: C_third_reader_confirm.csv (item, point, answer_before, answer, conf, comment).
Usage: python make_third_reader_confirm_page.py C_third_reader.html C_third_reader.csv OUT.html ITEM:POINT [ITEM:POINT ...]"""
import csv, json, re, sys

page, answers, out = sys.argv[1], sys.argv[2], sys.argv[3]
want = [tuple(int(x) for x in a.split(":")) for a in sys.argv[4:]]
s = open(page, encoding="utf-8").read()
css = re.search(r"<style>(.*?)</style>", s, re.S).group(1)
guide = s[s.index('<div id="guide" class="card">'):s.index('<div id="label" class="card">')].rstrip()
guide = re.sub(r'<p class="start">.*?</p>', "", guide, flags=re.S)
cells = json.loads(re.search(r"const CELLS = (\[.*?\]), KEY = ", s, re.S).group(1))
prev = {(int(r["item"]), int(r["point"])): r for r in csv.DictReader(open(answers, newline="", encoding="utf-8"))}
keep = []
for c in cells:
    pts = sorted(p for (i, p) in want if i == c["n"])
    if pts:
        keep.append(dict(n=c["n"], f=c["f"], p=pts,
                         prev={str(p): dict(a=int(prev[(c["n"], p)]["answer"]), c=prev[(c["n"], p)]["conf"],
                                            t=prev[(c["n"], p)]["comment"]) for p in pts}))
assert sum(len(c["p"]) for c in keep) == len(want), "every ITEM:POINT must exist in the page and in the CSV"

TOP = """<h1>Confirmação de quatro pontos <span class="sep">|</span> <span class="en">Confirmation of four points</span></h1>
<div class="bi"><p class="pt" lang="pt-BR">Obrigada pela leitura. Em quatro pontos, o seu comentário parece não combinar com a resposta que você deu.
Olhe estes pontos de novo, com as mesmas imagens, e escolha a resposta pela regra do guia. Você pode manter a resposta anterior ou mudá-la.
Escolha a resposta em todos os quatro, mesmo quando for a mesma de antes, e escreva um comentário curto. Depois clique em
<b>Exportar CSV</b> e mande o arquivo <code>C_third_reader_confirm.csv</code> para a primeira autora.</p>
<p class="en" lang="en">Thank you for your reading. At four points your comment may not fit the answer you gave. Look at these points again, with the
same images, and choose the answer by the rule of the guide. You may keep the earlier answer or change it. Choose an answer at all four points,
even when it is the same as before, and write a short comment. Then click <b>Export CSV</b> and send the file
<code>C_third_reader_confirm.csv</code> to the first author.</p></div>
<div class="bi"><blockquote class="pt" lang="pt-BR"><b>(a)</b> O ponto é julgado no centro do anel. Uma mancha que toca o anel, mas não o centro, dá 0.
<b>Regra:</b> 1 se, numa imagem de 1º de junho a 30 de novembro, o ponto está dentro de uma mancha escura ou marrom-avermelhada de borda nítida que não
estava no ponto numa imagem limpa anterior; 0 se nada de novo aparece no ponto na estação; 9 se o ponto não pode ser julgado.</blockquote>
<blockquote class="en" lang="en"><b>(a)</b> The point is judged at the center of its ring. A patch that touches the ring but not its center gives 0.
<b>Rule:</b> 1 if, in a frame dated 1 June to 30 November, the point lies inside a dark or red-brown patch with a sharp edge that was absent at the point
in an earlier clear frame; 0 if nothing new appears at the point in the season; 9 if the point cannot be judged.</blockquote></div>"""

TEMPLATE = r"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FINN SC confirmação do terceiro leitor</title><style>%%CSS%%
.prev{font-size:13px;color:#5f6368}.prev b{color:#1d1d1f}#label{display:block}</style></head><body>
<header class="top"><div class="row"><h1>FINN SC, confirmação <span class="sep">|</span> confirmation</h1>
<button id="vl" class="on">Pontos | Points</button><button id="vg">Guia | Guide</button>
<span id="count" class="hint"></span><button class="main" id="exp">Exportar CSV | Export CSV</button></div></header>
<main>
<div id="label" class="card">%%TOP%%
<div class="row" style="margin-top:10px"><b id="pos"></b><span style="flex:1"></span>
<button id="prev"><kbd>&larr;</kbd> anterior | previous</button><button id="next">próxima | next <kbd>&rarr;</kbd></button></div>
<div class="split" style="margin-top:8px"><div><div class="frames" id="wrap"></div></div>
<div class="side"><table><thead><tr><th>ponto<br><span class="hint">point</span></th><th>antes<br><span class="hint">before</span></th>
<th>resposta<br><span class="hint">answer</span></th><th>confiança<br><span class="hint">confidence</span></th></tr></thead><tbody id="tb"></tbody></table>
<div class="row" style="margin-top:8px"><button id="zoom"><kbd>z</kbd> imagens maiores | larger</button><button id="marks"><kbd>m</kbd> só o selecionado | only selected</button></div>
<p id="msg"></p></div></div></div>
<div id="guide" class="card" style="display:none">%%GUIDE%%</div>
</main>
<script>
const CELLS = %%CELLS%%, KEY = "finn_sc_third_reader_confirm_v1", G = 5, M = 200, C = 1000;
let S = {}; try { S = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { S = {}; }
let i = 0, sel = 0; const $ = id => document.getElementById(id);
function save(){ try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
function key(n, p){ return n + "_" + p; }
function rec(n, p){ const q = key(n, p); if (!S[q]) S[q] = {a: null, c: "", t: ""}; return S[q]; }
function done(n, p){ const r = S[key(n, p)]; return !!r && r.a !== null && (r.t || "").trim() !== ""; }
const NP = CELLS.reduce((s, c) => s + c.p.length, 0);
function ndone(){ return CELLS.reduce((s, c) => s + c.p.filter(p => done(c.n, p)).length, 0); }
function esc(t){ return (t || "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;"); }
function pos(j){ const col = j % G, row = Math.floor(j / G), W = C + 2 * M, s = C / G; return [100 * (M + (col + .5) * s) / W, 100 * (M + (row + .5) * s) / W]; }
function over(c){ let h = ""; const r = 100 * 2.4 * 20 / (C + 2 * M);
  c.p.forEach((p, n) => { const [cx, cy] = pos(p - 1);
    h += '<circle class="q' + (n === sel ? ' qs' : '') + '" data-n="' + n + '" cx="' + cx.toFixed(3) + '" cy="' + cy.toFixed(3) + '" r="' + r.toFixed(3) + '"><title>' + p + '</title></circle>';
    h += '<text class="lb" x="' + (cx + r + .4).toFixed(3) + '" y="' + (cy - r).toFixed(3) + '">' + p + '</text>'; });
  return '<svg viewBox="0 0 100 100" preserveAspectRatio="none">' + h + '</svg>'; }
function table(){ const c = CELLS[i];
  $("tb").innerHTML = c.p.map((p, n) => { const r = rec(c.n, p), q = c.prev[p];
    return '<tr data-n="' + n + '" class="' + (n === sel ? 'sel ' : '') + (done(c.n, p) ? 'ok' : 'todo') + '"><td><b>' + p + '</b></td>' +
      '<td class="prev">resposta | answer <b>' + q.a + '</b>, confiança | confidence ' + (q.c || '-') + '<br>&ldquo;' + esc(q.t) + '&rdquo;</td>' +
      '<td class="ans">' + [1, 0, 9].map(v => '<button data-v="' + v + '" class="' + (r.a === v ? 'on' : '') + '">' + v + '</button>').join("") + '</td>' +
      '<td class="cf">' + [["h", "alta | high"], ["l", "baixa | low"]].map(x => '<button data-c="' + x[0] + '" title="' + x[1] + '" class="' + (r.c === x[0] ? 'on' : '') + '">' + x[0] + '</button>').join("") + '</td></tr>' +
      '<tr data-n="' + n + '"><td></td><td colspan="3"><input class="txt" placeholder="comentário (obrigatório) | comment (required)" value="' + esc(r.t) + '"></td></tr>'; }).join("");
  $("tb").querySelectorAll("tr").forEach(tr => { const n = +tr.dataset.n, p = c.p[n];
    tr.onclick = () => { if (sel !== n){ sel = n; refresh(false); } };
    tr.querySelectorAll(".ans button").forEach(b => b.onclick = e => { e.stopPropagation(); sel = n; rec(c.n, p).a = +b.dataset.v; save(); refresh(false); });
    tr.querySelectorAll(".cf button").forEach(b => b.onclick = e => { e.stopPropagation(); sel = n; const r = rec(c.n, p); r.c = r.c === b.dataset.c ? "" : b.dataset.c; save(); refresh(false); });
    const tx = tr.querySelector("input"); if (tx){ tx.onclick = e => { e.stopPropagation(); sel = n; }; tx.oninput = () => { rec(c.n, p).t = tx.value; save(); counts(); }; } }); }
function counts(){ $("count").textContent = ndone() + " / " + NP; }
function refresh(frames){ const c = CELLS[i];
  $("pos").textContent = "Célula | Cell " + c.n + " (" + (i + 1) + " / " + CELLS.length + "), " + c.f.length + " imagens | frames";
  if (frames) $("wrap").innerHTML = c.f.map(f => '<div class="fr' + (f.s ? '' : ' out') + '"><div class="im"><img alt="Sentinel-2 ' + f.d + '" src="data:image/jpeg;base64,' + f.i + '"><div class="ov"></div></div><div class="cap">' + f.d + (f.s ? '' : ' (referência | reference)') + '</div></div>').join("");
  const o = over(c); document.querySelectorAll(".ov").forEach(d => d.innerHTML = o);
  document.querySelectorAll("circle.q").forEach(ci => ci.onclick = () => { sel = +ci.dataset.n; refresh(false); });
  table(); counts(); }
function go(j){ i = (j + CELLS.length) % CELLS.length; sel = 0; refresh(true); window.scrollTo(0, 0); }
function view(v){ $("guide").style.display = v === "g" ? "" : "none"; $("label").style.display = v === "l" ? "block" : "none";
  $("vg").classList.toggle("on", v === "g"); $("vl").classList.toggle("on", v === "l"); window.scrollTo(0, 0); }
$("vg").onclick = () => view("g"); $("vl").onclick = () => view("l");
$("prev").onclick = () => go(i - 1); $("next").onclick = () => go(i + 1);
$("zoom").onclick = () => $("wrap").classList.toggle("big"); $("marks").onclick = () => $("wrap").classList.toggle("nomarks");
function csvq(t){ return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; }
$("exp").onclick = () => { const L = ["item,point,answer_before,answer,conf,comment"]; let open = 0;
  CELLS.forEach(c => c.p.forEach(p => { if (!done(c.n, p)){ open++; return; } const r = S[key(c.n, p)];
    L.push([c.n, p, c.prev[p].a, r.a, r.c, csvq((r.t || "").trim())].join(",")); }));
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([L.join("\n") + "\n"], {type: "text/csv"}));
  a.download = "C_third_reader_confirm.csv"; document.body.appendChild(a); a.click(); a.remove();
  $("msg").textContent = open ? (L.length - 1) + " pontos exportados; faltam " + open + " (resposta e comentário). | " + (L.length - 1) + " points exported; " + open + " still need an answer and a comment."
                              : "Os " + (L.length - 1) + " pontos foram exportados. | All " + (L.length - 1) + " points exported."; };
document.addEventListener("keydown", e => { if ($("label").style.display === "none" || ["INPUT", "TEXTAREA"].includes(e.target.tagName)) return;
  const c = CELLS[i], p = c.p[sel];
  if (["0", "1", "9"].includes(e.key)){ rec(c.n, p).a = +e.key; save(); refresh(false); }
  else if (e.key === "h" || e.key === "l"){ const r = rec(c.n, p); r.c = r.c === e.key ? "" : e.key; save(); refresh(false); }
  else if (e.key === "ArrowDown"){ sel = Math.min(sel + 1, c.p.length - 1); refresh(false); e.preventDefault(); }
  else if (e.key === "ArrowUp"){ sel = Math.max(sel - 1, 0); refresh(false); e.preventDefault(); }
  else if (e.key === "ArrowRight") go(i + 1); else if (e.key === "ArrowLeft") go(i - 1);
  else if (e.key === "z") $("zoom").click(); else if (e.key === "m") $("marks").click(); });
refresh(true);
</script></body></html>"""
html = (TEMPLATE.replace("%%CSS%%", css).replace("%%TOP%%", TOP).replace("%%GUIDE%%", guide[len('<div id="guide" class="card">'):-len("</div>")])
        .replace("%%CELLS%%", json.dumps(keep)))
open(out, "w", encoding="utf-8").write(html)
print(out, f"{len(html) / 1e6:.1f} MB", [(c["n"], c["p"]) for c in keep], sum(len(c["f"]) for c in keep), "frames")
