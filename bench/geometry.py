"""Analyze glyphs and shaped text without an OCR model or system fallback."""
import argparse
from base64 import b64encode
import csv
from itertools import combinations, product
import json
from pathlib import Path
import sys
import unicodedata as ud

from fontTools.ttLib import TTFont
import numpy as np
from PIL import Image, ImageFont, features
from scipy import ndimage
from skimage.metrics import hausdorff_distance, structural_similarity

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from charset import GROUPS, REPERTOIRE
from kerning import RULES

FONTS = [ROOT / "outputs/VydnoPilot-Regular.ttf", ROOT / "outputs/reference/roboto/regular.ttf"]
WATCH = ("0OoОо", "1IlіІi", "5S", "8BВ", "6G", "2Z", "ГҐ", "гґ", "ІЇ", "ії", "ий", "ИЙ",
         ":;.,", "З3", "Ч4", "нп", "гп", "vw", "qg", "cеe", "9g", "0Q")
JOINS = {"rn": "m", "cl": "d", "vv": "w", "nn": "m", "ri": "n", "li": "h", "Il": "H",
         "II": "П", "іі": "ї", "гг": "п", "00": "∞"}
EXTRA = "0O O0 0o o0 1I I1 l1 1l lI 8B B8 5S S5 AV VA To Ta Wa Yo LT fi fl ff tt Ки иї їв ві ів ґр гр ра ат ти ІЇ Її ії АУ ТА".split()
LAYOUT = ["-liga", "-clig", "-dlig"]
EIGHT = np.ones((3, 3), dtype=bool)


def raster(face, text):
    """Return tight grayscale ink, its baseline-relative origin and shaped advance."""
    mask, (x, y) = face.getmask2(text, mode="L", anchor="ls", features=LAYOUT)
    advance = face.getlength(text, features=LAYOUT)
    box = mask.getbbox()
    if not box:
        return np.zeros((1, 1), np.uint8), 0, 0, advance
    l, t, r, b = box
    pixels = np.frombuffer(bytes(mask), dtype=np.uint8).reshape(mask.size[::-1])
    return pixels[t:b, l:r].copy(), x+l, y+t, advance


def topology(ink):
    """Eight-connected foreground and four-connected enclosed background."""
    components = ndimage.label(ink, EIGHT)[1]
    holes = ndimage.label(~np.pad(ink, 1))[1] - 1
    return components, holes


def pivot(image, threshold):
    """Use thresholded ink so a faint fringe cannot displace a one-pixel stem."""
    columns = np.flatnonzero((image >= threshold).any(axis=0))
    return (int(columns[0]) + int(columns[-1]) + 1)//2 if len(columns) else image.shape[1]//2


def centered(items, threshold):
    top = min(y for im, x, y, adv in items)
    bottom = max(y+len(im) for im, x, y, adv in items)
    centers = [pivot(im, threshold) for im, x, y, adv in items]
    left_pad = max(centers)
    width = left_pad + max(item[0].shape[1]-c for item,c in zip(items, centers))
    canvas = np.zeros((len(items), bottom-top, width), dtype=np.uint8)
    for plane, (im, _, y, _), origin in zip(canvas, items, centers):
        left = left_pad - origin
        plane[y-top:y-top+len(im), left:left+im.shape[1]] = im
    return canvas


def matrix(masks):
    """All pairs of nonempty ink masks, with empty shapes marked unavailable."""
    bits = [int.from_bytes(np.packbits(plane).tobytes(), "little") for plane in masks]
    result = np.full((len(bits), len(bits)), np.nan, dtype=np.float32)
    for i, a in enumerate(bits):
        if not a:
            continue
        result[i, i] = 1
        for j in range(i):
            b = bits[j]
            if b:
                result[i, j] = result[j, i] = (a & b).bit_count() / (a | b).bit_count()
    return result


def detail(a, b, threshold):
    """SSIM over windows centered on the joint ink bounds, symmetric Hausdorff in pixels."""
    y, x = np.nonzero((a > 0) | (b > 0))
    if not len(y):
        return None, None
    box = np.s_[y.min():y.max()+1, x.min():x.max()+1]
    a, b = np.pad(a[box], 3), np.pad(b[box], 3)
    ssim = structural_similarity(a, b, data_range=255, win_size=7)
    if a.max() < threshold or b.max() < threshold:
        return round(float(ssim), 5), None
    return round(float(ssim), 5), round(float(hausdorff_distance(a >= threshold, b >= threshold)), 4)


