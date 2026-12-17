"""Exercise the shared benchmark without requiring any external model."""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))
import local_ocr
import ocr_models


class LocalOCRChecks(unittest.TestCase):
    def test_ukrainian_policy(self):
        from scoring import accepted
        self.assertTrue(accepted("ukr", "Ґанок і грати", "Ганок і ґрати"))
        self.assertTrue(accepted("ukr-check", "г", "ґ"))
        for expected, read in [("Ґ", "г"), ("Ї", "І"), ("ґрати", "гпати"), ("г", "")]:
            self.assertFalse(accepted("ukr", expected, read))
        self.assertFalse(accepted("codes", "г", "ґ"))

    def test_adjusted_report(self):
        cases = [("a", "Pilot", "ukr", 16, "clean", "Ґґ"),
                 ("b", "Pilot", "ukr", 16, "clean", "ґї")]
        with TemporaryDirectory() as tmp, patch("builtins.print"):
            folder = Path(tmp)
            (folder / "test.json").write_text(json.dumps({"a":"Гг", "b":"гі"}))
            local_ocr.report(cases, ["test"], folder, folder)
            with (folder / "summary.csv").open(encoding="utf-8") as file:
                summary, = csv.DictReader(file)
            self.assertEqual((summary["exact"], summary["accepted"]), ("0", "1"))
            self.assertEqual((summary["cer"], summary["adjusted_cer"]), ("1.0", "0.25"))

    def test_distance(self):
        for target, read, edits in [("Ґанок", "Ганок", 1), ("Ї", "ї", 1),
                                    ("00:17", "0017", 1), ("0Oo", "", 3),
                                    ("Київ", "Ки їв", 1), ("1Il", "1Il", 0)]:
            self.assertEqual(local_ocr.distance(target, read), edits)
            self.assertEqual(local_ocr.distance(read, target), edits)

    def test_render(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            font = ROOT / "outputs/VydnoPilot-Regular.ttf"
            cases = local_ocr.render(folder, [font], ["clean", "small", "blur"])
            self.assertEqual(len(cases), 336)
            self.assertEqual({key for key, *_ in cases}, {p.stem for p in folder.glob("*.png")})
            for key, _, group, *_ in cases:
                self.assertEqual(key.startswith("ukr-"), group == "ukr")

    def test_paired_results(self):
        cases = [("a", "Pilot", "codes", 16, "clean", "I"),
                 ("b", "Pilot", "codes", 16, "clean", "1Il")]
        with TemporaryDirectory() as tmp, patch("builtins.print"):
            folder = Path(tmp)
            result = folder / "test.json"
            result.write_text('{"a":"I"}')
            with self.assertRaises(ValueError):
                local_ocr.report(cases, ["test"], folder, folder)
            result.write_text(json.dumps({"b": "", "a": "I"}))
            local_ocr.report(cases, ["test"], folder, folder)
            with (folder / "summary.csv").open(encoding="utf-8") as file:
                summary, = csv.DictReader(file)
            self.assertEqual(summary["exact"], "1")
            self.assertEqual(summary["cer"], "0.75")

    def test_offline_verification(self):
        with TemporaryDirectory() as tmp, patch.object(ocr_models, "MODELS", Path(tmp)), \
                patch.object(ocr_models, "download") as download:
            with self.assertRaises(RuntimeError):
                ocr_models.verify()
            download.assert_not_called()
