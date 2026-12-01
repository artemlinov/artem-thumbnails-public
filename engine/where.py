"""Where things are on this computer, for every Python script. All paths use forward slashes, no slash at the end.
  REPO    this folder
  PHOTOS  the photo library
  VIDEOS  the folder with a folder per video (usually in Drive); finished thumbnails go in <VIDEOS>/<NN Title>/Thumbnails
  WORK    jobs/ in this folder: thumbnails being made (PSDs, previews), a folder per video; <WORK>/<NN Title>/ mirrors
          <VIDEOS>/<NN Title>/Thumbnails/, and engine/share.py copies finished files across. Never uploaded.
PHOTOS and VIDEOS come from config/paths.local.json (SETUP.md, Folders). font(name) finds an installed font file.

A script in jobs/<NN Title>/Claude work/scripts/ loads it with these two lines (they work at any depth):
    sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / "engine" / "where.py").exists()) / "engine"))
    from where import REPO, PHOTOS, VIDEOS, WORK
"""
import glob, json, os
from pathlib import Path

REPO = Path(__file__).resolve().parents[1].as_posix()
try:
    _P = json.load(open(os.path.join(REPO, "config", "paths.local.json"), encoding="utf-8"))
except (OSError, ValueError):
    _P = {}
PHOTOS = (_P.get("photos") or "").replace("\\", "/").rstrip("/")
VIDEOS = (_P.get("videos") or "").replace("\\", "/").rstrip("/")
WORK = REPO + "/jobs"


def font_dirs():
    if os.name == "nt":
        return [Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts", Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"]
    return [Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts")]


def font(name):
    """The installed font file called name (e.g. "Inter-Medium.ttf"), from the user's or the computer's font folder."""
    for d in font_dirs():
        hits = glob.glob(str(d / "**" / name), recursive=True)
        if hits:
            return hits[0]
    raise FileNotFoundError(f"the font file {name} is not installed (SETUP.md, Fonts)")
