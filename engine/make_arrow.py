#!/usr/bin/env python3
"""Draw a curved white arrow as a transparent PNG (2x size, trimmed to its pixels).

    python3 engine/make_arrow.py out.png --dx 300 --dy 125 [--flip] [--stroke 40] [--head 54]

The shaft starts at the top, drops by dy and sweeps sideways by dx to the tip.
Prints the arrow's size and where its tip and shaft top are, in 1x pixels, for placing it.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--dx", type=float, default=300)
    ap.add_argument("--dy", type=float, default=125)
    ap.add_argument("--stroke", type=float, default=40)
    ap.add_argument("--head", type=float, default=54, help="half height of the arrow head")
    ap.add_argument("--flip", action="store_true", help="point left instead of right")
    a = ap.parse_args()

    S, pad = 4, 60
    w, h = int(a.dx + pad * 2), int(a.dy + pad * 2 + a.head)
    im = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(im)
    x0, y0 = pad, pad
    tipx, tipy = pad + a.dx, pad + a.dy
    endx = tipx - a.head * 1.3
    P = [(x0, y0), (x0, y0 + a.dy * 0.72), (x0 + a.dx * 0.22, tipy), (endx, tipy)]
    r = a.stroke / 2 * S
    for i in range(241):
        t = i / 240
        mt = 1 - t
        x = mt**3 * P[0][0] + 3 * mt * mt * t * P[1][0] + 3 * mt * t * t * P[2][0] + t**3 * P[3][0]
        y = mt**3 * P[0][1] + 3 * mt * mt * t * P[1][1] + 3 * mt * t * t * P[2][1] + t**3 * P[3][1]
        d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=255)
    tri = [(endx - 4, tipy - a.head), (tipx, tipy), (endx - 4, tipy + a.head)]
    d.polygon([(x * S, y * S) for x, y in tri], fill=255)
    rr = 8 * S  # rounded corners on the head
    for i in range(3):
        p, q = tri[i], tri[(i + 1) % 3]
        d.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill=255, width=int(rr * 2))
        d.ellipse([p[0] * S - rr, p[1] * S - rr, p[0] * S + rr, p[1] * S + rr], fill=255)

    alpha = im.resize((w * 2, h * 2), Image.LANCZOS)
    if a.flip:
        alpha = alpha.transpose(Image.FLIP_LEFT_RIGHT)
    alpha = alpha.crop(alpha.getbbox())
    out = Image.new("RGBA", alpha.size, (255, 255, 255, 0))
    out.putalpha(alpha)
    out.save(a.out)

    m = np.asarray(alpha) > 128
    cols = np.where(m.any(0))[0]
    tx = cols.min() if a.flip else cols.max()
    ty = np.where(m[:, tx])[0].mean()
    top = np.where(m[:6].any(0))[0].mean()
    print(f"{a.out}: size1x={alpha.size[0]/2:.0f}x{alpha.size[1]/2:.0f} tip1x=({tx/2:.0f},{ty/2:.0f}) shaftTopX1x={top/2:.0f}")


if __name__ == "__main__":
    main()
