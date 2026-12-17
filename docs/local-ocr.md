# Local OCR comparison

The [runner](../bench/local_ocr.py) renders each single line once and sends the same PNG to each recognizer. Use it to compare font changes on cropped text. For an OCR engine that first locates text on the screen, see the [Windows OCR benchmark](ocr.md). The [Tesseract.js tests](stress-0.011.md) remain available separately.

[Generate the full test gallery](sample-images.md) with 14 conditions, or run the same images through all five adapters.

## Set up once

Tested with Python 3.12.9 on Windows x64, CPU only. Run these PowerShell commands from the repository root with uv installed. The OCR environment is separate from the font build environment.

```powershell
uv venv work/ocr --python 3.12
uv pip install --python work/ocr/Scripts/python.exe --torch-backend cpu -r bench/requirements-ocr.txt
work/ocr/Scripts/python.exe bench/ocr_models.py
```

The installer downloads [PaddleOCR English](https://huggingface.co/PaddlePaddle/en_PP-OCRv5_mobile_rec) and [East Slavic](https://huggingface.co/PaddlePaddle/eslav_PP-OCRv5_mobile_rec) recognition weights, [EasyOCR](https://github.com/JaidedAI/EasyOCR/releases) English and Cyrillic generation 2 weights, and [Tesseract fast](https://github.com/tesseract-ocr/tessdata_fast) English and Ukrainian language files. SHA-256 checks run on installation and before inference. All models and temporary images stay under the ignored `work/` directory. The Windows tesserocr wheel used here includes native Tesseract 5.5.4.

## Run offline

The default run checks all Vydno TTFs in outputs. A single engine can run independently. Use a separate output directory to keep multiple runs.

```powershell
work/ocr/Scripts/python.exe bench/local_ocr.py
work/ocr/Scripts/python.exe bench/local_ocr.py --engines paddle --effects clean small blur --out work/paddle
work/ocr/Scripts/python.exe bench/local_ocr.py --fonts outputs/VydnoPilot-Regular.ttf outputs/reference/roboto/regular.ttf --out work/two-fonts
```

Engine keys are `paddle`, `easy` and `tesseract`. Each runs in a separate process. The default output directory is `work/local-ocr/`. The report includes blank responses as errors.

- `readings.csv` records each expected string, read, exact match flag and character edit distance.
- `summary.csv` groups by engine, font and sample group. Character error rate (CER) is total Levenshtein edits divided by total expected Unicode code points. Lower is better. Case, spaces and punctuation count.

The corpus contains 10 Ukrainian strings and six each of English words, ambiguous codes and timers. It uses 12, 16, 20 and 28 px with four pixels of white padding around the font bounding box. Ukrainian gets the Ukrainian or Cyrillic model. Other groups get English. Timers use the default colon. The optional small and blur conditions use two-thirds bilinear scaling and Gaussian blur with a radius of 0.9 pixels, respectively. Neither is cumulative.

## Scoring Ukrainian OCR

Use `accepted` and `adjusted_cer` for current font comparisons. The [shared scoring rule](../bench/scoring.py) treats г and ґ as equivalent, and Г and Ґ as equivalent, only in Ukrainian text groups. Case, other letters, spacing and punctuation still count. Both strings are mapped before computing edit distance. For example, ґрати → грати passes, while ґрати → гпати still has one error.

Keep `expected`, `read`, `exact`, `edits` and `cer` unchanged for strict analysis. The Tesseract.js scripts also report `accepted` alongside `exact`. Use strict results when specifically evaluating the distinction between Г and Ґ. Archived baseline tables use strict scores.

## Vydno Pilot 0.012 baseline

[All 672 readings](local-ocr-0.012/readings.csv) · [Summary including Roboto](local-ocr-0.012/summary.csv)

Each cell counts exact strings for Vydno on clean images. Each of the 28 strings appears at four sizes.

| Engine | Ukrainian /40 | English /24 | Codes /24 | Timers /24 |
| --- | ---: | ---: | ---: | ---: |
| PaddleOCR | 31 | 24 | 16 | 24 |
| EasyOCR | 28 | 24 | 9 | 3 |
| Tesseract | 25 | 24 | 7 | 24 |

PaddleOCR and EasyOCR retained Ґ or ґ in all 12 applicable Pilot readings. Tesseract retained it in none. EasyOCR substituted a period for the colon in 21 timers while preserving all digits. Keep the uncorrected results to expose that confusion. The models differ in their training data and vocabularies. Results on these repeated strings cannot establish general font quality or human readability.

### Reduced and blurred images

[Repeat run on Pilot only](local-ocr-0.012/effects.csv). Run `work/ocr/Scripts/python.exe bench/local_ocr.py --fonts outputs/VydnoPilot-Regular.ttf --effects clean small blur`. Each column contains 112 readings. All 336 clean predictions matched the two-font run exactly.

| Engine | Clean | Reduced | Blurred |
| --- | ---: | ---: | ---: |
| PaddleOCR | 95 | 96 | 95 |
| EasyOCR | 64 | 45 | 51 |
| Tesseract | 80 | 67 | 73 |
