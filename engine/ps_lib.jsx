// Helpers for building thumbnails in Photoshop from a script.
// Load with:  $.evalFile(ROOT + "/engine/ps_lib.jsx");
// All sizes and positions are in document pixels.

var cTID = function (s) { return charIDToTypeID(s); };
var sTID = function (s) { return stringIDToTypeID(s); };

function px(v) { return new UnitValue(v, "px"); }

function rgbColor(r, g, b) { var c = new SolidColor(); c.rgb.red = r; c.rgb.green = g; c.rgb.blue = b; return c; }

function rgbDesc(c) {
    var d = new ActionDescriptor();
    d.putDouble(cTID("Rd  "), c[0]); d.putDouble(cTID("Grn "), c[1]); d.putDouble(cTID("Bl  "), c[2]);
    return d;
}

// Layer box without its effects (shadow, glow), so layout maths stays exact.
function box(layer) {
    var b;
    try { b = layer.boundsNoEffects; } catch (e) { b = layer.bounds; }
    var x = b[0].as("px"), y = b[1].as("px");
    return { x: x, y: y, w: b[2].as("px") - x, h: b[3].as("px") - y };
}

function boxText(layer) {
    var b = box(layer);
    return "'" + layer.name + "' [" + Math.round(b.x) + "," + Math.round(b.y) + " " + Math.round(b.w) + "x" + Math.round(b.h) + "]";
}

function select(layer) { app.activeDocument.activeLayer = layer; return layer; }

function fitWidth(layer, w) { var b = box(layer); var s = w / b.w * 100; layer.resize(s, s, AnchorPosition.MIDDLECENTER); }
function moveTo(layer, x, y) { var b = box(layer); layer.translate(px(x - b.x), px(y - b.y)); }
function centerAt(layer, cx, cy) { var b = box(layer); layer.translate(px(cx - (b.x + b.w / 2)), px(cy - (b.y + b.h / 2))); }

// Place a file as an embedded smart object. Returns the new layer.
function placeFile(path, name) {
    var f = new File(path);
    if (!f.exists) throw new Error("missing file: " + path);
    var d = new ActionDescriptor();
    d.putPath(cTID("null"), f);
    d.putEnumerated(cTID("FTcs"), cTID("QCSt"), cTID("Qcsa"));
    executeAction(cTID("Plc "), d, DialogModes.NO);
    var L = app.activeDocument.activeLayer;
    L.name = name;
    return L;
}

// Live rounded-rectangle shape layer.
function roundRect(name, x, y, w, h, radius, color) {
    var d = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putClass(sTID("contentLayer"));
    d.putReference(cTID("null"), ref);
    var layer = new ActionDescriptor();
    var fill = new ActionDescriptor();
    fill.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(color));
    layer.putObject(cTID("Type"), sTID("solidColorLayer"), fill);
    var r = new ActionDescriptor();
    r.putInteger(sTID("unitValueQuadVersion"), 1);
    r.putUnitDouble(cTID("Top "), cTID("#Pxl"), y);
    r.putUnitDouble(cTID("Left"), cTID("#Pxl"), x);
    r.putUnitDouble(cTID("Btom"), cTID("#Pxl"), y + h);
    r.putUnitDouble(cTID("Rght"), cTID("#Pxl"), x + w);
    r.putUnitDouble(sTID("topRight"), cTID("#Pxl"), radius);
    r.putUnitDouble(sTID("topLeft"), cTID("#Pxl"), radius);
    r.putUnitDouble(sTID("bottomLeft"), cTID("#Pxl"), radius);
    r.putUnitDouble(sTID("bottomRight"), cTID("#Pxl"), radius);
    layer.putObject(cTID("Shp "), cTID("Rctn"), r);
    d.putObject(cTID("Usng"), sTID("contentLayer"), layer);
    executeAction(cTID("Mk  "), d, DialogModes.NO);
    var L = app.activeDocument.activeLayer;
    L.name = name;
    return L;
}

