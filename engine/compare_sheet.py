#!/usr/bin/env python3
"""Put thumbnails side by side at YouTube sizes (640, 360 and 168 px wide) for checking before reporting.

    python3 engine/compare_sheet.py out.jpg "label=path.jpg" "label=path.jpg" ...
"""
import sys
from PIL import Image, ImageDraw, ImageFont

out, items = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
widths, pad, lab = [640, 360, 168], 16, 30
W = pad + len(items) * (640 + pad)
H = pad + lab + sum(int(w * 9 / 16) + pad for w in widths)
sheet = Image.new("RGB", (W, H), (245, 245, 245))
d = ImageDraw.Draw(sheet)
for i, (label, path) in enumerate(items):
    im = Image.open(path).convert("RGB")
    x, y = pad + i * (640 + pad), pad
    d.text((x, y), label, fill=(20, 20, 20), font=font)
    y += lab
    for w in widths:
        h = int(w * 9 / 16)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        y += h + pad
sheet.save(out, quality=92)
print("wrote", out, sheet.size)
