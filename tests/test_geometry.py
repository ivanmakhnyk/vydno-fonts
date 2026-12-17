"""Numerical checks for the optional shape analysis suite."""
import csv
from importlib.util import find_spec
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import features

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))
AVAILABLE = all(find_spec(dep) for dep in ("numpy", "scipy", "skimage"))
if AVAILABLE:
    import numpy as np
    import geometry as geo


@unittest.skipUnless(AVAILABLE, "Install bench/requirements-geometry.txt")
class GeometryChecks(unittest.TestCase):
    def test_overlap_and_empty_masks(self):
        masks = np.array([[[1, 1, 0]], [[0, 1, 1]], [[0, 0, 0]]], dtype=bool)
        result = geo.matrix(masks)
        np.testing.assert_allclose(result, result.T, equal_nan=True)
        self.assertAlmostEqual(result[0, 1], 1/3)
        self.assertEqual(result[1, 1], 1)
        self.assertTrue(np.isnan(result[2]).all())

    def test_ssim_and_hausdorff(self):
        a = np.zeros((8, 8), dtype=np.uint8)
        b = a.copy()
        a[1, 2] = b[4, 6] = 255
        self.assertEqual(geo.detail(a, a, 128), (1, 0))
        similarity, distance = geo.detail(a, b, 128)
        self.assertLess(similarity, 1)
        self.assertEqual(distance, 5)
        self.assertEqual(geo.detail(a, b, 128), geo.detail(b, a, 128))
        self.assertIsNone(geo.detail(a, b*0, 128)[1])

    def test_baseline_and_fringes(self):
        a = np.array([[230, 15]], dtype=np.uint8)
        b = np.array([[20, 230]], dtype=np.uint8)
        gray = geo.centered([(a, 0, -4, 4), (b, 1, -4, 3), (b, 1, -3, 3)], 128)
        scores = geo.matrix(gray >= 128)
        self.assertEqual(scores[0, 1], 1)
        self.assertEqual(scores[0, 2], 0)

    def test_parts_and_counters(self):
        ring = np.ones((5, 5), dtype=bool)
        ring[1:4, 1:4] = False
        self.assertEqual(geo.topology(ring), (1, 1))
        ring[2, 2] = True
        self.assertEqual(geo.topology(ring), (2, 1))
        self.assertEqual(geo.topology(np.eye(4, dtype=bool)), (1, 0))

    def test_spacing(self):
        a = np.full((2, 2), 255, dtype=np.uint8)
        left = (a, 0, -2, 3)
        for x in (1, 2, 3, 6):
            self.assertEqual(geo.row_gap(left, (a, x, -2, 3), 128), x-2)
        self.assertIsNone(geo.row_gap(left, (a, 0, 0, 3), 128))

    def test_contact_classification(self):
        pixel = np.array([[255]], dtype=np.uint8)
        glyphs = {c: (pixel, 0, 0, 1) for c in "rn"}
        for image, expected in [(np.full((1, 2), 255, dtype=np.uint8), "edge"),
                                (np.eye(2, dtype=np.uint8)*255, "diagonal")]:
            with patch.object(geo, "spacing_pairs", return_value=["rn"]), \
                    patch.object(geo, "raster", return_value=(image, 0, 0, 2)):
                rows, n = geo.spacing(None, glyphs, {"r": (1, 0), "n": (1, 0)},
                                      128, unittest.mock.Mock(), {})
                self.assertEqual(n, 1)
                self.assertEqual(rows[0][-1], expected)

    @unittest.skipUnless(features.check("raqm"), "Requires RAQM")
    def test_pilot_small_size_separation(self):
        pairs = "AA АА VV ТТ тт уу ff 44 8B 5S 2/ Ту Уд РА Гр Т. Г. To Tó Тї Гї Tï Tö Tō".split()
        for px in (12, 16, 20, 28):
            font = geo.ImageFont.truetype(str(geo.FONTS[0]), px)
            for pair in pairs:
                with self.subTest(px=px, pair=pair):
                    image = geo.raster(font, pair)[0]
                    expected = sum(geo.topology(geo.raster(font, c)[0] >= 128)[0] for c in pair)
                    self.assertEqual(geo.topology(image >= 128)[0], expected)

    @unittest.skipUnless(features.check("raqm"), "Requires RAQM")
    def test_report_for_subset(self):
        with TemporaryDirectory() as tmp, patch.object(geo, "REPERTOIRE", set("AАrnmcIdlГҐ 漢")):
            out = Path(tmp)
            data = geo.analyze(geo.FONTS[0], out, [16], 128, 1)
            self.assertEqual(data["missing"], 1)
            self.assertNotIn("漢", data["chars"])
            page = data["results"][0]
            classes = {(a, b): k for a,b,k,*_ in page["pairs"]}
            self.assertEqual(classes["A", "А"], "shared")
            self.assertEqual(classes["rn", "m"], "sequence")
            self.assertEqual(classes["cl", "d"], "sequence")
            self.assertEqual(classes["Г", "Ґ"], "watch")
            with (out / "16/spacing.csv").open(encoding="utf-8-sig") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), page["tested"])
            self.assertIn("rn", {r["pair"] for r in rows})
