# 2024 e 2025: arquivos em tempo quase real e emissões finais do FINNv2.9.1

Verificação de 17 de novembro de 2026, atualizada em 18 de novembro de 2026 quanto aos arquivos compactados do
FINNv2.9.1 por registro de fogo (seção "Atualização de 18 de novembro de 2026"). Notebooks em `notebooks/finn_check/`; resultados em `results/FINN_check/`.
As tabelas, os logs e o manifesto do pipeline não mudaram, porque nenhum código do pipeline foi alterado.

## Motivo

Os registros de 2024 e 2025 do FINN_SC vêm dos arquivos diários em tempo quase real (NRT) do FINN v2.5.1
(`FINNv2.5.1_modvrs_nrt_GEOSCHEM_AAAAMMDD.txt.gz`, https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/). Os
arquivos de 2024 foram baixados em 30 de maio de 2025. Em novembro de 2026, a página "Emissions for 2024-2025" da wiki do FINN (L. Emmons, atualizada em 30 out. 2026) anunciou
emissões de 2024 e 2025 calculadas com detecções finais pelo código FINNv2.9.1, "very similar to FINNv2.5", em arquivos
de texto e netCDF de 0,1° no NCAR GDEX (conjunto d312009). Um revisor (P. Teles, 12 nov. 2026) também lembrou que havia
arquivos finais de janeiro a abril de 2024, registrados no README da pasta do NCAR em 22 de março de 2025, antes do
download dos arquivos NRT de 2024. Daí três perguntas:

1. O FINN_SC processou corretamente os arquivos NRT?
2. Os arquivos NRT estão completos?
3. Quanto diferem as emissões finais?

## O que foi executado

| Notebook | Onde rodou | O que faz |
|---|---|---|
| `FINN_2024_2025_check_colab.ipynb` (gerador `build_nb.py`) | Google Colab, J. C. S. Silva, 17 nov. 2026; cópia executada `FINN_2024_2025_check_colab_executed.ipynb` | Lista as pastas NRT do NCAR, baixa todos os arquivos diários de 2024 e 2025, refaz os registros de Santa Catarina com as regras do FINN_SC (unidades, ponto em polígono, detecções, eventos, triagem) e os compara, registro a registro, com `data/derived/finn_sc_records_2003_2025.csv.gz`; lê os arquivos finais de janeiro a abril de 2024 (`2024_FINNv2final/eachfire_txt/`) |
| `FINN_2024_2025_NRT_vs_v291_colab.ipynb` (gerador `build_nb3.py`) | Google Colab, J. C. S. Silva, 17 nov. 2026 (23h19); cópia executada `FINN_2024_2025_NRT_vs_v291_colab_executed.ipynb` | Lê as grades diárias de 0,1° do FINNv2.9.1 de 2024 e 2025 e as grades de CO2 do FINN v2.5 de 2012 a 2023 no GDEX (listas de download geradas na página do GDEX por J. C. S. Silva); põe os registros NRT e os finais do v2.5.1 nas mesmas células; compara os produtos nas 753 células inteiramente contidas no Estado |
| `results/FINN_check/gap_analysis/gap_2024_2025.py` | Claude, 17 nov. 2026, sobre `out/nrt_coverage.csv` e os registros do FINN_SC | Fração dos totais anuais dos demais anos (2012 a 2023 e 2025) nas datas que faltam em 2024 |
| `tests/` desta pasta (`make_data.py`, `make_nc.py`, `make_tgz.py`, `run_nb.py`, logs) | Claude, sem internet, com árvores sintéticas do NCAR e do GDEX servidas em porta HTTP local | Roda todas as células de código do notebook em dados sintéticos com resposta conhecida antes da execução real; os números desses logs são sintéticos e não são resultados |

Conversão das grades: valor (moléculas cm⁻² s⁻¹) × área da célula (cm²) × 86.400 s ÷ número de Avogadro × massa molar.
Os totais estaduais ponderam cada célula pela fração da sua área dentro do Estado (projeção cônica equivalente de Albers
para a América do Sul; 95.891 km² no total), e os mesorregionais, pela fração dentro de cada mesorregião.

## Resultados

