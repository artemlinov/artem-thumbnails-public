#!/usr/bin/env python3
"""Map a full-resolution mask into the 1920x1080 document, for a photo placed at a given scale and offset.

    python3 engine/mask_to_canvas.py <mask.png> <out.png> --scale 0.69 --ox -329 --oy -140 [--shrink 1.5] [--feather 0.8]
"""
import argparse
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("mask"); ap.add_argument("out")
ap.add_argument("--scale", type=float, required=True)
ap.add_argument("--ox", type=float, required=True)
ap.add_argument("--oy", type=float, required=True)
ap.add_argument("--shrink", type=float, default=0, help="pull the edge in by this many canvas px")
ap.add_argument("--feather", type=float, default=0.6)
a = ap.parse_args()
m = np.asarray(Image.open(a.mask).convert("L"), np.float32) / 255
M = np.float32([[a.scale, 0, a.ox], [0, a.scale, a.oy]])
out = cv2.warpAffine(m, M, (1920, 1080), flags=cv2.INTER_AREA)
if a.shrink > 0:
    k = int(a.shrink * 2) | 1
    out = cv2.erode(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k + 2, k + 2)))
if a.feather > 0:
    out = cv2.GaussianBlur(out, (0, 0), a.feather)
Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(a.out)
print("wrote", a.out)
