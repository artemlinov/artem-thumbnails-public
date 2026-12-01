#!/usr/bin/env python3
"""Subject mask for a frame: Photoshop's Select Subject (good hair, usually the whole laptop) plus Apple Vision's
foreground mask below the shoulders (catches arms and props that Select Subject sometimes drops).

    python3 engine/merge_masks.py <ps_subject_4k.png> <inst_all.png> <out mask_subject_4k.png> [--below 1150]

--below is the 4K row where the shoulders start; Vision is only trusted from there down (faded in over 80 px).
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("ps"); ap.add_argument("vision"); ap.add_argument("out")
ap.add_argument("--below", type=float, default=1150)
a = ap.parse_args()
ps_im = Image.open(a.ps).convert("L")
W, H = ps_im.size
ps = np.asarray(ps_im, np.float32) / 255
vis = Image.open(a.vision).convert("L").resize((W, H))
vis = np.asarray(vis.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.4)), np.float32) / 255
yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
w = np.clip((yy - a.below) / 80, 0, 1)
subj = np.maximum(ps, vis * w)
Image.fromarray((subj * 255 + .5).astype(np.uint8)).save(a.out)
rows = np.nonzero((subj > 0.5).any(axis=1))[0]
print("wrote", a.out, "| added by Vision:", int(((vis * w) > ps + 0.5).sum()), "px | top of subject at y =", int(rows.min()))
