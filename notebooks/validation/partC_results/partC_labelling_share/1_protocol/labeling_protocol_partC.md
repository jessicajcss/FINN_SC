# Part C labeling protocol: an AI interpreter with a blind human check

FINN_SC validation, Part C (Sentinel-2 burned area in 1 km cells, June to November 2020, 2021 and 2022).
Written and frozen on 13 December 2026, before any Part C label existed. Its md5 is recorded in `CHANGELOG.md` and in the
project note of round 39. Any later change is listed in Section 14 with its date and reason.

## 1. Purpose

Part C estimates the land that burned in the fire season in a stratified random sample of 1 km cells and compares it with
the FINN area of the same cells and months (notebook `validation_S2_TROPOMI.ipynb`, cells C1-C6). Each sampled cell carries
25 systematic points that receive a label from daily Sentinel-2 images. On 13 December the first author decided that the
AI model would label all 270 cells and that she would check them, to limit the fatigue of one person reading 6,323 frames.
Errors in reference labels can bias accuracy and area estimates substantially (Foody 2010). This protocol therefore fixes
the response design before labeling (Olofsson et al. 2014), measures the AI interpreter against a blind human
interpreter on a random subsample, and carries the measured difference into the estimate through a two-phase design
(Section 9).

## 2. Material

**Pages.** `C_labelling_2020.html` (md5 76fc1dcf...), `C_labelling_2021.html` (706c12d4...) and `C_labelling_2022.html`
(7c525ffd...), written by cell C4b of the notebook from the Colab run of the first author. Each holds 90 cells in random
order, identified only by a running number k. The pages hold 2,243, 2,081 and 1,999 frames (7 to 36 per cell). Each frame
is a daily Sentinel-2 L2A mosaic (1 May to 14 December) that passed the cell-level Cloud Score+ filter (mean cs_cdf over
the cell >= 0.60; Pasquarella et al. 2023). Each frame shows 1,400 m x 1,400 m in UTM 22S at 240 x 240 px (5.8 m per
pixel), in false color (red = B12, green = B8A, blue = B4, linear stretch 0 to 4,000, that is reflectance 0 to 0.4), as
JPEG. A white outline marks the cell and yellow rings of 20 m radius mark the 25 points (5 x 5, 200 m apart). Point 1 is
the north-west point and points are numbered by rows. Black areas with straight edges are pixels without data at the edge
of a Sentinel-2 swath. The cloud filter used only valid pixels, so some frames are partly empty.

**Point values.** For every frame and point, `extract.py` (md5 3610c3ed...) takes the mean of the 3 x 3 pixels at the
point, a 17 m square inside the ring, and writes `series.csv` (85563f55...). The table holds R, G and B and the proxy
(G - R)/(G + R). The proxy follows the Normalized Burn Ratio of Key and Benson (2006), (TM4 - TM7)/(TM4 + TM7), with the
Sentinel-2 bands B8A and B12 of the preview. It is approximate: the values are 8-bit, compressed, and saturate at
reflectance 0.4. A point where every channel is below 15 is marked as no data (this also marks open water). The proxy
is used to locate and date changes at a point, never as a threshold or as a label.

**Viewing sheet.** For each cell, `sheet.py` (a04702a8...) draws the frames in time order at 128 px with their dates (grey
captions outside June to November). Beside them it draws the 25 proxy trajectories, laid out like the points, with the
season shaded and bright frames (mean of R, G and B >= 190) marked. Image chips beside the trajectory of each point
follow the display of TimeSync (Cohen et al. 2010). When a patch edge lies near a point, the interpreter also views the
frames at 240 px or enlarged crops around the point. The display was tested on one cell (2020, k = 1) before this
protocol was frozen. That cell is labeled after the freeze, like the others.

## 3. Interpreters and blinding

**Interpreter A (all 270 cells).** Claude, an AI model of Anthropic (model identifier of the session: claude-opus-5-5),
reading the sheets as images in the work session. A has no access to the key of the sample (`C_cells_key_v2.csv`), the
strata, or the FINN and MapBiomas values of the cells, and opens no FINN or MapBiomas data while labeling. The C4 run log
the first author shared on 13 December listed the cell identifiers (with their grid indices) in the order of k. A does not
use them.

