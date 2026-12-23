# Labelling protocol of the AI interpreter (A_labelling_v3, 12 Dec 2026)
Interpreter: the AI model (Claude, Anthropic), blind to source (images read by running number k only; k->id map kept in private/,
not read before all labels are written). Check subset of 100 k drawn (seed 20261212) before labelling, sent to the first author.
Composite: R = B12 (SWIR2), G = B8A (NIR), B = B4 (red); yellow ring = 60 m circle around the point.
1 = a dark, sharp-edged patch (burn scar) covers the ring in some frame and was absent at the ring in an earlier frame.
0 = no new patch at the ring (unchanged, or a patch already present in the first frame that does not newly appear).
9 = cannot tell (ring hidden by cloud/shadow/haze at the frames that matter, ambiguous darkening, too few usable frames).
Labels written per sheet to a labels file (k, answer, note).
Refinements fixed after the first 10 points (before any further labelling):
- Judged at the ring centre: a scar adjacent to the ring but not covering its centre -> 0 (note "adjacent").
- conf = h (clear) or l (low confidence); pre = 1 when a dark scar already covers the ring in the first usable frame
  (labelled 0 under the rule, flagged so the analysis can treat these cases separately).
- Burned surfaces in this composite: dark brown/maroon right after the fire, fading to light/red-brown within weeks
  (as seen in #1). A sudden change to red-brown with sharp field-crossing edges followed by regreening is labelled 1 with
  conf l when no dark stage is seen. Uniform tan/grey change confined to a field (harvest, tillage) -> 0.
- Zoomed crops (z###.png, 4x nearest-neighbour around the ring) used when the ring sits near a boundary.
- A sudden darkening confined to one field (sharp rectangular field boundary, no spread beyond it), later turning
  pink/orange, can be residue burning or tillage of moist soil: labelled 9 unless the patch is black/charred or
  spreads across field boundaries (rule fixed at #20).
- Refinement at #130 (no earlier label changed by it): a sudden red-brown change filling an irregular grassland or
  pasture opening bounded by forest is labelled 1 (conf l); the 9 rule above is kept for rectangular crop fields.
- Rule at #136: when the ring is cloud-covered in the first frame(s) and a scar is already there at the first clear
  frame, the emergence date cannot be seen -> 9 (cannot tell). pre = 1 / label 0 is kept for scars already visible in a
  clear first frame. #50 was relabelled 0 -> 9 under this rule (the only change to an earlier label).
