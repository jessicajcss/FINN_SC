# Where each published number comes from

> 🌐 **English** · [Português (pt-BR)](results_map.pt-BR.md)

> **Note:** the first section maps the manuscript prepared for Environmental Science & Technology and its Supporting Information to scripts and files. The sections after it follow the numbering of manuscript v3.2 (the article in Portuguese) and of the inventory report.

## ES&T manuscript and Supporting Information

Manuscript: *Methodological choices rival interannual variability in satellite-based fire emission estimates for a
subtropical region of southern Brazil* (in preparation for Environmental Science & Technology). Scripts are in
`python/analysis/` unless a folder is given, tables in `results/tables/`, logs in `results/logs/` and figures in
`results/figures/`. `python python/run_analysis.py` runs a01 to a20 and a22 to a25. The scripts a21 and a26 to a32, the
figure scripts and the notebooks of this section run one by one from the repository root (for example
`python python/analysis/a26_review_checks.py`). Tests are in `tests/`; names without a file are in
`test_results_golden.py`, and a dash means that no automated test reads the file.

### Main text

| Item | Script | File |
|---|---|---|
| Figure 1, study area and land cover of 2023 | `tools/study_area_map_est.py` | `EST_Fig01_study_area.png` |
| Figure 2, annual series | `figures_est.py` | `EST_Fig02_annual_series.png` |
| Figure 3, fire events and fire-season climate | `figures_est.py` | `EST_Fig03_climate.png` |
| Figure 4, fire events, kernel density and emissions of 2025 | `figures_est.py` | `EST_Fig04_maps_2025.png` |
| Figure 5, recurrence and land cover | `figures_est.py` | `EST_Fig05_recurrence_landcover.png` |
| Figure 6, FINN and MapBiomas areas | `figures_est.py` | `EST_Fig06_area.png` |
| Figure 7, Sentinel-2 check | `notebooks/validation/partC_results/scripts/fig7_partC.py` | `notebooks/validation/partC_results/figure/EST_Fig07_sentinel2_check.png` |
| Figure 8, choices on a logarithmic scale | `figures_est.py` | `EST_Fig08_choices_log_scale.png` |
| TOC graphic | `toc_graphic_est.py` | `EST_TOC_graphic.png` |
| Table 1, state totals of 2020 and 2025 | `a01_events_screening.py`, `a02_series_trends.py`, `a11_coauthor_review.py`, `a17_v72_review.py`, `a20_finn15_correction.py` | `state_counts.csv`, `series_state_all_products.csv`, `inventory_comparison_2020.csv`, `finn15_v25_2020_decomposition.csv`, `finn15_lcqar_2020_correction.csv`; log `a17_v72_review.txt` |
| Table 2, four properties of the estimates | summary of the Supporting Information tables named in its footnote | rows of the next table |

The nine image files have the same MD5 sum as the images of the manuscript file (checked on 23 Dec 2026).

### Supporting Information