// Live gradient fill layer: black, fading from `fromPct` opacity at the top to clear at `clearAt` (0..1 down the canvas).
function topShade(name, clearAt) {
    var d = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putClass(sTID("contentLayer"));
    d.putReference(cTID("null"), ref);
    var layer = new ActionDescriptor();
    var g = new ActionDescriptor();
    g.putUnitDouble(cTID("Angl"), cTID("#Ang"), 90);
    g.putEnumerated(cTID("Type"), cTID("GrdT"), cTID("Lnr "));
    var grad = new ActionDescriptor();
    grad.putString(cTID("Nm  "), name);
    grad.putEnumerated(cTID("GrdF"), cTID("GrdF"), cTID("CstS"));
    grad.putDouble(cTID("Intr"), 4096);
    var colors = new ActionList();
    var locs = [0, 4096];
    for (var i = 0; i < 2; i++) {
        var cs = new ActionDescriptor();
        cs.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc([0, 0, 0]));
        cs.putEnumerated(cTID("Type"), cTID("Clry"), cTID("UsrS"));
        cs.putInteger(cTID("Lctn"), locs[i]);
        cs.putInteger(cTID("Mdpn"), 50);
        colors.putObject(cTID("Clrt"), cs);
    }
    grad.putList(cTID("Clrs"), colors);
    var trans = new ActionList();
    var stops = [[0, Math.round(4096 * (1 - clearAt))], [100, 4096]];   // gradient runs bottom -> top
    for (var j = 0; j < 2; j++) {
        var ts = new ActionDescriptor();
        ts.putUnitDouble(cTID("Opct"), cTID("#Prc"), stops[j][0]);
        ts.putInteger(cTID("Lctn"), stops[j][1]);
        ts.putInteger(cTID("Mdpn"), 50);
        trans.putObject(cTID("TrnS"), ts);
    }
    grad.putList(cTID("Trns"), trans);
    g.putObject(cTID("Grad"), cTID("Grdn"), grad);
    layer.putObject(cTID("Type"), sTID("gradientLayer"), g);
    d.putObject(cTID("Usng"), sTID("contentLayer"), layer);
    executeAction(cTID("Mk  "), d, DialogModes.NO);
    var L = app.activeDocument.activeLayer;
    L.name = name;
    return L;
}

// Point text, centred on cx, sitting on baselineY.
function addText(name, str, font, size, color, cx, baselineY, tracking) {
    var L = app.activeDocument.artLayers.add();
    L.kind = LayerKind.TEXT;
    L.name = name;
    var t = L.textItem;
    t.contents = str;
    t.font = font;
    t.size = px(size);
    t.color = rgbColor(color[0], color[1], color[2]);
    t.justification = Justification.CENTER;
    if (tracking) t.tracking = tracking;
    t.position = [px(cx), px(baselineY)];
    return L;
}

