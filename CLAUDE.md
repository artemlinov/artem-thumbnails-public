# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this folder is

The Everygen team's thumbnail system for the Everygen YouTube channel. A thumbnail is a layered 1920x1080 Photoshop file that Artem finishes by hand. Claude drives Photoshop with scripts and makes the assets that go into it. There is no build, lint or test step: a "build" is a JSX script run inside Photoshop, and the check is looking at the exported JPEG.

This repo holds the method (this file), the tools (`engine/`) and the setup. Each video's own work (its scripts, masks, AI photos, assets, PSDs and previews) is made in `jobs/<NN Title>/` and then kept in that video's folder, never in the repo.

## Working rules

These come from Artem's feedback on video 13. They override convenience.

- **Agree first.** Settle the approach and get a go-ahead before starting each new deliverable. Looking at files and measuring frames without being asked is fine.
- **Plain build first.** Photo as shot, cutout of him, text, tiles, arrows, and nothing else. He does colour and finishing himself. Offer clean-up, colour work or effects in words; do not build them unasked.
- **Photoshop is where thumbnails are assembled.** Do not propose code-rendered whole thumbnails. Coded or AI-generated assets placed into the file are welcome (Everygen for AI images; he has unlimited credits).
- **He edits between turns.** Read the open document's layers before every scripted change, change only what was asked, and never rebuild a file he has touched. Say whether you saved it.
- **Keep him realistic.** No changes to his proportions. In the dark-room layouts his face stays his real pixels. On light-theme thumbnails he chose an AI pass on his photo (2026-11-14); see that section.
- **Whole laptop screen in frame** whenever a laptop is in the shot.
- **The background is not the focus.** Decorative elements start around 50% opacity with no shadows, the room gets its own dim layer, and the room is not blurred unless he asks.
- **Offer options.** Show three versions of a new visual asset. When a note has two readings, build both as switchable groups and say which reading each is.
- **Sketches are rough.** Take the idea from a sketch, then lay it out properly; do not copy its spacing.
- **Many similar pieces go on one layer.** Group them, convert the group to a smart object, and put the opacity on that layer.
- **Check at YouTube size before reporting.** Put the new version next to the previous one and the reference outlier at 640, 360 and 168 px wide. Darker and busier both lose at small size.
- **Send a preview image with every change;** he steers while the work is running.

## Commands

```bash
python3 engine/ps.py "jobs/<NN Title>/Claude work/scripts/<script>.jsx"   # run a script in Photoshop (Mac or Windows); prints its log
PS_APP="Adobe Photoshop 2026" python3 engine/ps.py <script>   # another version (default: the running one, else the newest)

python3 engine/cutout.py <frame.png> <out dir>        # cut-out masks: person.png, inst_all.png, faces.json (about a minute)
python3 engine/share.py "jobs/<NN Title>/<file or folder>"   # finished files into the video's Thumbnails folder (Drive)
python3 engine/share.py --archive "jobs/<NN Title>"           # end of a video, with his OK: all of it across, then off this computer

python3 engine/merge_masks.py <ps_subject_4k.png> <inst_all.png> <mask_subject_4k.png> [--below 1150]
python3 engine/mask_to_canvas.py <mask_4k.png> <out.png> --scale S --ox X --oy Y [--shrink 1 --feather 0.7]
python3 engine/clean_cutout.py <photo> <mask_4k.png> <out.png>      # before a cutout goes on a different background
python3 engine/make_arrow.py out.png --dx 300 --dy 125 [--flip]     # prints where the tip is, for placing it
python3 engine/make_dotted_arrow.py out.png --pts x,y x,y x,y x,y   # dotted curved arrow, canvas-size at 2x (lands in place); --dash 24 for dashes
python3 engine/rim_light.py <photo> <mask_4k.png> <out prefix> --scale S --ox X --oy Y   # edge highlights for a cutout on a light background
python3 engine/compare_sheet.py out.jpg "label=a.jpg" "label=b.jpg" # side by side at 640, 360 and 168 px
python3 engine/ps.py engine/dump_layers.jsx                         # print the front document's layer tree (changes nothing)
python3 engine/match_grade.py <reference.png> --ref-box x0,y0,x1,y1 --out curves.json --photo <photo> <mask> S OX OY   # skin numbers of a photo against a reference
python3 engine/fit_live_text.py <work dir> x0,y0,...,x3,y3          # Warp Text numbers that put live text on a plane (gotchas)

python3 engine/render_screen.py <page.html> <out.png> [--query v=c]         # 3456x2234 (16" MacBook Pro)
python3 engine/export_blocks.py <timeline.html> <out dir> [layout]          # each block as a transparent PNG + blocks.jsx
python3 engine/render_place.py <page.html> <out dir> <spec.json>            # page elements as 2x-canvas PNGs that land in place
python3 engine/render_cards.py <page.html> <out dir> [pad]                  # each .card of a page as its own transparent PNG at 2x
```

