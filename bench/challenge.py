"""Reproducible, paired single-line OCR challenge."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from local_ocr import WORK, render, recognize, distance, verify, score_text

CONDITIONS = list(product((12, 16, 20, 28), ("clean", "small", "dark", "blur")))


def corpus(seed):
    rng = Random(seed)
    codes = {}
    while len(codes) < 10000:
        text = "".join(rng.choices("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZil", k=rng.randint(4, 9)))
        if any(c.isdigit() for c in text) and not text.isdigit():
            codes[text] = None
    samples = {"codes": list(codes), "timer": [f"{i//60:02}:{i%60:02}" for i in range(3600)]}
    for lang, verbs, nouns in [
        ("ukr", "Відкрийте Знайдіть Перевірте Позначте Огляньте Захистіть Виберіть Збережіть Покажіть Відновіть",
         "карту базу вежу зону фортецю станцію позицію схему зброю команду"),
        ("eng", "Open Find Check Mark Inspect Defend Select Save Show Restore",
         "map base tower zone fortress station position layout weapon team")]:
        samples[lang] = [f"{v} {n} {i}" for v,n,i in product(verbs.split(), nouns.split(), range(10))]
    for items in samples.values():
        rng.shuffle(items)
    return samples


def batch(job):
    label, path, group, px, effect, texts, engine = job
    with TemporaryDirectory(dir=WORK) as tmp:
        folder = Path(tmp)
        cases = render(folder, [path], [effect], sizes=[px], profiles=label != "Roboto",
                       corpus={group: texts})
        paths = [folder / (key+".png") for key,*_ in cases]
        predictions = recognize(engine, "ukr" if group=="ukr" else "eng", paths)
        rows = []
        for text, pred in zip(texts, predictions, strict=True):
            a,b = score_text(group,text), score_text(group,pred)
            rows.append((engine,label,group,px,effect,text,pred,int(text==pred),
                         distance(text,pred),int(a==b),distance(a,b)))
        return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument("--label", choices=["Roboto","Pilot","Previous"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=16039)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--per-cell", type=int, help="Limit examples per group, size and effect")
    parser.add_argument("--engine", choices=["tesseract","paddle","easy"], default="tesseract")
    args = parser.parse_args()
    if args.per_cell is not None and args.per_cell < 1:
        parser.error("Use a positive sample count")
    verify(engines=[args.engine])
    WORK.mkdir(exist_ok=True)
    args.out.mkdir(exist_ok=True,parents=True)
    jobs = []
    for group, items in corpus(args.seed).items():
        for i,(px,effect) in enumerate(CONDITIONS):
            texts = items[i::len(CONDITIONS)][:args.per_cell]
            jobs.append((args.label,args.font,group,px,effect,texts,args.engine))
    with ProcessPoolExecutor(args.jobs) as pool, (args.out/(args.label+".csv")).open(
            "w",encoding="utf-8",newline="") as file:
        writer = csv.writer(file,lineterminator="\n")
        writer.writerow("engine font group px effect expected read exact edits accepted adjusted_edits".split())
        for i, rows in enumerate(pool.map(batch,jobs),1):
            writer.writerows(rows)
            if i%8==0:
                print(args.label,i,len(jobs),flush=True)
    meta = dict(seed=args.seed,engine=args.engine,per_cell=args.per_cell,
                sha256=sha256(args.font.read_bytes()).hexdigest())
    (args.out/(args.label+".json")).write_text(json.dumps(meta,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
