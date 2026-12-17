# Vydno Pilot 0.011 timer recognition

Windows OCR en-US, 16 December 2026. Run the following after building Pilot on Windows with the [OCR prerequisites](ocr.md#reproduce-the-benchmark).

```powershell
python bench/run.py
python bench/timers.py
python bench/timers.py --validate
```

The three commands write ocr.csv, timers.csv and validation.csv under work. [Archived readings](ocr-0.011/) include all 2,848 images' transcriptions. The original six-string benchmark repeated Pilot's 48/48 native and 30/48 reduced scores.

## Screening

Twelve randomly selected MM:SS strings, two polarities, and horizontal offsets of 0 and 1 pixel give 48 readings per cell. Reduced images use bilinear scaling from 240 × 64 to 160 × 43. Only an exact string match counts. Raised moves the lower colon dot up 48 font units. Wider adds 40 units on each side, changing the advance from 295 to 375 without changing either dot.

| Face | Native 12 / 16 / 20 / 28 px | Reduced 12 / 16 / 20 / 28 px |
| --- | --- | --- |
| Pilot | 40 / 44 / 34 / 42 | 2 / 30 / 36 / 15 |
| Roboto | 4 / 46 / 36 / 21 | 0 / 18 / 40 / 26 |
| Segoe UI | 16 / 26 / 27 / 10 | 0 / 4 / 24 / 21 |
| Raised | 20 / 46 / 46 / 44 | 2 / 30 / 40 / 14 |
| Wider | 34 / 46 / 42 / 34 | 0 / 34 / 46 / 14 |

Pilot lost the colon but retained all four digits in 22 reduced readings. Another 58 produced no text. At native size OCR sometimes read 59:06 as 59106.

## Held-out check at 20 px

We chose Wider at 20 px after screening and tested 40 different timer values. Each value appears four times per condition. These repeated views are correlated.

| Condition | Pilot | Wider | Values improved / tied / worse |
| --- | ---: | ---: | ---: |
| Native | 106/160 | 115/160 | 6 / 32 / 2 |
| Reduced | 105/160 | 130/160 | 13 / 24 / 3 |

Keep the default colon pending more sizes. Consider an optional timer spacing setting of 0.04 em per side at 20 px. Centering shifts the digits when the advance changes, so this measures the full layout effect. Test other rasterizers and human reading before generalizing.
