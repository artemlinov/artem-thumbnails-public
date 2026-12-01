#!/usr/bin/env python3
"""Render a coded laptop-screen page to a PNG at MacBook Pro 16" resolution (3456 x 2234).

    python3 engine/render_screen.py <page.html> <out.png> [--query v=b] [--width 1728 --height 1117 --scale 2]

Uses the installed Google Chrome through Playwright, so fonts and shadows look like a real Mac app.
"""
import argparse, pathlib
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("page"); ap.add_argument("out")
ap.add_argument("--width", type=int, default=1728)
ap.add_argument("--height", type=int, default=1117)
ap.add_argument("--scale", type=float, default=2)
ap.add_argument("--query", default="", help="e.g. v=b to pick a variant of the page")
a = ap.parse_args()

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": a.width, "height": a.height}, device_scale_factor=a.scale)
    pg.goto(pathlib.Path(a.page).resolve().as_uri() + ("?" + a.query if a.query else ""))
    pg.wait_for_timeout(300)
    pg.screenshot(path=a.out)
    b.close()
print("wrote", a.out)
