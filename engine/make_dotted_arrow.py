#!/usr/bin/env python3
"""Draw a dotted, curved arrow with an open head as a transparent PNG the size of the canvas at 2x (3840x2160),
so it can be placed in the 1920x1080 document without moving it.

    python3 engine/make_dotted_arrow.py out.png --pts 396,246 500,0 1200,-10 1395,205 [--dot 13 --gap 30 --head 46 --stroke 13] [--color 255,255,255]
    add --dash 26 for dashes of that length (rounded ends, --dot thick, --gap from one dash start to the next) instead of dots

--pts are the four points of a cubic curve in canvas pixels: start, two handles, tip.
"""
import argparse, math
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--pts", nargs=4, required=True)
ap.add_argument("--dot", type=float, default=13, help="dot diameter")
ap.add_argument("--gap", type=float, default=30, help="distance between dot centres")
ap.add_argument("--head", type=float, default=46, help="length of each arm of the arrow head")
ap.add_argument("--stroke", type=float, default=13, help="thickness of the arrow head")
ap.add_argument("--dash", type=float, default=0, help="dash length; 0 draws dots")
ap.add_argument("--color", default="255,255,255")
ap.add_argument("--canvas", default="1920x1080")
a = ap.parse_args()
P = [tuple(float(v) for v in p.split(",")) for p in a.pts]
col = tuple(int(v) for v in a.color.split(","))
W, H = (int(v) for v in a.canvas.split("x"))
S = 8                                              # draw big, shrink to 2x for clean edges
im = Image.new("L", (W * S, H * S), 0)
d = ImageDraw.Draw(im)

def pt(t):
    m = 1 - t
    return tuple(m**3 * P[0][i] + 3 * m * m * t * P[1][i] + 3 * m * t * t * P[2][i] + t**3 * P[3][i] for i in (0, 1))

N = 4000
pts = [pt(i / N) for i in range(N + 1)]
dist = [0.0]
for i in range(1, N + 1):
    dist.append(dist[-1] + math.dist(pts[i - 1], pts[i]))
total = dist[-1]
stop = total - a.head * 0.55                        # leave room for the head
n = int(stop // a.gap)
j = 0
def disc(x, y, r):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)
for k in range(n + 1):
    target = k * a.gap
    while dist[j] < target: j += 1
    if not a.dash:
        x, y = pts[j]; disc(x, y, a.dot / 2)
        continue
    end = min(target + a.dash, stop)                # a dash follows the curve, with round ends
    i = j; seg = [pts[j]]
    while i < N and dist[i] < end:
        i += 1; seg.append(pts[i])
    d.line([(x * S, y * S) for x, y in seg], fill=255, width=int(a.dot * S), joint="curve")
    disc(*seg[0], a.dot / 2); disc(*seg[-1], a.dot / 2)
tx, ty = pts[-1]
bx, by = pts[-40]
ang = math.atan2(ty - by, tx - bx)
for side in (+1, -1):
    aa = ang + math.pi + side * math.radians(38)
    ex, ey = tx + math.cos(aa) * a.head, ty + math.sin(aa) * a.head
    d.line([(tx * S, ty * S), (ex * S, ey * S)], fill=255, width=int(a.stroke * S))
    r = a.stroke / 2
    d.ellipse([(ex - r) * S, (ey - r) * S, (ex + r) * S, (ey + r) * S], fill=255)
r = a.stroke / 2
d.ellipse([(tx - r) * S, (ty - r) * S, (tx + r) * S, (ty + r) * S], fill=255)
alpha = im.resize((W * 2, H * 2), Image.LANCZOS)
out = Image.new("RGBA", (W * 2, H * 2), col + (0,))
out.putalpha(alpha)
out.save(a.out)
ys = [p[1] for p in pts]
print("wrote", a.out, "| length %.0f px, %d dots, highest point y=%.0f, tip at %.0f,%.0f" % (total, n + 1, min(ys), tx, ty))
