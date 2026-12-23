"""fig7_partC.py - Figure 7 of the ES&T manuscript: Sentinel-2 check of the FINN area in 1 km cells.
Every text is 8 pt at 6.5 in width (panel letters 10 pt), in DejaVu Sans, the font of the other figures.

(a) frames of check cell 2020 k70 (as embedded in C_labelling_2020.html) and the final labels of its 25 points;
(b) two-phase burned area (95% interval), FINN area and MapBiomas Fire C5.1 area of the main group (S1, S2, S3a, S4a),
    June-November, by year, with FINN area / burned area;
(c) FINN area / burned area, 2020-2022, with the final labels and each label set fixed in the protocol (sensitivity 5,
    cells with gaps of 20 days or less, is left out because strata are missing).

Usage, from notebooks/validation/partC_results:
    python scripts/extract.py <folder with C_labelling_2020.html ...>     # writes frames/<year>/<k>/<nn>_<date>.jpg
    python scripts/reteste_B.py                                           # writes reteste_B/results/
    python scripts/fig7_partC.py frames EST_Fig07_sentinel2_check.png
"""
import os, sys, glob
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                                   # partC_results
frames_dir, out = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else (os.path.join(ROOT, "frames"), "EST_Fig07_sentinel2_check.png")
R = os.path.join(ROOT, "results_third_reader_confirmed")
MAIN = "FINN cells and next cells (S1, S2, S3a, S4a)"
FS = 8                                                         # smallest text size, in points, at the size of the figure
plt.rcParams.update({"font.family": "DejaVu Sans",          # font of the other figures of the manuscript
                     "font.size": FS, "axes.labelsize": FS, "axes.titlesize": FS, "legend.fontsize": FS, "xtick.labelsize": FS,
                     "ytick.labelsize": FS, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "xtick.direction": "out", "ytick.direction": "out", "pdf.fonttype": 42})
TITLE_KW = dict(title_fontproperties={"size": FS, "weight": "bold"}, alignment="left")     # every key: bold title, left

tp = pd.read_csv(os.path.join(R, "C_results_two_phase.csv"))
m = tp[(tp.group == MAIN) & (tp.year != "all")].copy()
sa = pd.read_csv(os.path.join(R, "C_results_summary_all_estimates.csv"))
s = sa[(sa.group == MAIN) & (sa.year == "all")].set_index("estimate")
b2 = pd.read_csv(os.path.join(ROOT, "reteste_B", "results", "C_set3_repeat_estimates.csv"))
b2 = b2[(b2.group == MAIN) & (b2.year.astype(str) == "all")].iloc[0]          # set 3, labels of B of step 3 (with the guide)
A = pd.read_csv(os.path.join(ROOT, "labels", "C_labels_AI_2020.csv")); a70 = A[A.k == 70].set_index("point")
fin = pd.read_csv(os.path.join(R, "C_labels_final_set.csv"))
f70 = fin[(fin.year == 2020) & (fin.k == 70)].set_index("point").answer
fr = sorted(glob.glob(os.path.join(frames_dir, "2020", "70", "*.jpg")))
pick = [7, 8, 15]                                              # 31 Jul, 5 Aug, 29 Sep 2020
C_S2, C_FINN, C_MB = "#D55E00", "#0072B2", "#009E73"

