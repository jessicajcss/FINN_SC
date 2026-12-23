"""Enlarged crop of one cell region: python crop.py YEAR K X0 Y0 X1 Y1 F1 F2 ... [--px 360]
X0..Y1 are fractions (0-1) of the 1400 m frame; same rings and point numbers as zoom.py -> zoom/<y>_<k>_crop_<f...>.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
args = sys.argv[1:]; px = 360
if "--px" in args: i = args.index("--px"); px = int(args[i + 1]); del args[i:i + 2]
y, k = int(args[0]), int(args[1]); x0, y0, x1, y1 = map(float, args[2:6]); fs = [int(a) for a in args[6:]]
fr = sorted(Path(f"frames/{y}/{k:02d}").glob("*.jpg"))
FONT = ImageFont.load_default()
out = Image.new("RGB", (len(fs) * (px + 6), px + 16), "white"); dr = ImageDraw.Draw(out)
for n, f in enumerate(fs):
    p = fr[f]; im = Image.open(p); W = im.size[0]
    box = tuple(int(round(v * W)) for v in (x0, y0, x1, y1)); c = im.crop(box)
    sx = px / (box[2] - box[0]); sy = px / (box[3] - box[1])
    c = c.resize((px, px), Image.NEAREST); d = ImageDraw.Draw(c)
    for j in range(25):
        col, row = j % 5, j // 5; cx, cy = (200 + (col + .5) * 200) / 1400 * W, (200 + (row + .5) * 200) / 1400 * W
        X, Y = (cx - box[0]) * sx, (cy - box[1]) * sy
        if 0 <= X <= px and 0 <= Y <= px:
            r = 20 / 1400 * W * sx; d.ellipse((X - r, Y - r, X + r, Y + r), outline="yellow")
            d.text((X + 6, Y - 14), str(j + 1), fill="white", font=FONT, stroke_width=1, stroke_fill="black")
    x = n * (px + 6); out.paste(c, (x, 16))
    date = p.stem.split("_")[1]; dr.text((x + 2, 2), f"frame {f:02d}  {date}", fill="black", font=FONT)
Path("zoom").mkdir(exist_ok=True); name = f"zoom/{y}_{k:02d}_crop{int(x0*100)}-{int(y0*100)}_{'-'.join(map(str, fs))}.png"; out.save(name); print(name, out.size)
