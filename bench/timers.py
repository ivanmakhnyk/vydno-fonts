"""Compare timer punctuation without overwriting the release font."""
import csv
import json
import random
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from run import FONTS, ROOT, Image, ImageDraw, ImageFont
sys.path.insert(0, str(ROOT / "src"))
import build
from outlines import GLYPHS, oval


def experiment(folder, validate=False):
    fonts = {"Vydno Pilot": FONTS["Vydno Pilot"]} if validate else dict(FONTS)
    original = GLYPHS[":"]
    out = build.OUT
    try:
        for name, shift, pad in [("Raised", 48, 0), ("Wider", 0, 40)]:
            if validate and name == 'Raised':
                continue
            x = 147 + pad
            GLYPHS[":"] = (295 + 2 * pad, oval(x, 66 + shift, 72, 72) + "+" + oval(x, 454, 72, 72))
            build.OUT = folder / name
            build.build()
            fonts[name] = build.OUT / "VydnoPilot-Regular.ttf"
    finally:
        GLYPHS[":"], build.OUT = original, out

    times = random.Random(11).sample(range(3600), 12)
    if validate:
        times = random.Random(12).sample([t for t in range(3600) if t not in times + [17, 776]], 40)
    cases = {}
    for family, path in fonts.items():
        for px in ((20,) if validate else (12, 16, 20, 28)):
            face = ImageFont.truetype(str(path), px)
            for seconds in times:
                text = f"{seconds//60:02}:{seconds%60:02}"
                for offset in (0, 1):
                    for theme, bg, fg in [("light", "white", "black"), ("dark", "black", "white")]:
                        canvas = Image.new("RGB", (240, 64), bg)
                        ImageDraw.Draw(canvas).text((120 + offset, 32), text, fill=fg, font=face, anchor="mm")
                        small = canvas.resize((160, 43), Image.Resampling.BILINEAR)
                        for scale, image in [("native", canvas), ("reduced", small)]:
                            key = f"{len(cases):05}"
                            image.save(folder / (key + ".png"))
                            cases[key] = (family, scale, px, theme, offset, text)
    subprocess.run(["powershell.exe", "-NoProfile", "-File",
                    str(ROOT / "bench/recognize.ps1"), str(folder)], check=True)
    data = json.loads((folder / "reads.json").read_text(encoding="utf-8-sig"))
    reads = {r["id"]: r["text"] for r in data}
    assert reads.keys() == cases.keys()
    filename = "validation.csv" if validate else "timers.csv"
    with (ROOT / "work" / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["font", "scale", "px", "theme", "offset", "expected", "read", "exact"])
        for key, case in cases.items():
            writer.writerow([*case, reads[key], int(case[-1] == reads[key])])


if __name__ == "__main__":
    (ROOT / "work").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT / "work") as tmp:
        experiment(Path(tmp), "--validate" in sys.argv)
