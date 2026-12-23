"""Figure strip for the third-reader guide: frames of one cell, the target point(s) circled in cyan.
python guide_strip.py OUT.jpg YEAR K "p1,p2" F1 F2 ... [--crop x0,y0,x1,y1] [--px 300]
Crop fractions are of the 1,400 m frame (cell + 200 m margin). Frames from frames/<year>/<kk>/<idx>_<date>.jpg, the
same JPEGs embedded in the labelling and check pages."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]; px = 300; crop = (0, 0, 1, 1)
if "--px" in a: i = a.index("--px"); px = int(a[i + 1]); del a[i:i + 2]
if "--crop" in a: i = a.index("--crop"); crop = tuple(map(float, a[i + 1].split(","))); del a[i:i + 2]
out, y, k, pts, fs = a[0], int(a[1]), int(a[2]), [int(p) for p in a[3].split(",") if p], [int(f) for f in a[4:]]
fr = sorted(Path(__file__).resolve().parent.joinpath(f"frames/{y}/{k:02d}").glob("*.jpg"))
try:
    FONT = ImageFont.truetype("DejaVuSans.ttf", 13)
except OSError:
    FONT = ImageFont.load_default()
H = 20; img = Image.new("RGB", (len(fs) * (px + 8) - 8, px + H), "white"); dr = ImageDraw.Draw(img)
for n, f in enumerate(fs):
    p = fr[f]; im = Image.open(p).convert("RGB"); W = im.size[0]
    box = tuple(int(round(v * W)) for v in crop); c = im.crop(box)
    s = px / (box[2] - box[0]); c = c.resize((px, px), Image.LANCZOS); d = ImageDraw.Draw(c)
    for j in pts:
        col, row = (j - 1) % 5, (j - 1) // 5
        cx, cy = (200 + (col + .5) * 200) / 1400 * W, (200 + (row + .5) * 200) / 1400 * W
        X, Y = (cx - box[0]) * s, (cy - box[1]) * s; r = max(9, 34 / 1400 * W * s)
        d.ellipse((X - r, Y - r, X + r, Y + r), outline=(0, 229, 255), width=3)
    x = n * (px + 8); img.paste(c, (x, H))
    date = p.stem.split("_")[1]
    dr.text((x + 2, 3), date + ("" if "-06-" <= date[4:] <= "-11-30" else "  (reference)"), fill="black", font=FONT)
img.save(out, quality=88); print(out, img.size)
