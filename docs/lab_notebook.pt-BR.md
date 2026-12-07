# Caderno de laboratório do FINN_SC

> 🌐 [English](lab_notebook.md) · **Português (pt-BR)** · PDF: [`LAB_NOTEBOOK_FINN_SC_pt.pdf`](lab_notebook/LAB_NOTEBOOK_FINN_SC_pt.pdf)

**Como os registros de queima de biomassa de Santa Catarina foram construídos, analisados e verificados, em formato de
tutorial.**

Este caderno registra as perguntas feitas durante a construção do inventário FINN de Santa Catarina, na ordem em que um
leitor novo precisa delas. Para cada pergunta, mostra o que foi rodado, como repetir, o que apareceu e como ler o
resultado. O [tutorial](../TUTORIAL_FINN_SC_pt.pdf) ensina a rodar o código, e o
[`results_map.pt-BR.md`](results_map.pt-BR.md) aponta o script de cada número publicado. Aqui o foco está no motivo de
cada etapa e no que ela encontrou. Cada número abaixo é lido de um arquivo deste repositório quando o caderno é gerado
(`docs/lab_notebook/build_lab_notebook.py`), e o arquivo aparece ao lado do número. Os caminhos partem da raiz do
repositório.

**Quem rodou o quê.** Os scripts de `python/` e `R/` rodam em qualquer computador. Os notebooks de `gee/`, o
`notebooks/BRAIN_FINN_comparison_SC.ipynb` e os de `notebooks/finn_check/` foram executados pelos autores no Google
Colab, e as cópias executadas guardam os resultados. Os testes sem internet de `notebooks/finn_check/tests/` usam dados
sintéticos, e os números dos seus logs não são resultados.

**Conteúdo.** 1. Ideias para começar · 2. O fluxo de trabalho do repositório · 3. Registros do caderno (dez perguntas) ·
4. O que segue em aberto · 5. Glossário · 6. Fontes

## 1. Ideias para começar

### 1.1 Do pixel quente às toneladas de CO₂

Os satélites detectam calor, e a fumaça em toneladas é uma estimativa feita depois. Várias vezes por dia, os sensores
MODIS e VIIRS marcam pixels muito mais quentes que o entorno. O FINN atribui uma área a cada pixel marcado, identifica a
vegetação que queima ali e sua carga de combustível, estima a biomassa queimada e a multiplica por um fator de emissão,
os gramas de cada gás ou partícula liberados por quilograma daquela vegetação (Wiedinmyer et al., 2011, 2023).

![Figura 1](lab_notebook/fig/fig01_pipeline_pt.svg)

*Figura 1. A cadeia do FINN. Cada etapa é uma premissa, e os registros 3, 5 e 8 medem quanto a fonte de detecção, a área
dada a cada detecção e a versão do modelo mudam os totais.*

### 1.2 Três maneiras de contar um fogo

![Figura 2](lab_notebook/fig/fig02_units_pt.svg)

*Figura 2. Registros, detecções e eventos de fogo. As tabelas publicadas contam eventos de fogo depois da retirada das
fontes de calor persistentes (eventos triados). Em 2025, contar registros acrescentaria 67,6%, contar
detecções 7,2%, e manter as fontes persistentes 0,8%
(`results/tables/state_counts.csv`).*

### 1.3 Por que a área pesa mais

O FINN dá a cada detecção uma área fixa, 1 km² para um pixel MODIS e 0,14 km² para um pixel VIIRS. Uma queima pequena
que toca um pixel herda essa área, enquanto as cicatrizes mapeadas em imagens registram apenas o que queimou. De
2012 a 2024, a área do FINN foi, em mediana, 17,2 vezes a área do MapBiomas Fogo
(13,3 a 37,7; `results/tables/mapbiomas_state.csv`) e 34,4 vezes a do
MODIS MCD64A1 (17,1 a 76,3; `results/tables/mcd64a1_comparison_state.csv`). As áreas
anuais do FINN e do MapBiomas subiram e desceram juntas (r de Pearson = 0,77, ρ de Spearman =
0,75, n = 13 anos). Por isso os resultados se apoiam mais nas diferenças entre anos e entre
lugares do que nos totais absolutos.

### 1.4 Arquivos provisórios e finais