**Interpreter B (check sample).** The first author labels the check sample (Section 8) blind to the labels of A, using the
same images on `C_check_<year>.html`. She adjudicates the disagreements afterwards.

Both interpreters see only k and the frames.

## 4. Labeling rule

**Rule of the notebook (written on 13 December before the sample was drawn), verbatim.** A point is 1 (burned in the
season) if, in a frame dated 1 June to 30 November, it lies inside a dark (black to dark brown) or red-brown patch with a
sharp edge that was absent at the point in an earlier clear frame. 0: nothing new at the point in the season
(unchanged; gradual browning without an edge; a field that turns tan or light brown, as after harvest or tillage; a scar
already present in May that does not newly appear). 9: the point cannot be judged (cloud, shadow, smoke or haze over the
point in the deciding frames; a dark change confined to a rectangular field without a black phase).

**Operational definitions (fixed with this protocol; both interpreters receive them).**
- (a) The point is judged at the center of its ring. A patch that touches the ring but not its center gives 0 (note
  "edge").
- (b) An earlier clear frame is the latest frame before the change in which the point is free of cloud, haze, shadow and
  missing data.
- (c) The emergence date is the date of the first frame in which the patch covers the point. A scar counts when that date
  falls from 1 June to 30 November. Frames before 1 June and after 30 November are reference only. A burn between the
  last May view and the first June view therefore counts. A burn at the end of November first seen in December does not.
- (d) A dark patch seen in one frame only is a cloud shadow or haze if the next clear frame, within 10 days, shows the
  surface as before. A patch seen only in the last in-season frame, with no later clear frame, is judged on its shape and
  color and labeled with low confidence.
- (e) Black areas with straight edges along the swath are missing data, not scars. Dark features present from May
  (water, relief shadow, dark forest) give 0.
- (f) A point with a scar in May that darkens again with a new edge during the season gives 1 (note "reburn").
- (g) A dark change confined to one rectangular field without a black phase gives 9, as the rule says. The same change
  with a black or charred phase, or spreading across field edges, gives 1. A change to tan or light brown gives 0.
- (h) The answer is 9 when the frames that would decide are unusable at the point (cloud, haze, shadow, missing data).
  When clear frames before and after a gap show the same surface, the answer is 0, with the length of the gap noted when
  it exceeds 20 days. Scars of grass fires can fade within weeks, so such gaps can hide burns (Section 11).

**Records of A.** For each point: the answer (0, 1 or 9); the confidence (h or l) for every 1, every 9 and every 0 judged
at a patch edge; the emergence frame for every 1; and a note code (edge, shadow, haze, nodata, field, fade, reburn,
lastframe, gap). For each cell: a short note.

## 5. Procedure of interpreter A

1. Cells are labeled in the order of k within each year: 2020, then 2021, then 2022.
2. For each cell, A views the sheet, looks for any patch that newly appears in the season, and views the frames before and
   after each such patch at full size. A decides every point by Section 4. For every point labeled 1, and for every point
   near a patch edge, A also reads the proxy trajectory (a drop at the emergence date). When the image and the trajectory
   disagree, the image decides, because the rule is visual, and the disagreement is noted.
3. The 25 answers and the notes are written to `C_labels_AI_<year>.csv` and `C_notes_AI_<year>.csv` before the next cell
   is opened.
4. A label is not changed after it is written, except under Section 6.

## 6. Refinements during labeling

When a case is not covered by Section 4, A applies the nearest definition. If a new definition is needed, A adds it to
Section 14 with the date, time, year and k of the cell where it arose and the reason. A then reviews every cell labeled
before it under the new definition and lists every changed label. No refinement may use the key, the strata, or FINN or
MapBiomas data.

## 7. Repeatability of interpreter A

After the first pass, A labels again 27 cells (9 per year, drawn with numpy `default_rng(20261215 + year)` from the 90
k of each year) from the sheets, without opening the first labels (`C_labels_AI_repeat.csv`). Point-level agreement and
Cohen's kappa (Cohen 1960) between the two passes are reported. The estimates use the first pass.

## 8. Human check and adjudication

