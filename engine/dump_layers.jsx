// Print the layer tree of the active document (name, kind, visibility, opacity, blend mode, clipping, box, text).
// Read-only: changes nothing. Set DUMP_DOC (a document name) before loading to pick a document that is not in front.
$.evalFile(ROOT + "/engine/ps_lib.jsx");
(function () {
    return run(function (log) {
        var doc = app.activeDocument;
        log.push("document: " + doc.name + " " + doc.width.as("px") + "x" + doc.height.as("px") + " saved=" + doc.saved);
        function walk(parent, ind) {
            for (var i = 0; i < parent.layers.length; i++) {
                var L = parent.layers[i], s = ind + (L.typename == "LayerSet" ? "[group] " : "") + L.name;
                var kind = ""; try { kind = String(L.kind).replace("LayerKind.", ""); } catch (e) { kind = "?"; }
                var clip = false; try { clip = L.grouped; } catch (e) {}
                var bm = ""; try { bm = String(L.blendMode).replace("BlendMode.", ""); } catch (e) {}
                s += "  {" + (L.typename == "LayerSet" ? "" : kind + ", ") + (L.visible ? "on" : "OFF") + ", " + Math.round(L.opacity) + "%, " + bm + (clip ? ", clipped" : "") + "}";
                try { var b = box(L); s += " [" + Math.round(b.x) + "," + Math.round(b.y) + " " + Math.round(b.w) + "x" + Math.round(b.h) + "]"; } catch (e) {}
                if (kind == "TEXT") { try { var t = L.textItem; s += " text='" + t.contents.replace(/\r/g, " / ") + "' font=" + t.font + " size=" + Math.round(t.size.as("px")) + " color=" + Math.round(t.color.rgb.red) + "," + Math.round(t.color.rgb.green) + "," + Math.round(t.color.rgb.blue); try { s += " tracking=" + t.tracking; } catch (e) {} } catch (e) {} }
                log.push(s);
                if (L.typename == "LayerSet") walk(L, ind + "    ");
            }
        }
        walk(doc, "");
    });
})();
