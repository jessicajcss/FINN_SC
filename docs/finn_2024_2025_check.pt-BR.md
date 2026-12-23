# 2024 e 2025: arquivos em tempo quase real, dias sem arquivo e arquivos finais de janeiro a abril de 2024

Verificação de 17 de novembro de 2026, editada em 10 de dezembro de 2026. Notebook em `notebooks/finn_check/` e
resultados em `results/FINN_check/`. As tabelas, os logs e o manifesto do pipeline ficaram iguais, porque nenhum código
do pipeline foi alterado.

## Motivo

Os registros de 2024 e 2025 do FINN_SC vêm dos arquivos diários em tempo quase real (NRT) do FINN v2.5.1
(`FINNv2.5.1_modvrs_nrt_GEOSCHEM_AAAAMMDD.txt.gz`, https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/). Os
arquivos de 2024 foram baixados em 30 de maio de 2025. Um revisor (P. Teles, 12 nov. 2026) lembrou que havia arquivos
finais de janeiro a abril de 2024, registrados no README da pasta do NCAR em 22 de março de 2025, antes do download dos
arquivos NRT de 2024. Daí três perguntas:

1. O FINN_SC processou corretamente os arquivos NRT?
2. Os arquivos NRT estão completos?
3. Quanto diferem os arquivos finais de janeiro a abril de 2024?

## O que foi executado

| Notebook ou script | Onde rodou | O que faz |
|---|---|---|
| `FINN_2024_2025_check_colab.ipynb` (gerador `build_nb.py`) | Google Colab, J. C. S. Silva, 17 nov. 2026; cópia executada `FINN_2024_2025_check_colab_executed.ipynb` | Lista as pastas NRT do NCAR, baixa todos os arquivos diários de 2024 e 2025, refaz os registros de Santa Catarina com as regras do FINN_SC (unidades, ponto em polígono, detecções, eventos, triagem) e os compara, registro a registro, com `data/derived/finn_sc_records_2003_2025.csv.gz`; lê os arquivos finais de janeiro a abril de 2024 (`2024_FINNv2final/eachfire_txt/`) |
| `results/FINN_check/gap_analysis/gap_2024_2025.py` | 17 nov. 2026, sobre `out/nrt_coverage.csv` e os registros do FINN_SC | Fração dos totais anuais dos demais anos (2012 a 2023 e 2025) nas datas que faltam em 2024 |
| `python/analysis/a21_v9_nrt_gaps.py` | 18 nov. 2026 (editado em 10 dez. 2026) | Dias sem arquivo por mês, totais esperados com esses dias preenchidos, variações de 2023 a 2025, testes de tendência e razões de janeiro a abril de 2024 (`results/FINN_check/v9_analysis/`) |

## Resultados

**1. O processamento está exato.** Os 689 arquivos diários NRT reconstroem os 17.567 registros de 2024 (8.986) e 2025
(8.581) usados pelo FINN_SC, sem registro de um só lado e com diferença zero em todas as contagens e espécies
(`out/yearly_vs_FINN_SC.csv`; `records_only_*.csv` vazios). O DAY de cada registro é igual à data do seu arquivo.

**2. Os arquivos NRT estão incompletos.** Faltam arquivos NRT para 40 dias de 2024 (24 de fevereiro; 9 a 18 de julho;
25 de julho a 1º de agosto; 7 a 9 de agosto; 9 a 15 e 26 a 30 de setembro; 4 a 9 de novembro) e para 2 dias de 2025
(29 de abril; 14 de novembro) (`out/nrt_coverage.csv`, coluna `locations` vazia). O README da pasta do NCAR registrou
em 30 de janeiro de 2025 que as emissões NRT do FINNv2.5 tinham ficado algum tempo sem ser produzidas, sem listar os
dias. O baixador em Python do FINN_SC imprime `skipped (not available / too small)` para esses arquivos e segue, e por
isso a lacuna não aparecia nas tabelas. Pelos demais anos, a mediana do CO2 de 2024 esperada nas 40 datas sem arquivo é
de 20,9% (intervalo interquartil de 12,1% a 23,8%; `gap_analysis/gap_summary.csv`). Os totais esperados com esses dias
preenchidos estão em `v9_analysis/expected_totals_2024_2025.csv`.