| Section | Item | Script or notebook | Files | Test |
|---|---|---|---|---|
| S1 | Table S1 | `a01_events_screening.py`, `a02_series_trends.py` | `state_counts.csv`, `series_state_all_products.csv` | `test_2025_records_detections_events`, `test_screened_events_series` |
| S2 | Table S2 | `a02_series_trends.py` | `viirs_effect.csv` | `test_viirs_effect` |
| S2 | Table S2b | `a11_coauthor_review.py`, `a15_v7_review.py` | `viirs_increment.csv`, `viirs_increment_independent.csv` | `test_round11.py::test_viirs_increment_vs_modis_activity`, `test_round20.py::test_viirs_increment_independent` |
| S3 | Tables S3a, S3b | `a05_mapbiomas_comparison.py` (input written by `gee/mapbiomas_fogo_col4_municipal.js`) | `mapbiomas_state.csv`, `mapbiomas_agreement_by_year.csv` | `test_mapbiomas` |
| S3 | Table S3c | `a05_mapbiomas_comparison.py` | `mapbiomas_municipal.csv` (summed by mesoregion, 2012–2024) | — |
| S3 | Table S3d and the masked classes | `a24_mapbiomas_fire_masks.py`; `gee/mapbiomas_fire_c4_mask_check.ipynb` | `finn_area_on_mapbiomas_masked_classes.csv`, `mapbiomas_crop_masks_by_mesoregion.csv`, `mapbiomas_crop_masks_by_year.csv` | `test_est_v6.py::test_mapbiomas_fire_masks`, `::test_mapbiomas_crop_masks_location`, `::test_mapbiomas_crop_masks_by_year` |
| S3 | Figure S1 | `fig_mapbiomas_crop_masks.py` | `results/figures/EST_FigS1_mapbiomas_crop_masks.png` | — |
| S4 | Table S4 | `a03_municipal_mesoregion.py` | `municipal_2025.csv` | `test_municipal_events_2025`, `test_area_and_leaders` |
| S5 | Table S5 | `a02_series_trends.py` | `mann_kendall.csv` | `test_mann_kendall` |
| S5 | Table S5b | `a15_v7_review.py` | `sen_slope_ci.csv` | `test_round20.py::test_sen_slope_ci_and_exact_mk` |
| S6 | Table S6 | `a01_events_screening.py` | `screening_summary.csv`, `screening_flagged_detections.csv` | `test_screening_summary` |
| S6 | Shares by municipality; municipal ranks of 2020 without the flagged events | `a23_est_v6_review.py` (block B), `a28_review_round2.py`, `a29_review_round3.py` | `screening_by_municipality.csv`, `municipal_2020_screening_ranks.csv` | `test_est_v6.py::test_screening_by_municipality` |
| S7 | Tables S7a, S7b | `a06_climate_drivers.py` (predictors written by `gee/era5land_oni_fire_season.py`) | `climate_correlations.csv`; `data/external/era5land_oni_SC_fire_season_2012_2025.csv`; log `a06_climate_drivers.txt` | `test_climate` |
| S7 | Check of the correlations with the relative index (RONI) | `a31_roni_check.py` | `climate_correlations_roni.csv`; `data/external/oni_roni_cpc_seasons_2012_2025.csv`; log `a31_roni_check.txt` | `test_enso_index.py` |
| S7 | Exact p values of the Spearman coefficients between annual series (also in S2, S3, S15, S18, S19, S29 and S30); one family of 15 tests | `a32_presubmission_checks.py` (block C); `python/finn_sc/stats.py` | `spearman_exact_p.csv`, `spearman_exact_p_family_of_15.csv`; log `a32_presubmission_checks.txt` | `test_presubmission_checks.py::test_exact_p_table`, `::test_one_family_of_15_tests`, `::test_exact_distribution_published_value` |
| S7 | Table S7e | `a32_presubmission_checks.py` (block D) | `climate_matched_season.csv` | `test_presubmission_checks.py::test_matched_season` |
| S7 | Table S7c | `a15_v7_review.py` | `climate_version_robustness.csv` | `test_round20.py::test_climate_version_robustness` |
| S7 | Table S7d | `a16_v71_review.py` | `climate_per_event.csv`, `climate_per_event_spearman.csv` | `test_round21.py::test_climate_per_event` |
| S8 | Table S8 | `a07_landcover.py` | `landcover_municipal.csv`, `landcover_spearman.csv`, `landcover_sem.csv` | `test_landcover`, `test_round6.py::test_landcover_models_use_plain_log` |
| S9 | Table S9 | `a04_genveg_partition.py` | `genveg_partition.csv` | `test_genveg` |
| S10 | Table S10 | `a09_emission_factor_check.py`; fields in `docs/data_dictionary.md`, molar masses in `config/config.yml` | `emission_factor_check.csv` | `test_emission_factor_check` |
| S11 | Table S11 | `R/analysis/kde_events.R`, `R/analysis/kde_sensitivity_annual.R` | `kde_2025_bandwidths.csv`, `kde_2025_sensitivity_mesoregion.csv`; logs `kde_2025_summary.txt`, `kde_sensitivity_annual_a.txt` | `test_kde`, `test_round11.py::test_kde_bandwidths_and_annual_maps` |
| S11 | Figure S2, Table S11b | `R/analysis/kde_sensitivity_annual.R`; figure by `figS3_en.py` | `kde_annual_grid.csv.gz`, `kde_annual_summary.csv`; log `kde_sensitivity_annual_b.txt`; `results/figures/FigS3_kde_annual_en.png` | `test_round11.py::test_kde_bandwidths_and_annual_maps` |
| S12 | Table S12 | `a11_coauthor_review.py` | `mesoregion_density_tests.csv` | `test_round11.py::test_mesoregion_density_tests` |
| S13 | Table S13 | `a11_coauthor_review.py`, `a17_v72_review.py` | `mesoregion_density_2020_2025.csv`, `finn15_2020_mesoregion.csv` | `test_round11.py::test_mesoregion_density_2020_2025` |
| S13 | Table S13b | `a16_v71_review.py`, `a28_review_round2.py` | `municipal_top_2020_versions.csv`, `top10_overlap_2020_versions.csv` | `test_round21.py::test_municipal_top_2020_versions` |
| S14 | Table S14 | `a11_coauthor_review.py` | `seasonality_by_mesoregion.csv`, `oeste_within_landcover.csv`, `sul_agriculture_split.csv` | `test_round11.py::test_seasonality_shares`, `::test_sul_agriculture_split` |
| S15 | Table S15 | `a11_coauthor_review.py` | `climate_correlations_sensitivity.csv` | `test_round11.py::test_climate_without_el_nino_years` |
| S16 | Table S16 | `a11_coauthor_review.py` | `recurrent_sites_silviculture.csv` | `test_round11.py::test_recurrent_sites_and_silviculture` |
| S17 | Tables S17a, S17b | `a17_v72_review.py` | `finn15_v25_2020_decomposition.csv`, `finn15_v25_2020_genveg_matched.csv`, `finn15_v25_2020_records.csv` | `test_round22.py::test_finn15_decomposition`, `::test_finn15_matched_forest` |
| S17 | Tables S17c, S17d | `a19_v72_followup.py` | `finn15_2020_continuation_rule.csv`, `forest_class_scenario.csv`, `forest_class_scenario_annual.csv` | `test_round22.py::test_continuation_rule_2020`, `::test_forest_class_scenario` |
| S17 | Table S17e | `a28_review_round2.py`, `a29_review_round3.py` | `finn15_v25_2020_match_flow.csv`; logs `a28_review_round2.txt`, `a29_review_round3.txt` | — |
| S17 | Table S17f | `a30_species_ratio_2020.py` | `finn15_v25_2020_species_decomposition.csv`, `finn15_v25_2020_species_by_vegetation.csv`, `finn15_v25_2020_species_per_co2_split.csv`; log `a30_species_ratio_2020.txt` | — |
| S17 | Table S17g and the checks of the two-day rule | `a32_presubmission_checks.py` (blocks A and F) | `finn15_v25_ratio_by_year.csv`; log `a32_presubmission_checks.txt` | `test_presubmission_checks.py::test_version_ratio_by_year` |
| S18 | Table S18 | `a12_gee_review_outputs.py` (`gee/mcd64a1_municipal_2012_2024.ipynb`) | `mcd64a1_comparison_state.csv`, `mcd64a1_comparison_summary.csv` | `test_round12.py::test_mcd64a1_state_series`, `::test_mcd64a1_summary` |
| S18 | Table S18b | `a16_v71_review.py` | `area_ratio_screened.csv` | `test_round21.py::test_area_ratio_screened` |
| S19 | Table S19 | `a12_gee_review_outputs.py` (`gee/era5land_serrana_monthly.ipynb`) | `climate_serrana_correlations.csv` | `test_round12.py::test_climate_serrana` |
| S19 | Table S19b | `a23_est_v6_review.py` (block D; `gee/era5land_SC_mesoregions_monthly.ipynb`) | `climate_mesoregion_correlations.csv` | `test_est_v6.py::test_climate_mesoregions` |
| S20 | Table S20 | `a14_validity_checks.py` | `event_landcover_use_availability.csv` | `test_round15.py::test_use_availability` |
| S20 | Table S20b | `a17_v72_review.py` | `event_landcover_by_mesoregion.csv` | `test_round22.py::test_event_landcover_serrana` |
| S21 | Table S21 | `a14_validity_checks.py` | `finn_genveg_vs_mapbiomas.csv` | `test_round15.py::test_finn_class_vs_mapbiomas` |
| S22 | Table S22 | `a13_recurrence_landcover.py`, `a14_validity_checks.py` | `recurrence_grid_2km.csv`, `recurrence_by_landcover.csv`, `recurrence_sem.csv`, `recurrence_sensitivity.csv`, `recurrence_robustness.csv` | `test_round14.py::test_recurrence_by_dominant_cover`, `::test_recurrence_spatial_error_models`, `::test_recurrence_sensitivity`, `test_round15.py::test_recurrence_robustness` |
| S22 | Table S22b | `a22_recurrence_yearpaired.py` (`gee/mapbiomas_lulc_annual_2012_2025.ipynb`) | `recurrence_yearpaired_by_landcover.csv`, `recurrence_yearpaired_sem.csv` | `test_est_v6.py::test_recurrence_collection11` |
| S22 | Table S22c | `a32_presubmission_checks.py` (block E) | `recurrence_within_serrana.csv` | `test_presubmission_checks.py::test_recurrence_within_serrana` |
| S23 | Table S23 | `a14_validity_checks.py`, `a15_v7_review.py`, `a28_review_round2.py`, `a29_review_round3.py` | `emission_scenario_mapped_area.csv`, `emission_scenario_mapped_area_municipal.csv`, `year_ranks_mapped_area_scenarios.csv` | `test_round15.py::test_mapped_area_scenario`, `test_round20.py::test_municipal_scenario` |
| S24 | Tables S24a to S24e | `notebooks/BRAIN_FINN_comparison_SC.ipynb` (2019 run: `BRAIN_FINN_comparison_SC_2019.ipynb`), `tools/brain_cells_and_finn15_check.py` | `results/brain_2019/tables/`, `results/brain_2020/tables/` | — |
| S25 | Table S25 | `a18_exports.py` | `exports_2025_by_mesoregion.csv`, `exports_2025_by_municipality.csv` | `test_round22.py::test_exports_2025` |
| S26 | Tables S26a, S26d | `a17_v72_review.py` | `mesoregion_profile.csv`, `municipal_profile_top2025.csv` | `test_round22.py::test_profiles` |
| S26 | Table S26b | `a02_series_trends.py` | `table2_state_emissions_2012_2025.csv` | `test_table2`, `test_emission_changes` |
| S26 | Table S26c | `a03_municipal_mesoregion.py` | `mesoregion_2025.csv` | `test_table3_and_shares` |
| S26 | Figures S3, S4, S5 | `a10_figures.py` with `FIG_LANG=en FIG_NOTES=0` | `results/figures/Fig04_events_mesoregion_2025_nn_en.png`, `Fig06_burned_area_municipal_2025_nn_en.png`, `Fig07_emissions_municipal_2025_nn_en.png` | `test_round5.py::test_figure6_fisher_jenks_reproduces_original_breaks` |
| S27 | Tables S27a to S27d | `a21_v9_nrt_gaps.py`; `notebooks/finn_check/` | `results/FINN_check/out/nrt_coverage.csv`; `results/FINN_check/v9_analysis/` (`missing_days_by_month.csv`, `gap_share_by_reference_year.csv`, `expected_totals_2024_2025.csv`, `expected_changes_2023_2025.csv`, `mann_kendall_sensitivity.csv`, `jan_apr_2024_final_over_nrt_records.csv`); log `a21_v9_nrt_gaps.txt` | — |
| S27 | Figure S6 | `figures_gap.py` | `results/figures/EST_FigS6_nrt_gap_2024_2025.png` | — |
| S28 | Counting units | `a23_est_v6_review.py` (block A); `python/finn_sc/events.py` | `units_by_version.csv` | `test_est_v6.py::test_units_by_version` |
| S29 | Table S29 | `a25_gfas_vs_finn.py`; `notebooks/gfas_check/GFAS_SC_2012_2025.ipynb` | `gfas_vs_finn_annual.csv`, `gfas_vs_finn_monthly.csv`, `gfas_vs_finn_summary.csv` | `test_est_v6.py::test_gfas_vs_finn` |
| S29 | Table S29b | `a26_review_checks.py` | `gfas_implied_area.csv` | `test_est_v6.py::test_review_checks` |
| S30 | Table S30a | `a26_review_checks.py`, `a28_review_round2.py`, `a29_review_round3.py` | `review_log_metric.csv`, `sensor_year_ln_decomposition.csv`, `detection_source_switch_signs.csv` | `test_est_v6.py::test_review_checks` |
| S30 | Table S30b | `a26_review_checks.py` | `climate_without_2024.csv` | `test_est_v6.py::test_review_checks` |
| S30 | Detection sources joined with the MODIS values multiplied by 1.25; FINN v1.5 rows of Table S30a | `a32_presubmission_checks.py` (blocks A and B) | `splice_date_test.csv`, `finn15_v25_ratio_by_year.csv` | `test_presubmission_checks.py::test_joined_detection_sources`, `::test_version_ratio_by_year` |
| S30 | Tables S30c, S30d | `a27_review_extensions.py` | `recurrence_without_2024.csv`, `factorial_ensemble.csv`, `factorial_variance_shares.csv` | `test_est_v6.py::test_review_extensions` |
| S30 | Table S30e | `a28_review_round2.py` | `factorial_variance_shares_sentinel2_level.csv` | — |
| S31 | Tables S31a to S31d | Part A of `notebooks/validation/validation_S2_TROPOMI.ipynb`; `notebooks/validation/partA_results/` (`strata_table_partA.py`, `agreement_tables_partA.py`, `run_partA.py`) | `notebooks/validation/partA_results/outputs/agreement/`, `notebooks/validation/partA_results/outputs/A_labels_v3*/A_results_v3.csv`; the mapped area of Table S31b is that of `mapbiomas_state.csv` | `test_valmath.py` (formulas) |
| S31 | Share mapped by MapBiomas Fire in Table S31d, by label set | cell A4 of the notebook (`run_partA.py`); `notebooks/validation/review_round4_checks.py` | `notebooks/validation/partC_results/review_round4/A_mapped_share_by_label_set.csv` | `test_presubmission_checks.py::test_mapbiomas_share_interval` |
| S32 | Tables S32a, S32b | `notebooks/validation/partC_results/scripts/run_partC.py` | `notebooks/validation/partC_results/design/C_population_v2.csv`; `notebooks/validation/partC_results/results_third_reader_confirmed/` | `test_valmath.py` (formulas) |
| S32 | Tables S32c, S32d and the three labeling steps | `notebooks/validation/partC_results/scripts/reteste_B.py` | `notebooks/validation/partC_results/reteste_B/results/` (`C_label_sets_ratio.csv`, `C_table_A_by_B_first_session.csv`, `C_table_A_by_B_second_session.csv`, `C_three_steps_points.csv`, `reteste_B_summary.txt`) | — |
| S32 | Table S32e and the specific agreement | `notebooks/validation/review_round3_checks.py` | `notebooks/validation/partC_results/review_round3/` | — |
| S32 | Joint interval of the share mapped by MapBiomas Fire; correction of the second phase by check cell | `notebooks/validation/review_round4_checks.py` | `notebooks/validation/partC_results/review_round4/` (`C_mapbiomas_share_interval.csv`, `C_correction_by_cell.csv`) | `test_presubmission_checks.py::test_mapbiomas_share_interval` |
| S32 | Influence of each check cell; coverage of the intervals | `notebooks/validation/partC_results/scripts/review_round2_checks.py`, `bootstrap_mc_check.py` | `notebooks/validation/partC_results/review_round2/`, `bootstrap_check/` | — |
| S32 | Protocol, guide, labeling pages and labels | — | `notebooks/validation/partC_results/partC_labelling_share/` | — |
| S33 | TROPOMI CO columns | Part B of `notebooks/validation/validation_S2_TROPOMI.ipynb`; `notebooks/validation/valmath.py`, `review_round3_checks.py`, `review_round4_checks.py` (days with a FINN file) | `notebooks/validation/partB_results/` (`B_days.csv`, `B_settings.json`, `B_slopes.csv`, `B_wind.csv`, `B_goes16_hourly_frp.csv`), `partB_results/review_round3/`, `partB_results/review_round4/` | `test_valmath.py` (formulas) |

