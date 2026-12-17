"""Compare the release font against a saved Pilot 0.011 TTF on paired images."""
import csv
import json
from pathlib import Path
import random
import subprocess
import sys
from scoring import accepted
from tempfile import TemporaryDirectory

from run import ROOT, FONTS, Image, ImageDraw, ImageFont, SIZES
from stress import render

PILOT = FONTS["Vydno Pilot"]
WORK = ROOT / "work"
UA = ["Їжачок", "Їжачиха", "Їхали", "Їхала", "Їдуть", "Їздити", "Їздець", "Їдальня школи",
      "Їстівні гриби", "Їхня команда", "Її ім’я", "Їм подобається", "Їжак у лісі",
      "Їзди обережно", "Їхній двір", "Їдьмо далі"]
UA_CHECK = ["Їхній результат", "Її перемога", "Їстівна ягода", "Їдемо разом",
            "Їжте фрукти", "Їду до школи", "Їхні речі", "Їдальня відкрита",
            "Їжачки сплять", "Їдуть потяги", "Її улюблений колір", "Їзда на велосипеді",
            "Їдь прямо", "Їхати додому", "Їм пощастило", "Їх чекають"]
WORDS = "Little Library Clock Full Classic Clear Local Link Ball Light Line Volume Skills Reload Play Tools".split()
CODES = "lI11 111l I8l0 0I1l ll10 IllI BI1l SlI5 l1Il l081 8lB1 0l11 1l0O LIl1 OIl0 lII5".split()


def timers(folder, cases, face, label, px, samples, features):
    for text in samples:
        image = Image.new("RGB", (240, 64), "white")
        ImageDraw.Draw(image).text((120, 32), text, "black", font=face, anchor="mm", features=features)
        small = image.resize((160, 43), Image.Resampling.BILINEAR)
        for effect, img in [("clean", image), ("small", small)]:
            key = f"time{len(cases):05}"
            img.save(folder / (key + ".png"))
            cases[key] = ("timer", label, px, effect, text)


def compare(folder, baseline, ukrainian):
    cases = {}
    if ukrainian:
        for label, path in [("0.011", baseline), ("0.012", PILOT)]:
            for group, samples in [("ukr", UA), ("ukr-check", UA_CHECK)]:
                render(folder, cases, label, path, group, samples, ("clean", "jpeg", "blur"))
        subprocess.run(["node", str(ROOT / "bench/languages.cjs"), str(folder)], check=True)
        reads = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    else:
        seen = set()
        for filename in ("timers", "validation", "windows"):
            with (ROOT / f"docs/ocr-0.011/{filename}.csv").open(encoding="utf-8") as f:
                seen.update(row["expected"] for row in csv.DictReader(f))
        pool = [f"{i//60:02}:{i%60:02}" for i in range(3600)]
        samples = random.Random(120).sample(sorted(set(pool) - seen - {"00:17", "12:56"}), 40)
        for label, path in [("0.011", baseline), ("0.012", PILOT)]:
            for group, words in [("words", WORDS), ("codes", CODES)]:
                render(folder, cases, label, path, group, words, ("clean", "jpeg", "blur"))
        for px in SIZES:
            face = ImageFont.truetype(str(PILOT), px)
            for label, features in [("default", []), ("ss01", ["ss01"])]:
                timers(folder, cases, face, label, px, samples, features)
        subprocess.run(["powershell.exe", "-NoProfile", "-File", str(ROOT / "bench/recognize.ps1"),
                        str(folder)], check=True)
        reads = {r["id"]: r["text"] for r in json.loads(
            (folder / "reads.json").read_text(encoding="utf-8-sig"))}
    assert reads.keys() == cases.keys()
    return [(*case, reads[k], int(reads[k] == case[-1]), accepted(case[0], case[-1], reads[k]))
            for k, case in cases.items()]


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True)
    ukrainian = "--ukr" in sys.argv
    with TemporaryDirectory(dir=WORK) as tmp:
        rows = compare(Path(tmp), Path(sys.argv[1]), ukrainian)
    filename = "compare-ukr.csv" if ukrainian else "compare-en.csv"
    with (WORK / filename).open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow("group mode px effect expected read exact accepted".split())
        writer.writerows(rows)
    for group, mode in sorted({r[:2] for r in rows}):
        subset = [r for r in rows if r[:2] == (group, mode)]
        print(group, mode, [sum(r[-1] for r in subset if r[2] == px) for px in SIZES],
              sum(r[-1] for r in subset), "/", len(subset))
