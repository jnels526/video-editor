# Lifestyle & Creator: substyles and editing intensities

> Part of the Lifestyle & Creator Editorial mode (`styles/lifestyle/README.md`).
> The numbers here match `presets.json`. If you change one, change both.
> Controls run from 0 (none) to 5 (a lot). "+1" means one step above the intensity preset's value.
> Each substyle also sets its own `creator_visibility`, `broll_frequency` and `music_intensity` (see `presets.json`).

## Substyles (what kind of video it is)

### A. Casual Conversation (`casual`)
Spontaneous commentary, rambling, opinions, talking while doing everyday things.
**Should feel like** a FaceTime call with an interesting friend.
- Pacing: natural conversation. Keep expressive pauses (`pause_preservation` +1).
- Framing: the creator on screen almost all the time (`creator_visibility` 5). Selective punch-ins on a joke, an opinion or a look to camera, about 1 every 20-30s.
- Transitions: hard cuts only. No fades between thoughts.
- Captions: **Conversational** preset, phrase by phrase, small and low-key.
- Text overlays: an occasional humorous aside, only from something the creator said or approved. 0-2 per minute.
- B-roll: rare. Only when the activity they're doing needs showing.
- Audio: voice first. No music or ambient level (`music_intensity` 0-1). Keep room tone and activity sounds.
- Look: Natural.
- Default intensity: **Light Editorial**.

### B. Personal Brand Editorial (`brand`)
Thoughtful commentary, professional insights, educational opinions, personality-led storytelling.
**Should feel like** intelligent, contemporary and personable, never a corporate presentation.
- Pacing: moderate. Trim hesitations but keep the thinking pauses that land a point.
- Framing: intentional. Change framing (wide → medium → close) on each new point of the argument instead of cutting away.
- Captions: **Editorial** preset, with selective emphasis on the one key word per phrase in the brand accent color.
- Text overlays: tasteful kickers and one key takeaway or pull quote. Use the brand colors and fonts in `presets.json` ("brand"; it starts from the palette in `styles/brand.md`).
- Motion graphics: simple cut-in or 4-frame fade cards. No bouncing.
- B-roll and screenshots: only when they add meaning (a source, a chart, a demonstration).
- Audio: Subtle music under the voice, only from `assets/`.
- Look: Warm Editorial.
- Default intensity: **Balanced Creator**.

### C. Lifestyle Vlog (`vlog`)
Daily activities, routines, travel, hobbies, experiences, video diaries.
**Should feel like** a curated glimpse into someone's life.
- Structure: a sense of progression (morning → afternoon → evening, arrival → exploring → leaving).
- Shots: open a new place with an establishing shot (2-3s), then environmental details and activity B-roll. Natural movement; don't stabilize everything flat.
- Sound: keep ambient sound (footsteps, coffee machine, street). Music-driven sequences are fine between talking parts; put those cuts on the beat.
- Transitions: smooth and understated: hard cuts, match cuts and activity-based transitions (a door closing, a hand passing the lens). Occasional 6-10 frame fades for a time jump.
- Labels: occasional time or place label ("7:42 AM", "LISBON"), small and quiet.
- Captions: **Conversational** preset when the creator speaks; none during music-only stretches.
- `broll_frequency` 4, `creator_visibility` 2, `music_intensity` 3 (Moderate).
- Look: Soft Lifestyle or Natural.
- Default intensity: **Cinematic Lifestyle**.

### D. Organic UGC (`ugc`)
Product experiences, demonstrations, reviews, lifestyle integrations.
**Should feel like** a real person sharing a thing they use, not a TV commercial.
- Open on a strong visual: the product in hand or the result, in frame 1.
- Shots: product close-ups, texture and detail, natural hands-on use, a clear demonstration sequence in real order.
- Voice: conversational voiceover or talking to camera.
- Captions: **UGC** preset: clean and readable, with an optional short benefit label taken from what the creator actually said.
- Pacing: can be faster (`cut_frequency` +1).
- **Never** invent product claims, results, demonstrations or testimonials. Only show and say what's in the footage or the creator's notes. Flag any health, price or performance claim for review in the edit plan.
- Look: Clean Commercial or Natural. Product colors must stay accurate.
- Default intensity: **Balanced Creator**.