## Article v3.2, supplementary material v3.1 and inventory report v4.1

M = manuscript v3.2 (`Artigo_Queimadas_v3.2`; sections 2.1 study area, 2.2 FINN model, 2.3 input data, 2.4 processing,
2.5 compounds, 2.6 spatial and temporal analyses, 2.7 comparison with mapped burned area, 2.8 climate and land cover,
2.9 limitations); S = supplementary material v3.1; R = state inventory report v4.1 (`inventario_queimadas_v4.1`). Every row is reproduced by `python python/run_analysis.py` and checked by
the test named in the last column (`python -m pytest -q tests`). Tables are in `results/tables/`, logs in
`results/logs/`, figures in `results/figures/`.

| Result | Where it is published | Script | Output | Test |
|---|---|---|---|---|
| Records, detections and events per product-year; 2025: 8 581 / 5 489 / 5 160; screened 5 121 | M 2.6; R 2–3 | `a01_events_screening.py` | `state_counts.csv` | `test_2025_records_detections_events` |
| Persistent thermal anomalies: 0–61 events per year (≤ 0.9 %, 2021), ≤ 2.5 % of CO₂ (2020); radii 0.75 / 1.5 km ≤ 0.8 / 1.2 %; Siderópolis 2021–2025 | M 2.6; S Table S6; R 2 | `a01_events_screening.py` | `screening_summary.csv`, `screening_flagged_detections.csv` | `test_screening_summary` |
| Screened events 2012–2025 (3 549 to 8 296; mean 5 945; −39.8 %, +8.6 %, −4.5 %; 2022–2025 mean 5 165, SD 180) | M 3, Figure 2; R 3, Figure 1 | `a02_series_trends.py` | `series_state_all_products.csv` | `test_screened_events_series` |
| Table 2 (CO₂ … SO₂, NOx = NOXasNO, COV = NMOC); changes 2023→2024 (+9.8 % NH₃ to +11.2 % NOx) and 2024→2025 (−1.7 % NH₃ to −4.9 % NOx); maxima in 2020 (NOx 2016) | M Table 2, 3–4; R Table 2, 3–4 | `a02_series_trends.py` | `table2_state_emissions_2012_2025.csv` | `test_table2`, `test_emission_changes` |
| Effect of adding VIIRS: events ×3.6–4.8; area +40.7–59.1 %; CO₂ +39.6–56.2 %; v2.5.1 ×3.9 / ×4.0 | M 3; S Table S2; R 3, Appendix A | `a02_series_trends.py` | `viirs_effect.csv` | `test_viirs_effect` |
| Mann–Kendall and Sen (τ −0.12 to −0.03; p ≥ 0.58; slopes −46, −35, −35 265, −123); Hamed–Rao p unchanged for 2012–2025 and 0.042–0.084 for 2012–2021 | M 2.6, 3; S Table S5 | `a02_series_trends.py` | `mann_kendall.csv` | `test_mann_kendall` |
| Lag-1 autocorrelation of the trend series (0.11 to 0.22) | M 2.6 | `a02_series_trends.py` | `mann_kendall.csv` (`r1`) | `test_round6.py::test_lag1_of_trend_series` |
| Municipal events 2025 and 2024; ≥ 100 events: 9 and 10 municipalities; 277 municipalities with events | M 3, Figure 3; R 3–4, Figure 2 | `a03_municipal_mesoregion.py` | `municipal_2025.csv`, `municipal_events_by_year.csv` | `test_municipal_events_2025` |
| Table 3 (mesoregions); Serrana 46.5 % of CO₂; Serrana + Oeste 72.9 % (70.5–75.4 %); events per 100 km² | M Table 3, 3–4, Figure 4; R Table 3, 3–4, Figure 3 | `a03_municipal_mesoregion.py` | `mesoregion_2025.csv` | `test_table3_and_shares` |
| Municipal burned area and leaders per pollutant; PM₂.₅ > 500 t list | M 3–4, Figures 6–7; S Table S4; R 3–4, Table 4, Figures 5–6 | `a03_municipal_mesoregion.py` | `municipal_2025.csv` | `test_area_and_leaders` |
| Seasonality (Jul–Sep 55.8 % in 2025, 60.0 % in 2012–2025; Jul–Nov 72.1 %) | M 2.8, 4; R 3 | `a03_municipal_mesoregion.py` | log `a03_municipal_mesoregion.txt` | — |
| Vegetation partition (GENVEG): area 46.3 / 31.9 / 20.2 / 1.6 %; temperate forest 55.0 % of CO₂, 74.1 % of PM₂.₅; 1.73 vs 0.54 kg m⁻² | M 3; S Table S9; R 4 | `a04_genveg_partition.py` | `genveg_partition.csv` | `test_genveg` |
| FINN vs MapBiomas: ratio 13.3–37.7 (median 17.2); r 0.77, ρ 0.75; municipal ρ 0.47–0.73 | M 2.7, 3, 4; S Table S3, Figure S1; R 2, 4, 8 | `a05_mapbiomas_comparison.py` | `mapbiomas_state.csv`, `mapbiomas_agreement_by_year.csv` | `test_mapbiomas` |
| Mapped area per FINN event (typology check) | R 4 | `a05_mapbiomas_comparison.py` | `mapbiomas_area_per_event.csv` | — |
| Climate: precipitation ρ −0.68 / −0.71 / −0.71 (Holm ≤ 0.035); ONI ρ −0.53 to −0.51; first differences −0.65 to −0.58; VPD 0.48–0.56 | M 3–4; S Table S7, Figure S2; R 4, 8 | `a06_climate_drivers.py` | `climate_correlations.csv` | `test_climate` |
| Land cover vs event density (295 municipalities, Collection 10.1): ρ silviculture 0.42, forest −0.25, grassland 0.13 (p = 0.03); Moran 0.32 → 0.002; SEM (n = 294) effects +37 / +35 / +24 / +15 %; AIC 492.4 → 415.9 | M 2.8, 3; S Table S8; R 4, 8 | `a07_landcover.py` | `landcover_spearman.csv`, `landcover_sem.csv` | `test_landcover` |
| Land cover vs CO₂ per event (SEM: silviculture +27 % per 10 p.p.) | R 4, 8 | `a07_landcover.py` | `landcover_sem.csv` | `test_landcover` |
| Kernel density (σ = 2.8 km; CvL 8.8 km; Scott 21.7 km; max 52.8 per 100 km²; top 1 %: Serrana 93.6 %); Diggle selector 0.75 km, r = 0.63 (log only) | M 2.6, 3, Figure 5; R 3, Figure 4 | `R/analysis/kde_events.R` | `kde_2025_grid.csv`, `kde_2025_bandwidths.csv`, log `kde_2025_summary.txt` | `test_kde` |
| CV of CO₂ 28.3 %; Gini 0.728 (277 municipalities); CO₂ per event (median 478 t; São Joaquim 415 t; Lebon Régis 2 118 t) | R 4, Appendix A | `a08_report_indicators.py` | `intensity_per_event_2025.csv` | `test_report_indicators` |
| Emission factors implied by the records = Wiedinmyer et al. (2023) Table 4 (ratios 0.9986–1.0026) | M 2.4; docs/provenance.md | `a09_emission_factor_check.py` | `emission_factor_check.csv` | `test_emission_factor_check` |
| Route A replication (raw FINN → records) | docs/provenance.md | `python/01`, `02`, `06` | `data/derived/finn_sc_records_rebuilt.csv.gz` | `test_route_a.py` |
| Report-only values: area −4.3 % (2024→2025); CO₂ 2.30–6.63 Mt; Lages + São Joaquim 15.0 % of events, 10.3 % of CO₂, 22.1 % of the Serrana CO₂; top-3 951 events (18.6 %); event densities (São Joaquim 18.0 per 100 km²) | R Summary, 3, 4 | `a02`, `a03` | `series_state_all_products.csv`, `municipal_2025.csv` | `test_report_v2.py` |
| Profiles A/B: CO₂ per event (404–526 t vs 1 046–2 118 t), FINN temperate-forest share, MapBiomas area per FINN event (0.004–0.021 vs 0.054–0.082 km²), medians by dominant vegetation class | R Summary, 4, 7 | `a05`, `a08` | `intensity_per_event_2025.csv`, `mapbiomas_area_per_event.csv`, log `a08_report_indicators.txt` | `test_report_v2.py` |
| CO₂ vs fire-season climate (ρ −0.71 precipitation, −0.70 soil moisture, Holm p 0.022; VPD 0.56; ONI −0.51, first differences −0.65); 2025 vs 2024 precipitation (718 vs 638 mm) | R 4, 7, 8 | `a06` | `climate_correlations.csv` | `test_report_v2.py` |
| CO₂ per event vs land cover (n = 288; ρ 0.85 FINN temperate-forest share, 0.68 silviculture, −0.62 agriculture; SEM +27.6 %/−10.9 % per 10 p.p.; Moran 0.21 → −0.004) | R 4 (box), 8, Appendix A | `a07` | `landcover_spearman.csv`, `landcover_sem.csv` | `test_report_v2.py` |
| Kernel density by mesoregion (10.4 Serrana … 2.3 Grande Florianópolis per 100 km²), sensitivity r 0.83–0.97, maximum inside Lages | R 3, 8 | `R/analysis/kde_events.R` | `kde_2025_grid.csv`, log `kde_2025_summary.txt` | `test_report_v2.py` |
| Report Figure 7 (repository structure) | R Appendix A | `tools/fig7_flowchart.py` | `results/figures/Report_Fig07_repository_structure.png` | — |
| Counting units 2025: events would be +0.8 % (unscreened), +7.2 % (detections), +67.6 % (records); Lages 429 events vs 670 records (+56 %) | M 4; R 3 | `a01`, `a03` | `state_counts.csv`, `municipal_2025.csv` | `test_round5.py::test_counting_units_2025` |
| Events with more than one detection (20 766 of 124 602; MODIS+VIIRS 9 287 of 83 512, 11.1 %; 2025: 267 of 5 160, 5.2 %) | docs/analysis.md (not printed in the manuscript) | `a01` | `events.csv.gz` | `test_round5.py::test_events_with_several_detections` |
| 2020 state inventory (LCQAR, 2022: 12.91 Mt, 4 625 *focos*) vs FINN v1.5 records of 2020 (12.88 Mt, 4 609; ≤ 0.4 %); FINN v2.5 2020: MODIS 4.56 Mt (5 643 records, 1 971 events; −65 %), MODIS+VIIRS 6.63 Mt (15 727 records, 8 212 events; +45 %) | M 4; R 1, 3 | `a01`, `a02`; `data/external/legacy_finn15_lcqar_2020.csv` | `series_state_all_products.csv`, `state_counts.csv` | `test_round5.py::test_lcqar_2020_and_finn_versions` |
| Kernel density west of 52.5° W (2.6 per 100 km²) and Norte Catarinense east of 49.5° W (1.7) vs state mean 5.4 | M 4 | `R/analysis/kde_events.R` | `kde_2025_grid.csv` | `test_round5.py::test_kde_far_west_and_north_coast` |
| Figure 7 classes (Fisher–Jenks; CO₂ 10 329 / 31 410 / 71 909 / 149 038 t; CO 797 / 2 178 / 4 109 / 6 885 t) | M Figure 7; R Figure 6 | `a10_figures.py` | log `a10_figures.txt` | `test_round5.py::test_figure6_fisher_jenks_reproduces_original_breaks` |
| Study-area figure: land-cover shares 2019 (forest 40.2 %, mosaic of uses 17.3 %, temporary crops 13.2 %, silviculture 10.5 %, pasture 9.9 %, grassland 5.2 %, urban 1.9 %) | M Figure 1, 2.1 | `tools/study_area_map.py` | `data/external/mapbiomas_c10_lulc2019_SC_class_areas.csv` | `test_round5.py::test_study_area_land_cover_shares` |
| Land cover by mesoregion, 2019 (Serrana: 97.7 % of the state grassland, 21.6 % of its area; 37.5 % of the silviculture; Oeste: 45.3 % of temporary crops, 41.3 % of the mosaic of uses; forest 62.1 % of Grande Florianópolis and 53.9 % of Vale do Itajaí) | M 2.1 | `tools/study_area_map.py` | `results/tables/landcover2019_mesoregion.csv` | `test_round5.py::test_study_area_mesoregion_land_cover` |

