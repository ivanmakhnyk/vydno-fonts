from hashlib import sha256
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import ImageFont, features

OUT = Path(__file__).resolve().parents[1] / "outputs"
ROOT = OUT / "family"


class FamilyTests(unittest.TestCase):
    def test_pilot_reference(self):
        self.assertEqual(sha256((OUT/"VydnoPilot-Regular.ttf").read_bytes()).hexdigest(),
                         "a2cf8bb2b27a06e2fdedeff054e7d87d2249754e299c99a9e754b47a9fd273e2")

    def test_matrix(self):
        with TTFont(OUT/"VydnoPilot-Regular.ttf") as pilot:
            expected = pilot.getBestCmap()
        for kind in ("Sans", "UI", "HUD", "Mono"):
            folder = ROOT/kind
            files = list(folder.glob("*.ttf"))
            self.assertEqual(len(files), 10 if kind in ("Sans", "Mono") else 5)
            for path in files:
                for file in (path, path.with_suffix(".woff2")):
                    with self.subTest(file=file.name), TTFont(file) as font:
                        self.assertEqual(font.getBestCmap(), expected)
                        self.assertEqual(font["name"].getDebugName(16), "Vydno "+kind)
                        self.assertEqual(font["name"].getDebugName(5), "Version 0.050")
                        self.assertEqual(bool(font["head"].macStyle & 2), "Italic" in path.name)
                        self.assertEqual("fvar" in font, "Variable" in file.name)
                        if kind == "Mono":
                            for name, (advance, _) in font["hmtx"].metrics.items():
                                cells = name.count("_") if name.startswith("op_") else 1
                                self.assertEqual(advance, cells*640)

    def test_weight_interpolation(self):
        for path in ROOT.glob("*/*Variable.ttf"):
            with TTFont(path) as vf:
                axis, = vf["fvar"].axes
                self.assertEqual((axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue),
                                 ("wght", 400, 400, 700))
                shapes = set()
                for w, style in [(400, "Regular"), (500, "Medium"), (550, None),
                                 (600, "SemiBold"), (700, "Bold")]:
                    face = instantiateVariableFont(vf, {"wght": w}, static=True)
                    shapes.add(tuple(face["glyf"]["uni0048"].coordinates))
                    if style:
                        italic = "Italic" in path.name
                        label = (style if w != 400 or not italic else "") + ("Italic" if italic else "")
                        with TTFont(path.with_name("Vydno"+path.parent.name+"-"+label+".ttf")) as other:
                            self.assertEqual(other["OS/2"].usWeightClass, w)
                            self.assertEqual(other["hmtx"].metrics, face["hmtx"].metrics)
                            for ch in "HаБєЇą03":
                                name = face.getBestCmap()[ord(ch)]
                                face["glyf"][name].coordinates.toInt()
                                self.assertEqual(other["glyf"][name].coordinates, face["glyf"][name].coordinates)
                self.assertEqual(len(shapes), 5)

    @unittest.skipUnless(features.check("raqm"), "Requires RAQM")
    def test_columns(self):
        for file in (ROOT/"Mono").glob("*.ttf"):
            face = ImageFont.truetype(str(file), 1000)
            sample = "Ту AV -> === != 00:45"
            for tag in ("ss01", "ss02", "ss03", "ss04"):
                self.assertEqual(face.getlength(sample, features=[tag, "dlig"]), len(sample)*640)
