// Starter for a new thumbnail file: the frame placed whole as a smart object, saved as a PSD with a preview JPEG.
// Copy into jobs/<NN Title>/Claude work/scripts/<frame>_02_build.jsx, fill in the names and the mapping, then add the
// layers (cutout, text, tiles, arrows) in this script or in later _03_, _04_ scripts that act on the open file.
// Mapping: canvas = 4K pixel * SCALE + (OX, OY); masks made at 4K go through the same numbers (engine/mask_to_canvas.py).
// The PSD and the preview are made in jobs/; engine/share.py puts them in the video's Thumbnails folder.
$.evalFile(ROOT + "/engine/ps_lib.jsx");

var SCALE = 0.5, OX = 0, OY = 0;

run(function (log) {
    var FRAME = PHOTOS + "/<set>/<expression>.png";
    var OUT = WORK + "/<NN Title>/";
    var PREV = OUT + "Exports/Claude/<thumbnail>/";
    var NAME = "<nn-short-title>-<thumbnail>";

    if (new File(OUT + NAME + ".psd").exists) throw new Error(NAME + ".psd already exists; not overwriting");
    closeIfOpen(NAME);
    new Folder(PREV).create();

    var doc = app.documents.add(1920, 1080, 72, NAME, NewDocumentMode.RGB, DocumentFill.WHITE, 1, BitsPerChannelType.EIGHT, "sRGB IEC61966-2.1");
    var photo = placeFile(FRAME, "Photo · <expression>");
    fitWidth(photo, 3840 * SCALE);
    moveTo(photo, OX, OY);
    log.push(boxText(photo));

    savePSD(doc, OUT + NAME + ".psd");
    log.push("saved " + OUT + NAME + ".psd");

    var copy = doc.duplicate(NAME + " preview", true);   // Save for Web marks a file as changed: export from a copy
    exportJPEG(PREV + NAME + ".jpg", 90);
    copy.close(SaveOptions.DONOTSAVECHANGES);
    app.activeDocument = doc;
    log.push("preview " + PREV + NAME + ".jpg");
});
