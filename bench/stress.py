"""Local OCR probes for Pilot. Each variant is built in a temporary directory."""
from timers import ROOT, FONTS, GLYPHS, build, oval, TemporaryDirectory, Path
from run import Image, ImageDraw, ImageFont
from PIL import ImageFilter
from io import BytesIO
import csv
import json
import random
import subprocess
import sys
from scoring import accepted

texts = {
    "ukr": ["Їжак і ґедзь", "Єдність України", "Київ і Львів", "Ще одна спроба", "Зберегти зміни", "Ігровий рахунок"],
    "fra": ["Cœur léger", "Déjà prêt", "Où êtes-vous", "Façade bleue", "Très bien", "Écran allumé"],
    "deu": ["Große Straße", "Öffnen", "Änderung prüfen", "Zurück", "Fünf Grüße", "Nächste Runde"],
    "spa": ["Año nuevo", "¡Qué frío!", "¿Cómo estás?", "Última opción", "Pingüino azul", "Más información"],
}
sizes = (12, 16, 20, 28)


def render(folder, cases, family, path, group, samples, effects):
    for px in sizes:
        face = ImageFont.truetype(str(path), px)
        for text in samples:
            canvas = Image.new("RGB", (480 if group in texts else 240, 64), "white")
            ImageDraw.Draw(canvas).text((canvas.width//2, 32), text, fill="black", font=face, anchor="mm")
            for effect in effects:
                image = canvas
                if effect == "jpeg":
                    data = BytesIO()
                    canvas.save(data, "JPEG", quality=30)
                    image = Image.open(data)
                elif effect == "blur":
                    image = canvas.filter(ImageFilter.GaussianBlur(0.9))
                elif effect == "small":
                    image = canvas.resize((160, 43), Image.Resampling.BILINEAR)
                key = f"{group}{len(cases):05}"
                image.save(folder / (key + ".png"))
                cases[key] = (group, family, px, effect, text)


def windows(folder, cases):
    timers = [f"{v//60:02}:{v%60:02}" for v in random.Random(42).sample(range(3600), 24)]
    digits = "001257 409083 800036 123000 070401 100019 056280 099054 606800 530420".split()
    codes = "0Oo O0o0 1Il I1l1 8B B88B 5S S55S 1Ilі 01O8B5S".split()
    original = GLYPHS.copy()
    out = build.OUT
    try:
        for name in [*FONTS, "Plain", "Slash", "Pad20", "Pad40", "Pad60", "LargeDots"]:
            GLYPHS.update(original)
            if name in FONTS:
                path = FONTS[name]
            else:
                if name in ("Plain", "Slash"):
                    width, zero = original["0"]
                    slash = "+M155 168 L235 127 L459 552 L379 593Z"
                    GLYPHS["0"] = width, zero.split("+")[0] + (slash if name == "Slash" else "")
                else:
                    pad = int(name[3:]) if name.startswith("Pad") else 0
                    radius = 86 if name == "LargeDots" else 72
                    GLYPHS[":"] = 295+2*pad, "+".join(oval(147+pad,y,radius,radius) for y in (66,454))
                build.OUT = folder / name
                build.build()
                path = build.OUT / "VydnoPilot-Regular.ttf"
            if name not in ("Plain", "Slash"):
                render(folder, cases, name, path, "timer", timers, ("clean", "small"))
            if name in FONTS or name in ("Plain", "Slash"):
                render(folder, cases, name, path, "digits", digits, ("clean", "small"))
                render(folder, cases, name, path, "codes", codes, ("clean", "jpeg", "blur"))
    finally:
        GLYPHS.update(original)
        build.OUT = out
    subprocess.run(["powershell.exe","-NoProfile","-File",str(ROOT/"bench/recognize.ps1"),str(folder)],check=True)
    return {r["id"]:r["text"] for r in json.loads((folder/"reads.json").read_text(encoding="utf-8-sig"))}


def languages(folder, cases):
    groups = texts
    effects = ("clean","jpeg","blur")
    if "--pairs" in sys.argv:
        groups = {"ukr": "ґанок ганок Ґанок Ганок ґрати грати Ґрунт Грунт ґудзик гудзик Їжак Іжак".split()}
        effects = ("clean",)
    for lang, samples in groups.items():
        for name, path in FONTS.items():
            render(folder, cases, name, path, lang, samples, effects)
    subprocess.run(["node", str(ROOT/"bench/languages.cjs"),str(folder)],check=True)
    return json.loads((folder/"results.json").read_text(encoding="utf8"))


if __name__ == "__main__":
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    test = languages if {"--languages", "--pairs"}.intersection(sys.argv) else windows
    cases = {}
    with TemporaryDirectory(dir=work) as tmp:
        reads = test(Path(tmp), cases)
    assert reads.keys() == cases.keys()
    filename = "pairs" if "--pairs" in sys.argv else test.__name__
    with (work / (filename + ".csv")).open("w",encoding="utf8",newline="") as f:
        writer = csv.writer(f)
        writer.writerow("group font px effect expected read exact accepted".split())
        for key, case in cases.items():
            writer.writerow([*case, reads[key], int(case[-1] == reads[key]),
                             accepted(case[0], case[-1], reads[key])])
