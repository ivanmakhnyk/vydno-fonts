"""Small local exact-match probe. Run after building the font."""
import csv
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = {"Vydno Pilot": ROOT / "outputs/VydnoPilot-Regular.ttf",
         "Roboto": ROOT / "outputs/reference/roboto/regular.ttf",
         "Segoe UI": Path(os.environ["WINDIR"]) / "Fonts/segoeui.ttf"}
SAMPLES = ("0123456789", "110080", "398652", "00:17", "12:56", "87/100")
SIZES = (12, 16, 20, 28)


def render(folder):
    cases = {}
    for family, path in FONTS.items():
        for px in SIZES:
            face = ImageFont.truetype(str(path), px)
            for theme, bg, fg in [("light", "white", "black"), ("dark", "black", "white")]:
                for text in SAMPLES:
                    canvas = Image.new("RGB", (240, 64), bg)
                    ImageDraw.Draw(canvas).text((120, 32), text, fill=fg, font=face, anchor="mm")
                    reduced = canvas.resize((160, 43), Image.Resampling.BILINEAR)
                    for scale, image in [("native", canvas), ("reduced", reduced)]:
                        key = f"{len(cases):03}"
                        image.save(folder / (key + ".png"))
                        cases[key] = (family, scale, px, theme, text)
    return cases


def run():
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=work) as tmp:
        folder = Path(tmp)
        cases = render(folder)
        subprocess.run(["powershell.exe", "-NoProfile", "-File",
                        str(Path(__file__).with_name("recognize.ps1")), str(folder)], check=True)
        results = json.loads((folder / "reads.json").read_text(encoding="utf-8-sig"))
    reads = {item["id"]: item["text"] for item in results}
    assert reads.keys() == cases.keys()
    rows = [(*case, reads[key], int(case[-1] == reads[key])) for key, case in cases.items()]
    with (work / "ocr.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(["font", "scale", "px", "theme", "expected", "read", "exact"])
        writer.writerows(rows)
    for family in FONTS:
        for scale in ("native", "reduced"):
            for px in SIZES:
                hits = [r[-1] for r in rows if r[:3] == (family, scale, px)]
                print(f"{family:12} {scale:8} {px} px {sum(hits):2}/{len(hits)}")


if __name__ == "__main__":
    run()
