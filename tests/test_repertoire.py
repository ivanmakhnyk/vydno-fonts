"""Audit actual compiled glyphs, independently of the outline registration code."""
import json
import sys
import unittest
import unicodedata
from math import hypot
from pathlib import Path
from string import printable

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from charset import GROUPS, REPERTOIRE

PILOT = ROOT / "outputs/VydnoPilot-Regular.ttf"
LETTERS = set("".join(GROUPS[key] for key in ("Ukrainian", "English", "Polish")))

# (letters, x, y, angle correction). Each point lies in the body of a stroke,
# away from terminals, accents and joins. Diagonals use the slope dx/dy.
PROBES = [
    ("AĄА", 208, 410, .37), ("BDEFHKLMNPRĘŃВГҐЕКМНПРЬ", 135, 500, 0),
    ("IІЇ", 225, 500, 0), ("Є", 122, 465, 0),
    ("CĆGОÓOQС", 110, 363, 0), ("J", 377, 430, 0), ("Ł", 172, 570, 0),
    ("SŚ", 123, 520, 0), ("TТ", 310, 420, 0), ("U", 130, 437, 0),
    ("V", 161, 466, .35), ("W", 142, 480, .26), ("XХ", 210, 550, .69),
    ("Y", 323, 155, 0), ("ZŹŻ", 312, 360, .72),
    ("Б", 136, 530, 0), ("Д", 594, 408, 0), ("Ж", 533, 555, 0),
    ("З", 470, 529, 0), ("ИЙ", 142, 400, 0), ("Л", 589, 430, 0),
    ("У", 170, 546, .5), ("Ф", 100, 363, 0), ("ЦШЩ", 132, 454, 0),
    ("Ч", 546, 510, 0), ("Ю", 137, 497, 0), ("Я", 541, 490, 0),
    ("aąа", 451, 161, 0), ("bhikmnńprвгґікмпньр", 136, 182, 0),
    ("cćoóос", 108, 266, 0), ("d", 490, 376, 0), ("eęе", 111, 345, 0),
    ("f", 170, 223, 0), ("gq", 490, 260, 0), ("j", 244, 308, 0),
    ("l", 130, 406, 0), ("ł", 177, 584, 0), ("sś", 105, 392, 0),
    ("t", 165, 247, 0), ("u", 127, 386, 0), ("v", 135, 354, .37),
    ("w", 130, 317, .27), ("xх", 183, 390, .71), ("yу", 135, 365, .36),
    ("zźż", 249, 265, .8), ("б", 500, 245, 0), ("д", 504, 267, 0),
    ("є", 109, 350, 0), ("ж", 441, 405, 0), ("з", 389, 402, 0),
    ("ий", 130, 354, 0), ("ї", 180, 307, 0), ("л", 535, 300, 0),
    ("т", 254, 254, 0), ("ф", 104, 266, 0), ("цшщ", 134, 310, 0),
    ("ч", 445, 369, 0), ("ю", 137, 420, 0), ("я", 428, 369, 0),
]


def measure(face, ch, x, y, slope):
    strip = Image.new("L", (400, 1))
    ImageDraw.Draw(strip).text((200-x, y), ch, font=face, anchor="ls", fill=255)
    pixels = strip.tobytes()
    if pixels[200] < 128:
        return 0
    left = right = 200
    while left > 0 and pixels[left-1]:
        left -= 1
    while right < 399 and pixels[right+1]:
        right += 1
    return sum(pixels[left:right+1]) / (255 * hypot(1, slope))


