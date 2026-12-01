#!/usr/bin/env python3
"""Take a coloured light cast (here: teal/blue) off skin, without touching anything else.

    python3 engine/deblue_skin.py <photo.png> <person_matte.png> <faces.json> <out_layer.png> [--arms x,y,w,h ...]

Writes an RGBA layer the size of the photo: corrected skin pixels, transparent everywhere else.
Put it straight above the photo; lower its opacity to bring some of the cast back.
Skin keeps its own detail and brightness; only the colour of the cast is pulled to the skin tone
measured on the warm-lit side of the same face.
"""
import argparse, json
import numpy as np, cv2
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("photo"); ap.add_argument("matte"); ap.add_argument("faces"); ap.add_argument("out")
    ap.add_argument("--arms", action="append", default=[], help="x,y,w,h box (photo px) that contains bare arm")
    ap.add_argument("--exclude", help="greyscale mask (white = never touch), e.g. the laptop")
    ap.add_argument("--strength", type=float, default=0.92)
    ap.add_argument("--shade", type=float, default=0.07, help="how much the de-cast side is darkened")
    a = ap.parse_args()

    img = np.asarray(Image.open(a.photo).convert("RGB"), np.float32) / 255
    H, W = img.shape[:2]
    matte = np.asarray(Image.open(a.matte).convert("L").resize((W, H)), np.float32) / 255
    info = json.load(open(a.faces))
    k = W / info["width"]
    f = info["faces"][0]
    fx, fy, fw, fh = f["x"] * k, f["y"] * k, f["w"] * k, f["h"] * k
    cx, cy = fx + fw / 2, fy + fh / 2

    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # where skin can be: face + ears + neck, and any arm boxes
    face = (((xx - cx) / (fw * 0.80)) ** 2 + ((yy - (cy + fh * 0.12)) / (fh * 1.12)) ** 2) < 1
    region = face.copy()
    for box in a.arms:
        x, y, w, h = [float(v) for v in box.split(",")]
        region |= (xx >= x) & (xx < x + w) & (yy >= y) & (yy < y + h)
    region &= (matte > 0.35) & (L > 16)
    if a.exclude:
        ex = np.asarray(Image.open(a.exclude).convert("L").resize((W, H)), np.float32) / 255
        region &= ex < 0.5

    # skin tone from the warm-lit side
    warm = region & (A > 8) & (B > 10) & (L > 35) & (L < 72)
    a0, b0 = float(np.median(A[warm])), float(np.median(B[warm]))
    print(f"warm skin chroma a={a0:.1f} b={b0:.1f} from {int(warm.sum())} px")

    # how much cast a pixel carries: 0 for warm skin, 1 for fully teal
    cast = np.clip((7 - B) / 21, 0, 1)
    cast = cast * cast * (3 - 2 * cast)
    cast = cv2.GaussianBlur(cast * region, (0, 0), 2.2)

    # eyes: go neutral instead of skin-coloured
    eye = np.zeros((H, W), np.float32)
    for e in f.get("eyes", []):
        ex, ey = (e["x"] + e["w"] / 2) * k, (e["y"] + e["h"] / 2) * k
        rx, ry = e["w"] * k * 0.56, max(e["h"] * k * 0.75, e["w"] * k * 0.24)
        d = ((xx - ex) / rx) ** 2 + ((yy - ey) / ry) ** 2
        eye = np.maximum(eye, np.clip((1.25 - d) * 4, 0, 1))
    eye = cv2.GaussianBlur(eye, (0, 0), 2)

    g = np.clip(L / 58, 0.62, 1.0) * 0.95          # darker skin carries less colour
    ta = a0 * g * (1 - eye) + A * 0.25 * eye
    tb = b0 * g * (1 - eye) + B * 0.25 * eye
    w = cast * a.strength
    lab2 = lab.copy()
    lab2[..., 1] = A + (ta - A) * w
    lab2[..., 2] = B + (tb - B) * w
    lab2[..., 0] = L * (1 - a.shade * w * (1 - eye))
    out = np.clip(cv2.cvtColor(lab2, cv2.COLOR_LAB2RGB), 0, 1)

    alpha = np.clip(cast * 1.35, 0, 1)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.5)
    rgba = np.dstack([out, alpha])
    Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA").save(a.out, compress_level=3)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