O NCAR publica primeiro arquivos diários em tempo quase real (NRT), feitos em poucos dias com detecções provisórias, e
depois recalcula as emissões com as detecções arquivadas. O FINN_SC usou os arquivos NRT em 2024 e 2025, e os de 2024
foram baixados em 30 de maio de 2025. Produtos finais para 2024 e 2025 surgiram antes e depois dessa data (Figura 3), e
o repositório NRT não tem arquivo para 40 dias de 2024 e 2 dias de 2025 (Figura 4). O registro 10
conta como isso foi descoberto e o que muda.

![Figura 3](lab_notebook/fig/fig03_timeline_pt.svg)

*Figura 3. Produtos do FINN para 2024 e 2025 e as datas deste trabalho. Fontes: README da pasta `finn_emis_txt` do NCAR
(registros de 1º de janeiro de 2024, 30 de janeiro de 2025, 22 de março de 2025 e 16 de setembro de 2025), página
"Emissions for 2024-2025" da wiki do FINN (atualizada em 30 de outubro de 2026) e
[`finn_2024_2025_check.pt-BR.md`](finn_2024_2025_check.pt-BR.md).*

![Figura 4](lab_notebook/fig/fig04_calendar_pt.svg)

*Figura 4. Dias sem arquivo NRT, verificados em 17 de novembro de 2026 (`results/FINN_check/out/nrt_coverage.csv`).
Vários caem entre julho e setembro, meses que concentraram 60,0% dos eventos de 2012 a 2025
(`results/logs/a03_municipal_mesoregion.txt`).*

### 1.5 Grades, células internas e células de borda

Alguns produtos são distribuídos em grade, com as emissões somadas em células regulares (aqui de 0,1°, cerca de 11 km)
em vez de listadas fogo a fogo. Uma grade e os registros do FINN_SC só se comparam com exatidão nas
753 células inteiramente dentro do Estado. Nos totais estaduais, cada uma das 253
células de borda entra com a fração da sua área que fica dentro do Estado.

![Figura 5](lab_notebook/fig/fig05_cells_pt.svg)

*Figura 5. Células internas e de borda (esquema). No teste com o CO₂ do FINN v2.5 em grade de 2012 a 2023, as células
internas deram 1,000 a 1,003 vez os registros do FINN_SC, e os totais estaduais 0,995
a 1,014 (`results/FINN_check/out_v291/gridded_check_2012_2023.csv`).*

### 1.6 Como um número é verificado

![Figura 6](lab_notebook/fig/fig06_checks_pt.svg)

*Figura 6. A escada de verificações usada neste repositório. Os degraus de baixo pegam erros de código, como uma
conversão de unidade errada ou um resultado que mudou. Os de cima pegam premissas erradas sobre o conteúdo de um arquivo
ou de outro produto.*

## 2. O fluxo de trabalho do repositório

O FINN_SC tem duas rotas (Figura 7). A rota A baixa os arquivos do FINN no NSF NCAR e monta os registros de Santa
Catarina (`python/00` a `02` e `06`). A rota B parte dos registros arquivados (`data/derived/finn_sc_records_2003_2025.csv.gz`)
e das tabelas externas de `data/external/` e recalcula todas as tabelas, estatísticas e figuras
(`python/run_analysis.py`). Os notebooks de Earth Engine de `gee/` geraram as tabelas externas, e os de `notebooks/`
comparam os registros do FINN_SC com outros produtos.

![Figura 7](lab_notebook/fig/fig07_workflow_pt.svg)

*Figura 7. Insumos, rotas, resultados e verificações.*

```bash
python python/run_analysis.py --no-r                   # rota B sem R
python -m pytest -q tests                              # esperado: 96 passed
python tools/verify_manifest.py                        # esperado: 107 files: OK 107
python python/analysis/a09_emission_factor_check.py    # cada script da rota B também roda sozinho
```

O `tools/verify_manifest.py` compara os seus resultados com as cópias publicadas por SHA-256
(`results/MANIFEST.sha256`).

Os notebooks `notebooks/FINN_SC_Python.ipynb` e `notebooks/FINN_SC_R.ipynb` percorrem a rota A passo a passo. A célula
"0b. Choose the FINN product" lista os produtos por período e seleciona, com `USE_NRT`, os arquivos diários NRT do
FINN v2.5.1 MODIS+VIIRS para qualquer ano a partir de 2024, inclusive o ano corrente.

