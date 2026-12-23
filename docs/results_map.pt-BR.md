# De onde vem cada número publicado

> 🌐 [English](results_map.md) · **Português (pt-BR)**

> **Nota:** a primeira seção relaciona o manuscrito preparado para a Environmental Science & Technology e a sua Supporting Information aos scripts e aos arquivos. As seções seguintes seguem a numeração do artigo v3.2 (em português) e do relatório do inventário.

## Manuscrito da ES&T e Supporting Information

Manuscrito: *Methodological choices rival interannual variability in satellite-based fire emission estimates for a
subtropical region of southern Brazil* (em preparação para a Environmental Science & Technology). Os scripts ficam em
`python/analysis/`, salvo quando a pasta é indicada, as tabelas em `results/tables/`, os registros de execução em
`results/logs/` e as figuras em `results/figures/`. O `python python/run_analysis.py` roda a01 a a20 e a22 a a25. Os
scripts a21 e a26 a a32, os scripts das figuras e os notebooks desta seção rodam um a um, a partir da raiz do
repositório (por exemplo, `python python/analysis/a26_review_checks.py`). Os testes ficam em `tests/`. Os nomes sem
arquivo estão em `test_results_golden.py`, e o traço indica que nenhum teste automático lê o arquivo.

### Texto principal

| Item | Script | Arquivo |
|---|---|---|
| Figura 1, área de estudo e cobertura da terra de 2023 | `tools/study_area_map_est.py` | `EST_Fig01_study_area.png` |
| Figura 2, séries anuais | `figures_est.py` | `EST_Fig02_annual_series.png` |
| Figura 3, eventos de queimada e clima da estação de fogo | `figures_est.py` | `EST_Fig03_climate.png` |
| Figura 4, eventos de queimada, densidade kernel e emissões de 2025 | `figures_est.py` | `EST_Fig04_maps_2025.png` |
| Figura 5, recorrência e cobertura da terra | `figures_est.py` | `EST_Fig05_recurrence_landcover.png` |
| Figura 6, áreas do FINN e do MapBiomas | `figures_est.py` | `EST_Fig06_area.png` |
| Figura 7, verificação com o Sentinel-2 | `notebooks/validation/partC_results/scripts/fig7_partC.py` | `notebooks/validation/partC_results/figure/EST_Fig07_sentinel2_check.png` |
| Figura 8, escolhas em escala logarítmica | `figures_est.py` | `EST_Fig08_choices_log_scale.png` |
| Figura do sumário (TOC) | `toc_graphic_est.py` | `EST_TOC_graphic.png` |
| Tabela 1, totais estaduais de 2020 e 2025 | `a01_events_screening.py`, `a02_series_trends.py`, `a11_coauthor_review.py`, `a17_v72_review.py`, `a20_finn15_correction.py` | `state_counts.csv`, `series_state_all_products.csv`, `inventory_comparison_2020.csv`, `finn15_v25_2020_decomposition.csv`, `finn15_lcqar_2020_correction.csv`; registro `a17_v72_review.txt` |
| Tabela 2, quatro propriedades das estimativas | síntese das tabelas da Supporting Information citadas na sua nota | linhas da próxima tabela |

Os nove arquivos de imagem têm a mesma soma MD5 das imagens do arquivo do manuscrito (conferido em 23/12/2026).

### Supporting Information