// Layer effects on the active layer. Any of: shadow, glow, stroke, overlay.
//   shadow:  {color, opacity, angle, distance, size, spread}
//   glow:    {color, opacity, size, spread}
//   stroke:  {color, size, position: "outside" | "inside" | "center"}
//   overlay: {color}
function setFX(o) {
    function base(d) {
        d.putBoolean(cTID("enab"), true);
        d.putBoolean(sTID("present"), true);
        d.putBoolean(sTID("showInDialog"), true);
    }
    var d = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putProperty(cTID("Prpr"), cTID("Lefx"));
    ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
    d.putReference(cTID("null"), ref);
    var fx = new ActionDescriptor();
    fx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100);
    if (o.shadow) {
        var s = new ActionDescriptor(); base(s);
        s.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Mltp"));
        s.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(o.shadow.color || [0, 0, 0]));
        s.putUnitDouble(cTID("Opct"), cTID("#Prc"), o.shadow.opacity);
        s.putBoolean(cTID("uglg"), false);
        s.putUnitDouble(cTID("lagl"), cTID("#Ang"), o.shadow.angle === undefined ? 90 : o.shadow.angle);
        s.putUnitDouble(cTID("Dstn"), cTID("#Pxl"), o.shadow.distance);
        s.putUnitDouble(cTID("Ckmt"), cTID("#Pxl"), o.shadow.spread || 0);
        s.putUnitDouble(cTID("blur"), cTID("#Pxl"), o.shadow.size);
        s.putUnitDouble(cTID("Nose"), cTID("#Prc"), 0);
        s.putBoolean(cTID("AntA"), false);
        s.putBoolean(sTID("layerConceals"), true);
        fx.putObject(cTID("DrSh"), cTID("DrSh"), s);
    }
    if (o.glow) {
        var g = new ActionDescriptor(); base(g);
        g.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID(o.glow.mode || "Scrn"));
        g.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(o.glow.color));
        g.putUnitDouble(cTID("Opct"), cTID("#Prc"), o.glow.opacity);
        g.putEnumerated(cTID("GlwT"), cTID("BETE"), cTID("SfBL"));
        g.putUnitDouble(cTID("Ckmt"), cTID("#Pxl"), o.glow.spread || 0);
        g.putUnitDouble(cTID("blur"), cTID("#Pxl"), o.glow.size);
        g.putUnitDouble(cTID("Nose"), cTID("#Prc"), 0);
        g.putUnitDouble(cTID("ShdN"), cTID("#Prc"), 0);
        g.putBoolean(cTID("AntA"), false);
        g.putUnitDouble(cTID("Inpr"), cTID("#Prc"), 50);
        fx.putObject(cTID("OrGl"), cTID("OrGl"), g);
    }
    if (o.stroke) {
        var k = new ActionDescriptor(); base(k);
        var pos = { outside: "OutF", inside: "InsF", center: "CtrF" }[o.stroke.position || "outside"];
        k.putEnumerated(cTID("Styl"), cTID("FStl"), cTID(pos));
        k.putEnumerated(cTID("PntT"), cTID("FrFl"), cTID("SClr"));
        k.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
        k.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100);
        k.putUnitDouble(cTID("Sz  "), cTID("#Pxl"), o.stroke.size);
        k.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(o.stroke.color));
        fx.putObject(cTID("FrFX"), cTID("FrFX"), k);
    }
    if (o.overlay) {
        var c = new ActionDescriptor(); base(c);
        c.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
        c.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(o.overlay.color));
        c.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100);
        fx.putObject(cTID("SoFi"), cTID("SoFi"), c);
    }
    if (o.inner) {      // inner shadow; with a light colour and Screen it reads as a highlight on the lit edge
        var n = new ActionDescriptor(); base(n);
        n.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID(o.inner.mode || "Mltp"));
        n.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(o.inner.color || [0, 0, 0]));
        n.putUnitDouble(cTID("Opct"), cTID("#Prc"), o.inner.opacity);
        n.putBoolean(cTID("uglg"), false);
        n.putUnitDouble(cTID("lagl"), cTID("#Ang"), o.inner.angle === undefined ? 90 : o.inner.angle);
        n.putUnitDouble(cTID("Dstn"), cTID("#Pxl"), o.inner.distance);
        n.putUnitDouble(cTID("Ckmt"), cTID("#Pxl"), 0);
        n.putUnitDouble(cTID("blur"), cTID("#Pxl"), o.inner.size);
        n.putUnitDouble(cTID("Nose"), cTID("#Prc"), 0);
        n.putBoolean(cTID("AntA"), false);
        fx.putObject(cTID("IrSh"), cTID("IrSh"), n);
    }
    if (o.gradient) {   // white (top) to black (bottom) wash, for a little volume
        var gr = new ActionDescriptor(); base(gr);
        gr.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID(o.gradient.mode || "SftL"));
        gr.putUnitDouble(cTID("Opct"), cTID("#Prc"), o.gradient.opacity);
        var gd = new ActionDescriptor();
        gd.putString(cTID("Nm  "), "volume");
        gd.putEnumerated(cTID("GrdF"), cTID("GrdF"), cTID("CstS"));
        gd.putDouble(cTID("Intr"), 4096);
        var cl = new ActionList(), cols = [[0, 0, 0], [255, 255, 255]], locs = [0, 4096];
        for (var ci = 0; ci < 2; ci++) {
            var cs = new ActionDescriptor();
            cs.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(cols[ci]));
            cs.putEnumerated(cTID("Type"), cTID("Clry"), cTID("UsrS"));
            cs.putInteger(cTID("Lctn"), locs[ci]); cs.putInteger(cTID("Mdpn"), 50);
            cl.putObject(cTID("Clrt"), cs);
        }
        gd.putList(cTID("Clrs"), cl);
        var tl = new ActionList();
        for (var ti = 0; ti < 2; ti++) {
            var ts = new ActionDescriptor();
            ts.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100);
            ts.putInteger(cTID("Lctn"), locs[ti]); ts.putInteger(cTID("Mdpn"), 50);
            tl.putObject(cTID("TrnS"), ts);
        }
        gd.putList(cTID("Trns"), tl);
        gr.putObject(cTID("Grad"), cTID("Grdn"), gd);
        gr.putUnitDouble(cTID("Angl"), cTID("#Ang"), 90);
        gr.putEnumerated(cTID("Type"), cTID("GrdT"), cTID("Lnr "));
        gr.putBoolean(cTID("Rvrs"), false);
        gr.putBoolean(cTID("Algn"), true);
        gr.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100);
        fx.putObject(cTID("GrFl"), cTID("GrFl"), gr);
    }
    d.putObject(cTID("T   "), cTID("Lefx"), fx);
    executeAction(cTID("setd"), d, DialogModes.NO);
}

