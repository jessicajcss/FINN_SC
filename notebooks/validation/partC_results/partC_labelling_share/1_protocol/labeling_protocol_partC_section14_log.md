- 2026-12-13 21:24 (procedure, not a rule; arose at 2020 k = 2-4): screening script `cand.py` added. For every
  point it lists the largest drop of the proxy (>= 0.15 below the median of the previous three usable frames, in a frame
  dated June-November, still >= 0.10 below in the next usable frame) to point the interpreter to frames worth enlarging.
  It decides no label. `pts.py` prints the proxy of chosen points per frame and `zoom.py` enlarges frames with the point
  numbers. No label changed.
- 2026-12-13 21:31 (reading of definition g, arose at 2020 k = 25-26): in a crop field (rectangular, with a crop
  cycle earlier in the year), a change confined to the field without a black phase is read as harvest or tillage. A
  change to tan, beige, pink or light brown gives 0. A change to medium or dark brown or red-brown gives 9, because
  residue burning cannot be told from moist tilled soil. A black or charred phase, or spread across field edges, gives
  1. Earlier cells reviewed (2020 k = 1-24): no field change of the 9 kind at a point; no label changed. An active-fire
  pixel (orange) without a scar in the next clear frame gives 0 (code fire), as definition d implies.
- 2026-12-13 21:31 (procedure): sheets are viewed two at a time, so within a pair a cell can be recorded before
  the one with the lower k (2020 k = 20 before 19). Labels do not depend on this order.
- 2026-12-13 21:32 (correction, 2020 k = 30): five points of fields that turn dark brown again during the season
  were first written 0 and changed to 9 under the field reading above, before the next cell was opened. Every change is
  listed in `C_label_changes_AI.csv` (script `fix.py`).
- 2026-12-13 21:49 (procedure, not a rule; arose at 2020 k = 51): `crop.py` added. It enlarges a chosen part of a
  frame (fractions of the 1,400 m frame) with the same point rings, to judge a ring centre against a patch edge. It
  decides no label.
- 2026-12-13 21:49 (reading of definition g, arose at 2020 k = 64 and 84): on red-soil crop landscapes, where the
  same field or its neighbours show the same red-brown as bare soil before the crop (May-June), a post-harvest
  red-brown confined to the field is read as bare soil and gives 0 (code field). The 9 of reading g stays for a
  medium or dark brown or red-brown field change whose colour is darker than the bare fields of the same scene, or
  with no bare-soil reference in the scene. Earlier cells checked against this reading (2020 k = 1-83): it was
  applied to k = 64 and 67, and none of the existing 9 labels (k = 25, 26, 29, 30, 33, 38, 46, 51, 65, 75) is of
  this kind; no label changed.
- 2026-12-13 21:58 (note on the reading above, arose at 2020 k = 89): the bare-soil reference of reading g is applied
  in the same way to brown paddy soils (rice fields that are bare brown in May and flooded later in the season); a
  paddy that turns the same brown as the May bare paddies gives 0 (code field), and flooding gives 0 (code water).
- 2026-12-13 22:16 (application of reading g, 2021 k = 17): a rectangular strip that turned from green to near-black
  in ten days, faded to red-brown and regreened was given 1 at low confidence at the four points inside it, because
  reading g gives 1 to a black phase; the alternative (green cover ploughed into moist soil) is recorded in the note.
  The frame colour at the points was read from the image file (mean of 3x3 pixels) to compare it with the bare fields
  of the same scene. No earlier label changed.
- 2026-12-13 (application, 2021 k = 19 and 89): a small bright red-orange patch that persists for weeks (neither a
  one-frame active-fire pixel nor a dark scar) was given 9, since the frames cannot tell its cause. 2021 finished with
  167 ones and 52 nines; no earlier label changed.
- 2026-12-13 (application, 2022 k = 26): on a dry grassland whose proxy is near 0 all season, lobed red-brown
  patches that appear in sequence with irregular edges, followed by bright green regrowth, were read as patchy burns
  and given 1 at low confidence; ring centres at lobe edges were given 9.
- 2026-12-13 (application, 2022 k = 27): a change first seen after 30 November (grey frames on the sheet) is outside
  the June-November window and gives no label, as the protocol defines the reference period.