### E. Reflective Storytelling (`reflective`)
Personal reflections, philosophical observations, emotional experiences, meaningful stories.
**Should feel like** intimate, thoughtful and genuine.
- Pacing: spacious (`pause_preservation` +2, `cut_frequency` -1). Hold on the face through emotional lines; don't cut away from a feeling.
- Emphasis: a slow 3-5% push-in, instead of a cut, on the one or two most meaningful statements.
- B-roll: personal footage only (their hands, their street, their notebook). No stock for feelings.
- Transitions: gentle: hard cuts or 8-12 frame fades between chapters.
- Music: restrained. Ambient or Subtle, and it can drop out completely under the key line.
- Captions: **Minimal** preset. At most one pull-quote overlay for the line that matters most.
- Look: Soft Lifestyle, Warm Editorial or Moody Editorial.
- Default intensity: **Light Editorial**.

### F. Playful Commentary (`playful`)
Humorous observations, frustrations, reactions, entertaining opinions.
**Should feel like** a funny friend with great timing, not a meme compilation.
- Comedic zooms on the punchline or reaction (snap in, about 125-140%). Not every line.
- Reaction holds: leave 0.5-1.0s on the face after a punchline before cutting.
- Timing: cut **just after** the beat lands, never on top of it. Keep the pause before a punchline.
- Freeze frames: occasionally, on a perfect expression (0.5-1.0s), at most 1-2 per video.
- Annotations: playful, small, taken from what was said ("me, apparently"). No sticker spam.
- Sound effects: minimal and intentional, 0-3 per minute. No repeated whooshes.
- Callbacks: when the creator refers back to an earlier moment, a quick cut to that moment is allowed (marked as a callback, not a rearrangement).
- Captions: **Playful** preset.
- Look: Vibrant Lifestyle or Natural.
- Default intensity: **High Energy**.

## Editing intensities (how heavy the edit is)
Intensity is independent of the substyle. The values below are the starting point; the substyle then adjusts them.

| Intensity | Feel | Pauses kept untouched up to | Long pauses trimmed to | Fillers ("um", "uh") | Zooms | Transitions | Text overlays | SFX |
|---|---|---|---|---|---|---|---|---|
| **Raw & Natural** (`raw`) | Minimal cuts and effects, maximum personality | 1.2s | 0.6s | all kept | 0-1 | hard cuts | 0 | 0 |
| **Light Editorial** (`light`) | Clean cuts, subtle emphasis, restrained captions, occasional B-roll | 0.8s | 0.45s | kept unless next to a hesitation pause | 1-2 | hard cuts, rare fade | 1 | 0 |
| **Balanced Creator** (`balanced`) | Moderate pacing, intentional variation, selective B-roll, editorial styling | 0.6s | 0.35s | removed | 2-3 | hard cuts, J/L cuts, fades | 2 | 1 |
| **High Energy** (`high-energy`) | Faster pacing, stronger hooks, more emphasis, playful effects | 0.4s | 0.25s | removed; soft fillers flagged | 3-4 | snap zooms, freeze frames | 3 | 2 |
| **Cinematic Lifestyle** (`cinematic`) | Atmospheric footage, sequencing, music, ambient sound | 0.8s | 0.45s | removed | 1-2 | fades, match cuts, music-driven montage | 1 | 0 |

In every intensity:
- cut edges keep 0.15-0.30s of room (`edge_handle_s`), and never fall mid-word
- laughter and reactions are kept
- soft fillers ("like", "you know", "so") are only flagged, never cut automatically, because they're often how the person talks
- no automatic "cut every few seconds" rule

## Quick picker
| If the video is mostly... | Substyle |
|---|---|
| Talking to camera while doing something, opinions, rambling | `casual` |
| A considered point of view, insight or lesson | `brand` |
| Showing a day, a place or an activity | `vlog` |
| About a product the creator uses | `ugc` |
| A personal story, feeling or realization | `reflective` |
| Jokes, frustrations, reactions | `playful` |