| Seção | Item | Script ou notebook | Arquivos | Teste |
|---|---|---|---|---|
| S1 | Tabela S1 | `a01_events_screening.py`, `a02_series_trends.py` | `state_counts.csv`, `series_state_all_products.csv` | `test_2025_records_detections_events`, `test_screened_events_series` |
| S2 | Tabela S2 | `a02_series_trends.py` | `viirs_effect.csv` | `test_viirs_effect` |
| S2 | Tabela S2b | `a11_coauthor_review.py`, `a15_v7_review.py` | `viirs_increment.csv`, `viirs_increment_independent.csv` | `test_round11.py::test_viirs_increment_vs_modis_activity`, `test_round20.py::test_viirs_increment_independent` |
| S3 | Tabelas S3a e S3b | `a05_mapbiomas_comparison.py` (entrada gerada por `gee/mapbiomas_fogo_col4_municipal.js`) | `mapbiomas_state.csv`, `mapbiomas_agreement_by_year.csv` | `test_mapbiomas` |
| S3 | Tabela S3c | `a05_mapbiomas_comparison.py` | `mapbiomas_municipal.csv` (somado por mesorregião, 2012 a 2024) | — |
| S3 | Tabela S3d e as classes mascaradas | `a24_mapbiomas_fire_masks.py`; `gee/mapbiomas_fire_c4_mask_check.ipynb` | `finn_area_on_mapbiomas_masked_classes.csv`, `mapbiomas_crop_masks_by_mesoregion.csv`, `mapbiomas_crop_masks_by_year.csv` | `test_est_v6.py::test_mapbiomas_fire_masks`, `::test_mapbiomas_crop_masks_location`, `::test_mapbiomas_crop_masks_by_year` |
| S3 | Figura S1 | `fig_mapbiomas_crop_masks.py` | `results/figures/EST_FigS1_mapbiomas_crop_masks.png` | — |
| S4 | Tabela S4 | `a03_municipal_mesoregion.py` | `municipal_2025.csv` | `test_municipal_events_2025`, `test_area_and_leaders` |
| S5 | Tabela S5 | `a02_series_trends.py` | `mann_kendall.csv` | `test_mann_kendall` |
| S5 | Tabela S5b | `a15_v7_review.py` | `sen_slope_ci.csv` | `test_round20.py::test_sen_slope_ci_and_exact_mk` |
| S6 | Tabela S6 | `a01_events_screening.py` | `screening_summary.csv`, `screening_flagged_detections.csv` | `test_screening_summary` |
| S6 | Participação por município e postos municipais de 2020 sem os eventos sinalizados | `a23_est_v6_review.py` (bloco B), `a28_review_round2.py`, `a29_review_round3.py` | `screening_by_municipality.csv`, `municipal_2020_screening_ranks.csv` | `test_est_v6.py::test_screening_by_municipality` |
| S7 | Tabelas S7a e S7b | `a06_climate_drivers.py` (preditores gerados por `gee/era5land_oni_fire_season.py`) | `climate_correlations.csv`; `data/external/era5land_oni_SC_fire_season_2012_2025.csv`; registro `a06_climate_drivers.txt` | `test_climate` |
| S7 | Conferência das correlações com o índice relativo (RONI) | `a31_roni_check.py` | `climate_correlations_roni.csv`; `data/external/oni_roni_cpc_seasons_2012_2025.csv`; log `a31_roni_check.txt` | `test_enso_index.py` |
| S7 | Valores exatos de p dos coeficientes de Spearman entre séries anuais (também em S2, S3, S15, S18, S19, S29 e S30); família única de 15 testes | `a32_presubmission_checks.py` (bloco C); `python/finn_sc/stats.py` | `spearman_exact_p.csv`, `spearman_exact_p_family_of_15.csv`; registro `a32_presubmission_checks.txt` | `test_presubmission_checks.py::test_exact_p_table`, `::test_one_family_of_15_tests`, `::test_exact_distribution_published_value` |
| S7 | Tabela S7e | `a32_presubmission_checks.py` (bloco D) | `climate_matched_season.csv` | `test_presubmission_checks.py::test_matched_season` |
| S7 | Tabela S7c | `a15_v7_review.py` | `climate_version_robustness.csv` | `test_round20.py::test_climate_version_robustness` |
| S7 | Tabela S7d | `a16_v71_review.py` | `climate_per_event.csv`, `climate_per_event_spearman.csv` | `test_round21.py::test_climate_per_event` |
| S8 | Tabela S8 | `a07_landcover.py` | `landcover_municipal.csv`, `landcover_spearman.csv`, `landcover_sem.csv` | `test_landcover`, `test_round6.py::test_landcover_models_use_plain_log` |
| S9 | Tabela S9 | `a04_genveg_partition.py` | `genveg_partition.csv` | `test_genveg` |
| S10 | Tabela S10 | `a09_emission_factor_check.py`; campos em `docs/data_dictionary.pt-BR.md`, massas molares em `config/config.yml` | `emission_factor_check.csv` | `test_emission_factor_check` |
| S11 | Tabela S11 | `R/analysis/kde_events.R`, `R/analysis/kde_sensitivity_annual.R` | `kde_2025_bandwidths.csv`, `kde_2025_sensitivity_mesoregion.csv`; registros `kde_2025_summary.txt`, `kde_sensitivity_annual_a.txt` | `test_kde`, `test_round11.py::test_kde_bandwidths_and_annual_maps` |
| S11 | Figura S2 e Tabela S11b | `R/analysis/kde_sensitivity_annual.R`; figura por `figS3_en.py` | `kde_annual_grid.csv.gz`, `kde_annual_summary.csv`; registro `kde_sensitivity_annual_b.txt`; `results/figures/FigS3_kde_annual_en.png` | `test_round11.py::test_kde_bandwidths_and_annual_maps` |
| S12 | Tabela S12 | `a11_coauthor_review.py` | `mesoregion_density_tests.csv` | `test_round11.py::test_mesoregion_density_tests` |
| S13 | Tabela S13 | `a11_coauthor_review.py`, `a17_v72_review.py` | `mesoregion_density_2020_2025.csv`, `finn15_2020_mesoregion.csv` | `test_round11.py::test_mesoregion_density_2020_2025` |
| S13 | Tabela S13b | `a16_v71_review.py`, `a28_review_round2.py` | `municipal_top_2020_versions.csv`, `top10_overlap_2020_versions.csv` | `test_round21.py::test_municipal_top_2020_versions` |
| S14 | Tabela S14 | `a11_coauthor_review.py` | `seasonality_by_mesoregion.csv`, `oeste_within_landcover.csv`, `sul_agriculture_split.csv` | `test_round11.py::test_seasonality_shares`, `::test_sul_agriculture_split` |
| S15 | Tabela S15 | `a11_coauthor_review.py` | `climate_correlations_sensitivity.csv` | `test_round11.py::test_climate_without_el_nino_years` |
| S16 | Tabela S16 | `a11_coauthor_review.py` | `recurrent_sites_silviculture.csv` | `test_round11.py::test_recurrent_sites_and_silviculture` |
| S17 | Tabelas S17a e S17b | `a17_v72_review.py` | `finn15_v25_2020_decomposition.csv`, `finn15_v25_2020_genveg_matched.csv`, `finn15_v25_2020_records.csv` | `test_round22.py::test_finn15_decomposition`, `::test_finn15_matched_forest` |
| S17 | Tabelas S17c e S17d | `a19_v72_followup.py` | `finn15_2020_continuation_rule.csv`, `forest_class_scenario.csv`, `forest_class_scenario_annual.csv` | `test_round22.py::test_continuation_rule_2020`, `::test_forest_class_scenario` |
| S17 | Tabela S17e | `a28_review_round2.py`, `a29_review_round3.py` | `finn15_v25_2020_match_flow.csv`; registros `a28_review_round2.txt`, `a29_review_round3.txt` | — |
| S17 | Tabela S17f | `a30_species_ratio_2020.py` | `finn15_v25_2020_species_decomposition.csv`, `finn15_v25_2020_species_by_vegetation.csv`, `finn15_v25_2020_species_per_co2_split.csv`; registro `a30_species_ratio_2020.txt` | — |
| S17 | Tabela S17g e as conferências da regra dos dois dias | `a32_presubmission_checks.py` (blocos A e F) | `finn15_v25_ratio_by_year.csv`; registro `a32_presubmission_checks.txt` | `test_presubmission_checks.py::test_version_ratio_by_year` |
| S18 | Tabela S18 | `a12_gee_review_outputs.py` (`gee/mcd64a1_municipal_2012_2024.ipynb`) | `mcd64a1_comparison_state.csv`, `mcd64a1_comparison_summary.csv` | `test_round12.py::test_mcd64a1_state_series`, `::test_mcd64a1_summary` |
| S18 | Tabela S18b | `a16_v71_review.py` | `area_ratio_screened.csv` | `test_round21.py::test_area_ratio_screened` |
| S19 | Tabela S19 | `a12_gee_review_outputs.py` (`gee/era5land_serrana_monthly.ipynb`) | `climate_serrana_correlations.csv` | `test_round12.py::test_climate_serrana` |
| S19 | Tabela S19b | `a23_est_v6_review.py` (bloco D; `gee/era5land_SC_mesoregions_monthly.ipynb`) | `climate_mesoregion_correlations.csv` | `test_est_v6.py::test_climate_mesoregions` |
| S20 | Tabela S20 | `a14_validity_checks.py` | `event_landcover_use_availability.csv` | `test_round15.py::test_use_availability` |
| S20 | Tabela S20b | `a17_v72_review.py` | `event_landcover_by_mesoregion.csv` | `test_round22.py::test_event_landcover_serrana` |
| S21 | Tabela S21 | `a14_validity_checks.py` | `finn_genveg_vs_mapbiomas.csv` | `test_round15.py::test_finn_class_vs_mapbiomas` |
| S22 | Tabela S22 | `a13_recurrence_landcover.py`, `a14_validity_checks.py` | `recurrence_grid_2km.csv`, `recurrence_by_landcover.csv`, `recurrence_sem.csv`, `recurrence_sensitivity.csv`, `recurrence_robustness.csv` | `test_round14.py::test_recurrence_by_dominant_cover`, `::test_recurrence_spatial_error_models`, `::test_recurrence_sensitivity`, `test_round15.py::test_recurrence_robustness` |
| S22 | Tabela S22b | `a22_recurrence_yearpaired.py` (`gee/mapbiomas_lulc_annual_2012_2025.ipynb`) | `recurrence_yearpaired_by_landcover.csv`, `recurrence_yearpaired_sem.csv` | `test_est_v6.py::test_recurrence_collection11` |
| S22 | Tabela S22c | `a32_presubmission_checks.py` (bloco E) | `recurrence_within_serrana.csv` | `test_presubmission_checks.py::test_recurrence_within_serrana` |
| S23 | Tabela S23 | `a14_validity_checks.py`, `a15_v7_review.py`, `a28_review_round2.py`, `a29_review_round3.py` | `emission_scenario_mapped_area.csv`, `emission_scenario_mapped_area_municipal.csv`, `year_ranks_mapped_area_scenarios.csv` | `test_round15.py::test_mapped_area_scenario`, `test_round20.py::test_municipal_scenario` |
| S24 | Tabelas S24a a S24e | `notebooks/BRAIN_FINN_comparison_SC.ipynb` (execução de 2019: `BRAIN_FINN_comparison_SC_2019.ipynb`), `tools/brain_cells_and_finn15_check.py` | `results/brain_2019/tables/`, `results/brain_2020/tables/` | — |
| S25 | Tabela S25 | `a18_exports.py` | `exports_2025_by_mesoregion.csv`, `exports_2025_by_municipality.csv` | `test_round22.py::test_exports_2025` |
| S26 | Tabelas S26a e S26d | `a17_v72_review.py` | `mesoregion_profile.csv`, `municipal_profile_top2025.csv` | `test_round22.py::test_profiles` |
| S26 | Tabela S26b | `a02_series_trends.py` | `table2_state_emissions_2012_2025.csv` | `test_table2`, `test_emission_changes` |
| S26 | Tabela S26c | `a03_municipal_mesoregion.py` | `mesoregion_2025.csv` | `test_table3_and_shares` |
| S26 | Figuras S3, S4 e S5 | `a10_figures.py` com `FIG_LANG=en FIG_NOTES=0` | `results/figures/Fig04_events_mesoregion_2025_nn_en.png`, `Fig06_burned_area_municipal_2025_nn_en.png`, `Fig07_emissions_municipal_2025_nn_en.png` | `test_round5.py::test_figure6_fisher_jenks_reproduces_original_breaks` |
| S27 | Tabelas S27a a S27d | `a21_v9_nrt_gaps.py`; `notebooks/finn_check/` | `results/FINN_check/out/nrt_coverage.csv`; `results/FINN_check/v9_analysis/` (`missing_days_by_month.csv`, `gap_share_by_reference_year.csv`, `expected_totals_2024_2025.csv`, `expected_changes_2023_2025.csv`, `mann_kendall_sensitivity.csv`, `jan_apr_2024_final_over_nrt_records.csv`); registro `a21_v9_nrt_gaps.txt` | — |
| S27 | Figura S6 | `figures_gap.py` | `results/figures/EST_FigS6_nrt_gap_2024_2025.png` | — |
| S28 | Unidades de contagem | `a23_est_v6_review.py` (bloco A); `python/finn_sc/events.py` | `units_by_version.csv` | `test_est_v6.py::test_units_by_version` |
| S29 | Tabela S29 | `a25_gfas_vs_finn.py`; `notebooks/gfas_check/GFAS_SC_2012_2025.ipynb` | `gfas_vs_finn_annual.csv`, `gfas_vs_finn_monthly.csv`, `gfas_vs_finn_summary.csv` | `test_est_v6.py::test_gfas_vs_finn` |
| S29 | Tabela S29b | `a26_review_checks.py` | `gfas_implied_area.csv` | `test_est_v6.py::test_review_checks` |
| S30 | Tabela S30a | `a26_review_checks.py`, `a28_review_round2.py`, `a29_review_round3.py` | `review_log_metric.csv`, `sensor_year_ln_decomposition.csv`, `detection_source_switch_signs.csv` | `test_est_v6.py::test_review_checks` |
| S30 | Tabela S30b | `a26_review_checks.py` | `climate_without_2024.csv` | `test_est_v6.py::test_review_checks` |
| S30 | Fontes de detecção emendadas com os valores do MODIS multiplicados por 1,25; linhas do FINN v1.5 na Tabela S30a | `a32_presubmission_checks.py` (blocos A e B) | `splice_date_test.csv`, `finn15_v25_ratio_by_year.csv` | `test_presubmission_checks.py::test_joined_detection_sources`, `::test_version_ratio_by_year` |
| S30 | Tabelas S30c e S30d | `a27_review_extensions.py` | `recurrence_without_2024.csv`, `factorial_ensemble.csv`, `factorial_variance_shares.csv` | `test_est_v6.py::test_review_extensions` |
| S30 | Tabela S30e | `a28_review_round2.py` | `factorial_variance_shares_sentinel2_level.csv` | — |
| S31 | Tabelas S31a a S31d | Parte A de `notebooks/validation/validation_S2_TROPOMI.ipynb`; `notebooks/validation/partA_results/` (`strata_table_partA.py`, `agreement_tables_partA.py`, `run_partA.py`) | `notebooks/validation/partA_results/outputs/agreement/`, `notebooks/validation/partA_results/outputs/A_labels_v3*/A_results_v3.csv`; a área mapeada da Tabela S31b é a de `mapbiomas_state.csv` | `test_valmath.py` (fórmulas) |
| S31 | Parcela mapeada pelo MapBiomas Fogo na Tabela S31d, por conjunto de rótulos | célula A4 do notebook (`run_partA.py`); `notebooks/validation/review_round4_checks.py` | `notebooks/validation/partC_results/review_round4/A_mapped_share_by_label_set.csv` | `test_presubmission_checks.py::test_mapbiomas_share_interval` |
| S32 | Tabelas S32a e S32b | `notebooks/validation/partC_results/scripts/run_partC.py` | `notebooks/validation/partC_results/design/C_population_v2.csv`; `notebooks/validation/partC_results/results_third_reader_confirmed/` | `test_valmath.py` (fórmulas) |
| S32 | Tabelas S32c e S32d e os três passos da rotulagem | `notebooks/validation/partC_results/scripts/reteste_B.py` | `notebooks/validation/partC_results/reteste_B/results/` (`C_label_sets_ratio.csv`, `C_table_A_by_B_first_session.csv`, `C_table_A_by_B_second_session.csv`, `C_three_steps_points.csv`, `reteste_B_summary.txt`) | — |
| S32 | Tabela S32e e a concordância específica | `notebooks/validation/review_round3_checks.py` | `notebooks/validation/partC_results/review_round3/` | — |
| S32 | Intervalo conjunto da parcela mapeada pelo MapBiomas Fogo; correção da segunda fase por célula de conferência | `notebooks/validation/review_round4_checks.py` | `notebooks/validation/partC_results/review_round4/` (`C_mapbiomas_share_interval.csv`, `C_correction_by_cell.csv`) | `test_presubmission_checks.py::test_mapbiomas_share_interval` |
| S32 | Influência de cada célula de conferência e cobertura dos intervalos | `notebooks/validation/partC_results/scripts/review_round2_checks.py`, `bootstrap_mc_check.py` | `notebooks/validation/partC_results/review_round2/`, `bootstrap_check/` | — |
| S32 | Protocolo, guia, páginas de rotulagem e rótulos | — | `notebooks/validation/partC_results/partC_labelling_share/` | — |
| S33 | Colunas de CO do TROPOMI | Parte B de `notebooks/validation/validation_S2_TROPOMI.ipynb`; `notebooks/validation/valmath.py`, `review_round3_checks.py`, `review_round4_checks.py` (dias com arquivo do FINN) | `notebooks/validation/partB_results/` (`B_days.csv`, `B_settings.json`, `B_slopes.csv`, `B_wind.csv`, `B_goes16_hourly_frp.csv`), `partB_results/review_round3/`, `partB_results/review_round4/` | `test_valmath.py` (fórmulas) |

