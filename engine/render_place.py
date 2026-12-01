#!/usr/bin/env python3
"""Render elements of a coded page and place each on its own transparent 2x-canvas PNG (3840x2160), so it lands in place
when placed into the 1920x1080 document. Shadows and glows get PAD css px of room, so nothing is cut off.
    python3 engine/render_place.py <page.html> <out dir> <spec.json>
spec.json: [{"id": "tl_light", "at": [x, y], "anchor": "tl"|"c", "width": canvas px (optional; default 1 css px = 1 canvas px),
             "pad": css px (optional, default 150)}, ...]   "at" is the element box's top-left or centre in canvas px.
"""
import json, sys, pathlib, io
from PIL import Image
from playwright.sync_api import sync_playwright

page, out, spec = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]), json.load(open(sys.argv[3]))
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for s in spec:
        pad = s.get("pad", 150)
        probe = b.new_page(viewport={"width": 2400, "height": 6000}); probe.goto(page.as_uri()); probe.wait_for_timeout(400)
        bb = probe.query_selector("#" + s["id"]).bounding_box(); probe.close()
        k = s["width"] / bb["width"] if "width" in s else 1.0          # canvas px per css px
        pg = b.new_page(viewport={"width": 2400, "height": 6000}, device_scale_factor=2 * k)
        pg.goto(page.as_uri()); pg.wait_for_timeout(400)
        bb = pg.query_selector("#" + s["id"]).bounding_box()
        shot = pg.screenshot(clip={"x": bb["x"] - pad, "y": bb["y"] - pad, "width": bb["width"] + 2 * pad, "height": bb["height"] + 2 * pad}, omit_background=True)
        pg.close()
        im = Image.open(io.BytesIO(shot)).convert("RGBA")
        x, y = s["at"]
        if s.get("anchor", "tl") == "c": x, y = x - bb["width"] * k / 2, y - bb["height"] * k / 2
        canvas = Image.new("RGBA", (3840, 2160), (0, 0, 0, 0))
        x0, y0 = round(2 * (x - pad * k)), round(2 * (y - pad * k))
        if x0 < 0 or y0 < 0:                      # past the canvas's left or top edge: cut that part off (paste would square the alpha)
            im = im.crop((max(0, -x0), max(0, -y0), im.width, im.height)); x0, y0 = max(0, x0), max(0, y0)
        canvas.alpha_composite(im, (x0, y0))
        canvas.save(out / f"{s['id']}_2x.png")
        print(f"{s['id']}: box {bb['width'] * k:.0f}x{bb['height'] * k:.0f} canvas px at ({x:.0f},{y:.0f}), scale {k:.4f}")
    b.close()