def row_gap(left, right, threshold):
    """Narrowest horizontal ink gap on a shared row, measured at shaped pen positions."""
    a, x, y, _ = left
    b, u, v, _ = right
    top, bottom = max(y, v), min(y+len(a), v+len(b))
    if bottom <= top:
        return None
    first = a[top-y:bottom-y] >= threshold
    second = b[top-v:bottom-v] >= threshold
    shared = first.any(1) & second.any(1)
    if not shared.any():
        return None
    ends = x + first.shape[1] - first[:, ::-1].argmax(1)
    starts = u + second.argmax(1)
    return int((starts-ends)[shared].min())


def spacing_pairs(chars):
    pairs = set(JOINS) | set(EXTRA)
    pairs.update("Ту Уд РА Гр Т. Г. To Tó Тї Гї Tï Tö Tō Гï Гö Гō Уі Уї".split())
    bases = {c: ud.normalize("NFD", c)[0] for c in chars if len(c) == 1}
    for left, right, _ in RULES:
        first = [c for c, base in bases.items() if base in left]
        second = [c for c, base in bases.items() if base in right]
        pairs.update(a+b for a in first for b in second)
    for group in ("English", "Ukrainian", "Polish", "Digits"):
        letters = set(GROUPS[group]) & chars
        pairs.update(a+b for a, b in product(letters, repeat=2))
    for ch in GROUPS["Digits"]:
        pairs.update((ch+":", ":"+ch, ch+"/", "/"+ch))
    return sorted(pair for pair in pairs if set(pair) <= chars)


def spacing(face, glyphs, counts, threshold, writer, previews):
    flagged = []
    parts4 = {c: ndimage.label(item[0] >= threshold)[1] for c, item in glyphs.items()}
    pairs = spacing_pairs(set(glyphs))
    for pair in pairs:
        a, b = pair
        left, right = glyphs[a], glyphs[b]
        sample = raster(face, pair)
        image, _, _, width = sample
        kern = width - left[3] - right[3]
        offset = int(np.floor(width-right[3]+.5))
        gap = row_gap(left, (right[0], right[1]+offset, *right[2:]), threshold)
        delta = counts[a][0] + counts[b][0] - ndimage.label(image >= threshold, EIGHT)[1]
        if delta > 0:
            lost4 = parts4[a] + parts4[b] - ndimage.label(image >= threshold)[1]
            status = "edge" if lost4 > 0 else "diagonal"
        else:
            status = "tight" if gap is not None and gap <= 0 else "clear"
        row = [pair, round(width, 4), round(kern, 4), gap, delta, status]
        writer.writerow(row)
        if status != "clear" or pair in JOINS or pair in EXTRA:
            flagged.append(row)
            previews[pair] = sample
    return flagged, len(pairs)


def reference(path, chars, threshold):
    face = ImageFont.truetype(str(path), 128)
    result = {}
    for ch in chars:
        im, _, y, _ = raster(face, ch)
        result[ch] = (topology(im >= threshold), (y, im.shape, im.tobytes()))
    return result