- 2026-12-13 (application, 2022 k = 46): an active-fire pixel beside a ring followed five days later by a dark
  red-brown patch over the ring that stays low was given 1 (the fire is not followed by "no scar", so the code fire
  rule giving 0 does not apply).
- 2026-12-13 22:31 (procedure, section 7): first pass finished for all 270 cells. Repeat cells drawn with
  `numpy.random.default_rng(20261215 + year).permutation(1..90)[:9]`, the same method as the check sample:
  2020 k = 1, 30, 33, 43, 46, 48, 60, 63, 81; 2021 k = 10, 17, 21, 38, 43, 47, 54, 56, 89; 2022 k = 1, 3, 25, 27, 31,
  44, 53, 80, 90. Labels are written with `rec_rep.py` to `C_labels_AI_repeat.csv`; the first-pass files are not opened.
  Limitation recorded before the pass: the repeat is done in the same working session as the first pass (about one to
  four hours later), so recall of first-pass decisions cannot be excluded. The agreement it yields is an upper bound on
  test-retest repeatability; the independent reliability measure is the comparison with interpreter B (section 8).
- 2026-12-13 22:35 (result, section 7): repeat pass finished (27 cells, 675 points). Agreement with the first pass on
  672 of 675 points (99.6%); Cohen's kappa 0.96 on the three answers (0, 1, 9); no point changed between 0 and 1. The
  three differences involve 9: 2020 k = 46, points 13 and 17 (9 in the first pass, 0 in the repeat, after the frame
  colour at the ring centre was read from the image file and found light khaki) and 2020 k = 33, point 12 (0 in the first
  pass, 9 in the repeat). As stated before the pass, the repeat ran in the same session, so this agreement is an upper
  bound on test-retest repeatability. The estimates use the first pass (section 7); no first-pass label changed.
- 2026-12-13 22:40 (procedure, blinding of section 8): the labels of A, the notes, the repeat files and this log are
  archived unopened by B in `sealed_A/` of the repository, with their SHA-256 hashes written in `SHA256SUMS.txt` and in
  CHANGELOG.md before B labels. The hashes let any reader verify that the labels of A were not changed after B's labels
  were seen. This log names some cells and readings, so it is sealed with the labels.
- 2026-12-13 22:39 (procedure, section 8): B's three label files received (500 points each, the 60 check cells, answers
  0, 1 or 9). Only then was the archive of A opened; `sha256sum -c` confirmed every file of A against the hashes written
  before B labeled. Agreement of A and B before adjudication: `agreement_AB_before_adjudication.txt`.
- 2026-12-14 12:40 (procedure, section 8): B's adjudication of the 566 points where A and B differ received
  (`C_adjudication_<year>.csv`, 174, 173 and 219 points). At 13 points the recorded reason belonged to another answer than
  the final one, because the "apply to all decided points" button of the adjudication page set a reason without checking
  the answer (fixed in version 2 of `make_adjudication_pages.py`). B re-decided 4 of them in chat (12:45,
  `C_adjudication_corrections.csv`) and 9 on review pages (13:02, `C_adjudication_review_<year>.csv`). After the merge
  (`merge_adjudication.py`) every final answer agrees with its reason. The final answer equals A's at 544 points, B's at
  18, and neither at 4 (A 0, B 1, final 9).
- 2026-12-14 13:05 (procedure, section 3): the key of the sample (`C_cells_key_v2.csv`) and `C_design_v2.json` were sent
  by the first author and opened by A for the first time, after A's labels were sealed and the adjudication was closed.
  13:08: `C_population_v2.csv`, `C_cells_dates.csv` and `C_points_mb.csv` received. Their N per stratum equal the values
  transcribed from the C3 output on 13 December, and the FINN and MapBiomas totals per year equal those of that output.
- 2026-12-14 (procedure, section 9): estimates computed with `run_partC.py` (valmath.py md5 ace573bf..., its 26 tests
  pass). Notebook cell C5 predates this protocol: it computes a one-phase stratified total and would read the 60-cell
  adjudicated files as if they covered the 90 cells of a year, so it is not used for Part C.