A new computer or a fresh copy: when `uv run config/check.py` does not print READY, set it up first with `SETUP.md`. Python runs from `.venv` (packages in `requirements.txt`; playwright uses the installed Google Chrome). Photoshop must be running; scripts time out after 15 minutes. Artem works in Photoshop 2027 and asked for it to be used from 2026-11-16 on; 2026 is still installed. Naming a version that is not running starts it, so never run a script against 2026 unless he asks. If a script reports no open documents, he has closed the file: a read-only look can open it and close it again without saving.

## How a thumbnail is put together

**One mapping ties everything together.** The photo is a 3840x2160 frame placed in the 1920x1080 document, and each build script starts with three numbers: `canvas = 4K pixel * SCALE + (OX, OY)`. Masks are made at 4K and mapped with the same three numbers (`mask_to_canvas.py`), so anything measured on the frame lands in the right place.

**Layer order is the design.** Bottom to top: the photo (a smart object), anything that should sit behind him (tiles, headline, timeline blocks), `Artem (cutout)`, anything in front of him (arrows, banner), then his colour layers over everything. The cutout is a linked copy of the photo smart object with a mask, so the two always match.

**Steps for a new frame**, each a small script in `jobs/<NN Title>/Claude work/scripts/` (starters in `engine/templates/`):

1. `<frame>_01_subject.jsx` runs Photoshop's Select Subject at 4K; `engine/cutout.py` gives its masks; `merge_masks.py` combines them. Select Subject was the better of the two on hair when the other was Apple's Vision; the free models that replaced Vision on 2026-12-01 were cleaner than it on hair and arms, so see whether Select Subject still adds anything.
2. `<frame>_02_build.jsx` creates the document. Start from `engine/templates/02_build.jsx` and set the frame, the three mapping numbers and the positions.
3. Later scripts (`_03_`, `_04_`, ...) act on the open document and touch only named layers.

**Take styling from his last finished file, not from old scripts.** Tile groups and his colour layers are copied across with `layer.duplicate(otherDocument, ElementPlacement.PLACEATBEGINNING)`. As last read on 2026-11-13 his colour layers were: "Color and vibrance" (temperature -12, tint -7, vibrance +68) and "Grain" (20 / 25 / 50) over everything, "Clarity and dehaze" (10 / 24), and a Curves lift clipped to the cutout.

**`engine/ps_lib.jsx`** is loaded by every script with `$.evalFile(ROOT + "/engine/ps_lib.jsx")`. `run(fn)` wraps a script (pixel units, no dialogs, returns the log). The helpers worth knowing: `placeFile`, `fitWidth`, `moveTo`, `box` (bounds without effects), `roundRect`, `addText`, `setFX`, `maskFromFile`, `selectFromMask`, `contentAwareFill`, `replaceContents`, `gaussianBlur`, `solidFill`, `adjVibrance`, `exportJPEG`.