## 3. Registros do caderno

Cada registro tem as mesmas cinco partes, com a pergunta, o que foi feito, como repetir, o que mostrou e como ler.

### Registro 1. As unidades do FINN são as do README?

**Pergunta.** O README que o NSF NCAR distribui com o FINN v2.5 dá as espécies gasosas em mol dia⁻¹. Todos os campos dos
arquivos estão em mols?

**O que foi feito.** Para cada registro, o fator de emissão implícito no arquivo (massa da espécie dividida pela
biomassa queimada, a partir dos campos `AREA` e `BMASS`) foi comparado com a Tabela 4 de Wiedinmyer et al. (2023),
espécie por espécie e tipo de vegetação por tipo de vegetação.

**Como repetir.** `python python/analysis/a09_emission_factor_check.py`

**O que mostrou.** Com a conversão usada pelo FINN_SC (gases em mol dia⁻¹, com `NOXasNO`, `NMOC` e `NMHC` lidos em
kg dia⁻¹), as medianas dos fatores implícitos ficam entre 0,9986 e 1,0026 vez os publicados
nos 66 pares de espécie e vegetação verificados (`results/tables/emission_factor_check.csv`). Lidos como mols,
o `NOXasNO` ficaria cerca de 33 vezes baixo demais e o `NMHC` cerca de 14 vezes (README deste repositório).

**Como ler.** Os arquivos são coerentes entre si, e a unidade do README está errada para três campos agregados. O
`python/finn_sc/convert_units.py` trata esses campos como massas.

### Registro 2. O que é um fogo, e o que se conta?

**Pergunta.** Um arquivo do FINN tem uma linha por pedaço de polígono queimado. Que unidade o inventário deve contar, e
o que fazer com lugares quentes em muitos dias por outros motivos?

**O que foi feito.** Registros, detecções (dia + `FIREID`) e eventos de fogo (dia + `POLYID`) foram contados para cada
ano e produto. Locais com detecções em 16 ou mais dias de um ano civil num raio de 1 km (o critério do produto MODIS;
Giglio et al., 2021) foram marcados como fontes de calor persistentes, retirados das contagens e dos mapas e mantidos nos
totais de emissão.

**Como repetir.** `python python/analysis/a01_events_screening.py`

**O que mostrou.** Em 2025, 8.581 registros, 5.489 detecções, 5.160 eventos e
5.121 eventos triados. De 2012 a 2025, a triagem retirou de 0 a 61
eventos por ano, com o máximo em 2021 (`results/tables/state_counts.csv`). A Figura 2 mostra quanto a
escolha da unidade muda a contagem.

**Como ler.** O evento de fogo é a unidade do FINN mais próxima de "um fogo". Contar registros inflaria a contagem de
2025 em cerca de dois terços.

### Registro 3. Como a atividade de fogo variou de 2012 a 2025?

**Pergunta.** Há tendência, e quanto pesa o sensor do satélite?

**O que foi feito.** Séries anuais de eventos triados, área do FINN e emissões para MODIS+VIIRS (o produto principal) e
só MODIS, testes de Mann–Kendall com inclinação de Sen e razões entre os dois produtos ano a ano.

**Como repetir.** `python python/analysis/a02_series_trends.py`

**O que mostrou.** Os eventos triados variaram de 3.549 (2015) a 8.296
(2016), sem tendência monotônica (Mann–Kendall com p ≥ 0,58 para eventos, área,
CO₂ e MP₂,₅ em 2012–2025; `results/tables/mann_kendall.csv`). O VIIRS multiplicou os eventos por 3,6 a
4,8 e elevou o CO₂ em 39,6% a 56,2% em 2012–2021
(FINN v2.5; `results/tables/viirs_effect.csv`).

![Figura 8](../results/figures/Fig02_annual_series.png)

*Figura 8. Séries anuais de 2003 a 2025 (`results/figures/Fig02_annual_series.png`, desenhada por
`python/analysis/a10_figures.py`).*

**Como ler.** A atividade de fogo muda de um ano para outro sem direção clara. A escolha do sensor multiplica a
contagem de eventos por cerca de quatro, mais que a variação entre anos (a maior contagem é 2,3
vezes a menor), e por isso valores só MODIS e MODIS+VIIRS devem ficar em séries separadas.

