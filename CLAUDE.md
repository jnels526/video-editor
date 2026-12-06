# AI Video Editor: rules for Claude

This folder is a video editing workspace. The owner is **not technical**. Explain things
in plain English, give one step at a time, and never assume they know Git or the terminal.

## Machine
- Windows laptop with **little free disk space**.
- This project folder lives on the external drive **"My Passport"**. Check its drive letter
  in File Explorer or with `Get-Volume`. **Don't hard-code a letter.** Use paths relative to this folder.
- Use PowerShell commands, not bash, unless Git Bash is clearly available.

## Folders
| Folder | Contents | In GitHub? |
|---|---|---|
| `raw-footage/` | Original clips from the owner (optionally in `gym/`, `travel/`, `history/`, `brand/`, `lifestyle/`, `UGC/` subfolders) | No |
| `references/<style>/` | Videos whose style the owner likes, one subfolder per style (downloaded with yt-dlp) | No |
| `styles/` | One style guide per kind of video: `history.md`, `gym.md`, `travel.md`, `brand.md`; plus the Lifestyle & Creator mode in `styles/lifestyle/` and UGC mode in `styles/ugc/` | Yes |
| `templates/` | The edit-plan templates (Lifestyle & Creator mode, UGC mode) | Yes |
| `assets/` | Music (`assets/music/`), sound effects (`assets/sfx/<family>/`), fonts, logos | No |
| `exports/` | Finished videos | No |
| `_work/` | Scratch space: transcripts, cut lists, test renders. Create it if it doesn't exist | No |
| `models/` | Whisper model files | No |
| `remotion/` | Remotion project code (graphics and captions) | Yes (code only) |
| `tools/` | Helper scripts | Yes |

## Hard rules
1. **Never modify, move, rename or delete anything in `raw-footage/`.** Read from it and write copies to `_work/`.
2. **Never add video, audio, images or fonts to Git.** `.gitignore` already blocks them. Never use `git add -f`.
3. **Approval gate:** always show the cut list and wait for the owner's "approved" before rendering.
4. **Transcribe before cutting.** Cuts on speech are based on word timestamps, never guessed from waveforms alone.
   Clips with little or no speech (gym sets, travel footage) are cut on movement and the music beat instead; say so in the cut list.
5. Never cut in the middle of a word. Cut on breaths, pauses or sentence ends.
6. **Pick the editing mode, then one style, for every edit**, and follow it for every creative choice.
   There are three independent modes. Never mix their rules:
   - **History & Documentary**: the styles in `styles/` (`history.md`, and also `gym.md`, `travel.md`, `brand.md`), as below.
   - **Lifestyle & Creator Editorial**: `styles/lifestyle/` (creator-led talking, vlogs, UGC, reflections, comedy). Used when the owner
     says `lifestyle` (or names a substyle like "casual" or "playful"), or the clip is in `raw-footage/lifestyle/`.
     It has its own substyles, intensities, cut planner (`tools/plan_cuts.py`) and renderer (Remotion `CreatorEdit`); see its README.
   - **UGC**: `styles/ugc/` (short, punchy creator content with sound effects, on-screen text and captions). Used when the owner
     says `UGC`, or the clip is in `raw-footage/UGC/`. Every UGC edit needs a **niche** (tech, beauty, fitness, ...) and an
     **audio type** (voiceover, music, talking-head, mix): ask for whichever is missing. UGC mode **always** removes background
     noise, pauses, filler words and anything unprofessional (see `styles/ugc/README.md`). "Lifestyle ugc" is the gentler
     Lifestyle substyle, not this mode.
   - **Auto Detect** (when the owner says `auto`): choose using "Auto Detect" in `styles/lifestyle/README.md`,
     and say which mode you chose, why, and what couldn't be checked.
   If nothing is named and the clip isn't in a style subfolder, ask as before, listing the styles plus "lifestyle" and "auto".
   Within History & Documentary mode, pick one style:
   Use the style the owner names. Otherwise use the subfolder the clip is in (`raw-footage/gym/` means `styles/gym.md`).
   Otherwise ask which style to use, listing the files in `styles/`. Always tell the owner which style you're using.
   If that style file is still empty, say so and suggest `/learn-style <style>`.
   Always also follow `styles/storytelling.md` (character, tension, payoff; peak-moment hooks; story loops).
7. **Save disk space:** after an export is approved, offer to delete that video's `_work/` files.
   Use the `small` Whisper model unless the owner asks for better accuracy.
8. When the owner gives feedback ("captions too big", "cuts feel rushed"), turn it into a
   general rule and add it to the "Do / Don't" section of the style file used for that video
   (`styles/lifestyle/README.md` for Lifestyle & Creator videos, `styles/ugc/README.md` for UGC videos).
9. Before saving to GitHub, run `git status` and confirm that no media files are staged.
10. **Lifestyle & Creator and UGC modes never invent anything**: no made-up statements, jokes, experiences, product claims or
    timestamps, no reordering that changes meaning, and never claim to have checked footage or audio you didn't look at.
11. **Music**: render without music unless the owner names a song for that video; the owner adds songs in TikTok or Instagram.
12. **Disk space on C:**: keep every temp file, download and cache on the My Passport drive (`_work/`), never on C:.

## Tools
- **FFmpeg**: cutting, joining, audio mixing, loudness (-14 LUFS), final export.
- **Whisper** (via `faster-whisper`): run `python tools/transcribe.py <file>` to get word-level timestamps.
- **Cut planner** (Lifestyle & Creator mode): `python tools/plan_cuts.py signals|plan ...`; captions and props: `python tools/creator_captions.py ...`.
  UGC mode: `python tools/plan_cuts.py plan ... --mode ugc --niche <niche> --audio-type <type>`; sound effects: `python tools/ugc_sfx.py`.
  Tests: `python -m unittest tools/test_plan_cuts.py tools/test_ugc.py`.
- **Remotion**: captions, titles and motion graphics written in code (`remotion/` folder).
- **HyperFrames**: HTML-based motion graphics, installed as a Claude Code plugin.
- **yt-dlp**: downloads reference videos into `references/<style>/`.

See `SETUP.md` for install details and test results.

## Shortcuts (skills)
| Type | What happens |
|---|---|
| `/setup-tools` | Install and test all 5 tools (run once per computer) |
| `/learn-style <style>` | Study reference videos and write `styles/<style>.md` |
| `/rough-cut [style]` | Transcribe the newest clip and propose a cut list (waits for approval) |
| `/rough-cut lifestyle [substyle] [intensity]` | Same, in Lifestyle & Creator mode, with a full edit plan. `/rough-cut auto` lets Claude pick the mode |
| `/rough-cut ugc <niche> <audio type>` | Same, in UGC mode, e.g. `/rough-cut ugc tech voiceover`, with a full UGC edit plan |
| `/render` | Apply approved cuts and style, run checks, export |
| `/save-workflow` | Save everything learned into the `my-reel-edit` skill |
| `/my-reel-edit` | (exists after `/save-workflow`) the whole edit in one go |

## Saving to GitHub
When the owner says "save to GitHub" (or at the end of a session), run:
`git add -A`, then check `git status` for media files, then `git commit -m "<short summary>"`
and `git push`. Explain what was saved in one sentence.