**Coded assets.** `engine/screens/timeline.html` is our own minimal video-editor timeline. Everything adjustable is in its first `<script>` block: `?v=c` is the laptop-screen look Artem picked, `?v=<layout>` lays the same blocks out in thumbnail pixels as a background (layouts `bgA`, `bgB`, `bgC1A`-`bgP5D`, one per past thumbnail), `&theme=dark` the dark editor, `&w=` the page width (match the display's shape), `&logo=` and `&tile=` the Claude logo built into the editor. Copy it into the video's `Claude work/assets/` before adding a layout. Coded pages that need fonts or styles load them from beside the page, never from someone's Drive.

**Putting a screen on a laptop:** measure the display's four corners and the notch on 6x crops of the frame, place the image as a smart object above the cutout and its clipped layers, and mask it to the measured outline minus the notch. When the laptop is turned to the camera and the display is not a rectangle, measure the four corners of the lit area and warp the screen onto them in Python instead; the page's notch landing on the photo's notch confirms the corners. Before warping a page onto a display, match the page's shape to the display's (a 16:10 page on a 16:9 monitor came out stretched 11%, "a bit squashed"). When a file holds several photos, line every one up on the same frame (SIFT on the screen area), so one screen layer and one set of logo layers fit all of them.

## Light-theme thumbnails (him on a near-white background)

Worked out on video 14 on 2026-11-14 and approved by Artem ("we cracked this"). His references are his old designer's "100% AI" thumbnail and the "Build Your First AI Agent" outlier (youtube.com/watch?v=rCkYVxOX-dI).

**The photo comes from an AI pass, not from grading.** The designer's face was redrawn by an image model: lined up against the raw `Face Only` frames it has different teeth, browner eyes, redrawn lashes and no moles. Two things were tried on his real pixels first and rejected outright: the photo as shot with edge highlights, and tone curves fitted to the designer's skin numbers (`engine/match_grade.py`). Do not offer either as a way to reach this look.

Steps:

1. **Pick the frame** from the library's `Face Only` set (black tee, which he prefers on light backgrounds). Use the original, uncropped frame; he does not want cut-outs fed to the model.
2. **Get it into Everygen.** Since 2026-11-19 this needs nothing from him: `prepare_generation_input_upload` (kind `referenceImage`, `curl: true`, the file's exact size), run the `curl` it returns with the library path, then `complete_generation_input_upload`, which gives the URL. PNGs up to 25 MB go as they are. The older way still works: `upload_media_widget`, he drops the frame, and the URL comes back in his reply. The designer's face is already uploaded: [link]
3. **Generate** with `generate_image_batch`, 16:9, his frame as the first reference and the designer's face as the second. The prompt that worked: keep the same man, face shape, eye colour, hairstyle, expression, head position and framing and the black tee; change the light and finish to match image 2 (high-key studio light, luminous skin, soft glossy highlights on forehead, nose, cheekbones and chin, lighter golden hair with crisp strands); state what the hands do; plain very light grey-white studio background; no text or graphics. The two full prompts (hand removed, pointing hand added) are in `engine/ai-pass-prompts.md`.
4. **Model: Seedream 5 Pro** (`dola-seedream-5-0-pro-260628`, 2K, returns 2720x1536). Artem's verdict on the three tried: Seedream "is the best, it just needs a bit of vibrance/saturation"; GPT Image 2.5 Sunburst "is close"; "Nano banana sucks". Skip Nano Banana Pro and GPT Image. Seedream 5.5 (`dola-seedream-5-5-261028`, 1 credit) appeared later; on video 15 he picked Seedream 5.5 or 5 Pro every time, and on 2026-11-19 said "no need to run GPT image from now on because seeDream is just way better every time". Run Seedream 5 Pro and Seedream 5.5 only.
5. **Gestures go in the same pass.** A pointing hand asked for in the prompt came out natural. A forearm cut from another frame and pasted on did not: "The hand on the first concept looks absolutely terrible". Removing a hand works the same way: say both arms are down and out of frame. A hand Seedream blurs with its depth of field cannot be fixed by matting: generate it again with a crop of a reference hand (no face) as image 2.
6. **Cut it out**: Select Subject on the AI photo, `engine/cutout.py`, then merge the masks, round off the tee's edge and work out the placement. The result is 16:9 with him small in the middle, so scale it until his head is the size the layout needs and the picture's bottom edge reaches the bottom of the canvas.
7. **In the PSD:** `Background colour` (solid fill, about 243/245/247), background graphics, text, then the AI cutout as a smart object with a mask and no layer effects (no outer glow: "you always add this outer glow to the image of me that i always remove", 2026-11-19), a Vibrance layer clipped to it (+25 vibrance, +12 saturation brings Seedream's skin from about 32% to 36% saturation; the designer's is 38%), anything in front of him, then his Grain at 50% (at full strength it speckles flat colours). His night colour layers (Curves, Color and vibrance) go in switched off: with their night settings they turn his face cool and pink.

**How he finished the two video-14 files** (read from his saved PSDs on 2026-11-15, after "you did 95% of the work which is exactly my goal with this project"). Start the next light-theme build from these, not from the first-build numbers:

- **Bigger, less white (concept 1).** He scaled the timeline group to about 124% (ruler at y 300, band down to y 868, playhead at x 683), enlarged the headline about 6% and moved it up to y 31, and moved "I promise..." down to y 902. He made himself 1% larger and about 20 px lower. The headline there is Inter Bold, not Inter Black.
- **Vivid graphics (concept 1).** He switched `Color and vibrance 1` on over everything with vibrance +63 and temperature and tint at zero. That is what makes the 60% timeline blocks and the orange read strongly.
- **The photo: a slight cool shift and more colour** on the clipped Vibrance layer. Concept 1: temperature -8, tint -7, vibrance +31, saturation +12 (under the +63 layer). Concept 2, with nothing over everything: temperature -3, tint -5, vibrance +11, saturation +47. Skin in his concept 1 export measures about what it did before his changes (forehead 24 to 26% saturation, cheek 36%), so the gain he added is mostly in the graphics.
- **One orange per thumbnail.** On 2026-11-16 he asked for all the oranges on concept 2 to be the same: "Looks a bit amateur with diff shades of orange". The icons had been drawn in their own brand colours (send button 198,97,63, mascot 217,119,87) next to the 230,84,36 headline and logo. Draw every orange element in the headline's orange from the start.

Known drift: every model redraws his teeth whiter and more even and moves his eyes toward brown, as the designer's did. He has seen this and accepted it.

**The room continues into the video.** An AI photo goes in the video's own room (for the night room: navy wall, one small cyan glow low beside his head), so the click feels continuous; a big pale ring of light round his head was the "harsh" look he rejected.

## Dark thumbnails

No full UI behind him: black, one simple bright graphic, and light that ties him in (video 16, after "the compositing is really really bad, nothing pops absolutely and nothing is blended in together"; the bar was three dark outliers: black with a faint grid, one white line graphic with glowing accent dots and handwritten labels, a bright face whose dark clothes melt into the black, one styled word). A logo on a screen should belong to the interface, built in the page's own style; a logo "slapped" on and burned into the UI was rejected.

## Matching a reference photo's light

Worked out on video 15's desk photos (2026-11-24) after four rounds that described the light in words and missed: the key on the wrong side, the room's blue on his skin, blown highlights, a black room.

- Measure the reference first (face brightness, which cheek is brighter, skin warmth, the wall) and check results against the same numbers before showing them. A reference's background measured as a whole can mislead: one darkened only its corners where ours darkened the whole top band.
- Give Seedream the reference photo itself as image 2, cropped to his face and the background with no text, and say to use it only for the light, colours and room. That got the brightness, warm skin and room right; 5 Pro still keeps image 1's direction of light.
- A full-scene photo of him as a reference makes Seedream copy its whole composition; describe a room in words instead, or crop.
- Naming a softbox or lamp makes Seedream draw one. Say "There is no lamp, no softbox and no light panel anywhere in the picture".
- Seedream would not move the mouse to his other hand from text. A phone photo of the pose, used as image 1, fixed the pose and the layout at once.

## Judging a photo before building

Measure hair top, chin and the laptop lid's edges on the 4K frame, then work out their share of the canvas at the scale where the whole laptop screen still fits. The reference for the "person, two tiles, laptop" layout has the head at 43% of frame height and 18% of width, laptop 37% of width. A frame where he sat back gave 38.5% and he found his head too small; leaning toward the lens gave 44%.

Shooting notes he accepted: lean in, wear a light or mid-tone top in the dark room (black disappears into it; on a light background he prefers black), keep coloured light on the wall and off his face, and shoot an empty-room plate.

## Photoshop scripting gotchas

- Save for Web marks the document as changed. Export previews from `doc.duplicate(name, true)` and close the copy.
- Setting `doc.activeLayer` to a hidden layer or group switches it on. Hide things again as the last step before exporting or saving.
- `layer.kind` throws on the newer adjustment layers (Grain, Clarity and dehaze). Wrap property reads in try/catch.
- `layer.bounds` includes layer effects, and for masked or mostly transparent layers it follows the visible pixels. Size and move by `box()`, and place such layers as full-frame images with a separate mask.
- A group cannot be moved into another group with `move(group, INSIDE)`; create it with `parent.layerSets.add()`.
- `placeFile` shrinks anything larger than the canvas to fit. Always follow it with `fitWidth` and `moveTo`.
- A PNG opened on its own has no `backgroundLayer`; use `doc.layers[doc.layers.length - 1]`.
- A mask image loaded as a selection must be the top layer (`selectFromMask` handles this).
- Content-Aware Fill: one whole selection per object, or it copies the leftover half back in. It samples skin too, so fill on a copy where he is painted over and composite only the filled areas back. Generative Fill cannot be run from a script (`syntheticFill` gives a program error).
- Converting a group to one layer: set the group's opacity to 100, run `newPlacedLayer`, then set the opacity on the new layer.
- A filter applied to a smart object becomes an editable Smart Filter.
- Read coordinates from zoomed crops with a pixel grid, never from a downscaled preview.
- A PNG the size of the canvas (or exactly 2x) lands in place when placed. Do not `fitWidth` or `moveTo` it: its box is only the visible pixels.
- Layers he will resize must be tight: a canvas-size PNG's transform box is the whole picture, so for anything he may scale, crop it to its own pixels and place it at the same box.
- A group inside a group is made with `parent.layerSets.add()`; converting it with `newPlacedLayer` leaves the new layer inside the parent.
- Check the merged mask below the shoulders on a light background: Apple Vision's masks left a sawtooth along clothing there, which had to be rounded off.
- App icon files are full squares. Round the corners before putting one next to other icons.
- A screen laid over a photo whose own screen is white needs fitting to the outer edge of the photo's light, plus about 1 px under the bezel. A SIFT outline sits on the light's halfway line, and AI photos draw some rows of the screen wider than others. Give the screen layer the photo's own scale on each axis. Photoshop rounds a transformed layer's size to whole pixels, so half a pixel of white can show.
- Copying layers out of a document marks it as changed. Close it without saving. `layer.duplicate(otherDocument)` also switches every copy on, even ones hidden in the source: set visibility after copying.
- Match a new text layer to one of his by its box, not by the size number: at the same font and "size" 230, `addText` came out 859 px wide against his 1006.
- A perspective (four-corner) transform by script: the `rectangle` and `quadrilateral` lists are ignored without an error. `Trnf` takes perspective only as `Usng` (a point in percent units) next to offset, scale, skew and angle, and there is no formula from corners to those numbers. Find them by trying them on a copy of the layer in a throwaway document and reading the corners back from `smartObjectMore.nonAffineTransform`, which lands within a fraction of a pixel in about 20 tries. Convert text or a group to a smart object first; the result stays an editable perspective transform.
- A live text layer cannot take a four-corner transform, and Artem wants text he can retype in place: asked on 2026-11-15 to "make the text editable while adjusting its perspective? If not, then remove the perspective", so text inside a smart object does not count. Use Warp Text with bend 0 and the two distortion values (`textItem.warpHorizontalDistortion`, `warpVerticalDistortion`, decimals accepted) plus scale, skew and rotation; the layer stays ordinary text and keeps the look when retyped. It follows a real plane in heights and slant to about 1 px, but letters keep even widths where true perspective narrows the far ones. `engine/fit_live_text.py` finds the numbers by rendering tries in a throwaway document and comparing them glyph by glyph with the exact picture, weighting the word's two ends.
- A four-corner fit on a small layer (the 200 px spark) can make `Trnf` fail with "the result would be too big": fit scale, skew and rotation first, limit each step, and survive failed tries.
- A group converted to a smart object keeps the full extent of its layers' glows and shadows, so its corners sit outside the visible artwork. Map the corners, not the artwork's box.
- `layer.visible` on an art layer inside a switched-off group reads false even when its own eye is on (groups inside it read true). Read the layer's own flag with `executeActionGet` on its id (`Vsbl`) before "fixing" anything.
- `engine/scene_assets.py` and `engine/deblue_skin.py` relight and clean a photo, a treatment he rejected on video 13. They work; use them only if he asks for that kind of edit.

## Where files live

- **This folder** holds the method and the tools. No script names a computer's own folders, so the folder can live anywhere: `engine/ps.py` gives every JSX script `ROOT` (this folder), `PHOTOS` (the photo library), `VIDEOS` (the folder with a folder per video) and `WORK` (`jobs/` here), and Python scripts take `REPO`, `PHOTOS`, `VIDEOS`, `WORK` and `font()` from `engine/where.py` (the two lines to load it are in its header). `PHOTOS` and `VIDEOS` are set in `config/paths.local.json`, which stays on each computer.
- **Making and finishing.** A video's work lives in `jobs/<NN Title>/` while it is made (never uploaded): the PSDs, which he opens and finishes from there, Claude's previews in `Exports/Claude/<thumbnail>/`, and Claude's own working files (scripts, masks, AI photos, coded assets) in `Claude work/`. `python3 engine/share.py` copies finished files into the video's `Thumbnails` folder (`<VIDEOS>/<NN Title>/Thumbnails/`, keeping the same subfolders): after every preview round, and the PSD each time he gets a version. At the end of a video, with his OK, `--archive` moves the whole job there and clears it from `jobs/`. Never save into the video's folder directly: Drive cancels the upload of a file written again while it uploads and leaves it stuck ("Can't download"; 46 previews on 2026-12-01). Reading finished files from there is fine, and an earlier video's archived `Claude work/` is where to look for a script or asset to start from. His final JPEGs sit in `Exports/` (named like the PSD) and reusable cut-outs and icons in `Assets/`.
- **Photos of him** are a library (the setting `photos`, `PHOTOS` in scripts): one folder per setup, files named by expression, 3840x2160. `Face Only`, `Keyboard & Mouse` and `Looking Back` are the black-tee shoots; `Holding Laptop`, `Desk No Laptop` and `Empty Room` are the night room from video 13; `Laptop` is layout references, not frames to cut out; so is `Monitor` (his phone shoot at the desk in a light blue tee, 2026-11-23: HEICs in `Good` and `Raw`, his 16:9 picks in `16x9 picks`). `Live Talking` is 32 stills from a recording on 2026-11-06, not yet named by expression. New frames go here as a new set or into the matching one, named the same way. Scripts read frames from `PHOTOS` by path; do not copy them here.
- **GitHub:** this folder is the private repo `artemlinov/artem-thumbnails`, the Everygen team's copy (its history was started fresh on 2026-12-01 with the method and tools only). Its public copy is `artemlinov/artem-thumbnails-public`: the same files with links to his own files replaced, and no history. `tools/public_copy.py` builds it (the share-on-github skill's tool; its lists at the top are the only differences). To refresh it after a save: `python3 tools/public_copy.py <empty folder> --push artemlinov/artem-thumbnails-public`, and only with his OK, as with every upload. A new image that shows someone who is not him goes in that tool's `LEAVE_OUT` before it is committed. Both are separate from `artem-editor` (the video editing system); never commit or push there from here.