**1. O processamento está exato.** Os 689 arquivos diários NRT reconstroem os 17.567 registros de 2024 (8.986) e 2025
(8.581) usados pelo FINN_SC, sem registro de um só lado e com diferença zero em todas as contagens e espécies
(`out/yearly_vs_FINN_SC.csv`; `records_only_*.csv` vazios). O DAY de cada registro é igual à data do seu arquivo.

**2. Os arquivos NRT estão incompletos.** Faltam arquivos NRT para 40 dias de 2024 (24 de fevereiro; 9 a 18 de julho;
25 de julho a 1º de agosto; 7 a 9 de agosto; 9 a 15 e 26 a 30 de setembro; 4 a 9 de novembro) e para 2 dias de 2025
(29 de abril; 14 de novembro) (`out/nrt_coverage.csv`, coluna `locations` vazia). O README da pasta do NCAR registrou
em 30 de janeiro de 2025 que as emissões NRT do FINNv2.5 tinham ficado algum tempo sem ser produzidas, sem listar os
dias. O baixador em Python do FINN_SC imprime `skipped (not available / too small)` para esses arquivos e segue, e por
isso a lacuna não aparecia nas tabelas.

**3. As emissões finais diferem.** Nas 753 células internas (90,2% do CO2 NRT de 2024 e 90,9% do de 2025):

| Grandeza | 2024 | 2025 |
|---|---|---|
| Fração do CO2 do FINNv2.9.1 nos dias sem arquivo NRT | 15,0% | 0,9% |
| FINNv2.9.1 / NRT, CO2, dias com arquivo NRT | 0,813 | 0,834 |
| FINNv2.9.1 / NRT, CO2, todos os dias | 0,957 | 0,842 |
| CO2 do Estado, NRT (FINN_SC) | 3,677 Mt | 3,555 Mt |
| CO2 do Estado, FINNv2.9.1 (células ponderadas pela área) | 3,542 Mt | 2,992 Mt |
| CO do Estado, NRT / FINNv2.9.1 | 231,7 / 219,6 mil t | 226,4 / 189,2 mil t |
| Variação do CO2 em relação ao ano anterior, NRT / grades | +10,6% / +6,2%* | −3,3% / −15,5% |
| Participação da Serrana no CO2, NRT / FINNv2.9.1 | 50,1% / 49,2% | 46,5% / 47,4% |

\* Grade do FINN v2.5 em 2023 e do FINNv2.9.1 em 2024.

Antes da leitura das grades, a fração do CO2 de 2024 esperada nas 40 datas faltantes foi estimada com os demais anos:
mediana de 20,9% e intervalo interquartil de 12,1% a 23,8% (`gap_analysis/gap_summary.csv`). Os 15,0% medidos ficam
dentro desse intervalo.

**Exatidão da rota em grade.** De 2012 a 2023, o CO2 das grades do FINN v2.5 nas células internas correspondeu a 1,000
a 1,003 vez o dos registros do FINN_SC nas mesmas células, e os totais estaduais ponderados, a 0,995 a 1,014 vez os
totais do FINN_SC (`out_v291/gridded_check_2012_2023.csv`).

**Janeiro a abril de 2024, três produtos** (células internas, dias com arquivo NRT): final v2.5.1 / NRT = 0,864 (efeito
das detecções finais com o mesmo código); FINNv2.9.1 / final v2.5.1 = 0,844 (efeito do código); FINNv2.9.1 / NRT =
0,730 (`out_v291/gridded_jan_apr_2024_three_products.csv`). Como registros atribuídos aos municípios, final / NRT =
0,874 (`out/final_vs_nrt_2024_jan_apr.csv`).

## Consequência para os produtos

Os valores de 2024 e 2025 do artigo (v8.1), do Material Suplementar (v3.9.1, seção S26), da versão ES&T (v8.1, seção
S27 da SI) e do relatório do inventário (Rev 08, seção 3.7) continuam baseados nos arquivos NRT e passam a ser
apresentados como provisórios, com as comparações acima registradas como limitação. A série de 2012 a 2023 não muda.

## Atualização de 18 de novembro de 2026: arquivos compactados do FINNv2.9.1

O FINNv2.9.1 foi divulgado em 2026, depois do download dos arquivos NRT usados pelo FINN_SC (os de 2024 em 30 de maio
de 2025). A comparação de 17 de novembro de 2026 usou as grades (rota G). A listagem das pastas do GDEX salva nessa
execução (`results/FINN_check/out_v291/gdex_catalog.csv`) mostra que os arquivos por registro de fogo do FINNv2.9.1 de
2024 e 2025 são distribuídos em um arquivo `.tgz` por ano, sensor e especiação, sem versão GEOS-Chem:

