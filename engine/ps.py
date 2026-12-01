"""Run a JSX script inside Photoshop and print what it returns. macOS and Windows.

  python3 engine/ps.py path/to/script.jsx          (Windows: .venv\\Scripts\\python.exe engine\\ps.py ...)

Before the script it defines ROOT (this folder), PHOTOS (the photo library), VIDEOS (the folder with a folder per
video, usually in Drive) and WORK (jobs/ here, where thumbnails are made), so a script never names a computer's own
paths: $.evalFile(ROOT + "/engine/ps_lib.jsx").
Which Photoshop: PS_APP if set (Mac: the app's name, "Adobe Photoshop 2027"; Windows: a COM name such as
"Photoshop.Application.190"), else the one that is running, else the newest installed. On a Mac, naming a version that
is not running starts it. Scripts time out after 15 minutes.
"""
import glob, json, os, re, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from where import REPO, PHOTOS, VIDEOS, WORK  # noqa: E402

TIMEOUT = 900


def mac_app():
    if os.environ.get("PS_APP"):
        return os.environ["PS_APP"]
    ps = subprocess.run(["ps", "-axo", "comm="], capture_output=True, text=True).stdout
    running = sorted(a for a in re.findall(r"/(Adobe Photoshop [^/]+)\.app/Contents/MacOS/", ps) if "Beta" not in a)
    if running:
        return running[-1]
    installed = sorted(Path(p).stem for p in glob.glob("/Applications/Adobe Photoshop*/Adobe Photoshop*.app") if "Beta" not in p)
    if not installed:
        sys.exit("no Adobe Photoshop in /Applications (set PS_APP to its name)")
    return installed[-1]


def main(script):
    if not os.path.isfile(script):
        sys.exit(f"no such script: {script}")
    pre = "var ROOT = %s, PHOTOS = %s, VIDEOS = %s, WORK = %s;\n" % tuple(json.dumps(v) for v in (REPO, PHOTOS, VIDEOS, WORK))
    js = pre + open(script, encoding="utf-8").read()
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "script.jsx")
        open(src, "w", encoding="utf-8").write(js)
        if sys.platform == "darwin":
            cmd = ["osascript", "-e", f'set js to read POSIX file "{src}" as «class utf8»',
                   "-e", f"with timeout of {TIMEOUT} seconds", "-e", f'tell application "{mac_app()}" to do javascript js',
                   "-e", "end timeout"]
        elif os.name == "nt":
            ps1 = os.path.join(td, "run.ps1")
            open(ps1, "w", encoding="utf-8-sig").write(
                "$ErrorActionPreference = 'Stop'\n"
                "[Console]::OutputEncoding = [Text.Encoding]::UTF8\n"
                "$app = New-Object -ComObject $args[1]\n"
                "$js = [IO.File]::ReadAllText($args[0], [Text.Encoding]::UTF8)\n"
                "Write-Output $app.DoJavaScript($js)\n")
            cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, src,
                   os.environ.get("PS_APP", "Photoshop.Application")]
        else:
            sys.exit("Photoshop runs on macOS and Windows only")
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=TIMEOUT + 30)
        except subprocess.TimeoutExpired:
            sys.exit(f"Photoshop did not answer within {TIMEOUT // 60} minutes")
    out, err = r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    sys.stdout.write(out)
    if r.returncode:
        sys.stderr.write(err)
        sys.exit(r.returncode)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
