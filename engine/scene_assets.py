#!/usr/bin/env python3
"""Canvas-space helper images for a thumbnail, from the full-resolution subject mask.

    python3 engine/scene_assets.py <subject_mask_4k.png> <out dir> --scale 0.605 --ox -170 --oy 0 [--exclude screen_mask_4k.png]

The photo sits in the 1920x1080 document at `scale` with its top-left at (ox, oy). Writes:
    cutout_mask.png   layer mask for the cutout copy of the photo
    rim_left.png      where light coming from the LEFT would catch the subject's edge
    rim_right.png     the same for light from the RIGHT
    grain.png         neutral film grain (use in Overlay)
    vignette.png      mask for a soft darkening of the corners
"""
import argparse
from pathlib import Path
import numpy as np, cv2
from PIL import Image

CW, CH = 1920, 1080


def to_canvas(m, scale, ox, oy):
    h, w = m.shape
    sw, sh = int(round(w * scale)), int(round(h * scale))
    small = cv2.resize(m, (sw, sh), interpolation=cv2.INTER_AREA)
    out = np.zeros((CH, CW), np.float32)
    x0, y0 = int(round(ox)), int(round(oy))
    xs, ys = max(x0, 0), max(y0, 0)
    xe, ye = min(x0 + sw, CW), min(y0 + sh, CH)
    out[ys:ye, xs:xe] = small[ys - y0:ye - y0, xs - x0:xe - x0]
    return out


def save(a, path):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mask"); ap.add_argument("out")
    ap.add_argument("--scale", type=float, required=True)
    ap.add_argument("--ox", type=float, required=True)
    ap.add_argument("--oy", type=float, required=True)
    ap.add_argument("--exclude", help="4K mask of an area that should catch no rim light (e.g. the screen)")
    ap.add_argument("--rim", type=float, default=30, help="how far the light wraps onto the subject, px")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    m4 = np.asarray(Image.open(a.mask).convert("L"), np.float32) / 255
    m = to_canvas(m4, a.scale, a.ox, a.oy)
    save(m, out / "cutout_mask.png")

    # rim light: the band just inside the subject's edge, on the side facing the light
    soft = cv2.GaussianBlur(m, (0, 0), a.rim * 0.45)
    gx = cv2.Sobel(soft, cv2.CV_32F, 1, 0, ksize=5)
    gy = cv2.Sobel(soft, cv2.CV_32F, 0, 1, ksize=5)
    mag = np.sqrt(gx * gx + gy * gy) + 1e-6
    band = np.clip(1 - cv2.GaussianBlur(cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(a.rim) * 2 + 1,) * 2)), (0, 0), a.rim * 0.35), 0, 1) * m
    left = np.clip(gx / mag, 0, 1) ** 1.3 * band        # edge normal points left -> lit from the left
    right = np.clip(-gx / mag, 0, 1) ** 1.3 * band
    if a.exclude:
        ex = to_canvas(np.asarray(Image.open(a.exclude).convert("L"), np.float32) / 255, a.scale, a.ox, a.oy)
        keep = 1 - cv2.GaussianBlur(cv2.dilate(ex, np.ones((9, 9), np.uint8)), (0, 0), 4)
        left *= keep; right *= keep
    yy = np.linspace(0, 1, CH, dtype=np.float32)[:, None]
    fall = np.clip(1.15 - np.abs(yy - 0.47) * 1.7, 0.15, 1)       # strongest at tile height
    save(cv2.GaussianBlur(left * fall, (0, 0), 3), out / "rim_left.png")
    save(cv2.GaussianBlur(right * fall, (0, 0), 3), out / "rim_right.png")

    rng = np.random.default_rng(3)
    g = rng.normal(0, 1, (CH, CW)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.7)
    save(0.5 + g * 0.16, out / "grain.png")

    xx = np.linspace(-1, 1, CW, dtype=np.float32)[None, :]
    yv = np.linspace(-1, 1, CH, dtype=np.float32)[:, None]
    r = np.sqrt((xx * 0.92) ** 2 + (yv * 1.02) ** 2)
    save(np.clip((r - 0.62) / 0.75, 0, 1) ** 1.6, out / "vignette.png")
    print("wrote assets to", out)


if __name__ == "__main__":
    main()
