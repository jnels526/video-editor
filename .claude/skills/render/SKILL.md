---
name: render
description: Apply the approved cut list, then add captions, graphics and music following the chosen style in styles/ (History & Documentary mode) or styles/lifestyle/ (Lifestyle & Creator Editorial mode), run quality checks and export a 9:16 video to exports/. Use after /rough-cut has been approved.
argument-hint: "[optional: clip name]"
---

# Render with style

## 0. Check
Find `_work/<clip>/cutlist.json`. If it's missing or not `"approved": true`, **stop** and suggest `/rough-cut`.
If `cutlist.json` says `"mode": "lifestyle"`, **skip to "Lifestyle & Creator mode" below**; if it says `"mode": "ugc"`, **skip to "UGC mode" at the end**. Steps 1-6 are for the History & Documentary styles.
Read the style named in `cutlist.json` (`styles/<style>.md`) in full, and tell the owner which style you're using. If `style` is missing, pick one as in CLAUDE.md rule 6.
If the style file is still empty, ask whether to use simple defaults (white captions, no music) or run `/learn-style <style>` first.

## 1. Assemble the cuts (FFmpeg)
- Cut each KEEP segment from the original into `_work/<clip>/`, re-encoding for frame accuracy (no stream copy).
- Join the segments with **2-4 frame audio crossfades** (`acrossfade`) so there are no pops. Hard cuts on the picture are fine unless the style file says otherwise.
- Reframe to **9:16, 1080x1920**: crop the center (or follow the subject if the style file says to). Never stretch the picture.
- Re-transcribe the assembled video (`tools/transcribe.py`) so caption timing matches the new edit.

## 2. Style (Remotion and/or HyperFrames)
Follow the style file exactly:
- **Captions**: word-timed from the new transcript, using the font, size, position, words per line and highlight style from the style file. If the style uses no spoken captions (music-only), use its text-overlay rules instead.
  Keep them inside the safe zone: away from the top 250px, the bottom 400px and the right 150px, where the app's buttons sit.
- **Zooms, punch-ins, graphics, titles, transitions**: use Remotion for captions and layouts that change with the transcript,
  and HyperFrames for one-off animated graphics and title cards.
- **Music**: only from `assets/`. Duck it under the voice (sidechain compression or about -18 to -22 dB under speech).
  If `assets/` has no music, ask the owner instead of adding any.
- **Hook**: make the first 3 seconds match the hook rules in the style file, and stack a visual and a text hook as `styles/storytelling.md` describes.
- **Music-driven styles**: put the cuts on the beat of the chosen track where the style says so.

## 3. Final mix
Mix to **-14 LUFS integrated, true peak no higher than -1 dBTP** (`loudnorm`, two passes).
Export H.264 at high quality, AAC 320k, 30fps (or the source frame rate).

## 4. Quality check before showing the owner
- **Caption sync**: compare a sample of caption timings with the transcript. Off by more than 2 frames fails.
- **Safe zones**: grab stills (`_work/<clip>/qc/`) at the hook, 25%, 50%, 75% and the end, and check that nothing sits under the app buttons.
- **Audio pops/clicks**: listen at every join (check for sudden jumps in level) and check the final loudness reading.
- **Flash frames**: no 1-2 frame leftovers at the cut points.
- Fix any failures before moving on.

## 5. Export and show
Save to `exports/<clip name> - v<N>.mp4` (never overwrite an earlier version).
Show the owner the 5 QC stills, the final cut list, the length, the loudness and the file location.
Ask: **"Watch it and tell me what to change, in your own words."**
Turn each piece of feedback into a general rule in the "Do / Don't" section of that style file, re-render as v<N+1>, and repeat.

## 6. Clean up
When the owner is happy, offer to delete `_work/<clip>/` to free space (the transcript can be kept if they like).
Save to GitHub (text files only). Suggest `/save-workflow` if this is one of the first few edits.

---

# Lifestyle & Creator mode
For a `cutlist.json` with `"mode": "lifestyle"`. Read `styles/lifestyle/` and `_work/<clip>/edit-plan.md` first.
Render exactly what was approved: no extra B-roll, zooms, overlays or effects that aren't in the plan.
Settings come from `cutlist.json` → `settings` and `styles/lifestyle/presets.json`.