## Artigo v3.2, material suplementar v3.1 e relatório do inventário v4.1

M = artigo v3.2 (`Artigo_Queimadas_v3.2`; seções 2.1 área de estudo, 2.2 modelo FINN, 2.3 dados de entrada,
2.4 processamento, 2.5 compostos, 2.6 análises espaciais e temporais, 2.7 comparação com a área queimada mapeada,
2.8 condicionantes climáticos e de cobertura do solo, 2.9 limitações); S = material suplementar v3.1;
R = relatório do inventário estadual v4.1 (`inventario_queimadas_v4.1`). Cada linha é reproduzida por `python python/run_analysis.py` e conferida pelo teste
da última coluna (`python -m pytest -q tests`). As tabelas ficam em `results/tables/`, os registros de execução em
`results/logs/` e as figuras em `results/figures/`.

| Resultado | Onde é publicado | Script | Saída | Teste |
|---|---|---|---|---|
| Registros, detecções e eventos por produto e ano; 2025: 8.581 / 5.489 / 5.160; após a triagem, 5.121 | M 2.6; R 2–3 | `a01_events_screening.py` | `state_counts.csv` | `test_2025_records_detections_events` |
| Anomalias térmicas persistentes: 0 a 61 eventos por ano (até 0,9%, 2021), até 2,5% do CO₂ (2020); raios de 0,75 e 1,5 km com até 0,8% e 1,2%; Siderópolis de 2021 a 2025 | M 2.6; S Tabela S6; R 2 | `a01_events_screening.py` | `screening_summary.csv`, `screening_flagged_detections.csv` | `test_screening_summary` |
| Eventos após a triagem, 2012–2025 (3.549 a 8.296; média de 5.945; −39,8%, +8,6%, −4,5%; média de 2022 a 2025 de 5.165, desvio-padrão de 180) | M 3, Figura 2; R 3, Figura 1 | `a02_series_trends.py` | `series_state_all_products.csv` | `test_screened_events_series` |
| Tabela 2 (CO₂ a SO₂; NOx = NOXasNO; COV = NMOC); variações de 2023 para 2024 (+9,8% NH₃ a +11,2% NOx) e de 2024 para 2025 (−1,7% NH₃ a −4,9% NOx); máximos em 2020 (NOx em 2016) | M Tabela 2, 3–4; R Tabela 2, 3–4 | `a02_series_trends.py` | `table2_state_emissions_2012_2025.csv` | `test_table2`, `test_emission_changes` |
| Efeito do VIIRS: eventos ×3,6 a 4,8; área +40,7% a 59,1%; CO₂ +39,6% a 56,2%; v2.5.1 ×3,9 e ×4,0 | M 3; S Tabela S2; R 3, Apêndice A | `a02_series_trends.py` | `viirs_effect.csv` | `test_viirs_effect` |
| Mann-Kendall e Sen (τ de −0,12 a −0,03; p ≥ 0,58; declividades de −46, −35, −35.265 e −123); p de Hamed e Rao inalterado de 2012 a 2025 e de 0,042 a 0,084 de 2012 a 2021 | M 2.6, 3; S Tabela S5 | `a02_series_trends.py` | `mann_kendall.csv` | `test_mann_kendall` |
| Autocorrelação de primeira ordem das séries de tendência (0,11 a 0,22) | M 2.6 | `a02_series_trends.py` | `mann_kendall.csv` (`r1`) | `test_round6.py::test_lag1_of_trend_series` |
| Eventos municipais em 2025 e 2024; municípios com 100 eventos ou mais: 9 e 10; 277 municípios com eventos | M 3, Figura 3; R 3–4, Figura 2 | `a03_municipal_mesoregion.py` | `municipal_2025.csv`, `municipal_events_by_year.csv` | `test_municipal_events_2025` |
| Tabela 3 (mesorregiões); Serrana com 46,5% do CO₂; Serrana e Oeste com 72,9% (70,5% a 75,4%); eventos por 100 km² | M Tabela 3, 3–4, Figura 4; R Tabela 3, 3–4, Figura 3 | `a03_municipal_mesoregion.py` | `mesoregion_2025.csv` | `test_table3_and_shares` |
| Área queimada municipal e municípios com as maiores emissões de cada poluente; lista de MP2,5 acima de 500 t | M 3–4, Figuras 6–7; S Tabela S4; R 3–4, Tabela 4, Figuras 5–6 | `a03_municipal_mesoregion.py` | `municipal_2025.csv` | `test_area_and_leaders` |
| Sazonalidade (julho a setembro: 55,8% em 2025 e 60,0% em 2012–2025; julho a novembro: 72,1%) | M 2.8, 4; R 3 | `a03_municipal_mesoregion.py` | registro `a03_municipal_mesoregion.txt` | - |
| Partição por vegetação (GENVEG): área de 46,3 / 31,9 / 20,2 / 1,6%; floresta temperada com 55,0% do CO₂ e 74,1% do MP2,5; 1,73 e 0,54 kg m⁻² | M 3; S Tabela S9; R 4 | `a04_genveg_partition.py` | `genveg_partition.csv` | `test_genveg` |
| FINN e MapBiomas: razão de 13,3 a 37,7 (mediana de 17,2); r = 0,77 e ρ = 0,75; ρ municipal de 0,47 a 0,73 | M 2.7, 3, 4; S Tabela S3, Figura S1; R 2, 4, 8 | `a05_mapbiomas_comparison.py` | `mapbiomas_state.csv`, `mapbiomas_agreement_by_year.csv` | `test_mapbiomas` |
| Área mapeada por evento do FINN (verificação da tipologia) | R 4 | `a05_mapbiomas_comparison.py` | `mapbiomas_area_per_event.csv` | - |
| Clima: precipitação, ρ = −0,68 / −0,71 / −0,71 (Holm ≤ 0,035); ONI, ρ de −0,53 a −0,51; primeiras diferenças de −0,65 a −0,58; VPD de 0,48 a 0,56 | M 3–4; S Tabela S7, Figura S2; R 4, 8 | `a06_climate_drivers.py` | `climate_correlations.csv` | `test_climate` |
| Cobertura do solo e densidade de eventos (295 municípios, Coleção 10.1): ρ de 0,42 (silvicultura), −0,25 (formação florestal) e 0,13 (formação campestre, p = 0,03); Moran de 0,32 para 0,002; efeitos (n = 294) de +37 / +35 / +24 / +15%; AIC de 492,4 para 415,9 | M 2.8, 3; S Tabela S8; R 4, 8 | `a07_landcover.py` | `landcover_spearman.csv`, `landcover_sem.csv` | `test_landcover` |
| Cobertura do solo e CO₂ por evento (modelo de erro espacial: silvicultura, +27% a cada 10 p.p.) | R 4, 8 | `a07_landcover.py` | `landcover_sem.csv` | `test_landcover` |
| Densidade kernel (σ = 2,8 km; CvL, 8,8 km; Scott, 21,7 km; máximo de 52,8 por 100 km²; 1% superior: Serrana com 93,6%); seletor de Diggle, 0,75 km, r = 0,63 (só no registro) | M 2.6, 3, Figura 5; R 3, Figura 4 | `R/analysis/kde_events.R` | `kde_2025_grid.csv`, `kde_2025_bandwidths.csv`, registro `kde_2025_summary.txt` | `test_kde` |
| CV do CO₂ de 28,3%; Gini de 0,728 (277 municípios); CO₂ por evento (mediana de 478 t; São Joaquim, 415 t; Lebon Régis, 2.118 t) | R 4, Apêndice A | `a08_report_indicators.py` | `intensity_per_event_2025.csv` | `test_report_indicators` |
| Fatores de emissão implícitos nos registros = Tabela 4 de Wiedinmyer et al. (2023) (razões de 0,9986 a 1,0026) | M 2.4; docs/provenance | `a09_emission_factor_check.py` | `emission_factor_check.csv` | `test_emission_factor_check` |
| Replicação da rota A (FINN bruto → registros) | docs/provenance | `python/01`, `02`, `06` | `data/derived/finn_sc_records_rebuilt.csv.gz` | `test_route_a.py` |
| Valores só do relatório: área −4,3% (2024→2025); CO₂ de 2,30 a 6,63 Mt; Lages e São Joaquim com 15,0% dos eventos, 10,3% do CO₂ e 22,1% do CO₂ da Serrana; três maiores com 951 eventos (18,6%); densidades de eventos (São Joaquim, 18,0 por 100 km²) | R Resumo, 3, 4 | `a02`, `a03` | `series_state_all_products.csv`, `municipal_2025.csv` | `test_report_v2.py` |
| Perfis A e B: CO₂ por evento (404 a 526 t e 1.046 a 2.118 t), fração de floresta temperada do FINN, área do MapBiomas por evento do FINN (0,004 a 0,021 e 0,054 a 0,082 km²), medianas por classe de vegetação dominante | R Resumo, 4, 7 | `a05`, `a08` | `intensity_per_event_2025.csv`, `mapbiomas_area_per_event.csv`, registro `a08_report_indicators.txt` | `test_report_v2.py` |
| CO₂ e clima da estação de queimadas (ρ −0,71 precipitação, −0,70 umidade do solo, Holm p = 0,022; VPD 0,56; ONI −0,51, primeiras diferenças −0,65); precipitação de 2025 e 2024 (718 e 638 mm) | R 4, 7, 8 | `a06` | `climate_correlations.csv` | `test_report_v2.py` |
| CO₂ por evento e cobertura do solo (n = 288; ρ 0,85 floresta temperada do FINN, 0,68 silvicultura, −0,62 agricultura; modelo de erro espacial +27,6% e −10,9% a cada 10 p.p.; Moran 0,21 → −0,004) | R 4 (quadro), 8, Apêndice A | `a07` | `landcover_spearman.csv`, `landcover_sem.csv` | `test_report_v2.py` |
| Densidade kernel por mesorregião (10,4 na Serrana a 2,3 na Grande Florianópolis por 100 km²), sensibilidade r de 0,83 a 0,97, máximo em Lages | R 3, 8 | `R/analysis/kde_events.R` | `kde_2025_grid.csv`, registro `kde_2025_summary.txt` | `test_report_v2.py` |
| Figura 7 do relatório (estrutura do repositório) | R Apêndice A | `tools/fig7_flowchart.py` | `results/figures/Report_Fig07_repository_structure.png` | - |
| Unidades de contagem em 2025: eventos +0,8% (sem triagem), +7,2% (detecções), +67,6% (registros); Lages com 429 eventos e 670 registros (+56%) | M 4; R 3 | `a01`, `a03` | `state_counts.csv`, `municipal_2025.csv` | `test_round5.py::test_counting_units_2025` |
| Eventos com mais de uma detecção (20.766 de 124.602; MODIS+VIIRS 9.287 de 83.512, 11,1%; 2025: 267 de 5.160, 5,2%) | docs/analysis.pt-BR.md (não impresso no artigo) | `a01` | `events.csv.gz` | `test_round5.py::test_events_with_several_detections` |
| Inventário estadual de 2020 (LCQAR, 2022: 12,91 Mt, 4.625 focos) e registros do FINN v1.5 de 2020 (12,88 Mt, 4.609; diferença de até 0,4%); FINN v2.5 em 2020: MODIS 4,56 Mt (5.643 registros, 1.971 eventos; −65%), MODIS+VIIRS 6,63 Mt (15.727 registros, 8.212 eventos; +45%) | M 4; R 1, 3 | `a01`, `a02`; `data/external/legacy_finn15_lcqar_2020.csv` | `series_state_all_products.csv`, `state_counts.csv` | `test_round5.py::test_lcqar_2020_and_finn_versions` |
| Densidade kernel a oeste de 52,5° W (2,6 por 100 km²) e no Norte Catarinense a leste de 49,5° W (1,7), ante a média estadual de 5,4 | M 4 | `R/analysis/kde_events.R` | `kde_2025_grid.csv` | `test_round5.py::test_kde_far_west_and_north_coast` |
| Classes da Figura 7 (Fisher-Jenks; CO₂ 10.329 / 31.410 / 71.909 / 149.038 t; CO 797 / 2.178 / 4.109 / 6.885 t) | M Figura 7; R Figura 6 | `a10_figures.py` | registro `a10_figures.txt` | `test_round5.py::test_figure6_fisher_jenks_reproduces_original_breaks` |
| Figura da área de estudo: percentuais de uso e cobertura do solo em 2019 (formação florestal 40,2%, mosaico de usos 17,3%, lavouras temporárias 13,2%, silvicultura 10,5%, pastagem 9,9%, formação campestre 5,2%, área urbanizada 1,9%) | M Figura 1, 2.1 | `tools/study_area_map.py` | `data/external/mapbiomas_c10_lulc2019_SC_class_areas.csv` | `test_round5.py::test_study_area_land_cover_shares` |
| Uso e cobertura do solo por mesorregião, 2019 (Serrana: 97,7% da formação campestre do Estado, 21,6% de sua área; 37,5% da silvicultura; Oeste: 45,3% das lavouras temporárias e 41,3% do mosaico de usos; formação florestal em 62,1% da Grande Florianópolis e 53,9% do Vale do Itajaí) | M 2.1 | `tools/study_area_map.py` | `results/tables/landcover2019_mesoregion.csv` | `test_round5.py::test_study_area_mesoregion_land_cover` |