**Check sample (drawn on 13 December 2026 at 21:12 local time, before any label).** For each year, a random permutation
of k = 1 to 90 (numpy `default_rng(20261214 + year)`); its first 20 cells form the check sample (`C_check_sample.csv`,
md5 f9e386e2...; `make_check_pages.py`, ab51605b...). The draw used only k. Pages: `C_check_2020.html` (e37caa3e...),
`C_check_2021.html` (73c7ed6f...), `C_check_2022.html` (634a009e...).

**Labels of B.** The first author labels the 60 cells by the rule of Section 4 and exports `C_labels_<year>_B.csv`. The
labels of A are shared with her only after the three files exist.

**Adjudication.** B decides every point where A and B differ (including 9 against 0 or 1) by the rule of Section 4,
seeing both answers and the note of A. Each decision is recorded with a reason (`C_adjudication.csv`: year, k, point,
answer_A, answer_B, final, reason). Points where A and B agree keep the common answer. The final labels of the 60 cells
are `C_labels_<year>_adj.csv`.

## 9. Estimation (fixed before labeling)

**Cell values.** The burned fraction of a cell is the number of points labeled 1 divided by the number labeled 0 or 1;
it is missing when fewer than 13 points are labeled 0 or 1. The burned area of a cell is that fraction times 1 km2.

**Two phases.** Phase 1 is the stratified random sample of 90 cells per year (strata of notebook cell C3), measured by A
(a1). Phase 2 is the simple random subsample of 20 cells per year, measured by the adjudicated labels (a2). The primary
estimate of the burned area of a group of strata is the phase-1 total plus the double-expansion estimate of the total
difference (two-phase sampling; Cochran 1977; Särndal et al. 1992):

T = sum over year and stratum of N_yh x mean(a1) + sum over years of (n1_y / n2_y) x sum over phase-2 cells of
(N_yh / n1_yh) x (a2 - a1),

where N_yh is the number of cells of stratum h in year y, n1_yh the phase-1 cells with a value, and n1_y and n2_y the
phase-1 and phase-2 cells of the year with values. The code is `valmath.two_phase_total` (`valmath.py` ace573bf...,
`tests/test_valmath.py` 6ec359c6...). Its tests show that T equals the true total when both phases are a census, and
that over 1,500 synthetic samples T is unbiased for the phase-2 measure while the phase-1 total alone is biased.

**Groups.** The main group is the cells with FINN area and the cells next to them (S1, S2, S3a, S4a). The other groups
are the FINN cells (S1, S2), the other cells near fires (S3b, S4b), the far cells (S5g, S5o) and all cells. Results are
given by year and for the three years together.

**Interval.** 95% percentile interval of 1,000 bootstrap replicates (`valmath.two_phase_bootstrap`, seed 20261213). Each
replicate resamples the phase-1 cells within year x stratum, and each cell keeps its phase-2 status. This approximates
the two-phase design.

**FINN comparison.** The census FINN area of a group divided by T, with the interval from the bounds of T.

**Agreement.** Between A and B before adjudication, and between A and the adjudicated labels: percent agreement and
Cohen's kappa on points labeled 0 or 1 by both, the full cross-tabulation including 9, and, per cell, the correlation and
mean difference of the burned fractions.

**Other outputs as in notebook cell C5.** Exact 95% interval of the share of cells with any burned point per stratum
(Clopper and Pearson 1934). MapBiomas omission and commission at the points, computed with the final label set (A outside
the check sample, adjudicated inside).

## 10. Sensitivity analyses (fixed before labeling)

1. A alone (phase-1 total, without correction).
2. A with the 60 check cells replaced by their adjudicated labels.
3. Two-phase estimate with the labels of B in place of the adjudicated labels.
4. Answers 9 counted as 0, and as 1.
5. Cells whose longest gap between clear days in the season is at most 20 days.
6. Any review of the labels of A by the first author outside the check sample is reported as a sensitivity set and never
   replaces the primary estimate.

## 11. Limitations stated in advance

- An AI model as the main interpreter of reference images is uncommon. In Part A, its point labels agreed with the first
  author's at kappa 0.61 before adjudication. The check sample measures this agreement for Part C, and the two-phase
  estimate corrects the total for the average difference. The correction itself is uncertain because it rests on 60
  cells.
- One burned point weighs N_yh / (25 n1_yh) km2 in the phase-1 total: 26 to 38 km2 in S4a, and 131 to 179 km2 in S4b and
  S5o. In phase 2 the weight grows by n1_y / n2_y = 4.5. Interpreter errors in the large strata therefore dominate the
  uncertainty of the total of all cells. The main group is less exposed.
