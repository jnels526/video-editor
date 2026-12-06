# Styles

Each file here is one editing style. Claude picks one for every edit.

| File | Used for |
|---|---|
| `history.md` | History storytelling: talking to camera with archival photos and maps |
| `gym.md` | Gym: women doing hard things, plus tips to succeed |
| `travel.md` | Travel and faceless videos |
| `brand.md` | Faceless personal brand: your voice, no face, an editorial magazine look (mini-docs, visual essays, visual diaries) |
| `storytelling.md` | Storytelling rules used for **every** video (hooks, tension, payoff) |
| `_template.md` | Blank starting point for a new style |
| `ugc/` | **A separate editing mode**, UGC: sound effects, on-screen text and captions, styled to the niche you name (tech, beauty, fitness...) and the audio type (voiceover, music, talking head, mix). Always removes background noise, pauses and filler words. Start with `ugc/README.md` |
| `lifestyle/` | **A separate editing mode**, Lifestyle & Creator Editorial: you on camera, casual talk, vlogs, products, reflections, comedy. Six substyles and five editing intensities. Start with `lifestyle/README.md` |

## Three editing modes
- **History & Documentary**: the single-file styles above (history, gym, travel, brand).
- **Lifestyle & Creator Editorial**: everything in `lifestyle/`. Say "lifestyle" (or "casual", "vlog", "playful"...) or put the clip in `raw-footage/lifestyle/`.
- **UGC**: everything in `ugc/`. Say "UGC" plus the niche and audio type, e.g. "UGC, tech, voiceover", or put the clip in `raw-footage/UGC/`.
- Say "auto" and Claude picks the mode and substyle, tells you why, and you can overrule it.

## How Claude picks the style
1. If you name it ("edit this as **gym**", `/rough-cut gym`), Claude uses that one.
2. Otherwise, if the clip is in a style's subfolder (`raw-footage/gym/`, `raw-footage/travel/`, `raw-footage/history/`, `raw-footage/brand/`), Claude uses that style.
3. Otherwise Claude asks you which one to use.

Reference videos for each style live in `references/<style>/`. (The history references are the `reference1-10.mp4` files directly in `references/`.)

## Adding a new style
Type `/learn-style <new name> <3-5 links>`, for example `/learn-style cooking https://...`.
Claude copies `_template.md` to `styles/cooking.md`, saves the references in `references/cooking/` and fills in the file.
