"""
Builds the props file for the Remotion "CreatorEdit" composition (Lifestyle & Creator mode):
phrase-based captions in one of the caption presets, plus empty lists for punch-ins and text overlays
that Claude fills in from the approved edit plan. Also writes an accessibility .srt.

Usage (from the project folder), after the approved cuts are assembled and re-transcribed:

  python tools/creator_captions.py "_work/<clip>/assembled/transcript.json" --video "<clip>.mp4" \
         --cutlist "_work/<clip>/cutlist.json" [--preset conversational] [--emphasize "free,never"] \
         [--y 0.70] [--platform all] [--no-captions] [--out _work/<clip>/creator_props.json]

UGC mode: a cutlist.json with "mode": "ugc" uses the bold "ugc_bold" caption preset from styles/ugc/presets.json
and the accent color of its niche. --accent "#2F8CFF" (or a niche name such as tech) overrides the accent color.

--cutlist reads the substyle (for the default preset), caption intensity and limits from the plan, plus any
"zooms" and "overlays" listed there in source time (src_start/src_end), which are mapped to the edit's timeline.
The video file must be copied into remotion/public/ first (Remotion only reads files from there).
"""

import argparse
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PRESETS = PROJECT / "styles" / "lifestyle" / "presets.json"
UGC_PRESETS = PROJECT / "styles" / "ugc" / "presets.json"
STRONG_FILLERS = {"um", "uh", "uhm", "umm", "er", "erm", "ah", "hmm", "mm", "uhh", "mmm"}
PHRASE_GAP_S = 0.3
HOLD_S = 0.4


def norm(word):
    return re.sub(r"[^a-z0-9' ]", "", word.lower()).strip()


WEAK_ENDINGS = {"the", "a", "an", "to", "of", "and", "or", "but", "in", "on", "at", "for", "with", "my", "your",
                "this", "that", "i", "is", "was", "it's", "i'm", "so", "if", "as", "from", "by", "our", "their"}