## Manuscrito da ES&T: outros valores e seus testes

Valores do manuscrito que as tabelas da primeira seção não listam um a um, com o teste que confere cada um.

| Resultado | Onde está publicado | Script | Saída | Teste |
|---|---|---|---|---|
| Detections per event 1.16–1.21 (FINN v2.5, 2012–2021) and 1.06 (v2.5.1, 2022–2025); 96 536 FIREIDs, none with more than one coordinate; 9 287 of 83 512 POLYIDs (11.1 %) with 2 to 17 FIREIDs | ES&T Counting Units; SI opening note | `a23_est_v6_review.py` (A) | `units_by_version.csv` | `test_est_v6.py::test_units_by_version` |
| Siderópolis 0.05–0.11 % of the annual CO₂ (28, 21, 20, 41, 39 events, 2021–2025); 2020: 2.50 % (Ponte Alta do Norte 1.97, Timbó Grande 0.35, Campo Belo do Sul 0.18 %) | ES&T Counting Units; SI S6 | `a23_est_v6_review.py` (B) | `screening_by_municipality.csv` | `test_est_v6.py::test_screening_by_municipality` |
| CO from May to December, FINN v2.5 MODIS, 2003–2018: 0.08–0.62 Tg (2015, 2003) | ES&T Interannual Variability | `a23_est_v6_review.py` (C) | `co_may_dec_by_year.csv` | `test_est_v6.py::test_co_may_dec` |
| Precipitation of each mesoregion vs State and mesoregion totals (Spearman, Holm) | SI Tabela S19b; texto principal, Interannual Variability | `a23_est_v6_review.py` (D) | `climate_mesoregion_correlations.csv` | `test_est_v6.py::test_climate_mesoregions` |
| MapBiomas Fire 2025: Santa Catarina 161 km², 7.4 % of the Atlantic Forest, 0.13 % of Brazil, 21st of 27, −26 % vs 1985–2025 mean; 2020→2023 −28 % (Atlantic Forest), −22 % (Brazil); Atlantic Forest 2024 largest since 1985 | ES&T Interannual Variability | `a23_est_v6_review.py` (E) | `data/external/mapbiomas_fogo_raf2025_values.csv` | `test_est_v6.py::test_raf2025_and_other_tables` |
| MCD64A1 = 32–78 % of the MapBiomas area per year, r = 0.87; largest FINN area of 2020: Lages 407 km² (9.8 %) | ES&T Burned-Area Term, Table 1 note; SI S18 | `a12_gee_review_outputs.py`, `a11_coauthor_review.py` | `mcd64a1_comparison_summary.csv`, `max_area_2020.csv` | `test_est_v6.py::test_raf2025_and_other_tables` |
| FINN area on the classes removed by MapBiomas Fire Collection 4 in the Atlantic Forest (ATBD, Section 2.6), 2012–2024, 2019 map: 2.4 % on the whole-biome classes (rice 1.2, urban 0.7, water 0.5 %) and 10.8 % on soybean and other temporary crops (regions 6 and 7); 2023 map 2.9 and 10.5 %; median FINN/MapBiomas 17.2, 16.7 without the first group, 15.3 without both | ES&T Burned-Area Term (Methods and Discussion); SI S3 | `a24_mapbiomas_fire_masks.py` | `finn_area_on_mapbiomas_masked_classes.csv` | `test_est_v6.py::test_mapbiomas_fire_masks` |
| Where the MapBiomas Fire crop masks apply (Earth Engine check of 2026-12-08): whole-biome classes never burned; soybean and other temporary crops 0.19–4.58 km² per year (17.0 km² in 2012–2023), none in 210 of 295 municipalities (all 118 of Oeste, 27 of 30 of Serrana, 17 of 26 of Norte; 83 % of these crops); FINN area on crops 9.0 % (those municipalities) and 1.8 % (others); median FINN/MapBiomas 15.5 without the masked area | ES&T Burned-Area Term (Methods and Discussion); SI S3, Table S3d | `gee/mapbiomas_fire_c4_mask_check.ipynb`, `a24_mapbiomas_fire_masks.py` (B) | `mapbiomas_crop_masks_by_mesoregion.csv` | `test_est_v6.py::test_mapbiomas_crop_masks_location` |
| Recurrence with the annual MapBiomas maps (Collection 11; fixed 2019 and 2025 maps, modal class, year-paired cell-years) | SI Tabela S22b; texto principal, Concentration and Recurrence | `a22_recurrence_yearpaired.py` | `recurrence_yearpaired_*.csv` | `test_est_v6.py::test_recurrence_collection11` |
| FINN against CAMS GFAS v1.2 (MODIS FRP, no area term), same cells and days, 2012-2025 | SI Seção S29, Tabela S29; texto principal, parágrafo dos termos não quantificados | `a25_gfas_vs_finn.py` | `gfas_vs_finn_annual.csv`, `gfas_vs_finn_monthly.csv`, `gfas_vs_finn_summary.csv` | `test_est_v6.py::test_gfas_vs_finn` |
| Outras verificações: Figura 8 em uma escala de logaritmo natural; área implícita no GFAS com a matéria seca do FINN por unidade de área; associação climática sem 2024; razões FINN v1.5/v2.5 de CO e PM2,5 (2020) | SI Seção S29 (Tabela S29b) e Seção S30 (Tabelas S30a e S30b); texto principal, resumo, objetivo, Burned-Area Term, Implications, legenda da Figura 8, Other terms | `a26_review_checks.py` | `review_log_metric.csv`, `gfas_implied_area.csv`, `climate_without_2024.csv`, `finn15_v25_species_ratios_2020.csv` | `test_est_v6.py::test_review_checks` |
| Recorrência sem 2024; conjunto fatorial detecção x classe florestal x termo de área (2012-2021, frações da variância do log); CO2, CO e PM2,5 de cada escolha em uma escala log | SI Seção S30 (Tabelas S30c e S30d); texto principal, parágrafos de recorrência e Implications | `a27_review_extensions.py`, `fig7_log_ratios_v13.py` | `recurrence_without_2024.csv`, `factorial_ensemble.csv`, `factorial_variance_shares.csv`, `fig7_log_ratios_values.csv` | `test_est_v6.py::test_review_extensions` |