// Photoshop's Select Subject on the active layer, then turn the selection into a layer mask.
function selectSubject() {
    var d = new ActionDescriptor();
    d.putBoolean(sTID("sampleAllLayers"), false);
    executeAction(sTID("autoCutout"), d, DialogModes.NO);
}
function maskFromSelection() {
    var d = new ActionDescriptor();
    d.putClass(cTID("Nw  "), cTID("Chnl"));
    var ref = new ActionReference();
    ref.putEnumerated(cTID("Chnl"), cTID("Chnl"), cTID("Msk "));
    d.putReference(cTID("At  "), ref);
    d.putEnumerated(cTID("Usng"), cTID("UsrM"), cTID("RvlS"));
    executeAction(cTID("Mk  "), d, DialogModes.NO);
}

// Flat JPEG of the whole document, for checking the result.
function exportJPEG(path, quality) {
    var o = new ExportOptionsSaveForWeb();
    o.format = SaveDocumentType.JPEG;
    o.quality = quality || 85;
    o.optimized = true;
    app.activeDocument.exportDocument(new File(path), ExportType.SAVEFORWEB, o);
}
function exportPNG(path) {
    var o = new ExportOptionsSaveForWeb();
    o.format = SaveDocumentType.PNG;
    o.PNG8 = false;
    o.transparency = true;
    app.activeDocument.exportDocument(new File(path), ExportType.SAVEFORWEB, o);
}

// Run fn with pixel units and no dialogs; always restore the user's settings. Returns the log text.
function run(fn) {
    var log = [];
    var u = app.preferences.rulerUnits, t = app.preferences.typeUnits, dd = app.displayDialogs;
    app.preferences.rulerUnits = Units.PIXELS;
    app.preferences.typeUnits = TypeUnits.PIXELS;
    app.displayDialogs = DialogModes.NO;
    try { fn(log); }
    catch (e) { log.push("ERROR: " + e + (e.line ? " (line " + e.line + ")" : "")); }
    finally { app.preferences.rulerUnits = u; app.preferences.typeUnits = t; app.displayDialogs = dd; }
    return log.join("\n");
}

// ---------------------------------------------------------------------------------------------
// Added for the photo-editing work (clean-up, colour looks, masks)

// Load a greyscale image (same pixel size as the document) as the selection. White = selected.
function selectFromMask(doc, path) {
    doc.activeLayer = doc.layers[0];              // the mask must land on top of the stack
    var tmp = placeFile(path, "tmp mask");
    var b = box(tmp);
    if (Math.round(b.w) != Math.round(doc.width.as("px"))) fitWidth(tmp, doc.width.as("px"));
    moveTo(tmp, 0, 0);
    doc.selection.load(doc.componentChannels[0]);
    tmp.remove();
}

