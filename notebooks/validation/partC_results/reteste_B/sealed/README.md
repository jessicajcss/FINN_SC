# Sealed item key of the repeat labeling by B (18 Dec 2026)

`C_reteste_B_60_key.csv` maps the item numbers of `C_reteste_B_60.html` to the year and cell k of the check sample
(columns item, year, k, n_frames). SHA-256 2942124f14fc3054b6ce90a173d6941c2372408f2d78d117eaaa7480eb2c1a8d,
written in the section-14 log (entry 2026-12-18 12:55) before the page was sent.

Do not open this file until `C_reteste_B_60.csv` has been exported. It can be rebuilt exactly: the 60 check cells
sorted by year and k, then `numpy.random.default_rng(20261218).permutation(60)` (run with numpy 2.5.3, PCG64).
