// Starter for a new frame's first step: Photoshop's Select Subject on the 4K frame, saved as a greyscale mask.
// Copy into jobs/<NN Title>/Claude work/scripts/<frame>_01_subject.jsx and fill in FRAME and OUT. Opens and closes the
// frame; touches no PSD. Then: python3 engine/cutout.py <frame> <the same layers folder>, and engine/merge_masks.py.
$.evalFile(ROOT + "/engine/ps_lib.jsx");
run(function (log) {
    var FRAME = PHOTOS + "/<set>/<expression>.png";                                 // a 3840x2160 frame from the library
    var OUT = WORK + "/<NN Title>/Claude work/layers/<frame>/ps_subject_4k.png";
    var back = app.documents.length ? app.activeDocument : null;
    new File(OUT).parent.create();
    var d = app.open(new File(FRAME));
    selectSubject();
    var ch = d.channels.add();
    d.selection.store(ch);
    d.artLayers.add();
    d.selection.selectAll(); d.selection.fill(rgbColor(0, 0, 0));
    d.selection.load(ch); d.selection.fill(rgbColor(255, 255, 255));
    d.selection.deselect();
    savePNGCopy(d, OUT);
    d.close(SaveOptions.DONOTSAVECHANGES);
    if (back) app.activeDocument = back;
    log.push("subject mask saved; open documents: " + app.documents.length);
});