## Comparação com o BRAIN, 2019 e 2020 (notebook e ferramenta, fora do `run_analysis.py`)

| Resultado | Onde é publicado | Notebook ou ferramenta | Saída em `results/` |
|---|---|---|---|
| BRAIN = 1,01 × arquivo anual do FINN v1.5 em 7.474 de 7.474 combinações de dia e célula (2019); perfil horário 210 e 19 camadas em 2019 e 2020 | M 2.9, Discussão; S S24; R 3.9 | `notebooks/BRAIN_FINN_comparison_SC.ipynb` (execução de 2019: `BRAIN_FINN_comparison_SC_2019.ipynb`) | `brain_2019/tables/processing_checks.csv`, `brain_20xx/logs/time_profile_check.csv`, `brain_20xx/logs/run_metadata.json` |
| Totais de 2019 e razões FINN v2.5 / BRAIN (CO 0,61 com MODIS e VIIRS, 0,41 com MODIS; de 0,36 nos NOx a 1,24 no SO₂) | M Discussão; S Tabela S24a; R 3.9 | o mesmo | `brain_2019/tables/annual_totals_and_ratios.csv` |
| 2019: r mensal 0,998, máximo em agosto; ρ diário 0,84 (0,78 a 0,88); células; municípios ρ 0,90, 9 dos 10 maiores | M Discussão; S Tabela S24b; R 3.9 | o mesmo | `brain_2019/tables/monthly_correlations.csv`, `daily_statistics.csv`, `cell_statistics_R1.csv`, `municipal_statistics.csv` |
| Totais de 2020 (364 dias) e razões FINN v2.5 / BRAIN (CO 0,69 com MODIS e VIIRS, 0,48 com MODIS; de 0,37 nos NOx a 1,40 no NH₃) | M Discussão; S Tabela S24c; R 3.9 | o mesmo, `YEAR = 2020` | `brain_2020/tables/annual_totals_and_ratios.csv` |
| 2020: r mensal 0,969, máximo em agosto; ρ diário 0,84 (0,79 a 0,88); células; municípios ρ 0,91, 8 dos 10 maiores | M Discussão; S Tabela S24d; R 3.9 | o mesmo | `brain_2020/tables/monthly_correlations.csv`, `daily_statistics.csv`, `cell_statistics_R1.csv`, `municipal_statistics.csv` |
| Versão do FINN no BRAIN, combinações de dia e célula em R1: em 2020, 94,4% do CO do BRAIN em combinações com fogo no FINN v1.5 e 65,0% (MODIS) e 67,5% (MODIS e VIIRS) no FINN v2.5; controle de 2019, 64,4% e 66,8% | M Discussão; S Tabela S24e; R 3.9 | `tools/brain_cells_and_finn15_check.py --check2019`, `--check2020` | `brain_2019/tables/check_cell_days_R1_finn25.csv`, `brain_2020/tables/check_cell_days_R1_finn15_finn25.csv` |

