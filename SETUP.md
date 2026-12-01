# Setup

For Claude: someone opened this folder in Claude Code and wants to make thumbnails with it. Get their computer to the
point where `uv run config/check.py` prints READY. Mac or Windows: Photoshop runs nowhere else.

## How to work
- Run the check first, fix what it lists, run it again. When it says READY, run it once with `--full` (opens Chrome
  the way the screen renderer does and runs the cut-out tool on a photo). Before uv is installed,
  `python3 config/check.py` (Windows: `python config\check.py`) does the same, if a Python is there.
- Do the installs yourself. Hand the person only what needs them: their password, installing Photoshop or Chrome,
  clicking Install on a dialog, restarting Photoshop or Claude Code.
- Ask about their folders; never guess them. Talk in plain words: most people setting this up are designers and
  editors, not developers. Say up front it takes about 15 minutes, mostly downloads.

## What each part needs

**This folder.** On the computer's own disk, never in Google Drive, iCloud, Dropbox or OneDrive: syncing breaks git. If it
is in one, move it and reopen Claude Code there.

**Programs:** git, uv, Photoshop, Google Chrome.
- Mac: `brew install git uv` (no Homebrew yet: the person installs it from brew.sh, it asks for their password).
- Windows: see Windows below.

**Python packages.** `uv venv --python 3.12 .venv`, then `uv pip install --python .venv -r requirements.txt`. Every
Python script runs with this Python, even where a doc writes `python3`: `.venv/bin/python` on a Mac,
`.venv\Scripts\python.exe` on Windows. That includes the Photoshop runner, `engine/ps.py`.

**Cut-out tool** (`engine/cutout.py`: the person's matte, the person with what they hold, and where the face and eyes
are). Its first run downloads its free models, about 2 GB: the `--full` check does that once.

**Fonts.** The scripts ask Photoshop for Inter (Black, Bold, ExtraBold, Medium) and Homemade Apple by name.
- Inter 3.19, the version Artem's files were made with:
  `https://github.com/rsms/inter/releases/download/v3.19/Inter-3.19.zip`, the four `.ttf` files in its
  `Inter Hinted for Windows/Desktop` folder (they work on a Mac too). Newer Inter has the same names with slightly
  different letters; the Google Fonts download names them differently.
- Homemade Apple: `https://github.com/google/fonts/raw/main/apache/homemadeapple/HomemadeApple-Regular.ttf`.
- Mac: copy the `.ttf` files into `~/Library/Fonts`. Windows: copy them into
  `%LOCALAPPDATA%\Microsoft\Windows\Fonts` and add each one's entry under
  `HKCU\Software\Microsoft\Windows NT\CurrentVersion\Fonts`, or have the person right-click each file > Install.
- Restart Photoshop after.

**Folders.** Everyone organises their files their own way, so walk the person through it: say what each folder is
for, ask where they want it (an existing folder, or a new one you make for them), and write their answers into
`config/paths.local.json` (copied from `config/paths.example.json`; it stays on this computer, never uploaded). Nothing
in this repo says where anyone's files live.
- Photos (`photos`): their photo library, the frames of them that thumbnails are built from, best at 3840x2160. If they
  have none yet, suggest a folder per setup (one shoot, one outfit, one room) with files named by expression; that is
  how the scripts and `CLAUDE.md` talk about frames.
- Videos (`videos`): the folder with a folder per video. Finished thumbnails go in that video's `Thumbnails` folder. A
  cloud-synced folder is fine: nothing is made there.
- Thumbnails are made in `jobs/<video>/` inside this folder (Photoshop files and previews, never uploaded), and
  `engine/share.py` puts finished ones into the video's `Thumbnails` folder, each file whole. Nothing to set.

Write paths with forward slashes on Windows too (`C:/Users/...`).

**Everygen connector** (only for the AI photo pass on light-background thumbnails; the other layouts don't need it).
In Claude: Customize > Connectors > Add Custom Connector, name it Everygen, and paste the connection link from
Everygen's site. The person does this; it carries their Everygen account.

**Photoshop.** Open it. The check's "Photoshop live" line then runs a script that only asks Photoshop its version.

## Windows
- First Git for Windows (`winget install Git.Git`; Claude Code needs it too). Then `winget install astral-sh.uv`, and
  Chrome if it is missing. Restart Claude Code.
- Scripts reach Photoshop through Windows' own scripting link, which Photoshop registers when it is installed. Run
  them with `engine\ps.py`; `ps.sh` is the Mac's.
- The coded laptop screens use the Mac's system font; on Windows they render in Segoe UI. Fine for a screen in a
  thumbnail; say so if the person compares them with Artem's.
- What has run on a Windows PC so far: nothing. The runner's Windows half was written for it; the cut-out tool and the
  rest were tested on a Mac. When one fails, fix it in the tool and tell the person what you changed, so it
  can go back into Artem's copy.

## Done
The check prints READY and "Photoshop live" is ok. Tell them, in a few lines:
- To make a thumbnail, open Photoshop and tell Claude the video and the idea; `CLAUDE.md` says how Claude works.
- The rules in `CLAUDE.md` are one person's taste. Claude follows whatever they say, so they can change them to theirs.
