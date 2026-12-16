"""Audit actual compiled glyphs, independently of the outline registration code."""
import json
import sys
import unittest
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
    ("f", 170, 223, 0), ("gq", 490, 260, 0), ("j", 169, 308, 0),
    ("l", 130, 406, 0), ("ł", 177, 584, 0), ("sś", 105, 392, 0),
    ("t", 165, 247, 0), ("u", 127, 386, 0), ("v", 135, 354, .37),
    ("w", 130, 317, .27), ("xх", 183, 390, .71), ("yу", 135, 365, .36),
    ("zźż", 249, 265, .8), ("б", 500, 245, 0), ("д", 504, 267, 0),
    ("є", 109, 350, 0), ("ж", 441, 405, 0), ("з", 389, 402, 0),
    ("ий", 130, 354, 0), ("ї", 180, 307, 0), ("л", 470, 300, 0),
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