def _split_long(phrase, max_words, max_chars):
    """Split one over-long phrase into balanced chunks, never ending a chunk on a weak word like 'the' or 'to'."""
    text_len = lambda ws: len(" ".join(x["word"].strip() for x in ws))
    if len(phrase) <= max_words and text_len(phrase) <= max_chars:
        return [phrase]
    n = max(-(-len(phrase) // max_words), -(-text_len(phrase) // max_chars), 2)
    size = -(-len(phrase) // n)
    best = None
    for k in sorted(range(1, len(phrase)), key=lambda k: abs(k - size)):
        if norm(phrase[k - 1]["word"]) not in WEAK_ENDINGS and k <= max_words and text_len(phrase[:k]) <= max_chars:
            best = k
            break
    if best is None:
        best = min(size, max_words)
    return [phrase[:best]] + _split_long(phrase[best:], max_words, max_chars)


def build_pages(words, preset):
    """Natural caption phrases: break on pauses, sentence ends and commas, then split long phrases evenly."""
    max_words = preset["max_words"]
    max_chars = preset["max_chars_per_line"] * preset["max_lines"]
    words = [w for w in words if norm(w["word"]) not in STRONG_FILLERS and w["word"].strip()]
    phrases, cur = [], []
    for wd in words:
        if cur:
            prev = cur[-1]
            if (wd["start"] - prev["end"] >= PHRASE_GAP_S or re.search(r"[.!?]$", prev["word"].strip())
                    or (prev["word"].strip().endswith(",") and len(cur) >= 2)):
                phrases.append(cur)
                cur = []
        cur.append(wd)
    if cur:
        phrases.append(cur)

    pages = []
    for ph in phrases:
        for chunk in _split_long(ph, max_words, max_chars):
            pages.append({"words": [{"text": x["word"].strip(), "start": x["start"], "end": x["end"]} for x in chunk]})

    for i, pg in enumerate(pages):
        pg["start"] = pg["words"][0]["start"]
        nxt = pages[i + 1]["words"][0]["start"] if i + 1 < len(pages) else None
        end = pg["words"][-1]["end"] + HOLD_S
        pg["end"] = round(min(end, nxt) if nxt is not None else end, 3)
        if pg["end"] <= pg["start"]:
            pg["end"] = round(pg["words"][-1]["end"], 3)
    return pages


def apply_emphasis(pages, targets, max_per_caption, max_share):
    """Mark chosen words as emphasized, within the caption-intensity limits. Returns how many were marked."""
    if not targets or max_per_caption <= 0 or max_share <= 0:
        return 0
    want = [norm(t) for t in targets if norm(t)]
    budget = max(1, int(len(pages) * max_share))
    used = 0
    for pg in pages:
        if used >= budget:
            break
        marked = 0
        for x in pg["words"]:
            if marked >= max_per_caption:
                break
            if norm(x["text"]) in want:
                x["emph"] = True
                marked += 1
        if marked:
            used += 1
    return used


def to_edit_time(src, segments, xfade=0.0):
    """Source time -> time in the assembled edit. None if that moment was cut out."""
    pos = 0.0
    for k, sg in enumerate(segments):
        if sg["in"] <= src <= sg["out"]:
            return round(pos + (src - sg["in"]) - k * xfade, 3)
        pos += sg["out"] - sg["in"]
    return None


def map_items(items, segments, xfade):
    """Zooms/overlays planned in source time (src_start/src_end) -> edit time (start/end). Returns (mapped, skipped).
    An item must sit inside one kept segment, unless it says "within_shot": false (e.g. a label that may run over a cut)."""
    mapped, skipped = [], []
    for it in items:
        if "src_start" not in it:
            mapped.append(it)
            continue
        a = to_edit_time(it["src_start"], segments, xfade)
        b = to_edit_time(it["src_end"], segments, xfade)
        same = any(sg["in"] <= it["src_start"] and it["src_end"] <= sg["out"] for sg in segments)
        if a is None or b is None or b <= a or (it.get("within_shot", True) and not same):
            skipped.append(it)
            continue
        out = {k: v for k, v in it.items() if k not in ("src_start", "src_end", "reason", "within_shot")}
        out.update(start=a, end=b)
        mapped.append(out)
    return mapped, skipped


def fmt_srt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def probe(video):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=r_frame_rate:format=duration", "-of", "json", str(video)],
                             capture_output=True, text=True, check=True).stdout
        d = json.loads(out)
        return float(Fraction(d["streams"][0]["r_frame_rate"])), float(d["format"]["duration"])
    except Exception:
        return None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcript")
    ap.add_argument("--video", required=True, help="file name inside remotion/public/")
    ap.add_argument("--cutlist", default=None)
    ap.add_argument("--preset", default=None)
    ap.add_argument("--emphasize", default="", help="comma-separated words to emphasize (within the limits)")
    ap.add_argument("--y", type=float, default=None, help="caption height as a share of the frame (0.70 = 70%% down)")
    ap.add_argument("--platform", default=None)
    ap.add_argument("--fps", type=float, default=None)
    ap.add_argument("--no-captions", action="store_true")
    ap.add_argument("--xfade", type=float, default=0.0, help="audio crossfade length in seconds used at each join, if it shortened the edit")
    ap.add_argument("--accent", default=None, help="emphasis color: a hex color or a UGC niche name (tech, beauty, ...)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    presets = json.loads(PRESETS.read_text(encoding="utf-8"))
    t = json.loads(Path(args.transcript).read_text(encoding="utf-8"))
    plan = json.loads(Path(args.cutlist).read_text(encoding="utf-8")) if args.cutlist else {}
    substyle = plan.get("substyle", presets["defaults"]["substyle"])
    ugc = json.loads(UGC_PRESETS.read_text(encoding="utf-8"))
    presets["caption_presets"]["ugc_bold"] = ugc["captions"]["preset"]
    is_ugc = plan.get("mode") == "ugc"
    preset_name = args.preset or ("ugc_bold" if is_ugc else presets["substyles"][substyle]["caption_preset"])
    accent = args.accent or (plan.get("niche") if is_ugc else None)
    if accent:
        if not accent.startswith("#"):
            if accent not in ugc["niches"]:
                sys.exit(f"Unknown niche '{accent}' for --accent. Use a hex color or one of: {', '.join(ugc['niches'])}")
            accent = ugc["niches"][accent]["accent"]
        presets["brand"] = dict(presets["brand"], accent=accent, accent_on_dark=accent)
    if preset_name not in presets["caption_presets"]:
        sys.exit(f"Unknown caption preset '{preset_name}'. Choose from: {', '.join(presets['caption_presets'])}")
    preset = presets["caption_presets"][preset_name]
    platform = args.platform or presets["defaults"]["platform"]
    safe = presets["platforms"][platform]["safe"]
    level = plan.get("controls", {}).get("caption_intensity", 2)
    cmap = presets["control_map"]["caption_intensity"]

    pages = [] if args.no_captions else build_pages(t["words"], preset)
    marked = 0
    if preset["emphasis"] != "none":
        marked = apply_emphasis(pages, [x for x in args.emphasize.split(",") if x.strip()],
                                cmap["max_emphasis_words_per_caption"][level],
                                cmap["max_share_of_captions_with_emphasis"][level])

    y = args.y if args.y is not None else preset["y"]
    max_y = (1920 - safe["bottom"] - preset["size_px"] * preset["max_lines"] * 0.6) / 1920
    if y > max_y:
        print(f"Note: caption height {y:.2f} would sit in the {platform} button area; moved up to {max_y:.2f}.")
        y = round(max_y, 3)

    video_path = PROJECT / "remotion" / "public" / args.video
    fps, duration = probe(video_path) if video_path.exists() else (None, None)
    fps = args.fps or fps or 30.0
    if duration is None:
        duration = float(t.get("duration") or (t["words"][-1]["end"] + 0.5))
        print(f"Note: {video_path} not found, so the length comes from the transcript. Copy the video there before rendering.")

    zooms, skipped_z = map_items(plan.get("zooms", []), plan.get("segments", []), args.xfade)
    overlays, skipped_o = map_items(plan.get("overlays", []), plan.get("segments", []), args.xfade)
    for it in skipped_z + skipped_o:
        print(f"Warning: planned item at source {it.get('src_start')}s falls in a cut or crosses a join; skipped: {it}")
    settings = plan.get("settings", {})
    minutes = max(duration / 60.0, 0.5)
    cap = settings.get("max_punch_ins_per_min")
    if cap is not None and len(zooms) > cap * minutes + 0.5:
        print(f"Warning: {len(zooms)} punch-ins is more than this intensity allows (~{cap * minutes:.0f}). Drop some or raise zoom_intensity.")
    cap = settings.get("max_text_overlays_per_min")
    if cap is not None and len(overlays) > cap * minutes + 0.5:
        print(f"Warning: {len(overlays)} overlays is more than this intensity allows (~{cap * minutes:.0f}).")

    props = {
        "video": args.video,
        "fps": fps,
        "durationInFrames": int(round(duration * fps)),
        "substyle": substyle,
        "captionPresetName": preset_name,
        "captionPreset": preset,
        "captionY": y,
        "showCaptions": not args.no_captions,
        "brand": presets["brand"],
        "safe": safe,
        "pages": pages,
        "zooms": zooms,
        "overlays": overlays,
        "_how_to_fill": {
            "where": "Best: put zooms/overlays in cutlist.json with src_start/src_end (source times) and re-run this script, which maps them to edit time.",
            "zooms": "From the approved edit plan: {start, end, scale (<= plan settings.punch_in_scale, or comedic_snap_scale for playful), "
                     "focusX, focusY (0-1, the face), easeFrames, kind: 'punch'|'push'|'snap'}",
            "overlays": "From the approved edit plan only: {start, end, kind: 'label'|'question'|'quote'|'aside'|'source'|'takeaway', "
                        "text, x?, y? (0-1)}. Text must come from what the creator said or approved.",
        },
    }
    out = Path(args.out) if args.out else Path(args.transcript).with_name("creator_props.json")
    out.write_text(json.dumps(props, indent=1, ensure_ascii=False), encoding="utf-8")
    srt = out.with_name("captions.srt")
    with open(srt, "w", encoding="utf-8") as f:
        for i, pg in enumerate(pages, 1):
            f.write(f"{i}\n{fmt_srt(pg['start'])} --> {fmt_srt(pg['end'])}\n{' '.join(x['text'] for x in pg['words'])}\n\n")
    print(f"{len(pages)} captions ({preset['label']} preset), {marked} with emphasis, height {y:.2f}. Saved {out} and {srt}")


if __name__ == "__main__":
    main()