### Registro 4. Onde a queima se concentra?

**Pergunta.** Quais municípios e mesorregiões concentram os fogos e as emissões?

**O que foi feito.** Cada evento foi atribuído ao município com a maior parte da sua área (malha do IBGE de 2024), e
eventos e emissões foram somados por município e por mesorregião. Os eventos de 2025 também foram mapeados como
densidade de kernel.

**Como repetir.** `python python/analysis/a03_municipal_mesoregion.py`; com R, `Rscript R/analysis/kde_events.R`

**O que mostrou.** Em 2025, a mesorregião Serrana emitiu 46,5% do CO₂ do Estado, e Serrana e Oeste
Catarinense juntas, 72,9% (`results/tables/mesoregion_2025.csv`). A Serrana tem
97,7% dos campos do Estado, e o Oeste Catarinense 45,3% das lavouras
temporárias (MapBiomas 2019; `results/tables/landcover2019_mesoregion.csv`).

![Figura 9](../results/figures/Fig03_events_municipal_2025.png)

*Figura 9. Eventos de fogo por município em 2025 (`results/figures/Fig03_events_municipal_2025.png`).*

**Como ler.** A queima se concentra nos campos de altitude da Serrana e nas áreas agrícolas do oeste.

### Registro 5. A área do FINN é realista?

**Pergunta.** A área do FINN vem de áreas fixas por pixel. Como ela se compara com as cicatrizes mapeadas em imagens?

**O que foi feito.** As áreas anuais e municipais do FINN foram comparadas com o MapBiomas Fogo (Coleção 4) e com o
MODIS MCD64A1 (500 m), ambos somados por município no Google Earth Engine (`gee/mapbiomas_fogo_col4_municipal.js`,
`gee/mcd64a1_municipal_2012_2024.ipynb`).

**Como repetir.** `python python/analysis/a05_mapbiomas_comparison.py` e
`python python/analysis/a12_gee_review_outputs.py`; para refazer a parte de Earth Engine, veja a seção "Google Colab e
Earth Engine" do README.

**O que mostrou.** Razões medianas de 17,2 (MapBiomas) e 34,4 (MCD64A1), com séries
anuais do FINN e do MapBiomas que andam juntas (r = 0,77; seção 1.3).

**Como ler.** A área do FINN resulta de uma contagem de detecções vezes uma área fixa e funciona como índice de
atividade de fogo, sem equivaler à área queimada em km². As variações entre anos seguem as cicatrizes mapeadas melhor que
os totais.

### Registro 6. O clima explica as diferenças entre anos?

**Pergunta.** Os anos com mais fogo são os mais secos?

**O que foi feito.** Na estação de queimadas (julho a novembro), a precipitação (soma), a umidade do solo, a
temperatura e o déficit de pressão de vapor (médias) do ERA5-Land e o Índice Oceânico do Niño foram correlacionados com
eventos, área do FINN e CO₂ (Spearman, correção de Holm, n = 14 anos; insumos gerados por
`gee/era5land_oni_fire_season.py`).

**Como repetir.** `python python/analysis/a06_climate_drivers.py`

**O que mostrou.** Estações mais chuvosas tiveram menos eventos (ρ = −0,68) e menos área do FINN e CO₂
(ρ = −0,71), com p ajustado por Holm de 0,022 a 0,035
(`results/tables/climate_correlations.csv`).

**Como ler.** O clima molda as diferenças entre anos. Com 14 anos, só associações fortes podem ser detectadas.

### Registro 7. Quais paisagens queimam de novo e de novo?

**Pergunta.** O fogo se espalha por todas as coberturas da terra ou volta aos mesmos lugares?

**O que foi feito.** As frações de cobertura da terra do MapBiomas nos 295 municípios
(`gee/mapbiomas_lulc_fractions_all295.ipynb`) foram correlacionadas com a densidade de eventos. A recorrência foi contada
numa grade de 2 km como o número de anos de 2012 a 2025 com pelo menos um evento, segundo a cobertura que domina cada
célula.

**Como repetir.** `python python/analysis/a07_landcover.py` e `python python/analysis/a13_recurrence_landcover.py`

