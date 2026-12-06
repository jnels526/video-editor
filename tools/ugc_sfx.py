"""
Mixes sound effects into a finished audio track (UGC mode, see styles/ugc/sound-effects.md).

Usage (from the project folder):

  python tools/ugc_sfx.py "_work/<clip>/final_audio.wav" "_work/<clip>/sfx_cues.json" \
         --out "_work/<clip>/final_audio_sfx.wav" [--dry-run]

sfx_cues.json is a list of cues in EDIT time (seconds in the finished video):
  [{"at": 1.20, "file": "assets/sfx/tech/click_01.wav", "db": -20, "why": "step 1 label"}]

Checks the UGC limits from styles/ugc/presets.json (how many per 30s, how many in the first 3s, no file twice
in a row) and warns, then mixes everything in one FFmpeg pass without changing the main track's level.
Python standard library + ffmpeg only.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
UGC_PRESETS = PROJECT / "styles" / "ugc" / "presets.json"


def check_cues(cues, duration, limits):
    """Return a list of warnings about the cue list."""
    warnings = []
    lo, hi = limits["db_under_voice"]
    cues = sorted(cues, key=lambda c: c["at"])
    for c in cues:
        if c["at"] < 0 or (duration and c["at"] > duration):
            warnings.append(f"cue at {c['at']}s is outside the video (0-{duration}s)")
        db = c.get("db", -20)
        if db > -6 or db < -40:  # louder than music-only parts allow, or practically inaudible
            warnings.append(f"cue at {c['at']}s: {db} dB is far from the usual {lo} to {hi} dB")
    for a, b in zip(cues, cues[1:]):
        if a["file"] == b["file"]:
            warnings.append(f"same sound twice in a row at {a['at']}s and {b['at']}s ({a['file']})")
    first = [c for c in cues if c["at"] < 3]
    if len(first) > limits["max_in_first_3s"]:
        warnings.append(f"{len(first)} sound effects in the first 3s (limit {limits['max_in_first_3s']})")
    top = limits["max_per_30s"][1]
    for c in cues:
        n = sum(1 for d in cues if c["at"] <= d["at"] < c["at"] + 30)
        if n > top:
            warnings.append(f"{n} sound effects in the 30s from {c['at']}s (limit {top})")
            break
    return warnings


def build_command(main_audio, cues, out):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(main_audio)]
    parts, labels = [], ["[0:a]"]
    for n, c in enumerate(cues, 1):
        cmd += ["-i", str(c["file"])]
        ms = int(round(c["at"] * 1000))
        db = c.get("db", -20)
        parts.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                     f"silenceremove=start_periods=1:start_threshold=-50dB,volume={db}dB,adelay={ms}|{ms}[s{n}]")
        labels.append(f"[s{n}]")
    parts.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo[m]")
    labels[0] = "[m]"
    parts.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0[out]")
    cmd += ["-filter_complex", ";".join(parts), "-map", "[out]", "-c:a", "pcm_s16le", str(out)]
    return cmd


def probe_duration(path):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                           capture_output=True, text=True, check=True)
        return float(r.stdout.strip())
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("cues")
    ap.add_argument("--out", default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    limits = json.loads(UGC_PRESETS.read_text(encoding="utf-8"))["sfx"]
    cues = sorted(json.loads(Path(args.cues).read_text(encoding="utf-8")), key=lambda c: c["at"])
    missing = [c["file"] for c in cues if not Path(c["file"]).exists()]
    if missing and not args.dry_run:
        sys.exit("Missing sound files: " + ", ".join(missing))
    for w in check_cues(cues, probe_duration(args.audio), limits):
        print("Warning: " + w)
    out = Path(args.out) if args.out else Path(args.audio).with_name(Path(args.audio).stem + "_sfx.wav")
    cmd = build_command(args.audio, cues, out) if cues else ["ffmpeg", "-y", "-i", args.audio, "-c:a", "pcm_s16le", str(out)]
    if args.dry_run:
        print(" ".join(f'"{x}"' if " " in x or ";" in x else x for x in cmd))
        return
    subprocess.run(cmd, check=True)
    print(f"Mixed {len(cues)} sound effects. Saved {out}")


if __name__ == "__main__":
    main()
