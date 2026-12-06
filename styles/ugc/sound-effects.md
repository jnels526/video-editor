# UGC: sound effects

> Part of UGC mode (`styles/ugc/README.md`). Sound effects mark a moment. They don't decorate every cut.

## Where they come from
- Sound effects live in `assets/sfx/<family>/` on the My Passport drive (not in GitHub, like all media).
- Use only sounds Jas has the right to use. Good free sources with licenses that allow use in social videos:
  Pixabay Sound Effects, Mixkit, and the YouTube Audio Library. Keep a `assets/sfx/SOURCES.txt` line per file
  (file name, site, license) so their origin is never in doubt.
- If a needed family is missing from `assets/sfx/`, Claude says which and suggests 2-3 sounds to download, or
  makes a simple one with FFmpeg (a sine "ding", a filtered-noise "whoosh" or a short click) and labels it "generated" in the plan.
  Generated sounds are fine for clicks, pops and whooshes; real recordings are better for anything else.

## Families
| Family (folder) | Sounds | Typical use |
|---|---|---|
| `whoosh` | whoosh, swoosh, swipe | transitions, text sliding in, fast punch-ins |
| `pop` | pop, bubble, soft click | a label, step number or list item appearing |
| `ding` | ding, chime, bell | a result, a correct answer, the payoff |
| `sparkle` | sparkle, shimmer | a clean, glowing or "perfect" result |
| `tech` | UI click, digital blip, keyboard tap, notification ping, glitch | tech niche: buttons, screens, features, reveals |
| `impact` | hit, thud, bass drop | a heavy rep, a bold claim, the hook |
| `riser` | riser, build-up | 0.5-1.5s before a reveal |
| `camera` | shutter | before/after, a still frame, a pose |
| `funny` | record scratch, boing, cartoon pop | a mistake or a joke Jas made (never added to make something funny that wasn't) |
| `cash` | cash register, coins | a price or money result |

## Rules
- How many: **2-6 per 30 seconds** by default (`presets.json` → `sfx`). The first 3 seconds may have up to 2 (hook).
- Never the same file twice in a row, never on every cut, never during an important sentence's key word.
- Placement: on the exact frame of the action or the text entrance (a whoosh starts 2-4 frames before the cut it leads into).
- Level: **-18 to -24 dB under the voice** so the voice always stays clear; in music-only parts, about -6 dB under the music.
  Short and crisp: trim silence from the start of each file so it lands on the frame.
- Every sound effect is listed in the edit plan with its time, file and reason before rendering.

## How they're added
`tools/ugc_sfx.py` mixes a list of cues into the finished voice/music track in one FFmpeg pass:
```
python tools/ugc_sfx.py "_work/<clip>/final_audio.wav" "_work/<clip>/sfx_cues.json" --out "_work/<clip>/final_audio_sfx.wav"
```
`sfx_cues.json` holds `[{"at": 1.20, "file": "assets/sfx/tech/click_01.wav", "db": -20, "why": "step 1 label"}]`,
with `at` in **edit time** (seconds in the finished video). Add `--dry-run` to print the FFmpeg command without running it.
