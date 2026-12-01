#!/usr/bin/env python3
"""Render each .card of a coded page to its own transparent PNG at 2x (so it lands at half size in the canvas).
    python3 engine/render_cards.py <page.html> <out dir> [pad]
The shadow is part of each card, so the PNG is padded around the card by PAD px (CSS).
"""
import sys, pathlib
from playwright.sync_api import sync_playwright

page, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
PAD = int(sys.argv[3]) if len(sys.argv) > 3 else 40
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1920, "height": 1800}, device_scale_factor=2)
    pg.goto(page.as_uri())
    pg.wait_for_timeout(500)
    for el in pg.query_selector_all(".card"):
        bb = el.bounding_box()
        clip = {"x": bb["x"] - PAD, "y": bb["y"] - PAD, "width": bb["width"] + 2 * PAD, "height": bb["height"] + 2 * PAD}
        name = el.get_attribute("id")
        pg.screenshot(path=str(out / f"{name}.png"), clip=clip, omit_background=True)
        print("wrote", out / f"{name}.png", f"card {bb['width']:.0f}x{bb['height']:.0f} css px")
    b.close()
