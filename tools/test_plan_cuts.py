"""
Checks for tools/plan_cuts.py and tools/creator_captions.py. Run from the project folder:
    python -m unittest tools/test_plan_cuts.py
Needs ffmpeg for the one test that builds a short test sound.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import creator_captions  # noqa: E402
import plan_cuts  # noqa: E402

PRESETS = plan_cuts.load_presets()


def w(word, start, end):
    return {"word": word, "start": start, "end": end, "prob": 0.95}


# "So I went to the market. um I found this. [2.5s gap] It was great. And honestly? I loved it."
WORDS = [
    w("So", 1.00, 1.20), w("I", 1.25, 1.35), w("went", 1.40, 1.70), w("to", 1.75, 1.85),
    w("the", 1.90, 2.00), w("market.", 2.05, 2.60),
    w("um", 3.00, 3.30),
    w("I", 3.70, 3.80), w("found", 3.85, 4.20), w("this.", 4.25, 4.70),
    w("It", 7.20, 7.35), w("was", 7.40, 7.60), w("great.", 7.65, 8.10),
    w("And", 8.50, 8.70), w("honestly?", 8.75, 9.40),
    w("I", 9.60, 9.70), w("loved", 9.75, 10.10), w("it.", 10.15, 10.40),
]
TRANSCRIPT = {"source": "test.mp4", "duration": 12.0, "words": WORDS}


def run_plan(substyle="casual", intensity=None, overrides=None, edge=None, removes=(), ranges=(), media=None, fps=30):
    return plan_cuts.plan(TRANSCRIPT, PRESETS, substyle, intensity, overrides or {}, edge,
                          list(removes), list(ranges), media, fps)


def words_kept(p):
    kept = []
    for wd in WORDS:
        mid = (wd["start"] + wd["end"]) / 2
        if any(s["in"] <= mid <= s["out"] for s in p["segments"]):
            kept.append(wd["word"])
    return kept


class PlanCuts(unittest.TestCase):
    def test_settings_resolve_in_order(self):
        intensity, controls, _ = plan_cuts.resolve_settings(PRESETS, "reflective", None, {"zoom_intensity": "4"})
        self.assertEqual(intensity, "light")                    # reflective's default
        self.assertEqual(controls["pause_preservation"], 5)     # light 3 + reflective 2
        self.assertEqual(controls["cut_frequency"], 1)          # light 2 - 1
        self.assertEqual(controls["zoom_intensity"], 4)         # owner override wins

    def test_order_never_changes_and_no_word_is_split(self):
        for sub in PRESETS["substyles"]:
            for inten in PRESETS["intensities"]:
                p = run_plan(sub, inten)
                ins = [s["in"] for s in p["segments"]]
                self.assertEqual(ins, sorted(ins))
                for s in p["segments"]:
                    for wd in WORDS:
                        inside = s["in"] < wd["start"] < s["out"] or s["in"] < wd["end"] < s["out"]
                        if inside:  # a word touched by a segment must be fully inside it
                            self.assertTrue(s["in"] <= wd["start"] and wd["end"] <= s["out"], (sub, inten, wd))

    def test_raw_keeps_fillers_and_more_pause_than_high_energy(self):
        raw = run_plan("casual", "raw")
        high = run_plan("casual", "high-energy")
        self.assertIn("um", words_kept(raw))
        self.assertNotIn("um", words_kept(high))
        self.assertGreater(raw["length_after_s"], high["length_after_s"])

    def test_edges_leave_room(self):
        p = run_plan("casual", "balanced", edge=0.2)
        # the 2.5s pause after "this." is trimmed but at least 0.2s stays on each side
        seg = next(s for s in p["segments"] if s["in"] <= 4.5 <= s["out"])
        self.assertGreaterEqual(seg["out"], 4.70 + 0.2 - 1 / 30)
        nxt = next(s for s in p["segments"] if s["in"] <= 7.3 <= s["out"])
        self.assertLessEqual(nxt["in"], 7.20 - 0.2 + 1 / 30)

    def test_remove_and_range(self):
        p = run_plan("casual", "light", removes=["7.0-8.2:tangent"])
        self.assertNotIn("great.", words_kept(p))
        self.assertTrue(any("tangent" in r["reason"] for r in p["removed"]))
        p = run_plan("casual", "light", ranges=["7.0-11.0"])
        self.assertEqual(words_kept(p)[0], "It")

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_non_silent_gap_is_kept(self):
        # Tone everywhere there are words, and also in the 2.5s "pause" (as if laughing): it must not be trimmed.
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "a.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                            "sine=f=220:d=12,volume='if(between(t,0,0.9)+between(t,10.6,12),0,1)':eval=frame",
                            str(wav)], check=True)
            p = run_plan("casual", "balanced", media=str(wav))
            self.assertTrue(any(r["type"] == "non-silent pause (kept)" for r in p["review"]))
            self.assertIn("It", words_kept(p))
            seg = next(s for s in p["segments"] if s["in"] <= 4.5 <= s["out"])
            self.assertGreaterEqual(seg["out"], 7.2)  # the whole gap stayed

    def test_signals_admit_limits(self):
        s = plan_cuts.signals(TRANSCRIPT)
        self.assertIn(s["suggested_primary"], PRESETS["substyles"])
        self.assertTrue(any("Nothing here looked at the picture" in x for x in s["limitations"]))


class Captions(unittest.TestCase):
    def test_phrases_follow_pauses_and_limits(self):
        pages = creator_captions.build_pages(WORDS, PRESETS["caption_presets"]["conversational"])
        texts = [" ".join(x["text"] for x in pg["words"]) for pg in pages]
        self.assertEqual(texts[0], "So I went to the market.")
        for pg in pages:
            self.assertLessEqual(len(pg["words"]), 6)
            self.assertLess(pg["start"], pg["end"])
        self.assertFalse(any("um" == x["text"].lower() for pg in pages for x in pg["words"]))

    def test_source_times_map_to_edit_times(self):
        segs = [{"in": 10.0, "out": 12.0}, {"in": 20.0, "out": 25.0}]
        self.assertEqual(creator_captions.to_edit_time(11.0, segs), 1.0)
        self.assertEqual(creator_captions.to_edit_time(21.0, segs), 3.0)
        self.assertIsNone(creator_captions.to_edit_time(15.0, segs))
        mapped, skipped = creator_captions.map_items(
            [{"src_start": 21.0, "src_end": 22.5, "scale": 1.12, "reason": "joke"},
             {"src_start": 11.5, "src_end": 21.0, "scale": 1.12}], segs, 0.0)
        self.assertEqual(mapped, [{"scale": 1.12, "start": 3.0, "end": 4.5}])
        self.assertEqual(len(skipped), 1)  # crosses a cut

    def test_emphasis_is_capped(self):
        pages = creator_captions.build_pages(WORDS, PRESETS["caption_presets"]["playful"])
        creator_captions.apply_emphasis(pages, ["market", "found", "great", "loved"], max_per_caption=1, max_share=0.5)
        per_page = [sum(1 for x in pg["words"] if x.get("emph")) for pg in pages]
        self.assertTrue(all(n <= 1 for n in per_page))
        self.assertLessEqual(sum(1 for n in per_page if n), max(1, int(len(pages) * 0.5)))


if __name__ == "__main__":
    unittest.main()