## R1. Assemble (FFmpeg)
- Cut each KEEP segment from the original, re-encoding for frame accuracy. Keep the source frame rate (don't convert 30 to 24).
- Join with 2-4 frame audio crossfades. Use J/L-cuts where the plan says so (offset the audio 4-12 frames from the picture cut).
- Reframe to 1080x1920: crop around the creator's face, using the crop centers chosen from stills. Never stretch.
- Insert approved B-roll and keep its natural sound underneath unless the plan says otherwise.
- Re-transcribe the assembled video (`tools/transcribe.py`) so caption timing matches.

## R2. Look (FFmpeg)
- Match exposure and white balance between shots if needed (small `eq` / `colorbalance` fixes).
- Apply the approved treatment: `presets.json` → `visual_treatments.<name>` (empty for Natural).
- Compare skin tone on one still before and after. If it shifted noticeably, go lighter. Never smooth or lighten skin.

## R3. Sound (FFmpeg)
- Voice: `audio.voice_chain`. Measure the noise floor in a pause (`astats`); add `audio.light_denoise` only if it's above -50 dB.
- Keep ambient and activity sound and room tone. No noise gate.
- Music (only an approved file from `assets/`): at `settings.music_db_under_voice` under the voice, ducked with `audio.duck`.
  Music-only stretches at the level in `look-and-sound.md`. No music if the plan says none.
- Sound effects: only the approved ones, from `assets/`.
- Mix to -14 LUFS, true peak -1 dBTP (two-pass `loudnorm`). Save as `_work/<clip>/final_audio.wav`.

## R4. Captions, punch-ins and overlays (Remotion `CreatorEdit`)
1. Copy the graded, assembled video into `remotion/public/` (it's ignored by Git).
2. Put the approved punch-ins and overlays into `cutlist.json` as `"zooms"` and `"overlays"` lists in **source** time
   (`src_start`, `src_end`, plus `scale`/`focusX`/`focusY`/`kind`, or `kind`/`text`), then build the props:
   ```
   python tools/creator_captions.py "_work/<clip>/assembled/transcript.json" --video "<clip>.mp4" --cutlist "_work/<clip>/cutlist.json" --emphasize "<approved words>" --xfade <crossfade seconds>
   ```
   It splits captions into natural phrases in the substyle's preset, applies emphasis within the caption-intensity limits,
   keeps captions above the app buttons, maps zooms/overlays to the edit's timeline, warns if there are more than the
   intensity allows, and writes `creator_props.json` plus an accessibility `captions.srt`.
   Use `--y 0.62` (or similar) if captions would cover the face, a product or an activity; `--no-captions` if the owner turned them off.
3. Render: `cd remotion` then `npx remotion render CreatorEdit "../_work/<clip>/captioned.mp4" --props="../_work/<clip>/creator_props.json"`.
4. Mux the final audio back in: `ffmpeg -i captioned.mp4 -i final_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest ...`.
Freeze frames (Playful): make them in FFmpeg during R1 (`tpad=stop_mode=clone` on that shot) and list them in the plan.

## R5. Quality check
Everything in step 4 of the history flow (caption sync, safe zones, pops, flash frames), plus:
- Stills at the hook, 25%, 50%, 75% and the end, and at every punch-in: the face, product and activity are never covered.
- The punch-ins don't look soft (if they do, lower the scale).
- Kept pauses, laughter and reactions are still there; nothing sounds clipped at an edge.
- Skin tones look natural.

## R6. Export and show
Export with `presets.json` → `export` settings to `exports/<clip name> - v<N>.mp4`, and copy `captions.srt` next to it.
Show the stills, length, loudness, file location, and **anything from the plan that couldn't be done**.
Ask: **"Watch it and tell me what to change, in your own words."** Save each note as a rule in the Do / Don't section of
`styles/lifestyle/README.md`. Clean up as in step 6.

---

# UGC mode
For a `cutlist.json` with `"mode": "ugc"`. Read `styles/ugc/` and `_work/<clip>/edit-plan.md` first.
Render exactly what was approved. Settings come from `styles/ugc/presets.json`. Keep every temp file in `_work/<clip>/`.

## G1. Clean the voice (FFmpeg), before cutting
- Measure the noise floor in a pause (`astats`). Apply `audio.clean_chain`, or `audio.clean_chain_heavy` if the floor is above
  `use_heavy_when_noise_floor_above_db`. Listen to (or measure) a before/after on one sentence: if the voice sounds thin or watery, go lighter.
- Voiceover laid over footage: clean the mixed track. Separate voiceover file: clean it alone, then lay it over the picture.

## G2. Assemble (FFmpeg)
- Cut each KEEP segment from the original (re-encode for frame accuracy, source frame rate), using the cleaned audio.
- Join with 2-3 frame audio crossfades. Reframe to 1080x1920 (scale 4K down; never stretch).
- Insert approved B-roll or screen shots; apply the approved punch-ins.
- Re-transcribe the assembled video so captions line up.

## G3. Sound
- Music only if the owner named a song: put the approved section from `assets/music/` under the voice at
  `audio.music_db_under_voice`, ducked with `audio.duck`, up to `music_only_lufs` in parts with no speech; fade in/out 0.5-1s.
- Sound effects: `python tools/ugc_sfx.py "_work/<clip>/final_audio.wav" "_work/<clip>/sfx_cues.json"` (edit times). Fix any warnings.
- Mix to -14 LUFS, true peak -1 dBTP (two-pass `loudnorm`).

## G4. Captions and text (Remotion `CreatorEdit`)
Same as R4 above, but `creator_captions.py` picks the bold `ugc_bold` captions and the niche's accent color by itself
(from `cutlist.json`). Use `--emphasize` for product names and numbers, `--no-captions` for music-only videos.

## G5. Check and export
Everything in R5, plus: no pause longer than about 0.3s anywhere, no audible um/uh, no noise bursts at the joins,
sound effects never cover a key word, text never covers the product or hands.
Export to `exports/<clip> - v<N>.mp4` with the `.srt`. Show stills, length, loudness, and what couldn't be done.
Save each piece of feedback as a rule in the Do / Don't of `styles/ugc/README.md`.