## ES&T manuscript: further values and their tests

Values of the manuscript that the tables of the first section do not list one by one, with the test that checks
each.

| Result | Where it is published | Script | Output | Test |
|---|---|---|---|---|
| Detections per event 1.16–1.21 (FINN v2.5, 2012–2021) and 1.06 (v2.5.1, 2022–2025); 96 536 FIREIDs, none with more than one coordinate; 9 287 of 83 512 POLYIDs (11.1 %) with 2 to 17 FIREIDs | ES&T Counting Units; SI opening note | `a23_est_v6_review.py` (A) | `units_by_version.csv` | `test_est_v6.py::test_units_by_version` |
| Siderópolis 0.05–0.11 % of the annual CO₂ (28, 21, 20, 41, 39 events, 2021–2025); 2020: 2.50 % (Ponte Alta do Norte 1.97, Timbó Grande 0.35, Campo Belo do Sul 0.18 %) | ES&T Counting Units; SI S6 | `a23_est_v6_review.py` (B) | `screening_by_municipality.csv` | `test_est_v6.py::test_screening_by_municipality` |
| CO from May to December, FINN v2.5 MODIS, 2003–2018: 0.08–0.62 Tg (2015, 2003) | ES&T Interannual Variability | `a23_est_v6_review.py` (C) | `co_may_dec_by_year.csv` | `test_est_v6.py::test_co_may_dec` |
| Precipitation of each mesoregion vs State and mesoregion totals (Spearman, Holm) | SI Table S19b; main text, Interannual Variability | `a23_est_v6_review.py` (D) | `climate_mesoregion_correlations.csv` | `test_est_v6.py::test_climate_mesoregions` |
| MapBiomas Fire 2025: Santa Catarina 161 km², 7.4 % of the Atlantic Forest, 0.13 % of Brazil, 21st of 27, −26 % vs 1985–2025 mean; 2020→2023 −28 % (Atlantic Forest), −22 % (Brazil); Atlantic Forest 2024 largest since 1985 | ES&T Interannual Variability | `a23_est_v6_review.py` (E) | `data/external/mapbiomas_fogo_raf2025_values.csv` | `test_est_v6.py::test_raf2025_and_other_tables` |
| MCD64A1 = 32–78 % of the MapBiomas area per year, r = 0.87; largest FINN area of 2020: Lages 407 km² (9.8 %) | ES&T Burned-Area Term, Table 1 note; SI S18 | `a12_gee_review_outputs.py`, `a11_coauthor_review.py` | `mcd64a1_comparison_summary.csv`, `max_area_2020.csv` | `test_est_v6.py::test_raf2025_and_other_tables` |
| FINN area on the classes removed by MapBiomas Fire Collection 4 in the Atlantic Forest (ATBD, Section 2.6), 2012–2024, 2019 map: 2.4 % on the whole-biome classes (rice 1.2, urban 0.7, water 0.5 %) and 10.8 % on soybean and other temporary crops (regions 6 and 7); 2023 map 2.9 and 10.5 %; median FINN/MapBiomas 17.2, 16.7 without the first group, 15.3 without both | ES&T Burned-Area Term (Methods and Discussion); SI S3 | `a24_mapbiomas_fire_masks.py` | `finn_area_on_mapbiomas_masked_classes.csv` | `test_est_v6.py::test_mapbiomas_fire_masks` |
| Where the MapBiomas Fire crop masks apply (Earth Engine check of 2026-12-08): whole-biome classes never burned; soybean and other temporary crops 0.19–4.58 km² per year (17.0 km² in 2012–2023), none in 210 of 295 municipalities (all 118 of Oeste, 27 of 30 of Serrana, 17 of 26 of Norte; 83 % of these crops); FINN area on crops 9.0 % (those municipalities) and 1.8 % (others); median FINN/MapBiomas 15.5 without the masked area | ES&T Burned-Area Term (Methods and Discussion); SI S3, Table S3d | `gee/mapbiomas_fire_c4_mask_check.ipynb`, `a24_mapbiomas_fire_masks.py` (B) | `mapbiomas_crop_masks_by_mesoregion.csv` | `test_est_v6.py::test_mapbiomas_crop_masks_location` |
| Recurrence with the annual MapBiomas maps (Collection 11; fixed 2019 and 2025 maps, modal class, year-paired cell-years) | SI Table S22b; main text, Concentration and Recurrence | `a22_recurrence_yearpaired.py` | `recurrence_yearpaired_*.csv` | `test_est_v6.py::test_recurrence_collection11` |
| FINN against CAMS GFAS v1.2 (MODIS FRP, no area term), same cells and days, 2012-2025 | SI Section S29, Table S29; main text, paragraph on the terms not quantified | `a25_gfas_vs_finn.py` | `gfas_vs_finn_annual.csv`, `gfas_vs_finn_monthly.csv`, `gfas_vs_finn_summary.csv` | `test_est_v6.py::test_gfas_vs_finn` |
| Further checks: Figure 8 on one natural-log scale; area implied by GFAS with the FINN dry matter per unit area; climate association without 2024; FINN v1.5/v2.5 ratios of CO and PM2.5 (2020) | SI Section S29 (Table S29b) and Section S30 (Tables S30a and S30b); main text, abstract, aim, Burned-Area Term, Implications, Figure 8 caption, Other terms | `a26_review_checks.py` | `review_log_metric.csv`, `gfas_implied_area.csv`, `climate_without_2024.csv`, `finn15_v25_species_ratios_2020.csv` | `test_est_v6.py::test_review_checks` |
| Recurrence without 2024; factorial ensemble detection x forest class x area term (2012-2021, log-variance shares); CO2, CO and PM2.5 of each choice on one log scale | SI Section S30 (Tables S30c and S30d); main text, recurrence and Implications paragraphs | `a27_review_extensions.py`, `fig7_log_ratios_v13.py` | `recurrence_without_2024.csv`, `factorial_ensemble.csv`, `factorial_variance_shares.csv`, `fig7_log_ratios_values.csv` | `test_est_v6.py::test_review_extensions` |

