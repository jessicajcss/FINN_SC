# Part C labelling package, FINN SC validation | Pacote de rotulagem da Parte C

This folder gathers, in one place, everything used to label burned area in Part C of the validation of FINN for
Santa Catarina: the protocol, the guide, the labelling pages and every label file. Part C compares the FINN area with
the burned area seen in daily Sentinel-2 images in 1 km cells (UTM 22S) from June to November of 2020, 2021 and 2022.
The sample has 270 cells (90 per year, eight strata) with 25 points each (5 x 5, 200 m apart). Each point is labeled
1 (burned in the season), 0 (nothing new) or 9 (cannot be judged).

Esta pasta reúne tudo o que foi usado para rotular a área queimada na Parte C da validação do FINN em Santa Catarina:
o protocolo, o guia, as páginas de rotulagem e todos os arquivos de rótulos. A Parte C compara a área do FINN com a
área queimada vista em imagens diárias do Sentinel-2, em células de 1 km, de junho a novembro de 2020 a 2022. São 270
células (90 por ano) com 25 pontos cada. Cada ponto recebe 1 (queimou na estação), 0 (nada novo) ou 9 (não dá para
julgar).

All files here are copies. The working copies stay in `notebooks/validation/partC_results/` (labels, scripts,
results), and `MD5SUMS.txt` lists the hash of every file in this folder.

## Who labeled what, in order

1. **Protocol** frozen on 13 Dec 2026, 21:18 local time, before any Part C label existed
   (`1_protocol/labeling_protocol_partC.md`). Section 4 holds the rule and the operational definitions (a) to (h).
   Later procedure entries and readings are in the section-14 log.
2. **Interpreter A**, the AI model Claude (Anthropic), labeled all 270 cells on 13 Dec (21:23 to 22:29) on the blind
   pages `3_pages/1_interpreter_A/C_labelling_<year>.html`, which show only a running number k and the frames. A's
   labels were sealed in a SHA-256-hashed archive before interpreter B labeled (`1_protocol/sealed_A_SHA256SUMS.txt`).
   A relabeled 27 cells in a repeat pass (672 of 675 points the same, kappa 0.96, same session).
3. **Interpreter B**, the first author, labeled the 60 check cells (20 per year, random) blind to A on the pages
   `3_pages/2_interpreter_B_check/C_check_<year>.html`, which print the rule of section 4.
4. **Adjudication by B** of the 566 points where A and B differ (13 and 14 Dec), on
   `3_pages/3_adjudication_B/C_adjudication_<year>.html`, which show the answers of A and B and A's note. The
   whole-cell reason button of these pages set a reason without checking the answer, which produced 13 conflicts;
   B re-decided 4 of them in chat and 9 on `C_adjudication_review_<year>.html` (a corrected version of the pages).
5. **Third reader** (P.T.O.S.), blind to A and B, read 145 points on `3_pages/4_third_reader/C_third_reader.html`
   (14 to 16 Dec): the 105 points where A and B differ between 0 and 1, and 40 controls where they agree. The page
   opens with the guide. The use of these answers was fixed before the reader opened the page: at the 105 points the
   third reader's answer is final, and the estimate with B's adjudication became a sensitivity analysis.
   On 17 Dec the reader was asked to confirm four points whose comment may not fit the answer
   (`3_pages/4_third_reader/C_third_reader_confirm.html`); the rule of use is in the section-14 log.

## Folders

* `1_protocol/`: the frozen protocol, the section-14 log (refinements, procedure entries, the third-reader rule) and
  the hashes of A's sealed archive.
* `2_guide/`: the labeling guide in Portuguese and English (HTML and PDF), with eight worked examples. It was written
  on 14 Dec for the third reader, after A and B had labeled; A and B worked from section 4 of the protocol. Examples
  E1 and E2 come from a cell outside the check sample labeled only by A, E3 to E7 from points where A and B agree,
  and E8 is an illustration without a label. `guide_images/` holds the example images.
* `3_pages/`: the self-contained HTML pages, in the order they were used. They open offline in any modern browser.
  Answers typed on a page stay in that browser until exported as CSV.
* `4_labels/`: `C_check_sample.csv` (which cells are in the check sample) and, in four subfolders, the labels of A
  (with notes, the repeat pass and the label changes), the labels of B, the adjudication by B (as received, the
  corrections, the review and the merged file, with the agreement before and after it), and the third reader (as
  received, the key that maps item to year and cell and gives the answers of A and B, the agreement, the labels of
  16 Dec `C_labels_<year>_adj_third_reader.csv`, the confirmation of four points `C_third_reader_confirm.csv` and the
  final labels `C_labels_<year>_adj_third_reader_confirmed.csv` used in the primary estimate).

## Agreement in short

* A and B, before adjudication: 89.9% on the 1,036 points labeled 0 or 1 by both, Cohen's kappa 0.49; B used 9 at
  453 points and A at 14.
* Third reader at the 98 disputed points answered 0 or 1, after the confirmation of 17 Dec: same answer as A at 80
  (81.6%, kappa 0.40) and as B at 18;
  controls 39 of 40 equal to the common answer of A and B.

The estimates and their sensitivity analyses are in `notebooks/validation/partC_results/results_third_reader/` and
in the README section "Part C results with the third reader".

**Erratum (17 Dec 2026), item 2 above.** The archive of A and its SHA-256 hashes were written at 22:40, one minute after
the labels of B arrived (22:39), and not before B labeled. The hashes show that the labels of A did not change after
22:40; that A had finished at 22:34 rests on the recorded times (section-14 log, entry of 17 Dec 2026). The labels of A
were shared with B only after her files existed.
