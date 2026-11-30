# Mode: Lifestyle & Creator Editorial

> A separate **editing mode**, not a theme on top of the history style. It has its own rules for what to cut,
> what to keep, what goes on screen, captions, sound and color. Nothing in `styles/history.md` applies here,
> and nothing here changes the history style.
>
> Written on 2026-11-30 from Jas's "Lifestyle & Creator Editorial Mode" brief.
> Jas's v1 feedback on the loneliness video (keep natural pauses, connecting phrases and personality lines; leave
> 0.15-0.30s extra at each cut edge) is built into the defaults below.

## Files in this mode
| File | What it holds |
|---|---|
| `README.md` (this file) | The idea, how to pick the mode and substyle, the visual priority order, cutting rules, the non-negotiable rules |
| `substyles.md` | The six substyles (Casual Conversation, Personal Brand Editorial, Lifestyle Vlog, Organic UGC, Reflective Storytelling, Playful Commentary) and the five editing intensities |
| `captions-and-text.md` | The five caption presets and when to use text overlays |
| `look-and-sound.md` | Punch-ins and reframing, transitions, color treatments, audio, platform safe zones and export settings |
| `presets.json` | The same settings as numbers. `tools/plan_cuts.py` and the Remotion `CreatorEdit` composition read this file, so the substyle and intensity change the actual cuts and the rendered video |

Also read `templates/edit-plan.md` and `styles/storytelling.md`
(where storytelling.md asks for word-by-word captions, this mode wins: see `captions-and-text.md`).

## The idea
The creator is the subject. The viewer should feel they're **spending time with an interesting person**, not watching
a documentary or a presentation. The edit makes the creator's presence stronger. It never replaces them with
supporting pictures. Authenticity, personality, emotional connection, a good-looking frame and natural storytelling
come first.

## Choosing the mode (the "mode selector")
There is no app window with buttons. The mode is chosen in words, in this order:
1. **The owner names it**: `/rough-cut lifestyle`, `/rough-cut lifestyle playful`, "edit this as a casual conversation",
   or `/rough-cut history` for the documentary mode.
2. **The folder**: a clip in `raw-footage/lifestyle/` uses this mode. `raw-footage/history/` (and gym, travel, brand) use those styles as before.
3. **Auto Detect**: `/rough-cut auto` (or "you pick"). If nothing is named and the clip isn't in a style folder, Claude asks, with "auto" as one of the choices. Claude follows "Auto Detect" below
   and **says which mode and substyle it picked, and why**, before cutting. The owner can override any choice.

The three modes:
| Mode | Uses |
|---|---|
| History & Documentary | `styles/history.md` (and the other existing styles: gym, travel, brand), exactly as before |
| Lifestyle & Creator Editorial | this folder |
| Auto Detect | Claude picks one of the two, then a substyle |

## Choosing the substyle and the intensity
Within this mode, pick **one substyle** (what kind of video it is) and **one intensity** (how heavy the edit is).
They're independent: a reflective story can get a light edit and a product demo can get a high-energy edit.

- Substyles: `casual`, `brand`, `vlog`, `ugc`, `reflective`, `playful`, or `auto` (see `substyles.md`)
- Intensities: `raw`, `light`, `balanced`, `high-energy`, `cinematic` (see `substyles.md`). If none is named, use the substyle's default.

Command examples: `/rough-cut lifestyle reflective light`, `/rough-cut lifestyle ugc high-energy`, `/rough-cut auto`.

### Adjustable controls
The brief asks for sliders. **This project has no app window, so there are no sliders.** The same controls exist as
numbers from 0 to 5 in `presets.json`, and the owner adjusts them in plain words. Claude passes them to
`tools/plan_cuts.py` with `--set control=value`. A setting the owner wants every time goes in this file's Do / Don't
section for now (saved creator profiles come in a later phase).

| Control | Say something like | 0 means | 5 means |
|---|---|---|---|
| `cut_frequency` | "cut tighter" / "cut less" | keep almost everything | trim every hesitation |
| `pause_preservation` | "keep my pauses" | trim pauses short | keep pauses up to 2s |
| `creator_visibility` | "keep me on screen more" | B-roll heavy | creator on screen almost all the time |
| `broll_frequency` | "less B-roll" | none | B-roll whenever it truly helps |
| `caption_intensity` | "quieter captions" | no decorative emphasis | frequent key-word emphasis |
| `text_overlay_frequency` | "more text on screen" | none | an overlay roughly every 10s |
| `zoom_intensity` | "fewer zooms" | none | frequent, stronger punch-ins |
| `transition_intensity` | "simpler transitions" | hard cuts only | fades, match cuts and split screens allowed |
| `music_intensity` | "no music" / "more music" | none | music-driven |
| `sfx_frequency` | "no sound effects" | none | a few per minute |
| `target_duration` | "make it about 60s" | (seconds, not 0-5) | |
| `visual_treatment` | "warmer look" | one of the color treatments in `look-and-sound.md` | |

Order of precedence: intensity preset, then substyle adjustments, then what the owner says for this video.