function hasMask() {
    var r = new ActionReference();
    r.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
    return executeActionGet(r).getBoolean(sTID("hasUserMask"));
}
function deleteMask() {
    var d = new ActionDescriptor(), r = new ActionReference();
    r.putEnumerated(cTID("Chnl"), cTID("Chnl"), cTID("Msk "));
    d.putReference(cTID("null"), r);
    executeAction(cTID("Dlt "), d, DialogModes.NO);
}
// Give `layer` a mask from a greyscale image (replacing any mask it has).
function maskFromFile(doc, layer, path) {
    selectFromMask(doc, path);
    select(layer);
    if (hasMask()) deleteMask();
    maskFromSelection();
}

function contentAwareFill() {
    var f = new ActionDescriptor();
    f.putEnumerated(cTID("Usng"), cTID("FlCn"), sTID("contentAware"));
    f.putBoolean(sTID("contentAwareColorAdaptationFill"), true);
    f.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100);
    f.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
    executeAction(cTID("Fl  "), f, DialogModes.NO);
}

// Hue/Saturation adjustment layer. ranges: [{range:[beginFalloff, begin, end, endFalloff] in degrees, h, s, l}], master: {h,s,l}
// If a selection is active when it is made, Photoshop turns it into the layer's mask.
function adjHueSat(name, master, ranges) {
    var d = new ActionDescriptor(), r = new ActionReference();
    r.putClass(cTID("AdjL")); d.putReference(cTID("null"), r);
    var u = new ActionDescriptor(), t = new ActionDescriptor();
    t.putEnumerated(sTID("presetKind"), sTID("presetKindType"), sTID("presetKindDefault"));
    t.putBoolean(cTID("Clrz"), false);
    u.putObject(cTID("Type"), cTID("HStr"), t);
    d.putObject(cTID("Usng"), cTID("AdjL"), u);
    executeAction(cTID("Mk  "), d, DialogModes.NO);

    var s = new ActionDescriptor(), rs = new ActionReference();
    rs.putEnumerated(cTID("AdjL"), cTID("Ordn"), cTID("Trgt")); s.putReference(cTID("null"), rs);
    var v = new ActionDescriptor();
    v.putEnumerated(sTID("presetKind"), sTID("presetKindType"), sTID("presetKindCustom"));
    var list = new ActionList();
    var m = new ActionDescriptor();
    m.putInteger(cTID("H   "), master ? master.h || 0 : 0);
    m.putInteger(cTID("Strt"), master ? master.s || 0 : 0);
    m.putInteger(cTID("Lght"), master ? master.l || 0 : 0);
    list.putObject(cTID("Hst2"), m);
    for (var i = 0; ranges && i < ranges.length; i++) {
        var q = ranges[i], c = new ActionDescriptor();
        c.putInteger(cTID("LclR"), q.index);
        c.putInteger(cTID("BgnR"), q.range[0]); c.putInteger(cTID("BgnS"), q.range[1]);
        c.putInteger(cTID("EndS"), q.range[2]); c.putInteger(cTID("EndR"), q.range[3]);
        c.putInteger(cTID("H   "), q.h || 0); c.putInteger(cTID("Strt"), q.s || 0); c.putInteger(cTID("Lght"), q.l || 0);
        list.putObject(cTID("Hst2"), c);
    }
    v.putList(cTID("Adjs"), list);
    s.putObject(cTID("T   "), cTID("HStr"), v);
    executeAction(cTID("setd"), s, DialogModes.NO);
    var L = app.activeDocument.activeLayer; L.name = name; return L;
}

