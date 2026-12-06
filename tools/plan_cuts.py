"""
Cut planner for the Lifestyle & Creator Editorial mode.

It turns a word-level transcript (from tools/transcribe.py) into a proposed cut list, using the substyle,
editing intensity and controls in styles/lifestyle/presets.json. It never reorders anything and never
cuts mid-word. Judgment calls (which retake to keep, which tangent to drop, the hook) are made by Claude,
who passes them back in with --remove and --range, then shows the plan to the owner for approval.

Usage (from the project folder):

  # 1. Auto Detect helper: speech facts and rough substyle scores from the words only
  python tools/plan_cuts.py signals "_work/<clip>/transcript.json"

  # 2. Proposed cut list
  python tools/plan_cuts.py plan "_work/<clip>/transcript.json" --substyle casual --intensity light \
        --media "raw-footage/<clip>.mp4"
  # options:
  #   --set pause_preservation=5 --set cut_frequency=1   adjust any 0-5 control for this video
  #   --edge 0.25                                        room left at each cut edge (0.15-0.30s)
  #   --remove 61.2-74.9:"retake, kept the second take"  cut a range (snapped to whole words); repeatable
  #   --range 51.0-180.0                                 only use this part of the recording; repeatable
  #   --media <file>                                     check that "silent" gaps really are silent (laughter, activity sound)
  #   --fps 29.97                                        frame rate for snapping (read from --media if given)
  #   --out _work/<clip>/cutlist.json

  # UGC mode (styles/ugc/): tight, clean cutting on top of the 'ugc' substyle. Every um/uh and every pause over
  # 0.25s is cut, edges are 0.08-0.12s. Soft fillers are flagged; Claude removes the meaningless ones with --remove.
  python tools/plan_cuts.py plan "_work/<clip>/transcript.json" --mode ugc --niche tech --audio-type voiceover \
        --media "raw-footage/UGC/<clip>.mov"

Writes cutlist.json (approved: false) and prints a readable summary. Python standard library only.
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
SOFT_FILLERS = {"like", "basically", "actually", "literally", "so", "you know", "i mean", "kind of", "sort of"}
LAUGH_RE = re.compile(r"^\(?\[?(ha(ha)+|he(he)+|laugh(s|ing|ter)?|chuckles?)\]?\)?$")

CONTROLS = ["cut_frequency", "pause_preservation", "creator_visibility", "broll_frequency", "caption_intensity",
            "text_overlay_frequency", "zoom_intensity", "transition_intensity", "music_intensity", "sfx_frequency"]


def norm(word: str) -> str:
    return re.sub(r"[^a-z0-9' ]", "", word.lower()).strip()


def load_presets():
    return json.loads(PRESETS.read_text(encoding="utf-8"))


def resolve_settings(presets, substyle, intensity, overrides):
    """intensity values -> substyle values -> intensity and substyle adjustments -> this video's overrides."""
    if substyle not in presets["substyles"]:
        sys.exit(f"Unknown substyle '{substyle}'. Choose from: {', '.join(presets['substyles'])}")
    sub = presets["substyles"][substyle]
    intensity = intensity or sub["default_intensity"]
    if intensity not in presets["intensities"]:
        sys.exit(f"Unknown intensity '{intensity}'. Choose from: {', '.join(presets['intensities'])}")
    inten = presets["intensities"][intensity]

    controls = {c: 2 for c in CONTROLS}
    controls.update(inten["values"])
    controls.update(sub["values"])
    for adj in (inten.get("adjust", {}), sub.get("adjust", {})):
        for k, v in adj.items():
            controls[k] = controls.get(k, 0) + v
    controls = {k: max(0, min(5, v)) for k, v in controls.items()}
    extra = {}
    for k, v in overrides.items():
        if k in CONTROLS:
            controls[k] = max(0, min(5, int(v)))
        else:
            extra[k] = v
    return intensity, controls, extra