## Auto Detect
Run `python tools/plan_cuts.py signals "_work/<clip>/transcript.json"`. It reports speech rate, pauses, questions,
laughter and word cues, plus a rough score for each substyle **from the words only**.
Then look at stills (one every 2s, plus the first 3s) to judge what the words can't show:
- Is the creator visible? Talking straight to the camera?
- Is there an everyday activity on screen (cooking, walking, getting ready)?
- Is a product central and visible?
- Is there personal B-roll, or only one long take?

Also weigh emotional tone, speaking pace, narrative structure, the target platform and the Do / Don't rules below.
Recommend a **primary** substyle and an optional **secondary** one, with one line of evidence each.
**Say plainly what couldn't be checked.** For example: "No stills were looked at, so I don't know whether you're on
camera", or "The transcript has no laughter markers, so humor was judged from the words only."
Never claim to have analyzed footage, audio or faces that weren't actually looked at.

Choose History & Documentary instead when the video mostly explains past events with archival material,
or the owner calls it a history video.

## Reading raw footage (what to look for)
Lifestyle footage isn't a script to illustrate. Look for:
strong natural hooks, interesting statements, memorable expressions, emotional changes, natural humor,
personal anecdotes, meaningful pauses, facial reactions, body-language changes, relevant activities, repeated
statements, unnecessary tangents, moments that could stand alone as their own video, and natural conclusions.

- **Tangent or connection?** A tangent is cut when it pulls away from the central idea and doesn't come back.
  An unexpected connection that lands back on the point, or shows who the creator is, stays.
- **Several good ideas in one long recording?** Say so and suggest separate videos instead of forcing one edit.
  (A full clip-extraction workflow is planned for a later phase. For now, list the candidate ideas with their timestamps in the edit plan.)
- **Timestamps** come only from `transcript.json` (word timings) or ffprobe/ffmpeg. Never estimate or invent them.
  Facial reactions and body language are judged from stills at real timestamps; say which ones were checked.

## Creator-first visual priority
Use the highest item on this list that does the job:
1. Original footage of the creator
2. Other footage the creator recorded
3. Natural environment and activity footage
4. Simple text overlays
5. Screenshots or source material (an article, a post)
6. External stock footage
7. Generated images

- For talking-to-camera videos, the creator stays on screen for most of the runtime (`creator_visibility`),
  unless the owner asks for a faceless or B-roll-heavy edit.
- **Don't** add B-roll just because a noun, place, event or idea is mentioned. Add a cutaway only when it:
  clarifies something hard to follow, demonstrates an activity or product, establishes a setting, gives needed
  context, smooths a transition, adds to the humor, or deepens the emotion. Write which reason applies in the edit plan.
- Never generate images just to fill space.

## Cutting (pacing follows the conversation)
Cuts follow how the person talks, not a timer. There is **no** "cut every 1-3 seconds" rule in this mode.

**Remove:** needless repetition, false starts that add no personality, excessive dead air, technical interruptions
(phone buzz, "is this recording?"), irrelevant distractions, and tangents that weaken the central idea.

**Keep:** meaningful pauses, laughter, natural reactions, moments of reflection, comedic timing, changes in tone,
authentic expressions, and the connecting phrases between thoughts ("so anyway", "and that's the thing").
Don't strip every filler word or breath. Let the creator stay on screen without a cut when it's engaging.

**Edges:** leave 0.15-0.30s of room at every cut edge (`edge_handle_s`, default 0.2s) so words and breaths
aren't clipped. Never cut mid-word.

**Order:** keep statements in their original order. A move is allowed only for the opening hook (a line from later,
shown first, then the video continues in order), and only if it doesn't change what the creator meant. Every move is
listed in the edit plan under "Rearrangements" for approval.

`tools/plan_cuts.py plan` applies the pause, filler and edge rules automatically from the chosen settings.
Retakes, tangents and the hook are judgment calls: the script flags possible retakes, and Claude decides and explains.

## Review before rendering
Every lifestyle edit gets a full edit plan (`templates/edit-plan.md`) before anything is rendered: mode, substyle,
central idea, hook, source segments, cuts, rearrangements, B-roll, captions, overlays, audio, length, claims to
fact-check, and limitations. The owner can approve, change or reject any line. Factual errors get flagged for
correction, never hidden with clever cutting.

## Non-negotiable rules
Never:
- make the video look like a history documentary (no archival-style B-roll every 3 seconds, no all-caps indigo word captions by default)
- replace the creator with stock footage they didn't ask for
- make up statements, opinions, jokes or captions the creator didn't say or approve
- change what the creator meant by cutting or reordering
- invent personal experiences, product claims, demonstrations or testimonials
- invent timestamps, or claim to have analyzed footage, faces or audio that weren't looked at
- over-edit natural humor or emotional reactions
- assume more effects make a better video
- trade factual accuracy for engagement
- treat every pause as a mistake

## Do / Don't
*The owner's corrections for this mode, saved as rules. Never deleted, only added to or refined.*

**Do**
- Keep natural pauses, connecting phrases and personality lines (from the loneliness video v1 feedback, 2026-11-30)
- Leave 0.15-0.30s at each cut edge (same source)

**Don't**
-