class RepertoireChecks(unittest.TestCase):
    def test_complete_repertoire(self):
        self.assertEqual([len(set(GROUPS[k])) for k in ("Ukrainian", "English", "Polish")],
                         [66, 52, 64])
        self.assertTrue(set(printable[:95]) <= REPERTOIRE)
        for file in (PILOT, PILOT.with_suffix(".woff2")):
            with TTFont(file) as font:
                cmap = font.getBestCmap()
                self.assertEqual(set(map(chr, cmap)), REPERTOIRE)
                for code, name in cmap.items():
                    self.assertGreater(font.getGlyphID(name), 0)
                    self.assertEqual(bool(font["glyf"][name].numberOfContours),
                                     not chr(code).isspace(), name)

    def test_extensions(self):
        for start, end in [(0xA0, 0x180), (0x2500, 0x25A0)]:
            self.assertFalse(set(map(chr, range(start, end))) - REPERTOIRE)
        symbols = "ẞẀẂẄỲ▲▼◀▶●○◉◎◆◇★☆✓✕⚙⚡⏻⌂⌘⌥⇧⌫⏎⎋⇥♔♕♖♗♘♙♚♛♜♝♞♟"
        symbols += "∑∏∫∮∞√∛∜∀∃∄∈∉⊂⊃⊆⊇∧∨¬⊕⊗≈≡≠αβγδεθλμπσφω"
        self.assertFalse(set(symbols) - REPERTOIRE)

    def test_grid(self):
        face = ImageFont.truetype(str(PILOT), 1000)
        for ch in GROUPS["Box drawing"] + GROUPS["Block elements"]:
            self.assertEqual(face.getlength(ch), 614, ch)

        def cell(ch):
            image = Image.new("L", (614, 1150))
            ImageDraw.Draw(image).text((0, 900), ch, font=face, anchor="ls", fill=255)
            return image

        self.assertEqual(cell("█").getextrema(), (255, 255))
        for corner, horizontal, vertical in [("┌", "─", "│"), ("┏", "━", "┃"), ("╔", "═", "║")]:
            right = cell(corner).crop((613, 0, 614, 1150))
            bottom = cell(corner).crop((0, 1149, 614, 1150))
            self.assertIsNotNone(right.getbbox())
            self.assertIsNotNone(bottom.getbbox())
            self.assertEqual(right, cell(horizontal).crop((0, 0, 1, 1150)))
            self.assertEqual(bottom, cell(vertical).crop((0, 0, 614, 1)))

    def test_timer_alternate(self):
        for file in (PILOT, PILOT.with_suffix(".woff2")):
            with TTFont(file) as font:
                table = font["GSUB"].table
                features = {r.FeatureTag: r.Feature for r in table.FeatureList.FeatureRecord}
                feature = features["ss01"]
                self.assertEqual(font["name"].getDebugName(feature.FeatureParams.UINameID),
                                 "Timer spacing")
                index, = feature.LookupListIndex
                sub, = table.LookupList.Lookup[index].SubTable
                colon = font.getBestCmap()[ord(":")]
                self.assertEqual(set(sub.mapping), {colon})
                timer = sub.mapping[colon]
                self.assertNotIn(timer, font.getBestCmap().values())
                self.assertEqual(font["hmtx"][colon][0], 295)
                self.assertEqual(font["hmtx"][timer][0], 375)
                shifted = [(x + 40, y) for x, y in font["glyf"][colon].coordinates]
                self.assertEqual(list(font["glyf"][timer].coordinates), shifted)

    def test_operator_ligatures(self):
        tokens = "!= == === !== <= >= => -> <- <-> :: ++ -- && || ?? ?. ** // /* */".split()
        for file in (PILOT, PILOT.with_suffix(".woff2")):
            with TTFont(file) as font:
                cmap = font.getBestCmap()
                widths = font["hmtx"]
                table = font["GSUB"].table
                features = {r.FeatureTag: r.Feature for r in table.FeatureList.FeatureRecord}
                self.assertEqual(set(features), {"dlig", "ss01", "ss02", "ss04"})
                rules = {}
                for index in features["dlig"].LookupListIndex:
                    for sub in table.LookupList.Lookup[index].SubTable:
                        for first, forms in sub.ligatures.items():
                            for form in forms:
                                rules[(first, *form.Component)] = form.LigGlyph
                for token in tokens:
                    parts = tuple(cmap[ord(ch)] for ch in token)
                    self.assertEqual(widths[rules[parts]][0], sum(widths[g][0] for g in parts))

    def test_latin_strokes(self):
        face = ImageFont.truetype(str(PILOT), 1000)
        probes = {ch: (x, y, slope) for chars, x, y, slope in PROBES for ch in chars}
        for ch in REPERTOIRE - LETTERS:
            parts = unicodedata.normalize("NFD", ch)
            if len(parts) != 2 or parts[0] not in probes:
                continue
            x, y, slope = probes[parts[0]]
            if parts[0] in "ij" and ch != "į":
                x += 60
            with self.subTest(letter=ascii(ch)):
                self.assertAlmostEqual(measure(face, ch, x, y, slope),
                                       114 if ch.isupper() else 109, delta=13)

    def test_inventory(self):
        js = (ROOT / "outputs/glyph-data.js").read_text(encoding="utf-8")
        data = json.loads(js.removeprefix("const inventory = ").strip().removesuffix(";"))
        self.assertEqual(data["groups"], GROUPS)
        with TTFont(PILOT.with_suffix(".woff2")) as font:
            mapped = font.getBestCmap()
            self.assertEqual(len(data["characters"]), len(mapped))
            self.assertEqual({c for c, _, _ in data["characters"]}, REPERTOIRE)
            for ch, name, width in data["characters"]:
                self.assertTrue(name)
                self.assertEqual(width, font["hmtx"][mapped[ord(ch)]][0])

    def test_letter_strokes(self):
        face = ImageFont.truetype(str(PILOT), 1000)
        checked = set()
        for chars, x, y, slope in PROBES:
            for ch in chars:
                checked.add(ch)
                with self.subTest(letter=ascii(ch)):
                    width = measure(face, ch, x, y, slope)
                    target = 114 if ch.isupper() else 109
                    self.assertAlmostEqual(width, target, delta=13)
        self.assertEqual(checked, LETTERS)
