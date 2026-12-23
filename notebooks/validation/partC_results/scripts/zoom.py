"""Enlarged frames of one cell with the point numbers: python zoom.py YEAR K F1 F2 ... [--px 360] -> zoom/<y>_<k>_<f...>.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
args = sys.argv[1:]; px = 360
if "--px" in args: i = args.index("--px"); px = int(args[i + 1]); del args[i:i + 2]
y, k, fs = int(args[0]), int(args[1]), [int(a) for a in args[2:]]
fr = sorted(Path(f"frames/{y}/{k:02d}").glob("*.jpg"))
FONT = ImageFont.load_default()
out = Image.new("RGB", (len(fs) * (px + 6), px + 16), "white"); dr = ImageDraw.Draw(out)
for n, f in enumerate(fs):
    p = fr[f]; im = Image.open(p).resize((px, px), Image.NEAREST); d = ImageDraw.Draw(im)
    for j in range(25):
        col, row = j % 5, j // 5; cx, cy = (200 + (col + .5) * 200) / 1400 * px, (200 + (row + .5) * 200) / 1400 * px
        d.text((cx + 0.02 * px, cy - 0.045 * px), str(j + 1), fill="white", font=FONT, stroke_width=1, stroke_fill="black")
    x = n * (px + 6); out.paste(im, (x, 16))
    date = p.stem.split("_")[1]; dr.text((x + 2, 2), f"frame {f:02d}  {date}", fill="black", font=FONT)
Path("zoom").mkdir(exist_ok=True); name = f"zoom/{y}_{k:02d}_{'-'.join(map(str, fs))}.png"; out.save(name); print(name, out.size)
