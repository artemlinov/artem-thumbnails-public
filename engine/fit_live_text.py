#!/usr/bin/env python3
"""Concept 4: find the Warp Text and transform numbers that put a LIVE text layer on the laptop screen's plane.

Photoshop cannot give a text layer a four-corner transform, but Warp Text (bend 0, with horizontal and vertical
distortion) plus scale, skew and rotation comes close, and the layer stays ordinary editable text. There is no formula
for it, so this tries numbers in a throwaway Photoshop document, compares each render with the exact picture (the flat
text pushed through the real perspective) glyph by glyph, and steps toward it.

Needs, from the probe step: the throwaway document "tmp-warp" (2400 x 1400) open in Photoshop with the flat text as
its layer "base", and warp/inner_text.png (the flat text as it sits inside the logo smart object).

    python3 engine/fit_live_text.py <work dir> x0,y0,x1,y1,x2,y2,x3,y3     # the logo smart object's corners, TL TR BR BL
Prints the eight numbers: offset x, y (for the real document), width %, height %, skew, angle, warp horizontal, warp vertical.
"""
import json, pathlib, subprocess, sys
import cv2
import numpy as np
sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / "engine" / "where.py").exists()) / "engine"))
from where import REPO  # noqa: E402  (this folder, the photo library, the video folders: config/paths.local.json)

ROOT = pathlib.Path(REPO)
work = pathlib.Path(sys.argv[1])
corners = np.float32([float(v) for v in sys.argv[2].split(",")]).reshape(4, 2)
OFF = np.float32([240, 160])                 # the throwaway document is larger than the thumbnail, shifted by this much
TW, TH = 2400, 1400

flat = cv2.imread(str(work / "inner_text.png"), cv2.IMREAD_UNCHANGED)[..., 3]
ih, iw = flat.shape
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [iw, 0], [iw, ih], [0, ih]]), corners + OFF)
big = cv2.warpPerspective(cv2.resize(flat, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC),
                          M @ np.diag([0.25, 0.25, 1.0]), (TW, TH), flags=cv2.INTER_AREA)
cv2.imwrite(str(work / "target.png"), big)


def features(alpha):
    """Per glyph: centre x, centre y, spread in x, spread in y, tilt; then the word's left and right ends.
    Smooth in sub-pixels because alpha weights them."""
    n, lab, stats, _ = cv2.connectedComponentsWithStats((alpha > 40).astype(np.uint8), 8)
    blobs = sorted([i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > 400], key=lambda i: stats[i, cv2.CC_STAT_LEFT])
    out, ends = [], []
    for i in blobs:
        x, y, w, h = stats[i, :4]
        a = alpha[y:y + h, x:x + w].astype(float) * (lab[y:y + h, x:x + w] == i)
        m = a.sum(); ys, xs = np.mgrid[0:h, 0:w]
        cx, cy = (a * xs).sum() / m, (a * ys).sum() / m
        sx, sy = np.sqrt((a * (xs - cx) ** 2).sum() / m), np.sqrt((a * (ys - cy) ** 2).sum() / m)
        cov = (a * (xs - cx) * (ys - cy)).sum() / m / (sx * sy)
        out += [x + cx, y + cy, 3 * sx, 3 * sy, 30 * cov]
        cum = np.cumsum(a.sum(0)) / m                      # where 3% and 97% of the glyph's ink lies, left to right
        ends.append((x + np.interp(0.03, cum, np.arange(w)), x + np.interp(0.97, cum, np.arange(w))))
    return np.array(out + ([ends[0][0], ends[-1][1]] if ends else [])), len(blobs)


target, nglyph = features(big)
print("glyphs in the target:", nglyph)
WGT = np.array([0.25, 1, 0.25, 1, 1] * nglyph + [6, 6], float)

