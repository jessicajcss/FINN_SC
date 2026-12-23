# Proveniência dos dados

> 🌐 [English](provenance.md) · **Português (pt-BR)**

Cada arquivo lido pela camada de análise está listado abaixo com sua origem, o modo como foi produzido, o que
foi alterado e a soma de verificação SHA-256 (`sha256sum <arquivo>`). Nenhum valor em `data/` foi digitado à mão,
exceto onde indicado. As somas foram conferidas com os arquivos deste repositório em 1º/11/2026: todos os arquivos listados que o repositório distribui conferem (23 de 24 somas; a restante é de um GeoTIFF marcado como não distribuído).

## 1. Registros do FINN em Santa Catarina — `data/derived/finn_sc_records_2003_2025.csv.gz`

| Item | Valor |
|---|---|
| Conteúdo | 258.694 registros "each fire" do FINN (especiação GEOS-Chem) cujo ponto está em um dos 295 municípios de SC da malha do IBGE de 2024: MODIS v2.5 2003–2021 (102.788), MODIS v2.5.1 2022–2023 (6.224), MODIS+VIIRS v2.5 2012–2021 (115.183) e MODIS+VIIRS v2.5.1 2022–2025 (34.499). O FINN v1.5 não está incluído. |
| Colunas | `year, sensor, version, DAY, POLYID, FIREID, GENVEG, LONGI, LATI, AREA (m²), BMASS (kg m⁻²), CO2, CO, CH4, NMOC, NOXasNO, SO2, NH3, PM25, PM10, OC, BC` (toneladas), `CD_MUN, NM_MUN` (IBGE 2024), `source_file` (nome do arquivo do FINN de origem; 548 arquivos). |
| Fonte | Arquivos do FINN v2.5 / v2.5.1 do Research Data Archive do NSF NCAR, conjunto ds312.9 (2003–2023; Wiedinmyer; Emmons, 2022, https://doi.org/10.5065/XNPA-AF09), e pasta de produtos em tempo quase real do NCAR, https://www.acom.ucar.edu/acresp/MODELING/finn_emis_txt/ (2024–2025). |
| Produção | Download e conversão para toneladas pelos scripts originais dos autores (execução de fevereiro de 2026; esses scripts ficam fora deste repositório, e a rota A, `python/00` a `02` e `06`, reconstrói os registros, como mostra `tests/test_route_a.py`), recorte por uma caixa em torno de SC (`filtered_points_grid.csv`) e restrição aos municípios de SC por ponto em polígono com `tools/build_records_from_legacy.py` (3/10/2026). Linhas duplicadas idênticas: 0. |
| Conferência das unidades | Para as 11 espécies e todas as classes de vegetação, espécie / (AREA × BMASS) reproduz os fatores de emissão de Wiedinmyer et al. (2023, Tabela 4) com diferença de até 0,3% (razões de 0,9986 a 1,0026; `python/analysis/a09_emission_factor_check.py`). O NMHC e as espécies de COV especiadas, afetados pelos erros da conversão antiga (CHANGELOG_2026-10-03.md), ficaram fora deste arquivo e não são usados. |
| Replicação | A rota A (pipeline mantido, etapas 01, 02 e 06), aplicada aos registros brutos do FINN v2.5.1 NRT de 1º de janeiro a 28 de maio de 2025, reproduz exatamente os registros arquivados desses dias (2.341 de 2.341 registros; diferença relativa máxima de 4 × 10⁻¹⁴; `tests/test_route_a.py`). Os demais produtos e anos não foram baixados novamente nesta revisão. |
| SHA-256 | `4e23e22344b795ade9ab877089187b169e963be027afc2e1e6abba3e0f01a8dd` |

## 2. Limites municipais — `data/inputs/SC_Municipios_2024.*`

Malha Municipal do IBGE de 2024 para Santa Catarina (295 municípios; SIRGAS 2000, EPSG:4674; campos `CD_MUN`,
`NM_MUN`, `AREA_KM2` e outros), cópia do arquivo usado pelos autores (`FINN_QUEIMADAS_072026/repo/raw_data/`).
Página de origem: https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html.
O `.dbf` vem sem `.cpg` e deve ser lido como cp1252/latin-1. Somas SHA-256 na versão em inglês deste documento.

## 3. Atributos municipais e mesorregiões — `data/external/sc_municipios_2024_atributos.csv`

`CD_MUN, NM_MUN, AREA_KM2` copiados do `.dbf` do IBGE de 2024; `mesorregiao` = mesorregião do IBGE (1990)
(Grande Florianópolis, 21 municípios; Norte Catarinense, 26; Oeste Catarinense, 118; Serrana, 30; Sul
Catarinense, 46; Vale do Itajaí, 54). A correspondência foi obtida dos polígonos de mesorregião da camada do
projeto (`aggregated_emissions_all_mesorregioes.shp`, campo `Mesorregia`), pela maioria de 400 pontos internos
sorteados em cada município (`wildfire/analysis/08_table3_and_mapping.py`, 2/10/2026). **Pendência:** conferir com
a correspondência oficial do IBGE (API de localidades, `/api/v1/localidades/estados/42/municipios`, campos
`microrregiao.mesorregiao`), inacessível no ambiente usado nesta revisão.

## 4. MapBiomas Fogo, Coleção 4 — `data/external/mapbiomas_fogo_col4_SC_municipal_km2_2012_2024.csv`

Área queimada anual (km²) por município de 2012 a 2024 (3.835 linhas = 295 × 13), produzida pelos autores com
`gee/mapbiomas_fogo_col4_municipal.js` (ativo
`projects/mapbiomas-public/assets/brazil/fire/collection4/mapbiomas_fire_collection4_annual_burned_v1`; máscara de
queimada binarizada antes da soma; área por `ee.Image.pixelArea()`; 30 m; malha do IBGE de 2024) em 2/10/2026. A
exportação original do Earth Engine está em `data/external/raw/` (com acentos corrompidos em 110 nomes); a cópia
limpa mantém `CD_MUN, year, burned_km2` e toma o `NM_MUN` dos atributos do IBGE pelo `CD_MUN`. Referências:
Alencar et al. (2022); MapBiomas (2025, ATBD da Coleção 4). **Não usar** a extração antiga
`repo/data/mapbiomas_fire_*_km2.csv` (soma de códigos de classe; valores 14,8 a 18,6 vezes maiores; segunda rodada
de revisão).

## 5. Clima da estação de queimadas — `data/external/era5land_oni_SC_fire_season_2012_2025.csv`

Colunas `year, precip_mm_fs, Tc_fs, VPD_kPa_fs, soil_moist_fs, ONI_fs` (julho a novembro), subconjunto de
`raw/paper2_annual_drivers.csv`, produzido pelo NotebookB dos autores (Google Earth Engine, agregados mensais do
ERA5-Land; ONI do NOAA CPC); a receita está transcrita em `gee/era5land_oni_fire_season.py`. A coluna de SPI do
arquivo original não é usada (série menor que os 30 anos exigidos; Svoboda; Hayes; Wood, 2012). O índice é o Oceanic
Niño Index tradicional (coluna ANOM do arquivo `oni.ascii.txt` do NOAA CPC, lido em 15/8/2026), diferente do índice
relativo (RONI) que a NOAA usa no monitoramento oficial do ENOS desde 1/2/2026 (NWS Public Information Statement
26-05). A conferência com o RONI está em `python/analysis/a31_roni_check.py`. A entrada,
`data/external/oni_roni_cpc_seasons_2012_2025.csv`, traz JAS, ASO e SON de 2012 a 2025 dos arquivos `oni.ascii.txt` e
`RONI.ascii.txt`, calculados com o ERSST v6, modificados em 3/12/2026 e lidos em 23/12/2026 num navegador. As médias
dos três trimestres do ONI desse arquivo são iguais a `ONI_fs`.

## 6. Frações de cobertura da terra — `data/external/mapbiomas_lulc2023_SC_municipal_fractions.csv` (PROVISÓRIO)

Frações de formação florestal, formação campestre, pastagem, agricultura e silvicultura em 2023 para **277**
municípios (os que tiveram registros do FINN em 2025), extraídas de `raw/paper2_municipal_landuse_emissions.csv`
(apenas as colunas de cobertura; as colunas de emissão desse arquivo usavam as definições substituídas). Receita:
`gee/mapbiomas_lulc_fractions.py`. **Pendências:** (i) refazer para os 295 municípios (checkpoint
`municipal_landuse.csv` do NotebookB no Google Drive dos autores); (ii) registrar a coleção do MapBiomas por trás do
ativo `lulc/v1`. As duas pendências são resolvidas por `gee/mapbiomas_lulc_fractions_all295.ipynb`,
que grava `data/external/mapbiomas_lulc2023_SC_municipal_fractions_all295.csv` (295 municípios, código do IBGE,
coleção e versão da imagem), usado pelo `a07` quando presente. Os resultados que usam este arquivo (correlações de Spearman e modelos de erro espacial com a
cobertura da terra) devem ser recalculados quando o arquivo completo estiver disponível.

## 6a. Frações de cobertura do solo dos 295 municípios — `data/external/mapbiomas_lulc2023_SC_municipal_fractions_all295.csv`

Gerado por `gee/mapbiomas_lulc_fractions_all295.ipynb`, executado pelos autores no Google Colab em 7/10/2026 (cópia
executada: `gee/mapbiomas_lulc_fractions_all295_run_2026-10-07.ipynb`). Ativo `projects/mapbiomas-public/assets/brazil/lulc/v1`,
imagem de 2023; o ativo contém as coleções 10, 10.1 e 11 para 2023, e a imagem usada (`first()`, como na execução
arquivada) é a **Coleção 10.1** (`collection_id` = 10.1, versão v1). Polígonos municipais: geobr 2022 (295; códigos
idênticos aos do arquivo de atributos do IBGE de 2024). Os 277 municípios do arquivo provisório são reproduzidos até a
precisão numérica (diferença máxima de 2,8 × 10⁻¹⁵), o que indica que o arquivo provisório também veio da Coleção 10.1.
Usado pelo `a07` (união pelo código do IBGE). SHA-256
`f8ca0995f3574224261e76e11c42af959d45e35c7268459d1159cb016df17654` (`tests/test_round6.py`).

## 7. Contagens da caixa de recorte antiga — `data/external/legacy_bbox_record_counts.csv`

Número de registros por produto e ano no arquivo `filtered_points_grid.csv` dos autores (caixa em torno de SC
usada pelos scripts originais), contado em 3/10/2026; usado apenas no diagnóstico "fração dos registros da caixa
que fica dentro de SC" (relatório, Apêndice A).

## 8. Entrada do teste da rota A — `tests/data/raw_2025_subset_v2.5.1_MODIS+VIIRS.csv.gz`

Registros brutos do FINN v2.5.1 NRT (unidades nativas; formato gravado pela etapa 00) dos dias 1 a 148 de 2025
(147 arquivos diários da pasta NRT do NCAR): todos os registros desses dias dentro de SC e uma amostra de
registros de outras regiões.

## 9. Inventário estadual de 2020 e FINN v1.5 — `data/external/legacy_finn15_lcqar_2020.csv`

Duas linhas. `lcqar_2022_report`: os totais de 2020 do inventário estadual de queima de biomassa (LCQAR, 2022;
Tabela 11 e o texto que a segue: 4.625 focos de calor, CO₂ 12.909.573 t, CO 699.668 t, MP₂,₅ 70.724 t,
NOx 38.037 t), **digitados à mão** a partir do relatório. O relatório descreve o FINN com detecções MODIS
(MOD14/MYD14) e os mapas estáticos de cobertura da terra do FINN v1, e conta cada registro do FINN como um foco.
`finn15_sc_records`: os registros do FINN v1.5 (MODIS) de 2020 cujo ponto está em um município de SC (IBGE 2024),
tirados do arquivo antigo dos autores `filtered_points_grid.csv` (execução de fevereiro de 2026) e somados por
`wildfire/analysis/verify_r2/v04_state_series.py` (2/10/2026; saída `v04_state_by_year_sensor_version.csv`):
4.609 registros, CO₂ 12.883.690,6 t, CO 698.281,3 t, MP₂,₅ 70.585,7 t, NO + NO₂ 37.961,8 t (o v1.5 não tem o
campo NOXasNO), área de 4.134,6 km²; os 4.609 registros correspondem a 4.609 combinações distintas de dia e coordenadas, isto é, um registro por detecção MODIS; 50,2% da área e 87,3% do CO₂ têm o código de vegetação 3, e 0,4% da área, o código 4 (contagem de 6/10/2026). `tools/legacy_finn15_2020.py` recalcula a linha a partir do arquivo antigo (nova execução em 6/10/2026, com valores idênticos). Os registros do FINN v1.5 não são distribuídos (§1). O arquivo não é lido
pela análise; `tests/test_round5.py` o usa para conferir que as duas linhas concordam com diferença de até 0,4%
e para compará-las com os totais do FINN v2.5 de 2020 calculados a partir do §1. SHA-256 `e8221ec1dc26d0ab0d59fae76215129ba261ff35c3a758effeaf4c4a4d4ec92e`.

## 10. Figura da área de estudo — uso e cobertura da terra do MapBiomas de 2019 e limites do IBGE

* `data/external/mapbiomas_c10_lulc2019_SC_120m.npz`: recorte de Santa Catarina da Coleção 10 do MapBiomas, ano de 2019
  (`brazil_coverage_2019.tif`, cópia dos autores em `inventario/MAPBIOMAS/MEGAN_Fortran_to_R_122025/data/MapBiomas/`), lido
  em cerca de 120 m (4 vezes os 30 m nativos) por `tools/extract_mapbiomas_sc.py` em 6/10/2026. A cópia dos autores está
  incompleta na resolução original (os blocos ao sul de cerca de 25,9° S não podem ser lidos, o que indica download
  interrompido), mas as pirâmides internas estão completas, e o recorte foi lido delas. SHA-256 `45ee0b64258163b30b445686606f3a33c33b4ecac1b1d64f3031c4f896e5c947`.
* `data/external/mapbiomas_c10_lulc2019_SC_class_areas.csv`: área de cada classe dentro do estado (limite do IBGE de
  2024), calculada na pirâmide de 60 m, com a área de cada pixel pela latitude na esfera autálica; percentuais sobre a
  área classificada (a classe 0, cerca de 436 km² de águas costeiras dentro do limite do IBGE, foi excluída). Os
  percentuais a 60 m e a 120 m diferem em até 0,02 ponto percentual. SHA-256 `be8f4009eb139988abb728fd29e32266b0a19745a46e9daecaf466f3592facdb`.
* `data/external/ibge_br_uf_2024_simplified.geojson` (BR_UF_2024 do IBGE, simplificado a 0,01°) e
  `data/external/ibge_america_do_sul_2021_simplified.geojson` (Lim_america_do_sul_2021 do IBGE, simplificado a 0,02°):
  camadas de contexto da figura. SHA-256 `116bb7f2199da9ac5ec230ed17533bbd36891eb086ea2a626e4c1832ca098d87` e `42dd4d114e4deb9e75e88a76a79a3933a4b05528feb08e8e6f5bf68636dbb288`.
* Figura: `tools/study_area_map.py` → `results/figures/Fig01_study_area_pt.png` (português; Figura 1 do artigo) e
  `Fig01_study_area_en.png` (inglês). Pendência: trocar 2019 pelo ano da análise de cobertura do solo (2023) ou pelo mais recente (2024) quando o
  arquivo completo estiver disponível.

## 13. Revisão da ES&T de 07/12/2026: ERA5-Land por mesorregião, MapBiomas Coleção 11 e relatório do MapBiomas Fogo 2025

* `data/external/era5land_SC_mesoregions_monthly_2012_2025.csv`: células 1 a 6 de `gee/era5land_SC_mesoregions_monthly.ipynb`,
  rodadas pelos autores no Colab em 07/12/2026 (projeto `ee-jessicajcss`), com a mesma receita da seção 12
  (`ECMWF/ERA5_LAND/MONTHLY_AGGR`, médias nos polígonos a 11 132 m) no Estado e nas seis mesorregiões; 7 regiões × 168
  meses. Temperatura, déficit de pressão de vapor e umidade do solo do Estado e da Serrana são idênticos aos de
  `era5land_SC_serrana_monthly_2012_2025.csv`. A precipitação mensal difere em até 2,80 mm (somas de julho a novembro em
  até 0,35 mm; causa não identificada), e os coeficientes de Spearman da Tabela S19 se repetem (−0,684 e −0,626).
  SHA-256 `0c2f95c779ae6542137b6cde19852bc74804a7196e466aa6898f5ca7ddf531f9` (igual ao impresso no Colab).
  Correlações em `python/analysis/a23_est_v6_review.py` (bloco D), saída `results/tables/climate_mesoregion_correlations.csv`.
* `gee/mapbiomas_lulc_annual_2012_2025.ipynb`, rodado no Colab em 07/12/2026. O asset `projects/mapbiomas-public/assets/brazil/lulc/v1`
  tem collection_id 10.0 e 10.1 (versão v1, 1985 a 2024) e 11.0 (versão v1, 1985 a 2025). Os 14 mapas de 2012 a 2025 da
  Coleção 11.0 foram exportados com 4 vezes o pixel original (0,0010780°, cerca de 120 m, vizinho mais próximo). Os 14
  GeoTIFFs (`brazil_coverage_c11_<ano>_SC.tif`, 5 204 × 3 274 pixels, EPSG:4326, uint8, grades idênticas) foram baixados
  do Google Drive pelos autores em 09/12/2026 e copiados para `data/external/raw/mapbiomas_lulc_c11/` (não distribuídos:
  `.gitignore`; SHA-256 de cada arquivo em `SHA256SUMS.txt`, cujo SHA-256 é
  `9d096afbc90985d64eb1158985526b93ddd6bed4ed9de4e5dc018b3283e7bbb6`). `tools/extract_mapbiomas_sc.py` com FACTOR 1
  gerou `data/external/mapbiomas_c11_lulc<ano>_SC_120m.npz` de 2012 a 2025 (3 246 × 5 204 células, 0,0010780°; os
  16 primeiros dígitos hexadecimais do SHA-256 estão na versão em inglês), e `python/analysis/a22_recurrence_yearpaired.py`
  rodou com eles em 09/12/2026 (`results/tables/recurrence_yearpaired_*`, `results/logs/a22_recurrence_yearpaired.txt`).
* `data/external/mapbiomas_fogo_raf2025_values.csv`: 12 valores transcritos à mão do *RAF 2025: Relatório anual do fogo
  no Brasil* (MapBiomas Fogo, Coleção 5, 1985 a 2025; DOI 10.58053/MapBiomas/4HQABO; PDF `RAF2025_17.07.26_v2.pdf`),
  Tabela 4 (área queimada anual por bioma) e Tabela 15 (estados), com a tabela de cada valor. As proporções citadas no
  artigo saem de `a23_est_v6_review.py` (bloco E). SHA-256 `566690c4e1f2f75a028c649dfbc2553bdd81a2bf0cbee992813590fc9a0855da`.
* `data/external/mapbiomas_fire_c4_SC_burned_by_lulc9_class_2012_2024.csv` e
  `data/external/mapbiomas_fire_c4_SC_municipal_crop_burned_2012_2023.csv` (incluídos em 09/12/2026): saídas de
  `gee/mapbiomas_fire_c4_mask_check.ipynb`, rodado pelos autores no Colab em 08/12/2026 (projeto `ee-jessicajcss`; cópia
  executada em `gee/mapbiomas_fire_c4_mask_check_run_2026-12-08.ipynb`). A camada anual de área queimada do MapBiomas Fogo
  Coleção 4 (`projects/mapbiomas-public/assets/brazil/fire/collection4/mapbiomas_fire_collection4_annual_burned_v1`, queimado =
  valor > 0) foi cruzada a 30 m, na grade da camada de fogo, com a classe da Coleção 9 do MapBiomas do mesmo ano
  (`projects/mapbiomas-public/assets/brazil/lulc/collection9/mapbiomas_collection90_integration_v1`; 2024 com o mapa de 2023),
  no contorno do Estado (13 exportações anuais) e nos 295 municípios (totais de 2012 a 2023; uma exportação). As duas grades
  diferem só na origem, por 1 313 e 4 269 pixels inteiros. As exportações brutas do Drive estão em
  `data/external/raw/mapbiomas_fire_c4_mask_check/` (14 arquivos CSV; SHA-256 do municipal `8982086dd891df681abc31a6c4ce9a9e94992cd3c79601f1e582492006897964`), e as cópias limpas
  mantêm as colunas usadas (SHA-256 `b7fff00ec90b2f15c50b1792542e475ec0a2e3d38cde6f818635b9da69a4b220` e `cf8f75dde0e86011d127d721c2713331163958b8e890632f0f89447c0d5ab914`). Uso em `python/analysis/a24_mapbiomas_fire_masks.py` (bloco B), para o
  manuscrito da ES&T (SI, seção S3, Tabela S3d).

## 14. CAMS GFAS v1.2 em Santa Catarina (10/12/2026)

* `data/external/raw/gfas_v12_SC/`: `notebooks/gfas_check/GFAS_SC_2012_2025.ipynb`, rodado pelos autores no Colab e
  concluído em 11/12/2026, 01:27 UTC (cópia executada `notebooks/gfas_check/GFAS_SC_2012_2025_run_2026-12-10.ipynb`).
  Fonte: Copernicus Atmosphere Data Store, conjunto `cams-global-fire-emissions-gfas` (CC-BY 4.0; DOI 10.24381/a05253c7),
  versão 1.2 (FRP do MODIS Terra e Aqua), médias diárias do dia UTC, de 01/01/2012 a 31/12/2025, variáveis `co2fire`,
  `cofire`, `pm2p5fire` e `crfire` (taxa de combustão; parâmetros GRIB 210080, 210081, 210087 e 210100), kg m-2 s-1, netCDF.
  O formulário do ADS não tem campo de área, então cada mês foi baixado para o globo todo (168 pedidos, nenhum com falha,
  3,9 GB) e recortado nas 38 x 59 células da caixa de SC (`box/gfas_v12_SC_box_AAAAMM.nc`). As datas do netCDF (fim do
  período da média) recuaram um dia, deslocamento medido num download de teste (`test_info.json`). São 5 114 dias, sem
  falhas. SHA-256 de cada arquivo em `SHA256SUMS.txt` (cujo SHA-256 é
  `23c0781561bf397402abc5b03b0c7811fad85ba34233fe7b8db9cd027c11a983`). Comparação com o FINN em
  `python/analysis/a25_gfas_vs_finn.py` (`results/tables/gfas_vs_finn_*.csv`, `results/logs/a25_gfas_vs_finn.txt`).
