---
name: rough-cut
description: Transcribe the newest clip in raw-footage with word-level timestamps and propose a cut list (filler words, retakes, false starts, long pauses), in History & Documentary mode (the existing styles) or Lifestyle & Creator Editorial mode. Always stops and waits for approval. Use when the owner drops in new footage or asks for a first cut.
argument-hint: "[style or 'lifestyle [substyle] [intensity]' or 'auto'] [optional: file name]"
---

# Rough cut with an approval gate

## 1. Pick the clip
$ARGUMENTS may hold a style name (`gym`, `travel`, `history` or any file in `styles/`) and/or a file name.
Use the file if given, otherwise the newest video in `raw-footage/` (including its subfolders). Tell the owner which file you're using.

**Pick the mode first** (see CLAUDE.md rule 6):
- `lifestyle` in $ARGUMENTS, a clip in `raw-footage/lifestyle/`, or the owner describing a creator-led video
  (casual talk, vlog, product, reflection, comedy): **Lifestyle & Creator Editorial**. Skip to "Lifestyle & Creator mode" below.
- `auto`: transcribe (step 2), then follow "Auto Detect" in `styles/lifestyle/README.md` to choose between the two modes.
  Say which one you picked and why, and what you couldn't check.
- Nothing named and the clip isn't in a style folder: ask, as before, and include "lifestyle" and "auto" in the list.
- Otherwise: **History & Documentary** (the existing styles), exactly as below.

**Pick the style** (History & Documentary mode, see CLAUDE.md rule 6): the style named in $ARGUMENTS, otherwise the clip's subfolder
(`raw-footage/gym/` means `styles/gym.md`), otherwise ask. Say: "Using the **<style>** style."
Read `styles/<style>.md` and `styles/storytelling.md` before choosing cuts.
At the top of the cut list, write the story in 3 lines (character, tension, payoff), and say which moment you'll open on as the hook.
**Never change the original.** Everything goes in `_work/<clip name>/`.

## 2. Transcribe
`python tools/transcribe.py "raw-footage/<file>"` (small model). Read `transcript.json`.
Also get the frame rate and length: `ffprobe -v error -show_entries stream=r_frame_rate,width,height:format=duration "<file>"`.

## 3. Find what to cut
- **Filler words**: um, uh, er and similar ("strong" fillers). Cut "like", "so" and "you know" only when they add nothing.
- **Retakes**: when the same idea is said twice or more, **keep the best take, not the latest**.
  "Best" means fewest stumbles, clearest wording and most energy. Explain why you chose it.
- **False starts**: sentences that are abandoned and restarted.
- **Pauses over 0.4s**: shorten them to about 0.15s. Don't remove them completely, or the speech sounds robotic.
- Dead air at the start and end: the video starts on the first word of the hook.
- Follow the pacing rules in `styles/<style>.md`.
- **Little or no speech** (a gym set, travel footage): the transcript can't drive the cuts. Instead, pick the strongest moments
  (the hardest rep, the best view, clear movement) using stills every 0.5s and scene detection, and trim dead time between them.
  Match the shot lengths in the style file, and mark these cuts "visual" in the Reason column.

## 4. Cutting rules
- Never cut mid-word. Cut points sit in the gap between words, ideally at a breath or sentence end.
- Leave about 0.05s of handle before a word starts and after it ends, so consonants aren't clipped.
- Snap every cut point to the nearest frame.

## 5. Show the cut list and STOP
Save `_work/<clip>/cutlist.json` (`"style": "<style>"` plus a list of segments to KEEP: `in`, `out` in seconds) and show the owner a table:

| # | Remove from → to | What's said | Reason | Confidence |
|---|---|---|---|---|

Then show:
- Length before → after
- A readable "after" script (the transcript with cuts applied)
- Anything you weren't sure about, marked **low confidence**

End with: **"Reply 'approved' or tell me what to change (e.g. 'keep #4', 'cut the part about X')."**
**Do not render anything until the owner approves.** Update the cut list for each change and show it again.
When approved, mark `"approved": true` in `cutlist.json` and say: "Run /render when you're ready."

---

# Lifestyle & Creator mode
Used instead of steps 3-5 above when the mode is Lifestyle & Creator Editorial. Steps 1-2 (pick the clip, transcribe) are the same.
The history rules above (cut every pause over 0.4s, strip fillers, 3-second shots) **do not apply** here.

## L1. Read the mode
Read all of `styles/lifestyle/` (README, substyles, captions-and-text, look-and-sound) and `styles/storytelling.md`.
Pick the substyle and intensity from $ARGUMENTS (e.g. `lifestyle playful high-energy`). If no substyle was named, run
`python tools/plan_cuts.py signals "_work/<clip>/transcript.json"` and look at stills (one every 2s with
`ffmpeg -i "<file>" -vf fps=0.5 "_work/<clip>/stills/s_%03d.jpg"`, plus the first 3s), then recommend a primary
and optional secondary substyle with evidence. State what you could not check. The owner can override.

## L2. Watch for what matters
Using the transcript and the stills, note: natural hooks, strong statements, humor, anecdotes, emotional shifts,
reactions, meaningful pauses, activities, repeats, tangents, and a natural ending. If the recording holds several
separate good ideas, say so and list them with their times instead of forcing them into one edit.

## L3. Run the cut planner
```
python tools/plan_cuts.py plan "_work/<clip>/transcript.json" --substyle <s> --intensity <i> --media "raw-footage/<file>"
```
It applies the pause, filler and edge rules (0.15-0.30s room at each edge) from the chosen settings, checks that
"pauses" are really silent (laughter and activity sound are kept), flags possible retakes, and writes `cutlist.json`.
Then add your judgment calls and run it again:
- `--remove <from>-<to>:"reason"` for a retake (keep the **best** take), a false start with no personality, a technical
  interruption, or a tangent that weakens the central idea. Snap ranges to word times from the transcript.
- `--range <from>-<to>` to use only one part of a long recording.
- `--set <control>=<0-5>` for anything the owner asked for ("keep my pauses" = `pause_preservation=5`), and `--set target_duration=60`.
Never reorder. The only allowed move is pulling a hook line to the front; list it under Rearrangements for approval.

## L4. Show the edit plan and STOP
Fill in `templates/edit-plan.md` as `_work/<clip>/edit-plan.md`: choices, central idea, hook, segments, cuts,
rearrangements, B-roll (each with its reason), punch-ins (within `settings.max_punch_ins_per_min`), captions,
overlays (exact text, only from what was said), audio, length, claims to fact-check, and limitations.
Show it in plain English, in a short form, and end with:
**"Reply 'approved' or tell me what to change."**
Update and re-show for each change. When approved, set `"approved": true` in `cutlist.json` and say: "Run /render when you're ready."