JSX = r'''
$.evalFile(ROOT + "/engine/ps_lib.jsx");
(function () { return run(function (log) {
    var P = %s, DIR = "%s/";
    var front = null; try { front = app.activeDocument; } catch (e) {}
    var tmp = app.documents.getByName("tmp-warp"); app.activeDocument = tmp;
    var base = tmp.artLayers.getByName("base");
    for (var n = 0; n < P.length; n++) {
        var p = P[n], d = base.duplicate(); d.visible = true; base.visible = false; tmp.activeLayer = d;
        var ti = d.textItem;
        ti.warpStyle = WarpStyle.ARC; ti.warpDirection = Direction.HORIZONTAL; ti.warpBend = 0;
        ti.warpHorizontalDistortion = p[6]; ti.warpVerticalDistortion = p[7];
        var t = new ActionDescriptor(), r = new ActionReference();
        r.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt")); t.putReference(cTID("null"), r);
        t.putEnumerated(cTID("FTcs"), cTID("QCSt"), cTID("Qcsa"));
        var o = new ActionDescriptor(); o.putUnitDouble(cTID("Hrzn"), cTID("#Pxl"), p[0]); o.putUnitDouble(cTID("Vrtc"), cTID("#Pxl"), p[1]);
        t.putObject(cTID("Ofst"), cTID("Ofst"), o);
        t.putUnitDouble(cTID("Wdth"), cTID("#Prc"), p[2]); t.putUnitDouble(cTID("Hght"), cTID("#Prc"), p[3]);
        var s = new ActionDescriptor(); s.putUnitDouble(cTID("Hrzn"), cTID("#Ang"), p[4]); s.putUnitDouble(cTID("Vrtc"), cTID("#Ang"), 0);
        t.putObject(cTID("Skew"), cTID("Pnt "), s);
        t.putUnitDouble(cTID("Angl"), cTID("#Ang"), p[5]);
        executeAction(cTID("Trnf"), t, DialogModes.NO);
        savePNGCopy(tmp, DIR + "eval_" + n + ".png");
        d.remove();
    }
    base.visible = true;
    if (front) { try { app.activeDocument = front; } catch (e) {} }
}); })();
'''


def render(params):
    (work / "batch.jsx").write_text(JSX % (json.dumps([[round(float(v), 4) for v in p] for p in params]), work))
    r = subprocess.run([sys.executable, str(ROOT / "engine/ps.py"), str(work / "batch.jsx")], capture_output=True, text=True,
                       env={**__import__("os").environ, "PS_APP": "Adobe Photoshop 2027"})
    if "ERROR" in r.stdout or r.returncode:
        raise SystemExit("Photoshop: " + r.stdout + r.stderr)
    out = []
    for n in range(len(params)):
        f, k = features(cv2.imread(str(work / f"eval_{n}.png"), cv2.IMREAD_UNCHANGED)[..., 3])
        out.append(f if k == nglyph else None)
    return out


base_f, _ = features(np.pad(flat, ((0, TH - ih), (0, TW - iw))))          # the flat text where "base" sits
tc, bc = target[:-2].reshape(-1, 5)[:, :2].mean(0), base_f[:-2].reshape(-1, 5)[:, :2].mean(0)
p = np.array([tc[0] - bc[0], tc[1] - bc[1], 96.3, 102.2, -7.1, -1.6, 7.3, -3.3])
step = np.array([3, 3, 2, 2, 1, 1, 3, 3], float)
best = (1e9, p)
for it in range(8):
    f0 = render([p])[0]
    if f0 is None:
        raise SystemExit("glyphs merged or went missing at " + str(p))
    raw = target - f0
    r0 = raw * WGT
    g = raw[:-2].reshape(-1, 5)
    err = float(np.sqrt((r0 ** 2).mean()))
    print(f"pass {it}: weighted rms {err:.2f} | heights and lines off by up to {np.abs(g[:, [1, 3]]).max():.2f} px, "
          f"word ends {raw[-2]:+.2f} and {raw[-1]:+.2f} px, letter centres along the line up to {np.abs(g[:, 0]).max():.1f} px   p = {np.round(p, 3).tolist()}")
    if err < best[0]:
        best = (err, p.copy())
    fs = render([p + np.eye(8)[j] * step[j] for j in range(8)])
    J = np.stack([(fs[j] - f0) / step[j] for j in range(8)], axis=1) * WGT[:, None]
    d = np.linalg.lstsq(J, r0, rcond=None)[0]
    trial = [p + d * s for s in (1.0, 0.5, 0.25)]
    errs = [float(np.sqrt((((target - f) * WGT) ** 2).mean())) if f is not None else 1e9 for f in render(trial)]
    k = int(np.argmin(errs))
    if errs[k] >= err - 0.01:
        break
    p = trial[k]
err, p = best
final = p.copy(); final[0] -= OFF[0]; final[1] -= OFF[1]
print("FIT", json.dumps([round(float(v), 4) for v in final]), "rms", round(err, 3))