- 2026-12-14 14:15 (procedure, sections 8, 10 and 11; fixed before the third reader opens the page): third reader.
  Reason: the estimates depend strongly on the interpreter (main group, FINN area / burned area 2.13 with the
  adjudicated labels, 0.85 with the labels of B in phase 2), and the adjudicator (B) kept A's answer at 544 of 566
  points after seeing A's answers and notes, so the adjudication cannot separate errors of B's blind labels from
  anchoring on A. Section 11 allows a third reader (a co-author) to adjudicate instead. The first author decided
  (chat, 14 Dec, about 14:15) that P.T.O.S. reads blind and that the readings enter as follows.
  * Points: the 105 points of the check sample where A and B differ between 0 and 1 (31 cells), and 40 control points
    where A and B agree (20 answered 1 by both, 20 answered 0 by both), drawn among the agreed points of the same
    31 cells with `numpy.random.default_rng(20261216)`; the same generator renumbers the cells 1 to 31 in random order.
    `third_reader_key.csv` (item, year, k, point, type, answer_a, answer_b) stays with the authors.
  * Page `C_third_reader.html` (`make_third_reader_page.py`): the frames of the check pages; the points to judge are
    marked; no answer, code or note of A or B, no k and no stratum. A bilingual guide (Portuguese and English) opens the
    page: section 4 of this protocol verbatim with a translation, a step-by-step procedure that follows definitions
    (a) to (h), the usual confusions, and eight examples from cells outside the 31 (`guide_strip.py`): E1 and E2 from
    a cell outside the check sample labeled only by A (2021 k = 32, points 13 and 12, clear burns), E3 to E7 from points
    where A and B agree in check cells without a 0-1 disagreement (2021 k = 52 points 11, 16, 17 and 13; 2021 k = 37
    point 23; 2020 k = 57 point 3; 2022 k = 89 point 23), and E8 an illustration of cloud, shadow and missing data with
    no label (2022 k = 41). The readings of A logged in this section are not given to the third reader. Answers 0, 1 or
    9, confidence (high or low) optional, comment optional; export `C_third_reader.csv` (item, point, answer, conf,
    comment). The file must hold all 145 points before it is used.
  * Use in the estimates: at the 105 points, the answer of the third reader becomes the final answer
    (`C_labels_<year>_adj.csv` are rebuilt) and the two-phase estimate with these labels is the primary estimate. The
    estimate with the adjudication by B (14 Dec, results of 13:21) becomes sensitivity analysis 7. The other 461
    differing points (one answer 9) keep the adjudication by B. Control points keep the common answer of A and B. Reported:
    agreement and Cohen's kappa of the third reader with A and with B at the 105 points, and with the common answer at
    the 40 controls.
- 2026-12-16 13:02 (procedure, sections 8 to 10): the readings of the third reader (P.T.O.S.) received,
  `C_third_reader.csv` (SHA-256 8adc9ec5...). Checks: 145 rows, each item and point once, the same items and points as
  `third_reader_key.csv`, answers 0, 1 or 9 (0 at 94 points, 1 at 44, 9 at 7), confidence h, l or blank. As fixed on
  14 Dec 14:15, at the 105 points where A and B differ between 0 and 1 the third reader's answer is the final answer
  (`merge_third_reader.py`: `C_adjudication_third_reader.csv`, `C_labels_<year>_adj_third_reader.csv`), the two-phase
  estimate with these labels is the primary estimate (`run_partC.py ... adj_third_reader`, results in
  `results_third_reader/`), and the estimate with the adjudication by B is sensitivity analysis 7. Agreement
  (`agreement_third_reader.txt`): at the 98 disputed points the third reader answered 0 or 1, the answer equals A's at
  81 (82.7%, kappa 0.41) and B's at 17; the final answer changed against the adjudication by B at 28 of 105 points
  (0 to 1 at 16, 0 to 9 at 7, 9 to 0 at 4, 1 to 0 at 1); controls: 20 of 20 agreed 0 and 19 of 20 agreed 1 kept.
  The answers are used as given. Four comments may not fit their answer and are listed for the authors: item 13
  point 13 (2022 k = 43, answer 0, comment "Queima 09/16"), item 23 point 22 (2022 k = 21, answer 0, "10/02 parece
  ser queima"), item 30 point 14 (2022 k = 34, answer 1 with low confidence, the reader unsure whether a patch that
  barely touches the ring counts; definition (a) gives 0 when the patch touches the ring but not its center) and item
  13 point 25 (2022 k = 43, answer 0 with low confidence, "light brown patch, could be a burn"). One point of a
  phase-2 cell weighs 8.9 km2 in 2022 S1 (k = 43 and 21) and 118.1 km2 in 2022 S4a (k = 34). Dates in the comments
  are written month/day.
