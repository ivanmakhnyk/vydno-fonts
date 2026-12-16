# Digit recognition benchmark · 0.001

On December 16, 2026, we collected [192 readings](ocr-0.001.csv). Each cell counts exact matches out of 12 attempts per condition. A blank response, missing separator, or extra space counts as an error.

| Original font size | Vydno Pilot | Segoe UI | Vydno Pilot resized | Segoe UI resized |
| --- | ---: | ---: | ---: | ---: |
| 12 px | 12 | 12 | 0 | 0 |
| 16 px | 12 | 12 | 8 | 4 |
| 20 px | 12 | 12 | 12 | 12 |
| 28 px | 12 | 12 | 10 | 10 |
| Total out of 48 | 48 | 48 | 30 | 26 |

## Roboto UI reference

The expanded benchmark adds [96 Roboto readings](ocr-roboto-0.001.csv) using the bundled upright variable font at its default settings. The other 192 readings matched the original baseline exactly.

| Original font size | Roboto | Roboto resized |
| --- | ---: | ---: |
| 12 px | 12 | 2 |
| 16 px | 12 | 10 |
| 20 px | 10 | 12 |
| 28 px | 12 | 12 |
| Total out of 48 | 46 | 36 |

At native size, Windows OCR read Roboto's `87/100` as `87/1 oo` at 20 px on both backgrounds. After resizing, Roboto scored 36/48 compared with 30/48 for Pilot and 26/48 for Segoe UI. This small sample does not establish a general ranking. Roboto Mono and Roboto Condensed are available for visual comparison only.

## Reproduce the benchmark

You need Windows PowerShell 5.1, [Windows OCR](https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr.ocrengine) with the en-US language pack, and Segoe UI Regular. After [building the font](development.md#build-and-test), run this command from the repository root.

```powershell
.\.venv\Scripts\python.exe bench/run.py
```

The script writes new results to `work/ocr.csv` and leaves the 0.001 baseline intact. Import the `expected` and `read` columns as text to preserve leading zeros.

Pillow renders each string in white on black and black on white as a 240 × 64 px PNG. It also creates a 160 × 43 px copy using bilinear resampling. This simulates resizing without video compression. Windows OCR processes each image independently without an answer list or post-processing.

```text
0123456789   110080   398652   00:17   12:56   87/100
```

## Original Vydno and Segoe UI findings

Two strings, `398652` and `00:17`, accounted for the entire difference between the fonts. Both appeared on both backgrounds at 16 px before resizing. At 28 px, OCR read the resized `12:56` as `1256` in Vydno and `12.56` in Segoe UI. Neither font produced an exact match at 12 px after resizing.

For 0.002, first raise the lower dot of the colon. Then test spacing on either side separately. Keep the existing strings for regression testing and add random timer values and pixel offsets for an independent evaluation.

The benchmark covers six unique strings, one OCR engine, and equal nominal font sizes. Reversing the colors repeats the same text. These results cannot establish overall superiority or predict performance on Ukrainian text, human reading tasks, or multimodal models.
