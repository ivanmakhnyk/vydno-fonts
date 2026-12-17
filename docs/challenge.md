# Paired OCR challenge

Use the [local OCR environment](local-ocr.md) with the pinned Tesseract models. Run from the repository root. Save the previous TTF separately before rebuilding. To recover the 0.015 baseline from Git without passing binary data through PowerShell text output, use Python.

```powershell
python -c "import pathlib,subprocess; p=pathlib.Path('work/base015.ttf'); p.parent.mkdir(exist_ok=True); p.write_bytes(subprocess.check_output(['git','show','aaf6aa5:outputs/VydnoPilot-Regular.ttf']))"
python src/build.py
$ocr = 'work/ocr/Scripts/python.exe'
& $ocr bench/challenge.py --label Previous --font work/base015.ttf --seed 16041 --out work/release16
& $ocr bench/challenge.py --label Pilot --font outputs/VydnoPilot-Regular.ttf --seed 16041 --out work/release16
& $ocr bench/challenge.py --label Roboto --font outputs/reference/roboto/regular.ttf --seed 16041 --out work/release16
& $ocr bench/scorecard.py work/release16 --fail-on-regression
```

Use a fresh output directory per experiment. The default engine is Tesseract. Use the same engine, seed and limits for all three invocations. Each CSV has a matching JSON with the engine, seed, limit and font SHA-256. For a smoke test set `--per-cell 2` on all three commands. The engine is loaded once per batch. For the larger neural models use `--jobs 1` to limit memory use.

Each font sees 10,000 unique generated mixed codes, all 3,600 MM:SS timers in an hour and 1,000 templated labels per language. Labels combine ten verbs, ten nouns and a trailing digit. A seeded shuffle distributes these strings across 12, 16, 20 and 28 px and clean, small, dark and blurred samples. Each string appears once per font. A new seed changes the codes and redistributes the same labels and timers. Pilot and Previous use ss02 for codes, ss03 for timers and ss04 for labels. Roboto uses default features.

The scorecard validates paired keys and reports exact and accepted lines, character and whitespace-token error rates, and differences in accepted counts. Only Ukrainian г/ґ and Г/Ґ are equivalent. Asterisks aggregate sizes or conditions. A Pilot row is flagged if accepted lines fall or adjusted character edits rise against Previous. The optional exit status gate uses the four task totals. Inspect per-size and per-effect rows for local regressions even when the gate passes. The single-error table counts only predictions one edit from expected. Blank sides denote insertions or deletions.