// Curves adjustment layer on the composite channel. points: [[in, out], ...] 0..255
function adjCurves(name, points) {
    var d = new ActionDescriptor(), r = new ActionReference();
    r.putClass(cTID("AdjL")); d.putReference(cTID("null"), r);
    var u = new ActionDescriptor(), t = new ActionDescriptor();
    t.putEnumerated(sTID("presetKind"), sTID("presetKindType"), sTID("presetKindDefault"));
    u.putObject(cTID("Type"), cTID("Crvs"), t);
    d.putObject(cTID("Usng"), cTID("AdjL"), u);
    executeAction(cTID("Mk  "), d, DialogModes.NO);

    var s = new ActionDescriptor(), rs = new ActionReference();
    rs.putEnumerated(cTID("AdjL"), cTID("Ordn"), cTID("Trgt")); s.putReference(cTID("null"), rs);
    var v = new ActionDescriptor();
    v.putEnumerated(sTID("presetKind"), sTID("presetKindType"), sTID("presetKindCustom"));
    var list = new ActionList(), ch = new ActionDescriptor(), rc = new ActionReference();
    rc.putEnumerated(cTID("Chnl"), cTID("Chnl"), cTID("Cmps")); ch.putReference(cTID("Chnl"), rc);
    var pts = new ActionList();
    for (var i = 0; i < points.length; i++) {
        var p = new ActionDescriptor();
        p.putDouble(cTID("Hrzn"), points[i][0]); p.putDouble(cTID("Vrtc"), points[i][1]);
        pts.putObject(cTID("Pnt "), p);
    }
    ch.putList(cTID("Crv "), pts);
    list.putObject(cTID("CrvA"), ch);
    v.putList(cTID("Adjs"), list);
    s.putObject(cTID("T   "), cTID("Crvs"), v);
    executeAction(cTID("setd"), s, DialogModes.NO);
    var L = app.activeDocument.activeLayer; L.name = name; return L;
}

// Full-canvas solid colour fill layer (live colour: double-click its swatch to change).
function solidFill(name, color) {
    var d = new ActionDescriptor(), r = new ActionReference();
    r.putClass(sTID("contentLayer")); d.putReference(cTID("null"), r);
    var layer = new ActionDescriptor(), fill = new ActionDescriptor();
    fill.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(color));
    layer.putObject(cTID("Type"), sTID("solidColorLayer"), fill);
    d.putObject(cTID("Usng"), sTID("contentLayer"), layer);
    executeAction(cTID("Mk  "), d, DialogModes.NO);
    var L = app.activeDocument.activeLayer; L.name = name; return L;
}

// Swap what a smart object contains (all its linked copies follow).
function replaceContents(layer, path) {
    select(layer);
    var d = new ActionDescriptor();
    d.putPath(cTID("null"), new File(path));
    executeAction(sTID("placedLayerReplaceContents"), d, DialogModes.NO);
}

function savePSD(doc, path) {
    var o = new PhotoshopSaveOptions(); o.layers = true; o.embedColorProfile = true;
    doc.saveAs(new File(path), o, false, Extension.LOWERCASE);
}
function savePNGCopy(doc, path) {
    var p = new PNGSaveOptions(); p.compression = 3;
    doc.saveAs(new File(path), p, true, Extension.LOWERCASE);
}
function closeIfOpen(name) {
    for (var i = app.documents.length - 1; i >= 0; i--) if (app.documents[i].name == name) app.documents[i].close(SaveOptions.DONOTSAVECHANGES);
}

// Gaussian Blur on the active layer. On a smart object it becomes an editable Smart Filter.
function gaussianBlur(radius) {
    var d = new ActionDescriptor();
    d.putUnitDouble(cTID("Rds "), cTID("#Pxl"), radius);
    executeAction(cTID("GsnB"), d, DialogModes.NO);
}

// Vibrance adjustment layer (the classic one: vibrance and saturation, -100..100). Made above the active layer.
function adjVibrance(name, vibrance, saturation) {
    var d = new ActionDescriptor(), r = new ActionReference();
    r.putClass(cTID("AdjL")); d.putReference(cTID("null"), r);
    var u = new ActionDescriptor(), t = new ActionDescriptor();
    t.putInteger(sTID("vibrance"), vibrance);
    t.putInteger(cTID("Strt"), saturation || 0);
    u.putObject(cTID("Type"), sTID("vibrance"), t);
    d.putObject(cTID("Usng"), cTID("AdjL"), u);
    executeAction(cTID("Mk  "), d, DialogModes.NO);
    var L = app.activeDocument.activeLayer; L.name = name; return L;
}
