"""Parametric Vydno family masters. All coordinates use 1000 units per em."""
from dataclasses import dataclass
from math import hypot, radians, tan
from unicodedata import normalize

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont
from fontTools.varLib import build
from fontTools.varLib.instancer import instantiateVariableFont

VERSION = "0.050"
WEIGHTS = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}


@dataclass(frozen=True)
class Design:
    width: float
    xheight: int
    tracking: int
    space: int
    italic: bool = False
    cell: int = 0


DESIGNS = {
    "Sans": Design(1, 532, 6, 340, True),
    "UI": Design(.94, 550, 0, 325),
    "HUD": Design(1.02, 562, 32, 400),
    "Mono": Design(1, 544, 0, 640, True, 640),
}


def normals(points):
    """Offset toward the left of each directed edge, including reversed counters."""
    edges = []
    for (x, y), (a, b) in zip(points, points[1:] + points[:1]):
        length = hypot(a-x, b-y) or 1
        edges.append(((y-b)/length, (a-x)/length))
    for (x, y), (a, b) in zip(edges[-1:] + edges[:-1], edges):
        # Limit the miter at narrow joins such as the central vertex of W.
        scale = max(.82, 1 + x*a + y*b)
        yield (x+a)/scale, (y+b)/scale


def names(font, kind, weight, italic, variable=False):
    family = "Vydno " + kind
    suffix = "Italic" if italic else ""
    style = (WEIGHTS[weight] if weight != 400 or not italic else "") + suffix
    stem = family.replace(" ", "") + ("VF" if variable else "")
    legacy = family + (" " + WEIGHTS[weight] if weight in (500, 600) else "")
    label = style.replace("Italic", " Italic").strip()
    sub = ("Bold " if weight == 700 else "") + suffix
    table = font["name"]
    for key, value in {1: legacy, 2: sub.strip() or "Regular",
                       3: f"{stem}-{style}-{VERSION}", 4: family+" "+label,
                       5: "Version "+VERSION, 6: stem+"-"+style,
                       16: family, 17: label}.items():
        table.removeNames(nameID=key)
        for platform, encoding, lang in [(3, 1, 1033), (1, 0, 0)]:
            table.setName(value, key, platform, encoding, lang)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    os2.fsSelection = int(italic) | (32 if weight == 700 else 64 if not italic else 0)
    font["head"].macStyle = 2*int(italic) + int(weight == 700)
    font["head"].fontRevision = float(VERSION)
    font["post"].italicAngle = -10 if italic else 0
    font["hhea"].caretSlopeRise = 1000 if italic else 1
    font["hhea"].caretSlopeRun = 176 if italic else 0


