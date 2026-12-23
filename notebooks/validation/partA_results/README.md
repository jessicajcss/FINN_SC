# Part A results: Sentinel-2 check of the FINN area and of MapBiomas Fire Collection 5.1 (13 Dec 2026)

Supporting Information Section S31 of the ES&T manuscript comes from these files (Tables S31a to S31d).
Figure 7 of the manuscript comes from Part C (`../partC_results/`); `figure/` keeps an earlier figure drawn from these files, which the manuscript does not use.

| Path | Content |
|---|---|
| `inputs/` | Colab outputs of cells A1-A3 (Drive export of 13 Dec 2026): FINN points with their MapBiomas class (`A_finn_points.csv`), the key of the blind page (`A_labels_v3_key.csv`), clear-image dates per point (`A_labels_v3_to_fill.csv`; the thumbnail URLs in it have expired), MapBiomas points (`A_mb_points_<year>.csv`) |
| `labels/A_labels_v3.csv`, `..._ai_notes.csv`, `labelling_protocol_ai.md`, `check_100_running_numbers.json` | interpreter 2, the AI model Claude (Anthropic), blind; labels frozen before the running numbers were linked to the points |
| `labels/A_labels_v3_jess.csv` | interpreter 1, the first author, blind (all 492 points) |
| `labels/labels_ai_vs_jess.csv` | both answers side by side |
| `labels/A_labels_v3_adjudicated.csv` | the first author's adjudication of the 116 conflicts (rule written before; SI S31) |
| `labels/A_labels_v3_final.csv` | final set: identical answers (326) + adjudicated (116) + 0-vs-9 pairs as 0 (50); column `origin` |
| `labels/A_labels_v3_final_S_zero_nine_blank.csv` | sensitivity: the 50 pairs left out |
| `labels/A_labels_v3_consensus.csv`, `A_labels_v3_S1..S4*.csv` | points where both agreed; sensitivity sets of the AI labels |
| `run_partA.py [labels/<file>.csv]` | cell A4 of the notebook -> `outputs/<file>/A_results_v3.csv` |
| `agreement_tables_partA.py` | kappa (2,000 bootstrap resamples, seed 20261213), cross-tabulation, adjudication, Tables S31a-S31c -> `outputs/agreement/` |
| `strata_table_partA.py` | population of the FINN sample by stratum -> `outputs/agreement/finn_population_by_stratum.csv` |
| `figure/fig_s2_check.py` | earlier figure of this check, not used in the manuscript (`figure/data/`: the A_results files and two filmstrips cut from `A_filmstrips_v3/F281.png` and `F251.png`) |

Checks (13 Dec 2026): run from the repository, `outputs/A_labels_v3_final/A_results_v3.csv` has md5
ee33380f84503128edbcf181cf89d636, the same as the analysis on the authors' computer; all other A_results and
agreement files also match. The figure rendered here (md5 ca1aa278...) differs from the manuscript file (9b0bc3ec...,
rendered with another font build) by 1-3 pixels in size only.
Main result: share of the FINN area that burned 0.104 (95% 0.062-0.152); FINN area / burned land inside the circles
9.6 (6.6-16.0); burned land mapped by MapBiomas Fire 0.090 (0.021-0.184); MapBiomas user's accuracy 0.651 (0.580-0.720);
kappa before adjudication 0.61 (0.54-0.68). The image sequences contain modified Copernicus Sentinel data (2019-2023).

**Note (13 Dec 2026, afternoon): the FINN share above is withdrawn.** The circle around a FINN record is not where FINN
puts its area. FINN v2.5 splits each daily polygon of overlapping detections into one Voronoi piece per detection and
then by land cover (Wiedinmyer et al. 2023, sect. 2.2); 71% of the sampled records are pieces of a larger polygon, and
in 62% of the polygons with more than one record all pieces share one coordinate. The share 0.104 and the ratio 9.6
mix the size of the FINN area with the position of the fire inside a 375 m to 1 km footprint. The MapBiomas results
(user's accuracy 0.651; burned land mapped by MapBiomas 0.090) and the agreement between interpreters compare two
fine-resolution views at the same point and stand. Part C of the notebook (1 km cells over the fire season) replaces
the FINN check; see `../README.md`. Files here are kept unchanged so that the numbers of that first reading can be traced.

**Note (23 Dec 2026): estimator of the burned land mapped by MapBiomas Fire.** `run_partA.py` (cell A4 of the notebook)
now uses every labelled point of the 15 strata in the two totals of this share; before, it used the burned points only
and left out the strata with fewer than two of them. The six `outputs/<label set>/A_results_v3.csv` were written again
and differ from those of 13 Dec in one row, "share of burned FINN area not mapped by MapBiomas": in the final set the
share mapped is 0.089 (0.024-0.199), before 0.090 (0.021-0.184). The md5 of `outputs/A_labels_v3_final/A_results_v3.csv`
is now 19f4b64ebfcd587e761866dc6b9f713b. The user's accuracy and the agreement tables keep their values. See
`../README.md`, section "Checks before submission (23 Dec 2026)".
