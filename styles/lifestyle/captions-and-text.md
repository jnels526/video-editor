# Lifestyle & Creator: captions and on-screen text

> Part of the Lifestyle & Creator Editorial mode (`styles/lifestyle/README.md`).
> Exact sizes and colors are in `presets.json` (`caption_presets`, `brand`). The Remotion `CreatorEdit` composition draws them.

## Two separate layers
1. **Subtitles (accessibility)**: what was said, accurately, phrase by phrase. Always on unless the owner turns them off.
   Also exported as a plain `.srt` file next to the video, so the platform's own captions can be used instead.
2. **Text overlays (decorative)**: a question, a quote, an aside, a label. Rare and intentional. Never just a copy of the subtitles.

They never share a position: overlays go in the upper half (or wherever doesn't cover the face or product), subtitles in the lower third.

## Caption presets
**Not word-by-word by default.** Captions show a natural phrase (3-7 words), split where the person actually pauses
or a sentence ends, never in the middle of a name or a short phrase. All presets use sentence case, not all caps.

| Preset | Used by | Look | Animation | Emphasis |
|---|---|---|---|---|
| **Minimal** (`minimal`) | Reflective | 46px, medium weight, white, soft shadow, up to 7 words | 3-frame fade | none |
| **Editorial** (`editorial`) | Personal Brand | 50px semibold cream (#F2EBDD); the key word in serif italic in the brand accent | 4-frame fade | 1 word, in some captions only |
| **Conversational** (`conversational`) | Casual, Vlog | 48px semibold white, follows the speaking rhythm | cut on, cut off | rare, bold + accent color |
| **Playful** (`playful`) | Playful | 56px heavy white with a hard drop shadow | 4-frame pop | the punchline word slightly bigger in yellow (#FFD84D) |
| **UGC** (`ugc`) | Organic UGC | 50px bold black on a white rounded box, readable over products | 3-frame fade | product name or benefit word in the accent |

Rules for every preset:
- **Accurate**: built from the re-transcribed edit (`tools/transcribe.py` on the assembled video). Fix misheard names by hand and say so.
- **Natural phrases**: `tools/creator_captions.py` splits on pauses of 0.3s or more, sentence ends and commas, within the preset's word and character limits.
- **Readable on a phone**: never smaller than 44px at 1080 wide; enough contrast (shadow or box).
- **Safe position**: inside the platform's safe zone (`presets.json` → `platforms`). Default height is about 70-74% from the top.
  **Move them** (with `--y`) when they'd cover the face, the product or the activity being shown. Check stills to decide.
- **Selective emphasis**: at most the number of emphasized words the `caption_intensity` level allows (usually 0-1 per caption,
  and only in some captions). Emphasize the word that carries the meaning, not a random word. Never highlight every word.
- **Adjustable**: the owner can ask to move captions, resize them, change the preset or color, or turn them off.

## Text overlays
Use one only when it **adds** something. Good reasons:
a central question, a memorable quote, a humorous aside, extra context, a clarification, a product name, a location,
a time marker, a key takeaway, a factual source, or a visual callback.

- **Never** write a joke, opinion or claim on the creator's behalf. An aside must come from what they said, or be approved in the edit plan.
- How many: limited by `text_overlay_frequency` (for example, Light = at most 1 per minute).
- Kinds the `CreatorEdit` composition draws: `label` (small spaced caps, location and time), `question` (a headline-style question),
  `quote` (serif italic between quote marks), `aside` (small, slightly rotated note, playful only), `source` (small caps credit under a screenshot), `takeaway` (one bold line on a soft card).
- Each overlay stays 1.5-4s, enters with a 4-frame fade or a cut, and sits clear of the face.
- Every overlay is listed in the edit plan with its exact text and time before rendering.

## Emojis and stickers
None by default. Playful Commentary may use one small emoji in an aside if the owner likes it. No sticker packs, no meme templates.