- 2026-12-17 08:50 (procedure, sections 8 to 10; fixed before the third reader sees the confirmation page): at the
  first author's request (chat, 17 Dec 08:46), the third reader is asked to confirm the four points whose comment may
  not fit the answer: item 13 points 13 and 25, item 23 point 22 and item 30 point 14. Page
  `C_third_reader_confirm.html` (`make_third_reader_confirm_page.py`): the same frames and guide, the rule and
  definition (a), and the reader's own earlier answer, confidence and comment; nothing of A or B. At each point the
  reader chooses an answer (keeping the earlier one is allowed) and writes a comment; export
  `C_third_reader_confirm.csv` (item, point, answer_before, answer, conf, comment). Use: the confirmed answers replace
  the earlier ones at these four points only (`C_third_reader.csv` stays as received), the merge and the estimates are
  rerun, and the estimates of 16 Dec (before the confirmation, `results_third_reader/`) are kept as a documented
  version. No other point is reopened.
- 2026-12-17 11:48 (procedure, sections 8 to 10): the third reader's confirmation received, `C_third_reader_confirm.csv`
  (SHA-256 22b8f99e...). Checks: exactly the four points named at 08:50, `answer_before` equal to the answers of
  16 Dec, answers 0, 1 or 9, a comment at each point. Item 13 point 13 (2022 k = 43) changed from 0 to 1 ("Queimada em
  09/16"); item 23 point 22 (2022 k = 21) from 0 to 1 ("Queima em 09/17"); item 30 point 14 (2022 k = 34) from 1 to 0
  (the burn lies around the ring, not inside); item 13 point 25 kept 0. Applied as fixed at 08:50 with
  `merge_third_reader.py --confirm` (outputs ending in `_confirmed`); the merge without `--confirm` reproduces the files
  of 16 Dec byte for byte. Primary estimate rerun (`run_partC.py ... adj_third_reader_confirmed`, results in
  `results_third_reader_confirmed/`); the estimate of 16 Dec becomes sensitivity analysis 8. After the confirmation the
  third reader equals A at 80 and B at 18 of the 98 disputed points answered 0 or 1; controls unchanged.
- 2026-12-17 17:30 (erratum to the entries of 2026-12-13 22:40 and 22:39, found in the audit of the Part C
  calculations): those entries say that the SHA-256 hashes of the labels of A were written before B labeled and that
  `sha256sum -c` confirmed the files of A against hashes written before B labeled. That is wrong. The recorded times
  are: A labeled the 270 cells from 21:23 to 22:29 and the 27 repeat cells from 22:30 to 22:34 (CHANGELOG 2026-12-13 f);
  B's three files arrived at 22:36 with the header only and at 22:39 complete; `sealed_A/partC_labels_A_sealed.zip` and
  `sealed_A/SHA256SUMS.txt` were written at 22:40, the time stored for every file in the zip. The hashes therefore show
  only that the files of A did not change after 22:40, and the check at 22:40 compared them with hashes written in the
  same minute. That the labels of A were complete before the labels of B arrived rests on the recorded times, not on
  the hashes. The blinding of section 8 held: the labels of A were shared with B only after her three files existed.
  The entries above are left as written; CHANGELOG.md (2026-12-17 e), `sealed_A/README.md`,
  `partC_labelling_share/README.md` and the validation README carry the correction, and SI v3.13 (Section S32,
  Interpreters) states the order of events.
- 2026-12-18 12:55 (procedure, sections 8 to 10; fixed before the first author opens the page): repeat labeling of the
  60 check cells by B. Reason: on 18 Dec (chat, 12:04) the first author suspected errors in her labels of 13 Dec. A
  screen of those labels (Claude, 18 Dec) found 7 check cells with all 25 points answered 0 (2020 k = 57; 2021 k = 35,
  43, 52, 55; 2022 k = 40, 47) and 1 with all 25 answered 9 (2020 k = 71), a pattern that the keys 0 and 9 of the
  pages `C_check_<year>.html` give in one stroke (each fills the 25 points and closes the cell) and that can also be a
  true answer, and 15 check cells with fewer than 13 points answered 0 or 1. Choices of the first author (chat, 18 Dec
  12:44 to 12:52): all 60 check cells are labeled again, not only the cells flagged by the screen, so that the cells
  repeated do not depend on the earlier answers; the repeat replaces the labels of 13 Dec as sensitivity set 3; the
  review page `C_rotulos_B_conferir.html` (18 Dec), which shows her answers of 13 Dec in 33 cells, had not been opened
  and is not used; the keys that fill a whole cell are removed. Page `C_reteste_B_60.html` (SHA-256
  8143d341a70ca1bd9aa0aa89ffa91bb3e72da026123419d7a2e4bfd6d9770f53): the frames, dates, frame order and definition
  paragraph of the pages of 13 Dec, unchanged; the 60 cells in one random order (cells sorted by year and k, then
  `numpy.random.default_rng(20261218).permutation(60)`), numbered 1 to 60; no k, stratum, FINN or MapBiomas value, or
  label of A, of B, of the adjudication or of the third reader; a new browser storage key, so the answers of 13 Dec do
  not load. Mechanics: keys 0, 1 and 9 set the selected point only; setting all 25 points to 0 or 9 takes a button and
  a confirmation and leaves the item open; Enter shows the 0/1/9 summary of the item and a second Enter closes it.
  Export `C_reteste_B_60.csv` (item, point, answer). The item key `reteste_B/sealed/C_reteste_B_60_key.csv` (item,
  year, k, n_frames; SHA-256 2942124f14fc3054b6ce90a173d6941c2372408f2d78d117eaaa7480eb2c1a8d) stays closed until that
  export exists. Blinding: the page hides every earlier label and the identity of each cell, but B is not naive to the
  study: on 13 and 14 Dec she saw the labels of A at the points she adjudicated, and later the answers of the third
  reader and the estimates. Use: the repeat labels replace the labels of 13 Dec as sensitivity set 3 ("labels of B in
  the check cells") in Tables S32c and S32e, Figure 7c, the paired diagnostics and the main text, computed with the
  same estimator and the same rule for phase 2 (a cell with fewer than 13 points answered 0 or 1 leaves phase 2). The
  labels of 13 Dec stay unchanged in `labels/` and are reported in the SI as the first session, with this reason and
  date; the agreement between the two sessions is reported as the repeatability of B. The final labels and the primary
  estimate (1.76) do not change; the adjudication and the third reader are not reopened. Every returned item is used
  as exported; no item or point is reopened after the export; if fewer than 60 items come back, the set uses those
  returned and the count is stated.
- 2026-12-19 14:17 (procedure, sections 8 to 10): the repeat labels of B received (chat, 19 Dec 14:10),
  `C_reteste_B_60.csv` (SHA-256 455a2888ba1e000a048143d53d1342d97c6fc3c80703606d6c029f08d5c59124). Checks: 60 items
  with 25 points each, answers 0, 1 or 9, no duplicate. The sealed key was opened only after the export existed; its
  SHA-256 equals the value written at 12:55 on 18 Dec, and the permutation rebuilt from the seed gives the same key.
  Deviation from the entry of 18 Dec 12:55: the first author states (chat, 19 Dec 14:10) that before the repeat
  session she read the guide written for the third reader (`C_third_reader.html`: section 4 with a Portuguese
  translation, rules (a) to (h), nine steps, seven confusions and eight examples) and concluded that on 13 Dec she had
  been mislabeling 9 against 0. The guide was written by Claude (interpreter A). Its examples E3 to E7 show answers on
  which A and B agreed on 13 Dec at points of four check cells (2021 k = 52 and 37, 2020 k = 57, 2022 k = 89), and E8
  shows clouds, shadow or missing data in check cell 2022 k = 41. The repeat therefore read the definitions of section
  4 as the guide explains them, as the third reader did, and is not independent of A in that respect. The rule of 18
  Dec 12:55 is applied as fixed, and this deviation is reported with the results.
- 2026-12-20 23:35 (reporting, sections 8 to 10): at the first author's instruction (chat, 20 Dec 23:13), the
  manuscript v6.22 and the SI v3.19 describe the labeling as one sequence under the rule of Section 4 and its guide. A
  labels the 270 cells; B labels the 60 check cells with the guide (second session); the final labels are those of A
  except at the points where the first session of B differed from A, decided by the third reader with the guide (105
  points between 0 and 1) and by the first author (461 points with one answer 9). The first session of B is reported
  in one sentence of Section S32 (453 answers 9, 15 check cells without a value, ratio 0.85 (0.52 to 1.59), agreement
  between the sessions 90.6%, kappa 0.59) and in one parenthesis of the main text, as the entry of 18 Dec 12:55
  requires. Fact recorded with it: the check pages of 13 Dec showed the rule of Section 4 without the operational
  definitions (a) to (h), which Section 4 says both interpreters receive; the page of the second session showed the
  same paragraph, and B states that she had read the guide, which holds Section 4 in full. Sensitivity set 3 with the
  second session (`scripts/reteste_B.py`, outputs in `reteste_B/results/`, labels in
  `labels/C_labels_<year>_B_repeat.csv`): main group 2020 to 2022, burned area 4,054 km2 (3,046 to 5,249), FINN area /
  burned area 1.70 (1.32 to 2.27), with all 33 check cells of the main group; A and B agree at 96.5% of 1,448 points,
  kappa 0.71; the script first reproduces the set-3 values of the first session delivered on 17 Dec. Sensitivity sets
  7 (adjudication by B at the 105 points, 2.13) and 8 (third reader before the confirmation, 1.71) leave Table S32c
  and Figure 7c and stay in one sentence of the SI; set 6 stays declared as not made; the paired diagnostics of 18 Dec
  (Table S32e of SI v3.18), which explained the first session, are no longer reported and stay in `review_round3/`.
  The final labels and the primary estimate (1.76) are unchanged, and the adjudication and the third reader were not
  reopened. The labels of both sessions stay in `labels/`.
- 2026-12-21 12:20 (reporting, sections 8 to 10): at the first author's instruction (chat, 21 Dec 11:40 and 11:50), the
  manuscript v6.23 and the SI v3.20 tell the labeling in three steps, in the order in which it was made. Step 1: A
  labels the 270 cells (13 Dec). Step 2: B labels the 60 check cells blind to A (13 Dec; the first session of the
  entries above). Step 3, after A wrote the guide (14 Dec): the third reader decides the 105 points where A and B
  differed between 0 and 1 (16 and 17 Dec), and B, having read the guide, labels the 60 check cells again (18 and 19
  Dec; the second session). Nothing is relabeled and no estimate changes: the final labels are those of A except at the
  566 points where A and B differed in step 2 (third reader at the 105; decision of B of 13 and 14 Dec, made with both
  answers in view and before the guide, at the 461 with one answer 9), the primary estimate is 1.76 (1.36 to 2.35), and
  sensitivity set 3 uses the labels of B of step 3, 1.70 (1.32 to 2.27). Reporting of step 2: the first author asked
  that the ratio with her labels of step 2, 0.85 (0.52 to 1.59), leave the main text; it stays in one sentence of
  Section S32 (step 2), as the entry of 18 Dec 12:55 requires for the first session, and the main text gives the
  agreement of A and B in step 2 (kappa 0.49) and in step 3 (kappa 0.71). The statements of range (1.41 to 2.29) now
  name the six comparable label sets of Table S32c (final labels, sets 1, 2 and 3, and the two of set 4), which are
  the six drawn in Figure 7c; the titles of that panel and of the figure no longer say "every label set". New counts
  reported with the steps (`scripts/reteste_B.py`, section 6; `reteste_B/results/C_three_steps_points.csv` and
  `C_table_A_by_B_first_session.csv`): at the 105 points the third reader judged 98 (A at 80, B of step 2 at 18) and B
  of step 3 judged 100 (A at 75, her answer of step 2 at 25); the two agreed at 76 of the 93 points that both judged;
  at the 461 points the label of B of step 3 equals the final label at 420 (418 of the 450 where B had answered 9, 2 of
  the 11 where A had); over the 566 points it equals the final label at 496 and the label of A at 504. Limit stated in
  the SI: the readings of step 3 followed a guide written by A, and B had seen labels of A, so they are not independent
  of A; the human labels independent of A are those of step 2. The adjudication and the third reader were not
  reopened, and the labels of every step stay in `labels/`.
