"""Subject masks from a photo, Mac or Windows.

  python engine/cutout.py <photo> <out dir>

  person.png    soft matte of the person only (BiRefNet portrait)
  inst_all.png  the person and what they hold, e.g. a laptop (BiRefNet general)
  faces.json    face boxes, biggest first, each with its two eye boxes, in the photo's pixels (OpenCV's YuNet)

The first run downloads the models (BiRefNet about 1 GB each, YuNet 0.2 MB); about a minute a photo after that. It
replaced Apple's Vision masks on 2026-12-01 (Artem's pick from a side-by-side on his frames: cleaner hair and arm edges,
no background smear); its face and eye boxes are sized like Apple's were, so older placements still hold.
"""
import json, os, sys, urllib.request
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

YUNET = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
CACHE = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".cache") / "artem-thumbnails"


def mask(photo, model):
    from rembg import new_session, remove
    return remove(photo, session=new_session(model), only_mask=True).convert("L").resize(photo.size)


def faces(photo):
    model = CACHE / "face_detection_yunet_2023mar.onnx"
    if not model.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(YUNET, model)
    W, H = photo.size
    k = 1280 / W                                    # YuNet works best on a small picture; boxes are scaled back up
    small = cv2.cvtColor(np.asarray(photo.resize((1280, round(H * k)))), cv2.COLOR_RGB2BGR)
    det = cv2.FaceDetectorYN.create(str(model), "", (small.shape[1], small.shape[0]), 0.8)
    _, found = det.detect(small)
    out = []
    for f in found if found is not None else []:
        (ax, ay), (bx, by) = sorted([(f[4] / k, f[5] / k), (f[6] / k, f[7] / k)])   # the eye on the picture's left first
        d = float(np.hypot(bx - ax, by - ay)); cx, cy = (ax + bx) / 2, (ay + by) / 2
        # Apple's boxes, measured on two of Artem's frames against the distance between the eyes: the face a square
        # 2.71 eye-distances wide, centred on the eyes, its top 0.276 of a side above them; an eye 0.45 x 0.15.
        side = 2.71 * d
        eyes = [dict(x=int(ex - .225 * d), y=int(ey - .075 * d), w=int(.45 * d), h=int(.15 * d)) for ex, ey in ((ax, ay), (bx, by))]
        out.append(dict(x=int(cx - side / 2), y=int(cy - .276 * side), w=int(side), h=int(side), eyes=eyes))
    return dict(width=W, height=H, faces=sorted(out, key=lambda f: -f["w"]))


def main(src, out):
    os.makedirs(out, exist_ok=True)
    photo = Image.open(src).convert("RGB")
    f = faces(photo)
    json.dump(f, open(os.path.join(out, "faces.json"), "w"), indent=1)
    print("faces:", len(f["faces"]))
    mask(photo, "birefnet-portrait").save(os.path.join(out, "person.png")); print("wrote person.png")
    mask(photo, "birefnet-general").save(os.path.join(out, "inst_all.png")); print("wrote inst_all.png")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