## Comparison with BRAIN, 2019 and 2020 (notebook and tool, not part of `run_analysis.py`)

| Result | Where it is published | Notebook or tool | Output in `results/` |
|---|---|---|---|
| BRAIN = 1.01 × FINN v1.5 annual file in 7 474 of 7 474 cell-days (2019); hourly profile 210 and 19 layers in 2019 and 2020 | M 2.9, Discussion; S S24; R 3.9 | `notebooks/BRAIN_FINN_comparison_SC.ipynb` (2019 run: `BRAIN_FINN_comparison_SC_2019.ipynb`) | `brain_2019/tables/processing_checks.csv`, `brain_20xx/logs/time_profile_check.csv`, `brain_20xx/logs/run_metadata.json` |
| Totals 2019 and ratios FINN v2.5 / BRAIN (CO 0.61 with MODIS+VIIRS, 0.41 with MODIS; NOx 0.36 to SO₂ 1.24) | M Discussion; S Table S24a; R 3.9 | same | `brain_2019/tables/annual_totals_and_ratios.csv` |
| 2019: monthly r 0.998, August peak; daily ρ 0.84 (0.78 to 0.88); cells; municipalities ρ 0.90, 9 of the top 10 | M Discussion; S Table S24b; R 3.9 | same | `brain_2019/tables/monthly_correlations.csv`, `daily_statistics.csv`, `cell_statistics_R1.csv`, `municipal_statistics.csv` |
| Totals 2020 (364 days) and ratios FINN v2.5 / BRAIN (CO 0.69 with MODIS+VIIRS, 0.48 with MODIS; NOx 0.37 to NH₃ 1.40) | M Discussion; S Table S24c; R 3.9 | same, `YEAR = 2020` | `brain_2020/tables/annual_totals_and_ratios.csv` |
| 2020: monthly r 0.969, August peak; daily ρ 0.84 (0.79 to 0.88); cells; municipalities ρ 0.91, 8 of the top 10 | M Discussion; S Table S24d; R 3.9 | same | `brain_2020/tables/monthly_correlations.csv`, `daily_statistics.csv`, `cell_statistics_R1.csv`, `municipal_statistics.csv` |
| FINN version in BRAIN, cell-days in R1: 2020 BRAIN CO on cell-days with FINN v1.5 fire 94.4 %, with FINN v2.5 65.0 % (MODIS) and 67.5 % (MODIS+VIIRS); 2019 control 64.4 % and 66.8 % | M Discussion; S Table S24e; R 3.9 | `tools/brain_cells_and_finn15_check.py --check2019`, `--check2020` | `brain_2019/tables/check_cell_days_R1_finn25.csv`, `brain_2020/tables/check_cell_days_R1_finn15_finn25.csv` |