```
2024_eachfire_modisviirs/FINNv2.9.1_modvrs_MOZART_2024.tgz
2024_eachfire_modisviirs/FINNv2.9.1_modvrs_SAPRC_2024.tgz
2024_eachfire_modisviirs/FINNv2.9.1_modvrs_base_FRP_2024.tgz
2024_eachfire_modis/FINNv2.9.1_mod_{MOZART,SAPRC,base_FRP}_2024.tgz
2025_eachfire_modisviirs/, 2025_eachfire_modis/   os mesmos nomes para 2025
```

Na pasta NRT do NCAR, os arquivos com o rótulo `base_FRP` trazem as emissões que independem da especiação de COV (CO,
CO2, NO, aerossóis) e a potência radiativa do fogo (registro do README de 1º de janeiro de 2024). O conteúdo dos arquivos
compactados do FINNv2.9.1 ainda não foi examinado.

`build_nb3.py` e `FINN_2024_2025_NRT_vs_v291_colab.ipynb` foram ampliados em 18 de novembro de 2026 para que a rota T
(registros por fogo) use esses arquivos compactados; a versão de 17 de novembro tratava arquivos por fogo com nomes
`.txt` ou `.txt.gz`. O notebook passa a
tratar nomes `.tgz`, `.tar.gz` e `.tar` como arquivos anuais, baixa cada arquivo compactado, extrai os membros `.txt`,
`.txt.gz`, `.csv` e `.csv.gz` (ignora membros com caminho absoluto ou `..`), lê esses membros como os demais arquivos de
texto e apaga o arquivo compactado e os extraídos, a menos que `KEEP_RAW = True`. Usa uma única especiação, na ordem
GEOS-Chem, `base_FRP`, MOZART e SAPRC, e lista e deixa de fora das comparações as espécies ausentes. A cópia executada de
17 de novembro guarda o código e os resultados daquela execução.

O notebook atualizado foi testado apenas sem internet (`tests/make_tgz.py`, `tests/run_dl_tgz.log`,
`tests/run_reuse_tgz.log`). Com arquivos compactados sintéticos (um membro anual em 2024, doze membros mensais em gzip em
2025, sem NMOC), a rota T leu os arquivos `base_FRP`, apontou a falta de NMOC e deu, para o CO2 de 2024 em todos os dias,
razão de 1,223 em relação ao NRT, contra 1,222 na rota G. Os caminhos com download e com reaproveitamento dos registros
NRT deram os mesmos resultados. Esses números são sintéticos. Os resultados do FINNv2.9.1 por registro de fogo para
Santa Catarina virão de uma execução deste notebook sobre os arquivos do GDEX.

## Pontos sem verificação (trabalhos futuros)

- Detecções, eventos, área queimada e valores municipais de 2024 e 2025 com o FINNv2.9.1: dependem dos arquivos
  compactados por registro de fogo (ver a atualização acima), porque as grades contêm apenas emissões.
- MP2,5, OC e BC do FINNv2.9.1: as grades estão em moléculas cm⁻² s⁻¹, sem massa molar.
- Efeito do código em uma estação de queimadas completa (medido apenas de janeiro a abril de 2024).
- `2024_FINNv2.6/` (janeiro a abril de 2024, fatores de emissão atualizados a partir da base NEIVA; registro do README
  de 16 set. 2025).
- Para continuar a série com o FINNv2.9.1: rodar o notebook atualizado sobre os arquivos do GDEX, rodar `python/finn_sc`
  sobre os arquivos de texto extraídos com um novo rótulo de versão e comparar o FINNv2.9.1 ao FINN v2.5 em um período
  coberto pelos dois (nos arquivos listados em 17 de novembro de 2026, janeiro a abril de 2024, pelos arquivos finais do
  v2.5.1).
- A pasta ACOM do NCAR listada em 18 de novembro de 2026 também tem `2024_FINNv2.7/` e `FINN2.9/`. O README da pasta
  não tem registro sobre elas, e o conteúdo não foi examinado.

## Arquivos

Estrutura igual à da versão em inglês (`docs/finn_2024_2025_check.md`, seção "Files").
