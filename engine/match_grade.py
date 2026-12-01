#!/usr/bin/env python3
"""Work out the grade that makes Artem's skin in a photo match his skin in a finished reference thumbnail, as three
tone curves (R, G, B) that Photoshop can hold in one Curves layer clipped to the cutout.

    python3 engine/match_grade.py <reference.png> --ref-box x0,y0,x1,y1 --out curves.json \
        --photo <photo> <mask_4k.png> S OX OY [--photo ... more photos of the same shoot]

It compares the spread of skin tones (darkest to brightest) in the reference's face box with the same spread in the
photos as they sit on the canvas, channel by channel, and writes eight curve points per channel. Black stays black
and white stays white, so a black tee is not lifted. Prints the skin numbers before, after and in the reference.

Used as a module: fit(...) returns the curves, lut(curves) a 256x3 table, apply(rgb, table) grades an image.
"""
import argparse, json
import numpy as np, cv2
from PIL import Image

QS = [2, 10, 25, 40, 55, 70, 85, 96]                 # where along the skin's range the curve points are taken


def skin_mask(a, floor):
    r, g, b = a[..., 0].astype(np.int32), a[..., 1].astype(np.int32), a[..., 2].astype(np.int32)
    return (r > floor) & (r > g) & (g > b) & (r - b > 20) & (r - g > 8)


def on_canvas(photo, mask, scale, ox, oy):
    M = np.float32([[scale, 0, ox], [0, scale, oy]])
    rgb = cv2.warpAffine(np.asarray(Image.open(photo).convert("RGB")), M, (1920, 1080), flags=cv2.INTER_AREA)
    al = cv2.warpAffine(np.asarray(Image.open(mask).convert("L"), np.float32) / 255, M, (1920, 1080), flags=cv2.INTER_AREA)
    return rgb, al


def stats(px):
    lab = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    hsv = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2HSV).reshape(-1, 3).astype(np.float32)
    L = np.percentile(lab[:, 0], [5, 50, 95]) * 100 / 255
    return "RGB %s  lightness %.0f / %.0f / %.0f  saturation %.0f%%" % (np.median(px, 0).round(0), L[0], L[1], L[2], np.median(hsv[:, 1]) * 100 / 255)


def fit(ref_skin, src_skin):
    curves = []
    for c in range(3):
        xs = np.percentile(src_skin[:, c], QS)
        ys = np.percentile(ref_skin[:, c], QS)
        pts = [(0.0, 0.0)]
        for x, y in zip(xs, ys):
            x, y = float(round(x)), float(round(y))
            if x > pts[-1][0] + 5 and y > pts[-1][1]:
                pts.append((x, min(y, 252.0)))
        if pts[-1][0] < 250:
            pts.append((255.0, 255.0))
        curves.append(pts)
    return curves


def lut(curves):
    t = np.zeros((256, 3), np.float32)
    for c, pts in enumerate(curves):
        xs, ys = zip(*pts)
        v = np.interp(np.arange(256), xs, ys)
        t[:, c] = np.convolve(np.pad(v, 4, mode="edge"), np.ones(9) / 9, mode="valid")     # no kinks between points
    return t


def apply(rgb, table):
    out = np.empty(rgb.shape, np.float32)
    idx = np.clip(rgb, 0, 255).astype(np.uint8)
    for c in range(3):
        out[..., c] = table[idx[..., c], c]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("reference")
    ap.add_argument("--ref-box", required=True)
    ap.add_argument("--photo", nargs=5, action="append", required=True, metavar=("PHOTO", "MASK", "SCALE", "OX", "OY"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    box = [int(v) for v in a.ref_box.split(",")]
    ref = np.asarray(Image.open(a.reference).convert("RGB").crop(box))
    ref_skin = ref[skin_mask(ref, 95)].astype(np.float32)
    src = []
    for photo, mask, s, ox, oy in a.photo:
        rgb, al = on_canvas(photo, mask, float(s), float(ox), float(oy))
        src.append(rgb[skin_mask(rgb, 70) & (al > 0.98)].astype(np.float32))
    src_skin = np.concatenate(src)
    curves = fit(ref_skin, src_skin)
    json.dump({"R": curves[0], "G": curves[1], "B": curves[2]}, open(a.out, "w"), indent=1)
    graded = apply(src_skin.reshape(-1, 1, 3), lut(curves)).reshape(-1, 3)
    print("reference skin:", stats(ref_skin))
    print("photo, as shot:", stats(src_skin))
    print("photo, graded: ", stats(graded))
    for n, c in zip("RGB", curves):
        print(n, " ".join("%d>%d" % (x, y) for x, y in c))
    print("wrote", a.out)
