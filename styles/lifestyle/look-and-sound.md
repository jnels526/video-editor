# Lifestyle & Creator: framing, transitions, color, sound and platforms

> Part of the Lifestyle & Creator Editorial mode (`styles/lifestyle/README.md`). Numbers live in `presets.json`.

## Punch-ins and reframing
- **Punch-ins emphasize**: an important statement, an unexpected observation, humor, an emotional shift, or the creator speaking straight to the viewer.
  Each one is listed in the edit plan with its reason.
- How many and how strong comes from `zoom_intensity` (for example, Light = at most 1 per minute at about 112%).
  Playful comedic zooms snap to about 130%. Reflective uses a slow 3-5% push over the whole line instead of a jump.
- **Return to wide** after a punch-in, at the next thought, so it doesn't become the new normal.
- **No constant zooming.** Never two punch-ins in a row on back-to-back cuts, and vary which moments get them.
- **Image quality**: if the source is 1080x1920, a 125% punch-in is already soft. Prefer 108-115%, or 4K sources for bigger zooms.
- **Vertical reframing** (horizontal source to 9:16): crop around the creator's face. Claude picks the crop center from stills
  for each shot and keeps the eyes about 30-38% from the top.
  *Limitation:* there's no automatic face tracking in this project yet. If the creator moves a lot inside one shot,
  Claude sets a new crop center per shot from stills (gentle reframing), or keeps a wider crop. Say so in the edit plan.
- Punch-ins and their focus point are drawn by the Remotion `CreatorEdit` composition (`zooms` list).

## Transitions
Preferred: clean cuts, subtle punch-ins, J-cuts and L-cuts (the sound of the next shot starts early, or the last one runs on),
gentle fades, natural match cuts, activity-based transitions, occasional freeze frames, minimal annotations,
tasteful split screens, picture-in-picture when useful.
Which ones are allowed depends on `transition_intensity` (`presets.json` → `control_map.transition_intensity.allowed`).

Avoid by default: dramatic documentary transitions, constant cinematic overlays, heavy motion graphics, glitch effects,
repeated whooshes, film burns, artificial suspense, constant animated illustrations, generic AI montages.
Effects respond to the footage. If nothing in the footage calls for an effect, use a cut.

## Color
Priorities: natural skin tones across every complexion, accurate exposure, balanced contrast, steady white balance between
shots, the real character of the place, and only a subtle look on top.

First correct, then style:
1. Match exposure and white balance between shots (small `eq` / `colorbalance` fixes, checked on stills).
2. Then apply one treatment from `presets.json` → `visual_treatments`:

| Treatment | Feel |
|---|---|
| Natural (`natural`) | Corrected only. The default for casual talking. |
| Warm editorial (`warm_editorial`) | A little warmth and contrast, magazine-like |
| Soft lifestyle (`soft_lifestyle`) | Lifted, gentle contrast, calm |
| Moody editorial (`moody_editorial`) | Deeper shadows, slightly muted |
| Clean commercial (`clean_commercial`) | Crisp and neutral, for products |
| Analog-inspired (`analog`) | Slightly faded with fine grain |
| Vibrant lifestyle (`vibrant_lifestyle`) | More color in muted tones, skin protected (uses `vibrance`, not saturation) |

**Never**: aggressive filters, skin lightening, skin smoothing, face slimming or any facial change.
QC: compare the skin tone on a still before and after the treatment. If it shifted noticeably, use a lighter treatment.

## Audio
The creator's voice comes first.
- **Cleanup**: `audio.voice_chain` (rumble filter and gentle compression) on the voice.
  Add `audio.light_denoise` only if the noise floor is louder than -50 dB (measure it in a pause with `astats`). Never stronger:
  heavy noise reduction makes speech sound robotic.
- **Keep the environment**: coffee being made, cooking, gardening, footsteps, clothes moving, product handling, outdoor sound,
  laughter. No noise gate. Keep room tone in the kept pauses so silence doesn't sound dead.
- **Natural transitions**: 2-4 frame audio crossfades at every join. Use J/L-cuts where a sound leads into the next shot.
- **Music** (only from `assets/`, see rights below):

| `music_intensity` | Name | Under the voice | Music-only stretches |
|---|---|---|---|
| 0 | None | no music | no music |
| 1 | Ambient | about -30 dB | about -18 LUFS |
| 2 | Subtle | about -25 dB | about -16 LUFS |
| 3-4 | Moderate | about -20 dB | about -14 LUFS |
| 5 | Music-driven | about -16 dB, ducked by sidechain | full level; cuts on the beat |

  Duck with `audio.duck` (sidechain on the voice). The voice must always be clearly understood.
- **Sound effects**: only from `assets/`, and only as many as `sfx_frequency` allows. Never the same whoosh twice in a row.
- **Loudness**: -14 LUFS integrated, true peak -1 dBTP (two-pass `loudnorm`), same as every other style.
- **Rights**: only use music and sounds the owner has the rights to use. A track from TikTok's or Instagram's in-app library
  isn't automatically licensed for YouTube or another platform. If a file in `assets/` has no note about where it came from, ask before using it.

## Platforms (9:16, 1080x1920)
TikTok, Instagram Reels and YouTube Shorts. Safe zones per platform are in `presets.json` → `platforms`.
- Keep the face, product and captions out of each app's button and text areas.
- The first frame must be clear on a phone: the creator's face or the product, well lit, not mid-blink.
- Typography never under 44px.
- Export: `presets.json` → `export` (H.264 High, CRF 18, AAC 320k, the source frame rate).
- Default placement is `all`: the most careful edge of each of the three apps combined, so one export works everywhere.
  Use `--platform reels|tiktok|shorts` when a video is only for one app.
  (Separate versions per platform from one edit are planned for a later phase.)
