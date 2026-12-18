"""Build the pilot from hand-drawn quadratic contours, without system fonts."""
from base64 import b64encode
from html import escape
from itertools import groupby
import json
from pathlib import Path
import re
import unicodedata

from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

from outlines import GLYPHS, CAP, X_HEIGHT
import family
from packages import package
import cyrillic
import symbols
import western
import terminal
import technical
import icons
from charset import GROUPS, REPERTOIRE
from operators import TOKENS, operator
from letters import shift
from kerning import kerning

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FAMILY = "Vydno Pilot"
VERSION = "0.017"

# Sidebearings in font units. The long feet of j and л need extra room.
MIN_BEARING = 44
LEFT_BEARINGS = {"e": 66, "е": 66, "Ł": 66, "ł": 66, "J": 66, "j": 80, "л": 80}


def compile_outline(data):
    pen = TTGlyphPen(None)
    # Each contour is tagged by role, so reflected paths keep the right winding.
    for sign, path in re.findall(r"([+-]?)(M[^Z]+Z)", data):
        measure = AreaPen(None)
        parse_path(path, measure)
        reverse = (measure.value > 0) != (sign == "-")
        parse_path(path, ReverseContourPen(pen) if reverse else pen)
    return pen.glyph()


def face_info(path):
    with TTFont(path) as font:
        ranges = []
        for _, group in groupby(enumerate(sorted(font.getBestCmap())),
                                key=lambda item: item[1] - item[0]):
            points = [code for _, code in group]
            ranges.append([points[0], points[-1]])
        axes = font["fvar"].axes if "fvar" in font else []
        variable = any(a.axisTag == "wght" and a.minValue <= 400 and a.maxValue >= 700
                       for a in axes)
        return dict(name=font["name"].getDebugName(4), file=path.relative_to(OUT).as_posix(),
                    coverage=ranges, variable=variable)


def build_catalog():
    """Group each reference family's style files into one comparison row."""
    catalog = []
    references = sorted(OUT.glob("reference/*/regular.ttf"),
                        key=lambda p: (not p.parent.name.startswith("roboto"), p))
    for kind, design in family.DESIGNS.items():
        folder = OUT / "family" / kind
        row = face_info(folder / f"Vydno{kind}-Variable.woff2")
        row.update(vydno=True, styles={})
        if design.italic:
            row["styles"]["italic"] = face_info(folder / f"Vydno{kind}-ItalicVariable.woff2")
        catalog.append(row)
    for path in [*sorted(OUT.glob("Vydno*.woff2")), *references]:
        row = face_info(path)
        row.update(vydno=path.parent == OUT, styles={})
        if not row["vydno"]:
            for key in ("italic", "bold", "bolditalic"):
                variant = path.with_name(key + ".ttf")
                if variant.exists():
                    info = face_info(variant)
                    if info["coverage"] == row["coverage"]:
                        del info["coverage"]
                    row["styles"][key] = info
        catalog.append(row)
    data = json.dumps(catalog, separators=(",", ":"))
    (OUT / "fonts.js").write_text(f"const catalog = {data};\n", encoding="utf-8", newline="\n")
    return catalog


def build_inventory(web):
    with TTFont(web) as font:
        mapped = font.getBestCmap()
        chars = REPERTOIRE | set(map(chr, mapped))
        data = dict(version=VERSION, groups=GROUPS, characters=[])
        for ch in sorted(chars):
            name = mapped.get(ord(ch))
            advance = font["hmtx"][name][0] if name else None
            data["characters"].append([ch, unicodedata.name(ch), advance])
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (OUT / "glyph-data.js").write_text(f"const inventory = {encoded};\n",
                                       encoding="utf-8", newline="\n")


