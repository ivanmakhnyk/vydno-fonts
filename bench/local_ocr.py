"""Run three CPU recognizers on the same single-line images, without detection."""
import argparse
import csv
from collections import defaultdict
import json
import os
from pathlib import Path
import subprocess
import sys
import warnings
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scoring import score_text
from ocr_models import MODELS, verify

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
ENGINES = ("paddle", "easy", "tesseract")
SAMPLES = {
    "ukr": ["Їжак і ґедзь", "Єдність України", "Київ і Львів", "Ще одна спроба",
            "Зберегти зміни", "Ігровий рахунок", "Ґанок", "Ганок", "ґрати", "грати"],
    "eng": ["Little", "Library", "Clock", "Full", "Classic", "Clear"],
    "codes": ["0Oo", "1Il", "B88B", "S55S", "01O8B5S", "lI11"],
    "timer": ["00:17", "12:56", "59:06", "34:40", "38:12", "53:19"],
}


def distance(a, b):
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j-1] + (x != y)))
        previous = row
    return previous[-1]


def render(folder, fonts, effects):
    cases = []
    for path in fonts:
        for px in (12, 16, 20, 28):
            font = ImageFont.truetype(str(path), px)
            for group, samples in SAMPLES.items():
                for text in samples:
                    left, top, right, bottom = font.getbbox(text)
                    line = Image.new("RGB", (right-left+8, bottom-top+8), "white")
                    ImageDraw.Draw(line).text((4-left, 4-top), text, font=font, fill="black")
                    for effect in effects:
                        image = line
                        if effect == "blur":
                            image = line.filter(ImageFilter.GaussianBlur(0.9))
                        elif effect == "small":
                            image = line.resize(tuple(round(d*2/3) for d in line.size),
                                                Image.Resampling.BILINEAR)
                        lang = "ukr" if group == "ukr" else "eng"
                        key = f"{lang}-{len(cases):05}"
                        image.save(folder / (key + ".png"))
                        cases.append((key, " ".join(font.getname()), group, px, effect, text))
    return cases


def recognize(engine, lang, paths):
    if engine == "tesseract":
        from tesserocr import PyTessBaseAPI, PSM
        with PyTessBaseAPI(path=str(MODELS / "tessdata"), lang=lang, psm=PSM.SINGLE_LINE) as api:
            for path in paths:
                api.SetImageFile(str(path))
                yield api.GetUTF8Text().rstrip("\r\n")
    elif engine == "easy":
        os.environ["EASYOCR_MODULE_PATH"] = str(MODELS / "easy")
        import easyocr
        import torch
        warnings.filterwarnings("ignore", message="'pin_memory' argument is set as true.*")
        torch.set_num_threads(2)
        reader = easyocr.Reader(["uk"] if lang == "ukr" else ["en"], gpu=False, detector=False,
                                model_storage_directory=str(MODELS / "easy"),
                                download_enabled=False, verbose=False)
        for path in paths:
            yield " ".join(reader.recognize(str(path), detail=0))
    else:
        # Paddle also creates runtime caches relative to the user profile.
        os.environ["USERPROFILE" if os.name == "nt" else "HOME"] = str(WORK)
        os.environ.update(PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK="True",
                          PADDLE_PDX_CACHE_HOME=str(WORK / "pdx"), HF_HUB_OFFLINE="1")
        from paddleocr import TextRecognition
        model = ("eslav" if lang == "ukr" else "en") + "_PP-OCRv5_mobile_rec"
        reader = TextRecognition(model_name=model, model_dir=str(MODELS / model),
                                 device="cpu", cpu_threads=2, enable_mkldnn=False)
        for path in paths:
            result, = reader.predict(str(path))
            yield result["rec_text"]


def worker(engine, folder):
    reads = {}
    for lang in ("ukr", "eng"):
        paths = sorted(folder.glob(lang + "-*.png"))
        for path, text in zip(paths, recognize(engine, lang, paths), strict=True):
            reads[path.stem] = text
    (folder / f"{engine}.json").write_text(json.dumps(reads), encoding="utf-8")


def report(cases, engines, folder, out):
    totals = defaultdict(lambda: [0] * 6)
    rows = []
    for engine in engines:
        reads = json.loads((folder / f"{engine}.json").read_text(encoding="utf-8"))
        if set(reads) != {case[0] for case in cases}:
            raise ValueError(f"Incomplete output from {engine}")
        for key, font, group, px, effect, expected in cases:
            read = reads[key]
            errors = distance(expected, read)
            adjusted = distance(score_text(group, expected), score_text(group, read))
            rows.append([engine, font, group, px, effect, expected, read, int(not errors), errors,
                         int(not adjusted), adjusted])
            counts = totals[engine, font, group]
            counts[0] += 1
            counts[1] += int(not errors)
            counts[2] += errors
            counts[3] += len(expected)
            counts[4] += int(not adjusted)
            counts[5] += adjusted
    out.mkdir(parents=True, exist_ok=True)
    with (out / "readings.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow("engine font group px effect expected read exact edits accepted adjusted_edits".split())
        writer.writerows(rows)
    with (out / "summary.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow("engine font group attempts exact edits characters cer accepted adjusted_edits adjusted_cer".split())
        for key, (n, hits, errors, chars, passed, adjusted) in totals.items():
            writer.writerow([*key, n, hits, errors, chars, round(errors/chars, 6),
                             passed, adjusted, round(adjusted/chars, 6)])
            print(*key, f"accepted {passed}/{n} adjusted CER {adjusted/chars:.1%} (strict {hits}/{n})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engines", nargs="+", choices=ENGINES, default=ENGINES)
    parser.add_argument("--fonts", nargs="+", type=Path, default=sorted((ROOT / "outputs").glob("Vydno*.ttf")))
    parser.add_argument("--effects", nargs="+", choices=["clean", "small", "blur"], default=["clean"])
    parser.add_argument("--out", type=Path, default=WORK / "local-ocr")
    args = parser.parse_args()
    if not args.fonts:
        parser.error("Build a Pilot TTF first or specify --fonts")
    verify(engines=args.engines)
    with TemporaryDirectory(dir=WORK) as tmp:
        folder = Path(tmp)
        cases = render(folder, args.fonts, args.effects)
        engines = list(dict.fromkeys(args.engines))
        for engine in engines:
            print(f"Running {engine} on {len(cases)} images", flush=True)
            # Separate native runtimes and release model memory after each engine.
            subprocess.run([sys.executable, __file__, "_worker", engine, tmp], check=True)
        report(cases, engines, folder, args.out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["_worker"]:
        worker(sys.argv[2], Path(sys.argv[3]))
    else:
        main()
