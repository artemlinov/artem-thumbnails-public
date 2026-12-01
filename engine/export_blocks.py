#!/usr/bin/env python3
"""Render every block of the thumbnail-background layout (?v=bg in a timeline page) as its own transparent PNG,
at twice thumbnail size, and write a list of where each one goes.

    python3 engine/export_blocks.py <timeline.html> <out dir> [layout, default bg]

Writes <out dir>/<row>-<n>.png and <out dir>/blocks.jsx (var BLOCKS = [...], thumbnail pixels) for the Photoshop build.
"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

page_path, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
layout = sys.argv[3] if len(sys.argv) > 3 else "bg"
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 2300, "height": 900}, device_scale_factor=2)
    pg.goto(page_path.as_uri() + "?v=" + layout)
    pg.wait_for_timeout(300)
    tracks = pg.evaluate("TRACKS.map(t => ({color: t.color, y: t.y, h: t.h - 16, spare: !!t.spare, clips: t.clips.map(c => ({x: c.x, w: c.w, label: c.label}))}))")
    blocks = []
    counts = {}
    for t in tracks: counts[t["color"]] = counts.get(t["color"], 0) + 1
    for ti, t in enumerate(tracks):
        for ci, c in enumerate(t["clips"]):
            # a colour used by one track keeps the old name; a colour used by several tracks gets the track's number
            name = f"{t['color']}-{ci + 1}.png" if counts[t["color"]] == 1 else f"{t['color']}{ti}-{ci + 1}.png"
            pg.locator(f'[data-id="{ti}-{ci}"]').screenshot(path=str(out / name), omit_background=True)
            blocks.append({"file": name, "row": t["color"], "label": c["label"], "x": c["x"], "y": t["y"], "w": c["w"], "h": t["h"], "spare": t["spare"]})
    b.close()
(out / "blocks.jsx").write_text("var BLOCKS" + ("" if layout == "bg" else "_" + layout) + " = " + json.dumps(blocks, indent=1) + ";\n")
print("wrote", len(blocks), "blocks to", out)