**O que mostrou.** A densidade de eventos subiu com a fração de silvicultura (ρ = 0,42) e caiu com a de
floresta (ρ = −0,25) (`results/tables/landcover_spearman.csv`). Entre as células dominadas por campo,
53,6% tiveram eventos em 7 ou mais dos 14 anos, contra 4,0% das dominadas por
floresta (`results/tables/recurrence_by_landcover.csv`).

**Como ler.** Na maioria das células dominadas por campo, o fogo volta em pelo menos metade dos anos, frequência rara
nas células dominadas por floresta.

### Registro 8. Como as versões do FINN se comparam, e o inventário estadual de 2020 confere?

**Pergunta.** O inventário estadual anterior, de 2020 (LCQAR, 2022), usou o FINN v1.5. O FINN_SC o reproduz, e por que o
FINN v2.5 dá outro total?

**O que foi feito.** Os registros do FINN v1.5 de 2020 dentro do Estado foram comparados com os valores do relatório do
LCQAR. As continuações do dia seguinte do FINN v1.5 (cada detecção MODIS entre cerca de 30° N e 30° S repetida no dia
seguinte com metade das emissões, salvo nova detecção; Wiedinmyer et al., 2011) foram identificadas de 2002 a
2020.

**Como repetir.** `python python/analysis/a17_v72_review.py` e `python python/analysis/a20_finn15_correction.py` (as
docstrings listam os insumos do FINN v1.5).

**O que mostrou.** Os registros do FINN v1.5 de 2020 somam 12,88 Mt de CO₂, contra 12,91
Mt no relatório do LCQAR (`data/external/legacy_finn15_lcqar_2020.csv`). As continuações do dia seguinte respondem por
27,0% a 32,4% do CO₂ anual do FINN v1.5 (`results/tables/finn15_2002_2020_correction.csv`).
O FINN v2.5 MODIS+VIIRS dá 6,63 Mt em 2020 (`results/tables/series_state_all_products.csv`).

**Como ler.** O FINN_SC reproduz o inventário anterior quando usa a mesma versão do FINN, e a distância para o FINN v2.5
reflete a versão do modelo e a fonte de detecção.

### Registro 9. Outro inventário feito com o FINN concorda?

**Pergunta.** O BRAIN (Hoinaski et al., 2024) distribui emissões de fogo baseadas no FINN para a modelagem da qualidade
do ar no Brasil. Como essas emissões se comparam com o FINN_SC?

**O que foi feito.** Os arquivos diários de fogo do BRAIN de 2019 e 2020 e os registros do FINN_SC foram postos na mesma
grade de 4 km, e totais, dias, células e municípios foram comparados (`notebooks/BRAIN_FINN_comparison_SC.ipynb`,
executado pelos autores no Colab com `YEAR = 2019` e `YEAR = 2020`; verificação por célula e dia em
`tools/brain_cells_and_finn15_check.py`).

**Como repetir.** Abra o notebook no Colab, defina `YEAR` e rode todas as células.

**O que mostrou.** Em 2019, o BRAIN é igual ao arquivo anual do FINN v1.5 vezes 1,01 em
7.474 de 7.474 células-dia (`results/brain_2019/tables/processing_checks.csv`). Para o Estado
inteiro, o FINN_SC (FINN v2.5 MODIS+VIIRS) dá 0,61 (2019) e 0,69 (2020) vez o CO do
BRAIN, e as ordens municipais concordam (ρ de Spearman = 0,90 e 0,91;
`results/brain_2019/tables/`, `results/brain_2020/tables/`).

**Como ler.** A comparação mede a mudança de versão do FINN e de fonte de detecção. Ela mostra coerência entre versões
do FINN e fica aquém de uma validação independente.

### Registro 10. Os valores de 2024 e 2025 são finais?

**Pergunta.** O FINN_SC usou arquivos NRT em 2024 e 2025. Eles foram lidos corretamente, estão completos, e quanto
diferem as emissões finais?

**O que foi feito.** Dois notebooks de `notebooks/finn_check/` foram executados pelos autores no Colab em 17 de novembro
de 2026 (Figura 10). O primeiro refaz os registros de 2024 e 2025 a partir dos 689 arquivos diários NRT e
os compara, registro a registro, com o FINN_SC. O segundo lê as grades finais de 0,1° do FINNv2.9.1 no NCAR GDEX
(conjunto d312009), verifica a rota em grade contra o FINN_SC de 2012 a 2023 (seção 1.5) e compara os produtos nas
células internas.