def derived(presets, controls):
    m = presets["control_map"]
    lvl = lambda c: controls[c]
    return {
        "keep_pauses_up_to_s": m["pause_preservation"]["keep_pauses_up_to_s"][lvl("pause_preservation")],
        "trim_longer_pauses_to_s": m["pause_preservation"]["trim_longer_pauses_to_s"][lvl("pause_preservation")],
        "filler_policy": m["cut_frequency"]["filler_policy"][lvl("cut_frequency")],
        "flag_soft_fillers": m["cut_frequency"]["flag_soft_fillers"][lvl("cut_frequency")],
        "max_punch_ins_per_min": m["zoom_intensity"]["max_punch_ins_per_min"][lvl("zoom_intensity")],
        "punch_in_scale": m["zoom_intensity"]["punch_in_scale"][lvl("zoom_intensity")],
        "transitions_allowed": m["transition_intensity"]["allowed"][lvl("transition_intensity")],
        "max_text_overlays_per_min": m["text_overlay_frequency"]["max_per_min"][lvl("text_overlay_frequency")],
        "max_sfx_per_min": m["sfx_frequency"]["max_per_min"][lvl("sfx_frequency")],
        "max_emphasis_words_per_caption": m["caption_intensity"]["max_emphasis_words_per_caption"][lvl("caption_intensity")],
        "min_share_on_creator": m["creator_visibility"]["min_share_of_runtime_on_creator"][lvl("creator_visibility")],
        "max_share_on_broll": m["broll_frequency"]["max_share_of_runtime_on_broll"][lvl("broll_frequency")],
        "music": m["music_intensity"]["name"][lvl("music_intensity")],
        "music_db_under_voice": m["music_intensity"]["music_db_under_voice"][lvl("music_intensity")],
    }


# ---------------------------------------------------------------- media helpers (optional)

def probe_fps(media):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=r_frame_rate", "-of", "csv=p=0", str(media)],
                             capture_output=True, text=True, check=True).stdout.strip()
        return float(Fraction(out.split(",")[0]))
    except Exception:
        return None