**3. Os arquivos finais de janeiro a abril de 2024 dão menos.** Os arquivos finais do FINN v2.5.1 de janeiro a abril de
2024 (mesma versão do modelo, detecções finais), processados como os NRT e atribuídos ao Estado, deram 0,874 vez o CO2
NRT, 0,950 vez as detecções, 0,942 vez os eventos e 0,925 vez a área. Mês a mês, o CO2 ficou em 0,81, 0,81, 0,86 e
0,96 vez o NRT (`out/final_vs_nrt_2024_jan_apr.csv`; `v9_analysis/jan_apr_2024_final_over_nrt_records.csv`).

**Arquivos do FINN v2.5 em grade.** No mesmo dia, um segundo notebook dos autores no Colab, que não está neste
repositório, pôs os registros do FINN_SC nas células de 0,1° dos arquivos finais em grade do FINN v2.5 de 2012 a 2023.
Nas 753 células inteiramente contidas no Estado, o CO2 em grade ficou entre 1,000 e 1,003 vez os registros do FINN_SC.
Os totais estaduais, com cada uma das 253 células de borda ponderada pela fração da sua área dentro do Estado (projeção
cônica equivalente de Albers para a América do Sul; 95.891 km² no total), ficaram entre 0,995 e 1,014 vez os do FINN_SC
(`grid/gridded_check_2012_2023.csv`). As frações das células (`grid/grid_cells_SC.csv`) também servem à comparação com
o GFAS (`python/analysis/a25_gfas_vs_finn.py`).

As emissões finais de 2024 e 2025, rotuladas FINNv2.9.1, foram divulgadas depois no conjunto d312009 do NCAR GDEX. O
acesso a esses arquivos estava intermitente quando este texto foi escrito, e eles não foram usados.

## O que isso significa para os produtos

Os valores de 2024 e 2025 dos manuscritos e do relatório do inventário continuam baseados nos arquivos NRT. O manuscrito
da ES&T os apresenta como valores de arquivos em tempo quase real e traz como limitação os dias sem arquivo, o
peso desses dias e os totais esperados (Supporting Information, Seção S27). A série de 2012 a 2023 não muda.

## Sem verificação (trabalhos futuros)

- Detecções, eventos de fogo, área queimada e valores municipais de 2024 e 2025 a partir de detecções finais (só janeiro
  a abril de 2024 foi verificado, pelos arquivos finais do FINN v2.5.1).
- `2024_FINNv2.6/` (janeiro a abril de 2024, fatores de emissão atualizados pela base NEIVA; entrada do README de
  16 set. 2025).
- A pasta do NCAR ACOM listada em 18 de novembro de 2026 também tem `2024_FINNv2.7/` e `FINN2.9/`. O README não tem
  entrada sobre elas, e o conteúdo não foi examinado.

## Arquivos

```
notebooks/finn_check/
  FINN_2024_2025_check_colab.ipynb            notebook (como gerado)
  FINN_2024_2025_check_colab_executed.ipynb   execução de 17 nov. 2026 (Colab)
  build_nb.py                                 gerador do notebook acima
results/FINN_check/
  out/            resultados do notebook (cobertura NRT, comparação de registros, finais de jan. a abr. de 2024)
  gap_analysis/   gap_2024_2025.py e suas tabelas
  v9_analysis/    resultados de python/analysis/a21_v9_nrt_gaps.py
  grid/           frações das células da grade de 0,1° e verificação dos arquivos em grade do FINN v2.5 (17 nov. 2026)
```
