# Digit recognition benchmark · 0.001

On December 16, 2026, we collected [96 Pilot readings](ocr-0.001.csv) and [96 Roboto readings](ocr-roboto-0.001.csv). Each cell counts exact matches out of 12 attempts per condition. A blank response, missing separator, or extra space counts as an error.

| Original font size | Vydno Pilot | Roboto | Vydno Pilot resized | Roboto resized |
| --- | ---: | ---: | ---: | ---: |
| 12 px | 12 | 12 | 0 | 2 |
| 16 px | 12 | 12 | 8 | 10 |
| 20 px | 12 | 10 | 12 | 12 |
| 28 px | 12 | 12 | 10 | 12 |
| Total out of 48 | 48 | 46 | 30 | 36 |

At native size, Windows OCR read Roboto's `87/100` as `87/1 oo` at 20 px on both backgrounds. At 28 px it read the resized `12:56` as `1256` in Pilot.

## Reproduce the benchmark

You need Windows PowerShell 5.1 and [Windows OCR](https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr.ocrengine) with the en-US language pack. After [building the font](development.md#build-and-test), run this command from the repository root.

```powershell
.\.venv\Scripts\python.exe bench/run.py
```

The script writes new results to `work/ocr.csv` and leaves the 0.001 baseline intact. Import the `expected` and `read` columns as text to preserve leading zeros.

Pillow renders each string in white on black and black on white as a 240 × 64 px PNG. It also creates a 160 × 43 px copy using bilinear resampling. This simulates resizing without video compression. Windows OCR processes each image independently without an answer list or post-processing.

```text
0123456789   110080   398652   00:17   12:56   87/100
```

The benchmark covers six unique strings, one OCR engine, and equal nominal font sizes. Reversing the colors repeats the same text. These results cannot establish overall superiority or predict performance on Ukrainian text, human reading tasks, or multimodal models.