def build():
    OUT.mkdir(exist_ok=True)
    license_text = (ROOT / "OFL.txt").read_text(encoding="utf-8")
    copyright_notice, terms = license_text.split("\n\n", 1)
    glyphs, metrics, cmap = {}, {}, {}
    fb = FontBuilder(1000, isTTF=True)
    for chars, (advance, path) in GLYPHS.items():
        name = ".notdef" if chars == ".notdef" else f"uni{ord(chars[0]):04X}"
        glyph = compile_outline(path)
        glyph.recalcBounds(glyphs)
        # Give projecting terminals room at text sizes. Keep symbol cells,
        # tabular figures and already generous sidebearings unchanged.
        if unicodedata.category(chars[0]) in ("Lu", "Ll"):
            base = unicodedata.normalize("NFD", chars[0])[0]
            left = max(0, LEFT_BEARINGS.get(base, MIN_BEARING) - glyph.xMin)
            right = max(0, (60 if base == "ł" else MIN_BEARING) - (advance - glyph.xMax))
            advance += left + right
            if left:
                glyph = compile_outline(shift(path, left))
                glyph.recalcBounds(glyphs)
        glyphs[name] = glyph
        metrics[name] = (advance, glyph.xMin)
        if name != ".notdef":
            for ch in chars:
                assert ord(ch) not in cmap
                cmap[ord(ch)] = name

    missing = REPERTOIRE - set(map(chr, cmap))
    if missing:
        raise ValueError(f"Missing characters: {ascii(sorted(missing))}")

    def alternate(name, advance, contour):
        glyph = compile_outline(contour)
        glyph.recalcBounds(glyphs)
        glyphs[name] = glyph
        metrics[name] = (advance, glyph.xMin)

    # Keep ordinary punctuation unchanged. Timer mode adds 0.04 em on each side.
    width, colon = GLYPHS[":"]
    alternate("colon.timer", width + 80, shift(colon, 40))
    # Keep the digit cell. Distinguish the code zero from O by proportion.
    cell, zero = GLYPHS["0"]
    alternate("zero.code", cell, shift(zero.split("+")[0], 74, sx=.76))
    alternate("zero.label", cell, shift(zero.split("+")[0], 45, sx=.85))
    alternate("three.label", cell, shift(GLYPHS["3"][1], 30, sx=.90))
    alternate("four.label", cell, """M355 0 V151 H38 V243 L335 720 H464 V250 H565 V151 H464 V0Z
        -M355 250 V561 L164 250Z""")
    rules = []
    for token in TOKENS:
        name = "op_" + "_".join(f"{ord(c):02X}" for c in token)
        alternate(name, *operator(token))
        sequence = " ".join(cmap[ord(c)] for c in token)
        rules.append(f"sub {sequence} by {name};")
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-250)
    fb.setupNameTable(dict(familyName=FAMILY, styleName="Regular",
                           uniqueFontIdentifier=f"{FAMILY} Regular {VERSION}",
                           fullName=FAMILY + " Regular", psName="VydnoPilot-Regular",
                           version="Version " + VERSION,
                           copyright=copyright_notice,
                           licenseDescription=terms,
                           licenseInfoURL="https://openfontlicense.org"))
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-250, sTypoLineGap=0,
                usWinAscent=900, usWinDescent=250, sxHeight=X_HEIGHT,
                sCapHeight=CAP, fsSelection=0x40, fsType=0)
    fb.setupPost()
    font = fb.font
    def group(chars):
        return " ".join(sorted({cmap[ord(c)] for c in chars}))

    addOpenTypeFeaturesFromString(font, f"""
        feature kern {{ {kerning(cmap)} }} kern;
        feature ss02 {{
            sub {cmap[48]} by zero.code;
            pos [zero.code {group("023456789BCDGOPQRSUo")}] -20;
            pos {cmap[ord("g")]} {cmap[ord("5")]} 24;
        }} ss02;
        feature ss03 {{
            pos [{group("0123456789")}] 80;
            pos {cmap[58]} <80 0 160 0>;
        }} ss03;
        feature ss04 {{
            sub {cmap[48]} by zero.label;
            sub {cmap[51]} by three.label;
            sub {cmap[52]} by four.label;
            pos [{group(" " + chr(160))}] 160;
        }} ss04;
        feature dlig {{ {" ".join(rules)} }} dlig;
        feature ss01 {{
            featureNames {{ name "Timer spacing"; }};
            sub {cmap[ord(":")]} by colon.timer;
        }} ss01;
    """)
    font.recalcTimestamp = False
    font["head"].created = font["head"].modified = 3880224000
    font["head"].fontRevision = float(VERSION)
    font.save(OUT / "VydnoPilot-Regular.ttf")
    font.flavor = "woff2"
    web = OUT / "VydnoPilot-Regular.woff2"
    font.save(web)
    family.generate(OUT, compile_outline, GLYPHS)
    package(OUT, VERSION)
    build_inventory(web)
    template = Path(__file__).with_name("specimen.html")
    page = template.read_text(encoding="utf-8")
    page = page.replace("@FONT@", b64encode(web.read_bytes()).decode())
    page = page.replace('"@CHARS@"', json.dumps("".join(map(chr, sorted(cmap))), ensure_ascii=False))
    page = page.replace("@VERSION@", VERSION)
    references = [dict(name=f["name"], file=f["file"]) for f in build_catalog() if f["file"] != web.name]
    page = page.replace("@REFERENCES@", json.dumps(references))
    page = page.replace("@OFL@", escape(license_text))
    (OUT / "OFL.txt").write_text(license_text, encoding="utf-8", newline="\n")
    (OUT / "Vydno.html").write_text(page, encoding="utf-8", newline="\n")

    print(f"{FAMILY} {VERSION} | {len(cmap)} code points | {len(glyphs)} glyphs")


if __name__ == "__main__":
    build()
