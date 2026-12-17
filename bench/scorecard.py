"""Compare paired OCR readings and export per-task regressions and character confusions."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from scoring import score_text


def alignment(a, b):
    """Minimum edit alignment with diagonal tie breaking."""
    d = [list(range(len(b)+1))]
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(d[-1][j]+1, row[-1]+1, d[-1][j-1]+(x != y)))
        d.append(row)
    i,j = len(a),len(b)
    while i or j:
        if i and j and d[i][j] == d[i-1][j-1]+(a[i-1] != b[j-1]):
            i,j = i-1,j-1
            if a[i] != b[j]:
                yield a[i],b[j]
        elif i and d[i][j] == d[i-1][j]+1:
            i -= 1
            yield a[i],""
        else:
            j -= 1
            yield "",b[j]


def load(path):
    data = {}
    with path.open(encoding="utf-8-sig") as file:
        for r in csv.DictReader(file):
            key = tuple(r[k] for k in ("engine","group","px","effect","expected"))
            if key in data:
                raise ValueError(f"Duplicate sample in {path}: {key}")
            data[key] = r["read"]
    if not data:
        raise ValueError(f"Empty file: {path}")
    return data


def write(path, fields, rows):
    with path.open("w",encoding="utf-8",newline="") as file:
        writer = csv.writer(file,lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def compare(folder):
    labels = ["Previous","Pilot","Roboto"]
    manifests = [folder/(label+".json") for label in labels]
    if any(p.exists() for p in manifests):
        configs = [json.loads(p.read_text(encoding="utf-8")) for p in manifests]
        if len({(c["seed"],c["engine"],c["per_cell"]) for c in configs}) != 1:
            raise ValueError("Runs must use identical seeds, engines and limits")
    data = [load(folder/(label+".csv")) for label in labels]
    if any(d.keys()!=data[0].keys() for d in data):
        raise ValueError("Runs must contain identical samples")
    totals = defaultdict(Counter)
    errors = Counter()
    for key in data[0]:
        engine,group,px,effect,text = key
        expected = score_text(group,text)
        for label,reads in zip(labels,data):
            raw = reads[key]
            pred = score_text(group,raw)
            edits = list(alignment(expected,pred))
            if len(edits)==1:
                errors[label,group,*edits[0]] += 1
            stats = dict(n=1,exact=int(text==raw),accepted=int(expected==pred),
                         edits=len(edits),chars=len(text),
                         word_edits=len(list(alignment(expected.split(),pred.split()))),
                         words=len(expected.split()))
            for size,condition in [("*","*"),(px,"*"),("*",effect),(px,effect)]:
                totals[engine,group,size,condition,label].update(stats)
    rows = []
    regressions = 0
    for key in sorted({k[:-1] for k in totals}):
        old,new,ref = [totals[*key,label] for label in labels]
        worse = new["accepted"] < old["accepted"] or new["edits"] > old["edits"]
        regressions += int(worse and key[2:] == ("*","*"))
        for label,s in zip(labels,(old,new,ref)):
            rows.append([*key,label,s["n"],s["exact"],s["accepted"],s["edits"],
                         round(s["edits"]/s["chars"],6),round(s["word_edits"]/s["words"],6),
                         s["accepted"]-ref["accepted"],s["accepted"]-old["accepted"],
                         int(worse and label=="Pilot")])
    write(folder/"scorecard.csv","engine group px effect font n exact accepted edits cer wer delta_roboto delta_previous regression",rows)
    write(folder/"single-errors.csv","font group expected predicted count",
          [(*key,n) for key,n in errors.most_common()])
    return regressions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--fail-on-regression",action="store_true")
    args = parser.parse_args()
    regressions = compare(args.folder)
    print(f"{regressions} task regressions")
    if args.fail_on_regression and regressions:
        raise SystemExit(1)