**Como repetir.** Abra cada notebook no Colab. Os insumos e as listas de download do GDEX estão descritos em
[`notebooks/finn_check/README.md`](../notebooks/finn_check/README.md).

**O que mostrou.**

- O processamento é exato, com 17.567 registros refeitos (8.986 em 2024 e 8.581 em 2025) e
  diferença zero (`results/FINN_check/out/yearly_vs_FINN_SC.csv`).
- Faltam arquivos NRT para 40 dias de 2024 e 2 de 2025 (Figura 4).
- Nas células internas, o FINNv2.9.1 põe 15,0% do seu CO₂ de 2024 nos dias sem arquivo e, nos demais dias,
  dá 0,813 (2024) e 0,834 (2025) vez o CO₂ NRT
  (`results/FINN_check/out_v291/gridded_yearly_2024_2025.csv`). Pelos demais anos, esperavam-se 20,9%
  nessas datas (intervalo interquartil de 12,1% a 23,8%;
  `results/FINN_check/gap_analysis/gap_summary.csv`).
- O CO₂ do Estado fica em 3,542 Mt (2024) e 2,992 Mt (2025) com o FINNv2.9.1, contra
  3,677 e 3,555 Mt no FINN_SC, e a variação de 2024 para 2025 passa a
  −15,5% em vez de −3,3%.
- De janeiro a abril de 2024, os arquivos finais do FINN v2.5.1 deram 0,864 vez o CO₂ NRT (mesmo código,
  detecções finais), e o FINNv2.9.1 deu 0,844 vez o v2.5.1 final
  (`results/FINN_check/out_v291/gridded_jan_apr_2024_three_products.csv`).
- O padrão espacial se mantém, com a Serrana em 46,5% do CO₂ de 2025 nos arquivos NRT e
  47,4% com o FINNv2.9.1 (`results/FINN_check/out_v291/gridded_mesoregion_2024_2025.csv`).

![Figura 10](lab_notebook/fig/fig08_logic_2024_2025_pt.svg)

*Figura 10. O raciocínio da verificação de 2024 e 2025, teste a teste.*

![Figura 11](../results/FINN_check/out_v291/gridded_series_CO2.png)

*Figura 11. CO₂ do Estado por ano a partir dos registros do FINN_SC (arquivos NRT em 2024 e 2025) e das grades finais
(FINN v2.5, e FINNv2.9.1 em 2024 e 2025), com células ponderadas pela área dentro do Estado (rótulos em inglês;
`results/FINN_check/out_v291/gridded_series_CO2.png`).*

**Como ler.** Dois erros puxam em sentidos opostos em 2024. Os dias faltantes retiram emissões, e nos demais dias os
arquivos NRT dão mais CO₂ que os finais. Em 2025 só o segundo erro age. Os manuscritos e o relatório mantêm os valores
NRT e tratam 2024 e 2025 como provisórios.

**Atualização de 18 de novembro de 2026.** O FINNv2.9.1, divulgado em 2026 depois do download dos arquivos NRT (os de
2024 em 30 de maio de 2025), também traz arquivos por fogo, em um arquivo `.tgz` por ano, sensor e especiação no GDEX
(`<ano>_eachfire_modisviirs/FINNv2.9.1_modvrs_{MOZART,SAPRC,base_FRP}_<ano>.tgz`). O segundo notebook agora consegue
usar esses arquivos na rota por fogo. Ele foi testado com dados sintéticos, e recalcular eventos, área e valores
municipais de 2024 e 2025 com esses arquivos fica para trabalhos futuros
([`finn_2024_2025_check.pt-BR.md`](finn_2024_2025_check.pt-BR.md)).

## 4. O que segue em aberto

- Ler os arquivos compactados por fogo do FINNv2.9.1 com o notebook atualizado, recalcular detecções, eventos, área e
  valores municipais de 2024 e 2025 e decidir se a série continua com o FINNv2.9.1, depois de compará-lo ao FINN v2.5
  onde os dois existem.