## Figures

| Manuscript | Report (v4.1) | Script | File in `results/figures/` |
|---|---|---|---|
| Figure 1, study area and land cover 2019 | — | `tools/study_area_map.py` | `Fig01_study_area_pt.png` (English labels: `Fig01_study_area_en.png`) |
| Figure 2, annual series 2003–2025 | Figure 1 | `a10_figures.py` | `Fig02_annual_series.png` |
| Figure 3, events per municipality, 2025 | Figure 2 | `a10_figures.py` | `Fig03_events_municipal_2025.png` |
| Figure 4, events and event density per mesoregion, 2025 | Figure 3 | `a10_figures.py` | `Fig04_events_mesoregion_2025.png` |
| Figure 5, kernel density of events, 2025 | Figure 4 | `a10_figures.py` (grid from `R/analysis/kde_events.R`) | `Fig05_kde_events_2025.png` |
| Figure 6, FINN burned area per municipality, 2025 | Figure 5 | `a10_figures.py` | `Fig06_burned_area_municipal_2025.png` |
| Figure 7, emissions per municipality, 2025 (Fisher–Jenks classes) | Figure 6 | `a10_figures.py` | `Fig07_emissions_municipal_2025.png` |
| Supplementary Figure S1, FINN vs MapBiomas Fogo | — | `a10_figures.py` | `FigS1_finn_vs_mapbiomas.png` |
| Supplementary Figure S2, climate and events | — | `a10_figures.py` | `FigS2_climate_events.png` |
| — | Figure 7, repository structure | `tools/fig7_flowchart.py` | `Report_Fig07_repository_structure.png` |
| quick-look map of the kernel density (not published) | — | `R/analysis/kde_events.R` | `kde_2025_quicklook.png` |

The log of `a10_figures.py` (`results/logs/a10_figures.txt`) still labels the figures with the report numbering
(“Figure 1” = annual series … “Figure 6” = emissions), which is the numbering the test
`test_round5.py::test_figure6_fisher_jenks_reproduces_original_breaks` reads.
