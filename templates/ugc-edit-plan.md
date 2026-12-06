# UGC edit plan: <video title>

> UGC mode (`styles/ugc/`). Saved as `_work/<clip>/edit-plan.md` next to `cutlist.json`.
> **Nothing is rendered until the owner replies "approved".** Every line can be changed or rejected.
> Times are real media timestamps from `transcript.json` or ffprobe, never estimated. "Edit time" = time in the finished video.

## Choices
- **Niche:** <tech / beauty / fitness / ...> (playbook used: `niches.md` → <niche>, or "closest: <niche>")
- **Audio type:** <voiceover / music / talking-head / mix>. For a mix, which parts are which:
- **Music:** none (added in TikTok/Instagram), or the track Jas named: <file in assets/music/, section used>
- **Caption look:** UGC bold, accent <color>, at <height>% from the top (or "off: music only")
- **Look:** <treatment>
- **Length:** <raw> → <about N s>

## The story
- **Character / tension / payoff:**
- **Hook (0:00-0:02):** visual: <what's on screen> · text: "<exact words>" · audio: "<first sentence>" (source time)
- **Ending / soft CTA:**

## Clean-up (automatic, always on)
- Noise floor measured: <N dB> → chain: <clean_chain / clean_chain_heavy / rnnoise>
- Pauses: <N> trimmed (over 0.25s → about 0.12s); dead air at start/end removed
- Fillers removed: <N> (um/uh) + soft fillers cut: <list with times>
- Other unprofessional bits removed: <coughs, retakes, chatter... with times, or "none found">

## Judgment cuts
| # | Remove from → to | What's said / shown | Reason | Confidence |
|---|---|---|---|---|

## Rearrangements
<"None." or the one hook move, with why the meaning doesn't change>

## Shots and punch-ins
| Edit time | Source time | Shot | Punch-in | Note |
|---|---|---|---|---|

## On-screen text
| Edit time | Exact text | Kind (hook / title / step / label / number / CTA) | Where it came from |
|---|---|---|---|

## Sound effects
| Edit time | Sound (file) | Level | Why |
|---|---|---|---|

## Claims to check
| At | Claim | Why it needs checking |
|---|---|---|

## Limitations
- What couldn't be checked (for example "transcribed with the base model: check product names in the captions")

---
Reply **"approved"**, or tell me what to change (for example "no sound at 0:12", "change the hook text to ...").
