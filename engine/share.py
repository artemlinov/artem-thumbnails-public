"""Put finished files from jobs/ (WORK) into the video's Thumbnails folder (usually in Drive).

  python engine/share.py <file or folder in jobs/> ...      e.g. "jobs/17 Steal This Editing Style/Exports/Claude/Concept 2"
  python engine/share.py --archive "jobs/<NN Title>"         end of a video: all of it across, checked, then off this computer
                                                             (--keep: check without removing)

jobs/<NN Title>/<rest> lands at <VIDEOS>/<NN Title>/Thumbnails/<rest>, each file in ONE step: copied into a staging
folder on the same disk as the video's folder but outside any synced folder, then moved in whole. Never save into Drive
while a thumbnail is being made: Drive cancels the upload of a file that is written again while it uploads, or that is
still being written, and leaves it stuck with an empty cloud copy ("Can't download"; 869 such files on 2026-12-01, 46 of
them video 17's thumbnail previews). Files with the same contents are never written again.
"""
import filecmp, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from where import VIDEOS, WORK  # noqa: E402

SYNCED = r"CloudStorage|Mobile Documents|Dropbox|OneDrive|Google Drive|My Drive"


def staging(dst_dir):
    """A folder on the same disk as dst_dir and outside any synced folder: jobs/.sharing when the video's folder is on
    this disk, else a hidden folder at the top of its disk. None if neither can be made."""
    dev = os.stat(dst_dir).st_dev
    top = os.path.realpath(dst_dir)
    while os.path.dirname(top) != top and os.stat(os.path.dirname(top)).st_dev == dev:
        top = os.path.dirname(top)
    for c in (os.path.join(WORK, ".sharing"), os.path.join(top, ".eg-share-tmp")):
        if re.search(SYNCED, c):
            continue
        try:
            os.makedirs(c, exist_ok=True)
            if os.stat(c).st_dev == dev:
                return c
        except OSError:
            pass
    return None


def target(f):
    video, _, rest = os.path.relpath(f, WORK).replace("\\", "/").partition("/")
    return os.path.join(VIDEOS, video, "Thumbnails", rest), f"{video}/{rest}"


def files_in(a):
    src = os.path.abspath(a)
    if os.path.relpath(src, WORK).replace("\\", "/").startswith("..") or os.path.realpath(src) == os.path.realpath(WORK):
        sys.exit(f"not inside a video's folder in jobs/ ({WORK}): {a}")
    if not os.path.exists(src):
        sys.exit(f"no such file or folder: {a}")
    return [os.path.join(r, f) for r, _, fs in os.walk(src) for f in fs if not f.startswith(".")] if os.path.isdir(src) else [src]


def same(f, dst):
    return os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(f) and filecmp.cmp(f, dst, shallow=False)


def share(paths):
    if not VIDEOS:
        sys.exit("set videos in config/paths.local.json (SETUP.md, Folders)")
    done, stages = set(), set()
    for f in [f for a in paths for f in files_in(a)]:
        dst, name = target(f)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if same(f, dst):
            done.add(os.path.dirname(dst)); continue
        tmp = staging(os.path.dirname(dst))
        if tmp:
            stages.add(tmp); t = os.path.join(tmp, os.path.basename(f)); shutil.copy2(f, t); os.replace(t, dst)   # appears whole
        else:
            print("no staging folder on that disk: one plain copy"); shutil.copy2(f, dst)
        print("shared", name); done.add(os.path.dirname(dst))
    for t in stages:
        try:
            os.rmdir(t)
        except OSError:
            pass
    for d in sorted(done):
        print("in the video's folder:", d)


def archive(job, keep):
    share([job])
    files = files_in(job)
    bad = [f for f in files if not same(f, target(f)[0])]
    if bad:
        sys.exit(f"{len(bad)} files did not arrive whole, e.g. {bad[0]}: the job stays here")
    print(f"all {len(files)} files are in the video's Thumbnails folder")
    if not keep:
        shutil.rmtree(os.path.abspath(job)); print(f"removed {job} from this computer")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if "--archive" in a:
        rest = [x for x in a if not x.startswith("--")]
        if len(rest) != 1:
            sys.exit('usage: share.py --archive "jobs/<NN Title>" [--keep]')
        archive(rest[0], "--keep" in a)
    else:
        share(a)
