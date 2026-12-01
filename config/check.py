"""Is this computer ready to make thumbnails? Checks everything SETUP.md sets up and says what is missing, in plain words.

  uv run config/check.py          # Photoshop, Python packages, the cut-out tool, fonts, the settings file
  uv run config/check.py --full   # also opens Chrome the way the screen renderer does, and runs the cut-out tool once
                                  # (the first run downloads its models, about 2 GB)

Any Python 3 runs it (`python3 config/check.py` before uv is installed). Changes nothing, the model download aside.
macOS and Windows. Ends with READY, or how many lines say FIX; SETUP.md has the steps for each.
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAC, WIN = sys.platform == "darwin", os.name == "nt"
HOME = Path.home()
fixes = 0
sys.path.insert(0, str(ROOT / "engine"))
import where  # noqa: E402


def line(state, what, note=""):
    global fixes
    fixes += state == "FIX"
    print(f"  {state:5} {what:22} {note}")


def run(cmd, timeout=120, **kw):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=ROOT, **kw)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def first(patterns):
    hits = sorted(h for p in patterns for h in glob.glob(p) if "Beta" not in h)
    return hits[-1] if hits else None


if not (MAC or WIN):
    sys.exit("Photoshop runs on macOS and Windows only, so this thumbnail system does too.")
print(f"Thumbnail setup check ({'Mac' if MAC else 'Windows'})\n")

# --- where the folder is
p = str(ROOT)
synced = re.search(r"CloudStorage|Mobile Documents|Dropbox|OneDrive|Google Drive|My Drive", p)
line("FIX" if synced else "ok", "This folder", p + (
    "  is inside a synced folder (Drive, iCloud, Dropbox, OneDrive): move it to your own disk" if synced else ""))

# --- programs
for name, mac, win in (("git", "brew install git", "winget install Git.Git"), ("uv", "brew install uv", "winget install astral-sh.uv")):
    w = shutil.which(name)
    line("ok" if w else "FIX", name, w or f"not found. Install: {mac if MAC else win}")
photoshop = first(["/Applications/Adobe Photoshop*/Adobe Photoshop*.app"] if MAC else
                  [os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Adobe", "Adobe Photoshop*", "Photoshop.exe")])
line("ok" if photoshop else "FIX", "Photoshop", photoshop or "not found: install it from Adobe Creative Cloud")
chrome = first(["/Applications/Google Chrome.app", str(HOME / "Applications/Google Chrome.app")] if MAC else
               [os.path.join(os.environ.get(v, ""), "Google", "Chrome", "Application", "chrome.exe")
                for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA") if os.environ.get(v)])
line("ok" if chrome else "FIX", "Google Chrome", chrome or "not found: coded screens render in it. Install it from google.com/chrome")

# --- Python packages (.venv)
py = ROOT / (".venv/Scripts/python.exe" if WIN else ".venv/bin/python")
mods = "numpy, cv2, PIL, playwright, rembg"
if not py.exists():
    line("FIX", "Python packages", "no .venv yet: see SETUP.md, Python packages")
else:
    code, out = run([str(py), "-c", f"import {mods}"])
    line("ok" if code == 0 else "FIX", "Python packages", ".venv" if code == 0 else
         f"missing ({out.splitlines()[-1] if out else '?'}): uv pip install --python .venv -r requirements.txt")

# --- the cut-out tool (person matte, held objects, face and eyes)
models = Path(os.path.expanduser(os.environ.get("REMBG_HOME", "~/.rembg"))) / "models"   # where rembg keeps them
have = [m for m in ("birefnet-portrait", "birefnet-general") if list((models / m).glob("*.onnx"))]
line("ok" if len(have) == 2 else "--", "Cut-out models", "downloaded" if len(have) == 2 else
     "not downloaded yet (about 2 GB): the --full check or the first cut-out gets them")

# --- fonts the scripts ask for
need = ["Inter-Black.ttf", "Inter-Bold.ttf", "Inter-ExtraBold.ttf", "Inter-Medium.ttf", "HomemadeApple-Regular.ttf"]
gone = []
for f in need:
    try:
        where.font(f)
    except FileNotFoundError:
        gone.append(f)
line("FIX" if gone else "ok", "Fonts", "missing " + ", ".join(gone) + ": SETUP.md, Fonts" if gone else "Inter, Homemade Apple")

# --- this computer's folders (config/paths.local.json)
if not (ROOT / "config/paths.local.json").exists():
    line("FIX", "Settings file", "config/paths.local.json missing: SETUP.md, Folders")
else:
    for d, what, key in ((where.PHOTOS, "Photo library", "photos"), (where.VIDEOS, "Video folders", "videos")):
        ok = bool(d) and os.path.isdir(d)
        line("ok" if ok else "FIX", what, d if ok else f"{key} = {d!r} is not a folder on this computer")

# --- Photoshop, live (read-only: asks its version, opens nothing)
if WIN:
    _, out = run(["tasklist", "/FI", "IMAGENAME eq Photoshop.exe", "/NH"])
    up = "Photoshop.exe" in out
else:
    _, out = run(["ps", "-axo", "comm="])
    up = bool(re.search(r"/Adobe Photoshop [^/]+\.app/Contents/MacOS/", out))
if not up:
    line("--", "Photoshop live", "not tested: Photoshop is closed. Open it and run this again")
else:
    with tempfile.TemporaryDirectory() as td:
        probe = os.path.join(td, "probe.jsx")
        open(probe, "w", encoding="utf-8").write('$.evalFile(ROOT + "/engine/ps_lib.jsx");\n"Photoshop " + app.version;\n')
        code, out = run([str(py) if py.exists() else sys.executable, "engine/ps.py", probe], timeout=180)
    ok = code == 0 and "Photoshop " in out
    line("ok" if ok else "FIX", "Photoshop live", f"scripts run ({out.strip().splitlines()[-1]})" if ok else
         "Photoshop is open but did not run the test script: " + (out[-200:] or "no answer"))

if "--full" in sys.argv:
    if py.exists():
        code, out = run([str(py), "-c", "from playwright.sync_api import sync_playwright\n"
                         "with sync_playwright() as p:\n b = p.chromium.launch(channel='chrome'); b.close(); print('ok')"])
        line("ok" if code == 0 and out.endswith("ok") else "FIX", "Chrome for screens", "opens" if code == 0 else out[-300:])
        with tempfile.TemporaryDirectory() as td:
            img = str(ROOT / "config/test-photo.jpg")   # a real frame of Artem, in every copy
            code, out = run([str(py), "engine/cutout.py", img, td], timeout=3600)
            made = all(os.path.exists(os.path.join(td, f)) for f in ("person.png", "inst_all.png", "faces.json"))
            line("ok" if made else "FIX", "Cut-out run", "person.png, inst_all.png, faces.json" if made else out[-300:])

print("\nREADY: this computer can make thumbnails." if fixes == 0 else
      f"\n{fixes} thing{'s' if fixes > 1 else ''} to fix (the FIX lines). SETUP.md has the steps.")
sys.exit(1 if fixes else 0)
