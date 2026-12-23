"""Blind third-reader page of Part C (protocol section 11: a third reader adjudicates instead of one of the two
interpreters). One page, C_third_reader.html: a bilingual guide (Portuguese and English) with the frozen rule of
section 4, step-by-step instructions and worked examples, then the labelling screen. The page shows the frames of the
check pages for 31 cells, renumbered 1-31 in random order, and marks the points to judge. It shows no answer, code or
note of interpreter A or B, no k and no stratum. Export: C_third_reader.csv (item, point, answer, conf, comment).
The key that maps item to year and k and gives the type of each point stays with the authors (third_reader_key.csv).
Usage: python make_third_reader_page.py CHECK_DIR KEY_CSV GUIDE_IMG_DIR OUT_HTML"""
import base64, csv, json, re, sys
from pathlib import Path

check, keyf, gdir, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
key = list(csv.DictReader(open(keyf, newline="", encoding="utf-8")))
frames = {}
for y in (2020, 2021, 2022):
    s = (check / f"C_check_{y}.html").read_text(encoding="utf-8")
    m = re.search(r"const ITEMS = (\[.*?\]), YEAR = ", s, re.S)
    for t in json.loads(m.group(1)):
        frames[(y, t["k"])] = t["f"]
cells = {}
for r in key:
    it, y, k, p = int(r["item"]), int(r["year"]), int(r["k"]), int(r["point"])
    c = cells.setdefault(it, dict(n=it, f=[dict(d=f["d"], s=f["s"], i=f["i"]) for f in frames[(y, k)]], p=[]))
    c["p"].append(p)
CELLS = [cells[i] for i in sorted(cells)]
for c in CELLS:
    c["p"].sort()
