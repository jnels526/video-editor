# Mode: UGC

> A separate **editing mode**, next to History & Documentary and Lifestyle & Creator Editorial.
> Written on 2026-12-06 from Jas's request: "a UGC style edit option, with sound effects, on-screen wording and captions
> where appropriate, modeled after the niche of the video. I'll give the niche and say if it's voiceover only, music,
> talking head, or a mix. Always remove unwanted background noise, pauses, filler words and anything that makes the
> video sound unprofessional."

## Files in this mode
| File | What it holds |
|---|---|
| `README.md` (this file) | What UGC mode is, the two things to name per video, the clean-up rules, the editing rules, Do / Don't |
| `audio-types.md` | How the edit changes for **voiceover**, **music**, **talking head** and **mix** |
| `niches.md` | How each niche shapes the hook, text, captions, sound effects and pacing (beauty, fitness, food, travel, tech, ...) |
| `sound-effects.md` | Which sound effects to use, where they come from, how loud, and how often |
| `presets.json` | The same rules as numbers: clean-up audio chain, pause and filler rules, caption look, SFX levels |

Also read `templates/ugc-edit-plan.md` (the plan shown before rendering) and `styles/storytelling.md` (hooks, loops, payoff).
If the niche has its own style file (`styles/gym.md` for fitness, `styles/travel.md` for travel), read it too and borrow
its look, text placement and pacing; the clean-up rules in this file still win.

## What "UGC" means here
UGC (user-generated content) looks like a real person filmed it on their phone and is sharing something they use,
did or know. It's fast, clear and polished in sound, but never looks like a TV ad.
Compared with Lifestyle & Creator mode, UGC mode is **tighter and cleaner**: every pause, filler and stumble is cut,
and it adds sound effects, on-screen wording and captions to hold attention.

## Two things to name for every video
Jas names both when asking for an edit, for example: *"UGC, skincare, talking head"* or `/rough-cut ugc fitness mix`.

1. **Niche**: what the video is about (skincare, fitness, food, travel, tech, home, fashion, ...). It decides the hook,
   the on-screen wording, the caption look, the kind of sound effects and the pacing. See `niches.md`.
   A niche that isn't listed there: use the closest one, say which, and add the new niche to `niches.md` after the edit.
2. **Audio type**: one of
   - `voiceover`: Jas's recorded voice over footage, no face talking to camera
   - `music`: no speech; the music is added later in TikTok or Instagram
   - `talking-head`: Jas talking to the camera
   - `mix`: any combination (say which parts are which, or Claude works it out from the footage and says so)

   See `audio-types.md` for what changes.

If either is missing, **ask before cutting** (one short question listing the options). Never guess silently.

## Always: make it sound professional
These run on **every** UGC edit, whatever the niche or audio type. They are not optional and no control turns them off.

**Remove**
- **Background noise**: hum, hiss, fan, air conditioning, traffic rumble, room echo where it can be reduced.
  Measure the noise floor first (`astats` on a pause); apply the `presets.json` → `audio.clean_chain` to all speech.
  If noise is still audible after clean-up, say so in the plan instead of hiding it.
- **Pauses**: every gap between words longer than **0.25s** is shortened to about **0.12s**, so speech flows without
  sounding chopped. Dead air at the start and end is cut: the video starts on the first word or the first action.
- **Filler words**: um, uh, er, ah, hmm, always. "Like", "you know", "I mean", "so", "basically", "actually", "literally",
  "kind of", "sort of" are cut whenever they add nothing to the sentence (they're kept only when they carry meaning,
  e.g. "it looks *like* glass").
- **Stumbles, false starts and retakes**: keep the **best** take of each line (clearest and most confident), not the latest.
- **Unprofessional moments**: coughs, sniffs, throat clears, lip smacks and mouth clicks, loud breaths, "wait, let me
  start again", "is this recording?", phone buzzes and notifications, people talking in the background, off-topic
  asides, swearing (unless Jas keeps it on purpose), and the reach-for-the-phone at the start and end.
- **Visual mistakes**: blurry or shaky starts, out-of-focus moments, the camera being set up or stopped, flash frames.

