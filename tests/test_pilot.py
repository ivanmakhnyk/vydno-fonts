import base64
import json
from html import escape
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, features

OUT = Path(__file__).resolve().parents[1] / "outputs"
TTF = OUT / "VydnoPilot-Regular.ttf"
WOFF = TTF.with_suffix(".woff2")
REQUIRED = " +-./0123456789:BHIOPVacdilnoxyІВНОРЧадикносухії"


class PilotChecks(unittest.TestCase):
    @unittest.skipUnless(features.check("raqm"), "Requires RAQM")
    def test_optional_profiles(self):
        face = ImageFont.truetype(str(TTF), 1000)
        self.assertEqual(face.getlength("0", features=["ss02"]), 594)
        self.assertEqual(face.getlength("0"), 614)
        regular = face.getmask("0", mode="L")
        code = face.getmask("0", mode="L", features=["ss02"])
        self.assertLess(code.getbbox()[2]-code.getbbox()[0], regular.getbbox()[2]-regular.getbbox()[0])
        label = face.getmask("0", mode="L", features=["ss04"]).getbbox()
        self.assertLess(code.getbbox()[2]-code.getbbox()[0], label[2]-label[0])
        def ink(digit, tags):
            mask = face.getmask(digit, features=tags)
            return bytes(mask.crop(mask.getbbox()))

        for digit in "123456789":
            default = ink(digit, [])
            self.assertEqual(face.getlength(digit, features=["ss04"]), 614)
            self.assertEqual(ink(digit, ["ss04"]) != default, digit in "34")
            for tag in ["ss02", "ss03"]:
                self.assertEqual(ink(digit, [tag]), default)
        self.assertEqual(face.getlength("0", features=["ss04"]), 614)
        self.assertEqual(regular.getbbox(), face.getmask("0", mode="L", features=["ss03"]).getbbox())
        for sample, tag, change in [("B88B", "ss02", -80), ("1Il", "ss02", 0),
                                    ("12:56", "ss03", 480), ("А Б", "ss04", 160),
                                    ("А\u00a0Б", "ss04", 160), ("А\u202fБ", "ss04", 0)]:
            self.assertEqual(face.getlength(sample, features=[tag]) - face.getlength(sample), change)

    def test_spaces(self):
        for path in (TTF, WOFF):
            with TTFont(path) as font:
                cmap = font.getBestCmap()
                self.assertEqual([font["hmtx"][cmap[c]][0] for c in (32, 160, 8239)],
                                 [320, 320, 225])

    def test_playground_catalog(self):
        data = (OUT / "fonts.js").read_text(encoding="utf-8")
        catalog = json.loads(data.removeprefix("const catalog = ").strip().removesuffix(";"))
        self.assertEqual({row["file"] for row in catalog if row["vydno"]},
                         {file.relative_to(OUT).as_posix() for file in
                          [*OUT.glob("Vydno*.woff2"), *OUT.glob("family/*/*-Variable.woff2")]})
        references = [row["file"] for row in catalog if not row["vydno"]]
        self.assertEqual(references[0], "reference/roboto/regular.ttf")
        for family in ("roboto", "robotomono", "robotocondensed", "inter", "ptsans", "ibmplexmono"):
            self.assertIn(f"reference/{family}/regular.ttf", references)
        for row in catalog:
            path = OUT / row["file"]
            self.assertTrue(path.with_name("OFL.txt").is_file())
            with TTFont(path) as font:
                self.assertEqual(row["name"], font["name"].getDebugName(4))
                points = {p for start, end in row["coverage"] for p in range(start, end + 1)}
                self.assertEqual(points, set(font.getBestCmap()))

    def test_reference_styles(self):
        data = (OUT / "fonts.js").read_text(encoding="utf-8")
        for row in json.loads(data.removeprefix("const catalog = ").strip().removesuffix(";")):
            if row["vydno"]:
                continue
            for key in ("italic", "bold", "bolditalic"):
                base = row["styles"]["italic"] if "italic" in key else row
                face = row["styles"].get(key, base)
                with TTFont(OUT / face["file"]) as font:
                    self.assertEqual(bool(font["head"].macStyle & 2), "italic" in key)
                    if "bold" in key:
                        self.assertTrue(face["variable"] or font["OS/2"].usWeightClass == 700)
                    ranges = face.get("coverage", row["coverage"])
                    self.assertEqual({n for a,b in ranges for n in range(a,b+1)}, set(font.getBestCmap()))

    def test_font_license(self):
        license_text = (OUT.parent / "OFL.txt").read_text(encoding="utf-8")
        notice, terms = license_text.split("\n\n", 1)
        self.assertIn("SIL OPEN FONT LICENSE Version 1.1", terms)
        self.assertEqual((OUT / "OFL.txt").read_text(encoding="utf-8"), license_text)
        self.assertIn(escape(license_text), (OUT / "Vydno.html").read_text(encoding="utf-8"))
        for file in (TTF, WOFF):
            with self.subTest(format=file.suffix), TTFont(file) as font:
                self.assertEqual(font["name"].getDebugName(0), notice)
                self.assertEqual(font["name"].getDebugName(13), terms)
                self.assertEqual(font["name"].getDebugName(14), "https://openfontlicense.org")
                self.assertEqual(font["OS/2"].fsType, 0)

    def test_coverage_and_dimensions(self):
        for file in (TTF, WOFF):
            with self.subTest(format=file.suffix), TTFont(file) as font:
                cmap = font.getBestCmap()
                self.assertTrue(set(map(ord, REQUIRED + "АаБбВвГгДдЖжЗзІі")) <= cmap.keys())
                self.assertEqual(font.getGlyphOrder()[0], ".notdef")
                self.assertEqual(font["name"].getDebugName(1), "Vydno Pilot")
                for code, name in cmap.items():
                    glyph = font["glyf"][name]
                    if chr(code).isspace():
                        self.assertEqual(glyph.numberOfContours, 0)
                        continue
                    self.assertGreater(glyph.numberOfContours, 0)
                    width, left = font["hmtx"][name]
                    self.assertGreaterEqual(left, 0, name)
                    self.assertLessEqual(glyph.xMax, width, name)
                    self.assertGreaterEqual(glyph.yMin, font["hhea"].descent)
                    self.assertLessEqual(glyph.yMax, font["hhea"].ascent)
                widths = {font["hmtx"][cmap[ord(d)]][0] for d in "0123456789"}
                self.assertEqual(len(widths), 1)

    def test_cyrillic_stem_weights(self):
        # Measure straight verticals in font units, away from joins and crossbars.
        face = ImageFont.truetype(str(TTF), 1000)
        for ch, height, x, expected in [
            ("Б", 520, 134, 115), ("В", 520, 134, 114), ("Г", 520, 134, 115),
            ("Д", 520, 600, 115), ("Ж", 540, 533, 114), ("І", 520, 223, 114),
            ("в", 370, 134, 108), ("г", 370, 134, 109), ("д", 370, 500, 109),
            ("ж", 390, 440, 107), ("і", 370, 134, 109),
        ]:
            with self.subTest(letter=ch):
                strip = Image.new("L", (180, 1))
                ImageDraw.Draw(strip).text((90-x, height), ch, font=face, anchor="ls", fill=255)
                self.assertAlmostEqual(sum(strip.tobytes()) / 255, expected, delta=1)

    def test_matching_web_outlines(self):
        with TTFont(TTF) as desktop, TTFont(WOFF) as web:
            self.assertEqual(desktop.getBestCmap(), web.getBestCmap())
            self.assertEqual(desktop["hmtx"].metrics, web["hmtx"].metrics)
            for name in desktop.getGlyphOrder():
                for field in ("coordinates", "endPtsOfContours", "flags"):
                    self.assertEqual(getattr(desktop["glyf"][name], field, None),
                                     getattr(web["glyf"][name], field, None), name)

    def test_small_rasters(self):
        for size in (12, 16, 20, 28):
            font = ImageFont.truetype(str(TTF), size)
            for group in ("0123456789", "0Oo", "1lIi", "іїІЇ", "8B", "5S"):
                masks = [font.getmask(c, mode="L") for c in group]
                self.assertTrue(all(m.getbbox() for m in masks))
                self.assertEqual(len({(m.size, bytes(m)) for m in masks}), len(group))

    def test_letter_margins_and_kerning_table(self):
        for path in (TTF, WOFF):
            with TTFont(path) as font:
                tags = {r.FeatureTag for r in font["GPOS"].table.FeatureList.FeatureRecord}
                self.assertIn("kern", tags)
                cmap = font.getBestCmap()
                for ch in "AĄАVWTТУуyтfлjŁł":
                    name = cmap[ord(ch)]
                    width, left = font["hmtx"][name]
                    self.assertGreaterEqual(left, 44, ch)
                    self.assertGreaterEqual(width - font["glyf"][name].xMax, 44, ch)

    @unittest.skipUnless(features.check("raqm"), "Requires RAQM")
    def test_class_kerning(self):
        face = ImageFont.truetype(str(TTF), 1000)
        with TTFont(TTF) as font:
            cmap = font.getBestCmap()
            def gap(pair):
                a, b = [font["glyf"][cmap[ord(c)]] for c in pair]
                return face.getlength(pair) - face.getlength(pair[1]) - a.xMax + b.xMin

            for pair, low, high in [
                ("Ту", 25, 40), ("Уд", 25, 40), ("РА", 35, 50),
                ("Гр", 60, 80), ("Т.", 20, 50), ("Г.", 20, 50), ("Tó", 27, 31),
            ]:
                self.assertTrue(low <= gap(pair) <= high, (pair, gap(pair)))
            self.assertEqual(gap("To"), gap("Tó"))
            for first in "ТГУРTVWYP":
                for mark in ".,":
                    self.assertLess(gap(first + mark), 50)
            for pair in ("Tö", "Tō", "Tę", "Уг", "Уґ", "Уа", "Ур"):
                self.assertLess(face.getlength(pair), face.getlength(pair, features=["-kern"]), pair)

    @unittest.skipUnless(features.check("raqm"), "Requires RAQM")
    def test_pair_adjustments_preserve_timer_widths(self):
        face = ImageFont.truetype(str(TTF), 100)
        for pair in ("AV", "VA", "TA", "ТА", "То", "АУ"):
            self.assertLess(face.getlength(pair), face.getlength(pair, features=["-kern"]), pair)
        self.assertGreater(face.getlength("2/"), face.getlength("2/", features=["-kern"]))
        for text in ("AA", "АА", "VV", "ТТ", "55:38", "0123456789"):
            self.assertEqual(face.getlength(text), face.getlength(text, features=["-kern"]), text)

    def test_yi_dots(self):
        with TTFont(TTF) as font:
            glyph = font["glyf"][font.getBestCmap()[ord("Ї")]]
            stem, left, right = glyph.endPtsOfContours
            dots = [glyph.coordinates[stem+1:left+1], glyph.coordinates[left+1:right+1]]
            self.assertEqual(min(x for x, y in dots[1]) - max(x for x, y in dots[0]), 108)
            for dot in dots:
                self.assertEqual(min(y for x, y in dot), 780)
                self.assertEqual(max(y for x, y in dot), 900)

    def test_offline_specimen(self):
        page = (OUT / "Vydno.html").read_text(encoding="utf-8")
        self.assertIn(base64.b64encode(WOFF.read_bytes()).decode(), page)
        with TTFont(TTF) as font:
            self.assertIn(json.dumps("".join(map(chr, sorted(font.getBestCmap()))), ensure_ascii=False), page)
