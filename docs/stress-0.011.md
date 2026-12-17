# Pilot 0.011 recognition stress tests

[Raw readings and vision sheet](ocr-0.011/) · [Earlier timer checks](timers-0.011.md)

All OCR tests used black on white at 12, 16, 20 and 28 px. Scores count exact strings including spaces and case. Views of a repeated string are correlated. No human participants were tested.

## Windows OCR en-US (2,344 readings)

24 timer values per size at native resolution and after bilinear reduction from 240 × 64 to 160 × 43. Padding is per side in font units.

| Colon | 12 px | 16 px | 20 px | 28 px | Native /96 | Reduced /96 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 20 | 29 | 39 | 27 | 79 | 36 |
| +20 | 22 | 38 | 31 | 29 | 86 | 34 |
| +40 | 17 | 41 | 41 | 29 | 78 | 50 |
| +60 | 20 | 41 | 29 | 28 | 81 | 37 |
| Radius 86 | 16 | 27 | 38 | 26 | 77 | 30 |

Prefer testing optional +40 timer spacing at 16–20 px. Retain the default for general use. Across ten zero-heavy strings at both scales the dotted zero scored 62/80, plain 61/80 and diagonal 18/80. Keep the dotted zero.

Pilot scored 10/40 clean, 9/40 JPEG and 6/40 blurred on short ambiguous codes. At 20 px clean, 0Oo became ooo and 1Il became 111. The English engine cannot reliably evaluate mixed Cyrillic and Latin identifiers.

## Tesseract.js (864 readings plus 144 controls)

Six phrases per language, four sizes and three conditions (clean, JPEG quality 30, Gaussian blur radius 0.9 px). Each language column is out of 72 and each effect column out of 96.

| Face | Ukrainian | French | German | Spanish | Clean | JPEG | Blur |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pilot | 52 | 67 | 70 | 56 | 84 | 82 | 79 |
| Roboto | 56 | 70 | 69 | 57 | 86 | 86 | 80 |
| Segoe UI | 55 | 72 | 69 | 58 | 87 | 85 | 82 |

All 36 views of Їжак і ґедзь lost ґ. In a separate clean paired-word test, initial Ґ or ґ was preserved in 0/60 cases across all fonts, versus 57/60 for Г or г. Cross-check another recognizer before editing Ґ. Pilot preserved initial Ї in Їжак only once in four sizes. Inspect its dots at small sizes with more words.

## Vision spot check

One assistant transcription of an unlabeled sheet before revealing the answer key. Pilot scored 12/12 seven-character codes at 20 px. Each column used different random strings, so this cannot rank fonts. See blind.png and vision.csv.

## Reproduce OCR

Use the [Windows setup](ocr.md) plus Node.js. Install models locally from the project root.

```powershell
npm install --prefix work/lang --ignore-scripts tesseract.js@6.0.1 '@tesseract.js-data/ukr@1.0.0' '@tesseract.js-data/deu@1.0.0' '@tesseract.js-data/fra@1.0.0' '@tesseract.js-data/spa@1.0.0'
python bench/stress.py
python bench/stress.py --languages
python bench/stress.py --pairs
```

See windows.csv, languages.csv and pairs.csv in work. Variants are built in temporary folders.