**Never**
- Cut mid-word, or so tight that consonants or breaths are clipped (leave 0.08-0.12s at each edge).
- Make the voice sound robotic or underwater. If noise reduction starts to damage the voice, use less of it and say so.
- Change what Jas said, invent a claim, result, price, review or testimonial, or reorder lines so the meaning changes.
  The only move allowed is pulling one strong line to the front as the hook; it's listed for approval.
- Add music. Jas adds songs in TikTok or Instagram when posting. Renders have no music unless Jas asks for it.

## The edit
### Hook (first 1-2 seconds)
Stack three hooks, as `styles/storytelling.md` describes, adapted to the niche (`niches.md`):
- **Visual**: the result, the product in hand, the action, or Jas's face mid-sentence, in frame 1.
- **Text**: one short line on screen from 0:00 (5-9 words), taken from what Jas says or approved in the plan.
- **Audio**: the strongest first sentence (talking head or voiceover), or a sound effect on the first action (music-only).

### Pacing
- Cut every 1.5-3s on average (a new shot, a punch-in or a text change), faster for high-energy niches, see `niches.md`.
- Jump cuts on a talking head are fine; alternate them with 110-120% punch-ins so the frame doesn't jump sideways.
- Typical length: 15-45 seconds. Longer only if the content truly needs it.

### Captions (when appropriate)
- **On** for talking head, voiceover and the spoken parts of a mix: phrase captions (2-5 words), in the niche's caption
  look (`niches.md`, default: bold white with a dark outline, the key word in the niche's accent color). Exact numbers in `presets.json`.
- **Off** for music-only parts (there are no words to caption). The on-screen wording carries the story instead.
- Built from the re-transcribed edit, so timing matches; names and product names are checked by hand.
- Kept in the safe zone (away from the app buttons) and never over the face, the product or the hands doing the action.
- An `.srt` file is exported next to the video too.

### On-screen wording (when appropriate)
Separate from captions. Short, punchy, and only when it adds something:
- the **hook line**, a **title** ("3 things I wish I knew"), **step or list numbers** ("Step 2", "#3"), a **product name**,
  a **key result or number**, a **before / after** label, a **tip** in a few words, or a **soft call to action** at the end ("save this").
- Wording comes from what Jas said or showed, or is approved in the plan. Never a claim she didn't make.
- At most one text element on screen at a time besides captions. 1.5-4s each, except the hook line in music-only videos, which can stay.
- Sits in the upper half (or wherever it doesn't cover the face, product or action), never on top of the captions.

### Sound effects (when appropriate)
Used to mark a moment, not to decorate every cut. See `sound-effects.md` for the list, levels and limits.
Typical uses: a whoosh on a transition or text entrance, a pop or click when a label or step number appears, a
ding or sparkle on a result or reveal, a camera shutter on a before/after, a record scratch or boing for a funny moment.
Default limit: **2-6 per 30 seconds**, never the same sound twice in a row, always under the voice.

### Look
- 9:16, 1080x1920, source frame rate, crop around Jas or the product; never stretch.
- Clean and bright, true colors (`presets.json` → `look`). Product and skin colors stay accurate. No skin smoothing.

## Choosing UGC mode
1. Jas names it: "UGC", "UGC edit", `/rough-cut ugc <niche> <audio type>`.
2. The folder: a clip in `raw-footage/UGC/` (or `raw-footage/ugc/`) uses this mode. The niche and audio type still need to be named.
3. Lifestyle mode's `ugc` substyle ("Organic UGC") is a gentler, keep-the-pauses version. Use it only when Jas says
   `lifestyle ugc`. Plain "UGC" always means this mode.

## Review before rendering
Every UGC edit gets a plan (`templates/ugc-edit-plan.md`) before anything is rendered: niche, audio type, hook,
cuts (with the clean-up cuts summarized, the judgment cuts listed one by one), captions, every text line with its time,
every sound effect with its time, and the clean-up audio settings with the measured noise floor.
**Nothing is rendered until Jas replies "approved".**

## Do / Don't
*Jas's corrections for UGC mode, saved as rules after each edit. Never deleted, only added to or refined.*

**Do**
- Remove background noise, pauses, filler words and anything unprofessional on every edit (2026-12-06, Jas's original request)
- Render without music unless Jas names a song for that video; Jas usually adds songs in TikTok or Instagram (project rule)
- Blur personal info that shows on screen (account name, email, recent files) before rendering (video 1, 2026-12-06)

**Don't**
-