def master(source, kind, weight, italic, compile_outline, glyphs):
    spec = DESIGNS[kind]
    font = TTFont(source, recalcTimestamp=False)
    glyf = font["glyf"]
    metrics = font["hmtx"]
    chars = {name: chr(cp) for cp, name in font.getBestCmap().items()}
    if spec.cell:
        del font["GPOS"]  # fixed advances even with optional profiles enabled
        font["post"].isFixedPitch = 1
        font["OS/2"].panose.bProportion = 9
    if italic:
        # Keep the accent contours of precomposed vowels.
        roman = glyphs["aа"][1]
        cursive = glyphs["d"][1].replace("436 770", "436 532")
        for letters, (_, path) in glyphs.items():
            if roman in path:
                key = font.getBestCmap()[ord(letters[0])]
                glyf[key] = compile_outline(path.replace(roman, cursive))
                glyf[key].recalcBounds(glyf)
    strength = (weight-400)/300
    for name in font.getGlyphOrder():
        g = glyf[name]
        ch = chars.get(name, "")
        old = metrics[name][0]
        cells = name.count("_") if name.startswith("op_") else 1
        box = bool(ch and 0x2500 <= ord(ch) <= 0x259f)
        if not g.numberOfContours:
            metrics[name] = (spec.cell or (spec.space if ch in (" ", "\xa0") else old), 0)
            continue
        sx = spec.width
        if spec.cell:
            advance = spec.cell*cells
            sx = advance/old if box or cells > 1 else min(1.12, (advance-104)/(g.xMax-g.xMin or 1))
        elif box:
            advance, sx = old, 1
        else:
            advance = round(old*sx) + spec.tracking*cells + round(38*strength)*cells
        center = (g.xMin+g.xMax)/2 if spec.cell and not box else old/2
        # Projecting feet and Polish marks need extra clearance at small sizes.
        base = normalize("NFD", ch)[:1]
        if spec.cell and ch in ("Л", "л", "Ł", "Ф", "5"):
            sx = min(sx, (advance-166)/(g.xMax-g.xMin))
        elif not spec.cell and (ch == "Л" or
                (kind == "UI" and base in ("Я", "л", "e", "е", "Ł", "A"))):
            advance += 40
            center -= 20/sx
        lower = normalize("NFD", ch)[:1].islower()
        growth = spec.xheight - 532 if lower else 0
        # Keep dense symbols, diacritics and joining terminal graphics open.
        radius = 0 if box else (20 if ch.isalnum() or name.endswith((".label", ".code")) else 11)
        start = 0
        for end in g.endPtsOfContours:
            pts = list(g.coordinates[start:end+1])
            r = radius*strength
            if min(y for x, y in pts) >= 545 or len(pts) <= 3:
                r *= .45
            for i, ((x, y), (dx, dy)) in enumerate(zip(pts, normals(pts)), start):
                # Raise the lowercase body, tapering to zero at the ascender.
                rise = growth*max(0, min(y/532, (900-y)/368))
                yy = y + rise + dy*r*.78
                xx = (x-center)*sx + advance/2 + dx*r
                if italic and not box:
                    xx += (yy-320)*tan(radians(10))
                g.coordinates[i] = round(xx), round(yy)
            start = end+1
        g.recalcBounds(glyf)
        metrics[name] = advance, g.xMin
    font["OS/2"].sxHeight = spec.xheight
    font["OS/2"].usWinAscent = max(900, max(glyf[n].yMax for n in chars if glyf[n].numberOfContours)+20)
    font["OS/2"].usWinDescent = max(250, -min(glyf[n].yMin for n in chars if glyf[n].numberOfContours)+20)
    font["OS/2"].recalcAvgCharWidth(font)
    names(font, kind, weight, italic)
    return font


def save(font, base):
    font.recalcTimestamp = False
    font.flavor = None
    font.save(base.with_suffix(".ttf"))
    font.flavor = "woff2"
    font.save(base.with_suffix(".woff2"))
    font.flavor = None


def generate(out, compile_outline, glyphs):
    for kind, design in DESIGNS.items():
        folder = out/"family"/kind
        folder.mkdir(parents=True, exist_ok=True)
        (folder/"OFL.txt").write_bytes((out.parent/"OFL.txt").read_bytes())
        for italic in range(1+design.italic):
            suffix = "Italic" if italic else ""
            doc = DesignSpaceDocument()
            doc.addAxisDescriptor(name="Weight", tag="wght", minimum=400, default=400, maximum=700)
            for weight, style in WEIGHTS.items():
                location = {"Weight": weight}
                if weight in (400, 700):
                    font = master(out/"VydnoPilot-Regular.ttf", kind, weight, italic, compile_outline, glyphs)
                    doc.addSourceDescriptor(name=style, font=font, location=location)
                label = (style if weight != 400 or not italic else "") + suffix
                doc.addInstanceDescriptor(name=label, styleName=label, location=location)
            vf, _, _ = build(doc)
            names(vf, kind, 400, italic, True)
            stem = "Vydno"+kind+"-"
            save(vf, folder/(stem+suffix+"Variable"))
            for weight, style in WEIGHTS.items():
                face = instantiateVariableFont(vf, {"wght": weight}, static=True)
                names(face, kind, weight, italic)
                label = (style if weight != 400 or not italic else "") + suffix
                save(face, folder/(stem+label))
            print(kind, suffix or "Roman", flush=True)