NPTS = sum(len(c["p"]) for c in CELLS)
img = {f.stem: "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode() for f in sorted(gdir.glob("E*.jpg"))}

RULE_EN = """A point is 1 (burned in the season) if, in a frame dated 1 June to 30 November, it lies inside a dark (black to
dark brown) or red-brown patch with a sharp edge that was absent at the point in an earlier clear frame. 0: nothing new at
the point in the season (unchanged; gradual browning without an edge; a field that turns tan or light brown, as after
harvest or tillage; a scar already present in May that does not newly appear). 9: the point cannot be judged (cloud,
shadow, smoke or haze over the point in the deciding frames; a dark change confined to a rectangular field without a black
phase)."""
RULE_PT = """Um ponto é 1 (queimado na estação) se, numa imagem datada de 1º de junho a 30 de novembro, ele está dentro de
uma mancha escura (de preta a marrom-escura) ou marrom-avermelhada, de borda nítida, que não estava no ponto numa imagem
limpa anterior. 0: nada de novo no ponto na estação (sem mudança; amarronzamento gradual sem borda; um talhão que fica bege
ou castanho-claro, como depois de colheita ou preparo do solo; uma cicatriz que já existia em maio e não surge de novo).
9: o ponto não pode ser julgado (nuvem, sombra, fumaça ou névoa sobre o ponto nas imagens que decidiriam; uma mudança
escura restrita a um talhão retangular, sem fase preta)."""
DEFS = [
    ("a", "O ponto é julgado no centro do anel. Uma mancha que toca o anel, mas não o centro, dá 0.",
     "The point is judged at the center of its ring. A patch that touches the ring but not its center gives 0."),
    ("b", "Imagem limpa anterior é a última imagem antes da mudança em que o ponto está livre de nuvem, névoa, sombra e falta de dado.",
     "An earlier clear frame is the latest frame before the change in which the point is free of cloud, haze, shadow and missing data."),
    ("c", "A data de surgimento é a data da primeira imagem em que a mancha cobre o ponto. A cicatriz conta quando essa data cai entre 1º de junho e 30 de novembro. Imagens antes de 1º de junho e depois de 30 de novembro servem só de referência. Uma queimada entre a última imagem de maio e a primeira de junho conta; uma queimada no fim de novembro vista pela primeira vez em dezembro não conta.",
     "The emergence date is the date of the first frame in which the patch covers the point. A scar counts when that date falls from 1 June to 30 November. Frames before 1 June and after 30 November are reference only. A burn between the last May view and the first June view therefore counts. A burn at the end of November first seen in December does not."),
    ("d", "Uma mancha escura vista em uma imagem só é sombra de nuvem ou névoa se a imagem limpa seguinte, em até 10 dias, mostra o terreno como antes. Uma mancha vista só na última imagem da estação, sem imagem limpa depois, é julgada pela forma e pela cor e recebe confiança baixa.",
     "A dark patch seen in one frame only is a cloud shadow or haze if the next clear frame, within 10 days, shows the surface as before. A patch seen only in the last in-season frame, with no later clear frame, is judged on its shape and color and labeled with low confidence."),
    ("e", "Áreas pretas de borda reta ao longo da faixa do satélite são falta de dado, não cicatriz. Feições escuras presentes desde maio (água, sombra de relevo, mata escura) dão 0.",
     "Black areas with straight edges along the swath are missing data, not scars. Dark features present from May (water, relief shadow, dark forest) give 0."),
    ("f", "Um ponto com cicatriz em maio que volta a escurecer com borda nova durante a estação dá 1 (anote “requeima” no comentário).",
     "A point with a scar in May that darkens again with a new edge during the season gives 1 (write “reburn” in the comment)."),
    ("g", "Uma mudança escura restrita a um talhão retangular, sem fase preta, dá 9, como diz a regra. A mesma mudança com fase preta ou de carvão, ou espalhando-se por cima das bordas do talhão, dá 1. Uma mudança para bege ou castanho-claro dá 0.",
     "A dark change confined to one rectangular field without a black phase gives 9, as the rule says. The same change with a black or charred phase, or spreading across field edges, gives 1. A change to tan or light brown gives 0."),
    ("h", "A resposta é 9 quando as imagens que decidiriam estão inutilizáveis no ponto (nuvem, névoa, sombra, falta de dado). Quando imagens limpas antes e depois de uma lacuna mostram o mesmo terreno, a resposta é 0; anote o tamanho da lacuna no comentário quando passar de 20 dias. Cicatrizes de queima de campo podem sumir em semanas, e por isso lacunas podem esconder queimadas.",
     "The answer is 9 when the frames that would decide are unusable at the point (cloud, haze, shadow, missing data). When clear frames before and after a gap show the same surface, the answer is 0, with the length of the gap noted when it exceeds 20 days. Scars of grass fires can fade within weeks, so such gaps can hide burns."),
]
STEPS = [
    ("Olhe o ponto nas imagens de maio (legenda cinza). Elas mostram como era o lugar antes da estação: talhão, campo, mata, água, solo exposto ou uma cicatriz antiga.",
     "Look at the point in the May frames (grey captions). They show the place before the season: field, grassland, forest, water, bare soil or an old scar."),
    ("Passe pelas imagens em ordem de data e procure a primeira em que algo muda no centro do anel. Use z para ampliar e m para esconder as outras marcas.",
     "Go through the frames in date order and find the first one in which something changes at the ring center. Use z to enlarge and m to hide the other marks."),
    ("A mudança é escura (preta a marrom-escura) ou marrom-avermelhada, tem borda nítida e cobre o centro do anel? Se sim, é candidata a 1. Se só toca o anel, é 0 (definição a).",
     "Is the change dark (black to dark brown) or red-brown, with a sharp edge, and does it cover the ring center? If so, it is a candidate 1. If it only touches the ring, it is 0 (definition a)."),
    ("Confira a imagem anterior: o ponto estava limpo e sem a mancha? (definição b)",
     "Check the frame before: was the point clear and without the patch? (definition b)"),
    ("Confira a data da primeira imagem com a mancha no ponto. Entre 1º de junho e 30 de novembro, conta. Se a mancha só aparece em dezembro, não conta (definição c).",
     "Check the date of the first frame with the patch at the point. From 1 June to 30 November it counts. If the patch first shows in December, it does not (definition c)."),
    ("Confira se não é sombra: a mancha continua na imagem limpa seguinte? Sombra fica colada a uma nuvem branca e some (definição d).",
     "Check that it is not a shadow: is the patch still there in the next clear frame? A shadow sits next to a white cloud and goes away (definition d)."),
    ("Se a mudança está presa dentro de um talhão de bordas retas: com fase preta ou passando por cima das bordas, 1; escura sem fase preta, 9; bege ou castanho-claro, 0 (definição g).",
     "If the change stays inside a field with straight edges: with a black phase or spreading across the edges, 1; dark without a black phase, 9; tan or light brown, 0 (definition g)."),
    ("Se as imagens que decidiriam estão cobertas no ponto, 9. Se há imagens limpas antes e depois de uma lacuna e o terreno é o mesmo, 0 (definição h).",
     "If the deciding frames are covered at the point, 9. If clear frames before and after a gap show the same surface, 0 (definition h)."),
    ("Marque a confiança: alta quando a evidência é clara, baixa quando você decidiu mas com dúvida. Escreva um comentário curto quando ajudar (por exemplo “borda”, “talhão”, “lacuna de 35 dias”, “requeima”).",
     "Set the confidence: high when the evidence is clear, low when you decided with doubt. Write a short comment when it helps (for example “edge”, “field”, “35-day gap”, “reburn”)."),
]
CONF = [
    ("Sombra de nuvem ou queimada?", "Cloud shadow or burn?",
     "A sombra fica ao lado de uma nuvem branca, tem borda difusa e some na imagem limpa seguinte. A cicatriz de fogo fica no mesmo lugar por dias ou semanas.",
     "A shadow sits next to a white cloud, has a soft edge and is gone in the next clear frame. A fire scar stays in the same place for days or weeks."),
    ("Preparo do solo, colheita ou queimada?", "Tillage, harvest or burn?",
     "Talhões têm bordas retas. Bege, castanho-claro ou rosado dentro do talhão é colheita ou solo preparado (0). Escuro sem fase preta e sem passar das bordas, 9. Com fase preta ou carvão, ou com a mancha atravessando a borda do talhão, 1.",
     "Fields have straight edges. Tan, light brown or pink inside the field is harvest or prepared soil (0). Dark without a black phase and within the edges, 9. With a black or charred phase, or with the patch crossing the field edge, 1."),
    ("Capim secando ou queimada?", "Drying grass or burn?",
     "No inverno o campo vai ficando marrom aos poucos, de uma imagem para outra, sem borda (0). A queimada aparece de uma imagem para a seguinte, com borda nítida.",
     "In winter grassland turns brown little by little, frame after frame, without an edge (0). A burn appears from one frame to the next, with a sharp edge."),
    ("A cicatriz some depressa", "Scars fade fast",
     "Queimadas de campo podem rebrotar verdes em duas a seis semanas. O que vale é a primeira imagem em que a mancha cobre o ponto, mesmo que depois ela desapareça.",
     "Grass burns can regrow green within a few weeks. What counts is the first frame in which the patch covers the point, even if it disappears later."),
    ("Escuro desde maio", "Dark since May",
     "Água, sombra de relevo e mata escura já aparecem nas imagens de maio e não mudam (0). Uma cicatriz de maio que volta a escurecer com borda nova durante a estação é 1 (requeima).",
     "Water, relief shadow and dark forest are already there in the May frames and do not change (0). A May scar that darkens again with a new edge during the season is 1 (reburn)."),
    ("Preto de borda reta", "Black with a straight edge",
     "Preto puro com borda reta ou em degraus é a beira da faixa do satélite, falta de dado. Não é cicatriz.",
     "Pure black with a straight or stepped edge is the edge of the satellite swath, missing data. It is not a scar."),
    ("Ponto na borda da mancha", "Point at the edge of a patch",
     "Julgue o centro do anel. Se o centro está dentro da mancha, 1; se a mancha só encosta no anel, 0; se não dá para dizer de que lado está o centro, use a imagem ampliada (z) e, persistindo a dúvida, decida e marque confiança baixa.",
     "Judge the ring center. If the center is inside the patch, 1; if the patch only touches the ring, 0; if you cannot tell which side the center is on, enlarge (z) and, if still in doubt, decide and set low confidence."),
]
EX = [
    ("E1a", "1", "Queimada clara", "A clear burn",
     "Campo de altitude, capim seco em tom bege-esverdeado. Em 02/08 o ponto (anel ciano) está limpo e igual a julho. Em 17/08 surge uma mancha preta a marrom-escura, de borda nítida, que cobre o centro do anel. A data cai na estação e a mancha não estava ali na imagem limpa anterior, e a resposta é 1. A mancha segue em 22/08, está esmaecendo em 11/09 e em 26/10 o campo já rebrotou verde. Por isso a queimada precisa ser procurada imagem por imagem.",
     "Highland grassland, dry grass in a beige-green tone. On 2 Aug the point (cyan ring) is clear and unchanged since July. On 17 Aug a black to dark-brown patch with a sharp edge covers the ring center. The date is in the season and the patch was absent in the earlier clear frame, so the answer is 1. The patch is still there on 22 Aug, is fading on 11 Sep, and by 26 Oct the grass has regrown green. Burns must therefore be looked for frame by frame."),
    ("E1b", "1", "O mesmo ponto, ampliado", "The same point, enlarged",
     "02/08 e 17/08 ampliados em volta do ponto. A borda da mancha é nítida e o centro do anel fica bem dentro dela.",
     "2 Aug and 17 Aug enlarged around the point. The edge of the patch is sharp and the ring center lies well inside it."),
    ("E2", "1", "Queimada marrom-avermelhada", "A red-brown burn",
     "Mesma célula, outro ponto. Em 08/07 o campo está bege. Em 18/07 aparece sobre o ponto uma faixa marrom-avermelhada de borda nítida, que continua em 02/08. Fora de talhão retangular, uma mancha nova marrom-avermelhada com borda nítida também é 1, mesmo sem ficar preta.",
     "Same cell, another point. On 8 Jul the grassland is beige. On 18 Jul a red-brown strip with a sharp edge appears over the point and is still there on 2 Aug. Outside a rectangular field, a new red-brown patch with a sharp edge is also 1, even if it never turns black."),
    ("E3", "0", "A queimada passa ao lado dos pontos", "The burn passes beside the points",
     "Em 20/08 aparece uma faixa preta de borda nítida (uma queimada) entre o ponto de cima e os dois de baixo. Em 30/08 ela está marrom-avermelhada e em 09/09 já está apagando. Nenhum dos três centros de anel fica dentro da mancha, e a resposta é 0 nos três (definição a). Se a mancha cobrisse o centro de um anel, aquele ponto seria 1.",
     "On 20 Aug a black strip with a sharp edge (a burn) appears between the upper point and the two lower ones. On 30 Aug it is red-brown and by 9 Sep it is fading. None of the three ring centers lies inside the patch, so all three are 0 (definition a). Had the patch covered a ring center, that point would be 1."),
    ("E4", "0", "Talhão colhido ou preparado, em tom claro", "A harvested or tilled field, light tone",
     "Talhão de bordas retas. De 29/10 em diante o talhão do ponto está bege-claro, cor de palha ou de solo seco, sem passar por preto. Mudança para bege ou castanho-claro dentro de talhão é colheita ou preparo do solo, e a resposta é 0. A imagem de 14/10 está leitosa, com névoa sobre a célula inteira, e não serve para decidir nada.",
     "A field with straight edges. From 29 Oct on, the field at the point is light beige, the color of straw or dry soil, and never turns black. A change to beige or light brown inside a field is harvest or tillage, so the answer is 0. The 14 Oct frame is milky, with haze over the whole cell, and cannot be used to decide anything."),
    ("E5", "0", "Já estava lá em maio", "Already there in May",
     "Nas imagens de maio (referência) já existe uma mancha marrom-avermelhada colada ao ponto. Ela continua durante a estação sem que surja uma borda nova sobre o centro do anel. Como nada surgiu na estação, a resposta é 0.",
     "In the May frames (reference) a red-brown patch already lies next to the point. It stays through the season and no new edge appears over the ring center. Nothing new appeared in the season, so the answer is 0."),
    ("E6", "0", "Água", "Water",
     "O ponto está sobre água (preta a azul-escura) desde maio e assim continua. Feições escuras presentes desde maio, como água, sombra de relevo e mata escura, dão 0 (definição e).",
     "The point lies on water (black to dark blue) from May on and stays so. Dark features present since May, such as water, relief shadow and dark forest, give 0 (definition e)."),
    ("E7", "9", "Mudança escura só dentro do talhão, sem fase preta", "Dark change only inside a field, without a black phase",
     "Lavoura pequena de bordas retas. Em maio há solo exposto marrom ao lado do ponto. Em 23/08 o talhão está verde-claro. Em 17/09 e 02/10 o talhão do ponto fica marrom-avermelhado, dentro das bordas retas, sem nenhuma imagem preta, e em 06/11 está verde de novo. Uma mudança escura presa a um talhão, sem fase preta, dá 9 (definição g), porque pode ser preparo do solo ou queima e as imagens não separam os dois. Com fase preta, ou passando por cima das bordas, seria 1. Se a mudança fosse para bege ou castanho-claro, seria 0.",
     "A small plot with straight edges. In May there is brown bare soil next to the point. On 23 Aug the plot is light green. On 17 Sep and 2 Oct the plot at the point turns red-brown, within its straight edges, with no black frame, and by 6 Nov it is green again. A dark change confined to a field without a black phase gives 9 (definition g), because it can be tillage or burning and the images cannot tell them apart. With a black phase, or spreading across the edges, it would be 1. Had the change been to beige or light brown, it would be 0."),
    ("E8", "–", "Nuvem, sombra e falta de dado", "Cloud, shadow and missing data",
     "Quatro datas da mesma célula, sem ponto marcado. Em 24/09 o terreno está limpo. Em 24/10 há nuvens brancas no alto e, coladas a elas, manchas pretas ou verde-escuras de borda difusa, que são as sombras. Em 26/10 a metade esquerda está preto puro com borda em degraus, a beira da faixa do satélite (falta de dado). Em 03/11 tudo voltou a ser como em 24/09. Nenhuma dessas manchas é cicatriz. Um ponto coberto por nuvem, sombra ou falta de dado nas imagens que decidiriam recebe 9. Se as imagens limpas antes e depois mostram o mesmo terreno, recebe 0 (definição h).",
     "Four dates of one cell, no point marked. On 24 Sep the surface is clear. On 24 Oct there are white clouds at the top and, attached to them, black or dark-green patches with soft edges: their shadows. On 26 Oct the left half is pure black with a stepped edge, the edge of the satellite swath (missing data). On 3 Nov everything is as on 24 Sep. None of these patches is a scar. A point covered by cloud, shadow or missing data in the deciding frames gets 9. If clear frames before and after show the same surface, it gets 0 (definition h)."),
]


def bi(pt, en, tag="p"):
    return f'<div class="bi"><{tag} class="pt" lang="pt-BR">{pt}</{tag}><{tag} class="en" lang="en">{en}</{tag}></div>'


g = []
g.append('<h1>Terceiro leitor, Parte C (FINN SC) <span class="sep">|</span> <span class="en">Third reader, Part C (FINN SC)</span></h1>')
g.append(bi("Leia este guia inteiro antes de começar. Ele fica disponível o tempo todo no botão <b>Guia</b>.",
            "Read this whole guide before you start. It stays available at any time under the <b>Guide</b> button."))
g.append('<h2>1. O que você vai fazer <span class="sep">|</span> <span class="en">What you will do</span></h2>')
g.append(bi(f"Você vai decidir, para {NPTS} pontos em {len(CELLS)} células de 1 km de Santa Catarina, se cada ponto queimou entre 1º de junho e 30 de novembro (de 2020, 2021 ou 2022, conforme a célula). Cada ponto já foi lido por dois intérpretes, e você não verá as respostas deles. Os pontos foram escolhidos por sorteio e por critérios que você não precisa conhecer, então trate todos do mesmo jeito.",
            f"You will decide, for {NPTS} points in {len(CELLS)} cells of 1 km in Santa Catarina, whether each point burned between 1 June and 30 November (of 2020, 2021 or 2022, depending on the cell). Each point has already been read by two interpreters, and you will not see their answers. The points were chosen by random draw and by criteria you do not need to know, so treat them all the same way."))
g.append(bi("Use só a regra da seção 3 e o que você vê nas imagens desta página. Não consulte FINN, MapBiomas, Google Earth, outros mapas ou outros arquivos do projeto, e não converse sobre os pontos com os autores até exportar o seu arquivo. A independência da sua leitura é o que dá valor a ela.",
            "Use only the rule in section 3 and what you see in the images on this page. Do not look at FINN, MapBiomas, Google Earth, other maps or other project files, and do not discuss the points with the authors until you have exported your file. The independence of your reading is what gives it value."))
g.append('<h2>2. As imagens <span class="sep">|</span> <span class="en">The images</span></h2>')
g.append(bi("Cada célula mostra imagens diárias do Sentinel-2 (nível L2A) em ordem de data, de 1º de maio a meados de dezembro, só dos dias em que a célula estava limpa segundo o Cloud Score+ (média sobre a célula de pelo menos 0,60). Células com mais de 36 dias limpos mostram 36 dias espaçados. Cada quadro cobre 1.400 m por 1.400 m. O quadrado branco é a célula de 1 km e o resto é uma margem de 200 m. Os 25 anéis amarelos (raio de 20 m) são os pontos, numerados por linha a partir do canto noroeste (1 a 5 na linha de cima, 21 a 25 na de baixo). Nesta página, anéis laranja numerados marcam os pontos que você deve julgar, e o anel ciano é o ponto selecionado.",
            "Each cell shows daily Sentinel-2 images (level L2A) in date order, from 1 May to mid-December, only for the days on which the cell was clear according to Cloud Score+ (mean over the cell of at least 0.60). Cells with more than 36 clear days show 36 evenly spaced days. Each frame covers 1,400 m by 1,400 m. The white square is the 1 km cell and the rest is a 200 m margin. The 25 yellow rings (20 m radius) are the points, numbered by rows from the north-west corner (1 to 5 in the top row, 21 to 25 in the bottom row). On this page, numbered orange rings mark the points you must judge, and the cyan ring is the selected point."))
g.append(bi("As cores são falsas. Vermelho é o infravermelho de ondas curtas (banda B12), verde é o infravermelho próximo (B8A) e azul é o vermelho visível (B4). O fogo derruba o infravermelho próximo e eleva o de ondas curtas, a mesma base do índice NBR (Key e Benson, 2006). Nessa combinação:",
            "The colors are false. Red is short-wave infrared (band B12), green is near infrared (B8A) and blue is visible red (B4). Fire lowers near infrared and raises short-wave infrared, the same basis as the NBR index (Key and Benson, 2006). In this combination:"))
g.append('<div class="bi"><ul class="pt" lang="pt-BR"><li>vegetação viva aparece verde;</li><li>queimada recente aparece preta, marrom-escura ou marrom-avermelhada;</li><li>solo exposto, palha e capim seco aparecem bege, castanho-claro, rosados ou marrons;</li><li>água aparece preta ou azul-escura;</li><li>nuvem aparece branca, névoa deixa a imagem leitosa e sem contraste, e sombra de nuvem aparece preta ou verde-escura ao lado da nuvem;</li><li>falta de dado aparece preto puro com borda reta ou em degraus.</li></ul>'
         '<ul class="en" lang="en"><li>live vegetation is green;</li><li>a recent burn is black, dark brown or red-brown;</li><li>bare soil, straw and dry grass are beige, light brown, pink or brown;</li><li>water is black or dark blue;</li><li>cloud is white, haze makes the frame milky and flat, and a cloud shadow is black or dark green next to its cloud;</li><li>missing data is pure black with a straight or stepped edge.</li></ul></div>')
g.append(bi("Datas com legenda cinza ficam fora de junho a novembro e servem só de referência: maio mostra como era antes, dezembro mostra o que veio depois.",
            "Dates with grey captions are outside June to November and are reference only: May shows what the place was like before, December what came after."))
g.append('<h2>3. A regra <span class="sep">|</span> <span class="en">The rule</span></h2>')
g.append(bi("É a mesma regra que os dois intérpretes receberam, fixada antes de qualquer rótulo. O texto em inglês é o oficial.",
            "It is the same rule both interpreters received, fixed before any label. The English text is the official one."))
g.append(bi(RULE_PT, RULE_EN, "blockquote"))
g.append(bi("<b>Definições operacionais</b>", "<b>Operational definitions</b>"))
for a, pt, en in DEFS:
    g.append(bi(f"<b>({a})</b> {pt}", f"<b>({a})</b> {en}"))
g.append('<h2>4. Passo a passo para cada ponto <span class="sep">|</span> <span class="en">Step by step for each point</span></h2>')
g.append('<div class="bi"><ol class="pt" lang="pt-BR">' + "".join(f"<li>{pt}</li>" for pt, en in STEPS) + '</ol><ol class="en" lang="en">' + "".join(f"<li>{en}</li>" for pt, en in STEPS) + "</ol></div>")
g.append('<h2>5. O que costuma confundir <span class="sep">|</span> <span class="en">What is easily confused</span></h2>')
for tpt, ten, pt, en in CONF:
    g.append(bi(f"<b>{tpt}</b> {pt}", f"<b>{ten}</b> {en}"))
g.append('<h2>6. Exemplos <span class="sep">|</span> <span class="en">Examples</span></h2>')
g.append(bi("Os exemplos vêm de células que não estão entre as suas e mostram casos claros de cada situação. Nos pontos duvidosos, decida pela regra. O anel ciano marca o ponto do exemplo.",
            "The examples come from cells that are not among yours and show clear cases of each situation. For doubtful points, decide by the rule. The cyan ring marks the point of the example."))
for name, ans, tpt, ten, pt, en in EX:
    g.append(f'<figure class="ex"><div class="exh"><span class="tagans a{ans if ans in "019" else "x"}">{ans}</span> <b>{name[:2]}</b> {tpt} <span class="sep">|</span> <span class="en">{ten}</span></div>'
             f'<div class="eximg"><img alt="{ten}" src="{img[name]}"></div>{bi(pt, en)}</figure>')
g.append('<h2>7. Como usar a página <span class="sep">|</span> <span class="en">How to use the page</span></h2>')
g.append('<div class="bi"><ul class="pt" lang="pt-BR"><li>Clique em <b>Rotular</b>. Cada tela é uma célula, com as imagens à esquerda e a lista de pontos à direita.</li><li>Clique num anel laranja ou numa linha da lista para selecionar o ponto (anel ciano).</li><li>Teclas para o ponto selecionado: <kbd>1</kbd> <kbd>0</kbd> <kbd>9</kbd> resposta (passa ao próximo ponto aberto), <kbd>h</kbd> confiança alta, <kbd>l</kbd> confiança baixa, <kbd>&uarr;</kbd> <kbd>&darr;</kbd> outro ponto, <kbd>&larr;</kbd> <kbd>&rarr;</kbd> outra célula, <kbd>z</kbd> imagens maiores, <kbd>m</kbd> só o anel selecionado.</li><li>As respostas ficam guardadas neste navegador, neste computador. Para continuar em outro lugar, exporte e depois importe o CSV.</li><li>No fim, clique em <b>Exportar CSV</b> e mande o arquivo <code>C_third_reader.csv</code> para a primeira autora. Pontos sem resposta ficam de fora do arquivo e a página avisa quantos são.</li></ul>'
         '<ul class="en" lang="en"><li>Click <b>Label</b>. Each screen is one cell, with the frames on the left and the list of points on the right.</li><li>Click an orange ring or a row of the list to select the point (cyan ring).</li><li>Keys for the selected point: <kbd>1</kbd> <kbd>0</kbd> <kbd>9</kbd> answer (moves to the next open point), <kbd>h</kbd> high confidence, <kbd>l</kbd> low confidence, <kbd>&uarr;</kbd> <kbd>&darr;</kbd> other point, <kbd>&larr;</kbd> <kbd>&rarr;</kbd> other cell, <kbd>z</kbd> larger frames, <kbd>m</kbd> only the selected ring.</li><li>Answers are kept in this browser, on this computer. To continue elsewhere, export and then import the CSV.</li><li>At the end, click <b>Export CSV</b> and send the file <code>C_third_reader.csv</code> to the first author. Points without an answer are left out of the file and the page says how many.</li></ul></div>')
g.append('<p class="start"><button class="main" id="start">Começar a rotular <span class="sep">|</span> Start labelling</button></p>')
GUIDE = "\n".join(g)

TEMPLATE = r"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FINN SC terceiro leitor</title>
<style>
:root{--ink:#1d1d1f;--muted:#5f6368;--line:#dadce0;--bg:#f6f7f9;--card:#fff;--accent:#1a73e8;--pt:#0b5394;--en:#38761d}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:var(--bg)}
header{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--line);padding:8px 16px}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
h1{font-size:20px;margin:6px 0 10px}h2{font-size:17px;margin:26px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
.top h1{font-size:16px;margin:0}
main{max-width:1500px;margin:0 auto;padding:12px 16px 60px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
button{font:inherit;padding:5px 11px;border:1px solid var(--line);border-radius:6px;background:#fff;cursor:pointer}
button.main{background:var(--accent);color:#fff;border-color:var(--accent)}button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
kbd{border:1px solid var(--line);border-bottom-width:2px;border-radius:4px;padding:0 4px;font-size:12px;background:#fafafa}
.hint{color:var(--muted);font-size:13px}.sep{color:var(--line)}
.bi{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:6px 0}.bi>*{margin:0}
.pt{color:var(--ink)}.en{color:#2f3a2a}.bi .en{border-left:3px solid #d9ead3;padding-left:12px}.bi .pt{border-left:3px solid #cfe2f3;padding-left:12px}
blockquote.pt,blockquote.en{background:#fafafa;padding:8px 12px}
figure.ex{margin:18px 0;padding:10px 0;border-top:1px dashed var(--line)}.exh{margin-bottom:6px}
.eximg{overflow-x:auto}.eximg img{max-width:100%;height:auto;display:block}
.tagans{display:inline-block;min-width:24px;text-align:center;border-radius:4px;padding:0 6px;font-weight:700}
.a1{background:#ffebee;color:#b71c1c}.a0{background:#e8f5e9;color:#1b5e20}.a9{background:#eceff1;color:#455a64}.ax{background:#fff3e0;color:#e65100}
.start{text-align:center;margin:28px 0}.start button{font-size:17px;padding:10px 22px}
.bar{flex:1;min-width:120px;max-width:260px;height:8px;background:#eee;border-radius:4px;overflow:hidden}.bar i{display:block;height:100%;width:0;background:#2e7d32}
.split{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(380px,1fr);gap:14px;align-items:start}
.side{position:sticky;top:62px;max-height:calc(100vh - 74px);overflow:auto}
.frames{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:8px}.frames.big{grid-template-columns:repeat(auto-fill,minmax(420px,1fr))}
.fr .im{position:relative}.fr img{width:100%;display:block}.fr svg{position:absolute;inset:0;width:100%;height:100%}
.fr .cap{font-size:12px;color:var(--ink)}.fr.out .cap{color:#9aa0a6}
circle.q{fill:none;stroke:#ff9800;stroke-width:.5;cursor:pointer;pointer-events:all}circle.qs{stroke:#00e5ff;stroke-width:1.1}
.nomarks circle.q:not(.qs){stroke:transparent}.nomarks text.lb{display:none}
text.lb{font-size:3.4px;fill:#fff;paint-order:stroke;stroke:#000;stroke-width:.6px;pointer-events:none}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid var(--line);padding:4px 5px;text-align:left;vertical-align:middle}
tr.sel{background:#eef4fd}tr.ok td:first-child{border-left:4px solid #2e7d32}tr.todo td:first-child{border-left:4px solid #e65100}
.ans button,.cf button{padding:3px 9px;margin-right:2px}input.txt{font:inherit;width:100%;min-width:90px}
#label{display:none}
@media (max-width:1000px){.split{grid-template-columns:1fr}.side{position:static;max-height:none}.bi{grid-template-columns:1fr}}
</style></head><body>
<header class="top"><div class="row"><h1>FINN SC, terceiro leitor <span class="sep">|</span> third reader</h1>
<button id="vg" class="on">Guia | Guide</button><button id="vl">Rotular | Label</button>
<div class="bar"><i id="fill"></i></div><span id="count" class="hint"></span>
<button class="main" id="exp">Exportar CSV | Export CSV</button><label class="hint"><input type="file" id="imp" accept=".csv"> importar | import</label></div></header>
<main>
<div id="guide" class="card">%%GUIDE%%</div>
<div id="label" class="card">
<div class="row"><b id="pos"></b><span class="hint" id="sum"></span><span style="flex:1"></span>
<button id="prev"><kbd>&larr;</kbd> anterior | previous</button><button id="next">próxima | next <kbd>&rarr;</kbd></button><button id="todo">próxima com pontos abertos | next with open points</button></div>
<p class="hint">Julgue cada ponto da lista pela regra do guia (1 queimou na estação, 0 nada novo, 9 não dá para julgar). Teclas: <kbd>1</kbd> <kbd>0</kbd> <kbd>9</kbd>, <kbd>h</kbd>/<kbd>l</kbd> confiança, <kbd>&uarr;</kbd><kbd>&darr;</kbd> ponto, <kbd>z</kbd> ampliar, <kbd>m</kbd> só o anel selecionado. Legenda cinza: fora da estação, só referência.<br>
Judge each listed point by the rule in the guide (1 burned in the season, 0 nothing new, 9 cannot be judged). Keys: <kbd>1</kbd> <kbd>0</kbd> <kbd>9</kbd>, <kbd>h</kbd>/<kbd>l</kbd> confidence, <kbd>&uarr;</kbd><kbd>&darr;</kbd> point, <kbd>z</kbd> enlarge, <kbd>m</kbd> only the selected ring. Grey caption: outside the season, reference only.</p>
<div class="split"><div><div class="frames" id="wrap"></div></div>
<div class="side"><table><thead><tr><th>ponto<br><span class="hint">point</span></th><th>resposta<br><span class="hint">answer</span></th><th>confiança<br><span class="hint">confidence</span></th><th>comentário<br><span class="hint">comment</span></th></tr></thead><tbody id="tb"></tbody></table>
<div class="row" style="margin-top:8px"><button id="zoom"><kbd>z</kbd> imagens maiores | larger</button><button id="marks"><kbd>m</kbd> só o selecionado | only selected</button></div>
<p id="msg"></p></div></div></div>
</main>
<script>
const CELLS = %%CELLS%%, KEY = "finn_sc_third_reader_v1", G = 5, M = 200, C = 1000;
let S = {}; try { S = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { S = {}; }
let i = 0, sel = 0; const $ = id => document.getElementById(id);
function save(){ try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
function key(n, p){ return n + "_" + p; }
function rec(n, p){ const q = key(n, p); if (!S[q]) S[q] = {a: null, c: "", t: ""}; return S[q]; }
function done(n, p){ const r = S[key(n, p)]; return !!r && r.a !== null; }
function openPts(c){ return c.p.filter(p => !done(c.n, p)).length; }
const NP = CELLS.reduce((s, c) => s + c.p.length, 0);
function ndone(){ return CELLS.reduce((s, c) => s + c.p.filter(p => done(c.n, p)).length, 0); }
function view(v){ $("guide").style.display = v === "g" ? "" : "none"; $("label").style.display = v === "l" ? "block" : "none";
  $("vg").classList.toggle("on", v === "g"); $("vl").classList.toggle("on", v === "l"); if (v === "l") refresh(true); window.scrollTo(0, 0); }
function pos(j){ const col = j % G, row = Math.floor(j / G), W = C + 2 * M, s = C / G; return [100 * (M + (col + .5) * s) / W, 100 * (M + (row + .5) * s) / W]; }
function over(c){ let h = ""; const r = 100 * 2.4 * 20 / (C + 2 * M);
  c.p.forEach((p, n) => { const [cx, cy] = pos(p - 1);
    h += '<circle class="q' + (n === sel ? ' qs' : '') + '" data-n="' + n + '" cx="' + cx.toFixed(3) + '" cy="' + cy.toFixed(3) + '" r="' + r.toFixed(3) + '"><title>' + p + '</title></circle>';
    h += '<text class="lb" x="' + (cx + r + .4).toFixed(3) + '" y="' + (cy - r).toFixed(3) + '">' + p + '</text>'; });
  return '<svg viewBox="0 0 100 100" preserveAspectRatio="none">' + h + '</svg>'; }
function esc(t){ return (t || "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;"); }
function table(){ const c = CELLS[i];
  $("tb").innerHTML = c.p.map((p, n) => { const r = rec(c.n, p);
    return '<tr data-n="' + n + '" class="' + (n === sel ? 'sel ' : '') + (done(c.n, p) ? 'ok' : 'todo') + '"><td><b>' + p + '</b></td>' +
      '<td class="ans">' + [1, 0, 9].map(v => '<button data-v="' + v + '" class="' + (r.a === v ? 'on' : '') + '">' + v + '</button>').join("") + '</td>' +
      '<td class="cf">' + [["h", "alta | high"], ["l", "baixa | low"]].map(q => '<button data-c="' + q[0] + '" title="' + q[1] + '" class="' + (r.c === q[0] ? 'on' : '') + '">' + q[0] + '</button>').join("") + '</td>' +
      '<td><input class="txt" value="' + esc(r.t) + '"></td></tr>'; }).join("");
  $("tb").querySelectorAll("tr").forEach(tr => { const n = +tr.dataset.n, p = c.p[n];
    tr.onclick = () => { if (sel !== n){ sel = n; refresh(false); } };
    tr.querySelectorAll(".ans button").forEach(b => b.onclick = e => { e.stopPropagation(); sel = n; rec(c.n, p).a = +b.dataset.v; save(); refresh(false); });
    tr.querySelectorAll(".cf button").forEach(b => b.onclick = e => { e.stopPropagation(); sel = n; const r = rec(c.n, p); r.c = r.c === b.dataset.c ? "" : b.dataset.c; save(); refresh(false); });
    const tx = tr.querySelector("input"); tx.onclick = e => { e.stopPropagation(); sel = n; }; tx.oninput = () => { rec(c.n, p).t = tx.value; save(); }; }); }
function counts(){ const d = ndone(); $("count").textContent = d + " / " + NP; $("fill").style.width = (100 * d / NP) + "%";
  const c = CELLS[i]; $("sum").textContent = c.p.length + " pontos | points, " + openPts(c) + " abertos | open"; }
function refresh(frames){ const c = CELLS[i];
  $("pos").textContent = "Célula | Cell " + c.n + " / " + CELLS.length + " (" + c.f.length + " imagens | frames)";
  if (frames) $("wrap").innerHTML = c.f.map(f => '<div class="fr' + (f.s ? '' : ' out') + '"><div class="im"><img alt="Sentinel-2 ' + f.d + '" src="data:image/jpeg;base64,' + f.i + '"><div class="ov"></div></div><div class="cap">' + f.d + (f.s ? '' : ' (referência | reference)') + '</div></div>').join("");
  const o = over(c); document.querySelectorAll(".ov").forEach(d => d.innerHTML = o);
  document.querySelectorAll("circle.q").forEach(ci => ci.onclick = () => { sel = +ci.dataset.n; refresh(false); });
  table(); counts(); }
function go(j){ i = (j + CELLS.length) % CELLS.length; sel = 0; refresh(true); window.scrollTo(0, 0); }
function nextOpen(){ const c = CELLS[i]; for (let s = 1; s <= c.p.length; s++){ const n = (sel + s) % c.p.length; if (!done(c.n, c.p[n])){ sel = n; return; } } }
$("vg").onclick = () => view("g"); $("vl").onclick = () => view("l"); $("start").onclick = () => view("l");
$("prev").onclick = () => go(i - 1); $("next").onclick = () => go(i + 1);
$("todo").onclick = () => { for (let s = 1; s <= CELLS.length; s++){ const j = (i + s) % CELLS.length; if (openPts(CELLS[j])){ go(j); return; } }
  $("msg").textContent = "Nenhum ponto aberto. Clique em Exportar CSV. | No open points left. Click Export CSV."; };
$("zoom").onclick = () => $("wrap").classList.toggle("big"); $("marks").onclick = () => $("wrap").classList.toggle("nomarks");
function csvq(t){ return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; }
$("exp").onclick = () => { const L = ["item,point,answer,conf,comment"]; let open = 0;
  CELLS.forEach(c => c.p.forEach(p => { if (!done(c.n, p)){ open++; return; } const r = S[key(c.n, p)]; L.push([c.n, p, r.a, r.c, csvq((r.t || "").trim())].join(",")); }));
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([L.join("\n") + "\n"], {type: "text/csv"}));
  a.download = "C_third_reader.csv"; document.body.appendChild(a); a.click(); a.remove();
  $("msg").textContent = open ? (L.length - 1) + " pontos exportados; " + open + " ainda abertos ficaram de fora. | " + (L.length - 1) + " points exported; " + open + " open points left out."
                              : "Todos os " + (L.length - 1) + " pontos exportados. | All " + (L.length - 1) + " points exported."; };
$("imp").onchange = e => { const f = e.target.files[0]; if (!f) return; f.text().then(t => { let n = 0;
  t.trim().split(/\r?\n/).slice(1).forEach(line => { const m = line.match(/^(\d+),(\d+),([019]),(h|l|),(.*)$/); if (!m) return;
    const c = CELLS.find(x => x.n === +m[1]); if (!c || !c.p.includes(+m[2])) return;
    let tx = m[5]; if (tx.startsWith('"')) tx = tx.slice(1, -1).replace(/""/g, '"');
    const r = rec(+m[1], +m[2]); r.a = +m[3]; r.c = m[4]; r.t = tx; n++; });
  save(); view("l"); $("msg").textContent = n + " respostas importadas. | " + n + " answers imported."; }); };
document.addEventListener("keydown", e => { if ($("label").style.display !== "block" || ["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName)) return;
  const c = CELLS[i], p = c.p[sel];
  if (["0", "1", "9"].includes(e.key)){ rec(c.n, p).a = +e.key; save(); nextOpen(); refresh(false); }
  else if (e.key === "h" || e.key === "l"){ const r = rec(c.n, p); r.c = r.c === e.key ? "" : e.key; save(); refresh(false); }
  else if (e.key === "ArrowDown"){ sel = Math.min(sel + 1, c.p.length - 1); refresh(false); e.preventDefault(); }
  else if (e.key === "ArrowUp"){ sel = Math.max(sel - 1, 0); refresh(false); e.preventDefault(); }
  else if (e.key === "ArrowRight") go(i + 1); else if (e.key === "ArrowLeft") go(i - 1);
  else if (e.key === "z") $("zoom").click(); else if (e.key === "m") $("marks").click(); });
counts();
</script></body></html>"""
html = TEMPLATE.replace("%%GUIDE%%", GUIDE).replace("%%CELLS%%", json.dumps(CELLS))
out.write_text(html, encoding="utf-8")
print(out, f"{len(html) / 1e6:.1f} MB", len(CELLS), "cells", NPTS, "points", sum(len(c['f']) for c in CELLS), "frames")
