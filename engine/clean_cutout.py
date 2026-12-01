#!/usr/bin/env python3
"""Make a subject photo safe to put over a different background: along the subject's edge, replace the
colour that bled in from the old background with colour pulled outward from inside the subject.

    python3 engine/clean_cutout.py <photo> <subject mask, same size> <out.png> [--reach 36]

The output is a full, opaque image the same size as the photo; use it with the same mask as before.
"""
import argparse
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("photo"); ap.add_argument("mask"); ap.add_argument("out")
ap.add_argument("--reach", type=int, default=36, help="how far past the solid subject to repaint, in pixels")
a = ap.parse_args()
rgb = cv2.cvtColor(np.asarray(Image.open(a.photo).convert("RGB")), cv2.COLOR_RGB2BGR)
al = np.asarray(Image.open(a.mask).convert("L"), np.float32) / 255
solid = cv2.erode((al > 0.985).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
near = cv2.dilate(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.reach + 1, 2 * a.reach + 1)))
band = ((near > 0) & (solid == 0)).astype(np.uint8) * 255
ys, xs = np.nonzero(band)
y0, y1, x0, x1 = max(ys.min() - 8, 0), ys.max() + 8, max(xs.min() - 8, 0), xs.max() + 8
fixed = rgb.copy()
fixed[y0:y1, x0:x1] = cv2.inpaint(rgb[y0:y1, x0:x1], band[y0:y1, x0:x1], 4, cv2.INPAINT_TELEA)
Image.fromarray(cv2.cvtColor(fixed, cv2.COLOR_BGR2RGB)).save(a.out)
print("wrote", a.out, "| repainted", int((band > 0).sum()), "px")
