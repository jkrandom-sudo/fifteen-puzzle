"""Tests for settings, score, sound, i18n."""
import io
import json
import tempfile
import unittest
from pathlib import Path

import score as score_mod
import settings as settings_mod
from i18n import t
from sound import Sound


class SettingsTest(unittest.TestCase):
    def test_defaults_when_missing(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(settings_mod.load(Path(d) / "no.json")["lang"], "zh")

    def test_save_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            settings_mod.save({"lang": "en", "sound": False, "volume": 3, "size": 5}, p)
            s = settings_mod.load(p)
            self.assertEqual(s["lang"], "en")
            self.assertFalse(s["sound"])
            self.assertEqual(s["volume"], 3)
            self.assertEqual(s["size"], 5)

    def test_invalid_clamped(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            with open(p, "w") as f:
                json.dump({"lang": "xx", "sound": "no", "volume": 99, "size": 100}, f)
            s = settings_mod.load(p)
            self.assertEqual(s["lang"], "zh")
            self.assertTrue(s["sound"])
            self.assertEqual(s["volume"], 1)
            self.assertEqual(s["size"], 4)

    def test_corrupt_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            with open(p, "w") as f:
                f.write("not json")
            self.assertEqual(settings_mod.load(p)["lang"], "zh")

    def test_cycle_lang(self):
        s = {"lang": "zh"}
        settings_mod.cycle_lang(s)
        self.assertEqual(s["lang"], "en")
        settings_mod.cycle_lang(s)
        self.assertEqual(s["lang"], "zh")

    def test_toggle_sound(self):
        s = {"sound": True}
        settings_mod.toggle_sound(s)
        self.assertFalse(s["sound"])

    def test_cycle_volume(self):
        s = {"volume": 3}
        settings_mod.cycle_volume(s)
        self.assertEqual(s["volume"], 0)

    def test_cycle_size(self):
        s = {"size": 3}
        settings_mod.cycle_size(s)
        self.assertEqual(s["size"], 4)
        settings_mod.cycle_size(s)
        self.assertEqual(s["size"], 5)
        settings_mod.cycle_size(s)
        self.assertEqual(s["size"], 3)


class ScoreTest(unittest.TestCase):
    def test_load_empty(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(score_mod.load(Path(d) / "no.json"), [])

    def test_add_top10(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            for i in range(15):
                score_mod.add(f"P{i}", i * 10, 4, 100, path=p)
            scores = score_mod.load(p)
            self.assertEqual(len(scores), 10)
            self.assertEqual(scores[0]["score"], 140)
            self.assertEqual(scores[-1]["score"], 50)

    def test_compute_score(self):
        # 4x4 with 50 moves: 1600 - 50 = 1550
        self.assertEqual(score_mod.compute_score(4, 50), 1550)
        # Many moves clamps to 0
        self.assertEqual(score_mod.compute_score(3, 99999), 0)
        # 3x3 zero moves (impossible) gets 900
        self.assertEqual(score_mod.compute_score(3, 0), 900)


class SoundTest(unittest.TestCase):
    def test_disabled_silent(self):
        out = io.StringIO()
        s = Sound(enabled=False, volume=3, output=out)
        s.beep(2)
        self.assertEqual(out.getvalue(), "")

    def test_zero_volume_silent(self):
        out = io.StringIO()
        s = Sound(enabled=True, volume=0, output=out)
        s.beep(2)
        self.assertEqual(out.getvalue(), "")

    def test_emits_bells(self):
        out = io.StringIO()
        s = Sound(enabled=True, volume=2, output=out)
        s.slide()
        s.illegal()
        s.win()
        # 1*2 + 2*2 + 3*2 = 12 bells
        self.assertEqual(out.getvalue().count("\a"), 12)


class I18nTest(unittest.TestCase):
    def test_zh(self):
        self.assertIn("华容道", t("zh", "title"))

    def test_en(self):
        self.assertIn("Puzzle", t("en", "title"))

    def test_format_kwargs(self):
        s = t("en", "moves", moves=42)
        self.assertEqual(s, "Moves: 42")

    def test_unknown_lang_falls_back(self):
        self.assertIsInstance(t("klingon", "title"), str)

    def test_missing_key_returns_key(self):
        self.assertEqual(t("en", "no_such_key_xyz"), "no_such_key_xyz")


if __name__ == "__main__":
    unittest.main()