- Obter MP₂,₅, OC e BC do FINNv2.9.1 em unidades de massa (as grades estão em moléculas cm⁻² s⁻¹, sem massa molar).
- Medir o efeito do código FINNv2.9.1 numa estação de queimadas completa (até agora só de janeiro a abril de 2024) e
  examinar o FINNv2.6 (janeiro a abril de 2024, fatores de emissão da base NEIVA) e as pastas `2024_FINNv2.7/` e
  `FINN2.9/` da pasta ACOM do NCAR.
- Validar as estimativas de forma independente, com inventários baseados em outros modelos e com observações de
  qualidade do ar (registro 9).
- Em regiões entre cerca de 23,5° N e 23,5° S, o FINN v2.5 conta os fogos por dois dias, e as contagens deste código
  incluem essas repetições (README).

## 5. Glossário

| Termo | Significado |
|---|---|
| FINN | Fire INventory from NCAR, modelo que transforma detecções de fogo por satélite em emissões diárias de cada fogo |
| MODIS, VIIRS | Sensores de satélite que detectam fogo ativo; os pixels do VIIRS (375 m) são menores que os do MODIS (1 km) |
| Registro | Uma linha de um arquivo do FINN, o pedaço de um polígono em um tipo de vegetação |
| Detecção | Um pixel quente em um dia (dia + `FIREID`) |
| Evento de fogo | O polígono diário do FINN (dia + `POLYID`), atribuído ao município com a maior parte da sua área |
| Fonte de calor persistente | Local com detecções em 16 ou mais dias de um ano num raio de 1 km, retirado das contagens e dos mapas |
| NRT | Arquivos em tempo quase real, feitos em poucos dias com detecções provisórias |
| FINNv2.9.1 | O código usado pelo NCAR nas emissões finais de 2024 e 2025 divulgadas em 2026 |
| Arquivo em grade | Emissões somadas numa grade regular (aqui de 0,1°) em vez de listadas fogo a fogo |
| Célula interna | Célula da grade inteiramente dentro do Estado |
| Fator de emissão | Gramas de uma espécie liberados por quilograma de biomassa queimada, por tipo de vegetação |
| Rota A, rota B | Refazer os registros a partir dos arquivos brutos do FINN (A); reproduzir os resultados a partir dos registros arquivados (B) |

## 6. Fontes

Arquivos do repositório: `README.pt-BR.md`, `CHANGELOG.md`, [`results_map.pt-BR.md`](results_map.pt-BR.md),
[`finn_2024_2025_check.pt-BR.md`](finn_2024_2025_check.pt-BR.md), as tabelas de `results/tables/`, `results/FINN_check/`,
`results/brain_2019/`, `results/brain_2020/` e `data/external/legacy_finn15_lcqar_2020.csv`. As referências completas
estão em [`REFERENCES.md`](../REFERENCES.md).

- Giglio, L., Schroeder, W., Hall, J. V., and Justice, C. O. (2021). MODIS Collection 6 and Collection 6.1 Active Fire
  Product User's Guide, version 1.0.
- Hoinaski, L., Will, R., and Ribeiro, C. B. (2024). Brazilian Atmospheric Inventories – BRAIN: a comprehensive database
  of air quality in Brazil. *Earth System Science Data*, 16(5), 2385–2405. https://doi.org/10.5194/essd-16-2385-2024
- Wiedinmyer, C., Akagi, S. K., Yokelson, R. J., Emmons, L. K., Al-Saadi, J. A., Orlando, J. J., and Soja, A. J. (2011).
  The Fire INventory from NCAR (FINN). *Geoscientific Model Development*, 4(3), 625–641.
  https://doi.org/10.5194/gmd-4-625-2011
- Wiedinmyer, C., et al. (2023). The Fire Inventory from NCAR version 2.5. *Geoscientific Model Development*, 16(13),
  3873–3891. https://doi.org/10.5194/gmd-16-3873-2023
- LCQAR (2022), relatório do inventário estadual de 2020; os valores estão transcritos, com a tabela de origem, em
  `data/external/legacy_finn15_lcqar_2020.csv`.
- NCAR ACOM, README de https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/, e página "Emissions for 2024-2025" da
  wiki do FINN (L. Emmons, atualizada em 30 de outubro de 2026), como citados em
  [`finn_2024_2025_check.pt-BR.md`](finn_2024_2025_check.pt-BR.md).
