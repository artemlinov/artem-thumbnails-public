# Artem Thumbnails

A Photoshop thumbnail system for YouTube videos, built by Artem (editor of the Everygen YouTube channel) with Claude
Code. Claude drives Photoshop with scripts and makes the pieces that go into the file: the cut-out of the person, masks,
arrows, tiles, coded screens for a laptop. The result is a layered 1920x1080 Photoshop file that a person finishes by
hand. Nothing here renders a whole thumbnail in code.

## What you need
- A Mac or a Windows PC with Adobe Photoshop and Google Chrome
- [Claude Code](https://claude.com/claude-code). On Windows, install [Git for Windows](https://git-scm.com/download/win)
  first: Claude Code needs it.
- A folder of photos of you (frames from your camera, 3840x2160 works best)
- For the AI photo pass on light-background thumbnails: the Everygen connector in Claude

## Set it up
1. **Get your own copy.** Invited to Artem's repo? Clone it, so you can pull his updates later. Otherwise click
   **Use this template** (or **Code → Download ZIP**) at the top of this page. Put it on your computer's own disk, not in
   Google Drive, iCloud, Dropbox or OneDrive.
2. **Open the folder in Claude Code and type "set this up".** Claude follows [SETUP.md](SETUP.md): it installs the
   tools and fonts, and asks where your photos and your video folders are. About 15 minutes.
3. **Ask for a thumbnail.** Open Photoshop, tell Claude the video and the idea. `CLAUDE.md` tells Claude how to work.

## What's inside
| Folder | What |
|---|---|
| `CLAUDE.md` | What Claude reads first: the working rules, how a thumbnail is put together, the light-theme method, and the Photoshop scripting traps found along the way. |
| `engine/` | The shared tools. `ps.py` runs a script inside Photoshop (Mac or Windows), `ps_lib.jsx` is the helper library every script loads, and the Python tools make masks, cut-outs, arrows, coded screens and side-by-side sheets at YouTube sizes; `share.py` puts finished files into the video's folder. |
| `engine/templates/`, `engine/screens/` | Starter scripts for a new thumbnail, and our coded video-editor timeline for laptop screens and backgrounds. |
| `jobs/` | Made during setup, never uploaded: each video's thumbnails while they are made. Finished files go to the video's own folder. |
| `brand/` | The Claude logo used on the thumbnails. |
| `config/` | This computer's folders (`paths.local.json`, made during setup) and the setup check. |

The rules are one person's taste. Change them to yours: Claude follows whatever they say.
