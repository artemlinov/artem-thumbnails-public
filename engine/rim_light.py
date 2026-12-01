#!/usr/bin/env python3
"""Edge highlights for a cutout that sits on a light background: white, strongest right at the edge, on one side.
Writes two canvas-size (1920x1080) transparent PNGs to clip onto the cutout layer, one per side, so each can be
faded, painted on or switched off in Photoshop. The photo itself is not changed.

    python3 engine/rim_light.py <photo> <mask_4k.png> <out prefix> --scale S --ox X --oy Y

Skin and hair get the full highlight; neutral dark clothing gets a faint one.
"""
import argparse
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("photo"); ap.add_argument("mask"); ap.add_argument("out")
ap.add_argument("--scale", type=float, required=True)
ap.add_argument("--ox", type=float, required=True)
ap.add_argument("--oy", type=float, required=True)
a = ap.parse_args()
M = np.float32([[a.scale, 0, a.ox], [0, a.scale, a.oy]])
rgb = cv2.warpAffine(np.asarray(Image.open(a.photo).convert("RGB"), np.float32), M, (1920, 1080), flags=cv2.INTER_AREA)
m = cv2.warpAffine(np.asarray(Image.open(a.mask).convert("L"), np.float32) / 255, M, (1920, 1080), flags=cv2.INTER_AREA)
inside = (m > 0.5).astype(np.uint8)
d = cv2.distanceTransform(inside, cv2.DIST_L2, 5)
bl = cv2.GaussianBlur(m, (0, 0), 14)
gx, gy = cv2.Sobel(bl, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(bl, cv2.CV_32F, 0, 1, ksize=5)
n = np.sqrt(gx**2 + gy**2) + 1e-6
nx, ny = -gx / n, -gy / n                                         # points out of the subject
warm = np.clip((rgb[..., 0] - rgb[..., 2] - 6) / 12, 0, 1)        # skin and hair, not the black tee
warm = cv2.GaussianBlur(cv2.dilate(warm, np.ones((5, 5), np.uint8)), (0, 0), 3)
lum = cv2.GaussianBlur(rgb.mean(-1) / 255, (0, 0), 6)
skin = np.clip((lum - 0.30) / 0.18, 0, 1)                        # the wide, soft part goes on skin only: on hair it reads as haze
for name, L in (("right", (1.0, -0.2)), ("left", (-1.0, -0.2))):
    L = np.array(L, np.float32) / np.linalg.norm(L)
    w = np.clip(nx * L[0] + ny * L[1], 0, 1) ** 1.3
    rim = (0.8 * np.exp(-d / 4.0) + 0.34 * np.exp(-d / 18) * skin) * w * inside
    alpha = np.clip(rim * (0.22 + 0.78 * warm), 0, 0.92)
    out = np.dstack([np.full((1080, 1920, 3), 255, np.uint8), (alpha * 255 + .5).astype(np.uint8)])
    Image.fromarray(out, "RGBA").save(f"{a.out}-{name}.png")
    print("wrote", f"{a.out}-{name}.png")
