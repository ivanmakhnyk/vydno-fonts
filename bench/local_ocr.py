"""Run local recognizers on the same single-line images, without detection."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import csv
from collections import defaultdict
import json
import os
from pathlib import Path
import subprocess
import sys
import warnings
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont
from sample_images import EFFECTS, Settings, transform, video_frames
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


def render(folder, fonts, effects, settings=Settings(), sizes=(12, 16, 20, 28), groups=None, quick=False,
           profiles=False, corpus=None):
    cases = []
    for path in fonts:
        for px in sizes:
            video = []
            font = ImageFont.truetype(str(path), px)
            for group, samples in (SAMPLES if corpus is None else corpus).items():
                if groups and group not in groups:
                    continue
                for text in samples[:1] if quick else samples:
                    feature = {"codes": "ss02", "timer": "ss03"}.get(group, "ss04")
                    options = {"features": [feature]} if profiles else {}
                    left, top, right, bottom = font.getbbox(text, **options)
                    line = Image.new("RGB", (right-left+8, bottom-top+8), "white")
                    ImageDraw.Draw(line).text((4-left, 4-top), text, font=font, fill="black", **options)
                    for effect in effects:
                        lang = "ukr" if group == "ukr" else "eng"
                        key = f"{lang}-{len(cases):05}"
                        dest = folder / (key + ".png")
                        if effect == "video":
                            video.append((dest, line))
                        else:
                            transform(line, effect, settings, f"{group}:{px}:{text}").save(dest)
                        cases.append((key, " ".join(font.getname()), group, px, effect, text))
            if video:
                paths, lines = zip(*video)
                for dest, frame in zip(paths, video_frames(lines, settings.qp), strict=True):
                    frame.save(dest)
    return cases


def export(cases, folder, out, settings):
    out.mkdir(parents=True, exist_ok=True)
    template = Path(__file__).with_name("gallery.html").read_text(encoding="utf-8")
    data = json.dumps(cases).replace("<", "\\u003c")
    (out / "index.html").write_text(template.replace("@ROWS@", data), encoding="utf-8")
    (out / "settings.json").write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
    with (out / "manifest.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow("file font group px effect expected sha256".split())
        for key, *case in cases:
            name = key + ".png"
            data = (folder / name).read_bytes()
            (out / name).write_bytes(data)
            writer.writerow([name, *case, sha256(data).hexdigest()])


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
    if engine == "windows":
        subprocess.run(["powershell.exe", "-NoProfile", "-File", str(ROOT / "bench/recognize.ps1"),
                        str(folder)], check=True)
        items = json.loads((folder / "reads.json").read_text(encoding="utf-8-sig"))
        reads = {row["id"]: row["text"] for row in (items if isinstance(items, list) else [items])}
        (folder / "windows.json").write_text(json.dumps(reads), encoding="utf-8")
        return
    if engine == "js":
        subprocess.run(["node", str(ROOT / "bench/languages.cjs"), str(folder)], check=True)
        (folder / "results.json").replace(folder / "js.json")
        return
    reads = {}
    for lang in ("ukr", "eng"):
        paths = sorted(folder.glob(lang + "-*.png"))
        if not paths:
            continue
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
    parser.add_argument("--profiles", action="store_true", help="Enable Pilot ss02/ss03/ss04 by task")
    parser.add_argument("--game-lines", action="store_true", help="Use only the Ukrainian game holdout")
    parser.add_argument("--engines", nargs="+", choices=(*ENGINES, "windows", "js"), default=ENGINES)
    parser.add_argument("--fonts", nargs="+", type=Path, default=sorted((ROOT / "outputs").glob("Vydno*.ttf")))
    parser.add_argument("--effects", nargs="+", choices=(*EFFECTS, "all"), default=["clean"])
    parser.add_argument("--out", type=Path, default=WORK / "local-ocr")
    parser.add_argument("--sizes", nargs="+", type=int, default=[12, 16, 20, 28])
    parser.add_argument("--groups", nargs="+", choices=SAMPLES, default=list(SAMPLES))
    parser.add_argument("--quick", action="store_true", help="One string per selected group")
    parser.add_argument("--save-images", action="store_true")
    parser.add_argument("--generate-only", action="store_true")
    for option, value in asdict(Settings()).items():
        parser.add_argument("--" + option, type=type(value), default=value)
    args = parser.parse_args()
    if args.game_lines:
        SAMPLES.clear()
        SAMPLES["ukr"] = Path(__file__).with_name("game-lines.txt").read_text(encoding="utf-8").splitlines()
        args.groups = ["ukr"]
    if not all(1 <= px <= 256 for px in args.sizes):
        parser.error("Sizes must be 1–256 px")
    try:
        settings = Settings(**{k: vars(args)[k] for k in asdict(Settings())})
    except ValueError as exc:
        parser.error(str(exc))
    effects = EFFECTS if "all" in args.effects else list(dict.fromkeys(args.effects))
    if not args.fonts:
        parser.error("Build a Pilot TTF first or specify --fonts")
    if not args.generate_only:
        if "windows" in args.engines and "ukr" in args.groups:
            parser.error("Windows OCR uses en-US. Specify --groups eng codes timer.")
        verify(engines=args.engines)
    WORK.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=WORK) as tmp:
        folder = Path(tmp)
        cases = render(folder, args.fonts, effects, settings, args.sizes, args.groups, args.quick,
                       args.profiles)
        if args.save_images or args.generate_only:
            export(cases, folder, args.out / "samples", settings)
            print(f"Saved {len(cases)} images")
        if args.generate_only:
            return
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