## Figuras

| Artigo | Relatório (v4.1) | Script | Arquivo em `results/figures/` |
|---|---|---|---|
| Figura 1, área de estudo e uso e cobertura do solo em 2019 | - | `tools/study_area_map.py` | `Fig01_study_area_pt.png` (rótulos em inglês: `Fig01_study_area_en.png`) |
| Figura 2, séries anuais de 2003 a 2025 | Figura 1 | `a10_figures.py` | `Fig02_annual_series.png` |
| Figura 3, eventos por município em 2025 | Figura 2 | `a10_figures.py` | `Fig03_events_municipal_2025.png` |
| Figura 4, eventos e densidade de eventos por mesorregião em 2025 | Figura 3 | `a10_figures.py` | `Fig04_events_mesoregion_2025.png` |
| Figura 5, densidade kernel dos eventos em 2025 | Figura 4 | `a10_figures.py` (grade de `R/analysis/kde_events.R`) | `Fig05_kde_events_2025.png` |
| Figura 6, área queimada do FINN por município em 2025 | Figura 5 | `a10_figures.py` | `Fig06_burned_area_municipal_2025.png` |
| Figura 7, emissões por município em 2025 (classes de Fisher-Jenks) | Figura 6 | `a10_figures.py` | `Fig07_emissions_municipal_2025.png` |
| Figura S1 do material suplementar, FINN e MapBiomas Fogo | - | `a10_figures.py` | `FigS1_finn_vs_mapbiomas.png` |
| Figura S2 do material suplementar, clima e eventos | - | `a10_figures.py` | `FigS2_climate_events.png` |
| - | Figura 7, estrutura do repositório | `tools/fig7_flowchart.py` | `Report_Fig07_repository_structure.png` |
| mapa de conferência da densidade kernel (não publicado) | - | `R/analysis/kde_events.R` | `kde_2025_quicklook.png` |

O registro de `a10_figures.py` (`results/logs/a10_figures.txt`) mantém a numeração do relatório ("Figure 1" = séries
anuais … "Figure 6" = emissões), que é a lida pelo teste
`test_round5.py::test_figure6_fisher_jenks_reproduces_original_breaks`.