fig = plt.figure(figsize=(6.5, 5.0))
gs = GridSpec(2, 1, figure=fig, height_ratios=[1, 1.3], hspace=0.42, left=0.02, right=0.985, top=0.955, bottom=0.08)
gtop = gs[0].subgridspec(1, 5, wspace=0.10, width_ratios=[1, 1, 1, 0.95, 0.62])
for j, i in enumerate(pick):
    ax = fig.add_subplot(gtop[0, j]); im = Image.open(fr[i]).convert("RGB"); W = im.size[0]
    ax.imshow(im); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    d = os.path.basename(fr[i])[3:13]
    ax.set_title(pd.Timestamp(d).strftime("%-d %b %Y"), fontsize=FS, loc="left", pad=2)
    if j == 0:
        px = 500 / 1400 * W
        ax.plot([10, 10 + px], [W - 12, W - 12], color="white", lw=2, solid_capstyle="butt")
        ax.text(10 + px / 2, W - 20, "500 m", color="white", ha="center", va="bottom", fontsize=FS)
        ax.text(-0.08, 1.13, "a", transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")
axg = fig.add_subplot(gtop[0, 3]); axg.set_aspect("equal")
for p in range(1, 26):
    c, r = (p - 1) % 5, (p - 1) // 5
    if f70[p] == 1:
        em = os.path.basename(fr[int(a70.loc[p, "emerge_frame"])])[3:13]
        axg.plot(c, r, marker="o" if em < "2020-09-01" else "s", ms=8, mfc=C_S2, mec="black", mew=0.6, ls="")
    else:
        axg.plot(c, r, marker="o", ms=5, mfc="white", mec="#6B6B6B", mew=0.8, ls="")
axg.set_xlim(-0.7, 4.7); axg.set_ylim(4.7, -0.7); axg.set_xticks([]); axg.set_yticks([])
for sp in axg.spines.values():
    sp.set_visible(True); sp.set_color("#6B6B6B"); sp.set_linewidth(0.6)
axg.set_title("Points of the cell", fontsize=FS, loc="left", pad=2)
axl = fig.add_subplot(gtop[0, 4]); axl.axis("off"); axl.set_xlim(0, 1); axl.set_ylim(0, 1)
hk = [plt.Line2D([], [], marker=mk, ms=ms, mfc=fc, mec=ec, mew=mw, ls="", label=t) for mk, fc, ec, ms, mw, t in
      (("o", C_S2, "black", 7, 0.6, "burned,\nAugust"), ("s", C_S2, "black", 7, 0.6, "burned,\nSeptember"),
       ("o", "white", "#6B6B6B", 5, 0.8, "unburned"))]
axl.legend(handles=hk, title="Final label", loc="upper left", bbox_to_anchor=(-0.04, 1.0), borderaxespad=0, fontsize=FS,
           handlelength=1.0, handletextpad=0.4, labelspacing=0.75, **TITLE_KW)
axg.text(0.0, -0.06, "6 of 25 points burned: 0.24 km²\nFINN 0.38 km²; MapBiomas 0.05 km²", transform=axg.transAxes,
         fontsize=FS, va="top")

axb = fig.add_axes([0.098, 0.095, 0.30, 0.40]); x = np.arange(3)
axb.errorbar(x, m["T"], yerr=[m["T"] - m.lo95, m.hi95 - m["T"]], fmt="o", color=C_S2, ms=6, capsize=0, lw=1.6, zorder=3)
axb.plot(x - 0.24, m.finn_km2, "D", color=C_FINN, ms=5.5, ls=""); axb.plot(x + 0.24, m.mb_km2, "s", color=C_MB, ms=5.5, ls="")
for xi, (_, r) in zip(x, m.iterrows()):
    axb.text(xi, r.hi95 + 80, "×%.1f" % r.finn_over_T, ha="center", va="bottom", fontsize=FS)
axb.set_xticks(x, ["2020", "2021", "2022"]); axb.set_xlim(-0.55, 2.55); axb.set_ylim(0, 4400)
axb.set_ylabel("Area, June–November (km²)")
axb.set_title("FINN area exceeded the burned area", loc="left", fontsize=FS)
axb.legend(handles=[plt.Line2D([], [], marker="D", ls="", color=C_FINN, ms=5.5, label="FINN"),
                    plt.Line2D([], [], marker="o", ls="-", color=C_S2, ms=6, label="Sentinel-2 burned"),
                    plt.Line2D([], [], marker="s", ls="", color=C_MB, ms=5.5, label="MapBiomas Fire")],
           title="Area estimate", loc="upper right", fontsize=FS, handlelength=1.3, borderaxespad=0.1, labelspacing=0.3,
           **TITLE_KW)
axb.text(-0.25, 1.05, "b", transform=axb.transAxes, fontsize=10, fontweight="bold", va="bottom")

rows = [("primary: two-phase, A + adjudication with third reader (four points confirmed 17 Dec)", "Final labels (main)"),
        ("1. A alone (phase-1 total)", "AI model alone"),
        ("2. A with the check cells replaced by adjudicated labels", "AI model, check cells replaced"),
        ("3. B, step 3 (with the guide)", "Author’s labels with the guide"),
        ("4. answers 9 counted as 0", "Undecided points as unburned"),
        ("4. answers 9 counted as 1", "Undecided points as burned")]
axc = fig.add_axes([0.735, 0.095, 0.245, 0.40]); yy = np.arange(len(rows))[::-1]
for y_, (k, lab) in zip(yy, rows):
    r = b2 if k.startswith("3.") else s.loc[k]; foc = lab.startswith("Final")
    assert len(rows) == 6 and r.finn_over_T_lo > 1, (k, r.finn_over_T_lo)   # the panel title holds for the six sets drawn
    axc.plot([r.finn_over_T_lo, r.finn_over_T_hi], [y_, y_], color=C_S2 if foc else "#6B6B6B", lw=1.6 if foc else 1.0)
    axc.plot(r.finn_over_T, y_, "o", color=C_S2 if foc else "#6B6B6B", ms=6 if foc else 4.5)
axc.axvline(1, color="black", lw=0.7, ls=(0, (3, 2)))
axc.text(1.06, -1.0, "FINN = burned", fontsize=FS, va="center", ha="left")
axc.set_yticks(yy, [lab for _, lab in rows], fontsize=FS); axc.set_ylim(-1.6, len(rows) - 0.4)
axc.set_xlim(0, 3.6); axc.set_xlabel("FINN area / burned area, 2020–2022", loc="right")
axc.tick_params(axis="y", length=0); axc.spines["left"].set_visible(False)
top = axb.get_position().y1
fig.text(0.470, top + 0.012, "The ratio exceeded 1 with six label sets", fontsize=FS, ha="left", va="bottom")
fig.text(0.455, top + 0.012, "c", fontsize=10, fontweight="bold", ha="right", va="bottom")
if __name__ == "__main__":
    fig.savefig(out, dpi=400, bbox_inches="tight", pad_inches=0.03)
    print("saved", out)
