"""
Checks for UGC mode (styles/ugc/): tools/plan_cuts.py --mode ugc and tools/ugc_sfx.py. Run from the project folder:
    python -m unittest tools/test_ugc.py
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_cuts  # noqa: E402
import ugc_sfx  # noqa: E402
from test_plan_cuts import TRANSCRIPT  # noqa: E402

PRESETS = plan_cuts.load_presets()
UGC = json.loads(plan_cuts.UGC_PRESETS.read_text(encoding="utf-8"))


def ugc(**kw):
    args = dict(niche="tech", audio_type="voiceover", overrides={}, edge=None, removes=(), ranges=(), media=None, fps=30)
    args.update(kw)
    return plan_cuts.ugc_plan(TRANSCRIPT, PRESETS, **args)


class UgcPlanTests(unittest.TestCase):
    def test_mode_and_labels(self):
        p = ugc()
        self.assertEqual((p["mode"], p["style"], p["niche"], p["audio_type"]), ("ugc", "ugc", "tech", "voiceover"))
        self.assertEqual(p["edge_handle_s"], UGC["cutting"]["edge_handle_s"])

    def test_filler_and_pauses_always_cut(self):
        p = ugc()
        self.assertTrue(any("filler 'um'" in r["reason"] for r in p["removed"]))
        self.assertTrue(any(r["reason"].startswith("pause 2.50s") for r in p["removed"]))  # the 2.5s gap
        # even the 0.40s gap after "great." is tightened
        self.assertTrue(any(r["reason"].startswith("pause 0.40s") for r in p["removed"]))

    def test_cleanup_cannot_be_turned_off(self):
        p = ugc(overrides={"pause_preservation": "5", "cut_frequency": "0"})
        self.assertEqual(p["controls"]["pause_preservation"], 0)
        self.assertEqual(p["settings"]["filler_policy"], "strong")

    def test_tighter_than_lifestyle_ugc(self):
        life = plan_cuts.plan(TRANSCRIPT, PRESETS, "ugc", None, {}, None, (), (), None, 30)
        self.assertLess(ugc()["length_after_s"], life["length_after_s"])

    def test_unknown_niche_is_noted(self):
        p = ugc(niche="gardening")
        self.assertTrue(any("gardening" in l for l in p["limitations"]))


class SfxTests(unittest.TestCase):
    def test_limits(self):
        cues = [{"at": 0.1, "file": "a.wav"}, {"at": 0.5, "file": "a.wav"}, {"at": 1.0, "file": "b.wav"}]
        w = ugc_sfx.check_cues(cues, 20.0, UGC["sfx"])
        self.assertTrue(any("twice in a row" in x for x in w))
        self.assertTrue(any("first 3s" in x for x in w))

    def test_command_delays_and_levels(self):
        cmd = ugc_sfx.build_command("main.wav", [{"at": 1.25, "file": "click.wav", "db": -20}], "out.wav")
        graph = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("adelay=1250|1250", graph)
        self.assertIn("volume=-20dB", graph)
        self.assertIn("amix=inputs=2:duration=first:normalize=0", graph)


if __name__ == "__main__":
    unittest.main()