- The images are 8-bit previews resampled from 10 to 20 m bands. Small or low-severity burns, burns that regrow within
  days, and scars that fade between two clear frames can be missed. The burned area is a lower estimate where clear frames
  are sparse.
- The season window is set by the first frame that shows a scar (definition c).
- One of the two interpreters adjudicates. A third reader (a co-author) can adjudicate instead if the authors prefer, and
  the protocol is otherwise unchanged.
- In cells with more than 36 clear days, the frames shown are 36 evenly spaced days.

## 12. Reporting of AI use

The role of the AI model as interpreter A, the human check, and the agreement are reported in the Methods and in the
Supporting Information. The AI use is disclosed in the Acknowledgments, as the ES&T author guidelines require. Labels,
notes, sheets, this protocol and the scripts are archived in the FINN_SC repository.

## 13. Files

`labeling_protocol_partC.md` (this file); `extract.py`, `series.csv`, `sheet.py`, `sheets/`; `make_check_pages.py`,
`C_check_sample.csv`, `C_check_<year>.html`; `C_labels_AI_<year>.csv`, `C_notes_AI_<year>.csv`, `C_labels_AI_repeat.csv`;
`C_labels_<year>_B.csv`, `C_adjudication.csv`, `C_labels_<year>_adj.csv`. Code of the estimates: `valmath.py` and notebook
cells C5-C6.

## 14. Log of refinements

(none at the freeze)

## References

Clopper, C. J.; Pearson, E. S. The use of confidence or fiducial limits illustrated in the case of the binomial.
Biometrika 1934, 26 (4), 404-413. https://doi.org/10.2307/2331986

Cochran, W. G. Sampling Techniques, 3rd ed.; Wiley: New York, 1977.

Cohen, J. A coefficient of agreement for nominal scales. Educ. Psychol. Meas. 1960, 20 (1), 37-46.
https://doi.org/10.1177/001316446002000104

Cohen, W. B.; Yang, Z.; Kennedy, R. Detecting trends in forest disturbance and recovery using yearly Landsat time
series: 2. TimeSync - Tools for calibration and validation. Remote Sens. Environ. 2010, 114 (12), 2911-2924.
https://doi.org/10.1016/j.rse.2010.07.010

Foody, G. M. Assessing the accuracy of land cover change with imperfect ground reference data. Remote Sens. Environ.
2010, 114 (10), 2271. https://doi.org/10.1016/j.rse.2010.05.003

Key, C. H.; Benson, N. C. Landscape Assessment (LA): Sampling and analysis methods. In FIREMON: Fire Effects Monitoring
and Inventory System; Lutes, D. C. et al., Eds.; Gen. Tech. Rep. RMRS-GTR-164-CD; USDA Forest Service, Rocky Mountain
Research Station: Fort Collins, CO, 2006; pp LA-1-LA-55.

Olofsson, P.; Foody, G. M.; Herold, M.; Stehman, S. V.; Woodcock, C. E.; Wulder, M. A. Good practices for estimating
area and assessing accuracy of land change. Remote Sens. Environ. 2014, 148, 42-57.
https://doi.org/10.1016/j.rse.2014.02.015

Pasquarella, V. J.; Brown, C. F.; Czerwinski, W.; Rucklidge, W. J. Comprehensive quality assessment of optical satellite
imagery using weakly supervised video learning. In Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition
Workshops (CVPRW), 2023; pp 2125-2135. https://doi.org/10.1109/CVPRW59228.2023.00206

Särndal, C.-E.; Swensson, B.; Wretman, J. Model Assisted Survey Sampling; Springer: New York, 1992.

Wiedinmyer, C.; Kimura, Y.; McDonald-Buller, E. C.; Emmons, L. K.; Buchholz, R. R.; Tang, W.; Seto, K.; Joseph, M. B.;
Barsanti, K. C.; Carlton, A. G.; Yokelson, R. The Fire Inventory from NCAR version 2.5: an updated global fire emissions
model for climate and chemistry applications. Geosci. Model Dev. 2023, 16 (13), 3873-3891.
https://doi.org/10.5194/gmd-16-3873-2023