def candidates(scores, chars, ref, neighbors):
    """Keep the closest independent shapes per glyph and all identical masks."""
    pairs = {}
    index = {ch: i for i, ch in enumerate(chars)}
    for i, ch in enumerate(chars):
        if len(ch) != 1:
            continue
        chosen = 0
        for j in np.argsort(-scores[i], kind="stable"):
            other = chars[j]
            if i == j or len(other) != 1:
                continue
            if np.isnan(scores[i,j]):
                break
            same = ref[ch][1] == ref[other][1]
            if chosen >= neighbors and scores[i,j] < 1:
                break
            pairs[tuple(sorted((i, int(j))))] = "shared" if same else "nearest"
            chosen += int(not same)
    for group in WATCH:
        for a,b in combinations(dict.fromkeys(group), 2):
            if a in index and b in index:
                key = tuple(sorted((index[a], index[b])))
                pairs[key] = "shared" if ref[a][1] == ref[b][1] else "watch"
    for pair, target in JOINS.items():
        if pair in index and target in index:
            pairs[index[pair], index[target]] = "sequence"
    return pairs


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def analyze(path, out, sizes, threshold, neighbors):
    with TTFont(path) as tt:
        cmap = tt.getBestCmap()
        name = tt["name"].getDebugName(4)
    requested = {ch for ch in REPERTOIRE if not ch.isspace()}
    covered = {ch for ch in requested if cmap.get(ord(ch)) not in (None, ".notdef")}
    if not covered:
        raise ValueError(f"No supported characters in {path}")
    singles = sorted(covered)
    chars = singles + [s for s in JOINS if set(s) <= covered and JOINS[s] in covered]
    ref = reference(path, singles, threshold)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out/"missing.csv", ["char", "unicode", "name"],
              ([c, f"U+{ord(c):04X}", ud.name(c, "")] for c in sorted(requested-covered)))
    results = []
    for px in sizes:
        print(f"{name} · {px} px", flush=True)
        face = ImageFont.truetype(str(path), px)
        glyphs = {c: raster(face, c) for c in chars}
        gray = centered(glyphs.values(), threshold)
        masks = gray >= threshold
        scores = matrix(masks)
        folder = out / str(px)
        folder.mkdir(exist_ok=True)
        write_csv(folder/"iou.csv", ["glyph", *chars],
                  ([ch, *("" if np.isnan(x) else f"{x:.5f}" for x in row)]
                   for ch, row in zip(chars, scores)))
        counts = {ch: topology(ink) for ch, ink in zip(chars, masks)}
        shapes = []
        for c in singles:
            im, x, _, width = glyphs[c]
            shapes.append([c, f"U+{ord(c):04X}", width, x, round(width-x-im.shape[1], 4),
                           *counts[c], *ref[c][0]])
        write_csv(folder/"glyphs.csv", "glyph unicode advance left right parts counters ref_parts ref_counters".split(), shapes)
        previews = glyphs.copy()
        with (folder/"spacing.csv").open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow("pair advance kern min_gap parts_lost status".split())
            gaps, total = spacing(face, glyphs, counts, threshold, writer, previews)
        pairs = []
        for (i,j), kind in candidates(scores, chars, ref, neighbors).items():
            score = scores[i,j]
            pairs.append([chars[i], chars[j], kind, None if np.isnan(score) else round(float(score), 5),
                          *detail(gray[i], gray[j], threshold)])
        pairs.sort(key=lambda r: (r[3] is None, -(r[3] or 0), -(r[4] or 0)))
        write_csv(folder/"pairs.csv", "left right class iou ssim hausdorff_px".split(), pairs)
        # Store measured pixels in the offline viewer. No fonts or network needed.
        pixels = {c: [im.shape[1], y, pivot(im, threshold), b64encode(im.tobytes()).decode()]
                  for c, (im, _, y, _) in previews.items()}
        heat = np.where(np.isnan(scores), 255, np.rint(scores*100)).astype(np.uint8)
        results.append(dict(size=px, pairs=pairs, spacing=gaps, tested=total,
                            changes=[s for s in shapes if s[5:7] != s[7:]],
                            pixels=pixels, heat=b64encode(heat.tobytes()).decode()))
    return dict(name=name, chars=chars, count=len(covered), missing=len(requested-covered), results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonts", type=Path, nargs="+", default=FONTS)
    parser.add_argument("--sizes", type=int, nargs="+", default=[12,16,20,28])
    parser.add_argument("--threshold", type=int, default=128)
    parser.add_argument("--neighbors", type=int, default=3)
    parser.add_argument("--out", type=Path, default=ROOT/"work/geometry")
    args = parser.parse_args()
    if not features.check("raqm"):
        parser.error("Pillow with RAQM is required for shaped pairs")
    if not (1 <= args.threshold <= 255 and 1 <= args.neighbors <= 20 and all(6 <= s <= 128 for s in args.sizes)):
        parser.error("Use sizes 6–128 px, a threshold of 1–255 and 1–20 neighbors.")
    fonts = [analyze(path, args.out / f"font-{i+1}", args.sizes, args.threshold, args.neighbors)
             for i, path in enumerate(args.fonts)]
    groups = {g: GROUPS[g] for g in ("Digits", "Ukrainian", "English", "Polish", "Greek variables")}
    groups["Look-alikes"] = "".join(dict.fromkeys("".join(WATCH)))
    data = dict(threshold=args.threshold, fonts=fonts, groups=groups)
    template = Path(__file__).with_name("geometry.html").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    (args.out/"index.html").write_text(template.replace("@DATA@", payload), encoding="utf-8")
    for font in fonts:
        for record in font["results"]:
            del record["pixels"], record["heat"]
    (args.out/"summary.json").write_text(json.dumps(data, allow_nan=False), encoding="utf-8")
    print(args.out)


if __name__ == "__main__":
    main()