def detect_silences(media, start=None, end=None):
    """Silent stretches, using a threshold 12 dB under the clip's mean level (works for quiet recordings too)."""
    base = ["ffmpeg", "-hide_banner", "-nostats"]
    if start is not None:
        base += ["-ss", str(start)]
    if end is not None:
        base += ["-to", str(end)]
    base += ["-i", str(media), "-vn"]
    vd = subprocess.run(base + ["-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume: (-?[\d.]+) dB", vd.stderr)
    mean = float(m.group(1)) if m else -30.0
    thr = max(-70.0, mean - 12.0)
    sd = subprocess.run(base + ["-af", f"silencedetect=noise={thr:.1f}dB:d=0.2", "-f", "null", "-"],
                        capture_output=True, text=True)
    offset = start or 0.0
    sil, cur = [], None
    for line in sd.stderr.splitlines():
        if "silence_start" in line:
            cur = float(line.split("silence_start:")[1].split()[0]) + offset
        elif "silence_end" in line and cur is not None:
            sil.append((cur, float(line.split("silence_end:")[1].split("|")[0]) + offset))
            cur = None
    if cur is not None:
        sil.append((cur, float("inf")))
    return sil, mean, thr


def silent_share(a, b, silences):
    if b <= a:
        return 1.0
    covered = sum(max(0.0, min(b, e) - max(a, s)) for s, e in silences)
    return covered / (b - a)


# ---------------------------------------------------------------- signals (Auto Detect helper)

CUES = {
    "product": ["product", "brand", "use this", "using this", "i bought", "i got this", "review", "unbox", "price",
                "worth it", "apply", "texture", "formula", "skin", "smells", "comes with", "link", "discount", "this one"],
    "activity": ["making", "cooking", "getting ready", "this morning", "today i", "right now", "let's go", "we're going",
                 "i'm going to", "heading", "walking", "coffee", "routine", "outfit", "grocery", "gym", "the drive"],
    "reflective": ["i realized", "i learned", "i felt", "i feel", "i used to", "it made me", "looking back", "the truth is",
                   "i've been thinking", "grief", "lonely", "healing", "grateful", "meaning", "growing up", "remember when"],
    "humor": ["haha", "lol", "literally", "why would", "the audacity", "i can't", "be so for real", "ridiculous", "who decided",
              "make it make sense", "crying", "dead", "insane", "unhinged"],
    "insight": ["here's the thing", "the reason", "research", "study", "data", "the point is", "what i've learned",
                "three things", "tip", "mistake", "lesson", "strategy", "if you want", "the problem is", "according to"],
}


def signals(t):
    words = t["words"]
    if not words:
        sys.exit("The transcript has no words.")
    text = " " + " ".join(norm(w["word"]) for w in words) + " "
    speech = sum(w["end"] - w["start"] for w in words)
    total = words[-1]["end"] - words[0]["start"]
    gaps = [b["start"] - a["end"] for a, b in zip(words, words[1:])]
    long_pauses = [g for g in gaps if g >= 1.0]
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", " ".join(w["word"] for w in words)) if s.strip()]
    questions = [s for s in sentences if s.strip().endswith("?")]
    first = sum(1 for w in words if norm(w["word"]) in {"i", "i'm", "i've", "my", "me", "myself"})
    second = sum(1 for w in words if norm(w["word"]) in {"you", "your", "you're", "yourself"})
    laughs = [w for w in words if LAUGH_RE.match(norm(w["word"]))]
    cue_hits = {k: sum(text.count(" " + c + " ") for c in v) for k, v in CUES.items()}
    talk_min = max(total / 60.0, 0.01)
    wpm = len(words) / max(speech + sum(g for g in gaps if g < 1.0), 0.01) * 60

    per_min = {k: v / talk_min for k, v in cue_hits.items()}
    scores = {
        "casual": 1.0 + 0.4 * (second / max(len(words), 1) * 100 > 2) + 0.3 * (len(long_pauses) / talk_min > 1),
        "brand": 0.8 + per_min["insight"] * 0.8,
        "vlog": 0.5 + per_min["activity"] * 0.9,
        "ugc": 0.3 + per_min["product"] * 1.0,
        "reflective": 0.6 + per_min["reflective"] * 0.9 + 0.3 * (wpm < 140),
        "playful": 0.5 + per_min["humor"] * 0.9 + 0.5 * len(laughs) / talk_min,
    }
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    return {
        "length_s": round(total, 2),
        "words": len(words),
        "speaking_rate_wpm": round(wpm),
        "pauses_over_1s": len(long_pauses),
        "longest_pause_s": round(max(gaps), 2) if gaps else 0,
        "share_of_time_speaking": round(speech / total, 2) if total else 0,
        "questions": len(questions),
        "first_person_per_100_words": round(first / len(words) * 100, 1),
        "second_person_per_100_words": round(second / len(words) * 100, 1),
        "laughter_markers": len(laughs),
        "cue_hits": cue_hits,
        "substyle_scores_from_words_only": {k: round(v, 2) for k, v in ranked},
        "suggested_primary": ranked[0][0],
        "suggested_secondary": ranked[1][0] if ranked[1][1] >= ranked[0][1] * 0.7 else None,
        "limitations": [
            "Scores come from the transcript words only. Nothing here looked at the picture.",
            "Not checked by this script: whether the creator is on camera, facing the camera, doing an activity, "
            "holding a product, facial expressions, body language, or how much personal B-roll exists. Look at stills for those.",
            "Whisper usually leaves laughter out of the transcript, so 'laughter_markers' undercounts. "
            "Use 'plan --media' to find non-silent gaps that may be laughter.",
            "Tone (excited, sad, sarcastic) is not measured from the audio.",
        ],
    }


# ---------------------------------------------------------------- plan

def parse_range(s):
    m = re.match(r"^\s*([\d.]+)\s*-\s*([\d.]+)\s*(?::(.*))?$", s)
    if not m:
        sys.exit(f"Can't read range '{s}'. Use start-end, e.g. 61.2-74.9 or 61.2-74.9:reason")
    return float(m.group(1)), float(m.group(2)), (m.group(3) or "").strip().strip('"')


def snap(t, fps, mode):
    if not fps:
        return round(t, 3)
    f = t * fps
    f = int(f) if mode == "floor" else int(-(-f // 1))
    return round(f / fps, 3)


def plan(t, presets, substyle, intensity, overrides, edge, removes, ranges, media, fps):
    intensity, controls, extra = resolve_settings(presets, substyle, intensity, overrides)
    d = derived(presets, controls)
    if edge is None:
        edge = presets["intensities"][intensity].get("edge_handle_s", presets["defaults"]["edge_handle_s"])
    lo, hi = extra.get("_edge_range") or presets["defaults"]["edge_handle_range_s"]
    if not lo <= edge <= hi:
        print(f"Note: edge {edge}s is outside the usual {lo}-{hi}s range.")

    words = [dict(w, i=i) for i, w in enumerate(t["words"])]
    duration = float(t.get("duration") or (words[-1]["end"] if words else 0))
    limitations, review = [], []

    # 1. which words are in play
    removed = {}  # word index -> reason
    if ranges:
        rng = [parse_range(r)[:2] for r in ranges]
        for w in words:
            mid = (w["start"] + w["end"]) / 2
            if not any(a <= mid <= b for a, b in rng):
                removed[w["i"]] = "outside the chosen part of the recording"
    for r in removes:
        a, b, why = parse_range(r)
        for w in words:
            mid = (w["start"] + w["end"]) / 2
            if a <= mid <= b:
                removed[w["i"]] = why or "removed by editor"

    # 2. fillers, by policy
    policy = d["filler_policy"]
    for k, w in enumerate(words):
        if w["i"] in removed:
            continue
        n = norm(w["word"])
        if n in STRONG_FILLERS:
            gap_before = w["start"] - words[k - 1]["end"] if k > 0 else 9
            gap_after = words[k + 1]["start"] - w["end"] if k + 1 < len(words) else 9
            if policy == "strong" or (policy == "hesitation_only" and max(gap_before, gap_after) >= 0.3):
                removed[w["i"]] = f"filler '{w['word']}'"
        elif d["flag_soft_fillers"] and n in SOFT_FILLERS:
            review.append({"at": w["start"], "type": "soft filler (kept)",
                           "note": f"'{w['word']}' kept; cut only if it isn't part of how you talk"})

    # 3. possible retakes / repeated statements (flagged, never auto-cut)
    toks = [(norm(w["word"]), w) for w in words if w["i"] not in removed and norm(w["word"])]
    seen = {}
    flagged_until = -1.0
    for k in range(len(toks) - 3):
        key = " ".join(x[0] for x in toks[k:k + 4])
        if all(x in STRONG_FILLERS for x in key.split()):
            continue
        w0 = toks[k][1]
        if key in seen and w0["start"] - seen[key]["start"] <= 30 and w0["start"] > flagged_until:
            review.append({"at": seen[key]["start"], "type": "possible retake or repetition",
                           "note": f"'{key}' said at {seen[key]['start']:.2f}s and again at {w0['start']:.2f}s. "
                                   "Keep the best take (not just the latest); keep a repeat if it's deliberate emphasis."})
            flagged_until = w0["start"] + 5
        seen.setdefault(key, w0)

    # 4. gaps: silence check (optional) then pause rules
    silences = None
    if media:
        span = (min(w["start"] for w in words) - 1, max(w["end"] for w in words) + 1) if words else (None, None)
        silences, mean, thr = detect_silences(media, max(0.0, span[0]), span[1])
        limitations.append(f"Gaps were checked against the audio (silence threshold {thr:.1f} dB, clip mean {mean:.1f} dB).")
    else:
        limitations.append("No --media given: gaps were NOT checked for laughter, reactions or activity sound. "
                           "Listen to long kept pauses before approving.")

    kept = [w for w in words if w["i"] not in removed]
    if not kept:
        sys.exit("Every word was removed. Check --range and --remove.")
    keep_up_to, trim_to = d["keep_pauses_up_to_s"], d["trim_longer_pauses_to_s"]
    cuts = []  # (from, to, reason)

    def between(a, b):
        return [w for w in words if a["i"] < w["i"] < b["i"]]

    for a, b in zip(kept, kept[1:]):
        g = b["start"] - a["end"]
        inner = between(a, b)
        inner_removed = [w for w in inner if w["i"] in removed]
        if not inner_removed:
            if g <= keep_up_to:
                continue
            if silences is not None and silent_share(a["end"], b["start"], silences) < 0.6:
                review.append({"at": a["end"], "type": "non-silent pause (kept)",
                               "note": f"{g:.2f}s gap after '{a['word']}' has sound in it: maybe laughter, a reaction "
                                       "or activity. Kept in full; cut only if it's noise."})
                continue
            tail = max(edge, trim_to * 0.55)
            lead = max(edge, trim_to * 0.45)
            if tail + lead >= g:
                continue
            cuts.append((a["end"] + tail, b["start"] - lead, f"pause {g:.2f}s shortened to {tail + lead:.2f}s"))
        else:
            silence = g - sum(w["end"] - w["start"] for w in inner_removed)
            target = silence if silence <= keep_up_to else trim_to
            room_after_a = max(0.03, inner_removed[0]["start"] - a["end"] - 0.02)
            room_before_b = max(0.03, b["start"] - inner_removed[-1]["end"] - 0.02)
            tail = min(max(target * 0.55, min(edge, room_after_a)), room_after_a)
            lead = min(max(target * 0.45, min(edge, room_before_b)), room_before_b)
            reasons = sorted({removed[w["i"]] for w in inner_removed})
            text = " ".join(w["word"] for w in inner_removed)
            cuts.append((a["end"] + tail, b["start"] - lead, "; ".join(reasons) + f": \"{text[:80]}\""))

    first, last = kept[0], kept[-1]
    start_at = max(0.0, first["start"] - edge)
    end_at = min(duration, last["end"] + edge + 0.3)

    # 5. keep segments
    segs, cur = [], start_at
    for f, to, _ in sorted(cuts):
        if f > cur:
            segs.append([cur, f])
        cur = max(cur, to)
    if end_at > cur:
        segs.append([cur, end_at])
    if fps:
        segs = [[snap(a, fps, "floor"), snap(b, fps, "ceil")] for a, b in segs]
    segs = [s for s in segs if s[1] - s[0] >= 0.1]

    def seg_text(a, b):
        return " ".join(w["word"] for w in kept if a <= (w["start"] + w["end"]) / 2 <= b)

    segments = [{"n": n, "in": a, "out": b, "length": round(b - a, 3), "text": seg_text(a, b)}
                for n, (a, b) in enumerate(segs, 1)]
    removed_list = []
    if start_at > 0.05:
        removed_list.append({"from": 0.0, "to": round(start_at, 3), "length": round(start_at, 3),
                             "reason": "dead air or material before the first kept word"})
    removed_list += [{"from": round(f, 3), "to": round(to, 3), "length": round(to - f, 3), "reason": r}
                     for f, to, r in sorted(cuts)]
    if duration - end_at > 0.05:
        removed_list.append({"from": round(end_at, 3), "to": round(duration, 3), "length": round(duration - end_at, 3),
                             "reason": "after the last kept word"})

    after = sum(s["length"] for s in segments)
    target = extra.get("target_duration")
    if target:
        diff = after - float(target)
        if abs(diff) > 5:
            review.append({"at": 0, "type": "length",
                           "note": f"Plan is {after:.0f}s vs target {float(target):.0f}s. "
                                   + ("Choose content to drop (tangents, side stories) rather than tightening pauses."
                                      if diff > 0 else "Consider keeping more of the recording.")})
    limitations.append("Retakes, tangents, the hook and B-roll are judgment calls: flagged here, decided in the edit plan.")
    limitations.append("Order is never changed by this script.")

    return {
        "source": t.get("source"),
        "mode": "lifestyle",
        "style": "lifestyle",
        "substyle": substyle,
        "intensity": intensity,
        "controls": controls,
        "settings": d,
        "edge_handle_s": edge,
        "fps": fps,
        "target_duration_s": float(target) if target else None,
        "approved": False,
        "length_before_s": round(duration, 2),
        "length_after_s": round(after, 2),
        "segments": segments,
        "removed": removed_list,
        "review": sorted(review, key=lambda r: r["at"]),
        "limitations": limitations,
    }


def ugc_plan(t, presets, niche, audio_type, overrides, edge, removes, ranges, media, fps):
    """UGC mode: the lifestyle 'ugc' substyle at high energy with the UGC clean-up controls forced on."""
    ugc = json.loads(UGC_PRESETS.read_text(encoding="utf-8"))
    if audio_type and audio_type not in ugc["audio_types"]:
        sys.exit(f"Unknown audio type '{audio_type}'. Choose from: {', '.join(ugc['audio_types'])}")
    c = ugc["cutting"]
    forced = dict(c["controls"])
    forced.update({k: v for k, v in overrides.items() if k not in ("cut_frequency", "pause_preservation")})
    forced["_edge_range"] = c["edge_handle_range_s"]
    p = plan(t, presets, c["base_substyle"], c["base_intensity"], forced,
             c["edge_handle_s"] if edge is None else edge, removes, ranges, media, fps)
    p.update({"mode": "ugc", "style": "ugc", "niche": niche, "audio_type": audio_type})
    if niche and niche not in ugc["niches"]:
        p["limitations"].append(f"Niche '{niche}' has no playbook in styles/ugc/niches.md yet: use the closest one and add it after the edit.")
    p["limitations"].append("Soft fillers (like, you know, so...) are flagged, not cut: remove each one that adds nothing with --remove.")
    return p


def print_plan(p):
    if p.get("mode") == "ugc":
        print(f"Mode: UGC | niche: {p.get('niche')} | audio: {p.get('audio_type')}")
    else:
        print(f"Mode: Lifestyle & Creator | substyle: {p['substyle']} | intensity: {p['intensity']}")
    s = p["settings"]
    print(f"Pauses up to {s['keep_pauses_up_to_s']}s kept; longer ones trimmed to about {s['trim_longer_pauses_to_s']}s; "
          f"fillers: {s['filler_policy']}; cut edges: {p['edge_handle_s']}s")
    print(f"Length: {p['length_before_s']}s -> {p['length_after_s']}s in {len(p['segments'])} pieces, "
          f"{len(p['removed'])} cuts")
    print("\n# | Remove from -> to | Length | Reason")
    for n, r in enumerate(p["removed"], 1):
        print(f"{n} | {r['from']:.2f} -> {r['to']:.2f} | {r['length']:.2f}s | {r['reason']}")
    if p["review"]:
        print("\nTo review:")
        for r in p["review"]:
            print(f"- {r['at']:.2f}s {r['type']}: {r['note']}")
    print("\nLimitations:")
    for l in p["limitations"]:
        print(f"- {l}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("signals")
    s1.add_argument("transcript")
    s2 = sub.add_parser("plan")
    s2.add_argument("transcript")
    s2.add_argument("--substyle", default=None)
    s2.add_argument("--intensity", default=None)
    s2.add_argument("--set", action="append", default=[], help="control=value, e.g. pause_preservation=5")
    s2.add_argument("--edge", type=float, default=None)
    s2.add_argument("--remove", action="append", default=[])
    s2.add_argument("--range", action="append", default=[])
    s2.add_argument("--media", default=None)
    s2.add_argument("--fps", type=float, default=None)
    s2.add_argument("--out", default=None)
    s2.add_argument("--mode", default="lifestyle", choices=["lifestyle", "ugc"])
    s2.add_argument("--niche", default=None, help="UGC mode: tech, beauty, fitness, food, travel, ...")
    s2.add_argument("--audio-type", default=None, help="UGC mode: voiceover, music, talking-head or mix")
    args = ap.parse_args()

    t = json.loads(Path(args.transcript).read_text(encoding="utf-8"))
    if args.cmd == "signals":
        print(json.dumps(signals(t), indent=2))
        return

    presets = load_presets()
    overrides = {}
    for kv in args.set:
        k, _, v = kv.partition("=")
        overrides[k.strip()] = v.strip()
    fps = args.fps or (probe_fps(args.media) if args.media else None)
    if not fps:
        print("Note: no frame rate known (give --fps or --media); cut points are not snapped to frames yet.")
    if args.mode == "ugc":
        p = ugc_plan(t, presets, args.niche, args.audio_type, overrides,
                     args.edge, args.remove, args.range, args.media, fps)
    else:
        p = plan(t, presets, args.substyle or presets["defaults"]["substyle"], args.intensity, overrides,
                 args.edge, args.remove, args.range, args.media, fps)
    out = Path(args.out) if args.out else Path(args.transcript).with_name("cutlist.json")
    out.write_text(json.dumps(p, indent=2, ensure_ascii=False), encoding="utf-8")
    print_plan(p)
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
